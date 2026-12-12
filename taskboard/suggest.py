"""Deterministic TF-IDF suggester: projects and open tasks (Inc K, HLR-4403; incD2).

One document per non-archived project of every readable board, and — since incD2
— one per open task whose id is a plain `[A-Za-z0-9_-]{1,64}` string (R-E3-6,
R-E3-8). The project documents and their idf are exactly the shipped ones, so the
project scores do not move; the task documents are scored against an idf of their
own. A note is scored as the cosine of its tf-idf bag against each document's
bag, halved when it rests on a single shared stem; the two hit lists merge into
one ranked list, a project before a task on a tie (R-E1-7, R-E1-28). The module
is pure: it imports only the standard library, reads the `Board` / `Project` /
`Task` / `Mark` attributes it is handed by attribute only, and never reads a
file, writes anything, or imports another taskboard module.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import NamedTuple

# ---- suggestion constants (never written at run time) -----------------------

#: Stop words of LLR-4403.1 — the capture-round prototype's list verbatim.
STOP = set("""
a an and are as at be been but by can de del do el en es for from has have how i if in
into is it its la las los me my no not of on or our para por que se so the their them then
there these this to too un una was we were what when where which who will with y you your
ask get got let make new still need needs want via also just only more most very about
after before over under per two one all any some
day days week weeks month today tomorrow monday tuesday wednesday thursday friday saturday sunday
""".split())

#: A word is an `@handle` (with `.`, `_`, `-` segments) or a run of `[a-z0-9]`.
WORD_RE = re.compile(r"@[a-z0-9]+(?:[._\-][a-z0-9]+)*|[a-z0-9]+")

#: Document weights (R0-7): integers keep the `tf` Counter exact.
W_NAME, W_TITLE, W_PEOPLE, W_MARK, W_NOTES = 3, 2, 2, 1, 1

#: Confidence cuts (LLR-4403.16): ▰▰▰ / ▰▰▱ / ▰▱▱ / ▱▱▱.
HIGH, MID, LOW = 0.30, 0.16, 0.08

#: A note's scored text is cut to its first NOTE_CHARS characters before folding
#: (LLR-4403.22; P-T-1: the cap lives here, not in inbox.py).
NOTE_CHARS = 10_000

#: Each document's text is cut at DOC_CHARS characters before tokenising
#: (LLR-4403.27, P-T-5).
DOC_CHARS = 100_000

#: At most this many hits (and options) are returned (LLR-4403.10).
MAX_HITS = 3

#: The id rule a task must pass to be a suggestion target (R-E3-6): the pattern
#: of `inbox.ID_RE`, kept here so this module stays free of taskboard imports.
ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")

#: The `+ new project` option (LLR-4403.12), drawn by G-V.
NEW_PROJECT = None


def fold(s: str) -> str:
    """Fold `s` to comparable form: NFKD, combining marks dropped, lower case.

    Never raises; ``None`` or ``""`` fold to ``""`` (LLR-4403.1).
    """
    return "".join(ch for ch in unicodedata.normalize("NFKD", s or "")
                   if not unicodedata.combining(ch)).lower()


def _doc_text(value: object) -> str:
    """A document string with control characters and lone surrogates dropped
    (E5-D2-7). The rule lives here because this module imports no taskboard
    module: it mirrors `models.strip_controls` and also drops D800..DFFF, which
    would make the Rich paint's own UTF-8 encode raise."""
    if not isinstance(value, str):
        return ""
    return "".join(c for c in value
                   if c in "\t\n" or 0x20 <= ord(c) < 0x7f
                   or (ord(c) >= 0xa0 and not 0xd800 <= ord(c) <= 0xdfff))


def stem(w: str) -> str:
    """Stem one word (LLR-4403.2): handles stay whole; a final ``ies`` becomes
    ``y`` when the word is longer than 4; a final ``s`` that is not ``ss`` is
    dropped when longer than 3; the result is cut to its first 6 characters.
    """
    if w.startswith("@"):
        return w
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w[:6]


