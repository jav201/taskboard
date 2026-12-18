# Code-Wire extractor report

- Marks found: 32
- Graph nodes parsed: 126
- Real calls between marked nodes: 45
- Findings: 109 (108 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 8
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 94 |
| Input in graph, not a parameter in code | 1 |
| Parameter in code, not an input in graph | 1 |
| Input type mismatch | 2 |
| Parameter unannotated in code (cannot compare) | 3 |
| Default value mismatch | 1 |
| Output type mismatch | 4 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `PresentScreen._frame_text` | `PresentScreen._render_all` | taskboard/app.py:345 |
| `PresentScreen._paint` | `PresentScreen._frame_text` | taskboard/app.py:362 |
| `PresentScreen._paint` | `PresentScreen._keys_hint` | taskboard/app.py:407, taskboard/app.py:408 |
| `PresentScreen._paint` | `PresentScreen._render_all` | taskboard/app.py:356 |
| `PresentScreen.action_entries` | `PresentScreen._paint` | taskboard/app.py:601 |
| `TaskboardApp._commit_entry` | `TaskboardApp._entry_selection` | taskboard/app.py:6634 |
| `TaskboardApp._commit_entry` | `TaskboardApp.refresh_view` | taskboard/app.py:6691, taskboard/app.py:6698 |
| `TaskboardApp._notify_followups` | `followup_notice_lines` | taskboard/app.py:3551 |
| `TaskboardApp._notify_followups` | `notice_lanes` | taskboard/app.py:3551 |
| `TaskboardApp._on_entry_changed` | `TaskboardApp._entry_selection` | taskboard/app.py:6618 |
| `TaskboardApp._on_project_added` | `TaskboardApp.refresh_view` | taskboard/app.py:7095, taskboard/app.py:7099 |
| `TaskboardApp._on_when_changed` | `TaskboardApp._on_entry_changed` | taskboard/app.py:5058 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp._commit_entry` | taskboard/app.py:5071 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp.recompose_lens` | taskboard/app.py:5151, taskboard/app.py:5158, taskboard/app.py:5339, taskboard/app.py:5346 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp.refresh_view` | taskboard/app.py:5153, taskboard/app.py:5160, taskboard/app.py:5341, taskboard/app.py:5348 |
| `TaskboardApp._open_board` | `TaskboardApp._notify_followups` | taskboard/app.py:3539 |
| `TaskboardApp._open_board` | `TaskboardApp._select_first` | taskboard/app.py:3506 |
| `TaskboardApp._open_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3507 |
| `TaskboardApp._select_first` | `TaskboardApp._stage_scope` | taskboard/app.py:4317 |
| `TaskboardApp._stage_sel_reset` | `TaskboardApp._stage_scope` | taskboard/app.py:4438 |
| `TaskboardApp.action_cursor` | `TaskboardApp._select_first` | taskboard/app.py:4489 |
| `TaskboardApp.action_cursor` | `TaskboardApp._stage_scope` | taskboard/app.py:4464 |
| `TaskboardApp.action_cursor` | `TaskboardApp.refresh_view` | taskboard/app.py:4477, taskboard/app.py:4484, taskboard/app.py:4490, taskboard/app.py:4496 |
| `TaskboardApp.action_entry_strip` | `TaskboardApp._entry_selection` | taskboard/app.py:6576 |
| `TaskboardApp.action_focus_cycle` | `TaskboardApp._stage_scope` | taskboard/app.py:6431 |
| `TaskboardApp.action_focus_cycle` | `TaskboardApp.refresh_view` | taskboard/app.py:6444 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp._stage_scope` | taskboard/app.py:6457 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.leave_lens` | taskboard/app.py:6471 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:5866, taskboard/app.py:6462, taskboard/app.py:6468 |
| `TaskboardApp.action_stage_move` | `TaskboardApp._stage_scope` | taskboard/app.py:4605 |
| `TaskboardApp.action_stage_move` | `TaskboardApp.recompose_lens` | taskboard/app.py:4646 |
| `TaskboardApp.action_stage_move` | `TaskboardApp.refresh_view` | taskboard/app.py:4641, taskboard/app.py:4648 |
| `TaskboardApp.action_undo` | `TaskboardApp.recompose_lens` | taskboard/app.py:5466 |
| `TaskboardApp.action_undo` | `TaskboardApp.refresh_view` | taskboard/app.py:5468 |
| `TaskboardApp.enter_lens` | `TaskboardApp._select_first` | taskboard/app.py:3380 |
| `TaskboardApp.enter_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3382 |
| `TaskboardApp.leave_lens` | `TaskboardApp._select_first` | taskboard/app.py:3404 |
| `TaskboardApp.leave_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3405 |
| `TaskboardApp.recompose_lens` | `TaskboardApp._select_first` | taskboard/app.py:3436 |
| `TaskboardApp.recompose_lens` | `TaskboardApp.refresh_view` | taskboard/app.py:3413, taskboard/app.py:3437 |
| `TaskboardApp.refresh_view` | `TaskboardApp._on_when_changed` | taskboard/app.py:5797 |
| `TaskboardApp.refresh_view` | `TaskboardApp._select_first` | taskboard/app.py:5742 |
| `TaskboardApp.refresh_view` | `TaskboardApp._stage_scope` | taskboard/app.py:5737 |
| `TaskboardApp.refresh_view` | `TaskboardApp._stage_sel_reset` | taskboard/app.py:5778 |
| `notice_lanes` | `read_board_quiet` | taskboard/app.py:1083 |

Top-level sites (no marked node above them):

- `PresentScreen.__init__`: taskboard/app.py:4053
- `PresentScreen._frame_text`: taskboard/app.py:560
- `PresentScreen._paint`: taskboard/app.py:1479, taskboard/app.py:319, taskboard/app.py:323, taskboard/app.py:498, taskboard/app.py:506, taskboard/app.py:519, taskboard/app.py:543, taskboard/app.py:563, taskboard/app.py:589, taskboard/app.py:615, taskboard/app.py:630, taskboard/app.py:653, taskboard/app.py:663, taskboard/app.py:694, taskboard/app.py:704, taskboard/app.py:720
- `PresentScreen._render_all`: taskboard/app.py:477, taskboard/app.py:626
- `TaskboardApp.__init__`: taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._commit_entry`: taskboard/strip.py:773, taskboard/strip.py:799
- `TaskboardApp._on_entry_changed`: taskboard/strip.py:763
- `TaskboardApp._on_when_changed`: taskboard/strip.py:765
- `TaskboardApp._on_when_submitted`: taskboard/strip.py:775, taskboard/strip.py:801
- `TaskboardApp._open_board`: taskboard/app.py:1162, taskboard/app.py:3229, taskboard/app.py:3596, taskboard/app.py:3635, taskboard/app.py:917
- `TaskboardApp._select_first`: taskboard/app.py:4516
- `TaskboardApp.action_undo`: taskboard/app.py:3009
- `TaskboardApp.enter_lens`: taskboard/app.py:3358
- `TaskboardApp.leave_lens`: taskboard/app.py:3592, taskboard/app.py:5853
- `TaskboardApp.recompose_lens`: taskboard/app.py:4565, taskboard/app.py:4701, taskboard/app.py:4725, taskboard/app.py:4789, taskboard/app.py:6296, taskboard/app.py:6319, taskboard/app.py:6856, taskboard/app.py:6912, taskboard/app.py:6963
- `TaskboardApp.refresh_view`: taskboard/app.py:115, taskboard/app.py:131, taskboard/app.py:1566, taskboard/app.py:1584, taskboard/app.py:2603, taskboard/app.py:2657, taskboard/app.py:2855, taskboard/app.py:2909, taskboard/app.py:3307, taskboard/app.py:3643, taskboard/app.py:3699, taskboard/app.py:3847, taskboard/app.py:3873, taskboard/app.py:3958, taskboard/app.py:4177, taskboard/app.py:4511, taskboard/app.py:4517, taskboard/app.py:4523, taskboard/app.py:4579, taskboard/app.py:4703, taskboard/app.py:4727, taskboard/app.py:4791, taskboard/app.py:4862, taskboard/app.py:4874, taskboard/app.py:5008, taskboard/app.py:5396, taskboard/app.py:5416, taskboard/app.py:5859, taskboard/app.py:5940, taskboard/app.py:5967, taskboard/app.py:6046, taskboard/app.py:6065, taskboard/app.py:6073, taskboard/app.py:6081, taskboard/app.py:6122, taskboard/app.py:6182, taskboard/app.py:6194, taskboard/app.py:6208, taskboard/app.py:6223, taskboard/app.py:6229, taskboard/app.py:6239, taskboard/app.py:6245, taskboard/app.py:6254, taskboard/app.py:6272, taskboard/app.py:6277, taskboard/app.py:6282, taskboard/app.py:6298, taskboard/app.py:6321, taskboard/app.py:6330, taskboard/app.py:6339, taskboard/app.py:6388, taskboard/app.py:6405, taskboard/app.py:6492, taskboard/app.py:6550, taskboard/app.py:6562, taskboard/app.py:6731, taskboard/app.py:6858, taskboard/app.py:6888, taskboard/app.py:6914, taskboard/app.py:6965, taskboard/app.py:6969, taskboard/app.py:954, taskboard/app.py:983, taskboard/modals.py:2122, taskboard/modals.py:2242, taskboard/modals.py:2258, taskboard/modals.py:3583

## Graph node without mark (no code yet)

- `taskboard/models.py` — `Stage`
- `taskboard/models.py` — `normalise_stage_id`
- `taskboard/models.py` — `normalise_stage_name`
- `taskboard/models.py` — `normalise_stage_date`
- `taskboard/models.py` — `normalise_stage_entry`
- `taskboard/models.py` — `normalise_stages`
- `taskboard/models.py` — `project_stages`
- `taskboard/models.py` — `task_stage`
- `taskboard/models.py` — `apply_project_stages`
- `taskboard/models.py` — `Project`
- `taskboard/models.py` — `Project.from_dict`
- `taskboard/models.py` — `Task`
- `taskboard/models.py` — `Task.from_dict`
- `taskboard/models.py` — `Board._to_dict`
- `taskboard/modals.py` — `ProjectModal.__init__`
- `taskboard/modals.py` — `ProjectModal.BINDINGS`
- `taskboard/modals.py` — `ProjectModal.compose`
- `taskboard/modals.py` — `ProjectModal._reload_stages`
- `taskboard/modals.py` — `ProjectModal._show_stage`
- `taskboard/modals.py` — `ProjectModal.on_option_list_option_highlighted`
- `taskboard/modals.py` — `ProjectModal.on_input_changed`
- `taskboard/modals.py` — `DatePickerMixin.on_input_changed`
- `taskboard/modals.py` — `ProjectModal.on_select_changed`
- `taskboard/modals.py` — `ProjectModal.action_stage_add`
- `taskboard/modals.py` — `ProjectModal.action_stage_delete`
- `taskboard/modals.py` — `ProjectModal._focus_stage_field`
- `taskboard/modals.py` — `ProjectModal.action_cancel`
- `taskboard/modals.py` — `ProjectModal._save`
- `taskboard/modals.py` — `ProjectPicker._on_edited`
- `taskboard/views.py` — `render_kanban`
- `taskboard/people.py` — `Person`
- `taskboard/people.py` — `Directory._read`
- `taskboard/people.py` — `Directory.add`
- `taskboard/people.py` — `Directory.edit`
- `taskboard/people.py` — `Directory._commit`
- `taskboard/modals.py` — `PersonForm.compose`
- `taskboard/modals.py` — `PersonForm._save`
- `taskboard/app.py` — `TaskboardApp.PeopleDirectory._saved`
- `taskboard/entries.py` — `entries.project_entries`
- `taskboard/entries.py` — `entries.open_roadblocks`
- `taskboard/entries.py` — `entries.stage_blocked`
- `taskboard/entries.py` — `entries.day_label`
- `taskboard/entries.py` — `entries.mon_d`
- `taskboard/entries.py` — `entries.parse_entry`
- `taskboard/entries.py` — `entries.current_stage`
- `taskboard/entries.py` — `entries.entry_target`
- `taskboard/strip.py` — `strip.echo_entry`
- `taskboard/strip.py` — `strip.WhenStrip.__init__`
- `taskboard/strip.py` — `strip.WhenStrip.add_hint`
- `taskboard/strip.py` — `strip.WhenStrip.on_mount`
- `taskboard/strip.py` — `strip.WhenStrip.on_resize`
- `taskboard/strip.py` — `strip.WhenStrip.on_input_changed`
- `taskboard/strip.py` — `strip.WhenStrip.on_input_submitted`
- `taskboard/strip.py` — `strip.WhenStrip.action_submit`
- `taskboard/strip.py` — `strip.WhenStrip.action_close`
- `taskboard/strip.py` — `strip.WhenStrip._paint_echo`
- `taskboard/keymap.py` — `KEYMAP`
- `taskboard/views.py` — `render_gantt`
- `taskboard/views.py` — `render_view`
- `taskboard/views.py` — `stage_gantt`
- `taskboard/views.py` — `_stage_scope`
- `taskboard/views.py` — `_stage_axis`
- `taskboard/views.py` — `_stage_gantt_rows`
- `taskboard/views.py` — `_stage_cells`
- `taskboard/views.py` — `_stage_state`
- `taskboard/views.py` — `_stage_chip`
- `taskboard/views.py` — `_log_rows`
- `taskboard/views.py` — `_log_cells`
- `taskboard/views.py` — `_log_block_marks`
- `taskboard/views.py` — `_log_point_marks`
- `taskboard/views.py` — `_roadblock_rows`
- `taskboard/views.py` — `_roadblock_row`
- `taskboard/views.py` — `_ahead_line`
- `taskboard/views.py` — `_thread_lines`
- `taskboard/views.py` — `_is_finished`
- `taskboard/views.py` — `_goal_of`
- `taskboard/views.py` — `_retro_facts`
- `taskboard/views.py` — `_retro_rows`
- `taskboard/views.py` — `_stage_legend`
- `taskboard/views.py` — `_frame_rule`
- `taskboard/views.py` — `_literal_cell`
- `taskboard/keymap.py` — `keymap.PRESENT_KEYS`
- `taskboard/views.py` — `views.present_entry_glyph`
- `taskboard/views.py` — `views.present_entry_tail`
- `taskboard/views.py` — `views.present_entry_row`
- `taskboard/views.py` — `views.present_entries_block`
- `taskboard/views.py` — `views.present_entries_data`
- `taskboard/views.py` — `views.render_present`
- `taskboard/views.py` — `views._all_layout`
- `taskboard/views.py` — `views._all_timeline`
- `taskboard/views.py` — `views.render_present_all`
- `taskboard/report_deck.py` — `report_deck._entries`
- `taskboard/report_deck.py` — `report_deck._project_slide`
- `taskboard/report_deck.py` — `report_deck.render`

## Input in graph, not a parameter in code

- `taskboard/app.py:1121` — graph input `width` not a parameter of `followup_notice_lines`

## Parameter in code, not an input in graph

- `taskboard/app.py:1121` — parameter `content_width: int` not in graph

## Input type mismatch

- `taskboard/app.py:3048` — `board_path`: graph `Optional[str]` vs code `str | Path | None`
- `taskboard/app.py:4432` — `rows`: graph `dict` vs code `dict | None`

## Parameter unannotated in code (cannot compare)

- `taskboard/app.py:1033` — `path` has no annotation (graph: `Path`)
- `taskboard/app.py:1071` — `app` has no annotation (graph: `TaskboardApp`)
- `taskboard/app.py:1121` — `lanes` has no annotation (graph: `list[tuple[str, str, Optional[Board], str]]`)

## Default value mismatch

- `taskboard/app.py:4432` — `rows`: graph no default vs code default `None`

## Output type mismatch

- `taskboard/app.py:3048` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/app.py:1033` — graph `tuple[Optional[Board], str]` vs code `tuple[Board | None, str]`
- `taskboard/app.py:1071` — graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board | None, str]]`
- `taskboard/app.py:297` — constructor node: graph `None` vs class `PresentScreen`

## Return unannotated in code (cannot compare)

- `taskboard/app.py:6583` — graph `Optional[tuple]`, no return annotation
- `taskboard/app.py:4416` — graph `Optional[StageScope]`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 2 replaced by a later graph: `KEYMAP`, `TaskboardApp.__init__`
