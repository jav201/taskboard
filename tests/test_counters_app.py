"""The Setup keys and the four black-box acceptance tests for incC2
(batch 2026-12-11-batch-01 · US-5402): TC-5552..5555 and AT-5411..AT-5414,
driven through `TaskboardApp` with Textual's pilot over a board file in
`tmp_path`.

Every expected token is read from `incC2/examples/examples.json` — none is
retyped by hand and no position/width is hand-counted.  TODAY is frozen to the
requirements' Friday 2026-12-11 through the `models.date`/`views.date`/
`app.date` seam, exactly as `tests/test_setup_calendar.py` does.  The cursor is
placed by the app's own row classifier (`_calendar_row`, which names the
`counters` row) rather than a hand-counted index.

On the base tree the counters row exists but is inert (incC1, R-E1-33): `space`
and `↵` do nothing and the staged state has no `counters`, so TC-5552..5555 and
AT-5411 run RED there.  AT-5412 and AT-5413 run RED because the counters read
calendar days.  AT-5414 runs GREEN because calendar mode is today's default.
"""

from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task

TODAY = date(2026, 12, 11)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC2"
                  / "examples" / "examples.json")

_ABSENT = object()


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
    _freeze(monkeypatch, TODAY)


def _task(*, due=None, phase_changed=None, phase="Doing", milestone=False,
          tid="t", pid="P") -> Task:
    return Task(title=tid, project_id=pid, phase=phase, due_date=due,
                phase_changed=phase_changed, milestone=milestone, id=tid)


