"""incG1 — project stages in the model: the stored shape and the one readers, at layer 0.

Batch 2026-12-17-batch-03 · US-5701 · HLR-5701, HLR-5702, HLR-5703 ·
LLR-5701.1-.9, LLR-5702.1-.9, LLR-5703.1-.3 · TC-6301..TC-6318, TC-6340, TC-6508,
TC-6509 (and the layer-0 half of TC-6330 / TC-6511 on `models.apply_project_stages`).

Why it matters: a stage is the plan's time range, read by three sibling increments
through `models.project_stages` / `models.task_stage`. A reader that raised on a hand
edit or a teammate's `team.json` would close the board; one that let a duplicate, a
65-character id or an unreadable date through would draw a stage that is not there;
a writer that always wrote `"stages": []` would change the bytes of every board that
never used stages.

Every expected value is read from `incG1/examples/examples.json`. The readers, the
`Stage` record and the new dataclass fields do not exist on the base tree, so every
test here fails RED there on its first product call.
"""
from __future__ import annotations

import dataclasses
import json
import re

import pytest

from stages_fixture import (EX, KEYS, PORTAL, ex, frozen, need, no_clipboard,  # noqa: F401
                            portal_board, project, record, stage_dict, stages_of, task,
                            write_board)
from taskboard import models
from taskboard.models import Board, Project, Task
from taskboard.team_sync import TEAM_FILENAME, TeamState


class _Legacy:
    """An object outside the readers' rejection set with no `stages`/`stage` attribute:
    only the legacy `extra` seat (E3-G1-8)."""

    def __init__(self, extra):
        self.extra = extra


def _from_raw(stages) -> Project:
    return Project.from_dict({"id": "p1", "name": "Portal", "stages": stages})


def _loaded(tmp_path, stages, name="raw.json") -> Project:
    """The same raw value through the board file's load door."""
    path = write_board(tmp_path / name, [project("p1", "Portal", stages)])
    return Board.load(path).project_by_id("p1")


def _task_stage(proj, t):
    return need("taskboard.models", "task_stage")(proj, t)


def _portal() -> Project:
    return Project(name="Portal", id="p1", stages=json.loads(json.dumps(PORTAL)))


# =========================================================================== #
# LLR-5701.1 — a project's stages written only when non-empty (TC-6301)
# =========================================================================== #
def test_tc_6301_stages_are_written_only_when_non_empty(tmp_path):
    """TC-6301 (LLR-5701.1): the three-stage project writes `stored_shape.with_stages`
    (keys in `stage_record_keys` order); a stage-less project writes no `"stages"` key;
    a board with no stages loads and saves byte-identical. NC: always writing
    `"stages": []` gives the stage-less project the key."""
    path = tmp_path / "b.json"
    Board([_portal(), Project(name="Bare", id="p2")], [], path).save()
    rec = record(path, "p1")
    assert rec["stages"] == ex("stored_shape", "with_stages", "stages")
    assert [list(s) for s in rec["stages"]] == [KEYS] * len(PORTAL)
    bare = record(path, "p2")
    assert {k: bare[k] for k in bare if k == "stages"} == ex("stored_shape", "without_stages")
    before = path.read_bytes()
    Board.load(path).save()
    assert path.read_bytes() == before

    plain = tmp_path / "plain.json"
    Board([Project(name="Plain", id="p3")], [Task(title="T", project_id="p3", id="t1")],
          plain).save()
    plain_bytes = plain.read_bytes()
    Board.load(plain).save()
    assert plain.read_bytes() == plain_bytes
    assert '"stages"' not in plain_bytes.decode("utf-8")


