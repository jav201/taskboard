#!/usr/bin/env python3
"""E4 mutant battery for incT2 (batch 2026-12-17-batch-01) — negative controls.

Copied from the dev-flow mutant runner template and filled for incT2.  One
MUTANTS entry per planned negative control in `incT2/01-requirements.md` that
names a code change: the 9 HLR NCs and the 35 LLR NCs (44 total).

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
OUT = REPO / ".dev-flow/2026-12-17-batch-01/incT2/evidence/e4-incT2-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "/home/javierg/.hermes/cache/scratch/e4-incT2-mut-yw62ax")
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
PRODUCT_FILES = ("taskboard/models.py", "taskboard/app.py", "taskboard/keymap.py",
                 "taskboard/views.py", "README.md")
L0 = "tests/test_project_order.py"
APP = "tests/test_project_order_app.py"
TIMEOUT = 300

# Shared pristine anchors (each must occur exactly once in its product file).
MOVE_BODY = (
    "        j = idx + delta\n"
    "        while 0 <= j < len(self.projects):\n"
    "            if not self.projects[j].archived:\n"
    "                self.projects[idx], self.projects[j] = (\n"
    "                    self.projects[j], self.projects[idx])\n"
    "                return True\n"
    "            j += delta\n"
    "        return False\n"
)
SWAP_BODY = (
    "            if not self.projects[j].archived:\n"
    "                self.projects[idx], self.projects[j] = (\n"
    "                    self.projects[j], self.projects[idx])\n"
    "                return True\n"
)
PROJ_LOOKUP = (
    "        proj = self.board.project_by_id(task.project_id)\n"
    "        if proj is None:\n"
    "            self.notify(\"Inbox tasks have no project to move.\", title=\"Order\",\n"
    "                        severity=\"warning\", markup=False)\n"
    "            return\n"
)
GUARD = (
    "        if self.view_mode != \"kanban\":\n"
    "            return\n"
    "        if (self.kanban_presentation != \"matrix\"\n"
)
GROUP_GUARD = (
    "        if (self.kanban_presentation != \"matrix\"\n"
    "                and self.kanban_group in (\"priority\", \"horizon\")):\n"
    "            self.notify(\"Project order moves in the project grouping — press g.\",\n"
    "                        title=\"Order\", severity=\"warning\", markup=False)\n"
    "            return\n"
)
UP_ROW = ('    Key("K,shift+up", "K", "project_move(-1)", "Proj↑", '
          'views=("kanban",), group="kanban"),')
DOWN_ROW = ('    Key("J,shift+down", "J", "project_move(1)", "Proj↓", '
            'views=("kanban",), group="kanban"),')
UP_ROW_GANTT = ('    Key("K,shift+up", "K", "project_move(-1)", "Proj↑", '
                'views=("kanban", "gantt"), group="kanban"),')
DOWN_ROW_GANTT = ('    Key("J,shift+down", "J", "project_move(1)", "Proj↓", '
                  'views=("kanban", "gantt"), group="kanban"),')

# (name, target TC, [(product file, old, new), ...], pytest -k, test file)
MUTANTS = [
    # ---- HLR-5611 / LLR-5611.1-.3: the swap among non-archived projects ----
    ("HLR-5611", "TC-5941", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        if 0 <= j < len(self.projects):\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5941", L0),
    ("LLR-5611.1", "TC-5941", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        if 0 <= j < len(self.projects):\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5941", L0),
    ("LLR-5611.2", "TC-5942", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        if 0 <= j < len(self.projects):\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5942", L0),
    ("LLR-5611.3", "TC-5943", [("taskboard/models.py", SWAP_BODY,
        "            if not self.projects[j].archived:\n"
        "                self.projects[idx], self.projects[j] = (\n"
        "                    self.projects[j], self.projects[idx])\n"
        "                self.projects[:] = ([_p for _p in self.projects if not _p.archived]\n"
        "                                    + [_p for _p in self.projects if _p.archived])\n"
        "                return True\n")], "TC_5943", L0),

    # ---- HLR-5612 / LLR-5612.1-.4: the selected card's project ------------
    ("HLR-5612", "TC-5944", [("taskboard/app.py", PROJ_LOOKUP,
        "        proj = (self.board.project_by_id(task.project_id)\n"
        "                if not self.board.is_done(task) and task.priority != \"high\" else None)\n"
        "        if proj is None:\n"
        "            self.notify(\"Inbox tasks have no project to move.\", title=\"Order\",\n"
        "                        severity=\"warning\", markup=False)\n"
        "            return\n")], "TC_5944", APP),
    ("LLR-5612.1", "TC-5944", [("taskboard/app.py", PROJ_LOOKUP,
        "        proj = (self.board.project_by_id(task.project_id)\n"
        "                if not self.board.is_done(task) and task.priority != \"high\" else None)\n"
        "        if proj is None:\n"
        "            self.notify(\"Inbox tasks have no project to move.\", title=\"Order\",\n"
        "                        severity=\"warning\", markup=False)\n"
        "            return\n")], "TC_5944", APP),
    ("LLR-5612.2", "TC-5945", [("taskboard/app.py", PROJ_LOOKUP,
        "        proj = self.board.project_by_id(task.project_id)\n"
        "        if proj is None:\n"
        "            return\n")], "TC_5945", APP),
    ("LLR-5612.3", "TC-5946", [("taskboard/app.py",
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            self.notify(\"No card selected.\", title=\"Order\",\n"
        "                        severity=\"warning\", markup=False)\n"
        "            return\n",
        "        task = self.selected_task\n"
        "        if task is None:\n"
        "            visible = self.board.visible_tasks(self.show_archived)\n"
        "            if visible:\n"
        "                self.selected_task_id = visible[0].id\n"
        "                task = visible[0]\n"
        "            else:\n"
        "                self.notify(\"No card selected.\", title=\"Order\",\n"
        "                            severity=\"warning\", markup=False)\n"
        "                return\n")], "TC_5946", APP),
    ("LLR-5612.4", "TC-5947", [("taskboard/app.py",
        "        before = list(self.board.projects)\n"
        "        if not self.board.move_project(proj.id, delta):\n",
        "        before = list(self.board.projects)\n"
        "        target = self._view_board() if self.search_query else self.board\n"
        "        if not target.move_project(proj.id, delta):\n")], "TC_5947", APP),

    # ---- HLR-5613 / LLR-5613.1-.3: refusals at the two ends ----------------
    ("HLR-5613", "TC-5948", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        while 0 <= j < len(self.projects):\n"
        "            if not self.projects[j].archived:\n"
        "                self.projects[idx], self.projects[j] = (\n"
        "                    self.projects[j], self.projects[idx])\n"
        "                return True\n"
        "            j += delta\n"
        "        ends = [i for i, p in enumerate(self.projects)\n"
        "                if not p.archived and i != idx]\n"
        "        if ends:\n"
        "            j = ends[-1] if delta == -1 else ends[0]\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5948", APP),
    ("LLR-5613.1", "TC-5948", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        while 0 <= j < len(self.projects):\n"
        "            if not self.projects[j].archived:\n"
        "                self.projects[idx], self.projects[j] = (\n"
        "                    self.projects[j], self.projects[idx])\n"
        "                return True\n"
        "            j += delta\n"
        "        ends = [i for i, p in enumerate(self.projects)\n"
        "                if not p.archived and i != idx]\n"
        "        if ends:\n"
        "            j = ends[-1] if delta == -1 else ends[0]\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5948", APP),
    ("LLR-5613.2", "TC-5949", [("taskboard/models.py", MOVE_BODY,
        "        j = idx + delta\n"
        "        while 0 <= j < len(self.projects):\n"
        "            if not self.projects[j].archived:\n"
        "                self.projects[idx], self.projects[j] = (\n"
        "                    self.projects[j], self.projects[idx])\n"
        "                return True\n"
        "            j += delta\n"
        "        ends = [i for i, p in enumerate(self.projects)\n"
        "                if not p.archived and i != idx]\n"
        "        if ends:\n"
        "            j = ends[-1] if delta == -1 else ends[0]\n"
        "            self.projects[idx], self.projects[j] = (\n"
        "                self.projects[j], self.projects[idx])\n"
        "            return True\n"
        "        return False\n")], "TC_5949", APP),
    ("LLR-5613.3", "TC-5950", [("taskboard/app.py",
        "        before = list(self.board.projects)\n"
        "        if not self.board.move_project(proj.id, delta):\n"
        "            text = (f\"{shown} is already first.\" if delta == -1\n"
        "                    else f\"{shown} is already last.\")\n"
        "            self.notify(text, title=\"Order\", severity=\"warning\", markup=False)\n"
        "            return\n",
        "        before = list(self.board.projects)\n"
        "        if not self.board.move_project(proj.id, delta):\n"
        "            self._undo_stack.append({\"project_order\": [p.id for p in before]})\n"
        "            self.board.save_atomic()\n"
        "            text = (f\"{shown} is already first.\" if delta == -1\n"
        "                    else f\"{shown} is already last.\")\n"
        "            self.notify(text, title=\"Order\", severity=\"warning\", markup=False)\n"
        "            return\n")], "TC_5950", APP),

    # ---- HLR-5614 / LLR-5614.1-.4: the new order in the views --------------
    ("LLR-5614.1", "TC-5951", [("taskboard/views.py",
        "    for p in board.visible_projects(show_archived):\n"
        "        items = [t for t in tasks if t.project_id == p.id]\n",
        "    cached = getattr(_kanban_groups, \"_order\", None)\n"
        "    plist = board.visible_projects(show_archived)\n"
        "    if cached is not None:\n"
        "        plist = sorted(plist, key=lambda p: cached.index(p.id)\n"
        "                       if p.id in cached else len(cached))\n"
        "    else:\n"
        "        _kanban_groups._order = [p.id for p in plist]\n"
        "    for p in plist:\n"
        "        items = [t for t in tasks if t.project_id == p.id]\n")], "TC_5951", L0),
    ("LLR-5614.2", "TC-5952", [("taskboard/views.py",
        "    for p in board.visible_projects(show_archived):\n"
        "        if focus and p.id != focus:\n",
        "    for p in sorted(board.visible_projects(show_archived), key=lambda p: p.name):\n"
        "        if focus and p.id != focus:\n")], "TC_5952", L0),
    ("LLR-5614.3", "TC-5953", [("taskboard/views.py",
        "    rows: list[tuple[str, str, str | None, list[Task]]] = [\n"
        "        (p.name, p.color, p.id, [t for t in tasks if t.project_id == p.id])\n"
        "        for p in board.visible_projects(show_archived)]\n",
        "    _pl = board.visible_projects(show_archived)\n"
        "    _cached = getattr(_kanban_matrix, \"_proj_order\", None)\n"
        "    if _cached is not None:\n"
        "        _pl = sorted(_pl, key=lambda p: _cached.index(p.id)\n"
        "                     if p.id in _cached else len(_cached))\n"
        "    else:\n"
        "        _kanban_matrix._proj_order = [p.id for p in _pl]\n"
        "    rows: list[tuple[str, str, str | None, list[Task]]] = [\n"
        "        (p.name, p.color, p.id, [t for t in tasks if t.project_id == p.id])\n"
        "        for p in _pl]\n")], "TC_5953", L0),
    ("HLR-5614", "TC-5954", [("taskboard/models.py",
        "    return sorted(projects, key=lambda p: (p.present_rank is None,\n"
        "                                           p.present_rank if p.present_rank is not None else 0,\n"
        "                                           index[id(p)]))\n",
        "    return projects\n")], "TC_5954", L0),
    ("LLR-5614.4", "TC-5954", [("taskboard/models.py", SWAP_BODY,
        "            if not self.projects[j].archived:\n"
        "                self.projects[idx], self.projects[j] = (\n"
        "                    self.projects[j], self.projects[idx])\n"
        "                for _i, _p in enumerate(self.projects):\n"
        "                    if _p.present_rank is not None:\n"
        "                        _p.present_rank = _i\n"
        "                return True\n")], "TC_5954", L0),

    # ---- HLR-5615 / LLR-5615.1-.4: undo ------------------------------------
    ("HLR-5615", "TC-5955", [("taskboard/app.py",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        self._undo_stack.append(dict(entry))\n")], "TC_5955", APP),
    ("LLR-5615.1", "TC-5955", [("taskboard/app.py",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        self._undo_stack.append(dict(entry))\n")], "TC_5955", APP),
    ("LLR-5615.2", "TC-5956", [("taskboard/app.py",
        "                placed = {id(p) for p in restored}\n"
        "                restored.extend(p for p in self.board.projects\n"
        "                                if id(p) not in placed)\n"
        "                self.board.projects[:] = restored\n",
        "                placed = {id(p) for p in restored}\n"
        "                restored.extend(p for p in self.board.projects\n"
        "                                if id(p) not in placed)\n"
        "                restored[:] = ([p for p in restored if not p.archived]\n"
        "                               + [p for p in restored if p.archived])\n"
        "                self.board.projects[:] = restored\n")], "TC_5956", APP),
    ("LLR-5615.3", "TC-5957", [("taskboard/app.py",
        "                placed = {id(p) for p in restored}\n"
        "                restored.extend(p for p in self.board.projects\n"
        "                                if id(p) not in placed)\n"
        "                self.board.projects[:] = restored\n",
        "                placed = {id(p) for p in restored}\n"
        "                self.board.projects[:] = restored\n")], "TC_5957", APP),
    ("LLR-5615.4", "TC-5958", [("taskboard/app.py",
        "                self.notify(\"Project order undone — the projects are back as they were.\",\n"
        "                            title=\"Undo\", severity=\"information\", markup=False)\n",
        "                self.notify(\"Undone — the project is back as it was.\",\n"
        "                            title=\"Undo\", severity=\"information\", markup=False)\n")],
     "TC_5958", APP),

    # ---- HLR-5616 / LLR-5616.1-.2: selection and visibility ----------------
    ("HLR-5616", "TC-5959", [("taskboard/app.py",
        "        self.refresh_view()\n"
        "        direction = \"up\" if delta == -1 else \"down\"\n",
        "        visible = self.board.visible_tasks(self.show_archived)\n"
        "        self.selected_task_id = visible[0].id if visible else None\n"
        "        self.refresh_view()\n"
        "        direction = \"up\" if delta == -1 else \"down\"\n")], "TC_5959", APP),
    ("LLR-5616.1", "TC-5959", [("taskboard/app.py",
        "        self.refresh_view()\n"
        "        direction = \"up\" if delta == -1 else \"down\"\n",
        "        visible = self.board.visible_tasks(self.show_archived)\n"
        "        self.selected_task_id = visible[0].id if visible else None\n"
        "        self.refresh_view()\n"
        "        direction = \"up\" if delta == -1 else \"down\"\n")], "TC_5959", APP),
    ("LLR-5616.2", "TC-5960", [("taskboard/app.py",
        "        top = vp.scroll_offset.y\n"
        "        if idx < top:\n"
        "            vp.scroll_to(y=idx, animate=False)\n"
        "        elif idx >= top + h:\n"
        "            vp.scroll_to(y=idx - h + 1, animate=False)\n",
        "        top = vp.scroll_offset.y\n"
        "        vp.scroll_to(y=0, animate=False)\n")], "TC_5960", APP),

    # ---- HLR-5617 / LLR-5617.1-.6: the key seat and discovery --------------
    ("LLR-5617.1", "TC-5961", [("taskboard/keymap.py", UP_ROW,
        "    Key(\"shift+up\", \"K\", \"project_move(-1)\", \"Proj↑\", "
        "views=(\"kanban\",), group=\"kanban\"),")], "TC_5961", L0),
    ("LLR-5617.2", "TC-5962", [("taskboard/keymap.py", DOWN_ROW,
        "    Key(\"shift+down\", \"J\", \"project_move(1)\", \"Proj↓\", "
        "views=(\"kanban\",), group=\"kanban\"),")], "TC_5962", L0),
    ("LLR-5617.3", "TC-5963", [
        ("taskboard/keymap.py", UP_ROW, UP_ROW_GANTT),
        ("taskboard/keymap.py", DOWN_ROW, DOWN_ROW_GANTT),
    ], "TC_5963", L0),
    ("LLR-5617.4", "TC-5964", [("README.md",
        "| `K,shift+up` / `J,shift+down` | Kanban | Move the selected card's project one place up or down in the board's project order (project grouping, or matrix in any grouping); the kanban and gantt keep this order, the presentation's ranked projects keep their rank and unranked projects follow the board order (`K`/`J` in the presentation) |",
        "| `K` / `J` | Kanban | Move the selected card's project one place up or down in the board's project order (project grouping, or matrix in any grouping); the kanban and gantt keep this order, the presentation's ranked projects keep their rank and unranked projects follow the board order (`K`/`J` in the presentation) |")],
     "TC_5964", L0),
    ("HLR-5617", "TC-5965", [
        ("taskboard/keymap.py", UP_ROW,
         "    Key(\"shift+up\", \"K\", \"project_move(-1)\", \"Proj↑\", "
         "views=(\"kanban\",), group=\"kanban\"),"),
        ("taskboard/keymap.py", DOWN_ROW,
         "    Key(\"shift+down\", \"J\", \"project_move(1)\", \"Proj↓\", "
         "views=(\"kanban\",), group=\"kanban\"),"),
    ], "TC_5965", APP),
    ("LLR-5617.5", "TC-5965", [
        ("taskboard/keymap.py", UP_ROW,
         "    Key(\"shift+up\", \"K\", \"project_move(-1)\", \"Proj↑\", "
         "views=(\"kanban\",), group=\"kanban\"),"),
        ("taskboard/keymap.py", DOWN_ROW,
         "    Key(\"shift+down\", \"J\", \"project_move(1)\", \"Proj↓\", "
         "views=(\"kanban\",), group=\"kanban\"),"),
    ], "TC_5965", APP),
    ("LLR-5617.6", "TC-5966", [("taskboard/app.py",
        "        ids.insert(j, ids.pop(i))\n"
        "        set_present_order(self._board, ids)\n"
        "        self._board.save()\n",
        "        ids.insert(j, ids.pop(i))\n"
        "        self._board.move_project(proj.id, delta)\n"
        "        self._board.save()\n")], "TC_5966", APP),

    # ---- HLR-5618 / LLR-5618.1-.4: durability, failure, hostile input ------
    ("HLR-5618", "TC-5967", [("taskboard/app.py",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        try:\n"
        "            self.board.save_atomic()\n",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        try:\n"
        "            self.board.save()\n")], "TC_5967", APP),
    ("LLR-5618.1", "TC-5967", [("taskboard/app.py",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        try:\n"
        "            self.board.save_atomic()\n",
        "        entry = {\"project_order\": [p.id for p in before]}\n"
        "        self._undo_stack.append(entry)\n"
        "        try:\n"
        "            self.board.save()\n")], "TC_5967", APP),
    ("LLR-5618.2", "TC-5968", [("taskboard/app.py",
        "        try:\n"
        "            self.board.save_atomic()\n"
        "        except OSError as exc:\n"
        "            self.board.projects[:] = before\n"
        "            self._undo_stack.pop()\n"
        "            self.notify(f\"The project order could not be saved: {exc}.\",\n"
        "                        title=\"Order\", severity=\"warning\", markup=False)\n"
        "            return\n",
        "        try:\n"
        "            self.board.save_atomic()\n"
        "        except OSError as exc:\n"
        "            self._undo_stack.pop()\n"
        "            self.notify(f\"The project order could not be saved: {exc}.\",\n"
        "                        title=\"Order\", severity=\"warning\", markup=False)\n"
        "            return\n")], "TC_5968", APP),
    ("LLR-5618.3", "TC-5969", [("taskboard/models.py",
        "        if not isinstance(project_id, str) or delta not in (-1, 1):\n"
        "            return False\n"
        "        idx = next((i for i, p in enumerate(self.projects)\n"
        "                    if p.id == project_id), None)\n",
        "        idx = next((i for i, p in enumerate(self.projects)\n"
        "                    if p.id == project_id), None)\n")], "TC_5969", L0),
    ("LLR-5618.4", "TC-5970", [("taskboard/app.py",
        "        self.notify(f\"{shown} moved {direction} — the kanban and the gantt keep \"\n"
        "                    \"this order; the presentation's ranked projects keep their \"\n"
        "                    \"rank (K J there) · u undo\",\n"
        "                    title=\"Order\", severity=\"information\", markup=False)\n",
        "        self.notify(f\"{shown} moved {direction} — the kanban and the gantt keep \"\n"
        "                    \"this order; the presentation's ranked projects keep their \"\n"
        "                    \"rank (K J there) · u undo\",\n"
        "                    title=\"Order\", severity=\"information\", markup=True)\n")],
     "TC_5970", APP),

    # ---- HLR-5619 / LLR-5619.1-.5: grouping, focus and archived shown -------
    ("LLR-5619.1", "TC-5971", [("taskboard/app.py", GROUP_GUARD,
        "        pass\n")], "TC_5971", APP),
    ("HLR-5619", "TC-5972", [("taskboard/app.py",
        "        if (self.kanban_presentation != \"matrix\"\n"
        "                and self.kanban_group in (\"priority\", \"horizon\")):\n",
        "        if self.kanban_group in (\"priority\", \"horizon\"):\n")], "TC_5972", APP),
    ("LLR-5619.2", "TC-5972", [("taskboard/app.py",
        "        if (self.kanban_presentation != \"matrix\"\n"
        "                and self.kanban_group in (\"priority\", \"horizon\")):\n",
        "        if self.kanban_group in (\"priority\", \"horizon\"):\n")], "TC_5972", APP),
    ("LLR-5619.3", "TC-5973", [("taskboard/app.py", GUARD,
        "        if self.view_mode != \"kanban\" or self.focused_project_id is not None:\n"
        "            return\n"
        "        if (self.kanban_presentation != \"matrix\"\n")], "TC_5973", APP),
    ("LLR-5619.4", "TC-5974", [
        ("taskboard/app.py",
         "        shown = clip(proj.name, 40)\n"
         "        if proj.archived:\n"
         "            self.notify(f\"{shown} is archived — an archived project keeps its place.\",\n"
         "                        title=\"Order\", severity=\"warning\", markup=False)\n"
         "            return\n",
         "        shown = clip(proj.name, 40)\n"),
        ("taskboard/models.py",
         "        if idx is None or self.projects[idx].archived:\n"
         "            return False\n",
         "        if idx is None:\n"
         "            return False\n"),
    ], "TC_5974", APP),
    ("LLR-5619.5", "TC-5975", [("taskboard/app.py", GUARD,
        "        if self.view_mode != \"kanban\" or self.show_archived:\n"
        "            return\n"
        "        if (self.kanban_presentation != \"matrix\"\n")], "TC_5975", APP),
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
    for name in ("pyproject.toml", "README.md"):
        shutil.copy2(REPO / name, TREE / name)
    examples = Path(".dev-flow") / "2026-12-17-batch-01" / "incT2" / "examples"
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
    for testfile in (L0, APP):
        code, tail = run_pytest("", testfile)
        lines.append(f"baseline {testfile}: {'GREEN' if code == 0 else f'RED (exit {code})'}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
    lines.append("")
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
