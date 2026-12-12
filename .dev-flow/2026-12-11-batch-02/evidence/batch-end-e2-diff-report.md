# Code-Wire extractor report

- Marks found: 67
- Graph nodes parsed: 76
- Real calls between marked nodes: 79
- Findings: 52 (50 drift, 2 info)
- Ambiguous call resolutions (a name matched several defs): 928
- Files that failed to parse: 0

Type normalisation: spaces and quotes dropped; `List/Dict/Tuple/Set` -> builtins; `X | None` and graph `X?` -> `Optional[X]`; graph `(Callable) A->B` -> `Callable[[A], B]`; graph `tuple(A a, B b)` -> `tuple[A, B]`. A bare graph container (`dict`) against a parameterised code type (`dict[str, Any]`) is info (loose match), not drift.

Call resolution is name-based (`f()`, `Class()` -> `__init__`, `self.m()`, `x.m()` -> top-level `m` or a marked method `m`); dynamic calls and callables passed as values are not seen. Tests excluded.

## Counts

| Kind | Count |
|---|---|
| Graph node without mark (no code yet) | 9 |
| Input type mismatch | 4 |
| Parameter unannotated in code (cannot compare) | 23 |
| Output type mismatch | 12 |
| Return unannotated in code (cannot compare) | 2 |
| Info: nodes replaced by a later graph (`--layered`) | 1 |
| Info: graph names the bare container only (loose match) | 1 |

## Real calls between marked nodes

