"""Compute the quick-add examples quoted in incS2/01-requirements.md.

Mirrors the incS2 add-strip rules (US-5652 / HLR-5661..5669) with the E1
rulings applied (R-E1-2, R-E1-3, R-E1-4, R-E1-5):

* the line is cleaned by the one `clean_line` rule: a pasted CR, LF or CRLF is
  read as a space, the shipped `models.strip_controls` removes the control
  characters, whitespace runs collapse to one space, outer whitespace is
  stripped, and the result is cut to the first STRIP_MAX_CHARS (200)
  characters (R-E1-2);
* the trailing date word is the longest trailing date word, of 2 words then 1,
  tried only when at least one word remains before it as the title; both go
  through the shipped `dates.read_date_word(candidate, today)` and nothing
  else; a two-word tail that does not read falls back to the last word alone;
  a `dates.DateWordError` leaves the word in the title and gives no due; a line
  that is only a date word (or a two-word date phrase) is the title, no due
  (R-E1-4);
* the landing project is the focused project when one is set, else the selected
  task's project when the task has one, else Inbox; the phase is `board.phases[0]`
  (R-E1-3);
* the echo is `new task <title> · in <project> · <phase>`, then
  ` · due <Mon D>` when a due was read, with `<Mon D>` built from the shipped
  `views.GRID_MONTHS` (never `strftime("%b")`); an empty line echoes the prompt
  text (R-E1-3);
* the outcome is `Added <title> · in <project>`, then ` · due <Mon D>` when a
  due was set (R-E1-5);
* `⇥` prefills TaskModal with the parsed title, the ISO due date
  (`YYYY-MM-DD`, empty when none) and the landing project (R-E1-3);
* the created task's defaults are read from the shipped `models.Task` and
  `models.DEFAULT_PHASES` (the project comes from the landing rule).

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

from taskboard import dates, keymap, views                # noqa: E402
from taskboard.keymap import key_line                     # noqa: E402
from taskboard.modals import NONE_VALUE                   # noqa: E402
from taskboard.models import (Board, DEFAULT_PHASES, Project, Task, strip_controls)  # noqa: E402

TODAY = date(2026, 12, 11)                 # a Friday (the frozen TODAY)
STRIP_MAX_CHARS = 200                      # R-E1-2, the shared strip cap
assert TODAY.weekday() == 4, "TODAY must be a Friday"

PLACEHOLDER = "Call the printer fri"
EMPTY_ECHO = "a title, then a date word if wanted"
EMPTY_REFUSAL = "Nothing added: the line has no title."


def mon_d(d: date) -> str:
    """`<Mon D>`: the app's locale-free month table and the day."""
    return f"{views.GRID_MONTHS[d.month - 1]} {d.day}"


def clean_line(text: str) -> str:
    """R-E1-2: pasted CR, LF or CRLF read as a space, controls removed
    (`strip_controls`), whitespace runs collapsed, outer whitespace stripped,
    cut to the cap."""
    first = re.sub(r"\r\n|\r|\n", " ", text)
    first = strip_controls(first)
    first = " ".join(first.split())
    return first[:STRIP_MAX_CHARS]


def cut(text: str, width: int) -> str:
    """The cell-width cut of incS1's WhenStrip.on_resize: `…` is the last
    cell when the text is wider than `width` cells."""
    from rich.cells import cell_len, set_cell_size
    if cell_len(text) <= width:
        return text
    return set_cell_size(text, width - 1) + "…"


def post_incs1_keymap() -> tuple:
    """The KEYMAP after incS1 (R-E3-3: key-bar snapshots are taken on the
    post-incS1 tree, not on the batch base): the delete row loses its `d`
    alias, a `d Due` row sits beside it in the task group, and the `w`/`W`
    rows sit in the date group, as incS1's slice table pins."""
    six = ("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")
    rows = []
    for k in keymap.KEYMAP:
        if k.keys == "d,delete" and k.action == "delete":
            rows.append(keymap.Key("delete", "del", "delete", "Del",
                                   primary=True, group="task"))
            rows.append(keymap.Key("d", "d", "due", "Due", primary=True,
                                   group="task", views=six))
        elif k.action == "chain_toggle":
            rows.append(k)
            rows.append(keymap.Key("w", "w", "week_later", "Week later",
                                   group="date", views=six))
            rows.append(keymap.Key("W", "W", "week_earlier", "Week earlier",
                                   group="date", views=six))
        else:
            rows.append(k)
    return tuple(rows)


def read_add_line(text: str, today: date) -> tuple[str, str, date | None]:
    """(cleaned line, title, due) for an add-strip line: the longest trailing
    date word, 2 words then 1, through `dates.read_date_word` only."""
    cleaned = clean_line(text)
    if not cleaned:
        return cleaned, "", None
    words = cleaned.split()
    for n in (2, 1):
        if len(words) > n:
            tail = " ".join(words[-n:])
            try:
                due = dates.read_date_word(tail, today)
            except dates.DateWordError:
                due = None
            if due is not None:
                return cleaned, " ".join(words[:-n]), due
    return cleaned, " ".join(words), None


