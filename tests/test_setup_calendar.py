"""Tests for incC1, the calendar section in Setup (batch 2026-12-11-batch-01 · US-5401).

Every test case of the increment: TC-5501..5503, TC-5506..5513, TC-5516..5523,
TC-5526..5535 and TC-5536..5537, one per alternative of each LLR.  Each expected
date, notice, tag and preview is read from `incC1/examples/examples.json` — none is
retyped by hand, and no position/length/width is hand-counted (a rendered line is
asserted only on the text the product itself produces).

Layer split (both layers live here, the TCs): `COUNTRY_NAMES`, `calendar_setting`,
`staged_calendar` and the calendar part of `render_setup` are driven at layer 0; the
keys (`tab`, `space`, `enter`, `a`, `x`, `ctrl+s`, `esc`), the date prompt and its
refusal are app behaviour driven through Textual's pilot over a board file in
`tmp_path`.  The seams are reached LAZILY inside each test body
(`importlib.import_module` + `getattr`) so the file collects on the base tree:

  * RED on base (the behaviour exists but differs): the `render_setup` layer-0 tests
    (base has no `calendar` section, header, rows or preview) and every key-driven
    test (base cycles 3 sections, `space`/`enter`/`a`/`x`/`ctrl+s` have no calendar
    branch).
  * SKIP on base (the seat does not exist, an import error proves nothing):
    TC-5507 (`COUNTRY_NAMES`), TC-5521/TC-5523 (`_on_setup_date_added`),
    TC-5527/TC-5528 (`staged_calendar`), TC-5529 (`calendar_setting`) and
    TC-5518 (cancel/empty — base stages nothing, so the assertion would pass for the
    wrong reason).

TODAY is frozen to Friday 2026-12-11 through the `models.date` seam (and `views` /
`app` if they read today), exactly as `tests/test_holidays_app.py` does.
"""

from __future__ import annotations

import importlib
import json
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from taskboard.app import RENUMBER_NOTICE_KEY, TaskboardApp
from taskboard.models import Board, Project

TODAY = date(2026, 12, 11)          # the requirements' fixed Friday
JAN_27 = date(2027, 1, 27)
JAN_28 = date(2027, 1, 28)
FEB_1 = date(2027, 2, 1)
MAR_4 = date(2027, 3, 4)

# A fixed requirement literal (R-E1-5 / LLR-5405.1); it has no variable part, so the
# example generator left it out of examples.json.  Everything with a variable part
# (the already-listed notice, the refusal forms, the formatted dates) comes from the
# examples instead.
FULL_LIST_NOTICE = "Calendar: at most 366 dates in a list"

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC1"
                  / "examples" / "examples.json")

_ABSENT = object()

# Calendar-section row indices (I-C1-4): working days, then the five countries, then
# the `own days off` group, the `not a day off` group and the `counters` place.
ROW_WORKING = 0
ROW_MX, ROW_US, ROW_DE, ROW_IN, ROW_CZ = 1, 2, 3, 4, 5
ROW_OWN = 6          # the `own days off` group heading (with no added date)
ROW_NOT = 7          # the `not a day off` group heading (with no dropped date)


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


def _board(tmp_path, *, calendar=_ABSENT) -> Board:
    """A board saved under tmp_path, marked so no migration/renumber save fires on
    open, with or without a `calendar` setting."""
    b = Board([Project(name="P", color="amber", id="P")], [],
              tmp_path / "board.json")
    b.settings["migrations"] = {"links": 1}
    b.settings[RENUMBER_NOTICE_KEY] = True
    if calendar is not _ABSENT:
        b.settings["calendar"] = calendar
    b.save()
    return b


def _app(board: Board) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9)


# ---- layer-0 seats (lazy) ------------------------------------------------------
def _render_setup(state: dict, board=None):
    views = importlib.import_module("taskboard.views")
    if board is None:
        board = SimpleNamespace(label=None)
    return views.render_setup(state, board, width=80).plain


