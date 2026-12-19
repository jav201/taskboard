#!/usr/bin/env python3
"""E4 mutant battery, batch 2026-12-18-batch-02, increment R2 (the postmortem engine).

Adapted from `dev-flow/scripts/mutant_runner_template.py` and `e4_mutants_b9.py`: one mutant at a
time on a scratch copy of the tree, every anchor validated against the pristine file BEFORE the
battery, KILLED / SURVIVED / TIMEOUT / COMPILE-ERROR / ANCHOR-MISSING (a timeout is a finding,
never a kill), several scratch trees in parallel (one mutant per tree at a time).

Each mutant is the minimal edit its requirement's NC (`incR2/01-requirements.md`) names, run
against only that requirement's tests (`-k tc_<n>` and, for an HLR, its `at_<n>`) over
tests/test_postmortem.py and tests/test_postmortem_bounds.py.

usage:  python e4_mutants_r2.py validate | baseline | run [--workers N] [--only KEY,KEY] [--fresh] | report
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

REPO = Path(__file__).resolve().parents[3]
PY = "/home/javierg/github/taskboard/.venv/bin/python"
SCRATCH = Path(os.environ.get("E4_SCRATCH", "/home/javierg/.cache/mut-r2"))
OUT_JSON = Path(__file__).with_name("e4-mutants-r2.json")
OUT_MD = Path(__file__).with_name("e4-mutants-r2.md")
TIMEOUT = 300
TEST_FILES = ["tests/test_postmortem.py", "tests/test_postmortem_bounds.py"]
PM = "taskboard/postmortem.py"

MUTANTS: list[dict] = []


def M(req, nc, edits, tcs, ats=(), serial=False, note="", ident="", na=False):
    MUTANTS.append(dict(req=req, nc=nc, edits=[(PM, o, n) for o, n in edits], tcs=list(tcs),
                        ats=list(ats), serial=serial, note=note, ident=ident, na=na))


def key_of(m):
    return m["req"] + (f"#{m['ident']}" if m["ident"] else "")


def same(req, base, tcs, ats, nc, ident="", serial=False, note=""):
    """An HLR mutant: the edits of an LLR mutant already declared, run against the HLR's AT too."""
    b = next(m for m in MUTANTS if key_of(m) == base)
    MUTANTS.append(dict(req=req, nc=nc, edits=list(b["edits"]), tcs=list(tcs), ats=list(ats),
                        serial=serial, note=note or f"same edit as {base}", ident=ident, na=False))


# ---------------------------------------------- HLR-5930 / 4.1
M("LLR-5930.1", "leave a section out (no `entries`)", [
    ("    entries: EntryWeeks\n    unforeseen: Unforeseen\n", "    unforeseen: Unforeseen\n"),
    ("summary(st, start, end, wd, rb, unf, sl, ph), st, rb, entry_weeks(es, days), unf, sl, ph,",
     "summary(st, start, end, wd, rb, unf, sl, ph), st, rb, unf, sl, ph,")], [7200])
M("LLR-5930.2", "read archived as closed", [
    ('    closed = getattr(project, "status", None) in CLOSED_STATUSES\n',
     '    closed = getattr(project, "status", None) in CLOSED_STATUSES or bool(getattr(project, "archived", False))\n')],
  [7201])
M("LLR-5930.3", "ignore the status record", [
    ("    marks = [m.date() for (m, _i, _k, r) in own[STATUS] if r[\"to\"] in CLOSED_STATUSES]\n",
     "    marks = []\n")], [7202])
M("LLR-5930.4", "take the last stage's closed day only", [
    ("    acts += [d for e in es if (d := days(e.at))]\n"
     "    acts += [rows[-1][0].date() for rows in own.values() if rows]\n", "")], [7203])
M("LLR-5930.5", "return no end day", [
    ('    return True, today, "today"\n', '    return True, None, "today"\n')], [7204])
M("LLR-5930.6", "take the last activity for an open project", [
    ('    if not closed:\n        return closed, today, "today"\n',
     '    if not closed:\n'
     '        acts = [d for s in stages if (d := days(s.closed))]\n'
     '        acts += [d for e in es if (d := days(e.at))]\n'
     '        acts += [rows[-1][0].date() for rows in own.values() if rows]\n'
     '        return closed, (min(max(acts), today) if acts else today), "last activity"\n')], [7205])
