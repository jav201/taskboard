# Code-Wire prototype — incT4 (views.py, app.py) — the lens drawn and presented

Only the differences from `graph-baseline-T4.cw.md`: eighteen nodes (sixteen CHANGED,
`_origin_mark` and `_board_name` NEW) and the edges between them. TODAY Thursday 2026-12-17;
every computed value quoted in the `examples:` lines comes from `incT4/examples/examples.json`
(regenerated after the E1 rulings R-E1-7, R-E1-10, R-E1-11 and the E3 corrections: the lens
composition copies foreign ids with `<entry>:<id>`; `LensBoard.path` is the open board's
path). The pinned interfaces `I-T1-1`, `I-T3-1`, `I-T3-2` and `I-T4-1` are honoured
unchanged: `views` is the only module that reads `origin(lens_board, project)` (imported from
`lens`, the parameter named `lens_board`), `app.py` reads only the lanes `views` returns, and
the lens label is the exact tuple `("<word> · <B> boards · <P> projects", "lens")`.

> The seats that do not change are not nodes: `keymap.KEYMAP` (`R` → `present`) and
> `keymap.PRESENT_KEYS` (`1`/`2`/`3`, `tab`/`shift+tab`, `x` → `export`) already carry the keys
> (HLR-5639); `PresentScreen._hint` already calls `board_chip_text` and fits the keys to the
> remaining cells (LLR-5634.3); `render_present` (views 1/2) already presents the selected
> task's project of the board and keeps its header/span row (LLR-5635.2); and
> `report_html.extract` / `report_deck.render` already take lanes and escape board strings
> through `report._e` (LLR-5636.6). `views.HEX` gains `lens-chip` = `#0d1117 on #2dd4bf`
> and `chip-<colour>` = `#0d1117 on board_hex(<colour>)` for every `PROJECT_COLORS` colour
> (violet included), without `bold`; callers add `b`/`bold` so the `chip-<colour>` tone, the
> lens chip and `tag_chip_colour` resolve to one form; an unknown/hostile colour uses
> `chip-violet` and never looks up the raw colour string.

## Nodes

board_chip
req: HLR-5634, LLR-5634.1, LLR-5634.2, LLR-5634.4, LLR-5637.2, LLR-5638.1, LLR-5638.3
in: tuple[str, str]? label
out: str markup
func: CHANGED: when `label` is a two-tuple with `label[1] == "lens"` (the fixed marker, never a board colour), split `label[0]` on the first ` · ` into `<word>` and `<rest>` and return `[b {HEX["lens-chip"]}] {escape(word)} [/][{HEX["mut"]}] {escape(rest)} [/] ` — `<word>` (`# <tag>` or `every board`) drawn whole (escaped, not cut to 24 cells; incT1 bounds the tag); else the shipped board-name chip path with the name flattened by `_board_name` first (`board_hex(colour)`, name fitted to 24 cells, escaped); `HEX` values carry no `bold` and the caller adds `b`; no lens marker is ever drawn in the presentation frame or an export
module: taskboard/views.py
examples: (TC-6040) label ("# acme · 3 boards · 3 projects", "lens") → markup `[b #0d1117 on #2dd4bf] # acme [/][#8b98a5] 3 boards · 3 projects [/] ` (`head.acme.board_chip_markup`)
examples: (TC-6041) label ("every board · 3 boards · 10 projects", "lens") → markup `[b #0d1117 on #2dd4bf] every board [/][#8b98a5] 3 boards · 10 projects [/] ` (`head.every.board_chip_markup`)
examples: (TC-6055) hostile tag label ("[red]acme[/red] · 1 board · 1 project", "lens") → chip plain ` [red]acme[/red]  1 board · 1 project  ` and `hostile.head_tag_literal` true (`hostile.chip_plain`, `hostile.head_tag_literal`)
examples: (TC-6041) header fallback at 20 columns → plain ` # acme  3 boards ·…` and `head.fallback.is_literal` true (`head.fallback.plain`)
examples: (TC-6062) lens # acme at 118×30 → presentation frame `has_tag` false (`present_frame_no_chip.acme.has_tag`); no lens chip in the frame
examples: (AT-5637) no lens label ("Desarrollo", "sky") → shipped chip `[b #0d1117 on #38bdf8] Desarrollo [/] ` unchanged (`board_colours.Desarrollo`, LLR-5637.2)

