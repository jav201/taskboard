"""incR2, the metrics engine (batch 2026-12-18-batch-02 · US-5904, US-5903), layer 0: damaged
lines through R1's reader, hostile stored values, purity and the bounds of
`taskboard.postmortem.compile_postmortem` (`02-test-cases-R2.md`, file B).

AT-5941, AT-5942 · TC-7211, TC-7213, TC-7228, TC-7229, TC-7238/2, TC-7242/2, TC-7246, TC-7248/2,
TC-7250..TC-7257, TC-7262/2, TC-7269, TC-7270/2 (HLR-5931, HLR-5932, HLR-5934, HLR-5937..HLR-5942).

Every expected value is read from `incR2/examples/examples.json` (`ex()`). The timed cases use
`tests/plan_fixture.timed` and `assert_within` (a warm-up, the best of 5, the GC paused, a
printed `TIMING` line, R-E4-B8-12), so the windows-latest run states its own times. The engine
is reached lazily inside each body: the file collects on base and every node fails RED there.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from plan_fixture import assert_within, timed
from postmortem_fixture import (CAL, FX, LINES, MSG, ONE, PID, PROJECTS, REACH, REPO, TODAY,
                                build_load, by_id, compile_postmortem, day, ex, fx, need, plain,
                                records, seal)
from taskboard import dates, entries, models, views

assert fx                                    # the pytest fixture most tests here take
THRESHOLD = ex("constants", "threshold_seconds")


@pytest.fixture(scope="module")
def load(tmp_path_factory):
    """The performance load (`performance.recipe`), written by R1's writer and read by R1's
    reader once for the module, outside every timer."""
    return build_load(tmp_path_factory.mktemp("carga"))


def _within(text):
    d = models.parse_iso(text) if isinstance(text, str) else None
    return d if d is not None and abs((d - TODAY).days) <= REACH else None


def _far(line: str) -> bool:
    """A line whose record would be read with a moment out of reach."""
    try:
        obj = json.loads(line)
        return isinstance(obj, dict) and _within(datetime.fromisoformat(obj["at"]).date()
                                                 .isoformat()) is None
    except (ValueError, KeyError, TypeError):
        return False


def _case_kind(line: str):
    try:
        obj = json.loads(line)
    except ValueError:
        return None
    return obj.get("kind") if isinstance(obj, dict) else None


def _sealed_compiles(fx, keys) -> dict:
    cp = compile_postmortem()
    for key in keys:                            # warm: every lazy import done before sealing
        cp(fx.board, fx.records, PID[key], CAL, TODAY)
    with pytest.MonkeyPatch.context() as mp:
        patched = seal(mp)
        got = {key: cp(fx.board, fx.records, PID[key], CAL, TODAY) for key in keys}
    assert patched, "no clock seam was found to patch"
    return {key: plain(v) for key, v in got.items()}


# =========================================================================== #
# acceptance tests
# =========================================================================== #
def test_at_5941_hostile_input(fx):
    """AT-5941 (HLR-5941, LLR-5941.1–.3): Hostil compiles to its example; the five unknown
    projects give None; each `skipped.cases` line alone, through R1's reader, compiles with no
    exception."""
    assert fx.plain("p-hostil") == ex("hostil")
    cp = compile_postmortem()
    assert [plain(cp(fx.board, fx.records, pid, CAL, TODAY))
            for pid in ("p-nada", ["p-acme"], None)] == \
        [ex("unknown_project", k) for k in ("p-nada", "list_id", "none_id")]
    assert cp(None, fx.records, "p-acme", CAL, TODAY) is None
    for i, case in enumerate(ex("skipped", "cases")):
        recs, rs = records(fx.folder / f"case{i}", [case["line"]])
        assert (rs, len(recs)) == (case["reader_skipped"], case["records_read"]), case["line"]
        assert fx.compile("p-hostil", records=recs).skipped_records == case["skipped"]


def test_at_5942_pure_and_bounded(fx, load):
    """AT-5942 (HLR-5942, LLR-5942.1–.5): AT-5930's compilations under the sealed clock and file
    seams give the same results; the two timed cases return within 0.2 s."""
    got = _sealed_compiles(fx, ("acme", "app", "initech", "hostil"))
    assert got == {k: ex(k) for k in ("acme", "app", "initech", "hostil")}
    cp = compile_postmortem()
    best, times, pm = timed(lambda: cp(load.board, load.records, "p-perf", CAL, TODAY))
    assert_within("AT-5942 load (2,000 tasks, 50,000 records)", THRESHOLD, best, times)
    assert len(pm.stages.rows) == ex("performance", "load_result", "stage_rows")
    best, times, pm = timed(lambda: cp(load.wide, load.records, "p-wide", CAL, TODAY))
    assert_within("AT-5942 wide (1,000 entries over 40 years)", THRESHOLD, best, times)
    assert len(pm.entries.weeks) == ex("performance", "wide_result", "weeks")


# =========================================================================== #
# the records read and skipped (HLR-5931)
# =========================================================================== #
def test_tc_7211_far_moments_are_skipped_and_counted(fx):
    """TC-7211 (LLR-5931.4/1): a record whose moment is out of reach (R1's reader keeps it) is
    left out and counted in `skipped_records`: 1 alone, 2 on Hostil's board."""
    far = [c for c in ex("skipped", "cases") if _far(c["line"])]
    assert len(far) == ex("skipped", "total")
    for i, case in enumerate(far):
        recs, rs = records(fx.folder / f"far{i}", [case["line"]])
        assert (rs, len(recs)) == (0, 1) == (case["reader_skipped"], case["records_read"])
        pm = fx.compile("p-hostil", records=recs)
        assert pm.skipped_records == case["skipped"] == 1
    hostil = fx.compile("p-hostil")
    assert hostil.skipped_records == ex("hostil", "skipped_records") == \
        ex("mutants", "moment_no_reach", "shipped_rule")


def test_tc_7213_unread_kinds_are_ignored_not_skipped(fx):
    """TC-7213 (LLR-5931.6/1): an R1 kind R2 does not read (`blocked`, `deleted`) is kept by the
    reader, left out of every section and not counted as skipped."""
    unread = [c for c in ex("skipped", "cases")
              if _case_kind(c["line"]) in ex("constants", "r1_kinds")
              and _case_kind(c["line"]) not in ex("constants", "kinds")]
    assert sorted(_case_kind(c["line"]) for c in unread) == ["blocked", "deleted"]
    for i, case in enumerate(unread):
        recs, rs = records(fx.folder / f"unread{i}", [case["line"]])
        assert (rs, len(recs)) == (case["reader_skipped"], case["records_read"]) == (0, 1)
        for key in ("acme", "hostil"):
            assert fx.compile(PID[key], records=recs).skipped_records == case["skipped"] == 0
    assert {r["kind"] for r in fx.records} >= {"blocked", "deleted"}
    assert fx.compile("p-acme").skipped_records == ex("acme", "skipped_records") == \
        ex("mutants", "unknown_kind_skipped", "shipped_rule")


# =========================================================================== #
# the working-day counts (HLR-5932, HLR-5942)
# =========================================================================== #
def test_tc_7262_the_signed_count(fx):
    """TC-7262 (LLR-5932.7/2, partial: the private index): the signed working days, positive
    forward and negative backward (`workdays_check.examples`)."""
    wd = need("taskboard.postmortem", "_Workdays")(CAL, TODAY)
    for key, value in ex("workdays_check", "examples").items():
        method, a, b = key.split("_")
        if method == "signed":
            assert wd.signed(day(a), day(b)) == value, key
            assert value == dates.workdays_between(day(a), day(b), CAL), key


def test_tc_7270_the_size_end_by_the_index(fx):
    """TC-7270 (LLR-5932.9/2, partial: the private index, R-E3-B9-19): the index's size end
    equals R3's `dates.add_workdays` count for 400 seeded starts and sizes across the reach
    window; the window's last working day is a size end, and a size ending past it gives none."""
    wd = need("taskboard.postmortem", "_Workdays")(CAL, TODAY)
    lo, hi = TODAY - timedelta(days=REACH), TODAY + timedelta(days=REACH)
    rnd = random.Random(5932)
    for _ in range(400):
        a = lo + timedelta(days=rnd.randrange(0, 2 * REACH + 1))
        n = rnd.randrange(1, 300)
        want = dates.add_workdays(a, n - 1 if CAL.is_workday(a) else n, CAL)
        assert wd.size_end(a, n) == (want if want <= hi else None), (a, n)
    for start, n, want in (ex("size_end", "window_last_workday"), ex("size_end", "past_window")):
        assert wd.size_end(day(start), n) == day(want), (start, n)
    assert day(ex("size_end", "window_last_workday", 0)) == \
        dates.last_workday_on_or_before(hi, CAL)


def test_tc_7255_the_index_counts_as_workdays_between(fx):
    """TC-7255 (LLR-5942.3/1, partial: the private index): 852 pairs — every pair of the
    fixture's stage days, 400 seeded pairs across the reach window, its ends — counted equal to
    `dates.workdays_between` three ways (elapsed, both ends, signed)."""
    wd = need("taskboard.postmortem", "_Workdays")(CAL, TODAY)
    w = ex("workdays_check")
    lo, hi = TODAY - timedelta(days=REACH), TODAY + timedelta(days=REACH)
    assert [lo.isoformat(), hi.isoformat()] == w["window"]
    days_ = sorted({d for p in fx.board.projects for s in p.stages
                    for k in ("start", "end", "closed") if (d := _within(s.get(k)))})
    pairs = [(a, b) for a in days_ for b in days_ if a <= b]
    rnd = random.Random(5930)                   # compute_examples.py main(): the seeded pairs
    for _ in range(400):
        a = lo + timedelta(days=rnd.randrange(0, 2 * REACH + 1))
        b = a + timedelta(days=rnd.randrange(0, 900))
        if b <= hi:
            pairs.append((a, b))
    pairs += [(lo, hi), (lo, lo), (hi, hi), (TODAY, TODAY)]
    assert len(pairs) == w["pairs"]
    bad = [(a.isoformat(), b.isoformat()) for a, b in pairs
           if wd.between(a, b) != dates.workdays_between(a, b, CAL)
           or wd.through(a, b) != dates.workdays_between(a - ONE, b, CAL)
           or wd.signed(b, a) != -dates.workdays_between(a, b, CAL)]
    assert (len(bad), bad[:3]) == (w["mismatches"], w["first_bad"])
    for key, value in w["examples"].items():
        method, a, b = key.split("_")
        assert getattr(wd, method)(day(a), day(b)) == value, key


def test_tc_7255_counts_through_the_public_call(fx):
    """TC-7255 (LLR-5942.3/2): the roadblocks' and stages' counts of Portal Acme, as the public
    call gives them, equal `dates.workdays_between` on the result's own days."""
    pm = fx.plain("p-acme")
    assert (pm["roadblocks"], pm["stages"]) == (ex("acme", "roadblocks"), ex("acme", "stages"))
    end = day(pm["end"])
    for r in pm["roadblocks"]["rows"]:
        assert r["days_open"] == dates.workdays_between(day(r["opened"]),
                                                        day(r["resolved"]) or end, CAL)
        for s in r["silent"]:
            assert s["days"] == dates.workdays_between(day(s["start"]) - ONE, day(s["end"]), CAL)
    for r in pm["stages"]["rows"]:
        ps, pe, st, cl = (day(r[k]) for k in ("planned_start", "planned_end", "start", "closed"))
        assert r["planned_days"] == max(1, dates.workdays_between(ps - ONE, pe, CAL))
        assert r["actual_days"] == dates.workdays_between(st - ONE, cl, CAL)
        assert r["start_shift"] == dates.workdays_between(ps, st, CAL)


# =========================================================================== #
# the roadblocks (HLR-5934)
# =========================================================================== #
def test_tc_7269_the_last_silence_equals_the_trays_count(fx):
    """TC-7269 (LLR-5934.4/3, R-OWN-9-2): for the open roadblock of an open project, the tray's
    own count (`views.silent_wd`, R0b) equals the compilation's last silence."""
    proj = fx.board.project_by_id("p-initech")
    rows = fx.plain("p-initech")["roadblocks"]["rows"]
    tray = []
    for rb in entries.open_roadblocks(proj, TODAY):
        row = by_id(rows, "entry_id", rb.entry.id)
        tray.append({"entry": rb.entry.id, "next": rb.next,
                     "tray_wd": views.silent_wd(rb.next, TODAY, CAL),
                     "last_span_days": row["silent"][-1]["days"] if row["silent"] else 0,
                     "days_silent": row["days_silent"]})
    assert tray == ex("tray_check", "initech")
    assert tray and all(t["tray_wd"] == t["last_span_days"] for t in tray)
    assert ex("tray_check", "equal") is True


def test_tc_7228_a_resolution_before_the_opening_counts_zero(fx):
    """TC-7228 (LLR-5934.5/1): a roadblock resolved before it opened counts 0 days open and 0
    without follow-up (Hostil `x02`)."""
    x02 = by_id(fx.plain("p-hostil")["roadblocks"]["rows"], "entry_id", "x02")
    assert x02 == by_id(ex("hostil", "roadblocks", "rows"), "entry_id", "x02")
    assert day(x02["resolved"]) < day(x02["opened"])
    assert (x02["days_open"], x02["days_silent"]) == (0, 0)
    assert x02["days_open"] == ex("mutants", "resolved_ignored_when_early", "shipped_rule")


def test_tc_7229_out_of_reach_entries_are_skipped(fx):
    """TC-7229 (LLR-5934.6/1): an entry whose day is out of reach is left out of every section
    and counted in `skipped_entries`."""
    far = [e["id"] for e in FX["entries"]["p-hostil"] if _within(e["at"]) is None]
    pm = fx.plain("p-hostil")
    assert pm["skipped_entries"] == len(far) == ex("hostil", "skipped_entries")
    assert not {r["entry_id"] for r in pm["roadblocks"]["rows"]} & set(far)
    assert pm["entries"]["weeks"] == ex("hostil", "entries", "weeks")
    assert pm["entries"]["totals"] == ex("hostil", "entries", "totals")
    assert fx.compile("p-acme").skipped_entries == ex("acme", "skipped_entries")


# =========================================================================== #
# the unforeseen, the slips, the phases and the notes of Hostil
# =========================================================================== #
def test_tc_7238_offset_and_far_stamps_are_unknown(fx):
    """TC-7238 (LLR-5937.3/2): a `created` stamp with an offset or out of reach is no known added
    day: 2 unknown, `2 tasks have no known added day`."""
    got = fx.plain("p-hostil")["unforeseen"]
    assert got == ex("hostil", "unforeseen")
    assert got["notes"] == [MSG["unknown_many"].format(n=got["unknown"])]
    assert got["unknown"] == ex("hostil", "unforeseen", "unknown")


def test_tc_7242_null_or_far_days_are_not_slips(fx):
    """TC-7242 (LLR-5938.3/2): a change from or to null or a far day is no slip: `h-t1` 1 slip of
    2; stage `h6`'s end changes give no row."""
    got = fx.plain("p-hostil")["slips"]
    assert got["rows"] == ex("hostil", "slips", "rows")
    assert (got["slips"], got["days"]) == (ex("hostil", "slips", "slips"),
                                           ex("hostil", "slips", "days"))
    assert "h6" not in [r["ref_id"] for r in got["rows"]]
    assert any(r["kind"] == "stage_changed" and r.get("stage") == "h6" and r["field"] == "end"
               for r in fx.records)


def test_tc_7246_a_phase_off_the_board_is_left_out(fx):
    """TC-7246 (LLR-5939.3/1): a stay in a phase not on the board is left out of the rows and
    counted in `left_out`."""
    got = fx.plain("p-hostil")["phases"]
    assert (got["rows"], got["left_out"]) == (ex("hostil", "phases", "rows"),
                                              ex("hostil", "phases", "left_out"))
    assert {r["phase"] for r in got["rows"]} <= set(FX["phases"])
    assert fx.compile("p-acme").phases.left_out == ex("acme", "phases", "left_out")


def test_tc_7248_no_data_before_the_first_phase_move(fx):
    """TC-7248 (LLR-5940.2/2): Hostil started before the first phase move: its phase section
    says `no data before <the phase moves' first day>`."""
    got = fx.plain("p-hostil")["phases"]
    assert got["notes"] == ex("hostil", "phases", "notes")
    assert got["notes"] == [MSG["gap_before"].format(day=got["since"])]


# =========================================================================== #
# hostile stored values (HLR-5941)
# =========================================================================== #
def test_tc_7250_texts_come_back_as_held(fx):
    """TC-7250 (LLR-5941.1/1): names, titles, texts and handles come back as the board holds
    them, markup included."""
    pm = fx.plain("p-hostil")
    proj = fx.board.project_by_id("p-hostil")
    h6 = by_id(pm["stages"]["rows"], "stage_id", "h6")
    assert h6["name"] == by_id(proj.stages, "id", "h6")["name"] == \
        by_id(FX["stages"]["p-hostil"], "id", "h6")["name"]
    x02 = by_id(pm["roadblocks"]["rows"], "entry_id", "x02")
    assert (x02["text"], x02["owner"]) == (by_id(FX["entries"]["p-hostil"], "id", "x02")["text"],
                                           by_id(FX["entries"]["p-hostil"], "id", "x02")["owner"])
    title = fx.board.task_by_id("h-t1").title
    assert title == ex("texts", "loaded_title")
    assert by_id(pm["unforeseen"]["rows"], "task_id", "h-t1")["title"] == title
    assert by_id(pm["slips"]["rows"], "ref_id", "h-t1")["title"] == title
    assert pm["name"] == proj.name


def test_tc_7250_a_control_byte_held_in_memory_comes_back(fx):
    """TC-7250 (LLR-5941.1/2): a title held in memory with its ESC byte (the loader would have
    removed it) comes back with it."""
    fx.board.task_by_id("h-t1").title = ex("texts", "in_memory_title")
    pm = fx.compile("p-hostil")
    assert pm.unforeseen.rows[0].title == ex("texts", "in_memory_title")
    assert "\x1b" in pm.unforeseen.rows[0].title


def test_tc_7251_far_stored_days_read_as_none(fx):
    """TC-7251 (LLR-5941.2/1): a stored day out of reach or not a day reads as no day, never
    raising: Borde's start, Del año 9999's `created`, `h-t1`'s due to 9999-12-31."""
    pm = fx.plain("p-hostil")
    borde = by_id(pm["stages"]["rows"], "name", "Borde")
    assert (borde["planned_start"], borde["start"]) == (None, None)
    far = [t.id for t in fx.board.tasks if t.project_id == "p-hostil" and t.created
           and _within(t.created[:10]) is None]
    assert len(far) == 1 and far[0] not in [r["task_id"] for r in pm["unforeseen"]["rows"]]
    assert pm["unforeseen"]["unknown"] == ex("hostil", "unforeseen", "unknown")
    assert by_id(pm["slips"]["rows"], "ref_id", "h-t1")["slips"] == \
        by_id(ex("hostil", "slips", "rows"), "ref_id", "h-t1")["slips"]
    assert pm == ex("hostil") and ex("mutants", "no_reach", "shipped_rule") == "no exception"


def test_tc_7252_any_board_and_any_line_never_raise(fx):
    """TC-7252 (LLR-5941.3/1): Hostil and the five unknown-project calls give a result or None;
    each of the 19 `skipped.cases` lines alone, through R1's reader, compiles with no
    exception, the reader and the engine each counting their own skips."""
    from types import SimpleNamespace
    cp = compile_postmortem()
    assert fx.compile("p-hostil") is not None
    for board, pid in ((fx.board, "p-nada"), (fx.board, ["p-acme"]), (fx.board, None),
                       (None, "p-acme"), (SimpleNamespace(), "p-acme")):
        assert cp(board, fx.records, pid, CAL, TODAY) is None
    cases = ex("skipped", "cases")
    assert len(cases) == 19
    assert sum(c["reader_skipped"] for c in cases) == ex("skipped", "reader_total")
    for i, case in enumerate(cases):
        recs, rs = records(fx.folder / f"line{i}", [case["line"]])
        assert (rs, len(recs)) == (case["reader_skipped"], case["records_read"])
        for key in PROJECTS:
            pm = fx.compile(PID[key], records=recs)
            assert pm is not None and pm.skipped_records == case["skipped"], (key, case["line"])


# =========================================================================== #
# pure and bounded (HLR-5942)
# =========================================================================== #
def test_tc_7253_no_file_no_clock(fx):
    """TC-7253 (LLR-5942.1/1): with every file seam and the `date.today`/`datetime.now` seams of
    the engine and its four imports made to raise, Portal Acme and Hostil come out equal."""
    got = _sealed_compiles(fx, ("acme", "hostil"))
    assert got == {"acme": ex("acme"), "hostil": ex("hostil")}


class _NoEnviron:
    """`os.environ` sealed (LLR-5942.1 «or the environment», R-E4-B9-13): every read raises, so
    `os.getenv`, `os.environ.get`, `in` and iteration all fail loud."""

    def _read(self, *_a, **_k):
        raise AssertionError("the engine read the environment")

    __getitem__ = __contains__ = __iter__ = __len__ = _read

    def __getattr__(self, name):
        raise AssertionError(f"the engine read the environment (os.environ.{name})")


def test_tc_7253_no_environment_read(fx):
    """TC-7253 (LLR-5942.1/3, R-E4-B9-13): with `os.environ` replaced by a mapping whose every
    read raises, Portal Acme and Hostil come out equal."""
    cp = compile_postmortem()
    keys = ("acme", "hostil")
    for key in keys:                            # warm: every lazy import done before sealing
        cp(fx.board, fx.records, PID[key], CAL, TODAY)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(os, "environ", _NoEnviron())
        with pytest.raises(AssertionError):     # the seal holds: a read of the environment fails
            os.getenv("HOME")
        got = {key: cp(fx.board, fx.records, PID[key], CAL, TODAY) for key in keys}
    assert {key: plain(v) for key, v in got.items()} == {key: ex(key) for key in keys}


def test_tc_7253_no_app_views_or_textual_imported(tmp_path):
    """TC-7253 (LLR-5942.1/2): a fresh interpreter importing `taskboard.postmortem` holds no
    `textual`, `taskboard.app` or `taskboard.views` in `sys.modules`."""
    code = ("import json, sys, taskboard, taskboard.postmortem\n"
            "print(json.dumps([taskboard.__file__, taskboard.postmortem.__file__, "
            "[m for m in ('textual', 'taskboard.app', 'taskboard.views') if m in sys.modules]]))")
    home = tmp_path / "home"
    home.mkdir()
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env.update(HOME=str(home), USERPROFILE=str(home))
    out = subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True,
                         text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-1500:]
    pkg, mod, present = json.loads(out.stdout.strip().splitlines()[-1])
    assert Path(pkg).resolve().is_relative_to(REPO) and Path(mod).resolve().is_relative_to(REPO)
    assert present == []


