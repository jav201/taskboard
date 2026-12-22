# Code-Wire extractor report

- Marks found: 35
- Graph nodes parsed: 37
- Real calls between marked nodes: 91
- Findings: 92 (89 drift, 3 info)
- Ambiguous call resolutions (a name matched several defs): 110
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 2 |
| Parameter in code, not an input in graph | 1 |
| Input type mismatch | 3 |
| Parameter unannotated in code (cannot compare) | 52 |
| Default value mismatch | 1 |
| Output type mismatch | 28 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 2 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `HelpModal.compose` | `append_records` | taskboard/history.py:438 |
| `HelpModal.compose` | `legend_entries` | taskboard/modals.py:4083 |
| `HelpModal.compose` | `note_failure` | taskboard/history.py:436 |
| `LensBoard.calendar_for` | `board_calendar` | taskboard/lens.py:258 |
| `SeatCommands.search` | `append_records` | taskboard/history.py:438 |
| `SeatCommands.search` | `fold_text` | taskboard/app.py:3025 |
| `SeatCommands.search` | `note_failure` | taskboard/history.py:436 |
| `TaskboardApp._cascade_toast` | `TaskboardApp._counter_text` | taskboard/app.py:5689 |
| `TaskboardApp._cascade_toast` | `append_records` | taskboard/history.py:438 |
| `TaskboardApp._cascade_toast` | `note_failure` | taskboard/history.py:436 |
| `TaskboardApp._counter_text` | `append_records` | taskboard/history.py:438 |
| `TaskboardApp._counter_text` | `note_failure` | taskboard/history.py:436 |
| `TaskboardApp.action_undo` | `LensBoard.log_next` | taskboard/app.py:5955, taskboard/app.py:6003, taskboard/app.py:6031, taskboard/app.py:6055, taskboard/app.py:6082, taskboard/app.py:6104, taskboard/app.py:6138, taskboard/app.py:6180, taskboard/app.py:6210 |
| `TaskboardApp.action_undo` | `SeatCommands.search` | taskboard/history.py:132 |
| `TaskboardApp.action_undo` | `append_records` | taskboard/history.py:438 |
| `TaskboardApp.action_undo` | `note_failure` | taskboard/history.py:436 |
| `_board_from_raw` | `SeatCommands.search` | taskboard/history.py:132 |
| `_board_from_raw` | `append_records` | taskboard/history.py:438 |
| `_board_from_raw` | `note_failure` | taskboard/history.py:191, taskboard/history.py:436, taskboard/models.py:1637 |
| `_flow_cycle_times` | `append_records` | taskboard/history.py:438 |
| `_flow_cycle_times` | `default_calendar` | taskboard/views.py:6249 |
| `_flow_cycle_times` | `note_failure` | taskboard/history.py:436 |
| `_log_rows` | `append_records` | taskboard/history.py:438 |
| `_log_rows` | `note_failure` | taskboard/history.py:436 |
| `_log_rows` | `silent_wd` | taskboard/views.py:4667 |
| `_retro_facts` | `_board_cal_for` | taskboard/views.py:4989 |
| `_retro_facts` | `append_records` | taskboard/history.py:438 |
| `_retro_facts` | `board_calendar` | taskboard/views.py:4989 |
| `_retro_facts` | `note_failure` | taskboard/history.py:436 |
| `_retro_rows` | `_board_cal_for` | taskboard/views.py:5029 |
| `_retro_rows` | `_retro_facts` | taskboard/views.py:5036 |
| `_retro_rows` | `append_records` | taskboard/history.py:438 |
| `_retro_rows` | `board_calendar` | taskboard/views.py:5029 |
| `_retro_rows` | `note_failure` | taskboard/history.py:436 |
| `_roadblock_row` | `append_records` | taskboard/history.py:438 |
| `_roadblock_row` | `default_calendar` | taskboard/views.py:4782 |
| `_roadblock_row` | `note_failure` | taskboard/history.py:436 |
| `_roadblock_row` | `silent_wd` | taskboard/views.py:4792 |
| `_roadblock_rows` | `_roadblock_row` | taskboard/views.py:4855 |
| `_roadblock_rows` | `append_records` | taskboard/history.py:438 |
| `_roadblock_rows` | `note_failure` | taskboard/history.py:436 |
| `_thread_lines` | `append_records` | taskboard/history.py:438 |
| `_thread_lines` | `note_failure` | taskboard/history.py:436 |
| `_thread_lines` | `silent_wd` | taskboard/views.py:4965 |
| `append_records` | `SeatCommands.search` | taskboard/history.py:132 |
| `append_records` | `note_failure` | taskboard/history.py:412, taskboard/history.py:423, taskboard/history.py:436 |
| `board_calendar` | `append_records` | taskboard/history.py:438 |
| `board_calendar` | `default_calendar` | taskboard/models.py:2748 |
| `board_calendar` | `note_failure` | taskboard/history.py:436 |
| `compose` | `LensBoard.__init__` | taskboard/lens.py:379 |
| `compose` | `SeatCommands.search` | taskboard/history.py:132 |
| `compose` | `append_records` | taskboard/history.py:438 |
| `compose` | `board_calendar` | taskboard/lens.py:340 |
| `compose` | `note_failure` | taskboard/history.py:191, taskboard/history.py:436, taskboard/models.py:1637 |
| `echo_entry` | `append_records` | taskboard/history.py:438 |
| `echo_entry` | `board_calendar` | taskboard/models.py:2875, taskboard/strip.py:409 |
| `echo_entry` | `note_failure` | taskboard/history.py:436 |
| `fold_text` | `_fold` | taskboard/models.py:461 |
| `keys_window` | `append_records` | taskboard/history.py:438 |
| `keys_window` | `note_failure` | taskboard/history.py:436 |
| `legend_entries` | `SeatCommands.search` | taskboard/history.py:132, taskboard/views.py:11038 |
| `legend_entries` | `append_records` | taskboard/history.py:438 |
| `legend_entries` | `board_calendar` | taskboard/models.py:2861, taskboard/models.py:2875, taskboard/views.py:3844 |
| `legend_entries` | `note_failure` | taskboard/history.py:436 |
| `migrate_links` | `append_records` | taskboard/history.py:438 |
| `migrate_links` | `note_failure` | taskboard/history.py:436 |
| `present_entries_block` | `_board_cal_for` | taskboard/views.py:8692 |
| `present_entries_block` | `append_records` | taskboard/history.py:438 |
| `present_entries_block` | `board_calendar` | taskboard/views.py:8687 |
| `present_entries_block` | `note_failure` | taskboard/history.py:436 |
| `present_entries_block` | `silent_wd` | taskboard/views.py:8610, taskboard/views.py:8639 |
| `present_entries_data` | `_board_cal_for` | taskboard/views.py:8726 |
| `present_entries_data` | `append_records` | taskboard/history.py:438 |
| `present_entries_data` | `board_calendar` | taskboard/views.py:8721 |
| `present_entries_data` | `note_failure` | taskboard/history.py:436 |
| `present_entries_data` | `silent_wd` | taskboard/views.py:8610 |
| `render_flow` | `SeatCommands.search` | taskboard/history.py:132 |
| `render_flow` | `_flow_cycle_times` | taskboard/views.py:6373 |
| `render_flow` | `_flow_format_median` | taskboard/views.py:6384 |
| `render_flow` | `append_records` | taskboard/history.py:438 |
| `render_flow` | `board_calendar` | taskboard/views.py:6370 |
| `render_flow` | `note_failure` | taskboard/history.py:436 |
| `silent_wd` | `default_calendar` | taskboard/views.py:4373 |
| `stage_gantt` | `_board_cal_for` | taskboard/views.py:5185 |
| `stage_gantt` | `_log_rows` | taskboard/views.py:5186 |
| `stage_gantt` | `_retro_rows` | taskboard/views.py:5190 |
| `stage_gantt` | `_roadblock_rows` | taskboard/views.py:5192 |
| `stage_gantt` | `_thread_lines` | taskboard/views.py:5206 |
| `stage_gantt` | `append_records` | taskboard/history.py:438 |
| `stage_gantt` | `board_calendar` | taskboard/models.py:2861, taskboard/models.py:2875, taskboard/views.py:5184 |
| `stage_gantt` | `note_failure` | taskboard/history.py:436 |

