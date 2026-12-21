# Code-Wire baseline — inc10A (keymap.py, postmortem_view.py, history.py, app.py) at main 488facf

Baseline slice of the nodes inc10A touches on `main` (`488facf`). Every measured value comes from
`inc10A/examples/examples.json`.

## Nodes

Key
req: LLR-6001.1
in: str keys; str show; str action; str label; bool universal = False; bool priority = False; tuple? views = None; bool primary = False; str group = "misc"; bool bar = True; tuple words = (); str also = ""
out: Key
func: one seat row in `KEYMAP`; 17 rows hold extra search words including 17 Spanish words (`carriles`, `cronograma`, `tarjetas`, `enfoque`, `cadenas`, `flujo`, `reunión`, `personas`, `configuración`, `ajustes`, `retrospectiva`, `cierre`, `métricas`, `lecciones aprendidas`, `nuevo proyecto`, `avisos`, `bandeja`)
module: taskboard/keymap.py
examples: (TC-7501) `y` row → `words=("tray", "avisos", "bandeja")`; `Q` row → `words=("nuevo proyecto",)`

keys_window
req: LLR-6002.1, LLR-6002.2
in: (none)
out: Text
func: renders `POSTMORTEM KEYS` lines from `PM_KEYS`; the Scroll row's description is 53 chars (`scrolls the body a row or a page (the mouse wheel too)`), making that line 73 cells wide inside `#pmk-box`'s 66-cell interior so `wheel too)` wraps at all sizes
module: taskboard/postmortem_view.py
examples: (TC-7505) Scroll line width = 73 cells > `pm_keys.box_inner` (66)

append_records
req: LLR-6003.1
in: str|Path board_path; list[dict] records; bool undo = False
out: int written
func: appends ASCII JSONL records under `CAP_BYTES` (32 MiB); on cap refusal calls `note_failure(FULL_MESSAGE)` where `FULL_MESSAGE` is 116 chars (`full_message.old`), causing `toast_row` (142 cells) to clip `The board is saved.` at 196 and 194 columns
module: taskboard/history.py
examples: (TC-7507) cap refusal → `FULL_MESSAGE` (`full_message.old`, `old_has_saved` false at 196 cols)

TaskboardApp._counter_text
req: LLR-6004.1, LLR-6004.2
in: Screen screen
out: Text
func: returns `format_counter(len(live.silent), tray.unseen(), y_part, screen.size.width - 2)` where `y_part` is true only when `tray.notices` or `live.any` is already non-empty on the main screen
module: taskboard/app.py
examples: (TC-7510) empty tray + 0 live at 118 cols → `empty_counter_cells` = 0

TaskboardApp._cascade_toast
req: LLR-6004.1, LLR-6004.3
in: Task task; CascadePlan plan; int sd = 0
out: str outcome
func: measures ladder width as `outcome_room(screen.size.width - 2, _counter_text(screen).cell_len) - 9` before `say_outcome` records the notice in `tray`; on an empty tray the width is 11 cells too wide at 118/194/196 cols (3 cells at 80)
module: taskboard/app.py
examples: (TC-7510) empty tray at 118 cols → `old_ladder_width` = 107 (exceeds post-notice room 96 by 11 cells)

TaskboardApp.action_undo
req: LLR-6005.1, LLR-6005.2
in: (none)
out: None
func: pops latest undo entry; in the `"plan"` branch reverts stages, tasks and due date, queues `history.deleted`, and writes via non-atomic `board.save()` (rolling back on `OSError`/`PermissionError`)
module: taskboard/app.py
examples: (TC-7513) Plan keep undo calls `board.save()` (1), `board.save_atomic()` (0)

## Entities

[Interface: KEYMAP seat]
desc: 77 seat rows in `taskboard/keymap.py`; 17 rows hold `words`, including Spanish words exempted by `tests/test_english.py`

[Data: FULL_MESSAGE]
in: str
desc: 116-char cap-refusal constant in `taskboard/history.py` (`full_message.old`)

[Data: PM_KEYS]
in: tuple
desc: 6 binding tuples in `taskboard/postmortem_view.py`; Scroll description is 53 chars

[I/O: Board storage]
desc: `Board.save()` (direct write) and `Board.save_atomic()` (temp file + replace) in `taskboard/models.py`

[I/O: README.md]
desc: `## Keys` table `ctrl+p` row mentions «or a Spanish word»

## Edges

[Interface: KEYMAP seat] ──▶ Key
[Data: PM_KEYS] ──▶ keys_window
[Data: FULL_MESSAGE] ──▶ append_records
TaskboardApp._counter_text ──▶ TaskboardApp._cascade_toast
TaskboardApp.action_undo ──▶ [I/O: Board storage]
