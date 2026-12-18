# Code-Wire prototype — incG4 (app.py, keymap.py, views.py, report_deck.py) — follow-up at start and the presentation entries

Only the differences from `graph-baseline-G4.cw.md`: the new and changed nodes for the start
follow-up notice and the presentation entries block / `e`/`E` toggle / HTML deck entries.
TODAY Thursday 2026-12-17. Every computed value quoted below (notice lines, titles, toast widths,
LOG block rows, timeline width, glyphs, tails, deck rows and escaped items, markup/control/wide
rows, hint rows, key sets) is in `incG4/examples/examples.json`, produced by
`examples/compute_examples.py` (re-run after R-E1-3; re-run after the E3 corrections of
`e3-corrections.md`: padded frame lines, `Roadblock` dates as ISO strings, `_literal` painting, the
no-write read probe and the narrow-hint re-baseline). Shared interfaces are read
exactly as amended: I-G1-1 with `Stage(id, name, start, end, state, closed)` and
`project_stages(project)`, I-G2-1 with `project_entries(project)` and
`open_roadblocks(project, today)` returning `Roadblock(entry, opened, last_note, next, owner,
silent_days)` (`opened`/`last_note` ISO strings, `next` an ISO string or None, as amended under
R-E3-1 for E3-G2-7), and I-G3-1's view scope. No shared interface change is
proposed; incG4 reads neither `Task.stage` nor `stage_sel` (R-E3-2, R-E3-3).

## Nodes

TaskboardApp.__init__
req: HLR-5731, LLR-5731.1, LLR-5731.2, LLR-5731.3
in: TaskboardApp self; str? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: CHANGED: also sets `self._followup_noticed = False`, the session-only flag that lets the start notice show at most once per application start; no board field is written
module: taskboard/app.py
examples: (AT-5731) a fresh TaskboardApp on Fixture G → `_followup_noticed` `False`
examples: (AT-5731) after the first board start on Fixture G → `_followup_noticed` `True`, warning title `2 roadblocks without follow-up`

read_board_quiet
req: HLR-5733, HLR-5738, LLR-5733.1, LLR-5733.2, LLR-5733.3, LLR-5738.5
in: Path path
out: tuple(Board? board, str state)
func: NEW pure no-write read (R-E3-4): one `Path.read_text`, `models.clean_strings(json.loads(...))`, each stored project object through `Project.from_dict` into an unsaved `Board(projects, [], path)`; `FileNotFoundError` → `(None, "file missing")`; any other `OSError` (`PermissionError` included), a decode/type/recursion error or a non-object → `(None, "file unreadable")`; never calls `Board.load` or `peek_board`, so it seeds, saves, quarantines and creates nothing
module: taskboard/app.py
examples: (TC-6460) a valid-JSON board nested 1,000 objects deep → `(None, "file unreadable")`; the folder's files before and after are the same, `notice.readonly.new_files` `[]` (the shipped `peek_board` on the same file writes `deep1000.json.corrupt`)
examples: (TC-6427) a missing `legal.json` → `(None, "file missing")`, no file created
examples: (TC-6429) `{ not json` and `[1, 2]` → `(None, "file unreadable")`
examples: (TC-6465) a board in a mode-000 folder → `(None, "file unreadable")` while `Path.exists()` says `False`
examples: (TC-6452) a project holding a list nested 40 deep beside one entry → the board with `Portal Acme` and its 1 entry, state `""`

notice_lanes
req: HLR-5733, LLR-5733.1, LLR-5733.2, LLR-5733.3
in: TaskboardApp app
out: list[tuple[str, str, Board?, str]] lanes
func: NEW: the notice's lanes in `board_lanes`' order — every active registry entry in registry order (the open board as the app holds it, every other one through `read_board_quiet`), then an unlisted `--open` board last; `board_lanes`/`peek_board` stay as shipped for the agenda `A`, the list `N` and the lens
module: taskboard/app.py
examples: (TC-6427) Fixture G on disk → lanes Desarrollo (open board), Comercial, Operación, then `Calidad` `file unreadable` and `Legal` `file missing`; every board file and `boards.json` byte-identical, no file created

followup_notice_lines
req: HLR-5732, HLR-5733, HLR-5738, LLR-5731.1, LLR-5732.1, LLR-5732.2, LLR-5732.3, LLR-5733.2, LLR-5733.3, LLR-5733.4, LLR-5733.5, LLR-5738.3, LLR-5738.4, LLR-5738.5
in: list[tuple[str, str, Board?, str]] lanes; date today; int width
out: tuple(str title, str message, int count)
func: NEW pure: walks lanes in order (registry order, unlisted open board last); per project reads I-G2-1 `open_roadblocks(project, today)` and takes each `Roadblock.entry` with `silent_days is not None`; flattens controls/whitespace, forms `«<text>» · <owner text> · <N>d · <project>`, then unreadable/missing board lines after them and the footer; caps at 8 roadblock rows with `… +<K> more`; clips every line to toast content width `max(1, min(60, width // 2) - 2)` with `views.vis`/`views.clip`; plural-aware title; count 0 when no silent roadblock
module: taskboard/app.py
examples: (AT-5732) Fixture G, 2026-12-17, width 196 → count `2`, title `2 roadblocks without follow-up`, lines `«El proveedor no entrega la API de pagos» · @maria · 2d ·…`, `«Falta acceso VPN a la red de Acme» · sin responsable · 3…`, `Calidad: file unreadable`, `Legal: file missing`, `3 opens the gantt · # every board shows them all`
examples: (AT-5732) Fixture G at width 118 → content width `57`; roadblock lines `«El proveedor no entrega la API de pagos» · @maria · 2d …` and `«Falta acceso VPN a la red de Acme» · sin responsable · …`; unreadable and missing lines unchanged after them
examples: (AT-5732) 10 silent roadblocks at width 196 → count `10`, title `10 roadblocks without follow-up`, eight lines then `… +2 more` and the footer
examples: (AT-5732) one silent roadblock at width 196 → title `1 roadblock without follow-up`, lines `«El proveedor no entrega la API de pagos» · @maria · 2d ·…` and `3 opens the gantt · # every board shows them all`
examples: (TC-6426) Fixture G ordering → `Portal Acme` entry `e4` (2d, `@maria`) before `Soporte Acme` entry `o-e2` (3d, owner null), not sorted by days
examples: (TC-6431) long example at width 80 → content width `38`, lines `«El proveedor de pagos no entrega los…`, `Dirección de Calidad y Procesos Inter…`, `3 opens the gantt · # every board sho…`
examples: (TC-6450) a roadblock text with controls `Fix\r\nbug\x07\tnow` → flattened field `Fix bug now`, one line with no control byte
examples: (TC-6452) hostile stored entries (`7`, `[None, {"text": 12}]`, a deep list, a 100,000-character text) → no traceback, readable boards still listed with title `2 roadblocks without follow-up` and valid entries clipped

