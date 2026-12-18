"""incG1 — saving the project form's stages, the R-E5-1 rollback and the scope guards.

Batch 2026-12-17-batch-03 · US-5701 · HLR-5701, HLR-5703, HLR-5706, HLR-5707, HLR-5709 ·
LLR-5706.1-.6, LLR-5707.1-.2, LLR-5709.1-.2 · AT-5701, AT-5703, AT-5706, AT-5707, AT-5709 ·
TC-6329..TC-6334, TC-6338, TC-6339, TC-6501, TC-6511.

Why it matters: a save is where a stage edit becomes the plan. A rename that minted a
new id would strip the stage off every task in it; a deleted stage left on its tasks
would point at nothing; a cancel that leaked the draft, or a failed write (a read-only
OneDrive folder) that left half the edit in memory, would show a plan that is not on
disk. And incG1 draws nothing: every view must render the same with or without stages.

Every AT and TC drives the real `TaskboardApp` with real keys (`alt+n` as the terminal
sends it) over boards under `tmp_path`; the form's result is observed at the two
product callbacks (`TaskboardApp._on_project_added`, `ProjectPicker._on_edited`)
through pass-through spies. TODAY is the examples' Thursday; every expected payload,
id pattern, closed day, orphan row and notice is read from `examples.json`. The stage
editor does not exist on the base tree, so every test fails RED there.
"""
from __future__ import annotations

import copy
import dataclasses
import importlib
import json
import re

import pytest
from textual.widgets import Button, OptionList, Select

from stages_fixture import (EX, KEYS, PORTAL, TODAY, add_stage, boot, canonical, ex,  # noqa: F401
                            file_task_stages, fill, folder_snapshot, frozen, highlight,
                            make_app, need, no_clipboard, open_edit, open_new, plain,
                            portal_board, post_key, project, record, record_named, rows, save,
                            set_state, settle, stage_list, stages_of, task, task_stages,
                            undo_ids, warnings_with, write_board, write_registry)
from taskboard import modals
from taskboard.boards import Registry
from taskboard.models import Board, Task
from taskboard.team_sync import TEAM_FILENAME, TeamState
from taskboard.views import render_present, render_view

ORPHAN = ex("form", "orphan")
TASK_IDS = [r["task"] for r in ORPHAN["before"]]
NEW_ID = re.compile(EX["new_id"]["pattern"])
STAGE_IDS = ("f-stages-label", "f-stages", "f-stage-name", "f-stage-start", "f-stage-end",
             "f-stage-state")


@pytest.fixture
def results(monkeypatch):
    """Pass-through spies on the two callbacks the form's result reaches."""
    seen: dict[str, list] = {"added": [], "edited": []}
    app_mod = importlib.import_module("taskboard.app")
    added = app_mod.TaskboardApp._on_project_added
    edited = modals.ProjectPicker._on_edited

    def on_added(self, data):
        seen["added"].append(copy.deepcopy(data))
        return added(self, data)

    def on_edited(self, proj, data):
        seen["edited"].append(copy.deepcopy(data))
        return edited(self, proj, data)

    monkeypatch.setattr(app_mod.TaskboardApp, "_on_project_added", on_added)
    monkeypatch.setattr(modals.ProjectPicker, "_on_edited", on_edited)
    return seen


@pytest.fixture
def failing_save(monkeypatch):
    """`Board.save` raising the read-only folder's `PermissionError` while `on` is set."""
    state = {"on": False}
    shipped = Board.save

    def save_(self):
        if state["on"]:
            raise PermissionError(13, "Permission denied")
        return shipped(self)

    monkeypatch.setattr(Board, "save", save_)
    return state


def _without_stages(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "stages"}


def _new_closed(stage: dict):
    """LLR-5706.5 for a NEW draft: `new_done` when saved done, else the record's own."""
    return ex("stage_closed", "editor", "new_done") if stage["state"] == "done" else stage["closed"]