board_chip_text
req: HLR-5634, LLR-5634.1, LLR-5634.3, LLR-5634.4, LLR-5637.2, LLR-5638.1, LLR-5638.3
in: tuple[str, str]? label
out: Text chip
func: CHANGED: for the lens label, `Text(" <word> ", style=f"bold {HEX['lens-chip']}")` then `" <rest> "` in `#8b98a5` (`#8b98a5` = `views.HEX["mut"]`); `<word>` whole and literal (rich `Text` parses no markup); non-lens path flattens the board name through `_board_name` and stays otherwise unchanged (name cut to 24 cells, one trailing space); control characters other than tab/newline are already removed by the load rule (`models.strip_controls` / `boards.clean_name`) and tab/newline in a board name are flattened by `_board_name` before the name reaches it
module: taskboard/views.py
examples: (TC-6040) label ("# acme · 3 boards · 3 projects", "lens") → plain ` # acme  3 boards · 3 projects `, cells `31` (`head.acme.chip_text_plain`, `head.acme.chip_text_cells`)
examples: (TC-6041) label ("every board · 3 boards · 10 projects", "lens") → plain ` every board  3 boards · 10 projects `, cells `37` (`head.every.chip_text_plain`, `head.every.chip_text_cells`)
examples: (TC-6042) presentation key line at 118 for # acme → ` # acme  3 boards · 3 projects 1 gantt 2 split 3 all ⇥ · ←→ · ␣ hide · a all · x export · esc  ? keys` (`present_hint.acme.118`)
examples: (TC-6042) chip truncated at 36 columns → ` # acme  3 boards · 3 pr…` (`present_hint.acme.chip_cut_36`)
examples: (TC-6055) hostile tag → plain ` [red]acme[/red]  1 board · 1 project  ` (`hostile.chip_plain`), `hostile.head_tag_literal` true
examples: (TC-6057) control byte in a board file/registry → `\u0007Portal` loads as `Portal`, `\u0007Board` cleans to `Board` (`control_example.loaded`, `control_example.registry_cleaned`, `stripped_by_load` true)
examples: (TC-6062) lens # acme presentation frame at 118×30 → `has_tag` false (`present_frame_no_chip.acme.has_tag`); no lens chip in the frame or export

_origin_mark
req: HLR-5631, HLR-5632, HLR-5633, HLR-5638, LLR-5631.6, LLR-5631.7, LLR-5631.8, LLR-5632.1, LLR-5633.1, LLR-5638.4
in: Origin origin
out: str mark
func: NEW: the one-cell, not-bold `▌` in `board_hex(origin.board_colour)`, with the violet `#a78bfa` fallback for an unknown colour; prefixes the gantt span label and the view 3 project label only when `origin(lens_board, project)` is not None, the matrix project row and lanes project lane label, and the first row of every card in a priority/horizon grouping
module: taskboard/views.py
examples: (TC-6036) origin board_colour `sky` → `▌` in `#38bdf8` (`gantt[196].marker_hex` first value)
examples: (TC-6036) origin board_colour `lime` → `▌` in `#a3e635` (`gantt[196].marker_hex` second value)
examples: (TC-6038) origin board_colour `violet` → `▌` in `#a78bfa` (`gantt[196].marker_hex` third value)
examples: (TC-6058) origin board_colour `not-a-colour` → `▌` in `#a78bfa` (`board_hex_unknown`, `board_hex_unknown_fallback`)

_board_name
req: HLR-5638, LLR-5638.1, LLR-5638.3
in: str name
out: str name
func: NEW: flatten every run of space/tab/newline/CR in a board name to one space and strip; called before fitting any board name in `board_chip`, `board_chip_text` and `_band_facts` so a tab/newline board name stays on one line
module: taskboard/views.py
examples: (TC-6055) `A\nB\tC` → `A B C`; `Desarrollo\ncomercial` → `Desarrollo comercial` (`whitespace_board_name.short.flat`, `whitespace_board_name.long.flat`)
examples: (TC-6055) both whitespace names render on one line in the band, head and chips (`whitespace_board_name.short/long.*_one_line` true)

