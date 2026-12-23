# Code-Wire extractor report

- Marks found: 20
- Graph nodes parsed: 29
- Real calls between marked nodes: 20
- Findings: 78 (72 drift, 6 info)
- Ambiguous call resolutions (a name matched several defs): 1195
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 9 |
| Input type mismatch | 7 |
| Parameter unannotated in code (cannot compare) | 40 |
| Default value mismatch | 3 |
| Output type mismatch | 9 |
| Return unannotated in code (cannot compare) | 4 |
| Info: graph names the bare container only (loose match) | 6 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `CaptureView._idle` | `CaptureView._flush` | taskboard/app.py:2330 |
| `PlanView._paint` | `PlanView._compose_frame` | taskboard/plan_view.py:930 |
| `TaskboardApp.action_quit` | `CaptureView._flush` | taskboard/app.py:3559 |
| `TaskboardApp.action_quit` | `PlanView._paint` | taskboard/app.py:3728 |
| `TaskboardApp.action_toggle_presentation` | `PlanView._paint` | taskboard/app.py:3728 |
| `TaskboardApp.action_toggle_presentation` | `TaskboardApp.refresh_view` | taskboard/app.py:6588, taskboard/app.py:6894, taskboard/app.py:6899, taskboard/app.py:6904, taskboard/app.py:6937 |
| `TaskboardApp.refresh_view` | `PlanView._paint` | taskboard/app.py:3728 |
| `TaskboardApp.refresh_view` | `TaskboardApp._stage_scope` | taskboard/app.py:4827, taskboard/app.py:4948, taskboard/app.py:6352 |
| `TaskboardApp.refresh_view` | `plan.schedule` | taskboard/plan_view.py:152 |
| `TaskboardApp.refresh_view` | `render_view` | taskboard/app.py:6373 |
| `plan.schedule` | `plan._blocks` | taskboard/plan.py:772 |
| `plan.schedule` | `plan._layout` | taskboard/plan.py:774, taskboard/plan.py:778, taskboard/plan.py:786, taskboard/plan.py:798 |
| `plan.schedule` | `plan._window` | taskboard/plan.py:789, taskboard/plan.py:806 |
| `postmortem_view.compile_for` | `plan._real_days` | taskboard/plan.py:305 |
| `render_gantt` | `_gantt_frame` | taskboard/views.py:3798 |
| `render_view` | `plan.schedule` | taskboard/plan_view.py:152 |
| `render_view` | `render_gantt` | _prototypes/gantt_line_circle.py:147, taskboard/views.py:10247, taskboard/views.py:10255 |
| `render_view` | `stage_gantt` | taskboard/views.py:10225 |
| `stage_gantt` | `TaskboardApp.refresh_view` | prototypes/capture_round/proto.py:1429, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/people_round/proto.py:1068 |
| `stage_gantt` | `render_view` | .fast-dev-flow/probes/_probe_collision.py:33, .fast-dev-flow/probes/_probe_premises.py:62 |

Top-level sites (no marked node above them):

