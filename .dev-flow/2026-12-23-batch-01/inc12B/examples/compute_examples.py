"""Compute committed expected examples for Batch 12 inc12B against live base (43e440c)."""
from __future__ import annotations

import inspect
import json
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
for p in (str(REPO), str(REPO / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import postmortem_fixture as pm_fx  # noqa: E402
from taskboard import dates, entries, plan_view, postmortem  # noqa: E402
from taskboard.app import CaptureView  # noqa: E402

TODAY = date(2026, 12, 23)
OUT = Path(__file__).resolve().parent / "examples.json"


class _CountingList(list):
    """List wrapper counting iteration passes and yielded elements."""

    def __init__(self, items):
        super().__init__(items)
        self.passes = 0
        self.yielded = 0

    def __iter__(self):
        self.passes += 1
        for item in super().__iter__():
            self.yielded += 1
            yield item


def _compute_capture_flush() -> dict:
    changed_src = inspect.getsource(CaptureView.on_text_area_changed)
    flush_src = inspect.getsource(CaptureView._flush)
    return {
        "debounce_seconds": 1.0 if "set_timer(1.0, self._idle)" in changed_src else None,
        "flush_cancels_timer_before": "_timer" in flush_src,
        "expected_events_capture_guard_first": [["flush", True], ["push", "ConfirmModal"]],
        "expected_events_capture_armed": [["flush", False], ["push", "ConfirmModal"]],
    }


def _compute_report_cli() -> dict:
    report_cli_src = (REPO / "tests" / "test_report_cli.py").read_text(encoding="utf-8")
    return {
        "has_frozen_today_before": "TODAY = date.today().isoformat()" in report_cli_src,
        "today_ref_count_before": len(re.findall(r"\bTODAY\b", report_cli_src)),
        "rollover_cases": {
            "same_day": {
                "before": "2026-12-23",
                "after": "2026-12-23",
                "names": ["workspace-2026-12-23.html", "deck-2026-12-23.html"],
                "expected": "2026-12-23",
            },
            "rollover_next": {
                "before": "2026-12-22",
                "after": "2026-12-23",
                "names": ["workspace-2026-12-23.html", "deck-2026-12-23.html"],
                "expected": "2026-12-23",
            },
            "rollover_prev": {
                "before": "2026-12-22",
                "after": "2026-12-23",
                "names": ["workspace-2026-12-22.html", "deck-2026-12-22.html"],
                "expected": "2026-12-22",
            },
            "reject_out_of_bracket": {
                "before": "2026-12-22",
                "after": "2026-12-23",
                "names": ["workspace-2026-12-21.html", "deck-2026-12-21.html"],
            },
            "reject_mixed_dates": {
                "before": "2026-12-22",
                "after": "2026-12-23",
                "names": ["workspace-2026-12-22.html", "deck-2026-12-23.html"],
            },
            "reject_no_dated_files": {
                "before": "2026-12-23",
                "after": "2026-12-23",
                "names": ["notes.txt"],
            },
        },
    }


def _compute_plan_view_burst() -> dict:
    p2_path = REPO / ".dev-flow" / "2026-12-18-batch-01" / "incP2" / "examples" / "examples.json"
    p2 = json.loads(p2_path.read_text(encoding="utf-8"))
    burst = p2["scenarios"]["burst"]
    burst_keys = burst["keys"]
    return {
        "idle_ms": plan_view.IDLE_MS,
        "idle_seconds": plan_view.IDLE_MS / 1000,
        "burst_keys": burst_keys,
        "burst_key_count": len(burst_keys),
        "expected_stopped_timers": len(burst_keys) - 1,
        "expected_recomputes": burst["recomputes"],
        "final_chip": burst["final_chip"],
        "simulated_stall_seconds": 0.15,
    }


def _compute_milestone_resize() -> dict:
    src = (REPO / "tests" / "test_milestone_row_at.py").read_text(encoding="utf-8")
    start = src.index("async def board_frame(")
    end = src.index("\n# ", start)
    fn_src = src[start:end]
    i_resize = fn_src.index("resize_terminal")
    i_refresh = fn_src.index("refresh_view")
    between = fn_src[i_resize:i_refresh]
    return {
        "folding_size": [118, 12],
        "rest_size": [80, 24],
        "pause_before_refresh_before": "pilot.pause()" in between,
    }


def _compute_postmortem_op_counts() -> dict:
    orig_wb = dates.workdays_between
    orig_iw = dates.Calendar.is_workday
    orig_days_call = postmortem.Days.__call__
    wb_calls = 0
    iw_calls = 0
    days_calls = 0

    def spy_wb(*a, **kw):
        nonlocal wb_calls
        wb_calls += 1
        return orig_wb(*a, **kw)

    def spy_iw(self, d):
        nonlocal iw_calls
        iw_calls += 1
        return orig_iw(self, d)

    def spy_days(self, value):
        nonlocal days_calls
        days_calls += 1
        return orig_days_call(self, value)

    with tempfile.TemporaryDirectory(prefix="ex12b_") as td:
        load = pm_fx.build_load(Path(td))
        counted = _CountingList(load.records)
        try:
            dates.workdays_between = spy_wb
            dates.Calendar.is_workday = spy_iw
            postmortem.compile_postmortem(load.board, counted, "p-perf", pm_fx.CAL, TODAY)
        finally:
            dates.workdays_between = orig_wb
            dates.Calendar.is_workday = orig_iw

        wide_proj = next(p for p in load.wide.projects if p.id == "p-wide")
        wide_entries_count = len(entries.project_entries(wide_proj))
        try:
            postmortem.Days.__call__ = spy_days
            pm_wide = postmortem.compile_postmortem(
                load.wide, load.records, "p-wide", pm_fx.CAL, TODAY
            )
        finally:
            postmortem.Days.__call__ = orig_days_call

    return {
        "load_records_count": len(load.records),
        "load_workdays_between_calls": wb_calls,
        "load_is_workday_calls": iw_calls,
        "load_record_passes": counted.passes,
        "load_record_yielded": counted.yielded,
        "wide_entries_count": wide_entries_count,
        "wide_weeks_count": len(pm_wide.entries.weeks),
        "wide_days_calls": days_calls,
        "wide_days_calls_cap": max(5000, days_calls * 2),
    }


def main() -> None:
    data = {
        "today": TODAY.isoformat(),
        "capture_flush": _compute_capture_flush(),
        "report_cli": _compute_report_cli(),
        "plan_view_burst": _compute_plan_view_burst(),
        "milestone_resize": _compute_milestone_resize(),
        "postmortem_op_counts": _compute_postmortem_op_counts(),
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
