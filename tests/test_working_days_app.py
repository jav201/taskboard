"""incB3 — working days, through the app (batch 2026-12-10-batch-01 · US-5121 ·
HLR-5121..5126 · LLR-5121.1–5126.3 · AT-5121..5124).

The independent tester's app file: the `+`/`-` keys (HLR-5122), the move message
(HLR-5125), the one-time working-day notice (HLR-5126) and the four black-box
ATs, driven through `TaskboardApp` with Textual's pilot. Every expected date is
read from `incB3/examples/examples.json` — none is retyped by hand. The `date`
the app and models read is frozen to the requirements' fixed TODAY 2026-12-09
(the same `_Today` seam the suite's other tests use), and boards live under
`tmp_path` only (the suite-wide `Path.home` seam in `conftest.py` plus these tmp
boards keep the operator's home and boards untouched).

On base the KEY and CASCADE behaviour exists but moves one CALENDAR day, and the
gap says `d`, so TC-5261..5264, TC-5292..5293 and AT-5121..5122 run RED here;
the notice does not exist on base, so TC-5301..5303 and AT-5124 fail there too
(no notice is ever shown — the negative control).
"""
from __future__ import annotations

import importlib
import json
import re
from datetime import date
from pathlib import Path

import pytest

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task

import test_project_finish as tpf

TODAY = date(2026, 12, 9)          # the requirements' fixed TODAY (Wednesday)
NOTICE_TEXT = "This board now counts working days (Mon–Fri, Mexico and United States holidays off)"
CALENDAR_SETTING = {"weekend": [5, 6], "countries": ["MX", "US"]}

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB3"
                  / "examples" / "examples.json")


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


@pytest.fixture
def frozen(monkeypatch):
    def _set(today: date) -> None:
        _freeze(monkeypatch, today)
    _set(TODAY)
    return _set


def _task(pid: str, tid: str, *, start=None, due=None, deps=None,
          milestone: bool = False) -> Task:
    return Task(title=tid, project_id=pid, phase="Backlog", start_date=start,
                due_date=due, depends_on=list(deps or []),
                milestone=milestone, id=tid)


