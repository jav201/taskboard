"""incR1 (batch 2026-12-18-batch-02) — the action log through the pilot: the task routes, births
and deletions, the undo outside the Plan and the entry log (US-5902).

HLR-5910, 5911, 5912, 5914, 5916 · LLR-5910.3, .4, .5, LLR-5911.1–.5, .9, LLR-5912.1–.4,
LLR-5914.1–.2, LLR-5916.1–.4 · AT-5910, AT-5911, AT-5912, AT-5914, AT-5916 · TC-7102..7130
(the A rows of `incR1/02-test-cases-R1.md` for these requirements; the project form, the Plan's
keep, the team sync, the notice, the flow view and privacy are in their own file).

Why these matter: the postmortem (R2) reads the history to say what slipped, what blocked and
what was added late. A route that changes a tracked value and leaves no line, a line written
before the board write that then failed, or an undo that reads as a new change would make the
postmortem lie about the project.

Every route is driven by the key the owner presses, in `TaskboardApp.run_test`, over the
examples' fixture board (`history_fixture.build_fixture`, the one `compute_examples.py`
`fixture()` built every route from). Every expected line is `examples.json`
`routes.<name>.lines`, read, never retyped; an id the app generates (a new task, entry or
stage) is mapped to the examples' id before the comparison (`fx.lines_as`), and every written
line is first checked to be in the writer's exact form (`fx.canonical`).

Each test body reaches an R1 seam lazily first (`_seam`), so the file collects on the base tree
and every node fails RED there on its own. The two base-visible cases — the shipped
`Board.add_task` writes the birth before a save that then fails (TC-7115/1, /2) — reach no seam
and fail on base by their own assertion.

Deviations from the examples' inputs (the values compared are untouched):
- `routes.when_strip` and `routes.due_undo` were computed with `d` moving API pagos alone; the
  shipped `d` routes the move through the cascade, whose default rule (`push_delta`) also
  pushes Checkout. Those two routes run with Portal Acme's date-link rule `flag`
  (`extra["date_links"]`, an untracked field), under which the shipped `d` moves the one task,
  as the examples assumed. `+` and `w` keep the default rule, as their examples do.
- `routes.capture_dump` was computed with the new task's `created` at `now`; its tests set the
  created clock to `now` and also assert that the birth's `at` is the task's `created`.
- `routes.untracked_fields` changes priority, title, archive and pin on Pruebas, not API pagos:
  Checkout waits on API pagos, so `x` refuses to archive it.
"""
from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path

import pytest

import capture_fixture as cf
import history_fixture as fx
from history_fixture import frozen, io_spy, no_clipboard, notices, r1_history_state  # noqa: F401

R = fx.ROUTES
KIND_PREFIX = fx.C["kind_prefix"]
LEGACY_KEYS = fx.C["legacy_keys"]


def _seam(name: str):
    """An R1 seam, reached lazily inside the test body: absent on base → RED per node."""
    if name in ("log_next",):
        from taskboard.models import Board
        assert hasattr(Board, name), f"Board.{name} does not exist"
        return getattr(Board, name)
    return fx.need("taskboard.history", name)


def _line(name: str, i: int = 0) -> dict:
    """One committed line of `routes.<name>`, decoded (to read an input or an id from it)."""
    return json.loads(R[name]["lines"][i])


# --------------------------------------------------------------------------- #
# the fixture board's variants (untracked fields or the route's own precondition)
# --------------------------------------------------------------------------- #
def _flag_rule(projects, tasks) -> None:
    """Portal Acme's date-link rule `flag`: the shipped `d` moves API pagos alone, as
    `routes.when_strip` / `routes.due_undo` were computed (see the module docstring)."""
    next(p for p in projects if p.id == "p-acme").extra["date_links"] = "flag"


def _globex_in_initech(projects, tasks) -> None:
    """`routes.project_deleted`'s precondition: Llamar a Globex sits in Sitio Initech."""
    before = _line("project_deleted")
    next(t for t in tasks if t.id == before["task"]).project_id = before["from"]


def _initech_contenido(projects, tasks) -> None:
    """`routes.entry_roadblock`'s precondition: Sitio Initech holds the stage Contenido."""
    sid = _line("entry_roadblock")["stage"]
    next(p for p in projects if p.id == "p-init").stages = [
        {"id": sid, "name": "Contenido", "start": "2026-12-14", "end": "2027-01-08",
         "state": "active", "closed": None}]


MUTATE = {"when_strip": _flag_rule, "due_undo": _flag_rule,
          "project_deleted": _globex_in_initech, "entry_roadblock": _initech_contenido}


def _people(folder: Path) -> None:
    """The people directory beside the board (the app built without a registry reads it
    there): `@ana` and `+luis` of `routes.entry_roadblock`'s line are known handles."""
    (folder / "people.json").write_text(json.dumps(
        {"version": 1, "people": [{"id": "ana", "name": "Ana"},
                                  {"id": "luis", "name": "Luis"}]}), encoding="utf-8")


