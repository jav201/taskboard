#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incS3 (batch 2026-12-17-batch-02).

Filled from `/home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py`
and adapted for this tree (two product files: taskboard/ribbon.py, taskboard/app.py).
One MUTANTS entry per HLR/LLR `*NC:*` line of `incS3/01-requirements.md`
(9 HLR + 36 LLR = 45 entries), each naming a code change and the TC id(s) the
NC names.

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
OUT = REPO / ".dev-flow/2026-12-17-batch-02/incS3/evidence/e4-incS3-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    tempfile.mkdtemp(prefix="e4-incS3-mutants-"))
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"
TIMEOUT_S = 300

PRODUCT_FILES = (
    "taskboard/ribbon.py",
    "taskboard/app.py",
)
EXAMPLE_DIRS = (
    ".dev-flow/2026-12-17-batch-02/incS3/examples",
    ".dev-flow/2026-12-17-batch-02/incS1/examples",
)
BASELINE_FILES = (
    "tests/test_status_line.py",
)

# --- exact pristine snippets (validated by validate_anchors) -----------------
# ribbon.py
SL_CSS_HEIGHT_OLD = "        height: 1;\n        width: 1fr;"
SL_CSS_HEIGHT_NEW = "        height: 0;\n        width: 1fr;"
SL_CSS_PAD_OLD = "        padding: 0 1;\n        background: #0b0f17;\n        color: #e6edf3;"
SL_CSS_PAD_NEW = "        padding: 0;\n        background: #0b0f17;\n        color: #e6edf3;"

FO_CLEAN_OLD = r'    clean = strip_controls(text).replace("\t", " ").replace("\n", " ")'
FO_CLEAN_NEW = "    clean = text"
FO_ROOM_OLD = '        outcome = clip(clean, room) if room > 0 else ""'
FO_ROOM_NEW_NOCUT = "        outcome = clean"
FO_ROOM_NEW_TRUNC = '        outcome = clip(clean, 10) if room > 0 else ""'
FO_ROOM_NEW_LEN = (
    '        outcome = (clean if len(clean) <= room else clean[:room - 1] + "…") '
    'if room > 0 else ""')
FO_IF_UNDO_OLD = "    if undo:\n        room = width - vis(SUFFIX)"
FO_IF_UNDO_FALSE = "    if False:\n        room = width - vis(SUFFIX)"
FO_IF_UNDO_TRUE = "    if True:\n        room = width - vis(SUFFIX)"
FO_TEXT_OLD = '        line = Text(outcome, style=HEX["ink"])'
FO_TEXT_MARKUP = '        line = Text.from_markup(outcome, style=HEX["ink"])'
FO_SUFFIX_OLD = '        line.append(SUFFIX, style=HEX["mut"])'
FO_SUFFIX_ACCENT = '        line.append(SUFFIX, style=HEX["accent"])'
FO_LINE_OLD = '''        line = Text(outcome, style=HEX["ink"])
        line.append(SUFFIX, style=HEX["mut"])
        return line'''
FO_LINE_CUT_ALL = '        return Text(clip(clean + SUFFIX, width), style=HEX["ink"])'
FO_RETURN_OLD = '    return Text(clip(clean, width), style=HEX["ink"])'
FO_RETURN_SHORT = '    return Text(clip(clean, max(1, width - 1)), style=HEX["ink"])'

SL_SHOW_OLD = '''    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = undo
        self._paint()'''
SL_SHOW_APPEND = '''    def show(self, text: str, undo: bool = True) -> None:
        self._text = (self._text + text) if self._text else text
        self._undo = undo
        self._paint()'''
SL_SHOW_TIMER = '''    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = undo
        self._paint()
        self.set_timer(10, self.clear)'''
SL_SHOW_NO_UNDO_OLD = '''    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = undo'''
SL_SHOW_NO_UNDO_NEW = '''    def show(self, text: str, undo: bool = True) -> None:
        self._text = text
        self._undo = False'''

SL_PAINT_OLD = '''    def _paint(self) -> None:
        self.update(format_outcome(self._text, self._undo, self._content_width()))'''