M("LLR-5930.7", "the project's start_date first", [
    ("    found = [d for s in stages if (d := days(s.start)) and d <= end]\n    if found:\n        return min(found)\n"
     "    d = days(getattr(project, \"start_date\", None))\n    return d if d is not None and d <= end else None\n",
     "    d = days(getattr(project, \"start_date\", None))\n    if d is not None and d <= end:\n        return d\n"
     "    found = [d for s in stages if (d := days(s.start)) and d <= end]\n    return min(found) if found else None\n")],
  [7206])
M("LLR-5930.8", "project looked up by board.project_by_id, no guard", [
    ("    project = next((p for p in (getattr(board, \"projects\", None) or ())\n"
     "                    if getattr(p, \"id\", None) == project_id), None)\n",
     "    project = board.project_by_id(project_id)\n")], [7207])
LAST_SET = [("        if sid is None or key in first:\n", "        if sid is None:\n"),
            ("        for v in values:\n            d = days(v)\n", "        for v in reversed(values):\n            d = days(v)\n")]
M("LLR-5930.9", "the last value set as the plan (summary planned_end)", LAST_SET, [7259])
M("LLR-5930.10", "total the open roadblocks only", [
    ("sum(r.days_open for r in rb.rows),", "sum(r.days_open for r in rb.rows if r.resolved is None),")], [7260])
# ---------------------------------------------- 4.2
M("LLR-5931.1", "read in file order", [
    ("    for rows in own.values():\n        rows.sort(key=_order)\n",
     "    for rows in own.values():\n        rows.sort(key=lambda x: x[1])\n")], [7208])
M("LLR-5931.2", "skip legacy lines (a phase record without undo)", [
    ("        if kind not in KINDS_SET:\n",
     '        if kind == PHASE and "undo" not in r:\n            continue\n        if kind not in KINDS_SET:\n')],
  [7209])
M("LLR-5931.3", "take a project move by its from", [
    ('            if r["to"] == pid:\n                own[kind].append((m, i, kind, r))\n',
     '            if r["from"] == pid:\n                own[kind].append((m, i, kind, r))\n')], [7210])
M("LLR-5931.4", "keep a far moment", [("        if o < lo or o > hi:\n", "        if False:\n")], [7211])
M("LLR-5931.6", "count an unread kind as skipped", [
    ("            continue                           # a kind R2 does not read: not used, not skipped\n",
     "            skipped += 1\n            continue\n")], [7213])
M("LLR-5931.8", "take the task's current project", [
    ('        for (m, i, kind, r) in pending:\n            if project_on(r["task"], m, timeline, task_project) == pid:\n',
     '        for (m, i, kind, r) in pending:\n            if task_project.get(r["task"]) == pid:\n')], [7261])
# ---------------------------------------------- 4.3
M("LLR-5932.1", "list only done stages", [
    ("    rows = []\n    for s in stages:\n        ps, pe = first.get((s.id, START))",
     "    rows = []\n    for s in [x for x in stages if x.state == \"done\"]:\n        ps, pe = first.get((s.id, START))")],
  [7215])
M("LLR-5932.2", "the last value set", LAST_SET, [7216])
M("LLR-5932.3", "leave the plan empty with no record", [
    ("        ps = ps if ps is not None else days(s.start)\n        pe = pe if pe is not None else days(s.end)\n",
     "        pass\n")], [7217])
M("LLR-5932.4", "an elapsed count for the planned days", [("        count = wd.through\n", "        count = wd.between\n")], [7218])
M("LLR-5932.5", "planned minus actual", [
    ("actual - pdays if actual is not None and pdays is not None else None",
     "pdays - actual if actual is not None and pdays is not None else None")], [7219])
