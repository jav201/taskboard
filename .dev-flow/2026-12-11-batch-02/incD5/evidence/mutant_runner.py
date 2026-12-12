#!/usr/bin/env python3
"""E4 mutant battery for incD5 (batch 2026-12-11-batch-02) — the typed-date echo.

One mutant per E1 negative control (`*NC:*` in incD5/01-requirements.md), each a
single observable fault in `taskboard/modals.py`, run against the one TC the NC
names. Each mutant is applied to a PRISTINE copy of the tree in SCRATCH, never to
the worktree.

Generated evidence, never typed by hand: the anchors below are exact snippets of
the current product file and are validated (present exactly once) before the
battery runs.

Verdicts: KILLED (target test RED) / SURVIVED (target test green — a finding) /
TIMEOUT (outlived the per-mutant budget — a finding, never a kill) /
ANCHOR-MISSING (the edit did not apply).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
PRODUCT = Path("taskboard/modals.py")
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-11-batch-02/incD5/evidence/e4-incD5-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(__import__("tempfile").gettempdir()) / "incD5-mutants"
)
TREE = SCRATCH / "tree"
HOME = SCRATCH / "home"

SHOW_ECHO_TAIL = (
    '        width = self.app.size.width - 2 if keys.id == "task-keys" else MODAL_KEYS_W\n'
    '        keys.update(self.echo_line(field_id, width))'
)
ECHO_CALL = '        echo = date_echo(value, date.today(), self.echo_calendar())'
OFF_LINE = '    if not cal.is_workday(day):\n        echo.append(" · off", style=HEX["soon"])'
ECHO_TAIL = ('            line = Text(f"{name} → ", style=HEX["mut"])\n'
             '            line.append_text(echo)')
TEAM_TASK = ('        code = country_code(str(self.query_one("#f-team", Select).value))\n'
             '        if code is not None:\n'
             '            return _country_calendar(code, date.today().year)\n'
             '        proj = str(self.query_one("#f-project", Select).value)')
TEAM_PROJECT = ('        code = country_code(str(self.query_one("#f-team", Select).value))\n'
                '        if code is not None:\n'
                '            return _country_calendar(code, date.today().year)\n'
                '        return board_calendar(self.app.board)')

MUTANTS = [
    # LLR-5541.1 — keep the key line's own text while the date field has focus
    ("NC-5541.1-TC5861", [(
        '        field_id = self.date_field()\n'
        '        if field_id is None:\n'
        '            return\n'
        '        keys = self.query_one(".date-keys")',
        '        return  # NC: the keys never leave the line',
    )], "TC_5861", "tests/test_date_echo.py"),

    # LLR-5541.2 — echo computed once (never on a change)
    ("NC-5541.2-TC5862", [(
        '        if event.input.id in ("f-start", "f-due"):\n'
        '            self.show_echo()',
        '        return  # NC: never rewrite the echo on a change',
    )], "TC_5862", "tests/test_date_echo.py"),

    # LLR-5541.3 — echo the text as typed
    ("NC-5541.3-TC5863", [(
        ECHO_CALL,
        '        echo = Text(value, style=HEX["mut"]) if value else None',
    )], "TC_5863", "tests/test_date_echo.py"),

    # LLR-5541.4 — write both date fields' echoes on the one line
    ("NC-5541.4-TC5864", [(
        SHOW_ECHO_TAIL,
        '        width = self.app.size.width - 2 if keys.id == "task-keys" else MODAL_KEYS_W\n'
        '        line = self.echo_line("f-start", width)\n'
        '        line.append("   ")\n'
        '        line.append_text(self.echo_line("f-due", width))\n'
        '        keys.update(line)',
    )], "TC_5864", "tests/test_date_echo.py"),

    # LLR-5541.5 — paint the echo in the key line's own tones
    ("NC-5541.5-TC5879", [(
        ECHO_TAIL,
        '            line = Text(f"{name} → ", style=KEY_STYLE)\n'
        '            line.append(echo.plain, style=KEY_STYLE)',
    )], "TC_5879", "tests/test_date_echo.py"),

    # LLR-5541.6 — leave the echo in place on blur
    ("NC-5541.6-TC5880", [(
        '    def hide_echo(self) -> None:\n'
        '        """Put the remembered key line back and forget it (LLR-5541.6); the\n'
        '        task dialog re-fits its keys for the width they return to."""\n'
        '        if self._keys_under_echo is None:\n'
        '            return',
        '    def hide_echo(self) -> None:\n'
        '        """Put the remembered key line back and forget it (LLR-5541.6); the\n'
        '        task dialog re-fits its keys for the width they return to."""\n'
        '        return  # NC: the echo stays after the blur',
    )], "TC_5880", "tests/test_date_echo.py"),

    # LLR-5542.1 — never append the ` · off` suffix
    ("NC-5542.1-TC5865", [(
        OFF_LINE,
        '    if False:\n        echo.append(" · off", style=HEX["soon"])',
    )], "TC_5865", "tests/test_date_echo.py"),

    # LLR-5542.2 — always append the suffix
    ("NC-5542.2-TC5866", [(
        OFF_LINE,
        '    if True:\n        echo.append(" · off", style=HEX["soon"])',
    )], "TC_5866", "tests/test_date_echo.py"),

    # LLR-5542.3 — hard-code the MX + US holiday set
    ("NC-5542.3-TC5867", [(
        '        return board_calendar(self.app.board)',
        '        year = date.today().year\n'
        '        return Calendar(holidays=(_country_calendar("MX", year).holidays\n'
        '                                  | _country_calendar("US", year).holidays))',
    )], "TC_5867", "tests/test_date_echo.py"),

    # LLR-5542.4 — read the board's calendar for every project
    ("NC-5542.4-TC5868", [(
        '        proj = str(self.query_one("#f-project", Select).value)\n'
        '        return project_calendar(self.board, None if proj == NONE_VALUE else proj)',
        '        return board_calendar(self.board)',
    )], "TC_5868", "tests/test_date_echo.py"),

    # LLR-5542.5 — ignore the `#f-team` select, keep the board's calendar
    ("NC-5542.5-TC5881", [
        (TEAM_TASK,
         '        proj = str(self.query_one("#f-project", Select).value)'),
        (TEAM_PROJECT,
         '        return board_calendar(self.app.board)'),
    ], "TC_5881", "tests/test_date_echo.py"),

    # LLR-5542.6 — fix the calendar when the echo is first written
    ("NC-5542.6-TC5882", [(
        ECHO_CALL,
        '        if getattr(self, "_echo_cal", None) is None:\n'
        '            self._echo_cal = self.echo_calendar()\n'
        '        echo = date_echo(value, date.today(), self._echo_cal)',
    )], "TC_5882", "tests/test_date_echo.py"),

    # LLR-5542.7 — paint the suffix in the echo's `mut`
    ("NC-5542.7-TC5883", [(
        '        echo.append(" · off", style=HEX["soon"])',
        '        echo.append(" · off", style=HEX["mut"])',
    )], "TC_5883", "tests/test_date_echo.py"),

    # LLR-5543.1 — leave the last echo on an unreadable text
    ("NC-5543.1-TC5869", [(
        SHOW_ECHO_TAIL,
        '        width = self.app.size.width - 2 if keys.id == "task-keys" else MODAL_KEYS_W\n'
        '        line = self.echo_line(field_id, width)\n'
        '        last = getattr(self, "_last_echo", None)\n'
        '        if line.plain.endswith("not a date") and last is not None:\n'
        '            line = last\n'
        '        self._last_echo = line\n'
        '        keys.update(line)',
    )], "TC_5869", "tests/test_date_echo.py"),

    # LLR-5543.2 — paint the whole line in the key line's own tones
    ("NC-5543.2-TC5870", [(
        '        line.truncate(width)\n'
        '        return line',
        '        line.truncate(width)\n'
        '        line.stylize(KEY_STYLE)\n'
        '        return line',
    )], "TC_5870", "tests/test_date_echo.py"),

    # LLR-5543.3 — fall through to the field's own reading and echo the text
    ("NC-5543.3-TC5871", [(
        '    except DateWordError:\n'
        '        return Text("not a date", style=HEX["over"])',
        '    except DateWordError:\n'
        '        return Text(text, style=HEX["over"])',
    )], "TC_5871", "tests/test_date_echo.py"),

    # LLR-5543.4 — hand the typed text to the key line as a markup string
    ("NC-5543.4-TC5872", [(
        ECHO_TAIL,
        '            line = Text.from_markup(f"{name} → {value}")',
    )], "TC_5872", "tests/test_date_echo.py"),

    # LLR-5544.1 — keep the last echo when the field empties
    ("NC-5544.1-TC5873", [(
        '        name = field_id.removeprefix("f-")\n'
        '        value = self.query_one(f"#{field_id}", Input).value\n'
        '        echo = date_echo(value, date.today(), self.echo_calendar())\n'
        '        if echo is None:\n'
        '            line = Text(f"{name}: {DATE_EXAMPLES}", style=HEX["mut"])\n'
        '        else:\n'
        '            line = Text(f"{name} → ", style=HEX["mut"])\n'
        '            line.append_text(echo)\n'
        '        line.truncate(width)\n'
        '        return line',
        '        name = field_id.removeprefix("f-")\n'
        '        value = self.query_one(f"#{field_id}", Input).value\n'
        '        echo = date_echo(value, date.today(), self.echo_calendar())\n'
        '        if echo is None:\n'
        '            last = getattr(self, "_last_echo", None)\n'
        '            if last is not None:\n'
        '                return last\n'
        '            line = Text(f"{name}: {DATE_EXAMPLES}", style=HEX["mut"])\n'
        '        else:\n'
        '            line = Text(f"{name} → ", style=HEX["mut"])\n'
        '            line.append_text(echo)\n'
        '        line.truncate(width)\n'
        '        self._last_echo = line\n'
        '        return line',
    )], "TC_5873", "tests/test_date_echo.py"),

    # LLR-5545.1 — write `not a date` for an empty field
    ("NC-5545.1-TC5874", [(
        ECHO_CALL + '\n'
        '        if echo is None:\n'
        '            line = Text(f"{name}: {DATE_EXAMPLES}", style=HEX["mut"])',
        ECHO_CALL + '\n'
        '        if echo is None:\n'
        '            line = Text(f"{name} → not a date", style=HEX["over"])',
    )], "TC_5874", "tests/test_date_echo.py"),

    # LLR-5545.2 — keep the examples beside the echo
    ("NC-5545.2-TC5875", [(
        ECHO_TAIL + '\n        line.truncate(width)',
        ECHO_TAIL + '\n'
        '            line.append(f"  {name}: {DATE_EXAMPLES}", style=HEX["mut"])\n'
        '        line.truncate(width)',
    )], "TC_5875", "tests/test_date_echo.py"),

    # LLR-5545.3 — keep the project dialog's shipped `optional` placeholder
    ("NC-5545.3-TC5884", [(
        '                    yield Input(value=(p.start_date or "" if p else ""), placeholder="start",\n'
        '                                id="f-start", classes="date-input")',
        '                    yield Input(value=(p.start_date or "" if p else ""), placeholder="optional",\n'
        '                                id="f-start", classes="date-input")',
    )], "TC_5884", "tests/test_date_echo.py"),

    # LLR-5546.1 — write the board on each echo
    ("NC-5546.1-TC5876", [(
        SHOW_ECHO_TAIL,
        SHOW_ECHO_TAIL + '\n        (getattr(self, "board", None) or self.app.board).save()',
    )], "TC_5876", "tests/test_date_echo.py"),

    # LLR-5546.2 — take the echo as the save's reading
    ("NC-5546.2-TC5877", [(
        '            except DateWordError:\n'
        '                self.notify(refusal_notice(name, value),\n'
        '                            severity="warning", markup=False)\n'
        '                self.query_one(f"#{field_id}", Input).focus()\n'
        '                return None',
        '            except DateWordError:\n'
        '                read.append(value)\n'
        '                continue',
    )], "TC_5877", "tests/test_date_echo.py"),

    # LLR-5546.3 — store the echo's `<Day Mon D>` text as the date
    ("NC-5546.3-TC5878", [(
        '            read.append(day.isoformat() if day else None)',
        '            read.append(f"{DAY3[day.weekday()]} {MON3[day.month - 1]} {day.day}"\n'
        '                        if day else None)',
    )], "TC_5878", "tests/test_date_echo.py"),
]

