"""incB4 — national holidays per board, layer 0 (batch 2026-12-10-batch-01 · US-5131 ·
HLR-5131..5134 · LLR-5131.1–5134.1).

The independent tester's layer-0 file: the one `holidays` seat of
`taskboard.dates.national_holidays` (I-B4-2), the board's holiday set through
`taskboard.models.board_calendar` (I-B3-2 extended by I-B4-1) and the gantt's
holiday shading through `taskboard.views.render_gantt`/`_gantt_frame`
(HLR-5134). Every expected date is read from `incB4/examples/examples.json`
(the requirement's own thresholds, computed with `holidays` 0.110) — never
retyped, never hand-counted; a position, length or width is asserted only on
the rendered `Text` spans the product produces.

The seams are reached LAZILY inside each test body (`importlib.import_module` +
`getattr`), so this file collects on the base tree. `board_calendar`,
`Calendar`, `add_workdays`, `workdays_between` and the gantt render all exist on
base (incB3, no holidays), so TC-5311..5334 and TC-5341 run RED there (base
treats 2027-02-01 as a working Monday); `national_holidays` does not exist on
base, so its test SKIPS there (an import error proves nothing). TC-5323,
TC-5335 and TC-5336 assert working-day outcomes the base already produces, so
they pass there and their strict-reader controls are not demonstrable on base.

Today is frozen per R-E3-15 at the TODAY each threshold names by monkeypatching
the module `date` of `taskboard.models` (and `taskboard.views` for the render) —
the house `_Today` seam. Nothing here writes the operator's home folder or the
clipboard: boards live in memory (or `never.json` paths that are never saved).
"""

from __future__ import annotations

import importlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

TODAY = date(2026, 12, 9)          # the requirements' fixed TODAY (Wednesday)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB4"
                  / "examples" / "examples.json")

_ABSENT = object()


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _dates():
    return importlib.import_module("taskboard.dates")


def _models():
    return importlib.import_module("taskboard.models")


def _views():
    return importlib.import_module("taskboard.views")


def _seam(mod, name):
    obj = getattr(mod, name, None)
    if obj is None:
        pytest.skip(f"{mod.__name__}.{name} is not on this tree")
    return obj


