# Code-Wire prototype — incB3 group G1 (dates.py, models.py) — the working day and the cascade

Only the differences from `graph-baseline-B3.cw.md`. Interface: `interfaces.md` I-B3-1 (provided here) and I-B3-2 (provided here). TODAY Wednesday 2026-12-09; every example is in `examples/examples.json`.

## Nodes

Calendar
req: LLR-5121.1
in: frozenset[int] weekend; frozenset[date] holidays
out: Calendar cal
func: NEW (I-B3-1), frozen dataclass; defaults weekend {5, 6}, no holidays; `is_workday(d)` is `d.weekday() not in weekend and d not in holidays`; `__post_init__` raises ValueError when the weekend holds all seven days
module: taskboard/dates.py
examples: (TC-5251) 2026-12-11 working; 12-12 not; 12-13 not; 12-14 working

add_workdays
req: LLR-5121.2
in: date d; int n; Calendar cal
out: date moved
func: NEW (I-B3-1), pure: n == 0 → d; else step one day at a time in n's direction, counting a step only when it lands on a working day, until |n| are counted
module: taskboard/dates.py
examples: (TC-5252) 12-11 +1 → 12-14; 12-12 +1 → 12-14; 12-13 −1 → 12-11; 12-12 +0 → 12-12

workdays_between
req: LLR-5121.3
in: date a; date b; Calendar cal
out: int count
func: NEW (I-B3-1), pure: working days d with a < d ≤ b; when b < a, minus the count for (b, a]. Also `last_workday_on_or_before(d, cal)` and `first_workday_after(d, cal)` (= `add_workdays(d, 1, cal)`) beside it
module: taskboard/dates.py
examples: (TC-5253) (12-11, 12-14) → 1; (12-14, 12-11) → −1; (12-09, 12-16) → 5; (12-12, 12-13) → 0

task_calendar
req: LLR-5121.1
in: Board board; Task task
out: Calendar cal
func: NEW (I-B3-2, R-E3-9): the calendar that measures and moves this task. incB3: `board_calendar(board)`. The per-step team calendar later returns the step's, else its project's, else the board's. `project_calendar(board, project_id)` beside it returns `board_calendar(board)` in incB3
module: taskboard/models.py
examples: any task → the board calendar

board_calendar
req: LLR-5121.1
in: Board board
out: Calendar cal
func: NEW (I-B3-2): `Calendar()` for every board in incB3 (the setting is not read, R-E1-7); incB4 adds the holidays
module: taskboard/models.py
examples: any board → weekend {5, 6}, no holidays

plan_move
req: LLR-5123.1, LLR-5123.2, LLR-5123.3, LLR-5123.4, LLR-5123.5, LLR-5125.1
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: CHANGED. Each task's calendar is `task_calendar(board, task)` (R-E3-9): the moved task's for its own working-day measures, each dependent's own for its push amount and its move. The moved task's own dates still shift by the deltas in CALENDAR days (the editor's typed dates and the app's computed targets arrive as calendar deltas, R-E1-8). `put(w, k)` shifts each dependent date by `add_workdays(x, k, cal)`. `push`/`push_delta`: the push amount `_push_amount(ws, wd, pdue, cal)` = `workdays_between(ws, first_workday_after(pdue))` when ws ≤ pdue, else 0; with no start, `workdays_between(wd, first workday on or after pdue)` when wd < pdue, else 0 (R-E3-11); `k = max(new − old)` as on base (`push` counts old as 0). `together`: `n = workdays_between(old due, new due)` of the moved task; when n != 0, `put(w, n)` for the open downstream (R-E3-12). `over`: `workdays_between(last_workday_on_or_before(pdue), last_workday_on_or_before(nd))` when nd > pdue. `plan.conflicts` and `new_conflicts` keep the calendar `_cascade_overlap` (shown amounts stay calendar days, R-E1-6). `plan.shift` holds working days for dependents; `plan.lead_wd` (new Plan field) is `workdays_between` of the moved task's old and new due, or of its start when only the start moved, in the moved task's calendar (R-E3-7)
module: taskboard/models.py
examples: (TC-5271) predecessor due 12-10, due_delta +1 → 12-11; dependent 12-11..12-14 → 12-14..12-15; predecessor 12-11 → 12-14 (delta 3) → dependent 12-14..12-16 → 12-15..12-17
examples: (TC-5272) no-start dependent due 12-11: predecessor due → 12-14 gives 12-14; predecessor due → 12-12 gives 12-14
examples: (TC-5273) together: due 12-11 → 12-14 (delta 3, 1 working day): downstream 12-14..12-15 → 12-15..12-16; due 12-18 → 12-21
examples: (TC-5275) moved task due 12-10 with due_delta +2 → its due 12-12 (calendar, as typed); dependent starting 12-11 → 12-14
examples: (TC-5291) project due 12-11, task due 12-11 moved to 12-14 → `project_over` 1, `lead_wd` 1
examples: (AT-5122) chain A→B→C, `+` on A → B 12-14..12-15, C 12-16..12-17, shifts 1 and 1, `project_over` 4 (before 3)
examples: (R-E3-11) no-start dependent due 12-12 (Saturday), predecessor due 12-12 → not moved

## Entities

[Interface: dates working days (I-B3-1)]
desc: `Calendar`, `add_workdays`, `workdays_between`, `last_workday_on_or_before`, `first_workday_after`, as pinned in `interfaces.md`

[Interface: board_calendar (I-B3-2)]
desc: `board_calendar(board) -> Calendar`

## Edges

plan_move ──▶ task_calendar
task_calendar ──▶ board_calendar
plan_move ──▶ add_workdays
plan_move ──▶ workdays_between
board_calendar ──▶ Calendar
