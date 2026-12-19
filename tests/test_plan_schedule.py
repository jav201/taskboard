"""incP1 — the layout, solo slots, the deadline and the records: `plan.busy_solo`,
`plan.schedule` and `plan.plan_records` at layer 0, the engine's purity seams and its timed
bound cases.

Batch 2026-12-18-batch-01 · US-5804, US-5806, US-5807 · HLR-5824..HLR-5827, HLR-5829 ·
LLR-5824.1-.6, LLR-5825.1-.6, LLR-5826.1-.6, LLR-5827.1-.4, LLR-5829.1-.2 ·
AT-5824..AT-5827, AT-5829 · TC-6737..TC-6757, TC-6763, TC-6764, TC-6770.

Why it matters: this is the answer the owner reads — when each stage runs, how long QA waits
behind another project's QA, whether the plan fits the deadline, and if not how many working
days are missing and when it should have started. A plan that starts tomorrow when today is a
working day, counts calendar days, lets two solo stages overlap, keeps the forward layout when the
plan fits, raises on a teammate's hand-edited stage at the edge of the date range, or takes a
second per keystroke would each be wrong in front of him. The records `ctrl+s` will add must be
the stored dicts the loader keeps, or the stages vanish on save.

Every expected date, wait, label, size, flag and record is read from
`incP1/examples/examples.json`. `taskboard.plan` does not exist on the base tree: each test
reaches it inside its body, so every node fails RED there on its own.
"""
from __future__ import annotations

import builtins
import io
import os
import pathlib
import re
import subprocess
import sys
from datetime import date, datetime, timedelta

import pytest

import plan_fixture as fx
from plan_fixture import (CAL, DEV_KEY, EX, HIST_KEY, PHASE, PLAN_PROJECT, TODAY,
                          assert_within, board, busy, busy_edge_projects, busy_json, day,
                          dev_board, iso, lay, lay_case, owner_route, owner_schedule, plan,
                          read, records_json, round_boards, sched_json, sched_want, size_json,
                          timed)
from taskboard import dates, models

SCHED = EX["schedule"]
DEADLINE = EX["deadline"]
BUSY = EX["busy_solo"]
REC = EX["records"]
PERF = EX["performance"]
OWNER_MAR26 = EX["grammar"]["owner_by_mar26"]["text"]
OWNER_FEB26 = EX["grammar"]["owner_by_feb26"]["text"]


def _row(example: dict, name: str) -> dict:
    rows = [r for r in example["rows"] if r["name"] == name]
    assert len(rows) == 1, name
    return rows[0]


def _got_row(sc, name: str) -> dict:
    rows = [r for r in sched_json(sc)["rows"] if r["name"] == name]
    assert len(rows) == 1, name
    return rows[0]


def _busy_edge_board():
    return board(busy_edge_projects())


def _stage_name(sid: str) -> str:
    return next(s["name"] for p in busy_edge_projects() for s in p["stages"] if s["id"] == sid)


# =========================================================================== #
# AT-5824 .. AT-5827 — the owner's plan through the whole engine
# =========================================================================== #
def test_at_5824_the_owners_plan_with_no_deadline():
    """AT-5824 (HLR-5824, LLR-5824.1-.6): the owner's text, sized by the ladder over the round's
    boards, against the round's `busy_solo`, MX calendar → `schedule.owner` (2026-12-18 to
    2027-03-09, no fit reported). NC: the plan started on the first working day after TODAY
    (2026-12-21)."""
    *_rest, sc = owner_route(EX["grammar"]["owner"]["text"])
    assert sched_json(sc) == sched_want(SCHED["owner"])


def test_at_5825_qa_waits_for_its_slot():
    """AT-5825 (HLR-5825, LLR-5825.1-.6): in AT-5824's result `QA` waits 3 working days behind
    `App móvil · QA`; `busy_solo` of the round's `Desarrollo` board for `p-globex` →
    `busy_solo.round`; of the edge board → `busy_solo.edge`, raising nothing. NC: the plan's own
    solo steps ignored."""
    _p, _fin, _sizes, held, sc = owner_route(EX["grammar"]["owner"]["text"])
    assert busy_json(held) == BUSY["round"]
    assert _got_row(sc, "QA") == _row(SCHED["owner"], "QA")
    assert _got_row(sc, "QA")["wait"] > 0
    edge = plan("busy_solo")(_busy_edge_board(), fx.BUSY_EDGE_PLAN, TODAY)
    assert busy_json(edge) == BUSY["edge"]


def test_at_5826_the_deadline_both_ways():
    """AT-5826 (HLR-5826, LLR-5826.1-.6): plus `by mar 26` → `deadline.owner_mar26` (fits, start
    by 2027-01-12, `owner_mar26_room` 15 working days from today); plus `by feb 26` →
    `deadline.owner_feb26` (7 working days short, it should have started 2026-12-09). NC: the
    forward layout kept when the plan fits (starts 2026-12-18)."""
    *_r, mar = owner_route(OWNER_MAR26)
    assert sched_json(mar) == sched_want(DEADLINE["owner_mar26"])
    assert dates.workdays_between(TODAY, mar.latest_start, CAL) == DEADLINE["owner_mar26_room"]
    *_r, feb = owner_route(OWNER_FEB26)
    assert sched_json(feb) == sched_want(DEADLINE["owner_feb26"])


