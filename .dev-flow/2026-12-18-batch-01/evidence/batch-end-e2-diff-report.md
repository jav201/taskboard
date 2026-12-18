# Code-Wire extractor report

- Marks found: 137
- Graph nodes parsed: 149
- Real calls between marked nodes: 329
- Findings: 122 (113 drift, 9 info)
- Ambiguous call resolutions (a name matched several defs): 1086
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 12 |
| Input in graph, not a parameter in code | 4 |
| Parameter in code, not an input in graph | 21 |
| Input type mismatch | 9 |
| Parameter unannotated in code (cannot compare) | 47 |
| Default value mismatch | 5 |
| Output type mismatch | 13 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 8 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `Board._to_dict` | `normalise_stages` | taskboard/models.py:1580 |
| `Board._to_dict` | `strip_controls` | taskboard/models.py:1002, taskboard/models.py:1021, taskboard/models.py:1183 |
| `PlanArea._on_paste` | `clean_paste` | taskboard/plan_view.py:764 |
| `PlanArea.edit` | `TaskboardApp.notify` | taskboard/plan_view.py:754 |
| `PlanView._paint` | `StatusLine.show` | taskboard/plan_view.py:941 |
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
| `PlanView._preview` | `StatusLine.show` | taskboard/plan_view.py:941 |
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
| `PlanView._preview` | `read_plan` | taskboard/plan_view.py:153 |
| `PlanView._preview` | `readback_text` | taskboard/plan_view.py:1004 |
| `PlanView._preview` | `ruler_texts` | taskboard/plan_view.py:985 |
| `PlanView._preview` | `schedule` | taskboard/plan_view.py:155 |
| `PlanView._preview` | `size_of` | taskboard/plan_view.py:154 |
| `PlanView._preview` | `slot_rows` | taskboard/plan_view.py:1005 |
| `PlanView._preview` | `verdict_rows` | taskboard/plan_view.py:1008 |
| `PlanView._preview` | `wait_rows` | taskboard/plan_view.py:1009 |
| `PlanView._preview` | `where_rows` | taskboard/plan_view.py:1011 |
| `PlanView.action_keep` | `TaskboardApp.keep_plan` | taskboard/plan_view.py:1082 |
| `PlanView.action_keep` | `TaskboardApp.notify` | taskboard/plan_view.py:1069 |
| `PlanView.action_keep` | `plan_records` | taskboard/plan_view.py:1081 |
| `PlanView.action_keep` | `read_plan` | taskboard/plan_view.py:153 |
| `PlanView.action_keep` | `schedule` | taskboard/plan_view.py:155 |
| `PlanView.action_keep` | `size_of` | taskboard/plan_view.py:154 |
| `PlanView.action_size` | `with_size` | taskboard/plan_view.py:1109 |
| `PlanView.action_solo` | `with_solo` | taskboard/plan_view.py:1115, taskboard/plan_view.py:1116 |
| `PlanView.on_date_change` | `PlanView._preview` | taskboard/plan_view.py:949 |
| `PlanView.on_date_change` | `busy_solo` | taskboard/plan_view.py:948 |
| `PlanView.on_mount` | `PlanView._preview` | taskboard/plan_view.py:862 |
| `PlanView.on_mount` | `Ribbon.update_clock` | taskboard/plan_view.py:856 |
| `PlanView.on_mount` | `busy_solo` | taskboard/plan_view.py:853 |
| `PlanView.on_mount` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_mount` | `finished_stages` | taskboard/plan_view.py:848 |
| `PlanView.on_mount` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_mount` | `readable_boards` | taskboard/plan_view.py:847 |
| `PlanView.on_resize` | `PlanView._paint` | taskboard/plan_view.py:867 |
| `PlanView.on_resize` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_resize` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_text_area_changed` | `field_height` | taskboard/plan_view.py:878 |
| `PlanView.on_text_area_changed` | `plan_widths` | taskboard/plan_view.py:877 |
| `PlanView.on_text_area_selection_changed` | `PlanView._paint` | taskboard/plan_view.py:912 |
| `Project.from_dict` | `normalise_stages` | taskboard/models.py:1127 |
| `Project.from_dict` | `strip_controls` | taskboard/models.py:1002, taskboard/models.py:1021 |
| `StatusLine._paint` | `format_outcome` | taskboard/ribbon.py:135 |
| `StatusLine.show` | `StatusLine._paint` | taskboard/ribbon.py:147 |
| `TaskboardApp.__init__` | `strip_controls` | taskboard/inbox.py:228, taskboard/inbox.py:231, taskboard/inbox.py:243 |
| `TaskboardApp._board_wide_refusal` | `TaskboardApp.notify` | taskboard/app.py:3436 |
| `TaskboardApp._cascade_toast` | `Tray.unseen` | taskboard/app.py:3643 |
| `TaskboardApp._cascade_toast` | `fit` | taskboard/app.py:5653, taskboard/app.py:5675 |
| `TaskboardApp._cascade_toast` | `format_counter` | taskboard/app.py:3643 |
| `TaskboardApp._cascade_toast` | `outcome_room` | taskboard/app.py:5593 |
| `TaskboardApp._notify_followups` | `TaskboardApp._show_toast` | taskboard/app.py:3572 |
| `TaskboardApp._notify_followups` | `TaskboardApp._tray_read` | taskboard/app.py:3569 |
| `TaskboardApp._notify_followups` | `start_toast_row` | taskboard/app.py:3572 |
| `TaskboardApp._on_project_added` | `TaskboardApp.notify` | taskboard/app.py:7607 |
| `TaskboardApp._on_project_added` | `TaskboardApp.refresh_view` | taskboard/app.py:7606, taskboard/app.py:7610 |
| `TaskboardApp._on_project_added` | `normalise_stages` | taskboard/app.py:7595 |
| `TaskboardApp._open_board` | `Ribbon.update_clock` | taskboard/app.py:4319 |
| `TaskboardApp._open_board` | `TaskboardApp._notify_followups` | taskboard/app.py:3555 |
| `TaskboardApp._open_board` | `TaskboardApp.notify` | taskboard/app.py:3263, taskboard/app.py:4050, taskboard/app.py:4083, taskboard/app.py:4096, taskboard/app.py:4107, taskboard/app.py:4120, taskboard/app.py:4133, taskboard/app.py:4139, taskboard/app.py:4161 |
| `TaskboardApp._open_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3522 |
| `TaskboardApp._open_board` | `TaskboardApp.say_outcome` | taskboard/app.py:4068 |
| `TaskboardApp._open_board` | `parse_iso` | taskboard/models.py:2302, taskboard/models.py:2307, taskboard/models.py:2357, taskboard/models.py:826, taskboard/views.py:10241, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp._open_board` | `read_plan` | taskboard/plan_view.py:153 |
| `TaskboardApp._open_board` | `schedule` | taskboard/plan_view.py:155 |
| `TaskboardApp._open_board` | `size_of` | taskboard/plan_view.py:154 |
| `TaskboardApp._open_board` | `strip_controls` | taskboard/boards.py:187, taskboard/models.py:549, taskboard/models.py:552 |
| `TaskboardApp._outcome` | `TaskboardApp.say_outcome` | taskboard/app.py:5541 |
| `TaskboardApp._repaint_counter` | `Counter._paint` | taskboard/app.py:3636 |
| `TaskboardApp._repaint_counter` | `PlanView._paint` | taskboard/app.py:3636 |
| `TaskboardApp._repaint_counter` | `StatusLine._paint` | taskboard/app.py:3636 |
| `TaskboardApp._show_toast` | `NoticeLine.expire` | taskboard/app.py:3615 |
| `TaskboardApp._show_toast` | `NoticeLine.show_row` | taskboard/app.py:3627 |
| `TaskboardApp._show_toast` | `toast_room` | taskboard/app.py:3619 |
| `TaskboardApp._tick` | `PlanView.on_date_change` | taskboard/app.py:4308 |
| `TaskboardApp._tick` | `Ribbon.update_clock` | taskboard/app.py:4287, taskboard/app.py:4293 |
| `TaskboardApp._tick` | `TaskboardApp.__init__` | prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699 |
| `TaskboardApp._tick` | `TaskboardApp._tray_read` | taskboard/app.py:4310 |
| `TaskboardApp._tick` | `TaskboardApp.refresh_view` | prototypes/multi_board/app_capture.py:80, taskboard/app.py:4311 |
| `TaskboardApp._tick` | `app_bindings` | prototypes/multi_board/mb_proto.py:1045 |
| `TaskboardApp._tick` | `parse_iso` | prototypes/html_report/variant_a/build.py:182, prototypes/html_report/variant_a/build.py:201, taskboard/models.py:934, taskboard/views.py:1023, taskboard/views.py:1024, taskboard/views.py:1026, taskboard/views.py:1028, taskboard/views.py:1035, taskboard/views.py:1937, taskboard/views.py:1938, taskboard/views.py:1974 |
| `TaskboardApp._tick` | `read_plan` | taskboard/plan_view.py:153 |
| `TaskboardApp._tick` | `render_swimlanes` | .fast-dev-flow/probes/_probe_identity.py:69 |
| `TaskboardApp._tick` | `schedule` | taskboard/plan_view.py:155 |
| `TaskboardApp._tick` | `size_of` | taskboard/plan_view.py:154 |
| `TaskboardApp._tray_jump` | `TaskboardApp.action_view` | taskboard/app.py:3880 |
| `TaskboardApp._tray_jump` | `TaskboardApp.jump_to` | taskboard/app.py:3867 |
| `TaskboardApp._tray_jump` | `TaskboardApp.notify` | taskboard/app.py:3844 |
| `TaskboardApp._tray_jump` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:3884 |
| `TaskboardApp._tray_jump` | `TaskboardApp.switch_board` | taskboard/app.py:3859 |
| `TaskboardApp._tray_jump` | `parse_iso` | taskboard/entries.py:117, taskboard/views.py:10241, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp._tray_jump` | `project_stages` | taskboard/app.py:3875 |
| `TaskboardApp._tray_jump` | `strip_controls` | taskboard/boards.py:187, taskboard/entries.py:105 |
| `TaskboardApp._tray_read` | `TaskboardApp._repaint_counter` | taskboard/app.py:3650 |
| `TaskboardApp._tray_read` | `live_groups` | taskboard/app.py:3724, taskboard/app.py:3732 |
| `TaskboardApp._tray_read` | `notice_lanes` | taskboard/app.py:3721 |
| `TaskboardApp.action_add_project` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:7486 |
| `TaskboardApp.action_add_project` | `project_stages` | taskboard/modals.py:1680 |
| `TaskboardApp.action_add_project` | `read_plan` | taskboard/plan_view.py:153 |
| `TaskboardApp.action_add_project` | `schedule` | taskboard/plan_view.py:155 |
| `TaskboardApp.action_add_project` | `size_of` | taskboard/plan_view.py:154 |
| `TaskboardApp.action_add_project` | `strip_controls` | taskboard/models.py:1002, taskboard/models.py:1021 |
| `TaskboardApp.action_cursor` | `TaskboardApp.refresh_view` | taskboard/app.py:4844, taskboard/app.py:4851, taskboard/app.py:4857, taskboard/app.py:4863 |
| `TaskboardApp.action_cursor` | `parse_iso` | taskboard/models.py:934, taskboard/views.py:1023, taskboard/views.py:1024, taskboard/views.py:10241, taskboard/views.py:1026, taskboard/views.py:1028, taskboard/views.py:1035, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp.action_details` | `Project.from_dict` | taskboard/lens.py:58, taskboard/lens.py:64 |
| `TaskboardApp.action_details` | `TaskboardApp._open_board` | taskboard/app.py:1114 |
| `TaskboardApp.action_details` | `TaskboardApp._tray_jump` | taskboard/app.py:7150 |
| `TaskboardApp.action_details` | `TaskboardApp.jump_to` | taskboard/app.py:1116 |
| `TaskboardApp.action_details` | `TaskboardApp.notify` | taskboard/app.py:6573, taskboard/app.py:6582, taskboard/app.py:6586, taskboard/app.py:7167, taskboard/app.py:7173 |
| `TaskboardApp.action_details` | `TaskboardApp.refresh_view` | taskboard/app.py:6484, taskboard/app.py:6492, taskboard/app.py:6533, taskboard/app.py:6593 |
| `TaskboardApp.action_details` | `TaskboardApp.switch_board` | taskboard/app.py:1112 |
| `TaskboardApp.action_details` | `read_date_word` | taskboard/app.py:6571 |
| `TaskboardApp.action_details` | `read_plan` | taskboard/plan_view.py:153 |
| `TaskboardApp.action_details` | `refusal_notice` | taskboard/app.py:6573 |
| `TaskboardApp.action_details` | `schedule` | taskboard/plan_view.py:155 |
| `TaskboardApp.action_details` | `size_of` | taskboard/plan_view.py:154 |
| `TaskboardApp.action_details` | `strip_controls` | taskboard/models.py:549, taskboard/models.py:552 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:6277, taskboard/app.py:6876, taskboard/app.py:6882 |
| `TaskboardApp.action_focus_exit` | `parse_iso` | taskboard/views.py:10241, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp.action_focus_exit` | `strip_controls` | taskboard/boards.py:187 |
| `TaskboardApp.action_plan` | `PlanView.__init__` | taskboard/app.py:7586 |
| `TaskboardApp.action_plan` | `TaskboardApp._board_wide_refusal` | taskboard/app.py:7568 |
| `TaskboardApp.action_plan` | `TaskboardApp.notify` | taskboard/app.py:7572 |
| `TaskboardApp.action_plan` | `_plain_line` | taskboard/app.py:7583 |
| `TaskboardApp.action_plan` | `project_stages` | taskboard/app.py:7582 |
| `TaskboardApp.action_quit` | `TaskboardApp.notify` | taskboard/app.py:3474 |
| `TaskboardApp.action_quit` | `TaskboardApp.waiting_drafts` | taskboard/app.py:3480 |
| `TaskboardApp.action_quit` | `quit_question` | taskboard/app.py:3482 |
| `TaskboardApp.action_quit` | `strip_controls` | taskboard/app.py:3457 |
| `TaskboardApp.action_tray` | `TaskboardApp._repaint_counter` | taskboard/app.py:3777 |
| `TaskboardApp.action_tray` | `TaskboardApp._tray_read` | taskboard/app.py:3771 |
| `TaskboardApp.action_tray` | `Tray.mark_seen` | taskboard/app.py:3772 |
| `TaskboardApp.action_undo` | `TaskboardApp._outcome` | taskboard/app.py:5870, taskboard/app.py:5921, taskboard/app.py:6048, taskboard/app.py:6085 |
| `TaskboardApp.action_undo` | `TaskboardApp.notify` | taskboard/app.py:5843, taskboard/app.py:6081, taskboard/app.py:6120 |
| `TaskboardApp.action_undo` | `TaskboardApp.refresh_view` | taskboard/app.py:5837 |
| `TaskboardApp.action_undo` | `TaskboardApp.say_outcome` | taskboard/app.py:5942, taskboard/app.py:5965, taskboard/app.py:6011, taskboard/app.py:6117 |
| `TaskboardApp.action_undo` | `_plain_line` | taskboard/app.py:6051 |
| `TaskboardApp.action_undo` | `parse_iso` | taskboard/entries.py:117 |
| `TaskboardApp.action_undo` | `project_stages` | taskboard/app.py:5890 |
| `TaskboardApp.action_undo` | `strip_controls` | taskboard/entries.py:105 |
| `TaskboardApp.action_view` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:6270 |
| `TaskboardApp.action_view` | `parse_iso` | taskboard/views.py:10241, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp.action_view` | `strip_controls` | taskboard/boards.py:187 |
| `TaskboardApp.jump_to` | `TaskboardApp.notify` | taskboard/app.py:5365, taskboard/app.py:5379 |
| `TaskboardApp.jump_to` | `TaskboardApp.refresh_view` | taskboard/app.py:5375 |
| `TaskboardApp.keep_plan` | `TaskboardApp._outcome` | taskboard/app.py:7561 |
| `TaskboardApp.keep_plan` | `TaskboardApp.action_view` | taskboard/app.py:7546 |
| `TaskboardApp.keep_plan` | `TaskboardApp.notify` | taskboard/app.py:7513, taskboard/app.py:7534 |
| `TaskboardApp.keep_plan` | `TaskboardApp.refresh_view` | taskboard/app.py:7549 |
| `TaskboardApp.keep_plan` | `_plain_line` | taskboard/app.py:7513, taskboard/app.py:7552, taskboard/app.py:7559 |
| `TaskboardApp.keep_plan` | `parse_iso` | taskboard/app.py:7550, taskboard/app.py:7558 |
| `TaskboardApp.keep_plan` | `project_stages` | taskboard/app.py:7510 |
| `TaskboardApp.notify` | `TaskboardApp._repaint_counter` | taskboard/app.py:3650 |
| `TaskboardApp.notify` | `TaskboardApp._show_toast` | taskboard/app.py:3591 |
| `TaskboardApp.notify` | `Tray.record` | taskboard/app.py:3589 |
| `TaskboardApp.notify` | `kept_text` | taskboard/app.py:3587 |
| `TaskboardApp.notify` | `source_of` | taskboard/app.py:3586 |
| `TaskboardApp.notify` | `strip_controls` | taskboard/boards.py:187 |
| `TaskboardApp.notify` | `toast_row` | taskboard/app.py:3591 |
| `TaskboardApp.refresh_view` | `TaskboardApp._tray_read` | taskboard/app.py:6207 |
| `TaskboardApp.refresh_view` | `TrayPanel.render` | taskboard/views.py:5914 |
| `TaskboardApp.refresh_view` | `_gantt_field` | taskboard/views.py:3863, taskboard/views.py:4430 |
| `TaskboardApp.refresh_view` | `_kanban_matrix` | taskboard/views.py:7768 |
| `TaskboardApp.refresh_view` | `_plain_line` | taskboard/views.py:4177, taskboard/views.py:4185, taskboard/views.py:4444, taskboard/views.py:4863, taskboard/views.py:4900, taskboard/views.py:4982, taskboard/views.py:5074, taskboard/views.py:5075, taskboard/views.py:5078, taskboard/views.py:5143 |
| `TaskboardApp.refresh_view` | `_stage_cells` | taskboard/views.py:4534 |
| `TaskboardApp.refresh_view` | `add_workdays` | taskboard/models.py:2925, taskboard/models.py:2926, taskboard/strip.py:442 |
| `TaskboardApp.refresh_view` | `first_workday_after` | taskboard/models.py:2874, taskboard/models.py:2877 |
| `TaskboardApp.refresh_view` | `fit` | prototypes/present_portfolio/portfolio_proto.py:224, prototypes/present_portfolio/portfolio_proto.py:229, prototypes/present_portfolio/portfolio_proto.py:338, prototypes/present_portfolio/portfolio_proto.py:359, prototypes/present_portfolio/portfolio_proto.py:363, prototypes/present_portfolio/portfolio_proto.py:365, taskboard/views.py:2721, taskboard/views.py:2945, taskboard/views.py:307, taskboard/views.py:3101, taskboard/views.py:3630, taskboard/views.py:3632, taskboard/views.py:3673, taskboard/views.py:3734, taskboard/views.py:3906, taskboard/views.py:3910, taskboard/views.py:4002, taskboard/views.py:4078, taskboard/views.py:4177, taskboard/views.py:4185, taskboard/views.py:4197, taskboard/views.py:4296, taskboard/views.py:4300, taskboard/views.py:4444, taskboard/views.py:4487, taskboard/views.py:4513, taskboard/views.py:4639, taskboard/views.py:464, taskboard/views.py:4641, taskboard/views.py:4645, taskboard/views.py:4682, taskboard/views.py:4689, taskboard/views.py:4757, taskboard/views.py:4763, taskboard/views.py:4773, taskboard/views.py:4774, taskboard/views.py:4907, taskboard/views.py:5002, taskboard/views.py:5004, taskboard/views.py:5011, taskboard/views.py:5038, taskboard/views.py:5078, taskboard/views.py:5128, taskboard/views.py:5401, taskboard/views.py:5405, taskboard/views.py:5411, taskboard/views.py:5420, taskboard/views.py:5423, taskboard/views.py:5425, taskboard/views.py:5428, taskboard/views.py:5430, taskboard/views.py:5435, taskboard/views.py:5447, taskboard/views.py:5521, taskboard/views.py:5558, taskboard/views.py:5563, taskboard/views.py:5619, taskboard/views.py:5693, taskboard/views.py:5722, taskboard/views.py:5732, taskboard/views.py:5735, taskboard/views.py:5799, taskboard/views.py:5989, taskboard/views.py:6032, taskboard/views.py:6047, taskboard/views.py:6055, taskboard/views.py:6294, taskboard/views.py:6312, taskboard/views.py:6325, taskboard/views.py:6327, taskboard/views.py:6331, taskboard/views.py:6349, taskboard/views.py:6360, taskboard/views.py:6361, taskboard/views.py:6364, taskboard/views.py:6378, taskboard/views.py:6389, taskboard/views.py:6399, taskboard/views.py:6401, taskboard/views.py:6509, taskboard/views.py:6516, taskboard/views.py:6557, taskboard/views.py:6567, taskboard/views.py:6570, taskboard/views.py:6612, taskboard/views.py:6619, taskboard/views.py:6648, taskboard/views.py:6653, taskboard/views.py:6717, taskboard/views.py:6721, taskboard/views.py:6722, taskboard/views.py:7032, taskboard/views.py:7102, taskboard/views.py:7103, taskboard/views.py:7106, taskboard/views.py:7170, taskboard/views.py:7198, taskboard/views.py:726, taskboard/views.py:7326, taskboard/views.py:7327, taskboard/views.py:7331, taskboard/views.py:7332, taskboard/views.py:7334, taskboard/views.py:7368, taskboard/views.py:7375, taskboard/views.py:7401, taskboard/views.py:743, taskboard/views.py:7514, taskboard/views.py:7737, taskboard/views.py:7741, taskboard/views.py:7744, taskboard/views.py:9146, taskboard/views.py:9210, taskboard/views.py:9225, taskboard/views.py:9244, taskboard/views.py:9278 |
| `TaskboardApp.refresh_view` | `fold` | taskboard/entries.py:221, taskboard/entries.py:235, taskboard/entries.py:240 |
| `TaskboardApp.refresh_view` | `gantt_axis` | prototypes/present_portfolio/portfolio_proto.py:84, taskboard/views.py:3852, taskboard/views.py:4413, taskboard/views.py:8678 |
| `TaskboardApp.refresh_view` | `gantt_day_row` | prototypes/present_portfolio/portfolio_proto.py:223, taskboard/views.py:3903, taskboard/views.py:5127, taskboard/views.py:9209 |
| `TaskboardApp.refresh_view` | `gantt_month_row` | prototypes/present_portfolio/portfolio_proto.py:222, taskboard/views.py:3902, taskboard/views.py:5126, taskboard/views.py:9208 |
| `TaskboardApp.refresh_view` | `last_workday_on_or_before` | taskboard/models.py:2827, taskboard/models.py:2828, taskboard/models.py:2986, taskboard/models.py:2987, taskboard/views.py:3215, taskboard/views.py:3216 |
| `TaskboardApp.refresh_view` | `parse_iso` | prototypes/present_portfolio/portfolio_proto.py:213, prototypes/present_portfolio/portfolio_proto.py:78, prototypes/present_portfolio/portfolio_proto.py:79, prototypes/present_portfolio/portfolio_proto.py:80, taskboard/entries.py:117, taskboard/entries.py:188, taskboard/entries.py:343, taskboard/entries.py:344, taskboard/entries.py:348, taskboard/models.py:2515, taskboard/models.py:2584, taskboard/models.py:2982, taskboard/models.py:798, taskboard/models.py:934, taskboard/strip.py:168, taskboard/strip.py:169, taskboard/views.py:1023, taskboard/views.py:1024, taskboard/views.py:10241, taskboard/views.py:1026, taskboard/views.py:1028, taskboard/views.py:1035, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:2694, taskboard/views.py:2695, taskboard/views.py:2697, taskboard/views.py:2712, taskboard/views.py:2776, taskboard/views.py:2896, taskboard/views.py:2931, taskboard/views.py:2969, taskboard/views.py:3115, taskboard/views.py:3168, taskboard/views.py:3258, taskboard/views.py:3296, taskboard/views.py:3437, taskboard/views.py:3885, taskboard/views.py:3890, taskboard/views.py:3931, taskboard/views.py:3967, taskboard/views.py:3972, taskboard/views.py:410, taskboard/views.py:4205, taskboard/views.py:4206, taskboard/views.py:4222, taskboard/views.py:4282, taskboard/views.py:4297, taskboard/views.py:4381, taskboard/views.py:4382, taskboard/views.py:4398, taskboard/views.py:4402, taskboard/views.py:4405, taskboard/views.py:4416, taskboard/views.py:4573, taskboard/views.py:4585, taskboard/views.py:4596, taskboard/views.py:4609, taskboard/views.py:4611, taskboard/views.py:4614, taskboard/views.py:4728, taskboard/views.py:4735, taskboard/views.py:4751, taskboard/views.py:4765, taskboard/views.py:4776, taskboard/views.py:4777, taskboard/views.py:4834, taskboard/views.py:4842, taskboard/views.py:4845, taskboard/views.py:4853, taskboard/views.py:4910, taskboard/views.py:4919, taskboard/views.py:4921, taskboard/views.py:4926, taskboard/views.py:4953, taskboard/views.py:4954, taskboard/views.py:4963, taskboard/views.py:4996, taskboard/views.py:4997, taskboard/views.py:5037, taskboard/views.py:558, taskboard/views.py:595, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:667, taskboard/views.py:7206, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7296, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637, taskboard/views.py:8671, taskboard/views.py:8672, taskboard/views.py:8673, taskboard/views.py:9170, taskboard/views.py:9205, taskboard/views.py:9222, taskboard/views.py:9236 |
| `TaskboardApp.refresh_view` | `project_stages` | taskboard/app.py:7010, taskboard/entries.py:200, taskboard/entries.py:339, taskboard/entries.py:353, taskboard/models.py:1302, taskboard/views.py:4204, taskboard/views.py:4220, taskboard/views.py:4244 |
| `TaskboardApp.refresh_view` | `read_date_word` | taskboard/entries.py:250, taskboard/strip.py:215, taskboard/strip.py:295 |
| `TaskboardApp.refresh_view` | `read_plan` | taskboard/plan_view.py:153 |
| `TaskboardApp.refresh_view` | `refusal_notice` | taskboard/strip.py:183 |
| `TaskboardApp.refresh_view` | `render_swimlanes` | taskboard/views.py:10159, taskboard/views.py:10174 (ref) |
| `TaskboardApp.refresh_view` | `schedule` | taskboard/plan_view.py:155 |
| `TaskboardApp.refresh_view` | `size_of` | taskboard/plan_view.py:154 |
| `TaskboardApp.refresh_view` | `strip_controls` | taskboard/boards.py:187, taskboard/entries.py:105, taskboard/models.py:1183, taskboard/models.py:549, taskboard/models.py:552, taskboard/strip.py:116 |
| `TaskboardApp.refresh_view` | `workdays_between` | taskboard/models.py:2874, taskboard/models.py:2878, taskboard/models.py:2913, taskboard/models.py:2915, taskboard/models.py:2932, taskboard/models.py:2986, taskboard/views.py:3215 |
| `TaskboardApp.say_outcome` | `StatusLine.show` | taskboard/app.py:4329 |
| `TaskboardApp.say_outcome` | `TaskboardApp._repaint_counter` | taskboard/app.py:3650 |
| `TaskboardApp.say_outcome` | `Tray.record` | taskboard/app.py:4332 |
| `TaskboardApp.say_outcome` | `kept_text` | taskboard/app.py:4333 |
| `TaskboardApp.say_outcome` | `strip_controls` | taskboard/boards.py:187 |
| `TaskboardApp.switch_board` | `StatusLine.show` | taskboard/app.py:3984 |
| `TaskboardApp.switch_board` | `TaskboardApp._open_board` | taskboard/app.py:3931, taskboard/app.py:3971 |
| `TaskboardApp.switch_board` | `TaskboardApp._tray_read` | taskboard/app.py:3990 |
| `TaskboardApp.switch_board` | `TaskboardApp.notify` | taskboard/app.py:3936, taskboard/app.py:3994 |
| `TaskboardApp.switch_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3382, taskboard/app.py:3979 |
| `TaskboardApp.switch_board` | `parse_iso` | taskboard/views.py:10241, taskboard/views.py:10621, taskboard/views.py:10622, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:2552, taskboard/views.py:2594, taskboard/views.py:2617, taskboard/views.py:2657, taskboard/views.py:558, taskboard/views.py:613, taskboard/views.py:614, taskboard/views.py:631, taskboard/views.py:7220, taskboard/views.py:7222, taskboard/views.py:7223, taskboard/views.py:7626, taskboard/views.py:7627, taskboard/views.py:7636, taskboard/views.py:7637 |
| `TaskboardApp.switch_board` | `strip_controls` | taskboard/boards.py:187 |
| `TrayPanel.render` | `panel_lines` | taskboard/tray.py:514 |
| `_kanban_matrix` | `fit` | taskboard/views.py:307, taskboard/views.py:6717, taskboard/views.py:6721, taskboard/views.py:6722, taskboard/views.py:726, taskboard/views.py:743, taskboard/views.py:7565, taskboard/views.py:7567, taskboard/views.py:7577, taskboard/views.py:7584, taskboard/views.py:7593, taskboard/views.py:7595, taskboard/views.py:7602, taskboard/views.py:7612 |
| `_layout` | `add_workdays` | taskboard/plan.py:435, taskboard/plan.py:443 |
| `_layout` | `first_workday_after` | taskboard/plan.py:433, taskboard/plan.py:442 |
| `_layout` | `workdays_between` | taskboard/plan.py:446 |
| `_plain_line` | `strip_controls` | taskboard/views.py:4168 |
| `_stage_cells` | `parse_iso` | taskboard/views.py:4313, taskboard/views.py:4323 |
| `apply_project_stages` | `normalise_stages` | taskboard/models.py:1319, taskboard/models.py:1325 |
| `apply_project_stages` | `strip_controls` | taskboard/models.py:1183 |
| `board_chip_text` | `fit` | taskboard/views.py:760 |
| `board_rows` | `_plain_line` | taskboard/views.py:4185 |
| `board_rows` | `fit` | taskboard/plan_view.py:706, taskboard/views.py:4185 |
| `board_rows` | `gantt_field_text` | taskboard/plan_view.py:708 |
| `board_rows` | `parse_iso` | taskboard/plan_view.py:691 |
| `board_rows` | `project_stages` | taskboard/plan_view.py:683 |
| `board_rows` | `rule_text` | taskboard/plan_view.py:712 |
| `board_rows` | `stage_cells` | taskboard/plan_view.py:695 |
| `busy_solo` | `parse_iso` | taskboard/plan.py:372 |
| `busy_solo` | `project_stages` | taskboard/plan.py:369 |
| `clean_paste` | `strip_controls` | taskboard/plan_view.py:128 |
| `cue_rows` | `_plain_line` | taskboard/views.py:4185 |
| `cue_rows` | `fit` | taskboard/plan_view.py:723, taskboard/views.py:4185 |
| `cue_rows` | `rule_text` | taskboard/plan_view.py:721 |
| `finished_stages` | `parse_iso` | taskboard/plan.py:307, taskboard/plan.py:310 |
| `finished_stages` | `project_stages` | taskboard/plan.py:304 |
| `finished_stages` | `words` | taskboard/plan.py:316 |
| `first_workday_after` | `add_workdays` | taskboard/dates.py:198 |
| `foot_rows` | `_plain_line` | taskboard/views.py:4185 |
| `foot_rows` | `fit` | taskboard/views.py:4185 |
| `format_outcome` | `strip_controls` | taskboard/ribbon.py:43 |
| `gantt_ruler_texts` | `gantt_day_row` | taskboard/views.py:3617 |
| `gantt_ruler_texts` | `gantt_month_row` | taskboard/views.py:3616 |
| `header_text` | `_plain_line` | taskboard/views.py:4185 |
| `header_text` | `board_chip_text` | taskboard/plan_view.py:289 |
| `header_text` | `fit` | taskboard/views.py:4185 |
| `header_text` | `workdays_between` | taskboard/plan_view.py:243 |
| `kept_text` | `one_line` | taskboard/tray.py:125 |
| `line_row` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472 |
| `line_row` | `add_workdays` | taskboard/plan_view.py:232 |
| `line_row` | `fit` | taskboard/plan_view.py:425, taskboard/plan_view.py:432, taskboard/plan_view.py:448, taskboard/plan_view.py:454, taskboard/plan_view.py:456 |
| `line_row` | `gantt_field_text` | taskboard/plan_view.py:460 |
| `line_row` | `stage_cells` | taskboard/plan_view.py:430 |
| `live_groups` | `parse_iso` | taskboard/entries.py:117, taskboard/entries.py:188 |
| `live_groups` | `project_stages` | taskboard/tray.py:174 |
| `live_groups` | `strip_controls` | taskboard/entries.py:105, taskboard/tray.py:158 |
| `normalise_stage_entry` | `parse_iso` | taskboard/models.py:1212 |
| `normalise_stage_entry` | `strip_controls` | taskboard/models.py:1183, taskboard/models.py:1195, taskboard/models.py:1212 |
| `normalise_stages` | `normalise_stage_entry` | taskboard/models.py:1255 |
| `notice_lanes` | `read_board_quiet` | taskboard/app.py:1084 |
| `one_line` | `strip_controls` | taskboard/tray.py:110 |
| `plan_axis` | `gantt_axis` | taskboard/plan_view.py:277 |
| `plan_records` | `normalise_stage_entry` | taskboard/plan.py:547 |
| `project_row` | `_plain_line` | taskboard/views.py:4185 |
| `project_row` | `fit` | taskboard/plan_view.py:388, taskboard/plan_view.py:389, taskboard/views.py:4185 |
| `project_row` | `gantt_field_text` | taskboard/plan_view.py:391 |
| `project_row` | `workdays_between` | taskboard/plan_view.py:243 |
| `project_stages` | `normalise_stages` | taskboard/models.py:1280 |
| `quit_question` | `_plain_line` | taskboard/modals.py:3161 |
| `read_board_quiet` | `Project.from_dict` | taskboard/app.py:1065 |
| `read_board_quiet` | `read_plan` | taskboard/plan_view.py:153 |
| `read_board_quiet` | `schedule` | taskboard/plan_view.py:155 |
| `read_board_quiet` | `size_of` | taskboard/plan_view.py:154 |
| `read_board_quiet` | `strip_controls` | taskboard/models.py:549, taskboard/models.py:552 |
| `read_plan` | `_stage_parts` | taskboard/plan.py:187 |
| `read_plan` | `read_date_word` | taskboard/plan.py:179 |
| `read_plan` | `refusal_notice` | taskboard/plan.py:183 |
| `read_plan` | `strip_controls` | taskboard/plan.py:150 |
| `readable_boards` | `read_board_quiet` | taskboard/plan_view.py:183 |
| `readback_text` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `readback_text` | `fit` | taskboard/views.py:4185 |
| `readback_text` | `workdays_between` | taskboard/plan_view.py:243, taskboard/plan_view.py:594 |
| `render_swimlanes` | `fit` | taskboard/views.py:1198, taskboard/views.py:1214, taskboard/views.py:1233, taskboard/views.py:1569, taskboard/views.py:1570, taskboard/views.py:1834, taskboard/views.py:2019, taskboard/views.py:726, taskboard/views.py:743 |
| `render_swimlanes` | `last_workday_on_or_before` | taskboard/models.py:2827, taskboard/models.py:2828 |
| `render_swimlanes` | `parse_iso` | taskboard/models.py:934, taskboard/views.py:1023, taskboard/views.py:1024, taskboard/views.py:1026, taskboard/views.py:1028, taskboard/views.py:1035, taskboard/views.py:1088, taskboard/views.py:1103, taskboard/views.py:1104, taskboard/views.py:1105, taskboard/views.py:1112, taskboard/views.py:1113, taskboard/views.py:1117, taskboard/views.py:1118, taskboard/views.py:1119, taskboard/views.py:1151, taskboard/views.py:1256, taskboard/views.py:1297, taskboard/views.py:1407, taskboard/views.py:1408, taskboard/views.py:1409, taskboard/views.py:1430, taskboard/views.py:1657, taskboard/views.py:1673, taskboard/views.py:1682, taskboard/views.py:1697, taskboard/views.py:1776, taskboard/views.py:1877, taskboard/views.py:1878, taskboard/views.py:1879, taskboard/views.py:1937, taskboard/views.py:1938, taskboard/views.py:1974, taskboard/views.py:2776, taskboard/views.py:558 |
| `rule_text` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472 |
| `ruler_texts` | `fit` | taskboard/plan_view.py:358 |
| `ruler_texts` | `gantt_ruler_texts` | taskboard/plan_view.py:357 |
| `schedule` | `_layout` | taskboard/plan.py:492, taskboard/plan.py:496, taskboard/plan.py:501, taskboard/plan.py:511 |
| `schedule` | `add_workdays` | taskboard/plan.py:498, taskboard/plan.py:513 |
| `schedule` | `first_workday_after` | taskboard/plan.py:415, taskboard/plan.py:491 |
| `schedule` | `last_workday_on_or_before` | taskboard/plan.py:416, taskboard/plan.py:495 |
| `schedule` | `workdays_between` | taskboard/plan.py:497, taskboard/plan.py:512 |
| `size_of` | `_median` | taskboard/plan.py:347, taskboard/plan.py:350 |
| `size_of` | `words` | taskboard/plan.py:343 |
| `slot_rows` | `_plain_line` | taskboard/views.py:4185 |
| `slot_rows` | `fit` | taskboard/plan_view.py:666, taskboard/views.py:4185 |
| `slot_rows` | `gantt_field_text` | taskboard/plan_view.py:665 |
| `slot_rows` | `stage_cells` | taskboard/plan_view.py:661 |
| `source_of` | `one_line` | taskboard/tray.py:131 |
| `stage_cells` | `_stage_cells` | taskboard/views.py:4348 |
| `verdict_rows` | `_plain_line` | taskboard/views.py:4185 |
| `verdict_rows` | `fit` | taskboard/views.py:4185 |
| `verdict_rows` | `rule_text` | taskboard/plan_view.py:609 |
| `verdict_rows` | `workdays_between` | taskboard/plan_view.py:243, taskboard/plan_view.py:594 |
| `wait_rows` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `wait_rows` | `add_workdays` | taskboard/plan_view.py:232 |
| `wait_rows` | `fit` | taskboard/views.py:4185 |
| `where_rows` | `_plain_line` | taskboard/plan_view.py:466, taskboard/plan_view.py:472, taskboard/views.py:4185 |
| `where_rows` | `fit` | taskboard/plan_view.py:645, taskboard/plan_view.py:646, taskboard/views.py:4185 |
| `where_rows` | `rule_text` | taskboard/plan_view.py:640 |
| `with_size` | `_stage_parts` | taskboard/plan.py:232, taskboard/plan.py:236 |
| `with_size` | `strip_controls` | taskboard/plan.py:228 |
| `with_solo` | `_stage_parts` | taskboard/plan.py:252 |
| `with_solo` | `strip_controls` | taskboard/plan.py:249 |
| `words` | `fold` | taskboard/plan.py:265, taskboard/suggest.py:108 |

Top-level sites (no marked node above them):

- `Board._to_dict`: taskboard/models.py:1596, taskboard/models.py:1597, taskboard/team_sync.py:157
- `Counter._paint`: taskboard/app.py:1431, taskboard/ribbon.py:221, taskboard/ribbon.py:224, taskboard/ribbon.py:245
- `NoticeLine.expire`: taskboard/tray.py:468, taskboard/tray.py:482
- `PlanArea.edit`: taskboard/app.py:1424, taskboard/app.py:948, taskboard/modals.py:3428
- `PlanView._paint`: taskboard/app.py:1431, taskboard/plan_view.py:916, taskboard/ribbon.py:245
- `PlanView._preview`: taskboard/modals.py:3321
- `PlanView.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `PlanView.on_mount`: prototypes/capture_round/proto.py:1262, prototypes/capture_round/proto.py:1299, prototypes/capture_round/proto.py:1385, prototypes/edit_modal/capture_after.py:42, prototypes/edit_modal/proto.py:430, prototypes/kanban_priority/proto.py:172, prototypes/kanban_variants.py:467, prototypes/milestone_marks/proto.py:554, prototypes/milestone_marks/proto.py:566, prototypes/milestone_marks/proto.py:619, prototypes/milestone_marks/proto.py:633, prototypes/multi_board/mb_proto.py:1000, prototypes/multi_board/mb_proto.py:947, prototypes/people_round/proto.py:1000, prototypes/people_round/proto.py:573, prototypes/people_round/proto.py:686, prototypes/people_round/proto.py:940, taskboard/modals.py:3468
- `PlanView.on_text_area_changed`: prototypes/capture_round/proto.py:1316, prototypes/people_round/proto.py:695, prototypes/people_round/proto.py:882
- `Project.from_dict`: taskboard/models.py:1525, taskboard/models.py:1531, taskboard/team_sync.py:221, taskboard/team_sync.py:279, taskboard/team_sync.py:295
- `ProjectPicker._reload`: taskboard/modals.py:2015, taskboard/modals.py:2107, taskboard/modals.py:2110, taskboard/modals.py:2191, taskboard/modals.py:2201, taskboard/modals.py:2230, taskboard/modals.py:2246
- `Ribbon.update_clock`: taskboard/ribbon.py:69
- `StatusLine._paint`: taskboard/app.py:1431, taskboard/ribbon.py:138, taskboard/ribbon.py:141, taskboard/ribbon.py:152, taskboard/ribbon.py:245
- `StatusRow.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/present_rulers/legend_proto.py:95, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._board_wide_refusal`: taskboard/app.py:4502, taskboard/app.py:5164, taskboard/app.py:5176, taskboard/app.py:5214, taskboard/app.py:5267, taskboard/app.py:6759, taskboard/app.py:6910, taskboard/app.py:6986, taskboard/app.py:7283, taskboard/app.py:7613, taskboard/app.py:7619, taskboard/modals.py:3917
- `TaskboardApp._cascade_toast`: taskboard/app.py:5719
- `TaskboardApp._open_board`: taskboard/app.py:3208, taskboard/app.py:917
- `TaskboardApp._outcome`: taskboard/app.py:5015, taskboard/app.py:5534, taskboard/app.py:5719, taskboard/app.py:6801, taskboard/app.py:6977, taskboard/app.py:7109
- `TaskboardApp._tray_jump`: taskboard/app.py:3812
- `TaskboardApp.action_quit`: taskboard/app.py:988
- `TaskboardApp.action_undo`: taskboard/app.py:2961
- `TaskboardApp.check_action`: prototypes/backlog_round/proto.py:735, prototypes/capture_round/proto.py:1479, prototypes/edit_modal/proto.py:445, prototypes/kanban_priority/proto.py:184, prototypes/milestone_marks/proto.py:1010, prototypes/multi_board/mb_proto.py:1007, prototypes/people_round/proto.py:1010, prototypes/people_round/proto.py:1121, prototypes/people_round/proto.py:692, prototypes/people_round/proto.py:948
- `TaskboardApp.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.jump_to`: prototypes/people_round/proto.py:305, taskboard/modals.py:3909, taskboard/modals.py:3914
- `TaskboardApp.notify`: prototypes/backlog_round/proto.py:681, prototypes/backlog_round/proto.py:696, prototypes/capture_round/proto.py:178, prototypes/capture_round/proto.py:574, prototypes/capture_round/proto.py:820, prototypes/multi_board/mb_proto.py:368, prototypes/multi_board/mb_proto.py:374, prototypes/multi_board/mb_proto.py:642, prototypes/multi_board/mb_proto.py:972, taskboard/app.py:1426, taskboard/app.py:3212, taskboard/app.py:3307, taskboard/app.py:3362, taskboard/app.py:3427, taskboard/app.py:380, taskboard/app.py:3893, taskboard/app.py:3899, taskboard/app.py:3905, taskboard/app.py:3911, taskboard/app.py:4017, taskboard/app.py:4032, taskboard/app.py:4035, taskboard/app.py:4213, taskboard/app.py:4415, taskboard/app.py:4468, taskboard/app.py:4475, taskboard/app.py:4490, taskboard/app.py:4507, taskboard/app.py:4524, taskboard/app.py:4544, taskboard/app.py:4561, taskboard/app.py:4566, taskboard/app.py:4586, taskboard/app.py:4603, taskboard/app.py:4615, taskboard/app.py:4902, taskboard/app.py:4970, taskboard/app.py:5008, taskboard/app.py:5024, taskboard/app.py:5033, taskboard/app.py:5086, taskboard/app.py:5134, taskboard/app.py:5138, taskboard/app.py:5216, taskboard/app.py:5221, taskboard/app.py:5253, taskboard/app.py:5273, taskboard/app.py:5278, taskboard/app.py:5303, taskboard/app.py:5331, taskboard/app.py:5336, taskboard/app.py:5350, taskboard/app.py:5519, taskboard/app.py:5548, taskboard/app.py:5554, taskboard/app.py:5711, taskboard/app.py:5736, taskboard/app.py:5742, taskboard/app.py:5766, taskboard/app.py:651, taskboard/app.py:6601, taskboard/app.py:6613, taskboard/app.py:6721, taskboard/app.py:6727, taskboard/app.py:6765, taskboard/app.py:6770, taskboard/app.py:6775, taskboard/app.py:6780, taskboard/app.py:6787, taskboard/app.py:6796, taskboard/app.py:6965, taskboard/app.py:7102, taskboard/app.py:7287, taskboard/app.py:7304, taskboard/app.py:7376, taskboard/app.py:738, taskboard/app.py:906, taskboard/app.py:934, taskboard/app.py:950, taskboard/app.py:962, taskboard/app.py:976, taskboard/app.py:979, taskboard/modals.py:2105, taskboard/modals.py:2147, taskboard/modals.py:2152, taskboard/modals.py:2169, taskboard/modals.py:2196, taskboard/modals.py:2202, taskboard/modals.py:2211
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, taskboard/app.py:122, taskboard/app.py:138, taskboard/app.py:1518, taskboard/app.py:1536, taskboard/app.py:2555, taskboard/app.py:2609, taskboard/app.py:2807, taskboard/app.py:2861, taskboard/app.py:3286, taskboard/app.py:3360, taskboard/app.py:3389, taskboard/app.py:3413, taskboard/app.py:4037, taskboard/app.py:4185, taskboard/app.py:4211, taskboard/app.py:4543, taskboard/app.py:4878, taskboard/app.py:4884, taskboard/app.py:4890, taskboard/app.py:4946, taskboard/app.py:5007, taskboard/app.py:5014, taskboard/app.py:5069, taskboard/app.py:5093, taskboard/app.py:5157, taskboard/app.py:5228, taskboard/app.py:5240, taskboard/app.py:5518, taskboard/app.py:5525, taskboard/app.py:5710, taskboard/app.py:5717, taskboard/app.py:5765, taskboard/app.py:5785, taskboard/app.py:6351, taskboard/app.py:6378, taskboard/app.py:6457, taskboard/app.py:6476, taskboard/app.py:6605, taskboard/app.py:6619, taskboard/app.py:6634, taskboard/app.py:6640, taskboard/app.py:6650, taskboard/app.py:6656, taskboard/app.py:6665, taskboard/app.py:6683, taskboard/app.py:6688, taskboard/app.py:6693, taskboard/app.py:6709, taskboard/app.py:6732, taskboard/app.py:6741, taskboard/app.py:6750, taskboard/app.py:6799, taskboard/app.py:6816, taskboard/app.py:6854, taskboard/app.py:6906, taskboard/app.py:6964, taskboard/app.py:6976, taskboard/app.py:7101, taskboard/app.py:7108, taskboard/app.py:7141, taskboard/app.py:7273, taskboard/app.py:7303, taskboard/app.py:7329, taskboard/app.py:7380, taskboard/app.py:7384, taskboard/app.py:954, taskboard/app.py:983, taskboard/modals.py:2109, taskboard/modals.py:2229, taskboard/modals.py:2245, taskboard/modals.py:3589
- `TaskboardApp.run_action`: taskboard/app.py:4394
- `TaskboardApp.say_outcome`: taskboard/app.py:4029, taskboard/app.py:4951, taskboard/app.py:5050, taskboard/app.py:5053, taskboard/app.py:5096, taskboard/app.py:5103, taskboard/app.py:5229, taskboard/app.py:5241
- `TaskboardApp.switch_board`: prototypes/backlog_round/proto.py:191, prototypes/multi_board/mb_proto.py:349, prototypes/multi_board/mb_proto.py:364, prototypes/multi_board/mb_proto.py:625, prototypes/multi_board/mb_proto.py:639, prototypes/multi_board/mb_proto.py:751, prototypes/people_round/proto.py:304, taskboard/app.py:910, taskboard/app.py:938
- `TrayPanel.render`: prototypes/next_level/proto.py:58, prototypes/present_portfolio/app_capture.py:101, prototypes/present_rulers/legend_proto.py:65, prototypes/verify_language.py:11161, prototypes/verify_language.py:11899, prototypes/verify_language.py:11974, prototypes/verify_language.py:12037, prototypes/verify_language.py:12770, prototypes/verify_language.py:7817, prototypes/verify_language.py:7830, taskboard/app.py:777, taskboard/report_html.py:221
- `_gantt_field`: prototypes/milestone_marks/proto.py:328, prototypes/milestone_row/proto.py:323
- `add_workdays`: taskboard/app.py:5399
- `apply_project_stages`: taskboard/modals.py:2097
- `board_chip_text`: taskboard/app.py:404, taskboard/modals.py:2691, taskboard/modals.py:3043
- `fit`: prototypes/backlog_round/proto.py:227, prototypes/backlog_round/proto.py:230, prototypes/backlog_round/proto.py:234, prototypes/backlog_round/proto.py:290, prototypes/backlog_round/proto.py:297, prototypes/backlog_round/proto.py:299, prototypes/backlog_round/proto.py:367, prototypes/backlog_round/proto.py:375, prototypes/backlog_round/proto.py:381, prototypes/backlog_round/proto.py:400, prototypes/backlog_round/proto.py:403, prototypes/backlog_round/proto.py:407, prototypes/capture_round/proto.py:1051, prototypes/capture_round/proto.py:1053, prototypes/capture_round/proto.py:1096, prototypes/capture_round/proto.py:1102, prototypes/capture_round/proto.py:1105, prototypes/capture_round/proto.py:1164, prototypes/capture_round/proto.py:528, prototypes/capture_round/proto.py:666, prototypes/capture_round/proto.py:678, prototypes/capture_round/proto.py:786, prototypes/capture_round/proto.py:927, prototypes/capture_round/proto.py:928, prototypes/gantt_axis_variants.py:146, prototypes/gantt_axis_variants.py:147, prototypes/gantt_axis_variants.py:170, prototypes/gantt_axis_variants.py:235, prototypes/gantt_axis_variants.py:236, prototypes/gantt_axis_variants.py:266, prototypes/gantt_precision_variants.py:155, prototypes/gantt_precision_variants.py:162, prototypes/gantt_precision_variants.py:164, prototypes/gantt_precision_variants.py:188, prototypes/gantt_precision_variants.py:201, prototypes/kanban_ideas/proto.py:123, prototypes/kanban_priority/proto.py:116, prototypes/kanban_priority/proto.py:130, prototypes/kanban_priority/proto.py:142, prototypes/kanban_variants.py:142, prototypes/kanban_variants.py:166, prototypes/kanban_variants.py:167, prototypes/kanban_variants.py:169, prototypes/kanban_variants.py:170, prototypes/kanban_variants.py:184, prototypes/kanban_variants.py:196, prototypes/kanban_variants.py:199, prototypes/kanban_variants.py:234, prototypes/kanban_variants.py:235, prototypes/kanban_variants.py:236, prototypes/kanban_variants.py:248, prototypes/kanban_variants.py:253, prototypes/kanban_variants.py:259, prototypes/kanban_variants.py:262, prototypes/kanban_variants.py:275, prototypes/kanban_variants.py:300, prototypes/kanban_variants.py:301, prototypes/kanban_variants.py:315, prototypes/kanban_variants.py:317, prototypes/kanban_variants.py:362, prototypes/kanban_variants.py:373, prototypes/kanban_variants.py:374, prototypes/kanban_variants.py:388, prototypes/kanban_variants.py:394, prototypes/lanes_gauge/proto.py:183, prototypes/lanes_gauge/proto.py:867, prototypes/lanes_gauge/proto.py:884, prototypes/milestone_marks/proto.py:217, prototypes/milestone_marks/proto.py:220, prototypes/milestone_marks/proto.py:231, prototypes/milestone_marks/proto.py:307, prototypes/milestone_marks/proto.py:324, prototypes/milestone_row/proto.py:266, prototypes/multi_board/mb_proto.py:206, prototypes/multi_board/mb_proto.py:293, prototypes/multi_board/mb_proto.py:311, prototypes/multi_board/mb_proto.py:332, prototypes/multi_board/mb_proto.py:334, prototypes/multi_board/mb_proto.py:589, prototypes/multi_board/mb_proto.py:721, prototypes/multi_board/mb_proto.py:724, prototypes/multi_board/mb_proto.py:729, prototypes/multi_board/mb_proto.py:864, prototypes/next_ideas/capture_gantt_ideas.py:96, prototypes/next_level/proto.py:225, prototypes/next_level/proto.py:234, prototypes/next_level/proto.py:235, prototypes/next_level/proto.py:236, prototypes/next_level/proto.py:237, prototypes/next_level/proto.py:315, prototypes/next_level/proto.py:328, prototypes/next_level/proto.py:331, prototypes/next_level/proto.py:438, prototypes/next_level/proto.py:447, prototypes/next_level/proto.py:450, prototypes/people_round/proto.py:278, prototypes/people_round/proto.py:416, prototypes/people_round/proto.py:417, prototypes/people_round/proto.py:451, prototypes/people_round/proto.py:453, prototypes/people_round/proto.py:624, prototypes/people_round/proto.py:625, prototypes/present_portfolio/portfolio_proto.py:134, prototypes/present_rulers/app_capture.py:105, prototypes/present_rulers/app_capture.py:94, prototypes/present_rulers/proto.py:122, prototypes/present_rulers/proto.py:160, prototypes/present_rulers/proto.py:82, prototypes/present_rulers/proto.py:86, prototypes/present_rulers/proto.py:88, taskboard/modals.py:4406, taskboard/modals.py:4464, taskboard/modals.py:622, taskboard/modals.py:623, taskboard/modals.py:633, taskboard/views.py:10030, taskboard/views.py:10051, taskboard/views.py:11299, taskboard/views.py:11305, taskboard/views.py:11306, taskboard/views.py:11403, taskboard/views.py:11405, taskboard/views.py:11637, taskboard/views.py:11831, taskboard/views.py:11844, taskboard/views.py:2191, taskboard/views.py:2196, taskboard/views.py:2198, taskboard/views.py:2230, taskboard/views.py:7252, taskboard/views.py:8074, taskboard/views.py:8088, taskboard/views.py:8337, taskboard/views.py:8364, taskboard/views.py:8736, taskboard/views.py:9492, taskboard/views.py:9535, taskboard/views.py:9540, taskboard/views.py:9613, taskboard/views.py:9683, taskboard/views.py:9688, taskboard/views.py:9690, taskboard/views.py:9846, taskboard/views.py:9849, taskboard/views.py:9857, taskboard/views.py:9883, taskboard/views.py:9890, taskboard/views.py:9892, taskboard/views.py:9899
- `gantt_axis`: taskboard/views.py:9464
- `gantt_day_row`: prototypes/present_rulers/proto.py:81 (ref), taskboard/views.py:9534
- `gantt_month_row`: prototypes/present_rulers/proto.py:80 (ref), taskboard/views.py:9533
- `kept_text`: taskboard/app.py:3691
- `key_line`: prototypes/capture_round/proto.py:363, prototypes/capture_round/proto.py:552, prototypes/capture_round/proto.py:692, prototypes/capture_round/proto.py:804, prototypes/capture_round/proto.py:993, prototypes/milestone_marks/proto.py:710, prototypes/milestone_marks/proto.py:816, prototypes/milestone_marks/proto.py:903, prototypes/people_round/proto.py:1035, prototypes/people_round/proto.py:1040, prototypes/people_round/proto.py:356, prototypes/people_round/proto.py:726, prototypes/people_round/proto.py:734, prototypes/people_round/proto.py:842, prototypes/people_round/proto.py:965, prototypes/people_round/proto.py:971, taskboard/app.py:1168, taskboard/app.py:1170, taskboard/app.py:1270, taskboard/app.py:1272, taskboard/app.py:1369, taskboard/app.py:1927, taskboard/app.py:2288, taskboard/app.py:2290, taskboard/modals.py:1165, taskboard/modals.py:1455, taskboard/modals.py:1758, taskboard/modals.py:2606, taskboard/modals.py:3047, taskboard/modals.py:3101, taskboard/modals.py:3139, taskboard/modals.py:3190, taskboard/modals.py:3247, taskboard/modals.py:3372, taskboard/modals.py:3514, taskboard/modals.py:4549, taskboard/modals.py:4630, taskboard/strip.py:654
- `parse_iso`: _prototypes/proto.py:62, prototypes/backlog_round/proto.py:103, prototypes/html_report/variant_b/build.py:78, prototypes/html_report/variant_b/build.py:79, prototypes/html_report/variant_c/build.py:67, prototypes/html_report/variant_c/build.py:71, prototypes/kanban_ideas/proto.py:103, prototypes/kanban_ideas/proto.py:104, prototypes/kanban_ideas/proto.py:144, prototypes/kanban_ideas/proto.py:176, prototypes/kanban_ideas/proto.py:72, prototypes/kanban_ideas/proto.py:73, prototypes/kanban_ideas/proto.py:81, prototypes/kanban_ideas/proto.py:90, prototypes/kanban_ideas/proto.py:91, prototypes/kanban_ideas/proto.py:99, prototypes/kanban_variants.py:109, prototypes/lanes_gauge/proto.py:151, prototypes/lanes_gauge/proto.py:193, prototypes/lanes_gauge/proto.py:194, prototypes/lanes_gauge/proto.py:195, prototypes/lanes_gauge/proto.py:206, prototypes/lanes_gauge/proto.py:226, prototypes/lanes_gauge/proto.py:227, prototypes/lanes_gauge/proto.py:257, prototypes/lanes_gauge/proto.py:274, prototypes/lanes_gauge/proto.py:275, prototypes/lanes_gauge/proto.py:279, prototypes/lanes_gauge/proto.py:280, prototypes/lanes_gauge/proto.py:281, prototypes/lanes_gauge/proto.py:355, prototypes/lanes_gauge/proto.py:364, prototypes/lanes_gauge/proto.py:576, prototypes/lanes_gauge/proto.py:720, prototypes/lanes_gauge/proto.py:766, prototypes/lanes_gauge/proto.py:812, prototypes/lanes_gauge/proto.py:906, prototypes/lanes_gauge/proto.py:937, prototypes/lanes_gauge/proto.py:948, prototypes/milestone_marks/proto.py:101, prototypes/milestone_marks/proto.py:152, prototypes/milestone_marks/proto.py:316, prototypes/milestone_marks/proto.py:321, prototypes/milestone_row/proto.py:138, prototypes/milestone_row/proto.py:153, prototypes/milestone_row/proto.py:185, prototypes/milestone_row/proto.py:216, prototypes/milestone_row/proto.py:255, prototypes/milestone_row/proto.py:329, prototypes/next_level/proto.py:231, prototypes/people_round/proto.py:254, prototypes/present_portfolio/portfolio_proto.py:109, prototypes/present_portfolio/portfolio_proto.py:117, prototypes/present_portfolio/portfolio_proto.py:171, prototypes/present_rulers/app_capture.py:90, prototypes/present_rulers/proto.py:73, prototypes/present_views/views_proto.py:221, prototypes/present_views/views_proto.py:86, prototypes/present_views/views_proto.py:90, taskboard/app.py:5083, taskboard/app.py:5098, taskboard/app.py:5131, taskboard/app.py:5137, taskboard/app.py:5398, taskboard/app.py:5491, taskboard/app.py:5492, taskboard/app.py:5551, taskboard/app.py:5552, taskboard/app.py:7211, taskboard/app.py:7213, taskboard/app.py:7243, taskboard/modals.py:190, taskboard/modals.py:2304, taskboard/modals.py:2662, taskboard/modals.py:3846, taskboard/modals.py:3855, taskboard/modals.py:3857, taskboard/models.py:1934, taskboard/models.py:2474, taskboard/models.py:2475, taskboard/models.py:3132, taskboard/models.py:3133, taskboard/models.py:3191, taskboard/models.py:3192, taskboard/report.py:105, taskboard/report.py:129, taskboard/report.py:198, taskboard/report.py:199, taskboard/report.py:204, taskboard/report_html.py:136, taskboard/report_html.py:39, taskboard/report_html.py:77, taskboard/views.py:10184, taskboard/views.py:10654, taskboard/views.py:10908, taskboard/views.py:11139, taskboard/views.py:11203, taskboard/views.py:11717, taskboard/views.py:1455, taskboard/views.py:1476, taskboard/views.py:2087, taskboard/views.py:2121, taskboard/views.py:2122, taskboard/views.py:2161, taskboard/views.py:2746, taskboard/views.py:2976, taskboard/views.py:2977, taskboard/views.py:7239, taskboard/views.py:7876, taskboard/views.py:7877, taskboard/views.py:8067, taskboard/views.py:8117, taskboard/views.py:8245, taskboard/views.py:8341, taskboard/views.py:8509, taskboard/views.py:8543, taskboard/views.py:8729, taskboard/views.py:9067, taskboard/views.py:9068, taskboard/views.py:9452, taskboard/views.py:9458, taskboard/views.py:9459, taskboard/views.py:9460, taskboard/views.py:9479, taskboard/views.py:9524, taskboard/views.py:9804, taskboard/views.py:9932
- `project_stages`: taskboard/strip.py:467, taskboard/views.py:8517
- `read_date_word`: taskboard/modals.py:1922, taskboard/modals.py:403, taskboard/modals.py:452
- `refusal_notice`: taskboard/modals.py:1924, taskboard/modals.py:454
- `render_swimlanes`: .fast-dev-flow/probes/_probe_cost.py:75
- `strip_controls`: taskboard/__main__.py:57, taskboard/app.py:2229, taskboard/app.py:2342, taskboard/app.py:2366, taskboard/app.py:2524, taskboard/app.py:2584, taskboard/app.py:2784, taskboard/app.py:2838, taskboard/app.py:3212, taskboard/app.py:5344, taskboard/boards.py:66, taskboard/inbox.py:1246, taskboard/inbox.py:348, taskboard/inbox.py:375, taskboard/inbox.py:392, taskboard/inbox.py:409, taskboard/inbox.py:426, taskboard/inbox.py:445, taskboard/inbox.py:903, taskboard/models.py:1055, taskboard/models.py:561, taskboard/people.py:69, taskboard/strip.py:522, taskboard/views.py:8503

