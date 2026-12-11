"""incB3 — working days, layer 0 (batch 2026-12-10-batch-01 · US-5121 ·
HLR-5121..5126 · LLR-5121.1–5126.3 · AT-5121..5124).

The independent tester's layer-0 file: the pure working-day seams of
`taskboard.dates` (Calendar, is_workday, add_workdays, workdays_between,
last_workday_on_or_before, first_workday_after), the working-day `plan_move` of
`taskboard.models` (HLR-5123, HLR-5125) and the working-day `plan_finish_text`
plus its three surfaces (HLR-5124). Every expected date is read from
`incB3/examples/examples.json` (the requirement's own thresholds, computed by
`examples/compute_examples.py`) or computed HERE from the requirement's
definition (a local working-day oracle) — never retyped, never hand-counted.

The new seams are reached LAZILY inside each test body (`importlib.import_module`
+ `getattr`), so this file collects on the base tree. On base the `dates`
working-day functions do not exist, so TC-5251..5253 SKIP there (an import error
proves nothing); `plan_move` and `plan_finish_text` DO exist on base, so
TC-5271..5275, TC-5291 and TC-5281..5282 run RED there — base shifts calendar
days and writes `d`. `plan_finish_text` gains a required `cal` (I-B3-3), so the
tests pass three arguments only when `models.Calendar` exists, else the base's
two, which is what makes the RED show `d` instead of a TypeError.

Nothing here writes the operator's home folder or the clipboard: the boards live
in `tmp_path` and `tests/conftest.py` already points `Path.home()` at a
temporary folder.
"""
from __future__ import annotations

import importlib
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

import test_project_finish as tpf

TODAY = date(2026, 12, 9)          # the requirements' fixed TODAY (Wednesday)

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-10-batch-01" / "incB3"
                  / "examples" / "examples.json")


# --------------------------------------------------------------------------- #
# the seams, reached lazily (the file must collect on the base tree)
# --------------------------------------------------------------------------- #
def _dates():
    return importlib.import_module("taskboard.dates")


def _models():
    return importlib.import_module("taskboard.models")


def _views():
    return importlib.import_module("taskboard.views")


def _examples() -> dict:
    return json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# the requirement's own law, re-derived here (never the product's code)
# --------------------------------------------------------------------------- #
def _wd_between(a: date, b: date) -> int:
    """Working days in (a, b], negated when b < a (the LLR-5121.3 definition)."""
    sign = 1 if b >= a else -1
    lo, hi = (a, b) if b >= a else (b, a)
    n = 0
    x = lo
    while x < hi:
        x += timedelta(days=1)
        if x.weekday() < 5:
            n += 1
    return sign * n


def _last_workday(d: date) -> date:
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def _first_workday_after(d: date) -> date:
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def _seam(mod, name):
    obj = getattr(mod, name, None)
    if obj is None:
        pytest.skip(f"{mod.__name__}.{name} is not on this tree")
    return obj


def _cal():
    """The board calendar of incB3 (Monday to Friday), built from the new seam."""
    Calendar = getattr(_models(), "Calendar", None)
    if Calendar is None:
        pytest.skip("taskboard.models.Calendar is not on this tree")
    return Calendar()


def _board(path, project_due: str | None, tasks) -> object:
    m = _models()
    p = m.Project(name="P", color="amber", due_date=project_due, id="P")
    return m.Board([p], tasks, Path(path))


def _task(pid: str, title: str, tid: str, *, start=None, due=None, deps=None) -> object:
    m = _models()
    return m.Task(title=title, project_id=pid, phase="Backlog",
                  start_date=start, due_date=due, depends_on=list(deps or []), id=tid)


# =========================================================================== #
# HLR-5121 — the working day (taskboard.dates)
# =========================================================================== #
def test_TC_5251_saturday_and_sunday_are_not_working_days():
    """LLR-5121.1: `Calendar().is_workday` — 2026-12-11 and 12-14 working,
    12-12 and 12-13 not, each expected value read from examples.json."""
    dates_mod = _dates()
    Calendar = _seam(dates_mod, "Calendar")
    cal = Calendar()
    for iso, expected in _examples()["is_workday"].items():
        assert cal.is_workday(date.fromisoformat(iso)) is expected, iso


