# Code-Wire extractor report

- Marks found: 50
- Graph nodes parsed: 51
- Real calls between marked nodes: 72
- Findings: 290 (263 drift, 27 info)
- Ambiguous call resolutions (a name matched several defs): 1
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` and `tuple[A, B]` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is import-scoped (`f()`, `Class()` -> `__init__`, `self.m()` / `cls.m()`, imported modules/dotted chains/symbols/re-exports, constructors/classmethods, and bare function or class value refs; unknown instance `x.m()` falls back only to marked methods, same-file/imported first). Unannotated code parameters and non-constructor returns are reported as non-blocking info by default (pass `--strict-types` to enforce as drift). Line numbers reflect the marked tree. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 1 |
| Input in graph, not a parameter in code | 2 |
| Parameter in code, not an input in graph | 206 |
| Input type mismatch | 27 |
| Default value mismatch | 24 |
| Output type mismatch | 3 |
| Info: parameter unannotated in code (use `--strict-types` to enforce) | 13 |
| Info: return unannotated in code (use `--strict-types` to enforce) | 1 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 12 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `BoardView.on_click` | `TaskboardApp._board_click` | taskboard/app.py:144 |
| `BoardView.on_click` | `TaskboardApp._board_context_menu` | taskboard/app.py:150 |
| `BoardView.on_leave` | `TaskboardApp._board_hover_clear` | taskboard/app.py:162 |
| `BoardView.on_mouse_move` | `TaskboardApp._board_hover` | taskboard/app.py:158 |
| `CalendarModal.on_click` | `CalendarModal._title_text` | taskboard/modals.py:425, taskboard/modals.py:488 |
| `CalendarModal.on_click` | `calendar_day_at` | taskboard/modals.py:472 |
| `CalendarModal.on_click` | `calendar_month_arrow_at` | taskboard/modals.py:488 |
| `KeyBar.on_click` | `bar_hit_map` | taskboard/keymap.py:579 |
| `StatusLine.clear` | `StatusLine._paint` | taskboard/ribbon.py:194 |
| `StatusLine.on_click` | `undo_suffix_span` | taskboard/ribbon.py:209 |
| `StatusLine.set_hover` | `StatusLine._paint` | taskboard/ribbon.py:174 |
| `StatusLine.show` | `StatusLine._paint` | taskboard/ribbon.py:187 |
| `TaskboardApp._board_click` | `StatusLine._paint` | taskboard/app.py:3780 |
| `TaskboardApp._board_click` | `StatusLine.show` | taskboard/app.py:4137 |
| `TaskboardApp._board_click` | `TaskboardApp._clear_outcome` | taskboard/app.py:4122 |
| `TaskboardApp._board_click` | `TaskboardApp.refresh_view` | taskboard/app.py:3511, taskboard/app.py:3648, taskboard/app.py:4036, taskboard/app.py:4132, taskboard/app.py:5597, taskboard/app.py:6675, taskboard/app.py:6695, taskboard/app.py:6705, taskboard/app.py:6716, taskboard/app.py:6750, taskboard/app.py:6858, taskboard/app.py:6964, taskboard/app.py:6972, taskboard/app.py:7013, taskboard/app.py:7073, taskboard/app.py:7163, taskboard/app.py:7168, taskboard/app.py:7173, taskboard/app.py:7206, taskboard/app.py:7329 |
| `TaskboardApp._board_click` | `TaskboardApp.say_outcome` | taskboard/app.py:4221, taskboard/app.py:7178 |
| `TaskboardApp._board_click` | `hit_at` | taskboard/app.py:6658 |
| `TaskboardApp._board_context_menu` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6572 |
| `TaskboardApp._board_context_menu` | `TaskboardApp._context_menu_items` | taskboard/app.py:6569 |
| `TaskboardApp._board_context_menu` | `TaskboardApp.refresh_view` | taskboard/app.py:6578 |
| `TaskboardApp._board_context_menu` | `hit_at` | taskboard/app.py:6563 |
| `TaskboardApp._board_hover` | `StatusLine.set_hover` | taskboard/app.py:6611, taskboard/app.py:6643 |
| `TaskboardApp._board_hover` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6600 |
| `TaskboardApp._board_hover` | `hit_at` | taskboard/app.py:6602 |
| `TaskboardApp._board_hover_clear` | `StatusLine.set_hover` | taskboard/app.py:6594 |
| `TaskboardApp._board_wheel` | `TaskboardApp.refresh_view` | taskboard/app.py:5055, taskboard/app.py:5062, taskboard/app.py:5068, taskboard/app.py:5074 |
| `TaskboardApp._clear_outcome` | `StatusLine.clear` | taskboard/app.py:4503 |
| `TaskboardApp.refresh_view` | `StatusLine._paint` | taskboard/app.py:3780 |
| `TaskboardApp.refresh_view` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6454 |
| `TaskboardApp.refresh_view` | `render_view` | taskboard/app.py:6426 |
| `TaskboardApp.say_outcome` | `StatusLine._paint` | taskboard/app.py:3780 |
| `TaskboardApp.say_outcome` | `StatusLine.show` | taskboard/app.py:4489 |
| `Viewport.on_mouse_scroll_down` | `TaskboardApp._board_wheel` | taskboard/app.py:188 |
| `Viewport.on_mouse_scroll_up` | `TaskboardApp._board_wheel` | taskboard/app.py:182 |
| `_focus_cards` | `_add_hit` | taskboard/views.py:5716 |
| `_focus_images` | `_add_hit` | taskboard/views.py:6351, taskboard/views.py:6364 |
| `_focus_inspector` | `_add_hit` | taskboard/views.py:6296, taskboard/views.py:6298 |
| `_focus_review` | `_add_hit` | taskboard/views.py:6052, taskboard/views.py:6055 |
| `_focus_stale` | `_focus_tiles` | taskboard/views.py:6083 |
| `_focus_tiles` | `_add_hit` | taskboard/views.py:5934 |
| `_gantt_frame` | `_add_hit` | taskboard/views.py:3988, taskboard/views.py:4208, taskboard/views.py:4210, taskboard/views.py:4212 |
| `_gantt_frame` | `_shift_hit_map` | taskboard/views.py:4234 |
| `_grid_render` | `_add_hit` | taskboard/views.py:1415 |
| `_kanban_grouped` | `_add_hit` | taskboard/views.py:7705, taskboard/views.py:7707, taskboard/views.py:7798 |
| `_kanban_lanes` | `_add_hit` | taskboard/views.py:8051, taskboard/views.py:8129 |
| `_kanban_matrix` | `_add_hit` | taskboard/views.py:7948, taskboard/views.py:7953 |
| `render_chainmap` | `StatusLine.clear` | taskboard/views.py:8521 |
| `render_chainmap` | `_add_hit` | taskboard/views.py:8662, taskboard/views.py:8670 |
| `render_focus` | `_focus_cards` | taskboard/views.py:6416 |
| `render_focus` | `_focus_images` | taskboard/views.py:6410 |
| `render_focus` | `_focus_inspector` | taskboard/views.py:6407 |
| `render_focus` | `_focus_review` | taskboard/views.py:6390 |
| `render_focus` | `_focus_stale` | taskboard/views.py:6395 |
| `render_focus` | `_focus_tiles` | taskboard/views.py:6413 |
| `render_gantt` | `_gantt_frame` | taskboard/views.py:3890 |
| `render_kanban` | `_kanban_grouped` | taskboard/views.py:8152 |
| `render_kanban` | `_kanban_lanes` | taskboard/views.py:8148 |
| `render_kanban` | `_kanban_matrix` | taskboard/views.py:8145 |
| `render_setup` | `_add_hit` | taskboard/views.py:10924, taskboard/views.py:10928 |
| `render_swimlanes` | `_add_hit` | taskboard/views.py:2136 |
| `render_swimlanes` | `_grid_render` | taskboard/views.py:2086 |
| `render_view` | `_add_hit` | taskboard/views.py:10579 |
| `render_view` | `_shift_hit_map` | taskboard/views.py:10506, taskboard/views.py:10528, taskboard/views.py:10548 |
| `render_view` | `render_chainmap` | taskboard/views.py:10560 |
| `render_view` | `render_focus` | taskboard/views.py:10492 |
| `render_view` | `render_gantt` | taskboard/views.py:10541, taskboard/views.py:10551 |
| `render_view` | `render_kanban` | taskboard/views.py:10499, taskboard/views.py:10509 |
| `render_view` | `render_setup` | taskboard/views.py:10572 |
| `render_view` | `render_swimlanes` | taskboard/views.py:10556, taskboard/views.py:10575 (ref) |
| `render_view` | `stage_gantt` | taskboard/views.py:10517 |
| `stage_gantt` | `_add_hit` | taskboard/views.py:5337, taskboard/views.py:5402, taskboard/views.py:5409 |

Top-level sites (no marked node above them):

- `CalendarModal._title_text`: taskboard/modals.py:399
- `StatusLine._paint`: taskboard/app.py:1481, taskboard/ribbon.py:177, taskboard/ribbon.py:180, taskboard/ribbon.py:285, taskboard/ribbon.py:329
- `StatusLine.clear`: .fast-dev-flow/probes/_probe_cost.py:21, .fast-dev-flow/probes/_probe_identity.py:21, prototypes/build_languages_html.py:100, prototypes/build_languages_html.py:94, prototypes/capture_round/proto.py:1239, prototypes/capture_round/proto.py:1241, prototypes/capture_round/proto.py:394, prototypes/milestone_marks/proto.py:920, prototypes/milestone_marks/proto.py:969, prototypes/milestone_marks/proto.py:973, prototypes/milestone_row/proto.py:148, prototypes/milestone_row/proto.py:307, prototypes/people_round/proto.py:1092, prototypes/verify_language.py:5670, prototypes/verify_language.py:5671, prototypes/verify_language.py:5698, prototypes/verify_language.py:5703, prototypes/verify_language.py:6521, taskboard/marks.py:63, taskboard/people.py:120, taskboard/plan_view.py:910, taskboard/postmortem_view.py:1052
- `StatusLine.show`: taskboard/plan_view.py:915
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/multi_board/app_capture.py:66, prototypes/present_portfolio/app_capture.py:330, prototypes/present_portfolio/app_capture.py:367, prototypes/present_rulers/app_capture.py:216, prototypes/present_rulers/legend_proto.py:95, prototypes/present_views/app_capture.py:141, prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._clear_outcome`: taskboard/app.py:6206, taskboard/app.py:6376
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:1429, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, prototypes/people_round/proto.py:1068, taskboard/app.py:1006, taskboard/app.py:1035, taskboard/app.py:135, taskboard/app.py:1568, taskboard/app.py:1586, taskboard/app.py:178, taskboard/app.py:2612, taskboard/app.py:2666, taskboard/app.py:2864, taskboard/app.py:2918, taskboard/app.py:3415, taskboard/app.py:3489, taskboard/app.py:3518, taskboard/app.py:3542, taskboard/app.py:4190, taskboard/app.py:4345, taskboard/app.py:4371, taskboard/app.py:4470, taskboard/app.py:4751, taskboard/app.py:5089, taskboard/app.py:5095, taskboard/app.py:5101, taskboard/app.py:5163, taskboard/app.py:5224, taskboard/app.py:5231, taskboard/app.py:5286, taskboard/app.py:5313, taskboard/app.py:5377, taskboard/app.py:5448, taskboard/app.py:5460, taskboard/app.py:5740, taskboard/app.py:5747, taskboard/app.py:5931, taskboard/app.py:5938, taskboard/app.py:5986, taskboard/app.py:6006, taskboard/app.py:6057, taskboard/app.py:6757, taskboard/app.py:6831, taskboard/app.py:6937, taskboard/app.py:6956, taskboard/app.py:7085, taskboard/app.py:7099, taskboard/app.py:7114, taskboard/app.py:7120, taskboard/app.py:7130, taskboard/app.py:7136, taskboard/app.py:7145, taskboard/app.py:7222, taskboard/app.py:7245, taskboard/app.py:7254, taskboard/app.py:7263, taskboard/app.py:7312, taskboard/app.py:7367, taskboard/app.py:7391, taskboard/app.py:7397, taskboard/app.py:7421, taskboard/app.py:7479, taskboard/app.py:7491, taskboard/app.py:7616, taskboard/app.py:7623, taskboard/app.py:7656, taskboard/app.py:7788, taskboard/app.py:7818, taskboard/app.py:7844, taskboard/app.py:7895, taskboard/app.py:7899, taskboard/app.py:8077, taskboard/app.py:8274, taskboard/app.py:8354, taskboard/app.py:8430, taskboard/app.py:8434, taskboard/modals.py:2393, taskboard/modals.py:2513, taskboard/modals.py:2529, taskboard/modals.py:3872
- `TaskboardApp.say_outcome`: taskboard/app.py:4182, taskboard/app.py:5168, taskboard/app.py:5267, taskboard/app.py:5270, taskboard/app.py:5316, taskboard/app.py:5323, taskboard/app.py:5449, taskboard/app.py:5461, taskboard/app.py:5762, taskboard/app.py:6163, taskboard/app.py:6185, taskboard/app.py:6226, taskboard/app.py:6303, taskboard/app.py:6374, taskboard/app.py:8277, taskboard/app.py:8357
- `_focus_tiles`: prototypes/next_level/proto.py:409
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:11347, taskboard/views.py:11535
- `render_gantt`: prototypes/capture_gantt_shipped.py:39, prototypes/next_level/capture.py:100 (ref), prototypes/next_level/proto.py:209
- `render_kanban`: prototypes/edit_modal/measure_real.py:77, prototypes/kanban_priority/proto.py:202, prototypes/next_level/capture.py:85, prototypes/next_level/capture.py:97 (ref), prototypes/next_level/proto.py:258
- `render_swimlanes`: .fast-dev-flow/probes/_probe_cost.py:75, .fast-dev-flow/probes/_probe_identity.py:69
- `render_view`: .fast-dev-flow/probes/_probe_collision.py:33, .fast-dev-flow/probes/_probe_gantt.py:37, .fast-dev-flow/probes/_probe_premises.py:62, prototypes/kanban_ideas/proto.py:39

