#!/usr/bin/env python3
"""E4 mutant battery, batch 2026-12-18-batch-01, increments P2 (the Plan view) and P3 (keep).

Adapted from `dev-flow/scripts/mutant_runner_template.py`: the same contract (one mutant at a
time on a scratch copy, every anchor validated against the pristine file BEFORE the battery,
KILLED / SURVIVED / TIMEOUT / ANCHOR-MISSING, a timeout is a finding and never a kill), with
three additions: several scratch trees run in parallel (one mutant per tree at a time), each
mutant names its own product file, and the mutated file is compiled first so a syntax error is
never counted as a kill.

usage:  python e4_mutants_p2p3.py validate
        python e4_mutants_p2p3.py run [--workers N] [--only ID,ID] [--serial-only]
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
SCRATCH = Path("/tmp/e4mut-p23")
OUT_JSON = Path(__file__).with_name("e4-mutants-p2p3.json")
TIMEOUT = 300

TEST_FILES = ["tests/test_plan_view_app.py", "tests/test_plan_view_units.py", "tests/test_plan_keep_app.py",
              "tests/test_plan_keep_units.py", "tests/test_plan_quit_app.py"]

MUTANTS: list[dict] = []
PV, AP, VW, KM, MD = ("taskboard/plan_view.py", "taskboard/app.py", "taskboard/views.py",
                      "taskboard/keymap.py", "taskboard/modals.py")


def M(req, nc, file, edits, tcs, group, serial=False, note=""):
    """edits: (old, new) on `file`, or (file, old, new) for another product file."""
    es = [(e[0], e[1], e[2]) if len(e) == 3 else (file, e[0], e[1]) for e in edits]
    MUTANTS.append(dict(req=req, nc=nc, edits=es, tcs=list(tcs), group=group, serial=serial, note=note))


def NA(req, nc, reason, group):
    MUTANTS.append(dict(req=req, nc=nc, edits=[], tcs=[], group=group, serial=False, note=reason, na=True))


# ================================ P2: the Plan view ==========================================
g = "P2"
M("LLR-5840.1", "resolve by the selected card only", AP, [(
    "        project = self.board.project_by_id(self.focused_project_id)\n        if project is None:\n            task = self.board.task_by_id(self.selected_task_id)",
    "        project = None\n        if project is None:\n            task = self.board.task_by_id(self.selected_task_id)")], [6800], g)
M("LLR-5840.2", "open the Plan from the gantt too", AP, [(
    '        if self.view_mode != "kanban":\n            return refuse(REFUSE_NOT_KANBAN)',
    '        if False:\n            return refuse(REFUSE_NOT_KANBAN)')], [6801], g)
M("LLR-5840.3", "fall back to the first project", AP, [(
    "        if project is None:\n            return refuse(REFUSE_NO_PROJECT)",
    "        if project is None and self.board.projects:\n            project = self.board.projects[0]\n        if project is None:\n            return refuse(REFUSE_NO_PROJECT)")],
  [6802], g)
M("LLR-5840.4", "open the Plan on a staged project", AP, [(
    "        if models.project_stages(project):\n            return refuse(REFUSE_HAS_STAGES",
    "        if False:\n            return refuse(REFUSE_HAS_STAGES")], [6803], g)
M("LLR-5840.5", "skip the lens check", AP, [(
    '        if self._board_wide_refusal("Plan"):', "        if False:")], [6804], g)
M("LLR-5840.6", "keep p on add_project beside the Plan", KM, [(
    '    Key("Q", "Q", "add_project", "New proj", group="misc", bar=False),',
    '    Key("p", "p", "add_project", "New proj", group="misc", bar=False),\n    Key("Q", "Q", "add_project", "New proj", group="misc", bar=False),')],
  [6867], g)
M("LLR-5840.7", "change one hint site only (swimlanes still says p)", VW, [(
    "    if not lanes:\n        lines.append(line(c(fit(\"  (no projects — press 'Q' to add one)\", inner), \"dim\")))",
    "    if not lanes:\n        lines.append(line(c(fit(\"  (no projects — press 'p' to add one)\", inner), \"dim\")))")],
  [6868], g)
M("LLR-5841.1", "drop the ruler's day row", PV, [(
    "head += ruler_texts(ax, today, reading.plan.deadline, reading.schedule.fits, widths, w)",
    "head += ruler_texts(ax, today, reading.plan.deadline, reading.schedule.fits, widths, w)[:1]")],
  [6805], g)
M("LLR-5841.2", "one width tier for every width", PV, [(
    "    if width >= 150:\n        fld, chip = 34, 10", "    if True:\n        fld, chip = 34, 10")], [6806], g)
M("LLR-5841.3", "the field grows with the text", PV, [(
    "max(FIELD_MIN_ROWS, min(lines + 1, height - HEAD_ROWS - BOTTOM_ROWS - FOOT_MIN_ROWS))",
    "max(FIELD_MIN_ROWS, lines + 1)")], [6807], g)
M("LLR-5841.4", "bars from line 1 whatever the scroll", PV, [(
    "        top = int(field.scroll_offset.y)", "        top = 0")], [6808], g)
M("LLR-5841.5", "axis without TODAY", PV, [(
    "    days = [clamp(today)]\n", "    days = []\n")], [6809], g)
M("LLR-5841.6", "_tick updates the default ribbon only", AP, [(
    "            for ribbon in top.query(Ribbon):        # the Plan's clock row (E3-P2-13)",
    "            for ribbon in []:        # the Plan's clock row (E3-P2-13)")], [6810], g)
M("LLR-5841.7", "solo mark as the two-cell flag", PV, [(
    '        parts += [" ", ("!", _st("hd", True))]', '        parts += [" ", ("🚩", _st("hd", True))]')],
  [6811], g)
M("LLR-5841.8", "gantt field unclamped", PV, [(
    "max(GANTT_MIN, width - fld - chip - end - 3)", "width - fld - chip - end - 3")], [6869], g)
M("LLR-5842.1", "every bar drawn with the typed fill", PV, [(
    '        fill = "╍" if row.size.estimated else "━"', '        fill = "━"')], [6812], g)
M("LLR-5842.2", "wait run drawn after the bar", PV, [(
    "            a, b = ax.cell(_would_start(row, reading.cal)), ax.cell(row.start)",
    "            a, b = ax.cell(row.end) + 1, ax.cell(row.end) + 1 + row.wait")], [6813], g)
M("LLR-5842.3", "task run on no dates (none drawn)", PV, [(
    '        a, b = ax.cell(row.start), ax.end_cell(row.end)\n        for x in range(max(0, a), min(ax.w, b + 1)):\n            cells[x] = ("─", "dim")',
    '        a, b = -1, -2\n        for x in range(max(0, a), min(ax.w, b + 1)):\n            cells[x] = ("─", "dim")')],
  [6814], g)
M("LLR-5842.4", "no deadline guide on other rows", PV, [(
    '    """`┊` at the deadline\'s cell on a row whose cell is blank (LLR-5842.4)."""\n    if deadline is None:',
    '    """`┊` at the deadline\'s cell on a row whose cell is blank (LLR-5842.4)."""\n    if True:')],
  [6815], g)