def test_TC_5252_add_workdays_moves_by_working_days():
    """LLR-5121.2: `add_workdays` +1 and -1 land on the examples.json dates, and
    n == 0 returns d itself even on a non-working day (R-E3-10)."""
    dates_mod = _dates()
    add_workdays = _seam(dates_mod, "add_workdays")
    Calendar = _seam(dates_mod, "Calendar")
    ex = _examples()
    cal = Calendar()
    for iso, expected in ex["plus"].items():
        assert add_workdays(date.fromisoformat(iso), 1, cal) \
            == date.fromisoformat(expected), iso
    for iso, expected in ex["minus"].items():
        assert add_workdays(date.fromisoformat(iso), -1, cal) \
            == date.fromisoformat(expected), iso
    sat = next(iso for iso, working in ex["is_workday"].items() if not working)
    d = date.fromisoformat(sat)
    assert add_workdays(d, 0, cal) == d


def test_TC_5253_workdays_between_counts_working_days_and_last_workday():
    """LLR-5121.3: `workdays_between` counts the requirement's definition;
    `last_workday_on_or_before` and `first_workday_after` pull a weekend date
    back to the Friday / forward to the Monday, cross-checked against
    examples.json `plus`."""
    dates_mod = _dates()
    workdays_between = _seam(dates_mod, "workdays_between")
    last = _seam(dates_mod, "last_workday_on_or_before")
    first = _seam(dates_mod, "first_workday_after")
    Calendar = _seam(dates_mod, "Calendar")
    ex = _examples()
    cal = Calendar()
    for key in ("2026-12-11 vs 2026-12-14", "2026-12-14 vs 2026-12-11",
                "2026-12-09 vs 2026-12-16", "2026-12-12 vs 2026-12-13"):
        a_iso, b_iso = key.split(" vs ")
        a, b = date.fromisoformat(a_iso), date.fromisoformat(b_iso)
        assert workdays_between(a, b, cal) == _wd_between(a, b), key
    # a weekend date pulls back to the Friday; a working day stays itself
    for iso in ("2026-12-12", "2026-12-13", "2026-12-11", "2026-12-14"):
        d = date.fromisoformat(iso)
        assert last(d, cal) == _last_workday(d), iso
    # first workday after a Saturday is the Monday (examples.json `plus`)
    sat = date.fromisoformat("2026-12-12")
    assert first(sat, cal) == date.fromisoformat(ex["plus"]["2026-12-12"])
    assert first(sat, cal) == _first_workday_after(sat)


