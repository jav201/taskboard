# Code-Wire baseline — incB3 — date moves, the plan-finish gap and the board start at `f3d2c0c`

The code in scope as it stands on `f3d2c0c` (incB1 and incB2 not yet merged; incB1 changes `band_rule_facts`, so its graph-proto-B1 node is the base for that caller).

## Nodes

plan_move
req: LLR-604.1, LLR-5015.1
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: pure; the moved task's dates shift by the deltas in calendar days (an undated date bases on today); `put(w, k)` shifts a dependent by k calendar days; `push`/`push_delta` push each dependent by the calendar-day overlap the move added (`_cascade_overlap`: both days count on the start arm); `together` shifts the open downstream by `due_delta`; `project_over` is the calendar days a moved due passes its project's due; records `project_end` before and after
module: taskboard/models.py
examples: predecessor due 12-10 moved +1 → dependent 12-11..12-14 becomes 12-12..12-15 (a Saturday start)

TaskboardApp.action_due_bump
req: LLR-009.1, LLR-604.2
in: TaskboardApp self; int delta
out: None
func: `self._apply_cascade(task, 0, delta)` — one calendar day per press
module: taskboard/app.py
examples: due 12-11, `+` → 12-12

TaskboardApp._cascade_toast
req: LLR-604.2, LLR-5015.2
in: TaskboardApp self; Task task; Plan plan; int sd = 0
out: str toast
func: the move message on a width ladder; the past-due segment `<project> +<N>d past ◆` when the project's over grows; the `ends A → B` segment
module: taskboard/app.py
examples: project due 12-11, task due 12-11 `+` → `… +1d past ◆ …`

TaskboardApp._open_board
req: LLR-2202.1, LLR-2702.1
in: TaskboardApp self; bool at_mount = False
out: bool started
func: once per board: link migration, the renumbering notice, the old-done sweep, mount, presence, team mode, the milestone offer
module: taskboard/app.py
examples: a board opened → its start runs once

plan_finish_text
req: LLR-5012.2, LLR-5012.4, LLR-5012.5, LLR-5014.1, LLR-5014.2
in: date? end; date? due
out: str text
func: `ends <Mon> <D>` plus ` · <N>d spare`, ` · ▲<N>d over`, ` · on the due` or ` · no due`, in calendar days
module: taskboard/views.py
examples: (TC-5144) end 2026-01-12, due 2026-01-15 → `ends Jan 12 · 3d spare`

## Edges

TaskboardApp.action_due_bump ──▶ TaskboardApp._apply_cascade
TaskboardApp._apply_cascade ──▶ plan_move
TaskboardApp._apply_cascade ──▶ TaskboardApp._cascade_toast