SL_PAINT_HIDE_BLANK = '''    def _paint(self) -> None:
        self.display = bool(self._text)
        self.update(format_outcome(self._text, self._undo, self._content_width()))'''
SL_PAINT_STR_SINK = '''    def _paint(self) -> None:
        self.update(format_outcome(self._text, self._undo, self._content_width()).plain)'''

SL_RESIZE_OLD = '''    def on_resize(self, _event) -> None:
        self._paint()'''
SL_RESIZE_NEW = '''    def on_resize(self, _event) -> None:
        pass'''

SL_BIND_OLD = '''    _text: str = ""
    _undo: bool = False'''
SL_BIND_NEW = '''    BINDINGS = [("u", "noop", "Undo")]

    _text: str = ""
    _undo: bool = False'''

RIBBON_CITIES_OLD = "        for city in (self.clock1_key, self.clock2_key):"
RIBBON_CITIES_NEW = "        for city in (self.clock1_key,):"

# app.py
APP_SAY_TOAST_OLD = '''            lines.first(StatusLine).show(text, undo)

    def _clear_outcome(self) -> None:'''
APP_SAY_TOAST_NEW = '''            lines.first(StatusLine).show(text, undo)
        self.notify(text, markup=False)

    def _clear_outcome(self) -> None:'''

APP_OUTCOME_OLD = '''    def _outcome(self, text: str, undo: bool = True, title: str = "Move") -> None:
        """The ONE outcome seat (I-S3-1 / R-E3-3): `text` arrives WITHOUT
        ` · u undo`; `undo` appends it. The status line replaces the toast."""
        self.say_outcome(text, undo)'''
APP_OUTCOME_DOUBLE_SUFFIX = '''    def _outcome(self, text: str, undo: bool = True, title: str = "Move") -> None:
        """The ONE outcome seat (I-S3-1 / R-E3-3): `text` arrives WITHOUT
        ` · u undo`; `undo` appends it. The status line replaces the toast."""
        self.say_outcome(text + " · u undo", undo)'''

APP_SWITCH_CLEAR_OLD = '''        self._refresh_keybar()
        self._clear_outcome()
        if not self._open_board():'''
APP_SWITCH_CLEAR_NEW = '''        self._refresh_keybar()
        if not self._open_board():'''

APP_REFUSE_OLD = '        self.notify(why + extra, title="Links", severity="warning", markup=False)'
APP_REFUSE_NEW = '        self.say_outcome(why + extra, undo=False)'

APP_READY_OLD = '''        for line in ready_messages(self.board, waiting_before, {task.id}):
            self.notify(line, title="Ready", severity="information", markup=False)'''
APP_READY_NEW = '''        for line in ready_messages(self.board, waiting_before, {task.id}):
            self.notify(line, title="Ready", severity="information", markup=False)
            self._clear_outcome()'''

APP_NOTHING_UNDO_OLD = '''        self._clear_outcome()
        self.notify("Nothing to undo.", title="Undo", severity="information", markup=False)'''
APP_NOTHING_UNDO_NEW = '''        self._clear_outcome()
        self.say_outcome("Nothing to undo.", undo=False)'''

APP_CAPTURE_DUMP_OLD = '''            self.notify(f"Dumped → {out.project_name} · {board}   ·   alt+u undo",
                        title="Capture", severity="information", timeout=10, markup=False)'''
APP_CAPTURE_DUMP_NEW = '''            self.app.say_outcome(f"Dumped → {out.project_name} · {board}   ·   alt+u undo",
                                 undo=False)'''

APP_CASCADE_APPLY_OLD = '            self._outcome(self._cascade_toast(task, plan, sd))'
APP_CASCADE_APPLY_NEW = (
    '            self.notify(self._cascade_toast(task, plan, sd) + " · u undo", '
    'title="Move", markup=False)')

APP_COUNTED_OLD = '                self.say_outcome(f"{task.title} done · counted in the ✓ rail", undo=True)'
APP_COUNTED_NEW = (
    '                self.notify(f"{task.title} done · counted in the ✓ rail · u undo", '
    'title="Move", markup=False)')

