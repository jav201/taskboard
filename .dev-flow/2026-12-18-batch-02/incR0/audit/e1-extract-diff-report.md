# Code-Wire extractor report

- Marks found: 77
- Graph nodes parsed: 103
- Real calls between marked nodes: 152
- Findings: 113 (105 drift, 8 info)
- Ambiguous call resolutions (a name matched several defs): 1080
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 26 |
| Input in graph, not a parameter in code | 3 |
| Parameter in code, not an input in graph | 18 |
| Input type mismatch | 6 |
| Parameter unannotated in code (cannot compare) | 37 |
| Default value mismatch | 4 |
| Output type mismatch | 10 |
| Return unannotated in code (cannot compare) | 1 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 7 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `PlanArea._on_paste` | `clean_paste` | taskboard/plan_view.py:764 |
| `PlanArea.edit` | `TaskboardApp.notify` | taskboard/plan_view.py:754 |
| `PlanView._paint` | `_plain_line` | taskboard/views.py:4185 |
| `PlanView._paint` | `board_rows` | taskboard/plan_view.py:1012 |
| `PlanView._paint` | `cue_rows` | taskboard/plan_view.py:1002, taskboard/plan_view.py:1014 |
| `PlanView._paint` | `field_height` | taskboard/plan_view.py:979 |
| `PlanView._paint` | `fit` | taskboard/views.py:4185 |
| `PlanView._paint` | `foot_rows` | taskboard/plan_view.py:1015 |
| `PlanView._paint` | `header_text` | taskboard/plan_view.py:983 |
| `PlanView._paint` | `key_line` | taskboard/plan_view.py:1016 |
| `PlanView._paint` | `legend_text` | taskboard/plan_view.py:984 |
| `PlanView._paint` | `line_row` | taskboard/plan_view.py:997 |
| `PlanView._paint` | `plan_axis` | taskboard/plan_view.py:974 |
| `PlanView._paint` | `plan_widths` | taskboard/plan_view.py:968 |
| `PlanView._paint` | `project_row` | taskboard/plan_view.py:986 |
| `PlanView._paint` | `readback_text` | taskboard/plan_view.py:1004 |
| `PlanView._paint` | `ruler_texts` | taskboard/plan_view.py:985 |
| `PlanView._paint` | `slot_rows` | taskboard/plan_view.py:1005 |
| `PlanView._paint` | `verdict_rows` | taskboard/plan_view.py:1008 |
| `PlanView._paint` | `wait_rows` | taskboard/plan_view.py:1009 |
| `PlanView._paint` | `where_rows` | taskboard/plan_view.py:1011 |
| `PlanView._preview` | `_plain_line` | taskboard/views.py:4185 |
| `PlanView._preview` | `board_rows` | taskboard/plan_view.py:1012 |
| `PlanView._preview` | `cue_rows` | taskboard/plan_view.py:1002, taskboard/plan_view.py:1014 |
| `PlanView._preview` | `field_height` | taskboard/plan_view.py:979 |
| `PlanView._preview` | `fit` | taskboard/views.py:4185 |
| `PlanView._preview` | `foot_rows` | taskboard/plan_view.py:1015 |
| `PlanView._preview` | `header_text` | taskboard/plan_view.py:983 |
| `PlanView._preview` | `key_line` | taskboard/plan_view.py:1016 |
| `PlanView._preview` | `legend_text` | taskboard/plan_view.py:984 |
| `PlanView._preview` | `line_row` | taskboard/plan_view.py:997 |
| `PlanView._preview` | `plan_axis` | taskboard/plan_view.py:974 |
| `PlanView._preview` | `plan_widths` | taskboard/plan_view.py:968 |
| `PlanView._preview` | `project_row` | taskboard/plan_view.py:986 |
| `PlanView._preview` | `readback_text` | taskboard/plan_view.py:1004 |
| `PlanView._preview` | `ruler_texts` | taskboard/plan_view.py:985 |
| `PlanView._preview` | `slot_rows` | taskboard/plan_view.py:1005 |
| `PlanView._preview` | `verdict_rows` | taskboard/plan_view.py:1008 |
| `PlanView._preview` | `wait_rows` | taskboard/plan_view.py:1009 |
| `PlanView._preview` | `where_rows` | taskboard/plan_view.py:1011 |
| `PlanView.on_date_change` | `PlanView._preview` | taskboard/plan_view.py:949 |
| `PlanView.on_mount` | `PlanView._preview` | taskboard/plan_view.py:862 |
| `PlanView.on_mount` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_mount` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_mount` | `readable_boards` | taskboard/plan_view.py:847 |
| `PlanView.on_resize` | `PlanView._paint` | taskboard/plan_view.py:867 |
| `PlanView.on_resize` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_resize` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_text_area_changed` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_text_area_changed` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_text_area_selection_changed` | `PlanView._paint` | taskboard/plan_view.py:912 |
| `TaskboardApp._board_wide_refusal` | `TaskboardApp.notify` | taskboard/app.py:3436 |
| `TaskboardApp._cascade_toast` | `fit` | taskboard/app.py:5651, taskboard/app.py:5673 |
| `TaskboardApp._notify_followups` | `TaskboardApp._show_toast` | taskboard/app.py:3570 |
| `TaskboardApp._notify_followups` | `TaskboardApp._tray_read` | taskboard/app.py:3567 |
| `TaskboardApp._open_board` | `TaskboardApp._notify_followups` | taskboard/app.py:3553 |
| `TaskboardApp._open_board` | `TaskboardApp.notify` | taskboard/app.py:3263, taskboard/app.py:4048, taskboard/app.py:4081, taskboard/app.py:4094, taskboard/app.py:4105, taskboard/app.py:4118, taskboard/app.py:4131, taskboard/app.py:4137, taskboard/app.py:4159 |
| `TaskboardApp._open_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3520 |
| `TaskboardApp._open_board` | `TaskboardApp.say_outcome` | taskboard/app.py:4066 |
| `TaskboardApp._outcome` | `TaskboardApp.say_outcome` | taskboard/app.py:5539 |
| `TaskboardApp._repaint_counter` | `PlanView._paint` | taskboard/app.py:3634 |
| `TaskboardApp._tick` | `PlanView.on_date_change` | taskboard/app.py:4306 |
| `TaskboardApp._tick` | `TaskboardApp.__init__` | prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699 |
| `TaskboardApp._tick` | `TaskboardApp._tray_read` | taskboard/app.py:4308 |
| `TaskboardApp._tick` | `TaskboardApp.refresh_view` | prototypes/multi_board/app_capture.py:80, taskboard/app.py:4309 |
| `TaskboardApp._tick` | `app_bindings` | prototypes/multi_board/mb_proto.py:1045 |
| `TaskboardApp._tick` | `render_swimlanes` | .fast-dev-flow/probes/_probe_identity.py:69 |
| `TaskboardApp._tray_jump` | `TaskboardApp.jump_to` | taskboard/app.py:3865 |
| `TaskboardApp._tray_jump` | `TaskboardApp.notify` | taskboard/app.py:3842 |
| `TaskboardApp._tray_jump` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:3882, taskboard/app.py:6266 |
| `TaskboardApp._tray_jump` | `TaskboardApp.switch_board` | taskboard/app.py:3857 |
| `TaskboardApp._tray_read` | `TaskboardApp._repaint_counter` | taskboard/app.py:3648 |
| `TaskboardApp._tray_read` | `notice_lanes` | taskboard/app.py:3719 |
| `TaskboardApp.action_cursor` | `TaskboardApp.refresh_view` | taskboard/app.py:4842, taskboard/app.py:4849, taskboard/app.py:4855, taskboard/app.py:4861 |
| `TaskboardApp.action_details` | `TaskboardApp._open_board` | taskboard/app.py:1114 |
| `TaskboardApp.action_details` | `TaskboardApp._tray_jump` | taskboard/app.py:7146 |
| `TaskboardApp.action_details` | `TaskboardApp.jump_to` | taskboard/app.py:1116 |
| `TaskboardApp.action_details` | `TaskboardApp.notify` | taskboard/app.py:6569, taskboard/app.py:6578, taskboard/app.py:6582, taskboard/app.py:7163, taskboard/app.py:7169 |
| `TaskboardApp.action_details` | `TaskboardApp.refresh_view` | taskboard/app.py:6480, taskboard/app.py:6488, taskboard/app.py:6529, taskboard/app.py:6589 |
| `TaskboardApp.action_details` | `TaskboardApp.switch_board` | taskboard/app.py:1112 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:6273, taskboard/app.py:6872, taskboard/app.py:6878 |
| `TaskboardApp.action_plan` | `PlanView.__init__` | taskboard/app.py:7580 |
| `TaskboardApp.action_plan` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:7562 |
| `TaskboardApp.action_plan` | `TaskboardApp.notify` | taskboard/app.py:7566 |
| `TaskboardApp.action_plan` | `_plain_line` | taskboard/app.py:7577 |
| `TaskboardApp.action_tray` | `TaskboardApp._repaint_counter` | taskboard/app.py:3775 |
| `TaskboardApp.action_tray` | `TaskboardApp._tray_read` | taskboard/app.py:3769 |
| `TaskboardApp.jump_to` | `TaskboardApp.notify` | taskboard/app.py:5363, taskboard/app.py:5377 |
| `TaskboardApp.jump_to` | `TaskboardApp.refresh_view` | taskboard/app.py:5373 |
| `TaskboardApp.notify` | `TaskboardApp._repaint_counter` | taskboard/app.py:3648 |
| `TaskboardApp.notify` | `TaskboardApp._show_toast` | taskboard/app.py:3589 |
| `TaskboardApp.refresh_view` | `TaskboardApp._tray_read` | taskboard/app.py:6204 |
| `TaskboardApp.refresh_view` | `_gantt_field` | taskboard/views.py:3863, taskboard/views.py:4430 |
| `TaskboardApp.refresh_view` | `_kanban_matrix` | taskboard/views.py:7768 |
| `TaskboardApp.refresh_view` | `_plain_line` | taskboard/views.py:4177, taskboard/views.py:4185, taskboard/views.py:4444, taskboard/views.py:4863, taskboard/views.py:4900, taskboard/views.py:4982, taskboard/views.py:5074, taskboard/views.py:5075, taskboard/views.py:5078, taskboard/views.py:5143 |
| `TaskboardApp.refresh_view` | `_stage_cells` | taskboard/views.py:4534 |
| `TaskboardApp.refresh_view` | `fit` | prototypes/present_portfolio/portfolio_proto.py:224, prototypes/present_portfolio/portfolio_proto.py:229, prototypes/present_portfolio/portfolio_proto.py:338, prototypes/present_portfolio/portfolio_proto.py:359, prototypes/present_portfolio/portfolio_proto.py:363, prototypes/present_portfolio/portfolio_proto.py:365, taskboard/views.py:2721, taskboard/views.py:2945, taskboard/views.py:307, taskboard/views.py:3101, taskboard/views.py:3630, taskboard/views.py:3632, taskboard/views.py:3673, taskboard/views.py:3734, taskboard/views.py:3906, taskboard/views.py:3910, taskboard/views.py:4002, taskboard/views.py:4078, taskboard/views.py:4177, taskboard/views.py:4185, taskboard/views.py:4197, taskboard/views.py:4296, taskboard/views.py:4300, taskboard/views.py:4444, taskboard/views.py:4487, taskboard/views.py:4513, taskboard/views.py:4639, taskboard/views.py:464, taskboard/views.py:4641, taskboard/views.py:4645, taskboard/views.py:4682, taskboard/views.py:4689, taskboard/views.py:4757, taskboard/views.py:4763, taskboard/views.py:4773, taskboard/views.py:4774, taskboard/views.py:4907, taskboard/views.py:5002, taskboard/views.py:5004, taskboard/views.py:5011, taskboard/views.py:5038, taskboard/views.py:5078, taskboard/views.py:5128, taskboard/views.py:5401, taskboard/views.py:5405, taskboard/views.py:5411, taskboard/views.py:5420, taskboard/views.py:5423, taskboard/views.py:5425, taskboard/views.py:5428, taskboard/views.py:5430, taskboard/views.py:5435, taskboard/views.py:5447, taskboard/views.py:5521, taskboard/views.py:5558, taskboard/views.py:5563, taskboard/views.py:5619, taskboard/views.py:5693, taskboard/views.py:5722, taskboard/views.py:5732, taskboard/views.py:5735, taskboard/views.py:5799, taskboard/views.py:5989, taskboard/views.py:6032, taskboard/views.py:6047, taskboard/views.py:6055, taskboard/views.py:6294, taskboard/views.py:6312, taskboard/views.py:6325, taskboard/views.py:6327, taskboard/views.py:6331, taskboard/views.py:6349, taskboard/views.py:6360, taskboard/views.py:6361, taskboard/views.py:6364, taskboard/views.py:6378, taskboard/views.py:6389, taskboard/views.py:6399, taskboard/views.py:6401, taskboard/views.py:6509, taskboard/views.py:6516, taskboard/views.py:6557, taskboard/views.py:6567, taskboard/views.py:6570, taskboard/views.py:6612, taskboard/views.py:6619, taskboard/views.py:6648, taskboard/views.py:6653, taskboard/views.py:6717, taskboard/views.py:6721, taskboard/views.py:6722, taskboard/views.py:7032, taskboard/views.py:7102, taskboard/views.py:7103, taskboard/views.py:7106, taskboard/views.py:7170, taskboard/views.py:7198, taskboard/views.py:726, taskboard/views.py:7326, taskboard/views.py:7327, taskboard/views.py:7331, taskboard/views.py:7332, taskboard/views.py:7334, taskboard/views.py:7368, taskboard/views.py:7375, taskboard/views.py:7401, taskboard/views.py:743, taskboard/views.py:7514, taskboard/views.py:7737, taskboard/views.py:7741, taskboard/views.py:7744, taskboard/views.py:9146, taskboard/views.py:9210, taskboard/views.py:9225, taskboard/views.py:9244, taskboard/views.py:9278 |
| `TaskboardApp.refresh_view` | `gantt_axis` | prototypes/present_portfolio/portfolio_proto.py:84, taskboard/views.py:3852, taskboard/views.py:4413, taskboard/views.py:8678 |
| `TaskboardApp.refresh_view` | `gantt_day_row` | prototypes/present_portfolio/portfolio_proto.py:223, taskboard/views.py:3903, taskboard/views.py:5127, taskboard/views.py:9209 |
| `TaskboardApp.refresh_view` | `gantt_month_row` | prototypes/present_portfolio/portfolio_proto.py:222, taskboard/views.py:3902, taskboard/views.py:5126, taskboard/views.py:9208 |
| `TaskboardApp.refresh_view` | `render_swimlanes` | taskboard/views.py:10159, taskboard/views.py:10174 (ref) |
| `TaskboardApp.say_outcome` | `TaskboardApp._repaint_counter` | taskboard/app.py:3648 |
| `TaskboardApp.switch_board` | `TaskboardApp._open_board` | taskboard/app.py:3929, taskboard/app.py:3969 |
| `TaskboardApp.switch_board` | `TaskboardApp._tray_read` | taskboard/app.py:3988 |
| `TaskboardApp.switch_board` | `TaskboardApp.notify` | taskboard/app.py:3934, taskboard/app.py:3992 |
| `TaskboardApp.switch_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:3977 |
| `_kanban_matrix` | `fit` | taskboard/views.py:307, taskboard/views.py:6717, taskboard/views.py:6721, taskboard/views.py:6722, taskboard/views.py:726, taskboard/views.py:743, taskboard/views.py:7565, taskboard/views.py:7567, taskboard/views.py:7577, taskboard/views.py:7584, taskboard/views.py:7593, taskboard/views.py:7595, taskboard/views.py:7602, taskboard/views.py:7612 |
| `board_chip_text` | `fit` | taskboard/views.py:760 |
| `board_rows` | `_plain_line` | taskboard/views.py:4185 |
| `board_rows` | `fit` | taskboard/plan_view.py:706, taskboard/views.py:4185 |
| `board_rows` | `gantt_field_text` | taskboard/plan_view.py:708 |
| `board_rows` | `rule_text` | taskboard/plan_view.py:712 |
| `board_rows` | `stage_cells` | taskboard/plan_view.py:695 |
| `cue_rows` | `_plain_line` | taskboard/views.py:4185 |
| `cue_rows` | `fit` | taskboard/plan_view.py:723, taskboard/views.py:4185 |
| `cue_rows` | `rule_text` | taskboard/plan_view.py:721 |
| `foot_rows` | `_plain_line` | taskboard/views.py:4185 |
| `foot_rows` | `fit` | taskboard/views.py:4185 |
| `gantt_ruler_texts` | `gantt_day_row` | taskboard/views.py:3617 |
| `gantt_ruler_texts` | `gantt_month_row` | taskboard/views.py:3616 |
| `header_text` | `_plain_line` | taskboard/views.py:4185 |
| `header_text` | `board_chip_text` | taskboard/plan_view.py:289 |
| `header_text` | `fit` | taskboard/views.py:4185 |
| `line_row` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472 |
| `line_row` | `fit` | taskboard/plan_view.py:425, taskboard/plan_view.py:432, taskboard/plan_view.py:448, taskboard/plan_view.py:454, taskboard/plan_view.py:456 |
| `line_row` | `gantt_field_text` | taskboard/plan_view.py:460 |
| `line_row` | `stage_cells` | taskboard/plan_view.py:430 |
| `notice_lanes` | `read_board_quiet` | taskboard/app.py:1084 |
| `plan_axis` | `gantt_axis` | taskboard/plan_view.py:277 |
| `project_row` | `_plain_line` | taskboard/views.py:4185 |
| `project_row` | `fit` | taskboard/plan_view.py:388, taskboard/plan_view.py:389, taskboard/views.py:4185 |
| `project_row` | `gantt_field_text` | taskboard/plan_view.py:391 |
| `readable_boards` | `read_board_quiet` | taskboard/plan_view.py:183 |
| `readback_text` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `readback_text` | `fit` | taskboard/views.py:4185 |
| `render_swimlanes` | `fit` | taskboard/views.py:1198, taskboard/views.py:1214, taskboard/views.py:1233, taskboard/views.py:1569, taskboard/views.py:1570, taskboard/views.py:1834, taskboard/views.py:2019, taskboard/views.py:726, taskboard/views.py:743 |
| `rule_text` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472 |
| `ruler_texts` | `fit` | taskboard/plan_view.py:358 |
| `ruler_texts` | `gantt_ruler_texts` | taskboard/plan_view.py:357 |
| `slot_rows` | `_plain_line` | taskboard/views.py:4185 |
| `slot_rows` | `fit` | taskboard/plan_view.py:666, taskboard/views.py:4185 |
| `slot_rows` | `gantt_field_text` | taskboard/plan_view.py:665 |
| `slot_rows` | `stage_cells` | taskboard/plan_view.py:661 |
| `stage_cells` | `_stage_cells` | taskboard/views.py:4348 |
| `verdict_rows` | `_plain_line` | taskboard/views.py:4185 |
| `verdict_rows` | `fit` | taskboard/views.py:4185 |
| `verdict_rows` | `rule_text` | taskboard/plan_view.py:609 |
| `wait_rows` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `wait_rows` | `fit` | taskboard/views.py:4185 |
| `where_rows` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `where_rows` | `fit` | taskboard/plan_view.py:645, taskboard/plan_view.py:646, taskboard/views.py:4185 |
| `where_rows` | `rule_text` | taskboard/plan_view.py:640 |