# =========================================================================== #
# HLR-5123 — the cascade (taskboard.models.plan_move)
# =========================================================================== #
def test_TC_5271_push_moves_the_dependent_by_working_days(tmp_path):
    """LLR-5123.1: under push_delta a dependent moves by the working-day push
    amount, never by the calendar overlap — examples.json `push_weekend` and
    `push_plain`. RED on base: the calendar-day shift lands a Saturday start."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    ex = _examples()
    # alternative 1: pred due 12-10, due_delta +1 -> 12-11; dep 12-11..12-14
    b = _board(tmp_path / "b1.json", None,
               [_task("P", "pred", "pred", due="2026-12-10"),
                _task("P", "dep", "dep", start="2026-12-11", due="2026-12-14",
                      deps=["pred"])])
    plan = plan_move(b, "pred", 0, 1, "push_delta", TODAY)
    waiter = tuple(date.fromisoformat(x) for x in ex["push_weekend"]["waiter_after"])
    assert plan.moved["dep"] == waiter, plan.moved
    assert plan.shift["dep"] == ex["push_weekend"]["k_wd"]
    # alternative 2: pred due 12-11 -> 12-14 (delta 3); dep 12-14..12-16
    b2 = _board(tmp_path / "b2.json", None,
                [_task("P", "pred", "pred", due="2026-12-11"),
                 _task("P", "dep", "dep", start="2026-12-14", due="2026-12-16",
                       deps=["pred"])])
    plan2 = plan_move(b2, "pred", 0, 3, "push_delta", TODAY)
    waiter2 = tuple(date.fromisoformat(x) for x in ex["push_plain"]["waiter_after"])
    assert plan2.moved["dep"] == waiter2, plan2.moved
    assert plan2.shift["dep"] == ex["push_plain"]["k_wd"]


def test_TC_5272_a_no_start_dependent_moves_by_working_days(tmp_path):
    """LLR-5123.2: a no-start dependent's due moves by the working-day push
    amount — examples.json `push_due_only` and `push_due_only_saturday_pred`.
    RED on base: the due lands on the Saturday, not the Monday."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    ex = _examples()
    # alternative 1: pred due 12-11 -> 12-14 (delta 3); no-start dep due 12-11
    b = _board(tmp_path / "b1.json", None,
               [_task("P", "pred", "pred", due="2026-12-11"),
                _task("P", "dep", "dep", due="2026-12-11", deps=["pred"])])
    plan = plan_move(b, "pred", 0, 3, "push_delta", TODAY)
    assert plan.moved["dep"] == \
        (None, date.fromisoformat(ex["push_due_only"]["waiter_due_after"]))
    # alternative 2: pred typed 12-12 (Saturday, delta 1); no-start dep due 12-11
    b2 = _board(tmp_path / "b2.json", None,
                [_task("P", "pred", "pred", due="2026-12-11"),
                 _task("P", "dep", "dep", due="2026-12-11", deps=["pred"])])
    plan2 = plan_move(b2, "pred", 0, 1, "push_delta", TODAY)
    assert plan2.moved["dep"] == \
        (None, date.fromisoformat(ex["push_due_only_saturday_pred"]["waiter_due_after"]))


