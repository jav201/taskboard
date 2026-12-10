# Code-Wire baseline — incA2 group "models + app" — plan_move, Plan, _cascade_toast at base (snapshot 88d4549)

The models/app half of incA2 (plan finish as a fact), as the code is NOW. `project_end` and the two new `Plan` fields (`project_end_before`, `project_end_after`) do not exist at base and appear only in `graph-proto-A2m.cw.md`. Example sources are test ids of the current suite: the cascade over the kg fixture (`tests/kg_board.py`, TODAY 2026-09-30, board ids `t<key>`), the toast over the shifted kg board (`date.today()`).

## Nodes

plan_move
req: to trace
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: plans the cascade of one date move, pure — writes nothing. `flag` moves nothing else; `push_delta` (default) pushes a dependent later by only the overlap the move ADDED; `together` shifts the whole open downstream by the due delta; `push` is accepted under its name. Done/archived never move and stop the chain; a milestone moves whole (start follows due); an undated moved task bases on `today`. Fills `plan.moved` (id -> (start|None, due|None)), `plan.shift` (id -> days), `plan.conflicts` / `plan.new_conflicts`, and `plan.project_over` / `plan.project_over_before` (project id -> days past due, after / before)
module: taskboard/models.py
examples: (test_cascade.py::test_TC_618_push_delta_moves_the_added_overlap_never_the_strict_repair) plan_move(b, "tm2", 3, 3, "push_delta", KT) → moved keys {"tm2", "tm3", "tm4"}, shift {"tm2": `3`, "tm3": `3`, "tm4": `3`}, moved["tm3"] == (`2026-10-04`, `2026-10-15`), "tm5" not in moved

TaskboardApp._cascade_toast
req: to trace
in: Task task; Plan plan; int sd = 0
out: str row
func: the C-3 move toast in plain text (no markup). Sorts the planned dependents by due (a planned None due tolerated), reads the moved task's new due and its project's `project_over` / `project_over_before`, builds the lead (title due/start + `_md` date + delta), the middle clause (flag overlaps, or the dependents' shifts), the project slip clause when `over` grew, and the `u` / `m` keys; picks the first rung of the width ladder that fits `self.screen.size.width`, else the last, and `fit`s it if still too wide
module: taskboard/app.py
examples: (test_cascade_app.py::test_AT_607_the_bump_moves_the_chain_and_says_so) `+` on tm2 at 118 → row contains "pushed Add push, Offline sync +1d each" and "m change for this move"; at 80 → row contains "pushed 2 +1d each"

## Entities

[Data: Plan]
desc: what one date move does to a chain, computed before anything is written. Fields at base: `mode` (str); `moved` (task id -> (start|None, due|None) planned dates); `shift` (task id -> days); `conflicts` / `new_conflicts` (lists of (waiter, pred, days)); `project_over` / `project_over_before` (project id -> days past due, after / before)

## Edges

plan_move ──▶ [Data: Plan]
[Data: Plan] ──▶ TaskboardApp._cascade_toast
