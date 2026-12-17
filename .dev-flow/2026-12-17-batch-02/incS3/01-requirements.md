# Requirements — taskboard — incS3, one status line (batch 2026-12-17-batch-02)

Commission: `.dev-flow/2026-12-17-batch-02/COMMISSION.md` (incS3, US-5653, A8).
Shared interfaces: `.dev-flow/2026-12-17-batch-02/interfaces.md` (I-S3-1 pinned).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5653, HLR-5671..5679, LLR-5671.n..5679.n, AT-5671..5679,
>   TC-6181..TC-6215.
> - Base: `a5fb5e6` (the increment's base). Slice line numbers verified on this tree.
> - Every computed width, content width, row budget, clock width, outcome room, cut line,
>   wide-glyph line, clean line and outcome label is read from
>   `incS3/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script
>   reads the shipped `taskboard/taskboard.tcss`, `ribbon.Ribbon.update_clock`,
>   `views.vis`/`views.clip`/`views.milestone_mark`, `models.strip_controls`,
>   `app.TaskboardApp._cascade_toast` and `keymap.key_bar_plain`, and mirrors the ruled
>   status-line line rule). None is typed by hand. TODAY is Friday 2026-12-11.

## 1. Scope

**In:**
- One status line in its own one-row seat under the ribbon clock and above the key bar,
  inside `#statusbar`; the statusbar grows from 2 rows to 3 (examples.json
  `statusbar.height_before` 2, `statusbar.height_after` 3), leaving 26 viewport rows at the
  owner's 194×29 half split (`statusbar.viewport_rows_before` 27,
  `statusbar.viewport_rows_after` 26). The own-row choice is forced by the clock's width:
  at 80 columns the content row is 78 cells and the clock takes 71 (`clock.width_cells`,
  `clock.remaining_at_80` = 7), too little for any outcome beside it; at 118 the clock takes
  71 of 116 (`clock.remaining_at_118` = 45).
- `app.say_outcome(text: str, undo: bool = True)` (I-S3-1): one outcome at a time, the
  ` · u undo` suffix when undoable, replacement of the previous outcome, lifetime, clearing
  on board switch, and what `u` leaves on the line.
- What stays a notice: warnings and errors by severity, refusals/no-ops even at information
  severity, and the capture view's own notices; the exact rule is LLR-5674.1–.4.
- Width and cut at 196, 194, 118 and 80 columns (`widths`), measured in display cells with
  `views.vis` and cut with `…` by `views.clip`; the suffix stays whole when `undo` is true;
  recalculation on resize.
- Markup safety: the outcome is a Rich `Text` piece built without a parser; brackets and
  tag-like text are literal; control bytes are stripped and tab/newline become one space;
  the markup census holds.
- Every shipped main-screen outcome listed in the table below moves from `notify` to
  `say_outcome`; its old toast is removed. The capture view's outcomes stay notices
  (Q1).
- The incS1 outcome seat: incS3 replaces incS1's `_outcome(text, undo=True)` body with
  `say_outcome(text, undo)`; incS1's message carries no ` · u undo` and its `undo` flag adds
  it (R-E3-3, E3-S3-1).
- The canon rows and tests that pin the moved outcomes as toasts are amended (the
  "Amended or superseded canon requirements" section below).
- Windows: no key binding, keymap or key bar change; the `…` mark and cell measurement are
  platform-independent (`views.vis`).

**Not in:**
- incS1's when strip and incS2's quick-add strip beyond the one `say_outcome` seat they call
  (I-S3-1); their keys, prompts and echoes are not part of this increment.
- A status line in the capture view: its `alt+u` outcomes and refusals stay notices (Q1).
- Any wording, severity or timeout change to the notices that stay notices (`Ready`,
  `Report`, calendar, offer, board-load, capture and refusal notices).
- Clickable chips, mouse hover echo, or context-menu work on the status line (PLAN-A A11/A12,
  later).
- Undo semantics, undo stack contents, or new keyboard bindings. `u` and `alt+u` keep their
  shipped seats.
- Changes under `taskboard/taskboard.tcss` or `taskboard/keymap.py`; `ribbon.py` and `app.py`
  are the only source files (the 3-row statusbar height is set from `app.py`'s inline CSS,
  loaded after `CSS_PATH` by Textual 8.2.8).

Merged-tree note: the working tree this increment ships on also carries the earlier increments'
source files `taskboard/strip.py` (incS1/incS2), `taskboard/modals.py` (incS2) and
`taskboard/models.py` (incS1's FIXED 7 `apply_plan`); incS3 does not change those files (the
trace_check SLICE boundary is the batch base `3e5cfa0`).

**Definitions.**
- *Status line*: the one-row `StatusLine(id="statusline")` widget between the ribbon clock
  row and the key bar row inside `#statusbar`.
- *Outcome*: a short text reporting a state change the system just made that `u` can undo on
  the main screen (or a confirmation of an undo), shown only through `say_outcome`.
- *Notice*: a Textual `notify` toast, with its severity; the shipped channel for warnings,
  errors, refusals, capture-view texts and all other informational messages.
- *Refusal / no-op notice*: a notification whose text reports that the action changed nothing.
- *Suffix*: the exact string ` · u undo` (examples.json `suffix`), 9 display cells
  (`widths.*.suffix_cells`).
- *Content width*: the screen width minus the two cells of horizontal padding (`padding: 0 1`),
  so 194 at 196, 192 at 194, 116 at 118 and 78 at 80 (examples.json `widths.*.content`).
- *Outcome room*: the content width minus the suffix's 9 cells when `undo` is true: 185 at
  196, 183 at 194, 107 at 118 and 69 at 80 (examples.json `widths.*.outcome_room`).
- *Clean outcome*: the outcome text after `models.strip_controls` (C0/C1/DEL removed except
  tab and newline) with every remaining tab or newline replaced by one space.
- *Cut*: `views.clip(clean, room)` — if the text's display-cell width exceeds `room`, it is
  cut on a glyph boundary to `room - 1` cells followed by `…`; otherwise unchanged.
- *`<clip40>`*: the shipped `views.clip(title, 40)` (40 cells with `…` when longer).
- *`<glyph><chip>`*: the shipped `views.milestone_mark(task, board, today)` pair.
- *`<where>`*: `on the <project> band` or `shown on the gantt`, as shipped `_milestone_where`.
- *`<moved>`*: ` · start was <Mon D>` when a set milestone's start changed, else empty;
  *`<late>`*: ` · <chip>` when the milestone chip starts with `▲` (reached via `✓`), else empty.
- *`<late offer>`*: ` · <K> no longer eligible` when K > 0, else empty.
- *`<n> task(s)`*: `1 task` for one, `N tasks` otherwise; *`<N> line(s), <K> link(s)`* likewise
  singular at 1.
- *Moved outcome sites* (line numbers at base `a5fb5e6`):

