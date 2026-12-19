# Requirements — taskboard — incR3, the postmortem view and the H section (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R3, US-5906, US-5907); pinned
interfaces: `interfaces.md` §R2→R3 and the shared-file table (changes proposed in `e1-notes.md`
as I-R3-1..I-R3-4, never made here). The owner's verdict (binding): `00-e3-rulings.md` «The owner's
verdict on the R3 round» and `evidence/postmortem-round-verdict.json` — variant A «un informe, un
eje», key `r`, the `H` section as shown, an open project shows «numbers to today», the
all-projects `H` report gets a «Closed projects» table, all eight metrics. The approved round:
`prototypes/postmortem/round.html`, `v_pm_a.py`, `v_entry.py`, `sections.py`, `common.py`,
`html_section.py`, shots `shots/v_pm_a/` and `shots/v_entry/` (main checkout, throwaway). Base:
`d6d9681` (`6c7221d` + R0a, R0b and R1 integrated), branch `feat/ux-a-batch9-postmortem`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids (R-E1-B9-1): US-5906..US-5907, HLR-5970..HLR-5988, LLR-5970.1..LLR-5988.2,
>   AT-5970..AT-5988, TC-7400..TC-7489.
> - **Two file groups, a split proposed (e1-notes R-E1-R3-1).** Group **R3a, the view**
>   (HLR-5970..HLR-5983): `taskboard/postmortem_view.py` (new), `app.py`, `keymap.py`,
>   `modals.py` (the `P` list's `r`), README's Keys row. Group **R3b, the H section**
>   (HLR-5984..HLR-5988): `taskboard/report_html.py`, `report_workspace.py`. The section cannot
>   reach the page without `report_workspace.py` (the page's shell law LLR-3102.1, finding F-3
>   below), and the `P` list's `r` cannot be bound without `modals.py`: six source files, over the
>   cap of four, and 109 requirements, over the ~80 bound.
> - Every computed value — widths, axes, rows, chips, labels, cells, key lines, legend lines,
>   palette tiers, table rows, glyph widths — is read from `incR3/examples/examples.json`,
>   produced by `examples/compute_examples.py` (project interpreter, run from the worktree root;
>   it forces a throwaway HOME before importing `taskboard`, freezes TODAY at Friday 2026-12-18
>   and writes only `examples.json`). Each threshold names its key; none is typed by hand.
> - **The engine.** R2's `taskboard/postmortem.py` does not exist yet. The script uses it when it
>   is importable and otherwise runs R2's own mirror (`incR2/examples/compute_examples.py`, in
>   memory, under a non-`__main__` name so it writes nothing) on R2's fixture (`provenance`). The
>   mirror read on 2026-12-19 already carries R-E3-B9-15's fields (`Postmortem.summary`,
>   `StageRow.start_shift`/`so_far`, `RoadblockRow.followups`/`silent`, `SlipRow.scope`/`ref_id`/
>   `values`, `PhaseRow.p90`, `Phases.lead`): `provenance.standin` is empty. No R2 rule is restated
>   here; a difference between this file and R2's corrected requirements is a seam to rule on.
> - The fixture is R2's: the board «Desarrollo» (phases `Backlog`, `Doing`, `Revisión`, `Done`,
>   Mexico's holidays), Portal Acme (completed Fri Dec 11, its life in the action log), App móvil
>   (completed before the log began), Campaña Globex (cancelled), Sitio Initech (open), Hostil.
>   The hostile project at the stored limits (`hostile`) is this script's: a 326-character name
>   with markup and control bytes, 32 stages (`STAGES_MAX`), 1,000 roadblocks (`ENTRIES_MAX`),
>   2,000 tasks.

## 1. Scope

**In (R3a, the view):**
- `r` in the kanban (4) and the gantt (3), with the project focused (`F`) or one of its cards
  selected, opens **the postmortem**: one full screen over the board, compiled once from the open
  board, its history (`history.read(path, every_kind=True)`) and its calendar by R2's
  `compile_postmortem`. Refusals in other views, with no project, on a project with no stages,
  in a lens, and when the compilation raises.
- `r` on a row of `P`'s list opens the same screen over the list; the list's title in two rows
  with `r postmortem`; `✓ r` on each completed project's line.
- The seat row `r Postmortem` (palette-only, live in the kanban and the gantt), its `ctrl+p`
  palette row (English and Spanish search words, accent-blind), its `?` legend row (the Global
  line of the kanban and the gantt, nowhere else) and its README row — the owner's standing rule.
- The frame at 196×62, 194×29 and 80×24, and below 80×24 without error: the pinned head, legend
  and two-row ruler; one scrolled body with every section on the stage gantt's day axis — PLAN VS
  ACTUAL, ROADBLOCKS, BY OWNER, ENTRIES BY KIND, ADDED AFTER THE START (the round's «ADDED AFTER
  THE PLAN», renamed to R2's rule: R-E1-R3-7), DATE SLIPS, PHASE LEAD
  TIMES — and the foot; the clock row, the status line and the key line.
- An open project: «OPEN — numbers to <today>», its active stage running to today.
- The view's keys: `esc`, `tab`/`⇧tab` between the seven sections, `↑↓ j k pgup pgdn` and the
  mouse wheel, `H` (writes the project's workspace report with this section), `o` (opens it while
  its toast is up).
- Every gap R2 reports (its `notes`) shown as a line; a list longer than 50 rows cut with a count.
- Hostile and large data: long names, markup and control characters, 1,000 roadblocks, a
  2,000-task project, the open cost, the repaint cost; the colour budget and the one-cell glyph
  rule; a date change while the view is open.

**In (R3b, the H section):**
- `report_html.extract` carries a `postmortem` part: for a project report, the project's
  postmortem section as inert HTML built from the same compilation; for the all-projects report,
  the «Closed projects» table rows, one per completed or cancelled project of every loaded board.
- The workspace page shows it as `<section id="s-postmortem">` before «The gantt», with its chip
  in the page's `sections` filter; «Download this view» keeps only the kept projects' parts.
- The CLI `--report` gets the same section with no change of its own (it calls `extract`).

**Not in:**
- The metrics, their definitions and every working-day count: R2's (`compile_postmortem`,
  R-E3-B9-14, R-E3-B9-15). R3 counts no working day; it subtracts two of R2's counts only for an
  active stage's chip (LLR-5975.2) and sums R2's rows only where R2 gives no total (none today).
- The deck (`H`'s `c`, the presentation's `x`): unchanged, no section.
- The tray notice «<project> completed — r opens its postmortem» the round proposed: not in the
  verdict, not built.
- Recording anything (R1), the stage gantt, the Plan, the FLOW view.
- A board edited on disk while the view is open: the view shows the compilation of its opening
  (or of the last date change, LLR-5983.3); `esc` and `r` again compile anew.
- A section cursor mark: `tab` scrolls, it paints no mark (as the approved prototype).

**Definitions.**
- *The postmortem*: the screen `PostmortemView` this increment adds. *The compilation*: the value
  `compile_postmortem(board, records, project_id, cal, today)` returns (interfaces.md §R2→R3, R2's
  shape as its corrected requirements pin it, read here by the field names of R2's mirror of
  2026-12-19). *`W`×`H`*: the screen's size in cells.
- *The planned project*: the focused project when the kanban's or the gantt's focus (`F`) is on,
  else the selected card's project — the Plan's rule (LLR-5840.1).
