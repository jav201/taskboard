# Batch-end canon fold — batch 2026-12-17-batch-03

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten to their new truth. The four increments are folded in the order they ran
(incG1, incG2, incG3, incG4), each with its HLRs in id order and then its LLRs in id order, after
the rows of `2026-12-17-batch-02`. Every listed id of every row of each increment's
"Amended or superseded canon requirements" table was handled — amended below, or left unchanged
with its reason under "Listed but not amended". LLR-4505.2, named by no increment table, is
amended from the integration ruling on `E`'s 80-column key-bar shed.

## Counts

- Rows added: 215 (64 incG1, 45 incG2, 60 incG3, 46 incG4)
  - incG1 = 10 HLR + 54 LLR = 64 — matches its `## 8. Counts`.
  - incG2 = 8 HLR + 37 LLR = 45 — matches its `## 7. Counts` ("45 requirements total").
  - incG3 = 9 HLR + 51 LLR = 60 — **does not match** its `## 7. Counts` (9 HLR, "50 LLR",
    "Total … = 59"). The file defines 51 LLRs: its counts section is stale by one. Its LLR range
    reads `5721.1–.6` and leaves out LLR-5721.7, which R-E3-5 added
    (`incG3/01-requirements.md:424`, TC-6492/TC-6493). Its total "59" counts LLR-5721.7 but was
    not raised when E5 added LLR-5729.10 (44 + 10 split + 4 added = 58, + LLR-5721.7 = 59,
    + LLR-5729.10 = 60). All 60 are folded, because each is an active, tested requirement
    (CANON needs every one). The increment file is left as it is; its counts line is for the
    conductor to correct.
  - incG4 = 9 HLR + 37 LLR = 46 — matches its `## 8. Counts` ("Total 46 requirements").
- Rows amended: 69 (11 from incG1, 15 from incG2, 18 from incG3, 25 from incG4). incG2's count
  includes LLR-4505.2.
- Rows superseded: 0.