@asynccontextmanager
async def _session(tmp_path, mutate=None):
    path = fx.build_fixture(Path(tmp_path) / "main" / "board.json", mutate)
    _people(path.parent)
    app = fx.make_app(path)
    async with app.run_test(size=fx.SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        yield app, pilot, path


# --------------------------------------------------------------------------- #
# the keys
# --------------------------------------------------------------------------- #
_VIEWS = {"4": "kanban", "3": "gantt"}


async def _select(pilot, tid: str | None, view: str = "4") -> None:
    """The selected task in a view (the seam `test_history.py` AT-A1 uses)."""
    app = pilot.app
    if app.view_mode != _VIEWS[view]:
        await fx.press(pilot, view)
    app.focused_project_id = None
    app.selected_task_id = tid
    app.refresh_view()
    await fx.settle(pilot)
    assert app.selected_task_id == tid, (app.selected_task_id, tid)


async def _stage_row(pilot, key: tuple) -> None:
    """The stage gantt's one selection (`stage_sel`): a task, stage or entry row."""
    app = pilot.app
    if app.view_mode != "gantt":
        await fx.press(pilot, "3")
    app.stage_sel = key
    app.refresh_view()
    await fx.settle(pilot)
    assert app.stage_sel == key, (app.stage_sel, key)


def _strip_input(app):
    from taskboard import strip
    found = list(app.screen.query(strip.WhenStrip))
    assert len(found) == 1, f"expected one strip, found {len(found)}"
    return found[0].query_one("#when-input")


async def _strip_line(pilot, key: str, text: str) -> None:
    """`key` opens the one-line strip; its line is set (one `Input.Changed`, as a paste
    posts it) and `enter` commits it."""
    await fx.press(pilot, key)
    inp = _strip_input(pilot.app)
    inp.value = text
    await fx.settle(pilot, 2)
    await fx.press(pilot, "enter")


async def _post_key(pilot, key: str, char: str | None) -> None:
    """`events.Key(key, char)` through the driver, as a terminal delivers `ESC x`."""
    from textual import events
    ev = events.Key(key, char)
    ev.set_sender(pilot.app)
    pilot.app._driver.send_message(ev)
    await fx.settle(pilot, 2)


async def _fill(pilot, screen, wid: str, value: str) -> None:
    from textual.widgets import Input
    inp = screen.query_one(f"#{wid}", Input)
    inp.focus()
    await pilot.pause()
    inp.value = value
    await fx.settle(pilot, 2)


def _new(before: list[str], after: list[str], names: list[str]) -> dict:
    """The ids the app generated, in board order, mapped to the examples' ids."""
    made = fx.new_ids(before, after)
    assert len(made) == len(names), (made, names)
    return dict(zip(made, names))


# --------------------------------------------------------------------------- #
# the routes: each driver presses the route's keys on the session and returns
# (ids map, index of the first line the route wrote)
# --------------------------------------------------------------------------- #
def _count(path) -> int:
    return len(fx.hist_lines(path))


async def _phase_move(app, pilot, path):
    await _select(pilot, _line("phase_move")["task"])
    await fx.press(pilot, "right_square_bracket")
    return {}, 0


async def _when_strip(app, pilot, path):
    await _select(pilot, _line("when_strip")["task"])
    await _strip_line(pilot, "d", "dec 25")                 # the action's typed text
    return {}, 0


async def _due_bump_cascade(app, pilot, path):
    await _select(pilot, _line("due_bump_cascade")["task"])
    await fx.press(pilot, "plus")
    return {}, 0


async def _week_shift(app, pilot, path):
    await _select(pilot, _line("week_shift")["task"])
    await fx.press(pilot, "w")
    return {}, 0


async def _milestone(app, pilot, path):
    await _select(pilot, _line("milestone")["task"])
    await fx.press(pilot, "M")
    return {}, 0


async def _blocked_on(app, pilot, path):
    await _select(pilot, _line("blocked_on")["task"])
    await fx.press(pilot, "b")
    return {}, 0


async def _blocked_off(app, pilot, path):
    await _blocked_on(app, pilot, path)
    since = _count(path)
    await fx.press(pilot, "b")
    return {}, since


async def _editor_three_fields(app, pilot, path):
    phase, due, project = (_line("editor_three_fields", i) for i in range(3))
    await _select(pilot, phase["task"])
    await fx.press(pilot, "e")
    scr = app.screen
    assert type(scr).__name__ == "TaskModal", type(scr).__name__
    scr.query_one("#f-project").value = project["to"]
    scr.query_one("#f-phase").value = phase["to"]
    scr.query_one("#f-due").value = due["to"]
    await fx.settle(pilot, 2)
    await fx.press(pilot, "alt+s")
    assert type(app.screen).__name__ != "TaskModal", "the editor did not save"
    return {}, 0


async def _stage_move(app, pilot, path):
    await _stage_row(pilot, ("task", _line("stage_move")["task"]))
    await fx.press(pilot, "greater_than_sign")
    return {}, 0


async def _leave_capture(pilot) -> None:
    """`esc` closes the capture view (its filing is done), back to the board."""
    await fx.press(pilot, "escape")
    assert not cf.on_capture(pilot.app), cf.screen_names(pilot.app)


async def _capture_waiting_append(app, pilot, path):
    await cf.open_capture(pilot, app)
    await cf.set_pad(pilot, app, "Checkout\nwait for Globex")   # the action's waiting note
    await pilot.pause(0.2)
    await fx.press(pilot, "alt+d")
    await pilot.pause(0.3)
    await _leave_capture(pilot)
    return {}, 0


async def _capture_dump(app, pilot, path):
    before = [t.id for t in app.board.tasks]
    await cf.open_capture(pilot, app)
    await cf.set_pad(pilot, app, "Portal Acme\nCotizar hosting")   # → Portal Acme · Main
    await pilot.pause(0.2)
    await fx.press(pilot, "alt+d")
    await pilot.pause(0.3)
    await _leave_capture(pilot)
    return _new(before, [t.id for t in app.board.tasks], [_line("capture_dump")["task"]]), 0


async def _project_deleted(app, pilot, path):
    from textual.widgets import OptionList
    pid = _line("project_deleted")["from"]
    await fx.press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker", type(app.screen).__name__
    app.screen.query_one("#proj-list", OptionList).highlighted = \
        [p.id for p in app.board.projects].index(pid)
    await fx.settle(pilot)
    await fx.press(pilot, "d")
    assert type(app.screen).__name__ == "ConfirmModal", type(app.screen).__name__
    await fx.press(pilot, "y")
    await fx.press(pilot, "escape")
    assert app.board.project_by_id(pid) is None
    return {}, 0


async def _project_form(app, pilot, path):
    """`P` → `e` on Portal Acme: Desarrollo renamed and its end slipped, QA removed, UAT
    added (the values typed are the example lines' `to`)."""
    from textual.widgets import OptionList
    _cleared, removed, added, renamed, slipped = (_line("project_form", i) for i in range(5))
    pid = removed["project"]
    await fx.press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker", type(app.screen).__name__
    app.screen.query_one("#proj-list", OptionList).highlighted = \
        [p.id for p in app.board.projects].index(pid)
    await fx.settle(pilot)
    await fx.press(pilot, "e")
    form = app.screen
    assert type(form).__name__ == "ProjectModal", type(form).__name__
    ids = [d["id"] for d in form._stages]
    form.query_one("#f-stages", OptionList).highlighted = ids.index(renamed["stage"])
    await fx.settle(pilot, 2)
    await _fill(pilot, form, "f-stage-name", renamed["to"])
    await _fill(pilot, form, "f-stage-end", slipped["to"])
    form.query_one("#f-stages", OptionList).highlighted = \
        [d["id"] for d in form._stages].index(removed["stage"])
    await fx.settle(pilot, 2)
    await _post_key(pilot, "alt+x", "x")
    before = [d["id"] for d in form._stages]
    await _post_key(pilot, "alt+n", "n")
    await _fill(pilot, form, "f-stage-name", added["to"]["name"])
    await _fill(pilot, form, "f-stage-start", added["to"]["start"])
    await _fill(pilot, form, "f-stage-end", added["to"]["end"])
    ids = _new(before, [d["id"] for d in form._stages], [added["stage"]])
    await fx.press(pilot, "alt+s")
    assert type(app.screen).__name__ != "ProjectModal", "the form did not save"
    if type(app.screen).__name__ == "ProjectPicker":
        await fx.press(pilot, "escape")
    return ids, 0


async def _add_strip(app, pilot, path):
    """`a` `Revisar contrato mon` with the Inbox task selected: the new task lands in the
    Inbox (`routes.add_strip_undo`'s `project` null)."""
    before = [t.id for t in app.board.tasks]
    await _select(pilot, "t-inbox")
    await _strip_line(pilot, "a", "Revisar contrato mon")    # the action's typed text
    return _new(before, [t.id for t in app.board.tasks], [_line("add_strip")["task"]]), 0


async def _entry(app, pilot, path, name: str, key: tuple, text: str, i: int = 0):
    """`E` on a stage-gantt row, `text`, `enter`; the new entry's id (and a `t:` line's
    task id) mapped to the example's."""
    rec = _line(name, i)
    proj = app.board.project_by_id(rec["project"])
    before_e = [e.get("id") for e in proj.extra.get("entries", []) if isinstance(e, dict)]
    before_t = [t.id for t in app.board.tasks]
    await _stage_row(pilot, key)
    await _strip_line(pilot, "E", text)
    after_e = [e.get("id") for e in proj.extra.get("entries", []) if isinstance(e, dict)]
    ids = _new(before_e, after_e, [rec["entry"]])
    made = fx.new_ids(before_t, [t.id for t in app.board.tasks])
    if made:
        ids.update(_new(before_t, [t.id for t in app.board.tasks], [_line(name, 0)["task"]]))
    return ids, 0


async def _entry_roadblock(app, pilot, path):
    rec = _line("entry_roadblock")
    return await _entry(app, pilot, path, "entry_roadblock",
                        ("stage", rec["project"], rec["stage"]),
                        "b: Faltan textos legales @ana +luis next tue")


async def _entry_followup(app, pilot, path):
    rec = _line("entry_followup")
    return await _entry(app, pilot, path, "entry_followup",
                        ("entry", rec["project"], rec["parent"]),
                        "n: Escribí a soporte next mon")


async def _entry_resolve(app, pilot, path):
    rec = _line("entry_resolve")
    return await _entry(app, pilot, path, "entry_resolve",
                        ("entry", rec["project"], rec["parent"]),
                        "r: Llegaron las credenciales")


async def _entry_task(app, pilot, path):
    rec = _line("entry_task", 1)
    return await _entry(app, pilot, path, "entry_task",
                        ("stage", rec["project"], rec["stage"]),
                        "t: Configurar sandbox", i=1)


async def _delete(app, pilot, path):
    await _select(pilot, _line("delete")["task"])
    await fx.press(pilot, "delete")
    assert type(app.screen).__name__ == "ConfirmModal", type(app.screen).__name__
    await fx.press(pilot, "y")
    return {}, 0


async def _template_insert(app, pilot, path):
    """`I` Simple chain (the picker's first template row) into Sitio Initech (focused)."""
    before = [t.id for t in app.board.tasks]
    if app.view_mode != "kanban":
        await fx.press(pilot, "4")
    app.selected_task_id = None
    app.focused_project_id = "p-init"
    app.refresh_view()
    await fx.settle(pilot)
    await fx.press(pilot, "I")
    assert type(app.screen).__name__ == "TemplatePicker", type(app.screen).__name__
    await fx.press(pilot, "down", "enter")
    names = [json.loads(ln)["task"] for ln in R["template_insert_undo"]["lines"]]
    return _new(before, [t.id for t in app.board.tasks], names), 0


async def _untracked_fields(app, pilot, path):
    """Priority (`!`), title (the editor), pin (`t`) and archive (`x`) on Pruebas."""
    await _select(pilot, "t-qa")
    await fx.press(pilot, "e")
    scr = app.screen
    assert type(scr).__name__ == "TaskModal", type(scr).__name__
    scr.query_one("#f-title").value = "Pruebas finales"
    await fx.settle(pilot, 2)
    await fx.press(pilot, "alt+s")
    await _select(pilot, "t-qa")
    await fx.press(pilot, "exclamation_mark")
    await _select(pilot, "t-qa")
    await fx.press(pilot, "t")
    await _select(pilot, "t-qa")
    await fx.press(pilot, "x")
    t = app.board.task_by_id("t-qa")
    assert (t.title, t.priority != "normal", t.pinned, t.archived) == (
        "Pruebas finales", True, True, True), (t.title, t.priority, t.pinned, t.archived)
    return {}, 0


async def _undo_after(driver, app, pilot, path):
    ids, _since = await driver(app, pilot, path)
    since = _count(path)
    await fx.press(pilot, "u")
    return ids, since


async def _due_undo(app, pilot, path):
    return await _undo_after(_when_strip, app, pilot, path)


async def _phase_undo(app, pilot, path):
    return await _undo_after(_phase_move, app, pilot, path)


async def _entry_task_undo(app, pilot, path):
    await _entry_task(app, pilot, path)
    rec = _line("entry_task_undo", 1)
    proj = app.board.project_by_id(rec["project"])
    entry = next(e for e in proj.extra["entries"]
                 if isinstance(e, dict) and e.get("kind") == rec["from"])
    ids = {entry["id"]: rec["entry"], entry["task_id"]: _line("entry_task_undo")["task"]}
    since = _count(path)
    await fx.press(pilot, "u")
    return ids, since


async def _add_strip_undo(app, pilot, path):
    return await _undo_after(_add_strip, app, pilot, path)


async def _delete_undo(app, pilot, path):
    return await _undo_after(_delete, app, pilot, path)


async def _template_insert_undo(app, pilot, path):
    return await _undo_after(_template_insert, app, pilot, path)


async def _undo_stale_then_phase_move(app, pilot, path):
    """`u` over an undo stack holding only a stale entry (an add whose task has left the
    board: the shipped "skipped with no write" branch), then `]` on API pagos."""
    app._undo_stack[:] = [{"created": {"task_id": "t-stale-gone", "title": "gone"}}]
    await fx.press(pilot, "4")
    await fx.press(pilot, "u")
    assert app._undo_stack == []
    assert fx.hist_lines(path) == [], "a stale undo wrote"
    await _select(pilot, _line("undo_stale_then_phase_move")["task"])
    await fx.press(pilot, "right_square_bracket")
    return {}, 0


async def _phase_rename(app, pilot, path):
    """`f` → Phases, `j` to Doing, `e`, the new name (`nc_without_rule`'s `to`), `enter`."""
    new = json.loads(R["phase_rename"]["nc_without_rule"][0])["to"]
    await fx.press(pilot, "f")
    assert type(app.screen).__name__ == "PhaseEditor", type(app.screen).__name__
    await fx.press(pilot, "j", "e")
    assert type(app.screen).__name__ == "TextPrompt", type(app.screen).__name__
    app.screen.query_one("#f-text").value = new
    await fx.press(pilot, "enter")
    assert new in app.board.phases, app.board.phases
    return {}, 0


async def _phase_delete(app, pilot, path):
    """After the rename, `d` on the renamed phase and `y`: its task goes to Backlog."""
    await fx.press(pilot, "d")
    assert type(app.screen).__name__ == "ConfirmModal", type(app.screen).__name__
    await fx.press(pilot, "y")
    await fx.press(pilot, "escape")
    return {}, 0


DRIVERS = {
    "phase_move": _phase_move, "when_strip": _when_strip,
    "due_bump_cascade": _due_bump_cascade, "week_shift": _week_shift,
    "milestone": _milestone, "blocked_on": _blocked_on, "blocked_off": _blocked_off,
    "editor_three_fields": _editor_three_fields, "stage_move": _stage_move,
    "capture_waiting_append": _capture_waiting_append, "capture_dump": _capture_dump,
    "project_deleted": _project_deleted, "project_form": _project_form,
    "add_strip": _add_strip, "entry_roadblock": _entry_roadblock,
    "entry_followup": _entry_followup, "entry_resolve": _entry_resolve,
    "entry_task": _entry_task, "delete": _delete, "template_insert": _template_insert,
    "untracked_fields": _untracked_fields, "due_undo": _due_undo, "phase_undo": _phase_undo,
    "entry_task_undo": _entry_task_undo, "add_strip_undo": _add_strip_undo,
    "delete_undo": _delete_undo, "template_insert_undo": _template_insert_undo,
    "undo_stale_then_phase_move": _undo_stale_then_phase_move,
}


async def _route(tmp_path, clock, name: str) -> list[str]:
    """Run route `name` on a fresh fixture board; the lines it wrote, ids mapped."""
    if name == "capture_dump":
        clock.created = fx.NOW              # routes.capture_dump: created = now (deviation)
    async with _session(tmp_path, MUTATE.get(name)) as (app, pilot, path):
        ids, since = await DRIVERS[name](app, pilot, path)
        return fx.lines_as(path, ids, since)


def _shape_ok(line: str) -> None:
    """LLR-5910.1/.2/.3: a kind line starts `{"kind":`, holds exactly its kind's keys (with
    `undo` before `at` only when an undo wrote it); a legacy line holds exactly
    `legacy_keys`; every line ASCII."""
    assert line.isascii(), line
    rec = json.loads(line)
    keys = list(rec)
    if line.startswith(KIND_PREFIX):
        want = list(fx.KINDS[rec["kind"]])
        if rec.get("undo") is True:
            want.insert(len(want) - 1, "undo")
        if rec["kind"] == "board" and "task" not in rec:
            want.remove("task")
        assert keys == want, (keys, want)
    else:
        assert keys == LEGACY_KEYS, (keys, LEGACY_KEYS)


# =========================================================================== #
# AT rows
# =========================================================================== #
# one session, many routes, in an order that keeps each route's example true
_SESSION = ["blocked_on", "blocked_off", "stage_move", "delete", "delete_undo", "milestone",
            "phase_move", "phase_undo", "week_shift", "add_strip", "add_strip_undo",
            "entry_followup", "entry_resolve", "entry_task", "entry_task_undo",
            "capture_waiting_append", "editor_three_fields"]
_SESSION_DRIVERS = {"blocked_off": lambda a, p, h: _press_b(a, p, h),
                    "delete_undo": lambda a, p, h: _press_u(a, p, h),
                    "phase_undo": lambda a, p, h: _press_u(a, p, h),
                    "add_strip_undo": lambda a, p, h: _press_u(a, p, h)}


async def _press_b(app, pilot, path):
    await _select(pilot, _line("blocked_off")["task"])
    await fx.press(pilot, "b")
    return {}, 0


async def _press_u(app, pilot, path):
    await fx.press(pilot, "u")
    return {}, 0


async def _entry_task_undo_in_session(app, pilot, path):
    await fx.press(pilot, "u")
    return {}, 0


async def test_at_5910_every_route_writes_its_lines(tmp_path, frozen):
    """AT-5910 (HLR-5910; LLR-5910.1–.3): one session of seventeen routes
    (`routes.blocked_on` … `routes.editor_three_fields`, `_SESSION`), each by its key → the
    history holds exactly the concatenation of their `routes.<name>.lines` (generated ids
    mapped), each line ASCII, a kind line with exactly `constants.kinds[kind]` (`undo` before
    `at` only on an undo's), a phase move and a birth with exactly `constants.legacy_keys`,
    and the file ends in one LF. NC write the phase move as a kind line: RED."""
    _seam("append_records")
    drivers = dict(DRIVERS)
    drivers.update(_SESSION_DRIVERS)
    drivers["entry_task_undo"] = _entry_task_undo_in_session
    ids: dict = {}
    want: list[str] = []
    async with _session(tmp_path) as (app, pilot, path):
        for name in _SESSION:
            got, _since = await drivers[name](app, pilot, path)
            ids.update(got)
            want += R[name]["lines"]
        lines = fx.lines_as(path, ids)
        data = fx.hist_bytes(path)
    assert lines == want
    for line in lines:
        _shape_ok(line)
    assert data.endswith(b"\n") and not data.endswith(b"\n\n")


_AT_5911 = ["phase_move", "when_strip", "due_bump_cascade", "week_shift", "milestone",
            "blocked_on", "blocked_off", "editor_three_fields", "stage_move",
            "capture_waiting_append", "project_deleted", "project_form"]


@pytest.mark.parametrize("name", _AT_5911)
async def test_at_5911_every_task_change_reaches_the_log(tmp_path, frozen, name):
    """AT-5911 (HLR-5911; LLR-5911.1–.5): each task-changing route by its key — `]`, `d`,
    `+` and its cascade, `w`, `M`, `b` on and off, the editor, `>`, the capture filing of a
    waiting note, `P` → `d`, `P` → `e` — writes exactly `routes.<name>.lines`.
    NC record at the handler (the shipped `set_task_phase`): the form's cleared stage and the
    capture's blocked are never written: RED."""
    _seam("changes")
    assert await _route(tmp_path, frozen, name) == R[name]["lines"]


_AT_5912 = ["add_strip", "entry_task", "capture_dump", "delete", "template_insert"]


@pytest.mark.parametrize("name", _AT_5912)
async def test_at_5912_births_and_deletions_after_the_write(tmp_path, frozen, name):
    """AT-5912 (HLR-5912; LLR-5912.1, .3, .4): `a`, a `t:` entry and a capture dump write
    their birth, `del` its deletion, a template insert no birth — each exactly
    `routes.<name>.lines` (the Plan's keep is in the project-route file).
    NC the shipped `add_task` (the birth before the save): RED."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, name) == R[name]["lines"]


_AT_5914 = ["entry_roadblock", "entry_followup", "entry_resolve", "entry_task",
            "entry_task_undo"]


@pytest.mark.parametrize("name", _AT_5914)
async def test_at_5914_the_entry_log_in_the_history(tmp_path, frozen, name):
    """AT-5914 (HLR-5914; LLR-5914.1–.2): `E` with `b:`, `n:` on the roadblock, `r:` and
    `t:`, and `u` after the `t:` → exactly `routes.<name>.lines`, each entry with its
    stage, parent and kind. NC leave `parent` out: the follow-up's line differs: RED."""
    _seam("changes")
    assert await _route(tmp_path, frozen, name) == R[name]["lines"]


_AT_5916 = ["due_undo", "phase_undo", "entry_task_undo", "add_strip_undo", "delete_undo",
            "template_insert_undo"]


@pytest.mark.parametrize("name", _AT_5916)
async def test_at_5916_each_undo_writes_its_own_records(tmp_path, frozen, name):
    """AT-5916 (HLR-5916; LLR-5916.1–.4): `u` after each route — the cascade (`d`), `]`,
    the `t:` entry, the add, the delete, the template insert — writes exactly
    `routes.<name>.lines`, every one of them `"undo": true`, and the route it undoes wrote
    none with `undo` (the Plan's undo is in the project-route file).
    NC no undo mark: the due pulled back reads as a new slip: RED."""
    _seam("log_next")
    async with _session(tmp_path, MUTATE.get(name)) as (app, pilot, path):
        ids, since = await DRIVERS[name](app, pilot, path)
        before = fx.lines_as(path, ids)[:since]
        lines = fx.lines_as(path, ids, since)
    assert lines == R[name]["lines"]
    assert all(json.loads(ln).get("undo") is True for ln in lines)
    assert not any("undo" in json.loads(ln) for ln in before), before


# =========================================================================== #
# TC rows — the record format (LLR-5910.3, .4, .5)
# =========================================================================== #
async def test_tc_7102_a_phase_move_is_a_legacy_line(tmp_path, frozen):
    """TC-7102 (LLR-5910.3/1): `]` on API pagos → `routes.phase_move.lines`, one line with
    exactly `constants.legacy_keys` — no `kind`, `project` or `undo`.
    NC add `project` to the legacy line: RED."""
    _seam("append_records")
    lines = await _route(tmp_path, frozen, "phase_move")
    assert lines == R["phase_move"]["lines"]
    assert [list(json.loads(ln)) for ln in lines] == [LEGACY_KEYS]


async def test_tc_7103_order_phase_date_project(tmp_path, frozen):
    """TC-7103 (LLR-5910.4/2): the editor's one save of project, phase and due → per task
    phase, date, project: `routes.editor_three_fields.lines` line for line."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "editor_three_fields") == \
        R["editor_three_fields"]["lines"]


async def test_tc_7103_order_birth_then_entry(tmp_path, frozen):
    """TC-7103 (LLR-5910.4/5): a `t:` entry's one write → the queued birth first, then the
    project's `entry_added`: `routes.entry_task.lines` line for line."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "entry_task") == R["entry_task"]["lines"]


async def test_tc_7103_order_deletion_then_entry_removed(tmp_path, frozen):
    """TC-7103 (LLR-5910.4/6): `u` after the `t:` entry → the queued deletion first, then
    the `entry_removed`: `routes.entry_task_undo.lines` line for line."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "entry_task_undo") == R["entry_task_undo"]["lines"]


async def test_tc_7104_priority_title_archive_pin_write_nothing(tmp_path, frozen):
    """TC-7104 (LLR-5910.5/1): `!`, the editor's title, `t` and `x` → `routes.
    untracked_fields.lines` (`[]`). NC track `archived`: one line: RED."""
    _seam("snapshot")
    assert await _route(tmp_path, frozen, "untracked_fields") == R["untracked_fields"]["lines"]


async def test_tc_7104_template_insert_writes_nothing(tmp_path, frozen):
    """TC-7104 (LLR-5910.5/2): `I` Simple chain into Sitio Initech →
    `routes.template_insert.lines` (`[]`)."""
    _seam("snapshot")
    assert await _route(tmp_path, frozen, "template_insert") == R["template_insert"]["lines"]


# =========================================================================== #
# TC rows — task changes (LLR-5911.1–.5, .9)
# =========================================================================== #
async def test_tc_7105_bracket_writes_one_phase_line_after_the_board(tmp_path, frozen, io_spy):
    """TC-7105 (LLR-5911.1/1): `]` on API pagos → exactly `routes.phase_move.lines` (one
    line), and the board file was written before the history file was opened.
    NC the shipped `set_task_phase` append kept as well: two lines: RED."""
    _seam("append_records")
    async with _session(tmp_path) as (app, pilot, path):
        io_spy.watch(fx.hist_path(path))
        io_spy.watch_board(path)
        io_spy.reset()
        await _phase_move(app, pilot, path)
        lines = fx.lines_as(path)
    assert lines == R["phase_move"]["lines"]
    wrote, opened = io_spy.first("board_written", path), io_spy.first("open", fx.hist_path(path))
    assert wrote is not None and opened is not None and wrote < opened, io_spy.events


async def test_tc_7105_the_editor_phase_change(tmp_path, frozen):
    """TC-7105 (LLR-5911.1/2): the editor's phase change → `routes.editor_three_fields.
    lines[0]`, the legacy line, written once."""
    _seam("changes")
    lines = await _route(tmp_path, frozen, "editor_three_fields")
    want = R["editor_three_fields"]["lines"][0]
    assert lines[0] == want and lines.count(want) == 1


async def test_tc_7106_when_strip_due(tmp_path, frozen):
    """TC-7106 (LLR-5911.2/1): `d` on API pagos, `dec 25` → `routes.when_strip.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "when_strip") == R["when_strip"]["lines"]