def _board(tmp_path, tasks, *, project_due=None, calendar=None,
           name: str = "P") -> Board:
    """A board saved under tmp_path, marked so no migration/renumber save fires
    on open, with or without a `calendar` setting."""
    p = Project(name=name, color="amber", due_date=project_due, id=name)
    b = Board([p], tasks, tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not None:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _move_text(app) -> str:
    """incS3: the Move outcome is the status line's plain text."""
    w = app.query_one("#statusline")
    r = w.render()
    return getattr(r, "plain", str(r))


def _notice(app):
    return [n for n in app._notifications if str(n.message) == NOTICE_TEXT]


def _require_notice() -> None:
    """The notice behaviour does not exist on the base tree: skip there (an
    absent seam proves nothing), fail on the working-day tree."""
    if getattr(TaskboardApp, "_announce_working_days", None) is None:
        pytest.skip("the working-day notice is not on this tree")


async def _bump(pilot, app, tid: str, key: str, view: str = "4") -> None:
    """Select a task on a view (the kanban by default; a milestone is never a kanban
    card, LLR-603.1, so its test selects it on the gantt, `3`) and press `+` or `-`."""
    await pilot.press(view)
    await pilot.pause()
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()
    await pilot.press(key)
    await pilot.pause()


# =========================================================================== #
# HLR-5122 — the keys (LLR-5122.1–.4)
# =========================================================================== #
async def test_TC_5261_plus_moves_to_the_first_working_day_after(frozen, tmp_path):
    """LLR-5122.1: `+` on a task with a readable due lands on the first working
    day after that due — examples.json `plus`. RED on base: one calendar day."""
    ex = _examples()
    due_iso = list(ex["plus"])
    b = _board(tmp_path, [_task("P", "t1", due=due_iso[0]),
                          _task("P", "t2", due=due_iso[1]),
                          _task("P", "t3", due=due_iso[2])])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        for tid, iso in zip(("t1", "t2", "t3"), due_iso):
            await _bump(pilot, app, tid, "+")
            assert app.board.task_by_id(tid).due_date == ex["plus"][iso], iso


async def test_TC_5262_minus_moves_to_the_last_working_day_before(frozen, tmp_path):
    """LLR-5122.2: `-` on a task with a readable due lands on the last working
    day before that due — examples.json `minus`. RED on base: one calendar day."""
    ex = _examples()
    due_iso = list(ex["minus"])
    b = _board(tmp_path, [_task("P", "t1", due=due_iso[0]),
                          _task("P", "t2", due=due_iso[1]),
                          _task("P", "t3", due=due_iso[2])])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        for tid, iso in zip(("t1", "t2", "t3"), due_iso):
            await _bump(pilot, app, tid, "-")
            assert app.board.task_by_id(tid).due_date == ex["minus"][iso], iso


async def test_TC_5263_an_undated_task_bumps_from_today(frozen, tmp_path):
    """LLR-5122.3: `+` on an undated task bases on today — 12-10 for TODAY
    2026-12-09, and 12-14 when TODAY is Saturday 12-12 (examples.json). RED on
    base: today + 1 calendar day gives 12-13 for the Saturday arm."""
    ex = _examples()
    b = _board(tmp_path, [_task("P", "t", due=None)])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "t", "+")
        assert app.board.task_by_id("t").due_date == ex["plus"]["2026-12-09"]
    # TODAY Saturday 12-12 -> + lands on Monday 12-14
    sat = date.fromisoformat(next(iso for iso, w in ex["is_workday"].items() if not w))
    frozen(sat)
    b2 = _board(tmp_path / "sat", [_task("P", "t", due=None)])
    app2 = _app(b2)
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app2, "t", "+")
        assert app2.board.task_by_id("t").due_date == ex["plus_undated_today_sat"]


async def test_TC_5264_a_milestone_moves_whole(frozen, tmp_path):
    """LLR-5122.4: `+` on a milestone moves its start and due together, to the
    first working day after — examples.json `plus`. RED on base: due only."""
    ex = _examples()
    b = _board(tmp_path, [_task("P", "ms", start="2026-12-11", due="2026-12-11",
                                milestone=True)])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "ms", "+", view="3")     # integration fix: on the gantt
        t = app.board.task_by_id("ms")
        assert t.start_date == t.due_date == ex["plus"]["2026-12-11"]


# =========================================================================== #
# HLR-5125 — the move message (LLR-5125.2, .3)
# =========================================================================== #
async def test_TC_5292_the_message_writes_N_wd_past_diamond(frozen, tmp_path):
    """LLR-5125.2: a task due 12-11 in a project due 12-11, `+` — the Move toast
    holds `+1 wd past ◆` (examples.json `past_due`). RED on base: `+3d past ◆`."""
    ex = _examples()
    b = _board(tmp_path, [_task("P", "task", due="2026-12-11")],
               project_due="2026-12-11")
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "task", "+")
        said = _move_text(app)
        assert f"+{ex['past_due']} wd past ◆" in said, said


async def test_TC_5293_the_shift_amounts_read_working_days(frozen, tmp_path):
    """LLR-5125.3: a task due 12-11 with one dependent pushed — the toast holds
    `(+1 wd)` and `+1 wd each`, never `(+3d)` (the base calendar lead)."""
    b = _board(tmp_path, [_task("P", "lead", due="2026-12-11"),
                          _task("P", "dep", start="2026-12-14", due="2026-12-16",
                                deps=["lead"])])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "lead", "+")
        said = _move_text(app)
        assert "(+1 wd)" in said, said
        assert "+1 wd each" in said, said
        assert "(+3d)" not in said, said


