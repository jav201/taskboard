# Code-Wire extractor report

- Marks found: 47
- Graph nodes parsed: 56
- Real calls between marked nodes: 63
- Findings: 28 (27 drift, 1 info)
- Ambiguous call resolutions (a name matched several defs): 935
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 9 |
| Input in graph, not a parameter in code | 2 |
| Parameter in code, not an input in graph | 4 |
| Input type mismatch | 1 |
| Parameter unannotated in code (cannot compare) | 6 |
| Output type mismatch | 5 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `StatusLine.clear` | `ribbon.format_outcome` | taskboard/ribbon.py:125 |
| `StatusLine.on_resize` | `ribbon.format_outcome` | taskboard/ribbon.py:125 |
| `StatusLine.show` | `ribbon.format_outcome` | taskboard/ribbon.py:125 |
| `TaskboardApp._apply_cascade` | `TaskboardApp._cascade_toast` | taskboard/app.py:4719 |
| `TaskboardApp._apply_cascade` | `TaskboardApp._outcome` | taskboard/app.py:4719 |
| `TaskboardApp._apply_cascade` | `TaskboardApp.refresh_view` | taskboard/app.py:4713, taskboard/app.py:4717 |
| `TaskboardApp._apply_cascade` | `apply_plan` | taskboard/app.py:4698 |
| `TaskboardApp._clear_outcome` | `StatusLine.clear` | taskboard/app.py:3563 |
| `TaskboardApp._commit_add_strip` | `TaskboardApp._close_when_strip` | taskboard/app.py:5681 |
| `TaskboardApp._commit_add_strip` | `TaskboardApp._outcome` | taskboard/app.py:5719 |
| `TaskboardApp._commit_add_strip` | `TaskboardApp.refresh_view` | taskboard/app.py:5706, taskboard/app.py:5718 |
| `TaskboardApp._commit_add_strip` | `WhenStrip.show_refusal` | taskboard/app.py:5692 |
| `TaskboardApp._commit_add_strip` | `echo_add` | taskboard/app.py:5688 |
| `TaskboardApp._commit_when` | `TaskboardApp._apply_cascade` | taskboard/app.py:4504 |
| `TaskboardApp._commit_when` | `TaskboardApp._outcome` | taskboard/app.py:4543 |
| `TaskboardApp._commit_when` | `TaskboardApp.refresh_view` | taskboard/app.py:4530, taskboard/app.py:4534 |
| `TaskboardApp._migrate_links` | `TaskboardApp.say_outcome` | taskboard/app.py:3312 |
| `TaskboardApp._notify_folded` | `TaskboardApp.say_outcome` | taskboard/app.py:4113, taskboard/app.py:4116 |
| `TaskboardApp._on_add_changed` | `echo_add` | taskboard/app.py:5672 |
| `TaskboardApp._on_offer_answered` | `TaskboardApp.refresh_view` | taskboard/app.py:3280 |
| `TaskboardApp._on_offer_answered` | `TaskboardApp.say_outcome` | taskboard/app.py:3272 |
| `TaskboardApp._on_task_added` | `TaskboardApp.refresh_view` | taskboard/app.py:5753 |
| `TaskboardApp._on_when_cancelled` | `TaskboardApp._close_when_strip` | taskboard/app.py:4473 |
| `TaskboardApp._on_when_changed` | `echo_due` | taskboard/app.py:4444 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp._close_when_strip` | taskboard/app.py:4459, taskboard/app.py:4463 |
| `TaskboardApp._on_when_submitted` | `TaskboardApp._commit_when` | taskboard/app.py:4458 |
| `TaskboardApp._on_when_submitted` | `echo_due` | taskboard/app.py:4455 |
| `TaskboardApp._on_when_submitted` | `parse_when` | taskboard/app.py:4461 |
| `TaskboardApp._open_task_modal_from_strip` | `TaskModal.__init__` | taskboard/app.py:5736 |
| `TaskboardApp._open_task_modal_from_strip` | `TaskboardApp._close_when_strip` | taskboard/app.py:5681 |
| `TaskboardApp._open_task_modal_from_strip` | `echo_add` | taskboard/app.py:5726 |
| `TaskboardApp._outcome` | `TaskboardApp.say_outcome` | taskboard/app.py:4550 |
| `TaskboardApp.action_add_task` | `TaskboardApp.refresh_view` | taskboard/app.py:5419 |
| `TaskboardApp.action_add_task` | `echo_add` | taskboard/app.py:5657 |
| `TaskboardApp.action_due` | `echo_due` | taskboard/app.py:4432 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp.refresh_view` | taskboard/app.py:4145 |
| `TaskboardApp.action_milestone_toggle` | `TaskboardApp.say_outcome` | taskboard/app.py:4148, taskboard/app.py:4155 |
| `TaskboardApp.action_phase_move` | `TaskboardApp._notify_folded` | taskboard/app.py:4075 |
| `TaskboardApp.action_phase_move` | `TaskboardApp.refresh_view` | taskboard/app.py:4073 |
| `TaskboardApp.action_phase_move` | `TaskboardApp.say_outcome` | taskboard/app.py:4078 |
| `TaskboardApp.action_undo` | `TaskboardApp._clear_outcome` | taskboard/app.py:4928, taskboard/app.py:4981 |
| `TaskboardApp.action_undo` | `TaskboardApp._outcome` | taskboard/app.py:4857 |
| `TaskboardApp.action_undo` | `TaskboardApp.refresh_view` | taskboard/app.py:4829, taskboard/app.py:4856, taskboard/app.py:4878, taskboard/app.py:4901, taskboard/app.py:4927, taskboard/app.py:4947, taskboard/app.py:4978 |
| `TaskboardApp.action_undo` | `TaskboardApp.say_outcome` | taskboard/app.py:4879, taskboard/app.py:4902, taskboard/app.py:4948, taskboard/app.py:4979 |
| `TaskboardApp.action_week_earlier` | `TaskboardApp._apply_cascade` | taskboard/app.py:4569 |
| `TaskboardApp.action_week_later` | `TaskboardApp._apply_cascade` | taskboard/app.py:4569 |
| `TaskboardApp.link_tasks` | `TaskboardApp.refresh_view` | taskboard/app.py:4258 |
| `TaskboardApp.link_tasks` | `TaskboardApp.say_outcome` | taskboard/app.py:4259 |
| `TaskboardApp.refresh_view` | `TaskboardApp._on_add_changed` | taskboard/app.py:5038 |
| `TaskboardApp.refresh_view` | `TaskboardApp._on_when_changed` | taskboard/app.py:5040 |
| `TaskboardApp.say_outcome` | `StatusLine.show` | taskboard/app.py:3556 |
| `TaskboardApp.switch_board` | `StatusLine.show` | taskboard/app.py:3228 |
| `TaskboardApp.switch_board` | `TaskboardApp._clear_outcome` | taskboard/app.py:3214 |
| `TaskboardApp.switch_board` | `TaskboardApp._migrate_links` | taskboard/app.py:3131 |
| `TaskboardApp.switch_board` | `TaskboardApp.refresh_view` | taskboard/app.py:3115, taskboard/app.py:3223 |
| `TaskboardApp.unlink_tasks` | `TaskboardApp.refresh_view` | taskboard/app.py:4271 |
| `TaskboardApp.unlink_tasks` | `TaskboardApp.say_outcome` | taskboard/app.py:4272 |
| `WhenStrip.action_close` | `TaskboardApp._on_when_cancelled` | taskboard/strip.py:609 |
| `WhenStrip.on_resize` | `WhenStrip.add_hint` | taskboard/strip.py:556 |
| `echo_add` | `read_add_line` | taskboard/strip.py:301 |
| `echo_due` | `parse_when` | taskboard/strip.py:140 |
| `parse_when` | `clean_line` | taskboard/strip.py:100 |
| `read_add_line` | `clean_line` | taskboard/strip.py:261 |

