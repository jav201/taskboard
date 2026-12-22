"""incR1 (batch 2026-12-18-batch-02) — the action log through the pilot, part 2: the project
form (`P` → `e`), the project delete (`P` → `d`), the Plan's keep (`p` … `ctrl+s`) and its undo,
a team sync's change of a shared project, the failure notice, the flow view and the added list
over a file with kind lines, and the privacy of the log.

HLR-5913, HLR-5921, HLR-5923, HLR-5924 · LLR-5910.4, LLR-5911.4, .5, LLR-5912.4, LLR-5913.1–.3,
.5, .6, LLR-5916.1, .4, LLR-5917.1, .2, LLR-5918.4, .5, LLR-5921.3, LLR-5923.1, .2, LLR-5924.1,
.2, LLR-5925.4 · AT-5913, AT-5921, AT-5923, AT-5924 · TC-7103, TC-7108, TC-7109, TC-7117..7120,
TC-7127, TC-7130..7132, TC-7139, TC-7140, TC-7154, TC-7159..7162, TC-7166..7168.

Why these matter: the postmortem (R2) reads planned against actual per stage, the project's
date slips and its status from these records; a record lost, misordered or written for a
failed save makes the compilation lie. The flow view and the added list must not change
because the file now also holds kind lines, and nothing the owner typed may reach the log.

Every expected value comes from `incR1/examples/examples.json` through `history_fixture`
(`fx.EX`), never retyped; the ids the app generates (the Plan's stage and task ids, the form's
new stage) are mapped to the examples' ids (`fx.remap`). R1's seams are reached lazily inside
each body (`_seam()`), so every node fails RED on the base tree on its own; the two
base-visible cases (TC-7154/1, TC-7168/1) fail there by their own assertion.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

import history_fixture as fx
import plan_keep_fixture as pk
import entries_fixture as ef
from history_fixture import frozen, io_spy, no_clipboard, notices, r1_history_state  # noqa: F401

ACME, INIT = "p-acme", "p-init"
SIZE = fx.SIZE
# LLR-6003.1 (inc10A): concise full-log warning fits unclipped on clock row at 194/196 cols
FULL = json.loads(
    (Path(__file__).resolve().parents[1] / ".dev-flow" / "2026-12-21-batch-01"
     / "inc10A" / "examples" / "examples.json").read_text(encoding="utf-8")
)["full_message"]["new"]
TITLE = fx.C["notice_title"]
KIND_PREFIX = fx.C["kind_prefix"]
# the owner's Plan text: the two stages and the task of `routes.plan_keep` (sizes in working
# days on the board's calendar; `!` marks the solo stage); the deadline arm adds its line
PLAN_TEXT = "Descubrimiento 5\n  - Entrevistas\n! QA 3"
DEADLINE_LINE = "by dec 30"


def _seam(name: str = "append_records"):
    """R1's writer (or another R1 name): absent on base, so the node fails RED there."""
    return fx.need("taskboard.history", name)


def _lines(key: str, field: str = "lines") -> list[str]:
    return fx.ex("routes", key, field)


# --------------------------------------------------------------------------- #
# boards
# --------------------------------------------------------------------------- #
def _build(path: Path, mutate=None, extra_settings: dict | None = None) -> Path:
    """The fixture board (`fx.fixture_objects`) at `path`, with `extra_settings` merged into
    the start-up settings (team mode); no history file."""
    from taskboard.models import Board
    if not extra_settings:
        return fx.build_fixture(path, mutate)
    projects, tasks = fx.fixture_objects()
    if mutate is not None:
        mutate(projects, tasks)
    settings = fx.board_settings()
    settings.update(extra_settings)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Board(projects, tasks, path, settings).save()
    hp = fx.hist_path(path)
    if hp.is_file():
        hp.unlink()
    return path


def _main(tmp_path, mutate=None, extra_settings=None) -> Path:
    return _build(Path(tmp_path) / "main" / "board.json", mutate, extra_settings)


