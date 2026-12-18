"""A registered board the OS cannot check (batch 2026-12-17-batch-03, CI corrective
pass, product fix R-CI-1 — `evidence/ci-fixes.md`, "Product fix: an inaccessible
registered board").

On Python < 3.14 `pathlib.Path.exists()` RAISES for a path it cannot stat — a locked
folder (EACCES), a drive or sync folder that answers with an I/O error — where 3.14
returns False. One such board among the registered ones must crash no reader of the
OTHER boards: each treats it as `file unreadable` (the label an unreadable file
already gets), raises nothing and writes nothing. The open board's own load is not
in scope.

`lock(folder)` simulates that OS on any Python: every pathlib check and read of a
path under `folder`, and `os.stat`, raises the parametrised error — a
`PermissionError` (a locked folder) or `OSError(21, ...)` (WinError 21, a drive
that is not ready). Every test is RED when one existence check lets it escape.
"""
from __future__ import annotations

import errno
import json
import os
import pathlib
from datetime import datetime
from pathlib import Path

import pytest

from lens_fixture import app_three

ERRORS = {
    "PermissionError": lambda p: PermissionError(errno.EACCES, "Permission denied", p),
    "OSError-21": lambda p: OSError(21, "The device is not ready", p),
}


@pytest.fixture(params=sorted(ERRORS))
def lock(request, monkeypatch):
    make = ERRORS[request.param]

    def apply(folder: Path) -> None:
        root = os.fspath(folder)

        def under(p) -> bool:
            try:
                s = os.fsdecode(p)
            except TypeError:                  # a file descriptor
                return False
            return s == root or s.startswith(root + os.sep)

        def guard(name):
            real = getattr(pathlib.Path, name)

            def fake(self, *a, **k):
                if under(self):
                    raise make(str(self))
                return real(self, *a, **k)
            monkeypatch.setattr(pathlib.Path, name, fake)

        for name in ("exists", "is_file", "is_dir", "stat", "read_text", "read_bytes"):
            guard(name)
        real_stat = os.stat

        def fake_stat(p, *a, **k):
            if under(p):
                raise make(os.fsdecode(p))
            return real_stat(p, *a, **k)
        monkeypatch.setattr(os, "stat", fake_stat)
    return apply


def _bytes(root: Path) -> dict:
    """Every file under `root` with its bytes (builtins only: never the locked seam)."""
    out = {}
    for d, _dirs, files in os.walk(root):
        for f in files:
            with open(os.path.join(d, f), "rb") as fh:
                out[os.path.join(d, f)] = fh.read()
    return out


def _three(root: Path):
    app, built = app_three(root)
    return app, built, built["folders"]["ops"], built["paths"]["ops"]


# ---- the readers, one by one ------------------------------------------------
def test_R_CI_1_peek_board_reads_it_as_unreadable(tmp_path, lock):
    from taskboard.boards import peek_board
    _app, _built, folder, path = _three(tmp_path)
    before = _bytes(tmp_path)
    lock(folder)
    board = peek_board(path)
    assert board.load_report.get("file_unreadable") is True
    assert board.projects == [] and board.tasks == []
    assert _bytes(tmp_path) == before


def test_R_CI_1_board_lanes_label_it_file_unreadable(tmp_path, lock):
    """The agenda `A`, the list `N`, the people view, `H` and the capture pad's
    suggester all read `board_lanes`."""
    from taskboard.app import board_lanes
    app, _built, folder, _path = _three(tmp_path)
    before = _bytes(tmp_path)
    lock(folder)
    lanes, ids = board_lanes(app)
    by_id = dict(zip(ids, lanes))
    assert by_id["ops"][2:] == (None, "file unreadable")
    assert by_id["com"][2] is not None and by_id["com"][3] == ""
    assert _bytes(tmp_path) == before


def test_R_CI_1_the_start_never_opens_it(tmp_path, lock):
    """`Registry.opening` skips it as it skips a missing file (the next board opens)."""
    from taskboard.boards import Registry
    _app, built, folder, _path = _three(tmp_path)
    reg = Registry.load(built["reg_path"], built["paths"]["dev"])
    reg.last = "ops"
    lock(folder)
    assert reg.opening().id != "ops"


def test_R_CI_1_a_move_to_it_is_refused_as_unreadable(tmp_path, lock):
    from taskboard.boards import move_plan, peek_board, task_move_plan
    _app, built, folder, path = _three(tmp_path)
    src = peek_board(built["paths"]["dev"])
    pid = src.projects[0].id
    tid = next(t.id for t in src.tasks if t.project_id == pid)
    before = _bytes(tmp_path)
    lock(folder)
    dst = peek_board(path)
    want = "the target board's file cannot be read"
    assert move_plan(src, dst, pid, set(), set()).refusal == want
    assert task_move_plan(src, dst, tid, set(), set()).refusal == want
    assert _bytes(tmp_path) == before


