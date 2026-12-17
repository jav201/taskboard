"""Compute the quick-add examples quoted in incS2/01-requirements.md.

Mirrors the incS2 add-strip rules (US-5652 / HLR-5661..5669):

* the line is one line: the text before the first CR, LF or CRLF, cleaned with
  the shipped `models.strip_controls`, whitespace runs collapsed to one space,
  cut to the first STRIP_MAX_CHARS (2000) characters;
* only the last whitespace-separated word is a date-word candidate, and only
  when there is at least one word before it; the candidate is read with the
  shipped `dates.read_date_word(word, today)` and nothing else; a
  `dates.DateWordError` leaves the word in the title and gives no due; a line
  that is one date word is the title, with no due;
* the echo is `new task <title>` or `new task <title> · due <Mon D>`, with
  `<Mon D>` built from the shipped `views.GRID_MONTHS` (never `strftime("%b")`)
  and `<Mon D>` of the resolved date; an empty line echoes the prompt text;
* the outcome is `Added <title>` or `Added <title> · due <Mon D>`;
* `⇥` prefills TaskModal with the parsed title and the ISO due date
  (`YYYY-MM-DD`), empty when there is no due;
* the created task's defaults are read from the shipped `models.Task` and
  `models.DEFAULT_PHASES`.

TODAY is the frozen Friday 2026-12-11. Every date, label, echo, outcome,
prefill, cut length and key hint here is computed, never typed by hand. The
title cleaner, the date reader, the month table, the key-line builder and the
Task defaults come from the shipped modules — nothing under `taskboard/` is
edited. Run from the repository root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-02/incS2/examples/compute_examples.py`
(the paths are resolved from this file). HOME is forced to a throwaway folder
before any `taskboard` import; no clipboard, no network, no git.
"""
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp(prefix="incs2-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from taskboard import dates, views                        # noqa: E402
from taskboard.keymap import key_line                     # noqa: E402
from taskboard.models import (DEFAULT_PHASES, Task, strip_controls)  # noqa: E402

TODAY = date(2026, 12, 11)                 # a Friday (the frozen TODAY)
STRIP_MAX_CHARS = 2000                     # proposed shared strip cap
assert TODAY.weekday() == 4, "TODAY must be a Friday"

PLACEHOLDER = "Call the printer fri"
EMPTY_ECHO = "a title, then a date word if wanted"
EMPTY_REFUSAL = "Nothing added: the line has no title."


def mon_d(d: date) -> str:
    """`<Mon D>`: the app's locale-free month table and the day."""
    return f"{views.GRID_MONTHS[d.month - 1]} {d.day}"


def clean_line(text: str) -> str:
    """The one-line rule: first line only, controls removed (`strip_controls`),
    whitespace runs collapsed, outer whitespace stripped, cut to the cap."""
    first = re.split(r"\r\n|\r|\n", text, maxsplit=1)[0]
    first = strip_controls(first)
    first = " ".join(first.split())
    return first[:STRIP_MAX_CHARS]


def read_add_line(text: str, today: date) -> tuple[str, str, date | None]:
    """(cleaned line, title, due) for an add-strip line."""
    cleaned = clean_line(text)
    if not cleaned:
        return cleaned, "", None
    words = cleaned.split()
    if len(words) >= 2:
        try:
            due = dates.read_date_word(words[-1], today)
        except dates.DateWordError:
            due = None
        if due is not None:
            return cleaned, " ".join(words[:-1]), due
    return cleaned, " ".join(words), None


def echo_for(text: str, today: date) -> dict:
    cleaned, title, due = read_add_line(text, today)
    if not title:
        return {"raw": text, "cleaned": cleaned, "title": "", "due": None,
                "due_label": None, "echo": EMPTY_ECHO, "ok": False,
                "outcome": None, "prefill_due": ""}
    due_iso = due.isoformat() if due else None
    due_label = mon_d(due) if due else None
    echo = f"new task {title}" + (f" · due {due_label}" if due else "")
    outcome = f"Added {title}" + (f" · due {due_label}" if due else "")
    return {"raw": text, "cleaned": cleaned, "title": title, "due": due_iso,
            "due_label": due_label, "echo": echo, "ok": True,
            "outcome": outcome, "prefill_due": due_iso or ""}


def case(text: str) -> dict:
    return echo_for(text, TODAY)


o: dict = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "strip_max_chars": STRIP_MAX_CHARS,
    "placeholder": PLACEHOLDER,
    "empty_echo": EMPTY_ECHO,
    "empty_refusal": EMPTY_REFUSAL,
    "key_hint": key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")]).plain,
    "task_defaults": {
        "project_id": Task("x").project_id,
        "phase": DEFAULT_PHASES[0],
        "priority": Task("x").priority,
        "start_date": Task("x").start_date,
        "notes": Task("x").notes,
        "urls": Task("x").urls,
        "images": Task("x").images,
        "archived": Task("x").archived,
        "pinned": Task("x").pinned,
        "blocked": Task("x").blocked,
        "milestone": Task("x").milestone,
        "show_in_present": Task("x").show_in_present,
    },
}

