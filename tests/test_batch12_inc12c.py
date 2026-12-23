"""Batch 12 inc12C tests — Plan & Postmortem speed + small guards (B8-4, B8-6, B8-7, B9-8).

Requirements: .dev-flow/2026-12-23-batch-01/inc12C/01-requirements.md
  US-6203 · HLR-6220..6224 · LLR-6220.1..6224.2 · AT-6220..6224 · TC-8060..TC-8069
"""
from __future__ import annotations

import gc
import json
import random
import time
from datetime import date, timedelta
from pathlib import Path

import pytest
from rich.cells import cell_len

import plan_fixture as p1_fx
import plan_view_fixture as p2_fx
import postmortem_view_fixture as pmv_fx
from taskboard import dates, history, models, plan, plan_view, postmortem_view

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-23-batch-01/inc12C/examples/examples.json").read_text(
        encoding="utf-8"
    )
)


def _text_sig(t) -> tuple[str, list[tuple[int, int, str]]]:
    return (t.plain, [(sp.start, sp.end, str(sp.style)) for sp in t.spans])


# --------------------------------------------------------------------------- #
# HLR-6220 / LLR-6220.1..2 — Fast ordinal workday lookup in taskboard/plan.py
# --------------------------------------------------------------------------- #
def test_tc_8060_workday_table_matches_custom_calendar_and_subclass():
    """TC-8060 (LLR-6220.1): _WorkdayTable matches dates.* on custom calendars & Calendar subclasses."""
    assert hasattr(plan, "_WorkdayTable"), "plan._WorkdayTable must exist"
    cal = dates.Calendar(
        weekend=frozenset({4, 5}),
        holidays=frozenset({
            date(2026, 12, 25), date(2027, 1, 1), date(2027, 1, 6), date(2027, 2, 1),
        }),
    )
    lo = date(2026, 10, 1).toordinal()
    hi = date(2027, 6, 30).toordinal()
    wd = plan._WorkdayTable(cal, lo, hi)
    rnd = random.Random(8060)
    for _ in range(120):
        d = date.fromordinal(rnd.randint(date(2026, 11, 1).toordinal(),
                                         date(2027, 4, 30).toordinal()))
        assert date.fromordinal(wd.first_after(d.toordinal())) == dates.first_workday_after(d, cal)
        assert (
            date.fromordinal(wd.last_on_or_before(d.toordinal()))
            == dates.last_workday_on_or_before(d, cal)
        )
        start_wd = date.fromordinal(wd.first_after(d.toordinal()))
        delta = rnd.randint(-15, 25)
        assert (
            date.fromordinal(wd.add_workdays(start_wd.toordinal(), delta))
            == dates.add_workdays(start_wd, delta, cal)
        )
        d2 = start_wd + timedelta(days=rnd.randint(0, 40))
        assert wd.workdays_between(start_wd.toordinal(), d2.toordinal()) == dates.workdays_between(
            start_wd, d2, cal
        )

    # Subclass overriding is_workday must stay respected by schedule() — span crosses Wed Jan 13
    class _Skip13(dates.Calendar):
        def is_workday(self, d: date) -> bool:
            return d.day != 13 and super().is_workday(d)

    sub = _Skip13(weekend=frozenset({5, 6}), holidays=frozenset())
    pt = plan.read_plan("Build 5d\n! QA 4d", date(2027, 1, 11))
    sizes = [plan.size_of(s, [], "x") for s in pt.steps]
    sc = plan.schedule(pt.steps, sizes, [], sub, date(2027, 1, 11), None)
    assert sc.rows[0].end == date(2027, 1, 18), sc.rows[0]
    for row in sc.rows:
        assert sub.is_workday(row.start) and sub.is_workday(row.end)
        # Verify row spans exact size.days working days under _Skip13
        n = 0
        d = row.start
        while d <= row.end:
            n += int(sub.is_workday(d))
            d += timedelta(days=1)
        assert n == row.size.days


