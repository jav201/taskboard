"""Batch 12 inc12B tests — Zero-flake cross-platform CI & CaptureView._flush timer hygiene.

Requirements: .dev-flow/2026-12-23-batch-01/inc12B/01-requirements.md
  US-6202 · HLR-6210..6214 · LLR-6210.1..6214.2 · AT-6210..6214 · TC-8030..TC-8037
"""
from __future__ import annotations

import inspect
import json
import re
from datetime import date
from pathlib import Path

import pytest

import milestone_row_fixture as mr_fx
import plan_view_fixture as pv_fx
import postmortem_fixture as pm_fx
from taskboard import app as app_mod
from taskboard import dates, models, postmortem, views
from taskboard.app import CaptureView, TaskboardApp

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-23-batch-01/inc12B/examples/examples.json").read_text(
        encoding="utf-8"
    )
)


def _mini_board(tmp_path: Path) -> models.Board:
    tmp_path.mkdir(parents=True, exist_ok=True)
    p = models.Project(name="Alpha", color="sky", id="p-a", due_date="2027-01-20")
    t = models.Task(id="t1", project_id="p-a", title="Sample task", phase="Doing",
                    due_date="2027-01-05")
    b = models.Board([p], [t], path=tmp_path / "board.json",
                     settings={"migrations": {"links": 1, "milestones": 1},
                               "seen_view_renumber_2026_07": True})
    b.save_atomic()
    return b


@pytest.fixture(scope="module")
def pm_load(tmp_path_factory):
    return pm_fx.build_load(tmp_path_factory.mktemp("pm12b"))


