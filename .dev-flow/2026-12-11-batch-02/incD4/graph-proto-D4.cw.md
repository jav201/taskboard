# Code-Wire prototype — incD4 (app.py, modals.py) — the recent block, the four counts and the pad's ink

Only the differences from `graph-baseline-D4.cw.md`: six new nodes, seven changed ones and the two
key seats the pad gains. Every requirement of `incD4/01-requirements.md` (HLR-5531..5538,
LLR-5531.1..5538.5) is named by at least one node below, and every example is a value from that
file's thresholds, computed in `incD4/examples/examples.json` at now `2026-12-11T09:30:00`.

## Nodes

pad_highlights
req: HLR-5536, LLR-5536.1, LLR-5536.2, LLR-5536.3, LLR-5536.4, LLR-5536.5, LLR-5536.7, LLR-5536.8
in: list[str] lines
out: dict[int, list[tuple[int, int, str]]] spans
func: NEW: the pad's span map in Textual's UTF-8 byte offsets — each note's first visible row (`note_parts` + `image_name`) as `pad.title` over the row, or, when a pen colour lies on that row, `pad.title_bold` (bold, no colour) first and the pen's own spans after it (R-E1-47); a wait line as `pad.wait` over the row, the wait tone winning over a URL on it; any other row's URLs (incD1's token, at most 2 000 cells) as `pad.url`; a divider row, a line over `INK_MAX_LINE` (2 000) and a text that cannot be UTF-8 encoded give no span
module: taskboard/app.py
examples: (TC-5843) the pad example's row `0` `Arreglar el login` → one `pad.title` span `[0, 17)`; its row `2` `____` → no entry
examples: (TC-5845) the pad example's row `1` `ver https://portal.example.com/login hoy` → one `pad.url` span `[4, 36)`
examples: (TC-5844) the pad example's row `7` `wait @maria https://hint.example/w` → one `pad.wait` span `[0, 34)` and no `pad.url`
examples: (TC-5843) line `::b:: Arreglar el login` → `pad.title_bold` `[0, 23)` then `pen.mark` `[0, 6)` and `pen.blue` `[6, 23)`
examples: (TC-5849) a first line that is a URL and a body line of 2 001 cells → the title span only, no span on the long row
examples: (TC-5850) a text holding `\ud800 x` → no span at all

age_label
req: HLR-5533, LLR-5533.1, LLR-5533.2, LLR-5533.3, LLR-5533.4, LLR-5533.5
in: str at; datetime now
out: str label
func: NEW: a filing's age — under 60 s `just now`; else `N min` with `round(secs / 60)` while under 60 min; else `N h` with `round(secs / 3600)` while under 24 h; else `1 day` / `N days` with `round(secs / 86400)` (Python's round, half to even); a stamp later than `now` is `just now`
module: taskboard/app.py
examples: (TC-5832) at `2026-12-11T09:29:30` now `2026-12-11T09:30:00` → `just now`
examples: (TC-5833) 60 s → `1 min`; 90 s → `2 min`; 3 540 s → `59 min`
examples: (TC-5834) 3 600 s → `1 h`; 5 400 s → `2 h`; 82 800 s → `23 h`
examples: (TC-5835) 86 400 s → `1 day`; 129 600 s → `2 days`; 604 800 s → `7 days`
examples: (TC-5836) at `2026-12-11T09:30:30` now `2026-12-11T09:30:00` → `just now`

