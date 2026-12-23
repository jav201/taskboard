"""Mutant battery for Batch 12 inc12A (keymap.py, views.py, app.py).

Each mutant injects one targeted regression for one LLR negative control with strict
backup/restore inside try/finally so the working tree stays clean.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
KEYMAP = ROOT / "taskboard/keymap.py"
VIEWS = ROOT / "taskboard/views.py"
APP = ROOT / "taskboard/app.py"
TEST = "tests/test_batch12_inc12a.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6201.1-tabviews",
        KEYMAP,
        'views=("kanban", "focus", "swimlanes", "gantt")',
        'views=("kanban", "focus", "swimlanes")',
        "test_tc_8001_tab_keymap_views_bar_and_palette",
    ),
    (
        "M02-LLR-6202.1-cycle",
        APP,
        '            self.gantt_presentation = modes[(modes.index(self.gantt_presentation) + 1)\n                                            % len(modes)]',
        '            self.gantt_presentation = "stages"',
        "test_tc_8003_tab_cycles_stages_and_tasks_sticky_across_esc",
    ),
    (
        "M03-LLR-6202.2-stageless",
        APP,
        '            if views_stage_scope(self.board, None, self.show_archived, date.today()) is None:\n'
        '                self.gantt_presentation = "stages"',
        '            if False:\n'
        '                self.gantt_presentation = "stages"',
        "test_tc_8004_tab_on_stageless_board_keeps_stages_and_reports_outcome",
    ),
    (
        "M04-LLR-6202.3-handoff-task",
        APP,
        '                    if t is not None:\n'
        '                        self.selected_task_id = t.id',
        '                    if False:\n'
        '                        self.selected_task_id = t.id',
        "test_tc_8005_tab_preserves_selection_and_clears_unstaged_focus",
    ),
    (
        "M05-LLR-6202.3-clear-focus",
        APP,
        '                if (self.focused_project_id is not None\n'
        '                        and views_stage_scope(self.board, self.focused_project_id,\n'
        '                                              self.show_archived, date.today()) is None):\n'
        '                    self.focused_project_id = None',
        '                if False:\n'
        '                    self.focused_project_id = None',
        "test_tc_8005_tab_preserves_selection_and_clears_unstaged_focus",
    ),
    (
        "M06-LLR-6203.1-dispatch",
        VIEWS,
        '        scope = (None if gantt_presentation == "tasks"\n'
        '                 else _stage_scope(board, gantt_focus, show_archived, today or date.today()))',
        '        scope = _stage_scope(board, gantt_focus, show_archived, today or date.today())',
        "test_tc_8006_render_view_gantt_presentation_dispatch",
    ),
    (
        "M07-LLR-6203.2-stage-cue",
        VIEWS,
        '        if unstaged_n:\n'
        '            cue = f" · {unstaged_n} without stages (⇥ all)"',
        '        if False:\n'
        '            cue = f" · {unstaged_n} without stages (⇥ all)"',
        "test_tc_8007_stage_gantt_unstaged_cue_and_narrow_shed",
    ),
    (
        "M08-LLR-6203.2-stage-fit",
        VIEWS,
        '            if vis(_strip(chip_prefix + title)) + len(cue) + vis(_strip(right)) + 3 <= w:\n'
        '                title += c(cue, "mut")',
        '            title += c(cue, "mut")',
        "test_tc_8007_stage_gantt_unstaged_cue_and_narrow_shed",
    ),
    (
        "M09-LLR-6203.3-tasks-cue",
        VIEWS,
        '    if staged_hint:\n'
        '        cue = " · all projects (⇥ stages)" if focus is None else " · ⇥ stages"',
        '    if False:\n'
        '        cue = " · all projects (⇥ stages)" if focus is None else " · ⇥ stages"',
        "test_tc_8008_render_gantt_staged_hint_and_baseline_identity",
    ),
    (
        "M10-LLR-6203.3-tasks-fit",
        VIEWS,
        '        if chip_w_hdr + vis(_strip(title)) + len(cue) + vis(_strip(right_str)) + 3 <= w:\n'
        '            title += c(cue, "mut")',
        '        title += c(cue, "mut")',
        "test_tc_8008_render_gantt_staged_hint_and_baseline_identity",
    ),
    (
        "M11-LLR-6204.1-scope-guard",
        APP,
        '        if self.view_mode != "gantt" or self.gantt_presentation == "tasks":',
        '        if self.view_mode != "gantt":',
        "test_tc_8009_tasks_mode_focus_cursor_stage_move_and_palette",
    ),
    (
        "M12-LLR-6204.1-refresh-pass",
        APP,
        '                                  gantt_presentation=self.gantt_presentation,',
        '                                  gantt_presentation="stages",',
        "test_tc_8003_tab_cycles_stages_and_tasks_sticky_across_esc",
    ),
]


def run() -> int:
    rows = []
    killed = survived = 0
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for mid, fpath, old, new, kexpr in MUTANTS:
        orig = fpath.read_text(encoding="utf-8")
        assert orig.count(old) == 1, f"{mid}: anchor count {orig.count(old)} in {fpath.name}"
        try:
            fpath.write_text(orig.replace(old, new, 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="mut12a-") as h:
                env["HOME"] = h
                r = subprocess.run(
                    [str(PY), "-m", "pytest", TEST, "-k", kexpr, "-q", "--tb=no"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=60,
                )
        finally:
            fpath.write_text(orig, encoding="utf-8")
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        killed += status == "KILLED"
        survived += status == "SURVIVED"
        summary = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        rows.append((mid, fpath.name, kexpr, status, summary))
        print(f"{mid:28s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc12A (batch 2026-12-23-batch-01)",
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
    print(f"TOTAL: {killed}/{len(MUTANTS)} killed -> {out}")
    return 1 if survived else 0


if __name__ == "__main__":
    raise SystemExit(run())