M("LLR-5842.5", "nothing drawn on a problem line", PV, [(
    '        row = _piece(" ", (views.fit(_plain("? " + msg), room), HEX["over"]))',
    '        row = _piece(" ")')], [6816], g)
M("LLR-5842.6", "calendar days in the project chip", PV, [(
    '        chip = views.fit(f"{wd}wd", widths.chip, "right")',
    '        chip = views.fit(f"{(z - a).days + 1}wd", widths.chip, "right")')], [6817], g)
M("LLR-5842.7", "preview on every keystroke", PV, [(
    "        self._idle = self.set_timer(IDLE_MS / 1000, self._preview)", "        self._preview()")],
  [6818], g)
M("LLR-5842.8", "rebuild the finished-stages index on each preview", PV, [(
    "            self.previews += 1\n",
    "            self.previews += 1\n            self._finished = tuple(plan.finished_stages(readable_boards(self.app)[0]))\n")],
  [6819, 6827], g, serial=True)
M("LLR-5842.9", "make the Plan fill the default of the shared drawing", VW, [(
    '                 state: str | None = None, fill: str = "━") -> list[tuple[str, str]]:',
    '                 state: str | None = None, fill: str = "╍") -> list[tuple[str, str]]:')], [6820], g)
M("LLR-5842.10", "recompute only on a key (no preview at the date change)", PV, [(
    "        self._slots = plan.busy_solo(self.app._real_board(), self.project_id, today)\n        self._preview()",
    "        self._slots = plan.busy_solo(self.app._real_board(), self.project_id, today)")],
  [6872], g)