| Caller | Callee | Sites |
|---|---|---|
| `CaptureView._append` | `CaptureView._paint` | taskboard/app.py:2388 |
| `CaptureView._append` | `Inbox.write_pad` | taskboard/app.py:2354 |
| `CaptureView._append` | `append_entry_for` | taskboard/app.py:2351 |
| `CaptureView._append` | `append_note` | taskboard/app.py:2341 |
| `CaptureView._append` | `corpus` | taskboard/app.py:2019 |
| `CaptureView._key` | `option_key` | taskboard/app.py:2030 |
| `CaptureView._paint` | `CaptureView._key` | taskboard/app.py:2050 |
| `CaptureView._paint` | `capture_head` | taskboard/app.py:2110 |
| `CaptureView._paint` | `head_counts` | taskboard/app.py:2110 |
| `CaptureView._paint` | `note_task` | taskboard/app.py:2038, taskboard/app.py:2081 |
| `CaptureView._paint` | `rail_rows` | taskboard/app.py:2112 |
| `CaptureView._paint` | `recent_rows` | taskboard/app.py:2108 |
| `CaptureView._paint` | `wait_key` | taskboard/app.py:2085 |
| `CaptureView._paint` | `wait_of` | taskboard/app.py:2082 |
| `CaptureView._paint` | `wait_since_label` | taskboard/app.py:2091 |
| `CaptureView.action_recent` | `AddedList.__init__` | taskboard/app.py:2485 |
| `CaptureView.action_undo` | `CaptureView._paint` | taskboard/app.py:2641, taskboard/app.py:2695 |
| `CaptureView.action_undo` | `Inbox.write_pad` | taskboard/app.py:2616, taskboard/app.py:2670 |
| `CaptureView.action_undo` | `corpus` | taskboard/app.py:2019 |
| `CaptureView.action_undo` | `undo_append` | taskboard/app.py:2653 |
| `CaptureView.action_undo` | `undo_dump` | taskboard/app.py:2598 |
| `CaptureView.action_wait` | `wait_of` | taskboard/app.py:2274 |
| `CaptureView.dump_part` | `CaptureView._append` | taskboard/app.py:2316 |
| `CaptureView.dump_part` | `CaptureView._key` | taskboard/app.py:2050 |
| `CaptureView.dump_part` | `CaptureView._paint` | taskboard/app.py:2213, taskboard/app.py:2442 |
| `CaptureView.dump_part` | `Inbox.write_pad` | taskboard/app.py:2414 |
| `CaptureView.dump_part` | `corpus` | taskboard/app.py:2019 |
| `CaptureView.dump_part` | `dump_note` | taskboard/app.py:2403 |
| `CaptureView.dump_part` | `entry_for` | taskboard/app.py:2411 |
| `CaptureView.dump_part` | `note_task` | taskboard/app.py:2038, taskboard/app.py:2305 |
| `DatePickerMixin.echo_line` | `DatePickerMixin.echo_calendar` | taskboard/modals.py:481 |
| `DatePickerMixin.echo_line` | `date_echo` | taskboard/modals.py:481 |
| `DatePickerMixin.on_descendant_blur` | `DatePickerMixin.date_field` | taskboard/modals.py:539 |
| `DatePickerMixin.on_descendant_blur` | `DatePickerMixin.hide_echo` | taskboard/modals.py:540 |
| `DatePickerMixin.on_descendant_focus` | `DatePickerMixin.date_field` | taskboard/modals.py:532 |
| `DatePickerMixin.on_descendant_focus` | `DatePickerMixin.show_echo` | taskboard/modals.py:533 |
| `DatePickerMixin.on_input_changed` | `DatePickerMixin.show_echo` | taskboard/modals.py:525 |
| `DatePickerMixin.show_echo` | `DatePickerMixin.date_field` | taskboard/modals.py:496 |
| `DatePickerMixin.show_echo` | `DatePickerMixin.echo_line` | taskboard/modals.py:503 |
| `Inbox._parse` | `Inbox._entry` | taskboard/inbox.py:748 |
| `Inbox.write_pad` | `Inbox._hold` | taskboard/inbox.py:971 |
| `Inbox.write_pad` | `Inbox._parse` | taskboard/inbox.py:728 |
| `Inbox.write_pad` | `Inbox._shape` | taskboard/inbox.py:895 |
| `Inbox.write_pad` | `wait_key` | taskboard/inbox.py:952 |
| `PadArea._build_highlight_map` | `pad_highlights` | taskboard/app.py:1860 |
| `ReviewList.action_dump` | `CaptureView.dump_part` | taskboard/app.py:2784 |
| `TaskModal.compose` | `InkArea.__init__` | taskboard/modals.py:1113 |
| `_dump_open` | `_task_fields` | taskboard/inbox.py:1304 |
| `_dump_other` | `_task_fields` | taskboard/inbox.py:1372 |
| `_task_fields` | `url_spans` | taskboard/inbox.py:409 |
| `_unchanged` | `wait_of` | taskboard/inbox.py:1588 |
| `append_note` | `_task_fields` | taskboard/inbox.py:1472, taskboard/inbox.py:1530 |
| `append_note` | `note_urls` | taskboard/inbox.py:1471, taskboard/inbox.py:1529 |
| `append_note` | `wait_of` | taskboard/inbox.py:1476, taskboard/inbox.py:1534 |
| `dump_note` | `_dump_open` | taskboard/inbox.py:1271 |
| `dump_note` | `_dump_other` | taskboard/inbox.py:1273 |
| `dump_note` | `note_task` | taskboard/inbox.py:1257 |
| `dump_note` | `wait_of` | taskboard/inbox.py:1269 |
| `entry_for` | `wait_of` | taskboard/inbox.py:554 |
| `grab_clipboard_text` | `_text_readers` | taskboard/models.py:748 |
| `grab_clipboard_text` | `entry_for` | taskboard/app.py:2838 |
| `head_counts` | `option_key` | taskboard/app.py:1547 |
| `note_task` | `_task_fields` | taskboard/inbox.py:463 |
| `note_task` | `note_urls` | taskboard/inbox.py:464 |
| `note_urls` | `url_spans` | taskboard/inbox.py:397 |
| `pad_highlights` | `url_spans` | taskboard/app.py:1819 |
| `pad_highlights` | `wait_target` | taskboard/app.py:1814 |
| `rail_rows` | `hit_text` | taskboard/app.py:1654, taskboard/app.py:1673, taskboard/app.py:1692 |
| `rail_rows` | `option_key` | taskboard/app.py:1660 |
| `recent_rows` | `age_label` | taskboard/app.py:1473 |
| `stash_clipboard_text` | `_text_writers` | taskboard/models.py:702 |
| `stash_clipboard_text` | `entry_for` | taskboard/app.py:2838 |
| `undo_append` | `Inbox._entry` | taskboard/inbox.py:1647 |
| `undo_dump` | `Inbox._entry` | taskboard/inbox.py:1613 |
| `undo_dump` | `_task_fields` | taskboard/inbox.py:1618 |
| `undo_dump` | `_unchanged` | taskboard/inbox.py:1774, taskboard/inbox.py:1821 |
| `wait_key` | `note_task` | taskboard/inbox.py:265 |
| `wait_key` | `wait_of` | taskboard/inbox.py:262 |
| `wait_of` | `wait_target` | taskboard/inbox.py:242 |

