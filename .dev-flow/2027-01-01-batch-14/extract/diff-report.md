# Code-Wire extractor report

- Marks found: 63
- Graph nodes parsed: 64
- Real calls between marked nodes: 100
- Findings: 315 (285 drift, 30 info)
- Ambiguous call resolutions (a name matched several defs): 1
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` and `tuple[A, B]` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is import-scoped (`f()`, `Class()` -> `__init__`, `self.m()` / `cls.m()`, imported modules/dotted chains/symbols/re-exports, constructors/classmethods, and bare function or class value refs; unknown instance `x.m()` falls back only to marked methods, same-file/imported first). Unannotated code parameters and non-constructor returns are reported as non-blocking info by default (pass `--strict-types` to enforce as drift). Line numbers reflect the marked tree. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 1 |
| Input in graph, not a parameter in code | 3 |
| Parameter in code, not an input in graph | 218 |
| Input type mismatch | 33 |
| Default value mismatch | 24 |
| Output type mismatch | 6 |
| Info: parameter unannotated in code (use `--strict-types` to enforce) | 16 |
| Info: return unannotated in code (use `--strict-types` to enforce) | 1 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 12 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `BoardView.on_click` | `TaskboardApp._board_click` | taskboard/app.py:165 |
| `BoardView.on_click` | `TaskboardApp._board_context_menu` | taskboard/app.py:171 |
| `BoardView.on_click` | `TaskboardApp._consume_suppressed_click` | taskboard/app.py:162 |
| `BoardView.on_leave` | `TaskboardApp._board_hover_clear` | taskboard/app.py:222 |
| `BoardView.on_mouse_down` | `TaskboardApp._board_drag_start` | taskboard/app.py:148 |
| `BoardView.on_mouse_down` | `TaskboardApp._drag_cancel` | taskboard/app.py:146 |
| `BoardView.on_mouse_move` | `TaskboardApp._board_drag_move` | taskboard/app.py:187 |
| `BoardView.on_mouse_move` | `TaskboardApp._board_hover` | taskboard/app.py:190 |
| `BoardView.on_mouse_release` | `TaskboardApp._drag_cancel` | taskboard/app.py:217 |
| `BoardView.on_mouse_up` | `TaskboardApp._board_drag_end` | taskboard/app.py:211 |
| `BoardView.on_mouse_up` | `TaskboardApp._drag_cancel` | taskboard/app.py:201 |
| `CalendarModal.on_click` | `CalendarModal._title_text` | taskboard/modals.py:425, taskboard/modals.py:488 |
| `CalendarModal.on_click` | `calendar_day_at` | taskboard/modals.py:472 |
| `CalendarModal.on_click` | `calendar_month_arrow_at` | taskboard/modals.py:488 |
| `KeyBar.on_click` | `bar_hit_map` | taskboard/keymap.py:579 |
| `StatusLine.clear` | `StatusLine._paint` | taskboard/ribbon.py:194 |
| `StatusLine.on_click` | `undo_suffix_span` | taskboard/ribbon.py:209 |
| `StatusLine.set_hover` | `StatusLine._paint` | taskboard/ribbon.py:174 |
| `StatusLine.show` | `StatusLine._paint` | taskboard/ribbon.py:187 |
| `TaskboardApp._board_click` | `StatusLine._paint` | taskboard/app.py:3842 |
| `TaskboardApp._board_click` | `StatusLine.show` | taskboard/app.py:4199 |
| `TaskboardApp._board_click` | `TaskboardApp._clear_outcome` | taskboard/app.py:4184 |
| `TaskboardApp._board_click` | `TaskboardApp.refresh_view` | taskboard/app.py:3573, taskboard/app.py:3710, taskboard/app.py:4098, taskboard/app.py:4194, taskboard/app.py:5659, taskboard/app.py:6739, taskboard/app.py:6759, taskboard/app.py:6769, taskboard/app.py:6780, taskboard/app.py:7118, taskboard/app.py:7226, taskboard/app.py:7332, taskboard/app.py:7340, taskboard/app.py:7381, taskboard/app.py:7441, taskboard/app.py:7531, taskboard/app.py:7536, taskboard/app.py:7541, taskboard/app.py:7574, taskboard/app.py:7697 |
| `TaskboardApp._board_click` | `TaskboardApp.say_outcome` | taskboard/app.py:4283, taskboard/app.py:7546 |
| `TaskboardApp._board_click` | `hit_at` | taskboard/app.py:6722 |
| `TaskboardApp._board_context_menu` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6636 |
| `TaskboardApp._board_context_menu` | `TaskboardApp._context_menu_items` | taskboard/app.py:6633 |
| `TaskboardApp._board_context_menu` | `TaskboardApp.refresh_view` | taskboard/app.py:6642 |
| `TaskboardApp._board_context_menu` | `hit_at` | taskboard/app.py:6627 |
| `TaskboardApp._board_drag_end` | `StatusLine._paint` | taskboard/app.py:3842 |
| `TaskboardApp._board_drag_end` | `StatusLine.clear` | taskboard/app.py:6806 |
| `TaskboardApp._board_drag_end` | `StatusLine.show` | taskboard/app.py:6804 |
| `TaskboardApp._board_drag_end` | `TaskboardApp.refresh_view` | taskboard/app.py:3580, taskboard/app.py:3604, taskboard/app.py:5993, taskboard/app.py:6000, taskboard/app.py:7068, taskboard/app.py:7086 |
| `TaskboardApp._board_drag_end` | `TaskboardApp.say_outcome` | taskboard/app.py:5824, taskboard/app.py:7069, taskboard/app.py:7088, taskboard/app.py:7090 |
| `TaskboardApp._board_drag_end` | `gantt_drag_delta` | taskboard/app.py:7011 |
| `TaskboardApp._board_drag_end` | `kanban_col_at` | taskboard/app.py:7032 |
| `TaskboardApp._board_drag_move` | `StatusLine.show` | taskboard/app.py:6946, taskboard/app.py:6952, taskboard/app.py:6973, taskboard/app.py:6977, taskboard/app.py:6983, taskboard/app.py:6986, taskboard/app.py:6988 |
| `TaskboardApp._board_drag_move` | `TaskboardApp._drag_cancel` | taskboard/app.py:6923, taskboard/app.py:6935 |
| `TaskboardApp._board_drag_move` | `gantt_drag_delta` | taskboard/app.py:6943 |
| `TaskboardApp._board_drag_move` | `kanban_col_at` | taskboard/app.py:6975 |
| `TaskboardApp._board_drag_start` | `gantt_drag_mode` | taskboard/app.py:6863 |
| `TaskboardApp._board_drag_start` | `hit_at` | taskboard/app.py:6894 |
| `TaskboardApp._board_drag_start` | `kanban_col_at` | taskboard/app.py:6893 |
| `TaskboardApp._board_hover` | `StatusLine.set_hover` | taskboard/app.py:6675, taskboard/app.py:6707 |
| `TaskboardApp._board_hover` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6664 |
| `TaskboardApp._board_hover` | `hit_at` | taskboard/app.py:6666 |
| `TaskboardApp._board_hover_clear` | `StatusLine.set_hover` | taskboard/app.py:6658 |
| `TaskboardApp._board_wheel` | `TaskboardApp.refresh_view` | taskboard/app.py:5117, taskboard/app.py:5124, taskboard/app.py:5130, taskboard/app.py:5136 |
| `TaskboardApp._clear_outcome` | `StatusLine.clear` | taskboard/app.py:4565 |
| `TaskboardApp._drag_cancel` | `StatusLine.clear` | taskboard/app.py:6806 |
| `TaskboardApp._drag_cancel` | `StatusLine.show` | taskboard/app.py:6804 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp._drag_cancel` | taskboard/app.py:7744 |
| `TaskboardApp.action_focus_exit` | `TaskboardApp.refresh_view` | taskboard/app.py:3573, taskboard/app.py:7125, taskboard/app.py:7763, taskboard/app.py:7769 |
| `TaskboardApp.refresh_view` | `StatusLine._paint` | taskboard/app.py:3842 |
| `TaskboardApp.refresh_view` | `TaskboardApp._board_hover_clear` | taskboard/app.py:6518 |
| `TaskboardApp.refresh_view` | `TaskboardApp._drag_cancel` | taskboard/app.py:6464 |
| `TaskboardApp.refresh_view` | `render_view` | taskboard/app.py:6490 |
| `TaskboardApp.say_outcome` | `StatusLine._paint` | taskboard/app.py:3842 |
| `TaskboardApp.say_outcome` | `StatusLine.show` | taskboard/app.py:4551 |
| `Viewport.on_mouse_scroll_down` | `TaskboardApp._board_wheel` | taskboard/app.py:248 |
| `Viewport.on_mouse_scroll_up` | `TaskboardApp._board_wheel` | taskboard/app.py:242 |
| `_focus_cards` | `_add_hit` | taskboard/views.py:5831 |
| `_focus_images` | `_add_hit` | taskboard/views.py:6466, taskboard/views.py:6479 |
| `_focus_inspector` | `_add_hit` | taskboard/views.py:6411, taskboard/views.py:6413 |
| `_focus_review` | `_add_hit` | taskboard/views.py:6167, taskboard/views.py:6170 |
| `_focus_stale` | `_focus_tiles` | taskboard/views.py:6198 |
| `_focus_tiles` | `_add_hit` | taskboard/views.py:6049 |
| `_gantt_frame` | `_add_hit` | taskboard/views.py:4103, taskboard/views.py:4323, taskboard/views.py:4325, taskboard/views.py:4327 |
| `_gantt_frame` | `_shift_hit_map` | taskboard/views.py:4349 |
| `_gantt_frame` | `_task_bar_bounds` | taskboard/views.py:4330 |
| `_grid_render` | `_add_hit` | taskboard/views.py:1530 |
| `_kanban_grouped` | `_add_hit` | taskboard/views.py:7820, taskboard/views.py:7822, taskboard/views.py:7915 |
| `_kanban_lanes` | `_add_hit` | taskboard/views.py:8172, taskboard/views.py:8250 |
| `_kanban_matrix` | `_add_hit` | taskboard/views.py:8069, taskboard/views.py:8074 |
| `render_chainmap` | `StatusLine.clear` | taskboard/views.py:8644 |
| `render_chainmap` | `_add_hit` | taskboard/views.py:8785, taskboard/views.py:8793 |
| `render_focus` | `_focus_cards` | taskboard/views.py:6531 |
| `render_focus` | `_focus_images` | taskboard/views.py:6525 |
| `render_focus` | `_focus_inspector` | taskboard/views.py:6522 |
| `render_focus` | `_focus_review` | taskboard/views.py:6505 |
| `render_focus` | `_focus_stale` | taskboard/views.py:6510 |
| `render_focus` | `_focus_tiles` | taskboard/views.py:6528 |
| `render_gantt` | `_gantt_frame` | taskboard/views.py:4005 |
| `render_kanban` | `_kanban_grouped` | taskboard/views.py:8275 |
| `render_kanban` | `_kanban_lanes` | taskboard/views.py:8271 |
| `render_kanban` | `_kanban_matrix` | taskboard/views.py:8268 |
| `render_setup` | `_add_hit` | taskboard/views.py:11047, taskboard/views.py:11051 |
| `render_swimlanes` | `_add_hit` | taskboard/views.py:2251 |
| `render_swimlanes` | `_grid_render` | taskboard/views.py:2201 |
| `render_view` | `_add_hit` | taskboard/views.py:10702 |
| `render_view` | `_shift_hit_map` | taskboard/views.py:10629, taskboard/views.py:10651, taskboard/views.py:10671 |
| `render_view` | `render_chainmap` | taskboard/views.py:10683 |
| `render_view` | `render_focus` | taskboard/views.py:10615 |
| `render_view` | `render_gantt` | taskboard/views.py:10664, taskboard/views.py:10674 |
| `render_view` | `render_kanban` | taskboard/views.py:10622, taskboard/views.py:10632 |
| `render_view` | `render_setup` | taskboard/views.py:10695 |
| `render_view` | `render_swimlanes` | taskboard/views.py:10679, taskboard/views.py:10698 (ref) |
| `render_view` | `stage_gantt` | taskboard/views.py:10640 |
| `stage_gantt` | `_add_hit` | taskboard/views.py:5452, taskboard/views.py:5517, taskboard/views.py:5524 |
| `stage_gantt` | `_task_bar_bounds` | taskboard/views.py:5520 |