def _state(*, countries=("MX", "US"), add=(), drop=(),
           cursor_section=3, cursor_row=0) -> dict:
    def _d(x):
        return x if isinstance(x, date) else date.fromisoformat(x)
    return {
        "enabled": False,
        "shared_dir": "",
        "interval_minutes": 30,
        "user_id": None,
        "projects": [],
        "roster": [],
        "cursor_section": cursor_section,
        "cursor_row": cursor_row,
        "calendar": {
            "countries": list(countries),
            "add": [_d(d) for d in add],
            "drop": [_d(d) for d in drop],
        },
    }


# ---- app-level helpers ---------------------------------------------------------
def _render(app) -> str:
    return str(app.query_one("#board").render())


def _cal(app) -> dict:
    return (app._setup_state or {}).get("calendar", {})


def _countries(app) -> list:
    return _cal(app).get("countries", [])


def _add(app) -> list:
    return _cal(app).get("add", [])


def _drop(app) -> list:
    return _cal(app).get("drop", [])


def _require_calendar(app) -> None:
    if "calendar" not in (app._setup_state or {}):
        pytest.skip("the calendar section is not on this tree")


def _cursor(app, section: int, row: int) -> None:
    app._setup_state["cursor_section"] = section
    app._setup_state["cursor_row"] = row


def _notices(app, message: str):
    return [n for n in app._notifications if str(n.message) == message]


async def _open_setup(pilot) -> None:
    await pilot.press("0")
    await pilot.pause()


async def _press(pilot, key: str) -> None:
    await pilot.press(key)
    await pilot.pause()


async def _type_date(pilot, app, row: int, text: str) -> None:
    """`a` on a date-group row, type `text`, submit."""
    from textual.widgets import Input
    _cursor(app, 3, row)
    await _press(pilot, "a")
    for _ in range(10):                  # a pushed screen mounts over more than one idle
        if app.screen.query("#f-text"):
            break
        await pilot.pause()
    inp = app.screen.query_one("#f-text", Input)
    inp.value = text
    await _press(pilot, "enter")


def _line_with(text: str, needle: str) -> str:
    for ln in text.splitlines():
        if needle in ln:
            return ln
    return ""


# =========================================================================== #
# 4.1 the section and its cycle (HLR-5401)
# =========================================================================== #
def test_TC_5501_the_header_names_four_sections(frozen):
    """LLR-5401.1 · TC-5501 — the Setup header names the four sections.  RED on
    base: the header reads `· team · projects · roster` (three sections)."""
    text = _render_setup(_state())
    assert "SETUP" in text
    assert "· team · projects · roster · calendar" in text


def test_TC_5502_the_calendar_section_follows_roster(frozen):
    """LLR-5401.2 · TC-5502 — the `calendar` heading follows the `roster` heading.
    RED on base: there is no `calendar` heading."""
    text = _render_setup(_state())
    assert "\n  roster\n" in text
    assert "\n  calendar\n" in text
    assert text.index("\n  roster\n") < text.index("\n  calendar\n")