# =========================================================================== #
# LLR-5701.2 — a task's stage written only when set (TC-6302)
# =========================================================================== #
def test_tc_6302_a_task_stage_is_written_only_when_set(tmp_path):
    """TC-6302 (LLR-5701.2): a task with stage `s3` writes `stored_shape.task_with_stage`;
    a stage-less task writes no `"stage"` key; a board with no stage keys round-trips
    byte-identical. NC: always writing `"stage": null`."""
    path = tmp_path / "b.json"
    Board([_portal()], [Task(title="A", project_id="p1", id="t1", stage="s3"),
                        Task(title="B", project_id="p1", id="t2")], path).save()
    with_stage = ex("stored_shape", "task_with_stage")
    rec = record(path, "t1", "tasks")
    assert {k: rec[k] for k in with_stage} == with_stage
    rec2 = record(path, "t2", "tasks")
    assert {k: rec2[k] for k in rec2 if k == "stage"} == ex("stored_shape", "task_without_stage")

    plain = tmp_path / "plain.json"
    Board([Project(name="Plain", id="p3")], [Task(title="T", project_id="p3", id="t3")],
          plain).save()
    before = plain.read_bytes()
    Board.load(plain).save()
    assert plain.read_bytes() == before
    assert '"stage"' not in before.decode("utf-8")


# =========================================================================== #
# LLR-5701.3 — project_stages, the one reader, and its rejection set (TC-6303)
# =========================================================================== #
_SAMPLES = {"str": "stages", "int": 7, "float": 7.5, "bool": True,
            "list": list(PORTAL), "tuple": tuple(PORTAL), "dict": {"stages": list(PORTAL)}}


def test_tc_6303_project_stages_reads_normalised_stages_and_rejects_non_projects(tmp_path):
    """TC-6303 (LLR-5701.3, `project_stages_read`): the three-stage project → the three;
    `None`, `{}`, `7` and every type of the rejection set → `()`; an object with no
    `stages` attribute reads its legacy `extra["stages"]`; a present, empty field never
    resurrects the legacy value; unnormalised stored dicts (`hostile.controls`,
    `hostile.duplicates`) handed straight to the reader's three seats — the field, any
    object's attribute, the legacy `extra` — read normalised, first id kept. NC: rejecting
    every non-`Project`, reading the legacy seat while the field is present, or returning
    the stored dicts as-is (E4 survivor LLR-5701.3)."""
    want = ex("project_stages_read", "with_stages")
    assert stages_of(_portal()) == want
    assert stages_of(_from_raw(PORTAL)) == want
    assert stages_of(_loaded(tmp_path, PORTAL)) == want
    assert stages_of(None) == ex("project_stages_read", "none")
    assert stages_of({}) == ex("project_stages_read", "dict")
    assert stages_of(7) == ex("project_stages_read", "int")
    assert sorted(_SAMPLES) == sorted(ex("project_stages_read", "rejected"))
    for name in ex("project_stages_read", "rejected"):
        assert stages_of(_SAMPLES[name]) == [], name
    assert stages_of(_Legacy({"stages": list(PORTAL)})) == \
        ex("project_stages_read", "legacy_no_attribute")
    duck = _Legacy({})
    duck.stages = list(PORTAL)                     # any other object: its attribute is read
    assert stages_of(duck) == want
    assert stages_of(Project(name="P", id="p9", stages=[], extra={"stages": list(PORTAL)})) \
        == ex("project_stages_read", "field_empty_legacy_present")
    # the reader normalises by itself: no `from_dict` / `Board.load` between the stored
    # dicts and `project_stages`
    controls, dups = ex("hostile", "controls"), ex("hostile", "duplicates")
    for raw, clean in (([controls["raw"]], [controls["stage"]]), (dups["raw"], dups["stages"])):
        assert stages_of(Project(name="P", id="p9", stages=raw)) == clean     # the field
        raw_duck = _Legacy({})
        raw_duck.stages = raw                                                 # an attribute
        assert stages_of(raw_duck) == clean
        assert stages_of(_Legacy({"stages": raw})) == clean                   # the legacy seat


