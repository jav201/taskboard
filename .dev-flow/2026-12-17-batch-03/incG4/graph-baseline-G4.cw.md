# Code-Wire baseline — incG4 — the presentation and start slice as the code stands at `b4c8f4b`

The current code in incG4's slice, before incG1–incG3 land: the start path that will carry the
follow-up notice, the presentation screen and view renderers, the presentation key seat, and the
HTML deck renderer. Supporting seats the new code builds on (`board_lanes`, `peek_board`,
`present_deck_boards`, `strip_controls`, `vis`, `clip`, `_e`, `PresentScreen._paint`) are
included. E3 (`e3-corrections.md`): `peek_board` as shipped is not write-free (E3-G4-1). TODAY Thursday 2026-12-17.

## Nodes

TaskboardApp.__init__
req: HLR-5731, HLR-5739
in: TaskboardApp self; str? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: loads the board, registry, people directory, marks directory and inbox, sets the session view/undo/report state and `_started_board = None`; no `_followup_noticed` flag today
module: taskboard/app.py
examples: (AT-5731) a fresh TaskboardApp on a board → `_started_board` `None`, no `_followup_noticed` attribute

TaskboardApp._open_board
req: HLR-5731, HLR-5739
in: TaskboardApp self; bool at_mount = False
out: bool ok
func: the shipped per-board start: migrate links, announce working days/holidays/renumbering, sweep old done, `_mount_board`, presence, team init, `_offer_milestones()`, then set `_started_board`; shows no follow-up notice
module: taskboard/app.py
examples: (AT-5731) a single-board mount with a silent roadblock → returns `True` and shows no follow-up Toast

board_lanes
req: LLR-5733.1, LLR-5733.2, LLR-5733.3
in: TaskboardApp app
out: tuple(list lanes, list ids)
func: every active board as `(name, colour, board | None, state)` in registry order, the open board as the app holds it, others read once through `peek_board` (no seed, no save — but `peek_board` → `Board.load` writes a `<board>.corrupt` sidecar beside a valid-JSON board nested deeper than `clean_strings` follows), states `file missing` (by `Path.exists()`, which also says False for a permission-denied path) / `file unreadable`, the unlisted `--open` board last; what the agenda `A`, the list `N` and the lens read — the notice uses its own no-write lanes instead (R-E3-4)
module: taskboard/app.py
examples: (TC-6427) Fixture G with Legal missing → the last lane reads `Legal` state `file missing`, and no Legal board file is created
examples: (TC-6465) a board in a mode-000 folder → `Path.exists()` `False`, so the lane reads `file missing`, not `file unreadable` (`notice.readonly.locked_path_exists_says`)

peek_board
req: LLR-5733.1
in: Path path
out: Board board
func: the shipped peek (`boards.py:614`): an empty unsaved board when the path does not exist; a `file_unreadable` board when the text does not parse to a JSON object; otherwise `Board.load(path)`, whose `clean_strings` raises `RecursionError` on a deep-nesting valid-JSON board and then QUARANTINES it — `_quarantine_corrupt_file` copies it to `<board>.corrupt`; a write the start notice must not make (R-E3-4; recorded for the batch end and the backlog, unchanged here)
module: taskboard/boards.py
examples: (TC-6460) a valid-JSON board nested 1,000 objects deep → `load_report["file_unreadable"]` `True` and the folder gains `deep1000.json.corrupt` (`notice.readonly.shipped_peek_board.new_files`)

PresentScreen.__init__
req: HLR-5734, HLR-5736
in: PresentScreen self; Board board; str project_id; str? project_name; str? cursor_id
out: None
func: stores the board, project, cursor, today, `_view = 0`, `_scroll = 0`, `_all_cur = None`, `_folded = set()` and `_rail = False`; no `_entries` state today
module: taskboard/app.py
examples: (AT-5734) a fresh PresentScreen on Fixture G's Portal Acme → `_view` `0`, `_scroll` `0`, no `_entries` attribute

PresentScreen._paint
req: HLR-5734
in: PresentScreen self
out: None
func: the shipped repaint (`app.py:319`): resolves view 3's drawn cursor, then updates `#present-frame` with `_frame_text()` and `#present-hint` with the hint row; `action_hide` ends with it
module: taskboard/app.py
examples: (AT-5734) `␣` on Fixture G view 1 at 118×30 → `action_hide` toggles the task and `_paint()` repaints the frame and the hint

