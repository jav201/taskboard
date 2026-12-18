# Requirements — taskboard — incP0, the notice tray (batch 2026-12-18-batch-01)

Commission: `.dev-flow/2026-12-18-batch-01/COMMISSION.md` (P0, US-P0-1..3, the round's verdict
items 4–6, batch 7's objection); pinned interfaces: `.dev-flow/2026-12-18-batch-01/interfaces.md`
(P0 rows; this record proposes I-P0-1..4 in `e1-notes.md`); the round:
`prototypes/plan/round.html` (the tray sections and «Decisiones que tomé»), `v_tray_a.py`,
`common.py` (throwaway, read for what the owner saw), verdict `verdict-2026-12-18.json`; base
`c9fe665` (worktree `taskboard-wt/b8`, branch `feat/ux-a-batch8-plan`). incG4's requirements
(`.dev-flow/2026-12-17-batch-03/incG4/01-requirements.md`, folded into the canon) are amended
or superseded below, each with a ruling in `e1-notes.md`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5801..5803, HLR-5801..5813, LLR-5801.1..5813.5, AT-5801..5813, TC-6601..6699.
> - E3 corrections (2026-12-18, `e3-corrections.md`): each changed or added text carries its
>   finding id (E3-P0-n) or the conductor's ruling (R-E3-B8-n).
> - Every computed value — a room, a width, a toast row, a counter, a panel line, a status
>   line, a clock row, a refusal — is read from `incP0/examples/examples.json`, produced by
>   `examples/compute_examples.py` (project interpreter, `-I`, a throwaway HOME forced before
>   any `taskboard` import; it mirrors the rules below on the shipped helpers it imports and
>   writes only `examples.json`; sha256 in `e1-notes.md`). No value is typed by hand here: each
>   threshold names its `examples.json` key.
> - TODAY is Friday 2026-12-18 and the local clock 12:34:56 (`examples.json` `today`, `now`).
> - "The main screen" is the board screen with its bottom statusbar of three rows: the clock
>   row (`Ribbon`), the status line (`StatusLine`), the key bar. On a screen `H` rows high the
>   clock row is row `H − 3` (0-based).

## 1. Scope

**In:**
- Every call of `notify` — the 191 call sites in `app.py` and `modals.py`, unchanged
  (`examples.json` `notify_census`), and any later one — and every status-line outcome is kept
  as a *notice* in a session-only *tray* (in memory, at most 1,000).
- The toolkit's own toast box is never painted. A notice (not an outcome) says itself once as
  a *toast row*: one line, right-aligned on the *toast seat* of the screen on top (its clock
  row, else its last row: R-E3-B8-4), for 6 s; a second notice replaces it, and one toast row
  shows across the whole screen stack (E3-P0-2). Its room, its exact text, its cut and its tones.
- Batch 7's start notice (incG4) folded: the 60-s box is gone; at the same moment the *start
  toast* says how many roadblocks have no follow-up, and the tray's first group lists them.
- The *counter* at the right end of the status line's row (`▲ N without follow-up · M new  y
  notices`), its three width forms, each part dropped at 0, its tones; it takes no row: it is
  its own cell span `#counter` on that row, and `#statusline` keeps its id and the outcome
  text (R-E3-B8-3). The cascade outcome's ladder is measured beside it (E3-P0-5).
- What *new* means: a notice is new until the panel next opens.
- The *live groups*: roadblocks without follow-up and follow-ups due today across every
  active board (the open board as held, the others by incG4's no-write read), the unreadable
  and missing boards named, and when they are recomputed.
- `y` (new key, palette-only, listed in `?`) opens and closes the *panel*: on the right, 56
  columns, from 120 columns; the whole width below 120. Its title, groups, rows, cursor,
  scrolling, mouse click. `↵` goes to the roadblock, stage, entry or task on any board, the
  panel staying open from 120 columns; below 120 the panel closes after the jump and before
  any other board key (E3-P0-3); `esc` closes. Every refusal of a jump, and an inaccessible
  board (LLR-2202.2), is a refusal, never a crash.
- Hostile notice text: markup, control characters, line breaks, wide glyphs, very long.
- Windows Terminal and kitty (kitty keyboard protocol on, latam layout) delivery of `y`.
- The README's `## Keys` table — the one PR #12 restores on `main`, merged into batch 8 after
  it lands (R-E3-B8-2) — gains the `y` row; its `H` row's "while the toast is up (10 s)" is
  corrected. The README guards are not re-baselined.

**Not in:**
- Keeping the tray across sessions (commission "Not in this batch"); a notice is never written
  to any file.
- Re-wording any of the 191 notices or adding a `target` to an existing call (they keep their
  calls; a notice from `notify` has no target).
- The Plan view (P1/P2) — P2's screen reuses the status line seat (I-P0-3, `e1-notes.md`).
- `strip.py` (the commission's fourth file): the status line lives in `ribbon.py`
  (`StatusLine`, `format_outcome`); P0's four source files are `tray.py` (new), `app.py`,
  `ribbon.py` and `keymap.py` (I-P0-1, a proposal).
- Mouse on the toast and on the counter; right click (herdr eats it).
- Sorting the first group by silence (the canon's order, LLR-5732.3, is kept).

**Definitions.**
- *Notice*: one kept record: `at` (local date-time it was recorded), `severity` (`information`,
  `warning`, `error`, or `outcome`), `source` (the call's title in one-line form; empty for an
  outcome), `text` (the kept text), `board` (the name of the board open when it was recorded:
  the registry name, or the unlisted board's label), `target` (or none), `undo` (an outcome's
  ` · u undo` flag) and `seen`.
- *Target*: `(board path, project id or none, kind, id)`, kind `task`, `stage` or `entry` (the
  conductor's order, I-P0-2; E3-P0-15).
- *One-line form* of a string: `models.strip_controls` (C0/C1/DEL removed but tab and newline),
  split at each newline, each line's whitespace runs made one space and trimmed, empty lines
  dropped, the lines joined with ` · ` (`examples.json` `one_line`).
- *Kept text*: the one-line form of the message — for a call with markup on, of the plain text
  Textual 8.2.8's `Content.from_markup` reads, or of the raw message when that raises — cut to
  1,000 cells with `views.clip` (`examples.json` `constants.notice_text_max`). The *source* is
  the title's one-line form cut the same way (E3-P0-17).
- *Clock cells* `C`: the Ribbon's left padding plus its painted clock text, in cells (72 for
  `Mexico City`/`New York`, 91 for the two longest city names: `examples.json`
  `clock.cells_with_padding`, `clock.longest_cells_with_padding`). *Time cells*: 10 — the
  padding, the leading space and `HH:MM:SS` (`clock.lead_cells`).
- *Toast room* `R(W)` at screen width `W`: `max(1, max(W − C − 1, min(60, W − 10 − 1)))`:
  the clock row's free end less one gap cell, and at least 60 cells, but never the local time
  (`examples.json` `toast_room`: 123, 121, 60, 60, 60 at 196, 194, 120, 118, 80).
- *Toast row*: `▌ <glyph> <body>  · y ` where `<body>` is `<source>: <text>`, `<source>` when
  the text is empty, `<text>` when the source is empty. *Start toast row*:
  `▌ ▲ <N> roadblock without follow-up  · y lists it ` for N = 1, `▌ ▲ <N> roadblocks without
  follow-up  · y lists them ` otherwise. Prefix `▌ <glyph> ` and suffix (`  · y `, `  · y
  lists it `, `  · y lists them `) are the *fixed parts*. On a screen other than the main
  screen the suffix is one space ` `: no `y` hint where `y` is not the tray's key — a modal's
  "yes", the Plan's field (E3-P0-11; `examples.json` `toasts.*.rows_off_main`,
  `start_toast.*.rows_off_main`).
- *Toast seat* of a screen (R-E3-B8-4, E3-P0-1): the row of its clock row (`Ribbon`) when it
  holds one — row `H − 3` of the main screen and of P2's Plan (I-P0-3) — else its last row
  `H − 1`, which is a key line or a modal's empty zone on every pushed screen (`examples.json`
  `toast_seat`). A toast row is never over content, and one toast row shows across the whole
  screen stack (E3-P0-2).
- *Toast clock*: `TaskboardApp._tray_clock`, a `time.monotonic` seam read like `_report_clock`
  (`app.py:3036`); the 6 s are measured on it, and tests replace it (E3-P0-12).
- *Glyphs and tones* (`examples.json` `constants.glyphs`): information `•` `mut`, warning `!`
  `amber`, error `✗` `over`, outcome `✓` `done`; the start toast `▲` `over`.
- *Status line content width* `W' = W − 2` (LLR-5671.2): the content width of the status
  line's row, shared by `#statusline` and `#counter`.
- *Counter* (`examples.json` `counter`): parts `P1`, `P2`, `P3` by `W'`:
  `W' ≥ 150`: `▲ <N> without follow-up`, `<M> new`, `y notices`; `100 ≤ W' < 150`: `▲ <N>`,
  `<M> new`, `y notices`; `W' < 100`: `▲<N>`, `<M>`, `y`. Text: `P1` and `P2` joined by ` · `,
  then two spaces and `P3`. `N`: roadblocks without follow-up in the live groups; `M`: new
  notices. `P3` is drawn only on the main screen (E3-P0-11).
- *Counter span* `#counter` (R-E3-B8-3): a cell span on the status line's own row, right of
  `#statusline`, the counter's cells plus one padding cell each side, not displayed while the
  counter is empty. `#statusline` keeps its id and renders only the outcome; the statusbar
  stays 3 rows. Both sit in P0's `StatusRow` (`ribbon.py`), the row P2's Plan also yields
  (I-P0-3). (`examples.json` `status_line.<w>.counter_span`, `statusline_render`.)
- *Outcome room* (`ribbon.outcome_room(content_width, counter_cells)`): `W' − cells(counter) −
  2` while the counter is not empty, else `W'` — the `#statusline`'s own content width
  (`examples.json` `status_line.<w>.outcome_room`; E3-P0-5).
- *Live groups*: G1 *without follow-up* — open roadblocks whose `silent_days` is not None
  (`entries.open_roadblocks`), then one *bad-board row* per missing or unreadable active board;
  G2 *follow-up due today* — open roadblocks whose follow-up date (`Roadblock.next`) is TODAY;
  both in the canon order (LLR-5732.3: registry order with an unlisted open board last, board
  project order, stored entry order), archived projects left out.
- *Start moment*: when the first active board is started — at mount with a single active board
  or `--open`, or when the boards home is left onto a board — once per application run (incG4's
  moment, `LLR-5731.1`/`.2`/`.3`); before it no live group is read.
- *Panel content width*: the panel's width less its left border and one cell of padding each
  side (3): 53 on the side, `W − 3` at full width (`examples.json` `panel_geometry`).
- *Rows* of the panel, top to bottom: G1, G2, G3 *this session* (the notices, newest first).
  The *cursor* is on one row. `<owner text>` is `@<handle>` or `no owner`; `<stage>` the
  stage's name or `no stage`; `<Ddd Mon D>` is `entries.day_label`; `<Mon D>` is
  `entries.mon_d`.
- *Label* of a row: `«<text>»` for a roadblock row or an entry target; otherwise the notice's
  text cut to 40 cells with `views.clip`.
- *Exact texts* (title `Notices`, severity `warning`, markup off, for the new ones):
  `<name> is no longer a listed board. Nothing was opened.`, `<name> is not open and not
  a listed board. Nothing was opened.` (E3-P0-14), `No longer on <board>:
  <label>`, `<label> is not drawn in the gantt`; the shipped switch refusals (title `Boards`)
  `<name>: its file is missing (<path>). Nothing was opened.` and `<name>: its file cannot be
  read (<path>). Nothing was opened.` (`examples.json` `jump.refusals`).

## 2. Source user stories

- **US-5801 (US-P0-1) — No notice is lost.** As the owner, I see that notices are waiting from
  a short counter on the status line. The counter takes no row.
- **US-5802 (US-P0-2) — Notices can be consulted.** As the owner, I press `y` and a panel on
  the right lists the session's notices: roadblocks without follow-up first, then follow-ups
  due today, then the other outcomes and warnings, newest first. `↵` takes me to the roadblock
  or task, on any board, and the panel stays open.
- **US-5803 (US-P0-3) — A toast takes no space.** As the owner, a notice shows as one line on
  the clock row for a few seconds, never as a box over my work. The start notice of batch 7
  becomes the counter and the tray's first group.

## 3. High-level requirements

### HLR-5801 — every notice is kept for the session
- **Traceability:** US-5801 · US-5802 · commission P0 · round «Todo notify … y todo resultado de
  la línea de estado … se guarda en la bandeja de la sesión» · interfaces P0.
- **Statement:** The system shall keep every `notify` call and every status-line outcome as a
  notice in a session tray of at most 1,000 notices, held in memory only, while every existing
  call keeps its call and the toolkit's notification list keeps what it holds today.
- **Validation:** `test` — the running app through `app.run_test` (notify from the main screen,
  a modal and a full screen; outcomes from real keys); an AST census of the call sites.
- **Numeric pass threshold:** all LLR-5801.n thresholds.
- **Acceptance test(s):** AT-5801.
- **Negative control:** record only `warning` notices → the `information` notice of AT-5801 is
  absent from the tray → TC-6601 RED.

### HLR-5802 — hostile notice text is kept and painted literally
- **Traceability:** US-5801 · US-5803 · HLR-401 · LLR-401.2 · HLR-5738 · LLR-5738.3/.4 ·
  brief "markup, control characters, very long".
- **Statement:** The system shall keep each notice's text in its one-line form, literal for
  markup-off calls, cut to 1,000 cells, and paint every toast row and panel row literally, cut
  in cells with `…` on a glyph boundary.
- **Validation:** `test` — pure formatters at layer 0; the running app's painted clock row and
  panel with the `examples.json` `hostile` messages.
- **Numeric pass threshold:** all LLR-5802.n thresholds.
- **Acceptance test(s):** AT-5802.
- **Negative control:** paint the toast through Textual's markup → `[LINK=http://e]x` raises
  `MarkupError` or `[b]bold[/b]` loses its brackets → TC-6607 RED.

### HLR-5803 — a notice says itself once, on one line of the clock row
- **Traceability:** US-5803 · verdict item 6 «una línea en la fila del reloj» · batch 7's
  objection «la dimensión del recuadro es amplia» · round «se va a los 6 segundos».
- **Statement:** The system shall paint no toast box and show each notice other than an
  outcome as one toast row, right-aligned on the toast seat of the screen on top, within the
  toast room, for 6 seconds, a newer notice replacing it on any screen of the stack.
  (R-E3-B8-4, E3-P0-1, E3-P0-2)
- **Validation:** `test` — the running app at 196×62, 194×29, 120×30, 118×30 and 80×24, on the
  main screen, modals, full screens and a stand-in for P2's Plan; painted rows read off the
  compositor; the toast clock replaced for the 6 s.
- **Numeric pass threshold:** all LLR-5803.n thresholds.
- **Acceptance test(s):** AT-5803.
- **Negative control:** let the toolkit paint its toast → a 60-cell box with the message
  appears over the board → TC-6622 RED.

### HLR-5804 — the counter on the status line
- **Traceability:** US-5801 · round «▲ 1 without follow-up · 9 new y notices … A 80 columnas se
  reduce a ▲1 · 9 y» · HLR-5671.
- **Statement:** The system shall draw the counter in its own cell span at the right end of the
  status line's row in the form its width allows, each part only while its count is above 0,
  beside the outcome and in no new row. (R-E3-B8-3)
- **Validation:** `test` — the pure counter and status-line formatters; the running app's
  painted status line at the five sizes.
- **Numeric pass threshold:** all LLR-5804.n thresholds.
- **Acceptance test(s):** AT-5804.
- **Negative control:** give the statusbar a fourth row for the counter → the board loses a
  row → TC-6627 RED.

### HLR-5805 — what "new" means
- **Traceability:** US-5801 · interfaces P0 `unseen()`/`mark_seen()` · brief "what new means
  (seen when the tray opens)".
- **Statement:** The system shall count a notice as new from its recording until the panel
  next opens, never counting an outcome or a notice recorded while the panel is open.
- **Validation:** `test` — the running app: notices before, during and after `y`.
- **Numeric pass threshold:** all LLR-5805.n thresholds.
- **Acceptance test(s):** AT-5805.
- **Negative control:** never mark notices seen → `7 new` stays after `y` → TC-6631 RED.

### HLR-5806 — the live groups across every board
- **Traceability:** US-5802 · round «se calculan de los datos de todos los tableros, no son
  avisos y no se pueden descartar» · HLR-5733 · LLR-5733.1 · LLR-5733.6 · LLR-2202.2.
- **Statement:** The system shall compute the roadblocks without follow-up and the follow-ups
  due today across every active board, read without writing, name each missing or unreadable
  board, and recompute them at defined moments.
- **Validation:** `test` — the pure group builder over the `examples.json` fixture lanes; the
  running app over boards in `tmp_path`; file bytes and mtimes.
- **Numeric pass threshold:** all LLR-5806.n thresholds.
- **Acceptance test(s):** AT-5806.
- **Negative control:** sort G1 by silent days → `o-e2` (4d) comes before `e1` (3d) →
  TC-6634 RED.

### HLR-5807 — the start notice becomes the start toast, the counter and the first group
- **Traceability:** US-5803 · batch 7's objection · round «El aviso de inicio del lote 7 (el
  recuadro grande) desaparece y queda como el primer grupo de la bandeja» · HLR-5731 ·
  LLR-5731.1–.3 · HLR-2708.
- **Statement:** The system shall replace incG4's start box with one start toast row at the
  same start moment, once per application run and never under the boards home, leaving the
  roadblocks to the counter and the panel's first group.
- **Validation:** `test` — the running app with one board, with the home, after `B`; the
  toolkit's notification list; the painted clock row.
- **Numeric pass threshold:** all LLR-5807.n thresholds.
- **Acceptance test(s):** AT-5807.
- **Negative control:** keep calling incG4's 60-s notice → a toolkit notification titled
  `3 roadblocks without follow-up` with timeout 60 exists → TC-6641 RED.

### HLR-5808 — `y` opens and closes the panel
- **Traceability:** US-5802 · verdict item 5 «y» · round «Va en el mapa de teclas (?) y en el
  contador, no en la barra» · HLR-2407 (the key law) · LLR-1603.2.
- **Statement:** The system shall bind `y` to open and close the panel on the main screen only,
  list it in the key map and the palette but not on the key bar, and receive it on Windows
  Terminal and on kitty with the kitty keyboard protocol and a latam layout.
- **Validation:** `test` — pilot key presses; the keymap seat; README; a parser probe of the
  delivered sequences (`evidence/e1-key-y-probe.txt`).
- **Numeric pass threshold:** all LLR-5808.n thresholds.
- **Acceptance test(s):** AT-5808.
- **Negative control:** bind `y` with priority → `y` in `MoveConfirm` opens the tray instead of
  confirming → TC-6647 RED.

### HLR-5809 — the panel's place
- **Traceability:** US-5802 · verdict item 4 «A · panel a la derecha» · round «56 columnas … Con
  menos de 120 columnas el panel ocupa toda la pantalla».
- **Statement:** The system shall place the open panel on the right, 56 columns wide above the
  statusbar, from 120 columns, and over the whole board area below 120 columns, keeping the
  statusbar whole and the board view live.
- **Validation:** `test` — widget regions in the running app at the five sizes and across a
  resize; the board frame at the narrowed width.
- **Numeric pass threshold:** all LLR-5809.n thresholds.
- **Acceptance test(s):** AT-5809.
- **Negative control:** dock the panel at full height → it lies over the right 56 cells of the
  clock row, the status line and the key bar → TC-6650 RED.

### HLR-5810 — the panel's content
- **Traceability:** US-5802 · round shots `open-196x62`, `open-80x24`, `walk-196x62` · LLR-5732.2
  (superseded here).
- **Statement:** The system shall draw the panel as a title row and the groups G1, G2, G3 in
  that order, each with its rule and rows in the exact texts below, the cursor row expanded.
- **Validation:** `test` — the pure panel formatter against `examples.json` `panel`; the
  running app's painted panel.
- **Numeric pass threshold:** all LLR-5810.n thresholds.
- **Acceptance test(s):** AT-5810.
- **Negative control:** list notices oldest first → the first G3 row is `09:12 • Ready …` →
  TC-6654 RED.

### HLR-5811 — moving in the panel
- **Traceability:** US-5802 · round «↑ ↓ recorren la bandeja … Mientras el panel está abierto, ↑↓
  y ↵ son de la bandeja, no del tablero» · commission «The tray rows take a click».
- **Statement:** The system shall move the tray cursor with `↑`/`↓`/`k`/`j` while the panel is
  open, keep the cursor row visible and on the same row across changes, take a click on a row
  as `↵`, and leave every other key to the board, closing the panel first below 120 columns.
  (E3-P0-3)
- **Validation:** `test` — pilot keys and clicks in the running app.
- **Numeric pass threshold:** all LLR-5811.n thresholds.
- **Acceptance test(s):** AT-5811.
- **Negative control:** let the arrows also move the board's selection → the selected task
  changes while the panel is open → TC-6662 RED.

### HLR-5812 — `↵` goes there, the panel staying open
- **Traceability:** US-5802 · round «↵ te lleva a lo que señala el aviso … aunque esté en otro
  tablero … el panel no se cierra» · shots `jump-*`, `other-196x62`.
- **Statement:** The system shall take `↵` on a row with a target to that roadblock, stage,
  entry or task, switching boards when it is on another one, and keep the panel open from 120
  columns. (E3-P0-3: below 120 LLR-5811.7 closes it after the jump)
- **Validation:** `test` — the running app over the fixture boards on disk.
- **Numeric pass threshold:** all LLR-5812.n thresholds.
- **Acceptance test(s):** AT-5812.
- **Negative control:** close the panel after the jump → the panel is hidden after `↵` →
  TC-6668 RED.

### HLR-5813 — a jump that cannot go is a refusal, never a crash
- **Traceability:** US-5802 · LLR-2202.2 (R-CI-1) · brief "an unreadable board per LLR-2202.2 →
  a refusal, never a crash".
- **Statement:** The system shall refuse a jump whose board is missing, unreadable or no longer
  registered, whose target is gone or not drawn, or whose row has no target, with the exact
  notice and no change beyond the refusal.
- **Validation:** `test` — the running app with a deleted board file, a mode-000 folder, a
  removed registry entry, a deleted entry/task, a stageless project; no traceback.
- **Numeric pass threshold:** all LLR-5813.n thresholds.
- **Acceptance test(s):** AT-5813.
- **Negative control:** open the target board with `Board.load` directly → a missing board is
  seeded and saved (a file appears) → TC-6670 RED.

## 4. Low-level requirements

### 4.1 Every notice is kept (HLR-5801)

- **LLR-5801.1 — Event.** When `notify` is called from any screen, the system shall record one
  notice with the call's severity, its source, its kept text, the open board's name, no target,
  and the time of the call.
  - Threshold: from the main screen, from `ProjectModal` and from the boards home, each of
    `notify("x", title="T", severity="error")`, a call with no title and no severity, and one
    with `severity="warning"` records exactly one notice (`error`/`information`/`warning`,
    source `T`/empty, text `x`, board `Desarrollo`, target none); the 191 call sites keep their
    calls and none passes `target` (`examples.json` `notify_census`: total 191, per file 154 and
    37, `passing_target` 0); 3/3 + 1/1.
  - *NC:* record only warnings → the `information` and `error` notices are absent: RED. (TC-6601)
- **LLR-5801.2 — Event.** When an outcome is put on the status line, the system shall record
  one notice of severity `outcome` with an empty source, the outcome's kept text and its undo
  flag.
  - Threshold: `>` on the gantt (a stage move) and `]` (a phase move) each record one `outcome`
    notice whose text equals the status line's outcome text without ` · u undo`, `undo` true;
    `u` records the undo's outcome with `undo` false; 3/3.
  - *NC:* record outcomes through `notify` (a toast) → the toolkit list grows by one: RED; or
    not record them → the tray lacks them: RED. (TC-6602)
- **LLR-5801.3 — Ubiquitous.** The system shall give an outcome the target of the selection on
  the real open board when it is recorded — the stage gantt's `("stage"|"entry", project,
  id)` or `("task", id)`, else the selected task — and no target while a lens is on or when
  nothing is selected.
  - Threshold: a phase move of `Pruebas de carga` records target `task` with its id and the open
    board's path; a stage-gantt entry selection records `entry` with project and entry ids;
    the same move inside a `#` lens records no target; 3/3.
  - *NC:* take `selected_task_id` inside a lens → the target names a task of another board:
    RED. (TC-6603)