def test_at_5827_keep_builds_the_records():
    """AT-5827 (HLR-5827, LLR-5827.1-.4): `plan_records(<AT-5826 mar 26 schedule>, "p-globex",
    "Backlog")` → `records.stages` (stored dicts, keys `records.stage_keys`) and `records.tasks`;
    each stage dict returned unchanged by the stage loader. NC: `models.Stage` values returned
    (dropped by the loader on save)."""
    *_r, mar = owner_route(OWNER_MAR26)
    stages, tasks = plan("plan_records")(mar, PLAN_PROJECT, PHASE)
    got = records_json(stages, tasks)
    assert got["stages"] == REC["stages"]
    assert got["stage_keys"] == REC["stage_keys"]
    assert got["tasks"] == REC["tasks"]
    assert all(type(s) is dict for s in stages) is REC["all_dicts"]
    assert all(models.normalise_stage_entry(s) == s for s in stages) is REC["loader_unchanged"]


# =========================================================================== #
# LLR-5824.1 .. .6 — the sequence and alongside (TC-6737..TC-6742)
# =========================================================================== #
def test_tc_6737_the_plan_starts_today_or_the_next_working_day():
    """TC-6737 (LLR-5824.1, `schedule.first_day`): Fri 2026-12-18 → 2026-12-18, Sat 2026-12-19 →
    2026-12-21, Fri 2026-12-25 (a holiday) → 2026-12-28, Thu 2026-12-31 → 2026-12-31: a one-step
    plan starts on the first day. NC: the first working day after TODAY."""
    for row in SCHED["first_day"]:
        sc = lay("QA 1", today=day(row["today"]))
        assert iso(sc.rows[0].start) == row["first_day"], row


def test_tc_6738_a_span_skips_holidays():
    """TC-6738 (LLR-5824.2, `schedule.span_holiday`): `QA 3` from 2026-12-23 ends 2026-12-28 over
    Christmas and the weekend. NC: calendar days (ends 2026-12-25)."""
    assert sched_json(lay_case(SCHED["span_holiday"])) == sched_want(SCHED["span_holiday"])


def test_tc_6738_owner_span_across_christmas():
    """TC-6738 (LLR-5824.2, `schedule.owner`): `Descubrimiento` 9 from 2026-12-18 ends
    2026-12-31."""
    assert _got_row(owner_schedule(), "Descubrimiento") == _row(SCHED["owner"], "Descubrimiento")


def test_tc_6739_a_group_follows_the_latest_end_above():
    """TC-6739 (LLR-5824.3, `schedule.alongside`): `D` starts 2026-12-30, the working day after
    `C` (the latest end of its group) ends 2026-12-29. NC: following the group's first step only
    (`D` 2026-12-28)."""
    sc = lay_case(SCHED["alongside"])
    assert _got_row(sc, "D") == _row(SCHED["alongside"], "D")
    assert sched_json(sc) == sched_want(SCHED["alongside"])


def test_tc_6739_owner_sequence():
    """TC-6739 (LLR-5824.3, `schedule.owner`): `Diseño` starts 2027-01-04, after
    `Descubrimiento` ends 2026-12-31 (2027-01-01 a holiday)."""
    assert _got_row(owner_schedule(), "Diseño") == _row(SCHED["owner"], "Diseño")


def test_tc_6740_alongside_starts_with_its_group():
    """TC-6740 (LLR-5824.4, `schedule.alongside`): `B` and `C` start 2026-12-18 with `A`. NC:
    started after the step above (`B` 2026-12-28)."""
    sc = lay_case(SCHED["alongside"])
    for name in ("A", "B", "C"):
        assert _got_row(sc, name) == _row(SCHED["alongside"], name)


def test_tc_6740_owner_alongside():
    """TC-6740 (LLR-5824.4, `schedule.owner`): `Integración con SAP` starts 2027-01-19 with
    `Desarrollo`."""
    sc = owner_schedule()
    for name in ("Desarrollo", "Integración con SAP"):
        assert _got_row(sc, name) == _row(SCHED["owner"], name)


def test_tc_6741_no_deadline_reports_no_fit():
    """TC-6741 (LLR-5824.5, `schedule.owner`): no deadline → laid from the first day, `fits`
    None, `latest_start` None, `short` 0. NC: `fits` False."""
    sc = owner_schedule()
    assert (sc.fits, sc.latest_start, sc.short) == (
        SCHED["owner"]["fits"], SCHED["owner"]["latest_start"], SCHED["owner"]["short"])
    assert sched_json(sc) == sched_want(SCHED["owner"])


def test_tc_6742_no_step_with_a_deadline():
    """TC-6742 (LLR-5824.6, `schedule.no_steps`): `by fri` alone → no row, `fits` None, no
    latest start, `short` 0. NC: `fits` True for a deadline with no step."""
    assert sched_json(lay_case(SCHED["no_steps"])) == sched_want(SCHED["no_steps"])


def test_tc_6742_no_step_no_text():
    """TC-6742 (LLR-5824.6, `schedule.no_steps_empty`): the empty text → no row, `fits` None."""
    assert sched_json(lay_case(SCHED["no_steps_empty"])) == sched_want(SCHED["no_steps_empty"])


# =========================================================================== #
# LLR-5825.1 .. .4 — solo slots (TC-6743..TC-6746)
# =========================================================================== #
def test_tc_6743_a_solo_step_waits_for_a_busy_slot():
    """TC-6743 (LLR-5825.1, `schedule.solo_busy`): `! QA 2` runs 2026-12-24 to 2026-12-28 behind
    `Portal Acme · QA` (busy 2026-12-21 to 2026-12-23)."""
    assert sched_json(lay_case(SCHED["solo_busy"])) == sched_want(SCHED["solo_busy"])


