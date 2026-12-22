"""Mutant battery for Batch 11 inc11B (keymap.py, views.py, modals.py, app.py, README.md).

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
MODALS = ROOT / "taskboard/modals.py"
APP = ROOT / "taskboard/app.py"
README = ROOT / "README.md"
TEST = "tests/test_batch11_inc11b.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6110.1-bar",
        KEYMAP,
        'Key("D", "D", "project_info", "Project info", group="misc", bar=False,',
        'Key("D", "D", "project_info", "Project info", group="misc", bar=True,',
        "test_tc_7850_keymap_d_seat_position_and_scoping",
    ),
    (
        "M02-LLR-6110.1-views",
        KEYMAP,
        '    Key("D", "D", "project_info", "Project info", group="misc", bar=False,\n'
        '        views=("kanban", "gantt"), also="the P list",',
        '    Key("D", "D", "project_info", "Project info", group="misc", bar=False,\n'
        '        views=("kanban", "gantt", "agenda"), also="the P list",',
        "test_tc_7850_keymap_d_seat_position_and_scoping",
    ),
    (
        "M03-LLR-6110.1-also",
        KEYMAP,
        '    Key("D", "D", "project_info", "Project info", group="misc", bar=False,\n'
        '        views=("kanban", "gantt"), also="the P list",',
        '    Key("D", "D", "project_info", "Project info", group="misc", bar=False,\n'
        '        views=("kanban", "gantt"), also="",',
        "test_tc_7850_keymap_d_seat_position_and_scoping",
    ),
    (
        "M04-LLR-6110.2-readme",
        README,
        "| `D` | Project info |",
        "| `X` | Other |",
        "test_tc_7851_readme_documents_d_after_r",
    ),
    (
        "M05-LLR-6111.1-empty",
        VIEWS,
        "    has_info = project_has_info(p)",
        "    has_info = True",
        "test_tc_7852_kanban_band_info_indicator_and_milestone_priority",
    ),
    (
        "M06-LLR-6111.1-never",
        VIEWS,
        "    has_info = project_has_info(p)",
        "    has_info = False",
        "test_tc_7852_kanban_band_info_indicator_and_milestone_priority",
    ),
    (
        "M07-LLR-6111.1-msclip",
        VIEWS,
        "        if cand_run == bare_run and sum(vis(f[0]) for f in cand) <= w:",
        "        if sum(vis(f[0]) for f in cand) <= w:",
        "test_tc_7852_kanban_band_info_indicator_and_milestone_priority",
    ),
    (
        "M08-LLR-6111.2-empty",
        VIEWS,
        "    if wide and project_has_info(g.project):\n"
        '        bits.append(("info", "mut"))',
        "    if wide:\n"
        '        bits.append(("info", "mut"))',
        "test_tc_7853_gantt_group_label_info_bit_and_shedding",
    ),
    (
        "M09-LLR-6111.2-narrow",
        VIEWS,
        "    if wide and project_has_info(g.project):\n"
        '        bits.append(("info", "mut"))',
        "    if project_has_info(g.project):\n"
        '        bits.append(("info", "mut"))',
        "test_tc_7853_gantt_group_label_info_bit_and_shedding",
    ),
    (
        "M10-LLR-6111.3-trunc",
        VIEWS,
        '        info_tag = (c(" · info", "mut")\n'
        '                    if project_has_info(p) and vis(p.name) + 7 <= room else "")',
        '        info_tag = (c(" · info", "mut")\n'
        '                    if project_has_info(p) else "")',
        "test_tc_7854_stage_gantt_info_indicator_no_truncation",
    ),
    (
        "M11-LLR-6111.3-empty",
        VIEWS,
        '        info_tag = (c(" · info", "mut")\n'
        '                    if project_has_info(p) and vis(p.name) + 7 <= room else "")',
        '        info_tag = (c(" · info", "mut")\n'
        '                    if vis(p.name) + 7 <= room else "")',
        "test_tc_7854_stage_gantt_info_indicator_no_truncation",
    ),
    (
        "M12-LLR-6112.1-fromlist",
        MODALS,
        "        self.app.open_project_info(proj.id, from_list=True)",
        "        self.app.open_project_info(proj.id, from_list=False)",
        "test_tc_7855_project_picker_d_binding_title_and_action",
    ),
    (
        "M13-LLR-6112.1-title",
        MODALS,
        '                        "m move to board · [b]r postmortem[/b] · [b]D info[/b] · esc close",',
        '                        "m move to board · [b]r postmortem[/b] · esc close",',
        "test_tc_7855_project_picker_d_binding_title_and_action",
    ),
    (
        "M14-LLR-6112.2-precedence",
        MODALS,
        "        elif find_info_tasks(self.board, p.id):",
        "        if find_info_tasks(self.board, p.id):",
        "test_tc_7856_project_picker_row_badges",
    ),
    (
        "M15-LLR-6113.1-view",
        APP,
        '        if self.view_mode not in ("kanban", "gantt"):\n'
        '            return refuse(\n'
        '                "Opens from Kanban or Gantt: focus a project with F, then D (or use P)."\n'
        '            )',
        '        if False:\n'
        '            return refuse(\n'
        '                "Opens from Kanban or Gantt: focus a project with F, then D (or use P)."\n'
        '            )',
        "test_tc_7857_app_action_project_info_dispatch_and_refusals",
    ),
    (
        "M16-LLR-6113.1-fallback",
        APP,
        "        if project is None:\n"
        "            task = self.board.task_by_id(self.selected_task_id)\n"
        "            project = self.board.project_by_id(task.project_id) if task is not None else None\n"
        '        if project is None:\n'
        '            return refuse("Select a task or focus a project with F, then press D.")',
        "        if False:\n"
        "            pass\n"
        '        if project is None:\n'
        '            return refuse("Select a task or focus a project with F, then press D.")',
        "test_tc_7857_app_action_project_info_dispatch_and_refusals",
    ),
    (
        "M17-LLR-6113.2-palette",
        APP,
        '        elif name == "project_info" and isinstance(self.screen, ProjectPicker):',
        '        elif False and name == "project_info" and isinstance(self.screen, ProjectPicker):',
        "test_tc_7858_palette_run_project_info_over_project_picker",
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
            with tempfile.TemporaryDirectory(prefix="mut11b-") as h:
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
        print(f"{mid:26s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc11B (batch 2026-12-22-batch-01)",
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