def _board(tmp_path, *, calendar=_ABSENT, tasks=()) -> Board:
    b = Board([Project(name="P", color="amber", id="P")], list(tasks),
              tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _render(app) -> str:
    return str(app.query_one("#board").render())


def _cal(app) -> dict:
    return (app._setup_state or {}).get("calendar") or {}


def _counters(app):
    """The staged counter unit, or None when this tree stages no counters."""
    return _cal(app).get("counters")


def _cursor(app, section: int, row: int) -> None:
    app._setup_state["cursor_section"] = section
    app._setup_state["cursor_row"] = row


def _counters_row(app) -> int:
    """The counters row index, read from the app's own row classifier (I-C1-4)."""
    for r in range(40):
        if app._calendar_row(r)[0] == "counters":
            return r
    raise AssertionError("the calendar section has no counters row")


async def _press(pilot, key: str) -> None:
    await pilot.press(key)
    await pilot.pause()


async def _open_setup(pilot) -> None:
    await pilot.press("0")
    await pilot.pause()


# =========================================================================== #
# 4.2 the Setup keys (HLR-5412, app behaviour)
# =========================================================================== #
async def test_TC_5552_space_cycles_the_counters_row(frozen, tmp_path):
    """LLR-5412.2 · TC-5552 — `space` on the counters row cycles the staged unit
    calendar → workdays → workdays_holidays → calendar.  RED on base: `space`
    there does nothing and no counters are staged."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, _counters_row(app))
        assert _counters(app) == "calendar"
        await _press(pilot, "space")
        assert _counters(app) == "workdays"
        await _press(pilot, "space")
        assert _counters(app) == "workdays_holidays"
        await _press(pilot, "space")
        assert _counters(app) == "calendar"


async def test_TC_5553_save_writes_the_counters_setting(frozen, tmp_path):
    """LLR-5412.3 · TC-5553 — `ctrl+s` writes `settings["calendar"]["counters"]`
    as the staged unit, the default `calendar` included.  RED on base: the save
    writes no `counters` key."""
    b = _board(tmp_path)
    app = _app(b)
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        for target in ("calendar", "workdays", "workdays_holidays"):
            await _open_setup(pilot)
            _cursor(app, 3, _counters_row(app))
            # a reopened Setup stages the SAVED unit (LLR-5412.1), so cycle from there
            for _ in range(3):
                if _counters(app) == target:
                    break
                await _press(pilot, "space")
            assert _counters(app) == target
            await _press(pilot, "ctrl+s")
            raw = json.loads(b.path.read_text(encoding="utf-8"))
            assert raw["settings"]["calendar"].get("counters") == target, target


async def test_TC_5554_esc_discards_the_counters_change(frozen, tmp_path):
    """LLR-5412.4 · TC-5554 — `esc` after a counter change leaves the board file
    byte-identical.  RED on base: nothing is staged, so the staged counter is
    never `calendar`/`workdays`."""
    b = _board(tmp_path)
    before = b.path.read_bytes()
    app = _app(b)
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, _counters_row(app))
        assert _counters(app) == "calendar"
        await _press(pilot, "space")
        assert _counters(app) == "workdays"
        await _press(pilot, "escape")
        assert b.path.read_bytes() == before
        assert (app.board.settings.get("calendar") or {}).get("counters") is None


async def test_TC_5555_enter_on_the_counters_row_acts_as_space(frozen, tmp_path):
    """LLR-5412.5 · TC-5555 — `↵` on the counters row cycles the unit exactly as
    `space` does.  RED on base: `↵` there does nothing."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, _counters_row(app))
        assert _counters(app) == "calendar"
        await _press(pilot, "enter")
        assert _counters(app) == "workdays"
        await _press(pilot, "enter")
        assert _counters(app) == "workdays_holidays"
        await _press(pilot, "enter")
        assert _counters(app) == "calendar"


# =========================================================================== #
# the black-box acceptance tests (through keys)
# =========================================================================== #
async def test_AT_5411_the_setup_counters_row_cycles_and_saves(frozen, tmp_path):
    """AT-5411 (LLR-5412.1, .2, .3): `0`, `tab` to the calendar section, cursor
    to the counters row — `calendar days`; `space` cycles through the three
    labels; a further `space` to `working days (Mon–Fri)` and `ctrl+s` writes
    `"workdays"` and a due 2026-12-14 now reads `+1wd`.  RED on base: the row is
    inert."""
    ex = _examples()
    b = _board(tmp_path, tasks=[_task(due="2026-12-14", tid="d14")])
    app = _app(b)
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        for _ in range(3):
            await _press(pilot, "tab")
        assert app._setup_state["cursor_section"] == 3
        _cursor(app, 3, _counters_row(app))
        text = _render(app)
        assert "counters" in text and "calendar days" in text
        await _press(pilot, "space")
        assert "working days (Mon–Fri)" in _render(app)
        await _press(pilot, "space")
        assert "working days, holidays off" in _render(app)
        await _press(pilot, "space")
        assert "calendar days" in _render(app)
        await _press(pilot, "space")            # calendar -> workdays
        assert "working days (Mon–Fri)" in _render(app)
        await _press(pilot, "ctrl+s")
        await _press(pilot, "2")                # the agenda, after the save
        assert ex["due"]["2026-12-14"]["due_token"]["workdays"] in _render(app)
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    assert raw["settings"]["calendar"].get("counters") == "workdays"


async def test_AT_5412_workdays_changes_the_counts_on_screen(frozen, tmp_path):
    """AT-5412 (LLR-5413.2, .3, LLR-5414.1, .3): a `workdays` board with tasks
    due 12-12 (Saturday), 12-14 (Monday) and one stamped 12-04 — the agenda and
    kanban due tokens read `today` and `+1wd`, the card age `·5wd`.  RED on
    base: the tokens read calendar days."""
    ex = _examples()
    b = _board(tmp_path, calendar={"counters": "workdays"}, tasks=[
        _task(due="2026-12-12", tid="sat"),
        _task(due="2026-12-14", tid="mon"),
        _task(phase_changed="2026-12-04", tid="age"),
    ])
    app = _app(b)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        await _press(pilot, "2")                # the agenda
        text = _render(app)
        assert ex["due"]["2026-12-14"]["due_token"]["workdays"] in text
        assert ex["due"]["2026-12-12"]["due_token"]["workdays"] in text
        assert ex["due"]["2026-12-14"]["due_token"]["calendar"] not in text
        assert ex["due"]["2026-12-12"]["due_token"]["calendar"] not in text
        await _press(pilot, "4")                # the kanban
        text = _render(app)
        assert ex["age"]["2026-12-04"]["age_dot"]["workdays"] in text
        assert ex["age"]["2026-12-04"]["age_dot"]["calendar"] not in text


async def test_AT_5413_workdays_holidays_skips_holidays(frozen, tmp_path):
    """AT-5413 (LLR-5414.1, LLR-5415.2): a `workdays_holidays` board (MX and US
    on) with tasks due 12-25 and 2027-01-01 — the agenda due tokens read `+9wd`
    and `+13wd`.  RED on base: `+14d` and `+21d`."""
    ex = _examples()
    b = _board(tmp_path, calendar={"counters": "workdays_holidays"}, tasks=[
        _task(due="2026-12-25", tid="xmas"),
        _task(due="2027-01-01", tid="ny"),
    ])
    app = _app(b)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        await _press(pilot, "2")                # the agenda
        text = _render(app)
        assert ex["due"]["2026-12-25"]["due_token"]["workdays_holidays"] in text
        assert ex["due"]["2027-01-01"]["due_token"]["workdays_holidays"] in text


async def test_AT_5414_calendar_mode_is_byte_identical(frozen, tmp_path):
    """AT-5414 (LLR-5413.1, LLR-5414.4): a board with no counters setting (the
    default) — the agenda, kanban, focus and gantt counters read `+3d`, `+14d`,
    `·7d` and `▲7d`, and no `wd` token appears.  GREEN on base: calendar mode is
    today's default.  The committed golden frames stay byte-identical through
    `tests/test_band_shed.py` and `tests/test_perf_floor.py`."""
    ex = _examples()
    b = _board(tmp_path, tasks=[
        _task(due="2026-12-14", tid="d14"),
        _task(due="2026-12-25", tid="d25"),
        _task(due="2026-12-04", tid="d04", milestone=True),
        _task(phase_changed="2026-12-04", tid="age"),
    ])
    app = _app(b)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        await _press(pilot, "2")                # the agenda
        text = _render(app)
        assert ex["due"]["2026-12-14"]["due_token"]["calendar"] in text
        assert ex["due"]["2026-12-25"]["due_token"]["calendar"] in text
        assert "wd" not in text
        await _press(pilot, "4")                # the kanban
        text = _render(app)
        assert ex["age"]["2026-12-04"]["age_dot"]["calendar"] in text
        await _press(pilot, "3")                # the gantt (the late milestone chip)
        text = _render(app)
        assert ex["due"]["2026-12-04"]["late_chip"]["calendar"] in text