def _stored(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _full_log(path: Path) -> Path:
    """A history file of exactly `constants.cap_bytes` (sparse where the system allows),
    its last byte a newline: no record fits any more."""
    hp = fx.hist_path(path)
    cap = fx.C["cap_bytes"]
    with open(hp, "wb") as f:
        f.truncate(cap - 1)
        f.seek(cap - 1)
        f.write(b"\n")
    assert hp.stat().st_size == cap
    return hp


# --------------------------------------------------------------------------- #
# the routes, driven by their keys
# --------------------------------------------------------------------------- #
async def _select(pilot, tid: str) -> None:
    """The kanban (`4`) with task `tid` selected (as AT-A1 selects)."""
    app = pilot.app
    if app.view_mode != "kanban":
        await fx.press(pilot, "4")
    app.selected_task_id = tid
    app.refresh_view()
    await fx.settle(pilot)


async def _form(pilot, pid: str, edit) -> None:
    """`P` → `e` on `pid`, `edit(pilot, screen)`, `alt+s`, `esc`."""
    screen = await pk.open_edit(pilot, pid)
    await edit(pilot, screen)
    await pk.form_save_and_close(pilot)


async def _form_stages(pilot, screen) -> None:
    """`routes.project_form`: Desarrollo renamed `Desarrollo web` and its end slipped to
    2027-01-22, QA removed (`alt+x`), UAT added (`alt+n`) 2027-01-25..2027-01-29."""
    await pk.form_stage(pilot, screen, 1)
    await pk.fill(pilot, screen, "f-stage-name", "Desarrollo web")
    await pk.fill(pilot, screen, "f-stage-end", "2027-01-22")
    await pk.form_stage(pilot, screen, 2)
    await pk.post_key(pilot, "alt+x", "x")
    await pk.post_key(pilot, "alt+n", "n")
    await pk.fill(pilot, screen, "f-stage-name", "UAT")
    await pk.fill(pilot, screen, "f-stage-start", "2027-01-25")
    await pk.fill(pilot, screen, "f-stage-end", "2027-01-29")
    assert pk.form_names(screen) == ["Diseño", "Desarrollo web", "UAT"], pk.form_names(screen)


async def _form_status_due(pilot, screen) -> None:
    """`routes.project_form_status_due`: the due 2027-02-12, the status `completed`."""
    from textual.widgets import Select
    await pk.fill(pilot, screen, "f-due", "2027-02-12")
    screen.query_one("#f-status", Select).value = "completed"
    await fx.settle(pilot, 2)


async def _form_stage_done(pilot, screen) -> None:
    """`routes.stage_done`: Desarrollo's state `done` (the form stamps `closed`)."""
    from textual.widgets import Select
    await pk.form_stage(pilot, screen, 1)
    screen.query_one("#f-stage-state", Select).value = "done"
    await fx.settle(pilot, 2)


def _rename(index: int, name: str):
    async def edit(pilot, screen):
        await pk.form_stage(pilot, screen, index)
        await pk.fill(pilot, screen, "f-stage-name", name)
    return edit


def _uat_ids(app) -> dict:
    """The form's new stage id → the examples' `s-uat`."""
    sid = next(s["id"] for s in app.board.project_by_id(ACME).stages if s["name"] == "UAT")
    return {sid: "s-uat"}


async def _keep(pilot, deadline: bool = False) -> dict:
    """The Plan on Sitio Initech (`4`, `F` to focus it, `p`), the owner's text, `ctrl+s`.
    Returns the generated ids → the examples' `k1`, `k2`, `t-k1`."""
    app = pilot.app
    await fx.press(pilot, "4")
    for _ in range(len(app.board.projects) + 2):
        if app.focused_project_id == INIT:
            break
        await fx.press(pilot, "F")
    assert app.focused_project_id == INIT, app.focused_project_id
    await fx.press(pilot, "p")
    assert type(app.screen).__name__ == "PlanView", type(app.screen).__name__
    before = [t.id for t in app.board.tasks]
    # the whole field replaced (a Plan reopened after a kept one holds that text)
    await pk.set_text(pilot, PLAN_TEXT + ("\n" + DEADLINE_LINE if deadline else ""))
    await pk.keep(pilot)
    assert type(app.screen).__name__ != "PlanView", "the keep was not accepted"
    stages = app.board.project_by_id(INIT).stages
    assert len(stages) == 2, stages
    new = fx.new_ids(before, [t.id for t in app.board.tasks])
    assert len(new) == 1, new
    return {stages[0]["id"]: "k1", stages[1]["id"]: "k2", new[0]: "t-k1"}


def _team_dir(tmp_path, status: str, version: int = 1) -> Path:
    """A shared team folder whose `team.json` declares Portal Acme with `status`."""
    sd = Path(tmp_path) / "shared"
    sd.mkdir(exist_ok=True)
    (sd / "team.json").write_text(json.dumps({
        "version": version, "phases": ["Backlog", "Doing", "Done"],
        "roster": [{"id": "me", "name": "Me", "hue": "mut"}],
        "projects": [{"id": ACME, "name": "Portal Acme", "status": status}]}),
        encoding="utf-8")
    return sd


# --------------------------------------------------------------------------- #
# HLR-5913 / LLR-5913.1–.3 — the project form
# --------------------------------------------------------------------------- #
async def _project_form_lines(tmp_path, frozen) -> list[str]:
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _form(pilot, ACME, _form_stages)
        ids = _uat_ids(app)
        assert app.board.task_by_id("t-qa").stage is None
    return fx.lines_as(path, ids)


async def test_tc_7103_order_tasks_before_stages_removed_added_changed(tmp_path, frozen):
    """TC-7103/3 (LLR-5910.4): `P` → `e` on Portal Acme (`routes.project_form`) writes, in
    order, the task's `stage` record, then `stage_removed`, `stage_added`, `stage_changed`
    name, `stage_changed` end: `routes.project_form.lines` line for line.
    NC projects before tasks: line 0 moves to the end: RED."""
    _seam()
    assert await _project_form_lines(tmp_path, frozen) == _lines("project_form")


async def test_tc_7109_the_form_clears_a_removed_stage(tmp_path, frozen):
    """TC-7109/2 (LLR-5911.5): the form removes QA, so Pruebas loses its stage: one `stage`
    record s-qa → null (`routes.project_form.lines[0]`).
    NC only `<`/`>` recorded: the line is missing: RED."""
    _seam()
    got = await _project_form_lines(tmp_path, frozen)
    want = _lines("project_form")[0]
    assert want in got and [json.loads(x)["kind"] for x in got].count("stage") == 1, got
    assert got[0] == want


async def test_tc_7118_form_adds_uat(tmp_path, frozen):
    """TC-7118/2 (LLR-5913.1): the form adds UAT: one `stage_added` to its five values
    (`routes.project_form.lines[2]`, the new stage's id mapped to `s-uat`).
    NC `to` without `solo`: RED."""
    _seam()
    got = await _project_form_lines(tmp_path, frozen)
    want = _lines("project_form")[2]
    assert [x for x in got if json.loads(x)["kind"] == "stage_added"] == [want], got


async def test_tc_7119_form_removes_qa_with_its_values(tmp_path, frozen):
    """TC-7119/1 (LLR-5913.2): the form removes QA: one `stage_removed` from its baseline
    values, `solo` true included (`routes.project_form.lines[1]`).
    NC `from` read from the board now: null: RED."""
    _seam()
    got = await _project_form_lines(tmp_path, frozen)
    want = _lines("project_form")[1]
    assert [x for x in got if json.loads(x)["kind"] == "stage_removed"] == [want], got


async def test_tc_7120_form_renames(tmp_path, frozen):
    """TC-7120/1 (LLR-5913.3): Desarrollo renamed `Desarrollo web`: one `stage_changed`
    `name` (`routes.project_form.lines[3]`)."""
    _seam()
    got = await _project_form_lines(tmp_path, frozen)
    want = _lines("project_form")[3]
    names = [x for x in got if json.loads(x).get("field") == "name"]
    assert names == [want], got


async def test_tc_7120_form_slips_the_end(tmp_path, frozen):
    """TC-7120/2 (LLR-5913.3): Desarrollo's end 2027-01-15 → 2027-01-22: one
    `stage_changed` `end` (`routes.project_form.lines[4]`)."""
    _seam()
    got = await _project_form_lines(tmp_path, frozen)
    want = _lines("project_form")[4]
    ends = [x for x in got if json.loads(x).get("field") == "end"]
    assert ends == [want], got


async def test_tc_7120_state_done_and_closed_not_logged(tmp_path, frozen):
    """TC-7120/3 (LLR-5913.3): Desarrollo set `done` in the form (which stamps `closed`):
    exactly `routes.stage_done.lines` — the `state` change, no line for `closed`.
    NC track `closed`: a second line: RED."""
    _seam()
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _form(pilot, ACME, _form_stage_done)
        dev = next(s for s in app.board.project_by_id(ACME).stages if s["id"] == "s-dev")
        assert dev["state"] == "done" and dev["closed"] == fx.TODAY.isoformat(), dev
    assert fx.lines_as(path) == _lines("stage_done")


# --------------------------------------------------------------------------- #
# LLR-5913.5 / .6 — the project's status, start and due
# --------------------------------------------------------------------------- #
async def _status_due_lines(tmp_path) -> list[str]:
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _form(pilot, ACME, _form_status_due)
        p = app.board.project_by_id(ACME)
        assert (p.status, p.due_date) == ("completed", "2027-02-12"), (p.status, p.due_date)
    return fx.lines_as(path)


async def test_tc_7166_the_form_changes_the_status(tmp_path, frozen):
    """TC-7166/1 (LLR-5913.5): `P` → `e`, status on track → completed: one `status` record
    (`routes.project_form_status_due.lines[1]`).
    NC status not tracked: the line is missing: RED."""
    _seam()
    got = await _status_due_lines(tmp_path)
    want = _lines("project_form_status_due")[1]
    assert [x for x in got if json.loads(x)["kind"] == "status"] == [want], got


async def test_tc_7167_the_form_slips_the_projects_due(tmp_path, frozen):
    """TC-7167/1 (LLR-5913.6): `P` → `e`, the project's due 2027-01-29 → 2027-02-12: one
    `project_date` record (`routes.project_form_status_due.lines[0]`).
    NC written as a `date` record with `task` null: RED."""
    _seam()
    got = await _status_due_lines(tmp_path)
    want = _lines("project_form_status_due")[0]
    assert [x for x in got if json.loads(x)["kind"] == "project_date"] == [want], got


async def test_tc_7103_order_project_due_then_status(tmp_path, frozen):
    """TC-7103/7 (LLR-5910.4): the project's due before its status, nothing else:
    `routes.project_form_status_due.lines` line for line."""
    _seam()
    assert await _status_due_lines(tmp_path) == _lines("project_form_status_due")


@pytest.mark.parametrize("arm", ["next_write", "next_write_is_undo"])
async def test_tc_7166_two_sync_ticks_then_a_write_one_status_record(tmp_path, frozen, arm):
    """TC-7166/2 (LLR-5913.5, E3-R1-4 accepted as stated): a teammate's `team.json` sets
    Portal Acme `paused`; two `_run_team_sync` passes change it in memory (no write); then
    `b` on API pagos writes `routes.team_config_next_write.lines` — the `blocked` record,
    then ONE `status` record, no `undo`. The accepted undo case: `]`, one sync pass, `u` →
    `routes.team_config_next_write_is_undo.lines`, both records `undo: true`.
    NC status not tracked: the `status` line is missing: RED."""
    _seam()
    sd = _team_dir(tmp_path, "on_track", version=1)
    path = _main(tmp_path, extra_settings={"team_shared_dir": str(sd), "team_user_id": "me"})
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        assert app.team_state is not None, "team mode is off"
        await _select(pilot, "t-api")
        if arm == "next_write":
            _team_dir(tmp_path, "paused", version=2)
            for _tick in range(2):
                app._run_team_sync()
            assert app.board.project_by_id(ACME).status == "paused"
            since = len(fx.hist_lines(path))
            await fx.press(pilot, "b")
            assert app.board.task_by_id("t-api").blocked is True
            assert fx.lines_as(path, since=since) == _lines("team_config_next_write")
        else:
            await fx.press(pilot, "right_square_bracket")
            assert app.board.task_by_id("t-api").phase == "Done"
            _team_dir(tmp_path, "paused", version=2)
            app._run_team_sync()
            since = len(fx.hist_lines(path))
            await fx.press(pilot, "u")
            assert app.board.task_by_id("t-api").phase == "Doing"
            assert fx.lines_as(path, since=since) == _lines("team_config_next_write_is_undo")


# --------------------------------------------------------------------------- #
# LLR-5911.4 — the project delete
# --------------------------------------------------------------------------- #
async def test_tc_7108_project_deleted_tasks_to_inbox(tmp_path, frozen):
    """TC-7108/2 (LLR-5911.4): Sitio Initech deleted (`P` → `d`, `y`) while Llamar a Globex is
    in it: the task goes to the Inbox, one `project` record with `project` and `to` null
    (`routes.project_deleted.lines`).
    NC `project` = the old project: the line differs: RED."""
    _seam()

    def in_init(projects, tasks):
        next(t for t in tasks if t.id == "t-inbox").project_id = INIT

    path = _main(tmp_path, in_init)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await pk.open_picker(pilot, INIT)
        await fx.press(pilot, "d")
        assert type(app.screen).__name__ == "ConfirmModal", type(app.screen).__name__
        await fx.press(pilot, "y")
        assert app.board.project_by_id(INIT) is None
        assert app.board.task_by_id("t-inbox").project_id is None
    assert fx.lines_as(path) == _lines("project_deleted")


# --------------------------------------------------------------------------- #
# LLR-5913.1, .2, .6, LLR-5912.4, LLR-5916.1, .4 — the Plan's keep and its undo
# --------------------------------------------------------------------------- #
async def _keep_session(tmp_path, *, deadline=False, undo=False, spy=None):
    """The keep (and its `u`): (the keep's lines, the undo's lines), ids mapped."""
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        if spy is not None:
            spy.watch(fx.hist_path(path))
            spy.watch_board(path)
            spy.reset()
        ids = await _keep(pilot, deadline=deadline)
        kept = fx.lines_as(path, ids)
        undone = None
        if undo:
            since = len(fx.hist_lines(path))
            await fx.press(pilot, "u")
            assert app.board.project_by_id(INIT).stages == [], "the keep was not undone"
            undone = fx.lines_as(path, ids, since=since)
    return kept, undone


async def test_tc_7118_keep_adds_two_stages(tmp_path, frozen):
    """TC-7118/1 (LLR-5913.1): `ctrl+s` on Sitio Initech keeps two stages: two `stage_added`
    to `{name, start, end, state, solo}` — QA's `solo` true — exactly `routes.plan_keep.lines`
    (ids mapped to `k1`, `k2`).
    NC `to` without `solo`: the QA line loses `"solo": true`: RED."""
    _seam()
    kept, _u = await _keep_session(tmp_path)
    assert kept == _lines("plan_keep")


async def test_tc_7117_keep_no_birth(tmp_path, frozen):
    """TC-7117/2 (LLR-5912.4): the keep adds a task (Entrevistas) and writes no birth: no
    legacy line among `routes.plan_keep.lines`; every line a kind line.
    NC births queued in the keep: a `{"task", "from": null, …}` line: RED."""
    _seam()
    kept, _u = await _keep_session(tmp_path)
    assert kept and all(x.startswith(KIND_PREFIX) for x in kept), kept
    assert kept == _lines("plan_keep")


async def test_tc_7131_board_before_history_keep(tmp_path, frozen, io_spy):
    """TC-7131/3 (LLR-5917.1): the keep's one `save_atomic` writes the board file before the
    history file is opened (a spy on the writes); the lines are `routes.plan_keep.lines`.
    NC history first: RED."""
    _seam()
    kept, _u = await _keep_session(tmp_path, spy=io_spy)
    path = Path(tmp_path) / "main" / "board.json"
    board_at = io_spy.first("board_written", path)
    hist_at = io_spy.first("open", fx.hist_path(path))
    assert board_at is not None and hist_at is not None, io_spy.events
    assert board_at < hist_at, io_spy.events
    assert kept == _lines("plan_keep")


async def test_tc_7127_plan_undo_marked(tmp_path, frozen):
    """TC-7127/3 (LLR-5916.1): `u` after the keep: every record of that write carries
    `undo: true` — `routes.plan_keep_undo.lines` — and the keep's own lines carry none.
    NC the mark left out: RED."""
    _seam()
    kept, undone = await _keep_session(tmp_path, undo=True)
    assert undone == _lines("plan_keep_undo")
    assert all(json.loads(x).get("undo") is True for x in undone), undone
    assert not any("undo" in json.loads(x) for x in kept), kept


async def test_tc_7130_keep_undo_deletes_its_task(tmp_path, frozen):
    """TC-7130/1 (LLR-5916.4): `u` after the keep removes Entrevistas: one `deleted` record
    (`routes.plan_keep_undo.lines[0]`).
    NC rely on the difference: 0 deletions: RED."""
    _seam()
    _k, undone = await _keep_session(tmp_path, undo=True)
    want = _lines("plan_keep_undo")[0]
    assert [x for x in undone if json.loads(x)["kind"] == "deleted"] == [want], undone


async def test_tc_7119_keep_undo_removes_the_stages(tmp_path, frozen):
    """TC-7119/2 (LLR-5913.2): `u` after the keep removes both stages: two `stage_removed`
    from their kept values (`routes.plan_keep_undo.lines[1..2]`)."""
    _seam()
    _k, undone = await _keep_session(tmp_path, undo=True)
    want = _lines("plan_keep_undo")[1:3]
    assert [x for x in undone if json.loads(x)["kind"] == "stage_removed"] == want, undone


async def test_tc_7103_order_queued_first(tmp_path, frozen):
    """TC-7103/4 (LLR-5910.4): the plan undo's queued deletion comes before the differences:
    `routes.plan_keep_undo.lines` line for line."""
    _seam()
    _k, undone = await _keep_session(tmp_path, undo=True)
    assert undone == _lines("plan_keep_undo")


async def test_tc_7167_the_keep_sets_the_empty_due(tmp_path, frozen):
    """TC-7167/2 (LLR-5913.6): the keep with the deadline Dec 30 on a project with no due
    sets it: `project_date` due null → 2026-12-30 before the two `stage_added`
    (`routes.plan_keep_deadline.lines`)."""
    _seam()
    kept, _u = await _keep_session(tmp_path, deadline=True)
    assert kept == _lines("plan_keep_deadline")


async def test_tc_7167_the_plan_undo_gives_the_due_back(tmp_path, frozen):
    """TC-7167/3 (LLR-5913.6): `u` after that keep gives the due back: `project_date`
    2026-12-30 → null, `undo: true` (`routes.plan_keep_deadline_undo.lines[1]`)."""
    _seam()
    _k, undone = await _keep_session(tmp_path, deadline=True, undo=True)
    want = _lines("plan_keep_deadline_undo")[1]
    assert [x for x in undone if json.loads(x)["kind"] == "project_date"] == [want], undone


async def test_tc_7103_order_queued_then_project_date_then_stages(tmp_path, frozen):
    """TC-7103/8 (LLR-5910.4): the queued deletion, then the project's due, then the stages:
    `routes.plan_keep_deadline_undo.lines` line for line."""
    _seam()
    _k, undone = await _keep_session(tmp_path, deadline=True, undo=True)
    assert undone == _lines("plan_keep_deadline_undo")


async def test_at_5913_stage_and_project_changes_from_the_form_and_the_keep(tmp_path, frozen):
    """AT-5913 (HLR-5913): one session — the form's stages (`routes.project_form`), the
    project's due and status (`routes.project_form_status_due`), a stage set done
    (`routes.stage_done`), the keep (`routes.plan_keep`), its undo (`routes.plan_keep_undo`)
    and the keep with the deadline (`routes.plan_keep_deadline`) — each write appends exactly
    its route's lines."""
    _seam()
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)

        async def step(run, key, ids=None):
            since = len(fx.hist_lines(path))
            got = await run()
            assert fx.lines_as(path, ids if ids is not None else got, since=since) == \
                _lines(key), key

        async def form_stages():
            await _form(pilot, ACME, _form_stages)
            return _uat_ids(app)

        async def status_due():
            await _form(pilot, ACME, _form_status_due)
            return {}

        async def stage_done():
            await _form(pilot, ACME, _form_stage_done)
            return {}

        await step(form_stages, "project_form")
        await step(status_due, "project_form_status_due")
        await step(stage_done, "stage_done")
        ids: dict = {}

        async def keep():
            ids.update(await _keep(pilot))
            return ids

        async def undo():
            await fx.press(pilot, "u")
            return ids

        await step(keep, "plan_keep")
        await step(undo, "plan_keep_undo")
        ids2: dict = {}

        async def keep_deadline():
            ids2.update(await _keep(pilot, deadline=True))
            return ids2

        await step(keep_deadline, "plan_keep_deadline")


