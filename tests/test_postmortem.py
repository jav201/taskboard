"""incR2, the metrics engine (batch 2026-12-18-batch-02 · US-5904, US-5905), layer 0: one
project's compilation through `taskboard.postmortem.compile_postmortem`, the one public call R3
makes (`02-test-cases-R2.md`, file P).

AT-5930..AT-5940 · TC-7200..TC-7249, TC-7258..TC-7261, TC-7263..TC-7268, TC-7270/1
(HLR-5930..HLR-5940).

Every expected value is read from `incR2/examples/examples.json` (`ex()`); the board is the
fixture's file loaded by `Board.load`, and every record went through R1's writer and R1's
every-kind reader (`postmortem_fixture`, R-E3-B9-11). The engine and `plan.stage_days` are
reached lazily inside each body, so the file collects on base and every node fails RED there.
"""
from __future__ import annotations

import dataclasses
import json
from datetime import datetime
from types import SimpleNamespace

import pytest

from postmortem_fixture import (CAL, FX, LINES, MSG, ONE, PID, PROJECTS, R1_LINES, REACH, TODAY,
                                by_id, compile_postmortem, day, ex, fx, key_order, need,
                                no_history, only, plain, records)
from taskboard import dates, models, plan

assert fx                                    # the pytest fixture every test here takes
# the result types Definitions "Result" names (I-R2-3 as amended by R-E3-B9-15)
RESULT_TYPES = {"Postmortem", "Summary", "Stages", "StageRow", "Roadblocks", "RoadblockRow",
                "SilentSpan", "OwnerRow", "EntryWeeks", "WeekRow", "Unforeseen", "AddedRow",
                "Slips", "SlipRow", "Phases", "PhaseRow", "LeadRow"}


# --------------------------------------------------------------------------- #
# helpers (each reads the product's result; none computes an expected value by hand)
# --------------------------------------------------------------------------- #
def _end_of(pm) -> list:
    return [pm.end.isoformat(), pm.end_basis]


def _phase_rows(pm: dict) -> list:
    return [[r["phase"], r["count"], r["median"], r["p90"], r["max"], r["open"]]
            for r in pm["phases"]["rows"]]


def _slip_rows(pm: dict) -> list:
    return [[r["scope"], r["ref_id"], r["slips"], r["days"]] for r in pm["slips"]["rows"]]


def _agreement(fx) -> dict:
    """Every stage row of every fixture project against the Plan's ladder over the same board and
    calendar: the ladder lists the finished stages in board and stored order, so the stage at
    its head is the one it counts."""
    queue = list(plan.finished_stages([(FX["board_key"], FX["board"], fx.board, CAL)]))
    total, rows, matched, bad = len(queue), [], 0, 0
    for p in fx.board.projects:
        for r in fx.compile(p.id).stages.rows:
            listed = None
            if queue and queue[0].project == p.name and queue[0].stage == r.name:
                listed = queue.pop(0).days
                matched += 1
            bad += listed != r.actual_days
            rows.append({"project": p.name, "stage": r.name, "ladder": listed,
                         "compilation": r.actual_days, "why": r.why})
    assert queue == [], f"ladder stages the compilation never reached: {queue}"
    return {"rows": rows, "ladder_records": total, "matched": matched, "mismatches": bad}


def _within(text):
    d = models.parse_iso(text) if isinstance(text, str) else None
    return d if d is not None and abs((d - TODAY).days) <= REACH else None


def _r1_era_first_day(recs):
    """The action log's first day (Definitions): the earliest day of an R1-era record."""
    days_ = [datetime.fromisoformat(r["at"]).date() for r in recs
             if r["kind"] != "phase" or r.get("undo") is True]
    return min(d for d in days_ if _within(d.isoformat()))


def _status_line(pid):
    return next(x for x in R1_LINES
                if json.loads(x).get("kind") == "status" and json.loads(x)["project"] == pid)


# =========================================================================== #
# acceptance tests (black box, one per HLR)
# =========================================================================== #
def test_at_5930_portal_acme_closed(fx):
    """AT-5930 (HLR-5930, LLR-5930.1–.10): Portal Acme compiles to `acme` (closed, end
    2026-12-11 `closed`, start 2026-09-07, 51 → 68 working days); App móvil ends at its last
    activity; Sitio Initech, open, ends TODAY; an unknown id gives None."""
    assert fx.plain("p-acme") == ex("acme")
    assert _end_of(fx.compile("p-app")) == ex("end_day", "app")
    assert _end_of(fx.compile("p-initech")) == ex("end_day", "initech")
    assert plain(fx.compile("p-nada")) == ex("unknown_project", "p-nada")
    assert ex("unknown_project", "p-nada") is None


def test_at_5931_a_damaged_log(fx):
    """AT-5931 (HLR-5931, LLR-5931.1–.4, .6, .8): the fixture's lines reversed compile to `acme`;
    Hostil counts 2 far moments; each damaged line alone compiles with no exception."""
    rev = fx.lines_records("reversed", list(reversed(LINES)))
    assert fx.plain("p-acme", records=rev) == ex("acme")
    assert ex("order", "reversed_equal") is True
    assert fx.compile("p-hostil").skipped_records == ex("hostil", "skipped_records") \
        == ex("skipped", "total")
    for i, case in enumerate(ex("skipped", "cases")):
        recs, rs = records(fx.folder / f"case{i}", [case["line"]])
        assert (rs, len(recs)) == (case["reader_skipped"], case["records_read"]), case["line"]
        assert fx.compile("p-hostil", records=recs).skipped_records == case["skipped"], \
            case["line"]


def test_at_5932_planned_against_actual(fx):
    """AT-5932 (HLR-5932, LLR-5932.1–.8): Portal Acme's stages planned as first set against
    actual, with start shifts; App móvil's stored plan; Initech's Diseño days so far."""
    assert fx.plain("p-acme")["stages"] == ex("acme", "stages")
    assert fx.plain("p-app")["stages"] == ex("app", "stages")
    i2 = by_id(fx.plain("p-initech")["stages"]["rows"], "stage_id", "i2")
    assert i2 == by_id(ex("initech", "stages", "rows"), "stage_id", "i2")


def test_at_5933_the_ladder_agrees(fx):
    """AT-5933 (HLR-5933, LLR-5933.1–.3, US-5905): every fixture stage reads the ladder's days
    (0 mismatches), and `plan.stage_days` is the ladder's count on each of the 19 stages."""
    stage_days = need("taskboard.plan", "stage_days")
    assert _agreement(fx) == ex("agreement")
    got = [{"project": p.name, "stage": st.name, "stage_days": stage_days(st, CAL)}
           for p in fx.board.projects for st in models.project_stages(p)]
    want = [{k: r[k] for k in ("project", "stage", "stage_days")} for r in ex("stage_days", "rows")]
    assert got == want
    assert all(r["stage_days"] == r["finished_stages"] for r in ex("stage_days", "rows"))


def test_at_5934_roadblocks(fx):
    """AT-5934 (HLR-5934, LLR-5934.1–.7): Portal Acme's four roadblocks (days open, days without
    follow-up, follow-ups, silent spans) and Initech's open one."""
    assert fx.plain("p-acme")["roadblocks"]["rows"] == ex("acme", "roadblocks", "rows")
    assert fx.plain("p-initech")["roadblocks"]["rows"] == ex("initech", "roadblocks", "rows")