async def test_tc_7106_plus_and_its_cascade(tmp_path, frozen):
    """TC-7106 (LLR-5911.2/2): `+` on API pagos and the cascade's push of Checkout →
    `routes.due_bump_cascade.lines` (3). NC record the moved task only: 1 line: RED."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "due_bump_cascade") == \
        R["due_bump_cascade"]["lines"]


async def test_tc_7106_week_shift_together(tmp_path, frozen):
    """TC-7106 (LLR-5911.2/3): `w` on API pagos with its chain → `routes.week_shift.lines`
    (4)."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "week_shift") == R["week_shift"]["lines"]


async def test_tc_7106_milestone_start_follows_due(tmp_path, frozen):
    """TC-7106 (LLR-5911.2/4): `M` on Pruebas → `routes.milestone.lines` (the start
    follows the due)."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "milestone") == R["milestone"]["lines"]


async def test_tc_7106_the_editor_due(tmp_path, frozen):
    """TC-7106 (LLR-5911.2/5): the editor's due → `routes.editor_three_fields.lines[1]`."""
    _seam("changes")
    lines = await _route(tmp_path, frozen, "editor_three_fields")
    assert lines[1:2] == R["editor_three_fields"]["lines"][1:2]


async def test_tc_7107_b_on(tmp_path, frozen):
    """TC-7107 (LLR-5911.3/1): `b` on API pagos → `routes.blocked_on.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "blocked_on") == R["blocked_on"]["lines"]


async def test_tc_7107_b_off(tmp_path, frozen):
    """TC-7107 (LLR-5911.3/2): `b` again → `routes.blocked_off.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "blocked_off") == R["blocked_off"]["lines"]


async def test_tc_7107_capture_filing_of_a_waiting_note(tmp_path, frozen):
    """TC-7107 (LLR-5911.3/3): `n`, a waiting note on Checkout, `alt+d` (the capture view's
    append into the open board) → `routes.capture_waiting_append.lines`.
    NC record `b` at its handler only: nothing written: RED."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "capture_waiting_append") == \
        R["capture_waiting_append"]["lines"]


async def test_tc_7108_editor_inbox_to_project(tmp_path, frozen):
    """TC-7108 (LLR-5911.4/1): the editor moves Llamar a Globex from the Inbox to Sitio
    Initech → `routes.editor_three_fields.lines[2]` (`project` = `to`).
    NC `project` = the old project: RED."""
    _seam("changes")
    lines = await _route(tmp_path, frozen, "editor_three_fields")
    assert lines[2:] == R["editor_three_fields"]["lines"][2:]


async def test_tc_7109_greater_moves_the_stage(tmp_path, frozen):
    """TC-7109 (LLR-5911.5/1): `>` on Checkout in the stage gantt →
    `routes.stage_move.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "stage_move") == R["stage_move"]["lines"]


