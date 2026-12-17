# Code-Wire prototype — incD4 (app.py, modals.py) — the recent block, the four counts and the pad's ink

Only the differences from `graph-baseline-D4.cw.md`: seven new nodes, nine changed ones and the two
key seats the pad gains. Every requirement of `incD4/01-requirements.md` (HLR-5531..5538,
LLR-5531.1..5538.5) is named by at least one node below, and every example is a value from that
file's thresholds, computed in `incD4/examples/examples.json` at now `2026-12-11T09:30:00`.

## Nodes

pad_highlights
req: HLR-5536, LLR-5536.1, LLR-5536.2, LLR-5536.3, LLR-5536.4, LLR-5536.5, LLR-5536.7, LLR-5536.8
in: list[str] lines; dict? pen = None
out: dict[int, list[tuple[int, int, str]]] spans
func: NEW: the pad's span map in Textual's UTF-8 byte offsets (R-E3-2: char spans converted once, here) — each note's first visible row (`note_parts` + `_title_row`, E3-incD4-10) as `pad.title` over the row, or `pad.title_bold` (bold, no colour) when a pen colour lies on it (R-E1-47); a wait line (`wait_target`, I-D3-1) as `pad.wait` over the cells no pen colours, so a pen keeps its cells and the rest take `soon` (R-E3-9); a URL (`url_spans`, I-D1-1) as `pad.url`, which adds its underline to any colour and also to a wait line's URL; a first row that is a wait line or holds a URL takes only its title span (LLR-5536.5); a divider row, a row at or below `INK_MAX_ROWS` (120), a line over `INK_MAX_LINE` (2 000) and a text that cannot be UTF-8 encoded give no span. `pen` is the map the caller already has; without it the one tokeniser runs once.
module: taskboard/app.py
examples: (TC-5843) the pad example's row `0` `Arreglar el login` → one `pad.title` span `[0, 17)`; its row `2` `____` → no entry
examples: (TC-5843) `Arreglar el botón` (17 characters, 18 bytes) → one `pad.title` span `[0, 18)` (R-E3-2)
examples: (TC-5845) the pad example's row `1` `ver https://portal.example.com/login hoy` → one `pad.url` span `[4, 36)`
examples: (TC-5845) the same URL twice on one line → `[4, 23)` and `[26, 45)`; `foohttps://x.example/a` → no span; `https://x.example/a(b)` → `[4, 26)`; the non-ASCII `ver el botón https://x.example/a hoy` → `[14, 33)` (R-E3-1)
examples: (TC-5844) the pad example's row `7` `wait @maria https://hint.example/w` → `pad.wait` `[0, 34)` and `pad.url` `[12, 34)` (R-E3-9); `wait` alone → no span, `wait:` → `[0, 5)` (E3-incD4-9)
examples: (TC-5848) `nota ::b:: ver https://x.example/w ::` → `pad.url` `[15, 34)` before the pen's spans `[5, 11)`, `[11, 34)`, `[34, 37)`; `wait @maria ::b:: luego :: y espera` → `pad.wait` `[0, 12)` and `[26, 35)`, the pen's `[12, 18)`, `[18, 23)`, `[23, 26)` (R-E3-9)
examples: (TC-5843) line `::b:: Arreglar el login` → `pad.title_bold` `[0, 23)` (the pen's spans follow it, from the caller)
examples: (TC-5849) a body line of 2 001 characters → no span on it, the title still spanned; a pad of 1 000 notes → the title rows under 120 only (E3-incD4-12)
examples: (TC-5850) a text holding `\ud800 x` → no span at all

age_label
req: HLR-5533, LLR-5533.1, LLR-5533.2, LLR-5533.3, LLR-5533.4, LLR-5533.5
in: str at; datetime now
out: str label
func: NEW: a filing's age — under 60 s `just now`; else `N min` with `round(secs / 60)` while under 60 min; else `N h` with `round(secs / 3600)` while under 24 h; else `1 day` / `N days` with `round(secs / 86400)` (Python's round, half to even); a stamp later than `now` is `just now`
module: taskboard/app.py
examples: (TC-5832) at `2026-12-11T09:29:30` now `2026-12-11T09:30:00` → `just now`
examples: (TC-5833) 60 s → `1 min`; 90 s → `2 min`; 150 s → `2 min`; 3 540 s → `59 min`; the rounded 3 570 s → `1 h` (E3-incD4-14)
examples: (TC-5834) 3 600 s → `1 h`; 5 400 s → `2 h`; 82 800 s → `23 h`
examples: (TC-5835) 86 400 s → `1 day`; 129 600 s → `2 days`; 604 800 s → `7 days`
examples: (TC-5836) at `2026-12-11T09:30:30` now `2026-12-11T09:30:00` → `just now`

