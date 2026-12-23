"""Mutant battery for Batch 12 inc12B (app.py, plan_view.py, postmortem.py, and CI test helpers).

Each mutant injects one targeted regression for one inc12B LLR negative control with strict
backup/restore inside try/finally so the working tree stays clean.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
APP = ROOT / "taskboard/app.py"
PLAN_VIEW = ROOT / "taskboard/plan_view.py"
POSTMORTEM = ROOT / "taskboard/postmortem.py"
REPORT_CLI = ROOT / "tests/test_report_cli.py"
MILESTONE_AT = ROOT / "tests/test_milestone_row_at.py"
TEST = "tests/test_batch12_inc12b.py"

MUTANTS: list[tuple[str, Path, list[tuple[str, str]], str]] = [
    (
        "M01-LLR-6210.1-flush-timer-write",
        APP,
        [(
            "        if self._timer is not None:\n"
            "            self._timer.stop()\n"
            "            self._timer = None\n"
            "        self._saved = res.pad",
            "        self._saved = res.pad",
        )],
        "test_tc_8030_capture_flush_cancels_pending_timer",
    ),
    (
        "M02-LLR-6210.1-flush-timer-noop",
        APP,
        [(
            "        if not self._unsaved():\n"
            "            if self._timer is not None:\n"
            "                self._timer.stop()\n"
            "                self._timer = None\n"
            "            return True",
            "        if not self._unsaved():\n"
            "            return True",
        )],
        "test_tc_8030_capture_flush_cancels_pending_timer",
    ),
    (
        "M03-LLR-6210.2-flush-oserror",
        APP,
        [(
            "        except OSError as e:\n"
            "            self.notify(f\"inbox.json could not be saved: {e}\", title=\"Capture\",\n"
            "                        severity=\"warning\", timeout=15, markup=False)\n"
            "            return False",
            "        except OSError as e:\n"
            "            self.notify(f\"inbox.json could not be saved: {e}\", title=\"Capture\",\n"
            "                        severity=\"warning\", timeout=15, markup=False)\n"
            "            return True",
        )],
        "test_tc_8031_capture_flush_oserror_preserves_unsaved_and_recovery",
    ),
    (
        "M04-LLR-6211.1-mixed-dates",
        REPORT_CLI,
        [(
            '    assert len(found) == 1, f"expected 1 consistent report date in {names!r}, got {sorted(found)}"',
            '    assert len(found) >= 1, f"expected 1 consistent report date in {names!r}, got {sorted(found)}"',
        )],
        "test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today",
    ),
    (
        "M05-LLR-6211.1-bracket",
        REPORT_CLI,
        [(
            '    assert day in allowed, f"report date {day!r} outside invocation bracket {sorted(allowed)}"',
            '    assert True',
        )],
        "test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today",
    ),
    (
        "M06-LLR-6212.1-no-stop",
        PLAN_VIEW,
        [(
            "        self._layout()\n"
            "        if self._idle is not None:\n"
            "            self._idle.stop()\n"
            "            self._idle = None",
            "        self._layout()\n"
            "        if self._idle is not None:\n"
            "            self._idle = None",
        )],
        "test_tc_8034_plan_view_burst_debounce_deterministic_under_stall",
    ),
    (
        "M07-LLR-6213.1-no-pause",
        MILESTONE_AT,
        [(
            "    await pilot.resize_terminal(*grown)\n"
            "    await pilot.pause()          # settle #viewport height before repaint (inc12B, LLR-6213.1)\n"
            "    for _ in range(10):\n"
            "        if app.query_one(\"#viewport\").size.height >= target_vp_h:\n"
            "            break\n"
            "        await pilot.pause(0.01)\n"
            "    assert app.query_one(\"#viewport\").size.height >= target_vp_h, (\n"
            "        app.query_one(\"#viewport\").size.height, target_vp_h,\n"
            "    )\n"
            "    app.refresh_view()",
            "    await pilot.resize_terminal(*grown)\n"
            "    app.refresh_view()",
        )],
        "test_tc_8035_milestone_board_frame_settles_viewport_before_refresh",
    ),
    (
        "M08-LLR-6214.1-day-by-day",
        POSTMORTEM,
        [
            ("        self.lo = lo\n", "        self.lo = lo\n        self._cal = cal\n"),
            (
                "        return self.cum[b.toordinal() - self.lo + 1] - self.cum[a.toordinal() - self.lo + 1]\n",
                "        return dates.workdays_between(a, b, self._cal)\n",
            ),
        ],
        "test_tc_8036_postmortem_load_deterministic_op_counts",
    ),
    (
        "M09-LLR-6214.2-wide-rescan",
        POSTMORTEM,
        [(
            '            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(counts.get(mon, [0] * len(kinds)))))\n',
            "            sc = [0] * len(kinds)\n"
            "            for e in es:\n"
            "                dd = days(e.at)\n"
            "                if dd is not None and mon <= dd < mon + timedelta(days=7):\n"
            "                    sc[kinds.index(e.kind)] += 1\n"
            '            weeks.append(WeekRow(f"{y}-W{w:02d}", mon, tuple(sc)))\n',
        )],
        "test_tc_8037_postmortem_wide_deterministic_op_counts",
    ),
]


def run() -> int:
    rows = []
    killed = survived = 0
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for mid, fpath, edits, kexpr in MUTANTS:
        orig = fpath.read_text(encoding="utf-8")
        mut = orig
        for old, new in edits:
            assert mut.count(old) == 1, f"{mid}: anchor count {mut.count(old)} in {fpath.name}"
            mut = mut.replace(old, new, 1)
        try:
            fpath.write_text(mut, encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="mut12b-") as h:
                env["HOME"] = h
                r = subprocess.run(
                    [str(PY), "-m", "pytest", TEST, "-k", kexpr, "-q", "--tb=no"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=90,
                )
        finally:
            fpath.write_text(orig, encoding="utf-8")
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        killed += status == "KILLED"
        survived += status == "SURVIVED"
        summary = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        rows.append((mid, fpath.name, kexpr, status, summary))
        print(f"{mid:32s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc12B (batch 2026-12-23-batch-01)",
        "",
        f"**Result: {killed}/{len(MUTANTS)} killed, {survived} survived.**",
        "",
        "| Mutant | File | Killer test | Status | Summary |",
        "|---|---|---|---|---|",
    ]
    for mid, fn, kexpr, st, summ in rows:
        md.append(f"| `{mid}` | `{fn}` | `{kexpr}` | **{st}** | `{summ}` |")
    out = Path(__file__).resolve().parent / "e4-mutants.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"TOTAL: {killed}/{len(MUTANTS)} killed")
    return 1 if survived else 0


if __name__ == "__main__":
    raise SystemExit(run())