Top-level sites (no marked node above them):

- `PlanArea.edit`: taskboard/app.py:1424, taskboard/app.py:948, taskboard/modals.py:3426
- `PlanView._paint`: taskboard/app.py:1431, taskboard/plan_view.py:916, taskboard/ribbon.py:245
- `PlanView._preview`: taskboard/modals.py:3319
- `PlanView.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `PlanView.on_mount`: prototypes/capture_round/proto.py:1262, prototypes/capture_round/proto.py:1299, prototypes/capture_round/proto.py:1385, prototypes/edit_modal/capture_after.py:42, prototypes/edit_modal/proto.py:430, prototypes/kanban_priority/proto.py:172, prototypes/kanban_variants.py:467, prototypes/milestone_marks/proto.py:554, prototypes/milestone_marks/proto.py:566, prototypes/milestone_marks/proto.py:619, prototypes/milestone_marks/proto.py:633, prototypes/multi_board/mb_proto.py:1000, prototypes/multi_board/mb_proto.py:947, prototypes/people_round/proto.py:1000, prototypes/people_round/proto.py:573, prototypes/people_round/proto.py:686, prototypes/people_round/proto.py:940, taskboard/modals.py:3466
- `PlanView.on_text_area_changed`: prototypes/capture_round/proto.py:1316, prototypes/people_round/proto.py:695, prototypes/people_round/proto.py:882
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/present_rulers/legend_proto.py:95, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._board_wide_refusal`: taskboard/app.py:4500, taskboard/app.py:5162, taskboard/app.py:5174, taskboard/app.py:5212, taskboard/app.py:5265, taskboard/app.py:6755, taskboard/app.py:6906, taskboard/app.py:6982, taskboard/app.py:7279, taskboard/app.py:7481, taskboard/app.py:7606, taskboard/app.py:7612, taskboard/modals.py:3915
- `TaskboardApp._cascade_toast`: taskboard/app.py:5717
- `TaskboardApp._open_board`: taskboard/app.py:3208, taskboard/app.py:917
- `TaskboardApp._outcome`: taskboard/app.py:5013, taskboard/app.py:5532, taskboard/app.py:5717, taskboard/app.py:5867, taskboard/app.py:5918, taskboard/app.py:6045, taskboard/app.py:6082, taskboard/app.py:6797, taskboard/app.py:6973, taskboard/app.py:7105, taskboard/app.py:7555
- `TaskboardApp._tray_jump`: taskboard/app.py:3810
- `TaskboardApp.check_action`: prototypes/backlog_round/proto.py:735, prototypes/capture_round/proto.py:1479, prototypes/edit_modal/proto.py:445, prototypes/kanban_priority/proto.py:184, prototypes/milestone_marks/proto.py:1010, prototypes/multi_board/mb_proto.py:1007, prototypes/people_round/proto.py:1010, prototypes/people_round/proto.py:1121, prototypes/people_round/proto.py:692, prototypes/people_round/proto.py:948
- `TaskboardApp.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.jump_to`: prototypes/people_round/proto.py:305, taskboard/modals.py:3907, taskboard/modals.py:3912
- `TaskboardApp.notify`: prototypes/backlog_round/proto.py:681, prototypes/backlog_round/proto.py:696, prototypes/capture_round/proto.py:178, prototypes/capture_round/proto.py:574, prototypes/capture_round/proto.py:820, prototypes/multi_board/mb_proto.py:368, prototypes/multi_board/mb_proto.py:374, prototypes/multi_board/mb_proto.py:642, prototypes/multi_board/mb_proto.py:972, taskboard/app.py:1426, taskboard/app.py:3212, taskboard/app.py:3307, taskboard/app.py:3362, taskboard/app.py:3427, taskboard/app.py:3473, taskboard/app.py:380, taskboard/app.py:3891, taskboard/app.py:3897, taskboard/app.py:3903, taskboard/app.py:3909, taskboard/app.py:4015, taskboard/app.py:4030, taskboard/app.py:4033, taskboard/app.py:4211, taskboard/app.py:4413, taskboard/app.py:4466, taskboard/app.py:4473, taskboard/app.py:4488, taskboard/app.py:4505, taskboard/app.py:4522, taskboard/app.py:4542, taskboard/app.py:4559, taskboard/app.py:4564, taskboard/app.py:4584, taskboard/app.py:4601, taskboard/app.py:4613, taskboard/app.py:4900, taskboard/app.py:4968, taskboard/app.py:5006, taskboard/app.py:5022, taskboard/app.py:5031, taskboard/app.py:5084, taskboard/app.py:5132, taskboard/app.py:5136, taskboard/app.py:5214, taskboard/app.py:5219, taskboard/app.py:5251, taskboard/app.py:5271, taskboard/app.py:5276, taskboard/app.py:5301, taskboard/app.py:5329, taskboard/app.py:5334, taskboard/app.py:5348, taskboard/app.py:5517, taskboard/app.py:5546, taskboard/app.py:5552, taskboard/app.py:5709, taskboard/app.py:5734, taskboard/app.py:5740, taskboard/app.py:5764, taskboard/app.py:5840, taskboard/app.py:6078, taskboard/app.py:6117, taskboard/app.py:651, taskboard/app.py:6597, taskboard/app.py:6609, taskboard/app.py:6717, taskboard/app.py:6723, taskboard/app.py:6761, taskboard/app.py:6766, taskboard/app.py:6771, taskboard/app.py:6776, taskboard/app.py:6783, taskboard/app.py:6792, taskboard/app.py:6961, taskboard/app.py:7098, taskboard/app.py:7283, taskboard/app.py:7300, taskboard/app.py:7372, taskboard/app.py:738, taskboard/app.py:7507, taskboard/app.py:7528, taskboard/app.py:7600, taskboard/app.py:906, taskboard/app.py:934, taskboard/app.py:950, taskboard/app.py:962, taskboard/app.py:976, taskboard/app.py:979, taskboard/modals.py:2104, taskboard/modals.py:2146, taskboard/modals.py:2151, taskboard/modals.py:2168, taskboard/modals.py:2195, taskboard/modals.py:2201, taskboard/modals.py:2210, taskboard/plan_view.py:1068
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, taskboard/app.py:122, taskboard/app.py:138, taskboard/app.py:1518, taskboard/app.py:1536, taskboard/app.py:2555, taskboard/app.py:2609, taskboard/app.py:2807, taskboard/app.py:2861, taskboard/app.py:3286, taskboard/app.py:3360, taskboard/app.py:3389, taskboard/app.py:3413, taskboard/app.py:4035, taskboard/app.py:4183, taskboard/app.py:4209, taskboard/app.py:4541, taskboard/app.py:4876, taskboard/app.py:4882, taskboard/app.py:4888, taskboard/app.py:4944, taskboard/app.py:5005, taskboard/app.py:5012, taskboard/app.py:5067, taskboard/app.py:5091, taskboard/app.py:5155, taskboard/app.py:5226, taskboard/app.py:5238, taskboard/app.py:5516, taskboard/app.py:5523, taskboard/app.py:5708, taskboard/app.py:5715, taskboard/app.py:5763, taskboard/app.py:5783, taskboard/app.py:5834, taskboard/app.py:6347, taskboard/app.py:6374, taskboard/app.py:6453, taskboard/app.py:6472, taskboard/app.py:6601, taskboard/app.py:6615, taskboard/app.py:6630, taskboard/app.py:6636, taskboard/app.py:6646, taskboard/app.py:6652, taskboard/app.py:6661, taskboard/app.py:6679, taskboard/app.py:6684, taskboard/app.py:6689, taskboard/app.py:6705, taskboard/app.py:6728, taskboard/app.py:6737, taskboard/app.py:6746, taskboard/app.py:6795, taskboard/app.py:6812, taskboard/app.py:6850, taskboard/app.py:6902, taskboard/app.py:6960, taskboard/app.py:6972, taskboard/app.py:7097, taskboard/app.py:7104, taskboard/app.py:7137, taskboard/app.py:7269, taskboard/app.py:7299, taskboard/app.py:7325, taskboard/app.py:7376, taskboard/app.py:7380, taskboard/app.py:7543, taskboard/app.py:7599, taskboard/app.py:7603, taskboard/app.py:954, taskboard/app.py:983, taskboard/modals.py:2108, taskboard/modals.py:2228, taskboard/modals.py:2244, taskboard/modals.py:3587
- `TaskboardApp.run_action`: taskboard/app.py:4392
- `TaskboardApp.say_outcome`: taskboard/app.py:4027, taskboard/app.py:4949, taskboard/app.py:5048, taskboard/app.py:5051, taskboard/app.py:5094, taskboard/app.py:5101, taskboard/app.py:5227, taskboard/app.py:5239, taskboard/app.py:5939, taskboard/app.py:5962, taskboard/app.py:6008, taskboard/app.py:6114
- `TaskboardApp.switch_board`: prototypes/backlog_round/proto.py:191, prototypes/multi_board/mb_proto.py:349, prototypes/multi_board/mb_proto.py:364, prototypes/multi_board/mb_proto.py:625, prototypes/multi_board/mb_proto.py:639, prototypes/multi_board/mb_proto.py:751, prototypes/people_round/proto.py:304, taskboard/app.py:910, taskboard/app.py:938
- `_gantt_field`: prototypes/milestone_marks/proto.py:328, prototypes/milestone_row/proto.py:323
- `_plain_line`: taskboard/app.py:6048, taskboard/app.py:7507, taskboard/app.py:7546, taskboard/app.py:7553, taskboard/modals.py:3159
- `board_chip_text`: taskboard/app.py:404, taskboard/modals.py:2690, taskboard/modals.py:3042
- `fit`: prototypes/backlog_round/proto.py:227, prototypes/backlog_round/proto.py:230, prototypes/backlog_round/proto.py:234, prototypes/backlog_round/proto.py:290, prototypes/backlog_round/proto.py:297, prototypes/backlog_round/proto.py:299, prototypes/backlog_round/proto.py:367, prototypes/backlog_round/proto.py:375, prototypes/backlog_round/proto.py:381, prototypes/backlog_round/proto.py:400, prototypes/backlog_round/proto.py:403, prototypes/backlog_round/proto.py:407, prototypes/capture_round/proto.py:1051, prototypes/capture_round/proto.py:1053, prototypes/capture_round/proto.py:1096, prototypes/capture_round/proto.py:1102, prototypes/capture_round/proto.py:1105, prototypes/capture_round/proto.py:1164, prototypes/capture_round/proto.py:528, prototypes/capture_round/proto.py:666, prototypes/capture_round/proto.py:678, prototypes/capture_round/proto.py:786, prototypes/capture_round/proto.py:927, prototypes/capture_round/proto.py:928, prototypes/gantt_axis_variants.py:146, prototypes/gantt_axis_variants.py:147, prototypes/gantt_axis_variants.py:170, prototypes/gantt_axis_variants.py:235, prototypes/gantt_axis_variants.py:236, prototypes/gantt_axis_variants.py:266, prototypes/gantt_precision_variants.py:155, prototypes/gantt_precision_variants.py:162, prototypes/gantt_precision_variants.py:164, prototypes/gantt_precision_variants.py:188, prototypes/gantt_precision_variants.py:201, prototypes/kanban_ideas/proto.py:123, prototypes/kanban_priority/proto.py:116, prototypes/kanban_priority/proto.py:130, prototypes/kanban_priority/proto.py:142, prototypes/kanban_variants.py:142, prototypes/kanban_variants.py:166, prototypes/kanban_variants.py:167, prototypes/kanban_variants.py:169, prototypes/kanban_variants.py:170, prototypes/kanban_variants.py:184, prototypes/kanban_variants.py:196, prototypes/kanban_variants.py:199, prototypes/kanban_variants.py:234, prototypes/kanban_variants.py:235, prototypes/kanban_variants.py:236, prototypes/kanban_variants.py:248, prototypes/kanban_variants.py:253, prototypes/kanban_variants.py:259, prototypes/kanban_variants.py:262, prototypes/kanban_variants.py:275, prototypes/kanban_variants.py:300, prototypes/kanban_variants.py:301, prototypes/kanban_variants.py:315, prototypes/kanban_variants.py:317, prototypes/kanban_variants.py:362, prototypes/kanban_variants.py:373, prototypes/kanban_variants.py:374, prototypes/kanban_variants.py:388, prototypes/kanban_variants.py:394, prototypes/lanes_gauge/proto.py:183, prototypes/lanes_gauge/proto.py:867, prototypes/lanes_gauge/proto.py:884, prototypes/milestone_marks/proto.py:217, prototypes/milestone_marks/proto.py:220, prototypes/milestone_marks/proto.py:231, prototypes/milestone_marks/proto.py:307, prototypes/milestone_marks/proto.py:324, prototypes/milestone_row/proto.py:266, prototypes/multi_board/mb_proto.py:206, prototypes/multi_board/mb_proto.py:293, prototypes/multi_board/mb_proto.py:311, prototypes/multi_board/mb_proto.py:332, prototypes/multi_board/mb_proto.py:334, prototypes/multi_board/mb_proto.py:589, prototypes/multi_board/mb_proto.py:721, prototypes/multi_board/mb_proto.py:724, prototypes/multi_board/mb_proto.py:729, prototypes/multi_board/mb_proto.py:864, prototypes/next_ideas/capture_gantt_ideas.py:96, prototypes/next_level/proto.py:225, prototypes/next_level/proto.py:234, prototypes/next_level/proto.py:235, prototypes/next_level/proto.py:236, prototypes/next_level/proto.py:237, prototypes/next_level/proto.py:315, prototypes/next_level/proto.py:328, prototypes/next_level/proto.py:331, prototypes/next_level/proto.py:438, prototypes/next_level/proto.py:447, prototypes/next_level/proto.py:450, prototypes/people_round/proto.py:278, prototypes/people_round/proto.py:416, prototypes/people_round/proto.py:417, prototypes/people_round/proto.py:451, prototypes/people_round/proto.py:453, prototypes/people_round/proto.py:624, prototypes/people_round/proto.py:625, prototypes/present_portfolio/portfolio_proto.py:134, prototypes/present_rulers/app_capture.py:105, prototypes/present_rulers/app_capture.py:94, prototypes/present_rulers/proto.py:122, prototypes/present_rulers/proto.py:160, prototypes/present_rulers/proto.py:82, prototypes/present_rulers/proto.py:86, prototypes/present_rulers/proto.py:88, taskboard/modals.py:4404, taskboard/modals.py:4462, taskboard/modals.py:622, taskboard/modals.py:623, taskboard/modals.py:633, taskboard/views.py:10030, taskboard/views.py:10051, taskboard/views.py:11299, taskboard/views.py:11305, taskboard/views.py:11306, taskboard/views.py:11403, taskboard/views.py:11405, taskboard/views.py:11637, taskboard/views.py:11831, taskboard/views.py:11844, taskboard/views.py:2191, taskboard/views.py:2196, taskboard/views.py:2198, taskboard/views.py:2230, taskboard/views.py:7252, taskboard/views.py:8074, taskboard/views.py:8088, taskboard/views.py:8337, taskboard/views.py:8364, taskboard/views.py:8736, taskboard/views.py:9492, taskboard/views.py:9535, taskboard/views.py:9540, taskboard/views.py:9613, taskboard/views.py:9683, taskboard/views.py:9688, taskboard/views.py:9690, taskboard/views.py:9846, taskboard/views.py:9849, taskboard/views.py:9857, taskboard/views.py:9883, taskboard/views.py:9890, taskboard/views.py:9892, taskboard/views.py:9899
- `gantt_axis`: taskboard/views.py:9464
- `gantt_day_row`: prototypes/present_rulers/proto.py:81 (ref), taskboard/views.py:9534
- `gantt_month_row`: prototypes/present_rulers/proto.py:80 (ref), taskboard/views.py:9533
- `key_line`: prototypes/capture_round/proto.py:363, prototypes/capture_round/proto.py:552, prototypes/capture_round/proto.py:692, prototypes/capture_round/proto.py:804, prototypes/capture_round/proto.py:993, prototypes/milestone_marks/proto.py:710, prototypes/milestone_marks/proto.py:816, prototypes/milestone_marks/proto.py:903, prototypes/people_round/proto.py:1035, prototypes/people_round/proto.py:1040, prototypes/people_round/proto.py:356, prototypes/people_round/proto.py:726, prototypes/people_round/proto.py:734, prototypes/people_round/proto.py:842, prototypes/people_round/proto.py:965, prototypes/people_round/proto.py:971, taskboard/app.py:1168, taskboard/app.py:1170, taskboard/app.py:1270, taskboard/app.py:1272, taskboard/app.py:1369, taskboard/app.py:1927, taskboard/app.py:2288, taskboard/app.py:2290, taskboard/modals.py:1165, taskboard/modals.py:1455, taskboard/modals.py:1758, taskboard/modals.py:2605, taskboard/modals.py:3046, taskboard/modals.py:3100, taskboard/modals.py:3138, taskboard/modals.py:3188, taskboard/modals.py:3245, taskboard/modals.py:3370, taskboard/modals.py:3512, taskboard/modals.py:4547, taskboard/modals.py:4628, taskboard/strip.py:654
- `render_swimlanes`: .fast-dev-flow/probes/_probe_cost.py:75