The 215 added statements are the increment files' statements verbatim after every E1/E3/E5
amendment and the E4 integration rulings:
- incG1: R-E5-1 (HLR-5709, LLR-5709.1) and R-E5-2 (LLR-5708.5, LLR-5704.1's empty-list hint).
- incG2: R-E5-3 (LLR-5717.6, LLR-5717.7, LLR-5719.3) and R-E5-4 (HLR-5714, LLR-5714.1).
- incG3: R-E3-5 (LLR-5721.7), R-E4-3 F1/F2 (LLR-5729.4, LLR-5727.9), R-E5-5 (LLR-5729.4) and
  R-E5-6 (LLR-5729.10).
- incG4: R-E4-2/E3-G4-9 (LLR-5735.2), R-E5-7 (LLR-5733.6) and R-E5-8 (LLR-5733.1).

The extraction rule is the one the earlier folds used:
- a `### HLR-…` block's `**Statement:**`, or an `- **LLR-… — …**` bullet up to its first
  sub-bullet;
- continuation lines joined with one space;
- the `**` bold markers and the EARS kind label (`Event.`, `State.`, `Ubiquitous.`,
  `Unwanted.`) dropped;
- the trailing italic provenance notes `*(Amended by R-E5-n, …)*` / `*(Added by R-E5-n, …)*`
  dropped. Ten statements carry one: HLR-5709, LLR-5708.5, LLR-5709.1, LLR-5714.1, LLR-5717.6,
  LLR-5717.7, LLR-5729.4, LLR-5729.10, LLR-5733.1 and LLR-5733.6. The text before each note is
  already the amended statement.

The `*Amended at E4 integration*` sub-bullets (LLR-5727.9, LLR-5729.4, LLR-5735.2) are not
statement text: their statements already hold the ruled wording.

Pipe escaping:
- Five literal `|` in four added statements are escaped as `\|`: LLR-5705.2
  (`"stage start" | "stage end"`), LLR-5717.5 (`<Mon D>|no due`), LLR-5721.1 (`stage|stages`,
  `roadblock|roadblocks`) and LLR-5727.5 (`follow-up|follow-ups`).
- One more is escaped in LLR-5546.2's amended text.

## Amended rows

Old and new text are the changed clause with its surrounding words (`…` marks cut text); the whole statement of each row is in `REQUIREMENTS.md`. Rows are in increment order (incG1, incG2, incG3, incG4), each increment's in the order of its amended-canon table.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-404 | … an existing board project's tags left unchanged (LLR-5603.7); … | … an existing board project's tags left unchanged (LLR-5603.7), a synced project's `stages` taken through the same stages loading rule (HLR-5702, LLR-5701.5), an existing board project's stages left unchanged (LLR-5701.6); … | incG1 table — a synced `team.json` project's `stages` is read through `Project.from_dict`'s loading rule; an existing board project keeps its own stages (`apply_config_to_board`'s field list unchanged) |
| LLR-404.1 | … and shall read `tags` through the tags loading rule (HLR-5603: hostile list, type, control, length and count rules); … | … and shall read `tags` through the tags loading rule (HLR-5603: hostile list, type, control, length and count rules) and `stages` through the stages loading rule (HLR-5702: hostile list, type, id, duplicate, count, name, date, end-before-start and state rules); … | incG1 table — `Project.from_dict` also reads `stages` through the stages loading rule |
| LLR-2102.1 | … both in _PROJECT_KEYS, which also includes `tags` (LLR-5601.1); … ; … Board._to_dict shall drop present_rank when it is None and `tags` when it is empty … | … both in _PROJECT_KEYS, which also includes `tags` (LLR-5601.1) and `stages`, `_TASK_KEYS` including `stage`, the two new fields appended after every existing dataclass field (LLR-5701.9); … ; … Board._to_dict shall drop present_rank when it is None, `tags` when it is empty, `stages` when it is empty and a task's `stage` when it is None (LLR-5701.1/.2) … | incG1 table — `_PROJECT_KEYS` gains `stages`, `_TASK_KEYS` gains `stage` (appended after `id`), both dropped by `_to_dict` when empty/None |
| HLR-5546 | … with the shipped notice, exactly as incB2 shipped. | … with the shipped notice, exactly as incB2 shipped; the project dialog's stage start and end fields are read through the same shipped date words on save, store the dates they resolve to and refuse an unreadable date with the shipped notice (LLR-5705.1, LLR-5705.2). | incG1 table — the stage date fields follow the dialog's shipped date-word save and refusal |
| LLR-5546.2 | … with an unreadable date field, … | … with an unreadable date field (a stage start or end field of the project dialog included, its notice `dates.refusal_notice("stage start" \| "stage end", text)`, LLR-5705.2), … | incG1 table — an unreadable stage date refuses the save in place |
| LLR-5546.3 | … with readable date fields, … | … with readable date fields (the project dialog's stage start and end fields included, an empty one stored as `null`, LLR-5705.1), … | incG1 table — the stage dates store what they resolve to |
| LLR-5545.3 | … in the task dialog and the project dialog, and never put the examples there. | … in the task dialog and the project dialog, and `start` and `end` in the project dialog's stage date fields (LLR-5704.1), and never put the examples there. | incG1 table — the stage date fields' placeholders are `start` and `end` |
| HLR-2501 | … a role (≤ 60) and a note (≤ 200), every field one line without control characters; … | … a role (≤ 60), a note (≤ 200) and an optional email (≤ 120, `email_max`, kept as cleaned text whatever its shape, written only when non-empty, never sent nor written to a board file or team sync — HLR-5710), every field one line without control characters; … | incG1 table (R-E1-1) — `people.Person` gains the optional email |
| LLR-2501.1 | … Person(id, name, role="", note="") … ; … capped (NAME_MAX 60, ROLE_MAX 60, NOTE_MAX 200), … | … Person(id, name, role="", note="", email="") … ; … capped (NAME_MAX 60, ROLE_MAX 60, NOTE_MAX 200, the email at `email_max` 120 and trimmed again, a record without `email` reading `""`, LLR-5710.1–.3), … | incG1 table (R-E1-1) — `Person` gains `email: str = ""`, read with the one-line cleaning and `email_max` |
| HLR-2504 | … fields Name, Role, Note each labelled, … | … fields Name, Role, Note and Email each labelled (the email shown as given, LLR-5710.5), … | incG1 table (R-E1-1) — the people form gains the `Email` field |
| LLR-2504.3 | … ModalScreen[tuple[str, str, str] \| None] … ; … inputs #f-name, #f-role, #f-note under the labels Name, Role, Note, … | … ModalScreen[tuple[str, str, str, str] \| None] … ; … inputs #f-name, #f-role, #f-note, #f-email under the labels Name, Role, Note, Email (the email prefilled as given and returned as the fourth field, LLR-5710.5), … | incG1 table (R-E1-1) — `PersonForm` gains `#f-email` and returns four fields |
| HLR-5651 | … all through the one key seat (`KEYMAP`). | … and bind `E` in every view to open the entry strip (HLR-5713), all through the one key seat (`KEYMAP`). | incG2 §9 — the key seat gains the `E` row |
| LLR-5651.2 | … in those views and in no other view. | … in those views and in no other view; the seat also holds the row for `E` (`Key("E", "E", "entry_strip", "Entry", primary=True, group="task")`), live in every view and shown on the primary key bar immediately after `a Add` (LLR-5713.1). | incG2 §9 — the `E` row (`entry_strip`); `d`, `w`, `W`, `delete` unchanged |
| HLR-5652 | … a selection, and close it unchanged on `esc`. | … a selection, and close it unchanged on `esc`; the same one strip also opens as the add strip on `a` and the entry strip on `E` (HLR-5713), one strip at a time, docked above the status line and key bar, never a modal. | incG2 §9 — the one strip surface now has three kinds |
| LLR-5652.1 | … at its end, with no other strip mounted. | … at its end, with no other strip mounted; the same one strip surface has three kinds — the when strip (`d`), the add strip (`a`) and the entry strip (`E`, LLR-5713.2) — and while any strip is mounted no second strip is mounted. | incG2 §9 — `E` opens the `entry` kind of the one strip |
| HLR-5657 | … or a date word outside the 20-year bound. | … or a date word outside the 20-year bound; the entry strip (`E`) shares the same cleaning rule and cap (LLR-5713.5) but keeps printable Unicode literally and leaves an unreadable or out-of-bound date word in its text, refusing neither (LLR-5714.3). | incG2 §9 — one cleaning rule for the entry kind; the non-ASCII refusal stays the date-word strip's |
| LLR-5657.4 | … in place and leave Enter with no effect. | … in place and leave Enter with no effect; the entry strip keeps printable Unicode literally instead (LLR-5713.5). | incG2 §9 — the non-ASCII refusal stays scoped to the date-word strip |
| LLR-5657.5 | … in place and leave Enter with no effect. | … in place and leave Enter with no effect; in the entry strip such a word stays in the text and reads no date instead (LLR-5714.3). | incG2 §9 / LLR-5714.3 — the entry strip leaves an out-of-bound date word in its text |
| HLR-5659 | … The system shall deliver `d`, `w`, `W` as text into the focused strip input on Windows Terminal … | … The system shall deliver `d`, `w`, `W` — and, in the entry strip, every printable key, `E`, `:`, `@` and `+` included (LLR-5713.6) — as text into the focused strip input on Windows Terminal … | incG2 §9 — the Windows key-delivery and focus-guard clauses cover the entry strip |
| LLR-5659.1 | … When `d`, `w` or `W` is pressed while the strip input has focus, … | … When `d`, `w` or `W` (in the entry strip, any printable key, `E`, `:`, `@` and `+` included, LLR-5713.6) is pressed while the strip input has focus, … | incG2 §9 — printable keys are text in the entry strip |
| LLR-5659.3 | … rules of HLR-5655, not the main-screen details action. | … rules of HLR-5655, not the main-screen details action; in the entry strip Enter applies the commit rules of LLR-5719.1 instead. | incG2 §9 — the entry strip's Enter commits the entry |
| LLR-4301.2 | … (`a`, a line, Enter) or the task editor (`a`, `⇥` or `e`, a title, `alt+s`), … | … (`a`, a line, Enter), the task editor (`a`, `⇥` or `e`, a title, `alt+s`) or the entry strip's `t:` line (`E`, `t: <text>`, Enter, through `Board.add_task`; LLR-5717.4), … | incG2 §9 — the entry strip's `t:` line is a new task-creation path |
| LLR-5672.5 | … undo` on the status line and no Toast. | … undo` on the status line and no Toast; the entry log's commit outcomes pass through the same seat with `undo=True` (LLR-5719.2) and its undo confirmations with `undo=False`, drawing no ` · u undo` (LLR-5719.3). | incG2 §9 — `_outcome` routes the entry outcomes to the status line, no toast |
| HLR-5678 | … template-insert and quick-add creation confirmations — … | … template-insert, quick-add creation and entry-log confirmations (LLR-5719.3) — … | incG2 §9 — the undo confirmations gain the entry-log record's |
| LLR-5678.1 | … a template-insert entry or the quick-add creation entry, … ; … `Template insert undone — <n> task(s) removed` or `Undone — <title> left the board.`. | … a template-insert entry, the quick-add creation entry or an entry-log record (LLR-5719.3), … ; … `Template insert undone — <n> task(s) removed`, `Undone — <title> left the board.` or, for an entry-log record, `Undone — the entry left <stage>.` / `Undone — the task and its entry left <stage>.`. | incG2 §9 — the entry-log undo confirmation through `say_outcome(..., undo=False)` |
| LLR-4505.2 | The primary bar shall draw every key, and the same overflow count, it draws at base in each main view at 80 and at 118 columns. | The primary bar shall draw every key, and the same overflow count, it draws at base (the same seat with `H` off the bar) in each main view at 80 and at 118 columns, except in the gantt and the kanban at 80 columns, where the primary `E Entry` (LLR-5713.1) fills the bar: there the keys `H`'s cells push off are the rightmost base keys (`↓ ↑`), every other base key is drawn in its order, and the shed keys are counted in the overflow (the shipped fit rule). | incG2's `E` (LLR-5713.1) — the conductor's integration ruling ("the 80-column shed is the shipped fit rule", incG2 e4-integration item 2) and incG3's E4 integration item 3 (G-7): TC-4752 pins `SHED_AT_80`; incG2 §9 had not listed the row |
| HLR-101 | … tasks; an unparsable date shall count as absent. | … tasks; an unparsable date shall count as absent; while the scope holds a staged project the gantt draws the stage gantt instead (HLR-5721), its window fitted to the scope's stages, entries, active goals and today (LLR-5721.2) on the same `gantt_axis` scales, and this rule holds unchanged for a scope with no staged project (LLR-5721.4). | incG3 §8 — the stage gantt's window holds stage spans, entries and goals |
| LLR-101.2 | … (a project focus or a filter narrows them). | … (a project focus or a filter narrows them); while the scope holds a staged project the stage gantt's window is LLR-5721.2's instead (stages, entries, active goals and today with one day's margin, capped 32 days before today for several projects). | incG3 §8 — the stage window replaces the open-task window there |
| HLR-102 | … the span rows alone exceed the body rows. | … the span rows alone exceed the body rows; while the scope holds a staged project the stage gantt folds its rows by the five fold levels of LLR-5728.1 instead — no group unfolding, no page rows, no +N not shown — its span row's ▲<B> counting blocked stages and ✓<D> folded done stages (LLR-5721.3). | incG3 §8 — the stage gantt's rows are projects → stages → tasks, folded 0–4 |
| HLR-207 | … fit, then the other groups by urgency (HLR-208). | … fit, then the other groups by urgency (HLR-208); the stage gantt (a scope holding a staged project) unfolds no group and folds by the levels of LLR-5728.1 instead. | incG3 §8 — fold levels replace group unfolding |
| HLR-205 | … page to the rows left after that row. | … page to the rows left after that row; the stage gantt (a scope holding a staged project) pages no group and draws no such row (LLR-5728.1). | incG3 §8 — no page/hint rows in the stage gantt |
| HLR-103 | … blank when it waits on no open work. | … blank when it waits on no open work; in the stage gantt a stage row ends in its own chip — ✓ in done when done, else its end <Mon D> in over when blocked or late and mut otherwise (LLR-5722.1) — task and project rows keep this due chip (LLR-5721.3), and the gutter column stays blank. | incG3 §8 — the stage row is new; its chip names the stage's end |
| HLR-104 | … ] cannot land on a distant task (UX-15). | … ] cannot land on a distant task (UX-15); while the scope holds a staged project the arrow-key order is the stage gantt's row map instead — stage rows and drawn task rows, then the open roadblock rows, a project span row not selectable — and a folded-away selection heals to its stage row, else the first drawn stage row of its project (LLR-5729.1). | incG3 §8 — the stage gantt selects stages and roadblocks (R-E3-3) |
| LLR-101.9 | … the first id of the order, else nothing. | … the first id of the order, else nothing; in the stage gantt the selection is `stage_sel` and heals by LLR-5729.1 instead. | incG3 §8 — the stage gantt's selection heals to its stage row |
| HLR-105 | … shall draw no axis row below the field. | … shall draw no axis row below the field; in the stage gantt the month row's label reads `today <Weekday> <Mon D>` in accent and the day row's label is blank (LLR-5721.5). | incG3 §8 — the stage gantt's ruler labels today |
| LLR-101.10 | … an unfold, naming only marks the frame draws. | … an unfold, naming only marks the frame draws; the stage gantt pins its one-line legend on its last row instead (LLR-5728.2). | incG3 §8 — `gantt_columns` stands; the stage gantt's legend is pinned, not spare-row |
| HLR-107 | … month row's label reads today <weekday> <month> <day>. | … month row's label reads today <weekday> <month> <day>; the stage gantt (a scope holding a staged project) draws no bracket echo and no selected project's ◆ label: its selection is the reverse-video row (LLR-5729.1), its month row's label names today and the row marks every active project's goal ◆ in the project's hue (LLR-5721.5). | incG3 §8 — no `⟦━⟧` echo over the stage rows; the row is the selection cue |
| HLR-108 | … keybar under the panel is outside this requirement. | … keybar under the panel is outside this requirement; in the stage gantt accent also paints the AHEAD event dates and the THREAD's `+` stakeholder mark (LLR-5725.1, LLR-5726.3). | incG3 §8 — naming the exception keeps HLR-108 true |
| HLR-209 | … a 256-colour index different from the screen background's. | … a 256-colour index different from the screen background's; in the stage gantt the axis takes no calendar, so the background marks Saturday and Sunday cells only (`ax.weekends()`), with no holiday or per-country shading. | incG3 §8 — the stage field uses the board-free `ax.weekends()` |
| LLR-209.1 | … never board text (security P2 note on HLR-209). | … never board text (security P2 note on HLR-209); the stage gantt calls `ax.weekends()` without the board's calendar and passes no task country, so its shaded cells are Saturday and Sunday only. | incG3 §8 — same, on the seat |
| HLR-602 | … the arrow keys shall walk every drawn row. | … the arrow keys shall walk every drawn row; in the stage gantt a milestone draws as a task row of its stage — ◆ before its title, `gantt_milestone_cells`, its due chip — with no milestone row, and the month row marks every active project's goal instead (LLR-5721.3, LLR-5721.5). | incG3 §8 — stage rows replace project groups; the goal is marked on the ruler |
| HLR-4601 | … on one milestone row of the board gantt. | … on one milestone row of the board gantt while its scope holds no staged project; in the stage gantt a milestone draws as a task row of its stage, with no milestone row (LLR-5721.3). | incG3 §8 — no group milestone lane in the stage gantt |
| HLR-5624 | … on another board's row with the one exact row message naming that board and saying `↵` opens it there, … | … on another board's row with the one exact row message naming that board and saying `↵` opens it there (in the stage gantt, on a task row: a stage or roadblock row selects no task, LLR-5729.1), … | incG3 §8 row `HLR-5624.5 / LLR-5624.5` — a selected stage/roadblock row has no task edit action; the row-edit refusal applies on a task row |
| LLR-5016.3 | … the new marks as for the shipped ones. | … the new marks as for the shipped ones; while the stage gantt is drawn its pinned one-line legend is the fixed stage legend of LLR-5728.2, and the `?` help keeps the shipped gantt legend (incG3 §10 Q2, open). | incG3 §8 — the pinned legend carries the stage vocabulary; the `?` legend stays shipped |
| HLR-2403 | … under its group (VIEWS, MOVE, CURATE, OUT), … | … under its group (VIEWS, MOVE, CURATE, OUT; CURATE holding the entries row `e E show / hide the entries`, LLR-5734.3), … | incG4 table — `PRESENT_KEYS` gains the entries row |
| LLR-2403.1 | … u → hidden_picker u list what is hidden; … | … u → hidden_picker u list what is hidden; e/E → entries e E show / hide the entries (every view, LLR-5734.5); … | incG4 table / R-E4-2 — the `e E` row lands in `PRESENT_KEYS` |
| LLR-1803.2 | … ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave / ⇥ · ←→ · ␣ hide · a all · x export · esc … | … ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · e entries · x export · esc leave / ⇥ · ←→ · ␣ hide · a all · e entries · x export · esc … | incG4 table — `· e entries` after `a show all`/`a all` |
| LLR-1904.1 | … the compact wording ⇥ ←→ ␣ x esc (pgdn ⇥ ←→ ␣ x esc in the split view) … | … the compact wording ⇥ ←→ ␣ e x esc (pgdn ⇥ ←→ ␣ e x esc in the split view, LLR-5734.4) … | incG4 table — `e` in the compact wording |
| LLR-2002.1 | … a show all · x export · esc") — the round's HINT_A, verbatim — … | … a show all · e entries · x export · esc") — the round's HINT_A with `e entries · ` inserted after `a show all · ` (LLR-5734.4) — … | incG4 table — the middle wording gains `e entries` |
| LLR-2405.1 | … a show all · x export · esc leave, ⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · x · esc, ⇥ ↑↓ ←→ ␣ K J enter a x esc, esc; … | … a show all · e entries · x export · esc leave, ⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · e entries · x · esc, ⇥ ↑↓ ←→ ␣ K J enter a e x esc, esc (`e` added by LLR-5734.4); … | incG4 table — view 3's wordings gain `e entries` / `e` |
| HLR-1904 | … the compact one (⇥ ←→ ␣ x esc, … | … the compact one (⇥ ←→ ␣ e x esc, … | incG4 table — `e` in the compact wording |
| HLR-2002 | … (⇥ next · ←→ ↑↓ · ␣ hide · a show all · x export · esc, … | … (⇥ next · ←→ ↑↓ · ␣ hide · a show all · e entries · x export · esc, … | incG4 table — the middle wording gains `e entries` |
| LLR-4501.3 | … While no lens is open, and while the presented board is in the registry … ; … it is not byte-identical to `H`'s single-board deck. | … While no lens is open, while the presentation's entries are hidden or the presented project has none (HLR-5737), and while the presented board is in the registry … ; … it is not byte-identical to `H`'s single-board deck; with entries shown and in scope the deck adds the project slide's `Entries` section, which `H`'s deck never carries (LLR-5737.1). | incG4 table — the byte identity to `H`'s deck holds while entries are hidden or none |
| LLR-4501.4 | … While no lens is open, and while the registry lists only the presented board … ; … it is not byte-identical to `H`'s single-board deck. | … While no lens is open, while the presentation's entries are hidden or the shown projects have none (HLR-5737), and while the registry lists only the presented board … ; … it is not byte-identical to `H`'s single-board deck; with entries shown and in scope the deck adds the project slides' `Entries` sections, which `H`'s deck never carries (LLR-5737.1). | incG4 table — same, for view 3 |
| HLR-4502 | … every project and task the presentation does not draw. | … every project and task the presentation does not draw, and every entry outside the deck's scope or of a project the deck leaves out, holding no entry data at all while the presentation's entries are hidden (LLR-5737.2, LLR-5737.3). | incG4 table — no entry of a hidden project/task or outside the scope; none while hidden |
| LLR-4502.6 | … read the presentation's hide flags as they stand at that press. | … read the presentation's hide flags and its entries shown/hidden state as they stand at that press (HLR-5737). | incG4 table — the deck follows the entries state at the press of `x` |
| LLR-4506.3 | … plus `o`. | … plus `o` and the entries toggle `e`/`E` (LLR-5734.5). | incG4 table — `PresentScreen` binds `e`/`E` |
| LLR-4506.4 | … exactly what it reads at base, in every view. | … exactly what it reads at base with the entries key added to every wording (` · e entries` after `a show all` / `a all`, `e` in the compact wordings; LLR-5734.4), in every view. | incG4 table — the hint row reads the amended wordings |
| HLR-3105 | … printing shall put one slide on each page. | … printing shall put one slide on each page; a project slide of the presentation's `x` deck also lists its entries under `Entries` while the presentation shows them (HLR-5737), and `H`'s deck carries none. | incG4 table — the per-project slide's optional `Entries` section |
| LLR-3105.1 | … and, when k > 0, <k> archived in its footer — … | … and, when k > 0, <k> archived in its footer, plus — only when the dict holds that project's entries, which the presentation's `x` attaches while entries are shown and `H`'s dict never holds — an `Entries` section (`<h3>Entries</h3>` and one `<li class="entry">` per entry, LLR-5737.1) — … | incG4 table — `report_deck.render` emits the `Entries` section |
| HLR-2701 | … and shall show no start-up modal, until the user leaves the home onto a board. | … and shall show no start-up modal and no follow-up notice (LLR-5731.2), until the user leaves the home onto a board. | incG4 table — the notice is never shown under the home |
| HLR-2708 | … back to an already-started board without re-running anything. | … back to an already-started board without re-running anything; the start at mount also shows the follow-up notice once when a roadblock without follow-up exists (LLR-5731.1), and B's home pops back without showing it again (LLR-5731.3). | incG4 table — single-board/`--open` starts show the notice at mount, once |
| LLR-2708.1 | … including the start-up modals' timing. | … including the start-up modals' timing, and end it with the one follow-up notice of LLR-5731.1. | incG4 table — the mount start ends with the notice |
| HLR-2202 | … the milestone offer; the clock tick's interval … | … the milestone offer, and the follow-up notice only while the application start has not yet evaluated it (LLR-5731.3); the clock tick's interval … | incG4 table — a switch's start re-runs as shipped; the notice is once per application start |
| LLR-2202.1 | … _init_team_mode, _offer_milestones — and notify the registry's load_report; … | … _init_team_mode, _offer_milestones, then, while no BoardsHome is on the screen stack, `_notify_followups` (once per application start, LLR-5731.1–.3) — and notify the registry's load_report; … | incG4 table — `_open_board` ends with the once-per-start notice (session flag) |
| HLR-1001 | … view cycling and `x` export still work (LLR-5635.1-.5). | … view cycling and `x` export still work (LLR-5635.1-.5); while the presentation's entries are shown and the presented project has entries, views 1 and 2 draw the LOG block under the separator (HLR-5735), and with entries hidden or none the frame stays as shipped (HLR-5736). | incG4 table — the frames gain the LOG block only when entries are shown |
| LLR-1001.1 | … no visible project paints no project to present. | … no visible project paints no project to present; while entries are shown and the presented project has entries, the frame draws the LOG block directly under the separator and before the briefs (LLR-5735.1), and with entries hidden or none the frame is byte-identical to this one (LLR-5736.1). | incG4 table — same, on `render_present` |
| HLR-2103 | … Every project name and task title shall paint literally, whatever markup characters it holds. | … While the presentation's entries are shown and the shown projects have entries, the timeline draws the LOG block after the last project row inside its width, the block shortening before any project row is cut (HLR-5735, LLR-5735.2); with entries hidden or none the frame stays as shipped (HLR-5736). Every project name and task title shall paint literally, whatever markup characters it holds. | incG4 table — view 3's LOG block |
| LLR-2103.1 | … marker, keeping its facts and shed order (LLR-5633.1-.2). | … marker, keeping its facts and shed order (LLR-5633.1-.2); while entries are shown, the timeline draws the LOG block inside timeline_w after the last project row, project folding leaving room for it, the block shortening first and not drawn with fewer than 2 rows left, entries adding no cursor stop (LLR-5735.2, LLR-5736.2). | incG4 table / R-E4-2 (E3-G4-9) — same, on `render_present_all` |

## Superseded rows

None. No row is superseded by `2026-12-17-batch-03`. Each existing gantt row that incG3 narrows
still holds whole for a scope with no staged project, which LLR-5721.4 pins byte for byte. So
those rows are amended, with the stage-gantt case added beside the shipped one, and none is
superseded.

| Id | Old statement | Status now | Why |
|---|---|---|---|
| — | none | — | no row superseded |

## Status notes

| Id | Status before | Status after |
|---|---|---|
| HLR-404 | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.6/LLR-5603.7) | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.6/LLR-5603.7) (amended by 2026-12-17-batch-03, HLR-5702/LLR-5701.5/LLR-5701.6) |
| LLR-404.1 | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.1/LLR-5603.6) | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.1/LLR-5603.6) (amended by 2026-12-17-batch-03, HLR-5702/LLR-5701.5) |
| LLR-2102.1 | active (amended by 2026-12-17-batch-01, LLR-5601.1) | active (amended by 2026-12-17-batch-01, LLR-5601.1) (amended by 2026-12-17-batch-03, LLR-5701.1/LLR-5701.2/LLR-5701.9) |
| HLR-5546 | active | active (amended by 2026-12-17-batch-03, HLR-5705/LLR-5705.1/LLR-5705.2) |
| LLR-5546.2 | active | active (amended by 2026-12-17-batch-03, LLR-5705.2) |
| LLR-5546.3 | active | active (amended by 2026-12-17-batch-03, LLR-5705.1) |
| LLR-5545.3 | active | active (amended by 2026-12-17-batch-03, LLR-5704.1) |
| HLR-2501 | active | active (amended by 2026-12-17-batch-03, HLR-5710/LLR-5710.1/LLR-5710.2/LLR-5710.3/LLR-5710.4/LLR-5710.6/LLR-5710.7) |
| LLR-2501.1 | active | active (amended by 2026-12-17-batch-03, LLR-5710.1/LLR-5710.2/LLR-5710.3) |
| HLR-2504 | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) | active (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2) (amended by 2026-12-17-batch-03, HLR-5710/LLR-5710.5) |
| LLR-2504.3 | active | active (amended by 2026-12-17-batch-03, LLR-5710.5) |
| HLR-5651 | active | active (amended by 2026-12-17-batch-03, HLR-5713/LLR-5713.1) |
| LLR-5651.2 | active | active (amended by 2026-12-17-batch-03, LLR-5713.1) |
| HLR-5652 | active | active (amended by 2026-12-17-batch-03, HLR-5713/LLR-5713.2) |
| LLR-5652.1 | active | active (amended by 2026-12-17-batch-03, LLR-5713.2) |
| HLR-5657 | active | active (amended by 2026-12-17-batch-03, HLR-5713/LLR-5713.5/LLR-5714.3) |
| LLR-5657.4 | active | active (amended by 2026-12-17-batch-03, LLR-5713.5) |
| LLR-5657.5 | active | active (amended by 2026-12-17-batch-03, LLR-5714.3) |
| HLR-5659 | active | active (amended by 2026-12-17-batch-03, HLR-5713/LLR-5713.4/LLR-5713.6) |
| LLR-5659.1 | active | active (amended by 2026-12-17-batch-03, LLR-5713.6) |
| LLR-5659.3 | active | active (amended by 2026-12-17-batch-03, LLR-5713.4/LLR-5719.1) |
| LLR-4301.2 | active (amended by 2026-12-17-batch-02, LLR-5664.1) | active (amended by 2026-12-17-batch-02, LLR-5664.1) (amended by 2026-12-17-batch-03, LLR-5717.4) |
| LLR-5672.5 | active | active (amended by 2026-12-17-batch-03, LLR-5719.2/LLR-5719.3) |
| HLR-5678 | active | active (amended by 2026-12-17-batch-03, HLR-5719/LLR-5719.3) |
| LLR-5678.1 | active | active (amended by 2026-12-17-batch-03, LLR-5719.3) |
| LLR-4505.2 | active | active (amended by 2026-12-17-batch-03, LLR-5713.1) |
| HLR-101 | active | active (amended by 2026-12-17-batch-03, HLR-5721/LLR-5721.2/LLR-5721.4) |
| LLR-101.2 | active | active (amended by 2026-12-17-batch-03, LLR-5721.2) |
| HLR-102 | active — its clause "shall never draw a row for rest work" (law G-A) was reversed 2026-10-26 (commit f4b53cc): done, non-archived work keeps a quiet row at its group's tail; archived work never draws a row; the presentation is unchanged (LED-2026-10-26) | active — its clause "shall never draw a row for rest work" (law G-A) was reversed 2026-10-26 (commit f4b53cc): done, non-archived work keeps a quiet row at its group's tail; archived work never draws a row; the presentation is unchanged (LED-2026-10-26) (amended by 2026-12-17-batch-03, HLR-5728/LLR-5728.1/LLR-5721.3) |
| HLR-207 | active | active (amended by 2026-12-17-batch-03, LLR-5728.1) |
| HLR-205 | active | active (amended by 2026-12-17-batch-03, LLR-5728.1) |
| HLR-103 | active (amended by 2026-12-11-batch-01, HLR-5413/HLR-5414) | active (amended by 2026-12-11-batch-01, HLR-5413/HLR-5414) (amended by 2026-12-17-batch-03, HLR-5722/LLR-5722.1/LLR-5721.3) |
| HLR-104 | active — restated by LED-2026-10-26 (2026-10-26, commit f4b53cc): the order and paging read the drawn rows, which now include a group's kept done rows; a task that turned done keeps its row, so only an archived (hidden) selection is moved (the F-3 guard's archived-only scope, LLR-3005.2) | active — restated by LED-2026-10-26 (2026-10-26, commit f4b53cc): the order and paging read the drawn rows, which now include a group's kept done rows; a task that turned done keeps its row, so only an archived (hidden) selection is moved (the F-3 guard's archived-only scope, LLR-3005.2) (amended by 2026-12-17-batch-03, HLR-5729/LLR-5729.1) |
| LLR-101.9 | active | active (amended by 2026-12-17-batch-03, LLR-5729.1) |
| HLR-105 | active — its clause "its label column naming the cadence and the scale" superseded by HLR-1701 (2026-10-17-batch-01, LED-2026-10-17-batch-01.1) | active — its clause "its label column naming the cadence and the scale" superseded by HLR-1701 (2026-10-17-batch-01, LED-2026-10-17-batch-01.1) (amended by 2026-12-17-batch-03, LLR-5721.5) |
| LLR-101.10 | active — its clause "the day row's scale label shall fit its column whole" superseded by HLR-1701 / LLR-1701.1 (2026-10-17-batch-01, LED-2026-10-17-batch-01.1) | active — its clause "the day row's scale label shall fit its column whole" superseded by HLR-1701 / LLR-1701.1 (2026-10-17-batch-01, LED-2026-10-17-batch-01.1) (amended by 2026-12-17-batch-03, LLR-5728.2) |
| HLR-107 | active | active (amended by 2026-12-17-batch-03, LLR-5729.1/LLR-5721.5) |
| HLR-108 | active | active (amended by 2026-12-17-batch-03, LLR-5725.1/LLR-5726.3) |
| HLR-209 | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, HLR-5425/LLR-5425.3) | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, HLR-5425/LLR-5425.3) (amended by 2026-12-17-batch-03, HLR-5721) |
| LLR-209.1 | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, LLR-5425.3) | active (amended by 2026-12-10-batch-01, HLR-5134; amended by 2026-12-11-batch-01, LLR-5425.3) (amended by 2026-12-17-batch-03, HLR-5721) |
| HLR-602 | superseded by HLR-4601 (milestone-row clause only); its chip clause amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2 | superseded by HLR-4601 (milestone-row clause only); its chip clause amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.2 (amended by 2026-12-17-batch-03, LLR-5721.3/LLR-5721.5) |
| HLR-4601 | active | active (amended by 2026-12-17-batch-03, LLR-5721.3) |
| HLR-5624 | active | active (amended by 2026-12-17-batch-03, LLR-5729.1) |
| LLR-5016.3 | active | active (amended by 2026-12-17-batch-03, LLR-5728.2) |
| HLR-2403 | active | active (amended by 2026-12-17-batch-03, HLR-5734/LLR-5734.3/LLR-5734.5) |
| LLR-2403.1 | active | active (amended by 2026-12-17-batch-03, LLR-5734.5) |
| LLR-1803.2 | active — the wording choice below 58 columns superseded in part by LLR-1904.1 (2026-10-18-batch-02: a compact and an `esc` wording, `esc leave` below 36, the visible cut); a middle wording between the long and the short one added by LLR-2002.1 (2026-10-18-batch-03); the view names and the hidden tail superseded in part by LLR-2104.1 (three names, ` · u N hidden`, 2026-10-19-batch-01) | active — the wording choice below 58 columns superseded in part by LLR-1904.1 (2026-10-18-batch-02: a compact and an `esc` wording, `esc leave` below 36, the visible cut); a middle wording between the long and the short one added by LLR-2002.1 (2026-10-18-batch-03); the view names and the hidden tail superseded in part by LLR-2104.1 (three names, ` · u N hidden`, 2026-10-19-batch-01) (amended by 2026-12-17-batch-03, LLR-5734.4) |
| LLR-1904.1 | active — the wording list superseded in part by LLR-2002.1 (the middle wording after the long one; 2026-10-18-batch-03); the view names and the tail superseded in part by LLR-2104.1 (2026-10-19-batch-01) | active — the wording list superseded in part by LLR-2002.1 (the middle wording after the long one; 2026-10-18-batch-03); the view names and the tail superseded in part by LLR-2104.1 (2026-10-19-batch-01) (amended by 2026-12-17-batch-03, LLR-5734.4) |
| LLR-2002.1 | active — the view names and the tail superseded in part by LLR-2104.1 (2026-10-19-batch-01) | active — the view names and the tail superseded in part by LLR-2104.1 (2026-10-19-batch-01) (amended by 2026-12-17-batch-03, LLR-5734.4) |
| LLR-2405.1 | active | active (amended by 2026-12-17-batch-03, LLR-5734.4) |
| HLR-1904 | active — four wordings → five: the middle one second, HLR-2002 (2026-10-18-batch-03) | active — four wordings → five: the middle one second, HLR-2002 (2026-10-18-batch-03) (amended by 2026-12-17-batch-03, HLR-5734/LLR-5734.4) |
| HLR-2002 | active — for the split view at 80 columns superseded in part by HLR-2104 (three view names: the short wording, 2026-10-19-batch-01) | active — for the split view at 80 columns superseded in part by HLR-2104 (three view names: the short wording, 2026-10-19-batch-01) (amended by 2026-12-17-batch-03, HLR-5734/LLR-5734.4) |
| LLR-4501.3 | active (amended by 2026-12-17-batch-01, HLR-5636) | active (amended by 2026-12-17-batch-01, HLR-5636) (amended by 2026-12-17-batch-03, HLR-5737/LLR-5737.1/LLR-5737.3) |
| LLR-4501.4 | active (amended by 2026-12-17-batch-01, HLR-5636) | active (amended by 2026-12-17-batch-01, HLR-5636) (amended by 2026-12-17-batch-03, HLR-5737/LLR-5737.1/LLR-5737.3) |
| HLR-4502 | active | active (amended by 2026-12-17-batch-03, HLR-5737/LLR-5737.2/LLR-5737.3) |
| LLR-4502.6 | active | active (amended by 2026-12-17-batch-03, HLR-5737) |
| LLR-4506.3 | active | active (amended by 2026-12-17-batch-03, LLR-5734.5) |
| LLR-4506.4 | active | active (amended by 2026-12-17-batch-03, LLR-5734.4) |
| HLR-3105 | active | active (amended by 2026-12-17-batch-03, HLR-5737/LLR-5737.1) |
| LLR-3105.1 | active | active (amended by 2026-12-17-batch-03, LLR-5737.1/LLR-5737.3) |
| HLR-2701 | active | active (amended by 2026-12-17-batch-03, HLR-5731/LLR-5731.2) |
| HLR-2708 | active | active (amended by 2026-12-17-batch-03, HLR-5731/LLR-5731.1/LLR-5731.3) |
| LLR-2708.1 | active | active (amended by 2026-12-17-batch-03, LLR-5731.1) |
| HLR-2202 | active (amended by 2026-12-17-batch-02, LLR-5673.2) | active (amended by 2026-12-17-batch-02, LLR-5673.2) (amended by 2026-12-17-batch-03, HLR-5731/LLR-5731.3) |
| LLR-2202.1 | active (amended by 2026-12-17-batch-02, LLR-5673.2) | active (amended by 2026-12-17-batch-02, LLR-5673.2) (amended by 2026-12-17-batch-03, LLR-5731.1/LLR-5731.2/LLR-5731.3) |
| HLR-1001 | active (amended by 2026-12-17-batch-01, HLR-5635/LLR-5635.1/LLR-5635.5) | active (amended by 2026-12-17-batch-01, HLR-5635/LLR-5635.1/LLR-5635.5) (amended by 2026-12-17-batch-03, HLR-5735/HLR-5736/LLR-5735.1/LLR-5736.1) |
| LLR-1001.1 | active; its oracle PRES-R2 superseded by PRES-V3-gantt (the header names the view; the cursor note keeps its line breaks) — LLR-1802.1 (2026-10-18-batch-01, LED-2026-10-18-batch-01.1); the 3-line note cap superseded by LLR-2003.1, its gantt-notes oracle by PRES-V4 (2026-10-18-batch-03, LED-2026-10-18-batch-03.3) | active; its oracle PRES-R2 superseded by PRES-V3-gantt (the header names the view; the cursor note keeps its line breaks) — LLR-1802.1 (2026-10-18-batch-01, LED-2026-10-18-batch-01.1); the 3-line note cap superseded by LLR-2003.1, its gantt-notes oracle by PRES-V4 (2026-10-18-batch-03, LED-2026-10-18-batch-03.3) (amended by 2026-12-17-batch-03, LLR-5735.1/LLR-5736.1) |
| HLR-2103 | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) (amended by 2026-12-17-batch-03, HLR-5735/HLR-5736/LLR-5735.2) |
| LLR-2103.1 | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) (amended by 2026-12-17-batch-03, LLR-5735.2/LLR-5736.1/LLR-5736.2) |