async def test_TC_5293_a_start_only_lead_reads_working_days(frozen, tmp_path):
    """LLR-5125.3 (E5-B3-1, MAJOR, fixed): when only the start moves, the lead's amount
    is the working-day move of the start — `(+1 wd)` for a start moved from Friday
    12-11 to Monday 12-14 — never the calendar delta `(+3d)`. The plan comes from
    `plan_move` under `flag` (the start-only path the `m` replay and a flagged
    conflict reach); the toast is the app's own `_cascade_toast`."""
    models = importlib.import_module("taskboard.models")
    b = _board(tmp_path, [_task("P", "s", start="2026-12-11", due="2026-12-18")])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        task = app.board.task_by_id("s")
        plan = models.plan_move(app.board, "s", 3, 0, "flag", date(2026, 12, 9))
        said = app._cascade_toast(task, plan, 3)
        assert "starts" in said and "(+1 wd)" in said, said
        assert "(+3d)" not in said, said


# =========================================================================== #
# HLR-5126 — the one-time notice (LLR-5126.1–.3)
# =========================================================================== #
async def test_TC_5301_a_board_without_calendar_shows_the_notice_once(frozen, tmp_path):
    """LLR-5126.1: opening a board whose settings hold no `calendar` shows ONE
    notice with the exact text, plain text, as information. RED on base: none.
    Re-baselined under HLR-5135 (incB4)."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2026-12-11")])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        notices = _notice(app)
        assert len(notices) == 1, [str(n.message) for n in app._notifications]
        n = notices[0]
        assert str(n.title) == "Calendar"
        assert n.severity == "information"
        assert n.markup is False


async def test_TC_5302_the_notice_sets_the_setting_in_memory_only(frozen, tmp_path):
    """LLR-5126.2: after open the `calendar` setting is in memory
    ({"weekend": [5, 6], "countries": ["MX", "US"]}) but the file is
    byte-identical; after one `+` the file holds the entry. RED on base: the
    file is unchanged but the setting is never set.
    Re-baselined under HLR-5135 (incB4)."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2026-12-11")])
    before = b.path.read_bytes()
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert app.board.settings["calendar"] == CALENDAR_SETTING
        assert b.path.read_bytes() == before, "open must not write the file"
        await _bump(pilot, app, "t", "+")
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    assert raw["settings"]["calendar"] == CALENDAR_SETTING


