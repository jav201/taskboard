#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incS2 (batch 2026-12-17-batch-02).

Filled from `.claude/skills/dev-flow/scripts/mutant_runner_template.py` and
adapted for this tree (product files: strip.py, app.py, modals.py, keymap.py).
One MUTANTS entry per HLR/LLR `*NC:*` line of
`incS2/01-requirements.md` (9 HLR + 36 LLR = 45 entries), each naming a code
change and the target TC.

Contract:
- Each mutant is applied to the PRISTINE copy of its product file, one mutant
  at a time, in a scratch copy of the tree (never this worktree).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs; it must occur exactly once (ANCHOR-MISSING otherwise).
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
  green — a finding) / ANCHOR-MISSING (edit did not apply — fix the anchor) /
  TIMEOUT (the run outlived the per-mutant budget — a finding, never a kill).
- pytest runs with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`; target ONE node family per mutant with `-k`; HOME and
  the XDG dirs point at the scratch folder so no real home/clipboard is read.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]       # repo root: evidence/inc/batch/.dev-flow/repo
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-02/incS2/evidence/e4-incS2-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    tempfile.mkdtemp(prefix="e4-incS2-mutants-"))
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
TIMEOUT_S = 300

PRODUCT_FILES = (
    "taskboard/strip.py",
    "taskboard/app.py",
    "taskboard/modals.py",
    "taskboard/keymap.py",
)
EXAMPLES_REL = ".dev-flow/2026-12-17-batch-02/incS2/examples"
BASELINE_FILES = (
    "tests/test_quick_add.py",
)

# --- exact pristine snippets (validated by validate_anchors) -----------------
ADD_STRIP_OPEN_OLD = '''        echo = strip.echo_add(self.board, self.selected_task, "",
                              date.today(),
                              focused_project_id=self.focused_project_id)
        widget = strip.WhenStrip(self, None, echo=echo, kind="add")
        self._when_strip = widget
        self._when_task_id = None
        self.mount(widget, after="#viewport")'''
ADD_STRIP_OPEN_NEW = '''        self.push_screen(
            TaskModal(self.board, None, people=self.people, marks=self.marks),
            self._on_task_added)'''

SETUP_BRANCH_OLD = '''        if self.view_mode == "setup":
            self.action_setup_add()
            return'''
SETUP_BRANCH_NEW = '''        if self.view_mode == "setup":
            pass'''

SEAT_GATE_OLD = '''            return action == "quit"'''
SEAT_GATE_NEW = '''            return action == "quit" or action == "add_task"'''

CHECK_ACTION_OLD = '''        if (getattr(self, "_when_strip", None) is not None
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):'''
CHECK_ACTION_NO_ADD = '''        if (getattr(self, "_when_strip", None) is not None
                and action != "add_task"
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):'''
CHECK_ACTION_TAB_ON = '''        if (getattr(self, "_when_strip", None) is not None
                and action != "toggle_presentation"
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):'''
CHECK_ACTION_ESC_ON = '''        if (getattr(self, "_when_strip", None) is not None
                and action not in ("escape", "focus_exit")
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):'''

HINT_OLD = '''        return key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")],
                        content_width).plain'''
HINT_NEW = '''        return key_line([("↵", "add"), ("esc", "close")],
                        content_width).plain'''

READ_ADD_LOOP_OLD = '''    for tail_len in (2, 1):
        if len(words) <= tail_len:
            continue
        candidate = " ".join(words[-tail_len:])
        try:
            due = dates.read_date_word(candidate, today)
        except dates.DateWordError:
            continue
        if due is not None:
            return cleaned, " ".join(words[:-tail_len]), due
    return cleaned, cleaned, None'''

READ_ADD_ANY_WORD = '''    for i, word in enumerate(words):
        try:
            due = dates.read_date_word(word, today)
        except dates.DateWordError:
            continue
        if due is not None and len(words) > 1:
            return cleaned, " ".join(words[:i] + words[i + 1:]), due
    return cleaned, cleaned, None'''

READ_ADD_LAST_WORD = '''    for tail_len in (1,):
        if len(words) <= tail_len:
            continue
        candidate = " ".join(words[-tail_len:])
        try:
            due = dates.read_date_word(candidate, today)
        except dates.DateWordError:
            continue
        if due is not None:
            return cleaned, " ".join(words[:-tail_len]), due
    return cleaned, cleaned, None'''

READ_ADD_TRAILING_NUMBER = '''    if words[-1].isdigit():
        return cleaned, " ".join(words[:-1]), None
    return cleaned, cleaned, None'''

READ_ADD_DATE_ONLY = '''    for tail_len in (2, 1):
        if len(words) < tail_len:
            continue
        candidate = " ".join(words[-tail_len:])
        try:
            due = dates.read_date_word(candidate, today)
        except dates.DateWordError:
            continue
        if due is not None:
            return cleaned, " ".join(words[:-tail_len]), due
    return cleaned, cleaned, None'''

READ_ADD_RAISE_OOR = '''        try:
            due = dates.read_date_word(candidate, today)
        except dates.DateWordError:
            raise'''

READ_ADD_NO_CLEAN_OLD = '''    cleaned = clean_line(text)
    words = cleaned.split()'''
READ_ADD_NO_CLEAN_NEW = '''    cleaned = text
    words = cleaned.split()'''

EMPTY_ECHO_OLD = '''    if not title:
        return Echo(ADD_EMPTY_ECHO, False, plan)'''
EMPTY_ECHO_AS_TASK = '''    if not title:
        return Echo("new task ", True, plan)'''
EMPTY_ECHO_OK_TRUE = '''    if not title:
        return Echo(ADD_EMPTY_ECHO, True, plan)'''

ECHO_BODY_OLD = '''    body = f"new task {title} · in {project_name} · {phase}"'''
ECHO_BODY_NO_PROJECT = '''    body = f"new task {title} · {phase}"'''

DUE_SEGMENT_OLD = '''    if due is not None:
        body += f" · due {_date_label(due)}"'''
DUE_SEGMENT_RAW = '''    if due is not None:
        body += f" · due {clean_line(text).split()[-1]}"'''

LIVE_ECHO_OLD = '''        echo = strip.echo_add(self.board, self.selected_task, text,
                              date.today(),
                              focused_project_id=self.focused_project_id)
        widget.paint_echo(echo)

    def _on_add_cancelled(self) -> None:'''
LIVE_ECHO_WRITES = '''        echo = strip.echo_add(self.board, self.selected_task, text,
                              date.today(),
                              focused_project_id=self.focused_project_id)
        widget.paint_echo(echo)
        if echo.ok and isinstance(echo.plan, strip.AddPlan):
            self.board.add_task(Task(title=echo.plan.title,
                                     project_id=echo.plan.project_id,
                                     phase=echo.plan.phase,
                                     due_date=echo.plan.due_date))

    def _on_add_cancelled(self) -> None:'''

CUT_OLD = '''    if width <= 0:
        return ""
    if cell_len(text) <= width:
        return text
    return set_cell_size(text, width - 1) + "…"'''
CUT_UNCUT = '''    if width <= 0:
        return ""
    return text'''

TASK_CREATE_OLD = '''        task = Task(title=plan.title, project_id=plan.project_id,
                    phase=plan.phase, due_date=plan.due_date)'''
TASK_CREATE_INBOX = '''        task = Task(title=plan.title, project_id=None,
                    phase=plan.phase, due_date=plan.due_date)'''
TASK_CREATE_RAW_DUE = '''        raw_words = strip.clean_line(text).split()
        task = Task(title=plan.title, project_id=plan.project_id,
                    phase=plan.phase,
                    due_date=raw_words[-1] if raw_words else None)'''
TASK_CREATE_COLUMN_PHASE = '''        chosen_phase = (self.selected_task.phase
                        if self.selected_task is not None else plan.phase)
        task = Task(title=plan.title, project_id=plan.project_id,
                    phase=chosen_phase, due_date=plan.due_date)'''

EMPTY_GUARD_OLD = '''        if not echo.ok or not isinstance(echo.plan, strip.AddPlan):
            widget.show_refusal(strip.ADD_EMPTY_REFUSAL)
            try:
                self.screen.set_focus(widget.when_input, scroll_visible=False)
            except Exception:
                widget.when_input.focus()
            return'''
EMPTY_GUARD_UNTITLED = '''        if not echo.ok or not isinstance(echo.plan, strip.AddPlan):
            task = Task(title="Untitled", project_id=None,
                        phase=self.board.phases[0])
            self.board.add_task(task)
            self._close_add_strip()
            self.refresh_view()
            return'''
EMPTY_GUARD_CLOSE = '''        if not echo.ok or not isinstance(echo.plan, strip.AddPlan):
            self._close_add_strip()
            return'''

UNDO_PUSH_OLD = '''        self._undo_stack.append(
            {"created": {"task_id": task.id, "title": task.title}})'''
UNDO_PUSH_TWICE = '''        self._undo_stack.append(
            {"created": {"task_id": task.id, "title": task.title}})
        self._undo_stack.append(
            {"created": {"task_id": task.id, "title": task.title}})'''

SELECT_AFTER_OLD = '''        self.board.add_task(task)
        self.selected_task_id = task.id
        self._close_add_strip()
        self.refresh_view()'''
SELECT_AFTER_NONE = '''        self.board.add_task(task)
        self._close_add_strip()
        self.refresh_view()'''

OUTCOME_TEXT_OLD = '''    text = f"Added {plan.title} · in {project_name}"'''
OUTCOME_TEXT_WRONG = '''    text = "Added 1 task"'''

ESC_COMMIT_OLD = '''    def action_close(self) -> None:
        if self.kind == "add":
            self.app._on_add_cancelled()
        else:
            self.app._on_when_cancelled()'''
ESC_COMMIT_NEW = '''    def action_close(self) -> None:
        if self.kind == "add":
            self.app._commit_add_strip(self.when_input.value)
        else:
            self.app._on_when_cancelled()'''

MODAL_OPEN_OLD = '''        self.push_screen(
            TaskModal(self.board, None, people=self.people, marks=self.marks,
                      initial_title=title, initial_due=due,
                      initial_project=project_id),
            self._on_task_added)'''
MODAL_OPEN_NO_PREFILL = '''        self.push_screen(
            TaskModal(self.board, None, people=self.people, marks=self.marks),
            self._on_task_added)'''
MODAL_OPEN_NO_PROJECT = '''        self.push_screen(
            TaskModal(self.board, None, people=self.people, marks=self.marks,
                      initial_title=title, initial_due=due,
                      initial_project=None),
            self._on_task_added)'''

MODAL_TITLE_RAW_OLD = '''        title = plan.title if plan is not None else ""'''
MODAL_TITLE_RAW_NEW = '''        title = text'''

MODAL_CANCEL_OLD = '''    def action_cancel(self) -> None:
        """`esc`: the picker's step back first — from the new person to the list,
        from the list to plain text — then the editor's cancel."""
        if self._mention == "add":
            self._mention = "list"
            self._draw_drop()
            self.query_one("#f-notes", TextArea).focus()
        elif self._mention == "list":
            self._close_drop()
        else:
            self.dismiss(None)'''
MODAL_CANCEL_SAVES = '''    def action_cancel(self) -> None:
        """`esc`: the picker's step back first — from the new person to the list,
        from the list to plain text — then the editor's cancel."""
        if self._mention == "add":
            self._mention = "list"
            self._draw_drop()
            self.query_one("#f-notes", TextArea).focus()
        elif self._mention == "list":
            self._close_drop()
        else:
            self._save()'''

MODAL_PROJECT_OLD = '''        if t:
            proj_value = t.project_id if t.project_id else NONE_VALUE
        else:
            proj_value = self.initial_project or NONE_VALUE'''
MODAL_PROJECT_INBOX = '''        if t:
            proj_value = t.project_id if t.project_id else NONE_VALUE
        else:
            proj_value = NONE_VALUE'''

MODAL_ADD_UNDO_OLD = '''        self._apply_editor_milestone(task, want)
        self.board.add_task(task)'''
MODAL_ADD_UNDO_NEW = '''        self._apply_editor_milestone(task, want)
        self._undo_stack.append(
            {"created": {"task_id": task.id, "title": task.title}})
        self.board.add_task(task)'''

UNDO_DELETE_OLD = '''                task = self.board.task_by_id(tid)
                if task is None:
                    continue
                self.board.delete_task(tid)
                if self.selected_task_id == tid:
                    self.selected_task_id = None
                self.refresh_view()'''
UNDO_DELETE_LEFT = '''                task = self.board.task_by_id(tid)
                if task is None:
                    continue
                if self.selected_task_id == tid:
                    self.selected_task_id = None
                self.refresh_view()'''

CLEAN_CONTROLS_OLD = '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]'''
CLEAN_CONTROLS_KEEP = '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = spaced
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]'''
CLEAN_LINEBREAK_DROP = '''    spaced = _LINEBREAKS.split(raw)[0] if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]'''
CLEAN_UNCAPPED = '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())'''
CLEAN_ASCII = '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split()).encode("ascii", "ignore").decode("ascii")[:STRIP_MAX_CHARS]'''

ESC_BINDING_OLD = '''        Binding("escape,ctrl+left_square_brace", "close", "Close",
                priority=True, show=False),
        Binding("tab,ctrl+i", "form", "", show=False),'''
ESC_BINDING_NEW = '''        Binding("tab,ctrl+i", "form", "", show=False),'''

KEYMAP_A_OLD = '''    Key("a", "a", "add_task", "Add", primary=True, group="task"),'''
KEYMAP_A_NEW = '''    Key("a", "a", "quick_add", "Add", primary=True, group="task"),'''


# (name, [(product_file, old, new), ...], pytest -k expression, test file)
MUTANTS = [
    # ---- HLR-5661..5669: one per HLR negative control ------------------------
    ("NC-HLR-5661", [("taskboard/app.py", ADD_STRIP_OPEN_OLD, ADD_STRIP_OPEN_NEW)],
     "TC_6141", "tests/test_quick_add.py"),
    ("NC-HLR-5662", [("taskboard/strip.py", READ_ADD_LOOP_OLD, READ_ADD_ANY_WORD)],
     "TC_6148", "tests/test_quick_add.py"),
    ("NC-HLR-5663", [("taskboard/strip.py", EMPTY_ECHO_OLD, EMPTY_ECHO_AS_TASK)],
     "TC_6151", "tests/test_quick_add.py"),
    ("NC-HLR-5664", [("taskboard/app.py", TASK_CREATE_OLD, TASK_CREATE_INBOX)],
     "TC_6154", "tests/test_quick_add.py"),
    ("NC-HLR-5665", [("taskboard/app.py", EMPTY_GUARD_OLD, EMPTY_GUARD_UNTITLED)],
     "TC_6157", "tests/test_quick_add.py"),
    ("NC-HLR-5666", [("taskboard/app.py", MODAL_OPEN_OLD, MODAL_OPEN_NO_PREFILL)],
     "TC_6159", "tests/test_quick_add.py"),
    ("NC-HLR-5667", [("taskboard/app.py", UNDO_PUSH_OLD, "        pass")],
     "TC_6164", "tests/test_quick_add.py"),
    ("NC-HLR-5668", [("taskboard/strip.py", CLEAN_CONTROLS_OLD, CLEAN_CONTROLS_KEEP)],
     "TC_6167", "tests/test_quick_add.py"),
    ("NC-HLR-5669", [("taskboard/app.py", CHECK_ACTION_OLD, CHECK_ACTION_TAB_ON)],
     "TC_6173", "tests/test_quick_add.py"),

    # ---- LLR-5661.1..5661.4 --------------------------------------------------
    ("NC-LLR-5661.1", [("taskboard/app.py", ADD_STRIP_OPEN_OLD, ADD_STRIP_OPEN_NEW)],
     "TC_6141", "tests/test_quick_add.py"),
    ("NC-LLR-5661.2", [("taskboard/app.py", SETUP_BRANCH_OLD, SETUP_BRANCH_NEW)],
     "TC_6142", "tests/test_quick_add.py"),
    ("NC-LLR-5661.3", [("taskboard/app.py", SEAT_GATE_OLD, SEAT_GATE_NEW)],
     "TC_6143", "tests/test_quick_add.py"),
    ("NC-LLR-5661.4", [("taskboard/strip.py", HINT_OLD, HINT_NEW)],
     "TC_6144", "tests/test_quick_add.py"),

    # ---- LLR-5662.1..5662.4 --------------------------------------------------
    ("NC-LLR-5662.1", [("taskboard/strip.py", READ_ADD_LOOP_OLD, READ_ADD_LAST_WORD)],
     "TC_6145", "tests/test_quick_add.py"),
    ("NC-LLR-5662.2", [("taskboard/strip.py",
                        "    return cleaned, cleaned, None",
                        READ_ADD_TRAILING_NUMBER)],
     "TC_6146", "tests/test_quick_add.py"),
    ("NC-LLR-5662.3", [("taskboard/strip.py", READ_ADD_LOOP_OLD, READ_ADD_DATE_ONLY)],
     "TC_6147", "tests/test_quick_add.py"),
    ("NC-LLR-5662.4", [("taskboard/strip.py", READ_ADD_LOOP_OLD, READ_ADD_ANY_WORD)],
     "TC_6148", "tests/test_quick_add.py"),

    # ---- LLR-5663.1..5663.5 --------------------------------------------------
    ("NC-LLR-5663.1", [("taskboard/strip.py", ECHO_BODY_OLD, ECHO_BODY_NO_PROJECT)],
     "TC_6149", "tests/test_quick_add.py"),
    ("NC-LLR-5663.2", [("taskboard/strip.py", DUE_SEGMENT_OLD, DUE_SEGMENT_RAW)],
     "TC_6150", "tests/test_quick_add.py"),
    ("NC-LLR-5663.3", [("taskboard/strip.py", EMPTY_ECHO_OLD, EMPTY_ECHO_OK_TRUE)],
     "TC_6151", "tests/test_quick_add.py"),
    ("NC-LLR-5663.4", [("taskboard/app.py", LIVE_ECHO_OLD, LIVE_ECHO_WRITES)],
     "TC_6152", "tests/test_quick_add.py"),
    ("NC-LLR-5663.5", [("taskboard/strip.py", CUT_OLD, CUT_UNCUT)],
     "TC_6176", "tests/test_quick_add.py"),

    # ---- LLR-5664.1..5664.4 --------------------------------------------------
    ("NC-LLR-5664.1", [("taskboard/app.py", TASK_CREATE_OLD, TASK_CREATE_RAW_DUE)],
     "TC_6153", "tests/test_quick_add.py"),
    ("NC-LLR-5664.2", [("taskboard/app.py", TASK_CREATE_OLD, TASK_CREATE_COLUMN_PHASE)],
     "TC_6154", "tests/test_quick_add.py"),
    ("NC-LLR-5664.3", [("taskboard/app.py", SELECT_AFTER_OLD, SELECT_AFTER_NONE)],
     "TC_6155", "tests/test_quick_add.py"),
    ("NC-LLR-5664.4", [("taskboard/strip.py", OUTCOME_TEXT_OLD, OUTCOME_TEXT_WRONG)],
     "TC_6156", "tests/test_quick_add.py"),

    # ---- LLR-5665.1..5665.2 --------------------------------------------------
    ("NC-LLR-5665.1", [("taskboard/app.py", EMPTY_GUARD_OLD, EMPTY_GUARD_CLOSE)],
     "TC_6157", "tests/test_quick_add.py"),
    ("NC-LLR-5665.2", [("taskboard/strip.py", ESC_COMMIT_OLD, ESC_COMMIT_NEW)],
     "TC_6158", "tests/test_quick_add.py"),

    # ---- LLR-5666.1..5666.5 --------------------------------------------------
    ("NC-LLR-5666.1", [("taskboard/app.py", MODAL_OPEN_OLD, MODAL_OPEN_NO_PROJECT)],
     "TC_6159", "tests/test_quick_add.py"),
    ("NC-LLR-5666.2", [("taskboard/modals.py", MODAL_PROJECT_OLD, MODAL_PROJECT_INBOX)],
     "TC_6160", "tests/test_quick_add.py"),
    ("NC-LLR-5666.3", [("taskboard/app.py", MODAL_ADD_UNDO_OLD, MODAL_ADD_UNDO_NEW)],
     "TC_6161", "tests/test_quick_add.py"),
    ("NC-LLR-5666.4", [("taskboard/modals.py", MODAL_CANCEL_OLD, MODAL_CANCEL_SAVES)],
     "TC_6162", "tests/test_quick_add.py"),
    ("NC-LLR-5666.5", [("taskboard/app.py", MODAL_TITLE_RAW_OLD, MODAL_TITLE_RAW_NEW)],
     "TC_6163", "tests/test_quick_add.py"),

    # ---- LLR-5667.1..5667.3 --------------------------------------------------
    ("NC-LLR-5667.1", [("taskboard/app.py", UNDO_PUSH_OLD, UNDO_PUSH_TWICE)],
     "TC_6164", "tests/test_quick_add.py"),
    ("NC-LLR-5667.2", [("taskboard/app.py", UNDO_DELETE_OLD, UNDO_DELETE_LEFT)],
     "TC_6165", "tests/test_quick_add.py"),
    ("NC-LLR-5667.3", [("taskboard/app.py", MODAL_ADD_UNDO_OLD, MODAL_ADD_UNDO_NEW)],
     "TC_6166", "tests/test_quick_add.py"),

    # ---- LLR-5668.1..5668.5 --------------------------------------------------
    ("NC-LLR-5668.1", [("taskboard/strip.py", READ_ADD_NO_CLEAN_OLD, READ_ADD_NO_CLEAN_NEW)],
     "TC_6167", "tests/test_quick_add.py"),
    ("NC-LLR-5668.2", [("taskboard/strip.py", CLEAN_CONTROLS_OLD, CLEAN_LINEBREAK_DROP)],
     "TC_6168", "tests/test_quick_add.py"),
    ("NC-LLR-5668.3", [("taskboard/strip.py", CLEAN_CONTROLS_OLD, CLEAN_UNCAPPED)],
     "TC_6169", "tests/test_quick_add.py"),
    ("NC-LLR-5668.4", [("taskboard/strip.py", READ_ADD_LOOP_OLD, READ_ADD_RAISE_OOR)],
     "TC_6170", "tests/test_quick_add.py"),
    ("NC-LLR-5668.5", [("taskboard/strip.py", CLEAN_CONTROLS_OLD, CLEAN_ASCII)],
     "TC_6171", "tests/test_quick_add.py"),

    # ---- LLR-5669.1..5669.4 --------------------------------------------------
    ("NC-LLR-5669.1", [("taskboard/app.py", CHECK_ACTION_OLD, CHECK_ACTION_NO_ADD)],
     "TC_6172", "tests/test_quick_add.py"),
    ("NC-LLR-5669.2", [("taskboard/app.py", CHECK_ACTION_OLD, CHECK_ACTION_TAB_ON)],
     "TC_6173", "tests/test_quick_add.py"),
    ("NC-LLR-5669.3", [
        ("taskboard/strip.py", ESC_BINDING_OLD, ESC_BINDING_NEW),
        ("taskboard/app.py", CHECK_ACTION_OLD, CHECK_ACTION_ESC_ON),
    ], "TC_6174", "tests/test_quick_add.py"),
    ("NC-LLR-5669.4", [("taskboard/keymap.py", KEYMAP_A_OLD, KEYMAP_A_NEW)],
     "TC_6175", "tests/test_quick_add.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    texts = {f: (REPO / f).read_text(encoding="utf-8") for f in PRODUCT_FILES}
    missing = []
    for name, replacements, _k, _tf in MUTANTS:
        for filename, old, _new in replacements:
            count = texts[filename].count(old)
            if count != 1:
                missing.append(f"{name}: {filename}: count={count} {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    dst = TREE / EXAMPLES_REL
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        REPO / EXAMPLES_REL, dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    HOME.mkdir(parents=True, exist_ok=True)


def _env() -> dict[str, str]:
    env = dict(os.environ)
    env["HOME"] = str(HOME)
    env["XDG_CONFIG_HOME"] = str(HOME / ".config")
    env["XDG_DATA_HOME"] = str(HOME / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(HOME / ".cache")
    env["XDG_STATE_HOME"] = str(HOME / ".local" / "state")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_pytest(k: str, testfile: str, timeout: int = TIMEOUT_S) -> tuple[int, str]:
    cmd = [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile]
    if k:
        cmd += ["-k", k]
    proc = subprocess.run(
        cmd, cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_env(),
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
    prepare_tree()
    pristine = {f: (REPO / f).read_text(encoding="utf-8") for f in PRODUCT_FILES}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned HLR/LLR "
             "negative controls (incS2, batch 2026-12-17-batch-02)", "",
             f"interpreter: {PY}", f"scratch: {SCRATCH}",
             f"per-mutant timeout: {TIMEOUT_S} s", ""]
    lines.append("baseline (pristine scratch tree)")
    for tf in BASELINE_FILES:
        code, tail = run_pytest("", tf)
        lines.append(f"  {tf}: {'GREEN' if code == 0 else 'RED'} (exit {code})")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
    lines.append("")

    counts = {"KILLED": 0, "SURVIVED": 0, "TIMEOUT": 0, "NO-TESTS": 0}
    table = []
    for name, replacements, k, testfile in MUTANTS:
        texts = dict(pristine)
        for filename, old, new in replacements:
            texts[filename] = texts[filename].replace(old, new, 1)
        for filename, text in texts.items():
            target = TREE / filename
            target.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            counts["TIMEOUT"] += 1
            table.append((name, k, testfile, "TIMEOUT"))
            lines.append(f"{name}: TIMEOUT (needs ruling, not a kill; {TIMEOUT_S} s) "
                         f"target -k {k} {testfile}")
            lines.append("")
            continue
        if code == 0:
            verdict = "SURVIVED"
        elif code == 5:
            verdict = "NO-TESTS"
        else:
            verdict = "KILLED"
        counts[verdict] += 1
        table.append((name, k, testfile, verdict))
        note = "" if verdict == "KILLED" else "  <-- finding"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k} {testfile}{note}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")

    for filename, text in pristine.items():
        (TREE / filename).write_text(text, encoding="utf-8")

    lines.append("TABLE")
    lines.append(f"{'mutant':<18} {'target':<10} {'test file':<34} verdict")
    for name, k, testfile, verdict in table:
        lines.append(f"{name:<18} {k:<10} {testfile:<34} {verdict}")
    lines.append("")
    lines.append("TOTALS  " + "  ".join(f"{k}={v}" for k, v in counts.items())
                 + f"  mutants={len(MUTANTS)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