async def test_TC_5503_tab_cycles_four_sections(frozen, tmp_path):
    """LLR-5401.3 · TC-5503 — `tab` cycles team → projects → roster → calendar →
    team.  RED on base: the cycle is `% 3`, so calendar is never reached."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        assert app._setup_state["cursor_section"] == 0
        for expected in (1, 2, 3, 0):
            await _press(pilot, "tab")
            assert app._setup_state["cursor_section"] == expected


# =========================================================================== #
# 4.2 the rows (HLR-5402)
# =========================================================================== #
def test_TC_5506_the_working_days_row_is_mon_fri(frozen):
    """LLR-5402.1 · TC-5506 — one row holds both `working days` and `Mon–Fri`.
    RED on base: no such row."""
    text = _render_setup(_state())
    assert any("working days" in ln and "Mon–Fri" in ln
               for ln in text.splitlines())


def test_TC_5507_country_rows_show_names_in_order(frozen):
    """LLR-5402.2 · TC-5507 — one row per offered country, in HOLIDAY_CODES order,
    each by name.  SKIP on base: `COUNTRY_NAMES` does not exist there."""
    ex = _examples()
    dates_mod = importlib.import_module("taskboard.dates")
    names = getattr(dates_mod, "COUNTRY_NAMES", None)
    if names is None:
        pytest.skip("COUNTRY_NAMES is not on this tree")
    assert names == ex["country_names"]          # the five code→name pairs
    assert list(names) == list(ex["country_names"])  # insertion order = HOLIDAY_CODES
    text = _render_setup(_state())
    positions = []
    for name in ex["country_names"].values():
        idxs = [i for i, ln in enumerate(text.splitlines()) if name in ln]
        assert idxs, name
        positions.append(idxs[0])
    assert positions == sorted(positions)         # HOLIDAY_CODES order on screen
    # each country row carries its on/off state token (the state itself is verified
    # by TC-5527 for the default and TC-5511/TC-5536 for the toggles)
    for name, code in zip(ex["country_names"].values(), ex["country_names"]):
        ln = _line_with(text, name)
        on = code in ("MX", "US")
        assert (("on" in ln) if on else ("off" in ln)), (code, ln)


def test_TC_5508_own_days_off_rows_are_mon_d_yyyy(frozen):
    """LLR-5402.3 · TC-5508 — the `own days off` heading, then one row per added
    date written `<Mon D YYYY>` in ascending order.  RED on base: no section."""
    ex = _examples()
    text = _render_setup(_state())
    assert "own days off" in text
    assert ex["fmt_jan_28_2027"] not in text           # nothing added
    text = _render_setup(_state(add=["2027-01-28"]))
    assert "own days off" in text
    assert ex["fmt_jan_28_2027"] in text               # `Jan 28 2027`


def test_TC_5509_not_a_day_off_rows_are_mon_d_yyyy(frozen):
    """LLR-5402.4 · TC-5509 — the `not a day off` heading, then one row per dropped
    date.  RED on base: no section."""
    ex = _examples()
    text = _render_setup(_state(drop=["2027-02-01"]))
    assert "not a day off" in text
    assert ex["fmt_feb_1_2027"] in text                # `Feb 1 2027`


def test_TC_5510_the_dropped_row_tags_the_first_on_country(frozen):
    """LLR-5402.5 · TC-5510 — a dropped national holiday is tagged `(<Country>)`
    with the first on country in HOLIDAY_CODES order, and untagged otherwise.  RED
    on base: no section."""
    ex = _examples()
    text = _render_setup(_state(drop=["2027-02-01", "2027-11-25",
                                      "2027-10-04", "2027-12-25"]))
    assert ex["tag_2027-02-01"]["row"] in text         # `Feb 1 2027 (Mexico)`
    assert ex["tag_2027-11-25"]["row"] in text         # `Nov 25 2027 (United States)`
    assert ex["tag_2027-10-04"]["row"] in text         # `Oct 4 2027` (no tag)
    assert ex["tag_2027-12-25"]["row"] in text         # `Dec 25 2027 (Mexico)` (first)


# =========================================================================== #
# 4.3 `space` and `↵` (HLR-5403)
# =========================================================================== #
async def test_TC_5511_space_flips_a_country(frozen, tmp_path):
    """LLR-5403.1 · TC-5511 — `space` flips a country on/off in the staged state.
    RED on base: `space` on section 3 has no calendar branch, so nothing flips."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        assert _countries(app) == ["MX", "US"]         # the staged default
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")
        assert _countries(app) == ["US"]               # MX off
        await _press(pilot, "space")
        assert set(_countries(app)) == {"MX", "US"}    # MX back on
        _cursor(app, 3, ROW_DE)
        await _press(pilot, "space")
        assert "DE" in _countries(app)                 # DE on


