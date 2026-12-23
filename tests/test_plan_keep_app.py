"""incP3 (batch 2026-12-18-batch-01) — `ctrl+s` keeps the plan, its refusals, the one undo, the
deadline as the due date (R-OWN-8-2) and `Q` New project, through the pilot.

HLR-5848..5851 · LLR-5848.1–.7, LLR-5849.1, .2, .4, .5, LLR-5850.1–.5, LLR-5851.1, .2, .4, .5,
LLR-5860.7 · AT-5848..5851 · TC-6847..6863, TC-6866, TC-6900..6903, TC-6910.

Why these matter: a keep turns a typed plan into the board's stages and tasks. It must add
exactly P1's records in one write, set the project's due date only when it has none, say what
it did, and be taken back whole by one `u` — without eating an edit made after it. A refusal
must change nothing and keep the typed text. `p` is now the Plan, so New project moves to `Q`.

Every expected value comes from `incP3/examples/examples.json` (`P2:` keys from incP2's),
through `plan_keep_fixture`. The Plan screen (P2) and `keep_plan` (P3) are reached lazily, so
each node fails RED on the base tree on its own.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import palette_fixture as r0a
import plan_keep_fixture as fx
from plan_keep_fixture import (DEADLINE_TEXT, DEFAULT_TEXT, PID, PROJECT, SIZE, TYPED_TEXT, ex,
                               ex2, frozen, no_clipboard, notices, writes)  # noqa: F401

DUE = ex("keep", "due")
DL = ex("keep", "deadline")


def _plan_view():
    return fx.plan_view_cls()


async def _start(tmp_path, **kwargs):
    return fx.make_app(tmp_path / "boards", **kwargs)


def _help_entries() -> list[str]:
    """P3's pinned entries (`fx.help_entries()`), re-baselined (R-E4-B9-8, 00-e3-rulings.md,
    batch 2026-12-18-batch-02 incR0a; LLR-5905.2, LLR-1603.2 and HLR-5851 amended): the
    universal `^p Palette` leads the line and `Q` reads `New project` — R0a's two changes put
    on P3's entries, which then equal `global.gantt.r0a`."""
    ctrl_p = r0a.ex("seat_r0a", "ctrl_p_row")
    q = r0a.ex("seat_r0a", "q_label")
    out = [f"{ctrl_p['show']} {ctrl_p['label']}"] + [
        e.replace(f"Q {q['before']}", f"Q {q['after']}") for e in fx.help_entries()]
    # re-baselined (R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md, batch 2026-12-18-batch-02 incR3a,
    # LLR-5972.5; R-BE-B11-5, batch 2026-12-22-batch-01 inc11B, LLR-6110.1): R3a's
    # `r Postmortem` and inc11B's `D Project info` follow `p Plan` on the gantt's Global line
    p, r, d = r0a.ex("seat_shipped", "p_row"), r0a.R3A_SEAT["row"], r0a.INC11B_SEAT
    at = out.index(f"{p['show']} {p['label']}") + 1
    out.insert(at, f"{r['show']} {r['label']}")
    out.insert(at + 1, f"{d['show']} {d['label']}")
    assert out == r0a.ex("global", "gantt", "r0a"), out
    return out


def _seat_q() -> dict:
    """P3's `seat.Q`, re-baselined (R-E4-B9-8, batch 2026-12-18-batch-02 incR0a; HLR-5851,
    LLR-5851.2 amended): `Q` is named `seat_r0a.q_label.after` (`New project`)."""
    row = ex("seat", "Q")
    assert row["label"] == r0a.ex("seat_r0a", "q_label", "before")
    return {**row, "label": r0a.ex("seat_r0a", "q_label", "after")}


