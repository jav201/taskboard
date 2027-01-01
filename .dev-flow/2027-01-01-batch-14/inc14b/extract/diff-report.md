# Code-Wire extractor report

- Marks found: 31
- Graph nodes parsed: 31
- Real calls between marked nodes: 44
- Findings: 257 (234 drift, 23 info)
- Ambiguous call resolutions (a name matched several defs): 1
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` and `tuple[A, B]` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is import-scoped (`f()`, `Class()` -> `__init__`, `self.m()` / `cls.m()`, imported modules/dotted chains/symbols/re-exports, constructors/classmethods, and bare function or class value refs; unknown instance `x.m()` falls back only to marked methods, same-file/imported first). Unannotated code parameters and non-constructor returns are reported as non-blocking info by default (pass `--strict-types` to enforce as drift). Line numbers reflect the marked tree. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Input in graph, not a parameter in code | 1 |
| Parameter in code, not an input in graph | 192 |
| Input type mismatch | 17 |
| Default value mismatch | 22 |
| Output type mismatch | 2 |
| Info: parameter unannotated in code (use `--strict-types` to enforce) | 11 |
| Info: return unannotated in code (use `--strict-types` to enforce) | 1 |
| Info: graph names the bare container only (loose match) | 11 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `BoardView.on_click` | `TaskboardApp._board_click` | taskboard/app.py:140 |
| `KeyBar.on_click` | `bar_hit_map` | taskboard/keymap.py:579 |
| `TaskboardApp._board_click` | `TaskboardApp.refresh_view` | taskboard/app.py:3489, taskboard/app.py:3626, taskboard/app.py:4014, taskboard/app.py:4110, taskboard/app.py:5571, taskboard/app.py:6530, taskboard/app.py:6540, taskboard/app.py:6551, taskboard/app.py:6585, taskboard/app.py:6799, taskboard/app.py:6807, taskboard/app.py:6848, taskboard/app.py:6908 |
| `TaskboardApp._board_click` | `hit_at` | taskboard/app.py:6514 |
| `TaskboardApp._board_wheel` | `TaskboardApp.refresh_view` | taskboard/app.py:5029, taskboard/app.py:5036, taskboard/app.py:5042, taskboard/app.py:5048 |
| `TaskboardApp.refresh_view` | `render_view` | taskboard/app.py:6400 |
| `Viewport.on_mouse_scroll_down` | `TaskboardApp._board_wheel` | taskboard/app.py:167 |
| `Viewport.on_mouse_scroll_up` | `TaskboardApp._board_wheel` | taskboard/app.py:161 |
| `_focus_cards` | `_add_hit` | taskboard/views.py:5692 |
| `_focus_images` | `_add_hit` | taskboard/views.py:6327, taskboard/views.py:6340 |
| `_focus_inspector` | `_add_hit` | taskboard/views.py:6272, taskboard/views.py:6274 |
| `_focus_review` | `_add_hit` | taskboard/views.py:6028, taskboard/views.py:6031 |
| `_focus_stale` | `_focus_tiles` | taskboard/views.py:6059 |
| `_focus_tiles` | `_add_hit` | taskboard/views.py:5910 |
| `_gantt_frame` | `_add_hit` | taskboard/views.py:4195, taskboard/views.py:4197, taskboard/views.py:4199 |
| `_gantt_frame` | `_shift_hit_map` | taskboard/views.py:4221 |
| `_grid_render` | `_add_hit` | taskboard/views.py:1415 |
| `_kanban_grouped` | `_add_hit` | taskboard/views.py:7764 |
| `_kanban_lanes` | `_add_hit` | taskboard/views.py:8087 |
| `_kanban_matrix` | `_add_hit` | taskboard/views.py:7914, taskboard/views.py:7919 |
| `render_chainmap` | `_add_hit` | taskboard/views.py:8620, taskboard/views.py:8628 |
| `render_focus` | `_focus_cards` | taskboard/views.py:6392 |
| `render_focus` | `_focus_images` | taskboard/views.py:6386 |
| `render_focus` | `_focus_inspector` | taskboard/views.py:6383 |
| `render_focus` | `_focus_review` | taskboard/views.py:6366 |
| `render_focus` | `_focus_stale` | taskboard/views.py:6371 |
| `render_focus` | `_focus_tiles` | taskboard/views.py:6389 |
| `render_gantt` | `_gantt_frame` | taskboard/views.py:3890 |
| `render_kanban` | `_kanban_grouped` | taskboard/views.py:8110 |
| `render_kanban` | `_kanban_lanes` | taskboard/views.py:8106 |
| `render_kanban` | `_kanban_matrix` | taskboard/views.py:8103 |
| `render_setup` | `_add_hit` | taskboard/views.py:10882, taskboard/views.py:10886 |
| `render_swimlanes` | `_add_hit` | taskboard/views.py:2136 |
| `render_swimlanes` | `_grid_render` | taskboard/views.py:2086 |
| `render_view` | `_add_hit` | taskboard/views.py:10537 |
| `render_view` | `_shift_hit_map` | taskboard/views.py:10464, taskboard/views.py:10486, taskboard/views.py:10506 |
| `render_view` | `render_chainmap` | taskboard/views.py:10518 |
| `render_view` | `render_focus` | taskboard/views.py:10450 |
| `render_view` | `render_gantt` | taskboard/views.py:10499, taskboard/views.py:10509 |
| `render_view` | `render_kanban` | taskboard/views.py:10457, taskboard/views.py:10467 |
| `render_view` | `render_setup` | taskboard/views.py:10530 |
| `render_view` | `render_swimlanes` | taskboard/views.py:10514, taskboard/views.py:10533 (ref) |
| `render_view` | `stage_gantt` | taskboard/views.py:10475 |
| `stage_gantt` | `_add_hit` | taskboard/views.py:5378, taskboard/views.py:5385 |

Top-level sites (no marked node above them):

- `TaskboardApp.__init__`: prototypes/edit_modal/measure_real.py:44, prototypes/multi_board/app_capture.py:66, prototypes/present_portfolio/app_capture.py:330, prototypes/present_portfolio/app_capture.py:367, prototypes/present_rulers/app_capture.py:216, prototypes/present_rulers/legend_proto.py:95, prototypes/present_views/app_capture.py:141, prototypes/verify_aperture.py:103, prototypes/verify_aperture.py:188, prototypes/verify_aperture.py:324, prototypes/verify_aperture.py:388, prototypes/verify_aperture.py:400, prototypes/verify_aperture.py:465, prototypes/verify_aperture.py:699, prototypes/verify_language.py:680, taskboard/__main__.py:30, taskboard/__main__.py:34
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:1429, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, prototypes/people_round/proto.py:1068, taskboard/app.py:1014, taskboard/app.py:134, taskboard/app.py:1547, taskboard/app.py:1565, taskboard/app.py:157, taskboard/app.py:2591, taskboard/app.py:2645, taskboard/app.py:2843, taskboard/app.py:2897, taskboard/app.py:3393, taskboard/app.py:3467, taskboard/app.py:3496, taskboard/app.py:3520, taskboard/app.py:4168, taskboard/app.py:4323, taskboard/app.py:4349, taskboard/app.py:4448, taskboard/app.py:4725, taskboard/app.py:5063, taskboard/app.py:5069, taskboard/app.py:5075, taskboard/app.py:5137, taskboard/app.py:5198, taskboard/app.py:5205, taskboard/app.py:5260, taskboard/app.py:5287, taskboard/app.py:5351, taskboard/app.py:5422, taskboard/app.py:5434, taskboard/app.py:5714, taskboard/app.py:5721, taskboard/app.py:5905, taskboard/app.py:5912, taskboard/app.py:5960, taskboard/app.py:5980, taskboard/app.py:6031, taskboard/app.py:6592, taskboard/app.py:6666, taskboard/app.py:6693, taskboard/app.py:6772, taskboard/app.py:6791, taskboard/app.py:6920, taskboard/app.py:6934, taskboard/app.py:6949, taskboard/app.py:6955, taskboard/app.py:6965, taskboard/app.py:6971, taskboard/app.py:6980, taskboard/app.py:6998, taskboard/app.py:7003, taskboard/app.py:7008, taskboard/app.py:7041, taskboard/app.py:7057, taskboard/app.py:7080, taskboard/app.py:7089, taskboard/app.py:7098, taskboard/app.py:7147, taskboard/app.py:7164, taskboard/app.py:7202, taskboard/app.py:7226, taskboard/app.py:7232, taskboard/app.py:7256, taskboard/app.py:7314, taskboard/app.py:7326, taskboard/app.py:7451, taskboard/app.py:7458, taskboard/app.py:7491, taskboard/app.py:7623, taskboard/app.py:7653, taskboard/app.py:7679, taskboard/app.py:7730, taskboard/app.py:7734, taskboard/app.py:7912, taskboard/app.py:8109, taskboard/app.py:8189, taskboard/app.py:8265, taskboard/app.py:8269, taskboard/app.py:985, taskboard/modals.py:2137, taskboard/modals.py:2257, taskboard/modals.py:2273, taskboard/modals.py:3616
- `_focus_tiles`: prototypes/next_level/proto.py:409
- `_gantt_frame`: prototypes/milestone_row/proto.py:524, taskboard/views.py:11305, taskboard/views.py:11493
- `render_gantt`: prototypes/capture_gantt_shipped.py:39, prototypes/next_level/capture.py:100 (ref), prototypes/next_level/proto.py:209
- `render_kanban`: prototypes/edit_modal/measure_real.py:77, prototypes/kanban_priority/proto.py:202, prototypes/next_level/capture.py:85, prototypes/next_level/capture.py:97 (ref), prototypes/next_level/proto.py:258
- `render_swimlanes`: .fast-dev-flow/probes/_probe_cost.py:75, .fast-dev-flow/probes/_probe_identity.py:69
- `render_view`: .fast-dev-flow/probes/_probe_collision.py:33, .fast-dev-flow/probes/_probe_gantt.py:37, .fast-dev-flow/probes/_probe_premises.py:62, prototypes/kanban_ideas/proto.py:39

## Input in graph, not a parameter in code

- `taskboard/views.py:5921` — graph input `base_y` not a parameter of `_focus_review`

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
- `taskboard/views.py:10431` — parameter `mode: None` not in graph
- `taskboard/views.py:10431` — parameter `board: None` not in graph
- `taskboard/views.py:10431` — parameter `show_archived: None` not in graph
- `taskboard/views.py:10431` — parameter `selected_id: None` not in graph
- `taskboard/views.py:10431` — parameter `today: None` not in graph
- `taskboard/views.py:10431` — parameter `width: None` not in graph
- `taskboard/views.py:10431` — parameter `height: None` not in graph
- `taskboard/views.py:10431` — parameter `line_map: None` not in graph
- `taskboard/views.py:10431` — parameter `presentation: None` not in graph
- `taskboard/views.py:10431` — parameter `tick: None` not in graph
- `taskboard/views.py:10431` — parameter `kanban_sort: None` not in graph
- `taskboard/views.py:10431` — parameter `kanban_group: None` not in graph
- `taskboard/views.py:10431` — parameter `kanban_collapsed: None` not in graph
- `taskboard/views.py:10431` — parameter `kanban_focus: None` not in graph
- `taskboard/views.py:10431` — parameter `gantt_focus: None` not in graph
- `taskboard/views.py:10431` — parameter `gantt_previous: None` not in graph
- `taskboard/views.py:10431` — parameter `lanes_presentation: None` not in graph
- `taskboard/views.py:10431` — parameter `focus_presentation: None` not in graph
- `taskboard/views.py:10431` — parameter `gantt_presentation: str` not in graph
- `taskboard/views.py:10431` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:10431` — parameter `team_state: TeamState | None` not in graph
- `taskboard/views.py:10431` — parameter `team_filter: str` not in graph
- `taskboard/views.py:10431` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10431` — parameter `stage_sel: tuple | None` not in graph
- `taskboard/views.py:10431` — parameter `stage_rows: dict | None` not in graph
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
- `taskboard/views.py:5278` — parameter `board: None` not in graph
- `taskboard/views.py:5278` — parameter `scope: StageScope` not in graph
- `taskboard/views.py:5278` — parameter `sel: None` not in graph
- `taskboard/views.py:5278` — parameter `today: date | None` not in graph
- `taskboard/views.py:5278` — parameter `width: int` not in graph
- `taskboard/views.py:5278` — parameter `height: int` not in graph
- `taskboard/views.py:5278` — parameter `search_query: str | None` not in graph
- `taskboard/views.py:5278` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:8095` — parameter `board: None` not in graph
- `taskboard/views.py:8095` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8095` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8095` — parameter `today: None` not in graph
- `taskboard/views.py:8095` — parameter `width: None` not in graph
- `taskboard/views.py:8095` — parameter `height: None` not in graph
- `taskboard/views.py:8095` — parameter `line_map: None` not in graph
- `taskboard/views.py:8095` — parameter `presentation: None` not in graph
- `taskboard/views.py:8095` — parameter `sort: None` not in graph
- `taskboard/views.py:8095` — parameter `group: None` not in graph
- `taskboard/views.py:8095` — parameter `collapsed: None` not in graph
- `taskboard/views.py:8095` — parameter `focus: None` not in graph
- `taskboard/views.py:7630` — parameter `board: None` not in graph
- `taskboard/views.py:7630` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7630` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7630` — parameter `today: None` not in graph
- `taskboard/views.py:7630` — parameter `w: None` not in graph
- `taskboard/views.py:7630` — parameter `height: None` not in graph
- `taskboard/views.py:7630` — parameter `line_map: None` not in graph
- `taskboard/views.py:7630` — parameter `sort: None` not in graph
- `taskboard/views.py:7630` — parameter `group: None` not in graph
- `taskboard/views.py:7630` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7630` — parameter `focus: None` not in graph
- `taskboard/views.py:7962` — parameter `board: None` not in graph
- `taskboard/views.py:7962` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7962` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7962` — parameter `today: None` not in graph
- `taskboard/views.py:7962` — parameter `w: None` not in graph
- `taskboard/views.py:7962` — parameter `height: None` not in graph
- `taskboard/views.py:7962` — parameter `line_map: None` not in graph
- `taskboard/views.py:7962` — parameter `sort: None` not in graph
- `taskboard/views.py:7962` — parameter `group: None` not in graph
- `taskboard/views.py:7962` — parameter `collapsed: None` not in graph
- `taskboard/views.py:7962` — parameter `focus: None` not in graph
- `taskboard/views.py:7864` — parameter `board: None` not in graph
- `taskboard/views.py:7864` — parameter `show_archived: None` not in graph
- `taskboard/views.py:7864` — parameter `selected_id: None` not in graph
- `taskboard/views.py:7864` — parameter `today: None` not in graph
- `taskboard/views.py:7864` — parameter `w: None` not in graph
- `taskboard/views.py:7864` — parameter `height: None` not in graph
- `taskboard/views.py:7864` — parameter `line_map: None` not in graph
- `taskboard/views.py:6347` — parameter `board: None` not in graph
- `taskboard/views.py:6347` — parameter `show_archived: None` not in graph
- `taskboard/views.py:6347` — parameter `selected_id: None` not in graph
- `taskboard/views.py:6347` — parameter `today: None` not in graph
- `taskboard/views.py:6347` — parameter `width: None` not in graph
- `taskboard/views.py:6347` — parameter `height: None` not in graph
- `taskboard/views.py:6347` — parameter `line_map: None` not in graph
- `taskboard/views.py:6347` — parameter `presentation: None` not in graph
- `taskboard/views.py:5731` — parameter `board: Board` not in graph
- `taskboard/views.py:5731` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5731` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5731` — parameter `today: date` not in graph
- `taskboard/views.py:5731` — parameter `inner: int` not in graph
- `taskboard/views.py:5731` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5731` — parameter `show_project_headers: bool` not in graph
- `taskboard/views.py:5731` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:5657` — parameter `board: Board` not in graph
- `taskboard/views.py:5657` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5657` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5657` — parameter `today: date` not in graph
- `taskboard/views.py:5657` — parameter `inner: int` not in graph
- `taskboard/views.py:5657` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5657` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:5921` — parameter `board: Board` not in graph
- `taskboard/views.py:5921` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:5921` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:5921` — parameter `today: date` not in graph
- `taskboard/views.py:5921` — parameter `inner: int` not in graph
- `taskboard/views.py:5921` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:5921` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6037` — parameter `board: Board` not in graph
- `taskboard/views.py:6037` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6037` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6037` — parameter `today: date` not in graph
- `taskboard/views.py:6037` — parameter `inner: int` not in graph
- `taskboard/views.py:6037` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6230` — parameter `board: Board` not in graph
- `taskboard/views.py:6230` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6230` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6230` — parameter `today: date` not in graph
- `taskboard/views.py:6230` — parameter `inner: int` not in graph
- `taskboard/views.py:6230` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6230` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:6305` — parameter `board: Board` not in graph
- `taskboard/views.py:6305` — parameter `tasks: list[Task]` not in graph
- `taskboard/views.py:6305` — parameter `selected_id: str | None` not in graph
- `taskboard/views.py:6305` — parameter `today: date` not in graph
- `taskboard/views.py:6305` — parameter `inner: int` not in graph
- `taskboard/views.py:6305` — parameter `line_map: dict | None` not in graph
- `taskboard/views.py:6305` — parameter `hit_map: dict | None` not in graph
- `taskboard/views.py:8470` — parameter `board: None` not in graph
- `taskboard/views.py:8470` — parameter `show_archived: None` not in graph
- `taskboard/views.py:8470` — parameter `selected_id: None` not in graph
- `taskboard/views.py:8470` — parameter `today: None` not in graph
- `taskboard/views.py:8470` — parameter `width: None` not in graph
- `taskboard/views.py:8470` — parameter `height: None` not in graph
- `taskboard/views.py:8470` — parameter `line_map: None` not in graph
- `taskboard/views.py:10640` — parameter `setup_state: dict | None` not in graph
- `taskboard/views.py:10640` — parameter `board: None` not in graph
- `taskboard/views.py:10640` — parameter `width: int` not in graph
- `taskboard/views.py:10640` — parameter `height: int` not in graph
- `taskboard/views.py:10640` — parameter `team_state: TeamState | None` not in graph
- `taskboard/keymap.py:523` — parameter `width: int` not in graph
- `taskboard/keymap.py:523` — parameter `view: str` not in graph
- `taskboard/app.py:3095` — parameter `team_sync_interval: float` not in graph
- `taskboard/app.py:3095` — parameter `registry: Registry | None` not in graph
- `taskboard/app.py:6502` — parameter `x: int` not in graph
- `taskboard/app.py:6502` — parameter `y: int` not in graph

