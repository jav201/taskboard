"""incP1 — `Stage.solo` stored and kept: the model field, the stored key, the hostile values, the
board file and a teammate's `team.json`, and the project form's save.

Batch 2026-12-18-batch-01 · US-5806 · HLR-5828 · LLR-5828.1-.5 · AT-5828 · TC-6758..TC-6762.

Why it matters: a solo stage is the owner's "this never overlaps another" mark. If the loader drops
the key, the next save erases it and two QAs overlap again without a word; if `"true"` or `1` read
as solo, a hand edit invents a slot; if a board with no solo stage gains `"solo": false` keys, every
board's bytes change on the next save; and if renaming a stage in the project form loses the mark,
the owner's own edit undoes his plan.

Every expected record, key order and value is read from `incP1/examples/examples.json`
(`solo_model`, `records`). The shipped tree HAS `models.Stage` and the stage loader, so these tests
run on base and fail there on their assertions: the loader drops `solo`, `Stage` has six fields,
the form's save forgets the mark. AT-5828 also needs `taskboard.plan`, reached inside its body.
The two pilots drive the real `TaskboardApp` (`P` → `e` → rename → `alt+s`) over a board under
`tmp_path`, with the clipboard seams recorded (`stages_fixture.no_clipboard`).
"""
from __future__ import annotations

import copy
import dataclasses
import json
from pathlib import Path

import stages_fixture as sf
from plan_fixture import EX, PHASE, PLAN_PROJECT, owner_schedule, plan
from stages_fixture import frozen, no_clipboard  # noqa: F401  (fixtures)
from taskboard import models
from taskboard.models import Board, Project
from taskboard.team_sync import TEAM_FILENAME, TeamState

SM = EX["solo_model"]
RAW_SOLO = SM["stored_with_solo"]          # the stored solo stage, as the loader returns it


def _stages_of(project) -> list:
    return list(models.project_stages(project))


def _solo_of(project) -> list:
    """Each stage's `solo` as the reader gives it (AttributeError on a `Stage` without it)."""
    return [s.solo for s in _stages_of(project)]


def _without(rec: dict, key: str) -> dict:
    return {k: v for k, v in rec.items() if k != key}


def _board_file(tmp_path, stages, pid="p1", name="App"):
    """A raw board file holding one project `pid` with `stages` (what a hand edit or another
    taskboard left)."""
    return sf.write_board(tmp_path / "board.json", [sf.project(pid, name, stages)])


# =========================================================================== #
# AT-5828
# =========================================================================== #
async def test_at_5828_solo_survives_save_and_the_form(frozen, tmp_path):  # noqa: F811
    """AT-5828 (HLR-5828, LLR-5828.1-.5): the records `plan_records` builds for the owner's
    mar 26 plan, written onto the stageless `p-globex` of a board under `tmp_path`, saved, loaded
    and saved again → `QA` stays solo, only `QA` stores `"solo": true`, the bytes are stable; then
    the project form (`P` → `e` → rename `QA` → `alt+s`) keeps it solo. NC: the shipped loader
    drops the key on the first save."""
    stages, _tasks = plan("plan_records")(owner_schedule(EX["grammar"]["owner_by_mar26"]["text"]),
                                          PLAN_PROJECT, PHASE)
    solo_names = [s["name"] for s in EX["records"]["stages"] if s.get("solo") is True]
    assert solo_names == ["QA"]
    path = sf.canonical(sf.write_board(tmp_path / "board.json",
                                       [sf.project(PLAN_PROJECT, "Portal Globex")]))
    b = Board.load(path)
    b.project_by_id(PLAN_PROJECT).stages = list(copy.deepcopy(stages))
    b.save()
    again = Board.load(path)
    read_back = {s.name: s.solo for s in _stages_of(again.project_by_id(PLAN_PROJECT))}
    assert [n for n, solo in read_back.items() if solo] == solo_names
    before = path.read_bytes()
    again.save()
    assert path.read_bytes() == before
    saved = sf.record(path, PLAN_PROJECT)["stages"]
    assert [s["name"] for s in saved if s.get("solo") is True] == solo_names
    assert [list(s) for s in saved] == EX["records"]["stage_keys"]

    qa_index = [s["name"] for s in saved].index("QA")
    qa_id = saved[qa_index]["id"]
    renamed = SM["form_keep"]["payload"][0]["name"]
    app = sf.make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await sf.boot(pilot)
        screen = await sf.open_edit(pilot, PLAN_PROJECT)
        await sf.highlight(pilot, screen, qa_index)
        await sf.fill(pilot, screen, "f-stage-name", renamed)
        await sf.save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    kept = {s["id"]: s for s in sf.record(path, PLAN_PROJECT)["stages"]}
    assert kept[qa_id]["name"] == renamed and kept[qa_id].get("solo") is True
    assert [s["id"] for s in kept.values() if s.get("solo") is True] == [qa_id]