def test_tc_6743_a_solo_step_waits_past_a_chain():
    """TC-6743 (LLR-5825.1, `schedule.busy_chain`): moved past `Uno · QA` it meets `Dos · QA`, and
    starts 2026-12-30 behind `Dos · QA`."""
    assert sched_json(lay_case(SCHED["busy_chain"])) == sched_want(SCHED["busy_chain"])


def test_tc_6743_a_solo_step_waits_for_an_earlier_solo_line():
    """TC-6743 (LLR-5825.1, `schedule.solo_plan`): `| ! B` waits for `! A` (2026-12-23 behind
    `A`), `! C` starts 2026-12-28. NC: busy intervals checked only (`B` over `A`)."""
    assert sched_json(lay_case(SCHED["solo_plan"])) == sched_want(SCHED["solo_plan"])


def test_tc_6743_owner_qa_waits_for_app_movil_qa():
    """TC-6743 (LLR-5825.1, `schedule.owner`): `QA` 2027-02-15 to 2027-02-19 behind `App móvil ·
    QA`."""
    assert _got_row(owner_schedule(), "QA") == _row(SCHED["owner"], "QA")


def test_tc_6744_wait_and_behind_of_moved_rows():
    """TC-6744 (LLR-5825.2): `wait` 4, 7, 3, 3 working days from the group's start and `behind`
    the interval each starts right after, in `solo_busy`, `busy_chain`, `solo_plan` (`B`) and the
    owner's `QA`. NC: calendar days (`solo_busy` wait 6)."""
    cases = [(lay_case(SCHED[k]), SCHED[k]) for k in ("solo_busy", "busy_chain", "solo_plan")]
    cases.append((owner_schedule(), SCHED["owner"]))
    moved = 0
    for sc, example in cases:
        for want, got in zip(example["rows"], sched_json(sc)["rows"]):
            assert (got["wait"], got["behind"]) == (want["wait"], want["behind"]), want
            moved += want["wait"] > 0
    assert moved == 4


def test_tc_6744_unmoved_rows_wait_zero():
    """TC-6744 (LLR-5825.2, `schedule.owner`): every row but `QA` waits 0 behind `""`."""
    got = sched_json(owner_schedule())["rows"]
    want = [r for r in SCHED["owner"]["rows"] if r["wait"] == 0]
    assert len(want) == len(got) - 1
    assert [(r["name"], r["wait"], r["behind"]) for r in got if r["name"] != "QA"] == \
        [(r["name"], r["wait"], r["behind"]) for r in want]


def test_tc_6745_a_step_that_is_not_solo_never_moves():
    """TC-6745 (LLR-5825.3, `schedule.not_solo_ignores_busy`): `QA 2` runs 2026-12-18 to
    2026-12-21 over the busy interval, wait 0. NC: the slot rule on every step (`QA` 2026-12-24)."""
    case = SCHED["not_solo_ignores_busy"]
    assert sched_json(lay_case(case)) == sched_want(case)


def test_tc_6745_laid_back_step_that_is_not_solo_overlaps_busy():
    """TC-6745 (LLR-5825.3, `deadline.fits_wait`): laid back, `A` runs on 2027-01-05 inside the
    busy interval; only the solo `QA` keeps clear of it."""
    case = DEADLINE["fits_wait"]
    sc = lay_case(case)
    assert sched_json(sc) == sched_want(case)
    (b_start, b_end, _label), = busy(case["busy"])
    a = _got_row(sc, "A")
    assert day(a["start"]) <= b_end and b_start <= day(a["end"])


def test_tc_6746_a_weekend_only_interval_holds_no_slot():
    """TC-6746 (LLR-5825.4, `schedule.busy_weekend`): an interval on 2026-12-19 to 2026-12-20
    holds no working day; `! QA 2` stays 2026-12-18 to 2026-12-21, wait 0. NC: calendar days
    compared (`QA` moves)."""
    assert sched_json(lay_case(SCHED["busy_weekend"])) == sched_want(SCHED["busy_weekend"])


def test_tc_6746_a_reversed_interval_holds_no_slot():
    """TC-6746 (LLR-5825.4, `schedule.busy_reversed`): an interval ending before it starts holds
    nothing; `QA` stays 2026-12-18 to 2026-12-21."""
    assert sched_json(lay_case(SCHED["busy_reversed"])) == sched_want(SCHED["busy_reversed"])


# =========================================================================== #
# LLR-5825.5 / .6 — busy_solo (TC-6747, TC-6770)
# =========================================================================== #
def test_tc_6747_busy_solo_of_the_round():
    """TC-6747 (LLR-5825.5, `busy_solo.round`): the round's `Desarrollo` board for `p-globex` →
    `App móvil · QA` 2027-02-08 to 2027-02-12; Sitio Initech's done `QA` left out. NC: done
    stages kept."""
    assert busy_json(plan("busy_solo")(dev_board(), PLAN_PROJECT, TODAY)) == BUSY["round"]


def test_tc_6747_busy_solo_leaves_out_closed_ended_and_archived():
    """TC-6747 (LLR-5825.5, `busy_solo.edge`): `Solo vigente`, `Solo vencido` (held 2026-12-14 to
    2026-12-18), `Solo hoy`, `Solo al límite`, in board order; the plan's own, done, planned past
    its dates, endless, not solo, `"true"` and archived stages left out. NC: `Solo hecho`
    listed."""
    got = busy_json(plan("busy_solo")(_busy_edge_board(), fx.BUSY_EDGE_PLAN, TODAY))
    assert got == BUSY["edge"]
    labels = {label for _a, _b, label in got}
    for sid in ("z0", "y2", "y4", "y5", "y6", "y8", "v1"):
        assert not [x for x in labels if x.endswith(" · " + _stage_name(sid))], sid