- **LLR-5801.4 — Ubiquitous.** The system shall hand every `notify` call's message, title,
  severity, timeout and markup to the toolkit's notification list unchanged, as before this
  increment.
  - Threshold: after `notify("hello [b]world", title="T", severity="warning", timeout=6)` the
    toolkit list holds one notification with exactly those five values; with notifications
    enabled the toolkit's toast widget is mounted and its `render()` reads `T\nhello world`
    (`evidence/e1-toast-hidden-probe.txt`); 2/2.
  - *NC:* stop calling the toolkit → `app._notifications` is empty and the 361 shipped test reads
    of it fail: RED. (TC-6604)
- **LLR-5801.5 — Unwanted.** If a notice is recorded while the tray holds 1,000 notices, then the
  system shall drop the oldest notice and keep the 1,000 newest.
  - Threshold: 1,001 notify calls `n0 … n1000` leave 1,000 notices, newest `n1000`, oldest `n1`
    (`examples.json` `constants.notices_max`); 1/1.
  - *NC:* keep every notice → 1,001 notices: RED. (TC-6605)
- **LLR-5801.6 — Ubiquitous.** The system shall keep the tray in memory only, write no file for
  it, and start every application run with an empty tray.
  - Threshold: after 50 notices, `y`, `↓`, `y`, every file under HOME and the boards folder is
    byte- and mtime-identical to before the first notice; a second app on the same HOME starts
    with 0 notices and no `new` part; 2/2.
  - *NC:* persist the tray to `~/.taskboard/tray.json` → a new file exists: RED. (TC-6606)

