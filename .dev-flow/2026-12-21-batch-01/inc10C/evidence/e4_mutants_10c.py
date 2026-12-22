"""Mutant battery for inc10C (batch 2026-12-21-batch-01).

Copies the tracked repo tree into a throwaway temp directory (never modifying the working tree),
applies each E1 negative-control mutant in isolation, runs the targeted inc10C tests, and writes
a markdown transcript to `e4-mutants.md`.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PYTHON = str(REPO / ".venv" / "bin" / "python")
OUT = HERE / "e4-mutants.md"

MUTANTS = [
    (
        "M1-LLR-6020.1a",
        "taskboard/models.py",
        "            keep = [x for x in wanted if not ((reach >> idx[x]) & 1)]",
        "            keep = wanted",
        ["tests/test_batch10_inc10c.py", "-k", "7700"],
        "Drop cycle elimination in migrate_links",
    ),
    (
        "M2-LLR-6020.1b",
        "taskboard/models.py",
        "                if not (wanted_done & ~reach):\n                    break",
        "                break",
        ["tests/test_batch10_inc10c.py", "-k", "7700"],
        "Exit reverse-BFS unconditionally after 1 hop (misses 3-hop cycle)",
    ),
    (
        "M3-LLR-6020.2",
        "taskboard/models.py",
        "        wanted = [x for x in live if not open_flag[idx[x]] or x == blocker]",
        "        wanted = [x for x in live if not is_open(board, by_id[x]) or x == blocker]",
        ["tests/test_batch10_inc10c.py", "-k", "7700"],
        "Call is_open per edge instead of precomputed open_flag (O(E) regression)",
    ),
    (
        "M4-LLR-6021.1",
        "taskboard/app.py",
        "        if action in SCREEN_KEYS:",
        '        if action in ("agenda_all", "people_directory", "marks_manager", "added_list", "capture"):',
        ["tests/test_batch10_inc10c.py", "-k", "7702"],
        "Re-inline duplicated 5-tuple in TaskboardApp.check_action (E5-B9-3)",
    ),
    (
        "M5-LLR-6021.2",
        "taskboard/modals.py",
        "        self._need = max([ln._prefix.cell_len + cell_len(ln._tail) for ln in lines\n                          if not ln._tail.endswith(MILESTONE_CLASS_SUFFIX)]",
        "        self._need = max([ln._prefix.cell_len + cell_len(ln._tail) for ln in lines]",
        ["tests/test_batch10_inc10c.py", "-k", "7703"],
        "Drop MILESTONE_CLASS_SUFFIX filter in HelpModal._need (E5-B9-4)",
    ),
    (
        "M6-LLR-6021.3",
        "taskboard/models.py",
        "def fold_text(text: str) -> str:\n    \"\"\"Public accent-dropping casefold for query matching (E5-B9-5, LLR-6021.3).\"\"\"\n    return _fold(text).casefold()",
        "def fold_text(text: str) -> str:\n    \"\"\"Public accent-dropping casefold for query matching (E5-B9-5, LLR-6021.3).\"\"\"\n    return _fold(text)",
        ["tests/test_batch10_inc10c.py", "-k", "7704"],
        "Drop .casefold() in models.fold_text (breaks Strasse parity)",
    ),
    (
        "M7-LLR-6022.1",
        "taskboard/history.py",
        '    "entry_removed": ("kind", "project", "stage", "entry", "parent", "from", "to"),\n}',
        '    "entry_removed": ("kind", "project", "stage", "entry", "parent", "from", "to"),\n}\nKINDS = {k: keys + ("at",) for k, keys in KIND_KEYS.items()}',
        ["tests/test_batch10_inc10c.py", "-k", "7705"],
        "Re-introduce unused KINDS dict in history.py (E5-B9-5)",
    ),
    (
        "M8-LLR-6022.2",
        "taskboard/history.py",
        "    HISTORY_ERROR = text\n    LAST_FAILURE = text\n    FAILURES += 1",
        "    try:\n        HISTORY_ERROR = text\n        LAST_FAILURE = text\n        FAILURES += 1\n    except Exception:\n        pass",
        ["tests/test_batch10_inc10c.py", "-k", "7706"],
        "Re-introduce dead try/except in history.note_failure (E5-B9-5)",
    ),
    (
        "M9-LLR-6023.1",
        "tests/test_boards_backlog_round.py",
        '    if os.path.normcase("A") == os.path.normcase("a"):\n        assert boards.open_elsewhere(Path(str(p).upper()), a) == [NOW]',
        '    if True:\n        assert boards.open_elsewhere(Path(str(p).upper()), a) == [NOW]',
        ["tests/test_batch10_inc10c.py", "-k", "7707"],
        "Restore unconditional uppercase path alias check on POSIX (TC-2409)",
    ),
    (
        "M10-LLR-6024.1",
        "tests/test_present_milestone_row_at.py",
        '    gold_native = gold_all["deck_app" if os.linesep == "\\r\\n" else "deck_l0"]',
        '    gold_native = gold_all["deck_app"]',
        ["tests/test_batch10_inc10c.py", "-k", "7708"],
        "Compare Linux LF raw bytes directly to Windows CRLF deck_app (AT-4656)",
    ),
]


def main() -> int:
    for mid, rel, old, _new, _args, _desc in MUTANTS:
        text = (REPO / rel).read_text(encoding="utf-8")
        count = text.count(old)
        assert count == 1, f"{mid}: anchor in {rel} matched {count} times (must be 1)"

    rows = []
    killed = 0
    with tempfile.TemporaryDirectory(prefix="tb-mut10c-") as tmp:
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
        "# Mutant battery — inc10C (batch 2026-12-21-batch-01)",
        "",
        f"Score: **{killed}/{len(MUTANTS)} killed** ({len(MUTANTS) - killed} survived/timeout). Every anchor verified unique (count == 1) before running in an isolated temp copy.",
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