def words(text: str) -> list[tuple[str, str]]:
    """(stem, surface word) for each word that counts (LLR-4403.1/4403.2).

    Each `@handle` is kept whole; any other word only when it is 3 or more
    characters, not a stop word and not all digits. Colour markers and the
    `==`/`!!`/`++` spans need no stripping: their one-letter codes drop by
    length and the span glyphs are not word characters. Never raises.
    """
    out: list[tuple[str, str]] = []
    for w in WORD_RE.findall(fold(text)):
        if w.startswith("@") or (len(w) >= 3 and w not in STOP and not w.isdigit()):
            out.append((stem(w), w))
    return out


class Doc(NamedTuple):
    """One document's weighted bag of stems, with its board chip and tf-idf data.

    `kind` is ``"project"`` or ``"task"``. A project document carries an empty
    `task_id` and `task_title`; a task document carries the task's id and title
    and its project's name (empty on a standalone task), so one key can tell two
    hits of one project apart and a hit can name its task (R-E1-7, R-E1-27,
    R-E3-8).
    """
    kind: str                 # "project" | "task"
    lane: int                 # index in `board_lanes` lanes
    board_name: str           # the lane's registry name (the chip)
    board_colour: str         # the lane's registry colour
    board_path: Path          # `board.path` — G-V turns it into a DumpTarget
    project_id: str
    project_name: str
    project_colour: str
    position: int             # index in `board.projects` (archived counted), or board.tasks
    task_id: str              # empty on a project document
    task_title: str           # empty on a project document
    tf: Counter               # stem -> weighted count
    vec: dict                 # stem -> tf·idf, set once by corpus (ARCH-6)
    norm: float               # |vec| or 1.0, set once by corpus (ARCH-6)


class Corpus(NamedTuple):
    """What `corpus` returns and `suggest` reads (ARCH-6; R-E3-8).

    `docs`/`idf` are the shipped project documents and their idf; `task_docs`/
    `task_idf` are the open tasks' documents and the idf scored over them alone.
    """
    docs: list[Doc]
    idf: dict[str, float]
    task_docs: list[Doc] = []
    task_idf: dict[str, float] = {}


class Hit(NamedTuple):
    """One suggestion: the document, its rounded score and its reason words."""
    doc: Doc
    score: float              # cosine, halved on one shared stem, rounded to 4 decimals
    why: list[str]            # every shared surface word, largest share first