def test_tc_8061_schedule_keystroke_zero_dates_calls_and_fast(monkeypatch):
    """TC-8061 (LLR-6220.2): keystroke schedule invokes 0 dates.* calls and runs well under 50 ms."""
    pe = EXAMPLES["plan_engine"]
    cal = p1_fx.CAL
    pt = plan.read_plan(p1_fx.keystroke_text(), p1_fx.TODAY)
    hist = list(plan.finished_stages([(p1_fx.HIST_KEY, "Hist", p1_fx.hist_board(), cal)]))[:5000]
    held = p1_fx.perf_busy()
    sizes = [plan.size_of(s, hist, p1_fx.HIST_KEY) for s in pt.steps]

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

    monkeypatch.setattr(dates, "workdays_between", spy_wb)
    monkeypatch.setattr(dates, "add_workdays", spy_aw)
    sc = plan.schedule(pt.steps, sizes, held, cal, p1_fx.TODAY, pt.deadline)
    got = {
        "fits": sc.fits,
        "short": sc.short,
        "latest_start": sc.latest_start.isoformat() if sc.latest_start else None,
        "first_end": sc.rows[0].end.isoformat(),
        "finish": max(r.end for r in sc.rows).isoformat(),
    }
    assert got == pe["keystroke_schedule_result"]
    assert wb_calls == pe["schedule_dates_calls_after_expected"], wb_calls
    assert aw_calls == pe["schedule_dates_calls_after_expected"], aw_calls

    # Unpatched timing check (best of 5 after warm-up, < 50 ms)
    monkeypatch.undo()
    def run_ks():
        sz = [plan.size_of(s, hist, p1_fx.HIST_KEY) for s in pt.steps]
        return plan.schedule(pt.steps, sz, held, cal, p1_fx.TODAY, pt.deadline)

    run_ks()
    times = []
    gc.collect()
    gc.disable()
    try:
        for _ in range(5):
            t0 = time.perf_counter()
            run_ks()
            times.append(time.perf_counter() - t0)
    finally:
        gc.enable()
    assert min(times) * 1000 < pe["keystroke_threshold_ms"], times


def test_at_6220_plan_fast_ordinal_scheduling_and_equivalence(monkeypatch):
    """AT-6220 (HLR-6220): fast ordinal scheduling equivalence and speed."""
    test_tc_8060_workday_table_matches_custom_calendar_and_subclass()
    test_tc_8061_schedule_keystroke_zero_dates_calls_and_fast(monkeypatch)


# --------------------------------------------------------------------------- #
# HLR-6221 / LLR-6221.1..2 — B8-6 date.min / date.max guards in taskboard/plan.py
# --------------------------------------------------------------------------- #
def test_tc_8062_blocks_and_schedule_handle_date_min_solo_slot():
    """TC-8062 (LLR-6221.1): _blocks and schedule handle a solo slot starting on date.min."""
    cal = p1_fx.CAL
    blocks = plan._blocks([(date.min, date(1, 1, 5), "early")], cal)
    want = EXAMPLES["plan_engine"]["b86_expected_block"]
    assert [(a.isoformat(), b.isoformat(), lbl) for a, b, lbl in blocks] == [tuple(want)]

    pt = plan.read_plan("! Step A 2d", date(2026, 12, 23))
    sizes = [plan.size_of(s, [], "x") for s in pt.steps]
    sc = plan.schedule(
        pt.steps, sizes, [(date.min, date(1, 1, 5), "early")], cal, date(2026, 12, 23), None
    )
    assert len(sc.rows) == 1 and sc.rows[0].start == date(2026, 12, 23)


def test_tc_8063_window_schedule_and_real_days_handle_date_min_max():
    """TC-8063 (LLR-6221.2): _window, schedule(today=date.min), and _real_days(date.max) never overflow."""
    cal = dates.Calendar(weekend=frozenset({5, 6}), holidays=frozenset())
    win = plan._window(date(1, 1, 5), None, cal)
    assert win[0] == date.min and win[-1] == date(1, 1, 5)

    pt = plan.read_plan("Init 3d\n! Ship 2d", date.min)
    sizes = [plan.size_of(s, [], "x") for s in pt.steps]
    sc = plan.schedule(pt.steps, sizes, [], cal, date.min, date(1, 1, 10))
    assert sc.fits is True and sc.rows[0].start >= date.min

    # Late schedule on date.min (exercises previous-workday guard when first == date.min)
    sc_late = plan.schedule(pt.steps, sizes, [], cal, date.min, date(1, 1, 2))
    assert sc_late.fits is False and sc_late.latest_start is None

    # date.max boundary in _real_days
    assert plan._real_days(date.max, date.max, cal) == 1