def test_at_5935_roadblocks_by_owner(fx):
    """AT-5935 (HLR-5935, LLR-5935.1–.3): `@maria`, `@jorge`, `no owner`, with their totals."""
    assert fx.plain("p-acme")["roadblocks"]["owners"] == ex("acme", "roadblocks", "owners")


def test_at_5936_entries_per_week(fx):
    """AT-5936 (HLR-5936, LLR-5936.1–.3): Portal Acme's entries by kind per ISO week."""
    assert fx.plain("p-acme")["entries"] == ex("acme", "entries")


def test_at_5937_the_unforeseen(fx):
    """AT-5937 (HLR-5937, LLR-5937.1–.4): 4 rows, 7 foreseen, 1 unknown."""
    assert fx.plain("p-acme")["unforeseen"] == ex("acme", "unforeseen")


def test_at_5938_slips(fx):
    """AT-5938 (HLR-5938, LLR-5938.1–.6): 11 rows, 14 slips, 89 working days, the project's due
    with its chain."""
    assert fx.plain("p-acme")["slips"] == ex("acme", "slips")


def test_at_5939_lead_times(fx):
    """AT-5939 (HLR-5939, LLR-5939.1–.5): per phase count, median, p90, max, open; the lead
    time."""
    assert fx.plain("p-acme")["phases"] == ex("acme", "phases")


def test_at_5940_a_partial_history_says_so(fx, tmp_path):
    """AT-5940 (HLR-5940, LLR-5940.1–.3): App móvil's notes through R1's reader (the route), and
    the notes of an empty history."""
    recs, skipped = records(tmp_path / "route", LINES)
    assert skipped == FX["reader"]["skipped"]
    app = fx.compile("p-app", records=recs)
    assert list(app.stages.notes) == ex("route", "app_stages_notes")
    assert list(app.slips.notes) == ex("route", "app_slips_notes")
    none, _ = no_history(tmp_path / "empty")
    empty = fx.plain("p-acme", records=none)
    for section in ("stages", "slips", "phases"):
        assert empty[section]["notes"] == ex("empty_history", section, "notes"), section


# =========================================================================== #
# 4.1 the compilation, the end day and the start (HLR-5930)
# =========================================================================== #
def test_tc_7200_each_project_compiles_to_its_example(fx):
    """TC-7200 (LLR-5930.1/1): each of the five projects compiles to its example field by field,
    in the shape I-R2-3 pins (field order included); every result type is a frozen dataclass
    (`e3-corrections.md` "For R3")."""
    kinds = {}
    for key in PROJECTS:
        pm = fx.compile(PID[key])
        got = plain(pm)
        assert got == ex(key), key
        assert key_order(got) == key_order(ex(key)), key
        stack = [pm]
        while stack:
            x = stack.pop()
            if dataclasses.is_dataclass(x):
                kinds.setdefault(type(x), x)
                stack += [getattr(x, f.name) for f in dataclasses.fields(x)]
            elif isinstance(x, (list, tuple)):
                stack += list(x)
    assert {t.__name__ for t in kinds} == RESULT_TYPES
    for cls, x in kinds.items():
        first = dataclasses.fields(x)[0].name
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(x, first, getattr(x, first))


def test_tc_7201_completed_and_cancelled_are_closed(fx):
    """TC-7201 (LLR-5930.2/1): `completed` and `cancelled` read as closed."""
    for key in ("acme", "globex"):
        pm = fx.compile(PID[key])
        assert pm.status in ex("constants", "closed_statuses")
        assert pm.closed is ex(key, "closed") is True


def test_tc_7201_archived_or_on_track_is_not_closed(fx):
    """TC-7201 (LLR-5930.2/2): an open project is not closed, archived or not; a reopened one
    (`on_track`) is not closed either."""
    assert fx.compile("p-initech").closed is ex("initech", "closed") is False
    pa = fx.compile("p-initech", board=only(fx.board, "p-initech", archived=True))
    assert [*_end_of(pa), pa.closed] == ex("end_day", "initech_archived")
    pr = fx.compile("p-acme", board=only(fx.board, "p-acme", status="on_track"))
    assert pr.closed is ex("end_day", "acme_reopened")[2] is False


def test_tc_7202_the_status_record_gives_the_end_day(fx):
    """TC-7202 (LLR-5930.3/1): the day of the latest status change to closed, basis `closed`."""
    assert _end_of(fx.compile("p-acme")) == ex("end_day", "acme")
    assert _end_of(fx.compile("p-globex")) == ex("end_day", "globex")


def test_tc_7203_no_status_record_ends_at_the_last_activity(fx, tmp_path):
    """TC-7203 (LLR-5930.4/1): with no status record, the latest of the stages' closed days, the
    entries' days and the records' days, basis `last activity`."""
    assert _end_of(fx.compile("p-app")) == ex("end_day", "app")
    status = _status_line("p-acme")
    recs, _ = records(tmp_path / "no-status", [x for x in LINES if x != status])
    assert _end_of(fx.compile("p-acme", records=recs)) == \
        ex("end_day", "acme_without_status_record")
    none, _ = no_history(tmp_path / "empty")
    empty = fx.compile("p-acme", records=none)
    assert [empty.end.isoformat(), empty.end_basis] == [ex("empty_history", "end"),
                                                        ex("empty_history", "end_basis")]


def test_tc_7204_no_activity_ends_today(fx, tmp_path):
    """TC-7204 (LLR-5930.5/1): a closed project with no status record and no dated activity
    (records `[]`, an active stage, no entry) ends TODAY, basis `today`."""
    none, _ = no_history(tmp_path / "empty")
    g = fx.compile("p-globex", records=none)
    assert [*_end_of(g), g.closed] == ex("end_day", "globex_no_activity")
    assert g.end == TODAY


def test_tc_7205_an_open_project_ends_today(fx):
    """TC-7205 (LLR-5930.6/1): an open project ends TODAY, basis `today`."""
    assert _end_of(fx.compile("p-initech")) == ex("end_day", "initech")
    pr = fx.compile("p-acme", board=only(fx.board, "p-acme", status="on_track"))
    assert _end_of(pr) == ex("end_day", "acme_reopened")[:2]
    assert _end_of(fx.compile("p-hostil")) == [ex("hostil", "end"), ex("hostil", "end_basis")]
    assert day(ex("end_day", "initech")[0]) == TODAY


def _start_of(fx, board, pid) -> dict:
    pm = fx.compile(pid, board=board)
    return {"start": None if pm.start is None else pm.start.isoformat(),
            "end": pm.end.isoformat(), "unforeseen": plain(pm.unforeseen),
            "summary": plain(pm.summary)}


def test_tc_7206_the_earliest_stage_start_is_the_start(fx):
    """TC-7206 (LLR-5930.7/1): the earliest stored stage start, not the project's own
    `start_date`."""
    assert _start_of(fx, only(fx.board, "p-initech"), "p-initech") == \
        ex("project_start", "initech")
    assert fx.board.project_by_id("p-initech").start_date == \
        ex("project_start", "initech_start_date")
    assert ex("project_start", "initech", "start") != ex("project_start", "initech_start_date")
    assert fx.compile("p-acme").start.isoformat() == ex("acme", "start")
    assert fx.compile("p-hostil").start.isoformat() == ex("hostil", "start")


def test_tc_7206_the_start_date_when_no_stage_starts(fx):
    """TC-7206 (LLR-5930.7/2): with no stage, the project's own `start_date`."""
    got = _start_of(fx, only(fx.board, "p-initech", stages=[]), "p-initech")
    assert got == ex("project_start", "initech_no_stages")
    assert got["start"] == ex("project_start", "initech_start_date")