# =========================================================================== #
# LLR-5701.4 — task_stage(project, task) (TC-6304)
# =========================================================================== #
def test_tc_6304_task_stage_reads_the_field_against_the_project():
    """TC-6304 (LLR-5701.4, `task_stage`): valid, cleaned, no stage, four non-tasks,
    an unknown id with and without the project, the legacy seat only when the attribute
    is absent — 8/8. NC: ignoring membership returns `ghost`; resurrecting the legacy
    extra returns `s1`; rejecting non-`Task` objects returns `None` for the legacy one."""
    portal = _portal()
    assert _task_stage(portal, Task(title="A", stage="s1")) == ex("task_stage", "valid")
    assert _task_stage(portal, Task(title="A", stage=" s1\x07 ")) == ex("task_stage", "cleaned")
    assert _task_stage(None, Task(title="A")) == ex("task_stage", "no_stage")
    assert [_task_stage(None, t) for t in (None, 7, "s1", {})] == ex("task_stage", "non_task")
    assert _task_stage(None, {"stage": "s1"}) is None          # a dict is in the rejection set
    ghost = Task(title="G", stage=ex("task_stage", "unknown", "stored_id"))
    assert _task_stage(portal, ghost) == ex("task_stage", "unknown", "with_project")
    assert _task_stage(None, ghost) == ex("task_stage", "unknown", "without_project")
    assert _task_stage(None, _Legacy({"stage": "s1"})) == \
        ex("task_stage", "legacy_extra", "no_attribute")
    assert _task_stage(None, Task(title="L", stage=None, extra={"stage": "s1"})) == \
        ex("task_stage", "legacy_extra", "none_attribute")


# =========================================================================== #
# LLR-5701.5 / .6 — a teammate's team.json (TC-6305, TC-6306)
# =========================================================================== #
def _team(shared, projects) -> TeamState:
    shared.mkdir(parents=True, exist_ok=True)
    (shared / TEAM_FILENAME).write_text(json.dumps({
        "version": 2, "phases": ["Backlog", "Doing", "Review", "Done"],
        "roster": [{"id": "jav", "name": "Jav"}], "projects": projects}), encoding="utf-8")
    state = TeamState(shared, user_id="jav")
    assert state.load_config() is True
    return state


def test_tc_6305_a_synced_new_project_reads_its_stages_through_the_loading_rule(tmp_path):
    """TC-6305 (LLR-5701.5): a `team.json` project new to the board holding a stage with
    an unreadable start, a duplicate id and a non-object entry → one stage `s1` `Diseño`,
    start `null`, closed `null`; a synced `"stages": 7` → `()`. NC: copying the synced
    stages raw lets `Dup` or the raw start survive in the field or on disk."""
    raw = [{"id": "s1", "name": "Diseño", "start": "dec 1"}, {"id": "s1", "name": "Dup"}, 7]
    state = _team(tmp_path / "shared", [{"id": "p1", "name": "Shared", "stages": raw},
                                       {"id": "p2", "name": "Hostile", "stages": 7}])
    path = write_board(tmp_path / "b.json", [])
    board = Board.load(path)
    state.apply_config_to_board(board)
    want = [{"id": raw[0]["id"], "name": raw[0]["name"], "start": None, "end": None,
             "state": EX["stage_state_default"], "closed": None}]
    p1 = board.project_by_id("p1")
    assert stages_of(p1) == want
    assert [stage_dict(s) for s in p1.stages] == want            # the field holds them clean
    assert stages_of(board.project_by_id("p2")) == []
    board.save()
    assert record(path, "p1")["stages"] == want
    assert "stages" not in record(path, "p2")


def test_tc_6306_an_existing_project_keeps_its_stages_against_team_json(tmp_path):
    """TC-6306 (LLR-5701.6): an existing project holding the three stages against a
    `team.json` entry for it holding one different stage keeps the three. NC: the
    synced stages overwrite it and the count becomes 1."""
    state = _team(tmp_path / "shared", [{"id": "p1", "name": "Portal",
                                         "stages": [{"id": "x1", "name": "Otra"}]}])
    board = Board.load(write_board(tmp_path / "b.json", [project("p1", "Portal", PORTAL)]))
    state.apply_config_to_board(board)
    assert stages_of(board.project_by_id("p1")) == ex("stored_shape", "with_stages", "stages")