Top-level sites (no marked node above them):

- `StatusLine.clear`: .fast-dev-flow/probes/_probe_cost.py:21, .fast-dev-flow/probes/_probe_identity.py:21, prototypes/build_languages_html.py:100, prototypes/build_languages_html.py:94, prototypes/capture_round/proto.py:1239, prototypes/capture_round/proto.py:1241, prototypes/capture_round/proto.py:394, prototypes/milestone_marks/proto.py:920, prototypes/milestone_marks/proto.py:969, prototypes/milestone_marks/proto.py:973, prototypes/milestone_row/proto.py:148, prototypes/milestone_row/proto.py:307, prototypes/people_round/proto.py:1092, prototypes/verify_language.py:5670, prototypes/verify_language.py:5671, prototypes/verify_language.py:5698, prototypes/verify_language.py:5703, prototypes/verify_language.py:6521, taskboard/marks.py:63, taskboard/people.py:115, taskboard/views.py:6903
- `TaskModal.__init__`: prototypes/edit_modal/measure_real.py:48, taskboard/app.py:5771
- `TaskModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp._apply_cascade`: taskboard/app.py:4421, taskboard/app.py:4747, taskboard/app.py:5826, taskboard/app.py:5831
- `TaskboardApp._commit_add_strip`: taskboard/strip.py:600, taskboard/strip.py:621
- `TaskboardApp._on_add_changed`: taskboard/strip.py:593
- `TaskboardApp._on_when_changed`: taskboard/strip.py:595
- `TaskboardApp._on_when_submitted`: taskboard/strip.py:602, taskboard/strip.py:623
- `TaskboardApp._open_task_modal_from_strip`: taskboard/strip.py:617
- `TaskboardApp.action_undo`: taskboard/app.py:2780
- `TaskboardApp.check_action`: prototypes/backlog_round/proto.py:735, prototypes/capture_round/proto.py:1479, prototypes/edit_modal/proto.py:445, prototypes/kanban_priority/proto.py:184, prototypes/milestone_marks/proto.py:1010, prototypes/multi_board/mb_proto.py:1007, prototypes/people_round/proto.py:1010, prototypes/people_round/proto.py:1121, prototypes/people_round/proto.py:692, prototypes/people_round/proto.py:948
- `TaskboardApp.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskboardApp.link_tasks`: taskboard/app.py:4226, taskboard/app.py:4384
- `TaskboardApp.refresh_view`: prototypes/backlog_round/proto.py:193, prototypes/backlog_round/proto.py:689, prototypes/backlog_round/proto.py:695, prototypes/capture_round/proto.py:1016, prototypes/capture_round/proto.py:1429, prototypes/capture_round/proto.py:570, prototypes/kanban_priority/proto.py:232, prototypes/milestone_marks/proto.py:917, prototypes/milestone_marks/proto.py:922, prototypes/milestone_marks/proto.py:944, prototypes/milestone_row/proto.py:388, prototypes/multi_board/app_capture.py:80, prototypes/multi_board/mb_proto.py:753, prototypes/multi_board/mb_proto.py:970, prototypes/people_round/proto.py:1068, taskboard/app.py:106, taskboard/app.py:1337, taskboard/app.py:1355, taskboard/app.py:2374, taskboard/app.py:2428, taskboard/app.py:2626, taskboard/app.py:2680, taskboard/app.py:3035, taskboard/app.py:3429, taskboard/app.py:3453, taskboard/app.py:3538, taskboard/app.py:3749, taskboard/app.py:3988, taskboard/app.py:3994, taskboard/app.py:4000, taskboard/app.py:4015, taskboard/app.py:4021, taskboard/app.py:4027, taskboard/app.py:4126, taskboard/app.py:4202, taskboard/app.py:4399, taskboard/app.py:4762, taskboard/app.py:4782, taskboard/app.py:5096, taskboard/app.py:5103, taskboard/app.py:5177, taskboard/app.py:5204, taskboard/app.py:5283, taskboard/app.py:5302, taskboard/app.py:5310, taskboard/app.py:5318, taskboard/app.py:5359, taskboard/app.py:5431, taskboard/app.py:5445, taskboard/app.py:5460, taskboard/app.py:5466, taskboard/app.py:5476, taskboard/app.py:5482, taskboard/app.py:5491, taskboard/app.py:5509, taskboard/app.py:5514, taskboard/app.py:5519, taskboard/app.py:5529, taskboard/app.py:5546, taskboard/app.py:5555, taskboard/app.py:5564, taskboard/app.py:5577, taskboard/app.py:5609, taskboard/app.py:5621, taskboard/app.py:5626, taskboard/app.py:5647, taskboard/app.py:5848, taskboard/app.py:5876, taskboard/app.py:5896, taskboard/app.py:5941, taskboard/app.py:5945, taskboard/app.py:6015, taskboard/app.py:851, taskboard/app.py:880, taskboard/modals.py:1832, taskboard/modals.py:1952, taskboard/modals.py:1968, taskboard/modals.py:3145
- `TaskboardApp.switch_board`: prototypes/backlog_round/proto.py:191, prototypes/multi_board/mb_proto.py:349, prototypes/multi_board/mb_proto.py:364, prototypes/multi_board/mb_proto.py:625, prototypes/multi_board/mb_proto.py:639, prototypes/multi_board/mb_proto.py:751, prototypes/people_round/proto.py:304, taskboard/app.py:807, taskboard/app.py:835, taskboard/app.py:931
- `TaskboardApp.unlink_tasks`: taskboard/app.py:4228, taskboard/app.py:4287, taskboard/modals.py:3456, taskboard/modals.py:3458
- `WhenStrip.action_close`: taskboard/strip.py:612
- `clean_line`: taskboard/strip.py:382, taskboard/strip.py:386