# =========================================================================== #
# LLR-5706.1 — a new project's stages (TC-6329)
# =========================================================================== #
async def test_tc_6329_a_new_project_saves_its_stages(frozen, tmp_path, results):
    """TC-6329 (LLR-5706.1, `form.saved_payload`, `form.empty_payload`): `p` with two
    stages typed as `saved_payload`'s → the file's project holds them in order with
    fresh 8-hex ids and `closed` per LLR-5706.5; a new project with no stages sends
    `"stages": []` and its record holds no `"stages"` key; the undo stack unchanged —
    3/3. NC: `stages` dropped from the result, or `"stages": []` written to the file."""
    payload = ex("form", "saved_payload")["stages"]
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        undo = undo_ids(app)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "App móvil")
        for s in payload:
            await add_stage(pilot, s["name"], s["start"] or "", s["end"] or "", s["state"])
        await save(pilot)
        assert type(app.screen).__name__ != "ProjectModal"
        assert len(results["added"][-1]["stages"]) == len(payload)
        saved = record_named(path, "App móvil")["stages"]
        assert [list(s) for s in saved] == [KEYS] * len(payload)
        assert [{k: s[k] for k in ("name", "start", "end", "state")} for s in saved] == \
            [{k: s[k] for k in ("name", "start", "end", "state")} for s in payload]
        assert [s["closed"] for s in saved] == [_new_closed(s) for s in payload]
        assert all(NEW_ID.fullmatch(s["id"]) for s in saved), saved
        assert len({s["id"] for s in saved}) == len(saved)
        assert undo_ids(app) == undo
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "Plain")
        await save(pilot)
        assert results["added"][-1]["stages"] == ex("form", "empty_payload")["stages"]
        plain_rec = record_named(path, "Plain")
        assert {k: plain_rec[k] for k in plain_rec if k == "stages"} == \
            ex("stored_shape", "without_stages")
        assert undo_ids(app) == undo


# =========================================================================== #
# LLR-5706.2 — an edit replaces the stages and clears orphans (TC-6330)
# =========================================================================== #
async def test_tc_6330_an_edit_saves_the_stages_and_clears_orphaned_tasks(frozen, tmp_path,
                                                                         results):
    """TC-6330 (LLR-5706.2, `form.orphan`): `s1` renamed and `s2` deleted on the
    three-stage project → the file holds `s1` (same id, its `closed`) and `s3`; `t1`
    (`s2`) and `t3` (`s9`) lose their stage, `t2` keeps `s3`, `t4` stays none, in memory
    and on disk; every other project field unchanged; the undo stack unchanged — 3/3.
    NC: the removed id left on its tasks, or a new id minted on rename."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    renamed = PORTAL[0]["name"] + " 2"
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        undo = undo_ids(app)
        before = _without_stages(record(path, "p1"))
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 0)
        await fill(pilot, screen, "f-stage-name", renamed)
        await highlight(pilot, screen, 1)
        await post_key(pilot, "alt+x", "x")
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
        assert len(results["edited"][-1]["stages"]) == len(ORPHAN["saved_stage_ids"])
        saved = record(path, "p1")["stages"]
        assert [s["id"] for s in saved] == ORPHAN["saved_stage_ids"]
        assert saved[0] == {**PORTAL[0], "name": renamed}
        assert saved[1] == PORTAL[2]
        assert task_stages(app, TASK_IDS) == ORPHAN["after"]
        assert file_task_stages(path, TASK_IDS) == ORPHAN["after"]
        assert _without_stages(record(path, "p1")) == before
        assert undo_ids(app) == undo


# =========================================================================== #
# LLR-5706.3 — cancel discards the draft (TC-6331)
# =========================================================================== #
async def _edit_everything(pilot, screen):
    await post_key(pilot, "alt+n", "n")
    await fill(pilot, screen, "f-stage-name", "Nueva")
    await highlight(pilot, screen, 0)
    await fill(pilot, screen, "f-stage-name", "Otra")
    await highlight(pilot, screen, 1)
    await post_key(pilot, "alt+x", "x")
    assert rows(screen) == ["Otra", PORTAL[2]["name"], "Nueva"]


async def test_tc_6331_cancel_discards_every_stage_edit(frozen, tmp_path):
    """TC-6331 (LLR-5706.3): add, rename and delete then `escape` → the file's bytes, the
    project's stages, the tasks' stages and the undo stack unchanged; the same with the
    Cancel button; a new project typed with a stage and cancelled adds no project — 3/3.
    NC: the draft applied on cancel."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before, undo = path.read_bytes(), undo_ids(app)
        count = len(app.board.projects)

        def unchanged():
            assert path.read_bytes() == before
            assert stages_of(app.board.project_by_id("p1")) == PORTAL
            assert task_stages(app, TASK_IDS) == ORPHAN["before"]
            assert undo_ids(app) == undo

        screen = await open_edit(pilot, "p1")
        await _edit_everything(pilot, screen)
        await pilot.press("escape")
        await settle(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
        unchanged()
        screen = await open_edit(pilot, "p1")
        assert rows(screen) == ex("form", "prefill", "rows")
        await _edit_everything(pilot, screen)
        screen.query_one("#cancel", Button).press()
        await settle(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
        unchanged()
        await pilot.press("escape")
        await settle(pilot)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "Nuevo")
        await add_stage(pilot, "X")
        await pilot.press("escape")
        await settle(pilot)
        assert len(app.board.projects) == count
        unchanged()


# =========================================================================== #
# LLR-5706.4 — ids kept across a rename, fresh for new drafts (TC-6332)
# =========================================================================== #
async def test_tc_6332_existing_ids_are_kept_and_new_ones_minted(frozen, tmp_path):
    """TC-6332 (LLR-5706.4, `new_id`, `stage_id_max`): `s2` renamed `Diseño 2` keeps `s2`
    and `t1` keeps it; two new drafts get two different 8-hex ids, none of `s1`/`s2`/
    `s3`; a stored 64-character id is kept on save — 4/4. NC: a new id on every save, or
    an existing id reused."""
    max_id = ex("hostile", "bad_ids")[5]
    path = canonical(portal_board(tmp_path / "board.json", extra_projects=[
        project("p2", "Max", [{"id": max_id["raw_id"], "name": max_id["stage"]["name"]}])]))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 1)
        await fill(pilot, screen, "f-stage-name", PORTAL[1]["name"] + " 2")
        await add_stage(pilot, "Nueva A")
        await add_stage(pilot, "Nueva B")
        await save(pilot)
        saved = record(path, "p1")["stages"]
        assert [s["id"] for s in saved[:3]] == [s["id"] for s in PORTAL]
        assert saved[1]["name"] == PORTAL[1]["name"] + " 2"
        assert task_stages(app, ["t1"]) == [ORPHAN["before"][0]]
        new = [s["id"] for s in saved[3:]]
        assert len(new) == 2 and len(set(new)) == 2
        assert all(NEW_ID.fullmatch(i) and len(i) == EX["new_id"]["length"] for i in new), new
        assert not set(new) & {s["id"] for s in PORTAL}
        screen = await open_edit(pilot, "p2")
        await save(pilot)
    assert [s["id"] for s in record(path, "p2")["stages"]] == [max_id["stage"]["id"]]
    assert len(max_id["stage"]["id"]) == EX["stage_id_max"]


