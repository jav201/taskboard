# Requirements — taskboard — incR0b, the 80×24 flaws and the tray's working days (batch 2026-12-18-batch-02)

Split from incR0 at E3 (R-E1-B9-1, R-E3-B9-1, finding E3-R0-1). incR0b holds HLR-5907..HLR-5909
(a stage in one cell, the deadline chip, the help's Legend column) and the new HLR-5960..HLR-5961
(a roadblock's days without follow-up in working days, R-OWN-9-2, R-E3-B9-3). incR0a holds
HLR-5901..HLR-5906 (the palette and the legends). The E1 text is `incR0/01-requirements.md` at
commit `54f3928`; every id moved here keeps its number, and new ids start at HLR-5960 / TC-7060.
The E3 corrections, finding by finding, are in `incR0b/e3-corrections.md`; a requirement an E3
finding changed or added carries its tag, e.g. *(E3-R0-7)*.

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R0, US-5901; batch 8's three 80×24
notes); rulings: `00-e1-rulings.md` (R-OWN-9-2, R-E1-B9-1), `00-e3-rulings.md` (R-E3-B9-1, -3,
-4); pinned interfaces: `interfaces.md`. Base `489c32c` (`taskboard/` identical to `main`
`6c7221d`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5901, US-5960, HLR-5907..HLR-5909, HLR-5960..HLR-5961, LLR-5907.1..LLR-5961.6,
>   AT-5907..AT-5909, AT-5960..AT-5961, TC-7031..TC-7043, TC-7050..TC-7052, TC-7060..TC-7077.
> - Every computed value, row, width and frame row below is read from
>   `incR0b/examples/examples.json`, produced by `incR0b/examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python`; it forces a throwaway HOME before importing
>   `taskboard`, freezes TODAY through `tests/plan_view_fixture.freeze`, stubs the clipboard, and
>   draws with the shipped code: P2's Plan boards, batch 8's five tray boards
>   (`tests/tray_fixture.py`) and batch 7's stage gantt boards (`tests/stage_gantt_fixture.py`)).
>   R0b's rules are mirrored in that script (`r0b_stage_cells`, `r0b_task_cells`,
>   `r0b_plan_widths`, `r0b_help`, `r0b_silent_wd`); the "after" frames are the product's own
>   drawing with the mirror patched in (`patched` recompiles a shipped function with its one
>   changed line, each replacement asserted once). Each threshold names its key.
> - TODAY is Friday 2026-12-18 (`today`, `today_weekday`); the stage gantt cases draw on Monday
>   2026-12-21 (`stage.today`), so a silence spans a weekend and `d` and `wd` differ. Textual 8.2.8
>   (`textual`).
> - The rulings applied are R-E1-R0-6..R-E1-R0-8 (`incR0/e1-notes.md`, accepted by
>   `00-e1-rulings.md`) and the E3 rulings above.

## 1. Scope

**In:**
- **80×24:** a stage whose plan span falls in one cell (the Plan's `Lanzamiento 2`: a lone `┫`)
  and a task under it (a lone `╴`, F-R0-4, folded in by R-E1-B9-1); the Plan's deadline chip
  (`deadli…`); the help's Legend column (cut with `…`).
- **A roadblock's days without follow-up in working days (R-OWN-9-2, R-E3-B9-3):** the notice
  tray's G1 rows (`<N>wd silent`), and the same roadblock's counts on the stage gantt (the LOG
  lane chip, the OPEN ROADBLOCKS row, the THREAD) and in the LOG blocks of views 1/2/3 and the `x`
  deck, so the owner sees one unit everywhere. Counted on the roadblock's own board's calendar,
  arithmetic.
- Hostile input: a garbage or far-past `next` (year 1), an unreadable calendar setting, a long
  milestone class name in the help's Legend.

**Not in:**
- The palette, the seat and the `?` legends: incR0a.
- **Which** roadblocks are without follow-up: unchanged (LLR-5712.2, `entries.py`); only how many
  days they show. The start toast and the `▲ <N> without follow-up` counter keep their numbers.
- A board's counter unit (`settings.calendar.counters`, HLR-5411/HLR-5413): the roadblock counts
  follow the owner's «hábiles» and ignore it; a project's `country` is ignored too, as in R2
  (`incR2/01-requirements.md`, *Calendar*), unlike HLR-5413's `workdays_holidays` counters.
- Other day counts of a roadblock, kept in calendar days and flagged for the conductor
  (`e3-corrections.md`, C-R0b-2): the OPEN ROADBLOCKS row's open age `since <date> · <N>d`
  (LLR-5724.2), the `r:` echo's `open <N> days` (`strip.py:408`, LLR-5716.2, a fifth file) and
  the RETRO facts' `days blocked in total` (LLR-5727.4). The FLOW view stays in calendar days
  (R-E1-B9-6, B9-1).
- The lens (`*`/`#`): the stage gantt and the LOG blocks count on the calendar of the board they
  draw, and the composed `LensBoard` carries the open board's settings, so there another board's
  roadblock counts on the open board's calendar. The tray always counts on the roadblock's own
  board (`notice_lanes` hands each lane its board). Exact per-board calendars in the lens need
  `lens.py`, a fifth file: addendum A-R0b-3.
- A missing or unreadable board: it stays a `BadBoard` row with no count (LLR-5806.3,
  LLR-2202.2); no R0b path reads a board file.
- Any change to `keymap.py`, `app.py`, `entries.py`, `models.py`, `dates.py`, `lens.py`,
  `strip.py`, `report_html.py`, the key bar, a key's action, or the tests (E4 writes R0b's tests
  and the re-baselines of `02-test-cases-R0b.md`).

**Definitions.**
- *Help box* (`modals.HelpModal`): width `min(110, ⌊0.95 × terminal width⌋)`; its *content width*
  `W` is the box width less 7 (border 2, padding 4, the scrollbar's cell 1): 69 at 80 columns, 103
  at 118 and up (`help.*.inner`). The Usage column is 48 cells; the *right column* is `W − 48`.
  A *Legend line* is its swatch's text, two spaces and its meaning; a *fixed Legend line* is one
  with no stored text — every Legend line but a milestone class's `<name> · a milestone class`
  (`views.py:10936`) *(E3-R0-17)*; the *Example line* is the view's example as painted; the
  *meaning* is the dim line under it; the *pinned foot* is the Global line's rows and the hint row
  (`help.*.pinned_foot_rows`), R0a's.
- *Form*: the two cells `┣┫` that draw a stage whose plan span falls in one cell (HLR-5907); a
  task's form is `╶╴` on the same two cells.
- *Owns its row*: one stage is drawn on the row — the stage gantt's stage rows, the Plan's stage
  and task rows (`line_row`) and solo slots (`slot_rows`). The Plan's BOARD rows
  (`board_rows`) draw every stage of a project on one row, so no stage owns it *(E3-R0-7,
  R-E3-B9-4)*.
- *Days without follow-up*: for a roadblock without follow-up (LLR-5712.2: its `next` before
  TODAY and no note since), the working days strictly after its `next` and not after TODAY, on
  the calendar of the board that holds it — `models.board_calendar(<that board>)`; the board's
  weekend and holiday set, read leniently. Counted by the arithmetic seat
  (`models._workdays_between`, LLR-5416.1), never day by day. Written `<N>wd` (HLR-103's `wd`).
  `0wd` is valid (a roadblock due Friday, on Saturday).

## 2. Source user stories

- **US-5901 (R0 — commands I can find).** As the owner, … The three 80×24 flaws are fixed.
  (R0b's part; the palette and the legends are incR0a's.)
- **US-5960 (R-OWN-9-2 — one unit for a roadblock's silence).** As the owner, the notice tray
  counts a roadblock's days without follow-up in working days on its board's calendar, written
  `wd`, as the postmortem and the Plan count, and the stage gantt shows the same roadblock in the
  same unit («Hábiles en ambos»).

## 3. High-level requirements

### HLR-5907 — a stage in one cell *(E3-R0-7, E3-R0-8, R-E3-B9-4)*
- **Traceability:** US-5901 · batch 8's verdict «corrígelo en el lote 9» (a 2-day stage draws a
  lone `┫`) · R-E1-R0-6 (the two-cell form) · R-E1-B9-1 (the task's lone `╴`, F-R0-4) ·
  LLR-5722.2 (the one bar drawing, amended).
- **Statement:** The system shall draw a stage whose plan span falls in one cell of the field as
  the two-cell form `┣┫`, and a task under it as `╶╴` on the same two cells, wherever that stage
  owns its row — the stage gantt, the Plan's stage and task rows and its solo slots — and every
  other span, and every stage of the Plan's BOARD rows, as shipped.
- **Validation:** `test` — layer 0 (`views._stage_cells` on synthetic axes, the BOARD row's
  composition) and pilot (the Plan at 80×24).
- **Numeric pass threshold:** all LLR-5907.n thresholds.
- **Acceptance test(s):** AT-5907.
- **Negative control:** the shipped drawing: at 80×24 `Lanzamiento 2` reads
  `plan_80x24.typed.lanzamiento_before` (a lone `┫`) → TC-7031, AT-5907 RED.

### HLR-5908 — the deadline chip whole under 100 columns
- **Traceability:** US-5901 · batch 8's verdict (`deadli…`) · LLR-5841.2 (the width tiers,
  amended) · R-E1-R0-7.
- **Statement:** The system shall give the Plan's size chip 8 cells under 100 columns, the gantt
  field one cell less, so the deadline row's chip reads `deadline` whole.
- **Validation:** `test` — layer 0 (`plan_view.plan_widths`) and pilot (the Plan at 80×24).
- **Numeric pass threshold:** all LLR-5908.n thresholds.
- **Acceptance test(s):** AT-5908.
- **Negative control:** the shipped tiers: the 80-column chip is 7 cells and reads `deadli…` →
  TC-7037, AT-5908 RED.

### HLR-5909 — the help's Legend column whole at 80×24 *(E3-R0-17)*
- **Traceability:** US-5901 · batch 8's verdict (the help's Legend column cut) · LLR-1104.1 (the
  help's line clip) · R-E1-R0-8.
- **Statement:** The system shall draw the help's Legend and Example above its Usage at the box's
  content width whenever the right column cannot hold its fixed Legend lines or its Example line,
  and wrap the Example's meaning at spaces, so no Legend line, Example line or meaning is cut at
  80×24.
- **Validation:** `test` — pilot (`?` at 80×24, 118×30, 194×29, 196×62) and layer 0.
- **Numeric pass threshold:** all LLR-5909.n thresholds.
- **Acceptance test(s):** AT-5909.
- **Negative control:** the shipped help at 80×24: `help.kanban@80x24.legend_cut` (3 lines end
  in `…`) → TC-7040, AT-5909 RED.

### HLR-5960 — the tray counts a roadblock's silence in working days *(E3-R0-2, E3-R0-3)*
- **Traceability:** US-5960 · R-OWN-9-2 («Hábiles en ambos») · R-E3-B9-3 · R2's count
  (`incR2/01-requirements.md` *Working days from a to b*, LLR-5934.4) · LLR-5810.3, LLR-5810.7
  (amended).
- **Statement:** The system shall show each roadblock without follow-up in the notice tray with
  its days without follow-up, counted in working days on its own board's calendar within 1 ms,
  written `<N>wd silent`.
- **Validation:** `test` — layer 0 (the count, `tray.live_groups`, `tray.panel_lines`, timed) and
  pilot (`y` over the tray boards).
- **Numeric pass threshold:** all LLR-5960.n thresholds.
- **Acceptance test(s):** AT-5960.
- **Negative control:** the shipped tray: `tray.panel_shipped` reads `3d silent` (calendar days)
  → TC-7061, AT-5960 RED.

### HLR-5961 — the stage gantt and the LOG blocks show the same count *(E3-R0-4, R-E3-B9-3)*
- **Traceability:** US-5960 · R-E3-B9-3 («the same roadblock's chips on the stage gantt move to
  `wd` too, so the owner sees one unit everywhere») · E3-R0-4 (a) · LLR-5723.3, HLR-5724,
  LLR-5724.2, LLR-5724.4, LLR-5726.2, LLR-5735.3 (amended).
- **Statement:** The system shall show a roadblock's days without follow-up on the stage gantt
  and in the LOG blocks as the tray counts them, `<N>wd`, whole at every width.
- **Validation:** `test` — layer 0 (`views.stage_gantt`, `views.present_entry_row`,
  `views.present_entries_data`) and pilot (`3` with stages, `↵` on a roadblock).
- **Numeric pass threshold:** all LLR-5961.n thresholds.
- **Acceptance test(s):** AT-5961.
- **Negative control:** the shipped stage gantt: `stage.no_follow_up_before` reads
  `NO FOLLOW-UP · 6d` where the tray reads `4wd` → TC-7069, AT-5961 RED.

## 4. Low-level requirements

### 4.1 A stage in one cell (HLR-5907)

- **LLR-5907.1 — Event.** When a stage's plan start and end fall in one cell inside a field of at
  least 2 cells and the stage owns its row, the system shall draw `┣` in that cell and `┫` in the
  next, in the stage's tone.
  - Threshold: `bar_units.mid` (`........┣┫..........`), `first_cell`, `today_in_cell`; the Plan at
    80×24: `plan_80x24.typed.lanzamiento_after` and `plan_80x24.deadline.lanzamiento_after`
    (`┣┫`); 5/5.
  - *NC:* the shipped drawing → `bar_units.mid.shipped` (`........┫...........`): RED. (TC-7031)
- **LLR-5907.2 — Unwanted.** If that cell is the field's last, then the system shall draw `┣` in
  the cell before it and `┫` in it.
  - Threshold: `bar_units.last_cell` (`..................┣┫`); 1/1.
  - *NC:* always draw into the next cell → the `┫` is lost past the edge: RED. (TC-7032)
- **LLR-5907.3 — Event.** When such a stage closed after its plan end, the system shall draw the
  overrun `┅` in `soon` from the cell after the form's `┫` through the closed day's cell, closing
  `┫` in `soon` there, or the form's `┫` in `soon` when the closed day's cell is not past it.
  - Threshold: `bar_units.overrun_far` (`........┣┫┅┅┫.......`, tones `r0b_tones`),
    `overrun_next` and `overrun_same` (`┣┫`, the `┫` in `soon`); 3/3.
  - *NC:* start the overrun after the stage's own cell → `overrun_far` reads `┣┅┅┅┫`: RED.
    (TC-7033)
- **LLR-5907.4 — Ubiquitous.** The system shall blank the today column on a form only where TODAY
  lies in the stage's own span.
  - Threshold: `bar_units.today_next_cell` (the form's `┫` on the today column stays drawn:
    `.........┣┫.........`); 1/1.
  - *NC:* read the form's cells as the span → the `┫` on the today column is blanked: RED.
    (TC-7034)
- **LLR-5907.5 — Ubiquitous.** The system shall draw every span that is not one cell, and a stage
  in a one-cell field, as shipped.
  - Threshold: `bar_units.sweep` (4,000 seeded spans, 3,891 not one cell, 0 differ),
    `bar_units.one_cell_field` (`┫`), `bar_units.two_cells`; 3/3.
  - *NC:* widen every span by one cell → the sweep differs: RED. (TC-7035)
- **LLR-5907.6 — Ubiquitous.** The system shall draw every stage of the Plan's BOARD rows as
  shipped, the one-cell form off *(E3-R0-7, R-E3-B9-4)*.
  - Threshold: the three composed rows `board_rows.one_cell_then_next`, `.last_cell_after_stage`,
    `.two_one_cell_stages`: `r0b` equal to `shipped`; `bar_units.*.r0b_form_off` equal to
    `shipped`; `bar_units.sweep.form_off_equals_shipped` (109 of the 109 one-cell spans); 3/3.
  - *NC:* the form in every row (E1's rule) → `board_rows.one_cell_then_next.e1_form_everywhere`
    (`...┣━━┫┣┣━━┫........`: the one-cell stage reads as a lone `┣`) and
    `.last_cell_after_stage.e1_form_everywhere` (the stage before loses its `┫`): RED. (TC-7074)
- **LLR-5907.7 — Event.** When a Plan task row's span falls in one cell inside a field of at least
  2 cells, the system shall draw `╶` and `╴` on the two cells its stage's form takes
  *(E3-R0-8)*.
  - Threshold: `bar_units.task_units` (`mid` `........╶╴..........` under `stage_r0b`
    `........┣┫..........`; `last_cell` `..................╶╴`; `first_cell` `╶╴…`; `two_cells`
    as shipped); the Plan at 80×24: `plan_80x24.task.task_after` (`··╶╴······`) under
    `plan_80x24.task.stage_after` (`··┣┫······`); 5/5.
  - *NC:* the shipped task branch → `task_units.mid.shipped` (`........╴...........`) and
    `plan_80x24.task.task_before` (a lone `╴`): RED. (TC-7075)

### 4.2 The deadline chip (HLR-5908)

- **LLR-5908.1 — Ubiquitous.** The system shall size the Plan's columns under 100 columns as
  field 24, chip 8, end 6 and the gantt field the rest after three gutters (at least
  `GANTT_MIN`), and from 100 columns as shipped.
  - Threshold: `plan_80x24.widths_tiers` (9 widths: 80 → `[24, 8, 6, 39]`, 99 → `[24, 8, 6, 58]`,
    100 → `[30, 9, 7, 51]` unchanged); every chip word fits 8 cells (`task`, `deadline`,
    `~260d !`); 10/10.
  - *NC:* the shipped tier → 80 gives chip 7: RED. (TC-7036)
- **LLR-5908.2 — Ubiquitous.** The system shall draw the Plan at 80×24 as
  `plan_80x24.*.frame_after` — the deadline row's chip `deadline` and `Lanzamiento 2`'s `┣┫`.
  - Threshold: `plan_80x24.deadline.deadline_row_after`; the typed and deadline frames row by row
    against `frame_after` (the clock row masked); 3/3.
  - *NC:* the shipped Plan → `deadline_row_before` (`deadli…`): RED. (TC-7037)

### 4.3 The help's Legend column (HLR-5909)

- **LLR-5909.1 — State.** While the help's right column is narrower than its widest fixed Legend
  line or its Example line, the system shall draw the Legend and the Example above the Usage at the
  content width *(E3-R0-17)*.
  - Threshold: `help.*.r0b.stacked`: the kanban, gantt, lanes and chains at 80×24 stacked (right
    21 < the widest fixed Legend or Example line; the chains' by its Example, 46); the kanban and
    the gantt at 196×62, the kanban at 194×29 and the gantt at 118×30 side by side;
    `help_class_case`: a 70-cell milestone class line keeps the gantt at 118×30 side by side
    (`stacked_fixed_rule` false) and clips by LLR-1104.1; 9/9.
  - *NC:* the shipped layout → side by side at 80×24: RED. (TC-7038)
- **LLR-5909.2 — State.** While the help is stacked, the system shall draw, top to bottom, the
  Legend, the Example, the Usage and the Keys band.
  - Threshold: at 80×24 in the kanban the `Legend` heading's row is above the `Example` heading's,
    which is above `Usage`'s, and the Keys band's heading below all three; 1/1.
  - *NC:* keep the DOM order → `Usage` above `Legend`: RED. (TC-7039)
- **LLR-5909.3 — Ubiquitous.** The system shall show each Legend line whole when the width it is
  given holds it, and clip it by LLR-1104.1 otherwise.
  - Threshold: at 80×24 the kanban's, gantt's, lanes' and chains' Legend lines equal
    `help.*@80x24.r0b.legend` (no `…`; shipped `legend_cut` 3, 4, 6 and 0 lines); 4/4.
  - *NC:* clip at the side-by-side right column → `▐  project band, by…`: RED. (TC-7040)
- **LLR-5909.4 — Ubiquitous.** The system shall wrap the Example's meaning at spaces into rows no
  wider than its column.
  - Threshold: `help.kanban@80x24.r0b.meaning_rows` (2 rows at 69), `help.kanban@196x62.r0b.
    meaning_rows` (2 rows at 56), `help.gantt@80x24.r0b.meaning_rows` (1 row); 3/3.
  - *NC:* the shipped `Label` → the 196 meaning ends `· 2 wa`: RED. (TC-7041)
- **LLR-5909.5 — Ubiquitous.** The system shall keep every view's Example line at most 69 cells,
  the content width at 80 columns.
  - Threshold: `help_examples_all` (10 views), `help_examples_widest` 46; 10/10.
  - *NC:* an Example line of 70 cells → it is cut at 80 columns: RED. (TC-7042)
- **LLR-5909.6 — State.** While the right column holds its widest fixed Legend line and its
  Example line, the system shall keep the help side by side as shipped but the meaning's wrap
  *(R-E3-B9-1: TC-7043 compares only R0b's rows)*.
  - Threshold: at 196×62 (kanban, gantt), 194×29 (kanban) and 118×30 (gantt) the frames equal
    the shipped `help.*.frame` outside the meaning's rows, the pinned foot rows masked
    (`help.*.pinned_foot_rows`: R0a changes the Global line); the meaning's rows equal
    `help.*.r0b.meaning_rows`; 4/4.
  - *NC:* always stack → the 196 kanban draws Legend above Usage: RED. (TC-7043)

### 4.4 The tray's working days (HLR-5960)

- **LLR-5960.1 — Ubiquitous.** The system shall count a roadblock's days without follow-up as the
  working days strictly after its `next` and not after TODAY, on `models.board_calendar` of the
  board that holds it.
  - Threshold: `wd.mon_to_fri` 9 (11 calendar days), `wd.thu_to_fri` 1, `wd.fri_to_sat` 0,
    `wd.board_holiday` 8 (the board's own `add` holiday, Wed 2026-12-16), `wd.default_mx_us` 4
    (7 calendar days; MX's Revolution Day, Mon 2026-11-16), each equal to its `per_day_reference`
    (`dates.workdays_between`); 5/5.
  - *NC:* calendar days (`Roadblock.silent_days`, LLR-5712.2) → `mon_to_fri` 11: RED. (TC-7060)
- **LLR-5960.2 — Ubiquitous.** The system shall draw a G1 roadblock row's right end as
  `<N>wd silent` (LLR-5810.3 amended).
  - Threshold: `tray.panel_r0b` (`▲ El proveedor no entrega la API de pagos  3wd silent`, then
    `4wd silent`, `2wd silent`), every other line equal to `tray.panel_shipped`'s;
    `tray.saturday.row` (`▲ Firma pendiente … 0wd silent`); 2/2.
  - *NC:* the shipped `<N>d silent` → `tray.panel_shipped` (`3d silent`): RED. (TC-7061)
- **LLR-5960.3 — Ubiquitous.** The system shall paint G1's rule, `▲` and the whole `<N>wd silent`
  in `over` (LLR-5810.7 amended).
  - Threshold: the pilot's panel at 196×62: the cells of `▲` and of `3wd silent` all
    `#f43f5e`, the row's text `ink`; 2/2.
  - *NC:* paint only the digits in `over` → `wd silent` in `ink`: RED. (TC-7062)
- **LLR-5960.4 — Ubiquitous.** The system shall count a roadblock held by another board on that
  board's own calendar, never the open board's.
  - Threshold: `tray.other_board`: `Operación` with the holiday `2026-12-15` added →
    `Falta acceso VPN a la red de Acme` 3 (was 4) and `Contrato sin firmar` 2 (its span starts
    after the holiday); the open board `Desarrollo`'s row 3, unchanged; 1/1.
  - *NC:* the open board's calendar → `Falta acceso VPN…` 4 (`on_open_board_calendar`): RED.
    (TC-7063)
- **LLR-5960.5 — Unwanted.** If a roadblock's `next` lies far in the past, then the system shall
  count it within 1 ms *(E3-R0-3)*.
  - Threshold: `wd.far_past` (`0001-01-02`, which `models.parse_iso` reads → 528,517 wd, equal to
    its `per_day_reference`), best of 3 under 0.001 s per roadblock on the CI's windows-latest
    and on Linux (the mirror: `wd.far_past.arithmetic_best_of_3_s`); 2/2.
  - *NC:* the per-day `dates.workdays_between` → `wd.far_past.per_day_walk_s` (about 0.5 s): RED.
    (TC-7064)
- **LLR-5960.6 — Ubiquitous.** The system shall keep which roadblocks are without follow-up as
  LLR-5712.2 decides, so G1's rows, the start toast and the `▲ <N> without follow-up` counter keep
  their numbers.
  - Threshold: `tray.g1_count_r0b` equal to `tray.g1_count_shipped` (3); `tray.saturday.in_g1`
    with `tray.saturday.r0b_wd` 0; 2/2.
  - *NC:* count a row without follow-up only while its working days are above 0 → the Saturday
    row leaves G1 and the counter drops: RED. (TC-7065)
- **LLR-5960.7 — Unwanted.** If a board's calendar setting does not read, then the system shall
  count on the default calendar.
  - Threshold: `wd.bad_setting` (`settings.calendar` = `"garbage"`) → 4, equal to
    `wd.default_mx_us` (`wd.bad_setting_equals_default`); 1/1.
  - *NC:* read the setting strictly → the count raises and the board's rows are lost: RED.
    (TC-7066)
- **LLR-5960.8 — Event.** When the open board's calendar is saved from Setup, the system shall
  count the open board's rows on the saved calendar at the next recount (LLR-5806.4).
  - Threshold: the tray boards, `0` Setup adds Wed 2026-12-16 as a holiday and `^s` saves → the
    next `y` shows a row whose span holds that day one working day less (`wd.mon_to_fri` 9 →
    `wd.board_holiday` 8 on the same span); 1/1.
  - *NC:* key the counts by roadblock alone, not by `board.writes` (`_held_stamp`) → the row keeps
    its count: RED. (TC-7067)

### 4.5 The same count on the stage gantt and the LOG blocks (HLR-5961)

- **LLR-5961.1 — Ubiquitous.** The system shall draw a LOG lane's chip for a roadblock without
  follow-up as `<N>wd` in `over` bold (LLR-5723.3 amended).
  - Threshold: `stage.silent_rows_after` at 196×59 and 120×27 end `4wd` (`silent_rows_before`
    `6d`); 2/2.
  - *NC:* calendar days → `6d`: RED. (TC-7068)
- **LLR-5961.2 — Ubiquitous.** The system shall draw an OPEN ROADBLOCKS row's follow-up cell for
  a roadblock without follow-up as ` NO FOLLOW-UP · <N>wd ` (HLR-5724, LLR-5724.2, LLR-5724.4
  amended).
  - Threshold: `stage.no_follow_up_after` at 196×59, 120×27 and 80×21 (`NO FOLLOW-UP · 4wd`,
    `NO FOLLOW-UP · 1wd`); 3/3.
  - *NC:* calendar days → `stage.no_follow_up_before` (`NO FOLLOW-UP · 6d`): RED. (TC-7069)
- **LLR-5961.3 — State.** While an OPEN ROADBLOCKS row is drawn below 100 columns, the system
  shall give its follow-up cell 21 cells, the title the rest (LLR-5724.4 amended).
  - Threshold: `stage.narrow_cell`: ` NO FOLLOW-UP · 5wd `, `12wd` and `99wd` whole in 21 cells,
    `123wd` cut with `…`; the 80×21 rows of `stage.no_follow_up_after` end in their count whole;
    the title 2 cells shorter (`stage.narrow_title_cells`: 22 → 20 with an 8-cell owner, 15 → 13
    with 15); 3/3.
  - *NC:* keep 19 cells → `narrow_cell.5.wd_in_19` (` NO FOLLOW-UP · 5w…`): RED. (TC-7070)
- **LLR-5961.4 — Ubiquitous.** The system shall draw the THREAD's line for a roadblock without
  follow-up as `follow-up was due · nothing written since · <N>wd` (LLR-5726.2 amended).
  - Threshold: `stage.thread_after.196x59` (`… nothing written since · 4wd`); 1/1.
  - *NC:* the shipped words → `stage.thread_before` (`· 6 days`): RED. (TC-7071)
- **LLR-5961.5 — Ubiquitous.** The system shall end a LOG block row and an `x` deck entry row of a
  roadblock without follow-up with `NO FOLLOW-UP · <N>wd`, its token reverse `over` only when the
  clip leaves it whole (LLR-5735.3 amended).
  - Threshold: `stage.log_block_after.196`, `stage.deck_after` (`… · NO FOLLOW-UP · 4wd`); at
    80 columns the clip as shipped (`stage.log_block_after.80`); 3/3.
  - *NC:* calendar days → `stage.log_block_before.196` (`NO FOLLOW-UP · 6d`): RED. (TC-7072)
- **LLR-5961.6 — Ubiquitous.** The system shall count those days as LLR-5960.1 counts them, on
  `models.board_calendar` of the board drawn, once per frame, keeping the roadblock order as
  shipped.
  - Threshold: `stage.r0b_wd` 4 in the four seats of LLR-5961.1, .2, .4, .5 for the same
    roadblock (`stage.calendar_days` 6); `stage.order` as shipped, its silent counts
    `stage.silent_wd_in_order` non-increasing (`order_wd_non_increasing`); 2/2.
  - *NC:* the board's counter unit (`models.counter_days`, HLR-5413: `calendar` on this board) →
    6: RED. (TC-7073)

## 5. Acceptance tests (black-box, through keys)

Every AT pilots the real `TaskboardApp` (TODAY frozen, `Path.home()` faked by
`tests/conftest.py`, clipboard stubbed) and reads every expected value from
`incR0b/examples/examples.json`.

- **AT-5907** — the one-cell stage. The Plan at 80×24 with `pf.scn("typed")` → the `Lanzamiento 2`
  row `plan_80x24.typed.lanzamiento_after`; with the task line → `plan_80x24.task.task_after`;
  the unit axes `bar_units.*`; the BOARD rows `board_rows.*.r0b`. Covers HLR-5907,
  LLR-5907.1–.7.
- **AT-5908** — the chip. The Plan at 80×24 with `pf.scn("deadline")` → the frame
  `plan_80x24.deadline.frame_after` (clock row masked). Covers HLR-5908, LLR-5908.1–.2.
- **AT-5909** — the help. `?` at 80×24 in the kanban, gantt, lanes and chains → stacked, Legend
  first, no line cut; at 196×62, 194×29 and 118×30 side by side, the pinned foot masked. Covers
  HLR-5909, LLR-5909.1–.6.
- **AT-5960** — the tray. Batch 8's tray boards, `y` → G1's rows `tray.panel_r0b` in their tones;
  `Operación`'s holiday → `tray.other_board.r0b_wd`; a Setup holiday on the open board, `^s`, `y`
  → one working day less. Covers HLR-5960, LLR-5960.1–.8.
- **AT-5961** — the stage gantt. Batch 7's stage gantt boards on `stage.today`, `3`, a roadblock
  selected, `↵` → the LOG chip, the OPEN ROADBLOCKS row and the THREAD as `stage.*_after`; views
  1/2 → the LOG block row `stage.log_block_after`. Covers HLR-5961, LLR-5961.1–.6.

## 6. Slice of functions to change (verified at file:line on `489c32c`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/views.py` | `_stage_cells` (`:4294-4327`) | the two-cell form under a `form` flag (default on), the overrun after it, the today rule on the stage's own span | LLR-5907.1–.6 |
| 2 | `taskboard/views.py` | `stage_cells` (`:4329-4336`) | `form: bool = True`, handed to `_stage_cells` | LLR-5907.6 |
| 3 | `taskboard/views.py` | `silent_wd(next_iso, today, cal)` (new) | the working days strictly after `next`, not after TODAY, by `models._workdays_between` | LLR-5960.1, .5, LLR-5961.6 |
| 4 | `taskboard/views.py` | `stage_gantt` (`:5086`), `_log_rows` lane (`:4626-4627`), `_roadblock_row` (`:4745-4750`), `_thread_lines` (`:4910-4912`) | the calendar built once per frame (`models.board_calendar(board)`); `<N>wd`, ` NO FOLLOW-UP · <N>wd `, the 21-cell narrow cell, `· <N>wd` | LLR-5961.1–.4, .6 |
| 5 | `taskboard/views.py` | `_entry_ctx`, `present_entry_tail`, `present_entry_row` (`:8500-8560`) and their callers `present_entries…` (`:8595-8645`) | the context carries the drawn board's calendar (the default calendar when a caller gives none); `NO FOLLOW-UP · <N>wd` | LLR-5961.5 |
| 6 | `taskboard/plan_view.py` | `plan_widths` (`:101-113`) | chip 8 under 100 columns, the gantt one less | LLR-5908.1, .2 |
| 7 | `taskboard/plan_view.py` | `line_row`'s task branch (`:431-439`) | the `╶╴` form | LLR-5907.7 |
| 8 | `taskboard/plan_view.py` | `board_rows` (`:678-679`) | `views.stage_cells(…, form=False)` | LLR-5907.6 |
| 9 | `taskboard/modals.py` | `HelpModal.DEFAULT_CSS`, `compose` (`:4063-4103`), `_fit_keys` (`:4111-4120`) | stacked when the right column cannot hold the widest fixed Legend line or the Example line (Legend, Example, Usage, Keys); the meaning wraps (`width: 1fr`) | LLR-5909.1–.6 |
| 10 | `taskboard/tray.py` | `LiveRow` (`:69-82`), `live_groups` (`:155-180`) | a `silent_wd: int | None = None` field, counted by row 3 on `models.board_calendar(<the lane's board>)` | LLR-5960.1, .4, .6, .7, .8 |
| 11 | `taskboard/tray.py` | `_roadblock_lines` (`:308-311`) | `<N>wd silent` from `silent_wd` | LLR-5960.2, .3 |

**Count:** 11 slice units in **4 source files** (`views.py`, `plan_view.py`, `modals.py`,
`tray.py`), at the cap of 4 (R-E1-B9-1). `modals.py` is shared with incR0a, one owner per
function: R0b owns `HelpModal.DEFAULT_CSS`, `compose` and `_fit_keys`; R0a owns
`HelpModal.action_palette`, the `CommandPalette` class and its import. The conductor merges R0a
first. `tray.py` imports `views` already (`tray.py:27`), so row 3 serves both without a new
import; `views.py` imports `models` already.

Unchanged and reused: `views.legend_entries`, `views.help_example`, `views.fit`,
`views._roadblock_order` (it sorts by the calendar `silent_days`, which orders one board's
roadblocks as their working days do, `stage.order_wd_non_increasing`), `entries.open_roadblocks`,
`models.board_calendar`, `models._workdays_between`, `models.parse_iso`, `modals.global_lines`,
`_HelpLine`, `tray.panel_lines`, `app.notice_lanes`, `app._held_stamp`.

## 7. Counts

5 HLR (HLR-5907..HLR-5909, HLR-5960..HLR-5961), 29 LLR, 5 AT, 39 requirements; TC-7031..TC-7043,
TC-7050..TC-7052 and TC-7060..TC-7077 (`02-test-cases-R0b.md`). 4 source files, 11 slice units.
Every LLR has one exact negative control. Under the ~80 bound.

## Amended canon requirements

| canon id | status | amended text |
|---|---|---|
| `LLR-5841.2` | amended (extended) | The system shall size the Plan's columns by the width tiers: the field, a one-cell gutter, the size chip, a gutter, the gantt field, a gutter and the end chip — field 34, chip 10, end 7 from 150 columns; 30, 9, 7 from 100; 24, 8, 6 below (LLR-5908.1); the gantt field the rest, at least `GANTT_MIN`. |
| `LLR-5722.2` | amended (extended) | While a stage row is drawn, the system shall draw its bar `┣` at its start cell, `━` through its plan-end cell and `┫` at its plan end — a span whose start and end fall in one cell drawn as `┣┫` in that cell and the next, or the cell before and it at the field's last cell, wherever the stage owns its row (LLR-5907.1–.2; the Plan's BOARD rows as shipped, LLR-5907.6) — in `over` while blocked, `reached` when done, and the project's hue otherwise, clipped with `◂` or `▸` at a window edge and crossed by the today rule when TODAY lies in the span — no bar cell for a stage whose start or end is absent or unparsable; the one bar drawing takes a fill — `━` on the stage gantt (unchanged), `╍` for the Plan's estimated size (LLR-5842.1, LLR-5842.9). |
| `LLR-5722.3` | amended (extended) | While a done stage's closed date is after its plan end, the system shall draw after its plan-end `┫` (the form's `┫` for a one-cell span, LLR-5907.3) the overrun run `┅` in `soon` (`#fbbf24`) from the next cell through the closed date's cell and a closing `┫` in `soon` there, clipped to the field with `▸` at the edge if the closed date leaves the window. |
| `LLR-5810.3` | amended (R-OWN-9-2, R-E3-B9-3) | The system shall draw a roadblock row as `▲ <text>` with `<N>wd silent` at the right end (G1; `<N>` its days without follow-up in working days on its own board's calendar, LLR-5960.1) or `◇ <text>` with `follow-up today` (G2), then `  <owner text> · <stage> · <project> · <board>`, and a bad-board row as `<name>: <state>`. |
| `LLR-5810.7` | amended (R-OWN-9-2, R-E3-B9-3) | The system shall paint the cursor row on `#1b2431`, G1's rule and `▲`/`<N>wd silent` in `over`, G2's in `amber`, rows in `ink`, second lines in `mut`, the expanded detail and the empty line in `dim`, the title bold `bright`, and no accent. |
| `LLR-5723.3` | amended (R-E3-B9-3) | While a LOG lane shows an open roadblock, the system shall draw `▲` in `over` at its opening, `━` in `over` through the day before TODAY (or through the missed follow-up date while silent), `•` in `over` at each follow-up, `◇` in `soon` at a next follow-up on TODAY and in `ink` after it, and while silent `┄` in `over` from the missed date through the day before TODAY with `◇` in `over` at the missed date; the lane label reads `▲ <text>` in `over` fitted to the label column and its chip reads `<N>wd` in `over` bold (`N` its days without follow-up in working days, LLR-5960.1, LLR-5961.1) when silent, else `open` in `mut`. |
| `HLR-5724` | amended (R-E3-B9-3) | When the stage gantt is drawn for active projects, the system shall list every open roadblock below the LOG band with its owner or `no owner`, its opening date and age, its follow-up state or `NO FOLLOW-UP · <N>wd` (LLR-5961.2), and its last note, fitted to the width. |
| `LLR-5724.2` | amended (R-E3-B9-3) | While an OPEN ROADBLOCKS row is drawn at 180 columns or more, the system shall draw: space, `▲` in `over`, space, the title fitted to 40 cells in `bright` bold (reverse on the selected row), two spaces, `<stage name> · <project name>` in `mut` fitted to 28 cells, two spaces, the owner text fitted to 8 cells (`@<handle>` in `ink`), two spaces, `since <wmd opened> · <age>d` in `mut` fitted to 24 cells (`age` = `max(0, today - opened)`, calendar days), two spaces, the follow-up cell fitted to 31 cells (silent: ` NO FOLLOW-UP · <N>wd ` bold reverse on `#f43f5e`, `N` its days without follow-up in working days (LLR-5961.2), then ` was <md next>` in `over`; otherwise the follow-up words in their tone), and when more than 4 cells remain after a two-space separator the last note (`last <md date>: <text>` from the roadblock's latest follow-up, else `no follow-up yet`, then `  +` and the comma-separated stakeholder names when it holds stakeholders) fitted to those cells in `mut`, every line padded to the width. |
| `LLR-5724.4` | amended (R-E3-B9-3) | While an OPEN ROADBLOCKS row is drawn below 180 columns, the system shall use the narrow column set — 100–179 columns: title 26 cells (shrunk as needed), where 20, owner 8 (15 when the list has an ownerless roadblock), `since` 22, follow-up 31; below 100 columns: no where column, no last note, `since` 22, follow-up 21 with a silent follow-up reading ` NO FOLLOW-UP · <N>wd ` without its ` was` clause (LLR-5961.3), title taking the cells left — every row padded to exactly the width with no wrap. |
| `LLR-5726.2` | amended (R-E3-B9-3) | While a THREAD is drawn, the system shall draw after its header one line per fact with three leading cells, `<wmd date>` fitted to 11 cells in `mut`, space, glyph, space, words: `▲` in `over` + `opened · owner <owner display>`; `•` in `over` + each follow-up's text in `ink` in follow-up order; then, while silent, `◇` in `over` + `follow-up was due · nothing written since · <N>wd` in `over` (`N` its days without follow-up in working days, LLR-5961.4); else when resolved, `✓` in `done` + the resolution text in `done`; else when a next follow-up exists, `◇` in `ink` + `next follow-up`. |
| `LLR-5735.3` | amended (R-E3-B9-3) | While the LOG block draws an entry, the system shall draw its glyph by kind and state, and for a roadblock entry its owner and follow-up tail — `@<handle>`, or `no owner` when owner is None, then `NO FOLLOW-UP · <N>wd` (`N` its days without follow-up in working days on the drawn board's calendar, LLR-5961.5) when open and without follow-up, else `next <Mon D>` from `Roadblock.next` (an ISO string read through `parse_iso`) when open with a readable next date — with no tail for other kinds. |

Checked and left unchanged: `LLR-5712.2` (`silent_days` stays calendar days and decides who is
silent; the count shown is LLR-5960.1's), `LLR-5806.1–.4` (the canon order is board, project and
stored order, not days; the recount moments), `LLR-5807.1–.3` (the start toast counts
roadblocks), `LLR-5804.4` (the counter counts roadblocks), `LLR-5810.5` (its day labels are
dates, not counts), `LLR-5724.1` (`<S> without follow-up` counts roadblocks), `LLR-1603.1` (the
Keys band stays under the columns, last when stacked, LLR-5909.2), `LLR-1104.1` (the
help's word-boundary clip, applied by LLR-5909.3), `LLR-5842.1`, `LLR-5844.4/.5`, `HLR-5411`,
`HLR-5413` (the counters keep their unit; the roadblock counts do not follow it, §1).
`LLR-5732.2` (`<N>d` in the old notice) is already superseded by LLR-5810.3. No canon requirement
is superseded.

## Cross-increment seams

- **R2** counts a roadblock's days without follow-up on the same calendar by the same rule
  (*Working days from a to b*, `models.board_calendar(board)`), so the tray, the stage gantt and
  the postmortem agree on an open roadblock. R2's reach rule (a day beyond `dates.LIMIT_DAYS`
  reads as no day) differs from R0b's arithmetic count of a far-past `next`: R0b counts it (fast);
  R2 leaves it out. For a `next` within reach both give the same number. Logged for R2's
  corrector (addendum A-R0b-4).
- **R0a** shares `modals.py` (one owner per function, §6) and the help's pinned foot: R0a changes
  the Global line, so TC-7043 masks the pinned foot rows. R0b's tests import no R0a fixture.
- **R1** does not touch R0b's slice.