M("LLR-5843.1", "count archived tasks", PV, [(
    "if t.project_id == self.project_id\n                      and not t.archived)",
    "if t.project_id == self.project_id)")], [6821], g)
M("LLR-5843.2", "show `plan finish` with a fitting deadline", PV, [(
    '        if deadline is None:\n            right.append("plan finish ", HEX["mut"])',
    '        if deadline is None or sch.fits:\n            right.append("plan finish ", HEX["mut"])')],
  [6822], g)
M("LLR-5843.3", "read back line 1 whatever the cursor", PV, [(
    "sections = [[readback_text(cursor_line, reading, w)],", "sections = [[readback_text(1, reading, w)],")],
  [6823], g)
M("LLR-5843.4", "<k> in calendar days", PV, [(
    '(f"deadline {entries.day_label(deadline)} · ▲ {sch.short} wd short", "over")',
    '(f"deadline {entries.day_label(deadline)} · ▲ {(z - deadline).days} wd short", "over")')],
  [6824], g)
M("LLR-5843.5", "name the first solo slot whatever Row.behind says", PV, [(
    '        said = (f"{_plain(r.step.name)} waits {r.wait} wd: {_plain(r.behind)} is solo too "',
    '        said = (f"{_plain(r.step.name)} waits {r.wait} wd: {_plain(slots[0][2] if slots else r.behind)} is solo too "')],
  [6825], g)
M("LLR-5843.6", "let the exception out of the idle callback", PV, [(
    "        except Exception as exc:\n            self._say_failed(exc)\n            return\n        self.reading = reading",
    "        except KeyboardInterrupt as exc:\n            self._say_failed(exc)\n            return\n        self.reading = reading")],
  [6870], g)
M("LLR-5844.1", "list every step in WHERE, typed too", PV, [(
    "    rows = [r for r in reading.schedule.rows if r.size.estimated]\n    if not rows:\n        return []\n    out = [rule_text([(\"WHERE",
    "    rows = list(reading.schedule.rows)\n    if not rows:\n        return []\n    out = [rule_text([(\"WHERE")],
  [6826], g)
M("LLR-5844.2", "each other board read twice at opening", PV, [(
    "        other, _state = app_module.read_board_quiet(entry.path)\n",
    "        app_module.read_board_quiet(entry.path)\n        other, _state = app_module.read_board_quiet(entry.path)\n")],
  [6827], g)
M("LLR-5844.3", "an unreadable board raises", PV, [(
    "        if other is None:\n            unreadable += 1\n            continue",
    "        if other is None:\n            raise OSError('unreadable board')")], [6828], g)
M("LLR-5844.4", "P2's own slot rule (state not done, end on or after TODAY)", PV, [(
    "        self._slots = plan.busy_solo(board, self.project_id, self.today)",
    "        self._slots = tuple(sorted((models.parse_iso(st.start), models.parse_iso(st.end), f'{p.name} · {st.name}') for p in board.projects if p.id != self.project_id and not p.archived for st in models.project_stages(p) if st.solo and st.state != 'done' and models.parse_iso(st.start) and models.parse_iso(st.end) and models.parse_iso(st.end) >= self.today))")],
  [6829], g, note="first attempt (a plain `end >= TODAY` filter over P1's busy_solo) SURVIVED but was a weak mutant: P1 already clamps an overdue active stage's end to TODAY; replaced by a real re-implementation of P2's own rule")
M("LLR-5844.5", "include the planned project in THE BOARD rows", PV, [(
    '        if project.id == project_id or getattr(project, "archived", False):',
    '        if getattr(project, "archived", False):')], [6830], g)
M("LLR-5844.5b", "include the planned project AND drop the not-all-done filter", PV, [(
    '        if project.id == project_id or getattr(project, "archived", False):',
    '        if getattr(project, "archived", False):'),
    ("        if not any(st.state != \"done\" for st in stages):\n            continue\n        hue = views._stage_hue(project)",
     "        hue = views._stage_hue(project)")], [6830], g,
  note="strengthening of LLR-5844.5: the planned project has no stage (LLR-5840.4), so `not any(...)` already excludes it")
M("LLR-5844.6", "no overflow row (foot keeps `rows` rows)", PV, [
    ("    keep = flat[:max(0, rows - 1)]", "    keep = flat[:max(0, rows)]"),
    ("    if rows >= 1:\n        keep.append(", "    if False:\n        keep.append(")], [6831], g)
