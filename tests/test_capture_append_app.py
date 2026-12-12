"""incD2 — send a note to an existing task: the black-box acceptance tests,
AT-5511..AT-5516 (batch 2026-12-11-batch-02 · US-5502 · HLR-5511..5515).

Real keys on `TaskboardApp` over board files under `tmp_path`: `n` opens the
capture view, the pad is filled as a paste would fill it (one `pad.text` edit),
the cursor is put in the note, and `alt+o`, `alt+d`, `alt+u`, `esc`, `alt+a`,
`space` and `d` are pressed through Textual's pilot. Nothing of the product is
replaced; `tests/conftest.py` and the `home` fixture keep the operator's home
folder out of reach, and no clipboard is read or written.

Every expected row, notes text, URL list, count, notice and toast is read from
`incD2/examples/examples.json`; none is retyped and none is counted by hand. The
two boards are written from `examples.json`'s own `fixture` key, so a score
quoted here is the score the same boards produce at layer 0
(`tests/test_capture_append.py`). TODAY is frozen at 2026-12-11 at both modules
an append reads — `inbox.datetime` (the separator's `<Mon D>` and the store's
prune) and `app.datetime` (the record's `at`) — as `tests/test_holidays_app.py`
freezes its clock.

The rail paints a row inside its 48 cells and cuts what does not fit with the
shipped truncation; `painted()` applies the shipped cursor mark and that
truncation to the example's row with Rich itself, never by counting cells here.

On the base tree these ATs run RED: no task document is built (so no `→` row
names a task) and `alt+d` dumps a new task where this increment appends. AT-5515
is the exception: its project arm is the shipped dump and passes there.
"""
from __future__ import annotations

import importlib
import json
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path

import pytest

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from taskboard.models import Board, Project, Task

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD2"
                  / "examples" / "examples.json")
EX = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EX["today"])
NOW = datetime.fromisoformat(EX["today"] + "T09:30:00")
PHASES = EX["fixture"]["boards"][0]["phases"]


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
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)
    for name in ("taskboard.inbox", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "datetime", _Now)


# --------------------------------------------------------------------------- #
# the fixture of examples.json, as the app's registry under tmp_path
# --------------------------------------------------------------------------- #
def mk_board(spec) -> Board:
    def one_task(t: dict) -> Task:
        return Task(t["title"], project_id=t["project"], phase=t["phase"],
                    notes=t.get("notes", ""), id=t["id"],
                    start_date=t.get("start_date"), due_date=t.get("due_date"),
                    archived=t.get("archived", False))

    return Board([Project(p["name"], p["colour"], id=p["id"],
                          archived=p.get("archived", False)) for p in spec["projects"]],
                 [one_task(t) for t in spec["tasks"]],
                 Path(spec["path"]), {}, list(PHASES))


def two_boards() -> list:
    return [(s["name"], s["colour"], mk_board(s)) for s in EX["fixture"]["boards"]]


def build_home(home: Path, boards=None) -> dict:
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
    (home / "inbox.json").unlink(missing_ok=True)
    return {"paths": paths, "home": home}


@asynccontextmanager
async def capture(home, pad: str | None = None, boards=None):
    built = build_home(home, boards)
    app = fx.open_f_app()
    async with app.run_test(size=fx.W118) as pilot:
        await pilot.pause()
        if len(app.registry.active()) > 1:
            await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        if pad is not None:
            await fx.set_pad(pilot, app, pad)
        yield app, pilot, built


def painted(expected: str, width: int = 48) -> str:
    from rich.text import Text
    row = Text("\u258c" + expected, no_wrap=True)
    row.truncate(width, overflow="ellipsis")
    return row.plain


def arrow(app) -> str:
    return fx.rail_lines(app)[1]


def rec(p: dict, title: str, name: str = "Trabajo") -> dict | None:
    return next((t for t in fx.tasks_of(p["paths"][name]) if t["title"] == title), None)