_gantt_group_label
req: HLR-5632, LLR-5632.1, LLR-5632.2, LLR-5637.1, LLR-5637.2, LLR-5638.1, LLR-5638.2
in: GanttGroup g; int label_w; bool paged = False; Board? lens_board = None
out: str label
func: CHANGED: keyword-only `lens_board` (never shadowing the `lens` module); when `lens_board` is not None and `g.project is not None` and `origin(lens_board, g.project)` is not None, return `_origin_mark(origin)` + the shipped label rendered in `label_w - 1` cells (name escaped and fitted; facts `N open`/`N`, `▲n`, `✓n` shed `✓n`, then `▲n`, then `N` as shipped); otherwise the shipped label in `label_w` cells with no marker (no-lens goldens unchanged)
module: taskboard/views.py
examples: (TC-6036) lens # acme, Portal Acme at 196 (label_w `30`) → `▌▾ Portal Acme             ✓1` (`gantt[196].labels` first)
examples: (TC-6036) lens # acme, Contrato Acme at 196 → `▌▾ Contrato Acme`, Soporte Acme → `▌▾ Soporte Acme` (`gantt[196].labels`)
examples: (TC-6037) long project `Portal Acme — migración completa de la plataforma` at 196 and 118 → `▌▾ Portal Acme — migración c…`; at 80 → `▌▾ Portal Acme — m…` (`gantt_long[196].label`, `gantt_long[118].label`, `gantt_long[80].label`)
examples: (TC-6037) fixture labels at 80 → `▌▾ Portal Acme`, `▌▾ Contrato Acme`, `▌▾ Soporte Acme` (the `✓1` is shed; `gantt[80].labels`)
examples: (TC-6055) hostile project `Portal [bold]Acme[/bold]\` → `▌▾ Portal [bold]Acme[/bold]\` (`hostile.gantt_label`, `hostile.gantt_project_literal` true)
examples: (AT-5637) no lens → the shipped span label with no `▌` (goldens unchanged)

_gantt_frame
req: LLR-5632.1, LLR-5632.2, LLR-5637.1, LLR-5637.2
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: tuple(list[str] lines, set[str] drawn, list groups, GanttAxis ax)
func: CHANGED: the span-row call passes the board (the lens when one is open) into `_gantt_group_label(g, label_w, paged, lens_board=board)`, so lens span rows get the board mark and the `label_w - 1` shipped label; the rest of the frame is unchanged
module: taskboard/views.py
examples: (TC-6036) lens # acme at 196 → span labels equal `gantt[196].labels` (`▌▾ Portal Acme             ✓1` first)
examples: (TC-6036) lens # acme at 80 → span labels equal `gantt[80].labels` (`▌▾ Portal Acme` first)
examples: (AT-5637) no lens at 196 → no `▌` is added; the shipped frames stay byte-identical (goldens, LLR-5637.2)

_band_facts
req: HLR-5631, HLR-5638, LLR-5631.1, LLR-5631.2, LLR-5631.3, LLR-5631.4, LLR-5631.5, LLR-5637.1, LLR-5637.2, LLR-5638.1, LLR-5638.2, LLR-5638.3, LLR-5638.4
in: KanbanBand band; date today; Board board; str finish = ""
out: list[tuple] facts
func: CHANGED: when `band.project` is not None and `origin(board, band.project)` is not None, prepend `(f" {fit(_board_name(origin.board_name), 14).rstrip()} ", tone, True)` and `(" ", "mut")` before the shipped `▐ …` facts — `_board_name` flattens tab/newline to one space, `fit` measures in cells with `views.vis`, cuts to 14 cells with `…` on a glyph boundary; `tone` is `chip-<colour>` only when `origin.board_colour in PROJECT_COLORS`, else `chip-violet` (never `HEX[raw_colour]`); `views.HEX` gains `chip-<colour>` = `#0d1117 on board_hex(colour)` (violet included) without bold and the fact carries the bold flag; `_band_rule` paints the chip with `_literal`; the high band (`band.project is None`) and Inbox keep no chip; `origin` None leaves the shipped facts (no-lens goldens unchanged)
module: taskboard/views.py
examples: (TC-6031) lens # acme at 196, Desarrollo band → ` Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ──────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────` (`kanban[196].bands` first) and style `bold #0d1117 on #38bdf8` (`band_chip_styles.Desarrollo`)
examples: (TC-6031) lens # acme at 196, Comercial/Soporte bands → ` Comercial  ▐ Contrato Acme …` and ` Operación  ▐ Soporte Acme …` (`kanban[196].bands`, 3/3; `band_chip_styles`)
examples: (TC-6032) board names cut to 14 cells → `Plataforma de operaciones del equipo` (36 cells) gives fact ` Plataforma de… ` (16 cells); `開発チーム東京本社` (18) gives ` 開発チーム東 … ` (16); `A😀B` (4) gives ` A😀B ` (6) (`board_chip_cut`, 4/4)
examples: (TC-6033) lens # acme at 196/194/118/80 → every band line equals `kanban[<width>].bands` and plain lengths equal `band_plain_lengths` (12/12, e.g. at 80: ` Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ────┼───────`, 80 cells)
examples: (TC-6034) long board + project at 118 → ` Plataforma de…  ▐ Portal Acme — migración completa de la plataforma  1 open · ends Dec 27 · no due ─┼────────────────`; at 80 → ` Plataforma de…  ▐ Portal Acme — migración completa de la plataforma  1 open ───` (`kanban_long[118]`, `kanban_long[80]`, 4/4)
examples: (TC-6035) high band at 196/194/118/80 → equals `kanban[<width>].high_band` with no board chip (4/4; e.g. at 80 `── high  2 open · 2 projects ──────────┼─────────────────┼──────────────┼───────`)
examples: (TC-6055) hostile board `<script>&"x"` and project `Portal [bold]Acme[/bold]\` → band ` <script>&"x"  ▐ Portal [bold]Acme[/bold]\  1 open · ends Dec 22 · no due ────┼──────────────────────┼────────────────` and `hostile.band_chip_literal` true (`hostile.band`)
examples: (TC-6058) unknown board colour `not-a-colour` and hostile colour `not-a-colour] [bold red` → band ` Tablero raro  ▐ Proyecto raro  1 open · ends Dec 22 · no due ──────────────┼────────────────────────┼────────────────`, tone `chip-violet`, style `bold #0d1117 on #a78bfa` (`unknown_colour_band`)
examples: (TC-6055) whitespace board names `A\nB\tC` and `Desarrollo\ncomercial` → bands ` A B C  ▐ Proyecto ws …` and ` Desarrollo co…  ▐ Proyecto ws …`, one line (`whitespace_board_name`, `band_one_line` true)
examples: (TC-6057) board file `\u0007Portal` → loads as `Portal` (`control_example.loaded`, `stripped_by_load` true)
examples: (AT-5637) no lens → no chip fact; `goldens.band_base.lines` `17` and `goldens.band_app.lines` `17` unchanged (LLR-5637.2)

_all_label
req: HLR-5633, HLR-5638, LLR-5633.1, LLR-5633.2, LLR-5637.1, LLR-5637.2, LLR-5638.1, LLR-5638.2, LLR-5638.4
in: Project p; list[Task] ts; _PresentGeo g; bool on; str caret; Board? lens_board = None
out: str label
func: CHANGED: keyword-only `lens_board`; when `lens_board` is not None and `origin(lens_board, p)` is not None, return `_origin_mark(origin)` + the shipped `_all_label` called with `g._replace(label_w=g.label_w - 1)` (name escaped and fitted; facts `N open`/`N`, `▲n`, due word shed first, then the open count, the late count kept longest); otherwise the shipped label in `g.label_w` with no marker (no-lens goldens unchanged)
module: taskboard/views.py
examples: (TC-6038) lens # acme at 196 (label_w `30`) → `▌⟦ ■ Portal Acme       4 open`, `▌▾ ■ Contrato Acme     3 open`, `▌▾ ■ Soporte Acme      3 open` (`present_labels[196].labels`, 3/3)
examples: (TC-6038) lens # acme at 196 marker colours → `gantt[196].marker_hex` `#38bdf8`, `#a3e635`, `#a78bfa`
examples: (TC-6039) shed boundary at label_w `30` → without marker `⟦ ■ Acme Web 1 open ▲1 no due`; with marker (29 cells) `▌⟦ ■ Acme Web       1 open ▲1` (`present_label_shed.no_marker`, `present_label_shed.with_marker`)
examples: (TC-6039) long project at 118 and 80 → `▌⟦ ■ Portal Acme —…` (`present_labels.long-118.label`, `present_labels.long-80.label`)
examples: (AT-5637) no lens → 22 presentation rows unchanged, no `▌` (`goldens.present.rows` `22`)

_all_head_row
req: HLR-5633, HLR-5635, HLR-5639, LLR-5633.1, LLR-5633.2, LLR-5635.1, LLR-5635.2, LLR-5635.3, LLR-5635.4, LLR-5637.1, LLR-5637.2, LLR-5639.1, LLR-5639.2
in: Board board; Project p; list[Task] ts; _PresentGeo g; bool on; bool folded
out: str row
func: CHANGED: calls `_all_label(p, ts, g, on, ▸/▾, lens_board=board)` so every view 3 project head row begins with the board mark and draws the shipped label in `label_w - 1` cells, then pads the row to `g.width`; with the lens open, `R` opens the presentation on the lens in view 1 (`gantt`) and views 1/2/3 follow the lens's projects (no visible project → `No project to present.`, no `PresentScreen`); the presentation keys `R`, `1`/`2`/`3`, `tab`/`shift+tab` stay bound (unchanged keymap)
module: taskboard/views.py
examples: (TC-6038) lens # acme view 3 at 196 → the three project head labels equal `present_labels[196].labels` (3/3)
examples: (TC-6043) lens # acme, `R` → view 1 header `◆ PRESENT · Portal Acme  gantt                                                                        4 open · 1 done` (`present_headers.gantt`), view 3 header `◆ PRESENT · 3 projects  all                                       10 open · nothing past due` (`present_headers.all`), `present_headers.projects_in_all` `3`
examples: (TC-6044) lens # acme, `2` → `present_headers.split`; foreign selection `com:t-renov` → `◆ PRESENT · Contrato Acme  gantt                                                                      3 open · 0 done` (`present_headers.foreign_gantt`), `present_project_id` `p-portal`, `present_project_id_foreign` `com:c-acme`
examples: (TC-6046) lens with no visible project, `R` → `empty_present.present_project_id` `None` and notice `No project to present.`; no `PresentScreen` pushed
examples: (TC-6059) lens # acme, `R` → `keys.present` `R`; the `?` help and palette fallback list `Present` and run `action_present` (LLR-5639.1)
examples: (TC-6060) presentation open → `keys.present_views` `1 2 3`; `keys.present_bindings` contains `1`, `2`, `3`, `tab`, `shift+tab` (LLR-5639.2)
examples: (AT-5637) no lens → view 3 head rows carry no `▌`; goldens unchanged (LLR-5637.2)

present_deck_boards
req: HLR-5634, HLR-5636, HLR-5637, HLR-5638, LLR-5634.4, LLR-5636.1, LLR-5636.2, LLR-5636.3, LLR-5636.4, LLR-5636.5, LLR-5636.6, LLR-5637.1, LLR-5637.2, LLR-5638.1
in: tuple(str? bid, str name, str colour, Board board) lane; str? project_id
out: list[tuple] lanes
func: CHANGED: when `origin(lens_board, p)` is not None for the lens's projects (the lens board passed as `lens_board`), group the in-scope projects by `origin.board_id` in first-appearance order in `present_order(lens)` (the order view 3 draws) and return one `(origin.board_id, origin.board_name, origin.board_colour, proxy)` lane per origin board — view 1/2 only the presented project, view 3 every shown project in `present_order`; each proxy holds only that origin's in-scope projects and their shown tasks (copied, `urls` emptied); board names reach `report_html.extract`/`report_deck.render` escaped through `report._e`; no lens chip is drawn; the non-lens single-lane path is unchanged
module: taskboard/views.py
examples: (TC-6047) lens # acme view 3 (`project_id` None) → three lanes `dev/Desarrollo/sky`, `com/Comercial/lime`, `ops/Operación/violet` in that order (`deck.lanes`, 3/3)
examples: (TC-6048) lens # acme view 3 slides → sub lines start `Desarrollo · open 4 · done 1 · high 1 · 0 overdue · due no date · momentum: unaged`, `Comercial · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged`, `Operación · open 3 · done 0 · high 0 · 0 overdue · due no date · momentum: unaged` (`deck.slides`, 3/3)
examples: (TC-6049) lens # acme view 3 overview and cover → both lists `["Desarrollo", "Comercial", "Operación"]` (`deck.overview_boards`, `deck.cover_rows`, 6/6)
examples: (TC-6050) lens view 1/2 project `p-portal` → one lane `dev/Desarrollo` (`deck.view1_lanes`) and one slide board `["Desarrollo"]` (`deck.view1_slide_boards`)
examples: (TC-6051) lens # acme view 3 deck → `App móvil`, `Propuesta Globex`, `Guardias` absent, `deck.excluded_projects_absent` true (3/3 slide names `Portal Acme`, `Contrato Acme`, `Soporte Acme`)
examples: (TC-6052) hostile board `<script>&"x"` and project `Portal [bold]Acme[/bold]\` → `deck_raw_script` false, `deck_escaped_board` true (`&lt;script&gt;&amp;&quot;x&quot;`), `deck_escaped_project` true (`hostile.deck_*`)
examples: (TC-6047) lens # acme view 3 deck SHA-256 (foreign copies carry `<entry>:<id>` ids) → `9ebc9cd5ce3fc06903ae42a290dd11a38230eed5a988bcd0df452c85d2b1f3ec` (`deck.sha256_view3`)
examples: (AT-5637) no lens → single lane unchanged; `goldens.present.deck_hashes` `6` unchanged (LLR-5637.2)

PresentScreen.action_export
req: HLR-5634, HLR-5636, HLR-5639, LLR-5634.4, LLR-5636.1, LLR-5636.2, LLR-5636.4, LLR-5636.6, LLR-5637.2, LLR-5639.3
in: PresentScreen self
out: None
func: CHANGED: `boards = present_deck_boards(lane, pid)`; in views 1/2 derive the `project` key from the returned lane's own id — `f"{lane_id if lane_id is not None else '#0'}:{project.id}"` — matching `report_html.extract`'s `f"{bkey}:{p.id}"` (for a foreign copy the key is `com:com:c-acme`), so a lens project on another origin board exports; view 3 key stays None; `folder` stays `Path(self._board.path).parent / "reports"`, the open board's folder through `LensBoard.path` (I-T3-1, R-E1-8), never beside a synthetic file and never in another board's folder; writes `report_deck.render(report_html.extract(...))`, carrying no lens chip
module: taskboard/app.py
examples: (TC-6047) lens view 3, `x` → writes `present-2026-12-17.html` (`present_headers.file_view3`)
examples: (TC-6047) lens view 1/2 Portal Acme, `x` → writes `present-portal-acme-2026-12-17.html` (`present_headers.file_view12`)
examples: (TC-6047) lens reports folder → `deck.reports_folder_relative` `dev/reports`, `reports_folder_is_open_board` true, `reports_folder_beside_synthetic` false, `reports_folder_in_other_board` false
examples: (TC-6050) lens view 1/2 foreign-board project → the returned lane's own id keys the export; `deck.view1_lanes` `dev/Desarrollo`, `deck.view1_slide_boards` `["Desarrollo"]` for `p-portal`
examples: (TC-6061) presentation open → `keys.export` `x`; `keys.present_bindings` binds `x` to `export` and no other key list to `export` (`keys.present_bindings`)
examples: (TC-6062) lens export → no lens chip in the deck; `present_frame_no_chip.acme.has_tag` false
examples: (AT-5637) no lens → single-board deck path unchanged, `goldens.present.deck_hashes` `6`

_kanban_matrix
req: HLR-5631, HLR-5637, HLR-5638, LLR-5631.6, LLR-5637.1, LLR-5638.4
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map
out: list[str] lines
func: CHANGED: in a lens, for each project row whose `origin(board, p)` is not None, prefix `_origin_mark(origin)` before `c("▐ ", color)` and fit the name to `label_w - 3` cells so the row keeps its width; no-lens rows unchanged
module: taskboard/views.py
examples: (TC-6064) lens # acme at 196/194/118/80 → rows equal `kanban_modes.matrix[<width>].rows` after right-stripping (12/12, e.g. at 196 `▌▐ Portal Acme│ …`, `▌▐ Contrato A…│ …`, `▌▐ Soporte Ac…│ …`), marker_hex `#38bdf8`, `#a3e635`, `#a78bfa`

_kanban_lanes
req: HLR-5631, HLR-5637, HLR-5638, LLR-5631.7, LLR-5631.8, LLR-5637.1, LLR-5638.4
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map; str sort = "project"; str group = "project"; bool collapsed = False; str? focus = None
out: list[str] lines
func: CHANGED: in a lens: with group `project`, begin each project lane label with `_origin_mark(origin)` before `c("▐ ", color)` and fit the upper-case name to `label_w - 3`; with group `priority`/`horizon`, pass the per-card board mark into `card_cell` so every card's first row starts with `_origin_mark(origin)` in `wc - 1` content cells; group lane labels stay unchanged
module: taskboard/views.py
examples: (TC-6065) lens # acme, group `project` at 196/194/118/80 → lane label rows equal `kanban_modes.lanes[<width>].rows` after right-stripping (12/12, e.g. at 196 `▌▐ PORTAL ACME    │ …`), marker_hex `#38bdf8`, `#a3e635`, `#a78bfa`
examples: (TC-6066) lens # acme, group `priority`/`horizon` lanes at 196/194/118/80 → `marked_cards` equal `kanban_modes.<mode>[<width>-lanes].marked_cards` (8/8; e.g. priority at 196 is 11) and `all_marked` true

_kanban_grouped
req: HLR-5631, LLR-5631.8
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map; str sort = "project"; str group = "project"; bool collapsed = False; str? focus = None
out: tuple(list[str] lines, int pinned)
func: CHANGED: in a lens with group `priority`/`horizon`, pass the per-card board mark flag to `_kanban_cell` for the high band and every band so every card's first row carries `_origin_mark(origin)`; group `project` keeps the band chip from `_band_facts` and no per-card mark
module: taskboard/views.py
examples: (TC-6066) lens # acme, group `priority`/`horizon` grouped at 196/194/118/80 → `marked_cards` equal `kanban_modes.<mode>[<width>].marked_cards` (8/8; e.g. priority at 196 is 10) and `all_marked` true

_kanban_cell
req: HLR-5631, LLR-5631.8
in: list[Task] cards; Board board; int wc; str? selected_id; date today; dict marks; dict? tags = None
out: list[tuple[str, str | None]] rows
func: CHANGED: accept the per-card lens mark flag and pass it to `kanban_card` for every card in the band; no flag leaves the shipped cell unchanged
module: taskboard/views.py
examples: (TC-6066) lens # acme group priority/horizon → card rows carry the `▌` board mark at their start (`kanban_modes.priority["196"].sample`)

kanban_card
req: HLR-5631, HLR-5637, HLR-5638, LLR-5631.8, LLR-5637.1, LLR-5638.4
in: Task task; Board board; int wc; bool selected; date today; dict? marks = None; tuple? tag = None
out: tuple[str, str] rows
func: CHANGED: when the per-card mark flag is set and `origin(board, board.project_by_id(task.project_id))` is not None, lay the card out in `wc - 1` cells, prefix `_origin_mark(origin)` to row 1 and a space to row 2 so the mark is one cell in the origin board colour; no flag leaves the shipped card unchanged
module: taskboard/views.py
examples: (TC-6066) lens # acme priority card `Login con SSO` → row starts `▌▊ !! Login con SSO` (`kanban_modes.priority["118"].sample`)

card_cell
req: HLR-5631, HLR-5637, HLR-5638, LLR-5631.8, LLR-5637.1, LLR-5638.4
in: Task task; Board board; int wc; bool selected; str prefix = ""; str prefix_color = "mut"; bool allow_priority = True; date? today = None; dict? marks = None; bool readonly = False; bool badge = False; int title_floor = 0; str? mark = None
out: str card
func: CHANGED: accept an optional `mark` (the origin board's `_origin_mark` or empty); when present and `wc > 1`, lay the card out in `wc - 1` cells and prefix the mark, one cell in the origin board colour; otherwise the shipped card unchanged
module: taskboard/views.py
examples: (TC-6066) lens # acme lanes priority/horizon → each card row starts with the `▌` board mark (`kanban_modes.priority["118-lanes"].sample`)

render_marks
req: HLR-5639, LLR-5639.4
in: Directory directory; int sel; int w; int h; dict? counts = None
out: Text
func: CHANGED: head text `# Milestone classes` → `% Milestone classes` (the opening token in bold accent, the rest ` · every board · marks.json` in dim); the rest of the frame unchanged; moved from incT3 E3-T3-6 (R-E3-3), amends the head text of canon LLR-2606.3
module: taskboard/views.py
examples: (TC-6063) at 196/118/80 → first row equals `marks_head[<width>]` `% Milestone classes  · every board · marks.json` after right-stripping (3/3), no `# Milestone classes`

## Entities

[Data: views.HEX]
desc: palette; gains `lens-chip` = `#0d1117 on #2dd4bf` and `chip-<colour>` = `#0d1117 on board_hex(<colour>)` for every `PROJECT_COLORS` colour (violet included), all without `bold`; callers add `b`/`bold` (`tag_chip_colour` matches the value); `_band_facts` maps an unknown/hostile colour to `chip-violet` so no raw colour string is looked up

[Data: Board.label]
in: tuple[str, str]?
desc: the lens label is the exact tuple `("<word> · <B> boards · <P> projects", "lens")`; `"lens"` is the fixed marker and never a board colour

## Edges

_gantt_frame ──▶ _gantt_group_label
_gantt_group_label ──▶ _origin_mark
_all_label ──▶ _origin_mark
_all_head_row ──▶ _all_label
PresentScreen.action_export ──▶ present_deck_boards
[Data: Board.label] ──▶ board_chip
[Data: Board.label] ──▶ board_chip_text
board_chip ──▶ _board_name
board_chip_text ──▶ _board_name
_band_facts ──▶ _board_name
_kanban_matrix ──▶ _origin_mark
_kanban_lanes ──▶ _origin_mark
_kanban_lanes ──▶ card_cell
_kanban_grouped ──▶ _kanban_cell
_kanban_cell ──▶ kanban_card
kanban_card ──▶ _origin_mark
card_cell ──▶ _origin_mark
[Data: views.HEX] ──▶ board_chip
[Data: views.HEX] ──▶ board_chip_text
[Data: views.HEX] ──▶ _band_facts

## Findings

### Requirement coverage
HLR-5631 → _band_facts, _origin_mark, _kanban_matrix, _kanban_lanes, _kanban_grouped, _kanban_cell, kanban_card, card_cell
HLR-5632 → _origin_mark, _gantt_group_label, _gantt_frame
HLR-5633 → _origin_mark, _all_label, _all_head_row
HLR-5634 → board_chip, board_chip_text
HLR-5635 → _all_label, _all_head_row
HLR-5636 → present_deck_boards, PresentScreen.action_export
HLR-5637 → _band_facts, _gantt_group_label, _all_label, present_deck_boards, _kanban_matrix, _kanban_lanes, _kanban_grouped, _kanban_cell, kanban_card, card_cell
HLR-5638 → board_chip, board_chip_text, _board_name, _origin_mark, _band_facts, _gantt_group_label, _all_label, present_deck_boards, _kanban_matrix, _kanban_lanes, kanban_card, card_cell
HLR-5639 → _all_head_row, PresentScreen.action_export, render_marks
LLR-5631.1 → _band_facts
LLR-5631.2 → _band_facts
LLR-5631.3 → _band_facts
LLR-5631.4 → _band_facts
LLR-5631.5 → _band_facts
LLR-5631.6 → _origin_mark, _kanban_matrix
LLR-5631.7 → _origin_mark, _kanban_lanes
LLR-5631.8 → _origin_mark, _kanban_lanes, _kanban_grouped, _kanban_cell, kanban_card, card_cell
LLR-5632.1 → _origin_mark, _gantt_group_label, _gantt_frame
LLR-5632.2 → _gantt_group_label, _gantt_frame
LLR-5633.1 → _origin_mark, _all_label, _all_head_row
LLR-5633.2 → _all_label, _all_head_row
LLR-5634.1 → board_chip, board_chip_text
LLR-5634.2 → board_chip
LLR-5634.3 → board_chip_text
LLR-5634.4 → board_chip, board_chip_text, present_deck_boards, PresentScreen.action_export
LLR-5635.1 → _all_head_row
LLR-5635.2 → _all_head_row
LLR-5635.3 → _all_label, _all_head_row
LLR-5635.4 → _all_head_row
LLR-5636.1 → present_deck_boards, PresentScreen.action_export
LLR-5636.2 → present_deck_boards, PresentScreen.action_export
LLR-5636.3 → present_deck_boards
LLR-5636.4 → present_deck_boards, PresentScreen.action_export
LLR-5636.5 → present_deck_boards
LLR-5636.6 → present_deck_boards
LLR-5637.1 → _band_facts, _gantt_group_label, _all_label, present_deck_boards, _kanban_matrix, _kanban_lanes, _kanban_grouped, _kanban_cell, kanban_card, card_cell
LLR-5637.2 → board_chip, board_chip_text, _board_name, _band_facts, _gantt_group_label, _all_label, present_deck_boards, PresentScreen.action_export, _kanban_matrix, _kanban_lanes, _kanban_grouped, _kanban_cell, kanban_card, card_cell
LLR-5638.1 → board_chip, board_chip_text, _board_name, _gantt_group_label, _band_facts, present_deck_boards
LLR-5638.2 → _band_facts, _gantt_group_label, _all_label
LLR-5638.3 → _band_facts, board_chip, board_chip_text, _board_name
LLR-5638.4 → _origin_mark, _band_facts, _all_label, _kanban_matrix, _kanban_lanes, kanban_card, card_cell
LLR-5639.1 → _all_head_row
LLR-5639.2 → _all_head_row
LLR-5639.3 → PresentScreen.action_export
LLR-5639.4 → render_marks
