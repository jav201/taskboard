# Code-Wire extractor report

- Marks found: 82
- Graph nodes parsed: 91
- Real calls between marked nodes: 169
- Findings: 95 (93 drift, 2 info)
- Ambiguous call resolutions (a name matched several defs): 1006
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 9 |
| Input in graph, not a parameter in code | 2 |
| Parameter in code, not an input in graph | 4 |
| Input type mismatch | 2 |
| Parameter unannotated in code (cannot compare) | 67 |
| Output type mismatch | 7 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `Board._to_dict` | `project_tags` | taskboard/models.py:1374 |
| `PresentScreen.action_export` | `_gantt_frame` | taskboard/views.py:3748 |
| `PresentScreen.action_export` | `_kanban_grouped` | taskboard/views.py:6643 |
| `PresentScreen.action_export` | `_kanban_lanes` | taskboard/views.py:6639 |
| `PresentScreen.action_export` | `_kanban_matrix` | taskboard/views.py:6636 |
| `PresentScreen.action_export` | `board_chip` | taskboard/views.py:718, taskboard/views.py:8948 |
| `PresentScreen.action_export` | `card_cell` | taskboard/views.py:4632, taskboard/views.py:5520 |
| `PresentScreen.action_export` | `present_deck_boards` | taskboard/app.py:697 |
| `Project.from_dict` | `normalise_tags` | taskboard/models.py:1120 |
| `ProjectModal._save` | `parse_tag_field` | taskboard/modals.py:1718 |
| `ProjectModal.compose` | `project_tags` | taskboard/modals.py:1638 |
| `ProjectModal.compose` | `tag_use_label` | taskboard/modals.py:1637 |
| `ProjectPicker.action_edit` | `LensBoard.save` | taskboard/modals.py:1843 |
| `ProjectPicker.action_edit` | `ProjectModal.__init__` | taskboard/modals.py:1825 |
| `ProjectPicker.action_edit` | `TaskboardApp.refresh_view` | taskboard/modals.py:1844 |
| `ProjectPicker.action_edit` | `TaskboardApp.tags_in_use` | taskboard/modals.py:1826 |
| `TaskboardApp._foreign_refusal` | `origin` | taskboard/app.py:3245 |
| `TaskboardApp._on_tag` | `TaskboardApp.enter_lens` | taskboard/app.py:3157 |
| `TaskboardApp.action_add_project` | `ProjectModal.__init__` | taskboard/app.py:6139 |
| `TaskboardApp.action_add_project` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:6136 |
| `TaskboardApp.action_add_project` | `TaskboardApp.tags_in_use` | taskboard/app.py:6140 |
| `TaskboardApp.action_add_task` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:5771 |
| `TaskboardApp.action_add_task` | `TaskboardApp.refresh_view` | taskboard/app.py:5465 |
| `TaskboardApp.action_archive` | `LensBoard.save` | taskboard/app.py:4512, taskboard/app.py:6012 |
| `TaskboardApp.action_archive` | `TaskboardApp._foreign_refusal` | taskboard/app.py:6002 |
| `TaskboardApp.action_archive` | `TaskboardApp.recompose_lens` | taskboard/app.py:6027 |
| `TaskboardApp.action_archive` | `TaskboardApp.refresh_view` | taskboard/app.py:4513, taskboard/app.py:5506, taskboard/app.py:5512, taskboard/app.py:5522, taskboard/app.py:5528, taskboard/app.py:6029 |
| `TaskboardApp.action_cascade_mode` | `LensBoard.save` | taskboard/app.py:4798, taskboard/app.py:4869 |
| `TaskboardApp.action_cascade_mode` | `LensBoard.save_atomic` | taskboard/app.py:4796 |
| `TaskboardApp.action_cascade_mode` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4813 |
| `TaskboardApp.action_cascade_mode` | `TaskboardApp.recompose_lens` | taskboard/app.py:4800 |
| `TaskboardApp.action_cascade_mode` | `TaskboardApp.refresh_view` | taskboard/app.py:4802, taskboard/app.py:4870 |
| `TaskboardApp.action_delete` | `TaskboardApp._foreign_refusal` | taskboard/app.py:5957, taskboard/app.py:5968 |
| `TaskboardApp.action_delete` | `TaskboardApp.recompose_lens` | taskboard/app.py:5975 |
| `TaskboardApp.action_delete` | `TaskboardApp.refresh_view` | taskboard/app.py:5977 |
| `TaskboardApp.action_details` | `TaskboardApp.refresh_view` | taskboard/app.py:5356, taskboard/app.py:5364, taskboard/app.py:5405, taskboard/app.py:5465 |
| `TaskboardApp.action_details` | `TaskboardApp.switch_board` | taskboard/app.py:977 |
| `TaskboardApp.action_details` | `_read_board_path` | taskboard/app.py:5816 |
| `TaskboardApp.action_details` | `origin` | taskboard/app.py:5805 |
| `TaskboardApp.action_due_bump` | `LensBoard.save` | taskboard/app.py:4798 |
| `TaskboardApp.action_due_bump` | `LensBoard.save_atomic` | taskboard/app.py:4796 |
| `TaskboardApp.action_due_bump` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4661 |
| `TaskboardApp.action_due_bump` | `TaskboardApp.recompose_lens` | taskboard/app.py:4800 |
| `TaskboardApp.action_due_bump` | `TaskboardApp.refresh_view` | taskboard/app.py:4802 |
| `TaskboardApp.action_edit` | `LensBoard.save` | taskboard/app.py:4798, taskboard/app.py:5914 |
| `TaskboardApp.action_edit` | `LensBoard.save_atomic` | taskboard/app.py:4796 |
| `TaskboardApp.action_edit` | `TaskboardApp._foreign_refusal` | taskboard/app.py:5831 |
| `TaskboardApp.action_edit` | `TaskboardApp.recompose_lens` | taskboard/app.py:4800, taskboard/app.py:5917 |
| `TaskboardApp.action_edit` | `TaskboardApp.refresh_view` | taskboard/app.py:4802, taskboard/app.py:5919 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.leave_lens` | taskboard/app.py:5745 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:5149, taskboard/app.py:5738, taskboard/app.py:5742 |
| `TaskboardApp.action_link` | `LensBoard.save` | taskboard/app.py:4500, taskboard/app.py:4512 |
| `TaskboardApp.action_link` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:4437, taskboard/app.py:4449, taskboard/app.py:4487 |
| `TaskboardApp.action_link` | `TaskboardApp.refresh_view` | taskboard/app.py:4501, taskboard/app.py:4513 |
| `TaskboardApp.action_manage_phases` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:6165 |
| `TaskboardApp.action_manage_projects` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:6158 |
| `TaskboardApp.action_milestone_toggle` | `LensBoard.save` | taskboard/app.py:4359 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4346 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp.recompose_lens` | taskboard/app.py:4361 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp.refresh_view` | taskboard/app.py:4363 |
| `TaskboardApp.action_phase_move` | `LensBoard.save` | taskboard/app.py:4258 |
| `TaskboardApp.action_phase_move` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4243 |
| `TaskboardApp.action_phase_move` | `TaskboardApp.recompose_lens` | taskboard/app.py:4261 |
| `TaskboardApp.action_phase_move` | `TaskboardApp.refresh_view` | taskboard/app.py:4275 |
| `TaskboardApp.action_pin_toggle` | `LensBoard.save` | taskboard/app.py:5578 |
| `TaskboardApp.action_pin_toggle` | `TaskboardApp._foreign_refusal` | taskboard/app.py:5570 |
| `TaskboardApp.action_pin_toggle` | `TaskboardApp.recompose_lens` | taskboard/app.py:5580 |
| `TaskboardApp.action_pin_toggle` | `TaskboardApp.refresh_view` | taskboard/app.py:5582 |
| `TaskboardApp.action_prio_cycle` | `LensBoard.save` | taskboard/app.py:4334 |
| `TaskboardApp.action_prio_cycle` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4326 |
| `TaskboardApp.action_prio_cycle` | `TaskboardApp.recompose_lens` | taskboard/app.py:4336 |
| `TaskboardApp.action_prio_cycle` | `TaskboardApp.refresh_view` | taskboard/app.py:4338 |
| `TaskboardApp.action_project_move` | `Board.move_project` | taskboard/app.py:5659 |
| `TaskboardApp.action_project_move` | `LensBoard.save_atomic` | taskboard/app.py:5667, taskboard/boards.py:815, taskboard/boards.py:818 |
| `TaskboardApp.action_project_move` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:5634 |
| `TaskboardApp.action_project_move` | `TaskboardApp.refresh_view` | taskboard/app.py:5674 |
| `TaskboardApp.action_project_pin_toggle` | `LensBoard.save` | taskboard/app.py:5599 |
| `TaskboardApp.action_project_pin_toggle` | `TaskboardApp._foreign_refusal` | taskboard/app.py:5587 |
| `TaskboardApp.action_project_pin_toggle` | `TaskboardApp.recompose_lens` | taskboard/app.py:5604 |
| `TaskboardApp.action_project_pin_toggle` | `TaskboardApp.refresh_view` | taskboard/app.py:5606 |
| `TaskboardApp.action_purge_done` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:5930 |
| `TaskboardApp.action_report_export` | `_gantt_frame` | taskboard/views.py:3748 |
| `TaskboardApp.action_report_export` | `_kanban_grouped` | taskboard/views.py:6643 |
| `TaskboardApp.action_report_export` | `_kanban_lanes` | taskboard/views.py:6639 |
| `TaskboardApp.action_report_export` | `_kanban_matrix` | taskboard/views.py:6636 |
| `TaskboardApp.action_report_export` | `board_chip` | taskboard/views.py:718, taskboard/views.py:8948 |
| `TaskboardApp.action_report_export` | `card_cell` | taskboard/views.py:4632, taskboard/views.py:5520 |
| `TaskboardApp.action_tag_lens` | `sources` | taskboard/app.py:3146 |
| `TaskboardApp.action_tag_lens` | `tag_notices` | taskboard/app.py:3148 |
| `TaskboardApp.action_tag_lens` | `tag_rows` | taskboard/app.py:3147 |
| `TaskboardApp.action_task_move_board` | `LensBoard.save_atomic` | taskboard/boards.py:986, taskboard/boards.py:989 |
| `TaskboardApp.action_task_move_board` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:4541 |
| `TaskboardApp.action_task_move_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3104 |
| `TaskboardApp.action_toggle_blocked` | `LensBoard.save` | taskboard/app.py:4425 |
| `TaskboardApp.action_toggle_blocked` | `TaskboardApp._foreign_refusal` | taskboard/app.py:4417 |
| `TaskboardApp.action_toggle_blocked` | `TaskboardApp.recompose_lens` | taskboard/app.py:4427 |
| `TaskboardApp.action_toggle_blocked` | `TaskboardApp.refresh_view` | taskboard/app.py:4429 |
| `TaskboardApp.action_undo` | `LensBoard.save` | taskboard/app.py:4931, taskboard/app.py:4944, taskboard/app.py:4960, taskboard/app.py:4970, taskboard/app.py:5024 |
| `TaskboardApp.action_undo` | `LensBoard.save_atomic` | taskboard/app.py:4958, taskboard/app.py:5000 |
| `TaskboardApp.action_undo` | `TaskboardApp.recompose_lens` | taskboard/app.py:4918 |
| `TaskboardApp.action_undo` | `TaskboardApp.refresh_view` | taskboard/app.py:4920 |
| `TaskboardApp.action_view` | `TaskboardApp.leave_lens` | taskboard/app.py:5136 |
| `TaskboardApp.action_view` | `TaskboardApp.refresh_view` | taskboard/app.py:5142 |
| `TaskboardApp.enter_lens` | `TaskboardApp._label_board` | taskboard/app.py:3174 |
| `TaskboardApp.enter_lens` | `TaskboardApp._select_first` | taskboard/app.py:3178 |
| `TaskboardApp.enter_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3180 |
| `TaskboardApp.enter_lens` | `compose` | taskboard/app.py:3171 |
| `TaskboardApp.enter_lens` | `sources` | taskboard/app.py:3169 |
| `TaskboardApp.enter_lens` | `tag_notices` | taskboard/app.py:3181 |
| `TaskboardApp.leave_lens` | `TaskboardApp._label_board` | taskboard/app.py:3198 |
| `TaskboardApp.leave_lens` | `TaskboardApp._select_first` | taskboard/app.py:3201 |
| `TaskboardApp.leave_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3202 |
| `TaskboardApp.recompose_lens` | `TaskboardApp._label_board` | taskboard/app.py:3231 |
| `TaskboardApp.recompose_lens` | `TaskboardApp._select_first` | taskboard/app.py:3233 |
| `TaskboardApp.recompose_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3210, taskboard/app.py:3234 |
| `TaskboardApp.recompose_lens` | `compose` | taskboard/app.py:3218 |
| `TaskboardApp.refresh_view` | `TaskboardApp._select_first` | taskboard/app.py:5051 |
| `TaskboardApp.refresh_view` | `_gantt_frame` | taskboard/views.py:3748 |
| `TaskboardApp.refresh_view` | `_kanban_grouped` | taskboard/views.py:6643 |
| `TaskboardApp.refresh_view` | `_kanban_lanes` | taskboard/views.py:6639 |
| `TaskboardApp.refresh_view` | `_kanban_matrix` | taskboard/views.py:6636 |
| `TaskboardApp.refresh_view` | `board_chip` | taskboard/views.py:718, taskboard/views.py:8948 |
| `TaskboardApp.refresh_view` | `card_cell` | taskboard/views.py:4632, taskboard/views.py:5520 |
| `TaskboardApp.switch_board` | `LensBoard.save` | taskboard/app.py:3543, taskboard/app.py:3556 |
| `TaskboardApp.switch_board` | `LensBoard.save_atomic` | taskboard/models.py:2034, taskboard/models.py:2152 |
| `TaskboardApp.switch_board` | `TaskboardApp._label_board` | taskboard/app.py:3410, taskboard/app.py:3418 |
| `TaskboardApp.switch_board` | `TaskboardApp._run_team_sync` | taskboard/app.py:3602 |
| `TaskboardApp.switch_board` | `TaskboardApp._select_first` | taskboard/app.py:3305 |
| `TaskboardApp.switch_board` | `TaskboardApp.leave_lens` | taskboard/app.py:3374 |
| `TaskboardApp.switch_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3306, taskboard/app.py:3420 |
| `TaskboardApp.tags_in_use` | `normalise_tags` | taskboard/app.py:6118 |
| `TaskboardApp.tags_in_use` | `project_tags` | taskboard/app.py:6109 |
| `_all_head_row` | `_all_label` | taskboard/views.py:8205 |
| `_all_label` | `_origin_mark` | taskboard/views.py:8166 |
| `_all_label` | `origin` | taskboard/views.py:8164 |
| `_band_facts` | `_board_name` | taskboard/views.py:6064 |
| `_band_facts` | `origin` | taskboard/views.py:6062 |
| `_gantt_frame` | `_gantt_group_label` | taskboard/views.py:3885 |
| `_gantt_frame` | `board_chip` | taskboard/views.py:718 |
| `_gantt_group_label` | `_origin_mark` | taskboard/views.py:3602 |
| `_gantt_group_label` | `origin` | taskboard/views.py:3600 |
| `_kanban_cell` | `kanban_card` | taskboard/views.py:6010 |
| `_kanban_grouped` | `_band_facts` | taskboard/views.py:6158, taskboard/views.py:6173 |
| `_kanban_grouped` | `_kanban_cell` | taskboard/views.py:6265, taskboard/views.py:6278 |
| `_kanban_grouped` | `board_chip` | taskboard/views.py:718 |
| `_kanban_grouped` | `origin` | taskboard/views.py:6260 |
| `_kanban_lanes` | `_origin_mark` | taskboard/views.py:6604 |
| `_kanban_lanes` | `board_chip` | taskboard/views.py:718 |
| `_kanban_lanes` | `origin` | taskboard/views.py:6574 |
| `_kanban_matrix` | `_origin_mark` | taskboard/views.py:6457 |
| `_kanban_matrix` | `board_chip` | taskboard/views.py:718 |
| `_kanban_matrix` | `origin` | taskboard/views.py:6456 |
| `_read_board_path` | `Project.from_dict` | taskboard/lens.py:58, taskboard/lens.py:64 |
| `board_chip` | `_board_name` | taskboard/views.py:743 |
| `board_chip_text` | `_board_name` | taskboard/views.py:759 |
| `compose` | `lens_label` | taskboard/lens.py:361 |
| `compose` | `project_tags` | taskboard/lens.py:332 |
| `kanban_card` | `_origin_mark` | taskboard/views.py:5950 |
| `kanban_card` | `origin` | taskboard/views.py:5946 |
| `normalise_tags` | `normalise_tag_entry` | taskboard/models.py:1023 |
| `parse_tag_field` | `normalise_tag_entry` | taskboard/models.py:1061 |
| `parse_tag_field` | `tag_refusal` | taskboard/models.py:1063 |
| `present_deck_boards` | `_board_name` | taskboard/views.py:8067 |
| `present_deck_boards` | `origin` | taskboard/views.py:8059 |
| `project_tags` | `normalise_tags` | taskboard/models.py:1136, taskboard/models.py:1139 |
| `sources` | `Project.from_dict` | taskboard/lens.py:58, taskboard/lens.py:64 |
| `sources` | `_read_board_path` | taskboard/lens.py:132 |
| `tag_rows` | `project_tags` | taskboard/lens.py:182 |
| `tag_rows` | `sources` | taskboard/lens.py:167 |

