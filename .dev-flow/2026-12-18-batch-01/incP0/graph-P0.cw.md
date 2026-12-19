# Code-Wire prototype — incP0 (tray.py new, app.py, ribbon.py, keymap.py) — the notice tray

Only the differences from `graph-baseline-P0.cw.md`: the new and changed nodes. Contracts and
examples come from `01-requirements.md`; every quoted value is in `incP0/examples/examples.json`
(`examples/compute_examples.py`). TODAY Friday 2026-12-18, the clock 12:34:56.

Removed from the baseline (no node here, no code after): `followup_notice_lines`,
`toast_content_width`, `START_NOTICE_MAX`, `NOTICE_FOOTER` (incG4's box; LLR-5807.2 and the
superseded LLR-5732.1/.2, LLR-5733.4/.5). Kept as in the baseline and read by the new nodes:
`read_board_quiet`, `notice_lanes`, `switch_board`'s refusals, `jump_to`, `format_outcome`,
`Ribbon.update_clock`, `app_bindings`, and — after E3 (R-E3-B8-3) — `StatusLine._paint` and
`StatusLine.show`: the E1 change to `StatusLine._paint` is withdrawn, since the counter is its
own widget and `#statusline` paints the outcome alone at the width the layout leaves it.

Design decisions the requirements leave to the design (probes in `evidence/`):
- the toolkit keeps its notification list and mounts its toast widgets, but the app stylesheet
  hides them (`Toast { visibility: hidden; }`): the list and `Toast.render()` that 361 + 8 test
  sites read stay valid, and no box paints (`e1-toast-hidden-probe.txt`);