# =========================================================================== #
# LLR-5706.5 — the closed day (TC-6501)
# =========================================================================== #
async def test_tc_6501_closed_is_stamped_kept_and_cleared(frozen, tmp_path, results):
    """TC-6501 (LLR-5706.5, `stage_closed.editor`): a stage set done gets TODAY; one set
    from done to active loses it; one staying done keeps its stored day; a new draft
    saved done gets TODAY; a new planned one none — 5/5. NC: `closed` kept after leaving
    done, or a new day stamped on a stage already done."""
    e = ex("stage_closed", "editor")
    stored = e["stays_done"]
    path = canonical(write_board(tmp_path / "board.json", [project("pc", "Cierres", [
        {"id": "a", "name": "A", "state": "active"},
        {"id": "b", "name": "B", "state": "done", "closed": stored},
        {"id": "c", "name": "C", "state": "done", "closed": stored}])]))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "pc")
        await highlight(pilot, screen, 0)
        await set_state(pilot, screen, "done")
        await highlight(pilot, screen, 1)
        await set_state(pilot, screen, "active")
        await add_stage(pilot, "D", state="done")
        await add_stage(pilot, "E")
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    want = [e["becomes_done"], e["leaves_done"], e["stays_done"], e["new_done"], e["new_planned"]]
    assert [s["closed"] for s in results["edited"][-1]["stages"]] == want     # the form's result
    saved = record(path, "pc")["stages"]
    assert [s["state"] for s in saved] == ["done", "active", "done", "done", "planned"]
    assert [s["closed"] for s in saved] == want                               # and the file
    assert e["becomes_done"] == TODAY.isoformat()