APP_KEPT_OLD = '        self.say_outcome(f"{task.title} done · kept on the gantt", undo=True)'
APP_KEPT_NEW = (
    '        self.notify(f"{task.title} done · kept on the gantt · u undo", '
    'title="Move", markup=False)')

APP_MILESTONE_SET_OLD = '''        self.say_outcome(f"{name} is a milestone · {glyph} {_md(day)}{moved}{late} · "
                         f"{self._milestone_where(task)}", undo=True)'''
APP_MILESTONE_SET_NEW = '''        self.notify(f"{name} is a milestone · {glyph} {_md(day)}{moved}{late} · "
                    f"{self._milestone_where(task)} · u undo", title="Milestone",
                    markup=False)'''

APP_LINK_ADD_OLD = '''        self.say_outcome(f"{clip(waiter.title, 40)} waits on {clip(pred.title, 40)}",
                         undo=True)
        return True'''
APP_LINK_ADD_NEW = '''        self.notify(f"{clip(waiter.title, 40)} waits on {clip(pred.title, 40)} · u undo",
                    title="Links", markup=False)
        return True'''

APP_MIGRATED_OLD = '''            self.say_outcome(f"Links migrated: {n} task{'s' if n != 1 else ''} · "
                             f"backup {result.backup}", undo=True)'''
APP_MIGRATED_NEW = '''            self.notify(f"Links migrated: {n} task{'s' if n != 1 else ''} · "
                        f"backup {result.backup} · u undo", title="Links", markup=False)'''

APP_UNDO_SINGLE_OLD = '            self.say_outcome(f"Undone — {task.title} is back as it was.", undo=False)'
APP_UNDO_SINGLE_NEW = (
    '            self.notify(f"Undone — {task.title} is back as it was.", '
    'title="Undo", markup=False)')

APP_UNDO_CASCADE_CLEAR_OLD = '''                self.refresh_view()
                self._clear_outcome()
                return
            if "templates" in entry:'''
APP_UNDO_CASCADE_CLEAR_NEW = '''                self.refresh_view()
                return
            if "templates" in entry:'''