def test_tc_6747_an_overdue_active_solo_stage_holds_today():
    """TC-6747 (LLR-5825.5, E3-P1-11, `busy_solo.overdue_active`): an active solo stage that
    ended 2026-12-16 holds 2026-12-14 to TODAY, and `! QA 2` starts 2026-12-21, wait 1, behind
    `Abierto · Solo vencido`."""
    case = BUSY["overdue_active"]
    overdue = board([fx.project("b1", "Abierto", [
        fx.stage("y3", "Solo vencido", "12-14", "12-16", "active", solo=True)])])
    held = plan("busy_solo")(overdue, fx.BUSY_EDGE_PLAN, TODAY)
    assert busy_json(held) == case["busy"]
    assert sched_json(lay("! QA 2", case["busy"])) == sched_want(case)


def test_tc_6770_out_of_reach_solo_stages_hold_no_slot():
    """TC-6770 (LLR-5825.6, R-E3-B8-7, `busy_solo.reach`): `Solo lejano` (end one day past
    `reach.latest`), `Solo borde fin` (`9999-12-31`) and `Solo borde inicio` (`0001-01-01`) give
    no interval, never raising; `Solo al límite` (end `reach.latest`, 2047-01-02) is kept."""
    reach = BUSY["reach"]
    assert reach["limit_days"] == dates.LIMIT_DAYS
    assert reach["latest"] == iso(TODAY + timedelta(days=dates.LIMIT_DAYS))
    got = busy_json(plan("busy_solo")(_busy_edge_board(), fx.BUSY_EDGE_PLAN, TODAY))
    labels = [label for _a, _b, label in got]
    for sid in ("y9", "y11", "y12"):
        assert not [x for x in labels if x.endswith(" · " + _stage_name(sid))], sid
    kept = [row for row in got if row[2].endswith(" · " + _stage_name("y10"))]
    assert kept and kept[0][1] == reach["latest"]


def test_tc_6770_an_edge_day_board_plans_without_raising():
    """TC-6770 (LLR-5825.6, `busy_solo.edge_only`): a board holding only the edge-day solo stages
    gives no interval, and `! QA 2` lays 2026-12-18 to 2026-12-21, wait 0. NC: kept, the layout
    raises `OverflowError`."""
    case = BUSY["edge_only"]
    edge_only = board([fx.project("b1", "Abierto", [
        s for p in busy_edge_projects() for s in p["stages"] if s["id"] in ("y11", "y12")])])
    held = plan("busy_solo")(edge_only, fx.BUSY_EDGE_PLAN, TODAY)
    assert busy_json(held) == case["busy"]
    p = read("! QA 2")
    sc = plan("schedule")(p.steps, [plan("size_of")(s, [], "x") for s in p.steps], held, CAL,
                          TODAY, None)
    assert sched_json(sc) == sched_want(case)


# =========================================================================== #
# LLR-5826.1 .. .6 — the deadline (TC-6748..TC-6753)
# =========================================================================== #
def test_tc_6748_a_weekend_deadline_counts_as_friday():
    """TC-6748 (LLR-5826.1, `deadline.non_working_one`): `QA 1` by Sat 2026-12-19 fits on
    2026-12-18; and late (`deadline.non_working`, `QA 3` by Sat) it is measured against Friday
    2026-12-18, so it should have started 2026-12-16. NC: the deadline used as it is (`QA` on
    Saturday, or a start counted back from Saturday)."""
    for key in ("non_working_one", "non_working"):
        case = DEADLINE[key]
        assert sched_json(lay_case(case)) == sched_want(case), key
        deadline = read(case["text"]).deadline                 # the Saturday the text names
        assert day(case["limit"]) == dates.last_workday_on_or_before(deadline, CAL) < deadline


def test_tc_6748_a_holiday_deadline_counts_the_day_before():
    """TC-6748 (LLR-5826.1, `deadline.holiday`): by 2027-01-01 (a holiday) the limit is
    2026-12-31; `QA 2` runs 2026-12-30 to 2026-12-31."""
    case = DEADLINE["holiday"]
    sc = lay_case(case)
    assert sched_json(sc) == sched_want(case)
    assert iso(max(r.end for r in sc.rows)) == case["limit"]


def test_tc_6748_owner_limit():
    """TC-6748 (LLR-5826.1, `deadline.owner_mar26`): the limit is 2027-03-26 and the laid-back
    plan ends on it."""
    sc = owner_schedule(OWNER_MAR26)
    assert iso(max(r.end for r in sc.rows)) == DEADLINE["owner_mar26"]["limit"]