# =========================================================================== #
# LLR-5701.7 — Stage.closed (TC-6340)
# =========================================================================== #
def test_tc_6340_closed_is_kept_only_while_the_stage_is_done(tmp_path):
    """TC-6340 (LLR-5701.7, `stage_closed`): a done stage keeps an ISO `closed`; an
    unreadable `closed` reads `null`; an active stage holding a `closed` reads `null`.
    NC: keeping `closed` on a non-done stage or the raw text."""
    cases = [({"state": "done", "closed": "2026-12-01"}, ex("stage_closed", "read_done")),
             ({"state": "done", "closed": "2026-1-5"}, ex("stage_closed", "read_bad")),
             ({"state": "active", "closed": "2026-12-01"}, ex("stage_closed", "read_not_done"))]
    for i, (raw, want) in enumerate(cases):
        entry = {"id": "s1", "name": "A", **raw}
        assert stages_of(_from_raw([entry]))[0]["closed"] == want, raw
        assert stages_of(_loaded(tmp_path, [entry], f"c{i}.json"))[0]["closed"] == want, raw


# =========================================================================== #
# LLR-5701.8 — the Task.stage field is the one store (TC-6508)
# =========================================================================== #
def test_tc_6508_the_field_is_the_one_store_and_extra_is_never_written(tmp_path):
    """TC-6508 (LLR-5701.8, `task_stage.field_writer` / `extra_writer`): a task built with
    the field reads `s3` before and after a save and reload and writes the `"stage"` key
    beside `people`; a task holding only `extra["stage"]` reads none, writes no key and
    reads none after reload. NC: serialising the raw extra or reading it while the field
    is present."""
    fw, xw = ex("task_stage", "field_writer"), ex("task_stage", "extra_writer")
    portal = _portal()
    field_task = Task(title=fw["stored"]["title"], project_id="p1", id=fw["stored"]["id"],
                      stage=fw["stored"]["stage"], extra={"people": fw["stored"]["people"]})
    extra_task = Task(title=xw["stored"]["title"], project_id="p1", id=xw["stored"]["id"],
                      extra={"stage": fw["stored"]["stage"]})
    assert _task_stage(portal, field_task) == fw["before"]
    assert _task_stage(portal, extra_task) == xw["before"]
    path = tmp_path / "b.json"
    Board([portal], [field_task, extra_task], path).save()
    rec_f, rec_x = record(path, fw["stored"]["id"], "tasks"), record(path, xw["stored"]["id"], "tasks")
    assert {k: rec_f[k] for k in fw["stored"]} == fw["stored"]
    assert {k: rec_x[k] for k in xw["stored"]} == xw["stored"]
    assert "stage" not in rec_x
    again = Board.load(path)
    p = again.project_by_id("p1")
    assert _task_stage(p, again.task_by_id(fw["stored"]["id"])) == fw["after_reload"]
    assert _task_stage(p, again.task_by_id(xw["stored"]["id"])) == xw["after_reload"]


# =========================================================================== #
# LLR-5701.9 — the new fields come after `id` (TC-6509)
# =========================================================================== #
def test_tc_6509_the_new_fields_are_appended_after_id():
    """TC-6509 (LLR-5701.9, `fields`): the last `Task` field is `stage` after `id`; the
    last `Project` field is `stages` after `id`; `Task("multi", None, "Backlog", "high")`
    keeps priority `high` and no stage; `Project("Portal", "violet")` holds `[]`. NC:
    `stage` right after `phase` shifts the fourth positional field."""
    f = ex("fields")
    task_fields = [x.name for x in dataclasses.fields(Task)]
    project_fields = [x.name for x in dataclasses.fields(Project)]
    assert task_fields[-2:] == [f["task_shipped_last"], f["task_proposed_last"]]
    # Amended by Batch 11 inc11A (LLR-6101.1): `notes`, `urls`, `images` append after `stages`.
    assert project_fields[-5:] == [
        f["project_shipped_last"], f["project_proposed_last"], "notes", "urls", "images",
    ]
    assert task_fields[3] == f["task_shipped_fourth"]
    probe = Task("multi", None, "Backlog", "high")
    assert probe.priority == f["positional_probe"]["priority"]
    assert probe.stage == f["positional_probe"]["stage"]
    assert Project("Portal", "violet").stages == f["project_positional_stages"]


