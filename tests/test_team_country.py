"""incC3 — a country per step (batch 2026-12-11-batch-01 · US-5403 · HLR-5421..5426 ·
LLR-5421.1–5426.2 · TC-5601..5652).

The independent tester's TC file: the country reader and the resolution at layer 0 over
`taskboard.models`, the gantt slot/shading at layer 0 over `taskboard.views`, and the two
dialogs and the moves through `TaskboardApp` with Textual's pilot. Every expected date,
holiday truth and shading column is read from `incC3/examples/examples.json`; none is
retyped by hand. Today is frozen to the requirement's fixed Friday 2026-12-11 through the
`models.date` seam (the same `_Today` the suite's other tests use), and the gantt tests
freeze 2027-01-27 so the fitted daily window is the examples' 2027-01-18..01-29. Boards
live under `tmp_path` only (`tests/conftest.py` fakes `Path.home`), so the operator's home
and boards are never touched.

The seams are reached LAZILY inside each test body (`importlib.import_module` +
`getattr`), so this file collects on the base tree and each test fails RED on its own there:

- SKIP on base (the seat is absent): TC-5601..5604 (`country_code`) and TC-5613
  (`_country_calendar`).
- RED on base because the behaviour exists but differs: TC-5611, TC-5612, TC-5614
  (`task_calendar`/`project_calendar` return the board calendar), TC-5621..5627 and
  TC-5631..5635 (the dialogs have no `#f-team` — a `NoMatches`, never an import failure),
  TC-5641 and TC-5643 and TC-5645 (the gantt draws no slot and shades the board's set),
  TC-5651 and TC-5652 (the moves use the board calendar).
- GREEN on base (negative controls that guard the feature's edges): TC-5642 (no slot when
  no country anywhere) and TC-5644 (no other view shows the country).
"""

from __future__ import annotations

import importlib
import json
import re
from datetime import date
from pathlib import Path

import pytest
from textual.widgets import OptionList, Select

from taskboard import views
from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project, Task
from taskboard.views import WEEKEND_BG, gantt_columns

TODAY = date(2026, 12, 11)          # the requirements' fixed TODAY (Friday)
GANTT_TODAY = date(2027, 1, 27)     # the shading window's today (01-18..01-29 at k = 1)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES = json.loads((_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC3"
                        / "examples" / "examples.json").read_text(encoding="utf-8"))

# the project dialog's exact hint strings (R-E1-17, R-E1-28)
PROJECT_HINT = "(board: Mexico + United States)"
PROJECT_HINT_NONE = "(board: no national holidays)"

# R-E5-3: the task dialog carries NO hint label — the first option says what
# `Default` resolves to (`Default (India)` for a project with a country,
# `Default (board)` otherwise), then the five names in HOLIDAY_CODES order.
DEFAULT_BOARD = "Default (board)"
DEFAULT_INDIA = "Default (India)"
TASK_NAMES = ["Mexico", "United States", "Germany", "India", "Czech Republic"]
TASK_OPTIONS = [DEFAULT_BOARD] + TASK_NAMES
PROJECT_OPTIONS = ["Board", "Mexico", "United States", "Germany", "India", "Czech Republic"]

# TC-5642's base frame, recorded from tree `bb3a9e5` (before the country slot
# existed) with the same fixture, width 40, height 30 and frozen today
# 2027-01-27: the sha256 of the plain text, every style span and the line map
# (`{'A': 5, 'B': 4}`), as `_frame_digest` computes it.
BASE_FRAME_DIGEST = "0e81db8e78e7e4e09d6cb8bb9f86e739d9606c99854f4bba2e5d2c07d0333e6d"


def _fully_visible(screen, widget) -> bool:
    """The widget's whole region is on screen and unclipped (the compositor's
    own bookkeeping — no public API in textual 8.2.8, as `test_edit_window`
    says)."""
    vis = screen._compositor.visible_widgets
    if widget not in vis:
        return False
    region, clip = vis[widget]
    return region.area > 0 and region.intersection(clip) == region


def _first_option(sel: Select) -> str:
    """The first option's label, as the dialog composed it."""
    return str(sel._options[0][0])


