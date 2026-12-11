# Code-Wire prototype — incB3 group G2 (app.py, views.py) — keys, message, notice, gap words

Only the differences from `graph-baseline-B3.cw.md`. Reads I-B3-1 and I-B3-2 from group G1 (`interfaces.md`); provides I-B3-3. TODAY Wednesday 2026-12-09; examples in `examples/examples.json`.

## Nodes

TaskboardApp.action_due_bump
req: LLR-5122.1, LLR-5122.2, LLR-5122.3, LLR-5122.4
in: TaskboardApp self; int delta
out: None
func: CHANGED. `cal = task_calendar(self.board, task)` (R-E3-9); base = the task's readable due, else today; target = `add_workdays(base, delta, cal)`; when the task has no readable due, the calendar delta is counted from today (the plan's undated rule); `self._apply_cascade(task, 0, (target - base).days)`. A milestone moves whole through the plan, as on base
module: taskboard/app.py
examples: (TC-5261) due 12-11, `+` → 12-14; 12-09 → 12-10; 12-12 → 12-14
examples: (TC-5262) due 12-11, `-` → 12-10; 12-14 → 12-11; 12-13 → 12-11
examples: (TC-5263) undated, `+` → 12-10; TODAY 12-12 → 12-14
examples: (TC-5264) milestone 12-11, `+` → start and due 12-14

TaskboardApp._cascade_toast
req: LLR-5125.2, LLR-5125.3
in: TaskboardApp self; Task task; Plan plan; int sd = 0
out: str toast
func: CHANGED: the past-due segment reads `<project> +<N> wd past ◆` (N = `plan.project_over`, now working days); the lead's amount reads `(<plan.lead_wd:+d> wd)` and each dependent amount `+<N> wd` (from `plan.shift`, R-E3-7); the `flag` overlap amounts stay `+<N>d` (calendar, R-E1-6); the `moved_due` test keeps reading the calendar `plan.shift[task.id]`
module: taskboard/app.py
examples: (TC-5292) project due 12-11, task due 12-11 `+` → the message holds `+1 wd past ◆`
examples: (TC-5293) due 12-11 `+` with one dependent pushed → `(+1 wd)` and `+1 wd each`; (AT-5122) `+4 wd past ◆`

TaskboardApp._announce_working_days
req: LLR-5126.1, LLR-5126.2, LLR-5126.3
in: TaskboardApp self
out: None
func: NEW, called by `_open_board` right BEFORE `_announce_renumbering()`, so a renumber save on open also stores the setting (R-E3-13). When `"calendar" not in self.board.settings`: notify `This board now counts working days (Mon–Fri)` (title `Calendar`, severity `information`, `markup=False`) and set `self.board.settings["calendar"] = {"weekend": [5, 6]}` with no save. Otherwise nothing
module: taskboard/app.py
examples: (TC-5301) a board with no `calendar` → one notice, exact text
examples: (TC-5302) after open the setting is in memory, the file is byte-identical; after `+` the file holds it
examples: (TC-5303) reopened → no notice

TaskboardApp._open_board
req: LLR-5126.1
in: TaskboardApp self; bool at_mount = False
out: bool started
func: CHANGED: calls `self._announce_working_days()` before `_announce_renumbering()` (R-E3-13)
module: taskboard/app.py
examples: (AT-5124) start of a board without the setting → the notice

plan_finish_text
req: LLR-5124.1, LLR-5124.2
in: date? end; date? due; Calendar cal
out: str text
func: CHANGED (I-B3-3): gains the required `cal`; `n = workdays_between(last_workday_on_or_before(end, cal), last_workday_on_or_before(due, cal), cal)`; ` · <n> wd spare` when n > 0, ` · ▲<-n> wd over` when n < 0, ` · on the due` when 0, ` · no due` when due is None; the date stays `ends <Mon> <D>` of the real finish
module: taskboard/views.py
examples: (TC-5281) (12-11, 12-14) → `1 wd spare`; (12-14, 12-11) → `▲1 wd over`; (12-11, 12-13) → `on the due`; (12-09, 12-16) → `5 wd spare`; (12-12, 12-11) → `on the due`
examples: (TC-5282) fixture F: Portal `ends Jan 12 · 3 wd spare`, Signals `ends Jan 11 · ▲1 wd over`

plan_finish_callers
req: LLR-5124.2
in: Board board
out: str text
func: CHANGED: the three seats — `_gantt_frame.<locals>.span_row`, `band_rule_facts` (as changed by incB1) and `render_chainmap` — pass `project_calendar(board, project_id)` as `cal` (R-E3-9)
module: taskboard/views.py
examples: (AT-5123) fixture F at 196, keys 1, 4, 6 → every `ends` text carries `wd`

## Entities

[Interface: plan_finish_text (I-B3-3)]
desc: `plan_finish_text(end, due, cal) -> str`, `cal` required

## Edges

TaskboardApp.action_due_bump ──▶ add_workdays
TaskboardApp.action_due_bump ──▶ task_calendar
TaskboardApp._open_board ──▶ TaskboardApp._announce_working_days
plan_finish_text ──▶ workdays_between
plan_finish_callers ──▶ plan_finish_text
plan_finish_callers ──▶ project_calendar