# =========================================================================== #
# LLR-2102.1 as incG1 amends it — `stages` / `stage` are known keys (E4 case row)
# =========================================================================== #
def test_llr_2102_1_stages_and_stage_are_known_keys_never_kept_in_extra(tmp_path):
    """LLR-2102.1 (amended by incG1): `_PROJECT_KEYS` holds `stages` and `_TASK_KEYS`
    holds `stage`, so a loaded record's stored value lands in the field ONLY and never
    also rides `extra` raw — where the legacy seat (`project_stages`/`task_stage` read
    `extra` when the attribute is absent) or a later writer could meet the unclean copy.
    Hostile raw values (a duplicate id, a control byte) make that raw copy differ from
    the field. NC: a key set without `stages`/`stage` keeps the raw value in `extra`
    (E4 probe `probe-2102`: no incG1 test saw it before this one)."""
    raw = ex("hostile", "duplicates", "raw")
    path = write_board(tmp_path / "b.json", [project("p1", "Portal", raw)],
                       [task("t1", "A", "p1", stage=" s1\x07 ")])
    board = Board.load(path)
    p1, t1 = board.project_by_id("p1"), board.task_by_id("t1")
    assert stages_of(p1) == ex("hostile", "duplicates", "stages")
    assert "stages" not in p1.extra, p1.extra
    assert t1.stage == ex("task_stage", "cleaned")
    assert "stage" not in t1.extra, t1.extra
    synced = Project.from_dict({"id": "p2", "name": "Shared", "stages": raw})   # team.json's door
    assert "stages" not in synced.extra, synced.extra
    assert "stage" not in Task.from_dict({"id": "t2", "title": "B", "stage": "s1"}).extra


# =========================================================================== #
# LLR-5702.1..9 — hostile stored stages (TC-6307..TC-6315)
# =========================================================================== #
@pytest.mark.parametrize("case", EX["hostile"]["not_list"], ids=lambda c: repr(c["raw"]))
def test_tc_6307_a_stages_value_that_is_not_a_list_reads_empty(tmp_path, case):
    """TC-6307 (LLR-5702.1, `hostile.not_list`): `"s1"`, an object, `7`, `true`, `null`
    each read `()`, from `Project.from_dict` and from a board file. NC: iterating a
    non-list yields characters or raises."""
    assert stages_of(_from_raw(case["raw"])) == case["stages"]
    assert stages_of(_loaded(tmp_path, case["raw"])) == case["stages"]


def test_tc_6308_non_object_entries_are_ignored(tmp_path):
    """TC-6308 (LLR-5702.2, `hostile.non_objects`): `"s1"`, `7`, `null`, `["s1"]` among two
    stage objects → `s1` `A`, `s2` `B`. NC: a nested list flattened or a scalar read."""
    h = ex("hostile", "non_objects")
    assert stages_of(_from_raw(h["raw"])) == h["stages"]
    assert stages_of(_loaded(tmp_path, h["raw"])) == h["stages"]