- *Closed*: the compilation's `closed` (status `completed` or `cancelled`, R2). *Open*: not closed.
- *Body width* `bw` = `W − 1` (the body's scrollbar column, `constants.scrollbar`). *Body rows* =
  `H − 7` (`constants.pinned_rows` 4 + `constants.bottom_rows` 3).
- *Tiers* (by `bw`): `bw ≥ 150` → label 26, chip 12, end 7, right at least 40; `100 ≤ bw < 150` →
  24, 11, 7, 0; `bw < 100` → 15, 7, 0, 0. *Gutters*: 4 cells with an end column, 3 without.
- *The axis*: `views.gantt_axis(field, TODAY, lo, hi, lo)`, the shipped fitted axis.
- *Row*: label, a space, chip, a space, field, a space, then (with an end column) end and a space,
  then (with a right column) right, the whole padded or cut to `bw`. The label is cut with `…`
  (`views._stage_cut`), the chip right-aligned (`views.fit(…, "right")`), the right column cut
  with `…` (`views.fit`).
- *Rule*: `── <TITLE><tail> ` + `─` to the width, then ` <key> ` at the right when `bw ≥ 150`;
  cut to `bw − 1` with `…` and a space when the title and tail alone do not fit.
- *Plain line* of a stored string: `views._plain_line` (control bytes removed, tab and newline as
  one space). Every stored string is painted as a plain line in a Rich `Text` piece, never parsed.
- *Days*: `<Ddd Mon D>` = `entries.day_label`, `<Mon D>` = `entries.mon_d`.
- *Tones*: keys of `views.HEX`; `examples.json` `tones` maps every mark to its tone.
- *Messages and labels (exact; plain text):* `copy` in `examples.json` — the refusals
  (`refuse_view`, `refuse_no_project`, `refuse_no_stages`, `refuse_failed`, `lens`), the head
  pieces, the legend pieces, every rule's title, tail and key, the empty lines, the note row, the
  "more" line, the foot, the `P` list's title rows and chip, the report's heading, sub-line, tile
  labels and table heads; the seat row `seat.row`; the key line pairs `constants.key_pairs`.

## 2. Source user stories

- **US-5906 (R3).** As the owner, I open a closed project's postmortem in a view of the app.
  (Verdict: variant A; `r`; an open project too, numbers to today.)
- **US-5907 (R3).** The `H` report carries the same compilation as a section. (Verdict: as shown;
  the all-projects report gets a «Closed projects» table, one row per project.)

## 3. High-level requirements

### HLR-5970 — `r` opens the postmortem from the kanban and the gantt
- **Traceability:** US-5906 · verdict (key `r`, open projects) · round «Dónde se abre» ·
  LLR-5840.1 (the Plan's project rule) · R-E3-B9-13.
- **Statement:** When `r` is pressed in the kanban or the gantt with a planned project that has a
  stage, the system shall open the postmortem of that project from one read of the history and
  one compilation, and refuse with an exact notice in any other view, with no project, on a
  project with no stage, in a lens and when the compilation raises.
- **Validation:** `test` — the pilot on R2's fixture: the screen stack, the notices, a read spy.
- **Numeric pass threshold:** all LLR-5970.n thresholds.
- **Acceptance test(s):** AT-5970.
- **Negative control:** resolve the project by the selected card only: `F` on Portal Acme with no
  card of it selected opens nothing → TC-7400 RED.

### HLR-5971 — `r` on `P`'s list
- **Traceability:** US-5906 · round «La lista P» · shots `v_entry/plist-*`.
- **Statement:** When `r` is pressed on a project row of `P`'s list, the system shall open that
  project's postmortem over the list, with the list's title naming `r postmortem` and each
  completed project's line marked `✓ r`.
- **Validation:** `test` — the pilot: `P`, the highlight, `r`, `esc`; the list's painted rows.
- **Numeric pass threshold:** all LLR-5971.n thresholds.
- **Acceptance test(s):** AT-5971.
- **Negative control:** no `r` binding on the list: `r` does nothing → TC-7408 RED.

### HLR-5972 — the seat row, the palette row, the `?` legend row and the README row
- **Traceability:** US-5906 · the owner's standing rule (COMMISSION.md) · R-OWN-9-1 ·
  R-E3-B9-5 · E3-R0-16 · I-R0-1 · verdict (`r`).
- **Statement:** The system shall declare `r Postmortem` as one palette-only seat row live in the
  kanban and the gantt, so that the `ctrl+p` palette finds it by its English name and its Spanish
  words and runs or refuses it as the key, the `?` legend of those two views lists it after
  `p Plan`, and the README's Keys table documents it.
- **Validation:** `test` — layer 0 on `KEYMAP`, `palette_rows`, `palette_tier`, `global_keys` /
  `global_lines`; the pilot for the palette's run and refusal; the README text.
- **Numeric pass threshold:** all LLR-5972.n thresholds.
- **Acceptance test(s):** AT-5972.
- **Negative control:** declare the row with `views=None`: the agenda's `?` Global line lists
  `r Postmortem`, where `r` only refuses → TC-7417 RED.

### HLR-5973 — the frame at 196×62, 194×29 and 80×24
- **Traceability:** US-5906 · shots `v_pm_a/top-*`, `end-*`, `open-*` · COMMISSION «Review pages
  show real-terminal evidence» · the owner's capture worry (one glyph per cell).
- **Statement:** The system shall draw the postmortem as four pinned rows, one scrolled body and
  three bottom rows, every row exactly the screen's width from 80×24 up, with the column tiers of
  its width, every time-based row on one fitted day axis, and glyphs of one cell each.
- **Validation:** `test` — the painted screen (`render_strips`) at the three sizes; layer 0 for
  the tiers, the axis and the glyph table.
- **Numeric pass threshold:** all LLR-5973.n thresholds.
- **Acceptance test(s):** AT-5973.
- **Negative control:** one tier for every width: at 80×24 the rows overflow → TC-7420 RED.

### HLR-5974 — the head and the legend row
- **Traceability:** US-5906 · verdict (open projects) · shots `v_pm_a/top-*`, `open-196x62`,
  `initech-196x62` · R-E3-B9-14 (the plan as kept).
- **Statement:** The system shall write the head as the project, its closed day or «OPEN —
  numbers to <today>», its tasks and stages and its plan against actual in working days, giving up
  pieces in a fixed order when they do not fit, and the legend row as where the plan comes from
  and the bar key that fits.
- **Validation:** `test` — rows 1–2 of the painted screen for Acme, Initech and App móvil at the
  three sizes and at 60×16.
- **Numeric pass threshold:** all LLR-5974.n thresholds.
- **Acceptance test(s):** AT-5974.
- **Negative control:** write «completed» for every project: Initech's head reads «completed» →
  TC-7427 RED.

### HLR-5975 — PLAN VS ACTUAL
- **Traceability:** US-5904's first metric through US-5906 · verdict metric «plan contra real por
  etapa» · R-E3-B9-14 («over» against the planned size) · shots `v_pm_a/top-*`.
- **Statement:** The system shall draw the project row and one row per stage with its plan as a
  ghost, its actual in the project's hue within its planned size and amber past it, its size chip,
  its end chip and its facts in words.
- **Validation:** `test` — the body rows 0..n of the painted screen; layer 0 on the cell rules.
- **Numeric pass threshold:** all LLR-5975.n thresholds.
- **Acceptance test(s):** AT-5975.
- **Negative control:** paint the whole actual in the hue: Diseño's three `┅` past its size are
  `━` → TC-7434 RED.

### HLR-5976 — ROADBLOCKS and BY OWNER
- **Traceability:** verdict metrics «bloqueos: cuántos y días abiertos», «días sin seguimiento»,
  «bloqueos por dueño» · R-OWN-9-2 (working days) · R-E3-B9-15 (follow-up days, silent spans).
- **Statement:** The system shall draw the roadblocks' rule with their totals, one row per
  roadblock with its life on the axis, and the BY OWNER rule with one bar row per owner.
- **Validation:** `test` — the painted rows under the two rules; layer 0 on the cells.
- **Numeric pass threshold:** all LLR-5976.n thresholds.
- **Acceptance test(s):** AT-5976.
- **Negative control:** draw no silent span: the `┄` of El proveedor's row are `─` → TC-7438 RED.

### HLR-5977 — ENTRIES BY KIND
- **Traceability:** verdict metric «entradas por tipo en el tiempo» · R2 HLR-5936.
- **Statement:** The system shall draw one row per entry kind with its total and, for each ISO
  week, the week's working-day cells at a height of eighths on one scale for every kind.
- **Validation:** `test` — the painted rows under ENTRIES BY KIND.
- **Numeric pass threshold:** all LLR-5977.n thresholds.
- **Acceptance test(s):** AT-5977.
- **Negative control:** scale each kind on its own tallest week: a 1-entry week of a kind whose
  tallest is 1 draws `█` beside another kind's 2 → TC-7442 RED (examples with two heights).

### HLR-5978 — ADDED AFTER THE START
- **Traceability:** verdict metric «tareas imprevistas» · R2 HLR-5937 · E3-R2-8 row 6 (the work
  days dropped).
- **Statement:** The system shall draw the unforeseen tasks' rule with their share and the day
  they are counted after, and one row per task with a `+` on the day it was added.
- **Validation:** `test` — the painted rows under ADDED AFTER THE START.
- **Numeric pass threshold:** all LLR-5978.n thresholds.
- **Acceptance test(s):** AT-5978.
- **Negative control:** omit the cut day from the tail: the tail lacks `after Mon Sep 7` →
  TC-7443 RED.

### HLR-5979 — DATE SLIPS
- **Traceability:** verdict metric «cambios de fecha» · R-E3-B9-14 (any later end or due date,
  cascades included) · R-E3-B9-15 (the chain of values) · R-E1-B9-3 (the project's due).
- **Statement:** The system shall draw the slips' rule with their totals and the project's own
  due, and one row per slipped item with its walk from the first kept value to each later one.
- **Validation:** `test` — the painted rows under DATE SLIPS.
- **Numeric pass threshold:** all LLR-5979.n thresholds.
- **Acceptance test(s):** AT-5979.
- **Negative control:** draw only the first and last values: Maquetar home's middle `◆` (Oct 9)
  is `╌` → TC-7447 RED.

### HLR-5980 — PHASE LEAD TIMES
- **Traceability:** verdict metric «tiempos por fase / lead time» · R-E3-B9-14 (median and p90,
  lead time) · R2 HLR-5939.
- **Statement:** The system shall draw one bar row per phase R2 lists, its median as `━` and its
  p90 as `╌` ending in `┤`, and a lead-time row from the board's second phase to its last.
- **Validation:** `test` — the painted rows under PHASE LEAD TIMES; layer 0 on the bar rule.
- **Numeric pass threshold:** all LLR-5980.n thresholds.
- **Acceptance test(s):** AT-5980.
- **Negative control:** label the lead row `Next → Done` whatever the board: Desarrollo's reads
  `Next` → TC-7450 RED.

### HLR-5981 — gaps, long lists, the foot and stored text
- **Traceability:** R-E3-B9-11 (the "no data" notes in the app) · R-E3-B9-13 · E3-R2-15 ·
  HLR-401 (S1, text never meets a parser) · the brief's hostile data.
- **Statement:** The system shall show every gap note of the compilation as its own line, cut a
  list section at 50 rows with a count of the rest, end the body with the foot naming the sources,
  the calendar and the skipped history lines, and paint every stored string as a plain line cut to
  its column.
- **Validation:** `test` — App móvil (the pre-log project), the hostile project, a skipped count.
- **Numeric pass threshold:** all LLR-5981.n thresholds.
- **Acceptance test(s):** AT-5981.
- **Negative control:** paint every roadblock: the hostile project's body holds 1,000 roadblock
  rows → TC-7452 RED.

### HLR-5982 — the postmortem's keys
- **Traceability:** verdict (tab/⇧tab, `H` writes the report with this section) · shots
  `v_pm_a/slips-*`, `end-*` · LLR-5845.6 (the Plan holds the seat) · PRESENT_KEYS `x`/`o`.
- **Statement:** The system shall close the postmortem on `esc`, move between its seven sections
  on `tab` and `⇧tab`, scroll its body on the arrows, `j`/`k`, `pgup`/`pgdn` and the mouse wheel,
  write the project's workspace report with the section on `H` and open it on `o` while its toast
  is up, and let no other key of the seat act but `q` and `ctrl+p`.
- **Validation:** `test` — the pilot: keys posted as the terminals send them, the scroll offset,
  the screen stack, the written file, the opener patched.
- **Numeric pass threshold:** all LLR-5982.n thresholds.
- **Acceptance test(s):** AT-5982.
- **Negative control:** leave the seat open under the postmortem: `s` sorts the kanban behind it
  → TC-7463 RED.

### HLR-5983 — cost, the date change and colour
- **Traceability:** the brief (render cost, colour budget) · HLR-202 · LLR-5852.1 (the Plan's
  accent roles) · LLR-5842.10 (the Plan follows the date) · E3-R2-11.
- **Statement:** The system shall open the postmortem of a 2,000-task, 50,000-record,
  1,000-roadblock project within 1 s and repaint it on a resize within 150 ms, compile it again
  when the date changes, and paint the accent only on today's marks.
- **Validation:** `test` — `plan_fixture.timed` / `assert_within` on Linux and windows-latest; the
  pilot with a frozen clock; the colour census over the painted spans.
- **Numeric pass threshold:** all LLR-5983.n thresholds.
- **Acceptance test(s):** AT-5983.
- **Negative control:** compile on every repaint: the resize repaint reads the history again →
  TC-7465 RED.

### HLR-5984 — the extraction carries the postmortem
- **Traceability:** US-5907 · verdict («H» as shown; «Closed projects») · LLR-3101.1 (amended,
  F-2) · E3-R2-16.
- **Statement:** The system shall add to every extraction a `postmortem` part: the project's
  section for a project report whose project has a stage, the «Closed projects» rows for an
  all-projects report with a closed project, and `null` otherwise, each built from one read of
  each board's history and one compilation per project.
- **Validation:** `test` — `report_html.extract` on R2's fixture written to a temp board folder
  with its `history.jsonl`; a read spy.
- **Numeric pass threshold:** all LLR-5984.n thresholds.
- **Acceptance test(s):** AT-5984.
- **Negative control:** emit the key only when there is a part: TC-3101's frozen top keys fail on
  a board with no closed project → TC-7469 RED.

### HLR-5985 — the section's HTML
- **Traceability:** US-5907 · `prototypes/postmortem/html_section.py` · `html/h-section.png` ·
  LLR-3106.2 (inline, offline, light and dark) · HLR-401.
- **Statement:** The system shall build the project's section as inert HTML — its heading, its
  six tiles, the plan-against-actual and roadblocks chart on one day scale, the tables of stages,
  roadblocks, slips and added tasks, the owners' bars, the entries per week and the phase bars,
  and R2's gap notes — with every board string escaped inside constant tags.
- **Validation:** `test` — the `html` string parsed by `html.parser`; the hostile payloads.
- **Numeric pass threshold:** all LLR-5985.n thresholds.
- **Acceptance test(s):** AT-5985.
- **Negative control:** insert a roadblock's text unescaped: the hostile `<b>` becomes an element
  → TC-7480 RED.

### HLR-5986 — the «Closed projects» rows
- **Traceability:** US-5907 · verdict question 5 («una fila por proyecto») · R-E3-B9-15 (the
  summary row).
- **Statement:** The system shall build one table row per closed project of every loaded board,
  newest end day first, with its project, board, closed day, plan against actual, delta,
  roadblocks, days without follow-up and dates moved later from the compilation's summary.
- **Validation:** `test` — the rows' cells on R2's fixture (three closed projects).
- **Numeric pass threshold:** all LLR-5986.n thresholds.
- **Acceptance test(s):** AT-5986.
- **Negative control:** take the delta from the stage rows' sum: Acme's reads `+19` → TC-7481
  RED.

### HLR-5987 — the workspace page shows the part
- **Traceability:** US-5907 · LLR-3102.1 (amended, F-3) · AT-3103 (download this view) ·
  `html_section.py` (the chip in `sections`).
- **Statement:** The system shall show the postmortem part as a section before «The gantt» with
  its own chip in the `sections` filter, keep it out of a downloaded view whose projects do not
  include it, and carry no board text outside the data element.
- **Validation:** `test` — headless Chromium (`report_browser`), as the workspace's tests.
- **Numeric pass threshold:** all LLR-5987.n thresholds.
- **Acceptance test(s):** AT-5987.
- **Negative control:** build the section into the shell: «Portal Acme» appears outside the data
  element → TC-7486 RED.

### HLR-5988 — the cost of the `H` report
- **Traceability:** E3-R2-11 · E3-R2-16 (one compilation per closed project, accepted with a
  bound).
- **Statement:** The system shall write a project report with its section within 1 s, and add at
  most 0.25 s per closed project to an all-projects report, on a 50,000-record history.
- **Validation:** `test` — `plan_fixture.timed` / `assert_within`, Linux and windows-latest.
- **Numeric pass threshold:** all LLR-5988.n thresholds.
- **Acceptance test(s):** AT-5988.
- **Negative control:** read the history once per project: 20 closed projects take 20 reads →
  TC-7489 RED.

## 4. Low-level requirements

### 4.1 Opening (HLR-5970)

- **LLR-5970.1 — Event.** When `r` is pressed in the kanban or the gantt with no lens on, while
  the planned project has at least one stage, the system shall push the postmortem for that
  project.
  - Threshold: kanban, `F` until Portal Acme is focused, no card selected → the screen on top is
    the postmortem for `p-acme`; gantt, the card `Maquetar home` (Acme) selected and no focus →
    the same; kanban, Sitio Initech (open) focused → the postmortem for `p-initech`; Campaña
    Globex (cancelled) → `p-globex`; 4/4.
  - *NC:* resolve by the selected card only: the `F` arm opens nothing: RED. (TC-7400)
- **LLR-5970.2 — If `r` is pressed in a view other than the kanban and the gantt, then the system
  shall open nothing and show the notice `copy.refuse_view`, titled `copy.title`.**
  - Threshold: views 1, 2, 5, 6, 7, 8, 9 and 0 each → the notice once (severity warning, markup
    off), the screen stack unchanged; 8/8.
  - *NC:* open from the agenda too: the view-2 arm pushes the postmortem: RED. (TC-7401)
- **LLR-5970.3 — If `r` is pressed in the kanban or the gantt with no project focused and the
  selected card absent or in no project, then the system shall open nothing and show the notice
  `copy.refuse_no_project`.**
  - Threshold: no card selected and no focus; an Inbox card selected; each → the notice once, no
    postmortem; 2/2.
  - *NC:* fall back to the first visible project (`present_project_id`): it opens: RED. (TC-7402)
- **LLR-5970.4 — If `r` is pressed on a planned project with no stage, then the system shall open
  nothing and show the notice `copy.refuse_no_stages` with the project's plain line as `<name>`.**
  - Threshold: a fixture project with its stages removed, named `Portal Globex` → exactly
    `copy_examples.refuse_no_stages_globex`; the hostile name with markup → the notice painted
    literally (`[b]` visible, no `MarkupError`); 2/2.
  - *NC:* open it with empty sections: the postmortem is pushed: RED. (TC-7403)
- **LLR-5970.5 — If `r` is pressed while a lens is on, then the system shall open nothing and
  show `copy.lens`, titled the lens title (the shipped board-wide refusal, LLR-5624.5).**
  - Threshold: the `#` lens on an open-board row and on another board's row → the notice, title
    `# <tag>`, the lens kept, no postmortem; 2/2.
  - *NC:* skip the lens check: the postmortem opens on the lens copy: RED. (TC-7404)
- **LLR-5970.6 — When the postmortem opens, the system shall read the open board's history once
  with `history.read(<board path>, every_kind=True)` and compile the planned project once with
  those records, `models.board_calendar(<board>)` and today, passing the records list even when
  it is empty.**
  - Threshold: a read spy and a compile spy → 1 read and 1 compile per opening; with the history
    file made unreadable (reader → `([], 1)`) → the compile receives `[]` (never `None`,
    R-E3-B9-13) and the foot counts the skipped line (LLR-5981.3); no file is written while the
    view is open (write spy 0); 3/3.
  - *NC:* pass `None` when the reader returns no record: R2 receives `None`: RED. (TC-7405)
- **LLR-5970.7 — If the compilation raises or gives no compilation (R2's `None` for an unknown
  project), then the system shall open nothing and show the notice `copy.refuse_failed` with the
  exception's class name, or `copy.no_compilation`, as `<reason>`.**
  - Threshold: `compile_postmortem` patched to raise `ValueError` → exactly
    `copy_examples.refuse_failed_value`; patched to return `None` → exactly
    `copy_examples.refuse_failed_none`; each titled `copy.title`, severity warning, the screen
    stack unchanged, no exception reaches the app; 2/2.
  - *NC:* let the exception escape: the pilot's app dies: RED. (TC-7406)
- **LLR-5970.8 — Ubiquitous.** The system shall open the postmortem of a project whatever its
  status and its archived flag.
  - Threshold: Acme (completed), Globex (cancelled), Initech (open), Acme archived with `v` on →
    each opens; 4/4.
  - *NC:* refuse an open project: Initech refuses: RED. (TC-7407)

### 4.2 The `P` list (HLR-5971)

- **LLR-5971.1 — Event.** When `r` is pressed on `P`'s list with a project row highlighted whose
  project has a stage, the system shall push that project's postmortem over the list, and `esc`
  on the postmortem shall bring the list back with the same row highlighted.
  - Threshold: `P` from the agenda (2), Portal Acme highlighted, `r` → the stack is main, list,
    postmortem for `p-acme`; `esc` → the list on top, row 0 highlighted; 2/2.
  - *NC:* dismiss the list before pushing: `esc` lands on the board: RED. (TC-7408)
- **LLR-5971.2 — If `r` is pressed on `P`'s list on a project with no stage, then the system shall
  open nothing, keep the list open and show `copy.refuse_no_stages`.**
  - Threshold: a stageless project highlighted → the notice once, the list on top; 1/1.
  - *NC:* close the list with the refusal: the list is gone: RED. (TC-7409)
- **LLR-5971.3 — If `r` is pressed on `P`'s list while it holds no project, then the system shall
  open nothing and show nothing.**
  - Threshold: a board with no project (`No projects yet — …` row) → stack unchanged, 0 notices;
    1/1.
  - *NC:* read the disabled row's id: `AttributeError` reaches the app: RED. (TC-7410)
- **LLR-5971.4 — Ubiquitous.** The system shall title `P`'s list in two rows, `picker.title[0]`
  and `picker.title[1]`, `Projects` and `r postmortem` bold.
  - Threshold: at 196×62 and 80×24 the list's box shows both rows whole (`picker.title_widths`
    42 and 42 cells, inside the box) and `esc close` is visible; 2/2.
  - *NC:* keep the shipped one-row title with `r postmortem` added: `esc close` is cut: RED.
    (TC-7411)
- **LLR-5971.5 — Ubiquitous.** The system shall end the line of each completed project in `P`'s
  list with `copy.picker_chip`, the `✓ r` in tone `done`.
  - Threshold: R2's fixture → the lines equal `picker.lines` (Acme and App móvil marked; Globex,
    cancelled, and Initech not); 5/5.
  - *NC:* mark every project: Initech's line ends `✓ r`: RED. (TC-7412)

### 4.3 The seat, the palette, the legend, the README (HLR-5972)

- **LLR-5972.1 — Ubiquitous.** The system shall declare `seat.row` in `KEYMAP` right after the
  `p` row (`seat.index_in_seat`), no other row on `r`, not priority.
  - Threshold: `KEYMAP` holds exactly one row on `r`, equal to `seat.row`, at
    `seat.index_in_seat`; `seat.free_before` is true (no shipped row on `r`); the app's generated
    `BINDINGS` hold `r` → `postmortem`; with the entry strip (`E`) open, `r` is typed into its
    field and opens nothing; 4/4.
  - *NC:* `priority=True`: the strip's `r` opens the postmortem: RED. (TC-7413)
- **LLR-5972.2 — Ubiquitous.** The system shall list the row in the `ctrl+p` palette as
  `seat.palette_display` with the help `seat.palette_help`, found with the tiers
  `seat.palette_tiers` by its key, its English name and its words, accents and case ignored.
  - Threshold: the palette over the kanban, queries `r`, `post`, `retro`, `metricas`, `MÉTRICAS`,
    `cierre`, `lecciones`, `retrospectiva` → the row is a hit with the listed tier; `plan` → not
    a hit of this row; in the kanban the row is at `seat.palette_kanban_position` of the live
    rows; 10/10.
  - *NC:* drop `words`: `cierre` finds nothing: RED. (TC-7414)
- **LLR-5972.3 — Event.** When the palette's `r  Postmortem` row is chosen in the kanban or the
  gantt, the system shall run the action `r` runs there.
  - Threshold: kanban, Acme focused, `ctrl+p`, `post`, `enter` → the postmortem for `p-acme`;
    kanban, a stageless project focused → `copy.refuse_no_stages`; 2/2.
  - *NC:* bind the palette row to another action: nothing opens: RED. (TC-7415)
- **LLR-5972.4 — If the palette's `r  Postmortem` row is chosen in a view other than the kanban and
  the gantt, then the system shall run nothing and show `seat.palette_refuse_view` (R0a's rule,
  LLR-5903.2).**
  - Threshold: the agenda, the chain map → the notice, titled `Palette`; 2/2.
  - *NC:* run it everywhere: the agenda shows `copy.refuse_view` instead: RED. (TC-7416)
- **LLR-5972.5 — Ubiquitous.** The system shall list `r Postmortem` on the `?` Global line of the
  kanban and the gantt, right after `p Plan`, and on no other view's.
  - Threshold: `?` in the kanban and the gantt at 196×62 (content 103) and 80×24 (content 69) →
    the Global line equals `seat.global_lines.<view>.<width>.after`, its row count
    `after_rows` (equal to `before_rows`: R0a's LLR-1603.2 counts hold); `?` in the agenda, the
    lanes and the focus board → no `r Postmortem`; 7/7.
  - *NC:* `views=None`: the agenda's line lists it: RED. (TC-7417)
- **LLR-5972.6 — Ubiquitous.** The system shall document the key in the README's Keys table as
  `seat.readme_row`, right after the row that starts `seat.readme_after`.
  - Threshold: the README holds the row once, after the `p` row; `tests/test_keymap.py`'s README
    law finds `r` (Postmortem); 2/2.
  - *NC:* no README row: the README law names `r (Postmortem)` as undocumented: RED. (TC-7418)

### 4.4 The frame (HLR-5973)

- **LLR-5973.1 — Ubiquitous.** The system shall draw the postmortem, top to bottom, as the head,
  the legend row, the month row, the day row, the body (`H − 7` rows, scrolled), the clock row,
  the status line and the key line, each painted row exactly `W` cells and each body row `bw`
  cells followed by the scrollbar's column.
  - Threshold: Acme at 196×62, 194×29 and 80×24 → rows 1–4 equal `frames.p-acme.<size>.head`,
    `.legend`, `.ruler[0]`, `.ruler[1]`; the body shows `frames.p-acme.<size>.body_rows` rows
    (55, 22, 17) starting with `.body[0]`; the last three rows are the ribbon, the status line
    and the key line; every row's cell width is `W`; 3/3.
  - *NC:* drop the day row: the body starts on row 4: RED. (TC-7419)
- **LLR-5973.2 — Ubiquitous.** The system shall size the columns by the tiers of the body width:
  the field is the smallest day scale of `views.GANTT_SCALES` whose cells hold the axis span, at
  most the width left after the label, chip, end, gutters and the tier's least right column, and
  at least 10 cells; the right column takes the rest, or nothing when that is under 12 cells.
  - Threshold: `frames.<p>.<size>.cols` for Acme and Initech at the three sizes (e.g. Acme 196×62
    label 26, chip 12, field 101, end 7, right 45; 80×24 15, 7, 51, 0, 0) measured on the painted
    body rows; 6/6.
  - *NC:* subtract 4 gutters with no end column: at 80×24 the field is one cell narrower: RED.
    (TC-7420)
- **LLR-5973.3 — Ubiquitous.** The system shall build the axis over `lo` = the earliest and `hi` =
  the latest of the compilation's end day, start day, planned start and planned end, each stage's
  planned start, planned end, start and closed day, and the values of the stage-end and
  project-due slips, less one day and plus two days.
  - Threshold: `frames.<p>.<size>.axis` (`lo`, `hi`, `start`, `k`, `w`) for Acme, Initech and App
    móvil at the three sizes; Initech's `hi` holds its Diseño stage end moved to Dec 23
    (`2026-12-25`); 9/9.
  - *NC:* leave the slips' values out: Initech's `hi` is `2026-12-20` and the ◆ of Diseño's
    stage end falls off the field: RED. (TC-7421)
- **LLR-5973.4 — Ubiquitous.** The system shall draw the month and day rows as the shipped gantt
  ruler on the axis, with `▽` in `mut` at the end cell of the planned end, `▼` in `bright` at the
  end cell of a closed project's end day, and `today <Ddd Mon D>` right-aligned in the label and
  chip columns less one cell, in the accent.
  - Threshold: `frames.p-acme.<size>.ruler` and `frames.p-initech.<size>.ruler` (Initech: no `▼`)
    at the three sizes; 6/6.
  - *NC:* mark `▼` on an open project: Initech's month row holds `▼`: RED. (TC-7422)
- **LLR-5973.5 — State.** While the postmortem is open, the system shall show the shipped `Ribbon`
  updated by the app's one clock (`_tick`), P0's `StatusRow` and the key line
  `keymap.key_line(constants.key_pairs, W − 2)` as its three bottom rows.
  - Threshold: the key line equals `frames.p-acme.<size>.key_line` at the three sizes (at 80×24
    the words of `H` and `o` dropped, the keys kept); after one `_tick` with the clock a second
    later the clock row shows the new second and the screen runs no interval of its own; 4/4.
  - *NC:* a key line of its own that cuts keys: at 80×24 `o` is missing: RED. (TC-7423)
- **LLR-5973.6 — Ubiquitous.** The system shall draw the postmortem on a screen narrower than 80
  columns or lower than 24 rows with the narrow tier and a field of at least 10 cells, raising
  nothing.
  - Threshold: `frames.p-acme.60x16` and `.40x12` → the head, legend and ruler equal theirs, the
    body shows `body_rows` (9, 5) rows, no exception reaches the app; 2/2.
  - *NC:* take the field as the width less the columns, unclamped: at 40 columns the axis has 0
    cells: RED. (TC-7424)
- **LLR-5973.7 — Ubiquitous.** The system shall draw every glyph of its own (not a stored string)
  as a character of `glyphs`, each of cell width 1 and East Asian Width N, Na or A.
  - Threshold: the characters painted at the three sizes for Acme, Initech and App móvil, minus
    those of stored names and texts, are a subset of `glyphs`; every entry of `glyphs` has
    `cell_len` 1 and `east_asian_width` in N/Na/A; 9/9 frames.
  - *NC:* draw the opened mark as `🚧` (2 cells, W): it is outside `glyphs` and its rows are one
    cell too wide: RED. (TC-7425)

### 4.5 The head and the legend row (HLR-5974)

- **LLR-5974.1 — Ubiquitous.** The system shall write the head of a closed project as the board
  chip, `copy.head_core`, `copy.head_closed` with the status and the end day, `copy.head_extra`
  with R2's task total and the stage count, and, at the right, `copy.right_closed` from the
  summary's planned days, actual days and delta, the percent rounded half to even from
  `100 × delta / planned`.
  - Threshold: `frames.p-acme.196x62.head` and `frames.p-app.196x62.head`; 2/2.
  - *NC:* compute the percent against the actual days: Acme reads `+25%`: RED. (TC-7426)
- **LLR-5974.2 — Ubiquitous.** The system shall write the head of an open project with
  `copy.head_open` (TODAY's `<Ddd Mon D>`) and, at the right, `copy.right_open` from the summary's
  planned days, planned end and actual days.
  - Threshold: `frames.p-initech.196x62.head` (`OPEN — numbers to Fri Dec 18`, `plan 29 wd to
    Dec 11 · 34 wd so far`); 1/1.
  - *NC:* use the end day instead of TODAY: identical today, so the threshold runs with the
    compilation's end set to Dec 17 by a patched engine → `numbers to Thu Dec 17`: RED. (TC-7427)
- **LLR-5974.3 — Ubiquitous.** The system shall drop the head's pieces, while the head does not
  fit the width with three cells to spare, in this order: the tasks-and-stages piece, then the
  long right form for the short one (`copy.right_closed_short` / `copy.right_open_short`), then
  the status piece, then the right part.
  - Threshold: `frames.p-acme.80x24.head` (status kept, short right), `frames.p-acme.60x16.head`
    (status dropped), the hostile project's `hostile.frames.80x24.head` (right dropped); 3/3.
  - *NC:* drop the right part first: at 80×24 `51→68wd +17` is gone: RED. (TC-7428)
- **LLR-5974.4 — If the summary's planned days or actual days are unknown, then the system shall
  write `—` in their place, use the form `plan <p> wd → actual <a> wd` at the right and write no
  delta or percent.**
  - Threshold: Acme's compilation with the summary's `planned_days` and `delta` set to `None` →
    `variants.head_unknown_plan_196x62` (`plan — wd → actual 68 wd`); 1/1.
  - *NC:* format `None` as a number: `TypeError` reaches the app: RED. (TC-7429)
- **LLR-5974.5 — Ubiquitous.** The system shall write the legend row as `copy.legend_lead` and the
  plan's source: `copy.plan_kept` when every stage's plan comes from the history,
  `copy.plan_stored` in bold `soon` when none does, `copy.plan_mixed` otherwise.
  - Threshold: `frames.p-acme.196x62.legend` (kept), `frames.p-app.196x62.legend` (stored); Acme
    with one of five stages from stored values → `variants.legend_mixed_196x62`; 3/3.
  - *NC:* read the first stage only: the mixed case reads `the plan as kept`: RED. (TC-7430)
- **LLR-5974.6 — Ubiquitous.** The system shall end the legend row with `copy.legend_key_full`
  when it fits with three cells to spare, else `copy.legend_key_short`, else nothing.
  - Threshold: `frames.p-acme.<size>.legend` at 196×62 (full), 80×24 (short), 60×16 (none); 3/3.
  - *NC:* always the full key: the 80×24 legend overflows: RED. (TC-7431)

### 4.6 PLAN VS ACTUAL (HLR-5975)

- **LLR-5975.1 — Ubiquitous.** The system shall draw the body's first row as the project row: the
  label ` ▾ <name>` in the project's hue, bold; the chip `<planned>→<actual>wd` (closed) or
  `<actual>/<planned>wd` (open); the planned span as `╌` (`mut`), the actual from the start day to
  the end day as `─` in the hue up to the planned end's cell and `┄` (`soon`) past it, `●` on the
  start and `┤` on the end (closed; `soon` past the plan) or `▶` (open); the end chip (the end
  day's `<Mon D>`, or `open`); the right part `plan end <Mon D> · closed <±d> wd` or
  `plan end <Mon D> · <actual> wd so far`.
  - Threshold: `frames.p-acme.<size>.body[0]` and `frames.p-initech.<size>.body[0]` at the three
    sizes; 6/6.
  - *NC:* draw the open project's end as `┤`: Initech's row has no `▶`: RED. (TC-7432)
- **LLR-5975.2 — Ubiquitous.** The system shall draw a stage's chip as `<planned>→<actual>wd` and
  ` +<d>`, ` -<d>` or ` =`, the actual being R2's actual days, or its days so far for an active
  stage; only the sign part under a 10-cell chip; `<planned>wd` when there is no actual.
  - Threshold: `formats.chips` (over, within, under, narrow_over, planned_only); Initech's Diseño
    (active, 19 planned, 24 so far) → `19→24wd +5` in `frames.p-initech.194x29.body[2]`; 6/6.
  - *NC:* ignore `so_far`: Diseño's chip reads `19wd`: RED. (TC-7433)
- **LLR-5975.3 — Ubiquitous.** The system shall draw a stage's cells as its planned span `╌` with
  `╶` and `╴` at its ends (`mut`), then its actual from its start to its closed day (or the end day
  while active): `┣` on the start, `━` in the hue through the working day its planned size ends,
  `┅` (`soon`) past it, and `┫` on the closed day (`soon` when past the size) or `▶` bold in the
  hue for an active stage.
  - Threshold: `formats.stage_past.cells` (10 planned days from Mon Sep 28, the size ending Fri
    Oct 9 (`formats.stage_past.size_end`), closed Oct 14: `┅` from Oct 10),
    `formats.stage_active.cells`; every stage row of `frames.p-acme.196x62.body[1..5]`; 7/7.
  - *NC:* measure the size in calendar days: the `┅` of `formats.stage_past` start two cells
    earlier: RED. (TC-7434)
- **LLR-5975.4 — Ubiquitous.** The system shall end a stage row with the end chip (`<Mon D>` of the
  closed day, `so far` while active, `—` otherwise) and the right part: `still open` (active) or
  R2's `why` (no actual), `started <n> wd late` (a positive `start_shift`), `▲ <n>` (its
  roadblocks), `<n> slip`/`slips` (its stage-end slips and the task-due slips of its tasks),
  `+<n> added` (its tasks added after the start), joined by ` · `.
  - Threshold: `frames.p-acme.196x62.body[1..5]` right parts; `formats.start_shift_right`
    (`started 8 wd late · ▲ 1 · 1 slip · +1 added`); 6/6.
  - *NC:* count every slip on its first stage: Descubrimiento reads `11 slips`: RED. (TC-7435)

### 4.7 ROADBLOCKS and BY OWNER (HLR-5976)

- **LLR-5976.1 — Ubiquitous.** The system shall draw the ROADBLOCKS rule with `copy.rb_tail` (the
  count, the summed days open and days without follow-up) and `copy.rb_still` when any is still
  open, and `copy.rb_key` at its right.
  - Threshold: `frames.p-acme.196x62.body[anchors.roadblocks]` (`── ROADBLOCKS · 4 · 26 wd open ·
    14 wd without follow-up · 1 still open ──…`) and at 80×24 (no key); 2/2.
  - *NC:* omit the still-open piece: Acme's rule lacks `1 still open`: RED. (TC-7436)
- **LLR-5976.2 — Ubiquitous.** The system shall draw one row per roadblock in R2's order: the label
  ` ▲ <text>`; the chip `<days open>wd`, in `over` when it has silent days; the end chip
  (`<Mon D>` resolved, in `done`; `open` bold `over`); the right part `<owner label> · <stage
  name>` and ` · <n> wd silent` when it has silent days, the owner label `@<handle>` or
  `copy.no_owner_label` (bold `soon`).
  - Threshold: the four rows after Acme's rule at 196×62 (`frames.p-acme.196x62.body`); 4/4.
  - *NC:* print the owner's stored handle bare: `maria` instead of `@maria`: RED. (TC-7437)
- **LLR-5976.3 — Ubiquitous.** The system shall draw a roadblock's cells as `─` (`over`) from its
  opened day to its resolved day (or the end day), `┄` (bold `over`) over each silent span,
  `•` (`ink`) on each follow-up day, `▲` (bold `over`) on the opened day and, on the last cell,
  `✓` (bold `done`) when resolved or `▶` (bold `over`) when not.
  - Threshold: `formats.roadblock` (`cells`, `cell_of`: opened 18, follow-ups 19 and 24, silent
    26–29, resolved 30); Acme's four roadblock rows at 196×62; 5/5.
  - *NC:* paint the follow-ups before the spans: a follow-up inside a span is hidden: RED with an
    input whose follow-up falls in its span. (TC-7438)
- **LLR-5976.4 — Ubiquitous.** The system shall draw the BY OWNER rule with `copy.owners_tail` and
  one row per owner of R2's in its order: the label `   <label>`, the chip `<n> block`/`blocks`
  (the count alone under a 10-cell chip), a bar of `━` for the open days less the silent ones and
  `┄` for the silent ones at `max(1, min(2, field // top))` cells a day, never past the field, on
  an empty ground, and the right part `<d> wd open · <s> wd without follow-up` and ` · <n> open`.
  - Threshold: Acme's three owner rows at 196×62 and 80×24; `formats.owner_bars`
    (`open14_silent3_per2_w40`, `over_field_open90_per1_w40` clipped at 40); 4/4.
  - *NC:* draw the bar on the day lattice: the owner rows hold `┆`: RED. (TC-7439)
- **LLR-5976.5 — If the compilation holds no roadblock, then the system shall draw
  `copy.rb_empty` under the ROADBLOCKS rule and under the BY OWNER rule.**
  - Threshold: Campaña Globex at 196×62 → the line under each rule; 2/2.
  - *NC:* draw nothing: BY OWNER's rule is followed by ENTRIES' blank row: RED. (TC-7440)

### 4.8 ENTRIES BY KIND (HLR-5977)

- **LLR-5977.1 — Ubiquitous.** The system shall draw the ENTRIES BY KIND rule with
  `copy.entries_tail`: the entries' total, the number of ISO weeks R2 lists (`1 week`, `<n>
  weeks`) and the tallest week's count.
  - Threshold: Acme (`15 in 14 weeks`, tallest 1) and Initech (`1 in 1 week`) at 196×62; 2/2.
  - *NC:* always `weeks`: Initech's reads `1 in 1 weeks`: RED. (TC-7441)
- **LLR-5977.2 — Ubiquitous.** The system shall draw one row per kind in R2's order: the label
  `   <copy.kind_label>`, the chip (the kind's total) bold in the kind's tone (`tones.kinds`), the
  cells of each listed week's Monday to Friday at `EIGHTHS[max(1, round(8 × count / tallest))]`
  in that tone, and the right part `<total> <label>` and ` · busiest week <Mon D>` when the total
  is not 0.
  - Threshold: Acme's five kind rows at 196×62 and 80×24; Acme with one roadblock week raised
    to 2 entries → `variants.entries_two_heights` (that week `█`, every 1-entry week `▄`); 3/3.
  - *NC:* scale each kind on its own tallest week: the 1-entry week draws `█`: RED. (TC-7442)

### 4.9 ADDED AFTER THE START (HLR-5978)

- **LLR-5978.1 — Ubiquitous.** The system shall draw the ADDED AFTER THE START rule with
  `copy.added_tail`: the added count, R2's task total, the share rounded half to even, and R2's
  `Unforeseen.start` as `<Ddd Mon D>` (`—` when none).
  - Threshold: Acme (`4 of 12 tasks (33%) · after Mon Sep 7`), App móvil (`1 of 4 tasks (25%) ·
    after Mon Jun 1`); 2/2.
  - *NC:* omit the day: RED. (TC-7443)
- **LLR-5978.2 — Ubiquitous.** The system shall draw one row per added task in R2's order: the
  label ` + <title>` (`copy.deleted` for a task with no title), an empty chip, `+` bold `bright` on
  its added day's cell, the end chip `<Mon D>` of that day, and the right part `<stage name>` (`—`
  with none) and ` · moved in` when R2's source is `moved`.
  - Threshold: Acme's four added rows at 196×62 (Integrar pasarela de pagos: ` · moved in`); 4/4.
  - *NC:* paint `+` in the accent: the colour census finds an accent run off the focus roles:
    RED. (TC-7444)
- **LLR-5978.3 — If the compilation lists no added task, then the system shall draw
  `copy.added_empty` under the rule.**
  - Threshold: Campaña Globex → the line; 1/1.
  - *NC:* draw nothing: RED. (TC-7445)

### 4.10 DATE SLIPS (HLR-5979)

- **LLR-5979.1 — Ubiquitous.** The system shall draw the DATE SLIPS rule with `copy.slips_tail`
  (R2's slip count and its rows' count) and `copy.slips_project` (the project-due row's moves and
  days) when R2 lists one, `copy.slips_nodata` instead when R2 lists no row and gives a note, and
  `copy.slips_key` at its right.
  - Threshold: Acme (`14 dates moved later, 11 items · the project's due 2× (+8 wd)`), App móvil
    (`no data`, then `   ◌ no data before 2026-09-01`); 2/2.
  - *NC:* count the rows as the dates: Acme reads `11 dates moved later`: RED. (TC-7446)
- **LLR-5979.2 — Ubiquitous.** The system shall draw one row per slip in R2's order: the label
  `   <name>` (`copy.deleted` with no title; bold `bright` for the project's due), the chip
  `+<days>wd` bold `soon`, the cells `◇` (`mut`) on the first value, `╌` (`soon`) to the last,
  `◆` (`soon`) on each value between and `◆` bold `soon` on the last, the end chip `<Mon D>` of
  the last value, and the right part `<copy.scope_words> · <n>× · <values as <Mon D> joined by
  →>` cut with `…` to the right column.
  - Threshold: `formats.slip` (`cells`, `cell_of`, `right`); Acme's eleven slip rows at 196×62;
    2/2.
  - *NC:* draw only the first and last values: Maquetar home's `◆` on Oct 9 is `╌`: RED.
    (TC-7447)

### 4.11 PHASE LEAD TIMES (HLR-5980)

- **LLR-5980.1 — Ubiquitous.** The system shall draw the PHASE LEAD TIMES rule with
  `copy.phases_tail` and `copy.phases_key` at its right.
  - Threshold: `frames.p-acme.196x62.body[anchors.phases]`; 1/1.
  - *NC:* no key: RED. (TC-7448)
- **LLR-5980.2 — Ubiquitous.** The system shall draw one row per phase R2 lists: the chip
  `<median>wd` bold `bright` (`—` and an empty field with no median); a bar of `━` (`hd`) for the
  median and `╌` (`mut`) up to the p90, ending `┤`, or `▸` when the p90 passes the field, at
  `max(1, min(4, (field − 2) // top))` cells a day where `top` is the largest p90 of every row but
  the first; and the right part `<n> task`/`tasks` · `p90 <p>` · `max <m>`, ` · <n> still in it`
  when R2 counts open stays, and ` · copy.first_phase_note` on the board's first phase.
  - Threshold: Acme's four phase rows at 196×62; `formats.phase_bars`; 3/3.
  - *NC:* scale on the first phase's p90: Doing's bar is 1 cell a day: RED. (TC-7449)
- **LLR-5980.3 — Ubiquitous.** The system shall draw, after the phase rows, the lead-time row
  labelled `copy.lead_label` with the board's second and last phases when R2's lead counts at
  least one task, its chip and bar as a phase row's and its label and chip bold `bright`.
  - Threshold: Acme → `lead time  Doing → Done`, chip `8wd`; Acme with the lead's count 0 →
    `variants.lead_count_0_rows` (no lead row); 2/2.
  - *NC:* label it `Next → Done`: RED. (TC-7450)

### 4.12 Gaps, long lists, the foot, stored text (HLR-5981)

- **LLR-5981.1 — Ubiquitous.** The system shall draw each of R2's gap notes of a section as
  `copy.note_row` in `soon`, right under that section's rule (the stages' notes under the legend
  row's section, at the body's top).
  - Threshold: App móvil's slips note, Acme's added note (`   ◌ 1 task has no known added day`);
    Acme with a stages note → `variants.stages_note_rows` (the note is body row 0, the project
    row follows); 3/3.
  - *NC:* drop the notes: App móvil's DATE SLIPS shows only `no data`: RED. (TC-7451)
- **LLR-5981.2 — If a section lists more than `constants.row_cap` (50) roadblocks, owners, added
  tasks or slips, then the system shall draw the first 50 and then `copy.more` with the rest's
  count and the section's word.**
  - Threshold: the hostile project → 52 rows under ROADBLOCKS (`hostile.frames.<size>.
    roadblock_rows`), the last `copy_examples.more_roadblocks_950`; its 61 owners → 52 rows under
    BY OWNER (`hostile.frames.<size>.owner_rows`), the last `owner_last`; 2/2.
  - *NC:* paint every row: 1,001 rows: RED. (TC-7452)
- **LLR-5981.3 — Ubiquitous.** The system shall end the body with an empty row and the foot
  `copy.foot` with the board's calendar codes (`models.staged_calendar(board)[0]` joined by `, `),
  and `copy.foot_skipped` with the reader's skipped count plus R2's `skipped_records` when that
  sum is not 0.
  - Threshold: Acme (R2's 2 skipped) → `frames.p-acme.196x62.body[-1]`; with the reader's 3 more
    → `skipped_foot` (`5 history lines skipped`); 2/2.
  - *NC:* show R2's count alone: the second case reads `2 history lines skipped`: RED. (TC-7453)
- **LLR-5981.4 — Ubiquitous.** The system shall paint every stored string (a project, stage, task,
  roadblock text, owner handle, note) as its plain line in a Rich `Text` piece, and every notice
  with markup off.
  - Threshold: the hostile project at the three sizes → `[b]Hostil[/b]`, `[@click=quit]x`,
    `:smile:`, `[red]rojo[/red]` painted literally, no ESC or BEL byte in any strip, no
    `MarkupError`, no action run; the markup census (`tests/test_markup_census.py`) passes with
    no new exemption; 4/4.
  - *NC:* feed the name to `Static.update` as a `str`: `MarkupError`: RED. (TC-7454)
- **LLR-5981.5 — Ubiquitous.** The system shall cut a stored string to its column with `…`: the
  head's name at `constants.head_name` (40) cells, a label at the label column less its lead, a
  right part at the right column.
  - Threshold: `hostile.name_head_cut` in `hostile.frames.196x62.head`; `hostile.frames.<size>.
    first` (the roadblock label `Bloqueo 0 [red]rojo[/r…`); 3/3.
  - *NC:* no cut: the hostile head runs past `W`: RED. (TC-7455)

### 4.13 The keys (HLR-5982)

- **LLR-5982.1 — Event.** When `esc` is pressed on the postmortem, the system shall pop it,
  showing the screen it was pushed over.
  - Threshold: from the kanban → the kanban, the focus and selection unchanged; from `P`'s list →
    the list (LLR-5971.1); 2/2.
  - *NC:* `esc` also leaves the focus (`focus_exit`): the kanban's focus is off: RED. (TC-7456)
- **LLR-5982.2 — Event.** When `tab` (or `⇧tab`) is pressed, the system shall move to the next
  (previous) of the seven sections in `constants.sections`, wrapping around, and scroll the body
  so that the section's first row is its top row, or as far as the body scrolls.
  - Threshold: Acme at 194×29 (`frames.p-acme.194x29`) → `tab` ×4 → the scroll offset is
    `anchors.added` (25) and the body's top row `body[anchors.added]`; `tab` ×5 → the offset is
    `min(anchors.slips, max_scroll)` (31) with the DATE SLIPS rule on screen; from the top
    `⇧tab` on Initech at 194×29 → the offset `max_scroll` (7) with the PHASE LEAD TIMES rule on
    screen; `tab` ×7 → back to offset 0; 4/4.
  - *NC:* six stops with BY OWNER skipped: `tab` ×5 lands on PHASE LEAD TIMES: RED. (TC-7457)
- **LLR-5982.3 — Event.** When `↓`/`j` (`↑`/`k`) is pressed, the system shall scroll the body one
  row down (up), and when `pgdn` (`pgup`) is pressed, by the body's rows less 2, at least 1.
  - Threshold: Acme at 194×29: `j` → offset 1; `k` → 0; `pgdn` → 20; `pgup` → 0; at the end `j`
    keeps `max_scroll`; 5/5.
  - *NC:* scroll a whole page: `pgdn` → 22: RED. (TC-7458)
- **LLR-5982.4 — Event.** When the mouse wheel turns over the body, the system shall scroll the
  body and keep the four pinned rows and the three bottom rows in place.
  - Threshold: one wheel-down over the body at 194×29 → the offset grows by Textual's wheel step
    (read from the widget, not typed), rows 1–4 unchanged; 1/1.
  - *NC:* one static for the whole screen: the head scrolls away: RED. (TC-7459)
- **LLR-5982.5 — Event.** When `H` is pressed on the postmortem, the system shall write the
  project's workspace report — `report_html.extract` over the open board's lane with the project
  key `<board key>:<project id>`, written by `report_html.write_reports(…, ("workspace",), …)`
  into the board's `reports/` folder — through the shipped write toast, and set the app's
  single-use `o` offer for 10 s.
  - Threshold: Acme → one file `workspace-<board slug>-portal-acme-2026-12-18.html` in the
    temp board's `reports/` holding `<section id="s-postmortem">`; the toast names it and says
    `o opens it (10 s)`; `_report_offer` holds its path and the clock + 10; 3/3.
  - *NC:* write the deck too: two files: RED. (TC-7460)
- **LLR-5982.6 — Event.** When `o` is pressed on the postmortem while the app's report offer is
  live, the system shall open that file with the shipped opener and clear the offer; with no live
  offer it shall do nothing.
  - Threshold: `H` then `o` within 10 s (the report clock patched) → the opener called once with
    the path; `o` after 10 s → not called; 2/2.
  - *NC:* leave `o` unbound: the toast's promise opens nothing: RED. (TC-7461)
- **LLR-5982.7 — If writing the report raises `OSError`, then the system shall show the shipped
  notice `Report not (fully) written: <error>` and set no offer.**
  - Threshold: `write_reports` patched to raise `PermissionError` → the notice, `_report_offer`
    None, the postmortem still on top; 1/1.
  - *NC:* set the offer anyway: `o` opens a file that is not there: RED. (TC-7462)
- **LLR-5982.8 — State.** While the postmortem is on the screen stack, the system shall act on no
  action of the seat but `quit` and `command_palette`.
  - Threshold: on the postmortem, `s`, `g`, `F`, `y`, `p`, `r`, `1` → no seat action runs (the
    kanban's sort, group, focus and view unchanged, no tray, no Plan, no second postmortem); `q`
    quits as on the board; `ctrl+p` opens the palette, whose rows other than `q` refuse with
    R0a's `refuse_screen` (`seat.palette_refuse_screen` for this row); 9/9.
  - *NC:* leave the postmortem out of `check_action`'s screen list: `s` sorts: RED. (TC-7463)

### 4.14 Cost, the date change, colour (HLR-5983)

- **LLR-5983.1 — Ubiquitous.** The system shall open the postmortem — the history read, the
  compilation and the first paint — within `perf.open_seconds` (1 s) for a project of 2,000 tasks
  and 1,000 roadblocks on a board whose history holds 50,000 records.
  - Threshold: `plan_fixture.timed` (warm-up, best of 5, GC paused, a `TIMING` line) on Linux and
    windows-latest, the board built by R2's `performance()` recipe plus the hostile project's
    roadblocks; 2/2 platforms.
  - *NC:* paint every roadblock row: over the bound (measured in the RED run): RED. (TC-7464)
- **LLR-5983.2 — Ubiquitous.** The system shall repaint the postmortem on a resize within
  `perf.paint_seconds` (150 ms), with no history read and no compilation.
  - Threshold: the big board, 196×62 → 80×24 → 196×62; read and compile spies at 0 after the
    opening; each repaint within the bound; 2/2.
  - *NC:* compile on every repaint: the compile spy counts 2: RED. (TC-7465)
- **LLR-5983.3 — Event.** When the date changes while the postmortem is open, the system shall
  read the history again, compile with the new date and repaint.
  - Threshold: Initech open, the clock moved to Sat Dec 19 and one `_tick` → the head reads
    `numbers to Sat Dec 19`, one more read and one more compile; 1/1.
  - *NC:* leave the postmortem out of `_tick`'s date loop: the head keeps `Fri Dec 18`: RED.
    (TC-7466)
- **LLR-5983.4 — Ubiquitous.** The system shall paint `HEX["accent"]` on the postmortem only on
  `accent_roles`: the ruler's today label and the shipped ruler and ground's today marks.
  - Threshold: every accent run of the painted screen at the three sizes for Acme and Initech is
    on the ruler's label or the today column; 6/6.
  - *NC:* the approved shot's accent `+` and lead row: an accent run on an ADDED row: RED.
    (TC-7467)
- **LLR-5983.5 — Ubiquitous.** The system shall paint each mark of the postmortem in its tone of
  `tones`.
  - Threshold: the styles of one cell of each mark in `tones` read off the painted spans of Acme at
    196×62 (stage `━` in Acme's hue, `┅` `soon`, `▲` bold `over`, `✓` bold `done`, `◇` `mut`,
    last `◆` bold `soon`, the plan-stored legend bold `soon` on App móvil, the `✓ r` chip
    `done`); 8/8.
  - *NC:* `┅` in the hue: RED. (TC-7468)

### 4.15 The extraction (HLR-5984)

- **LLR-5984.1 — Ubiquitous.** The system shall hold the key `postmortem` in every dictionary
  `report_html.extract` returns, `null` when the scope has no part.
  - Threshold: the shipped report fixture (`tests/report_fixture.py`, no closed project with a
    history) → `postmortem` is `None` and the top keys are TC-3101's plus `postmortem`; 1/1.
  - *NC:* emit the key only with a part: TC-3101's frozen keys miss it: RED. (TC-7469)
- **LLR-5984.2 — Event.** When the extraction's scope is one project with at least one stage, the
  system shall set `postmortem` to `{"kind": "project", "project": <the project key>, "html":
  <the section, HLR-5985>}`.
  - Threshold: R2's fixture written to a temp board with its `history.jsonl`, project
    `dev:p-acme` → the kind, the key and an `html` starting `<section id="s-postmortem">` whose
    `<h2>` text is `html.p-acme.h2`; `dev:p-initech` → `html.p-initech.h2`; 2/2.
  - *NC:* compile against today for a closed project's heading: Acme's heading reads the open
    form: RED. (TC-7470)
- **LLR-5984.3 — If the extraction's scope is one project with no stage, or the Inbox, then the
  system shall set `postmortem` to `null`.**
  - Threshold: a stageless project; the `<board>:inbox` key; 2/2.
  - *NC:* an empty section: `postmortem` is a dict: RED. (TC-7471)
- **LLR-5984.4 — Event.** When the extraction's scope is every project, the system shall set
  `postmortem` to `{"kind": "closed", "rows": [{"project": <key>, "html": <one row>} …]}`, one
  row per completed or cancelled project of every loaded board, archived included, or `null` when
  there is none.
  - Threshold: R2's fixture → three rows, keys `closed_projects[*].project` in that order; a board
    with no closed project → `null`; 2/2.
  - *NC:* skip the archived ones: an archived completed project has no row: RED. (TC-7472)
- **LLR-5984.5 — Ubiquitous.** The system shall read each loaded board's history at most once per
  extraction, with `history.read(<board path>, every_kind=True)`, compile with
  `models.board_calendar(<board>)` and the extraction's `today`, and write no file.
  - Threshold: an all-projects extraction over two boards with three closed projects → 2 reads,
    3 compiles, 0 writes (spies); `today` passed through; 3/3.
  - *NC:* read per project: 3 reads: RED. (TC-7473)
- **LLR-5984.6 — If a project's compilation raises, then the system shall build that project's
  part as one paragraph `copy.refuse_failed` with the exception's class name and go on with the
  others.**
  - Threshold: the engine patched to raise `ValueError` for `p-app` only → its closed row reads
    the paragraph in its first cell, the other two rows whole; a project report → the section
    holds the paragraph; 2/2.
  - *NC:* let it raise: the `H` export fails for every project: RED. (TC-7474)

### 4.16 The section's HTML (HLR-5985)

- **LLR-5985.1 — Ubiquitous.** The system shall open the section with `<h2>` `copy.report_h2_closed`
  (or `copy.report_h2_open`) and the paragraph `copy.report_sub`.
  - Threshold: `html.p-acme.h2`, `html.p-acme.sub`, `html.p-initech.h2`; 3/3.
  - *NC:* the closed form for an open project: RED. (TC-7475)
- **LLR-5985.2 — Ubiquitous.** The system shall draw six tiles, values and labels `html.<p>.tiles`
  in order, from the compilation's summary and sections.
  - Threshold: Acme's six tiles; Initech's; 2/2.
  - *NC:* the lead tile from the first phase's median: `9 wd` for Acme: RED. (TC-7476)
- **LLR-5985.3 — Ubiquitous.** The system shall draw one inline SVG chart with a row per stage —
  the plan as a dashed outline, the actual in the project's colour through its planned size and
  in `--soon` past it — and a row per roadblock (at most 50) with its open line, silent spans,
  follow-up dots and resolved mark, on one day scale from the axis span of LLR-5973.3.
  - Threshold: Acme → 5 stage rows and 4 roadblock rows (`<rect>`/`<line>` counts per row), the
    first stage's actual `<rect>` starting at the x of Sep 7; the hostile project → 50 roadblock
    rows; 3/3.
  - *NC:* every roadblock: 1,000 rows in the SVG: RED. (TC-7477)
- **LLR-5985.4 — Ubiquitous.** The system shall draw the tables of stages (`copy.stage_head`),
  roadblocks (`copy.rb_head`), slips (`copy.slip_head`) and added tasks (`copy.added_head`), every
  row of each, cells `html.<p>.stage_rows`, `rb_rows`, `slip_rows`, `added_rows`, then the owners'
  bars, the entries per week and the phase bars with the lead row.
  - Threshold: Acme's four tables' cells equal the examples; the hostile project's roadblocks
    table has 1,000 rows; 5/5.
  - *NC:* cap the tables at 50: the hostile table has 50 rows: RED. (TC-7478)
- **LLR-5985.5 — Ubiquitous.** The system shall write each of R2's gap notes as
  `<p class="pm-missing">` with the note's text.
  - Threshold: App móvil's section → one `pm-missing` paragraph `no data before 2026-09-01` under
    its slips heading; Acme → `1 task has no known added day`; 2/2.
  - *NC:* drop them: App móvil shows an empty slips table: RED. (TC-7479)
- **LLR-5985.6 — Ubiquitous.** The system shall build the section from constant tags and
  attributes, every board string through `report_html.esc` (its plain line first), colours from
  `views.HEX` by key, and no `<script>`, event attribute, URL or external resource.
  - Threshold: the hostile project's section parsed by `html.parser` → its tag set is a subset of
    the constant set, no `on*` attribute, no `href`/`src`; `<b>`, `[@click=quit]x`, `:smile:`
    appear as text; 4/4.
  - *NC:* a stage name unescaped: a `<b>` element appears: RED. (TC-7480)

### 4.17 The «Closed projects» rows (HLR-5986)

- **LLR-5986.1 — Ubiquitous.** The system shall build each closed project's row as one `<tr>` of
  the cells `closed_projects[*]` — name, board, closed day `<Mon D>`, `<planned> → <actual>`,
  delta, `<roadblocks> · <days open> wd open`, days without follow-up, dates moved later — read
  from the compilation's summary.
  - Threshold: R2's fixture → the three rows' cells equal `closed_projects`; 3/3.
  - *NC:* the delta from the stage rows' sum: Acme's reads `+19`: RED. (TC-7481)
- **LLR-5986.2 — Ubiquitous.** The system shall order the rows by end day, newest first, ties in
  board order then project order.
  - Threshold: Acme (Dec 11), Campaña Globex (Nov 27), App móvil (Sep 7); two projects closed the
    same day on two boards → board order; 2/2.
  - *NC:* project order: App móvil first: RED. (TC-7482)

### 4.18 The workspace page (HLR-5987)

- **LLR-5987.1 — Ubiquitous.** The system shall place `<section id="s-postmortem">` before
  `<section id="s-gantt">` in the workspace page and list `postmortem` first in the `sections`
  filter only when the data's `postmortem` is not `null`.
  - Threshold: a project report of Acme → the section is shown and its chip pressed by default,
    toggled off it hides the section and the hash carries it; the shipped fixture report → no
    chip and the section hidden; 3/3.
  - *NC:* a chip with no part: an empty section toggles: RED. (TC-7483)
- **LLR-5987.2 — Ubiquitous.** The system shall fill the section from the data: a project part's
  `html` as the section's content, a closed part as the constant heading `copy.closed_h2`, a
  table with the constant head `copy.closed_head` and each row's `html`.
  - Threshold: Acme's report → the section's text holds `html.p-acme.h2`; the all-projects report
    of R2's fixture → `Closed projects`, the head, three rows; 2/2.
  - *NC:* the head built from the first row: RED. (TC-7484)
- **LLR-5987.3 — Event.** When «Download this view» is pressed, the system shall keep in the new
  file the postmortem part only when its project is kept and only the closed rows of kept
  projects.
  - Threshold: the all-projects report with the project filter on Acme alone → the saved file's
    data holds one closed row (Acme's), and neither `Campaña Globex` nor `App móvil` in any form
    (AT-3103's `absent`); a project report with its project filtered out → `postmortem` null in
    the saved file; 2/2.
  - *NC:* copy `DATA.postmortem` as it is: the dropped names are in the file: RED. (TC-7485)
- **LLR-5987.4 — Ubiquitous.** The system shall keep the page's shell free of board text: the
  postmortem's HTML travels only in the data element and is set by the page's script, as each
  task's `notes_html` (LLR-3102.1 as amended, F-3).
  - Threshold: `test_the_page_shell_holds_no_board_text` extended with Acme's project report and
    the all-projects report of R2's fixture → `Portal Acme`, `Desarrollo` (stage), `@maria` not in
    the shell; 2/2.
  - *NC:* render the section into `SHELL`: `Portal Acme` is in the shell: RED. (TC-7486)
- **LLR-5987.5 — Ubiquitous.** The system shall render the deck from an extraction with a
  `postmortem` part exactly as from the same extraction without it.
  - Threshold: `report_deck.render(d)` equals `report_deck.render(d without postmortem)` for Acme's
    project extraction; 1/1.
  - *NC:* the deck lists the part's HTML: the bytes differ: RED. (TC-7487)

### 4.19 The cost of `H` (HLR-5988)

- **LLR-5988.1 — Ubiquitous.** The system shall build a project extraction with its section within
  `perf.h_project_seconds` (1 s) for the 2,000-task, 1,000-roadblock project on a 50,000-record
  history.
  - Threshold: `plan_fixture.timed`, Linux and windows-latest; 2/2.
  - *NC:* the SVG with every roadblock: over the bound: RED. (TC-7488)
- **LLR-5988.2 — Ubiquitous.** The system shall add at most `perf.h_closed_seconds_per_project`
  (0.25 s) per closed project to an all-projects extraction on a 50,000-record history.
  - Threshold: 20 closed projects of 100 tasks each on one board with 50,000 records → the
    extraction's time less the same extraction's with the part removed is under 20 × 0.25 s;
    2/2 platforms.
  - *NC:* read the history per project: 20 reads: over the bound and the read spy at 20: RED.
    (TC-7489)

## 5. Acceptance tests (black-box, through keys and the written files)

- **AT-5970** — `r` in the kanban and the gantt on Acme, Initech, Globex; in views 1, 2, 5–9, 0;
  with nothing selected; on a stageless project; in a lens; with the engine raising. Covers
  HLR-5970, LLR-5970.1–.8.
- **AT-5971** — `P`, `r`, `esc` on Acme; `r` on a stageless project; the list's rows and title.
  Covers HLR-5971, LLR-5971.1–.5.
- **AT-5972** — the palette (`ctrl+p`, `post`, `cierre`, `metricas`) in the kanban and the agenda;
  `?` in the kanban, the gantt and the agenda; the README. Covers HLR-5972, LLR-5972.1–.6.
- **AT-5973** — Acme at 196×62, 194×29, 80×24 and 60×16, every painted row against `frames`.
  Covers HLR-5973, LLR-5973.1–.7.
- **AT-5974** — rows 1–2 for Acme, Initech, App móvil. Covers HLR-5974, LLR-5974.1–.6.
- **AT-5975..AT-5980** — each section's rows of Acme, Initech, App móvil and Globex against
  `frames.<p>.<size>.body` from the section's anchor. Cover HLR-5975..HLR-5980 and their LLRs.
- **AT-5981** — the hostile project at the three sizes; App móvil's notes; the skipped count.
  Covers HLR-5981, LLR-5981.1–.5.
- **AT-5982** — the keys on Acme and Initech; `H` and `o` with the opener patched. Covers
  HLR-5982, LLR-5982.1–.8.
- **AT-5983** — the timed open and repaint; the date change; the colour census. Covers HLR-5983,
  LLR-5983.1–.5.
- **AT-5984..AT-5988** — `H` from the app (project scope from the postmortem and from the main
  screen; all scope from the main screen) and `taskboard --report` on R2's fixture board; the
  files opened in headless Chromium. Cover HLR-5984..HLR-5988 and their LLRs.

## 6. Slice of functions to change (verified at file:line on `d6d9681`)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | R3a | `taskboard/postmortem_view.py` (new) | constants `ROW_CAP`, `HEAD_NAME`, `SECTIONS`, `TITLES`, `KIND_LABEL`, `SCOPE_WORDS`, `KEY_PAIRS`, the `copy` texts | new | LLR-5970.2–.7, LLR-5973.5, LLR-5981.2 |
| 2 | R3a | `taskboard/postmortem_view.py` | `Cols`, `cols_for(bw, pm)`, `axis_span(pm)` | new | LLR-5973.2, LLR-5973.3, LLR-5973.6 |
| 3 | R3a | `taskboard/postmortem_view.py` | `head_text`, `legend_text`, `ruler_texts` | new | LLR-5973.4, LLR-5974.1–.6 |
| 4 | R3a | `taskboard/postmortem_view.py` | `row`, `rule_row`, `project_cells`, `stage_cells`, `stage_chip`, `stage_right`, `stage_rows` | new | LLR-5975.1–.4 |
| 5 | R3a | `taskboard/postmortem_view.py` | `roadblock_cells`, `roadblock_rows`, `owner_bar`, `owner_rows` | new | LLR-5976.1–.5 |
| 6 | R3a | `taskboard/postmortem_view.py` | `kind_cells`, `entry_rows`, `added_rows`, `slip_cells`, `slip_rows`, `phase_bar`, `phase_rows` | new | LLR-5977.1–.2, LLR-5978.1–.3, LLR-5979.1–.2, LLR-5980.1–.3 |
| 7 | R3a | `taskboard/postmortem_view.py` | `note_rows`, `more_row`, `foot_row`, `body_rows(pm, …) -> (rows, anchors)` | new | LLR-5981.1–.5 |
| 8 | R3a | `taskboard/postmortem_view.py` | `PostmortemView` (`__init__`, `compose`, `on_mount`, `on_resize`, `on_date_change`, `_compile`, `_paint`, `action_close`, `action_section`, `action_scroll`, `action_page`, `action_report`, `action_open_export`) | new | LLR-5970.6, LLR-5973.1, LLR-5973.5, LLR-5982.1–.7, LLR-5983.1–.3 |
| 9 | R3a | `taskboard/app.py` | `TaskboardApp.action_postmortem` (new), `open_postmortem` (new), `postmortem_report` (new) | new | LLR-5970.1–.5, LLR-5970.7, LLR-5970.8, LLR-5972.3, LLR-5982.5 |
| 10 | R3a | `taskboard/app.py` | `TaskboardApp.check_action` (`app.py:3189`, the screen tuple at `:3229-3232`) | `PostmortemView` holds the seat | LLR-5982.8 |
| 11 | R3a | `taskboard/app.py` | `TaskboardApp._tick` (`app.py:4328`, the date loop at `:4351`) | the postmortem compiles again | LLR-5983.3 |
| 12 | R3a | `taskboard/keymap.py` | `KEYMAP` (the `r` row after `keymap.py:188`) | one row | LLR-5972.1, LLR-5972.2, LLR-5972.5 |
| 13 | R3a | `taskboard/modals.py` | `ProjectPicker` (`modals.py:1982`): `BINDINGS`, `compose`, `_project_line` (`:2019`), `action_postmortem` (new) | `r`, the two-row title, `✓ r` | LLR-5971.1–.5 |
| 14 | R3a | `README.md` | the Keys table (after the `p` row) | one row | LLR-5972.6 |
| 15 | R3b | `taskboard/report_html.py` | `extract` (`report_html.py:99`): the `postmortem` key; new `postmortem_part`, `section_html`, `closed_row_html`, `_chart_svg`, `_weeks_svg`, `_table` | new | LLR-5984.1–.6, LLR-5985.1–.6, LLR-5986.1–.2 |
| 16 | R3b | `taskboard/report_workspace.py` | `SHELL` (`:936`, the section slot), `JS` `SECTIONS` (`:167`), `render()` (`:831`), `reduce` (`:746`), the new `renderPostmortem`; `CSS` (the `pm-` classes) | the part shown and filtered | LLR-5987.1–.4 |
| — | — | `taskboard/views.py` | `gantt_axis` (`:2478`), `gantt_field_text` (`:3356`), `gantt_ruler_texts` (`:3602`), `fit` (`:114`), `_stage_cut` (`:4173`), `_plain_line` (`:4155`), `board_chip_text` (`:745`), `GANTT_SCALES` (`:2400`), `HEX` | reused, unchanged | LLR-5973.2–.4, LLR-5981.4–.5 |
| — | — | `taskboard/keymap.py` | `key_line` (`:248`), `global_keys` (`:350`), `palette_rows` (`:356`), `help_line` (`:430`), `refuse_view` (`:436`) | reused, unchanged | LLR-5972.2–.5, LLR-5973.5 |
| — | — | `taskboard/app.py` | `palette_run` (`:4426`), `_write_report` (`:4517`), `_board_wide_refusal`, `PresentScreen._deck_lane` (`:729`, the lane rule `postmortem_report` follows), `_report_offer` (`:3125`) | reused, unchanged | LLR-5972.3–.4, LLR-5982.5–.7 |
| — | — | `taskboard/history.py`, `models.py`, `entries.py`, R2's `postmortem.py` | `history.read` (`:529`), `models.board_calendar` (`:2705`), `models.staged_calendar` (`:2728`), `entries.day_label` / `mon_d`, `compile_postmortem` | reused, unchanged | LLR-5970.6, LLR-5981.3, LLR-5984.5 |

**Count:** 16 slice units (about 55 names). R3a: 14 units in 4 source files (`postmortem_view.py`
new, `app.py`, `keymap.py`, `modals.py`) and the README. R3b: 2 units in 2 source files
(`report_html.py`, `report_workspace.py`). The commission's four files (`postmortem_view.py`,
`app.py`, `keymap.py`, `report_html.py`) cannot hold the `P` list's `r` (`modals.py`) nor show the
section on the page (`report_workspace.py`): the split R-E1-R3-1 in `e1-notes.md`.

## 7. Windows-first key record

`r` is a plain letter, no shift on the US or the latam layout, delivered as `r` by Windows
Terminal and kitty (kitty keyboard protocol on). The postmortem's other keys are already bound and
delivered elsewhere in the app: `H`, `j`, `k`, `↑`, `↓` (KEYMAP), `tab`, `shift+tab`, `pageup`,
`pagedown`, `escape`, `o` (PRESENT_KEYS, the presentation). Windows Terminal's own palette is
`ctrl+shift+p`, so `ctrl+p` reaches the app (R-E3-B9-5's note). The batch-end Windows pass checks
`r` from the kanban and the gantt and `tab`/`⇧tab` on the postmortem. (`keys.windows_first`.)

## 8. Counts

19 HLR (HLR-5970..HLR-5988), 90 LLR, 19 AT (AT-5970..AT-5988), 90 TC (TC-7400..TC-7489);
109 requirements, over the ~80 bound. Split proposed (R-E1-R3-1): **R3a** 14 HLR + 69 LLR = 83
(HLR-5970..HLR-5983, 4 source files); **R3b** 5 HLR + 21 LLR = 26 (HLR-5984..HLR-5988, 2 source
files). Every LLR has one exact negative control.

## Amended canon requirements (E1 findings, fixed with rulings in `e1-notes.md`)

| canon id | finding | fixed text |
|---|---|---|
| `LLR-3101.1` | F-2: the extraction's top keys are frozen (`set(d) == TOP_KEYS`, TC-3101) | «… people …; marks …; `postmortem` (`null`, or the postmortem part of LLR-5984.2 / .4). It shall read the boards and their history files and never write them.» TC-3101's `TOP_KEYS` gains `postmortem` (a re-baseline named in R-E1-R3-6). |
| `LLR-3102.1` | F-3: «every control carrying board text … built client-side from the data element»; «Section toggles gantt table notes milestones» | «… Section toggles gantt table notes milestones, and postmortem first when the data holds a postmortem part (LLR-5987.1) …». The module's docstring exception «the one exception being each task's server-built `notes_html`» gains «and the postmortem part's server-built `html`» (LLR-5987.4). |
| `LLR-5808.4` (batch 8) | F-4: «KEYMAP has 76 rows» (as re-baselined by R0a) | 77 rows with `r` (LLR-5972.1); `tests/test_tray_keys.py` TC-6646, `tests/test_quick_add.py:1620`, `tests/test_stage_gantt_keys.py:485` re-baselined by one (R-E1-R3-6). |
| `LLR-1603.2` | checked: the Global line's row counts | unchanged: `r Postmortem` keeps 3 rows at content 103 and 4 at 69 in the kanban and the gantt (`seat.global_lines`). |

## Cross-increment seams

- **R2 (`postmortem.py`).** R3 reads, by name (I-R3-1): `Postmortem.project_id`, `name`, `status`,
  `closed`, `end`, `start`, `summary` (`planned_start`, `planned_end`, `planned_days`,
  `actual_days`, `delta`, `roadblocks`, `days_open`, `days_silent`, `slips`, `tasks`,
  `lead_median`), `skipped_records`; `Stages.rows`/`notes`, `StageRow` (`stage_id`, `name`,
  `state`, `planned_start`, `planned_end`, `planned_days`, `planned_from`, `start`, `closed`,
  `start_shift`, `actual_days`, `so_far`, `delta`, `why`); `Roadblocks.rows`/`owners`/`notes`,
  `RoadblockRow` (`entry_id`, `stage_id`, `text`, `owner`, `opened`, `resolved`, `days_open`,
  `days_silent`, `followups`, `silent` of `SilentSpan(start, end, days)`), `OwnerRow` (`owner`,
  `label`, `count`, `open`, `days_open`, `days_silent`); `EntryWeeks` (`kinds`, `weeks` of
  `WeekRow(week, monday, counts)`, `totals`, `notes`); `Unforeseen` (`start`, `total`, `rows` of
  `AddedRow(task_id, title, added, source)`, `notes`); `Slips` (`rows` of `SlipRow(scope, ref_id,
  title, slips, days, values, current)`, `slips`, `days`, `notes`); `Phases` (`rows` of
  `PhaseRow(phase, count, median, p90, max, open)`, `lead` = `LeadRow(count, median, p90, max)`,
  `notes`). Read from R2's mirror of 2026-12-19; R2's corrected `01-requirements.md` wins.
- **R1 (`history.py`).** `history.read(path, every_kind=True)` never raises; R3 passes its
  records list as it is (R-E3-B9-13) and adds its skipped count to R2's in the foot.
- **R0a.** The palette is generated from `KEYMAP`: R3 adds one seat row; the palette's refusal
  texts are R0a's (`refuse_view`, `refuse_screen`).
- **The Plan (batch 8).** The postmortem holds the seat exactly as the Plan does (LLR-5845.6) and
  is not a text screen (`PALETTE_TEXT_SCREENS` unchanged).
