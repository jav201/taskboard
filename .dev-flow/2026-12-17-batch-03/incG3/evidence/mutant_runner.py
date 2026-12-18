#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incG3 (batch 2026-12-17-batch-03).

Filled from the dev-flow template (`skills/dev-flow/scripts/mutant_runner_template.py`),
with incG1/incG2's harness extensions (several product files per mutant, a fresh HOME per
run, a pristine baseline, NO-TESTS and MUTANT-BROKEN). One mutant per negative control (NC)
of `incG3/01-requirements.md`: the 9 HLR NCs and the 50 LLR NCs (LLR-5721.1-.7,
5722.1-.3, 5723.1-.4, 5724.1-.4, 5725.1-.2, 5726.1-.5, 5727.1-.10, 5728.1-.6,
5729.1-.9) — 59 mutants. Generated evidence, never typed by hand.

Variant rule (an NC naming several alternatives gets ONE mutant): the NC's first-named
alternative. When an HLR NC's first alternative restates a defect an LLR mutant of this
battery already realizes, the HLR mutant realizes the same named defect at a different
code site or by a different mechanism (never the same code change twice):
- HLR-5721 (a stage gantt for a stage-less project): `_stage_scope` keeps stage-less
  projects; LLR-5721.4 (route every gantt through the stage frame) is at `render_view`.
- HLR-5722 (blocked bar in the project hue): at the `_stage_cells` call; LLR-5722.2 at
  the tone table.
- HLR-5724 (skip the ownerless roadblock): at `_roadblock_order`; LLR-5724.3 (render no
  row) at the `_roadblock_rows` loop.
- HLR-5725 (a past event in AHEAD): AHEAD reads a reference day 3 days before TODAY;
  LLR-5725.1 drops the roadblock's `>= today` filter.
- HLR-5727 (only the open board, no lens, no focus): at the `render_view` call;
  LLR-5727.1 (compose from the open board only) inside `views._stage_scope`; LLR-5727.7
  (keep the open-board scope after the pick) at `enter_lens`.
- HLR-5728 (never fold): the row builder ignores the fold; LLR-5728.1 (fold 0 always)
  is the fold loop; LLR-5728.4 (one fold for every size) sizes the room at 62 rows.
- HLR-5729 (a bracketed title through a markup parser): `_literal_cell` returns the raw
  cut; LLR-5729.3 is the prototype's `escape(fit(...).rstrip())`.
LLR-5729.7 ("run the stage move on the shipped gantt") removes the move's two no-stages
gates: removing only the stage-mode gate is an equivalent mutant (the `if not order`
gate refuses with the same words on a stage-less project).

Target rule: `-k` holds the TC ids the NC line names; the test files are every one of
the three incG3 test files defining a test whose name holds one of those ids (computed
by `files_for`, never typed per mutant).