# --------------------------------------------------------------------------- #
# LLR-5917.2 — the project form's failed save and its rollback
# --------------------------------------------------------------------------- #
def _failing_board_write(monkeypatch, path: Path) -> dict:
    """While `armed`, the board file's write raises `PermissionError` inside the shipped
    `Board.save` (`Path.write_text`) and `write_atomic`: the product's own failure path."""
    from taskboard import models
    state = {"armed": False}
    target = Path(path).resolve()
    real_text, real_atomic = Path.write_text, models.write_atomic

    def write_text(self, *a, **k):
        if state["armed"] and Path(self).resolve() == target:
            raise PermissionError(13, "Permission denied", str(self))
        return real_text(self, *a, **k)

    def write_atomic(p, text):
        if state["armed"] and Path(p).resolve() == target:
            raise PermissionError(13, "Permission denied", str(p))
        return real_atomic(p, text)

    monkeypatch.setattr(Path, "write_text", write_text)
    monkeypatch.setattr(models, "write_atomic", write_atomic)
    return state


async def test_tc_7132_the_forms_failed_save_and_rollback_log_nothing(tmp_path, frozen,
                                                                       monkeypatch):
    """TC-7132/4 (LLR-5917.2, E3-R1-12): `P` → `e` on Portal Acme — the due, a rename and QA
    removed — with the board write raising `PermissionError`: the form rolls back and warns;
    the history gains `routes.form_failed_save_rollback.lines` (none); then a write with no
    tracked change (`t`, pin) gains `next_write` (none).
    NC take the baseline on the failed write: the rollback is recorded at the next write: RED."""
    _seam()
    path = _main(tmp_path)
    fail = _failing_board_write(monkeypatch, path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)

        async def edit(pilot, screen):
            await pk.fill(pilot, screen, "f-due", "2027-02-12")
            await pk.form_stage(pilot, screen, 1)
            await pk.fill(pilot, screen, "f-stage-name", "Desarrollo web")
            await pk.form_stage(pilot, screen, 2)
            await pk.post_key(pilot, "alt+x", "x")

        screen = await pk.open_edit(pilot, ACME)
        await edit(pilot, screen)
        before = fx.hist_bytes(path)
        fail["armed"] = True
        await fx.press(pilot, "alt+s")
        fail["armed"] = False
        acme = app.board.project_by_id(ACME)
        assert acme.due_date == "2027-01-29" and len(acme.stages) == 3, "no rollback"
        assert app.board.task_by_id("t-qa").stage == "s-qa"
        assert fx.lines_as(path) == _lines("form_failed_save_rollback")
        assert fx.hist_bytes(path) == before
        while type(app.screen).__name__ != "Screen":
            await fx.press(pilot, "escape")
        await _select(pilot, "t-api")
        await fx.press(pilot, "t")
        assert _stored(path)["tasks"][1]["pinned"] is True, "the pin write did not land"
        assert fx.lines_as(path) == _lines("form_failed_save_rollback", "next_write")


