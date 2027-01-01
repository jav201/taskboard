"""Batch 13, inc13a tests: Linux portability and non-blocking regular-file doors.

Covers US-6301..US-6304 (LLR-6301.1..LLR-6304.4, TC-8101..TC-8113).
"""
from __future__ import annotations

import builtins
import json
import os
import shutil
import stat
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import pytest

from taskboard import boards, lens, models
from taskboard.app import TaskboardApp
from taskboard.models import Board, Project, Task

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".githooks" / "pre-commit"
PRIVATE_TITLE = "Telemetry_Ingestion_Navigation_Batch13"


def _run_py_snippet(code: str, cwd: Path = ROOT, timeout: float = 1.5) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.pop("NO_COLOR", None)
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _git(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=env,
        capture_output=True,
        text=True,
    )


def test_tc_8101_llr_6301_1_hook_executable_permissions():
    """TC-8101 (LLR-6301.1): .githooks/pre-commit is executable on POSIX and tracked 100755."""
    assert HOOK.is_file(), "pre-commit hook file is missing"
    if os.name != "nt":
        mode = HOOK.stat().st_mode
        assert mode & stat.S_IXUSR, f"hook lacks user execute bit: {oct(mode)}"
        assert os.access(HOOK, os.X_OK), "hook is not executable"
    if (ROOT / ".git").exists():
        res = subprocess.run(
            ["git", "ls-files", "-s", "--", ".githooks/pre-commit"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        entry = res.stdout.strip()
        assert entry, "pre-commit hook is not tracked in git"
        git_mode = entry.split(maxsplit=1)[0]
        assert git_mode == "100755", f"expected git mode 100755, got {git_mode}"


@pytest.mark.skipif(os.name == "nt", reason="POSIX shell hook dispatch probe")
def test_tc_8102_llr_6301_2_hook_dispatches_python3_and_falls_back(tmp_path):
    """TC-8102 (LLR-6301.2): hook resolves toplevel failing closed, uses working python3, and falls back to python."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.invalid")
    _git(repo, "config", "user.name", "t")
    (repo / "tools").mkdir()
    shutil.copy2(ROOT / "tools" / "precommit_privacy.py", repo / "tools" / "precommit_privacy.py")
    shutil.copy2(ROOT / "tools" / "privacy_sweep.py", repo / "tools" / "privacy_sweep.py")
    (repo / "tools" / "__init__.py").write_text("", encoding="utf-8")
    (repo / ".githooks").mkdir()
    hook_copy = repo / ".githooks" / "pre-commit"
    shutil.copy2(HOOK, hook_copy)
    os.chmod(hook_copy, HOOK.stat().st_mode)

    board_path = tmp_path / "board.json"
    board_path.write_text(
        json.dumps({"projects": [], "tasks": [{"title": PRIVATE_TITLE}]}),
        encoding="utf-8",
    )

    real_git = shutil.which("git")
    assert real_git is not None

    def make_bin(name: str, *, py3_mode: str, py_mode: str) -> Path:
        bdir = tmp_path / name
        bdir.mkdir()
        os.symlink(real_git, bdir / "git")
        if py3_mode == "real":
            os.symlink(sys.executable, bdir / "python3")
        elif py3_mode == "stub":
            stub = bdir / "python3"
            stub.write_text("#!/bin/sh\nexit 90\n", encoding="utf-8")
            os.chmod(stub, 0o755)
        if py_mode == "real":
            os.symlink(sys.executable, bdir / "python")
        return bdir

    py3_only = make_bin("bin-py3", py3_mode="real", py_mode="none")
    sub = repo / "sub"
    sub.mkdir()
    (repo / "ok.txt").write_text("clean content\n", encoding="utf-8")
    _git(repo, "add", "ok.txt")
    env_py3 = {
        "PATH": str(py3_only),
        "TASKBOARD_BOARD": str(board_path),
        "HOME": str(tmp_path),
    }
    r_clean = subprocess.run(
        [str(hook_copy)], cwd=str(sub), env=env_py3,
        capture_output=True, text=True,
    )
    assert r_clean.returncode == 0, f"clean failed: {r_clean.stderr}"

    (repo / "leak.txt").write_text(f"secret {PRIVATE_TITLE}\n", encoding="utf-8")
    _git(repo, "add", "leak.txt")
    r_leak = subprocess.run(
        [str(hook_copy)], cwd=str(sub), env=env_py3,
        capture_output=True, text=True,
    )
    assert r_leak.returncode != 0, "leaked staged content was not refused"
    assert PRIVATE_TITLE in r_leak.stderr

    stub_dir = make_bin("bin-stub", py3_mode="stub", py_mode="real")
    env_stub = {
        "PATH": str(stub_dir),
        "TASKBOARD_BOARD": str(board_path),
        "HOME": str(tmp_path),
    }
    r_stub_leak = subprocess.run(
        [str(hook_copy)], cwd=str(sub), env=env_stub,
        capture_output=True, text=True,
    )
    assert r_stub_leak.returncode != 0
    assert PRIVATE_TITLE in r_stub_leak.stderr, f"fallback did not run privacy check: {r_stub_leak.stderr}"

    _git(repo, "rm", "-f", "leak.txt")
    r_stub_clean = subprocess.run(
        [str(hook_copy)], cwd=str(sub), env=env_stub,
        capture_output=True, text=True,
    )
    assert r_stub_clean.returncode == 0, f"fallback clean failed: {r_stub_clean.stderr}"

    outside = tmp_path / "not-a-git-repo"
    outside.mkdir()
    r_outside = subprocess.run(
        [str(hook_copy)], cwd=str(outside), env=env_py3,
        capture_output=True, text=True,
    )
    assert r_outside.returncode != 0, "hook did not fail closed outside a git repository"


async def test_tc_8103_llr_6302_1_open_local_image_portable_fallback(tmp_path, monkeypatch):
    """TC-8103 (LLR-6302.1): raw local image opens via resolved file URI off Windows and startfile on Windows."""
    real = tmp_path / "shot.png"
    real.write_bytes(b"\x89PNG\r\n\x1a\n")
    task = Task("T", None, images=[str(real)])
    b = Board([Project("P", "blue")], [task], tmp_path / "b.json")
    b.save()
    app = TaskboardApp(board_path=str(b.path))

    opened_uri: list[str] = []
    started: list[str] = []

    monkeypatch.delattr("taskboard.app.os.startfile", raising=False)
    monkeypatch.setattr("taskboard.app.webbrowser.open", lambda u, *a, **k: opened_uri.append(u) or True)
    app.open_all_images_raw(task)
    assert opened_uri == [real.resolve().as_uri()]

    opened_uri.clear()
    monkeypatch.setattr("taskboard.app.os.startfile", started.append, raising=False)
    app.open_all_images_raw(task)
    assert started == [str(real)]
    assert opened_uri == []


async def test_tc_8104_llr_6302_2_image_open_hostile_and_symlink_guards(tmp_path, monkeypatch):
    """TC-8104 (LLR-6302.2): hostile inputs, symlinks, non-strings, and webbrowser.Error never open unsafely or raise."""
    real_svg = tmp_path / "payload.svg"
    real_svg.write_text("<svg onload=alert(1)/>", encoding="utf-8")
    real_png = tmp_path / "good.png"
    real_png.write_bytes(b"\x89PNG\r\n\x1a\n")
    dir_png = tmp_path / "folder.png"
    dir_png.mkdir()

    symlink_refs: list[str] = []
    if os.name != "nt":
        evil_link = tmp_path / "evil.png"
        os.symlink(real_svg, evil_link)
        dangling_png = tmp_path / "dangling.png"
        os.symlink(tmp_path / "absent.png", dangling_png)
        dir_link = tmp_path / "dir_link.png"
        os.symlink(dir_png, dir_link)
        fifo_target = tmp_path / "pipe_target.png"
        os.mkfifo(fifo_target)
        fifo_link = tmp_path / "fifo_link.png"
        os.symlink(fifo_target, fifo_link)
        loop_a = tmp_path / "img_loop_a.png"
        loop_b = tmp_path / "img_loop_b.png"
        os.symlink(loop_b, loop_a)
        os.symlink(loop_a, loop_b)
        symlink_refs.extend([str(evil_link), str(dangling_png), str(dir_link),
                             str(fifo_link), str(loop_a)])

    hostile: list = [
        None,
        123,
        "",
        f"{real_png}\x00.png",
        "\\\\host\\share\\a.png",
        "\\/host/share/a.png",
        " //host/share/a.png",
        "file:/tmp/a.png",
        " FILE:///tmp/a.png",
        str(real_svg),
        str(tmp_path / "missing.png"),
        str(dir_png),
        *symlink_refs,
    ]

    proj = Project("P", "blue")
    proj.images = [str(real_png)] + list(hostile)
    task = Task("T", proj.id, images=[str(real_png)] + list(hostile))
    b = Board([proj], [task], tmp_path / "b.json")
    b.save()
    app = TaskboardApp(board_path=str(b.path))
    app._pinfo_pid = proj.id

    opened: list[str] = []
    monkeypatch.delattr("taskboard.app.os.startfile", raising=False)
    monkeypatch.setattr("taskboard.app.webbrowser.open", lambda u, *a, **k: opened.append(u) or True)

    for ref in hostile:
        app._open_local_image(ref)
    assert opened == [], f"unsafe ref opened: {opened}"

    app.open_all_images_raw(task)
    assert opened == [real_png.resolve().as_uri()], f"task opener leaked unsafe ref: {opened}"

    opened.clear()
    app._pinfo_open_images_raw()
    assert opened == [real_png.resolve().as_uri()], f"project opener leaked unsafe ref: {opened}"

    real_resolve = Path.resolve

    def unc_resolve(self, *a, **k):
        if self == real_png:
            return Path("//attacker/share/good.png")
        return real_resolve(self, *a, **k)

    opened.clear()
    monkeypatch.setattr(Path, "resolve", unc_resolve)
    app._open_local_image(str(real_png))
    assert opened == [], "resolved UNC path was opened"
    monkeypatch.setattr(Path, "resolve", real_resolve)

    def boom(*_a, **_k):
        raise webbrowser.Error("no runnable browser")

    monkeypatch.setattr("taskboard.app.webbrowser.open", boom)
    app._open_local_image(str(real_png))


@pytest.mark.skipif(os.name == "nt", reason="POSIX permission fast-fail test")
def test_tc_8105_llr_6303_1_file_lock_posix_permission_fast_fail(tmp_path, monkeypatch):
    """TC-8105 (LLR-6303.1): POSIX PermissionError raises immediately without waiting LOCK_WAIT."""
    monkeypatch.setattr(boards, "LOCK_WAIT", 1.5, raising=False)

    if hasattr(os, "geteuid") and os.geteuid() != 0:
        ro = tmp_path / "readonly"
        ro.mkdir()
        os.chmod(ro, 0o555)
        try:
            t0 = time.monotonic()
            with pytest.raises(PermissionError):
                with boards.file_lock(ro / "board.json"):
                    pass
            assert time.monotonic() - t0 <= 0.5
        finally:
            os.chmod(ro, 0o755)

    def denied(*_a, **_k):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(boards.os, "open", denied)
    t0 = time.monotonic()
    with pytest.raises(PermissionError, match="Permission denied"):
        with boards.file_lock(tmp_path / "board.json"):
            pass
    elapsed = time.monotonic() - t0
    assert elapsed <= 0.5, f"POSIX PermissionError stalled for {elapsed:.2f}s"


def test_tc_8106_llr_6303_2_file_lock_windows_retries_permission_error(tmp_path, monkeypatch):
    """TC-8106 (LLR-6303.2): on Windows, transient PermissionError retries and succeeds; persistent times out busy."""
    real_os = os
    real_open = os.open
    monkeypatch.setattr(boards, "LOCK_WAIT", 0.25, raising=False)

    class _WinOsProxy:
        name = "nt"

        def __init__(self, opener):
            self.open = opener

        def __getattr__(self, attr):
            return getattr(real_os, attr)

    calls = 0

    def transient_then_ok(path, flags, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise PermissionError(13, "transient unlink race")
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(boards, "os", _WinOsProxy(transient_then_ok))
    with boards.file_lock(tmp_path / "board1.json", "Alpha"):
        pass
    assert calls >= 2, "Windows transient PermissionError was not retried"

    def always_denied(*_a, **_k):
        raise PermissionError(13, "still locked")

    monkeypatch.setattr(boards, "os", _WinOsProxy(always_denied))
    with pytest.raises(OSError, match="Alpha is busy"):
        with boards.file_lock(tmp_path / "board2.json", "Alpha"):
            pass


def test_tc_8107_llr_6304_1_peek_board_single_read_and_non_regular_reject(tmp_path, monkeypatch):
    """TC-8107 (LLR-6304.1): peek_board rejects FIFO/dir/dangling/loop/null without blocking and reads once."""
    good = tmp_path / "good.json"
    Board([Project("P", "blue")], [Task("T", None)], good).save()
    reads = 0
    real_read_text = Path.read_text

    def spy_read_text(self, *a, **k):
        nonlocal reads
        if self == good:
            reads += 1
        return real_read_text(self, *a, **k)

    def forbid_load(*_a, **_k):
        raise AssertionError("peek_board must not delegate to Board.load")

    monkeypatch.setattr(Path, "read_text", spy_read_text)
    monkeypatch.setattr(Board, "load", classmethod(forbid_load))
    peeked = boards.peek_board(good)
    assert not peeked.load_report["file_unreadable"]
    assert len(peeked.tasks) == 1
    assert reads == 1, f"expected 1 read_text, got {reads}"

    d = tmp_path / "adir"
    d.mkdir()
    assert boards.peek_board(d).load_report["file_unreadable"] is True
    assert boards.peek_board(str(tmp_path / "bad\x00.json")).load_report["file_unreadable"] is True

    if os.name != "nt":
        dangling = tmp_path / "dangling.json"
        os.symlink(tmp_path / "never_here.json", dangling)
        assert boards.peek_board(dangling).load_report["file_unreadable"] is True
        assert not (tmp_path / "never_here.json").exists()

        loop_a = tmp_path / "loop_a.json"
        loop_b = tmp_path / "loop_b.json"
        os.symlink(loop_b, loop_a)
        os.symlink(loop_a, loop_b)
        assert boards.peek_board(loop_a).load_report["file_unreadable"] is True

        fifo = tmp_path / "pipe.json"
        os.mkfifo(fifo)
        fifo_link = tmp_path / "pipe_link.json"
        os.symlink(fifo, fifo_link)
        for target in (fifo, fifo_link):
            snippet = (
                "import json, time; from taskboard import boards; "
                f"t0 = time.monotonic(); b = boards.peek_board({str(target)!r}); "
                "print(json.dumps({'u': b.load_report['file_unreadable'], 'dt': time.monotonic() - t0}))"
            )
            try:
                res = _run_py_snippet(snippet, timeout=0.8)
            except subprocess.TimeoutExpired:
                pytest.fail(f"peek_board blocked on {target.name}")
            assert res.returncode == 0, res.stderr
            data = json.loads(res.stdout.strip().splitlines()[-1])
            assert data["u"] is True
            assert data["dt"] <= 0.5


async def test_tc_8108_llr_6304_2_board_load_non_regular_and_warn_copy(tmp_path):
    """TC-8108 (LLR-6304.2): Board.load rejects FIFO/dir/dangling/loop/null without seeding or backup; honest warning."""
    d = tmp_path / "adir"
    d.mkdir()
    b_dir = Board.load(d)
    assert b_dir.load_report["file_unreadable"] is True
    assert b_dir.load_report["backup"] is None

    b_null = Board.load(str(tmp_path / "bad\x00.json"))
    assert b_null.load_report["file_unreadable"] is True
    assert b_null.load_report["backup"] is None

    if os.name != "nt":
        target_missing = tmp_path / "must_not_be_seeded.json"
        dangling = tmp_path / "dangling_load.json"
        os.symlink(target_missing, dangling)
        b_dang = Board.load(dangling)
        assert b_dang.load_report["file_unreadable"] is True
        assert b_dang.load_report["backup"] is None
        assert not target_missing.exists(), "Board.load seeded through a dangling symlink"

        loop_a = tmp_path / "load_loop_a.json"
        loop_b = tmp_path / "load_loop_b.json"
        os.symlink(loop_b, loop_a)
        os.symlink(loop_a, loop_b)
        b_loop = Board.load(loop_a)
        assert b_loop.load_report["file_unreadable"] is True
        assert b_loop.load_report["backup"] is None

        fifo = tmp_path / "load_fifo.json"
        os.mkfifo(fifo)
        fifo_link = tmp_path / "load_fifo_link.json"
        os.symlink(fifo, fifo_link)
        for target in (fifo, fifo_link):
            snippet = (
                "import json, time; from taskboard.models import Board; "
                f"t0 = time.monotonic(); b = Board.load({str(target)!r}); "
                "print(json.dumps({'u': b.load_report['file_unreadable'], "
                "'bk': b.load_report['backup'], 'dt': time.monotonic() - t0}))"
            )
            try:
                res = _run_py_snippet(snippet, timeout=0.8)
            except subprocess.TimeoutExpired:
                pytest.fail(f"Board.load blocked on {target.name}")
            assert res.returncode == 0, res.stderr
            data = json.loads(res.stdout.strip().splitlines()[-1])
            assert data["u"] is True
            assert data["bk"] is None
            assert data["dt"] <= 0.5
            assert not target.with_name(target.name + ".corrupt").exists()

    b = Board([], [], tmp_path / "ok.json")
    b.save()
    app = TaskboardApp(board_path=str(b.path))
    seen: list[str] = []
    app.notify = lambda msg, **kw: seen.append(str(msg))
    app.board._load_report = {"file_unreadable": True, "backup": None,
                              "projects_rescued": 0, "tasks_rescued": 0}
    app._warn_if_rescued()
    assert len(seen) == 1
    assert "unreadable" in seen[0].lower()
    assert "a copy was kept at" not in seen[0].lower()


def test_tc_8109_llr_6304_3_quarantine_corrupt_file_guards(tmp_path, monkeypatch):
    """TC-8109 (LLR-6304.3): _quarantine_corrupt_file rejects FIFO/dir/0-byte/null/existing-backup and cleans write errors."""
    d = tmp_path / "adir"
    d.mkdir()
    assert models._quarantine_corrupt_file(d) is None
    assert not (tmp_path / "adir.corrupt").exists()
    assert models._quarantine_corrupt_file(Path(str(tmp_path / "x\x00.json"))) is None

    empty = tmp_path / "empty.json"
    empty.write_bytes(b"")
    assert models._quarantine_corrupt_file(empty) is None
    assert not (tmp_path / "empty.json.corrupt").exists()

    corrupt = tmp_path / "bad.json"
    corrupt.write_bytes(b"{ broken json bytes")
    backup = models._quarantine_corrupt_file(corrupt)
    assert backup == tmp_path / "bad.json.corrupt"
    assert backup.read_bytes() == b"{ broken json bytes"

    # Existing regular .corrupt must be preserved (returns None)
    corrupt.write_bytes(b"{ newer broken bytes")
    assert models._quarantine_corrupt_file(corrupt) is None
    assert backup.read_bytes() == b"{ broken json bytes"

    # Failed open (PermissionError before creating backup) must NOT unlink pre-existing backup
    real_open = builtins.open

    def deny_backup_open(path, mode="r", *a, **k):
        if str(path) == str(backup) and mode == "xb":
            raise PermissionError(13, "denied")
        return real_open(path, mode, *a, **k)

    monkeypatch.setattr(builtins, "open", deny_backup_open)
    assert models._quarantine_corrupt_file(corrupt) is None
    assert backup.exists() and backup.read_bytes() == b"{ broken json bytes"
    monkeypatch.setattr(builtins, "open", real_open)

    # Write failure AFTER creating backup must unlink the partial backup
    corrupt3 = tmp_path / "bad3.json"
    corrupt3.write_bytes(b"{ broken3")
    backup3 = tmp_path / "bad3.json.corrupt"

    class _FailWriter:
        def __init__(self, real_f):
            self._f = real_f

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self._f.close()
            return False

        def write(self, _data):
            raise OSError("disk full")

    def fail_write_open(path, mode="r", *a, **k):
        f = real_open(path, mode, *a, **k)
        if str(path) == str(backup3) and mode == "xb":
            return _FailWriter(f)
        return f

    monkeypatch.setattr(builtins, "open", fail_write_open)
    assert models._quarantine_corrupt_file(corrupt3) is None
    assert not backup3.exists(), "partial backup was left behind after write error"
    monkeypatch.setattr(builtins, "open", real_open)

    if os.name != "nt":
        corrupt2 = tmp_path / "bad2.json"
        corrupt2.write_bytes(b"{ broken2")
        outside = tmp_path / "outside_target.txt"
        os.symlink(outside, tmp_path / "bad2.json.corrupt")
        assert models._quarantine_corrupt_file(corrupt2) is None
        assert not outside.exists(), "quarantine followed a dangling backup symlink"

        fifo = tmp_path / "q_fifo.json"
        os.mkfifo(fifo)
        snippet = (
            "import json; from pathlib import Path; from taskboard import models; "
            f"res = models._quarantine_corrupt_file(Path({str(fifo)!r})); "
            "print(json.dumps({'bk': str(res) if res else None}))"
        )
        try:
            proc = _run_py_snippet(snippet, timeout=0.8)
        except subprocess.TimeoutExpired:
            pytest.fail("_quarantine_corrupt_file blocked on POSIX FIFO")
        assert proc.returncode == 0, proc.stderr
        assert json.loads(proc.stdout.strip().splitlines()[-1])["bk"] is None
        assert not (tmp_path / "q_fifo.json.corrupt").exists()


async def test_tc_8110_llr_6304_4_file_state_tags_and_lens_non_regular(tmp_path, monkeypatch):
    """TC-8110 (LLR-6304.4): file_state, tags_in_use, lens._read_board_path, and lens jump reject non-regular files."""
    reg = tmp_path / "reg.json"
    Board([Project("P", "blue", tags=["ops"])], [], reg).save()
    adir = tmp_path / "adir"
    adir.mkdir()

    assert boards.file_state(reg) == ""
    assert boards.file_state(tmp_path / "nope.json") == "file missing"
    assert boards.file_state(adir) == "file unreadable"
    assert boards.file_state(str(tmp_path / "x\x00.json")) == "file unreadable"

    with pytest.raises(OSError) as exc_dir:
        lens._read_board_path(adir)
    assert not isinstance(exc_dir.value, FileNotFoundError)

    with pytest.raises((OSError, ValueError)):
        lens._read_board_path(str(tmp_path / "x\x00.json"))

    if os.name != "nt":
        dangling = tmp_path / "dangling_state.json"
        os.symlink(tmp_path / "missing_target.json", dangling)
        assert boards.file_state(dangling) == "file unreadable"
        with pytest.raises(OSError) as exc_dang:
            lens._read_board_path(dangling)
        assert not isinstance(exc_dang.value, FileNotFoundError), \
            "dangling symlink raised FileNotFoundError (would be misclassified as missing)"

        loop_dir_a = tmp_path / "loop_dir_a"
        loop_dir_b = tmp_path / "loop_dir_b"
        os.symlink(loop_dir_b, loop_dir_a)
        os.symlink(loop_dir_a, loop_dir_b)
        assert boards.file_state(loop_dir_a / "board.json") == "file unreadable"
        assert boards.file_state(loop_dir_a) == "file unreadable"

        fifo = tmp_path / "state_fifo.json"
        os.mkfifo(fifo)
        fifo_link = tmp_path / "state_fifo_link.json"
        os.symlink(fifo, fifo_link)
        assert boards.file_state(fifo) == "file unreadable"
        assert boards.file_state(fifo_link) == "file unreadable"

        for target in (fifo, fifo_link):
            snippet_lens = (
                "import json, time; from taskboard import lens; "
                "t0 = time.monotonic(); "
                "err = None\n"
                "try:\n"
                f"    lens._read_board_path({str(target)!r})\n"
                "except OSError as e:\n"
                "    err = type(e).__name__\n"
                "print(json.dumps({'err': err, 'dt': time.monotonic() - t0}))"
            )
            try:
                proc = _run_py_snippet(snippet_lens, timeout=0.8)
            except subprocess.TimeoutExpired:
                pytest.fail(f"lens._read_board_path blocked on {target.name}")
            assert proc.returncode == 0, proc.stderr
            data = json.loads(proc.stdout.strip().splitlines()[-1])
            assert data["err"] is not None and data["err"] != "FileNotFoundError"
            assert data["dt"] <= 0.5

        snippet_tags = (
            "import json, time; from pathlib import Path; "
            "from taskboard.app import TaskboardApp; from taskboard.boards import BoardEntry, Registry; "
            "from taskboard.models import Board; "
            f"b = Board.load({str(reg)!r}); "
            f"app = TaskboardApp(board_path={str(reg)!r}); "
            f"app.registry = Registry(Path({str(tmp_path / 'boards.json')!r}), "
            f"[BoardEntry('main', 'Main', 'blue', {str(reg)!r}), "
            f"BoardEntry('fifo', 'Pipe', 'red', {str(fifo)!r}), "
            f"BoardEntry('flnk', 'PipeLink', 'red', {str(fifo_link)!r}), "
            f"BoardEntry('nul', 'Null', 'red', {str(tmp_path / 'x\\x00.json')!r})]); "
            "app.board_id = 'main'; "
            "t0 = time.monotonic(); tags = app.tags_in_use(b); "
            "print(json.dumps({'tags': tags, 'dt': time.monotonic() - t0}))"
        )
        try:
            proc = _run_py_snippet(snippet_tags, timeout=1.0)
        except subprocess.TimeoutExpired:
            pytest.fail("tags_in_use blocked on POSIX FIFO")
        assert proc.returncode == 0, proc.stderr
        tdata = json.loads(proc.stdout.strip().splitlines()[-1])
        assert tdata["tags"] == [["ops", 1]]
        assert tdata["dt"] <= 0.5

        # action_details lens jump refuses FIFO and missing file via file_state before _read_board_path
        from taskboard.boards import BoardEntry, Registry
        from taskboard.lens import Origin
        app = TaskboardApp(board_path=str(reg))
        app.registry = Registry(
            tmp_path / "boards.json",
            [BoardEntry("main", "Main", "blue", str(reg)),
             BoardEntry("pipe", "Pipe", "red", str(fifo)),
             BoardEntry("gone", "Gone", "red", str(tmp_path / "missing.json"))],
        )
        app.board_id = "main"
        app.lens_tag = "ops"
        t_foreign = Task("Remote", None)
        app._lens_home_board = app.board
        app.board = Board([], [t_foreign], reg)
        app.selected_task_id = t_foreign.id
        called_read = []
        monkeypatch.setattr("taskboard.app._read_board_path", lambda p: called_read.append(p))
        msgs: list[str] = []
        app.notify = lambda msg, **kw: msgs.append(str(msg))

        rec_pipe = Origin("pipe", "Pipe", "red", False, "orig-1")
        app.board._origin = {t_foreign.id: rec_pipe}
        monkeypatch.setattr("taskboard.app.origin", lambda _b, _t: rec_pipe)
        app.action_details()
        assert called_read == [], "lens jump called _read_board_path on FIFO"
        assert msgs == ["Pipe: file unreadable"], msgs

        msgs.clear()
        rec_gone = Origin("gone", "Gone", "red", False, "orig-2")
        app.board._origin = {t_foreign.id: rec_gone}
        monkeypatch.setattr("taskboard.app.origin", lambda _b, _t: rec_gone)
        app.action_details()
        assert called_read == []
        assert msgs == ["Gone: file missing"], msgs

        # Verify lens.sources reports dangling symlink as "unreadable", not "missing"
        app_src = TaskboardApp(board_path=str(reg))
        app_src.registry = Registry(
            tmp_path / "boards2.json",
            [BoardEntry("main", "Main", "blue", str(reg)),
             BoardEntry("dang", "Dang", "red", str(dangling))],
        )
        app_src.board_id = "main"
        srcs = {row[0]: row[4] for row in lens.sources(app_src)}
        assert srcs["dang"] == "unreadable", srcs