def test_tc_6309_an_unusable_stage_id_drops_its_stage(tmp_path):
    """TC-6309 (LLR-5702.3, `hostile.bad_ids`): `7`, `""`, blanks, an inner space and 65
    characters are ignored; 64 characters is kept; controls removed and trimmed reads
    `s01`; `s2` reads `s2` — 8/8. NC: a 65-character id or an inner space is returned."""
    entries, kept = [], []
    for i, case in enumerate(ex("hostile", "bad_ids")):
        name = case["stage"]["name"] if case["stage"] else f"Bad {i}"
        entry = {"id": case["raw_id"], "name": name}
        entries.append(entry)
        assert stages_of(_from_raw([entry])) == ([case["stage"]] if case["stage"] else []), \
            repr(case["raw_id"])
        if case["stage"]:
            kept.append(case["stage"])
    assert len(ex("hostile", "bad_ids")[5]["raw_id"]) == EX["stage_id_max"]
    assert stages_of(_from_raw(entries)) == kept
    assert stages_of(_loaded(tmp_path, entries)) == kept


def test_tc_6310_duplicate_ids_keep_the_first(tmp_path):
    """TC-6310 (LLR-5702.4, `hostile.duplicates`): `s1` `First`, `s2` `Third`. NC: keeping
    the last occurrence reads `Second`."""
    h = ex("hostile", "duplicates")
    assert stages_of(_from_raw(h["raw"])) == h["stages"]
    assert stages_of(_loaded(tmp_path, h["raw"])) == h["stages"]


def test_tc_6311_a_long_list_keeps_the_first_stages_max(tmp_path):
    """TC-6311 (LLR-5702.5, `hostile.count`, `hostile.thirty_three`): 5,000 entries →
    the first 32 in order; 33 entries → 32, the last `s31`. NC: 33 or 5,000 returned."""
    h = ex("hostile")
    many = [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(h["count"]["raw_count"])]
    got = stages_of(_from_raw(many))
    assert got == h["count"]["stages"] and len(got) == h["count"]["len"] == EX["stages_max"]
    assert stages_of(_loaded(tmp_path, many)) == h["count"]["stages"]
    got33 = stages_of(_from_raw(many[:EX["stages_max"] + 1]))
    assert len(got33) == h["thirty_three"]["len"]
    assert got33[-1]["id"] == h["thirty_three"]["last_id"]


def test_tc_6312_stage_names_are_cleaned(tmp_path):
    """TC-6312 (LLR-5702.6, `hostile.names`, `hostile.controls`): 100,000 `a` → 80; blank,
    `null`, `7` → `Untitled`; whitespace runs collapsed; the 150-character `word ` run →
    its trimmed 80-character cut; control bytes removed → `Diseño rapido` — 7/7. NC: the
    control bytes kept or a cut at 81 / 100,000."""
    names = ex("hostile", "names")
    entries = [{"id": f"n{i}", "name": c["raw"]} for i, c in enumerate(names)]
    want = [c["name"] for c in names]
    assert [s["name"] for s in stages_of(_from_raw(entries))] == want
    assert [s["name"] for s in stages_of(_loaded(tmp_path, entries))] == want
    assert all(len(n) <= EX["stage_name_max"] for n in want)
    controls = ex("hostile", "controls")
    assert stages_of(_from_raw([controls["raw"]])) == [controls["stage"]]
    assert stages_of(_loaded(tmp_path, [controls["raw"]], "ctl.json")) == [controls["stage"]]


def test_tc_6313_stage_dates_read_canonical_or_null(tmp_path):
    """TC-6313 (LLR-5702.7, `hostile.dates`): ISO, ISO with a control byte, `20261201`
    and `2026-W49-2` → `2026-12-01`; `2026-1-5`, `2026-02-30`, `7`, `null`, `""` → `null`
    — 9/9, as a start and as an end. NC: the stored spelling kept or the raw text."""
    for i, case in enumerate(ex("hostile", "dates")):
        as_start = {"id": f"d{i}", "name": "D", "start": case["raw"]}
        as_end = {"id": f"e{i}", "name": "E", "end": case["raw"]}
        got = stages_of(_from_raw([as_start, as_end]))
        assert [got[0]["start"], got[1]["end"]] == [case["date"], case["date"]], repr(case["raw"])
    raw = [{"id": f"d{i}", "name": "D", "start": c["raw"]} for i, c in enumerate(ex("hostile", "dates"))]
    assert [s["start"] for s in stages_of(_loaded(tmp_path, raw))] == \
        [c["date"] for c in ex("hostile", "dates")]