recent_rows
req: HLR-5532, HLR-5534, LLR-5532.1, LLR-5532.3, LLR-5532.4, LLR-5532.5, LLR-5532.6, LLR-5534.1, LLR-5534.2
in: list[dict] entries; dict[str, tuple[str, str]] projects; datetime now
out: list[dict] rows
func: NEW: the store's `dumped` list pruned (`prune_dumped`) and read in reverse, so newest first (R-E1-45), at most five; a dump's or an append's record (I-D2-1: an append's `title` is the target task's, its `project` the project's name or `no project`); each `title`/`project` cut at its first newline and to the rail's 48 characters before any `Text` is built (E3-incD4-11); each row carries `title`, `project` (the readable board's name when the record holds an id or an append holds a name, else the text the record stored, R-E1-40), `colour` (that project's, else `violet`) and `age` (`age_label`); no kept filing or no fresh one gives no rows
module: taskboard/app.py
examples: (TC-5826) the seven-record example store (six kept) → five rows, `✓ Arreglar el login · Portal cliente · 3 min` first and `✓ Documentar la API · p-gone · 5 days` last, with `Pintar las paredes` left out
examples: (TC-5828) the stored texts `Huerta antigua` and `p-huerta` → `Pintar la valla · Huerta antigua · 2 h` in `violet` and `Regar los tomates · Huerta · 1 h` in `green`
examples: (TC-5828) two append records (their `text` not their `title`) → `✓ Llamar al gestor · no project · 30 min` in `violet` and `✓ Revisar el widget · Huerta · 2 h` in `green` (E3-incD4-8)
examples: (TC-5827) a record whose title is 2 MB with newlines → one row, its title 48 `A`s, no newline (E3-incD4-11)
examples: (TC-5829) one record whose `at` is `yesterday` → the five example rows and no row for it
examples: (TC-5830) a record 691 200 s old → left out; one 604 800 s old at the example's `now` → kept and `7 days`
examples: (TC-5837) an empty `dumped` → no rows
examples: (TC-5838) every record 691 200 s old → no rows

head_counts
req: HLR-5538, LLR-5538.3, LLR-5538.5
in: list[RailNote] rail_notes
out: tuple(int notes, int to_file, int waiting, int loose) counts
func: NEW: the four header counts from the rail's notes — one per note `note_count` counts, the started one included (`_paint` hands it with no title) — `waiting` when the note's `wait` is set (incD3's field), `to file` when it does not wait and `option_key(chosen) != NEW_KEY` (one identity, E3-incD4-19), `loose` otherwise, so the three state counts always sum to the note count (R-E3-10, R-E1-43)
module: taskboard/app.py
examples: (TC-5859) the frame's eleven notes — six with a project or a task chosen, one waiting, four `+ new project` → counts `(11, 6, 1, 4)`
examples: (TC-5857) five notes, two with a project chosen, one waiting, two `+ new project` → counts `(5, 2, 1, 2)`
examples: (TC-5855) the pad `a\n____\n` → two notes, the started one loose → counts `(2, 0, 0, 2)` (R-E3-10)

capture_head
req: HLR-5538, LLR-5538.1, LLR-5538.2, LLR-5538.4
in: int notes; int to_file; int waiting; int loose; int unread; int width
out: Text head
func: CHANGED: `CAPTURE` in accent, then the four counts — `  <n> note[s]` mut, ` · <A> to file` accent, ` · <W> waiting` soon, ` · <L> loose` dim — and then the shipped ` · <U> board[s] not read` in amber after them (R-E1-44); truncated to width
module: taskboard/app.py
examples: (TC-5855) `11, 6, 1, 4` unread `0` → `CAPTURE  11 notes · 6 to file · 1 waiting · 4 loose`
examples: (TC-5855) `1, 0, 0, 1` unread `0` → `CAPTURE  1 note · 0 to file · 0 waiting · 1 loose`
examples: (TC-5855) `2, 0, 0, 2` unread `0` → `CAPTURE  2 notes · 0 to file · 0 waiting · 2 loose` (the started note, R-E3-10)
examples: (TC-5858) `2, 1, 0, 1` unread `2` → `CAPTURE  2 notes · 1 to file · 0 waiting · 1 loose · 2 boards not read`

option_key
req: LLR-5538.5
in: object opt
out: object key
func: NEW (E3-incD4-19): the one option identity — `(str(board_path), project_id)` for a project hit, `(str(board_path), project_id, task_id)` for a task hit (incD2's key, I-D2-2), `NEW_KEY` for `+ new project` — so `head_counts` and `CaptureView._key` read the same sentinel and no second `chosen is None` test exists.
module: taskboard/app.py
examples: (TC-5859) the chosen `None` → `NEW_KEY`; a task hit → its three-part key

CaptureView._key
req: LLR-5538.5
in: CaptureView self; object opt
out: object key
func: CHANGED: returns `option_key(opt)`, its signature unchanged from incD2's (I-D2-2)
module: taskboard/app.py
examples: (TC-5859) the chosen `None` → `NEW_KEY`

rail_rows
req: HLR-5531, HLR-5532, HLR-5537, LLR-5531.1, LLR-5531.2, LLR-5531.3, LLR-5531.4, LLR-5531.5, LLR-5532.2, LLR-5532.6, LLR-5537.2, LLR-5537.3, LLR-5537.4
in: list[RailNote] notes; int? cur; int width; bool wide; list[dict] recent
out: Text rail
func: CHANGED: the notes as today, with the `why` words in dim (R-E1-18) and a loose note's `· loose — stays here`; incD3's waiting lines (the `⧗` line and the dim `then → <destination>` in the `why` seat) are kept unchanged — they are incD3's drawing (E3-incD4-18); when wide, after the notes the `recent` block — a forty-`─` dim rule, then `recent`, then the rows `✓ <title> · <project> · <age>` with the `✓` bold `done`, the title `ink`, the separators `dim`, the project in its colour, the age `mut`, and the row clipped to the width (E3-incD4-13) — drawn only when `recent` holds a row, and never the shipped `✓ dumped` line. The destination's own colours are `hit_text`'s (E3-incD4-4)
module: taskboard/app.py
examples: (TC-5821) the six-filing store at 196x62 → the line after the notes is the forty-`─` rule and the line after it `recent`
examples: (TC-5822) the same block → every cell of the rule and of `recent` `#5b6675`
examples: (TC-5823) at 99x30 → no `recent` and no forty-`─` rule; at 100x30 → both
examples: (TC-5824) three kept filings → no `✓ dumped` line, the block's five rows last
examples: (TC-5825) no note and one kept filing → `no notes yet`, the rule, `recent` and one row
examples: (TC-5827) a 97-cell row → `✓ Documentar la API del portal para el equipo d…`, 48 cells; its `✓` `#3f9c6d`, title `#e6edf3`, separators `#5b6675`, age `#8b98a5`
examples: (TC-5828) the stored text `Huerta antigua` → `✓ Pintar la valla · Huerta antigua · 2 h` with those cells `#a78bfa`
examples: (TC-5831) `Huerta` `#4ade80`, `Coche` `#e879f9`, `Portal cliente` `#60a5fa`
examples: (TC-5852) `why login · arreglar · portal` → every word `#5b6675`
examples: (TC-5853) a loose note → `· loose — stays here` in `#5b6675`, no `→` line and no `why` line
examples: (TC-5854) a waiting note that matches nothing → `⧗ waiting on @maria · since Dec 9 (2 days)` then `then → + new project` in `#5b6675`, no loose line and no `why` line (incD3's drawing)

hit_text
req: HLR-5537, LLR-5537.1
in: object hit; int? width = None
out: Text text
func: CHANGED (E3-incD4-4): a task hit's `add to: ` prefix and its text are incD2's (LLR-5512.1); incD4 owns the destination's colour — the task's title and its project's name (or `no project`) in the project's colour — so LLR-5537.1 is drawn where the text is built, never re-implemented by `rail_rows`. A project hit and `+ new project` keep their shipped drawing.
module: taskboard/app.py
examples: (TC-5851) a task destination `Arreglar el login` of `Portal cliente` → the title's cells and the `Portal cliente` cells `#60a5fa`
examples: (TC-5851) a project destination `Huerta` → the `Huerta` cells `#4ade80`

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
func: NEW override: `super()` fills the pen map (`ink_highlights`), then `pad_highlights(lines, pen)` gets the map the view already has (no second tokeniser pass) and its spans are placed before the pen's on each row — the pen's list is kept, never replaced — so a pen keeps its hue, `soon` colours only the cells it leaves, and a URL's underline and a title's bold add (R-E3-9); a text that cannot be encoded, or any failure, leaves the pen map (or none) and the pad editable
module: taskboard/app.py
modify: [Data: TextArea._highlights] (replace)
examples: (TC-5848) the body line `nota ::b:: ask ::` → `ask` carries `pen.blue` and no pad span
examples: (TC-5848) a body line with a pen and a URL → `pad.url` then the pen's spans, so the URL cells are `#60a5fa` and underlined; a wait line with a pen → `pad.wait` gaps then the pen's spans, so the pen's word keeps its hue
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
func: CHANGED: builds one rail note per note `note_count` counts (the started note, no title, is handed to the head only — R-E3-10), then paints the head with `capture_head(*head_counts(head_notes), self.unread, w - 2)`, the rail with `rail_rows(notes_with_text, cur, …, wide, recent_rows(self.app.inbox.dumped, projects, datetime.now()))` — the projects read from the lanes' readable boards — and the key row with `key_line(CAPTURE_KEYS, w - 2)`, which now carries `alt+r recent`; runs on mount, resize, resume and every text change
module: taskboard/app.py
examples: (TC-5857) four notes, then `alt+l` and a fifth typed → the head reads `CAPTURE  5 notes · 2 to file · 1 waiting · 2 loose`
examples: (TC-5855) the pad `a\n____\n` → `head_counts` gets the one note plus the started one → `2 notes · … · 2 loose`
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
desc: the pad's key row; `alt+r recent` joins it between `alt+o other` and `alt+n new project` (LLR-5535.2), so the wide row begins with `alt+d dump   alt+o other   alt+r recent   alt+n new project` and then the shipped pairs (E3-incD4-15: the narrow layouts drop words, so the assertion is containment)

[Data: CaptureView.BINDINGS]
in: list[Binding]
desc: the capture view's own key seat; gains `Binding("alt+r", "recent", "", priority=True)` (LLR-5535.1). `alt+r` has no entry in `keymap.py` and no other screen binds it, so the press reaches the action with the pad focused

[Data: TextArea._highlights]
in: dict[int, list[tuple[int, int, str]]]
desc: the span map Textual paints, UTF-8 byte offsets per row; `InkArea` fills the pen's spans and `PadArea` places the pad's before them on each row (the pen's list is kept, never replaced — R-E3-9)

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
pad_highlights ──▶ _title_row
pad_highlights ──▶ url_spans
pad_highlights ──▶ wait_target
head_counts ──▶ option_key
CaptureView._key ──▶ option_key
CaptureView.action_recent ──▶ Inbox.last_dump
CaptureView.action_recent ──▶ AddedList.__init__
AddedList.compose ──▶ AddedList._ordered
[Data: CAPTURE_KEYS] ──▶ CaptureView._paint
[Data: CaptureView.BINDINGS] ──▶ CaptureView.action_recent
when: the capture view has focus and `alt+r` is pressed