Contract (the template's, kept):
- Each mutant is applied to the PRISTINE copy of the product file(s), one mutant at a
  time, in a scratch copy of the tree (never the working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the battery
  runs (`validate_anchors()`); a missing (or non-unique) anchor is ANCHOR-MISSING and
  never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (a finding to rule, never a kill) / NO-TESTS
  (pytest exit 5: the -k selected nothing — never a kill) / MUTANT-BROKEN (the mutated
  file does not compile — never a kill).
- pytest runs with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`, ONE node family per mutant with `-k`, HOME pointed at a fresh
  temporary folder for every run. A pristine baseline of every target runs first: a
  red baseline voids the battery.

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d> [--validate]
"""
from __future__ import annotations

import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/g3-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-03/incG3/evidence/e4-incG3-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
    else Path(tempfile.mkdtemp(prefix="incG3-mutants-"))
TREE = SCRATCH / "tree"

V = "taskboard/views.py"
A = "taskboard/app.py"
K = "taskboard/keymap.py"

TEST_FILES = ("tests/test_stage_gantt_frame.py", "tests/test_stage_gantt_lower.py",
              "tests/test_stage_gantt_keys.py")

# --- shared pristine snippets ---------------------------------------------------
SCOPE_CALL = ("        scope = _stage_scope(board, gantt_focus, show_archived, "
              "today or date.today())")
SCOPE_PROJECTS = ("    projects = [p for p in board.projects\n"
                  "                if not p.archived and models.project_stages(p)]")
LITERAL_RET = '        cut = cut.rstrip(" ")\n    return _literal(cut)'

# (name, [(path, old, new), ...], pytest -k expression)
MUTANTS = [
    # ---- HLR negative controls --------------------------------------------------
    ("HLR-5721 stage gantt for a project with no stages", [(V,
        SCOPE_PROJECTS,
        "    projects = [p for p in board.projects\n"
        "                if not p.archived]")],
     "TC_6384"),
    ("HLR-5722 blocked stage's bar in its project hue (at the _stage_cells call)", [(V,
        "            add(_stage_grow(ax, geo, slabel, _stage_cells(ax, st, tone, today, state),",
        "            add(_stage_grow(ax, geo, slabel, _stage_cells(ax, st, hue if state == "
        "\"blocked\" else tone, today, state),")],
     "TC_6386"),
    ("HLR-5723 omit the open roadblocks' lanes", [
        (V, "            out += [lane(sp, rb) for rb in sp.opens if rb.entry.stage == st.id]",
            "            pass"),
        (V, "        out += [lane(sp, rb) for rb in sp.opens]\n    return out",
            "        pass\n    return out")],
     "TC_6390"),
    ("HLR-5724 skip a roadblock with no owner (at the roadblock order)", [(V,
        "    items = [(sp, rb) for sp in projs for rb in sp.opens]\n\n    def key(item):",
        "    items = [(sp, rb) for sp in projs for rb in sp.opens if rb.entry.owner]\n\n"
        "    def key(item):")],
     "TC_6394"),
    ("HLR-5725 include a past event in AHEAD (reference day before TODAY)", [(V,
        "        low.append(_ahead_line(projs, w, today))",
        "        low.append(_ahead_line(projs, w, today - timedelta(days=3)))")],
     "TC_6396"),
    ("HLR-5726 drop THREAD at 196x62", [(V,
        "    low += _thread_lines(projs, sel, w, h, today, people)",
        "    pass")],
     "TC_6398"),
    ("HLR-5727 ignore the lens and focus, draw only the open board (render_view)", [(V,
        SCOPE_CALL,
        "        scope = _stage_scope(getattr(board, \"open_board\", board), None, "
        "show_archived, today or date.today())")],
     "TC_6401"),
    ("HLR-5728 never fold (the row builder draws fold 0 at every level)", [(V,
        "    out: list[str] = []\n    sel_stage = None",
        "    out: list[str] = []\n    fold = 0\n    sel_stage = None")],
     "TC_6407 or TC_6409"),
    ("HLR-5729 feed a bracketed title through the markup parser (raw cut)", [(V,
        LITERAL_RET,
        '        cut = cut.rstrip(" ")\n    return cut')],
     "TC_6413 or TC_6414"),

    # ---- LLR negative controls: 4.1 the stage gantt and its axis ---------------
    ("LLR-5721.1 always draw the blocked-stages part (0 blocked stages)", [(V,
        "    bits = []\n    if blocked:\n",
        "    bits = []\n    if True:\n")],
     "TC_6381"),
    ("LLR-5721.2 axis fitted to the open tasks' due dates, not stages and entries", [(V,
        "        for st in sp.stages:\n"
        "            for value in (st.start, st.end, st.closed):\n"
        "                d = parse_iso(value)\n"
        "                if d is not None:\n"
        "                    days.append(d)\n"
        "        for e in sp.top:\n"
        "            d = parse_iso(e.at)\n"
        "            if d is not None:\n"
        "                days.append(d)\n",
        "        for key, ts in sp.tasks.items():\n"
        "            if key is not None and sp.states.get(key) == \"done\":\n"
        "                continue\n"
        "            for t in ts:\n"
        "                d = parse_iso(t.due_date)\n"
        "                if d is not None:\n"
        "                    days.append(d)\n")],
     "TC_6382"),
    ("LLR-5721.3 draw a task under its project rather than its stage", [
        (V, "        add(_stage_grow(ax, geo, label, cells, chip, label_w, chip_w, w))\n"
            "        for st in sp.stages:",
            "        add(_stage_grow(ax, geo, label, cells, chip, label_w, chip_w, w))\n"
            "        for _st in sp.stages:\n"
            "            for t in tasks.get(_st.id, []):\n"
            "                add(task_row(sp, t), key=(\"task\", t.id), tid=t.id)\n"
            "        for st in sp.stages:"),
        (V, "            if show:\n"
            "                for t in ts:\n"
            "                    add(task_row(sp, t), key=(\"task\", t.id), tid=t.id)\n"
            "        loose = tasks.get(None, [])",
            "            pass\n"
            "        loose = tasks.get(None, [])")],
     "TC_6383"),
    ("LLR-5721.4 route every gantt through the stage frame (render_view)", [(V,
        SCOPE_CALL,
        "        scope = (_stage_scope(board, gantt_focus, show_archived, today or date.today())\n"
        "                 or StageScope((), (), (), False, False, None, "
        "getattr(board, \"label\", None)))")],
     "TC_6384"),
    ("LLR-5721.5 month row marks the selected task's project milestones as shipped", [(V,
        "    mcells = gantt_month_row(ax, today, marks)\n"
        "    dcells, _meta = gantt_day_row(ax, today, None)",
        "    marks = {}\n"
        "    _st = board.task_by_id(sel[1]) if sel and sel[0] == \"task\" and len(sel) == 2 "
        "else None\n"
        "    _sp = board.project_by_id(_st.project_id) if _st is not None else None\n"
        "    if _sp is not None:\n"
        "        for _t in board.tasks:\n"
        "            if (_t.project_id == _sp.id and _t.milestone and not _t.archived\n"
        "                    and (_md := parse_iso(_t.due_date)) and 0 <= ax.cell(_md) < ax.w):\n"
        "                marks[ax.cell(_md)] = tuple(milestone_mark(_t, board, today)[:2])\n"
        "    mcells = gantt_month_row(ax, today, marks)\n"
        "    dcells, _meta = gantt_day_row(ax, today, None)")],
     "TC_6480"),
    ("LLR-5721.6 branch the actions on view_mode == gantt alone", [(A,
        "        return views_stage_scope(self.board, self.focused_project_id, "
        "self.show_archived,\n"
        "                                 date.today())",
        "        return (views_stage_scope(self.board, self.focused_project_id, "
        "self.show_archived,\n"
        "                                  date.today()) or \"gantt\")")],
     "TC_6481"),
    ("LLR-5721.7 leave the unstaged tasks out of the body", [(V,
        "        loose = tasks.get(None, [])",
        "        loose = []")],
     "TC_6492"),

    # ---- 4.2 the stage colour rule and the overrun ------------------------------
    ("LLR-5722.1 blocked stage glyph in the project hue", [(V,
        '"blocked": ("▲", "over"), "late"',
        '"blocked": ("▲", None), "late"')],
     "TC_6385"),
    ("LLR-5722.2 whole bar in the project hue for a blocked stage (tone table)", [(V,
        '            tone = {"done": "reached", "blocked": "over"}.get(state, hue)',
        '            tone = {"done": "reached"}.get(state, hue)')],
     "TC_6386"),
    ("LLR-5722.3 draw no overrun run", [(V,
        "    if closed is not None and closed > e:\n        z = ax.end_cell(closed)",
        "    if False:\n        z = ax.end_cell(closed)")],
     "TC_6387"),

    # ---- 4.3 the LOG band --------------------------------------------------------
    ("LLR-5723.1 a LOG row for every stage, entries or not", [(V,
        "            es = [e for e in sp.top if e.stage == st.id]\n"
        "            if not es:\n"
        "                continue",
        "            es = [e for e in sp.top if e.stage == st.id]")],
     "TC_6388"),
    ("LLR-5723.2 resolved roadblocks drawn over notes", [
        (V, '    cells = [(" ", "dim")] * ax.w\n'
            "    for e in items:\n"
            '        if e.kind != "roadblock":',
            '    cells = [(" ", "dim")] * ax.w\n'
            "    for e in items:\n"
            "        _log_point_marks(cells, ax, e)\n"
            "    for e in items:\n"
            '        if e.kind != "roadblock":'),
        (V, '        _log_put(cells, ax, r, "✓", "done")\n'
            "    for e in items:\n"
            "        _log_point_marks(cells, ax, e)\n"
            "    return cells",
            '        _log_put(cells, ax, r, "✓", "done")\n'
            "    return cells")],
     "TC_6389"),
    ("LLR-5723.3 silent roadblock's missed-date diamond in soon", [(V,
        '        _log_put(cells, ax, nxt, "◇", "over")',
        '        _log_put(cells, ax, nxt, "◇", "soon")')],
     "TC_6390"),
    ("LLR-5723.4 index the field with the out-of-range cell", [(V,
        "    x = ax.cell(d)\n    if 0 <= x < len(cells):\n        cells[x] = (glyph, tone)",
        "    x = ax.cell(d)\n    cells[x] = (glyph, tone)")],
     "TC_6391"),

    # ---- 4.4 OPEN ROADBLOCKS ------------------------------------------------------
    ("LLR-5724.1 roadblocks sorted by opening date", [(V,
        "    return sorted(items, key=key)",
        "    return sorted(items, key=lambda it: parse_iso(it[1].opened) or date.max)")],
     "TC_6392"),
    ("LLR-5724.2 omit `was <md next>` after NO FOLLOW-UP", [(V,
        "        if not narrow and nxt is not None:\n            was = ",
        "        if False:\n            was = ")],
     "TC_6393"),
    ("LLR-5724.3 render no row when the owner is None (rows loop)", [(V,
        "    for sp, rb in order:\n"
        "        key = (\"entry\", sp.project.id, rb.entry.id)",
        "    for sp, rb in order:\n"
        "        if not rb.entry.owner:\n"
        "            continue\n"
        "        key = (\"entry\", sp.project.id, rb.entry.id)")],
     "TC_6394"),
    ("LLR-5724.4 keep the 180-column layout below 180 columns", [(V,
        "    wide, narrow = width >= 180, width < 100\n    fol_w = 19 if narrow else 31",
        "    wide, narrow = True, False\n    fol_w = 19 if narrow else 31")],
     "TC_6395"),

    # ---- 4.5 AHEAD ------------------------------------------------------------------
    ("LLR-5725.1 include the silent roadblock's past follow-up date", [(V,
        "            if nxt is not None and nxt >= today:\n"
        "                ev.append((nxt, 1, c(\"◇\", \"ink\"),",
        "            if nxt is not None:\n"
        "                ev.append((nxt, 1, c(\"◇\", \"ink\"),")],
     "TC_6396"),
    ("LLR-5725.2 draw a partial piece cut with an ellipsis", [(V,
        "        if used + n > width - 1:\n            break",
        "        if used + n > width - 1:\n"
        "            rest = width - 1 - used\n"
        "            if rest > 0:\n"
        "                out += c(_literal(fit(when + _strip(glyph) + \" \" + plain, rest)), tone)\n"
        "                used += rest\n"
        "            break")],
     "TC_6397"),

    # ---- 4.6 THREAD -----------------------------------------------------------------
    ("LLR-5726.1 always pick the first roadblock by board order", [(V,
        "    if pick is None:\n        order = _roadblock_order(projs, today)",
        "    if pick is None:\n        pick = blocks[0]\n"
        "    if pick is None:\n        order = _roadblock_order(projs, today)")],
     "TC_6398"),
    ("LLR-5726.2 silent line's days as the opening age", [(V,
        'f"{rb.silent_days} days", "over"))',
        'f"{max(0, (today - parse_iso(rb.opened)).days)} days", "over"))')],
     "TC_6399"),
    ("LLR-5726.3 omit the stakeholder's email", [(V,
        'for x in (person.role, getattr(person, "email", ""))',
        "for x in (person.role,)")],
     "TC_6400"),
    ("LLR-5726.4 draw THREAD whenever a roadblock is open (no 45-row gate)", [(V,
        "    if height < STAGE_THREAD_MIN_ROWS:\n        return []\n    blocks = ",
        "    blocks = ")],
     "TC_6482"),
    ("LLR-5726.5 draw every follow-up", [(V,
        "    more = max(0, len(fs) - THREAD_FOLLOW_MAX)",
        "    more = 0")],
     "TC_6483"),

    # ---- 4.7 scope and finished project ---------------------------------------------
    ("LLR-5727.1 compose the scope from the open board only (views._stage_scope)", [(V,
        SCOPE_PROJECTS,
        "    projects = [p for p in getattr(board, \"open_board\", board).projects\n"
        "                if not p.archived and models.project_stages(p)]")],
     "TC_6401"),
    ("LLR-5727.2 F cycles the board's projects whether staged or not", [(A,
        "        if self._stage_scope() is not None:\n"
        "            # the stage gantt (LLR-5727.2)",
        "        if False:\n"
        "            # the stage gantt (LLR-5727.2)")],
     "TC_6402"),
    ("LLR-5727.3 a finished project treated as active in a multi-project scope", [(V,
        "    active = tuple(out) if single else tuple(s for s in out if not s.finished)\n"
        "    finished = () if single else tuple(s for s in out if s.finished)",
        "    active = tuple(out)\n    finished = ()")],
     "TC_6403"),
    ("LLR-5727.4 RETRO block drawn with the OPEN ROADBLOCKS list", [(V,
        "        low = _retro_rows(board, projs[0], w, h, sel, low_keys, 0, today)\n    else:",
        "        low = _retro_rows(board, projs[0], w, h, sel, low_keys, 0, today)\n"
        "        low += _roadblock_rows(projs, w, sel, {}, 0, today, people)\n    else:")],
     "TC_6404"),
    ("LLR-5727.5 omit the held count", [(V,
        'f" · held {held}d")',
        '"")')],
     "TC_6405"),
    ("LLR-5727.6 filtered_board(board, query) as the stage scope", [(V,
        SCOPE_CALL,
        "        scope = _stage_scope(filtered_board(board, query, show_archived) if query "
        "else board,\n"
        "                             gantt_focus, show_archived, today or date.today())")],
     "TC_6406"),
    ("LLR-5727.7 keep the open-board scope after the pick (enter_lens)", [(A,
        "        self.lens_tag = stored\n        self.board = lens",
        "        self.lens_tag = stored\n"
        "        self.board = lens if self._stage_scope() is None else self.board")],
     "TC_6484"),
    ("LLR-5727.8 esc clears the focus before the search", [(A,
        "        stage = self._stage_scope() is not None\n        if self.search_query:",
        "        stage = self._stage_scope() is not None\n"
        "        if stage and self.focused_project_id is not None:\n"
        "            self.focused_project_id = None\n"
        "            self.stage_sel = None\n"
        "            self.refresh_view()\n"
        "            return\n"
        "        if self.search_query:")],
     "TC_6485"),
    ("LLR-5727.9 hand incG2 selected_task_id instead of stage_sel", [(A,
        '        sel = getattr(self, "stage_sel", None)',
        '        sel = ("task", self.selected_task_id)')],
     "TC_6486"),
    ("LLR-5727.10 draw every resolved roadblock and every read-back line", [
        (V, "RETRO_ROWS_MAX = 20 ", "RETRO_ROWS_MAX = 10**9 "),
        (V, "READ_BACK_MAX = 60 ", "READ_BACK_MAX = 10**9 ")],
     "TC_6487"),

    # ---- 4.8 folds, lower half, frame -------------------------------------------------
    ("LLR-5728.1 pick fold 0 always", [(V,
        "    for fold in range(5):",
        "    for fold in range(1):")],
     "TC_6407"),
    ("LLR-5728.2 legend pinned above the lower half", [(V,
        "    lower = len(lines)\n    lines += low\n    lines.append(_stage_legend(w))",
        "    lines.append(_stage_legend(w))\n    lower = len(lines)\n    lines += low")],
     "TC_6408"),
    ("LLR-5728.3 pad a row only to width - 1", [(V,
        '        return c(_literal(fit(_strip(markup), w)), "mut")\n    return _pad(markup, w)',
        '        return c(_literal(fit(_strip(markup), w)), "mut")\n'
        "    return _pad(markup, w - 1)")],
     "TC_6418"),
    ("LLR-5728.4 one fold for every size (room sized for 62 rows)", [(V,
        "    room = h - (len(top) + 1 + 1 + len(log)) - len(low)",
        "    room = 62 - (len(top) + 1 + 1 + len(log)) - len(low)")],
     "TC_6410"),
    ("LLR-5728.5 omit the folded count", [(V,
        '            folded = f" {len(ts)}▸" if (not show and ts) else ""',
        '            folded = ""')],
     "TC_6488"),
    ("LLR-5728.6 slice the frame at height - 1 rows", [(V,
        "    return to_text(lines, h, w, pinned=1), dict(sorted(keys.items()))",
        "    lines = lines[:h - 1] + lines[-1:]\n"
        "    return to_text(lines, h, w, pinned=1), dict(sorted(keys.items()))")],
     "TC_6409"),

    # ---- 4.9 selection, keys, markup safety --------------------------------------------
    ("LLR-5729.1 keep the selection on a task whose row the fold dropped", [(A,
        "        if sel[0] == \"task\" and len(sel) == 2:\n"
        "            task = self.board.task_by_id(sel[1])",
        "        if sel[0] == \"task\" and len(sel) == 2:\n"
        "            return sel\n"
        "            task = self.board.task_by_id(sel[1])")],
     "TC_6411"),
    ("LLR-5729.2 bind another key (alt+s) for the stage gantt", [(K,
        '    Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), '
        'group="task"),',
        '    Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), '
        'group="task"),\n'
        '    Key("alt+s", "alt+s", "stage_move(1)", "Stage", views=("gantt",), group="task"),')],
     "TC_6412"),
    ("LLR-5729.3 cut name painted through rich.markup.escape after rstrip", [(V,
        LITERAL_RET,
        '        cut = cut.rstrip(" ")\n    return escape(cut.rstrip())')],
     "TC_6413"),
    ("LLR-5729.4 date.fromisoformat on the stored stage dates without a guard", [(V,
        "    s, e = parse_iso(stage.start), parse_iso(stage.end)",
        "    s, e = date.fromisoformat(stage.start), date.fromisoformat(stage.end)")],
     "TC_6414"),
    ("LLR-5729.5 `<` from no stage clamps to the first stage", [(A,
        "            if delta < 0:\n"
        "                refuse(\"This task is in no stage: < has no previous stage.\")\n"
        "                return\n"
        "            j = 0",
        "            j = 0")],
     "TC_6420"),
    ("LLR-5729.6 save without the try/rollback", [(A,
        "        try:\n"
        "            self.board.save_atomic()\n"
        "        except (OSError, PermissionError) as exc:\n"
        "            task.stage = before\n"
        "            if self._undo_stack and self._undo_stack[-1] is entry:\n"
        "                self._undo_stack.pop()\n"
        "            self.refresh_view()\n"
        "            self.notify(f\"Could not save the board: {exc}\", title=\"Stage\",\n"
        "                        severity=\"warning\", markup=False)\n"
        "            return\n",
        "        self.board.save_atomic()\n")],
     "TC_6489"),
    ("LLR-5729.7 run the stage move on the shipped gantt (both no-stages gates gone)", [
        (A, "        if self._stage_scope() is None:\n"
            "            refuse(\"This task's project has no stages.\")\n"
            "            return\n", ""),
        (A, "        if not order:\n"
            "            refuse(\"This task's project has no stages.\")\n"
            "            return\n", "")],
     "TC_6490"),
    ("LLR-5729.8 record the move with _snapshot(task) alone", [(A,
        '        entry = {"task_id": task.id, "fields": {"stage": before}}',
        "        entry = self._snapshot(task)")],
     "TC_6491"),
    ("LLR-5729.9 stage move bound to shift+comma", [(K,
        '    Key("less_than_sign", "<", "stage_move(-1)"',
        '    Key("shift+comma", "<", "stage_move(-1)"')],
     "TC_6419"),
]


def files_for(k: str) -> list[str]:
    """The test files defining a test whose name holds one of the TC ids in `k`."""
    tokens = re.findall(r"TC_\d+", k, flags=re.IGNORECASE)
    out = []
    for tf in TEST_FILES:
        text = (REPO / tf).read_text(encoding="utf-8")
        if any(re.search(rf"def test_\w*{t}(?!\d)", text, flags=re.IGNORECASE)
               for t in tokens):
            out.append(tf)
    return out


class AnchorMissing(Exception):
    pass


def validate_anchors(mutants=None) -> list[str]:
    """Every `old` must occur exactly once in the pristine file (0 = missing,
    >1 = ambiguous: both are ANCHOR-MISSING, never a verdict)."""
    missing = []
    for name, replacements, _k in (MUTANTS if mutants is None else mutants):
        for path, old, _new in replacements:
            text = (REPO / path).read_text(encoding="utf-8")
            n = text.count(old)
            if n != 1:
                missing.append(f"{name}: {path} x{n} {old[:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    # the product, the tests, and the committed examples the tests read
    for name in ("taskboard", "tests", ".dev-flow"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml", "README.md"):   # pytest rootdir config; the key-seat law
        shutil.copy2(REPO / name, TREE / name)


def _env() -> dict:
    """A fresh temporary HOME for every run: no test can reach the real home."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=SCRATCH))
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_DATA_HOME"] = str(home / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env.pop("PYTHONPATH", None)
    return env


def run_pytest(k: str, testfiles: list[str], timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf", *testfiles, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_env(),
    )
    out = proc.stdout.strip().splitlines()
    failed = [ln for ln in out if ln.startswith("FAILED")][:4]
    tail = "\n".join(failed + out[-1:] if failed else out[-2:])
    return proc.returncode, tail


def baseline() -> list[str]:
    """The pristine tree: `taskboard` imports from the scratch tree, and every
    target node family is green. Returns transcript lines; raises on a red one."""
    lines = []
    probe = subprocess.run([PY, "-c", "import taskboard; print(taskboard.__file__)"],
                           cwd=TREE, capture_output=True, text=True, env=_env())
    where = probe.stdout.strip()
    lines.append(f"baseline: taskboard imported from {where}")
    if not where.startswith(str(TREE)):
        raise SystemExit(f"taskboard is not imported from the scratch tree: {where!r}")
    by_file: dict[str, set[str]] = {}
    for _name, _r, k in MUTANTS:
        for tf in files_for(k):
            by_file.setdefault(tf, set()).update(x.strip() for x in k.split(" or "))
    for tf, ks in sorted(by_file.items()):
        k = " or ".join(sorted(ks))
        code, tail = run_pytest(k, [tf], timeout=1800)
        lines.append(f"baseline {tf}: exit {code} target -k {k}")
        lines.extend(f"    {t}" for t in tail.splitlines())
        if code != 0:
            print("\n".join(lines))
            raise SystemExit(f"pristine baseline RED for {tf}: the battery is void")
    lines.append("")
    return lines


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    no_files = [name for name, _r, k in MUTANTS if not files_for(k)]
    if no_files:
        print("NO TEST FILE for:", no_files)
        return 2
    if "--validate" in sys.argv:
        print(f"anchors OK: {len(MUTANTS)} mutants, every anchor unique in its pristine file")
        for name, _r, k in MUTANTS:
            print(f"  {name} -> -k {k} in {' '.join(files_for(k))}")
        return 0
    prepare_tree()
    pristine = {}
    for _name, replacements, _k in MUTANTS:
        for path, _old, _new in replacements:
            pristine.setdefault(path, (TREE / path).read_text(encoding="utf-8"))
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incG3, batch 2026-12-17-batch-03)",
             f"tree: scratch copy {TREE} of {REPO} (the worktree is never edited)", ""]
    lines += baseline()
    counts: dict[str, int] = {}
    for name, replacements, k in MUTANTS:
        testfiles = files_for(k)
        texts = dict(pristine)
        for path, old, new in replacements:
            texts[path] = texts[path].replace(old, new, 1)
        touched = sorted({path for path, _o, _n in replacements})
        for path in touched:
            (TREE / path).write_text(texts[path], encoding="utf-8")
        broken = []
        for path in touched:
            try:
                py_compile.compile(str(TREE / path), doraise=True,
                                   cfile=str(SCRATCH / "compile-check.pyc"))
            except py_compile.PyCompileError as exc:
                broken.append(f"{path}: {exc.msg.strip().splitlines()[-1]}")
        if broken:
            verdict, code, tail = "MUTANT-BROKEN", None, "\n".join(broken)
        else:
            try:
                code, tail = run_pytest(k, testfiles)
                verdict = ("NO-TESTS" if code == 5 else "KILLED" if code != 0 else "SURVIVED")
            except subprocess.TimeoutExpired:
                verdict, code, tail = "TIMEOUT", None, "(needs ruling)"
        for path in touched:
            (TREE / path).write_text(pristine[path], encoding="utf-8")
        counts[verdict] = counts.get(verdict, 0) + 1
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k} in {' '.join(testfiles)}"
                     f" [mutated: {', '.join(touched)}]")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        print(lines[-2 - len(tail.splitlines())], flush=True)
    lines.append("counts: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items()))
                 + f" — total {len(MUTANTS)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
