#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — taskboard incC2.

Derived from mutant_runner_template.py.  One MUTANTS entry per planned E1
negative control (*NC:* line of 01-requirements.md, 21 LLRs).  Each mutant is
applied to the PRISTINE working-tree copy of its product file, one mutant at a
time, in a scratch copy of the tree (never this working tree).

Contract (from the template):
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (`validate_anchors()`); a missing anchor is ANCHOR-MISSING and
  never a verdict.
- Verdicts: KILLED (target test RED, exit != 0) / SURVIVED (stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (the run outlived 300 s — a finding,
  never a kill).
- pytest runs with the project's own interpreter as an absolute path,
  `-p no:cacheprovider`, one node family per mutant via `-k`.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/c2-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = (REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC2" / "evidence"
       / "e4-incC2-mutants.txt")
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(tempfile.gettempdir()) / "e4-incC2-mutants")
TREE = SCRATCH / "tree"
TIMEOUT = 300


def _join(*lines: str) -> str:
    return "\n".join(lines)


# (name, tc, product_file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  The replacement implements the NC's described fault.
MUTANTS = [
    # ---- HLR-5411 the lenient reader (counter_mode, models.py) ------------
    ("NC-5411.1", "TC-5541", "taskboard/models.py", [(
        _join('    value = setting.get("counters")',
              '    return value if value in _COUNTER_MODES else "calendar"'),
        _join('    value = setting.get("counters")',
              '    return "workdays" if value == "workdays_holidays" else (value if value in _COUNTER_MODES else "calendar")'),
    )], "test_TC_5541_the_three_counter_units_are_recognised",
        "tests/test_counters.py"),
    ("NC-5411.2", "TC-5542", "taskboard/models.py", [(
        _join('    setting = settings.get("calendar") if isinstance(settings, dict) else None',
              '    if not isinstance(setting, dict):',
              '        return "calendar"'),
        _join('    setting = settings.get("calendar") if isinstance(settings, dict) else None',
              '    if not isinstance(setting, dict):',
              '        return "workdays_holidays"'),
    )], "test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days",
        "tests/test_counters.py"),
    ("NC-5411.3", "TC-5543", "taskboard/models.py", [(
        _join('    value = setting.get("counters")',
              '    return value if value in _COUNTER_MODES else "calendar"'),
        _join('    value = setting.get("counters")',
              '    return value if value in _COUNTER_MODES else "workdays"'),
    )], "test_TC_5543_an_unreadable_counters_value_counts_calendar_days",
        "tests/test_counters.py"),

    # ---- HLR-5412 the Setup counters row (app.py / views.py) --------------
    ("NC-5412.1", "TC-5551", "taskboard/views.py", [(
        _join('    counters = cal.get("counters")',
              '    counters_label = COUNTER_LABELS.get(counters, COUNTER_LABELS["calendar"])'),
        _join('    counters = cal.get("counters")',
              '    counters_label = counters or COUNTER_LABELS["calendar"]'),
    )], "test_TC_5551_the_setup_counters_row_reads_the_unit_label",
        "tests/test_counters.py"),
    ("NC-5412.2", "TC-5552", "taskboard/app.py", [(
        '        order = ("calendar", "workdays", "workdays_holidays")',
        '        order = ("calendar", "workdays")',
    )], "test_TC_5552_space_cycles_the_counters_row",
        "tests/test_counters_app.py"),
    ("NC-5412.3", "TC-5553", "taskboard/app.py", [(
        '                counters=cal.get("counters"),',
        '                counters=(cal.get("counters") if cal.get("counters") != "calendar" else None),',
    )], "test_TC_5553_save_writes_the_counters_setting",
        "tests/test_counters_app.py"),
    ("NC-5412.4", "TC-5554", "taskboard/app.py", [(
        _join('    def action_setup_exit(self) -> None:',
              '        """`esc` in setup view: discard staged changes and return."""',
              '        self._setup_state = None'),
        _join('    def action_setup_exit(self) -> None:',
              '        """`esc` in setup view: discard staged changes and return."""',
              '        self.action_setup_save()',
              '        self._setup_state = None'),
    )], "test_TC_5554_esc_discards_the_counters_change",
        "tests/test_counters_app.py"),
    ("NC-5412.5", "TC-5555", "taskboard/app.py", [(
        _join('            elif kind in ("group_add", "group_drop"):',
              '                self.action_setup_add()',
              '            elif kind == "counters":',
              '                self._cycle_setup_counter()'),
        _join('            elif kind in ("group_add", "group_drop"):',
              '                self.action_setup_add()'),
    )], "test_TC_5555_enter_on_the_counters_row_acts_as_space",
        "tests/test_counters_app.py"),

    # ---- HLR-5413 the count (counter_days / the sites) --------------------
    ("NC-5413.1", "TC-5561", "taskboard/views.py", [(
        '    return "d" if counter_mode(board) == "calendar" else "wd"',
        '    return "wd"',
    )], "test_TC_5561_calendar_mode_stays_byte_identical",
        "tests/test_counters.py"),
    ("NC-5413.2", "TC-5562", "taskboard/models.py", [(
        _join('    cal = (Calendar() if mode == "workdays"',
              '           else task_calendar(board, task) if task is not None',
              '           else project_calendar(board, project_id))',
              '    return _workdays_between(last_workday_on_or_before(a, cal),',
              '                             last_workday_on_or_before(b, cal), cal)'),
        _join('    return (b - a).days'),
    )], "test_TC_5562_a_due_counts_working_days",
        "tests/test_counters.py"),
    ("NC-5413.3", "TC-5563", "taskboard/views.py", [(
        _join('    stamp = parse_iso(task.phase_changed)',
              '    if stamp is None:',
              '        return None',
              '    return max(0, counter_days(stamp, today, board, task))'),
        _join('    stamp = parse_iso(task.phase_changed)',
              '    if stamp is None:',
              '        return None',
              '    return max(0, (today - stamp).days)'),
    )], "test_TC_5563_an_age_counts_working_days",
        "tests/test_counters.py"),
    ("NC-5413.4", "TC-5564", "taskboard/views.py", [(
        _join('    if d is None or u == "none" or (u == "done" and not include_done):',
              '        return "", "dim"'),
        _join('    if d is None:',
              '        return "today", "soon"',
              '    if u == "none" or (u == "done" and not include_done):',
              '        return "", "dim"'),
    )], "test_TC_5564_an_unreadable_date_keeps_its_existing_form",
        "tests/test_counters.py"),

    # ---- HLR-5414 the `wd` unit and the exclusions ------------------------
    ("NC-5414.1", "TC-5571", "taskboard/views.py", [(
        _join('    n = counter_days(today, d, board, task)',
              '    unit = _counter_unit(board)',
              '    resting = u == "done"'),
        _join('    n = counter_days(today, d, board, task)',
              '    unit = "d"',
              '    resting = u == "done"'),
    )], "test_TC_5571_the_signed_due_tokens_write_wd",
        "tests/test_counters.py"),
    ("NC-5414.2", "TC-5572", "taskboard/views.py", [(
        _join('    n = counter_days(today, d, board, task, project_id=project_id)',
              '    unit = _counter_unit(board)'),
        _join('    n = counter_days(today, d, board, task, project_id=project_id)',
              '    unit = "d"'),
    )], "test_TC_5572_the_late_and_ahead_chips_write_wd",
        "tests/test_counters.py"),
    ("NC-5414.3", "TC-5573", "taskboard/views.py", [(
        '            age_token = (f"·{age}{_counter_unit(board)}", "dim")',
        '            age_token = (f"·{age}d", "dim")',
    )], "test_TC_5573_the_age_tokens_write_wd",
        "tests/test_counters.py"),
    ("NC-5414.4", "TC-5574", "taskboard/views.py", [(
        _join('    if n == 0:',
              '        return "today", ("dim" if resting else "soon")'),
        _join('    if n == 0:',
              '        return f"+0{unit}", ("dim" if resting else "soon")'),
    )], "test_TC_5574_today_stays_today_in_every_unit",
        "tests/test_counters.py"),
    ("NC-5414.5", "TC-5575", "taskboard/views.py", [(
        '    return f"{mins // (60 * 24)}d ago"',
        '    return f"{mins // (60 * 24)}wd ago"',
    )], "test_TC_5575_the_excluded_counts_stay_in_calendar_days",
        "tests/test_counters.py"),

    # ---- HLR-5415 the calendars each mode counts with ---------------------
    ("NC-5415.1", "TC-5581", "taskboard/models.py", [(
        _join('    cal = (Calendar() if mode == "workdays"',
              '           else task_calendar(board, task) if task is not None',
              '           else project_calendar(board, project_id))'),
        _join('    cal = (task_calendar(board, task) if mode == "workdays"',
              '           else task_calendar(board, task) if task is not None',
              '           else project_calendar(board, project_id))'),
    )], "test_TC_5581_workdays_counts_weekends_only",
        "tests/test_counters.py"),
    ("NC-5415.2", "TC-5582", "taskboard/models.py", [(
        _join('    cal = (Calendar() if mode == "workdays"',
              '           else task_calendar(board, task) if task is not None',
              '           else project_calendar(board, project_id))'),
        _join('    cal = Calendar()'),
    )], "test_TC_5582_workdays_holidays_counts_the_step_calendar",
        "tests/test_counters.py"),

    # ---- HLR-5416 the cost floor ------------------------------------------
    ("NC-5416.1", "TC-5591", "taskboard/models.py", [(
        _join('    count = _weekdays_between(a, b)',
              '    for h in cal.holidays:',
              '        if a < h <= b and h.weekday() not in cal.weekend:',
              '            count -= 1',
              '    return count'),
        _join('    count = 0',
              '    d = a',
              '    while d < b:',
              '        d += timedelta(days=1)',
              '        if cal.is_workday(d):',
              '            count += 1',
              '    return count'),
    )], "test_TC_5591_the_count_equals_the_day_by_day_reference_within_60_day_checks",
        "tests/test_counters.py"),
    ("NC-5416.2", "TC-5592", "taskboard/models.py", [(
        _join('    return _workdays_between(last_workday_on_or_before(a, cal),',
              '                             last_workday_on_or_before(b, cal), cal)'),
        _join('    return workdays_between(last_workday_on_or_before(a, cal),',
              '                            last_workday_on_or_before(b, cal), cal)'),
    )], "test_TC_5592_the_perf_floor_holds_with_workdays_holidays",
        "tests/test_counters.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, _tc, product_file, replacements, _k, _tf in MUTANTS:
        text = (REPO / product_file).read_text(encoding="utf-8")
        for old, _new in replacements:
            if old not in text:
                missing.append(f"{name} ({product_file}): {old[:60]!r}")
            elif text.count(old) != 1:
                missing.append(f"{name} ({product_file}): anchor not unique: {old[:60]!r}")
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
    ex_dst = TREE / ".dev-flow" / "2026-12-11-batch-01" / "incC2" / "examples"
    ex_dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / ".dev-flow" / "2026-12-11-batch-01" / "incC2"
                 / "examples" / "examples.json", ex_dst / "examples.json")


def run_pytest(k: str, testfile: str, timeout: int = TIMEOUT) -> tuple[int, str]:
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
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    pristines = {f: (TREE / f).read_text(encoding="utf-8")
                 for f in sorted({mf for _, _, mf, _, _, _ in MUTANTS})}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incC2)", ""]
    tally = {"KILLED": 0, "SURVIVED": 0, "TIMEOUT": 0, "ANCHOR-MISSING": 0}
    for name, tc, product_file, replacements, k, testfile in MUTANTS:
        source = TREE / product_file
        text = pristines[product_file]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            tally["TIMEOUT"] += 1
            lines.append(f"{name} [{tc}] {product_file}: TIMEOUT (needs ruling)")
            lines.append("")
            continue
        if code == 5:  # pytest: no tests collected -> the -k is wrong, not a kill
            tally["ANCHOR-MISSING"] += 1
            lines.append(f"{name} [{tc}] {product_file}: NODES-MISSING (no test matched -k {k})")
            lines.append("")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        tally[verdict] += 1
        lines.append(f"{name} [{tc}] {product_file}: {verdict} (exit {code}) -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    summary = (f"TOTALS: KILLED={tally['KILLED']} SURVIVED={tally['SURVIVED']} "
               f"TIMEOUT={tally['TIMEOUT']} ANCHOR-MISSING={tally['ANCHOR-MISSING']}")
    lines.append(summary)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
