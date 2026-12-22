# Code-Wire prototype — inc10A (keymap.py, postmortem_view.py, history.py, app.py)

Differences from `graph-baseline-10A.cw.md` for inc10A (`US-6001`–`US-6002`, `HLR-6001`–`HLR-6005`).
Every measured value is read from `inc10A/examples/examples.json`.

## Nodes

Key
req: LLR-6001.1, LLR-6001.2, LLR-6001.3
in: str keys; str show; str action; str label; bool universal = False; bool priority = False; tuple? views = None; bool primary = False; str group = "misc"; bool bar = True; tuple words = (); str also = ""
out: Key
func: CHANGED (seat data only): `words` holds only English and key-name aliases on the 8 rows in `palette.words` (`enter`, `delete`, `escape`, `tab`, `retro`, `metrics`, `tray`, `space`, `ctrl+s`); zero Spanish words; the `Key(words=...)` exemption in `tests/test_english.py` is removed
module: taskboard/keymap.py
examples: (TC-7501) `{k.show: list(k.words) for k in KEYMAP if k.words}` == `palette.words` (8 rows)
examples: (TC-7502) every query in `palette.retired_spanish` returns 0 seat hits; `tray` → `y  Notices`, `retro`/`metrics` → `r  Postmortem`

keys_window
req: LLR-6002.1, LLR-6002.2
in: (none)
out: Text
func: CHANGED (via `PM_KEYS` data): Scroll description shortened to `scrolls a row or a page (mouse wheel too)` (41 chars → line width 61 cells ≤ `pm_keys.box_inner` 66); zero lines wrap at 80×24, 194×29 and 196×62
module: taskboard/postmortem_view.py
examples: (TC-7505) `keys_window()` lines equal `pm_keys.lines`; `max_line_width` = 61 ≤ 66
examples: (TC-7506) `?` in `PostmortemView` at 80×24, 194×29, 196×62 paints all 6 binding rows whole with 0 wrapped lines

append_records
req: LLR-6003.1, LLR-6003.2, LLR-6003.3
in: str|Path board_path; list[dict] records; bool undo = False
out: int written
func: CHANGED (via `FULL_MESSAGE` data): cap refusal notes `full_message.new` (`history.jsonl full (32 MiB): not logged — rename to restart. The board is saved.`, 80 chars); clock row renders 106 cells unclipped at 194 and 196 columns (`room` 121/123) and fits within 4 wrapped lines in the `y` panel
module: taskboard/history.py
examples: (TC-7507) cap refusal → `HISTORY_ERROR == LAST_FAILURE == full_message.new`
examples: (TC-7508) `toast_row` at 194 and 196 cols (`clock_cells=72`) equals `full_message.toast_at_width[W].new_plain` with `The board is saved.` intact

TaskboardApp._counter_text
req: LLR-6004.1, LLR-6004.2
in: Screen screen; bool with_notice = False
out: Text
func: CHANGED (I-10-4): adds optional keyword `with_notice=False`; `rows = with_notice or bool(self.tray.notices) or live.any`, so callers preparing a new outcome can measure the post-notice counter width while all existing callers keep exact behavior
module: taskboard/app.py
examples: (TC-7510) empty tray + 0 live at 118 cols, `with_notice=True` → `first_outcome_counter_cells` = 9 (`y notices`); at 80 cols → 1 (`y`)
examples: (TC-7511) non-empty tray or live roadblock → `_counter_text(screen, with_notice=True) == _counter_text(screen)`

TaskboardApp._cascade_toast
req: LLR-6004.1, LLR-6004.2, LLR-6004.3
in: Task task; CascadePlan plan; int sd = 0
out: str outcome
func: CHANGED: measures ladder width using `_counter_text(self.screen, with_notice=True).cell_len` so the first cascade outcome of an empty session reserves room for `y notices` / `y` before picking a rung
module: taskboard/app.py
examples: (TC-7510) empty tray at 196/194/118/80 cols → `new_ladder_width` 174 / 172 / 96 / 66 (`first_outcome.widths`)
examples: (TC-7512) first cascade move at 118 and 80 cols paints the degraded rung with ` · u undo` and zero `StatusLine` ellipsis clipping

TaskboardApp.action_undo
req: LLR-6005.1, LLR-6005.2
in: (none)
out: None
func: CHANGED: in the `"plan"` branch, calls `board.save_atomic()` instead of `board.save()`; on `OSError`/`PermissionError` rolls back `project.stages`, `board.tasks`, and `project.due_date`, keeps the undo entry, and writes no history record
module: taskboard/app.py
modify: [I/O: Board storage] (atomic replace)
examples: (TC-7513) Plan keep undo → `save_atomic=1, save=0, append_records=1` (board write before history)
examples: (TC-7514) `save_atomic` raises `PermissionError` → in-memory state rolled back, file bytes unchanged, 0 history lines appended

## Entities

[Interface: KEYMAP seat]
desc: CHANGED: 77 seat rows in `taskboard/keymap.py`; 8 rows hold English/key-name `words` (`palette.words`); 0 Spanish words
offers: (TC-7501) "English-only words" → Key

[Data: PM_KEYS]
in: tuple
desc: CHANGED: Scroll row description updated to `pm_keys.scroll_does_new` (41 chars)

[Data: FULL_MESSAGE]
in: str
desc: CHANGED: 80-char refusal constant `full_message.new` in `taskboard/history.py`

[I/O: Board storage]
desc: `Board.save_atomic()` used by Plan keep undo (`B8-5`), matching `keep_plan` and multi-task undo

[I/O: README.md]
desc: CHANGED: `## Keys` table `ctrl+p` row reads `palette.readme_ctrl_p_row` (no Spanish mention)

## Edges

[Interface: KEYMAP seat] ──▶ Key
[Data: PM_KEYS] ──▶ keys_window
[Data: FULL_MESSAGE] ──▶ append_records
TaskboardApp._counter_text ──▶ TaskboardApp._cascade_toast
TaskboardApp.action_undo ──▶ [I/O: Board storage]