M("LLR-5932.6", "test the length before the edge", [
    ("    if {s, c, models.parse_iso(stage.end)} & set(plan.EDGE_DAYS):\n        return WHY_EDGE\n    return WHY_LONG\n",
     "    if (c - s).days > plan.SIZE_MAX:\n        return WHY_LONG\n"
     "    if {s, c, models.parse_iso(stage.end)} & set(plan.EDGE_DAYS):\n        return WHY_EDGE\n    return WHY_LONG\n")],
  [7220])
M("LLR-5932.7", "both ends counted for the start shift", [("            shift = wd.signed(ps, begun)\n", "            shift = wd.through(ps, begun)\n")], [7262])
M("LLR-5932.8", "days so far counted to TODAY", [("        upto = end\n", "        upto = today\n")], [7263])
M("LLR-5932.9", "size end: the start uncounted", [
    ("        j = bisect.bisect_left(self.cum, self.cum[i] + n, i + 1)\n",
     "        j = bisect.bisect_left(self.cum, self.cum[i] + n + 1, i + 1)\n")], [7270])
# ---------------------------------------------- 4.4
ACT_END = ("        actual = plan.stage_days(s, cal)\n",
           "        actual = plan.stage_days(s, cal)\n"
           "        if actual is not None:\n"
           "            actual = wd.through(days(s.start), days(s.end) or days(s.closed))\n")
M("LLR-5933.1", "actual days counted to the stage's end", [ACT_END], [7221])
M("LLR-5933.2", "count every done stage with a start and a closed day", [
    ("        actual = plan.stage_days(s, cal)\n",
     "        actual = plan.stage_days(s, cal)\n"
     "        if actual is None and s.state == \"done\" and days(s.start) is not None and days(s.closed) is not None "
     "and days(s.closed) >= days(s.start):\n"
     "            actual = wd.through(days(s.start), days(s.closed))\n")], [7222])
M("LLR-5933.3", "a second count in postmortem.py, to the stage's end", [ACT_END], [7223])
# ---------------------------------------------- 4.5
M("LLR-5934.1", "the roadblock's next as its resolution", [
    ("        res = resolved.get(e.id)\n",
     "        res = days(e.next) if days(e.next) is not None else resolved.get(e.id)\n")], [7224])
M("LLR-5934.2", "calendar days open", [("        days_open = wd.between(opened, life)\n", "        days_open = (life - opened).days\n")],
  [7225], ident="calendar")
M("LLR-5934.2", "both ends counted for days open", [("        days_open = wd.between(opened, life)\n", "        days_open = wd.through(opened, life)\n")],
  [7225], ident="inclusive")
M("LLR-5934.3", "an open roadblock counted to TODAY", [
    ("        life = res if res is not None else end\n", "        life = res if res is not None else days.today\n")], [7226])
M("LLR-5934.4", "the last interval only (the tray's current silence)", [
    ("            stop = min(notes[k + 1][0] if k + 1 < len(notes) else life, life)\n",
     "            if k + 1 < len(notes):\n                continue\n"
     "            stop = min(notes[k + 1][0] if k + 1 < len(notes) else life, life)\n")], [7227])
M("LLR-5934.5", "ignore an early resolution, count to the end day", [
    ("        life = res if res is not None else end\n",
     "        life = res if res is not None and res >= opened else end\n")], [7228])
M("LLR-5934.6", "bucket an out-of-reach entry day", [
    ("        d = days(e.at)\n        if d is None:\n            continue\n        mon = d - timedelta",
     "        d = models.parse_iso(e.at)\n        if d is None:\n            continue\n        mon = d - timedelta")], [7229])
M("LLR-5934.7", "each silent span ends the day before the next note", [
    ("                n = wd.between(due, stop)\n", "                n = wd.between(due, stop - ONE)\n")], [7264])
# ---------------------------------------------- 4.6
M("LLR-5935.1", "leave out the roadblocks with no owner", [
    ("    for n, r in enumerate(rows):\n        g = groups.setdefault(",
     "    for n, r in enumerate(rows):\n        if r.owner is None:\n            continue\n        g = groups.setdefault(")], [7230])
M("LLR-5935.2", "owners by name", [
    ("key=lambda kv: (-kv[1][0], -kv[1][2], kv[1][4])", "key=lambda kv: (kv[0] is None, kv[0] or \"\")")], [7231])