recent_rows
req: HLR-5532, HLR-5534, LLR-5532.1, LLR-5532.3, LLR-5532.4, LLR-5532.5, LLR-5532.6, LLR-5534.1, LLR-5534.2
in: list[dict] entries; dict[str, tuple[str, str]] projects; datetime now
out: list[dict] rows
func: NEW: the store's `dumped` list pruned (`prune_dumped`) and read in reverse, so newest first (R-E1-45), at most five; each row carries `title`, `project` (the readable board's name, else the project text the record stored, R-E1-40), `colour` (that project's, else `violet`) and `age` (`age_label`); no kept filing or no fresh one gives no rows
module: taskboard/app.py
examples: (TC-5826) the seven-record example store (six kept) → five rows, `✓ Arreglar el login · Portal cliente · 3 min` first and `✓ Documentar la API · p-gone · 5 days` last, with `Pintar las paredes` left out
examples: (TC-5828) the stored texts `Huerta antigua` and `p-huerta` → `Pintar la valla · Huerta antigua · 2 h` in `violet` and `Regar los tomates · Huerta · 1 h` in `green`
examples: (TC-5829) one record whose `at` is `yesterday` → the five example rows and no row for it
examples: (TC-5830) a record 691 200 s old → left out; one 604 800 s old → kept and `7 days`
examples: (TC-5837) an empty `dumped` → no rows
examples: (TC-5838) every record 691 200 s old → no rows

head_counts
req: HLR-5538, LLR-5538.3, LLR-5538.5
in: list[RailNote] rail_notes
out: tuple(int notes, int to_file, int waiting, int loose) counts
func: NEW: the four header counts from the rail's notes — `waiting` when the note's `wait` is set (incD3's field), `to file` when it does not wait and its chosen option is not `+ new project` (`chosen is not None`), `loose` otherwise, so the three state counts always sum to the note count (R-E1-43)
module: taskboard/app.py
examples: (TC-5859) the frame's eleven notes — six with a project or a task chosen, one waiting, four `+ new project` → counts `(11, 6, 1, 4)`
examples: (TC-5857) five notes, two with a project chosen, one waiting, two `+ new project` → counts `(5, 2, 1, 2)`

capture_head
req: HLR-5538, LLR-5538.1, LLR-5538.2, LLR-5538.4
in: int notes; int to_file; int waiting; int loose; int unread; int width
out: Text head
func: CHANGED: `CAPTURE` in accent, then the four counts — `  <n> note[s]` mut, ` · <A> to file` accent, ` · <W> waiting` soon, ` · <L> loose` dim — and then the shipped ` · <U> board[s] not read` in amber after them (R-E1-44); truncated to width
module: taskboard/app.py
examples: (TC-5855) `11, 6, 1, 4` unread `0` → `CAPTURE  11 notes · 6 to file · 1 waiting · 4 loose`
examples: (TC-5855) `1, 0, 0, 1` unread `0` → `CAPTURE  1 note · 0 to file · 0 waiting · 1 loose`
examples: (TC-5858) `2, 1, 0, 1` unread `2` → `CAPTURE  2 notes · 1 to file · 0 waiting · 1 loose · 2 boards not read`

rail_rows
req: HLR-5531, HLR-5532, HLR-5537, LLR-5531.1, LLR-5531.2, LLR-5531.3, LLR-5531.4, LLR-5531.5, LLR-5532.2, LLR-5532.6, LLR-5537.1, LLR-5537.2, LLR-5537.3, LLR-5537.4
in: list[RailNote] notes; int? cur; int width; bool wide; list[dict] recent
out: Text rail
func: CHANGED: the notes as today, with the `why` words in dim (R-E1-18), a waiting note's wait line in soon in place of its destination line and, under it, the dim `then → <destination>` line in the `why` line's seat (R-E1-37), and a loose note's `· loose — stays here`; when wide, after the notes the `recent` block — a forty-`─` dim rule, then `recent`, then the rows `✓ <title> · <project> · <age>` with the project in its colour and the row clipped to the width — drawn only when `recent` holds a row, and never the shipped `✓ dumped` line
module: taskboard/app.py
examples: (TC-5821) the six-filing store at 196x62 → the line after the notes is the forty-`─` rule and the line after it `recent`
examples: (TC-5822) the same block → every cell of the rule and of `recent` `#5b6675`
examples: (TC-5823) at 99x30 → no `recent` and no forty-`─` rule; at 100x30 → both
examples: (TC-5824) three kept filings → no `✓ dumped` line, the block's five rows last
examples: (TC-5825) no note and one kept filing → `no notes yet`, the rule, `recent` and one row
examples: (TC-5827) a 97-cell row → `✓ Documentar la API del portal para el equipo d…`, 48 cells
examples: (TC-5828) the stored text `Huerta antigua` → `✓ Pintar la valla · Huerta antigua · 2 h` with those cells `#a78bfa`
examples: (TC-5831) `Huerta` `#4ade80`, `Coche` `#e879f9`, `Portal cliente` `#60a5fa`
examples: (TC-5851) a task destination `→ add to: Arreglar el login · Portal cliente ▰▰▰` → `add to: ` `#2dd4bf`, the title's and the project's cells `#60a5fa`
examples: (TC-5852) `why login · arreglar · portal` → every word `#5b6675`
examples: (TC-5853) a loose note → `· loose — stays here` in `#5b6675`, no `→` line and no `why` line
examples: (TC-5854) a waiting note that matches nothing → `⧗ waiting on @maria · since Dec 9 (2 days)` then `then → + new project` in `#5b6675`, no loose line and no `why` line

PadArea.__init__
req: HLR-5536, LLR-5536.1, LLR-5536.2, LLR-5536.3
in: PadArea self; str text = ""; str? id = None
out: None
func: CHANGED: registers the pad's four styles through `InkArea`'s new `extra_styles` — `pad.title` (bold bright), `pad.title_bold` (bold only, R-E1-47), `pad.wait` (soon), `pad.url` (underlined) — and keeps the shipped pen theme and the ghost placeholder
module: taskboard/app.py
examples: (TC-5843) a pad opened over `::b:: Arreglar el login` → its theme holds `pad.title_bold` bold and `pen.blue` `#60a5fa`, and the row keeps both
examples: (TC-5845) a pad opened over a URL line → `pad.url` carries `underline`

PadArea._build_highlight_map
req: HLR-5536, LLR-5536.5, LLR-5536.6, LLR-5536.7, LLR-5536.8
in: PadArea self
out: None
func: NEW override: `super()` fills the pen map (`ink_highlights`), then the pad's own spans are merged over it, so a first line keeps its pen's cells and gains the pad's title span beneath them; a text that cannot be encoded, or any failure, leaves the pen map (or none) and the pad editable
module: taskboard/app.py
modify: [Data: TextArea._highlights] (replace)
examples: (TC-5848) the body line `nota ::b:: ask ::` → `ask` carries `pen.blue` and no pad span
examples: (TC-5847) row `3` `wait @maria` as a note's first line → `pad.title` only, no `pad.wait`
examples: (TC-5850) a pad holding `\ud800 x` → the map is empty, the view opens and a typed `y` reaches the pad

InkArea.__init__
req: HLR-5536, LLR-5536.1, LLR-5536.2, LLR-5536.3
in: InkArea self; str text = ""; str? id = None; dict? extra_styles = None
out: None
func: CHANGED: an optional `extra_styles` map merged into the registered `taskboard-ink` theme beside the six `pen.<tone>` styles and `pen.mark`, so a subclass adds styles without a second tokeniser or a copied pen table; every other caller passes none
module: taskboard/modals.py
examples: (TC-5843) `extra_styles` holding `pad.url` → the theme has it beside `pen.blue`, and `#f-notes`'s area (no extra styles) is unchanged

CaptureView._paint
req: HLR-5531, HLR-5535, LLR-5531.1, LLR-5532.1, LLR-5535.2, LLR-5538.3
in: CaptureView self
out: None
func: CHANGED: builds the rail's notes once, then paints the head with `capture_head(*head_counts(rail_notes), self.unread, w - 2)`, the rail with `rail_rows(..., wide, recent_rows(self.app.inbox.dumped, projects, datetime.now()))` — the projects read from the lanes' readable boards — and the key row with `key_line(CAPTURE_KEYS, w - 2)`, which now carries `alt+r recent`; runs on mount, resize, resume and every text change
module: taskboard/app.py
examples: (TC-5857) four notes, then `alt+l` and a fifth typed → the head reads `CAPTURE  5 notes · 2 to file · 1 waiting · 2 loose`
examples: (TC-5821) one kept filing → `rail_rows` receives one row, so the block is drawn
examples: (TC-5840) the pad at 196x62 → the key row holds `alt+d dump   alt+o other   alt+r recent   alt+n new project`

CaptureView.action_recent
req: HLR-5535, LLR-5535.1, LLR-5535.3, LLR-5535.4
in: CaptureView self
out: None
func: NEW: `alt+r` — reads the newest kept filing (`inbox.last_dump(datetime.now())`) and pushes `AddedList(target=(entry["board"], entry["task"]))`; with no kept filing, or a target the list does not hold (archived, deleted, on a board it could not read), it pushes `AddedList()` with no target, so the cursor rests on row 0 and nothing is said (R-E1-41)
module: taskboard/app.py
examples: (TC-5839) the newest filing names `Old one`, the list's first row is `Newer` → the list opens with `▶` on `Old one`'s row
examples: (TC-5841) an empty store with two added tasks → the list opens on its first row, no toast
examples: (TC-5842) the filing's task archived → the list opens on its first row

AddedList.__init__
req: HLR-5535, LLR-5535.1, LLR-5535.4
in: AddedList self; tuple(str, str)? target = None
out: None
func: CHANGED: keeps an optional `(board path, task id)` target for `compose`; `sel` 0, `newest` True and `show_archived` False as today
module: taskboard/app.py
examples: (TC-5839) target `("/b/board.json", "t-old")` → the list holds it and `sel` is still `0` until the rows are read

AddedList.compose
req: HLR-5535, LLR-5535.1, LLR-5535.4
in: AddedList self
out: ComposeResult screen
func: CHANGED: after `board_lanes`, `added_rows` and `_ordered()`, places `sel` on the row whose `(str(row.board.path), row.task.id)` equals the target, else leaves it 0; the order (newest first) and the hidden archived rows are unchanged, so an archived, deleted or unreadable target falls back to the first row
module: taskboard/app.py
examples: (TC-5839) `Old one` is a row while `Newer` is first → `sel` is `Old one`'s row
examples: (TC-5842) the target's task archived → `sel` `0`

## Entities

[Data: CAPTURE_KEYS]
in: list[tuple[str, str]]
desc: the pad's key row; `alt+r recent` joins it between `alt+o other` and `alt+n new project` (LLR-5535.2), so the wide row reads `alt+d dump   alt+o other   alt+r recent   alt+n new project`

[Data: CaptureView.BINDINGS]
in: list[Binding]
desc: the capture view's own key seat; gains `Binding("alt+r", "recent", "", priority=True)` (LLR-5535.1). `alt+r` has no entry in `keymap.py` and no other screen binds it, so the press reaches the action with the pad focused

[Data: TextArea._highlights]
in: dict[int, list[tuple[int, int, str]]]
desc: the span map Textual paints, UTF-8 byte offsets per row; `InkArea` fills the pen's spans and `PadArea` merges the pad's over them

## Edges

CaptureView._paint ──▶ head_counts
CaptureView._paint ──▶ recent_rows
CaptureView._paint ──▶ capture_head
CaptureView._paint ──▶ rail_rows
recent_rows ──▶ age_label
recent_rows ──▶ prune_dumped
rail_rows ──▶ hit_text
PadArea._build_highlight_map ──▶ pad_highlights
pad_highlights ──▶ ink_highlights
pad_highlights ──▶ note_parts
CaptureView.action_recent ──▶ Inbox.last_dump
CaptureView.action_recent ──▶ AddedList.__init__
AddedList.compose ──▶ AddedList._ordered
[Data: CAPTURE_KEYS] ──▶ CaptureView._paint
[Data: CaptureView.BINDINGS] ──▶ CaptureView.action_recent
when: the capture view has focus and `alt+r` is pressed
