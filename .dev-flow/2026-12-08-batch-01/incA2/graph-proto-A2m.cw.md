# Code-Wire prototype — incA2 group "models + app" — project_end (new), Plan fields, plan_move, _cascade_toast

Only the differences from `graph-baseline-A2m.cw.md`. This group adds one function (`project_end`, I-1), two fields on `Plan` (I-2), and changes `plan_move` and `TaskboardApp._cascade_toast`. Fixture F (TODAY 2026-01-08): P1 Portal (due 2026-01-15) — t-design 01-05, t-build 01-08, t-qa 01-10, t-ship milestone 01-12, t-notes undated, t-closed Done 01-25; P2 Signals (due 2026-01-08) — t-record 01-04, t-edit 01-11, t-lab milestone 01-11; P3 Refresh (no due) — t-audit 01-10; P4 Empty (due 01-20, no dated open task). Examples are the requirement thresholds (never invented); the project ids in the examples are the fixture project names. The toast's date form `<Mon> <D>` / `no due` is `models._md` (I-4), `no due` for none, and the app imports no `views` helper (R-E2-2).

## Nodes

project_end
req: LLR-5011.1, LLR-5011.2, LLR-5011.3, LLR-5011.4, LLR-5011.5, LLR-5011.6, LLR-5011.7, LLR-5011.8, LLR-5015.1
in: Board board; str | None project_id; dict[str, tuple[date | None, date | None]] | None moved = None
out: date | None end
func: NEW, pure (I-1): the project's plan finish — the latest readable due among its open tasks (not in the board's last phase, not archived), milestones included, start-only tasks excluded. `moved` maps task id -> (start, due) `date` objects that override the stored pair wholesale (the after-view of a plan; a `None` due makes the task undated after). `project_id` None or unknown returns `None` (never scans Inbox tasks). `None` when no open task has a readable due
module: taskboard/models.py
examples: (TC-5131) Portal → `2026-01-12`; Signals → `2026-01-11`; Refresh → `2026-01-10` (milestones t-ship / t-lab counted; t-closed Done and the archived task excluded; start-only tasks excluded)
examples: (TC-5132) Portal's finish `2026-01-12` is the milestone t-ship, Signals' `2026-01-11` is the milestone t-lab — a max over non-milestone dues only reads `2026-01-10`
examples: (TC-5133) t-closed (Done, due `2026-01-25`) and an archived task (due `2026-01-30`) do not become Portal's finish → `2026-01-12`
examples: (TC-5134) Empty → `None`; a project whose only open tasks are undated → `None`
examples: (TC-5135) dues "", "not-a-date", "2026-13-40" each ignored → the finish reads from the remaining readable dues
examples: (TC-5136) Portal + a start-only task (start `2027-01-01`, no due) → finish unchanged `2026-01-12`
examples: (TC-5137) project_end(board, None) → `None`; project_end(board, "no-such-project") → `None`
examples: (TC-5138) project_end(board, "Portal", moved={"t-ship": (date(2026, 1, 19), None)}) → `2026-01-10` (t-ship contributes no due)
examples: (TC-5171) project_end(board, "Portal", moved={"t-ship": (date(2026, 1, 19), date(2026, 1, 19))}) → `2026-01-19`

plan_move
req: LLR-5015.1
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: CHANGED: as at base, plus — after planning the move it sets `plan.project_end_before` from the stored dates and `plan.project_end_after` from `plan.moved`, both via `project_end` (never `project_over`); the after-view passes the planned dates as the `moved` override (I-2)
module: taskboard/models.py
examples: (TC-5171) move Portal's t-ship by +7d → plan.project_end_before == `2026-01-12`, plan.project_end_after == `2026-01-19`

TaskboardApp._cascade_toast
req: LLR-5015.2, LLR-5015.3, LLR-5015.4, LLR-5015.5, LLR-5015.6
in: Task task; Plan plan; int sd = 0
out: str row
func: CHANGED: as at base, plus an `ends <before> → <after>` segment from `plan.project_end_before` / `plan.project_end_after`, each date rendered `<Mon> <D>` or `no due` via `models._md` (I-4, not re-implemented here; no `views` helper import); the segment is omitted when before == after or both absent (R-A2-3), and skipped when the task has no project (the Inbox); no new ladder rung — the shipped `fit` keeps the row ≤ width and may cut the segment with `…` (R-E3-10)
module: taskboard/app.py
examples: (TC-5172) move Portal's t-ship +7d → row contains "ends Jan 12 → Jan 19"
examples: (TC-5173) a project that gains a finish → "ends no due → Jan 12"; a move that removes the finish → "ends Jan 12 → no due"
examples: (TC-5176) a move of a task in a project with no dated open work, and a move of a task that is not the project's latest due → row contains no "ends"
examples: (TC-5174) move an Inbox task → row contains no "ends"
examples: (TC-5175) at a width that forces the ladder down → vis(row) <= width

## Entities

[Data: Plan]
desc: CHANGED (I-2): adds `project_end_before: date | None = None` and `project_end_after: date | None = None`, set by `plan_move` for the moved task's project via `project_end` (after-view from the plan's planned dates), never derived from `project_over`. The base fields (mode, moved, shift, conflicts, new_conflicts, project_over, project_over_before) stay

## Edges

project_end ──▶ plan_move
plan_move ──▶ [Data: Plan]
[Data: Plan] ──▶ TaskboardApp._cascade_toast
_md ──▶ TaskboardApp._cascade_toast