## Input type mismatch

- `taskboard/views.py:1284` — `min_y`: graph `Optional[dict] hit_map, int delta, int` vs code `int`
- `taskboard/views.py:10431` — `hit_map`: graph `str mode, Board board, bool show_archived, Optional[str] selected_id, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:1355` — `hit_map`: graph `Board board, bool show_archived, Optional[str] selected_id, date today, int width, int height, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5278` — `hit_map`: graph `Board board, StageScope scope, Optional[tuple] sel, Optional[date] today, int width, int height, Optional[str] search_query, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:5731` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, bool show_project_headers, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:5657` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6037` — `hit_map`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict]` vs code `dict | None`
- `taskboard/views.py:6230` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:6305` — `base_y`: graph `Board board, list tasks, Optional[str] selected_id, date today, int inner, Optional[dict] line_map, Optional[dict] hit_map, int` vs code `int`
- `taskboard/views.py:10640` — `hit_map`: graph `Optional[dict] setup_state, Board board, int width, int height, Optional[TeamState] team_state, Optional[dict]` vs code `dict | None`
- `taskboard/keymap.py:523` — `layer`: graph `int width, str view, str` vs code `str`
- `taskboard/keymap.py:566` — `event`: graph `Click` vs code `events.Click`
- `taskboard/app.py:3095` — `board_path`: graph `Optional[str]` vs code `str | Path | None`
- `taskboard/app.py:136` — `event`: graph `Click` vs code `events.Click`
- `taskboard/app.py:6502` — `chain`: graph `int x, int y, int` vs code `int`
- `taskboard/app.py:159` — `event`: graph `MouseScrollUp` vs code `events.MouseScrollUp`
- `taskboard/app.py:165` — `event`: graph `MouseScrollDown` vs code `events.MouseScrollDown`

