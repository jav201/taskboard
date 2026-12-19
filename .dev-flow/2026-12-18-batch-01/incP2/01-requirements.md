# Requirements — taskboard — incP2, the Plan view (batch 2026-12-18-batch-01)

Commission: `.dev-flow/2026-12-18-batch-01/COMMISSION.md` (P2, US-P2-1..3); pinned interfaces:
`.dev-flow/2026-12-18-batch-01/interfaces.md` (§P1→P2, the shared-file owner table); owner
round: `prototypes/plan/round.html`, verdict `verdict-2026-12-18.json` item 1 (Plan **A, lines
and gantt**), item 2 (the `~` source as shown), item 3 (deadline laid back; if it does not fit,
planned from today saying how many working days are missing); the approved shots
`prototypes/plan/shots/v_plan_a/` (empty, typed, live, deadline, late, sizekey, kept, default).
Base: `5b329ce` + `c9fe665` (E0), branch `feat/ux-a-batch8-plan`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5808..5810, HLR-5840..5847 and HLR-5852, LLR-5840.1..5847.3 and LLR-5852.1..2,
>   AT-5840..5847 and AT-5852, TC-6800..6846, TC-6864..6865 and TC-6867..6872 (the E3 additions).
> - **Split at E3 (R-E3-B8-1).** Keep, its refusals, the one undo, the deadline as the due date
>   (R-OWN-8-2), the quit question (R-OWN-8-3) and `Q` New project moved to
>   `incP3/01-requirements.md` with their ids (§ "Moved to P3" below).
> - Every computed value — widths, row counts, dates, chips, headers, sources, outcome texts,
>   key lines, glyph widths, key delivery — is read from `incP2/examples/examples.json`,
>   produced by `examples/compute_examples.py` (project interpreter, any cwd; it forces a
>   throwaway HOME before importing `taskboard`, freezes TODAY at Friday 2026-12-18 and
>   writes only `examples.json`). Each threshold names its key. None is typed by hand.
> - **The engine (rebuilt at E3, E3-P2-6).** P1's `taskboard/plan.py` does not exist yet. The
>   script uses it when it is importable, and otherwise executes P1's own mirror
>   (`incP1/examples/compute_examples.py`, up to the line where P1's examples start), so no P1
>   rule is restated here (`provenance.engine`). The fixture is P1's round (three boards, Mexico's
>   holidays, P1's ids and registry keys); P2 adds the hues and the cards. The values therefore
>   agree with P1's: the plan starts on TODAY, QA waits 3 working days, Jan 1 is a holiday,
>   `by mar 26` gives start by Tue Jan 12. The tests compute their expected texts from P1's real
>   output through the formats pinned here (tester card rule 2); a difference between the
>   mirror and P1 is a seam to rule on, never a value to retype.
> - TODAY for every threshold is `examples.json` `fixture.today` (`fixture.today_weekday`).
> - A value in parentheses after a key is that key's value in the E3 run of 2026-12-18 (P1's
>   mirror), shown for reading only: the key wins, and a re-run against P1 may change it.

## 1. Scope

**In:**
- `p` in the kanban on a project without stages opens **the Plan**: a full screen over the
  board for that project (refusals in other views, with no project, on a project with stages,
  in a lens).
- The Plan's frame (variant A, lines and gantt) at 196×62, 194×29 and 80×24: the header, the
  legend, the two-row ruler, the project row, the field (the typed lines) with each line's bar
  on the same row, the cursor line's read-back, the solo slots of the board, the PLAN summary,
  where each `~` comes from, the board's other projects in those weeks, how to write it, and
  the bottom rows (the clock row, the status line, the Plan's key line).
- The live reading (R-E3-B8-6): after 120 ms without a key the text is read through P1's
  engine and every row repainted, once per idle, with a bounded cost and no file read or
  written while the Plan is open; a preview that fails says so and loses nothing (R-E3-B8-9).
- The Plan's keys: `ctrl+s` Keep (bound and drawn here; what it does is P3's), `esc` Close (the
  draft waits), `alt+1…6` Size, `alt+0` Size from history, `alt+s` Solo — the three through
  P1's line helpers (R-E3-B8-5) — and `↵` New line; their delivery on Windows Terminal and
  kitty (latam layout, kitty keyboard protocol on). `alt+7`, `alt+8`, `alt+9` are dropped (§7).
- Hostile text in the field: size, pasted control characters, markup, wide characters, dates
  at the calendar's ends; an inaccessible board (another board that cannot be read; the open
  board that cannot be written).
- The draft held per project for the session, on every change (never written to disk).
- `p` is Plan: the seat's `p` row and the `?` help; the two empty-board hints of `views.py`
  that name the new-project key say `Q` (P3 binds `Q`; `views.py` is this increment's file).
- The Plan's clock row through the app's one shared clock, and the date change while the Plan
  is open (E3-P2-13).
- The colour budget (HLR-201) on the Plan, and every glyph the Plan draws measuring one cell
  (COMMISSION "Capture honesty").
- `views.py`: the stage gantt's one bar drawing gains the `╍` fill for an estimated size, and
  the field and ruler as Rich `Text` for a Textual screen (no second drawing).

**Not in:**
- The grammar, the sizing ladder, the scheduling and `Stage.solo` (P1, `taskboard/plan.py`,
  `models.py`). P2 consumes them only through `interfaces.md` §P1→P2 (and the proposals in
  `e1-notes.md`).
- The notice tray, the toast on the clock row and the status-line counter (P0). P2 composes the
  clock row (`Ribbon`) and P0's `StatusRow` on the Plan; what P0 paints there is P0's (I-P0-3,
  as amended: no `y` hint on the Plan).
- Re-planning a project that has stages; `from <day>`; three-point sizes; `<` predecessors; the
  Plan inside the `#` lens; keeping the draft across sessions; the mouse on the Plan view
  (COMMISSION "Not in this batch"). A click or the wheel in the field does what Textual's
  `TextArea` does, and no requirement covers it.
- Drawing `!` for a solo stage on the stage gantt after a keep (the kept shot shows none).
- **Moved to P3 (`incP3/`, R-E3-B8-1):** `ctrl+s` keep and its refusals, the one undo, the
  deadline as the project's due date (R-OWN-8-2), the quit question while a draft waits
  (R-OWN-8-3), `Q` New project, the README's key rows and `modals.py`'s new-project string.
- Any change to `modals.py`, `ribbon.py`, `models.py`, `dates.py`, `plan.py`, `tray.py`, or to
  another board's file.

**Definitions.**
- *The Plan*: the full screen `PlanView` that `p` pushes for one project (*the planned
  project*) of the open board. It is not a modal.
- *The field*: the Plan's one text input (a Textual `TextArea` without soft wrap, so one line of
  text is one row). *The text*: its content. *The draft*: the text kept for the session.
- *The reading*: P1's `read_plan(text, TODAY)`, then `size_of(step, finished, <open board
  key>)` for each step — the key is the open board's registry id, or its path when it is not
  listed (I-P1-8, item (j)) — then `schedule(steps, sizes, busy, <open board calendar>, TODAY,
  deadline)` with `busy` the solo slots.
- *The index*: `finished` above, P1's `finished_stages(boards)` over one `(key, name, Board,
  Calendar)` per readable board (I-P1-3), built once when the Plan opens (R-E3-B8-6; item (a)).
  The Plan reads no board file while open, so a board changed on disk is read at the next
  opening.
- *The preview*: the reading of the text as it is and the repaint of every row, run once when
  `constants.idle_ms` (120) ms pass with no key after a change (R-E3-B8-6).
- *The Plan's status line*: the `#statusline` of the Plan's own `StatusRow` (I-P0-3); P2's
  messages there are the preview failure (LLR-5843.6).
- *Line kinds* (from the reading, line numbers 1-based): a *stage line* is a `Step.line_no`; a
  *task line* is one of a step's task line numbers (`Step.task_lines`, proposal IP-1); the
  *deadline line* is `PlanText.deadline_line` (IP-1); a *problem line* is a line number of
  `PlanText.problems`; any other line of the text is a *plain line* (blank or unread); a row
  past the text's last line is *past the text*.
- *Estimated*: a step whose `Size.estimated` is True; its size is shown `~<n>d`.
- *Dates*: `<Ddd Mon D>` is `entries.day_label` (`Tue Jan 12`), `<Mon D>` is `entries.mon_d`
  (`Jan 12`), both locale-free. *wd* is working days on the open board's calendar
  (`models.board_calendar`). *The plan's start / finish* are the earliest row start and the
  latest row end; *the plan's working days* count the working days from its start through its
  finish (`dates.workdays_between(start − 1 day, finish, cal)`).
- *Solo slots*: P1's `busy_solo(<open board as held>, <planned project id>, TODAY)`, each
  `(start, end, "<project> · <stage>")` (I-P1-4; item (c)); P2 keeps no slot rule of its own.
- *Readable boards*: the open board as this window holds it, and every other active board of
  the registry that `app.read_board_quiet` reads (R-E3-B8-8): one read, no write, a missing
  file `file missing`, any other error or a path that is not a regular file (a FIFO, a
  folder, a device) `file unreadable`, never opened. *Unreadable boards* are the others. Each
  readable board's calendar is `models.board_calendar(board)`, from its own stored settings.
- *Stored and typed strings*: every name, label and message the Plan paints that is not one of
  its own glyphs or copy; each goes through the shipped `views._plain_line` (controls removed,
  a tab and a newline read as one space) before it is cut (E3-P2-12).
- *Width tiers* (`examples.json` `layout`): at a width `w` ≥ 150 the field is 34 cells and the
  size chip 10; at 100 ≤ w < 150, 30 and 9; below 100, 24 and 7; the end chip is 7 at w ≥ 100,
  else 6; the gantt field takes the rest after three one-cell gutters, and at least
  `constants.gantt_min_cells` (10) (`layout_small`, E3-P2-16).