def test_tc_6314_an_end_before_the_start_reads_null(tmp_path):
    """TC-6314 (LLR-5702.8, `hostile.end_before_start`): the reversed pair keeps the start
    and reads the end `null`; the same day keeps both; an end alone keeps the end. NC:
    keeping the reversed end or dropping the stage."""
    h = ex("hostile", "end_before_start")
    assert stages_of(_from_raw([h["before"]])) == [h["stage"]]
    assert stages_of(_from_raw([h["same_day"]])) == [h["same_day"]]
    end_only = {k: v for k, v in h["end_only"].items() if v is not None}
    assert stages_of(_from_raw([end_only])) == [h["end_only"]]
    assert stages_of(_loaded(tmp_path, [h["before"]])) == [h["stage"]]


def test_tc_6315_an_unknown_state_reads_planned(tmp_path):
    """TC-6315 (LLR-5702.9, `hostile.states`): the three names keep themselves;
    `PLANNED`, `blocked`, `""`, `7`, `null`, `" done "` read `planned` — 9/9. NC: an
    unknown state kept or case/space folded."""
    cases = ex("hostile", "states")
    entries = [{"id": f"st{i}", "name": "S", "state": c["raw"]} for i, c in enumerate(cases)]
    want = [c["state"] for c in cases]
    assert [s["state"] for s in stages_of(_from_raw(entries))] == want
    assert [s["state"] for s in stages_of(_loaded(tmp_path, entries))] == want
    assert set(want) <= set(EX["stage_states"])


# =========================================================================== #
# LLR-5703.1..3 — a task's stage (TC-6316..TC-6318)
# =========================================================================== #
def test_tc_6316_a_task_stage_is_read_totally():
    """TC-6316 (LLR-5703.1): no stage, four non-tasks, a valid id, the legacy seat only
    when the attribute is absent — 5/5. NC: the legacy extra read while the field is
    present and `None` returns `s1`."""
    assert _task_stage(None, Task(title="A")) == ex("task_stage", "no_stage")
    assert [_task_stage(None, t) for t in (None, 7, "s1", {})] == ex("task_stage", "non_task")
    assert _task_stage(_portal(), Task(title="A", stage="s1")) == ex("task_stage", "valid")
    assert _task_stage(None, _Legacy({"stage": "s1"})) == \
        ex("task_stage", "legacy_extra", "no_attribute")
    assert _task_stage(None, Task(title="A", extra={"stage": "s1"})) == \
        ex("task_stage", "legacy_extra", "none_attribute")


def test_tc_6317_a_stored_task_stage_is_cleaned_as_a_stage_id(tmp_path):
    """TC-6317 (LLR-5703.2, `task_stage.cleaned`, `task_stage.hostile`): controls removed
    and trimmed; not a string, blank, an inner space or 65 characters → `None`; `s01` and
    64 characters kept — 10/10, read from a stored record and from the field. NC: the
    control byte kept, an inner space or 65 characters accepted."""
    cleaned = Task.from_dict({"id": "t0", "title": "A", "stage": " s1\x07 "})
    assert _task_stage(None, cleaned) == ex("task_stage", "cleaned")
    for case in ex("task_stage", "hostile"):
        stored = Task.from_dict({"id": "t1", "title": "A", "stage": case["raw"]})
        assert _task_stage(None, stored) == case["id"], repr(case["raw"])
        assert stored.stage == case["id"], repr(case["raw"])
        assert _task_stage(None, Task(title="A", stage=case["raw"])) == case["id"], repr(case["raw"])
    assert len(ex("task_stage", "hostile")[5]["raw"]) == ex("task_stage", "stage_id_max")
    raw = [{**task(f"t{i}", "A", None), "stage": c["raw"]}
           for i, c in enumerate(ex("task_stage", "hostile"))]
    board = Board.load(write_board(tmp_path / "b.json", [], raw))
    assert [_task_stage(None, t) for t in board.tasks] == [c["id"] for c in ex("task_stage", "hostile")]