## Graph node without mark (no code yet)

- `taskboard/app.py` — `toast_content_width`
- `taskboard/app.py` — `followup_notice_lines`
- `taskboard/ribbon.py` — `format_outcome`
- `taskboard/ribbon.py` — `Ribbon.update_clock`
- `taskboard/ribbon.py` — `StatusLine._paint`
- `taskboard/ribbon.py` — `StatusLine.show`
- `taskboard/keymap.py` — `KEYMAP`
- `taskboard/tray.py` — `one_line`
- `taskboard/tray.py` — `kept_text`
- `taskboard/tray.py` — `source_of`
- `taskboard/tray.py` — `Tray.record`
- `taskboard/tray.py` — `Tray.unseen`
- `taskboard/tray.py` — `Tray.mark_seen`
- `taskboard/tray.py` — `live_groups`
- `taskboard/tray.py` — `toast_room`
- `taskboard/tray.py` — `toast_row`
- `taskboard/tray.py` — `start_toast_row`
- `taskboard/tray.py` — `panel_lines`
- `taskboard/tray.py` — `NoticeLine.show_row`
- `taskboard/tray.py` — `NoticeLine.expire`
- `taskboard/tray.py` — `TrayPanel.render`
- `taskboard/tray.py` — `TrayPanel.on_click`
- `taskboard/ribbon.py` — `format_counter`
- `taskboard/ribbon.py` — `outcome_room`
- `taskboard/ribbon.py` — `Counter._paint`
- `taskboard/ribbon.py` — `StatusRow.compose`