async def test_tc_7113_a_phase_rename_moves_nothing(tmp_path, frozen):
    """TC-7113 (LLR-5911.9/1): `f`, Doing renamed `En curso` → `routes.phase_rename.lines`
    (`[]`), not `nc_without_rule` (one legacy line)."""
    _seam("rephase")
    async with _session(tmp_path) as (app, pilot, path):
        await _phase_rename(app, pilot, path)
        lines = fx.lines_as(path)
    assert lines == R["phase_rename"]["lines"]
    assert lines != R["phase_rename"]["nc_without_rule"]


async def test_tc_7113_a_phase_delete_moves_nothing(tmp_path, frozen):
    """TC-7113 (LLR-5911.9/2): after the rename, `En curso` deleted (API pagos to Backlog)
    → `routes.phase_delete.lines` (`[]`); then `]` on API pagos still writes its one
    legacy line from the phase it holds (the baseline followed both)."""
    _seam("rephase")
    async with _session(tmp_path) as (app, pilot, path):
        await _phase_rename(app, pilot, path)
        await _phase_delete(app, pilot, path)
        lines = fx.lines_as(path)
        await _select(pilot, "t-api")
        await fx.press(pilot, "right_square_bracket")
        after = [json.loads(ln) for ln in fx.lines_as(path)]
    assert lines == R["phase_delete"]["lines"]
    task = app.board.task_by_id("t-api")
    assert [(r["task"], r["from"], r["to"]) for r in after] == [
        ("t-api", app.board.phases[0], task.phase)]


