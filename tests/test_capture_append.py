"""incD2 — send a note to an existing task: the test cases, TC-5741..TC-5770
(batch 2026-12-11-batch-02 · US-5502 · HLR-5511..5515 · LLR-5511.1–5515.1).

The tester's case file, layer 0 and through the keys: the ranked list of open
tasks beside projects (`suggest.corpus` + `suggest.suggest`), the hit's text
(`app.hit_text` and `app.rail_rows`), the append (`inbox.append_note`), its
record (`inbox.append_entry_for`, `inbox.Inbox._entry`) and its undo
(`inbox.undo_append`), plus the keys `alt+o`, `alt+d`, `alt+u`, `alt+esc`/`n`,
`alt+a` and `d` driven through Textual's pilot on `TaskboardApp` over board files
written under `tmp_path`.

Every score, row, notice, count, notes text, image name and date is read from
`incD2/examples/examples.json` (produced by `examples/compute_examples.py`);
none is retyped and none is counted by hand. The two boards of the acceptance
tests are built from `examples.json`'s own `fixture` key, so a score quoted for
them is the score the same boards produce at layer 0. TODAY is the
requirements' frozen Friday 2026-12-11, frozen through the `models.date` /
`inbox.datetime` / `app.datetime` seams as `tests/test_holidays_app.py` does.

Every private seam is reached LAZILY inside the test body
(`importlib.import_module` + `getattr`): the file collects on the base tree and
each test fails RED on its own there — with a message when the name this
increment adds is absent, with an assertion when the base behaves differently.

The rail paints a row inside the rail's 48 cells (`rail_rows(shipped width 48)`);
a row longer than that is cut by the shipped truncation. The expected rows are
therefore compared through `painted()`, which applies the shipped cursor mark and
the shipped truncation to the example's row with Rich itself — never by counting
cells here.
"""
from __future__ import annotations

import importlib
import json
import os
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path

import pytest

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from taskboard import app as app_module
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD2"
                  / "examples" / "examples.json")
EX = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EX["today"])
NOW = datetime.fromisoformat(EX["today"] + "T09:30:00")
PHASES = EX["fixture"]["boards"][0]["phases"]          # the fixture's own phase list


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


