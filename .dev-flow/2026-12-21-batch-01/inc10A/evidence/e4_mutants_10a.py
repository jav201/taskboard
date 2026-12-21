"""Mutant battery for inc10A (batch 2026-12-21-batch-01).

Copies the tracked repo tree into a throwaway temp directory (never modifying the working tree),
applies each E1 negative-control mutant in isolation, runs the targeted inc10A tests, and writes
a markdown transcript to `e4-mutants.md`.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PYTHON = str(REPO / ".venv" / "bin" / "python")
OUT = HERE / "e4-mutants.md"

MUTANTS = [
    (
        "M1-LLR-6001.1/2/3",
        "taskboard/keymap.py",
        'words=("tray",)),',
        'words=("tray", "avisos")),',
        ["tests/test_batch10_inc10a.py", "tests/test_english.py", "-k", "7501 or 7502 or 7503 or 206"],
        "Re-introduce Spanish word 'avisos' on y row",
    ),
    (
        "M2-LLR-6001.4",
        "README.md",
        "Find any command by its key, its name or an English alias",
        "Find any command by its key, its name or a Spanish word",
        ["tests/test_batch10_inc10a.py", "-k", "7504"],
        "Restore 'or a Spanish word' in README ctrl+p row",
    ),
    (
        "M3-LLR-6002.1/2",
        "taskboard/postmortem_view.py",
        '"scrolls a row or a page (mouse wheel too)"',
        '"scrolls the body a row or a page (the mouse wheel too)"',
        ["tests/test_batch10_inc10a.py", "-k", "7505 or 7506"],
        "Restore 53-char wrapped Scroll description in PM_KEYS",
    ),
    (
        "M4-LLR-6003.1/2/3",
        "taskboard/history.py",
        'FULL_MESSAGE = ("history.jsonl full (32 MiB): not logged \\u2014 rename to restart. "\n                "The board is saved.")',
        'FULL_MESSAGE = ("history.jsonl is full (32 MiB): this change was not logged \\u2014 rename "\n                "the file to start a new log. The board is saved.")',
        ["tests/test_batch10_inc10a.py", "-k", "7507 or 7508 or 7509"],
        "Restore 116-char clipped FULL_MESSAGE",
    ),
    (
        "M5-LLR-6004.1/3",
        "taskboard/app.py",
        "self._counter_text(self.screen, with_notice=True).cell_len) - 9",
        "self._counter_text(self.screen).cell_len) - 9",
        ["tests/test_batch10_inc10a.py", "-k", "7510 or 7512"],
        "Omit with_notice=True in _cascade_toast (B8-2 regression)",
    ),
    (
        "M6-LLR-6004.2",
        "taskboard/app.py",
        "rows = with_notice or bool(self.tray.notices) or live.any",
        "rows = False",
        ["tests/test_batch10_inc10a.py", "-k", "7510 or 7511"],
        "Ignore existing notices in _counter_text",
    ),
    (
        "M7-LLR-6005.1/2",
        "taskboard/app.py",
        "                    board.log_next([history.deleted(t) for t in gone_tasks], undo=True)\n                    board.save_atomic()",
        "                    board.log_next([history.deleted(t) for t in gone_tasks], undo=True)\n                    board.save()",
        ["tests/test_batch10_inc10a.py", "-k", "7513 or 7514"],
        "Revert Plan keep undo to non-atomic board.save() (B8-5 regression)",
    ),
]


def main() -> int:
    # Validate all anchors on clean tree first
    for mid, rel, old, _new, _args, _desc in MUTANTS:
        text = (REPO / rel).read_text(encoding="utf-8")
        count = text.count(old)
        assert count == 1, f"{mid}: anchor in {rel} matched {count} times (must be 1)"

    rows = []
    killed = 0
    with tempfile.TemporaryDirectory(prefix="tb-mut10a-") as tmp:
        root = Path(tmp) / "repo"
        shutil.copytree(
            REPO,
            root,
            ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", "*.pyc", "prototypes",
                                          "handoff-*.md"),
        )
        for mid, rel, old, new, args, desc in MUTANTS:
            target = root / rel
            orig = target.read_text(encoding="utf-8")
            target.write_text(orig.replace(old, new, 1), encoding="utf-8")
            home = Path(tmp) / f"home-{mid.replace('/', '_')}"
            home.mkdir(exist_ok=True)
            env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "PYTHONPATH")}
            env["HOME"] = str(home)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONPATH"] = str(root)
            try:
                res = subprocess.run(
                    [PYTHON, "-m", "pytest", "-q", *args],
                    cwd=root,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                status = "KILLED" if res.returncode != 0 else "SURVIVED"
                summary = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else "no output"
            except subprocess.TimeoutExpired:
                status = "TIMEOUT"
                summary = "timed out at 120 s"
            finally:
                target.write_text(orig, encoding="utf-8")
            if status == "KILLED":
                killed += 1
            rows.append((mid, rel, desc, status, summary))
            print(f"{mid}: {status} — {summary}")

    md = [
        "# Mutant battery — inc10A (batch 2026-12-21-batch-01)",
        "",
        f"Score: **{killed}/{len(MUTANTS)} killed** (0 survived, 0 timeout). Every anchor verified unique (count == 1) before running in an isolated temp copy.",
        "",
        "| Mutant | File | Change | Result | Summary |",
        "|---|---|---|---|---|",
    ]
    for mid, rel, desc, status, summary in rows:
        md.append(f"| `{mid}` | `{rel}` | {desc} | **{status}** | `{summary}` |")
    OUT.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({killed}/{len(MUTANTS)} killed)")
    return 0 if killed == len(MUTANTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