# =========================================================================== #
# TC rows — births and deletions (LLR-5912.1–.4)
# =========================================================================== #
async def test_tc_7114_add_strip_birth_after_the_write(tmp_path, frozen, io_spy):
    """TC-7114 (LLR-5912.1/1): `a` `Revisar contrato mon` → `routes.add_strip.lines` (the
    birth at `created`), the board file written before the history file was opened.
    NC stamp the birth with the log's clock: `at` reads `now`: RED."""
    _seam("log_next")
    async with _session(tmp_path) as (app, pilot, path):
        io_spy.watch(fx.hist_path(path))
        io_spy.watch_board(path)
        io_spy.reset()
        ids, _s = await _add_strip(app, pilot, path)
        lines = fx.lines_as(path, ids)
    assert lines == R["add_strip"]["lines"]
    wrote, opened = io_spy.first("board_written", path), io_spy.first("open", fx.hist_path(path))
    assert wrote is not None and opened is not None and wrote < opened, io_spy.events


async def test_tc_7114_t_entry_birth_keeps_created(tmp_path, frozen):
    """TC-7114 (LLR-5912.1/2): a `t:` entry → `routes.entry_task.lines`: the birth's `at` is
    the task's `created` (`created`, one second before `now`), the entry's `at` is `now`.
    NC the birth stamped `now`: RED."""
    _seam("log_next")
    async with _session(tmp_path) as (app, pilot, path):
        ids, _s = await _entry_task(app, pilot, path)
        lines = fx.lines_as(path, ids)
        tid = next(k for k, v in ids.items() if v == _line("entry_task")["task"])
        created = app.board.task_by_id(tid).created
    assert lines == R["entry_task"]["lines"]
    birth, entry = (json.loads(ln) for ln in lines)
    assert birth["at"] == created == fx.EX["created"]
    assert entry["at"] == fx.EX["now"]


