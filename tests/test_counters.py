"""Tests for incC2, the counters setting (batch 2026-12-11-batch-01 · US-5402).

Every test case of the increment: TC-5541..5543 (the lenient `counter_mode`
reader), TC-5551 (the Setup counters row's unit label), TC-5561..5564
(calendar mode and the working-day count), TC-5571..5575 (the `wd` unit and
the exclusions), TC-5581..5582 (the calendar each mode counts with) and
TC-5591..5592 (the cost floor).  The E5 fix pass adds TC-5576..5579, the seats
R-E1-9's survey missed: `milestone_mark`'s late chip on the gantt milestone
lane and in the milestone-toggle toast (R-E5-1), and the swimlanes'
`pressure_chip`, `_grid_c_hub` and lead tail (R-E5-2).  Every expected token
and count is read from `incC2/examples/examples.json` (computed by
`examples/compute_examples.py` with `holidays` 0.110) or re-derived here by
`_gap_law` — none is retyped by hand and no position/length/width is
hand-counted (a rendered row is asserted only on the text the product itself
produces).

Layer split: `counter_mode`, `counter_days` and the counter sites
(`reldue_token`, `date_chip`, `card_cell`, `_due_fact`, `band_milestone_facts`,
`_chainmap_tile`, `_chainmap_open_tile`, `gantt_due_chip`,
`gantt_milestone_chip`, `_present_due`, `_agenda_when`, `_rail_cells`) and
`render_setup` are driven at layer 0 here; the Setup keys and the four ATs are
app behaviour in `tests/test_counters_app.py`.

The seams are reached LAZILY inside each test body (`importlib.import_module` +
`getattr`) so the file collects on the base tree and each node fails on its own:

  * SKIP on base (the seat does not exist, an import error proves nothing):
    TC-5541..5543 (`counter_mode`), TC-5591..5592 (`counter_days`).
  * RED on base (the seat exists but counts `d`, never `wd`): TC-5551 (the
    `workdays`/`workdays_holidays` labels), TC-5562, TC-5563, TC-5571..5574,
    TC-5581, TC-5582.
  * GREEN on base (the behaviour already exists and is the default): TC-5561
    (calendar mode is today's behaviour), TC-5564 (unreadable dates already
    keep their form), TC-5575 (the excluded seats already stay calendar-day).

TODAY is frozen to the requirements' Friday 2026-12-11 through the
`models.date`/`views.date`/`app.date` seam, exactly as `tests/test_setup_calendar.py`
and `tests/test_holidays_app.py` do.
"""

from __future__ import annotations

import importlib
import inspect
import json
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from taskboard.models import Board, Project, Task

TODAY = date(2026, 12, 11)          # the requirements' fixed Friday

# Fixed requirement literals (LLR-5412.1 / R-E1-8); they have no variable part,
# so the example generator left them out of examples.json (like incC1's
# FULL_LIST_NOTICE).  Everything with a variable part comes from the examples.
COUNTER_LABELS = {
    "calendar": "calendar days",
    "workdays": "working days (Mon–Fri)",
    "workdays_holidays": "working days, holidays off",
}

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC2"
                  / "examples" / "examples.json")

_ABSENT = object()


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _models():
    return importlib.import_module("taskboard.models")


def _views():
    return importlib.import_module("taskboard.views")


def _dates():
    return importlib.import_module("taskboard.dates")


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


def _has_counter_mode(models) -> bool:
    return hasattr(models, "counter_mode")


def _board(tasks=()):
    """A bare in-memory board (never saved): one project, the given tasks."""
    models = _models()
    return models.Board([models.Project(name="P", color="amber", id="P")],
                        list(tasks), Path("/tmp/layer0-counters.json"))


def _with_counters(board, mode) -> Board:
    """Set `settings["calendar"]["counters"]` (countries default MX, US)."""
    board.settings["calendar"] = {"counters": mode}
    return board


def _task(*, due=None, phase_changed=None, phase="Doing", milestone=False,
          tid="t", pid="P") -> Task:
    models = _models()
    return models.Task(title=tid, project_id=pid, phase=phase, due_date=due,
                       phase_changed=phase_changed, milestone=milestone, id=tid)