# every single trailing token the requirements use, resolved with the shipped
# date-word reader (and asserted to be one token)
trailing_words = ("fri", "mon", "today", "tomorrow", "+3d", "+2w", "eom",
                  "2026-12-18", "2027-01-05")
o["trailing_word"] = {}
for word in trailing_words:
    assert len(word.split()) == 1
    d = dates.read_date_word(word, TODAY)
    assert d is not None
    o["trailing_word"][word] = {"due": d.isoformat(), "due_label": mon_d(d)}

o["date_label"] = {iso: mon_d(date.fromisoformat(iso))
                   for iso in ("2026-12-12", "2026-12-14", "2026-12-18",
                               "2026-12-25", "2026-12-31", "2027-01-05")}

# the normal parse/echo cases the LLRs cite
normal_lines = (
    "Call the printer",
    "Call   the  printer",
    "Call the printer fri",
    "Call the printer mon",
    "Call the printer tomorrow",
    "Call the printer +3d",
    "Call the printer +2w",
    "Call the printer eom",
    "Call the printer 2027-01-05",
    "Call the printer ASAP",
    "Call the printer 5",
    "Call the printer 3d",
    "Call the printer jan 11",
    "fri",
    "2026-12-18",
    "+3d",
    "fri call the printer",
    "Call fri the printer",
    "Llamar a Lucía",
    "Comprar 🎂",
    "Llamar a Lucía mañana",
    "aba",
)
o["cases"] = {line: case(line) for line in normal_lines}

# the explicitly named buckets the requirements cite
o["date_only"] = {line: case(line) for line in ("fri", "2026-12-18", "+3d")}
o["size_words"] = {line: case(line) for line in
                   ("Call the printer 5", "Call the printer 3d")}
o["not_trailing"] = {line: case(line) for line in
                     ("fri call the printer", "Call fri the printer")}
o["multiword_date"] = {"Call the printer jan 11": case("Call the printer jan 11")}
o["unicode"] = {line: case(line) for line in
                ("Llamar a Lucía", "Comprar 🎂", "Llamar a Lucía mañana")}

# hostile input: control bytes, pasted line breaks, size, out-of-range date
raw_control = "Call\x07 the printer fri"
raw_control_esc = "Call\x1b the printer fri"
raw_crlf = "Call the printer fri\r\nsecond line"
raw_lf = "Call the printer fri\nsecond line"
raw_first_empty = "\r\nCall the printer"
raw_tab = "Call\tthe printer fri"
o["hostile"] = {
    "control": {**case(raw_control), "raw_codepoints": [ord(c) for c in raw_control]},
    "control_esc": {**case(raw_control_esc),
                    "raw_codepoints": [ord(c) for c in raw_control_esc]},
    "crlf": case(raw_crlf),
    "lf": case(raw_lf),
    "first_line_empty": case(raw_first_empty),
    "tab": case(raw_tab),
}

# the size thresholds: 1999 fits whole (date read), 2004 cuts to 2000 (no date),
# a 10,000-char paste cuts to 2000
def size_case(text: str) -> dict:
    cleaned, title, due = read_add_line(text, TODAY)
    echo = echo_for(text, TODAY)
    return {
        "raw_len": len(text),
        "cleaned_len": len(cleaned),
        "title_len": len(title),
        "title_head": title[:12],
        "title_tail": title[-12:],
        "due": due.isoformat() if due else None,
        "due_label": mon_d(due) if due else None,
        "echo_len": len(echo["echo"]),
        "echo_ok": echo["ok"],
        "echo_has_due": " · due " in echo["echo"],
    }


keep_1999 = "a" * 1995 + " fri"
cut_2004 = "a" * 2000 + " fri"
paste_10000 = "b" * 10000
assert len(keep_1999) == 1999 and len(cut_2004) == 2004
assert read_add_line(keep_1999, TODAY)[2] is not None
assert read_add_line(cut_2004, TODAY)[2] is None
o["size"] = {
    "keep_1999": size_case(keep_1999),
    "cut_2004": size_case(cut_2004),
    "paste_10000": size_case(paste_10000),
}

# date words out of the reader's 20-year bound: `read_date_word` refuses them,
# so the trailing word stays in the title and no due is stored
o["out_of_range"] = {}
for raw in ("Call the printer +9999d", "Call the printer 2049-01-01"):
    token = raw.split()[-1]
    try:
        dates.read_date_word(token, TODAY)
    except dates.DateWordError:
        pass
    else:
        raise AssertionError(f"{token!r} was expected to be out of range")
    o["out_of_range"][raw] = case(raw)

# `⇥` prefills: title and ISO due (empty when none)
o["prefill"] = {
    key: {"title": c["title"], "due_field": c["prefill_due"]}
    for key, c in (
        ("Call the printer fri", case("Call the printer fri")),
        ("Call the printer", case("Call the printer")),
        ("fri", case("fri")),
        ("", case("")),
    )
}

# the empty echo / refusal (both empty and whitespace-only clean to empty)
o["empty"] = {
    "blank": case(""),
    "spaces": case("   "),
    "controls_only": case("\x07\x1b"),
}

# keep the JSON readable and small; long strings are represented by their
# lengths/heads/tails in `size`, never repeated whole
out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