def test_tc_7254_inputs_unchanged(fx):
    """TC-7254 (LLR-5942.2/1): the board, its projects, tasks and entries, and the records list
    (its order included) are as they were after every compile."""
    def state():
        return (json.dumps(fx.records, ensure_ascii=False, default=str), fx.board._serialized(),
                [id(r) for r in fx.records], [id(p) for p in fx.board.projects],
                [id(t) for t in fx.board.tasks])
    before = state()
    for key in PROJECTS:
        fx.compile(PID[key])
    rev = fx.lines_records("reversed", list(reversed(LINES)))
    rev_before = [id(r) for r in rev], json.dumps(rev, default=str)
    fx.compile("p-acme", records=rev)
    assert state() == before
    assert ([id(r) for r in rev], json.dumps(rev, default=str)) == rev_before
    assert ex("purity", "inputs_unchanged") is True


def test_tc_7256_the_load_within_200_ms(load):
    """TC-7256 (LLR-5942.4/1): 2,000 tasks, 32 stages, 1,000 entries and 50,000 records (R1's
    writer, R1's reader, 0 skipped) compile within 0.2 s, best of 5 after a warm-up, the GC
    paused; the result is shaped as `performance.load_result`."""
    want = ex("performance", "load_result")
    assert load.reader_skipped == ex("performance", "load", "reader_skipped")
    assert ex("performance", "load", "threshold_seconds") == THRESHOLD
    cp = compile_postmortem()
    best, times, pm = timed(lambda: cp(load.board, load.records, "p-perf", CAL, TODAY))
    got = {"stage_rows": len(pm.stages.rows), "roadblocks": len(pm.roadblocks.rows),
           "owners": [o.label for o in pm.roadblocks.owners], "weeks": len(pm.entries.weeks),
           "entries_total": sum(pm.entries.totals), "unforeseen": len(pm.unforeseen.rows),
           "slip_rows": len(pm.slips.rows), "slips": pm.slips.slips, "slip_days": pm.slips.days,
           "phases": [plain(r) for r in pm.phases.rows], "lead": plain(pm.phases.lead),
           "skipped_records": pm.skipped_records, "end": pm.end.isoformat(),
           "end_basis": pm.end_basis}
    assert_within("TC-7256 load (2,000 tasks, 50,000 records)", THRESHOLD, best, times)
    assert got == want


