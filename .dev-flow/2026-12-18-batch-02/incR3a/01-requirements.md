# Requirements — taskboard — incR3a, the postmortem view (batch 2026-12-18-batch-02)

Commission: `.dev-flow/2026-12-18-batch-02/COMMISSION.md` (R3, US-5906); pinned interfaces:
`interfaces.md` §R2→R3 and the shared-file table (changes proposed in `incR3/e1-notes.md` as
I-R3-1..I-R3-4, never made here). The owner's verdict (binding): `00-e3-rulings.md` «The owner's
verdict on the R3 round» and `evidence/postmortem-round-verdict.json` — variant A «un informe, un
eje», key `r`, an open project shows «numbers to today», all eight metrics. The approved round:
`prototypes/postmortem/round.html`, `v_pm_a.py`, `v_entry.py`, `sections.py`, `common.py`, shots
`shots/v_pm_a/` and `shots/v_entry/` (main checkout, throwaway). Base: `d6d9681` (`6c7221d` + R0a,
R0b and R1 integrated), branch `feat/ux-a-batch9-postmortem`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - **The split (R-E1-B9-7, R-E3-B9-17).** R3 was split at E3. This file is **R3a, the view**:
>   US-5906, HLR-5970..HLR-5983, their LLRs, AT-5970..AT-5983, TC-7400..TC-7468 (TC-7460 moved
>   to R3b) and the E3 additions TC-7490..TC-7492. Files: `taskboard/postmortem_view.py` (new),
>   `app.py`, `keymap.py`, `modals.py` (the `P` list's `r`), README's Keys row. **R3b, the H
>   section** (`incR3b/01-requirements.md`) holds HLR-5984..HLR-5988. The order is **R3a, then
>   R3b**: R3b imports R3a's pure names (Cross-increment seams) and never re-implements them.
> - Every computed value — widths, axes, rows, chips, labels, cells, key lines, legend lines,
>   palette tiers, glyph widths — is read from `incR3a/examples/examples.json`, produced by
>   `examples/compute_examples.py` (project interpreter, run from the worktree root; it forces a
>   throwaway HOME before importing `taskboard`, freezes TODAY at Friday 2026-12-18 and writes
>   only `examples.json`). Each threshold names its key; none is typed by hand.
> - **The engine.** R2's `taskboard/postmortem.py` is integrated in this worktree (`713f033`,
>   after this file's base), with **`StageRow.size_end`** (R-E3-B9-19, LLR-5932.9). Its field
>   names were first read in `taskboard-wt/r2-impl` (`31f5e0f`, read-only) and are those of the
>   integrated file. The script runs it (`provenance.engine` `taskboard.postmortem`; R2's mirror,
>   in memory, only when it is not importable) on R2's fixture; `provenance.standin` is empty.
>   `r2_seam.size_end_check` checks R2's `size_end` against R2's own `delta` (8 stages, 0
>   mismatches). The view never computes a working day.
> - The fixture is R2's: the board «Desarrollo» (phases `Backlog`, `Doing`, `Revisión`, `Done`,
>   Mexico's holidays), Portal Acme (completed Fri Dec 11, its life in the action log, end basis
>   `closed`), App móvil (completed before the log began, end basis `last activity`), Campaña
>   Globex (cancelled), Sitio Initech (open), Hostil. The hostile project at the stored limits
>   (`hostile`) is this script's: a 359-character name with markup, control bytes and an HTML
>   payload, 32 stages (`STAGES_MAX`), 1,000 roadblocks (`ENTRIES_MAX`), 2,002 tasks, HTML and
>   script payloads in its name, a stage, a roadblock, an owner and two task titles whose history
>   R1's writer writes (R-E3-B9-21; R3b's page checks them).

## 1. Scope

**In:**
- `r` in the kanban (4) and the gantt (3), with the project focused (`F`) or one of its cards
  selected, opens **the postmortem**: one full screen over the board, compiled once from the open
  board, its history (`history.read(path, every_kind=True)`) and its calendar by R2's
  `compile_postmortem`. Refusals in other views, with no project, on a project with no stages,
  in a lens, and when the compilation raises.
- `r` on a row of `P`'s list opens the same screen over the list; the list's title in two rows
  with `r postmortem`; `✓ r` on each completed project's line that has a stage.
- The seat row `r Postmortem` (palette-only, live in the kanban and the gantt, and naming the `P`
  list as the other place it works), its `ctrl+p` palette row (English and Spanish search words,
  accent-blind), its `?` legend row (the Global line of the kanban and the gantt, nowhere else) and
  its README row — the owner's standing rule.
- The frame at 196×62, 194×29 and 80×24, and below 80×24 without error: the pinned head, legend
  and two-row ruler; one scrolled body with every section on the stage gantt's day axis — PLAN VS
  ACTUAL, ROADBLOCKS, BY OWNER, ENTRIES BY KIND, ADDED AFTER THE START (R-E1-R3-7, R-E1-B9-9),
  DATE SLIPS, PHASE LEAD TIMES — and the foot; the clock row, the status line and the key line.
- How the end day was found (R2's `end_basis`), an open project with no started stage («not
  started»), and every count R2 leaves unknown (`—`, never `None`).
- An open project: «OPEN — numbers to <today>», its active stage running to today.
- The view's keys, one list for its bindings, its key line and its `?` window: `esc`, `tab`/`⇧tab`
  between the seven sections, `↑↓ j k pgup pgdn` and the mouse wheel, `H` (writes the project's
  workspace report), `o` (opens it while its toast is up), `?` (the postmortem's keys). Nothing
  else acts over it but `q` and `ctrl+p`, from a key or from a palette row (R-E3-B9-20).
- Every gap R2 reports (its `notes`) shown as a line; a list longer than 50 rows cut with a count;
  every count of left-out data named in the foot (E3-R3-10).
- Hostile and large data: long names, markup, control characters and HTML text, 1,000 roadblocks,
  a 2,000-task project, a two-year span, a far slip value, the open cost, the repaint cost; the
  colour budget and the one-cell glyph rule; a date change while the view is open.

**Not in:**
- The `H` report's section and the «Closed projects» table: R3b (`incR3b/`). `H` on the
  postmortem writes the workspace file in R3a; the section reaches that file when R3b lands
  (TC-7460, R3b's integration case).
- The metrics, their definitions and every working-day count: R2's (`compile_postmortem`,
  R-E3-B9-14, R-E3-B9-15). **R3a counts no working day**: where a stage's planned size ends is
  R2's `StageRow.size_end` (R-E3-B9-19), never `dates.add_workdays`. It subtracts two of R2's
  counts only for an active stage's chip (LLR-5975.2). It sums R2's rows only where R2 gives no
  total: the per-stage tallies of the right part (LLR-5975.4). The ROADBLOCKS rule and the ADDED
  tail read R2's `Summary` (E3-R3-9).
- The deck (`H`'s `c`, the presentation's `x`): unchanged.
- The tray notice «<project> completed — r opens its postmortem» the round proposed: not in the
  verdict, not built.
- Recording anything (R1), the stage gantt, the Plan, the FLOW view.
- A board edited on disk while the view is open: the view shows the compilation of its opening
  (or of the last date change, LLR-5983.3); `esc` and `r` again compile anew.
- A section cursor mark: `tab` scrolls, it paints no mark (as the approved prototype).
- A click target (the round showed none); the wheel scrolls.

**Definitions.**
- *The postmortem*: the screen `PostmortemView` this increment adds. *The compilation*: the value
  `compile_postmortem(board, records, project_id, cal, today)` returns (interfaces.md §R2→R3, read
  by the field names of I-R3-1 as amended in the Cross-increment seams). *`W`×`H`*: the screen's
  size in cells.
- *The planned project*: the focused project when the kanban's or the gantt's focus (`F`) is on,
  else the selected card's project — the Plan's rule (LLR-5840.1).
- *Closed*: the compilation's `closed` (status `completed` or `cancelled`, R2). *Open*: not closed.
- *End basis*: R2's `end_basis` — `closed` (the status change is recorded), `last activity` (no
  status change: the last dated activity), `today` (neither, or an open project).
