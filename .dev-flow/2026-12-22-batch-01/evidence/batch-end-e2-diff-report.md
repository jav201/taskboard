# Code-Wire extractor report

- Marks found: 57
- Graph nodes parsed: 60
- Real calls between marked nodes: 100
- Findings: 57 (52 drift, 5 info)
- Ambiguous call resolutions (a name matched several defs): 1199
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 3 |
| Parameter in code, not an input in graph | 2 |
| Input type mismatch | 1 |
| Parameter unannotated in code (cannot compare) | 15 |
| Output type mismatch | 29 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 4 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `ProjectPicker._project_line` | `find_info_tasks` | taskboard/modals.py:2039 |
| `ProjectPicker._project_line` | `project_has_info` | taskboard/modals.py:2036 |
| `ProjectPicker.action_project_info` | `TaskboardApp.open_project_info` | taskboard/modals.py:2094 |
| `SeatCommands._textual` | `TaskboardApp.get_system_commands` | taskboard/app.py:3018 |
| `TaskboardApp._apply_project_info_migration` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp._apply_project_info_migration` | `TaskboardApp._pinfo_place` | taskboard/app.py:8061 |
| `TaskboardApp._apply_project_info_migration` | `TaskboardApp._pinfo_refuse` | taskboard/app.py:8046 |
| `TaskboardApp._apply_project_info_migration` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp._apply_project_info_migration` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp._apply_project_info_migration` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp._apply_project_info_migration` | `migrate_task_to_project_info` | taskboard/app.py:8031 |
| `TaskboardApp._apply_project_info_migration` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp._apply_project_info_migration` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp._pinfo_edit` | `TaskboardApp._save_project_info` | taskboard/app.py:7944 |
| `TaskboardApp._pinfo_migrate_detected` | `TaskboardApp._apply_project_info_migration` | taskboard/app.py:7995 |
| `TaskboardApp._pinfo_migrate_detected` | `TaskboardApp._pinfo_refuse` | taskboard/app.py:7989 |
| `TaskboardApp._pinfo_migrate_detected` | `find_info_tasks` | taskboard/app.py:7987 |
| `TaskboardApp._pinfo_place` | `TaskboardApp._pinfo_close` | taskboard/app.py:7865 |
| `TaskboardApp._save_project_info` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp._save_project_info` | `TaskboardApp._pinfo_place` | taskboard/app.py:7978 |
| `TaskboardApp._save_project_info` | `TaskboardApp._pinfo_refuse` | taskboard/app.py:7963 |
| `TaskboardApp._save_project_info` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp._save_project_info` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp._save_project_info` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp._save_project_info` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp._save_project_info` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.action_cursor` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_cursor` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.action_cursor` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.action_cursor` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.action_cursor` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.action_cursor` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.action_edit` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_edit` | `TaskboardApp._pinfo_edit` | taskboard/app.py:7395 |
| `TaskboardApp.action_edit` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.action_edit` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.action_edit` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.action_edit` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.action_edit` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.action_focus_exit` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp._pinfo_close` | taskboard/app.py:7072 |
| `TaskboardApp.action_focus_exit` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.action_focus_exit` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.action_focus_exit` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.action_focus_exit` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.action_focus_exit` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.action_migrate_task_to_project_info` | `TaskboardApp._apply_project_info_migration` | taskboard/app.py:8019 |
| `TaskboardApp.action_migrate_task_to_project_info` | `TaskboardApp._pinfo_refuse` | taskboard/app.py:8009, taskboard/app.py:8013, taskboard/app.py:8015 |
| `TaskboardApp.action_milestone_toggle` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp._pinfo_migrate_detected` | taskboard/app.py:5227 |
| `TaskboardApp.action_milestone_toggle` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.action_milestone_toggle` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.action_milestone_toggle` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.action_milestone_toggle` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.action_milestone_toggle` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.action_open_url` | `TaskboardApp._pinfo_open_urls` | taskboard/app.py:7610 |
| `TaskboardApp.action_project_info` | `TaskboardApp._pinfo_refuse` | taskboard/app.py:8071, taskboard/app.py:8079 |
| `TaskboardApp.action_project_info` | `TaskboardApp.open_project_info` | taskboard/app.py:8080 |
| `TaskboardApp.action_task_move_board` | `TaskboardApp._pinfo_close` | taskboard/app.py:3363 |
| `TaskboardApp.action_task_move_board` | `TaskboardApp._pinfo_open_images_raw` | taskboard/app.py:5422 |
| `TaskboardApp.action_tray` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_tray` | `TaskboardApp._pinfo_close` | taskboard/app.py:3853 |
| `TaskboardApp.action_undo` | `TaskboardApp._pinfo_place` | taskboard/app.py:6249 |
| `TaskboardApp.action_view` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.action_view` | `TaskboardApp._pinfo_open_url_index` | taskboard/app.py:6464 |
| `TaskboardApp.action_view` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.action_view` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.action_view` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.action_view` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.action_view` | `report_workspace.render` | taskboard/views.py:5966 |
| `TaskboardApp.on_resize` | `TaskboardApp._pinfo_place` | taskboard/app.py:3895 |
| `TaskboardApp.open_project_info` | `TaskboardApp._pinfo_close` | taskboard/app.py:8091 |
| `TaskboardApp.open_project_info` | `TaskboardApp._pinfo_place` | taskboard/app.py:8098 |
| `TaskboardApp.palette_run` | `ProjectPicker.action_project_info` | taskboard/app.py:4504 |
| `TaskboardApp.palette_run` | `TaskboardApp._pinfo_close` | taskboard/app.py:4516 |
| `TaskboardApp.palette_run` | `TaskboardApp.action_project_info` | taskboard/app.py:4504 |
| `TaskboardApp.palette_run` | `TaskboardApp.run_action` | taskboard/app.py:4485, taskboard/app.py:4517 |
| `TaskboardApp.run_action` | `TaskboardApp._pinfo_close` | taskboard/app.py:3882 |
| `TaskboardApp.switch_board` | `Project.from_dict` | taskboard/app.py:1076 |
| `TaskboardApp.switch_board` | `TaskboardApp._pinfo_close` | taskboard/app.py:4041 |
| `TaskboardApp.switch_board` | `_gantt_group_label` | taskboard/views.py:3933 |
| `TaskboardApp.switch_board` | `_stage_gantt_rows` | taskboard/views.py:5211 |
| `TaskboardApp.switch_board` | `band_rule_facts` | taskboard/views.py:7492 |
| `TaskboardApp.switch_board` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `TaskboardApp.switch_board` | `report_workspace.render` | taskboard/views.py:5966 |
| `_embed_info_image` | `_detect_image_mime` | taskboard/report_html.py:106 |
| `_extract_project_info` | `_embed_info_image` | taskboard/report_html.py:123 |
| `_extract_project_info` | `project_has_info` | taskboard/report_html.py:117 |
| `_gantt_group_label` | `project_has_info` | taskboard/views.py:3658 |
| `_project_info_brief` | `safe_data_image` | taskboard/report_deck.py:392 |
| `_stage_gantt_rows` | `_gantt_group_label` | taskboard/views.py:3933 |
| `_stage_gantt_rows` | `band_rule_facts` | taskboard/views.py:7492 |
| `_stage_gantt_rows` | `project_has_info` | taskboard/views.py:4540 |
| `_stage_gantt_rows` | `report_deck._project_slide` | taskboard/report_deck.py:588 |
| `_stage_gantt_rows` | `report_workspace.render` | taskboard/views.py:5966 |
| `band_rule_facts` | `_band_facts` | taskboard/views.py:7359, taskboard/views.py:7384 |
| `band_rule_facts` | `project_has_info` | taskboard/views.py:7373 |
| `render_links_text` | `short_host` | taskboard/project_info_view.py:100 |
| `report_deck._project_slide` | `_project_info_brief` | taskboard/report_deck.py:424 |
| `report_html.extract` | `_extract_project_info` | taskboard/report_html.py:230 |