def test_tc_6748_the_search_window_counts_back_from_the_limit():
    """TC-6748 (LLR-5826.1 with R-E3-B8-6's bounded window; E4 mutfix, R-E4-B8-20): by Sat
    2029-06-16 the limit is Fri 2029-06-15, so the 2-day solo `QA` ignoring the slots starts at
    the latest on 2029-06-14, and the 520-working-day search window reaches down to 2027-06-03.
    A busy slot from 2027-06-07 on leaves only that first day of the window: the plan is laid
    from 2027-06-03. The fit test alone cannot tell a Saturday from its Friday (a stage ends on
    a working day); the window can. NC: the deadline used as it is counts the window back from
    Saturday (2027-06-04 up to 2029-06-15), whose first day does not fit, and the plan falls
    back to TODAY."""
    sc = lay("! QA 2\nby 2029-06-16", [["2027-06-07", "2029-07-16", "Otro · QA"]])
    assert iso(dates.last_workday_on_or_before(day("2029-06-16"), CAL)) == "2029-06-15"
    assert dates.workdays_between(day("2027-06-03"), day("2029-06-14"), CAL) == \
        plan("SCAN_BACK") - 1                        # 2027-06-03 is the window's first day
    assert (sc.fits, iso(sc.latest_start), sc.short) == (True, "2027-06-03", 0)
    assert [(r.step.name, iso(r.start), iso(r.end)) for r in sc.rows] == \
        [("QA", "2027-06-03", "2027-06-04")]


def test_tc_6749_a_plan_that_fits_is_laid_back():
    """TC-6749 (LLR-5826.2, `deadline.owner_mar26`): fits, latest start 2027-01-12
    (`owner_mar26_room` 15 working days from TODAY), `Lanzamiento` ends on 2027-03-26. NC: the
    forward layout kept (starts 2026-12-18)."""
    sc = owner_schedule(OWNER_MAR26)
    assert sched_json(sc) == sched_want(DEADLINE["owner_mar26"])
    assert dates.workdays_between(TODAY, sc.latest_start, CAL) == DEADLINE["owner_mar26_room"]


def test_tc_6749_a_plan_that_ends_today_fits():
    """TC-6749 (LLR-5826.2, `deadline.today_exact`): `QA 1` by today fits, latest start
    2026-12-18."""
    case = DEADLINE["today_exact"]
    assert sched_json(lay_case(case)) == sched_want(case)


def test_tc_6749_laid_back_before_a_holiday():
    """TC-6749 (LLR-5826.2, `deadline.holiday`): latest start 2026-12-30, `short` 0."""
    case = DEADLINE["holiday"]
    sc = lay_case(case)
    assert (sc.fits, iso(sc.latest_start), sc.short) == (case["fits"], case["latest_start"],
                                                         case["short"])


def test_tc_6749_laid_back_with_a_solo_slot():
    """TC-6749 (LLR-5826.2, `deadline.fits_wait`): latest start 2027-01-05, `QA` 2027-01-07 to
    2027-01-08 clear of `Otro · QA`."""
    case = DEADLINE["fits_wait"]
    assert sched_json(lay_case(case)) == sched_want(case)


def _perf_case(key: str):
    case = PERF[key]
    text = fx.fit_text() if key == "schedule_fit" else fx.late_text()
    assert text.count("\n") + 1 == case["text_lines"]
    p = read(text)
    assert len(p.steps) == case["steps"] and iso(p.deadline) == case["deadline"]
    sizes = [plan("size_of")(s, [], "x") for s in p.steps]
    held = busy(case["busy"])
    return lambda: plan("schedule")(p.steps, sizes, held, CAL, TODAY, p.deadline)


def _perf_result(sc) -> dict:
    return {"fits": sc.fits, "short": sc.short, "latest_start": iso(sc.latest_start),
            "finish": iso(max(r.end for r in sc.rows))}


def _perf_want(key: str) -> dict:
    return {k: PERF[key]["result"][k] for k in ("fits", "short", "latest_start", "finish")}


def test_tc_6749_no_fit_in_the_window_lays_from_the_first_day():
    """TC-6749 (LLR-5826.2, R-E3-B8-6, `performance.schedule_fit`): a 15-year plan with a slot in
    2042: no day of the 520-working-day window fits, so the plan is laid from the first day
    2026-12-18 and fits."""
    sc = _perf_case("schedule_fit")()
    assert _perf_result(sc) == _perf_want("schedule_fit")
    assert iso(sc.rows[0].start) == PERF["schedule_fit"]["result"]["first_day"]


def test_tc_6750_a_solo_slot_ends_the_plan_before_the_limit():
    """TC-6750 (LLR-5826.3, `deadline.solo_gap`): latest start 2027-01-04, `QA` ends 2027-01-08,
    before the limit 2027-01-13, clear of `Otro · QA` (2027-01-11 to 2027-01-15). NC: ended on the
    limit (overlapping the busy interval)."""
    case = DEADLINE["solo_gap"]
    sc = lay_case(case)
    assert sched_json(sc) == sched_want(case)
    assert max(r.end for r in sc.rows) < day(case["limit"])


def test_tc_6751_a_late_plan_is_planned_from_today():
    """TC-6751 (LLR-5826.4, `deadline.owner_feb26`): `fits` False, `short` 7, rows from
    2026-12-18, `QA` waiting 3 behind `App móvil · QA`. NC: calendar days (`short` 11)."""
    assert sched_json(owner_schedule(OWNER_FEB26)) == sched_want(DEADLINE["owner_feb26"])


def test_tc_6751_short_against_a_weekend_deadline():
    """TC-6751 (LLR-5826.4, `deadline.non_working`): `QA 3` by Saturday is 2 working days
    short."""
    case = DEADLINE["non_working"]
    assert sched_json(lay_case(case)) == sched_want(case)


def test_tc_6751_short_by_one():
    """TC-6751 (LLR-5826.4, `deadline.today_short`): `QA 2` by today is 1 short."""
    case = DEADLINE["today_short"]
    assert sched_json(lay_case(case)) == sched_want(case)