- *Not started*: an open project none of whose stages has a start (every `StageRow.start` is
  None), whatever R2 counts from the project's stored start.
- *Unknown*: a count or day R2 gives as `None`, written `—` (`copy.unknown`).
- *Body width* `bw` = `W − 1` (the body's scrollbar column, `constants.scrollbar`). *Body rows* =
  `H − 7` (`constants.pinned_rows` 4 + `constants.bottom_rows` 3).
- *Tiers* (by `bw`): `bw ≥ 150` → label 26, chip 12, end 7, right at least 40; `100 ≤ bw < 150` →
  24, 11, 7, 0; `bw < 100` → 15, 7, 0, 0. *Gutters*: 4 cells with an end column, 3 without.
- *The axis*: `views.gantt_axis(field, TODAY, lo, hi, lo)`, the shipped fitted axis; *cut* when the
  span needs more than the largest scale holds (LLR-5973.2).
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
- *The postmortem's keys*: `constants.pm_keys` — one tuple (`PM_KEYS`) of rows (binds, show,
  label, does) from which the screen's bindings, the key line pairs (`constants.key_pairs`) and
  the `?` window (`keys_window`) are generated.
- *Messages and labels (exact; plain text):* `copy` in `examples.json` — the refusals
  (`refuse_view`, `refuse_no_project`, `refuse_no_stages`, `refuse_no_stages_list`,
  `refuse_failed`, `lens`), the head pieces, the legend pieces, every rule's title, tail and key,
  the empty lines, the note row, the "more" line, the foot and its counts, the `P` list's title
  rows and chip, the `?` window's title and foot, the palette's own-key text; the seat row
  `seat.row` with `seat.also`.

## 2. Source user stories

- **US-5906 (R3).** As the owner, I open a closed project's postmortem in a view of the app.
  (Verdict: variant A; `r`; an open project too, numbers to today.)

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
- **Traceability:** US-5906 · round «La lista P» · shots `v_entry/plist-*` · E3-R3-13.
- **Statement:** When `r` is pressed on a project row of `P`'s list, the system shall open that
  project's postmortem over the list, with the list's title naming `r postmortem` and each
  completed project's line that has a stage marked `✓ r`.
- **Validation:** `test` — the pilot: `P`, the highlight, `r`, `esc`; the list's painted rows.
- **Numeric pass threshold:** all LLR-5971.n thresholds.
- **Acceptance test(s):** AT-5971.
- **Negative control:** no `r` binding on the list: `r` does nothing → TC-7408 RED.

