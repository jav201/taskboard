#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incC1 (calendar section).

Generated from `.claude/skills/dev-flow/scripts/mutant_runner_template.py` and
adapted for this tree: one MUTANTS entry per planned E1 negative control of
`01-requirements.md`, each carrying its own product file among
`taskboard/{app,views,models,dates}.py`.  Mutants are applied to scratch copies
of the tree only; the working tree is never touched.

Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
green — a finding) / TIMEOUT (outlived the per-mutant budget — a finding) /
ANCHOR-MISSING (edit did not apply — fix the anchor).  A timeout is a finding,
never a kill.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/c1-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-11-batch-01/incC1/evidence/e4-incC1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(tempfile.gettempdir()) / "incC1-mutants"
)
TREE = SCRATCH / "tree"
TIMEOUT_S = 300

# (name, product_file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact snippets from the PRISTINE file; each `old` must occur
# exactly once.  One entry per planned E1 negative control.
MUTANTS = [
    # LLR-5401.1 — keep the three-section header -> `calendar` missing (TC-5501)
    ("NC-5401.1", "taskboard/views.py", [(
        '(" · team · projects · roster · calendar", HEX["mut"])',
        '(" · team · projects · roster", HEX["mut"])',
    )], "TC_5501", "tests/test_setup_calendar.py"),

    # LLR-5401.2 — draw calendar before roster -> the order flips (TC-5502)
    ("NC-5401.2", "taskboard/views.py", [(
        '    section("roster")\n    for i, member in enumerate(roster):',
        '    section("calendar")\n    for i, member in enumerate(roster):',
    ), (
        '    section("calendar")\n    cal = state.get("calendar") or {}',
        '    section("roster")\n    cal = state.get("calendar") or {}',
    )], "TC_5502", "tests/test_setup_calendar.py"),

    # LLR-5401.3 — cycle three sections -> calendar never reached (TC-5503)
    ("NC-5401.3", "taskboard/app.py", [(
        '(self._setup_state.get("cursor_section", 0) + 1) % 4',
        '(self._setup_state.get("cursor_section", 0) + 1) % 3',
    )], "TC_5503", "tests/test_setup_calendar.py"),

    # LLR-5402.1 — render the weekend as Mon–Sun (TC-5506)
    ("NC-5402.1", "taskboard/views.py", [(
        '("Mon–Fri", HEX["ink"])',
        '("Mon–Sun", HEX["ink"])',
    )], "TC_5506", "tests/test_setup_calendar.py"),

    # LLR-5402.2 — print the code as the row label (TC-5507)
    ("NC-5402.2", "taskboard/views.py", [(
        "cal_row(COUNTRY_NAMES[code], control,",
        "cal_row(code, control,",
    )], "TC_5507", "tests/test_setup_calendar.py"),

    # LLR-5402.3 — write the ISO string as the row (TC-5508)
    ("NC-5402.3", "taskboard/views.py", [(
        'cal_row(f"{d:%b} {d.day} {d.year}", Text(""),',
        'cal_row(d.isoformat(), Text(""),',
    )], "TC_5508", "tests/test_setup_calendar.py"),

    # LLR-5402.4 — omit the dropped row (TC-5509)
    ("NC-5402.4", "taskboard/views.py", [(
        "for i, d in enumerate(drop_dates):",
        "for i, d in []:",
    )], "TC_5509", "tests/test_setup_calendar.py"),

    # LLR-5402.5 — name the last on country for a shared holiday (TC-5510)
    ("NC-5402.5", "taskboard/views.py", [(
        '        for code in on_codes:\n'
        '            if d in holiday_sets[code]:\n'
        '                return f" ({COUNTRY_NAMES[code]})"',
        '        for code in reversed(on_codes):\n'
        '            if d in holiday_sets[code]:\n'
        '                return f" ({COUNTRY_NAMES[code]})"',
    )], "TC_5510", "tests/test_setup_calendar.py"),

    # LLR-5403.1 — ignore the key -> the row never flips (TC-5511)
    ("NC-5403.1", "taskboard/app.py", [(
        '            kind, index = self._calendar_row(row)\n'
        '            if kind == "country":',
        '            kind, index = self._calendar_row(row)\n'
        '            if False:',
    )], "TC_5511", "tests/test_setup_calendar.py"),

    # LLR-5403.2 — toggle the `working days` row -> Mon–Fri changes (TC-5512)
    ("NC-5403.2", "taskboard/app.py", [(
        '            kind, index = self._calendar_row(row)\n'
        '            if kind == "country":',
        '            kind, index = self._calendar_row(row)\n'
        '            if kind in ("country", "working_days"):',
    )], "TC_5512", "tests/test_setup_calendar.py"),

    # LLR-5403.3 — ignore `↵` on a country row (TC-5513)
    ("NC-5403.3", "taskboard/app.py", [(
        '            kind, _ = self._calendar_row(row)\n'
        '            if kind == "country":\n'
        '                self.action_setup_toggle()',
        '            kind, _ = self._calendar_row(row)\n'
        '            if False:\n'
        '                self.action_setup_toggle()',
    )], "TC_5513", "tests/test_setup_calendar.py"),

    # LLR-5404.1 — do nothing -> no prompt opens (TC-5516)
    ("NC-5404.1", "taskboard/app.py", [(
        '            kind, _ = self._calendar_row(row)\n'
        '            if kind in ("group_add", "group_drop"):\n'
        '                group = "add" if kind == "group_add" else "drop"',
        '            kind, _ = self._calendar_row(row)\n'
        '            if False:\n'
        '                group = "add" if kind == "group_add" else "drop"',
    )], "TC_5516", "tests/test_setup_calendar.py"),

    # LLR-5404.2 — store the typed text verbatim (TC-5517)
    ("NC-5404.2", "taskboard/app.py", [(
        "            day = dates.read_date_word(text, date.today())",
        "            day = text",
    )], "TC_5517", "tests/test_setup_calendar.py"),

    # LLR-5404.3 — stage an empty date row (TC-5518)
    ("NC-5404.3", "taskboard/app.py", [(
        "        if self._setup_state is None or value is None or not value.strip():\n"
        "            return",
        "        if self._setup_state is None:\n"
        "            return\n"
        '        if value is None or not value.strip():\n'
        '            self._setup_state.setdefault("calendar", {}).setdefault("add", []).append(None)\n'
        "            return",
    )], "TC_5518", "tests/test_setup_calendar.py"),

    # LLR-5404.4 — ignore the key -> the row stays (TC-5519)
    ("NC-5404.4", "taskboard/app.py", [(
        '            if kind == "add_date":\n'
        '                dates_list = cal.get("add", [])',
        '            if False:\n'
        '                dates_list = cal.get("add", [])',
    ), (
        '            elif kind == "drop_date":\n'
        '                dates_list = cal.get("drop", [])',
        '            elif False:\n'
        '                dates_list = cal.get("drop", [])',
    )], "TC_5519", "tests/test_setup_calendar.py"),

    # LLR-5404.5 — stage the raw text -> a row for `banana` appears (TC-5520)
    ("NC-5404.5", "taskboard/app.py", [(
        "            day = dates.read_date_word(text, date.today())",
        "            day = text",
    )], "TC_5520", "tests/test_setup_calendar.py"),

    # LLR-5405.1 — allow the 367th date -> the list grows (TC-5521)
    ("NC-5405.1", "taskboard/app.py", [(
        "        if len(target) >= _MAX_DATES:",
        "        if False:",
    )], "TC_5521", "tests/test_setup_calendar.py"),

    # LLR-5405.2 — add the duplicate -> the date appears twice (TC-5522)
    ("NC-5405.2", "taskboard/app.py", [(
        "        if day in target:",
        "        if False:",
    )], "TC_5522", "tests/test_setup_calendar.py"),

    # LLR-5405.3 — keep it in both lists -> the date shows in both groups (TC-5523)
    ("NC-5405.3", "taskboard/app.py", [(
        "        if day in other:\n"
        "            other.remove(day)",
        "        if False:\n"
        "            other.remove(day)",
    )], "TC_5523", "tests/test_setup_calendar.py"),

    # LLR-5406.1 — mutate board.settings on the toggle (TC-5526)
    ("NC-5406.1", "taskboard/app.py", [(
        "                code = dates.HOLIDAY_CODES[index]\n"
        "                if code in countries:\n"
        "                    countries.remove(code)\n"
        "                else:\n"
        "                    countries.append(code)\n"
        "                    countries.sort(key=dates.HOLIDAY_CODES.index)",
        "                code = dates.HOLIDAY_CODES[index]\n"
        "                if code in countries:\n"
        "                    countries.remove(code)\n"
        "                else:\n"
        "                    countries.append(code)\n"
        "                    countries.sort(key=dates.HOLIDAY_CODES.index)\n"
        '                self.board.settings["calendar"] = {"weekend": [5, 6],\n'
        '                                                   "countries": list(countries)}',
    )], "TC_5526", "tests/test_setup_calendar.py"),

    # LLR-5406.2 — stage all countries off (TC-5527)
    ("NC-5406.2", "taskboard/models.py", [(
        '        return (("MX", "US"), (), ())',
        "        return ((), (), ())",
    )], "TC_5527", "tests/test_setup_calendar.py"),

    # LLR-5406.3 — raise on a wrong type (TC-5528)
    ("NC-5406.3", "taskboard/models.py", [(
        '    setting = board.settings.get("calendar")\n'
        "    if not isinstance(setting, dict):\n"
        '        return (("MX", "US"), (), ())',
        '    setting = board.settings.get("calendar")\n'
        "    if not isinstance(setting, dict):\n"
        '        raise TypeError("calendar must be a dict")',
    )], "TC_5528", "tests/test_setup_calendar.py"),

    # LLR-5406.4 — keep the insertion order of `add` (TC-5529)
    ("NC-5406.4", "taskboard/models.py", [(
        '    setting["add"] = sorted({d.isoformat() for d in add})',
        '    setting["add"] = [d.isoformat() for d in add]',
    )], "TC_5529", "tests/test_setup_calendar.py"),

    # LLR-5406.5 — write the file on `esc` (TC-5530)
    ("NC-5406.5", "taskboard/app.py", [(
        '        """`esc` in setup view: discard staged changes and return."""\n'
        "        self._setup_state = None",
        '        """`esc` in setup view: discard staged changes and return."""\n'
        "        if self._setup_state is not None:\n"
        '            cal = self._setup_state.get("calendar")\n'
        "            if cal is not None:\n"
        '                self.board.settings["calendar"] = calendar_setting(\n'
        '                    self.board.settings.get("calendar"),\n'
        '                    tuple(cal.get("countries", [])),\n'
        '                    tuple(cal.get("add", [])),\n'
        '                    tuple(cal.get("drop", [])),\n'
        "                )\n"
        "            self.board.save()\n"
        "        self._setup_state = None",
    )], "TC_5530", "tests/test_setup_calendar.py"),

    # LLR-5407.1 — include weekend days in the preview (TC-5531)
    ("NC-5407.1", "taskboard/views.py", [(
        "        if d.weekday() not in (5, 6):\n"
        "            if (d in on_holidays or d in add_set) and d not in drop_set:\n"
        '                preview_days.append(f"{d:%b} {d.day}")',
        "        if (d.weekday() in (5, 6)\n"
        "                or (d in on_holidays or d in add_set) and d not in drop_set):\n"
        '            preview_days.append(f"{d:%b} {d.day}")',
    )], "TC_5531", "tests/test_setup_calendar.py"),

    # LLR-5407.2 — read the saved calendar -> line unchanged after toggle (TC-5532)
    ("NC-5407.2", "taskboard/views.py", [(
        '    cal = state.get("calendar") or {}',
        '    cal = getattr(board, "settings", {}).get("calendar") or {}',
    )], "TC_5532", "tests/test_setup_calendar.py"),

    # LLR-5407.3 — show `none` when a day is off (TC-5533)
    ("NC-5407.3", "taskboard/views.py", [(
        '    preview = " · ".join(preview_days) if preview_days else "none"',
        '    preview = " · ".join(preview_days) if not preview_days else "none"',
    )], "TC_5533", "tests/test_setup_calendar.py"),

    # LLR-5407.4 — make the preview a cursor row (TC-5534)
    ("NC-5407.4", "taskboard/app.py", [(
        '        cal_max = 9 + len(cal.get("add", [])) + len(cal.get("drop", []))',
        '        cal_max = 10 + len(cal.get("add", [])) + len(cal.get("drop", []))',
    )], "TC_5534", "tests/test_setup_calendar.py"),

    # LLR-5407.5 — pad the sparse preview to five (TC-5535)
    ("NC-5407.5", "taskboard/views.py", [(
        "    add_set, drop_set = set(add_dates), set(drop_dates)\n"
        "    preview_days: list[str] = []\n"
        "    d = today + timedelta(days=1)\n"
        "    while d <= scan_end and len(preview_days) < 5:\n"
        "        if d.weekday() not in (5, 6):\n"
        "            if (d in on_holidays or d in add_set) and d not in drop_set:\n"
        '                preview_days.append(f"{d:%b} {d.day}")\n'
        "        d += timedelta(days=1)\n"
        '    preview = " · ".join(preview_days) if preview_days else "none"',
        "    add_set, drop_set = set(add_dates), set(drop_dates)\n"
        "    preview_days: list[str] = []\n"
        "    d = today + timedelta(days=1)\n"
        "    while d <= scan_end and len(preview_days) < 5:\n"
        "        if d.weekday() not in (5, 6):\n"
        "            if (d in on_holidays or d in add_set) and d not in drop_set:\n"
        '                preview_days.append(f"{d:%b} {d.day}")\n'
        "        d += timedelta(days=1)\n"
        "    pad = today + timedelta(days=1)\n"
        "    while len(preview_days) < 5:\n"
        '        if pad.weekday() not in (5, 6) and f"{pad:%b} {pad.day}" not in preview_days:\n'
        '            preview_days.append(f"{pad:%b} {pad.day}")\n'
        "        pad += timedelta(days=1)\n"
        '    preview = " · ".join(preview_days) if preview_days else "none"',
    )], "TC_5535", "tests/test_setup_calendar.py"),

    # LLR-5408.1 — refuse the last toggle -> the final row stays on (TC-5536)
    ("NC-5408.1", "taskboard/app.py", [(
        "                code = dates.HOLIDAY_CODES[index]\n"
        "                if code in countries:\n"
        "                    countries.remove(code)",
        "                code = dates.HOLIDAY_CODES[index]\n"
        "                if code in countries:\n"
        "                    if len(countries) > 1:\n"
        "                        countries.remove(code)",
    )], "TC_5536", "tests/test_setup_calendar.py"),

    # LLR-5408.2 — write the names into `countries` (TC-5537)
    ("NC-5408.2", "taskboard/models.py", [(
        '    setting["countries"] = [c for c in HOLIDAY_CODES if c in countries]',
        '    setting["countries"] = [{"MX": "Mexico", "US": "United States", "DE": "Germany",'
        ' "IN": "India", "CZ": "Czech Republic"}[c] for c in HOLIDAY_CODES if c in countries]',
    )], "TC_5537", "tests/test_setup_calendar.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, product, replacements, _k, _tf in MUTANTS:
        text = (REPO / product).read_text(encoding="utf-8")
        for old, _new in replacements:
            n = text.count(old)
            if n == 0:
                missing.append(f"{name}: ANCHOR-MISSING {old[:60]!r}")
            elif n > 1:
                missing.append(f"{name}: ANCHOR-AMBIGUOUS ({n}x) {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    shutil.copytree(
        REPO / "taskboard", TREE / "taskboard",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    shutil.copytree(
        REPO / "tests", TREE / "tests",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    examples_src = (REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC1" / "examples")
    examples_dst = TREE / ".dev-flow" / "2026-12-11-batch-01" / "incC1" / "examples"
    examples_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(examples_src, examples_dst)


def run_pytest(k: str, testfile: str, timeout: int = TIMEOUT_S) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR problems before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    counts = {"KILLED": 0, "SURVIVED": 0, "TIMEOUT": 0, "ANCHOR-MISSING": 0}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incC1, batch 2026-12-11-batch-01)", ""]
    for name, product, replacements, k, testfile in MUTANTS:
        source = TREE / product
        pristine = source.read_text(encoding="utf-8")
        text = pristine
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            counts["TIMEOUT"] += 1
            lines.append(f"{name} [{product}] {k}: TIMEOUT (needs ruling)")
            lines.append("")
            source.write_text(pristine, encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        counts[verdict] += 1
        lines.append(f"{name} [{product}] {k}: {verdict} (exit {code})")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        source.write_text(pristine, encoding="utf-8")
    lines.append("totals: KILLED=%d SURVIVED=%d TIMEOUT=%d ANCHOR-MISSING=%d"
                 % (counts["KILLED"], counts["SURVIVED"], counts["TIMEOUT"],
                    counts["ANCHOR-MISSING"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