class _CountingList(list):
    """List wrapper counting iteration passes and yielded items (inc12B, B9-7)."""

    def __init__(self, items):
        super().__init__(items)
        self.passes = 0
        self.yielded = 0

    def __iter__(self):
        self.passes += 1
        for item in super().__iter__():
            self.yielded += 1
            yield item


_INC12B_OP = json.loads(
    (REPO / ".dev-flow" / "2026-12-23-batch-01" / "inc12B" / "examples" / "examples.json")
    .read_text(encoding="utf-8")
)["postmortem_op_counts"]


def test_tc_7256_deterministic_op_counts(load, monkeypatch):
    """TC-7256 / B9-7 (LLR-6214.1): CPU-independent deterministic operation-count check —
    0 calls to `dates.workdays_between`, `dates.Calendar.is_workday` bounded by baseline
    `stage_days` (<= 672), and single-pass iteration over the 50,000 records."""
    wb_calls = 0
    iw_calls = 0
    orig_wb = dates.workdays_between
    orig_iw = dates.Calendar.is_workday

    def spy_wb(*a, **kw):
        nonlocal wb_calls
        wb_calls += 1
        return orig_wb(*a, **kw)

    def spy_iw(self, d):
        nonlocal iw_calls
        iw_calls += 1
        return orig_iw(self, d)

    monkeypatch.setattr(dates, "workdays_between", spy_wb)
    monkeypatch.setattr(dates.Calendar, "is_workday", spy_iw)
    counted = _CountingList(load.records)
    pm = compile_postmortem()(load.board, counted, "p-perf", CAL, TODAY)
    got = {"stage_rows": len(pm.stages.rows), "roadblocks": len(pm.roadblocks.rows),
           "owners": [o.label for o in pm.roadblocks.owners], "weeks": len(pm.entries.weeks),
           "entries_total": sum(pm.entries.totals), "unforeseen": len(pm.unforeseen.rows),
           "slip_rows": len(pm.slips.rows), "slips": pm.slips.slips, "slip_days": pm.slips.days,
           "phases": [plain(r) for r in pm.phases.rows], "lead": plain(pm.phases.lead),
           "skipped_records": pm.skipped_records, "end": pm.end.isoformat(),
           "end_basis": pm.end_basis}
    assert wb_calls == 0, f"expected 0 workdays_between calls, got {wb_calls}"
    assert iw_calls <= _INC12B_OP["load_is_workday_calls"], (
        iw_calls, _INC12B_OP["load_is_workday_calls"]
    )
    assert counted.passes == 1, f"expected 1 pass over records, got {counted.passes}"
    assert counted.yielded == _INC12B_OP["load_records_count"], counted.yielded
    assert got == ex("performance", "load_result")