def test_R_CI_1_the_capture_pad_files_nothing_into_it(tmp_path, lock):
    """A dump, an append and both undos aimed at it are refused, never raised."""
    from taskboard import inbox
    _app, _built, folder, path = _three(tmp_path)
    pad = tmp_path / "pad"
    pad.mkdir()
    target = inbox.DumpTarget(path, "Operación", None)
    now = datetime(2026, 12, 18, 9, 0)
    dumped = inbox.dump_note(target, "o-acme", None, "a note", pad, "Soporte Acme")
    appended = inbox.append_note(target, "t-mesa", "more", pad)
    assert dumped.ok and appended.ok
    dump_entry = inbox.entry_for(dumped, "a note", path, now)
    append_entry = inbox.append_entry_for(appended, "more", path, now)
    before = _bytes(tmp_path)
    lock(folder)
    assert not inbox.dump_note(target, "o-acme", None, "again", pad, "Soporte Acme").ok
    assert not inbox.append_note(target, "t-mesa", "again", pad).ok
    assert inbox.undo_dump(dump_entry, None, pad).state != "undone"
    assert inbox.undo_append(append_entry, None, pad).state != "undone"
    after = _bytes(tmp_path)
    assert {k: v for k, v in after.items() if not k.endswith(".lock")} == \
        {k: v for k, v in before.items() if not k.endswith(".lock")}


# ---- the views, through the pilot -------------------------------------------
async def _press(pilot, *keys):
    for k in keys:
        await pilot.press(k)
        await pilot.pause()
        await pilot.pause()


def _said(app, text: str) -> bool:
    return any(text in str(n.message) for n in app._notifications)


async def test_R_CI_1_every_view_over_the_boards_survives_it(tmp_path, lock):
    """The home `B` (its card says `file unreadable`), the start notice, the agenda
    `A`, the list `N`, the lens `#`, the capture pad `n` and `↵` on its card
    (refused, the open board kept) — the app runs on, and nothing is written."""
    app, _built, folder, _path = _three(tmp_path)
    before = _bytes(folder)
    lock(folder)
    async with app.run_test(size=(160, 45), notifications=True) as pilot:
        await pilot.pause()
        await pilot.pause()
        scr = app.screen
        assert type(scr).__name__ == "BoardsHome"
        idx = [e.id for e in scr.entries].index("ops")
        assert "file unreadable" in scr.query_one(f"#card-{idx}").content.plain
        await _press(pilot, "escape", "4")             # `#` opens in kanban/gantt
        assert app.board_id == "dev"
        lane = ("Operación", "violet", None, "file unreadable")
        for key, screen in (("A", "AllBoardsAgenda"), ("N", "AddedList"),
                            ("number_sign", "TagPicker"), ("n", "CaptureView")):
            await _press(pilot, key)
            assert app.is_running, key
            assert type(app.screen).__name__ == screen, key
            if key == "number_sign":
                assert "Operación: file unreadable" in app.screen.notices
            else:
                assert lane in app.screen.lanes, key
            if key == "n":
                assert app.screen.unread == 1      # the suggester counts it unread
            await _press(pilot, "escape")
        await _press(pilot, "B")
        scr = app.screen
        assert type(scr).__name__ == "BoardsHome"
        scr.cursor = [e.id for e in scr.entries].index("ops")
        await _press(pilot, "enter")
        assert app.is_running
        assert _said(app, "Operación: its file cannot be read")
        assert app.board_id == "dev"
    assert _bytes(folder) == before


async def test_R_CI_1_enter_on_its_row_in_the_lens_keeps_the_lens(tmp_path, lock):
    """Readable when the lens was composed, inaccessible at `↵`: the notice is
    `Operación: file unreadable` and the lens stays (as for a corrupt file)."""
    from taskboard.lens import LensBoard
    app, _built, folder, _path = _three(tmp_path)
    async with app.run_test(size=(160, 45), notifications=True) as pilot:
        await pilot.pause()
        if type(app.screen).__name__ == "BoardsHome":
            await _press(pilot, "escape")
        await _press(pilot, "4")
        app.enter_lens("acme")
        await pilot.pause()
        app.selected_task_id = "ops:t-mesa"
        app.refresh_view()
        await pilot.pause()
        assert isinstance(app.board, LensBoard)
        before = _bytes(folder)
        lock(folder)
        await _press(pilot, "enter")
        assert app.is_running
        assert _said(app, "Operación: file unreadable")
        assert isinstance(app.board, LensBoard) and app.selected_task_id == "ops:t-mesa"
    assert _bytes(folder) == before