M("LLR-5844.7", "draw the PLAN rule with 0 stages", PV, [(
    "            sections = [cue_rows(w)]", "            sections = [verdict_rows(reading, w), cue_rows(w)]")],
  [6832], g)
M("LLR-5844.8", "every board on the open board's calendar", PV, [(
    "quads.append((entry.id, entry.name, other, models.board_calendar(other)))",
    "quads.append((entry.id, entry.name, other, models.board_calendar(board)))")], [6871], g)
M("LLR-5845.1", "key line lists alt+1…9", PV, [(
    '("alt+1…6", "Size")', '("alt+1…9", "Size")')], [6833], g)
M("LLR-5845.2", "P2's own size rule (lower-case d/w last word)", PV, [(
    "        self._rewrite_line(lambda line: plan.with_size(line, n if n else None))",
    "        self._rewrite_line(lambda line: (__import__('re').sub(r'\\s+[0-9]+[dw]?$', '', line) + f' {n}') if n else plan.with_size(line, None))")],
  [6834], g)
M("LLR-5845.3", "alt+0 drops the last word of digits", PV, [(
    "        self._rewrite_line(lambda line: plan.with_size(line, n if n else None))",
    "        self._rewrite_line(lambda line: plan.with_size(line, n) if n else __import__('re').sub(r'\\s+[0-9]+[dDwW]?\\s*$', '', line))")],
  [6835], g)
M("LLR-5845.4", "alt+s toggles a leading `! ` as text", PV, [(
    "        def make(line: str) -> str:\n            new = plan.with_solo(line, True)",
    "        def make(line: str) -> str:\n            return line[2:] if line.startswith('! ') else '! ' + line\n            new = plan.with_solo(line, True)")],
  [6836], g)
M("LLR-5845.5", "insert the key's character when the helper changes nothing", PV, [(
    "        if new == line:\n            return\n        field.replace(",
    "        if new == line:\n            field.insert('5')\n            return\n        field.replace(")], [6837], g)
M("LLR-5845.6", "leave the Plan out of check_action's holders", AP, [(
    "AddedList, CaptureView,\n" + " " * 58 + "PlanView))", "AddedList, CaptureView))")], [6838], g)
M("LLR-5845.6b", "Plan out of check_action's holders AND the screen_stack>1 guard off", AP, [
    ("AddedList, CaptureView,\n" + " " * 58 + "PlanView))", "AddedList, CaptureView))"),
    ('                and len(self.screen_stack) > 1):\n            # `boards` too', '                and False):\n            # `boards` too')], [6838], g,
  note="strengthening of LLR-5845.6: the second guard denies cursor/hmove/toggle_presentation (the only priority seat keys) on any pushed screen")
M("LLR-5845.7", "bind alt+7", PV, [(
    '*[Binding(f"alt+{n}", f"size({n})", "", priority=True) for n in range(7)],',
    '*[Binding(f"alt+{n}", f"size({n})", "", priority=True) for n in range(8)],')], [6839], g)
M("LLR-5846.1", "cut the paste at the cap instead of refusing", PV, [(
    '        if len(self.text) - removed + len(edit.text) > TEXT_MAX:\n            self.app.notify(TEXT_CAP, title=NOTICE_TITLE, severity="warning", markup=False)\n            return EditResult(end_location=self.cursor_location, replaced_text="")\n',
    '        if len(self.text) - removed + len(edit.text) > TEXT_MAX:\n            edit.text = edit.text[:max(0, TEXT_MAX - len(self.text) + removed)]\n')],
  [6840], g)
M("LLR-5846.2", "insert the paste raw", PV, [(
    "        clean = clean_paste(event.text)", "        clean = event.text")], [6841], g)
M("LLR-5846.3", "read-back through Text.from_markup", PV, [(
    '(_lit(said, max(0, width - 4)), HEX[tone])), width)',
    'Text.from_markup(_lit(said, max(0, width - 4)), style=HEX[tone])), width)')], [6842], g)
M("LLR-5846.4", "axis margin unclamped", PV, [(
    "    def clamp(d: date) -> date:\n        return min(max(d, floor), ceiling)",
    "    def clamp(d: date) -> date:\n        return d")], [6843], g)