| line(s) in `app.py` | shipped text / condition | classification |
|---|---|---|
| 2366–2369 | `Added to <task> · <project> — <N> lines, <K> links · alt+u undo` (capture) | capture-view outcome — stays a notice (Q1) |
| 2422–2423 | `Dumped → <project> · <board>   ·   alt+u undo` (capture) | capture-view outcome — stays a notice (Q1) |
| 2571–2572, 2643–2644 | `Nothing to undo.` (warning, capture) | refusal/warning — stays a notice |
| 2578–2579 | `<board> is not a known board — nothing undone.` (warning) | refusal/warning — stays a notice |
| 2588–2589 | `<title> changed since the dump — undo left it.` (warning) | refusal/warning — stays a notice |
| 2592–2593 | `Another task depends on <title> — undo left it.` (warning) | refusal/warning — stays a notice |
| 2596–2597, 2646–2648 | `<board> could not be changed: <notice> — nothing undone.` (warning) | refusal/warning — stays a notice |
| 2623–2624 | `Undone: <title> left <board>; the note is back in the pad.` (capture) | capture-view undo outcome — stays a notice (Q1) |
| 2651–2652 | `The task changed since — nothing undone.` (warning, capture) | refusal/warning — stays a notice |
| 2673–2674 | `<title> is gone — the note is back in the pad.` (warning, capture) | warning — stays a notice |
| 2676–2678 | `Undone: <title> was appended to <board>; the note is back in the pad.` (capture) | capture-view undo outcome — stays a notice (Q1) |
| 3247–3248 | `Milestones: <n> converted<late offer> · backup <backup> · u undo` | main-screen outcome — moves (LLR-5677.5) |
| 3250–3254 | `Milestones: 0 converted…`, `Not now — this offer won't show again…` | informational notices, no undo — stay notices |
| 3286–3289 | `Links migrated: <n> task(s) · backup <backup> · u undo` | main-screen outcome — moves (LLR-5677.5) |
| 4037–4038 | `<title> done · counted in the ✓ rail · u undo` | main-screen outcome — moves (LLR-5677.2) |
| 4072–4073 | `<clip40> reached · <glyph><chip> · u undo` | main-screen outcome — moves (LLR-5677.2) |
| 4075 | `<title> done · kept on the gantt · u undo` | main-screen outcome — moves (LLR-5677.2) |
| 4106 | `<clip40> is a task again · u undo` | main-screen outcome — moves (LLR-5677.3) |
| 4113–4115 | `<clip40> is a milestone · <glyph> <Mon D><moved><late> · <where> · u undo` | main-screen outcome — moves (LLR-5677.3) |
| 4217–4218 | `<clip40> waits on <clip40> · u undo` | main-screen outcome — moves (LLR-5677.4) |
| 4229–4230 | `<clip40> no longer waits on <clip40> · u undo` | main-screen outcome — moves (LLR-5677.4) |
| 4396–4459, notify at 4507 | cascade ladder `<lead> · … · u undo · m change…` | main-screen move outcome — moves (LLR-5677.1) |
| 4621–4622 | `Milestone conversion undone — the tasks are back as they were` | main-screen undo confirmation — moves (LLR-5678.1) |
| 4634–4635 | `Links migration undone — the old links now read as waits.` | main-screen undo confirmation — moves (LLR-5678.1) |
| 4660–4662 | `Template insert undone — <n> task(s) removed` | main-screen undo confirmation — moves (LLR-5678.1) |
| 4675–4676 | `Undone — <task title> is back as it was.` | main-screen undo confirmation — moves (LLR-5678.1) |
| 4681 | `Nothing to undo.` (severity `information`, main screen) | refusal — stays a notice (LLR-5674.2) |
| 4520, 4526 | `m re-applies the last date move — nothing to re-apply` (severity `information`) | refusal/no-op — stays a notice (LLR-5674.2) |
| 4241 | `nothing to remove — the selection waits on no task` (severity `warning`, title `Links`) | warning refusal — stays a notice (LLR-5674.1/.2) |
| 3709, 4322, others without undo | `Inserted '<name>' — <N> tasks into <project>`, `Moved <task> to <board> …`, other informational texts | notices not carrying `u undo` — stay notices (Q4) |

TODAY for every threshold is Friday 2026-12-11 (`examples.json` `today`).

## 2. Source user story

- **US-5653.** As the owner, I read the outcome of a move and its `u undo` on one status line
  under the clock, and refusals and warnings stay as notices, so outcomes stop piling up as
  toasts.

## 3. High-level requirements

### HLR-5671 — the status line's seat under the clock
- **Traceability:** US-5653 · PLAN-A A8 · I-S3-1.
- **Statement:** The system shall draw one status line in its own one-row seat under the
  ribbon clock and above the key bar inside the bottom statusbar, blank while no outcome is
  set, in `ink` with the suffix in `mut`, leaving the clock row and the key bar as shipped.
- **Validation:** `test` — the running app at 194×29, 118×30 and 80×24; layout regions and
  styles.
- **Numeric pass threshold:** all LLR-5671.n thresholds.
- **Acceptance test(s):** AT-5671.
- **Negative control:** draw the status line on the ribbon's clock row (or hide the row when
  empty): the row geometry or the blank-row height is wrong → TC-6181/TC-6183 RED.

### HLR-5672 — `say_outcome` puts one outcome on the status line
- **Traceability:** US-5653 · I-S3-1.
- **Statement:** The system shall provide `TaskboardApp.say_outcome(text: str, undo: bool =
  True)` that draws `text` with ` · u undo` appended exactly when `undo` is true, replaces
  any previous outcome, and never posts a toast for it.
- **Validation:** `test` — the public `say_outcome` seat at layer 0 and through the pilot;
  the status line text and the toast list.
- **Numeric pass threshold:** all LLR-5672.n thresholds.
- **Acceptance test(s):** AT-5672.
- **Negative control:** concatenate the new outcome after the previous one instead of
  replacing it → both texts remain → TC-6188 RED.

### HLR-5673 — the outcome's lifetime
- **Traceability:** US-5653 · PLAN-A A8.
- **Statement:** The system shall keep an outcome on the status line until the next outcome,
  a press of `u`, or a board switch, with no timer or expiry, and shall clear it on a board
  switch and according to `u`'s result.
- **Validation:** `test` — the pilot across cursor/view moves, elapsed time, a board switch
  and `u`.
- **Numeric pass threshold:** all LLR-5673.n thresholds.
- **Acceptance test(s):** AT-5673.
- **Negative control:** expire the outcome after the toast timeout (10 s) → the line is
  blank where the threshold expects the outcome → TC-6190 RED.

### HLR-5674 — what stays a notice (the exact rule)
- **Traceability:** US-5653 · PLAN-A A8 · PLAN-A §2 row 27.
- **Statement:** The system shall show every notification whose severity is `warning` or
  `error`, every notification reporting a refused or no-op action, every notification not
  listed as a moved outcome, and every notification raised in the capture view as a notice
  through `notify`, leaving the status line untouched, and shall never draw a notification on
  the status line except through `say_outcome`.
- **Validation:** `test` — the pilot with a warning, an information refusal, a capture dump
  and an informational notice; toasts and status line.
- **Numeric pass threshold:** all LLR-5674.n thresholds.
- **Acceptance test(s):** AT-5674.
- **Negative control:** treat every `severity="information"` notification as an outcome →
  `Nothing to undo.` leaves the toast list and lands on the status line → TC-6194 RED.

### HLR-5675 — width and cut at 196, 194, 118 and 80 columns
- **Traceability:** US-5653 · Windows-first checklist.
- **Statement:** The system shall keep the status line within its content width at 196, 194,
  118 and 80 columns, measured in display cells, cutting a too-long outcome with `…` as its
  last cell while keeping a whole ` · u undo` suffix when `undo` is true, recalculating on
  resize and never wrapping onto a second row.
- **Validation:** `test` — pure line-rule examples and the pilot at all four widths and on
  resize.
- **Numeric pass threshold:** all LLR-5675.n thresholds.
- **Negative control:** cut by Python `len()` / do not cut → the 80-column long and CJK lines
  exceed 78 cells or show no ellipsis → TC-6198/TC-6201 RED.

### HLR-5676 — markup safety and hostile text
- **Traceability:** US-5653 · `tests/test_markup_census.py` · S1/LLR-401.x.
- **Statement:** The system shall compose the status line's content as a markup-inert Rich
  `Text` piece without parsing markup, keep brackets and tag-like text literal, and clean
  control characters and line breaks so an outcome always stays one row.
- **Validation:** `test` — the pilot with markup-like titles and control bytes; the markup
  census; pure clean/line examples.
- **Numeric pass threshold:** all LLR-5676.n thresholds.
- **Acceptance test(s):** AT-5676.
- **Negative control:** hand the outcome string to `Static.update` as markup → `[b]Fix[/b]`
  is styled or errors, or the census lists an unsafe sink → TC-6202/TC-6203 RED.

### HLR-5677 — every shipped main-screen outcome moved
- **Traceability:** US-5653 · PLAN-A A8 · the site table in §1.
- **Statement:** The system shall put every moved main-screen outcome — the date-move
  cascade, the phase-done outcomes, the milestone toggle outcomes, the link add/remove
  outcomes, and the link-migration and milestone-offer conversion outcomes — on the status
  line through `say_outcome(..., undo=True)` with the shipped text before the suffix, showing
  no notice for them.
- **Validation:** `test` — the pilot drives each moved action and reads the status line and
  the toast list.