- `CaptureView._flush`: taskboard/app.py:2429, taskboard/app.py:2763
- `CaptureView.on_text_area_changed`: prototypes/capture_round/proto.py:1316, prototypes/people_round/proto.py:695, prototypes/people_round/proto.py:882
- `PlanView._compose_frame`: taskboard/plan_view.py:902
- `PlanView._paint`: taskboard/app.py:1441, taskboard/plan_view.py:844, taskboard/plan_view.py:887, taskboard/plan_view.py:891, taskboard/ribbon.py:225, taskboard/ribbon.py:251
- `TaskboardApp._stage_scope`: taskboard/app.py:4980, taskboard/app.py:5126, taskboard/app.py:7085, taskboard/app.py:7117
- `TaskboardApp.action_quit`: taskboard/app.py:1000
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, taskboard/app.py:134, taskboard/app.py:150, taskboard/app.py:1528, taskboard/app.py:1546, taskboard/app.py:2575, taskboard/app.py:2629, taskboard/app.py:2827, taskboard/app.py:2881, taskboard/app.py:3374, taskboard/app.py:3448, taskboard/app.py:3470, taskboard/app.py:3477, taskboard/app.py:3501, taskboard/app.py:3608, taskboard/app.py:3984, taskboard/app.py:4080, taskboard/app.py:4138, taskboard/app.py:4286, taskboard/app.py:4312, taskboard/app.py:4411, taskboard/app.py:4688, taskboard/app.py:4993, taskboard/app.py:5000, taskboard/app.py:5006, taskboard/app.py:5012, taskboard/app.py:5027, taskboard/app.py:5033, taskboard/app.py:5039, taskboard/app.py:5101, taskboard/app.py:5162, taskboard/app.py:5169, taskboard/app.py:5224, taskboard/app.py:5251, taskboard/app.py:5315, taskboard/app.py:5386, taskboard/app.py:5398, taskboard/app.py:5535, taskboard/app.py:5678, taskboard/app.py:5685, taskboard/app.py:5869, taskboard/app.py:5876, taskboard/app.py:5924, taskboard/app.py:5944, taskboard/app.py:5995, taskboard/app.py:6480, taskboard/app.py:6487, taskboard/app.py:6561, taskboard/app.py:6667, taskboard/app.py:6686, taskboard/app.py:6694, taskboard/app.py:6702, taskboard/app.py:6743, taskboard/app.py:6803, taskboard/app.py:6815, taskboard/app.py:6829, taskboard/app.py:6844, taskboard/app.py:6850, taskboard/app.py:6860, taskboard/app.py:6866, taskboard/app.py:6875, taskboard/app.py:6953, taskboard/app.py:6976, taskboard/app.py:6985, taskboard/app.py:6994, taskboard/app.py:7043, taskboard/app.py:7060, taskboard/app.py:7098, taskboard/app.py:7122, taskboard/app.py:7128, taskboard/app.py:7152, taskboard/app.py:7210, taskboard/app.py:7222, taskboard/app.py:7347, taskboard/app.py:7354, taskboard/app.py:7387, taskboard/app.py:7521, taskboard/app.py:7551, taskboard/app.py:7577, taskboard/app.py:7628, taskboard/app.py:7632, taskboard/app.py:7798, taskboard/app.py:8003, taskboard/app.py:8083, taskboard/app.py:8159, taskboard/app.py:8163, taskboard/app.py:966, taskboard/app.py:995, taskboard/modals.py:2137, taskboard/modals.py:2257, taskboard/modals.py:2273, taskboard/modals.py:3616
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:11018, taskboard/views.py:11206
- `plan._window`: taskboard/plan.py:494, taskboard/plan.py:499
- `postmortem_view.compile_for`: taskboard/app.py:7870, taskboard/postmortem_view.py:1182
- `render_gantt`: _prototypes/gantt_circle_pulse.py:135, prototypes/capture_gantt_shipped.py:39, prototypes/next_level/capture.py:100 (ref), prototypes/next_level/proto.py:209

## Graph node without mark (no code yet)

- `tests/test_report_cli.py` — `test_report_cli.resolve_report_day`
- `tests/test_report_cli.py` — `test_report_cli.cli`
- `tests/test_plan_view_app.py` — `test_plan_view_app._run_burst_deterministic`
- `tests/test_plan_view_app.py` — `test_plan_view_app.test_at_5842_the_bars_live`
- `tests/test_milestone_row_at.py` — `test_milestone_row_at.board_frame`
- `tests/test_postmortem_bounds.py` — `test_postmortem_bounds.test_tc_7256_the_load_within_200_ms`
- `tests/test_postmortem_bounds.py` — `test_postmortem_bounds.test_tc_7256_deterministic_op_counts`
- `tests/test_postmortem_bounds.py` — `test_postmortem_bounds.test_tc_7257_deterministic_op_counts`
- `taskboard/plan.py` — `plan._WorkdayTable`

## Input type mismatch