Rows that already had status notes keep them, and the new note is appended after them:
- HLR-404 and LLR-404.1 (2026-12-17-batch-01);
- LLR-2102.1 (2026-12-17-batch-01);
- LLR-4301.2 (2026-12-17-batch-02);
- HLR-2504 (2026-12-11-batch-01);
- HLR-102 (LED-2026-10-26);
- HLR-103 (2026-12-11-batch-01);
- HLR-104 (LED-2026-10-26);
- HLR-105 and LLR-101.10 (HLR-1701 supersessions);
- HLR-209 and LLR-209.1 (2026-12-10-batch-01, 2026-12-11-batch-01);
- HLR-602 (its HLR-4601 supersession and its chip amendment);
- LLR-1803.2, LLR-1904.1 and LLR-2002.1 (their supersessions in part);
- HLR-1904 and HLR-2002 (their wording notes);
- LLR-4501.3 and LLR-4501.4 (2026-12-17-batch-01);
- HLR-2202 and LLR-2202.1 (2026-12-17-batch-02);
- HLR-1001, HLR-2103 and LLR-2103.1 (2026-12-17-batch-01);
- LLR-1001.1 (its oracle supersessions).

## Listed but not amended

The text of each row below stays true after the batch, so the row is unchanged.

- **incG1's checked rows** stay active and unchanged, as incG1's table records:
  - HLR-402 and LLR-402.1: the control-byte rule is reused.
  - LLR-001.4: `ProjectModal` keeps its 62-column box.
  - LLR-403.1.
  - LLR-5541.2: the `#f-start`/`#f-due` echo is kept by LLR-5708.4.
  - HLR-2407 and LLR-2407.1.
  - LLR-604.5.
  - HLR-5424 and LLR-5424.1–.5.
  - HLR-2507 and LLR-2507.1: team sync carries no directory field, and none carries the email.
  - LLR-2602.1.