Top-level sites (no marked node above them):

- `SeatCommands.search`: taskboard/modals.py:1419, taskboard/views.py:5291, taskboard/views.py:5292, taskboard/views.py:5297, taskboard/views.py:5299
- `TaskboardApp._cascade_toast`: taskboard/app.py:5814
- `TaskboardApp.action_undo`: taskboard/app.py:2966
- `TaskboardApp.check_action`: taskboard/app.py:4467, taskboard/app.py:4475, taskboard/app.py:4479
- `_board_from_raw`: taskboard/lens.py:135, taskboard/lens.py:95
- `_fold`: taskboard/models.py:496
- `append_records`: taskboard/boards.py:1053, taskboard/boards.py:879, taskboard/models.py:1660
- `board_calendar`: taskboard/app.py:4159, taskboard/modals.py:1769, taskboard/modals.py:464, taskboard/plan_view.py:174, taskboard/plan_view.py:183, taskboard/postmortem_view.py:1054, taskboard/postmortem_view.py:917, taskboard/report_html.py:552, taskboard/tray.py:165
- `compose`: taskboard/app.py:3417, taskboard/app.py:3464
- `echo_entry`: taskboard/app.py:7094, taskboard/app.py:7134, taskboard/app.py:7149
- `keys_window`: taskboard/postmortem_view.py:1094
- `migrate_links`: taskboard/models.py:2312
- `note_failure`: taskboard/history.py:341, taskboard/models.py:1663
- `present_entries_block`: taskboard/views.py:9389, taskboard/views.py:9699, taskboard/views.py:9741
- `present_entries_data`: taskboard/app.py:775
- `render_flow`: taskboard/views.py:10236
- `silent_wd`: taskboard/tray.py:181
- `stage_gantt`: taskboard/views.py:10201

