"""incB4 — national holidays per board, through the app (batch 2026-12-10-batch-01 · US-5131 ·
HLR-5131..5135 · LLR-5135.1–.2 · AT-5131..5133).

The independent tester's app file: the notice and the stored setting (HLR-5135)
and the three black-box ATs, driven through `TaskboardApp` with Textual's
pilot. Every expected date is read from `incB4/examples/examples.json` — none
is retyped by hand. Today is frozen to the TODAY each threshold names (the same
`_Today` module-date seam the suite's other tests use), and boards live under
`tmp_path` only (the suite-wide `Path.home` seam in `conftest.py` plus these
tmp boards keep the operator's home and boards untouched).

On base the notice, the setting and the keys all exist but with incB3's values
(no holidays), so TC-5351, TC-5352 and AT-5131..5133 run RED here: the notice
has no countries, the stored setting is `{"weekend": [5, 6]}` only, `+` from
2027-01-29 lands on 2027-02-01, and the 2027-02-01 gantt column is unshaded.
"""

from __future__ import annotations

import importlib
import json
import sys
from datetime import date
from pathlib import Path

import pytest

from taskboard import views
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task
from taskboard.views import WEEKEND_BG

TODAY = date(2026, 12, 9)          # the requirements' fixed TODAY (Wednesday)
NOTICE_TEXT = "This board now counts working days (Mon–Fri, Mexico and United States holidays off)"
CALENDAR_SETTING = {"weekend": [5, 6], "countries": ["MX", "US"]}

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB4"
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
    def _set(today: date) -> None:
        _freeze(monkeypatch, today)
    _set(TODAY)
    return _set


@pytest.fixture
def holidays_absent(monkeypatch):
    """Force the `holidays` package missing (LLR-5133.9) and clear the holiday
    caches plus the unavailability flag around the test."""
    monkeypatch.setitem(sys.modules, "holidays", None)
    d_mod = importlib.import_module("taskboard.dates")
    m = importlib.import_module("taskboard.models")
    setattr(d_mod, "HOLIDAYS_UNAVAILABLE", None)
    d_mod.national_holidays.cache_clear()
    m._board_holidays.cache_clear()
    yield
    m._board_holidays.cache_clear()
    d_mod.national_holidays.cache_clear()
    setattr(d_mod, "HOLIDAYS_UNAVAILABLE", None)


def _task(pid: str, tid: str, *, start=None, due=None, deps=None,
          milestone: bool = False) -> Task:
    return Task(title=tid, project_id=pid, phase="Backlog", start_date=start,
                due_date=due, depends_on=list(deps or []),
                milestone=milestone, id=tid)