# =========================================================================== #
# HLR-5848 — `ctrl+s` keeps the plan
# =========================================================================== #
@pytest.mark.parametrize("arm", ["stages", "tasks", "originals-unchanged"])
async def test_tc_6847_keep_adds_the_records(tmp_path, frozen, arm):
    """TC-6847 (LLR-5848.1): `P2:scenarios.deadline.text`, `ctrl+s` → the project's stages are
    `keep.deadline.stages` in order (ids masked; keys `stage_keys`, 8 lowercase hex ids), in
    memory and in the board file; 2 new tasks `keep.deadline.tasks` (stage = stage index 1,
    phase `phase.first`); the existing tasks and the other projects unchanged.
    NC convert the dicts to `models.Stage`: `solo` dropped on save: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        before = {t.id: (t.title, t.project_id, t.phase, t.stage, t.start_date, t.due_date,
                         t.created) for t in app.board.tasks}
        others = {p.id: list(p.stages) for p in app.board.projects if p.id != PID}
        await fx.keep_text(pilot, DEADLINE_TEXT)
        stages = fx.project(app).stages
        ids = [s["id"] for s in stages]
        if arm == "stages":
            assert fx.masked(stages) == DL["stages"]
            assert [list(s) for s in stages] == DL["stage_keys"]
            assert DL["ids_fresh_8_hex"] and all(re.fullmatch(r"[0-9a-f]{8}", i) for i in ids)
            on_disk = fx.stored_project(built["open"])["stages"]
            assert fx.masked(on_disk) == DL["stages"], on_disk      # `solo` survives the save
            assert [s["id"] for s in on_disk] == ids
        elif arm == "tasks":
            new = fx.kept_tasks(app, before)
            assert [fx.task_shape(t, ids) for t in new] == DL["tasks"]
            assert {t.phase for t in new} == {ex("phase", "first")}
        else:
            after = {t.id: (t.title, t.project_id, t.phase, t.stage, t.start_date, t.due_date,
                            t.created) for t in app.board.tasks if t.id in before}
            assert after == before
            assert len([t for t in before.values() if t[1] == PID]) == \
                ex2("fixture", "project_tasks")
            assert {p.id: list(p.stages) for p in app.board.projects if p.id != PID} == others


async def test_tc_6848_one_stamp(tmp_path, frozen, monkeypatch):
    """TC-6848 (LLR-5848.2): the 2 kept tasks share ONE `created`, set during the keep, with
    a clock that moves one second per read (so a per-task clock read gives two stamps).
    NC stamp each task with its own clock read: two stamps: RED."""
    from taskboard import app as app_mod, models
    fx.need_app("keep_plan")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        before = {t.id for t in app.board.tasks}
        await fx.plan_with(pilot, DEADLINE_TEXT)
        start = fx.stamp_now()
        fx.Ticking._t = None
        monkeypatch.setattr(models, "datetime", fx.Ticking)
        monkeypatch.setattr(app_mod, "datetime", fx.Ticking)
        await fx.keep(pilot)
        new = fx.kept_tasks(app, before)
        assert len(new) == len(DL["tasks"])
        stamps = {t.created for t in new}
        assert len(stamps) == 1 and None not in stamps, stamps
        assert stamps.pop() >= start


@pytest.mark.parametrize("arm", ["one-save-atomic-no-history", "other-boards-untouched"])
async def test_tc_6849_one_atomic_write(tmp_path, frozen, writes, arm):
    """TC-6849 (LLR-5848.3 as amended by incR1 F-2): a spy on `Board.save`,
    `Board.save_atomic`, `write_atomic`, `history.append` and `history.append_records` during
    the keep → 1 `save_atomic` of the open board and 1 `history.append_records` of its
    records (LLR-5913.1, LLR-5918.1), 0 of the others; every other board's file (and the
    registry) keeps its bytes and mtime.
    NC `board.add_task` per task: `save` twice more and `history.append` twice: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    others = [p for n, p in built["paths"].items() if n != fx.OPEN] + \
        [built["root"] / "boards.json"]
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        snap = fx.snapshot(others)
        writes.reset()
        writes.armed = True
        await fx.keep(pilot)
        writes.armed = False
        assert not isinstance(app.screen, _plan_view()), "the keep was not accepted"
        if arm == "one-save-atomic-no-history":
            assert writes.calls == [("save_atomic", str(app.board.path))], writes.calls
            # Re-baselined by incR1 (batch 2026-12-18-batch-02) F-2 / LLR-5913.1, LLR-5918.1,
            # ruling R-E1-R1-1 (accepted by 00-e1-rulings.md): the keep's one write appends its
            # records to the open board's history once (was: no history write).
            assert len(writes.appends) == 1, writes.appends
            assert Path(writes.appends[0][1]).parent == Path(app.board.path).parent
        else:
            assert fx.snapshot(others) == snap


@pytest.mark.parametrize("arm", ["deadline-due-set", "default-no-deadline", "due-kept",
                                 "due-unreadable-kept"])
async def test_tc_6850_the_outcome_line(tmp_path, frozen, notices, arm):
    """TC-6850 (LLR-5848.4): the outcome on the main screen's status line through the outcome
    seat with the undo suffix: `keep.deadline.outcome` (due set); `keep.default.outcome`
    (Mudanza de oficina, no deadline, no suffix); a project due `keep.due.has_one.stored` →
    `has_one.suffix`; due `unreadable.stored` → `unreadable.suffix`. No toast for it.
    NC toast it through `notify` instead: the status line is blank: RED."""
    from taskboard.ribbon import SUFFIX
    fx.need_app("keep_plan")
    head = DL["outcome"]
    assert head.endswith(DUE["none"]["suffix"])
    head = head[:-len(DUE["none"]["suffix"])]
    pid, kwargs, text = PID, {}, DEADLINE_TEXT
    if arm == "deadline-due-set":
        want = DL["outcome"]
    elif arm == "default-no-deadline":
        pid, text = "o-mudanza", DEFAULT_TEXT
        kwargs = {"open_name": "Operación"}
        want = ex("keep", "default", "outcome")
    else:
        due = DUE["has_one" if arm == "due-kept" else "unreadable"]
        kwargs = {"project_fields": {PID: {"due_date": due["stored"]}}}
        want = head + due["suffix"]
    app, _built = await _start(tmp_path, **kwargs)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        since = len(notices)
        await fx.keep_text(pilot, text, pid)
        assert fx.status_outcome(app) == (want, True)
        assert want + SUFFIX in fx.status_painted(app)
        assert not [n for n in notices[since:] if n[0] == want], "the outcome was toasted"


@pytest.mark.parametrize("arm", ["state", "head"])
async def test_tc_6851_the_gantt_focused(tmp_path, frozen, arm):
    """TC-6851 (LLR-5848.5, shot `kept`): after the keep the stack is the main screen only,
    the gantt, focused on Portal Globex, no stage selected; the frame's head reads the stage
    gantt's focused title (`incG3 headers.project.title`'s format) for Portal Globex.
    NC leave the view in the kanban: RED."""
    fx.need_app("keep_plan")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        if arm == "state":
            assert len(app.screen_stack) == 1, [type(s).__name__ for s in app.screen_stack]
            assert (app.view_mode, app.focused_project_id, app.stage_sel) == \
                ("gantt", PID, None)
        else:
            shipped = fx.G3["headers"]["project"]["title"]
            assert "Portal Acme" in shipped
            title = shipped.replace("Portal Acme", PROJECT)
            assert title in fx.frame_head(app), fx.frame_head(app)