def test_tc_6752_the_day_it_should_have_started():
    """TC-6752 (LLR-5826.5, `deadline.owner_feb26`): it should have started 2026-12-09. NC: busy
    intervals ignored in the search."""
    sc = owner_schedule(OWNER_FEB26)
    assert (sc.fits, iso(sc.latest_start)) == (DEADLINE["owner_feb26"]["fits"],
                                               DEADLINE["owner_feb26"]["latest_start"])


def test_tc_6752_should_have_started_for_a_past_deadline():
    """TC-6752 (LLR-5826.5, `deadline.past`): by 2026-12-01 it should have started 2026-11-30."""
    case = DEADLINE["past"]
    assert iso(lay_case(case).latest_start) == case["latest_start"]


def test_tc_6752_should_have_started_yesterday():
    """TC-6752 (LLR-5826.5, `deadline.today_short`): 2026-12-17."""
    case = DEADLINE["today_short"]
    assert iso(lay_case(case).latest_start) == case["latest_start"]


def test_tc_6752_no_day_clears_the_solo_slots():
    """TC-6752 (LLR-5826.5, `deadline.no_clear`): a solo slot held from 2024 to 2027-12-31 → no day
    of the window clears it: `latest_start` None, `short` 248, `QA` waiting 265 behind `Eterno ·
    QA`. NC: busy intervals ignored (a day read)."""
    case = DEADLINE["no_clear"]
    assert sched_json(lay_case(case)) == sched_want(case)


def test_tc_6752_no_fit_in_the_window_reads_none():
    """TC-6752 (LLR-5826.5, R-E3-B8-6, `performance.schedule_late`): a slot held 1990 to 2059 →
    late, `latest_start` None, `short` 8578."""
    assert _perf_result(_perf_case("schedule_late")()) == _perf_want("schedule_late")


def test_tc_6753_a_past_deadline_is_late_not_a_problem():
    """TC-6753 (LLR-5826.6, `deadline.past`): `by 2026-12-01` plans from the first day, `fits`
    False, `short` 14, latest start 2026-11-30, and the text reads no problem. NC: a past deadline
    refused as a problem."""
    case = DEADLINE["past"]
    assert list(read(case["text"]).problems) == []
    assert sched_json(lay_case(case)) == sched_want(case)


# =========================================================================== #
# LLR-5827.1 .. .4 — the records (TC-6754..TC-6757)
# =========================================================================== #
def _mar26_records():
    return plan("plan_records")(owner_schedule(OWNER_MAR26), PLAN_PROJECT, PHASE)


def test_tc_6754_one_planned_stage_dict_per_row():
    """TC-6754 (LLR-5827.1, `records.stages`, `stage_keys`, `all_dicts`): 7 dicts in row order,
    keys `id`, `name`, `start`, `end`, `state`, `closed`, then `solo` for `QA` only; state
    `planned`, `closed` None. NC: `models.Stage` values (`all_dicts` false)."""
    stages, tasks = _mar26_records()
    got = records_json(stages, tasks)
    assert all(type(s) is dict for s in stages) is REC["all_dicts"]
    assert got["stages"] == REC["stages"]
    assert got["stage_keys"] == REC["stage_keys"]


def test_tc_6754_a_stage_starting_today_is_planned():
    """TC-6754 (LLR-5827.1, `records.late`): the late feb 26 plan's first stage starts TODAY and
    is still `planned`; every state is `planned`."""
    late = REC["late"]
    stages, _tasks = plan("plan_records")(owner_schedule(OWNER_FEB26), PLAN_PROJECT, PHASE)
    first = {k: v for k, v in stages[0].items() if k != "id"}
    assert first == late["first_stage"] and first["start"] == late["today"] == TODAY.isoformat()
    assert sorted({s["state"] for s in stages}) == late["states"]


def test_tc_6755_stage_ids_are_8_hex():
    """TC-6755 (LLR-5827.2, `records.id_pattern`): every id is 8 lowercase hex characters. NC: the
    step's index as its id."""
    stages, _tasks = _mar26_records()
    pattern = re.compile(REC["id_pattern"])
    assert stages and all(isinstance(s["id"], str) and pattern.match(s["id"]) for s in stages)


def test_tc_6755_stage_ids_are_unique():
    """TC-6755 (LLR-5827.2, `records.ids_unique_1000_runs`): over 1,000 builds, every build's ids
    are unique among its stages."""
    sc = owner_schedule(OWNER_MAR26)
    build = plan("plan_records")
    unique = set()
    for _ in range(1000):
        stages, _tasks = build(sc, "p", PHASE)
        unique.add(len({s["id"] for s in stages}) == len(stages) == len(sc.rows))
    assert (unique == {True}) is REC["ids_unique_1000_runs"]


def test_tc_6756_tasks_dated_with_their_stage():
    """TC-6756 (LLR-5827.3, `records.tasks`): `Mockups` and `Revisión con Globex` in line order,
    project `p-globex`, phase `Backlog`, start and due 2027-01-25 to 2027-02-09 (stage index 1's
    dates), its stage's id, priority `normal`, no milestone, no `created`. NC: dated with the
    plan's finish (due 2027-03-26)."""
    stages, tasks = _mar26_records()
    got = records_json(stages, tasks)
    assert got["tasks"] == REC["tasks"]
    assert all(isinstance(t, models.Task) for t in tasks)


def test_tc_6757_records_are_returned_unchanged_by_the_amended_loader():
    """TC-6757 (LLR-5827.4, `records.loader_unchanged`): `normalise_stage_entry(rec) == rec` for
    each stage (`QA`'s `solo` kept). NC: `closed` stored as `""`."""
    stages, _tasks = _mar26_records()
    assert all(models.normalise_stage_entry(s) == s for s in stages) is REC["loader_unchanged"]
    assert [list(models.normalise_stage_entry(s)) for s in stages] == REC["stage_keys"]