def _default_value(sel: Select):
    """The value of the first option — the one `Default` saves."""
    return sel._options[0][1]


def _frame_digest(text, line_map: dict) -> str:
    """A digest of the whole frame: the plain text AND every style span AND the
    line map — what LLR-5425.2's threshold calls `the base rendering`."""
    import hashlib
    h = hashlib.sha256()
    h.update(text.plain.encode("utf-8"))
    for s in text.spans:
        h.update(f"|{s.start},{s.end},{s.style}".encode("utf-8"))
    for tid in sorted(line_map):
        h.update(f"|{tid}={line_map[tid]}".encode("utf-8"))
    return h.hexdigest()


def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


@pytest.fixture
def frozen(monkeypatch):
    def _set(today: date) -> None:
        _freeze(monkeypatch, today)
    _set(TODAY)
    return _set


def _models():
    return importlib.import_module("taskboard.models")


def _project(name: str, pid: str, *, extra: dict | None = None) -> Project:
    return Project(name=name, color="amber", id=pid, extra=dict(extra or {}))


def _task(title: str, pid: str | None, tid: str, *, due: str | None = None,
          start: str | None = None, deps: list[str] | None = None,
          extra: dict | None = None, milestone: bool = False) -> Task:
    return Task(title=title, project_id=pid, phase="Doing", start_date=start,
                due_date=due, depends_on=list(deps or []), milestone=milestone,
                extra=dict(extra or {}), id=tid)


def _board(projects, tasks, settings: dict | None = None) -> Board:
    b = Board(projects, tasks, Path("never.json"), settings=settings)
    return b