class _Now(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    """Freeze the clock every expected value was computed at: the separator's
    `<Mon D>` (`inbox.datetime`), the record's `at` (`app.datetime`) and the
    board stamps (`models.date`)."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)
    for name in ("taskboard.inbox", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "datetime", _Now)


# --------------------------------------------------------------------------- #
# helpers — lazy seams, never a value retyped
# --------------------------------------------------------------------------- #
_MISSING = object()


def module(name: str):
    return importlib.import_module(f"taskboard.{name}")


def seam(name: str, attr: str):
    """A name this increment adds, or a failure saying it is not built yet (a
    missing name is a RED of its own; an import error would prove nothing)."""
    mod = module(name)
    obj = getattr(mod, attr, _MISSING)
    if obj is _MISSING:
        pytest.fail(f"taskboard.{name}.{attr} missing (not built yet)")
    return obj


def field(obj, name: str):
    """`obj.name`, or a failure — a document/hit without it is not built yet."""
    if not hasattr(obj, name):
        pytest.fail(f"{type(obj).__name__} has no {name!r} (not built yet)")
    return getattr(obj, name)


def mk_board(projects, tasks, path) -> Board:
    """A board from plain records (the shape `examples.json` `fixture` holds)."""
    def one_task(t: dict) -> Task:
        extra = {"id": t["id"]} if t.get("id") is not None else {}
        return Task(t["title"], project_id=t["project"], phase=t["phase"],
                    notes=t.get("notes", ""), start_date=t.get("start_date"),
                    due_date=t.get("due_date"), archived=t.get("archived", False),
                    **extra)

    return Board(
        [Project(p["name"], p["colour"], id=p["id"], archived=p.get("archived", False))
         for p in projects],
        [one_task(t) for t in tasks],
        Path(path), {}, list(PHASES))


def spec_board(spec) -> Board:
    return mk_board(spec["projects"], spec["tasks"], spec["path"])


def two_boards() -> list:
    """The two boards of `examples.json` `fixture` (Trabajo, Casa)."""
    return [(s["name"], s["colour"], spec_board(s)) for s in EX["fixture"]["boards"]]


def lanes_of(boards) -> list:
    return [(name, colour, board, "") for name, colour, board in boards]


def corpus_of(boards):
    return seam("suggest", "corpus")(lanes_of(boards), {})


def hits_in(note: str, corpus) -> list:
    # R-E3-8 split: the pad offers projects AND tasks, so this incD2 case uses
    # `suggest_all`; the shipped `suggest` is project-only.
    return seam("suggest", "suggest_all")(note, corpus)


def docs_of(corpus):
    """Every document the corpus holds, whichever half it keeps them in."""
    for attr in ("projects", "tasks", "docs", "task_docs"):
        value = getattr(corpus, attr, None)
        if isinstance(value, (list, tuple)):
            yield from value


def title_of(hit) -> str:
    return field(hit.doc, "task_title") if field(hit.doc, "kind") == "task" \
        else hit.doc.project_name


def row_of(hit) -> str:
    """The plain text `hit_text` paints for one hit (no rail prefix)."""
    return app_module.hit_text(hit).plain


def rail_note(title: str, options, chosen, hits_) -> object:
    return app_module.RailNote(title=title, images=0, options=options,
                               chosen=chosen, hits=hits_, links=0)


def rail_plain(notes, cur=0, width: int = 48) -> list:
    out = app_module.rail_rows(notes, cur, width, True, 0)
    rows = [x.rstrip() for x in out.plain.split("\n")]
    while rows and not rows[-1]:
        rows.pop()
    return rows


def painted(expected: str, width: int = 48) -> str:
    """What the rail paints for `expected`: the shipped cursor mark, then the
    shipped truncation to the rail's width — applied by Rich, never counted."""
    from rich.text import Text
    row = Text("\u258c" + expected, no_wrap=True)
    row.truncate(width, overflow="ellipsis")
    return row.plain


def task_spec(title: str, board: str = "Trabajo") -> dict:
    """The fixture record of a task, from `examples.json` (its id, its phase…)."""
    spec = next(b for b in EX["fixture"]["boards"] if b["name"] == board)
    return next(t for t in spec["tasks"] if t["title"] == title)


def project_id(name: str, board: str = "Casa") -> str:
    """A project's id on the fixture's board, from `examples.json`."""
    spec = next(b for b in EX["fixture"]["boards"] if b["name"] == board)
    return next(p["id"] for p in spec["projects"] if p["name"] == name)


def note_texts(pad: str) -> list:
    inbox = module("inbox")
    return [p.text for p in inbox.note_parts(pad) if p.is_note]


# ---- the store side, on board files under tmp_path ------------------------ #
def s_boards(root) -> dict:
    """The two boards of the fixture written under `root`, plus a pad images
    folder: {"boards": name→Board, "paths": name→Path, "pad": Path}."""
    root = Path(root)
    out = {"boards": {}, "paths": {}}
    for name, _colour, board in two_boards():
        spec = next(s for s in EX["fixture"]["boards"] if s["name"] == name)
        board.path = root / spec["path"]
        board.settings = fx.settings()
        board.save()
        out["boards"][name] = board
        out["paths"][name] = board.path
    out["pad"] = root / "inbox-images"
    out["pad"].mkdir(parents=True, exist_ok=True)
    return out


def reload_board(s: dict, name: str = "Trabajo") -> Board:
    return Board.load(s["paths"][name])


def set_notes(s: dict, title: str, notes: str, name: str = "Trabajo") -> Board:
    """The target's notes set on the board file, before the append."""
    board = reload_board(s, name)
    board.task_by_id(task_spec(title, name)["id"]).notes = notes
    board.save()
    return board


def target_of(s: dict, name: str = "Trabajo", live: bool = False):
    return seam("inbox", "DumpTarget")(s["paths"][name], name,
                                       s["boards"][name] if live else None)


def do_append(s: dict, task_id: str, note: str, name: str = "Trabajo",
              live: bool = False):
    return seam("inbox", "append_note")(target_of(s, name, live), task_id, note,
                                        s["pad"])


def entry_of(outcome, note: str, s: dict, name: str = "Trabajo") -> dict:
    return seam("inbox", "append_entry_for")(outcome, note, s["paths"][name], NOW)


def do_undo(entry: dict, s: dict, live=None):
    return seam("inbox", "undo_append")(entry, live, s["pad"])


def png(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


# ---- the app side, on the fixture's registry under tmp_path ---------------- #
def build_home(home: Path, boards=None, store=None) -> dict:
    """The boards as the app's registry under `home` (= `<Path.home()>/.taskboard`),
    with `people.json`, `marks.json` and (when `store` is given) `inbox.json`."""
    home.mkdir(parents=True, exist_ok=True)
    entries, paths = [], {}
    for name, colour, board in (boards if boards is not None else two_boards()):
        slug = "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")
        board.path = home / "boards" / (slug or "board") / "board.json"
        board.settings = fx.settings()
        board.save()
        entries.append({"id": board.path.parent.name, "name": name, "color": colour,
                        "path": str(board.path.resolve()),
                        "last_opened": "2026-12-01T07:00", "archived": False})
        paths[name] = board.path
    (home / "boards.json").write_text(
        json.dumps({"version": 1, "last": entries[0]["id"], "boards": entries},
                   indent=2), encoding="utf-8")
    (home / "people.json").write_text(json.dumps({"version": 1, "people": []}),
                                      encoding="utf-8")
    (home / "marks.json").write_text(json.dumps({"version": 1, "marks": []}),
                                     encoding="utf-8")
    (home / "inbox-images").mkdir(parents=True, exist_ok=True)
    if store is None:
        (home / "inbox.json").unlink(missing_ok=True)
    else:
        fx.write_store(home, dumped=store)
    return {"paths": paths, "home": home}


@asynccontextmanager
async def capture(home, pad: str | None = None, boards=None, cursor=None,
                  store=None):
    built = build_home(home, boards, store)
    app = fx.open_f_app()
    async with app.run_test(size=fx.W118) as pilot:
        await pilot.pause()
        if len(app.registry.active()) > 1:
            await fx.leave_home(pilot)      # the home closes; one board opens at once
        await fx.open_capture(pilot, app)
        if pad is not None:
            await fx.set_pad(pilot, app, pad, cursor=cursor)
        yield app, pilot, built


def rec(p: dict, title: str, name: str = "Trabajo") -> dict | None:
    return next((t for t in fx.tasks_of(p["paths"][name]) if t["title"] == title), None)


def arrow(app) -> str:
    """The cursor note's `→` row as painted."""
    return fx.rail_lines(app)[1]


# --------------------------------------------------------------------------- #
# the one-board fixtures the small cases build (examples.json was computed on
# exactly these boards; their numbers are the examples' numbers)
# --------------------------------------------------------------------------- #
def open_only_board() -> Board:
    return mk_board(
        [{"name": "Archivo", "colour": "blue", "id": "p-ar"}],
        [{"title": "Old golden set", "project": "p-ar", "phase": "Backlog",
          "id": "t-arch", "archived": True},
         {"title": "Old golden report", "project": "p-ar", "phase": PHASES[-1],
          "id": "t-done"},
         {"title": "Old golden review", "project": "p-ar", "phase": "Review",
          "id": "t-review"},
         {"title": "Review the contract", "project": "p-ar", "phase": "Backlog",
          "id": "t-neutral"}],
        "boards/old/board.json")


def none_open_board() -> Board:
    return mk_board(
        [{"name": "Archivo", "colour": "blue", "id": "p-ar"}],
        [{"title": "Old golden set", "project": "p-ar", "phase": "Backlog",
          "id": "t-arch", "archived": True},
         {"title": "Review the contract", "project": "p-ar", "phase": "Backlog",
          "id": "t-neutral"}],
        "boards/old2/board.json")


def weights_board() -> Board:
    return mk_board(
        [{"name": "Muelles", "colour": "blue", "id": "p-mu"},
         {"name": "Nevera", "colour": "lime", "id": "p-ne"},
         {"name": "Trastero", "colour": "pink", "id": "p-tr"}],
        [{"title": "Ruedas", "project": "p-mu", "phase": "Doing", "notes": "invierno"},
         {"title": "Invierno", "project": "p-ne", "phase": "Doing", "notes": "ruedas"},
         {"title": "Coche", "project": "p-tr", "phase": "Doing", "notes": "@maria ruedas"}],
        "boards/taller/board.json")


def tie_board() -> Board:
    return mk_board(
        [{"name": "Ingest de datos", "colour": "indigo", "id": "p-ing"},
         {"name": "The", "colour": "lime", "id": "p-the"}],
        [{"title": "Reindexar el ingest", "project": "p-ing", "phase": "Doing",
          "id": "t-ing"},
         {"title": "Reindexar el ingest", "project": "p-the", "phase": "Doing",
          "id": "t-the"}],
        "boards/tie/board.json")


def tie_board_with(tasks, path) -> Board:
    filler = " ".join(f"w{k:04d}" for k in range(400))
    return mk_board(
        [{"name": "Inbox", "colour": "blue", "id": "p-in"}],
        list(tasks) + [{"title": "Triage", "project": "p-in", "phase": "Doing",
                        "notes": filler, "id": "t-fill"}],
        path)


def hostile_board() -> Board:
    return mk_board(
        [{"name": "Inbox", "colour": "blue", "id": "p-in"}],
        [{"title": "Widget delta", "project": "p-in", "phase": "Doing", "id": "t-ok"},
         {"title": "Widget gamma", "project": "p-in", "phase": "Doing", "id": 123},
         {"title": "Widget epsilon", "project": "p-in", "phase": "Doing",
          "id": "../../escaped"}],
        "boards/hostile/board.json")


def orphan_board() -> Board:
    return mk_board(
        [{"name": "Taller", "colour": "blue", "id": "p-tal"}],
        [{"title": "Revisar el widget", "project": "p-ghost", "phase": "Doing",
          "notes": "revisar los bordes", "id": "t-orphan"},
         {"title": "Pintar el widget", "project": None, "phase": "Doing",
          "notes": "pintar la carcasa", "id": "t-stand"}],
        "boards/orphan/board.json")


def standalone_board() -> Board:
    return mk_board(
        [{"name": "Taller", "colour": "blue", "id": "p-tal"}],
        [{"title": "Revisar el widget", "project": None, "phase": "Doing",
          "notes": "los bordes", "id": "t-stand"}],
        "boards/stand/board.json")


# --------------------------------------------------------------------------- #
# HLR-5511 — the list scores open tasks beside projects
# --------------------------------------------------------------------------- #
def test_TC_5741_only_open_tasks_are_offered():
    """TC-5741 (LLR-5511.1/1../6): on `open_only`'s board the open task
    `Old golden review` (in `Review`) and the project `Archivo` are offered and
    the archived `Old golden set` and the `Done` `Old golden report` appear in no
    row; the `standalone_case` task (no project) is offered as
    `add to: … · no project`; the `orphan_case` task whose `project_id` names no
    project is a standalone document too, beside the truly standalone one; with
    every task archived the rail is `· loose — stays here` and nothing else
    (incD4 R-E1-18). NC: include an archived task in the documents."""
    got = hits_in(EX["open_only"]["note"], corpus_of([("Clientes", "sky", open_only_board())]))
    assert [field(h.doc, "kind") for h in got] == [h["kind"] for h in EX["open_only"]["hits"]], \
        [(field(h.doc, "kind"), title_of(h)) for h in got]
    assert [title_of(h) for h in got] == EX["open_only"]["offered"]
    assert [row_of(h) for h in got] == EX["open_only"]["rows"]
    rows = "\n".join(row_of(h) for h in got)
    for title in EX["open_only"]["excluded"]:
        assert title not in rows, f"the rail offers {title!r}: {rows!r}"

    solo = hits_in(EX["standalone_case"]["note"],
                   corpus_of([("Solo", "sky", standalone_board())]))
    assert [row_of(h) for h in solo] == EX["standalone_case"]["rows"]
    # a standalone Doc keeps project_name "" by design; the requirement's text is
    # `no project` (R-E1-27), rendered by hit_text — compare the rendered value.
    assert [(title_of(h), h.doc.project_name or "no project", h.score) for h in solo] == \
        [(h["title"], h["project"], h["score"]) for h in EX["standalone_case"]["hits"]]
    assert field(solo[0].doc, "kind") == EX["standalone_case"]["chosen_kind"]

    orphan = hits_in(EX["orphan_case"]["note"],
                     corpus_of([("Solo", "sky", orphan_board())]))
    assert [row_of(h) for h in orphan] == EX["orphan_case"]["rows"]
    assert [(title_of(h), h.doc.project_name or "no project", h.score) for h in orphan] == \
        [(h["title"], h["project"], h["score"]) for h in EX["orphan_case"]["hits"]]

    dead = hits_in(EX["open_only"]["note"],
                   corpus_of([("Clientes", "sky", none_open_board())]))
    assert dead == []
    loose = rail_plain([rail_note(EX["open_only"]["note"], [None], None, [])])
    # incD4 R-E1-18 / LLR-5537.3 supersede incD2's `→ + new project` and its
    # reason line: a loose note reads `· loose — stays here` and nothing else
    assert loose[1] == painted("  · loose — stays here")
    assert len(loose) == 2, loose


def test_TC_5742_the_weights_title_notes_people():
    """TC-5742 (LLR-5511.2/1../3): note `ruedas` on `weights_case`'s board — the
    task with the word in its title ranks above the one with it in its notes
    (0.4204 above 0.181), and the `Coche` task's weighted counts are
    `{"@maria": 2, "coche": 2, "rueda": 1}`. NC: weigh a note word like a title
    word (the two scores collide)."""
    corpus = corpus_of([("Taller", "sky", weights_board())])
    got = hits_in(EX["weights_case"]["note"], corpus)
    assert [row_of(h) for h in got] == EX["weights_case"]["rows"]
    assert [title_of(h) for h in got] == [h["title"] for h in EX["weights_case"]["hits"]]
    assert [h.score for h in got] == [h["score"] for h in EX["weights_case"]["hits"]]
    assert got[0].score > got[1].score, (got[0].score, got[1].score)

    docs = list(docs_of(corpus))
    coche = [d for d in docs if getattr(d, "task_title", None) == "Coche"]
    assert coche, f"no task document for Coche: {[getattr(d, 'project_name', None) for d in docs]}"
    assert dict(coche[0].tf) == EX["weights_case"]["coche_tf"]


def test_TC_5743_one_list_ties_project_first(monkeypatch):
    """TC-5743 (LLR-5511.3/1../6): one list over both corpora — a project before
    a task on a tie, then the shipped order and, for two tasks, the title
    case-folded and then the id. The four documents of `tie_case` (read with the
    cap lifted, as the example computed them) come in `all_scores`' order; the
    capped list is `rows`; on `task_tie_case` `widget Alfa` beats `Widget Zulu`
    (the raw titles sort the other way) and `t-g1` beats `t-g2` at the equal
    score while their board positions are 1 and 0. NC: sort by the shipped key
    alone."""
    sg = module("suggest")
    # the tie fixture `examples.json` computed on: tie_board() (The, Ingest de datos)
    boards = [("Trabajo", "sky", tie_board())]
    corpus = corpus_of(boards)
    monkeypatch.setattr(sg, "MAX_HITS", len(EX["tie_case"]["all_scores"]))
    full = hits_in(EX["tie_case"]["note"], corpus)
    assert [(field(h.doc, "kind"), title_of(h), h.doc.project_name, h.score)
            for h in full] == [tuple(r) for r in EX["tie_case"]["all_scores"]]

    monkeypatch.setattr(sg, "MAX_HITS", EX["cuts"]["MAX_HITS"])
    got = hits_in(EX["tie_case"]["note"], corpus)
    assert [row_of(h) for h in got] == EX["tie_case"]["rows"]

    tt = tie_board_with([{"title": "Widget Zulu", "project": "p-in", "phase": "Doing",
                          "id": "t-z1"},
                         {"title": "widget Alfa", "project": "p-in", "phase": "Doing",
                          "id": "t-a1"}], "boards/tie-title/board.json")
    tt_hits = [h for h in hits_in(EX["task_tie_case"]["note"],
                                  corpus_of([("Inbox", "sky", tt)]))
               if field(h.doc, "kind") == "task"]
    tie = EX["task_tie_case"]["title_tie"]
    assert [title_of(h) for h in tt_hits] == tie["titles"]
    assert [h.score for h in tt_hits] == tie["scores"]
    assert sorted(title_of(h) for h in tt_hits) == tie["raw_order"]
    assert [row_of(h) for h in tt_hits] == tie["rows"]

    it = tie_board_with([{"title": "Widget gamma", "project": "p-in", "phase": "Doing",
                          "id": "t-g2"},
                         {"title": "Widget gamma", "project": "p-in", "phase": "Doing",
                          "id": "t-g1"}], "boards/tie-id/board.json")
    it_hits = [h for h in hits_in(EX["task_tie_case"]["note"],
                                  corpus_of([("Inbox", "sky", it)]))
               if field(h.doc, "kind") == "task"]
    idt = EX["task_tie_case"]["id_tie"]
    assert [field(h.doc, "task_id") for h in it_hits] == idt["ids"]
    assert [field(h.doc, "position") for h in it_hits] == idt["positions"]
    assert [h.score for h in it_hits] == idt["scores"]
    assert [row_of(h) for h in it_hits] == idt["rows"]


def test_TC_5744_at_most_three_hits(monkeypatch):
    """TC-5744 (LLR-5511.4/1,/2): on the fixture's two boards the note
    `pintar las paredes del baño antes del viernes` has four documents at or
    above `LOW` and the list keeps exactly three, best first (`kept`). NC: keep
    every hit (the fourth row appears)."""
    sg = module("suggest")
    corpus = corpus_of(two_boards())
    monkeypatch.setattr(sg, "MAX_HITS", len(EX["cap_case"]["all_scores"]))
    every = hits_in(EX["cap_case"]["note"], corpus)
    assert len(every) == EX["cap_case"]["at_or_above_low"], \
        [(title_of(h), h.score) for h in every]

    monkeypatch.setattr(sg, "MAX_HITS", EX["cuts"]["MAX_HITS"])
    kept = hits_in(EX["cap_case"]["note"], corpus)
    assert len(kept) == EX["cap_case"]["kept_count"]
    assert [row_of(h) for h in kept] == EX["cap_case"]["kept"]


def test_TC_5745_an_unreadable_board_is_left_out():
    """TC-5745 (LLR-5511.5/1,/2): one of two boards whose file is missing — no
    row names it, the readable board's task is still offered, and the head ends
    `1 board not read`. NC: drop `corpus`'s `if board is None: continue` (the
    build raises)."""
    lanes = lanes_of(two_boards()[:1]) + [("Casa", "violet", None, "file missing")]
    corpus = seam("suggest", "corpus")(lanes, {})
    got = hits_in(EX["append"]["note"], corpus)
    assert got, "the readable board offers no document at all"
    assert all(h.doc.board_name != "Casa" for h in got), \
        [h.doc.board_name for h in got]
    assert any(field(h.doc, "kind") == "task" for h in got), \
        "the readable board's open task is not offered"
    unread = sum(1 for lane in lanes if lane[2] is None)
    # incD4's capture_head signature (LLR-5538.1, E3-incD4-7): notes, to file,
    # waiting, loose, unread, width
    head = app_module.capture_head(1, 0, 0, 0, unread, 120).plain
    assert head.startswith("CAPTURE"), head
    assert head.endswith(f"{unread} board not read"), head


# --------------------------------------------------------------------------- #
# HLR-5512 — a task hit is readable and selectable
# --------------------------------------------------------------------------- #
def _scored(note: str) -> str:
    nt = seam("inbox", "note_task")(note)
    return nt.title + "\n" + nt.notes


def test_TC_5746_a_task_hit_reads_add_to():
    """TC-5746 (LLR-5512.1/1../3): `add to: <title> · <project> <cue>` for a task
    hit — the `→` row, the `or` row and the reason row of the fixture's
    `task_beats_project` note, the project's name (never the board's chip); a
    standalone task reads `no project`. NC: draw the board's chip instead of the
    project's name."""
    corpus = corpus_of(two_boards())
    scored = _scored(EX["task_beats_project"]["note"])
    assert scored == EX["task_beats_project"]["scored_text"]
    got = hits_in(scored, corpus)
    assert [row_of(h) for h in got] == [h["row"] for h in EX["task_beats_project"]["hits"]]
    rows = rail_plain([rail_note(EX["task_beats_project"]["note"].split("\n")[0],
                                 got, got[0], got)])
    assert rows[1] == painted(EX["task_beats_project"]["destination_row"])
    assert rows[2] == painted(EX["task_beats_project"]["why_row"])
    assert rows[3] == painted(EX["task_beats_project"]["or_row"])

    solo = hits_in(EX["standalone_case"]["note"],
                   corpus_of([("Solo", "sky", standalone_board())]))
    assert [row_of(h) for h in solo] == EX["standalone_case"]["rows"]


def test_TC_5747_a_project_hit_reads_as_today():
    """TC-5747 (LLR-5512.2/1,/2): a project hit keeps `<project> · <board> <cue>`
    — the `or` row's project of the note above, and the tie fixture's first row
    `The · Trabajo ▰▰▰`. NC: paint a project hit in the task form."""
    corpus = corpus_of(two_boards())
    got = hits_in(_scored(EX["task_beats_project"]["note"]), corpus)
    project = [h for h in got if field(h.doc, "kind") == "project"]
    assert project, [(field(h.doc, "kind"), title_of(h)) for h in got]
    assert row_of(project[0]) == EX["task_beats_project"]["hits"][1]["row"]

    tie = hits_in(EX["tie_case"]["note"], corpus_of([("Trabajo", "sky", tie_board())]))
    assert row_of(tie[0]) == EX["tie_case"]["rows"][0]


async def test_TC_5748_alt_o_walks_every_hit(home):
    """TC-5748 (LLR-5512.3/1../4): `alt+o` walks the note's `→` row through its
    hits one at a time — two tasks of one project are two options — and wraps
    after the last (`two_tasks_same_project.destination_rows`). NC: key an option
    by (board, project) as today (the second `alt+o` cannot reach the second
    task)."""
    rows = EX["two_tasks_same_project"]["destination_rows"]
    async with capture(home, pad=EX["two_tasks_same_project"]["note"]) as (app, pilot, p):
        seen = [arrow(app)]
        for _ in range(len(rows)):
            await fx.press(pilot, "alt+o")
            await pilot.pause()
            seen.append(arrow(app))
        assert seen[:len(rows)] == [painted(r) for r in rows], seen
        assert seen[-1] == painted(rows[0]), seen


# --------------------------------------------------------------------------- #
# HLR-5513 — alt+d appends the note to the chosen task
# --------------------------------------------------------------------------- #
def test_TC_5749_the_separator_and_the_lines_are_appended(tmp_path):
    """TC-5749 (LLR-5513.1/1../3): the append writes the separator line and the
    note's lines after one newline (`append.notes_after`, `append.block`); empty
    notes get the block alone; notes ending in `\\n` keep their tail, and a
    whitespace-only tail comes back whole. NC: append the lines without the
    separator."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    note = EX["append"]["note"]

    s = s_boards(tmp_path / "one")
    out = do_append(s, tid, note)
    assert out.ok, out.notice
    assert out.block == "\n".join(EX["append"]["block"])   # examples store the block's lines
    assert reload_board(s).task_by_id(tid).notes == EX["append"]["notes_after"]

    s2 = s_boards(tmp_path / "empty")
    set_notes(s2, title, EX["append_empty"]["notes_before"])
    out2 = do_append(s2, tid, note)
    assert out2.ok, out2.notice
    assert out2.block == "\n".join(EX["append_empty"]["block"])
    assert reload_board(s2).task_by_id(tid).notes == EX["append_empty"]["notes_after"]
    assert EX["append_empty"]["equals_block"] is True
    assert reload_board(s2).task_by_id(tid).notes == "\n".join(EX["append_empty"]["block"])

    s3 = s_boards(tmp_path / "tail")
    set_notes(s3, title, EX["tail_case"]["notes_before"])
    out3 = do_append(s3, tid, note)
    assert reload_board(s3).task_by_id(tid).notes == EX["tail_case"]["notes_after"]
    assert reload_board(s3).task_by_id(tid).notes.endswith(
        out3.block) == EX["tail_case"]["ends_with_block"]
    u3 = do_undo(entry_of(out3, note, s3), s3)
    assert u3.state == "undone", u3
    assert reload_board(s3).task_by_id(tid).notes == EX["tail_case"]["notes_after_undo"]

    s4 = s_boards(tmp_path / "plain")
    set_notes(s4, title, EX["tail_case"]["plain_before"])
    out4 = do_append(s4, tid, note)
    assert reload_board(s4).task_by_id(tid).notes == EX["tail_case"]["plain_after"]
    u4 = do_undo(entry_of(out4, note, s4), s4)
    assert u4.state == "undone", u4
    assert reload_board(s4).task_by_id(tid).notes == EX["tail_case"]["plain_after_undo"]


async def test_TC_5750_the_note_leaves_the_pad(home):
    """TC-5750 (LLR-5513.2/1,/2): a pad of eleven notes loses the filed one (the
    head reads `10 notes`) and its text is in no note of the pad. NC: leave the
    note in the pad."""
    note = EX["append"]["note"]
    pad = "\n____\n".join([note] + [f"nota de relleno {i}" for i in range(10)])
    count = len(note_texts(pad))
    assert count > 1
    async with capture(home, pad=pad, cursor=(0, 0)) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert note not in fx.pad_of(app).text, fx.messages(app)
        assert note not in note_texts(fx.pad_of(app).text)
        assert f"{count - 1} note" in fx.head(app), fx.head(app)
        got = rec(p, EX["append"]["target_title"])
        assert got is not None and got["notes"] == EX["append"]["notes_after"], \
            (got, fx.messages(app))


def test_TC_5751_images_go_to_the_task(tmp_path):
    """TC-5751 (LLR-5513.3/1../4): the note's image is copied into the task's own
    `images/<task id>/` on the board (not the pad's path), with the pad copy's
    bytes; a folder already holding `api.png` gives `api (2).png` then
    `api (3).png` and never overwrites the old file. NC: append the pad's
    path."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")
    s = s_boards(tmp_path / "copy")
    png(s["pad"] / name, data)
    out = do_append(s, tid, EX["append_images"]["note"])
    assert out.ok, out.notice
    assert out.images == EX["append_images"]["image_names"]
    task = reload_board(s).task_by_id(tid)
    assert [Path(p).name for p in task.images] == EX["append_images"]["image_names"]
    image = Path(task.images[0])
    assert image.is_file() == EX["append_images"]["file_exists"]
    assert image.read_bytes() == data
    assert image.relative_to(s["paths"]["Trabajo"].parent).as_posix() == \
        EX["append_images"]["image_after_suffix"]
    assert image.parent.parent.name == "images"

    s2 = s_boards(tmp_path / "existing")
    png(s2["pad"] / name, data)
    folder = s2["paths"]["Trabajo"].parent / "images" / tid
    folder.mkdir(parents=True)
    (folder / EX["existing_folder"]["first"]).write_bytes(
        EX["existing_folder"]["old_bytes"].encode("utf-8"))
    out1 = do_append(s2, tid, EX["append_images"]["note"])
    assert out1.ok, out1.notice
    # R-E5-2 removes the pad copy once the filing succeeds; a second filing
    # starts from its own copy of the image
    png(s2["pad"] / name, data)
    out2 = do_append(s2, tid, EX["append_images"]["note"])
    assert out2.ok, out2.notice
    names = [Path(p).name for p in reload_board(s2).task_by_id(tid).images]
    # the pre-existing api.png is the board's own file, not one of the task's two copies
    assert names == [EX["existing_folder"]["second"], EX["existing_folder"]["third"]]
    assert (folder / EX["existing_folder"]["first"]).read_bytes() == \
        EX["existing_folder"]["old_bytes"].encode("utf-8")
    assert EX["existing_folder"]["nothing_overwritten"] is True


def test_TC_5752_urls_go_to_the_links(tmp_path):
    """TC-5752 (LLR-5513.4/1../3): the URLs inside the note's sentence go to the
    task's `urls` in order and the line stays whole; a URL the task already
    holds is not added twice. NC: add a URL the task already holds."""
    title = EX["append_urls"]["task"]
    tid = task_spec(title)["id"]
    s = s_boards(tmp_path / "urls")
    out = do_append(s, tid, EX["append_urls"]["note"])
    assert out.ok, out.notice
    task = reload_board(s).task_by_id(tid)
    assert task.urls == EX["append_urls"]["urls"]
    assert out.urls == EX["append_urls"]["urls"]
    assert out.block.split("\n")[1:] == EX["append_urls"]["lines_kept"]

    s2 = s_boards(tmp_path / "skip")
    board = reload_board(s2)
    board.task_by_id(tid).urls = list(EX["skip_existing"]["task_urls_before"])
    board.save()
    out2 = do_append(s2, tid, EX["append_urls"]["note"])
    assert out2.ok, out2.notice
    task2 = reload_board(s2).task_by_id(tid)
    assert task2.urls == EX["skip_existing"]["task_urls_before"] + \
        EX["skip_existing"]["urls_appended"]


def test_TC_5753_at_most_fifty_urls(tmp_path):
    """TC-5753 (LLR-5513.5/1../3): a note of 51 URL-only lines — `note_urls` gives
    all 51 (uncapped), the task's `urls` gains exactly 50, the 51st is not among
    them and its line stays in the block. NC: add every URL."""
    total = EX["url_cap"]["note_urls"]
    first = EX["url_cap"]["fifty_first"]
    urls = [first.replace("doc-51", f"doc-{k}") for k in range(1, total + 1)]
    note = "\n".join([EX["url_cap"]["block"][1], EX["url_cap"]["block"][2], *urls])
    assert len(module("inbox").note_urls(note)) == total

    tid = task_spec(EX["append_urls"]["task"])["id"]
    s = s_boards(tmp_path / "cap")
    out = do_append(s, tid, note)
    assert out.ok, out.notice
    task = reload_board(s).task_by_id(tid)
    assert len(out.urls) == EX["url_cap"]["added"]
    assert out.urls == urls[:EX["url_cap"]["added"]]
    assert (first in task.urls) == EX["url_cap"]["fifty_first_added"]
    assert out.block == "\n".join(EX["url_cap"]["block"])
    assert (first in out.block) == EX["url_cap"]["block_keeps_fifty_first_line"]


def test_TC_5754_the_task_keeps_its_own_fields(tmp_path):
    """TC-5754 (LLR-5513.6/1,/2): the append leaves the target's phase, start
    date, due date and project alone and adds no task to the board. NC: create
    the note as a new task as well."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    s = s_boards(tmp_path / "fields")
    before = len(fx.tasks_of(s["paths"]["Trabajo"]))
    assert before == EX["append"]["tasks_in_board"]
    out = do_append(s, tid, EX["append"]["note"])
    assert out.ok, out.notice
    task = reload_board(s).task_by_id(tid)
    assert (task.phase, task.start_date, task.due_date, task.project_id) == (
        EX["append"]["phase"], EX["append"]["start_date"],
        EX["append"]["due_date"], EX["append"]["project_after"])
    assert len(fx.tasks_of(s["paths"]["Trabajo"])) == EX["append"]["tasks_in_board"]
    assert out.task is not None and out.task.id == tid


async def test_TC_5755_the_toast_text(home):
    """TC-5755 (LLR-5513.7/1../5): the toast `Added to <title> · <project> —
    <N> lines, <K> links · alt+u undo`, N the block's lines minus the separator,
    both words singular at 1, and `no project` for a standalone target. Covers
    the append (3 lines, 0 links), the URL note (2 lines, 2 links), a URL-only
    third line (2 lines, 1 link), the singular pair (1 line, 1 link) and the
    standalone task. NC: name the board where the project belongs."""
    two = two_boards()

    async with capture(home, pad=EX["append"]["note"], boards=two) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["append"]["toast"]), fx.messages(app)

    async with capture(home, pad=EX["append_urls"]["note"], boards=two) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["append_urls"]["toast"]), fx.messages(app)

    async with capture(home, pad=EX["portal_append"]["note"], boards=two) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["portal_append"]["toast"]), fx.messages(app)

    # the case's counts (1 line, 1 link): the example's note hits `Reindexado`
    # (its title plus a URL-only line, E5-D2-4)
    single = EX["single_counts"]["note"]
    async with capture(home, pad=single, boards=two) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["single_counts"]["toast"]), fx.messages(app)

    solo = [("Solo", "sky", standalone_board())]
    standalone_note = "\n".join([EX["standalone_case"]["hits"][0]["title"]]
                                + EX["append"]["block"][2:])
    async with capture(home, pad=standalone_note, boards=solo) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["standalone_append"]["toast"]), fx.messages(app)


def test_TC_5756_control_characters_leave_the_lines(tmp_path):
    """TC-5756 (LLR-5513.8/1,/2): a control character in the note's title line is
    removed from the appended block; no appended line holds a character below
    0x20. NC: append the note verbatim."""
    s = s_boards(tmp_path / "controls")
    tid = task_spec(EX["append"]["target_title"])["id"]
    out = do_append(s, tid, EX["append_controls"]["note"])
    assert out.ok, out.notice
    assert out.block == "\n".join(EX["append_controls"]["block"])
    assert any(ord(ch) < 0x20 for line in out.block.split("\n") for ch in line) is \
        EX["append_controls"]["has_control"]
    assert reload_board(s).task_by_id(tid).notes == \
        EX["append"]["notes_before"] + "\n" + "\n".join(EX["append_controls"]["block"])


async def test_TC_5757_a_project_option_still_dumps(home):
    """TC-5757 (LLR-5513.9/1../3): a note whose chosen option is a project dumps a
    new task into it as today — the fixture's `Casa` board goes from six tasks to
    seven, the note leaves the pad and the shipped toast reads
    `Dumped → Huerta · Casa   ·   alt+u undo`. NC: branch a project hit into the
    append."""
    note = EX["huerta"]["note"]
    title = note.split("\n")[0]
    async with capture(home, pad=note) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        got = rec(p, title, "Casa")
        assert got is not None, fx.messages(app)
        assert got["project_id"] == project_id(EX["huerta"]["hits"][0]["project"])
        assert len(fx.tasks_of(p["paths"]["Casa"])) == EX["huerta"]["tasks_in_board"] + 1
        assert title not in fx.pad_of(app).text
        assert fx.notified(app, EX["huerta"]["dump_toast"]), fx.messages(app)


def test_TC_5765_the_failure_notices(tmp_path, monkeypatch):
    """TC-5765 (LLR-5513.10/1../5): the append's failure paths word the shipped
    dump's notice with `— nothing filed.` — the board write, the image move, the
    target's read and the target's change while filing — and an escaped `OSError`
    keeps its `str(exc)`; in each case the note's task is unchanged, no copied
    image stays and the board file is not written. A save failure on the OPEN
    board restores the task in memory too. NC: word it `— nothing dumped.`"""
    import shutil as shutil_mod

    boards_mod = module("boards")
    inbox_mod = module("inbox")
    title = EX["other_board"]["hits"][0]["title"]
    tid = task_spec(title, "Casa")["id"]
    note = EX["append"]["note"]

    def before_of(s):
        board = reload_board(s, "Casa")
        return (s["paths"]["Casa"].read_bytes(), board.task_by_id(tid).notes,
                list(board.task_by_id(tid).images),
                board.task_by_id(tid).phase)

    # /1 the board write fails (the other board's atomic save)
    s = s_boards(tmp_path / "save")
    was = before_of(s)
    with monkeypatch.context() as m:
        def boom(self):
            raise OSError("disk full")
        m.setattr(Board, "save_atomic", boom)
        out = do_append(s, tid, note, "Casa")
    assert out.ok is False, out
    assert out.notice == EX["notices"]["save_failed"], out.notice
    assert before_of(s) == was

    # /2 the image move fails
    s = s_boards(tmp_path / "image")
    png(s["pad"] / EX["append_images"]["image_names"][0],
        EX["append_images"]["file_bytes"].encode("latin-1"))
    was = before_of(s)
    with monkeypatch.context() as m:
        def no_copy(*a, **kw):
            raise OSError("disk full")
        m.setattr(shutil_mod, "copy2", no_copy)
        m.setattr(shutil_mod, "copyfile", no_copy)
        out = do_append(s, tid, EX["append_images"]["note"], "Casa")
    assert out.ok is False, out
    assert out.notice == EX["notices"]["image_failed"], out.notice
    assert before_of(s) == was
    assert not (s["paths"]["Casa"].parent / "images" / tid / "api.png").exists()

    # /3 the target's file cannot be read
    s = s_boards(tmp_path / "unreadable")
    s["paths"]["Casa"].write_text("{not json", encoding="utf-8")
    was = s["paths"]["Casa"].read_bytes()
    out = do_append(s, tid, note, "Casa")
    assert out.ok is False, out
    assert out.notice == EX["notices"]["unreadable"], out.notice
    assert s["paths"]["Casa"].read_bytes() == was

    # /4 the target's board changes while filing
    s = s_boards(tmp_path / "changed")
    was = before_of(s)
    real = boards_mod.peek_board
    state = {"done": False}

    def racing(path):
        board = real(path)
        if not state["done"] and Path(path).resolve() == s["paths"]["Casa"].resolve():
            state["done"] = True
            data = json.loads(s["paths"]["Casa"].read_text(encoding="utf-8"))
            data["tasks"].append({"id": "tx1", "title": "Racer", "phase": PHASES[0]})
            s["paths"]["Casa"].write_text(json.dumps(data, indent=2), encoding="utf-8")
        return board

    with monkeypatch.context() as m:
        m.setattr(boards_mod, "peek_board", racing)
        m.setattr(inbox_mod, "peek_board", racing, raising=False)
        out = do_append(s, tid, note, "Casa")
    assert state["done"], "the append read no fresh copy of the target board"
    assert out.ok is False, out
    assert out.notice == EX["notices"]["changed_while_filing"], out.notice
    assert "tx1" in fx.task_ids(s["paths"]["Casa"]), "the foreign write was lost"
    assert reload_board(s, "Casa").task_by_id(tid).notes == was[1]

    # /5 an OSError escaping the store keeps its str
    s = s_boards(tmp_path / "outer")
    was = before_of(s)
    with monkeypatch.context() as m:
        def no_lock(*a, **kw):
            raise OSError("disk full")
        m.setattr(inbox_mod, "file_lock", no_lock, raising=False)
        m.setattr(boards_mod, "file_lock", no_lock, raising=False)
        out = do_append(s, tid, note, "Casa")
    assert out.ok is False, out
    assert out.notice == EX["notices"]["outer_os_error"], out.notice
    assert before_of(s) == was

    # /1b a save failure on the OPEN board (its atomic save) restores the task in memory
    s = s_boards(tmp_path / "open")
    open_title = EX["append"]["target_title"]
    open_tid = task_spec(open_title)["id"]
    open_live = reload_board(s)
    was_notes = open_live.task_by_id(open_tid).notes
    with monkeypatch.context() as m:
        def no_save(self):
            raise OSError("disk full")
        m.setattr(Board, "save_atomic", no_save)
        out = do_append(s, open_tid, note, "Trabajo", live=True)
    assert out.ok is False, out
    assert out.notice == EX["notices"]["save_failed"].replace("Casa", "Trabajo")
    assert open_live.task_by_id(open_tid).notes == was_notes
    assert reload_board(s).task_by_id(open_tid).notes == was_notes


async def test_TC_5766_the_review_list_appends(home, monkeypatch):
    """TC-5766 (LLR-5513.11/1,/2): `alt+a`, both rows checked, `d` — a task row
    appends through the same path (the target's notes gain the block), a
    different project's row is unaffected, the board still holds seven tasks and
    the documents are rebuilt once. NC: let the review list create a new task for
    a task option."""
    note = EX["append"]["note"]
    pad = note + "\n____\n" + EX["append_urls"]["note"]
    real_corpus = getattr(app_module, "corpus", None)
    calls: list = []

    def counting(*a, **kw):
        calls.append(1)
        if real_corpus is None:
            pytest.fail("taskboard.app.corpus missing (not built yet)")
        return real_corpus(*a, **kw)
    monkeypatch.setattr(app_module, "corpus", counting, raising=False)
    async with capture(home, pad=pad) as (app, pilot, p):
        await fx.press(pilot, "alt+a")
        await pilot.pause()
        lists = [s for s in app.screen_stack if type(s).__name__ == "ReviewList"]
        assert lists, fx.screen_names(app)
        review = lists[-1]
        for i, on in enumerate(list(review.on)):
            if on:
                continue
            while review.sel < i:
                await fx.press(pilot, "down")
            await fx.press(pilot, "space")
        assert review.on == [True] * len(review.on), review.on
        calls.clear()
        await fx.press(pilot, "d")
        await pilot.pause(0.4)
        got = rec(p, EX["append"]["target_title"])
        assert got is not None, fx.messages(app)
        assert got["notes"] == EX["append"]["notes_after"]
        urls = rec(p, EX["append_urls"]["task"])
        assert urls is not None and urls["urls"] == EX["append_urls"]["urls"]
        assert len(fx.tasks_of(p["paths"]["Trabajo"])) == EX["append"]["tasks_in_board"]
        assert len(calls) == 1, f"the batch rebuilt the documents {len(calls)} times"


async def test_TC_5770_a_missing_image_is_reported(home, tmp_path):
    """TC-5770 (LLR-5513.12/1../3): a note naming `gone.png` with no such file in
    the pad's folder — the block keeps the `img:` line, the task gains no image,
    and the dump's `N image(s) not found: <names>` notice is shown beside the
    append's toast. NC: drop the notice (or the line)."""
    tid = task_spec(EX["append_urls"]["task"])["id"]
    s = s_boards(tmp_path / "missing")
    out = do_append(s, tid, EX["missing_image"]["note"])
    assert out.ok, out.notice
    assert out.block == "\n".join(EX["missing_image"]["block"])
    assert ("gone.png" in out.block) is EX["missing_image"]["block_keeps_line"]
    assert out.missing == EX["missing_image"]["missing"]
    assert reload_board(s).task_by_id(tid).images == EX["missing_image"]["images_after"]

    async with capture(home, pad=EX["missing_image"]["note"]) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        assert fx.notified(app, EX["missing_image"]["notice"]), fx.messages(app)


# --------------------------------------------------------------------------- #
# HLR-5514 — alt+u removes exactly what an append added
# --------------------------------------------------------------------------- #
def test_TC_5758_undo_removes_the_block(tmp_path):
    """TC-5758 (LLR-5514.1/1../3): after the append the notes end with the block;
    the undo cuts the separator, the lines and the newline before them, leaving
    the notes exactly as they were; the notes' tail comes back whole. NC: leave
    the separator behind."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    note = EX["append"]["note"]
    s = s_boards(tmp_path / "undo")
    out = do_append(s, tid, note)
    assert out.ok, out.notice
    notes = reload_board(s).task_by_id(tid).notes
    assert notes.endswith("\n".join(EX["append"]["block"])) is \
        EX["undo"]["intact_ends_with_block"]
    und = do_undo(entry_of(out, note, s), s)
    assert und.state == "undone", und
    assert reload_board(s).task_by_id(tid).notes == EX["undo"]["notes_after_undo"]
    assert EX["separator"] not in reload_board(s).task_by_id(tid).notes

    s2 = s_boards(tmp_path / "tail")
    set_notes(s2, title, EX["tail_case"]["notes_before"])
    out2 = do_append(s2, tid, note)
    und2 = do_undo(entry_of(out2, note, s2), s2)
    assert und2.state == "undone", und2
    assert reload_board(s2).task_by_id(tid).notes == EX["tail_case"]["notes_after_undo"]


def test_TC_5759_undo_removes_images_and_urls(tmp_path):
    """TC-5759 (LLR-5514.2/1../4): the undo removes the image names and the URLs
    that filing added and nothing else, and puts `blocked` back to the record's
    `blocked_before`. NC: clear the task's `urls` and `images` whole."""
    note_urls = EX["append_urls"]["note"]
    tid = task_spec(EX["append_urls"]["task"])["id"]
    s = s_boards(tmp_path / "urls")
    board = reload_board(s)
    board.task_by_id(tid).urls = list(EX["undo"]["urls_undo_of_append_urls"])
    board.save()
    out = do_append(s, tid, note_urls)
    assert out.ok, out.notice
    record = entry_of(out, note_urls, s)
    assert record["blocked_before"] is EX["undo"]["blocked_before"]
    und = do_undo(record, s)
    assert und.state == "undone", und
    assert reload_board(s).task_by_id(tid).urls == EX["undo"]["urls_undo_of_append_urls"]

    inote = EX["append_images"]["note"]
    itid = task_spec(EX["append"]["target_title"])["id"]
    s2 = s_boards(tmp_path / "images")
    png(s2["pad"] / EX["append_images"]["image_names"][0],
        EX["append_images"]["file_bytes"].encode("latin-1"))
    out2 = do_append(s2, itid, inote)
    assert out2.ok, out2.notice
    und2 = do_undo(entry_of(out2, inote, s2), s2)
    assert und2.state == "undone", und2
    task2 = reload_board(s2).task_by_id(itid)
    assert task2.images == EX["undo"]["images_undo_of_append_images"]
    assert (task2.blocked) is EX["undo"]["blocked_restored"]


async def test_TC_5760_undo_returns_the_note(home, tmp_path):
    """TC-5760 (LLR-5514.3/1,/2): the undo's note text is the note (`append.note`,
    `undo.restored_note`), and the pad holds it again as a note of its own — not
    appended inside another note. NC: drop the note instead of restoring it."""
    note = EX["append"]["note"]
    tid = task_spec(EX["append"]["target_title"])["id"]
    s = s_boards(tmp_path / "note")
    out = do_append(s, tid, note)
    und = do_undo(entry_of(out, note, s), s)
    assert und.state == "undone", und
    assert und.note_text == EX["undo"]["restored_note"]
    assert und.note_text == EX["append"]["note"]

    other = EX["loose"]["note"]
    async with capture(home, pad=other + "\n____\n" + note) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert note_texts(fx.pad_of(app).text) == [other, note], \
            (note_texts(fx.pad_of(app).text), fx.messages(app))


async def test_TC_5761_undo_survives_a_reopen(home):
    """TC-5761 (LLR-5514.4/1): file, `esc`, `n`, `alt+u` — the append made before
    the view was closed is undone (the task's notes are back to their earlier
    text). NC: keep the append only in the view's memory (`Nothing to undo.`)."""
    note = EX["append"]["note"]
    async with capture(home, pad=note) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        filed = rec(p, EX["append"]["target_title"])
        assert filed is not None and filed["notes"] == EX["append"]["notes_after"], \
            fx.messages(app)
        await fx.press(pilot, "escape")
        await pilot.pause(0.2)
        await fx.open_capture(pilot, app)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        after = rec(p, EX["append"]["target_title"])
        assert after is not None, fx.messages(app)
        assert after["notes"] == EX["undo"]["notes_after_undo"], fx.messages(app)


def test_TC_5762_an_edited_task_refuses(tmp_path):
    """TC-5762 (LLR-5514.5/1../3): the notes edited to
    `…\\nrevisado por @ana` — `alt+u` shows `The task changed since — nothing
    undone.`, the notes are unchanged and the note comes back only. NC: drop the
    ends-with check (the undo cuts the edited notes' tail)."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    note = EX["append"]["note"]
    s = s_boards(tmp_path / "edited")
    out = do_append(s, tid, note)
    assert out.ok, out.notice
    record = entry_of(out, note, s)
    board = reload_board(s)
    board.task_by_id(tid).notes = EX["undo"]["edited_notes"]
    board.save()
    edited_ends = EX["undo"]["edited_notes"].endswith("\n".join(EX["append"]["block"]))
    assert edited_ends is EX["undo"]["edited_ends_with_block"]

    und = do_undo(record, s)
    assert und.state == "changed", und
    assert und.notice == EX["notices"]["changed"]
    assert reload_board(s).task_by_id(tid).notes == EX["undo"]["edited_notes"]
    assert und.note_text == note


async def test_TC_5763_a_malformed_record_undoes_nothing(home):
    """TC-5763 (LLR-5514.6/1../4): a store whose newest entry holds `"kind": 7`, an
    image name that fails the image rule, or an append record whose
    `appended.block` is empty → no record is read and `alt+u` says
    `Nothing to undo.` with the board byte-identical; a shipped eight-key record
    and an append record of `record.keys` are accepted. NC: accept any dict (the
    undo touches the board)."""
    inbox = module("inbox")
    Entry = inbox.Inbox._entry
    board = two_boards()[0][2]
    eight = fx.entry("x", "t-1", "T", board.path, "p-1", at=fx.stamp(NOW))

    bad_kind = dict(eight, kind=7)
    assert Entry(bad_kind) is None
    assert Entry(dict(eight, images=["../x.png"])) is None
    assert Entry(eight) is not None
    assert Entry(eight).get("kind", "dump") == EX["record"]["dump_kind"]
    assert EX["record"]["old_eight_key_accepted_by_shipped_entry"] is True
    assert EX["record"]["old_eight_key_accepted_by_lenient"] is True

    note = EX["append"]["note"]
    st = s_boards(home.parent / "record")
    out = do_append(st, task_spec(EX["append"]["target_title"])["id"], note)
    assert out.ok, out.notice
    record = entry_of(out, note, st)
    assert list(record) == EX["record"]["keys"]
    assert Entry(record) is not None
    assert EX["record"]["append_record_accepted"] is True
    empty = dict(record, appended=dict(record["appended"], block=""))
    assert Entry(empty) is None
    assert EX["record"]["empty_block_rejected"] is True
    assert EX["record"]["bad_kind_rejected"] is True
    assert EX["record"]["sep_first_line"] == record["appended"]["block"].split("\n")[0]

    async with capture(home, pad="x", store=[bad_kind]) as (app, pilot, p):
        before = {n: path.read_bytes() for n, path in p["paths"].items()}
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.2)
        assert fx.notified(app, EX["notices"]["malformed"]), fx.messages(app)
        assert {n: path.read_bytes() for n, path in p["paths"].items()} == before
        assert module("inbox").Inbox.load(home / "inbox.json").last_dump(NOW) is None


def test_TC_5767_undo_moves_the_images_back(tmp_path):
    """TC-5767 (LLR-5514.7/1../3): the undo copies each image file back into the
    pad's images folder and unlinks the board's copy; a name with no board copy
    moves nothing and raises nothing. NC: remove the names only, leaving the file
    in `images/<task id>/`."""
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")
    tid = task_spec(EX["append"]["target_title"])["id"]
    s = s_boards(tmp_path / "back")
    png(s["pad"] / name, data)
    out = do_append(s, tid, EX["append_images"]["note"])
    assert out.ok, out.notice
    board_copy = s["paths"]["Trabajo"].parent / EX["undo_images"]["board_suffix"]
    assert Path(reload_board(s).task_by_id(tid).images[0]).exists()
    und = do_undo(entry_of(out, EX["append_images"]["note"], s), s)
    assert und.state == "undone", und
    assert (s["pad"] / EX["undo_images"]["pad_suffix"].split("/")[-1]).exists() is \
        EX["undo_images"]["pad_copy_present"]
    assert board_copy.exists() is EX["undo_images"]["board_copy_present"]

    s2 = s_boards(tmp_path / "empty-name")
    png(s2["pad"] / name, data)
    out2 = do_append(s2, tid, EX["append_images"]["note"])
    assert out2.ok, out2.notice
    (s2["paths"]["Trabajo"].parent / EX["undo_images"]["board_suffix"]).unlink()
    # the append already moved the pad copy away; only the board copy is gone here
    und2 = do_undo(entry_of(out2, EX["append_images"]["note"], s2), s2)
    assert und2.state == "undone", und2
    assert not (s2["pad"] / name).exists()


async def test_TC_5768_undo_when_the_task_is_gone(home):
    """TC-5768 (LLR-5514.8/1../3): the task deleted out of band after the filing —
    `alt+u` shows `Pipeline nocturno is gone — the note is back in the pad.`, the
    note is in the pad again and the board file's bytes are unchanged. NC: treat a
    gone task as an edited one (`The task changed since`)."""
    note = EX["append"]["note"]
    async with capture(home, pad=note) as (app, pilot, p):
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.2)
        title = EX["append"]["target_title"]
        data = json.loads(p["paths"]["Trabajo"].read_text(encoding="utf-8"))
        data["tasks"] = [t for t in data["tasks"] if t["title"] != title]
        p["paths"]["Trabajo"].write_text(json.dumps(data, indent=2), encoding="utf-8")
        app.board.tasks = [t for t in app.board.tasks if t.title != title]
        before = p["paths"]["Trabajo"].read_bytes()
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert fx.notified(app, EX["notices"]["undo_gone"]), fx.messages(app)
        assert note in fx.pad_of(app).text
        assert p["paths"]["Trabajo"].read_bytes() == before


# --------------------------------------------------------------------------- #
# HLR-5515 — a target that is no longer open refuses the filing
# --------------------------------------------------------------------------- #
def test_TC_5764_a_gone_target_refuses(tmp_path):
    """TC-5764 (LLR-5515.1/1../8): the target deleted, archived or moved to the
    board's last phase before filing → the filing refuses, the target keeps its
    fields and the board file is not written; a task named by an id outside the
    id rule is refused before any lookup or `images/<task id>/` use. NC: file into
    the task found by id regardless of its state."""
    title = EX["other_board"]["hits"][0]["title"]
    tid = task_spec(title, "Casa")["id"]
    note = EX["append"]["note"]

    for variant in ("deleted", "archived", "done"):
        s = s_boards(tmp_path / variant)
        path = s["paths"]["Casa"]
        board = reload_board(s, "Casa")
        task = board.task_by_id(tid)
        if variant == "deleted":
            board.tasks = [t for t in board.tasks if t.id != tid]
        elif variant == "archived":
            task.archived = True
        else:
            task.phase = PHASES[-1]
        board.save()
        before = path.read_bytes()
        out = do_append(s, tid, note, "Casa")
        assert out.ok is False, (variant, out)
        assert out.notice is None, (variant, out.notice)
        assert path.read_bytes() == before

    root = tmp_path / "hostile"
    root.mkdir()
    path = root / "board.json"
    hostile = hostile_board()
    hostile.path = path
    hostile.save()
    pad = root / "inbox-images"
    pad.mkdir()
    out = seam("inbox", "append_note")(
        seam("inbox", "DumpTarget")(path, "Inbox", None), "../../escaped", note, pad)
    assert out.ok is False
    assert not (root / "images").exists(), "an id outside the rule made an images path"
    assert EX["hostile_id"]["would_escape_images"] is True


def test_TC_5769_a_hostile_task_id_is_no_target():
    """TC-5769 (LLR-5511.6/1../3): a task whose id is not a plain
    `[A-Za-z0-9_-]{1,64}` string is no suggestion document — the `hostile_id`
    board's task documents are exactly `["Widget delta"]`, both bad ids fail the
    rule and the rail offers `Inbox` and `Widget delta`, never `Widget gamma` nor
    `Widget epsilon`. NC: build a document for the id `../../escaped`."""
    hostile = hostile_board()
    corpus = corpus_of([("Inbox", "sky", hostile)])
    got = hits_in(EX["hostile_id"]["note"], corpus)
    assert [d.task_title for d in docs_of(corpus) if getattr(d, "kind", None) == "task"] == \
        EX["hostile_id"]["task_titles"]
    assert [title_of(h) for h in got] == EX["hostile_id"]["offered"]
    id_re = module("inbox").ID_RE

    def id_ok(value) -> bool:
        return isinstance(value, str) and bool(id_re.fullmatch(value))

    assert id_ok("../../escaped") is EX["hostile_id"]["id_ok_escaped"]
    assert id_ok(123) is EX["hostile_id"]["id_ok_int"]
    assert all(not id_ok(t.id) for t in hostile_board().tasks
               if t.title not in EX["hostile_id"]["task_titles"])
    for name in EX["hostile_id"]["skipped_ids"]:
        assert name not in "\n".join(row_of(h) for h in got)


# --------------------------------------------------------------------------- #
# E5 fixes — the review's rulings, test first (R-E5-2, R-E5-3, R-E5-4, the
# MINORs that change behaviour)
# --------------------------------------------------------------------------- #
def test_TC_5771_a_colliding_image_is_filed_under_its_new_name(tmp_path):
    """TC-5771 (R-E5-2, E5-D2-1): the task folder already holds `api.png`, so the
    filing copies the note's image as `api (2).png` — the block keeps no `img:`
    line for it (it moved), the pad's `api.png` is gone after the filing, the
    record's `appended.images` holds the destination name and `appended.sources`
    the note's, and the undo brings the file back under the pad's `api.png` once.
    NC: keep the destination name where the source name belongs."""
    title = EX["append"]["target_title"]
    tid = task_spec(title)["id"]
    note = EX["append_images"]["note"]
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")
    old = EX["existing_folder"]["old_bytes"].encode("utf-8")
    s = s_boards(tmp_path / "collision")
    png(s["pad"] / name, data)
    folder = s["paths"]["Trabajo"].parent / "images" / tid
    folder.mkdir(parents=True)
    (folder / EX["existing_folder"]["first"]).write_bytes(old)

    out = do_append(s, tid, note)
    assert out.ok, out.notice
    # the moved image leaves no `img:` line in the appended block
    assert "img:" not in out.block, out.block
    assert out.block == "\n".join([EX["separator"], "Pipeline nocturno"])
    assert not (s["pad"] / name).exists(), "the pad copy was not removed"

    task = reload_board(s).task_by_id(tid)
    assert [Path(p).name for p in task.images] == [EX["existing_folder"]["second"]]
    assert (folder / EX["existing_folder"]["first"]).read_bytes() == old
    assert (folder / EX["existing_folder"]["second"]).read_bytes() == data

    record = entry_of(out, note, s)
    assert record["appended"]["images"] == [EX["existing_folder"]["second"]]
    assert record["appended"]["sources"] == [name]

    und = do_undo(record, s)
    assert und.state == "undone", und
    assert und.note_text == note
    assert sorted(p.name for p in s["pad"].iterdir()) == [name]
    assert (s["pad"] / name).read_bytes() == data
    assert not (folder / EX["existing_folder"]["second"]).exists()
    assert reload_board(s).task_by_id(tid).images == []
    # the old board file is the task's own; the filing never touched it
    assert (folder / EX["existing_folder"]["first"]).read_bytes() == old
    assert EX["existing_folder"]["nothing_overwritten"] is True


def test_TC_5772_a_linked_images_folder_refuses(tmp_path):
    """TC-5772 (R-E5-3, E5-D2-2): a symlinked `images/<task id>/` and a symlinked
    `images/` each refuse the filing before any write, with the link notice
    ending `— nothing filed.`; nothing is created or copied anywhere, the pad
    copy stays and the board file is byte-identical. NC: follow the link."""
    tid = task_spec(EX["append"]["target_title"])["id"]
    note = EX["append_images"]["note"]
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")

    def link_or_skip(src: Path, dst: Path):
        try:
            os.symlink(src, dst, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:      # Windows without the right
            pytest.skip(f"cannot create a symlink here: {exc}")

    # a symlinked images/<task id>/
    s = s_boards(tmp_path / "task-link")
    outside = tmp_path / "task-link" / "outside"
    outside.mkdir(parents=True)
    png(s["pad"] / name, data)
    images = s["paths"]["Trabajo"].parent / "images"
    images.mkdir()
    link_or_skip(outside, images / tid)
    before = s["paths"]["Trabajo"].read_bytes()
    out = do_append(s, tid, note)
    assert out.ok is False, out
    assert out.notice == EX["notices"]["link_refused"], out.notice
    assert out.notice.endswith("— nothing filed."), out.notice
    assert list(outside.iterdir()) == [], "the append wrote through the link"
    assert (images / tid).is_symlink()
    assert (s["pad"] / name).exists(), "nothing filed, yet the pad copy moved"
    assert s["paths"]["Trabajo"].read_bytes() == before

    # a symlinked images/
    s2 = s_boards(tmp_path / "root-link")
    outside2 = tmp_path / "root-link" / "outside"
    outside2.mkdir(parents=True)
    png(s2["pad"] / name, data)
    images2 = s2["paths"]["Trabajo"].parent / "images"
    link_or_skip(outside2, images2)
    before2 = s2["paths"]["Trabajo"].read_bytes()
    out2 = do_append(s2, tid, note)
    assert out2.ok is False, out2
    assert out2.notice == EX["notices"]["link_refused"], out2.notice
    assert list(outside2.iterdir()) == [], "the append wrote through the link"
    assert images2.is_symlink()
    assert (s2["pad"] / name).exists()
    assert s2["paths"]["Trabajo"].read_bytes() == before2

    # the open board's path obeys the same rule
    s3 = s_boards(tmp_path / "open-link")
    outside3 = tmp_path / "open-link" / "outside"
    outside3.mkdir(parents=True)
    png(s3["pad"] / name, data)
    images3 = s3["paths"]["Trabajo"].parent / "images"
    images3.mkdir()
    link_or_skip(outside3, images3 / tid)
    before3 = s3["paths"]["Trabajo"].read_bytes()
    out3 = do_append(s3, tid, note, "Trabajo", live=True)
    assert out3.ok is False, out3
    assert out3.notice == EX["notices"]["link_refused"], out3.notice
    assert list(outside3.iterdir()) == [], "the open append wrote through the link"
    assert (s3["pad"] / name).exists()
    assert s3["paths"]["Trabajo"].read_bytes() == before3


async def test_TC_5773_the_open_board_saves_atomically(home, monkeypatch):
    """TC-5773 (R-E5-4, E5-D2-9): the open board's append saves through
    `Board.save_atomic`; a save that fails leaves the in-memory task as it was,
    writes no record, removes the copied image, keeps the board file's bytes and
    shows the shipped write-failure notice. NC: the open board's `Board.save`
    (the truncating write)."""
    note = EX["append_images"]["note"]
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")
    tid = task_spec(EX["append"]["target_title"])["id"]
    calls = {"save": 0, "atomic": 0}

    async with capture(home, pad=note) as (app, pilot, p):
        png(home / "inbox-images" / name, data)
        before = p["paths"]["Trabajo"].read_bytes()
        before_notes = app.board.task_by_id(tid).notes
        before_images = list(app.board.task_by_id(tid).images)

        def half_save(self):
            calls["save"] += 1
            raise OSError("disk full")

        def fail_atomic(self):
            calls["atomic"] += 1
            raise OSError("disk full")

        monkeypatch.setattr(Board, "save", half_save)
        monkeypatch.setattr(Board, "save_atomic", fail_atomic)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        assert calls["atomic"] == 1, f"the append did not use save_atomic: {calls}"
        assert calls["save"] == 0, f"the append used the non-atomic save: {calls}"
        assert fx.notified(app, EX["notices"]["save_failed"].replace("Casa", "Trabajo")), \
            fx.messages(app)
        task = app.board.task_by_id(tid)
        assert task.notes == before_notes
        assert task.images == before_images
        assert p["paths"]["Trabajo"].read_bytes() == before, "the board file was truncated"
        assert not (p["paths"]["Trabajo"].parent / "images" / tid / name).exists(), \
            "a copied image was left behind"
        assert note in fx.pad_of(app).text, "the note left the pad on a failed filing"
        assert module("inbox").Inbox.load(home / "inbox.json").dumped == [], \
            "a record was written for a failed filing"


def test_TC_5774_undo_removes_the_exact_image_path(tmp_path):
    """TC-5774 (MINOR E5-D2-3): the undo removes the image entry the filing
    added, by its full path — a pre-existing entry in another folder with the
    same basename stays. NC: match by basename (both entries go)."""
    tid = task_spec(EX["append"]["target_title"])["id"]
    note = EX["append_images"]["note"]
    name = EX["append_images"]["image_names"][0]
    data = EX["append_images"]["file_bytes"].encode("latin-1")
    elsewhere = "/somewhere/else/api.png"
    s = s_boards(tmp_path / "full-path")
    png(s["pad"] / name, data)
    board = reload_board(s)
    board.task_by_id(tid).images = [elsewhere]
    board.save()

    out = do_append(s, tid, note)
    assert out.ok, out.notice
    assert sorted(Path(p).name for p in reload_board(s).task_by_id(tid).images) == \
        sorted([Path(elsewhere).name, name])
    und = do_undo(entry_of(out, note, s), s)
    assert und.state == "undone", und
    assert reload_board(s).task_by_id(tid).images == [elsewhere], \
        "the undo removed a same-named entry in another folder"


def test_TC_5775_a_lone_surrogate_title_is_dropped():
    """TC-5775 (MINOR E5-D2-7): a lone surrogate in a task's title (and in its
    project's name) is dropped where the document is built, so the hit's row
    carries none and the paint's own UTF-8 encode never raises. NC: keep the
    surrogate (the Rich paint raises `UnicodeEncodeError`)."""
    raw_title = "Bad \ud800 title"
    raw_project = "Pro\ud800ject"
    board = mk_board(
        [{"name": raw_project, "colour": "blue", "id": "p-sur"}],
        [{"title": raw_title, "project": "p-sur", "phase": "Doing",
          "notes": "los bordes", "id": "t-sur"}],
        "boards/surrogate/board.json")
    corpus = corpus_of([("Inbox", "sky", board)])
    docs = list(docs_of(corpus))
    assert docs
    assert all("\ud800" not in (getattr(d, "task_title", "") or "") for d in docs)
    assert all("\ud800" not in (getattr(d, "project_name", "") or "") for d in docs)
    task_docs = [d for d in docs if getattr(d, "kind", None) == "task"]
    assert task_docs and task_docs[0].task_title == "Bad  title", \
        task_docs[0].task_title if task_docs else None

    got = hits_in("bad title", corpus)
    assert got, "the cleaned title no longer scores"
    row = row_of(got[0])
    assert "\ud800" not in row, repr(row)
    row.encode("utf-8")            # the paint's own encode; a surrogate raises here
    assert "Bad  title" in row, row