def test_tc_6757_no_row_no_record():
    """TC-6757 (LLR-5827.4, `records.empty`): a schedule with no row builds no stage and no
    task."""
    stages, tasks = plan("plan_records")(lay(""), PLAN_PROJECT, PHASE)
    assert [len(stages), len(tasks)] == REC["empty"]


# =========================================================================== #
# LLR-5829.1 — pure: no file, no clock, no app (TC-6763)
# =========================================================================== #
class _NoClockDate(date):
    @classmethod
    def today(cls):
        raise AssertionError("the engine read the clock (date.today)")


class _NoClockDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        raise AssertionError("the engine read the clock (datetime.now)")

    @classmethod
    def today(cls):
        raise AssertionError("the engine read the clock (datetime.today)")

    @classmethod
    def utcnow(cls):
        raise AssertionError("the engine read the clock (datetime.utcnow)")


class _DatetimeModule:
    """A `datetime` module stand-in whose `date`/`datetime` cannot read the clock."""

    def __init__(self, real):
        self._real = real
        self.date, self.datetime = _NoClockDate, _NoClockDateTime

    def __getattr__(self, name):
        return getattr(self._real, name)


def _no_file(*_args, **_kwargs):
    raise AssertionError("the engine opened a file")


def _sealed(mp):
    """`builtins.open`, `io.open`, `Path.open`, `Path.read_text` and `Path.read_bytes` raise; the
    `date`/`datetime` seams of `taskboard.plan`, `taskboard.models` and `taskboard.dates` raise on
    any clock read (LLR-5829.1)."""
    import datetime as datetime_module
    for mod_name in ("taskboard.plan", "taskboard.models", "taskboard.dates"):
        mod = sys.modules[mod_name]
        for attr, value in list(vars(mod).items()):
            if value is date:
                mp.setattr(mod, attr, _NoClockDate)
            elif value is datetime:
                mp.setattr(mod, attr, _NoClockDateTime)
            elif value is datetime_module:
                mp.setattr(mod, attr, _DatetimeModule(datetime_module))
    mp.setattr(builtins, "open", _no_file)
    mp.setattr(io, "open", _no_file)
    for name in ("open", "read_text", "read_bytes"):
        mp.setattr(pathlib.Path, name, _no_file)


def _sealed_day(d):
    return None if d is None else _NoClockDate.fromordinal(d.toordinal())


def _engine_run(boards, dev):
    """AT-5820's read, AT-5823's ladder, AT-5826's mar 26 schedule and AT-5827's records, through
    the public calls over boards built before the seal, every date handed in as a sealed
    `date`."""
    read_plan, finished_stages = plan("read_plan"), plan("finished_stages")
    size_of, busy_solo, schedule = plan("size_of"), plan("busy_solo"), plan("schedule")
    plan_records = plan("plan_records")
    today = _sealed_day(TODAY)
    owner = fx.plan_json(read_plan(EX["grammar"]["owner"]["text"], today))
    fin = finished_stages(boards)
    p = read_plan(OWNER_MAR26, today)
    sizes = [size_of(s, fin, DEV_KEY) for s in p.steps]
    held = [(_sealed_day(a), _sealed_day(b), label)
            for a, b, label in busy_solo(dev, PLAN_PROJECT, today)]
    sc = schedule(p.steps, sizes, held, CAL, today, p.deadline)
    stages, tasks = plan_records(sc, PLAN_PROJECT, PHASE)
    ladder = [{"name": s.name, **size_json(z)} for s, z in zip(p.steps, sizes)]
    return owner, ladder, sched_json(sc), records_json(stages, tasks)


def _check_engine_run(result) -> None:
    owner, ladder, sched, records = result
    assert owner == EX["grammar"]["owner"]["plan"]
    assert ladder == EX["ladder"]["owner"]
    assert sched == sched_want(DEADLINE["owner_mar26"])
    assert records["stages"] == REC["stages"] and records["tasks"] == REC["tasks"]


def test_tc_6763_the_engine_reads_no_file_no_clock():
    """TC-6763 (LLR-5829.1): with the file seams and the clock seams made to raise, `grammar.owner`,
    `ladder.owner`, `deadline.owner_mar26` and `records.stages` (ids masked, task stages as
    indexes) come out equal. NC: `date.today()` read for the first day (the sealed run raises)."""
    assert callable(plan("read_plan"))          # taskboard.plan imported before the seal
    boards, dev = round_boards(), dev_board()
    with pytest.MonkeyPatch.context() as mp:
        _sealed(mp)
        result = _engine_run(boards, dev)
    _check_engine_run(result)