## Graph node without mark (no code yet)

- `taskboard/strip.py` — `Echo`
- `taskboard/strip.py` — `WhenPlan`
- `taskboard/strip.py` — `WhenStripInput`
- `taskboard/strip.py` — `WhenStrip`
- `taskboard/keymap.py` — `KEYMAP`
- `taskboard/strip.py` — `STRIP_MAX_CHARS`
- `taskboard/strip.py` — `AddPlan`
- `taskboard/ribbon.py` — `StatusLine`
- `taskboard/app.py` — `TaskboardApp.CSS`

## Input in graph, not a parameter in code

- `taskboard/strip.py:79` — graph input `text` not a parameter of `clean_line`
- `taskboard/ribbon.py:130` — graph input `event` not a parameter of `StatusLine.on_resize`

## Parameter in code, not an input in graph

- `taskboard/strip.py:79` — parameter `raw: str` not in graph
- `taskboard/strip.py:571` — parameter `event: None` not in graph
- `taskboard/app.py:4546` — parameter `title: str` not in graph
- `taskboard/ribbon.py:130` — parameter `_event: None` not in graph

## Input type mismatch

- `taskboard/app.py:4497` — `echo`: graph `Echo` vs code `strip.Echo`

## Parameter unannotated in code (cannot compare)