## Graph node without mark (no code yet)

- `taskboard/keymap.py` — `Key`
- `taskboard/views.py` — `_ctx_cal`

## Parameter in code, not an input in graph

- `taskboard/views.py:5148` — parameter `line_map: dict | None` not in graph

## Input type mismatch

- `taskboard/lens.py:232` — `label`: graph `Optional[tuple]` vs code `tuple[str, str] | None`
- `taskboard/views.py:5148` — `today`: graph `date` vs code `date | None`
- `taskboard/views.py:5148` — `search_query`: graph `str` vs code `str | None`

## Parameter unannotated in code (cannot compare)

- `taskboard/history.py:379` — `board_path` has no annotation (graph: `str|Path`)
- `taskboard/history.py:379` — `records` has no annotation (graph: `list[dict]`)
- `taskboard/app.py:3708` — `screen` has no annotation (graph: `Screen`)
- `taskboard/app.py:5680` — `plan` has no annotation (graph: `CascadePlan`)
- `taskboard/lens.py:50` — `raw` has no annotation (graph: `object`)
- `taskboard/lens.py:50` — `path` has no annotation (graph: `str|Path`)
- `taskboard/lens.py:232` — `projects` has no annotation (graph: `list`)
- `taskboard/lens.py:232` — `tasks` has no annotation (graph: `list`)
- `taskboard/lens.py:232` — `phases` has no annotation (graph: `list`)
- `taskboard/lens.py:294` — `srcs` has no annotation (graph: `iterable`)
- `taskboard/lens.py:294` — `open_board_id` has no annotation (graph: `Optional[str]`)
- `taskboard/strip.py:369` — `board` has no annotation (graph: `Board`)
- `taskboard/strip.py:369` — `selection` has no annotation (graph: `Optional[tuple]`)
- `taskboard/views.py:4364` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:4648` — `projs` has no annotation (graph: `list`)
- `taskboard/views.py:4648` — `geo` has no annotation (graph: `object`)
- `taskboard/views.py:4648` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:4648` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:4648` — `cals` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:4774` — `rb` has no annotation (graph: `Roadblock`)
- `taskboard/views.py:4774` — `people` has no annotation (graph: `dict`)
- `taskboard/views.py:4774` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:4833` — `projs` has no annotation (graph: `list`)
- `taskboard/views.py:4833` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:4833` — `people` has no annotation (graph: `dict`)
- `taskboard/views.py:4833` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:4833` — `cals` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:4905` — `projs` has no annotation (graph: `list`)
- `taskboard/views.py:4905` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:4905` — `people` has no annotation (graph: `dict`)
- `taskboard/views.py:4905` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:4905` — `cals` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:4983` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4983` — `project` has no annotation (graph: `Project`)
- `taskboard/views.py:4983` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:5020` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5020` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:5020` — `cal` has no annotation (graph: `Optional[Calendar]`)
- `taskboard/views.py:5148` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:5148` — `sel` has no annotation (graph: `object`)
- `taskboard/views.py:6337` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:6337` — `show_archived` has no annotation (graph: `bool`)
- `taskboard/views.py:6337` — `selected_id` has no annotation (graph: `Optional[str]`)
- `taskboard/views.py:6337` — `today` has no annotation (graph: `Optional[date]`)
- `taskboard/views.py:6337` — `width` has no annotation (graph: `int`)
- `taskboard/views.py:6337` — `height` has no annotation (graph: `int`)
- `taskboard/views.py:6337` — `line_map` has no annotation (graph: `Optional[dict]`)
- `taskboard/views.py:8676` — `project_ids` has no annotation (graph: `iterable`)
- `taskboard/views.py:8713` — `project_ids` has no annotation (graph: `iterable`)
- `taskboard/lens.py:260` — `records` has no annotation (graph: `iterable`)
- `taskboard/views.py:4355` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4355` — `fallback` has no annotation (graph: `Calendar`)

