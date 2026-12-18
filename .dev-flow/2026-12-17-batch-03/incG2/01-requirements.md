# Requirements — taskboard — incG2, the entry log (`E`) (batch 2026-12-17-batch-03)

Commission: `.dev-flow/2026-12-17-batch-03/COMMISSION.md` (incG2, US-5702). Pinned interfaces:
`.dev-flow/2026-12-17-batch-03/interfaces.md` (I-G1-1 from incG1; I-G2-1, I-G2-2 pinned here;
I-G3-1 later). Prototype the owner chose: `prototypes/stages/` (`BRIEF.md`, `round.html`,
`common.py`, `v_a_log.py`, `shots/v_a_log/`) and its verdict
`prototypes/stages/verdict-2026-12-17.json`: variant A, entry line on `E` with cues and blanks
allowed, a roadblock without an owner accepted and marked «sin responsable», follow-up default
2 working days, stakeholders (`+handle`) with a person's email, never sent.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5702, HLR-5711..5717 and 5719, LLR-5711.n..5717.n and 5719.n, AT-5711..5717 and
>   5719, TC-6341..6368 and 6372..6380 (HLR-5718, LLR-5718.n, AT-5718 and TC-6369..6371 moved to
>   incG1 by R-E1-1; TC-6377..6380 added by the E3 corrections).
> - Base: `b4c8f4b` (the commission's base). Slice line numbers verified on this snapshot tree
>   (batch 6's tree; batch 5's `models.project_tags` and lens and incG1's stages merge before
>   this increment is built).
> - Every computed date, day count, parsed field, stored example, echo, outcome, cut, hint,
>   cleaned string and constant below is read from `incG2/examples/examples.json`, produced by
>   `incG2/examples/compute_examples.py` (run with the project interpreter
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script forces
>   a throwaway HOME before importing `taskboard`, imports the shipped `strip.clean_line`,
>   `strip.STRIP_MAX_CHARS`, `strip._cut`, `dates.read_date_word`, `dates.add_workdays`,
>   `dates.Calendar`, `models.board_calendar`, `models.parse_iso`, `people.fold`,
>   `views.GRID_MONTHS`, `views.vis` and `keymap.key_line`, and mirrors ONLY the new entry
>   grammar, reader, selection, echo, outcomes and undo texts described below). None is typed by
>   hand: each threshold names its `examples.json` key.
> - TODAY for every threshold is Thursday 2026-12-17 (`examples.json today`, `today_label`).

## 1. Scope

**In:**
- I-G2-1 storage, reader and derived facts: entries in the project's board-file record
  (`project.extra["entries"]`); `entries.project_entries(project)` as the only reader, total on
  hostile stored values; `entries.open_roadblocks(project, today)` with `opened`, `last_note`,
  `next`, `owner`, `silent_days`; `entries.stage_blocked(project, stage_id, today)`.
- The `E` key and the entry line as a new kind (`entry`) of batch 6's ONE strip
  (`taskboard/strip.py`): docked one-line input, never a modal; placeholder, echo cue and key
  hint with the field cues; every field may stay blank; `esc` closes unchanged; Enter submits;
  shared `clean_line` and `STRIP_MAX_CHARS`; hostile typed/pasted text (CRLF, controls, size,
  printable Unicode, IME) cleaned; Windows Terminal key delivery recorded.
- The grammar `[kind:] text [@owner] [+stakeholder ...] [next <day>] [<day>]`:
  - kinds `b:` (roadblock), `n:` (note), `t:` (task), `r:` (resolved); the Spanish words
    (`bloqueo`, `nota`, `tarea`, `resuelto`, `resolve`) and the first letter/any prefix, case
    and accents folded; no kind is a note;
  - `@owner` unique folded prefix of handle or name in the people directory; one owner;
  - `+handle` stakeholders (one or more), unique folded prefix, duplicates dropped, at most 20;
  - `next <day>` read through `dates.read_date_word` (two words then one); a task's trailing date
    word its due; unreadable date words stay in the text;
  - the text is the remaining words, first character upper-cased when it is a letter; blank
    text refused with the cue for every kind except `resolved`.
- A roadblock with no `@owner` is accepted with `owner = None` and marked `no owner`;
  a new roadblock with no readable `next` defaults its follow-up to 2 working days after today
  on the project's calendar (`dates.add_workdays` with `project_calendar`).
- With an open roadblock selected, a note (`n:`, `nota:` or no kind) is its `followup` entry and
  `r:` appends its `resolved` entry; `r:` without a selected open roadblock is refused.
- A `t:` entry creates one task in the target stage with the trailing date word as its due
  (start today, board's first phase, the `Task.stage` field set to the target stage — R-E3-2,
  never `extra["stage"]` — and `extra["people"]` only when there are stakeholders), and records
  its `task_id` on the entry.
- Landing: the entry lands on the selected stage/task/entry's stage read from incG3's
  `TaskboardApp.stage_sel` (R-E3-3), or the selected task / focused project / current stage
  fallback, dated today, with a non-empty unique id.
- Stakeholders are shown as `Name <email>` with the email read through `people.Person.email`
  as incG1 pins it (never in an owner clause, never sent, making no network call); incG1 owns
  `people.py` and the email's storage rules.
- Commit outcomes on batch 6's one status line through `_outcome(text, undo=True)`; one undo
  record per committed entry, reversed by `u` (including the task a `t:` created and the
  resolved/followed roadblock state derived from the entries); undo confirmation on the status
  line; `PermissionError`/`OSError` on save follows batch 6's R-E5-1 (rollback, undo stack
  unchanged/restored, warning, never raises).
- Canon amendments and Windows key record for `E`.

**Not in (commission):**
- Drawing the gantt/log band, open roadblocks list, AHEAD, THREAD, stage colours or drawing
  entries anywhere (incG3); any view/selection keys that draw stages or entries (incG3). incG2
  reads incG3's one selection `TaskboardApp.stage_sel` (R-E3-3) and defines no selection
  attribute of its own.
- The notice at start for roadblocks without follow-up, the `R` presentation show/hide entries
  keys and the HTML export (incG4).
- Stage creation/editing and stages' stored model (incG1, merged before this increment; incG2
  reads `models.project_stages` and `models.task_stage(project, task)` only).
- Editing, deleting, back-dating or moving an entry, the `⇥` entry form, and the tag lens `#`,
  one-project `F` or every-board scope of the log (incG3/later; `round.html` listed the form as
  not shown in the round).
- Sending email, mailto links, network calls, or putting the email in a team folder.
- Any change to `taskboard/views.py`, `taskboard/modals.py`, `taskboard/models.py`,
  `taskboard/report*.py` or `taskboard/team_sync.py`. `taskboard/keymap.py` is owned by this
  increment for the `E` row (R-E1-1); the increment's four source files are `entries.py` (NEW),
  `strip.py`, `app.py` and `keymap.py`.

**Definitions.**
- *Entry*: the I-G2-1 record with fields `id`, `stage`, `kind` (`roadblock` | `note` | `task` |
  `followup` | `resolved`), `at` (ISO date `YYYY-MM-DD`), `text`, `owner` (people handle or
  `None` = «no owner»), `next` (ISO date or `None`), `stakeholders` (tuple of handles),
  `parent` (the roadblock id a `followup`/`resolved` entry belongs to), `task_id` (for `task`).
  Its ten stored keys are `constants.entry_keys` in that order.
- *Stored entries*: the value of a project's `entries` key in its board file (or another board's
  file, or a teammate's `team.json` project after `Project.from_dict` puts it in
  `project.extra`); *read entries*: the tuple `entries.project_entries(project)` returns.
