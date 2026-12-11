# Batch-end E2 extraction — batch 2026-12-10-batch-01

Run on a throwaway clone of `feat/ux-a-batch2`. The six prototype graphs were layered in
increment order:
- incB1;
- incB2;
- incB3 G1, G2;
- incB4 G1, G2.

Tools: `codewire_marks.py --layered`, then `codewire_extract.py --layered --path taskboard`.
`marks=23 graph_nodes=27 calls=30 findings=26 parse_failures=0`.

A first run found eight unmarked nodes and two signature drifts. Those were graph errors,
corrected before this run (commit "graphs name the real class…"):
- `App.*` named the class `TaskboardApp` wrongly.
- The gantt nodes carried abbreviated signatures.
- `gantt_day_row` returns `tuple[list[str], dict]`, not `str`.

## Rulings on the list

- **R-BE-1 — unmarked nodes, accepted.**
  - `DateWordError` and `Calendar` are classes, which the marker does not mark (a tool
    limit). Their behaviour is covered by TC-5241.. and TC-5251.
  - `plan_finish_callers` is an aggregate node for the three call seats. Each seat is
    covered by TC-5282 / AT-5123.
  - `dependencies` is `pyproject.toml`, outside the Python extractor.
- **R-BE-2 — unannotated parameters and returns, accepted.** These are the pre-existing
  signatures of `_gantt_frame`, `render_chainmap`, `_chainmap_band_rule`, `gantt_day_row`
  and `_cascade_toast`. The batch did not add the missing annotations; adding them is out
  of scope (surgical changes).
- **R-BE-3 — `tick` default.** The code's default is `0`; the graph said `None`. The graph is
  corrected. It is a graph-text error, not a behaviour drift.
- **R-BE-4 — `_read_dates` output type, accepted.** `Optional[tuple[Optional[str],
  Optional[str]]]` and `tuple[str | None, str | None] | None` are the same type, written two
  ways.

No finding is a behaviour drift between the approved graphs and the code.

## The extractor's report

# Code-Wire extractor report

- Marks found: 23
- Graph nodes parsed: 27
- Real calls between marked nodes: 30
- Findings: 26 (25 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 925
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 4 |
| Parameter unannotated in code (cannot compare) | 18 |
| Default value mismatch | 1 |
| Output type mismatch | 1 |
| Return unannotated in code (cannot compare) | 1 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `DatePickerMixin._read_dates` | `read_date_word` | taskboard/modals.py:411 |
| `DatePickerMixin._read_dates` | `refusal_notice` | taskboard/modals.py:413 |
| `TaskboardApp._open_board` | `TaskboardApp._announce_working_days` | taskboard/app.py:2624 |
| `TaskboardApp._open_board` | `_gantt_frame` | taskboard/views.py:3636 |
| `TaskboardApp._open_board` | `band_rule_facts` | taskboard/views.py:6114 |
| `TaskboardApp._open_board` | `board_calendar` | taskboard/app.py:2821 |
| `TaskboardApp.action_due_bump` | `TaskboardApp._cascade_toast` | taskboard/app.py:4008 |
| `TaskboardApp.action_due_bump` | `_gantt_frame` | taskboard/views.py:3636 |
| `TaskboardApp.action_due_bump` | `add_workdays` | taskboard/app.py:3877 |
| `TaskboardApp.action_due_bump` | `band_rule_facts` | taskboard/views.py:6114 |
| `TaskboardApp.action_due_bump` | `plan_move` | taskboard/app.py:3994 |
| `TaskboardApp.action_due_bump` | `task_calendar` | taskboard/app.py:3875 |
| `_gantt_frame` | `GanttAxis.weekends` | taskboard/views.py:3688 |
| `_gantt_frame` | `board_calendar` | taskboard/models.py:2250, taskboard/views.py:3687 |
| `_gantt_frame` | `gantt_day_row` | taskboard/views.py:3736 |
| `_gantt_frame` | `plan_finish_text` | taskboard/views.py:3766 |
| `band_rule_facts` | `_band_facts` | taskboard/views.py:5998, taskboard/views.py:6013 |
| `band_rule_facts` | `board_calendar` | taskboard/models.py:2250 |
| `band_rule_facts` | `plan_finish_text` | taskboard/views.py:6002 |
| `board_calendar` | `national_holidays` | taskboard/models.py:2219 |
| `gantt_day_row` | `GanttAxis.weekends` | taskboard/views.py:3403 |
| `plan_finish_text` | `workdays_between` | taskboard/views.py:3118 |
| `plan_move` | `add_workdays` | taskboard/dates.py:196, taskboard/models.py:2320, taskboard/models.py:2321 |
| `plan_move` | `board_calendar` | taskboard/models.py:2250 |
| `plan_move` | `task_calendar` | taskboard/models.py:2306, taskboard/models.py:2318, taskboard/models.py:2335 |
| `plan_move` | `workdays_between` | taskboard/models.py:2268, taskboard/models.py:2272, taskboard/models.py:2308, taskboard/models.py:2310, taskboard/models.py:2327, taskboard/models.py:2381 |
| `render_chainmap` | `_chainmap_band_rule` | taskboard/views.py:6923, taskboard/views.py:6968 |
| `render_chainmap` | `board_calendar` | taskboard/models.py:2250 |
| `render_chainmap` | `plan_finish_text` | taskboard/views.py:6920 |
| `task_calendar` | `board_calendar` | taskboard/models.py:2244 |

Top-level sites (no marked node above them):

- `GanttAxis.weekends`: prototypes/milestone_marks/proto.py:306, prototypes/milestone_row/proto.py:320
- `ProjectModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1477, taskboard/modals.py:2853
- `TaskModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1323, taskboard/modals.py:2853
- `TaskboardApp._open_board`: taskboard/app.py:2456, taskboard/app.py:2673, taskboard/app.py:2702, taskboard/app.py:810, taskboard/app.py:929
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:9230, taskboard/views.py:9418
- `band_rule_facts`: taskboard/views.py:9356
- `gantt_day_row`: prototypes/present_portfolio/portfolio_proto.py:223, prototypes/present_rulers/proto.py:81 (ref), taskboard/views.py:7705, taskboard/views.py:7980

## Graph node without mark (no code yet)

- `taskboard/dates.py` — `DateWordError`
- `taskboard/dates.py` — `Calendar`
- `taskboard/views.py` — `plan_finish_callers`
- `pyproject.toml` — `dependencies`

## Parameter unannotated in code (cannot compare)

- `taskboard/views.py:6621` — `pr` has no annotation (graph: `Project`)
- `taskboard/views.py:6808` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6808` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6808` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6808` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:6808` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:6808` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6808` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/app.py:3896` — `plan` has no annotation (graph: `Plan`)
- `taskboard/views.py:3345` — `echo` has no annotation (graph: `object`)
- `taskboard/views.py:3650` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3650` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3650` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:3650` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3650` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3650` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3650` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3650` — `tick` has no annotation (graph: `Optional[int]`)

## Default value mismatch

- `taskboard/views.py:3650` — `tick`: graph default `None` vs code default `0`

## Output type mismatch

- `taskboard/modals.py:397` — graph `Optional[tuple[Optional[str], Optional[str]]]` vs code `tuple[str | None, str | None] | None`

## Return unannotated in code (cannot compare)

- `taskboard/views.py:3650` — graph `Text`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 2 replaced by a later graph: `board_calendar`, `TaskboardApp._announce_working_days`