def test_tc_7206_no_start_or_after_the_end_is_none(fx):
    """TC-7206 (LLR-5930.7/3): no stage start and no `start_date` gives none; a cancelled
    project whose only stage starts after its end day gives none. The late stage is the input
    `compute_examples.py` main() builds for `after_end` (g9 «Tarde», 2026-12-01–2026-12-04),
    read from `project_start.after_end_stage` (R-E4-B9-13: recorded by the script, not retyped)."""
    got = _start_of(fx, only(fx.board, "p-initech", stages=[], start_date=None), "p-initech")
    assert got == ex("project_start", "no_start")
    late = [ex("project_start", "after_end_stage")]
    got = _start_of(fx, only(fx.board, "p-globex", stages=late), "p-globex")
    assert got == ex("project_start", "after_end")
    assert got["start"] is None and day(late[0]["start"]) > day(got["end"])


def test_tc_7207_an_unknown_project_is_none(fx):
    """TC-7207 (LLR-5930.8/1): an id that names no project, a non-text id, no board and a board
    with no projects all give None, never raising."""
    cp = compile_postmortem()
    got = {"p-nada": cp(fx.board, fx.records, "p-nada", CAL, TODAY),
           "list_id": cp(fx.board, fx.records, ["p-acme"], CAL, TODAY),
           "none_id": cp(fx.board, fx.records, None, CAL, TODAY),
           "board_none": cp(None, fx.records, "p-acme", CAL, TODAY),
           "board_no_projects": cp(SimpleNamespace(), fx.records, "p-acme", CAL, TODAY)}
    assert {k: plain(v) for k, v in got.items()} == ex("unknown_project")
    assert all(v is None for v in got.values())


def test_tc_7259_the_projects_plan_against_actual(fx):
    """TC-7259 (LLR-5930.9/1): the earliest planned start through the latest planned end of the
    stage rows, its planned working days, the actual from start through end day, the delta."""
    for key in ("acme", "initech", "globex"):
        assert fx.plain(PID[key])["summary"] == ex(key, "summary"), key
    acme = fx.plain("p-acme")
    rows = acme["stages"]["rows"]
    s = acme["summary"]
    assert s["planned_start"] == min(r["planned_start"] for r in rows if r["planned_start"])
    assert s["planned_end"] == max(r["planned_end"] for r in rows if r["planned_end"])
    assert s["planned_end"] == ex("mutants", "last_set_summary", "shipped_rule")
    assert s["actual_days"] == dates.workdays_between(day(acme["start"]) - ONE, day(acme["end"]),
                                                      CAL)
    assert s["delta"] == s["actual_days"] - s["planned_days"]
    got = _start_of(fx, only(fx.board, "p-initech", stages=[], start_date=None), "p-initech")
    assert got["summary"] == ex("project_start", "no_start", "summary")


def test_tc_7260_the_summary_row_totals_its_sections(fx):
    """TC-7260 (LLR-5930.10/1): each figure of the summary row is its section's total, on every
    project; Portal Acme's row is its example."""
    for key in PROJECTS:
        pm = fx.plain(PID[key])
        s, rb = pm["summary"], pm["roadblocks"]["rows"]
        assert s["roadblocks"] == len(rb), key
        assert s["days_open"] == sum(r["days_open"] for r in rb), key
        assert s["days_silent"] == sum(r["days_silent"] for r in rb), key
        assert (s["slips"], s["slip_days"]) == (pm["slips"]["slips"], pm["slips"]["days"]), key
        assert (s["unforeseen"], s["tasks"]) == (len(pm["unforeseen"]["rows"]),
                                                 pm["unforeseen"]["total"]), key
        assert s["lead_median"] == pm["phases"]["lead"]["median"], key
        assert s == ex(key, "summary"), key


# =========================================================================== #
# 4.2 the records (HLR-5931)
# =========================================================================== #
def test_tc_7208_records_read_by_moment_not_file_order(fx):
    """TC-7208 (LLR-5931.1/1): the lines reversed, through R1's writer and reader, compile to
    `acme` exactly, not to the file-order reading."""
    rev = fx.lines_records("reversed", list(reversed(LINES)))
    got = fx.plain("p-acme", records=rev)
    assert got == ex("acme")
    mutant = ex("order", "file_order_mutant")
    assert [r[:3] + r[4:] for r in _phase_rows(got)] != mutant["phases"]
    assert _slip_rows(got) != mutant["slip_rows"]


def test_tc_7209_legacy_lines_are_phase_moves(fx):
    """TC-7209 (LLR-5931.2/1): App móvil's legacy lines (as R1's reader returns them, `project`
    null) are its phase moves."""
    assert ex("route", "legacy_line_as_read") in fx.records
    assert fx.plain("p-app")["phases"]["rows"] == ex("app", "phases", "rows")


def test_tc_7209_a_legacy_birth_dates_a_task(fx):
    """TC-7209 (LLR-5931.2/2): Bitácora heredada has no `created`; its legacy birth (before the
    start) dates it, so it is foreseen, not unknown."""
    a11 = next(t for t in fx.board.tasks if t.title == "Bitácora heredada")
    assert a11.created is None
    assert any(r["kind"] == "phase" and r["task"] == a11.id and r["from"] is None
               for r in fx.records)
    unf = fx.plain("p-acme")["unforeseen"]
    assert (unf["foreseen"], unf["unknown"]) == (ex("acme", "unforeseen", "foreseen"),
                                                 ex("acme", "unforeseen", "unknown"))
    assert a11.id not in [r["task_id"] for r in unf["rows"]]


def test_tc_7209_an_undos_phase_record_is_read(fx):
    """TC-7209 (LLR-5931.2/3): the undo's phase change (`undo: true`) is read and cancels its
    move: Portal Acme's phase rows are their example."""
    assert ex("route", "phase_undo_as_read") in fx.records
    assert fx.plain("p-acme")["phases"]["rows"] == ex("acme", "phases", "rows")


def test_tc_7210_a_project_move_belongs_by_its_to(fx):
    """TC-7210 (LLR-5931.3/1): a project move is the project's by its `to`: Integrar pasarela de
    pagos was added by its move of 2026-10-14."""
    row = fx.plain("p-acme")["unforeseen"]["rows"][0]
    assert row == ex("mutants", "reassign_by_from", "shipped_rule")
    assert row != ex("mutants", "reassign_by_from", "mutant")


def test_tc_7210_date_records_belong_by_their_project(fx):
    """TC-7210 (LLR-5931.3/2): a `project_date`, a `stage_changed` and a `date` record are the
    project's by their `project`."""
    rows = fx.plain("p-acme")["slips"]["rows"]
    for ref in ("p-acme", "s3", "a03"):
        assert by_id(rows, "ref_id", ref) == by_id(ex("acme", "slips", "rows"), "ref_id", ref)
    assert [by_id(rows, "ref_id", r)["scope"] for r in ("p-acme", "s3", "a03")] == \
        ex("constants", "scopes")


def test_tc_7210_a_status_record_belongs_by_its_project(fx):
    """TC-7210 (LLR-5931.3/3): Portal Acme's own status record gives its end day."""
    assert json.loads(_status_line("p-acme"))["project"] == "p-acme"
    assert _end_of(fx.compile("p-acme")) == [ex("acme", "end"), ex("acme", "end_basis")]