- *The seat*: `keymap.KEYMAP`. *Seat actions*: the actions it binds.
- *Notices*: every refusal and warning of this file is an app notice with title `Plan` (unless
  another title is named), severity `warning`, markup off. Their exact texts are in
  `examples.json` `copy` with `<placeholders>`.
- *The draft*: the entry `plan_drafts[(boards._key(app.board.path), project_id)]` (the board
  file's registry key since E5-B8-4; was `str(app.board.path)`), a dict
  `{"text": <the field's text>, "project": <the project's name>}` (`draft_key`), held for the
  session only. P3 adds the key `kept` (its LLR-5860.7).

## 2. Source user stories

- **US-5808 (US-P2-1) — The Plan view.** As the owner, `p` on a project without stages, from
  the kanban, opens the Plan: the typed lines on the left, each line's stage bar on the same
  row, live; below them, where each `~` comes from; below that, the board's other projects in
  those weeks.
- **US-5809 (US-P2-2) — Keep.** `ctrl+s` creates the stages and their tasks with one undo.
  `esc` closes the Plan, and the draft waits for the rest of the session. (P2 holds the draft;
  the keep and the undo are P3's.)
- **US-5810 (US-P2-3) — The keys move.** `p` is Plan, and New project moves to `Q` (the owner:
  «p para Plan, nuevo proyecto en Q»). (P2 moves `p`; `Q` is P3's.)

## 3. High-level requirements

### HLR-5840 — `p` opens the Plan from the kanban
- **Traceability:** US-5808 · US-5810 · COMMISSION P2 · LLR-5624.5 · R-E3-B8-1 · E3-P2-4.
- **Statement:** When `p` is pressed in the kanban with a project without stages focused or
  selected, the system shall open the Plan for that project, and refuse with an exact notice in
  any other view, with no project, on a project with stages and in a lens.
- **Validation:** `test` — the pilot on the fixture board: the screen stack, the planned
  project and the notices.
- **Numeric pass threshold:** all LLR-5840.n thresholds.
- **Acceptance test(s):** AT-5840.
- **Negative control:** open the Plan on the first visible project when nothing is selected
  (the shipped `present_project_id` fallback): the no-project refusal is missing → TC-6802 RED.

### HLR-5841 — the Plan's frame at 196×62, 194×29 and 80×24
- **Traceability:** US-5808 · verdict item 1 · shots `typed-*`, `empty-*` · COMMISSION
  "Capture honesty" · I-P0-3 · E3-P2-13 · E3-P2-16.
- **Statement:** The system shall draw the Plan as the header, the legend, the two-row ruler,
  the project row, the field rows, the foot rows and the three bottom rows, each row exactly the
  screen's width from 80×24 up, with the column widths of its width tier and glyphs that each
  measure one cell.
- **Validation:** `test` — the painted screen (`render_strips`) of the pilot at the three
  sizes; layer 0 for the widths and the glyph table.
- **Numeric pass threshold:** all LLR-5841.n thresholds.
- **Acceptance test(s):** AT-5841.
- **Negative control:** fix the field at 34 cells at every width: the 80×24 rows overflow →
  TC-6806 RED.

### HLR-5842 — each line's bar on its own row, live
- **Traceability:** US-5808 · verdict item 1 · shots `typed`, `live`, `deadline`, `late`,
  `sizekey` · LLR-5722.2 · R-E3-B8-6 · E3-P2-9 · E3-P2-13.
- **Statement:** The system shall draw, on the row of every line of the text, that line's
  stage bar (through the stage gantt's one bar drawing, `━` for a typed size and `╍` for an
  estimated one), its task run, its deadline mark or its problem, recomputed and redrawn once
  each time the typing pauses for 120 ms, within the preview's cost threshold.
- **Validation:** `test` — the pilot types the round's text key by key; the painted rows are
  read back; layer 0 for the shared drawing.
- **Numeric pass threshold:** all LLR-5842.n thresholds.
- **Acceptance test(s):** AT-5842.
- **Negative control:** draw the bars in a block under the field instead of on each line's
  row: the `Diseño` bar is not on the `Diseño` row → TC-6812 RED.

### HLR-5843 — the header, the read-back and the PLAN summary
- **Traceability:** US-5808 · verdict items 2 and 3 · shots `typed`, `deadline`, `late` ·
  E3-P2-8 · R-E3-B8-9 · I-P1-5.
- **Statement:** The system shall state the plan in words: the header's title and right
  segment (`plan finish …`, `start by … · deadline …` or `▲ <k> wd past the deadline`, with
  `<E> of <S> sizes ~`), the cursor line's read-back, the PLAN section's verdict and solo
  waits, and, on the Plan's status line, a preview that failed.
- **Validation:** `test` — the painted header, read-back and PLAN rows at 196×62 against the
  formats, with the values computed from P1's reading.
- **Numeric pass threshold:** all LLR-5843.n thresholds.
- **Acceptance test(s):** AT-5843.
- **Negative control:** print the plan's finish in the header while a deadline fits: the
  header lacks `start by` → TC-6822 RED.

### HLR-5844 — where each `~` comes from and the board in those weeks
- **Traceability:** US-5808 · verdict item 2 · shots `typed`, `default` · US-P1-2, US-P1-3 ·
  R-E3-B8-6 · R-E3-B8-8 · I-P1-3 · I-P1-4 · I-P1-8 · E3-P2-10 · E3-P2-11 · E3-P2-17.
- **Statement:** The system shall list, under the PLAN summary, the source of every estimated
  size, the board's solo slots and the board's other projects on the plan's axis, from the
  index of finished stages built once when the Plan opens over every readable board (each read
  at most once, quietly, with its own calendar), saying how many boards could not be read, and
  cut the foot with a counted overflow row.
- **Validation:** `test` — the pilot on a two-board registry (one more unreadable board); the
  painted foot; a read/write spy on the board files.
- **Numeric pass threshold:** all LLR-5844.n thresholds.
- **Acceptance test(s):** AT-5844.
- **Negative control:** read the finished stages of the open board only: `Diseño`'s source
  counts 2 stages instead of `scenarios.typed.where` — TC-6826 RED.

### HLR-5845 — the Plan's keys
- **Traceability:** US-5808 · US-5809 · shot `sizekey` · LLR-4203.16 · COMMISSION "Windows
  first" · R-OWN-8-1 · R-E3-B8-5 · I-P1-7 · E3-P2-5.
- **Statement:** The system shall show the Plan's key line, rewrite the cursor's line through
  P1's line helpers — `alt+1`…`alt+6` and `alt+0` through `with_size`, `alt+s` through
  `with_solo` — keep every key of the seat from acting while the Plan is open, and bind only
  keys that reach the app on Windows Terminal and on kitty with the kitty keyboard protocol.
- **Validation:** `test` — the pilot with the key names the terminals deliver; Textual
  8.2.8's `XTermParser` fed the legacy and the kitty forms (§7).
- **Numeric pass threshold:** all LLR-5845.n thresholds.
- **Acceptance test(s):** AT-5845.
- **Negative control:** bind `alt+7`…`alt+9`: the key line shows a key Windows Terminal
  delivers as `¶ • ª` → TC-6839 RED.

### HLR-5846 — hostile text in the field
- **Traceability:** US-5808 · brief "hostile input" · HLR-401 · LLR-5729.4 · R-E3-B8-7 ·
  E3-P2-12.
- **Statement:** The system shall bound the text at 20,000 characters, clean pasted control
  characters, paint every typed or stored string literally at its cell width, and draw dates
  at the calendar's ends without raising.
- **Validation:** `test` — the pilot pastes and types the payloads; the painted screen.
- **Numeric pass threshold:** all LLR-5846.n thresholds.
- **Acceptance test(s):** AT-5846.
- **Negative control:** paint the read-back through a markup parser: `[LINK=http://e]x` kills
  the screen with `MarkupError` → TC-6842 RED.

### HLR-5847 — the draft waits for the session
- **Traceability:** US-5809 · COMMISSION "Not in this batch" (no persistence) · R-E3-B8-9 ·
  R-OWN-8-3 (P3 names the drafts) · E3-P2-21.
- **Statement:** When the text changes, the system shall hold it as the draft of that board's
  project for the rest of the session, before any preview runs, give it back when `p` opens the
  Plan on that project again, and write it to no file.
- **Validation:** `test` — the pilot: type, a failing preview, close, reopen, other projects, a
  board switch; the home folder's files before and after.
- **Numeric pass threshold:** all LLR-5847.n thresholds.
- **Acceptance test(s):** AT-5847.
- **Negative control:** key the drafts by project id only: a same-id project on another board
  opens with this board's draft → TC-6846 RED.

### HLR-5852 — the colour budget on the Plan
- **Traceability:** US-5808 · HLR-201 · HLR-202 · LLR-5722.2/.3.
- **Statement:** The system shall paint the accent on the Plan only on focus roles and draw
  each of the Plan's marks in its pinned tone.
- **Validation:** `test` — the painted spans of the Plan at 196×62 (the colour census
  method of `tests/test_colour_budget_app.py`).
- **Numeric pass threshold:** all LLR-5852.n thresholds.
- **Acceptance test(s):** AT-5852.
- **Negative control:** paint the hint row and the `▼` in the accent (the prototype's tones):
  an accent run off the focus roles → TC-6864 RED.

## 4. Low-level requirements

### 4.1 Opening the Plan (HLR-5840)

- **LLR-5840.1 — Event.** When `p` is pressed in the kanban, with no lens on, while the planned
  project — the focused project when the kanban's focus is on, else the selected card's project
  — has no stage, the system shall push the Plan for that project with its draft, or an empty
  field when it has none, and the field focused.
  - Threshold: the fixture board (`fixture.projects.Desarrollo`), kanban, card `Accesos a SAP`
    selected → the screen on top is the Plan for `fixture.project_id`, the field holds `""`
    and has the focus; with `F` focusing Portal Globex and no card of it selected → the same;
    2/2.
  - *NC:* resolve the project by the selected card only: the `F` arm opens nothing: RED.
    (TC-6800)
- **LLR-5840.2 — If `p` is pressed in a view other than the kanban, then the system shall
  open nothing and show the notice `copy.refuse_not_kanban`.**
  - Threshold: views 1, 2, 3, 5, 6, 7, 8, 9 and 0 each → the notice once, the screen stack
    unchanged; 9/9.
  - *NC:* open the Plan from the gantt too: the view-3 arm pushes the Plan: RED. (TC-6801)
- **LLR-5840.3 — If `p` is pressed in the kanban with no project focused and the selected card
  absent or in no project, then the system shall open nothing and show the notice
  `copy.refuse_no_project`.**
  - Threshold: a board with no card selected and no focus; a selected Inbox card (no project);
    each → the notice once and no Plan; 2/2.
  - *NC:* fall back to the first visible project (`present_project_id`): the Plan opens: RED.
    (TC-6802)
- **LLR-5840.4 — If `p` is pressed in the kanban while the planned project has at least one
  stage, then the system shall open nothing and show the notice `copy.refuse_has_stages` with
  the project's name.**
  - Threshold: card `Pruebas de carga` (Portal Acme, four stages) selected → exactly
    `copy_examples.refuse_has_stages`, no Plan; 1/1.
  - *NC:* open the Plan on a staged project: the Plan is pushed: RED. (TC-6803)
- **LLR-5840.5 — If `p` is pressed while a lens is on, then the system shall open nothing and
  show the board-wide refusal message with the verb `Plan` (`copy.refuse_lens_plan`), titled
  the lens title.**
  - Threshold: the `#` lens on an open-board row and on another board's row → the notice
    `copy.refuse_lens_plan`, title `# <tag>`, lens kept, no Plan; 2/2.
  - *NC:* skip the lens check: the Plan opens on a lens copy: RED. (TC-6804)
- **LLR-5840.6 — Ubiquitous.** The system shall declare `p` as the seat row `seat.p`
  (palette-only, action `plan`), so the `?` help pins `p Plan` where it pinned `p New proj`.
  - Threshold: `keymap.KEYMAP` holds `seat.p` and no other row on `p`, and no row binds
    `add_project` to `p` (`seat.shipped_p` is gone); the help's pinned line at width 76 equals
    `help_global.after_p2_76`; its row count at each width of `help_global.rows` equals
    `after_p2`; 3/3. (`Q` → New project is P3's LLR-5851.2; the two land in the batch together.)
  - *NC:* keep `p` on `add_project` beside the Plan: `p` has two rows: RED. (TC-6867)
- **LLR-5840.7 — Ubiquitous.** The system shall draw the kanban's empty-board hint as
  `views_hints.after`, naming `Q` (P3's new-project key, LLR-5851.1), in both places that draw
  it (`views_hints.functions`).
  - Threshold: a board with no project, in the kanban's swimlane layout and in its matrix
    layout → the hint row reads `views_hints.after`; `views.py` holds `views_hints.before`
    0 times (it held it `views_hints.sites_before` times); 3/3. (P3's LLR-5851.5 is the law over
    every product string.)
  - *NC:* change one site only: the matrix layout still says `press 'p'`: RED. (TC-6868)

### 4.2 The frame (HLR-5841)

- **LLR-5841.1 — Ubiquitous.** The system shall draw the Plan, top to bottom, as the header
  row, the legend row, the month row, the day row, the project row, the field rows, the foot
  rows, the clock row, the status line and the key line, each painted row exactly the screen's
  width in cells.
  - Threshold: at each size of `layout` with `scenarios.typed.text` → rows 1–5 are those five
    rows, the field rows follow (`layout.<size>.field_rows_9_lines`), the foot rows
    (`layout.<size>.foot_rows_9_lines`), then the three bottom rows; every painted row's cell
    width equals the width; 3/3.
  - *NC:* drop the ruler's day row: the project row moves to row 4: RED. (TC-6805)
- **LLR-5841.2 — Ubiquitous.** The system shall size the Plan's columns by the width tiers:
  the field, a one-cell gutter, the size chip, a gutter, the gantt field, a gutter and the end
  chip.
  - Threshold: `layout.196x62` (34, 10, 142, 7), `layout.194x29` (34, 10, 140, 7),
    `layout.80x24` (24, 7, 40, 6) as (field, chip, gantt, end), measured on the painted rows;
    3/3.
  - *NC:* one tier for every width: the 80×24 gantt field is not 40: RED. (TC-6806)
- **LLR-5841.3 — Ubiquitous.** The system shall make the field `max(8, min(lines + 1, H − 10))`
  rows tall, where `lines` is the text's line count and `H` the screen's height.
  - Threshold: `layout.<size>.field_rows_0_lines` (8, 8, 8), `field_rows_9_lines` (10, 10,
    10) and `field_rows_40_lines` (41, 19, 14) for the empty text, the round's 9 lines and 40
    lines; 9/9.
  - *NC:* let the field grow with the text: at 194×29 the 40-line field pushes the bottom rows
    off the screen: RED. (TC-6807)
- **LLR-5841.4 — State.** While the text has more lines than the field has rows, the system
  shall draw on each field row the bar of the text line the field shows on that row, following
  the field's vertical scroll.
  - Threshold: `scroll` at 194×29 (`scroll.text`, 40 lines, `scroll.field_rows` rows), the
    cursor on line 40 → each bar row `r` holds the end chip `scroll.end_chips[scroll_y + r]`,
    `scroll_y` read from the field; the cursor back on line 1 → row 1 holds
    `scroll.end_chips["1"]`; 2/2.
  - *NC:* draw the bars from line 1 whatever the scroll: row 1 shows line 1's chip while line
    22 is on it: RED. (TC-6808)
- **LLR-5841.5 — Ubiquitous.** The system shall draw the month and day rows as the shipped
  gantt ruler on the Plan's axis — the shipped fitted axis (`views.gantt_axis`) over TODAY, the
  plan's rows, the deadline and the solo slots that start before the plan's finish + 21 days,
  one day before and two days after — with `today <Ddd Mon D>` right-aligned in the label
  column and `▼` on the month row at the deadline's cell.
  - Threshold: `axis.<size>` (`start`, `k`, `w`) for `scenarios.typed` at the three sizes;
    `axis.<size>.deadline` for `scenarios.deadline`; the empty text's axis `axis.<size>.empty`
    (TODAY to TODAY + 60 days); the label `ruler_label`; with `scenarios.deadline` the `▼` at the
    cell of `scenarios.deadline.deadline`; 6/6.
  - *NC:* build the axis from the plan's rows alone, without TODAY: the `deadline` plan's axis
    starts after TODAY instead of at `axis.<size>.deadline.start` (its `today_cell` ≥ 0): RED.
    (TC-6809)
- **LLR-5841.6 — State.** While the Plan is open, the system shall show the board's clock row
  (the shipped `Ribbon`, updated by the app's one shared clock `_tick`), P0's `StatusRow` and
  the Plan's key line as its three bottom rows.
  - Threshold: at 196×62 the third-from-last row equals the main screen's ribbon text for the
    same instant (a frozen clock); after one `_tick` with the clock one second later it shows
    the new second, and the Plan's screen runs no interval of its own (E3-P2-13); the
    second-from-last row is P0's `StatusRow` (`#statusline` and `#counter`), whose counter has
    no `y` part (I-P0-3, E3-P2-20); the clock row is the Plan's toast seat (P0's LLR-5803.1,
    R-E3-B8-4); 3/3.
  - *NC:* leave `_tick` updating the default screen's `#ribbon` only: the Plan's clock row keeps
    the opening second: RED. (TC-6810)
- **LLR-5841.7 — Ubiquitous.** The system shall draw every glyph of its own (not a typed or
  stored string) as a character whose cell width is 1 (`rich.cell_len`) and whose East Asian
  Width is N, Na or A.
  - Threshold: the set of characters painted at 196×62, 194×29 and 80×24 for
    `scenarios.typed`, `scenarios.deadline` and `scenarios.late`, minus the characters of the
    text and of stored names, is a subset of `glyphs`, and every entry of `glyphs` has
    `cell_len` 1 and `east_asian_width` in N/Na/A; 9/9 frames.
  - *NC:* draw the solo mark as `🚩` (two cells, East Asian Width W): it is outside `glyphs` and
    its rows are one cell too wide: RED. (TC-6811)
- **LLR-5841.8 — Ubiquitous.** The system shall draw the Plan on a screen narrower than 80
  columns or lower than 24 rows with the 80 tier's columns, a gantt field of at least
  `constants.gantt_min_cells` cells, a field of at least `constants.field_min_rows` rows and a
  foot of at least 0 rows, raising nothing and leaving the terminal to clip the rest.
  - Threshold: `layout_small.60x16` (gantt 20, foot 0, `rows_drawn` 16, no clipped cell) and
    `layout_small.40x12` (gantt 10, `clipped_cells` 10, 16 rows for 12) with
    `scenarios.typed.text` → the screen paints, no exception reaches the app, the key line
    reads `key_line.60x16` / `key_line.40x12`; 2/2.
  - *NC:* take the gantt field as the width less the other columns, unclamped: at 40 columns it
    is negative and the axis raises: RED. (TC-6869)
  - Threshold (E5, R-E4-B8-26): every axis the Plan draws at 60×16 and 40×12 is
    `layout_small.<size>.gantt` cells (20, 10) — at 40 columns `clipped_cells` 10 — never under
    `constants.gantt_min_cells`; 2/2. *NC:* unclamped → the 40-column axis is 0 cells (it is 0,
    not negative, and `gantt_axis` takes `max(1, w)`, so nothing raises): RED.

### 4.3 The bars (HLR-5842)

- **LLR-5842.1 — Event.** When a stage line is drawn, the system shall draw on its row the size
  chip (`<n>d` typed, `~<n>d` estimated) right-aligned in the chip column, the stage's bar
  through the stage gantt's one bar drawing in the project's hue with the fill `━` for a typed
  size and `╍` for an estimated one, and the end chip `<Mon D>` of the row's end.
  - Threshold: `scenarios.typed.rows`: each stage line's chip, `bar_fill` and `end_chip` on
    its own row at 196×62; the bar's first and last cells equal
    `axis.196x62.rows.<name>.first_cell` / `last_cell`; 7/7 rows.
  - *NC:* draw every bar with `━`: `Descubrimiento`'s bar holds no `╍`: RED. (TC-6812)
- **LLR-5842.2 — Event.** When a solo stage line is drawn, the system shall append ` !` to its
  size chip and, when its row waited (`Row.wait` > 0), draw `┄` from its would-be start's cell
  (its start less `wait` working days) to the cell before its start, on cells its bar and the
  deadline guide leave blank.
  - Threshold: `scenarios.typed` line 7 (`QA`): chip `~5d !`, `┄` cells from the cell of
    `rows[QA].would_start` (Feb 10) to the cell before `rows[QA].start` (Feb 15);
    `scenarios.default` line 3 (`Mudanza`, no wait): chip `~3d !` and no `┄`; 2/2.
  - *NC:* draw the wait run after the bar: the `┄` cells follow `┫`: RED. (TC-6813)
- **LLR-5842.3 — Event.** When a task line is drawn, the system shall draw the chip `task` and,
  from its stage's start cell to its end cell, the run `╶`, `─`…, `╴`, with no end chip.
  - Threshold: lines 3 and 4 of `scenarios.typed` (`task_lines` of `Diseño`) → chip `task`,
    the run on `Diseño`'s cells, the end chip column blank; 2/2.
  - *NC:* draw the task run on its own dates (none): no run: RED. (TC-6814)
- **LLR-5842.4 — Event.** When the text holds a deadline, the system shall draw on the
  deadline line the chip `deadline`, `▼` at the deadline's cell and the end chip `<Mon D>` of
  the deadline, and `┊` at the deadline's cell on every other bar row whose cell is blank.
  - Threshold: `scenarios.deadline` line 10: chip `deadline`, `▼` at the cell of
    `scenarios.deadline.deadline`, end chip `scenarios.deadline.deadline_chip`; `┊` on the rows
    of lines 1–9 at that cell except where a bar covers it; 2/2.
  - *NC:* no guide on the other rows: the `Descubrimiento` row holds no `┊`: RED. (TC-6815)
- **LLR-5842.5 — Event.** When a problem line is drawn, the system shall draw `? <message>`
  (P1's problem text, verbatim) across the chip, field and end-chip columns, cut with `…` to
  them.
  - Threshold: `scenarios.problem` (`Diseño\nby banana`) → line 2's row reads
    `scenarios.problem.row` (P1's `dates.refusal_notice` text), within the three columns; a
    problem text of 400 characters → cut to the columns ending in `…`; 2/2.
  - *NC:* draw nothing on a problem line: line 2's row is blank: RED. (TC-6816)
- **LLR-5842.6 — Ubiquitous.** The system shall draw the project row as `▾ <project>` in the
  label column, the chip `<wd>wd` (the plan's working days), `●` at the plan's start cell, `─`
  through, `┤` at its finish cell, and the end chip `<Mon D>` of the finish; with no stage
  line, the label and a blank field only.
  - Threshold: `scenarios.typed.project_row` (`chip`, `end_chip`, the start and finish cells);
    the empty text → `▾ Portal Globex`, no chip, no `●`; 2/2.
  - *NC:* count calendar days in the chip: `scenarios.typed` shows a larger number than
    `project_row.chip`: RED. (TC-6817)
- **LLR-5842.7 — Event.** When the text has changed and `constants.idle_ms` ms pass with no
  key, the system shall run the preview once: the reading of the text as it then is, and every
  row repainted from it (R-E3-B8-6).
  - Threshold: `scenarios.live`: the keys of `scenarios.burst.keys` typed on line 10, each
    followed by a 200 ms pause → after each, line 10's row shows that entry's `chip` and its
    bar (10 arms, the rungs `board`, `similar` and `typed` among them); `scenarios.burst`: the
    same keys with no pause → the preview runs exactly `burst.recomputes` time, after the last
    key, and line 10's row then shows `burst.final_chip`; 11/11.
  - *NC:* run the preview on every keystroke: the burst counts 10 previews: RED. (TC-6818)
- **LLR-5842.8 — Event.** When the preview runs on the `perf` fixture, the system shall finish
  it within `perf.threshold_s` seconds, the second fastest of `perf.runs` previews, on each of
  `perf.platforms`.
  - Threshold: the `perf` fixture (a board of 500 tasks and 40 projects, 20 of them staged; two
    other boards of 200 tasks; an index of `perf.index_finished` finished stages built at
    opening; the text `perf.plan_text` at 196×62), the span `perf.span` → the second fastest of
    5 ≤ 0.10 s on Linux and on windows-latest (E4 measures both, A4 of P1); 2/2. P1's share
    of it is P1's LLR-5829.2 (≤ 0.05 s; item (l)).
  - *NC:* rebuild the index of finished stages in each preview: the second fastest exceeds the
    threshold, and the read spy of TC-6827 counts reads: RED. (TC-6819)
- **LLR-5842.9 — Ubiquitous.** The system shall keep the stage gantt and the shipped gantt
  byte-identical to the base when the shared bar drawing draws the Plan's `╍` fill.
  - Threshold: the stage gantt of the fixture board focused on Portal Acme and the shipped
    gantt of a board with no stage, each at 196×62 and 80×24, equal the base frames byte for
    byte; 4/4.
  - *NC:* make `╍` the default fill: the stage gantt's bars change: RED. (TC-6820)
- **LLR-5842.10 — Event.** When the date changes while the Plan is open, the system shall run
  the preview with the new TODAY, the solo slots taken again from the boards as held and the
  index unchanged, reading no file (E3-P2-13).
  - Threshold: `scenarios.typed.text` open; the clock moved to `date_change.today` 00:00:01 and
    one `_tick` → the ruler label reads `date_change.ruler_label`, line 1's row starts on
    `date_change.first_start`, the header right reads `date_change.header_right`; the read spy
    counts 0 board reads; 1/1.
  - *NC:* recompute only on a key: after the tick the label still reads `today Fri Dec 18`:
    RED. (TC-6872)

### 4.4 The words (HLR-5843)

- **LLR-5843.1 — Ubiquitous.** The system shall open the header row with the board's chip and
  `◆ PLAN · <project> · <N> task(s), no stages`, `<N>` counting the project's unarchived tasks.
  - Threshold: `scenarios.typed.header_left`; `scenarios.default.header_left` (2 tasks); a
    one-task project → `· 1 task, no stages`; 3/3.
  - *NC:* count archived tasks: an archived task raises the count: RED. (TC-6821)
- **LLR-5843.2 — Ubiquitous.** The system shall end the header row with `plan finish <Ddd Mon
  D> · <wd> wd` when the text has no deadline, `start by <Ddd Mon D> · deadline <Mon D>` when the
  plan fits it, and `▲ <k> wd past the deadline` when it does not, followed by ` · <E> of <S>
  sizes ~` when `E` ≥ 1 steps are estimated, and nothing while the text has no stage line.
  - Threshold: `scenarios.typed.header_right`, `scenarios.deadline.header_right`,
    `scenarios.late.header_right`, `scenarios.sizekey.header_right` (4 of 7), the empty text
    (nothing), all at 196×62; at 80×24 the right segment drops when it does not fit (the shipped
    `views.header` rule); 6/6.
  - *NC:* show `plan finish` with a fitting deadline: the `deadline` arm reads `plan finish`:
    RED. (TC-6822)
- **LLR-5843.3 — Ubiquitous.** The system shall draw, as the first foot row, `▸ ` and the
  cursor line's read-back: for a stage line `<name> · <n>d typed` or `<name> · ~<n>d`, then `
  · solo` for a solo step, then ` · <Ddd Mon D> → <Ddd Mon D>`, then ` · waits <w> wd:
  <behind> is solo too` (P1's `Row.behind`) when it waited, else ` · <source>` when estimated,
  else ` · runs alongside the
  stage above` for an alongside step; for a task line `copy.readback_task`; for the deadline
  line the PLAN verdict joined by ` · `; for a problem line `copy.readback_problem`; for any
  other line `copy.readback_none`; cut with `…` to the width.
  - Threshold: `scenarios.typed.readback` (line 2), `scenarios.late.readback` (line 7),
    `scenarios.sizekey.readback` (line 8), `scenarios.deadline.readback` (line 10),
    `scenarios.default.readback` (line 1), a task line, a blank line; 7/7.
  - *NC:* read back line 1 whatever the cursor: the line-7 arm shows `Descubrimiento`: RED.
    (TC-6823)
- **LLR-5843.4 — Ubiquitous.** The system shall draw the PLAN section as the rule `── PLAN ·
  <S> stage(s) · <T> task(s) ──…` and two verdict rows: `start <Ddd Mon D> → plan finish <Ddd
  Mon D>` and `<wd> working days · no deadline (type «by feb 26»)` without a deadline; `deadline
  <Ddd Mon D> · fits` and `laid back from it: start by <Ddd Mon D> (<n> wd from today)` when it
  fits; `deadline <Ddd Mon D> · ▲ <k> wd short` and `it needed to start <Ddd Mon D> · from today
  it ends <Ddd Mon D>` when it does not, with `copy.no_clear` in place of `it needed to start
  <Ddd Mon D>` when P1 gives no latest start (`Schedule.latest_start` None; item (e),
  E3-P2-8).
  - Threshold: `scenarios.typed.plan_rule` / `verdict`, `scenarios.deadline.verdict`,
    `scenarios.late.verdict`, `scenarios.no_clear.verdict`; 4/4.
  - *NC:* compute `<k>` in calendar days: the `late` arm reads a larger `<k>` than
    `scenarios.late.short`: RED. (TC-6824)
- **LLR-5843.5 — Event.** When a row of the reading waited for a solo slot, the system shall
  draw under the verdict the row `┄ <stage> waits <w> wd: <behind> is solo too (<Mon D> instead
  of <Mon D>)`, `<behind>` being P1's `Row.behind` (I-P1-5) and the second date the would-be
  start `dates.add_workdays(start, −wait, cal)` (IP-5; item (d)).
  - Threshold: `scenarios.typed.waits` (one row; `rows[QA].behind`, `would_start`);
    `scenarios.deadline.waits` (none); `scenarios.no_clear.waits` (the 265-day wait behind
    `Eterno · QA`); 3/3.
  - *NC:* name the first solo slot of the board whatever `Row.behind` says: on a fixture with two
    slots the earlier one is named: RED. (TC-6825)
  - Threshold (E5, R-E4-B8-26): the open board with two solo slots — Portal Acme's `Pruebas`
    (Jan 4–8, the first) and App móvil's `QA` (Feb 8–12) — and `scenarios.typed.text` → the
    wait row is `scenarios.typed.waits` (`App móvil · QA`, P1's `Row.behind`); 1/1.
- **LLR-5843.6 — Unwanted.** If the preview raises — in the reading or in the repaint — then
  the system shall keep the rows last painted and the text, show `copy.preview_failed` on the
  Plan's status line, and let nothing reach the app (R-E3-B8-9).
  - Threshold: `plan.schedule` patched to raise `ZeroDivisionError("division by zero")`, one
    key, the idle → the status line reads `copy_examples.preview_failed_zero` (the rule
    `copy_examples.preview_failed_rule`), the field's text and the draft hold the key, the Plan
    stays on top and the app runs; an exception with no text → `preview_failed_bare`; the
    patch removed, one key, the idle → the status line is empty and the rows follow the new
    reading; 3/3.
  - *NC:* let the exception out of the idle callback: Textual stops the app: RED. (TC-6870)

### 4.5 The foot (HLR-5844)

- **LLR-5844.1 — Ubiquitous.** The system shall draw, while at least one step is estimated,
  the rule `── WHERE EACH ~ COMES FROM · real working days of finished stages ──…` and one row
  per estimated step in text order: the step's name cut to 22 cells, `~<n>d`, and its source —
  `median of <k> finished stage(s) like «<name>»[, «<name>»][…]` followed by ` · <project>
  <days>` for each stage of `Size.basis` while it fits; `board median: <k> finished stages on
  <board> (<lo>–<hi> wd)`; or `default: no finished stage to learn from`.
  - Threshold: `scenarios.typed.where` (5 rows: 4 `similar`, 1 `board`),
    `scenarios.default.where` (4 `default` rows), `scenarios.sizekey.where` (4 rows: the typed
    `Capacitación 5` leaves); at 80×24 the detail after the head drops; 4/4.
  - *NC:* list every step, typed ones too: `Desarrollo` gets a source row: RED. (TC-6826)
- **LLR-5844.2 — State.** While the Plan is open, the system shall read no board file and write
  no file on the Plan's own code path, the index and the solo slots being built once, when the
  Plan opens, from the open board as held and each other active board read at most once
  through `read_board_quiet` (R-E3-B8-8, E3-P2-10, E3-P2-17).
  - Threshold: without team mode, a spy on `open`/`Path.read_text`/`Path.read_bytes`/
    `write_atomic`/`boards.peek_board`/`Board.load` for the board files and the home folder:
    opening the Plan reads each other active board's file exactly once, through
    `read_board_quiet`, and calls neither `peek_board` nor `Board.load`; then 20 keys with their
    previews, 3 `alt` keys and `esc` read 0 and write 0; 2/2.
  - *NC:* read the other boards through `board_lanes` (`peek_board`): each file is read twice at
    opening: RED. (TC-6827)
- **LLR-5844.3 — If an active board other than the open one cannot be read when the Plan opens
  (missing file, `PermissionError`, unparseable, or a path that is not a regular file), then
  the system shall leave its finished stages out and draw as the last row of the WHERE section
  `copy.unreadable_one` or `copy.unreadable_many`.**
  - Threshold: the registry of the fixture plus one board whose file raises `PermissionError` →
    the row `copy.unreadable_one`; two such boards → `copy_examples.unreadable_two`; the sizes
    are those of `scenarios.typed.where`; a FIFO registered as a board (Linux; `os.mkfifo`) →
    the Plan opens within 1 s with `copy.unreadable_one` and the FIFO is never opened; 3/3.
  - *NC:* let the unreadable board raise: the Plan does not open: RED. (TC-6828)
- **LLR-5844.4 — Ubiquitous.** The system shall draw after the read-back one row per solo slot
  (P1's `busy_solo`, item (c)): `! <label>` in the label column, the slot's bar on the Plan's
  axis and its end chip.
  - Threshold: `scenarios.typed.busy_rows` (`! App móvil · QA`, `Feb 12`); the Operación board
    → no row; an overdue `active` solo stage of another project (P1's
    `busy_solo.overdue_active`) → its row ends on TODAY; 3/3.
  - *NC:* keep P2's own slot rule (state not `done`, end on or after TODAY): the overdue active
    stage gets no row: RED. (TC-6829)
- **LLR-5844.5 — Ubiquitous.** The system shall draw, under the rule `── THE BOARD IN THOSE
  WEEKS · <board>'s other projects ──…`, one row per other unarchived project of the open board
  with a stage not done: `▾ <project>` in its hue, each of its stages through the shared bar
  drawing (`reached` when done, its hue otherwise) with `!` at a solo stage's start cell, and
  the end chip of its latest stage end.
  - Threshold: `scenarios.typed.board_rows` (`▾ Portal Acme` `Jan 15`, `▾ App móvil` `Feb 26`;
    no `Sitio Initech`, all done); `scenarios.typed.rule_board`; 2/2.
  - *NC:* include the planned project itself: a `▾ Portal Globex` row: RED. (TC-6830)
- **LLR-5844.6 — Ubiquitous.** The system shall compose the foot rows in the order read-back,
  solo slots, one blank row, PLAN, WHERE, THE BOARD IN THOSE WEEKS, HOW TO WRITE IT, and, when
  they exceed the foot's rows, keep the first `rows − 1` and draw `copy.overflow` with `<N>` the
  count of rows not drawn.
  - Threshold: at 196×62 every section of `scenarios.typed` is drawn whole; at 194×29 the foot
    holds `layout.194x29.foot_rows_9_lines` rows, the last reading `… <N> more rows: …` with
    `<N>` = composed rows − 10; at 80×24 likewise with `layout.80x24.foot_rows_9_lines`; 3/3.
  - *NC:* drop the rows without the overflow row: the 194×29 foot ends on a WHERE row: RED.
    (TC-6831)
- **LLR-5844.7 — State.** While the text has no stage line and no problem line, the system
  shall draw `copy.hint` on the first field row's bar area and, as the foot, only the rule `──
  HOW TO WRITE IT ──…` and the rows of `copy.cues` (7, the `Phase 2 ~` row among them:
  R-OWN-8-1, item (k); the cue is English, R-E4-B8-13, amended at E4 — the owner's
  `Fase 2 ~` reads the same way).
  - Threshold: the empty text at 196×62 and 194×29 (shots `empty-*`) → the hint on row 6, the
    foot equal to the HOW TO WRITE IT rule and `copy.cues`; each cue's typed form, read by P1,
    reads as its words say (`cue_readings`: `Phase 2 ~` is the stage `Phase 2` with no typed
    size); 3/3.
  - *NC:* draw the PLAN rule with `0 stages`: the empty foot holds `PLAN`: RED. (TC-6832)
- **LLR-5844.8 — Ubiquitous.** The system shall build the index from one `(registry id, name,
  board, models.board_calendar(board))` per readable board, each other board read through
  `read_board_quiet` keeping its stored `settings` object, so that each board's finished
  stages are counted on its own calendar (I-P1-3, item (a)).
  - Threshold: the fixture → `fixture.index` (12 finished stages, keys `desarrollo` and
    `comercial`); a board file whose settings hold `quiet_calendar.stored_settings`, read
    through `read_board_quiet` → its calendar has `quiet_calendar.probe` as a working day
    (`holiday_with_settings` false; without the settings it is a holiday); `Capacitación`'s
    source names `Desarrollo` through the key `desarrollo`; 3/3.
  - *NC:* give every board the open board's calendar: the US-only board's `2027-02-01` is a
    holiday: RED. (TC-6871)
  - Threshold (E5, R-E4-B8-26): Comercial's file with a US-only calendar
    (`quiet_calendar.stored_settings`) → its quad's calendar has `quiet_calendar.probe` as a
    working day while the open board's has it as a holiday; 1/1.

### 4.6 The keys (HLR-5845)

- **LLR-5845.1 — Ubiquitous.** The system shall draw the Plan's key line as the shipped
  `keymap.key_line` of `key_line.pairs` at the screen's width less 2.
  - Threshold: `key_line.196x62`, `key_line.194x29`, `key_line.80x24` (the words dropped from
    the right); 3/3.
  - *NC:* list `alt+1…9`: the line differs from `key_line.196x62`: RED. (TC-6833)
- **LLR-5845.2 — Event.** When `alt+<n>` (n = 1…6) is pressed, the system shall replace the
  cursor's line with P1's `plan.with_size(line, n)` when that differs from the line, and put
  the cursor at the end of the line (R-E3-B8-5, items (h) and (i)).
  - Threshold: `keys_on_line.alt5_on_capacitacion`, `alt3_replaces_3w`,
    `alt3_replaces_upper_W`, `alt5_on_tilde` (`Fase 2 ~` → `Fase 2 5`, the name kept) and
    `alt2_fixes_a_problem` (a stage line with a problem is rewritten and then reads); the
    reading then marks the step typed (`scenarios.sizekey`: chip `5d`, bar `━`); 6/6.
  - *NC:* keep P2's own size rule (a last word of digits with a lower-case `d` or `w`): `QA 2W`
    becomes `QA 2W 3`: RED. (TC-6834)
- **LLR-5845.3 — Event.** When `alt+0` is pressed, the system shall replace the cursor's line
  with P1's `plan.with_size(line, None)` when that differs from the line.
  - Threshold: `keys_on_line.alt0_drops_size`, `alt0_no_size` (unchanged),
    `alt0_keeps_number_in_name` (`Fase 2 5d` → `Fase 2 ~`, read as the stage `Fase 2` with no
    typed size: R-OWN-8-1) and `alt0_on_tilde` (unchanged); 4/4.
  - *NC:* drop the last word of digits: `Fase 2 5d` becomes `Fase 2`, read as `Fase` sized 2:
    RED. (TC-6835)
- **LLR-5845.4 — Event.** When `alt+s` is pressed, the system shall replace the cursor's line
  with P1's `plan.with_solo(line, True)`, or with `plan.with_solo(line, False)` when the first
  leaves the line as it is.
  - Threshold: `keys_on_line.alts_adds_solo`, `alts_drops_solo`, `alts_drops_solo_unspaced`,
    `alts_drops_solo_run`, `alts_drops_solo_keeps_bar`, `alts_keeps_alongside`,
    `alts_keeps_indent`; 7/7.
  - *NC:* toggle a leading `! ` as text: `!QA` becomes `! !QA`: RED. (TC-6836)
  - Threshold (E5, E5-B8-3, through LLR-5820.14): `alt+s` on `! by mar 26` and on
    `! - Mockups 3` leaves the line and the cursor as they are, no `s` typed; the reading holds
    that one solo stage, no deadline, no problem; 2/2.
  - *NC:* the E4 tree's `with_solo` → the line becomes `by mar 26`, a deadline: RED.
    (TC-E5-B8-3)
- **LLR-5845.5 — If `alt+1`…`alt+6`, `alt+0` or `alt+s` is pressed on a line the helper
  returns unchanged — a task line, the deadline line, a blank line — then the system shall
  leave the text and the cursor as they are and insert no character.**
  - Threshold: `keys_on_line.alt5_on_task`, `alt5_on_deadline`, `alt5_on_blank`,
    `alts_on_task`; text bytes unchanged, no key inserted (`5`, `s`, `¶`); 4/4. (A stage line
    that holds a problem is rewritten: LLR-5845.2, item (i).)
  - *NC:* insert the key's character when the helper changes nothing: `  - Mockups` gains a
    `5`: RED. (TC-6837)
- **LLR-5845.6 — State.** While the Plan is open, the system shall run no action of the seat
  but `quit` for a key pressed. (What `quit` asks while a draft waits is P3's HLR-5860.)
  - Threshold: typing `qayu4?;BjkhlE` into the field → the text holds exactly those
    characters, and the view mode, the selection, the undo stack and the screen stack below the
    Plan are unchanged; `tab` changes nothing; 2/2.
  - *NC:* leave the Plan out of `check_action`'s holders: `j` moves the hidden board's
    selection (a priority seat binding): RED. (TC-6838)
- **LLR-5845.7 — Ubiquitous.** The system shall bind on the Plan, and on the seat for `p`,
  only keys that Textual 8.2.8 (with the shipped `_unshadow_alt_digits`) reads as their bound
  name from both the legacy form Windows Terminal sends and the kitty keyboard protocol form.
  - Threshold: `key_delivery`: `p`, `ctrl+s`, `escape`, `alt+0`…`alt+6`, `alt+s`, `enter`, and
    `tilde` (the `~` the field takes as text, item (n)) → the bound name in both forms (13 keys
    × 2); the Plan's bindings hold none of `alt+7`, `alt+8`, `alt+9` (legacy `pilcrow_sign`,
    `bullet`, `ª`); 27/27. (`Q`'s delivery is P3's; `~` as an AltGr dead key on the owner's
    layout is checked live: `key_delivery_tables.tilde_dead_key`.)
  - *NC:* bind `alt+7`: the binding exists while its legacy form reads `pilcrow_sign`: RED.
    (TC-6839)

### 4.7 Hostile text (HLR-5846)

- **LLR-5846.1 — If an edit (typed, pasted or by an `alt` key) would make the text longer than
  `constants.text_max` characters, then the system shall keep the text as it was and show the
  notice `copy.text_cap`.**
  - Threshold: a 19,999-character text plus a typed `x` → accepted (20,000); then a typed `y`
    → refused, the notice `copy_examples.text_cap` once, the text unchanged; a 25,000-character
    paste into an empty field → refused, the field empty; 3/3.
  - *NC:* cut the paste at the cap instead: the field holds 20,000 characters of it: RED.
    (TC-6840)
- **LLR-5846.2 — If pasted text holds control characters, then the system shall insert it with
  `\r\n` and `\r` read as `\n` and every other control character removed by the shipped
  `models.strip_controls` (tab and newline kept).**
  - Threshold: `paste.mixed.raw` → the field gains `paste.mixed.clean`;
    `paste.only_controls.raw` → nothing inserted; `paste.tab_kept.raw` → `paste.tab_kept.clean`;
    3/3.
  - *NC:* insert the paste raw: the text holds `\x07`: RED. (TC-6841)
- **LLR-5846.3 — Ubiquitous.** The system shall paint every typed and stored string — step
  names, problem texts, project, stage, slot and board names — through the shipped
  `views._plain_line` and then as literal cells cut by cell width, never through a markup
  parser (E3-P2-12).
  - Threshold: steps named `[LINK=http://e]x`, `:smile: [b]y[/b]` and `x\\\` (x and three
    backslashes), a board named `[b]Dev[/b]` and another project named `[on red]Acme` → the
    screen stays up and each string is painted as typed in the read-back, the WHERE rows and
    the board rows; a step named `日本語 🚀 Diseño` → every row is exactly the width; a project
    named `plain_line.stored` (`Acme\nX\tY`) with a finished `Diseño` on another board and a
    solo stage on the open board → its WHERE detail and its slot row read `plain_line.painted`
    / `plain_line.slot_label` on one row each; the markup census
    (`tests/test_markup_census.py`) finds every Plan sink markup-inert with no new exemption;
    4/4.
  - *NC:* build the read-back with `Text.from_markup`: `[LINK=http://e]x` raises: RED.
    (TC-6842)
- **LLR-5846.4 — If a date of the reading — a row's start or end, the deadline, a solo slot —
  lies within 8 days of the calendar's limits, then the system shall draw the axis clamped as
  the stage gantt clamps it (LLR-5729.4) and raise nothing.**
  - Threshold: the texts `Diseño 3\nby 9999-12-30` and `Diseño 3\nby 0001-01-02` (each read by
    P1 as a deadline or a problem) → the Plan paints, no `OverflowError`; 2/2. (P1 learns from
    no edge day and holds no slot out of reach, R-E3-B8-7; the clamp stays as the guard.)
  - *NC:* add the two-day margin unclamped: `date.max` + 2 days raises: RED. (TC-6843)
  - Threshold (E5, R-E4-B8-26; P1's `busy_solo` stood in, since P1 holds no slot past 20
    years): a solo slot to `date.max` in the Plan of `Diseño 3` → it paints, status line empty;
    the Plan's reading with a slot from `date.min` given to `plan_axis` → an axis that starts
    inside the calendar; 2/2. (P1's `schedule` is not built for a slot from `date.min`, which
    its guard never yields: that arm stays at `plan_axis`.)

### 4.8 The draft (HLR-5847)

- **LLR-5847.1 — Event.** When the text changes, the system shall hold it as the draft of the
  planned project of that board before the preview runs (R-E3-B8-9).
  - Threshold: type `scenarios.typed.text` → after each key, before the idle, the draft's
    `text` equals the field's text; with the preview patched to raise (TC-6870) the draft still
    equals the text; `esc` → the kanban with `Accesos a SAP` selected, the view mode, the focus
    and the board file's bytes unchanged, and `p` reopens with that text (TC-6845); 3/3. (The
    draft after a keep is P3's LLR-5860.7.)
  - *NC:* hold the draft only on `esc`: a failed preview's key is not in the draft: RED.
    (TC-6844)
- **LLR-5847.2 — Event.** When `p` opens the Plan on a project that has a draft, the system
  shall load the draft into the field with the cursor at the end of its last line.
  - Threshold: after TC-6844, `p` → the field holds `scenarios.typed.text`, the cursor at
    (`draft_cursor.row`, `draft_cursor.column`); another project (`Mudanza de oficina` after a
    board switch) → empty; 2/2.
  - *NC:* load the draft of the last project opened: Mudanza shows Portal Globex's text: RED.
    (TC-6845)
- **LLR-5847.3 — Ubiquitous.** The system shall key each draft by `(boards._key(board.path),
  project_id)` — the board file's registry key, one spelling per file (absolute, resolved,
  case-normalised on Windows), that `p`, `esc`, the keep, its undo and the quit question all
  use (E5-B8-4; was the path as the app holds it) — hold in it the text and the project's name
  (`draft_key`), and write no draft to any file.
  - Threshold: two boards each with a project id `p-globex`, a draft typed on each → each
    reopens with its own, and each entry's `project` is its board's project name; after
    quitting, no file under the home folder or the boards' folders holds any draft line (byte
    search for `Revisión con Globex`); 3/3.
  - *NC:* key by project id only: the second board's Plan opens with the first's draft: RED.
    (TC-6846)
  - Threshold (E5, E5-B8-4): Desarrollo opened by `taskboard --open` with a relative path (and,
    on windows-latest, a case-changed one), the scenario typed, `esc`, a switch to Comercial and
    back → `p` shows the typed text; the drafts hold one entry, under `_key`; the quit question
    names Portal Globex once; 2/2.
  - *NC:* key by `str(board.path)` (the E4 tree) → the field is empty after the switch back,
    while the quit question keeps naming the lost draft: RED. (TC-E5-B8-4)

### 4.9 Colour (HLR-5852)

- **LLR-5852.1 — Ubiquitous.** The system shall paint `HEX["accent"]` on the Plan only on the
  focus roles `accent_roles`: the ruler's today label and today marks, the field's today rule,
  the read-back's `▸`, and the field's own cursor and focus.
  - Threshold: every accent-styled run of the painted Plan at 196×62 for `scenarios.typed`,
    `scenarios.deadline` and `scenarios.late`, and of the empty Plan, lies on those cells;
    the census sees at least one accent run (non-vacuity); 4/4.
  - *NC:* paint the hint row in the accent: an accent run on row 6: RED. (TC-6864)
- **LLR-5852.2 — Ubiquitous.** The system shall draw each mark of the Plan in its tone of
  `tones` — the title bold bright, the typed and estimated bars in the project's hue, the wait
  run `┄` in `soon`, the solo `!` in `hd`, the task run in `dim`, the deadline `▼`/`┊`/chip in
  `bright` when the plan fits and `over` when it does not, problem rows in `over`, the cursor
  line's bar area on `cursor_line_bg`.
  - Threshold: at 196×62 the painted style of each mark in `scenarios.typed` and
    `scenarios.late` equals its `tones` entry's hex (and bold); 2/2 frames.
  - *NC:* draw `┄` in the project's hue: the wait run is cyan: RED. (TC-6865)

## 5. Acceptance tests (black-box, through keys)

- **AT-5840** — `p` on the fixture board: kanban, `Accesos a SAP` selected, `p` → the Plan for
  Portal Globex, empty, focused; `esc`; `3`, `p` → `copy.refuse_not_kanban`; `4`, select
  `Pruebas de carga`, `p` → `copy_examples.refuse_has_stages`; an Inbox card, `p` →
  `copy.refuse_no_project`; `#` lens, `p` → `copy.refuse_lens_plan`; the seat's `p` row and the
  `?` help; a board with no project → the hint names `Q`.
  - Covers HLR-5840, LLR-5840.1–.7.
- **AT-5841** — the frame: type `scenarios.typed.text` at 196×62, 194×29 and 80×24 → row order,
  widths (`layout`), field heights, the axis (`axis`), the ruler label, the bottom rows (the
  clock row ticking through `_tick`, P0's `StatusRow`); 40 lines at 194×29 scrolled → each
  row's bar is its line's; every painted glyph in `glyphs`; 60×16 and 40×12 paint.
  - Covers HLR-5841, LLR-5841.1–.8.
- **AT-5842** — the bars, live: type the round's text, then line 10 key by key with pauses →
  after each idle the rows follow (`scenarios.live`), and in a burst one preview runs; the
  `typed`, `deadline`, `late`, `default` rows (chips, fills, wait run, task runs, `▼`/`┊`, a
  problem row); the stage gantt and the shipped gantt byte-identical; the perf fixture under
  the threshold; the date change re-reads.
  - Covers HLR-5842, LLR-5842.1–.10.
- **AT-5843** — the words: the header (left and three right forms), the read-back on seven
  line kinds, the PLAN verdicts (the no-clear form among them), the wait row named by
  `Row.behind`, a failing preview on the status line.
  - Covers HLR-5843, LLR-5843.1–.6.
- **AT-5844** — the foot on a registry with one unreadable board and a FIFO: WHERE rows and the
  unreadable row, solo slots (an overdue active one), the board rows, the overflow at 194×29
  and 80×24, the empty Plan's seven cues; each other board read once, quietly, with its own
  calendar; no file read or written while typing.
  - Covers HLR-5844, LLR-5844.1–.8.
- **AT-5845** — the keys as the terminals send them: `alt+5` on Capacitación (shot `sizekey`),
  `alt+3` on `Desarrollo 3w` and `QA 2W`, `alt+0` on `Fase 2 5d`, `alt+s` (seven shapes), the
  keys on a task, deadline and blank line; letters and `~` typed are text; the key line at the
  three sizes; the delivery table.
  - Covers HLR-5845, LLR-5845.1–.7.
- **AT-5846** — hostile text: the cap (typed and pasted), the cleaned paste, the markup, wide and
  newline/tab payloads painted literally, the calendar-end dates.
  - Covers HLR-5846, LLR-5846.1–.4.
- **AT-5847** — the draft: type → held on each key, a failing preview loses nothing; `esc`, `p`
  again → the text back; a board switch and another project → empty; two boards with the same
  project id → each its own; quit → no file holds it.
  - Covers HLR-5847, LLR-5847.1–.3.
- **AT-5852** — the colour census of the Plan: accent only on the focus roles; each mark's tone.
  - Covers HLR-5852, LLR-5852.1–.2.

## 6. Slice of functions to change (verified at file:line on `c9fe665`; E3: rows 11, 12, 17 and the `Q` half of row 13 moved to P3)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | plan_view.py (new) | `PlanView(Screen[None])`: `BINDINGS`, `DEFAULT_CSS`, `__init__(project_id, board_path, draft)`, `compose`, `on_mount`, `on_resize` | new: the pushed screen; priority bindings `ctrl+s` (its action `keep` is P3's hook), `escape`, `alt+1`…`alt+6`, `alt+0`, `alt+s`; composes the head `Static`, the field and the bars `Static` side by side, the foot `Static`, a `Ribbon` and P0's `StatusRow` (I-P0-3) and the key line; builds the index and the solo slots once on mount (`readable_boards`, P1's `finished_stages` and `busy_solo`); no interval of its own (E3-P2-13) | LLR-5840.1, LLR-5841.1, .2, .3, .6, .8, LLR-5844.2, .8, LLR-5845.6, .7 |
| 2 | plan_view.py (new) | `PlanArea(TextArea)`: `_on_paste`, `edit`, `watch_scroll_y` | new: the field; the paste cleaned (`strip_controls`, CR → LF), every edit refused past 20,000 characters, the scroll reported for the bars | LLR-5841.4, LLR-5846.1, .2 |
| 3 | plan_view.py (new) | `PlanView.on_text_area_changed`, `on_text_area_selection_changed`, `_preview`, `_paint`, `on_date_change` | new: on each change the draft is held, then the 120 ms idle timer is (re)armed; `_preview` runs the reading (P1's `read_plan`/`size_of`/`schedule`) and the repaint once per idle, total (a failure → `copy.preview_failed` on the Plan's status line, R-E3-B8-9); a cursor move, a scroll or a resize repaints only; the date change re-reads | LLR-5842.7, .8, .10, LLR-5843.6, LLR-5844.2, LLR-5847.1 |
| 4 | plan_view.py (new) | pure renderers, each `-> Text` built from pieces (census-inert): `plan_widths`, `field_height`, `plan_axis`, `header_text`, `legend_text`, `ruler_texts`, `project_row`, `line_row`, `readback_text`, `verdict_rows`, `wait_rows`, `where_rows`, `slot_rows`, `board_rows`, `cue_rows`, `rule_text`, `foot_rows` | new: every row of the frame from the reading, the axis and the widths; every stored or typed string through `views._plain_line`, then literal cells cut by `views.fit`; the bars through `views.stage_cells` and the ground through `views.gantt_field_text`; the wait label from `Row.behind`; the no-clear verdict | LLR-5841.1, .2, .3, .5, .7, .8, LLR-5842.1–.6, LLR-5843.1–.5, LLR-5844.1, .3–.7, LLR-5846.3, .4, LLR-5852.1, .2 |
| 5 | plan_view.py (new) | `PlanView.action_size(n)`, `action_solo` | new: the cursor's line through P1's `plan.with_size` / `plan.with_solo` (I-P1-7), replaced through the field (so the cap applies) only when the helper changes it, the cursor at the line's end; no grammar of P2's own (`size_line`/`solo_line` withdrawn, R-E3-B8-5) | LLR-5845.2–.5 |
| 6 | plan_view.py (new) | `PlanView.action_close` | new: `esc` pops the Plan (the draft is already held, row 3) | LLR-5847.1 |
| 7 | plan_view.py (new) | `readable_boards(app)` | new: `(key, name, board, models.board_calendar(board))` of the open board as held and of every other active board read through `read_board_quiet`, and the count of the unreadable ones (`solo_slots` withdrawn: P1's `busy_solo`, item (c)) | LLR-5844.2, .3, .8 |
| 8 | app.py | `TaskboardApp.__init__` (`3018`…, beside `_undo_stack` `3074`) | add `plan_drafts: dict[tuple[str, str], dict]` (session only; `{"text", "project"}`, P3 adds `kept`) | LLR-5847.1–.3 |
| 9 | app.py | new `TaskboardApp.action_plan` (beside `action_add_project` `7038`) | new: the lens refusal (`_board_wide_refusal("Plan")`), the kanban check, the project resolution (focus, else the selected card), the stages check, the push with the draft | LLR-5840.1–.5, LLR-5847.2 |
| 10 | app.py | `TaskboardApp.check_action` (`3147`) | add `PlanView` to the screens that hold the seat (`BoardsHome`, … `CaptureView`) | LLR-5845.6 |
| 11 | app.py | `TaskboardApp._tick` (`3929`; IP-7: P0 edits it too) | P2's lines: update the top screen's `#ribbon` when the top screen is not the default one; at the date change, call `on_date_change` on an open Plan | LLR-5841.6, LLR-5842.10 |
| 12 | app.py | `read_board_quiet` (`1026`; shared with P0's notice) | the board it returns keeps the file's stored `settings` when it is an object (still never saved), so its calendar is its own | LLR-5844.8 |
| 13 | keymap.py | `KEYMAP` row `p` (`180`) | `Key("p", "p", "plan", "Plan", group="misc", bar=False)`; the `Q` row is P3's | LLR-5840.6 |
| 14 | views.py | `_stage_cells` (`4244`) | add the keyword `fill: str = "━"` drawn between `┣` and `┫`; the default keeps every shipped frame | LLR-5842.1, .9 |
| 15 | views.py | new `stage_cells(ax, start, end, tone, today, fill="━")` (beside `_stage_cells`) | new: the public name of the one bar drawing for dates (a `Stage` stub over `_stage_cells`) | LLR-5842.1, LLR-5844.4, .5 |
| 16 | views.py | new `gantt_field_text(cells, ax, guides, weekends) -> Text` and `gantt_ruler_texts(ax, today, marks) -> tuple[Text, Text]` (beside `_gantt_field` `3323`, `gantt_month_row` `3508`) | new: the shipped ground and ruler, as Rich `Text` for a Textual screen (the cells hold app glyphs only; no stored string) | LLR-5841.5, LLR-5842.1–.6, LLR-5846.3 |
| 17 | views.py | `render_swimlanes` (`2016`), `_kanban_matrix` (`7503`) | the empty-board hint names `Q` (`views_hints`) | LLR-5840.7 |

**Count:** 17 slice units in 4 source files — `taskboard/plan_view.py` (new), `taskboard/app.py`,
`taskboard/keymap.py`, `taskboard/views.py`; inside the cap of 4 and the commission's named
files. README.md is P3's (R-E3-B8-2).

No change to `action_add_project`/`_on_project_added` (P3 re-binds them to `Q`), to
`board_lanes` (no longer used by the Plan), `say_outcome`/`_outcome`, `_board_wide_refusal`
(reused with the verb `Plan`), `views.gantt_axis`, `gantt_month_row`, `gantt_day_row`,
`_gantt_field`, `_plain_line`, `board_chip_text`, `header`, `fit` (reused), `keymap.key_line`
(reused), `ribbon.Ribbon`, P0's `ribbon.StatusRow` (composed), `models.*`, `dates.*`,
`modals.py` (`_unshadow_alt_digits` is reused as shipped), or any test file. Test files that
press `p` to open the new-project form change to `Q` in P3's E4 (`e1-notes.md` §4 and
`incP3/01-requirements.md`).

## 7. Windows-first key record

Textual 8.2.8 (`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`). On
Windows the driver reads `KEY_EVENT` records' `uChar` with the console in
`ENABLE_VIRTUAL_TERMINAL_INPUT` and feeds them to `XTermParser` (`drivers/win32.py:265-292`);
Windows Terminal 1.24 answers no kitty flags (incC evidence `wt-kitty-query.log`), so `alt+<x>`
arrives as `ESC <x>`. Textual's table maps `ESC 0`…`ESC 9` to macOS Option glyphs
(`_ansi_sequences.py:384-394`); the shipped `modals._unshadow_alt_digits` (LLR-4203.16) removes
`ESC 0`…`ESC 6` only. On kitty the driver asks for flag 1 (`linux_driver.py:292`), so `alt+<x>`
and `ctrl+<x>` arrive as `CSI <code>;<mods>u`, and shifted letters arrive as text. Every row
below was run through the parser (`examples.json` `key_delivery`, `e1-notes.md` §checks).

| key | Windows Terminal (legacy) | kitty (flag 1) | latam layout | bound? |
|---|---|---|---|---|
| `p` | `p` → `p` | `p` → `p` | unshifted | yes (seat) |
| `Q` | `Q` → `Q` | `Q` → `Q` (text) | shift+q; Caps Lock inverts `q`/`Q` | P3 (seat; R-OWN-8-3 is the quit question) |
| `ctrl+s` | `\x13` → `ctrl+s` | `CSI 115;5u` → `ctrl+s` | — | yes (Plan, priority; shipped in Setup) |
| `esc` | `ESC` (100 ms floor) → `escape` | `CSI 27u` → `escape` | — | yes (Plan, priority) |
| `alt+1`…`alt+6`, `alt+0` | `ESC <d>` → `alt+<d>` (unshadowed) | `CSI <48+d>;3u` → `alt+<d>` | digits unshifted | yes (Plan, priority) |
| `alt+7`, `alt+8`, `alt+9` | `ESC <d>` → `pilcrow_sign`, `bullet`, `ª` | → `alt+<d>` | — | **no — dropped**; `7d`…`2w` are typed |
| `alt+s` | `ESC s` → `alt+s` | `CSI 115;3u` → `alt+s` | — | yes (Plan, priority; shipped in forms) |
| `↵` | `\r` → `enter` | `\r` → `enter` | — | the field's own newline |
| `~` | `~` → `tilde` | `~` → `tilde` (text) | AltGr on latam (a dead key on some Spanish layouts: not checked here, item (n)) | text (LLR-5845.7) |
| letters, digits, `ñ`, `|`, `!`, `-`, space typed in the field | the character | the character (text) | `|` is the unshifted key left of `1`; `!` is shift+`1` (E3-P2-21) | text (LLR-5845.6) |

herdr (the owner's multiplexer on kitty) forwards the kitty protocol and swallows only
`ctrl+b` (memory, measured 2026-12-08); it is not available here, so E5's real-terminal capture
on kitty and the owner's Windows Terminal pass confirm the table.

## 8. Counts

After the E3 split (R-E3-B8-1): 9 HLR (5840..5847, 5852), 55 LLR (5840.1–.7, 5841.1–.8,
5842.1–.10, 5843.1–.6, 5844.1–.8, 5845.1–.7, 5846.1–.4, 5847.1–.3, 5852.1–.2), 9 AT, 55 TC
(TC-6800..6846, TC-6864, TC-6865, TC-6867..6872); **64 requirements**, plus the 2 amended canon
rows below; 4 source files, 17 slice units. Under the commission's ~80 mark. P3 holds the 22
moved requirements and its own (`incP3/01-requirements.md`).

E5 (`00-e5-rulings.md`): thresholds added to LLR-5841.8, 5843.5, 5844.8, 5846.4 (R-E4-B8-26's
mutant gaps), LLR-5845.4 (E5-B8-3) and LLR-5847.3 (E5-B8-4, the drafts keyed by `boards._key`);
P2's share of E5-B8-6: the unread `LEGEND_LEFT`, `LEGEND_FULL`, `LEGEND_SHORT` removed (the
legend's copy is written once, in `legend_text`). No requirement added.

## Amended or superseded canon requirements

| canon id | status | reason / change |
|---|---|---|
| LLR-5624.5 | amended | the board-wide keys gain `p` with the verb `Plan` (LLR-5840.5); `Q` with the verb `New project` is P3's half of the same row (its LLR-5851.4). |
| LLR-5722.2 | amended (extended) | the one bar drawing takes a fill: `━` on the stage gantt (unchanged), `╍` for the Plan's estimated size (LLR-5842.1, .9). |

The `p` → `Q` amendments of LLR-5604.1, LLR-5607.1, LLR-5607.3, LLR-5704.1, LLR-5704.8 and
LLR-5708.2 moved to P3 with the key (`incP3/01-requirements.md`).

Checked and left unchanged: LLR-4203.16 (the unshadowing stays 0–6; the Plan drops
`alt+7`…`alt+9` instead of extending it in `modals.py`, outside this increment's files),
HLR-1603 (the help's pinned line stays visible — with `p Plan` alone its rows do not change
but at 192 cells, 2 → 1, `help_global.rows`; the growth at 103 cells comes with P3's `Q`;
re-run on the merged seat with P0's `y` row, R-E4-B8-14), HLR-201/HLR-202 (applied by
LLR-5852.1/.2 and the key line's shipped style), HLR-401 (applied by LLR-5846.3), LLR-5729.4
(the axis clamp, applied by LLR-5846.4), LLR-2202.2 (a non-regular path is unreadable, applied
by LLR-5844.3). No canon requirement is superseded.

## Questions for the conductor

See `e1-notes.md`: rulings R-E1-P2-1..7, interface proposals IP-1..IP-8, owner questions
Q-P2-1..2 (answered: R-OWN-8-2, R-OWN-8-3, both now P3's). The E3 seams are in
`e3-corrections.md` § "For the conductor".

## Moved to P3 (R-E3-B8-1)

The rows below now live in `incP3/01-requirements.md` with the same ids; this list only points
there, and this file no longer defines them.

- The keep: HLR-5848 with LLR-5848.1 to LLR-5848.6, AT-5848, TC-6847 to TC-6852.
- The refusals: HLR-5849 with LLR-5849.1 to LLR-5849.4 (LLR-5849.3 withdrawn there, E3-P2-7),
  AT-5849, TC-6853 to TC-6856.
- The undo: HLR-5850 with LLR-5850.1 to LLR-5850.4, AT-5850, TC-6857 to TC-6859 and TC-6866.
- `Q` New project: HLR-5851 with LLR-5851.1 to LLR-5851.4, AT-5851, TC-6860 to TC-6863; the
  README rows; the `p` → `Q` canon amendments.
- The E3 additions for these (R-OWN-8-2, R-OWN-8-3, E3-P2-4's law and `modals.py` string,
  E3-P2-14, E3-P2-15) start at HLR-5860 / AT-5860 / TC-6900 in P3.
