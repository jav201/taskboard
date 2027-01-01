# Code-Wire extractor report

- Marks found: 17
- Graph nodes parsed: 18
- Real calls between marked nodes: 15
- Findings: 14 (9 drift, 5 info)
- Ambiguous call resolutions (a name matched several defs): 5
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` and `tuple[A, B]` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is import-scoped (`f()`, `Class()` -> `__init__`, `self.m()` / `cls.m()`, imported modules/dotted chains/symbols/re-exports, constructors/classmethods, and bare function or class value refs; unknown instance `x.m()` falls back only to marked methods, same-file/imported first). Unannotated code parameters and non-constructor returns are reported as non-blocking info by default (pass `--strict-types` to enforce as drift). Line numbers reflect the marked tree. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 1 |
| Output untyped in graph (cannot compare) | 8 |
| Info: parameter unannotated in code (use `--strict-types` to enforce) | 5 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `Board.load` | `Board._from_raw` | taskboard/models.py:1697 |
| `Board.load` | `_quarantine_corrupt_file` | taskboard/models.py:1691 |
| `LensBoard.delete_task` | `Board.delete_task` | taskboard/lens.py:290 |
| `TaskboardApp._pinfo_open_images_raw` | `TaskboardApp._open_local_image` | taskboard/app.py:7972 |
| `TaskboardApp._warn_if_rescued` | `TaskboardApp.notify` | taskboard/app.py:4254, taskboard/app.py:4257 |
| `TaskboardApp.action_details` | `Board.load` | taskboard/app.py:4055 |
| `TaskboardApp.action_details` | `TaskboardApp._warn_if_rescued` | taskboard/app.py:3609 |
| `TaskboardApp.action_details` | `TaskboardApp.notify` | taskboard/app.py:3346, taskboard/app.py:3953, taskboard/app.py:4044, taskboard/app.py:4104, taskboard/app.py:4160, taskboard/app.py:4193, taskboard/app.py:4206, taskboard/app.py:4217, taskboard/app.py:4230, taskboard/app.py:4279, taskboard/app.py:5073, taskboard/app.py:5541, taskboard/app.py:5555, taskboard/app.py:6788, taskboard/app.py:6797, taskboard/app.py:6801, taskboard/app.py:7415, taskboard/app.py:7421 |
| `TaskboardApp.action_details` | `_read_board_path` | taskboard/app.py:7419 |
| `TaskboardApp.action_details` | `file_state` | taskboard/app.py:4041, taskboard/app.py:7413 |
| `TaskboardApp.action_undo` | `Board.delete_task` | taskboard/app.py:6034, taskboard/app.py:6083 |
| `TaskboardApp.action_undo` | `LensBoard.delete_task` | taskboard/app.py:6034, taskboard/app.py:6083 |
| `TaskboardApp.action_undo` | `TaskboardApp.notify` | taskboard/app.py:6019, taskboard/app.py:6290, taskboard/app.py:6332 |
| `TaskboardApp.open_all_images_raw` | `TaskboardApp._open_local_image` | taskboard/app.py:7674 |
| `peek_board` | `Board._from_raw` | taskboard/boards.py:676 |

Top-level sites (no marked node above them):

- `Board.delete_task`: prototypes/capture_round/proto.py:186, taskboard/app.py:7575
- `Board.load`: .fast-dev-flow/probes/_probe_cost.py:20, .fast-dev-flow/probes/_probe_identity.py:21, prototypes/capture.py:41, prototypes/capture_axis_variants.py:40, prototypes/capture_gantt.py:45, prototypes/capture_gantt_shipped.py:35, prototypes/capture_precision_variants.py:39, prototypes/edit_modal/measure_real.py:75, prototypes/kanban_ideas/proto.py:35, prototypes/kanban_priority/proto.py:200, prototypes/lanes_gauge/capture.py:52, prototypes/lanes_gauge/capture.py:53, prototypes/milestone_marks/proto.py:537, prototypes/multi_board/mb_proto.py:1012, prototypes/multi_board/mb_proto.py:122, prototypes/multi_board/mb_proto.py:780, prototypes/next_level/capture.py:71, prototypes/verify_board.py:101, prototypes/verify_board.py:129, prototypes/verify_variants.py:86, taskboard/app.py:1455, taskboard/app.py:3079, taskboard/project_info_view.py:117
- `LensBoard.delete_task`: taskboard/app.py:7575
- `TaskboardApp._pinfo_open_images_raw`: taskboard/app.py:5442
- `TaskboardApp.action_undo`: taskboard/app.py:2978
- `TaskboardApp.notify`: prototypes/backlog_round/proto.py:681, prototypes/backlog_round/proto.py:696, prototypes/capture_round/proto.py:178, prototypes/capture_round/proto.py:574, prototypes/capture_round/proto.py:820, prototypes/multi_board/mb_proto.py:368, prototypes/multi_board/mb_proto.py:374, prototypes/multi_board/mb_proto.py:642, prototypes/multi_board/mb_proto.py:972, taskboard/app.py:1436, taskboard/app.py:3295, taskboard/app.py:3392, taskboard/app.py:3447, taskboard/app.py:3512, taskboard/app.py:3520, taskboard/app.py:3557, taskboard/app.py:392, taskboard/app.py:4002, taskboard/app.py:4008, taskboard/app.py:4014, taskboard/app.py:4020, taskboard/app.py:4127, taskboard/app.py:4142, taskboard/app.py:4145, taskboard/app.py:4331, taskboard/app.py:4513, taskboard/app.py:4520, taskboard/app.py:4531, taskboard/app.py:4535, taskboard/app.py:4575, taskboard/app.py:4630, taskboard/app.py:4637, taskboard/app.py:4652, taskboard/app.py:4669, taskboard/app.py:4686, taskboard/app.py:4706, taskboard/app.py:4723, taskboard/app.py:4728, taskboard/app.py:4748, taskboard/app.py:4765, taskboard/app.py:4777, taskboard/app.py:5141, taskboard/app.py:5179, taskboard/app.py:5195, taskboard/app.py:5204, taskboard/app.py:5260, taskboard/app.py:5308, taskboard/app.py:5312, taskboard/app.py:5390, taskboard/app.py:5395, taskboard/app.py:5427, taskboard/app.py:5450, taskboard/app.py:5455, taskboard/app.py:5480, taskboard/app.py:5508, taskboard/app.py:5513, taskboard/app.py:5527, taskboard/app.py:5695, taskboard/app.py:5723, taskboard/app.py:5729, taskboard/app.py:5886, taskboard/app.py:5911, taskboard/app.py:5917, taskboard/app.py:5941, taskboard/app.py:663, taskboard/app.py:6816, taskboard/app.py:6828, taskboard/app.py:6969, taskboard/app.py:6975, taskboard/app.py:7013, taskboard/app.py:7018, taskboard/app.py:7023, taskboard/app.py:7028, taskboard/app.py:7035, taskboard/app.py:7044, taskboard/app.py:7215, taskboard/app.py:7352, taskboard/app.py:750, taskboard/app.py:7538, taskboard/app.py:7555, taskboard/app.py:7627, taskboard/app.py:7780, taskboard/app.py:7801, taskboard/app.py:7838, taskboard/app.py:7862, taskboard/app.py:7880, taskboard/app.py:7899, taskboard/app.py:8171, taskboard/app.py:918, taskboard/app.py:946, taskboard/app.py:962, taskboard/app.py:974, taskboard/app.py:988, taskboard/app.py:991, taskboard/modals.py:2133, taskboard/modals.py:2175, taskboard/modals.py:2180, taskboard/modals.py:2197, taskboard/modals.py:2224, taskboard/modals.py:2230, taskboard/modals.py:2239, taskboard/plan_view.py:1076, taskboard/plan_view.py:736, taskboard/postmortem_view.py:1205
- `TaskboardApp.open_all_images_raw`: taskboard/modals.py:3756, taskboard/modals.py:3949
- `TaskboardApp.tags_in_use`: taskboard/app.py:7758, taskboard/modals.py:2099
- `_read_board_path`: taskboard/lens.py:141
- `file_lock`: taskboard/boards.py:1022, taskboard/boards.py:353, taskboard/boards.py:841, taskboard/inbox.py:1321, taskboard/inbox.py:1485, taskboard/inbox.py:1708, taskboard/inbox.py:1784, taskboard/inbox.py:862, taskboard/marks.py:166, taskboard/people.py:228
- `file_state`: taskboard/app.py:1020, taskboard/app.py:867, taskboard/boards.py:313, taskboard/boards.py:744, taskboard/boards.py:980, taskboard/inbox.py:1249, taskboard/inbox.py:1427, taskboard/inbox.py:1705, taskboard/inbox.py:1781
- `peek_board`: prototypes/backlog_round/proto.py:100, prototypes/capture_round/build_html.py:74, prototypes/capture_round/proto.py:140, prototypes/people_round/proto.py:242, taskboard/__main__.py:200, taskboard/app.py:1021, taskboard/app.py:5458, taskboard/app.py:5468, taskboard/app.py:868, taskboard/inbox.py:1327, taskboard/inbox.py:1490, taskboard/inbox.py:1711, taskboard/inbox.py:1787, taskboard/modals.py:2183, taskboard/modals.py:2193

## Graph node without mark (no code yet)

- `.githooks/pre-commit` — `pre_commit_hook`

## Output untyped in graph (cannot compare)

- `taskboard/boards.py:102` — output has no type in graph (code: `None`)
- `taskboard/boards.py:620` — output has no type in graph (code: `str`)
- `taskboard/boards.py:645` — output has no type in graph (code: `Board`)
- `taskboard/models.py:1626` — output has no type in graph (code: `'Board'`)
- `taskboard/models.py:1656` — output has no type in graph (code: `'Board'`)
- `taskboard/models.py:888` — output has no type in graph (code: `None`)
- `taskboard/app.py:7704` — output has no type in graph (code: `list[tuple[str, int]]`)
- `taskboard/lens.py:85` — output has no type in graph (code: `None`)

## Info: parameter unannotated in code (use `--strict-types` to enforce)

- `taskboard/boards.py:102` — `path` has no annotation (graph: `str|Path`)
- `taskboard/boards.py:620` — `path` has no annotation (graph: `str|Path`)
- `taskboard/boards.py:645` — `path` has no annotation (graph: `str|Path`)
- `taskboard/app.py:7704` — `open_board` has no annotation (graph: `Board`)
- `taskboard/lens.py:85` — `path` has no annotation (graph: `str|Path`)