M("LLR-5847.1", "hold the draft only on esc", PV, [
    ("        text = self.field.text\n        self._hold(text)\n        self._layout()",
     "        text = self.field.text\n        self._layout()"),
    ('        """`esc`: the Plan closes (the draft is already held); the kanban as it was."""\n',
     '        """`esc`: the Plan closes (the draft is already held); the kanban as it was."""\n        self._hold(self.field.text)\n')],
  [6844], g)
M("LLR-5847.2", "load the draft of the last project opened", AP, [(
    '        draft = self.plan_drafts.get((str(self.board.path), project.id), {}).get("text", "")',
    '        draft = list(self.plan_drafts.values())[-1].get("text", "") if self.plan_drafts else ""')],
  [6845], g)
M("LLR-5847.3", "key the draft by project id only", PV, [
    (PV, "        key = (self.board_path, self.project_id)\n        if key not in drafts and not text:",
     "        key = ('', self.project_id)\n        if key not in drafts and not text:"),
    (AP, '        draft = self.plan_drafts.get((str(self.board.path), project.id), {}).get("text", "")',
     '        draft = self.plan_drafts.get(("", project.id), {}).get("text", "")')], [6846], g)
M("LLR-5852.1", "hint row painted in the accent", PV, [(
    '(_lit(HINT, widths.bars - 2), HEX["mut"])', '(_lit(HINT, widths.bars - 2), HEX["accent"])')],
  [6864], g)
M("LLR-5852.2", "wait run in the project's hue", PV, [(
    '                    cells[x] = ("┄", "soon")', '                    cells[x] = ("┄", hue)')],
  [6865], g)

# ================================ P3: keep, undo, Q, quit ====================================
g = "P3"
M("LLR-5848.1", "stages converted to models.Stage (solo dropped)", AP, [(
    "        project.stages.extend(stages)\n",
    "        project.stages.extend(models.Stage(**{k: v for k, v in st.items() if k in ('id', 'name', 'start', 'end', 'state', 'closed')}) for st in stages)\n")],
  [6847], g)
M("LLR-5848.2", "each task stamped with its own clock read", AP, [(
    "            if t.created is None:\n                t.created = stamped",
    "            if t.created is None:\n                t.created = models.stamp()")], [6848], g)
M("LLR-5848.3", "board.add_task per task", AP, [(
    "        board.tasks.extend(tasks)\n        if set_due:", "        for _t in tasks:\n            board.add_task(_t)\n        if set_due:")],
  [6849], g)
M("LLR-5848.4", "outcome toasted through notify", AP, [(
    "        self._outcome(line, undo=True, title=PLAN_TITLE)",
    "        self.notify(line, title=PLAN_TITLE, markup=False)")], [6850], g)
M("LLR-5848.5", "leave the view in the kanban", AP, [(
    '        self.action_view("gantt")\n        self.focused_project_id = project_id',
    '        self.focused_project_id = project_id')], [6851], g)
M("LLR-5848.6", "reload the file before writing (disk-only projects survive)", AP, [(
    "        try:\n            board.save_atomic()\n        except (OSError, PermissionError) as exc:\n            del project.stages",
    "        _disk = type(board).load(board.path)\n        for _p in _disk.projects:\n            if board.project_by_id(_p.id) is None:\n                board.projects.append(_p)\n        try:\n            board.save_atomic()\n        except (OSError, PermissionError) as exc:\n            del project.stages")],
  [6852], g)
M("LLR-5848.7", "set the due date whatever the project holds", AP, [(
    "        set_due = deadline is not None and not has_due", "        set_due = deadline is not None")],
  [6900], g)
M("LLR-5849.1", "keep the steps that read despite a problem line", PV, [(
    "        if pt.problems:\n            n, message = pt.problems[0]", "        if False:\n            n, message = pt.problems[0]")],
  [6853, 6855], g)
M("LLR-5849.2", "keep an empty plan", PV, [(
    "        if not reading.schedule.rows:\n            return refuse(self.KEEP_EMPTY)", "        if False:\n            return refuse(self.KEEP_EMPTY)")],
  [6854], g)
NA("LLR-5849.3", "(withdrawn at E3, E3-P2-7: a 33rd stage is a P1 problem line)", "requirement withdrawn; no NC", g)
M("LLR-5849.4", "keep the due date in memory after a failed write", AP, [(
    "            board.tasks[:] = before_tasks\n            project.due_date = due_before\n            self.notify(self.PLAN_SAVE_FAILED",
    "            board.tasks[:] = before_tasks\n            self.notify(self.PLAN_SAVE_FAILED")], [6856], g)