Top-level sites (no marked node above them):

- `Board._to_dict`: taskboard/models.py:1382, taskboard/models.py:1383, taskboard/team_sync.py:157
- `BoardsHome._load`: taskboard/app.py:773
- `LensBoard.save`: .fast-dev-flow/probes/_probe_cost.py:28, .fast-dev-flow/probes/_probe_identity.py:27, prototypes/backlog_round/fixture.py:125, prototypes/capture_round/fixture.py:209, prototypes/capture_round/proto.py:171, prototypes/capture_round/proto.py:189, prototypes/capture_round/proto.py:392, prototypes/capture_round/proto.py:456, prototypes/capture_round/proto.py:510, prototypes/capture_round/proto.py:567, prototypes/capture_round/proto.py:641, prototypes/capture_round/proto.py:718, prototypes/milestone_marks/fixture.py:122, prototypes/milestone_row/proto.py:116, prototypes/multi_board/fixture.py:145, prototypes/multi_board/mb_proto.py:373, prototypes/multi_board/mb_proto.py:449, prototypes/multi_board/mb_proto.py:456, prototypes/multi_board/mb_proto.py:460, prototypes/multi_board/mb_proto.py:816, prototypes/multi_board/mb_proto.py:817, prototypes/people_round/fixture.py:145, prototypes/present_portfolio/app_capture.py:221, prototypes/present_portfolio/app_capture.py:229, prototypes/present_portfolio/app_capture.py:248, prototypes/present_portfolio/app_capture.py:269, prototypes/present_portfolio/app_capture.py:329, prototypes/present_portfolio/app_capture.py:366, prototypes/present_rulers/app_capture.py:215, prototypes/present_rulers/legend_proto.py:86, prototypes/present_views/app_capture.py:140, prototypes/verify_board.py:106, taskboard/app.py:3621, taskboard/app.py:3938, taskboard/app.py:3981, taskboard/app.py:4010, taskboard/app.py:4849, taskboard/app.py:5219, taskboard/app.py:551, taskboard/app.py:568, taskboard/app.py:579, taskboard/app.py:5949, taskboard/app.py:602, taskboard/app.py:614, taskboard/app.py:647, taskboard/boards.py:357, taskboard/inbox.py:1768, taskboard/modals.py:1963, taskboard/modals.py:2560, taskboard/modals.py:3297, taskboard/models.py:1305, taskboard/models.py:766
- `LensBoard.save_atomic`: taskboard/boards.py:437, taskboard/inbox.py:1368, taskboard/inbox.py:1465, taskboard/inbox.py:1525, taskboard/inbox.py:1685, taskboard/inbox.py:1732, taskboard/inbox.py:1809
- `Project.from_dict`: taskboard/models.py:1326, taskboard/models.py:1332, taskboard/team_sync.py:221, taskboard/team_sync.py:279, taskboard/team_sync.py:295
- `ProjectModal._save`: prototypes/people_round/proto.py:1059, prototypes/people_round/proto.py:982, taskboard/modals.py:1699, taskboard/modals.py:3233
- `ProjectModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `ProjectPicker.action_edit`: taskboard/modals.py:1817
- `TaskModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/present_rulers/legend_proto.py:95, prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._board_wide_refusal`: taskboard/app.py:3898, taskboard/modals.py:3626
- `TaskboardApp._label_board`: taskboard/app.py:3016, taskboard/app.py:894, taskboard/app.py:923
- `TaskboardApp._run_team_sync`: taskboard/app.py:3620, taskboard/app.py:3648, taskboard/app.py:5207
- `TaskboardApp._select_first`: taskboard/app.py:4184, taskboard/app.py:4211
- `TaskboardApp.action_undo`: taskboard/app.py:2826
- `TaskboardApp.check_action`: prototypes/backlog_round/proto.py:735, prototypes/capture_round/proto.py:1479, prototypes/edit_modal/proto.py:445, prototypes/kanban_priority/proto.py:184, prototypes/milestone_marks/proto.py:1010, prototypes/multi_board/mb_proto.py:1007, prototypes/people_round/proto.py:1010, prototypes/people_round/proto.py:1121, prototypes/people_round/proto.py:692, prototypes/people_round/proto.py:948
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:1429, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, prototypes/people_round/proto.py:1068, taskboard/app.py:110, taskboard/app.py:1383, taskboard/app.py:1401, taskboard/app.py:2420, taskboard/app.py:2474, taskboard/app.py:2672, taskboard/app.py:2726, taskboard/app.py:3472, taskboard/app.py:3622, taskboard/app.py:3649, taskboard/app.py:3734, taskboard/app.py:3939, taskboard/app.py:4179, taskboard/app.py:4185, taskboard/app.py:4191, taskboard/app.py:4206, taskboard/app.py:4212, taskboard/app.py:4218, taskboard/app.py:4644, taskboard/app.py:4850, taskboard/app.py:5223, taskboard/app.py:5250, taskboard/app.py:5329, taskboard/app.py:5348, taskboard/app.py:5477, taskboard/app.py:5491, taskboard/app.py:5537, taskboard/app.py:5555, taskboard/app.py:5560, taskboard/app.py:5565, taskboard/app.py:5615, taskboard/app.py:5624, taskboard/app.py:5692, taskboard/app.py:5724, taskboard/app.py:5766, taskboard/app.py:5791, taskboard/app.py:5950, taskboard/app.py:6033, taskboard/app.py:6154, taskboard/app.py:895, taskboard/app.py:924, taskboard/modals.py:1964, taskboard/modals.py:1980, taskboard/modals.py:3298
- `TaskboardApp.switch_board`: prototypes/backlog_round/proto.py:191, prototypes/multi_board/mb_proto.py:349, prototypes/multi_board/mb_proto.py:364, prototypes/multi_board/mb_proto.py:625, prototypes/multi_board/mb_proto.py:639, prototypes/multi_board/mb_proto.py:751, prototypes/people_round/proto.py:304, taskboard/app.py:851, taskboard/app.py:879
- `_all_head_row`: taskboard/views.py:8340
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:9569, taskboard/views.py:9757
- `_gantt_group_label`: prototypes/milestone_row/proto.py:352
- `board_chip_text`: taskboard/app.py:371, taskboard/modals.py:2426, taskboard/modals.py:2778
- `card_cell`: prototypes/kanban_priority/proto.py:120, prototypes/next_level/proto.py:311, prototypes/next_level/proto.py:487
- `compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `render_marks`: taskboard/app.py:1365