- *Project stages / stage of a task*: `models.project_stages(project)` and
  `models.task_stage(project, task)` (I-G1-1 as amended by R-E1-3: `project` first; it reads the
  task's `Task.stage` field, R-E3-2; incG1 lands them). A stage has `id`, `name`, `start`, `end`,
  `state`, `closed`; a passed id that names no stage of its project is no stage. A stage deleted
  in incG1's editor leaves entries carrying its id: their stage *names no stage* (a ghost id).
- *Current stage of a project* (`examples.json current_stage`): among the project's stages in
  stored order, the last whose readable `start` is on or before today and whose `end` is
  unreadable or on or after today; if none, the first whose readable `start` is after today; if
  none, the last stage; if the project has no stages, none.
- *Selection*: the pure argument of `strip.echo_entry(board, selection, text, today)`:
  `None`, `("stage", project_id, stage_id)`, `("task", task_id)` or
  `("entry", project_id, entry_id)` — the forms of incG3's `TaskboardApp.stage_sel` (R-E3-3) —
  or `("project", project_id)` for the focused-project fallback. The app builds it
  (`TaskboardApp._entry_selection`, LLR-5717.8) in this order: `stage_sel` when it names an
  entry, a stage or a task on the open board (read with a `None` default, so incG2 works before
  incG3 lands; incG2's tests set `app.stage_sel` directly), else the selected task
  (`selected_task_id`), else the focused project (`focused_project_id`), else `None`. A
  `stage_sel` naming nothing on the open board (another board's lens row, a stale id) falls
  through (`selection`). incG2 defines no `selected_entry_id`/`selected_stage_id`.
- *Target*: `(project, stage, entry | None)` resolved from the selection (`targets`):
  an entry's project and its `stage`, a stage's project and stage, a task's project and
  `models.task_stage(project, task)` with that project, a project's `current_stage`, or with no
  selection the board's single non-archived project's `current_stage`; none when any of these
  has no readable stage, except that a selected entry whose stage names no stage of its project
  targets its project with no stage (`ghost.target_e6`, LLR-5716.4).
- *An open roadblock*: a `roadblock` entry of the project for which no `resolved` entry of the
  project has `parent` equal to its id.
- *Entry line*: the cleaned text of the entry strip (`strip.clean_line`, at most
  `constants.strip_max_chars` characters). *Words* are its whitespace-separated tokens.
- *Kind word*: a leading word holding `:`; its head (before the first `:`) is folded (lower
  case, accents dropped, `people.fold`). It is a kind when it is a non-empty prefix of one of
  `block`/`bloqueo` (`roadblock`), `note`/`nota` (`note`), `task`/`tarea` (`task`),
  `resolved`/`resuelto`/`resolve` (`resolved`). The rest of that first word, if any, joins the
  remaining words. No matching kind word means `note`, and a non-matching first word stays in
  the text (`parse["x: no es tipo"]`).
- *Owner token* / *stakeholder token*: a word starting `@` with at least one more character, or
  a word starting `+` followed by a letter; a bare `@` or a `+` not followed by a letter stays
  in the text.
- *Folded person lookup* (`people.fold`): exact handle first; otherwise every person whose
  handle starts with the query, or whose folded name starts with it, or a word of whose folded
  name starts with it. Exactly one hit resolves to that person; zero and two-or-more are refused
  with the exact messages in `messages` (owner/stakeholder unknown/ambiguous).
- *`next <day>` clause* (`parse`): the word `next` (any case) followed by the longest readable
  date word — two words, then one — through `dates.read_date_word`; when no candidate reads, the
  `next` word stays in the text. The last readable clause in word order sets the date. A
  `DateWordError` (including the 20-year bound) leaves every word in the text.
- *Task trailing date* (`parse`): for kind `task`, the longest trailing date word — two words,
  then one — through `dates.read_date_word` only when at least one word remains before it as the
  text/title; a failing tail stays in the text; a `DateWordError` stays in the text with no due.
- *`<Weekday> <Mon D>`*: the fixed English weekday table `Mon..Sun` (never `strftime("%a")`),
  then the locale-free month table `views.GRID_MONTHS` and the day without a zero
  (`examples.json day_label`, `labels.*.day_label`); *`<Mon D>`* is `views.GRID_MONTHS` and the
  day (`labels.*.mon_d`). *`<today label>`* is `Thu Dec 17` (`today_label`).
- *The cue* (`messages.cue`, `cue`): `b roadblock · n note · t task · r resolve — then what
  happened; @owner +stakeholder next <day>`.
- *The placeholder* (`messages.placeholder`, `placeholder`):
  `b: vendor won't deliver the API @maria next fri`. *(Amended at the batch end by R-BE-5: the
  painted copy is English, HLR-204/TC-206; it read `b: el proveedor no entrega la API @maria next
  fri`.)*
- *The key hint* (`hint.pairs`, `hint.plain_194`, `hint.plain_118`): `keymap.key_line` of the
  pairs `b: roadblock · n: note · t: task · r: resolve · @ owner · + stakeholder · next <day> ·
  ↵ log it · esc close` (no `⇥ form`: the form is not in incG2).
- *Echo*: `strip.Echo(text, ok, plan)` (I-S1-1) returned by the pure
  `strip.echo_entry(board, selection, text, today) -> Echo`; `plan` is a `strip.EntryPlan`
  carrying the fields the commit writes (`plans.*`). An echo with `ok` false has no plan and
  Enter changes nothing; its text is the refusal or cue. The refusal precedence is pinned
  (E3-G2-6): no target (`messages.no_target`) → empty text (`messages.cue`) → the first parse
  error (owner/stakeholder messages) → the kind refusal (`r:` without a selected open roadblock;
  a new roadblock/note/task on a target with no stage) → the full log
  (`messages.entries_full`) → `ok`. The echo line is markup-inert Rich `Text` cut with `…` as
  last cell to the strip's content width (the add/due strip's `_cut`, `strip.py:322`;
  `echo_cut.cut_194`, `echo_cut.cut_80`); the hint row is markup-inert
  `keymap.key_line(hint.pairs, width)`, which fits itself to the width by dropping labels from
  the right (`hint.plain_80`).
- *Outcome*: the suffix-less text passed to batch 6's one `_outcome(text, undo=True)` seat
  (`app.py:4528`), which puts it on the status line with ` · u undo`; exact texts in
  `outcomes.*` (`outcomes.status_line` shows the rendered line).
- *Undo confirmation*: the text passed to `_outcome(text, undo=False)`, exact in `undo.*`.
- *Unsent email*: the `email` field of a `people.Person` as incG1 pins it; incG2 reads it for a
  stakeholder clause and never sends it (no SMTP, mailto, socket or network use in the entry
  path) and never writes it to the board file or team folder.

TODAY for every threshold is Thursday 2026-12-17 (`examples.json today`).

## 2. Source user story

- **US-5702.** As the owner, I log what happens to a stage as dated entries on one line (`E`),
  and any field may stay blank: a roadblock with an owner and a next follow-up date; a note; a
  task; a follow-up or a resolution. I can attach a stakeholder (a person with email). Nothing
  that happens on a project is lost.

## 3. High-level requirements

### HLR-5711 — the stored entry shape and the one reader
- **Traceability:** US-5702 · I-G2-1 · commission "Storage" and "Hostile input".
- **Statement:** The system shall store each entry as a JSON object on its project's record in
  the board file under `entries` and read a project's entries back only through the total
  `entries.project_entries(project) -> tuple[Entry, ...]`, in stored order.
- **Validation:** `test` — raw board files and `entries.project_entries` at layer 0; a committed
  entry's board file through the pilot.
- **Numeric pass threshold:** all LLR-5711.n thresholds.
- **Acceptance test(s):** AT-5711.
- **Negative control:** keep entries only in memory or sort them by date on read → the stored
  file lacks the entry or the order changes → TC-6341 / TC-6342 RED.

### HLR-5712 — open roadblocks, silent days and a blocked stage
- **Traceability:** US-5702 · I-G2-1 · commission "No follow-up".
- **Statement:** The system shall derive a project's open roadblocks, their last note, next date
  and `silent_days`, and whether a stage is blocked, through the pure
  `entries.open_roadblocks` and `entries.stage_blocked`.
- **Validation:** `test` — the two pure functions at layer 0 over the fixture entries and
  hostile stored entries.
- **Numeric pass threshold:** all LLR-5712.n thresholds.
- **Acceptance test(s):** AT-5712.
- **Negative control:** count a resolved roadblock as open, or count `silent_days` when someone
  wrote on or after the follow-up date → TC-6345 / TC-6347 RED.

### HLR-5713 — `E`, the one strip's entry kind, cues, cleaning and Windows keys
- **Traceability:** US-5702 · I-G2-2 · I-S1-1 · commission "The entry line on E" and "Rules
  every increment carries".
- **Statement:** The system shall bind `E` in `KEYMAP` to open the entry kind of batch 6's one
  strip docked above the status bar, focused and empty, showing its placeholder, cue and key
  hint, sharing `clean_line`/`STRIP_MAX_CHARS`, closing unchanged on `esc`, submitting on
  `enter`/`ctrl+m`, and keeping focus on its input with printable keys (including `:`, `@`, `+`
  and Windows Terminal's `E`) as text.
- **Validation:** `test` — `KEYMAP`/`key_line` at layer 0; the strip through the pilot; the
  recorded Textual 8.2.8 Windows source evidence (§8).
- **Numeric pass threshold:** all LLR-5713.n thresholds.
- **Acceptance test(s):** AT-5713.
- **Negative control:** open a modal or a second strip instead of the one strip, show the cue
  only on a fully empty line, or let the seat's `escape`/`enter` fire behind the input →
  TC-6349 / TC-6350 / TC-6351 RED.

### HLR-5714 — the entry grammar and its kinds
- **Traceability:** US-5702 · commission "The entry line on E" · prototype `common.read_entry`.
- **Statement:** The system shall read an entry line's kind (exactly `b`/`n`/`t`/`r`, the full
  Spanish words or the full English words, default `note`, any other colon-ended word kept as
  text; R-E5-4), its `@owner`, `+stakeholder` tokens, `next <day>` clause, a task's
  trailing date word and its text (first character upper-cased), leaving unreadable date words
  in the text and refusing a blank text with the cue unless the kind is `resolved`.
- **Validation:** `test` — the pure grammar at layer 0 (`strip.echo_entry` and the entry parser);
  the echo and commit through the pilot.
- **Numeric pass threshold:** all LLR-5714.n thresholds.
- **Acceptance test(s):** AT-5714.
- **Negative control:** require exact `b:`/`n:`/`t:`/`r:` spelling only, or swallow an
  unreadable `next` word → TC-6354 / TC-6356 RED.

### HLR-5715 — owner, stakeholders, «no owner» and the default follow-up
- **Traceability:** US-5702 · commission "His answers" (`sin responsable`) and "The entry line
  on E" · verdict 2026-12-17.
- **Statement:** The system shall resolve `@owner` and `+stakeholder` tokens through the people
  directory by unique folded prefix, refuse unknown, ambiguous, repeated-owner or too-many
  stakeholders with the exact messages, accept a roadblock with no owner as `owner = None`
  marked `no owner`, and give a new roadblock without a readable `next` a follow-up two
  working days after today on the project's calendar.
- **Validation:** `test` — the pure parser/echo/plan at layer 0; the entry through the pilot.
- **Numeric pass threshold:** all LLR-5715.n thresholds.
- **Acceptance test(s):** AT-5715.
- **Negative control:** refuse a roadblock with no `@owner` (the prototype's rule) or count the
  default follow-up in calendar days instead of working days → TC-6358 / TC-6360 RED.

### HLR-5716 — follow-up and resolve on a selected roadblock
- **Traceability:** US-5702 · commission "The entry line on E" · prototype
  `echo_entry`/`commit_entry`.
- **Statement:** The system shall, while an open roadblock is selected, read a note line as its
  `followup` entry (with an optional new next date) and an `r:` line as its `resolved` entry
  (refusing `r:` when no open roadblock is selected), so the roadblock leaves the open list when
  resolved and a follow-up clears its «no follow-up» state.
- **Validation:** `test` — the pure echo/plan and `open_roadblocks` at layer 0; the commit
  through the app with the selection seam.
- **Numeric pass threshold:** all LLR-5716.n thresholds.
- **Acceptance test(s):** AT-5716.
- **Negative control:** write a follow-up with `parent = None`, or resolve the first open
  roadblock of the stage without a selection → TC-6361 / TC-6363 RED.

### HLR-5717 — landing, task creation and the exact echo
- **Traceability:** US-5702 · commission "the entry lands on the selected stage/task/entry's
  stage, dated today" and "a `t:` creates a task in the stage, its trailing date word its due".
- **Statement:** The system shall resolve the target project and stage from the selection, refuse
  when no stage resolves, land every committed entry with the target stage and today's ISO date
  and a unique non-empty id, create one task for a `t:` line in that stage, and show the exact
  echo of roadblock, note and task lines.
- **Validation:** `test` — the pure target resolver and echo at layer 0; the task creation and
  board file through the pilot.
- **Numeric pass threshold:** all LLR-5717.n thresholds.
- **Acceptance test(s):** AT-5717.
- **Negative control:** land the entry on the project's first stage regardless of selection, or
  create the `t:` task without its `Task.stage` field set to the target stage / its due →
  TC-6364 / TC-6367 RED.

### HLR-5719 — commit, outcomes, undo and a failed save
- **Traceability:** US-5702 · commission "undo of an entry (one entry); save failure (R-E5-1)" ·
  I-G2-2 · I-S3-1 · R-E5-1.
- **Statement:** The system shall commit an accepted entry once and atomically into its
  project's entries (through `Board.add_task` for a task), put its exact outcome on the status
  line through `_outcome(text, undo=True)`, let one `u` reverse exactly that entry (and its
  task), put the exact undo confirmation on the status line through `_outcome(..., undo=False)`,
  and on a board save `OSError`/`PermissionError` roll the board back in memory, keep or restore
  the undo stack, keep the strip open on commit, warn `Could not save the board: <reason>`, and
  never raise.
- **Validation:** `test` — the commit/undo paths through the pilot with `Board.save`/
  `save_atomic` monkeypatched to raise `PermissionError`; the status line through the pilot.
- **Numeric pass threshold:** all LLR-5719.n thresholds.
- **Acceptance test(s):** AT-5719.
- **Negative control:** leave the created entry on the board when the save fails, or compare the
  undo with a changed board as `changed` → TC-6372 / TC-6375 RED.

## 4. Low-level requirements

### 4.1 The stored entry shape and the one reader (HLR-5711)

- **LLR-5711.1 — Ubiquitous.** The system shall store each entry as a JSON object on its
  project's record in the board file under the `entries` key of `project.extra`, with the ten
  keys `constants.entry_keys` in that order, writing the key only when the project holds at least
  one entry.
  - Threshold: a board with no entries on any project keeps its bytes; after one roadblock
    commit the project holds one object equal to `stored.roadblock` except its generated `id`,
    with the ten keys of `constants.entry_keys` in order; 2/2.
  - *NC:* always write `"entries": []` on every project → a no-entry board gains the key and its
    bytes change: RED. (TC-6341)
- **LLR-5711.2 — Ubiquitous.** The system shall read a project's entries only through
  `entries.project_entries(project) -> tuple[Entry, ...]`, returning `Entry` values in stored
  order with the I-G2-1 fields and normalized values.
  - Threshold: the fixture project returns the 12 stored ids in their stored order (`e1`…`e7`
    with their follow-up/resolved children interleaved as stored); every returned `Entry` has
    the I-G2-1 fields and the ten-key stored shape shown by `stored.roadblock`,
    `stored.with_no_owner`, `stored.note`, `stored.task`, `stored.followup` and
    `stored.resolved`; an ownerless roadblock reads `owner None` (`stored.with_no_owner`); 2/2.
  - *NC:* sort the returned entries by `at` → the order changes and `e4`/`f2` swap: RED.
    (TC-6342)
- **LLR-5711.3 — If a project's stored `entries` value is unreadable** — not a list, longer than
  `constants.entries_max` items, or holding an item that is not an object, lacks a non-empty
  cleaned `id`, holds a `kind` outside `constants.entry_kinds`, lacks a readable ISO `at`, or
  repeats an id already read — **then the system shall ignore the unreadable part (the whole
  value read as no entries; a bad or repeated item skipped) and never raise.**
  - Threshold: `hostile_read`: `not_a_list`, `non_dicts`, `bad_kind`, `bad_at`, `no_id` each read
    `[]`; `duplicate_id` keeps only `a|one`; `over_max_len` (1,001 items) is 0; `at_max_len`
    (1,000 items) is 1,000; `none_project_len` (project `None`) is 0; `non_project_len` (a value
    that is not a `Project`, `7`) is 0; 10/10.
  - *NC:* iterate a non-list as a list with the reader's catch-all dropped (the list check
    removed and its `except Exception` re-raising) → `hostile_read.not_a_list` (`7`) raises
    `TypeError` out of `project_entries`: RED. (TC-6343) — rewritten at E4 (conductor ruling
    R-E4-1 F-2): the first-pass NC «iterate a non-list as a list or raise on a missing `at`»
    is EQUIVALENT for its first alternative, because the catch-all already reads every
    non-list as `()`; proof in `evidence/e4-incG2-mutants.txt`, the ruled re-run.
- **LLR-5711.4 — If a stored entry field is not the expected type, holds control characters,
  exceeds `constants.entry_field_max` characters, or its `stakeholders` is not a list of at most
  `constants.stakeholders_max` strings, then the system shall coerce that field** — strings
  cleaned of controls, whitespace collapsed, capped, empty optional strings read as `None`;
  `stakeholders` non-strings skipped, cleaned, deduplicated first-kept and capped; `next` only
  when it reads as an ISO date — **and never raise.**
  - Threshold: `hostile_read.hostile_fields` equals its computed row (`id` `e1`, `stage` `s3`,
    `text` 200 chars `hostile_read.hostile_fields_text_len`, `owner`/`parent`/`task_id` null,
    `next` null, `stakeholders` `["laura", "jlo"]`); 1/1.
  - *NC:* keep controls or the 300-character text, or keep a non-string stakeholder → the read
    entry differs: RED. (TC-6344)

### 4.2 Open roadblocks, silent days and a blocked stage (HLR-5712)

- **LLR-5712.1 — Ubiquitous.** The system shall compute a project's open roadblocks through
  `entries.open_roadblocks(project, today) -> tuple[Roadblock, ...]`, in stored order, one for
  each roadblock entry with no `resolved` child, each carrying `entry` (the roadblock `Entry`:
  its `id`, `stage`, `text`, `owner`, `stakeholders` and the rest of I-G2-1), `opened`,
  `last_note` (the latest
  `at` among the roadblock and its `followup` children), `next` (the `next` of the latest
  follow-up carrying one, else the roadblock's own `next`), `owner`, and `silent_days`, with
  `opened` and `last_note` ISO date strings and `next` an ISO date string or `None` (the types
  pinned in I-G2-1, E3-G2-7).
  - Threshold: `open_roadblocks` for the fixture at TODAY has exactly `e4` and `e6` in that
    order: `e4` carries `entry` (`entry.id` `e4`, `entry.text` equal to the fixture roadblock
    and its stakeholder `jlopez`) and `{opened 2026-12-09, last_note 2026-12-14, next
    2026-12-15, owner maria, silent_days 2}` and `e6` carries its `entry` and `{opened
    2026-12-15, last_note 2026-12-16, next 2026-12-18, owner luis, silent_days null}`
    (`open_roadblocks.e4`, `.e6`); resolved `e3` is absent from the tuple; `opened`,
    `last_note` and `next` of `e4` and `e6` are `str` (`open_roadblocks_types`); 4/4.
  - *NC:* include a resolved roadblock, ignore follow-ups for `last_note`/`next`, or return
    `date` objects → the tuple, `e4`'s row or `open_roadblocks_types` changes: RED. (TC-6345)
- **LLR-5712.2 — Ubiquitous.** The system shall compute `Roadblock.silent_days` as
  `(today - next).days` when `next` is readable and earlier than `today` and `last_note` is
  earlier than `next`, and as `None` otherwise (followed, not due yet, due today, or no readable
  next).
  - Threshold: `silent_by_today`: `e4` `null`/`null`/`1`/`2` at 2026-12-14/15/16/17; `e6`
    `null`/`null`/`1` at 2026-12-17/18/19; `silent_after_due_followed` (a follow-up written on
    the passed due date) is `null`; 8/8.
  - *NC:* count days from any passed `next` ignoring `last_note` → `silent_after_due_followed`
    becomes 2 (2026-12-17 minus 2026-12-15) while the required value is `null`: RED. (TC-6346)
- **LLR-5712.3 — Ubiquitous.** The system shall compute
  `entries.stage_blocked(project, stage_id, today)` as true exactly when an open roadblock has
  that stage id and the id names a stage of `models.project_stages(project)`, and false for
  `None`, an unknown or deleted stage id (even one an open roadblock still carries), or no open
  roadblock, never raising.
  - Threshold: `stage_blocked`: `s1` false, `s2` false, `s3` true, `s4` false, `sx` false,
    `null` false; with stage `s3` deleted (`ghost.deleted_stage`) `ghost.stage_blocked_s3` is
    false while `e4` and `e6` stay open (`ghost.open_roadblocks`); 7/7.
  - *NC:* return true for every stage while any roadblock is open, or match the roadblock's stage
    id without the membership check → `s1` true while fixture `stage_blocked.s1` is false, or
    `ghost.stage_blocked_s3` true: RED. (TC-6347)

### 4.3 `E`, the entry strip, cues, cleaning and Windows keys (HLR-5713)

- **LLR-5713.1 — Ubiquitous.** The system shall declare in `KEYMAP` the row for `E`:
  `Key("E", "E", "entry_strip", "Entry", primary=True, group="task")`, live in every view, shown
  on the primary key bar immediately after `a Add`.
  - Threshold: `KEYMAP` has exactly one row equal to `key_row` (`keys E`, `show E`,
    `action entry_strip`, `label Entry`, `primary True`, `group task`, `views None`, `bar True`),
    placed after the `add_task` row; the key bar's primary layer renders its token `key_token`
    (`E Entry`); 2/2.
  - *NC:* bind `e` instead of `E` (collides with Edit) or omit the row → `KEYMAP` differs /
    `E` does nothing: RED. (TC-6348)
- **LLR-5713.2 — Event.** When `E` is pressed on the main screen while no modal,
  `BoardsHome`, capture view, `AddedList` or other strip is open, the system shall open the one
  entry strip docked above the status bar, never a modal, focused and empty, with placeholder
  `messages.placeholder` (while any strip is mounted, no second strip is mounted).
  - Threshold: `E` on the gantt and on the kanban opens one `WhenStrip` of kind `entry` with
    `when_input.value == ""`, focus on its input, placeholder `examples.json placeholder`, no
    modal mounted; `E` again and `E` while the due/add strip is open leave one strip; `E` on the
    home, a modal, the capture view and the Added list opens no strip; 3/3.
  - *NC:* open a `ModalScreen` for the entry line or mount a second strip on a second `E` → RED.
    (TC-6349)
- **LLR-5713.3 — State.** While the entry strip is open, the system shall draw its echo row as
  markup-inert Rich `Text` cut to the strip's content width with `…` as the last cell when
  wider — showing, once a target resolves, the cue `messages.cue` when the line has no text
  (empty or partial, e.g. `b: @maria next fri`), and the no-target refusal before the cue
  (the precedence of the Definitions' *Echo*) — and its key-hint row as the markup-inert
  `keymap.key_line(hint.pairs, width)`, which fits itself to the width.
  - Threshold: with `s3` selected, empty input and `b: @maria next fri` both show
    `echo.state_only_cue` / `echo.partial_cue` equal to `messages.cue` with no plan; an empty line
    with no target on the two-project board shows `echo.empty_no_target` (`messages.no_target`)
    and on the one-project board `echo.empty_single_cue`; the hint at 194, 118 and 80 columns
    equals `hint.plain_194`, `hint.plain_118` and `hint.plain_80` (`hint.plain_80_len` cells,
    labels dropped from the right); a long roadblock echo equals `echo_cut.cut_194` at 194
    columns (`echo_cut.cut_194_len` cells, `…` last) and `echo_cut.cut_80` at 80 columns
    (`echo_cut.cut_80_len` cells, `…` last); 9/9.
  - *NC:* show the cue only on a fully empty line, show the cue before the no-target refusal, or
    draw the echo without its `…` cut → `echo.partial_cue`, `echo.empty_no_target` or
    `echo_cut.cut_80` differs: RED. (TC-6350)
- **LLR-5713.4 — State.** While the entry strip has focus, the system shall give `esc`
  close-unchanged, `enter` and `ctrl+m` submit-through-`Input.Submitted`, and every other
  printable key only the strip's own input action, keeping focus on the strip input and
  running no other seat action or focus traversal.
  - Threshold: `E`, typed `n: algo`, `esc` → strip closed, no board write, selection and focus
    state unchanged; `E`, `n: algo`, `enter` and the same with `ctrl+m` → one entry committed
    and no `TaskDetails`; `tab`/`shift+tab` while focused leave focus on the strip input; 3/3.
  - *NC:* let the view's `focus_exit` action act on `esc` or the app's `details` action act on
    `enter`, or let `focus_next` move focus off the strip → RED. (TC-6351)
- **LLR-5713.5 — Ubiquitous.** The system shall clean and bound every entry line with the shared
  `strip.clean_line` rule and `constants.strip_max_chars` characters (CR, LF and CRLF read as one
  space, `models.strip_controls`, whitespace runs collapsed with tab as whitespace, outer
  whitespace stripped, cut to the cap), keeping printable Unicode literally in the text, names
  and echo.
  - Threshold: `clean.crlf` `b: api caída @maria`, `clean.control` `n: hola mundo`,
    `clean.tabs` `n: uno dos`, `clean.unicode` `t: mañana ñ`, a 250-character line has
    `clean.long_len` 200 and `clean.long_tail` `xxxx`; pasted CRLF/controls and a 250-character
    paste through the pilot behave the same; 6/6.
  - *NC:* keep a control byte or a pasted line break, or refuse `mañana` as a date-strip refusal
    → the cleaned line/text differs: RED. (TC-6352)
- **LLR-5713.6 — State.** While the entry strip input has focus on Windows Terminal, the system
  shall insert every printable character (`:`, `@`, `+`, letters and Unicode) as text at the
  input and run no main-screen action for it; the Windows evidence for `E` and the input
  characters, and the fallback keys, are recorded in §8.
  - Threshold: the Windows key record (§8) for `E` and the input characters; with the strip
    input focused, the pilot pressing the terminal key names `colon`, `at`, `plus`, `b`,
    `space` inserts the expected line and `enter` commits one entry without running
    `edit`/`add_task`/`focus_cycle`; 3/3.
  - *NC:* let a seat action (`e`, `a`, `b`, `t`, `r`) fire while the strip input has focus, or
    drop a non-ASCII printable character → RED. (TC-6353)

### 4.4 The entry grammar and its kinds (HLR-5714)

- **LLR-5714.1 — Ubiquitous.** The system shall read the kind of an entry line from a leading
  word holding `:` when its folded head is exactly one of `b`/`bloqueo`/`roadblock`
  (`roadblock`), `n`/`nota`/`note` (`note`), `t`/`tarea`/`task` (`task`) or
  `r`/`resuelto`/`resolved` (`resolved`), reading a line with no matching kind as `note` and
  keeping any other colon-ended word in the text. *(Amended by R-E5-4, E5-G2-2: a prefix match
  read the e-mail idiom `Re:` as `r:` and resolved the selected roadblock by accident.)*
  - Threshold: `parse` rows `b: api caída @maria next fri +jlo` roadblock, `bloqueo: api caída
    @maria` roadblock, `nota: acme pide facturación` note, `tarea: revisar contrato` task,
    `resuelto: servidor de QA reinstalado` resolved, `resolve: servidor de QA reinstalado`
    note with text `Resolve: servidor de QA reinstalado`, `B: mayúscula` roadblock,
    `x: no es tipo` note with text `X: no es tipo`, and `el proveedor no entrega la API` note
    (9/9); `roadblock: api caída @maria` roadblock, `note: acme pide facturación` note,
    `task: revisar contrato` task, `resolved: servidor de QA reinstalado` resolved; `Re: llamada
    con el proveedor`, `No: hay acuerdo`, `Ta: pendiente`, `block: api caída`, `bloq: api
    caída` and `res: servidor de QA reinstalado` notes keeping the word in their text; on the
    open roadblock `e4` `Re: llamada con el proveedor` echoes `echo.re_on_roadblock` (a
    follow-up) and on `s3` `No: hay acuerdo` echoes `echo.no_on_stage` (12/12); 21/21.
  - *NC:* match only the exact literals `b:`, `n:`, `t:`, `r:` → `bloqueo:` and `resuelto:` read
    as notes with the prefix in the text: RED; accept any folded prefix of a kind word →
    `Re:` reads `resolved`: RED. (TC-6354)
- **LLR-5714.2 — Ubiquitous.** The system shall extract one `@owner` token, zero or more
  `+stakeholder` tokens, any readable `next <day>` clause (two words then one through
  `dates.read_date_word`), and for kind `task` the longest trailing date word (two words then
  one, only with at least one word before it) as its due, and take the joined remaining words
  as the text with its first character upper-cased when it is a letter.
  - Threshold: `parse["b: api caída @maria next fri +jlo"]` has owner `maria`, next `2026-12-18`,
    stakeholders `["jlopez"]`, text `Api caída`; `parse["t: probar pagos en sandbox fri
    +jlopez"]` has due `2026-12-18`, text `Probar pagos en sandbox`, stakeholders `["jlopez"]`;
    `parse["t: llamar jan 11"]` due `2027-01-11`, text `Llamar`; `parse["t: revisar contrato"]`
    due null; `parse["n: ácido"]` text `Ácido`; 5/5.
  - *NC:* leave the kind word or the trailing date word in the text, or keep the first letter
    lower case → RED. (TC-6355)
- **LLR-5714.3 — If a `next <day>` clause or a task's trailing date word is not a date word
  `dates.read_date_word` accepts, including a day outside its 20-year bound, then the system
  shall leave those words in the text (or title) and read no date from them.**
  - Threshold: `parse["b: con next no fecha @maria"]` text `Con next no fecha`, next null;
    `parse["n: texto next"]` text `Texto next`; `parse["t: mañana"]` text `Mañana`, due null;
    `parse["t: llamar 9999-12-31"]` text `Llamar 9999-12-31`, due null; 4/4.
  - *NC:* swallow an unreadable `next` word, or abort/refuse the whole line on
    `DateWordError` → RED. (TC-6356)
- **LLR-5714.4 — Event.** When the line's text is empty and a target resolves (the no-target
  refusal comes first, LLR-5713.3), the system shall refuse it with the cue
  `messages.cue` (no plan, Enter no effect, strip stays open) unless its kind is `resolved`,
  which it accepts with empty text; a partial line such as `b: @maria next fri` is refused the
  same cue.
  - Threshold: `echo.state_only_cue`, `echo.partial_cue` and `b:` each equal `messages.cue` with
    `ok` false; `r:` on open roadblock `e6` is accepted with `plans.resolved_blank.text == ""`
    and echo `echo.resolve_blank_stays_blocked`; 4/4.
  - *NC:* accept a roadblock with empty text, or refuse a blank `r:` → RED. (TC-6357)

### 4.5 Owner, stakeholders, «no owner» and the default follow-up (HLR-5715)

- **LLR-5715.1 — Ubiquitous.** The system shall resolve an `@<name>` owner through the people
  directory by case/accent-folded unique prefix of handle or any word of the name, accepting at
  most one `@` token, refusing unknown, ambiguous or repeated owners with
  `messages.owner_unknown`, `messages.owner_ambiguous` and `messages.owner_many`, and accepting
  a roadblock with no owner with `owner = None`, marked `no owner` in its echo and
  ` · no owner` in its commit outcome. *(Amended at the batch end by R-BE-5: the painted copy is English, HLR-204/TC-206; it read `sin responsable`.)*
  - Threshold: `parse["b: api caída @maria next fri +jlo"].owner == "maria"`; `echo.unknown_owner`
    `@nadie is not in the people directory — add them in People (@).`; `echo.ambiguous_owner` `@ma matches more than one
    person — type more of the name.`; `echo.many_owners` `One owner per entry — keep one @name.`;
    `echo.roadblock_no_owner_default` holds `no owner`; `plans.roadblock_no_owner.owner`
    null and `stored.with_no_owner`; `outcomes.roadblock_no_owner` ends ` · no owner`;
    6/6.
  - *NC:* refuse a roadblock without an owner (prototype rule) or accept the first of an
    ambiguous prefix → RED. (TC-6358)
- **LLR-5715.2 — Ubiquitous.** The system shall resolve each `+<name>` stakeholder through the
  same unique folded prefix lookup, keep resolved handles in line order without duplicates,
  accept at most `constants.stakeholders_max`, and refuse an unknown, ambiguous or over-limit
  set with `messages.stake_unknown`, `messages.stake_ambiguous` and `messages.stake_many`.
  - Threshold: `parse["b: api caída @maria next fri +jlo"].stakeholders == ["jlopez"]`;
    `echo.unknown_stake` `+nadie is not in the people directory — add them in People (@).`; `echo.ambiguous_stake` `+ma
    matches more than one person — type more of the name.`; duplicate `+laura +laura` yields
    `["laura"]` once; 21 distinct stakeholders give `messages.stake_many`; 5/5.
  - *NC:* keep duplicates, accept an unknown `+` token silently, or accept the 21st stakeholder
    → RED. (TC-6359)
- **LLR-5715.3 — Event.** When a new roadblock line has no readable `next <day>`, the system
  shall set its follow-up date to two working days after today on the project's calendar
  (`dates.add_workdays` with `models.project_calendar(board, project_id)`) and show
  `follow-up <Weekday> <Mon D> (2 wd, default)` in its echo; a readable `next` overrides it with
  no default clause.
  - Threshold: `default_follow.from_today` `2026-12-21`, label `Mon Dec 21`; from Friday,
    Saturday and Sunday each `2026-12-22`; with Monday 2026-12-21 a holiday `2026-12-22` label
    `Tue Dec 22`; `board_calendar_from_today` `2026-12-21`; `echo.roadblock_no_owner_default`
    and `echo.roadblock_default_with_holiday`; `echo.roadblock_owner_mail` carries no
    `(2 wd, default)`; `plans.roadblock_owner.next == "2026-12-21"`; 5/5.
  - *NC:* use calendar days (`today + 2`) or ignore the project's calendar holidays → the
    default date/labels differ: RED. (TC-6360)

### 4.6 Follow-up and resolve on a selected roadblock (HLR-5716)

- **LLR-5716.1 — Event.** When a note line (`n:`, `nota:` or no kind) is accepted while an open
  roadblock is selected, the system shall create one `followup` entry on that roadblock's stage
  dated today with `parent` the roadblock id, the line's text, owner and stakeholders, and
  `next` the line's readable `next <day>` or null (so a new readable date becomes the roadblock's
  next follow-up through `open_roadblocks`, and a null leaves the previous one in force), and
  show the follow-up echo with ` · clears «no follow-up»` when the roadblock's `silent_days` is
  not null.
  - Threshold: `plans.followup` (parent `e4`, stage `s3`, at `2026-12-17`, text `Llamada al
    proveedor`, next `2026-12-18`); `plans.followup_no_next` (next null); `echo.followup_next`,
    `echo.followup_no_next` (both clear «no follow-up») and `echo.followup_followed` (no clears
    clause); after commit of `plans.followup` on `e4`, `open_roadblocks` for `e4` has next
    `2026-12-18` and `silent_days` null; after commit of `plans.followup_no_next` on `e4`,
    `open_roadblocks` for `e4` keeps next `2026-12-15` and `silent_days` null (today's note is
    later than the passed date); 5/5.
  - *NC:* write `parent` null, or overwrite the roadblock's next with null, or omit the clears
    clause → RED. (TC-6361)
- **LLR-5716.2 — Event.** When an `r:` line is accepted while an open roadblock is selected, the
  system shall append one `resolved` entry on that roadblock's stage dated today with `parent`
  the roadblock id, the line's text (empty when blank) and stakeholders, so the roadblock leaves
  `open_roadblocks` and `stage_blocked` is recomputed, and show
  `resolves «<roadblock text>» · open <N> days` + optional ` · «<text>»` + ` · <stage> stays
  blocked (<K> more)` when K > 0 else ` · <stage> back on track` + the stakeholder clause.
  - Threshold: `echo.resolve_stays_blocked` (`open 2 days`, `«Servidor de QA reinstalado»`,
    `Integración stays blocked (1 more)`); `echo.resolve_blank_stays_blocked` (no text clause);
    `echo.resolve_back_on_track` (lone roadblock: `Integración back on track`);
    `echo.resolve_with_stake` (with ` · stakeholder Laura Méndez <laura.mendez@acme.com>`);
    `plans.resolved` and `plans.resolved_blank` (text `""`); after commit on `e6`,
    `open_roadblocks` holds only `e4` and `stage_blocked(project, "s3", today)` is still true;
    6/6.
  - *NC:* leave the roadblock open, count the roadblock itself among the `(K more)`, or require
    a non-empty resolution text → RED. (TC-6362)
- **LLR-5716.3 — If `r:` is submitted with no open roadblock selected** — no selection, a stage
  or project selected, a note/task entry selected, or a resolved roadblock selected — **then the
  system shall refuse with `messages.resolve_needs_roadblock`, leave Enter with no effect and
  change nothing.**
  - Threshold: `r: listo` with selection `stage s3` (`echo.resolve_no_roadblock`), `entry e3`
    (resolved, `echo.resolve_no_roadblock_e3`), `entry e5` (note, `echo.resolve_no_roadblock_e5`)
    and `None` on the one-project board (`echo.resolve_no_roadblock_none_single`) each equal
    `messages.resolve_needs_roadblock` with `ok` false, no plan and no board write (not even the
    prototype's single-open-roadblock-in-stage fallback); `None` on the two-project board gives
    `echo.resolve_none_multi` (`messages.no_target`: the target refusal comes first); 5/5.
  - *NC:* resolve the stage's only open roadblock without a selection → RED. (TC-6363)
- **LLR-5716.4 — If the selected entry's stage names no stage of its project (a stage deleted in
  incG1's editor), then the system shall still target that project with no stage, accepting a
  note line as the `followup` and an `r:` line as the `resolved` entry of that entry when it is
  an open roadblock — each written with the roadblock's own stored stage id, the resolve echo
  carrying no stays-blocked/back-on-track clause — and refusing every other line with
  `messages.no_target`.**
  - Threshold: with `ghost.deleted_stage` (`s3`) removed from the project: `ghost.target_e6`
    (project `p-portal`, stage null, entry `e6`); `n: revisado con luis next mon` on `e6` echoes
    `ghost.followup_echo` with plan stage `ghost.followup_plan_stage` and parent
    `ghost.followup_plan_parent`; `r: listo` on `e6` echoes `ghost.resolve_echo` with plan stage
    `ghost.resolve_plan_stage` and parent `ghost.resolve_plan_parent`, and after its commit `e6`
    leaves `open_roadblocks`; `b: otro bloqueo` on `e6` echoes `ghost.roadblock_refused` and
    `n: algo` on the task entry `e7` echoes `ghost.note_on_task_entry_refused` (both
    `messages.no_target`); 6/6.
  - *NC:* return no target for a deleted-stage entry (its roadblock can never be followed or
    resolved), or write the follow-up on another stage → `ghost.followup_echo` is refused or the
    plan stage differs from `s3`: RED. (TC-6379)

### 4.7 Landing, task creation and the exact echo (HLR-5717)

- **LLR-5717.1 — Ubiquitous.** The system shall resolve an entry's target project and stage from
  the selection in this order — selected entry's project and stage, selected stage's project
  and stage, selected task's project and `models.task_stage(project, task)` with that project,
  focused project's `current_stage`, else the board's single non-archived project's
  `current_stage` — using the current-stage rule of the Definitions.
  - Threshold: `targets`: `project` → `s3`, `stage_s2` → `s2`, `entry_e5` → `s2`,
    `entry_e4` → `s3`, `task_t_sso` → `s3` (its `Task.stage` field read by the two-argument
    reader), `unknown_stage` none, `none` none; `current_stage`
    at `2026-11-01`/`2026-11-20` `s1`, `2026-12-05` `s2`, `2026-12-17` `s3`, `2026-12-31`/
    `2027-02-01` `s4`; 13/13.
  - *NC:* ignore the selected entry's stage and use its project's current stage, or always use
    the first stage → `entry_e5` or `current_stage["2026-12-17"]` differs: RED. (TC-6364)
- **LLR-5717.2 — If no target project and stage resolve** — no selection on a multi-project
  board, an unknown stage id, a selection naming a project not on the open board, or a selected
  task whose `models.task_stage(project, task)` is `None` — **then the system shall refuse with
  `messages.no_target`, leaving Enter with no effect and changing nothing.**
  - Threshold: `targets.none`, `targets.unknown_stage`, `targets.task_no_stage` (stage field
    `None`), `targets.task_ghost_stage` (stage id `s9`, naming no stage of the project) and
    `targets.foreign_entry` (project `p-other`) are each null and give `echo.no_target` with
    `ok` false; the board file and entries are unchanged; 6/6.
  - *NC:* write an entry with `stage = None` instead of refusing → RED. (TC-6365)
- **LLR-5717.3 — Event.** When an entry is committed, the system shall append it to its target
  project with the target stage, `at` today's ISO date, a non-empty `id` unique among that
  project's entries, and the plan's `kind`, `text`, `owner`, `next`, `stakeholders`, `parent`
  and `task_id` (`plans.*`, `stored.*`).
  - Threshold: `plans.note_s2` stores `stage s2`, `at 2026-12-17`, `kind note`, `text Diseño
    entregado a desarrollo`, owner/next/parent/task_id null and stakeholders `[]`; two commits
    in a row receive distinct non-empty ids; the stored object has the ten keys of
    `constants.entry_keys` in order; 3/3.
  - *NC:* omit `stage`, write a past/empty `at`, or reuse an existing id → RED. (TC-6366)
- **LLR-5717.4 — Event.** When a `t:` line is committed, the system shall build one `Task` in
  the target project's first phase with title the text, `start_date` today, `due_date` the
  trailing date read or null, the `stage` field (keyword `stage=`, R-E3-2) the target stage and
  `extra["people"]` the stakeholders only when any, record its id as the new `task` entry's
  `task_id`, and add it through `Board.add_task` (which stamps `created`).
  - Threshold: `plans.task_fields` equals the created task (`title Probar pagos en sandbox`,
    `project_id p-portal`, `phase Backlog`, `start_date 2026-12-17`, `due_date 2026-12-18`,
    `stage s3`, `extra {people: [jlopez]}`, no `extra["stage"]`); `models.task_stage(project,
    task)` equals `plans.task_stage.plan_stage` before the save (`plans.task_stage.before_save`)
    and after the board is reloaded from its file (`plans.task_stage.after_reload`); the entry
    equals `stored.task` except its generated `id`/`task_id` with `task_id == task.id`; the
    task in the board file holds `"stage": "s3"` and a `created` stamp; 4/4.
  - *NC:* write the stage into `extra["stage"]` (incG1's `Board._to_dict` drops it, so the task
    reads no stage), drop its due, or record no `task_id` → `plans.task_stage.after_reload`
    differs: RED. (TC-6367)
- **LLR-5717.5 — State.** While the entry strip holds a valid line, the system shall show the
  exact echo of its kind: roadblock `roadblock «<text>» · in <stage> (<project>) · <owner
  clause> · follow-up <Weekday> <Mon D><default clause><stakeholder clause> · the stage turns
  blocked`, note `note «<text>» · in <stage> (<project>) · <today label><stakeholder clause>`,
  task `new task «<text>» · in <stage> (<project>) · due <Weekday> <Mon D>|no due<stakeholder
  clause>`, with `<owner clause>` `owner <name>` or `no owner`, `<default clause>`
  ` (2 wd, default)` only when no readable `next` was given, and `<stakeholder clause>`
  ` · stakeholder <name>` or ` · stakeholder <name> <email>` for each, joined `, `.
  - Threshold: `echo.roadblock_owner_mail`, `echo.roadblock_no_owner_default`, `echo.note`,
    `echo.note_no_email_stakeholder`, `echo.task_with_due`, `echo.task_no_due` each exactly the
    computed string; 6/6.
  - *NC:* show the owner's email in the owner clause, drop the stakeholder's email, or omit the
    ` · in <stage> (<project>)` clause → RED. (TC-6368)
- **LLR-5717.6 — If the target project's stored `entries` value is not a list when an entry is
  committed, then the system shall replace that unreadable value with a list holding only the
  new entry and keep the replaced value in the undo record (LLR-5719.3), so the new entry reads
  back, never raising; a stored list is only ever appended to, never replaced.** *(Amended by
  R-E5-3, E5-G2-1: an over-cap list is refused by LLR-5717.7, no longer replaced.)*
  - Threshold: committing onto stored `7` reads `commit_hostile.not_a_list`; a list within the
    cap holding non-object items keeps them (stored length
    `commit_hostile.non_dict_items_stored_len`) and reads `commit_hostile.non_dict_items`; none
    raises; 2/2.
  - *NC:* append to the stored value as it is → `7` raises `AttributeError`: RED. (TC-6377)
- **LLR-5717.7 — If the target project's stored `entries` list already holds
  `constants.entries_max` items or more, then the system shall refuse the line with
  `messages.entries_full`, leaving Enter with no effect and changing nothing.** *(Amended by
  R-E5-3, E5-G2-1: "or more" — an over-cap list is refused, never replaced.)*
  - Threshold: a 1,000-item stored list and `n: algo` on `s3` → `commit_hostile.at_max_echo`
    (text `messages.entries_full`, `ok` false); the board bytes, entries and undo stack are
    unchanged; a 999-item list accepts the line; a 1,001-item stored list (`many`) and the same
    line → `commit_hostile.over_max_echo` (layer 0 and pilot), and Enter leaves the board
    bytes, the 1,001 stored items and the undo stack unchanged with the strip open; 5/5.
  - *NC:* append the 1,001st item → the whole stored value reads as no entries (LLR-5711.3):
    RED; count only `== entries_max` as full → the 1,001-item list is accepted and replaced by
    the new entry: RED. (TC-6378)
- **LLR-5717.8 — Ubiquitous.** The system shall build the selection it passes to
  `strip.echo_entry` from incG3's `TaskboardApp.stage_sel` (R-E3-3, read with a `None` default)
  when it names an entry, a stage or a task on the open board, else from the selected task
  (`("task", selected_task_id)`), else from the focused project (`("project",
  focused_project_id)`), else `None`, defining no selection attribute of its own.
  - Threshold: `selection.stage_sel_entry_e5` (`stage_sel` wins over a selected task and a
    focused project), `.stage_sel_stage_s2`, `.stage_sel_task_t_sso`, `.foreign_entry_then_task`
    (a `stage_sel` naming project `p-other`, not on the open board, falls through to the
    selected task), `.stale_stage_then_project` (a stale stage id falls through to the focused
    project) and `.nothing` each give the recorded selection and target stage; `TaskboardApp`
    has no `selected_entry_id` or `selected_stage_id` attribute; 7/7.
  - *NC:* read an incG2-defined selection attribute, or let a `stage_sel` naming another
    board's project win → `foreign_entry_then_task` gives no target: RED. (TC-6380)

### 4.9 Commit, outcomes, undo and a failed save (HLR-5719)

- **LLR-5719.1 — Event.** When `enter` (or `ctrl+m`) is pressed in the entry strip, the system
  shall commit the recomputed `EntryPlan` only when the echo is `ok`, in this order — for a
  `task`, build the `Task` first and set the entry's `task_id` to its id; append the entry to
  the target project's entries (LLR-5717.6); then save the board exactly once (for a `task` the
  save inside `Board.add_task(task)`, never a second `board.save()`; for every other kind one
  `board.save()`) — and then close the strip, refresh the view and push exactly one undo record,
  while a not-`ok` echo changes nothing and keeps the strip open and focused.
  - Threshold: `E`, `n: acme pide facturación +laura`, `enter` → one `note` entry in the board
    file on target `s3` at `2026-12-17`, strip closed, view refreshed, undo stack grows by one,
    `Board.save` called once (a counting spy); a `t:` line creates the task and its `task` entry
    with `Board.save` called once and the saved entry's `task_id` equal to the saved task's id;
    a refused line (cue or refusal message) leaves the board bytes, entries and undo stack
    unchanged and the strip open; 5/5.
  - *NC:* call `board.save()` after `Board.add_task` (two saves), append the entry before the
    task id exists (the saved entry holds `task_id` null), close/commit on a refusal, or push two
    undo records for a `t:` commit → RED. (TC-6372)
- **LLR-5719.2 — Event.** When an entry is committed, the system shall pass its exact suffix-less
  outcome to `_outcome(outcome, undo=True)` so the status line shows it with ` · u undo` and no
  toast is posted: roadblock `Logged roadblock «<text>» · <stage> is blocked` (+ ` · no
  owner` when owner is null), note `Noted «<text>» · <stage>`, follow-up `Follow-up on
  «<roadblock text>»` (+ ` · next <Weekday> <Mon D>` when a new next was given), resolved
  `Resolved «<roadblock text>»`, task `Added task «<text>» · <stage>`.
  - Threshold: `outcomes.roadblock_owner`, `outcomes.roadblock_no_owner`, `outcomes.note`,
    `outcomes.followup_next`, `outcomes.followup_no_next`, `outcomes.resolved`,
    `outcomes.task`, and the rendered status lines `outcomes.status_line.roadblock_owner`
    (`… · u undo`) and `outcomes.status_line.task`; no Textual toast for them; 10/10.
  - *NC:* post a toast instead of the status line, or double the ` · u undo` suffix → RED.
    (TC-6373)
- **LLR-5719.3 — Event.** When `u` is pressed with an entry undo record on top of the stack, the
  system shall remove exactly the entry it recorded and restore the project's stored `entries`
  value exactly as it was before the commit — the key deleted when the commit created it, a
  stored `[]` kept, a non-list value the commit replaced put back (LLR-5717.6, R-E5-3) — and
  for a `task` entry the task it created (through
  `Board.delete_task`, whose own save is the single save; one `board.save()` for every other
  kind; clearing `selected_task_id` when it named that task), leave every other entry and task
  unchanged, pop the record, and put the exact undo confirmation on the status line through
  `_outcome(text, undo=False)`: `Undone — the entry left <stage>.`, or for a task
  `Undone — the task and its entry left <stage>.` (`undo.stage_gone` / `undo.task_stage_gone`
  when the entry's stage names no stage of its project); a stale record whose project or entry
  is gone, or whose stored `entries` value is no longer a list, is skipped without writing,
  continuing down the stack.
  - Threshold: after each of a roadblock, note, follow-up, resolved and task commit, one `u`
    removes only that entry (and task); a resolved roadblock is open again and a followed
    roadblock's silence/next reverts; status lines equal `undo.roadblock`, `undo.resolved`,
    `undo.task` with no ` · u undo`; with the entry's stage deleted after the commit the status
    line equals `undo.stage_gone` (`undo.task_stage_gone` for a task); a commit and its undo on a
    project with no entries leave the board bytes equal to the bytes before the commit (no
    `"entries": []`); a commit and its undo on a project whose stored value is `[]`, and on one
    whose stored value is `7`, leave that stored value and the board bytes as before the commit
    (R-E5-3); `Board.save` is called once per undo; a record whose entry was removed by hand,
    and one whose stored value became `7`, are skipped with no write and no raise; 11/11.
  - *NC:* remove the last entry regardless of which commit it was, leave the `t:` task behind,
    keep an empty `"entries": []` after the undo of a commit that created the key, delete a
    stored `[]`, or keep the replacement of a stored `7` → RED. (TC-6374)
- **LLR-5719.4 — If the board save fails (`OSError`, `PermissionError` included) when an entry is
  committed, then the system shall restore the board in memory to its state before Enter (the
  project's stored `entries` value, or its absence, and the task list as they were), leave the
  undo stack as it was before Enter, keep the strip open and focused, show the warning notice
  `Could not save the board: <reason>` (`messages.save_failure_prefix`) with severity warning and
  markup off, and never raise out of the handler; the birth line `Board.add_task` appended to
  the board's history file before the failed save stays, as the shipped add strip's rollback
  leaves it (`app.py:5672-5684`).**
  - Threshold: with `Board.save`/`save_atomic` monkeypatched to raise `PermissionError`, a note
    commit and a `t:` commit each leave the board's in-memory entries/tasks and the undo stack
    identical to before Enter, the strip open and focused, one warning notice starting
    `Could not save the board: `, and the board file unchanged; after the failed `t:` commit the
    history file holds exactly one birth line for the task id; 3/3.
  - *NC:* leave the appended entry/task in memory or push the undo record before the save → RED.
    (TC-6375)
- **LLR-5719.5 — If the board save fails (`OSError`, `PermissionError` included) when `u` undoes
  an entry record, then the system shall restore the board in memory to its state before `u`
  (the entry and any task back at their original positions), re-push the undo record so the
  stack is as it was before `u`, show the warning notice `Could not save the board: <reason>`
  with severity warning and markup off, and never raise out of the handler.**
  - Threshold: with the save monkeypatched to raise `PermissionError`, `u` after a note commit
    and after a `t:` commit leaves the entry/task in memory and in the strip's record set, the
    undo stack still holding the record, one warning notice, and a second `u` after the save
    is fixed removes it; 2/2.
  - *NC:* pop the record before saving without re-pushing, or leave the task removed → RED.
    (TC-6376)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing the
real keys; `tests/conftest.py` points `Path.home()` at a temporary folder. The frozen clock is
Thursday 2026-12-17 (`examples.json today`), replacing `date`/`datetime` in `taskboard.app`,
`taskboard.entries`, `taskboard.strip` and `taskboard.models` as the suite freezes dates.
Stage/entry/task selections for landings are set through incG3's one selection seam
`app.stage_sel` (R-E3-3; the tests set it directly until incG3 lands) since incG2 draws no
log; every other AT drives keys (`E`, `esc`, `enter`, `ctrl+m`, `u`).

- **AT-5711** — stored entries and the one reader. Write a board with one project and the fixture
  entries (no entries on another project) and load it; add one roadblock through `E`, `b: el
  proveedor no entrega los certificados @maria next mon +jlo`, `enter` (with `s3` selected) →
  the project's board-file `entries` list gains one object with the ten `constants.entry_keys`
  in order equal to `stored.roadblock` except its generated `id`; the no-entry project gains no
  `entries` key; load hostile board files (`entries` as 7, a non-dict list, bad kind, bad `at`,
  missing id, duplicate id, >1,000 items, hostile fields) → the app opens with no traceback and
  `entries.project_entries` returns the `hostile_read` rows. Covers HLR-5711, LLR-5711.1–.4.
- **AT-5712** — open roadblocks and blocked stages. Open the fixture project's board (stages
  from incG1): `entries.open_roadblocks(project, TODAY)` returns `e4` then `e6` equal to
  `open_roadblocks.e4`/`.e6`; `stage_blocked` returns `false,false,true,false,false,false` for
  `s1,s2,s3,s4,sx,None` (`stage_blocked`); the `silent_by_today` and
  `silent_after_due_followed` cases match; `opened`/`last_note`/`next` are strings
  (`open_roadblocks_types`); with stage `s3` deleted `stage_blocked(project, "s3", TODAY)` is
  false (`ghost.stage_blocked_s3`); then `E`, `r:` on `e6` removes it from open roadblocks and
  leaves `s3` blocked by `e4`. Covers HLR-5712, LLR-5712.1–.3.
- **AT-5713** — the entry strip on `E`. `KEYMAP` has the `E` row and the primary bar shows
  `E Entry`; on the gantt and kanban `E` opens one `WhenStrip` kind `entry`, focused, empty,
  with placeholder `examples.json placeholder`; with `s3` selected the empty echo shows
  `messages.cue`, and with no target on the two-project board `echo.empty_no_target`; the hint
  equals `hint.plain_194` at 196, `hint.plain_118` at 118 and `hint.plain_80` at 80, and a long
  roadblock echo equals `echo_cut.cut_194`/`echo_cut.cut_80`; typing `b: @maria next fri` still
  shows the cue; typing a paste of `n: hola\x07\r\nmundo` and a 250-character line cleans to
  `clean.crlf`-style/200 chars; `esc` closes unchanged without focus-exit; `enter` and `ctrl+m`
  submit through `Input.Submitted`; `tab`/`shift+tab` keep focus; `E` while a modal/home/capture/
  AddedList/another strip is open opens no strip. Covers HLR-5713, LLR-5713.1–.6.
- **AT-5714** — the grammar. With `s3` selected type and check the echo for `b: api caída @maria
  next fri +jlo`, `bloqueo: api caída`, `nota: acme pide facturación`, `tarea: revisar contrato`,
  `resuelto: servidor de QA reinstalado`, `resolve: …`, `B: mayúscula`, `x: no es tipo`,
  `el proveedor no entrega la API`, `t: probar pagos en sandbox fri +jlopez`, `t: llamar jan
  11`, `t: mañana`, `t: llamar 9999-12-31`, `b: con next no fecha @maria`, `n: texto next` → the
  echo/plan fields equal the `parse` rows (kind, text, owner, stakeholders, next, due); `b:`
  alone and `b: @maria next fri` show the cue and Enter does nothing; `r:` with `e6` selected
  shows `echo.resolve_blank_stays_blocked` and commits empty text. Covers HLR-5714,
  LLR-5714.1–.4.
- **AT-5715** — owner, stakeholders, «no owner», default follow-up. On `s3`: `b: el
  proveedor no entrega los certificados @maria next mon +jlo` echoes
  `echo.roadblock_owner_mail`; `b: ambiente de QA caído` echoes
  `echo.roadblock_no_owner_default`, commits with `owner` null and the outcome
  `outcomes.roadblock_no_owner`; with a board whose calendar drops Monday 2026-12-21 the echo
  is `echo.roadblock_default_with_holiday` (`default_follow` rows); `@nadie`, `@ma`, `@maria
  @luis`, `+nadie`, `+ma` and 21 stakeholders show the exact `messages` refusals and commit
  nothing; duplicate `+laura` stores one. Covers HLR-5715, LLR-5715.1–.3.
- **AT-5716** — follow-up and resolve on a selected roadblock. Select `e4` (`stage_sel` =
  `("entry", "p-portal", "e4")`):
  `n: llamada al proveedor next fri` echoes `echo.followup_next`, commits a `followup` entry
  equal to `plans.followup` (generated id), and `open_roadblocks` now gives `e4` next
  `2026-12-18` `silent_days` null; `n: sin fecha` echoes `echo.followup_no_next` and keeps the
  previous next; on `e6` `n: revisado con luis next mon` echoes `echo.followup_followed` (no
  clears clause); `r: servidor de QA reinstalado` echoes `echo.resolve_stays_blocked` and
  commits a `resolved` entry (`plans.resolved`), leaving `e6` out of `open_roadblocks` and `s3`
  blocked by `e4`; a lone-roadblock board gives `echo.resolve_back_on_track`; `r: listo` on
  `s3` selected (no roadblock), on `e3`, on `e5` and with no selection on a one-project board
  echoes `messages.resolve_needs_roadblock` and writes nothing; delete stage `s3` in the
  project form (incG1), select `e6`: `n: revisado con luis next mon` echoes
  `ghost.followup_echo` and commits a follow-up on stage `s3`, `r: listo` echoes
  `ghost.resolve_echo` and resolves it, `b: otro bloqueo` echoes `ghost.roadblock_refused`.
  Covers HLR-5716, LLR-5716.1–.4.
- **AT-5717** — landing and the task entry. With `t-sso` selected, `stage_sel` on `e5` or
  `s2`, focused `p-portal`, and no selection on the one-project board the target stage equals
  `targets.*`; the `selection.*` cases (a `stage_sel` naming another board's project or a
  stale stage falls through to the selected task / focused project) give their recorded
  targets; on a multi-project board with no selection, an unknown stage id, a selected task with
  no stage or a ghost stage id, `E`, `n: algo`, `enter` shows `echo.no_target` and writes
  nothing; `nota: acme pide facturación +laura` on `s3` lands `stage s3`, `at 2026-12-17` with a
  unique id; `t: probar pagos en sandbox fri +jlopez` echoes `echo.task_with_due` and creates
  the task equal to `plans.task_fields` (its `stage` field `s3`) plus its `task` entry
  (`stored.task` shape, `task_id == task.id`), and after reloading the board
  `models.task_stage(project, task)` reads `plans.task_stage.after_reload`;
  `t: revisar contrato` echoes `echo.task_no_due`; note/roadblock/task echoes equal `echo.*`;
  committing onto a project whose stored `entries` is `7`, a 1,001-item list or a list holding
  non-object items reads `commit_hostile.*`, and onto a 1,000-item list shows
  `messages.entries_full` and writes nothing. Covers HLR-5717, LLR-5717.1–.8.
- **AT-5719** — commit, status line, undo and save failure. Commit a note, a roadblock (owner
  and no owner), a follow-up with/without next, a resolution and a task: each outcome and
  rendered status line equals `outcomes.*`, no toast is created, and each commit adds one undo
  record and one `Board.save`; `u` after each removes exactly that entry (and task), restores
  roadblock state, and shows `undo.roadblock`/`undo.resolved`/`undo.task` with no suffix
  (`undo.stage_gone` once the entry's stage is deleted); a commit and undo on an entry-less
  project restore its bytes; a stale record is skipped;
  with `Board.save`/`save_atomic` raising `PermissionError`, a commit leaves memory and stack
  unchanged, the strip open/focused and the notice `Could not save the board: <reason>`; after
  a commit, a failing save on `u` leaves the entry/task in memory, the record re-pushed and the
  same notice; a second `u` after the save is fixed removes it. Covers HLR-5719,
  LLR-5719.1–.5.

## 6. Slice of functions to change (verified at file:line on `b4c8f4b` / this snapshot)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | entries.py (NEW) | constants + `Entry`, `Roadblock` (I-G2-1) | new module: `ENTRIES_MAX` 1000, `ENTRY_FIELD_MAX` 200, `STAKEHOLDERS_MAX` 20, `ENTRY_KEYS`, `ENTRY_KINDS`, `MESSAGES` (or in strip/app re-exported), dataclasses matching I-G2-1 (`Roadblock` carries `entry: Entry` per R-E1-3) | LLR-5711.2, LLR-5712.1, LLR-5717.3 |
| 2 | entries.py | `project_entries(project)` (new) | the only reader: total on any stored value, stored order, coercion/caps (`hostile_read`) | LLR-5711.1–.4 |
| 3 | entries.py | `open_roadblocks(project, today)` (new) | open roadblocks in stored order, each carrying `entry` (the roadblock `Entry`) plus derived `last_note`/`next`/`silent_days`, dates as ISO strings (`open_roadblocks`, `silent_by_today`, `open_roadblocks_types`) | LLR-5712.1, LLR-5712.2 |
| 4 | entries.py | `stage_blocked(project, stage_id, today)` (new) | true iff an open roadblock has that stage and the stage is one of `models.project_stages(project)`; None/unknown/deleted false; total | LLR-5712.3 |
| 5 | entries.py | `day_label(d)`, `mon_d(d)` (new) | fixed English weekday table + `views.GRID_MONTHS`, no `strftime` | LLR-5715.3, LLR-5717.5 |
| 6 | entries.py | `parse_entry(text, people, today)` (new) | kind prefix/Spanish/default note; `@owner` unique folded prefix + one-owner limit; `+stakeholders` lookup/dedupe/cap; `next <day>` 2-then-1; task trailing date; text join + first-char upper; exact refusals | LLR-5714.1–.4, LLR-5715.1, LLR-5715.2 |
| 7 | entries.py | `current_stage(project, today)`, `entry_target(board, selection, today)` (new) | current-stage rule and target resolution order (`targets`, `current_stage`); a task's stage through `models.task_stage(project, task)`; a selected entry on a deleted stage targets its project with no stage (`ghost.target_e6`) | LLR-5716.4, LLR-5717.1, LLR-5717.2 |
| 8 | strip.py | `ENTRY_PLACEHOLDER`, `ENTRY_CUE`, `EntryPlan` dataclass, `echo_entry(board, selection, text, today) -> Echo` (new, near `AddPlan` `strip.py:69` / `echo_add` `:288`) | pure echo/plan for all five kinds, the pinned refusal precedence (target → cue → parse error → kind → full log), follow-up/resolved plans on the roadblock's own stage, the full-log refusal, default follow-up via `dates.add_workdays(today, 2, models.project_calendar(board, project_id))`, exact echoes/outcomes inputs; no board/file write | HLR-5714, HLR-5715, HLR-5716, HLR-5717, LLR-5713.3, LLR-5716.4, LLR-5717.7 |
| 9 | strip.py | `WhenStrip.__init__` (`459–475`) | accept `kind="entry"`: placeholder `ENTRY_PLACEHOLDER`, three rows (height 3), `hint_line`, call `app._on_entry_changed` on mount/resize | LLR-5713.2, LLR-5713.3 |
| 10 | strip.py | `WhenStrip.add_hint` / entry hint hook (`485–489`), `on_mount` (`498–512`), `on_resize` (`563–579`), `on_input_changed` (`582–586`), `on_input_submitted` (`588–593`), `action_submit` (`609–613`), `action_close` (`595–599`) | route kind `entry` to its hint (`keymap.key_line(hint.pairs)`), echo callback, submit and close; keep one strip, shared `clean_line`/`STRIP_MAX_CHARS` | LLR-5713.2–.6 |
| 11 | strip.py | `_paint_echo` (`533–543`) | entry echo uses the same markup-inert `Text` + `_cut` to content width (`echo_cut`) | LLR-5713.3 |
| 12 | app.py | `TaskboardApp.action_entry_strip` (new, beside `action_add_task` `5625`) | open one `strip.WhenStrip(self, None, echo=..., kind="entry")` guarded like `action_due`/`action_add_task`; mount after `#viewport`; no modal | LLR-5713.2 |
| 13 | app.py | `TaskboardApp._entry_selection` (new) | build the pure selection tuple: incG3's `stage_sel` (read with `getattr(self, "stage_sel", None)`, R-E3-3) when it names an entry/stage/task on the open board, else the selected task, else `focused_project_id`, else None; no selection attribute is added to `__init__`/`switch_board` | LLR-5717.1, LLR-5717.8 |
| 14 | app.py | `TaskboardApp._on_entry_changed` (new; dispatch from `_on_when_changed` `4425–4431`) | recompute `strip.echo_entry(self.board, self._entry_selection(), text, date.today())`, `widget.paint_echo(echo)`, write nothing | LLR-5713.3, HLR-5714, HLR-5715 |
| 15 | app.py | `TaskboardApp._commit_entry` (new; dispatch from `_on_when_submitted` `4433–4454` / `action_submit`) | recompute echo; on `ok` false keep strip open/focused; on `ok` snapshot the stored `entries` value and the task list, for `task` build `Task(..., stage=plan.stage)` first and set the entry's `task_id`, append the entry to project `extra["entries"]` (a non-list value replaced by `[entry]` and kept in the undo record; a list at or over the cap refused by the echo, R-E5-3), then save once (`Board.add_task(task)`'s own save for a task, else `board.save()`), push one undo record, close strip via `_close_when_strip` (`4459`), refresh view, `_outcome(outcome, undo=True)` (`4528`); rollback on `OSError`/`PermissionError` per R-E5-1 (as the add strip, `5672–5684`) | LLR-5717.3, LLR-5717.4, LLR-5717.6, LLR-5719.1, LLR-5719.2, LLR-5719.4 |
| 16 | app.py | `TaskboardApp.action_undo` (`4789–4958`) | new entry-record branch (`"entry"`) before the task fall-through: remove the recorded entry (deleting an emptied `entries` key) and for a task remove it through `Board.delete_task` (its save is the one save; else `board.save()`), restore positions on failure, re-push record, `_outcome(undo text, undo=False)` with the stage-gone fallback, skip a stale record (gone entry/project or non-list stored value) without write | LLR-5719.3, LLR-5719.5 |
| 17 | keymap.py | `KEYMAP` (after `add_task` row `78`; batch 5's merge moves `#`/`%`) | add `Key("E", "E", "entry_strip", "Entry", primary=True, group="task")`; no other key row changes | LLR-5713.1 |

**Count:** 17 slice units in 4 source files (`entries.py` NEW, `strip.py`, `app.py`,
`keymap.py`; R-E1-1 grants `keymap.py` with the `E` row, and `people.py` left the slice for
incG1).

`entries.py` reads `models.project_stages`, `models.task_stage(project, task)` (I-G1-1 as
amended by R-E1-3, landed by incG1),
`models.project_calendar`/`board_calendar`, `models.parse_iso`, `models.strip_controls`,
`models._new_id`; it does not change `models.py`. `strip.py` reuses `WhenStripInput`,
`clean_line`, `STRIP_MAX_CHARS`, `Echo`, `_cut`; no second strip widget and no second cleaning
rule. `app.py` reuses `_when_strip`, `_close_when_strip`, `_outcome`/`say_outcome`, the undo
stack, `_label_board`/`check_action` seat guard (`2906–2945`, already blocks seat actions and
focus traversal while `_when_strip` is set), and the `people` directory (reading a person's
email through `people.Person.email` as incG1 pins it). `keymap.py` gains only the `E` row.
`people.py`, `views.py`, `modals.py`, `models.py`, `report*.py`, `team_sync.py` are unchanged;
the markup census must pass with the entry echo built as markup-inert `Text` and no new
exemption.

## 7. Counts

8 HLR (HLR-5711..5717 and 5719), 37 LLR (LLR-5711.n..5717.n and 5719.n; LLR-5716.4 and
LLR-5717.6..5717.8 added by the E3 corrections), 8 AT (AT-5711..5717 and 5719), 37 TC
(TC-6341..6368 and 6372..6380); 45 requirements total. E5 amended LLR-5714.1 and HLR-5714
(R-E5-4) and LLR-5717.6, LLR-5717.7 and LLR-5719.3 (R-E5-3); no requirement added;
4 source files (`entries.py` NEW, `strip.py`, `app.py`, `keymap.py`; R-E1-1), 17 slice units.

## 8. Windows key delivery (Textual 8.2.8, venv source)

Interpreter/source checked at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual` (version 8.2.8).
Windows Terminal's console input is read by `drivers/win32.py`'s `EventMonitor`:
`ReadConsoleInputW` on `STD_INPUT_HANDLE` with console mode `ENABLE_VIRTUAL_TERMINAL_INPUT`
(`win32.py:31,179`), each `bKeyDown` record's `uChar.UnicodeChar` collected and fed to
`XTermParser.feed` (`win32.py:257–292`).

| key | reaches the app on Windows Terminal? | evidence (Textual 8.2.8 source) | fallback key |
|---|---|---|---|
| `E` (main screen, entry strip) | yes, as the uppercase character `E` (`uChar.UnicodeChar` of Shift+E); Textual yields `Key("E", "E")` and `KEYMAP`'s `E` row matches | `win32.py:265–292` collects `UnicodeChar` (Shift+E gives `E`); `_xterm_parser.py:411–466` (`_sequence_to_key_events`) names an alnum single character as itself (`"E"`), `events.Key("E", "E")`; `keys.py:341–356` (`_character_to_key`) keeps `E`, `keys.py:312–330` `key_to_character("E") == "E"`; `events.py:305–311` `is_printable`; binding matching is exact on `event.key` | `Y` (unused letter in `KEYMAP` on the merged tree; add it as an alias only if the manual checklist ever finds `E` undelivered — the source says it is not) |
| `:` `@` `+` inside the entry strip | yes, as printable characters from the active keyboard layout (`UnicodeChar`; e.g. latam Shift+2/AltGr+Q/`+` or whatever Windows maps) | `win32.py:265–292` feeds `uChar.UnicodeChar`; `_xterm_parser.py:454–466` yields `events.Key(name, character)`; `widgets/_input.py:743–754` (`_on_key`) stops the event and inserts `event.character`; `widgets/_input.py:498–510` (`check_consume_key`) tells `screen.py:426–435` to drop app bindings the Input consumes; our `WhenStripInput._on_key` cleans then inserts | none needed; the layout's own character is delivered; a paste of the same characters follows the same `clean_line` rule |
| `esc` in the entry strip | yes, key name `escape`; Windows double-ESC (`\x1b\x1b`) is also mapped to `escape` | same as batch 6 (`win32.py` feeds U+001B; `_ansi_sequences.py:50–53`; `keys.py:249–252` aliases `escape`/`ctrl+left_square_brace`); Input does not consume it (`check_consume_key` is printable-only) | `ctrl+[` (same U+001B) |
| `enter` in the entry strip | yes, `enter` (CR) and the `ctrl+m` alias, through `Input.Submitted` | Windows Enter delivers `\r` (U+000D); `_ansi_sequences.py:22`; `widgets/_input.py:1106–1114` posts `Input.Submitted`; `keys.py:249–252` aliases `enter`/`ctrl+m`; keypad Enter also gives `\r` | `ctrl+m` (same CR) |
| `tab` / `shift+tab` in the entry strip | yes, but must act as strip traversal guards, not focus moves; `check_action` blocks `focus_next`/`focus_previous` while `_when_strip` is mounted (as batch 6 LLR-5659.5) | `widgets/_input.py` does not consume `tab` (not printable); `app.check_action` (`app.py:2906–2921`) returns False for `focus_next`/`focus_previous`/`tab`/`shift+tab` while `_when_strip` is set | none; the form key `⇥` is not bound in incG2 |
| paste (`ctrl+v` / bracketed paste) in the entry strip | yes; bracketed paste is enabled by the Windows driver; both paths go through `WhenStripInput`'s `clean_line` | `drivers/windows_driver.py:78–84,101` enables `\x1b[?2004h`; `_xterm_parser.py` turns bracketed paste into `events.Paste`; `strip.py:389–402` (`_on_paste`/`action_paste`) plus `WhenStripInput._on_key` clean both | `shift+insert` where the terminal maps it to paste; same cleaning rule |
| `u` (undo, main screen) | yes, lowercase `u` key name; unchanged from the shipped undo key seat (not new in incG2) | `keymap.py` `Key("u", …)`; `_xterm_parser.py` single-char `u`; main screen `action_undo` | `alt+u` in the capture view only (unchanged; not the entry-log undo) |

`E` is free in `KEYMAP` on the snapshot and on batch 5's merged tree (batch 5 gives `#` to the
lens and `%` to `marks_manager`; neither uses `E`; lowercase `e` remains Edit). Linux (kitty →
herdr, latam keyboard) delivers the same Textual key names (`E` as the character `E`, `escape`,
`enter`, `ctrl+m`, printable characters); on a latam layout `@` and `+` are produced by the
layout and arrive as Unicode characters.

## 9. Amended or superseded canon requirements

`REQUIREMENTS.md` rows touched by this increment (statement or observable channel changes):

| canon row | change | reason |
|---|---|---|
| HLR-5651 / LLR-5651.2 | the key seat gains the `E` row (`entry_strip`); `d`, `w`, `W`, `delete` rows unchanged | new key; LLR-5713.1 |
| HLR-5652 / LLR-5652.1 | the one strip surface now has three kinds (`due`, `add`, `entry`); still one strip at a time, docked above the status line/key bar, never a modal; `E` opens the `entry` kind | commission incG2; I-G2-2; LLR-5713.2 |
| HLR-5657 / LLR-5657.1–.5 | the shared `clean_line`/`STRIP_MAX_CHARS` rule now also governs the entry kind; the non-ASCII refusal (LLR-5657.4) stays scoped to the date-word strip, while the entry kind keeps printable Unicode literally (as the add strip does, LLR-5668.5) | one cleaning rule, per-kind date vs text; LLR-5713.5 |
| HLR-5659 / LLR-5659.1–.5 | the Windows key-delivery and focus-guard clauses (escape/enter/ctrl+m/focus traversal/printable keys) now also cover the entry strip kind; `E` itself is recorded in §8 and LLR-5713.6 | new strip kind shares the same input/driver path; LLR-5713.4–.6 |
| HLR-5661 / LLR-5661.1 | the add strip's `a` remains unchanged; while any strip (including the entry strip) is mounted `a` opens no strip (the existing one-strip guard) | one strip at a time; LLR-5713.2 |
| LLR-4301.2 | a task added through the entry strip's `t:` line now also sets its `created` to a stamp (through `Board.add_task`) | new task-creation path; LLR-5717.4 |
| HLR-5672 / LLR-5672.5 | `_outcome(text, undo=True)` routes the entry commit outcomes to the one status line with ` · u undo`; no toast for them | I-G2-2 and I-S3-1; LLR-5719.2 |
| HLR-5678 / LLR-5678.1 | the list of successful `u` undo confirmations gains the entry-log record's confirmation (`Undone — the entry left <stage>.` / `Undone — the task and its entry left <stage>.`), through `say_outcome(..., undo=False)` | new undo branch; LLR-5719.3 |
| LLR-5674.1 / LLR-5674.2 / LLR-5674.4 | unchanged: entry refusals are painted in place on the strip (not notices); the R-E5-1 save warnings stay warning `notify`; no moved outcome stays a toast | conforms to the existing notice rule; LLR-5719.4–.5 |
| HLR-5675 / HLR-5676 / LLR-401.1 | unchanged: the entry echo/hint reuse the markup-inert `Text` + `…` cut; the markup census gains the entry echo sink with no new exemption | new markup sink; LLR-5713.3 |

Tests to add/re-baseline: new `tests/test_entries.py` (layer 0: reader/hostile, open roadblocks,
silent days, stage_blocked, grammar, echo/plans, target selection) and
`tests/test_entries_app.py` (ATs through the pilot, save-failure arms with
`Board.save`/`save_atomic` monkeypatched); `tests/test_people_directory.py` /
`tests/test_people_view.py` are incG1's and stay untouched; key-bar snapshots that pin the
primary layer gain `E Entry` (and are regenerated from the merged batch 5/6 tree, as incS3's
note requires), including `tests/test_status_line.py`'s `app_bindings()` snapshot
(`examples.json bindings`, `test_status_line.py:1319-1327`) and its key-bar primary/more
snapshots (`:182-183`, `:1323-1324`); the README key table row for `E` is mandatory (the
key-seat law's README test, `tests/test_keymap.py:405-431`, fails without it) and is added in
the implementation pass (E3-G2-20).

## Questions for the conductor

None.