M("LLR-5849.5", "append to the project found by id whatever its state", AP, [(
    "        if project is None or project.archived or models.project_stages(project):\n            name = self.plan_drafts",
    "        if project is None:\n            name = self.plan_drafts")], [6901], g)
M("LLR-5850.1", "one undo entry per stage", AP, [(
    '            "due_written": project.due_date if set_due else None}})\n',
    '            "due_written": project.due_date if set_due else None}})\n        for _ in stages:\n            self._undo_stack.append(self._undo_stack[-1])\n')],
  [6857], g)
M("LLR-5850.2", "undo restores the pre-keep values (no stages, due always)", AP, [
    ("                project.stages[:] = [st for st in project.stages if st not in gone_stages]",
     "                project.stages[:] = []"),
    ('                if give_back:\n                    project.due_date = info.get("due_before")',
     '                if True:\n                    project.due_date = info.get("due_before")')], [6858], g)
M("LLR-5850.3", "raise on the missing project", AP, [(
    '                if project is None:\n                    continue\n                sids, tids',
    '                project.name\n                sids, tids')], [6859], g)
M("LLR-5850.4", "undo outcome says the entry's counts, not the removed ones", AP, [
    ('                    stages=_plural(len(gone_stages), "stage"),', '                    stages=_plural(len(sids), "stage"),'),
    ('                    tasks=_plural(len(gone_tasks), "task"),', '                    tasks=_plural(len(tids), "task"),')],
  [6866], g)
M("LLR-5850.5", "write the board for an entry that removes nothing", AP, [(
    "                if not gone_stages and not gone_tasks and not give_back:\n                    continue",
    "                if False:\n                    continue")], [6902], g)
M("LLR-5851.1", "p kept on add_project", KM, [(
    'Key("p", "p", "plan", "Plan", group="misc", bar=False),', 'Key("p", "p", "add_project", "Plan", group="misc", bar=False),')],
  [6860], g)
M("LLR-5851.2", "Q on the kanban bar", KM, [(
    'Key("Q", "Q", "add_project", "New proj", group="misc", bar=False),',
    'Key("Q", "Q", "add_project", "New proj", group="misc", bar=True),')], [6861], g)
M("LLR-5851.3", "README keeps the old row (p not documented as Plan)", "README.md", [(
    "| `p` / `Q` / `P` / `f` | Plan / Add project / Manage projects / Phases |",
    "| `p` / `P` / `f` | Add project / Manage projects / Phases |")], [6862], g)
M("LLR-5851.4", "drop the lens check from action_add_project", AP, [(
    '        if self._board_wide_refusal("New project"):', "        if False:")], [6863], g)
M("LLR-5851.5", "modals.py empty-list hint still names p", MD, [(
    "No projects yet — press esc, then Q to add one.", "No projects yet — press esc, then p to add one.")],
  [6903], g)
M("LLR-5860.1", "count every draft entry as waiting", AP, [(
    '            if text.strip() and text.strip() != (entry.get("kept") or "").strip():',
    '            if text.strip():')], [6904], g)
NA("LLR-5860.2", "ask only on `q`, not `ctrl+q`",
   "no minimal edit: `q` (seat row) and `ctrl+q` (Textual's own binding) both end in the single `App.action_quit`; no code path distinguishes them. Covered indirectly by TC-6904/6905 pressing both keys.", g)
M("LLR-5860.3", "name only the open board's projects", AP, [(
    "            view = open_plans.pop(key, None)\n",
    "            view = open_plans.pop(key, None)\n            if key[0] != str(self.board.path):\n                continue\n")],
  [6906], g)
M("LLR-5860.4", "quit on esc too", AP, [(
    "            def answered(yes) -> None:\n                if yes:", "            def answered(yes) -> None:\n                if True:")],
  [6907], g)
M("LLR-5860.5", "q re-enters action_quit (no second-question guard)", AP, [(
    '        if any(getattr(sc, "is_quit_question", False) for sc in self.screen_stack):\n            return',
    '        if False:\n            return')], [6908], g)
M("LLR-5860.6", "draft question before the capture view's guard", AP, [(
    "        if view is not None and view._unsaved():\n            # the capture",
    "        if view is not None and view._unsaved() and not self.waiting_drafts():\n            # the capture")],
  [6909], g)