# --------------------------------------------------------------------------- #
# LLR-5918.4 / .5 — stage names from the form
# --------------------------------------------------------------------------- #
async def test_tc_7139_a_surrogate_stage_name_from_the_form(tmp_path, frozen):
    """TC-7139/2 (LLR-5918.4, R-E3-B9-7): QA renamed `QA\\ud800` in the form (a lone
    surrogate): exactly `writer.ascii_only.stage_name_surrogate.line` — one ASCII line, one
    line under `str.splitlines`, the name read back.
    NC `ensure_ascii=False`: `UnicodeEncodeError`, the write's records lost: RED."""
    _seam()
    case = fx.ex("writer", "ascii_only", "stage_name_surrogate")
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _form(pilot, ACME, _rename(2, "QA\ud800"))
    got = fx.hist_lines(path)
    assert got == [case["line"]], got
    assert fx.hist_bytes(path).isascii() is case["ascii"]
    assert len(got[0].splitlines()) == case["splitlines"]
    assert (json.loads(got[0])["to"] == "QA\ud800") is case["reads_back_equal"]


async def test_tc_7140_markup_kept_controls_removed(tmp_path, frozen):
    """TC-7140/1 (LLR-5918.5): QA renamed `writer.stage_name_markup_controls.typed` in the
    form: the stored name `stored_name` and exactly the line `line` — markup kept as typed,
    BEL dropped, U+2028 a space.
    NC escape the markup (`\\[bold]`): RED."""
    _seam()
    case = fx.ex("writer", "stage_name_markup_controls")
    typed = case["typed"].encode("ascii").decode("unicode_escape")
    path = _main(tmp_path)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _form(pilot, ACME, _rename(2, typed))
        qa = next(s for s in app.board.project_by_id(ACME).stages if s["id"] == "s-qa")
        assert qa["name"] == case["stored_name"], qa
    assert fx.hist_lines(path) == [case["line"]]