BASELINE_FILES = ("tests/test_date_echo.py", "tests/test_date_echo_app.py")


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    text = (REPO / PRODUCT).read_text(encoding="utf-8")
    problems = []
    for name, replacements, _k, _tf in MUTANTS:
        for old, _new in replacements:
            count = text.count(old)
            if count == 0:
                problems.append(f"ANCHOR-MISSING {name}: {old[:70]!r}")
            elif count > 1:
                problems.append(f"ANCHOR-AMBIGUOUS {name}: {count}x {old[:70]!r}")
    return problems


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    if HOME.exists():
        shutil.rmtree(HOME)
    TREE.mkdir(parents=True)
    HOME.mkdir(parents=True)
    for name in ("taskboard", "tests"):            # the product and the tests
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):               # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)
    # the tests read their oracle from .dev-flow/<batch>/<inc>/examples/examples.json
    inc = Path(".dev-flow/2026-12-11-batch-02/incD5")
    shutil.copytree(REPO / inc / "examples", TREE / inc / "examples",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def run_pytest(testfiles: tuple[str, ...], k: str, timeout: int = 300) -> tuple[int, str]:
    env = dict(os.environ)
    env["HOME"] = str(HOME)                        # never the operator's home
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", *testfiles, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-4:])
    return proc.returncode, tail


def main() -> int:
    problems = validate_anchors()
    if problems:
        print("anchors before the battery (fix and rerun):")
        for line in problems:
            print("  ", line)
        return 2
    prepare_tree()
    source = TREE / PRODUCT
    pristine = source.read_text(encoding="utf-8")
    lines = [f"mutant-run: {len(MUTANTS)} mutants, one per E1 negative control (incD5)", ""]
    code, tail = run_pytest(BASELINE_FILES, "TC_")
    lines.append(f"BASELINE (no mutant) on the pristine copy: exit {code}")
    for tail_line in tail.splitlines():
        lines.append(f"    {tail_line}")
    lines.append("")
    for name, replacements, k, testfile in MUTANTS:
        text = pristine
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest((testfile,), k)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling) target -k {k}")
            lines.append("")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}  [{testfile}]")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    source.write_text(pristine, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
