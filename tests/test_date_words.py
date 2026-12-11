"""Layer-0 tests over the pure `taskboard.dates` module (incB2 — date words with refusal).

HLR-5111 · LLR-5111.1–5111.9 · TC-5221..5229 (reading), and HLR-5112's pure arms
LLR-5112.1–5112.5, 5112.8 · TC-5241..5245, TC-5248 (`DateWordError` and `refusal_notice`).
The dialog arms of TC-5241/TC-5242 and the focus-only TC-5246/TC-5247 live in
`tests/test_date_words_dialogs.py`.

Every expected value is loaded from `incB2/examples/examples.json` — never retyped. The module is
reached lazily (`importlib.import_module` inside each test body) so this file COLLECTS on base,
where `taskboard.dates` does not exist; there each test SKIPs, because an import error proves
nothing about the behaviour.
"""
from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB2"
                  / "examples" / "examples.json")

_TODAY = "2026-12-09"          # the requirements' fixed TODAY, a key of examples.json
_NOTICE_FORMS = "fri, +3d, +2w, jan 11, eom or YYYY-MM-DD"


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


def _expected(today_key: str, text: str):
    """The committed expected value: an ISO string, `None`, or the literal `REFUSED`."""
    return _examples()[today_key][text]


def _today(today_key: str) -> date:
    return date.fromisoformat(today_key)


def _module():
    """Reach `taskboard.dates` lazily; on base the module is missing, so skip."""
    try:
        return importlib.import_module("taskboard.dates")
    except ModuleNotFoundError as exc:
        pytest.skip(f"taskboard.dates is not built on this tree (base): {exc}")


def _notice(field: str, text: str | None = None) -> str:
    """The pinned refusal notice: full when `text` is given, short otherwise."""
    body = f' "{text}"' if text is not None else ""
    return f"Not a date: {field}{body} — use {_NOTICE_FORMS}"


def _assert_reads(today_key: str, text: str) -> None:
    dates = _module()
    got = dates.read_date_word(text, _today(today_key))
    want = _expected(today_key, text)
    assert got is not None, f"{text!r} (today {today_key}) read as None, want {want!r}"
    assert got.isoformat() == want, f"{text!r} (today {today_key}) read as {got}, want {want!r}"


def _assert_refused(today_key: str, text: str) -> None:
    dates = _module()
    with pytest.raises(dates.DateWordError):
        dates.read_date_word(text, _today(today_key))


def _assert_none(today_key: str, text: str) -> None:
    dates = _module()
    assert dates.read_date_word(text, _today(today_key)) is None, f"{text!r} must read as None"


# --------------------------------------------------------------------------- #
# HLR-5111 — reading (TC-5221..5229)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("text", ["2026-01-31", "2028-02-29"])
def test_TC_5221_iso_dates_read_as_themselves(text):
    """LLR-5111.1: an ISO date within the bound reads as that date."""
    _assert_reads(_TODAY, text)


@pytest.mark.parametrize("text", ["fri", "friday", "wed", "MON"])
def test_TC_5222_weekday_words_read_the_next_weekday(text):
    """LLR-5111.2: a weekday word reads the first such weekday after today, never today."""
    _assert_reads(_TODAY, text)


@pytest.mark.parametrize("text", ["+3d", "+1000d"])
def test_TC_5223_plus_N_d_reads_N_days_after(text):
    """LLR-5111.3: `+<N>d` reads N days after today."""
    _assert_reads(_TODAY, text)


@pytest.mark.parametrize("text", ["+2w", "+1W", "+999w"])
def test_TC_5224_plus_N_w_reads_seven_N_days_after(text):
    """LLR-5111.4: `+<N>w` reads 7×N days after today."""
    _assert_reads(_TODAY, text)


@pytest.mark.parametrize("today_key, text", [
    (_TODAY, "jan 11"),
    (_TODAY, "11 jan"),
    (_TODAY, "January 11"),
    (_TODAY, "Jan  11"),
    (_TODAY, "dec 9"),
    (_TODAY, "dec 1"),
    ("2027-12-01", "feb 29"),
])
def test_TC_5225_month_day_reads_next_on_or_after(today_key, text):
    """LLR-5111.5: `<month> <D>` reads the next such day on or after today, its year settled
    before the day is checked."""
    _assert_reads(today_key, text)


