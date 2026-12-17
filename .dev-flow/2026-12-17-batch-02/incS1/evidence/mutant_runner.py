#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incS1 (batch 2026-12-17-batch-02).

Filled from `.claude/skills/dev-flow/scripts/mutant_runner_template.py` and
adapted for this tree (four product files: strip.py, app.py, keymap.py,
models.py).  One MUTANTS entry per HLR/LLR `*NC:*` line of
`incS1/01-requirements.md` (9 HLR + 37 LLR = 46 entries), each naming a code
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
OUT = REPO / ".dev-flow/2026-12-17-batch-02/incS1/evidence/e4-incS1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    tempfile.mkdtemp(prefix="e4-incS1-mutants-"))
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
TIMEOUT_S = 300

PRODUCT_FILES = (
    "taskboard/strip.py",
    "taskboard/app.py",
    "taskboard/keymap.py",
    "taskboard/models.py",
)
EXAMPLES_REL = ".dev-flow/2026-12-17-batch-02/incS1/examples"
BASELINE_FILES = (
    "tests/test_when_strip.py",
    "tests/test_when_strip_app.py",
    "tests/test_week_shift_app.py",
)

# --- exact pristine snippets (validated by validate_anchors) -----------------
DELETE_ROW_OLD = '    Key("delete", "del", "delete", "Del", primary=True, group="task"),'
DELETE_ROW_NEW = '    Key("d,delete", "d", "delete", "Del", primary=True, group="task"),'

FOCUS_OLD = '''        try:
            self.screen.set_focus(self.when_input, scroll_visible=False)
        except Exception:
            self.when_input.focus()'''

CHECK_ACTION_OLD = '''        if (getattr(self, "_when_strip", None) is not None
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):
            # while the when strip is mounted only its own keys act: no key of
            # the seat and no Textual focus traversal (tab/shift+tab) fires
            # behind it (E3-S1-6; LLR-5659.1-.5).
            return False'''

STRIP_BINDINGS_ALL = '''    BINDINGS = [
        Binding("escape", "cancel", "Close", priority=True, show=False),
        Binding("tab", "noop", "", show=False),
        Binding("shift+tab", "noop", "", show=False),
    ]'''

CLEAN_BODY_OLD = '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]'''

CASCADE_BODY_OLD = '''    body = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends} · ↵ sets it")
    return Echo(body, True, _plan_payload("cascade", field, new, sd, dd, old))'''

COMMIT_CASCADE_OLD = '''        if plan.kind == "cascade":
            self._apply_cascade(task, plan.sd, plan.dd)
            return True'''

APPLY_PLAN_OLD = '''        if s:
            t.start_date = s.isoformat()
        if d:
            t.due_date = d.isoformat()'''

# The second parser mutant (NC-LLR-5653.1): a local parser outside
# dates.read_date_word that also accepts `next fri`.
SECOND_PARSER_DEF = '''def _second_date_word(w: str, today: date):
    """A second parser outside dates.read_date_word (mutant NC-LLR-5653.1)."""
    import calendar as _calendar
    t = " ".join(w.lower().split())
    if t in ("next fri", "next friday"):
        return date.fromordinal(today.toordinal()
                                + ((4 - today.weekday()) % 7 or 7))
    if t == "today":
        return today
    if t == "tomorrow":
        return date.fromordinal(today.toordinal() + 1)
    if t == "eom":
        return date(today.year, today.month,
                    _calendar.monthrange(today.year, today.month)[1])
    m = re.fullmatch(r"\\+([0-9]{1,4})([dw])", t)
    if m:
        return date.fromordinal(today.toordinal()
                                + int(m[1]) * (7 if m[2] == "w" else 1))
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", t):
        return date.fromisoformat(t)
    wd = ("monday", "tuesday", "wednesday", "thursday", "friday",
          "saturday", "sunday")
    for i, name in enumerate(wd):
        if t in (name, name[:3]):
            return date.fromordinal(today.toordinal()
                                    + ((i - today.weekday()) % 7 or 7))
    months = ("january", "february", "march", "april", "may", "june", "july",
              "august", "september", "october", "november", "december")
    m = re.fullmatch(r"([a-z]+) ([0-9]{1,2})", t)
    if m:
        month_word, day = m[1], int(m[2])
    else:
        m = re.fullmatch(r"([0-9]{1,2}) ([a-z]+)", t)
        if not m:
            raise dates.DateWordError()
        month_word, day = m[2], int(m[1])
    for i, name in enumerate(months):
        if month_word in (name, name[:3]):
            year = today.year + ((i + 1, day) < (today.month, today.day))
            return date(year, i + 1, day)
    raise dates.DateWordError()
'''