def corpus(lanes: list[tuple[str, str, object | None, str]],
           marks: dict) -> Corpus:
    """Build the two corpora (R-E1-7, R-E3-8).

    `lanes` is ``board_lanes(app)[0]``: ``(board_name, board_colour, board,
    state)`` in board order (LLR-4403.23). `marks` is ``app.marks.marks``
    (id → `Mark`); only ``Mark.name`` is read.

    The project half keeps the shipped rules and their own idf, so the project
    scores do not move. Beside it, one document per open task of every readable
    board — not archived, not in the board's last phase, and with an id the rule
    can name (R-E3-6) — its title at `W_TITLE`, its notes at `W_NOTES` and an
    `@handle` in them at `W_PEOPLE`, inside the `DOC_CHARS` budget. A task with
    no project, or whose `project_id` names no project of its board, is a
    standalone document with an empty project name (R-E1-27, E3-incD2-22). The
    idf, each document's tf·idf vector and its norm are computed exactly once
    per build (ARCH-6, LLR-4403.29).
    """
    project_rows: list[tuple] = []
    task_rows: list[tuple] = []
    for li, lane in enumerate(lanes):
        board_name, board_colour, board, _state = lane
        if board is None:                      # a missing/unreadable board: skip
            continue
        for pi, p in enumerate(board.projects):
            if p.archived:                     # archived keeps its position but joins no doc
                continue
            tf: Counter = Counter()
            left = DOC_CHARS                   # the per-document text budget (P-T-5)
            name = _doc_text(p.name)           # E5-D2-7: no lone surrogate is painted
            piece = name[:left]
            left -= len(piece)
            for s, _w in words(piece):
                tf[s] += W_NAME
            for t in board.tasks:
                if t.project_id != p.id or t.archived:
                    continue
                piece = _doc_text(t.title)[:left]
                left -= len(piece)
                for s, _w in words(piece):
                    tf[s] += W_TITLE
                piece = _doc_text(t.notes)[:left]
                left -= len(piece)
                for s, _w in words(piece):
                    tf[s] += W_PEOPLE if s.startswith("@") else W_NOTES
                if t.milestone is True and t.mark and t.mark in marks:
                    piece = _doc_text(marks[t.mark].name)[:left]
                    left -= len(piece)
                    for s, _w in words(piece):
                        tf[s] += W_MARK
            project_rows.append(("project", li, board_name, board_colour, board.path,
                                 p.id, name, p.color, pi, "", "", tf))
        for ti, t in enumerate(board.tasks):
            if t.archived or (board.phases and t.phase == board.phases[-1]):
                continue                       # an open task only (R-E1-7)
            if not isinstance(t.id, str) or not ID_RE.fullmatch(t.id):
                continue                       # never a target (R-E3-6)
            p = next((x for x in board.projects if x.id == t.project_id), None)
            tf = Counter()
            left = DOC_CHARS
            title = _doc_text(t.title)         # E5-D2-7: no lone surrogate is painted
            piece = title[:left]
            left -= len(piece)
            for s, _w in words(piece):
                tf[s] += W_TITLE
            piece = _doc_text(t.notes)[:left]
            left -= len(piece)
            for s, _w in words(piece):
                tf[s] += W_PEOPLE if s.startswith("@") else W_NOTES
            task_rows.append(("task", li, board_name, board_colour, board.path,
                              p.id if p else "", _doc_text(p.name) if p else "",
                              p.color if p else "", ti, t.id, title, tf))
    docs, idf = _built(project_rows)
    task_docs, task_idf = _built(task_rows)
    return Corpus(docs, idf, task_docs, task_idf)