async def test_tc_6852_the_last_save_wins(tmp_path, frozen, notices):
    """TC-6852 (LLR-5848.6, HLR-2409): another process writes a project `Externo` into the
    board file while the Plan is open; `ctrl+s` → the file holds the kept plan and no
    `Externo`, with no extra notice.
    NC reload the file before writing: `Externo` survives: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        data = fx.stored(built["open"])
        data["projects"].append({"id": "x-externo", "name": "Externo", "color": "teal",
                                 "status": "on_track"})
        built["open"].write_text(json.dumps(data, indent=2), encoding="utf-8")
        since = len(notices)
        await fx.keep(pilot)
        on_disk = fx.stored(built["open"])
        assert "Externo" not in [p.get("name") for p in on_disk["projects"]]
        assert fx.masked(fx.stored_project(built["open"])["stages"]) == DL["stages"]
        assert notices[since:] == []


@pytest.mark.parametrize("arm", ["none", "blank", "has-one", "unreadable", "no-deadline"])
async def test_tc_6900_the_deadline_becomes_the_due_date(tmp_path, frozen, writes, arm):
    """TC-6900 (LLR-5848.7, R-OWN-8-2): with a deadline the due date becomes the deadline only
    when the project has none: `keep.due.none` (None) and `blank` ("") → `after`; `has_one`,
    `unreadable` → unchanged; `no_deadline` → None unchanged; the start date unchanged; the
    keep's one `save_atomic` holds it.
    NC set the due date whatever the project holds: `2027-04-30` becomes the deadline: RED."""
    fx.need_app("keep_plan")
    key = arm.replace("-", "_")
    due = DUE[key]
    text = TYPED_TEXT if arm == "no-deadline" else DEADLINE_TEXT
    app, built = await _start(tmp_path, project_fields={PID: {"due_date": due["stored"]}})
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        assert fx.project(app).due_date == due["stored"]          # the arm's precondition
        start_before = fx.project(app).start_date
        await fx.plan_with(pilot, text)
        writes.reset()
        writes.armed = True
        await fx.keep(pilot)
        writes.armed = False
        assert not isinstance(app.screen, _plan_view()), "the keep was not accepted"
        assert fx.project(app).due_date == due["after"]
        assert fx.stored_project(built["open"]).get("due_date") == due["after"]
        assert fx.project(app).start_date == start_before
        assert writes.calls == [("save_atomic", str(app.board.path))], writes.calls


# =========================================================================== #
# HLR-5849 — `ctrl+s` refuses
# =========================================================================== #
async def _refused(pilot, app, built, notices, text, want):
    """`text` in the Plan, `ctrl+s` → `want` once; the file's bytes, the undo stack and the
    project unchanged; the Plan open with the text."""
    PlanView = _plan_view()
    before = built["open"].read_bytes()
    undo = list(app._undo_stack)
    since = len(notices)
    await fx.press(pilot, "ctrl+s")
    await fx.idle(pilot)
    assert len(fx.warned(notices, want, since)) == 1, notices[since:]
    assert built["open"].read_bytes() == before
    assert app._undo_stack == undo
    assert isinstance(app.screen, PlanView)
    assert fx.field(app).text == text


@pytest.mark.parametrize("arm", ["one", "three"])
async def test_tc_6853_problems_refuse(tmp_path, frozen, notices, arm):
    """TC-6853 (LLR-5849.1): `Diseño\\nby banana` → `copy_examples.keep_problem`;
    `keep_problem_more_text` → `keep_problem_more`; nothing kept, the Plan open with the text.
    NC keep the steps that read: the board gains `Diseño`: RED."""
    fx.need_app("keep_plan")
    text, want = ((ex2("scenarios", "problem", "text"), ex("copy_examples", "keep_problem"))
                  if arm == "one" else
                  (ex("copy_examples", "keep_problem_more_text"),
                   ex("copy_examples", "keep_problem_more")))
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, text)
        await _refused(pilot, app, built, notices, text, want)
        assert fx.project(app).stages == []


@pytest.mark.parametrize("arm", ["33", "32-kept"])
async def test_tc_6855_a_33rd_stage_is_a_problem(tmp_path, frozen, notices, arm):
    """TC-6855 (LLR-5849.1, E3-P2-7): 33 stage lines → `copy_examples.keep_33` (P1 refuses the
    33rd line), nothing kept; 32 lines (`keep_32_problems` problems) → kept, 32 stages.
    NC keep the 32 lines that read: the board gains 32 stages: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        if arm == "33":
            text = fx.stage_lines(33)
            await fx.plan_with(pilot, text)
            await _refused(pilot, app, built, notices, text, ex("copy_examples", "keep_33"))
            assert fx.project(app).stages == []
        else:
            assert ex("copy_examples", "keep_32_problems") == 0
            text = fx.stage_lines(32)
            since = len(notices)
            await fx.keep_text(pilot, text)
            assert fx.plan_notices(notices, since) == []
            assert [s["name"] for s in fx.project(app).stages] == \
                [line.rsplit(" ", 1)[0] for line in text.splitlines()]