Top-level sites (no marked node above them):

- `CalendarModal._title_text`: taskboard/modals.py:399
- `StatusLine._paint`: taskboard/app.py:1541, taskboard/ribbon.py:177, taskboard/ribbon.py:180, taskboard/ribbon.py:285, taskboard/ribbon.py:329
- `StatusLine.clear`: .fast-dev-flow/probes/_probe_cost.py:21, .fast-dev-flow/probes/_probe_identity.py:21, prototypes/build_languages_html.py:100, prototypes/build_languages_html.py:94, prototypes/capture_round/proto.py:1239, prototypes/capture_round/proto.py:1241, prototypes/capture_round/proto.py:394, prototypes/milestone_marks/proto.py:920, prototypes/milestone_marks/proto.py:969, prototypes/milestone_marks/proto.py:973, prototypes/milestone_row/proto.py:148, prototypes/milestone_row/proto.py:307, prototypes/people_round/proto.py:1092, prototypes/verify_language.py:5670, prototypes/verify_language.py:5671, prototypes/verify_language.py:5698, prototypes/verify_language.py:5703, prototypes/verify_language.py:6521, taskboard/marks.py:63, taskboard/people.py:120, taskboard/plan_view.py:910, taskboard/postmortem_view.py:1052
- `StatusLine.show`: taskboard/plan_view.py:915
- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/multi_board/app_capture.py:66, prototypes/present_portfolio/app_capture.py:330, prototypes/present_portfolio/app_capture.py:367, prototypes/present_rulers/app_capture.py:216, prototypes/present_rulers/legend_proto.py:95, prototypes/present_views/app_capture.py:141, prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp._clear_outcome`: taskboard/app.py:6268, taskboard/app.py:6438
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:1429, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, prototypes/people_round/proto.py:1068, taskboard/app.py:1066, taskboard/app.py:1095, taskboard/app.py:137, taskboard/app.py:1628, taskboard/app.py:1646, taskboard/app.py:238, taskboard/app.py:2672, taskboard/app.py:2726, taskboard/app.py:2924, taskboard/app.py:2978, taskboard/app.py:3477, taskboard/app.py:3551, taskboard/app.py:4252, taskboard/app.py:4407, taskboard/app.py:4433, taskboard/app.py:4532, taskboard/app.py:4813, taskboard/app.py:5151, taskboard/app.py:5157, taskboard/app.py:5163, taskboard/app.py:5225, taskboard/app.py:5286, taskboard/app.py:5293, taskboard/app.py:5348, taskboard/app.py:5375, taskboard/app.py:5439, taskboard/app.py:5510, taskboard/app.py:5522, taskboard/app.py:5802, taskboard/app.py:5809, taskboard/app.py:6048, taskboard/app.py:6068, taskboard/app.py:6119, taskboard/app.py:7199, taskboard/app.py:7305, taskboard/app.py:7324, taskboard/app.py:7453, taskboard/app.py:7467, taskboard/app.py:7482, taskboard/app.py:7488, taskboard/app.py:7498, taskboard/app.py:7504, taskboard/app.py:7513, taskboard/app.py:7590, taskboard/app.py:7613, taskboard/app.py:7622, taskboard/app.py:7631, taskboard/app.py:7680, taskboard/app.py:7735, taskboard/app.py:7793, taskboard/app.py:7851, taskboard/app.py:7863, taskboard/app.py:7988, taskboard/app.py:7995, taskboard/app.py:8028, taskboard/app.py:8160, taskboard/app.py:8190, taskboard/app.py:8216, taskboard/app.py:8267, taskboard/app.py:8271, taskboard/app.py:8449, taskboard/app.py:8646, taskboard/app.py:8726, taskboard/app.py:8802, taskboard/app.py:8806, taskboard/modals.py:2393, taskboard/modals.py:2513, taskboard/modals.py:2529, taskboard/modals.py:3872
- `TaskboardApp.say_outcome`: taskboard/app.py:4244, taskboard/app.py:5230, taskboard/app.py:5329, taskboard/app.py:5332, taskboard/app.py:5378, taskboard/app.py:5385, taskboard/app.py:5511, taskboard/app.py:5523, taskboard/app.py:6225, taskboard/app.py:6247, taskboard/app.py:6288, taskboard/app.py:6365, taskboard/app.py:6436, taskboard/app.py:8649, taskboard/app.py:8729
- `_focus_tiles`: prototypes/next_level/proto.py:409
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:11470, taskboard/views.py:11658
- `render_gantt`: prototypes/capture_gantt_shipped.py:39, prototypes/next_level/capture.py:100 (ref), prototypes/next_level/proto.py:209
- `render_kanban`: prototypes/edit_modal/measure_real.py:77, prototypes/kanban_priority/proto.py:202, prototypes/next_level/capture.py:85, prototypes/next_level/capture.py:97 (ref), prototypes/next_level/proto.py:258
- `render_swimlanes`: .fast-dev-flow/probes/_probe_cost.py:75, .fast-dev-flow/probes/_probe_identity.py:69
- `render_view`: .fast-dev-flow/probes/_probe_collision.py:33, .fast-dev-flow/probes/_probe_gantt.py:37, .fast-dev-flow/probes/_probe_premises.py:62, prototypes/kanban_ideas/proto.py:39

## Graph node without mark (no code yet)

- `taskboard/modals.py` — `ContextMenu`

## Input in graph, not a parameter in code

- `taskboard/views.py:6060` — graph input `base_y` not a parameter of `_focus_review`
- `taskboard/app.py:219` — graph input `event` not a parameter of `BoardView.on_leave`
- `taskboard/app.py:214` — graph input `event` not a parameter of `BoardView.on_mouse_release`

## Parameter in code, not an input in graph

- `taskboard/views.py:1274` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:1274` — parameter `y: int` not in graph
- `taskboard/views.py:1274` — parameter `x0: int` not in graph
- `taskboard/views.py:1274` — parameter `x1: int` not in graph
- `taskboard/views.py:1274` — parameter `kind: str` not in graph
- `taskboard/views.py:1284` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:1284` — parameter `delta: int` not in graph
- `taskboard/views.py:1313` — parameter `hit_map: None` not in graph
- `taskboard/views.py:1313` — parameter `x: None` not in graph
- `taskboard/views.py:10596` — parameter `mode: None` not in graph
- `taskboard/views.py:10596` — parameter `board: None` not in graph
- `taskboard/views.py:10596` — parameter `show_archived: None` not in graph
- `taskboard/views.py:10596` — parameter `selected_id: None` not in graph
- `taskboard/views.py:10596` — parameter `today: None` not in graph
- `taskboard/views.py:10596` — parameter `width: None` not in graph
- `taskboard/views.py:10596` — parameter `height: None` not in graph
- `taskboard/views.py:10596` — parameter `line_map: None` not in graph
- `taskboard/views.py:10596` — parameter `presentation: None` not in graph
- `taskboard/views.py:10596` — parameter `tick: None` not in graph
- `taskboard/views.py:10596` — parameter `kanban_sort: None` not in graph
- `taskboard/views.py:10596` — parameter `kanban_group: None` not in graph
- `taskboard/views.py:10596` — parameter `kanban_collapsed: None` not in graph
- `taskboard/views.py:10596` — parameter `kanban_focus: None` not in graph
- `taskboard/views.py:10596` — parameter `gantt_focus: None` not in graph
- `taskboard/views.py:10596` — parameter `gantt_previous: None` not in graph
- `taskboard/views.py:10596` — parameter `lanes_presentation: None` not in graph
- `taskboard/views.py:10596` — parameter `focus_presentation: None` not in graph
- `taskboard/views.py:10596` — parameter `gantt_presentation: str` not in graph
- `taskboard/views.py:10596` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:10596` — parameter `team_state: TeamState | None` not in graph
- `taskboard/views.py:10596` — parameter `team_filter: str` not in graph
- `taskboard/views.py:10596` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10596` — parameter `stage_sel: tuple | None` not in graph
- `taskboard/views.py:10596` — parameter `stage_rows: dict | None` not in graph
- `taskboard/views.py:2186` — parameter `board: None` not in graph
- `taskboard/views.py:2186` — parameter `show_archived: None` not in graph
- `taskboard/views.py:2186` — parameter `selected_id: None` not in graph
- `taskboard/views.py:2186` — parameter `today: None` not in graph
- `taskboard/views.py:2186` — parameter `width: None` not in graph
- `taskboard/views.py:2186` — parameter `height: None` not in graph
- `taskboard/views.py:2186` — parameter `line_map: None` not in graph
- `taskboard/views.py:2186` — parameter `tick: None` not in graph
- `taskboard/views.py:2186` — parameter `presentation: None` not in graph
- `taskboard/views.py:1470` — parameter `board: Board` not in graph
- `taskboard/views.py:1470` — parameter `show_archived: bool` not in graph
- `taskboard/views.py:1470` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:1470` — parameter `today: date` not in graph
- `taskboard/views.py:1470` — parameter `width: int` not in graph
- `taskboard/views.py:1470` — parameter `height: int` not in graph
- `taskboard/views.py:1470` — parameter `sweep: float` not in graph
- `taskboard/views.py:1470` — parameter `line_map: dict[str, int] | None` not in graph
- `taskboard/views.py:3998` — parameter `board: None` not in graph
- `taskboard/views.py:3998` — parameter `show_archived: None` not in graph
- `taskboard/views.py:3998` — parameter `selected_id: None` not in graph
- `taskboard/views.py:3998` — parameter `today: None` not in graph
- `taskboard/views.py:3998` — parameter `width: None` not in graph
- `taskboard/views.py:3998` — parameter `height: None` not in graph
- `taskboard/views.py:3998` — parameter `line_map: None` not in graph
- `taskboard/views.py:3998` — parameter `tick: None` not in graph
- `taskboard/views.py:3998` — parameter `focus: str | None` not in graph
- `taskboard/views.py:3998` — parameter `previous: str | None` not in graph
- `taskboard/views.py:3998` — parameter `staged_hint: bool` not in graph
- `taskboard/views.py:4020` — parameter `board: None` not in graph
- `taskboard/views.py:4020` — parameter `show_archived: None` not in graph
- `taskboard/views.py:4020` — parameter `selected_id: None` not in graph
- `taskboard/views.py:4020` — parameter `today: None` not in graph
- `taskboard/views.py:4020` — parameter `width: None` not in graph
- `taskboard/views.py:4020` — parameter `height: None` not in graph
- `taskboard/views.py:4020` — parameter `line_map: None` not in graph
- `taskboard/views.py:4020` — parameter `tick: None` not in graph
- `taskboard/views.py:4020` — parameter `focus: str | None` not in graph
- `taskboard/views.py:4020` — parameter `previous: str | None` not in graph
- `taskboard/views.py:4020` — parameter `pinned_id: str | None` not in graph
- `taskboard/views.py:4020` — parameter `done_rows: bool` not in graph
- `taskboard/views.py:4020` — parameter `staged_hint: bool` not in graph
- `taskboard/views.py:5406` — parameter `board: None` not in graph
- `taskboard/views.py:5406` — parameter `scope: StageScope` not in graph
- `taskboard/views.py:5406` — parameter `sel: None` not in graph
- `taskboard/views.py:5406` — parameter `today: date | None` not in graph
- `taskboard/views.py:5406` — parameter `width: int` not in graph
- `taskboard/views.py:5406` — parameter `height: int` not in graph
- `taskboard/views.py:5406` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:5406` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:8260` — parameter `board: None` not in graph
- `taskboard/views.py:8260` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8260` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8260` — parameter `today: None` not in graph
- `taskboard/views.py:8260` — parameter `width: None` not in graph
- `taskboard/views.py:8260` — parameter `height: None` not in graph
- `taskboard/views.py:8260` — parameter `line_map: None` not in graph
- `taskboard/views.py:8260` — parameter `presentation: None` not in graph
- `taskboard/views.py:8260` — parameter `sort: None` not in graph
- `taskboard/views.py:8260` — parameter `group: None` not in graph
- `taskboard/views.py:8260` — parameter `collapsed: None` not in graph
- `taskboard/views.py:8260` — parameter `focus: None` not in graph
- `taskboard/views.py:7769` — parameter `board: None` not in graph
- `taskboard/views.py:7769` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7769` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7769` — parameter `today: None` not in graph
- `taskboard/views.py:7769` — parameter `w: None` not in graph
- `taskboard/views.py:7769` — parameter `height: None` not in graph
- `taskboard/views.py:7769` — parameter `line_map: None` not in graph
- `taskboard/views.py:7769` — parameter `sort: None` not in graph
- `taskboard/views.py:7769` — parameter `group: None` not in graph
- `taskboard/views.py:7769` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7769` — parameter `focus: None` not in graph
- `taskboard/views.py:8117` — parameter `board: None` not in graph
- `taskboard/views.py:8117` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8117` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8117` — parameter `today: None` not in graph
- `taskboard/views.py:8117` — parameter `w: None` not in graph
- `taskboard/views.py:8117` — parameter `height: None` not in graph
- `taskboard/views.py:8117` — parameter `line_map: None` not in graph
- `taskboard/views.py:8117` — parameter `sort: None` not in graph
- `taskboard/views.py:8117` — parameter `group: None` not in graph
- `taskboard/views.py:8117` — parameter `collapsed: None` not in graph
- `taskboard/views.py:8117` — parameter `focus: None` not in graph
- `taskboard/views.py:8019` — parameter `board: None` not in graph
- `taskboard/views.py:8019` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8019` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8019` — parameter `today: None` not in graph
- `taskboard/views.py:8019` — parameter `w: None` not in graph
- `taskboard/views.py:8019` — parameter `height: None` not in graph
- `taskboard/views.py:8019` — parameter `line_map: None` not in graph
- `taskboard/views.py:6486` — parameter `board: None` not in graph
- `taskboard/views.py:6486` — parameter `show_archived: None` not in graph
- `taskboard/views.py:6486` — parameter `selected_id: None` not in graph
- `taskboard/views.py:6486` — parameter `today: None` not in graph
- `taskboard/views.py:6486` — parameter `width: None` not in graph
- `taskboard/views.py:6486` — parameter `height: None` not in graph
- `taskboard/views.py:6486` — parameter `line_map: None` not in graph
- `taskboard/views.py:6486` — parameter `presentation: None` not in graph
- `taskboard/views.py:5870` — parameter `board: Board` not in graph
- `taskboard/views.py:5870` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5870` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5870` — parameter `today: date` not in graph
- `taskboard/views.py:5870` — parameter `inner: int` not in graph
- `taskboard/views.py:5870` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5870` — parameter `show_project_headers: bool` not in graph
- `taskboard/views.py:5870` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:5796` — parameter `board: Board` not in graph
- `taskboard/views.py:5796` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5796` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5796` — parameter `today: date` not in graph
- `taskboard/views.py:5796` — parameter `inner: int` not in graph
- `taskboard/views.py:5796` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5796` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6060` — parameter `board: Board` not in graph
- `taskboard/views.py:6060` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6060` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6060` — parameter `today: date` not in graph
- `taskboard/views.py:6060` — parameter `inner: int` not in graph
- `taskboard/views.py:6060` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6060` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6176` — parameter `board: Board` not in graph
- `taskboard/views.py:6176` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6176` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6176` — parameter `today: date` not in graph
- `taskboard/views.py:6176` — parameter `inner: int` not in graph
- `taskboard/views.py:6176` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6369` — parameter `board: Board` not in graph
- `taskboard/views.py:6369` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6369` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6369` — parameter `today: date` not in graph
- `taskboard/views.py:6369` — parameter `inner: int` not in graph
- `taskboard/views.py:6369` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6369` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6444` — parameter `board: Board` not in graph
- `taskboard/views.py:6444` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6444` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6444` — parameter `today: date` not in graph
- `taskboard/views.py:6444` — parameter `inner: int` not in graph
- `taskboard/views.py:6444` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6444` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:8635` — parameter `board: None` not in graph
- `taskboard/views.py:8635` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8635` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8635` — parameter `today: None` not in graph
- `taskboard/views.py:8635` — parameter `width: None` not in graph
- `taskboard/views.py:8635` — parameter `height: None` not in graph
- `taskboard/views.py:8635` — parameter `line_map: None` not in graph
- `taskboard/views.py:10805` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10805` — parameter `board: None` not in graph
- `taskboard/views.py:10805` — parameter `width: int` not in graph
- `taskboard/views.py:10805` — parameter `height: int` not in graph
- `taskboard/views.py:10805` — parameter `team_state: TeamState | None` not in graph
- `taskboard/keymap.py:523` — parameter `width: int` not in graph
- `taskboard/keymap.py:523` — parameter `view: str` not in graph
- `taskboard/app.py:3176` — parameter `board_path: str | Path | None` not in graph
- `taskboard/app.py:3176` — parameter `team_sync_interval: float` not in graph
- `taskboard/app.py:6709` — parameter `x: int` not in graph
- `taskboard/app.py:6709` — parameter `y: int` not in graph
- `taskboard/ribbon.py:53` — parameter `text: str` not in graph
- `taskboard/ribbon.py:53` — parameter `undo: bool` not in graph
- `taskboard/ribbon.py:182` — parameter `text: str` not in graph
- `taskboard/modals.py:170` — parameter `year: int` not in graph
- `taskboard/modals.py:170` — parameter `month: int` not in graph
- `taskboard/modals.py:170` — parameter `x: None` not in graph
- `taskboard/modals.py:189` — parameter `title_plain: str` not in graph
- `taskboard/modals.py:189` — parameter `x: None` not in graph
- `taskboard/app.py:219` — parameter `_event: events.Leave` not in graph
- `taskboard/app.py:4542` — parameter `text: str` not in graph
- `taskboard/app.py:6622` — parameter `x: int` not in graph
- `taskboard/app.py:6622` — parameter `y: int` not in graph
- `taskboard/app.py:6622` — parameter `screen_x: int` not in graph
- `taskboard/app.py:6660` — parameter `x: int` not in graph
- `taskboard/views.py:1338` — parameter `t: Task` not in graph
- `taskboard/views.py:1338` — parameter `ax: GanttAxis` not in graph
- `taskboard/views.py:1370` — parameter `hit_map: None` not in graph
- `taskboard/views.py:1370` — parameter `x: None` not in graph
- `taskboard/views.py:1399` — parameter `hit_map: None` not in graph
- `taskboard/views.py:1399` — parameter `start_x: None` not in graph
- `taskboard/views.py:1434` — parameter `hit_map: None` not in graph
- `taskboard/views.py:1434` — parameter `x: None` not in graph
- `taskboard/app.py:214` — parameter `_event: events.MouseRelease` not in graph
- `taskboard/app.py:6842` — parameter `x: int` not in graph
- `taskboard/app.py:6916` — parameter `x: int` not in graph
- `taskboard/app.py:6990` — parameter `x: int` not in graph

## Input type mismatch

- `taskboard/views.py:1284` — `min_y`: graph `Optional[dict] hit_map, int delta, int` vs code `int`
- `taskboard/views.py:10596` — `hit_map`: graph `str mode, Board board, bool show_archived, Optional[str] selected_id, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:1470` — `hit_map`: graph `Board board, bool show_archived, Optional[str] selected_id, date today, int width, int height, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5406` — `hit_map`: graph `Board board, StageScope scope, Any sel, Optional[date] today, int width, int height, Optional[str] search_query, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5870` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, bool show_project_headers, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:5796` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6176` — `hit_map`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:6369` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6444` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:10805` — `hit_map`: graph `Optional[dict] setup_state, Board board, int width, int height, Optional[TeamState] team_state, Optional[dict]` vs code `dict | None`
- `taskboard/keymap.py:523` — `layer`: graph `int width, str view, str` vs code `str`
- `taskboard/keymap.py:566` — `event`: graph `Click` vs code `events.Click`
- `taskboard/app.py:3176` — `registry`: graph `TaskboardApp self, Any board_path, float team_sync_interval, Any` vs code `Registry | None`
- `taskboard/app.py:152` — `event`: graph `BoardView self, Click` vs code `events.Click`
- `taskboard/app.py:6709` — `chain`: graph `TaskboardApp self, int x, int y, int` vs code `int`
- `taskboard/app.py:240` — `event`: graph `MouseScrollUp` vs code `events.MouseScrollUp`
- `taskboard/app.py:246` — `event`: graph `MouseScrollDown` vs code `events.MouseScrollDown`
- `taskboard/ribbon.py:53` — `width`: graph `str text, bool undo, Any` vs code `int`
- `taskboard/ribbon.py:165` — `text`: graph `StatusLine self, str` vs code `str`
- `taskboard/ribbon.py:182` — `undo`: graph `StatusLine self, str text, bool` vs code `bool`
- `taskboard/ribbon.py:196` — `event`: graph `StatusLine self, Click` vs code `events.Click`
- `taskboard/ribbon.py:293` — `event`: graph `Counter self, Click` vs code `events.Click`
- `taskboard/modals.py:447` — `event`: graph `CalendarModal self, Click` vs code `events.Click`
- `taskboard/app.py:174` — `event`: graph `BoardView self, MouseMove` vs code `events.MouseMove`
- `taskboard/app.py:4542` — `undo`: graph `TaskboardApp self, str text, bool` vs code `bool`
- `taskboard/app.py:6622` — `screen_y`: graph `TaskboardApp self, int x, int y, int screen_x, int` vs code `int`
- `taskboard/app.py:6660` — `y`: graph `TaskboardApp self, int x, int` vs code `int`
- `taskboard/views.py:1338` — `field_x0`: graph `Task t, GanttAxis ax, int` vs code `int`
- `taskboard/app.py:139` — `event`: graph `BoardView self, MouseDown` vs code `events.MouseDown`
- `taskboard/app.py:192` — `event`: graph `BoardView self, MouseUp` vs code `events.MouseUp`
- `taskboard/app.py:6842` — `y`: graph `TaskboardApp self, int x, int` vs code `int`
- `taskboard/app.py:6916` — `y`: graph `TaskboardApp self, int x, int` vs code `int`
- `taskboard/app.py:6990` — `y`: graph `TaskboardApp self, int x, int` vs code `int`