# --------------------------------------------------------------------------- #
# HLR-5921 / LLR-5921.3 — the flow view, its legend and the added list
# --------------------------------------------------------------------------- #
def _board_text(app) -> str:
    from rich.text import Text
    w = app.query_one("#board")
    rendered = w.render()
    if not isinstance(rendered, Text):
        content = getattr(w, "content", None)
        rendered = content if isinstance(content, Text) else Text(str(rendered))
    return rendered.plain


async def _readers_over(tmp_path, name: str, lines: list[str], monkeypatch) -> dict:
    """An app over the fixture board whose history holds `lines`: the painted flow view
    (`7`), the flow legend rows the help (`?`) draws, the added list's rows (`N`) and the
    legacy view of the file. API pagos holds no `created`, so its added moment is its birth
    line, read through the legacy view (the added list's source `h`)."""
    from taskboard import history, views

    def no_created(projects, tasks):
        next(t for t in tasks if t.id == "t-api").created = None

    path = _build(Path(tmp_path) / name / "board.json", no_created)
    fx.hist_path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    seen: list = []
    real = views.legend_entries

    def legend(mode, *a, **k):
        out = real(mode, *a, **k)
        if mode == "flow":
            seen.append(list(out))
        return out

    monkeypatch.setattr(views, "legend_entries", legend)
    out: dict = {"read": history.read(path)}
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await fx.press(pilot, "7")
        assert app.view_mode == "flow", app.view_mode
        out["flow"] = _board_text(app)
        out["flow68"] = views.render_flow(app.board, False, None, today=fx.TODAY,
                                          width=68).plain.splitlines()
        await fx.press(pilot, "question_mark")
        assert seen, "the help drew no flow legend"
        out["legend"] = seen[-1]
        await fx.press(pilot, "escape")
        await fx.press(pilot, "N")
        assert type(app.screen).__name__ == "AddedList", type(app.screen).__name__
        out["added"] = [(r.task.id, r.source, r.at) for r in app.screen.rows]
    monkeypatch.setattr(views, "legend_entries", real)
    return out


def _mixed() -> list[str]:
    return fx.ex("reader_mixed", "lines")


def _legacy_only() -> list[str]:
    return [x for x in _mixed() if not x.startswith(KIND_PREFIX)]


async def test_tc_7154_the_flow_view_unchanged(tmp_path, frozen, monkeypatch):
    """TC-7154/1 (LLR-5921.3; base-visible): the flow view (`7`) painted over
    `reader_mixed.lines` equals its paint over the same file without the kind lines
    (`existing_readers.flow_identical`), and its first rows at 68 columns are
    `existing_readers.flow_legacy_text`.
    NC the shipped reader: it returns the kind lines as phase moves and the view changes
    (`existing_readers.flow_shipped_reader_on_mixed_differs`): RED on base."""
    assert len(_legacy_only()) == fx.ex("existing_readers", "legacy_only_lines")
    mixed = await _readers_over(tmp_path, "mixed", _mixed(), monkeypatch)
    legacy = await _readers_over(tmp_path, "legacy", _legacy_only(), monkeypatch)
    want = list(fx.ex("existing_readers", "flow_legacy_text"))
    # re-baselined (B9-1 / LLR-6013.1, batch 2026-12-21-batch-01 inc10B): FLOW cycle times
    # now count integer working days on the board's calendar (`13wd` instead of `17d` for
    # the 2026-11-30 -> 2026-12-17 Backlog stay on the default calendar), exact 68-cell width.
    want = [ln.replace("  17d", " 13wd") if ln.startswith("  Backlog") else ln for ln in want]
    assert legacy["flow68"][:len(want)] == want
    assert (mixed["flow"] == legacy["flow"]) is fx.ex("existing_readers", "flow_identical")
    assert mixed["flow68"][:len(want)] == want


