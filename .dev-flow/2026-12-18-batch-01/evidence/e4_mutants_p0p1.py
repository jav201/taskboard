#!/usr/bin/env python3
"""E4 mutant battery, batch 2026-12-18-batch-01, increments P0 (notice tray) and P1 (Plan engine).

Adapted from `dev-flow/scripts/mutant_runner_template.py`: the same contract (one mutant at a
time on a scratch copy, every anchor validated against the pristine file BEFORE the battery,
KILLED / SURVIVED / TIMEOUT / ANCHOR-MISSING, a timeout is a finding and never a kill), with
three additions: several scratch trees run in parallel (one mutant per tree at a time), each
mutant names its own product file, and the mutated file is compiled first so a syntax error is
never counted as a kill.

usage:  python e4_mutants_p0p1.py validate
        python e4_mutants_p0p1.py run [--workers N] [--only ID,ID] [--serial-only]
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]          # worktree root
PY = "/home/javierg/github/taskboard/.venv/bin/python"
SCRATCH = Path("/tmp/e4mut")
OUT_JSON = Path(__file__).with_name("e4-mutants-p0p1.json")
TIMEOUT = 300

P1_FILES = ["tests/test_plan_grammar.py", "tests/test_plan_ladder.py",
            "tests/test_plan_schedule.py", "tests/test_stage_solo.py"]
P0_FILES = ["tests/test_tray_model.py", "tests/test_tray_app.py", "tests/test_tray_keys.py"]

MUTANTS: list[dict] = []


def M(req, nc, file, edits, tcs, group, serial=False, note=""):
    MUTANTS.append(dict(req=req, nc=nc, file=file, edits=edits, tcs=list(tcs), group=group,
                        serial=serial, note=note))


def NA(req, nc, reason, group):
    MUTANTS.append(dict(req=req, nc=nc, file=None, edits=[], tcs=[], group=group,
                        serial=False, note=reason, na=True))


# =========================== P1: the Plan engine (plan.py, models.py) =====================
PL, MO = "taskboard/plan.py", "taskboard/models.py"
g = "P1"
M("LLR-5820.1", "split on \\n only", PL, [(
    "enumerate(text.splitlines(), 1)", 'enumerate(text.split("\\n"), 1)')], [6700], g)
M("LLR-5820.2", "fold accents in the name", PL, [(
    '        name = " ".join(tokens)\n', '        name = suggest.fold(" ".join(tokens))\n')], [6701], g)
M("LLR-5820.3", "w as 7 days", PL, [("WEEK_DAYS = 5   ", "WEEK_DAYS = 7   ")], [6702], g)
M("LLR-5820.4", "any Unicode digit as a size", PL, [(
    '_SIZE_RE = re.compile(r"([0-9]{1,4})([dDwW]?)")', '_SIZE_RE = re.compile(r"(\\d{1,4})([dDwW]?)")')],
  [6703], g)
M("LLR-5820.5", "require '! ' with a space", PL, [(
    '        solo = solo or line[j] == "!"\n',
    '        solo = solo or (line[j] == "!" and line[j + 1:j + 2] == " ")\n')], [6704], g)
M("LLR-5820.6", "read only a leading |", PL, [(
    '        alongside = alongside or line[j] == "|"\n',
    '        alongside = alongside or (line[j] == "|" and i == j)\n')], [6705], g)
M("LLR-5820.7", "read a size off a task title", PL, [(
    '            title = " ".join(body[1:].split())\n',
    '            title = re.sub(r"\\s+[0-9]+[dDwW]?$", "", " ".join(body[1:].split()))\n')], [6706], g)
M("LLR-5820.8", "record a problem for an empty task", PL, [(
    "            if not title:\n                continue\n",
    "            if not title:\n                problems.append((line_no, TASK_FIRST))\n                continue\n")],
  [6707], g)
M("LLR-5820.9", "match `by` case-sensitively", PL, [(
    '        if first.casefold() == "by":', '        if first == "by":')], [6708], g)
M("LLR-5820.10", "a blank line ends the stage", PL, [(
    '        if not body:\n            continue\n        if body.startswith("-"):',
    '        if not body:\n            above = None\n            continue\n        if body.startswith("-"):')],
  [6709], g)
M("LLR-5820.11", "merge steps by name", PL, [(
    '        steps.append({"name": name, "line_no": line_no,',
    '        dup = next((k for k, s in enumerate(steps) if s["name"] == name), None)\n'
    '        if dup is not None:\n            above = dup\n            continue\n'
    '        steps.append({"name": name, "line_no": line_no,')], [6710], g)
M("LLR-5820.12", "read ~ as a word of the name", PL, [(
    "if tokens and (tokens[-1] == ESTIMATE or _SIZE_RE.fullmatch(tokens[-1])):",
    "if tokens and (_SIZE_RE.fullmatch(tokens[-1])):")], [6766], g)
M("LLR-5820.13", "with_size drops the size and writes no ~", PL, [(
    '            return f"{text} {ESTIMATE}"\n', "            return text\n")], [6767], g)
M("LLR-5820.14", "with_solo removes only a leading '! '", PL, [(
    '    return (parts.indent + ("| " if parts.alongside else "") + ("! " if on else "")',
    '    _b = cleaned.lstrip()\n    if not on:\n        return parts.indent + (_b[2:] if _b.startswith("! ") else _b)\n'
    '    return (parts.indent + ("| " if parts.alongside else "") + ("! " if on else "")')], [6768], g)
M("LLR-5821.1", "read 3 as a stage named 3", PL, [(
    '        name = " ".join(tokens)\n', '        name = " ".join(tokens) or (parts.slot or "")\n')], [6711], g)
M("LLR-5821.2", "cut the name to 80", PL, [(
    "problem = NAME_LONG", "name = name[:models.STAGE_NAME_MAX]")], [6712], g)
M("LLR-5821.3", "keep a size attempt in the name", PL, [(
    "        elif parts.slot is None and tokens and _SIZE_LIKE_RE.match(tokens[-1]):",
    "        elif False:")], [6713], g)
M("LLR-5821.4", "clamp to 1..260", PL, [(
    "            if not 1 <= size <= SIZE_MAX:\n                problem = SIZE_RANGE",
    "            size = max(1, min(size, SIZE_MAX))")], [6714], g)
M("LLR-5821.5", "a bar with no stage above is a plain step", PL, [(
    "parts.alongside and not steps:", "parts.alongside and not steps and False:")], [6715], g)
M("LLR-5821.6", "keep the 33rd stage", PL, [(
    "len(steps) >= models.STAGES_MAX:", "len(steps) >= models.STAGES_MAX + 99:")], [6716], g)
M("LLR-5821.7", "give an early task to the next stage", PL, [
    ("            if above is None:\n                problems.append((line_no, TASK_FIRST))\n                continue\n",
     "            if above is None:\n                carry.append((title, line_no))\n                continue\n"),
    ("    ntasks = 0\n", "    ntasks = 0\n    carry = []\n"),
    ("        above = len(steps) - 1\n",
     '        above = len(steps) - 1\n        for _t, _l in carry:\n            steps[above]["tasks"].append(_t)\n'
     '            steps[above]["task_lines"].append(_l)\n        carry = []\n')], [6717], g)
M("LLR-5821.8", "tasks of a refused stage go to the last read step", PL, [(
    '            if above == "unread":\n                continue\n',
    '            if above == "unread":\n                if not steps:\n                    continue\n'
    '                steps[-1]["tasks"].append(title)\n                steps[-1]["task_lines"].append(line_no)\n'
    '                continue\n')], [6718], g)
M("LLR-5821.9", "cut the task title to 200", PL, [(
    "                problems.append((line_no, TASK_LONG))\n                continue\n",
    "                title = title[:TASK_TITLE_MAX]\n")], [6719], g)
M("LLR-5821.10", "no task cap", PL, [(
    "if ntasks >= TASKS_MAX:", "if ntasks >= TASKS_MAX * 10**6:")], [6720], g)
M("LLR-5821.11", "`by` alone reads as no line (no problem)", PL, [(
    '                problems.append((line_no, dates.refusal_notice("deadline", rest)))\n                continue\n',
    "                continue\n")], [6721], g)
M("LLR-5821.12", "the later deadline wins", PL, [(
    "            if deadline is not None:\n", "            if False:\n")], [6722], g)
M("LLR-5821.13", "keep the control characters", PL, [(
    "body = models.strip_controls(raw).strip()", "body = raw.strip()")], [6723], g)
M("LLR-5821.14", "record every rule that fails (two entries per line)", PL, [(
    '            problems.append((line_no, problem))\n            above = "unread"',
    '            problems.append((line_no, problem))\n            problems.append((line_no, problem))\n            above = "unread"')],
  [6724], g)
M("LLR-5821.15", "rescan lines for each task line (quadratic)", PL, [(
    '        if body.startswith("-"):\n            title =',
    '        if body.startswith("-"):\n            sum(1 for _ in range(line_no // 10))\n            title =')],
  [6725], g, serial=True)
M("LLR-5822.1", "one calendar for every board", PL, [(
    "    out: list[Finished] = []\n    for board_key, board_name, board, cal in boards:",
    "    out: list[Finished] = []\n    boards = list(boards)\n    _c0 = boards[0][3] if boards else None\n"
    "    for board_key, board_name, board, cal in boards:\n        cal = _c0")], [6726], g)
M("LLR-5822.2", "keep 0 working days", PL, [("    return max(1, n)\n", "    return n\n")], [6727], g)
M("LLR-5822.3", "use the end when there is no closed day", PL, [(
    "start, closed = models.parse_iso(st.start), models.parse_iso(st.closed)",
    "start, closed = models.parse_iso(st.start), (models.parse_iso(st.closed) or models.parse_iso(st.end))")],
  [6728], g, note="recorded as an equivalent mutant by R-E4-B8-11")
M("LLR-5822.4", "no 260 bound", PL, [(
    "                if n > SIZE_MAX:\n                    continue\n", "                if False:\n                    continue\n")],
  [6729], g)
M("LLR-5822.5", "skip archived projects", PL, [(
    '        for project in getattr(board, "projects", None) or ():\n            for st in models.project_stages(project):\n                if st.state != "done":',
    '        for project in getattr(board, "projects", None) or ():\n            if getattr(project, "archived", False):\n'
    '                continue\n            for st in models.project_stages(project):\n                if st.state != "done":')],
  [6730], g)
M("LLR-5822.6", "list edge-day stages, counted from start - 1 day", PL, [
    ("                if {start, closed, models.parse_iso(st.end)} & set(EDGE_DAYS):\n                    continue\n",
     "                if False:\n                    continue\n"),
    ("                n = _real_days(start, closed, cal)\n",
     "                n = max(1, dates.workdays_between(start - _ONE, closed, cal))\n")], [6769], g)
M("LLR-5823.1", "run the ladder though a size is typed", PL, [(
    "    if step.size is not None:\n", "    if False and step.size is not None:\n")], [6731], g)
M("LLR-5823.2", "match names exactly instead of words", PL, [(
    "if not step_words.isdisjoint(f.words))", "if f.stage == step.name)")], [6732], g)
M("LLR-5823.3a", "keep `con` as a word", PL, [(
    'PLAN_STOP = ("al", "con", "lo",', 'PLAN_STOP = ("al", "lo",')], [6733], g)
M("LLR-5823.3b", "drop 2-letter words", PL, [("WORD_MIN = 2\n", "WORD_MIN = 3\n")], [6733], g)
M("LLR-5823.4", "match the board by its name", PL, [(
    "f.board_key == board_key", "f.board == board_key")], [6734], g)
M("LLR-5823.5", "default of 5", PL, [("DEFAULT_DAYS = 3  ", "DEFAULT_DAYS = 5  ")], [6735], g)
M("LLR-5823.6", "round half to even", PL, [(
    "(xs[k // 2 - 1] + xs[k // 2] + 1) // 2", "round((xs[k // 2 - 1] + xs[k // 2]) / 2)")], [6736], g)
M("LLR-5824.1", "first working day after TODAY", PL, [(
    "    first = dates.first_workday_after(today - _ONE, cal)", "    first = dates.first_workday_after(today, cal)")],
  [6737], g)
M("LLR-5824.2", "count calendar days in a span", PL, [(
    "        end = dates.add_workdays(start, size.days - 1, cal)\n        if step.solo:",
    "        end = start + timedelta(days=size.days - 1)\n        if step.solo:")], [6738], g)
M("LLR-5824.3", "follow only the group's first step", PL, [(
    "gend = end if gend is None else max(gend, end)", "gend = end if gend is None else gend")], [6739], g)
M("LLR-5824.4", "start an alongside step after the step above", PL, [(
    "        if i > 0 and not step.alongside:", "        if i > 0:")], [6740], g)
M("LLR-5824.5", "report fits false with no deadline", PL, [(
    "        return Schedule(rows, None, None, 0)\n    limit", "        return Schedule(rows, False, None, 0)\n    limit")],
  [6741], g)
M("LLR-5824.6", "report fits true for no step", PL, [(
    "        return Schedule((), None, None, 0)", "        return Schedule((), True, None, 0)")], [6742], g)
M("LLR-5825.1", "check busy intervals only (not earlier solo lines)", PL, [(
    "for b in blocks + placed if", "for b in blocks if")], [6743], g)
M("LLR-5825.2", "wait counted in calendar days", PL, [(
    "wait = dates.workdays_between(gstart, start, cal)", "wait = (start - gstart).days")], [6744], g)
M("LLR-5825.3", "apply the slot rule to every step", PL, [(
    "        if step.solo:\n            while True:", "        if True:\n            while True:")], [6745], g)
M("LLR-5825.4", "compare calendar days (no working-day blocks)", PL, [(
    "        a = dates.first_workday_after(start - _ONE, cal)\n        b = dates.last_workday_on_or_before(end, cal)\n",
    "        a, b = start, end\n")], [6746], g)
M("LLR-5825.5", "keep done stages as slots", PL, [(
    'if not st.solo or st.state == "done":', "if not st.solo:")], [6747], g)
M("LLR-5825.6", "keep out-of-reach slots", PL, [(
    "            if not (_in_reach(start, today) and _in_reach(end, today)):", "            if False:")], [6770], g)
M("LLR-5826.1", "use the deadline as it is", PL, [(
    "limit = dates.last_workday_on_or_before(deadline, cal)", "limit = deadline")], [6748], g)
M("LLR-5826.2", "keep the forward layout when it fits", PL, [(
    "return Schedule(_layout(steps, sizes, blocks, cal, start), True, start, 0)", "return Schedule(rows, True, start, 0)")],
  [6749], g)
M("LLR-5826.3", "end the plan on the limit, ignoring slots", PL, [(
    "        if fits(cand[-1]):\n            start = cand[-1]\n        elif cand[0] != first and not fits(cand[0]):\n"
    "            start = first\n        else:\n            start = _latest_fit(fits, cand)\n",
    "        start = cand[-1]\n")], [6750], g)
M("LLR-5826.4", "short counted in calendar days", PL, [(
    "short = dates.workdays_between(limit, max(r.end for r in rows), cal)", "short = (max(r.end for r in rows) - limit).days")],
  [6751], g)
M("LLR-5826.5", "ignore busy intervals in the search", PL, [(
    "    def fits(start: date) -> bool:\n        return max(r.end for r in _layout(steps, sizes, blocks, cal, start)) <= limit",
    "    def fits(start: date) -> bool:\n        return max(r.end for r in _layout(steps, sizes, [], cal, start)) <= limit")],
  [6752], g)
M("LLR-5826.6", "refuse a past deadline as a problem", PL, [(
    "            deadline, deadline_line = found, line_no\n",
    '            if found < today:\n                problems.append((line_no, "past"))\n                continue\n'
    "            deadline, deadline_line = found, line_no\n")], [6753], g)
M("LLR-5827.1", "return models.Stage values", PL, [
    ("            stages.append(models.normalise_stage_entry(" if False else "        stages.append(models.normalise_stage_entry(",
     "        stages.append(models.Stage(**models.normalise_stage_entry("),
    ('"state": "planned", "closed": None, "solo": row.step.solo}))',
     '"state": "planned", "closed": None, "solo": row.step.solo})))')], [6754], g)
M("LLR-5827.2", "use the step's index as its id", PL, [(
    "        sid = models._new_id()\n        while", "        sid = str(len(used))\n        while")], [6755], g)
M("LLR-5827.3", "date tasks with the plan's finish", PL, [(
    "start_date=start, due_date=end, stage=sid)",
    "start_date=start, due_date=schedule.rows[-1].end.isoformat(), stage=sid)")], [6756], g)
M("LLR-5827.4", "store closed as an empty string", PL, [(
    "    return stages, tasks", '    for _s in stages:\n        _s["closed"] = ""\n    return stages, tasks')],
  [6757], g)
M("LLR-5828.1", "put solo before closed", MO, [(
    "    closed: str | None = None\n    # a solo stage keeps its slot: a plan's solo step waits for it (HLR-5828)\n    solo: bool = False",
    "    solo: bool = False\n    closed: str | None = None")], [6758], g)
M("LLR-5828.2", "always write solo: false", MO, [(
    '    if entry.get("solo") is True:\n        rec["solo"] = True', '    rec["solo"] = entry.get("solo") is True')],
  [6759], g)
M("LLR-5828.3", "read truthiness as solo", MO, [(
    '    if entry.get("solo") is True:', '    if entry.get("solo"):')], [6760], g)
M("LLR-5828.4", "the shipped loader drops solo", MO, [(
    "return tuple(Stage(**s) for s in normalise_stages(raw))",
    'return tuple(Stage(**{k: v for k, v in s.items() if k != "solo"}) for s in normalise_stages(raw))')],
  [6761], g)
M("LLR-5828.5", "normalise the payload alone (the shipped save)", MO, [(
    "    project.stages = list(normalise_stages(payload))",
    "    project.stages = list(normalise_stages(stages if isinstance(stages, list) else []))")], [6762], g)
M("LLR-5829.1", "read date.today() for the first day", PL, [(
    "    first = dates.first_workday_after(today - _ONE, cal)", "    first = dates.first_workday_after(date.today() - _ONE, cal)")],
  [6763], g)
M("LLR-5829.2a", "search the window day by day (no bisection)", PL, [(
    "    a, b = 0, len(cand) - 1\n    while b - a > 1:\n        m = (a + b) // 2\n        if fits(cand[m]):\n            a = m\n"
    "        else:\n            b = m\n    return cand[a]",
    "    best = 0\n    for i, c in enumerate(cand):\n        if fits(c):\n            best = i\n    return cand[best]")],
  [6764], g, serial=True)
M("LLR-5829.2b", "fold every history name on each call", PL, [(
    "if not step_words.isdisjoint(f.words))", "if not step_words.isdisjoint(words(f.stage)))")], [6764], g,
  serial=True)
M("LLR-5829.3", "count every day of every span before the bound", PL, [(
    "            if n > SIZE_MAX:\n                return n\n", "            pass\n")], [6765], g, serial=True)

# =========================== P0: the notice tray ==========================================
TR, AP, RI, KM = "taskboard/tray.py", "taskboard/app.py", "taskboard/ribbon.py", "taskboard/keymap.py"
g = "P0"
M("LLR-5801.1", "record only warnings", AP, [(
    "        tray.record(notice)\n", '        if severity == "warning":\n            tray.record(notice)\n')], [6601], g)
M("LLR-5801.2", "record outcomes through notify (a toast)", AP, [(
    '        self.tray.record(Notice(at=datetime.now(), severity="outcome", source="",\n'
    "                                text=kept_text(text, False), board=self._board_name(),\n"
    "                                target=self._outcome_target(), undo=undo, seen=True))\n",
    "        self.notify(text, markup=False)\n")], [6602], g)
M("LLR-5801.3", "take selected_task_id inside a lens", AP, [(
    "        if self._lens_on():\n            return None\n        path, sel =", "        if False:\n            return None\n        path, sel =")],
  [6603], g)
M("LLR-5801.4", "stop calling the toolkit", AP, [(
    "        super().notify(message, title=title, severity=severity, timeout=timeout,\n                       markup=markup)\n",
    "        pass\n")], [6604], g)
M("LLR-5801.5", "keep every notice", TR, [("        del self.notices[NOTICES_MAX:]\n", "")], [6605], g)
M("LLR-5801.6", "persist the tray to ~/.taskboard/tray.json", TR, [(
    "        self.notices.insert(0, notice)\n",
    "        self.notices.insert(0, notice)\n        import pathlib as _p\n        _d = _p.Path.home() / '.taskboard'\n"
    "        _d.mkdir(parents=True, exist_ok=True)\n        (_d / 'tray.json').write_text('[]')\n")], [6606], g)
M("LLR-5802.1", "parse a markup-off message with the toolkit's markup, errors propagating", TR, [
    ("    if markup:\n        try:", "    if True:\n        try:"),
    ("        except Exception:\n            text = str(message)\n", "        except KeyError:\n            text = str(message)\n")],
  [6607], g)
M("LLR-5802.2", "keep the raw message", TR, [("            text = to_content(text).plain", "            text = text")],
  [6608], g)
M("LLR-5802.3", "let MarkupError propagate", TR, [(
    "        except Exception:\n            text = str(message)\n", "        except KeyError:\n            text = str(message)\n")],
  [6609], g)
M("LLR-5802.4", "keep the newlines", TR, [(
    '    return " · ".join(" ".join(ln.split()) for ln in lines if ln.split())',
    '    return "\\n".join(" ".join(ln.split()) for ln in lines if ln.split())')], [6610], g)
M("LLR-5802.5a", "keep 5000 cells (raise the cap)", TR, [("NOTICE_TEXT_MAX = 1000 ", "NOTICE_TEXT_MAX = 100000 ")],
  [6611], g)
M("LLR-5802.5b", "cut only the text, not the source", TR, [(
    "    return clip(one_line(title), NOTICE_TEXT_MAX)", "    return one_line(title)")], [6611], g)
M("LLR-5802.6a", "cut with len() (slice) instead of cells", TR, [(
    "out.append_text(_distribute(clip(body, room - fixed), body_pieces))",
    "out.append_text(_distribute(body[:room - fixed], body_pieces))")], [6612], g)
M("LLR-5802.6b", "paint a 2-cell warning glyph", TR, [(
    '"warning": ("!", "amber")', '"warning": ("⚠️", "amber")')], [6612], g)
M("LLR-5803.1a", "toast row at the last row (not H-3 on the clock seat)", TR, [(
    "2 if clock_seat else 0", "0")], [6613], g)
M("LLR-5803.1b", "toast outcomes too", AP, [(
    "        self.tray.record(Notice(at=datetime.now(), severity=\"outcome\", source=\"\",",
    "        self._show_toast(lambda room, main: toast_row(\"outcome\", \"\", kept_text(text, False), room, main))\n"
    "        self.tray.record(Notice(at=datetime.now(), severity=\"outcome\", source=\"\",")], [6613], g)
M("LLR-5803.1c", "keep the toast 5 s", TR, [("TOAST_SECONDS = 6 ", "TOAST_SECONDS = 5 ")], [6613], g)
M("LLR-5803.1d", "keep the toast across a resize", TR, [(
    "        if self.deadline is not None and tuple(size) != self._size_at_show:", "        if False:")], [6613], g)
M("LLR-5803.2a", "drop the `  · y ` hint on the main screen", TR, [(
    'TOAST_SUFFIX = "  · y "', 'TOAST_SUFFIX = " "')], [6614], g)
M("LLR-5803.2b", "draw the hint on a modal", AP, [(
    "row = row_for(toast_room(width, self._clock_cells()), len(stack) == 1)",
    "row = row_for(toast_room(width, self._clock_cells()), True)")], [6614], g)
M("LLR-5803.3a", "old toast width min(60, W // 2)", TR, [(
    "    return max(1, max(width - clock_cells - 1, min(TOAST_MIN, width - LEAD_CELLS - 1)))",
    "    return max(1, min(60, width // 2))")], [6615], g)
M("LLR-5803.3b", "let the toast reach column 0 at 80", TR, [(
    "min(TOAST_MIN, width - LEAD_CELLS - 1)", "width")], [6615], g)
M("LLR-5803.4", "cut the whole row (lose the hint)", TR, [(
    "    fixed = vis(prefix) + vis(suffix)\n    if room >= fixed + 1:", "    fixed = vis(prefix) + vis(suffix)\n    if False:")],
  [6616], g)
M("LLR-5803.5a", "queue B after A", AP, [(
    "            line.show_row(row, clock_seat, top)\n",
    "            if not line.display:\n                line.show_row(row, clock_seat, top)\n")], [6617], g)
M("LLR-5803.5b", "one row per screen (do not end the other screens' rows)", AP, [(
    "                    line.expire()\n            width = top.size.width or self.size.width",
    "                    pass\n            width = top.size.width or self.size.width")], [6617], g)
M("LLR-5803.6", "paint y in the accent", TR, [(
    "(\"y\", f\"bold {HEX['bright']}\")]\n    rest", "(\"y\", HEX['accent'])]\n    rest")], [6618], g)
M("LLR-5803.7", "mount the toast docked in the default layer", TR, [("        layer: _loading;\n", "")], [6619], g)
M("LLR-5803.8", "query the screen unguarded", AP, [
    ("            stack = self.screen_stack\n            if not stack:\n                return\n            top = stack[-1]\n",
     "            stack = [self.screen]\n            top = stack[-1]\n"),
    ("        except Exception as exc:       # a toast row never breaks the call that raised it",
     "        except KeyError as exc:       # a toast row never breaks the call that raised it")], [6620], g)
M("LLR-5803.9", "drop the rule that hides the toolkit toast", AP, [(
    "    Toast { visibility: hidden; }", "    Toast { visibility: visible; }")], [6621, 6622], g)
M("LLR-5804.1", "one form at every width", RI, [(
    "    if width >= 150:\n        p1, p2, p3", "    if True:\n        p1, p2, p3")], [6623], g)
M("LLR-5804.2a", "draw `▲ 0 without follow-up`", RI, [(
    "    if n > 0:\n        head = p1[", "    if True:\n        head = p1[")], [6624], g)
M("LLR-5804.2b", "draw `y notices` on the stand-in", AP, [(
    "y_part = rows and bool(stack) and screen is stack[0]", "y_part = bool(rows)")], [6624], g)
NA("LLR-5804.3a", "paint the counter inside #statusline (TC-6625)",
   "structural variant (merging two widgets) has no minimal edit; the two other variants of this NC are run", g)
M("LLR-5804.3b", "give the outcome the whole row", RI, [(
    "    StatusLine {\n        height: 1;\n        width: 1fr;", "    StatusLine {\n        height: 1;\n        width: 100%;")],
  [6625, 6627], g)
M("LLR-5804.3c", "give the counter its own row", RI, [(
    "    StatusRow {\n        height: 1;", "    StatusRow {\n        height: 2;")], [6625, 6627], g)
M("LLR-5804.4", "the `new` part in the accent", RI, [(
    "        out.append(p2, style=f\"bold {HEX['bright']}\")", "        out.append(p2, style=HEX['accent'])")],
  [6626], g)
M("LLR-5804.5a", "repaint only at the next outcome", AP, [(
    "        self._repaint_counter()\n        if not self._tray_open:\n            return",
    "        if not self._tray_open:\n            return")], [6628], g)
M("LLR-5804.5b", "repaint only the main screen's counter", AP, [(
    "        for screen in self.screen_stack:\n            for counter in screen.query(Counter):",
    "        for screen in self.screen_stack[:1]:\n            for counter in screen.query(Counter):")],
  [6628], g)
M("LLR-5804.6", "keep screen width - 11", AP, [(
    "        width = outcome_room(self.screen.size.width - 2,\n                             self._counter_text(self.screen).cell_len) - 9",
    "        width = self.screen.size.width - 11")], [6675], g)
M("LLR-5805.1", "count every notice as new", TR, [(
    "        return sum(1 for n in self.notices if not n.seen)", "        return len(self.notices)")], [6629], g)
M("LLR-5805.2", "record outcomes unseen", AP, [("undo=undo, seen=True))", "undo=undo, seen=False))")],
  [6630], g)
M("LLR-5805.3", "mark seen on close only", AP, [
    ("        self._tray_read(full=True)\n        self.tray.mark_seen()\n        self._tray_open = True",
     "        self._tray_read(full=True)\n        self._tray_open = True"),
    ("    def _tray_close(self) -> None:\n        self._tray_open = False\n",
     "    def _tray_close(self) -> None:\n        self._tray_open = False\n        self.tray.mark_seen()\n")], [6631], g)
M("LLR-5805.4", "record a notice unseen while the panel is open", AP, [(
    "seen=self._tray_open)", "seen=False)")], [6632], g)
M("LLR-5806.1", "read only the open board", AP, [(
    "        else:\n            board, state = read_board_quiet(e.path)\n        lanes.append((e.name, e.color, board, state))\n    if app.board_id is None:",
    "        else:\n            continue\n        lanes.append((e.name, e.color, board, state))\n    if app.board_id is None:")],
  [6633, 6634], g)
M("LLR-5806.2", "list a roadblock due tomorrow", TR, [(
    "if rb.silent_days is None and rb.next != today.isoformat():", "if rb.silent_days is None and rb.next is None:")],
  [6635], g)
M("LLR-5806.3", "skip bad boards silently", TR, [(
    '            bad.append(BadBoard(_flat(name), state or "file unreadable"))\n            continue\n',
    "            continue\n")], [6636], g)
M("LLR-5806.4a", "read other boards through Board.load", AP, [(
    "        else:\n            board, state = read_board_quiet(e.path)\n        lanes.append((e.name, e.color, board, state))\n    if app.board_id is None:",
    "        else:\n            board, state = Board.load(Path(e.path)), \"\"\n        lanes.append((e.name, e.color, board, state))\n    if app.board_id is None:")],
  [6637], g)
M("LLR-5806.4b", "read only at start (no read after a board switch)", AP, [(
    "        if self._tray_reads == reads and self._followup_noticed:\n            self._tray_read(full=True)",
    "        if False:\n            self._tray_read(full=True)")], [6637], g)
M("LLR-5806.5", "recount only on `y`", AP, [(
    "            self._tray_read(full=False)     # the open board recounted from memory (LLR-5806.5)", "            pass")],
  [6638], g)
M("LLR-5807.1", "show the start toast under the home", AP, [(
    "        if not any(isinstance(sc, BoardsHome) for sc in self.screen_stack):\n            self._notify_followups()",
    "        self._notify_followups()")], [6639], g)
M("LLR-5807.2", "keep incG4's toolkit notify(timeout=60)", AP, [(
    "        if n:\n            self._show_toast(lambda room, main: start_toast_row(n, room, main))",
    "        if n:\n            super().notify('x', title=f\"{n} roadblock{'s' if n != 1 else ''} without follow-up\", timeout=60)\n"
    "            self._show_toast(lambda room, main: start_toast_row(n, room, main))")], [6640, 6641], g)
M("LLR-5807.3", "start toast for bad boards alone", AP, [(
    "        n = len(self._tray_live.silent)\n        if n:", "        n = len(self._tray_live.silent) + len(self._tray_live.bad)\n        if n:")],
  [6642], g)
M("LLR-5808.1", "leave y unbound", KM, [(
    '    Key("y", "y", "tray", "Notices", group="misc", bar=False),\n', "")], [6643], g)
M("LLR-5808.2", "esc reaches the board first", AP, [(
    "        if self._tray_active():\n            self._tray_close()\n            return\n        if self.view_mode == \"setup\":\n            self.action_setup_exit()",
    "        if self._tray_active() and self.focused_project_id is None and not self.search_query:\n"
    "            self._tray_close()\n            return\n        if self.view_mode == \"setup\":\n            self.action_setup_exit()")],
  [6644], g)
M("LLR-5808.3", "bind y with priority", KM, [(
    'Key("y", "y", "tray", "Notices", group="misc", bar=False)', 'Key("y", "y", "tray", "Notices", priority=True, group="misc", bar=False)')],
  [6645, 6647], g)
M("LLR-5808.4", "bar=True", KM, [(
    'Key("y", "y", "tray", "Notices", group="misc", bar=False)', 'Key("y", "y", "tray", "Notices", group="misc", bar=True)')],
  [6646], g)
M("LLR-5808.5", "bind Y", KM, [(
    'Key("y", "y", "tray", "Notices", group="misc", bar=False)', 'Key("Y", "Y", "tray", "Notices", group="misc", bar=False)')],
  [6648], g)
M("LLR-5809.1", "dock at full height", AP, [(
    "panel.styles.height = max(1, size.height - 3)", "panel.styles.height = size.height")], [6649, 6650], g)
M("LLR-5809.2", "keep the 56-column side panel at 80", AP, [(
    "panel, side = self._tray_panel(), size.width >= PANEL_SIDE_MIN", "panel, side = self._tray_panel(), True")],
  [6651], g)
M("LLR-5809.3", "decide side or full only at open", AP, [(
    "        if self._tray_open:\n            self._tray_place(event.size)", "        if self._tray_open:\n            pass")],
  [6652], g)
M("LLR-5810.1", "omit esc from the title", TR, [('"↑↓ ↵ go · y esc close"', '"↑↓ ↵ go · y close"')], [6653], g)
M("LLR-5810.2", "list notices oldest first", TR, [(
    "        for n in notices:\n            add(_notice_lines(", "        for n in reversed(notices):\n            add(_notice_lines(")],
  [6654], g)
M("LLR-5810.3", "print @ for no owner", TR, [('owner=f"@{owner}" if owner else "no owner",', 'owner=f"@{owner}",')],
  [6655], g)
M("LLR-5810.4", "always HH:MM", TR, [(
    '    return hhmm if n.at.date() == today else f"{entries.mon_d(n.at.date())} {hhmm}"', "    return hhmm")],
  [6656], g)
M("LLR-5810.5", "never expand the cursor notice", TR, [(
    "    if not on:\n        text = clip(body, room - vis(suffix)) + suffix", "    if True:\n        text = clip(body, room - vis(suffix)) + suffix")],
  [6657], g)
M("LLR-5810.6", "` · u undo` on every outcome", TR, [(
    '    suffix = UNDO_SUFFIX if undo_shown else ""', '    suffix = UNDO_SUFFIX if n.severity == "outcome" else ""')],
  [6658], g)
M("LLR-5810.7", "cursor on the accent", TR, [(
    '        t.stylize(f"on {CURSOR_BG}")', "        t.stylize(f\"on {HEX['accent']}\")")], [6659], g)
M("LLR-5811.1", "wrap the cursor around", AP, [(
    "        self._tray_cursor = max(0, min(n - 1, self._tray_cursor + delta)) if n else 0",
    "        self._tray_cursor = (self._tray_cursor + delta) % n if n else 0")], [6660, 6662], g)
M("LLR-5811.2", "keep the last cursor on open", AP, [(
    "        self._tray_open = True\n        self._tray_cursor = 0\n", "        self._tray_open = True\n")],
  [6661], g)
M("LLR-5811.3", "scroll the title away", TR, [("    return [0] + body[top:top + room]", "    return body[top:top + room]")],
  [6663], g)
M("LLR-5811.4", "keep the index, not the row", AP, [(
    "        if key in keys:\n            self._tray_cursor = keys.index(key)", "        if False and key in keys:\n            self._tray_cursor = keys.index(key)")],
  [6664], g)
M("LLR-5811.5", "select on click without the jump", AP, [(
    "        self._tray_cursor = row\n        self._tray_refresh_panel()\n        self._tray_jump(row)\n",
    "        self._tray_cursor = row\n        self._tray_refresh_panel()\n")], [6665], g)
M("LLR-5811.6", "swallow every key while the panel is open", AP, [(
    '        if action == "tray":\n            # `y` is the tray\'s only on the main screen',
    '        if getattr(self, "_tray_open", False) and action not in ("tray", "cursor", "details", "focus_exit"):\n'
    '            return False\n        if action == "tray":\n            # `y` is the tray\'s only on the main screen')],
  [6666], g)
M("LLR-5811.7", "close before details (enter opens details, not the jump)", AP, [(
    "            self._tray_jump(self._tray_cursor)\n            return\n", "            self._tray_close()\n")],
  [6676], g, note="only the second half of the NC; the first half (action run with the panel open) is covered by the same test")
M("LLR-5812.1", "close the panel after any jump", AP, [(
    '            refuse(f"{label} is not drawn in the gantt")\n        if self._tray_open and self.size.width < PANEL_SIDE_MIN:',
    '            refuse(f"{label} is not drawn in the gantt")\n        if self._tray_open:')], [6667, 6668], g)
M("LLR-5812.2", "skip the board switch", AP, [(
    "            self.switch_board(entry.id)\n            if self.board_id != entry.id:", "            if self.board_id != entry.id:")],
  [6669], g)
M("LLR-5813.1", "open the board through Board.load", AP, [(
    "        where = Path(target.board_path)\n        if where != Path(self.board.path):",
    "        where = Path(target.board_path)\n        Board.load(where)\n        if where != Path(self.board.path):")],
  [6670], g)
M("LLR-5813.2a", "look the board up by name", AP, [(
    "entry = next((e for e in self.registry.active() if Path(e.path) == where), None)",
    "entry = next((e for e in self.registry.active() if e.name == name), None)")], [6671], g)
M("LLR-5813.2b", "say 'no longer one of your boards' for the --open board", AP, [(
    "                if self._unlisted_path is not None and Path(self._unlisted_path) == where:", "                if False:")],
  [6671], g)
M("LLR-5813.2c", "compare path strings", AP, [(
    "if Path(e.path) == where), None)", "if str(e.path) == target.board_path), None)")], [6671], g)
M("LLR-5813.3", "call the shipped task jump unguarded", AP, [(
    "            if board.task_by_id(target.id) is None:", "            if False:")], [6672], g)
M("LLR-5813.4", "say nothing on a refusal", AP, [(
    '            self.notify(message, title="Notices", severity="warning", markup=False)', "            pass")], [6673], g)
M("LLR-5813.5", "say `Nothing to go to`", AP, [(
    '        target = None if kind == "bad" else (obj.target)\n        if target is None:\n            return',
    '        target = None if kind == "bad" else (obj.target)\n        if target is None:\n'
    '            self.notify("Nothing to go to", title="Notices", severity="warning", markup=False)\n            return')],
  [6674], g)

# ==============================================================================================
SRC_DIRS = ["taskboard", "tests"]
KEEP_FILES = ["pyproject.toml", "README.md", "REQUIREMENTS.md"]


def tests_for(m: dict) -> list[str]:
    pool = P0_FILES if m["group"] == "P0" else P1_FILES
    found = []
    for f in pool:
        text = (REPO / f).read_text(encoding="utf-8").lower()
        if any(f"tc_{n}" in text for n in m["tcs"]):
            found.append(f)
    return found


def k_expr(m: dict) -> str:
    return " or ".join(f"TC_{n}" for n in m["tcs"])


def validate() -> list[str]:
    bad = []
    cache: dict[str, str] = {}
    for m in MUTANTS:
        if m.get("na"):
            continue
        text = cache.setdefault(m["file"], (REPO / m["file"]).read_text(encoding="utf-8"))
        for old, _new in m["edits"]:
            n = text.count(old)
            if n != 1:
                line = "?" if n == 0 else text[:text.index(old)].count("\n") + 1
                bad.append(f"{m['req']}: anchor matches {n}x (line {line}): {old[:70]!r}")
        if not tests_for(m):
            bad.append(f"{m['req']}: no test file mentions TC {m['tcs']}")
    return bad


def anchor_line(m: dict) -> str:
    text = (REPO / m["file"]).read_text(encoding="utf-8")
    old = m["edits"][0][0]
    return f"{m['file'].split('/')[-1]}:{text[:text.index(old)].count(chr(10)) + 1}"


def prepare(tree: Path) -> None:
    if tree.exists():
        shutil.rmtree(tree)
    tree.mkdir(parents=True)
    ign = shutil.ignore_patterns("__pycache__", "*.pyc")
    for d in SRC_DIRS:
        shutil.copytree(REPO / d, tree / d, ignore=ign)
    for f in KEEP_FILES:
        shutil.copy2(REPO / f, tree / f)
    os.symlink(REPO / ".dev-flow", tree / ".dev-flow")      # read-only inputs of the fixtures
    for d in ("docs", "tools", "brand"):
        if (REPO / d).exists():
            os.symlink(REPO / d, tree / d)


def run_one(m: dict, tree: Path, pristine_cache: dict) -> dict:
    res = {"req": m["req"], "nc": m["nc"], "group": m["group"], "note": m["note"]}
    if m.get("na"):
        res.update(result="NOT-APPLICABLE", anchor="-", tests="-", seconds=0)
        return res
    src = tree / m["file"]
    pristine = pristine_cache[m["file"]]
    text = pristine
    for old, new in m["edits"]:
        text = text.replace(old, new, 1)
    files = tests_for(m)
    res.update(anchor=anchor_line(m), tests=" ".join(f.split("/")[-1] for f in files) + f" -k '{k_expr(m)}'")
    src.write_text(text, encoding="utf-8")
    t0 = time.time()
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4home-"), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        comp = subprocess.run([PY, "-c", "import sys;compile(open(sys.argv[1]).read(), sys.argv[1], 'exec')", str(src)],
                              capture_output=True, text=True)
        if comp.returncode != 0:
            res.update(result="COMPILE-ERROR", seconds=0, detail=comp.stderr[-300:])
            return res
        try:
            p = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", "-rf", "-x",
                                *files, "-k", k_expr(m)],
                               cwd=tree, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            res.update(result="TIMEOUT", seconds=round(time.time() - t0, 1))
            return res
        out = p.stdout
        fails = re.findall(r"^FAILED (\S+)", out, re.M)
        if p.returncode == 1:
            res.update(result="KILLED", detail=(fails[0].split("::", 1)[-1][:90] if fails else ""))
        elif p.returncode == 0:
            res.update(result="SURVIVED", detail=out.strip().splitlines()[-1][:90])
        else:
            res.update(result=f"ERROR(exit {p.returncode})", detail="\n".join(out.strip().splitlines()[-3:])[:200])
        res["seconds"] = round(time.time() - t0, 1)
        return res
    finally:
        src.write_text(pristine, encoding="utf-8")
        shutil.rmtree(env["HOME"], ignore_errors=True)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    bad = validate()
    print(f"{len(MUTANTS)} mutants ({sum(1 for m in MUTANTS if m.get('na'))} n-a); anchors failed: {len(bad)}")
    for b in bad:
        print("  ANCHOR-MISSING", b)
    if mode == "validate" or bad:
        return 2 if bad else 0
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    todo = [m for m in MUTANTS if (only is None or m["req"] in only)]
    done: dict[str, dict] = {}
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        done = {r["req"]: r for r in json.loads(OUT_JSON.read_text())}
    pristine_cache = {f: (REPO / f).read_text(encoding="utf-8") for f in {m["file"] for m in MUTANTS if m["file"]}}
    lock = threading.Lock()

    def flush():
        OUT_JSON.write_text(json.dumps(list(done.values()), indent=1, ensure_ascii=False))

    def phase(batch: list[dict], n: int):
        trees = [SCRATCH / f"w{i}" for i in range(n)]
        with ThreadPoolExecutor(n) as ex:
            list(ex.map(prepare, trees))
        free = list(trees)
        sem = threading.Semaphore(n)

        def job(m):
            with sem:
                with lock:
                    tree = free.pop()
                try:
                    r = run_one(m, tree, pristine_cache)
                finally:
                    with lock:
                        free.append(tree)
            with lock:
                done[m["req"]] = r
                flush()
                print(f"{r['result']:9s} {m['req']:12s} {r.get('seconds', 0):6}s  {m['nc'][:50]}", flush=True)

        with ThreadPoolExecutor(n) as ex:
            list(ex.map(job, batch))

    par = [m for m in todo if not m["serial"] and m["req"] not in done]
    ser = [m for m in todo if m["serial"] and m["req"] not in done]
    if par:
        phase(par, workers)
    if ser:
        phase(ser, 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