## Input in graph, not a parameter in code

- `taskboard/plan_view.py:864` — graph input `event` not a parameter of `PlanView.on_resize`
- `taskboard/plan_view.py:910` — graph input `event` not a parameter of `PlanView.on_text_area_selection_changed`
- `taskboard/plan_view.py:771` — graph input `value` not a parameter of `PlanArea.watch_scroll_y`

## Parameter in code, not an input in graph

- `taskboard/views.py:1986` — parameter `width: None` not in graph
- `taskboard/views.py:1986` — parameter `height: None` not in graph
- `taskboard/views.py:1986` — parameter `line_map: None` not in graph
- `taskboard/views.py:1986` — parameter `tick: None` not in graph
- `taskboard/views.py:1986` — parameter `presentation: None` not in graph
- `taskboard/plan_view.py:864` — parameter `_event: None` not in graph
- `taskboard/plan_view.py:910` — parameter `_event: None` not in graph
- `taskboard/plan_view.py:771` — parameter `old_value: float` not in graph
- `taskboard/plan_view.py:771` — parameter `new_value: float` not in graph
- `taskboard/plan_view.py:318` — parameter `hue: str` not in graph
- `taskboard/plan_view.py:346` — parameter `width: int` not in graph
- `taskboard/plan_view.py:366` — parameter `geo: None` not in graph
- `taskboard/plan_view.py:409` — parameter `geo: None` not in graph
- `taskboard/plan_view.py:654` — parameter `width: int` not in graph
- `taskboard/plan_view.py:654` — parameter `geo: None` not in graph
- `taskboard/plan_view.py:671` — parameter `width: int` not in graph
- `taskboard/plan_view.py:671` — parameter `board_name: str` not in graph
- `taskboard/plan_view.py:671` — parameter `geo: None` not in graph