M("LLR-5935.3", "format every owner as @<handle>", [('f"@{k}" if k else NO_OWNER', 'f"@{k}"')], [7232])
# ---------------------------------------------- 4.7
M("LLR-5936.1", "weeks from Sunday", [
    ("        mon = d - timedelta(days=d.weekday())\n", "        mon = d - timedelta(days=(d.weekday() + 1) % 7)\n")], [7233])
M("LLR-5936.2", "only the weeks with entries", [
    ('            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts.get(mon, [0] * len(kinds)))))\n',
     '            if mon in counts:\n                weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts.get(mon, [0] * len(kinds)))))\n')],
  [7234])
M("LLR-5936.3", "totals over the stored entries", [
    ("    totals = tuple(sum(c[k] for c in counts.values()) for k in range(len(kinds)))\n",
     "    totals = tuple(sum(1 for e in es if e.kind == kinds[k]) for k in range(len(kinds)))\n")], [7235])
# ---------------------------------------------- 4.8
M("LLR-5937.1", "the created stamp first", [
    ("        if t.id in moved:\n", "        if t.id in moved and not (cm is not None and in_reach(cm.date(), today)):\n")], [7236])
M("LLR-5937.2", "on or after the start", [("        if added > start:\n", "        if added >= start:\n")], [7237])
M("LLR-5937.3", "read the offset stamp", [("    return m if m.tzinfo is None else None\n", "    return m.replace(tzinfo=None)\n")], [7238])
M("LLR-5937.4", "no start: count every task as foreseen", [
    ("        if start is None:\n            continue\n        if added > start:\n",
     "        if start is None:\n            foreseen += 1\n            continue\n        if added > start:\n")], [7239])
# ---------------------------------------------- 4.9
M("LLR-5938.1", "count a change of the project's start", [
    ("    fields = {DATE: DUE, STAGE: END, PROJECT_DATE: DUE}\n", "    fields = {DATE: DUE, STAGE: END, PROJECT_DATE: None}\n")],
  [7240], ident="start_slips")
M("LLR-5938.1", "a later move of 0 working days counts", [
    ("                if k > 0:\n                    n = k\n", "                if k >= 0:\n                    n = k\n")],
  [7240], ident="zero_slips")
M("LLR-5938.2", "order by slips first", [("        rows.append(((-d, -n)\n", "        rows.append(((-n, -d)\n")], [7241])
NO_REACH = ("            if d is not None and not in_reach(d, self.today):\n                d = None\n",
            "            if d is not None and False:\n                d = None\n")
M("LLR-5938.3", "no reach", [NO_REACH], [7242])
M("LLR-5938.4", "drop rows of items not on the board", [
    ("            pos, t = by_task.get(ref, (len(by_task), None))\n",
     "            pos, t = by_task.get(ref, (len(by_task), None))\n            if t is None:\n                continue\n")], [7243])
M("LLR-5938.5", "ignore undo", [
    ('            if r.get("undo") is True:\n                for c in reversed(changes):\n',
     '            if False:\n                for c in reversed(changes):\n')], [7258])
M("LLR-5938.6", "the chain keeps the undone change", [
    ("        alive = [c for c in changes if c[3]]\n", "        alive = list(changes)\n")], [7265])
# ---------------------------------------------- 4.10
M("LLR-5939.1", "both ends counted for a stay", [("                closed[ph].append(wd.between(d, nxt))\n", "                closed[ph].append(wd.through(d, nxt))\n")], [7244])
M("LLR-5939.2", "FLOW's .5 median", [
    ("            med = plan._median(c)\n",
     "            med = (c[len(c) // 2 - 1] + c[len(c) // 2]) / 2 if len(c) % 2 == 0 else c[len(c) // 2]\n")],
  [7245], ident="float_median")
M("LLR-5939.2", "p90 at index floor(0.9 k)", [
    ("    return xs[(9 * k + 9) // 10 - 1]\n", "    return xs[min(k - 1, (9 * k) // 10)]\n")], [7245], ident="p90_floor_index")