@pytest.mark.parametrize("arm", ["empty", "by-only"])
async def test_tc_6854_no_stage_refuses(tmp_path, frozen, notices, arm):
    """TC-6854 (LLR-5849.2): the empty text, and a text of blank lines and `by mar 26` only →
    `copy.keep_empty`; the file's bytes and the undo stack unchanged.
    NC keep an empty plan: the undo stack gains an entry: RED."""
    fx.need_app("keep_plan")
    text = "" if arm == "empty" else "\n  \n" + fx.BY_LINE + "\n"
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, text)
        await _refused(pilot, app, built, notices, text, ex("copy", "keep_empty"))


async def test_tc_6856_a_failed_write_rolls_back(tmp_path, frozen, notices, monkeypatch):
    """TC-6856 (LLR-5849.4): `save_atomic` raising `PermissionError(13, "Permission denied")`
    → `copy_examples.save_failed` once; the project's stages `[]`, its due date `None`, the
    board's tasks as before, the undo stack unchanged, no `kept` on the draft, the Plan on
    top with the text; a later save writes neither the stages nor the due date.
    NC keep the due date in memory: the later save writes the deadline: RED."""
    from taskboard import models
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        tasks = [t.id for t in app.board.tasks]
        undo = list(app._undo_stack)
        real = models.Board.save_atomic
        broken = {"on": True}

        def save_atomic(self):
            if broken["on"]:
                raise PermissionError(13, "Permission denied")
            return real(self)

        monkeypatch.setattr(models.Board, "save_atomic", save_atomic)
        since = len(notices)
        await fx.press(pilot, "ctrl+s")
        await fx.idle(pilot)
        broken["on"] = False
        assert len(fx.warned(notices, ex("copy_examples", "save_failed"), since)) == 1, \
            notices[since:]
        assert fx.project(app).stages == []
        assert fx.project(app).due_date is None
        assert [t.id for t in app.board.tasks] == tasks
        assert app._undo_stack == undo
        assert "kept" not in fx.draft(app)
        assert isinstance(app.screen, _plan_view())
        assert fx.field(app).text == DEADLINE_TEXT
        app._real_board().save()
        on_disk = fx.stored_project(built["open"])
        assert not on_disk.get("stages") and on_disk.get("due_date") is None, on_disk


class _TeamStub:
    """The team-sync seam (`TaskboardApp._run_team_sync`): its `apply_config_to_board` gives
    the planned project a stage, as a teammate's `team.json` could."""
    user_id = "stub"
    config = {"projects": []}

    def sync(self, board):
        return None

    def apply_config_to_board(self, board):
        board.project_by_id(PID).stages.append(
            {"id": "a1b2c3d4", "name": "Kickoff", "start": None, "end": None,
             "state": "planned", "closed": None})