TaskboardApp._notify_followups
req: HLR-5731, HLR-5733, HLR-5739, LLR-5731.1, LLR-5731.3, LLR-5733.1, LLR-5733.2, LLR-5733.3, LLR-5739.3
in: TaskboardApp self
out: None
func: NEW: returns at once when `_followup_noticed` is true; sets it true; builds lanes with `notice_lanes(self)` (open board as held, other active boards through the no-write `read_board_quiet`, never `board_lanes`/`peek_board`; missing/unreadable as states), calls `followup_notice_lines(lanes, date.today(), self.size.width)`, and calls `notify(title, message, severity="warning", timeout=60, markup=False)` only when count > 0; writes no board file
module: taskboard/app.py
examples: (AT-5731) Fixture G at 196 columns and count `2` → one warning Toast titled `2 roadblocks without follow-up`, timeout 60, markup off
examples: (AT-5731) a second call after the first evaluation → no Toast (`_followup_noticed` already `True`)
examples: (AT-5731) a board with no silent roadblock → count `0`, no follow-up Toast
examples: (TC-6427) Fixture G with Legal missing → lanes name `Legal: file missing` read-only, no Legal file created, every board file and `boards.json` byte-identical
examples: (TC-6460) an active board nested 1,000 deep → message line `<name>: file unreadable`, no `.corrupt` sidecar or other file in any board folder
examples: (TC-6464) only the unreadable Calidad and missing Legal boards, no silent roadblock → count `0`, no Toast, nothing written