def project_id(name: str, board: str = "Casa") -> str:
    spec = next(b for b in EX["fixture"]["boards"] if b["name"] == board)
    return next(p["id"] for p in spec["projects"] if p["name"] == name)


def notes_before(title: str, board: str = "Trabajo") -> str:
    spec = next(b for b in EX["fixture"]["boards"] if b["name"] == board)
    return next(t["notes"] for t in spec["tasks"] if t["title"] == title)


def append_expected(before: str, note: str) -> str:
    """What an append of `note` leaves in notes that held `before`: the note's
    own lines under the example's separator line (computed, never typed)."""
    return before + "\n" + "\n".join([EX["separator"], *note.split("\n")])


# --------------------------------------------------------------------------- #
# AT-5511 — the task destination and the append (LLR-5512.1, 5513.1/.2/.4/.6/.7)
# --------------------------------------------------------------------------- #

async def test_AT_5511_the_task_destination_and_the_append(home):
    """AT-5511/1: the note of `append` — the rail's `→` row is
    `add to: Pipeline nocturno · Ingest de datos` (the task above its project);
    `alt+d` → the task's notes are `append.notes_after`, its phase, start date,
    due date and project are unchanged, the board still holds seven tasks, the
    note leaves the pad and the toast reads `append.toast`. Then the note of
    `append_urls`, `alt+d` → `Reindexado`'s `urls` hold both URLs in order, both
    lines stay in its notes and the toast reads `append_urls.toast`."""
    note = EX["append"]["note"]
    async with capture(home, pad=note) as (app, pilot, p):
        assert arrow(app) == painted(EX["append"]["destination_row"]), fx.rail_lines(app)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        got = rec(p, EX["append"]["target_title"])
        assert got is not None, fx.messages(app)
        assert got["notes"] == EX["append"]["notes_after"]
        assert (got["phase"], got["start_date"], got["due_date"], got["project_id"]) == (
            EX["append"]["phase"], EX["append"]["start_date"],
            EX["append"]["due_date"], EX["append"]["project_after"])
        assert len(fx.tasks_of(p["paths"]["Trabajo"])) == EX["append"]["tasks_in_board"]
        assert note not in fx.pad_of(app).text
        assert fx.notified(app, EX["append"]["toast"]), fx.messages(app)

        await fx.set_pad(pilot, app, EX["append_urls"]["note"])
        assert arrow(app) == painted(EX["append_urls"]["destination_row"]), fx.rail_lines(app)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        urls = rec(p, EX["append_urls"]["task"])
        assert urls is not None, fx.messages(app)
        assert urls["urls"] == EX["append_urls"]["urls"]
        assert urls["notes"] == EX["append_urls"]["notes_after"]
        assert fx.notified(app, EX["append_urls"]["toast"]), fx.messages(app)


# --------------------------------------------------------------------------- #
# AT-5512 — the mixed list and alt+o (LLR-5511.3, 5512.1-.3, 5513.1)
# --------------------------------------------------------------------------- #
async def test_AT_5512_the_mixed_list_and_alt_o(home):
    """AT-5512/1: with `two_tasks_same_project.note` in the pad the `→` row walks
    `destination_rows` and wraps; from the first, one `alt+o` and `alt+d` append
    the note to `Login con SSO` — its notes gain the block and `Arreglar el
    login`'s do not."""
    note = EX["two_tasks_same_project"]["note"]
    rows = EX["two_tasks_same_project"]["destination_rows"]
    async with capture(home, pad=note) as (app, pilot, p):
        assert arrow(app) == painted(rows[0]), fx.rail_lines(app)
        await fx.press(pilot, "alt+o")
        await pilot.pause()
        assert arrow(app) == painted(rows[1]), fx.rail_lines(app)
        await fx.press(pilot, "alt+o")
        await pilot.pause()
        assert arrow(app) == painted(rows[2]), fx.rail_lines(app)
        await fx.press(pilot, "alt+o")
        await pilot.pause()
        assert arrow(app) == painted(rows[0]), fx.rail_lines(app)

        await fx.press(pilot, "alt+o")
        await pilot.pause()
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        target = rec(p, EX["two_tasks_same_project"]["hits"][1]["title"])
        assert target is not None, fx.messages(app)
        assert target["notes"] == append_expected(
            notes_before(EX["two_tasks_same_project"]["hits"][1]["title"]), note)
        other = rec(p, EX["two_tasks_same_project"]["hits"][0]["title"])
        assert other is not None
        assert other["notes"] == notes_before(EX["two_tasks_same_project"]["hits"][0]["title"])
        assert len(fx.tasks_of(p["paths"]["Trabajo"])) == EX["append"]["tasks_in_board"]


