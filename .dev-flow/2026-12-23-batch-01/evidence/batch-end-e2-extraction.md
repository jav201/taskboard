# Code-Wire E2 Extraction — batch 2026-12-23-batch-01 (batch 12)

Ran `codewire_marks.py --layered` + `codewire_extract.py --layered --path taskboard` across
all three Batch 12 prototype graphs (`inc12A/graph-12A.cw.md`, `inc12B/graph-12B.cw.md`,
`inc12C/graph-12C.cw.md`) in a throwaway clone of `f297903` (deleted immediately).

- **Raw report:** `.dev-flow/2026-12-23-batch-01/evidence/batch-end-e2-diff-report.md`
- **Summary:** `marks=20`, `graph_nodes=29`, `calls=20`, `findings=78` (`72` drift, `6` info),
  `parse_failures=0`.
- **Real behavioral drift:** **0**.
  - `9` graph nodes without mark: `8` test-module functions (`tests/test_report_cli.py`,
    `tests/test_plan_view_app.py`, `tests/test_milestone_row_at.py`,
    `tests/test_postmortem_bounds.py`, excluded by `--path taskboard`) + `1` class node
    (`plan._WorkdayTable`, where `codewire_marks.py` marks `def`s only).
  - `40` pre-existing unannotated parameters + `4` pre-existing unannotated returns (matching
    repo style).
  - `9` `out:` shorthand artifacts + `7` pre-existing/nullable input annotation shorthand
    mismatches + `3` pre-existing untouched `render_view` defaults (`lanes_presentation`,
    `focus_presentation`, `team_filter`).
  - `6` loose bare-container `Info` entries (`Sequence` vs `Sequence[Step]`/`Sequence[Size]`).