def _plain(views, markup: str) -> str:
    """The visible text of a markup row, through the product's own stripper."""
    return views._strip(markup)


# ---- counter-site drivers (each adapts to the base/green signature) --------
def _reldue(task, board):
    views = _views()
    return views.reldue_token(task, TODAY, board)[0]


def _date_chip(task, board):
    views = _views()
    return views.date_chip(task, TODAY, board)[0]


def _card_plain(task, board, wc=60):
    views = _views()
    return _plain(views, views.card_cell(task, board, wc, False, today=TODAY))


def _due_fact(d, board):
    models, views = _models(), _views()
    if _has_counter_mode(models):
        return views._due_fact(d, TODAY, board, board.projects[0].id)[0]
    return views._due_fact(d, TODAY)[0]


def _gantt_due_chip(due_iso, board, width=20):
    models, views = _models(), _views()
    if _has_counter_mode(models):
        return _plain(views, views.gantt_due_chip(due_iso, TODAY, width, board))
    return _plain(views, views.gantt_due_chip(due_iso, TODAY, width))


def _gantt_milestone_chip(task, board, width=20):
    views = _views()
    return _plain(views, views.gantt_milestone_chip(task, board, TODAY, width))


def _present_due(d, board):
    models, views = _models(), _views()
    if _has_counter_mode(models):
        return views._present_due(d, TODAY, board)[0]
    return views._present_due(d, TODAY)[0]


def _agenda_when(d, board, task):
    models, views = _models(), _views()
    if _has_counter_mode(models):
        return views._agenda_when(d, TODAY, board, task)[0]
    return views._agenda_when(d, TODAY)[0]


def _milestone_facts(items, board):
    views = _views()
    facts = views.band_milestone_facts(items, 60, "amber", TODAY, board)
    return "".join(f[0] for f in facts)


def _chainmap_meta(board, task, tile):
    views = _views()
    cv = views._ChainmapCanvas(60, 4)
    if tile == "open":
        views._chainmap_open_tile(cv, board, task, 0, 0, 40, False, TODAY, False)
        return _plain(views, cv.line(0))
    views._chainmap_tile(cv, board, task, 0, 0, 20, False, False, TODAY, False)
    return _plain(views, cv.line(0) + cv.line(1))


def _rail_plain(board, task, rail_titles):
    models, views = _models(), _views()
    band = views.KanbanBand(name="P", color="amber", project=None, cols=[],
                            done=[task], rail=[task], n_open=0, n_high=0)
    plan = views.KanbanPlan(tasks=[task], start=0, widths=[20], rail_w=20,
                            rail_titles=rail_titles, high=[], overflow=[],
                            bands=[band])
    if _has_counter_mode(models):
        rows = views._rail_cells(band, plan, None, TODAY, board)
    else:
        rows = views._rail_cells(band, plan, None, TODAY)
    return "".join(_plain(views, r) for r in rows)


def _setup_state(*, counters=_ABSENT) -> dict:
    state = {
        "enabled": False, "shared_dir": "", "interval_minutes": 30,
        "user_id": None, "projects": [], "roster": [],
        "cursor_section": 3, "cursor_row": 8,
        "calendar": {"countries": ["MX", "US"], "add": [], "drop": []},
    }
    if counters is not _ABSENT:
        state["calendar"]["counters"] = counters
    return state


def _render_setup(state, width=80) -> str:
    views = _views()
    return views.render_setup(state, SimpleNamespace(label=None),
                              width=width).plain


def _lane(board, name="P"):
    """The `LaneFacts` `lanes_of` builds for the named project."""
    views = _views()
    return next(ln for ln in views.lanes_of(board, False, TODAY)
                if ln.name == name)


def _pressure_chip(lane, today):
    """`pressure_chip`'s text, adapting to the pre-fix (no `today`) signature."""
    views = _views()
    if "today" in inspect.signature(views.pressure_chip).parameters:
        return views.pressure_chip(lane, today)[0]
    return views.pressure_chip(lane)[0]


