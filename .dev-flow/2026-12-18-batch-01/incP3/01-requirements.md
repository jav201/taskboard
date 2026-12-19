# Requirements — taskboard — incP3, keep (batch 2026-12-18-batch-01)

Commission: `.dev-flow/2026-12-18-batch-01/COMMISSION.md` (P2, US-P2-2..3, split at E3 by
R-E3-B8-1); pinned interfaces: `interfaces.md` (as amended at E1 and E3: I-P1-6, IP-7); owner
answers R-OWN-8-2 and R-OWN-8-3 (`00-e1-rulings.md`); conductor rulings `00-e3-rulings.md`
(R-E3-B8-1, -2); the approved shot `prototypes/plan/shots/v_plan_a/kept`. Base: `5b329ce` +
`c9fe665` (E0), branch `feat/ux-a-batch8-plan`.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - **Origin.** P3 was cut out of P2 at E3 (R-E3-B8-1). HLR-5848..5851 with their LLR, AT and
>   TC rows moved here from `incP2/01-requirements.md` with their ids (E3 corrections applied).
>   The E3 additions take HLR-5860, AT-5860 and TC-6900 onward; new LLRs of a moved HLR take
>   the next free number under it.
> - Ids: US-5809..5810 (P3's parts), HLR-5848..5851 and HLR-5860, LLR-5848.1..5860.8, AT-5848..
>   5851 and AT-5860, TC-6847..6863, TC-6866 and TC-6900..6911.
> - Every computed value is read from `incP3/examples/examples.json`, produced by
>   `incP3/examples/compute_examples.py`. That script imports incP2's script, so the engine
>   (P1's `taskboard.plan` when it exists, else P1's own mirror), P1's round fixture and P2's
>   scenarios are the same objects; a key written `P2:<key>` is read from
>   `incP2/examples/examples.json`. Each threshold names its key; none is typed by hand.
> - TODAY is `P2:fixture.today` (Friday 2026-12-18). A value in parentheses after a key is its
>   value in the E3 run of 2026-12-18 (P1's mirror), for reading only: the key wins.
> - Record ids are fresh (`models._new_id`), so the examples hold the records' shape, never an
>   id; the tests read the ids off the board.

## 1. Scope

**In:**
- `ctrl+s` on the Plan (P2's binding; the hook `PlanView.action_keep` is P3's): P1's
  `plan_records(schedule, project_id, board.phases[0])` stages and tasks added to the board
  with one write and one undo entry; the outcome line; the gantt focused on the project; the
  board changed on disk meanwhile (HLR-2409: the last save wins).
- R-OWN-8-2: with a deadline, the project's due date becomes the deadline only when the project
  has none; when it has one it is left as it is and the outcome line says so; the undo restores
  the empty due date.
- The refusals: problems in the text (a 33rd stage line among them), no stage, the project gone,
  archived or staged meanwhile, a failed write.
- `u` after a keep removes exactly what the keep added, with the undo's edges (a stale entry, a
  lens, a deleted project).
- R-OWN-8-3: `q` and `ctrl+q` ask before quitting while a Plan draft waits.
- New project moves to `Q`: the seat's `Q` row, the `?` help, every in-app string that says
  `p` adds a project (`modals.py`; the two `views.py` hints are P2's LLR-5840.7), and the
  README rows in PR #12's `## Keys` table (R-E3-B8-2).

**Not in:**
- The Plan view itself: the frame, the live reading, the alt keys, the draft held on every
  change, the `p` row (P2, `incP2/`).
- The engine (P1): the grammar, the ladder, the schedule, `plan_records`, `Stage.solo`.
- The tray, the toast and the counter (P0). The quit question is a modal: P0's toast lands on
  its last row (R-E3-B8-4).
- Drawing `!` for a solo stage on the stage gantt after a keep (the kept shot shows none).
- The project's start date: a keep writes none (only the due date, R-OWN-8-2).
- Any change to `views.py`, `ribbon.py`, `models.py`, `dates.py`, `plan.py`, `tray.py`, or to
  another board's file.

**Definitions.**
- *The Plan*, *the planned project*, *the reading*, *the draft*, *the Plan's status line*: as in
  `incP2/01-requirements.md` § Definitions. *The board* is the open board as the app holds it;
  behind a lens, the real open board (`_real_board()`).
- *Records*: the `(list[dict], list[Task])` P1's `plan_records(schedule, project_id, phase)`
  returns (I-P1-6): stage dicts in the stored shape (`id`, `name`, `start`, `end`, `state`,
  `closed`, then `"solo": true` only for a solo stage), tasks with `created` None.
- *The deadline*: P1's `PlanText.deadline` (a `date`), written as ISO.
- *Has a due date*: the project's `due_date` is a string with a non-blank character, whether it
  reads as a date or not. `None` and a blank string are *no due date*.
- *Kept text*: the `kept` key of a draft entry (`plan_drafts[(board path, project id)]`, P2's
  LLR-5847.3): the text of the project's last accepted keep in the session, removed when `u`
  undoes that keep.
- *Waiting draft* (E3-P2-2, as the conductor defined it): a draft whose text, outer whitespace
  ignored, is not empty and differs from its *settled text* — its kept text, or, when it has
  none, the empty text the Plan first opened with. The text of a Plan on the screen stack
  counts as its project's draft as the field holds it at that moment. So a draft waits only
  when it holds typing that no keep holds (`waiting`).
- *The quit question*: the shipped `ConfirmModal` with `copy.quit_one` or `copy.quit_many`,
  the confirm button `copy.quit_confirm`, and its key line (`quit.keys`).
- *The outcome seat*: `TaskboardApp._outcome(text, undo, title)` (the main screen's status line;
  ` · u undo` appended when `undo`).
- *Notices*: every refusal of this file is an app notice with title `Plan` (unless another is
  named), severity `warning`, markup off; the texts are `copy` with `<placeholders>`.

## 2. Source user stories

- **US-5809 (US-P2-2) — Keep.** `ctrl+s` creates the stages and their tasks with one undo.
  `esc` closes the Plan, and the draft waits for the rest of the session. (P3: the keep, the
  undo, and the quit question that protects the waiting draft, R-OWN-8-3.)
- **US-5810 (US-P2-3) — The keys move.** `p` is Plan, and New project moves to `Q` (the owner:
  «p para Plan, nuevo proyecto en Q»). (P3: `Q` and the strings; P2 moves `p`.)

## 3. High-level requirements

### HLR-5848 — `ctrl+s` keeps the plan
- **Traceability:** US-5809 · shot `kept` · interfaces.md `plan_records` (I-P1-6) · HLR-2409 ·
  LLR-4301.3 · R-OWN-8-2 · R-E3-B8-1 · E3-P2-1 · E3-P2-11.
- **Statement:** When `ctrl+s` is pressed on a plan with stages and no problem, the system
  shall add P1's `plan_records` stages to the planned project and their tasks to the board,
  set the project's due date to the deadline when it has none, write the board file once, put
  the outcome on the status line, close the Plan and show the gantt focused on the project.
- **Validation:** `test` — the pilot; the board file's bytes; a write spy; the status line.
- **Numeric pass threshold:** all LLR-5848.n thresholds.
- **Acceptance test(s):** AT-5848.
- **Negative control:** add the tasks through `Board.add_task` one by one: the board file is
  written `1 + <T>` times → TC-6849 RED.

### HLR-5849 — `ctrl+s` refuses
- **Traceability:** US-5809 · brief "ctrl+s with problems" · R-E5-1 · E3-P2-7 · E3-P2-14.
- **Statement:** If `ctrl+s` is pressed on a text with a problem line or with no stage line,
  or when the planned project is gone, archived or staged, or when the board file cannot be
  written, then the system shall keep nothing, say why with the exact notice, and leave the
  Plan open with its text.
- **Validation:** `test` — the pilot; the board file's bytes; `Board.save_atomic` patched to
  raise `PermissionError`; the project changed behind the open Plan.
- **Numeric pass threshold:** all LLR-5849.n thresholds.
- **Acceptance test(s):** AT-5849.
- **Negative control:** keep the steps that read and skip the problem lines: the board gains
  stages → TC-6853 RED.

### HLR-5850 — one undo
- **Traceability:** US-5809 · shot `kept` (`u undo`) · the undo stack (`action_undo`) ·
  R-OWN-8-2 · E3-P2-1 · E3-P2-15.
- **Statement:** When `u` is pressed after a keep, the system shall remove exactly the stages
  and tasks that keep added and give back the due date it set, with one write and one outcome.
- **Validation:** `test` — the pilot: keep, other edits, `u`; the board file's bytes.
- **Numeric pass threshold:** all LLR-5850.n thresholds.
- **Acceptance test(s):** AT-5850.
- **Negative control:** restore the project's stages to `[]` and drop every task created since
  the keep: a task added after the keep is lost → TC-6858 RED.

### HLR-5851 — `Q` is New project
- **Traceability:** US-5810 · PLAN-A §6 (answered 2026-12-17) · HLR-1603 · LLR-5607.3 ·
  R-E3-B8-2 · E3-P2-3 · E3-P2-4 · E3-P2-19.
- **Statement:** The system shall open the shipped new-project form on `Q` instead of `p`,
  with the seat, the `?` help, every in-app string and the README naming `Q` New proj.
- **Validation:** `test` — the pilot; `keymap.KEYMAP`; the painted `HelpModal`; the README
  table; a scan of `taskboard/`.
- **Numeric pass threshold:** all LLR-5851.n thresholds.
- **Acceptance test(s):** AT-5851.
- **Negative control:** keep `p` → `add_project` and add `Q` as a second key for it: `p` opens
  the form → TC-6860 RED.

### HLR-5860 — quit asks while a Plan draft waits
- **Traceability:** US-5809 · R-OWN-8-3 · Q-P2-2 · E3-P2-2 · LLR-4407.46/47 (the capture view's
  quit guard, unchanged).
- **Statement:** When `q` or `ctrl+q` is pressed while at least one Plan draft waits, the system
  shall ask the quit question naming the waiting drafts' projects and quit only on `y`, and
  quit as today when no draft waits.
- **Validation:** `test` — the pilot: drafts typed, kept, undone, on two boards; `q`, `ctrl+q`,
  Caps Lock's `Q`/`q`; `exit` spied.
- **Numeric pass threshold:** all LLR-5860.n thresholds.
- **Acceptance test(s):** AT-5860.
- **Negative control:** ask whenever a draft entry exists: a quit right after an accepted keep
  asks → TC-6904 RED.

## 4. Low-level requirements

### 4.1 Keep (HLR-5848)

- **LLR-5848.1 — Event.** When `ctrl+s` is pressed and the reading holds at least one step and
  no problem, the system shall append the stage dicts of `plan_records(schedule, project_id,
  board.phases[0])` to the planned project's stages as they are, and its tasks to the board's
  tasks (items (b), (m) of `incP1/e3-corrections.md`).
  - Threshold: `P2:scenarios.deadline.text` → the project's stages equal
    `keep.deadline.stages` in order (ids masked; keys `keep.deadline.stage_keys`, 8 lowercase
    hex each) and 2 new tasks `keep.deadline.tasks` (stage = the id of stage index 1, phase
    `phase.first`, dates of that stage); the three existing tasks unchanged; 3/3.
  - *NC:* convert the dicts to `models.Stage` before appending: `solo` is dropped on save: RED.
    (TC-6847)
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
  status line through the outcome seat with the undo suffix, followed by `copy.due_set` when
  the keep set the due date, or `copy.due_kept` when the project already had one (`<due>` its
  `<Mon D>`, else its stored text through `views._plain_line` cut to 12 cells).
  - Threshold: `keep.deadline.outcome` + ` · u undo`; `keep.default.outcome` (Operación, no
    deadline, no suffix); a project with due `keep.due.has_one.stored` →
    `keep.due.has_one.suffix`; with `keep.due.unreadable.stored` →
    `keep.due.unreadable.suffix`; 4/4.
  - *NC:* toast it through `notify` instead: the status line is blank: RED. (TC-6850)
- **LLR-5848.5 — Event.** When a keep is accepted, the system shall replace the Plan with the
  gantt focused on the planned project, with no stage selected.
  - Threshold: after the keep the screen stack is the main screen only, `view_mode` is
    `gantt`, `focused_project_id` is `p-globex`, `stage_sel` is None, and the frame's head reads
    `◆ GANTT · STAGES (focused: Portal Globex)` (shot `kept`; the project row now shows the due
    chip the shot showed as `no due`: addendum A1); 2/2.
  - *NC:* leave the view in the kanban: `view_mode` is `kanban`: RED. (TC-6851)
- **LLR-5848.6 — If the board file changed on disk after the board was loaded and before a
  keep, then the system shall write the board as this window holds it with the kept stages,
  tasks and due date, merging nothing (HLR-2409: the last save wins).**
  - Threshold: another process writes a project `Externo` into the board file while the Plan is
    open; `ctrl+s` → the file holds the kept plan and no `Externo`; no extra notice; 1/1.
  - *NC:* reload the file before writing: `Externo` survives: RED. (TC-6852)
- **LLR-5848.7 — Event.** When a keep is accepted with a deadline and the planned project has
  no due date, the system shall set the project's `due_date` to the deadline as ISO, in the
  keep's one write (R-OWN-8-2).
  - Threshold: `keep.due.none` (due `None` → `keep.due.none.after`) and `keep.due.blank` (`""`
    → the same); `keep.due.has_one` and `keep.due.unreadable` → the stored value unchanged;
    `keep.due.no_deadline` → `None` unchanged; the project's `start_date` unchanged in every
    arm; still 1 `save_atomic` (TC-6849's spy); 5/5.
  - *NC:* set the due date whatever the project holds: `2027-04-30` becomes `2027-03-26`: RED.
    (TC-6900)

### 4.2 Refusals (HLR-5849)

- **LLR-5849.1 — If `ctrl+s` is pressed while the reading holds a problem, then the system
  shall keep nothing and show `copy.keep_problem` for the first problem line, or
  `copy.keep_problem_more` with `<k>` the count of the other problem lines.**
  - Threshold: `Diseño\nby banana` → `copy_examples.keep_problem` (P1's message), the board
    file's bytes and the undo stack unchanged, the Plan open with the text;
    `copy_examples.keep_problem_more_text` → `copy_examples.keep_problem_more`; 33 stage lines
    → `copy_examples.keep_33` (P1 refuses the 33rd line, LLR-5821.6; E3-P2-7) and 32 lines
    (`copy_examples.keep_32_problems` = 0) → kept; 4/4.
  - *NC:* keep the steps that read: the board gains `Diseño`: RED. (TC-6853, TC-6855)
- **LLR-5849.2 — If `ctrl+s` is pressed while the text has no stage line and no problem, then
  the system shall keep nothing and show `copy.keep_empty`.**
  - Threshold: the empty text; a text of blank lines and `by mar 26` only; each → the notice,
    file bytes unchanged; 2/2.
  - *NC:* keep an empty plan: the undo stack gains an entry: RED. (TC-6854)
- **LLR-5849.3 — Withdrawn (E3-P2-7).** "More than 32 stages" cannot be reached: P1 reads a
  33rd stage line as a problem (`Too many stages — a project takes at most 32.`), so
  LLR-5849.1 refuses first. `copy.keep_too_many` is withdrawn; TC-6855 is LLR-5849.1's arm.
- **LLR-5849.4 — If the board file cannot be written during a keep (`OSError`,
  `PermissionError`), then the system shall remove the added stages and tasks from memory,
  give back the due date as it was, push no undo entry, show `copy.save_failed` and leave the
  Plan open with its text.**
  - Threshold: `save_atomic` raising `PermissionError(13, "Permission denied")` with
    `P2:scenarios.deadline.text` → `copy_examples.save_failed` once, the project's stages `[]`,
    its `due_date` `None`, the board's tasks as before, the undo stack unchanged, no `kept` key
    on the draft, the Plan on top with the text; 1/1.
  - *NC:* keep the due date in memory: a later save writes `2027-03-26`: RED. (TC-6856)
- **LLR-5849.5 — If at `ctrl+s` the planned project is no longer on the board, is archived or
  has stages, then the system shall keep nothing, show `copy.keep_project_changed`, and leave
  the Plan open with its text (E3-P2-14).**
  - Threshold: with the Plan open, the project deleted, archived, or given a stage behind it
    (the team-sync path `apply_config_to_board`, patched) → `copy_examples.keep_project_changed`
    each, the board file's bytes and the undo stack unchanged; 3/3.
  - *NC:* append to the project found by id whatever its state: the archived project gains 7
    stages: RED. (TC-6901)

### 4.3 Undo (HLR-5850)

- **LLR-5850.1 — Event.** When a keep is accepted, the system shall push one undo entry naming
  the planned project, the ids of the stages and tasks it added, and the due date it set.
  - Threshold: the undo stack grows by exactly 1 entry of the shape `undo_entry.shape`
    (`stage_ids` `undo_entry.stage_ids` ids, `task_ids` `undo_entry.task_ids` ids, `due_set`,
    `due_before` the exact prior value — `None` and `""` differ — and `due_written`); 1/1.
  - *NC:* one entry per stage: the stack grows by 9: RED. (TC-6857)
- **LLR-5850.2 — Event.** When `u` pops a keep's entry, the system shall remove from the
  project the stages with those ids and from the board the tasks with those ids that are still
  present, and set the due date back to `due_before` while it still equals `due_written`, with
  one write of the board file, on the real open board when a lens is on.
  - Threshold: (a) keep `P2:scenarios.deadline.text`, `u` → the project's stages `[]`, the
    board's tasks those before the keep, `due_date` `None`, the board file's bytes equal to its
    bytes before the keep; (b) keep, then `P` → `e` renames `Diseño` to `Diseño UX` and adds a
    stage `Extra` (the form pushes no undo entry, HLR-5706), `u` → the stages `Extra` alone,
    `Mockups` and `Revisión con Globex` gone; (c) keep, the form sets the due date to
    `keep.due.form_changed_after_keep.form`, `u` → that date stays; (d) keep, `#` lens, `u` →
    undone on the real board, the lens recomposed; one `Board.save` per `u`; 4/4. (A task whose
    stored stage names a removed stage reads as no stage through `models.task_stage`,
    LLR-5701.4.)
  - *NC:* restore the project's stages and due date to their values before the keep: arm (b)
    loses `Extra` and arm (c) loses the form's date: RED. (TC-6858)
- **LLR-5850.3 — If the planned project no longer exists when `u` pops a keep's entry, then the
  system shall skip the entry with no write and continue down the undo stack, the kept tasks
  staying where the delete put them (the Inbox, `Board.delete_project`).**
  - Threshold: keep, delete Portal Globex through the projects list (`P`, its shipped delete),
    `u` → the entry is skipped, the next entry below is undone or the shipped empty-stack
    notice shows; no write for the skipped entry; `Mockups` and `Revisión con Globex` are Inbox
    tasks still; 1/1.
  - *NC:* raise on the missing project: `AttributeError`: RED. (TC-6859)
- **LLR-5850.4 — Event.** When `u` has undone a keep, the system shall put `copy.undo`, with
  the counts of stages and tasks it removed, on the status line through the outcome seat
  without the undo suffix.
  - Threshold: arm (a) of TC-6858 → `keep.deadline.undo`; keep, then `P` → `e` deletes the kept
    stage `Lanzamiento` (no undo entry, HLR-5706), `u` → `keep.deadline.undo_after_form_delete`;
    2/2.
  - *NC:* say the counts of the entry instead of the removed ones: the second arm reads
    `7 stages`: RED. (TC-6866)
- **LLR-5850.5 — If none of a popped keep entry's stage and task ids is still present and its
  due date needs no giving back, then the system shall skip the entry with no write and no
  notice and continue down the stack (the shipped `created` rule, E3-P2-15).**
  - Threshold: keep, then the form deletes all 7 kept stages and `Delete` removes both kept
    tasks, `u` → no write for the entry; the next entry is undone or the empty-stack notice
    shows; 1/1.
  - *NC:* write the board for an entry that removes nothing: one more `Board.save`: RED.
    (TC-6902)

### 4.4 `Q` and the strings (HLR-5851)

- **LLR-5851.1 — Event.** When `Q` is pressed, the system shall open the shipped new-project
  form as `p` opened it before this batch.
  - Threshold: `Q` in the kanban → `ProjectModal` (new) with the shipped fields; save → the
    project is added (the shipped `_on_project_added`); `p` in the kanban never opens it; 2/2.
  - *NC:* keep `p` on `add_project`: `p` opens the form: RED. (TC-6860)
- **LLR-5851.2 — Ubiquitous.** The system shall declare `Q` as the seat row `seat.Q`, right
  after P2's `seat.p`, palette-only, so the `?` help pins `Q New proj` after `p Plan`.
  - Threshold: `keymap.KEYMAP` holds `seat.Q` and no other row on `Q`
    (`seat.Q_free_before`); the help's pinned line at width 76 equals
    `help_global.after_p3_76`; the painted `HelpModal` at 80×24, 110×24 and 118×30 shows every
    pinned row without scrolling, with `help_global.rows.<w>.after_p3` rows for `<w>` its
    content width read off the modal — at 118×30 (content width 103) the line grows by one
    row, 2 → 3, with P0's `y` row on the seat (`help_global.grows`, HLR-1603; E3-P2-19.2;
    R-E4-B8-23, amended at E4: before P0's row it grew at 110×24, width 96–97); Textual 8.2.8 reads `Q` as `Q` from both the
    legacy and the kitty form (`key_delivery.Q`); 4/4.
  - *NC:* put `Q` on the bar (`bar=True`): the kanban bar gains `Q`: RED. (TC-6861)
- **LLR-5851.3 — Ubiquitous.** The system shall document `p` and `Q` in PR #12's README key
  table (`readme.keys_table_heading`) with the rows `readme.rows` in place of
  `readme.row_replaced`, and name `Q` wherever the README teaches the new-project key.
  - Threshold: on the README of `readme.ref` (`readme.sha`) once `main` is merged in: the
    `## Keys` table holds both rows and not the replaced one; the Key Reference cell reads
    `readme.key_reference_cell.after` and the Projects line `readme.projects_prose.after`, so
    none of the `readme.teaches_p_for_new_project_before` (3) places says `p`; the shipped
    `test_the_readme_keybinding_table_matches_the_seat` and
    `test_the_readme_does_not_document_a_view_that_was_retired` pass with no re-baseline
    (R-E3-B8-2); 3/3.
  - *NC:* leave the old row: `p` documented as New project: RED. (TC-6862)
- **LLR-5851.4 — If `Q` is pressed while a lens is on, then the system shall open nothing and
  show the board-wide refusal message with the verb `New project` (`copy.refuse_lens_new`).**
  - Threshold: the `#` lens → `copy.refuse_lens_new`, title `# <tag>`, no form; 1/1.
  - *NC:* drop the lens check from `action_add_project`: the form opens: RED. (TC-6863)
- **LLR-5851.5 — Ubiquitous.** The system shall hold no product string under `taskboard/` that
  names `p` as the key that adds a project (`law.pattern`), the project picker's empty list
  reading `law.modals_string.after` (E3-P2-4).
  - Threshold: a scan of every `taskboard/*.py` line for `law.pattern` → 0 hits (base:
    `law.hits_on_base`, 3; the two `views.py` sites are P2's LLR-5840.7, the `modals.py` site is
    this one); `P` on a board with no project → the list's disabled row reads
    `law.modals_string.after`; 2/2.
  - *NC:* change the `views.py` hints only: the scan finds `modals.py:2034`: RED. (TC-6903)

### 4.5 The quit question (HLR-5860)

- **LLR-5860.1 — Ubiquitous.** The system shall count a draft as waiting only when its text,
  outer whitespace ignored, is not empty and differs from its settled text, the text of a Plan
  on the screen stack counting as its project's draft as the field holds it.
  - Threshold: every case of `waiting` (8: `never_typed`, `blank_lines_only`, `typed_unkept`,
    `kept_unchanged`, `kept_then_edited`, `kept_then_undone`, `kept_then_cleared`,
    `trailing_space_only`) → its `waits`; one key typed in the open Plan and `ctrl+q` at once,
    before any `TextArea.Changed` is handled → it waits; 9/9.
  - *NC:* count every draft entry: `kept_unchanged` waits: RED. (TC-6904)
- **LLR-5860.2 — Event.** When `q` or `ctrl+q` is pressed while at least one draft waits, the
  system shall push the quit question instead of quitting, once the capture view's guard has
  acted as shipped where it would quit (an unsaved pad written, or a failed write armed);
  R-E4-B8-21, amended at E4: a failed write's first quit still only warns and arms.
  - Threshold: a waiting draft of Portal Globex, the kanban, `q` → the quit question on top,
    `exit` not called; the Plan open with typed text, `ctrl+q` → the same; 2/2. (Under Caps
    Lock the owner's `shift+q` sends `q`: the first arm is that case, R-OWN-8-3's reason.)
  - *NC:* ask only on `q`: `ctrl+q` from the Plan quits and loses the text: RED. (TC-6905)
- **LLR-5860.3 — Ubiquitous.** The system shall word the quit question `copy.quit_one` for one
  waiting draft and `copy.quit_many` for several, naming at most `quit.names_max` projects in
  `quit.order`, each through `views._plain_line`, then `, …` when more wait.
  - Threshold: `quit.one`, `quit.two`, `quit.four`, `quit.hostile_name` (a project named
    `Acme\nX\tY`); a waiting draft of another board names that board's project (the draft's
    `project`); 5/5.
  - *NC:* name only the open board's projects: the other board's draft is missing: RED.
    (TC-6906)
- **LLR-5860.4 — Event.** When the quit question is answered, the system shall quit on `y` and,
  on `n` or `esc`, close the question and leave the screen below it as it was.
  - Threshold: `y` → `exit` called once; `n` → the Plan on top with its text and its cursor
    unchanged; `esc` → the same; 3/3.
  - *NC:* quit on `esc`: the Plan's text is lost: RED. (TC-6907)
- **LLR-5860.5 — State.** While the quit question is up, the system shall push no second
  question and quit nothing for `q` or `ctrl+q`.
  - Threshold: the question up, `q`, `ctrl+q`, `Q` → one question on the stack, `exit` not
    called, the board unchanged; 1/1.
  - *NC:* let `q` re-enter `action_quit`: a second question is pushed: RED. (TC-6908)
- **LLR-5860.6 — Event.** When `q` or `ctrl+q` is pressed while no draft waits, the system
  shall quit as it did before this batch, the capture view's guard acting first and unchanged.
  - Threshold: no draft → `q` exits; only `kept_unchanged` drafts → `q` exits; the capture view
    with an unsaved pad and a waiting draft → the capture view's write runs first, as shipped
    (LLR-4407.46/47), then the quit question (R-E4-B8-21); the pad's write failing → the first
    `ctrl+q` warns and arms, the second asks before it quits without the pad; 4/4.
  - *NC:* run the draft question before the capture view's guard: the unsaved pad's write is
    skipped: RED. (TC-6909)
- **LLR-5860.7 — Event.** When a keep is accepted, the system shall hold the kept text as the
  draft's text and as its kept text.
  - Threshold: keep `P2:scenarios.deadline.text` → the draft entry's `text` and `kept` equal it,
    and it does not wait; `u`, `4`, `p` → the field holds `P2:scenarios.deadline.text` (R-E1-P2-4);
    2/2.
  - *NC:* clear the draft on keep: `p` after `u` opens an empty field: RED. (TC-6910)
- **LLR-5860.8 — Event.** When `u` undoes a keep, the system shall remove the kept text from
  that project's draft entry.
  - Threshold: keep, `u` → the entry has no `kept`, and it waits (`waiting.kept_then_undone`);
    `q` → the quit question; 2/2.
  - *NC:* leave `kept` after the undo: the undone plan's text does not wait and `q` quits: RED.
    (TC-6911)

## 5. Acceptance tests (black-box, through keys)

- **AT-5848** — keep: `P2:scenarios.deadline.text`, `ctrl+s` → the stage dicts and tasks, one
  stamp, one atomic write and nothing else, the due date set (none before), the outcome line
  with ` · due set to Mar 26`, the gantt focused (shot `kept`); a project with a due date →
  kept and said; the file changed on disk meanwhile → the last save wins.
  - Covers HLR-5848, LLR-5848.1–.7.
- **AT-5849** — the refusals: a problem line, three, a 33rd stage, no stage, the project
  deleted, archived or staged behind the Plan, a write that raises `PermissionError`; each
  leaves the board file's bytes and the undo stack unchanged and the Plan open.
  - Covers HLR-5849, LLR-5849.1, .2, .4, .5.
- **AT-5850** — undo: keep, `u` → exactly the kept stages and tasks leave and the due date is
  `None` again, one write, `keep.deadline.undo`; with intervening form edits; in a lens; a
  deleted project skips; an entry with nothing left skips.
  - Covers HLR-5850, LLR-5850.1–.5.
- **AT-5851** — the keys moved: `Q` opens the new-project form; `p` never does; the seat row;
  the `?` help's pinned line at 80×24, 110×24, 118×30; the README rows; `Q` in a lens refuses;
  no product string names `p` for a new project.
  - Covers HLR-5851, LLR-5851.1–.5.
- **AT-5860** — the quit question: type in the Plan, `ctrl+q` → asked, `n` → back with the text;
  `esc` the Plan, `q` from the kanban → asked, `y` → quits; keep, `q` → quits; keep, `u`, `q` →
  asked; drafts on two boards → both named; `q` again under the question → nothing.
  - Covers HLR-5860, LLR-5860.1–.8.

## 6. Slice of functions to change (verified at file:line on `c9fe665`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | plan_view.py (P2's new file) | new `PlanView.action_keep` (the `ctrl+s` hook; P2 declares the binding) | new: refuses `copy.keep_problem`/`keep_problem_more` when the reading holds a problem and `copy.keep_empty` with no step; else P1 `plan_records(schedule, project_id, board.phases[0])` and `TaskboardApp.keep_plan(project_id, stages, tasks, text, deadline)` | LLR-5848.1, LLR-5849.1, .2 |
| 2 | app.py | new `TaskboardApp.keep_plan(project_id, stages, tasks, text, deadline)` (beside P2's `action_plan`) | new: the project re-checked (gone, archived, staged → `copy.keep_project_changed`); the stage dicts appended as they are, the tasks with one `stamp()`; the due date set when none (R-OWN-8-2); one `save_atomic` of the board as held; on `OSError` all three rolled back, `copy.save_failed`, False; else the undo entry, the draft's `text` and `kept`, `pop_screen`, `action_view("gantt")`, focus, `stage_sel = None`, `_outcome(copy.outcome + due suffix, undo=True, title="Plan")` | LLR-5848.1–.7, LLR-5849.4, .5, LLR-5850.1, LLR-5860.7 |
| 3 | app.py | `TaskboardApp.action_undo` (`5423`; IP-7: P3's branch) | the `"plan"` branch on `board = _real_board()`: project missing → skip; nothing left and no due to give back → skip, no write; else remove the ids still present, give back `due_before` while the due date equals `due_written`, drop the draft's `kept`, one `save`, the shipped `fail_save` on error, `say_outcome(copy.undo, undo=False)`, `done()` (the lens recomposed) | LLR-5850.2–.5, LLR-5860.8 |
| 4 | app.py | `TaskboardApp.action_quit` (`3470`) and new `TaskboardApp.waiting_drafts() -> list[str]` | after the capture view's branch (unchanged): a quit question already on the stack → return; `waiting_drafts()` non-empty → push `ConfirmModal(quit_question(names), confirm="Quit")`, exit on True; else the shipped `_retry_pending_once()` and `exit()` | LLR-5860.1–.6 |
| 5 | keymap.py | `KEYMAP`, after P2's `p` row (`180`) | new row `Key("Q", "Q", "add_project", "New proj", group="misc", bar=False)` | LLR-5851.1, .2, .4 |
| 6 | modals.py | `ProjectPicker._reload` (`2034`); new `quit_question(names) -> str` (beside `ConfirmModal`, `3116`) | the empty list's row reads `law.modals_string.after`; the quit question's text by `copy.quit_one` / `copy.quit_many` | LLR-5851.5, LLR-5860.3 |
| 7 | README.md (doc, after `main` is merged in) | PR #12's `## Keys` table row `p` / `P`; the Key Reference cell; the Projects line | `readme.rows`, `readme.key_reference_cell.after`, `readme.projects_prose.after` | LLR-5851.3 |

**Count:** 7 slice units in 4 source files — `taskboard/app.py`, `taskboard/modals.py`,
`taskboard/keymap.py`, `taskboard/plan_view.py` (P2's new file; P3 adds one method) — plus the
README; the conductor's four files (R-E3-B8-1). The two `views.py` hints that name the
new-project key are in P2's slice (row 17, LLR-5840.7), because `views.py` is P2's file: a
fifth file here would break the cap. P3's LLR-5851.5 is the law over all three strings.

No change to `action_add_project`/`_on_project_added` (re-bound to `Q` by the seat),
`_board_wide_refusal` (verb `New project`, shipped), `say_outcome`/`_outcome`, `ConfirmModal`
(reused as shipped), `check_action` (`quit` already acts under the Plan, P2's LLR-5845.6, and
under a modal), `models.*`, `dates.*`, `views.*`.

E4 re-baselines (P3, with the reason "New project moved to `Q`, R-E3-B8-1"): every test that
presses `p` for the new-project form presses `Q` — `tests_pressing_p.grep` less
`tests_pressing_p.not_new_project` (the `H` dialog's scope key), `tests/test_emoji_picker.py:214`
among them (E3-P2-18) — and the law tests `tests_pressing_p.law_tests`.

## 7. Counts

5 HLR (5848..5851, 5860), 29 active LLR (5848.1–.7, 5849.1, .2, .4, .5, 5850.1–.5,
5851.1–.5, 5860.1–.8) and 1 withdrawn (LLR-5849.3), 5 AT, 30 TC ids (TC-6847..6863, of which
TC-6855 is now LLR-5849.1's arm; TC-6866; TC-6900..6911); **34 requirements**, plus the 7
amended canon rows below; 4 source files and the README, 7 slice units. With P2's 64, the two
hold 98 of the batch's Plan requirements (P2 had 80 before the owner's answers and E3).

## Amended or superseded canon requirements

| canon id | status | reason / change |
|---|---|---|
| LLR-5604.1 | amended | "for a new project with `p`" reads "with `Q`" (US-5810). |
| LLR-5607.1 | amended | "`p` opens the new form" reads "`Q` opens the new form". |
| LLR-5607.3 | amended | "the shipped `p` (new project)" reads "`Q` (new project) and `p` (the Plan, P2's LLR-5840.1)". |
| LLR-5624.5 | amended | the board-wide keys read `a`, `p` (verb `Plan`, P2's LLR-5840.5), `Q` (verb `New project`, LLR-5851.4), `P`, `f`, `X`, `O`, `L`, `I`, `K`/`shift+↑`, `J`/`shift+↓`. |
| LLR-5704.1 | amended | "new (`p`)" reads "new (`Q`)". |
| LLR-5704.8 | amended | "`p` opens the new form" reads "`Q` opens the new form". |
| LLR-5708.2 | amended | "`p` opens the new form" reads "`Q` opens the new form". |

Checked and left unchanged: HLR-2409 (the last save wins — applied by LLR-5848.6), LLR-4301.3
(one stamp per insert — LLR-5848.2), HLR-1603 (the help's pinned line stays visible — LLR-5851.2;
at a content width of 103, 118×30, it grows from 2 to 3 rows with P0's `y` row, `help_global.grows`, R-E4-B8-23), HLR-5706 (the form
pushes no undo entry — LLR-5850.2's arms), LLR-5701.4 (an unknown stage id reads as no stage),
LLR-4407.46/47 (the capture view's quit guard — LLR-5860.6). No canon requirement is
superseded.

## Questions for the conductor

None open. The seams this split leaves are in `e3-corrections.md` § "For the conductor".