# (name, [(product_file, old, new), ...], pytest -k expression, test file)
MUTANTS = [
    # ---- HLR-5671..5679: one per HLR negative control ------------------------
    ("NC-HLR-5671", [("taskboard/ribbon.py", SL_PAINT_OLD, SL_PAINT_HIDE_BLANK)],
     "TC_6181 or TC_6183", "tests/test_status_line.py"),
    ("NC-HLR-5672", [("taskboard/ribbon.py", SL_SHOW_OLD, SL_SHOW_APPEND)],
     "TC_6188", "tests/test_status_line.py"),
    ("NC-HLR-5673", [("taskboard/ribbon.py", SL_SHOW_OLD, SL_SHOW_TIMER)],
     "TC_6190", "tests/test_status_line.py"),
    ("NC-HLR-5674", [("taskboard/app.py", APP_NOTHING_UNDO_OLD, APP_NOTHING_UNDO_NEW)],
     "TC_6194", "tests/test_status_line.py"),
    ("NC-HLR-5675", [("taskboard/ribbon.py", FO_ROOM_OLD, FO_ROOM_NEW_NOCUT)],
     "TC_6198 or TC_6201", "tests/test_status_line.py"),
    ("NC-HLR-5676", [("taskboard/ribbon.py", FO_TEXT_OLD, FO_TEXT_MARKUP)],
     "TC_6202 or TC_6203", "tests/test_status_line.py"),
    ("NC-HLR-5677", [("taskboard/app.py", APP_KEPT_OLD, APP_KEPT_NEW)],
     "TC_6210", "tests/test_status_line.py"),
    ("NC-HLR-5678", [("taskboard/app.py", APP_UNDO_SINGLE_OLD, APP_UNDO_SINGLE_NEW)],
     "TC_6211", "tests/test_status_line.py"),
    ("NC-HLR-5679", [("taskboard/ribbon.py", SL_BIND_OLD, SL_BIND_NEW)],
     "TC_6214 or TC_6215", "tests/test_status_line.py"),

    # ---- LLR-5671 ------------------------------------------------------------
    ("NC-LLR-5671.1", [("taskboard/ribbon.py", SL_CSS_HEIGHT_OLD, SL_CSS_HEIGHT_NEW)],
     "TC_6181", "tests/test_status_line.py"),
    ("NC-LLR-5671.2", [("taskboard/ribbon.py", SL_CSS_PAD_OLD, SL_CSS_PAD_NEW)],
     "TC_6182", "tests/test_status_line.py"),
    ("NC-LLR-5671.3", [("taskboard/ribbon.py", SL_PAINT_OLD, SL_PAINT_HIDE_BLANK)],
     "TC_6183", "tests/test_status_line.py"),
    ("NC-LLR-5671.4", [("taskboard/ribbon.py", FO_SUFFIX_OLD, FO_SUFFIX_ACCENT)],
     "TC_6184", "tests/test_status_line.py"),
    ("NC-LLR-5671.5", [("taskboard/ribbon.py", RIBBON_CITIES_OLD, RIBBON_CITIES_NEW)],
     "TC_6185", "tests/test_status_line.py"),

    # ---- LLR-5672 ------------------------------------------------------------
    ("NC-LLR-5672.1", [("taskboard/ribbon.py", SL_SHOW_NO_UNDO_OLD, SL_SHOW_NO_UNDO_NEW)],
     "TC_6186", "tests/test_status_line.py"),
    ("NC-LLR-5672.2", [("taskboard/ribbon.py", FO_IF_UNDO_OLD, FO_IF_UNDO_TRUE)],
     "TC_6187", "tests/test_status_line.py"),
    ("NC-LLR-5672.3", [("taskboard/ribbon.py", SL_SHOW_OLD, SL_SHOW_APPEND)],
     "TC_6188", "tests/test_status_line.py"),
    ("NC-LLR-5672.4", [("taskboard/app.py", APP_SAY_TOAST_OLD, APP_SAY_TOAST_NEW)],
     "TC_6189", "tests/test_status_line.py"),
    ("NC-LLR-5672.5", [("taskboard/app.py", APP_OUTCOME_OLD, APP_OUTCOME_DOUBLE_SUFFIX)],
     "TC_6216", "tests/test_status_line.py"),

    # ---- LLR-5673 ------------------------------------------------------------
    ("NC-LLR-5673.1", [("taskboard/ribbon.py", SL_SHOW_OLD, SL_SHOW_TIMER)],
     "TC_6190", "tests/test_status_line.py"),
    ("NC-LLR-5673.2", [("taskboard/app.py", APP_SWITCH_CLEAR_OLD, APP_SWITCH_CLEAR_NEW)],
     "TC_6191 or TC_6217", "tests/test_status_line.py"),
    ("NC-LLR-5673.3", [("taskboard/app.py", APP_UNDO_SINGLE_OLD, "            pass")],
     "TC_6192", "tests/test_status_line.py"),

    # ---- LLR-5674 ------------------------------------------------------------
    ("NC-LLR-5674.1", [("taskboard/app.py", APP_REFUSE_OLD, APP_REFUSE_NEW)],
     "TC_6193", "tests/test_status_line.py"),
    ("NC-LLR-5674.2", [("taskboard/app.py", APP_NOTHING_UNDO_OLD, APP_NOTHING_UNDO_NEW)],
     "TC_6194", "tests/test_status_line.py"),
    ("NC-LLR-5674.3", [("taskboard/app.py", APP_CAPTURE_DUMP_OLD, APP_CAPTURE_DUMP_NEW)],
     "TC_6195", "tests/test_status_line.py"),
    ("NC-LLR-5674.4", [("taskboard/app.py", APP_READY_OLD, APP_READY_NEW)],
     "TC_6196", "tests/test_status_line.py"),

    # ---- LLR-5675 ------------------------------------------------------------
    ("NC-LLR-5675.1", [("taskboard/ribbon.py", FO_ROOM_OLD, FO_ROOM_NEW_TRUNC)],
     "TC_6197", "tests/test_status_line.py"),
    ("NC-LLR-5675.2", [("taskboard/ribbon.py", FO_LINE_OLD, FO_LINE_CUT_ALL)],
     "TC_6198", "tests/test_status_line.py"),
    ("NC-LLR-5675.3", [("taskboard/ribbon.py", FO_RETURN_OLD, FO_RETURN_SHORT)],
     "TC_6199", "tests/test_status_line.py"),
    ("NC-LLR-5675.4", [("taskboard/ribbon.py", SL_RESIZE_OLD, SL_RESIZE_NEW)],
     "TC_6200 or TC_6219", "tests/test_status_line.py"),
    ("NC-LLR-5675.5", [("taskboard/ribbon.py", FO_ROOM_OLD, FO_ROOM_NEW_LEN)],
     "TC_6201", "tests/test_status_line.py"),

    # ---- LLR-5676 ------------------------------------------------------------
    ("NC-LLR-5676.1", [("taskboard/ribbon.py", FO_TEXT_OLD, FO_TEXT_MARKUP)],
     "TC_6202", "tests/test_status_line.py"),
    ("NC-LLR-5676.2", [("taskboard/ribbon.py", SL_PAINT_OLD, SL_PAINT_STR_SINK)],
     "TC_6203", "tests/test_status_line.py"),
    ("NC-LLR-5676.3", [("taskboard/ribbon.py", FO_CLEAN_OLD, FO_CLEAN_NEW)],
     "TC_6204", "tests/test_status_line.py"),

    # ---- LLR-5677 ------------------------------------------------------------
    ("NC-LLR-5677.1", [("taskboard/app.py", APP_CASCADE_APPLY_OLD, APP_CASCADE_APPLY_NEW)],
     "TC_6205 or TC_6218", "tests/test_status_line.py"),
    ("NC-LLR-5677.2", [("taskboard/app.py", APP_COUNTED_OLD, APP_COUNTED_NEW)],
     "TC_6206", "tests/test_status_line.py"),
    ("NC-LLR-5677.3", [("taskboard/app.py", APP_MILESTONE_SET_OLD, APP_MILESTONE_SET_NEW)],
     "TC_6207", "tests/test_status_line.py"),
    ("NC-LLR-5677.4", [("taskboard/app.py", APP_LINK_ADD_OLD, APP_LINK_ADD_NEW)],
     "TC_6208", "tests/test_status_line.py"),
    ("NC-LLR-5677.5", [("taskboard/app.py", APP_MIGRATED_OLD, APP_MIGRATED_NEW)],
     "TC_6209", "tests/test_status_line.py"),
    ("NC-LLR-5677.6", [("taskboard/app.py", APP_KEPT_OLD, APP_KEPT_NEW)],
     "TC_6210", "tests/test_status_line.py"),

    # ---- LLR-5678 ------------------------------------------------------------
    ("NC-LLR-5678.1", [("taskboard/app.py", APP_UNDO_SINGLE_OLD, APP_UNDO_SINGLE_NEW)],
     "TC_6211", "tests/test_status_line.py"),
    ("NC-LLR-5678.2", [("taskboard/app.py", APP_UNDO_CASCADE_CLEAR_OLD,
                        APP_UNDO_CASCADE_CLEAR_NEW)],
     "TC_6212", "tests/test_status_line.py"),
    ("NC-LLR-5678.3", [("taskboard/app.py", APP_NOTHING_UNDO_OLD, APP_NOTHING_UNDO_NEW)],
     "TC_6213", "tests/test_status_line.py"),

    # ---- LLR-5679 ------------------------------------------------------------
    ("NC-LLR-5679.1", [("taskboard/ribbon.py", SL_BIND_OLD, SL_BIND_NEW)],
     "TC_6214", "tests/test_status_line.py"),
    ("NC-LLR-5679.2", [("taskboard/ribbon.py", FO_CLEAN_OLD, FO_CLEAN_NEW)],
     "TC_6215", "tests/test_status_line.py"),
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
                missing.append(f"{name}: {filename}: count={count} {old[:70]!r}")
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
    for name in EXAMPLE_DIRS:
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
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
             "negative controls (incS3, batch 2026-12-17-batch-02)", "",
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
    lines.append(f"{'mutant':<18} {'target':<22} {'test file':<30} verdict")
    for name, k, testfile, verdict in table:
        lines.append(f"{name:<18} {k:<22} {testfile:<30} {verdict}")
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