# =========================================================================== #
# LLR-5706.6 — clearing every stage (TC-6511)
# =========================================================================== #
async def test_tc_6511_clearing_every_stage_sends_an_empty_list(frozen, tmp_path, results):
    """TC-6511 (LLR-5706.6, `form.clear_all`): every draft deleted, `alt+s` → the result
    carries `"stages": []`, `project_stages` is `()`, the record holds no `"stages"` key,
    every task of the project reads none, the undo stack unchanged — 4/4. NC: the key
    omitted and applied only when present, so the stages and `t2`'s `s3` stay."""
    clear = ex("form", "clear_all")
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        undo = undo_ids(app)
        screen = await open_edit(pilot, "p1")
        for _ in PORTAL:
            await post_key(pilot, "alt+x", "x")
        assert rows(screen) == []
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
        assert "stages" in results["edited"][-1]
        assert results["edited"][-1]["stages"] == clear["payload"]["stages"]
        assert stages_of(app.board.project_by_id("p1")) == []
        rec = record(path, "p1")
        assert {k: rec[k] for k in rec if k == "stages"} == clear["stored_project"]
        assert task_stages(app, TASK_IDS) == clear["after"]
        assert file_task_stages(path, TASK_IDS) == clear["after"]
        assert undo_ids(app) == undo


# =========================================================================== #
# LLR-5707.1 / .2 — a failed save rolls back (TC-6333, TC-6334)
# =========================================================================== #
async def test_tc_6333_a_failed_new_project_save_rolls_back(frozen, tmp_path, failing_save):
    """TC-6333 (LLR-5707.1, `messages.save_failed`): `p`, `App móvil`, one stage, `alt+s`
    with `Board.save` raising `PermissionError(13, …)` → no `App móvil` in the board, the
    file and the undo stack unchanged, one plain warning `save_failed` titled `Project`,
    no traceback. NC: the project left appended."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before, undo = path.read_bytes(), undo_ids(app)
        names = [p.name for p in app.board.projects]
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "App móvil")
        await add_stage(pilot, PORTAL[1]["name"])
        failing_save["on"] = True
        await save(pilot)
        failing_save["on"] = False
        assert [p.name for p in app.board.projects] == names
        assert path.read_bytes() == before and undo_ids(app) == undo
        hits = warnings_with(app, ex("messages", "save_failed"))
        assert len(hits) == 1 and hits[0].title == "Project"
        assert app.is_running


async def test_tc_6334_a_failed_edit_save_rolls_back(frozen, tmp_path, failing_save):
    """TC-6334 (LLR-5707.2): `P` → `e`, the project renamed, `s1` renamed, `s2` deleted,
    Linked dates and Team changed, `alt+s` with `Board.save` raising → every field of the
    project (its `date_links`/`country` extras and stages included) and every task's
    stage as before (`t1` keeps `s2`), the picker open listing it unchanged, the file
    and the undo stack unchanged, one plain warning `save_failed` titled `Project`, no
    traceback. NC: the applied edit left in memory."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before, undo = path.read_bytes(), undo_ids(app)
        snap = copy.deepcopy(dataclasses.asdict(app.board.project_by_id("p1")))
        screen = await open_edit(pilot, "p1")
        await fill(pilot, screen, "f-name", "Portal 2")
        await highlight(pilot, screen, 0)
        await fill(pilot, screen, "f-stage-name", PORTAL[0]["name"] + " 2")
        await highlight(pilot, screen, 1)
        await post_key(pilot, "alt+x", "x")
        screen.query_one("#f-date-links", Select).value = "flag"
        screen.query_one("#f-team", Select).value = "US"
        await settle(pilot, 2)
        failing_save["on"] = True
        await save(pilot)
        failing_save["on"] = False
        p1 = app.board.project_by_id("p1")
        assert dataclasses.asdict(p1) == snap
        assert stages_of(p1) == PORTAL
        assert task_stages(app, TASK_IDS) == ORPHAN["before"]
        assert type(app.screen).__name__ == "ProjectPicker"
        ol = app.screen.query_one("#proj-list", OptionList)
        line = next(plain(ol.get_option_at_index(i).prompt) for i in range(ol.option_count)
                    if ol.get_option_at_index(i).id == "p1")
        assert line.startswith("Portal  ") and "Portal 2" not in line
        assert path.read_bytes() == before and undo_ids(app) == undo
        hits = warnings_with(app, ex("messages", "save_failed"))
        assert len(hits) == 1 and hits[0].title == "Project"
        assert app.is_running


