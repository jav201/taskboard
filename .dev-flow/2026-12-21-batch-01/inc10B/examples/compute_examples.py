"""Compute concrete expected values for inc10B (batch 2026-12-21-batch-01).

All dates, working-day counts, integer half-up medians, RETRO strings,
strip resolve echoes, and two-board lens calendar divergences are computed
directly from the live `taskboard.dates`, `taskboard.models`, `taskboard.plan`,
and `taskboard.entries` modules — never typed by hand.
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))

from taskboard import dates, entries, models, plan  # noqa: E402


def _cal(countries=None, add=(), drop=(), year=2026):
    if countries is None:
        countries = ("MX", "US")
    else:
        countries = tuple(countries)
    add_d = tuple(date.fromisoformat(x) for x in add)
    drop_d = tuple(date.fromisoformat(x) for x in drop)
    return dates.Calendar(
        holidays=models._board_holidays(countries, add_d, drop_d, year)
    )


def _wd(a: str, b: str, cal: dates.Calendar) -> int:
    da, db = date.fromisoformat(a), date.fromisoformat(b)
    got = models._workdays_between(da, db, cal)
    ref = dates.workdays_between(da, db, cal)
    assert got == ref, (a, b, got, ref)
    return got


def main() -> None:
    # Calendars pinned to year 2026
    cal_default = _cal(("MX", "US"), (), (), 2026)
    cal_none = _cal((), (), (), 2026)
    cal_open_hol = _cal((), ("2026-12-16",), (), 2026)       # open board off Wed Dec 16
    cal_foreign_hol = _cal((), ("2026-12-14", "2026-12-15"), (), 2026)  # foreign off Mon-Tue Dec 14-15
    cal_flow_hol = _cal((), ("2026-08-05",), (), 2026)       # custom holiday in FLOW fixture week

    today_g3 = "2026-12-17"   # Thu Dec 17 (incG2 / incG3 TODAY)
    today_r0b = "2026-12-21"  # Mon Dec 21 (incR0b stage TODAY)

    # 1. OPEN ROADBLOCKS open age (B9-2, LLR-6010.1 / .2)
    open_age_cases = [
        ("e4_g3", "2026-12-09", today_g3, "default", cal_default),
        ("e6_g3", "2026-12-15", today_g3, "default", cal_default),
        ("o_e2_g3", "2026-12-11", today_g3, "default", cal_default),
        ("e4_r0b", "2026-12-09", today_r0b, "default", cal_default),
        ("e6_r0b", "2026-12-15", today_r0b, "default", cal_default),
        ("o_e2_r0b", "2026-12-11", today_r0b, "default", cal_default),
        ("same_day", "2026-12-17", today_g3, "default", cal_default),
        ("weekend_only", "2026-12-12", "2026-12-13", "none", cal_none),
        ("across_custom_holiday", "2026-12-14", today_g3, "open_hol", cal_open_hol),
        ("future_clamped", "2026-12-22", today_g3, "default", cal_default),
    ]
    open_age = {}
    for key, opened, tod, cal_name, cal in open_age_cases:
        d_open, d_tod = date.fromisoformat(opened), date.fromisoformat(tod)
        cal_days = max(0, (d_tod - d_open).days)
        wd_days = max(0, _wd(opened, tod, cal))
        label = f"since {entries.day_label(d_open)} · {wd_days}wd"
        open_age[key] = {
            "opened": opened,
            "today": tod,
            "calendar": cal_name,
            "calendar_days": cal_days,
            "wd": wd_days,
            "since_text": label,
            "since_cells": len(label),
        }

    # 2. Strip resolve echo (B9-2, LLR-6011.1 / .2)
    resolve_cases = {
        "e6_g2_default": {
            "opened": "2026-12-15",
            "today": today_g3,
            "calendar": "default",
            "wd": max(0, _wd("2026-12-15", today_g3, cal_default)),
            "calendar_days": (date.fromisoformat(today_g3) - date.fromisoformat("2026-12-15")).days,
            "text": "Ambiente de QA caído",
        },
        "e4_across_weekend": {
            "opened": "2026-12-09",
            "today": today_g3,
            "calendar": "default",
            "wd": max(0, _wd("2026-12-09", today_g3, cal_default)),
            "calendar_days": (date.fromisoformat(today_g3) - date.fromisoformat("2026-12-09")).days,
            "text": "El proveedor no entrega la API de pagos",
        },
        "with_holiday": {
            "opened": "2026-12-14",
            "today": today_g3,
            "calendar": "open_hol",
            "wd": max(0, _wd("2026-12-14", today_g3, cal_open_hol)),
            "calendar_days": (date.fromisoformat(today_g3) - date.fromisoformat("2026-12-14")).days,
            "text": "API blocked",
        },
        "future_opened": {
            "opened": "2026-12-22",
            "today": today_g3,
            "calendar": "default",
            "wd": 0,
            "calendar_days": 0,
            "text": "Future block",
        },
    }
    for k, rec in resolve_cases.items():
        rec["prefix"] = f"resolves «{rec['text']}» · open {rec['wd']} wd"

    # 3. RETRO facts, rows, and THREAD longest-held (B9-2, LLR-6012.1 / .2 / .3)
    # incG3 Campaña Q4 roadblocks + Producción slip on default MX+US calendar
    q4_blocks = [
        ("c-e2", "El estudio de video cambia de director", "carla", "2026-10-22", "2026-10-27"),
        ("c-e4", "La imprenta se retrasa 5 días", "carla", "2026-10-28", "2026-11-04"),
        ("c-e7", "Meta rechaza 2 anuncios", "carla", "2026-11-12", "2026-11-13"),
    ]
    q4_rows = []
    for eid, text, owner, op, res in q4_blocks:
        wd = max(0, _wd(op, res, cal_default))
        cd = (date.fromisoformat(res) - date.fromisoformat(op)).days
        mid = f"{entries.mon_d(date.fromisoformat(op))} → {entries.mon_d(date.fromisoformat(res))} · held {wd}wd"
        q4_rows.append({
            "id": eid,
            "text": text,
            "owner": owner,
            "opened": op,
            "resolved": res,
            "calendar_days": cd,
            "wd": wd,
            "mid": mid,
            "mid_cells": len(mid),
        })
    q4_total_wd = sum(r["wd"] for r in q4_rows)
    q4_longest = max(q4_rows, key=lambda r: r["wd"])
    q4_slip_wd = _wd("2026-11-06", "2026-11-10", cal_default)
    q4_facts = [
        f"{len(q4_rows)} roadblocks · {q4_total_wd} wd blocked in total",
        f"longest: «{q4_longest['text']}» · {q4_longest['wd']}wd · @{q4_longest['owner']}",
        f"Producción ended Nov 10, {q4_slip_wd} wd after its plan (Nov 6)",
        "Lección: pedir prueba de color a la imprenta antes de aprobar",
    ]
    # Weekend-only stage slip: plan end Fri Nov 6, closed Sun Nov 8 -> 0 wd -> no late line
    weekend_slip = {
        "plan_end": "2026-11-06",
        "closed": "2026-11-08",
        "calendar_days": 2,
        "wd": _wd("2026-11-06", "2026-11-08", cal_default),
        "emits_late_line": False,
    }
    # THREAD longest-held divergence:
    # Block A: Fri Dec 11 -> Mon Dec 14 = 3 calendar days, 1 wd (no holidays)
    # Block B: Mon Dec 14 -> Wed Dec 16 = 2 calendar days, 2 wd (no holidays)
    # Under calendar days A wins (3 > 2); under working days B wins (2 > 1)!
    thread_pick = {
        "calendar": "none",
        "block_a": {
            "id": "rb-weekend",
            "text": "Weekend span block",
            "opened": "2026-12-11",
            "resolved": "2026-12-14",
            "calendar_days": 3,
            "wd": _wd("2026-12-11", "2026-12-14", cal_none),
        },
        "block_b": {
            "id": "rb-workweek",
            "text": "Workweek span block",
            "opened": "2026-12-14",
            "resolved": "2026-12-16",
            "calendar_days": 2,
            "wd": _wd("2026-12-14", "2026-12-16", cal_none),
        },
        "winner_by_wd": "rb-workweek",
        "winner_by_calendar": "rb-weekend",
    }

    # 4. FLOW cycle times (B9-1, LLR-6013.1 / .2 / .3)
    # (a) Existing test_flow_view.py fixture on default calendar
    flow_shipped_intervals = {
        "Backlog": [
            ("2026-08-01", "2026-08-03"),  # Sat -> Mon = 1 wd (2 cal)
            ("2026-08-02", "2026-08-04"),  # Sun -> Tue = 2 wd (2 cal)
            ("2026-08-10", "2026-08-12"),  # Mon -> Wed = 2 wd (2 cal)
        ],
        "Doing": [
            ("2026-08-03", "2026-08-06"),  # Mon -> Thu = 3 wd (3 cal)
            ("2026-08-04", "2026-08-07"),  # Tue -> Fri = 3 wd (3 cal)
        ],
    }
    flow_shipped = {}
    for phase, pairs in flow_shipped_intervals.items():
        wds = [_wd(a, b, cal_default) for a, b in pairs]
        med = plan._median(wds)
        flow_shipped[phase] = {"wds": wds, "median": med, "label": f"{med}wd"}

    # (b) Even-count half-up median + weekend + board holiday divergence
    # Backlog: [Fri Aug 7 -> Mon Aug 10 (1wd, 3cal), Mon Aug 3 -> Wed Aug 5 (2wd default / 1wd with Aug 5 holiday)]
    # Doing:   [Mon Aug 3 -> Tue Aug 4 (1wd), Mon Aug 3 -> Fri Aug 7 (4wd default / 3wd with Aug 5 holiday)]
    #   default: [1, 4] -> plan._median([1, 4]) = 3 (old float: 2.5d)
    #   with Aug 5 holiday: [1, 3] -> plan._median([1, 3]) = 2
    flow_div_intervals = {
        "Backlog": [
            ("2026-08-07", "2026-08-10"),  # Fri -> Mon = 1 wd (3 cal)
            ("2026-08-03", "2026-08-05"),  # Mon -> Wed = 2 wd default, 1 wd with Aug 5 hol
        ],
        "Doing": [
            ("2026-08-03", "2026-08-04"),  # Mon -> Tue = 1 wd
            ("2026-08-03", "2026-08-07"),  # Mon -> Fri = 4 wd default, 3 wd with Aug 5 hol
        ],
    }
    flow_divergence = {}
    for label_cal, cal in (("default", cal_default), ("holiday_aug_05", cal_flow_hol)):
        by_phase = {}
        for phase, pairs in flow_div_intervals.items():
            wds = [_wd(a, b, cal) for a, b in pairs]
            med = plan._median(wds)
            by_phase[phase] = {"wds": wds, "median": med, "label": f"{med}wd"}
        flow_divergence[label_cal] = by_phase

    # (c) Edge cases: weekend-only 0wd, reversed skipped, extreme date edges
    flow_edges = {
        "weekend_only_wd": _wd("2026-08-07", "2026-08-08", cal_none),
        "same_day_wd": _wd("2026-08-10", "2026-08-10", cal_none),
        "edge_min_to_2026_wd": models._workdays_between(
            date(1, 1, 1), date(2026, 12, 15), cal_default
        ),
        "edge_2026_to_max_wd": models._workdays_between(
            date(2026, 12, 10), date(9999, 12, 31), cal_default
        ),
        "legend_swatch": "3wd",
        "legend_meaning": "median working days in phase (closed)",
        "legend_meaning_cells": len("median working days in phase (closed)"),
    }

    # 5. Lens per-origin board calendar divergence (B9-3, LLR-6014.1 / .2)
    # Open board (dev): holiday on Wed Dec 16 (countries=[])
    # Foreign board (ops): holidays on Mon Dec 14 & Tue Dec 15 (countries=[])
    # Today: Thu Dec 17
    # Both boards have a roadblock opened Fri Dec 11, next Fri Dec 11 (or next Mon Dec 14):
    # - Opened Fri Dec 11 -> Thu Dec 17:
    #   - on open board (Dec 16 off): Mon 14, Tue 15, Thu 17 = 3 wd
    #   - on foreign board (Dec 14, 15 off): Wed 16, Thu 17 = 2 wd
    #   - on plain no-holiday cal: 4 wd
    # - Missed follow-up next = Fri Dec 11 -> Thu Dec 17:
    #   - same: open board = 3 wd silent, foreign board = 2 wd silent
    # - Missed follow-up next = Sun Dec 13 -> Thu Dec 17:
    #   - open board (Dec 16 off): Mon 14, Tue 15, Thu 17 = 3 wd silent
    #   - foreign board (Dec 14, 15 off): Wed 16, Thu 17 = 2 wd silent
    lens_div = {
        "today": today_g3,
        "open_board_holidays": ["2026-12-16"],
        "foreign_board_holidays": ["2026-12-14", "2026-12-15"],
        "opened": "2026-12-11",
        "missed_next": "2026-12-13",
        "open_project_open_wd": _wd("2026-12-11", today_g3, cal_open_hol),
        "open_project_silent_wd": _wd("2026-12-13", today_g3, cal_open_hol),
        "foreign_project_open_wd": _wd("2026-12-11", today_g3, cal_foreign_hol),
        "foreign_project_silent_wd": _wd("2026-12-13", today_g3, cal_foreign_hol),
        "foreign_if_buggy_open_cal_open_wd": _wd("2026-12-11", today_g3, cal_open_hol),
        "foreign_if_buggy_open_cal_silent_wd": _wd("2026-12-13", today_g3, cal_open_hol),
    }

    # 6. Shared constants & cleanups (I-10-1, I-10-3, B9-5, E5-B9-5)
    internals = {
        "milestone_class_suffix": " · a milestone class",
        "default_calendar_countries": ["MX", "US"],
        "default_calendar_holiday_count_2026": len(cal_default.holidays),
        "origin_fields": ["board_id", "board_name", "board_colour", "own", "original_id"],
    }

    out = {
        "open_age": open_age,
        "resolve_echo": resolve_cases,
        "retro": {
            "q4_rows": q4_rows,
            "q4_total_wd": q4_total_wd,
            "q4_longest_id": q4_longest["id"],
            "q4_longest_wd": q4_longest["wd"],
            "q4_slip_wd": q4_slip_wd,
            "q4_facts": q4_facts,
            "weekend_slip": weekend_slip,
            "thread_pick": thread_pick,
        },
        "flow": {
            "shipped_fixture": flow_shipped,
            "divergence": flow_divergence,
            "edges": flow_edges,
        },
        "lens_calendar": lens_div,
        "internals": internals,
    }
    target = HERE / "examples.json"
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {target} ({len(json.dumps(out))} bytes)")


if __name__ == "__main__":
    main()