# --------------------------------------------------------------------------- #
# AT-5513 — the undo (HLR-5514, LLR-5514.7, LLR-5514.8)
# --------------------------------------------------------------------------- #
async def test_AT_5513_the_undo(home):
    """AT-5513/1: `alt+u` after the append puts the task's notes back to
    `undo.notes_after_undo` and the note in the pad; an append made before `esc`,
    `n` is undone too; an append whose task was edited grows the refusal
    `notices.changed` with the note back; an appended image comes back to the
    pad's folder (`undo_images`); a task deleted out of band gives
    `notices.undo_gone` with the file's bytes unchanged."""
    note = EX["append"]["note"]
    title = EX["append"]["target_title"]
    async with capture(home, pad=note) as (app, pilot, p):
        # 1. undo the append
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        got = rec(p, title)
        assert got is not None, fx.messages(app)
        assert got["notes"] == EX["undo"]["notes_after_undo"], fx.messages(app)
        assert note in fx.pad_of(app).text

        # 2. undo survives a close and a reopen
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        await fx.press(pilot, "escape")
        await pilot.pause(0.2)
        await fx.open_capture(pilot, app)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert rec(p, title)["notes"] == EX["undo"]["notes_after_undo"], fx.messages(app)

        # 3. an edited task refuses, the note back in the pad only
        await fx.set_pad(pilot, app, note)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        task = app.board.task_by_id(rec(p, title)["id"])
        task.notes = EX["undo"]["edited_notes"]
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert fx.notified(app, EX["notices"]["changed"]), fx.messages(app)
        assert "revisado por @ana" in task.notes
        assert note in fx.pad_of(app).text

        # 4. an appended image comes back to the pad's folder
        name = EX["append_images"]["image_names"][0]
        (p["home"] / "inbox-images" / name).write_bytes(
            EX["append_images"]["file_bytes"].encode("latin-1"))
        await fx.set_pad(pilot, app, EX["append_images"]["note"])
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        board_copy = p["paths"]["Trabajo"].parent / EX["undo_images"]["board_suffix"]
        assert board_copy.exists()
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert (p["home"] / "inbox-images" / name).exists() is \
            EX["undo_images"]["pad_copy_present"]
        assert board_copy.exists() is EX["undo_images"]["board_copy_present"]

        # 5. the task deleted out of band
        await fx.set_pad(pilot, app, note)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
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
# AT-5514 — the gone target (HLR-5515)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("variant", ["deleted", "archived", "done"])
async def test_AT_5514_the_gone_target(home, variant):
    """AT-5514/1: the note of `other_board`, whose chosen option is the `Casa`
    board's task, filed after the task was deleted from that file, archived in
    it or moved to `Done` → `<task title> is no longer open — nothing filed.`,
    the note still in the pad, the Casa file's bytes unchanged."""
    note = EX["other_board"]["note"]
    title = EX["other_board"]["hits"][0]["title"]
    async with capture(home, pad=note) as (app, pilot, p):
        assert arrow(app) == painted(EX["other_board"]["destination_row"]), fx.rail_lines(app)
        path = p["paths"]["Casa"]
        data = json.loads(path.read_text(encoding="utf-8"))
        for task in data["tasks"]:
            if task["title"] != title:
                continue
            if variant == "deleted":
                data["tasks"].remove(task)
            elif variant == "archived":
                task["archived"] = True
            else:
                task["phase"] = PHASES[-1]
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        before = path.read_bytes()
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        assert fx.notified(app, EX["notices"]["gone"]), fx.messages(app)
        assert note in fx.pad_of(app).text
        assert path.read_bytes() == before