def test_tc_6318_an_unknown_stage_id_reads_none_and_the_file_keeps_it(tmp_path):
    """TC-6318 (LLR-5703.3, `task_stage.unknown`): `ghost` reads `None` against the
    project and `ghost` without it; a board holding `"stage": "ghost"` loads, reads
    `None` and saves byte-identical. NC: the stored id returned regardless."""
    u = ex("task_stage", "unknown")
    assert _task_stage(_portal(), Task(title="G", stage=u["stored_id"])) == u["with_project"]
    assert _task_stage(None, Task(title="G", stage=u["stored_id"])) == u["without_project"]
    path = portal_board(tmp_path / "b.json", tasks=[task("t1", "G", "p1", stage=u["stored_id"])])
    first = Board.load(path)
    assert _task_stage(first.project_by_id("p1"), first.task_by_id("t1")) == u["with_project"]
    first.save()
    canonical = path.read_bytes()
    assert record(path, "t1", "tasks")["stage"] == u["stored_id"]       # never dropped on load
    again = Board.load(path)
    assert _task_stage(again.project_by_id("p1"), again.task_by_id("t1")) == u["with_project"]
    again.save()
    assert path.read_bytes() == canonical


# =========================================================================== #
# models.apply_project_stages at layer 0 (TC-6330, TC-6511: the form's apply seam)
# =========================================================================== #
def test_tc_6330_layer0_apply_project_stages_clears_only_this_projects_orphans(tmp_path):
    """TC-6330 at layer 0 (LLR-5706.2, `form.orphan`): applying `s1`, `s3` clears `t1`
    (`s2`) and `t3` (`s9`), keeps `t2` (`s3`) and `t4` (none), and leaves a task of
    another project staged `s2` alone. NC: the removed id stays on its tasks."""
    apply = need("taskboard.models", "apply_project_stages")
    other = project("p2", "Other", [{"id": "s2", "name": "Ajena"}])
    tasks = [task(r["task"], r["task"], "p1", stage=r["stage"]) for r in ex("form", "orphan", "before")]
    path = portal_board(tmp_path / "b.json", extra_projects=[other],
                        tasks=tasks + [task("t5", "Ajena", "p2", stage="s2")])
    board = Board.load(path)
    p1 = board.project_by_id("p1")
    keep = [s for s in PORTAL if s["id"] in ex("form", "orphan", "saved_stage_ids")]
    apply(board, p1, json.loads(json.dumps(keep)))
    assert stages_of(p1) == keep
    ids = [r["task"] for r in ex("form", "orphan", "before")]
    assert [{"task": i, "stage": _task_stage(None, board.task_by_id(i))} for i in ids] == \
        ex("form", "orphan", "after")
    assert _task_stage(None, board.task_by_id("t5")) == "s2"


def test_tc_6511_layer0_an_empty_list_clears_every_stage_of_the_project(tmp_path):
    """TC-6511 at layer 0 (LLR-5706.6, `form.clear_all`): `[]` → no stage, every task of
    the project unstaged, no `"stages"` key on disk. NC: an empty list ignored."""
    apply = need("taskboard.models", "apply_project_stages")
    path = portal_board(tmp_path / "b.json")
    board = Board.load(path)
    p1 = board.project_by_id("p1")
    apply(board, p1, ex("form", "clear_all", "payload")["stages"])
    assert stages_of(p1) == []
    ids = [r["task"] for r in ex("form", "orphan", "before")]
    assert [{"task": i, "stage": _task_stage(None, board.task_by_id(i))} for i in ids] == \
        ex("form", "clear_all", "after")
    board.save()
    rec = record(path, "p1")
    assert {k: rec[k] for k in rec if k == "stages"} == ex("form", "clear_all", "stored_project")
    assert re.search(r'"stage"\s*:', path.read_text(encoding="utf-8")) is None