def test_tc_7261_a_legacy_line_belongs_to_its_tasks_project_that_day(fx):
    """TC-7261 (LLR-5931.8/1): a legacy line belongs to the project its task was in on its day:
    a09's birth (2026-09-10, in Sitio Initech) is not Portal Acme's."""
    assert _phase_rows(fx.plain("p-acme"))[0] == ex("mutants", "by_current_project",
                                                    "shipped_rule")
    assert _phase_rows(fx.plain("p-acme"))[0] != ex("mutants", "by_current_project", "mutant")


def test_tc_7261_with_no_project_move_the_current_project(fx):
    """TC-7261 (LLR-5931.8/2): with no project move, a legacy line is its task's current
    project's: App móvil's moves are counted."""
    assert not any(r["kind"] == "project" and r["task"].startswith("b") for r in fx.records)
    assert fx.plain("p-app")["phases"]["rows"] == ex("app", "phases", "rows")


# =========================================================================== #
# 4.3 stages, planned against actual (HLR-5932)
# =========================================================================== #
def test_tc_7215_one_row_per_stage_in_stored_order(fx):
    """TC-7215 (LLR-5932.1/1): one row per stage in stored order, an active one included; a
    stored start out of reach reads as none."""
    for key in ("acme", "hostil", "globex"):
        rows = fx.plain(PID[key])["stages"]["rows"]
        assert [(r["stage_id"], r["name"]) for r in rows] == \
            [(s["id"], s["name"]) for s in FX["stages"][PID[key]]], key
        assert [(r["stage_id"], r["state"], r["start"], r["closed"]) for r in rows] == \
            [(r["stage_id"], r["state"], r["start"], r["closed"])
             for r in ex(key, "stages", "rows")], key
    borde = by_id(fx.plain("p-hostil")["stages"]["rows"], "name", "Borde")
    assert borde["start"] is None and _within(by_id(FX["stages"]["p-hostil"], "name",
                                                    "Borde")["start"]) is None


def test_tc_7216_the_plan_as_first_set(fx):
    """TC-7216 (LLR-5932.2/1): the planned days are the first set in the history (the plan as
    kept), marked `history`."""
    rows = fx.plain("p-acme")["stages"]["rows"]
    pick = ("planned_start", "planned_end", "planned_from")
    assert [[r[k] for k in pick] for r in rows] == \
        [[r[k] for k in pick] for r in ex("acme", "stages", "rows")]
    assert {r["planned_from"] for r in rows} == {ex("constants", "planned_from")[0]}
    assert rows[2]["planned_end"] == ex("mutants", "last_set", "shipped_rule")


def test_tc_7216_null_and_far_values_are_passed_over(fx):
    """TC-7216 (LLR-5932.2/2): a null `from` and an out-of-reach value are passed over:
    `[bold]Diseño[/bold]` takes the first stored days its records hold."""
    got = by_id(fx.plain("p-hostil")["stages"]["rows"], "stage_id", "h6")
    want = by_id(ex("hostil", "stages", "rows"), "stage_id", "h6")
    assert [got[k] for k in ("planned_start", "planned_end", "planned_from")] == \
        [want[k] for k in ("planned_start", "planned_end", "planned_from")]


def test_tc_7217_no_stage_record_takes_the_stored_plan(fx):
    """TC-7217 (LLR-5932.3/1): with no record of a stage, its stored days are its plan,
    `stored`."""
    rows = fx.plain("p-app")["stages"]["rows"]
    assert [(r["planned_start"], r["planned_end"]) for r in rows] == \
        [(s["start"], s["end"]) for s in FX["stages"]["p-app"]]
    assert {r["planned_from"] for r in rows} == {ex("constants", "planned_from")[1]}
    assert rows == ex("app", "stages", "rows")


def test_tc_7217_no_history_takes_the_stored_plan(fx, tmp_path):
    """TC-7217 (LLR-5932.3/2): with no history, every stage's plan is the stored one."""
    none, _ = no_history(tmp_path / "empty")
    rows = fx.plain("p-acme", records=none)["stages"]["rows"]
    assert rows == ex("empty_history", "stages", "rows")
    assert {r["planned_from"] for r in rows} == {ex("constants", "planned_from")[1]}


def test_tc_7218_planned_days_both_ends_counted(fx):
    """TC-7218 (LLR-5932.4/1): planned days are the working days from the planned start through
    the planned end, both counted."""
    rows = fx.plain("p-acme")["stages"]["rows"]
    assert [r["planned_days"] for r in rows] == \
        [r["planned_days"] for r in ex("acme", "stages", "rows")]
    for r in rows:
        assert r["planned_days"] == max(1, dates.workdays_between(
            day(r["planned_start"]) - ONE, day(r["planned_end"]), CAL)), r["stage_id"]
    assert rows[0]["planned_days"] == ex("mutants", "planned_exclusive", "shipped_rule")


def test_tc_7218_no_planned_days_without_both_days(fx):
    """TC-7218 (LLR-5932.4/2): no planned days when a planned day is missing (Borde's start is
    out of reach, Al revés has no end)."""
    rows = fx.plain("p-hostil")["stages"]["rows"]
    for name in ("Borde", "Al revés"):
        assert by_id(rows, "name", name)["planned_days"] is None
        assert by_id(ex("hostil", "stages", "rows"), "name", name)["planned_days"] is None


def test_tc_7219_delta_is_actual_minus_planned(fx):
    """TC-7219 (LLR-5932.5/1): the difference is actual minus planned when both are known."""
    for key in ("acme", "app", "globex"):
        rows = fx.plain(PID[key])["stages"]["rows"]
        assert [r["delta"] for r in rows] == [r["delta"] for r in ex(key, "stages", "rows")], key
        for r in rows:
            both = r["actual_days"] is not None and r["planned_days"] is not None
            assert r["delta"] == (r["actual_days"] - r["planned_days"] if both else None), key


def test_tc_7220_the_first_reason_that_applies(fx):
    """TC-7220 (LLR-5932.6/1): a stage with no actual days gives the first reason that applies;
    one with actual days gives ``""``."""
    got = _agreement(fx)["rows"]
    assert [(r["project"], r["stage"], r["why"]) for r in got] == \
        [(r["project"], r["stage"], r["why"]) for r in ex("agreement", "rows")]
    reasons = set(ex("messages", "why").values())
    assert {r["why"] for r in got if r["compilation"] is None} == reasons
    assert {r["why"] for r in got if r["compilation"] is not None} == {""}
    borde = by_id(fx.plain("p-hostil")["stages"]["rows"], "name", "Borde")
    assert borde["why"] == ex("mutants", "why_long_first", "shipped_rule")


def test_tc_7262_the_start_shift(fx):
    """TC-7262 (LLR-5932.7/1): the signed working days from the planned start to the stored
    start; none for a planned stage or a missing day."""
    acme = [r["start_shift"] for r in fx.plain("p-acme")["stages"]["rows"]]
    assert acme == [r["start_shift"] for r in ex("acme", "stages", "rows")]
    assert acme == ex("mutants", "shift_through", "shipped_rule")
    for key in ("initech", "app", "hostil"):
        assert [r["start_shift"] for r in fx.plain(PID[key])["stages"]["rows"]] == \
            [r["start_shift"] for r in ex(key, "stages", "rows")], key
    for r in fx.plain("p-acme")["stages"]["rows"]:
        assert r["start_shift"] == dates.workdays_between(day(r["planned_start"]),
                                                          day(r["start"]), CAL)