def test_TC_5273_together_moves_the_downstream_by_working_days(tmp_path):
    """LLR-5123.3: `together` moves the open downstream by the moved due's
    WORKING-day move — examples.json `together`. RED on base: the calendar
    delta (3) is applied instead."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    ex = _examples()
    b = _board(tmp_path / "b.json", None,
               [_task("P", "lead", "lead", due="2026-12-11"),
                _task("P", "down1", "down1", start="2026-12-14", due="2026-12-15",
                      deps=["lead"]),
                _task("P", "down2", "down2", start="2026-12-16", due="2026-12-18",
                      deps=["lead"])])
    plan = plan_move(b, "lead", 0, 3, "together", TODAY)
    assert plan.moved["down1"] == \
        tuple(date.fromisoformat(x) for x in ex["together"]["down1"])
    assert plan.moved["down2"][1] == date.fromisoformat(ex["together"]["down2_due"])
    assert plan.shift["down1"] == ex["together"]["n_wd"]


def test_TC_5274_every_cascaded_date_is_a_weekday(tmp_path):
    """LLR-5123.4: over the AT-5122 chain A -> B -> C, `+` on each task in turn
    leaves every date the cascade moves (other than the moved task's own) on a
    weekday. RED on base: the calendar shift lands B on Saturday 12-12."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    p = m.Project(name="P", color="amber", due_date="2026-12-11", id="P")
    a = _task("P", "A", "A", due="2026-12-10")
    b_ = _task("P", "B", "B", start="2026-12-11", due="2026-12-14", deps=["A"])
    c = _task("P", "C", "C", start="2026-12-15", due="2026-12-16", deps=["B"])
    b = m.Board([p], [a, b_, c], Path(tmp_path / "b.json"))
    for tid in ("A", "B", "C"):
        plan = plan_move(b, tid, 0, 1, "push_delta", TODAY)
        for wid, (s, d) in plan.moved.items():
            if wid == tid:
                continue
            for x in (s, d):
                assert x is not None and x.weekday() < 5, (tid, wid, s, d)


def test_TC_5275_the_dialog_stores_typed_dates_and_moves_dependents(tmp_path):
    """LLR-5123.5 (R-E1-8): the editor's calendar-day delta stays calendar days
    for the edited task (12-10 -> 12-12, stored as typed) while its dependent
    moves by working days (start 12-11 -> 12-14). RED on base: the dependent
    start would land on the Saturday, not the Monday."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    apply_plan = _seam(m, "apply_plan")
    ex = _examples()
    sat = next(iso for iso, working in ex["is_workday"].items() if not working)
    b = _board(tmp_path / "b.json", None,
               [_task("P", "pred", "pred", due="2026-12-10"),
                _task("P", "dep", "dep", start="2026-12-11", due="2026-12-14",
                      deps=["pred"])])
    plan = plan_move(b, "pred", 0, 2, "push_delta", TODAY)   # 12-10 -> 12-12
    # the edited task's due is the calendar result, never converted to working days
    assert plan.moved["pred"][1] == date.fromisoformat(sat), plan.moved
    # its dependent starting 12-11 moves to the first working day after (12-14)
    assert plan.moved["dep"][0] == date.fromisoformat(ex["plus"]["2026-12-11"])
    apply_plan(b, plan)
    assert b.task_by_id("pred").due_date == sat


# =========================================================================== #
# HLR-5125 — the move message's past-due amount (taskboard.models.plan_move)
# =========================================================================== #
def test_TC_5291_the_past_due_amount_counts_working_days(tmp_path):
    """LLR-5125.1: a task due 12-11 moved to 12-14 measures 1 working day past
    the project's due 12-11 (examples.json `past_due`). RED on base: 3 calendar
    days."""
    m = _models()
    plan_move = _seam(m, "plan_move")
    ex = _examples()
    b = _board(tmp_path / "b.json", "2026-12-11",
               [_task("P", "task", "task", due="2026-12-11")])
    plan = plan_move(b, "task", 0, 3, "push_delta", TODAY)   # due 12-11 -> 12-14
    assert plan.project_over.get("P", 0) == ex["past_due"]


# =========================================================================== #
# HLR-5124 — the plan-finish gap (taskboard.views.plan_finish_text + surfaces)
# =========================================================================== #
def test_TC_5281_the_gap_counts_working_days():
    """LLR-5124.1: the five threshold pairs read the working-day gap clause of
    examples.json `gap` (each date first taken back to the last working day on
    or before it). RED on base: the clause reads `d`, not `wd`."""
    v = _views()
    plan_finish_text = _seam(v, "plan_finish_text")
    Calendar = getattr(_models(), "Calendar", None)
    cal = Calendar() if Calendar is not None else None
    for key, clause in _examples()["gap"].items():
        a_iso, b_iso = key.split(" vs ")
        finish, due = date.fromisoformat(a_iso), date.fromisoformat(b_iso)
        got = plan_finish_text(finish, due, cal) if cal is not None \
            else plan_finish_text(finish, due)
        assert got == f"ends {finish:%b} {finish.day} · {clause}", (key, got)


def test_TC_5282_the_three_surfaces_write_wd_never_d(tmp_path):
    """LLR-5124.2: fixture F of incA2 at 196 — the gantt, the kanban and the
    chain map each carry `3 wd spare` / `▲1 wd over` (examples.json) and no
    `<N>d spare` / `<N>d over` text. RED on base: `3d spare` is found."""
    v = _views()
    ex = _examples()
    b = tpf.fixture_f(tmp_path / "f.json")
    portal, signals = ex["fixture_F_portal"], ex["fixture_F_signals"]
    surfaces = [
        v.render_gantt(b, False, None, tpf.TODAY, width=196, height=30).plain,
        v.render_kanban(b, False, None, tpf.TODAY, width=196, height=30).plain,
        v.render_chainmap(b, False, None, tpf.TODAY, width=196, height=30).plain,
    ]
    for surface in surfaces:
        assert "ends" in surface, surface
        assert portal in surface, surface
        assert signals in surface, surface
        assert not re.search(r"\dd (?:spare|over)", surface), \
            f"a calendar-day gap form remains: {surface!r}"