@pytest.mark.parametrize("today_key, text", [(_TODAY, "eom"), ("2027-02-10", "eom")])
def test_TC_5226_eom_reads_the_last_day_of_the_month(today_key, text):
    """LLR-5111.6: `eom` reads the last day of today's month."""
    _assert_reads(today_key, text)


@pytest.mark.parametrize("text", ["", "   "])
def test_TC_5227_empty_and_spaces_read_None(text):
    """LLR-5111.7: an empty or spaces-only field reads no date."""
    _assert_none(_TODAY, text)


@pytest.mark.parametrize("text", ["  FRI ", "Eom", "Jan  11"])
def test_TC_5228_case_and_spaces_are_normalised(text):
    """LLR-5111.8: case, end spaces and inner-space runs do not change the reading."""
    _assert_reads(_TODAY, text)


@pytest.mark.parametrize("text", ["today", "tomorrow"])
def test_TC_5229_today_and_tomorrow_read_today_and_after(text):
    """LLR-5111.9: `today` reads today, `tomorrow` the day after."""
    _assert_reads(_TODAY, text)


# --------------------------------------------------------------------------- #
# HLR-5112 — refusal, the pure arms (TC-5241..5245, TC-5248)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("text", ["junk", "+3", "-3d", "2026-1-31", "jan", "+10000d",
                                  "next fri", "sept 3"])
def test_TC_5241_not_a_date_word_raises_DateWordError(text):
    """LLR-5112.1: a non-empty text that is not a date word raises `DateWordError`."""
    _assert_refused(_TODAY, text)


def test_TC_5242_refusal_notice_holds_field_and_text():
    """LLR-5112.2: `refusal_notice` is the exact full notice, the text verbatim, never markup."""
    dates = _module()
    assert dates.refusal_notice("due", "junk") == _notice("due", "junk")
    got = dates.refusal_notice("due", "[red]x[/red]")
    assert got == _notice("due", "[red]x[/red]")
    assert "[red]x[/red]" in got          # the markup-looking text stays literal


def test_TC_5243_long_or_control_text_gets_the_short_notice():
    """LLR-5112.3: a text over 32 characters, or one holding a control character, gets the
    short notice; the control character is never echoed."""
    dates = _module()
    assert dates.refusal_notice("due", "x" * 33) == _notice("due")
    got = dates.refusal_notice("due", "ab\x1b[2Jcd")
    assert got == _notice("due")
    assert "\x1b" not in got


@pytest.mark.parametrize("today_key, text", [
    (_TODAY, "2026-02-30"),
    (_TODAY, "feb 30"),
    (_TODAY, "apr 31"),
    (_TODAY, "jan 0"),
    (_TODAY, "2026-13-01"),
    (_TODAY, "feb 29"),
    ("2027-02-10", "feb 29"),
])
def test_TC_5244_nonexistent_calendar_days_raise(today_key, text):
    """LLR-5112.4: a text with a date word's shape but a day that does not exist raises."""
    _assert_refused(today_key, text)


def _non_printable_texts() -> list[str]:
    """The TC-5245 texts, taken from the committed examples by shape, never retyped: the
    `REFUSED` texts that hold a character outside printable ASCII."""
    return [text for text, want in _examples()[_TODAY].items()
            if want == "REFUSED" and any(not (" " <= ch <= "~") for ch in text)]


@pytest.mark.parametrize("text", _non_printable_texts())
def test_TC_5245_non_printable_ascii_raises(text):
    """LLR-5112.5: a text holding a character outside printable ASCII raises."""
    _assert_refused(_TODAY, text)


@pytest.mark.parametrize("text", ["+9999d", "+1046w", "2050-01-01", "2000-01-01"])
def test_TC_5248_beyond_the_20_year_bound_raises(text):
    """LLR-5112.8: a date word more than the 20-year bound from today raises."""
    _assert_refused(_TODAY, text)


def test_TC_5248_plus999w_at_the_year_9999_raises_DateWordError_never_OverflowError():
    """LLR-5112.8 (overflow arm): `read_date_word("+999w", date(9999, 1, 1))` raises
    `DateWordError`, never `OverflowError` (R-E3-5)."""
    dates = _module()
    today = date(9999, 1, 1)             # the requirement's own input today, not an expected date
    with pytest.raises(dates.DateWordError):
        dates.read_date_word("+999w", today)