# --------------------------------------------------------------------------- #
# AT-5515 — the project destination and the loose note (LLR-5511.1, 5513.9)
# --------------------------------------------------------------------------- #
async def test_AT_5515_the_project_destination_and_the_loose_note(home):
    """AT-5515/1: the note of `huerta` (its chosen option the project `Huerta`)
    → a new task titled with its first line in `Huerta` on `Casa` (six tasks to
    seven), the note gone and the shipped toast `huerta.dump_toast`; the note of
    `loose` → the rail is `loose.loose_rail` and `alt+d` opens the name field
    with no board write."""
    note = EX["huerta"]["note"]
    title = note.split("\n")[0]
    async with capture(home, pad=note) as (app, pilot, p):
        assert arrow(app) == painted(EX["huerta"]["rows"][0]), fx.rail_lines(app)
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        got = rec(p, title, "Casa")
        assert got is not None, fx.messages(app)
        assert got["project_id"] == project_id(EX["huerta"]["hits"][0]["project"])
        assert len(fx.tasks_of(p["paths"]["Casa"])) == EX["huerta"]["tasks_in_board"] + 1
        assert title not in fx.pad_of(app).text
        assert fx.notified(app, EX["huerta"]["dump_toast"]), fx.messages(app)

        loose = EX["loose"]["note"]
        await fx.set_pad(pilot, app, loose)
        rows = fx.rail_lines(app)
        # incD4 R-E1-18 / LLR-5537.3: the loose note reads `· loose — stays
        # here`, its destination and reason lines gone (only the spacer follows)
        assert rows[1] == painted("  · loose — stays here"), rows
        assert rows[2] == "", rows
        before = p["paths"]["Casa"].read_bytes()
        await fx.press(pilot, "alt+d")
        await pilot.pause(0.3)
        field = fx.by_id(app, "cap-new")
        assert field.has_class("on"), "`alt+d` on a loose note opened no name field"
        assert p["paths"]["Casa"].read_bytes() == before
        assert loose in fx.pad_of(app).text


# --------------------------------------------------------------------------- #
# AT-5516 — the review list's `d` (LLR-5513.11)
# --------------------------------------------------------------------------- #
async def test_AT_5516_the_review_list_appends(home):
    """AT-5516/1: the notes of `append` and `append_urls` in the pad, `alt+a`,
    both rows checked, `d` → `Pipeline nocturno`'s notes gain the block,
    `Reindexado`'s `urls` gain both URLs, the board still holds seven tasks and
    the review list closes with `Dumped 2 of 2 checked`."""
    note = EX["append"]["note"]
    pad = note + "\n____\n" + EX["append_urls"]["note"]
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
        await fx.press(pilot, "d")
        await pilot.pause(0.4)
        got = rec(p, EX["append"]["target_title"])
        assert got is not None, fx.messages(app)
        assert got["notes"] == EX["append"]["notes_after"]
        urls = rec(p, EX["append_urls"]["task"])
        assert urls is not None and urls["urls"] == EX["append_urls"]["urls"]
        assert len(fx.tasks_of(p["paths"]["Trabajo"])) == EX["append"]["tasks_in_board"]
        assert fx.notified(app, f"Dumped {len(review.on)} of {len(review.on)} checked"), \
            fx.messages(app)
