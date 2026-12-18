# Code-Wire extractor report

- Marks found: 118
- Graph nodes parsed: 126
- Real calls between marked nodes: 223
- Findings: 200 (199 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 950
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 8 |
| Input in graph, not a parameter in code | 19 |
| Parameter in code, not an input in graph | 45 |
| Input type mismatch | 9 |
| Parameter unannotated in code (cannot compare) | 97 |
| Default value mismatch | 4 |
| Output type mismatch | 10 |
| Return unannotated in code (cannot compare) | 7 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `Board._to_dict` | `Directory.add` | taskboard/models.py:1026 |
| `Board._to_dict` | `normalise_stage_id` | taskboard/models.py:1570 |
| `Board._to_dict` | `normalise_stages` | taskboard/models.py:1562 |
| `Directory._commit` | `Directory._read` | taskboard/people.py:233 |
| `Directory._read` | `Directory.add` | taskboard/people.py:196 |
| `Directory.add` | `Directory._commit` | taskboard/people.py:276 |
| `Directory.edit` | `Directory._commit` | taskboard/people.py:294 |
| `PresentScreen._frame_text` | `PresentScreen._render_all` | taskboard/app.py:328 |
| `PresentScreen._frame_text` | `views.render_present` | taskboard/app.py:329 |
| `PresentScreen._paint` | `PresentScreen._frame_text` | taskboard/app.py:345 |
| `PresentScreen._paint` | `PresentScreen._keys_hint` | taskboard/app.py:390, taskboard/app.py:391 |
| `PresentScreen._paint` | `PresentScreen._render_all` | taskboard/app.py:339 |
| `PresentScreen._render_all` | `views.render_present_all` | taskboard/app.py:319 |
| `PresentScreen.action_entries` | `PresentScreen._paint` | taskboard/app.py:584 |
| `PresentScreen.action_export` | `Directory.add` | prototypes/present_portfolio/portfolio_proto.py:289, taskboard/report_html.py:93 |
| `PresentScreen.action_export` | `render_gantt` | _prototypes/gantt_line_circle.py:147 |
| `PresentScreen.action_export` | `render_view` | .fast-dev-flow/probes/_probe_gantt.py:37, prototypes/kanban_ideas/proto.py:39 |
| `PresentScreen.action_export` | `report_deck.render` | taskboard/app.py:760 |
| `PresentScreen.action_export` | `views.present_entries_data` | taskboard/app.py:751 |
| `PresentScreen.action_export` | `views.render_present` | prototypes/present_portfolio/portfolio_proto.py:373 |
| `Project.from_dict` | `Directory.add` | taskboard/models.py:1026 |
| `Project.from_dict` | `normalise_stages` | taskboard/models.py:1125 |
| `ProjectModal.__init__` | `project_stages` | taskboard/modals.py:1678 |
| `ProjectModal._reload_stages` | `ProjectModal._show_stage` | taskboard/modals.py:1797 |
| `ProjectModal._save` | `Directory.add` | taskboard/models.py:1063 |
| `ProjectModal._save` | `ProjectModal._focus_stage_field` | taskboard/modals.py:1908 |
| `ProjectModal._save` | `ProjectModal._show_stage` | taskboard/modals.py:1797 |
| `ProjectModal.action_stage_add` | `Directory.add` | taskboard/modals.py:1868 |
| `ProjectModal.action_stage_add` | `ProjectModal._focus_stage_field` | taskboard/modals.py:1872 |
| `ProjectModal.action_stage_add` | `ProjectModal._reload_stages` | taskboard/modals.py:1871 |
| `ProjectModal.action_stage_delete` | `ProjectModal._reload_stages` | taskboard/modals.py:1882 |
| `ProjectModal.compose` | `Directory.add` | taskboard/models.py:1026 |
| `ProjectModal.on_option_list_option_highlighted` | `ProjectModal._show_stage` | taskboard/modals.py:1832 |
| `ProjectPicker._on_edited` | `TaskboardApp.refresh_view` | taskboard/modals.py:2118 |
| `ProjectPicker._on_edited` | `apply_project_stages` | taskboard/modals.py:2106 |
| `Task.from_dict` | `normalise_stage_id` | taskboard/models.py:1420 |
| `TaskboardApp._commit_entry` | `TaskboardApp._entry_selection` | taskboard/app.py:6588 |
| `TaskboardApp._commit_entry` | `TaskboardApp.refresh_view` | taskboard/app.py:6645, taskboard/app.py:6652 |
| `TaskboardApp._commit_entry` | `entries.day_label` | taskboard/strip.py:483 |
| `TaskboardApp._commit_entry` | `entries.project_entries` | taskboard/app.py:6613, taskboard/strip.py:477 |
| `TaskboardApp._commit_entry` | `project_stages` | taskboard/strip.py:468 |
| `TaskboardApp._commit_entry` | `strip.echo_entry` | taskboard/app.py:6588 |
| `TaskboardApp._entry_selection` | `entries.project_entries` | taskboard/app.py:6554 |
| `TaskboardApp._entry_selection` | `project_stages` | taskboard/app.py:6552 |
| `TaskboardApp._notify_followups` | `followup_notice_lines` | taskboard/app.py:3507 |
| `TaskboardApp._notify_followups` | `notice_lanes` | taskboard/app.py:3507 |
| `TaskboardApp._on_entry_changed` | `TaskboardApp._entry_selection` | taskboard/app.py:6572 |
| `TaskboardApp._on_entry_changed` | `strip.echo_entry` | taskboard/app.py:6572 |
| `TaskboardApp._on_project_added` | `TaskboardApp.refresh_view` | taskboard/app.py:7048, taskboard/app.py:7052 |
| `TaskboardApp._on_project_added` | `normalise_stages` | taskboard/app.py:7037 |
| `TaskboardApp._on_when_changed` | `Directory.add` | taskboard/models.py:2519 |
| `TaskboardApp._on_when_changed` | `TaskboardApp._on_entry_changed` | taskboard/app.py:5012 |
| `TaskboardApp._on_when_submitted` | `Directory.add` | taskboard/models.py:2519 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp._commit_entry` | taskboard/app.py:5025 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp.recompose_lens` | taskboard/app.py:5105, taskboard/app.py:5112, taskboard/app.py:5293, taskboard/app.py:5300 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp.refresh_view` | taskboard/app.py:5107, taskboard/app.py:5114, taskboard/app.py:5295, taskboard/app.py:5302 |
| `TaskboardApp._open_board` | `Directory.add` | taskboard/models.py:2134, taskboard/models.py:2141 |
| `TaskboardApp._open_board` | `TaskboardApp._notify_followups` | taskboard/app.py:3495 |
| `TaskboardApp._open_board` | `TaskboardApp._select_first` | taskboard/app.py:3462 |
| `TaskboardApp._open_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3463 |
| `TaskboardApp._select_first` | `TaskboardApp._stage_scope` | taskboard/app.py:4271 |
| `TaskboardApp._stage_sel_reset` | `TaskboardApp._stage_scope` | taskboard/app.py:4392 |
| `TaskboardApp._stage_sel_reset` | `task_stage` | taskboard/app.py:4405 |
| `TaskboardApp.action_cursor` | `TaskboardApp._select_first` | taskboard/app.py:4443 |
| `TaskboardApp.action_cursor` | `TaskboardApp._stage_scope` | taskboard/app.py:4418 |
| `TaskboardApp.action_cursor` | `TaskboardApp.refresh_view` | taskboard/app.py:4431, taskboard/app.py:4438, taskboard/app.py:4444, taskboard/app.py:4450 |
| `TaskboardApp.action_entry_strip` | `TaskboardApp._entry_selection` | taskboard/app.py:6530 |
| `TaskboardApp.action_entry_strip` | `strip.echo_entry` | taskboard/app.py:6530 |
| `TaskboardApp.action_focus_cycle` | `TaskboardApp._stage_scope` | taskboard/app.py:6385 |
| `TaskboardApp.action_focus_cycle` | `TaskboardApp.refresh_view` | taskboard/app.py:6398 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp._stage_scope` | taskboard/app.py:6411 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.leave_lens` | taskboard/app.py:6425 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:5820, taskboard/app.py:6416, taskboard/app.py:6422 |
| `TaskboardApp.action_stage_move` | `TaskboardApp._stage_scope` | taskboard/app.py:4559 |
| `TaskboardApp.action_stage_move` | `TaskboardApp.recompose_lens` | taskboard/app.py:4600 |
| `TaskboardApp.action_stage_move` | `TaskboardApp.refresh_view` | taskboard/app.py:4595, taskboard/app.py:4602 |
| `TaskboardApp.action_stage_move` | `project_stages` | taskboard/views.py:4145 |
| `TaskboardApp.action_stage_move` | `task_stage` | taskboard/app.py:4570 |
| `TaskboardApp.action_undo` | `TaskboardApp.recompose_lens` | taskboard/app.py:5420 |
| `TaskboardApp.action_undo` | `TaskboardApp.refresh_view` | taskboard/app.py:5422 |
| `TaskboardApp.action_undo` | `entries.project_entries` | taskboard/app.py:5473 |
| `TaskboardApp.action_undo` | `project_stages` | taskboard/app.py:5475 |
| `TaskboardApp.enter_lens` | `Directory.add` | taskboard/models.py:1026 |
| `TaskboardApp.enter_lens` | `Project.from_dict` | taskboard/lens.py:58, taskboard/lens.py:64 |
| `TaskboardApp.enter_lens` | `Task.from_dict` | taskboard/lens.py:58, taskboard/lens.py:64 |
| `TaskboardApp.enter_lens` | `TaskboardApp._select_first` | taskboard/app.py:3336 |
| `TaskboardApp.enter_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3338 |
| `TaskboardApp.leave_lens` | `TaskboardApp._select_first` | taskboard/app.py:3360 |
| `TaskboardApp.leave_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3361 |
| `TaskboardApp.recompose_lens` | `Directory.add` | taskboard/models.py:1026 |
| `TaskboardApp.recompose_lens` | `TaskboardApp._select_first` | taskboard/app.py:3392 |
| `TaskboardApp.recompose_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3369, taskboard/app.py:3393 |
| `TaskboardApp.refresh_view` | `TaskboardApp._on_when_changed` | taskboard/app.py:5751 |
| `TaskboardApp.refresh_view` | `TaskboardApp._select_first` | taskboard/app.py:5696 |
| `TaskboardApp.refresh_view` | `TaskboardApp._stage_scope` | taskboard/app.py:5691 |
| `TaskboardApp.refresh_view` | `TaskboardApp._stage_sel_reset` | taskboard/app.py:5732 |
| `TaskboardApp.refresh_view` | `render_view` | taskboard/app.py:5712 |
| `_ahead_line` | `entries.day_label` | taskboard/views.py:4800 |
| `_is_finished` | `entries.open_roadblocks` | taskboard/views.py:4156 |
| `_log_cells` | `_log_point_marks` | taskboard/views.py:4552 |
| `_log_rows` | `TaskboardApp.refresh_view` | prototypes/capture_round/proto.py:1429, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/people_round/proto.py:1068 |
| `_log_rows` | `_literal_cell` | taskboard/views.py:4567, taskboard/views.py:4591, taskboard/views.py:4600 |
| `_log_rows` | `_log_block_marks` | taskboard/views.py:4566 |
| `_log_rows` | `_log_cells` | taskboard/views.py:4592, taskboard/views.py:4601 |
| `_retro_facts` | `entries.mon_d` | taskboard/views.py:4904, taskboard/views.py:4905 |
| `_retro_facts` | `entries.project_entries` | taskboard/views.py:4884 |
| `_retro_facts` | `project_stages` | taskboard/views.py:4145 |
| `_retro_rows` | `_frame_rule` | taskboard/views.py:4925, taskboard/views.py:4970 |
| `_retro_rows` | `_literal_cell` | taskboard/views.py:4927, taskboard/views.py:4943, taskboard/views.py:4953, taskboard/views.py:4956, taskboard/views.py:4964, taskboard/views.py:4998 |
| `_retro_rows` | `_retro_facts` | taskboard/views.py:4926 |
| `_retro_rows` | `entries.day_label` | taskboard/views.py:4923, taskboard/views.py:4978 |
| `_retro_rows` | `entries.mon_d` | taskboard/views.py:4939 |
| `_retro_rows` | `project_stages` | taskboard/views.py:4162 |
| `_roadblock_row` | `_literal_cell` | taskboard/views.py:4693, taskboard/views.py:4720, taskboard/views.py:4724, taskboard/views.py:4727, taskboard/views.py:4736 |
| `_roadblock_row` | `entries.day_label` | taskboard/views.py:4676, taskboard/views.py:4691 |
| `_roadblock_row` | `entries.mon_d` | taskboard/views.py:4705, taskboard/views.py:4714 |
| `_roadblock_rows` | `_frame_rule` | taskboard/views.py:4752 |
| `_roadblock_rows` | `_roadblock_row` | taskboard/views.py:4761 |
| `_stage_chip` | `entries.mon_d` | taskboard/views.py:4246 |
| `_stage_gantt_rows` | `TaskboardApp.refresh_view` | prototypes/capture_round/proto.py:1429, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/people_round/proto.py:1068 |
| `_stage_gantt_rows` | `_literal_cell` | taskboard/views.py:4441, taskboard/views.py:4458 |
| `_stage_gantt_rows` | `_stage_cells` | taskboard/views.py:4465 |
| `_stage_gantt_rows` | `_stage_chip` | taskboard/views.py:4466 |
| `_stage_gantt_rows` | `render_view` | .fast-dev-flow/probes/_probe_collision.py:33, .fast-dev-flow/probes/_probe_premises.py:62 |
| `_stage_gantt_rows` | `task_stage` | taskboard/views.py:4398 |
| `_stage_scope` | `_is_finished` | taskboard/views.py:4207 |
| `_stage_scope` | `project_stages` | taskboard/views.py:4188 |
| `_stage_state` | `entries.stage_blocked` | taskboard/views.py:4222 |
| `_thread_lines` | `_frame_rule` | taskboard/views.py:4841 |
| `_thread_lines` | `_literal_cell` | taskboard/views.py:4847 |
| `_thread_lines` | `entries.day_label` | taskboard/views.py:4845 |
| `apply_project_stages` | `normalise_stage_id` | taskboard/models.py:1315 |
| `apply_project_stages` | `normalise_stages` | taskboard/models.py:1311 |
| `entries.current_stage` | `project_stages` | taskboard/entries.py:346 |
| `entries.day_label` | `entries.mon_d` | taskboard/entries.py:221 |
| `entries.entry_target` | `entries.current_stage` | taskboard/entries.py:389, taskboard/entries.py:397 |
| `entries.entry_target` | `entries.project_entries` | taskboard/entries.py:375 |
| `entries.entry_target` | `project_stages` | taskboard/entries.py:360 |
| `entries.entry_target` | `task_stage` | taskboard/entries.py:385 |
| `entries.open_roadblocks` | `entries.project_entries` | taskboard/entries.py:175 |
| `entries.project_entries` | `Directory.add` | taskboard/entries.py:149 |
| `entries.stage_blocked` | `entries.open_roadblocks` | taskboard/entries.py:205 |
| `entries.stage_blocked` | `project_stages` | taskboard/entries.py:203 |
| `followup_notice_lines` | `entries.open_roadblocks` | taskboard/app.py:1091 |
| `normalise_stage_entry` | `normalise_stage_date` | taskboard/models.py:1227, taskboard/models.py:1228, taskboard/models.py:1234 |
| `normalise_stage_entry` | `normalise_stage_id` | taskboard/models.py:1224 |
| `normalise_stage_entry` | `normalise_stage_name` | taskboard/models.py:1235 |
| `normalise_stages` | `Directory.add` | taskboard/models.py:1252 |
| `normalise_stages` | `normalise_stage_entry` | taskboard/models.py:1249 |
| `notice_lanes` | `read_board_quiet` | taskboard/app.py:1069 |
| `project_stages` | `normalise_stages` | taskboard/models.py:1274 |
| `read_board_quiet` | `Project.from_dict` | taskboard/app.py:1051 |
| `read_board_quiet` | `Task.from_dict` | taskboard/app.py:1051 |
| `render_gantt` | `Directory.add` | taskboard/views.py:3047, taskboard/views.py:3050, taskboard/views.py:3055, taskboard/views.py:3080, taskboard/views.py:3803, taskboard/views.py:3842, taskboard/views.py:3864, taskboard/views.py:3866, taskboard/views.py:3868, taskboard/views.py:3909, taskboard/views.py:3925, taskboard/views.py:3928, taskboard/views.py:3946 |
| `render_view` | `Directory.add` | prototypes/present_portfolio/portfolio_proto.py:289 |
| `render_view` | `_stage_scope` | taskboard/views.py:10077 |
| `render_view` | `render_gantt` | _prototypes/gantt_line_circle.py:147, taskboard/views.py:10098, taskboard/views.py:10106 |
| `render_view` | `render_kanban` | taskboard/views.py:10059, taskboard/views.py:10068 |
| `render_view` | `report_deck.render` | taskboard/views.py:5855 |
| `render_view` | `stage_gantt` | taskboard/views.py:10079 |
| `render_view` | `views.render_present` | prototypes/present_portfolio/portfolio_proto.py:373 |
| `report_deck._project_slide` | `report_deck._entries` | taskboard/report_deck.py:391 |
| `report_deck.render` | `report_deck._project_slide` | taskboard/report_deck.py:534 |
| `stage_gantt` | `_ahead_line` | taskboard/views.py:5080 |
| `stage_gantt` | `_frame_rule` | taskboard/views.py:5108 |
| `stage_gantt` | `_goal_of` | taskboard/views.py:4320 |
| `stage_gantt` | `_literal_cell` | taskboard/views.py:5062 |
| `stage_gantt` | `_log_rows` | taskboard/views.py:5074 |
| `stage_gantt` | `_retro_rows` | taskboard/views.py:5077 |
| `stage_gantt` | `_roadblock_rows` | taskboard/views.py:5079 |
| `stage_gantt` | `_stage_axis` | taskboard/views.py:5057 |
| `stage_gantt` | `_stage_gantt_rows` | taskboard/views.py:5100 |
| `stage_gantt` | `_stage_legend` | taskboard/views.py:5115 |
| `stage_gantt` | `_stage_state` | taskboard/views.py:4290 |
| `stage_gantt` | `_thread_lines` | taskboard/views.py:5093 |
| `stage_gantt` | `entries.day_label` | taskboard/views.py:5069 |
| `stage_gantt` | `entries.mon_d` | taskboard/views.py:5085 |
| `stage_gantt` | `entries.open_roadblocks` | taskboard/views.py:4289 |
| `stage_gantt` | `entries.project_entries` | taskboard/views.py:4291 |
| `stage_gantt` | `project_stages` | taskboard/views.py:4145, taskboard/views.py:4162 |
| `stage_gantt` | `task_stage` | taskboard/views.py:4308 |
| `strip.WhenStrip.action_submit` | `TaskboardApp._commit_entry` | taskboard/strip.py:799 |
| `strip.WhenStrip.action_submit` | `TaskboardApp._on_when_submitted` | taskboard/strip.py:801 |
| `strip.WhenStrip.on_input_changed` | `TaskboardApp._on_entry_changed` | taskboard/strip.py:763 |
| `strip.WhenStrip.on_input_changed` | `TaskboardApp._on_when_changed` | taskboard/strip.py:765 |
| `strip.WhenStrip.on_input_submitted` | `TaskboardApp._commit_entry` | taskboard/strip.py:773 |
| `strip.WhenStrip.on_input_submitted` | `TaskboardApp._on_when_submitted` | taskboard/strip.py:775 |
| `strip.WhenStrip.on_mount` | `strip.WhenStrip._paint_echo` | taskboard/strip.py:678, taskboard/strip.py:681 |
| `strip.WhenStrip.on_mount` | `strip.WhenStrip.add_hint` | taskboard/strip.py:724 |
| `strip.WhenStrip.on_resize` | `strip.WhenStrip._paint_echo` | taskboard/strip.py:742, taskboard/strip.py:748, taskboard/strip.py:755 |
| `strip.WhenStrip.on_resize` | `strip.WhenStrip.add_hint` | taskboard/strip.py:724 |
| `strip.echo_entry` | `entries.day_label` | taskboard/strip.py:427, taskboard/strip.py:449, taskboard/strip.py:456, taskboard/strip.py:460 |
| `strip.echo_entry` | `entries.entry_target` | taskboard/strip.py:375 |
| `strip.echo_entry` | `entries.open_roadblocks` | taskboard/strip.py:386 |
| `strip.echo_entry` | `entries.parse_entry` | taskboard/strip.py:381 |
| `task_stage` | `normalise_stage_id` | taskboard/models.py:1294 |
| `task_stage` | `project_stages` | taskboard/models.py:1297 |
| `views._all_timeline` | `Directory.add` | taskboard/views.py:3047, taskboard/views.py:3050, taskboard/views.py:3055, taskboard/views.py:3080 |
| `views._all_timeline` | `views._all_layout` | taskboard/views.py:9584 |
| `views._all_timeline` | `views.present_entries_block` | taskboard/views.py:9575, taskboard/views.py:9617 |
| `views.present_entries_block` | `Directory.add` | taskboard/views.py:8538 |
| `views.present_entries_block` | `entries.open_roadblocks` | taskboard/views.py:8457 |
| `views.present_entries_block` | `entries.project_entries` | taskboard/views.py:8547 |
| `views.present_entries_block` | `project_stages` | taskboard/views.py:8458 |
| `views.present_entries_block` | `views.present_entry_row` | taskboard/views.py:8579 |
| `views.present_entries_data` | `Directory.add` | taskboard/views.py:8538 |
| `views.present_entries_data` | `entries.open_roadblocks` | taskboard/views.py:8457 |
| `views.present_entries_data` | `entries.project_entries` | taskboard/views.py:8547 |
| `views.present_entries_data` | `project_stages` | taskboard/views.py:8458 |
| `views.present_entries_data` | `views.present_entry_glyph` | taskboard/views.py:8495 |
| `views.present_entries_data` | `views.present_entry_tail` | taskboard/views.py:8601 |
| `views.present_entry_glyph` | `entries.open_roadblocks` | taskboard/views.py:8457 |
| `views.present_entry_glyph` | `project_stages` | taskboard/views.py:8458 |
| `views.present_entry_row` | `entries.open_roadblocks` | taskboard/views.py:8457 |
| `views.present_entry_row` | `project_stages` | taskboard/views.py:8458 |
| `views.present_entry_row` | `views.present_entry_glyph` | taskboard/views.py:8495 |
| `views.present_entry_row` | `views.present_entry_tail` | taskboard/views.py:8508 |
| `views.present_entry_tail` | `entries.open_roadblocks` | taskboard/views.py:8457 |
| `views.present_entry_tail` | `project_stages` | taskboard/views.py:8458 |
| `views.render_present` | `Directory.add` | taskboard/views.py:3047, taskboard/views.py:3050, taskboard/views.py:3055, taskboard/views.py:3080 |
| `views.render_present` | `views.present_entries_block` | taskboard/views.py:9263 |
| `views.render_present_all` | `views._all_timeline` | taskboard/views.py:9661, taskboard/views.py:9666 |
| `views.render_present_all` | `views.render_present` | taskboard/views.py:9658 |

Top-level sites (no marked node above them):

- `Board._to_dict`: taskboard/models.py:1578, taskboard/models.py:1579, taskboard/team_sync.py:157
- `Directory._commit`: taskboard/marks.py:214, taskboard/marks.py:235, taskboard/marks.py:251
- `Directory._read`: taskboard/__main__.py:66, taskboard/__main__.py:75, taskboard/marks.py:110, taskboard/marks.py:169, taskboard/marks.py:86, taskboard/people.py:142, taskboard/people.py:166
- `Directory.add`: prototypes/backlog_round/build_html.py:35, prototypes/capture_round/build_html.py:49, prototypes/export_to_skill.py:141, prototypes/html_report/variant_a/build.py:340, prototypes/html_report/variant_b/build.py:122, prototypes/milestone_marks/build_html.py:34, prototypes/milestone_row/proto.py:233, prototypes/milestone_row/proto.py:248, prototypes/multi_board/build_html.py:21, prototypes/people_round/build_html.py:34, prototypes/present_portfolio/build_html.py:20, prototypes/verify_language.py:12706, prototypes/verify_language.py:13013, prototypes/verify_language.py:6100, prototypes/verify_language.py:761, prototypes/verify_variants.py:66, taskboard/app.py:1427, taskboard/app.py:1983, taskboard/boards.py:265, taskboard/inbox.py:363, taskboard/inbox.py:394, taskboard/inbox.py:466, taskboard/inbox.py:468, taskboard/marks.py:146, taskboard/modals.py:1497, taskboard/modals.py:3417, taskboard/models.py:2441, taskboard/models.py:3148, taskboard/models.py:3299, taskboard/models.py:3304, taskboard/team_sync.py:274, taskboard/team_sync.py:53, taskboard/views.py:2471, taskboard/views.py:2473, taskboard/views.py:8104
- `Directory.edit`: taskboard/app.py:1428, taskboard/app.py:931, taskboard/modals.py:3418
- `PersonForm._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:3243, taskboard/modals.py:3247, taskboard/modals.py:3514
- `PersonForm.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `PresentScreen.__init__`: taskboard/app.py:4007
- `PresentScreen._frame_text`: prototypes/backlog_round/proto.py:457, taskboard/app.py:543
- `PresentScreen._paint`: taskboard/app.py:1435, taskboard/app.py:302, taskboard/app.py:306, taskboard/app.py:481, taskboard/app.py:489, taskboard/app.py:502, taskboard/app.py:526, taskboard/app.py:546, taskboard/app.py:572, taskboard/app.py:598, taskboard/app.py:613, taskboard/app.py:636, taskboard/app.py:646, taskboard/app.py:677, taskboard/app.py:687, taskboard/app.py:703
- `PresentScreen._render_all`: prototypes/backlog_round/proto.py:461, prototypes/backlog_round/proto.py:859, taskboard/app.py:460, taskboard/app.py:609
- `Project.from_dict`: taskboard/models.py:1507, taskboard/models.py:1513, taskboard/team_sync.py:221, taskboard/team_sync.py:279, taskboard/team_sync.py:295
- `ProjectModal.__init__`: taskboard/app.py:7026, taskboard/modals.py:2078
- `ProjectModal._reload_stages`: taskboard/modals.py:1771
- `ProjectModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1948, taskboard/modals.py:3514
- `ProjectModal.action_stage_add`: taskboard/modals.py:1892
- `ProjectModal.action_stage_delete`: taskboard/modals.py:1898
- `ProjectModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `ProjectPicker._on_edited`: taskboard/modals.py:2080
- `Task.from_dict`: taskboard/models.py:1507, taskboard/models.py:1513, taskboard/team_sync.py:221, taskboard/team_sync.py:279, taskboard/team_sync.py:295
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/present_rulers/legend_proto.py:95, prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._open_board`: taskboard/app.py:1118, taskboard/app.py:3185, taskboard/app.py:3552, taskboard/app.py:3589, taskboard/app.py:900
- `TaskboardApp._select_first`: taskboard/app.py:4470
- `TaskboardApp.action_undo`: taskboard/app.py:2965
- `TaskboardApp.enter_lens`: taskboard/app.py:3314
- `TaskboardApp.leave_lens`: taskboard/app.py:3548, taskboard/app.py:5807
- `TaskboardApp.recompose_lens`: taskboard/app.py:4519, taskboard/app.py:4655, taskboard/app.py:4679, taskboard/app.py:4743, taskboard/app.py:6250, taskboard/app.py:6273, taskboard/app.py:6809, taskboard/app.py:6865, taskboard/app.py:6916
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, taskboard/app.py:114, taskboard/app.py:1522, taskboard/app.py:1540, taskboard/app.py:2559, taskboard/app.py:2613, taskboard/app.py:2811, taskboard/app.py:2865, taskboard/app.py:3263, taskboard/app.py:3597, taskboard/app.py:3653, taskboard/app.py:3801, taskboard/app.py:3827, taskboard/app.py:3912, taskboard/app.py:4131, taskboard/app.py:4465, taskboard/app.py:4471, taskboard/app.py:4477, taskboard/app.py:4533, taskboard/app.py:4657, taskboard/app.py:4681, taskboard/app.py:4745, taskboard/app.py:4816, taskboard/app.py:4828, taskboard/app.py:4962, taskboard/app.py:5350, taskboard/app.py:5370, taskboard/app.py:5813, taskboard/app.py:5894, taskboard/app.py:5921, taskboard/app.py:6000, taskboard/app.py:6019, taskboard/app.py:6027, taskboard/app.py:6035, taskboard/app.py:6076, taskboard/app.py:6136, taskboard/app.py:6148, taskboard/app.py:6162, taskboard/app.py:6177, taskboard/app.py:6183, taskboard/app.py:6193, taskboard/app.py:6199, taskboard/app.py:6208, taskboard/app.py:6226, taskboard/app.py:6231, taskboard/app.py:6236, taskboard/app.py:6252, taskboard/app.py:6275, taskboard/app.py:6284, taskboard/app.py:6293, taskboard/app.py:6342, taskboard/app.py:6359, taskboard/app.py:6446, taskboard/app.py:6504, taskboard/app.py:6516, taskboard/app.py:6685, taskboard/app.py:6811, taskboard/app.py:6841, taskboard/app.py:6867, taskboard/app.py:6918, taskboard/app.py:6922, taskboard/app.py:937, taskboard/app.py:966, taskboard/modals.py:2238, taskboard/modals.py:2254, taskboard/modals.py:3579
- `render_gantt`: _prototypes/gantt_circle_pulse.py:135, prototypes/capture_gantt_shipped.py:39, prototypes/next_level/capture.py:100 (ref), prototypes/next_level/proto.py:209
- `render_kanban`: prototypes/edit_modal/measure_real.py:77, prototypes/kanban_priority/proto.py:202, prototypes/next_level/capture.py:85, prototypes/next_level/capture.py:97 (ref), prototypes/next_level/proto.py:258
- `report_deck.render`: prototypes/capture.py:49, prototypes/next_level/proto.py:58, prototypes/present_portfolio/app_capture.py:101, prototypes/present_rulers/legend_proto.py:65, prototypes/verify_language.py:11161, prototypes/verify_language.py:11899, prototypes/verify_language.py:11974, prototypes/verify_language.py:12037, prototypes/verify_language.py:12770, prototypes/verify_language.py:7817, prototypes/verify_language.py:7830, prototypes/verify_variants.py:97, taskboard/report_html.py:221
- `strip.WhenStrip._paint_echo`: taskboard/strip.py:731, taskboard/strip.py:736
- `strip.WhenStrip.action_close`: taskboard/strip.py:787
- `strip.WhenStrip.on_mount`: prototypes/capture_round/proto.py:1262, prototypes/capture_round/proto.py:1299, prototypes/capture_round/proto.py:1385, prototypes/edit_modal/capture_after.py:42, prototypes/edit_modal/proto.py:430, prototypes/kanban_priority/proto.py:172, prototypes/kanban_variants.py:467, prototypes/milestone_marks/proto.py:554, prototypes/milestone_marks/proto.py:566, prototypes/milestone_marks/proto.py:619, prototypes/milestone_marks/proto.py:633, prototypes/multi_board/mb_proto.py:1000, prototypes/multi_board/mb_proto.py:947, prototypes/people_round/proto.py:1000, prototypes/people_round/proto.py:573, prototypes/people_round/proto.py:686, prototypes/people_round/proto.py:940, taskboard/modals.py:3458
- `views._all_timeline`: prototypes/backlog_round/proto.py:864
- `views.render_present`: prototypes/present_portfolio/app_capture.py:106, prototypes/present_rulers/proto.py:129

## Graph node without mark (no code yet)

- `taskboard/models.py` — `Stage`
- `taskboard/models.py` — `Project`
- `taskboard/models.py` — `Task`
- `taskboard/modals.py` — `ProjectModal.BINDINGS`
- `taskboard/people.py` — `Person`
- `taskboard/app.py` — `TaskboardApp.PeopleDirectory._saved`
- `taskboard/keymap.py` — `KEYMAP`
- `taskboard/keymap.py` — `keymap.PRESENT_KEYS`

## Input in graph, not a parameter in code

- `taskboard/modals.py:1799` — graph input `index` not a parameter of `ProjectModal._show_stage`
- `taskboard/views.py:4323` — graph input `active` not a parameter of `_stage_axis`
- `taskboard/views.py:4379` — graph input `active` not a parameter of `_stage_gantt_rows`
- `taskboard/views.py:4379` — graph input `axis` not a parameter of `_stage_gantt_rows`
- `taskboard/views.py:4379` — graph input `width` not a parameter of `_stage_gantt_rows`
- `taskboard/views.py:4250` — graph input `axis` not a parameter of `_stage_cells`
- `taskboard/views.py:4556` — graph input `active` not a parameter of `_log_rows`
- `taskboard/views.py:4556` — graph input `axis` not a parameter of `_log_rows`
- `taskboard/views.py:4556` — graph input `width` not a parameter of `_log_rows`
- `taskboard/views.py:4533` — graph input `axis` not a parameter of `_log_cells`
- `taskboard/views.py:4533` — graph input `entries` not a parameter of `_log_cells`
- `taskboard/views.py:4512` — graph input `axis` not a parameter of `_log_block_marks`
- `taskboard/views.py:4502` — graph input `axis` not a parameter of `_log_point_marks`
- `taskboard/views.py:4740` — graph input `active` not a parameter of `_roadblock_rows`
- `taskboard/views.py:4682` — graph input `scope` not a parameter of `_roadblock_row`
- `taskboard/views.py:4682` — graph input `roadblock` not a parameter of `_roadblock_row`
- `taskboard/views.py:4765` — graph input `active` not a parameter of `_ahead_line`
- `taskboard/views.py:4810` — graph input `active` not a parameter of `_thread_lines`
- `taskboard/views.py:4912` — graph input `project` not a parameter of `_retro_rows`

## Parameter in code, not an input in graph

- `taskboard/modals.py:1663` — parameter `tags_in_use: None` not in graph
- `taskboard/views.py:7701` — parameter `today: None` not in graph
- `taskboard/views.py:7701` — parameter `width: None` not in graph
- `taskboard/views.py:7701` — parameter `height: None` not in graph
- `taskboard/views.py:7701` — parameter `line_map: None` not in graph
- `taskboard/views.py:7701` — parameter `presentation: None` not in graph
- `taskboard/views.py:7701` — parameter `sort: None` not in graph
- `taskboard/views.py:7701` — parameter `group: None` not in graph
- `taskboard/views.py:7701` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7701` — parameter `focus: None` not in graph
- `taskboard/strip.py:624` — parameter `**kwargs: None` not in graph
- `taskboard/views.py:4323` — parameter `projs: None` not in graph
- `taskboard/views.py:4379` — parameter `projs: None` not in graph
- `taskboard/views.py:4379` — parameter `board: None` not in graph
- `taskboard/views.py:4379` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4379` — parameter `geo: None` not in graph
- `taskboard/views.py:4379` — parameter `w: int` not in graph
- `taskboard/views.py:4379` — parameter `tids: dict | None` not in graph
- `taskboard/views.py:4250` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4215` — parameter `opens: None` not in graph
- `taskboard/views.py:4556` — parameter `projs: None` not in graph
- `taskboard/views.py:4556` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4556` — parameter `geo: None` not in graph
- `taskboard/views.py:4556` — parameter `w: int` not in graph
- `taskboard/views.py:4556` — parameter `today: date` not in graph
- `taskboard/views.py:4533` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4533` — parameter `sp: _StageProj` not in graph
- `taskboard/views.py:4533` — parameter `items: None` not in graph
- `taskboard/views.py:4512` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4512` — parameter `follows: None` not in graph
- `taskboard/views.py:4502` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:4740` — parameter `projs: None` not in graph
- `taskboard/views.py:4740` — parameter `people: None` not in graph
- `taskboard/views.py:4682` — parameter `sp: _StageProj` not in graph
- `taskboard/views.py:4682` — parameter `rb: None` not in graph
- `taskboard/views.py:4682` — parameter `people: None` not in graph
- `taskboard/views.py:4765` — parameter `projs: None` not in graph
- `taskboard/views.py:4810` — parameter `projs: None` not in graph
- `taskboard/views.py:4810` — parameter `people: None` not in graph
- `taskboard/views.py:4912` — parameter `sp: _StageProj` not in graph
- `taskboard/views.py:4912` — parameter `sel: None` not in graph
- `taskboard/views.py:4112` — parameter `pad: bool` not in graph
- `taskboard/views.py:8461` — parameter `ctx: None` not in graph
- `taskboard/views.py:8471` — parameter `ctx: None` not in graph
- `taskboard/views.py:8499` — parameter `ctx: None` not in graph

## Input type mismatch

- `taskboard/modals.py:1824` — `event`: graph `object` vs code `OptionList.OptionHighlighted`
- `taskboard/modals.py:1834` — `event`: graph `object` vs code `Input.Changed`
- `taskboard/modals.py:517` — `event`: graph `object` vs code `Input.Changed`
- `taskboard/modals.py:1849` — `event`: graph `object` vs code `Select.Changed`
- `taskboard/views.py:5038` — `today`: graph `date` vs code `date | None`
- `taskboard/views.py:4178` — `today`: graph `date` vs code `date | None`
- `taskboard/views.py:4250` — `today`: graph `date` vs code `date | None`
- `taskboard/app.py:3004` — `board_path`: graph `Optional[str]` vs code `str | Path | None`
- `taskboard/app.py:4386` — `rows`: graph `dict` vs code `dict | None`

## Parameter unannotated in code (cannot compare)

- `taskboard/models.py:1174` — `value` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1195` — `value` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1205` — `value` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1215` — `entry` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1239` — `value` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1259` — `project` has no annotation (graph: `Optional[Project]`)
- `taskboard/models.py:1279` — `project` has no annotation (graph: `Optional[Project]`)
- `taskboard/models.py:1279` — `task` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1304` — `board` has no annotation (graph: `Board`)
- `taskboard/models.py:1304` — `project` has no annotation (graph: `Project`)
- `taskboard/models.py:1304` — `stages` has no annotation (graph: `list`)
- `taskboard/models.py:1529` — `item` has no annotation (graph: `object`)
- `taskboard/views.py:7701` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:7701` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:7701` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/people.py:223` — `change` has no annotation (graph: `callable`)
- `taskboard/entries.py:129` — `project` has no annotation (graph: `object`)
- `taskboard/entries.py:168` — `project` has no annotation (graph: `object`)
- `taskboard/entries.py:198` — `project` has no annotation (graph: `object`)
- `taskboard/entries.py:198` — `stage_id` has no annotation (graph: `Optional[str]`)
- `taskboard/entries.py:260` — `people` has no annotation (graph: `object`)
- `taskboard/entries.py:341` — `project` has no annotation (graph: `object`)
- `taskboard/entries.py:363` — `board` has no annotation (graph: `object`)
- `taskboard/entries.py:363` — `selection` has no annotation (graph: `Optional[tuple]`)
- `taskboard/strip.py:369` — `board` has no annotation (graph: `object`)
- `taskboard/strip.py:369` — `selection` has no annotation (graph: `Optional[tuple]`)
- `taskboard/strip.py:624` — `app` has no annotation (graph: `object`)
- `taskboard/strip.py:624` — `task` has no annotation (graph: `object`)
- `taskboard/strip.py:738` — `event` has no annotation (graph: `object`)
- `taskboard/views.py:3738` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3738` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3738` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:3738` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3738` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3738` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3738` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3738` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:10032` — `mode` has no annotation (graph: `str`)
- `taskboard/views.py:10032` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:10032` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:10032` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10032` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:10032` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:10032` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:10032` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:10032` — `presentation` has no annotation (graph: `str`)
- `taskboard/views.py:10032` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:10032` — `kanban_sort` has no annotation (graph: `str`)
- `taskboard/views.py:10032` — `kanban_group` has no annotation (graph: `str`)
- `taskboard/views.py:10032` — `kanban_collapsed` has no annotation (graph: `bool`)
- `taskboard/views.py:10032` — `kanban_focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10032` — `gantt_focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10032` — `gantt_previous` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:10032` — `lanes_presentation` has no annotation (graph: `str`)
- `taskboard/views.py:10032` — `focus_presentation` has no annotation (graph: `str`)
- `taskboard/views.py:5038` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5038` — `sel` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4178` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4178` — `focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:4379` — `sel` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4250` — `stage` has no annotation (graph: `Stage`)
- `taskboard/views.py:4215` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4215` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:4215` — `stage` has no annotation (graph: `Stage`)
- `taskboard/views.py:4235` — `stage` has no annotation (graph: `Stage`)
- `taskboard/views.py:4556` — `sel` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4512` — `cells` has no annotation (graph: `list[tuple(str, str)]`)
- `taskboard/views.py:4512` — `roadblock` has no annotation (graph: `Roadblock`)
- `taskboard/views.py:4502` — `cells` has no annotation (graph: `list[tuple(str, str)]`)
- `taskboard/views.py:4502` — `entry` has no annotation (graph: `Entry`)
- `taskboard/views.py:4740` — `sel` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4810` — `sel` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4150` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4150` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:4170` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4170` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:4880` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4880` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:4912` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4112` — `text` has no annotation (graph: `str`)
- `taskboard/app.py:1019` — `path` has no annotation (graph: `Path`)
- `taskboard/app.py:1057` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/app.py:1077` — `lanes` has no annotation (graph: `list[tuple[str, str, Optional[Board], str]]`)
- `taskboard/views.py:8461` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:8461` — `entry` has no annotation (graph: `Entry`)
- `taskboard/views.py:8471` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:8471` — `entry` has no annotation (graph: `Entry`)
- `taskboard/views.py:8499` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:8499` — `entry` has no annotation (graph: `Entry`)
- `taskboard/views.py:8551` — `project_ids` has no annotation (graph: `tuple[str, ...]`)
- `taskboard/views.py:8587` — `project_ids` has no annotation (graph: `tuple[str, ...]`)
- `taskboard/views.py:9496` — `plan` has no annotation (graph: `list`)
- `taskboard/views.py:9496` — `folded` has no annotation (graph: `frozenset`)
- `taskboard/views.py:9565` — `cur` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:9565` — `folded` has no annotation (graph: `frozenset`)
- `taskboard/views.py:9644` — `cursor` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:9644` — `folded` has no annotation (graph: `frozenset`)

## Default value mismatch

- `taskboard/views.py:4178` — `today`: graph no default vs code default `None`
- `taskboard/views.py:4250` — `today`: graph no default vs code default `None`
- `taskboard/app.py:4386` — `rows`: graph no default vs code default `None`
- `taskboard/views.py:8551` — `project_suffix`: graph no default vs code default `False`

## Output type mismatch

- `taskboard/modals.py:1663` — constructor node: graph `None` vs class `ProjectModal`
- `taskboard/views.py:7701` — graph `object` vs code `Text`
- `taskboard/strip.py:624` — constructor node: graph `None` vs class `WhenStrip`
- `taskboard/views.py:4250` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:4533` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:4880` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/app.py:3004` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/app.py:1019` — graph `tuple[Optional[Board], str]` vs code `tuple[Board | None, str]`
- `taskboard/app.py:1057` — graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board | None, str]]`
- `taskboard/app.py:280` — constructor node: graph `None` vs class `PresentScreen`

## Return unannotated in code (cannot compare)

- `taskboard/entries.py:341` — graph `Optional[Stage]`, no return annotation
- `taskboard/entries.py:363` — graph `tuple(object project, Optional[Stage] stage, Optional[Entry] entry)Optional[]`, no return annotation
- `taskboard/app.py:6537` — graph `Optional[tuple]`, no return annotation
- `taskboard/views.py:4170` — graph `Optional[Task]`, no return annotation
- `taskboard/app.py:4370` — graph `Optional[StageScope]`, no return annotation
- `taskboard/views.py:9496` — graph `tuple[dict, bool, list, dict]`, no return annotation
- `taskboard/views.py:9565` — graph `tuple[list, list, Optional[tuple]]`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 2 replaced by a later graph: `KEYMAP`, `TaskboardApp.__init__`
