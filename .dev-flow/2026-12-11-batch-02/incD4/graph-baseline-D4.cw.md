# Code-Wire baseline — incD4 — the rail, the head and the pad as they stand at `770eb64`

The code in scope as it stands on the base (`770eb64`, incD1..incD3 not yet merged): the capture
view's rail and head, the pad's area and its ink, and the Added list the new `alt+r` opens. The
reused seats are included because the change reads them: `ink_highlights`, `note_parts`,
`image_name`, `prune_dumped`, `Inbox.last_dump`, `board_lanes`, `added_rows`, `added_order`.
Nothing here is the change; the five differences are in `graph-proto-D4.cw.md`.

## Nodes

capture_head
req: LLR-4401.9, LLR-4403.20
in: int count; int unread; int width
out: Text head
func: the capture head row — `CAPTURE` in accent, then `  <n> note[s] · suggestions read every board` in mut, then ` · <U> board[s] not read` in amber when a board could not be read; truncated to width
module: taskboard/app.py
examples: (TC-4409) count `3` unread `0` width `196` → head `CAPTURE  3 notes · suggestions read every board`
examples: (TC-4480) count `2` unread `1` → the line ends ` · 1 board not read`

rail_rows
req: LLR-4401.8, LLR-4403.15, LLR-4405.13, LLR-4408.9, LLR-4409.4
in: list[RailNote] notes; int? cur; int width; bool wide; int dumped
out: Text rail
func: the suggestion rail — one title / `→` / `why` block per note (only the cursor's note when narrow), the `or` line on the cursor's note, a spacer per note when wide, and `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days` last when wide and n > 0; `no notes yet` over an empty rail
module: taskboard/app.py
examples: (TC-4553) 3 notes wide dumped `2` → the last line `✓ dumped 2  ·  alt+u undo  ·  kept 7 days`
examples: (TC-4553) 3 notes wide dumped `0` → no line starting `✓ dumped`
examples: (P-D4) the rail of `RAIL_123` → `▌  → + new project` and `▌    no project shares a word`

PadArea.__init__
req: LLR-4402.12, LLR-4409.1
in: PadArea self; str text = ""; str? id = None
out: None
func: the pad's area — `InkArea` with the six `pen.*` styles and `pen.mark`, and the ghost placeholder over an empty pad
module: taskboard/app.py
examples: (TC-4631) a pad opened with `::b:: x ::` → the `x` cell is `#60a5fa` and the marker cells `#5b6675`

PadArea.get_line
req: LLR-4402.6, LLR-4402.7, LLR-4402.18
in: PadArea self; int line_index
out: Text line
func: a divider line the cursor is not on is drawn as a full-width `─` rule in the dim hue by the line render (never the highlight map); every other line comes from `InkArea`
module: taskboard/app.py
examples: (TC-4448) pad `a\n____\nb`, the cursor on row 2 → row 1 is `─` cells in `#5b6675` and `_highlights.get(1)` is empty

CaptureView._paint
req: LLR-4401.9, LLR-4403.15, LLR-4405.13
in: CaptureView self
out: None
func: rebuilds the rail's notes, then paints the head with `capture_head(note_count(pad.text), self.unread, w - 2)`, the rail with `rail_rows(..., len(prune_dumped(inbox.dumped, now)))` and the key row with `key_line(CAPTURE_KEYS, w - 2)`
module: taskboard/app.py
examples: (TC-4409) three notes, no filing → head `CAPTURE  3 notes · suggestions read every board`
examples: (TC-4553) two kept filings → the rail's last line `✓ dumped 2  ·  alt+u undo  ·  kept 7 days`

InkArea.__init__
req: LLR-4204.6
in: InkArea self; str text = ""; str? id = None
out: None
func: registers the private `taskboard-ink` theme (the six `pen.<tone>` styles and `pen.mark`) and selects it, so the live ink never leaks into another TextArea
module: taskboard/modals.py
examples: (TC-4631) an InkArea → its theme holds `pen.blue` `#60a5fa` and `pen.mark` `#5b6675`

InkArea._build_highlight_map
req: LLR-4204.1, LLR-4204.10
in: InkArea self
out: None
func: `super()`, then the pen map from `ink_highlights(document.lines)`; an unencodable text gives no ink, and any failure leaves the field working
module: taskboard/modals.py
examples: (TC-4631) `::b:: x ::` → the `x` cells carry `pen.blue`
examples: (P-D4) a lone surrogate → no highlight and a typed key still lands

ink_highlights
req: LLR-4204.1, LLR-4204.2, LLR-4204.4, LLR-4204.5, LLR-4204.10
in: list[str] lines
out: dict[int, list[tuple[int, int, str]]] spans
func: the one pen tokeniser — `colour_spans` per line as Textual's UTF-8 byte-offset highlight map (`pen.mark` on the markers, `pen.<tone>` inside); a line over `INK_MAX_LINE` (2 000) gives none
module: taskboard/modals.py
examples: (TC-4631) line `::b:: x ::` → spans `[0, 6) pen.mark` and `[6, 7) pen.blue`
examples: (P-D4) a 2 001-cell inked line → no span for that row

note_parts
req: LLR-4402.2, LLR-4402.3
in: str text
out: list[Part] parts
func: the pad split at its divider lines, each part as its first/last row and whether it is a note (the text between two dividers); a divider belongs to no part; never raises
module: taskboard/inbox.py
examples: (P-D4) text `a\n____\nb` → one note holding `a` and one holding `b`

image_name
req: LLR-4408.18
in: str line
out: str? name
func: the bare name of an `img: <name>` line when the name passes the image-name rule, else None
module: taskboard/inbox.py
examples: (P-D4) line `img: api.png` → `api.png`; line `api.png` → None

prune_dumped
req: LLR-4405.12
in: list[dict] entries; datetime now
out: list[dict] kept
func: the entries whose `at` is a valid local stamp no more than 604 800 s before `now`, in their order; an `at` later than `now` is kept
module: taskboard/inbox.py
examples: (P-D4) a record 604 800 s old → kept; one 691 200 s old → dropped; `at` `yesterday` → dropped

Inbox.last_dump
req: LLR-4405.18
in: Inbox self; datetime now
out: dict? entry
func: the newest (last by position) kept entry, read from the file fresh at the call (or the in-memory list when the file is unreadable), with the pending records and drops applied
module: taskboard/inbox.py
examples: (P-D4) a store with two kept records → the last one, its `task` id and `board` path

board_lanes
req: LLR-4403.23
in: TaskboardApp app
out: tuple(list lanes, list ids) pair
func: every active board as a plain lane `(name, colour, board | None, state)` and its registry id; an unreadable or missing board is `None` with its state
module: taskboard/app.py
examples: (P-D4) two readable boards → two lanes, both boards not None

added_rows
req: LLR-4303.5, LLR-4304.1
in: list[tuple] lanes
out: list[AddedRow] rows
func: one `AddedRow` per task of every lane whose board is readable, archived tasks included, in lane order then file position; the added moment is its valid `created`, else its first history birth, else unknown
module: taskboard/views.py
examples: (P-D4) two tasks on one board → two rows, `lane` `0`, `pos` `0` and `1`

added_order
req: LLR-4304.4, LLR-4304.6
in: list[AddedRow] rows; bool newest; bool show_archived
out: list[AddedRow] ordered
func: archived rows dropped unless `show_archived`; oldest-first is every unknown row by `(lane, pos)` before every dated row by `(at, lane, pos)`; `newest` is the exact reverse
module: taskboard/views.py
examples: (P-D4) two dated rows, `newest` True → the later `at` first

AddedList.__init__
req: LLR-4304.6
in: AddedList self
out: None
func: the Added list's state — `sel` 0, `newest` True (newest first), `show_archived` False, and empty lanes, rows and `first`
module: taskboard/app.py
examples: (P-D4) a list opened → `sel` `0`, `newest` True

AddedList.compose
req: LLR-4303.5, LLR-4304.6
in: AddedList self
out: ComposeResult screen
func: reads every board once (`board_lanes`), then `added_rows(lanes)`, `first_created(rows)`, and yields the body and key statics
module: taskboard/app.py
examples: (P-D4) two boards → `self.rows` holds every task of both

AddedList._ordered
req: LLR-4304.6
in: AddedList self
out: list[AddedRow] rows
func: `added_order(self.rows, self.newest, self.show_archived)` — the display order the cursor indexes
module: taskboard/app.py
examples: (P-D4) two rows, `newest` True → the later added first

## Entities

[Data: CAPTURE_KEYS]
in: list[tuple[str, str]]
desc: the pad's key row (`app.py:1352`), nine keys from `alt+d dump` to `esc close`, drawn by `CaptureView._paint` through `key_line`

[Data: CaptureView.BINDINGS]
in: list[Binding]
desc: the capture view's own key seat (`app.py:1582`): `alt+d`, `alt+o`, `alt+n`, `alt+a`, `alt+i`, `alt+u`, `alt+l`, `ctrl+v`, `ctrl+c`, `esc`, every one priority; `alt+r` is bound nowhere

## Edges

CaptureView._paint ──▶ capture_head
CaptureView._paint ──▶ rail_rows
[Data: CAPTURE_KEYS] ──▶ CaptureView._paint
CaptureView._paint ──▶ PadArea.get_line
PadArea.get_line ──▶ ink_highlights
InkArea._build_highlight_map ──▶ ink_highlights
rail_rows ──▶ hit_text
AddedList._ordered ──▶ added_order
AddedList.compose ──▶ added_rows
AddedList.compose ──▶ added_order
CaptureView._paint ──▶ note_count
CaptureView._paint ──▶ prune_dumped