async def test_TC_5512_space_is_inert_off_a_country_row(frozen, tmp_path):
    """LLR-5403.2 · TC-5512 — `space` changes nothing on any non-country row.  RED
    on base: the calendar is not staged, so the default countries are absent."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, ROW_WORKING)
        await _press(pilot, "space")
        assert _countries(app) == ["MX", "US"]         # working days: unchanged
        assert "Mon–Fri" in _render(app)
        _cal(app)["add"].append(JAN_28)                # a date row, then `space`
        _cursor(app, 3, ROW_OWN + 1)
        await _press(pilot, "space")
        assert _add(app) == [JAN_28]                   # the date row keeps its date


async def test_TC_5513_enter_aliases_space_and_add(frozen, tmp_path):
    """LLR-5403.3 · TC-5513 — `↵` acts as `space` on a country row, as `a` on a
    date-group row, and does nothing on `working days` or a date row.  RED on base:
    `↵` on section 3 has no calendar branch."""
    from taskboard.modals import TextPrompt
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "enter")
        assert _countries(app) == ["US"]               # MX flipped off
        _cursor(app, 3, ROW_OWN)
        await _press(pilot, "enter")
        assert isinstance(app.screen, TextPrompt)      # the date prompt opens
        await _press(pilot, "escape")
        _cursor(app, 3, ROW_WORKING)
        await _press(pilot, "enter")
        assert _countries(app) == ["US"]               # working days: nothing
        _cal(app)["add"].append(JAN_28)
        _cursor(app, 3, ROW_OWN + 1)
        await _press(pilot, "enter")
        assert _add(app) == [JAN_28]                   # a date row: nothing


# =========================================================================== #
# 4.4 `a` and `x`, and the typed date (HLR-5404)
# =========================================================================== #
async def test_TC_5516_a_on_a_date_group_opens_a_prompt(frozen, tmp_path):
    """LLR-5404.1 · TC-5516 — `a` on a date group opens the date prompt (its
    submission stages a calendar date, never a roster member).  RED on base: `a` on
    section 3 opens the member-id prompt, so the calendar's add list stays empty."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _add(app) == [JAN_28]                   # own days off
        # one date now sits under `own days off`, so the `not a day off` group is a row lower
        await _type_date(pilot, app, ROW_NOT + len(_add(app)), FEB_1.isoformat())
        assert _drop(app) == [FEB_1]                   # not a day off


async def test_TC_5517_a_valid_date_word_stages_the_date(frozen, tmp_path):
    """LLR-5404.2 · TC-5517 — a valid date word is read with `read_date_word` and
    staged, shown `<Mon D YYYY>`.  RED on base: no calendar section."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, "2027-01-28")
        assert _add(app) == [JAN_28]
        assert ex["fmt_jan_28_2027"] in _render(app)   # `Jan 28 2027`
        # one date now sits under `own days off`, so the `not a day off` group is a row lower
        await _type_date(pilot, app, ROW_NOT + len(_add(app)), "2027-02-01")
        assert _drop(app) == [FEB_1]
        assert ex["tag_2027-02-01"]["row"] in _render(app)  # `Feb 1 2027 (Mexico)`


async def test_TC_5518_cancel_or_empty_stages_nothing(frozen, tmp_path):
    """LLR-5404.3 · TC-5518 — cancelling the prompt, or submitting it empty, stages
    nothing.  SKIP on base: the date prompt does not exist there."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _require_calendar(app)
        _cursor(app, 3, ROW_OWN)
        await _press(pilot, "a")
        await _press(pilot, "escape")                  # cancel
        assert _add(app) == []
        _cursor(app, 3, ROW_OWN)
        await _press(pilot, "a")
        await _press(pilot, "enter")                   # empty -> ""
        assert _add(app) == []


