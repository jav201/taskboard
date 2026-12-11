#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls (incB4, national holidays).

Filled from the template at
~/.claude/skills/dev-flow/scripts/mutant_runner_template.py for the taskboard
repo.  Generated evidence, never typed by hand.

Contract:
- Each mutant is applied to the PRISTINE working-tree copy of the product
  file, one mutant at a time, in a scratch copy of the tree (never the
  working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (run `validate_anchors()` first); a missing anchor is
  ANCHOR-MISSING and never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
  green — a finding) / ANCHOR-MISSING (edit did not apply — fix the anchor)
  / TIMEOUT (the run outlived the per-mutant budget — a finding to rule,
  never a kill). A SURVIVED that is ruled fixed: re-run the same mutant after
  the fix and APPEND a ruled section to the same transcript — keep the
  first-pass line, never delete or overwrite first-pass evidence.
- Run pytest with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`; target ONE node per mutant with `-k`.

Each mutant names its own product file(s).  Most edit one of
taskboard/dates.py, taskboard/models.py, taskboard/views.py, taskboard/app.py;
LLR-5133.3 ("pass every code to the package") spans two files, because the
five-code filter lives in BOTH `models._calendar_codes` and
`dates.national_holidays` (R-E1-14 / e4-deviations: HOLIDAY_CODES is declared
in both modules).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]          # repo root (the worktree)
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-10-batch-01/incB4/evidence/e4-incB4-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-b4")
)
TREE = SCRATCH / "tree"

# (name, [(product file, old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  Every mutant makes ONE named observable wrong that the
# target node asserts.
MUTANTS = [
    # -- HLR-5131: the holiday set (taskboard/models.py) --------------------
    ("LLR-5131.1", [(Path("taskboard/models.py"),
        """    return (national_holidays(codes, year - 1, year + 8) | set(add)) - set(drop)""",
        """    return frozenset()""")],
     "test_TC_5311_the_default_holiday_set_is_non_working",
     "tests/test_holidays.py"),
    ("LLR-5131.2", [(Path("taskboard/models.py"),
        """    return Calendar(holidays=_board_holidays(codes, add, drop, today.year))""",
        """    return Calendar()""")],
     "test_TC_5312_moves_and_counts_skip_holidays",
     "tests/test_holidays.py"),
    ("LLR-5131.3", [(Path("taskboard/models.py"),
        """    return (national_holidays(codes, year - 1, year + 8) | set(add)) - set(drop)""",
        """    return national_holidays(codes, year - 1, year + 8) | set(add)""")],
     "test_TC_5313_add_and_drop_shape_the_holiday_set",
     "tests/test_holidays.py"),
    ("LLR-5131.4", [(Path("taskboard/models.py"),
        """    return (national_holidays(codes, year - 1, year + 8) | set(add)) - set(drop)""",
        """    return (national_holidays(codes, year - 1, year + 100) | set(add)) - set(drop)""")],
     "test_TC_5314_only_add_reaches_outside_the_year_window",
     "tests/test_holidays.py"),

    # -- HLR-5132: the countries (taskboard/models.py) ----------------------
    ("LLR-5132.1", [(Path("taskboard/models.py"),
        """    if not isinstance(raw, list):
        return ("MX", "US")""",
        """    if not isinstance(raw, list):
        return ()"""),
        (Path("taskboard/models.py"),
        """        codes, add, drop = ("MX", "US"), (), ()   # the default (LLR-5133.1)""",
        """        codes, add, drop = (), (), ()   # the default (LLR-5133.1)""")],
     "test_TC_5321_no_countries_means_mx_and_us",
     "tests/test_holidays.py"),
    ("LLR-5132.2", [(Path("taskboard/models.py"),
        """            kept.append(entry)
    return tuple(kept)""",
        """            kept.append(entry)
    return ("MX", "US")""")],
     "test_TC_5322_the_countries_are_the_boards_choice",
     "tests/test_holidays.py"),
    ("LLR-5132.3", [(Path("taskboard/models.py"),
        """    if not isinstance(raw, list):
        return ("MX", "US")""",
        """    if not isinstance(raw, list) or not raw:
        return ("MX", "US")""")],
     "test_TC_5323_an_empty_countries_list_means_no_holidays",
     "tests/test_holidays.py"),

    # -- HLR-5133: hostile settings (taskboard/models.py, dates.py) ---------
    ("LLR-5133.1", [(Path("taskboard/models.py"),
        """    setting = board.settings.get("calendar")
    if not isinstance(setting, dict):
        codes, add, drop = ("MX", "US"), (), ()   # the default (LLR-5133.1)
    else:
        codes = _calendar_codes(setting.get("countries"))
        add = _calendar_dates(setting.get("add"))
        drop = _calendar_dates(setting.get("drop"))""",
        """    setting = board.settings.get("calendar")
    codes = _calendar_codes(setting.get("countries"))
    add = _calendar_dates(setting.get("add"))
    drop = _calendar_dates(setting.get("drop"))""")],
     "test_TC_5331_a_non_mapping_calendar_is_the_default",
     "tests/test_holidays.py"),
    ("LLR-5133.2", [(Path("taskboard/models.py"),
        """    if not isinstance(raw, list):
        return ("MX", "US")""",
        """    if not isinstance(raw, list):
        return tuple(raw)""")],
     "test_TC_5332_a_non_list_countries_is_mx_us",
     "tests/test_holidays.py"),
    ("LLR-5133.3", [(Path("taskboard/models.py"),
        """        if isinstance(entry, str) and entry in HOLIDAY_CODES and entry not in kept:""",
        """        if isinstance(entry, str) and entry not in kept:"""),
        (Path("taskboard/dates.py"),
        """    for code in codes:
        if code in HOLIDAY_CODES:
            days.update(holidays.country_holidays(
                code, years=range(first_year, last_year + 1)).keys())""",
        """    for code in codes:
        days.update(holidays.country_holidays(
            code, years=range(first_year, last_year + 1)).keys())""")],
     "test_TC_5333_unknown_country_codes_are_ignored",
     "tests/test_holidays.py"),
    ("LLR-5133.4", [(Path("taskboard/models.py"),
        """        if isinstance(entry, str):
            try:
                kept.append(date.fromisoformat(entry))
            except ValueError:
                pass""",
        """        if isinstance(entry, str):
            kept.append(date.fromisoformat(entry))""")],
     "test_TC_5334_unreadable_add_and_drop_entries_are_ignored",
     "tests/test_holidays.py"),
    ("LLR-5133.5", [(Path("taskboard/models.py"),
        """    for entry in raw[:_MAX_DATES]:""",
        """    for entry in raw:""")],
     "test_TC_5335_add_is_bounded_to_366_entries",
     "tests/test_holidays.py"),
    ("LLR-5133.6", [(Path("taskboard/models.py"),
        """    if not isinstance(raw, list):
        return ()
    kept: list[date] = []""",
        """    kept: list[date] = []""")],
     "test_TC_5336_a_non_list_add_or_drop_is_empty",
     "tests/test_holidays.py"),

    # -- HLR-5134: the gantt shading (taskboard/views.py) ------------------
    ("LLR-5134.1", [(Path("taskboard/views.py"),
        """            return not cal.is_workday(d) if cal is not None else d.weekday() >= 5""",
        """            return d.weekday() >= 5""")],
     "test_TC_5341_the_gantt_shades_a_holiday_like_a_weekend",
     "tests/test_holidays.py"),

    # -- HLR-5135: the notice and the setting (taskboard/app.py) ------------
    ("LLR-5135.1", [(Path("taskboard/app.py"),
        """        self.notify("This board now counts working days (Mon–Fri, Mexico and United States holidays off)",""",
        """        self.notify("This board now counts working days (Mon–Fri)",""")],
     "test_TC_5351_the_notice_names_the_default_countries",
     "tests/test_holidays_app.py"),
    ("LLR-5135.2", [(Path("taskboard/app.py"),
        """        self.board.settings["calendar"] = {"weekend": [5, 6], "countries": ["MX", "US"]}""",
        """        self.board.settings["calendar"] = {"weekend": [5, 6]}""")],
     "test_TC_5352_the_setting_stores_the_countries",
     "tests/test_holidays_app.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, replacements, _k, _tf in MUTANTS:
        for product, old, _new in replacements:
            text = (REPO / product).read_text(encoding="utf-8")
            if old not in text:
                missing.append(f"{name}: {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(REPO / "taskboard", TREE / "taskboard", ignore=ignore)
    shutil.copytree(REPO / "tests", TREE / "tests", ignore=ignore)
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")
    examples = Path(".dev-flow") / "2026-12-10-batch-01" / "incB4" / "examples"
    (TREE / examples).parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(REPO / examples, TREE / examples)


def run_pytest(k: str, testfile: str, timeout: int = 600) -> tuple[int, str]:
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
    products = {p for _, reps, _k, _tf in MUTANTS for p, _o, _n in reps}
    pristine = {p: (TREE / p).read_text(encoding="utf-8") for p in products}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls", ""]
    for name, replacements, k, testfile in MUTANTS:
        current = dict(pristine)
        for product, old, new in replacements:
            current[product] = current[product].replace(old, new, 1)
        for product, text in current.items():
            (TREE / product).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
        else:
            verdict = "KILLED" if code != 0 else "SURVIVED"
            lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
            for tail_line in tail.splitlines():
                lines.append(f"    {tail_line}")
            lines.append("")
        finally:
            for product, text in pristine.items():
                (TREE / product).write_text(text, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