async def test_tc_7114_capture_dump_birth(tmp_path, frozen):
    """TC-7114 (LLR-5912.1/3): `n`, a note, `alt+d` into Portal Acme →
    `routes.capture_dump.lines`, its `at` the new task's `created` (the examples computed
    the dump with `created` = `now`, so the created clock reads `now` here)."""
    _seam("log_next")
    frozen.created = fx.NOW
    async with _session(tmp_path) as (app, pilot, path):
        ids, _s = await _capture_dump(app, pilot, path)
        lines = fx.lines_as(path, ids)
        created = app.board.task_by_id(next(iter(ids))).created
    assert lines == R["capture_dump"]["lines"]
    assert json.loads(lines[0])["at"] == created


def _fail_board_writes(monkeypatch, path) -> dict:
    """While `state["on"]`, the board file's write raises `PermissionError` inside the
    product's own `Board.save` (`Path.write_text`) and `save_atomic` (`write_atomic`)."""
    import importlib
    from taskboard import models
    state = {"on": False}
    target = Path(path).resolve()
    real_text, real_atomic = Path.write_text, models.write_atomic

    def refuse(p):
        raise PermissionError(13, "Permission denied", str(p))

    def write_text(self, *args, **kwargs):
        if state["on"] and Path(self).resolve() == target:
            refuse(self)
        return real_text(self, *args, **kwargs)

    def write_atomic(p, text):
        if state["on"] and Path(p).resolve() == target:
            refuse(p)
        return real_atomic(p, text)

    monkeypatch.setattr(Path, "write_text", write_text)
    for modname in ("taskboard.models", "taskboard.app", "taskboard.boards", "taskboard.inbox"):
        mod = importlib.import_module(modname)
        if getattr(mod, "write_atomic", None) is real_atomic:
            monkeypatch.setattr(mod, "write_atomic", write_atomic)
    return state