def test_tc_7257_forty_years_of_entries_within_200_ms(load):
    """TC-7257 (LLR-5942.5/1): 1,000 entries over the whole reach window, against the 50,000
    load records, compile within 0.2 s with every week of the span."""
    cp = compile_postmortem()
    best, times, pm = timed(lambda: cp(load.wide, load.records, "p-wide", CAL, TODAY))
    weeks = pm.entries.weeks
    got = {"weeks": len(weeks), "totals": list(pm.entries.totals),
           "first_week": weeks[0].week, "last_week": weeks[-1].week}
    assert_within("TC-7257 wide (1,000 entries over 40 years)", THRESHOLD, best, times)
    assert got == ex("performance", "wide_result")
    mondays = [w.monday for w in weeks]
    assert all(isinstance(m, date) and m.weekday() == 0 for m in mondays)
    assert all((b - a).days == 7 for a, b in zip(mondays, mondays[1:]))
    assert all(w.week == w.monday.strftime("%G-W%V") for w in weeks)


def test_tc_7257_deterministic_op_counts(load, monkeypatch):
    """TC-7257 / B9-7 (LLR-6214.2): CPU-independent check that `Days.__call__` stays O(entries)
    across the 40-year / 1,997-week span (vs >2,000,000 calls for a nested weeks x entries scan)."""
    Days = need("taskboard.postmortem", "Days")
    days_calls = 0
    orig_call = Days.__call__

    def spy_days(self, value):
        nonlocal days_calls
        days_calls += 1
        return orig_call(self, value)

    monkeypatch.setattr(Days, "__call__", spy_days)
    pm = compile_postmortem()(load.wide, load.records, "p-wide", CAL, TODAY)
    weeks = pm.entries.weeks
    got = {"weeks": len(weeks), "totals": list(pm.entries.totals),
           "first_week": weeks[0].week, "last_week": weeks[-1].week}
    assert days_calls <= _INC12B_OP["wide_days_calls_cap"], (
        days_calls, _INC12B_OP["wide_days_calls_cap"]
    )
    assert got == ex("performance", "wide_result")


