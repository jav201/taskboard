"""Mutant battery for inc10B (batch 2026-12-21-batch-01).

Copies the tracked repo tree into a throwaway temp directory (never modifying the working tree),
applies each E1 negative-control mutant in isolation, runs the targeted inc10B tests, and writes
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
        "M1-LLR-6010.1",
        "taskboard/views.py",
        "    age = max(0, models._workdays_between(opened, today, cal_use)) if opened is not None else 0",
        "    age = max(0, (today - opened).days) if opened is not None else 0",
        ["tests/test_batch10_inc10b.py", "-k", "7600"],
        "Use calendar days in _roadblock_row open age",
    ),
    (
        "M2-LLR-6010.2",
        "taskboard/views.py",
        "    age = max(0, models._workdays_between(opened, today, cal_use)) if opened is not None else 0",
        "    age = models._workdays_between(opened, today, cal_use) if opened is not None else 0",
        ["tests/test_batch10_inc10b.py", "-k", "7601"],
        "Drop max(0, ...) clamp on future opened date in _roadblock_row",
    ),
    (
        "M3-LLR-6011.1",
        "taskboard/strip.py",
        "        days = max(0, models._workdays_between(opened, today, cal)) if opened is not None else 0",
        "        days = max(0, (today - opened).days) if opened is not None else 0",
        ["tests/test_batch10_inc10b.py", "-k", "7602"],
        "Use calendar days in strip.echo_entry resolve echo",
    ),
    (
        "M4-LLR-6011.2",
        "taskboard/strip.py",
        "        days = max(0, models._workdays_between(opened, today, cal)) if opened is not None else 0",
        "        days = models._workdays_between(opened, today, cal) if opened is not None else 0",
        ["tests/test_batch10_inc10b.py", "-k", "7603"],
        "Drop max(0, ...) clamp on future rb.at in strip.echo_entry",
    ),
    (
        "M5-LLR-6012.1",
        "taskboard/views.py",
        "        return max(0, models._workdays_between(o, r, cal_use)) if (o is not None and r is not None) else 0",
        "        return (r - o).days if (o is not None and r is not None) else 0",
        ["tests/test_batch10_inc10b.py", "-k", "7604"],
        "Use calendar days for RETRO roadblock held time",
    ),
    (
        "M6-LLR-6012.2",
        "taskboard/views.py",
        "            slip = models._workdays_between(end, closed, cal_use)\n            if slip > 0:",
        "            slip = models._workdays_between(end, closed, cal_use)\n            if slip >= 0:",
        ["tests/test_batch10_inc10b.py", "-k", "7605"],
        "Emit 0-wd late-stage line for weekend-only stage close in RETRO",
    ),
    (
        "M7-LLR-6012.3",
        "taskboard/views.py",
        "                return max(0, models._workdays_between(o, r, pcal))\n            pick = max(blocks, key=held)",
        "                return (r - o).days\n            pick = max(blocks, key=held)",
        ["tests/test_batch10_inc10b.py", "-k", "7606"],
        "Rank THREAD all-resolved fallback by calendar days instead of wd",
    ),
    (
        "M8-LLR-6013.1a",
        "taskboard/views.py",
        "                if b >= a:\n                    closed[phase].append(models._workdays_between(a, b, cal_use))",
        "                if b >= a:\n                    closed[phase].append((b - a).days)",
        ["tests/test_batch10_inc10b.py", "-k", "7607"],
        "Count FLOW cycle times in calendar days instead of working days",
    ),
    (
        "M9-LLR-6013.1b",
        "taskboard/views.py",
        "        if vals:\n            result[phase] = (plan._median(vals), 0)",
        "        if vals:\n            _s = sorted(vals)\n            result[phase] = (_s[len(_s) // 2] if len(_s) % 2 else (_s[len(_s) // 2 - 1] + _s[len(_s) // 2]) // 2, 0)",
        ["tests/test_batch10_inc10b.py", "-k", "7607"],
        "Round even-count FLOW median down instead of half-up (plan._median)",
    ),
    (
        "M10-LLR-6013.2",
        "taskboard/views.py",
        '            out.append((c("3wd", "ink"), "median working days in phase (closed)"))',
        '            out.append((c("3.5d", "ink"), "median days in phase (closed intervals)"))',
        ["tests/test_batch10_inc10b.py", "-k", "7608"],
        "Restore old 3.5d legend row for FLOW view",
    ),
    (
        "M11-LLR-6013.3",
        "taskboard/views.py",
        "                a, b = start.date(), end.date()\n                if b >= a:",
        "                a, b = start.date(), end.date()\n                if True:",
        ["tests/test_batch10_inc10b.py", "-k", "7609"],
        "Accept negative FLOW intervals (end < start)",
    ),
    (
        "M12-LLR-6014.1",
        "taskboard/lens.py",
        "            if rec is not None and not rec.own:\n                cal = self.board_calendars.get(rec.board_id)",
        "            if False and rec is not None and not rec.own:\n                cal = self.board_calendars.get(rec.board_id)",
        ["tests/test_batch10_inc10b.py", "-k", "7610"],
        "Return open board calendar unconditionally in LensBoard.calendar_for",
    ),
    (
        "M13-LLR-6014.2",
        "taskboard/views.py",
        "    if cal_for is not None and project_id is not None:\n        return cal_for(project_id)",
        "    if False and cal_for is not None and project_id is not None:\n        return cal_for(project_id)",
        ["tests/test_batch10_inc10b.py", "-k", "7611"],
        "Ignore LensBoard.calendar_for in _board_cal_for (B9-3 regression)",
    ),
    (
        "M14-LLR-6015.1",
        "taskboard/lens.py",
        "        super().__init__(projects, tasks, open_board.path,\n                         settings=open_board.settings, phases=phases,\n                         _baseline=False)",
        "        super().__init__(projects, tasks, open_board.path,\n                         settings=open_board.settings, phases=phases)",
        ["tests/test_batch10_inc10b.py", "-k", "7612"],
        "Omit _baseline=False in LensBoard.__init__ (B9-5 regression)",
    ),
    (
        "M15-LLR-6015.2",
        "taskboard/lens.py",
        "        self.open_board.log_next(records, undo=undo)",
        "        super().log_next(records, undo=undo)",
        ["tests/test_batch10_inc10b.py", "-k", "7613"],
        "Strand log_next queue on LensBoard instead of delegating (B9-5 regression)",
    ),
    (
        "M16-LLR-6015.3",
        "taskboard/views.py",
        "    if cal is None:\n        cal = models.default_calendar()",
        '    if cal is None:\n        cal = models.board_calendar(models.Board([], [], Path("")))',
        ["tests/test_batch10_inc10b.py", "-k", "7614"],
        "Restore throwaway Board construction in silent_wd(cal=None) (E5-B9-5 regression)",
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
    with tempfile.TemporaryDirectory(prefix="tb-mut10b-") as tmp:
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
        "# Mutant battery — inc10B (batch 2026-12-21-batch-01)",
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
