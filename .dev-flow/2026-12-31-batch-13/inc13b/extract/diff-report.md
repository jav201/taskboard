# Code-Wire extractor report

- Marks found: 13
- Graph nodes parsed: 14
- Real calls between marked nodes: 9
- Findings: 14 (9 drift, 5 info)
- Ambiguous call resolutions (a name matched several defs): 1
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
| `TaskboardApp._pinfo_open_images_raw` | `TaskboardApp._open_local_image` | taskboard/app.py:7969 |
| `TaskboardApp.action_details` | `Board.load` | taskboard/app.py:4042 |
| `TaskboardApp.action_details` | `TaskboardApp._warn_if_rescued` | taskboard/app.py:3609 |
| `TaskboardApp.action_details` | `_read_board_path` | taskboard/app.py:7416 |
| `TaskboardApp.action_details` | `file_state` | taskboard/app.py:4028, taskboard/app.py:7410 |
| `TaskboardApp.open_all_images_raw` | `TaskboardApp._open_local_image` | taskboard/app.py:7671 |
| `peek_board` | `Board._from_raw` | taskboard/boards.py:676 |

Top-level sites (no marked node above them):

- `Board.load`: .fast-dev-flow/probes/_probe_cost.py:20, .fast-dev-flow/probes/_probe_identity.py:21, prototypes/capture.py:41, prototypes/capture_axis_variants.py:40, prototypes/capture_gantt.py:45, prototypes/capture_gantt_shipped.py:35, prototypes/capture_precision_variants.py:39, prototypes/edit_modal/measure_real.py:75, prototypes/kanban_ideas/proto.py:35, prototypes/kanban_priority/proto.py:200, prototypes/lanes_gauge/capture.py:52, prototypes/lanes_gauge/capture.py:53, prototypes/milestone_marks/proto.py:537, prototypes/multi_board/mb_proto.py:1012, prototypes/multi_board/mb_proto.py:122, prototypes/multi_board/mb_proto.py:780, prototypes/next_level/capture.py:71, prototypes/verify_board.py:101, prototypes/verify_board.py:129, prototypes/verify_variants.py:86, taskboard/app.py:1455, taskboard/app.py:3079, taskboard/project_info_view.py:117
- `TaskboardApp._pinfo_open_images_raw`: taskboard/app.py:5429
- `TaskboardApp.open_all_images_raw`: taskboard/modals.py:3756, taskboard/modals.py:3949
- `TaskboardApp.tags_in_use`: taskboard/app.py:7755, taskboard/modals.py:2099
- `_read_board_path`: taskboard/lens.py:141
- `file_lock`: taskboard/boards.py:1022, taskboard/boards.py:353, taskboard/boards.py:841, taskboard/inbox.py:1321, taskboard/inbox.py:1485, taskboard/inbox.py:1708, taskboard/inbox.py:1784, taskboard/inbox.py:862, taskboard/marks.py:166, taskboard/people.py:228
- `file_state`: taskboard/app.py:1020, taskboard/app.py:867, taskboard/boards.py:313, taskboard/boards.py:744, taskboard/boards.py:980, taskboard/inbox.py:1249, taskboard/inbox.py:1427, taskboard/inbox.py:1705, taskboard/inbox.py:1781
- `peek_board`: prototypes/backlog_round/proto.py:100, prototypes/capture_round/build_html.py:74, prototypes/capture_round/proto.py:140, prototypes/people_round/proto.py:242, taskboard/__main__.py:200, taskboard/app.py:1021, taskboard/app.py:5445, taskboard/app.py:5455, taskboard/app.py:868, taskboard/inbox.py:1327, taskboard/inbox.py:1490, taskboard/inbox.py:1711, taskboard/inbox.py:1787, taskboard/modals.py:2183, taskboard/modals.py:2193

## Graph node without mark (no code yet)

- `.githooks/pre-commit` — `pre_commit_hook`

## Output untyped in graph (cannot compare)

- `taskboard/boards.py:102` — output has no type in graph (code: `None`)
- `taskboard/boards.py:620` — output has no type in graph (code: `str`)
- `taskboard/boards.py:645` — output has no type in graph (code: `Board`)
- `taskboard/models.py:1626` — output has no type in graph (code: `'Board'`)
- `taskboard/models.py:1656` — output has no type in graph (code: `'Board'`)
- `taskboard/models.py:888` — output has no type in graph (code: `None`)
- `taskboard/app.py:7701` — output has no type in graph (code: `list[tuple[str, int]]`)
- `taskboard/lens.py:85` — output has no type in graph (code: `None`)

## Info: parameter unannotated in code (use `--strict-types` to enforce)

- `taskboard/boards.py:102` — `path` has no annotation (graph: `str|Path`)
- `taskboard/boards.py:620` — `path` has no annotation (graph: `str|Path`)
- `taskboard/boards.py:645` — `path` has no annotation (graph: `str|Path`)
- `taskboard/app.py:7701` — `open_board` has no annotation (graph: `Board`)
- `taskboard/lens.py:85` — `path` has no annotation (graph: `str|Path`)