## Graph node without mark (no code yet)

- `taskboard/models.py` — `Project`
- `taskboard/app.py` — `TaskboardApp.BOARD_ACTIONS`
- `taskboard/keymap.py` — `KEYMAP`
- `README.md` — `README.key_table`
- `taskboard/lens.py` — `TagRow`
- `taskboard/lens.py` — `LensBoard`
- `taskboard/modals.py` — `TagPicker`
- `taskboard/modals.py` — `TagPicker.BINDINGS`
- `taskboard/app.py` — `MarksManager.BINDINGS`

## Input in graph, not a parameter in code

- `taskboard/lens.py:279` — graph input `sources` not a parameter of `compose`
- `taskboard/lens.py:198` — graph input `sources` not a parameter of `tag_notices`

## Parameter in code, not an input in graph

- `taskboard/lens.py:279` — parameter `srcs: None` not in graph
- `taskboard/lens.py:198` — parameter `srcs: None` not in graph
- `taskboard/views.py:5995` — parameter `lens_mark: bool` not in graph
- `taskboard/views.py:5933` — parameter `lens_mark: bool` not in graph

## Input type mismatch

- `taskboard/views.py:3582` — `origin`: graph `Origin` vs code `object`
- `taskboard/views.py:8034` — `lane`: graph `tuple(Optional[str] bid, str name, str colour, Board board)` vs code `tuple[str | None, str, str, Board]`

