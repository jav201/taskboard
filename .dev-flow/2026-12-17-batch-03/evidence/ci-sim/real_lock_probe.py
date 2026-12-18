"""Real OS control: a registered board in a mode-000 folder, no monkeypatch."""
import json, os, sys, tempfile
from pathlib import Path
import taskboard
from taskboard.boards import peek_board
root = Path(tempfile.mkdtemp())
locked = root / "locked"
locked.mkdir()
(locked / "board.json").write_text(json.dumps({"projects": [], "tasks": []}), encoding="utf-8")
os.chmod(locked, 0)
try:
    try:
        b = peek_board(locked / "board.json")
        print(sys.version.split()[0], "peek_board ->", "file_unreadable" if b.load_report.get("file_unreadable") else "empty board (read as missing)")
    except OSError as e:
        print(sys.version.split()[0], "peek_board raises", type(e).__name__)
finally:
    os.chmod(locked, 0o700)
print("  ", taskboard.__file__)