def test_at_6221_plan_boundary_dates_no_overflow():
    """AT-6221 (HLR-6221): B8-6 date.min/date.max edge safety."""
    test_tc_8062_blocks_and_schedule_handle_date_min_solo_slot()
    test_tc_8063_window_schedule_and_real_days_handle_date_min_max()


# --------------------------------------------------------------------------- #
# HLR-6222 / LLR-6222.1..2 — B8-4 incremental/cached painting in plan_view.py
# --------------------------------------------------------------------------- #
async def test_tc_8064_plan_view_cursor_moves_skip_axis_and_board_rows(tmp_path, monkeypatch):
    """TC-8064 (LLR-6222.1): 4 cursor moves call plan_axis 0 times and board_rows 0 times."""
    import test_plan_view_app as pva

    pv_ex = EXAMPLES["plan_view"]
    axis_calls = 0
    board_calls = 0
    orig_axis = plan_view.plan_axis
    orig_board = plan_view.board_rows

    def spy_axis(*a, **kw):
        nonlocal axis_calls
        axis_calls += 1
        return orig_axis(*a, **kw)

    def spy_board(*a, **kw):
        nonlocal board_calls
        board_calls += 1
        return orig_board(*a, **kw)

    monkeypatch.setattr(plan_view, "plan_axis", spy_axis)
    monkeypatch.setattr(plan_view, "board_rows", spy_board)
    p2_fx.freeze(monkeypatch)
    app = p2_fx.make_app(p2_fx.build(tmp_path / "round"))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pva._open(pilot, app, p2_fx.TEXT)
        axis_calls = 0
        board_calls = 0
        for _ in range(4):
            await pilot.press("up")
            await p2_fx.settle(pilot)
        assert axis_calls == pv_ex["cursor_4_moves_axis_calls_after_expected"], axis_calls
        assert board_calls == pv_ex["cursor_4_moves_board_rows_calls_after_expected"], board_calls

        # Cache must invalidate on resize
        await pilot.resize_terminal(130, 32)
        await p2_fx.settle(pilot)
        assert axis_calls >= 1 and board_calls >= 1


async def test_tc_8065_plan_view_cached_frame_matches_uncached_plain_and_spans(
    tmp_path, monkeypatch
):
    """TC-8065 (LLR-6222.2): cached _compose_frame matches uncached plain+spans at 3 sizes."""
    import test_plan_view_app as pva

    p2_fx.freeze(monkeypatch)
    for w, h in ((196, 62), (118, 30), (80, 24)):
        app = p2_fx.make_app(p2_fx.build(tmp_path / f"r_{w}_{h}"))
        async with app.run_test(size=(w, h), notifications=True) as pilot:
            await pva._open(pilot, app, p2_fx.TEXT)
            screen = app.screen
            assert hasattr(screen, "_frame_cache"), "PlanView._frame_cache must exist"
            for _ in range(3):
                await pilot.press("up")
                await p2_fx.settle(pilot)
            cached = screen._compose_frame(screen.reading)
            screen._frame_cache.clear()
            uncached = screen._compose_frame(screen.reading)
            for key in ("head", "bars", "foot"):
                assert [_text_sig(r) for r in cached[key]] == [
                    _text_sig(r) for r in uncached[key]
                ], (w, h, key)
            assert _text_sig(cached["keys"]) == _text_sig(uncached["keys"]), (w, h)


async def test_at_6222_plan_view_incremental_cache_and_identity(tmp_path, monkeypatch):
    """AT-6222 (HLR-6222): B8-4 incremental paint cache hit + plain/span frame identity."""
    await test_tc_8064_plan_view_cursor_moves_skip_axis_and_board_rows(tmp_path / "a", monkeypatch)
    await test_tc_8065_plan_view_cached_frame_matches_uncached_plain_and_spans(
        tmp_path / "b", monkeypatch
    )