## Parameter unannotated in code (cannot compare)

- `taskboard/models.py:1006` — `value` has no annotation (graph: `object`)
- `taskboard/models.py:992` — `entry` has no annotation (graph: `str`)
- `taskboard/models.py:1046` — `text` has no annotation (graph: `str`)
- `taskboard/models.py:1033` — `entry` has no annotation (graph: `str`)
- `taskboard/models.py:1072` — `pairs` has no annotation (graph: `list[tuple[str, int]]`)
- `taskboard/models.py:1125` — `project` has no annotation (graph: `Optional[Project]`)
- `taskboard/models.py:1348` — `item` has no annotation (graph: `object`)
- `taskboard/modals.py:1615` — `tags_in_use` has no annotation (graph: `list[tuple[str, int]]`)
- `taskboard/app.py:6088` — `open_board` has no annotation (graph: `Board`)
- `taskboard/lens.py:161` — `app_or_sources` has no annotation (graph: `object`)
- `taskboard/lens.py:106` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/lens.py:84` — `path` has no annotation (graph: `str`)
- `taskboard/lens.py:279` — `open_board_id` has no annotation (graph: `Optional[str]`)
- `taskboard/lens.py:366` — `lens` has no annotation (graph: `LensBoard`)
- `taskboard/lens.py:366` — `item` has no annotation (graph: `object`)
- `taskboard/views.py:3762` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:3762` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:3762` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:3762` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:3762` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:3762` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:3762` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:3762` — `tick` has no annotation (graph: `int`)
- `taskboard/views.py:6419` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6419` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6419` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6419` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:6419` — `w` has no annotation (graph: `int`)
- `taskboard/views.py:6419` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6419` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:6507` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6507` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6507` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6507` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:6507` — `w` has no annotation (graph: `int`)
- `taskboard/views.py:6507` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6507` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:6507` — `sort` has no annotation (graph: `str`)
- `taskboard/views.py:6507` — `group` has no annotation (graph: `str`)
- `taskboard/views.py:6507` — `collapsed` has no annotation (graph: `bool`)
- `taskboard/views.py:6507` — `focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6204` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6204` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6204` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6204` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:6204` — `w` has no annotation (graph: `int`)
- `taskboard/views.py:6204` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6204` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:6204` — `sort` has no annotation (graph: `str`)
- `taskboard/views.py:6204` — `group` has no annotation (graph: `str`)
- `taskboard/views.py:6204` — `collapsed` has no annotation (graph: `bool`)
- `taskboard/views.py:6204` — `focus` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:5995` — `cards` has no annotation (graph: `list[Task]`)
- `taskboard/views.py:5995` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5995` — `wc` has no annotation (graph: `int`)
- `taskboard/views.py:5995` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:5995` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:5995` — `marks` has no annotation (graph: `dict`)
- `taskboard/views.py:5995` — `tags` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:5933` — `task` has no annotation (graph: `Task`)
- `taskboard/views.py:5933` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5933` — `wc` has no annotation (graph: `int`)
- `taskboard/views.py:5933` — `selected` has no annotation (graph: `bool`)
- `taskboard/views.py:5933` — `today` has no annotation (graph: `date`)
- `taskboard/views.py:5933` — `marks` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:5933` — `tag` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:2780` — `directory` has no annotation (graph: `Directory`)

## Output type mismatch

- `taskboard/models.py:1046` — graph `tuple[tuple[str, ...], Optional[str]]` vs code `tuple[tuple[str, ...], str | None]`
- `taskboard/modals.py:1615` — constructor node: graph `None` vs class `ProjectModal`
- `taskboard/lens.py:211` — graph `tuple(str text, str colour)` vs code `tuple[str, str]`
- `taskboard/app.py:2862` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/app.py:2962` — graph `bool |` vs code `bool | None`
- `taskboard/views.py:8034` — graph `list[tuple]` vs code `list[tuple[str | None, str, str, Board]]`
- `taskboard/views.py:2780` — graph `None` vs code `Text`

## Return unannotated in code (cannot compare)

- `taskboard/lens.py:84` — graph `Board`, no return annotation
- `taskboard/views.py:3762` — graph `tuple[list[str], set[str], list, GanttAxis]`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 4 replaced by a later graph: `KEYMAP`, `TaskboardApp.action_project_move`, `TaskboardApp.action_add_project`, `TaskboardApp.action_undo`

## Info: graph names the bare container only (loose match)

- `taskboard/views.py:423` — `marks`: graph `Optional[dict]` vs code `dict[str, tuple[int, int]] | None`