## Graph node without mark (no code yet)

- `taskboard/modals.py` — `ContextMenu`

## Input in graph, not a parameter in code

- `taskboard/views.py:5945` — graph input `base_y` not a parameter of `_focus_review`
- `taskboard/app.py:160` — graph input `event` not a parameter of `BoardView.on_leave`

## Parameter in code, not an input in graph

- `taskboard/views.py:1274` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:1274` — parameter `y: int` not in graph
- `taskboard/views.py:1274` — parameter `x0: int` not in graph
- `taskboard/views.py:1274` — parameter `x1: int` not in graph
- `taskboard/views.py:1274` — parameter `kind: str` not in graph
- `taskboard/views.py:1284` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:1284` — parameter `delta: int` not in graph
- `taskboard/views.py:1312` — parameter `hit_map: None` not in graph
- `taskboard/views.py:1312` — parameter `x: None` not in graph
- `taskboard/views.py:10473` — parameter `mode: None` not in graph
- `taskboard/views.py:10473` — parameter `board: None` not in graph
- `taskboard/views.py:10473` — parameter `show_archived: None` not in graph
- `taskboard/views.py:10473` — parameter `selected_id: None` not in graph
- `taskboard/views.py:10473` — parameter `today: None` not in graph
- `taskboard/views.py:10473` — parameter `width: None` not in graph
- `taskboard/views.py:10473` — parameter `height: None` not in graph
- `taskboard/views.py:10473` — parameter `line_map: None` not in graph
- `taskboard/views.py:10473` — parameter `presentation: None` not in graph
- `taskboard/views.py:10473` — parameter `tick: None` not in graph
- `taskboard/views.py:10473` — parameter `kanban_sort: None` not in graph
- `taskboard/views.py:10473` — parameter `kanban_group: None` not in graph
- `taskboard/views.py:10473` — parameter `kanban_collapsed: None` not in graph
- `taskboard/views.py:10473` — parameter `kanban_focus: None` not in graph
- `taskboard/views.py:10473` — parameter `gantt_focus: None` not in graph
- `taskboard/views.py:10473` — parameter `gantt_previous: None` not in graph
- `taskboard/views.py:10473` — parameter `lanes_presentation: None` not in graph
- `taskboard/views.py:10473` — parameter `focus_presentation: None` not in graph
- `taskboard/views.py:10473` — parameter `gantt_presentation: str` not in graph
- `taskboard/views.py:10473` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:10473` — parameter `team_state: TeamState | None` not in graph
- `taskboard/views.py:10473` — parameter `team_filter: str` not in graph
- `taskboard/views.py:10473` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10473` — parameter `stage_sel: tuple | None` not in graph
- `taskboard/views.py:10473` — parameter `stage_rows: dict | None` not in graph
- `taskboard/views.py:2071` — parameter `board: None` not in graph
- `taskboard/views.py:2071` — parameter `show_archived: None` not in graph
- `taskboard/views.py:2071` — parameter `selected_id: None` not in graph
- `taskboard/views.py:2071` — parameter `today: None` not in graph
- `taskboard/views.py:2071` — parameter `width: None` not in graph
- `taskboard/views.py:2071` — parameter `height: None` not in graph
- `taskboard/views.py:2071` — parameter `line_map: None` not in graph
- `taskboard/views.py:2071` — parameter `tick: None` not in graph
- `taskboard/views.py:2071` — parameter `presentation: None` not in graph
- `taskboard/views.py:1355` — parameter `board: Board` not in graph
- `taskboard/views.py:1355` — parameter `show_archived: bool` not in graph
- `taskboard/views.py:1355` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:1355` — parameter `today: date` not in graph
- `taskboard/views.py:1355` — parameter `width: int` not in graph
- `taskboard/views.py:1355` — parameter `height: int` not in graph
- `taskboard/views.py:1355` — parameter `sweep: float` not in graph
- `taskboard/views.py:1355` — parameter `line_map: dict[str, int] | None` not in graph
- `taskboard/views.py:3883` — parameter `board: None` not in graph
- `taskboard/views.py:3883` — parameter `show_archived: None` not in graph
- `taskboard/views.py:3883` — parameter `selected_id: None` not in graph
- `taskboard/views.py:3883` — parameter `today: None` not in graph
- `taskboard/views.py:3883` — parameter `width: None` not in graph
- `taskboard/views.py:3883` — parameter `height: None` not in graph
- `taskboard/views.py:3883` — parameter `line_map: None` not in graph
- `taskboard/views.py:3883` — parameter `tick: None` not in graph
- `taskboard/views.py:3883` — parameter `focus: str | None` not in graph
- `taskboard/views.py:3883` — parameter `previous: str | None` not in graph
- `taskboard/views.py:3883` — parameter `staged_hint: bool` not in graph
- `taskboard/views.py:3905` — parameter `board: None` not in graph
- `taskboard/views.py:3905` — parameter `show_archived: None` not in graph
- `taskboard/views.py:3905` — parameter `selected_id: None` not in graph
- `taskboard/views.py:3905` — parameter `today: None` not in graph
- `taskboard/views.py:3905` — parameter `width: None` not in graph
- `taskboard/views.py:3905` — parameter `height: None` not in graph
- `taskboard/views.py:3905` — parameter `line_map: None` not in graph
- `taskboard/views.py:3905` — parameter `tick: None` not in graph
- `taskboard/views.py:3905` — parameter `focus: str | None` not in graph
- `taskboard/views.py:3905` — parameter `previous: str | None` not in graph
- `taskboard/views.py:3905` — parameter `pinned_id: str | None` not in graph
- `taskboard/views.py:3905` — parameter `done_rows: bool` not in graph
- `taskboard/views.py:3905` — parameter `staged_hint: bool` not in graph
- `taskboard/views.py:5291` — parameter `board: None` not in graph
- `taskboard/views.py:5291` — parameter `scope: StageScope` not in graph
- `taskboard/views.py:5291` — parameter `sel: None` not in graph
- `taskboard/views.py:5291` — parameter `today: date | None` not in graph
- `taskboard/views.py:5291` — parameter `width: int` not in graph
- `taskboard/views.py:5291` — parameter `height: int` not in graph
- `taskboard/views.py:5291` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:5291` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:8137` — parameter `board: None` not in graph
- `taskboard/views.py:8137` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8137` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8137` — parameter `today: None` not in graph
- `taskboard/views.py:8137` — parameter `width: None` not in graph
- `taskboard/views.py:8137` — parameter `height: None` not in graph
- `taskboard/views.py:8137` — parameter `line_map: None` not in graph
- `taskboard/views.py:8137` — parameter `presentation: None` not in graph
- `taskboard/views.py:8137` — parameter `sort: None` not in graph
- `taskboard/views.py:8137` — parameter `group: None` not in graph
- `taskboard/views.py:8137` — parameter `collapsed: None` not in graph
- `taskboard/views.py:8137` — parameter `focus: None` not in graph
- `taskboard/views.py:7654` — parameter `board: None` not in graph
- `taskboard/views.py:7654` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7654` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7654` — parameter `today: None` not in graph
- `taskboard/views.py:7654` — parameter `w: None` not in graph
- `taskboard/views.py:7654` — parameter `height: None` not in graph
- `taskboard/views.py:7654` — parameter `line_map: None` not in graph
- `taskboard/views.py:7654` — parameter `sort: None` not in graph
- `taskboard/views.py:7654` — parameter `group: None` not in graph
- `taskboard/views.py:7654` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7654` — parameter `focus: None` not in graph
- `taskboard/views.py:7996` — parameter `board: None` not in graph
- `taskboard/views.py:7996` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7996` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7996` — parameter `today: None` not in graph
- `taskboard/views.py:7996` — parameter `w: None` not in graph
- `taskboard/views.py:7996` — parameter `height: None` not in graph
- `taskboard/views.py:7996` — parameter `line_map: None` not in graph
- `taskboard/views.py:7996` — parameter `sort: None` not in graph
- `taskboard/views.py:7996` — parameter `group: None` not in graph
- `taskboard/views.py:7996` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7996` — parameter `focus: None` not in graph
- `taskboard/views.py:7898` — parameter `board: None` not in graph
- `taskboard/views.py:7898` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7898` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7898` — parameter `today: None` not in graph
- `taskboard/views.py:7898` — parameter `w: None` not in graph
- `taskboard/views.py:7898` — parameter `height: None` not in graph
- `taskboard/views.py:7898` — parameter `line_map: None` not in graph
- `taskboard/views.py:6371` — parameter `board: None` not in graph
- `taskboard/views.py:6371` — parameter `show_archived: None` not in graph
- `taskboard/views.py:6371` — parameter `selected_id: None` not in graph
- `taskboard/views.py:6371` — parameter `today: None` not in graph
- `taskboard/views.py:6371` — parameter `width: None` not in graph
- `taskboard/views.py:6371` — parameter `height: None` not in graph
- `taskboard/views.py:6371` — parameter `line_map: None` not in graph
- `taskboard/views.py:6371` — parameter `presentation: None` not in graph
- `taskboard/views.py:5755` — parameter `board: Board` not in graph
- `taskboard/views.py:5755` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5755` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5755` — parameter `today: date` not in graph
- `taskboard/views.py:5755` — parameter `inner: int` not in graph
- `taskboard/views.py:5755` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5755` — parameter `show_project_headers: bool` not in graph
- `taskboard/views.py:5755` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:5681` — parameter `board: Board` not in graph
- `taskboard/views.py:5681` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5681` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5681` — parameter `today: date` not in graph
- `taskboard/views.py:5681` — parameter `inner: int` not in graph
- `taskboard/views.py:5681` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5681` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:5945` — parameter `board: Board` not in graph
- `taskboard/views.py:5945` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5945` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5945` — parameter `today: date` not in graph
- `taskboard/views.py:5945` — parameter `inner: int` not in graph
- `taskboard/views.py:5945` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5945` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6061` — parameter `board: Board` not in graph
- `taskboard/views.py:6061` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6061` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6061` — parameter `today: date` not in graph
- `taskboard/views.py:6061` — parameter `inner: int` not in graph
- `taskboard/views.py:6061` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6254` — parameter `board: Board` not in graph
- `taskboard/views.py:6254` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6254` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6254` — parameter `today: date` not in graph
- `taskboard/views.py:6254` — parameter `inner: int` not in graph
- `taskboard/views.py:6254` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6254` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6329` — parameter `board: Board` not in graph
- `taskboard/views.py:6329` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6329` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6329` — parameter `today: date` not in graph
- `taskboard/views.py:6329` — parameter `inner: int` not in graph
- `taskboard/views.py:6329` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6329` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:8512` — parameter `board: None` not in graph
- `taskboard/views.py:8512` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8512` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8512` — parameter `today: None` not in graph
- `taskboard/views.py:8512` — parameter `width: None` not in graph
- `taskboard/views.py:8512` — parameter `height: None` not in graph
- `taskboard/views.py:8512` — parameter `line_map: None` not in graph
- `taskboard/views.py:10682` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10682` — parameter `board: None` not in graph
- `taskboard/views.py:10682` — parameter `width: int` not in graph
- `taskboard/views.py:10682` — parameter `height: int` not in graph
- `taskboard/views.py:10682` — parameter `team_state: TeamState | None` not in graph
- `taskboard/keymap.py:523` — parameter `width: int` not in graph
- `taskboard/keymap.py:523` — parameter `view: str` not in graph
- `taskboard/app.py:3116` — parameter `board_path: str | Path | None` not in graph
- `taskboard/app.py:3116` — parameter `team_sync_interval: float` not in graph
- `taskboard/app.py:6645` — parameter `x: int` not in graph
- `taskboard/app.py:6645` — parameter `y: int` not in graph
- `taskboard/ribbon.py:53` — parameter `text: str` not in graph
- `taskboard/ribbon.py:53` — parameter `undo: bool` not in graph
- `taskboard/ribbon.py:182` — parameter `text: str` not in graph
- `taskboard/modals.py:170` — parameter `year: int` not in graph
- `taskboard/modals.py:170` — parameter `month: int` not in graph
- `taskboard/modals.py:170` — parameter `x: None` not in graph
- `taskboard/modals.py:189` — parameter `title_plain: str` not in graph
- `taskboard/modals.py:189` — parameter `x: None` not in graph
- `taskboard/app.py:160` — parameter `_event: events.Leave` not in graph
- `taskboard/app.py:4480` — parameter `text: str` not in graph
- `taskboard/app.py:6558` — parameter `x: int` not in graph
- `taskboard/app.py:6558` — parameter `y: int` not in graph
- `taskboard/app.py:6558` — parameter `screen_x: int` not in graph
- `taskboard/app.py:6596` — parameter `x: int` not in graph

## Input type mismatch

- `taskboard/views.py:1284` — `min_y`: graph `Optional[dict] hit_map, int delta, int` vs code `int`
- `taskboard/views.py:10473` — `hit_map`: graph `str mode, Board board, bool show_archived, Optional[str] selected_id, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:1355` — `hit_map`: graph `Board board, bool show_archived, Optional[str] selected_id, date today, int width, int height, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5291` — `hit_map`: graph `Board board, StageScope scope, Any sel, Optional[date] today, int width, int height, Optional[str] search_query, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5755` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, bool show_project_headers, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:5681` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6061` — `hit_map`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:6254` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6329` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:10682` — `hit_map`: graph `Optional[dict] setup_state, Board board, int width, int height, Optional[TeamState] team_state, Optional[dict]` vs code `dict | None`
- `taskboard/keymap.py:523` — `layer`: graph `int width, str view, str` vs code `str`
- `taskboard/keymap.py:566` — `event`: graph `Click` vs code `events.Click`
- `taskboard/app.py:3116` — `registry`: graph `TaskboardApp self, Any board_path, float team_sync_interval, Any` vs code `Registry | None`
- `taskboard/app.py:137` — `event`: graph `BoardView self, Click` vs code `events.Click`
- `taskboard/app.py:6645` — `chain`: graph `TaskboardApp self, int x, int y, int` vs code `int`
- `taskboard/app.py:180` — `event`: graph `MouseScrollUp` vs code `events.MouseScrollUp`
- `taskboard/app.py:186` — `event`: graph `MouseScrollDown` vs code `events.MouseScrollDown`
- `taskboard/ribbon.py:53` — `width`: graph `str text, bool undo, Any` vs code `int`
- `taskboard/ribbon.py:165` — `text`: graph `StatusLine self, str` vs code `str`
- `taskboard/ribbon.py:182` — `undo`: graph `StatusLine self, str text, bool` vs code `bool`
- `taskboard/ribbon.py:196` — `event`: graph `StatusLine self, Click` vs code `events.Click`
- `taskboard/ribbon.py:293` — `event`: graph `Counter self, Click` vs code `events.Click`
- `taskboard/modals.py:447` — `event`: graph `CalendarModal self, Click` vs code `events.Click`
- `taskboard/app.py:153` — `event`: graph `BoardView self, MouseMove` vs code `events.MouseMove`
- `taskboard/app.py:4480` — `undo`: graph `TaskboardApp self, str text, bool` vs code `bool`
- `taskboard/app.py:6558` — `screen_y`: graph `TaskboardApp self, int x, int y, int screen_x, int` vs code `int`
- `taskboard/app.py:6596` — `y`: graph `TaskboardApp self, int x, int` vs code `int`