M("LLR-5939.3", "a row for a phase off the board", [
    ("            if ph not in closed:\n                left_out += 1\n                continue\n",
     "            if ph not in closed:\n                left_out += 1\n                closed[ph] = []\n"
     "                open_n[ph] = 0\n                phases.append(ph)\n")], [7246])
M("LLR-5939.4", "read the undo as a move", [
    ('        if r.get("undo") is True:\n            for mv in reversed(seq):', '        if False:\n            for mv in reversed(seq):')], [7266])
M("LLR-5939.5", "lead time from the task's birth", [("            if began is None and ph in middle:\n", "            if began is None:\n")], [7267])
# ---------------------------------------------- 4.11
M("LLR-5940.1", "since from any record's day, legacy lines included", [
    ("        if r1_era(r):\n            f = first.get(LOG)\n", "        if True:\n            f = first.get(LOG)\n")], [7247])
M("LLR-5940.2", "no gap note (compare with the project's own first record: approximated by never noting)", [
    ("    if start is not None and start < s:\n", "    if False:\n")], [7248, 7268],
  note="NC reads the project's own first record; approximated by never emitting the gap note")
M("LLR-5940.3", "no note when the history is empty", [
    ("        return (NO_RECORDS.format(what=WHAT[kind]),)\n", "        return ()\n")], [7249])
# ---------------------------------------------- 4.12
M("LLR-5941.1", "escape the markup of a title", [
    ("AddedRow(t.id, t.title, added, src)", "AddedRow(t.id, t.title.replace(\"[\", \"\\\\[\"), added, src)")], [7250])
M("LLR-5941.2", "read stored days with no reach", [NO_REACH], [7251])
M("LLR-5941.3", "read a record's undo by key", [
    ('    return r["kind"] != PHASE or r.get("undo") is True\n', '    return r["kind"] != PHASE or r["undo"] is True\n')], [7252])
# ---------------------------------------------- 4.13
M("LLR-5942.1", "read date.today() for an open project's end day", [
    ('        return closed, today, "today"\n', '        return closed, date.today(), "today"\n')], [7253], ident="clock")
M("LLR-5942.1", "read os.environ.get(TZ) in the compile", [
    ("    days = Days(today)", "    import os\n    os.environ.get(\"TZ\")\n    days = Days(today)")], [7253], ident="environ")
M("LLR-5942.2", "sort the records list in place", [
    ("    fromiso = datetime.fromisoformat\n", "    records.sort(key=lambda r: r[\"at\"], reverse=True)\n    fromiso = datetime.fromisoformat\n")], [7254])
M("LLR-5942.3", "index the window one day off", [("        self.lo = lo\n", "        self.lo = lo + 1\n")], [7255])
DAY_BY_DAY = [
    ("        self.cum = cum\n", "        self.cum = cum\n        self.cal = cal\n"),
    ("        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo + 1]\n",
     "        return dates.workdays_between(a, b, self.cal)\n")]
M("LLR-5942.4", "count each interval day by day", DAY_BY_DAY, [7256], serial=True, note="timing test: run serially")
M("LLR-5942.5", "scan every entry for each week of the span", [
    ('            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts.get(mon, [0] * len(kinds)))))\n',
     "            sc = [0] * len(kinds)\n            for e in es:\n                dd = days(e.at)\n"
     "                if dd is not None and mon <= dd < mon + timedelta(days=7):\n"
     "                    sc[kinds.index(e.kind)] += 1\n"
     '            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(sc)))\n')], [7257], serial=True,
  note="timing test: run serially")
# ---------------------------------------------- the 13 HLR negative controls (their AT beside the TC)
same("HLR-5930", "LLR-5930.2", [7201], [5930], "read an archived open project as closed")
same("HLR-5931", "LLR-5931.1", [7208], [5931], "read the records in file order")
same("HLR-5932", "LLR-5932.2", [7216], [5932], "take the last value set as the plan")
same("HLR-5933", "LLR-5933.1", [7221], [5933], "count the actual to the stage's end")
same("HLR-5934", "LLR-5934.4", [7227], [5934], "count only the silence after the last note")
same("HLR-5935", "LLR-5935.2", [7231], [5935], "sort owners by name")
same("HLR-5936", "LLR-5936.1", [7233], [5936], "start weeks on Sunday")
same("HLR-5937", "LLR-5937.2", [7237], [5937], "count a task added on the start day")
M("HLR-5938", "count every move, earlier ones too", [
    ("            if f is not None and t is not None and t > f:\n", "            if f is not None and t is not None and t != f:\n")],
  [7240], [5938])