async def test_tc_7154_the_flow_legend_unchanged(tmp_path, frozen, monkeypatch):
    """TC-7154/2 (LLR-5921.3): the flow legend rows the help (`?`) draws over
    `reader_mixed.lines` equal those over the file without its kind lines."""
    _seam()
    mixed = await _readers_over(tmp_path, "mixed", _mixed(), monkeypatch)
    legacy = await _readers_over(tmp_path, "legacy", _legacy_only(), monkeypatch)
    assert mixed["legend"] == legacy["legend"] and mixed["legend"], mixed["legend"]


async def test_tc_7154_the_added_list_unchanged(tmp_path, frozen, monkeypatch):
    """TC-7154/3 (LLR-5921.3): the added list's rows (`N`) over `reader_mixed.lines` equal
    those over the file without its kind lines (task, source, moment)."""
    _seam()
    mixed = await _readers_over(tmp_path, "mixed", _mixed(), monkeypatch)
    legacy = await _readers_over(tmp_path, "legacy", _legacy_only(), monkeypatch)
    assert ("t-api", "h") in [(r[0], r[1]) for r in legacy["added"]], legacy["added"]
    assert mixed["added"] == legacy["added"], mixed["added"]


async def test_at_5921_the_flow_view_and_the_added_list_see_todays_records(tmp_path, frozen,
                                                                            monkeypatch):
    """AT-5921 (HLR-5921): over `reader_mixed.lines` the legacy view returns exactly
    `reader_mixed.legacy` (records, skipped), and the flow view, its legend and the added list
    draw as over the file without the kind lines."""
    _seam()
    mixed = await _readers_over(tmp_path, "mixed", _mixed(), monkeypatch)
    legacy = await _readers_over(tmp_path, "legacy", _legacy_only(), monkeypatch)
    want = fx.ex("reader_mixed", "legacy")
    assert mixed["read"] == (want["records"], want["skipped"])
    for key in ("flow", "legend", "added"):
        assert mixed[key] == legacy[key], key


# --------------------------------------------------------------------------- #
# LLR-5925.4 — the flow view reads the history once per paint
# --------------------------------------------------------------------------- #
async def _flow_paint(pilot) -> None:
    """One paint of the flow view and its legend: `7`, then `?` (the help's flow legend)."""
    await fx.press(pilot, "7")
    assert pilot.app.view_mode == "flow", pilot.app.view_mode
    await fx.press(pilot, "question_mark")
    await fx.press(pilot, "escape")


async def test_tc_7168_one_open_per_flow_paint(tmp_path, frozen, io_spy):
    """TC-7168/1 (LLR-5925.4; base-visible): one paint of the flow view and its legend opens
    the history `existing_readers.opens_per_paint.first_paint` time(s).
    NC no reuse: the shipped paint opens it `shipped_reads_per_paint` times: RED on base."""
    want = fx.ex("existing_readers", "opens_per_paint")
    path = _main(tmp_path)
    fx.hist_path(path).write_text("\n".join(_mixed()) + "\n", encoding="utf-8")
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        io_spy.watch(fx.hist_path(path))
        io_spy.reset()
        await _flow_paint(pilot)
        opens = io_spy.opens(fx.hist_path(path))
    assert opens == want["first_paint"], (opens, want)


async def test_tc_7168_an_unchanged_file_is_not_opened_again(tmp_path, frozen, io_spy):
    """TC-7168/2 (LLR-5925.4): a repaint of the flow view and its legend over the unchanged
    file opens it `existing_readers.opens_per_paint.unchanged_repaint` times, and draws the
    same view."""
    _seam("MEMO")
    want = fx.ex("existing_readers", "opens_per_paint")
    path = _main(tmp_path)
    fx.hist_path(path).write_text("\n".join(_mixed()) + "\n", encoding="utf-8")
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        io_spy.watch(fx.hist_path(path))
        await _flow_paint(pilot)
        first = _board_text(app)
        io_spy.reset()
        await _flow_paint(pilot)
        opens = io_spy.opens(fx.hist_path(path))
        assert _board_text(app) == first
    assert opens == want["unchanged_repaint"], (opens, want)


# --------------------------------------------------------------------------- #
# HLR-5923 — the failure notice
# --------------------------------------------------------------------------- #
def _said(seen, since: int = 0) -> list[tuple]:
    """The `Transition log` notices since `since`, each a plain warning."""
    out = fx.log_notices(seen, since)
    for n in out:
        assert (n[1], n[2], n[3]) == (TITLE, "warning", False), n
    return out


async def test_tc_7159_at_a3_one_notice(tmp_path, frozen, notices):
    """TC-7159/1 (LLR-5923.1; AT-A3 kept): `]` with a directory at the history path: the move
    and the board write stand, one `Transition log` notice whose text is
    `history.LAST_FAILURE`.
    NC the shipped `HISTORY_ERROR` as the text after a later success: RED."""
    h = fx.hist()
    _seam("LAST_FAILURE")
    path = _main(tmp_path)
    fx.hist_path(path).mkdir()
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        since = len(notices)
        await _select(pilot, "t-api")
        await fx.press(pilot, "right_square_bracket")
        assert app.board.task_by_id("t-api").phase == "Done"
        said = _said(notices, since)
    assert next(t for t in _stored(path)["tasks"] if t["id"] == "t-api")["phase"] == "Done"
    assert len(said) == 1, said
    assert said[0][0] == h.LAST_FAILURE


async def test_tc_7159_the_project_forms_failure_is_said(tmp_path, frozen, notices):
    """TC-7159/2 (LLR-5923.1): `P` → `e`, a stage renamed, with a directory at the history
    path: one `Transition log` notice at the form's repaint, its text `LAST_FAILURE`.
    NC the shipped seats (after `]` and the editor only): no notice: RED."""
    h = fx.hist()
    _seam("LAST_FAILURE")
    path = _main(tmp_path)
    fx.hist_path(path).mkdir()
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        since = len(notices)
        await _form(pilot, ACME, _rename(1, "Desarrollo web"))
        said = _said(notices, since)
    stored = next(p for p in _stored(path)["projects"] if p["id"] == ACME)
    assert stored["stages"][1]["name"] == "Desarrollo web", "the board write did not land"
    assert len(said) == 1, said
    assert said[0][0] == h.LAST_FAILURE