Top-level sites (no marked node above them):

- `Board._to_dict`: taskboard/models.py:1713, taskboard/models.py:1714, taskboard/team_sync.py:157
- `Project.from_dict`: taskboard/lens.py:58, taskboard/lens.py:64, taskboard/models.py:1627, taskboard/models.py:1633, taskboard/team_sync.py:221, taskboard/team_sync.py:279, taskboard/team_sync.py:295
- `ProjectPicker._project_line`: taskboard/modals.py:2054
- `ProjectPicker.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `SeatCommands._textual`: taskboard/app.py:3025, taskboard/app.py:3039
- `TaskboardApp.action_undo`: taskboard/app.py:2971
- `TaskboardApp.action_view`: taskboard/app.py:3972, taskboard/app.py:7760
- `TaskboardApp.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.switch_board`: prototypes/backlog_round/proto.py:191, prototypes/multi_board/mb_proto.py:349, prototypes/multi_board/mb_proto.py:364, prototypes/multi_board/mb_proto.py:625, prototypes/multi_board/mb_proto.py:639, prototypes/multi_board/mb_proto.py:751, prototypes/people_round/proto.py:304, taskboard/app.py:1122, taskboard/app.py:3951, taskboard/app.py:922, taskboard/app.py:950
- `_gantt_group_label`: prototypes/milestone_row/proto.py:352
- `_refusal`: taskboard/boards.py:681
- `band_rule_facts`: taskboard/views.py:11125
- `find_info_tasks`: taskboard/project_info_view.py:272
- `format_drawer_header`: taskboard/project_info_view.py:268
- `format_drawer_stats`: taskboard/project_info_view.py:269
- `format_mig_banner`: taskboard/project_info_view.py:274
- `move_project`: taskboard/app.py:6990, taskboard/modals.py:2214
- `project_has_info`: taskboard/project_info_view.py:232
- `render_image_halfblock`: taskboard/project_info_view.py:152
- `render_links_text`: taskboard/project_info_view.py:286
- `report_html.extract`: taskboard/__main__.py:214, taskboard/app.py:4591, taskboard/app.py:768, taskboard/app.py:8113
- `report_workspace.render`: prototypes/capture.py:49, prototypes/next_level/proto.py:58, prototypes/present_portfolio/app_capture.py:101, prototypes/present_rulers/legend_proto.py:65, prototypes/verify_language.py:11161, prototypes/verify_language.py:11899, prototypes/verify_language.py:11974, prototypes/verify_language.py:12037, prototypes/verify_language.py:12770, prototypes/verify_language.py:7817, prototypes/verify_language.py:7830, prototypes/verify_variants.py:97, taskboard/app.py:789, taskboard/report_html.py:709
- `short_host`: taskboard/project_info_view.py:146, taskboard/project_info_view.py:223

## Graph node without mark (no code yet)

- `taskboard/project_info_view.py` — `ProjectInfoDrawer`
- `taskboard/project_info_view.py` — `ProjectInfoEditModal`
- `taskboard/project_info_view.py` — `MigrateInfoModal`

## Parameter in code, not an input in graph

- `taskboard/boards.py:704` — parameter `src_team: None` not in graph
- `taskboard/boards.py:704` — parameter `dst_team: None` not in graph

## Input type mismatch

- `taskboard/app.py:3885` — `event`: graph `Resize` vs code `events.Resize`

## Parameter unannotated in code (cannot compare)

- `taskboard/models.py:1650` — `item` has no annotation (graph: `object`)
- `taskboard/boards.py:704` — `src` has no annotation (graph: `Board`)
- `taskboard/boards.py:704` — `dst` has no annotation (graph: `Board`)
- `taskboard/boards.py:704` — `pid` has no annotation (graph: `str`)
- `taskboard/boards.py:704` — `mine` has no annotation (graph: `list`)
- `taskboard/models.py:1164` — `project` has no annotation (graph: `object`)
- `taskboard/views.py:4474` — `projs` has no annotation (graph: `list`)
- `taskboard/views.py:4474` — `board` has no annotation (graph: `Board`)
- `taskboard/views.py:4474` — `geo` has no annotation (graph: `object`)
- `taskboard/views.py:4474` — `sel` has no annotation (graph: `object`)
- `taskboard/app.py:3866` — `action` has no annotation (graph: `object`)
- `taskboard/app.py:3866` — `default_namespace` has no annotation (graph: `Optional[object]`)
- `taskboard/app.py:3866` — `namespaces` has no annotation (graph: `Optional[object]`)
- `taskboard/app.py:7857` — `size` has no annotation (graph: `Optional[Size]`)
- `taskboard/report_html.py:114` — `p` has no annotation (graph: `Optional[Project]`)

## Output type mismatch

- `taskboard/models.py:1121` — graph `None` vs code `'Project'`
- `taskboard/models.py:1650` — graph `None` vs code `dict`
- `taskboard/boards.py:704` — graph `None` vs code `str | None`
- `taskboard/boards.py:793` — graph `None` vs code `tuple[Board, list[str]]`
- `taskboard/models.py:1164` — graph `None` vs code `bool`
- `taskboard/models.py:1177` — graph `None` vs code `list['Task']`
- `taskboard/models.py:1197` — graph `None` vs code `MigrateResult`
- `taskboard/views.py:7244` — graph `None` vs code `list[tuple]`
- `taskboard/views.py:7349` — graph `None` vs code `tuple[list[tuple], bool]`
- `taskboard/views.py:3639` — graph `None` vs code `str`
- `taskboard/views.py:4474` — graph `None` vs code `list[str]`
- `taskboard/modals.py:2010` — graph `None` vs code `ComposeResult`
- `taskboard/modals.py:2025` — graph `None` vs code `Text`
- `taskboard/app.py:3263` — graph `None` vs code `ComposeResult`
- `taskboard/app.py:3866` — graph `None` vs code `bool`
- `taskboard/project_info_view.py:45` — graph `None` vs code `str`
- `taskboard/project_info_view.py:90` — graph `None` vs code `Text`
- `taskboard/project_info_view.py:104` — graph `None` vs code `Text`
- `taskboard/project_info_view.py:52` — graph `None` vs code `Text`
- `taskboard/project_info_view.py:65` — graph `None` vs code `Text`
- `taskboard/project_info_view.py:77` — graph `None` vs code `Text`
- `taskboard/report_html.py:192` — graph `None` vs code `dict`
- `taskboard/report_workspace.py:1175` — graph `None` vs code `str`
- `taskboard/report_deck.py:411` — graph `None` vs code `str`
- `taskboard/report_html.py:52` — graph `None` vs code `str | None`
- `taskboard/report_html.py:71` — graph `None` vs code `dict`
- `taskboard/report_html.py:114` — graph `None` vs code `dict | None`
- `taskboard/report_deck.py:49` — graph `None` vs code `str | None`
- `taskboard/report_deck.py:376` — graph `None` vs code `str`

## Return unannotated in code (cannot compare)

- `taskboard/app.py:3015` — graph `None`, no return annotation
- `taskboard/app.py:4519` — graph `None`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 21 replaced by a later graph: `Project.from_dict`, `Board._to_dict`, `_refusal`, `move_project`, `_band_facts`, `band_rule_facts`, `_gantt_group_label`, `_stage_gantt_rows`, `ProjectPicker.compose`, `ProjectPicker._project_line`, `TaskboardApp.palette_run`, `TaskboardApp.compose`, `TaskboardApp.open_project_info`, `TaskboardApp.action_undo`, `TaskboardApp.action_focus_exit`, `TaskboardApp.action_tray`, `TaskboardApp.run_action`, `TaskboardApp.on_resize`, `report_html.extract`, `report_workspace.render`, `report_deck._project_slide`

## Info: graph names the bare container only (loose match)

- `taskboard/boards.py:793` — `names`: graph `tuple` vs code `tuple[str, str]`
- `taskboard/project_info_view.py:90` — `urls`: graph `list` vs code `list[str]`
- `taskboard/report_html.py:71` — `budget`: graph `list` vs code `list[int]`
- `taskboard/report_html.py:114` — `budget`: graph `list` vs code `list[int]`
