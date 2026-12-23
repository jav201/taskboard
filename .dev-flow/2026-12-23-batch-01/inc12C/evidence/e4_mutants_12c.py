"""Mutant battery for Batch 12 inc12C (plan.py, plan_view.py, postmortem_view.py).

Each mutant injects one targeted regression for one inc12C LLR negative control with strict
backup/restore inside try/finally so the working tree stays clean.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
PLAN = ROOT / "taskboard/plan.py"
PLAN_VIEW = ROOT / "taskboard/plan_view.py"
PM_VIEW = ROOT / "taskboard/postmortem_view.py"
TEST = "tests/test_batch12_inc12c.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6220.1-subclass-bypass",
        PLAN,
        "    if type(cal) is not Calendar:\n        return None",
        "    if False:\n        return None",
        "test_tc_8060_workday_table_matches_custom_calendar_and_subclass",
    ),
    (
        "M02-LLR-6220.2-disable-table",
        PLAN,
        "    wd = _make_table(steps, sizes, busy, cal, today, deadline)",
        "    wd = None",
        "test_tc_8061_schedule_keystroke_zero_dates_calls_and_fast",
    ),
    (
        "M03-LLR-6221.1-date-min-blocks",
        PLAN,
        "    return d if cal.is_workday(d) else dates.first_workday_after(d, cal)",
        "    return dates.first_workday_after(d - _ONE, cal)",
        "test_tc_8062_blocks_and_schedule_handle_date_min_solo_slot",
    ),
    (
        "M04-LLR-6221.2-window-min",
        PLAN,
        "        if d == date.min:\n            break\n        d -= _ONE",
        "        d -= _ONE",
        "test_tc_8063_window_schedule_and_real_days_handle_date_min_max",
    ),
    (
        "M05-LLR-6221.2-real-days-max",
        PLAN,
        "        if d == date.max:\n            break\n        d += _ONE",
        "        d += _ONE",
        "test_tc_8063_window_schedule_and_real_days_handle_date_min_max",
    ),
    (
        "M06-LLR-6222.1-disable-cache",
        PLAN_VIEW,
        '        cached = self._frame_cache.get("entry")',
        "        cached = None",
        "test_tc_8064_plan_view_cursor_moves_skip_axis_and_board_rows",
    ),
    (
        "M07-LLR-6222.2-stale-cursor-bar",
        PLAN_VIEW,
        "                bk = (ln, is_cur)",
        "                bk = (ln, False)",
        "test_tc_8065_plan_view_cached_frame_matches_uncached_plain_and_spans",
    ),
    (
        "M08-LLR-6223.1-bars-wrap-css",
        PLAN_VIEW,
        "    PlanView #pv-bars { width: 1fr; height: 10; text-wrap: nowrap; text-overflow: clip; }",
        "    PlanView #pv-bars { width: 1fr; height: 10; }",
        "test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16",
    ),
    (
        "M09-LLR-6223.1-no-bars-crop",
        PLAN_VIEW,
        "            bars_w = min(widths.bars, max(0, w - widths.field))",
        "            bars_w = widths.bars",
        "test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16",
    ),
    (
        "M10-LLR-6224.1-disable-pm-cache",
        PM_VIEW,
        "    if hit is not None and hit[:3] == stat_sig:",
        "    if False:",
        "test_tc_8068_postmortem_compile_for_caches_unchanged_history",
    ),
    (
        "M11-LLR-6224.1-no-copy-list",
        PM_VIEW,
        "        records, skipped = list(hit[3]), hit[4]",
        "        records, skipped = hit[3], hit[4]",
        "test_tc_8068_postmortem_compile_for_caches_unchanged_history",
    ),
    (
        "M12-LLR-6224.2-ignore-stat-sig",
        PM_VIEW,
        "    if hit is not None and hit[:3] == stat_sig:",
        "    if hit is not None:",
        "test_tc_8069_postmortem_cache_invalidates_on_edit_delete_or_swap",
    ),
]


def run() -> int:
    rows = []
    killed = survived = 0
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for mid, fpath, old, new, kexpr in MUTANTS:
        orig = fpath.read_text(encoding="utf-8")
        assert orig.count(old) == 1, f"{mid}: anchor count {orig.count(old)} in {fpath.name}"
        try:
            fpath.write_text(orig.replace(old, new, 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="mut12c-") as h:
                env["HOME"] = h
                r = subprocess.run(
                    [str(PY), "-m", "pytest", TEST, "-k", kexpr, "-q", "--tb=no"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=90,
                )
        finally:
            fpath.write_text(orig, encoding="utf-8")
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        killed += status == "KILLED"
        survived += status == "SURVIVED"
        summary = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        rows.append((mid, fpath.name, kexpr, status, summary))
        print(f"{mid:34s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc12C (batch 2026-12-23-batch-01)",
        "",
        f"**Result: {killed}/{len(MUTANTS)} killed, {survived} survived.**",
        "",
        "| Mutant | File | Killer test | Status | Summary |",
        "|---|---|---|---|---|",
    ]
    for mid, fn, kexpr, st, summ in rows:
        md.append(f"| `{mid}` | `{fn}` | `{kexpr}` | **{st}** | `{summ}` |")
    out = Path(__file__).resolve().parent / "e4-mutants.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"TOTAL: {killed}/{len(MUTANTS)} killed")
    return 1 if survived else 0


if __name__ == "__main__":
    raise SystemExit(run())