async def test_TC_5303_a_reopened_board_shows_no_notice(frozen, tmp_path):
    """LLR-5126.3: a board whose settings hold `calendar` shows no notice on
    open. RED on base: not applicable (base never notifies), asserted here so
    the GREEN never regresses to notify-every-open.
    Re-baselined under HLR-5135 (incB4)."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2026-12-11")],
               calendar=CALENDAR_SETTING)
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert _notice(app) == []


# =========================================================================== #
# the black-box acceptance tests (through keys)
# =========================================================================== #
async def test_AT_5121_the_keys_move_by_working_days(frozen, tmp_path):
    """AT-5121 (HLR-5122, LLR-5122.1–.3): a task due 12-11 and an undated task,
    TODAY 12-09 — `+` -> 12-14, `-` -> 12-11, undated `+` -> 12-10."""
    ex = _examples()
    b = _board(tmp_path, [_task("P", "t1", due="2026-12-11"),
                          _task("P", "t2", due=None)])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "t1", "+")
        assert app.board.task_by_id("t1").due_date == ex["plus"]["2026-12-11"]
        await _bump(pilot, app, "t1", "-")
        assert app.board.task_by_id("t1").due_date == ex["minus"]["2026-12-14"]
        await _bump(pilot, app, "t2", "+")
        assert app.board.task_by_id("t2").due_date == ex["plus"]["2026-12-09"]


async def test_AT_5122_the_cascade_moves_by_working_days(frozen, tmp_path):
    """AT-5122 (HLR-5123, HLR-5125, LLR-5123.1/.4, LLR-5125.1–.3): a project due
    12-11 with chain A (due 12-10) -> B (12-11..12-14) -> C (12-15..12-16);
    `+` on A -> A 12-11, B 12-14..12-15, C 12-16..12-17, every moved date a
    weekday, the message holds `(+1 wd)`, `+1 wd each` and `+4 wd past ◆`; one
    `u` restores all three (examples.json `at_5122_chain`)."""
    ex = _examples()
    chain = ex["at_5122_chain"]
    b = _board(tmp_path, [_task("P", "A", due="2026-12-10"),
                          _task("P", "B", start="2026-12-11", due="2026-12-14",
                                deps=["A"]),
                          _task("P", "C", start="2026-12-15", due="2026-12-16",
                                deps=["B"])],
               project_due="2026-12-11")
    due0 = {t.id: (t.start_date, t.due_date) for t in b.tasks}
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "A", "+")
        board = app.board
        assert board.task_by_id("A").due_date == chain["A"]
        assert (board.task_by_id("B").start_date,
                board.task_by_id("B").due_date) == tuple(chain["B"])
        assert (board.task_by_id("C").start_date,
                board.task_by_id("C").due_date) == tuple(chain["C"])
        for tid in ("B", "C"):
            t = board.task_by_id(tid)
            for x in (t.start_date, t.due_date):
                assert date.fromisoformat(x).weekday() < 5, (tid, x)
        said = _move_text(app)
        assert f"(+{chain['lead_wd']} wd)" in said, said
        assert f"+{chain['shift_B_wd']} wd each" in said, said
        assert f"+{chain['over_after']} wd past ◆" in said, said
        await pilot.press("u")
        await pilot.pause()
        assert {(t.id): (t.start_date, t.due_date) for t in board.tasks} == due0


async def test_AT_5123_the_gap_reads_working_days(frozen, tmp_path):
    """AT-5123 (HLR-5124, LLR-5124.1/.2): fixture F of incA2 at 196x62, keys 3, 4
    and 6 — every `ends` text carries `wd` and no `<N>d spare`/`<N>d over`;
    Portal reads `ends Jan 12 · 3 wd spare` (examples.json `fixture_F_portal`)."""
    ex = _examples()
    b = tpf.fixture_f(tmp_path / "f.json")
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    portal_finish = tpf._expected_finish(b, "Portal")
    signals_finish = tpf._expected_finish(b, "Signals")
    assert portal_finish is not None and signals_finish is not None
    # integration fix: the gantt axis follows today, so today is fixture F's own
    # (2026-01-08); the default TODAY (2026-12-09) would put F's dates off the window
    frozen(tpf.TODAY)
    portal_text = f"ends {tpf._md(portal_finish)} · {ex['fixture_F_portal']}"
    signals_text = f"ends {tpf._md(signals_finish)} · {ex['fixture_F_signals']}"
    app = _app(b)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        for key in ("3", "4", "6"):
            await pilot.press(key)
            await pilot.pause()
            text = "\n".join(str(app.query_one("#board").render()).split("\n"))
            assert portal_text in text, (key, text)
            assert signals_text in text, (key, text)
            assert not re.search(r"\dd (?:spare|over)", text), (key, text)


async def test_AT_5124_the_notice_shows_once_and_saves(frozen, tmp_path):
    """AT-5124 (HLR-5126, LLR-5126.1–.3): a board without `calendar` opened — the
    notice shows once, `+` saves the setting, and the reopened board shows no
    notice. Re-baselined under HLR-5135 (incB4)."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2026-12-11")])
    before = b.path.read_bytes()
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert len(_notice(app)) == 1
        assert app.board.settings["calendar"] == CALENDAR_SETTING
        assert b.path.read_bytes() == before
        await _bump(pilot, app, "t", "+")
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    assert raw["settings"]["calendar"] == CALENDAR_SETTING
    app2 = _app(b)
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert _notice(app2) == []