## Default value mismatch

- `taskboard/views.py:1284` — `min_y`: graph no default vs code default `0`
- `taskboard/views.py:10596` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:2186` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:1470` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:3998` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:4020` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5406` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:8260` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7769` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:8117` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:8019` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6486` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5870` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:5796` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6176` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6369` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6444` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:8635` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:10805` — `hit_map`: graph no default vs code default `None`
- `taskboard/keymap.py:523` — `layer`: graph no default vs code default `'more'`
- `taskboard/app.py:3176` — `registry`: graph no default vs code default `None`
- `taskboard/app.py:6709` — `chain`: graph no default vs code default `1`
- `taskboard/ribbon.py:182` — `undo`: graph no default vs code default `True`
- `taskboard/app.py:4542` — `undo`: graph no default vs code default `True`

## Output type mismatch

- `taskboard/views.py:1313` — graph `Optional[tuple]` vs code `tuple[str, object] | None`
- `taskboard/app.py:3176` — constructor node: graph `None` vs class `TaskboardApp`
- `taskboard/ribbon.py:53` — graph `Optional[tuple]` vs code `tuple[int, int] | None`
- `taskboard/views.py:1338` — graph `Optional[tuple]` vs code `tuple[int, int] | None`
- `taskboard/views.py:1370` — graph `Optional[tuple]` vs code `tuple[str, str] | None`
- `taskboard/views.py:1434` — graph `Optional[tuple]` vs code `tuple[str, bool] | None`

## Info: parameter unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:1274` — `target` has no annotation (graph: `Optional[dict] hit_map, int y, int x0, int x1, str kind, Any`)
- `taskboard/views.py:1313` — `y` has no annotation (graph: `Any hit_map, Any x, Any`)
- `taskboard/views.py:2186` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, str presentation, Optional[dict]`)
- `taskboard/views.py:3998` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:4020` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, Optional[str] pinned_id, bool done_rows, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:8260` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:7769` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:8117` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:8019` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/views.py:6486` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, Optional[dict]`)
- `taskboard/views.py:8635` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/modals.py:170` — `y` has no annotation (graph: `int year, int month, Any x, Any`)
- `taskboard/modals.py:189` — `y` has no annotation (graph: `str title_plain, Any x, Any`)
- `taskboard/views.py:1370` — `y` has no annotation (graph: `Any hit_map, Any x, Any`)
- `taskboard/views.py:1399` — `cur_x` has no annotation (graph: `Any hit_map, Any start_x, Any`)
- `taskboard/views.py:1434` — `y` has no annotation (graph: `Any hit_map, Any x, Any`)

## Info: return unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:4020` — graph `tuple`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 10 replaced by a later graph: `_gantt_frame`, `stage_gantt`, `_kanban_grouped`, `_kanban_lanes`, `BoardView.on_click`, `TaskboardApp.__init__`, `TaskboardApp.refresh_view`, `TaskboardApp._board_click`, `_shift_hit_map`, `BoardView.on_mouse_move`

## Info: graph names the bare container only (loose match)

- `taskboard/views.py:5406` — output: graph `tuple` vs code `tuple[Text, dict]`
- `taskboard/views.py:7769` — output: graph `tuple` vs code `tuple[list[str], int]`
- `taskboard/views.py:8117` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:8019` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5870` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5796` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6060` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6176` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6369` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6444` — output: graph `list` vs code `list[str]`
- `taskboard/keymap.py:523` — output: graph `list` vs code `list[tuple[int, int, Key]]`
- `taskboard/app.py:6602` — output: graph `list` vs code `list[tuple[str, str, str]]`