def _grid_hub_plain(lane, today):
    views = _views()
    return _plain(views, views._grid_c_hub(lane, today)[0])


def _lead_tail_plain(board, lane, today=TODAY):
    """The lead band's last row (the late-task tail), markup stripped."""
    views = _views()
    _lanes, geo, _titles, prof, _wrows = views.swimlane_plan(
        board, False, today, 80, 24)
    inner = views._clamp_width(80)
    rows = views.lead_band(lane, geo, today, inner, prof, 0, board)
    return _plain(views, rows[-1][0])


def _gap_law(a: date, b: date) -> int:
    """R-E1-11 re-derived HERE, day by day — never the product's
    `counter_days`: the working days between `back(a)` and `back(b)`, `back`
    being the last Monday-to-Friday day on or before the date (the `workdays`
    mode's calendar is the weekend alone, R-E1-12)."""
    def back(d):
        while d.weekday() in (5, 6):
            d -= timedelta(days=1)
        return d
    x, y = back(a), back(b)
    if y < x:
        return -_gap_law(b, a)
    return sum(1 for i in range(1, (y - x).days + 1)
               if (x + timedelta(days=i)).weekday() not in (5, 6))


def _milestone_lane_field(board, task, today=TODAY) -> str:
    """The gantt's milestone lane as painted: `gantt_milestone_row`'s field
    cells joined (its pass 3 writes the lead's late chip, R-E5-1's seat)."""
    views = _views()
    ax = views.GanttAxis(date(2026, 12, 1), 1, 40, today)
    cells = views.gantt_milestone_row((task,), None, board, ax, today)
    return "".join(g for g, _ in cells)