# --------------------------------------------------------------------------- #
# HLR-6223 / LLR-6223.1..2 — B8-7 sub-80-col bar clipping in plan_view.py
# --------------------------------------------------------------------------- #
async def test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16(tmp_path, monkeypatch):
    """TC-8066 (LLR-6223.1): at 40x12 & 60x16, #pv-bars uses nowrap and clips without wrapping."""
    import test_plan_view_app as pva

    p2_fx.freeze(monkeypatch)
    for size_name, (w, h), want_bars_w in (
        ("40x12", (40, 12), EXAMPLES["plan_view"]["widths_40"]["clipped_bars_w"]),
        ("60x16", (60, 16), EXAMPLES["plan_view"]["widths_60"]["clipped_bars_w"]),
    ):
        app = p2_fx.make_app(p2_fx.build(tmp_path / size_name))
        async with app.run_test(size=(w, h), notifications=True) as pilot:
            await pva._open(pilot, app, p2_fx.TEXT)
            screen = app.screen
            bars_widget = screen.query_one("#pv-bars")
            assert str(bars_widget.styles.text_wrap) == "nowrap", size_name
            for bar_row in screen._frame_rows["bars"]:
                assert cell_len(bar_row.plain) <= want_bars_w, (size_name, bar_row.plain)
            rows = p2_fx.lines(app)
            if size_name == "40x12":
                # Row 5 is line 1 (Diseño), Row 6 is line 2 (- Mockups) -> task chip stays on row 6!
                assert "Mockups" in rows[6] and "task" in rows[6], rows[5:9]
                assert "Revisión" in rows[7] and "task" in rows[7], rows[5:9]


async def test_tc_8067_plan_view_80_and_wider_unchanged(tmp_path, monkeypatch):
    """TC-8067 (LLR-6223.2): widths >= 80 keep bars width == w - field and TC-6869 passes."""
    import test_plan_view_app as pva

    for w in (80, 118, 196):
        pw = plan_view.plan_widths(w)
        assert pw.bars == w - pw.field, (w, pw)
    p2_fx.freeze(monkeypatch)
    app = p2_fx.make_app(p2_fx.build(tmp_path / "w80"))
    async with app.run_test(size=(80, 24), notifications=True) as pilot:
        await pva._open(pilot, app, p2_fx.TEXT)
        screen = app.screen
        assert str(screen.query_one("#pv-bars").styles.text_wrap) == "nowrap"
        assert all(cell_len(r.plain) == 56 for r in screen._frame_rows["bars"])
    await pva.test_tc_6869_under_80x24(tmp_path / "tc6869", monkeypatch, "40x12")


async def test_at_6223_plan_view_narrow_clip_and_wide_identity(tmp_path, monkeypatch):
    """AT-6223 (HLR-6223): B8-7 narrow bar clipping and >=80-col preservation."""
    await test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16(tmp_path / "a", monkeypatch)
    await test_tc_8067_plan_view_80_and_wider_unchanged(tmp_path / "b", monkeypatch)