async def test_TC_5519_x_removes_a_date_row(frozen, tmp_path):
    """LLR-5404.4 · TC-5519 — `x` on a date row removes it from its list.  RED on
    base: no calendar section."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _add(app) == [JAN_28]
        _cursor(app, 3, ROW_OWN + 1)
        await _press(pilot, "x")
        assert _add(app) == []
        await _type_date(pilot, app, ROW_NOT, FEB_1.isoformat())
        assert _drop(app) == [FEB_1]
        _cursor(app, 3, ROW_NOT + 1)
        await _press(pilot, "x")
        assert _drop(app) == []


async def test_TC_5520_a_non_date_word_refuses_in_place(frozen, tmp_path):
    """LLR-5404.5 · TC-5520 — a non-date word shows `refusal_notice("date", text)`
    and stages nothing.  RED on base: no date prompt, so no refusal."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, "banana")
        assert _notices(app, ex["refusal_full"])       # the full form
        assert _add(app) == []
        await _type_date(pilot, app, ROW_OWN, "x" * 40)
        assert _notices(app, ex["refusal_short"])      # over-long -> the short form
        assert _add(app) == []


# =========================================================================== #
# 4.5 the limits (HLR-5405)
# =========================================================================== #
async def test_TC_5521_a_full_list_refuses_the_notice(frozen, tmp_path):
    """LLR-5405.1 · TC-5521 — adding to a 366-date list refuses in place and adds
    nothing.  SKIP on base: `_on_setup_date_added` does not exist there."""
    app = _app(_board(tmp_path))
    handler = getattr(app, "_on_setup_date_added", None)
    if handler is None:
        pytest.skip("_on_setup_date_added is not on this tree")
    full = [date(2026, 1, 1) + timedelta(days=i) for i in range(366)]
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        app._setup_state = _state(add=full, cursor_row=ROW_OWN)
        handler("2027-01-01")
        await pilot.pause()                      # the notice is posted to the app loop
        assert _add(app) == full                       # still 366
        assert _notices(app, FULL_LIST_NOTICE)
        app._setup_state = _state(drop=full, cursor_row=ROW_NOT)
        handler("2027-01-01")
        await pilot.pause()                      # the notice is posted to the app loop
        assert _drop(app) == full
        assert len(_notices(app, FULL_LIST_NOTICE)) == 2


async def test_TC_5522_an_already_listed_date_notices_and_changes_nothing(frozen, tmp_path):
    """LLR-5405.2 · TC-5522 — a date already in the list notices
    `Calendar: <Mon D YYYY> is already listed` and changes nothing.  RED on base: no
    calendar section."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _add(app) == [JAN_28]
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _add(app) == [JAN_28]                   # one row remains
        assert _notices(app, ex["already_listed_notice"])


async def test_TC_5523_adding_the_other_lists_date_moves_it(frozen, tmp_path):
    """LLR-5405.3 · TC-5523 — a date added to one list leaves the other, and a
    move into a full list is refused first (both lists unchanged).  SKIP on base:
    `_on_setup_date_added` does not exist there."""
    app = _app(_board(tmp_path))
    handler = getattr(app, "_on_setup_date_added", None)
    if handler is None:
        pytest.skip("_on_setup_date_added is not on this tree")
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        app._setup_state = _state(drop=[FEB_1], cursor_row=ROW_OWN)
        handler("2027-02-01")
        await pilot.pause()                      # the notice is posted to the app loop
        assert _add(app) == [FEB_1]                    # moved out of `not a day off`
        assert _drop(app) == []
        full = [date(2026, 1, 1) + timedelta(days=i) for i in range(366)]
        app._setup_state = _state(add=full, drop=[FEB_1], cursor_row=ROW_OWN)
        handler("2027-02-01")
        await pilot.pause()                      # the notice is posted to the app loop
        assert _notices(app, FULL_LIST_NOTICE)         # the refusal comes first
        assert _add(app) == full                       # both lists unchanged
        assert _drop(app) == [FEB_1]


# =========================================================================== #
# 4.6 staging and save (HLR-5406)
# =========================================================================== #
async def test_TC_5526_edits_stage_until_save(frozen, tmp_path):
    """LLR-5406.1 · TC-5526 — edits land on the staged copy only, and reach
    `board.settings` on `ctrl+s`.  RED on base: the staged calendar never changes."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        before = dict(app.board.settings.get("calendar", {}))
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")                   # MX off
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _countries(app) == ["US"]               # staged changed
        assert _add(app) == [JAN_28]
        assert app.board.settings["calendar"] == before  # the board is untouched
        await _press(pilot, "ctrl+s")
        assert app.board.settings["calendar"]["countries"] == ["US"]
        assert app.board.settings["calendar"]["add"] == [JAN_28.isoformat()]