### 4.2 Hostile notice text (HLR-5802)

- **LLR-5802.1 — Unwanted.** If a notice's message or title holds markup-like text and the call
  passed markup off, then the system shall keep and paint that text literally, brackets,
  backslashes and colons included.
  - Threshold: `examples.json` `hostile.markup_off.kept_text` equals the message; its toast rows
    equal `hostile.markup_off.toast.<w>` at the five widths, painted; the title `# [b]tag\n\x1b`
    gives source `# [b]tag` and row `hostile.title_hostile.toast_196`; no `MarkupError`; 3/3.
  - *NC:* parse the text with Textual's markup → `[LINK=http://e]x` raises: RED. (TC-6607)
- **LLR-5802.2 — Event.** When a notice arrives with markup on, the system shall keep the plain
  text Textual 8.2.8's content markup reads from the message.
  - Threshold: `hostile.markup_on_ok.kept_text` (`ok done`); `toasts.markup_on_literal.kept_text`
    equals its message; 2/2.
  - *NC:* keep the raw message → `[b]ok[/b] done`: RED. (TC-6608)
- **LLR-5802.3 — Unwanted.** If a markup-on message does not parse, then the system shall keep its
  raw text literally and raise nothing.
  - Threshold: `hostile.markup_on_bad.kept_text` equals the raw message; the app keeps running
    and the toast row paints; 1/1.
  - *NC:* let `MarkupError` propagate → the notify call raises: RED. (TC-6609)
- **LLR-5802.4 — Unwanted.** If a notice's message or title holds control characters, tabs or
  line breaks, then the system shall keep its one-line form.
  - Threshold: `hostile.controls.kept_text` (`a[31mred b · cd`), `hostile.crlf_lines.kept_text`,
    `one_line.report`; `hostile.only_controls.kept_text` is empty and its toast row is
    `hostile.only_controls.toast.80`; no kept text holds a C0/C1/DEL byte or a newline; 4/4.
  - *NC:* keep the newlines → the report toast has three lines: RED. (TC-6610)
- **LLR-5802.5 — Unwanted.** If the one-line form of a notice's message or title is wider than
  1,000 cells, then the system shall keep it cut to 1,000 cells with `…` as its last cell.
  (E3-P0-17: the source too)
  - Threshold: `hostile.long.kept_cells` 1000, ending `x…`; a 5,000-cell title gives a source of
    `hostile.long_title.source_cells` (1000) ending `hostile.long_title.source_tail` (`t…`); 2/2.
  - *NC:* keep 5,000 cells → `kept_cells` 5000: RED; cut only the text → the source is 5,000
    cells: RED. (TC-6611)
- **LLR-5802.6 — Unwanted.** If a toast row, a counter, a status line or a panel line is wider
  than its room, then the system shall cut it in display cells with `views.clip`, `…` as the last
  cell, never splitting a wide glyph.
  - Threshold: `hostile.wide_cut_by_room` (rooms 11–16: each row exactly its room in cells; a
    wide glyph that does not fit leaves a space); `panel_hostile_roadblock` lines are 53 cells;
    every `panel.*` line equals its content width; every glyph P0 paints (`▌ • ! ✗ ✓ ▲ ◇ ↑ ↓ ↵
    … · ─`) is 1 cell (`cell_len`) with East Asian Width `A`, `N` or `Na` (`examples.json`
    `glyph_widths`; E3-P0-13); 4/4.
  - *NC:* cut with `len()` → a row with `日本語` is wider than its room: RED; paint a 2-cell glyph
    such as `⚠️` → its `glyph_widths` entry is 2: RED. (TC-6612)

### 4.3 The toast row (HLR-5803)