## Default value mismatch

- `taskboard/views.py:1284` — `min_y`: graph no default vs code default `0`
- `taskboard/views.py:10431` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:2071` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:1355` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:3883` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:3905` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5278` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:8095` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7630` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7962` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:7864` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6347` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:5731` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:5657` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6037` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:6230` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:6305` — `base_y`: graph no default vs code default `0`
- `taskboard/views.py:8470` — `hit_map`: graph no default vs code default `None`
- `taskboard/views.py:10640` — `hit_map`: graph no default vs code default `None`
- `taskboard/keymap.py:523` — `layer`: graph no default vs code default `'more'`
- `taskboard/app.py:3095` — `board_path`: graph no default vs code default `None`
- `taskboard/app.py:6502` — `chain`: graph no default vs code default `1`

## Output type mismatch

- `taskboard/views.py:1312` — graph `Optional[tuple]` vs code `tuple[str, object] | None`
- `taskboard/app.py:3095` — constructor node: graph `None` vs class `TaskboardApp`

## Info: parameter unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:1274` — `target` has no annotation (graph: `Optional[dict] hit_map, int y, int x0, int x1, str kind, Any`)
- `taskboard/views.py:1312` — `y` has no annotation (graph: `Any hit_map, Any x, Any`)
- `taskboard/views.py:2071` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, str presentation, Optional[dict]`)
- `taskboard/views.py:3883` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:3905` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, int tick, Optional[str] focus, Optional[str] previous, bool staged_hint, Optional[dict]`)
- `taskboard/views.py:8095` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, str sort, str group, bool collapsed, Optional[str] focus, Optional[dict]`)
- `taskboard/views.py:7630` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/views.py:7962` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/views.py:7864` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, date today, int w, int height, Optional[dict] line_map, Optional[dict]`)
- `taskboard/views.py:6347` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, str presentation, Optional[dict]`)
- `taskboard/views.py:8470` — `hit_map` has no annotation (graph: `Board board, bool show_archived, Optional[str] selected_id, Optional[date] today, int width, int height, Optional[dict] line_map, Optional[dict]`)

## Info: return unannotated in code (use `--strict-types` to enforce)

- `taskboard/views.py:3905` — graph `tuple`, no return annotation

## Info: graph names the bare container only (loose match)

- `taskboard/views.py:5278` — output: graph `tuple` vs code `tuple[Text, dict]`
- `taskboard/views.py:7630` — output: graph `tuple` vs code `tuple[list[str], int]`
- `taskboard/views.py:7962` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:7864` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5731` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5657` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:5921` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6037` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6230` — output: graph `list` vs code `list[str]`
- `taskboard/views.py:6305` — output: graph `list` vs code `list[str]`
- `taskboard/keymap.py:523` — output: graph `list` vs code `list[tuple[int, int, Key]]`
