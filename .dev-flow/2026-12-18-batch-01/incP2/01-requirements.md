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
> - Ids: US-5808..5810, HLR-5840..5852, LLR-5840.1..5852.2, AT-5840..5852, TC-6800..6866.
> - Every computed value — widths, row counts, dates, chips, headers, sources, outcome texts,
>   key lines, glyph widths, key delivery — is read from `incP2/examples/examples.json`,
>   produced by `examples/compute_examples.py` (project interpreter, any cwd; it forces a
>   throwaway HOME before importing `taskboard`, freezes TODAY at Friday 2026-12-18 and
>   writes only `examples.json`). Each threshold names its key. None is typed by hand.
> - **The engine.** P1's `taskboard/plan.py` does not exist yet. The script uses it when it is
>   importable and otherwise a mirror of `interfaces.md` §P1→P2 (`provenance.engine`). Every
>   date, size and source below is therefore an illustration of the format until E3 re-runs
>   the script against P1's module. The tests compute their expected texts from P1's real
>   output through the formats pinned here (tester card rule 2); a difference between the
>   mirror and P1 is a seam to rule on, never a value to retype.
> - TODAY for every threshold is `examples.json` `fixture.today` (`fixture.today_weekday`).
> - A value in parentheses after a key is that key's value in the run of 2026-12-18 (the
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
- The live reading: every keystroke re-reads the text through P1's engine and repaints, with a
  bounded cost on a 500-task board and no file read or written while the Plan is open.
- The Plan's keys: `ctrl+s` Keep, `esc` Close (the draft waits), `alt+1…6` Size, `alt+0` Size
  from history, `alt+s` Solo, `↵` New line; their delivery on Windows Terminal and kitty
  (latam layout, kitty keyboard protocol on). `alt+7`, `alt+8`, `alt+9` are dropped (§7).
- Hostile text in the field: size, pasted control characters, markup, wide characters, dates
  at the calendar's ends; an inaccessible board (another board that cannot be read; the open
  board that cannot be written).
- The draft kept per project for the session (never written to disk).
- `ctrl+s`: P1's `plan_records` stages and tasks added to the board with one write and one
  undo entry; the outcome line; the gantt focused on the project; the refusals (problems in
  the text, no stage, more than 32 stages, a failed write); the board changed on disk meanwhile
  (the existing rule, HLR-2409: the last save wins).
- `u` after a keep removes exactly what the keep added.
- `p` is Plan and New project moves to `Q`: the key seat, the `?` help and the README rows.
- The colour budget (HLR-201) on the Plan, and every glyph the Plan draws measuring one cell
  (COMMISSION "Capture honesty").
- `views.py`: the stage gantt's one bar drawing gains the `╍` fill for an estimated size, and
  the field and ruler as Rich `Text` for a Textual screen (no second drawing).

**Not in:**
- The grammar, the sizing ladder, the scheduling and `Stage.solo` (P1, `taskboard/plan.py`,
  `models.py`). P2 consumes them only through `interfaces.md` §P1→P2 (and the proposals in
  `e1-notes.md`).
- The notice tray, the toast on the clock row and the status-line counter (P0). P2 composes the
  clock row and the status line on the Plan; what P0 paints there is P0's (seam IP-6).
- Re-planning a project that has stages; `from <day>`; three-point sizes; `<` predecessors; the
  Plan inside the `#` lens; keeping the draft across sessions; the mouse on the Plan view
  (COMMISSION "Not in this batch"). A click or the wheel in the field does what Textual's
  `TextArea` does, and no requirement covers it.
- Drawing `!` for a solo stage on the stage gantt after a keep (the kept shot shows none).
- The project's own dates: a keep writes no `start_date`/`due_date` on the project (Q-P2-1).
- Any change to `modals.py`, `strip.py`, `models.py`, `dates.py`, `plan.py`, `tray.py`, or to
  another board's file.

**Definitions.**
- *The Plan*: the full screen `PlanView` that `p` pushes for one project (*the planned
  project*) of the open board. It is not a modal.
- *The field*: the Plan's one text input (a Textual `TextArea` without soft wrap, so one line of
  text is one row). *The text*: its content. *The draft*: the text kept for the session.