def test_TC_5527_no_calendar_stages_the_default(frozen):
    """LLR-5406.2 · TC-5527 — a board with no `calendar` stages the default: MX and
    US on, nothing added or dropped.  SKIP on base: `staged_calendar` does not
    exist there."""
    models = importlib.import_module("taskboard.models")
    staged = getattr(models, "staged_calendar", None)
    if staged is None:
        pytest.skip("staged_calendar is not on this tree")
    b = Board([], [], Path("/tmp/layer0.json"), settings={})
    assert staged(b) == (("MX", "US"), (), ())


def test_TC_5528_a_hostile_calendar_entry_stages_leniently(frozen):
    """LLR-5406.3 · TC-5528 — a hostile `calendar` entry stages leniently: a
    non-dict reads as the default, only valid codes/ISO dates are kept (in
    HOLIDAY_CODES order), at most 366 dates.  SKIP on base: `staged_calendar` does
    not exist there."""
    models = importlib.import_module("taskboard.models")
    staged = getattr(models, "staged_calendar", None)
    if staged is None:
        pytest.skip("staged_calendar is not on this tree")

    def b_with(setting) -> Board:
        return Board([], [], Path("/tmp/layer0.json"), settings=setting)

    assert staged(b_with({"calendar": 7})) == (("MX", "US"), (), ())     # non-dict
    assert staged(b_with({"calendar": {"countries": "MX"}})) == (("MX", "US"), (), ())
    assert staged(b_with({"calendar": {"countries": ["XX", "US", "MX", "US"]}})) \
        == (("MX", "US"), (), ())
    assert staged(b_with({"calendar": {"countries": ["US", "MX"]}})) == (("MX", "US"), (), ())
    assert staged(b_with({"calendar": {"add": ["banana", "2027-01-28", 123]}})) \
        == (("MX", "US"), (JAN_28,), ())


def test_TC_5529_save_writes_the_calendar_entry(frozen):
    """LLR-5406.4 · TC-5529 — `calendar_setting` writes weekend `[5, 6]`, on codes
    in HOLIDAY_CODES order, sorted de-duplicated ISO dates (each `[]` when empty),
    keeps every other key (including `counters`) and reads a non-dict old as `{}`.
    SKIP on base: `calendar_setting` does not exist there."""
    ex = _examples()
    models = importlib.import_module("taskboard.models")
    setting = getattr(models, "calendar_setting", None)
    if setting is None:
        pytest.skip("calendar_setting is not on this tree")

    assert setting({}, ("US", "DE"), (JAN_28, JAN_27), (FEB_1,)) == ex["save_example"]
    assert setting({}, ("US", "CZ", "DE"), (), ())["countries"] == ["US", "DE", "CZ"]
    assert setting({}, ("MX", "US"), (), ()) == ex["save_example_empty"]
    assert setting({"weekend": [5, 6], "countries": ["MX"], "note": "x"},
                   ("MX", "US"), (), ())["note"] == "x"
    assert setting({"weekend": [5, 6], "countries": ["MX"], "counters": "workdays"},
                   ("MX", "US"), (), ())["counters"] == "workdays"
    assert setting(7, ("MX", "US"), (), ()) == ex["save_example_empty"]