- the toast row is a `NoticeLine` mounted on the screen on top, on its own layer, docked on the
  screen's toast seat, sized to its text and pushed right by its left margin: the board layer
  keeps its regions, the clock text left of it stays painted (`e1-overlay-probe.txt`). E3
  (R-E3-B8-4, E3-P0-1): the seat is two rows up only on a screen that holds a `Ribbon` (the main
  screen, P2's Plan); every other screen gets it on its last row, a key line or a modal's empty
  zone, never over content. One toast row shows across the whole stack (E3-P0-2): showing one
  first ends the row on every other screen. The `y` hint shows only on the main screen
  (E3-P0-11);
- E3 (R-E3-B8-3, E3-P0-4): the counter is its own cell span `Counter#counter` beside
  `StatusLine#statusline` in one row (`StatusRow`); `#statusline` keeps its id and renders only
  the outcome, so the ~66 shipped exact reads of its render stay valid, and the statusbar stays
  3 rows;
- E3 (E3-P0-3): below 120 columns the full-width panel hides the board, so every action but the
  tray's closes it first (`run_action`), and a jump closes it after it lands;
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

source_of
req: LLR-5802.4, LLR-5802.5
in: str title
out: str source
func: NEW pure (E3-P0-17): `one_line(title)` cut to 1,000 cells with `views.clip`, as the text is
module: taskboard/tray.py
examples: (TC-6611) `"t" * 5000` → 1,000 cells ending `t…`
examples: (TC-6607) `"# [b]tag\n\x1b"` → `# [b]tag`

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
in: str severity; str source; str text; int room; bool main
out: Text row
func: NEW pure: `▌ <glyph> <body><suffix>` (body `<source>: <text>`, `<source>`, or `<text>`; suffix `  · y ` when `main`, one space ` ` otherwise, E3-P0-11); whole when it fits; else the body cut so the row is `room` cells with the fixed parts whole; else the whole row clipped; tones by severity, source `hd`, text `ink`, `  · ` `dim`, `y` bold `bright`, background `#1b2431`; a `Text` piece, no markup parser
module: taskboard/tray.py
examples: (TC-6614) warning `Links`, room 123, main → `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and still blocked: Login con SSO waits on it  · y `
examples: (TC-6614) the same, not main → `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and still blocked: Login con SSO waits on it `
examples: (TC-6616) the same at room 60, main → `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and st…  · y `
examples: (TC-6614) information `Report`, three lines, room 123, main → `▌ • Report: Report written: desarrollo-2026-12-18.html · /home/<you>/boards/reports · o opens it (10 s)  · y `
examples: (TC-6616) room 13, main → `▌ ! Li…  · y `

start_toast_row
req: LLR-5807.1, LLR-5803.2
in: int n; int room; bool main
out: Text row
func: NEW pure: `toast_row`'s rule with glyph `▲` (`over`), body `<n> roadblock[s] without follow-up`, suffix `  · y lists it ` / `  · y lists them ` when `main`, ` ` otherwise
module: taskboard/tray.py
examples: (TC-6639) n 3, room 123, main → `▌ ▲ 3 roadblocks without follow-up  · y lists them `
examples: (TC-6639) n 1, room 60, main → `▌ ▲ 1 roadblock without follow-up  · y lists it `
examples: (TC-6614) n 3, room 123, not main (a start-up modal on top) → `▌ ▲ 3 roadblocks without follow-up `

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
in: NoticeLine self; Text row; bool clock_seat
out: None
func: NEW: the toast row of its screen: docked on the toast seat (two rows up when `clock_seat`, the screen holding a `Ribbon`; the last row otherwise, R-E3-B8-4), paints `row`, sets its left margin to `screen width − cells(row)` so its last cell is the screen's last column, and sets its deadline to `app._tray_clock() + 6` (E3-P0-12), arming one timer for that moment (a newer row replaces the older one at once)
module: taskboard/tray.py
examples: (TC-6613) main screen at 80×24 → row 21 `  12:34:56 · Fri 18 ▌ ! Links: Pasarela de pagos is due Mon Dec 21 and st…  · y `
examples: (TC-6613) `ProjectModal` at 80×24 → row 23 ends `▌ ! Links: Pasarela de pagos is due Mon Dec 21 and still b… `; row 21 as with no notice
examples: (TC-6617) rows A at 0 s and B at 4 s → B shows until 10 s, then the clock row as before

NoticeLine.expire
req: LLR-5803.1, LLR-5803.5
in: NoticeLine self
out: None
func: NEW: removes the row, so its seat paints as with no notice; run when `_tray_clock() ≥ deadline` at the armed timer or the shared 1-s tick, at a resize (E3-P0-9), or when another screen of the stack shows a row (E3-P0-2)
module: taskboard/tray.py
examples: (TC-6613) at 6.0 s on the toast clock → row `H − 3` equals the clock row with no notice; at 5.9 s the row still shows
examples: (TC-6613) a resize 196×62 → 80×24 while it shows → row 21 equals the plain clock row; the notice is still in the tray

TrayPanel.render
req: LLR-5809.1, LLR-5809.2, LLR-5811.3, LLR-5810.6
in: TrayPanel self
out: Text frame
func: NEW: `panel_lines` at its content width, the title row pinned and the list window scrolled just enough to show every line of the cursor row; `undo_notice` derived here, never stored (E3-P0-10): the newest outcome notice when `#statusline`'s outcome is `(text, True)` and its kept text equals that notice's text, else none
module: taskboard/tray.py
examples: (TC-6663) 80×24, cursor on the last row → `panel.80x24.visible_cursor_last` (first row `NOTICES …`)
examples: (TC-6658) after a board switch clears the status line → no row ends ` · u undo`

TrayPanel.on_click
req: LLR-5811.5
in: TrayPanel self; Click event
out: None
func: NEW: maps the clicked line to its row (`row_of_line`); a row → the app's cursor on it and its jump; a title or rule line → nothing
module: taskboard/tray.py
examples: (TC-6665) a click on the `Falta acceso VPN` row's second line → cursor 1, the board switches to Operación

format_counter
req: LLR-5804.1, LLR-5804.2, LLR-5804.4
in: int n; int m; bool y_part; int width
out: Text counter
func: NEW pure: parts by width (≥150: `▲ <n> without follow-up`, `<m> new`, `y notices`; ≥100: `▲ <n>`, `<m> new`, `y notices`; else `▲<n>`, `<m>`, `y`), a part only while its count is above 0, `y` only while `y_part` (a row exists and the counter is on the main screen, E3-P0-11); P1 and P2 joined ` · `, two spaces before P3; tones over, frame, bright, mut; no accent
module: taskboard/ribbon.py
examples: (TC-6623) `(3, 7, True, 194)` → `▲ 3 without follow-up · 7 new  y notices`; `(3, 7, True, 78)` → `▲3 · 7  y`
examples: (TC-6624) `(0, 0, True, 194)` → `y notices`; `(0, 0, False, 194)` → empty; `(3, 7, False, 194)` → `▲ 3 without follow-up · 7 new`

outcome_room
req: LLR-5804.3, LLR-5804.6
in: int content_width; int counter_cells
out: int room
func: NEW pure (E3-P0-5): `content_width − counter_cells − 2` while `counter_cells > 0`, else `content_width` — the `#statusline`'s content width as the layout leaves it beside `Counter`'s span, computed here so `_cascade_toast` measures its ladder against the same room
module: taskboard/ribbon.py
examples: (TC-6675) `(194, 40)` → `152`; `(116, 22)` → `92`; `(78, 9)` → `67`; `(194, 0)` → `194`

Counter._paint
req: LLR-5804.1, LLR-5804.2, LLR-5804.3, LLR-5804.4, LLR-5804.5
in: Counter self
out: None
func: NEW widget `Counter(Static)#counter` (R-E3-B8-3): reads the app's `N`, `M` and whether the tray holds a row; `format_counter` at the status row's content width `W − 2`, `y_part` only on the main screen (`self.screen is app.screen_stack[0]`); `width: auto`, one padding cell each side, `display` off while the text is empty; painted at mount, at a resize and by `_repaint_counter`
module: taskboard/ribbon.py
examples: (TC-6625) main screen at 196 → `▲ 3 without follow-up · 7 new  y notices`, region x 154, width 42
examples: (TC-6624) a stand-in pushed screen yielding `StatusRow` at 196 → `▲ 3 without follow-up · 7 new`

StatusRow.compose
req: LLR-5804.3
in: StatusRow self
out: ComposeResult widgets
func: NEW widget `StatusRow(Horizontal)#statusrow`, height 1 (R-E3-B8-3): yields `StatusLine#statusline` (`width: 1fr`, shipped, its id and its outcome text kept) then `Counter#counter`; the seat P2's Plan yields under its `Ribbon` (I-P0-3 amended)
module: taskboard/ribbon.py
examples: (TC-6625) at 80×24 with the fixture → `#statusline` 69 wide rendering `Pruebas de carga moved to Integración · u undo`; `#counter` x 69, width 11, `▲3 · 7  y`; the row painted `status_line.80.line`
examples: (TC-6625) no counter → `#counter` not displayed, `#statusline` 80 wide (`no_counter_line`)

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
func: CHANGED: `#statusbar` yields `StatusRow#statusrow` in place of `StatusLine#statusline` (R-E3-B8-3; still 3 rows: `Ribbon`, the status row, `KeyBar`); also yields `TrayPanel#tray` (hidden) after `#statusbar`
module: taskboard/app.py
examples: (TC-6649) at 196×62 with the panel closed → `#viewport` 196×59, `#statusbar` 196×3, `#tray` not displayed
examples: (TC-6625) `app.query_one("#statusline")` still finds the outcome seat (inside `#statusrow`)

TaskboardApp.notify
req: LLR-5801.1, LLR-5801.4, LLR-5802.1, LLR-5802.2, LLR-5802.3, LLR-5803.1, LLR-5803.5, LLR-5803.8, LLR-5805.4
in: TaskboardApp self; str message; str title = ""; str severity = "information"; float? timeout = None; bool markup = True
out: None
func: NEW override: first `super().notify(...)` with the five values unchanged (E3-P0-8: the toolkit entry is made before anything of the tray can raise); then a `Notice` (`at` now, severity, source `source_of(title)`, `kept_text(message, markup)`, the open board's name, no target, `seen` while the panel is open) into `tray.record`; the counter repainted; `_show_toast` (none before a screen exists)
module: taskboard/app.py
examples: (TC-6601) `notify("x", title="T", severity="error")` → the toolkit list gains one notification `x`, `T`, `error`; one notice `error`/`T`/`x`/`Desarrollo`, no target
examples: (TC-6620) a call in `on_mount` before the first screen → kept, no toast, no raise

TaskboardApp._show_toast
req: LLR-5803.1, LLR-5803.2, LLR-5803.5, LLR-5803.8, LLR-5807.1
in: TaskboardApp self; (Callable) (int, bool)->Text row_for
out: None
func: NEW (R-E3-B8-4, E3-P0-1, E3-P0-2, E3-P0-11): no screen yet → nothing; else `NoticeLine.expire` on every screen of `screen_stack`, then on the screen on top: `main` = it is the main screen (`screen_stack[0]` alone), `clock_seat` = it holds a `Ribbon`, `room` = `toast_room(W, clock cells)`; its `NoticeLine` (mounted on first use) `show_row(row_for(room, main), clock_seat)`
module: taskboard/app.py
examples: (TC-6617) a notice on the main screen, then `ProjectModal` and a refusal on it → the main screen's row ended, the modal's last row shows `▌ ! …`; one `▌` row in the frame
examples: (TC-6613) a stand-in pushed screen yielding `Ribbon` + `StatusRow` at 196×62 → the row on its row 59, no `· y` hint

TaskboardApp.say_outcome
req: LLR-5801.2, LLR-5801.3, LLR-5805.2
in: TaskboardApp self; str text; bool undo = True
out: None
func: CHANGED: also records an `outcome` notice, seen, with the selection's target on the real open board (none in a lens or with no selection); stores no undo mark (E3-P0-10: the panel reads `#statusline`'s outcome at paint); still posts no toast
module: taskboard/app.py
examples: (TC-6602) `]` on `Pruebas de carga` → a notice `outcome`, text `Pruebas de carga moved to Integración`, `undo` true, target `(<boards>/desarrollo.json, None, task, t-carga)`

TaskboardApp._notify_followups
req: LLR-5807.1, LLR-5807.2, LLR-5807.3, LLR-5806.4
in: TaskboardApp self
out: None
func: CHANGED: once per run: reads the live groups (`live_groups(notice_lanes(self), today)`), repaints the counter, and with N ≥ 1 `_show_toast` with `start_toast_row(N, room, main)`; records no notice; calls no `notify`
module: taskboard/app.py
examples: (TC-6639) the fixture after `enter` → the clock row ends `▌ ▲ 3 roadblocks without follow-up  · y lists them `; the counter `▲ 3 without follow-up  y notices`
examples: (TC-6642) only the bad boards → no start toast; the counter `y notices`

TaskboardApp._tray_read
req: LLR-5806.4, LLR-5806.5
in: TaskboardApp self; bool full
out: None
func: NEW: `full` → every active board read again (`notice_lanes`, `live_groups`; every other board through `read_board_quiet` once, R-E3-B8-8); otherwise only the open board recounted from memory, and only when it changed since its last count (`_held_stamp`: the board object, `Board.writes`, TODAY, each project's identity, archive flag and entry list; E5-B8-1), the other boards' rows kept; then the counter repainted and the open panel repainted
module: taskboard/app.py
examples: (TC-6638) a follow-up on `e1` then `full=False` → G1 `o-e2`, `g-e1`; counter `▲ 2 without follow-up · 7 new  y notices`; no other board file read

TaskboardApp._repaint_counter
req: LLR-5804.5
in: TaskboardApp self
out: None
func: NEW: repaints every `Counter` in every screen of the stack (`screen.query(Counter)` per screen, since app queries resolve on the default screen only)
module: taskboard/app.py
examples: (TC-6628) a notice under `ProjectModal` → the main screen's status row ends `▲ 3 without follow-up · 8 new  y notices`
examples: (TC-6628) a notice while a stand-in pushed screen yielding `StatusRow` is on top → its counter `▲ 3 without follow-up · 8 new`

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
examples: (TC-6647) `tray` with `ConfirmModal` (Delete task) pushed → `False`; its priority `y` presses `yes`

TaskboardApp.run_action
req: LLR-5811.7, LLR-5811.6
in: TaskboardApp self; str|ActionParseResult action; DOMNode? default_namespace = None; Mapping? namespaces = None
out: bool handled
func: NEW async override of Textual 8.2.8's `App.run_action` (`textual/app.py:4223`, the door every binding, the palette and the key bar run through) (E3-P0-3): while the panel is open and the screen is narrower than 120 columns, an action whose name is not `tray`, `cursor`, `details` or `focus_exit` first closes the panel (`action_tray`'s close: hidden, the board view back at `W`); then `super().run_action(...)` unchanged; from 120 columns, nothing changes
module: taskboard/app.py
examples: (TC-6676) 80×24, panel open, `E` → the panel hidden, then the `E` strip mounted `W` wide and focused; `get_widget_at(1, H − 5)` is the strip, never `#tray`
examples: (TC-6666) 196×62, panel open, `E` → the panel stays open; the strip under the board, 140 wide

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
func: NEW: no target → nothing; leave a lens; another board → its registry entry by `boards._key(target path) == boards._key(entry.path)`, the open board and the unlisted `--open` path compared the same way (E5-B8-4; E3-P0-14: Windows paths compare without regard to case or slash); none and not open → `<name> is not open and not a listed board. Nothing was opened.` when it is the unlisted board this run was opened on (`--open`), else `<name> is no longer a listed board. Nothing was opened.` (R-E4-B8-25); `switch_board(bid)` (its shipped refusals; stop when the board did not change); entry/stage → gone → `No longer on <board>: <label>`, else gantt, focus, `stage_sel`, repaint, not drawn → `<label> is not drawn in the gantt`; task → gone → the same `No longer on …`, else `jump_to(id)`; the cursor kept; the panel stays open from 120 columns, and below 120 a jump that reached its target closes it (E3-P0-3), a refusal leaves it open
module: taskboard/app.py
examples: (TC-6667) 196×62, row 1 → board Operación, `o-acme` focused, `stage_sel` `("entry", "o-acme", "o-e2")`, the panel open
examples: (TC-6676) 80×24, row 0 → `jump.portal_e1`, the panel hidden, the gantt shown at `W`
examples: (TC-6670) a target on the missing Legal → `Legal: its file is missing (<boards>/legal.json). Nothing was opened.`; no file created; the panel open
examples: (TC-6671) a target on the `--open` board after `B` + `enter` on Desarrollo → `<label> is not open and not a listed board. Nothing was opened.`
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
req: LLR-5806.4, LLR-5806.2, LLR-5803.1
in: TaskboardApp self
out: None
func: CHANGED: at the date change, also `_tray_read(full=True)`; every tick, a toast row whose deadline has passed on `_tray_clock` ends (`NoticeLine.expire`)
module: taskboard/app.py
examples: (TC-6635) into 2026-12-19 → `e3` moves from G2 to G1, counter `▲ 4 …`
examples: (TC-6613) `_tray_clock` replaced to read 6.0 s after the toast, one tick → the row is gone

TaskboardApp.refresh_view
req: LLR-5806.5, LLR-5809.1
in: TaskboardApp self
out: None
func: CHANGED: after the board repaint, `_tray_read(full=False)` once the start moment has passed; renders at the narrowed `#board` width while the side panel is open
module: taskboard/app.py
examples: (TC-6649) panel open at 196×62 → the board renders 140 wide

TaskboardApp.on_resize
req: LLR-5809.3, LLR-5803.1
in: TaskboardApp self; Resize event
out: None
func: NEW: ends any toast row (`NoticeLine.expire`, E3-P0-9: its left margin and room were set for the old width; the notice stays in the tray); while the panel is open, side (≥120) or whole width (<120), the panel's height `H − 3`, the board view shown or hidden accordingly
module: taskboard/app.py
examples: (TC-6652) 196×62 → 100×30 → 196×62 → whole width (content 97), then side 56 with the board 140 wide
examples: (TC-6613) 196×62 → 80×24 while a toast shows → row 21 equals the plain clock row

TaskboardApp._cascade_toast
req: LLR-5804.6
in: TaskboardApp self; Task task; models.Plan plan; int sd = 0
out: str text
func: CHANGED (E3-P0-5): the ladder's room is `outcome_room(screen width − 2, cells(counter)) − 9` (the counter as `Counter` would draw it now) in place of `screen width − 11`; the ladder itself unchanged
module: taskboard/app.py
examples: (TC-6675) 118 wide with the fixture counter `▲ 3 · 7 new  y notices` → room 83 (was 107); 80 wide with `▲3 · 7  y` → 58 (was 69); no counter → `W − 11`

TaskboardApp.action_legend
req: LLR-5809.1
in: TaskboardApp self
out: None
func: CHANGED (E3-P0-18): the help modal is sized from `#board`'s width for every view, as the gantt already is (`app.py:3973-3980`), so with the side panel open it explains the board as drawn
module: taskboard/app.py
examples: (TC-6649) 196×62, panel open, kanban, `?` → the legend sized for 140 columns, not 196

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
desc: `(board path, project id?, kind task|stage|entry, id)` — the conductor's order (I-P0-2, `00-e1-rulings.md`; E3-P0-15), replaces the pinned 3-tuple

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
desc: the status line seat, amended by E3 (R-E3-B8-3, E3-P0-7): P2's Plan yields `Ribbon` and P0's `StatusRow` (`StatusLine#statusline` + `Counter#counter`); its `Counter` paints the app's counter with no `y` part and its toast row has no `· y` hint (E3-P0-11); verified on a stand-in screen until P2's E5 runs `PlanView`

[Outside: key y]
desc: printable `y`: Windows `uChar` and kitty `CSI 121 u` forms → key `y` (`evidence/e1-key-y-probe.txt`)

[Outside: Textual App.notify]
desc: Textual 8.2.8's method, now reached through the override's `super().notify`

[Outside: mouse click]
desc: a left click on a panel line

[Data: StatusLine outcome]
in: tuple
desc: `StatusLine.outcome` `(text, undo)` of the main screen's `#statusline` (shipped); read at paint for the panel's ` · u undo` mark (E3-P0-10)

[Outside: toast clock]
desc: `TaskboardApp._tray_clock = time.monotonic`, a class attribute beside `_report_clock` (`app.py:3036`); tests replace it to drive the 6 s (E3-P0-12)

[Outside: Textual App.run_action]
desc: Textual 8.2.8's action door (`textual/app.py:4223`), reached through the override's `super().run_action` (E3-P0-3)

[Outside: resize]
desc: the terminal's size change (`events.Resize`)

[Data: board width]
in: int
desc: `#board`'s width: `W` with the panel closed, `W − 56` with the side panel open; what the board renders at and, after E3-P0-18, what `?` sizes its legend for

## Edges

[Outside: Textual App.notify] ──▶ TaskboardApp.notify
TaskboardApp.notify ──▶ [Data: Toolkit notification list]
TaskboardApp.notify ──▶ kept_text
TaskboardApp.notify ──▶ source_of
kept_text ──▶ one_line
source_of ──▶ one_line
TaskboardApp.notify ──▶ Tray.record
Tray.record ──▶ [Data: Tray]
TaskboardApp.notify ──▶ TaskboardApp._repaint_counter
TaskboardApp.notify ──▶ TaskboardApp._show_toast
TaskboardApp._show_toast ──▶ NoticeLine.expire
when: a row shows on another screen of the stack
TaskboardApp._show_toast ──▶ toast_room
TaskboardApp._show_toast ──▶ toast_row
TaskboardApp._show_toast ──▶ NoticeLine.show_row
[Outside: toast clock] ──▶ NoticeLine.show_row
NoticeLine.show_row ──▶ NoticeLine.expire
when: the deadline passed on the toast clock
TaskboardApp.say_outcome ──▶ Tray.record
TaskboardApp.say_outcome ──▶ TaskboardApp._repaint_counter
TaskboardApp._notify_followups ──▶ TaskboardApp._tray_read
TaskboardApp._notify_followups ──▶ start_toast_row
TaskboardApp._notify_followups ──▶ TaskboardApp._show_toast
start_toast_row ──▶ toast_row
TaskboardApp._tray_read ──▶ live_groups
[Interface: I-G2-1] ──▶ live_groups
TaskboardApp._tray_read ──▶ [Data: LiveGroups]
TaskboardApp._tray_read ──▶ TaskboardApp._repaint_counter
TaskboardApp._repaint_counter ──▶ Counter._paint
Counter._paint ──▶ format_counter
[Data: Tray] ──▶ Tray.unseen
Tray.unseen ──▶ Counter._paint
[Data: LiveGroups] ──▶ Counter._paint
StatusRow.compose ──▶ Counter._paint
[Interface: I-P0-3] ──▶ StatusRow.compose
TaskboardApp.compose ──▶ StatusRow.compose
outcome_room ──▶ TaskboardApp._cascade_toast
[Outside: key y] ──▶ TaskboardApp.action_tray
when: main screen alone, no one-line strip
TaskboardApp.check_action ──▶ TaskboardApp.action_tray
TaskboardApp.action_tray ──▶ TaskboardApp._tray_read
TaskboardApp.action_tray ──▶ Tray.mark_seen
TaskboardApp.action_tray ──▶ TrayPanel.render
TrayPanel.render ──▶ panel_lines
[Data: LiveGroups] ──▶ panel_lines
[Data: Tray] ──▶ panel_lines
[Data: StatusLine outcome] ──▶ TrayPanel.render
TaskboardApp.action_cursor ──▶ TrayPanel.render
when: panel open
TaskboardApp.action_details ──▶ TaskboardApp._tray_jump
when: panel open
TaskboardApp.action_focus_exit ──▶ TaskboardApp.action_tray
when: panel open
TaskboardApp.run_action ──▶ TaskboardApp.action_tray
when: panel open, screen under 120 columns, action not tray, cursor, details or focus_exit
TaskboardApp.run_action ──▶ [Outside: Textual App.run_action]
[Outside: mouse click] ──▶ TrayPanel.on_click
TrayPanel.on_click ──▶ TaskboardApp._tray_jump
TaskboardApp._tray_jump ──▶ TaskboardApp.switch_board
TaskboardApp._tray_jump ──▶ TaskboardApp.jump_to
TaskboardApp._tray_jump ──▶ TaskboardApp.refresh_view
TaskboardApp._tray_jump ──▶ TaskboardApp.notify
TaskboardApp._tray_jump ──▶ TaskboardApp.action_tray
when: screen under 120 columns and the jump reached its target
TaskboardApp.switch_board ──▶ TaskboardApp._tray_read
TaskboardApp._tick ──▶ TaskboardApp._tray_read
when: the date changed
TaskboardApp._tick ──▶ NoticeLine.expire
when: the deadline passed on the toast clock
TaskboardApp.refresh_view ──▶ TaskboardApp._tray_read
[Outside: resize] ──▶ TaskboardApp.on_resize
TaskboardApp.on_resize ──▶ NoticeLine.expire
TaskboardApp.on_resize ──▶ TrayPanel.render
TaskboardApp.action_tray ──▶ [Data: board width]
TaskboardApp.on_resize ──▶ [Data: board width]
[Data: board width] ──▶ TaskboardApp.refresh_view
[Data: board width] ──▶ TaskboardApp.action_legend
TaskboardApp.compose ──▶ TrayPanel.render
TaskboardApp.__init__ ──▶ [Data: Tray]
KEYMAP ──▶ TaskboardApp.action_tray

> Requirement coverage (each HLR → its nodes):

> HLR-5801 → TaskboardApp.notify, TaskboardApp.say_outcome, Tray.record, TaskboardApp.__init__
> HLR-5802 → kept_text, source_of, one_line, toast_row, panel_lines
> HLR-5803 → TaskboardApp.notify, TaskboardApp._show_toast, toast_room, toast_row, NoticeLine.show_row, NoticeLine.expire, TaskboardApp._tick, TaskboardApp.on_resize
> HLR-5804 → format_counter, outcome_room, Counter._paint, StatusRow.compose, TaskboardApp._repaint_counter, TaskboardApp._cascade_toast
> HLR-5805 → Tray.unseen, Tray.mark_seen, Tray.record, TaskboardApp.action_tray
> HLR-5806 → live_groups, TaskboardApp._tray_read, TaskboardApp.switch_board, TaskboardApp._tick, TaskboardApp.refresh_view
> HLR-5807 → TaskboardApp._notify_followups, start_toast_row, TaskboardApp._show_toast
> HLR-5808 → KEYMAP, TaskboardApp.action_tray, TaskboardApp.check_action, TaskboardApp.action_focus_exit
> HLR-5809 → TaskboardApp.compose, TaskboardApp.action_tray, TaskboardApp.on_resize, TrayPanel.render, TaskboardApp.refresh_view, TaskboardApp.action_legend
> HLR-5810 → panel_lines, TrayPanel.render
> HLR-5811 → TaskboardApp.action_cursor, TaskboardApp.run_action, TrayPanel.render, TrayPanel.on_click
> HLR-5812 → TaskboardApp.action_details, TaskboardApp._tray_jump
> HLR-5813 → TaskboardApp._tray_jump