# =========================================================================== #
# fast-path equivalence regressions (R-CI-B9-2)
# =========================================================================== #
def test_tc_7255_workdays_fast_path_custom_calendar_and_subclass_fallback():
    """TC-7255 (LLR-5942.3, R-CI-B9-2): `_Workdays` matches `dates.workdays_between` for a
    custom weekend + holidays at/outside reach edges (fast path) and for a `dates.Calendar`
    subclass overriding `is_workday` (fallback path)."""
    Workdays = need("taskboard.postmortem", "_Workdays")
    lo, hi = TODAY - timedelta(days=REACH), TODAY + timedelta(days=REACH)
    custom = dates.Calendar(
        weekend=frozenset({4, 5}),
        holidays=frozenset({lo, hi, TODAY, TODAY + timedelta(days=3),
                            lo - ONE, hi + ONE}),
    )
    wd = Workdays(custom, TODAY)
    rnd = random.Random(7255)
    pairs = [(lo, hi), (lo, lo), (hi, hi), (TODAY, TODAY + timedelta(days=10))]
    for _ in range(200):
        a = lo + timedelta(days=rnd.randrange(0, 2 * REACH + 1))
        b = min(hi, a + timedelta(days=rnd.randrange(0, 400)))
        pairs.append((a, b))
    for a, b in pairs:
        assert wd.between(a, b) == dates.workdays_between(a, b, custom), (a, b)
        assert wd.through(a, b) == dates.workdays_between(a - ONE, b, custom), (a, b)
        assert wd.signed(b, a) == -dates.workdays_between(a, b, custom), (a, b)

    class _No13th(dates.Calendar):
        def is_workday(self, d: date) -> bool:
            return d.day != 13 and super().is_workday(d)

    sub = _No13th()
    wd_sub = Workdays(sub, TODAY)
    for a, b in ((date(2026, 12, 1), date(2026, 12, 20)),
                 (date(2026, 11, 10), date(2026, 12, 15))):
        assert wd_sub.between(a, b) == dates.workdays_between(a, b, sub)
        assert wd_sub.through(a, b) == dates.workdays_between(a - ONE, b, sub)