TaskboardApp._open_board
req: HLR-5731, HLR-5739, LLR-5731.1, LLR-5731.2, LLR-5731.3, LLR-5739.3
in: TaskboardApp self; bool at_mount = False
out: bool ok
func: CHANGED: after `_offer_milestones()` and before `_started_board =`, calls `_notify_followups()` once when this start begins and `BoardsHome` is not on the screen stack; never while the home is pushed; the shipped start steps stay
module: taskboard/app.py
examples: (AT-5731) Fixture G with 3 active boards at start → the home is pushed, no Toast titled `2 roadblocks without follow-up` exists before `enter` and `_notify_followups`/`notice_lanes` are not called (the home's own `peek_board` card reads are shipped); after `enter` the notice shows once
examples: (AT-5731) leaving the home, switching `B` to Comercial, then Operación, then Desarrollo → exactly one follow-up Toast in the session
examples: (AT-5731) a start on a board with no silent roadblock → no follow-up Toast, shipped start flow unchanged
examples: (AT-5731) `B` later in the session → the notice is not shown again

PresentScreen.__init__
req: HLR-5734, HLR-5736, LLR-5734.1, LLR-5734.2, LLR-5736.1, LLR-5736.2
in: PresentScreen self; Board board; str project_id; str? project_name; str? cursor_id
out: None
func: CHANGED: also sets `self._entries = True`, the session-only presentation entries state; reset to shown on each new `R`; never saved in the board file
module: taskboard/app.py
examples: (AT-5734) a fresh PresentScreen on Fixture G's Portal Acme → `_entries` `True`, and the frame at 118×30 opens with the LOG block of `entries.views.118.block`
examples: (AT-5734) after `e` hides the block, `esc` and reopen `R` → `_entries` `True` again, block shown again

PresentScreen.action_entries
req: HLR-5734, HLR-5736, HLR-5739, LLR-5734.1, LLR-5734.2, LLR-5736.2, LLR-5739.2
in: PresentScreen self
out: None
func: NEW: no-op below `PRESENT_MIN_WIDTH` (36); toggles `_entries`, resets `_scroll = 0`, repaints through the shipped `_paint()` (which updates `#present-frame` with `_frame_text` and `#present-hint`); writes no board field and adds no cursor stop
module: taskboard/app.py
examples: (AT-5734) Fixture G at 118×30 view 1: `e` hides the LOG block, `e` shows `entries.views.118.block` again, `E` hides and `E` shows; board file bytes unchanged
examples: (AT-5734) at 30 columns `e` → frame stays the narrow `widen to 36+ columns`, nothing changes
examples: (TC-6432) view 2 with the notes scrolled down (`_scroll` > 0), `e` → `_scroll` `0`, the painted frame starts at the notes' top
examples: (AT-5734) cursor on `Pasarela de pagos` in view 1 and on `Portal Acme` in view 3 → cursor ids unchanged across the toggle, `↑`/`↓` move only between task/project stops, board bytes unchanged

PresentScreen._paint
req: HLR-5734, LLR-5734.1
in: PresentScreen self
out: None
func: UNCHANGED (shipped, `app.py:319`): the screen's one repaint — updates `#present-frame` with `_frame_text()` and `#present-hint` with the hint row; `action_entries` ends with it as `action_hide` does
module: taskboard/app.py
examples: (TC-6432) after `action_entries` on Fixture G view 1 at 118×30 → `#present-frame` shows the frame without the LOG block and the hint row is repainted

PresentScreen._render_all
req: HLR-5735, HLR-5736, LLR-5735.2, LLR-5735.4, LLR-5736.1
in: PresentScreen self
out: PresentAll all
func: CHANGED: passes `entries=self._entries` to `render_present_all`; view 3 keeps its cursor and layout fold
module: taskboard/app.py
examples: (AT-5735) Fixture P view 3 at 118×30 with `_entries` `True` → `timeline_w` `93`, the frame holds `entries.view3.118.block`
examples: (AT-5736) view 3 after `e` with `_entries` `False` → no `── LOG` line, shipped frame

PresentScreen._frame_text
req: HLR-5735, HLR-5736, LLR-5735.1, LLR-5735.4, LLR-5736.1, LLR-5736.2
in: PresentScreen self; int? scroll = None
out: Text frame
func: CHANGED: passes `entries=self._entries` to `render_present` in views 1/2; view 3 delegates to `_render_all`
module: taskboard/app.py
examples: (AT-5735) Fixture G Portal Acme view 1 at 118×30 with `_entries` `True` → LOG block equals `entries.views.118.block`
examples: (AT-5736) the same frame with `_entries` `False` → byte-identical to the shipped frame, no `── LOG`

PresentScreen._keys_hint
req: HLR-5734, HLR-5739, LLR-5734.4, LLR-5739.3
in: PresentScreen self; int w; int hidden; int room
out: Text hint
func: CHANGED: wordings insert `· e entries` after `a show all` / `a all` and `e` in the compact wording (`⇥ ←→ ␣ e x esc`, `⇥ ←→ ↑↓ ␣ K J enter a e x esc`); keeps the first-fits rule in display cells, the `  ? keys` tail, chip precedence and `esc leave` below 36 columns; the pinned `tests/test_present_narrow.py` WORDINGS/THRESHOLDS are re-baselined to `hints.narrow_rebaseline`
module: taskboard/app.py
examples: (AT-5734) gantt at 118 → plain `1 gantt  2 split  3 all  ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · e entries · x export · esc leave  ? keys`, ends `  ? keys`
examples: (AT-5734) split at 118 → plain `1 gantt  2 split  3 all  pgdn · ⇥ next · ←→ ↑↓ · ␣ hide · a show all · e entries · x export · esc  ? keys`
examples: (AT-5734) all at 118 → plain `1 gantt  2 split  3 all  ⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · e entries · x · esc  ? keys`
examples: (AT-5734) gantt at 80 → plain `1 gantt 2 split 3 all ⇥ ←→ ␣ e x esc  ? keys`
examples: (AT-5734) at 30 columns → plain `esc leave`
examples: (TC-1904 re-baseline) gantt with 0 hidden → first widths `hints.narrow_rebaseline.thresholds["gantt,0"]` (`compact` 38, `short` 76, `middle` 92, `long` 103), measured as the shipped table was (`self_check_shipped_equals_test_literal` true)

PresentScreen.action_export
req: HLR-5737, LLR-5737.1, LLR-5737.2, LLR-5737.3, LLR-5737.4
in: PresentScreen self
out: None
func: CHANGED: when `_entries` is true, builds `d["entries"]` as a map `<board key>:<project id>` (the keys `report_html.extract` uses) to plain deck rows from `present_entries_data` over the proxy lanes `present_deck_boards` returns, before `report_deck.render`; when hidden attaches nothing; shipped `_write_report` write/error path stays
module: taskboard/app.py
examples: (AT-5737) Fixture G view 1 at 118×30, entries shown, `x` → deck holds `<h3>Entries</h3>` and all 11 `deck.items` (`Nov 16 · ● Kickoff con Acme; alcance firmado · Descubrimiento` through `Dec 16 · + Acme pide SSO: se agrega la tarea · Integración`)
examples: (AT-5737) press `e` then `x` on Fixture G view 1 → deck bytes hold no `<h3>Entries</h3>`, no `El proveedor no entrega la API de pagos`, no `Kickoff con Acme`, no `NO FOLLOW-UP`, no `María escribió`
examples: (AT-5737) view 3 on Fixture P, entries shown → Portal Acme slide holds `deck.small_rows` (`Nov 16 · ● Kickoff con Acme; alcance firmado · Descubrimiento`, `Dec 9 · ▲ El proveedor no entrega la API de pagos · Integración · @maria · NO FOLLOW-UP · 2d`); hiding App móvil removes its entries
examples: (TC-6447) `Path.write_text` raising `PermissionError(13, "Permission denied")` → toast `Report not (fully) written: [Errno 13] Permission denied`, no offer live, board bytes unchanged
examples: (TC-6446) view 1 excludes App móvil's entries; view 3 with App móvil hidden excludes its entries and slide; board file and `history.jsonl` unchanged

keymap.PRESENT_KEYS
req: HLR-5734, HLR-5739, LLR-5734.3, LLR-5734.5, LLR-5739.1, LLR-5739.2
in: none
out: tuple[PresentKey, ...] keys
func: CHANGED: adds one `PresentKey` row with binds `(("e", "entries"), ("E", "entries"))`, show `e E`, label `show / hide the entries`, group `CURATE`, view `None`; feeds `present_bindings()` / `PresentScreen.BINDINGS` (all priority) and the `?` window; every existing row stays; the TC-4926 oracle `tests/milestone_row_present_base.json` (`bindings`, `keys_lines`) is re-baselined with the row
module: taskboard/keymap.py
examples: (AT-5734) `?` window in gantt, split and all → the row `  e E       show / hide the entries` in `CURATE`, live every view, beside every row of `keys.present_key_rows_before`
examples: (TC-6436) the seat → `keys.new` `["e","E"]`, `keys.free` `["e","E"]`, all 28 `keys.bound_before` keys still bound, and `present_bindings()` gains `("e", "entries")` and `("E", "entries")` all priority
examples: (AT-5739) Windows Terminal delivery → `e` yields `events.Key("e", "e")` and `E` yields `events.Key("E", "E")`, matching the seat with no modifier; `e` is the letter fallback
examples: (AT-5739) no new app-level binding or key-bar token and no existing presentation key changes, relative to the merged incG1–incG3 tree (incG2's `E`, incG3's `<`/`>` are theirs)

views.present_entry_glyph
req: HLR-5735, HLR-5738, LLR-5735.3, LLR-5738.5
in: Project project; Entry entry; date today
out: str glyph
func: NEW pure: reads I-G2-1 only; `▲` when `entry` is a roadblock whose id is in `entries.open_roadblocks(project, today)`, `✓` for a resolved roadblock or a `resolved` entry, `●` for a note, `+` for a task, `•` for a follow-up
module: taskboard/views.py
examples: (AT-5735) Fixture G Portal Acme entries → `e1` `●`, resolved roadblock `e3` `✓`, follow-up `e3f1` `•`, resolved entry `e3r` `✓`, open silent roadblock `e4` `▲`, task `e7` `+`, open followed `e6` `▲`
examples: (TC-6452) hostile stored entries through the total reader → valid entries get their glyphs, invalid ones are not drawn, no raise

views.present_entry_tail
req: HLR-5735, HLR-5738, LLR-5735.3, LLR-5738.3, LLR-5738.4
in: Project project; Entry entry; date today
out: str tail
func: NEW pure plain tail: non-roadblock `""`; roadblock ` · <owner text>` (`@<handle>` or `sin responsable`) then, for an open roadblock read through `open_roadblocks`, ` · NO FOLLOW-UP · <N>d` when `silent_days` is not None, else ` · next <Mon D>` when `Roadblock.next` (an ISO `str | None`, I-G2-1 amended) parses through the shipped total `parse_iso`, formatted from that date through `views.GRID_MONTHS`; a `next` that is None or unparsable adds nothing and never raises; board strings flattened
module: taskboard/views.py
examples: (TC-6439) silent roadblock `e4` → ` · @maria · NO FOLLOW-UP · 2d`
examples: (AT-5735) open roadblock `e6` next 2026-12-18 → ` · @luis · next Dec 18`
examples: (TC-6439) roadblock `o-e2` with owner null → ` · sin responsable`
examples: (TC-6439) resolved roadblock `e3` → ` · @ana`; note `e1`, follow-up `e3f1`, resolved `e3r` → `""`
examples: (TC-6463) open roadblock `nx-e1` whose `Roadblock.next` is None → ` · @luis` (`entries.tails.next_none`); `e6` with `Roadblock.next` `"2026-12-18"` → ` · @luis · next Dec 18`; `nb-e1` with `Roadblock.next` `"2026-13-45"` → ` · @luis`, nothing raised (`entries.tails.next_bad`)

views.present_entry_row
req: HLR-5735, HLR-5738, LLR-5735.3, LLR-5735.5, LLR-5735.6, LLR-5736.1, LLR-5738.2, LLR-5738.3, LLR-5738.4
in: Project project; Entry entry; date today; int width; bool project_suffix = False
out: str row
func: NEW pure frame row markup: `  <Mon D>  <glyph> <text> · <stage>` + optional ` · <project>` + `<tail>`; every board string flattened (`strip_controls` + whitespace), stage name from I-G1-1 `project_stages(project)` else `no stage`, plain line clipped with `views.clip` (glyph boundary, `…` last), then made literal markup with `views._literal` (never bare `rich.markup.escape`), the whole `NO FOLLOW-UP · <N>d` token wrapped reverse `over` only when the clip leaves it whole (no partial style), and padded with `views._pad` to exactly `width`; `project_suffix` keyword-only
module: taskboard/views.py
examples: (AT-5735) Portal Acme `e1` at width 118 → plain `  Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento` padded with spaces to 118 cells
examples: (AT-5735) Portal Acme `e4` at width 118 → plain `  Dec 9  ▲ El proveedor no entrega la API de pagos · Integración · @maria · NO FOLLOW-UP · 2d`
examples: (AT-5735) Portal Acme `e4` at width 80 → plain `  Dec 9  ▲ El proveedor no entrega la API de pagos · Integración · @maria · NO …`
examples: (AT-5735) Portal Acme `e6` → plain `  Dec 15  ▲ Ambiente de QA caído · Integración · @luis · next Dec 18`
examples: (TC-6441) CJK note at width 80 → plain `  Dec 9  ● 修正支付网关的错误并通知供应商，确认每一笔退款到账后再关闭该事件 · I…` (80 cells, 48 codepoints, ends `…`); at 118 → 89 cells, no cut
examples: (TC-6450) control text `Fix\r\nbug\x07\tnow` → plain `  Dec 9  ● Fix bug now · Integración`, no control byte
examples: (TC-6462) backslash text `C:\[tmp] x\\y fin\` with stage `QA\` → painted exactly, padded, at every width 12–40 (`literal_exact_count` 29 of 29); bare `escape` misprints at `markup.backslash.escape_misprinted_widths`, at 35 painting `QA\\`
examples: (TC-6449) hostile text → plain `  Dec 9  ▲ [b]Fix[/b] [@click=app.quit]now[/] <script>alert("x")</script> & "q" · Integración · @ma<script>ria · NO FOLLOW-UP · 2d` and at 118 clipped `  Dec 9  ▲ [b]Fix[/b] [@click=app.quit]now[/] <script>alert("x")</script> & "q" · Integración · @ma<script>ria · NO F…`, painted literally with no action and no MarkupError

views.present_entries_block
req: HLR-5735, HLR-5736, HLR-5738, LLR-5735.1, LLR-5735.2, LLR-5735.4, LLR-5735.5, LLR-5735.6, LLR-5736.1, LLR-5738.2, LLR-5738.4, LLR-5738.5
in: Board board; tuple[str, ...] project_ids; date today; int width; bool project_suffix; int? max_lines = None
out: list[str] lines
func: NEW pure: for `project_ids` in order reads I-G2-1 `project_entries(project)`, sorts each project's entries by `at` ascending (stored order on equal dates), builds `present_entry_row` lines; rule `── LOG · the entries on the same days ` padded with `─` to width (clipped when narrower); at most `PRESENT_ENTRY_MAX = 5` rows then `  … +<K> more entries` clipped and padded with `views._pad`; every line exactly `width` cells (so `_present_finish`'s assertion holds); returns `[]` when the scope has no entries; `project_suffix` and `max_lines` keyword-only; `max_lines` (view 3's rows left under its projects, E3-G4-9 as written into LLR-5735.2 at integration, R-E4-2) shortens the block first — rule, as many rows as fit, then `  … +<K> more entries` — and returns `[]` below 2
module: taskboard/views.py
examples: (AT-5735) Fixture G Portal Acme at width 118, project_ids `("p-portal",)`, project_suffix `False` → seven lines: rule starting `── LOG · the entries on the same days `, five rows of `entries.views.118.block` (`  Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento` through `  Dec 9  ▲ El proveedor no entrega la API de pagos · Integración · @maria · NO FOLLOW-UP · 2d`), then `  … +6 more entries`
examples: (AT-5735) Fixture G Portal Acme at width 80 → block equals `entries.views.80.block` (the Dec 9 row ends `NO …`)
examples: (TC-6461) every block at 196, 194, 118 and 80 → `entries.views.<w>.block_cells` all `<w>`; view 3 → `entries.view3.<w>.block_cells` all the timeline width (93 at 118)
examples: (AT-5735) Fixture P view 3 at width 93, project_ids `("sp1","sp2")`, project_suffix `True` → `entries.view3.118.block`: Portal Acme rows then App móvil rows, with ` · Portal Acme` / ` · App móvil` suffixes
examples: (AT-5735) Fixture P view 3 at width 80 → `entries.view3.80.block`
examples: (AT-5736) a project with no entries or a hidden scope → `[]`, no rule, no row, no elision
examples: (TC-6438) Fixture G Desarrollo view 3 at 80, `max_lines` 3 → rule, first row, `  … +15 more entries`; `max_lines` 2 → rule, `  … +16 more entries`; `max_lines` 1 → `[]` (E3-G4-9, R-E4-2)
examples: (TC-6441) CJK note at width 80 → row `  Dec 9  ● 修正支付网关的错误并通知供应商，确认每一笔退款到账后再关闭该事件 · I…` (80 cells, ends `…`)

views.present_entries_data
req: HLR-5737, HLR-5738, LLR-5737.1, LLR-5737.3, LLR-5738.3, LLR-5738.5
in: Board board; tuple[str, ...] project_ids; date today
out: dict[str, list[str]] rows_by_project
func: NEW pure deck rows: per requested project id in order, reads I-G2-1 `project_entries(project)`, sorts by `at` ascending (stored order on ties), builds plain rows `<Mon D> · <glyph> <text> · <stage><tail>` with no leading spaces, no project suffix and no 5-row cap; fields flattened but not escaped (deck escapes through `report._e`); returns `{project_id: rows}`
module: taskboard/views.py
examples: (AT-5737) Fixture G Portal Acme → 11 rows equal `deck.rows`, from `Nov 16 · ● Kickoff con Acme; alcance firmado · Descubrimiento` through `Dec 16 · + Acme pide SSO: se agrega la tarea · Integración`
examples: (AT-5737) Fixture P Portal Acme → `deck.small_rows` (`Nov 16 · ● Kickoff con Acme; alcance firmado · Descubrimiento`, `Dec 9 · ▲ El proveedor no entrega la API de pagos · Integración · @maria · NO FOLLOW-UP · 2d`)
examples: (TC-6450) control text `Fix\r\nbug\x07\tnow` → deck row holds `Fix bug now` and no control byte
examples: (TC-6452) hostile stored entries → only valid entries yield rows, huge strings stay one plain row, no raise

views.render_present
req: HLR-5735, HLR-5736, LLR-5735.1, LLR-5735.4, LLR-5735.6, LLR-5736.1, LLR-5736.2, LLR-5738.2
in: Board board; str? project_id; str? cursor_id; date today; int width; int height; str view = "gantt"; int scroll = 0; bool entries = True
out: Text frame
func: CHANGED: resolves the project (first-visible fallback as shipped); when `entries` and it has entries, inserts `present_entries_block(board, (proj.id,), today, width, project_suffix=False)` after the `─` separator and before the briefs/notes; hidden or no entries leaves the frame byte-identical to the shipped view; no cursor stop added
module: taskboard/views.py
examples: (AT-5735) Fixture G Portal Acme view gantt at 118×30, entries `True` → LOG block equals `entries.views.118.block` under the `─` separator
examples: (AT-5736) Fixture G view gantt at 118×30, entries `False` → byte-identical to the shipped frame, no `── LOG`
examples: (TC-6461) Fixture G views gantt and split with entries `True` at 196, 194, 118 and 80 → every frame line is the width; `_present_finish` raises no `AssertionError`
examples: (AT-5736) a project with no entries, entries `True` → shipped frame, no `── LOG` and no reserved row
examples: (TC-6442) views split and gantt with entries hidden at 118×30 → no `── LOG` line and no entry text

views._all_layout
req: HLR-5735, HLR-5736, LLR-5735.2, LLR-5736.1, LLR-5736.2
in: list plan; str? cur_pid; frozenset folded; int room; int entries_rows = 0
out: tuple(dict open_, bool gap, list stops, dict rows)
func: CHANGED: lays out against `room - entries_rows` so the view 3 LOG block's rows are reserved and the `+N more rows not shown` overflow row never covers them; stops still hold only projects and tasks, never entries
module: taskboard/views.py
examples: (AT-5735) Fixture P two shown projects at 118×30 with the 5-line `entries.view3.118.block` → reserves those `5` rows, no overflow line covers a block row
examples: (AT-5736) entries hidden or absent → `entries_rows` `0`, shipped fold and stops unchanged

views._all_timeline
req: HLR-5735, HLR-5736, HLR-5738, LLR-5735.2, LLR-5735.4, LLR-5735.6, LLR-5736.1, LLR-5736.2, LLR-5738.2
in: Board board; int width; int height; date today; tuple? cur; frozenset folded; bool rail_focus; bool entries = True
out: tuple(list lines, list stops, tuple? drawn)
func: CHANGED: when `entries`, builds `present_entries_block(board, tuple(p.id for p in plan), today, width, project_suffix=True)` over every shown project in `present_order`, reserves its rows in `_all_layout`, and appends it after the last project row inside the timeline width (no rail); when the rows left under the projects cannot hold the whole block, rebuilds it with `max_lines` = the rows left, so the block shortens before any project row is cut and is not drawn below 2 rows (E3-G4-9, R-E4-2); hidden or no entries unchanged
module: taskboard/views.py
examples: (AT-5735) Fixture P at width 93 height 30, entries `True` → block equals `entries.view3.118.block` after the last project row, timeline width `93`, no rail overlap
examples: (AT-5735) Fixture P at width 80, entries `True` → block equals `entries.view3.80.block`
examples: (AT-5735) App móvil hidden → its rows are absent from the block
examples: (AT-5736) entries `False` → no `── LOG`, shipped timeline rows
examples: (TC-6438) Fixture G Desarrollo at 80×10 → both project heads, then the rule and `  … +16 more entries`; at 80×9 and 118×8 → both heads, no `── LOG` (E3-G4-9, R-E4-2)

views.render_present_all
req: HLR-5735, HLR-5736, LLR-5735.2, LLR-5735.6, LLR-5736.1
in: Board board; tuple? cursor; date today; int width; int height; frozenset folded = frozenset(); bool rail_focus = False; bool entries = True
out: PresentAll all
func: CHANGED: passes `entries` to `_all_timeline`; at 100+ columns timeline width is `width - PRESENT_RAIL_W - 1` (93 at 118) and `timeline` is the frame without the rail; below 100 no rail; below 36 the narrow frame is unchanged
module: taskboard/views.py
examples: (AT-5735) Fixture P at 118×30, entries `True` → `timeline_w` `93`, `timeline` holds `entries.view3.118.block`, every block line present with no `+N more rows not shown` overwrite
examples: (AT-5735) Fixture P at 80×24, entries `True` → timeline width `80`, block equals `entries.view3.80.block`
examples: (TC-6461) Fixture P with entries `True` at 196, 194, 118 and 80 → every timeline line is the timeline width, `_present_finish` passes
examples: (AT-5736) Fixture P with entries `False` → shipped PresentAll, no `── LOG`

report_deck._entries
req: HLR-5737, HLR-5738, LLR-5737.1, LLR-5737.4, LLR-5738.1
in: dict entries; str project_key
out: str html
func: NEW: takes `entries.get(project_key, [])`; empty string when none; else `<h3>Entries</h3><ul>` plus one `<li class="entry">` per row holding the row escaped through `report._e` (`esc`), then `</ul>`
module: taskboard/report_deck.py
examples: (AT-5737) the 11 rows for `dev:p-portal` → heading `<h3>Entries</h3>`, the 11 `deck.items`, section equal to `deck.section`
examples: (TC-6447) no rows for the key → `deck.empty_section` `""`, no heading
examples: (TC-6448) hostile row `markup.deck_row_plain` → item `markup.deck_item`, escaped `markup.deck_row_escaped` with `&lt;script&gt;`, `&amp;`, `&quot;`; `markup.raw_script_in_escaped` `False` and `markup.raw_bracket_in_escaped` `False`

report_deck._project_slide
req: HLR-5737, HLR-5738, LLR-5737.1, LLR-5737.2, LLR-5737.4, LLR-5738.1
in: dict p; list tasks; dict boards; dict marks; date today; int n; dict? entries = None
out: str html
func: CHANGED: inserts `_entries(entries or {}, p["key"])` after `_notes(live)` and before the `<p class="foot">` footer; no heading when the project has no rows; the shipped head, chart and foot stay
module: taskboard/report_deck.py
examples: (AT-5737) Portal Acme slide with its `entries` rows → section equals `deck.section` after the notes and before the footer
examples: (TC-6447) slide for a project with no entries in scope → no `<h3>Entries</h3>`, empty section `""`
examples: (AT-5737) slide with no `entries` argument → shipped slide HTML unchanged

report_deck.render
req: HLR-5737, HLR-5738, LLR-5737.1, LLR-5737.2, LLR-5737.3, LLR-5737.4, LLR-5738.1
in: dict d
out: str html
func: CHANGED: passes `d.get("entries", {})` (the map attached by `PresentScreen.action_export` only while entries are shown; absent for `H`'s deck and hidden entries) to `_project_slide`; cover, overview, `slide_projects(d)` scope and CSS/JS unchanged
module: taskboard/report_deck.py
examples: (AT-5737) `d` from Fixture G view 1 with `entries` attached → deck holds `deck.heading` and all 11 `deck.items`
examples: (AT-5737) `d` with entries hidden (no `entries` key) → bytes hold no `<h3>Entries</h3>`, no `El proveedor no entrega la API de pagos`, no `Kickoff con Acme`, no `NO FOLLOW-UP`, no `María escribió`
examples: (TC-6446) a project the deck leaves out (hidden, archived or without a slide) contributes no entries; `H`'s deck (no `entries` key) stays its shipped slides

## Entities

[Data: TaskboardApp._followup_noticed]
in: bool
desc: session flag, False at construction, set True on the first `_notify_followups` evaluation, never saved in a board file
sequence:
  startNotice: TaskboardApp.__init__ → TaskboardApp._notify_followups wins → TaskboardApp._open_board

[Data: PresentScreen._entries]
in: bool
desc: presentation entries shown/hidden; True when a presentation opens, toggled by e/E, session-only, never written to the board
sequence:
  toggle: PresentScreen.__init__ → PresentScreen.action_entries wins → PresentScreen._paint

[Data: Deck entries map]
in: dict[str, list[str]]
desc: `d["entries"]` attached by PresentScreen.action_export only while entries are shown: project key (`<board key>:<project id>`) to plain deck rows; absent when hidden and for H's deck
sequence:
  exportShown: views.present_entries_data → PresentScreen.action_export wins → report_deck.render
  exportHidden: PresentScreen.action_export (!) → report_deck.render

[Interface: I-G1-1]
desc: stages: models.project_stages(project) total -> tuple[Stage, ...]; Stage(id, name, start, end, state, closed); task_stage(project, task) -> str | None (R-E1-3)

[Interface: I-G2-1]
desc: entries: entries.project_entries(project) total -> tuple[Entry, ...]; Entry(id, stage, kind, at, text, owner, next, stakeholders, parent, task_id); entries.open_roadblocks(project, today) -> tuple[Roadblock, ...] with Roadblock(entry, opened: str, last_note: str, next: str | None, owner, silent_days), ISO dates (R-E1-3; R-E3-1 for E3-G2-7)

[Interface: I-G3-1]
desc: drawing scope from the app view state (open board, batch-5 lens or one focused project); views reads I-G1-1 and I-G2-1 only

[I/O: Board files]
desc: active board files; the notice reads every other active board through `read_board_quiet` (no seed, no save, no `.corrupt` sidecar, no file of any kind — never `peek_board`, which as shipped quarantines a deep-nesting valid-JSON board); the deck proxy reads only the open board; the presentation entries toggle writes no board field

[Outside: key e]
desc: printable letter e, case-preserved by Textual's Windows driver, bound to PresentScreen.action_entries

[Outside: key E]
desc: Shift+E printable letter, same entries toggle action

## Edges

[Interface: I-G2-1] ──▶ followup_notice_lines
[Interface: I-G2-1] ──▶ views.present_entry_glyph
[Interface: I-G2-1] ──▶ views.present_entry_tail
[Interface: I-G2-1] ──▶ views.present_entries_block
[Interface: I-G2-1] ──▶ views.present_entries_data
[Interface: I-G1-1] ──▶ views.present_entry_row
[Interface: I-G1-1] ──▶ views.present_entries_block
[Interface: I-G3-1] ──▶ views.render_present
[Interface: I-G3-1] ──▶ views.render_present_all
[Data: TaskboardApp._followup_noticed] ──▶ TaskboardApp.__init__
TaskboardApp.__init__ ──▶ [Data: TaskboardApp._followup_noticed]
[Data: TaskboardApp._followup_noticed] ──▶ TaskboardApp._notify_followups
TaskboardApp._notify_followups ──▶ [Data: TaskboardApp._followup_noticed]
TaskboardApp._open_board ──▶ TaskboardApp._notify_followups
TaskboardApp._notify_followups ──▶ followup_notice_lines
TaskboardApp._notify_followups ──▶ notice_lanes
notice_lanes ──▶ read_board_quiet
[I/O: Board files] ──▶ read_board_quiet
[Data: PresentScreen._entries] ──▶ PresentScreen.__init__
PresentScreen.__init__ ──▶ [Data: PresentScreen._entries]
PresentScreen.action_entries ──▶ [Data: PresentScreen._entries]
[Data: PresentScreen._entries] ──▶ PresentScreen._frame_text
[Data: PresentScreen._entries] ──▶ PresentScreen._render_all
[Data: PresentScreen._entries] ──▶ PresentScreen.action_export
PresentScreen._frame_text ──▶ PresentScreen._render_all
PresentScreen._frame_text ──▶ views.render_present
PresentScreen._render_all ──▶ views.render_present_all
PresentScreen.action_entries ──▶ PresentScreen._paint
PresentScreen._paint ──▶ PresentScreen._frame_text
PresentScreen.action_export ──▶ views.present_entries_data
PresentScreen.action_export ──▶ [Data: Deck entries map]
[Data: Deck entries map] ──▶ report_deck.render
report_deck.render ──▶ report_deck._project_slide
report_deck._project_slide ──▶ report_deck._entries
views.render_present ──▶ views.present_entries_block
views._all_timeline ──▶ views.present_entries_block
views.render_present_all ──▶ views._all_timeline
views._all_timeline ──▶ views._all_layout
views.present_entries_block ──▶ views.present_entry_row
views.present_entry_row ──▶ views.present_entry_glyph
views.present_entry_row ──▶ views.present_entry_tail
views.present_entries_data ──▶ views.present_entry_glyph
views.present_entries_data ──▶ views.present_entry_tail
[Outside: key e] ──▶ PresentScreen.action_entries
when: presentation open at 36+ columns
[Outside: key E] ──▶ PresentScreen.action_entries
when: presentation open at 36+ columns

 ## Requirement coverage

> HLR-5731 → TaskboardApp.__init__, TaskboardApp._notify_followups, TaskboardApp._open_board
> HLR-5732 → followup_notice_lines
> HLR-5733 → followup_notice_lines, TaskboardApp._notify_followups, read_board_quiet, notice_lanes
> HLR-5734 → PresentScreen.__init__, PresentScreen.action_entries, PresentScreen._paint, PresentScreen._keys_hint, keymap.PRESENT_KEYS
> HLR-5735 → PresentScreen._render_all, PresentScreen._frame_text, views.present_entry_glyph, views.present_entry_tail, views.present_entry_row, views.present_entries_block, views.render_present, views._all_layout, views._all_timeline, views.render_present_all
> HLR-5736 → PresentScreen.__init__, PresentScreen.action_entries, PresentScreen._render_all, PresentScreen._frame_text, views.present_entries_block, views.render_present, views._all_layout, views._all_timeline, views.render_present_all
> HLR-5737 → PresentScreen.action_export, views.present_entries_data, report_deck._entries, report_deck._project_slide, report_deck.render
> HLR-5738 → read_board_quiet, followup_notice_lines, views.present_entry_glyph, views.present_entry_tail, views.present_entry_row, views.present_entries_block, views.present_entries_data, views._all_timeline, report_deck._entries, report_deck._project_slide, report_deck.render
> HLR-5739 → TaskboardApp._notify_followups, TaskboardApp._open_board, PresentScreen.action_entries, PresentScreen._keys_hint, keymap.PRESENT_KEYS
> LLR-5731.1 → TaskboardApp.__init__, followup_notice_lines, TaskboardApp._notify_followups, TaskboardApp._open_board
> LLR-5731.2 → TaskboardApp.__init__, TaskboardApp._open_board
> LLR-5731.3 → TaskboardApp.__init__, TaskboardApp._notify_followups, TaskboardApp._open_board
> LLR-5732.1 → followup_notice_lines
> LLR-5732.2 → followup_notice_lines
> LLR-5732.3 → followup_notice_lines
> LLR-5733.1 → TaskboardApp._notify_followups, read_board_quiet, notice_lanes
> LLR-5733.2 → followup_notice_lines, TaskboardApp._notify_followups, read_board_quiet, notice_lanes
> LLR-5733.3 → followup_notice_lines, TaskboardApp._notify_followups, read_board_quiet, notice_lanes
> LLR-5733.4 → followup_notice_lines
> LLR-5733.5 → followup_notice_lines
> LLR-5734.1 → PresentScreen.__init__, PresentScreen.action_entries, PresentScreen._paint
> LLR-5734.2 → PresentScreen.__init__, PresentScreen.action_entries
> LLR-5734.3 → keymap.PRESENT_KEYS
> LLR-5734.4 → PresentScreen._keys_hint
> LLR-5734.5 → keymap.PRESENT_KEYS
> LLR-5735.1 → PresentScreen._frame_text, views.present_entries_block, views.render_present
> LLR-5735.2 → PresentScreen._render_all, views.present_entries_block, views._all_layout, views._all_timeline, views.render_present_all
> LLR-5735.3 → views.present_entry_glyph, views.present_entry_tail, views.present_entry_row
> LLR-5735.4 → PresentScreen._render_all, PresentScreen._frame_text, views.present_entries_block, views.render_present, views._all_timeline
> LLR-5735.5 → views.present_entry_row, views.present_entries_block
> LLR-5735.6 → views.present_entry_row, views.present_entries_block, views.render_present, views._all_timeline, views.render_present_all
> LLR-5736.1 → PresentScreen.__init__, PresentScreen._render_all, PresentScreen._frame_text, views.present_entry_row, views.present_entries_block, views.render_present, views._all_layout, views._all_timeline, views.render_present_all
> LLR-5736.2 → PresentScreen.__init__, PresentScreen.action_entries, PresentScreen._frame_text, views.render_present, views._all_layout, views._all_timeline
> LLR-5737.1 → PresentScreen.action_export, views.present_entries_data, report_deck._entries, report_deck._project_slide, report_deck.render
> LLR-5737.2 → PresentScreen.action_export, report_deck._project_slide, report_deck.render
> LLR-5737.3 → PresentScreen.action_export, views.present_entries_data, report_deck.render
> LLR-5737.4 → PresentScreen.action_export, report_deck._entries, report_deck._project_slide, report_deck.render
> LLR-5738.1 → report_deck._entries, report_deck._project_slide, report_deck.render
> LLR-5738.2 → views.present_entry_row, views.present_entries_block, views.render_present, views._all_timeline
> LLR-5738.3 → followup_notice_lines, views.present_entry_tail, views.present_entry_row, views.present_entries_data
> LLR-5738.4 → followup_notice_lines, views.present_entry_tail, views.present_entry_row, views.present_entries_block
> LLR-5738.5 → read_board_quiet, followup_notice_lines, views.present_entry_glyph, views.present_entries_block, views.present_entries_data
> LLR-5739.1 → keymap.PRESENT_KEYS
> LLR-5739.2 → keymap.PRESENT_KEYS, PresentScreen.action_entries
> LLR-5739.3 → TaskboardApp._notify_followups, TaskboardApp._open_board, PresentScreen._keys_hint