Top-level sites (no marked node above them):

- `AddedList.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `CaptureView._key`: taskboard/app.py:2471, taskboard/app.py:2765
- `CaptureView._paint`: taskboard/app.py:1252, taskboard/app.py:1962, taskboard/app.py:1966, taskboard/app.py:1970, taskboard/app.py:2147, taskboard/app.py:2156, taskboard/app.py:2161, taskboard/app.py:2227, taskboard/app.py:2472, taskboard/app.py:2514
- `CaptureView.action_undo`: taskboard/app.py:2794
- `CaptureView.dump_part`: taskboard/app.py:2297
- `Inbox.__init__`: prototypes/capture_round/proto.py:1454
- `Inbox._hold`: taskboard/inbox.py:803, taskboard/inbox.py:827
- `Inbox._parse`: taskboard/inbox.py:792
- `Inbox.write_pad`: taskboard/app.py:2171, taskboard/app.py:2193, taskboard/app.py:3086
- `PadArea.__init__`: taskboard/app.py:1931
- `PadArea._build_highlight_map`: prototypes/capture_round/proto.py:1318, taskboard/modals.py:768, taskboard/modals.py:771
- `ProjectModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `TaskModal._fit_width`: taskboard/modals.py:1137, taskboard/modals.py:1140
- `TaskModal.compose`: prototypes/multi_board/mb_proto.py:943, prototypes/multi_board/mb_proto.py:997, prototypes/people_round/proto.py:682
- `attach_images`: taskboard/app.py:2559
- `corpus`: prototypes/capture_round/build_html.py:77, prototypes/capture_round/proto.py:85
- `entry_for`: taskboard/__main__.py:166, taskboard/boards.py:368, taskboard/boards.py:394, taskboard/boards.py:407
- `grab_clipboard_image`: taskboard/app.py:2559, taskboard/modals.py:1530
- `grab_clipboard_text`: taskboard/app.py:1985, taskboard/modals.py:349
- `hit_text`: taskboard/app.py:1732, taskboard/app.py:1738
- `note_task`: taskboard/app.py:2497, taskboard/app.py:2742
- `stash_clipboard_text`: taskboard/app.py:2007, taskboard/modals.py:370
- `suggest`: prototypes/capture_round/build_html.py:115, prototypes/capture_round/build_html.py:120, prototypes/capture_round/build_html.py:132, prototypes/capture_round/build_html.py:366, prototypes/capture_round/build_html.py:92, prototypes/capture_round/proto.py:199, prototypes/capture_round/proto.py:371, prototypes/capture_round/proto.py:524, prototypes/capture_round/proto.py:538, prototypes/capture_round/proto.py:562, prototypes/capture_round/proto.py:660, prototypes/capture_round/proto.py:712, prototypes/capture_round/proto.py:772, prototypes/capture_round/proto.py:780

## Graph node without mark (no code yet)

- `taskboard/app.py` — `RailNote`
- `taskboard/app.py` — `TaskboardApp._paint`
- `taskboard/app.py` — `TaskboardApp.action_paste_text`
- `taskboard/app.py` — `TaskboardApp.action_copy_text`
- `taskboard/app.py` — `TaskboardApp.action_image`
- `taskboard/suggest.py` — `Doc`
- `taskboard/inbox.py` — `DUMPED`
- `taskboard/app.py` — `CaptureView.BINDINGS`
- `taskboard/modals.py` — `DATE_EXAMPLES`

## Input type mismatch

- `taskboard/models.py:686` — `text`: graph `str` vs code `str | None`
- `taskboard/app.py:1030` — `target`: graph `tuple(str, str)Optional[]` vs code `tuple[str, str] | None`
- `taskboard/modals.py:527` — `event`: graph `DescendantFocus` vs code `events.DescendantFocus`
- `taskboard/modals.py:535` — `event`: graph `DescendantBlur` vs code `events.DescendantBlur`

## Parameter unannotated in code (cannot compare)

