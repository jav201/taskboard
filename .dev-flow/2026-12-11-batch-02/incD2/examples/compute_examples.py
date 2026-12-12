"""Compute the incD2 examples quoted in `01-requirements.md` (send to an existing task).

Mirrors R-E1-7: one document per non-archived project (the shipped `suggest.corpus`)
plus one document per OPEN task (title weight 2, notes weight 1, an `@handle` in the
notes weight 2), one ranked list by score with ties project-first then the shipped
order, at most `MAX_HITS` hits, each scoring at least `LOW`.

The project half of the mirror is checked against the SHIPPED `taskboard.suggest`
on the same lanes with no open task (score, order and `why` must be identical), so
the numbers this script prints are the shipped scorer's numbers.

R-E1-8 / R-E1-9: the appended block, its line and link counts, the toast, the
store record and the undo's result — all computed, never typed by hand.

TODAY is the frozen Friday 2026-12-11. HOME is pointed at a throw-away folder
before any `taskboard` import. Run with the project interpreter from the repo root:

    HOME-safe: this script sets HOME itself.
    /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-11-batch-02/incD2/examples/compute_examples.py

It writes `examples.json` beside itself and prints it.
"""
from __future__ import annotations

import json
import math
import os
import re
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path
from typing import NamedTuple

# ---- the safety seam: a throw-away HOME, before any taskboard import ---------
os.environ["HOME"] = tempfile.mkdtemp(prefix="incd2-examples-home-")

from taskboard.suggest import (DOC_CHARS, HIGH, LOW, MAX_HITS, MID, NOTE_CHARS,  # noqa: E402
                               bars, words)
from taskboard.suggest import corpus as shipped_corpus                            # noqa: E402
from taskboard.suggest import suggest as shipped_suggest                          # noqa: E402

TODAY = date(2026, 12, 11)                      # Friday
HERE = Path(__file__).resolve().parent

# ---- the fixture: two boards, six projects, the round-2 words ----------------


class P:
    def __init__(self, name, colour, pid, archived=False):
        self.name, self.color, self.id, self.archived = name, colour, pid, archived


class T:
    def __init__(self, title, project_id, phase, notes="", archived=False, tid="",
                 start_date=None, due_date=None):
        self.title, self.project_id, self.phase = title, project_id, phase
        self.notes, self.archived = notes, archived
        self.id = tid or ("t-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"))
        self.start_date, self.due_date = start_date, due_date
        self.milestone, self.mark = False, None


class B:
    def __init__(self, projects, tasks, path, phases):
        self.projects, self.tasks, self.path, self.phases = projects, tasks, path, phases


PHASES = ["Backlog", "Next", "Doing", "Review", "Done"]


def trabajo(path=Path("boards/trabajo/board.json")):
    projects = [P("Portal cliente", "blue", "p-portal"),
                P("Ingest de datos", "indigo", "p-ingest"),
                P("Facturación", "lime", "p-facturas")]
    tasks = [T("Login con SSO", "p-portal", "Doing",
               "el botón de login no responde en el portal"),
             T("Arreglar el login", "p-portal", "Doing",
               "el botón de acceso al login no responde en el portal"),
             T("Panel de métricas", "p-portal", "Next",
               "las métricas del cliente van al panel"),
             T("Pipeline nocturno", "p-ingest", "Doing",
               "el ingest indexa los chunks cada noche",
               start_date="2026-12-01", due_date="2026-12-20"),
             T("Reindexado", "p-ingest", "Backlog", "reindexar tras el cambio de schema"),
             T("Cobro de facturas", "p-facturas", "Doing", "el IVA de la factura de marzo"),
             T("Pago de proveedores", "p-facturas", "Next",
               "pagar a proveedores antes del viernes")]
    return B(projects, tasks, path, PHASES)