async def test_tc_7115_add_strip_failed_save_writes_no_birth(tmp_path, frozen, monkeypatch):
    """TC-7115 (LLR-5912.2/1): `a` `Revisar contrato mon` with the board file's write raising
    `PermissionError` → the history file gains 0 lines; the next write (`b` on API pagos)
    carries no birth either — exactly `routes.blocked_on.lines`.
    Base-visible: the shipped `add_task` appends the birth before its save
    (`shipped.add_task_appends_before_save`), so this fails on base by its assertion."""
    assert fx.EX["shipped"]["add_task_appends_before_save"] is True
    async with _session(tmp_path) as (app, pilot, path):
        state = _fail_board_writes(monkeypatch, path)
        before = [t.id for t in app.board.tasks]
        await _select(pilot, "t-inbox")
        state["on"] = True
        await _strip_line(pilot, "a", "Revisar contrato mon")
        state["on"] = False
        failed = fx.hist_lines(path)
        assert [t.id for t in app.board.tasks] == before, "the failed add stayed on the board"
        await fx.press(pilot, "escape")
        await _select(pilot, _line("blocked_on")["task"])
        await fx.press(pilot, "b")
        after = fx.lines_as(path)
    assert failed == []
    assert after == R["blocked_on"]["lines"]


async def test_tc_7115_t_entry_failed_save_writes_no_birth(tmp_path, frozen, monkeypatch):
    """TC-7115 (LLR-5912.2/2; TC-6375's `task` arm as amended by F-1): `E` `t: Configurar
    sandbox` with the board file's write raising `PermissionError` → the history file gains 0
    lines, and the next write (`b` on API pagos) is exactly `routes.blocked_on.lines`.
    Base-visible as TC-7115/1: fails on base by its assertion."""
    rec = _line("entry_task", 1)
    async with _session(tmp_path) as (app, pilot, path):
        state = _fail_board_writes(monkeypatch, path)
        before = [t.id for t in app.board.tasks]
        await _stage_row(pilot, ("stage", rec["project"], rec["stage"]))
        state["on"] = True
        await _strip_line(pilot, "E", "t: Configurar sandbox")
        state["on"] = False
        failed = fx.hist_lines(path)
        assert [t.id for t in app.board.tasks] == before, "the failed task stayed on the board"
        await fx.press(pilot, "escape")
        await _select(pilot, _line("blocked_on")["task"])
        await fx.press(pilot, "b")
        after = fx.lines_as(path)
    assert failed == []
    assert after == R["blocked_on"]["lines"]


async def test_tc_7116_del_writes_deleted(tmp_path, frozen):
    """TC-7116 (LLR-5912.3/1): `del` on Pruebas, `y` → `routes.delete.lines`.
    NC no deletion record: `[]`: RED."""
    _seam("deleted")
    assert await _route(tmp_path, frozen, "delete") == R["delete"]["lines"]


async def test_tc_7116_undo_of_an_add_writes_deleted(tmp_path, frozen):
    """TC-7116 (LLR-5912.3/2): `u` after the add strip → `routes.add_strip_undo.lines`."""
    _seam("deleted")
    assert await _route(tmp_path, frozen, "add_strip_undo") == R["add_strip_undo"]["lines"]