# =========================================================================== #
# LLR-5709.1 — no view but the gantt draws a stage (TC-6338, R-E5-1)
# =========================================================================== #
def _sig(text):
    return (text.plain, [(s.start, s.end, str(s.style)) for s in text.spans])


def _staged_and_bare(tmp_path):
    tasks = [task(r["task"], f"Task {r['task']}", "p1", stage=r["stage"],
                  start_date="2026-12-07", due_date="2026-12-18") for r in ORPHAN["before"]]
    path = canonical(portal_board(tmp_path / "staged.json", tasks=tasks))
    data = json.loads(path.read_text(encoding="utf-8"))
    for p in data["projects"]:
        p.pop("stages", None)
    for t in data["tasks"]:
        t.pop("stage", None)
    bare = tmp_path / "bare.json"
    bare.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return Board.load(path), Board.load(bare)


def _gantt_by_rule(staged, bare, width, height, tick=0):
    """LLR-5709.1 as amended by R-E5-1 (E5-G1-1): the gantt of the staged board is
    incG3's stage gantt (`views.stage_gantt` on `views._stage_scope`), and the gantt of
    the same board with no stages is the shipped `views.render_gantt`, byte for byte
    (plain and spans). Seams reached lazily."""
    stage_scope = need("taskboard.views", "_stage_scope")
    stage_gantt = need("taskboard.views", "stage_gantt")
    render_gantt = need("taskboard.views", "render_gantt")
    staged_frame = render_view("gantt", staged, False, None, TODAY, width=width,
                               height=height, tick=tick)
    scope = stage_scope(staged, None, False, TODAY)
    assert scope is not None, "the staged board holds a staged project in scope"
    drawn, _rows = stage_gantt(staged, scope, None, TODAY, width, height)
    assert _sig(staged_frame) == _sig(drawn)
    assert staged_frame.plain.startswith("◆ GANTT · STAGES")
    assert stage_scope(bare, None, False, TODAY) is None
    bare_frame = render_view("gantt", bare, False, None, TODAY, width=width, height=height,
                             tick=tick)
    shipped = render_gantt(bare, False, None, TODAY, width, height, tick=tick)
    assert _sig(bare_frame) == _sig(shipped)
    assert "◆ GANTT · STAGES" not in bare_frame.plain
    assert _sig(staged_frame) != _sig(bare_frame)


def test_tc_6338_every_view_renders_the_same_with_and_without_stages(frozen, tmp_path):
    """TC-6338 (LLR-5709.1, amended by R-E5-1): the kanban, agenda and presentation
    frames of the three-stage board with staged tasks equal the frames of the same board
    with every `stages` and `stage` removed; the gantt draws incG3's stage gantt for the
    staged board and the shipped gantt, byte for byte, for the bare one — 4/4 (the staged
    board does hold the stages). NC: a stage name or bar painted on the kanban, agenda or
    presentation, or the bare board's gantt drawn by anything but the shipped
    `render_gantt`."""
    staged, bare = _staged_and_bare(tmp_path)
    assert stages_of(staged.project_by_id("p1")) == PORTAL
    assert need("taskboard.models", "task_stage")(
        staged.project_by_id("p1"), staged.task_by_id("t1")) == ORPHAN["before"][0]["stage"]
    for mode in ("kanban", "agenda"):
        assert _sig(render_view(mode, staged, False, None, TODAY, width=118, height=30, tick=0)) \
            == _sig(render_view(mode, bare, False, None, TODAY, width=118, height=30, tick=0)), mode
    _gantt_by_rule(staged, bare, 118, 30)
    assert _sig(render_present(staged, "p1", None, TODAY, 118, 30)) == \
        _sig(render_present(bare, "p1", None, TODAY, 118, 30))