def casa(path=Path("boards/casa/board.json")):
    projects = [P("Huerta", "green", "p-huerta"), P("Coche", "fuchsia", "p-coche"),
                P("Reforma", "pink", "p-reforma")]
    tasks = [T("Tomates", "p-huerta", "Doing", "regar los tomates de la huerta cada mañana"),
             T("Riego por goteo", "p-huerta", "Backlog", "montar el riego por goteo"),
             T("ITV", "p-coche", "Next", "pedir cita en el taller"),
             T("Ruedas de invierno", "p-coche", "Backlog",
               "cambiar las ruedas antes de diciembre"),
             T("Pintar el baño", "p-reforma", "Doing", "repintar las paredes del baño"),
             T("Presupuesto del albañil", "p-reforma", "Backlog",
               "solicitar presupuesto al albañil")]
    return B(projects, tasks, path, PHASES)


def lanes(*boards):
    out = []
    for name, colour, board in boards:
        out.append((name, colour, board, ""))
    return out


# ---- the mirror of R-E1-7 ------------------------------------------------


class MDoc(NamedTuple):
    kind: str                  # "project" | "task"
    lane: int
    board_name: str
    board_colour: str
    board_path: Path
    project_id: str
    project_name: str
    project_colour: str
    position: int
    task_id: str
    task_title: str
    tf: Counter
    vec: dict
    norm: float


W_TITLE, W_PEOPLE, W_NOTES = 2, 2, 1          # suggest.py:35 (W_TITLE, W_PEOPLE, W_NOTES)


def is_done(board, task) -> bool:
    """models.Board.is_done (models.py:1320): the board's last phase."""
    return bool(board.phases) and task.phase == board.phases[-1]


def one_task_text(tf, title, notes, left):
    """`(tf, left)` after one task's title (W_TITLE) then notes (W_NOTES/W_PEOPLE)."""
    piece = title[:left]
    left -= len(piece)
    for s, _w in words(piece):
        tf[s] += W_TITLE
    piece = notes[:left]
    left -= len(piece)
    for s, _w in words(piece):
        tf[s] += W_PEOPLE if s.startswith("@") else W_NOTES
    return tf, left


