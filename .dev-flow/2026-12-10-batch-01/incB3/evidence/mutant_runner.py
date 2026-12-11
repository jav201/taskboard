#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls (incB3, working days).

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
  `-p no:cacheprovider`; target ONE node family per mutant with `-k`.

Each mutant names its own product file (one of taskboard/dates.py,
taskboard/models.py, taskboard/app.py, taskboard/views.py).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]          # repo root (the worktree)
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-10-batch-01/incB3/evidence/e4-incB3-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-b3")
)
TREE = SCRATCH / "tree"

# (name, product file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  Every mutant makes ONE named observable wrong that the
# target node asserts.
MUTANTS = [
    # -- HLR-5121: the working day (taskboard/dates.py) ----------------------
    ("LLR-5121.1", Path("taskboard/dates.py"),
     [("    weekend: frozenset[int] = frozenset({5, 6})",
       "    weekend: frozenset[int] = frozenset({6})")],
     "test_TC_5251_saturday_and_sunday_are_not_working_days",
     "tests/test_working_days.py"),
    ("LLR-5121.2", Path("taskboard/dates.py"),
     [("    if n == 0:\n"
       "        return d\n"
       "    step = 1 if n > 0 else -1\n"
       "    cur = d\n"
       "    while n:\n"
       "        cur += timedelta(days=step)\n"
       "        if cal.is_workday(cur):\n"
       "            n -= step\n"
       "    return cur",
       "    if n == 0:\n"
       "        return d\n"
       "    cur = d + timedelta(days=n)\n"
       "    if n > 0:\n"
       "        while not cal.is_workday(cur):\n"
       "            cur += timedelta(days=1)\n"
       "    return cur")],
     "test_TC_5252_add_workdays_moves_by_working_days",
     "tests/test_working_days.py"),
    ("LLR-5121.3", Path("taskboard/dates.py"),
     [("    return sum(1 for i in range(1, (b - a).days + 1)\n"
       "               if cal.is_workday(a + timedelta(days=i)))",
       "    return (b - a).days")],
     "test_TC_5253_workdays_between_counts_working_days_and_last_workday",
     "tests/test_working_days.py"),

    # -- HLR-5122: the keys (taskboard/app.py, action_due_bump) --------------
    ("LLR-5122.1", Path("taskboard/app.py"),
     [("        target = add_workdays(base, delta, cal)",
       "        target = date.fromordinal(base.toordinal() + delta)")],
     "test_TC_5261_plus_moves_to_the_first_working_day_after",
     "tests/test_working_days_app.py"),
    ("LLR-5122.2", Path("taskboard/app.py"),
     [("        target = add_workdays(base, delta, cal)",
       "        target = date.fromordinal(base.toordinal() + delta)")],
     "test_TC_5262_minus_moves_to_the_last_working_day_before",
     "tests/test_working_days_app.py"),
    ("LLR-5122.3", Path("taskboard/app.py"),
     [("        target = add_workdays(base, delta, cal)",
       "        target = date.fromordinal(base.toordinal() + delta)")],
     "test_TC_5263_an_undated_task_bumps_from_today",
     "tests/test_working_days_app.py"),
    ("LLR-5122.4", Path("taskboard/models.py"),
     [("    t = board.task_by_id(task_id)\n"
       "    if t.milestone:\n"
       "        start_delta = due_delta",
       "    t = board.task_by_id(task_id)")],
     "test_TC_5264_a_milestone_moves_whole",
     "tests/test_working_days_app.py"),

    # -- HLR-5123: the cascade (taskboard/models.py, plan_move) --------------
    ("LLR-5123.1", Path("taskboard/models.py"),
     [("        plan.moved[w.id] = (add_workdays(ws, k, wcal) if ws else None,\n"
       "                            add_workdays(wd, k, wcal) if wd else None)",
       "        plan.moved[w.id] = (ws + timedelta(days=k) if ws else None,\n"
       "                            wd + timedelta(days=k) if wd else None)")],
     "test_TC_5271_push_moves_the_dependent_by_working_days",
     "tests/test_working_days.py"),
    ("LLR-5123.2", Path("taskboard/models.py"),
     [("        plan.moved[w.id] = (add_workdays(ws, k, wcal) if ws else None,\n"
       "                            add_workdays(wd, k, wcal) if wd else None)",
       "        plan.moved[w.id] = (ws + timedelta(days=k) if ws else None,\n"
       "                            wd + timedelta(days=k) if wd else None)")],
     "test_TC_5272_a_no_start_dependent_moves_by_working_days",
     "tests/test_working_days.py"),
    ("LLR-5123.3", Path("taskboard/models.py"),
     [("        n = workdays_between(d, nd, cal) if (d is not None and nd is not None) else 0",
       "        n = (nd - d).days if (d is not None and nd is not None) else 0")],
     "test_TC_5273_together_moves_the_downstream_by_working_days",
     "tests/test_working_days.py"),
    ("LLR-5123.4", Path("taskboard/models.py"),
     [("        plan.moved[w.id] = (add_workdays(ws, k, wcal) if ws else None,\n"
       "                            add_workdays(wd, k, wcal) if wd else None)",
       "        plan.moved[w.id] = (ws + timedelta(days=k) if ws else None,\n"
       "                            wd + timedelta(days=k) if wd else None)")],
     "test_TC_5274_every_cascaded_date_is_a_weekday",
     "tests/test_working_days.py"),
    ("LLR-5123.5", Path("taskboard/models.py"),
     [("    plan = Plan(mode)\n"
       "    ns, nd = (s + timedelta(days=start_delta) if s else None,\n"
       "              d + timedelta(days=due_delta) if d else None)\n"
       "    plan.moved[task_id] = (ns, nd)\n"
       "    plan.shift[task_id] = due_delta\n"
       "    # the moved task's own working-day move, in its own calendar (R-E3-7): its\n"
       "    # old->new due, or its old->new start when only the start moved.\n"
       "    cal = task_calendar(board, t)",
       "    plan = Plan(mode)\n"
       "    cal = task_calendar(board, t)\n"
       "    ns, nd = (add_workdays(s, start_delta, cal) if s else None,\n"
       "              add_workdays(d, due_delta, cal) if d else None)\n"
       "    plan.moved[task_id] = (ns, nd)\n"
       "    plan.shift[task_id] = due_delta\n"
       "    # the moved task's own working-day move, in its own calendar (R-E3-7): its\n"
       "    # old->new due, or its old->new start when only the start moved.")],
     "test_TC_5275_the_dialog_stores_typed_dates_and_moves_dependents",
     "tests/test_working_days.py"),

    # -- HLR-5124: the plan-finish gap (taskboard/views.py, plan_finish_text) -
    ("LLR-5124.1", Path("taskboard/views.py"),
     [("    n = workdays_between(last_workday_on_or_before(end, cal),\n"
       "                         last_workday_on_or_before(due, cal), cal)\n"
       "    if n > 0:\n"
       "        return f\"{text} · {n} wd spare\"\n"
       "    if n < 0:\n"
       "        return f\"{text} · ▲{-n} wd over\"\n"
       "    return text + \" · on the due\"",
       "    n = (due - end).days\n"
       "    if n > 0:\n"
       "        return f\"{text} · {n}d spare\"\n"
       "    if n < 0:\n"
       "        return f\"{text} · ▲{-n}d over\"\n"
       "    return text + \" · on the due\"")],
     "test_TC_5281_the_gap_counts_working_days",
     "tests/test_working_days.py"),
    ("LLR-5124.2", Path("taskboard/views.py"),
     [("    if n > 0:\n"
       "        return f\"{text} · {n} wd spare\"\n"
       "    if n < 0:\n"
       "        return f\"{text} · ▲{-n} wd over\"",
       "    if n > 0:\n"
       "        return f\"{text} · {n}d spare\"\n"
       "    if n < 0:\n"
       "        return f\"{text} · ▲{-n}d over\"")],
     "test_TC_5282_the_three_surfaces_write_wd_never_d",
     "tests/test_working_days.py"),

    # -- HLR-5125: the move message (models over / app toast) -----------------
    ("LLR-5125.1", Path("taskboard/models.py"),
     [("                amt = workdays_between(last_workday_on_or_before(pdue, pcal),\n"
       "                                       last_workday_on_or_before(nd, pcal), pcal)",
       "                amt = (nd - pdue).days")],
     "test_TC_5291_the_past_due_amount_counts_working_days",
     "tests/test_working_days.py"),
    ("LLR-5125.2", Path("taskboard/app.py"),
     [("                segs.append(f\"{pn} +{over} wd past ◆\")",
       "                segs.append(f\"{pn} +{over}d past ◆\")")],
     "test_TC_5292_the_message_writes_N_wd_past_diamond",
     "tests/test_working_days_app.py"),
    ("LLR-5125.3", Path("taskboard/app.py"),
     [("({plan.lead_wd:+d} wd)",
       "({plan.shift[task.id]:+d}d)")],
     "test_TC_5293_the_shift_amounts_read_working_days",
     "tests/test_working_days_app.py"),

    # -- HLR-5126: the notice (taskboard/app.py, _announce_working_days) ------
    ("LLR-5126.1", Path("taskboard/app.py"),
     [("        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}\n"
       "        self.notify(\"This board now counts working days (Mon–Fri)\",\n"
       "                    title=\"Calendar\", severity=\"information\", markup=False)",
       "        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}")],
     "test_TC_5301_a_board_without_calendar_shows_the_notice_once",
     "tests/test_working_days_app.py"),
    ("LLR-5126.2", Path("taskboard/app.py"),
     [("        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}\n"
       "        self.notify(\"This board now counts working days (Mon–Fri)\",\n"
       "                    title=\"Calendar\", severity=\"information\", markup=False)",
       "        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}\n"
       "        self.board.save()\n"
       "        self.notify(\"This board now counts working days (Mon–Fri)\",\n"
       "                    title=\"Calendar\", severity=\"information\", markup=False)")],
     "test_TC_5302_the_notice_sets_the_setting_in_memory_only",
     "tests/test_working_days_app.py"),
    ("LLR-5126.3", Path("taskboard/app.py"),
     [("        if \"calendar\" in self.board.settings:\n"
       "            return\n"
       "        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}",
       "        self.board.settings[\"calendar\"] = {\"weekend\": [5, 6]}")],
     "test_TC_5303_a_reopened_board_shows_no_notice",
     "tests/test_working_days_app.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, product, replacements, _k, _tf in MUTANTS:
        text = (REPO / product).read_text(encoding="utf-8")
        for old, _new in replacements:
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
    examples = Path(".dev-flow") / "2026-12-10-batch-01" / "incB3" / "examples"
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
    products = {p for _, p, _r, _k, _tf in MUTANTS}
    pristine = {p: (TREE / p).read_text(encoding="utf-8") for p in products}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E4 "
             "negative controls", ""]
    for name, product, replacements, k, testfile in MUTANTS:
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source = TREE / product
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
            source.write_text(pristine[product], encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        source.write_text(pristine[product], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