- **Numeric pass threshold:** all LLR-5677.n thresholds.
- **Acceptance test(s):** AT-5677.
- **Negative control:** leave one moved site on `notify` (for example the phase-done
  `counted in the ✓ rail` outcome) → a toast appears and the status line stays blank →
  TC-6210 RED.

### HLR-5678 — what `u` shows after an undo
- **Traceability:** US-5653 · HLR-1103 · LLR-505.3 · LLR-605.3.
- **Statement:** The system shall put each successful `u` undo's shipped confirmation text on
  the status line without ` · u undo` — the single-task, milestone-conversion,
  link-migration, template-insert and quick-add creation confirmations — and shall clear the
  status line for a silent date-move undo and for a `Nothing to undo.` refusal, leaving that
  refusal a notice.
- **Validation:** `test` — the pilot presses `u` over each entry type; status line and
  toasts.
- **Numeric pass threshold:** all LLR-5678.n thresholds.
- **Acceptance test(s):** AT-5678.
- **Negative control:** leave `Undone — <title> is back as it was.` on `notify` → the status
  line is blank and the toast exists → TC-6211 RED.

### HLR-5679 — Windows Terminal rendering and no key changes
- **Traceability:** US-5653 · COMMISSION Windows-first rules.
- **Statement:** The system shall add no key binding, keymap row or key bar change, shall cut
  with `…` (U+2026) and measure with `views.vis`/Rich `cell_len` on every platform including
  Windows Terminal, and shall emit no control byte or second row.
- **Validation:** `test` — the keymap/key-bar snapshot at 118, the wide-glyph and control
  examples, and the running app at 80 columns.
- **Numeric pass threshold:** all LLR-5679.n thresholds.
- **Acceptance test(s):** AT-5679.
- **Negative control:** add a `u`/`ctrl+u` binding for the status line, or measure with
  `len()` → the keymap guard or the 80-column CJK cell width fails → TC-6214/TC-6215 RED.

## 4. Low-level requirements

### 4.1 The seat and its rows (HLR-5671)

- **LLR-5671.1 — State.** While the main screen is shown, the system shall draw the status
  line as its own row directly under the ribbon clock row and above the key bar row inside
  the bottom statusbar.
  - Threshold: at 194×29 and 118×30, `ribbon.y < statusline.y == ribbon.y + 1` and
    `keybar.y == statusline.y + 1`, with statusbar height 3 (`examples.json`
    `statusbar.height_after`); 2/2.
  - *NC:* draw the status line on the ribbon row (share the clock row) → the two y values
    are equal and the key bar is not one row below → RED. (TC-6181)
- **LLR-5671.2 — Ubiquitous.** The system shall give the status line height 1 and one cell
  of horizontal padding on each side, so its content width is the screen width minus 2
  cells (at 196, 194, 118 and 80 columns: `examples.json` `widths.*.content` = 194, 192,
  116, 78).
  - Threshold: content width matches `examples.json` `widths["196"|"194"|"118"|"80"].content`
    (194, 192, 116, 78); 4/4.
  - *NC:* use no horizontal padding → the content width at 80 is 80 instead of 78 → RED.
    (TC-6182)
- **LLR-5671.3 — State.** While no outcome is set, the system shall leave the status line
  blank and keep its row (content height 1) in the statusbar.
  - Threshold: on launch at 194×29 the status line's plain text is empty, its content
    height is 1, and the viewport has 26 rows (`examples.json`
    `statusbar.viewport_rows_after`; before the change it was 27); 2/2.
  - *NC:* hide the status line while blank → content height is 0 and the viewport regains a
    row → RED. (TC-6183)
- **LLR-5671.4 — Ubiquitous.** The system shall draw the outcome text in `#e6edf3`
  (`ink`), the suffix ` · u undo` in `#8b98a5` (`mut`), and no `#2dd4bf` accent, `#f43f5e`
  over or `#fbbf24` soon span on the `#0b0f17` statusbar.
  - Threshold: the outcome spans of the short line have `#e6edf3` on the text and `#8b98a5`
    on the suffix; no span holds `#2dd4bf`, `#f43f5e` or `#fbbf24` (`examples.json`
    `colors`); 2/2.
  - *NC:* draw the suffix in the accent `#2dd4bf` → an accent span appears in the status
    line → RED. (TC-6184)
- **LLR-5671.5 — State.** While the status line is shown, the system shall keep the ribbon
  clock row and the key bar row as shipped on the post-incS1 tree: with `ribbon.datetime`
  frozen at 2026-12-11 12:34:56 (UTC 18:34:56) the clock's plain text equals
  `examples.json` `clock.plain` (71 cells at 118 columns), and the key bar equals the shipped
  `keymap.key_bar_plain` at content width 116 in both layers on the post-incS1 tree
  (`examples.json` `keybar`; incS3 adds no key row or bar change).
  - Threshold: clock plain text and cell width equal `clock.plain`/`clock.width_cells`
    (71); key bar primary/more equal `examples.json` `keybar.primary`/`keybar.more`
    (post-incS1 tree, `keybar.tree == "post-incS1"`); 2/2.
  - *NC:* drop a city from the clock or change a key bar entry → the copied strings differ
    → RED. (TC-6185)

### 4.2 `say_outcome` (HLR-5672)

- **LLR-5672.1 — Event.** When `TaskboardApp.say_outcome(text)` is called with `undo`
  omitted or `True`, the system shall draw `text`, then ` · u undo`, as the status line's
  outcome.
  - Threshold: `say_outcome("Build component library done · kept on the gantt")` at 118
    columns → the line equals `examples.json` `short.lines["118"]` (text plus suffix), with
    one outcome; 1/1.
  - *NC:* omit the suffix → the line lacks ` · u undo` → RED. (TC-6186)
- **LLR-5672.2 — Event.** When `TaskboardApp.say_outcome(text, undo=False)` is called, the
  system shall draw `text` alone with no ` · u undo` suffix.
  - Threshold: `say_outcome("Undone — Write the migration guide is back as it was.",
    undo=False)` at 118 columns → the line equals `examples.json`
    `outcomes.undo_single` and holds no `u undo`; 1/1.
  - *NC:* always append the suffix → the line ends ` · u undo` → RED. (TC-6187)
- **LLR-5672.3 — Event.** When `say_outcome` is called while the status line already shows
  an outcome, the system shall replace that outcome with the new one so only the new text is
  shown.
  - Threshold: call with `A` then with `B` at 118 columns → the line equals `B`'s expected
    line, `A` is absent, and the line holds one outcome; 1/1.
  - *NC:* append the new outcome after the old one (or keep both) → `A` is still present →
    RED. (TC-6188)
- **LLR-5672.4 — Ubiquitous.** The system shall not create a Textual toast for any outcome
  passed to `say_outcome`.
  - Threshold: after calling `say_outcome` at 118 columns, the app's toast list has no new
    entry and the status line holds the outcome; 1/1.
  - *NC:* also call `notify(text)` for the outcome → a Toast exists → RED. (TC-6189)