@pytest.mark.parametrize("arm", ["deleted", "archived", "staged-by-team-sync"])
async def test_tc_6901_the_project_changed_behind_the_plan(tmp_path, frozen, notices, arm):
    """TC-6901 (LLR-5849.5, E3-P2-14): with the Plan open the project is deleted, archived, or
    given a stage through the team-sync path → `copy_examples.keep_project_changed`; the
    file's bytes and the undo stack unchanged; the Plan open with the text.
    NC append to the project found by id whatever its state: the archived one gains 7: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        board = app._real_board()
        if arm == "deleted":
            board.delete_project(PID)
            assert board.project_by_id(PID) is None
        elif arm == "archived":
            board.project_by_id(PID).archived = True
            board.save()
        else:
            held = app.team_state
            app.team_state = _TeamStub()
            try:
                app._team_sync_tick()
            finally:
                app.team_state = held
            await fx.settle(pilot)
            board.save()
            assert [s["name"] for s in board.project_by_id(PID).stages] == ["Kickoff"]
        await _refused(pilot, app, built, notices, DEADLINE_TEXT,
                       ex("copy_examples", "keep_project_changed"))
        if arm != "deleted":
            assert len(board.project_by_id(PID).stages) <= 1


# =========================================================================== #
# HLR-5850 — one undo
# =========================================================================== #
async def test_tc_6857_one_entry_per_keep(tmp_path, frozen):
    """TC-6857 (LLR-5850.1): the undo stack grows by exactly 1 entry of `undo_entry.shape`:
    the project, the kept stage ids (`undo_entry.stage_ids`) and task ids (`task_ids`) read
    off the board, `due_set`, `due_before` exactly None, `due_written`.
    NC one entry per stage: the stack grows by 7: RED."""
    fx.need_app("keep_plan")
    shape = ex("undo_entry", "shape")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        before_tasks = {t.id for t in app.board.tasks}
        n = len(app._undo_stack)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        assert len(app._undo_stack) == n + 1
        entry = app._undo_stack[-1]
        assert set(entry) == set(shape)
        got, want = entry["plan"], shape["plan"]
        assert set(got) == set(want)
        assert got["project_id"] == want["project_id"] == PID
        assert list(got["stage_ids"]) == [s["id"] for s in fx.project(app).stages]
        assert len(got["stage_ids"]) == ex("undo_entry", "stage_ids")
        assert list(got["task_ids"]) == [t.id for t in fx.kept_tasks(app, before_tasks)]
        assert len(got["task_ids"]) == ex("undo_entry", "task_ids")
        assert got["due_set"] is want["due_set"]
        assert got["due_before"] is None and want["due_before"] is None
        assert got["due_written"] == want["due_written"]


@pytest.mark.parametrize("arm", ["plain", "form-edit", "form-due-survives", "in-a-lens"])
async def test_tc_6858_undo_removes_exactly_what_keep_added(tmp_path, frozen, writes, arm):
    """TC-6858 (LLR-5850.2): (a) keep, `u` → stages `[]`, the tasks before, due `None`, the
    file's bytes as before the keep, one write; (b) keep, the form renames `Diseño` and adds
    `Extra` (no undo entry, HLR-5706), `u` → `Extra` alone, the kept tasks gone; (c) keep, the
    form sets due `keep.due.form_changed_after_keep.form`, `u` → that date stays; (d) keep,
    `#` lens, `u` → undone on the real board, the lens recomposed, one `Board.save`.
    NC restore the stages and the due date to their values before the keep: (b) loses
    `Extra`, (c) loses the form's date: RED."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        tasks_before = [t.id for t in app.board.tasks]
        await fx.plan_with(pilot, DEADLINE_TEXT)
        bytes_before = built["open"].read_bytes()
        await fx.keep(pilot)
        assert len(fx.project(app).stages) == len(DL["stages"])
        n_undo = len(app._undo_stack)
        if arm == "form-edit":
            screen = await fx.open_edit(pilot)
            await fx.form_stage(pilot, screen, fx.form_names(screen).index(DL["stages"][1]["name"]))
            await fx.fill(pilot, screen, "f-stage-name", DL["stages"][1]["name"] + " UX")
            await fx.post_key(pilot, "alt+n", "n")
            await fx.fill(pilot, screen, "f-stage-name", "Extra")
            await fx.form_save_and_close(pilot)
            assert "Extra" in [s["name"] for s in fx.project(app).stages]
        elif arm == "form-due-survives":
            screen = await fx.open_edit(pilot)
            await fx.fill(pilot, screen, "f-due", DUE["form_changed_after_keep"]["form"])
            await fx.form_save_and_close(pilot)
            assert fx.project(app).due_date == DUE["form_changed_after_keep"]["form"]
        elif arm == "in-a-lens":
            await fx.pick_tag(pilot, None)
        assert len(app._undo_stack) == n_undo, "the edit after the keep pushed an undo entry"
        writes.reset()
        writes.armed = True
        await fx.press(pilot, "u")
        writes.armed = False
        real = fx.real_project(app)
        if arm == "plain":
            assert real.stages == [] and real.due_date is None
            assert [t.id for t in app.board.tasks] == tasks_before
            assert built["open"].read_bytes() == bytes_before
            assert len(writes.calls) == 1, writes.calls
        elif arm == "form-edit":
            assert [s["name"] for s in real.stages] == ["Extra"]
            assert [t.id for t in app.board.tasks] == tasks_before
        elif arm == "form-due-survives":
            assert real.stages == []
            assert real.due_date == DUE["form_changed_after_keep"]["after_undo"]
        else:
            assert app._lens_on()
            assert real.stages == [] and real.due_date is None
            assert writes.calls == [("save_atomic", str(built["open"]))], writes.calls
            shown = [p for p in app.board.projects if p.id == PID or p.id.endswith(":" + PID)]
            assert shown and all(p.stages == [] for p in shown), "the lens was not recomposed"
            assert not fx.stored_project(built["open"]).get("stages")


async def test_tc_6859_a_missing_project_skips(tmp_path, frozen, notices, writes):
    """TC-6859 (LLR-5850.3): keep, delete Portal Globex through Projects (`P`, `d`, `y`),
    `u` → the entry is skipped with no write and the shipped empty-stack notice shows;
    `Mockups` and `Revisión con Globex` stay Inbox tasks.
    NC raise on the missing project: `AttributeError`: RED."""
    fx.need_app("keep_plan")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        await fx.open_picker(pilot)
        await fx.press(pilot, "d")
        await fx.press(pilot, "y")
        if type(app.screen).__name__ == "ProjectPicker":
            await fx.press(pilot, "escape")
        assert fx.project(app) is None
        writes.reset()
        writes.armed = True
        since = len(notices)
        await fx.press(pilot, "u")
        writes.armed = False
        assert writes.calls == [], writes.calls
        assert [n for n in notices[since:] if n[0] == fx.NOTHING_TO_UNDO], notices[since:]
        titles = [t["title"] for t in DL["tasks"]]
        kept = [t for t in app.board.tasks if t.title in titles]
        assert sorted(t.title for t in kept) == sorted(titles)
        assert all(t.project_id is None for t in kept)


@pytest.mark.parametrize("arm", ["plain", "stage-deleted-by-form"])
async def test_tc_6866_the_undo_outcome(tmp_path, frozen, arm):
    """TC-6866 (LLR-5850.4): `u` after the keep → `keep.deadline.undo` on the status line
    without the undo suffix; after the form deleted the kept `Lanzamiento` →
    `keep.deadline.undo_after_form_delete` (the counts removed, not the entry's).
    NC say the entry's counts: the second arm reads 7 stages: RED."""
    fx.need_app("keep_plan")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        if arm == "plain":
            want = DL["undo"]
        else:
            await fx.form_delete_stages(pilot, PID, [DL["stages"][-1]["name"]])
            assert len(fx.project(app).stages) == len(DL["stages"]) - 1
            want = DL["undo_after_form_delete"]
        await fx.press(pilot, "u")
        assert fx.status_outcome(app) == (want, False)