# --------------------------------------------------------------------------- #
# HLR-6210 / LLR-6210.1..2 — CaptureView._flush timer cancellation & OSError
# --------------------------------------------------------------------------- #
async def test_tc_8030_capture_flush_cancels_pending_timer(tmp_path, monkeypatch):
    """TC-8030 (LLR-6210.1): CaptureView._flush stops & clears self._timer on save and no-op."""
    b = _mini_board(tmp_path)
    app = TaskboardApp(board_path=b.path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.press("n")
        await pilot.pause()
        view = app.screen
        assert isinstance(view, CaptureView)

        # Dirty edit arms 1.0 s debounce timer
        await pilot.press("x")
        await pilot.pause()
        assert view._unsaved()
        assert view._timer is not None

        calls: list[bool] = []
        real_flush = CaptureView._flush

        def spy_flush(self):
            ok = real_flush(self)
            calls.append(ok)
            return ok

        monkeypatch.setattr(CaptureView, "_flush", spy_flush)

        # Explicit flush saves and stops/clears self._timer -> no delayed _idle() flush
        assert view._flush() is True
        assert view._timer is None
        assert calls == [True]
        await pilot.pause(1.15)
        assert calls == [True], f"delayed _idle flush fired unexpectedly: {calls}"

        # Clean no-op arm: type then backspace back to saved state (timer armed, not unsaved)
        await pilot.press("y")
        await pilot.pause()
        await pilot.press("backspace")
        await pilot.pause()
        assert not view._unsaved()
        assert view._timer is not None
        assert view._flush() is True
        assert view._timer is None


async def test_tc_8031_capture_flush_oserror_preserves_unsaved_and_recovery(tmp_path, monkeypatch):
    """TC-8031 (LLR-6210.2): OSError returns False, keeps unsaved/warning; recovery clears timer."""
    b = _mini_board(tmp_path)
    app = TaskboardApp(board_path=b.path)
    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.press("n")
        await pilot.pause()
        view = app.screen
        assert isinstance(view, CaptureView)

        await pilot.press("x")
        await pilot.pause()
        assert view._unsaved()
        assert view._timer is not None

        notices: list[tuple] = []
        real_notify = app.notify

        def spy_notify(msg, *a, **kw):
            notices.append((str(msg), kw.get("severity")))
            return real_notify(msg, *a, **kw)

        real_write = app.inbox.write_pad

        def boom(_text):
            raise OSError("disk full")

        monkeypatch.setattr(app, "notify", spy_notify)
        monkeypatch.setattr(app.inbox, "write_pad", boom)
        assert view._flush() is False
        assert view._unsaved() is True
        assert any("disk full" in m and sev == "warning" for m, sev in notices), notices

        # Recovery write succeeds and clears the pending timer
        monkeypatch.setattr(app.inbox, "write_pad", real_write)
        assert view._flush() is True
        assert view._unsaved() is False
        assert view._timer is None


async def test_at_6210_capture_flush_timer_hygiene(tmp_path, monkeypatch):
    """AT-6210 (HLR-6210): CaptureView._flush timer cancel on save/no-op + OSError preservation."""
    await test_tc_8030_capture_flush_cancels_pending_timer(tmp_path / "a", monkeypatch)
    await test_tc_8031_capture_flush_oserror_preserves_unsaved_and_recovery(
        tmp_path / "b", monkeypatch
    )


# --------------------------------------------------------------------------- #
# HLR-6211 / LLR-6211.1..2 — test_report_cli.py UTC-midnight rollover immunity
# --------------------------------------------------------------------------- #
def test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today():
    """TC-8032 (LLR-6211.1): no frozen TODAY in test_report_cli.py; resolve_report_day contract."""
    import test_report_cli as rc

    assert not hasattr(rc, "TODAY"), "module-level frozen TODAY must be removed"
    src = Path(rc.__file__).read_text(encoding="utf-8")
    assert re.findall(r"\bTODAY\b", src) == []
    assert hasattr(rc, "resolve_report_day")

    cases = EXAMPLES["report_cli"]["rollover_cases"]
    for key in ("same_day", "rollover_next", "rollover_prev"):
        c = cases[key]
        assert rc.resolve_report_day(c["before"], c["after"], c["names"]) == c["expected"], key
    for key in ("reject_out_of_bracket", "reject_mixed_dates", "reject_no_dated_files"):
        c = cases[key]
        with pytest.raises(AssertionError):
            rc.resolve_report_day(c["before"], c["after"], c["names"])


def test_tc_8033_report_cli_brackets_subprocess_and_bytes(tmp_path):
    """TC-8033 (LLR-6211.2): cli() brackets (day_before, day_after) and TC-4107 uses resolved day."""
    import test_report_cli as rc

    assert hasattr(rc, "resolve_report_day")
    home, files = rc.make_home(tmp_path / "h")
    r = rc.cli(home, "--board", str(files["alpha"]), "--report", stdin="")
    assert r.returncode == 0, r.stderr
    assert hasattr(r, "day_before") and hasattr(r, "day_after")
    date.fromisoformat(r.day_before)
    date.fromisoformat(r.day_after)
    day = rc.resolve_report_day(r.day_before, r.day_after, rc.lines(r))
    assert rc.reports_in(files, "alpha") == [f"deck-{day}.html", f"workspace-{day}.html"]
    rc.test_TC_4107_the_cli_bytes_equal_the_h_path_bytes(tmp_path / "c4107")


def test_at_6211_report_cli_midnight_immunity(tmp_path):
    """AT-6211 (HLR-6211): midnight-safe date bracketing across test_report_cli.py."""
    test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today()
    test_tc_8033_report_cli_brackets_subprocess_and_bytes(tmp_path)


# --------------------------------------------------------------------------- #
# HLR-6212 / LLR-6212.1 — PlanView deterministic burst debounce
# --------------------------------------------------------------------------- #
async def test_tc_8034_plan_view_burst_debounce_deterministic_under_stall(tmp_path, monkeypatch):
    """TC-8034 (LLR-6212.1): deterministic set_timer burst survives 0.15 s stall and checks stop()."""
    import test_plan_view_app as pva

    assert hasattr(pva, "_run_burst_deterministic")
    burst = EXAMPLES["plan_view_burst"]
    pv_fx.freeze(monkeypatch)
    app = pv_fx.make_app(pv_fx.build(tmp_path / "round"))
    g = pva.Geo("196x62")
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await pva._open(pilot, app, pv_fx.TEXT + "\n")
        readings = pv_fx.spy_engine(monkeypatch, "read_plan")
        timers, live = await pva._run_burst_deterministic(
            pilot, app.screen, burst["burst_keys"], monkeypatch,
            stall_s=burst["simulated_stall_seconds"],
        )
        assert len(timers) == burst["burst_key_count"]
        assert sum(t.stopped for t in timers[:-1]) == burst["expected_stopped_timers"]
        assert readings == [], "no eager reading before the surviving timer fires"
        live.cb()
        await pv_fx.settle(pilot)
        assert len(readings) == burst["expected_recomputes"]
        assert readings[0][0][0] == pv_fx.TEXT + "\n" + burst["burst_keys"]
        row = pv_fx.grid(app)[pv_fx.bar_row(app, 10)]
        assert g.chip_of(row).strip() == burst["final_chip"]


async def test_at_6212_plan_view_burst_no_wall_clock_flake(tmp_path, monkeypatch):
    """AT-6212 (HLR-6212): both burst tests use _run_burst_deterministic and survive stall."""
    import test_plan_view_app as pva

    await test_tc_8034_plan_view_burst_debounce_deterministic_under_stall(tmp_path, monkeypatch)
    assert "_run_burst_deterministic" in inspect.getsource(pva.test_at_5842_the_bars_live)
    assert "_run_burst_deterministic" in inspect.getsource(
        pva.test_tc_6818_the_preview_after_each_idle
    )


# --------------------------------------------------------------------------- #
# HLR-6213 / LLR-6213.1 — Milestone row board_frame viewport settle before refresh
# --------------------------------------------------------------------------- #
class _MrToday(date):
    @classmethod
    def today(cls):
        return mr_fx.TODAY


def _mr_home(tmp_path: Path, monkeypatch) -> Path:
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    for mod in (app_mod, models, views):
        monkeypatch.setattr(mod, "date", _MrToday)
    return tmp_path / ".taskboard"


async def test_tc_8035_milestone_board_frame_settles_viewport_before_refresh(tmp_path, monkeypatch):
    """TC-8035 (LLR-6213.1): board_frame settles #viewport height BEFORE calling refresh_view."""
    import test_milestone_row_at as mr
    from textual.events import Resize
    from textual.geometry import Size

    home = _mr_home(tmp_path / "h", monkeypatch)
    size = tuple(EXAMPLES["milestone_resize"]["folding_size"])
    quiet = [mr.T("q1", "pq", "Rota sheet", "Next", 0, 6),
             mr.T("q2", "pq", "Audit log", "Next", 1, 8)]
    async with mr.gantt(home, size=size, sel="tq1", extra=quiet,
                        extra_projects=[mr_fx.project("pq", "Quiet ops")]) as (app, pilot):
        vp_before = app.query_one("#viewport").size.height
        status_h = app.query_one("#statusline").region.height
        seen_vp_heights: list[int] = []
        real_refresh = app.refresh_view

        def spy_refresh(*a, **kw):
            seen_vp_heights.append(app.query_one("#viewport").size.height)
            return real_refresh(*a, **kw)

        # Simulate a slow CI runner where Resize layout settles on the next event-loop tick
        # after pilot.resize_terminal returns (before an explicit post-resize pause).
        async def delayed_resize(width: int, height: int) -> None:
            new_size = Size(width, height)
            app._driver._size = new_size
            app.call_later(app.post_message, Resize(new_size, new_size))

        monkeypatch.setattr(app, "refresh_view", spy_refresh)
        monkeypatch.setattr(pilot, "resize_terminal", delayed_resize)
        await mr.board_frame(app, pilot, size)
        assert seen_vp_heights, "board_frame did not call refresh_view"
        assert all(h == vp_before + status_h for h in seen_vp_heights), (
            f"refresh_view saw stale #viewport height(s) {seen_vp_heights} "
            f"(expected {vp_before + status_h})"
        )
        assert "not shown" not in app.query_one("#board").render().plain


async def test_at_6213_milestone_folding_deterministic(tmp_path, monkeypatch):
    """AT-6213 (HLR-6213): viewport settles before refresh and AT-4602 folding passes 3/3 runs."""
    import test_milestone_row_at as mr

    await test_tc_8035_milestone_board_frame_settles_viewport_before_refresh(
        tmp_path / "vp", monkeypatch
    )
    for i in range(3):
        home = _mr_home(tmp_path / f"fold{i}", monkeypatch)
        await mr.test_AT_4602_folding(home)


# --------------------------------------------------------------------------- #
# HLR-6214 / LLR-6214.1..2 — Postmortem B9-7 deterministic op-count checks
# --------------------------------------------------------------------------- #
def test_tc_8036_postmortem_load_deterministic_op_counts(pm_load, monkeypatch):
    """TC-8036 (LLR-6214.1): TC-7256 deterministic op counts (workdays_between==0, passes==1)."""
    import test_postmortem_bounds as pb

    assert hasattr(pb, "test_tc_7256_deterministic_op_counts")
    pb.test_tc_7256_deterministic_op_counts(pm_load, monkeypatch)


def test_tc_8037_postmortem_wide_deterministic_op_counts(pm_load, monkeypatch):
    """TC-8037 (LLR-6214.2): TC-7257 deterministic op counts (Days.__call__ O(entries))."""
    import test_postmortem_bounds as pb

    assert hasattr(pb, "test_tc_7257_deterministic_op_counts")
    pb.test_tc_7257_deterministic_op_counts(pm_load, monkeypatch)


def test_at_6214_postmortem_op_counts_cpu_independent(pm_load, monkeypatch):
    """AT-6214 (HLR-6214): op-count tests pass and deterministically kill DAY_BY_DAY on any CPU."""
    import test_postmortem_bounds as pb

    test_tc_8036_postmortem_load_deterministic_op_counts(pm_load, monkeypatch)
    test_tc_8037_postmortem_wide_deterministic_op_counts(pm_load, monkeypatch)

    # Negative control: DAY_BY_DAY mutant must fail deterministically regardless of CPU speed
    monkeypatch.setattr(
        postmortem._Workdays,
        "between",
        lambda self, a, b: dates.workdays_between(a, b, pm_fx.CAL),
    )
    with pytest.raises(AssertionError):
        pb.test_tc_7256_deterministic_op_counts(pm_load, monkeypatch)
