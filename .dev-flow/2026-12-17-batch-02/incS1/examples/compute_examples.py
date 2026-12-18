"""Compute the when-strip examples quoted in incS1/01-requirements.md.

Mirrors the intended contract for `taskboard/strip.py` (I-S1-1) and the
shipped models/dates/views seats, without editing anything under `taskboard/`:

* the typed text cleaning (R-E2-1 / E3-S1-1): every CR, LF or CRLF read as
  one space, `models.strip_controls` applied, every whitespace run (tab
  included) collapsed to one space, outer whitespace stripped, cut to
  `STRIP_MAX_CHARS` (200) characters; the input subclass `WhenStripInput`
  applies it to typed text, bracketed paste and `ctrl+v` (R-E3-2);
* the field word: a leading `start` word (any case, whitespace after it)
  selects the start field; a plain date word selects the due field;
  `none` (any case, outer spaces ignored) clears the selected field;
* dates are read ONLY with `taskboard.dates.read_date_word`; refusals are
  built ONLY with `taskboard.dates.refusal_notice`;
* the preview (`echo_due`): field, old -> new `<Mon D>`, signed working-day
  delta from `models.plan_move(...).lead_wd`, the pushes of linked tasks
  (`pushes nothing` or up to three titles joined by `, ` plus ` and K more`),
  the project's `ends A -> B` (LLR-5015.2-.4/.6), and the tail `↩ sets it`;
  `none` clears, empty/same-date/clear-absent keep it; ordering and
  milestone refusals are shown in place; echo computation writes nothing;
* the outcome toasts: the shipped `app.TaskboardApp._cascade_toast` (called
  unbound over a tiny fake self holding the board and the screen width) for
  a cascade move, and the strip's exact clear/direct-set outcomes;
* `models.apply_plan` writing a start on a task whose stored `start_date`
  is None (FIXED 7), with the old rule's result shown for the RED arm;
* week shifts on `w`/`W`: each stored date moved seven calendar days later
  or earlier, through `plan_move`, with the shipped toast and the refusal
  when the task has no dates.

TODAY is the frozen 2026-12-11 (a Friday). HOME is a throwaway folder
before any `taskboard` import. Run from the repository root with the
project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-02/incS1/examples/compute_examples.py`
(the paths are resolved from this file).
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
import tempfile
import unicodedata
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="incs1-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from rich.cells import cell_len, set_cell_size             # noqa: E402

from taskboard import app as app_module                    # noqa: E402
from taskboard import dates, models, views                 # noqa: E402
from taskboard.dates import DateWordError, read_date_word, refusal_notice  # noqa: E402
from taskboard.models import (Board, Project, Task, parse_iso, plan_move,  # noqa: E402
                              apply_plan, project_end, resolve_mode, _md)
from taskboard.views import clip                           # noqa: E402

TODAY = date(2026, 12, 11)
assert TODAY.weekday() == 4, "TODAY must be a Friday"
STRIP_MAX_CHARS = 200


def clean_line(raw: str) -> str:
    """R-E2-1 / E3-S1-1: CR, LF or CRLF read as one space; controls removed
    through `models.strip_controls`; whitespace runs collapsed (tab included);
    outer whitespace stripped; cut to STRIP_MAX_CHARS."""
    spaced = re.sub(r"\r\n|\r|\n", " ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]


def cut(text: str, width: int) -> str:
    if cell_len(text) <= width:
        return text
    return set_cell_size(text, width - 1) + "…"


def fmt_end(d: date | None) -> str:
    return _md(d) if d is not None else "no due"


def parse_when(raw: str) -> tuple[str, str, str]:
    """(kind, field, word): kind is empty | clear | date."""
    s = clean_line(raw).strip()
    if not s:
        return "empty", "due", ""
    if s.casefold() == "none":
        return "clear", "due", "none"
    parts = s.split(None, 1)
    if parts[0].casefold() == "start" and len(parts) == 2 and parts[1].strip():
        field, word = "start", parts[1].strip()
    else:
        field, word = "due", s
    if word.casefold() == "none":
        return "clear", field, word
    return "date", field, word


def plan_payload(kind: str, field: str, target: date | None,
                 sd: int, dd: int, old: date | None) -> dict:
    """The WhenPlan commit payload (E3-S1-7): preview and commit share it."""
    return {"kind": kind, "field": field,
            "target_iso": target.isoformat() if target is not None else None,
            "sd": sd, "dd": dd,
            "old_iso": old.isoformat() if old is not None else None}


def echo_due(board: Board, task: Task, raw: str, today: date) -> dict:
    """Stand-in for strip.echo_due: returns {text, ok, plan_kind, plan, ...}."""
    kind, field, word = parse_when(raw)
    title = task.title
    stored_start = parse_iso(task.start_date)
    stored_due = parse_iso(task.due_date)
    old = stored_due if field == "due" else stored_start
    old_s = _md(old) if old is not None else "none"

    def unchanged(text: str) -> dict:
        return {"text": text, "ok": False, "plan_kind": None, "plan": None,
                "field": field, "moved": None}

    # E3-S1-8: ANY `start` word on a milestone is refused here, before empty,
    # clear or date handling; a bare `start` is a due word, not the start field.
    if field == "start" and task.milestone:
        return unchanged("A milestone has one date, its due — type the date word alone")

    if kind == "empty":
        text = (f"due of {title} · now {_md(stored_due) if stored_due else 'none'}"
                " · type a date word, none clears it, or start <date word> sets the start")
        return unchanged(text)

    if kind == "clear":
        if old is None:
            return unchanged(f"{field} of {title}: none (unchanged) · ↵ keeps it")
        ends_before = project_end(board, task.project_id)
        ends_after = project_end(
            board, task.project_id,
            {task.id: (stored_start, None)}) if field == "due" else ends_before
        ends = (f" · ends {fmt_end(ends_before)} → {fmt_end(ends_after)}"
                if ends_before != ends_after else "")
        text = f"{field} of {title}: {old_s} → none · pushes nothing{ends} · ↵ clears it"
        return {"text": text, "ok": True, "plan_kind": "clear", "field": field,
                "plan": plan_payload("clear", field, None, 0, 0, old),
                "moved": {task.id: (stored_start.isoformat() if stored_start else None, None)}
                if field == "due" else {task.id: (None, stored_due.isoformat() if stored_due else None)}}

    # a date word
    try:
        when = read_date_word(word, today)
    except DateWordError:
        return {"text": refusal_notice(field, word), "ok": False,
                "plan_kind": None, "plan": None, "field": field, "moved": None}

    if field == "due" and not task.milestone and stored_start is not None and when < stored_start:
        return {"text": f"due {_md(when)} is before the start of {title} "
                        f"({_md(stored_start)}) · ↵ does nothing",
                "ok": False, "plan_kind": None, "plan": None, "field": field, "moved": None}
    if field == "start" and not task.milestone and stored_due is not None and when > stored_due:
        return {"text": f"start {_md(when)} is after the due of {title} "
                        f"({_md(stored_due)}) · ↵ does nothing",
                "ok": False, "plan_kind": None, "plan": None, "field": field, "moved": None}

    if when == old:
        return unchanged(f"{field} of {title}: {_md(when)} (unchanged) · ↵ keeps it")

    if field == "due":
        sd, dd = 0, (when - (stored_due or today)).days
    else:
        sd, dd = (when - (stored_start or today)).days, 0

    if sd == 0 and dd == 0:                    # absent field given today's date
        moved = {task.id: (when.isoformat() if field == "start" else
                           (stored_start.isoformat() if stored_start else None),
                           when.isoformat() if field == "due" else
                           (stored_due.isoformat() if stored_due else None))}
        ends_before = project_end(board, task.project_id)
        ends_after = (project_end(board, task.project_id, {task.id: (stored_start, when)})
                      if field == "due" else ends_before)
        ends = (f" · ends {fmt_end(ends_before)} → {fmt_end(ends_after)}"
                if ends_before != ends_after else "")
        text = (f"{field} of {title}: {old_s} → {_md(when)} (+0 wd)"
                f" · pushes nothing{ends} · ↵ sets it")
        return {"text": text, "ok": True, "plan_kind": "set", "field": field,
                "plan": plan_payload("set", field, when, 0, 0, old),
                "moved": moved}

    plan = plan_move(board, task.id, sd, dd, resolve_mode(board, task.id), today)
    ns, nd = plan.moved[task.id]
    new = nd if field == "due" else ns
    others = sorted((t for t in plan.moved if t != task.id and plan.moved[t] != (None, None)),
                    key=lambda t: (plan.moved[t][1] is None, plan.moved[t][1] or date.min))
    names = [board.task_by_id(t).title for t in others]
    if names:
        push = " · pushes " + ", ".join(names[:3]) + (
            f" and {len(names) - 3} more" if len(names) > 3 else "")
    else:
        push = " · pushes nothing"
    ends = (f" · ends {fmt_end(plan.project_end_before)} → {fmt_end(plan.project_end_after)}"
            if plan.project_end_before != plan.project_end_after else "")
    text = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends} · ↵ sets it")
    moved = {tid: (s.isoformat() if s else None, d.isoformat() if d else None)
             for tid, (s, d) in plan.moved.items()}
    return {"text": text, "ok": True, "plan_kind": "cascade", "field": field,
            "plan": plan_payload("cascade", field, new, sd, dd, old),
            "moved": moved, "delta": (sd, dd), "lead_wd": plan.lead_wd}


# --- the fixture board (in memory; settings calendar with no national holidays) ---
p_portal = Project("Client A portal", "sky", due_date="2026-12-18", id="p-portal")
p_clear = Project("Clearable project", "lime", id="p-clear")
p_long = Project("A very long project name for the echo width example",
                 "violet", id="p-long")
p_many = Project("Many links", "amber", id="p-many")
tasks = [
    Task("Design system", "p-portal", start_date="2026-12-08", due_date="2026-12-10",
         id="t-design"),
    Task("Build portal pages", "p-portal", start_date="2026-12-14", due_date="2026-12-18",
         depends_on=["t-design"], id="t-build"),
    Task("QA", "p-portal", start_date="2026-12-21", due_date="2026-12-23",
         depends_on=["t-build"], id="t-qa"),
    Task("Launch", "p-portal", start_date="2026-12-24", due_date="2026-12-24",
         milestone=True, depends_on=["t-qa"], id="t-launch"),
    Task("Write notes", "p-portal", id="t-solo"),
    Task("Outline the work", "p-portal", start_date="2026-12-09", id="t-startonly"),
    Task("Review the work", "p-portal", due_date="2026-12-18", id="t-dueonly"),
    Task("Send invoice", "p-clear", due_date="2026-12-30", id="t-clear"),
    Task("A very long task title that will make the echo line wider than the screen "
         "so it gets cut with an ellipsis", "p-long",
         start_date="2026-12-08", due_date="2026-12-10", id="t-long"),
    Task("Lead of many", "p-many", due_date="2026-12-10", id="m-lead"),
    *[Task(f"Dependent {n}", "p-many", start_date="2026-12-14", due_date="2026-12-18",
           depends_on=["m-lead"], id=f"m-d{n}") for n in range(1, 5)],
]
BOARD = Board([p_portal, p_clear, p_long, p_many], tasks,
              path=Path(tempfile.mkdtemp(prefix="incs1-board-")) / "board.json",
              settings={"calendar": {"weekend": [5, 6], "countries": []}})
for t in BOARD.tasks:
    t.phase = BOARD.phases[0]
for p in BOARD.projects:
    p.id = p.id


def snap(b: Board) -> str:
    return json.dumps({
        "projects": [asdict(p) for p in b.projects],
        "tasks": [asdict(t) for t in b.tasks],
        "settings": b.settings,
    }, sort_keys=True, default=str)


def task(tid: str) -> Task:
    t = BOARD.task_by_id(tid)
    assert t is not None, tid
    return t


def echo(tid: str, raw: str) -> dict:
    before = snap(BOARD)
    out = echo_due(BOARD, task(tid), raw, TODAY)
    assert snap(BOARD) == before, f"echo mutated the board for {tid} {raw!r}"
    return out


def fake_self(width: int):
    return SimpleNamespace(
        board=BOARD,
        screen=SimpleNamespace(size=SimpleNamespace(width=width)),
        CASCADE_VERB=app_module.TaskboardApp.CASCADE_VERB,
        _short_title=app_module.TaskboardApp._short_title,
    )


def cascade_toast(tid: str, plan, sd: int, width: int = 118) -> str:
    """The final outcome through `_outcome(text, undo=True)` (R-E3-3): the
    shipped ladder text without ` · u undo` is the base message and the seat
    appends the suffix at the end (title `Move`)."""
    raw = app_module.TaskboardApp._cascade_toast(fake_self(width), task(tid), plan, sd)
    if " · u undo" in raw:
        return raw.replace(" · u undo", "", 1) + " · u undo"
    return raw


def week_plan(tid: str, delta: int):
    t = task(tid)
    s, d = parse_iso(t.start_date), parse_iso(t.due_date)
    if t.milestone:
        sd = delta if s is not None else 0
        dd = delta if d is not None else 0
    else:
        sd = delta if s is not None else 0
        dd = delta if d is not None else 0
    return sd, dd, plan_move(BOARD, tid, sd, dd, resolve_mode(BOARD, tid), TODAY)


o: dict = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "strip_max_chars": STRIP_MAX_CHARS,
    "date_words": {},
    "echo": {},
    "toasts": {},
    "hostile": {},
    "week": {},
    "fixed7": {},
    "ordering": {},
}

# --- date words read through the ONE parser ---
for word in ("fri", "+3d", "+2w", "jan 11", "eom", "today", "tomorrow",
             "2026-12-18", "friday", "dec 25"):
    d = read_date_word(word, TODAY)
    assert d is not None
    o["date_words"][word] = {"date": d.isoformat(), "md": _md(d)}

# --- the live echoes (each computed on an unchanged board) ---
o["echo"]["due_fri"] = echo("t-design", "fri")
o["echo"]["four_pushes"] = echo("m-lead", "fri")
o["echo"]["due_plus3d"] = echo("t-design", "+3d")
o["echo"]["start_fri"] = echo("t-startonly", "start fri")
o["echo"]["start_on_empty"] = echo("t-solo", "start fri")
o["echo"]["due_clear"] = echo("t-clear", "none")
o["echo"]["start_clear"] = echo("t-design", "start none")
o["echo"]["empty"] = echo("t-design", "")
o["echo"]["unchanged"] = echo("t-design", "2026-12-10")
o["echo"]["clear_absent"] = echo("t-solo", "none")
o["echo"]["refused"] = echo("t-design", "blob")
o["echo"]["refused_start"] = echo("t-design", "start blob")
o["echo"]["start_alone"] = echo("t-design", "start")
o["echo"]["clear_word_refused"] = echo("t-design", "clear")
o["echo"]["milestone_start"] = echo("t-launch", "start fri")
o["echo"]["milestone_start_none"] = echo("t-launch", "start none")
o["echo"]["due_before_start"] = echo("t-design", "2026-12-01")
o["echo"]["start_after_due"] = echo("t-design", "start 2026-12-30")
o["echo"]["direct_due_today"] = echo("t-solo", "today")
o["echo"]["direct_start_today"] = echo("t-solo", "start today")
o["echo"]["long_cut_118"] = echo("t-long", "fri")
o["echo"]["long_cut_80"] = echo("t-long", "fri")
o["echo"]["long_cut_118"]["cut"] = cut(o["echo"]["long_cut_118"]["text"], 118)
o["echo"]["long_cut_80"]["cut"] = cut(o["echo"]["long_cut_80"]["text"], 80)
o["echo"]["long_cut_118"]["width"] = 118
o["echo"]["long_cut_80"]["width"] = 80

# ordering examples with the dates named in the requirements
o["ordering"] = {
    "design": {"title": task("t-design").title, "start": task("t-design").start_date,
               "due": task("t-design").due_date},
    "due_before_start": echo("t-design", "2026-12-01")["text"],
    "start_after_due": echo("t-design", "start 2026-12-30")["text"],
    "milestone_start": echo("t-launch", "start fri")["text"],
    "milestone_start_none": echo("t-launch", "start none")["text"],
}

# --- hostile typed input: cleaning, size, controls, newline/CRLF, IME, range ---
for label, raw in (("control", "fri\x07"),
                   ("control_tab", "fri\t"),
                   ("crlf", "fri\r\njunk"),
                   ("lf", "fri\njunk"),
                   ("cr", "fri\rjunk")):
    cleaned = clean_line(raw)
    o["hostile"][label] = {
        "raw": raw, "cleaned": cleaned,
        "echo": echo("t-design", raw),
        "echo_is_due_fri": echo("t-design", raw)["text"] == o["echo"]["due_fri"]["text"],
    }
long_raw = "x" * 250
long_clean = clean_line(long_raw)
o["hostile"]["long"] = {
    "raw_len": len(long_raw), "cleaned_len": len(long_clean),
    "cleaned": long_clean, "echo": echo("t-design", long_raw),
}
o["hostile"]["ime"] = {
    "raw": "mañana", "cleaned": clean_line("mañana"),
    "echo": echo("t-design", "mañana"),
    "refusal": refusal_notice("due", "mañana"),
}
o["hostile"]["out_of_range"] = {
    "raw": "+9999d", "echo": echo("t-design", "+9999d"),
    "refusal": refusal_notice("due", "+9999d"),
}

# --- the exact move outcomes (the shipped ladder, called unbound) ---
p_fri = plan_move(BOARD, "t-design", 0, (read_date_word("fri", TODAY) - parse_iso(task("t-design").due_date)).days,
                  resolve_mode(BOARD, "t-design"), TODAY)
o["toasts"]["due_fri_118"] = cascade_toast("t-design", p_fri, 0, 118)
o["toasts"]["due_fri_80"] = cascade_toast("t-design", p_fri, 0, 80)

start_target = read_date_word("fri", TODAY)
start_delta = (start_target - parse_iso(task("t-startonly").start_date)).days
p_start = plan_move(BOARD, "t-startonly", start_delta, 0,
                    resolve_mode(BOARD, "t-startonly"), TODAY)
o["toasts"]["start_fri_118"] = cascade_toast("t-startonly", p_start, start_delta, 118)

for label, tid, delta in (("week_later", "t-design", 7), ("week_earlier", "t-design", -7),
                          ("week_later_dueonly", "t-dueonly", 7),
                          ("week_later_startonly", "t-startonly", 7),
                          ("week_later_milestone", "t-launch", 7)):
    sd, dd, plan = week_plan(tid, delta)
    o["week"][label] = {
        "task": tid, "sd": sd, "dd": dd,
        "before": (task(tid).start_date, task(tid).due_date),
        "moved": {i: (s.isoformat() if s else None, d.isoformat() if d else None)
                  for i, (s, d) in plan.moved.items()},
        "toast_118": cascade_toast(tid, plan, sd, 118),
        "toast_80": cascade_toast(tid, plan, sd, 80),
    }
o["week"]["refusal"] = "A week shift needs a task with dates."

# --- FIXED 7: models.apply_plan writes a start on a task that had none ---
b7 = Board([Project("P", "sky", id="p7")],
           [Task("Solo", "p7", due_date="2026-12-18", id="t7")],
           path=Path(tempfile.mkdtemp(prefix="incs1-fixed7-")) / "board.json",
           settings={"calendar": {"weekend": [5, 6], "countries": []}})
b7.tasks[0].phase = b7.phases[0]
p7 = plan_move(b7, "t7", 7, 0, resolve_mode(b7, "t7"), TODAY)
planned = p7.moved["t7"]
apply_plan(b7, p7)
base_applied = {"start_date": b7.tasks[0].start_date, "due_date": b7.tasks[0].due_date}
# the ruled rule: `if s:` writes the planned start even when stored start_date is None
fixed = dict(base_applied)
if planned[0] is not None:
    fixed["start_date"] = planned[0].isoformat()
if planned[1] is not None:
    fixed["due_date"] = planned[1].isoformat()
o["fixed7"] = {
    "task": "Solo",
    "before": {"start_date": None, "due_date": "2026-12-18"},
    "plan": {"start": planned[0].isoformat() if planned[0] else None,
             "due": planned[1].isoformat() if planned[1] else None},
    "base_applied": base_applied,
    "fixed_expected": fixed,
    "old_rule_start_date": None,       # `if t.start_date is not None and s:`
}

# --- exact outcomes of clear, direct set, and week refusal ---
def _outcome(text: str, undo: bool = True) -> str:
    """R-E3-3: callers pass the suffix-less message; undo adds ` · u undo`."""
    return text + (" · u undo" if undo else "")


def outcome_clear(tid: str, field: str) -> str:
    t = task(tid)
    old = parse_iso(t.due_date if field == "due" else t.start_date)
    base = f"▌{clip(t.title, 40)} {field} cleared (was {_md(old)})"
    return _outcome(base)


def outcome_direct(tid: str, field: str, when: date) -> str:
    t = task(tid)
    word = "due" if field == "due" else "starts"
    base = f"▌{clip(t.title, 40)} {word} {_md(when)}"
    return _outcome(base)


o["toasts"]["clear_due"] = outcome_clear("t-clear", "due")
o["toasts"]["clear_start"] = outcome_clear("t-design", "start")
o["toasts"]["direct_due_today"] = outcome_direct("t-solo", "due", TODAY)
o["toasts"]["direct_start_today"] = outcome_direct("t-solo", "start", TODAY)

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
