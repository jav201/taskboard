# Code-Wire extractor report

- Marks found: 15
- Graph nodes parsed: 17
- Real calls between marked nodes: 27
- Findings: 12 (11 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 925
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 2 |
| Parameter unannotated in code (cannot compare) | 9 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `TaskboardApp._tick` | `TaskboardApp.refresh_view` | taskboard/app.py:2981 |
| `TaskboardApp.refresh_view` | `_band_facts` | taskboard/views.py:5976 |
| `TaskboardApp.refresh_view` | `_gantt_frame.<locals>.span_row` | taskboard/views.py:3818, taskboard/views.py:3821, taskboard/views.py:3827, taskboard/views.py:3873 |
| `TaskboardApp.refresh_view` | `_gantt_legend` | taskboard/views.py:3633 |
| `TaskboardApp.refresh_view` | `_gantt_span` | prototypes/present_portfolio/portfolio_proto.py:154, taskboard/views.py:7594 |
| `TaskboardApp.refresh_view` | `_pad` | prototypes/present_portfolio/portfolio_proto.py:160, prototypes/present_portfolio/portfolio_proto.py:202, prototypes/present_portfolio/portfolio_proto.py:234, prototypes/present_portfolio/portfolio_proto.py:235, prototypes/present_portfolio/portfolio_proto.py:330, prototypes/present_portfolio/portfolio_proto.py:338, prototypes/present_portfolio/portfolio_proto.py:351, prototypes/present_portfolio/portfolio_proto.py:360, prototypes/present_portfolio/portfolio_proto.py:363, prototypes/present_portfolio/portfolio_proto.py:365, prototypes/present_views/views_d.py:214, prototypes/present_views/views_d.py:220, prototypes/present_views/views_d.py:71, prototypes/present_views/views_d.py:72, prototypes/present_views/views_proto.py:107, taskboard/views.py:1254, taskboard/views.py:1257, taskboard/views.py:1931, taskboard/views.py:1956, taskboard/views.py:1965, taskboard/views.py:1968, taskboard/views.py:3566, taskboard/views.py:3685, taskboard/views.py:3688, taskboard/views.py:3735, taskboard/views.py:3736, taskboard/views.py:3830, taskboard/views.py:3876, taskboard/views.py:3879, taskboard/views.py:7440, taskboard/views.py:7443, taskboard/views.py:7597, taskboard/views.py:7621, taskboard/views.py:7640, taskboard/views.py:7662, taskboard/views.py:7663, taskboard/views.py:7680, taskboard/views.py:7693, taskboard/views.py:7723, taskboard/views.py:7728, taskboard/views.py:7758, taskboard/views.py:7771, taskboard/views.py:7773, taskboard/views.py:7782 |
| `TaskboardApp.refresh_view` | `_strip` | prototypes/present_portfolio/portfolio_proto.py:327, prototypes/present_views/views_d.py:70, taskboard/views.py:1135, taskboard/views.py:1156, taskboard/views.py:1157, taskboard/views.py:1857, taskboard/views.py:4123, taskboard/views.py:4245, taskboard/views.py:4370, taskboard/views.py:4428, taskboard/views.py:5289, taskboard/views.py:669, taskboard/views.py:675, taskboard/views.py:7698 |
| `_band_facts` | `plan_finish_text` | taskboard/views.py:5893 |
| `_band_facts` | `project_end` | taskboard/views.py:5891 |
| `_gantt_frame.<locals>.span_row` | `_gantt_span` | taskboard/views.py:3744 |
| `_gantt_frame.<locals>.span_row` | `_pad` | taskboard/views.py:3498, taskboard/views.py:3685, taskboard/views.py:3688 |
| `_gantt_frame.<locals>.span_row` | `_place_finish` | taskboard/views.py:3756 |
| `_gantt_frame.<locals>.span_row` | `plan_finish_text` | taskboard/views.py:3756 |
| `_gantt_frame.<locals>.span_row` | `project_end` | taskboard/views.py:3743 |
| `_gantt_legend` | `_pad` | taskboard/views.py:3617 |
| `_gantt_legend` | `_strip` | taskboard/views.py:3616 |
| `_pad` | `_strip` | taskboard/views.py:1646 |
| `legend_entries` | `_band_facts` | taskboard/views.py:5976 |
| `legend_entries` | `_gantt_frame.<locals>.span_row` | taskboard/views.py:3818, taskboard/views.py:3821, taskboard/views.py:3827, taskboard/views.py:3873 |
| `legend_entries` | `_pad` | taskboard/views.py:3566, taskboard/views.py:3685, taskboard/views.py:3688, taskboard/views.py:3735, taskboard/views.py:3736, taskboard/views.py:3830, taskboard/views.py:3876, taskboard/views.py:3879 |
| `legend_entries` | `_strip` | taskboard/views.py:669, taskboard/views.py:675 |
| `plan_move` | `project_end` | taskboard/models.py:2250, taskboard/models.py:2251 |
| `render_chainmap` | `TaskboardApp.refresh_view` | prototypes/capture_round/proto.py:1429, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/people_round/proto.py:1068 |
| `render_chainmap` | `_pad` | taskboard/views.py:6622 |
| `render_chainmap` | `_strip` | taskboard/views.py:6593, taskboard/views.py:6597, taskboard/views.py:6621, taskboard/views.py:669, taskboard/views.py:675, taskboard/views.py:6965, taskboard/views.py:6992 |
| `render_chainmap` | `plan_finish_text` | taskboard/views.py:6873 |
| `render_chainmap` | `project_end` | taskboard/views.py:6873 |

Top-level sites (no marked node above them):

- `TaskboardApp._cascade_toast`: taskboard/app.py:3971
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, taskboard/app.py:101, taskboard/app.py:1317, taskboard/app.py:1335, taskboard/app.py:2002, taskboard/app.py:2185, taskboard/app.py:2523, taskboard/app.py:2603, taskboard/app.py:2705, taskboard/app.py:2757, taskboard/app.py:2880, taskboard/app.py:2904, taskboard/app.py:3175, taskboard/app.py:3414, taskboard/app.py:3420, taskboard/app.py:3426, taskboard/app.py:3441, taskboard/app.py:3447, taskboard/app.py:3453, taskboard/app.py:3498, taskboard/app.py:3552, taskboard/app.py:3570, taskboard/app.py:3628, taskboard/app.py:3683, taskboard/app.py:3695, taskboard/app.py:3823, taskboard/app.py:3969, taskboard/app.py:4013, taskboard/app.py:4033, taskboard/app.py:4084, taskboard/app.py:4097, taskboard/app.py:4113, taskboard/app.py:4123, taskboard/app.py:4143, taskboard/app.py:4253, taskboard/app.py:4260, taskboard/app.py:4324, taskboard/app.py:4347, taskboard/app.py:4379, taskboard/app.py:4398, taskboard/app.py:4406, taskboard/app.py:4414, taskboard/app.py:4437, taskboard/app.py:4461, taskboard/app.py:4475, taskboard/app.py:4490, taskboard/app.py:4496, taskboard/app.py:4505, taskboard/app.py:4523, taskboard/app.py:4528, taskboard/app.py:4533, taskboard/app.py:4543, taskboard/app.py:4560, taskboard/app.py:4569, taskboard/app.py:4578, taskboard/app.py:4591, taskboard/app.py:4623, taskboard/app.py:4635, taskboard/app.py:4640, taskboard/app.py:4661, taskboard/app.py:4680, taskboard/app.py:4770, taskboard/app.py:4798, taskboard/app.py:4818, taskboard/app.py:4863, taskboard/app.py:4867, taskboard/app.py:4933, taskboard/app.py:846, taskboard/app.py:875, taskboard/modals.py:1571, taskboard/modals.py:1691, taskboard/modals.py:1707, taskboard/modals.py:2884
- `_gantt_span`: prototypes/milestone_row/proto.py:342, prototypes/present_rulers/app_capture.py:104, taskboard/views.py:7911
- `_pad`: prototypes/milestone_marks/proto.py:261, prototypes/milestone_marks/proto.py:307, prototypes/milestone_marks/proto.py:327, prototypes/milestone_marks/proto.py:330, prototypes/milestone_marks/proto.py:361, prototypes/milestone_marks/proto.py:388, prototypes/milestone_row/proto.py:323, prototypes/milestone_row/proto.py:324, prototypes/people_round/proto.py:218, prototypes/present_portfolio/portfolio_proto.py:136, prototypes/present_rulers/app_capture.py:107, prototypes/present_rulers/app_capture.py:122, prototypes/present_rulers/app_capture.py:147, prototypes/present_rulers/proto.py:124, prototypes/present_rulers/proto.py:153, prototypes/present_rulers/proto.py:160, prototypes/present_rulers/proto.py:91, prototypes/present_rulers/proto.py:92, prototypes/present_views/views_d.py:116, prototypes/present_views/views_d.py:119, prototypes/present_views/views_d.py:125, prototypes/present_views/views_d.py:133, prototypes/present_views/views_d.py:136, prototypes/present_views/views_d.py:145, prototypes/present_views/views_d.py:163, prototypes/present_views/views_d.py:164, prototypes/present_views/views_d.py:168, prototypes/present_views/views_d.py:176, prototypes/present_views/views_d.py:180, prototypes/present_views/views_d.py:183, prototypes/present_views/views_d.py:203, prototypes/present_views/views_d.py:206, prototypes/present_views/views_d.py:89, prototypes/present_views/views_proto.py:125, prototypes/present_views/views_proto.py:136, prototypes/present_views/views_proto.py:142, prototypes/present_views/views_proto.py:149, prototypes/present_views/views_proto.py:158, prototypes/present_views/views_proto.py:190, prototypes/present_views/views_proto.py:248, prototypes/present_views/views_proto.py:263, prototypes/present_views/views_proto.py:270, prototypes/present_views/views_proto.py:292, prototypes/present_views/views_proto.py:294, prototypes/present_views/views_proto.py:360, prototypes/present_views/views_proto.py:375, prototypes/present_views/views_proto.py:404, prototypes/present_views/views_proto.py:405, prototypes/present_views/views_proto.py:407, prototypes/present_views/views_proto.py:409, prototypes/present_views/views_proto.py:82, taskboard/app.py:2269, taskboard/app.py:2286, taskboard/views.py:7409, taskboard/views.py:7475, taskboard/views.py:7528, taskboard/views.py:7570, taskboard/views.py:7893, taskboard/views.py:7913, taskboard/views.py:7944, taskboard/views.py:7945, taskboard/views.py:8009, taskboard/views.py:8063, taskboard/views.py:8071, taskboard/views.py:8075, taskboard/views.py:8077
- `_strip`: .fast-dev-flow/probes/_probe_identity.py:72, prototypes/kanban_priority/proto.py:145, prototypes/kanban_variants.py:176, prototypes/kanban_variants.py:329, prototypes/lanes_gauge/proto.py:188, prototypes/lanes_gauge/proto.py:444, prototypes/lanes_gauge/proto.py:483, prototypes/lanes_gauge/proto.py:875, prototypes/lanes_gauge/proto.py:876, prototypes/milestone_marks/proto.py:385, prototypes/next_level/proto.py:225, prototypes/next_level/proto.py:239, prototypes/next_level/proto.py:496, prototypes/present_views/views_d.py:86, prototypes/present_views/views_proto.py:130, prototypes/present_views/views_proto.py:133, prototypes/present_views/views_proto.py:287, prototypes/present_views/views_proto.py:355, prototypes/present_views/views_proto.py:359, prototypes/present_views/views_proto.py:361, prototypes/present_views/views_proto.py:362, prototypes/verify_language.py:8933, taskboard/views.py:7523
- `legend_entries`: taskboard/modals.py:3360
- `plan_move`: taskboard/app.py:3957

## Graph node without mark (no code yet)

- `taskboard/app.py` — `BoardView`
- `taskboard/app.py` — `TaskboardApp._repaint_flow`

## Parameter unannotated in code (cannot compare)

- `taskboard/app.py:3859` — `plan` has no annotation (graph: `Plan`)
- `taskboard/views.py:3054` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:6761` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6761` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6761` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6761` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:6761` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:6761` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6761` — `line_map` has no annotation (graph: `Optional[dict]`)

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 14 replaced by a later graph: `BoardView`, `TaskboardApp._tick`, `TaskboardApp._repaint_flow`, `TaskboardApp.refresh_view`, `_strip`, `_pad`, `plan_move`, `TaskboardApp._cascade_toast`, `_gantt_frame.<locals>.span_row`, `_gantt_span`, `_band_facts`, `render_chainmap`, `legend_entries`, `_gantt_legend`