# =========================================================================== #
# LLR-5828.1 — the field (TC-6758)
# =========================================================================== #
def test_tc_6758_stage_fields_end_with_solo():
    """TC-6758 (LLR-5828.1, `solo_model.stage_fields`): `Stage`'s fields are `id`, `name`,
    `start`, `end`, `state`, `closed`, `solo` — `solo` appended seventh. NC: `solo` before
    `closed`."""
    assert [f.name for f in dataclasses.fields(models.Stage)] == SM["stage_fields"]
    assert next(f for f in dataclasses.fields(models.Stage) if f.name == "solo").default is False


def test_tc_6758_a_positional_stage_is_not_solo():
    """TC-6758 (LLR-5828.1, `solo_model.positional`): the shipped six-argument positional call
    keeps `closed` `2026-12-02` and reads `solo` False. NC: the call reads `solo` `2026-12-02`."""
    want = SM["positional"]
    args = [want[k] for k in SM["stage_fields_shipped"]]
    assert dataclasses.asdict(models.Stage(*args)) == want


# =========================================================================== #
# LLR-5828.2 — written only when true (TC-6759)
# =========================================================================== #
def test_tc_6759_solo_written_only_when_true():
    """TC-6759 (LLR-5828.2, `solo_model.stored_with_solo_keys`, `stored_without_solo_keys`): a
    solo stage's record ends `closed`, `solo`; a stage that is not solo has no `solo` key. NC:
    `"solo": false` always written."""
    assert list(models.normalise_stage_entry(RAW_SOLO)) == SM["stored_with_solo_keys"]
    assert models.normalise_stage_entry(RAW_SOLO) == RAW_SOLO
    plain = _without(RAW_SOLO, "solo")
    assert list(models.normalise_stage_entry(plain)) == SM["stored_without_solo_keys"]
    assert list(models.normalise_stage_entry(dict(plain, solo=False))) == \
        SM["stored_without_solo_keys"]


def test_tc_6759_a_board_with_no_solo_keeps_its_bytes(tmp_path):
    """TC-6759 (LLR-5828.2, `solo_model.no_solo_bytes_kept_shipped`): a board whose stages are
    not solo reads each stage not solo, and loaded and saved twice keeps its bytes, each stage
    stored with the six shipped keys. NC: `"solo": false` written (the keys and bytes change)."""
    path = sf.canonical(_board_file(tmp_path, [_without(RAW_SOLO, "solo")]))
    before = path.read_bytes()
    loaded = Board.load(path)
    assert _solo_of(loaded.project_by_id("p1")) == [False]
    loaded.save()
    Board.load(path).save()
    assert (path.read_bytes() == before) is SM["no_solo_bytes_kept_shipped"]
    assert [list(s) for s in sf.record(path, "p1")["stages"]] == [SM["no_solo_saved_stage_keys"]]


# =========================================================================== #
# LLR-5828.3 — only the JSON `true` (TC-6760)
# =========================================================================== #
def test_tc_6760_only_json_true_is_solo():
    """TC-6760 (LLR-5828.3, `solo_model.hostile`): stored `true` → solo; `"true"`, `1`, `1.0`,
    `"yes"`, `null`, `[]`, `{}`, `false`, `[true]` → not solo, with no `solo` key written. NC:
    truthiness (`"true"` solo)."""
    assert len(SM["hostile"]) == 10
    for row in SM["hostile"]:
        rec = models.normalise_stage_entry(dict(RAW_SOLO, solo=row["value"]))
        assert (rec.get("solo") is True) == row["solo"], row
        assert ("solo" in rec) == row["solo"], row
        p = Project.from_dict({"id": "p1", "name": "App", "stages": [dict(RAW_SOLO,
                                                                          solo=row["value"])]})
        assert _solo_of(p) == [row["solo"]], row