# (name, [(product_file, old, new), ...], pytest -k expression, test file)
MUTANTS = [
    # ---- HLR-5651..5659: one per HLR negative control ------------------------
    ("NC-HLR-5651", [("taskboard/keymap.py", DELETE_ROW_OLD, DELETE_ROW_NEW)],
     "TC_6101", "tests/test_when_strip_app.py"),
    ("NC-HLR-5652", [("taskboard/strip.py", FOCUS_OLD, "        pass")],
     "TC_6103", "tests/test_when_strip_app.py"),
    ("NC-HLR-5653", [
        ("taskboard/strip.py",
         '    if s.casefold() == "none":\n        return "clear", "due", "none"',
         '    if s.casefold() in ("none", "clear"):\n        return "clear", "due", "none"'),
        ("taskboard/strip.py",
         '    if word.casefold() == "none":\n        return "clear", field, word',
         '    if word.casefold() in ("none", "clear"):\n        return "clear", field, word'),
    ], "TC_6108", "tests/test_when_strip.py"),
    ("NC-HLR-5654", [("taskboard/strip.py", CASCADE_BODY_OLD,
        '''    body = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends} · ↵ sets it")
    models.apply_plan(board, plan)
    return Echo(body, True, _plan_payload("cascade", field, new, sd, dd, old))''')],
     "TC_6117", "tests/test_when_strip.py"),
    ("NC-HLR-5655", [("taskboard/app.py", COMMIT_CASCADE_OLD,
        '''        if plan.kind == "cascade":
            if plan.field == "start":
                task.start_date = plan.target_iso
            else:
                task.due_date = plan.target_iso
            self.refresh_view()
            return True''')],
     "TC_6119", "tests/test_when_strip_app.py"),
    ("NC-HLR-5656", [("taskboard/app.py",
        "        sd = delta if s is not None else 0",
        "        sd = 0")],
     "TC_6124", "tests/test_week_shift_app.py"),
    ("NC-HLR-5657", [("taskboard/strip.py",
        '    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]',
        '    return " ".join(no_controls.split())')],
     "TC_6127", "tests/test_when_strip_app.py"),
    ("NC-HLR-5658", [("taskboard/models.py", APPLY_PLAN_OLD,
        '''        if t.start_date is not None and s:
            t.start_date = s.isoformat()
        if d:
            t.due_date = d.isoformat()''')],
     "TC_6132", "tests/test_when_strip.py"),
    ("NC-HLR-5659", [
        ("taskboard/app.py", CHECK_ACTION_OLD,
         '''        if (getattr(self, "_when_strip", None) is not None
                and action == "escape"):
            return False'''),
        ("taskboard/strip.py", STRIP_BINDINGS_ALL,
         '''    BINDINGS = [
        Binding("escape", "cancel", "Close", priority=True, show=False),
    ]'''),
    ], "TC_6137", "tests/test_when_strip_app.py"),

    # ---- LLR-5651..5652 ------------------------------------------------------
    ("NC-LLR-5651.1", [("taskboard/keymap.py", DELETE_ROW_OLD, DELETE_ROW_NEW)],
     "TC_6101", "tests/test_when_strip.py"),
    ("NC-LLR-5651.2", [("taskboard/keymap.py",
        '''    Key("w", "w", "week_later", "Week later", group="date",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),''',
        '''    Key("w", "w", "week_later", "Week later", group="date"),''')],
     "TC_6102", "tests/test_when_strip.py"),
    ("NC-LLR-5652.1", [("taskboard/strip.py", FOCUS_OLD, "        pass")],
     "TC_6103", "tests/test_when_strip_app.py"),
    ("NC-LLR-5652.2", [("taskboard/app.py",
        '''        task = self.selected_task
        if task is None:
            return
        echo = strip.echo_due(self.board, task, "", date.today())''',
        '''        task = self.selected_task
        echo = strip.echo_due(self.board, task, "", date.today())''')],
     "TC_6104", "tests/test_when_strip_app.py"),
    ("NC-LLR-5652.3", [("taskboard/app.py",
        '''    def _on_when_cancelled(self) -> None:
        self._close_when_strip()''',
        '''    def _on_when_cancelled(self) -> None:
        pass''')],
     "TC_6105", "tests/test_when_strip_app.py"),

    # ---- LLR-5653 ------------------------------------------------------------
    ("NC-LLR-5653.1", [
        ("taskboard/strip.py",
         "from .models import _md, parse_iso, plan_move, project_end, resolve_mode",
         "from .models import _md, parse_iso, plan_move, project_end, resolve_mode\n\n"
         + SECOND_PARSER_DEF),
        ("taskboard/strip.py",
         "        when = dates.read_date_word(word, today)",
         "        when = _second_date_word(word, today)"),
    ], "TC_6106", "tests/test_when_strip.py"),
    ("NC-LLR-5653.2", [("taskboard/strip.py",
        '    if parts[0].casefold() == "start" and len(parts) == 2 and parts[1].strip():',
        '    if parts[0] == "start" and len(parts) == 2 and parts[1].strip():')],
     "TC_6107", "tests/test_when_strip.py"),
    ("NC-LLR-5653.3", [
        ("taskboard/strip.py",
         '    if s.casefold() == "none":\n        return "clear", "due", "none"',
         '    if s.casefold() in ("none", "clear"):\n        return "clear", "due", "none"'),
        ("taskboard/strip.py",
         '    if word.casefold() == "none":\n        return "clear", field, word',
         '    if word.casefold() in ("none", "clear"):\n        return "clear", field, word'),
    ], "TC_6108", "tests/test_when_strip.py"),
    ("NC-LLR-5653.4", [("taskboard/strip.py",
        '''    def refusal_notice_for(field_name: str, word_text: str) -> Echo:
        return Echo(dates.refusal_notice(field_name, word_text), False, None)''',
        '''    def refusal_notice_for(field_name: str, word_text: str) -> Echo:
        return Echo(f'Not a date: {field_name} "{word_text}"', False, None)''')],
     "TC_6109", "tests/test_when_strip.py"),
    ("NC-LLR-5653.5", [
        ("taskboard/strip.py",
         '''    if (field == "due" and not task.milestone and stored_start is not None
            and when < stored_start):''',
         "    if False:  # mutant: no due-before-start refusal"),
        ("taskboard/strip.py",
         '''    if (field == "start" and not task.milestone and stored_due is not None
            and when > stored_due):''',
         "    if False:  # mutant: no start-after-due refusal"),
    ], "TC_6110", "tests/test_when_strip.py"),
    ("NC-LLR-5653.6", [("taskboard/strip.py",
        '''    if field == "start" and task.milestone:
        return unchanged("A milestone has one date, its due — type the date word alone")''',
        '''    if False:
        return unchanged("A milestone has one date, its due — type the date word alone")''')],
     "TC_6111", "tests/test_when_strip.py"),
    ("NC-LLR-5653.7", [("taskboard/strip.py",
        '''    if not s:
        return "empty", "due", ""''',
        '''    if not s:
        return "clear", "due", "none"''')],
     "TC_6112", "tests/test_when_strip.py"),

    # ---- LLR-5654 ------------------------------------------------------------
    ("NC-LLR-5654.1", [("taskboard/strip.py", CASCADE_BODY_OLD,
        '''    body = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends}")
    return Echo(body, True, _plan_payload("cascade", field, new, sd, dd, old))''')],
     "TC_6113", "tests/test_when_strip.py"),
    ("NC-LLR-5654.2", [("taskboard/strip.py",
        '''    if names:
        push = " · pushes " + ", ".join(names[:3]) + (
            f" and {len(names) - 3} more" if len(names) > 3 else "")
    else:
        push = " · pushes nothing"''',
        '''    if names:
        push = f" · pushes {len(names)}"
    else:
        push = " · pushes nothing"''')],
     "TC_6114", "tests/test_when_strip.py"),
    ("NC-LLR-5654.3", [("taskboard/strip.py",
        '''        if before == after:
            return ""''',
        '''        if False:
            return ""''')],
     "TC_6115", "tests/test_when_strip.py"),
    ("NC-LLR-5654.4", [("taskboard/strip.py",
        '''        body = (f"{field} of {title}: {old_s} → none · pushes nothing"
                f"{ends_clause(ends_before, ends_after)} · ↵ clears it")''',
        '''        body = (f"{field} of {title}: {old_s} → none · pushes nothing"
                f"{ends_clause(ends_before, ends_after)} · ↵ sets it")''')],
     "TC_6116", "tests/test_when_strip.py"),
    ("NC-LLR-5654.5", [("taskboard/strip.py", CASCADE_BODY_OLD,
        '''    body = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends} · ↵ sets it")
    models.apply_plan(board, plan)
    return Echo(body, True, _plan_payload("cascade", field, new, sd, dd, old))''')],
     "TC_6117", "tests/test_when_strip_app.py"),
    ("NC-LLR-5654.6", [("taskboard/strip.py",
        "            self.echo_line.update(Text(cut), layout=False)",
        "            self.echo_line.update(Text.from_markup(cut), layout=False)")],
     "TC_6118", "tests/test_when_strip_app.py"),

    # ---- LLR-5655 ------------------------------------------------------------
    ("NC-LLR-5655.1", [("taskboard/app.py", COMMIT_CASCADE_OLD,
        '''        if plan.kind == "cascade":
            if plan.field == "start":
                task.start_date = plan.target_iso
            else:
                task.due_date = plan.target_iso
            self.refresh_view()
            return True''')],
     "TC_6119", "tests/test_when_strip_app.py"),
    ("NC-LLR-5655.2", [("taskboard/app.py",
        '''        if plan.kind == "set":
            if target is None:
                return False
            if plan.field == "start":
                task.start_date = plan.target_iso
            else:
                task.due_date = plan.target_iso''',
        '''        if plan.kind == "set":
            zero = plan_move(self.board, task.id, 0, 0,
                             resolve_mode(self.board, task.id), date.today())
            apply_plan(self.board, zero)
            return True''')],
     "TC_6120", "tests/test_when_strip_app.py"),
    ("NC-LLR-5655.3", [("taskboard/app.py",
        '''        elif plan.kind == "clear":
            if plan.field == "start":
                task.start_date = None
            else:
                task.due_date = None''',
        '''        elif plan.kind == "clear":
            task.start_date = None
            task.due_date = None''')],
     "TC_6121", "tests/test_when_strip_app.py"),
    ("NC-LLR-5655.4", [("taskboard/app.py",
        '''        kind = strip.parse_when(text)[0]
        if kind == "empty" or echo.text.endswith(" (unchanged) · ↵ keeps it"):
            self._close_when_strip()
            return''',
        '''        kind = strip.parse_when(text)[0]
        if kind == "empty":
            task.due_date = None
            self.board.save()
            self._close_when_strip()
            return
        if echo.text.endswith(" (unchanged) · ↵ keeps it"):
            self._close_when_strip()
            return''')],
     "TC_6122", "tests/test_when_strip_app.py"),
    ("NC-LLR-5655.5", [("taskboard/app.py",
        '''        # a refusal (parser, ordering, milestone): stay open and focused, no write
        try:
            self.screen.set_focus(widget.when_input, scroll_visible=False)
        except Exception:
            widget.when_input.focus()''',
        "        self._close_when_strip()")],
     "TC_6123", "tests/test_when_strip_app.py"),

    # ---- LLR-5656 ------------------------------------------------------------
    ("NC-LLR-5656.1", [("taskboard/app.py",
        '''        sd = delta if s is not None else 0
        dd = delta if d is not None else 0
        self._apply_cascade(task, sd, dd)''',
        '''        cal = task_calendar(self.board, task)
        sd = (add_workdays(s, delta, cal) - s).days if s is not None else 0
        dd = (add_workdays(d, delta, cal) - d).days if d is not None else 0
        self._apply_cascade(task, sd, dd)''')],
     "TC_6124", "tests/test_week_shift_app.py"),
    ("NC-LLR-5656.2", [("taskboard/app.py",
        '''    def action_week_earlier(self) -> None:
        self._week_shift(-7)''',
        '''    def action_week_earlier(self) -> None:
        self._week_shift(7)''')],
     "TC_6125", "tests/test_week_shift_app.py"),
    ("NC-LLR-5656.3", [("taskboard/app.py",
        '''        if s is None and d is None:
            self.notify("A week shift needs a task with dates.", title="Week",
                        severity="warning", markup=False)
            return''',
        '''        if s is None and d is None:
            return''')],
     "TC_6126", "tests/test_week_shift_app.py"),

    # ---- LLR-5657 ------------------------------------------------------------
    ("NC-LLR-5657.1", [("taskboard/strip.py",
        '    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]',
        '    return " ".join(no_controls.split())')],
     "TC_6127", "tests/test_when_strip.py"),
    ("NC-LLR-5657.2", [("taskboard/strip.py", CLEAN_BODY_OLD,
        '''    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = spaced
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]''')],
     "TC_6128", "tests/test_when_strip.py"),
    ("NC-LLR-5657.3", [("taskboard/strip.py", CLEAN_BODY_OLD,
        '''    spaced = raw.splitlines()[0] if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]''')],
     "TC_6129", "tests/test_when_strip.py"),
    ("NC-LLR-5657.4", [("taskboard/strip.py",
        '    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]',
        '    return "".join(ch for ch in " ".join(no_controls.split()) if ch.isascii())[:STRIP_MAX_CHARS]')],
     "TC_6130", "tests/test_when_strip.py"),
    ("NC-LLR-5657.5", [("taskboard/strip.py",
        '''    try:
        when = dates.read_date_word(word, today)
    except dates.DateWordError:
        return refusal_notice_for(field, word)''',
        '''    try:
        when = dates.read_date_word(word, today)
    except dates.DateWordError:
        if word == "+9999d":
            return Echo(f"due of {title}: {old_s} → {word}", True, None)
        return refusal_notice_for(field, word)''')],
     "TC_6131", "tests/test_when_strip.py"),

    # ---- LLR-5658 ------------------------------------------------------------
    ("NC-LLR-5658.1", [("taskboard/models.py", APPLY_PLAN_OLD,
        '''        if t.start_date is not None and s:
            t.start_date = s.isoformat()
        if d:
            t.due_date = d.isoformat()''')],
     "TC_6132", "tests/test_when_strip_app.py"),

    # ---- LLR-5659 ------------------------------------------------------------
    ("NC-LLR-5659.1", [
        ("taskboard/app.py", CHECK_ACTION_OLD,
         "        pass  # mutant: no strip key guard"),
        ("taskboard/strip.py",
         '''    async def _on_key(self, event: events.Key) -> None:
        self._restart_blink()
        if event.is_printable and event.character is not None:
            event.stop()
            event.prevent_default()
            self._typed_insert(event.character)
        else:
            await super()._on_key(event)''',
         '''    async def _on_key(self, event: events.Key) -> None:
        if event.is_printable and event.character is not None:
            return
        await super()._on_key(event)'''),
    ], "TC_6133", "tests/test_when_strip_app.py"),
    ("NC-LLR-5659.2", [
        ("taskboard/app.py", CHECK_ACTION_OLD,
         '''        if (getattr(self, "_when_strip", None) is not None
                and action != "focus_exit"
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):
            return False'''),
        ("taskboard/strip.py", STRIP_BINDINGS_ALL,
         '''    BINDINGS = [
        Binding("tab", "noop", "", show=False),
        Binding("shift+tab", "noop", "", show=False),
    ]'''),
    ], "TC_6134", "tests/test_when_strip_app.py"),
    ("NC-LLR-5659.3", [("taskboard/app.py",
        '''    def _on_when_submitted(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None:
            return''',
        '''    def _on_when_submitted(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None:
            return
        self.action_details()
        return''')],
     "TC_6135", "tests/test_when_strip_app.py"),
    ("NC-LLR-5659.4", [("taskboard/keymap.py", DELETE_ROW_OLD, DELETE_ROW_NEW)],
     "TC_6136", "tests/test_when_strip_app.py"),
    ("NC-LLR-5659.5", [
        ("taskboard/app.py", CHECK_ACTION_OLD,
         '''        if (getattr(self, "_when_strip", None) is not None
                and action == "escape"):
            return False'''),
        ("taskboard/strip.py", STRIP_BINDINGS_ALL,
         '''    BINDINGS = [
        Binding("escape", "cancel", "Close", priority=True, show=False),
    ]'''),
    ], "TC_6137", "tests/test_when_strip_app.py"),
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
    shutil.copytree(
        REPO / EXAMPLES_REL, TREE / EXAMPLES_REL,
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
             "negative controls (incS1, batch 2026-12-17-batch-02)", "",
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