async def test_tc_7159_ten_refusals_at_the_cap_one_notice(tmp_path, frozen, notices):
    """TC-7159/3 (LLR-5923.1, R-E1-B9-4): the log full at 32 MiB; `b` eleven times (a refusal
    and ten more): `notice.eleven_refusals_one_session.notices` notice, its text
    `notice.eleven_refusals_one_session.text` (`constants.full_message`); every board write
    lands; the history keeps its size.
    NC the refusal not counted: no notice: RED."""
    _seam("LAST_FAILURE")
    want = fx.ex("notice", "eleven_refusals_one_session")
    path = _main(tmp_path)
    hp = _full_log(path)
    try:
        app = fx.make_app(path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await fx.boot(pilot)
            since = len(notices)
            await _select(pilot, "t-api")
            for _ in range(11):
                await fx.press(pilot, "b")
            said = _said(notices, since)
            blocked = app.board.task_by_id("t-api").blocked
        assert next(t for t in _stored(path)["tasks"]
                    if t["id"] == "t-api")["blocked"] is blocked is True
        assert hp.stat().st_size == fx.C["cap_bytes"]
        assert len(said) == want["notices"], said
        assert said[0][0] == FULL
    finally:
        hp.unlink(missing_ok=True)


async def test_tc_7159_a_failure_then_a_success_is_still_said(tmp_path, frozen, notices):
    """TC-7159/4 (LLR-5923.1, R-E3-B9-8): board A's history is a directory; a write on A
    (fails), then a write on board B (succeeds, so `HISTORY_ERROR` reads
    `notice.failure_then_success.error_after_b`), then one repaint:
    `notice.failure_then_success.notices` notice, naming A.
    NC the shipped `HISTORY_ERROR` as the text: `nc_shipped_gate_notices` notices: RED."""
    h = fx.hist()
    _seam("LAST_FAILURE")
    want = fx.ex("notice", "failure_then_success")
    path = _build(Path(tmp_path) / "board-a" / "board.json")
    fx.hist_path(path).mkdir()
    board_b = fx.load_fixture(tmp_path, "board-b")
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        since = len(notices)
        app.board.task_by_id("t-api").blocked = True        # a write on A: the append fails
        app.board.save()
        board_b.task_by_id("t-api").blocked = True          # a write on B: it succeeds
        board_b.save()
        assert fx.hist_lines(board_b.path), "board B's write logged nothing"
        assert h.HISTORY_ERROR == want["error_after_b"]
        app.refresh_view()                                  # the one repaint
        await fx.settle(pilot)
        said = _said(notices, since)
    assert len(said) == want["notices"], said
    text = said[0][0]
    assert text == h.LAST_FAILURE
    assert ("board-a" in text.replace("\\", "/")) is want["names_board_a"], text
    if os.name != "nt":            # the type was measured on Linux; Windows says PermissionError
        assert text.split(":")[0] == want["text_type"], text


async def test_tc_7159_a_new_launch_says_the_stop_again(tmp_path, frozen, notices):
    """TC-7159/5 (LLR-5923.1): «once» is once per app session: the log full, a first app's
    refusal says it once; a new launch (a second app, the log still stopped) says it again at
    its first refusal: `notice.next_session.notices` notice, text `notice.next_session.text`."""
    _seam("LAST_FAILURE")
    want = fx.ex("notice", "next_session")
    path = _main(tmp_path)
    hp = _full_log(path)
    try:
        app = fx.make_app(path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await fx.boot(pilot)
            since = len(notices)
            await _select(pilot, "t-api")
            await fx.press(pilot, "b")
            await fx.press(pilot, "b")
            first = _said(notices, since)
        assert len(first) == 1, first
        app2 = fx.make_app(path)
        async with app2.run_test(size=SIZE, notifications=True) as pilot:
            await fx.boot(pilot)
            since = len(notices)
            await _select(pilot, "t-api")
            await fx.press(pilot, "b")
            said = _said(notices, since)
        assert len(said) == want["notices"], said
        assert said[0][0] == FULL
    finally:
        hp.unlink(missing_ok=True)


def _two_board_registry(tmp_path) -> tuple:
    """Two fixture boards, A (open) and B, under one registry."""
    from taskboard.boards import Registry
    root = Path(tmp_path) / "boards"
    a = _build(root / "a" / "board.json")
    b = _build(root / "b" / "board.json")
    reg = root / "boards.json"
    reg.write_text(json.dumps({"version": 1, "last": "a", "boards": [
        {"id": key, "name": name, "color": "sky", "path": str(p),
         "last_opened": "2026-12-17T09:00", "archived": False}
        for key, name, p in (("a", "Board A", a), ("b", "Board B", b))]}), encoding="utf-8")
    return a, b, Registry.load(reg, a)


async def test_tc_7160_a_failure_before_the_app_is_never_said(tmp_path, frozen, notices):
    """TC-7160/1 (LLR-5923.2): a failure noted (`history.note_failure`: both texts set, the
    count raised) before the app is built, then a repaint and a board switch (`B`, the other
    board, `enter`): `notice.before_the_app.notices` `Transition log` notices.
    NC gate on the text alone: the stale text shows at the first repaint and after the
    switch: RED."""
    from taskboard.app import TaskboardApp
    note_failure = _seam("note_failure")
    want = fx.ex("notice", "before_the_app")
    a, b, registry = _two_board_registry(tmp_path)
    note_failure("OSError: before the app started")
    app = TaskboardApp(board_path=str(a), registry=registry, team_sync_interval=1e9)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        app.refresh_view()
        await fx.settle(pilot)
        await fx.press(pilot, "B")
        home = app.screen
        assert type(home).__name__ == "BoardsHome", type(home).__name__
        target = [e.id for e in home.entries].index("b")
        while home.cursor != target:
            await fx.press(pilot, "right" if home.cursor < target else "left")
        await fx.press(pilot, "enter")
        assert app.board.path.resolve() == b.resolve(), app.board.path
        app.refresh_view()
        await fx.settle(pilot)
    assert len(fx.log_notices(notices)) == want["notices"], fx.log_notices(notices)


async def test_at_5923_the_failure_is_said_once(tmp_path, frozen, notices):
    """AT-5923 (HLR-5923): the log full at its cap; three board writes (`b` × 3) each land
    while their records are refused; the owner is told once, `constants.full_message`, a
    plain warning titled `constants.notice_title`; the history keeps its size."""
    _seam("LAST_FAILURE")
    path = _main(tmp_path)
    hp = _full_log(path)
    try:
        app = fx.make_app(path)
        async with app.run_test(size=SIZE, notifications=True) as pilot:
            await fx.boot(pilot)
            since = len(notices)
            await _select(pilot, "t-api")
            for _ in range(3):
                await fx.press(pilot, "b")
            said = _said(notices, since)
        assert next(t for t in _stored(path)["tasks"] if t["id"] == "t-api")["blocked"] is True
        assert hp.stat().st_size == fx.C["cap_bytes"]
        assert [n[0] for n in said] == [FULL]
    finally:
        hp.unlink(missing_ok=True)


# --------------------------------------------------------------------------- #
# HLR-5924 — nothing of the owner's text, no other file
# --------------------------------------------------------------------------- #
def _strings(value):
    """Every text of a decoded record, keys and nested values included."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def _found(lines: list[str]) -> list[str]:
    """The planted strings (`privacy.planted`) found in the decoded lines (R-E3-B9-7)."""
    planted = fx.ex("privacy", "planted")
    return sorted({s for s in planted for ln in lines for v in _strings(json.loads(ln))
                   if s in v})


def _files(root: Path) -> dict:
    return {str(p.relative_to(root)): (p.stat().st_size, p.stat().st_mtime_ns)
            for p in sorted(Path(root).rglob("*")) if p.is_file()}


def _people(folder: Path) -> None:
    """The people directory beside the board (an app with no registry reads it there), so the
    roadblock's `@ana +luis` resolve to people (owner and stakeholder)."""
    rows = [{"id": h, "name": h.capitalize(), "role": "", "note": ""}
            for h in ("maria", "ana", "luis")]
    (Path(folder) / "people.json").write_text(json.dumps({"version": 1, "people": rows}),
                                             encoding="utf-8")


async def _entry(pilot, selection, line: str) -> None:
    """`E` on `selection` (the stage gantt's selection seam), the line, `enter`."""
    app = pilot.app
    ef.select(app, stage_sel=selection)
    app.refresh_view()
    await fx.settle(pilot)
    await ef.open_entry(pilot)
    await ef.put_line(pilot, line)
    await fx.press(pilot, "enter")


async def _owner_session(pilot, path: Path) -> None:
    """The routes that carry the owner's text: a follow-up, a resolve and a `t:` entry on the
    roadblock and its stage, a roadblock with an owner and a stakeholder, the add strip, `]`,
    `b`, the project form and the Plan's keep."""
    app = pilot.app
    acme = app.board.project_by_id(ACME)
    before = len(acme.extra["entries"])
    await _entry(pilot, ("entry", ACME, "e-rb1"), "n: Escribí a soporte next mon")
    await _entry(pilot, ("entry", ACME, "e-rb1"), "r: Llegaron las credenciales")
    await _entry(pilot, ("stage", ACME, "s-dev"), "t: Configurar sandbox")
    await _entry(pilot, ("stage", ACME, "s-dev"), "b: Faltan textos legales @ana +luis next tue")
    assert len(app.board.project_by_id(ACME).extra["entries"]) == before + 4, \
        app.board.project_by_id(ACME).extra["entries"]
    await _select(pilot, "t-api")
    await fx.press(pilot, "a")
    strip = next(iter(ef.strips(app)))
    strip.query_one("#when-input").value = "Revisar contrato mon"
    await fx.settle(pilot, 2)
    await fx.press(pilot, "enter")
    assert any(t.title == "Revisar contrato" for t in app.board.tasks), "the add did not land"
    await _select(pilot, "t-api")
    await fx.press(pilot, "right_square_bracket")
    await fx.press(pilot, "b")
    await _form(pilot, ACME, _rename(1, "Desarrollo web"))
    await _keep(pilot)


async def test_tc_7162_no_planted_text_in_any_decoded_line(tmp_path, frozen):
    """TC-7162/1 (LLR-5924.2, R-E3-B9-7): after the routes that carry the owner's text (entries
    with text, an owner and a stakeholder, the add strip's title, a phase move, `b`, the form,
    the keep), every history line decoded (`json.loads`) and every text in it searched, keys and
    nested values included: the planted strings `privacy.planted` found are `privacy.found`.
    The search can fail: on `privacy.nc_entry_text.line` it finds `decoded_search_finds`.
    NC `entry_added` with `text`: RED."""
    _seam()
    nc = fx.ex("privacy", "nc_entry_text")
    assert _found([nc["line"]]) == nc["decoded_search_finds"]
    path = _main(tmp_path)
    _people(path.parent)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        await _owner_session(pilot, path)
    lines = fx.hist_lines(path)
    kinds = {json.loads(x).get("kind") for x in lines}
    assert {"entry_added", "blocked", "stage_changed", "stage_added"} <= kinds, kinds
    assert _found(lines) == fx.ex("privacy", "found"), _found(lines)


async def test_tc_7161_only_history_jsonl_and_board_files_written(tmp_path, frozen):
    """TC-7161/2 (LLR-5924.1): over the routes of the owner's session, the only files created
    or changed under `tmp_path` are the board file and `history.jsonl` beside it (no other log,
    no rotation, nothing elsewhere).
    NC rotate or keep a second log file: a new file appears: RED."""
    _seam()
    path = _main(tmp_path)
    _people(path.parent)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        before = _files(tmp_path)
        await _owner_session(pilot, path)
        after = _files(tmp_path)
    changed = {k for k in after if before.get(k) != after[k]} | (set(before) - set(after))
    root = Path(tmp_path)
    allowed = {str(path.relative_to(root)), str(fx.hist_path(path).relative_to(root))}
    assert str(fx.hist_path(path).relative_to(root)) in changed, "nothing was logged"
    assert changed <= allowed, sorted(changed - allowed)


async def test_at_5924_nothing_of_the_owners_text_in_the_log(tmp_path, frozen):
    """AT-5924 (HLR-5924): the owner's session — entries, the add strip, `]`, `b`, the form,
    the keep — leaves a log beside the board whose decoded lines hold none of
    `privacy.planted` (`privacy.found`), and no file but the board and `history.jsonl`
    changes."""
    _seam()
    path = _main(tmp_path)
    _people(path.parent)
    app = fx.make_app(path)
    async with app.run_test(size=SIZE, notifications=True) as pilot:
        await fx.boot(pilot)
        before = _files(tmp_path)
        await _owner_session(pilot, path)
        after = _files(tmp_path)
    lines = fx.hist_lines(path)
    assert lines and _found(lines) == fx.ex("privacy", "found"), _found(lines)
    root = Path(tmp_path)
    changed = {k for k in after if before.get(k) != after[k]} | (set(before) - set(after))
    assert changed <= {str(path.relative_to(root)), str(fx.hist_path(path).relative_to(root))}, \
        sorted(changed)