## Graph node without mark (no code yet)

- `taskboard/app.py` — `toast_content_width`
- `taskboard/app.py` — `followup_notice_lines`
- `taskboard/keymap.py` — `KEYMAP`
- `taskboard/models.py` — `Stage`
- `taskboard/dates.py` — `Calendar`
- `taskboard/modals.py` — `ConfirmModal`
- `taskboard/plan.py` — `Step`
- `taskboard/plan.py` — `PlanText`
- `taskboard/plan.py` — `Finished`
- `taskboard/plan.py` — `Size`
- `taskboard/plan.py` — `Row`
- `taskboard/plan.py` — `Schedule`

## Input in graph, not a parameter in code

- `taskboard/app.py:3602` — graph input `Text` not a parameter of `TaskboardApp._show_toast`
- `taskboard/plan_view.py:864` — graph input `event` not a parameter of `PlanView.on_resize`
- `taskboard/plan_view.py:910` — graph input `event` not a parameter of `PlanView.on_text_area_selection_changed`
- `taskboard/plan_view.py:771` — graph input `value` not a parameter of `PlanArea.watch_scroll_y`

## Parameter in code, not an input in graph

- `taskboard/views.py:1986` — parameter `width: None` not in graph
- `taskboard/views.py:1986` — parameter `height: None` not in graph
- `taskboard/views.py:1986` — parameter `line_map: None` not in graph
- `taskboard/views.py:1986` — parameter `tick: None` not in graph
- `taskboard/views.py:1986` — parameter `presentation: None` not in graph
- `taskboard/tray.py:452` — parameter `screen: None` not in graph
- `taskboard/app.py:3602` — parameter `row_for: None` not in graph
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
- `taskboard/views.py:4340` — parameter `closed: date | None` not in graph