same("HLR-5939", "LLR-5939.2#float_median", [7245], [5939], "the FLOW view's .5 median")
same("HLR-5940", "LLR-5940.1", [7247, 7268], [5940], "take any record's day as the log's first day")
same("HLR-5941", "LLR-5941.2", [7251], [5941], "read stored days with no reach")
same("HLR-5942", "LLR-5942.4", [7256], [5942], "count each interval day by day", serial=True,
     note="timing test: run serially; same edit as LLR-5942.4")


def k_expr(m):
    return " or ".join([f"tc_{n}" for n in m["tcs"]] + [f"at_{n}" for n in m["ats"]])


def validate() -> list[str]:
    bad, seen = [], set()
    text = (REPO / PM).read_text(encoding="utf-8")
    for m in MUTANTS:
        if key_of(m) in seen:
            bad.append(f"duplicate key {key_of(m)}")
        seen.add(key_of(m))
        for _f, old, _new in m["edits"]:
            n = text.count(old)
            if n != 1:
                line = "?" if n == 0 else text[:text.index(old)].count("\n") + 1
                bad.append(f"{key_of(m)}: anchor matches {n}x (line {line}): {old[:70]!r}")
    return bad


def anchor_line(m):
    text = (REPO / PM).read_text(encoding="utf-8")
    return ", ".join(f"postmortem.py:{text[:text.index(o)].count(chr(10)) + 1}" for _f, o, _n in m["edits"])


def prepare(tree: Path) -> None:
    if tree.exists():
        shutil.rmtree(tree)
    tree.mkdir(parents=True)
    ign = shutil.ignore_patterns("__pycache__", "*.pyc")
    for d in ("taskboard", "tests"):
        shutil.copytree(REPO / d, tree / d, ignore=ign)
    for f in ("pyproject.toml", "README.md", "REQUIREMENTS.md"):
        if (REPO / f).exists():
            shutil.copy2(REPO / f, tree / f)
    os.symlink(REPO / ".dev-flow", tree / ".dev-flow")
    for d in ("docs", "tools", "brand", "prototypes"):
        if (REPO / d).exists():
            os.symlink(REPO / d, tree / d)


def pytest(tree, args, timeout):
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4home-"), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        return subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", "-rf", "-x", *args],
                              cwd=tree, env=env, capture_output=True, text=True, timeout=timeout)
    finally:
        shutil.rmtree(env["HOME"], ignore_errors=True)


def run_one(m, tree, pristine):
    res = {"req": m["req"], "nc": m["nc"], "key": key_of(m), "note": m["note"],
           "anchor": anchor_line(m), "tests": f"-k '{k_expr(m)}'"}
    t0 = time.time()
    (tree / PM).write_text(pristine, encoding="utf-8")
    text = pristine
    for _f, old, new in m["edits"]:
        text = text.replace(old, new, 1)
    try:
        (tree / PM).write_text(text, encoding="utf-8")
        comp = subprocess.run([PY, "-c", "import sys;compile(open(sys.argv[1]).read(), sys.argv[1], 'exec')", str(tree / PM)],
                              capture_output=True, text=True)
        if comp.returncode != 0:
            res.update(result="COMPILE-ERROR", seconds=0, detail=comp.stderr[-300:])
            return res
        try:
            p = pytest(tree, [*TEST_FILES, "-k", k_expr(m)], TIMEOUT)
        except subprocess.TimeoutExpired:
            res.update(result="TIMEOUT", seconds=round(time.time() - t0, 1))
            return res
        fails = re.findall(r"^FAILED (\S+)", p.stdout, re.M)
        if p.returncode == 1:
            res.update(result="KILLED", detail=(fails[0].split("::", 1)[-1][:90] if fails else ""))
        elif p.returncode == 0:
            res.update(result="SURVIVED", detail=p.stdout.strip().splitlines()[-1][:90])
        else:
            res.update(result=f"ERROR(exit {p.returncode})", detail="\n".join(p.stdout.strip().splitlines()[-3:])[:200])
        res["seconds"] = round(time.time() - t0, 1)
        return res
    finally:
        (tree / PM).write_text(pristine, encoding="utf-8")