async def test_TC_5530_esc_discards_and_writes_nothing(frozen, tmp_path):
    """LLR-5406.5 · TC-5530 — `esc` discards the staged calendar edits and leaves
    the board file byte-identical.  RED on base: the edits are never staged, so the
    save arm cannot reflect them."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        before = app.board.path.read_bytes()
        await _open_setup(pilot)
        before_calendar = dict(app.board.settings.get("calendar", {}))
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")
        await _type_date(pilot, app, ROW_OWN, JAN_28.isoformat())
        assert _countries(app) == ["US"]               # staged (RED on base)
        await _press(pilot, "escape")
        assert app.board.settings.get("calendar", {}) == before_calendar
        assert app.board.path.read_bytes() == before   # the file is byte-identical


# =========================================================================== #
# 4.7 the preview (HLR-5407)
# =========================================================================== #
def _preview(ex, key: str) -> str:
    return "next off: " + " · ".join(ex[key])


def test_TC_5531_the_preview_lists_the_next_five_non_weekend_days_off(frozen):
    """LLR-5407.1 · TC-5531 — the preview lists the next five non-weekend days off.
    RED on base: no preview."""
    ex = _examples()
    text = _render_setup(_state())
    assert _preview(ex, "next_off_default") in text


def test_TC_5532_the_preview_reads_the_staged_state(frozen):
    """LLR-5407.2 · TC-5532 — the preview reads the staged calendar, so a staged
    change (MX only) shows before save.  RED on base: no preview."""
    ex = _examples()
    text = _render_setup(_state(countries=("MX",)))
    assert _preview(ex, "next_off_mx") in text


def test_TC_5533_the_empty_preview_reads_none(frozen):
    """LLR-5407.3 · TC-5533 — with no non-weekend day off, the preview reads
    `next off: none`.  RED on base: no preview."""
    ex = _examples()
    text = _render_setup(_state(countries=()))
    assert ex["next_off_none"] in text


async def test_TC_5534_the_preview_is_not_selectable(frozen, tmp_path):
    """LLR-5407.4 · TC-5534 — the preview is a plain, non-selectable line: the
    cursor has exactly 9 rows on the default board and never lands on the preview;
    the counters place reads `counters   calendar days`.  RED on base: section 3 is
    not the calendar."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        _cursor(app, 3, 0)                       # the calendar section
        section, row, max_rows = app._setup_cursor_item()
        assert section == "calendar"
        assert max_rows == 9
        assert "counters" in _render(app) and "calendar days" in _render(app)
        preview_line = _line_with(_render(app), "next off:")
        assert preview_line and not preview_line.startswith(">")


def test_TC_5535_a_sparse_calendar_lists_fewer_than_five(frozen):
    """LLR-5407.5 · TC-5535 — fewer than five days off lists exactly those.  RED on
    base: no preview."""
    ex = _examples()
    text = _render_setup(_state(countries=(), add=["2027-03-04"]))
    # the WHOLE preview line, so padding it with filler dates turns this RED (mutant NC-5407.5
    # survived a substring check in the first battery)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("next off:")]
    assert lines == [_preview(ex, "next_off_fewer")], lines


# =========================================================================== #
# 4.8 no country on; names vs codes (HLR-5408)
# =========================================================================== #
async def test_TC_5536_all_countries_off_is_allowed(frozen, tmp_path):
    """LLR-5408.1 · TC-5536 — every country off is allowed: all five rows `off`,
    nothing else warns.  RED on base: the calendar is never staged."""
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40), notifications=True) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        assert _countries(app) == ["MX", "US"]         # the staged default
        before = len(app._notifications)
        _cursor(app, 3, ROW_MX)
        await _press(pilot, "space")
        _cursor(app, 3, ROW_US)
        await _press(pilot, "space")
        assert _countries(app) == []                   # all off, not refused
        assert len(app._notifications) == before       # nothing else warns