# =========================================================================== #
# LLR-5709.2 — the box, the grid, and only the open board written (TC-6339)
# =========================================================================== #
def _three_boards(root):
    dev = canonical(portal_board(root / "boards" / "dev" / "dev.json"))
    com = canonical(write_board(root / "boards" / "com" / "com.json",
                                [project("c1", "Comercial", PORTAL)]))
    ops = canonical(write_board(root / "boards" / "ops" / "ops.json", [project("o1", "Ops")]))
    reg = write_registry(root, [("dev", "Desarrollo", "sky", dev), ("com", "Comercial", "lime", com),
                                ("ops", "Operación", "violet", ops)], "dev")
    return dev, (com.parent, ops.parent), Registry.load(reg, dev)


async def test_tc_6339_the_box_the_grid_and_only_the_open_board_written(frozen, tmp_path):
    """TC-6339 (LLR-5709.2, `project_box_width`, `grid_heights`): the box is 62 wide, the
    `.modal-grid` children heights are `grid_heights` and no stage widget sits in the
    grid; with a three-board registry, opening the form writes nothing and saving a
    project with stages changes only the open board's file — the other boards' bytes,
    mtimes and folder entries unchanged — 4/4. NC: a stage widget inside the grid, or
    another board read-written or quarantined."""
    dev, others, registry = _three_boards(tmp_path)
    app = make_app(dev, registry)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        theirs = [folder_snapshot(f) for f in others]
        mine = folder_snapshot(dev.parent)
        screen = await open_edit(pilot, "p1")
        assert screen.query_one("#modal-box").outer_size.width == EX["project_box_width"]
        grid = screen.query_one(".modal-grid")
        assert [w.outer_size.height for w in grid.children] == EX["grid_heights"]
        assert [wid for wid in STAGE_IDS if grid.query(f"#{wid}")] == []
        stage_list(screen)
        await pilot.press("escape")
        await settle(pilot)
        assert folder_snapshot(dev.parent) == mine
        assert [folder_snapshot(f) for f in others] == theirs
        before = dev.read_bytes()
        screen = await open_edit(pilot, "p1")
        await add_stage(pilot, "Nueva")
        await save(pilot)
        assert dev.read_bytes() != before
        assert [s["name"] for s in record(dev, "p1")["stages"]][-1] == "Nueva"
        assert [folder_snapshot(f) for f in others] == theirs


# =========================================================================== #
# AT-5701 — stored shape, round-trip and readers
# =========================================================================== #
async def test_at_5701_stored_shape_round_trip_and_readers(frozen, tmp_path):
    """AT-5701 (HLR-5701): on a board with no stages (its bytes kept by a save), `p`
    creates `App móvil` with two stages (8-hex ids) and `Plain` with none (no key); a task
    with stage `s3` writes `task_with_stage`; the readers return `stored_shape` /
    `task_stage`; a `team.json` project new to the board gets normalised stages while an
    existing one keeps its own; a `Task(stage=…)` reads its stage across a save and
    reload while an extra-only one reads none; the new fields come last."""
    path = canonical(write_board(tmp_path / "board.json", [project("seed", "Seed")],
                                 [task("t0", "Seed task", "seed")]))
    app = make_app(path)
    payload = ex("form", "saved_payload")["stages"]
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        app.board.save()
        assert path.read_bytes() == before
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "App móvil")
        for s in payload:
            await add_stage(pilot, s["name"], s["start"] or "", s["end"] or "", s["state"])
        await save(pilot)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "Plain")
        await save(pilot)
    saved = record_named(path, "App móvil")["stages"]
    assert [s["name"] for s in saved] == [s["name"] for s in payload]
    assert all(NEW_ID.fullmatch(s["id"]) for s in saved)
    assert "stages" not in record_named(path, "Plain")

    board = Board.load(path)
    mobile = next(p for p in board.projects if p.name == "App móvil")
    assert stages_of(mobile) == saved
    board.tasks.append(Task(title="Staged", project_id=mobile.id, id="t9", stage=saved[0]["id"]))
    board.save()
    rec = record(path, "t9", "tasks")
    assert rec["stage"] == saved[0]["id"]
    again = Board.load(path)
    task_stage = need("taskboard.models", "task_stage")
    assert task_stage(next(p for p in again.projects if p.name == "App móvil"),
                      again.task_by_id("t9")) == saved[0]["id"]
    assert "stage" not in record(path, "t0", "tasks")

    shared = tmp_path / "shared"
    shared.mkdir()
    (shared / TEAM_FILENAME).write_text(json.dumps({
        "version": 2, "phases": ["Backlog", "Doing", "Review", "Done"],
        "roster": [{"id": "jav", "name": "Jav"}],
        "projects": [{"id": "syn", "name": "Synced", "stages": ex("hostile", "duplicates", "raw")},
                     {"id": mobile.id, "name": "App móvil", "stages": [{"id": "x1", "name": "X"}]}]}),
        encoding="utf-8")
    state = TeamState(shared, user_id="jav")
    assert state.load_config()
    state.apply_config_to_board(again)
    assert stages_of(again.project_by_id("syn")) == ex("hostile", "duplicates", "stages")
    assert stages_of(next(p for p in again.projects if p.name == "App móvil")) == saved
    f = ex("fields")
    assert [x.name for x in dataclasses.fields(Task)][-1] == f["task_proposed_last"]
    assert Task("multi", None, "Backlog", "high").priority == f["positional_probe"]["priority"]


