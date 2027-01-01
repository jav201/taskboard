"""Batch 13, inc13b tests: notification markup resilience and full atomic undo.

Covers US-6305..US-6306 (LLR-6305.1..LLR-6306.3, TC-8140..TC-8144).
"""
from __future__ import annotations

import pytest
from textual.content import Content
from textual.widgets._toast import Toast

from taskboard import lens, models
from taskboard.app import TaskboardApp
from taskboard.models import Board, Project, Task


def _make_board(tmp_path):
    p = Project("Alpha", "blue")
    p.stages = [{"id": "s1", "name": "Build", "start": "2026-12-01", "end": "2026-12-10"}]
    p.extra["entries"] = [{"id": "e1", "stage": "s1", "kind": "note",
                           "at": "2026-12-02", "text": "kickoff"}]
    t1 = Task("One", p.id, "Backlog", "normal", start_date="2026-12-02",
              due_date="2026-12-05", stage="s1")
    t2 = Task("Two", p.id, "Backlog", "normal", start_date="2026-12-03",
              due_date="2026-12-06", depends_on=[t1.id], stage="s1")
    b = Board([p], [t1, t2], tmp_path / "board.json")
    b.save()
    return b, p, t1, t2


async def test_tc_8140_llr_6305_1_notify_malformed_and_non_str_safe(tmp_path):
    """TC-8140 (LLR-6305.1): malformed markup, control chars, and non-str inputs never crash Toast.render."""
    b, *_ = _make_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    cases = [
        ("[bold]hi[/dim]", "[bold]hi[/dim]"),
        ("[/]", "[/]"),
        ("[bold]ok[/bold]\x07bell", "[bold]ok[/bold]bell"),
        (12345, "12345"),
        (Content("hello-content"), "hello-content"),
    ]
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        app.clear_notifications()
        for raw, expected_tray in cases:
            before_n = len(app.tray.notices)
            app.notify(raw, title="Test", markup=True)
            await pilot.pause()
            await pilot.pause()
            for toast in app.screen.query(Toast):
                rendered = toast.render()
                assert rendered is not None
            latest_toolkit = list(app._notifications)[-1]
            assert latest_toolkit.markup is False, f"toolkit kept markup=True for {raw!r}"
            assert isinstance(latest_toolkit.message, str)
            assert len(app.tray.notices) == before_n + 1
            assert app.tray.notices[0].text == expected_tray


async def test_tc_8141_llr_6305_2_notify_valid_markup_preserved(tmp_path):
    """TC-8141 (LLR-6305.2): valid markup keeps toolkit markup=True and stores parsed plain text in tray."""
    b, *_ = _make_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        app.clear_notifications()
        app.notify("[bold]Saved[/bold] item", title="Board", markup=True)
        await pilot.pause()
        latest_toolkit = list(app._notifications)[-1]
        assert latest_toolkit.markup is True
        assert latest_toolkit.message == "[bold]Saved[/bold] item"
        assert app.tray.notices[0].text == "Saved item"


def _seed_undo_branch(app: TaskboardApp, branch: str):
    """Prepare one real undo stack entry for `branch` and return (entry_snapshot, check_undone)."""
    b = app.board
    p = b.projects[0]
    t1, t2 = b.tasks[0], b.tasks[1]
    if branch == "created":
        t_new = Task("Quick", p.id, "Backlog")
        b.add_task(t_new)
        entry = {"created": {"task_id": t_new.id}}
        app._undo_stack.append(entry)
        return lambda: b.task_by_id(t_new.id) is None
    if branch == "entry_note":
        entry = {"entry": {"project_id": p.id, "entry_id": "e1", "had": False}}
        app._undo_stack.append(entry)
        return lambda: "entries" not in p.extra
    if branch == "entry_task":
        t_ent = Task("EntryTask", p.id, "Backlog", stage="s1")
        b.add_task(t_ent)
        p.extra["entries"].append({"id": "e2", "stage": "s1", "kind": "task",
                                   "at": "2026-12-03", "text": "EntryTask"})
        entry = {"entry": {"project_id": p.id, "entry_id": "e2",
                           "task_id": t_ent.id, "had": True}}
        app._undo_stack.append(entry)
        return lambda: b.task_by_id(t_ent.id) is None
    if branch == "milestones":
        t1.milestone = True
        entry = {"milestones": [{"task_id": t1.id, "fields": {"milestone": False}}]}
        app._undo_stack.append(entry)
        return lambda: t1.milestone is False
    if branch == "migration":
        t2.depends_on = []
        entry = {"migration": [{"task_id": t2.id, "fields": {"depends_on": [t1.id]}}]}
        app._undo_stack.append(entry)
        return lambda: t2.depends_on == [t1.id]
    if branch == "cascade_single":
        t1.due_date = "2026-12-12"
        entry = {"cascade": {"tasks": [{"task_id": t1.id,
                                        "fields": {"start_date": "2026-12-02",
                                                   "due_date": "2026-12-05"}}]}}
        app._undo_stack.append(entry)
        return lambda: t1.due_date == "2026-12-05"
    if branch == "templates":
        t_tpl = Task("TplStep", p.id, "Backlog")
        b.add_task(t_tpl)
        entry = {"templates": [t_tpl.id]}
        app._undo_stack.append(entry)
        return lambda: b.task_by_id(t_tpl.id) is None
    if branch == "default_task":
        t2.title = "Edited"
        t2.depends_on = []
        entry = {"task_id": t2.id, "fields": {"title": "Two", "depends_on": [t1.id]}}
        app._undo_stack.append(entry)
        return lambda: t2.title == "Two" and t2.depends_on == [t1.id]
    raise AssertionError(f"unknown branch {branch}")