# =========================================================================== #
# LLR-5828.4 — the board file and team.json (TC-6761)
# =========================================================================== #
def test_tc_6761_a_solo_stage_survives_load_and_save(tmp_path):
    """TC-6761 (LLR-5828.4, `solo_model.proposed_round_trip_stage`): a board file holding a stage
    stored `"solo": true`, loaded and saved → the same record, `solo` kept; it reads solo. NC:
    the shipped loader → `shipped_round_trip_stage` (no `solo`)."""
    path = _board_file(tmp_path, [RAW_SOLO])
    board = Board.load(path)
    board.save()
    assert sf.record(path, "p1")["stages"] == [SM["proposed_round_trip_stage"]]
    assert sf.record(path, "p1")["stages"] != [SM["shipped_round_trip_stage"]]
    assert _solo_of(Board.load(path).project_by_id("p1")) == [True]


def test_tc_6761_a_synced_new_project_keeps_solo(tmp_path):
    """TC-6761 (LLR-5828.4, `solo_model.stored_with_solo`): a teammate's `team.json` project new
    to the board, holding the solo stage, applied by `TeamState.apply_config_to_board` (through
    the shipped `Project.from_dict`) reads solo and is saved with `"solo": true`."""
    shared = tmp_path / "shared"
    shared.mkdir()
    (shared / TEAM_FILENAME).write_text(json.dumps({
        "version": 2, "phases": ["Backlog", "Doing", "Review", "Done"],
        "roster": [{"id": "jav", "name": "Jav"}],
        "projects": [{"id": "p1", "name": "Shared", "stages": [RAW_SOLO]}]}), encoding="utf-8")
    state = TeamState(shared, user_id="jav")
    assert state.load_config() is True
    path = sf.write_board(tmp_path / "b.json", [])
    board = Board.load(path)
    state.apply_config_to_board(board)
    assert _solo_of(board.project_by_id("p1")) == [True]
    board.save()
    assert sf.record(path, "p1")["stages"] == [SM["stored_with_solo"]]


# =========================================================================== #
# LLR-5828.5 — the project form's save (TC-6762)
# =========================================================================== #
def _form_project():
    return Project.from_dict({"id": "p1", "name": "App",
                              "stages": copy.deepcopy(SM["form_keep"]["stored"])})


def test_tc_6762_the_form_save_keeps_solo_by_id():
    """TC-6762 (LLR-5828.5, `solo_model.form_keep`): the form's payload (no `solo` keys) over the
    stored stages → `s1` renamed `QA final` stays solo, the new `a1b2c3d4` is not
    (`form_keep.result`). NC: the payload normalised alone (the shipped save; `s1` loses
    `solo`)."""
    proj = _form_project()
    board = Board([proj], [], Path("in-memory.json"))
    models.apply_project_stages(board, proj, copy.deepcopy(SM["form_keep"]["payload"]))
    assert proj.stages == SM["form_keep"]["result"]
    assert _solo_of(proj) == [s.get("solo") is True for s in SM["form_keep"]["result"]]


def test_tc_6762_an_explicit_payload_solo_is_read():
    """TC-6762 (LLR-5828.5, `solo_model.form_keep.explicit_false`): a payload `s1` carrying
    `"solo": false` is read by the solo rule → not solo, no key."""
    proj = _form_project()
    board = Board([proj], [], Path("in-memory.json"))
    payload = [dict(SM["form_keep"]["payload"][0], solo=False)]
    models.apply_project_stages(board, proj, payload)
    assert proj.stages == SM["form_keep"]["explicit_false"]
    assert _solo_of(proj) == [False]


async def test_tc_6762_the_project_form_rename_keeps_solo_pilot(frozen, tmp_path):  # noqa: F811
    """TC-6762 (LLR-5828.5, `solo_model.form_keep`): piloted — `P` → `e` on `p1`, `s1` renamed
    `QA final`, `s2` deleted (`alt+x`), a new stage `Nueva` added (`alt+n`), `alt+s` → the file's
    `s1` is `form_keep.result[0]` (still solo) and the new stage stores no `solo`. NC: the
    shipped save (`s1` loses `solo`)."""
    stored, payload, result = (SM["form_keep"][k] for k in ("stored", "payload", "result"))
    path = sf.canonical(_board_file(tmp_path, stored))
    app = sf.make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await sf.boot(pilot)
        screen = await sf.open_edit(pilot, "p1")
        await sf.highlight(pilot, screen, 0)
        await sf.fill(pilot, screen, "f-stage-name", payload[0]["name"])
        await sf.highlight(pilot, screen, 1)
        await sf.post_key(pilot, "alt+x", "x")
        await sf.add_stage(pilot, payload[1]["name"])
        await sf.save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    saved = sf.record(path, "p1")["stages"]
    assert saved[0] == result[0]
    assert len(saved) == len(result)
    assert _without(saved[1], "id") == _without(result[1], "id")
    assert "solo" not in saved[1]