def test_tc_6763_the_engine_imports_no_app_views_or_textual(tmp_path):
    """TC-6763 (LLR-5829.1): a fresh interpreter importing `taskboard.plan` has no `textual`,
    `taskboard.app` or `taskboard.views` in `sys.modules`."""
    code = ("import sys, taskboard.plan as p; print(p.__file__); "
            "print(sorted(m for m in ('textual', 'taskboard.app', 'taskboard.views') "
            "if m in sys.modules))")
    env = dict(os.environ, HOME=str(tmp_path), USERPROFILE=str(tmp_path))
    run = subprocess.run([sys.executable, "-c", code], cwd=str(fx._REPO), env=env,
                         capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr[-1500:]
    where, loaded = run.stdout.strip().splitlines()[-2:]
    assert pathlib.Path(where).resolve().is_relative_to(fx._REPO), where
    assert loaded == "[]", loaded


# =========================================================================== #
# LLR-5829.2 — the cost per keystroke and the bound cases (TC-6764), R-E3-B8-6
# =========================================================================== #
def _keystroke():
    """32 steps sized against the 5,000-record index (built here, untimed) and laid with 200
    busy intervals by +52w: the timed call is the 32 `size_of` calls and `schedule`."""
    perf = PERF["keystroke"]
    index = plan("finished_stages")([(HIST_KEY, "Histórico", fx.hist_board(), CAL)])
    index = list(index)[:perf["finished"]]
    assert len(index) == perf["finished"]
    p = read(fx.keystroke_text())
    assert len(p.steps) == perf["steps"] and sum(s.solo for s in p.steps) == perf["solo_steps"]
    held = fx.perf_busy()
    size_of, schedule = plan("size_of"), plan("schedule")

    def keystroke():
        sizes = [size_of(s, index, HIST_KEY) for s in p.steps]
        return sizes, schedule(p.steps, sizes, held, CAL, TODAY, p.deadline)
    return keystroke


def _keystroke_result(out) -> dict:
    sizes, sc = out
    return {"rungs": sorted({z.rung for z in sizes}), "days": [z.days for z in sizes],
            "fits": sc.fits, "short": sc.short, "latest_start": iso(sc.latest_start),
            "finish": iso(max(r.end for r in sc.rows))}


def _schedule_case():
    perf = PERF["schedule"]
    p = read(fx.perf_schedule_text())
    assert len(p.steps) == perf["steps"] and sum(s.solo for s in p.steps) == perf["solo_steps"]
    sizes = [plan("size_of")(s, [], "x") for s in p.steps]
    held = fx.perf_busy()
    return lambda: plan("schedule")(p.steps, sizes, held, CAL, TODAY, p.deadline)


def _schedule_result(sc) -> dict:
    return {"fits": sc.fits, "short": sc.short, "latest_start": iso(sc.latest_start),
            "first_end": iso(sc.rows[0].end), "finish": iso(max(r.end for r in sc.rows))}


def test_tc_6764_one_keystroke_of_engine_work_within_50_ms():
    """TC-6764 (LLR-5829.2, R-E3-B8-6, `performance.keystroke`): 32 steps (16 solo) sized against
    5,000 finished stages (the index built beforehand, untimed), 200 busy intervals, `by +52w` →
    its `result`, the 32 `size_of` calls and `schedule` together within 0.05 s (best of the
    timed runs after a warm-up, garbage collector paused). NC: every history name folded on each
    call."""
    perf = PERF["keystroke"]
    best, times, out = timed(_keystroke())
    assert _keystroke_result(out) == perf["result"]
    assert_within("keystroke: 32 size_of + schedule", perf["threshold_seconds"], best, times)


def test_tc_6764_schedule_bound_cases_within_200_ms():
    """TC-6764 (LLR-5829.2, R-E3-B8-6): `performance.schedule` (32 steps, 16 solo, 200 busy
    intervals, `by +52w`: late, `short` 876, latest start 2026-05-07), `schedule_fit` and
    `schedule_late` (E3-P1-4's two bound cases), each with its `result` within 0.2 s. NC: the
    window searched day by day instead of by bisection."""
    best, times, sc = timed(_schedule_case())
    assert _schedule_result(sc) == PERF["schedule"]["result"]
    assert_within("schedule: 32 steps, 200 busy", PERF["schedule"]["threshold_seconds"], best,
                  times)
    for key in ("schedule_fit", "schedule_late"):
        best, times, sc = timed(_perf_case(key))
        assert _perf_result(sc) == _perf_want(key), key
        assert_within(key, PERF[key]["threshold_seconds"], best, times)


# =========================================================================== #
# AT-5829 — pure and bounded
# =========================================================================== #
def test_at_5829_pure_and_bounded():
    """AT-5829 (HLR-5829, LLR-5829.1-.3): the AT-5820/5823/5826/5827 chain rerun with the file and
    clock seams raising gives the same results (record ids masked); the five timed cases
    (`keystroke` 0.05 s; `schedule`, `schedule_fit`, `schedule_late` 0.2 s; `finished` 1 s)
    return in time with their results. NC: a clock read, or a search day by day."""
    assert callable(plan("read_plan"))          # taskboard.plan imported before the seal
    boards, dev = round_boards(), dev_board()
    with pytest.MonkeyPatch.context() as mp:
        _sealed(mp)
        result = _engine_run(boards, dev)
    _check_engine_run(result)

    best, times, out = timed(_keystroke())
    assert _keystroke_result(out) == PERF["keystroke"]["result"]
    assert_within("keystroke", PERF["keystroke"]["threshold_seconds"], best, times)
    best, times, sc = timed(_schedule_case())
    assert _schedule_result(sc) == PERF["schedule"]["result"]
    assert_within("schedule", PERF["schedule"]["threshold_seconds"], best, times)
    for key in ("schedule_fit", "schedule_late"):
        best, times, sc = timed(_perf_case(key))
        assert _perf_result(sc) == _perf_want(key), key
        assert_within(key, PERF[key]["threshold_seconds"], best, times)
    long_board = [("largo", "Largo", fx.long_stages_board(), CAL)]
    best, times, got = timed(lambda: plan("finished_stages")(long_board), runs=3)
    assert len(got) == PERF["finished"]["result_count"]
    assert_within("finished", PERF["finished"]["threshold_seconds"], best, times)