- **LLR-5803.1 — Event.** When a notice other than an outcome is recorded while a screen is
  shown, the system shall show its toast row on the toast seat of the screen on top, its last
  cell in the screen's last column, for 6 seconds on the toast clock or until the screen is
  resized, then leave that row as it was before the toast. (R-E3-B8-4, E3-P0-1, E3-P0-7,
  E3-P0-9)
  - Threshold:
    - on the main screen at the five sizes the painted clock row equals
      `toasts.links_warning.painted_clock_row.<w>` (and `toasts.short_info…` at 196 and 80); 5/5;
    - on `ProjectModal`, on the boards home and on the `e` task form, at 80×24 and 196×62, the
      toast row (`toasts.links_warning.rows_off_main.<w>`) ends row `toast_seat.<size>.last_row`,
      and row `H − 3` and every cell of every form field equal the same frame with no notice; 6/6;
    - on a stand-in pushed `Screen` that yields `Ribbon` and `StatusRow` (P2's Plan seat,
      I-P0-3) at 196×62 the row ends its row `toast_seat.196x62.clock_row`; 1/1 (partial until
      P2's E5 runs it on `PlanView`);
    - at 6.0 s on the toast clock the row equals the clock row as painted with no notice
      (`clock.plain`), at 5.9 s it still holds the toast; 2/2;
    - a resize 196×62 → 80×24 while it shows → row `H − 3` at 80 equals the clock row with no
      notice, and the notice is still in the tray; 1/1;
    - an outcome (`]`) shows no toast row; 1/1.
  - *NC:* row `H − 3` on every screen → the toast covers `TextArea#f-urls` on `e`: RED; toast
    outcomes too → `]` paints `▌ ✓ …` on the clock row: RED; keep it 5 s → at 5.9 s the toast is
    gone: RED; keep it across a resize → at 80 the clock row still holds `▌`: RED. (TC-6613)
- **LLR-5803.2 — Ubiquitous.** The system shall paint the toast row as `▌ <glyph> <body>  · y `
  on the main screen and as `▌ <glyph> <body> ` on any other screen, with `<body>` as defined.
  (E3-P0-11)
  - Threshold: `toasts.*.rows.196` for the five cases (with and without source, markup on, three
    lines); `hostile.empty.toast.80` (`▌ ! Links  · y `); on `ProjectModal` and the boards home
    `toasts.links_warning.rows_off_main.<w>` at 196 and 80, and the start toast under a start-up
    modal `start_toast_fixture.row_196_off_main`; 6/6 + 3/3.
  - *NC:* drop the `  · y ` hint on the main screen → every row differs: RED; draw it on
    `ConfirmModal`, where `y` confirms → the row ends `· y `: RED. (TC-6614)
- **LLR-5803.3 — Ubiquitous.** The system shall give the toast row at most the toast room `R(W)`
  cells.
  - Threshold: `toast_room` at 196, 194, 120, 118, 80, 60, 40, 30, 24; with the two longest city
    names `toast_room_longest_cities`; the toast's first column is `toast_start_column.<w>`;
    the local time `12:34:56` stays painted at every width; 9/9 + 5/5 + 1/1.
  - *NC:* use `min(60, W // 2)` (the old toast width) → `toast_room.196` 60, not 123: RED; let
    it reach column 0 at 80 → the time is covered: RED. (TC-6615)
- **LLR-5803.4 — Unwanted.** If the toast row is wider than the toast room, then the system shall
  cut its body so the row fills the room, the fixed parts kept whole, and cut the whole row only
  when the room is narrower than the fixed parts and one cell.
  - Threshold: `toasts.links_warning.rows.120` (60 cells, `…  · y ` at its end),
    `start_toast.2.rows.*` whole at every width, `toast_tiny.30` and `toast_tiny.24`; 3/3.
  - *NC:* cut the whole row → the `· y` hint is lost at 120: RED. (TC-6616)
- **LLR-5803.5 — Event.** When a notice is recorded while a toast row shows on any screen of the
  stack, the system shall replace that toast row at once with the new one on the screen on top
  and count its 6 seconds from then. (E3-P0-2)
  - Threshold: notices A at t=0 and B at t=4 s → at 4 s the row is B's, at 9.9 s still B's,
    at 10 s gone; a notice on the main screen, then `ProjectModal` pushed and a refusal raised on
    it → the composited frame holds exactly one `▌` row (the modal's last row), and the main
    screen's clock row under the tint is as with no notice; 3/3 + 1/1.
  - *NC:* queue B after A → at 4 s the row is still A's: RED; one row per screen → the main
    screen's row stays painted under the modal (`evidence/e1-overlay-probe.txt:3`, two `▌`): RED.
    (TC-6617)
- **LLR-5803.6 — Ubiquitous.** The system shall paint the toast row's `▌` and glyph in the
  severity tone, the source in `hd`, the text in `ink`, `  · ` in `dim` and `y` bold `bright`,
  on `#1b2431`, with no accent.
  - Threshold: the painted spans of `toasts.links_warning.rows.196` carry `#fbbf24` on `▌`/`!`,
    `#c9d4e0` on `Links:`, `#e6edf3` on the text, bold `#e6edf7` on `y`, background `#1b2431`;
    error `✗` `#f43f5e`, information `•` `#8b98a5`, start `▲` `#f43f5e`; no span carries
    `#2dd4bf` (`constants.accent`); 4/4.
  - *NC:* paint `y` in the accent → an accent span on the clock row: RED. (TC-6618)
- **LLR-5803.7 — State.** While a toast row shows, the system shall keep every other cell of the
  screen painted as without it.
  - Threshold: at 196×62 and 80×24, the board region, the status line row, the key bar row and
    the clock row's cells left of `toast_start_column.<w>` equal the same frame with no notice;
    the board region keeps its height (`H − 3`); 2/2.
  - *NC:* mount the toast as a docked row in the default layer → the board loses a row: RED.
    (TC-6619)
- **LLR-5803.8 — Unwanted.** If a notice is recorded before any screen is shown, then the system
  shall record it and show no toast row, raising nothing.
  - Threshold: a registry load warning raised in `on_mount` before the first screen paints is in
    the tray, and no exception is logged; 1/1.
  - *NC:* query the screen unguarded → `ScreenStackError`: RED. (TC-6620)
- **LLR-5803.9 — Ubiquitous.** The system shall paint no cell of the toolkit's toast box on any
  screen.
  - Threshold: with notifications enabled, after a warning on the main screen, on a modal and on
    the home, no painted row holds the message outside the toast row, and every toolkit toast
    widget reports `visible` false (`evidence/e1-toast-hidden-probe.txt`); 3/3.
  - *NC:* drop the rule that hides the toolkit's toast → the message paints in a box: RED.
    (TC-6621, TC-6622)

### 4.4 The counter (HLR-5804)

- **LLR-5804.1 — Ubiquitous.** The system shall draw the counter in the form of its status line's
  content width.
  - Threshold: `counter.<w>.forms.*` at 196, 194, 120, 118, 80 (seven count cases each); on the
    fixture the running app paints `status_line.<w>.counter`; 5/5.
  - *NC:* one form at every width → `counter.80.forms.n1_m7` reads `▲ 1 without …`: RED. (TC-6623)
- **LLR-5804.2 — State.** While a part's count is 0, the system shall draw no text of that part:
  no `▲` part with no roadblock without follow-up, no `new` part with no new notice, and no `y`
  part while the tray holds no row or the counter is on a screen other than the main screen.
  (E3-P0-11)
  - Threshold: `counter.*.forms.n2_m0`, `n0_m7`, `n0_m0_rows` and `n0_m0_empty` (empty); on a
    stand-in pushed `Screen` yielding `Ribbon` and `StatusRow` the counter reads
    `counter_fixture.196.off_main` (partial until P2's E5 runs it on `PlanView`); 4/4 + 1/1.
  - *NC:* draw `▲ 0 without follow-up` → `n0_m7` differs: RED; draw `y notices` on the stand-in
    → it differs from `off_main`: RED. (TC-6624)
- **LLR-5804.3 — Ubiquitous.** The system shall draw the counter in its own span `#counter` on
  the status line's row, right-aligned at the end of the row's content, and leave `#statusline`
  its id and the outcome alone, drawn at the outcome room under the shipped outcome rule (its
  ` · u undo` whole), the statusbar kept at three rows. (R-E3-B8-3, E3-P0-4)
  - Threshold:
    - the painted row equals `status_line.<w>.line` and `line_long` at the five widths, and
      `no_counter_line` with `#counter` not displayed; 5/5 + 1/1;
    - `#statusline.render().plain` equals `status_line.<w>.statusline_render` (the outcome
      only), `#statusline`'s width `statusline_width`, `#counter`'s region `counter_span`, and
      the `#statusline` content width `outcome_room`, at the five widths; 5/5;
    - the statusbar region is 3 rows and the board region `H − 3` rows; 1/1;
    - the shipped exact reads of `#statusline.render()` (about 66 in 17 files, e.g.
      `tests/test_gantt_polish.py:628`) pass unchanged; 1/1.
  - *NC:* paint the counter inside `#statusline` → its render ends `y notices` and
    `test_gantt_polish.py:628` goes RED: RED; give the outcome the whole row → the counter is
    overwritten: RED; give the counter its own row → the board loses a row: RED. (TC-6625,
    TC-6627)
- **LLR-5804.4 — Ubiquitous.** The system shall paint `▲ <N>` bold `over`, ` without follow-up`
  `over`, ` · ` `frame`, `<M> new` bold `bright`, `y` bold `bright` and ` notices` `mut`, with no
  accent and no `soon` span.
  - Threshold: the painted spans of `status_line.196.counter`; 1/1.
  - *NC:* the `new` part in the accent (the prototype's) → an accent span: RED. (TC-6626)
- **LLR-5804.5 — Event.** When `N` or `M` or the tray's emptiness changes, the system shall
  repaint the counter on every screen of the stack at once. (E3-P0-7)
  - Threshold: a notice recorded while `ProjectModal` is open → the main screen's status row
    (painted under the modal) ends `counter_fixture.196.under_modal_one_more` before the modal
    closes; 1/1. On a stand-in pushed `Screen` yielding `Ribbon` and `StatusRow` (P2's Plan
    seat): its counter reads `counter_fixture.196.off_main` at mount and
    `counter_fixture.196.off_main_one_more` after a notice recorded while it is on top; 2/2
    (partial until P2's E5 runs them on `PlanView`).
  - *NC:* repaint only at the next outcome → it still reads `7 new`: RED; repaint only the main
    screen's counter → the stand-in still reads `7 new`: RED. (TC-6628)
- **LLR-5804.6 — Ubiquitous.** The system shall measure the cascade outcome's ladder (canon
  `LLR-5677.1`) against the outcome room of LLR-5804.3 less 9 cells, the room `#counter`'s span
  leaves `#statusline`, as `ribbon.outcome_room` computes it. (E3-P0-5)
  - Threshold: `status_line.<w>.ladder_room` (143, 83, 58 at 196, 118, 80 with the fixture
    counter) and `no_counter_ladder_room` (the shipped `W − 11`, `shipped_ladder_room`, with no
    counter) at the five widths; at 118×30 and 80×24 with a counter showing, a `+` cascade's
    `#statusline` text is the ladder's own rung fitted to `ladder_room` followed by ` · u undo`,
    never cut again by `format_outcome`; 5/5 + 2/2.
  - *NC:* keep `screen width − 11` → at 118 with the fixture counter the ladder sizes the text
    to 107 cells and the formatter cuts it with `…` at 83: RED. (TC-6675)

### 4.5 What "new" means (HLR-5805)

- **LLR-5805.1 — Ubiquitous.** The system shall count as new each notice recorded from `notify`
  since the panel last opened.
  - Threshold: the fixture session (`examples.json` `session`, 9 notices, 2 outcomes) gives
    `session.new_count` 7 with the panel never opened; notices raised under a modal count; 2/2.
  - *NC:* count every notice → 9: RED. (TC-6629)
- **LLR-5805.2 — Ubiquitous.** The system shall record an outcome as already seen.
  - Threshold: 20 phase moves with the panel closed leave `M` unchanged (`session.
    outcomes_seen_at_record`); 1/1.
  - *NC:* record outcomes unseen → `M` grows by 20: RED. (TC-6630)
- **LLR-5805.3 — Event.** When the panel opens, the system shall mark every kept notice seen.
  - Threshold: `y` on the fixture session → the counter reads `counter_fixture.<w>.after_y`
    (from `counter_fixture.<w>.session`) at 196 and 80, and still after `y` closes; 2/2.
  - *NC:* mark seen on close only → `7 new` while open: RED. (TC-6631)
- **LLR-5805.4 — State.** While the panel is open, the system shall record each new notice seen.
  - Threshold: a `notify` while the panel is open → the row is the first G3 row and `M` stays 0
    after closing; 1/1.
  - *NC:* record it unseen → `1 new` after closing: RED. (TC-6632)

### 4.6 The live groups (HLR-5806)

- **LLR-5806.1 — Ubiquitous.** The system shall list in G1 every open roadblock without follow-up
  of every active board's unarchived projects, in the canon order.
  - Threshold: the fixture gives `live.silent` (`e1` 3d Desarrollo, `o-e2` 4d Operación, `g-e1`
    2d Operación); the open board is read as held in memory (behind a lens, the real board);
    an archived project's silent roadblock is not listed; 3/3.
  - *NC:* read only the open board → `o-e2` and `g-e1` absent: RED. (TC-6633, TC-6634)
- **LLR-5806.2 — Ubiquitous.** The system shall list in G2 every open roadblock whose follow-up
  date is TODAY, in the canon order.
  - Threshold: `live.due_today` (`e3`); on 2026-12-19 `e3` moves to G1 (`live.
    day_change_2026_12_19`) and the counter reads `counter_fixture.196.day_change_2026_12_19`;
    2/2.
  - *NC:* list a roadblock due tomorrow → G2 gains a row: RED. (TC-6635)
- **LLR-5806.3 — Unwanted.** If an active board's file is missing, unreadable, not a regular file
  or cannot be checked, then the system shall add to G1 one row `<name>: file missing` or
  `<name>: file unreadable` after G1's roadblock rows, never opening a path that is not a regular
  file, and go on with the other boards.
  - Threshold: `live.bad` (`Calidad: file unreadable`, `Legal: file missing`); a mode-000 folder's
    board reads `file unreadable` (POSIX), and so does a board whose `Path.stat` raises
    `PermissionError` (every OS, windows-latest included; E3-P0-12); a FIFO is never opened
    (2 s); no traceback; 4/4.
  - *NC:* skip bad boards silently → the two rows are absent: RED. (TC-6636)
- **LLR-5806.4 — Event.** When the start moment of LLR-5807.1 comes, when the panel opens, when
  another board is opened and when the date changes, the system shall read every active board
  again for the live groups without writing, seeding, quarantining or creating any file.
  - Threshold: after each of the four events every board file, `boards.json` and folder listing
    is byte-, mtime- and name-identical (`live.files_unchanged`); a board file edited on disk
    between two `y` presses is reflected at the second; at each event every other active board
    is read through incG4's `read_board_quiet` at most once (a call spy; R-E3-B8-8); 4/4 + 1/1 +
    4/4.
  - *NC:* read other boards through `Board.load` → the missing Legal board is seeded: RED; read
    only at start → the edit is not reflected: RED. (TC-6637)
- **LLR-5806.5 — Event.** When the open board is repainted after a change once the start moment
  of LLR-5807.1 has passed, the system shall recount the open board's roadblocks from the board
  as held in memory, keeping the other boards' groups from their last read.
  - Threshold: `E` writes a follow-up with `next` on `e1` → at that repaint the counter reads
    `counter_fixture.196.after_followup_on_e1` (`live.after_followup_on_e1`), and the other
    boards' files are not read again (read count unchanged); 2/2.
  - *NC:* recount only on `y` → `▲ 3` stays: RED. (TC-6638)
  - Threshold (E5, E5-B8-1): a repaint after no change recounts nothing — the board as last
    counted is held as its object, its write count (`Board.writes`, bumped by every `save` and
    `save_atomic`, a failed one included), TODAY and each project's identity, archive flag and
    entry list (the team sync changes those without a write); a spy on the recount counts 0
    across 20 cursor keys, a view switch and a typed `E` line, and exactly 1 at the repaint
    after the `E` write; a cursor repaint on the 20 × 420 board (20 projects × 20 open
    roadblocks + 400 other entries) stays within 1 ms of the base repaint, best of 5; 2/2.
  - *NC:* recount at every repaint (the E4 tree) → 20 recounts on the cursor keys: RED.
    (TC-E5-B8-1)

### 4.7 The start notice folded (HLR-5807)

- **LLR-5807.1 — Event.** When the start moment comes and N is at least 1, the system
  shall show the start toast row for 6 seconds as LLR-5803.1 shows a toast row.
  - Threshold: the fixture at 196×62 started from the home with `enter` paints
    `start_toast_fixture.row_196` at the end of the clock row; with one silent roadblock
    `start_toast.1.rows.196`; at 80×24 `start_toast.2.rows.80` whole; 3/3.
  - *NC:* show it at mount under the home → a start toast exists while the home is up: RED.
    (TC-6639)
- **LLR-5807.2 — Ubiquitous.** The system shall record no notice for the start toast and hand
  nothing to the toolkit's notification list for it.
  - Threshold: after the fixture start the tray holds 0 notices, the counter reads
    `counter_fixture.196.start_empty_tray`, the toolkit list holds no notification titled
    `… without follow-up` and none with timeout 60; 3/3.
  - *NC:* keep incG4's `notify(..., timeout=60)` → a toolkit notification titled
    `3 roadblocks without follow-up`: RED. (TC-6640, TC-6641)
- **LLR-5807.3 — Unwanted.** If no active board holds a roadblock without follow-up at the start
  moment, then the system shall show no start toast, even when a board is missing or unreadable.
  - Threshold: the fixture with only the Calidad and Legal bad boards → no start toast; the
    counter reads `counter_fixture.196.only_bad_boards` (the two bad rows); 2/2.
  - *NC:* toast for bad boards alone → a start toast exists: RED. (TC-6642)

### 4.8 The key `y` (HLR-5808)

- **LLR-5808.1 — Event.** When `y` is pressed on the main screen with no screen pushed over it, no
  one-line strip open and the panel closed, the system shall open the panel.
  - Threshold: `y` at 196×62 and 80×24 → the panel is displayed with the cursor on its first row;
    2/2.
  - *NC:* leave `y` unbound → nothing opens: RED. (TC-6643)
- **LLR-5808.2 — Event.** When `y` or `esc` is pressed on the main screen while the panel is open
  and no one-line strip is open, the system shall close the panel and give the board view its
  width back.
  - Threshold: `y` then `y`, and `y` then `esc`, each leave the panel hidden and the board region
    `W` wide; `esc` with a focused project keeps the focus (the panel takes that `esc`); 3/3.
  - *NC:* let `esc` reach the board first → the focus is cleared and the panel stays: RED.
    (TC-6644)
- **LLR-5808.3 — State.** While a screen is pushed over the main screen or a one-line strip is
  open, the system shall leave `y` to that screen or strip and neither open nor close the panel.
  - Threshold: `y` in `MoveConfirm` confirms; `y` in `ConfirmModal` (Delete task) confirms and
    the panel stays closed (E3-P0-11); `y` typed in a form's input and in the `d` strip types
    `y`; `y` under the home, the agenda `A`, the list `N`, `@`, `%`, `n` and `R` leaves the
    panel as it was; 4/4.
  - *NC:* bind `y` with priority → `MoveConfirm`'s `y` opens the tray: RED. (TC-6645, TC-6647)
- **LLR-5808.4 — Ubiquitous.** The system shall list `y` `Notices` in the `?` key map's global
  keys, in the palette and in the README's `## Keys` table, never on the key bar. (R-E3-B8-2)
  - Threshold: one KEYMAP row `examples.json` `keys.new_row` (`keymap_len_after` 74); the key bar
    plain text is unchanged in both layers at 196, 118 and 80; `?` pins `y Notices` among the
    global keys, visible without scrolling at 80×24 and 196×62 (LLR-1603.2); the README's
    `## Keys` table (restored by PR #12 on `main`, merged into batch 8 after it lands) holds
    `keys.readme_row`, its `H` row reads `keys.readme_h_row_fix.to` where it read `.from`, and
    the shipped guard `test_the_readme_keybinding_table_matches_the_seat` passes unchanged (not
    re-baselined); 4/4.
  - *NC:* `bar=True` → the key bar text changes: RED. (TC-6646)
- **LLR-5808.5 — Ubiquitous.** The system shall receive `y` as the key `y` from the Windows driver
  and from the kitty keyboard protocol's sequences with the latam layout.
  - Threshold: `evidence/e1-key-y-probe.txt`: the plain byte (Windows Terminal's `uChar` and a
    legacy xterm) and the kitty forms `CSI 121 u`, `CSI 121;;121 u`, `CSI 121;1;121 u` each give
    key `y`, and shift gives `Y` (not bound); 4/4 + 1/1.
  - *NC:* bind `Y` → the parser's `y` does not open the panel: RED. (TC-6648)

### 4.9 The panel's place (HLR-5809)

- **LLR-5809.1 — State.** While the panel is open and the screen is at least 120 columns wide, the
  system shall place it on the right, 56 columns wide and `H − 3` rows high, with the board view
  `W − 56` columns wide and repainted at that width.
  - Threshold: `panel_geometry.196x62`, `194x29`, `120x30` (panel x, width, height; board width
    140, 138, 64); the board frame equals the shipped render at the board width; the statusbar
    keeps `W` columns and its 3 rows; `?` opened with the panel open at 196×62 sizes its
    legend for the board's 140 columns on every view, the gantt's way (`action_legend` reads
    `#board`; E3-P0-18); 3/3 + 1/1.
  - *NC:* dock at full height → the panel's region reaches row `H − 1`: RED. (TC-6649, TC-6650)
- **LLR-5809.2 — State.** While the panel is open and the screen is narrower than 120 columns, the
  system shall give the panel the whole width of the board area and hide the board view.
  - Threshold: `panel_geometry.119x30`, `118x30`, `80x24` (content 116, 115, 77); the statusbar
    whole; closing shows the board view at `W`; 3/3.
  - *NC:* keep the 56-column panel at 80 → content 53: RED. (TC-6651)
- **LLR-5809.3 — Event.** When the screen is resized across 120 columns while the panel is open,
  the system shall move the panel between the side and the whole width at that resize.
  - Threshold: 196×62 → 100×30 → 196×62 with the panel open: `panel_geometry.100x30` (whole
    width, content 97), then `panel_geometry.196x62` again (side, board width 140); 2/2.
  - *NC:* decide side or full only at open → after 196→100 the panel stays 56 wide: RED. (TC-6652)

### 4.10 The panel's content (HLR-5810)

- **LLR-5810.1 — Ubiquitous.** The system shall draw the panel's first row as `NOTICES` and, at
  its right end, `↑↓ ↵ go · y esc close`, the right part dropped when both do not fit.
  - Threshold: `panel.196x62.lines_cursor_0[0]` and `panel.80x24.lines_cursor_0[0]`; 2/2.
  - *NC:* omit `esc` → the row differs: RED. (TC-6653)
- **LLR-5810.2 — Ubiquitous.** The system shall draw the groups G1, G2, G3 in that order, each
  headed by its rule `WITHOUT FOLLOW-UP <N>`, `FOLLOW-UP DUE TODAY <N>`, `THIS SESSION <K> ·
  newest first` (`views._frame_rule`), a group with no row left out, and `  no notices this
  session` when no group has a row.
  - Threshold: `panel.196x62.lines_cursor_0` (rules at lines 1, 11, 14), `panel.196x62.rows`
    order, `panel_empty.53`; 3/3.
  - *NC:* list notices oldest first → the first G3 row is `09:12 • Ready …`: RED. (TC-6654)
- **LLR-5810.3 — Ubiquitous.** The system shall draw a roadblock row as `▲ <text>` with `<N>d
  silent` at the right end (G1) or `◇ <text>` with `follow-up today` (G2), then
  `  <owner text> · <stage> · <project> · <board>`, and a bad-board row as `<name>: <state>`.
  - Threshold: `panel.196x62.lines_cursor_0[2:11]` and `[12:14]`; `panel_hostile_roadblock`;
    2/2.
  - *NC:* print `@None` for no owner → the Soporte row differs: RED. (TC-6655)
- **LLR-5810.4 — Ubiquitous.** The system shall draw a notice row as `<at> <glyph> <source>
  <text>` (two spaces after a non-empty source), `<at>` being `HH:MM` for a notice of TODAY and
  `<Mon D> HH:MM` for an earlier day.
  - Threshold: `panel.196x62.lines_cursor_0[15:]`, `panel_other_day_row`; 2/2.
  - *NC:* always `HH:MM` → the Dec 17 row lacks `Dec 17`: RED. (TC-6656)
- **LLR-5810.5 — State.** While the cursor is on a row, the system shall draw it expanded: a
  roadblock row adds `  last note <Ddd Mon D> · follow-up was due <Ddd Mon D>` (G1) or
  `  last note <Ddd Mon D>` (G2); a notice row wraps its source and text (Rich `Text.wrap`) in up
  to 4 lines, the fourth ending `…` when more is left, then the board's name followed by
  ` · ↵ goes there` when it has a target.
  - Threshold: `panel.196x62.lines_cursor_0[2:5]`, `panel.196x62.lines_cursor_report`,
    `panel_long_cursor_row`; 3/3.
  - *NC:* never expand → the report row stays one line: RED. (TC-6657)
- **LLR-5810.6 — State.** While the status line shows an outcome with its undo suffix, the system
  shall end that outcome's row with ` · u undo`, whole, and no other row.
  - Threshold: `panel.196x62.lines_cursor_0[18]` ends ` · u undo`; the `10:05` outcome row does
    not; after `u`, and after a board switch clears the status line (`_clear_outcome`), no row
    carries it — the mark is read from `#statusline`'s outcome at paint time, never stored
    (E3-P0-10); 3/3 + 1/1.
  - *NC:* put ` · u undo` on every outcome → the `10:05` row carries it: RED. (TC-6658)
- **LLR-5810.7 — Ubiquitous.** The system shall paint the cursor row on `#1b2431`, G1's rule and
  `▲`/`<N>d silent` in `over`, G2's in `amber`, rows in `ink`, second lines in `mut`, the
  expanded detail and the empty line in `dim`, the title bold `bright`, and no accent.
  - Threshold: spans of the painted panel at 196×62; no `#2dd4bf`; 1/1.
  - *NC:* cursor on the accent → an accent span: RED. (TC-6659)
- **LLR-5810.8 — Unwanted.** (E5, E5-B8-5) If the panel's content width is narrower than a row
  needs — a pane of 18 columns or fewer — then the system shall draw every line exactly the
  content width, cut to what fits, and raise nothing.
  - Threshold: content widths 1 to 40, the fixture's live groups, the session's notices and one
    from the day before, the cursor on each row in turn → no exception, every line exactly the
    width; 1/1.
  - *NC:* the notice's wrap room unclamped → `ValueError` at content width 8 (a today notice)
    and 15 (yesterday's): RED. (TC-E5-B8-5)

### 4.11 Moving in the panel (HLR-5811)

- **LLR-5811.1 — Event.** When `↓`/`j` or `↑`/`k` is pressed while the panel is open, the system
  shall move the tray cursor one row down or up, stopping at the last and first rows, and leave
  the board's selection where it is.
  - Threshold: from row 0, 20 × `↓` stops at `panel.196x62.last_row` (14); `↑` from 0 stays 0;
    the selected task and `stage_sel` are unchanged; 3/3.
  - *NC:* wrap around → `↓` on the last row goes to row 0: RED. (TC-6660, TC-6662)
- **LLR-5811.2 — Event.** When the panel opens, the system shall put the cursor on the first row
  and the list at its top.
  - Threshold: open, `↓ ↓`, close, open → cursor 0 and `visible_cursor_0` painted; 1/1.
  - *NC:* keep the last cursor → row 2: RED. (TC-6661)
- **LLR-5811.3 — State.** While the cursor row's lines do not all fit below the title row, the
  system shall scroll the list just enough to show all of them, keeping the title row first.
  - Threshold: `panel.80x24.visible_cursor_last`, `panel.194x29.visible_cursor_report`; 2/2.
  - *NC:* scroll the title away → the first painted row is not `NOTICES`: RED. (TC-6663)
- **LLR-5811.4 — Event.** When the rows change while the panel is open, the system shall keep the
  cursor on the same notice or roadblock if it is still listed, else on the row of the same
  index, clamped to the last row.
  - Threshold: cursor on the `Capture` notice, a new notice arrives → the cursor is still on
    `Capture` (one row lower); a follow-up removes the cursor's roadblock → the cursor takes the
    next row; 2/2.
  - *NC:* keep the index → the cursor moves to another notice: RED. (TC-6664)
- **LLR-5811.5 — Event.** When a panel row is clicked, the system shall put the cursor on it and
  act as `↵` on it.
  - Threshold: a click on the `Falta acceso VPN` row's second line → cursor row 1 and the jump of
    `jump.support_o_e2`; a click on the title or a rule does nothing; 2/2.
  - *NC:* select on click without the jump → the board stays Desarrollo: RED. (TC-6665)
- **LLR-5811.6 — State.** While the panel is open on a screen at least 120 columns wide, the
  system shall run every key other than `↑`/`↓`/`k`/`j`, `↵`, `esc` and `y` as it runs with the
  panel closed, the panel staying open. (E3-P0-3: scoped to the side panel)
  - Threshold: at 196×62 `3`, `4`, `a`, `e`, `]`, `F` act on the board with the panel open, the
    board view repaints at its narrowed width, and the panel is still open after each; `E`
    mounts its strip under the board, 140 wide; 2/2 + 1/1.
  - *NC:* swallow every key while open → `3` does not switch the view: RED. (TC-6666)
- **LLR-5811.7 — Event.** When an action other than the tray's own (`tray`, `cursor`,
  `focus_exit`) runs while the panel is open on a screen narrower than 120 columns, the system
  shall close the panel — after the jump for `↵` (`details`), before the action for every other
  one. (E3-P0-3)
  - Threshold, at 80×24 and 118×30:
    - `E` with the panel open → the panel hidden, the `E` strip `W` columns wide, focused, and
      the cell under its first column the strip's (`get_widget_at`); 2/2;
    - `a` → the panel hidden under the task form; 1/1;
    - `↵` on row 0 → the panel hidden, the gantt shown with `jump.portal_e1`; 1/1;
    - `↵` on a row whose target is on the missing Legal board (LLR-5813.1's case) → its refusal
      and the panel still open; 1/1.
  - *NC:* run the action with the panel open → the strip lies under the full-width panel
    (`get_widget_at(1, 0)` is `#tray`: `e3-review.md`, check 5) and swallows typed text: RED;
    close before `details` → `↵` opens the task details instead of jumping: RED. (TC-6676)

### 4.12 `↵` goes there (HLR-5812)

- **LLR-5812.1 — Event.** When `↵` is pressed while the panel is open on a row whose target is an
  entry or a stage, the system shall leave any lens, open the target's board when it is another
  one, show the gantt, focus the target's project, select the entry or stage, and keep the
  cursor on that row, the panel staying open from 120 columns (LLR-5811.7 below; E3-P0-3).
  - Threshold, at 196×62: row 0 → `jump.portal_e1`; row 1 → `jump.support_o_e2` (the board
    switches to Operación; the switch's shipped writes only); inside a `#` lens → the lens is
    left first; the panel stays open; 4/4.
  - *NC:* close the panel after the jump → the panel is hidden: RED. (TC-6667, TC-6668)
- **LLR-5812.2 — Event.** When `↵` is pressed while the panel is open on a row whose target is a
  task, the system shall open the target's board when it is another one and select the task as
  the details view's link jump does, the panel staying open from 120 columns (LLR-5811.7 below).
  - Threshold: the `11:15` outcome row → `t-carga` selected on Desarrollo; an archived target →
    the shipped `… is archived — v shows it` notice; 2/2.
  - *NC:* skip the board switch → the selection stays on the open board: RED. (TC-6669)

### 4.13 Refusals (HLR-5813)

- **LLR-5813.1 — Unwanted.** If the target's board file is missing, unreadable or cannot be
  checked (LLR-2202.2), or its start fails, then the system shall give the shipped switch
  refusal, keep the open board, its view and the panel, write no file and raise nothing.
  - Threshold: a target on Legal (missing) → `jump.refusals.missing` (path placeholder resolved);
    a board in a mode-000 folder → `jump.refusals.unreadable_template`; no file created; 3/3.
  - *NC:* open it through `Board.load` → `legal.json` is created: RED. (TC-6670)
- **LLR-5813.2 — Unwanted.** If the target's board is not registered and is not the open board,
  then the system shall refuse the jump with `<name> is no longer a listed board. Nothing
  was opened.`, or with `<name> is not open and not a listed board. Nothing was opened.`
  when it is the unlisted board this run was opened on (`--open`), and change nothing else.
  (E3-P0-14)
  - Threshold: `jump.refusals.unregistered` after removing `Archivo` from the registry; an
    `--open` board left through `B` → `jump.refusals.unlisted_template` with its label; the
    target's path is matched to the registry by `boards._key` — one spelling per file:
    absolute, resolved, case-normalised on Windows (E5-B8-4; was `Path` equality) — so a
    relative `--open` path and the registry's absolute one name the same board (on
    windows-latest a path that
    differs only in letter case names the same entry); 3/3.
  - *NC:* look the board up by name → a renamed board is opened: RED; say "no longer a listed
  board" for the `--open` board → untrue, RED; compare path strings → on Windows `C:\Boards\x.json`
    and `c:\boards\X.json` miss: RED. (TC-6671) Compare spellings by `Path` equality (the E4
    tree) → a target recorded under a relative `--open` path is refused as "no longer a listed
    board" from another board: RED. (TC-E5-B8-4)
- **LLR-5813.3 — Unwanted.** If the target's project, entry, stage or task is no longer on its
  board, then the system shall say `No longer on <board>: <label>` and leave the selection
  unchanged.
  - Threshold: `jump.refusals.gone_roadblock`, `gone_notice`, `gone_notice_long`; 3/3.
  - *NC:* call the shipped task jump unguarded → it returns silently and nothing is said: RED.
    (TC-6672)
- **LLR-5813.4 — Unwanted.** If the gantt does not draw the target entry or stage after the jump,
  then the system shall say `<label> is not drawn in the gantt` and keep the board's own
  selection.
  - Threshold: `jump.globex_g_e1_not_drawn` (a roadblock of the stageless Portal Globex); 1/1.
  - *NC:* say nothing → no notice: RED. (TC-6673)
- **LLR-5813.5 — Unwanted.** If `↵` is pressed on a row with no target, then the system shall
  change no view, board, selection or panel state and record no notice.
  - Threshold: `↵` on `Calidad: file unreadable` and on the `12:20 Capture` notice → the frame and
    the tray are identical before and after; 2/2.
  - *NC:* say `Nothing to go to` → a notice is recorded: RED. (TC-6674)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test(size=…, notifications=True)` unless said)
over the `examples.json` fixture boards written into `tmp_path` and registered in a temporary
HOME (the suite's `conftest.py`), pressing real keys; TODAY and the clock are frozen as
`examples.json` `today`/`now` (`date` in `taskboard.app`/`entries`, `ribbon.datetime`, and the
toast's clock). Painted rows are read off the compositor (`render_strips`).

- **AT-5801** — notices from the main screen, a modal and the home, outcomes from `]`, `>` and `u`
  are all in the tray with their fields; the census is 191/0; 1,001 notices keep 1,000; no file
  is written and a second app starts empty. Covers HLR-5801, LLR-5801.1–.6.
- **AT-5802** — the `examples.json` `hostile` messages through `notify` (markup off and on) paint
  their toast rows at the five widths and their panel rows, literally, with no traceback.
  Covers HLR-5802, LLR-5802.1–.6.
- **AT-5803** — at the five sizes a warning paints `toasts.links_warning.painted_clock_row.<w>`
  and nothing else changes; it is gone at 6 s on the toast clock and at a resize; a second
  notice replaces it; on a modal, the home and the `e` form it ends row `H − 1` with no `· y`
  hint and covers no field; across the stack one `▌` row paints; no toolkit toast cell paints.
  Covers HLR-5803, LLR-5803.1–.9.
- **AT-5804** — the fixture at the five sizes paints `status_line.<w>.line` after `]` on `Pruebas
  de carga`, with `#statusline` rendering only the outcome and `#counter` in its own span;
  counts at 0 drop their parts; a notice under a modal updates the counter; a `+` cascade at
  118 and 80 fits beside the counter. Covers HLR-5804, LLR-5804.1–.6.
- **AT-5805** — 7 notify notices and 2 outcomes give `7 new`; `y` clears it; a notice while open
  stays seen. Covers HLR-5805, LLR-5805.1–.4.
- **AT-5806** — the fixture's panel lists `live.silent`, the two bad rows and `live.due_today`;
  `E` writes a follow-up on `e1` and `▲ 3` becomes `▲ 2`; files untouched. Covers HLR-5806,
  LLR-5806.1–.5.
- **AT-5807** — a registry start through the home: no start toast under the home, after `enter`
  `start_toast_fixture.row_196` for 6 s, none after `B`/`enter`; the tray is empty and the toolkit
  list has no start notice. Covers HLR-5807, LLR-5807.1–.3.
- **AT-5808** — `y` opens, `y`/`esc` close; `y` under the home, in `MoveConfirm` and in a strip
  belongs to them; `?` and the palette list `y Notices`; the key bar is unchanged. Covers
  HLR-5808, LLR-5808.1–.5.
- **AT-5809** — the panel's regions at 196×62, 194×29, 120×30, 118×30, 80×24 and across a resize.
  Covers HLR-5809, LLR-5809.1–.3.
- **AT-5810** — the painted panel at 196×62 and 80×24 equals `panel.*.visible_cursor_0`, then
  `visible_cursor_report` after `↓` to the report row. Covers HLR-5810, LLR-5810.1–.7.
- **AT-5811** — arrows and `j`/`k` walk the rows and stop at the ends; scrolling at 80×24; a new
  notice keeps the cursor; a click jumps; `3` still switches the view at 196×62 with the panel
  open; at 80×24 `E` closes the panel and its strip shows at full width, and `↵` closes it after
  the jump. Covers HLR-5811, LLR-5811.1–.7.
- **AT-5812** — `↵` on rows 0 and 1 and on the `11:15` outcome reaches `jump.*` with the panel
  open at 196×62. Covers HLR-5812, LLR-5812.1–.2.
- **AT-5813** — jumps to a missing board, a locked board, an unregistered board, an `--open`
  board left, a deleted entry, the stageless Globex roadblock and a row with no target: the
  exact refusals, no file, no traceback. Covers HLR-5813, LLR-5813.1–.5.

## 6. Slice of functions to change (verified at file:line on `c9fe665`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | tray.py (new) | constants `NOTICES_MAX`, `NOTICE_TEXT_MAX`, `TOAST_SECONDS`, `TOAST_MIN`, `PANEL_W`, `PANEL_SIDE_MIN`, `WRAP_LINES`; `Target`, `Notice`, `LiveRow`, `LiveGroups` | new: the shapes of I-P0-2 (`Target` in the conductor's order, E3-P0-15) | LLR-5801.1–.5, LLR-5806.1–.3 |
| 2 | tray.py | `one_line(text)`, `kept_text(message, markup)`, `source_of(title)` | new pure: one-line form, markup-on plain or raw, 1,000-cell cut of the text and the source (E3-P0-17) | LLR-5802.1–.5 |
| 3 | tray.py | `Tray` (`record`, `unseen`, `mark_seen`, `notices`) | new: the session list, cap, seen flags; no stored undo mark (`clear_undo` removed, E3-P0-10) | LLR-5801.5, LLR-5805.1–.4 |
| 4 | tray.py | `live_groups(lanes, today)` | new pure: G1, G2, bad rows over incG4's lanes (`notice_lanes`, every other board through `read_board_quiet` once, R-E3-B8-8), canon order | LLR-5806.1–.3 |
| 5 | tray.py | `toast_room(width, clock_cells)`, `toast_row(severity, source, text, room, main)`, `start_toast_row(n, room, main)` | new pure: room, fixed parts, cut; the `y` hint only when `main` (E3-P0-11) | LLR-5803.2–.4, LLR-5807.1 |
| 6 | tray.py | `panel_lines(live, notices, cursor, width, today, undo_notice)` | new pure: title, rules, rows, expansion, row map | LLR-5810.1–.7, LLR-5802.6 |
| 7 | tray.py | `NoticeLine(Static)` | new widget: the toast row overlay on a screen (its own layer, docked on the toast seat — two rows up on a screen holding a `Ribbon`, the last row otherwise —, right-aligned, its deadline on `_tray_clock`, replaced in place, ended by a resize or by a row on another screen) | LLR-5803.1, .5–.8 |
| 8 | tray.py | `TrayPanel(Widget)` | new widget: paints `panel_lines` (the undo mark read from `#statusline` at paint, E3-P0-10), scroll window, click → row | LLR-5809.1–.3, LLR-5810.6, LLR-5811.3, .5 |
| 9 | ribbon.py | new `format_counter(n, m, y_part, width)`, `outcome_room(content_width, counter_cells)`, `Counter(Static)`, `StatusRow(Horizontal)`; `StatusLine` unchanged | counter forms and tones; the counter's own span `#counter` beside `#statusline` in one row (R-E3-B8-3); the one outcome room (E3-P0-5) | LLR-5804.1–.6 |
| 10 | app.py | `TaskboardApp.CSS` (`app.py:3022`); class attribute `_tray_clock = time.monotonic` beside `_report_clock` (`app.py:3036`) | `Toast { visibility: hidden; }`; the toast clock seam (E3-P0-12) | LLR-5801.4, LLR-5803.1, LLR-5803.9 |
| 11 | app.py | `TaskboardApp.__init__` (`app.py:3038`) | tray, panel state, cursor, live-group cache | LLR-5801.6, LLR-5806.4–.5 |
| 12 | app.py | `TaskboardApp.compose` (`app.py:3200`) | `StatusRow#statusrow` (holding `StatusLine#statusline` and `Counter#counter`) in place of `StatusLine#statusline`; yield `TrayPanel` (hidden) after the statusbar | LLR-5804.3, LLR-5809.1–.2 |
| 13 | app.py | new `TaskboardApp.notify` | `super().notify(...)` first, unchanged (E3-P0-8); then record, the counter, `_show_toast` | LLR-5801.1, .4, LLR-5802.*, LLR-5803.1, .5, .8, LLR-5805.4 |
| 14 | app.py | new `TaskboardApp._show_toast(row_for)` | ends the toast row on every screen of the stack, then shows one on the top screen's toast seat, the `y` hint only on the main screen (R-E3-B8-4, E3-P0-1, E3-P0-2, E3-P0-11) | LLR-5803.1, .2, .5, .8, LLR-5807.1 |
| 15 | app.py | `TaskboardApp.say_outcome` (`app.py:3952`) | record the outcome (seen, target per LLR-5801.3); no undo mark stored | LLR-5801.2–.3, LLR-5805.2 |
| 16 | app.py | `TaskboardApp._notify_followups` (`app.py:3528`); delete `followup_notice_lines` (`1112`), `toast_content_width` (`1082`), `START_NOTICE_MAX`, `NOTICE_FOOTER` (`1022-1023`) | the start toast and the first live read; incG4's box removed | LLR-5807.1–.3, LLR-5806.4 |
| 17 | app.py | new `TaskboardApp.action_tray` | open/close, mark seen, re-read, place | LLR-5808.1–.2, LLR-5805.3, LLR-5811.2 |
| 18 | app.py | `TaskboardApp.check_action` (`app.py:3147`) | `tray` only on the main screen with no strip | LLR-5808.3 |
| 19 | app.py | new override `TaskboardApp.run_action` (Textual 8.2.8 `App.run_action`, `textual/app.py:4223`) | below 120 columns with the panel open: any action but `tray`, `cursor`, `details`, `focus_exit` closes the panel, then runs as shipped (E3-P0-3) | LLR-5811.7 |
| 20 | app.py | `TaskboardApp.action_cursor` (`4440`), `action_details` (`6702`), `action_focus_exit` (`6420`) | divert to the tray while the panel is open | LLR-5811.1, LLR-5812.*, LLR-5808.2 |
| 21 | app.py | new `TaskboardApp._tray_jump(row)` | lens, the registry entry by `boards._key` (E5-B8-4; was `Path` equality), switch (`switch_board`, `3565`), gantt, select, or the task jump (`jump_to`, `4970`); refusals, the unlisted `--open` wording (E3-P0-14); below 120 the panel closed after a jump that reached its target | LLR-5812.1–.2, LLR-5813.1–.5, LLR-5811.7 |
| 22 | app.py | `TaskboardApp.switch_board` (`3565`), `_tick` (`3929`), `refresh_view` (`5708`) | full re-read after a switch and at the date change; open-board recount at repaint; counter repaint; the toast deadline checked at the tick | LLR-5806.4–.5, LLR-5804.5, LLR-5803.1 |
| 23 | app.py | new `TaskboardApp.on_resize` | side ↔ full width across 120; ends the toast row (E3-P0-9) | LLR-5809.3, LLR-5803.1 |
| 24 | app.py | `TaskboardApp._cascade_toast` (`app.py:5197`) | the ladder room `outcome_room(...) − 9` in place of `screen width − 11` (E3-P0-5) | LLR-5804.6 |
| 25 | app.py | `TaskboardApp.action_legend` (`app.py:3967`) | the legend sized from `#board`'s width on every view, not only the gantt (E3-P0-18) | LLR-5809.1 |
| 26 | keymap.py | `KEYMAP` (`keymap.py:55`, after `S` at `215`) | `Key("y", "y", "tray", "Notices", group="misc", bar=False)` | LLR-5808.4 |
| 27 | README.md (docs) | the `## Keys` table restored by PR #12 (R-E3-B8-2); its `H` row | `keys.readme_row`; `keys.readme_h_row_fix` | LLR-5808.4 |

**Count:** 26 source units in 4 source files (`tray.py` new, `app.py`, `ribbon.py`, `keymap.py`)
and the README. `strip.py` is not touched (I-P0-1). Kept as shipped and read: `read_board_quiet`
(`app.py:1026`), `notice_lanes` (`1063`), `open_on_board`, `jump_to`, `switch_board`'s refusals,
`format_outcome` (`ribbon.py:29`), `Ribbon` (`58`), `StatusLine` (`91`; its `_paint` now runs at
the narrower width the counter span leaves), `views.clip`/`vis`/`_frame_rule`,
`entries.open_roadblocks`/`day_label`/`mon_d`. No `modals.py` change: modal notices reach the
override through Textual's `Widget.notify` → `App.notify`.

## 7. Windows-first key record

Textual 8.2.8 (`.venv/lib/python3.14/site-packages/textual`). Windows: `WindowsDriver` reads
`ReadConsoleInputW` `KEY_EVENT`s and feeds each key-down's `uChar.UnicodeChar` to `XTermParser`
(`drivers/win32.py:265-292`); `_character_to_key` keeps an alphanumeric character as its own key
(`keys.py:341-355`). Linux: `LinuxDriver` asks for kitty flags `1|8|16` = 25
(`drivers/linux_driver.py:285-292`); `XTermParser` reads `CSI <code>[;<mods>[;<text>]] u`
(`_xterm_parser.py:41`, `:360-400`). kitty reports the key of the current layout: `y` is
unshifted on latam as on US (memory: kitty → herdr forwards the protocol).

| key | reaches the app? | evidence | fallback |
|---|---|---|---|
| `y` (open/close) | yes: plain `y` and kitty `CSI 121 u` forms → key `y` | `evidence/e1-key-y-probe.txt` | the palette (`;` … `Notices`) runs `tray` |
| `↑ ↓ k j` (tray cursor) | yes: shipped priority seat keys (`down,j`, `up,k`) | LLR-2407.1, shipped | — |
| `enter` / `escape` | yes: shipped seat keys `details` / `focus_exit`, diverted while open | shipped | `y` closes |
| click on a row | yes where the terminal sends mouse (left click; herdr eats only the right) | memory note | `↓` + `↵` |

## 8. Counts

13 HLR (5801..5813), 68 LLR, 13 AT (AT-5801..5813), TC-6601..6676 (76 case ids, see
`02-test-cases-P0.md`); 4 source files, 26 slice units. 81 requirements: E3 added LLR-5804.6
(E3-P0-5) and LLR-5811.7 (E3-P0-3) and folded every other correction into existing
requirements. 81 is one past the ~80 bound; no split is proposed (the toast, the counter and the
panel are one surface the owner judged together). If the conductor rules one, the boundary is
the one `e1-notes.md` § Split names: P0a, the toast row and the counter (HLR-5801..5807), and
P0b, the panel (HLR-5808..5813).

E5 (`00-e5-rulings.md`): LLR-5810.8 added (E5-B8-5), thresholds added to LLR-5806.5 (E5-B8-1)
and LLR-5813.2 (E5-B8-4) — 69 LLR, 82 requirements; case ids TC-E5-B8-1, -4, -5, -6 (P0's
share of E5-B8-6: `tray._pad` and `app.py`'s `PANEL_W` import removed). `models.py` gains the
write count `Board.writes` (E5-B8-1).

## Amended or superseded canon requirements

Canon ids below are quoted in backticks so this record does not redefine them; the batch end
folds the new text into `REQUIREMENTS.md`. Each change has a ruling R-E1-P0-n in `e1-notes.md`.

| canon id | status | new text or reason |
|---|---|---|
| `HLR-5731` | amended | The system shall show one start toast row (LLR-5807.1) at the start of the application — after the first active board is started, while the boards home is not on the screen stack, when at least one active board holds a roadblock without follow-up — and never again for the rest of that run. (R-E1-P0-1) |
| `LLR-5731.1` | superseded by LLR-5807.1, LLR-5807.2 | the 60-s warning toast with the notice of HLR-5732 is gone. |
| `LLR-5731.2` | amended | While the boards home is on the screen stack at start, the system shall show no start toast and read no other active board's file for it or for the live groups. |
| `LLR-5731.3` | amended | While the application run has already evaluated the start toast, the system shall not show it again — not on a board switch, not on `B`, not on opening another board. |
| `HLR-5732` | superseded by HLR-5810 | no title, message lines or footer: the panel's G1 rows carry text, owner, days, stage, project and board. |
| `LLR-5732.1` | superseded | no title and no footer (`3 opens the gantt · # every board shows them all` is gone). |
| `LLR-5732.2` | superseded by LLR-5810.3 | the line `«<text>» · <owner text> · <N>d · <project>` becomes the two-line roadblock row. |
| `LLR-5732.3` | amended | The system shall list the live groups' roadblocks (LLR-5806.1, .2) in the order of active boards (registry order, an unlisted open board last), each board's projects in board order, each project's entries in stored order. |
| `HLR-5733` | amended | The system shall read every active board read-only for the live groups and name each missing or unreadable board (a path that is not a regular file included, never opened) as a G1 row (LLR-5806.3). The 8-row cap and the toast-width cut are gone. |
| `LLR-5733.1` | amended | "When the notice is built at start" → "When the live groups are read (LLR-5806.4)"; the rest stands. |
| `LLR-5733.2`, `LLR-5733.3` | amended → LLR-5806.3 | the `<name>: file missing` / `<name>: file unreadable` lines become G1 rows after its roadblock rows; no footer to stand before. |
| `LLR-5733.4` | superseded | no 8-row cap: the panel lists every row and scrolls (LLR-5811.3). |
| `LLR-5733.5` | superseded by LLR-5803.4, LLR-5802.6 | no toolkit toast width; rows are cut to the toast room and the panel width. |
| `LLR-5733.6` | amended | its scope is the live groups' read; text unchanged. |
| `HLR-5738`, `LLR-5738.3`, `LLR-5738.4` | amended | "notice line" reads "toast row and panel row" (the flatten and cell rules carry over: LLR-5802.4, .6). |
| `LLR-5739.3` | amended | … keep the shipped start behaviour (home first, start-up modals, main views, `H` reports) unchanged, the status line carrying the counter of HLR-5804. |
| `HLR-2708`, `LLR-2708.1` | amended | "the one follow-up notice of LLR-5731.1" → "the start toast of LLR-5807.1". |
| `HLR-401` | amended | … or a notification shows user or synced text, the system shall paint that text exactly as written — square brackets, backslashes and colons included — in the one-line form of LLR-5802.4, cut with `…` only when wider than its room, and shall keep the screen running. (R-E1-P0-4) |
| `LLR-401.2` | amended | "so that the toast shows the text as written" → "so that the toast row and the panel row show the text as written". |
| `LLR-202.2`, `LLR-5671.4` | amended | … no `#2dd4bf` accent on the `#0b0f17` statusbar, and no `#f43f5e` over or `#fbbf24` soon span on it but the counter's `▲ <N> without follow-up` (over, LLR-5804.4) and the toast row's severity `▌`/glyph (LLR-5803.6). (R-E1-P0-5) |
| `HLR-5671`, `LLR-5671.3` | amended (E3: R-E3-B8-3) | the status line's row carries the counter in its own span `#counter` at its right end (HLR-5804, LLR-5804.3); while no outcome is set `#statusline` is blank and keeps its row, and the counter span shows alone, not displayed when the counter is empty. |
| `LLR-5671.2` | amended (E3: R-E3-B8-3) | The system shall give the status line's row height 1 and one cell of horizontal padding on each side, so the row's content width is the screen width minus 2 cells (194, 192, 116, 78 at 196, 194, 118, 80), shared by `#statusline` and the counter span `#counter`; `#statusline`'s own content width is the outcome room of LLR-5804.3. |
| `LLR-5671.5` | amended | the clock row as shipped, except the toast row's cells for its 6 s (LLR-5803.1, .7). |
| `HLR-5674` | amended (E3-P0-6) | … through `notify`, leaving the status line's outcome untouched — the counter of HLR-5804, in its own span, counts the notice — and shall never draw a notification in the outcome except through `say_outcome`. |
| `LLR-5674.1`, `LLR-5674.2` | amended (E3-P0-6) | "drawing nothing on the status line for it" → "drawing nothing in the status line's outcome for it; the counter of HLR-5804 counts it". |
| `LLR-5674.3` | amended (E3-P0-6) | "leaving the main status line unchanged" → "leaving the main status line's outcome unchanged; the counter of HLR-5804 counts them". |
| `LLR-5675.1`, `LLR-5675.3` | amended (E3-P0-6) | "the status line's content width" / "the content width" → "the outcome room of LLR-5804.3" (the `#statusline`'s content width beside the counter span). |
| `LLR-5677.1` | amended (E3-P0-5, E3-P0-6) | "the status-line outcome room (screen width - 11, i.e. content width - 9)" → "the outcome room of LLR-5804.3, less 9 (LLR-5804.6)". |
| `LLR-701.3`, `LLR-5015.5` | amended (E3-P0-5; found by the corrector, the same room rule as `LLR-5677.1`) | "the status-line outcome room (screen width - 11, i.e. content width - 9)" / "the status line's outcome room (screen width - 11, i.e. content width - 9)" → "the outcome room of LLR-5804.3, less 9 (LLR-5804.6)"; the rest stands. |

Checked and left unchanged: `LLR-2202.2` (the refusals of LLR-5813.1 are its "refusal where the
board would be opened"), `HLR-2407`/`LLR-2407.1` (no main-screen key changes but `y`; the key bar
text is unchanged), `LLR-1603.2` (the `?` global line gains `y Notices` by its own rule),
`LLR-3107.4`, `LLR-4503.1`, `LLR-4503.4`, `LLR-4503.6`, `LLR-4503.7` (their `notify` calls and
texts unchanged; they paint as one toast row), `HLR-5001`/`LLR-5001.1` (the 1-s tick still
updates the clock once), `I-S3-1` (`say_outcome` still posts no toast).

Checked by E3 and left unchanged (E3-P0-6):
- `HLR-5679`, `LLR-5679.1` ("no row to `KEYMAP`") and `HLR-5739`, `LLR-5739.1` ("add no binding
  to … `KEYMAP`"): each is scoped to its own increment's tree (incS3's post-incS1 tree; the
  merged incG1–incG3 tree), and batch 7's `E` row left them active the same way. `y`'s row is
  this increment's (LLR-5808.4).
- `HLR-5675`, `LLR-5675.2`, `LLR-5675.4`, `LLR-5675.5`: they speak of the `#statusline`'s own
  content width or of "the outcome room"; beside the counter span that width is the outcome
  room of LLR-5804.3, so their text holds.
- `LLR-5674.4` already names the status line's outcome.

Interface amended by E3 (for the conductor's `interfaces.md`): **I-P0-3** — P2's Plan yields
`Ribbon` and P0's `StatusRow` (holding `StatusLine#statusline` and `Counter#counter`), not a bare
`StatusLine`; on the Plan the counter has no `y` part and the toast row no `· y` hint
(E3-P0-4, E3-P0-7, E3-P0-11, R-E3-B8-3).

## Questions for the conductor

See `e1-notes.md` § Open questions (Q1: outcomes count as seen; Q2: the toast's 60-cell floor;
Q3: I-P0-1, `ribbon.py` in place of `strip.py`). All three are answered: R-E1-B8-1 (Q1, carried
by LLR-5805.2), R-E1-B8-2 (Q2, carried by LLR-5803.3), I-P0-1 (Q3). E3 adds no new question;
the amended I-P0-3 above is for the conductor to record.