- `taskboard/views.py:10177` — `team_state`: graph `object` vs code `TeamState | None`
- `taskboard/views.py:10177` — `team_filter`: graph `Optional[str]` vs code `str`
- `taskboard/views.py:10177` — `setup_state`: graph `object` vs code `dict | None`
- `taskboard/views.py:10177` — `stage_sel`: graph `object` vs code `tuple | None`
- `taskboard/plan.py:511` — `wd`: graph `Optional[object]` vs code `_WorkdayTable | None`
- `taskboard/plan.py:620` — `wd`: graph `Optional[object]` vs code `_WorkdayTable | None`
- `taskboard/plan.py:653` — `wd`: graph `Optional[object]` vs code `_WorkdayTable | None`

## Parameter unannotated in code (cannot compare)

- `taskboard/views.py:3791` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3791` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3791` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:3791` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3791` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3791` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3791` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3791` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:3813` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3813` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3813` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:3813` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3813` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3813` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3813` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3813` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:5155` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5155` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:10177` — `mode` has no annotation (graph: `str`)
- `taskboard/views.py:10177` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:10177` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:10177` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10177` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:10177` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:10177` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:10177` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:10177` — `presentation` has no annotation (graph: `str`)
- `taskboard/views.py:10177` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:10177` — `kanban_sort` has no annotation (graph: `str`)
- `taskboard/views.py:10177` — `kanban_group` has no annotation (graph: `str`)
- `taskboard/views.py:10177` — `kanban_collapsed` has no annotation (graph: `bool`)
- `taskboard/views.py:10177` — `kanban_focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10177` — `gantt_focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10177` — `gantt_previous` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10177` — `lanes_presentation` has no annotation (graph: `str`)
- `taskboard/views.py:10177` — `focus_presentation` has no annotation (graph: `str`)
- `taskboard/app.py:2333` — `event` has no annotation (graph: `object`)
- `taskboard/plan.py:620` — `blocks` has no annotation (graph: `list`)
- `taskboard/postmortem_view.py:1061` — `board` has no annotation (graph: `Board`)
- `taskboard/postmortem_view.py:1061` — `board_path` has no annotation (graph: `object`)

## Default value mismatch

- `taskboard/views.py:10177` — `lanes_presentation`: graph default `"grid"` vs code default `'waves'`
- `taskboard/views.py:10177` — `focus_presentation`: graph default `"tiles"` vs code default `'cards'`
- `taskboard/views.py:10177` — `team_filter`: graph default `None` vs code default `'equipo'`

## Output type mismatch

- `taskboard/views.py:3791` — graph `None` vs code `Text`
- `taskboard/views.py:5155` — graph `None` vs code `tuple[Text, dict]`
- `taskboard/views.py:10177` — graph `None` vs code `Text`
- `taskboard/app.py:2348` — graph `None` vs code `bool`
- `taskboard/plan.py:278` — graph `None` vs code `int`
- `taskboard/plan.py:620` — graph `None` vs code `tuple[Row, ...]`
- `taskboard/plan.py:653` — graph `None` vs code `list[date]`
- `taskboard/plan.py:711` — graph `None` vs code `Schedule`
- `taskboard/plan_view.py:937` — graph `None` vs code `dict`

## Return unannotated in code (cannot compare)

- `taskboard/views.py:3813` — graph `None`, no return annotation
- `taskboard/app.py:4926` — graph `None`, no return annotation
- `taskboard/plan.py:511` — graph `None`, no return annotation
- `taskboard/postmortem_view.py:1061` — graph `None`, no return annotation

## Info: graph names the bare container only (loose match)

- `taskboard/plan.py:511` — `busy`: graph `Sequence` vs code `Sequence[tuple[date, date, str]]`
- `taskboard/plan.py:620` — `steps`: graph `Sequence` vs code `Sequence[Step]`
- `taskboard/plan.py:620` — `sizes`: graph `Sequence` vs code `Sequence[Size]`
- `taskboard/plan.py:711` — `steps`: graph `Sequence` vs code `Sequence[Step]`
- `taskboard/plan.py:711` — `sizes`: graph `Sequence` vs code `Sequence[Size]`
- `taskboard/plan.py:711` — `busy`: graph `Sequence` vs code `Sequence[tuple[date, date, str]]`
