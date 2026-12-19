#!/usr/bin/env python3
"""E4 mutant battery, batch 2026-12-18-batch-02, increments R3a (the postmortem view) and R3b (the H section).

Adapted from `dev-flow/scripts/mutant_runner_template.py` and `e4_mutants_b9.py`: one mutant at a time on a
scratch copy of the tree, every anchor validated against the pristine file BEFORE the battery, KILLED /
SURVIVED / TIMEOUT / COMPILE-ERROR / ANCHOR-MISSING / NOT-APPLICABLE (a timeout is a finding and never a
kill), several scratch trees in parallel (one mutant per tree at a time), the mutated Python file compiled
first so a syntax error is never counted as a kill.

Each mutant is the minimal edit its requirement's NC (negative control) names, run against only that
requirement's tests: every node of the four postmortem test files whose id names `tc_<n>` / `tc-<n>`.
A mutant whose tests all skip (the page/browser nodes: no playwright here) is NOT-APPLICABLE, never a kill.
An `A(...)` row is a HLR-level NC that names the very edit of an LLR-level NC: it copies that row's result.

usage:  python e4_mutants_r3.py validate
        python e4_mutants_r3.py run [--workers N] [--only KEY,KEY] [--fresh]
        python e4_mutants_r3.py md      # write e4-mutants-r3.md from the json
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
SCRATCH = Path(os.environ.get("E4_SCRATCH", str(Path.home() / ".cache" / "mut-r3")))
HERE = Path(__file__).parent
OUT_JSON = HERE / "e4-mutants-r3.json"
OUT_MD = HERE / "e4-mutants-r3.md"
TIMEOUT = 420

TEST_FILES = ["tests/test_postmortem_view_units.py", "tests/test_postmortem_view_app.py",
              "tests/test_postmortem_report.py", "tests/test_postmortem_report_page.py"]
SRC_DIRS = ["taskboard", "tests"]
KEEP_FILES = ["pyproject.toml", "README.md", "REQUIREMENTS.md"]

MUTANTS: list[dict] = []
AP, KM, MD, PV, RH, RW, RD, RM = (
    "taskboard/app.py", "taskboard/keymap.py", "taskboard/modals.py", "taskboard/postmortem_view.py",
    "taskboard/report_html.py", "taskboard/report_workspace.py", "taskboard/report_deck.py", "README.md")


def M(req, nc, edits, tcs, group, serial=False, note="", ident=""):
    """edits: list of (file, old, new)."""
    MUTANTS.append(dict(req=req, nc=nc, edits=list(edits), tcs=list(tcs), group=group,
                        serial=serial, note=note, ident=ident))


def A(req, nc, of, group, tcs=(), note=""):
    """A HLR-level NC that is the same edit as the LLR-level NC `of` (its key)."""
    MUTANTS.append(dict(req=req, nc=nc, edits=[], tcs=list(tcs), group=group, serial=False,
                        note=note or f"same edit as {of}", alias=of, ident=""))


# ===================================== R3a ===================================================
g = "R3a"
# ---- opening (HLR-5970) ----
FOCUS_BLOCK = '''        project = self.board.project_by_id(self.focused_project_id)
        if project is None:
            task = self.board.task_by_id(self.selected_task_id)
            project = self.board.project_by_id(task.project_id) if task is not None else None
        if project is None:
            return refuse(PM_COPY["refuse_no_project"])
        self.open_postmortem(project.id)'''
M("LLR-5970.1", "resolve by the selected card only", [(AP, FOCUS_BLOCK, FOCUS_BLOCK.replace(
    "        project = self.board.project_by_id(self.focused_project_id)\n", "        project = None\n", 1))],
  [7400], g)
A("HLR-5970", "resolve the project by the selected card only", "R3a:LLR-5970.1", g)
M("LLR-5970.2", "open from the agenda too", [(AP,
    '        if self.view_mode not in ("kanban", "gantt"):\n            return refuse(PM_COPY["refuse_view"])',
    '        if self.view_mode not in ("kanban", "gantt", "agenda"):\n            return refuse(PM_COPY["refuse_view"])')],
  [7401], g)
M("LLR-5970.3", "fall back to the first visible project", [(AP,
    '        if project is None:\n            return refuse(PM_COPY["refuse_no_project"])',
    '        if project is None and self.board.projects:\n            project = self.board.projects[0]\n'
    '        if project is None:\n            return refuse(PM_COPY["refuse_no_project"])')],
  [7402], g, note="the NC names `present_project_id`; approximated by the first project of the board")
M("LLR-5970.4", "open it with empty sections", [(AP,
    "        if project is not None and not models.project_stages(project):\n            key = \"refuse_no_stages_list\"",
    "        if False:\n            key = \"refuse_no_stages_list\"")], [7403], g)
M("LLR-5970.5", "skip the lens check", [(AP,
    '        if self._board_wide_refusal("Postmortem"):\n            return',
    '        if False:\n            return')], [7404], g)
M("LLR-5970.6", "pass None when the reader returns no record", [(PV,
    "    records = list(records) if records else []\n    pm = compile_postmortem(",
    "    records = list(records) if records else None\n    pm = compile_postmortem(")], [7405], g)
M("LLR-5970.7", "let the exception escape", [(AP,
    '        except Exception as exc:\n            return refuse(PM_COPY["refuse_failed"]',
    '        except ZeroDivisionError as exc:\n            return refuse(PM_COPY["refuse_failed"]')],
  [7406], g, note="`compile_postmortem` is patched to raise ValueError: the narrowed except lets it out")
M("LLR-5970.8", "refuse an open project", [(AP,
    "        project = board.project_by_id(project_id)\n        if project is not None and not models.project_stages(project):",
    '        project = board.project_by_id(project_id)\n        if project is not None and project.status not in ("completed", "cancelled"):\n'
    '            return refuse(PM_COPY["refuse_view"])\n'
    "        if project is not None and not models.project_stages(project):")], [7407], g)
# ---- the P list (HLR-5971) ----
M("LLR-5971.1", "dismiss the list before pushing", [(MD,
    "        self.app.open_postmortem(proj.id, from_list=True)",
    "        self.app.pop_screen()\n        self.app.open_postmortem(proj.id, from_list=True)")], [7408], g)
M("HLR-5971", "no `r` binding on the list", [(MD,
    '        ("r", "postmortem", "Postmortem"),\n', "")], [7408], g)
M("LLR-5971.2", "close the list with the refusal", [(AP,
    '            key = "refuse_no_stages_list" if from_list else "refuse_no_stages"',
    '            key = "refuse_no_stages_list" if from_list else "refuse_no_stages"\n'
    "            if from_list:\n                self.pop_screen()")], [7409], g)
M("LLR-5971.3", "read the disabled row's id", [(MD,
    "        proj = self._current()\n        if proj is None:\n            return\n        self.app.open_postmortem(",
    "        proj = self._current()\n        self.app.open_postmortem(")], [7410], g,
  note="the empty list's `_current()` is None: `.id` of it raises AttributeError")
M("LLR-5971.4", "keep the shipped one-row title with `r postmortem` added", [(MD,
    '"[b]Projects[/b]  —  e edit · x archive · d delete\\n"\n                        "m move to board',
    '"[b]Projects[/b]  —  e edit · x archive · d delete · "\n                        "m move to board')],
  [7411], g)
M("LLR-5971.5", "mark every completed project", [(MD,
    '        if p.status == "completed" and project_stages(p):', '        if p.status == "completed":')],
  [7412], g)
# ---- the seat, the palette, the legend, the README (HLR-5972) ----
M("LLR-5972.1", "priority=True on the row", [(KM,
    'Key("r", "r", "postmortem", "Postmortem", group="misc", bar=False,',
    'Key("r", "r", "postmortem", "Postmortem", group="misc", bar=False, priority=True,')], [7413], g)
M("LLR-5972.2", "drop `also` from the join", [(KM,
    "    names = [n for _m, _k, n in seen] + ([key.also] if key.also else [])",
    "    names = [n for _m, _k, n in seen]")], [7414], g)
M("LLR-5972.3", "refuse it over the list with `refuse_screen`", [(AP,
    '        elif name == "postmortem" and isinstance(self.screen, ProjectPicker):', "        elif False:")],
  [7415], g)
M("LLR-5972.4", "run it everywhere", [(AP,
    "            if key.views is not None and self.view_mode not in key.views:\n                self.notify(refuse_view(key)",
    '            if (key.views is not None and self.view_mode not in key.views\n                    and name != "postmortem"):\n                self.notify(refuse_view(key)')],
  [7416], g)
M("LLR-5972.5", "`views=None`", [(KM,
    'views=("kanban", "gantt"), also="the P list",', 'views=None, also="the P list",')], [7417], g)
A("HLR-5972", "declare the row with `views=None`", "R3a:LLR-5972.5", g)
M("LLR-5972.6", "no README row", [(RM, "| `r` | Postmortem |", "| `ctrl+shift+f11` | Postmortem |")],
  [7418], g, note="README edit: the law guard reads the Keys table")
# ---- the frame (HLR-5973) ----
M("LLR-5973.1", "drop the day row", [(PV,
    '        self._set("#pm-ruler", _t(ruler[0], "\\n", ruler[1]))', '        self._set("#pm-ruler", _t(ruler[0]))')],
  [7419], g)
M("HLR-5973", "one tier for every width", [(PV,
    "    if bw >= 150:\n        label, chip, end, right_min = 26, 12, 7, 40", "    if True:\n        label, chip, end, right_min = 26, 12, 7, 40")],
  [7420], g)
M("LLR-5973.2", "start a span that does not fit at `lo`", [(PV,
    "        ax = views.gantt_axis(field_w, today, lo_cut, hi, lo_cut)",
    "        ax = views.gantt_axis(field_w, today, lo, hi, lo)")], [7420], g)
M("LLR-5973.3", "take every slip value", [(PV,
    "                if lo0 - width <= v <= hi0 + width:", "                if True:")], [7421], g)
M("LLR-5973.4", "mark `▼` on an open project", [(PV,
    "    if end_mark(pm):\n        x = ax.end_cell(pm.end)", "    if True:\n        x = ax.end_cell(pm.end)")],
  [7422], g)
M("LLR-5973.5", "the E1 words of the key line", [
    (PV, '"Section",\n     "jumps', '"Next / previous section",\n     "jumps'),
    (PV, '"H", "Report", "writes', '"H", "Report with this section", "writes'),
    (PV, '"o", "Open", "opens', '"o", "Open it (10 s)", "opens')], [7423], g)
M("LLR-5973.6", "the field as the width less the columns, unclamped", [(PV,
    "    avail = max(10, bw - label - chip - end - gut - right_min)",
    "    avail = bw - label - chip - end - gut - right_min")], [7424], g)
M("LLR-5973.7", "the opened mark as `🚧` (2 cells)", [(PV,
    '    _put(cells, ax, a, "▲", "bold:over")', '    _put(cells, ax, a, "🚧", "bold:over")')], [7425], g)
# ---- the head and the legend row (HLR-5974) ----
M("LLR-5974.1", "percent against the actual days", [(PV,
    "pct = round(100 * s.delta / s.planned_days)", "pct = round(100 * s.delta / s.actual_days)")], [7426], g)
M("LLR-5974.2", "the end day instead of TODAY", [(PV,
    '        state = [(COPY["head_open"].format(day=day_label(today)), _st("soon", True))]',
    '        state = [(COPY["head_open"].format(day=day_label(pm.end)), _st("soon", True))]')], [7427], g)
M("HLR-5974", "write «completed» for every project", [
    (PV, "    if pm.closed:\n        key = {\"closed\": \"head_closed\"", "    if True:\n        key = {\"closed\": \"head_closed\""),
    (PV, "COPY[key].format(status=pm.status, day=day_label(pm.end))",
     'COPY[key].format(status="completed", day=day_label(pm.end))')], [7427], g)
M("LLR-5974.3", "drop the right part first", [(PV,
    "    for title, right in ((core + state + extra, full), (core + state, full),\n"
    "                         (core + state, short), (core, short), (core, [])):",
    "    for title, right in ((core + state + extra, full), (core + state + extra, []),\n"
    "                         (core + state, []), (core, []), (core, [])):")], [7428], g)
M("LLR-5974.4", "the E1 painter (no not-started rule)", [(PV,
    "    return (not pm.closed) and all(r.start is None for r in pm.stages.rows)", "    return False")],
  [7429], g)
M("LLR-5974.5", "read the first stage only", [(PV,
    "    froms = [r.planned_from for r in pm.stages.rows]", "    froms = [r.planned_from for r in pm.stages.rows[:1]]")],
  [7430], g)
M("LLR-5974.6", "always the full key with `▼ closed`", [(PV,
    '    for key in (full, COPY["legend_key_short"], ""):',
    '    for key in (COPY["legend_key_full"] + COPY["legend_key_end"]["closed"],):')], [7431], g)
M("LLR-5974.7", "ignore `end_basis`", [(PV,
    '        key = {"closed": "head_closed", "last activity": "head_closed_last"}.get(\n            pm.end_basis, "head_closed_unknown")',
    '        key = "head_closed"')], [7491], g)
# ---- PLAN VS ACTUAL (HLR-5975) ----
M("LLR-5975.1", "draw the open project's end as `┤`", [(PV,
    '    else:\n        _put(cells, ax, z2, "▶", hue)\n    return cells',
    '    else:\n        _put(cells, ax, z2, "┤", hue)\n    return cells')], [7432], g)
M("LLR-5975.2", "ignore `so_far`", [(PV,
    "    actual = stage.actual_days if stage.actual_days is not None else so_far",
    "    actual = stage.actual_days if stage.actual_days is not None else None")], [7433], g)
M("LLR-5975.3", "paint the whole actual in the hue (ignore `size_end`)", [(PV,
    "    k = z2 if size_end is None else ax.end_cell(min(size_end, last))", "    k = z2")], [7434], g)
A("HLR-5975", "paint the whole actual in the hue", "R3a:LLR-5975.3", g)
M("LLR-5975.4", "count every slip on its first stage", [(PV,
    '        sid = (r.ref_id if r.scope == "stage"\n               else task_stage(board, r.ref_id, tasks) if r.scope == "task" else None)',
    "        sid = pm.stages.rows[0].stage_id")], [7435], g)
# ---- ROADBLOCKS and BY OWNER (HLR-5976) ----
M("LLR-5976.1", "omit the still-open piece", [(PV,
    '    if still:\n        tail += COPY["rb_still"].format(k=still)', "    pass")], [7436], g)
M("LLR-5976.2", "print the owner's handle bare", [(PV,
    '    return f"@{views._plain_line(handle)}" if handle else COPY["no_owner_label"]',
    '    return f"{views._plain_line(handle)}" if handle else COPY["no_owner_label"]')], [7437], g)
M("LLR-5976.3", "paint the follow-ups before the spans", [(PV,
    '''    for span in r.silent:
        for x in range(max(0, ax.cell(span.start)), min(ax.w, ax.end_cell(span.end) + 1)):
            cells[x] = ("┄", "bold:over")
    for d in r.followups:
        _put(cells, ax, ax.cell(d), "•", "ink")
''', '''    for d in r.followups:
        _put(cells, ax, ax.cell(d), "•", "ink")
    for span in r.silent:
        for x in range(max(0, ax.cell(span.start)), min(ax.w, ax.end_cell(span.end) + 1)):
            cells[x] = ("┄", "bold:over")
''')], [7438], g)
M("HLR-5976", "draw no silent span", [(PV,
    '            cells[x] = ("┄", "bold:over")', '            cells[x] = ("─", "over")')], [7438], g)
M("LLR-5976.4", "draw the owner bar on the day lattice", [(PV,
    "                       owner_bar(o.days_open, o.days_silent, per, ax.w), Text(),",
    '                       _field(([("━", "over")] * min(ax.w, o.days_open * per) + _empty(ax))[:ax.w], x), Text(),')],
  [7439], g)
M("LLR-5976.5", "draw nothing under BY OWNER", [(PV,
    '    if not owners:\n        out.append(_pad(_t((COPY["rb_empty"], HEX["mut"])), bw))\n        return out',
    "    if not owners:\n        return out")], [7440], g)
# ---- ENTRIES BY KIND (HLR-5977) ----
M("LLR-5977.1", "always `weeks`", [(PV,
    'w=_plural(len(ew.weeks), "week"), t=top)', 'w=f"{len(ew.weeks)} weeks", t=top)')], [7441], g)
M("LLR-5977.2", "scale each kind on its own tallest week", [(PV,
    "_field(kind_cells(ax, ew.weeks, i, top, KIND_TONE[kind]), x)",
    "_field(kind_cells(ax, ew.weeks, i, max((w.counts[i] for w in ew.weeks), default=1) or 1, KIND_TONE[kind]), x)")],
  [7442], g)
A("HLR-5977", "scale each kind on its own tallest week", "R3a:LLR-5977.2", g)
# ---- ADDED AFTER THE START (HLR-5978) ----
M("LLR-5978.1", "omit the cut day", [(PV,
    '                                     day=day_label(u.start) if u.start else COPY["unknown"])',
    '                                     day=COPY["unknown"])')], [7443], g)
A("HLR-5978", "omit the cut day from the tail", "R3a:LLR-5978.1", g)
M("LLR-5978.2", "paint `+` in the accent", [(PV,
    '_put(cells, ax, ax.cell(a.added), "+", "bold:bright")', '_put(cells, ax, ax.cell(a.added), "+", "bold:accent")')],
  [7444], g)
M("LLR-5978.3", "draw nothing when no task was added", [(PV,
    '    if not u.rows:\n        out.append(_pad(_t((COPY["added_empty"], HEX["mut"])), bw))\n        return out',
    "    if not u.rows:\n        return out")], [7445], g)
# ---- DATE SLIPS (HLR-5979) ----
M("LLR-5979.1", "count the rows as the dates", [(PV,
    'tail = COPY["slips_tail"].format(s=s.slips, i=len(s.rows))', 'tail = COPY["slips_tail"].format(s=len(s.rows), i=len(s.rows))')],
  [7446], g)
M("LLR-5979.2", "draw only the first and last values", [(PV, "    for v in values[1:-1]:", "    for v in []:")], [7447], g)
A("HLR-5979", "draw only the first and last values", "R3a:LLR-5979.2", g)
# ---- PHASE LEAD TIMES (HLR-5980) ----
M("LLR-5980.1", "no key", [(PV, 'key_text(COPY["phases_key"], _PH_KEY)', "None")], [7448], g)
M("LLR-5980.2", "scale on the first phase's p90", [(PV,
    "    rest = list(allp[1:]) or allp", "    rest = list(allp[:1]) or allp")], [7449], g)
M("LLR-5980.3", "label the lead row `Next → Done`", [(PV,
    'label = COPY["lead_label"].format(a=a, z=z)', 'label = COPY["lead_label"].format(a="Next", z="Done")')],
  [7450], g)
A("HLR-5980", "label the lead row `Next → Done`", "R3a:LLR-5980.3", g)
# ---- gaps, long lists, the foot, stored text (HLR-5981) ----
M("LLR-5981.1", "drop the notes", [(PV,
    "def note_rows(notes, bw: int) -> list[Text]:\n", "def note_rows(notes, bw: int) -> list[Text]:\n    return []\n")],
  [7451], g)
M("LLR-5981.2", "paint every row", [(PV, "ROW_CAP = 50 ", "ROW_CAP = 10 ** 6 ")], [7452], g)
A("HLR-5981", "paint every roadblock", "R3a:LLR-5981.2", g)
M("LLR-5981.3", "sum the reader's and R2's counts into one", [(PV,
    'pieces.append(COPY["foot_lines"].format(n=_plural(reader_skipped, *FOOT_NOUNS["lines"])))',
    'pieces.append(COPY["foot_lines"].format(n=_plural(reader_skipped + pm.skipped_records, *FOOT_NOUNS["lines"])))')],
  [7453], g)
M("LLR-5981.4", "feed the name to Static.update as markup", [(PV,
    "    return _t(text)\n\n\ndef _fitted",
    "    from rich.text import Text as _T\n    return _T.from_markup(text.plain)\n\n\ndef _fitted")], [7454], g)
M("LLR-5981.5", "no cut", [(PV,
    "    return views._stage_cut(text, width)", "    return views._plain_line(text)")], [7455], g)
# ---- the keys (HLR-5982) ----
M("LLR-5982.1", "`esc` also leaves the focus", [(PV,
    "    def action_close(self) -> None:\n        self.app.pop_screen()",
    "    def action_close(self) -> None:\n        self.app.pop_screen()\n        self.app.action_focus_exit()")],
  [7456], g)
M("LLR-5982.2", "six stops with BY OWNER skipped", [(PV,
    "        self.section = (self.section + step) % len(SECTIONS)\n",
    '        self.section = (self.section + step) % len(SECTIONS)\n'
    '        if SECTIONS[self.section] == "owners":\n            self.section = (self.section + step) % len(SECTIONS)\n')],
  [7457], g)
M("LLR-5982.3", "scroll a whole page", [(PV,
    "        page = max(1, sc.size.height - 2)", "        page = max(1, sc.size.height)")], [7458], g)
M("LLR-5982.4", "one scroll for the whole screen", [(PV,
    '''        yield Static(id="pm-head", markup=False)
        yield Static(id="pm-legend", markup=False)
        yield Static(id="pm-ruler", markup=False)
        with _PmScroll(id="pm-scroll"):
            yield Static(id="pm-body", markup=False)''',
    '''        with _PmScroll(id="pm-scroll"):
            yield Static(id="pm-head", markup=False)
            yield Static(id="pm-legend", markup=False)
            yield Static(id="pm-ruler", markup=False)
            yield Static(id="pm-body", markup=False)''')], [7459], g)
M("LLR-5982.5", "write the deck too", [(AP,
    'report_html.write_reports(d, ("workspace",), folder, today), folder)',
    'report_html.write_reports(d, ("workspace", "deck"), folder, today), folder)')], [7490], g)
M("LLR-5982.6", "leave `o` unbound", [(PV, '((("o", "open_export"),), "o", "Open"', '((), "o", "Open"')],
  [7461], g)
M("LLR-5982.7", "set the offer anyway", [(AP,
    "        self._report_offer = (first, self._report_clock() + 10) if first is not None else None\n        return first\n",
    '        self._report_offer = (first or folder / "missing.html", self._report_clock() + 10)\n        return first\n')], [7462], g)
M("LLR-5982.8", "leave the postmortem out of `check_action`'s early clause", [(AP,
    "        if action in SEAT_ACTIONS and any(isinstance(sc, PostmortemView)\n",
    "        if False and any(isinstance(sc, PostmortemView)\n")], [7463], g)
A("HLR-5982", "leave the seat open under the postmortem", "R3a:LLR-5982.8", g)
M("LLR-5982.9", "a window without the `o` row", [(PV,
    "    for _binds, show, _label, does in PM_KEYS:\n        out.append(\"\\n  \")",
    '    for _binds, show, _label, does in [r for r in PM_KEYS if r[1] != "o"]:\n        out.append("\\n  ")')],
  [7492], g)
# ---- cost, the date change, colour (HLR-5983) ----
M("LLR-5983.1", "paint every roadblock row", [(PV, "    for r in rows[:ROW_CAP]:\n        right = _t((owner_label",
                                                  "    for r in rows:\n        right = _t((owner_label")],
  [7464], g, serial=True, note="timing test: run serially so the machine load does not decide it")
M("LLR-5983.2", "compile on every repaint", [(PV,
    "        pm = self.pm\n        if pm is None:\n            return\n        w, _h = self._dims()",
    "        if self.pm is not None:\n            self._compile(self.today)\n        pm = self.pm\n"
    "        if pm is None:\n            return\n        w, _h = self._dims()")],
  [7465], g, serial=True)
A("HLR-5983", "compile on every repaint", "R3a:LLR-5983.2", g)
M("LLR-5983.3", "leave the postmortem out of `_tick`'s date loop", [(AP,
    "                if isinstance(screen, (PlanView, PostmortemView)):", "                if isinstance(screen, (PlanView,)):")],
  [7466], g)
M("LLR-5983.4", "an accent run on an ADDED row", [(PV,
    '_put(cells, ax, ax.cell(a.added), "+", "bold:bright")', '_put(cells, ax, ax.cell(a.added), "+", "bold:accent")')],
  [7467], g)
M("LLR-5983.5", "`┅` in the hue", [(PV,
    '        cells[x] = ("━", hue) if x <= k else ("┅", "soon")', '        cells[x] = ("━", hue) if x <= k else ("┅", hue)')],
  [7468], g)

# ===================================== R3b ===================================================
g = "R3b"
M("LLR-5984.1", "emit the key only with a part", [(RH,
    '        "postmortem": postmortem_part(boards, today, project) if postmortem else None,',
    '        **({"postmortem": _pp} if (_pp := (postmortem_part(boards, today, project) if postmortem else None)) is not None else {}),')],
  [7469], g)
A("HLR-5984", "emit the key only when there is a part", "R3b:LLR-5984.1", g)
M("LLR-5984.2", "compile for a closed project's heading against today (the open form)", [(RH,
    "    if not pm.closed:\n        return c[\"report_h2_open\"]", "    if True:\n        return c[\"report_h2_open\"]")],
  [7470], g)
M("LLR-5984.3", "an empty section for a project with no stage", [(RH,
    "                 if models.project_stages(p)\n                 and (project is None", "                 if True\n                 and (project is None")],
  [7471], g)
M("LLR-5984.4", "skip the archived ones", [(RH,
    '                 and (project is None and p.status in CLOSED or project == f"{bkey}:{p.id}")]',
    '                 and not p.archived\n                 and (project is None and p.status in CLOSED or project == f"{bkey}:{p.id}")]')],
  [7472], g)
READ_ONCE = "        records, _skipped = history.read(board.path, every_kind=True)\n        records = list(records) if records else []\n"
PER_PROJECT = [(RH, READ_ONCE, "        records = []\n"),
               (RH, '            key = f"{bkey}:{p.id}"\n',
                '            key = f"{bkey}:{p.id}"\n            records, _skipped = history.read(board.path, every_kind=True)\n'
                "            records = list(records) if records else []\n")]
M("LLR-5984.5", "read per project", PER_PROJECT, [7473], g)
M("LLR-5984.6", "guard the compile only", [(RH,
    '''            try:
                pm = pmv.compile_postmortem(board, records, p.id, cal, today)
                if project is None:
                    html, order = closed_row_html(pm, bname), pm.end.toordinal()
                else:
                    html, order = section_html(pm, board, hue, today, codes), 0
            except Exception as exc:                 # E3-R3-15: one project's failure is its own
                html = _failed_row(exc) if project is None else \\
                    f'<p class="pm-missing">{_t(_failed(exc))}</p>'
                order = 0
''', '''            try:
                pm = pmv.compile_postmortem(board, records, p.id, cal, today)
            except Exception as exc:
                pm = None
                html = _failed_row(exc) if project is None else \\
                    f'<p class="pm-missing">{_t(_failed(exc))}</p>'
                order = 0
            if pm is not None:
                if project is None:
                    html, order = closed_row_html(pm, bname), pm.end.toordinal()
                else:
                    html, order = section_html(pm, board, hue, today, codes), 0
''')], [7474], g)
M("LLR-5984.7", "read the histories before looking at the flag", [(RH,
    '        "postmortem": postmortem_part(boards, today, project) if postmortem else None,',
    '        "postmortem": (lambda _p: _p if postmortem else None)(postmortem_part(boards, today, project)),')],
  [7493], g)
M("LLR-5985.1", "ignore the end basis", [(RH,
    '    key = {"closed": "report_h2_closed", "last activity": "report_h2_closed_last"}.get(\n        pm.end_basis, "report_h2_closed_unknown")',
    '    key = "report_h2_closed"')], [7475], g)
M("LLR-5985.2", "format R2's values with f-strings (no not-started tile)", [(RH,
    "    if pmv.not_started(pm):\n        first = (c[\"tile_not_started\"][0],", "    if False:\n        first = (c[\"tile_not_started\"][0],")],
  [7476], g)
M("LLR-5985.3", "every roadblock in the SVG", [(RH, "    rbs = pm.roadblocks.rows[:CHART_CAP]", "    rbs = pm.roadblocks.rows")],
  [7477], g)
M("LLR-5985.4", "cap the tables at 50", [(RH,
    "        for r in pm.roadblocks.rows], {5, 6, 7}))", "        for r in pm.roadblocks.rows[:50]], {5, 6, 7}))")], [7478], g)
M("LLR-5985.5", "drop the notes", [(RH, "def _notes(notes) -> str:\n", "def _notes(notes) -> str:\n    return \"\"\n")],
  [7479], g)
M("LLR-5985.6", "a stage name unescaped", [(RH,
    '''    return f'<td class="{cls}">{_t(text)}</td>' if cls else f"<td>{_t(text)}</td>"''',
    '''    return f'<td class="{cls}">{_plain_line(text)}</td>' if cls else f"<td>{_plain_line(text)}</td>"''')],
  [7480], g)
A("HLR-5985", "insert a stage name unescaped", "R3b:LLR-5985.6", g)
M("LLR-5986.1", "the delta from the stage rows' sum", [(RH,
    'f"{pmv.num(s.planned_days)} → {pmv.num(s.actual_days)}", pmv.sgn(s.delta),',
    'f"{pmv.num(s.planned_days)} → {pmv.num(s.actual_days)}", pmv.sgn(sum(r.delta or 0 for r in pm.stages.rows)),')],
  [7481], g)
A("HLR-5986", "take the delta from the stage rows' sum", "R3b:LLR-5986.1", g)
M("LLR-5986.2", "project order", [(RH, "    pending.sort(key=lambda r: r[:3])", "    pending.sort(key=lambda r: r[1:3])")],
  [7482], g)
M("LLR-5987.1", "a chip with no part", [(RW,
    "const SECTIONS = (DATA.postmortem ? ['postmortem'] : []).concat(",
    "const SECTIONS = ['postmortem'].concat(")], [7483], g, note="JS edit; killer nodes are browser nodes")
M("LLR-5987.2", "keep the rows of the projects that have a kept task", [(RW,
    "pm.rows.filter(r => v.p.has(r.project))",
    "pm.rows.filter(r => DATA.tasks.some(t => t.project === r.project && keeps(v, t)))")],
  [7484], g, note="JS edit; killer nodes are browser nodes")
M("LLR-5987.3", "reduce the part by project only", [(RW,
    "  return ok ? pm : null;\n}", "  return view.p.has(pm.project) ? pm : null;\n}")],
  [7485], g, note="JS edit; killer nodes are browser nodes")
M("LLR-5987.4", "render the section into SHELL", [(RW,
    '<section id="s-postmortem" hidden></section>', '<section id="s-postmortem" hidden>Portal Acme</section>')],
  [7486], g)
A("HLR-5987", "build the section into the shell", "R3b:LLR-5987.4", g)
M("LLR-5987.5", "the deck lists the part's HTML", [(RD,
    "    slides += [_project_slide(p, ts, boards, marks, today, i, log)\n               for i, (p, ts) in enumerate(entries)]\n",
    "    slides += [_project_slide(p, ts, boards, marks, today, i, log)\n               for i, (p, ts) in enumerate(entries)]\n"
    '    slides.append(str((d.get("postmortem") or {}).get("html", "")) + str(d.get("postmortem") or ""))\n')],
  [7487], g)
M("LLR-5988.1", "the SVG with every roadblock", [(RH, "    rbs = pm.roadblocks.rows[:CHART_CAP]", "    rbs = pm.roadblocks.rows")],
  [7488], g, serial=True, note="timing test: run serially")
M("LLR-5988.2", "read the history per project", PER_PROJECT, [7489], g, serial=True,
  note="timing test: run serially")
A("HLR-5988", "read the history per project", "R3b:LLR-5988.2", g)


# =============================================================================================
def key_of(m):
    return f"{m['group']}:{m['req']}" + (f"#{m['ident']}" if m["ident"] else "")


# keys that repeat (two NCs of one requirement id, e.g. HLR and LLR on one TC) stay distinct by req id
def _uniq():
    seen = {}
    for m in MUTANTS:
        k = key_of(m)
        if k in seen:
            raise SystemExit(f"duplicate key {k}")
        seen[k] = m


_uniq()


def collect_nodes() -> dict[str, list[str]]:
    """TC number -> node ids (one `--collect-only` over the four files, on the pristine tree)."""
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4home-")}
    p = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--collect-only", *TEST_FILES],
                       cwd=REPO, env=env, capture_output=True, text=True)
    shutil.rmtree(env["HOME"], ignore_errors=True)
    nodes = [ln for ln in p.stdout.splitlines() if "::" in ln]
    out: dict[str, list[str]] = {}
    for n in nodes:
        for tc in re.findall(r"tc[_-](7\d{3})", n, re.I):
            out.setdefault(tc, []).append(n)
    return out


NODES: dict[str, list[str]] = {}


def files_for(m: dict) -> list[str]:
    files = []
    for n in m["tcs"]:
        for node in NODES.get(str(n), []):
            f = node.split("::")[0]
            if f not in files:
                files.append(f)
    return files


def k_expr(m: dict) -> str:
    return " or ".join(f"tc_{n} or tc-{n}" for n in m["tcs"])


def validate() -> list[str]:
    bad = []
    cache: dict[str, str] = {}
    keys = {key_of(m) for m in MUTANTS}
    for m in MUTANTS:
        if m.get("alias"):
            if m["alias"] not in keys:
                bad.append(f"{key_of(m)}: alias {m['alias']} unknown")
            continue
        for file, old, _new in m["edits"]:
            text = cache.setdefault(file, (REPO / file).read_text(encoding="utf-8"))
            n = text.count(old)
            if n != 1:
                line = "?" if n == 0 else text[:text.index(old)].count("\n") + 1
                bad.append(f"{key_of(m)}: anchor matches {n}x (line {line}): {old[:70]!r}")
        if not files_for(m):
            bad.append(f"{key_of(m)}: no test node names TC {m['tcs']}")
    return bad


def anchor_line(m: dict) -> str:
    out = []
    for f, o, _ in m["edits"]:
        t = (REPO / f).read_text(encoding="utf-8")
        out.append(f"{f.split('/')[-1]}:{t[:t.index(o)].count(chr(10)) + 1}")
    return ", ".join(out)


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


def counts(out: str) -> dict:
    c = {}
    for n, word in re.findall(r"(\d+) (passed|failed|skipped|error|errors|deselected)", out.splitlines()[-1] if out.strip() else ""):
        c[word.rstrip("s") if word == "errors" else word] = int(n)
    return c


def run_one(m: dict, tree: Path, pristine: dict) -> dict:
    res = {"req": m["req"], "nc": m["nc"], "group": m["group"], "note": m["note"], "key": key_of(m),
           "tcs": m["tcs"]}
    files = files_for(m)
    res.update(anchor=anchor_line(m), tests=" ".join(f.split("/")[-1] for f in files) + f" -k '{k_expr(m)}'")
    touched: dict[str, str] = {}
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
        c = counts(out)
        fails = re.findall(r"^FAILED (\S+)", out, re.M)
        res["counts"] = c
        if p.returncode == 1:
            res.update(result="KILLED", detail=(fails[0].split("::", 1)[-1][:110] if fails else ""))
        elif p.returncode == 0 and c.get("passed", 0) == 0:
            res.update(result="NOT-APPLICABLE", detail="every node skipped: " + (out.strip().splitlines() or [""])[-1][:80])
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
    global NODES
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if mode == "md":
        return write_md()
    NODES = collect_nodes()
    bad = validate()
    real = [m for m in MUTANTS if not m.get("alias")]
    print(f"{len(MUTANTS)} NC rows ({len(MUTANTS) - len(real)} alias of another row's edit, {len(real)} mutants); "
          f"anchors failed: {len(bad)}")
    for b in bad:
        print("  ANCHOR-MISSING", b)
    if mode == "validate" or bad:
        return 2 if bad else 0
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 10
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    todo = [m for m in real if (only is None or key_of(m) in only)]
    done: dict[str, dict] = {}
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        done = {r["key"]: r for r in json.loads(OUT_JSON.read_text()) if not r.get("alias")}
    files = {e[0] for m in real for e in m["edits"]}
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
            with lock:
                done[key_of(m)] = r
                flush()
                print(f"{r['result']:14s} {key_of(m):22s} {r.get('seconds', 0):6}s  {m['nc'][:48]} | {r.get('detail', '')[:60]}",
                      flush=True)

        with ThreadPoolExecutor(n) as ex:
            list(ex.map(job, batch))

    par = [m for m in todo if not m["serial"] and key_of(m) not in done]
    ser = [m for m in todo if m["serial"] and key_of(m) not in done]
    if par:
        phase(par, workers)
    if ser:
        phase(ser, 1)
    # the alias rows copy their base row
    for m in MUTANTS:
        if m.get("alias") and m["alias"] in done:
            base = done[m["alias"]]
            done[key_of(m)] = {**base, "req": m["req"], "nc": m["nc"], "group": m["group"], "key": key_of(m),
                               "alias": m["alias"], "note": m["note"]}
    flush()
    return 0


def write_md() -> int:
    rows = json.loads(OUT_JSON.read_text())
    by = {r["key"]: r for r in rows}
    lines = []
    for grp, title in (("R3a", "R3a (the postmortem view)"), ("R3b", "R3b (the H section)")):
        sel = [m for m in MUTANTS if m["group"] == grp]
        lines += [f"## {title}", "", "| NC row | negative control | TC | verdict | killed by / note |", "|---|---|---|---|---|"]
        for m in sel:
            r = by.get(key_of(m), {})
            tcs = ",".join(str(t) for t in (m["tcs"] or by.get(m.get("alias", ""), {}).get("tcs", [])))
            verdict = (r.get("result", "NOT-RUN")).lower().replace("-", "-")
            det = (r.get("detail", "") or "").replace("|", "\\|")
            note = (m["note"] or "").replace("|", "\\|")
            lines.append(f"| {m['req']} | {m['nc']} | {tcs} | {verdict} | {det}{' · ' + note if note else ''} |")
        lines.append("")
    OUT_MD.with_suffix(".table.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
