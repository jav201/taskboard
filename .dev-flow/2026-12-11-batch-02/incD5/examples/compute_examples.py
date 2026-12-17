"""Compute the typed-date-echo examples quoted in incD5/01-requirements.md.

incD5 (US-5505) is the calendar batch's incC4, mock A, amended by R-E1-48: a
date field cannot paint a border subtitle on every surface (the task dialog's
fields are one row, no border), so the echo goes in the DIALOG'S KEY LINE while
a date field has focus — `start → Fri Dec 18`, ` · off` on a day that is not a
working day of the dialog's calendar, `due → not a date` for an unreadable word,
and `due: fri · +3d · jan 11 · eom · YYYY-MM-DD` for an empty field. The keys
come back when the field loses focus (R-E1-48). R-E1-49 makes the calendar the
dialog's current choices; R-E1-50 fixes the tones (`mut`, `soon`, `over`).

Nothing here is a re-implementation: the words are read with the shipped
`taskboard.dates.read_date_word`, the working day with the shipped
`taskboard.models.project_calendar` / `board_calendar` (weekend {5, 6} plus the
national holidays of the kept countries, `holidays` package, observed days
included), and the `over` tone is read from `taskboard.views.HEX`. TODAY is the
frozen 2026-12-11 (a Friday), the requirements' fixed today.

`HOME` is forced to a temporary folder before `taskboard` is imported, and
`taskboard.models.date` is frozen to TODAY (the year `project_calendar` and
`board_calendar` thread to the holiday window), so no run can read or write the
operator's real home or boards.

Run with the project interpreter from the increment folder, with the repository on
`PYTHONPATH` (the script overrides `HOME` itself, before the import):

    /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py \
        > examples/examples.json
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

HOME = tempfile.mkdtemp(prefix="incd5-examples-home-")
os.environ["HOME"] = HOME

from taskboard import models                                    # noqa: E402
from taskboard.dates import (DateWordError, HOLIDAY_CODES,       # noqa: E402
                            _MONTHS, _WEEKDAYS, read_date_word,
                            refusal_notice)
from taskboard.models import (Board, Project, Task, board_calendar, project_calendar,  # noqa: E402
                             _country_calendar)
from taskboard.views import HEX                                 # noqa: E402
from rich.cells import cell_len                                  # noqa: E402

TODAY = date(2026, 12, 11)          # a Friday


class _Today(date):
    """The frozen today, for every `date.today()` in `taskboard.models`."""

    @classmethod
    def today(cls):
        return TODAY


models.date = _Today                # the house seam the tests freeze


def fmt(d: date) -> str:
    """`<Day Mon D>`: the three-letter weekday, the three-letter month, the day
    without a leading zero — `Fri Dec 18` (R-E1-19).  The names come from the
    fixed DAY3/MON3 tables, not `strftime`, so LC_TIME cannot move them
    (E3-incD5-4); `date` is the same shipped table order (`dates.py`)."""
    return f"{DAY3[d.weekday()]} {MON3[d.month - 1]} {d.day}"


# the fixed three-letter English names: the shipped `dates._WEEKDAYS`/`_MONTHS`
# shortened, so the oracle and `date_echo` share one spelling (E3-incD5-4)
DAY3 = tuple(name[:3].title() for name in _WEEKDAYS)
MON3 = tuple(name[:3].title() for name in _MONTHS)


def echo(d: date | None, cal) -> str | None:
    """The field's echo: None for an empty field, `not a date` for an
    unreadable one, `<Day Mon D>` plus ` · off` on a non-working day."""
    if d is None:
        return None
    return fmt(d) + (" · off" if not cal.is_workday(d) else "")


# --- the key line (R-E1-48) -------------------------------------------------
DATE_EXAMPLES = "fri · +3d · jan 11"      # the date field's own examples
DATE_FORMS = " · eom · YYYY-MM-DD"        # the forms the key line adds
FIELD_LABELS = {"start": "start", "due": "due"}   # the placeholders: the fields' names


def echo_line(field: str, word: str, cal) -> str:
    """The dialog's key line while `field` has focus (R-E1-48): `<field> → <Day
    Mon D>` (plus ` · off`), `<field> → not a date`, or the examples for an
    empty field — `<field>: fri · +3d · jan 11 · eom · YYYY-MM-DD`."""
    label = FIELD_LABELS[field]
    try:
        day = read_date_word(word, TODAY)
    except DateWordError:
        return f"{label} → not a date"
    if day is None:
        return f"{label}: {DATE_EXAMPLES}{DATE_FORMS}"
    return f"{label} → {fmt(day)}" + (" · off" if not cal.is_workday(day) else "")


# --- the boards whose calendars the examples are read against ----------------
def board(settings: dict | None = None, projects=None) -> Board:
    p = Project("Plat", "sky")
    t = Task("A task", p.id, "Doing")
    return Board(projects if projects is not None else [p], [t],
                 Path(HOME) / "board.json", settings or {})


DEFAULT_BOARD = board()                                    # MX + US (the default)
MX_BOARD = board({"calendar": {"countries": ["MX"]}})      # MX only
NO_COUNTRY_BOARD = board({"calendar": {"countries": []}})  # weekend only
IN_PROJECT = Project("Build API", "sky")
IN_PROJECT.extra["country"] = "IN"
IN_BOARD = board(projects=[IN_PROJECT])                    # a project whose country is IN

CTX = {
    "board": board_calendar(DEFAULT_BOARD),
    "mx": board_calendar(MX_BOARD),
    "none": board_calendar(NO_COUNTRY_BOARD),
    "in": project_calendar(IN_BOARD, IN_PROJECT.id),
    # R-E1-49: a `Team` country chosen in the dialog reads THAT country's own
    # calendar (`_country_calendar`, the seat `task_calendar` uses) — not a board's
    "mxcountry": _country_calendar("MX", TODAY.year),
}

WORDS = ("fri", "sat", "sun", "+3d", "+2w", "jan 11", "jan 18", "jan 26", "feb 5",
         "dec 25", "jan 1", "eom", "today", "tomorrow", "2026-12-28", "2026-12-25")

# the hostile texts the requirements hand to a field (E3-incD5-8): the shipped
# reader refuses each before any form is matched, so the expected key line is
# `not a date` — read from the oracle, never typed by hand
HOSTILE_TEXTS = ("\x07banana", "drei\u00dfig", "x" * 4000)

out: dict = {
    "holidays_version": None,
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "echo_sep": " · off",
    "not_a_date": "not a date",
    "over_tone": HEX["over"],
    "placeholder": "fri · +3d · jan 11",
    "calendars": {},
    "echo": {},
}

try:
    import holidays
    out["holidays_version"] = holidays.__version__
except Exception as exc:            # pragma: no cover - the wheel is present
    out["holidays_version"] = f"unavailable: {exc}"

# the five codes' 2027 holidays, for the reader's reference (not a threshold)
out["holiday_codes"] = list(HOLIDAY_CODES)

out["calendars"]["board"] = "default board: MX + US on"
out["calendars"]["mx"] = "a board with MX only on"
out["calendars"]["none"] = "a board with no country on (the weekend only)"
out["calendars"]["in"] = "a project whose own country is IN (a project dialog's calendar)"

for word in WORDS:
    row: dict = {}
    try:
        day = read_date_word(word, TODAY)
    except DateWordError:
        day = "not a date word"
    for name, cal in CTX.items():
        if isinstance(day, date):
            row[name] = {"iso": day.isoformat(), "weekday": day.strftime("%A"),
                         "text": echo(day, cal)}
        else:
            row[name] = {"iso": None, "weekday": None, "text": echo(None, cal)}
    out["echo"][word] = row

# the empty field and the unreadable word, as the requirements state them
out["echo"][""] = {"board": {"iso": None, "weekday": None, "text": None},
                   "mx": {"iso": None, "weekday": None, "text": None},
                   "none": {"iso": None, "weekday": None, "text": None},
                   "in": {"iso": None, "weekday": None, "text": None}}
for bad in ("banana", "fr", "f", "frix", "[red]x[/red]", "[LINK=http://e]x") + HOSTILE_TEXTS:
    out["echo"][bad] = {name: {"iso": None, "weekday": None, "text": "not a date"}
                        for name in CTX}

# --- the key line, while a date field has focus (R-E1-48) --------------------
out["mut_tone"] = HEX["mut"]
out["soon_tone"] = HEX["soon"]
out["arrow"] = " → "
out["date_examples"] = f"{DATE_EXAMPLES}{DATE_FORMS}"
out["placeholders"] = dict(FIELD_LABELS)
out["line"] = {}
for field in ("start", "due"):
    out["line"][field] = {}
    for word in WORDS + ("banana", "f", "fr", "frix", "[red]x[/red]",
                         "[LINK=http://e]x", "") + HOSTILE_TEXTS:
        out["line"][field][word] = {name: echo_line(field, word, cal)
                                    for name, cal in CTX.items()}

# R-E1-49: the task dialog's chain — the `Team` country, else the selected
# project's calendar, else the board's; the project dialog's — the `Team`
# country, else the board's.
IN_ON_DEFAULT = board(projects=[IN_PROJECT])       # the default board, project IN
CHAIN = {
    "team_board_no_project": board_calendar(DEFAULT_BOARD),
    "team_board_project_in": project_calendar(IN_ON_DEFAULT, IN_PROJECT.id),
    "team_in": _country_calendar("IN", TODAY.year),
    "team_mx": _country_calendar("MX", TODAY.year),
}
out["task_chain"] = {name: {word: echo_line("start", word, cal)
                            for word in ("jan 18", "jan 26", "jan 1")}
                     for name, cal in CHAIN.items()}

# the longest line the key line has to hold (the task dialog's is `width - 2`
# = 78 cells at 80 columns; the project dialog's `MODAL_KEYS_W` is 54)
out["widths"] = {
    "examples_start": cell_len(echo_line("start", "", CTX["board"])),
    "examples_due": cell_len(echo_line("due", "", CTX["board"])),
    "max_echo": max(cell_len(echo_line(field, word, CTX["board"]))
                    for field in ("start", "due") for word in WORDS),
}

# --- the texts the requirements hand to the field, and their notices ---------
HOSTILE = {
    "control": "\x07banana",
    "long": "x" * 4000,
    "markup": "[LINK=http://e]x",
    "non_ascii": "drei\u00dfig",
}
out["hostile"] = HOSTILE
out["notices"] = {}
for field in ("start", "due"):
    out["notices"][field] = {
        "banana": refusal_notice(field, "banana"),
        **{name: refusal_notice(field, text) for name, text in HOSTILE.items()},
    }

# the two weekend days after today (the NC "ignore the weekend" would show these
# with no suffix)
out["weekend_after_today"] = [fmt(TODAY + timedelta(days=1)),
                              fmt(TODAY + timedelta(days=2))]

print(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=False))
print(f"# HOME used: {HOME}", file=sys.stderr)