def test_tc_7263_an_active_stages_days_so_far(fx):
    """TC-7263 (LLR-5932.8/1): an active stage's days so far run from its start through the end
    day (TODAY for an open project, the end day for a closed one); a done stage has none."""
    i2 = by_id(fx.plain("p-initech")["stages"]["rows"], "stage_id", "i2")
    assert i2["so_far"] == by_id(ex("initech", "stages", "rows"), "stage_id", "i2")["so_far"]
    assert i2["so_far"] == dates.workdays_between(day(i2["start"]) - ONE, TODAY, CAL)
    g = fx.plain("p-globex")
    assert g["stages"]["rows"][0]["so_far"] == ex("mutants", "so_far_today", "shipped_rule") \
        == dates.workdays_between(day(g["stages"]["rows"][0]["start"]) - ONE, day(g["end"]),
                                  CAL)
    for key in PROJECTS:
        for r in fx.plain(PID[key])["stages"]["rows"]:
            if r["state"] == "done":
                assert r["so_far"] is None, (key, r["stage_id"])


def test_tc_7270_a_stages_size_end(fx):
    """TC-7270 (LLR-5932.9/1, R-E3-B9-19): each stage row's size end — the working day its planned
    size ends, counted from its start on the board's calendar — is the day R3 would have counted
    with `dates.add_workdays` (`incR3/examples/compute_examples.py:366`), and none with no start
    or no planned size. For a stage over its size, the working days after its size end through
    its closed day are its delta, so R3's boundary and R2's chip cannot drift (E3-R3-2)."""
    over = []
    for key in PROJECTS:
        rows = fx.plain(PID[key])["stages"]["rows"]
        assert [[r["stage_id"], r["start"], r["planned_days"], r["size_end"]] for r in rows] == \
            ex("size_end", "rows", key), key
        for r in rows:
            start, size = day(r["start"]), r["planned_days"]
            if start is None or size is None:
                assert r["size_end"] is None, (key, r["stage_id"])
                continue
            # R3's rule, counted here independently of the product's index
            assert day(r["size_end"]) == dates.add_workdays(
                start, size - 1 if CAL.is_workday(start) else size, CAL), (key, r["stage_id"])
            assert dates.workdays_between(start - ONE, day(r["size_end"]), CAL) == size
            if r["delta"] is not None and r["delta"] > 0:
                n = dates.workdays_between(day(r["size_end"]), day(r["closed"]), CAL)
                assert n == r["delta"], (key, r["stage_id"])
                over.append([key, r["stage_id"], r["size_end"], r["closed"], n, r["delta"]])
    assert over == ex("size_end", "over_size")
    acme = [r["size_end"] for r in fx.plain("p-acme")["stages"]["rows"]]
    assert acme == ex("mutants", "size_end_elapsed", "shipped_rule")
    assert acme != ex("mutants", "size_end_elapsed", "mutant")


# =========================================================================== #
# 4.4 the compilation and the ladder agree (HLR-5933)
# =========================================================================== #
def test_tc_7221_every_ladder_stage_reads_the_same_days(fx):
    """TC-7221 (LLR-5933.1/1): every stage the Plan's ladder lists reads the same days in the
    compilation: 11 ladder records, 11 matched, 0 mismatches."""
    got = _agreement(fx)
    assert got == ex("agreement")
    assert got["rows"][0]["compilation"] == ex("mutants", "actual_to_end", "shipped_rule")


def test_tc_7222_no_ladder_record_no_actual_days(fx):
    """TC-7222 (LLR-5933.2/1): a stage the ladder does not list has no actual days."""
    rows = _agreement(fx)["rows"]
    unlisted = [r for r in rows if r["ladder"] is None]
    assert len(unlisted) == len([r for r in ex("agreement", "rows") if r["ladder"] is None])
    assert all(r["compilation"] is None for r in unlisted)


def test_tc_7223_stage_days_equals_the_ladder_on_every_stage(fx, monkeypatch):
    """TC-7223 (LLR-5933.3/1): one public `plan.stage_days(stage, cal)` that
    `plan.finished_stages` reads its days through; equal to the ladder on the 19 fixture stages,
    and the compilation's actual days are its count (no second count)."""
    stage_days = need("taskboard.plan", "stage_days")
    ladder = list(plan.finished_stages([(FX["board_key"], FX["board"], fx.board, CAL)]))
    queue, rows, bad = list(ladder), [], 0
    for p in fx.board.projects:
        compiled = fx.compile(p.id).stages.rows
        for st, row in zip(models.project_stages(p), compiled, strict=True):
            n = stage_days(st, CAL)
            listed = None
            if queue and queue[0].project == p.name and queue[0].stage == st.name:
                listed = queue.pop(0).days
            bad += n != listed
            assert row.actual_days == n, (p.name, st.name)
            rows.append({"project": p.name, "stage": st.name, "stage_days": n,
                         "finished_stages": listed})
    assert queue == []
    assert {"rows": rows, "stages": len(rows), "mismatches": bad} == ex("stage_days")
    calls = []

    def spy(stage, cal):
        n = stage_days(stage, cal)
        calls.append((stage.name, n))
        return n
    monkeypatch.setattr(plan, "stage_days", spy)
    again = plan.finished_stages([(FX["board_key"], FX["board"], fx.board, CAL)])
    assert again == ladder
    assert [(f.stage, f.days) for f in again] == [c for c in calls if c[1] is not None]


# =========================================================================== #
# 4.5 the roadblocks (HLR-5934)
# =========================================================================== #
def _rb(fx, key):
    return fx.plain(PID[key])["roadblocks"]["rows"]


def test_tc_7224_one_row_per_roadblock_with_its_resolution(fx):
    """TC-7224 (LLR-5934.1/1): one row per roadblock entry in stored order, resolved on its
    earliest `resolved` child's day."""
    pick = ("entry_id", "stage_id", "text", "owner", "opened", "resolved")
    assert [[r[k] for k in pick] for r in _rb(fx, "acme")] == \
        [[r[k] for k in pick] for r in ex("acme", "roadblocks", "rows")]
    assert [r["entry_id"] for r in _rb(fx, "acme")] == \
        [e["id"] for e in FX["entries"]["p-acme"] if e["kind"] == "roadblock"]


def test_tc_7225_days_open_in_working_days(fx):
    """TC-7225 (LLR-5934.2/1): days open are the working days from the opened day to the
    resolved day."""
    for key in ("acme", "app"):
        for got, want in zip(_rb(fx, key), ex(key, "roadblocks", "rows"), strict=True):
            assert got["days_open"] == want["days_open"], got["entry_id"]
            if got["resolved"] is not None:
                assert got["days_open"] == dates.workdays_between(
                    day(got["opened"]), day(got["resolved"]), CAL)
    assert _rb(fx, "acme")[0]["days_open"] == ex("mutants", "calendar_days", "shipped_rule") \
        == ex("mutants", "open_inclusive", "shipped_rule")