### HLR-5972 — the seat row, the palette row, the `?` legend row and the README row
- **Traceability:** US-5906 · the owner's standing rule (COMMISSION.md) · R-OWN-9-1 ·
  R-E3-B9-5 · E3-R0-16 · I-R0-1 · verdict (`r`) · E3-R3-6 (the palette's scopes, accurate).
- **Statement:** The system shall declare `r Postmortem` as one palette-only seat row live in the
  kanban and the gantt that also names the `P` list, so that the `ctrl+p` palette finds it by its
  English name and its Spanish words, says where it works and runs or refuses it as the key does
  there, the `?` legend of the kanban and the gantt lists it after `p Plan`, and the README's Keys
  table documents it.
- **Validation:** `test` — layer 0 on `KEYMAP`, `palette_rows`, `palette_tier`, `help_line`,
  `global_keys` / `global_lines`; the pilot for the palette's run and refusal; the README text.
- **Numeric pass threshold:** all LLR-5972.n thresholds.
- **Acceptance test(s):** AT-5972.
- **Negative control:** declare the row with `views=None`: the agenda's `?` Global line lists
  `r Postmortem`, where `r` only refuses → TC-7417 RED.

### HLR-5973 — the frame at 196×62, 194×29 and 80×24
- **Traceability:** US-5906 · shots `v_pm_a/top-*`, `end-*`, `open-*` · COMMISSION «Review pages
  show real-terminal evidence» · the owner's capture worry (one glyph per cell) · E3-R3-6 (the
  key line's words) · E3-R3-12 (the axis).
- **Statement:** The system shall draw the postmortem as four pinned rows, one scrolled body and
  three bottom rows, every row exactly the screen's width from 80×24 up, with the column tiers of
  its width, every time-based row on one fitted day axis that ends on the span's last day when the
  span does not fit, and glyphs of one cell each.
- **Validation:** `test` — the painted screen (`render_strips`) at the three sizes; layer 0 for
  the tiers, the axis and the glyph table.
- **Numeric pass threshold:** all LLR-5973.n thresholds.
- **Acceptance test(s):** AT-5973.
- **Negative control:** one tier for every width: at 80×24 the rows overflow → TC-7420 RED.

### HLR-5974 — the head and the legend row
- **Traceability:** US-5906 · verdict (open projects) · shots `v_pm_a/top-*`, `open-196x62`,
  `initech-196x62` · R-E3-B9-14 (the plan as kept) · E3-R3-3 (`end_basis`) · E3-R3-4 and
  E3-R3-17 (unknown counts, not started).
- **Statement:** The system shall write the head as the project, how its end day was found or
  «OPEN — numbers to <today>», its tasks and stages and its plan against actual in working days,
  giving up pieces in a fixed order when they do not fit and writing `—` for what R2 leaves
  unknown, and the legend row as where the plan comes from and the bar key that fits.
- **Validation:** `test` — rows 1–2 of the painted screen for Acme, Initech and App móvil at the
  three sizes and at 60×16; the variants of `variants`.
- **Numeric pass threshold:** all LLR-5974.n thresholds.
- **Acceptance test(s):** AT-5974.
- **Negative control:** write «completed» for every project: Initech's head reads «completed» →
  TC-7427 RED.

### HLR-5975 — PLAN VS ACTUAL
- **Traceability:** US-5904's first metric through US-5906 · verdict metric «plan contra real por
  etapa» · R-E3-B9-14 («over» against the planned size) · R-E3-B9-19 (`size_end`) · E3-R3-11 ·
  shots `v_pm_a/top-*`.
- **Statement:** The system shall draw the project row and one row per stage with its plan as a
  ghost, its actual in the project's hue through R2's size end and amber past it, its size chip,
  its end chip and its facts in words.
- **Validation:** `test` — the body rows 0..n of the painted screen; layer 0 on the cell rules.
- **Numeric pass threshold:** all LLR-5975.n thresholds.
- **Acceptance test(s):** AT-5975.
- **Negative control:** paint the whole actual in the hue: Diseño's `┅` past its size are `━` →
  TC-7434 RED.

### HLR-5976 — ROADBLOCKS and BY OWNER
- **Traceability:** verdict metrics «bloqueos: cuántos y días abiertos», «días sin seguimiento»,
  «bloqueos por dueño» · R-OWN-9-2 (working days) · R-E3-B9-15 (follow-up days, silent spans) ·
  E3-R3-9 (the totals are R2's).
- **Statement:** The system shall draw the roadblocks' rule with R2's totals, one row per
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
  days dropped) · R-E1-B9-9 · E3-R3-9.
- **Statement:** The system shall draw the unforeseen tasks' rule with R2's count and share and the
  day they are counted after, and one row per task with a `+` on the day it was added.
- **Validation:** `test` — the painted rows under ADDED AFTER THE START.
- **Numeric pass threshold:** all LLR-5978.n thresholds.
- **Acceptance test(s):** AT-5978.
- **Negative control:** omit the cut day from the tail: the tail lacks `after Mon Sep 7` →
  TC-7443 RED.

### HLR-5979 — DATE SLIPS
- **Traceability:** verdict metric «cambios de fecha» · R-E3-B9-14 (any later end or due date,
  cascades included) · R-E3-B9-15 (the chain of values) · R-E1-B9-3 (the project's due) ·
  E3-R3-12 (far values) · E3-R3-13 (`(removed stage)`).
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
  E3-R3-10 (each left-out count named) · HLR-401 (S1, text never meets a parser) · the brief's
  hostile data · R-E3-B9-21.
- **Statement:** The system shall show every gap note of the compilation as its own line, cut a
  list section at 50 rows with a count of the rest, end the body with the foot naming the sources,
  the calendar and each count of data left out, and paint every stored string as a plain line cut
  to its column.
- **Validation:** `test` — App móvil (the pre-log project), the hostile project, the skipped
  counts.
- **Numeric pass threshold:** all LLR-5981.n thresholds.
- **Acceptance test(s):** AT-5981.
- **Negative control:** paint every roadblock: the hostile project's body holds 1,000 roadblock
  rows → TC-7452 RED.

### HLR-5982 — the postmortem's keys
- **Traceability:** verdict (tab/⇧tab, `H` writes the report with this section) · shots
  `v_pm_a/slips-*`, `end-*` · LLR-5845.6 (the Plan holds the seat) · PRESENT_KEYS `x`/`o`/`?` ·
  R-E3-B9-20 · E3-R3-6 (the owner's standing rule on legends).
- **Statement:** The system shall close the postmortem on `esc`, move between its seven sections
  on `tab` and `⇧tab`, scroll its body on the arrows, `j`/`k`, `pgup`/`pgdn` and the mouse wheel,
  write the project's workspace report on `H`, open it on `o` while its toast is up, list its keys
  on `?`, and let nothing else act over it but `q` and `ctrl+p`, from a key or a palette row.
- **Validation:** `test` — the pilot: keys posted as the terminals send them, the scroll offset,
  the screen stack, the written file, the opener patched, every seat key.
- **Numeric pass threshold:** all LLR-5982.n thresholds.
- **Acceptance test(s):** AT-5982.
- **Negative control:** leave the seat open under the postmortem: `A` opens the agenda over it →
  TC-7463 RED.

### HLR-5983 — cost, the date change and colour
- **Traceability:** the brief (render cost, colour budget) · HLR-202 · LLR-5852.1 (the Plan's
  accent roles) · LLR-5842.10 (the Plan follows the date) · E3-R2-11 · E3-R3-18.
- **Statement:** The system shall open the postmortem of a 2,000-task, 50,000-record,
  1,000-roadblock project within 1 s and repaint it on a resize within 150 ms, compile it again
  when the date changes, and paint the accent only on today's marks.
- **Validation:** `test` — `plan_fixture.timed` / `assert_within` on Linux and windows-latest; the
  pilot with a frozen clock; the colour census over the painted spans.
- **Numeric pass threshold:** all LLR-5983.n thresholds.
- **Acceptance test(s):** AT-5983.
- **Negative control:** compile on every repaint: the resize repaint reads the history again →
  TC-7465 RED.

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
    R-E3-B9-13) and the foot reads `variants.foot.unreadable` (LLR-5981.3); no file is written
    while the view is open (write spy 0); 3/3.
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
  open nothing, keep the list open and show `copy.refuse_no_stages_list`** — which says how to plan
  it from the kanban, since `p` does not act over the list (E3-R3-13).
  - Threshold: a stageless project `Portal Globex` highlighted → exactly
    `copy_examples.refuse_no_stages_list_globex` once, the list on top; 1/1.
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
- **LLR-5971.5 — Ubiquitous.** The system shall end the line of each completed project that has a
  stage in `P`'s list with `copy.picker_chip`, the `✓ r` in tone `done` (E3-R3-13: `r` refuses a
  stageless project).
  - Threshold: R2's fixture → the lines equal `picker.lines` (Acme and App móvil marked; Globex,
    cancelled, and Initech not); a completed stageless project → `picker.stageless_completed_line`
    with no chip; 6/6.
  - *NC:* mark every completed project: the stageless line ends `✓ r`: RED. (TC-7412)

### 4.3 The seat, the palette, the legend, the README (HLR-5972)

- **LLR-5972.1 — Ubiquitous.** The system shall declare `seat.row` with `also` = `seat.also` in
  `KEYMAP` right after the `p` row (`seat.index_in_seat`), no other row on `r`, not priority;
  `Key` gains the field `also` (a place the row also works, `""` by default).
  - Threshold: `KEYMAP` holds exactly one row on `r`, equal to `seat.row` with `also` `the P list`,
    at `seat.index_in_seat`, `seat.keymap_len_after` (77) rows; `seat.free_before` is true (no
    shipped row on `r`); every other row's `also` is `""`; the app's generated `BINDINGS` hold
    `r` → `postmortem`; with the entry strip (`E`) open, `r` is typed into its field and opens
    nothing; 5/5.
  - *NC:* `priority=True`: the strip's `r` opens the postmortem: RED. (TC-7413)
- **LLR-5972.2 — Ubiquitous.** The system shall list the row in the `ctrl+p` palette as
  `seat.palette_display` with the help `seat.palette_help` (the views in the view keys' order,
  then `also`: «works in Gantt, Kanban or the P list»), found with the tiers `seat.palette_tiers`
  by its key, its English name and its words, accents and case ignored.
  - Threshold: the palette over the kanban, queries `r`, `post`, `retro`, `metricas`, `MÉTRICAS`,
    `cierre`, `lecciones`, `retrospectiva` → the row is a hit with the listed tier; `plan` → not
    a hit of this row; the row's help equals `seat.palette_help`; in the kanban the row is at
    `seat.palette_kanban_position` of the live rows; 11/11.
  - *NC:* drop `also` from the join: the help reads `works in Gantt or Kanban`: RED. (TC-7414)