async def _toggle_toast(tmp_path, mode) -> list[str]:
    """The `M` milestone-toggle outcome on the status line (incS3: it moved
    from the notification channel; the board's counter unit is the same)."""
    models = _models()
    app_module = importlib.import_module("taskboard.app")
    if not hasattr(app_module, "TaskboardApp"):
        pytest.skip("TaskboardApp is not on this tree")
    b = models.Board([models.Project(name="P", color="amber", id="P")],
                     [_task(due="2026-12-04", tid="t04")],
                     tmp_path / f"toast-{mode}.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[app_module.RENUMBER_NOTICE_KEY] = True
    if mode != "calendar":
        b.settings["calendar"] = {"counters": mode}
    b.save()
    app = getattr(app_module, "TaskboardApp")(board_path=str(b.path),
                                              team_sync_interval=1e9)
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        app.selected_task_id = "t04"
        await pilot.press("M")
        await pilot.pause()
        w = app.query_one("#statusline")
        r = w.render()
        return [getattr(r, "plain", str(r))]


# =========================================================================== #
# 4.1 the lenient reader (HLR-5411)
# =========================================================================== #
def test_TC_5541_the_three_counter_units_are_recognised(frozen):
    """LLR-5411.1 · TC-5541 — `counter_mode` recognises exactly the three
    units.  SKIP on base: `counter_mode` does not exist there."""
    models = _models()
    counter_mode = getattr(models, "counter_mode", None)
    if counter_mode is None:
        pytest.skip("counter_mode is not on this tree")
    for unit in ("calendar", "workdays", "workdays_holidays"):
        assert counter_mode(_with_counters(_board(), unit)) == unit


def test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days(frozen):
    """LLR-5411.2 · TC-5542 — no `calendar` key, or a non-mapping `calendar`,
    counts calendar days.  SKIP on base: `counter_mode` does not exist there."""
    models = _models()
    counter_mode = getattr(models, "counter_mode", None)
    if counter_mode is None:
        pytest.skip("counter_mode is not on this tree")
    b = _board()                                  # no `calendar` key at all
    assert counter_mode(b) == "calendar"
    b2 = _board()
    b2.settings["calendar"] = 5
    assert counter_mode(b2) == "calendar"
    b3 = _board()
    b3.settings["calendar"] = None
    assert counter_mode(b3) == "calendar"


def test_TC_5543_an_unreadable_counters_value_counts_calendar_days(frozen):
    """LLR-5411.3 · TC-5543 — an absent, non-string or unknown `counters` value
    counts calendar days.  SKIP on base: `counter_mode` does not exist there."""
    models = _models()
    counter_mode = getattr(models, "counter_mode", None)
    if counter_mode is None:
        pytest.skip("counter_mode is not on this tree")
    cases = [{}, {"counters": 7}, {"counters": "weekdays"},
             {"counters": "CALENDAR"}, {"counters": ["calendar"]},
             {"counters": "calendar\x00"}]
    for setting in cases:
        b = _board()
        b.settings["calendar"] = setting
        assert counter_mode(b) == "calendar", setting


# =========================================================================== #
# 4.2 the Setup row (HLR-5412, layer 0)
# =========================================================================== #
def test_TC_5551_the_setup_counters_row_reads_the_unit_label(frozen):
    """LLR-5412.1 · TC-5551 — the counters row's control reads the staged
    unit's label.  RED on base: the row is inert and always reads
    `calendar days`."""
    for unit, label in COUNTER_LABELS.items():
        text = _render_setup(_setup_state(counters=unit))
        assert "counters" in text, unit
        assert label in text, (unit, label)


# =========================================================================== #
# 4.3 the count (HLR-5413)
# =========================================================================== #
def test_TC_5561_calendar_mode_stays_byte_identical(frozen):
    """LLR-5413.1 · TC-5561 — in calendar mode each listed counter keeps its
    calendar-day token.  GREEN on base (calendar mode is today's default); the
    frame-level byte-identity is held by `tests/test_band_shed.py` and
    `tests/test_perf_floor.py` against the committed golden frames."""
    ex = _examples()
    due_14 = _task(due="2026-12-14")
    due_25 = _task(due="2026-12-25", tid="t25")
    due_04 = _task(due="2026-12-04", tid="t04")
    age_04 = _task(phase_changed="2026-12-04", tid="ta")
    board = _board([due_14, due_25, due_04, age_04])
    assert _reldue(due_14, board) == ex["due"]["2026-12-14"]["due_token"]["calendar"]
    assert _reldue(due_25, board) == ex["due"]["2026-12-25"]["due_token"]["calendar"]
    assert ex["age"]["2026-12-04"]["age_dot"]["calendar"] in _card_plain(age_04, board)
    assert ex["due"]["2026-12-04"]["late_chip"]["calendar"] in _gantt_due_chip("2026-12-04", board)
    assert _due_fact(date(2026, 12, 4), board) == ex["due"]["2026-12-04"]["late_fact"]["calendar"]


def test_TC_5562_a_due_counts_working_days(frozen):
    """LLR-5413.2 · TC-5562 — a due counter counts the working days between the
    two dates each taken back to the last workday, `today` when 0.  RED on base:
    the site counts calendar days (+3d where the requirement reads +1wd)."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    for iso in ("2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14",
                "2026-12-18", "2026-12-25"):
        task = _task(due=iso, tid=f"d{iso[-2:]}")
        board.tasks.append(task)
        assert _reldue(task, board) == ex["due"][iso]["due_token"]["workdays"], iso


def test_TC_5563_an_age_counts_working_days(frozen):
    """LLR-5413.3 · TC-5563 — an age counter counts the working days from the
    phase stamp (taken back to the last workday) to today, never negative.
    RED on base: the card reads ·7d where the requirement reads ·5wd."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    for iso in ("2026-12-08", "2026-12-05", "2026-12-04"):
        task = _task(phase_changed=iso, tid=f"a{iso[-2:]}")
        board.tasks.append(task)
        assert ex["age"][iso]["age_dot"]["workdays"] in _card_plain(task, board), iso


def test_TC_5564_an_unreadable_date_keeps_its_existing_form(frozen):
    """LLR-5413.4 · TC-5564 — a counter with no due or no phase stamp keeps its
    existing form in every unit.  GREEN on base (the form already exists)."""
    board = _with_counters(_board(), "workdays")
    no_due = _task(tid="nd")
    no_stamp = _task(phase_changed=None, tid="ns")
    board.tasks += [no_due, no_stamp]
    assert _reldue(no_due, board) == ""            # no due -> no token
    assert "·" not in _card_plain(no_stamp, board)  # no stamp -> no age token


# =========================================================================== #
# 4.4 the `wd` unit and the exclusions (HLR-5414)
# =========================================================================== #
def test_TC_5571_the_signed_due_tokens_write_wd(frozen):
    """LLR-5414.1 · TC-5571 — the agenda/kanban due token, the focus due chip
    and the band's project due fact write `wd`.  RED on base: they write `d`."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    due_14 = _task(due="2026-12-14")
    due_04 = _task(due="2026-12-04", tid="t04")
    board.tasks += [due_14, due_04]
    assert _reldue(due_14, board) == ex["due"]["2026-12-14"]["due_token"]["workdays"]
    assert _reldue(due_04, board) == ex["due"]["2026-12-04"]["due_token"]["workdays"]
    assert _date_chip(due_14, board) == ex["due"]["2026-12-14"]["date_chip"]["workdays"]
    assert _due_fact(date(2026, 12, 14), board) == ex["due"]["2026-12-14"]["due_fact"]["workdays"]
    assert _due_fact(date(2026, 12, 4), board) == ex["due"]["2026-12-04"]["late_fact"]["workdays"]


def test_TC_5572_the_late_and_ahead_chips_write_wd(frozen):
    """LLR-5414.2 · TC-5572 — the chain-map tiles, the gantt due and milestone
    chips, the present due chip, the all-agenda chip and the band milestones
    write `wd`.  RED on base: they write `d`."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    late = _task(due="2026-12-04", tid="late")
    ahead_14 = _task(due="2026-12-14", tid="a14")
    ahead_18 = _task(due="2026-12-18", tid="a18")
    board.tasks += [late, ahead_14, ahead_18]
    late_tok = ex["due"]["2026-12-04"]["late_chip"]["workdays"]      # ▲5wd
    in_1 = ex["due"]["2026-12-14"]["ahead_chip"]["workdays"]         # in 1wd
    in_5 = ex["due"]["2026-12-18"]["ahead_chip"]["workdays"]         # in 5wd
    late_fact = ex["due"]["2026-12-04"]["late_fact"]["workdays"]     # 5wd late
    # the late chip, on every late-chip seat
    assert late_tok in _chainmap_meta(board, late, "tile")
    assert late_tok in _chainmap_meta(board, late, "open")
    assert late_tok in _gantt_due_chip("2026-12-04", board)
    assert late_tok in _gantt_milestone_chip(late, board)
    assert _present_due(date(2026, 12, 4), board) == late_tok
    assert _agenda_when(date(2026, 12, 4), board, late) == late_tok
    # the ahead chips
    assert in_1 in _gantt_milestone_chip(ahead_14, board)
    assert in_5 in _gantt_milestone_chip(ahead_18, board)
    assert _present_due(date(2026, 12, 14), board) == in_1
    assert _present_due(date(2026, 12, 18), board) == in_5
    # the band milestone facts
    facts = _milestone_facts([("late", late), ("ahead", ahead_14)], board)
    assert late_fact in facts
    assert in_1 in facts


def test_TC_5573_the_age_tokens_write_wd(frozen):
    """LLR-5414.3 · TC-5573 — the card age `·Nd` and the kanban rail ages write
    `wd`.  RED on base: they write `d`."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    card = _task(phase_changed="2026-12-04", tid="s04")          # open: the ·Nd age
    done = _task(phase_changed="2026-12-04", phase="Done", tid="s04d")
    board.tasks += [card, done]
    assert ex["age"]["2026-12-04"]["age_dot"]["workdays"] in _card_plain(card, board)
    assert ex["age"]["2026-12-04"]["done_ago"]["workdays"] in \
        _rail_plain(board, done, rail_titles=True)
    assert ex["age"]["2026-12-04"]["ago"]["workdays"] in \
        _rail_plain(board, done, rail_titles=False)


def test_TC_5574_today_stays_today_in_every_unit(frozen):
    """LLR-5414.4 · TC-5574 — `today` stays `today` in every unit.  RED on base:
    a due tomorrow (Saturday) reads +1d where the requirement reads today."""
    ex = _examples()
    due_11 = _task(due="2026-12-11", tid="d11")
    due_12 = _task(due="2026-12-12", tid="d12")
    for mode in ("calendar", "workdays", "workdays_holidays"):
        board = _with_counters(_board([due_11, due_12]), mode)
        assert _reldue(due_11, board) == ex["due"]["2026-12-11"]["due_token"][mode]
    for mode in ("workdays", "workdays_holidays"):
        board = _with_counters(_board([due_11, due_12]), mode)
        assert _reldue(due_12, board) == ex["due"]["2026-12-12"]["due_token"][mode]


def test_TC_5575_the_excluded_counts_stay_in_calendar_days(frozen):
    """LLR-5414.5 · TC-5575 — the urgency buckets, the home `opened Nd ago`,
    the plan-finish texts and the reports stay calendar-day whatever the unit.
    GREEN on base (the seats already never read the counter unit)."""
    import datetime as _dt
    ex = _examples()
    models, views, dates = _models(), _views(), _dates()
    report_mod = importlib.import_module("taskboard.report")
    board = _with_counters(_board(), "workdays_holidays")
    due_14 = _task(due="2026-12-14", tid="w14")
    board.tasks.append(due_14)
    # urgency classifies by calendar days, never the counter unit
    assert views.urgency(due_14, TODAY, board) == "week"
    # the home `opened … ago` stays `Nd ago`
    now = _dt.datetime(2026, 12, 11, 12, 0)
    iso = (now - _dt.timedelta(days=3)).isoformat()
    assert views.ago(iso, now) == ex["age"]["2026-12-08"]["ago"]["calendar"]  # "3d ago"
    # the plan-finish text keeps its `wd` unit (batch 2), computed from the
    # reference, never by hand
    end, due = date(2026, 12, 14), date(2026, 12, 18)
    cal = dates.Calendar()
    n = dates.workdays_between(dates.last_workday_on_or_before(end, cal),
                               dates.last_workday_on_or_before(due, cal), cal)
    text = views.plan_finish_text(end, due, cal)
    assert f"{n} wd spare" in text
    # the reports stay calendar-day
    assert report_mod._due_word(14) == "in 14d"
    assert report_mod._due_word(-3) == "3d overdue"


# =========================================================================== #
# 4.5 the calendars (HLR-5415)
# =========================================================================== #
def test_TC_5581_workdays_counts_weekends_only(frozen):
    """LLR-5415.1 · TC-5581 — `workdays` counts weekends only, holidays
    included as working days (Christmas reads +10wd, never +9wd).  RED on base:
    the site reads +14d."""
    ex = _examples()
    board = _with_counters(_board(), "workdays")
    for iso, tid in (("2026-12-25", "c25"), ("2026-12-12", "c12"),
                     ("2026-12-14", "c14")):
        task = _task(due=iso, tid=tid)
        board.tasks.append(task)
        assert _reldue(task, board) == ex["due"][iso]["due_token"]["workdays"], iso


def test_TC_5582_workdays_holidays_counts_the_step_calendar(frozen):
    """LLR-5415.2 · TC-5582 — `workdays_holidays` counts with the board's
    calendar (MX and US on): Christmas reads +9wd, New Year +13wd.  RED on
    base: the site reads +14d / +21d."""
    ex = _examples()
    board = _with_counters(_board(), "workdays_holidays")
    for iso, tid in (("2026-12-25", "h25"), ("2027-01-01", "h01"),
                     ("2026-12-14", "h14")):
        task = _task(due=iso, tid=tid)
        board.tasks.append(task)
        assert _reldue(task, board) == ex["due"][iso]["due_token"]["workdays_holidays"], iso


# =========================================================================== #
# 4.6 the cost (HLR-5416)
# =========================================================================== #
def test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks(
        monkeypatch, frozen):
    """LLR-5416.1 · TC-5591 — `counter_days` equals the day-by-day
    `workdays_between` reference on every example pair, and the far range
    2026-12-11 → 2028-12-11 counts in at most 60 day checks.  SKIP on base:
    `counter_days` does not exist there."""
    ex = _examples()
    models, dates = _models(), _dates()
    counter_days = getattr(models, "counter_days", None)
    if counter_days is None:
        pytest.skip("counter_days is not on this tree")

    def ref(a, b, cal):
        return dates.workdays_between(dates.last_workday_on_or_before(a, cal),
                                      dates.last_workday_on_or_before(b, cal), cal)

    wd_cal = dates.Calendar()                       # weekends only
    board_wd = _with_counters(_board(), "workdays")
    board_hol = _with_counters(_board(), "workdays_holidays")
    hol_cal = models.board_calendar(board_hol)
    task = _task()
    board_wd.tasks.append(task)
    board_hol.tasks.append(task)
    # a task in a workdays board counts weekends-only == Calendar()
    for iso, entry in ex["due"].items():
        d = date.fromisoformat(iso)
        assert counter_days(TODAY, d, board_wd, task) == entry["n_workdays"], iso
        assert counter_days(TODAY, d, board_hol, task) == entry["n_workdays_holidays"], iso
        assert counter_days(TODAY, d, board_wd, task) == ref(TODAY, d, wd_cal), iso
        assert counter_days(TODAY, d, board_hol, task) == ref(TODAY, d, hol_cal), iso
    for iso, entry in ex["age"].items():
        s = date.fromisoformat(iso)
        assert counter_days(s, TODAY, board_wd, task) == entry["n_workdays"], iso
        assert counter_days(s, TODAY, board_hol, task) == entry["n_workdays_holidays"], iso

    # the far range, white-boxed: the count equals the reference AND the
    # calendar's day check is called at most 60 times (R-E1-30)
    far_a, far_b = (date.fromisoformat(ex["far_range"]["a"]),
                    date.fromisoformat(ex["far_range"]["b"]))
    assert counter_days(far_a, far_b, board_hol, task) == \
        ex["far_range"]["n_workdays_holidays_linear"]
    real_is_workday = dates.Calendar.is_workday
    calls = {"n": 0}

    def counting(self, d):
        calls["n"] += 1
        return real_is_workday(self, d)

    monkeypatch.setattr(dates.Calendar, "is_workday", counting)
    counter_days(far_a, far_b, board_hol, task)
    assert calls["n"] <= 60, calls["n"]


def test_TC_5592_the_perf_floor_holds_with_workdays_holidays(frozen, monkeypatch):
    """LLR-5416.2 · TC-5592 — the kanban of a `workdays_holidays` board with a
    far due (2028-12-11) renders the far counter without a linear day walk:
    the frame paints the reference count and the calendar's day check is called
    at most 60 times.  SKIP on base: `counter_days` does not exist there."""
    ex = _examples()
    models, views, dates = _models(), _views(), _dates()
    counter_mode = getattr(models, "counter_mode", None)
    if counter_mode is None:
        pytest.skip("counter_mode is not on this tree")
    far = ex["far_range"]["b"]
    board = _with_counters(_board(), "workdays_holidays")
    task = _task(due=far)
    board.tasks.append(task)
    real_is_workday = dates.Calendar.is_workday
    calls = {"n": 0}

    def counting(self, d):
        calls["n"] += 1
        return real_is_workday(self, d)

    monkeypatch.setattr(dates.Calendar, "is_workday", counting)
    frame = views.render_view("kanban", board, False, task.id, today=TODAY,
                              width=160, height=24, line_map={}, tick=0)
    assert frame.plain
    n = ex["far_range"]["n_workdays_holidays_linear"]
    assert f"+{n}wd" in frame.plain
    assert calls["n"] <= 60, calls["n"]


# =========================================================================== #
# E5 fix pass — the missed seats (R-E5-1, R-E5-2)
# =========================================================================== #
def test_TC_5576_the_gantt_milestone_lane_late_chip_follows_the_unit(frozen):
    """R-E5-1 · TC-5576 — `milestone_mark`'s late chip counts in the unit and
    the gantt milestone lane paints it: `▲5wd` on a `workdays` board.  RED
    before the fix: the seat and the lane paint `▲7d` whatever the unit."""
    ex = _examples()
    views = _views()
    board = _with_counters(_board(), "workdays")
    late = _task(due="2026-12-04", milestone=True, tid="m04")
    board.tasks.append(late)
    tok = ex["due"]["2026-12-04"]["late_chip"]["workdays"]          # ▲5wd
    assert tok == f"▲{-_gap_law(TODAY, date(2026, 12, 4))}wd"      # re-derived here
    assert views.milestone_mark(late, board, TODAY)[2] == tok
    assert tok in _milestone_lane_field(board, late)


async def test_TC_5577_the_milestone_toggle_toast_follows_the_unit(frozen, tmp_path):
    """R-E5-1 · TC-5577 — the `M` milestone-toggle toast says `▲5wd` on a
    `workdays` board (app.py's `action_milestone_toggle`, the second site the
    seat feeds).  RED before the fix: the toast says `▲7d`."""
    ex = _examples()
    tok = ex["due"]["2026-12-04"]["late_chip"]["workdays"]          # ▲5wd
    cal_tok = ex["due"]["2026-12-04"]["late_chip"]["calendar"]      # ▲7d
    said = await _toggle_toast(tmp_path, "workdays")
    assert any("is a milestone" in s and tok in s for s in said), said
    assert not any(cal_tok in s for s in said), said


def test_TC_5578_the_swimlane_due_counters_follow_the_unit(frozen):
    """R-E5-2 · TC-5578 — the swimlanes' `pressure_chip`, `_grid_c_hub` and the
    lead tail paint the unit on a `workdays` board: a lane whose worst late
    task and own due are 2026-12-04 reads `▲5wd` at all three seats, and a lane
    whose own due is Saturday 2026-12-12 reads `today` (R-E1-11's own example),
    never `+0wd`.  RED before the fix: all three read `▲7d` / `+1d`."""
    ex = _examples()
    late = _task(due="2026-12-04", tid="t04")
    board = _with_counters(_board([late]), "workdays")
    board.projects[0].due_date = "2026-12-04"
    lane = _lane(board)
    tok = ex["due"]["2026-12-04"]["late_chip"]["workdays"]          # ▲5wd
    assert tok == f"▲{-_gap_law(TODAY, date(2026, 12, 4))}wd"      # re-derived here
    assert _pressure_chip(lane, TODAY) == tok
    assert tok in _grid_hub_plain(lane, TODAY)
    assert tok in _lead_tail_plain(board, lane)
    # R-E1-11: a due on Saturday read on Friday counts 0 and paints `today`
    sat = _task(due="2026-12-12", tid="t12")
    board2 = _with_counters(_board([sat]), "workdays")
    board2.projects[0].due_date = "2026-12-12"
    assert _gap_law(TODAY, date(2026, 12, 12)) == 0
    assert _pressure_chip(_lane(board2), TODAY) == \
        ex["due"]["2026-12-12"]["due_token"]["workdays"]            # today


async def test_TC_5579_the_new_seats_stay_byte_identical_in_calendar_mode(
        frozen, tmp_path):
    """R-E5-1/R-E5-2 · TC-5579 — in calendar mode every new seat keeps its
    calendar-day token, byte-identical to today: the gantt milestone lane and
    the `M` toast read `▲7d`, and so do `pressure_chip`, `_grid_c_hub` and the
    lead tail.  GREEN before the fix (calendar mode is today's default)."""
    ex = _examples()
    views = _views()
    tok = ex["due"]["2026-12-04"]["late_chip"]["calendar"]          # ▲7d
    late = _task(due="2026-12-04", tid="t04")
    m = _task(due="2026-12-04", milestone=True, tid="m04")
    board = _board([late, m])
    board.projects[0].due_date = "2026-12-04"
    assert views.milestone_mark(m, board, TODAY)[2] == tok
    assert tok in _milestone_lane_field(board, m)
    lane = _lane(board)
    assert _pressure_chip(lane, TODAY) == tok
    assert tok in _grid_hub_plain(lane, TODAY)
    assert tok in _lead_tail_plain(board, lane)
    said = await _toggle_toast(tmp_path, "calendar")
    assert any("is a milestone" in s and tok in s for s in said), said