PresentScreen._render_all
req: HLR-5735
in: PresentScreen self
out: PresentAll all
func: calls `render_present_all(board, _all_cur, _today, width, height, frozenset(_folded), _on_rail())` with no entries flag
module: taskboard/app.py
examples: (AT-5735) Fixture P view 3 at 118 columns → PresentAll with `timeline_w` `93`

PresentScreen._frame_text
req: HLR-5735, HLR-5736
in: PresentScreen self; int? scroll = None
out: Text frame
func: view 3 returns `_render_all().frame`; views 1/2 call `render_present(board, project_id, cursor_id, today, width, height, view, scroll)` with no entries flag
module: taskboard/app.py
examples: (AT-5735) Fixture G view 1 at 118×30 → a Text frame with no `── LOG` line

PresentScreen._keys_hint
req: HLR-5734, HLR-5739
in: PresentScreen self; int w; int hidden; int room
out: Text hint
func: the shipped wording tables (no `e entries` token), first wording that fits in display cells, `  ? keys` tail, `esc leave` below 36 columns
module: taskboard/app.py
examples: (AT-5734) gantt at 196 and 118 → plain `1 gantt  2 split  3 all  ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave  ? keys`
examples: (AT-5734) split at 196 and 118 → plain `1 gantt  2 split  3 all  pgdn notes · ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave  ? keys`
examples: (AT-5734) all at 118 → plain `1 gantt  2 split  3 all  ⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · x · esc  ? keys`
examples: (AT-5734) gantt at 80 → plain `1 gantt 2 split 3 all ⇥ · ←→ · ␣ hide · a all · x export · esc  ? keys`
examples: (AT-5734) at 30 columns → plain `esc leave`

PresentScreen.action_export
req: HLR-5737, HLR-5739
in: PresentScreen self
out: None
func: the shipped `x`: narrow warning below 36 columns, `_deck_lane()`, `present_deck_boards(lane, pid)`, `report_html.extract(...)`, `report_deck.render(d)`, `_write_report` with the shipped `Report not (fully) written` error path; attaches no entries to `d`
module: taskboard/app.py
examples: (AT-5737) Fixture G view 1 at 118×30 → the written deck holds no `<h3>Entries</h3>` and `d` has no `entries` key

keymap.PRESENT_KEYS
req: HLR-5734, HLR-5739
in: none
out: tuple(PresentKey) keys
func: the shipped 14-row presentation key seat (1 2 3, tab, arrows, pgdn/pgup, space, a, u, K/J, enter, x, o, esc q, ?), generated into `present_bindings()` and the `?` window; no entries row today
module: taskboard/keymap.py
examples: (TC-6436) the bound key set → the 28 keys of `keys.bound_before`, neither `e` nor `E`; 21 generated priority bindings

views.render_present
req: HLR-5735, HLR-5736
in: Board board; str? project_id; str? cursor_id; date today; int width; int height; str view = "gantt"; int scroll = 0
out: Text frame
func: the shipped views 1/2 frame: header, ruler, gantt field, `─` separator, briefs or split note columns; no LOG block and no entries parameter
module: taskboard/views.py
examples: (AT-5736) width 30 → one mut line `widen to 36+ columns`; at 118×30 Fixture G gantt has no `── LOG` line

views._all_layout
req: HLR-5735
in: list plan; str? cur_pid; frozenset folded; int room
out: tuple(dict open_, bool gap, list stops, dict rows)
func: the shipped view 3 folding: unfolds the cursor's project, folds projects furthest from it while `need(...) > room`, computes gap and stop rows; reserves no rows for any entries block
module: taskboard/views.py
examples: (AT-5735) two projects at room 27 → `gap` True, stops `('proj', 'p1')`, `('task', 't1')`, `('proj', 'p2')`, `('task', 't2')`; at room 3 the second project folds (`('proj', 'p2')` only)

views._all_timeline
req: HLR-5735, HLR-5736
in: Board board; int width; int height; date today; tuple? cur; frozenset folded; bool rail_focus
out: tuple(list lines, list stops, tuple? drawn)
func: the shipped view 3 timeline: `_all_plan`, `_all_layout(..., height - 3)`, headers/ruler/project rows, cursor resolution and `_all_fit` overflow; no entries block
module: taskboard/views.py
examples: (AT-5735) Fixture P at width 93 height 30 → the timeline lines with no `── LOG` line