M("LLR-5860.7", "clear the draft text on keep", AP, [(
    '        entry["text"] = entry["kept"] = text', '        entry["text"] = ""\n        entry["kept"] = text')], [6910], g)
M("LLR-5860.8", "leave `kept` after the undo", AP, [(
    '                    held.pop("kept", None)', "                    pass")], [6911], g)
# ==============================================================================================
SRC_DIRS = ["taskboard", "tests"]
KEEP_FILES = ["pyproject.toml", "README.md", "REQUIREMENTS.md"]


def tests_for(m: dict) -> list[str]:
    found = []
    for f in TEST_FILES:
        text = (REPO / f).read_text(encoding="utf-8").lower()
        if any(f"tc_{n}" in text for n in m["tcs"]):
            found.append(f)
    return found


def k_expr(m: dict) -> str:
    return " or ".join(f"tc_{n}" for n in m["tcs"])


def validate() -> list[str]:
    bad = []
    cache: dict[str, str] = {}
    for m in MUTANTS:
        if m.get("na"):
            continue
        for file, old, _new in m["edits"]:
            text = cache.setdefault(file, (REPO / file).read_text(encoding="utf-8"))
            n = text.count(old)
            if n != 1:
                line = "?" if n == 0 else text[:text.index(old)].count("\n") + 1
                bad.append(f"{m['req']}: anchor matches {n}x (line {line}): {old[:70]!r}")
        if not tests_for(m):
            bad.append(f"{m['req']}: no test file mentions TC {m['tcs']}")
    return bad


def anchor_line(m: dict) -> str:
    file, old, _ = m["edits"][0]
    text = (REPO / file).read_text(encoding="utf-8")
    return f"{file.split('/')[-1]}:{text[:text.index(old)].count(chr(10)) + 1}"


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
    for d in ("docs", "tools", "brand", "prototypes"):
        if (REPO / d).exists():
            os.symlink(REPO / d, tree / d)


def run_one(m: dict, tree: Path, pristine: dict) -> dict:
    res = {"req": m["req"], "nc": m["nc"], "group": m["group"], "note": m["note"]}
    if m.get("na"):
        res.update(result="NOT-APPLICABLE", anchor="-", tests="-", seconds=0)
        return res
    files = tests_for(m)
    res.update(anchor=anchor_line(m), tests=" ".join(f.split("/")[-1] for f in files) + f" -k '{k_expr(m)}'")
    touched = {}
    for file, old, new in m["edits"]:
        touched[file] = touched.get(file, pristine[file]).replace(old, new, 1)
    t0 = time.time()
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4home-"), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        for file, text in touched.items():
            (tree / file).write_text(text, encoding="utf-8")
            if file.endswith(".py"):
                comp = subprocess.run([PY, "-c", "import sys;compile(open(sys.argv[1]).read(), sys.argv[1], 'exec')",
                                       str(tree / file)], capture_output=True, text=True)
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
        for file in touched:
            (tree / file).write_text(pristine[file], encoding="utf-8")
        shutil.rmtree(env["HOME"], ignore_errors=True)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    bad = validate()
    print(f"{len(MUTANTS)} mutants ({sum(1 for m in MUTANTS if m.get('na'))} n-a); anchors failed: {len(bad)}")
    for b in bad:
        print("  ANCHOR-MISSING", b)
    if mode == "validate" or bad:
        return 2 if bad else 0
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 6
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None

    def key(m):
        return f"{m['group']}:{m['req']}"

    todo = [m for m in MUTANTS if (only is None or key(m) in only)]
    done: dict[str, dict] = {}
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        done = {r["key"]: r for r in json.loads(OUT_JSON.read_text())}
    files = {e[0] for m in MUTANTS for e in m["edits"]}
    pristine = {f: (REPO / f).read_text(encoding="utf-8") for f in files}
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
                    r = run_one(m, tree, pristine)
                finally:
                    with lock:
                        free.append(tree)
            r["key"] = key(m)
            with lock:
                done[key(m)] = r
                flush()
                print(f"{r['result']:9s} {key(m):16s} {r.get('seconds', 0):6}s  {m['nc'][:50]}", flush=True)

        with ThreadPoolExecutor(n) as ex:
            list(ex.map(job, batch))

    par = [m for m in todo if not m["serial"] and key(m) not in done]
    ser = [m for m in todo if m["serial"] and key(m) not in done]
    if par:
        phase(par, workers)
    if ser:
        phase(ser, 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