def _app(tmp_path, projects, tasks, *, calendar=None) -> TaskboardApp:
    b = Board(projects, tasks, tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not None:
        b.settings["calendar"] = calendar
    b.save()
    return TaskboardApp(board_path=str(b.path), team_sync_interval=1e9)


def _screen_text(screen) -> str:
    return "\n".join(w.render().plain for w in screen.query("Label"))


def _option_value(sel: Select, label: str):
    return next(v for (p, v) in sel._options if str(p) == label)


def _bg(text, row: int, x0: int, n: int) -> set[int]:
    """Field columns of `row` painted on the weekend background, kept within the first
    `n` cells (the examples' window width)."""
    plain = text.plain
    starts = [0]
    for ln in plain.split("\n"):
        starts.append(starts[-1] + len(ln) + 1)
    lo, hi = starts[row], starts[row + 1] - 1
    out = set()
    for s in text.spans:
        if WEEKEND_BG in str(s.style).lower() and lo <= s.start < hi:
            out |= {x - lo - x0 for x in range(s.start, s.end)}
    return {c for c in out if c < n}


# =========================================================================== #
# HLR-5421 — the country reader (LLR-5421.1–.4)
# =========================================================================== #
def test_TC_5601_the_reader_keeps_only_the_offered_codes(frozen):
    """LLR-5421.1: `country_code` keeps only the offered codes. SKIP on base
    (`country_code` does not exist)."""
    country_code = getattr(_models(), "country_code", None)
    if country_code is None:
        pytest.skip("country_code is not on this tree")
    assert country_code("IN") == "IN"
    assert country_code("DE") == "DE"
    assert country_code("JP") is None


def test_TC_5602_a_non_string_country_reads_none(frozen):
    """LLR-5421.2: a non-string value reads none, never raises. SKIP on base."""
    country_code = getattr(_models(), "country_code", None)
    if country_code is None:
        pytest.skip("country_code is not on this tree")
    for raw in (7, ["IN"], {"k": 1}, True, None):
        assert country_code(raw) is None


def test_TC_5603_a_non_code_string_country_reads_none(frozen):
    """LLR-5421.3: a string that is not exactly an offered code reads none, never
    raises. SKIP on base."""
    country_code = getattr(_models(), "country_code", None)
    if country_code is None:
        pytest.skip("country_code is not on this tree")
    for raw in ("in", "IN\x00", "", "I" * 1_000_000):
        assert country_code(raw) is None


def test_TC_5604_the_country_round_trips_through_extra(frozen):
    """LLR-5421.4: the code lives in `extra` only — a JSON dict that carries `country`
    loads into `extra["country"]`, the reader returns the code, and the serialized form
    carries it flat. SKIP on base (`country_code` absent)."""
    models = _models()
    country_code = getattr(models, "country_code", None)
    if country_code is None:
        pytest.skip("country_code is not on this tree")
    t = models.Task.from_dict({"id": "t", "title": "x", "country": "IN"})
    assert t.extra["country"] == "IN"
    assert country_code(t.extra["country"]) == "IN"
    assert models.Board._to_dict(t)["country"] == "IN"


# =========================================================================== #
# HLR-5422 — the resolution (LLR-5422.1–.4)
# =========================================================================== #
def test_TC_5611_task_calendar_resolves_own_then_project_then_board(frozen):
    """LLR-5422.1: a task's own country, else its project's, else the board's. RED on
    base: `task_calendar` returns the board calendar, so the IN task treats 01-26 as
    working."""
    models = _models()
    task_calendar = getattr(models, "task_calendar", None)
    if task_calendar is None:
        pytest.skip("task_calendar is not on this tree")
    ex = _EXAMPLES
    rep = date(2027, 1, 26)
    # (a) a task IN in a project without a country -> Republic Day is a holiday
    b1 = _board([_project("P1", "P1")], [_task("t1", "P1", "t1", extra={"country": "IN"})])
    assert (rep in task_calendar(b1, b1.task_by_id("t1")).holidays) \
        == ex["is_holiday"]["2027-01-26_IN"]
    # (b) a task without a country in a project DE -> 01-26 is not a holiday
    b2 = _board([_project("P2", "P2", extra={"country": "DE"})],
                [_task("t2", "P2", "t2")])
    assert (rep in task_calendar(b2, b2.task_by_id("t2")).holidays) \
        == ex["is_holiday"]["2027-01-26_board"]
    # (c) a task without a country and without a project on an MX+US board -> working
    b3 = _board([], [_task("t3", None, "t3")])
    assert (rep in task_calendar(b3, b3.task_by_id("t3")).holidays) \
        == ex["is_holiday"]["2027-01-26_board"]


def test_TC_5612_project_calendar_resolves_project_then_board(frozen):
    """LLR-5422.2: a project's country, else the board's. RED on base:
    `project_calendar` returns the board calendar, so the DE project's 12-26 reads
    working."""
    models = _models()
    project_calendar = getattr(models, "project_calendar", None)
    if project_calendar is None:
        pytest.skip("project_calendar is not on this tree")
    ex = _EXAMPLES
    d = date(2026, 12, 26)
    b1 = _board([_project("P1", "P1", extra={"country": "DE"})], [])
    assert (d in project_calendar(b1, "P1").holidays) == ex["is_holiday"]["2026-12-26_DE"]
    b2 = _board([_project("P2", "P2")], [])
    assert (d in project_calendar(b2, "P2").holidays) == ex["is_holiday"]["2026-12-26_board"]


def test_TC_5613_a_country_calendar_is_weekend_plus_that_country_only(frozen):
    """LLR-5422.3: a country calendar is the weekend plus that one country's national
    holidays. SKIP on base (`_country_calendar` does not exist)."""
    models = _models()
    _country_calendar = getattr(models, "_country_calendar", None)
    if _country_calendar is None:
        pytest.skip("_country_calendar is not on this tree")
    ex = _EXAMPLES
    cal = _country_calendar("IN", 2026)
    for entry in ex["in_dec_feb"]:          # Republic Day and Christmas, both IN holidays
        assert date.fromisoformat(entry["date"]) in cal.holidays, entry
    # US MLK Day is not an IN holiday: a Monday, so working
    assert cal.is_workday(date(2027, 1, 18)) == (not ex["is_holiday"]["2027-01-18_IN"])


def test_TC_5614_the_boards_own_dates_stay_board_only(frozen):
    """LLR-5422.4: the board's own `add` applies to the board's calendar only. RED on
    base: `task_calendar` returns the board calendar, so the IN task treats 01-28 as
    off."""
    models = _models()
    task_calendar = getattr(models, "task_calendar", None)
    board_calendar = getattr(models, "board_calendar", None)
    if task_calendar is None or board_calendar is None:
        pytest.skip("the calendar seats are not on this tree")
    ex = _EXAMPLES
    add_day = date(2027, 1, 28)
    b = _board([_project("P", "P")], [_task("t", "P", "t", extra={"country": "IN"})],
               settings={"calendar": {"countries": ["MX", "US"], "add": ["2027-01-28"]}})
    assert board_calendar(b).is_workday(add_day) == (not ex["own_add"]["board_off_2027_01_28"])
    assert task_calendar(b, b.task_by_id("t")).is_workday(add_day) \
        == ex["own_add"]["india_work_2027_01_28"]


def test_TC_5615_a_project_country_holiday_tells_the_project_from_the_board(frozen):
    """E5-C3-4 (LLR-5422.1's second alternative, I-C3-1): a task with NO own
    country inside a project that HAS one. The date is a project-country holiday
    that is neither a weekend nor a board (MX + US) holiday — computed by
    `examples/compute_examples.py`, never typed — so the project fallback and
    the board fallback read it differently: off in `task_calendar`, a working
    day in `board_calendar`, and `effective_country` is the project's code."""
    models = _models()
    task_calendar = getattr(models, "task_calendar", None)
    board_calendar = getattr(models, "board_calendar", None)
    effective_country = getattr(models, "effective_country", None)
    if task_calendar is None or board_calendar is None or effective_country is None:
        pytest.skip("the calendar seats are not on this tree")
    seen = 0
    for code, entry in _EXAMPLES["project_only_holiday"].items():
        d = date.fromisoformat(entry["date"])
        b = _board([_project("P", "P", extra={"country": code})], [_task("t", "P", "t")])
        t = b.task_by_id("t")
        # the examples' own reading of the date: a country holiday the board works
        assert entry["country_off"] and entry["board_workday"], entry
        assert board_calendar(b).is_workday(d) is True, f"{code} {d}: the board works it"
        assert task_calendar(b, t).is_workday(d) is False, \
            f"{code} {d}: the project's branch was not read"
        assert effective_country(b, t) == code, \
            f"{code}: the effective country is not the project's"
        seen += 1
    assert seen >= 1, "no project-only holiday was computed"


# =========================================================================== #
# HLR-5423 — the task dialog (LLR-5423.1–.7)
# =========================================================================== #
async def test_TC_5621_the_task_team_select_lists_default_then_the_five_names(frozen,
                                                                             tmp_path):
    """LLR-5423.1 (R-E5-3): what `Default` resolves to first, then the five
    names, exactly, in order. RED on base: no `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1")], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert [str(p) for p, _ in sel._options] == TASK_OPTIONS


async def test_TC_5622_the_task_option_names_the_projects_country(frozen, tmp_path):
    """LLR-5423.2 (R-E5-3): a task in a project with `extra["country"] == "IN"`
    reads `Default (India)` in the first option — and the dialog carries no
    separate hint label. RED on base: no `#f-team`."""
    app = _app(tmp_path, [_project("P2", "P2", extra={"country": "IN"})],
               [_task("t", "P2", "t")])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        app.selected_task_id = "t"
        app.refresh_view()
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        assert _first_option(app.screen.query_one("#f-team", Select)) == DEFAULT_INDIA
        assert not app.screen.query("#team-hint")


async def test_TC_5623_the_task_option_names_the_board(frozen, tmp_path):
    """LLR-5423.3 (R-E5-3): no project country → the first option reads
    `Default (board)`, whatever the board's on countries, and no hint label is
    composed. RED on base: no `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1")], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        assert _first_option(app.screen.query_one("#f-team", Select)) == DEFAULT_BOARD
        assert not app.screen.query("#team-hint")
    app2 = _app(tmp_path / "b", [_project("P1", "P1")], [],
                calendar={"countries": []})
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        assert _first_option(app2.screen.query_one("#f-team", Select)) == DEFAULT_BOARD
        assert not app2.screen.query("#team-hint")


async def test_TC_5624_saving_a_country_stores_the_code(frozen, tmp_path):
    """LLR-5423.4: choose India, save -> `task.extra["country"] == "IN"`. RED on base:
    no `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1")], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        sel.value = _option_value(sel, "India")
        await pilot.press("alt+s")
        await pilot.pause()
        assert app.selected_task.extra.get("country") == "IN"


async def test_TC_5625_saving_default_removes_the_country(frozen, tmp_path):
    """LLR-5423.5: choose `Default`, save -> the key is absent. RED on base: no
    `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1")],
               [_task("t", "P1", "t", extra={"country": "IN"})])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        app.selected_task_id = "t"
        app.refresh_view()
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        sel.value = _default_value(sel)
        await pilot.press("alt+s")
        await pilot.pause()
        assert "country" not in app.board.task_by_id("t").extra


async def test_TC_5626_the_dialog_selects_the_stored_country_or_default(frozen, tmp_path):
    """LLR-5423.6: IN -> India selected; JP -> `Default` selected. RED on base: no
    `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1")],
               [_task("t1", "P1", "t1", extra={"country": "IN"}),
                _task("t2", "P1", "t2", extra={"country": "JP"})])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        app.selected_task_id = "t1"
        app.refresh_view()
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        assert app.screen.query_one("#f-team", Select).value == "IN"
        await pilot.press("escape")
        await pilot.pause()
        app.selected_task_id = "t2"
        app.refresh_view()
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert sel.value == _default_value(sel)


async def test_TC_5627_the_task_option_updates_when_the_project_changes(frozen, tmp_path):
    """LLR-5423.7 (R-E1-27, R-E5-3): changing `#f-project` rewrites the first
    option at once — before any save — and keeps the operator's own choice. RED
    on base: no `#f-team`."""
    app = _app(tmp_path,
               [_project("P1", "P1"), _project("P2", "P2", extra={"country": "IN"})], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert _first_option(sel) == DEFAULT_BOARD
        # the operator's own choice survives the rewrite
        sel.value = _option_value(sel, "Germany")
        app.screen.query_one("#f-project", Select).value = "P2"
        await pilot.pause()
        assert _first_option(sel) == DEFAULT_INDIA
        assert sel.value == "DE"
        app.screen.query_one("#f-project", Select).value = "P1"
        await pilot.pause()
        assert _first_option(sel) == DEFAULT_BOARD
        assert sel.value == "DE"


async def test_TC_5628_the_team_select_sits_in_the_title_row_with_no_hint_label(frozen,
                                                                               tmp_path):
    """R-E5-3 (E5-C3-1): the `Team` select sits in the TITLE ROW, right after
    `Show in presentation` — never in the chip row, which the ruling keeps as it
    was — is wholly on screen at 120x36 (R-E5-6: from 96 columns on), and the task
    dialog composes no `#team-hint` label."""
    app = _app(tmp_path, [_project("P1", "P1")], [])
    async with app.run_test(size=(120, 36), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("tab")
        for _ in range(3):
            await pilot.pause()
        scr = app.screen
        head = [w.id for w in scr.query_one("#task-head").children if w.id]
        assert head.index("f-team") == head.index("f-present") + 1, head
        assert not scr.query_one("#task-chips").query("#f-team")
        assert not scr.query("#team-hint")
        assert _fully_visible(scr, scr.query_one("#f-team")), \
            f"120x36: the Team select is clipped: {scr.query_one('#f-team').region}"



async def test_TC_5629_below_96_columns_the_team_select_hides_and_keeps_the_country(frozen,
                                                                                tmp_path):
    """LLR-5423.8 (R-E5-6): at 80x24 the title row has no room for `Team` without
    taking the title under its shipped 20 cells (TC-1605) — so the select is not
    displayed (and tab skips it), the title keeps its room, and saving the task
    keeps the country it had.  RED before R-E5-6: the select is displayed and the
    title is 13 cells wide."""
    from textual.widgets import Input
    t = _task("Alpha", "P1", "A", extra={"country": "IN"})
    app = _app(tmp_path, [_project("P1", "P1")], [t])
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await pilot.pause()
        app.selected_task_id = "A"
        app.refresh_view()
        await pilot.pause()
        await pilot.press("e")
        for _ in range(4):
            await pilot.pause()
        scr = app.screen
        assert scr.query_one("#f-team").display is False
        assert scr.query_one("#f-title", Input).region.width >= 20
        await pilot.press("alt+s")
        for _ in range(3):
            await pilot.pause()
        assert app.board.task_by_id("A").extra.get("country") == "IN"


# =========================================================================== #
# HLR-5424 — the project dialog (LLR-5424.1–.5)
# =========================================================================== #
async def test_TC_5631_the_project_team_select_lists_board_then_the_five_names(frozen,
                                                                              tmp_path):
    """LLR-5424.1: `Board` then the five names, exactly, in order. RED on base: no
    `#f-team`."""
    app = _app(tmp_path, [], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        assert [str(p) for p, _ in sel._options] == PROJECT_OPTIONS


async def test_TC_5632_the_project_hint_names_the_boards_on_countries(frozen, tmp_path):
    """LLR-5424.2: the board's on names; none on -> `no national holidays`. RED on
    base: no hint."""
    app = _app(tmp_path, [], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        await pilot.pause()
        assert PROJECT_HINT in _screen_text(app.screen)
    app2 = _app(tmp_path / "b", [], [], calendar={"countries": []})
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        await pilot.pause()
        assert PROJECT_HINT_NONE in _screen_text(app2.screen)


async def test_TC_5633_saving_a_country_stores_the_code(frozen, tmp_path):
    """LLR-5424.3: choose Germany, save -> `project.extra["country"] == "DE"`. RED on
    base: no `#f-team`."""
    app = _app(tmp_path, [], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("Q")  # R-E4-B8-4: New project moved to `Q` (R-E3-B8-1); `p` is the Plan
        await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        sel.value = _option_value(sel, "Germany")
        await pilot.press("alt+s")
        await pilot.pause()
        assert app.board.projects[-1].extra.get("country") == "DE"


async def test_TC_5634_saving_board_removes_the_country(frozen, tmp_path):
    """LLR-5424.4: choose `Board`, save -> the key is absent. RED on base: no
    `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1", extra={"country": "DE"})], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        app.screen.query_one("#proj-list", OptionList).highlighted = 0
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel = app.screen.query_one("#f-team", Select)
        sel.value = _option_value(sel, "Board")
        await pilot.press("alt+s")
        await pilot.pause()
        assert "country" not in app.board.project_by_id("P1").extra


async def test_TC_5635_the_dialog_selects_the_stored_country_or_board(frozen, tmp_path):
    """LLR-5424.5: DE -> Germany selected; ZZ -> `Board` selected. RED on base: no
    `#f-team`."""
    app = _app(tmp_path, [_project("P1", "P1", extra={"country": "DE"})], [])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        app.screen.query_one("#proj-list", OptionList).highlighted = 0
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        assert app.screen.query_one("#f-team", Select).value == "DE"
    app2 = _app(tmp_path / "b", [_project("P2", "P2", extra={"country": "ZZ"})], [])
    async with app2.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("P")
        await pilot.pause()
        app2.screen.query_one("#proj-list", OptionList).highlighted = 0
        await pilot.press("e")
        for _ in range(3):
            await pilot.pause()
        sel = app2.screen.query_one("#f-team", Select)
        assert sel.value == _option_value(sel, "Board")


# =========================================================================== #
# HLR-5425 — the gantt slot and the per-row shading (LLR-5425.1–.5)
# =========================================================================== #
def test_TC_5641_a_country_row_gets_the_code_slot(frozen):
    """LLR-5425.1: A (IN) gets `IN ` and B (no country) gets `·` + two spaces. RED on
    base: no slot is drawn."""
    frozen(GANTT_TODAY)
    b = _board([_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-27", extra={"country": "IN"}),
                _task("Beta", "P", "B", due="2027-01-20")])
    lm: dict = {}
    text = views.render_gantt(b, False, "A", width=40, height=30, line_map=lm)
    lines = text.plain.split("\n")
    assert "IN Alpha" in lines[lm["A"]]
    assert "·  Beta" in lines[lm["B"]]


def test_TC_5642_no_slot_when_no_task_has_a_country(frozen):
    """LLR-5425.2 (E5-C3-5): with no country anywhere the frame is the BASE
    rendering, byte for byte — the digest covers the plain text, every style
    span and the line map of the frame tree `bb3a9e5` draws for this fixture
    (recorded, not typed by hand). GREEN on base, and a regression guard against
    always drawing the slot or narrowing the title's `fit`."""
    frozen(GANTT_TODAY)
    b = _board([_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-27"),
                _task("Beta", "P", "B", due="2027-01-20")])
    lm: dict = {}
    text = views.render_gantt(b, False, "A", width=40, height=30, line_map=lm)
    lines = text.plain.split("\n")
    for tid, title in (("A", "Alpha"), ("B", "Beta")):
        row = lines[lm[tid]]
        assert title in row
        assert f"·  {title}" not in row
    assert _frame_digest(text, lm) == BASE_FRAME_DIGEST, \
        "the no-country frame is not the base rendering"


def test_TC_5643_a_country_row_shades_its_own_non_working_days(frozen):
    """LLR-5425.3: the IN row shades columns 5, 6, 8 (01-23, 01-24, 01-26); a
    board-default row and the ruler shade 0, 5, 6. RED on base: the IN row shades the
    board's set."""
    frozen(GANTT_TODAY)
    ex = _EXAMPLES
    b = _board([_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-27", extra={"country": "IN"}),
                _task("Beta", "P", "B", due="2027-01-20")])
    lm: dict = {}
    text = views.render_gantt(b, False, "A", width=40, height=30, line_map=lm)
    label_w, _chip, field_w = gantt_columns(40)
    x0 = label_w + 1
    # the fitted window is the examples' 12-cell daily window
    groups = views.gantt_plan(b, False, "A", GANTT_TODAY, 27)
    lo, hi, ctx = views.gantt_window(groups, GANTT_TODAY)
    ax = views.gantt_axis(field_w, GANTT_TODAY, lo, hi, ctx)
    assert ax.k == 1
    assert ax.start == date.fromisoformat(ex["gantt_window"]["start"])
    n = ex["gantt_window"]["cells"]
    assert _bg(text, lm["A"], x0, n) == set(ex["gantt_shading"]["india_cols"])
    assert _bg(text, lm["B"], x0, n) == set(ex["gantt_shading"]["board_cols"])
    assert _bg(text, 2, x0, n) == set(ex["gantt_shading"]["board_cols"])


def test_TC_5644_no_other_view_shows_the_country(frozen):
    """LLR-5425.4: over the lanes, agenda, kanban, focus and chain-map views of a board
    whose IN task's title holds neither the code nor the name, neither `IN` nor `India`
    appears. GREEN on base."""
    b = _board([_project("Client", "P")],
               [_task("Prepare slides", "P", "t", due="2027-01-20",
                      extra={"country": "IN"})])
    for mode in ("swimlanes", "agenda", "kanban", "focus", "chainmap"):
        plain = views.render_view(mode, b, False, "t", TODAY, 118, 30, {}).plain
        # the CODE as a standalone token — never inside `DOING`/`CHAIN`; the name,
        # which no word contains incidentally
        assert not re.search(r"\bIN\b", plain), mode
        assert "India" not in plain, mode


def test_TC_5645_the_lane_row_draws_no_code_slot(frozen):
    """LLR-5425.5 (E5-C3-3): A's own row still slots `IN `; the shared milestone
    lane row draws no slot AT ALL — its label column is the one the same board
    draws with no country anywhere, and the fixture puts a country on a lane
    member. RED on base: A's row has no slot."""
    frozen(GANTT_TODAY)
    label_w, _chip, _field_w = gantt_columns(40)
    with_country = _board(
        [_project("P", "P")],
        [_task("Alpha", "P", "A", due="2027-01-27", extra={"country": "IN"}),
         _task("Milestone", "P", "M", due="2027-01-20", milestone=True,
               extra={"country": "IN"})])
    no_country = _board(
        [_project("P", "P")],
        [_task("Alpha", "P", "A", due="2027-01-27"),
         _task("Milestone", "P", "M", due="2027-01-20", milestone=True)])
    lm: dict = {}
    lm0: dict = {}
    text = views.render_gantt(with_country, False, "M", width=40, height=30, line_map=lm)
    base = views.render_gantt(no_country, False, "M", width=40, height=30, line_map=lm0)
    lines = text.plain.split("\n")
    base_lines = base.plain.split("\n")
    assert "IN Alpha" in lines[lm["A"]]
    lane, lane_base = lines[lm["M"]], base_lines[lm0["M"]]
    assert lane[:label_w] == lane_base[:label_w], \
        f"the lane row drew a slot: {lane[:label_w]!r} vs {lane_base[:label_w]!r}"
    assert not lane[:label_w].lstrip().startswith("IN ")


def test_TC_5646_the_slot_ignores_the_fold_the_selection_and_the_height(frozen):
    """R-E5-4 (E5-C3-2): the slot decision reads the gantt's task list BEFORE
    folding and windowing — fold the country task's group, select elsewhere and
    shrink the terminal, and every drawn task row still carries its 3-cell slot.
    RED on base: the slot is absent whenever the country task's group folds."""
    frozen(GANTT_TODAY)
    projects = [_project(f"P{i}", f"P{i}") for i in range(1, 6)]
    tasks = []
    for i in range(1, 6):
        for j in range(3):
            tid = f"t{i}{j}"
            tasks.append(_task(f"Task {tid}", f"P{i}", tid, due=f"2027-01-2{j}",
                               extra={"country": "IN"} if tid == "t50" else None))
    b = _board(projects, tasks)
    ids = {t.id for t in tasks}
    for height, selected in ((10, "t10"), (10, "t50"), (40, "t10"), (40, "t50")):
        lm: dict = {}
        text = views.render_gantt(b, False, selected, width=68, height=height, line_map=lm)
        lines = text.plain.split("\n")
        drawn = {tid: lines[line] for tid, line in lm.items() if tid in ids}
        assert drawn, f"height={height} selected={selected}: no task row drawn"
        for tid, row in drawn.items():
            slot = "IN " if tid == "t50" else "·  "
            assert f"{slot}Task {tid}" in row, \
                f"height={height} selected={selected}: {tid} has no slot: {row!r}"


# =========================================================================== #
# HLR-5426 — the moves (LLR-5426.1–.2)
# =========================================================================== #
async def test_TC_5651_plus_moves_by_the_tasks_own_calendar(frozen, tmp_path):
    """LLR-5426.1: `+` on an IN task due 01-25 lands on 01-27 (Republic Day skipped); a
    task without a country lands on 01-26. RED on base: the IN task lands on 01-26."""
    ex = _EXAMPLES
    app = _app(tmp_path, [_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-25", extra={"country": "IN"}),
                _task("Beta", "P", "B", due="2027-01-25")])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = "A"
        app.refresh_view()
        await pilot.press("+")
        await pilot.pause()
        assert app.board.task_by_id("A").due_date == ex["plus_from_2027_01_25"]["india"]
        app.selected_task_id = "B"
        app.refresh_view()
        await pilot.press("+")
        await pilot.pause()
        assert app.board.task_by_id("B").due_date == ex["plus_from_2027_01_25"]["board"]


async def test_TC_5652_the_cascade_moves_a_dependent_by_its_own_calendar(frozen,
                                                                         tmp_path):
    """LLR-5426.2: under `together`, the dependent B (IN) moves by its own calendar.
    RED on base: B lands on 01-26."""
    ex = _EXAMPLES
    app = _app(tmp_path, [_project("P", "P")],
               [_task("Alpha", "P", "A", due="2027-01-22"),
                _task("Beta", "P", "B", due="2027-01-25", deps=["A"],
                      extra={"country": "IN"})])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.selected_task_id = "A"
        app.refresh_view()
        await pilot.press("+")
        await pilot.pause()
        await pilot.press("m")
        await pilot.pause()
        assert app.board.task_by_id("A").due_date == ex["cascade_in"]["a_due_after"]
        assert app.board.task_by_id("B").due_date == ex["cascade_in"]["b_due_after_india"]