def landing(board: Board, task_or_none: Task | None, focused_project_id: str | None):
    """R-E1-3: (project_id, project label, phase): focused project, else the
    selected task's project when it has one, else Inbox; the first phase."""
    pid = None
    if focused_project_id is not None and board.project_by_id(focused_project_id) is not None:
        pid = focused_project_id
    elif (task_or_none is not None and task_or_none.project_id is not None
          and board.project_by_id(task_or_none.project_id) is not None):
        pid = task_or_none.project_id
    proj = board.project_by_id(pid)
    return pid, (proj.name if proj else "Inbox"), board.phases[0]


# a fixed board and two projects for the landing examples (inputs, not computed)
FIXTURE_BOARD = Board(
    [Project(name="Portal", id="p-portal"), Project(name="Casa", id="p-casa")],
    [], path=Path(tempfile.mkdtemp(prefix="incs2-board-")) / "board.json")
SELECTED_IN_PORTAL = Task("Existing task", project_id="p-portal")


def echo_for(text: str, today: date, board: Board = FIXTURE_BOARD,
             task_or_none: Task | None = None,
             focused_project_id: str | None = None) -> dict:
    cleaned, title, due = read_add_line(text, today)
    pid, project, phase = landing(board, task_or_none, focused_project_id)
    if not title:
        return {"raw": text, "cleaned": cleaned, "title": "", "due": None,
                "due_label": None, "project_id": pid, "project": project,
                "phase": phase, "echo": EMPTY_ECHO, "ok": False,
                "outcome": None, "prefill_due": ""}
    due_iso = due.isoformat() if due else None
    due_label = mon_d(due) if due else None
    echo = f"new task {title} · in {project} · {phase}"
    if due:
        echo += f" · due {due_label}"
    outcome = f"Added {title} · in {project}"
    if due:
        outcome += f" · due {due_label}"
    return {"raw": text, "cleaned": cleaned, "title": title, "due": due_iso,
            "due_label": due_label, "project_id": pid, "project": project,
            "phase": phase, "echo": echo, "ok": True,
            "outcome": outcome, "prefill_due": due_iso or ""}


def case(text: str, **kw) -> dict:
    return echo_for(text, TODAY, **kw)


def prefill_for(text: str, **kw) -> dict:
    c = case(text, **kw)
    return {"title": c["title"], "due_field": c["prefill_due"],
            "project_id": c["project_id"],
            "project_value": NONE_VALUE if c["project_id"] is None else c["project_id"],
            "project_label": c["project"]}


o: dict = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "strip_max_chars": STRIP_MAX_CHARS,
    "placeholder": PLACEHOLDER,
    "empty_echo": EMPTY_ECHO,
    "empty_refusal": EMPTY_REFUSAL,
    "key_hint": key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")]).plain,
    "key_hint_width_80": 78,
    "key_hint_80": key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")], 78).plain,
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