- `taskboard/app.py:1595` — `notes` has no annotation (graph: `list[RailNote]`)
- `taskboard/app.py:1595` — `cur` has no annotation (graph: `Optional[int]`)
- `taskboard/app.py:1595` — `width` has no annotation (graph: `int`)
- `taskboard/app.py:1595` — `wide` has no annotation (graph: `bool`)
- `taskboard/app.py:1595` — `recent` has no annotation (graph: `list[dict]`)
- `taskboard/app.py:1479` — `hit` has no annotation (graph: `object`)
- `taskboard/app.py:1479` — `width` has no annotation (graph: `Optional[int]`)
- `taskboard/app.py:2023` — `opt` has no annotation (graph: `object`)
- `taskboard/app.py:2299` — `part` has no annotation (graph: `Part`)
- `taskboard/app.py:2299` — `quiet` has no annotation (graph: `bool`)
- `taskboard/app.py:2299` — `target` has no annotation (graph: `Optional[object]`)
- `taskboard/app.py:2299` — `rebuild` has no annotation (graph: `bool`)
- `taskboard/app.py:2320` — `part` has no annotation (graph: `Part`)
- `taskboard/app.py:2320` — `hit` has no annotation (graph: `object`)
- `taskboard/app.py:2320` — `quiet` has no annotation (graph: `bool`)
- `taskboard/app.py:2320` — `rebuild` has no annotation (graph: `bool`)
- `taskboard/inbox.py:622` — `path` has no annotation (graph: `Path`)
- `taskboard/app.py:1776` — `lines` has no annotation (graph: `list[str]`)
- `taskboard/app.py:1776` — `pen` has no annotation (graph: `Optional[dict]`)
- `taskboard/app.py:1449` — `entries` has no annotation (graph: `list[dict]`)
- `taskboard/app.py:1449` — `projects` has no annotation (graph: `dict[str, tuple[str, str]]`)
- `taskboard/app.py:1535` — `rail_notes` has no annotation (graph: `list[RailNote]`)
- `taskboard/app.py:1404` — `opt` has no annotation (graph: `object`)

## Output type mismatch

- `taskboard/models.py:715` — graph `tuple(tuple(str, ...), ...)` vs code `tuple[tuple[str, ...], ...]`
- `taskboard/models.py:668` — graph `tuple(tuple(str, ...), ...)` vs code `tuple[tuple[str, ...], ...]`
- `taskboard/suggest.py:157` — graph `Corpus corpus — the project documents with their own idf, and the task documents with their` vs code `Corpus`
- `taskboard/inbox.py:1421` — graph `object` vs code `AppendOutcome`
- `taskboard/inbox.py:1634` — graph `UndoOutcome outcome (state, note_text,` vs code `UndoOutcome`
- `taskboard/inbox.py:235` — graph `tuple(str line, str who)Optional[]` vs code `tuple[str, str] | None`
- `taskboard/inbox.py:622` — constructor node: graph `None` vs class `Inbox`
- `taskboard/app.py:1535` — graph `tuple(int notes, int to_file, int waiting, int loose)` vs code `tuple[int, int, int, int]`
- `taskboard/app.py:1838` — constructor node: graph `None` vs class `PadArea`
- `taskboard/modals.py:744` — constructor node: graph `None` vs class `InkArea`
- `taskboard/app.py:1030` — constructor node: graph `None` vs class `AddedList`
- `taskboard/modals.py:435` — graph `tuple(Optional[str] start, Optional[str] due)` vs code `tuple[str | None, str | None] | None`

## Return unannotated in code (cannot compare)

- `taskboard/models.py:507` — graph `object`, no return annotation
- `taskboard/app.py:2023` — graph `object`, no return annotation

## Info: nodes replaced by a later graph (`--layered`)

- `graphs` — 13 replaced by a later graph: `entry_for`, `Inbox._entry`, `Inbox._shape`, `_dump_open`, `_dump_other`, `append_note`, `_unchanged`, `RailNote`, `rail_rows`, `capture_head`, `CaptureView._key`, `hit_text`, `CaptureView._paint`

## Info: graph names the bare container only (loose match)

- `taskboard/modals.py:744` — `extra_styles`: graph `Optional[dict]` vs code `dict[str, Style] | None`