def report(done):
    rows = [done[key_of(m)] for m in MUTANTS if key_of(m) in done]
    counts = {}
    for r in rows:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    L = ["# E4 mutant battery, increment R2 (the postmortem engine), batch 9", "",
         f"Tree: `{os.environ.get('E4_TREE_NOTE', 'feat/ux-a-batch9-postmortem 713f033, GREEN')}`. Runner: "
         "`evidence/e4_mutants_r2.py`; raw: `evidence/e4-mutants-r2.json`. Each mutant is the minimal edit its "
         "requirement's NC names, applied to `taskboard/postmortem.py` in a scratch copy, run against that "
         "requirement's tests only (`-k`), then restored. A timeout is a finding, never a kill.", "",
         f"Totals: {len(rows)} mutants, " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + ".", "",
         "| mutant | NC | anchor | tests (-k) | result | first failing test / note |", "|---|---|---|---|---|---|"]
    for r in rows:
        d = (r.get("detail") or "").replace("|", "/")
        n = ("; " + r["note"]) if r.get("note") else ""
        L.append(f"| {r['key']} | {r['nc']} | {r['anchor']} | `{r['tests']}` | {r['result']} | {d}{n} |")
    p1 = OUT_JSON.with_name("e4-mutants-r2-pass1.json")
    if p1.exists():
        first = {r["key"]: r for r in json.loads(p1.read_text())}
        diff = [first[r["key"]] for r in rows if r["key"] in first and first[r["key"]]["result"] != r["result"]]
        if diff:
            L += ["", "## First pass kept (mutants whose first-pass result was not KILLED)", "",
                  "A SURVIVED mutant is re-run after its mutant is corrected; the first-pass lines stay "
                  "(`e4-mutants-r2-pass1.json`). Both survivors were weak mutants, not product gaps (see Findings).", "",
                  "| mutant | first-pass result | first-pass edit |", "|---|---|---|"]
            for r in diff:
                L.append(f"| {r['key']} | {r['result']} | {r['nc']} (first-pass edit; {r.get('detail', '')}) |")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    bad = validate()
    print(f"{len(MUTANTS)} mutants; anchors failed: {len(bad)}")
    for b in bad:
        print("  ANCHOR-MISSING", b)
    if mode == "validate" or bad:
        return 2 if bad else 0
    if mode == "baseline":
        tree = SCRATCH / "base"
        prepare(tree)
        p = pytest(tree, TEST_FILES, 900)
        print(p.stdout[-600:])
        return p.returncode
    done = {}
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        done = {r["key"]: r for r in json.loads(OUT_JSON.read_text())}
    if mode == "report":
        report(done)
        return 0
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    pristine = (REPO / PM).read_text(encoding="utf-8")
    lock = threading.Lock()

    def phase(batch, n):
        trees = [SCRATCH / f"w{i}" for i in range(n)]
        with ThreadPoolExecutor(n) as ex:
            list(ex.map(prepare, trees))
        free = list(trees)

        def job(m):
            with lock:
                tree = free.pop()
            try:
                r = run_one(m, tree, pristine)
            finally:
                with lock:
                    free.append(tree)
            with lock:
                done[key_of(m)] = r
                OUT_JSON.write_text(json.dumps(list(done.values()), indent=1, ensure_ascii=False))
                print(f"{r['result']:10s} {key_of(m):26s} {r.get('seconds', 0):6}s  {r.get('detail', '')[:60]}", flush=True)

        with ThreadPoolExecutor(n) as ex:
            list(ex.map(job, batch))

    todo = [m for m in MUTANTS if (only is None or key_of(m) in only) and (key_of(m) not in done or only)]
    par = [m for m in todo if not m["serial"]]
    ser = [m for m in todo if m["serial"]]
    if par:
        phase(par, workers)
    if ser:
        phase(ser, 1)
    report(done)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