# R-E1-3: the landing project priority — focused project, else the selected
# task's project, else Inbox — and the board's first phase, with the echo and
# outcome the line `Call the printer fri` shows in each arm.
LINE = "Call the printer fri"
o["landing"] = {}
for name, kw in (
    ("inbox", {"task_or_none": None, "focused_project_id": None}),
    ("selected", {"task_or_none": SELECTED_IN_PORTAL, "focused_project_id": None}),
    ("focused", {"task_or_none": SELECTED_IN_PORTAL, "focused_project_id": "p-casa"}),
):
    c = case(LINE, **kw)
    pid, project, phase = landing(FIXTURE_BOARD, kw["task_or_none"],
                                  kw["focused_project_id"])
    o["landing"][name] = {
        "line": LINE,
        "project_id": pid,
        "project": project,
        "phase": phase,
        "project_value": NONE_VALUE if pid is None else pid,
        "echo": c["echo"],
        "outcome": c["outcome"],
        "prefill": prefill_for(LINE, **kw),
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

# R-E1-4: two-word trailing date words, both read through `read_date_word`
o["trailing_phrase"] = {}
for phrase in ("jan 11", "11 jan"):
    assert len(phrase.split()) == 2
    d = dates.read_date_word(phrase, TODAY)
    assert d is not None
    o["trailing_phrase"][phrase] = {"due": d.isoformat(), "due_label": mon_d(d)}

o["date_label"] = {iso: mon_d(date.fromisoformat(iso))
                   for iso in ("2026-12-12", "2026-12-14", "2026-12-18",
                               "2026-12-25", "2026-12-31", "2027-01-05",
                               "2027-01-11")}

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
    "Llamar al proveedor jan 11",
    "Llamar al proveedor 11 jan",
    "Call the printer at fri",
    "jan 11",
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
o["date_only"] = {line: case(line) for line in ("fri", "2026-12-18", "+3d", "jan 11")}
o["size_words"] = {line: case(line) for line in
                   ("Call the printer 5", "Call the printer 3d")}
o["not_trailing"] = {line: case(line) for line in
                     ("fri call the printer", "Call fri the printer")}
o["multiword_date"] = {line: case(line) for line in
                       ("Call the printer jan 11", "Llamar al proveedor jan 11",
                        "Llamar al proveedor 11 jan")}
o["two_word_fallback"] = {"Call the printer at fri": case("Call the printer at fri")}
o["unicode"] = {line: case(line) for line in
                ("Llamar a Lucía", "Comprar 🎂", "Llamar a Lucía mañana")}

# hostile input: control bytes, pasted line breaks, size, out-of-range date
raw_control = "Call\x07 the printer fri"
raw_control_esc = "Call\x1b the printer fri"
raw_crlf = "Call the printer fri\r\nsecond line"
raw_lf = "Call the printer fri\nsecond line"
raw_leading_break = "\r\nCall the printer"
raw_tab = "Call\tthe printer fri"
o["hostile"] = {
    "control": {**case(raw_control), "raw_codepoints": [ord(c) for c in raw_control]},
    "control_esc": {**case(raw_control_esc),
                    "raw_codepoints": [ord(c) for c in raw_control_esc]},
    "crlf": case(raw_crlf),
    "lf": case(raw_lf),
    "leading_break": case(raw_leading_break),
    "tab": case(raw_tab),
}

# the size thresholds around the shared cap (200): 199 fits whole (date read),
# 204 cuts to 200 (no date), a 10,000-char paste cuts to 200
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


keep_199 = "a" * 195 + " fri"
cut_204 = "a" * 200 + " fri"
paste_10000 = "b" * 10000
assert len(keep_199) == 199 and len(cut_204) == 204
assert read_add_line(keep_199, TODAY)[2] is not None
assert read_add_line(cut_204, TODAY)[2] is None
o["size"] = {
    "keep_199": size_case(keep_199),
    "cut_204": size_case(cut_204),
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

# `⇥` prefills: title, ISO due (empty when none) and the landing project
prefill_keys = (
    "Call the printer fri",
    "Call the printer",
    "fri",
    "",
    o["hostile"]["crlf"]["cleaned"],
    o["out_of_range"]["Call the printer +9999d"]["cleaned"],
)
o["prefill"] = {key: prefill_for(key) for key in dict.fromkeys(prefill_keys)}

# the empty echo / refusal (both empty and whitespace-only clean to empty)
o["empty"] = {
    "blank": case(""),
    "spaces": case("   "),
    "controls_only": case("\x07\x1b"),
}

# the live echo/outcome with a markup-looking title: painted literally
MARKUP_LINE = "Call [red] the printer fri"
o["markup"] = {
    "line": MARKUP_LINE,
    "case": case(MARKUP_LINE),
}

# the add echo line cut to the strip width at 196/194/118/80 with the `…`
# rule (views.set_cell_size) for a long title, CJK text and a long project name
LONG_PROJECT = Project(name="Oficina central " + "x" * 170, id="p-long")
LONG_BOARD = Board([LONG_PROJECT], [],
                   path=Path(tempfile.mkdtemp(prefix="incs2-long-board-")) / "board.json")
echo_cut_cases = {
    "long_title": echo_for(
        "Call the printer about the quarterly report and the stationery order " + "detail " * 25,
        TODAY),
    "cjk": echo_for("做" * 120, TODAY),
    "long_project": echo_for("Call the printer fri", TODAY,
                             board=LONG_BOARD, focused_project_id="p-long"),
}
from rich.cells import cell_len as _cell_len
echo_cut = {"widths": [196, 194, 118, 80], "cases": {}}
for name, c in echo_cut_cases.items():
    text = c["echo"]
    assert _cell_len(text) > 196, (name, _cell_len(text))
    echo_cut["cases"][name] = {
        "text": text,
        "cell_width": _cell_len(text),
        "cuts": {str(w): cut(text, w) for w in echo_cut["widths"]},
        "cut_widths": {str(w): _cell_len(cut(text, w)) for w in echo_cut["widths"]},
    }
o["echo_cut"] = echo_cut

# key-bar snapshots on the post-incS1 tree (R-E3-3), not the batch base;
# computed with keymap.key_bar_plain after applying incS1's KEYMAP rows
_base_keymap = keymap.KEYMAP
keymap.KEYMAP = post_incs1_keymap()
o["key_bar"] = {"tree": "post-incS1", "views": {}}
for view in ("swimlanes", "kanban"):
    view_snap = {}
    for width, layers in ((196, ("primary",)), (194, ("primary",)),
                          (118, ("primary", "more"))):
        width_snap = {}
        for layer in layers:
            entries, _dropped = keymap.fit_bar(width, view, layer)
            width_snap[layer] = {
                "plain": keymap.key_bar_plain(width, view, layer),
                "a_key": any(show == "a" for show, _label in entries),
                "a_add": any(show == "a" and label == "Add"
                             for show, label in entries),
            }
        view_snap[str(width)] = width_snap
    o["key_bar"]["views"][view] = view_snap
keymap.KEYMAP = _base_keymap

# keep the JSON readable and small; long strings are represented by their
# lengths/heads/tails in `size`, never repeated whole
out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
