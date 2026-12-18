# Requirements — taskboard — incP1, the Plan engine (batch 2026-12-18-batch-01)

Commission: `.dev-flow/2026-12-18-batch-01/COMMISSION.md` (P1, US-P1-1..4; the round's verdict
items 1–3); pinned interfaces: `.dev-flow/2026-12-18-batch-01/interfaces.md` §P1→P2 (changes
proposed in `e1-notes.md`, never made here); owner's round: `prototypes/plan/round.html`,
`prototypes/plan/common.py` (`read_plan`, `ladder`, `busy_solo`), `prototypes/ux_revamp/engine.py`
(the grammar the owner saw); verdict `prototypes/plan/verdict-2026-12-18.json`. Base `c9fe665`
(`taskboard/` identical to `5b329ce`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5804..US-5807, HLR-5820..HLR-5829, LLR-5820.1..LLR-5829.3, AT-5820..AT-5829,
>   TC-6700..TC-6770 (E3 added LLR-5820.12–.14, LLR-5822.6, LLR-5825.6 and TC-6766..TC-6770,
>   the next free ids of P1's own range).
> - Every computed value, date, size, word, label and exact message in this file is read from
>   `incP1/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the worktree root; the script forces a
>   throwaway HOME before importing `taskboard`, mirrors the rules below, imports the shipped
>   `models.strip_controls`, `models.parse_iso`, `models.normalise_stage_entry`,
>   `models.normalise_stage_id`, `models._new_id`, `models.Board`, `models._board_holidays`,
>   `dates.read_date_word`, `dates.refusal_notice`, `dates.LIMIT_DAYS`, `dates.add_workdays`,
>   `dates.workdays_between`, `dates.first_workday_after`, `dates.last_workday_on_or_before`,
>   `suggest.fold`, `suggest.STOP` and the project form's `modals.STAGE_NO_NAME`,
>   `modals.STAGE_NAME_TOO_LONG`, `modals.STAGES_TOO_MANY`; it writes nothing but
>   `examples.json` and two throwaway board files under a temp folder). Each threshold names its
>   `examples.json` key; none is typed by hand.
> - TODAY for every threshold is Friday 2026-12-18 (`examples.json` `today`, `today_weekday`).
>   The board calendar of every example is weekend {5, 6} plus Mexico's national holidays, as on
>   the round's boards (`calendar`); `calendar_per_board` adds the United States.
> - The rulings this file applies are proposed in `e1-notes.md` as R-E1-P1-1..R-E1-P1-14; the
>   interface changes as I-P1-1..I-P1-6. E3 applied the owner's R-OWN-8-1 (the trailing `~`),
>   the conductor's R-E3-B8-5..7 (`00-e1-rulings.md`, `00-e3-rulings.md`), I-P1-7 (the line
>   helpers) and I-P1-8 (`Finished` keyed by board and carrying its words); each change is
>   listed in `e3-corrections.md`.

## 1. Scope

**In:**
- `taskboard/plan.py` (new, pure): the line grammar (`read_plan`) and the line helpers P2's
  `alt` keys call (`with_size`, `with_solo`, I-P1-7), the words of a name, the finished stages
  and their real working days (`finished_stages`), the sizing ladder (`size_of`), the open solo
  stages of the board's other projects (`busy_solo`, I-P1-4), the layout (`schedule`: sequence,
  alongside, solo slots, the deadline laid back or planned from today) and the records `ctrl+s`
  will add (`plan_records`).
- `taskboard/models.py`: `Stage.solo`, stored in the board file only when true, read by the stage
  loader (board file and a teammate's `team.json` alike), kept by the project form's save.
- Hostile input: the plan text (size, line count, control characters, markup, accents, sizes 0,
  negative, malformed or huge, unreadable or repeated deadlines, a deadline in the past or on a
  non-working day), hostile stored `solo` values, hostile stored stages on a board read for its
  history (a day at the edge of the date range, R-E3-B8-7), and busy intervals that hold no
  working day, end before they start or lie out of reach.

**Not in:**
- The Plan view, its keys, the preview, "where each `~` comes from" as painted text, the board in
  those weeks, the draft kept for the session, `ctrl+s` inserting the records with one undo, the
  refusal to keep while a problem stands (incP2). P1 gives P2 the data; P2 paints and keeps.
- Which boards are readable and which calendar each one has: the caller reads the registry and
  the files and passes `(board key, board name, Board, Calendar)` tuples (I-P1-3 as amended by
  E3-P1-6: the key is the registry id, or the path of an unlisted board). An inaccessible board
  is never handed to the engine; the engine reads no file. When the index of finished stages is
  built (once when the Plan opens, again when a board changes on disk; R-E3-B8-6) is P2's.
- Re-planning a project that already has stages; `from <day>`, three-point sizes, t-shirt sizes,
  `*` milestones, `<` predecessors, `#` name lines and `//` remarks (backlog; such a line reads as
  a stage name, R-E1-P1-2); a solo control in the project form (backlog: the form keeps the mark,
  LLR-5828.5); `dates.py` (no working-day helper is missing: `add_workdays`, `workdays_between`,
  `first_workday_after` and `last_workday_on_or_before` cover every rule below).
- Any change to `views.py`, `app.py`, `modals.py`, `keymap.py`, `team_sync.py`, `suggest.py` or a
  test file other than the E4 tests (the law guard `tests/test_english.py` gains `plan.STOP_WORDS`
  in its data exemptions, as batches before it added `suggest.STOP` and `entries.KIND_WORDS`).

**Definitions.**
- *Plan text*: the `str` the Plan view's editor holds. Its *lines* are `text.splitlines()` (the
  split Textual 8.2.8's `Document` makes, `textual/document/_document.py:210`), numbered from 1;
  line `n` is the editor's row `n − 1`.
- *Cleaned line*: a line after the shipped `models.strip_controls` and outer whitespace trimmed.
- *Task line*: a cleaned line whose first character is `-`. Its *title* is the rest of the line
  with whitespace runs collapsed to one space.
- *Deadline line*: a cleaned line that is not a task line and whose first whitespace-separated
  word is `by` in any case (`str.casefold`). Its *rest* is the line after that word, trimmed.
- *Stage line*: any other non-empty cleaned line. Its *marks* are its leading run of `!`, `|` and
  whitespace; its *last word* is the last whitespace-separated word after the marks.
- *Size word*: a last word that fully matches 1 to 4 ASCII digits followed by nothing, `d`, `D`,
  `w` or `W`. `N` and `Nd` read N working days; `Nw` reads 5 × N (`constants.week_days`). A
  *size attempt* is a last word that starts with an ASCII digit, or with `+`, `-` or `~`
  followed by one, and is not a size word.
- *Estimate mark*: a last word that is exactly `~`: "size from history" (R-OWN-8-1).
- *Size slot*: a stage line's last word after the marks when it is a size word or the estimate
  mark; a line may have none. The size slot is the one place the size is read from and the one
  place the line helpers write to.
- *Name*: a stage line's words after the marks, the size slot left out, joined by one space;
  accents, case and markup characters are kept as typed.
- *Line helpers* (I-P1-7, R-E3-B8-5): `with_size(line, days)` with `days` 1 to 260 or `None`, and
  `with_solo(line, on)`, each over one raw editor line and returning the new line. They read the
  line with the same anatomy `read_plan` uses (marks, words, size slot), after
  `models.strip_controls`; a line that is not a stage line (blank, task or deadline line) has no
  size slot and no marks to change.
- *Step*: `Step(name, line_no, size, solo, alongside, tasks, task_lines)` — `size` the typed
  working days or `None`; `tasks` the titles and `task_lines` their line numbers, in line order
  (I-P1-1).
- *PlanText*: `PlanText(steps, deadline, deadline_line, problems)` — `problems` a tuple of
  `(line_no, message)` in line order (I-P1-2).
- *Problem messages (exact):* `A stage needs a name.` (= `modals.STAGE_NO_NAME`), `A stage name
  takes at most 80 characters.` (= `modals.STAGE_NAME_TOO_LONG`), `Too many stages — a project
  takes at most 32.` (= `modals.STAGES_TOO_MANY`), `Not a size — use 3, 3d or 2w; to keep a
  number in the name, end the line with ~ or a size.`, `A size takes 1 to 260 working days; to
  keep a number in the name, end the line with ~ or a size.` (both name the `~` way out,
  R-OWN-8-1), `"|" runs
  alongside the stage above, and there is none.`, `A task needs a stage above it.`, `A task
  title takes at most 200 characters.`, `Too many tasks — a plan adds at most 200.`, `The
  deadline is already set on line <line>.`, and the shipped `dates.refusal_notice("deadline",
  <rest>)` (`messages`). They are plain text; P2 paints them with markup off.
- *Finished stage*: `Finished(project, stage, board, days, board_key, words)` — a stage whose
  state is `done`, with a readable start and a closed day not before it; *days* its real working
  days; `board` its board's name (painted); `board_key` its board's key (matched, E3-P1-6);
  `words` the words of its stage name, computed once when the record is built (I-P1-8).
- *Index of finished stages*: the list `finished_stages` returns. Its records carry their words,
  so `size_of` folds no history name per call (R-E3-B8-6).
- *Real working days*: the working days from a stage's start through its closed day, both
  included, on the calendar given for its board (the holidays that calendar holds: a
  `models.board_calendar` holds TODAY's year − 1 through + 8, so an older stage counts its
  holidays as working days, E3-P1-7).
- *Edge day*: `0001-01-01` or `9999-12-31` (`date.min`, `date.max`): the stored days the canon
  names hostile (LLR-5729.4). The engine never adds to or subtracts from one (R-E3-B8-7).
- *Within reach*: a day at most `dates.LIMIT_DAYS` (7,320) days from TODAY, the bound the date
  words keep (LLR-5112.8); the edge days are out of reach (`busy_solo.reach`).
- *Words of a name*: the shipped `suggest.fold` of the name (NFKD, combining marks dropped, lower
  case), split into runs of `[a-z0-9]`, keeping each run of 2 or more characters that is not all
  digits and is not a stop word. The stop words are the shipped `suggest.STOP` plus `al`, `con`,
  `lo`, `sin`, `unas`, `unos` (`constants.stop_words`, `stop_words_added`).
- *Median*: the middle value of the sorted days; for an even count the mean of the two middle
  values rounded half up.
- *Size*: `Size(days, estimated, rung, basis)` — `rung` one of `typed`, `similar`, `board`,
  `default`; `estimated` is false only for `typed` (P2 marks it `~`); `basis` the finished stages
  the median came from.
- *Busy interval*: `(start, end, label)` dates both included (I-P1-4). It *holds* the working
  days between its first working day on or after `start` and its last working day on or before
  `end`; one that holds none, or whose end is before its start, holds nothing.
- *First day*: TODAY when it is a working day of the board's calendar, else the first working
  day after it (R-E1-P1-1).
- *Group*: a step that is not alongside and the alongside steps that follow it.
- *Limit*: the deadline when it is a working day, else the last working day before it.
- *Row*: `Row(step, size, start, end, wait, behind)` (I-P1-5), one per step in step order;
  *Schedule*: `Schedule(rows, fits, latest_start, short)`.
- *Search window* (R-E3-B8-6): at most 520 working days (`constants.scan_back`) from a top day
  down, in which the latest start is found by bisection. The bisection assumes a later start
  never ends the layout earlier, so the days that fit come first. That is checked, not proven:
  `schedule.bisection_check` finds it equal to a scan of the whole window on 402 cases (the
  owner's two deadlines and 400 seeded random plans), 0 differing.
- *Records*: the `(list[dict], list[Task])` pair `plan_records(schedule, project_id, phase)`
  returns (I-P1-6): each stage is the stored dict the stage loader (as amended by LLR-5828.2)
  returns, keys `id`, `name`, `start`, `end`, `state`, `closed` in that order, then
  `"solo": true` only for a solo stage.

## 2. Source user stories

- **US-5804 (US-P1-1).** As the owner, I type a project's steps, one per line, and each becomes a
  stage: a size is optional (`3`, `3d` or `2w`); `- task` adds a task to the stage above;
  `! step` marks a solo stage; `| step` runs alongside the stage above; `by <day>` sets a
  deadline.
- **US-5805 (US-P1-2).** A step without a size takes one, always marked `~` with its source, from
  the first rung that applies: the median real working days of finished stages that share a word
  with it, on any board; else the board's median; else 3 working days.
- **US-5806 (US-P1-3).** A solo stage never overlaps another solo stage, in this plan or in
  another project on the same board. It waits for the slot and shows the wait.
- **US-5807 (US-P1-4).** The plan is laid back from the deadline and states the latest start. If
  it does not fit, it is planned from today and states how many working days are missing and
  when it should have started.

## 3. High-level requirements

### HLR-5820 — the line grammar
- **Traceability:** US-5804 · US-5807 · verdict item 1 · `prototypes/plan/v_plan_a.py` CUES ·
  R-OWN-8-1 (the trailing `~`) · R-E3-B8-5 (the line helpers, I-P1-7).
- **Statement:** The system shall apply one line grammar — `<name> [N|Nd|Nw|~]`, `!`, `|`,
  `- <task>` and `by <day>` — both to read the plan text line by line into steps (name, typed
  size, solo, alongside, tasks with their lines) and one deadline, in line order, skipping blank
  lines, and to rewrite a stage line's size slot or solo mark.
- **Validation:** `test` — `plan.read_plan` at layer 0.
- **Numeric pass threshold:** all LLR-5820.n thresholds.
- **Acceptance test(s):** AT-5820.
- **Negative control:** read `2w` as 14 working days: `Desarrollo 3w` reads 21, not
  `grammar.owner` 15 → TC-6702, AT-5820 RED.

### HLR-5821 — refused lines and hostile text
- **Traceability:** US-5804 · commission "a mis-typed line … the echo" · E1 card "hostile input".
- **Statement:** The system shall refuse a line it cannot read with one exact problem at its
  line and read nothing from it, and read any text — control characters, markup, accents, 100,000
  lines — totally, never raising, keeping at most 32 steps and 200 tasks.
- **Validation:** `test` — `plan.read_plan` at layer 0, timed for the large text.
- **Numeric pass threshold:** all LLR-5821.n thresholds.
- **Acceptance test(s):** AT-5821.
- **Negative control:** read `QA 0` as a 0-day stage: a step appears and `problems.one_per_line`
  loses line 1 → TC-6714, AT-5821 RED.

### HLR-5822 — finished stages and their real working days
- **Traceability:** US-5805 · the round's "Su duración real se mide en días hábiles desde el
  inicio hasta el día en que cerró" · R-E1-P1-6 · R-E3-B8-7 (hostile stored dates, LLR-5729.4).
- **Statement:** The system shall list every finished stage of the boards it is given, archived
  projects included, with its real working days counted on its own board's calendar, and leave
  out a stage with no real duration, one longer than 260 working days, or one with a stored edge
  day.
- **Validation:** `test` — `plan.finished_stages` at layer 0 over in-memory boards.
- **Numeric pass threshold:** all LLR-5822.n thresholds.
- **Acceptance test(s):** AT-5822.
- **Negative control:** count to the stage's end instead of its closed day: Portal Acme's
  `Diseño` reads 10, not `finished.round` 11 → TC-6726 RED.

### HLR-5823 — the sizing ladder
- **Traceability:** US-5805 · verdict item 2 (the `~` source as shown) · R-E1-P1-5, R-E1-P1-7 ·
  E3-P1-6 (the board matched by key).
- **Statement:** The system shall size a step from its typed size, else the median of the
  finished stages on any board that share a word with its name, else the median of the
  finished stages of the plan's board (matched by its key), else 3 working days, and return the
  rung and the stages the median came from.
- **Validation:** `test` — `plan.size_of` and the words rule at layer 0.
- **Numeric pass threshold:** all LLR-5823.n thresholds.
- **Acceptance test(s):** AT-5823.
- **Negative control:** look for similar stages on the plan's board only: `Estrategia digital`
  planned on `Operación` reads 3 `default`, not `ladder.other_board_similar` 10 → TC-6732 RED.

### HLR-5824 — the sequence and alongside
- **Traceability:** US-5804 · verdict item 3 ("desde hoy") · R-E1-P1-1.
- **Statement:** The system shall lay the steps from the first day in working days of the board's
  calendar, each group starting the working day after the group above ends and each alongside
  step starting with its group.
- **Validation:** `test` — `plan.schedule` at layer 0.
- **Numeric pass threshold:** all LLR-5824.n thresholds.
- **Acceptance test(s):** AT-5824.
- **Negative control:** start on the first working day after TODAY (the round's engine):
  `schedule.owner` starts 2026-12-21, not 2026-12-18 → TC-6737 RED.

### HLR-5825 — solo slots
- **Traceability:** US-5806 · R-E1-P1-8 · `prototypes/plan/common.py` `busy_solo` · E3-P1-11
  (an overdue active solo stage) · R-E3-B8-7 (out-of-reach stored dates).
- **Statement:** The system shall start each solo step on the first working day from its group's
  start at which its whole span shares no working day with an open solo stage of the board's
  other projects or a solo step on an earlier line, and state the working days it waited and what
  it waited behind.
- **Validation:** `test` — `plan.busy_solo` and `plan.schedule` at layer 0.
- **Numeric pass threshold:** all LLR-5825.n thresholds.
- **Acceptance test(s):** AT-5825.
- **Negative control:** ignore the plan's own solo steps: in `schedule.solo_plan` `B` overlaps
  `A` with wait 0 → TC-6743 RED.

### HLR-5826 — the deadline
- **Traceability:** US-5807 · verdict item 3 · R-E1-P1-9 · R-E3-B8-6 (both searches a bounded
  bisection).
- **Statement:** The system shall, when a deadline is read, lay a plan that fits back from the
  deadline to its latest start, and plan one that does not fit from the first day, stating the
  working days missing and the day it should have started, each day found in a search window of
  at most 520 working days.
- **Validation:** `test` — `plan.schedule` at layer 0.
- **Numeric pass threshold:** all LLR-5826.n thresholds.
- **Acceptance test(s):** AT-5826.
- **Negative control:** keep the forward layout when the plan fits: `deadline.owner_mar26`
  starts 2026-12-18, not 2027-01-12 → TC-6749, AT-5826 RED.

### HLR-5827 — the records `ctrl+s` will add
- **Traceability:** US-5804 · commission US-P2-2 · I-P1-6 (stored dicts) · R-E1-P1-10 ·
  E3-P1-2.
- **Statement:** The system shall build, from a schedule, one planned stage per row with fresh
  ids unique within the plan, as the stored dict the stage loader (as amended by LLR-5828.2)
  returns unchanged, and one task per task line dated with its stage, in line order.
- **Validation:** `test` — `plan.plan_records` at layer 0.
- **Numeric pass threshold:** all LLR-5827.n thresholds.
- **Acceptance test(s):** AT-5827.
- **Negative control:** return `models.Stage` values (the drafted shape): the loader drops each
  one on save and the project reads no stage, not `records.stages` → TC-6754, AT-5827 RED.

### HLR-5828 — `Stage.solo` stored and kept
- **Traceability:** US-5806 · I-P1 `Stage.solo` (interfaces §P1→P2) · HLR-5701 · LLR-5706.2 ·
  R-E1-P1-11.
- **Statement:** The system shall carry `solo` on every stage, store it in the board file only
  when true, read it as true only for a stored JSON `true`, and keep it through a load and save
  and through the project form's save.
- **Validation:** `test` — `models.Stage`, `Board.load`/`save`, `Project.from_dict` and
  `models.apply_project_stages` at layer 0.
- **Numeric pass threshold:** all LLR-5828.n thresholds.
- **Acceptance test(s):** AT-5828.
- **Negative control:** the shipped loader: a stored solo stage reads back
  `solo_model.shipped_round_trip_stage` (no `solo`) → TC-6761 RED.

### HLR-5829 — pure and bounded
- **Traceability:** interfaces §P1→P2 ("pure, with no I/O, no app, no clock read") · E1 card
  "hostile input: size" · R-E3-B8-6 (the cost per keystroke) · R-E3-B8-7 (never raises).
- **Statement:** The system shall compute the plan from its arguments alone, reading no file, no
  clock and no app, never raising on any stored board or on any value its own functions return,
  and return within R-E3-B8-6's thresholds on inputs at their bounds.
- **Validation:** `test` — the engine under patched clock and file seams; timed runs.
- **Numeric pass threshold:** all LLR-5829.n thresholds.
- **Acceptance test(s):** AT-5829.
- **Negative control:** read `date.today()` for the first day: the run under the patched clock
  raises → TC-6763 RED.

## 4. Low-level requirements

### 4.1 The line grammar (HLR-5820)

- **LLR-5820.1 — Ubiquitous.** The system shall read the plan text as the lines
  `text.splitlines()` gives, numbered from 1 in that order, so a line's number is its editor row
  plus one.
  - Threshold: `grammar.lines.text` (CRLF, CR, U+2028 and VT breaks) splits into
    `grammar.lines.split` and reads steps on lines 1, 2, 3, 4, 5 and 7 with the names and sizes of
    `grammar.lines.plan`; `grammar.owner` reads steps on lines 1, 2, 5, 6, 7, 8, 9 with tasks on
    lines 3 and 4; 2/2.
  - *NC:* split on `\n` only → `QA 2\rLanzamiento` is one line and the steps differ: RED.
    (TC-6700)
- **LLR-5820.2 — Ubiquitous.** The system shall read each stage line as one step named by its
  name, in line order, keeping the name's accents, case and markup characters as typed.
  - Threshold: `grammar.owner.plan.steps` names (`Descubrimiento` … `Lanzamiento`, 7);
    `grammar.markup_accents` names `[bold]Diseño[/bold] Ñandú` and `ÁRBOL de pruebas`; 2/2.
  - *NC:* fold accents or escape markup in the name → `Diseño` or `[bold]…` differs: RED.
    (TC-6701)
- **LLR-5820.3 — Event.** When a stage line's last word is a size word, the system shall give
  the step that typed size — `N` and `Nd` as N working days, `Nw` as 5 × N — and leave the word
  out of the name.
  - Threshold: the 11 rows of `grammar.sizes` with a size: `QA 3`, `QA 3d`, `QA 3D` → 3; `QA 2w`,
    `QA 2W` → 10; `Desarrollo 3w` → 15; `QA 52w`, `QA 260` → 260; `Lanzamiento 2` → 2;
    `Sprint 1 5` → `Sprint 1` 5; `Fase 2` → `Fase` 2 (R-E1-P1-3, R-OWN-8-1); and
    `grammar.estimate` `Fase 2 5d` → `Fase 2` 5 (the owner's explicit size); 12/12.
  - *NC:* `w` as 7 days → `QA 2w` reads 14: RED. (TC-6702)
- **LLR-5820.4 — Event.** When a stage line's last word is neither a size word nor a size
  attempt, the system shall read the step with no typed size and keep that word in its name.
  - Threshold: `grammar.sizes` `Diseño`, `Release v2`, `Fase dos`, `QA ３` (a full-width digit)
    and `QA 3 d` read size `null` with the line as the name; 5/5.
  - *NC:* read any Unicode digit as a size → `QA ３` reads size 3: RED. (TC-6703)
- **LLR-5820.5 — Event.** When a stage line's marks hold `!`, the system shall mark the step
  solo.
  - Threshold: `grammar.marks` `! QA`, `!QA`, `| ! QA`, `!| QA`, `!! QA`, `  !   QA  3 ` read
    `solo` true; `QA !` reads `solo` false with the name `QA !`; 7/7.
  - *NC:* require `! ` with a space → `!QA` reads not solo with the name `!QA`: RED. (TC-6704)
- **LLR-5820.6 — Event.** When a stage line's marks hold `|`, the system shall mark the step
  alongside.
  - Threshold: `grammar.marks` `| ! QA`, `!| QA`, `| Integración con SAP`, `|QA`, `||  QA` read
    `alongside` true; `! QA` reads false; 6/6.
  - *NC:* read only a leading `|` → `!| QA` reads not alongside: RED. (TC-6705)
- **LLR-5820.7 — Event.** When a task line is read, the system shall add its title, with its
  line number, to the tasks of the nearest stage line above it, in line order, reading no size
  or mark from the title.
  - Threshold: `grammar.tasks.plan` (`Diseño`: `Mockups`, `Revisión`, `Mockups 3`, `! no mark`
    on lines 2, 3, 4, 6; `QA`: `x` on line 8) and `grammar.owner` (`Diseño`: `Mockups`, `Revisión
    con Globex` on lines 3, 4); 2/2.
  - *NC:* read a size off a task title → `Mockups 3` reads `Mockups`: RED. (TC-6706)
- **LLR-5820.8 — Event.** When a task line holds no title, the system shall skip it, adding no
  task and recording no problem.
  - Threshold: `grammar.tasks` line 5 (`  -   `) adds nothing and `grammar.tasks.plan.problems`
    is empty; `hostile.big_100k_lines` holds `-` lines and none is a task; 2/2.
  - *NC:* record `A task needs a stage above it.` or an empty task for it → a problem or a task
    `""` appears: RED. (TC-6707)
- **LLR-5820.9 — Event.** When a deadline line's rest is a date word, the system shall take the
  day `dates.read_date_word(<rest>, TODAY)` names as the plan's deadline and its line number as
  the deadline line.
  - Threshold: the 8 rows of `grammar.deadline` (`by mar 26` → 2027-03-26, `BY fri` →
    2026-12-25, `By +2w` → 2027-01-01, `by 2027-02-26`, `by today` → 2026-12-18, `by eom` →
    2026-12-31, `by 26 feb` and `  by   feb   26  ` → 2027-02-26), each with deadline line 2;
    8/8.
  - *NC:* match `by` case-sensitively → `BY fri` reads a stage: RED. (TC-6708)
- **LLR-5820.10 — Event.** When a line is empty after cleaning, the system shall skip it, so the
  task and alongside lines below it still belong to the stage above it.
  - Threshold: `grammar.blank.plan`: `Mockups` is a task of `Diseño` and `QA` is alongside,
    across empty and spaces-only lines; 1/1.
  - *NC:* let a blank line end the stage → `Mockups` reads `A task needs a stage above it.`: RED.
    (TC-6709)
- **LLR-5820.11 — Ubiquitous.** The system shall read two stage lines with the same name as two
  steps and two task lines with the same title as two tasks (R-E1-P1-14).
  - Threshold: `grammar.duplicates.plan`: two steps `QA`, the second with tasks `x`, `x`; 1/1.
  - *NC:* merge steps by name → one step `QA`: RED. (TC-6710)
- **LLR-5820.12 — Event.** When a stage line's size slot is the estimate mark `~`, the system
  shall read the step with no typed size, leave the `~` out of its name and keep the word before
  it in the name, whatever that word is (R-OWN-8-1).
  - Threshold: `grammar.estimate` `Fase 2 ~` → `Fase 2`, `Lanzamiento 2027 ~` → `Lanzamiento
    2027`, `! Fase 2 ~` → `Fase 2` solo, `QA ~` → `QA`, `Sprint 1 ~` → `Sprint 1`, each with size
    `null` and no problem; 5/5.
  - *NC:* read `~` as a word of the name → `Fase 2 ~` reads the name `Fase 2 ~`; or read the word
    before it as the size → `Fase 2 ~` reads `Fase` sized 2: RED. (TC-6766)
- **LLR-5820.13 — Event.** When `with_size(line, days)` is called, the system shall return the
  line, its controls removed and its trailing whitespace dropped, with only its size slot
  changed: replaced by ` <days>` (or appended when it has none), or for `None` removed, then
  ` ~` written when the line would otherwise end in a size word, a size attempt or `~`
  (R-OWN-8-1, R-E3-B8-5); a line that is not a stage line comes back unchanged.
  - Threshold: the 20 rows of `line_helpers.with_size`, each `result` and what it `reads` (e.g.
    `Fase 2 5d` + `None` → `Fase 2 ~`, reading `Fase 2` with no size; `Fase 2` + `None` →
    `Fase`; `Desarrollo 3w` + 3 → `Desarrollo 3`; `Fase 2b` + `None` → `Fase 2b ~`; `  - Mockups`,
    `by mar 26` and blank lines unchanged); `line_helpers.round_trip` `size_none_same_name` and
    `size_5_same_name` 32 of 32 `lines` (the name and marks kept, only the size changed); 3/3.
  - *NC:* drop the size and write no `~` (P2's drafted `alt+0`) → `Fase 2 5d` + `None` gives
    `Fase 2`, which reads `Fase` sized 2: RED. (TC-6767)
- **LLR-5820.14 — Event.** When `with_solo(line, on)` is called, the system shall return the line
  unchanged when it is not a stage line or its solo mark already equals `on`, else its
  indentation, then `| ` when its marks hold `|`, then `! ` when `on`, then the line after its
  marks (R-E3-B8-5).
  - Threshold: the 14 rows of `line_helpers.with_solo` (e.g. `| Integración con SAP` on →
    `| ! Integración con SAP`; `!! QA`, `!| QA`, `|! QA` off → `QA`, `| QA`, `| QA`;
    `  Diseño 3` on → `  ! Diseño 3`; `! QA` on unchanged; task, deadline and blank lines
    unchanged); `line_helpers.round_trip` `solo_flip_same_rest` and `solo_same_unchanged` 32 of
    32; 3/3.
  - *NC:* remove only a leading `! ` (P2's drafted `alt+s`) → `!! QA` and `!| QA` off still read
    solo: RED. (TC-6768)
  - (E5, E5-B8-3) The rewrite never changes the line's kind: when the result would read as
    another kind — a solo stage named `by …` or `- …`, which has no spelling without its mark —
    the line comes back unchanged. Threshold: the 19 rows of `line_helpers.with_solo` (the 14
    above, `line_helpers.solo_kind_kept` — `! by hand 2`, `! by mar 26`, `! - Mockups 3`,
    `!By the river` — off unchanged, and `|! by mar 26` off → `| by mar 26`, still a stage);
    setting the mark either way keeps a stage line of the 32 and the 4 a stage line; 2/2.
  - *NC:* rewrite whatever the result reads as (the E4 tree) → `! by mar 26` off gives the
    deadline `by mar 26`, which a keep writes as the due date: RED. (TC-E5-B8-3)
- **LLR-5820.15 — Ubiquitous.** (E5, E5-B8-6) The system shall decide each line's kind —
  blank, task, deadline or stage — by one rule that `read_plan`, `with_size` and `with_solo`
  share (`plan._kind`).
  - Threshold: the rule patched to read every non-blank line as a stage → `Diseño`,
    `- Mockups` and `by fri` read as three stages and no deadline, and both helpers treat
    `- Mockups` as a stage; 1/1.
  - *NC:* the kind decided inline in `read_plan` (the E4 tree) → a task and a deadline: RED.
    (TC-E5-B8-6)

### 4.2 Refused lines and hostile text (HLR-5821)

- **LLR-5821.1 — Unwanted.** If a stage line has no name once its marks and size word are left
  out, then the system shall read no step from it and record `A stage needs a name.` at its line.
  - Threshold: `problems.only_size` (`3`), `only_marks_size` (`! 3`), `only_bar` (`|`),
    `only_bang` (`!`), and `grammar.estimate` `~` and `! ~` each read no step and the problem at
    line 1, equal to `modals.STAGE_NO_NAME`; 6/6.
  - *NC:* read `3` as a stage named `3` → a step: RED. (TC-6711)
- **LLR-5821.2 — Unwanted.** If a stage line's name is longer than 80 characters, then the
  system shall read no step from it and record `A stage name takes at most 80 characters.`
  (`modals.STAGE_NAME_TOO_LONG`) at its line.
  - Threshold: `problems.name_80` none (an 80-character step is read); `name_81`,
    `name_81_spaces` (81 after whitespace collapses) and `hostile.one_line_1m` (1,000,000
    characters) the problem at line 1; 4/4.
  - *NC:* cut the name to 80 → a step and no problem: RED. (TC-6712)
- **LLR-5821.3 — Unwanted.** If a stage line's last word is a size attempt, then the system shall
  read no step from it and record `Not a size — use 3, 3d or 2w; to keep a number in the name,
  end the line with ~ or a size.` at its line.
  - Threshold: `grammar.sizes` `QA 12345`, `QA 99999999999999999999`, `QA -3`, `QA +3`,
    `QA 3.5`, `QA 3x`, `Fase 2b`, and `grammar.estimate` `QA ~5` and `Fase 2~` (a `~` glued to a
    number) → `messages.not_size`, with no integer conversion of more than 4 digits; 9/9.
  - *NC:* keep a size attempt in the name → `QA -3` reads a step named `QA -3`: RED. (TC-6713)
- **LLR-5821.4 — Unwanted.** If a stage line's size word reads 0 or more than 260 working days,
  then the system shall read no step from it and record `A size takes 1 to 260 working days; to
  keep a number in the name, end the line with ~ or a size.` at its line.
  - Threshold: `grammar.sizes` `QA 0`, `QA 0d`, `QA 0w`, `QA 261`, `QA 53w`, `QA 9999w`, and
    `grammar.estimate` `Lanzamiento 2027` (the owner's likeliest case) → `messages.size_range`;
    `QA 260` and `QA 52w` read 260 (`constants.size_max`); 9/9.
  - *NC:* clamp to 1..260 → `QA 261` reads a step of 260: RED. (TC-6714)
- **LLR-5821.5 — Unwanted.** If a stage line marked alongside comes before any step has been
  read, then the system shall read no step from it and record `"|" runs alongside the stage
  above, and there is none.` at its line.
  - Threshold: `problems.bar_first`: the problem at line 1 and one step `Diseño`; 1/1.
  - *NC:* read it as a plain step → two steps: RED. (TC-6715)
- **LLR-5821.6 — Unwanted.** If a stage line is read while the plan already holds 32 steps, then
  the system shall read no step from it and record `Too many stages — a project takes at most
  32.` (`modals.STAGES_TOO_MANY`) at its line.
  - Threshold: `problems.stages_33`: 32 steps, the last `Etapa k32`, the problem at line 65, 32
    tasks (the 33rd stage's task left out); 1/1.
  - *NC:* keep the 33rd → 33 steps: RED. (TC-6716)
- **LLR-5821.7 — Unwanted.** If a task line comes before any stage line, then the system shall
  read no task from it and record `A task needs a stage above it.` at its line.
  - Threshold: `problems.task_first`: the problem at line 1 and `Diseño` holding the one
    `Mockups` of line 3; 1/1.
  - *NC:* give it to the next stage → `Diseño` holds two tasks: RED. (TC-6717)
- **LLR-5821.8 — Unwanted.** If the nearest stage line above a task line was refused, then the
  system shall read no task from that line and record no problem for it.
  - Threshold: `problems.unread_stage_tasks`: one problem (line 2) and `Descubrimiento` holding
    no task; 1/1.
  - *NC:* give the tasks to the last read step → `Descubrimiento` holds `Mockups`,
    `Revisión`: RED. (TC-6718)
- **LLR-5821.9 — Unwanted.** If a task title is longer than 200 characters, then the system shall
  read no task from its line and record `A task title takes at most 200 characters.` at its line.
  - Threshold: `problems.title_200` none; `problems.title_201` the problem at line 2; 2/2.
  - *NC:* cut the title to 200 → a task and no problem: RED. (TC-6719)
- **LLR-5821.10 — Unwanted.** If a task line is read while the plan already holds 200 tasks,
  then the system shall read no task from it and record `Too many tasks — a plan adds at most
  200.` at its line.
  - Threshold: `problems.tasks_201`: 200 tasks, the last `t200`, the problem at line 202; 1/1.
  - *NC:* no cap → 201 tasks: RED. (TC-6720)
- **LLR-5821.11 — Unwanted.** If a deadline line's rest is not a date word (empty, not ASCII, a
  day its month does not have, or more than 20 years from TODAY), then the system shall keep no
  deadline from it and record `dates.refusal_notice("deadline", <rest>)` at its line.
  - Threshold: `problems.deadline_empty` (`Not a date: deadline "" — …`), `deadline_spanish`,
    `deadline_feb30`, `deadline_far` and `deadline_long` (the short notice, no echo) with
    deadline `null`; 5/5.
  - *NC:* read `by` alone as no line at all → no problem: RED. (TC-6721)
- **LLR-5821.12 — Unwanted.** If a deadline line comes after a deadline has been read, then the
  system shall keep the first deadline and record `The deadline is already set on line <line>.`
  at the later line.
  - Threshold: `problems.deadline_twice`: deadline 2026-12-25 and the problem `… on line 1.` at
    line 3; `problems.deadline_after_bad`: the refusal at line 1 and the deadline 2026-12-25 from
    line 3, with no "already set"; 2/2.
  - *NC:* the later line wins → `deadline_twice` reads 2026-12-21: RED. (TC-6722)
- **LLR-5821.13 — Unwanted.** If a line holds control characters (C0 but tab and newline, DEL,
  C1), then the system shall remove them with `models.strip_controls` before the line is read.
  - Threshold: `hostile.bell_nul` → `Diseño` 3; `escape_bang` → solo `QA`; `c1_task` → task
    `Mockups`; `nul_by` → deadline 2026-12-25; `del_char` → `Diseño` 10; `csi_title` →
    `[31mRojo[0m` 2; `tab_size` and `nbsp_size` → `Diseño` 3; 8/8.
  - *NC:* keep the controls → the name holds `\x07` or `escape_bang` is not solo: RED. (TC-6723)
- **LLR-5821.14 — Ubiquitous.** The system shall record at most one problem per line — the first
  that applies in the order size slot (a `~` raises none), name, name length, alongside first,
  stage count for a stage line, and stage above, title length, task count for a task line — in
  line order.
  - Threshold: `problems.one_per_line.plan.problems` (`| 0` → `size_range` only; `! 3`, `|  ` →
    `no_name`; line 5 → `task_long`), four problems in line order; 1/1.
  - *NC:* record every rule that fails → line 1 holds three problems: RED. (TC-6724)
- **LLR-5821.15 — Unwanted.** If the plan text holds 100,000 lines (about 1 MB), then the system
  shall read it totally within 1 s (best of 3 runs), never raising.
  - Threshold: `hostile.big_100k_lines`: 32 steps, 200 tasks, the problem count, deadline
    `null`; time under `performance.read_plan.threshold_seconds`; 2/2.
  - *NC:* rescan every line above for each task line → over 1 s: RED. (TC-6725)

### 4.3 Finished stages (HLR-5822)

- **LLR-5822.1 — Ubiquitous.** The system shall count a finished stage's real working days from
  its start through its closed day, both included, on the calendar given with its board (the
  holidays that calendar holds, E3-P1-7).
  - Threshold: `finished.round` (12 records, e.g. Portal Acme `Diseño` 11, App móvil `Diseño` 10,
    Sitio Initech `Diseño` 13, Portal Acme `Descubrimiento` 9 across the 2026-11-16 holiday);
    `finished.calendar_per_board.boards` the same stage 10 on `Solo MX` and 9 on `MX y US`; 2/2.
  - *NC:* one calendar for every board → `MX y US` reads 10: RED. (TC-6726)
- **LLR-5822.2 — Event.** When a finished stage's start through closed day holds no working day,
  the system shall count it as 1 working day.
  - Threshold: `finished.edge` `Fin de semana` (2026-12-05 to 2026-12-06) → 1; 1/1.
  - *NC:* keep 0 → the record reads 0 or is dropped: RED. (TC-6727)
- **LLR-5822.3 — Unwanted.** If a stage is not `done`, has no readable start, has no closed day,
  or closed before its start, then the system shall not list it as finished.
  - Threshold: `finished.edge_input` `w2` (closed before), `w3` (no start), `w4` (no closed),
    `w5` (active), `w9` (start `2026-1-5`) are absent from `finished.edge`; the round's active and
    planned stages are absent from `finished.round`; 6/6.
  - *NC:* use the end when there is no closed day → `Sin cierre` is listed: RED. (TC-6728)
- **LLR-5822.4 — Unwanted.** If a finished stage's real working days exceed 260, then the system
  shall not list it.
  - Threshold: `finished.edge` lists `Un año` (closed `edge_closed_260`) at 260 and leaves out
    `Un año y un día` (`edge_closed_261`) and `Larguísima`; 3/3.
  - *NC:* no bound → `Larguísima` is listed: RED. (TC-6729)
- **LLR-5822.5 — Ubiquitous.** The system shall list the finished stages of every board given,
  archived projects included, in the order given — boards, then projects, then stages in stored
  order — each with its board's name and key, project name, stage name and the stage name's
  words (computed once, I-P1-8), reading a project's stages only through the stage loader (as
  amended by LLR-5828.2).
  - Threshold: `finished.round` in that order (12, each with its board key `desarrollo` or
    `comercial`) and `finished.round_words`; `finished.edge` holds `Archivado` · `Archivada` 5
    and nothing from the project whose `stages` is not a list; 2/2.
  - *NC:* skip archived projects → `Archivada` is absent: RED. (TC-6730)
- **LLR-5822.6 — Unwanted.** If a stage's stored start, end or closed day is an edge day, then
  the system shall not list it as finished, never raising (R-E3-B8-7, LLR-5729.4).
  - Threshold: `finished.edge_dates_input` `w10` (start `0001-01-01`), `w11` (closed
    `9999-12-31`) and `w12` (end `9999-12-31`, closed 2026-12-04) are absent from
    `finished.edge`; `w13` `Casi borde inicio` (from `0001-01-02`) and `w14` `Casi borde fin`
    (closed `9999-12-30`) are listed at 4 each, so a count beside the edge never steps past it;
    no exception; 2/2.
  - *NC:* list them, counted as `dates.workdays_between(start − 1 day, closed)` → `w10` raises
    `OverflowError`: RED. (TC-6769)

### 4.4 The sizing ladder (HLR-5823)

- **LLR-5823.1 — Event.** When a step has a typed size, the system shall size it with that size,
  not estimated, rung `typed`, with no basis.
  - Threshold: `ladder.typed` (`Desarrollo` 15) and `ladder.owner` `Desarrollo` 15, `Lanzamiento`
    2; 3/3.
  - *NC:* run the ladder anyway → `Desarrollo` reads 19 `similar` (Sitio Initech): RED. (TC-6731)
- **LLR-5823.2 — Event.** When a step has no typed size and finished stages on any board share a
  word with its name, the system shall size it with the median of their real working days,
  estimated, rung `similar`, its basis those stages in their order.
  - Threshold: `ladder.owner` `Descubrimiento` 9 (2 stages), `Diseño` 11 (Portal Acme 11 · App
    móvil 10 · Sitio Initech 13), `Integración con SAP` 13, `QA` 5; `ladder.accent_case`
    `DISENO` 11; `ladder.other_board_similar` 10 from `Comercial`; 6/6.
  - *NC:* match names exactly instead of words → `Integración con SAP` reads `board`: RED.
    (TC-6732)
- **LLR-5823.3 — Ubiquitous.** The system shall take the words of a name through the shipped
  `suggest.fold`, as runs of `[a-z0-9]` of 2 or more characters that are not all digits and not
  stop words (`suggest.STOP` plus `al`, `con`, `lo`, `sin`, `unas`, `unos`).
  - Threshold: the 16 rows of `words` (e.g. `Diseño de la API` → `api`, `diseno`; `QA 2` →
    `qa`; `Fase 2026` → `fase`; `Pruebas con usuarios` → `pruebas`, `usuarios`; `Сборка
    модуля` → none); 16/16.
  - *NC:* keep `con` → `Pruebas con usuarios` holds `con` and matches `Integración con ERP`: RED;
    or drop 2-letter words → `QA 2` holds none: RED. (TC-6733)
- **LLR-5823.4 — Event.** When a step has no typed size, no finished stage shares a word with it
  and the plan's board holds finished stages, the system shall size it with the median of that
  board's finished stages — those whose `board_key` is the key given, since two boards may share
  a name (E3-P1-6) — estimated, rung `board`, its basis those stages.
  - Threshold: `ladder.owner` `Capacitación` 10 (9 stages of `desarrollo`),
    `ladder.board_rung` `Pruebas con usuarios` 10, `ladder.no_words` `De la` 10;
    `ladder.same_name_boards` 5 from the 2 stages of `desarrollo-2`, both boards named
    `Desarrollo`; 4/4.
  - *NC:* match the board by its name → `same_name_boards` reads `by_name_median` 9: RED.
    (TC-6734)
- **LLR-5823.5 — Event.** When a step has no typed size, no finished stage shares a word with it
  and the plan's board holds no finished stage, the system shall size it 3 working days,
  estimated, rung `default`, with no basis.
  - Threshold: `ladder.default_rung` (`Cotizar mudanza` on `Operación`) 3
    (`constants.default_days`); 1/1.
  - *NC:* a default of 5 → 5: RED. (TC-6735)
- **LLR-5823.6 — Ubiquitous.** The system shall take a median as the middle value of the sorted
  days, and for an even count as the mean of the two middle values rounded half up.
  - Threshold: the 7 rows of `median` (`[10, 11]` → 11, `[2, 3]` → 3, `[3, 2, 10, 1]` → 3,
    `[10, 11, 13]` → 11); 7/7.
  - *NC:* round half to even → `[10, 11]` reads 10: RED. (TC-6736)

### 4.5 The sequence and alongside (HLR-5824)

- **LLR-5824.1 — Ubiquitous.** The system shall start the plan on the first day: TODAY when it is
  a working day of the board's calendar, else the first working day after it.
  - Threshold: `schedule.first_day`: Fri 2026-12-18 → 2026-12-18, Sat 2026-12-19 → 2026-12-21,
    Fri 2026-12-25 (a holiday) → 2026-12-28, Thu 2026-12-31 → 2026-12-31; 4/4.
  - *NC:* the first working day after TODAY → 2026-12-18 reads 2026-12-21: RED. (TC-6737)
- **LLR-5824.2 — Ubiquitous.** The system shall give each step its size in working days, from its
  start through its end both included, skipping the board calendar's non-working days.
  - Threshold: `schedule.span_holiday` (`QA 3` from 2026-12-23 ends 2026-12-28);
    `schedule.owner` `Descubrimiento` 9 from 2026-12-18 ends 2026-12-31; 2/2.
  - *NC:* count calendar days → `QA 3` ends 2026-12-25: RED. (TC-6738)
- **LLR-5824.3 — Ubiquitous.** The system shall start each group on the first working day after
  the latest end of every step of the group above.
  - Threshold: `schedule.alongside` `D` starts 2026-12-30 after `C` ends 2026-12-29;
    `schedule.owner` `Diseño` starts 2027-01-04 after 2026-12-31; 2/2.
  - *NC:* follow only the group's first step → `D` starts 2026-12-28: RED. (TC-6739)
- **LLR-5824.4 — Event.** When a step is alongside, the system shall start it on its group's
  start day, unless it is solo and waits (LLR-5825.1).
  - Threshold: `schedule.alongside` `B` and `C` start 2026-12-18 with `A`; `schedule.owner`
    `Integración con SAP` starts 2027-01-19 with `Desarrollo`; 2/2.
  - *NC:* start it after the step above → `B` starts 2026-12-28: RED. (TC-6740)
- **LLR-5824.5 — Event.** When no deadline is read, the system shall lay the plan from the first
  day and report `fits` `None`, `latest_start` `None` and `short` 0.
  - Threshold: `schedule.owner` (rows from 2026-12-18 to 2027-03-09); 1/1.
  - *NC:* report `fits` false → RED. (TC-6741)
- **LLR-5824.6 — Event.** When the plan holds no step, the system shall return no row, `fits`
  `None`, `latest_start` `None` and `short` 0, with or without a deadline.
  - Threshold: `schedule.no_steps` (`by fri`) and `schedule.no_steps_empty`; 2/2.
  - *NC:* report `fits` true for a deadline with no step → RED. (TC-6742)

### 4.6 Solo slots (HLR-5825)

- **LLR-5825.1 — Event.** When a solo step's span would share a working day with a busy interval
  or with a solo step on an earlier line, the system shall start it on the first working day
  after the interval in its way that ends last, repeating until its whole span is clear.
  - Threshold: `schedule.solo_busy` (`QA` 2026-12-24 to 2026-12-28 behind `Portal Acme · QA`);
    `schedule.busy_chain` (2026-12-30 behind `Dos · QA`); `schedule.solo_plan` (`B` 2026-12-23
    behind `A`, `C` 2026-12-28); `schedule.owner` `QA` 2027-02-15 to 2027-02-19 behind
    `App móvil · QA`; 4/4.
  - *NC:* check busy intervals only → `B` starts 2026-12-18 over `A`: RED. (TC-6743)
- **LLR-5825.2 — Ubiquitous.** The system shall report each row's `wait` as the working days
  from its group's start up to its start and its `behind` as the label of the interval it starts
  right after, `0` and `""` for a step that did not move.
  - Threshold: `wait` 4, 7, 3, 3 and `behind` as in LLR-5825.1's four cases; every other row of
    `schedule.owner` wait 0 and behind `""`; 2/2.
  - *NC:* count calendar days → `solo_busy` wait 6: RED. (TC-6744)
- **LLR-5825.3 — Ubiquitous.** The system shall never move a step that is not solo for a busy
  interval or a solo step.
  - Threshold: `schedule.not_solo_ignores_busy` (`QA` 2026-12-18 to 2026-12-21, wait 0);
    `deadline.fits_wait` (`A` on 2027-01-05 inside the busy interval); 2/2.
  - *NC:* apply the slot rule to every step → `QA` moves to 2026-12-24: RED. (TC-6745)
- **LLR-5825.4 — Unwanted.** If a busy interval holds no working day or ends before it starts,
  then the system shall let it hold no slot.
  - Threshold: `schedule.busy_weekend` (2026-12-19 to 2026-12-20) and `schedule.busy_reversed`
    leave `QA` 2026-12-18 to 2026-12-21, wait 0; 2/2.
  - *NC:* compare calendar days → `busy_weekend` moves `QA`: RED. (TC-6746)
- **LLR-5825.5 — Ubiquitous.** The system shall give, as the busy intervals of a plan for a
  project, every stage marked solo of the board's other projects that are not archived, whose
  state is not `done`, with a readable start and end within reach, as `(start, end,
  "<project name> · <stage name>")` when its end is on or after TODAY, and as `(start, TODAY,
  …)` when it is `active` and its end is before TODAY (an overdue stage still holds the slot
  today, E3-P1-11), in board order.
  - Threshold: `busy_solo.round` (`App móvil · QA` 2027-02-08 to 2027-02-12; Sitio Initech's
    done `QA` left out); `busy_solo.edge` (`Abierto · Solo vigente`, `Abierto · Solo vencido`
    held 2026-12-14 to 2026-12-18, `Abierto · Solo hoy`, `Abierto · Solo al límite`; the plan's
    own, done, `planned` past its dates (`Solo atrasado`), endless, not solo, `"true"` and
    archived stages left out); `busy_solo.overdue_active` (`! QA 2` starts 2026-12-21, wait 1,
    behind `Abierto · Solo vencido`); 3/3.
  - *NC:* keep done stages → `Abierto · Solo hecho` is listed: RED. (TC-6747)
- **LLR-5825.6 — Unwanted.** If a solo stage's stored start or end is out of reach (more than
  `dates.LIMIT_DAYS` days from TODAY; the edge days included), then the system shall give no busy
  interval for it, never raising (R-E3-B8-7).
  - Threshold: `busy_solo.edge` leaves out `Solo lejano` (end one day past
    `busy_solo.reach.latest`), `Solo borde fin` (end `9999-12-31`) and `Solo borde inicio` (start
    `0001-01-01`) and keeps `Solo al límite` (end `busy_solo.reach.latest`, 2047-01-02);
    `busy_solo.edge_only`: no interval, and `! QA 2` laid 2026-12-18 to 2026-12-21, wait 0;
    2/2.
  - *NC:* keep them → `schedule` over `edge_only`'s stages raises `OverflowError` (the day before
    `0001-01-01`, or the day after `9999-12-31`): RED. (TC-6770)

### 4.7 The deadline (HLR-5826)

- **LLR-5826.1 — Ubiquitous.** The system shall measure the plan against the limit: the deadline
  when it is a working day, else the last working day before it.
  - Threshold: `deadline.non_working_one` (`QA 1` by Sat 2026-12-19 fits from 2026-12-18);
    `deadline.holiday` (limit 2026-12-31 for 2027-01-01); `deadline.owner_mar26` limit
    2027-03-26; 3/3.
  - *NC:* use the deadline as it is → `non_working_one` lays `QA` on Saturday 2026-12-19: RED.
    (TC-6748)
- **LLR-5826.2 — Event.** When the plan laid from the first day ends on or before the limit, the
  system shall lay it from the latest working day, in the search window from the latest start
  that ignores the slots down to the first day, from which it still ends on or before the limit
  — or from the first day when no day of the window does — and report `fits` true,
  `latest_start` that day and `short` 0 (R-E3-B8-6).
  - Threshold: `deadline.owner_mar26` (latest start 2027-01-12, `owner_mar26_room` 15 working
    days from TODAY, `Lanzamiento` ending on 2027-03-26); `deadline.today_exact` (2026-12-18);
    `deadline.holiday` (2026-12-30 to 2026-12-31); `deadline.fits_wait` (latest start
    2027-01-05, `QA` 2027-01-07 to 2027-01-08); `performance.schedule_fit` (no day of the
    window 2029-11-02 to 2031-11-21 fits, so the latest start is the first day 2026-12-18);
    5/5.
  - *NC:* keep the forward layout → `owner_mar26` starts 2026-12-18: RED. (TC-6749)
- **LLR-5826.3 — Unwanted.** If a solo slot keeps the laid-back plan from ending on the limit,
  then the system shall end it on the day its latest start gives, before the limit.
  - Threshold: `deadline.solo_gap` (latest start 2027-01-04, `QA` ends 2027-01-08, limit
    2027-01-13, busy 2027-01-11 to 2027-01-15); 1/1.
  - *NC:* end it on the limit → `QA` overlaps `Otro · QA`: RED. (TC-6750)
- **LLR-5826.4 — Unwanted.** If the plan laid from the first day ends after the limit, then the
  system shall keep that layout and report `fits` false and `short` as the working days after
  the limit through the plan's end.
  - Threshold: `deadline.owner_feb26` (`short` 7, rows from 2026-12-18, `QA` waiting 3 behind
    `App móvil · QA`); `deadline.non_working` (`short` 2); `deadline.today_short` (`short` 1);
    3/3.
  - *NC:* count calendar days → `owner_feb26` short 11: RED. (TC-6751)
- **LLR-5826.5 — Unwanted.** If the plan does not fit, then the system shall report as
  `latest_start` the latest working day, in the search window down from the earlier of the
  latest start that ignores the slots and the working day before the first day, from which the
  plan, laid forward, would have ended on or before the limit, and `None` when no day of the
  window does (R-E3-B8-6).
  - Threshold: `deadline.owner_feb26` 2026-12-09, `deadline.past` 2026-11-30,
    `deadline.today_short` 2026-12-17, `deadline.no_clear` `null` (`constants.scan_back`),
    `performance.schedule_late` `null` (window 1994-01-05 to 1996-01-02); 5/5.
  - *NC:* ignore busy intervals in the search → `no_clear` reads a day: RED. (TC-6752)
- **LLR-5826.6 — Unwanted.** If the deadline is before TODAY, then the system shall plan from the
  first day as not fitting, with `short` and `latest_start` counted as for any late plan and no
  problem recorded.
  - Threshold: `deadline.past` (`by 2026-12-01`: `fits` false, `short` 14, `latest_start`
    2026-11-30) and its text reads no problem; 1/1.
  - *NC:* refuse a past deadline as a problem → a problem at line 2: RED. (TC-6753)

### 4.8 The records (HLR-5827)

- **LLR-5827.1 — Event.** When records are built from a schedule, the system shall build one
  stage per row, in row order, as a stored dict (I-P1-6) with the keys `id`, `name`, `start`,
  `end`, `state`, `closed` in that order — the step's name, the row's start and end as ISO days,
  state `planned`, `closed` `None` — then `"solo": true` only when the step is solo.
  - Threshold: `records.stages` (7 dicts, `QA` the one with `solo`), `records.stage_keys`,
    `records.all_dicts` true; `records.late.first_stage` (starts TODAY, state `planned`); 3/3.
  - *NC:* return `models.Stage` values (the drafted shape) → `all_dicts` false, and
    `normalise_stage_entry` drops each one on save, so the project reads no stage: RED.
    (TC-6754)
- **LLR-5827.2 — Ubiquitous.** The system shall give each built stage a fresh id of 8 lowercase
  hexadecimal characters, unique among the plan's stages.
  - Threshold: every id matches `records.id_pattern`; `records.ids_unique_1000_runs` true; 2/2.
  - *NC:* use the step's index as its id → `1` fails the pattern: RED. (TC-6755)
- **LLR-5827.3 — Event.** When records are built, the system shall build one task per task title
  of each row's step, in line order, with the project id and phase given, its stage's start and
  end as start and due, its stage's id, priority `normal`, not a milestone, and no `created`.
  - Threshold: `records.tasks` (`Mockups`, `Revisión con Globex`: stage index 1, 2027-01-25 to
    2027-02-09, phase `Backlog`, project `p-globex`); 1/1.
  - *NC:* date tasks with the plan's finish → due 2027-03-26: RED. (TC-6756)
- **LLR-5827.4 — Ubiquitous.** The system shall build stage records that the stage loader (as
  amended by LLR-5828.2) returns unchanged — `normalise_stage_entry(rec) == rec` for each — and no
  record from a schedule with no row.
  - Threshold: `records.loader_unchanged` true (`records.shipped_loader_unchanged` false: the
    shipped loader drops `QA`'s `solo`, which is LLR-5828.2's base RED); `records.empty`
    `[0, 0]`; 2/2.
  - *NC:* store `closed` as `""` → the loader reads `None`: RED. (TC-6757)

### 4.9 `Stage.solo` (HLR-5828)

- **LLR-5828.1 — Ubiquitous.** The system shall carry `solo: bool = False` on `Stage`, appended
  after `closed`, so a shipped positional call keeps its fields.
  - Threshold: `solo_model.stage_fields` (`closed` sixth, `solo` seventh);
    `solo_model.positional` (`closed` `2026-12-02`, `solo` false); 2/2.
  - *NC:* put `solo` before `closed` → the positional call reads `solo` `2026-12-02`: RED.
    (TC-6758)
- **LLR-5828.2 — Event.** When a project is saved, the system shall write `"solo": true` after
  `closed` in each stage marked solo and no `solo` key in a stage that is not.
  - Threshold: `solo_model.stored_with_solo_keys`, `stored_without_solo_keys`; a board with no
    solo stage loaded and saved twice keeps its bytes (`no_solo_bytes_kept_shipped`); 3/3.
  - *NC:* always write `"solo": false` → the stage keys and the bytes change: RED. (TC-6759)
- **LLR-5828.3 — Unwanted.** If a stored stage's `solo` is anything other than the JSON `true`,
  then the system shall read the stage as not solo.
  - Threshold: the 10 rows of `solo_model.hostile` (`true` → true; `"true"`, `1`, `1.0`, `"yes"`,
    `null`, `[]`, `{}`, `false`, `[true]` → false); 10/10.
  - *NC:* read truthiness → `"true"` reads solo: RED. (TC-6760)
- **LLR-5828.4 — Event.** When a board file or a teammate's `team.json` new project holds a stage
  stored with `"solo": true`, the system shall read that stage as solo and write it back so on
  save.
  - Threshold: `solo_model.proposed_round_trip_stage` after `Board.load` and `save`; the same
    stage in a new project of a teammate's `team.json`, applied by
    `TeamState.apply_config_to_board` (through the shipped `Project.from_dict`), reads `solo`
    true; 2/2.
  - *NC:* the shipped loader → `solo_model.shipped_round_trip_stage` (no `solo`): RED. (TC-6761)
- **LLR-5828.5 — Event.** When the project form saves an existing project, the system shall keep
  the `solo` of each stage whose id it keeps, read a payload stage's own `solo` key through
  LLR-5828.3 when it has one, and leave a stage with a new id not solo.
  - Threshold: `solo_model.form_keep.result` (`s1` renamed `QA final` stays solo; the new
    `a1b2c3d4` is not); `solo_model.form_keep.explicit_false` (not solo); 2/2.
  - *NC:* normalise the payload alone (the shipped save) → `s1` loses `solo`: RED. (TC-6762)

### 4.10 Pure and bounded (HLR-5829)

- **LLR-5829.1 — Ubiquitous.** The system shall compute `read_plan`, `finished_stages`,
  `size_of`, `busy_solo`, `schedule` and `plan_records` without opening a file, reading the clock
  or the environment, or importing the app, the views or Textual.
  - Threshold: with `builtins.open`, `pathlib.Path.open`, `pathlib.Path.read_text` and the
    `date.today`/`datetime.now` seams of `taskboard.plan`, `taskboard.models` and
    `taskboard.dates` made to raise, `grammar.owner`, `ladder.owner`, `deadline.owner_mar26` and
    `records.stages` come out equal (the records compared with each stage's `id` masked and each
    task's `stage` taken as its stage's index, since the ids are fresh on every run,
    E3-P1-8); a fresh interpreter importing `taskboard.plan` has no
    `textual`, `taskboard.app` or `taskboard.views` in `sys.modules`; 2/2.
  - *NC:* read `date.today()` for the first day → the patched run raises: RED. (TC-6763)
- **LLR-5829.2 — Unwanted.** If `size_of` and `schedule` are given inputs at their bounds, then
  the system shall return within the case's `threshold_seconds` (best of 3 runs, measured on the
  CI's windows-latest and on Linux; R-E3-B8-6).
  - Threshold: `performance.keystroke` — 32 steps (16 solo) sized against 5,000 finished stages
    (the index built beforehand, untimed), 200 busy intervals, `by +52w` — within 0.05 s for the
    32 `size_of` calls and `schedule` together, with its `result`; `performance.schedule` (32
    steps, 16 solo, 200 busy intervals, `by +52w`: `fits` false, `short` 876, `latest_start`
    2026-05-07), `performance.schedule_fit` and `performance.schedule_late` (E3-P1-4's two bound
    cases) within 0.2 s each, with their `result`; 4/4.
  - *NC:* search the window day by day instead of by bisection → `schedule_fit` lays 520 layouts
    of 16 × 52 weeks, over 0.2 s; or fold every history name on each call → `keystroke` over
    0.05 s: RED. (TC-6764)
- **LLR-5829.3 — Unwanted.** If `finished_stages` is given 5,000 finished stages that each span 20
  years, then the system shall return within 1 s (best of 3 runs).
  - Threshold: `performance.finished` (`result_count` 0: every one over 260 working days); time
    under `threshold_seconds`; 2/2.
  - *NC:* count every day of every 20-year span before the bound → over 1 s: RED. (TC-6765)

## 5. Acceptance tests (black-box, through the engine's public calls)

Every AT calls the public functions of `taskboard.plan` (and `taskboard.models` for AT-5828) at
layer 0, with boards built in memory or loaded from `tmp_path`, the clock frozen to `examples.json
today`, `Path.home()` faked by `tests/conftest.py`, and every expected value read from
`examples.json`.

- **AT-5820** — the owner's text. `read_plan(grammar.owner.text, TODAY)` → the 7 steps of
  `grammar.owner.plan` (names, lines, sizes, solo `QA`, alongside `Integración con SAP`, the two
  tasks of `Diseño` on lines 3 and 4); adding `by mar 26` → deadline 2027-03-26 on line 10.
  The owner's `Fase 2 ~` and `Fase 2 5d` lines read `Fase 2` with no size and with 5
  (`grammar.estimate`), and the helpers on the owner's lines give `line_helpers.with_size` and
  `with_solo` (`Fase 2 5d` + `None` → `Fase 2 ~`).
  - Covers HLR-5820, LLR-5820.1–.14.
- **AT-5821** — a hostile paste. `read_plan` of `problems.one_per_line`, `hostile.*` and
  `hostile.big_100k_lines` → the exact problems in line order, the cleaned names, at most 32 steps
  and 200 tasks, no exception, within 1 s.
  - Covers HLR-5821, LLR-5821.1–.15.
- **AT-5822** — the round's history. `finished_stages` over the round's three boards (keys
  `desarrollo`, `comercial`, `operacion`; MX calendar) → `finished.round`; over the edge board,
  its edge-day stages included → `finished.edge`, no exception.
  - Covers HLR-5822, LLR-5822.1–.6.
- **AT-5823** — where each `~` comes from. `size_of` of each step of the owner's text on the
  board keyed `desarrollo` → `ladder.owner` (rung, days, basis).
  - Covers HLR-5823, LLR-5823.1–.6.
- **AT-5824** — the owner's plan with no deadline. `schedule` of the owner's steps and sizes, the
  round's `busy_solo`, MX calendar → `schedule.owner`.
  - Covers HLR-5824, LLR-5824.1–.6.
- **AT-5825** — QA waits. In AT-5824's result `QA` waits 3 working days behind `App móvil · QA`;
  `busy_solo` of the round's `Desarrollo` board for `p-globex` → `busy_solo.round`; of the edge
  board → `busy_solo.edge`, no exception.
  - Covers HLR-5825, LLR-5825.1–.6.
- **AT-5826** — the deadline both ways. The owner's text plus `by mar 26` → `deadline.owner_mar26`
  (fits, start by 2027-01-12, 15 working days from today); plus `by feb 26` →
  `deadline.owner_feb26` (7 working days short, it should have started 2026-12-09).
  - Covers HLR-5826, LLR-5826.1–.6.
- **AT-5827** — keep. `plan_records(<AT-5826 mar 26 schedule>, "p-globex", "Backlog")` →
  `records.stages` (stored dicts, keys `records.stage_keys`) and `records.tasks`; each stage
  record returned unchanged by the stage loader (as amended by LLR-5828.2).
  - Covers HLR-5827, LLR-5827.1–.4.
- **AT-5828** — solo survives. The records' stages written onto a stageless project of a board in
  `tmp_path`, saved, loaded and saved again → `QA` stays solo and the bytes are stable; the
  project form, piloted `P` → `e` → rename `QA` → `alt+s` (TC-6762/3's pilot, E3-P1-14), keeps
  it solo.
  - Covers HLR-5828, LLR-5828.1–.5.
- **AT-5829** — pure and bounded. AT-5820 to AT-5827 rerun under the patched clock and file seams
  give the same results (record ids masked); the five timed cases return in time.
  - Covers HLR-5829, LLR-5829.1–.3.

## 6. Slice of functions to change (verified at file:line on `c9fe665`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | `taskboard/plan.py` (new) | constants `SIZE_MAX = 260`, `WEEK_DAYS = 5`, `DEFAULT_DAYS = 3`, `TASKS_MAX = 200`, `TASK_TITLE_MAX = 200`, `SCAN_BACK = 520`, `ESTIMATE = "~"`, `EDGE_DAYS = (date.min, date.max)`, `STOP_WORDS` (`suggest.STOP` plus `PLAN_STOP`), the problem messages | new | LLR-5820.3, LLR-5820.12, LLR-5821.1–.12, LLR-5822.6, LLR-5823.3, LLR-5823.5, LLR-5826.2, LLR-5826.5 |
| 2 | `taskboard/plan.py` | `Step`, `PlanText`, `read_plan(text, today)` | new: the grammar over `str.splitlines()`, `models.strip_controls`, `_stage_parts`, `dates.read_date_word`, `dates.refusal_notice` | LLR-5820.1–.12, LLR-5821.1–.15 |
| 2b | `taskboard/plan.py` | `_stage_parts(line)`, `with_size(line, days)`, `with_solo(line, on)` | new (I-P1-7): the one anatomy of a stage line (indentation, marks, words, size slot) that `read_plan` and both helpers read | LLR-5820.12–.14 |
| 3 | `taskboard/plan.py` | `words(name)` | new: `suggest.fold`, `[a-z0-9]` runs, length, digits, stop words | LLR-5823.3 |
| 4 | `taskboard/plan.py` | `Finished`, `finished_stages(boards)` | new: over `(key, name, Board, Calendar)` tuples through `models.project_stages`, edge-day stages left out, counting with an early stop past 260, each record's words computed once (I-P1-8) | LLR-5822.1–.6, LLR-5829.3 |
| 5 | `taskboard/plan.py` | `Size`, `size_of(step, finished, board_key)`, `_median(days)` | new: the ladder over the records' words, the board rung matched by key | LLR-5823.1–.6, LLR-5829.2 |
| 6 | `taskboard/plan.py` | `busy_solo(board, project_id, today)` | new (I-P1-4): out-of-reach days left out, an overdue active stage held through TODAY | LLR-5825.5, LLR-5825.6 |
| 7 | `taskboard/plan.py` | `Row`, `Schedule`, `schedule(steps, sizes, busy, cal, today, deadline)`, `_layout(...)`, `_window(...)`, `_latest_fit(...)` | new: first day, groups, slots, limit, laid back or late, both searches a bisection over a window of at most 520 working days | LLR-5824.1–.6, LLR-5825.1–.4, LLR-5826.1–.6, LLR-5829.2 |
| 8 | `taskboard/plan.py` | `plan_records(schedule, project_id, phase)` | new (I-P1-6): each stage the dict `models.normalise_stage_entry` returns (as amended), ids through `models._new_id`, tasks through `models.Task` | LLR-5827.1–.4 |
| 9 | `taskboard/models.py` | `Stage` (`models.py:1161-1170`) | append `solo: bool = False` after `closed` | LLR-5828.1 |
| 10 | `taskboard/models.py` | `normalise_stage_entry` (`models.py:1211-1231`) | append `"solo": True` after `closed` only when the stored value `is True` | LLR-5828.2–.4 |
| 11 | `taskboard/models.py` | `apply_project_stages` (`models.py:1296-1307`) | a payload stage with no `solo` key takes the stored stage's `solo` by id before normalising | LLR-5828.5 |
| — | `taskboard/plan.py` | every function above | pure: imports `models`, `dates`, `suggest` only; no file, clock, environment, app | LLR-5829.1 |

**Count:** 12 slice units in 2 source files (`taskboard/plan.py` new, `taskboard/models.py`),
inside the increment's cap of 4 files; `taskboard/dates.py` is not needed (R-E1-P1-1's first day
is `dates.first_workday_after(today − 1 day)`; an inclusive count is
`dates.workdays_between(start − 1 day, end)`, safe only because a stage with an edge day is left
out first, LLR-5822.6, and a busy interval out of reach is never given, LLR-5825.6).

No change is needed to `normalise_stages`, `project_stages`, `Project.from_dict`,
`Board._to_dict` or `Board.load`: the `solo` key rides `normalise_stage_entry` through all of
them (`models.py:1124`, `1253-1269`, `1549-1553`). Every reader of `project_stages`
(`views.py:4144`, `4160`, `4184`, `8444`; `strip.py:467`; `entries.py:200`, `339`, `353`;
`app.py:5497`, `6569`; `modals.py:1682`) gets `Stage` values with a defaulted `solo` and is
unchanged. The batch-7 test `tests/test_stages_model.py:72` pins the six stored keys of stages
that are not solo, which LLR-5828.2 keeps.

## 7. Windows-first record

No key, terminal feature or system call is added by incP1: the engine is pure and the model
change is a stored key. `text.splitlines()` is the same on Windows; the CRLF a Windows paste
carries is one break (LLR-5820.1, `grammar.lines`). P2 owns the keys.

## 8. Counts

10 HLR (HLR-5820..HLR-5829), 71 LLR (LLR-5820.1..LLR-5829.3, with LLR-5820.12–.14, LLR-5822.6
and LLR-5825.6 added at E3), 10 AT (AT-5820..AT-5829), 71 TC (TC-6700..TC-6770); 2 source files,
12 slice units. Every LLR has one exact negative control.
81 requirements: one over the ~80 bound. Where it would split: the `models.py` group (HLR-5828,
LLR-5828.1–.5, 6 requirements; slice rows 9–11) depends on `plan.py` only through
`plan_records`' dicts, so it can be its own increment and leaves P1 at 75.

E5 (`00-e5-rulings.md`): LLR-5820.15 added (E5-B8-6), LLR-5820.14 amended (E5-B8-3) — 72 LLR,
82 requirements; case ids TC-E5-B8-3, TC-E5-B8-6. `examples.json` gains the 5 `with_solo` rows
and `line_helpers.solo_kind_kept` from `compute_examples.py` (spliced in: a full re-run on this
tree would also rewrite four `shipped_*`/`stage_fields_shipped` facts of the base tree, since
the tree's loader now keeps `solo`).

## Amended canon requirements

The rows below rewrite canon requirements in place for the batch end; their ids are quoted so
this file does not define them.

| canon id | status | amended text |
|---|---|---|
| `HLR-5701` | amended (extended) | The system shall store a project's stages under its `stages` key and a task's stage under its `stage` key, both on a field of the model and written only when there is something to write, and read them through `models.project_stages(project)` and `models.task_stage(project, task)`, both total on any stored value, with a normalised `Stage` carrying `closed` (the ISO day it was set done, `None` otherwise) and `solo` (true only for a stored JSON `true`, written only when true; HLR-5828). |
| `LLR-5701.1` | amended (extended) | When a project with stages is saved, the system shall write its `"stages"` list of normalised stage objects (keys `id`, `name`, `start`, `end`, `state`, `closed`, in that order, then `solo` only for a stage marked solo, LLR-5828.2) under the project's `stages` key only when non-empty, writing no `"stages"` key for a project with no stages. |
| `LLR-5701.3` | amended (extended) | The system shall read a project's stages through `models.project_stages(project)` as a tuple of normalised `Stage` values (each carrying its `closed` day and its `solo` mark, LLR-5828.1) in stored order with duplicate ids removed (first kept), returning `()` when the project is in the readers' rejection set (`None`, `str`, `int`, `float`, `bool`, `list`, `tuple`, `dict`) or holds no readable value, and reading any other object's `stages` attribute, else a legacy `extra["stages"]` value only when the attribute is absent, never when the field is present and empty. |
| `LLR-5701.5` | amended (extended) | If a new project entry comes from a teammate's `team.json`, then the system shall read its stages through the same loading rule (`Project.from_dict`), giving the synced project its normalised stages, `solo` included (LLR-5828.4). |
| `LLR-5706.2` | amended (extended) | When `alt+s` saves an existing project, the system shall replace the project's stages with the draft's stages (existing ids preserved on rename, each kept id keeping its stored `solo` mark, LLR-5828.5, order as listed, each stage's `closed` stamped or cleared per LLR-5706.5), keep every other project field unchanged, and clear the stage of every task of that project whose stage id names no stage in the saved list while keeping the stage of tasks whose id is still present and of stage-less tasks `None`, saving the board and pushing no undo entry. |

Checked and left unchanged: `LLR-5701.2`, `.4`, `.6`–`.9` (no stage key but `solo` changes),
`HLR-5702` / `LLR-5702.1`–`.9` (`solo` rides the same total entry rule; a hostile `solo` is
LLR-5828.3), `LLR-5706.1` (a new project's stages come from the form, which sends no `solo`: not
solo), `LLR-5706.6`, `HLR-5707` / `LLR-5707.2` (the rollback restores the stage dicts as they
were, `solo` included), `HLR-5121` / `LLR-5121.1`–`.3` (the working-day functions reused
unchanged), `HLR-5111` / `HLR-5112` (the date words and the refusal notice reused unchanged),
`LLR-4403.1` (`suggest.fold` and `suggest.STOP` reused, the suggester unchanged), and
`LLR-5704.4` / `LLR-5706.4` (the 8-hex id shape, shared by LLR-5827.2). No canon requirement is
superseded.

## Cross-increment seams

- **P2 (the view)** reads `PlanText.problems` to mark lines and refuse `ctrl+s`, `Step.task_lines`
  and `PlanText.deadline_line` to place rows, `Size.rung`/`basis` for "where each `~` comes
  from", `Row.wait`/`behind` for the wait, `Schedule.fits`/`latest_start`/`short` for the plan in
  words; its `alt+<n>`, `alt+0` and `alt+s` call `with_size`/`with_solo` and keep no grammar of
  their own (I-P1-7). P2 passes `(registry id or path, name, Board, models.board_calendar(board))`
  per readable board to `finished_stages` once when the Plan opens (and again when a board
  changes on disk), the open board's key to `size_of`, `busy_solo(...)` and the open board's
  calendar to `schedule`.
- **P3 (keep)** appends `plan_records(...)`'s stage dicts to the project's stages and inserts its
  tasks with one undo, stamping each task's `created` through its insert path (I-P1-6); it reads
  `PlanText.deadline` for R-OWN-8-2. The items P2 and P3 must change are listed in
  `e3-corrections.md` § For P2/P3.
- **P0** is independent of P1.