SEVEN_BRANCHES = (
    "created",
    "entry_note",
    "entry_task",
    "milestones",
    "migration",
    "cascade_single",
    "templates",
    "default_task",
)


@pytest.mark.parametrize("branch", SEVEN_BRANCHES)
async def test_tc_8142_llr_6306_1_all_seven_undo_branches_atomic(tmp_path, monkeypatch, branch):
    """TC-8142 (LLR-6306.1): every remaining undo branch persists via save_atomic with 0 save() calls."""
    b, *_ = _make_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))
    real_save = models.Board.save
    real_atomic = models.Board.save_atomic
    calls: list[str] = []

    def spy_save(self, *a, **k):
        calls.append("save")
        return real_save(self, *a, **k)

    def spy_atomic(self, *a, **k):
        calls.append("save_atomic")
        return real_atomic(self, *a, **k)

    async with app.run_test(size=(118, 30)) as pilot:
        await pilot.pause()
        check_undone = _seed_undo_branch(app, branch)
        calls.clear()
        monkeypatch.setattr(models.Board, "save", spy_save)
        monkeypatch.setattr(models.Board, "save_atomic", spy_atomic)
        app.action_undo()
        await pilot.pause()
        assert check_undone(), f"branch {branch} did not restore state"
        assert calls == ["save_atomic"], f"branch {branch} called {calls}"


@pytest.mark.parametrize("branch", SEVEN_BRANCHES)
async def test_tc_8143_llr_6306_2_all_seven_undo_branches_rollback_and_clear_log(
        tmp_path, monkeypatch, branch):
    """TC-8143 (LLR-6306.2): save_atomic failure rolls back memory, clears log queue, re-pushes undo, warns plain."""
    b, *_ = _make_board(tmp_path)
    app = TaskboardApp(board_path=str(b.path))

    def boom(self):
        raise PermissionError(13, "Permission denied")

    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        check_undone = _seed_undo_branch(app, branch)
        before_bytes = app.board.path.read_bytes()
        before_stack = len(app._undo_stack)
        app.clear_notifications()
        monkeypatch.setattr(models.Board, "save_atomic", boom)
        app.action_undo()
        await pilot.pause()
        assert not check_undone(), f"branch {branch} failed to roll back in-memory state"
        assert len(app._undo_stack) == before_stack, f"branch {branch} lost undo stack entry"
        assert app.board.path.read_bytes() == before_bytes
        assert app.board._log_queue == [], f"branch {branch} leaked _log_queue: {app.board._log_queue}"
        assert app.board._log_undo is False, f"branch {branch} leaked _log_undo=True"
        notes = [n for n in app._notifications if n.markup is False and n.severity == "warning"]
        assert notes, f"branch {branch} emitted no plain-text warning"


def test_tc_8144_llr_6306_3_delete_task_atomic_flag_board_and_lens(tmp_path, monkeypatch):
    """TC-8144 (LLR-6306.3): Board.delete_task and LensBoard.delete_task honor atomic=True vs False."""
    b, p, t1, t2 = _make_board(tmp_path)
    real_save = models.Board.save
    real_atomic = models.Board.save_atomic
    calls: list[str] = []

    monkeypatch.setattr(models.Board, "save",
                        lambda self, *a, **k: (calls.append("save"), real_save(self, *a, **k))[1])
    monkeypatch.setattr(models.Board, "save_atomic",
                        lambda self, *a, **k: (calls.append("save_atomic"), real_atomic(self, *a, **k))[1])

    b.delete_task(t1.id, atomic=True)
    assert calls == ["save_atomic"]
    assert b.task_by_id(t1.id) is None

    calls.clear()
    b.delete_task(t2.id)
    assert calls == ["save"]
    assert b.task_by_id(t2.id) is None

    t3 = Task("LensDel", p.id, "Backlog")
    b.add_task(t3)
    lb = lens.LensBoard([p], [t3], b, b.phases)
    calls.clear()
    lb.delete_task(t3.id, atomic=True)
    assert calls == ["save_atomic"]
    assert b.task_by_id(t3.id) is None