def test_tc_7226_an_open_roadblock_counts_to_the_end_day(fx):
    """TC-7226 (LLR-5934.3/1): an unresolved roadblock counts to the project's end day: Portal
    Acme's `e12` to 2026-12-11, Initech's `i01` to TODAY, a reopened Portal Acme's `e12` to
    TODAY."""
    e12 = by_id(_rb(fx, "acme"), "entry_id", "e12")
    assert e12["days_open"] == by_id(ex("acme", "roadblocks", "rows"), "entry_id",
                                     "e12")["days_open"] == ex("mutants", "end_today",
                                                               "shipped_rule")
    assert e12["days_open"] == dates.workdays_between(day(e12["opened"]), day(ex("acme", "end")),
                                                      CAL)
    assert by_id(_rb(fx, "initech"), "entry_id", "i01")["days_open"] == \
        by_id(ex("initech", "roadblocks", "rows"), "entry_id", "i01")["days_open"]
    pr = plain(fx.compile("p-acme", board=only(fx.board, "p-acme", status="on_track")))
    assert [r for r in pr["roadblocks"]["rows"] if r["resolved"] is None] == \
        ex("end_day", "acme_reopened")[3]
    assert pr["summary"]["actual_days"] == ex("end_day", "acme_reopened")[4]


def test_tc_7227_days_without_follow_up_note_by_note(fx):
    """TC-7227 (LLR-5934.4/1): the silences summed note by note over the roadblock's life:
    5, 2, 5, 2 — not the last silence alone."""
    got = [r["days_silent"] for r in _rb(fx, "acme")]
    assert got == [r["days_silent"] for r in ex("acme", "roadblocks", "rows")]
    assert got == ex("mutants", "silent_day_before", "shipped_rule")
    assert got[0] == ex("mutants", "silent_last_only", "shipped_rule")


def test_tc_7227_days_without_follow_up_open_and_old(fx):
    """TC-7227 (LLR-5934.4/2): an open roadblock of an open project (Initech `i01`) and one
    from before the action log (App móvil `m02`)."""
    for key in ("initech", "app"):
        assert [r["days_silent"] for r in _rb(fx, key)] == \
            [r["days_silent"] for r in ex(key, "roadblocks", "rows")], key


def test_tc_7264_follow_up_days_and_silent_spans(fx):
    """TC-7264 (LLR-5934.7/1): each row's follow-up days and silent spans (start, end, working
    days); on every row of the five projects the spans sum to its days without follow-up."""
    for key in ("acme", "initech"):
        assert [(r["followups"], r["silent"]) for r in _rb(fx, key)] == \
            [(r["followups"], r["silent"]) for r in ex(key, "roadblocks", "rows")], key
    for key in PROJECTS:
        for r in _rb(fx, key):
            assert sum(s["days"] for s in r["silent"]) == r["days_silent"], (key, r["entry_id"])
            for s in r["silent"]:
                assert s["days"] == dates.workdays_between(day(s["start"]) - ONE,
                                                           day(s["end"]), CAL)
    assert [r["days_silent"] for r in _rb(fx, "acme")] != \
        ex("mutants", "silent_day_before", "mutant")


# =========================================================================== #
# 4.6 the roadblocks by owner (HLR-5935)
# =========================================================================== #
def test_tc_7230_owner_totals(fx):
    """TC-7230 (LLR-5935.1/1): per owner (none included) the count, the open ones, the days open
    and the days without follow-up."""
    for key in ("acme", "initech"):
        owners = fx.plain(PID[key])["roadblocks"]["owners"]
        assert owners == ex(key, "roadblocks", "owners"), key
        rows = _rb(fx, key)
        for o in owners:
            mine = [r for r in rows if r["owner"] == o["owner"]]
            assert [o["count"], o["open"], o["days_open"], o["days_silent"]] == \
                [len(mine), sum(r["resolved"] is None for r in mine),
                 sum(r["days_open"] for r in mine), sum(r["days_silent"] for r in mine)]


def test_tc_7231_the_busiest_owner_first(fx):
    """TC-7231 (LLR-5935.2/1): by count, then days open, then first roadblock."""
    labels = [o["label"] for o in fx.plain("p-acme")["roadblocks"]["owners"]]
    assert labels == ex("mutants", "owner_alpha", "shipped_rule")
    assert labels != ex("mutants", "owner_alpha", "mutant")


def test_tc_7232_owner_labels(fx):
    """TC-7232 (LLR-5935.3/1): `@<handle>`, and `no owner` for none."""
    for o in fx.plain("p-acme")["roadblocks"]["owners"]:
        assert o["label"] == (MSG["no_owner"] if o["owner"] is None else f"@{o['owner']}")
    assert [o["label"] for o in fx.plain("p-acme")["roadblocks"]["owners"]] == \
        [o["label"] for o in ex("acme", "roadblocks", "owners")]


def test_tc_7232_no_owner_equals_the_strips_label(fx):
    """TC-7232 (LLR-5935.3/2): the no-owner label is the stage strip's own
    (`views.STAGE_OWNERLESS`)."""
    from taskboard import views
    assert MSG["no_owner"] == views.STAGE_OWNERLESS
    nobody = by_id(fx.plain("p-acme")["roadblocks"]["owners"], "owner", None)
    assert nobody["label"] == views.STAGE_OWNERLESS


# =========================================================================== #
# 4.7 the entries by kind per ISO week (HLR-5936)
# =========================================================================== #
def test_tc_7233_iso_weeks_monday_first(fx):
    """TC-7233 (LLR-5936.1/1): each entry in its ISO week, Monday first, counted per kind in
    `entries.ENTRY_KINDS` order: the Sunday note of 2026-11-29 is in 2026-W48."""
    got = fx.plain("p-acme")["entries"]
    assert got["kinds"] == ex("constants", "entry_kinds")
    for wk in ("2026-W48", "2026-W49"):
        assert by_id(got["weeks"], "week", wk) == by_id(ex("acme", "entries", "weeks"), "week", wk)
    for w in got["weeks"]:
        monday = day(w["monday"])
        assert monday.weekday() == 0 and w["week"] == monday.strftime("%G-W%V")
    assert got["weeks"] == ex("mutants", "sunday_weeks", "shipped_rule")


def test_tc_7234_every_week_first_to_last(fx):
    """TC-7234 (LLR-5936.2/1): every week from the first holding an entry to the last, empty
    weeks counting zeros; none for a project with no entry."""
    for key in ("acme", "app", "globex"):
        weeks = fx.plain(PID[key])["entries"]["weeks"]
        assert weeks == ex(key, "entries", "weeks"), key
        mondays = [day(w["monday"]) for w in weeks]
        assert all((b - a).days == 7 for a, b in zip(mondays, mondays[1:])), key
    assert len(fx.plain("p-acme")["entries"]["weeks"]) == ex("mutants", "sparse_weeks",
                                                             "shipped_rule")


def test_tc_7235_totals_per_kind(fx):
    """TC-7235 (LLR-5936.3/1): the totals per kind of the counted entries."""
    for key in ("acme", "hostil"):
        got = fx.plain(PID[key])["entries"]
        assert got["totals"] == ex(key, "entries", "totals"), key
        assert got["totals"] == [sum(w["counts"][k] for w in got["weeks"])
                                 for k in range(len(got["kinds"]))], key


# =========================================================================== #
# 4.8 the unforeseen tasks (HLR-5937)
# =========================================================================== #
def test_tc_7236_the_added_day_and_its_source(fx):
    """TC-7236 (LLR-5937.1/1): the added day is the latest project move into it (`moved`), else
    `created`, else the first birth record (`history`)."""
    rows = fx.plain("p-acme")["unforeseen"]["rows"]
    assert rows == ex("acme", "unforeseen", "rows")
    assert {r["source"] for r in rows} <= set(ex("constants", "sources"))
    for r in rows:
        if r["source"] == "created":
            assert r["added"] == fx.board.task_by_id(r["task_id"]).created[:10]