def mixed(lanes_, include_tasks=True):
    """The combined corpus of R-E1-7: project docs (shipped rules) + task docs."""
    rows = []
    for li, lane in enumerate(lanes_):
        name, colour, board, _state = lane
        if board is None:
            continue
        for pi, p in enumerate(board.projects):
            if p.archived:
                continue
            tf: Counter = Counter()
            left = DOC_CHARS
            piece = p.name[:left]
            left -= len(piece)
            for s, _w in words(piece):
                tf[s] += 3                                  # W_NAME
            for t in board.tasks:
                if t.project_id != p.id or t.archived:
                    continue
                tf, left = one_task_text(tf, t.title, t.notes, left)
            rows.append(MDoc("project", li, name, colour, board.path, p.id, p.name,
                             p.color, pi, "", "", tf, {}, 0.0))
        if not include_tasks:
            continue
        for ti, t in enumerate(board.tasks):
            if t.archived or is_done(board, t):
                continue
            p = next((x for x in board.projects if x.id == t.project_id), None)
            if p is None and t.project_id:      # a project the board does not hold
                continue
            tf, _left = one_task_text(Counter(), t.title, t.notes, DOC_CHARS)
            # R-E1-27: a standalone task (no project) is a document too; its
            # project name is empty and the row says `no project`.
            rows.append(MDoc("task", li, name, colour, board.path,
                             p.id if p else "", p.name if p else "",
                             p.color if p else "", ti, t.id, t.title, tf, {}, 0.0))
    df: Counter = Counter()
    for d in rows:
        df.update(set(d.tf))
    n = len(rows)
    idf = {s: math.log((n + 1) / (c + 1)) + 1.0 for s, c in df.items()}
    docs = []
    for d in rows:
        vec = {s: c * idf[s] for s, c in d.tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        docs.append(d._replace(vec=vec, norm=norm))
    return docs, idf


def hits_for(note, corpus):
    """The hits of `note`, R-E1-7's order: score, then project-first, then shipped."""
    docs, idf = corpus
    if not docs:
        return []
    text = (note or "")[:NOTE_CHARS]
    nw = words(text)
    q: Counter = Counter(s for s, _w in nw)
    surface: dict[str, str] = {}
    for s, w in nw:
        surface.setdefault(s, w)
    qv = {s: c * idf.get(s, 0.0) for s, c in q.items()}
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
    out = []
    for d in docs:
        share = {s: qv[s] * d.vec[s] for s in qv if s in d.vec}
        score = sum(share.values()) / (qn * d.norm)
        if len(share) == 1:
            score *= 0.5
        score = round(score, 4)
        if score <= 0:
            continue
        why = [surface[s] for s, _v in sorted(share.items(), key=lambda kv: (-kv[1], kv[0]))]
        out.append({"kind": d.kind, "title": d.task_title if d.kind == "task" else d.project_name,
                    "project": d.project_name or "no project", "board": d.board_name,
                    "score": score,
                    "why": why, "lane": d.lane, "position": d.position,
                    "task_id": d.task_id})
    # R-E1-7 / R-E1-28: score, a project before a task, the shipped keys and then,
    # for a task, the title (case-folded) and the task id in place of the position.
    def order(h):
        head = (-h["score"], 0 if h["kind"] == "project" else 1, h["lane"],
                h["project"].casefold(), h["project"])
        if h["kind"] == "task":
            return head + (h["title"].casefold(), h["task_id"])
        return head + (h["position"], "")
    out.sort(key=order)
    return [h for h in out if h["score"] >= LOW][:MAX_HITS]


def all_scores(note, corpus):
    """Every doc's score, hits or not (for the cap / open-only evidence)."""
    docs, idf = corpus
    text = (note or "")[:NOTE_CHARS]
    nw = words(text)
    q: Counter = Counter(s for s, _w in nw)
    qv = {s: c * idf.get(s, 0.0) for s, c in q.items()}
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
    out = []
    for d in docs:
        share = {s: qv[s] * d.vec[s] for s in qv if s in d.vec}
        score = sum(share.values()) / (qn * d.norm)
        if len(share) == 1:
            score *= 0.5
        out.append((d.kind, d.task_title or d.project_name, d.project_name,
                    round(score, 4)))
    return sorted(out, key=lambda r: -r[3])


# ---- the rail rows a hit paints (app.py:1377 hit_text, app.py:1457 the `→`) ----


def task_row(title, project, score):
    """R-E1-26 (c): the cue comes after the project, as the frame draws it;
    R-E1-27: a task with no project reads `no project`."""
    return f"add to: {title} · {project or 'no project'} {bars(score)}"


def project_row(project, board, score):
    return f"{project} · {board} {bars(score)}"


def hit_row(h):
    return (task_row(h["title"], h["project"], h["score"]) if h["kind"] == "task"
            else project_row(h["title"], h["board"], h["score"]))


# ---- R-E1-6's URL token rule (incD1; incD2 reuses it) -----------------------


def valid_url(u):
    if not u:
        return None
    u = u.strip()
    if not (u.startswith("http://") or u.startswith("https://")):
        return None
    if any(ch in u for ch in " []\n\t"):
        return None
    return u


def note_urls(text):
    """The distinct URLs of `text`, in order of appearance (R-E1-6)."""
    out, seen = [], set()
    for token in text.split():
        u = valid_url(token)
        if u and len(u) <= 2000 and u not in seen:
            seen.add(u)
            out.append(u)
    return out


# ---- R-E1-8 / R-E1-9: the appended block, the record, the undo --------------


def mon_d(d: date) -> str:
    return f"{d:%b} {d.day}"


def strip_controls(value: str) -> str:
    """`models.strip_controls` (models.py:530): every C0 byte but tab and newline,
    DEL and every C1 byte removed."""
    return "".join(c for c in value
                   if c in "\t\n" or 0x20 <= ord(c) < 0x7f or ord(c) >= 0xa0)


def note_lines(text, moved_images=()):
    """The note's lines as a dump writes them (`_task_fields`, inbox.py:247-272):
    the title line's visible text, the other lines verbatim with controls removed
    and blank ends dropped; an image line whose image moved leaves the text, and
    a line holding only a URL leaves it too (R-E1-6)."""
    lines = [ln for ln in strip_controls(text).split("\n")]
    urls = set(note_urls(text))
    kept = []
    for i, ln in enumerate(lines):
        stripped = strip_controls(ln).strip()
        if i == 0:                                     # the title line
            kept.append(stripped)
            continue
        if stripped.startswith("img: ") and stripped[5:] in moved_images:
            continue
        if stripped in urls:                           # a URL-only line lives in `urls`
            continue
        kept.append(ln)
    while kept and not kept[-1].strip():
        kept.pop()
    while kept and not kept[0].strip():
        kept.pop(0)
    return kept


def append_block(text, moved_images=(), today=TODAY):
    sep = f"— {mon_d(today)}, from capture —"
    return [sep] + note_lines(text, moved_images)


def appended(text, task_notes, moved_images=(), today=TODAY):
    block = append_block(text, moved_images, today)
    head = task_notes.rstrip("\n")
    return (head + "\n" if head.strip() else "") + "\n".join(block)


def count(n: int, word: str) -> str:
    """R-E1-26 (b): the words are singular for 1 (`1 line`, `1 link`)."""
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def toast(title, project, n_lines, k_links):
    return (f"Added to {title} · {project} — {count(n_lines, 'line')}, "
            f"{count(k_links, 'link')} · alt+u undo")


# ---- the scenarios ---------------------------------------------------------


def check_project_half():
    """The mirror's project half equals the SHIPPED scorer on the same lanes."""
    boards = (("Trabajo", "sky", trabajo()), ("Casa", "violet", casa()))
    l = lanes(*boards)
    notes = ["Arreglar el login del portal\nel botón de acceso no responde",
             "Regar los tomates\nel riego por goteo cada mañana",
             "Pasar la ITV\ncambiar las ruedas antes de diciembre",
             "presupuesto del albañil"]
    checked = 0
    for note in notes:
        shipped = shipped_suggest(note, shipped_corpus(l, {}))
        mine = [h for h in hits_for(note, mixed(l, include_tasks=False))]
        assert len(shipped) == len(mine), (note, shipped, mine)
        for a, b in zip(shipped, mine):
            assert (a.doc.project_name, a.score, a.why) == (b["project"], b["score"], b["why"]), \
                (note, a, b)
            checked += 1
    return checked


def main() -> dict:
    boards = (("Trabajo", "sky", trabajo()), ("Casa", "violet", casa()))
    l = lanes(*boards)
    corpus = mixed(l)

    o: dict = {
        "today": TODAY.isoformat(),
        "today_weekday": TODAY.strftime("%A"),
        "mon_d_today": mon_d(TODAY),
        "separator": f"— {mon_d(TODAY)}, from capture —",
        "weights": {"title": W_TITLE, "notes": W_NOTES, "people": W_PEOPLE, "name": 3},
        "cuts": {"HIGH": HIGH, "MID": MID, "LOW": LOW, "MAX_HITS": MAX_HITS},
        "self_check_rows": check_project_half(),
        "fixture": {
            "boards": [{"name": n, "colour": c, "path": str(b.path), "phases": b.phases,
                        "projects": [{"name": p.name, "id": p.id, "colour": p.color,
                                      "archived": p.archived} for p in b.projects],
                        "tasks": [{"id": t.id, "title": t.title, "project": t.project_id,
                                   "phase": t.phase, "notes": t.notes,
                                   "start_date": t.start_date, "due_date": t.due_date,
                                   "archived": t.archived} for t in b.tasks]}
                       for n, c, b in boards],
        },
    }

    # -- 1. a task hit above its project, and the two rows it paints ---------
    note = ("Arreglar el login del portal\n"
            "el botón de acceso no responde\n"
            "https://portal.example.com/login")
    from taskboard.inbox import note_task                       # noqa: E402
    nt = note_task(note)
    hits = hits_for(nt.title + "\n" + nt.notes, corpus)
    o["task_beats_project"] = {
        "note": note,
        "scored_text": nt.title + "\n" + nt.notes,
        "hits": [{**{k: h[k] for k in ("kind", "title", "project", "board", "score", "why")},
                  "row": hit_row(h)} for h in hits],
        "destination_row": "  → " + hit_row(hits[0]),
        "why_row": "    why " + " · ".join(hits[0]["why"][:3]),
        "or_row": "    or " + "  ·  ".join(hit_row(h) for h in hits[1:]),
    }

    # -- 2. the weights: a title word outranks the same word in a note ------
    wb = B([P("Muelles", "blue", "p-mu"), P("Nevera", "lime", "p-ne"),
            P("Trastero", "pink", "p-tr")],
           [T("Ruedas", "p-mu", "Doing", "invierno"),
            T("Invierno", "p-ne", "Doing", "ruedas"),
            T("Coche", "p-tr", "Doing", "@maria ruedas")], Path("boards/taller/board.json"),
           PHASES)
    wl = lanes(("Taller", "sky", wb))
    wc = mixed(wl)
    wnote = "ruedas"
    w_hits = hits_for(wnote, wc)
    tdoc = next(d for d in wc[0] if d.kind == "task" and d.task_title == "Coche")
    o["weights_case"] = {
        "note": wnote,
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score", "why")} for h in w_hits],
        "rows": [hit_row(h) for h in w_hits],
        "coche_tf": dict(sorted(tdoc.tf.items())),
        "all_scores": all_scores(wnote, wc),
    }

    # -- 3. ties go project-first -------------------------------------------
    tb = B([P("Ingest de datos", "indigo", "p-ing"),
            P("The", "lime", "p-the")],
           [T("Reindexar el ingest", "p-ing", "Doing", tid="t-ing"),
            T("Reindexar el ingest", "p-the", "Doing", tid="t-the")],
           Path("boards/tie/board.json"), PHASES)
    tc = mixed(lanes(("Trabajo", "sky", tb)))
    tnote = "Reindexar el ingest"
    t_hits = hits_for(tnote, tc)
    o["tie_case"] = {
        "note": tnote,
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in t_hits],
        "rows": [hit_row(h) for h in t_hits],
        "all_scores": all_scores(tnote, tc),
        "scores_equal": len({h["score"] for h in t_hits}) == 1,
    }

    # -- 4. at most three hits ---------------------------------------------
    cap_note = "pintar las paredes del baño antes del viernes"
    cap_all = all_scores(cap_note, corpus)
    cap_hits = hits_for(cap_note, corpus)
    o["cap_case"] = {
        "note": cap_note,
        "at_or_above_low": sum(1 for r in cap_all if r[3] >= LOW),
        "kept": [hit_row(h) for h in cap_hits],
        "kept_count": len(cap_hits),
        "all_scores": cap_all,
    }

    # -- 5. open only: archived and done tasks are never offered ------------
    # (a) one open sibling in `Review` — the last phase is `Done`, so it shows;
    #     its archived and done siblings do not, anywhere in the list.
    ob = B([P("Archivo", "blue", "p-ar")],
           [T("Old golden set", "p-ar", "Backlog", tid="t-arch", archived=True),
            T("Old golden report", "p-ar", "Done", tid="t-done"),
            T("Old golden review", "p-ar", "Review", tid="t-review"),
            T("Review the contract", "p-ar", "Backlog", tid="t-neutral")],
           Path("boards/old/board.json"), PHASES)
    onote = "old golden set"
    o_hits = hits_for(onote, mixed(lanes(("Clientes", "sky", ob))))
    o["open_only"] = {
        "note": onote,
        "last_phase": PHASES[-1],
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in o_hits],
        "rows": [hit_row(h) for h in o_hits],
        "offered": [h["title"] for h in o_hits],
        "excluded": ["Old golden set", "Old golden report"],
    }
    # (b) nothing open shares a word: no hit at all -> `+ new project` leads
    nb = B([P("Archivo", "blue", "p-ar")],
           [T("Old golden set", "p-ar", "Backlog", tid="t-arch", archived=True),
            T("Review the contract", "p-ar", "Backlog", tid="t-neutral")],
           Path("boards/old2/board.json"), PHASES)
    dead = hits_for(onote, mixed(lanes(("Clientes", "sky", nb))))
    o["open_only"]["none_open_hits"] = len(dead)
    o["open_only"]["none_open_rail"] = ["  → + new project", "    no project shares a word"]

    # -- 5b. the project destination and a loose note (AT-5515) -------------
    for key, lnote in (("huerta", "Regar los tomates\nel riego por goteo cada mañana"),
                       ("loose", "Comprar un regalo\npara mi sobrina")):
        lhits = hits_for(lnote, corpus)
        o[key] = {
            "note": lnote,
            "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in lhits],
            "rows": ["  → " + hit_row(h) for h in lhits],
            "chosen_kind": lhits[0]["kind"] if lhits else None,
            "loose_rail": ["  → + new project", "    no project shares a word"] if not lhits else None,
        }

    # -- 5c. the other board's task (AT-5514, the gone target) --------------
    onote = "Pasar la ITV\ncambiar las ruedas antes de diciembre"
    ohits = hits_for(onote, corpus)
    o["other_board"] = {
        "board": "Casa",
        "note": onote,
        "hits": [{k: h[k] for k in ("kind", "title", "project", "board", "score")} for h in ohits],
        "destination_row": "  → " + hit_row(ohits[0]),
        "gone_notice": f"{ohits[0]['title']} is no longer open — nothing filed.",
        "tasks_in_board": len(boards[1][2].tasks),
    }

    # -- 6. the append, its record, its undo -------------------------------
    target = next(t for t in boards[0][2].tasks if t.title == "Pipeline nocturno")
    note = ("Reindexar el ingest\n"
            "el pipeline nocturno dejó de indexar\n"
            "preguntar a @daniel")
    before = target.notes
    after = appended(note, before)
    a_hits = hits_for(note, corpus)
    o["append"] = {
        "note": note,
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in a_hits],
        "destination_row": "  → " + hit_row(a_hits[0]),
        "target_title": target.title,
        "target_project": "Ingest de datos",
        "notes_before": before,
        "lines": len(note_lines(note)),
        "links": len(note_urls(note)),
        "notes_after": after,
        "block": append_block(note),
        "phase": target.phase,
        "start_date": target.start_date,
        "due_date": target.due_date,
        "project_after": target.project_id,
        "tasks_in_board": len(boards[0][2].tasks),
        "toast": toast(target.title, "Ingest de datos", len(note_lines(note)),
                       len(note_urls(note))),
    }

    # -- 6b. two hits of the same project: each is its own option -----------
    dup_note = "el botón de login no responde"
    dup_hits = hits_for(dup_note, corpus)
    o["two_tasks_same_project"] = {
        "note": dup_note,
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in dup_hits],
        "destination_rows": ["  → " + hit_row(h) for h in dup_hits],
        "cycle": ["Arreglar el login", "Login con SSO", "Portal cliente"],
    }

    # -- 6c. the images: the task's images gain the moved copy -------------
    inote = "Reindexar el ingest\nimg: api.png"
    iboard = boards[0][2]
    ipath = iboard.path.parent / "images" / target.id / "api.png"
    o["append_images"] = {
        "note": inote,
        "image_names": ["api.png"],
        "images_before": [],
        "image_after_suffix": f"images/{target.id}/api.png",
        "image_after_is_absolute": str(ipath.resolve()).startswith("/"),
        "lines": len(note_lines(inote, ("api.png",))),
    }

    # -- 6d. a control character in the note's lines ------------------------
    cnote = "Reindexar\x01 el ingest\npreguntar a @daniel"
    o["append_controls"] = {
        "note": cnote,
        "block": append_block(cnote),
        "has_control": any(ord(ch) < 0x20 for ln in append_block(cnote)
                           for ch in ln),
    }

    # -- 7. URLs inside a sentence stay in the text and go to links ---------
    unote = ("Documentar la API\n"
             "ver https://api.example.com/docs y https://api.example.com/swagger")
    itask = next(t for t in boards[0][2].tasks if t.title == "Reindexado")
    ibefore = itask.notes
    o["append_urls"] = {
        "note": unote,
        "task": itask.title,
        "task_urls_before": [],
        "lines": len(note_lines(unote)),
        "urls": note_urls(unote),
        "links_added": len(note_urls(unote)),
        "lines_kept": note_lines(unote),
        "notes_after": appended(unote, ibefore),
        "toast": toast(itask.title, "Ingest de datos", len(note_lines(unote)),
                       len(note_urls(unote))),
    }
    # a URL-only line leaves the text (R-E1-6) — the same note as scenario 1
    pn = ("Arreglar el login del portal\n"
          "el botón de acceso no responde\n"
          "https://portal.example.com/login")
    o["portal_append"] = {
        "note": pn,
        "lines": len(note_lines(pn)),
        "links": len(note_urls(pn)),
        "lines_kept": note_lines(pn),
        "toast": toast("Arreglar el login", "Portal cliente", len(note_lines(pn)),
                       len(note_urls(pn))),
    }

    # skip a URL the task already has
    o["skip_existing"] = {
        "task_urls_before": ["https://api.example.com/docs"],
        "urls_appended": [u for u in note_urls(unote)
                          if u not in ["https://api.example.com/docs"]],
    }

    # -- 8. the 50-URL cap -------------------------------------------------
    many = "Reindexar el ingest\n" + "\n".join(
        f"https://example.com/doc-{k}" for k in range(1, 52))
    many_urls = note_urls(many)
    fresh_urls = many_urls[:50]
    o["url_cap"] = {
        "note_urls": len(many_urls),
        "added": len(fresh_urls),
        "fifty_first": many_urls[50],
        "fifty_first_added": many_urls[50] in fresh_urls,
    }

    # -- 9. the undo --------------------------------------------------------
    edited = after + "\nrevisado por @ana"
    o["undo"] = {
        "notes_after_undo": before,
        "urls_after_undo": [],
        "images_after_undo": [],
        "intact_ends_with_block": after.endswith("\n".join(append_block(note))),
        "edited_notes": edited,
        "edited_ends_with_block": edited.endswith("\n".join(append_block(note))),
    }

    # -- 10. the notices ----------------------------------------------------
    o["notices"] = {
        "changed": "The task changed since — nothing undone.",
        "gone": "Ruedas de invierno is no longer open — nothing filed.",
        "nothing_to_undo": "Nothing to undo.",
    }

    # -- 11. a standalone task is suggested and reads `no project` (R-E1-27) --
    sb = B([P("Taller", "blue", "p-tal")],
           [T("Revisar el widget", None, "Doing", "los bordes", tid="t-stand")],
           Path("boards/stand/board.json"), PHASES)
    s_hits = hits_for("revisar el widget", mixed(lanes(("Solo", "sky", sb))))
    o["standalone_case"] = {
        "note": "revisar el widget",
        "hits": [{k: h[k] for k in ("kind", "title", "project", "score")} for h in s_hits],
        "rows": [hit_row(h) for h in s_hits],
        "chosen_kind": s_hits[0]["kind"] if s_hits else None,
    }

    # -- 12. tied task hits: the title (case-folded), then the id (R-E1-28) ---
    # The one filler task inflates the project document's norm, so the task
    # documents are the hits; `Widget Zulu` (title sorts last raw) and
    # `widget Alfa` tie, and so do the two `Widget gamma` tasks.
    filler = " ".join(f"w{k:04d}" for k in range(400))

    def tie_board(tasks, path):
        return B([P("Inbox", "blue", "p-in")],
                 tasks + [T("Triage", "p-in", "Doing", filler, tid="t-fill")],
                 Path(path), PHASES)

    ttb = tie_board([T("Widget Zulu", "p-in", "Doing", tid="t-z1"),
                     T("widget Alfa", "p-in", "Doing", tid="t-a1")],
                    "boards/tie-title/board.json")
    tt_hits = hits_for("widget", mixed(lanes(("Inbox", "sky", ttb))))
    itb = tie_board([T("Widget gamma", "p-in", "Doing", tid="t-g2"),
                     T("Widget gamma", "p-in", "Doing", tid="t-g1")],
                    "boards/tie-id/board.json")
    it_hits = hits_for("widget", mixed(lanes(("Inbox", "sky", itb))))
    o["task_tie_case"] = {
        "note": "widget",
        "title_tie": {
            "titles": [h["title"] for h in tt_hits],
            "scores": [h["score"] for h in tt_hits],
            "equal": len({h["score"] for h in tt_hits}) == 1,
            "raw_order": sorted(h["title"] for h in tt_hits),
            "rows": [hit_row(h) for h in tt_hits],
            "all_scores": all_scores("widget", mixed(lanes(("Inbox", "sky", ttb)))),
        },
        "id_tie": {
            "ids": [h["task_id"] for h in it_hits],
            "positions": [h["position"] for h in it_hits],
            "scores": [h["score"] for h in it_hits],
            "equal": len({h["score"] for h in it_hits}) == 1,
            "rows": [hit_row(h) for h in it_hits],
        },
    }

    # -- 13. the singular counters (R-E1-26 b): one line, one link -----------
    snote = "Revisar el DNS\nhttps://dns.example.com"
    o["single_counts"] = {
        "note": snote,
        "lines": len(note_lines(snote)),
        "links": len(note_urls(snote)),
        "lines_kept": note_lines(snote),
        "toast": toast("Reindexado", "Ingest de datos", len(note_lines(snote)),
                       len(note_urls(snote))),
        "portal_lines": o["portal_append"]["lines"],
        "portal_links": o["portal_append"]["links"],
        "portal_toast": o["portal_append"]["toast"],
    }

    # -- 14. the undo puts the images back (R-E1-25), run for real -----------
    from taskboard.inbox import _images_back                  # noqa: E402
    ubase = Path(tempfile.mkdtemp(prefix="incd2-undo-"))
    ubdir = ubase / "images" / target.id
    ufolder = ubase / "inbox-images"
    ubdir.mkdir(parents=True)
    (ubdir / "api.png").write_bytes(b"png")
    renames = _images_back(ubdir, ufolder, ["api.png"], True)
    o["undo_images"] = {
        "renames": renames,
        "pad_copy_present": (ufolder / "api.png").exists(),
        "board_copy_present": (ubdir / "api.png").exists(),
        "pad_suffix": f"{ufolder.name}/api.png",
        "board_suffix": f"images/{target.id}/api.png",
    }
    # an image that failed to move back leaves the board copy in place (P-S-12)
    ubase2 = Path(tempfile.mkdtemp(prefix="incd2-undo2-"))
    ufolder2 = ubase2 / "inbox-images"
    o["undo_images"]["missing_name_renames"] = _images_back(
        ubase2 / "images" / target.id, ufolder2, ["gone.png"], True)

    # -- 15. the append's failure texts: the dump's words, `nothing filed.` (R-E1-29)
    name, exc = "Casa", OSError("disk full")
    o["notices"]["save_failed"] = f"{name} could not be saved: {exc} — nothing filed."
    o["notices"]["image_failed"] = f"An image could not be moved: {exc} — nothing filed."
    o["notices"]["unreadable"] = f"{name}'s file cannot be read — nothing filed."
    # R-E1-30: a target moved to the last phase is refused as R-E1-10 does
    o["other_board"]["done_notice"] = f"{o['other_board']['hits'][0]['title']} is " \
                                      "no longer open — nothing filed."
    # R-E1-31: the undo when the task is gone
    o["notices"]["undo_gone"] = f"{target.title} is gone — the note is back in the pad."

    return o


if __name__ == "__main__":
    out = main()
    text = json.dumps(out, indent=1, ensure_ascii=False)
    (HERE / "examples.json").write_text(text + "\n", encoding="utf-8")
    print(text)