## Input type mismatch

- `taskboard/app.py:3003` — `board_path`: graph `str|Optional[Path]` vs code `str | Path | None`
- `taskboard/views.py:3327` — `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:746` — `label`: graph `Optional[tuple]` vs code `tuple[str, str] | None`
- `taskboard/tray.py:519` — `event`: graph `Click` vs code `events.Click`
- `taskboard/app.py:3794` — `event`: graph `Resize` vs code `events.Resize`
- `taskboard/plan.py:295` — `boards`: graph `Iterable[tuple[str, str, Board, Calendar]]` vs code `Iterable[tuple[str, str, object, Calendar]]`
- `taskboard/plan_view.py:492` — `title`: graph `list[tuple(str, str)]` vs code `list`
- `taskboard/views.py:3361` — `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/app.py:7500` — `tasks`: graph `list[Task]` vs code `list`

## Parameter unannotated in code (cannot compare)

- `taskboard/app.py:1031` — `path` has no annotation (graph: `Path`)
- `taskboard/app.py:1072` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/models.py:530` — `value` has no annotation (graph: `object`)
- `taskboard/models.py:1216` — `entry` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1245` — `value` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1265` — `project` has no annotation (graph: `Optional[object]`)
- `taskboard/models.py:1309` — `board` has no annotation (graph: `Board`)
- `taskboard/models.py:1309` — `project` has no annotation (graph: `Project`)
- `taskboard/models.py:1309` — `stages` has no annotation (graph: `list`)
- `taskboard/models.py:1547` — `item` has no annotation (graph: `object`)
- `taskboard/views.py:4304` — `stage` has no annotation (graph: `object`)
- `taskboard/views.py:3483` — `echo` has no annotation (graph: `object`)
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
- `taskboard/tray.py:161` — `lanes` has no annotation (graph: `list`)
- `taskboard/app.py:3783` — `action` has no annotation (graph: `str|ActionParseResult`)
- `taskboard/app.py:3783` — `default_namespace` has no annotation (graph: `Optional[DOMNode]`)
- `taskboard/app.py:3783` — `namespaces` has no annotation (graph: `Optional[Mapping]`)
- `taskboard/app.py:5586` — `plan` has no annotation (graph: `models.Plan`)
- `taskboard/plan.py:359` — `board` has no annotation (graph: `Board`)
- `taskboard/plan.py:422` — `blocks` has no annotation (graph: `Sequence[tuple[date, date, str]]`)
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

## Default value mismatch

- `taskboard/views.py:1986` — `today`: graph no default vs code default `None`
- `taskboard/tray.py:114` — `markup`: graph no default vs code default `True`
- `taskboard/plan_view.py:804` — `draft`: graph no default vs code default `''`
- `taskboard/plan_view.py:251` — `slots`: graph no default vs code default `None`
- `taskboard/views.py:3361` — `weekends`: graph no default vs code default `frozenset()`

## Output type mismatch

- `taskboard/app.py:1031` — graph `tuple(Optional[Board] board, str state)` vs code `tuple[Board | None, str]`
- `taskboard/app.py:1072` — graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board | None, str]]`
- `taskboard/app.py:3003` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/views.py:4304` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:3483` — graph `tuple(list cells, dict meta)` vs code `tuple[list[str], dict]`
- `taskboard/views.py:1986` — graph `list` vs code `Text`
- `taskboard/tray.py:372` — graph `tuple[list, list]` vs code `tuple[list[PanelLine], list[int | None]]`
- `taskboard/plan.py:530` — graph `tuple[list[dict], list[Task]]` vs code `tuple[list[dict], list[models.Task]]`
- `taskboard/plan_view.py:804` — constructor node: graph `None` vs class `PlanView`
- `taskboard/plan_view.py:748` — graph `Optional[EditResult]` vs code `EditResult`
- `taskboard/plan_view.py:169` — graph `tuple(list quads, int unreadable)` vs code `tuple[list, int]`
- `taskboard/views.py:4340` — graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]`
- `taskboard/views.py:3610` — graph `tuple(Text month, Text day)` vs code `tuple[Text, Text]`

## Return unannotated in code (cannot compare)

- `taskboard/models.py:530` — graph `object`, no return annotation
- `taskboard/plan_view.py:251` — graph `GanttAxis`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 15 replaced by a later graph: `TaskboardApp.check_action`, `TaskboardApp._tick`, `read_board_quiet`, `TaskboardApp._board_wide_refusal`, `TaskboardApp._outcome`, `TaskboardApp.say_outcome`, `TaskboardApp.__init__`, `TaskboardApp._notify_followups`, `TaskboardApp.action_cursor`, `TaskboardApp.action_details`, `TaskboardApp.switch_board`, `Stage`, `_stage_cells`, `TaskboardApp.action_undo`, `TaskboardApp.action_quit`

## Info: graph names the bare container only (loose match)

- `taskboard/app.py:3128` — `parameters`: graph `tuple` vs code `tuple[object, ...]`
- `taskboard/views.py:3327` — `guides`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3327` — `weekends`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3554` — `marks`: graph `dict` vs code `dict[int, tuple[str, str]]`
- `taskboard/tray.py:372` — `notices`: graph `list` vs code `list[Notice]`
- `taskboard/views.py:3361` — `guides`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3361` — `weekends`: graph `frozenset` vs code `frozenset[int]`
- `taskboard/views.py:3610` — `marks`: graph `dict` vs code `dict[int, tuple[str, str]]`