async def test_tc_7116_undo_of_a_t_entry_writes_deleted(tmp_path, frozen):
    """TC-7116 (LLR-5912.3/3): `u` after the `t:` entry → `routes.entry_task_undo.lines[0]`
    (its task's deletion)."""
    _seam("deleted")
    lines = await _route(tmp_path, frozen, "entry_task_undo")
    assert lines[:1] == R["entry_task_undo"]["lines"][:1]


async def test_tc_7117_template_insert_no_birth(tmp_path, frozen):
    """TC-7117 (LLR-5912.4/1): `I` Simple chain → `routes.template_insert.lines` (`[]`): no
    birth line for the three tasks. NC queue births in `_on_template_picked`: RED."""
    _seam("log_next")
    lines = await _route(tmp_path, frozen, "template_insert")
    assert lines == R["template_insert"]["lines"]


# =========================================================================== #
# TC rows — entries (LLR-5914.1–.2)
# =========================================================================== #
async def test_tc_7122_a_roadblock(tmp_path, frozen):
    """TC-7122 (LLR-5914.1/1): `E` on Contenido, `b: Faltan textos legales @ana +luis next
    tue` → `routes.entry_roadblock.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "entry_roadblock") == R["entry_roadblock"]["lines"]


async def test_tc_7122_a_followup_with_its_parent(tmp_path, frozen):
    """TC-7122 (LLR-5914.1/2): `E` on the roadblock, `n: Escribí a soporte next mon` →
    `routes.entry_followup.lines` (parent `e-rb1`). NC no `parent`: RED."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "entry_followup") == R["entry_followup"]["lines"]


async def test_tc_7122_a_resolve(tmp_path, frozen):
    """TC-7122 (LLR-5914.1/3): `E` on the roadblock, `r: Llegaron las credenciales` →
    `routes.entry_resolve.lines`."""
    _seam("changes")
    assert await _route(tmp_path, frozen, "entry_resolve") == R["entry_resolve"]["lines"]


async def test_tc_7122_a_task_entry_with_its_birth(tmp_path, frozen):
    """TC-7122 (LLR-5914.1/4): `E` on Desarrollo, `t: Configurar sandbox` (one write) →
    `routes.entry_task.lines[1]` after its birth."""
    _seam("changes")
    lines = await _route(tmp_path, frozen, "entry_task")
    assert lines[1:] == R["entry_task"]["lines"][1:]


async def test_tc_7123_undo_removes_the_entry(tmp_path, frozen):
    """TC-7123 (LLR-5914.2/1): `u` after the `t:` entry → `routes.entry_task_undo.lines[1]`
    (`entry_removed`). NC entries compared by count: nothing written: RED."""
    _seam("changes")
    lines = await _route(tmp_path, frozen, "entry_task_undo")
    assert lines[1:] == R["entry_task_undo"]["lines"][1:]


# =========================================================================== #
# TC rows — the undo (LLR-5916.1–.4)
# =========================================================================== #
async def test_tc_7127_cascade_undo_marked(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/1): `u` after `d` `dec 25` on API pagos (the cascade branch) →
    `routes.due_undo.lines`, `undo: true`. NC the mark left out: RED."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "due_undo") == R["due_undo"]["lines"]


async def test_tc_7127_plain_undo_marked(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/2): `u` after `]` (the plain branch) → `routes.phase_undo.lines`."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "phase_undo") == R["phase_undo"]["lines"]


async def test_tc_7127_entry_undo_marked(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/4): `u` after the `t:` entry (the entry branch) →
    `routes.entry_task_undo.lines`, both marked."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "entry_task_undo") == R["entry_task_undo"]["lines"]


async def test_tc_7127_created_undo_marked(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/5): `u` after the add strip (the created branch) →
    `routes.add_strip_undo.lines`."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "add_strip_undo") == R["add_strip_undo"]["lines"]


async def test_tc_7127_deleted_undo_marked(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/6): `u` after `del` (the plain branch, a deleted task) →
    `routes.delete_undo.lines`."""
    _seam("log_next")
    assert await _route(tmp_path, frozen, "delete_undo") == R["delete_undo"]["lines"]


async def test_tc_7127_a_stale_undo_marks_nothing(tmp_path, frozen):
    """TC-7127 (LLR-5916.1/7, E3-R1-11): `u` over an undo stack of only a stale entry writes
    nothing; the `]` after it → `routes.undo_stale_then_phase_move.lines`, the legacy line,
    no `undo` anywhere. NC the mark set before the stale check: the `]` is written as a
    `phase` kind line with `undo`: RED."""
    _seam("log_next")
    lines = await _route(tmp_path, frozen, "undo_stale_then_phase_move")
    assert lines == R["undo_stale_then_phase_move"]["lines"]
    assert not any("undo" in json.loads(ln) for ln in lines)


async def test_tc_7128_phase_undo_is_a_kind_line(tmp_path, frozen):
    """TC-7128 (LLR-5916.2/1): `u` after `]` → `routes.phase_undo.lines`: a `phase` kind
    line (it starts `{"kind":`), never a legacy line. NC a legacy line with `undo`: RED."""
    _seam("log_next")
    lines = await _route(tmp_path, frozen, "phase_undo")
    assert lines == R["phase_undo"]["lines"]
    assert all(ln.startswith(KIND_PREFIX) and json.loads(ln)["kind"] == "phase"
               for ln in lines)


async def test_tc_7129_put_back_writes_deleted_null_to_phase(tmp_path, frozen):
    """TC-7129 (LLR-5916.3/1): `u` after `del` on Pruebas → `routes.delete_undo.lines`, one
    `deleted` record from null to the task's phase. NC a birth line instead: RED."""
    _seam("deleted")
    lines = await _route(tmp_path, frozen, "delete_undo")
    assert lines == R["delete_undo"]["lines"]
    rec = json.loads(lines[0])
    assert (rec["kind"], rec["from"]) == ("deleted", None)


async def test_tc_7130_template_undo_deletes_three(tmp_path, frozen):
    """TC-7130 (LLR-5916.4/2): `u` after the template insert → `routes.template_insert_undo.
    lines` (3 `deleted`, `undo: true`). NC rely on the difference: 0 deletions: RED."""
    _seam("deleted")
    assert await _route(tmp_path, frozen, "template_insert_undo") == \
        R["template_insert_undo"]["lines"]
