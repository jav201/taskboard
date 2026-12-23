"""Compute committed expected examples for Batch 12 inc12C against live base (eff9cbc)."""
from __future__ import annotations

import asyncio
import gc
import json
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
for p in (str(REPO), str(REPO / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import plan_fixture as p1_fx  # noqa: E402
import plan_view_fixture as p2_fx  # noqa: E402
import postmortem_view_fixture as pmv_fx  # noqa: E402
import test_plan_view_app as pva  # noqa: E402
from taskboard import dates, history, models, plan, plan_view, postmortem_view  # noqa: E402

TODAY = date(2026, 12, 23)
OUT = Path(__file__).resolve().parent / "examples.json"


def _compute_plan_speed_and_b86() -> dict:
    # B8-6: date.min OverflowError on baseline
    cal = p1_fx.CAL
    b86_error = None
    try:
        plan._blocks([(date.min, date(1, 1, 5), "early")], cal)
    except Exception as exc:
        b86_error = f"{type(exc).__name__}: {exc}"

    # TC-6764 keystroke benchmark on baseline
    p = plan.read_plan(p1_fx.keystroke_text(), p1_fx.TODAY)
    hist = list(plan.finished_stages([(p1_fx.HIST_KEY, "Histórico", p1_fx.hist_board(), cal)]))[:5000]
    held = p1_fx.perf_busy()

    def run_keystroke():
        sizes = [plan.size_of(s, hist, p1_fx.HIST_KEY) for s in p.steps]
        return sizes, plan.schedule(p.steps, sizes, held, cal, p1_fx.TODAY, p.deadline)

    # Count dates.workdays_between + dates.add_workdays during one schedule() call
    wb_calls = 0
    aw_calls = 0
    orig_wb = dates.workdays_between
    orig_aw = dates.add_workdays

    def spy_wb(*a, **kw):
        nonlocal wb_calls
        wb_calls += 1
        return orig_wb(*a, **kw)

    def spy_aw(*a, **kw):
        nonlocal aw_calls
        aw_calls += 1
        return orig_aw(*a, **kw)

    sizes0 = [plan.size_of(s, hist, p1_fx.HIST_KEY) for s in p.steps]
    try:
        dates.workdays_between = spy_wb
        dates.add_workdays = spy_aw
        sc0 = plan.schedule(p.steps, sizes0, held, cal, p1_fx.TODAY, p.deadline)
    finally:
        dates.workdays_between = orig_wb
        dates.add_workdays = orig_aw

    # Measure baseline keystroke best-of-5
    run_keystroke()
    times = []
    gc.collect()
    gc.disable()
    try:
        for _ in range(5):
            t0 = time.perf_counter()
            run_keystroke()
            times.append(time.perf_counter() - t0)
    finally:
        gc.enable()

    return {
        "b86_date_min_error_before": b86_error,
        "b86_expected_block": ["0001-01-01", "0001-01-05", "early"],
        "keystroke_schedule_result": {
            "fits": sc0.fits,
            "short": sc0.short,
            "latest_start": sc0.latest_start.isoformat() if sc0.latest_start else None,
            "first_end": sc0.rows[0].end.isoformat(),
            "finish": max(r.end for r in sc0.rows).isoformat(),
        },
        "schedule_workdays_between_calls_before": wb_calls,
        "schedule_add_workdays_calls_before": aw_calls,
        "schedule_dates_calls_after_expected": 0,
        "keystroke_best_ms_before": round(min(times) * 1000, 2),
        "keystroke_threshold_ms": 50.0,
    }


async def _compute_plan_view_b84_b87() -> dict:
    # Measure B8-4 (board_rows + plan_axis calls on cursor moves) and B8-7 (40x12 wrap)
    orig_axis = plan_view.plan_axis
    orig_board = plan_view.board_rows
    axis_calls = 0
    board_calls = 0

    def spy_axis(*a, **kw):
        nonlocal axis_calls
        axis_calls += 1
        return orig_axis(*a, **kw)

    def spy_board(*a, **kw):
        nonlocal board_calls
        board_calls += 1
        return orig_board(*a, **kw)

    try:
        plan_view.plan_axis = spy_axis
        plan_view.board_rows = spy_board
        with tempfile.TemporaryDirectory(prefix="ex12c_pv_") as td:
            app = p2_fx.make_app(p2_fx.build(Path(td) / "round"))
            async with app.run_test(size=(118, 30), notifications=True) as pilot:
                await pva._open(pilot, app, p2_fx.TEXT)
                axis_calls = 0
                board_calls = 0
                for _ in range(4):
                    await pilot.press("up")
                    await p2_fx.settle(pilot)
                cursor_axis_before = axis_calls
                cursor_board_before = board_calls
    finally:
        plan_view.plan_axis = orig_axis
        plan_view.board_rows = orig_board

    with tempfile.TemporaryDirectory(prefix="ex12c_40_") as td:
        app = p2_fx.make_app(p2_fx.build(Path(td) / "round"))
        async with app.run_test(size=(40, 12), notifications=True) as pilot:
            await pva._open(pilot, app, p2_fx.TEXT)
            rows_40 = p2_fx.lines(app)
            bars_w = app.screen.query_one("#pv-bars")
            text_wrap_before = str(bars_w.styles.text_wrap)
            # Row 5 is line 1 (Diseño), Row 6 is line 2 (- Mockups)
            row6_has_task_before = "task" in rows_40[6]

    w40 = plan_view.plan_widths(40)
    w60 = plan_view.plan_widths(60)
    w80 = plan_view.plan_widths(80)
    return {
        "cursor_4_moves_axis_calls_before": cursor_axis_before,
        "cursor_4_moves_board_rows_calls_before": cursor_board_before,
        "cursor_4_moves_axis_calls_after_expected": 0,
        "cursor_4_moves_board_rows_calls_after_expected": 0,
        "bars_text_wrap_before": text_wrap_before,
        "row6_mockups_has_task_chip_at_40x12_before": row6_has_task_before,
        "widths_40": {"field": w40.field, "bars": w40.bars, "clipped_bars_w": max(0, 40 - w40.field)},
        "widths_60": {"field": w60.field, "bars": w60.bars, "clipped_bars_w": max(0, 60 - w60.field)},
        "widths_80": {"field": w80.field, "bars": w80.bars, "clipped_bars_w": max(0, 80 - w80.field)},
    }


def _compute_postmortem_b98() -> dict:
    orig_read = history.read
    read_calls = 0

    def spy_read(*a, **kw):
        nonlocal read_calls
        read_calls += 1
        return orig_read(*a, **kw)

    with tempfile.TemporaryDirectory(prefix="ex12c_pm_") as td:
        built = pmv_fx.build(Path(td) / "round")
        board = models.Board.load(built.open)
        try:
            history.read = spy_read
            postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
            postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
            reads_on_two_opens_before = read_calls
        finally:
            history.read = orig_read

    return {
        "has_history_cache_before": hasattr(postmortem_view, "_HISTORY_CACHE"),
        "reads_on_two_unchanged_opens_before": reads_on_two_opens_before,
        "reads_on_two_unchanged_opens_after_expected": 1,
        "reads_after_append_after_expected": 2,
        "cache_max_entries": 16,
    }


def main() -> None:
    data = {
        "today": TODAY.isoformat(),
        "plan_engine": _compute_plan_speed_and_b86(),
        "plan_view": asyncio.run(_compute_plan_view_b84_b87()),
        "postmortem_cache": _compute_postmortem_b98(),
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