async def test_TC_5537_names_on_screen_codes_in_the_file(frozen, tmp_path):
    """LLR-5408.2 · TC-5537 — names on screen, codes in the file.  RED on base: no
    calendar section renders the names."""
    ex = _examples()
    app = _app(_board(tmp_path))
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        text = _render(app)
        assert "Mexico" in text and "United States" in text     # names, not codes
        await _press(pilot, "ctrl+s")
    raw = json.loads(app.board.path.read_text(encoding="utf-8"))
    saved = raw["settings"]["calendar"]
    assert saved["countries"] == ["MX", "US"]                   # codes in the file
    assert "Mexico" not in json.dumps(saved)
    assert set(saved["countries"]) <= set(ex["country_names"])  # every code is a code


# =========================================================================== #
# LLR-5409.1 (E5, the conductor's finding at the owner's half-split size): the
# Setup view follows its cursor when it is taller than the screen
# =========================================================================== #
def test_TC_5538_the_setup_view_follows_the_cursor_when_taller_than_the_screen(frozen):
    """LLR-5409.1 · TC-5538 — at the owner's half split (194x29) the calendar
    section's lower rows fell below the screen: the counters row and the preview
    were unreachable to the eye.  With a height, the view keeps the header and the
    key line and shows a window of rows that holds the cursor's row.  RED before
    the fix: every line is drawn, so the frame is taller than the height."""
    height = 20
    state = _state(add=["2027-01-28"], drop=["2027-02-01"], cursor_section=3,
                   cursor_row=10)                       # the counters row (I-C1-4)
    views = importlib.import_module("taskboard.views")
    lines = views.render_setup(state, SimpleNamespace(label=None), width=194,
                               height=height).plain.split("\n")
    assert len(lines) <= height, len(lines)
    assert lines[0].startswith("SETUP"), lines[0]
    assert "ctrl+s" in lines[-1], lines[-1]
    cursor = [ln for ln in lines if ln.startswith("> ")]
    assert len(cursor) == 1 and "counters" in cursor[0], cursor
    # the top of the screen still shows where the view is: a "more" marker above
    assert any("more" in ln for ln in lines[3:6]), lines[3:6]


async def test_AT_5406_the_counters_row_is_on_screen_at_194x29(frozen, tmp_path):
    """AT-5406 (LLR-5409.1): real keys at the owner's half-split size — `0`, three
    `tab`s, then `down` to the counters row: the row and its cursor are on screen."""
    # four own dates and two not-a-day-off dates: the calendar section is then taller
    # than a 29-row screen, as on the board the capture found it on (with the bare
    # default board the section happens to fit, and the test could not fail)
    cal = {"weekend": [5, 6], "countries": ["MX", "US"],
           "add": ["2027-01-28", "2027-02-11", "2027-03-04", "2027-04-08"],
           "drop": ["2027-02-01", "2027-11-25"]}
    app = _app(_board(tmp_path, calendar=cal))
    async with app.run_test(size=(194, 29)) as pilot:
        await pilot.pause()
        await _open_setup(pilot)
        for k in ["tab", "tab", "tab"] + ["down"] * 14:
            await _press(pilot, k)
        section, row, mx = app._setup_cursor_item()
        assert (section, row) == ("calendar", mx - 1), (section, row, mx)   # the last row: counters
        # what the TERMINAL paints (the exported screen), not the widget's whole
        # text: `#board`'s render holds every line whether or not it fits
        import html, re
        painted = html.unescape(" ".join(re.findall(r">([^<]*)</text>",
                                                    app.export_screenshot())))
        painted = painted.replace("\xa0", " ")      # the SVG writes spaces as NBSP
        assert "counters" in painted, painted[-600:]
        assert "next off" in painted, painted[-600:]