async def test_tc_6902_a_stale_plan_entry_skips(tmp_path, frozen, notices, writes):
    """TC-6902 (LLR-5850.5, E3-P2-15): a keep whose stages and tasks are all gone and whose
    due date needs no giving back → `u` skips it with no write and no notice of its own, and
    the shipped empty-stack notice shows.
    Route (deviation, recorded): the shipped `Delete` pushes its own undo entry (a task
    snapshot), so `u` after deleting the kept tasks would restore them first and never reach
    the plan entry. The keep is therefore `keep.default.text` on Mudanza de oficina (no
    tasks, no deadline), and the form deletes all its stages (no undo entry, HLR-5706).
    NC write the board for an entry that removes nothing: one more `Board.save`: RED."""
    fx.need_app("keep_plan")
    names = [s["name"] for s in ex("keep", "default", "stages")]
    assert ex("keep", "default", "tasks") == []
    app, _built = await _start(tmp_path, open_name="Operación")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEFAULT_TEXT, "o-mudanza")
        assert [s["name"] for s in fx.project(app, "o-mudanza").stages] == names
        await fx.form_delete_stages(pilot, "o-mudanza", names)
        assert fx.project(app, "o-mudanza").stages == []
        assert "plan" in app._undo_stack[-1]
        writes.reset()
        writes.armed = True
        since = len(notices)
        await fx.press(pilot, "u")
        writes.armed = False
        assert writes.calls == [], writes.calls
        assert [n[0] for n in notices[since:]] == [fx.NOTHING_TO_UNDO], notices[since:]


@pytest.mark.parametrize("arm", ["kept", "after-undo-p-reopens"])
async def test_tc_6910_the_kept_text_stays_the_draft(tmp_path, frozen, arm):
    """TC-6910 (LLR-5860.7, R-E1-P2-4): after the keep the draft entry's `text` and `kept` are
    the kept text and it does not wait; `u`, `4`, `p` → the field holds the text again.
    NC clear the draft on keep: `p` after `u` opens an empty field: RED."""
    waiting_drafts = fx.need_app("waiting_drafts")
    app, _built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        if arm == "kept":
            entry = fx.draft(app)
            assert (entry["text"], entry.get("kept")) == (DEADLINE_TEXT, DEADLINE_TEXT)
            assert PROJECT not in waiting_drafts(app)
        else:
            await fx.press(pilot, "u")
            await fx.open_plan(pilot)
            assert fx.field(app).text == DEADLINE_TEXT


# =========================================================================== #
# HLR-5851 — `Q` is New project
# =========================================================================== #
@pytest.mark.parametrize("arm", ["Q-opens", "p-never"])
async def test_tc_6860_q_opens_the_new_project_form(tmp_path, frozen, arm):
    """TC-6860 (LLR-5851.1): `Q` in the kanban → the shipped new-project form; saved → the
    project is added (`_on_project_added`); `p` in the kanban never opens it.
    NC keep `p` on `add_project`: `p` opens the form: RED."""
    from taskboard.modals import ProjectModal
    app, built = await _start(tmp_path)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.kanban_on(pilot)
        if arm == "Q-opens":
            await fx.press(pilot, "Q")
            screen = app.screen
            assert isinstance(screen, ProjectModal), type(screen).__name__
            assert screen.project is None                      # the NEW form
            await fx.fill(pilot, screen, "f-name", "Nueva")
            await fx.press(pilot, "alt+s")
            assert "Nueva" in [p.name for p in app.board.projects]
            assert "Nueva" in [p.get("name") for p in fx.stored(built["open"])["projects"]]
        else:
            await fx.press(pilot, "p")
            assert not any(isinstance(s, ProjectModal) for s in app.screen_stack), \
                [type(s).__name__ for s in app.screen_stack]


@pytest.mark.parametrize("size", ex("help_global", "screens"))
async def test_tc_6861_the_help_pinned_line_is_visible(tmp_path, frozen, size):
    """TC-6861 (LLR-5851.2, HLR-1603, E3-P2-19.1): the painted `?` help at 80×24, 110×24 and
    118×30 shows every pinned row without scrolling, holding `p Plan` then `Q New proj`: the
    pinned widget's rows equal the shipped packing of `help_global.after_p3` (plus P0's `y`
    row) at the content width read off the modal, and lie inside the screen.
    NC put `Q` on the bar: `Q New proj` is not pinned: RED."""
    from textual.widgets import Label
    from taskboard.modals import global_lines
    w, h = (int(x) for x in size.split("x"))
    app, _built = await _start(tmp_path)
    async with app.run_test(size=(w, h)) as pilot:
        await fx.boot(pilot)
        await fx.press(pilot, "3")
        await fx.press(pilot, "question_mark")
        assert type(app.screen).__name__ == "HelpModal"
        width = app.screen.query_one("#help-modal-box").scrollable_content_region.width
        pinned = app.screen.query_one("#help-global", Label)
        text = pinned.render()
        rows = (text.plain if hasattr(text, "plain") else str(text)).split("\n")
        want = global_lines(_help_entries(), width)      # re-baselined: R-E4-B9-8
        assert [r.rstrip() for r in rows] == [r.rstrip() for r in want], (width, rows)
        r = pinned.region
        assert r.height == len(want) and r.y >= 0 and r.y + r.height <= h, (r, len(want))


