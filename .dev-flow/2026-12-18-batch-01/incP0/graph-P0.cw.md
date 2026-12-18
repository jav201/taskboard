# Code-Wire prototype — incP0 (tray.py new, app.py, ribbon.py, keymap.py) — the notice tray

Only the differences from `graph-baseline-P0.cw.md`: the new and changed nodes. Contracts and
examples come from `01-requirements.md`; every quoted value is in `incP0/examples/examples.json`
(`examples/compute_examples.py`). TODAY Friday 2026-12-18, the clock 12:34:56.

Removed from the baseline (no node here, no code after): `followup_notice_lines`,
`toast_content_width`, `START_NOTICE_MAX`, `NOTICE_FOOTER` (incG4's box; LLR-5807.2 and the
superseded LLR-5732.1/.2, LLR-5733.4/.5). Kept as in the baseline and read by the new nodes:
`read_board_quiet`, `notice_lanes`, `switch_board`'s refusals, `jump_to`, `format_outcome`,
`Ribbon.update_clock`, `app_bindings`.

Design decisions the requirements leave to the design (probes in `evidence/`):
- the toolkit keeps its notification list and mounts its toast widgets, but the app stylesheet
  hides them (`Toast { visibility: hidden; }`): the list and `Toast.render()` that 361 + 8 test
  sites read stay valid, and no box paints (`e1-toast-hidden-probe.txt`);
- the toast row is a `NoticeLine` mounted on the screen on top, on its own layer, docked at the
  bottom two rows up, sized to its text and pushed right by its left margin: the board layer
  keeps its regions, the clock text left of it stays painted, modals and full screens get it on
  their row `H − 3` (`e1-overlay-probe.txt`);
- the panel is docked right on the main screen and sized `H − 3` rows on every resize; a
  full-height dock lies over the statusbar, and a horizontal row would catch the strips the app
  mounts `after="#viewport"` (`e1-panel-dock-probe.txt`).

## Nodes

one_line
req: LLR-5802.4
in: str value
out: str line
func: NEW pure: `models.strip_controls`, split at newlines, each line's whitespace runs made one space and trimmed, empty lines dropped, joined with ` · `
module: taskboard/tray.py
examples: (TC-6610) `"first line\r\n\r\n  second\tline  \nthird"` → `first line · second line · third`
examples: (TC-6610) `"a\x1b[31mred\x07\tb\r\nc\x00d\x7f\x9b"` → `a[31mred b · cd`