def test_tc_7256_read_records_slow_path_matches_canonical_fast_path(fx):
    """TC-7256 (LLR-5942.4, R-CI-B9-2): records with non-19-char ISO timestamps (space
    separator, fractional seconds) trigger `_read_records_slow` and produce the exact same
    compilation as canonical 19-char timestamps."""
    altered = []
    for idx, rec in enumerate(fx.records):
        copy = dict(rec)
        if idx % 7 == 0:
            copy["at"] = copy["at"].replace("T", " ")
        elif idx % 7 == 1:
            copy["at"] = copy["at"] + ".250000"
        altered.append(copy)
    cp = compile_postmortem()
    for key in ("acme", "app", "initech", "hostil"):
        got = plain(cp(fx.board, altered, PID[key], CAL, TODAY))
        assert got == ex(key), key


def test_tc_7246_reentering_last_phase_does_not_double_count_lead(tmp_path):
    """TC-7246 (LLR-5939.4, R-CI-B9-2): a task that enters the last phase, leaves it, and
    re-enters it counts one lead time (first middle -> first last), both plain and with undo."""
    p = models.Project("Reenter", "sky", id="p-re")
    t1 = models.Task("Plain", "p-re", "Done", id="t1")
    t2 = models.Task("Undone", "p-re", "Done", id="t2")
    board = models.Board([p], [t1, t2], tmp_path / "re.json",
                         phases=["Backlog", "Doing", "Done"])
    recs = [
        {"kind": "phase", "task": "t1", "project": "p-re", "from": "Backlog", "to": "Doing",
         "at": "2026-12-01T09:00:00"},
        {"kind": "phase", "task": "t1", "project": "p-re", "from": "Doing", "to": "Done",
         "at": "2026-12-03T09:00:00"},
        {"kind": "phase", "task": "t1", "project": "p-re", "from": "Done", "to": "Doing",
         "at": "2026-12-04T09:00:00"},
        {"kind": "phase", "task": "t1", "project": "p-re", "from": "Doing", "to": "Done",
         "at": "2026-12-08T09:00:00"},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Backlog", "to": "Doing",
         "at": "2026-12-01T09:00:00"},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Doing", "to": "Done",
         "at": "2026-12-03T09:00:00"},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Done", "to": "Doing",
         "at": "2026-12-04T09:00:00", "undo": True},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Doing", "to": "Done",
         "at": "2026-12-08T09:00:00"},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Done", "to": "Doing",
         "at": "2026-12-09T09:00:00"},
        {"kind": "phase", "task": "t2", "project": "p-re", "from": "Doing", "to": "Done",
         "at": "2026-12-10T09:00:00"},
    ]
    pm = compile_postmortem()(board, recs, "p-re", CAL, TODAY)
    # t1: Dec 1 -> Dec 3 = 2 wd; t2: undone first Done, so Dec 1 -> Dec 8 = 5 wd (not second Done)
    assert pm.phases.lead.count == 2
    assert pm.phases.lead.max == dates.workdays_between(date(2026, 12, 1), date(2026, 12, 8), CAL)