- `taskboard/strip.py:127` — `board` has no annotation (graph: `Board`)
- `taskboard/strip.py:127` — `task_or_none` has no annotation (graph: `Optional[Task]`)
- `taskboard/strip.py:292` — `board` has no annotation (graph: `Board`)
- `taskboard/strip.py:292` — `task_or_none` has no annotation (graph: `Optional[Task]`)
- `taskboard/modals.py:956` — `marks` has no annotation (graph: `Optional[object]`)
- `taskboard/app.py:4595` — `plan` has no annotation (graph: `object`)

## Output type mismatch

- `taskboard/app.py:2947` — graph `None` vs code `ComposeResult`
- `taskboard/app.py:4497` — graph `None` vs code `bool`
- `taskboard/app.py:4684` — graph `None` vs code `bool`
- `taskboard/strip.py:250` — graph `tuple[str, str, Optional[date]]` vs code `tuple[str, str, date | None]`
- `taskboard/modals.py:956` — constructor node: graph `None` vs class `TaskModal`

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 10 replaced by a later graph: `clean_line`, `WhenStrip`, `WhenStripInput`, `WhenStrip.on_resize`, `TaskboardApp._outcome`, `TaskboardApp.check_action`, `KEYMAP`, `TaskboardApp.compose`, `TaskboardApp._apply_cascade`, `TaskboardApp.action_undo`