- *The reading*: P1's `read_plan(text, TODAY)`, then `size_of(step, finished, <open board
  name>)` for each step, then `schedule(steps, sizes, busy_solo, <open board calendar>, TODAY,
  deadline)`.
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
- *Solo slots*: the `(start, end)` of every stage of the open board's other unarchived
  projects whose `Stage.solo` is True, whose state is not `done`, whose dates read, and whose
  end is on or after TODAY; each carries the label `<project> · <stage>`.
- *Readable boards*: the open board as this window holds it, and every other active board of
  the registry that reads without error (`app.board_lanes`); *unreadable boards* are the
  others.
- *Width tiers* (`examples.json` `layout`): at a width `w` ≥ 150 the field is 34 cells and the
  size chip 10; at 100 ≤ w < 150, 30 and 9; below 100, 24 and 7; the end chip is 7 at w ≥ 100,
  else 6; the gantt field takes the rest after three one-cell gutters.
- *The seat*: `keymap.KEYMAP`. *Seat actions*: the actions it binds.
- *Notices*: every refusal and warning of this file is an app notice with title `Plan` (unless
  another title is named), severity `warning`, markup off. Their exact texts are in
  `examples.json` `copy` with `<placeholders>`.
- *The outcome seat*: `TaskboardApp._outcome(text, undo, title)` (the status line; ` · u undo`
  appended when `undo`).

## 2. Source user stories

- **US-5808 (US-P2-1) — The Plan view.** As the owner, `p` on a project without stages, from
  the kanban, opens the Plan: the typed lines on the left, each line's stage bar on the same
  row, live; below them, where each `~` comes from; below that, the board's other projects in
  those weeks.
- **US-5809 (US-P2-2) — Keep.** `ctrl+s` creates the stages and their tasks with one undo.
  `esc` closes the Plan, and the draft waits for the rest of the session.
- **US-5810 (US-P2-3) — The keys move.** `p` is Plan, and New project moves to `Q` (the owner:
  «p para Plan, nuevo proyecto en Q»).

## 3. High-level requirements

### HLR-5840 — `p` opens the Plan from the kanban
- **Traceability:** US-5808 · US-5810 · COMMISSION P2 · LLR-5624.5.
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
  "Capture honesty".
- **Statement:** The system shall draw the Plan as the header, the legend, the two-row ruler,
  the project row, the field rows, the foot rows and the three bottom rows, each row exactly the
  screen's width, with the column widths of its width tier and glyphs that each measure one
  cell.
- **Validation:** `test` — the painted screen (`render_strips`) of the pilot at the three
  sizes; layer 0 for the widths and the glyph table.
- **Numeric pass threshold:** all LLR-5841.n thresholds.
- **Acceptance test(s):** AT-5841.
- **Negative control:** fix the field at 34 cells at every width: the 80×24 rows overflow →
  TC-6806 RED.

### HLR-5842 — each line's bar on its own row, live
- **Traceability:** US-5808 · verdict item 1 · shots `typed`, `live`, `deadline`, `late`,
  `sizekey` · LLR-5722.2.
- **Statement:** The system shall draw, on the row of every line of the text, that line's
  stage bar (through the stage gantt's one bar drawing, `━` for a typed size and `╍` for an
  estimated one), its task run, its deadline mark or its problem, redrawn from the new reading
  after every keystroke within the live-cost threshold.
- **Validation:** `test` — the pilot types the round's text key by key; the painted rows are
  read back; layer 0 for the shared drawing.
- **Numeric pass threshold:** all LLR-5842.n thresholds.
- **Acceptance test(s):** AT-5842.
- **Negative control:** draw the bars in a block under the field instead of on each line's
  row: the `Diseño` bar is not on the `Diseño` row → TC-6812 RED.

### HLR-5843 — the header, the read-back and the PLAN summary
- **Traceability:** US-5808 · verdict items 2 and 3 · shots `typed`, `deadline`, `late`.
- **Statement:** The system shall state the plan in words: the header's title and right
  segment (`plan finish …`, `start by … · deadline …` or `▲ <k> wd past the deadline`, with
  `<E> of <S> sizes ~`), the cursor line's read-back, and the PLAN section's verdict and solo
  waits.
- **Validation:** `test` — the painted header, read-back and PLAN rows at 196×62 against the
  formats, with the values computed from P1's reading.
- **Numeric pass threshold:** all LLR-5843.n thresholds.
- **Acceptance test(s):** AT-5843.
- **Negative control:** print the plan's finish in the header while a deadline fits: the
  header lacks `start by` → TC-6822 RED.

### HLR-5844 — where each `~` comes from and the board in those weeks
- **Traceability:** US-5808 · verdict item 2 · shots `typed`, `default` · US-P1-2, US-P1-3.
- **Statement:** The system shall list, under the PLAN summary, the source of every estimated
  size, the board's solo slots and the board's other projects on the plan's axis, from the
  finished stages of every readable board read once when the Plan opens, saying how many
  boards could not be read, and cut the foot with a counted overflow row.
- **Validation:** `test` — the pilot on a two-board registry (one more unreadable board); the
  painted foot; a read/write spy on the board files.
- **Numeric pass threshold:** all LLR-5844.n thresholds.
- **Acceptance test(s):** AT-5844.
- **Negative control:** read the finished stages of the open board only: `Diseño`'s source
  counts 2 stages instead of `scenarios.typed.where` — TC-6826 RED.

### HLR-5845 — the Plan's keys
- **Traceability:** US-5808 · US-5809 · shot `sizekey` · LLR-4203.16 · COMMISSION "Windows
  first".
- **Statement:** The system shall show the Plan's key line, size the cursor's stage line with
  `alt+1`…`alt+6`, give it back to the ladder with `alt+0`, toggle its solo mark with `alt+s`,
  keep every key of the seat from acting while the Plan is open, and bind only keys that reach
  the app on Windows Terminal and on kitty with the kitty keyboard protocol.
- **Validation:** `test` — the pilot with the key names the terminals deliver; Textual
  8.2.8's `XTermParser` fed the legacy and the kitty forms (§7).
- **Numeric pass threshold:** all LLR-5845.n thresholds.
- **Acceptance test(s):** AT-5845.
- **Negative control:** bind `alt+7`…`alt+9`: the key line shows a key Windows Terminal
  delivers as `¶ • ª` → TC-6839 RED.

### HLR-5846 — hostile text in the field
- **Traceability:** US-5808 · brief "hostile input" · HLR-401 · LLR-5729.4.
- **Statement:** The system shall bound the text at 20,000 characters, clean pasted control
  characters, paint every typed or stored string literally at its cell width, and draw dates
  at the calendar's ends without raising.
- **Validation:** `test` — the pilot pastes and types the payloads; the painted screen.
- **Numeric pass threshold:** all LLR-5846.n thresholds.
- **Acceptance test(s):** AT-5846.
- **Negative control:** paint the read-back through a markup parser: `[LINK=http://e]x` kills
  the screen with `MarkupError` → TC-6842 RED.

### HLR-5847 — the draft waits for the session
- **Traceability:** US-5809 · COMMISSION "Not in this batch" (no persistence).
- **Statement:** When `esc` closes the Plan, the system shall keep the text as the draft of
  that board's project for the rest of the session, give it back when `p` opens the Plan on
  that project again, and write it to no file.
- **Validation:** `test` — the pilot: close, reopen, other projects, a board switch; the home
  folder's files before and after.
- **Numeric pass threshold:** all LLR-5847.n thresholds.
- **Acceptance test(s):** AT-5847.
- **Negative control:** key the drafts by project id only: a same-id project on another board
  opens with this board's draft → TC-6846 RED.

### HLR-5848 — `ctrl+s` keeps the plan
- **Traceability:** US-5809 · shot `kept` · interfaces.md `plan_records` · HLR-2409 ·
  LLR-4301.3.
- **Statement:** When `ctrl+s` is pressed on a plan with stages and no problem, the system
  shall add P1's `plan_records` stages to the planned project and their tasks to the board,
  write the board file once, put the outcome on the status line, close the Plan and show the
  gantt focused on the project.
- **Validation:** `test` — the pilot; the board file's bytes; a write spy; the status line.
- **Numeric pass threshold:** all LLR-5848.n thresholds.
- **Acceptance test(s):** AT-5848.
- **Negative control:** add the tasks through `Board.add_task` one by one: the board file is
  written `1 + <T>` times → TC-6849 RED.

### HLR-5849 — `ctrl+s` refuses
- **Traceability:** US-5809 · brief "ctrl+s with problems" · `models.STAGES_MAX` · R-E5-1.
- **Statement:** If `ctrl+s` is pressed on a text with a problem line, with no stage line, with
  more than 32 stages, or when the board file cannot be written, then the system shall keep
  nothing, say why with the exact notice, and leave the Plan open with its text.
- **Validation:** `test` — the pilot; the board file's bytes; `Board.save_atomic`
  monkeypatched to raise `PermissionError`.
- **Numeric pass threshold:** all LLR-5849.n thresholds.
- **Acceptance test(s):** AT-5849.
- **Negative control:** keep the steps that read and skip the problem lines: the board gains
  stages → TC-6853 RED.

### HLR-5850 — one undo
- **Traceability:** US-5809 · shot `kept` (`u undo`) · the undo stack (`action_undo`).
- **Statement:** When `u` is pressed after a keep, the system shall remove exactly the stages
  and tasks that keep added, with one write and one outcome.
- **Validation:** `test` — the pilot: keep, other edits, `u`; the board file's bytes.
- **Numeric pass threshold:** all LLR-5850.n thresholds.
- **Acceptance test(s):** AT-5850.
- **Negative control:** restore the project's stages to `[]` and drop every task created since
  the keep: a task added after the keep is lost → TC-6858 RED.

### HLR-5851 — `Q` is New project
- **Traceability:** US-5810 · PLAN-A §6 (answered 2026-12-17) · HLR-1603 · LLR-5607.3.
- **Statement:** The system shall open the shipped new-project form on `Q` instead of `p`,
  with the seat, the `?` help and the README naming `p` Plan and `Q` New proj.
- **Validation:** `test` — the pilot; `keymap.KEYMAP`; `HelpModal`; the README table.
- **Numeric pass threshold:** all LLR-5851.n thresholds.
- **Acceptance test(s):** AT-5851.
- **Negative control:** keep `p` → `add_project` and add `Q` as a second key for it: `p` opens
  the form → TC-6860 RED.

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
  (the shipped `Ribbon` text, updated every second), a status line and the Plan's key line as
  its three bottom rows.
  - Threshold: at 196×62 the third-from-last row equals the main screen's ribbon text for the
    same instant (a frozen clock), and after the clock advances one second it shows the new
    second; the second-from-last row is a `StatusLine`; 2/2.
  - *NC:* compose no ribbon: the third-from-last row is a foot row: RED. (TC-6810)
- **LLR-5841.7 — Ubiquitous.** The system shall draw every glyph of its own (not a typed or
  stored string) as a character whose cell width is 1 (`rich.cell_len`) and whose East Asian
  Width is N, Na or A.
  - Threshold: the set of characters painted at 196×62, 194×29 and 80×24 for
    `scenarios.typed`, `scenarios.deadline` and `scenarios.late`, minus the characters of the
    text and of stored names, is a subset of `glyphs`, and every entry of `glyphs` has
    `cell_len` 1 and `east_asian_width` in N/Na/A; 9/9 frames.
  - *NC:* draw the solo mark as `🚩` (two cells, East Asian Width W): it is outside `glyphs` and
    its rows are one cell too wide: RED. (TC-6811)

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
    `Feb 8` to the cell before `Feb 15` (`scenarios.typed.waits`); `scenarios.default` line 3
    (`Mudanza`, no wait): chip `~3d !` and no `┄`; 2/2.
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
  - Threshold: the text `Diseño\nby banana` → line 2's row reads `? ` + the problem text of
    line 2 (mirror: `copy_examples.keep_problem`'s message), within the three columns; a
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
- **LLR-5842.7 — Event.** When the text changes, the system shall redraw every row from the
  reading of the new text before it handles the next key.
  - Threshold: `scenarios.live`: after each of the 15 keystrokes of `Soporte inicial` on line
    10 (a pilot `press` and one pause), line 10's row shows that step's `chip` and its bar;
    15/15.
  - *NC:* re-read only on `ctrl+s`: after the first keystroke line 10's row is blank: RED.
    (TC-6818)
- **LLR-5842.8 — Event.** When a key is typed into the field on a board of `perf.tasks` tasks
  (`perf`), the system shall finish the redraw within `perf.threshold_s` seconds, the second
  fastest of `perf.keystrokes` keystrokes.
  - Threshold: the `perf` fixture (500 tasks, 40 projects, 20 staged, 40 done stages, two other
    boards of 200 tasks), the round's 9 lines, 3 keystrokes → second fastest < 0.25 s; 1/1.
  - *NC:* re-read every board file on each keystroke: the second fastest exceeds the threshold
    (and the file-read spy of TC-6827 counts reads): RED. (TC-6819)
- **LLR-5842.9 — Ubiquitous.** The system shall keep the stage gantt and the shipped gantt
  byte-identical to the base when the shared bar drawing draws the Plan's `╍` fill.
  - Threshold: the stage gantt of the fixture board focused on Portal Acme and the shipped
    gantt of a board with no stage, each at 196×62 and 80×24, equal the base frames byte for
    byte; 4/4.
  - *NC:* make `╍` the default fill: the stage gantt's bars change: RED. (TC-6820)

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
  · solo` for a solo step, then ` · <Ddd Mon D> → <Ddd Mon D>`, then ` · waits <w> wd: <label>
  is solo too` when it waited, else ` · <source>` when estimated, else ` · runs alongside the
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
  it ends <Ddd Mon D>` when it does not.
  - Threshold: `scenarios.typed.plan_rule` / `verdict`, `scenarios.deadline.verdict`,
    `scenarios.late.verdict`; 3/3.
  - *NC:* compute `<k>` in calendar days: the `late` arm reads a larger `<k>` than
    `scenarios.late.short`: RED. (TC-6824)
- **LLR-5843.5 — Event.** When a row of the reading waited for a solo slot, the system shall
  draw under the verdict the row `┄ <stage> waits <w> wd: <label> is solo too (<Mon D> instead
  of <Mon D>)`, `<label>` being the solo slot or the plan's solo stage its would-be dates
  overlap.
  - Threshold: `scenarios.typed.waits` (one row); `scenarios.deadline.waits` (none); 2/2.
  - *NC:* name the first solo slot of the board whatever the overlap: a second, later slot is
    named: RED (a fixture with two slots). (TC-6825)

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
  no file, the finished stages and the solo slots being read once, when the Plan opens, from
  the readable boards.
  - Threshold: a spy on `open`/`Path.read_text`/`Path.read_bytes`/`write_atomic` for the board
    files and the home folder: opening the Plan reads each other active board at most once; 20
    keystrokes, 3 `alt` keys and `esc` then read 0 and write 0; 2/2.
  - *NC:* read the finished stages per keystroke: 20 keystrokes read each other board 20
    times: RED. (TC-6827)
- **LLR-5844.3 — If an active board other than the open one cannot be read when the Plan opens
  (missing file, `PermissionError`, unparseable), then the system shall leave its finished
  stages out and draw as the last row of the WHERE section `copy.unreadable_one` or
  `copy.unreadable_many`.**
  - Threshold: a registry of Desarrollo, Operación and one board whose file raises
    `PermissionError` → the row `copy.unreadable_one`; two such boards → `copy_examples.
    unreadable_two`; the sizes are those of `scenarios.typed.where`; 2/2.
  - *NC:* let the unreadable board raise: the Plan does not open: RED. (TC-6828)
- **LLR-5844.4 — Ubiquitous.** The system shall draw after the read-back one row per solo slot
  of the board: `! <project> · <stage>` in the label column, the slot's bar on the Plan's axis
  and its end chip.
  - Threshold: `scenarios.typed.busy_rows` (`! App móvil · QA`, `Feb 12`); the Operación board
    → no row; 2/2.
  - *NC:* include done solo stages: a done solo stage gets a row: RED (fixture arm). (TC-6829)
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
  HOW TO WRITE IT ──…` and the six rows of `copy.cues`.
  - Threshold: the empty text at 196×62 and 194×29 (shots `empty-*`) → the hint on row 6, the
    foot equal to the HOW TO WRITE IT rule and `copy.cues`; 2/2.
  - *NC:* draw the PLAN rule with `0 stages`: the empty foot holds `PLAN`: RED. (TC-6832)

### 4.6 The keys (HLR-5845)

- **LLR-5845.1 — Ubiquitous.** The system shall draw the Plan's key line as the shipped
  `keymap.key_line` of `key_line.pairs` at the screen's width less 2.
  - Threshold: `key_line.196x62`, `key_line.194x29`, `key_line.80x24` (the words dropped from
    the right); 3/3.
  - *NC:* list `alt+1…9`: the line differs from `key_line.196x62`: RED. (TC-6833)
- **LLR-5845.2 — Event.** When `alt+<n>` (n = 1…6) is pressed while the cursor is on a stage
  line, the system shall replace the line's trailing size (its last word when it is digits
  with an optional `d` or `w`) with `<n>`, or append ` <n>` when it has none.
  - Threshold: `keys_on_line.alt5_on_capacitacion`, `keys_on_line.alt3_replaces_3w`; the
    reading then marks the step typed (`scenarios.sizekey`: chip `5d`, bar `━`); 3/3.
  - *NC:* append without replacing: `Desarrollo 3w` becomes `Desarrollo 3w 3`: RED. (TC-6834)
- **LLR-5845.3 — Event.** When `alt+0` is pressed while the cursor is on a stage line, the
  system shall remove the line's trailing size, leaving a line without one unchanged.
  - Threshold: `keys_on_line.alt0_drops_size`, `keys_on_line.alt0_no_size`; 2/2.
  - *NC:* clear the whole line: `Lanzamiento 2` becomes empty: RED. (TC-6835)
- **LLR-5845.4 — Event.** When `alt+s` is pressed while the cursor is on a stage line, the
  system shall add `! ` before the step's name, or remove it when present, keeping the line's
  indentation and a leading `| `.
  - Threshold: `keys_on_line.alts_adds_solo`, `alts_drops_solo`, `alts_keeps_alongside`,
    `alts_keeps_indent`; 4/4.
  - *NC:* put `!` before `|`: `| Integración con SAP` becomes `! | Integración con SAP`: RED.
    (TC-6836)
- **LLR-5845.5 — If `alt+1`…`alt+6`, `alt+0` or `alt+s` is pressed while the cursor is on a
  task line, the deadline line, a problem line or any other line that is not a stage line, then
  the system shall leave the text unchanged.**
  - Threshold: `keys_on_line.alt5_on_task`, `alt5_on_deadline`, `alt5_on_blank`, and `alt+s`
    on a task line; text bytes unchanged, no key inserted (`5`, `s`, `¶`); 4/4.
  - *NC:* size any line: `  - Mockups` becomes `  - Mockups 5`: RED. (TC-6837)
- **LLR-5845.6 — State.** While the Plan is open, the system shall run no action of the seat
  but `quit` for a key pressed.
  - Threshold: typing `qayu4?;BjkhlE` into the field → the text holds exactly those
    characters, and the view mode, the selection, the undo stack and the screen stack below the
    Plan are unchanged; `tab` changes nothing; 2/2.
  - *NC:* leave the Plan out of `check_action`'s holders: `j` moves the hidden board's
    selection (a priority seat binding): RED. (TC-6838)
- **LLR-5845.7 — Ubiquitous.** The system shall bind on the Plan, and on the seat for `p` and
  `Q`, only keys that Textual 8.2.8 (with the shipped `_unshadow_alt_digits`) reads as their
  bound name from both the legacy form Windows Terminal sends and the kitty keyboard protocol
  form.
  - Threshold: `key_delivery`: `p`, `Q`, `ctrl+s`, `escape`, `alt+0`…`alt+6`, `alt+s`, `enter`
    → the bound name in both forms (13 keys × 2); the Plan's bindings hold none of `alt+7`,
    `alt+8`, `alt+9` (legacy `pilcrow_sign`, `bullet`, `ª`); 27/27.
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
  names, problem texts, project, stage and board names — as literal cells cut by cell width,
  never through a markup parser.
  - Threshold: steps named `[LINK=http://e]x`, `:smile: [b]y[/b]` and `x\\\` (x and three
    backslashes), a board named `[b]Dev[/b]` and another project named `[on red]Acme` → the
    screen stays up and each string is painted as typed in the read-back, the WHERE rows and
    the board rows; a step named `日本語 🚀 Diseño` → every row is exactly the width; the
    markup census (`tests/test_markup_census.py`) finds every Plan sink markup-inert with no new
    exemption; 3/3.
  - *NC:* build the read-back with `Text.from_markup`: `[LINK=http://e]x` raises: RED.
    (TC-6842)
- **LLR-5846.4 — If a date of the reading — a row's start or end, the deadline, a solo slot —
  lies within 8 days of the calendar's limits, then the system shall draw the axis clamped as
  the stage gantt clamps it (LLR-5729.4) and raise nothing.**
  - Threshold: the texts `Diseño 3\nby 9999-12-30` and `Diseño 3\nby 0001-01-02` (each read by
    P1 as a deadline or a problem) → the Plan paints, no `OverflowError`; 2/2.
  - *NC:* add the two-day margin unclamped: `date.max` + 2 days raises: RED. (TC-6843)

### 4.8 The draft (HLR-5847)

- **LLR-5847.1 — Event.** When the Plan closes — on `esc`, or after an accepted keep — the
  system shall keep its text as the draft of the planned project of that board.
  - Threshold: type `scenarios.typed.text`, `esc` → the kanban with `Accesos a SAP` selected,
    the view mode, the focus and the board file's bytes unchanged, and `p` reopens with that
    text (TC-6845); keep `scenarios.deadline.text`, `u`, `4`, `p` → the field holds
    `scenarios.deadline.text`; 2/2.
  - *NC:* clear the draft on `esc`: reopening shows an empty field: RED. (TC-6844)
- **LLR-5847.2 — Event.** When `p` opens the Plan on a project that has a draft, the system
  shall load the draft into the field with the cursor at the end of its last line.
  - Threshold: after TC-6844, `p` → the field holds `scenarios.typed.text`, the cursor at
    (`draft_cursor.row`, `draft_cursor.column`); another project (`Mudanza de oficina` after a
    board switch) → empty; 2/2.
  - *NC:* load the draft of the last project opened: Mudanza shows Portal Globex's text: RED.
    (TC-6845)
- **LLR-5847.3 — Ubiquitous.** The system shall key each draft by the board file and the
  project id and write no draft to any file.
  - Threshold: two boards each with a project id `p-globex`, a draft typed on each → each
    reopens with its own; after quitting, no file under the home folder or the boards' folders
    holds any draft line (byte search for `Revisión con Globex`); 2/2.
  - *NC:* key by project id only: the second board's Plan opens with the first's draft: RED.
    (TC-6846)

### 4.9 Keep (HLR-5848)

- **LLR-5848.1 — Event.** When `ctrl+s` is pressed and the reading holds at least one step, no
  problem and at most 32 steps, the system shall append the stages of
  `plan_records(schedule, project_id)` to the planned project's stages and its tasks to the
  board's tasks, each task in the board's first phase.
  - Threshold: `scenarios.deadline.text` → the project's stages equal P1's records in order
    (`scenarios.deadline.rows`: 7 names, starts and ends) and 2 new tasks `Mockups`, `Revisión
    con Globex` with stage `Diseño`'s id, dates `Diseño`'s, phase `Backlog`; the three existing
    tasks unchanged; 3/3.
  - *NC:* drop the tasks: the board has 3 tasks of the project, not 5: RED. (TC-6847)
- **LLR-5848.2 — Event.** When a keep adds tasks, the system shall stamp every task it adds
  that carries no `created` with one and the same `models.stamp()` value (LLR-4301.3's rule).
  - Threshold: the 2 tasks of TC-6847 share one `created`, set during the keep; 1/1.
    (`history.jsonl` stays untouched: LLR-5848.3.)
  - *NC:* stamp each task with its own clock read across a second boundary (a patched clock):
    two stamps: RED. (TC-6848)
- **LLR-5848.3 — Event.** When a keep is accepted, the system shall write the open board's file
  exactly once, atomically, and write no other file.
  - Threshold: a spy on `Board.save`, `Board.save_atomic`, `write_atomic` and `history.append`
    → 1 call of `save_atomic`, 0 others; every other board's bytes and mtime unchanged; 2/2.
  - *NC:* `board.add_task` per task: `save` called 2 more times and `history.append` twice:
    RED. (TC-6849)
- **LLR-5848.4 — Event.** When a keep is accepted, the system shall put `copy.outcome` on the
  status line through the outcome seat with the undo suffix.
  - Threshold: `scenarios.deadline.outcome` + ` · u undo` on the status line;
    `scenarios.default.outcome` for the Operación board (`0 tasks`); 2/2.
  - *NC:* toast it through `notify` instead: the status line is blank: RED. (TC-6850)
- **LLR-5848.5 — Event.** When a keep is accepted, the system shall replace the Plan with the
  gantt focused on the planned project, with no stage selected.
  - Threshold: after the keep the screen stack is the main screen only, `view_mode` is
    `gantt`, `focused_project_id` is `p-globex`, `stage_sel` is None, and the frame's head reads
    `◆ GANTT · STAGES (focused: Portal Globex)` (shot `kept`); 2/2.
  - *NC:* leave the view in the kanban: `view_mode` is `kanban`: RED. (TC-6851)
- **LLR-5848.6 — If the board file changed on disk after the board was loaded and before a
  keep, then the system shall write the board as this window holds it with the kept stages and
  tasks, merging nothing (HLR-2409: the last save wins).**
  - Threshold: another process writes a project `Externo` into the board file while the Plan is
    open; `ctrl+s` → the file holds the kept plan and no `Externo`; no extra notice; 1/1.
  - *NC:* reload the file before writing: `Externo` survives: RED. (TC-6852)

### 4.10 Refusals (HLR-5849)

- **LLR-5849.1 — If `ctrl+s` is pressed while the reading holds a problem, then the system
  shall keep nothing and show `copy.keep_problem` for the first problem line, or
  `copy.keep_problem_more` with `<k>` the count of the other problem lines.**
  - Threshold: `Diseño\nby banana` → `copy_examples.keep_problem` (with P1's message), board
    file bytes and undo stack unchanged, the Plan open with the text; two more problem lines →
    `… (and 2 more lines not read)`; 2/2.
  - *NC:* keep the steps that read: the board gains `Diseño`: RED. (TC-6853)
- **LLR-5849.2 — If `ctrl+s` is pressed while the text has no stage line and no problem, then
  the system shall keep nothing and show `copy.keep_empty`.**
  - Threshold: the empty text; a text of blank lines and `by mar 26` only; each → the notice,
    file bytes unchanged; 2/2.
  - *NC:* keep an empty plan: the undo stack gains an entry: RED. (TC-6854)
- **LLR-5849.3 — If `ctrl+s` is pressed while the reading holds more than `constants.
  stages_max` steps, then the system shall keep nothing and show `copy.keep_too_many` with the
  step count.**
  - Threshold: 33 stage lines → `copy_examples.keep_too_many_33`, file bytes unchanged; 32
    lines → kept; 2/2.
  - *NC:* let `normalise_stages` cut to 32: the project gets 32 stages silently: RED.
    (TC-6855)
- **LLR-5849.4 — If the board file cannot be written during a keep (`OSError`,
  `PermissionError`), then the system shall remove the added stages and tasks from memory, push
  no undo entry, show `copy.save_failed` and leave the Plan open with its text.**
  - Threshold: `save_atomic` raising `PermissionError(13, "Permission denied")` →
    `copy_examples.save_failed` once, the project's stages `[]`, the board's tasks as before,
    the undo stack unchanged, the Plan on top with the text; 1/1.
  - *NC:* keep the records in memory: a later save writes them: RED. (TC-6856)

### 4.11 Undo (HLR-5850)

- **LLR-5850.1 — Event.** When a keep is accepted, the system shall push one undo entry naming
  the planned project and the ids of the stages and tasks it added.
  - Threshold: the undo stack grows by exactly 1 entry, `{"plan": {"project_id": "p-globex",
    "stage_ids": [7 ids], "task_ids": [2 ids]}}`; 1/1.
  - *NC:* one entry per stage: the stack grows by 9: RED. (TC-6857)
- **LLR-5850.2 — Event.** When `u` pops a keep's entry, the system shall remove from the
  project the stages with those ids, and from the board the tasks with those ids that are still
  present, with one write of the board file, leaving every other stage and task as it is.
  - Threshold: (a) keep `scenarios.deadline`, `u` → the project's stages `[]`, the board's
    tasks those before the keep, the board file's bytes equal to its bytes before the keep;
    (b) keep, then `P` → `e` renames `Diseño` to `Diseño UX` and adds a stage `Extra` (the form
    pushes no undo entry, HLR-5706), `u` → the project's stages are `Extra` alone, `Mockups`
    and `Revisión con Globex` gone; one `Board.save` per `u`; 2/2. (A task whose stored stage
    names a removed stage reads as no stage through `models.task_stage`, LLR-5701.4.)
  - *NC:* restore the project's stages to their value before the keep (`[]`): arm (b) loses
    `Extra`: RED. (TC-6858)
- **LLR-5850.4 — Event.** When `u` has undone a keep, the system shall put `copy.undo`, with
  the counts of stages and tasks it removed, on the status line through the outcome seat
  without the undo suffix.
  - Threshold: arm (a) of TC-6858 → `scenarios.deadline.undo`; keep, then `P` → `e` deletes
    the kept stage `Lanzamiento` (no undo entry, HLR-5706), `u` → `Plan undone — 6 stages and 2
    tasks removed from Portal Globex`; 2/2.
  - *NC:* say the counts of the entry instead of the removed ones: the second arm reads
    `7 stages`: RED. (TC-6866)
- **LLR-5850.3 — If the planned project no longer exists when `u` pops a keep's entry, then the
  system shall skip the entry with no write and continue down the undo stack.**
  - Threshold: keep, delete Portal Globex through the projects list (`P`, its shipped delete),
    `u` → the entry is skipped, the next entry below is undone or the shipped empty-stack
    notice shows; no write for the skipped entry; 1/1.
  - *NC:* raise on the missing project: `AttributeError`: RED. (TC-6859)

### 4.12 `Q` and `p` (HLR-5851)

- **LLR-5851.1 — Event.** When `Q` is pressed, the system shall open the shipped new-project
  form as `p` opened it before this batch.
  - Threshold: `Q` in the kanban → `ProjectModal` (new) with the shipped fields; save → the
    project is added (the shipped `_on_project_added`); `p` in the kanban never opens it; 2/2.
  - *NC:* keep `p` on `add_project`: `p` opens the form: RED. (TC-6860)
- **LLR-5851.2 — Ubiquitous.** The system shall declare `p` as the seat row `seat.p` and `Q` as
  the seat row `seat.Q`, both palette-only, so the `?` help pins `p Plan` and `Q New proj` among
  the global keys in seat order.
  - Threshold: `keymap.KEYMAP` holds `seat.p` and `seat.Q` and no other row on `p` or `Q`; the
    help's pinned line at width 76 equals `help_global.after_76`; at 80×24 and 118×30 the pinned
    rows are visible without scrolling (HLR-1603); 3/3.
  - *NC:* put `p` on the bar (`bar=True`): the kanban bar gains `p`: RED. (TC-6861)
- **LLR-5851.3 — Ubiquitous.** The system shall document `p` and `Q` in the README's key table
  with the rows `seat.readme_rows`, replacing `seat.readme_row_replaced`.
  - Threshold: the README holds both rows and not the replaced one; the shipped
    `test_the_readme_keybinding_table_matches_the_seat` passes; 2/2.
  - *NC:* leave the old row: `p` documented as New project: RED. (TC-6862)
- **LLR-5851.4 — If `Q` is pressed while a lens is on, then the system shall open nothing and
  show the board-wide refusal message with the verb `New project` (`copy.refuse_lens_new`).**
  - Threshold: the `#` lens → `copy.refuse_lens_new`, title `# <tag>`, no form; 1/1.
  - *NC:* drop the lens check from `action_add_project`: the form opens: RED. (TC-6863)

### 4.13 Colour (HLR-5852)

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
  `copy.refuse_no_project`; `#` lens, `p` → `copy.refuse_lens_plan`.
  - Covers HLR-5840, LLR-5840.1–.5.
- **AT-5841** — the frame: type `scenarios.typed.text` at 196×62, 194×29 and 80×24 → row order,
  widths (`layout`), field heights, the axis (`axis`), the ruler label, the bottom rows; 40
  lines at 194×29 scrolled → each row's bar is its line's; every painted glyph in `glyphs`.
  - Covers HLR-5841, LLR-5841.1–.7.
- **AT-5842** — the bars, live: type the round's text key by key; after each key the rows
  follow (`scenarios.live`); the `typed`, `deadline`, `late`, `default` rows (chips, fills,
  wait run, task runs, `▼`/`┊`, a problem row); the stage gantt and the shipped gantt
  byte-identical; the perf fixture under the threshold.
  - Covers HLR-5842, LLR-5842.1–.9.
- **AT-5843** — the words: the header (left and three right forms), the read-back on seven
  line kinds, the PLAN verdicts and the wait row.
  - Covers HLR-5843, LLR-5843.1–.5.
- **AT-5844** — the foot on a registry with one unreadable board: WHERE rows and the unreadable
  row, solo slots, the board rows, the overflow at 194×29 and 80×24, the empty Plan's cues; no
  file read or written while typing.
  - Covers HLR-5844, LLR-5844.1–.7.
- **AT-5845** — the keys as the terminals send them: `alt+5` on Capacitación (shot `sizekey`),
  `alt+3` on `Desarrollo 3w`, `alt+0`, `alt+s` (three shapes), the keys on a task, deadline and
  blank line; letters typed are text; the key line at the three sizes; the delivery table.
  - Covers HLR-5845, LLR-5845.1–.7.
- **AT-5846** — hostile text: the cap (typed and pasted), the cleaned paste, the markup and wide
  payloads painted literally, the calendar-end dates.
  - Covers HLR-5846, LLR-5846.1–.4.
- **AT-5847** — the draft: type, `esc`, `p` again → the text back; a board switch and another
  project → empty; two boards with the same project id → each its own; quit → no file holds it.
  - Covers HLR-5847, LLR-5847.1–.3.
- **AT-5848** — keep: `scenarios.deadline.text`, `ctrl+s` → the stages and tasks, one stamp, one
  atomic write and nothing else, the outcome line, the gantt focused (shot `kept`); the file
  changed on disk meanwhile → the last save wins.
  - Covers HLR-5848, LLR-5848.1–.6.
- **AT-5849** — the refusals: a problem line, no stage, 33 stages, a write that raises
  `PermissionError`; each leaves the board file's bytes and the undo stack unchanged and the
  Plan open.
  - Covers HLR-5849, LLR-5849.1–.4.
- **AT-5850** — undo: keep, `u` → exactly the kept stages and tasks leave, one write,
  `scenarios.deadline.undo`; with intervening edits; a deleted project skips.
  - Covers HLR-5850, LLR-5850.1–.4.
- **AT-5851** — the keys moved: `Q` opens the new-project form; `p` never does; the seat rows;
  the `?` help's pinned line; the README rows; `Q` in a lens refuses.
  - Covers HLR-5851, LLR-5851.1–.4.
- **AT-5852** — the colour census of the Plan: accent only on the focus roles; each mark's tone.
  - Covers HLR-5852, LLR-5852.1–.2.

## 6. Slice of functions to change (verified at file:line on `c9fe665`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | plan_view.py (new) | `PlanView(Screen[None])`: `BINDINGS`, `DEFAULT_CSS`, `__init__(project_id, board_path, draft)`, `compose`, `on_mount`, `on_resize` | new: the pushed screen; priority bindings `ctrl+s`, `escape`, `alt+1`…`alt+6`, `alt+0`, `alt+s`; composes the head `Static`, the field and the bars `Static` side by side, the foot `Static`, a `Ribbon` and a `StatusLine` and the key line; reads the finished stages and the solo slots once on mount; a 1 s interval for the clock row | LLR-5840.1, LLR-5841.1, .2, .3, .6, LLR-5844.2, LLR-5845.6, .7 |
| 2 | plan_view.py (new) | `PlanArea(TextArea)`: `_on_paste`, `edit`, `watch_scroll_y` | new: the field; the paste cleaned (`strip_controls`, CR → LF), every edit refused past 20,000 characters, the scroll reported for the bars | LLR-5841.4, LLR-5846.1, .2 |
| 3 | plan_view.py (new) | `PlanView.on_text_area_changed`, `on_text_area_selection_changed`, `_reread`, `_paint` | new: the reading on each text change (P1's `read_plan`/`size_of`/`schedule`), the repaint on each change, cursor move, scroll and resize | LLR-5842.7, .8, LLR-5844.2 |
| 4 | plan_view.py (new) | pure renderers, each `-> Text` built from pieces (census-inert): `plan_widths`, `field_height`, `plan_axis`, `header_text`, `legend_text`, `ruler_texts`, `project_row`, `line_row`, `readback_text`, `verdict_rows`, `wait_rows`, `where_rows`, `slot_rows`, `board_rows`, `cue_rows`, `rule_text`, `foot_rows` | new: every row of the frame from the reading, the axis and the widths; literal cells cut by `views.fit`; the bars through `views.stage_cells` and the ground through `views.gantt_field_text` | LLR-5841.1, .2, .3, .5, .7, LLR-5842.1–.6, LLR-5843.1–.5, LLR-5844.1, .3–.7, LLR-5846.3, .4, LLR-5852.1, .2 |
| 5 | plan_view.py (new) | `size_line(line, n)`, `solo_line(line)`, `PlanView.action_size(n)`, `action_solo` | new: the `alt` keys' text edits on the cursor's stage line; nothing on another line | LLR-5845.2–.5 |
| 6 | plan_view.py (new) | `PlanView.action_keep`, `action_close` | new: the refusals (problems, no stage, > 32) and the call to `TaskboardApp.keep_plan`; `esc` stores the draft and pops | LLR-5847.1, LLR-5849.1–.3 |
| 7 | plan_view.py (new) | `readable_boards(app)`, `solo_slots(board, project_id)` | new: `(name, board)` of every readable active board through `app.board_lanes` and the count of unreadable ones; the open board's solo slots with labels | LLR-5844.2–.4 |
| 8 | app.py | `TaskboardApp.__init__` (`3018`…, beside `_undo_stack` `3074`) | add `plan_drafts: dict[tuple[str, str], str]` (session only) | LLR-5847.1–.3 |
| 9 | app.py | new `TaskboardApp.action_plan` (beside `action_add_project` `7038`) | new: the lens refusal (`_board_wide_refusal("Plan")`), the kanban check, the project resolution (focus, else the selected card), the stages check, the push with the draft | LLR-5840.1–.5, LLR-5847.2 |
| 10 | app.py | `TaskboardApp.check_action` (`3147`) | add `PlanView` to the screens that hold the seat (`BoardsHome`, … `CaptureView`) | LLR-5845.6 |
| 11 | app.py | new `TaskboardApp.keep_plan(project_id, stages, tasks, text)` | new: append, one stamp, one `save_atomic`, rollback on `OSError` with `copy.save_failed`, the undo entry, the draft kept, `pop_screen`, `action_view("gantt")`, focus, `stage_sel = None`, `_outcome(copy.outcome, undo=True, title="Plan")` | LLR-5848.1–.6, LLR-5849.4, LLR-5850.1 |
| 12 | app.py | `TaskboardApp.action_undo` (`5423`) | add the `"plan"` branch: remove the ids still present, one `save`, the shipped `fail_save` on error, `say_outcome(copy.undo, undo=False)`; a missing project skipped (no orphan clearing: `task_stage` reads an unknown id as no stage) | LLR-5850.2, .3, .4 |
| 13 | keymap.py | `KEYMAP` row `p` (`180`) | `Key("p", "p", "plan", "Plan", group="misc", bar=False)` and a new row `Key("Q", "Q", "add_project", "New proj", group="misc", bar=False)` after it | LLR-5851.1, .2, .4 |
| 14 | views.py | `_stage_cells` (`4244`) | add the keyword `fill: str = "━"` drawn between `┣` and `┫`; the default keeps every shipped frame | LLR-5842.1, .9 |
| 15 | views.py | new `stage_cells(ax, start, end, tone, today, fill="━")` (beside `_stage_cells`) | new: the public name of the one bar drawing for dates (a `Stage` stub over `_stage_cells`) | LLR-5842.1, LLR-5844.4, .5 |
| 16 | views.py | new `gantt_field_text(cells, ax, guides, weekends) -> Text` and `gantt_ruler_texts(ax, today, marks) -> tuple[Text, Text]` (beside `_gantt_field` `3323`, `gantt_month_row` `3508`) | new: the shipped ground and ruler, as Rich `Text` for a Textual screen (the cells hold app glyphs only; no stored string) | LLR-5841.5, LLR-5842.1–.6, LLR-5846.3 |
| 17 | README.md | the key table row `p` / `P` (`179`) | replaced by `seat.readme_rows` | LLR-5851.3 |

**Count:** 17 slice units in 4 source files — `taskboard/plan_view.py` (new), `taskboard/app.py`,
`taskboard/keymap.py`, `taskboard/views.py` — plus the README row; inside the cap of 4 and
the commission's named files.

No change to `action_add_project`/`_on_project_added` (re-bound to `Q` by the seat), to
`board_lanes` (reused), `say_outcome`/`_outcome` (reused), `_board_wide_refusal` (reused with
the verb `Plan`), `views.gantt_axis`, `gantt_month_row`, `gantt_day_row`, `_gantt_field`,
`board_chip_text`, `header`, `fit` (reused), `keymap.key_line` (reused), `ribbon.Ribbon`,
`ribbon.StatusLine` (composed), `models.*`, `dates.*`, `modals.py` (`_unshadow_alt_digits` is
reused as shipped), or any test file. Test files that press `p` to open the new-project form
change to `Q` in E4 (list in `e1-notes.md`).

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
| `Q` | `Q` → `Q` | `Q` → `Q` (text) | shift+q; Caps Lock inverts `q`/`Q` (risk R-3) | yes (seat) |
| `ctrl+s` | `\x13` → `ctrl+s` | `CSI 115;5u` → `ctrl+s` | — | yes (Plan, priority; shipped in Setup) |
| `esc` | `ESC` (100 ms floor) → `escape` | `CSI 27u` → `escape` | — | yes (Plan, priority) |
| `alt+1`…`alt+6`, `alt+0` | `ESC <d>` → `alt+<d>` (unshadowed) | `CSI <48+d>;3u` → `alt+<d>` | digits unshifted | yes (Plan, priority) |
| `alt+7`, `alt+8`, `alt+9` | `ESC <d>` → `pilcrow_sign`, `bullet`, `ª` | → `alt+<d>` | — | **no — dropped**; `7d`…`2w` are typed |
| `alt+s` | `ESC s` → `alt+s` | `CSI 115;3u` → `alt+s` | — | yes (Plan, priority; shipped in forms) |
| `↵` | `\r` → `enter` | `\r` → `enter` | — | the field's own newline |
| letters, digits, `ñ`, `|`, `!`, `-`, space typed in the field | the character | the character (text) | `|` and `!` are shifted on latam | text (LLR-5845.6) |

herdr (the owner's multiplexer on kitty) forwards the kitty protocol and swallows only
`ctrl+b` (memory, measured 2026-12-08); it is not available here, so E5's real-terminal capture
on kitty and the owner's Windows Terminal pass confirm the table.

## 8. Counts

13 HLR (5840..5852), 67 LLR (5840.1..5852.2), 13 AT (AT-5840..5852), 67 TC (TC-6800..6866);
80 requirements; 4 source files, 17 slice units (+ the README row). At the commission's ~80
mark; a split, if the conductor wants one, falls between the view (HLR-5840..5847, 5851,
5852) and the keep (HLR-5848..5850), the boundary the commission names.

## Amended or superseded canon requirements

| canon id | status | reason / change |
|---|---|---|
| LLR-5604.1 | amended | "for a new project with `p`" reads "with `Q`" (US-5810). |
| LLR-5607.1 | amended | "`p` opens the new form" reads "`Q` opens the new form". |
| LLR-5607.3 | amended | "the shipped `p` (new project)" reads "`Q` (new project) and `p` (the Plan, LLR-5840.1)". |
| LLR-5624.5 | amended | the board-wide keys read `a`, `p` (verb `Plan`), `Q` (verb `New project`), `P`, `f`, `X`, `O`, `L`, `I`, `K`/`shift+↑`, `J`/`shift+↓` (LLR-5840.5, LLR-5851.4). |
| LLR-5704.1, LLR-5704.8, LLR-5708.2 | amended | "new (`p`)" / "`p` opens the new form" read `Q`. |
| LLR-5722.2 | amended (extended) | the one bar drawing takes a fill: `━` on the stage gantt (unchanged), `╍` for the Plan's estimated size (LLR-5842.1, .9). |

Checked and left unchanged: HLR-2409 (the last save wins — applied by LLR-5848.6),
LLR-4203.16 (the unshadowing stays 0–6; the Plan drops `alt+7`…`alt+9` instead of extending it
in `modals.py`, outside this increment's files), HLR-1603 (the help's pinned line stays visible
— LLR-5851.2; at an inner width of 96 it grows from 2 to 3 rows, `help_global.rows.96`),
HLR-201/HLR-202 (applied by LLR-5852.1/.2 and the key line's shipped style), HLR-401 (applied by
LLR-5846.3), LLR-4301.3 (one stamp per insert, applied by LLR-5848.2), LLR-5729.4 (the axis
clamp, applied by LLR-5846.4). No canon requirement is superseded.

## Questions for the conductor

See `e1-notes.md`: rulings R-E1-P2-1..7, interface proposals IP-1..IP-8, owner questions
Q-P2-1..2.