kept_text
req: LLR-5802.1, LLR-5802.2, LLR-5802.3, LLR-5802.5
in: str message; bool markup
out: str text
func: NEW pure: markup on → `Content.from_markup(message).plain`, the raw message when that raises; markup off → the message as given; then `one_line`, cut to 1,000 cells with `views.clip`
module: taskboard/tray.py
examples: (TC-6607) markup off `[b]bold[/b] [LINK=http://e]x [@click=app.quit]q[/] :smile: back\slash \` → the same text
examples: (TC-6608) markup on `[b]ok[/b] done` → `ok done`
examples: (TC-6609) markup on `a [/] b [LINK=http://e]x` → the raw text, no raise
examples: (TC-6611) `"x" * 5000` → 1,000 cells ending `x…`

Tray.record
req: LLR-5801.1, LLR-5801.2, LLR-5801.5, LLR-5805.2, LLR-5805.4
in: Tray self; Notice notice
out: None
func: NEW: puts the notice first (newest first); drops the oldest beyond 1,000
module: taskboard/tray.py
examples: (TC-6605) 1,001 notices `n0 … n1000` → 1,000 kept, first `n1000`, last `n1`

Tray.unseen
req: LLR-5805.1, LLR-5804.2
in: Tray self
out: int count
func: NEW: the number of kept notices with `seen` false
module: taskboard/tray.py
examples: (TC-6629) the fixture session (9 notices, 2 outcomes recorded seen) → `7`

Tray.mark_seen
req: LLR-5805.3
in: Tray self
out: None
func: NEW: every kept notice `seen` true
module: taskboard/tray.py
examples: (TC-6631) after it → `unseen()` `0`

live_groups
req: LLR-5806.1, LLR-5806.2, LLR-5806.3
in: list lanes; date today
out: LiveGroups groups
func: NEW pure: over `notice_lanes`' `(name, colour, board?, state)` in order: a state → a bad-board row; else each unarchived project's `entries.open_roadblocks(p, today)` — `silent_days` not None → G1, `next == today` → G2 — with owner text, stage name (`no stage`), project and board names flattened, the board's path, ids, `last_note`, `next`
module: taskboard/tray.py
examples: (TC-6633) the fixture lanes → G1 `e1` (3d, Desarrollo), `o-e2` (4d, Operación), `g-e1` (2d, Operación); bad `Calidad: file unreadable`, `Legal: file missing`; G2 `e3`
examples: (TC-6635) the same lanes on 2026-12-19 → G1 `e1`, `e3`, `o-e2`, `g-e1`; G2 empty

toast_room
req: LLR-5803.3
in: int width; int clock_cells
out: int room
func: NEW pure: `max(1, max(width - clock_cells - 1, min(60, width - 10 - 1)))`
module: taskboard/tray.py
examples: (TC-6615) clock cells 72 → 123, 121, 60, 60, 60, 49, 29, 19, 13 at 196, 194, 120, 118, 80, 60, 40, 30, 24
examples: (TC-6615) clock cells 91 (the two longest city names) → 104 at 196, 60 at 120 and 80

toast_row
req: LLR-5803.2, LLR-5803.4, LLR-5803.6, LLR-5802.6
in: str severity; str source; str text; int room
out: Text row
func: NEW pure: `▌ <glyph> <body>  · y ` (body `<source>: <text>`, `<source>`, or `<text>`); whole when it fits; else the body cut so the row is `room` cells with the fixed parts whole; else the whole row clipped; tones by severity, source `hd`, text `ink`, `  · ` `dim`, `y` bold `bright`, background `#1b2431`; a `Text` piece, no markup parser
module: taskboard/tray.py
examples: (TC-6614) warning `Links`, room 123 → `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and still blocked: Login con SSO waits on it  · y `
examples: (TC-6616) the same at room 60 → `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and st…  · y `
examples: (TC-6614) information `Report`, three lines, room 123 → `▌ • Report: Report written: desarrollo-2026-12-18.html · /home/<you>/boards/reports · o opens it (10 s)  · y `
examples: (TC-6616) room 13 → `▌ ! Li…  · y `

start_toast_row
req: LLR-5807.1
in: int n; int room
out: Text row
func: NEW pure: `toast_row`'s rule with glyph `▲` (`over`), body `<n> roadblock[s] without follow-up`, suffix `  · y lists it ` / `  · y lists them `
module: taskboard/tray.py
examples: (TC-6639) n 3, room 123 → `▌ ▲ 3 roadblocks without follow-up  · y lists them `
examples: (TC-6639) n 1, room 60 → `▌ ▲ 1 roadblock without follow-up  · y lists it `

panel_lines
req: LLR-5810.1, LLR-5810.2, LLR-5810.3, LLR-5810.4, LLR-5810.5, LLR-5810.6, LLR-5810.7, LLR-5802.6
in: LiveGroups live; list notices; int cursor; int width; date today; Notice? undo_notice
out: tuple(list lines, list row_of_line)
func: NEW pure: the title row, then G1 (its rule `WITHOUT FOLLOW-UP <N>`, roadblock rows, bad rows), G2 (`FOLLOW-UP DUE TODAY <N>`), G3 (`THIS SESSION <K> · newest first`), each line exactly `width` cells; the cursor row expanded; ` · u undo` on `undo_notice` only; `  no notices this session` when empty; the row each line belongs to
module: taskboard/tray.py
examples: (TC-6653) width 53 → line 0 `NOTICES                         ↑↓ ↵ go · y esc close`
examples: (TC-6655) width 53, cursor 0 → lines 2–4 `▲ El proveedor no entrega la API de pagos   3d silent`, `  @maria · Integración · Portal Acme · Desarrollo    `, `  last note Mon Dec 14 · follow-up was due Tue Dec 15`
examples: (TC-6658) width 53 → line 18 `11:15 ✓ Pruebas de carga moved to Integraci… · u undo`
examples: (TC-6654) empty groups and no notice, width 53 → `NOTICES …`, `  no notices this session`

NoticeLine.show_row
req: LLR-5803.1, LLR-5803.5, LLR-5803.7
in: NoticeLine self; Text row
out: None
func: NEW: the one toast row of its screen: paints `row`, sets its left margin to `screen width − cells(row)` so its last cell is the screen's last column, restarts its single 6-s timer (a newer row replaces the older one at once)
module: taskboard/tray.py
examples: (TC-6613) at 80×24 → row 21 `  12:34:56 · Fri 18 ▌ ! Links: Pasarela de pagos is due Mon Dec 21 and st…  · y `
examples: (TC-6617) rows A at 0 s and B at 4 s → B shows until 10 s, then the clock row as before

NoticeLine.expire
req: LLR-5803.1
in: NoticeLine self
out: None
func: NEW: the timer's end: removes the row, so the clock row paints as with no notice
module: taskboard/tray.py
examples: (TC-6613) at 6.0 s → row `H − 3` equals the clock row with no notice

TrayPanel.render
req: LLR-5809.1, LLR-5809.2, LLR-5811.3
in: TrayPanel self
out: Text frame
func: NEW: `panel_lines` at its content width, the title row pinned and the list window scrolled just enough to show every line of the cursor row
module: taskboard/tray.py
examples: (TC-6663) 80×24, cursor on the last row → `panel.80x24.visible_cursor_last` (first row `NOTICES …`)

TrayPanel.on_click
req: LLR-5811.5
in: TrayPanel self; Click event
out: None
func: NEW: maps the clicked line to its row (`row_of_line`); a row → the app's cursor on it and its jump; a title or rule line → nothing
module: taskboard/tray.py
examples: (TC-6665) a click on the `Falta acceso VPN` row's second line → cursor 1, the board switches to Operación

format_counter
req: LLR-5804.1, LLR-5804.2, LLR-5804.4
in: int n; int m; bool rows; int width
out: Text counter
func: NEW pure: parts by width (≥150: `▲ <n> without follow-up`, `<m> new`, `y notices`; ≥100: `▲ <n>`, `<m> new`, `y notices`; else `▲<n>`, `<m>`, `y`), a part only while its count is above 0, `y` only while `rows`; P1 and P2 joined ` · `, two spaces before P3; tones over, frame, bright, mut; no accent
module: taskboard/ribbon.py
examples: (TC-6623) `(3, 7, True, 194)` → `▲ 3 without follow-up · 7 new  y notices`; `(3, 7, True, 78)` → `▲3 · 7  y`
examples: (TC-6624) `(0, 0, True, 194)` → `y notices`; `(0, 0, False, 194)` → empty

StatusLine._paint
req: LLR-5804.3, LLR-5804.5
in: StatusLine self
out: None
func: CHANGED: reads the app's counts (`N`, `M`, rows); `format_counter` at the content width; the outcome through the shipped `format_outcome` at `width − cells(counter) − 2` (the whole width with no counter); the counter right-aligned; one row
module: taskboard/ribbon.py
examples: (TC-6625) at 196 → `Pruebas de carga moved to Integración · u undo` … `▲ 3 without follow-up · 7 new  y notices` (194 cells)
examples: (TC-6625) at 80 → `Pruebas de carga moved to Integración · u undo                       ▲3 · 7  y`

TaskboardApp.__init__
req: HLR-5801, LLR-5801.6, LLR-5806.4, LLR-5806.5
in: TaskboardApp self; str|Path? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: CHANGED: also `self.tray = Tray()`, `self._tray_open = False`, `self._tray_cursor = 0`, `self._tray_live` (LiveGroups, empty until the start moment) and the other boards' part of it; nothing written
module: taskboard/app.py
examples: (TC-6606) a fresh app → `tray.notices` `[]`, `_tray_open` `False`, the counter empty

TaskboardApp.compose
req: LLR-5809.1, LLR-5809.2
in: TaskboardApp self
out: ComposeResult widgets
func: CHANGED: also yields `TrayPanel#tray` (hidden) after `#statusbar`
module: taskboard/app.py
examples: (TC-6649) at 196×62 with the panel closed → `#viewport` 196×59, `#tray` not displayed

TaskboardApp.notify
req: LLR-5801.1, LLR-5801.4, LLR-5802.1, LLR-5802.2, LLR-5802.3, LLR-5803.1, LLR-5803.5, LLR-5803.8, LLR-5805.4
in: TaskboardApp self; str message; str title = ""; str severity = "information"; float? timeout = None; bool markup = True
out: None
func: NEW override: a `Notice` (`at` now, severity, source `one_line(title)`, `kept_text(message, markup)`, the open board's name, no target, `seen` while the panel is open) into `tray.record`; the counter repainted; the toast row on the screen on top (none before a screen exists); then `super().notify(...)` with the five values unchanged
module: taskboard/app.py
examples: (TC-6601) `notify("x", title="T", severity="error")` → one notice `error`/`T`/`x`/`Desarrollo`, no target; the toolkit list gains one notification `x`, `T`, `error`
examples: (TC-6620) a call in `on_mount` before the first screen → kept, no toast, no raise

TaskboardApp.say_outcome
req: LLR-5801.2, LLR-5801.3, LLR-5805.2, LLR-5810.6
in: TaskboardApp self; str text; bool undo = True
out: None
func: CHANGED: also records an `outcome` notice, seen, with the selection's target on the real open board (none in a lens or with no selection), and marks it the undo notice while it is on the status line with `undo`; still posts no toast
module: taskboard/app.py
examples: (TC-6602) `]` on `Pruebas de carga` → a notice `outcome`, text `Pruebas de carga moved to Integración`, `undo` true, target `task` `t-carga`

TaskboardApp._notify_followups
req: LLR-5807.1, LLR-5807.2, LLR-5807.3, LLR-5806.4
in: TaskboardApp self
out: None
func: CHANGED: once per run: reads the live groups (`live_groups(notice_lanes(self), today)`), repaints the counter, and with N ≥ 1 shows `start_toast_row(N, room)` on the screen on top; records no notice; calls no `notify`
module: taskboard/app.py
examples: (TC-6639) the fixture after `enter` → the clock row ends `▌ ▲ 3 roadblocks without follow-up  · y lists them `; the counter `▲ 3 without follow-up  y notices`
examples: (TC-6642) only the bad boards → no start toast; the counter `y notices`

TaskboardApp._tray_read
req: LLR-5806.4, LLR-5806.5
in: TaskboardApp self; bool full
out: None
func: NEW: `full` → every active board read again (`notice_lanes`, `live_groups`); otherwise only the open board recounted from memory, the other boards' rows kept; then the counter repainted and the open panel repainted
module: taskboard/app.py
examples: (TC-6638) a follow-up on `e1` then `full=False` → G1 `o-e2`, `g-e1`; counter `▲ 2 without follow-up · 7 new  y notices`; no other board file read

TaskboardApp._repaint_counter
req: LLR-5804.5
in: TaskboardApp self
out: None
func: NEW: repaints every `StatusLine` in every screen of the stack
module: taskboard/app.py
examples: (TC-6628) a notice under `ProjectModal` → the main screen's status line ends `▲ 3 without follow-up · 8 new  y notices`

TaskboardApp.action_tray
req: LLR-5808.1, LLR-5808.2, LLR-5805.3, LLR-5811.2, LLR-5806.4
in: TaskboardApp self
out: None
func: NEW: closed → `_tray_read(full=True)`, `tray.mark_seen()`, cursor 0 at the top, the panel shown on the side (≥120) or over the board area (<120), the counter repainted; open → hidden, the board view back to its width and repainted
module: taskboard/app.py
examples: (TC-6643) `y` at 196×62 → `#tray` 56×59 at x 140, cursor 0, counter `▲ 3 without follow-up  y notices`
examples: (TC-6644) `y` again → `#tray` hidden, `#viewport` 196 wide

TaskboardApp.check_action
req: LLR-5808.3
in: TaskboardApp self; str action; tuple parameters
out: bool? allowed
func: CHANGED: `tray` is allowed only with one screen on the stack and no one-line strip mounted
module: taskboard/app.py
examples: (TC-6645) `tray` with `MoveConfirm` pushed → `False` (its own `y` confirms); under the home → `False`

TaskboardApp.action_cursor
req: LLR-5811.1, LLR-5811.4
in: TaskboardApp self; int delta
out: None
func: CHANGED: while the panel is open moves the tray cursor by `delta`, clamped, repaints the panel, and leaves the board's selection; otherwise as shipped
module: taskboard/app.py
examples: (TC-6660) 20 × `↓` from row 0 → row 14; the selected task unchanged

TaskboardApp.action_details
req: LLR-5812.1, LLR-5812.2, LLR-5813.5
in: TaskboardApp self
out: None
func: CHANGED: while the panel is open → `_tray_jump(cursor row)`; otherwise as shipped
module: taskboard/app.py
examples: (TC-6667) `↵` on row 0 → the gantt, `p-portal` focused, `stage_sel` `("entry", "p-portal", "e1")`, the panel open

TaskboardApp.action_focus_exit
req: LLR-5808.2
in: TaskboardApp self
out: None
func: CHANGED: while the panel is open → close it (the board's focus and search untouched); otherwise as shipped
module: taskboard/app.py
examples: (TC-6644) `esc` with `p-portal` focused and the panel open → panel hidden, `p-portal` still focused

TaskboardApp._tray_jump
req: LLR-5812.1, LLR-5812.2, LLR-5813.1, LLR-5813.2, LLR-5813.3, LLR-5813.4, LLR-5813.5
in: TaskboardApp self; int row
out: None
func: NEW: no target → nothing; leave a lens; another board → its registry entry by path (none and not open → `<name> is no longer one of your boards. Nothing was opened.`), `switch_board(bid)` (its shipped refusals; stop when the board did not change); entry/stage → gone → `No longer on <board>: <label>`, else gantt, focus, `stage_sel`, repaint, not drawn → `<label> is not drawn in the gantt`; task → gone → the same `No longer on …`, else `jump_to(id)`; the panel stays open, the cursor kept
module: taskboard/app.py
examples: (TC-6667) row 1 → board Operación, `o-acme` focused, `stage_sel` `("entry", "o-acme", "o-e2")`
examples: (TC-6670) a target on the missing Legal → `Legal: its file is missing (<boards>/legal.json). Nothing was opened.`; no file created
examples: (TC-6673) the `g-e1` row → `«Contrato sin firmar» is not drawn in the gantt`
examples: (TC-6674) the `Calidad: file unreadable` row → nothing changes, nothing recorded

TaskboardApp.switch_board
req: LLR-5806.4
in: TaskboardApp self; str bid
out: None
func: CHANGED: after a successful switch, `_tray_read(full=True)`
module: taskboard/app.py
examples: (TC-6637) a switch to Operación → the live groups re-read; every file unchanged but the switch's own shipped writes

TaskboardApp._tick
req: LLR-5806.4, LLR-5806.2
in: TaskboardApp self
out: None
func: CHANGED: at the date change, also `_tray_read(full=True)`
module: taskboard/app.py
examples: (TC-6635) into 2026-12-19 → `e3` moves from G2 to G1, counter `▲ 4 …`

TaskboardApp.refresh_view
req: LLR-5806.5, LLR-5809.1
in: TaskboardApp self
out: None
func: CHANGED: after the board repaint, `_tray_read(full=False)` once the start moment has passed; renders at the narrowed `#board` width while the side panel is open
module: taskboard/app.py
examples: (TC-6649) panel open at 196×62 → the board renders 140 wide

TaskboardApp.on_resize
req: LLR-5809.3
in: TaskboardApp self; Resize event
out: None
func: NEW: while the panel is open, side (≥120) or whole width (<120), the panel's height `H − 3`, the board view shown or hidden accordingly
module: taskboard/app.py
examples: (TC-6652) 196×62 → 100×30 → 196×62 → whole width (content 97), then side 56 with the board 140 wide

KEYMAP
req: LLR-5808.4
in: none
out: tuple(Key) keys
func: CHANGED: one row `Key("y", "y", "tray", "Notices", group="misc", bar=False)` after `S`
module: taskboard/keymap.py
examples: (TC-6646) 74 rows; the key bar text unchanged; `global_keys` gains `y Notices`

## Entities

[Data: Notice]
in: dataclass
desc: `at` datetime, `severity` information|warning|error|outcome, `source` str, `text` str (kept text), `board` str, `target` Target?, `undo` bool, `seen` bool (I-P0-2)

[Data: Target]
in: tuple
desc: `(board path, kind task|stage|entry, project id?, id)` (I-P0-2, replaces the pinned 3-tuple)

[Data: LiveGroups]
in: dataclass
desc: `silent`, `due_today` (rows: board, path, project id and name, entry id, text, owner text, stage name, last_note, next, silent_days) and `bad` (board, state); recomputed at the moments of LLR-5806.4–.5, never stored

[Data: Tray]
in: object
desc: the session list (newest first, ≤ 1,000), in memory only (LLR-5801.6)

[Data: Toolkit notification list]
in: Notifications
desc: unchanged: filled by `super().notify`; its `Toast` widgets mount but are hidden by the app stylesheet (LLR-5801.4, LLR-5803.9)

[Interface: I-G2-1]
desc: entries: `entries.open_roadblocks(project, today)` → `Roadblock(entry, opened, last_note, next, owner, silent_days)`, ISO dates

[Interface: I-P0-3]
desc: the status line seat: a `StatusLine` on any screen paints the app's counter; P2's Plan screen yields one and gets the counter (proposal, `e1-notes.md`)

[Outside: key y]
desc: printable `y`: Windows `uChar` and kitty `CSI 121 u` forms → key `y` (`evidence/e1-key-y-probe.txt`)

[Outside: Textual App.notify]
desc: Textual 8.2.8's method, now reached through the override's `super().notify`

[Outside: mouse click]
desc: a left click on a panel line

## Edges

[Outside: Textual App.notify] ──▶ TaskboardApp.notify
TaskboardApp.notify ──▶ kept_text
TaskboardApp.notify ──▶ one_line
kept_text ──▶ one_line
TaskboardApp.notify ──▶ Tray.record
Tray.record ──▶ [Data: Tray]
TaskboardApp.notify ──▶ toast_room
TaskboardApp.notify ──▶ toast_row
TaskboardApp.notify ──▶ NoticeLine.show_row
NoticeLine.show_row ──▶ NoticeLine.expire
TaskboardApp.notify ──▶ TaskboardApp._repaint_counter
TaskboardApp.notify ──▶ [Data: Toolkit notification list]
TaskboardApp.say_outcome ──▶ Tray.record
TaskboardApp.say_outcome ──▶ TaskboardApp._repaint_counter
TaskboardApp._notify_followups ──▶ TaskboardApp._tray_read
TaskboardApp._notify_followups ──▶ start_toast_row
TaskboardApp._notify_followups ──▶ NoticeLine.show_row
start_toast_row ──▶ toast_row
TaskboardApp._tray_read ──▶ live_groups
[Interface: I-G2-1] ──▶ live_groups
TaskboardApp._tray_read ──▶ [Data: LiveGroups]
TaskboardApp._tray_read ──▶ TaskboardApp._repaint_counter
TaskboardApp._repaint_counter ──▶ StatusLine._paint
StatusLine._paint ──▶ format_counter
[Data: Tray] ──▶ Tray.unseen
Tray.unseen ──▶ StatusLine._paint
[Data: LiveGroups] ──▶ StatusLine._paint
[Interface: I-P0-3] ──▶ StatusLine._paint
[Outside: key y] ──▶ TaskboardApp.action_tray
when: main screen alone, no one-line strip
TaskboardApp.check_action ──▶ TaskboardApp.action_tray
TaskboardApp.action_tray ──▶ TaskboardApp._tray_read
TaskboardApp.action_tray ──▶ Tray.mark_seen
TaskboardApp.action_tray ──▶ TrayPanel.render
TrayPanel.render ──▶ panel_lines
[Data: LiveGroups] ──▶ panel_lines
[Data: Tray] ──▶ panel_lines
TaskboardApp.action_cursor ──▶ TrayPanel.render
when: panel open
TaskboardApp.action_details ──▶ TaskboardApp._tray_jump
when: panel open
TaskboardApp.action_focus_exit ──▶ TaskboardApp.action_tray
when: panel open
[Outside: mouse click] ──▶ TrayPanel.on_click
TrayPanel.on_click ──▶ TaskboardApp._tray_jump
TaskboardApp._tray_jump ──▶ TaskboardApp.switch_board
TaskboardApp._tray_jump ──▶ TaskboardApp.jump_to
TaskboardApp._tray_jump ──▶ TaskboardApp.refresh_view
TaskboardApp._tray_jump ──▶ TaskboardApp.notify
TaskboardApp.switch_board ──▶ TaskboardApp._tray_read
TaskboardApp._tick ──▶ TaskboardApp._tray_read
when: the date changed
TaskboardApp.refresh_view ──▶ TaskboardApp._tray_read
TaskboardApp.on_resize ──▶ TrayPanel.render
TaskboardApp.compose ──▶ TrayPanel.render
TaskboardApp.__init__ ──▶ [Data: Tray]
KEYMAP ──▶ TaskboardApp.action_tray

> Requirement coverage (each HLR → its nodes):

> HLR-5801 → TaskboardApp.notify, TaskboardApp.say_outcome, Tray.record, TaskboardApp.__init__
> HLR-5802 → kept_text, one_line, toast_row, panel_lines
> HLR-5803 → TaskboardApp.notify, toast_room, toast_row, NoticeLine.show_row, NoticeLine.expire
> HLR-5804 → format_counter, StatusLine._paint, TaskboardApp._repaint_counter
> HLR-5805 → Tray.unseen, Tray.mark_seen, Tray.record, TaskboardApp.action_tray
> HLR-5806 → live_groups, TaskboardApp._tray_read, TaskboardApp.switch_board, TaskboardApp._tick, TaskboardApp.refresh_view
> HLR-5807 → TaskboardApp._notify_followups, start_toast_row
> HLR-5808 → KEYMAP, TaskboardApp.action_tray, TaskboardApp.check_action, TaskboardApp.action_focus_exit
> HLR-5809 → TaskboardApp.compose, TaskboardApp.action_tray, TaskboardApp.on_resize, TrayPanel.render, TaskboardApp.refresh_view
> HLR-5810 → panel_lines, TrayPanel.render
> HLR-5811 → TaskboardApp.action_cursor, TrayPanel.render, TrayPanel.on_click
> HLR-5812 → TaskboardApp.action_details, TaskboardApp._tray_jump
> HLR-5813 → TaskboardApp._tray_jump