async def test_tc_6863_q_in_a_lens_refuses(tmp_path, frozen, notices):
    """TC-6863 (LLR-5851.4, LLR-5624.5 amended): the `#` lens → `Q` opens nothing and says
    `copy.refuse_lens_new`, titled `# <tag>`, the lens kept.
    NC drop the lens check from `action_add_project`: the form opens: RED."""
    app, _built = await _start(tmp_path, project_fields={"p-portal": {"tags": ["acme"]}})
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.pick_tag(pilot, "acme")
        since = len(notices)
        await fx.press(pilot, "Q")
        assert type(app.screen).__name__ != "ProjectModal"
        assert len(fx.warned(notices, ex("copy", "refuse_lens_new"), since,
                             title="# acme")) == 1, notices[since:]
        assert app._lens_on()


async def test_tc_6903_the_empty_project_list_names_q(tmp_path, frozen):
    """TC-6903 (LLR-5851.5, E3-P2-4): on a board with no project, `P` → the list's disabled
    row reads `law.modals_string.after`.
    NC leave the string: it says `then p to add one`: RED."""
    from textual.widgets import OptionList
    app, _built = await _start(tmp_path, no_projects=True)
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.press(pilot, "P")
        assert type(app.screen).__name__ == "ProjectPicker"
        ol = app.screen.query_one("#proj-list", OptionList)
        assert ol.option_count == 1
        opt = ol.get_option_at_index(0)
        prompt = opt.prompt.plain if hasattr(opt.prompt, "plain") else str(opt.prompt)
        assert opt.disabled and prompt == ex("law", "modals_string", "after"), prompt