def _freeze(monkeypatch, today: date) -> None:
    class _Today(date):
        @classmethod
        def today(cls):
            return today
    for name in ("taskboard.models", "taskboard.views"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


@pytest.fixture
def frozen(monkeypatch):
    def _set(today: date) -> None:
        _freeze(monkeypatch, today)
    _set(TODAY)
    return _set


@pytest.fixture
def holidays_absent(monkeypatch):
    """Force the `holidays` package missing (LLR-5133.8/.9): `import holidays`
    raises, and both holiday caches plus the unavailability flag are cleared
    before and after so no earlier or later test's result leaks through."""
    monkeypatch.setitem(sys.modules, "holidays", None)
    d_mod, m = _dates(), _models()
    setattr(d_mod, "HOLIDAYS_UNAVAILABLE", None)
    d_mod.national_holidays.cache_clear()
    m._board_holidays.cache_clear()
    yield
    m._board_holidays.cache_clear()
    d_mod.national_holidays.cache_clear()
    setattr(d_mod, "HOLIDAYS_UNAVAILABLE", None)


def _board(calendar=_ABSENT) -> object:
    """A board in memory, never saved, with or without a `calendar` setting."""
    m = _models()
    p = m.Project(name="P", color="sky", id="P")
    t = m.Task(title="t", project_id="P", phase="Doing", id="t")
    b = m.Board([p], [t], Path("never.json"))
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    return b


def _gantt_board() -> object:
    """Open work spanning 2027-01-25..2027-02-05, so the fitted window at 196
    columns (a day per cell) covers 2027-02-01 and 2027-02-02."""
    m = _models()
    p = m.Project(name="P", color="sky", start_date="2027-01-25",
                  due_date="2027-02-05", id="P")
    t = m.Task(title="t", project_id="P", phase="Doing",
               start_date="2027-01-27", due_date="2027-02-03", id="t")
    return m.Board([p], [t], Path("never.json"))


def _holiday_dates() -> list[date]:
    """The default holidays, from examples.json `is_holiday_default`."""
    return [date.fromisoformat(k) for k, v in _examples()["is_holiday_default"].items() if v]


def _iso(suffix: str) -> date:
    """The examples.json `is_holiday_default` key ending in `suffix` (a date)."""
    return date.fromisoformat(next(k for k in _examples()["is_holiday_default"]
                                   if k.endswith(suffix)))


# =========================================================================== #
# I-B4-2 — the single import seat of `holidays` (taskboard.dates)
# =========================================================================== #
def test_national_holidays_the_single_import_seat():
    """I-B4-2: `national_holidays(codes, first_year, last_year) -> frozenset[date]`
    — the union over the known codes, unknown codes skipped, over the year range
    of examples.json `years`. SKIP on base: the function is not there."""
    d_mod = _dates()
    national_holidays = _seam(d_mod, "national_holidays")
    ex = _examples()
    lo, hi = ex["years"]
    mxus = national_holidays(("MX", "US"), lo, hi)
    feb_1, nov_25 = _iso("02-01"), _iso("11-25")
    oct_04, mar_29 = _iso("10-04"), _iso("03-29")
    assert feb_1 in mxus and nov_25 in mxus
    assert oct_04 not in mxus and mar_29 not in mxus
    assert mar_29 in national_holidays(("DE",), lo, hi)
    assert _iso("10-29") in national_holidays(("IN",), lo, hi)
    assert nov_25 not in national_holidays(("IN",), lo, hi)
    assert date(2027, 7, 6) in national_holidays(("CZ",), lo, hi)   # Jan Hus day
    assert national_holidays(("XX",), lo, hi) == frozenset()


# =========================================================================== #
# HLR-5131 — a board's holidays are non-working days
# =========================================================================== #
def test_TC_5311_the_default_holiday_set_is_non_working(frozen):
    """LLR-5131.1: with no calendar setting the default MX and US — every
    holiday of examples.json `is_holiday_default` is non-working, every
    non-holiday working (the 4/4 threshold: 2027-02-01 and 2027-11-25 off,
    2027-10-04 and 2027-03-29 on). RED on base: no holidays, so 2027-02-01 is
    working."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    cal = board_calendar(_board())
    for iso, is_holiday in _examples()["is_holiday_default"].items():
        d = date.fromisoformat(iso)
        assert cal.is_workday(d) is (not is_holiday), (iso, is_holiday)


def test_TC_5312_moves_and_counts_skip_holidays(frozen):
    """LLR-5131.2: `+` from 2027-01-29 -> 2027-02-02 and from 2027-11-24 ->
    2027-11-26, and the working days 2027-01-29..2027-02-03 -> 2 — every
    expected value read from examples.json. RED on base: weekend-only, so `+`
    from 2027-01-29 lands on 2027-02-01."""
    d_mod = _dates()
    m = _models()
    add_workdays = _seam(d_mod, "add_workdays")
    workdays_between = _seam(d_mod, "workdays_between")
    board_calendar = _seam(m, "board_calendar")
    ex = _examples()
    cal = board_calendar(_board())
    assert add_workdays(date(2027, 1, 29), 1, cal) \
        == date.fromisoformat(ex["plus_over_mx_feb_1"])
    assert add_workdays(date(2027, 11, 24), 1, cal) \
        == date.fromisoformat(ex["plus_over_thanksgiving"])
    assert workdays_between(date(2027, 1, 29), date(2027, 2, 3), cal) \
        == ex["gap_across_feb_1"]


def test_TC_5313_add_and_drop_shape_the_holiday_set(frozen):
    """LLR-5131.3: with add [2027-01-28] and drop [2027-02-01], `+` from
    2027-01-27 -> 2027-01-29 and from 2027-01-29 -> 2027-02-01 (examples.json
    `own_add_drop`). RED on base: add/drop are ignored, so `+` from 2027-01-27
    lands on 2027-01-28."""
    d_mod = _dates()
    m = _models()
    add_workdays = _seam(d_mod, "add_workdays")
    board_calendar = _seam(m, "board_calendar")
    ex = _examples()
    cal = board_calendar(_board({"add": ["2027-01-28"], "drop": ["2027-02-01"]}))
    assert add_workdays(date(2027, 1, 27), 1, cal) \
        == date.fromisoformat(ex["own_add_drop"]["plus_from_2027_01_27"])
    assert add_workdays(date(2027, 1, 29), 1, cal) \
        == date.fromisoformat(ex["own_add_drop"]["plus_from_2027_01_29"])


def test_TC_5314_only_add_reaches_outside_the_year_window(frozen):
    """LLR-5131.4: 2036-01-01 (a Tuesday, outside the year window) is a working
    day by default and non-working when `add` names it. RED on base: add is
    ignored, so the add arm stays working."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    ex = _examples()
    d = date(2036, 1, 1)
    assert d.strftime("%A") == ex["2036_01_01_weekday"]
    assert board_calendar(_board()).is_workday(d) is True
    assert board_calendar(_board({"add": ["2036-01-01"]})).is_workday(d) is False


# =========================================================================== #
# HLR-5132 — the countries are the board's choice, MX and US by default
# =========================================================================== #
def test_TC_5321_no_countries_means_mx_and_us(frozen):
    """LLR-5132.1: no `calendar` key and `{"weekend": [5, 6]}` both mean MX and
    US — each default holiday of examples.json is non-working. RED on base: no
    holidays at all."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    for b in (_board(), _board({"weekend": [5, 6]})):
        cal = board_calendar(b)
        for d in _holiday_dates():
            assert cal.is_workday(d) is False, d


def test_TC_5322_the_countries_are_the_boards_choice(frozen):
    """LLR-5132.2: ["MX", "US", "DE"] -> 2027-03-29 (DE Easter Monday) off and
    `+` from 2027-03-25 -> 2027-03-30; ["IN"] -> 2027-10-29 (Diwali) off and
    2027-11-25 on; ["CZ"] -> 2027-07-06 off. RED on base: no holidays."""
    d_mod = _dates()
    m = _models()
    add_workdays = _seam(d_mod, "add_workdays")
    board_calendar = _seam(m, "board_calendar")
    ex = _examples()

    de = board_calendar(_board({"countries": ["MX", "US", "DE"]}))
    mar_29 = _iso("03-29")
    assert ex["de_2027_easter_monday"] is True
    assert de.is_workday(mar_29) is False
    assert add_workdays(date(2027, 3, 25), 1, de) \
        == date.fromisoformat(ex["plus_over_easter_monday_with_de"])

    ind = board_calendar(_board({"countries": ["IN"]}))
    oct_29, nov_25 = _iso("10-29"), _iso("11-25")
    assert ex["in_2027_diwali"] is True
    assert ind.is_workday(oct_29) is False
    assert ex["in_2027_11_25"] is False
    assert ind.is_workday(nov_25) is True

    cz = board_calendar(_board({"countries": ["CZ"]}))
    assert ex["cz_2027_jan_hus"] is True
    assert cz.is_workday(date(2027, 7, 6)) is False


def test_TC_5323_an_empty_countries_list_means_no_holidays(frozen):
    """LLR-5132.3: `[]` means no national holidays — each default holiday of
    examples.json is working. GREEN-only: base has no holidays either, so this
    cannot show RED there (the control is a strict `[]`-as-absent reader)."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    cal = board_calendar(_board({"countries": []}))
    for d in _holiday_dates():
        assert cal.is_workday(d) is True, d


# =========================================================================== #
# HLR-5133 — an unreadable setting never breaks the board
# =========================================================================== #
def test_TC_5331_a_non_mapping_calendar_is_the_default(frozen):
    """LLR-5133.1: `"junk"`, `[1, 2]` and `null` each read as no setting — the
    default MX and US holidays still hold. RED on base: no holidays."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    for calendar in ("junk", [1, 2], None):
        cal = board_calendar(_board(calendar))
        for d in _holiday_dates():
            assert cal.is_workday(d) is False, (calendar, d)


def test_TC_5332_a_non_list_countries_is_mx_us(frozen):
    """LLR-5133.2: `"MX"`, `{"MX": 1}` and `5` for `countries` each read as MX
    and US. RED on base: no holidays."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    for countries in ("MX", {"MX": 1}, 5):
        cal = board_calendar(_board({"countries": countries}))
        for d in _holiday_dates():
            assert cal.is_workday(d) is False, (countries, d)


def test_TC_5333_unknown_country_codes_are_ignored(frozen):
    """LLR-5133.3: ["DE", "FR", 7, "mx", "US"] keeps only DE and US — Easter
    Monday off, Bastille Day 2027-07-14 on (FR is ignored); ["XX"] keeps
    nothing, so 2027-02-01 is working. RED on base: Easter Monday is working."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    de_us = board_calendar(_board({"countries": ["DE", "FR", 7, "mx", "US"]}))
    assert de_us.is_workday(_iso("03-29")) is False
    assert de_us.is_workday(date(2027, 7, 14)) is True     # FR Bastille Day, ignored
    none = board_calendar(_board({"countries": ["XX"]}))
    assert none.is_workday(_iso("02-01")) is True


def test_TC_5334_unreadable_add_and_drop_entries_are_ignored(frozen):
    """LLR-5133.4: `add` ["2027-02-30", "fri", 5, "2027-01-28"] keeps only
    2027-01-28 (the one readable ISO date). RED on base: add is ignored, so
    2027-01-28 is working."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    cal = board_calendar(_board({"add": ["2027-02-30", "fri", 5, "2027-01-28"]}))
    assert cal.is_workday(date(2027, 1, 28)) is False


def test_TC_5335_add_is_bounded_to_366_entries(frozen):
    """LLR-5133.5: an `add` of 400 dates whose 367th is 2027-02-03 reads only
    the first 366, so 2027-02-03 stays working. GREEN-only: base ignores add
    entirely (no 367th to read), so this cannot show RED there."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    ex = _examples()
    after = date.fromisoformat(ex["plus_over_mx_feb_1"])      # 2027-02-02
    the_367th = after + timedelta(days=1)                     # 2027-02-03
    first = the_367th - timedelta(days=366)
    add = [(first + timedelta(days=i)).isoformat() for i in range(366)]
    add.append(the_367th.isoformat())
    add += [(the_367th + timedelta(days=i)).isoformat() for i in range(1, 34)]
    assert len(add) == 400 and date.fromisoformat(add[366]) == the_367th
    cal = board_calendar(_board({"add": add}))
    assert cal.is_workday(the_367th) is True


def test_TC_5336_a_non_list_add_or_drop_is_empty(frozen):
    """LLR-5133.6: `"add": "2027-01-28"` (a string, not a list) reads as empty,
    so 2027-01-28 stays working. GREEN-only: base ignores add entirely."""
    m = _models()
    board_calendar = _seam(m, "board_calendar")
    cal = board_calendar(_board({"add": "2027-01-28"}))
    assert cal.is_workday(date(2027, 1, 28)) is True


def test_TC_5337_only_an_exact_iso_date_is_read(frozen):
    """LLR-5133.7: an `add`/`drop` entry is read only when it is a string that
    is exactly the ten characters `YYYY-MM-DD` naming a real day. (a)
    `["20270128", "2027-01-28T00:00", "2027-01-28 "]` adds nothing, so
    2027-01-28 stays a working day even though `date.fromisoformat` reads
    `"20270128"`; (b) 366 one-megabyte `"2027-01-28" + spaces` strings add
    nothing and `board_calendar` returns within 1.0 s. RED on the current code:
    `date.fromisoformat` reads `"20270128"`, so the first arm adds it."""
    import time
    m = _models()
    board_calendar = _seam(m, "board_calendar")

    cal = board_calendar(_board({"add": ["20270128", "2027-01-28T00:00",
                                         "2027-01-28 "]}))
    assert cal.is_workday(date(2027, 1, 28)) is True

    huge = ["2027-01-28" + " " * 1_000_000 for _ in range(366)]
    t0 = time.perf_counter()
    cal = board_calendar(_board({"add": huge}))
    dt = time.perf_counter() - t0
    assert cal.is_workday(date(2027, 1, 28)) is True
    assert dt < 1.0, dt


# =========================================================================== #
# HLR-5133 — the `holidays` package cannot be loaded (LLR-5133.8)
# =========================================================================== #
def test_TC_5338_empty_countries_never_imports_holidays(holidays_absent):
    """LLR-5133.8: with no kept country code the `holidays` package is never
    imported — `national_holidays((), …)` returns the empty set without touching
    `sys.modules["holidays"]` (which is None), and `HOLIDAYS_UNAVAILABLE` stays
    None. RED on the current code: `import holidays` runs first and raises
    ImportError."""
    d_mod = _dates()
    assert d_mod.national_holidays((), 2020, 2020) == frozenset()
    assert getattr(d_mod, "HOLIDAYS_UNAVAILABLE", None) is None
    cal = _seam(_models(), "board_calendar")(_board({"countries": []}))
    assert cal.is_workday(date(2027, 2, 1)) is True
    assert getattr(d_mod, "HOLIDAYS_UNAVAILABLE", None) is None


def test_TC_5338_missing_holidays_counts_weekends_only(holidays_absent, frozen):
    """LLR-5133.8: with the default countries (MX, US) and `holidays` forced
    missing, `board_calendar` returns a calendar with no holidays — 2027-02-01
    (a Mexico holiday) is a working day — and `HOLIDAYS_UNAVAILABLE` is set.
    RED on the current code: the unguarded `import holidays` raises ImportError
    on the first render."""
    d_mod = _dates()
    cal = _seam(_models(), "board_calendar")(_board())
    assert cal.is_workday(date(2027, 2, 1)) is True
    assert getattr(d_mod, "HOLIDAYS_UNAVAILABLE", None) is not None


# =========================================================================== #
# HLR-5134 — the gantt shades a holiday like a weekend
# =========================================================================== #
def _weekend_cells(text, row: int, x0: int, bg: str) -> set[int]:
    """Field columns of `row` painted on the weekend background (the product's
    own rendered spans, never a hand-counted column)."""
    starts = [0]
    for line in text.plain.split("\n"):
        starts.append(starts[-1] + len(line) + 1)
    lo, hi = starts[row], starts[row + 1] - 1
    out = set()
    for s in text.spans:
        if bg in str(s.style).lower() and lo <= s.start < hi:
            out |= {x - lo - x0 for x in range(s.start, s.end)}
    return out


def test_TC_5341_the_gantt_shades_a_holiday_like_a_weekend(frozen):
    """LLR-5134.1: at 196 columns with TODAY 2027-01-27 the 2027-02-01 cell
    carries the weekend background and the 2027-02-02 cell does not. RED on
    base: weekends only, so 2027-02-01 (a Monday) is unshaded."""
    frozen(date(2027, 1, 27))
    v = _views()
    ex = _examples()
    feb_1 = _iso("02-01")
    feb_2 = date.fromisoformat(ex["plus_over_mx_feb_1"])     # 2027-02-02
    today = date(2027, 1, 27)
    b = _gantt_board()
    text = v.render_gantt(b, False, None, today, width=196, height=62)
    _lines, _drawn, _groups, ax = v._gantt_frame(b, False, None, today,
                                                 width=196, height=62,
                                                 done_rows=True)
    label_w, _chip, _field_w = v.gantt_columns(196)
    x0 = label_w + 1
    day_shaded = _weekend_cells(text, 2, x0, v.WEEKEND_BG)
    assert ax.k <= 1 and 0 <= ax.cell(feb_1) < ax.w and 0 <= ax.cell(feb_2) < ax.w
    assert ax.cell(feb_1) in day_shaded, (sorted(day_shaded), ax.cell(feb_1))
    assert ax.cell(feb_2) not in day_shaded