def _built(rows: list[tuple]) -> tuple[list[Doc], dict[str, float]]:
    """The documents of `rows` with their own idf, vectors and norms (ARCH-6)."""
    docs = [Doc(*row, {}, 0.0) for row in rows]
    idf = _idf(docs)
    filled: list[Doc] = []
    for d in docs:
        vec = {s: c * idf[s] for s, c in d.tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        filled.append(d._replace(vec=vec, norm=norm))
    return filled, idf


def _idf(docs: list[Doc]) -> dict[str, float]:
    """`idf = ln((N + 1) / (df + 1)) + 1` over the documents (LLR-4403.6).

    ``df`` counts a stem once per document that holds it. Only stems some
    document holds are keys. Called by `corpus` only, once per build (ARCH-6).
    """
    df: Counter = Counter()
    for d in docs:
        df.update(set(d.tf))
    n = len(docs)
    return {s: math.log((n + 1) / (c + 1)) + 1.0 for s, c in df.items()}


def suggest(note: str, corpus: Corpus) -> list[Hit]:
    """The top PROJECT suggestions for `note`, best first, or ``[]`` for no docs —
    the shipped function, unchanged in what it returns (R-E3-8: the project half
    keeps its scores and its tests). `suggest_all` adds the open tasks.

    `note` is the scored text G-V passes (``note_task`` title + "\\n" + notes,
    image lines left out, P-T-4). Its first `NOTE_CHARS` characters are scored.
    A note stem no document holds weighs 0 (P-T-2). The score is the tf·idf
    cosine, halved on exactly one shared stem, rounded to 4 decimals; only scores
    ≥ LOW are hits, at most MAX_HITS, ordered by (−score, lane, project name
    case-folded, project name, position) (LLR-4403.9, P-T-3). Pure and
    deterministic; never raises.
    """
    return _ranked(note, ((corpus.docs, corpus.idf),))


def suggest_all(note: str, corpus: Corpus) -> list[Hit]:
    """The one ranked list of projects AND open tasks (R-E1-7, option A): each half
    scored against its own idf (R-E3-8), merged by score — a project before a task
    on a tie, then the shipped keys, then a task's title case-folded and its id
    (R-E1-28). At most MAX_HITS. What the capture pad offers (incD2)."""
    return _ranked(note, ((corpus.docs, corpus.idf), (corpus.task_docs, corpus.task_idf)))


def _ranked(note: str, halves) -> list[Hit]:
    text = (note or "")[:NOTE_CHARS]
    nw = words(text)
    q: Counter = Counter(s for s, _w in nw)
    surface: dict[str, str] = {}
    for s, w in nw:
        surface.setdefault(s, w)
    scored = [row for docs, idf in halves for row in _score_half(q, docs, idf)]
    scored.sort(key=_order_key)
    kept = [row for row in scored if row[0] >= LOW][:MAX_HITS]
    return [Hit(doc, score, _why(surface, share)) for score, doc, share in kept]


def _score_half(q: Counter, docs: list[Doc],
                idf: dict[str, float]) -> list[tuple[float, Doc, dict[str, float]]]:
    """The shipped cosine over one half's documents (R-E3-8).

    Returns `(score, document, shared stems)` rows; `why` is built only for the
    few hits `suggest` keeps, so the large task corpus is not sorted per document.
    """
    qv = {s: c * idf.get(s, 0.0) for s, c in q.items()}
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
    rows: list[tuple[float, Doc, dict[str, float]]] = []
    for d in docs:
        dv = d.vec
        share = {s: qv[s] * dv[s] for s in qv if s in dv}
        score = sum(share.values()) / (qn * d.norm)
        if len(share) == 1:                    # one shared word is a guess: halve
            score *= 0.5
        score = round(score, 4)
        if score < LOW:                        # below the cut: never a hit
            continue
        rows.append((score, d, share))
    return rows


def _why(surface: dict[str, str], share: dict[str, float]) -> list[str]:
    """Every shared surface word, largest contribution first (LLR-4403.14)."""
    return [surface[s] for s, _v in sorted(share.items(),
                                           key=lambda kv: (-kv[1], kv[0]))]


def _order_key(row: tuple[float, Doc, dict[str, float]]) -> tuple:
    """The one ranked list's order (LLR-4403.9, R-E1-28): score, a project before
    a task on a tie, the shipped keys, then a task's title case-folded and id in
    place of the project's position."""
    score, d, _share = row
    head = (-score, 0 if d.kind == "project" else 1, d.lane,
            d.project_name.casefold(), d.project_name)
    if d.kind == "task":
        return head + (d.task_title.casefold(), d.task_id)
    return head + (d.position, "")


def level(score: float) -> int:
    """The cue level of a rounded score (LLR-4403.16): 3/2/1/0 at HIGH/MID/LOW."""
    if score >= HIGH:
        return 3
    if score >= MID:
        return 2
    if score >= LOW:
        return 1
    return 0


def bars(score: float) -> str:
    """The 3-glyph confidence cue (LLR-4403.16); plain text, G-V styles it."""
    n = level(score)
    return "▰" * n + "▱" * (3 - n)


def options(hits: list[Hit]) -> list[Hit | None]:
    """A note's option list (LLR-4403.11/4403.12/4403.13).

    A strong top (≥ MID) is the hits (≤ 3); otherwise `+ new project` (None)
    leads and up to 2 weak hits follow. Never appends NEW_PROJECT after a
    strong top (R2 F-11).
    """
    if hits and hits[0].score >= MID:
        return list(hits[:MAX_HITS])
    return [NEW_PROJECT] + list(hits[:2])