- **LLR-5972.3 — Event.** When the palette's `r  Postmortem` row is chosen in the kanban, in the
  gantt or over `P`'s list, the system shall run the action `r` runs there.
  - Threshold: kanban, Acme focused, `ctrl+p`, `post`, `enter` → the postmortem for `p-acme`;
    kanban, a stageless project focused → `copy.refuse_no_stages`; `P` with Acme highlighted,
    `ctrl+p`, `post`, `enter` → the postmortem for `p-acme` over the list; 3/3.
  - *NC:* refuse it over the list with `refuse_screen` (R0a's gate unchanged): the third arm shows
    `seat.palette_refuse_screen`: RED. (TC-7415)
- **LLR-5972.4 — If the palette's `r  Postmortem` row is chosen in a view other than the kanban and
  the gantt with no screen pushed, then the system shall run nothing and show
  `seat.palette_refuse_view` (R0a's rule, LLR-5903.2, naming `also`).**
  - Threshold: the agenda, the chain map → exactly `seat.palette_refuse_view` («Postmortem works
    in Gantt, Kanban or the P list — press 3 or 4 first.»), titled `Palette`; 2/2.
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
  at least 10 cells; the right column takes the rest, or nothing when that is under 12 cells;
  when even the largest scale cannot hold the span, the axis is built over
  `[hi − (field × 7 − 8) days, hi]` (it ends on the span's last day) and is *cut*.
  - Threshold: `frames.<p>.<size>.cols` for Acme and Initech at the three sizes (e.g. Acme 196×62
    label 26, chip 12, field 101, end 7, right 45; 80×24 15, 7, 51, 0, 0) measured on the painted
    body rows; the two-year variant at 80×24 → `variants.long_80x24.axis` (`cut` true, `k` 7,
    `w` 54, `start` `2025-12-08`, the end day inside the field); 7/7.
  - *NC:* start a span that does not fit at `lo` (the shipped `gantt_axis` fallback): the
    two-year variant's end day `▼` falls off the field: RED. (TC-7420)
- **LLR-5973.3 — Ubiquitous.** The system shall build the axis over `lo` = the earliest and `hi` =
  the latest of the compilation's end day, start day, planned start and planned end, each stage's
  planned start, planned end, start and closed day, each roadblock's opened and resolved day,
  each added task's day, and those values of the stage-end and project-due slips that lie within
  one span-width of the span of those days, less one day and plus two days; a slip value farther
  out is left out of the span (E3-R3-12).
  - Threshold: `frames.<p>.<size>.axis` (`lo`, `hi`, `start`, `k`, `w`) for Acme, Initech and App
    móvil at the three sizes; Initech's `hi` holds its Diseño stage end moved to Dec 23
    (`2026-12-25`); Acme with a stage end typed `2062-11-13` → `variants.slip_far_196x62.axis`
    (`hi` `2026-12-13`, unchanged) and `.clipped` `["2062-11-13"]`; 11/11.
  - *NC:* take every slip value: the far variant's `hi` is in 2062 and the field is cut: RED.
    (TC-7421)
- **LLR-5973.4 — Ubiquitous.** The system shall draw the month and day rows as the shipped gantt
  ruler on the axis, with `▽` in `mut` at the end cell of the planned end, `▼` in `bright` at the
  end cell of the end day when the end basis is `closed` or `last activity` (LLR-5974.7), `◂` in
  `mut` on the month row's first field cell when the axis is cut, and `today <Ddd Mon D>`
  right-aligned in the label and chip columns less one cell, in the accent.
  - Threshold: `frames.p-acme.<size>.ruler` and `frames.p-initech.<size>.ruler` (Initech: no `▼`)
    at the three sizes; `variants.basis_today_196x62.ruler` (no `▼`); `variants.long_80x24.ruler`
    (`◂`); 8/8.
  - *NC:* mark `▼` on an open project: Initech's month row holds `▼`: RED. (TC-7422)
- **LLR-5973.5 — State.** While the postmortem is open, the system shall show the shipped `Ribbon`
  updated by the app's one clock (`_tick`), P0's `StatusRow` and the key line
  `keymap.key_line(constants.key_pairs, W − 2)` — the pairs generated from `constants.pm_keys` —
  as its three bottom rows.
  - Threshold: the key line equals `frames.p-acme.<size>.key_line` at the three sizes; at 80×24
    every word but `?`'s is kept (`key_line_80_keeps`: `Close`, `Section`, `Scroll`, `Report`,
    `Open` true; the key `?` kept); after one `_tick` with the clock a second later the clock row
    shows the new second and the screen runs no interval of its own; 5/5.
  - *NC:* the E1 words (`Next / previous section`, `Report with this section`, `Open it (10 s)`):
    at 80×24 `H` and `o` lose their words: RED. (TC-7423)
- **LLR-5973.6 — Ubiquitous.** The system shall draw the postmortem on a screen narrower than 80
  columns or lower than 24 rows with the narrow tier and a field of at least 10 cells, raising
  nothing.
  - Threshold: `frames.p-acme.60x16` and `.40x12` → the head, legend and ruler equal theirs, the
    body shows `body_rows` (9, 5) rows, no exception reaches the app; and (R-E4-B9-17, the E5 fix
    pass) Acme opened at 40×12, the terminal then 30×12 → the narrow tier (label, chip and end
    of `frames.p-acme.40x12.cols`) with a field of at least 10 cells on an axis as wide, every
    painted row 30 cells, nothing raised; 3/3.
  - *NC:* take the field as the width less the columns, unclamped: at 30 columns the narrow
    tier's columns (15 + 7 + 3 gutters) leave 29 − 25 = 4 cells, so the field is 4: RED.
    (TC-7424) (Corrected by R-E4-B9-17: the NC first read «at 40 columns the axis has 0
    cells», which the shipped tiers never give — at 40 columns the field is 14, and the clamp
    acts only under 36 columns; the runner's mutant survived the two original rows and is
    killed by the 30-column row, `evidence/e5-fixes.md`.)
- **LLR-5973.7 — Ubiquitous.** The system shall draw every glyph of its own (not a stored string)
  as a character of `glyphs`, each of cell width 1 and East Asian Width N, Na or A.
  - Threshold: the characters painted at the three sizes for Acme, Initech and App móvil, and in
    `variants.long_80x24`, minus those of stored names and texts, are a subset of `glyphs`
    (`◂`, `⇥` included); every entry of `glyphs` has `cell_len` 1 and `east_asian_width` in
    N/Na/A; 10/10 frames.
  - *NC:* draw the opened mark as `🚧` (2 cells, W): it is outside `glyphs` and its rows are one
    cell too wide: RED. (TC-7425)

### 4.5 The head and the legend row (HLR-5974)

- **LLR-5974.1 — Ubiquitous.** The system shall write the head of a closed project as the board
  chip, `copy.head_core`, the status piece of its end basis (LLR-5974.7), `copy.head_extra` with
  R2's `Summary.tasks` and the stage count, and, at the right, `copy.right_closed` from the
  summary's planned days, actual days and delta, the percent rounded half to even from
  `100 × delta / planned`.
  - Threshold: `frames.p-acme.196x62.head` (`completed Fri Dec 11`) and
    `frames.p-app.196x62.head` (`completed — last activity Mon Sep 7`); 2/2.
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
- **LLR-5974.4 — If a count the view draws is unknown (R2's `None`), the planned days are 0, or
  the project is not started, then the system shall write `copy.unknown` in the count's place in
  the head, the chips and the right parts, write no delta or percent it cannot compute, and write
  `copy.not_started` for a not-started project's actual.** (E3-R3-4, E3-R3-17.)
  - Threshold: Acme's compilation with the summary's `planned_days` and `delta` set to `None` →
    `variants.head_unknown_plan_196x62` (`plan — wd → actual 68 wd`); Initech with its stages'
    starts removed, its stored start kept and removed (`variants.unstarted.initech_start_kept`,
    `.initech_no_start`: R2's `start` `2026-10-26` / None) at the three sizes → the head, the
    project row and the stage rows equal `variants.unstarted.<key>.frames.<size>` (`plan 29 wd to
    Dec 11 · not started`; chip `not started` at 12 and 11 cells, `—` at 7; right `not started ·
    plan end Dec 11`), and no painted row holds the text `None` (`holds_none` false);
    `formats.chips.actual_only` (`—→6wd`); 7/7.
  - *NC:* the E1 painter (f-strings over R2's values, no not-started rule): the no-start
    variant's head reads `· None wd so far`: RED. (TC-7429)
- **LLR-5974.5 — Ubiquitous.** The system shall write the legend row as `copy.legend_lead` and the
  plan's source: `copy.plan_kept` when every stage's plan comes from the history,
  `copy.plan_stored` in bold `soon` when none does, `copy.plan_mixed` otherwise.
  - Threshold: `frames.p-acme.196x62.legend` (kept), `frames.p-app.196x62.legend` (stored); Acme
    with one of five stages from stored values → `variants.legend_mixed_196x62`; 3/3.
  - *NC:* read the first stage only: the mixed case reads `the plan as kept`: RED. (TC-7430)
- **LLR-5974.6 — Ubiquitous.** The system shall end the legend row with `copy.legend_key_full` and
  the `▼` piece of the end basis (`copy.legend_key_end`, none for an open project or the basis
  `today`) when it fits with three cells to spare, else `copy.legend_key_short`, else nothing.
  - Threshold: `frames.p-acme.<size>.legend` at 196×62 (full, `▼ closed`), 80×24 (short), 60×16
    (none); `frames.p-app.196x62.legend` (`▼ last activity`); `frames.p-initech.196x62.legend`
    and `variants.basis_today_196x62.legend` (no `▼`); 6/6.
  - *NC:* always the full key with `▼ closed`: the 80×24 legend overflows and Initech's names a
    `▼` it does not draw: RED. (TC-7431)
- **LLR-5974.7 — If a closed project's end basis is not `closed`, then the system shall say how
  its end day was found: `copy.head_closed_last` and `▼ last activity` for the basis `last
  activity`, and `copy.head_closed_unknown`, no `▼`, the end chip `copy.unknown` and the project
  row's delta «to today» (`copy.proj_right_today`) for the basis `today`.** (E3-R3-3.)
  - Threshold: App móvil (basis `last activity`) → `frames.p-app.196x62.head` (`completed — last
    activity Mon Sep 7`) and the `▼` on its ruler (`frames.p-app.196x62.ruler`); Campaña Globex
    with the basis `today` → `variants.basis_today_196x62` (`cancelled — closing day unknown`, no
    `▼`; the project row's end chip `—` and right part `plan end Nov 13 · +9 wd to today`); the
    legend's `▼` words are LLR-5974.6's arms; 4/4.
  - *NC:* ignore `end_basis`: App móvil's head reads `completed Mon Sep 7`: RED. (TC-7491)

### 4.6 PLAN VS ACTUAL (HLR-5975)

- **LLR-5975.1 — Ubiquitous.** The system shall draw the body's first row as the project row: the
  label ` ▾ <name>` in the project's hue, bold; the chip `<planned>→<actual>wd` (closed),
  `<actual>/<planned>wd` (open) or `copy.not_started` (not started, LLR-5974.4); the planned span
  as `╌` (`mut`), the actual from the start day to the end day as `─` in the hue up to the
  planned end's cell and `┄` (`soon`) past it, `●` on the start and `┤` on the end (closed;
  `soon` past the plan) or `▶` (open), no actual when not started; the end chip (the end day's
  `<Mon D>`, `copy.unknown` for the basis `today`, or `open`); the right part of its end basis
  (`copy.proj_right_closed`, `_last`, `_today`), `copy.proj_right_open` or
  `copy.proj_right_not_started`.
  - Threshold: `frames.p-acme.<size>.body[0]` and `frames.p-initech.<size>.body[0]` at the three
    sizes; 6/6.
  - *NC:* draw the open project's end as `┤`: Initech's row has no `▶`: RED. (TC-7432)
- **LLR-5975.2 — Ubiquitous.** The system shall draw a stage's chip as `<planned>→<actual>wd` and
  ` +<d>`, ` -<d>` or ` =`, the actual being R2's actual days, or its days so far for an active
  stage; only the sign part under a 10-cell chip; `<planned>wd` when there is no actual;
  `—→<actual>wd` when there is no planned size.
  - Threshold: `formats.chips` (over, within, under, narrow_over, planned_only, actual_only);
    Initech's Diseño (active, 19 planned, 24 so far) → `19→24wd +5` in
    `frames.p-initech.194x29.body[2]`; 7/7.
  - *NC:* ignore `so_far`: Diseño's chip reads `19wd`: RED. (TC-7433)
- **LLR-5975.3 — Ubiquitous.** The system shall draw a stage's cells as its planned span `╌` with
  `╶` and `╴` at its ends (`mut`), then its actual from its start to its closed day (or the end day
  while active): `┣` on the start, `━` in the hue through the end cell of R2's `StageRow.size_end`
  (every actual cell when it is None), `┅` (`soon`) past it, and `┫` on the closed day (`soon`
  when past the size) or `▶` bold in the hue for an active stage; it takes no calendar.
  - Threshold: `formats.stage_past.cells` (size end `formats.stage_past.size_end`, closed Oct 14:
    `┅` from Oct 10), `formats.stage_past_no_size_end` (all `━`), `formats.stage_active.cells`;
    every stage row of `frames.p-acme.196x62.body[1..5]`; the seam check
    `r2_seam.size_end_check` (8 stages: the working days in `(size_end, closed]` equal R2's
    `delta`, 0 mismatches); 9/9.
  - *NC:* paint the whole actual in the hue (ignore `size_end`): the `┅` of
    `formats.stage_past` are `━`: RED. (TC-7434)
- **LLR-5975.4 — Ubiquitous.** The system shall end a stage row with the end chip (`<Mon D>` of the
  closed day, `so far` while active, `—` otherwise) and the right part: `still open` (active) or
  R2's `why` (no actual), `started <n> wd late` (a positive `start_shift`), `▲ <n>` (its
  roadblocks), `<n> slip`/`slips` (the dates moved later, R2's `SlipRow.slips`, of its stage-end
  rows and of the task-due rows of its tasks), `+<n> added` (its tasks added after the start),
  joined by ` · ` — a task counted by its stage today (`models.task_stage`), so a task that left
  the project or its stage counts on no stage.
  - Threshold: `frames.p-acme.196x62.body[1..5]` right parts (Desarrollo `2 slips`);
    `formats.start_shift_right` (`started 8 wd late · ▲ 1 · 1 slip · +1 added`);
    `variants.tally_today` (a03 in Diseño, a09 in Desarrollo → `slips.s2` 3, `added.s3` 1; a09
    out of its stage → `added` empty while the section counts 4); 8/8.
  - *NC:* count every slip on its first stage: Descubrimiento reads `14 slips`: RED. (TC-7435)

### 4.7 ROADBLOCKS and BY OWNER (HLR-5976)

- **LLR-5976.1 — Ubiquitous.** The system shall draw the ROADBLOCKS rule with `copy.rb_tail` from
  R2's `Summary.roadblocks`, `days_open` and `days_silent`, `copy.rb_still` when any roadblock is
  still open, and `copy.rb_key` at its right.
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
  - Threshold: `formats.roadblock` (`cells`, `cell_of`); Acme's four roadblock rows at 196×62;
    5/5.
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
  `copy.added_tail`: R2's `Summary.unforeseen` and `Summary.tasks`, the share rounded half to
  even (`—` with no task), and R2's `Unforeseen.start` as `<Ddd Mon D>` (`—` when none).
  - Threshold: Acme (`4 of 12 tasks (33%) · after Mon Sep 7`), App móvil (`1 of 4 tasks (25%) ·
    after Mon Jun 1`); 2/2.
  - *NC:* omit the day: RED. (TC-7443)
- **LLR-5978.2 — Ubiquitous.** The system shall draw one row per added task in R2's order: the
  label ` + <title>` (`copy.deleted` for a task with no title), an empty chip, `+` bold `bright` on
  its added day's cell, the end chip `<Mon D>` of that day, and the right part `<stage name>` (its
  stage today; `—` with none) and ` · moved in` when R2's source is `moved`.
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
  `   <name>` (with no title: `copy.removed_stage` for a stage end, `copy.deleted` otherwise; bold
  `bright` for the project's due), the chip `+<days>wd` bold `soon`, the cells `◇` (`mut`) on the
  first value, `╌` (`soon`) to the last, `◆` (`soon`) on each value between and `◆` bold `soon` on
  the last — a value off the field drawn on its edge cell as `◂` or `▸` (`soon`) — the end chip
  `<Mon D>` of the last value, and the right part `<copy.scope_words> · <n>× · <values as <Mon D>
  joined by →>` cut with `…` to the right column.
  - Threshold: `formats.slip` (`cells`, `cell_of`, `right`); `formats.slip_far` (the 2062 value
    `▸` on the last cell); Acme's eleven slip rows at 196×62; `variants.slip_far_196x62.row`; a
    stage-end row with no title → `(removed stage)`; 5/5.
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
    roadblock_rows`), the last `copy_examples.more_roadblocks_950`; its 62 owners → 52 rows under
    BY OWNER (`hostile.frames.<size>.owner_rows`), the last `owner_last`; 2/2.
  - *NC:* paint every row: 1,001 rows: RED. (TC-7452)
- **LLR-5981.3 — Ubiquitous.** The system shall end the body with an empty row, the foot
  `copy.foot` with the board's calendar codes (`models.staged_calendar(board)[0]` joined by `, `),
  and, when any is not 0, a row `copy.foot_counts` naming each count once, pluralised
  (`constants.foot_nouns`), in this order: the reader's skipped lines (`copy.foot_lines`) — or
  `copy.foot_unreadable` when the reader gave no record and skipped one or more — R2's
  `skipped_records` (`copy.foot_records`), `skipped_entries` (`copy.foot_entries`) and
  `Phases.left_out` (`copy.foot_left_out`); each row cut with `…` (E3-R3-10).
  - Threshold: Acme (R2's 2) → `variants.foot.acme`; with the reader's 3 → `skipped_foot`
    (`3 history lines skipped · 2 history records out of the calendar's reach`); an unreadable
    file (reader `([], 1)`) → `variants.foot.unreadable`; Hostil (2, 2, 1) →
    `variants.foot.hostil.line`; 4/4.
  - *NC:* sum the reader's and R2's counts into one (the E1 rule): the second case reads `5
    history lines skipped`: RED. (TC-7453)
- **LLR-5981.4 — Ubiquitous.** The system shall paint every stored string (a project, stage, task,
  roadblock text, owner handle, note) as its plain line in a Rich `Text` piece, and every notice
  with markup off.
  - Threshold: the hostile project at the three sizes → `[b]Hostil[/b]`, `[@click=quit]x`,
    `:smile:`, `[red]rojo[/red]` and the HTML payloads of `hostile.html_payload_fields` painted
    literally, no ESC or BEL byte in any strip, no `MarkupError`, no action run; the markup census
    (`tests/test_markup_census.py`) passes with no new exemption (a static scan, `partial`); 6/6.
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
    `anchors.added` and the body's top row `body[anchors.added]`; `tab` ×5 → the offset is
    `min(anchors.slips, max_scroll)` with the DATE SLIPS rule on screen; from the top `⇧tab` on
    Initech at 194×29 → the offset `max_scroll` with the PHASE LEAD TIMES rule on screen; `tab`
    ×7 → back to offset 0; 4/4.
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
  - Threshold: Acme → exactly one file, `workspace-<board slug>-portal-acme-2026-12-18.html`, in
    the temp board's `reports/`; the toast names it and says `o opens it (10 s)`; `_report_offer`
    holds its path and the clock + 10; 3/3. (That the file carries the section is R3b's
    integration case TC-7460.)
  - *NC:* write the deck too: two files: RED. (TC-7490)
- **LLR-5982.6 — Event.** When `o` is pressed on the postmortem while the app's report offer is
  live, the system shall open that file with the shipped opener and clear the offer; with no live
  offer it shall do nothing.
  - Threshold: `H` then `o` within 10 s (the report clock patched) → the opener called once with
    the path; `o` after 10 s → not called; 2/2.
  - *NC:* leave `o` unbound: the toast's promise opens nothing: RED. (TC-7461)
- **LLR-5982.7 — If writing the report raises `OSError`, or `UnicodeError` (a board string
  holding a lone surrogate, which `Board.load` keeps; E5-B9-10), then the system shall show the
  shipped notice `Report not (fully) written: <error>` and set no offer.**
  - Threshold: `write_reports` patched to raise `PermissionError` → the notice, `_report_offer`
    None, the postmortem still on top; and (E5 fix pass) the board file holding `\ud800` in one
    of Acme's task notes → `H` gives one notice `Report not (fully) written: <error>` naming the
    `UnicodeEncodeError`, no offer, no file in `reports/` (R3b's LLR-5985.7), the app running
    with the postmortem on top; 2/2.
  - *NC:* set the offer anyway: `o` opens a file that is not there: RED. (TC-7462). E5: catch
    `OSError` only: the `UnicodeEncodeError` leaves the action and ends the app: RED.
- **LLR-5982.8 — State.** While the postmortem is on the screen stack, the system shall run no
  action of the seat but `quit` and `command_palette`, from its key or from its palette row, and
  refuse every palette row but `q` with `seat.palette_refuse_screen`'s rule (R0a's
  `refuse_screen`) — or, for the rows whose key the postmortem binds itself (`H`, `o`, `?`), with
  `seat.palette_own`. (R-E3-B9-20, E3-R3-5, E3-R3-6.)
  - Threshold: on the postmortem, each key of `seat.held_keys` (68 rows: every seat row's keys
    but `q`, `ctrl+p` and `seat.pm_own_keys`), posted as the terminals send it → no seat action
    runs: the screen stack, the view, the kanban's sort, group and focus unchanged, no notice —
    `A`, `@`, `%`, `N`, `n` (`seat.held_named`) among them; `q` quits as on the board; `ctrl+p`
    opens the palette, whose rows other than `q` refuse: `A`, `n` and `r` with
    `refuse_screen` (`r`: `seat.palette_refuse_screen`), `H`, `o` and `?` with exactly
    `seat.palette_own.<action>`; 68 + 7 = 75 arms.
  - *NC:* leave the postmortem out of `check_action`'s early clause (the E1 graph's change): `A`
    opens the agenda over it: RED. (TC-7463)
- **LLR-5982.9 — Event.** When `?` is pressed on the postmortem, the system shall show the
  postmortem's keys window — its lines `keys_window`, generated from `constants.pm_keys` — which
  `?`, `esc` and `q` close back to the postmortem with its scroll kept (E3-R3-6 point 1).
  - Threshold: Acme at 196×62 and 80×24, `?` → a window whose text equals `keys_window` (one line
    per row of `constants.pm_keys`, `o` and `?` included), the postmortem under it; `?` again →
    the postmortem on top, the scroll offset unchanged; `esc` and `q` each close it the same way;
    4/4.
  - *NC:* a hand-written window without the `o` row: the window's text differs from
    `keys_window`: RED. (TC-7492)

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
- **LLR-5983.6 — Unwanted.** If the compilation raises when the date changes while the postmortem
  is open, then the system shall keep the held compilation and its day, show
  `copy_examples.refuse_failed_value`'s notice (`copy.refuse_failed`, opening's own refusal,
  LLR-5970.7) once, and return from the date tick with the app running. (E5 fix pass,
  E5-B9-7, `00-e5-rulings.md`.)
  - Threshold: Initech open, the engine then raising `ValueError`, the clock moved to Sat Dec 19
    and two `_tick`s → one compile call with the new day, one notice
    `copy_examples.refuse_failed_value`, the head row unchanged (`numbers to Fri Dec 18`), the
    view's day TODAY, the postmortem on top, the app running; 1/1.
  - *NC:* recompile unguarded: the exception leaves `_tick`, a timer callback, and ends the app
    at midnight: RED. (TC-E5-B9-7)

## 5. Acceptance tests (black-box, through keys)

- **AT-5970** — `r` in the kanban and the gantt on Acme, Initech, Globex; in views 1, 2, 5–9, 0;
  with nothing selected; on a stageless project; in a lens; with the engine raising. Covers
  HLR-5970, LLR-5970.1–.8.
- **AT-5971** — `P`, `r`, `esc` on Acme; `r` on a stageless project; the list's rows and title.
  Covers HLR-5971, LLR-5971.1–.5.
- **AT-5972** — the palette (`ctrl+p`, `post`, `cierre`, `metricas`) in the kanban, the agenda and
  over `P`'s list; `?` in the kanban, the gantt and the agenda; the README. Covers HLR-5972,
  LLR-5972.1–.6.
- **AT-5973** — Acme at 196×62, 194×29, 80×24 and 60×16, every painted row against `frames`; the
  two-year variant at 80×24. Covers HLR-5973, LLR-5973.1–.7.
- **AT-5974** — rows 1–2 for Acme, Initech, App móvil; the unstarted and basis-`today` variants.
  Covers HLR-5974, LLR-5974.1–.7.
- **AT-5975..AT-5980** — each section's rows of Acme, Initech, App móvil and Globex against
  `frames.<p>.<size>.body` from the section's anchor. Cover HLR-5975..HLR-5980 and their LLRs.
- **AT-5981** — the hostile project at the three sizes; App móvil's notes; the foot's counts.
  Covers HLR-5981, LLR-5981.1–.5.
- **AT-5982** — the keys on Acme and Initech; `H` and `o` with the opener patched; `?`; every seat
  key over the postmortem. Covers HLR-5982, LLR-5982.1–.9.
- **AT-5983** — the timed open and repaint; the date change; the colour census. Covers HLR-5983,
  LLR-5983.1–.5.

## 6. Slice of functions to change (verified at file:line on `d6d9681`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/postmortem_view.py` (new) | constants `ROW_CAP`, `HEAD_NAME`, `NOT_STARTED_CHIP`, `SECTIONS`, `TITLES`, `KIND_LABEL`, `SCOPE_WORDS`, `FOOT_NOUNS`, `PM_KEYS` (→ `KEY_PAIRS`, the bindings), the `COPY` texts | new | LLR-5970.2–.7, LLR-5973.5, LLR-5981.2, LLR-5981.3, LLR-5982.8, LLR-5982.9 |
| 2 | `taskboard/postmortem_view.py` | `Cols`, `cols_for(bw, pm)`, `axis_span(pm)` (exported for R3b) | new | LLR-5973.2, LLR-5973.3, LLR-5973.6 |
| 3 | `taskboard/postmortem_view.py` | `num`, `sgn` (the None rule, exported), `end_mark`, `head_text`, `legend_text`, `ruler_texts` | new | LLR-5973.4, LLR-5974.1–.7 |
| 4 | `taskboard/postmortem_view.py` | `row`, `rule_row`, `project_row_parts`, `project_cells`, `stage_cells`, `stage_chip`, `stage_right`, `per_stage` (exported), `stage_rows` | new | LLR-5975.1–.4 |
| 5 | `taskboard/postmortem_view.py` | `roadblock_cells`, `roadblock_rows`, `owner_label` (exported), `owner_bar`, `owner_rows` | new | LLR-5976.1–.5 |
| 6 | `taskboard/postmortem_view.py` | `kind_cells`, `entry_rows`, `added_rows`, `slip_name` (exported), `slip_cells`, `slip_rows`, `phase_bar`, `phase_rows` | new | LLR-5977.1–.2, LLR-5978.1–.3, LLR-5979.1–.2, LLR-5980.1–.3 |
| 7 | `taskboard/postmortem_view.py` | `note_rows`, `more_row`, `foot_rows`, `body_rows(pm, …) -> (rows, anchors)` | new | LLR-5981.1–.5 |
| 8 | `taskboard/postmortem_view.py` | `PostmortemView` (`BINDINGS` from `PM_KEYS`, `__init__`, `compose`, `on_mount`, `on_resize`, `on_date_change`, `_compile`, `_paint`, `action_close`, `action_section`, `action_scroll`, `action_page`, `action_report`, `action_open_export`, `action_keys`), `PostmortemKeys` (the `?` window) | new | LLR-5970.6, LLR-5973.1, LLR-5973.5, LLR-5982.1–.7, LLR-5982.9, LLR-5983.1–.3 |
| 9 | `taskboard/app.py` | `TaskboardApp.action_postmortem` (new), `open_postmortem` (new), `postmortem_report` (new) | new | LLR-5970.1–.5, LLR-5970.7, LLR-5970.8, LLR-5972.3, LLR-5982.5 |
| 10 | `taskboard/app.py` | `TaskboardApp.check_action` (`app.py:3189`; a `PostmortemView` clause before the early return of `:3223-3228`) | the postmortem holds the seat, the five screen actions included | LLR-5982.8 |
| 11 | `taskboard/app.py` | `TaskboardApp.palette_run` (`app.py:4426`) | over the postmortem `q` alone runs, `H` `o` `?` refuse with their own text; over `P`'s list the `r` row runs the list's `r` | LLR-5972.3, LLR-5982.8 |
| 12 | `taskboard/app.py` | `TaskboardApp._tick` (`app.py:4328`, the date loop at `:4351`) | the postmortem compiles again | LLR-5983.3 |
| 13 | `taskboard/keymap.py` | `Key` (`keymap.py:39`, the field `also`), `works_in` (`:419`, the views then `also`), `KEYMAP` (the `r` row after `keymap.py:188`) | one field, one row, the join | LLR-5972.1, LLR-5972.2, LLR-5972.4, LLR-5972.5 |
| 14 | `taskboard/modals.py` | `ProjectPicker` (`modals.py:1982`): `BINDINGS`, `compose`, `_project_line` (`:2019`), `action_postmortem` (new) | `r`, the two-row title, `✓ r` | LLR-5971.1–.5 |
| 15 | `README.md` | the Keys table (after the `p` row) | one row | LLR-5972.6 |
| — | `taskboard/views.py` | `gantt_axis` (`:2478`), `gantt_field_text` (`:3356`), `gantt_ruler_texts` (`:3602`), `fit` (`:114`), `_stage_cut` (`:4173`), `_plain_line` (`:4155`), `board_chip_text` (`:745`), `GANTT_SCALES` (`:2400`), `HEX` | reused, unchanged | LLR-5973.2–.4, LLR-5981.4–.5 |
| — | `taskboard/keymap.py` | `key_line` (`:248`), `global_keys` (`:350`), `palette_rows` (`:356`), `help_line` (`:430`), `refuse_view` (`:436`), `refuse_screen` (`:442`) | reused, unchanged (they read `works_in`) | LLR-5972.2–.5, LLR-5973.5, LLR-5982.8 |
| — | `taskboard/app.py` | `_write_report` (`:4517`), `_board_wide_refusal`, `PresentScreen._deck_lane` (`:729`, the lane rule `postmortem_report` follows), `_report_offer` (`:3125`), `_open_report` | reused, unchanged | LLR-5972.3–.4, LLR-5982.5–.7 |
| — | `taskboard/postmortem.py`, `taskboard/plan.py` | R2's (integrated at `713f033`, after this file's base `d6d9681`): `compile_postmortem`, `plan.stage_days` | reused, unchanged here (R2's slice) | LLR-5970.6, LLR-5975.3 |
| — | `taskboard/history.py`, `models.py`, `entries.py`, `report_html.py`, R2's `postmortem.py` | `history.read` (`:529`), `models.board_calendar` (`:2705`), `models.staged_calendar` (`:2728`), `models.task_stage`, `entries.day_label` / `mon_d`, `report_html.extract` / `write_reports`, `compile_postmortem` | reused, unchanged here | LLR-5970.6, LLR-5975.4, LLR-5981.3, LLR-5982.5 |

**Count:** 15 slice units (about 65 names) in 4 source files (`postmortem_view.py` new, `app.py`,
`keymap.py`, `modals.py`) and the README.

## 7. Windows-first key record

`r` is a plain letter, no shift on the US or the latam layout, delivered as `r` by Windows
Terminal and kitty (kitty keyboard protocol on). The postmortem's other keys are already bound and
delivered elsewhere in the app: `H`, `?`, `j`, `k`, `↑`, `↓` (KEYMAP), `tab`, `shift+tab`,
`pageup`, `pagedown`, `escape`, `o`, `?` (PRESENT_KEYS, the presentation). Windows Terminal's own
palette is `ctrl+shift+p`, so `ctrl+p` reaches the app (R-E3-B9-5's note). The batch-end Windows
pass checks `r` from the kanban and the gantt, `tab`/`⇧tab` and `?` on the postmortem.
(`keys.windows_first`.)

## 8. Counts

14 HLR (HLR-5970..HLR-5983), 71 LLR, 14 AT (AT-5970..AT-5983): **85 requirements**, at the
batch's ~85 bound for R3a (R-E1-B9-7 accepted 83; E3 adds LLR-5974.7 and LLR-5982.9). TCs:
TC-7400..TC-7468 less TC-7460 (moved to R3b, R-E3-B9-17), plus TC-7490..TC-7492. Every LLR has one
exact negative control.

## Amended canon requirements (E1 findings and E3 rulings)

| canon id | finding | fixed text |
|---|---|---|
| `LLR-5808.4` (batch 8) | F-4: «KEYMAP has 76 rows» (as re-baselined by R0a) | 77 rows with `r` (LLR-5972.1); `tests/test_tray_keys.py` TC-6646, `tests/test_quick_add.py:1620`, `tests/test_stage_gantt_keys.py:485` re-baselined by one (R-E1-R3-6). |
| `LLR-5903.7` (R0a, landed) | E3-R3-6: the palette must say where `r` acts, the `P` list included | «… build `<views>` and `<keys>` by the join of the row's views in the view keys' order, `<views>` followed by the row's `Key.also` place when it names one (LLR-5972.2); `<keys>` unchanged.» |
| `LLR-1603.2` | checked: the Global line's row counts | unchanged: `r Postmortem` keeps 3 rows at content 103 and 4 at 69 in the kanban and the gantt (`seat.global_lines`). |

## Cross-increment seams

- **R2 (`postmortem.py`).** R3a reads, by name (I-R3-1 as amended): `Postmortem.project_id`,
  `name`, `status`, `closed`, `end`, **`end_basis`**, `start`, `summary` (`planned_start`,
  `planned_end`, `planned_days`, `actual_days`, `delta`, `roadblocks`, `days_open`,
  `days_silent`, `slips`, `unforeseen`, `tasks`, `lead_median`), `skipped_records`,
  **`skipped_entries`**; `Stages.rows`/`notes`, `StageRow` (`stage_id`, `name`, `state`,
  `planned_start`, `planned_end`, `planned_days`, `planned_from`, `start`, `closed`,
  `start_shift`, `actual_days`, `so_far`, `delta`, `why`, **`size_end`**);
  `Roadblocks.rows`/`owners`/`notes`, `RoadblockRow` (`entry_id`, `stage_id`, `text`, `owner`,
  `opened`, `resolved`, `days_open`, `days_silent`, `followups`, `silent` of
  `SilentSpan(start, end, days)`), `OwnerRow` (`owner`, `label`, `count`, `open`, `days_open`,
  `days_silent`); `EntryWeeks` (`kinds`, `weeks` of `WeekRow(week, monday, counts)`, `totals`,
  `notes`); `Unforeseen` (`start`, `rows` of `AddedRow(task_id, title, added, source)`, `notes`);
  `Slips` (`rows` of `SlipRow(scope, ref_id, title, slips, days, values, current)`, `slips`,
  `notes`); `Phases` (`rows` of `PhaseRow(phase, count, median, p90, max, open)`, `lead` =
  `LeadRow(count, median, p90, max)`, **`left_out`**, `notes`). Every name was checked in R2's
  real `taskboard/postmortem.py` (`taskboard-wt/r2-impl` `31f5e0f`, read-only, and as integrated
  here at `713f033`). **`StageRow.size_end: date | None`** is R2's addendum (R-E3-B9-19,
  LLR-5932.9, TC-7270): the working day on which the stage's planned size ends, counted from its
  `start` on the board's calendar; None with no start, no planned size, or an end out of reach
  (R-E4-B9-I6). R2 owns it; R3a reads it and never calls `dates.add_workdays`.
- **R1 (`history.py`).** `history.read(path, every_kind=True)` never raises; R3a passes its
  records list as it is (R-E3-B9-13) and names its skipped count beside R2's in the foot.
- **R0a.** The palette is generated from `KEYMAP`: R3a adds one seat row and the `Key.also`
  field; the palette's refusal texts are R0a's (`refuse_view`, `refuse_screen`), with
  `works_in` naming `also` (LLR-5903.7 amended).
- **R3b (`incR3b/`, after R3a).** `postmortem_view.py` exports the pure names R3b imports and never
  re-implements: `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`,
  `baseline` (the plan's source words), `stage_names`, `task_stage` and the constants
  `COPY` (`refuse_failed`, `no_compilation`, `deleted`, `removed_stage`, `unknown`,
  `not_started`, `no_owner_label`, `moved_in`), `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP`.
  R3a's `postmortem_report` calls `report_html.extract` with no new argument; after R3b the
  written file carries the section (TC-7460, R3b's integration case).
- **The Plan (batch 8).** The postmortem holds the seat as the Plan does (LLR-5845.6), and more:
  `A`, `@`, `%`, `N`, `n` refuse over it too (R-E3-B9-20); it is not a text screen
  (`PALETTE_TEXT_SCREENS` unchanged — `palette_run` names the postmortem in its own clause).

## E5 fix pass (`00-e5-rulings.md`, R2/R3 «Fixed now»)

- **E5-B9-7:** LLR-5983.6 added (HLR-5983; 72 LLR, 86 requirements); the fix is
  `PostmortemView.on_date_change` (slice unit 8).
- **E5-B9-10:** LLR-5982.7 amended (its `UnicodeError` arm); the fix is `TaskboardApp._write_report`
  (`app.py`, reused, now catching `UnicodeError` too). R3b holds the write's half
  (LLR-5985.7/.8).
- **The 30-column case (R-E4-B9-17):** LLR-5973.6's threshold gains the 30-column case and its NC text is corrected;
  no product change.
- **E5-B9-11:** no requirement change: `_lit` is imported from `plan_view`, `Ctx.today` and
  `body_rows`' unused day are dropped (slice units 7 and 8); no behaviour changes.