## Default value mismatch

- `taskboard/views.py:5148` — `search_query`: graph default `""` vs code default `None`

## Output type mismatch

- `taskboard/postmortem_view.py:1071` — graph `None` vs code `Text`
- `taskboard/app.py:3708` — graph `None` vs code `Text`
- `taskboard/models.py:2740` — graph `None` vs code `Calendar`
- `taskboard/lens.py:50` — graph `None` vs code `Board`
- `taskboard/lens.py:232` — constructor node: graph `None` vs class `LensBoard`
- `taskboard/lens.py:294` — graph `None` vs code `LensBoard`
- `taskboard/strip.py:369` — graph `None` vs code `Echo`
- `taskboard/views.py:4364` — graph `None` vs code `int`
- `taskboard/views.py:4648` — graph `None` vs code `list[str]`
- `taskboard/views.py:4774` — graph `None` vs code `str`
- `taskboard/views.py:4833` — graph `None` vs code `list[str]`
- `taskboard/views.py:4905` — graph `None` vs code `list[str]`
- `taskboard/views.py:4983` — graph `list[tuple[str,` vs code `list[tuple[str, str]]`
- `taskboard/views.py:5020` — graph `None` vs code `list[str]`
- `taskboard/views.py:5148` — graph `tuple[Text,` vs code `tuple[Text, dict]`
- `taskboard/views.py:6239` — graph `None` vs code `dict[str, tuple[int | None, int]]`
- `taskboard/views.py:6331` — graph `None` vs code `str`
- `taskboard/views.py:6337` — graph `None` vs code `Text`
- `taskboard/views.py:8676` — graph `None` vs code `list[str]`
- `taskboard/views.py:8713` — graph `None` vs code `dict[str, list[str]]`
- `taskboard/views.py:10923` — graph `list[tuple[str,` vs code `list[tuple[str, str]]`
- `taskboard/models.py:2181` — graph `None` vs code `list[LinkChange]`
- `taskboard/models.py:448` — graph `None` vs code `str`
- `taskboard/app.py:3022` — graph `None` vs code `Hits`
- `taskboard/app.py:3191` — graph `None` vs code `bool | None`
- `taskboard/modals.py:4080` — graph `None` vs code `ComposeResult`
- `taskboard/models.py:2731` — graph `None` vs code `Calendar`
- `taskboard/models.py:458` — graph `None` vs code `str`

## Return unannotated in code (cannot compare)

- `taskboard/lens.py:248` — graph `None`, no return annotation
- `taskboard/views.py:4355` — graph `None`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 15 replaced by a later graph: `Key`, `append_records`, `TaskboardApp._counter_text`, `TaskboardApp._cascade_toast`, `LensBoard.__init__`, `_log_rows`, `_roadblock_rows`, `_thread_lines`, `_retro_facts`, `_retro_rows`, `_flow_cycle_times`, `_flow_format_median`, `present_entries_block`, `present_entries_data`, `note_failure`

## Info: graph names the bare container only (loose match)

- `taskboard/views.py:6239` — `intervals`: graph `dict` vs code `dict[str, list[tuple[str, datetime, datetime | None]]]`
- `taskboard/app.py:3191` — `parameters`: graph `tuple` vs code `tuple[object, ...]`