def _board(tmp_path, tasks, *, project_due=None, calendar=_ABSENT,
           name: str = "P") -> Board:
    """A board saved under tmp_path, marked so no migration/renumber save fires
    on open, with or without a `calendar` setting."""
    p = Project(name=name, color="amber", due_date=project_due, id=name)
    b = Board([p], tasks, tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


def _notice(app):
    return [n for n in app._notifications if str(n.message) == NOTICE_TEXT]


def _require_notice() -> None:
    """The notice behaviour exists on base (incB3); fail RED there, skip only if
    the seat is entirely absent."""
    if getattr(TaskboardApp, "_announce_working_days", None) is None:
        pytest.skip("the working-day notice is not on this tree")


async def _bump(pilot, app, tid: str, key: str, view: str = "4") -> None:
    await pilot.press(view)
    await pilot.pause()
    app.selected_task_id = tid
    app.refresh_view()
    await pilot.pause()
    await pilot.press(key)
    await pilot.pause()


# =========================================================================== #
# HLR-5135 — the notice and the stored setting name the default countries
# =========================================================================== #
async def test_TC_5351_the_notice_names_the_default_countries(frozen, tmp_path):
    """LLR-5135.1: opening a board whose settings hold no `calendar` shows ONE
    notice with the exact incB4 text, plain text, as information. RED on base:
    incB3's text names no countries."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2027-01-29")])
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        notices = _notice(app)
        assert len(notices) == 1, [str(n.message) for n in app._notifications]
        n = notices[0]
        assert str(n.title) == "Calendar"
        assert n.severity == "information"
        assert n.markup is False


async def test_TC_5352_the_setting_stores_the_countries(frozen, tmp_path):
    """LLR-5135.2: after open the `calendar` setting is in memory
    {"weekend": [5, 6], "countries": ["MX", "US"]} and the file is
    byte-identical; after one `+` the file holds it. RED on base: incB3 stores
    {"weekend": [5, 6]} only."""
    _require_notice()
    b = _board(tmp_path, [_task("P", "t", due="2027-01-29")])
    before = b.path.read_bytes()
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert app.board.settings["calendar"] == CALENDAR_SETTING
        assert b.path.read_bytes() == before, "open must not write the file"
        await _bump(pilot, app, "t", "+")
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    assert raw["settings"]["calendar"] == CALENDAR_SETTING


# =========================================================================== #
# the black-box acceptance tests (through keys)
# =========================================================================== #
async def test_AT_5131_the_default_board(frozen, tmp_path):
    """AT-5131 (HLR-5131, HLR-5135; LLR-5131.1/.2, LLR-5135.1/.2): a board with
    no calendar setting, TODAY 2027-01-27, a task due 2027-01-29 — the notice
    shows once, `+` moves the due to 2027-02-02, and the saved file holds the
    LLR-5135.2 setting."""
    _require_notice()
    frozen(date(2027, 1, 27))
    ex = _examples()
    b = _board(tmp_path, [_task("P", "t", due="2027-01-29")])
    before = b.path.read_bytes()
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        assert len(_notice(app)) == 1
        assert app.board.settings["calendar"] == CALENDAR_SETTING
        assert b.path.read_bytes() == before
        await _bump(pilot, app, "t", "+")
        assert app.board.task_by_id("t").due_date == ex["plus_over_mx_feb_1"]
    raw = json.loads(b.path.read_text(encoding="utf-8"))
    assert raw["settings"]["calendar"] == CALENDAR_SETTING


async def test_AT_5132_the_boards_choice(frozen, tmp_path):
    """AT-5132 (HLR-5132, HLR-5133; LLR-5132.2, LLR-5133.2/.4): countries
    ["MX", "US", "DE"] with a task due 2027-03-25 and TODAY 2027-03-22 — `+` ->
    2027-03-30; a hostile setting (countries "MX", add [5]) — `+` from
    2027-01-29 -> 2027-02-02 and no error."""
    ex = _examples()
    frozen(date(2027, 3, 22))
    b = _board(tmp_path, [_task("P", "t", due="2027-03-25")],
               calendar={"countries": ["MX", "US", "DE"]})
    app = _app(b)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app, "t", "+")
        assert app.board.task_by_id("t").due_date == ex["plus_over_easter_monday_with_de"]
    # the hostile arm: a non-list `countries` and a non-ISO `add` read leniently
    frozen(date(2027, 1, 27))
    b2 = _board(tmp_path / "h", [_task("P", "t", due="2027-01-29")],
                calendar={"countries": "MX", "add": [5]})
    app2 = _app(b2)
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await _bump(pilot, app2, "t", "+")
        assert app2.board.task_by_id("t").due_date == ex["plus_over_mx_feb_1"]


async def test_AT_5133_the_shading(frozen, tmp_path):
    """AT-5133 (HLR-5134, LLR-5134.1): key `3` (the gantt; the requirement
    writes `1`, the lanes view, which has no day cells) on a board with TODAY
    2027-01-27 at 196x62 — the 2027-02-01 column carries the weekend background
    and the 2027-02-02 column does not. RED on base: weekends only."""
    frozen(date(2027, 1, 27))
    ex = _examples()
    today = date(2027, 1, 27)
    feb_1 = date.fromisoformat(next(k for k in ex["is_holiday_default"]
                                    if k.endswith("02-01")))
    feb_2 = date.fromisoformat(ex["plus_over_mx_feb_1"])
    p = Project(name="P", color="amber", start_date="2027-01-25",
                due_date="2027-02-05", id="P")
    t = Task(title="t", project_id="P", phase="Doing", start_date="2027-01-27",
             due_date="2027-02-03", id="t")
    b = Board([p], [t], tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    b.save()
    app = _app(b)
    async with app.run_test(size=(196, 62)) as pilot:
        await pilot.pause()
        await pilot.press("3")
        await pilot.pause()
        content = app.query_one("#board").render()
        lines = content.plain.split("\n")
        starts = [0]
        for ln in lines:
            starts.append(starts[-1] + len(ln) + 1)
        label_w, _chip, field_w = views.gantt_columns(len(lines[0]))
        rgb = "rgb({},{},{})".format(*(int(WEEKEND_BG[i:i + 2], 16) for i in (1, 3, 5)))
        shaded = set()
        for s in content.spans:
            st = str(s.style).lower().replace(" ", "")
            if (rgb in st or WEEKEND_BG in st) and starts[2] <= s.start < starts[3]:
                shaded |= {x - starts[2] - label_w - 1 for x in range(s.start, s.end)}
        height = app.query_one("#viewport").size.height
        groups = views.gantt_plan(app.board, False, app.selected_task_id, today, height - 3)
        ax = views.gantt_axis(field_w, today, *views.gantt_window(groups, today))
        assert ax.k <= 1 and 0 <= ax.cell(feb_1) < ax.w and 0 <= ax.cell(feb_2) < ax.w
        assert ax.cell(feb_1) in shaded, (sorted(shaded), ax.cell(feb_1))
        assert ax.cell(feb_2) not in shaded


# =========================================================================== #
# HLR-5133 — the `holidays` package cannot be loaded (LLR-5133.9)
# =========================================================================== #
async def test_TC_5339_the_app_warns_once_when_holidays_are_missing(holidays_absent,
                                                                   frozen, tmp_path):
    """LLR-5133.9: with the `holidays` package forced missing, opening a default
    board shows exactly ONE plain-text warning — `Holidays are off: the holidays
    package could not be loaded` (title Calendar, severity warning) — and the
    gantt (key 3) still renders. RED on the current code: the first gantt render
    raises ImportError and no notice is shown."""
    b = _board(tmp_path, [_task("P", "t", due="2027-01-29")])
    app = _app(b)
    msg = "Holidays are off: the holidays package could not be loaded"
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        notices = [n for n in app._notifications if str(n.message) == msg]
        assert len(notices) == 1, [str(n.message) for n in app._notifications]
        n = notices[0]
        assert str(n.title) == "Calendar"
        assert n.severity == "warning"
        assert n.markup is False
        await pilot.press("3")
        await pilot.pause()
        assert app.query_one("#board").render().plain
        assert len([x for x in app._notifications if str(x.message) == msg]) == 1
