#!/usr/bin/env python3
"""E4 mutant battery for incT3 (batch 2026-12-17-batch-01) — negative controls.

Copied from the dev-flow mutant runner template and filled for incT3.  One
MUTANTS entry per planned negative control in `incT3/01-requirements.md` that
names a code change: the 9 HLR NCs and the 45 LLR NCs (54 total).

Contract (from the template):
- Each mutant is applied to the PRISTINE working-tree copy of its product
  file(s), one mutant at a time, in a scratch copy of the tree (never the
  working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (`validate_anchors()`); a missing or ambiguous anchor is
  ANCHOR-MISSING and never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
  green — a finding) / ANCHOR-MISSING (edit did not apply — fix the anchor) /
  TIMEOUT (the run outlived the per-mutant budget — a finding to rule, never a
  kill).
- pytest is run with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`, targeting ONE node family per mutant with `-k`.
- Every pytest process gets HOME (and the XDG dirs) moved to a scratch folder:
  no test touches the operator's real home or clipboard.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]      # repo root: evidence/inc/batch/.dev-flow/repo
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-01/incT3/evidence/e4-incT3-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "/home/javierg/.hermes/cache/scratch/e4-incT3-mut-YRLsi2")
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
PRODUCT_FILES = ("taskboard/lens.py", "taskboard/app.py",
                 "taskboard/modals.py", "taskboard/keymap.py")
L0 = "tests/test_lens.py"
APP = "tests/test_lens_app.py"
TIMEOUT = 300

LENS = "taskboard/lens.py"
APP_PY = "taskboard/app.py"
MODALS = "taskboard/modals.py"
KEYMAP = "taskboard/keymap.py"

# ---- shared pristine anchors ------------------------------------------------
MERGE_LOOP = ("    for ph in other_phases:\n"
              "        for name in ph[:-1]:")
OPEN_ONLY = ("    for ph in []:\n"
             "        for name in ph[:-1]:")

def _serialized_lens():
    return [(
        "    def _serialized(self) -> str:\n"
        "        return self.open_board._serialized()\n",
        "    def _serialized(self) -> str:\n"
        "        return Board._serialized(self)\n",
    )]

def _ignore_hash():
    return [(
        "    def action_tag_lens(self) -> None:\n"
        '        """`#` in kanban/gantt: read every active board now, open the picker."""\n'
        "        if self.view_mode not in (\"kanban\", \"gantt\") or len(self.screen_stack) > 1:\n"
        "            return\n",
        "    def action_tag_lens(self) -> None:\n"
        '        """`#` in kanban/gantt: read every active board now, open the picker."""\n'
        "        return\n"
        "        if self.view_mode not in (\"kanban\", \"gantt\") or len(self.screen_stack) > 1:\n"
        "            return\n",
    )]

def _phase_guard():
    return [(
        "        if self._foreign_refusal():\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            return\n"
        "        board = self._real_board()\n"
        "        lens_on = self._lens_on()\n"
        "        idx = board.phase_index(task) + delta\n",
        "        if False:\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            return\n"
        "        board = self._real_board()\n"
        "        lens_on = self._lens_on()\n"
        "        idx = board.phase_index(task) + delta\n",
    )]

def _keep_lens_jump():
    return [(
        "                open_on_board(self, rec.board_id, rec.original_id)\n"
        "                return\n",
        "                self.refresh_view()\n"
        "                return\n",
    )]

def _marks_number_sign():
    return [(
        '    Key("percent_sign", "%", "marks_manager", "Milestone classes", group="misc", bar=False),\n',
        '    Key("number_sign", "#", "marks_manager", "Milestone classes", group="misc", bar=False),\n',
    )]

def _cache_rows():
    return [(
        "        srcs = sources(self)\n"
        "        rows = tag_rows(srcs)\n"
        "        notices = tag_notices(srcs)\n"
        "        self.push_screen(TagPicker(rows, self.lens_tag, notices), self._on_tag)\n",
        "        if not hasattr(self, \"_mut_rows\"):\n"
        "            srcs = sources(self)\n"
        "            self._mut_rows = tag_rows(srcs)\n"
        "            self._mut_notices = tag_notices(srcs)\n"
        "        rows = self._mut_rows\n"
        "        notices = self._mut_notices\n"
        "        self.push_screen(TagPicker(rows, self.lens_tag, notices), self._on_tag)\n",
    )]

def _permission_propagates():
    return [(
        "        except FileNotFoundError:\n"
        "            state = \"missing\"\n"
        "        except (OSError, ValueError, TypeError, RecursionError):\n"
        "            state = \"unreadable\"\n",
        "        except FileNotFoundError:\n"
        "            state = \"missing\"\n"
        "        except (ValueError, TypeError, RecursionError):\n"
        "            state = \"unreadable\"\n",
    )]

# (name, target TC, [(product file, old, new), ...], pytest -k, test file)
MUTANTS = [
    # ---- HLR NCs (9) --------------------------------------------------------
    ("HLR-5621_NC_ignore-hash", "TC-5981",
     [(APP_PY, *_ignore_hash()[0])], "TC_5981", APP),
    ("HLR-5622_NC_no-prefix-on-copies", "TC-5989", [
        (LENS, "                q.id = f\"{entry_id}:{p.id}\"\n",
         "                q.id = p.id\n"),
        (LENS, "                u.id = f\"{entry_id}:{t.id}\"\n",
         "                u.id = t.id\n"),
    ], "TC_5989", L0),
    ("HLR-5623_NC_open-phases-only", "TC-5992",
     [(LENS, MERGE_LOOP, OPEN_ONLY)], "TC_5992", L0),
    ("HLR-5624_NC_foreign-phase-moves", "TC-5994",
     [(APP_PY, *_phase_guard()[0])], "TC_5994", APP),
    ("HLR-5625_NC_serialized-lens", "TC-6017",
     [(LENS, *_serialized_lens()[0])], "TC_6017", L0),
    ("HLR-5626_NC_keep-lens-on-jump", "TC-6000",
     [(APP_PY, *_keep_lens_jump()[0])], "TC_6000", APP),
    ("HLR-5627_NC_marks-stays-number-sign", "TC-6003",
     [(KEYMAP, *_marks_number_sign()[0])], "TC_6003", L0),
    ("HLR-5628_NC_cache-picker-rows", "TC-6007",
     [(APP_PY, *_cache_rows()[0])], "TC_6007", APP),
    ("HLR-5629_NC_permission-propagates", "TC-6013",
     [(LENS, *_permission_propagates()[0])], "TC_6013", L0),

    # ---- LLR-5621: the tag picker ------------------------------------------
    ("LLR-5621.1_NC_initial-cursor-zero", "TC-5981", [(
        MODALS,
        "        for i, row in enumerate(self.rows):\n"
        "            if row.tag is not None:\n"
        "                return i\n"
        "        return 0\n",
        "        for i, row in enumerate(self.rows):\n"
        "            if row.tag is not None:\n"
        "                return 0\n"
        "        return 0\n",
    )], "TC_5981", APP),
    ("LLR-5621.2_NC_drop-head-subtitle", "TC-5982", [(
        MODALS,
        '    HEAD = "Filter by tag · every board, one view"\n',
        '    HEAD = "Filter by tag"\n',
    )], "TC_5982", APP),
    ("LLR-5621.3_NC_every-board-last", "TC-5983", [(
        LENS,
        "    order: list[str | None] = [None] + sorted(k for k in rows if k is not None)\n",
        "    order: list[str | None] = sorted(k for k in rows if k is not None) + [None]\n",
    )], "TC_5983", APP),
    ("LLR-5621.4_NC_wrap-past-last", "TC-5984", [(
        MODALS,
        "        new = max(0, min(len(self.rows) - 1, self.cursor + delta))\n",
        "        new = (self.cursor + delta) % len(self.rows)\n",
    )], "TC_5984", APP),
    ("LLR-5621.5_NC_enter-returns-none", "TC-5985", [(
        MODALS,
        "        self.dismiss(\"*\" if row.tag is None else row.tag)\n",
        "        self.dismiss(None)\n",
    )], "TC_5985", APP),
    ("LLR-5621.6_NC_esc-chooses", "TC-5986", [(
        MODALS,
        "    def action_cancel(self) -> None:\n"
        "        self.dismiss(None)\n"
        "\n"
        "\n"
        "class TemplatePicker(ModalScreen[tuple[str, str] | None]):\n",
        "    def action_cancel(self) -> None:\n"
        "        self.action_choose()\n"
        "\n"
        "\n"
        "class TemplatePicker(ModalScreen[tuple[str, str] | None]):\n",
    )], "TC_5986", APP),
    ("LLR-5621.7_NC_no-clip-row", "TC-6018", [(
        MODALS,
        "        full = \"\".join(text for text, _style in pieces)\n"
        "        if cell_len(full) <= width:\n"
        "            return pieces\n",
        "        full = \"\".join(text for text, _style in pieces)\n"
        "        if True:\n"
        "            return pieces\n",
    )], "TC_6018", APP),

    # ---- LLR-5622: composing the lens --------------------------------------
    ("LLR-5622.1_NC_registry-order", "TC-5987", [(
        LENS,
        "    src_list = list(srcs)\n"
        "    open_index = None\n",
        "    src_list = sorted(srcs, key=lambda s: str(_unpack(s)[0]))\n"
        "    open_index = None\n",
    )], "TC_5987", L0),
    ("LLR-5622.2_NC_copy-open-board", "TC-5988", [(
        LENS,
        "            q = p if own else copy.copy(p)\n",
        "            q = copy.copy(p)\n",
    )], "TC_5988", L0),
    ("LLR-5622.3_NC_unprefixed-copy-ids", "TC-5989", [(
        LENS,
        "                u.id = f\"{entry_id}:{t.id}\"\n",
        "                u.id = t.id\n",
    )], "TC_5989", L0),
    ("LLR-5622.4_NC_every-task-in-star", "TC-5990", [(
        LENS,
        "        for t in board.tasks:\n"
        "            if t.project_id not in remap:\n"
        "                continue\n",
        "        for t in board.tasks:\n"
        "            if tag is not None and t.project_id not in remap:\n"
        "                continue\n",
    )], "TC_5990", L0),
    ("LLR-5622.5_NC_no-recompose", "TC-5991", [(
        APP_PY,
        "        if not self._lens_on() or self._lens_sources is None:\n"
        "            if self._lens_on():\n"
        "                self.refresh_view()\n"
        "            return\n",
        "        if True:\n"
        "            if self._lens_on():\n"
        "                self.refresh_view()\n"
        "            return\n",
    )], "TC_5991", APP),
    ("LLR-5622.6_NC_drop-unlisted", "TC-6024", [(
        LENS,
        "    else:\n"
        "        label = getattr(open_board, \"label\", None)\n"
        "        colour = label[1] if isinstance(label, tuple) and len(label) == 2 else \"pink\"\n"
        "        out.append((None, name_for(open_board.path), colour, open_board, \"\"))\n"
        "        rest = [e for e in active if e.id != bid]\n",
        "    else:\n"
        "        label = getattr(open_board, \"label\", None)\n"
        "        colour = label[1] if isinstance(label, tuple) and len(label) == 2 else \"pink\"\n"
        "        pass\n"
        "        rest = [e for e in active if e.id != bid]\n",
    )], "TC_6024", L0),

    # ---- LLR-5623: phases and the lens label --------------------------------
    ("LLR-5623.1_NC_open-phases-only", "TC-5992",
     [(LENS, MERGE_LOOP, OPEN_ONLY)], "TC_5992", L0),
    ("LLR-5623.2_NC_label-not-lens-tuple", "TC-5993", [(
        LENS,
        "    label = lens_label(tag, contributing, len(projects))\n",
        "    label = getattr(open_board, \"label\", None)\n",
    )], "TC_5993", APP),
    ("LLR-5623.3_NC_label-overwritten", "TC-6019", [(
        APP_PY,
        "        if lens_on:\n"
        "            home = self._lens_home_board\n"
        "            if home is not None and home is not self.board:\n"
        "                home.people = self.people.people\n"
        "                home.marks = self.marks.marks\n"
        "            return\n",
        "        if lens_on:\n"
        "            home = self._lens_home_board\n"
        "            if home is not None and home is not self.board:\n"
        "                home.people = self.people.people\n"
        "                home.marks = self.marks.marks\n"
        "            pass\n",
    )], "TC_6019", APP),

    # ---- LLR-5624: editing in a lens ----------------------------------------
    ("LLR-5624.1_NC_foreign-phase-moves", "TC-5994",
     [(APP_PY, *_phase_guard()[0])], "TC_5994", APP),
    ("LLR-5624.2_NC_phase-to-sentinel", "TC-5995", [(
        APP_PY,
        "        board = self._real_board()\n"
        "        lens_on = self._lens_on()\n"
        "        idx = board.phase_index(task) + delta\n",
        "        board = Board([], [], Path(\"sentinel.json\"), phases=list(self._real_board().phases))\n"
        "        lens_on = self._lens_on()\n"
        "        idx = board.phase_index(task) + delta\n",
    )], "TC_5995", APP),
    ("LLR-5624.3_NC_editor-reads-lens", "TC-5996", [
        (MODALS,
         "        self.board = open_board if open_board is not None else board\n",
         "        self.board = board\n"),
        (APP_PY,
         "        self._refresh_directories()\n"
         "        board = self._real_board()\n"
         "        self.push_screen(TaskModal(board, task, people=self.people, marks=self.marks),\n"
         "                        lambda data, t=task: self._on_task_edited(t, data))\n",
         "        self._refresh_directories()\n"
         "        board = self.board\n"
         "        self.push_screen(TaskModal(board, task, people=self.people, marks=self.marks),\n"
         "                        lambda data, t=task: self._on_task_edited(t, data))\n"),
    ], "TC_5996", APP),
    ("LLR-5624.4_NC_link-picker-opens", "TC-5997", [(
        APP_PY,
        "        if self._board_wide_refusal(\"Link\"):\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            return\n"
        "        if self.view_mode == \"gantt\":\n",
        "        if False:\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            return\n"
        "        if self.view_mode == \"gantt\":\n",
    )], "TC_5997", APP),
    ("LLR-5624.5_NC_move-flow-opens", "TC-6020", [(
        APP_PY,
        "        if self._board_wide_refusal(\"Move to board\"):\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None or self.board is None:\n",
        "        if False:\n"
        "            return\n"
        "        task = self.selected_task\n"
        "        if task is None or self.board is None:\n",
    )], "TC_6020", APP),
    ("LLR-5624.6_NC_undo-not-saved", "TC-6021", [(
        APP_PY,
        "            self.notify(f\"Undone — {task.title} is back as it was.\",\n"
        "                        title=\"Undo\", severity=\"information\", markup=False)\n"
        "            board.save()\n"
        "            self.selected_task_id = task.id\n",
        "            self.notify(f\"Undone — {task.title} is back as it was.\",\n"
        "                        title=\"Undo\", severity=\"information\", markup=False)\n"
        "            pass\n"
        "            self.selected_task_id = task.id\n",
    )], "TC_6021", APP),

    # ---- LLR-5625: origin and no foreign writes -----------------------------
    ("LLR-5625.1_NC_prefixed-original-id", "TC-5998", [(
        LENS,
        "            origins[(\"project\", q.id)] = Origin(entry_id, name, colour, own, p.id)\n",
        "            origins[(\"project\", q.id)] = Origin(entry_id, name, colour, own, q.id)\n",
    )], "TC_5998", L0),
    ("LLR-5625.2_NC_save-each-source", "TC-5999", [
        (LENS,
         "    def save(self) -> None:\n"
         "        return self.open_board.save()\n",
         "    def save(self) -> None:\n"
         "        for _b in getattr(self, \"_foreign_boards\", []):\n"
         "            _b.settings[\"lens_mutant\"] = True\n"
         "            _b.save()\n"
         "        return self.open_board.save()\n"),
        (LENS,
         "    label = lens_label(tag, contributing, len(projects))\n"
         "    return LensBoard(projects, tasks, open_board, merged,\n"
         "                     label=label, tag=tag, origins=origins)\n",
         "    label = lens_label(tag, contributing, len(projects))\n"
         "    _lens = LensBoard(projects, tasks, open_board, merged,\n"
         "                      label=label, tag=tag, origins=origins)\n"
         "    _lens._foreign_boards = [\n"
         "        _unpack(src)[3] for _i, src in enumerate(src_list)\n"
         "        if _i != open_index and _unpack(src)[3] is not None\n"
         "        and _unpack(src)[4] not in (\"missing\", \"unreadable\")]\n"
         "    return _lens\n"),
        (APP_PY,
         "            board.save()                   # executed, nothing recorded\n",
         "            self.board.save()              # executed, nothing recorded\n"),
    ], "TC_5999", APP),
    ("LLR-5625.3_NC_serialized-lens", "TC-6017",
     [(LENS, *_serialized_lens()[0])], "TC_6017", L0),

    # ---- LLR-5626: jumping and leaving --------------------------------------
    ("LLR-5626.1_NC_keep-lens-on-jump", "TC-6000",
     [(APP_PY, *_keep_lens_jump()[0])], "TC_6000", APP),
    ("LLR-5626.2_NC_esc-leaves-lens-first", "TC-6001", [(
        APP_PY,
        "        if self.search_query:\n"
        "            self.search_query = None\n"
        "            self.refresh_view()\n"
        "            return\n"
        "        if self.focused_project_id is not None:\n"
        "            self.focused_project_id = None\n"
        "            self.refresh_view()\n"
        "            return\n"
        "        if self._lens_on():\n"
        "            self.leave_lens()\n",
        "        if self._lens_on():\n"
        "            self.leave_lens()\n"
        "            return\n"
        "        if self.search_query:\n"
        "            self.search_query = None\n"
        "            self.refresh_view()\n"
        "            return\n"
        "        if self.focused_project_id is not None:\n"
        "            self.focused_project_id = None\n"
        "            self.refresh_view()\n"
        "            return\n",
    )], "TC_6001", APP),
    ("LLR-5626.3_NC_foreign-selection-kept", "TC-6002", [(
        APP_PY,
        "        self.selected_task_id = prev if (prev is not None\n"
        "                                         and home.task_by_id(prev) is not None) else None\n"
        "        self._select_first()\n"
        "        self.refresh_view()\n",
        "        pass\n",
    )], "TC_6002", APP),
    ("LLR-5626.4_NC_prev-selection-overwritten", "TC-6022", [(
        APP_PY,
        "        was_on = self._lens_on()\n"
        "        if not was_on:\n"
        "            self._lens_home_board = self._real_board()\n"
        "            self._lens_prev_selection = self.selected_task_id\n",
        "        was_on = self._lens_on()\n"
        "        if True:\n"
        "            self._lens_home_board = self._real_board()\n"
        "            self._lens_prev_selection = self.selected_task_id\n",
    )], "TC_6022", APP),
    ("LLR-5626.5_NC_leave-before-check", "TC-6025", [(
        APP_PY,
        "        if self._lens_on():\n"
        "            rec = origin(self.board, task)\n"
        "            if rec is not None and not rec.own:\n"
        "                entry = self.registry.get(rec.board_id) if rec.board_id else None\n",
        "        if self._lens_on():\n"
        "            rec = origin(self.board, task)\n"
        "            if rec is not None and not rec.own:\n"
        "                self.leave_lens()\n"
        "                entry = self.registry.get(rec.board_id) if rec.board_id else None\n",
    )], "TC_6025", APP),

    # ---- LLR-5627: keys # and % ---------------------------------------------
    ("LLR-5627.1_NC_marks-stays-number-sign", "TC-6003",
     [(KEYMAP, *_marks_number_sign()[0])], "TC_6003", L0),
    ("LLR-5627.2_NC_close-on-hash-only", "TC-6004", [(
        APP_PY,
        "    BINDINGS = [Binding(\"escape,percent_sign\", \"back\", \"\", priority=True),\n",
        "    BINDINGS = [Binding(\"escape,number_sign\", \"back\", \"\", priority=True),\n",
    )], "TC_6004", APP),
    ("LLR-5627.3_NC_mount-input", "TC-6005", [(
        MODALS,
        "    def compose(self) -> ComposeResult:\n"
        "        with Vertical(id=\"tag-box\"):\n"
        "            yield Static(Text(self.HEAD, no_wrap=True), id=\"tag-head\")\n",
        "    def compose(self) -> ComposeResult:\n"
        "        with Vertical(id=\"tag-box\"):\n"
        "            yield Input(id=\"tag-filter\")\n"
        "            yield Static(Text(self.HEAD, no_wrap=True), id=\"tag-head\")\n",
    )], "TC_6005", L0),
    ("LLR-5627.4_NC_palette-hides-tag-lens", "TC-6006", [(
        KEYMAP,
        "    return [(k.show, k.label, k.action) for k in _layer_keys(view, \"more\")]\n",
        "    return [(k.show, k.label, k.action) for k in _layer_keys(view, \"more\")\n"
        "            if k.action != \"tag_lens\"]\n",
    )], "TC_6006", L0),

    # ---- LLR-5628: freshness and switching ----------------------------------
    ("LLR-5628.1_NC_cache-picker-rows", "TC-6007",
     [(APP_PY, *_cache_rows()[0])], "TC_6007", APP),
    ("LLR-5628.2_NC_compose-cached-sources", "TC-6008", [
        (APP_PY,
         "        srcs = sources(self)\n"
         "        rows = tag_rows(srcs)\n"
         "        notices = tag_notices(srcs)\n",
         "        srcs = self._mut_srcs = sources(self)\n"
         "        rows = tag_rows(srcs)\n"
         "        notices = tag_notices(srcs)\n"),
        (APP_PY,
         "        compose_tag = None if stored == \"*\" else stored\n"
         "        srcs = sources(self)\n"
         "        self._lens_sources = srcs\n",
         "        compose_tag = None if stored == \"*\" else stored\n"
         "        srcs = getattr(self, \"_mut_srcs\", None) or sources(self)\n"
         "        self._lens_sources = srcs\n"),
    ], "TC_6008", APP),
    ("LLR-5628.3_NC_drop-lens-on-switch", "TC-6009", [(
        APP_PY,
        "        if self._lens_on() and mode not in (\"kanban\", \"gantt\"):\n",
        "        if self._lens_on():\n",
    )], "TC_6009", APP),
    ("LLR-5628.4_NC_home-card-reads-lens", "TC-6010", [(
        APP_PY,
        "        open_board = self.app._real_board() if hasattr(self.app, \"_real_board\") else self.app.board\n",
        "        open_board = self.app.board\n",
    )], "TC_6010", APP),
    ("LLR-5628.5_NC_same-board-keeps-lens", "TC-6011", [(
        APP_PY,
        "        if bid == self.board_id:\n"
        "            if self._lens_on():\n"
        "                self.leave_lens()\n"
        "            # the home's enter lands here; a start the home deferred still owes the\n",
        "        if bid == self.board_id:\n"
        "            pass\n"
        "            # the home's enter lands here; a start the home deferred still owes the\n",
    )], "TC_6011", APP),
    ("LLR-5628.6_NC_sync-reads-lens", "TC-6023", [(
        APP_PY,
        "        if self.team_state is None:\n"
        "            return\n"
        "        board = self._real_board()\n"
        "        self.team_state.sync(board)\n",
        "        if self.team_state is None:\n"
        "            return\n"
        "        board = self.board\n"
        "        self.team_state.sync(board)\n",
    )], "TC_6023", APP),

    # ---- LLR-5629: hostile boards, Windows reads, literal text --------------
    ("LLR-5629.1_NC_no-notice-producer", "TC-6012", [(
        LENS,
        "def tag_notices(srcs) -> list[str]:\n"
        "    \"\"\"The missing/unreadable notice lines, in composition order.\"\"\"\n"
        "    out: list[str] = []\n",
        "def tag_notices(srcs) -> list[str]:\n"
        "    \"\"\"The missing/unreadable notice lines, in composition order.\"\"\"\n"
        "    out: list[str] = []\n"
        "    return out\n",
    )], "TC_6012", L0),
    ("LLR-5629.2_NC_permission-propagates", "TC-6013",
     [(LENS, *_permission_propagates()[0])], "TC_6013", L0),
    ("LLR-5629.3_NC_direct-tags", "TC-6014", [(
        LENS,
        "            tags = project_tags(p)\n",
        "            tags = list(p.tags)\n",
    )], "TC_6014", L0),
    ("LLR-5629.4_NC_resolve-path", "TC-6015", [(
        LENS,
        "            loaded = _read_board_path(e.path)\n",
        "            loaded = _read_board_path(str(Path(e.path).resolve()))\n",
    )], "TC_6015", L0),
    ("LLR-5629.5_NC_markup-notice", "TC-6016", [(
        APP_PY,
        "        msg = f\"{clip(task.title, 40)} lives on {rec.board_name}. ↵ opens it there.\"\n"
        "        self.notify(msg, title=self._lens_title(), severity=\"warning\", markup=False)\n",
        "        msg = f\"{clip(task.title, 40)} lives on {rec.board_name}. ↵ opens it there.\"\n"
        "        self.notify(msg, title=self._lens_title(), severity=\"warning\", markup=True)\n",
    )], "TC_6016", APP),
]


def validate_anchors() -> list[str]:
    missing = []
    for name, _tc, replacements, _k, _tf in MUTANTS:
        for product, old, _new in replacements:
            text = (REPO / product).read_text(encoding="utf-8")
            count = text.count(old)
            if count != 1:
                missing.append(f"{name}: {product} anchor occurs {count}x: {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    for name in ("taskboard", "tests"):
        shutil.copytree(REPO / name, TREE / name, ignore=ignore)
    for name in ("pyproject.toml",):
        shutil.copy2(REPO / name, TREE / name)
    examples = Path(".dev-flow") / "2026-12-17-batch-01" / "incT3" / "examples"
    (TREE / examples).parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(REPO / examples, TREE / examples, ignore=ignore)


def run_pytest(k: str, testfile: str, timeout: int = TIMEOUT) -> tuple[int, str]:
    env = dict(os.environ)
    env["HOME"] = str(HOME)
    env["XDG_CONFIG_HOME"] = str(HOME / ".config")
    env["XDG_CACHE_HOME"] = str(HOME / ".cache")
    env["XDG_DATA_HOME"] = str(HOME / ".local" / "share")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    if HOME.exists():
        shutil.rmtree(HOME)
    HOME.mkdir(parents=True)
    prepare_tree()
    pristine = {p: (REPO / p).read_text(encoding="utf-8") for p in PRODUCT_FILES}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 negative controls",
             f"worktree: {REPO}",
             f"interpreter: {PY}",
             f"scratch HOME: {HOME}",
             f"per-mutant timeout: {TIMEOUT} s",
             ""]
    for name, tc, replacements, k, testfile in MUTANTS:
        for product in PRODUCT_FILES:
            (TREE / product).write_text(pristine[product], encoding="utf-8")
        for product, old, new in replacements:
            source = TREE / product
            text = source.read_text(encoding="utf-8")
            source.write_text(text.replace(old, new, 1), encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name} [{tc}] {testfile}: TIMEOUT (needs ruling)")
            lines.append("")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name} [{tc}]: {verdict} (exit {code}) target -k {k} {testfile}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    for product in PRODUCT_FILES:
        (TREE / product).write_text(pristine[product], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
