#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls (incB1, taskboard).

Filled from the template for taskboard incB1.  One mutant per E1 negative
control of `.dev-flow/2026-12-10-batch-01/incB1/01-requirements.md` —
nine controls, LLR-5101.1..5 and LLR-5102.1..4.  Generated evidence, never
typed by hand.

Contract:
- Each mutant is applied to the PRISTINE working-tree copy of the product
  file, one mutant at a time, in a scratch copy of the tree (never the
  working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs (run `validate_anchors()` first); a missing anchor is
  ANCHOR-MISSING and never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed
  green — a finding) / ANCHOR-MISSING (edit did not apply — fix the anchor)
  / TIMEOUT (the run outlived the per-mutant budget — a finding to rule,
  never a kill).
- Run pytest with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`; target ONE node family per mutant with `-k`.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/incB1-mut")          # this worktree root
PRODUCT = Path("taskboard/views.py")         # the product file the mutants edit
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-10-batch-01/incB1/evidence/e4-incB1-mutants.txt"
SCRATCH = Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-b1/scratch")
TREE = SCRATCH / "tree"

# (name, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  Every mutant makes ONE named observable wrong that the
# target node asserts (the negative control's bug, as written in §4 NC lines).
MUTANTS = [
    # LLR-5101.1 NC: keep the `ends` fact unconditionally (base behaviour) ->
    # the milestone fact is gone at 80.  band_rule_facts must stop choosing
    # bare over fin and always return the finish candidate.
    ("LLR-5101.1 keep-ends-unconditionally", [(
        "        if fin_run == bare_run and sum(vis(f[0]) for f in fin) <= w:",
        "        if finish:",
    )], "test_TC_5201", "tests/test_band_shed.py"),

    # LLR-5101.2 NC: keep inserting the finish at index 0 and popping from the
    # right (base) -> the open-not-linked count is gone at 118.  render_chainmap
    # reverts to folding the finish into `facts[0]` and the rule sheds right.
    ("LLR-5101.2 insert-finish-at-index-0", [(
        """        finish_text = plan_finish_text(project_end(board, pr.id), parse_iso(pr.due_date))
        mode = _chainmap_mode(pr)
        body.append(_chainmap_band_rule(pr, facts, _chainmap_switch(mode, wide,
                                                                    mode != CASCADE_DEFAULT_MODE), w,
                                        finish=finish_text))""",
        """        finish_text = plan_finish_text(project_end(board, pr.id), parse_iso(pr.due_date))
        if finish_text:
            facts.insert(0, c(finish_text, "mut"))
        mode = _chainmap_mode(pr)
        body.append(_chainmap_band_rule(pr, facts, _chainmap_switch(mode, wide,
                                                                    mode != CASCADE_DEFAULT_MODE), w))""",
    )], "test_TC_5202", "tests/test_band_shed.py"),

    # LLR-5101.3 NC: append the `ends` fact at the end of the facts -> offset
    # moves.  _band_facts must emit the finish after the `project …` fact.
    ("LLR-5101.3 append-ends-at-end", [(
        """        if finish:
            facts.append((" · " + finish, "mut"))
        due = parse_iso(p.due_date)
        if due is not None and not (finish.endswith(" · on the due") and due >= today):
            text, tone = _due_fact(due, today)
            facts.append((" · project " + text, tone))""",
        """        due = parse_iso(p.due_date)
        if due is not None and not (finish.endswith(" · on the due") and due >= today):
            text, tone = _due_fact(due, today)
            facts.append((" · project " + text, tone))
        if finish:
            facts.append((" · " + finish, "mut"))""",
    )], "test_TC_5203", "tests/test_band_shed.py"),

    # LLR-5101.4 NC: skip the clip when the `ends` fact is omitted -> a short
    # line.  _chainmap_band_rule's bare (ends-omitted) return stops padding
    # the rule out to `width`.
    ("LLR-5101.4 skip-the-clip-when-ends-omitted", [(
        r"""    fill = width - used
    return head + f + " " + _chainmap_st("─" * max(1, fill), rc) \
        + ((" " + switch + " ") if switch else "") + _chainmap_st("─", rc)""",
        '    return head + f + ((" " + switch + " ") if switch else "") + _chainmap_st("─", rc)',
    ), (
        "             + [_chainmap_pad(x, w) for x in body]",
        "             + body",
    )], "test_TC_5204", "tests/test_band_shed.py"),

    # LLR-5101.5 NC: omit the `ends` fact whenever the band has a milestone run
    # -> a 196 frame differs.  band_rule_facts must refuse the finish candidate
    # the moment a milestone run is drawn.
    ("LLR-5101.5 omit-ends-on-milestone-run", [(
        "        if fin_run == bare_run and sum(vis(f[0]) for f in fin) <= w:",
        "        if not bare_run and fin_run == bare_run and sum(vis(f[0]) for f in fin) <= w:",
    )], "test_TC_5205", "tests/test_band_shed.py"),

    # LLR-5102.1 NC: keep the `project due` fact (base) -> `project due +12d`
    # present.  _band_facts must never drop the due fact on `on the due`.
    ("LLR-5102.1 keep-project-due", [(
        '        if due is not None and not (finish.endswith(" · on the due") and due >= today):',
        "        if due is not None:",
    )], "test_TC_5211", "tests/test_band_shed.py"),

    # LLR-5102.2 NC: omit the due fact on every `on the due` -> no `late`.
    # _band_facts must drop the due fact on `on the due` even for a past due.
    ("LLR-5102.2 omit-due-on-every-on-the-due", [(
        '        if due is not None and not (finish.endswith(" · on the due") and due >= today):',
        '        if due is not None and not finish.endswith(" · on the due"):',
    )], "test_TC_5212", "tests/test_band_shed.py"),

    # LLR-5102.3 NC: decide the omission from the finish alone, not from the
    # drawn fact -> no due fact at 80.  _band_facts must consult the plan
    # finish even when the caller passed none (the ends fact is shed).
    ("LLR-5102.3 decide-from-finish-alone", [(
        """        if finish:
            facts.append((" · " + finish, "mut"))
        due = parse_iso(p.due_date)
        if due is not None and not (finish.endswith(" · on the due") and due >= today):""",
        """        if finish:
            facts.append((" · " + finish, "mut"))
        due = parse_iso(p.due_date)
        plan_finish = plan_finish_text(project_end(board, p.id), due)
        if due is not None and not (plan_finish.endswith(" · on the due") and due >= today):""",
    )], "test_TC_5213", "tests/test_band_shed.py"),

    # LLR-5102.4 NC: omit the due fact on every drawn `ends` -> Portal loses it.
    # _band_facts must drop the due fact whenever the ends fact is drawn.
    ("LLR-5102.4 omit-due-on-drawn-ends", [(
        '        if due is not None and not (finish.endswith(" · on the due") and due >= today):',
        "        if due is not None and not finish:",
    )], "test_TC_5214", "tests/test_band_shed.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    text = (REPO / PRODUCT).read_text(encoding="utf-8")
    missing = []
    for name, replacements, _k, _tf in MUTANTS:
        for old, _new in replacements:
            if old not in text:
                missing.append(f"{name}: {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):   # project dirs the tests need
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):      # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)


def run_pytest(k: str, testfile: str, timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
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
    source = TREE / PRODUCT
    pristine = source.read_text(encoding="utf-8")
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls", ""]
    for name, replacements, k, testfile in MUTANTS:
        text = pristine
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
    source.write_text(pristine, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