- **LLR-5672.5 — Event.** When incS1's `_outcome(text, undo=True)` seat is called with a
  strip clear, direct-set or `w` outcome, the system shall replace its body with
  `say_outcome(text, undo)` so the message (which carries no ` · u undo`) is drawn with
  exactly one ` · u undo` on the status line and no Toast.
  - Threshold: at 118 columns, a strip clear (`▌Send invoice due cleared (was Dec 30)`), a
    direct set (`▌Write notes due Dec 11`) and a `w` outcome (incS1
    `week.week_later.toast_118`'s message without its suffix) each leave exactly one
    ` · u undo` on `#statusline`, no second suffix, and no Toast; 3/3.
  - *NC:* leave the message with its own ` · u undo` and append the suffix again → the
    line reads `… · u undo · u undo`, or the old notify remains → a Toast exists → RED.
    (TC-6216)

### 4.3 Lifetime and clearing (HLR-5673)

- **LLR-5673.1 — State.** While an outcome is shown, the system shall keep it unchanged for
  as long as no new outcome is set, `u` is not pressed and the board is not switched,
  including after cursor movement, view changes and elapsed time beyond any notice timeout.
  - Threshold: show an outcome at 118×30; press `right`/`down`, press view key `4`, and let
    more than 10 s of ticks pass → the status line's plain text is unchanged each time;
    3/3.
  - *NC:* expire the outcome on a 10 s timer or clear it on a cursor/view key → the line is
    blank after the step → RED. (TC-6190)
- **LLR-5673.2 — Event.** When the operator switches to another board, the system shall clear
  the status line outcome on a successful open and restore the prior outcome unchanged when
  the board's link migration fails and the previous board is restored.
  - Threshold: show an outcome on board A, switch to board B → the status line is blank;
    switch back to A → still blank; show an outcome on A, switch to B whose link migration
    fails → the status line is unchanged (still A's outcome with its suffix); 3/3.
  - *NC:* keep the outcome across a successful `switch_board` → board A's text and
    ` · u undo` remain on board B → RED. (TC-6191, TC-6217)
- **LLR-5673.3 — Event.** When `u` is pressed, the system shall replace or clear the status
  line outcome according to the undo's result: a successful undo with a confirmation draws
  that confirmation with no suffix; a silent date-move undo clears the line; a refusal
  clears the line and stays a notice.
  - Threshold: outcome shown, then (a) `u` over a single-task entry → the line equals
    `examples.json` `outcomes.undo_single` (no suffix); (b) `u` over a cascade entry → the
    line is blank; (c) `u` with an empty undo stack → the line is blank and
    `Nothing to undo.` is a notice; 3/3.
  - *NC:* leave the previous outcome (with ` · u undo`) on the line after `u` → a stale
    undoable text remains → RED. (TC-6192)

### 4.4 What stays a notice (HLR-5674)

- **LLR-5674.1 — State.** While a notification's severity is `warning` or `error`, the
  system shall show it as a notice through `notify`, drawing nothing on the status line for
  it.
  - Threshold: a `warning` refusal (for example archiving a task with an open dependent)
    appears as a Toast with its shipped text, and a failed-write `error` notification
    likewise; the status line's plain text is unchanged in both; 2/2.
  - *NC:* route a `warning` through `say_outcome` instead of `notify` → no Toast exists (or
    the status line changes) → RED. (TC-6193)
- **LLR-5674.2 — State.** While a notification reports a refused or no-op action, the
  system shall show it as a notice through `notify` even when its severity is `information`,
  drawing nothing on the status line for it.
  - Threshold: the two shipped information refusals/no-ops — `Nothing to undo.` (main
    screen, line 4681) and `m re-applies the last date move — nothing to re-apply` (lines
    4520/4526) — and the shipped `Links` warning refusal `nothing to remove — the selection
    waits on no task` (line 4241, severity `warning`) each appears as a notice and leaves the
    status line unchanged; 3/3.
  - *NC:* treat every `information` notification as an outcome → `Nothing to undo.` leaves
    the toast list and lands on the status line → RED. (TC-6194)
- **LLR-5674.3 — State.** While the capture view is open, the system shall show its dump,
  append, undo and refusal outcomes through `notify` exactly as shipped, leaving the main
  status line unchanged.
  - Threshold: a capture dump shows `Dumped → <project> · <board>   ·   alt+u undo` as a
    notice; a capture append shows `Added to <task> · <project> — <N> lines, <K> links ·
    alt+u undo`; a capture undo shows `Undone: …`; the main status line is unchanged; 3/3.
  - *NC:* route a capture dump through `say_outcome` → the capture toast is absent and the
    unchanged main status line is modified → RED. (TC-6195)
- **LLR-5674.4 — Event.** When any notification not listed as a moved outcome is raised
  while the status line holds an outcome, the system shall show that notification as a
  notice through `notify`, leaving the status line outcome unchanged.
  - Threshold: an outcome shown, then a `Ready` notice (a waiter released) and a `warning`
    refusal are raised → both are Toasts with their shipped text and the status line's
    plain text is byte-identical before and after; 2/2.
  - *NC:* let a notice clear or replace the status line → the line changes → RED. (TC-6196)

### 4.5 Width, cut and resize (HLR-5675)

- **LLR-5675.1 — State.** While the rendered outcome fits the status line's content width,
  the system shall draw it whole with no `…` in the outcome text and no wrapping.
  - Threshold: the short outcome with suffix at 196, 194, 118 and 80 columns equals
    `examples.json` `short.lines[key]` for every width, with no `…` and status-line height
    1; 4/4.
  - *NC:* truncate even when it fits → a `…` appears (or text is shorter than
    `short.lines`) → RED. (TC-6197)
- **LLR-5675.2 — Unwanted.** If an undoable outcome text is wider than the outcome room,
  then the system shall cut the outcome text to that room with `…` as its last cell and
  draw ` · u undo` whole after it.
  - Threshold: the long outcome at 196, 194, 118 and 80 columns equals
    `examples.json` `long.lines[key]`; each line's `views.vis` width is the content width
    (`examples.json` `widths.*.content`: 194, 192, 116, 78), each ends with ` · u undo`,
    and the last outcome cell before the suffix is `…`; 4/4.
  - *NC:* cut the whole line including the suffix → the suffix is incomplete/absent or the
    line does not end with ` · u undo` → RED. (TC-6198)
- **LLR-5675.3 — Unwanted.** If an outcome with `undo=False` is wider than the content
  width, then the system shall cut it to the content width with `…` as its last cell and add
  no suffix.
  - Threshold: the long no-undo outcome at 196, 194, 118 and 80 columns equals
    `examples.json` `long_no_undo.lines[key]`; each `views.vis` width is the content width
    and each ends with `…`; 4/4.
  - *NC:* append a suffix or cut to `width - 1` → the line has `u undo` or is shorter than
    the content width → RED. (TC-6199)
- **LLR-5675.4 — Event.** When the terminal is resized while an outcome is shown, the
  system shall redraw that outcome cut to the new content width without a new outcome being
  set, and at a content width <= 0 the formatter draws a blank `Text` (no suffix) before the
  widget paints the stored outcome at its real width after mount/resize.
  - Threshold: the long outcome shown at 196, resized to 80 → the line equals
    `examples.json` `long.lines["80"]`; resized to 118 → equals `long.lines["118"]`; a
    start-up `Links migrated` outcome is painted at the real content width after mount and
    resize (not blank or a bare suffix); then `format_outcome(..., width=0)` is blank; 3/3.
  - *NC:* keep the cut made at the old width → the line is wider/shorter than the new
    content width or differs from the expected line → RED. (TC-6200, TC-6219)
- **LLR-5675.5 — Ubiquitous.** The system shall measure outcome text in display cells with
  `views.vis` (Rich `cell_len`), count a wide glyph as 2 cells and a combining mark as 0,
  cut only on a glyph boundary, and draw the status line as exactly one row that never
  wraps.
  - Threshold: the CJK outcome at 80 columns equals `examples.json` `wide.line_80`; its
    `views.vis` width is 78 cells while its codepoint count is 46 (`wide.cell_width_80`,
    `wide.codepoints_80`), no half glyph is drawn, and the widget's content height is 1; at
    118 columns it equals `wide.line_118` (98 cells) with one row; 2/2.
  - *NC:* measure with Python `len()` or let the text wrap → the 80-column line exceeds 78
    cells or the status line height is 2 → RED. (TC-6201)

### 4.6 Markup safety and hostile text (HLR-5676)

- **LLR-5676.1 — State.** While an outcome holds bracket text or markup-like tags
  (`[b]x[/b]`, `[red]`, `[@click=app.quit]`, `[LINK=…]`), the system shall draw the
  characters literally with no style from the tags and no clickable action.
  - Threshold: at 118 columns, `[b]Fix[/b] [@click=app.quit]now[/]` with `undo=True` gives
    `examples.json` `markup.line` as the plain text, has only ink/mut spans, creates no
    click/action and raises no MarkupError; 2/2.
  - *NC:* hand the string to `Static.update` without a `Text` piece → tags are parsed (or
    the line differs/MarkupError) → RED. (TC-6202)
- **LLR-5676.2 — Ubiquitous.** The system shall compose every status-line render as a
  markup-inert Rich `Text` built without any markup parser, with no exemption for outcome
  text, and its `StatusLine` constructor takes no text value (only `id`/`classes`), so the
  package markup census holds with the new status-line sink.
  - Threshold: the census over `taskboard/` reports no unsafe sink/parser site, the
    status-line site is safe without an EXEMPT row, and `StatusLine`'s constructor has no
    `text`/`content` parameter; 1/1.
  - *NC:* change the status-line sink to receive a `str` → the census lists an unsafe site
    → RED. (TC-6203)
- **LLR-5676.3 — Unwanted.** If an outcome text holds a control character, then the system
  shall remove every C0/C1 byte and DEL except tab and newline, replace each tab or newline
  with one space, and draw the result on one row.
  - Threshold: `Fix\r\nbug\x07\tnow` with `undo=False` gives `Fix bug now` (`examples.json`
    `control.cleaned`, `control.line`) with no control character and content height 1;
    `a\tb` and `a\nb` each give `a b`; 2/2.
  - *NC:* keep the newline or BEL → the line has two rows or a control byte → RED.
    (TC-6204)

### 4.7 Shipped main-screen outcomes moved (HLR-5677)

- **LLR-5677.1 — Event.** When a date move is applied by `+`/`-`, by `m`, or by an editor
  date save that moves another task, the system shall put the cascade outcome on the status
  line with `undo=True`: the shipped ladder's lead, cascade clause, project-slip and ends
  segments and its trailing `m` key, without the `u undo` key, and the suffix ` · u undo`
  appended after them, with the ladder measured against the status-line outcome room
  (screen width - 11, i.e. content width - 9) so it degrades before the formatter cuts.
  - Threshold: the solo `+` example in `examples.json` `outcomes.cascade`: the shipped
    text is `outcomes.cascade.shipped`, the outcome text passed is `outcomes.cascade.text`
    (no `u undo` in it) and the status line at 118 columns equals
    `outcomes.cascade.line`, ending ` · m change for this move · u undo`; no `Move` toast
    exists; the two-cell-band cascade example `outcomes.cascade_band` at 118 and 80 columns
    equals `outcomes.cascade_band["118"].line`/`["80"].line` (the ladder takes the shorter
    rung of 94/65 text cells and ends with its full `m change · u undo`, not the old rung
    of 108/70 cells cut mid-word); 3/3.
  - *NC:* leave `_cascade_toast` on `notify` → a `Move` Toast exists and the status line is
    blank → RED; or measure the ladder against the screen width instead of the outcome room
    → the 2-cell-band rung is cut by `format_outcome` mid-word and loses its
    `m change · u undo` tail → RED. (TC-6205, TC-6218)
- **LLR-5677.2 — Event.** When `]` moves a task to the board's last phase, the system shall
  put the shipped outcome on the status line with `undo=True`: `<title> done · kept on the
  gantt` when the gantt keeps its row, `<clip40> reached · <glyph><chip>` when it is a
  reached milestone, or `<title> done · counted in the ✓ rail` when grouped kanban leaves
  the nav — and no notice.
  - Threshold: the three texts equal `examples.json` `outcomes.phase_kept`,
    `outcomes.phase_counted` and `outcomes.phase_reached` when followed by the suffix, with
    no Toast for them; 3/3.
  - *NC:* leave the phase-done outcome at line 4037 on `notify` → a toast appears and the
    status line stays blank → RED. (TC-6206)
- **LLR-5677.3 — Event.** When `M` sets or clears a milestone, the system shall put
  `<clip40> is a task again` (cleared) or `<clip40> is a milestone · <glyph> <Mon D><moved><late>
  · <where>` (set) on the status line with `undo=True`, and no notice.
  - Threshold: `examples.json` `outcomes.milestone_clear`, `outcomes.milestone_set`,
    `outcomes.milestone_set_moved` (start was <Mon D>) and `outcomes.milestone_set_late`
    (late `▲` chip) followed by ` · u undo` are the status-line texts; no `Milestone` toast
    exists; 4/4.
  - *NC:* leave the `is a milestone` notification at line 4113 on `notify` → a toast
    appears and the line stays blank → RED. (TC-6207)
- **LLR-5677.4 — Event.** When `L` adds or removes a link, the system shall put
  `<clip40> waits on <clip40>` or `<clip40> no longer waits on <clip40>` on the status line
  with `undo=True`, and no notice.
  - Threshold: `examples.json` `outcomes.link_added` and `outcomes.link_removed` followed
    by ` · u undo` are the status-line texts; no `Links` toast exists; 2/2.
  - *NC:* leave the link-added notification at line 4217 on `notify` → a toast appears and
    the line stays blank → RED. (TC-6208)
- **LLR-5677.5 — Event.** When the start's link migration changes tasks or the milestone
  offer converts tasks, the system shall put `Links migrated: <n> task(s) · backup <backup>`
  (with `task` for one) or `Milestones: <n> converted<late offer> · backup <backup>` on the
  status line with `undo=True`, and no notice.
  - Threshold: `examples.json` `outcomes.links_migrated` (6 tasks),
    `outcomes.links_migrated_one` (1 task) and `outcomes.milestones_converted` (2 converted,
    1 no longer eligible) followed by ` · u undo` are the status-line texts; no toast for
    them; 3/3.
  - *NC:* leave the migration notification at line 3286 on `notify` → a toast appears and
    the line stays blank → RED. (TC-6209)
- **LLR-5677.6 — Ubiquitous.** The system shall not post a Textual toast for any moved
  main-screen outcome.
  - Threshold: driving each moved action of LLR-5677.1–.5 at 118×30 adds no Toast with that
    outcome's text (other notices from the same action, such as `Ready`, are allowed); 1/1.
  - *NC:* keep one moved site on `notify` (e.g. the `kept on the gantt` outcome) → a Toast
    appears → RED. (TC-6210)

### 4.8 What `u` shows after an undo (HLR-5678)

- **LLR-5678.1 — Event.** When `u` undoes a single-task entry, a milestone-conversion
  entry, a link-migration entry, a template-insert entry or the quick-add creation entry,
  the system shall put that entry's shipped confirmation on the status line with no
  ` · u undo` suffix: `Undone — <task title> is back as it was.`, `Milestone conversion
  undone — the tasks are back as they were`, `Links migration undone — the old links now
  read as waits.`, `Template insert undone — <n> task(s) removed` or `Undone — <title>
  left the board.`.
  - Threshold: the four moved texts equal `examples.json` `outcomes.undo_single`,
    `outcomes.undo_milestones`, `outcomes.undo_migration` and `outcomes.undo_template`, and
    incS2's quick-add confirmation `Undone — <title> left the board.` follows through the
    `_outcome` seat, each with no `u undo`, and none is a `Undo`-titled Toast; 5/5.
  - *NC:* leave the single-task confirmation at line 4675 on `notify` → the status line is
    blank and the Toast exists → RED. (TC-6211)
- **LLR-5678.2 — Event.** When `u` undoes a date-move cascade entry, the system shall clear
  the status line and show no outcome.
  - Threshold: after a `+` cascade outcome is shown, pressing `u` restores the dates, the
    status line is blank, and no new toast is posted; 1/1.
  - *NC:* leave the previous cascade outcome with ` · u undo` on the line after the undo,
    or post a new toast → the line is non-blank or a toast exists → RED. (TC-6212)
- **LLR-5678.3 — Unwanted.** If `u` finds no entry to undo, then the system shall clear
  the status line and show `Nothing to undo.` as a notice (its shipped severity), not an
  outcome.
  - Threshold: with an outcome shown and the undo stack empty, pressing `u` makes the
    status line blank and a Toast reads `Nothing to undo.`; 1/1.
  - *NC:* render `Nothing to undo.` through `say_outcome(..., undo=False)` → no Toast is
    posted and the text lands on the status line → RED. (TC-6213)
- **LLR-5678.4 — If the board save fails (`OSError`, `PermissionError` included) when `u`
  undoes a single-task, cascade, milestone-conversion, link-migration or template-insert
  entry, then the system shall restore the board in memory as it was before `u`, re-push the
  undo entry, leave the selection and status line unchanged, show the warning notice `Could
  not save the board: <reason>` with markup off (title `When`), and never raise.**
  - Threshold: single-task (`t` then `u`), cascade (`+` then `u`), milestone conversion
    (offer then `u`), link migration (start-up migration then `u`) and template insert (`I`,
    pick, then `u`) with `Board.save`/`Board.save_atomic` raising `PermissionError(13,
    "Permission denied")` → board fields/dates/tasks, undo stack, selection and status-line
    text equal their values before `u`; a `warning` notice with `markup=False` names the
    reason; 5/5.
  - *NC:* leave the mutation applied in memory or keep the entry consumed → the board or undo
    stack differs from before `u`: RED. (TC-6220)

### 4.9 Windows Terminal and no key changes (HLR-5679)

- **LLR-5679.1 — Ubiquitous.** The system shall add no binding to `TaskboardApp.BINDINGS`,
  no row to `KEYMAP`, and no change to the key bar text in either layer for any view, so the
  status line is read-only and `u`/`alt+u` remain the undo keys; the assertion is measured
  against the post-incS1 tree (incS1's `d`/`w`/`W` rows and `del` delete show), unchanged by
  incS3.
  - Threshold: `keymap.key_bar_plain` at width 116 for `swimlanes` primary and more equals
    `examples.json` `keybar.primary`/`keybar.more` (post-incS1 tree); `app_bindings()` equals
    `examples.json` `bindings` (the post-incS1 key set) and the status line has no bindings;
    2/2.
  - *NC:* add a `u` or `ctrl+u` binding for the status line → the binding set/key bar
    snapshot differs → RED. (TC-6214)
- **LLR-5679.2 — Ubiquitous.** The system shall cut with the single-cell Unicode character
  `…` (U+2026) and measure with `views.vis` (Rich `cell_len`) on every platform, including
  Windows Terminal, so a wide-glyph outcome at 80 columns occupies at most 78 cells and
  ends with `…` when cut, with no carriage return, tab, newline or other control byte
  emitted.
  - Threshold: the CJK outcome at 80 columns equals `examples.json` `wide.line_80`, whose
    `views.vis` width is 78 and whose character before ` · u undo` is `…`; the control
    example's line equals `control.line` (`Fix bug now`) and holds no control byte; 2/2.
  - *NC:* measure with `len()` or emit the raw CR/LF → the line overflows 78 cells or holds
    a control/newline → RED. (TC-6215)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing
the real keys. Dates are frozen to Friday 2026-12-11 where an outcome carries a date or
milestone chip (the way existing app tests freeze `date`/`datetime`); the clock assertion
freezes `ribbon.datetime` at 2026-12-11 12:34:56 (UTC 18:34:56), matching `examples.json`
`clock`. The status line is read from `#statusline` (`StatusLine`) plain text and spans;
toasts from `app.screen.query("Toast")`.

- **AT-5671** — the seat, the rows and the untouched neighbours. At 196×30, 194×29 (the half
  split), 118×30 and 80×24 (content widths 194/192/116/78): `#statusbar` holds three rows
  (`height` 3), `#ribbon` row 0, `#statusline` row 1, `#keybar` row 2; the status line's
  content width is 194/192/116/78 and its height is 1; blank on launch with the viewport
  holding 26 rows at 194×29 (`examples.json` `statusbar`); at 118×30 the clock's plain text
  (with `ribbon.datetime` frozen as above) and the key bar in both layers equal
  `examples.json` `clock`/`keybar` (post-incS1 tree); outcome text is `#e6edf3`, suffix
  `#8b98a5`, no reserved hue. Covers HLR-5671, LLR-5671.1–.5.
- **AT-5672** — `say_outcome`. Call `app.say_outcome("Build component library done · kept
  on the gantt")` at 118×30 → the status line reads `examples.json`
  `short.lines["118"]` and no Toast appears; call `app.say_outcome(text, undo=False)` →
  `text` alone; call again with a second text → only the second remains; call through incS1's
  `_outcome` with a strip clear/direct/`w` message (no suffix) → exactly one ` · u undo` and
  no Toast. Covers HLR-5672, LLR-5672.1–.5.
- **AT-5673** — the outcome stays, then clears. Show an outcome; move the cursor, switch to
  view 4 and let more than 10 s of ticks fire → the line is unchanged; switch to another
  board → blank and still blank on returning; show an outcome and switch to a board whose
  link migration fails → the previous board returns with the line unchanged; show an outcome
  then press `u` over a single-task entry → the undo confirmation replaces it with no suffix;
  over a cascade → the line is blank; with an empty stack → blank and `Nothing to undo.` is
  a notice. Covers HLR-5673, LLR-5673.1–.3.
- **AT-5674** — notices stay notices. With an outcome shown, trigger a warning refusal (`x`
  on a task with an open waiter), the two information refusals (`u` with an empty stack,
  `m` with nothing to re-apply), the `Links` warning refusal (`x` on the chain map with no
  incoming link), a `Ready` notice, and a capture dump/append/undo (`n`, `alt+d`, `alt+u`) →
  each is a Toast with its shipped text, the status line is unchanged, and no capture outcome
  lands on the status line. Covers HLR-5674, LLR-5674.1–.4.
- **AT-5675** — widths and resize. Return one short, one long (undo true), one long
  (undo false) and the CJK outcome at 196, 194, 118 and 80 columns → each line equals its
  `examples.json` value (`short`, `long`, `long_no_undo`, `wide`), the cell widths are the
  content widths, the suffix is whole and the outcome ends with `…`; show the long outcome at
  196 and resize to 80 then 118 → the line matches `long.lines["80"]`/`["118"]`; the status
  line height is 1 at every size. Covers HLR-5675, LLR-5675.1–.5.
- **AT-5676** — markup and hostile text. With a task title `[b]x[/b] [@click=app.quit]now[/]`
  and another `Fix\r\nbug\x07\tnow`, drive their outcomes at 118×30 → the first appears
  literally (no style from tags, no action), the second as `Fix bug now`, both on one row,
  and the markup census passes with the new status-line sink and no user-text exemption.
  Covers HLR-5676, LLR-5676.1–.3.
- **AT-5677** — every moved outcome. Drive `+` (cascade, including the two-cell-band
  examples at 118 and 80 columns), `]` on the gantt (kept / reached), `]` on the grouped
  kanban (counted in the ✓ rail), `M` (set — including a fixture whose start differs from
  its due (`outcomes.milestone_set_moved`) and a late-chip fixture
  (`outcomes.milestone_set_late`) — and clear), `L` (link add and remove), and start-up
  migrations/offer (`Links migrated`, `Milestones: N converted`) → each produces the exact
  status-line text of `examples.json` `outcomes` with ` · u undo`, zero toasts for those
  outcomes, and `Ready` notices (if any) still toast. Covers HLR-5677, LLR-5677.1–.6.
- **AT-5678** — what `u` shows. Undo a single-task entry (`t` then `u`), a milestone
  conversion, a link migration and a template insert → the status line shows the four
  confirmation texts of `outcomes.undo_*` with no suffix and no `Undo` toast; undo a
  cascade → the line is blank and silent; with an empty stack `u` clears the line and posts
  `Nothing to undo.` as a notice. Covers HLR-5678, LLR-5678.1–.3.
- **AT-5679** — Windows-ready rendering and no keys. At 118×30 `app_bindings()` and the key
  bar in both layers equal the post-incS1 set (primary/more exactly `examples.json`
  `keybar`, bindings `examples.json` `bindings`), and pressing `u` still reaches the shipped
  undo action; the CJK outcome at 80 columns equals `wide.line_80` (78 cells, `…` last before
  the suffix) and the control outcome equals `control.line` with no control byte and one row;
  no new key or binding exists on the status line. Covers HLR-5679, LLR-5679.1–.2.

## 6. Slice of functions to change (verified at file:line on `a5fb5e6`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | ribbon.py | `format_outcome(text, undo, width) -> Text` (new, near `_c` `ribbon.py:20`) | new pure line formatter: `width` is the status line's content width (screen width - 2: 194/192/116/78); clean controls/newline, measure `views.vis`, cut outcome with `views.clip` to `width - 9` when `undo` is true and to `width` otherwise, keeping suffix whole; at `width <= 0` return a blank `Text` (no suffix); assemble ink/mut `Text` pieces without parser | LLR-5671.4, LLR-5675.1–.5, LLR-5676.1–.2, LLR-5679.2 |
| 2 | ribbon.py | `StatusLine` (new class after `Ribbon` `ribbon.py:63`) | new `Static` one-row widget: constructor takes only `id`/`classes` (no text value); `DEFAULT_CSS` (height 1, padding 0 1, statusbar background), holds `(text, undo)`, `on_mount`/`on_resize` repaint the stored outcome through `format_outcome` at `self.content_size.width or max(0, self.size.width - 2)` | LLR-5671.1–.4, LLR-5672.1–.3, LLR-5673.1, LLR-5675.4, LLR-5676.2 |
| 3 | ribbon.py | `StatusLine.show(text, undo)` (new) | set the stored outcome and paint it; replaces the previous | LLR-5672.1–.3, LLR-5672.4, LLR-5675.1–.3 |
| 4 | ribbon.py | `StatusLine.clear()` (new) | clear the stored outcome and paint the blank row | LLR-5671.3, LLR-5673.2–.3, LLR-5678.2–.3 |
| 5 | app.py | `TaskboardApp.CSS` (new class var near `CSS_PATH` `app.py:2802`) | `#statusbar { height: 3; }`, inline CSS loaded after `taskboard.tcss` | LLR-5671.1, LLR-5671.3 |
| 6 | app.py | `TaskboardApp.compose` (`2933–2938`) | yield `StatusLine(id="statusline")` between `Ribbon` and `KeyBar` | LLR-5671.1–.2 |
| 7 | app.py | `TaskboardApp.say_outcome(text, undo=True)` (new, near the clock methods `app.py:3501`) | the one I-S3-1 seat: find `#statusline` if mounted and call `show(text, undo)`; no `notify` | HLR-5672, LLR-5672.1–.4 |
| 8 | app.py | `TaskboardApp._clear_outcome()` (new) | clear `#statusline` if mounted, for board switch and undo clears | LLR-5673.2–.3, LLR-5678.2–.3 |
| 9 | app.py | `TaskboardApp.switch_board` (`3155`) | clear the status line outcome when switching to another board (before the new board's start outcomes); remember the stored `(text, undo)` before clearing and restore it unchanged on the rollback path when `_open_board()` fails (link-migration error) | LLR-5673.2, LLR-2202.1 amendment |
| 10 | app.py | `TaskboardApp._on_offer_answered` (`3230`) | replace the conversion `notify` at `3247` with `say_outcome(f"Milestones: {n} converted{late} · backup {result.backup}", undo=True)`; keep the `0 converted` and `Not now` notices | LLR-5677.5, LLR-5674.4 |
| 11 | app.py | `TaskboardApp._migrate_links` (`3257`) | replace the migration `notify` at `3286` with `say_outcome(f"Links migrated: {n} task… · backup {result.backup}", undo=True)`; keep error notices | LLR-5677.5, LLR-5674.1 |
| 12 | app.py | `TaskboardApp.action_phase_move` (`4001`) | replace the `counted in the ✓ rail` `notify` at `4037` with `say_outcome(f"{task.title} done · counted in the ✓ rail", undo=True)` | LLR-5677.2 |
| 13 | app.py | `TaskboardApp._notify_folded` (`4058`) | replace `4072` (`reached`) and `4075` (`kept on the gantt`) with `say_outcome(..., undo=True)` with the shipped texts before the suffix | LLR-5677.2 |
| 14 | app.py | `TaskboardApp.action_milestone_toggle` (`4087`) | replace `4106` and `4113` with `say_outcome(..., undo=True)`; keep the refusal notice at `4099` | LLR-5677.3, LLR-5674.1 |
| 15 | app.py | `TaskboardApp.link_tasks` (`4203`) | replace `4217` with `say_outcome(f"{clip(waiter.title, 40)} waits on {clip(pred.title, 40)}", undo=True)`; keep the refusal notice | LLR-5677.4 |
| 16 | app.py | `TaskboardApp.unlink_tasks` (`4221`) | replace `4229` with `say_outcome(f"{clip(waiter.title, 40)} no longer waits on {clip(pred.title, 40)}", undo=True)` | LLR-5677.4 |
| 17 | app.py | `TaskboardApp._cascade_toast` (`4396`) | drop the `u undo` segment from the keys tail (keep the ladder segments and the `m` key, `m change for this move`/`m change`/empty); measure the ladder against the status-line outcome room (screen width - 11 = content width - 9) rather than the screen width, so a rung degrades before `format_outcome` cuts; return the plain text for `say_outcome` | LLR-5677.1, LLR-604.2/LLR-5015.5/LLR-701.3 amendments |
| 18 | app.py | `TaskboardApp._apply_cascade` (`4485`) | replace the `self.notify(self._cascade_toast(...), title="Move", markup=False)` at `4507` with `self.say_outcome(self._cascade_toast(...), undo=True)` (on the post-incS1 tree incS1's `_outcome` routes it; its body becomes `say_outcome` in unit 20) | LLR-5677.1, LLR-5677.6 |
| 19 | app.py | `TaskboardApp.action_undo` (`4599`) | replace `4621`, `4634`, `4660`, `4675` with `say_outcome(..., undo=False)`; clear on the `cascade` branch; on the end `Nothing to undo.` leave the notice at `4681` and clear the line | LLR-5678.1–.3, LLR-5673.3, LLR-5674.2 |
| 20 | app.py | `TaskboardApp._outcome` (incS1's seat, new in incS1; body replaced) | replace the body with `self.say_outcome(text, undo)`; the seat receives the message WITHOUT ` · u undo` and `undo=True` lets `say_outcome` append exactly one suffix; no toast remains for strip clear/direct/`w` outcomes; incS2's quick-add `Undone — <title> left the board.` creation branch arrives through this same `_outcome(..., undo=False)` seat (E3-S3-7) | LLR-5672.5, LLR-5678.1, R-E3-3 |

**Count:** 20 slice units in 2 source files (`ribbon.py`, `app.py`), inside the increment's
budget of 4. `CaptureView` (`app.py:1871–2683`), `ReviewList`, `taskboard/taskboard.tcss`
and `taskboard/keymap.py` are unchanged. The markup census's automatic sink walk picks up
the new `StatusLine` `update` site (a `Text` built by `format_outcome`, hence inert without
an EXEMPT row). `TaskboardApp.CSS` is loaded after `CSS_PATH` by Textual 8.2.8 (§App.CSS),
so it overrides the tcss `#statusbar { height: 2 }` without editing the stylesheet.

**Decision recorded in the slice:** the status line is its own row (not shared with the
clock). At 80 columns the clock row's plain text is 71 cells (`examples.json`
`clock.width_cells`) of 78 content cells, leaving 7 cells (`clock.remaining_at_80`) — no
shipped outcome fits beside it — so sharing would sacrifice either the clock or the outcome
at the narrow width; the own row costs one viewport row at 194×29 (27 → 26, `statusbar`).

## 7. Counts

9 HLR, 37 LLR (36 plus LLR-5678.4), 9 AT, 40 TC (TC-6181..6220); 2 source files (`ribbon.py`,
`app.py`), 20 slice units; 46 requirements total.

## Amended or superseded canon requirements

`REQUIREMENTS.md` rows touched by this increment (the statement changes, or the row's
observable channel changes while its text stays):

| canon row | change | reason |
|---|---|---|
| HLR-202 / LLR-202.2 | LLR-202.2 amended to name the status line's tones (`ink` outcome, `mut` suffix, no accent) beside the ribbon's; HLR-202 unchanged in its clock/key-bar clauses | new row in the same docked statusbar |
| HLR-206 / LLR-206.1 | "post a short notification reading `<title> done · kept on the gantt · u undo`" amended to "put `<title> done · kept on the gantt` on the status line through `say_outcome(..., undo=True)`" (visible line keeps the suffix) | outcome moved from toast to status line |
| HLR-310 / LLR-310.1 | `counted in the ✓ rail` notification amended to `say_outcome(..., undo=True)`; `notify` removed there | outcome moved |
| LLR-502.1 | link add/remove notifications amended to `say_outcome(..., undo=True)`; refusal stays `notify` warning | outcomes moved |
| LLR-505.3 | `Links migrated: … · u undo` and `Links migration undone — …` amended to `say_outcome` (undo=True for migration, undo=False for undo confirmation) | outcomes moved |
| LLR-601.2 | milestone set/clear toasts amended to `say_outcome(..., undo=True)`; refusal stays warning `notify` | outcomes moved |
| LLR-602.1 / HLR-602 | `_notify_folded`'s reached/kept outcome amended to `say_outcome(..., undo=True)`; the gantt drawing clauses unchanged | outcome moved |
| HLR-604 / LLR-604.2 | "say what happened in a toast" / "toast the move on the ladder" amended to the status-line outcome; the ladder drops its `u undo` key and `say_outcome` appends ` · u undo` after the trailing `m` key, so the amended key order is `… · m change… · u undo` (Q3) | outcome moved; I-S3-1 appends the suffix |
| LLR-604.3 | editor's cascade outcome amended to `say_outcome(..., undo=True)`; the editor's silence when nothing else moved stays | outcome moved |
| LLR-604.4 | `m`'s refreshed outcome amended to the status line; its no-re-apply refusal stays a notice | outcome moved / refusal stays notice |
| LLR-605.3 / HLR-605 | milestone-offer conversion toast and the milestone-undo toast amended to `say_outcome` (undo=True/undo=False); failure stays error notice; `0 converted` / `Not now` stay notices | outcomes moved |
| HLR-1103 / LLR-1103.1 | "toast ONE line naming the task" amended to "put one line on the status line naming the task", through `say_outcome(..., undo=False)`; the other branches' silence/outcomes follow LLR-5678 | undo confirmation moved |
| LLR-5015.2 / LLR-5015.3 / LLR-5015.5 | the move-message placement amended to the status line; LLR-5015.5's "toast row ≤ width via fit" superseded for the final line by LLR-5675.2–.3 (status line content width and suffix kept whole) | same message, new seat and cut |
| LLR-701.3 | the toast ladder's width pin amended: the ladder measures against the status-line outcome room (`screen width - 11`, i.e. content width - 9) so it degrades before `format_outcome` cuts, and the rendered status-line line obeys the content-width cut of LLR-5675.2 at 196/194/118/80 (below-80 arms remain covered by the ladder/cutter; two-cell-band examples at 118 and 80) | toast→status line; E3-S3-2 |
| LLR-2202.1 / HLR-2202 | `switch_board`'s cleared per-board state gains the status line outcome (cleared before the new board's start outcomes); on a failed `_open_board` rollback (link-migration error) the prior outcome is restored unchanged | status line lifetime; E3-S3-4 |
| incS1 `_outcome` seat (LLR-5655.1–.3 / LLR-5656.1–.3, I-S3-1) | incS1's `_outcome(text, undo=True)` receives the message WITHOUT ` · u undo`; `undo` adds it; incS3 replaces the body with `say_outcome(text, undo)`; incS1 `toasts.*`/`week.*` examples re-baselined to ` · m … · u undo` and its tests added to the re-baseline list | R-E3-3, E3-S3-1 |
| incS1 `KEYMAP` / `app_bindings()` (LLR-202.1, LLR-5651.1–.2) | the key-bar and `app_bindings()` snapshots in incS3 are taken on the post-incS1 tree (`d`/`w`/`W` rows, delete shown `del`), unchanged by incS3 | E3-S3-5; merged tree |
| LLR-401.1 / LLR-401.2 | unchanged text; `tests/test_markup_census.py` gains the new status-line sink and must pass without a new EXEMPT row (the value is a `Text` built by `format_outcome`) | new markup sink |
| LLR-4404.7, LLR-5513.7, LLR-4405.7/.15, LLR-5514.8 and the capture warnings | unchanged: the capture view's outcomes/refusals stay notices (Q1) | capture screen has no clock row; out of scope |

Tests that pin the moved outcomes as toasts and must be re-baselined onto `#statusline` (and
assert the corresponding toast is gone): `tests/test_cascade_app.py` (the `Move`-titled
toast assertions in AT-607/608/609/611, TC-631/632/633/634/635/636/637/701/702; 15 sites),
`tests/test_undo_toast.py` (AT-1103, the two arms), `tests/test_gantt_polish.py`
(AT-206, TC-208 arms), `tests/test_kanban_readable.py` (AT-308, TC-312),
`tests/test_gantt_link.py` (AT-503, TC-512), `tests/test_link_picker.py` (AT-502, TC-510),
`tests/test_link_migration.py` (TC-516, AT-506), `tests/test_milestone_offer.py`
(TC-616/AT-605 arms), `tests/test_milestones.py` (milestone set/clear),
`tests/test_milestone_marks.py` (set/reached), `tests/test_gantt_milestones.py` (reached),
`tests/test_project_finish.py` (`Move` toast reader), `tests/test_working_days_app.py`
(`Move` toast reader), `tests/test_counters.py` (TC-5577 and TC-5579: re-point
`_toggle_toast` at `#statusline` text, keeping the `▲5wd`/`▲7d` assertions), incS1's tests
(`tests/test_strip.py` for the re-baselined `toasts.*`/`week.*` order, and
`tests/test_keymap.py` for the `delete`/`del` + `d`/`w`/`W` seat), and
`tests/test_markup_census.py` (new sink). New tests:
`tests/test_status_line.py` for the line formatter, `say_outcome`, clearing and widths.
Capture tests (`test_capture_view.py`, `test_capture_append.py`, `test_capture_links.py`)
keep their notices unchanged.

## Questions for the conductor

1. **Capture-view outcomes (Q1).** The capture view is a pushed full-screen `Screen` with no
   clock row; its `Dumped → … · alt+u undo`, `Added to … · alt+u undo`, `Undone: …` and
   capture undo outcomes carry `alt+u undo`, not `u undo`. This draft classifies them as
   capture-view notices that stay on `notify` (LLR-5674.3) and keeps the main status line
   under the clock for the main screen. Proposed answer: keep them as notices now; a later
   increment may add a capture-row status line if the owner wants the capture outcomes there
   too.
2. **Cascade undo's silence (Q2).** `action_undo`'s `cascade` branch currently posts no
   confirmation. This draft keeps it silent and clears the status line (LLR-5678.2). Proposed
   answer: keep it silent this increment (no new canon wording); if the owner wants a
   confirmation, add one named wording in a later increment.
3. **Cascade key order (Q3).** I-S3-1 appends ` · u undo`; `_cascade_toast`'s canon order was
   ` · u undo · m change for this move`. With the suffix appended by `say_outcome`, the line
   reads `… · m change for this move · u undo` (examples.json `outcomes.cascade.line`).
   Proposed answer: accept the amended order and amend LLR-604.2 as in the amended canon
   table; alternatively the interface could gain a suffix-placement parameter, but it is
   pinned and this draft does not change it.
4. **What "every shipped outcome" covers (Q4).** The section's site table moves only
   main-screen outcomes carrying `u undo` plus the four undo confirmations. Other
   informational outcomes without an undo key — `Inserted '<name>' — <N> tasks into
   <project>` (line 3709), `Moved <task> to <board> …` (line 4322), `Ready`, `Report
   written`, `Copied …`, `Shown again`, `pinned/unpinned`, `Critical chain …` — stay
   notices. Proposed answer: yes, keep them notices this increment; PLAN-A row 27's "Move
   only the move outcome + undo" and the story's `u undo` scope support this, and a later
   batch can move the rest.
5. **Undo confirmations have no suffix (Q5).** The four `u` confirmations call
   `say_outcome(..., undo=False)` because undoing a mutation is not itself a new undo entry
   (an older entry on the stack is undone by another `u`). Proposed answer: keep `undo=False`
   on undo confirmations; `u` after `u` still walks the stack down as shipped.
6. **Always reserving the blank row (Q6).** The status line is its own row and stays one
   row high even with no outcome, so the statusbar is always 3 rows and the 194×29 half
   split has 26 viewport rows instead of 27. Proposed answer: reserve the row (no layout
   jump when an outcome appears, and the only alternative — sharing the 71-cell clock row at
   80 — leaves 7 cells for the outcome); if the owner prefers reclaiming the blank row, the
   alternative is a hidden-while-blank row with a one-row shift, which this draft rejects as
   a layout jump.
7. **Windows Terminal check (Q7).** The snapshot has no Windows runtime, so the Windows
   verification this draft can do is the platform-independent one: `views.vis`/Rich
   `cell_len` measuring, `…` (U+2026) as the one-cell cut mark, no control bytes, and no key
   changes. Proposed answer: add the Windows CI checklist item to run AT-5679 on Windows
   Terminal (the 80-column CJK cut and the `…` last-cell assertion) when Windows CI runs;
   no Windows-specific code path is added.