def test_tc_7236_with_no_records_the_created_stamp(fx, tmp_path):
    """TC-7236 (LLR-5937.1/2): with no record read, Integrar pasarela de pagos is dated by its
    `created` stamp."""
    none, _ = no_history(tmp_path / "empty")
    assert fx.plain("p-acme", records=none)["unforeseen"]["rows"] == \
        ex("empty_history", "unforeseen", "rows")


def test_tc_7237_added_after_the_start_is_unforeseen(fx):
    """TC-7237 (LLR-5937.2/1): a task added after the start day is unforeseen (by added day,
    then board order); one added on the start day is foreseen."""
    for key in ("acme", "app"):
        got = fx.plain(PID[key])["unforeseen"]
        assert got == ex(key, "unforeseen"), key
        assert all(r["added"] > got["start"] for r in got["rows"]), key
        assert [r["added"] for r in got["rows"]] == sorted(r["added"] for r in got["rows"])
    assert fx.plain("p-acme")["unforeseen"]["rows"] == ex("mutants", "on_start_day",
                                                          "shipped_rule")


def test_tc_7238_one_unknown_added_day(fx):
    """TC-7238 (LLR-5937.3/1): Nota sin fecha has no known added day: 1, with its note."""
    got = fx.plain("p-acme")["unforeseen"]
    assert got["unknown"] == ex("acme", "unforeseen", "unknown") == 1
    assert got["notes"] == [MSG["unknown_one"]]


def test_tc_7239_no_start_lists_none(fx):
    """TC-7239 (LLR-5937.4/1): with no start day, no task is unforeseen or foreseen, with the
    note `no start day — …`."""
    cases = (("no_start", only(fx.board, "p-initech", stages=[], start_date=None), "p-initech"),
             ("after_end", only(fx.board, "p-globex",               # R-E4-B9-13
                                stages=[ex("project_start", "after_end_stage")]), "p-globex"))
    for key, board, pid in cases:
        got = fx.plain(pid, board=board)["unforeseen"]
        assert got == ex("project_start", key, "unforeseen"), key
        assert (got["rows"], got["foreseen"], got["notes"]) == ([], 0, [MSG["no_start"]]), key


# =========================================================================== #
# 4.9 the date slips (HLR-5938)
# =========================================================================== #
def test_tc_7240_slips_later_by_a_working_day(fx):
    """TC-7240 (LLR-5938.1/1): a later due or end by at least one working day is a slip of
    those working days; a start change, a pull-in and a 0-working-day move are not."""
    got = fx.plain("p-acme")
    assert got["slips"]["rows"] == ex("acme", "slips", "rows")
    assert _slip_rows(got) == ex("mutants", "start_slips", "shipped_rule") \
        == ex("mutants", "zero_slips", "shipped_rule") == ex("mutants", "any_move", "shipped_rule")
    assert _slip_rows(got) != ex("mutants", "start_slips", "mutant")
    assert _slip_rows(got) != ex("mutants", "zero_slips", "mutant")
    assert _slip_rows(got) != ex("mutants", "any_move", "mutant")


def test_tc_7240_stage_end_and_open_project_slips(fx):
    """TC-7240 (LLR-5938.1/2): a task's due and a stage's end of an open project, a stage's end
    of a cancelled one."""
    for key in ("initech", "globex"):
        assert fx.plain(PID[key])["slips"]["rows"] == ex(key, "slips", "rows"), key


def test_tc_7241_rows_order_and_totals(fx):
    """TC-7241 (LLR-5938.2/1): rows by working days, then slips, highest first, then project,
    stages, tasks; the totals."""
    got = fx.plain("p-acme")["slips"]
    assert [r["ref_id"] for r in got["rows"]] == [r["ref_id"] for r in ex("acme", "slips", "rows")]
    assert (got["slips"], got["days"]) == (ex("acme", "slips", "slips"),
                                           ex("acme", "slips", "days"))
    assert (got["slips"], got["days"]) == (sum(r["slips"] for r in got["rows"]),
                                           sum(r["days"] for r in got["rows"]))
    assert _slip_rows(fx.plain("p-acme"))[:3] == ex("mutants", "slips_first", "shipped_rule")
    a03 = by_id(got["rows"], "ref_id", "a03")
    assert a03["current"] == fx.board.task_by_id("a03").due_date


def test_tc_7242_set_or_cleared_is_not_a_slip(fx):
    """TC-7242 (LLR-5938.3/1): a due set from null or cleared to null is no slip: no row for
    Ajustar contraste del botón or Corregir textos legales."""
    refs = [r["ref_id"] for r in fx.plain("p-acme")["slips"]["rows"]]
    for title in ("Ajustar contraste del botón", "Corregir textos legales"):
        tid = next(t.id for t in fx.board.tasks if t.title == title)
        assert any(r["kind"] == "date" and r["task"] == tid for r in fx.records), title
        assert tid not in refs, title


def test_tc_7243_a_deleted_tasks_slip_has_no_title(fx):
    """TC-7243 (LLR-5938.4/1): a slipped task no longer on the board keeps its row, with no
    title and no current day."""
    a13 = by_id(fx.plain("p-acme")["slips"]["rows"], "ref_id", "a13")
    assert fx.board.task_by_id("a13") is None
    assert a13 == by_id(ex("acme", "slips", "rows"), "ref_id", "a13")
    assert (a13["title"], a13["current"]) == (None, None)


def test_tc_7258_an_undone_slip_is_withdrawn(fx):
    """TC-7258 (LLR-5938.5/1): an undo withdraws the change it reverses, with its slip:
    Migrar cuentas heredadas 1 slip of 4 days, not 2 of 9."""
    got = fx.plain("p-acme")
    a07 = by_id(got["slips"]["rows"], "ref_id", "a07")
    assert a07 == by_id(ex("acme", "slips", "rows"), "ref_id", "a07")
    assert _slip_rows(got) == ex("mutants", "undo_ignored", "shipped_rule")
    assert _slip_rows(got) != ex("mutants", "undo_ignored", "mutant")


def test_tc_7265_the_chain_of_values(fx):
    """TC-7265 (LLR-5938.6/1): the first remaining change's `from`, then each remaining `to`
    that is a stored day."""
    rows = fx.plain("p-acme")["slips"]["rows"]
    for ref in ("p-acme", "a03", "a05", "a07"):
        assert by_id(rows, "ref_id", ref)["values"] == \
            by_id(ex("acme", "slips", "rows"), "ref_id", ref)["values"], ref
    assert by_id(rows, "ref_id", "a07")["values"] == ex("mutants", "chain_keeps_undone",
                                                        "shipped_rule")
    assert by_id(fx.plain("p-hostil")["slips"]["rows"], "ref_id", "h-t1")["values"] == \
        by_id(ex("hostil", "slips", "rows"), "ref_id", "h-t1")["values"]


# =========================================================================== #
# 4.10 the phase lead times (HLR-5939)
# =========================================================================== #
def test_tc_7244_a_stay_runs_to_the_next_move(fx):
    """TC-7244 (LLR-5939.1/1): a stay runs from the move into a phase to the task's next move,
    counted as working days from one day to the other."""
    rows = fx.plain("p-acme")["phases"]["rows"]
    want = ex("acme", "phases", "rows")
    assert by_id(rows, "phase", "Backlog")["max"] == by_id(want, "phase", "Backlog")["max"]
    assert by_id(rows, "phase", "Revisión")["median"] == by_id(want, "phase", "Revisión")["median"]
    assert _phase_rows(fx.plain("p-acme")) == ex("mutants", "lead_inclusive", "shipped_rule")


