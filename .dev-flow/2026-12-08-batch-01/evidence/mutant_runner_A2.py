#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 (incA2, after GREEN) — generated evidence.

Copy of /home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py,
adapted for the taskboard repo (product lives in taskboard/{models,views,app}.py)
and for per-mutant target files.  One entry per negative control (NC) named in
.dev-flow/2026-12-08-batch-01/incA2/01-requirements.md (every HLR "Negative
control" and every LLR "*NC:*"), each targeting the test (TC id) that verifies
that requirement in tests/test_project_finish.py.

Contract (unchanged from the template):
- Each mutant is applied to the PRISTINE copy, one at a time, in a scratch copy
  of the tree (never the working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs; a missing anchor is ANCHOR-MISSING, never a verdict.
- Verdicts: KILLED (target went RED, exit != 0) / SURVIVED (stayed green) /
  ANCHOR-MISSING / TIMEOUT.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

REPO = Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-A2")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-08-batch-01/evidence/e4-incA2-mutants.txt"
SCRATCH = OUT.parent / "mutant-scratch-A2"
TREE = SCRATCH / "tree"
TESTFILE = "tests/test_project_finish.py"

# (name, product-file-relative, [(old, new), ...], pytest -k expression)
# Every entry is one planned negative control.  old/new are exact pristine
# snippets; each `old` occurs exactly once in its file.
MUTANTS = [
    # --- HLR-5011 and LLR-5011.n (models.project_end) ---
    ("HLR-5011 drops-milestones", "taskboard/models.py", [(
        "        if t.project_id != project_id or not is_open(board, t):\n"
        "            continue\n",
        "        if t.project_id != project_id or not is_open(board, t) or t.milestone:\n"
        "            continue\n",
    )], "TC_5131"),
    ("LLR-5011.1 max-over-all-tasks", "taskboard/models.py", [(
        "        if t.project_id != project_id or not is_open(board, t):\n"
        "            continue\n",
        "        if t.project_id != project_id:\n"
        "            continue\n",
    )], "TC_5131"),
    ("LLR-5011.2 skip-milestones", "taskboard/models.py", [(
        "        if t.project_id != project_id or not is_open(board, t):\n"
        "            continue\n",
        "        if t.project_id != project_id or not is_open(board, t) or t.milestone:\n"
        "            continue\n",
    )], "TC_5132"),
    ("LLR-5011.3 drop-is_open-guard", "taskboard/models.py", [(
        "        if t.project_id != project_id or not is_open(board, t):\n"
        "            continue\n",
        "        if t.project_id != project_id:\n"
        "            continue\n",
    )], "TC_5133"),
    ("LLR-5011.4 return-today-when-none", "taskboard/models.py", [(
        "        if latest is None or d > latest:\n"
        "            latest = d\n"
        "    return latest\n",
        "        if latest is None or d > latest:\n"
        "            latest = d\n"
        "    return latest or date.today()\n",
    )], "TC_5134"),
    ("LLR-5011.5 fromisoformat-unguarded", "taskboard/models.py", [(
        "        d = moved[t.id][1] if t.id in moved else parse_iso(t.due_date)\n",
        "        d = moved[t.id][1] if t.id in moved else date.fromisoformat(t.due_date)\n",
    )], "TC_5135"),
    ("LLR-5011.6 due-or-start", "taskboard/models.py", [(
        "        d = moved[t.id][1] if t.id in moved else parse_iso(t.due_date)\n",
        "        d = moved[t.id][1] if t.id in moved else (parse_iso(t.due_date) or parse_iso(t.start_date))\n",
    )], "TC_5136"),
    ("LLR-5011.7 scan-inbox", "taskboard/models.py", [(
        "    if project_id is None or board.project_by_id(project_id) is None:\n"
        "        return None\n",
        "    if project_id is not None and board.project_by_id(project_id) is None:\n"
        "        return None\n",
    )], "TC_5137"),
    ("LLR-5011.8 fallback-stored-due", "taskboard/models.py", [(
        "        d = moved[t.id][1] if t.id in moved else parse_iso(t.due_date)\n"
        "        if d is None:\n"
        "            continue\n",
        "        d = moved[t.id][1] if t.id in moved else parse_iso(t.due_date)\n"
        "        if d is None and t.id in moved:\n"
        "            d = parse_iso(t.due_date)\n"
        "        if d is None:\n"
        "            continue\n",
    )], "TC_5138"),

    # --- HLR-5012 and LLR-5012.n (gantt span-row text) ---
    ("HLR-5012 keep-due-chip", "taskboard/views.py", [(
        "            cells = _place_finish(cells, plan_finish_text(finish, due),",
        "            cells = _place_finish(cells, _strip(gantt_due_chip(g.project.due_date, today, chip_w)),",
    )], "TC_5141"),
    ("LLR-5012.1 keep-due-chip", "taskboard/views.py", [(
        "            cells = _place_finish(cells, plan_finish_text(finish, due),",
        "            cells = _place_finish(cells, _strip(gantt_due_chip(g.project.due_date, today, chip_w)),",
    )], "TC_5141"),
    ("LLR-5012.2 ends-relative-form", "taskboard/views.py", [(
        '    text = f"ends {_md(end)}"\n',
        '    text = "ends \u25b25d"\n',
    )], "TC_5142"),
    ("LLR-5012.3 draw-ends-no-due", "taskboard/views.py", [
        (
            "    if end is None:\n"
            "        return \"\"\n",
            "    if end is None:\n"
            '        return "ends no due"\n',
        ),
        (
            "    if cap_c is None or not text:\n"
            "        return cells\n"
            "    cells = list(cells)\n"
            "    right = cap_c if diamond_c is None else max(cap_c, diamond_c)\n",
            "    if not text:\n"
            "        return cells\n"
            "    cells = list(cells)\n"
            "    if cap_c is None and diamond_c is None:\n"
            "        return cells\n"
            "    if cap_c is None:\n"
            "        cap_c = diamond_c\n"
            "    right = cap_c if diamond_c is None else max(cap_c, diamond_c)\n",
        ),
    ], "TC_5143"),
    ("LLR-5012.4 gap-finish-minus-due", "taskboard/views.py", [(
        "    n = (due - end).days\n",
        "    n = (end - due).days\n",
    )], "TC_5144"),
    ("LLR-5012.5 no-committed-due-words", "taskboard/views.py", [(
        '        return text + " \u00b7 no due"\n',
        '        return text + " \u00b7 no committed due"\n',
    )], "TC_5145"),
    ("LLR-5012.6 left-align-never-shed", "taskboard/views.py", [(
        "    right = cap_c if diamond_c is None else max(cap_c, diamond_c)\n"
        "    start = right + 2\n",
        "    start = 0\n",
    )], "TC_5146"),
    ("LLR-5012.7 over-wide-field", "taskboard/views.py", [(
        "        out.append(_on_weekend(m) if x in weekends else m)\n"
        '    return "".join(out)\n',
        "        out.append(_on_weekend(m) if x in weekends else m)\n"
        '    return "".join(out) + c(LATTICE, "dim")\n',
    )], "TC_5147"),

    # --- HLR-5013 and LLR-5013.n (gantt span-row marks) ---
    ("HLR-5013 solid-span-to-finish", "taskboard/views.py", [(
        "    if finish is not None:\n"
        "        fc = ax.cell(finish)\n"
        "        if 0 <= fc < ax.w:\n"
        '            cells[fc] = ("\u2524", project.color)   # the plan-finish cap (LLR-5013.1)\n',
        "    if finish is not None:\n"
        "        fc = ax.cell(finish)\n"
        "        if 0 <= fc < ax.w:\n"
        "            cells[fc] = (FIELD_REACH, project.color)   # the plan-finish cap (LLR-5013.1)\n",
    )], "TC_5151"),
    ("LLR-5013.1 no-cap", "taskboard/views.py", [(
        "    if finish is not None:\n"
        "        fc = ax.cell(finish)\n"
        "        if 0 <= fc < ax.w:\n"
        '            cells[fc] = ("\u2524", project.color)   # the plan-finish cap (LLR-5013.1)\n',
        "    if finish is not None:\n"
        "        fc = ax.cell(finish)\n"
        "        if 0 <= fc < ax.w:\n"
        '            cells[fc] = (" ", "dim")   # the plan-finish cap (LLR-5013.1)\n',
    )], "TC_5151"),
    ("LLR-5013.2 dashed-run", "taskboard/views.py", [(
        "    if e is not None and 0 <= c1 < ax.w:\n"
        '        cells[c1] = ("\u25c6", project.color)\n',
        "    if e is not None and 0 <= c1 < ax.w:\n"
        '        cells[c1] = ("\u25c6", project.color)\n'
        "        if finish is not None:\n"
        "            fc = ax.cell(finish)\n"
        "            if c1 < fc < ax.w:\n"
        "                for x in range(c1 + 1, fc):\n"
        '                    cells[x] = ("\u254c", "over")\n',
    )], "TC_5152"),
    ("LLR-5013.3 diamond-to-finish", "taskboard/views.py", [(
        "    if e is not None and 0 <= c1 < ax.w:\n"
        '        cells[c1] = ("\u25c6", project.color)\n',
        "    if finish is not None:\n"
        "        fc = ax.cell(finish)\n"
        "        if 0 <= fc < ax.w:\n"
        '            cells[fc] = ("\u25c6", project.color)\n',
    )], "TC_5153"),
    ("LLR-5013.4 cap-off-window", "taskboard/views.py", [(
        "    if c1 >= ax.w:\n"
        '        cells[-1] = (OFF_RIGHT, "mut")\n',
        "    if c1 >= ax.w:\n"
        '        cells[-1] = (OFF_RIGHT, "mut")\n'
        "    if finish is not None and not (0 <= ax.cell(finish) < ax.w):\n"
        '        cells[-1] = ("\u2524", project.color)\n',
    )], "TC_5154"),

    # --- HLR-5014 and LLR-5014.n (kanban / chain-map band text) ---
    ("HLR-5014 no-kanban-ends", "taskboard/views.py", [(
        "        end = project_end(board, p.id)\n"
        "        if end is not None:\n"
        '            facts.append((" \u00b7 " + plan_finish_text(end, parse_iso(p.due_date)), "mut"))\n'
        "        due = parse_iso(p.due_date)\n",
        "        due = parse_iso(p.due_date)\n",
    )], "TC_5161"),
    ("LLR-5014.1 no-kanban-ends", "taskboard/views.py", [(
        "        end = project_end(board, p.id)\n"
        "        if end is not None:\n"
        '            facts.append((" \u00b7 " + plan_finish_text(end, parse_iso(p.due_date)), "mut"))\n'
        "        due = parse_iso(p.due_date)\n",
        "        due = parse_iso(p.due_date)\n",
    )], "TC_5161"),
    ("LLR-5014.2 no-chainmap-ends", "taskboard/views.py", [(
        "        finish_text = plan_finish_text(project_end(board, pr.id), parse_iso(pr.due_date))\n"
        "        if finish_text:\n"
        '            facts.insert(0, c(finish_text, "mut"))\n',
        "",
    )], "TC_5162"),
    ("LLR-5014.3 ends-after-shed", "taskboard/views.py", [(
        "        rows = [(_band_rule(facts, seps, w), [])] + block(cells, rail)\n",
        "        rows = [(_band_rule(facts, seps, w) + \" ends\", [])] + block(cells, rail)\n",
    )], "TC_5163"),

    # --- HLR-5015 and LLR-5015.n (date-move toast) ---
    ("HLR-5015 project-over-instead", "taskboard/models.py", [(
        "    plan.project_end_before = project_end(board, t.project_id)\n"
        "    plan.project_end_after = project_end(board, t.project_id, plan.moved)\n",
        "    plan.project_end_before = plan.project_over_before.get(t.project_id)\n"
        "    plan.project_end_after = plan.project_over.get(t.project_id)\n",
    )], "TC_5171"),
    ("LLR-5015.1 after-rereads-board", "taskboard/models.py", [(
        "    plan.project_end_after = project_end(board, t.project_id, plan.moved)\n",
        "    plan.project_end_after = project_end(board, t.project_id)\n",
    )], "TC_5171"),
    ("LLR-5015.2 omit-ends-segment", "taskboard/app.py", [(
        '        ends_seg = ""\n'
        "        if pr is not None and plan.project_end_before != plan.project_end_after:\n"
        '            ends_seg = (f"ends {dmd(plan.project_end_before)} \u2192 "\n'
        '                        f"{dmd(plan.project_end_after)}")\n',
        '        ends_seg = ""\n',
    )], "TC_5172"),
    ("LLR-5015.3 none-as-empty-string", "taskboard/app.py", [(
        '            return _md(v) if v is not None else "no due"\n',
        '            return _md(v) if v is not None else ""\n',
    )], "TC_5173"),
    ("LLR-5015.4 inbox-gets-ends", "taskboard/app.py", [(
        "        if pr is not None and plan.project_end_before != plan.project_end_after:\n",
        "        if pr is None or plan.project_end_before != plan.project_end_after:\n",
    )], "TC_5174"),
    ("LLR-5015.5 drop-final-fit", "taskboard/app.py", [(
        "        if vis(row) > width:\n"
        "            row = fit(row, width)\n"
        "        return row\n",
        "        return row\n",
    )], "TC_5175"),
    ("LLR-5015.6 always-emit-segment", "taskboard/app.py", [(
        "        if pr is not None and plan.project_end_before != plan.project_end_after:\n",
        "        if pr is not None:\n",
    )], "TC_5176"),

    # --- HLR-5016 and LLR-5016.n (legend) ---
    ("HLR-5016 no-cap-legend-entry", "taskboard/views.py", [(
        '        if "finish" in drawn:\n'
        '            out.append((c("\u2524", hue), "the plan finish: where the open dated work ends"))\n',
        "",
    )], "TC_5181"),
    ("LLR-5016.1 no-cap-legend-entry", "taskboard/views.py", [(
        '        if "finish" in drawn:\n'
        '            out.append((c("\u2524", hue), "the plan finish: where the open dated work ends"))\n',
        "",
    )], "TC_5181"),
    ("LLR-5016.3 always-cap-legend-entry", "taskboard/views.py", [(
        '        if "finish" in drawn:\n'
        '            out.append((c("\u2524", hue), "the plan finish: where the open dated work ends"))\n',
        "        if True:\n"
        '            out.append((c("\u2524", hue), "the plan finish: where the open dated work ends"))\n',
    )], "TC_5183"),
    ("LLR-5016.4 forecast-chip", "taskboard/views.py", [(
        '    text = f"ends {_md(end)}"\n',
        '    text = f"forecast {_md(end)}"\n',
    )], "TC_5184"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, relfile, replacements, _k in MUTANTS:
        text = (REPO / relfile).read_text(encoding="utf-8")
        for old, _new in replacements:
            if old not in text:
                missing.append(f"{name} [{relfile}]: {old[:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):
        shutil.copy2(REPO / name, TREE / name)


def run_pytest(k: str, timeout: int = 600) -> tuple[int, str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", TESTFILE, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    pristine: dict[str, str] = {}
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 negative "
             "controls", ""]
    for name, relfile, replacements, k in MUTANTS:
        source = TREE / relfile
        if relfile not in pristine:
            pristine[relfile] = source.read_text(encoding="utf-8")
        text = pristine[relfile]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling) target -k {k}")
            source.write_text(pristine[relfile], encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        source.write_text(pristine[relfile], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