# =========================================================================== #
# AT-5848..5851 — black box, through keys
# =========================================================================== #
async def test_at_5848_keep(tmp_path, frozen, writes, notices):
    """AT-5848 (HLR-5848, LLR-5848.1–.7): the deadline text, `ctrl+s` → the stage dicts and
    tasks, one stamp, one atomic write and nothing else, the due date set, the outcome with
    ` · due set to Mar 26`, the gantt focused; a project with a due date → kept and said;
    the file changed on disk meanwhile → the last save wins."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path / "a")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        before = {t.id for t in app.board.tasks}
        await fx.plan_with(pilot, DEADLINE_TEXT)
        writes.reset()
        writes.armed = True
        await fx.keep(pilot)
        writes.armed = False
        assert writes.calls == [("save_atomic", str(app.board.path))], writes.calls
        stages = fx.project(app).stages
        assert fx.masked(stages) == DL["stages"]
        new = fx.kept_tasks(app, before)
        assert [fx.task_shape(t, [s["id"] for s in stages]) for t in new] == DL["tasks"]
        assert len({t.created for t in new}) == 1 and new[0].created
        assert fx.project(app).due_date == DUE["none"]["after"]
        assert fx.status_outcome(app) == (DL["outcome"], True)
        assert DL["outcome"].endswith(DUE["none"]["suffix"])
        assert (app.view_mode, app.focused_project_id) == ("gantt", PID)
    has_one = DUE["has_one"]
    app, built = await _start(tmp_path / "b",
                              project_fields={PID: {"due_date": has_one["stored"]}})
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        assert fx.project(app).due_date == has_one["after"]
        assert fx.status_outcome(app)[0].endswith(has_one["suffix"])
    app, built = await _start(tmp_path / "c")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        data = fx.stored(built["open"])
        data["projects"].append({"id": "x-externo", "name": "Externo"})
        built["open"].write_text(json.dumps(data), encoding="utf-8")
        await fx.keep(pilot)
        names = [p.get("name") for p in fx.stored(built["open"])["projects"]]
        assert "Externo" not in names and PROJECT in names


async def test_at_5849_refusals(tmp_path, frozen, notices, monkeypatch):
    """AT-5849 (HLR-5849, LLR-5849.1, .2, .4, .5): a problem line, three, a 33rd stage, no
    stage, a write that raises `PermissionError`; then the project staged, archived and
    deleted behind the Plan — each leaves the file's bytes and the undo stack unchanged and
    the Plan open with its text."""
    from taskboard import models
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path / "a")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.open_plan(pilot)
        for text, want in (
                (ex2("scenarios", "problem", "text"), ex("copy_examples", "keep_problem")),
                (ex("copy_examples", "keep_problem_more_text"),
                 ex("copy_examples", "keep_problem_more")),
                (fx.stage_lines(33), ex("copy_examples", "keep_33")),
                ("\n" + fx.BY_LINE, ex("copy", "keep_empty"))):
            await fx.set_text(pilot, text)
            await _refused(pilot, app, built, notices, text, want)

        real = models.Board.save_atomic
        broken = {"on": True}

        def fail(self):
            if broken["on"]:
                raise PermissionError(13, "Permission denied")
            return real(self)

        monkeypatch.setattr(models.Board, "save_atomic", fail)
        await fx.set_text(pilot, DEADLINE_TEXT)
        await _refused(pilot, app, built, notices, DEADLINE_TEXT,
                       ex("copy_examples", "save_failed"))
        broken["on"] = False
        assert fx.project(app).stages == [] and fx.project(app).due_date is None
    app, built = await _start(tmp_path / "b")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.plan_with(pilot, DEADLINE_TEXT)
        board = app._real_board()
        want = ex("copy_examples", "keep_project_changed")
        held = app.team_state
        app.team_state = _TeamStub()
        try:
            app._team_sync_tick()
        finally:
            app.team_state = held
        board.save()
        await _refused(pilot, app, built, notices, DEADLINE_TEXT, want)
        board.project_by_id(PID).stages.clear()
        board.project_by_id(PID).archived = True
        board.save()
        await _refused(pilot, app, built, notices, DEADLINE_TEXT, want)
        board.delete_project(PID)
        await _refused(pilot, app, built, notices, DEADLINE_TEXT, want)


async def test_at_5850_one_undo(tmp_path, frozen, notices, writes):
    """AT-5850 (HLR-5850, LLR-5850.1–.5): keep, `u` → exactly the kept stages and tasks leave
    and the due date is `None` again, one write, `keep.deadline.undo`; with an intervening
    form edit; in a lens; a deleted project skips; an entry with nothing left skips."""
    fx.need_app("keep_plan")
    app, built = await _start(tmp_path / "a")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        tasks_before = [t.id for t in app.board.tasks]
        await fx.keep_text(pilot, DEADLINE_TEXT)
        writes.reset()
        writes.armed = True
        await fx.press(pilot, "u")
        writes.armed = False
        assert len(writes.calls) == 1, writes.calls
        assert fx.project(app).stages == [] and fx.project(app).due_date is None
        assert [t.id for t in app.board.tasks] == tasks_before
        assert fx.status_outcome(app) == (DL["undo"], False)
        # the text is back in the Plan: keep again, then a form edit adds `Extra`
        await fx.open_plan(pilot)
        await fx.keep(pilot)
        screen = await fx.open_edit(pilot)
        await fx.post_key(pilot, "alt+n", "n")
        await fx.fill(pilot, screen, "f-stage-name", "Extra")
        await fx.form_save_and_close(pilot)
        await fx.press(pilot, "u")
        assert [s["name"] for s in fx.project(app).stages] == ["Extra"]
        # Extra goes through the form; keep again; the project is deleted; `u` skips
        await fx.form_delete_stages(pilot, PID, ["Extra"])
        await fx.open_plan(pilot)
        await fx.keep(pilot)
        await fx.open_picker(pilot)
        await fx.press(pilot, "d")
        await fx.press(pilot, "y")
        if type(app.screen).__name__ == "ProjectPicker":
            await fx.press(pilot, "escape")
        writes.reset()
        writes.armed = True
        since = len(notices)
        await fx.press(pilot, "u")
        writes.armed = False
        assert writes.calls == [] and fx.NOTHING_TO_UNDO in [n[0] for n in notices[since:]]
    app, built = await _start(tmp_path / "b")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEADLINE_TEXT)
        await fx.pick_tag(pilot, None)
        await fx.press(pilot, "u")
        assert app._lens_on() and fx.real_project(app).stages == []
        assert not fx.stored_project(built["open"]).get("stages")
    app, built = await _start(tmp_path / "c", open_name="Operación")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        await fx.keep_text(pilot, DEFAULT_TEXT, "o-mudanza")
        await fx.form_delete_stages(pilot, "o-mudanza",
                                    [s["name"] for s in ex("keep", "default", "stages")])
        writes.reset()
        writes.armed = True
        since = len(notices)
        await fx.press(pilot, "u")
        writes.armed = False
        assert writes.calls == [] and [n[0] for n in notices[since:]] == [fx.NOTHING_TO_UNDO]


async def test_at_5851_q_is_new_project(tmp_path, frozen, notices):
    """AT-5851 (HLR-5851, LLR-5851.1–.5): `Q` opens the new-project form; `p` never does; the
    seat row; the `?` help's pinned line; the README rows; `Q` in a lens refuses; no product
    string names `p` for a new project."""
    from textual.widgets import Label
    from taskboard import keymap
    from taskboard.modals import ProjectModal, global_lines
    seat = _seat_q()                                      # re-baselined: R-E4-B9-8
    rows = [k for k in keymap.KEYMAP if k.keys == "Q"]
    assert [(k.keys, k.show, k.action, k.label, k.bar, k.views) for k in rows] == \
        [tuple(seat[f] for f in ("keys", "show", "action", "label", "bar", "views"))]
    app, _built = await _start(tmp_path, project_fields={"p-portal": {"tags": ["acme"]}})
    async with app.run_test(size=(80, 24)) as pilot:
        await fx.boot(pilot)
        await fx.kanban_on(pilot)
        await fx.press(pilot, "Q")
        assert isinstance(app.screen, ProjectModal) and app.screen.project is None
        await fx.press(pilot, "escape")
        await fx.press(pilot, "p")
        assert not any(isinstance(s, ProjectModal) for s in app.screen_stack)
        while len(app.screen_stack) > 1:
            await fx.press(pilot, "escape")
        await fx.press(pilot, "3", "question_mark")
        width = app.screen.query_one("#help-modal-box").scrollable_content_region.width
        pinned = app.screen.query_one("#help-global", Label).render()
        pinned = (pinned.plain if hasattr(pinned, "plain") else str(pinned)).split("\n")
        assert [r.rstrip() for r in pinned] == \
            [r.rstrip() for r in global_lines(_help_entries(), width)]   # R-E4-B9-8
        await fx.press(pilot, "escape")
        await fx.pick_tag(pilot, "acme")
        since = len(notices)
        await fx.press(pilot, "Q")
        assert fx.warned(notices, ex("copy", "refuse_lens_new"), since, title="# acme")
    fx.readme_rows_hold()
    assert fx.law_hits() == []