- **incG2:**
  - LLR-5657.1, LLR-5657.2 and LLR-5657.3: the cleaning text is the same for every strip kind,
    and the entry strip shares it (LLR-5713.5).
  - LLR-5659.2 and LLR-5659.5: `esc` closes "the strip" of any kind. The entry strip is a
    `strip.WhenStrip(kind="entry")` (`app.py` `action_entry_strip`), so LLR-5659.5's
    WhenStrip guard covers it as written.
  - LLR-5659.4: `delete`/`d` are untouched.
  - HLR-5661 and LLR-5661.1: `a` is unchanged, and "one strip at a time" already holds with the
    entry strip.
  - HLR-5672: `say_outcome`'s contract is unchanged. The entry outcomes use it, and the seat is
    amended on LLR-5672.5.
  - LLR-5674.1, LLR-5674.2, LLR-5674.4, HLR-5675, HLR-5676 and LLR-401.1 are unchanged, as
    incG2 records. The census gains the entry echo sink with no new exemption.
- **incG3:**
  - LLR-101.1 (`gantt_axis`), LLR-101.3 (`gantt_plan`), LLR-101.6 (`render_gantt`/`nav_model`
    read `gantt_plan`), LLR-207.1 (`gantt_plan`'s `previous`), LLR-101.4 (`gantt_due_chip`),
    LLR-102.4 (`gantt_echo`) and LLR-602.1 (`GanttGroup.rows`, `_notify_folded`) are function
    contracts that stand as written. The stage gantt is a new path beside them
    (`views.stage_gantt`), and `render_gantt`/`_gantt_frame` are untouched (incG3 §6). The
    behaviour change is carried by the HLR amendments and by LLR-101.2, LLR-101.9, LLR-101.10
    and LLR-209.1.
  - HLR-006 and LLR-006.1: the stage gantt keeps the filter bar under the header and a frame
    two rows shorter (LLR-5727.6), so both texts stay true.
  - HLR-5628 and LLR-5628.3: the lens is still kept between the kanban and the gantt. The stage
    gantt over a lens is carried by LLR-5727.1 and LLR-5727.7.
  - LLR-5624.5: "every board-wide key … on any row" already covers the stage-gantt rows.
  - HLR-008 and LLR-008.1 are **not in the canon**. They are legacy ids of
    `.dev-flow/03-increments/increment-009.md` that were never folded. No row is amended and
    none is invented. The stage gantt's `F` cycle is LLR-5727.2's, and LLR-5721.6 keeps the
    shipped cycle.
- **incG4:**
  - LLR-2403.2 (`PresentKeys`) renders from `PRESENT_KEYS` unchanged.
  - HLR-2405: the K/J naming is unchanged.
  - HLR-4501: the deck is still written to the presented board's `reports/` folder.
  - LLR-4502.1–.5: their clauses stand. The entry exclusion is carried by HLR-4502 and
    LLR-4502.6.
  - HLR-4506: the HTML deck naming is unchanged.
  - HLR-4503 and LLR-4503.4 are reconfirmed by LLR-5737.4.
  - HLR-3106 and LLR-3106.1: every board string already passes `report._e`, and LLR-5738.1
    reaffirms this for entry strings. Batch-01 did the same with LLR-5636.6.
  - HLR-3101 and LLR-3101.3: there is still one extract. `x` attaches the entries in `app.py`.
  - HLR-2204: the home's behaviour is unchanged. The no-notice-under-the-home rule is on
    HLR-2701.
  - HLR-401 and LLR-401.1–.3: the notice uses `notify(..., markup=False)`, and there is no new
    sink.
  - HLR-2402 and LLR-2402.1: the chip algorithm is unchanged.
  - HLR-4504 and LLR-4506.1, LLR-4506.2, LLR-4506.5 are unchanged.
- **Not listed, checked:** LLR-4505.3 ("at most one base word lost") still holds at the two
  shed cells: `↓ ↑` carry no word, and TC-4753 is unchanged.

## Ambiguous / judgment calls

1. **Listed but still true means unchanged.** Batch-01 and batch-02 used the same rule.
   incG3's and incG4's tables describe changes ("extended", "stands unchanged when …") for
   several rows whose text already holds. Only a row the batch would make false or incomplete
   is amended.
2. **`HLR-5624.5` (incG3 §8) is read as HLR-5624.** No `HLR-5624.5` exists. HLR-5624's clause
   "refuse every row edit key on another board's row with the one exact row message" is amended
   for the stage gantt: a stage or roadblock row selects no task (LLR-5729.1). LLR-5624.5 stays
   unchanged (see above).
3. **incG4's `HLR-4504 / HLR-4506.1, .2, .5` is read as HLR-4504 and LLR-4506.1/.2/.5.** All
   four are unchanged.
4. **LLR-4505.2 is amended from the integration ruling.** No increment table lists it. The
   sources are incG3's `evidence/e4-integration.md` item 3 (G-7) and the conductor's ruling at
   incG2's integration ("the 80-column shed is the shipped fit rule").
   - Its "base" is TC-4752's: the same seat with `H` off the bar.
   - A read-only probe of the worktree's `keymap.fit_bar(80, …, "primary")` confirms the shed:
     in both the gantt and the kanban, the `H` bar sheds exactly `↓ ↑` against the base and
     counts 2. Every other main-view cell keeps the base law.
5. **Three amendments are composed from incG3's table and a reading of the code.** No incG3
   LLR states these facts:
   - HLR-103: the stage gantt's gutter column stays blank. `_stage_grow` writes a space gutter.
   - HLR-209 and LLR-209.1: the stage field shades Saturday and Sunday only. `stage_gantt`
     calls `ax.weekends()` with no calendar. incG3's table says the same.
6. **LLR-5016.3 records incG3 §10 Q2 as open.** The question is whether the `?` help keeps the
   shipped gantt legend in the stage gantt. No ruling in `00-e3-rulings.md` or
   `00-e5-rulings.md` answers it, so the amended row names it as open.
7. **R-E4-\* and E5 rulings, checked for canon text:**
   - R-E4-1 (mutant/NC rulings) is increment-internal.
   - R-E4-2's `e E` row is now in LLR-2403.1. Its LLR-5735.2 small-height rule is already in
     that statement.
   - R-E4-3's LLR-5729.4 and LLR-5727.9 amendments are already in those statements. Its
     law-guard re-baselines (README `<`/`>` rows, `KEYBAR_BASE`, the census key,
     `len(KEYMAP) == 73`) pin no canon literal: LLR-401.1's census rule is keyed generically.
   - R-E5-1 to R-E5-8 are in the added statements.
   - R-E5-9 is backlog only. The only canon text an E-ruling changed outside the increment files
     is LLR-4505.2.
8. **R-E4-1's tool note** says that every amended id in a §9 table row needs its case row. That
   note is about the CASE check, not the canon, and it is not done here. The trace below shows
   no CASE gap.

## Fold check

```
canon lines: 1740 -> 1955
HLR/LLR rows: 1712 -> 1927
rows added: 215 unique: True
pre-existing rows changed: 69 not in amended list: [] amended unchanged: []
changed rows whose status names 2026-12-17-batch-03: True
added statements equal the increment files' statements verbatim: True
rows not ending in ' |': 0 ; column split not 4: 0 []
rows holding a control character: 0 ; file ends with one newline: True
new rows contiguous at the end: True
pipes escaped in added: 5 in amended: 1
```

(The last line counts the `\|` escapes: 5 in the added rows, plus 1 in LLR-5546.2's amended
text.)

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-17-batch-03/inc*/01-requirements.md" --base 5f49908 --src taskboard --canon REQUIREMENTS.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 4 US, 249 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 4 gap(s)
```

The four EVID gaps are the expected missing `04-validation.md` records. CANON is clean, and
there are no US, CASE, TEST or SLICE gaps. The exit status is 1 because of the four EVID gaps.