# =========================================================================== #
# AT-5703 — a task's stage
# =========================================================================== #
async def test_at_5703_a_tasks_stage_and_unknown_ids(frozen, tmp_path):
    """AT-5703 (HLR-5703): a raw board with tasks holding a valid stage, a control-holding
    one, a blank, an over-long and a non-string stage and `ghost` reads the `task_stage`
    values; the open app's save leaves the `ghost` board's bytes unchanged; saving the
    project's stages through the form clears `ghost` and keeps the valid one."""
    hostile = {h["raw"] if isinstance(h["raw"], str) else repr(h["raw"]): h["id"]
               for h in ex("task_stage", "hostile")}
    raws = [("ta", "s1", ex("task_stage", "valid")),
            ("tb", " s1\x07 ", ex("task_stage", "cleaned")),
            ("tc", "   ", hostile["   "]),
            ("td", "a" * (EX["stage_id_max"] + 1), hostile["a" * (EX["stage_id_max"] + 1)]),
            ("te", 7, hostile["7"]),
            ("tg", ex("task_stage", "unknown", "stored_id"), ex("task_stage", "unknown", "with_project"))]
    tasks = [{**task(tid, tid, "p1"), "stage": raw} for tid, raw, _w in raws]
    path = portal_board(tmp_path / "board.json", tasks=tasks)
    loaded = Board.load(path)
    task_stage = need("taskboard.models", "task_stage")
    p1 = loaded.project_by_id("p1")
    assert [task_stage(p1, loaded.task_by_id(tid)) for tid, _r, _w in raws] == [w for _t, _r, w in raws]
    canonical(path)
    assert record(path, "tg", "tasks")["stage"] == ex("task_stage", "unknown", "stored_id")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        app.board.save()
        assert path.read_bytes() == before
        await open_edit(pilot, "p1")
        await save(pilot)
        assert task_stage(None, app.board.task_by_id("tg")) is None
        assert task_stage(None, app.board.task_by_id("ta")) == ex("task_stage", "valid")
    assert "stage" not in record(path, "tg", "tasks")
    assert record(path, "ta", "tasks")["stage"] == ex("task_stage", "valid")