# --------------------------------------------------------------------------- #
# HLR-6224 / LLR-6224.1..2 — B9-8 stat-keyed history cache in postmortem_view.py
# --------------------------------------------------------------------------- #
def test_tc_8068_postmortem_compile_for_caches_unchanged_history(tmp_path, monkeypatch):
    """TC-8068 (LLR-6224.1): unchanged history.jsonl hits _HISTORY_CACHE; returns copy; cap 16."""
    assert hasattr(postmortem_view, "_HISTORY_CACHE"), "_HISTORY_CACHE must exist"
    assert hasattr(postmortem_view, "_clear_history_cache"), "_clear_history_cache must exist"
    postmortem_view._clear_history_cache()

    built = pmv_fx.build(tmp_path / "round")
    board = models.Board.load(built.open)
    reads = 0
    compiles = 0
    seen_lists: list[list] = []
    orig_read = history.read
    orig_compile = postmortem_view.compile_postmortem

    def spy_read(*a, **kw):
        nonlocal reads
        reads += 1
        return orig_read(*a, **kw)

    def spy_compile(b, recs, pid, cal, today):
        nonlocal compiles
        compiles += 1
        seen_lists.append(recs)
        return orig_compile(b, recs, pid, cal, today)

    monkeypatch.setattr(history, "read", spy_read)
    monkeypatch.setattr(postmortem_view, "compile_postmortem", spy_compile)

    pm1, sk1, un1 = postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    # Mutating caller list on miss OR cache hit must never corrupt cached entry
    seen_lists[-1].clear()
    pm2, sk2, un2 = postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    seen_lists[-1].clear()
    pm3, sk3, un3 = postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)

    pc = EXAMPLES["postmortem_cache"]
    assert reads == pc["reads_on_two_unchanged_opens_after_expected"], reads
    assert compiles == 3, compiles
    assert sk1 == sk2 == sk3 and un1 == un2 == un3
    assert len(seen_lists[2]) > 0 and seen_lists[1] is not seen_lists[2]
    assert pm1 is not None and pm2 is not None and pm3 is not None
    assert pm1.summary == pm2.summary == pm3.summary

    # Cache capacity cap (<= 16 entries)
    cap = pc["cache_max_entries"]
    for i in range(cap + 5):
        bdir = tmp_path / f"cap_{i}"
        bdir.mkdir()
        bp = bdir / "board.json"
        b = models.Board([models.Project("P", "sky", id="p1")], [], path=bp)
        b.save_atomic()
        (bdir / "history.jsonl").write_text("", encoding="utf-8")
        postmortem_view.compile_for(b, bp, "p1", pmv_fx.TODAY)
    assert len(postmortem_view._HISTORY_CACHE) <= cap


def test_tc_8069_postmortem_cache_invalidates_on_edit_delete_or_swap(tmp_path, monkeypatch):
    """TC-8069 (LLR-6224.2): append, deletion/OSError, or reader swap invalidates cache immediately."""
    assert hasattr(postmortem_view, "_HISTORY_CACHE"), "_HISTORY_CACHE must exist"
    postmortem_view._clear_history_cache()

    built = pmv_fx.build(tmp_path / "round")
    board = models.Board.load(built.open)
    hpath = history.history_path(board.path)
    reads = 0
    orig_read = history.read

    def spy_read(*a, **kw):
        nonlocal reads
        reads += 1
        return orig_read(*a, **kw)

    monkeypatch.setattr(history, "read", spy_read)
    postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    assert reads == 1

    # Append a line -> st_size / st_mtime_ns changes -> cache miss, reads == 2
    with hpath.open("a", encoding="utf-8") as fh:
        fh.write(
            json.dumps({
                "kind": "status", "project": "p-acme", "from": "on_track", "to": "on_track",
                "at": "2026-12-18T10:00:00",
            }) + "\n"
        )
    postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    assert reads == EXAMPLES["postmortem_cache"]["reads_after_append_after_expected"], reads

    # Delete history.jsonl -> cache evicted, returns empty history (not stale cached records)
    hpath.unlink()
    pm_empty, sk_empty, un_empty = postmortem_view.compile_for(
        board, board.path, "p-acme", pmv_fx.TODAY
    )
    assert reads == 3 and sk_empty == 0 and un_empty is False
    assert pm_empty is not None and pm_empty.slips.slips == 0

    # Recreate file, populate cache, then swap history.read -> bypasses cached reader!
    hpath.write_text("", encoding="utf-8")
    postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    alt_calls = 0

    def alt_read(*a, **kw):
        nonlocal alt_calls
        alt_calls += 1
        return ([], 0)

    monkeypatch.setattr(history, "read", alt_read)
    postmortem_view.compile_for(board, board.path, "p-acme", pmv_fx.TODAY)
    assert alt_calls == 1


def test_at_6224_postmortem_history_cache_hit_and_invalidation(tmp_path, monkeypatch):
    """AT-6224 (HLR-6224): B9-8 history cache hit, copy isolation, capacity cap, and invalidation."""
    test_tc_8068_postmortem_compile_for_caches_unchanged_history(tmp_path / "a", monkeypatch)
    test_tc_8069_postmortem_cache_invalidates_on_edit_delete_or_swap(tmp_path / "b", monkeypatch)