## Default value mismatch

- `taskboard/views.py:1284` — `min_y`: graph no default vs code default `0`
- `taskboard/views.py:10473` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:2071` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:1355` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:3883` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:3905` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5291` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:8137` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7654` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7996` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7898` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6371` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5755` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:5681` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6061` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6254` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6329` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:8512` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:10682` — `hit_map`: graph no default vs code default `None`
- `taskboard/keymap.py:523` — `layer`: graph no default vs code default `'more'`
- `taskboard/app.py:3116` — `registry`: graph no default vs code default `None`
- `taskboard/app.py:6645` — `chain`: graph no default vs code default `1`
- `taskboard/ribbon.py:182` — `undo`: graph no default vs code default `True`
- `taskboard/app.py:4480` — `undo`: graph no default vs code default `True`

## Output type mismatch

- `taskboard/views.py:1312` — graph `Optional[tuple]` vs code `tuple[str, object] | None`
- `taskboard/app.py:3116` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/ribbon.py:53` — graph `Optional[tuple]` vs code `tuple[int, int] | None`

## Info: parameter unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:1274` — `target` has no annotation (graph: `Optional[dict] hit_map, int y, int x0, int x1, str kind, Any`)
- `taskboard/views.py:1312` — `y` has no annotation (graph: `Any hit_map, Any x, Any`)
- `taskboard/views.py:2071` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, str presentation, Optional[dict]`)
- `taskboard/views.py:3883` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:3905` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, Optional[str] pinned_id, bool done_rows, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:8137` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:7654` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:7996` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:7898` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/views.py:6371` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, Optional[dict]`)
- `taskboard/views.py:8512` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/modals.py:170` — `y` has no annotation (graph: `int year, int month, Any x, Any`)
- `taskboard/modals.py:189` — `y` has no annotation (graph: `str title_plain, Any x, Any`)

## Info: return unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:3905` — graph `tuple`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 8 replaced by a later graph: `_gantt_frame`, `stage_gantt`, `_kanban_grouped`, `_kanban_lanes`, `BoardView.on_click`, `TaskboardApp.__init__`, `TaskboardApp.refresh_view`, `TaskboardApp._board_click`

## Info: graph names the bare container only (loose match)

- `taskboard/views.py:5291` — output: graph `tuple` vs code `tuple[Text, dict]`
- `taskboard/views.py:7654` — output: graph `tuple` vs code `tuple[list[str], int]`
- `taskboard/views.py:7996` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:7898` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5755` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5681` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5945` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6061` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6254` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6329` — output: graph `list` vs code `list[str]`
- `taskboard/keymap.py:523` — output: graph `list` vs code `list[tuple[int, int, Key]]`
- `taskboard/app.py:6538` — output: graph `list` vs code `list[tuple[str, str, str]]`