def test_tc_7245_per_phase_count_median_p90_max_open(fx):
    """TC-7245 (LLR-5939.2/1): per board phase holding a stay, in board order: count, median
    (the Plan's rule), nearest-rank p90, max, open."""
    for key in ("acme", "initech"):
        rows = fx.plain(PID[key])["phases"]["rows"]
        assert rows == ex(key, "phases", "rows"), key
        order = [p for p in FX["phases"] if p in {r["phase"] for r in rows}]
        assert [r["phase"] for r in rows] == order, key
    got = _phase_rows(fx.plain("p-acme"))
    assert got == ex("mutants", "float_median", "shipped_rule") \
        == ex("mutants", "p90_floor_index", "shipped_rule")
    assert got != ex("mutants", "float_median", "mutant")
    assert got != ex("mutants", "p90_floor_index", "mutant")


def test_tc_7266_an_undone_phase_move_is_cancelled(fx):
    """TC-7266 (LLR-5939.4/1): an undone phase move cancels the move it undoes; no stay is
    split."""
    got = _phase_rows(fx.plain("p-acme"))
    assert got == _phase_rows(ex("acme")) == ex("mutants", "phase_undo_ignored", "shipped_rule")
    assert got != ex("mutants", "phase_undo_ignored", "mutant")
    hostil = fx.plain("p-hostil")["phases"]["rows"]
    assert hostil == ex("hostil", "phases", "rows")
    assert "Doing" not in [r["phase"] for r in hostil]


def test_tc_7267_the_lead_time(fx):
    """TC-7267 (LLR-5939.5/1): per task, from its first move into a middle phase to its first
    later move into the last; count, median, p90, max."""
    for key in ("acme", "app", "initech"):
        assert fx.plain(PID[key])["phases"]["lead"] == ex(key, "phases", "lead"), key
    acme = fx.plain("p-acme")
    assert acme["phases"]["lead"] == ex("mutants", "lead_from_birth", "shipped_rule")
    assert acme["phases"]["lead"] != ex("mutants", "lead_from_birth", "mutant")
    assert acme["summary"]["lead_median"] == ex("acme", "summary", "lead_median")


# =========================================================================== #
# 4.11 a partial history (HLR-5940)
# =========================================================================== #
def test_tc_7247_since_is_the_first_r1_era_day(fx):
    """TC-7247 (LLR-5940.1/1): the stage and slip sections' `since` is the action log's first
    day (an R1-era record), the phase section's the first phase move's, both board-wide."""
    first_log = _r1_era_first_day(fx.records).isoformat()
    first_phase = min(datetime.fromisoformat(r["at"]).date() for r in fx.records
                      if r["kind"] == "phase" and _within(r["at"][:10])).isoformat()
    for key in PROJECTS:
        got = fx.plain(PID[key])
        assert (got["stages"]["since"], got["slips"]["since"], got["phases"]["since"]) == \
            (ex(key, "stages", "since"), ex(key, "slips", "since"),
             ex(key, "phases", "since")), key
        assert (got["stages"]["since"], got["slips"]["since"], got["phases"]["since"]) == \
            (first_log, first_log, first_phase), key
    app = fx.plain("p-app")["stages"]
    assert [app["since"], app["notes"]] == ex("mutants", "since_any_kind", "shipped_rule")
    assert [app["since"], app["notes"]] != ex("mutants", "since_any_kind", "mutant")


def test_tc_7248_no_data_before_the_log_began(fx):
    """TC-7248 (LLR-5940.2/1): a history-fed section whose `since` is after the project's start
    says `no data before <since>`; App móvil's phases (started after 2026-05-25) and every
    section of Portal Acme say nothing."""
    app = fx.plain("p-app")
    for section in ("stages", "slips", "phases"):
        assert app[section]["notes"] == ex("app", section, "notes"), section
    gap = [MSG["gap_before"].format(day=app["stages"]["since"])]
    assert app["stages"]["notes"] == app["slips"]["notes"] == gap
    assert app["phases"]["notes"] == []
    acme = fx.plain("p-acme")
    assert [acme[s]["notes"] for s in ("stages", "slips", "phases")] == [[], [], []]


def test_tc_7268_the_notes_through_r1s_reader(fx, tmp_path):
    """TC-7268 (LLR-5940.2/3, R-E3-B9-11): the fixture's lines written to `history.jsonl` by
    R1's writer, read by `history.read(board_path, every_kind=True)` and compiled: App móvil's
    stage and slip sections say `no data before 2026-09-01`."""
    from taskboard import history
    board_path = tmp_path / "app" / "board.json"
    recs, skipped = records(board_path.parent, LINES)
    assert history.history_path(board_path).read_text(encoding="ascii").splitlines() == LINES
    assert (len(recs), skipped) == (FX["reader"]["records"], FX["reader"]["skipped"])
    app = fx.compile("p-app", records=recs)
    assert list(app.stages.notes) == ex("route", "app_stages_notes")
    assert list(app.slips.notes) == ex("route", "app_slips_notes")


def test_tc_7249_an_empty_history_says_so(fx, tmp_path):
    """TC-7249 (LLR-5940.3/1): with no record (R1's reader on a missing file gives `[]`), each
    history-fed section has no `since` and says `no data — the history holds no <what> yet`."""
    none, skipped = no_history(tmp_path / "empty")
    assert (none, skipped) == ([], 0)
    got = fx.plain("p-acme", records=none)
    what = MSG["what"]
    for section, kind in (("stages", "stage_changed"), ("slips", "date"), ("phases", "phase")):
        assert got[section]["since"] is None, section
        assert got[section]["notes"] == [MSG["no_records"].format(what=what[kind])], section
        assert got[section]["notes"] == ex("empty_history", section, "notes"), section
    assert got == ex("empty_history")


def test_tc_e5_b9_11_no_unused_parameter_alias_or_dead_test():
    """TC-E5-B9-11 (E5-B9-11, inspection; no behaviour changes — the R2 suite stays green):
    `stage_section` reads every parameter it takes and aliases no name it already holds
    (`count = wd.through`, `upto = end`); `slip_section` holds no `fields[...] is not None`
    test (every value of `fields` is a field name). NC the shipped signature with `project` and
    `today` never read: RED."""
    import ast
    import inspect
    import textwrap
    pm = need("taskboard.postmortem", "stage_section").__globals__

    def tree_of(fn):
        return ast.parse(textwrap.dedent(inspect.getsource(fn)))

    stage = tree_of(pm["stage_section"])
    loads = {n.id for n in ast.walk(stage) if isinstance(n, ast.Name)
             and isinstance(n.ctx, ast.Load)}
    assert set(inspect.signature(pm["stage_section"]).parameters) - loads == set()
    aliases = [ast.unparse(n) for n in ast.walk(stage) if isinstance(n, ast.Assign)
               and (isinstance(n.value, ast.Name) and n.value.id == "end"
                    or ast.unparse(n.value) == "wd.through")]
    assert aliases == []
    dead = [ast.unparse(n) for n in ast.walk(tree_of(pm["slip_section"]))
            if isinstance(n, ast.Compare) and ast.unparse(n.left).startswith("fields[")
            and isinstance(n.ops[0], ast.IsNot)]
    assert dead == []