views.render_present_all
req: HLR-5735, HLR-5736
in: Board board; tuple? cursor; date today; int width; int height; frozenset folded = frozenset(); bool rail_focus = False
out: PresentAll all
func: the shipped view 3: narrow frame below 36, no rail below 100 (`_all_timeline` at width), rail + `│` + timeline at 100 and wider (`tw = width - PRESENT_RAIL_W - 1`); no entries parameter
module: taskboard/views.py
examples: (AT-5735) Fixture P at 118×30 → `timeline_w` `93`, no rail overlap and no `── LOG` block; narrow frame at width 30 is `widen to 36+ columns`

views.present_deck_boards
req: LLR-5737.3
in: tuple lane; str? project_id
out: list boards
func: the `x` deck scope as a shallow proxy board: views 1/2 hold the presented project (or first visible fallback), view 3 every shown project in `present_order`; tasks are shallow copies with `urls = []`; never saves or touches the source
module: taskboard/views.py
examples: (AT-5737) Fixture G view 1 → one proxy lane holding `Portal Acme` only; Fixture P view 3 with App móvil hidden → Portal Acme only, in presentation order

views.vis
req: LLR-5738.4
in: str s
out: int cells
func: display-cell width by Rich `cell_len`; the only ruler for clipping and fitting in `views`
module: taskboard/views.py
examples: (TC-6451) the CJK note row at 80 columns → `80` cells and `48` codepoints (not `len`)

views.clip
req: LLR-5738.4
in: str s; int w
out: str clipped
func: returns `s` when `vis(s) <= w`, else `set_cell_size(s, w - 1) + "…"` so the visible mark is the last cell on a glyph boundary
module: taskboard/views.py
examples: (TC-6441) the CJK note row clipped to 80 → ends `…`, 80 cells; clipped to 118 → 89 cells, no ellipsis

models.strip_controls
req: LLR-5738.3
in: str text
out: str cleaned
func: removes C0/C1 control bytes and DEL except tab and newline (the load rule); whitespace flattening is composed on top by callers
module: taskboard/models.py
examples: (TC-6450) `Fix\r\nbug\x07\tnow` → `Fix\nbug\tnow`

report._e
req: LLR-5738.1
in: object text
out: str escaped
func: `html.escape(str(text), quote=True)`; every board-derived value reaches HTML through it
module: taskboard/report.py
examples: (TC-6448) `markup.deck_row_plain` → `markup.deck_row_escaped` (`&lt;script&gt;`, `&amp;`, `&quot;`)

report_deck._project_slide
req: HLR-5737, HLR-5738
in: dict p; list tasks; dict boards; dict marks; date today; int n
out: str html
func: the shipped project slide: header, stats subline, SVG gantt chart, `_notes(live)` and `<p class="foot">`; no Entries section
module: taskboard/report_deck.py
examples: (AT-5737) a project with tasks and no entries → slide HTML with no `<h3>Entries</h3>`, ending in `<p class="foot">`

report_deck.render
req: HLR-5737
in: dict d
out: str html
func: the shipped deck: cover, overview and one `_project_slide` per `slide_projects(d)`; ignores any `entries` key
module: taskboard/report_deck.py
examples: (AT-5737) `d` from `report_html.extract` on Fixture G view 1 → the page holds no `<h3>Entries</h3>` and no `class="entry"`

## Entities

[I/O: Board files]
desc: each active board's JSON file, read by the agenda, the list and the lens through `board_lanes`/`peek_board` (no seed, no save, but a `.corrupt` sidecar beside a deep-nesting valid-JSON board); the presentation writes only its shipped `show_in_present` flags and order through `board.save()`

[Data: PresentScreen._view]
in: int
desc: the open presentation's current view index (0 gantt, 1 split, 2 all), session-only

## Edges

PresentScreen._frame_text ──▶ PresentScreen._render_all
PresentScreen._frame_text ──▶ views.render_present
PresentScreen._render_all ──▶ views.render_present_all
PresentScreen.action_export ──▶ views.present_deck_boards
PresentScreen.action_export ──▶ report_deck.render
report_deck.render ──▶ report_deck._project_slide
report_deck._project_slide ──▶ report._e
views.render_present_all ──▶ views._all_timeline
views._all_timeline ──▶ views._all_layout
views._all_layout ──▶ views.vis
views._all_timeline ──▶ views.clip
PresentScreen._keys_hint ──▶ views.vis
[I/O: Board files] ──▶ board_lanes
board_lanes ──▶ peek_board
[I/O: Board files] ──▶ peek_board
PresentScreen._paint ──▶ PresentScreen._frame_text
[Data: PresentScreen._view] ──▶ PresentScreen._frame_text