# =========================================================================== #
# AT-5706 — saving new and edit, orphans, cancel
# =========================================================================== #
async def test_at_5706_saving_new_and_edit_orphans_and_cancel(frozen, tmp_path, results):
    """AT-5706 (HLR-5706): a new project with stages saves the payload's shape; on the
    staged project `s2` renamed then deleted saves the `form.orphan` rows; clearing every
    stage sends `[]`, drops the key and unstages every task; add/rename/delete then
    `escape` changes nothing; the undo stack is unchanged after every save."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    payload = ex("form", "saved_payload")["stages"]
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        undo = undo_ids(app)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "App móvil")
        for s in payload:
            await add_stage(pilot, s["name"], s["start"] or "", s["end"] or "", s["state"])
        await save(pilot)
        saved = record_named(path, "App móvil")["stages"]
        assert [(s["name"], s["start"], s["end"], s["state"]) for s in saved] == \
            [(s["name"], s["start"], s["end"], s["state"]) for s in payload]
        assert undo_ids(app) == undo
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 1)
        await fill(pilot, screen, "f-stage-name", PORTAL[1]["name"] + " 2")
        await post_key(pilot, "alt+x", "x")
        await save(pilot)
        assert [s["id"] for s in record(path, "p1")["stages"]] == ORPHAN["saved_stage_ids"]
        assert file_task_stages(path, TASK_IDS) == ORPHAN["after"]
        assert undo_ids(app) == undo
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        await add_stage(pilot, "Temporal")
        await highlight(pilot, screen, 0)
        await fill(pilot, screen, "f-stage-name", "Otra")
        await post_key(pilot, "alt+x", "x")
        await pilot.press("escape")
        await settle(pilot)
        assert path.read_bytes() == before
        screen = await open_edit(pilot, "p1")
        while rows(screen):
            await post_key(pilot, "alt+x", "x")
        await save(pilot)
        assert results["edited"][-1]["stages"] == ex("form", "clear_all", "payload")["stages"]
        assert "stages" not in record(path, "p1")
        assert file_task_stages(path, TASK_IDS) == ex("form", "clear_all", "after")
        assert undo_ids(app) == undo


# =========================================================================== #
# AT-5707 — a failed save rolls back
# =========================================================================== #
async def test_at_5707_a_failed_save_rolls_back(frozen, tmp_path, failing_save):
    """AT-5707 (HLR-5707): with `Board.save` raising `PermissionError(13, …)`: `p`, a
    name, one stage, `alt+s` → no project added; `P` → `e`, project and stage renamed, a
    stage deleted, `alt+s` → the project, its stages and the tasks' stages restored, the
    picker open; both times the file and the undo stack unchanged and one warning
    `messages.save_failed`; no traceback."""
    path = canonical(portal_board(tmp_path / "board.json"))
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before, undo = path.read_bytes(), undo_ids(app)
        count = len(app.board.projects)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "App móvil")
        await add_stage(pilot, "Uno")
        failing_save["on"] = True
        await save(pilot)
        failing_save["on"] = False
        assert len(app.board.projects) == count
        assert len(warnings_with(app, ex("messages", "save_failed"))) == 1
        app.clear_notifications()
        screen = await open_edit(pilot, "p1")
        await fill(pilot, screen, "f-name", "Portal 2")
        await highlight(pilot, screen, 1)
        await fill(pilot, screen, "f-stage-name", "Renombrada")
        await highlight(pilot, screen, 0)
        await post_key(pilot, "alt+x", "x")
        failing_save["on"] = True
        await save(pilot)
        failing_save["on"] = False
        assert app.board.project_by_id("p1").name == "Portal"
        assert stages_of(app.board.project_by_id("p1")) == PORTAL
        assert task_stages(app, TASK_IDS) == ORPHAN["before"]
        assert type(app.screen).__name__ == "ProjectPicker"
        assert len(warnings_with(app, ex("messages", "save_failed"))) == 1
        assert path.read_bytes() == before and undo_ids(app) == undo
        assert app.is_running


# =========================================================================== #
# AT-5709 — no other surface changed
# =========================================================================== #
async def test_at_5709_no_other_surface_changed(frozen, tmp_path):
    """AT-5709 (HLR-5709, amended by R-E5-1): the kanban, agenda and presentation frames
    are equal with and without stages, the gantt is incG3's stage gantt for the staged
    board and the shipped gantt byte for byte for the bare one; with a three-board
    registry, opening the form writes nothing and saving it writes only the open board's
    file."""
    staged, bare = _staged_and_bare(tmp_path)
    for mode in ("kanban", "agenda"):
        assert _sig(render_view(mode, staged, False, None, TODAY, width=100, height=30)) == \
            _sig(render_view(mode, bare, False, None, TODAY, width=100, height=30)), mode
    _gantt_by_rule(staged, bare, 100, 30)
    assert _sig(render_present(staged, "p1", None, TODAY, 100, 30)) == \
        _sig(render_present(bare, "p1", None, TODAY, 100, 30))
    assert stages_of(staged.project_by_id("p1")) == PORTAL
    dev, others, registry = _three_boards(tmp_path / "reg")
    app = make_app(dev, registry)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        theirs = [folder_snapshot(f) for f in others]
        mine = folder_snapshot(dev.parent)
        await open_edit(pilot, "p1")
        await pilot.press("escape")
        await settle(pilot)
        assert folder_snapshot(dev.parent) == mine
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 2)
        await set_state(pilot, screen, "active")
        await save(pilot)
        assert record(dev, "p1")["stages"][2]["state"] == "active"
        assert [folder_snapshot(f) for f in others] == theirs