## Input type mismatch

- `taskboard/views.py:3327` — `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:746` — `label`: graph `Optional[tuple]` vs code `tuple[str, str] | None`
- `taskboard/plan_view.py:492` — `title`: graph `list[tuple(str, str)]` vs code `list`
- `taskboard/views.py:3361` — `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/app.py:3003` — `board_path`: graph `str|Optional[Path]` vs code `str | Path | None`
- `taskboard/app.py:3792` — `event`: graph `Resize` vs code `events.Resize`

## Parameter unannotated in code (cannot compare)

- `taskboard/views.py:4304` — `stage` has no annotation (graph: `object`)
- `taskboard/views.py:3483` — `echo` has no annotation (graph: `object`)
- `taskboard/app.py:1031` — `path` has no annotation (graph: `Path`)
- `taskboard/views.py:4164` — `text` has no annotation (graph: `object`)
- `taskboard/views.py:1986` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:1986` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:1986` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:1986` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:7552` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:7552` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:7552` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:7552` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:7552` — `w` has no annotation (graph: `int`)
- `taskboard/views.py:7552` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:7552` — `line_map` has no annotation (graph: `dict`)
- `taskboard/plan_view.py:898` — `event` has no annotation (graph: `TextArea.Changed`)
- `taskboard/plan_view.py:758` — `event` has no annotation (graph: `Paste`)
- `taskboard/plan_view.py:251` — `slots` has no annotation (graph: `list`)
- `taskboard/plan_view.py:281` — `project` has no annotation (graph: `Project`)
- `taskboard/plan_view.py:281` — `chip` has no annotation (graph: `Optional[tuple]`)
- `taskboard/plan_view.py:346` — `ax` has no annotation (graph: `GanttAxis`)
- `taskboard/plan_view.py:346` — `fits` has no annotation (graph: `Optional[bool]`)
- `taskboard/plan_view.py:366` — `project` has no annotation (graph: `Project`)
- `taskboard/plan_view.py:366` — `ax` has no annotation (graph: `GanttAxis`)
- `taskboard/plan_view.py:409` — `ax` has no annotation (graph: `GanttAxis`)
- `taskboard/plan_view.py:617` — `slots` has no annotation (graph: `list`)
- `taskboard/plan_view.py:654` — `slots` has no annotation (graph: `list`)
- `taskboard/plan_view.py:654` — `ax` has no annotation (graph: `GanttAxis`)
- `taskboard/plan_view.py:671` — `board` has no annotation (graph: `Board`)
- `taskboard/plan_view.py:671` — `ax` has no annotation (graph: `GanttAxis`)
- `taskboard/plan_view.py:169` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/app.py:1072` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/app.py:3600` — `row_for` has no annotation (graph: `Callable[[int, bool], Text]`)
- `taskboard/app.py:3781` — `action` has no annotation (graph: `str|ActionParseResult`)
- `taskboard/app.py:3781` — `default_namespace` has no annotation (graph: `Optional[DOMNode]`)
- `taskboard/app.py:3781` — `namespaces` has no annotation (graph: `Optional[Mapping]`)
- `taskboard/app.py:5584` — `plan` has no annotation (graph: `models.Plan`)

## Default value mismatch

- `taskboard/views.py:1986` — `today`: graph no default vs code default `None`
- `taskboard/plan_view.py:804` — `draft`: graph no default vs code default `''`
- `taskboard/plan_view.py:251` — `slots`: graph no default vs code default `None`
- `taskboard/views.py:3361` — `weekends`: graph no default vs code default `frozenset()`

## Output type mismatch

- `taskboard/views.py:4304` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:3483` — graph `tuple(list cells, dict meta)` vs code `tuple[list[str], dict]`
- `taskboard/app.py:1031` — graph `tuple[Optional[Board], str]` vs code `tuple[Board | None, str]`
- `taskboard/plan_view.py:804` — constructor node: graph `None` vs class `PlanView`
- `taskboard/plan_view.py:748` — graph `Optional[EditResult]` vs code `EditResult`
- `taskboard/plan_view.py:169` — graph `tuple(list quads, int unreadable)` vs code `tuple[list, int]`
- `taskboard/views.py:4340` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:3610` — graph `tuple(Text month, Text day)` vs code `tuple[Text, Text]`
- `taskboard/app.py:1072` — graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board | None, str]]`
- `taskboard/app.py:3003` — constructor node: graph `None` vs class `TaskboardApp`

## Return unannotated in code (cannot compare)

- `taskboard/plan_view.py:251` — graph `GanttAxis`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 11 replaced by a later graph: `TaskboardApp._tick`, `read_board_quiet`, `render_swimlanes`, `_stage_cells`, `TaskboardApp.check_action`, `TaskboardApp.__init__`, `TaskboardApp.say_outcome`, `TaskboardApp._notify_followups`, `TaskboardApp.action_cursor`, `TaskboardApp.action_details`, `TaskboardApp.switch_board`

## Info: graph names the bare container only (loose match)

- `taskboard/app.py:3128` — `parameters`: graph `tuple` vs code `tuple[object, ...]`
- `taskboard/views.py:3327` — `guides`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3327` — `weekends`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3554` — `marks`: graph `dict` vs code `dict[int, tuple[str, str]]`
- `taskboard/views.py:3361` — `guides`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3361` — `weekends`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3610` — `marks`: graph `dict` vs code `dict[int, tuple[str, str]]`
