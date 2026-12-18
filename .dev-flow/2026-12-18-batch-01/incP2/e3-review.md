# E3 review — incP2, the Plan view (batch 2026-12-18-batch-01)

Reviewer: E3, design and security lens, one round. No code exists. Inputs read: `COMMISSION.md`,
`interfaces.md`, `00-e1-rulings.md`, everything in `incP2/`, the shared parts of `incP0/` and
`incP1/`, and the callers in `taskboard/` and `tests/` at worktree HEAD 5ad0f21. `origin/main`
(4edfe30) was read for the README. Nothing was written except this file. The throwaway probes
live in `/tmp/e3p2-probe/`, and `/tmp/e3p2-main-*` holds a `git archive` snapshot of origin/main.

**Counts:** 0 BLOCKER · 10 MAJOR · 11 MINOR (21 findings). Every MAJOR is `design-gap`: its
ruling changes the requirements and the graph before E4 starts.

**Requirement count after the rulings.** E3-P2-1 and E3-P2-2 add about 7 requirements. E3-P2-7
removes 1. That takes P2 to about 87, past the commission's mark of about 80. The commission's
split rule then applies: **P2a**, the view (HLR-5840..5847, 5851, 5852), and **P2b**, keep, undo
and the quit question (HLR-5848..5850 plus the new HLR for R-OWN-8-3). The owner is told.

---

## Findings

### E3-P2-1 — MAJOR · design-gap — R-OWN-8-2 (the deadline sets the project's due date) is not in the requirements
- **Where:** `01-requirements.md:71` still says "a keep writes no `start_date`/`due_date` on the
  project (Q-P2-1)". Also LLR-5848.1/.4 (`:663-688`), LLR-5849.4 (`:723-729`), LLR-5850.1/.2
  (`:733-748`), and graph `TaskboardApp.keep_plan` / `action_undo` (`graph-P2.cw.md:346-365`).
- **Evidence:** `00-e1-rulings.md:16-22` is binding. On `ctrl+s` with a deadline, the due date is
  set only when the project has none. When it has one, the outcome line says so. The undo restores
  the empty due date. `examples.json` `copy.outcome` has no due part. No TC row covers it.
- **Proposed ruling (requirements diff):**
  1. Delete the "Not in" line at `:71`.
  2. **New LLR-5848.7 (Event).** When a keep is accepted with a deadline, and the planned
     project's `due_date` is `None` or blank, the system shall set it to the deadline as typed
     (`PlanText.deadline`, ISO), not to the limit. This happens in the keep's single write. The
     start date is untouched. A stored `due_date` that does not parse still counts as "has one"
     and is never overwritten.
  3. **Amend LLR-5848.4.** The outcome gains one of two suffixes, both new `copy` keys:
     - ` · due set to <Mon D>` when the keep set the due date;
     - ` · its due date <Mon D> kept` when the project already had one.
  4. **Amend LLR-5850.1.** The undo entry gains `due_set: bool` and `due_before`, the exact prior
     value (`None` and `""` are different bytes, and `Project.due_date=None` is written as `null`).
  5. **Amend LLR-5850.2.** `u` restores `due_before` exactly, but only while the project's due date
     still equals the date the keep wrote. A form edit made after the keep survives, the same way
     R-E1-P2-6 treats stages. Arm (a)'s byte equality then holds.
  6. **Amend LLR-5849.4.** The rollback after a failed write also restores the due date.
  7. **Review page.** The `kept` shot shows `no due`. After this ruling the gantt row shows the due
     chip, and the review page must say so.

### E3-P2-2 — MAJOR · design-gap — R-OWN-8-3 (quit asks while a draft waits) is not in the requirements; "waiting draft" is undefined
- **Where:** HLR-5847 (`:214-224`) and LLR-5845.6 (`:585-591`, "no action of the seat but
  `quit`"). The graph's `check_action` example "`quit` → `True`" (`graph-P2.cw.md:344`). There is
  no `action_quit` node. `e1-notes.md:62-65` and `:102-103` (R-3) still propose "no change".
- **Evidence:**
  - `00-e1-rulings.md:23-28`.
  - `app.py:3470-3488`: `action_quit` serves both `q` and `ctrl+q`. Its only guard is the capture
    view's.
  - R-E1-P2-4 (`e1-notes.md:15`) keeps the kept text as the project's draft. A literal "a draft
    exists" rule would therefore ask on every quit after every keep.
  - The open Plan's text is only stored on `esc`. A `ctrl+q` from inside the Plan (allowed by
    LLR-5845.6) loses text that is not a draft yet.
  - A draft of another board's project has no loaded project to name.
- **Proposed ruling: a new HLR-5853 (P2b) with these LLRs.**
  1. *Waiting draft (definition).* A `plan_drafts` entry whose text holds a non-blank line, and
     whose project on that board has no stage. A kept plan's text therefore does not wait until
     `u` undoes the keep. The open Plan's current text also counts.
  2. *Draft record.* `plan_drafts` values carry the project's name, taken at close, so the
     question can name a draft of another board.
  3. *The question.* When `q` or `ctrl+q` is pressed while at least one draft waits, the shipped
     `ConfirmModal` (`modals.py:3116`) asks one of two texts:
     - `A plan draft waits for <project> — quit anyway?`
     - `<n> plan drafts wait (<project>, <project>, …) — quit anyway?`
     `y` quits. `n` or `esc` returns to where the owner was, with the Plan open and its text intact.
  4. *Repeated quit.* While the question is up, `q` and `ctrl+q` answer nothing, so Caps Lock plus
     a double press cannot quit.
  5. *No draft.* With no waiting draft, quit behaves as today, with the capture view's guard first
     and unchanged.
- **Also:**
  - Add an `action_quit` row to the IP-7 owner table: P2 adds its branch after the capture view's
    branch.
  - Change the `check_action` example to "`quit` asks".
  - Add the copy keys and TC rows.

### E3-P2-3 — MAJOR · design-gap — the README on main changed shape, and main's README law guards are red
- **Where:**
  - LLR-5851.3 (`:778-782`).
  - IP-8 (`e1-notes.md:54-55`).
  - Slice row 17 (`:876`).
  - `examples.json` `seat.readme_row_replaced` / `readme_rows`.
  - TC-6862.
- **Evidence:**
  - The branch README has the row `| \`p\` / \`P\` | Projects | Add a project / manage projects |`
    at `README.md:179`.
  - origin/main (PRs #9/#10) rewrote the table into 4 columns. The only `p` row is now
    `| \`u\` / \`x\` / \`v\` | … | \`p\` / \`P\` / \`f\` | Add project / Manage projects / Phases |`
    (`git show origin/main:README.md`, line 180). The replaced row does not exist there.
  - The shipped guard reads only the first cell (`tests/test_keymap.py:413-417`,
    `line.split("|")[1]`). On main it therefore misses 49 seat keys, and the retired-view guard
    finds no "Columns was retired".
  - Run on a `git archive origin/main` snapshot:
    ```
    $ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider tests/test_keymap.py -k readme
    FAILED tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat
    FAILED tests/test_keymap.py::test_the_readme_does_not_document_a_view_that_was_retired
    2 failed, 1 passed, 21 deselected in 0.49s
    ```
  - Once main is merged in (`COMMISSION.md` "Branch and base"), LLR-5851.3's threshold ("the
    shipped test passes") cannot be met by P2's change alone.
  - The branch README prose also teaches the old key ("`p` adds one", `README.md:216`).
- **Proposed ruling. This is batch-level, because P0's `y` row has the same problem.** The
  conductor decides:
  1. Re-baseline the two README guards: read every key cell of the table (`cells[1::2]`), and
     either restore the retirement sentence or retire that guard. Record it as a law-guard change
     with its reason.
  2. Recompute `seat.readme_rows` from main's table, for example
     `… | \`p\` / \`Q\` / \`P\` / \`f\` | Plan / Add project / Manage projects / Phases |`.
     LLR-5851.3 names the row on main.
  3. If E4 runs before main is merged, also change the prose at `:216`.

### E3-P2-4 — MAJOR · design-gap — the app's own text still teaches `p` for a new project
- **Where:**
  - `taskboard/views.py:2016` and `:7503`: `(no projects — press 'p' to add one)`.
  - `taskboard/modals.py:2034`: `No projects yet — press esc, then p to add one.`
  - Neither the slice nor `e1-notes.md` §4 lists any of the three.
- **Evidence:** after the move, `p` on a board with no project answers `copy.refuse_no_project`
  ("Select a card of a project, or focus a project with F, then p."). That is a loop that never
  names `Q`.
- **Proposed ruling:**
  1. Change all three strings to `Q`.
  2. Add LLR-5851.5: no product string names `p` as the new-project key (a grep test over
     `taskboard/`).
  3. `modals.py` is a **fifth source file**. Under the 4-file cap it needs the owner's explicit
     approval, or the conductor moves the string elsewhere; no increment in this batch owns
     `modals.py`.
  4. Optional: `copy.refuse_no_project` adds "(Q adds a project)" when the board has none.

### E3-P2-5 — MAJOR · design-gap — the `alt` keys break R-OWN-8-1's `~` escape and repeat P1's grammar
- **Where:**
  - LLR-5845.2–.4 (`:562-577`).
  - Graph `size_line` / `solo_line` (`graph-P2.cw.md:155-170`).
  - `examples.json` `copy.cues` and `copy.readback_none`.
  - LLR-5844.7 (`:548-553`).
- **Evidence:**
  - `00-e1-rulings.md:10-15`: `Fase 2` is name `Fase` with size 2. `Fase 2 ~` and `Fase 2 5d` keep
    the number in the name, and P2's "how to write it" block must show this. `copy.cues` has no
    `~` row.
  - `alt+0` on `Fase 2 5d` drops `5d` and gives `Fase 2`, which now reads as name `Fase` with
    typed size 2. One key silently renames the stage and sizes it.
  - `alt+5` on `Fase 2 ~` appends ` 5` after the `~`, because `size_line` drops only a word of
    digits.
  - `size_line`'s "digits with an optional `d` or `w`" misses P1's `D`/`W`
    (`incP1/01-requirements.md:84-87`).
  - `solo_line`'s "toggle `! `" misses P1's marks rule (`:281-285`: a leading run of `!`, `|` and
    spaces in any order). `!QA` becomes `! !QA`, `!! QA` stays solo, and `!| QA` is not handled.
  - Together these make a second seat of the grammar, the very thing IP-1 meant to avoid.
- **Proposed ruling:**
  1. `size_line` replaces a last word that is P1's size word (case-insensitive `d`/`w`) or `~`,
     and otherwise appends.
  2. `alt+0` removes the size word. If the new last word would itself read as a size word, it
     appends ` ~`. So `Fase 2 5d` → `Fase 2 ~`, `Lanzamiento 2` → `Lanzamiento`, and `Fase 2 ~`
     stays unchanged.
  3. `solo_line` removes every `!` of the marks run when it holds one, keeping the indentation
     and `|`, and otherwise inserts `! `.
  4. P1 exposes its size-word and marks patterns (constants or a `split_line` helper) so P2 does
     not restate them. Raise this with P1's E3; P1's requirements do not carry the `~` yet.
  5. `copy.cues` gains a row `Fase 2 ~  a name that ends in a number: ~ takes the size from your
     history`, and `readback_none` names `~`.
  6. New `keys_on_line` arms cover all of the above.

### E3-P2-6 — MAJOR · design-gap — the stand-in engine cannot be regenerated against P1, and its dates already drift
- **Where:** `examples/compute_examples.py`. Every requirement in the "Engine-dependent
  requirements" section below.
- **Evidence:**
  - *Start day.* The mirror starts on the first working day **after** TODAY
    (`compute_examples.py:356`, `add_workdays(today, 1)`). P1's LLR-5824.1 starts **on** TODAY
    when it is a working day (`incP1/01-requirements.md:488-492`; its NC is exactly this mirror's
    rule). Every date, `wd`, `k` and axis value moves.
    - P1 `schedule.owner`: Descubrimiento starts 2026-12-18 and Diseño 2027-01-04, and QA waits 3.
    - P2 `scenarios.typed.rows`: 2026-12-21, then 2027-01-01, and QA waits 5.
  - *Calendars.* The fixtures differ: P2 has no holidays, P1 uses MX holidays.
  - *Problem messages.* The mirror writes `not a date: «banana»`. P1 uses
    `dates.refusal_notice`, which gives `Not a date: deadline "banana" — …`.
  - *The re-run (R-1) would fail.* The script calls the pre-ruling signatures:
    `finished_stages([(name, board)], CAL)` at `:399`, and 2-tuple busy intervals at `:420`. P1
    takes `(name, Board, Calendar)` triples (I-P1-3) and `(start, end, label)` intervals (I-P1-4).
    Only `ImportError` is caught, so it fails with a `TypeError` once `plan.py` lands.
  - *Calendar ends.* P1 has no requirement for deadlines near the calendar's ends; a grep for
    `9999`, `date.max` and `OverflowError` finds none. LLR-5846.4 therefore depends on P1
    behaviour, including its cost, that nobody has specified. P1 bounds `schedule` only for a
    deadline 52 weeks ahead (LLR-5829.2), and P2 runs it on every keystroke.
- **Proposed ruling:**
  1. Before E4 writes a test, E4 points the script at P1's signatures and re-runs it once
     `plan.py` exists (provenance `taskboard.plan (P1)`).
  2. The keys stay and the values are regenerated, never retyped.
  3. Raise with P1's E3: a requirement that bounds `read_plan` and `schedule` for a deadline beyond
     N years, either as a problem or as a time bound.

### E3-P2-7 — MAJOR · design-gap — LLR-5849.3 (more than 32 stages) cannot be reached
- **Where:** LLR-5849.3 (`:716-722`), R-E1-P2-12, `copy.keep_too_many`, TC-6855, and graph
  `action_keep`.
- **Evidence:** P1's LLR-5821.6 (`incP1/01-requirements.md:356`) records `Too many stages — a
  project takes at most 32.` as a **problem** on the 33rd stage line. So the reading never holds
  33 steps, and LLR-5849.1 refuses first with `keep_problem`.
- **Proposed ruling: remove the feature rather than guard it.**
  1. Withdraw LLR-5849.3, `copy.keep_too_many` and `keep_too_many_33`.
  2. TC-6855 becomes an LLR-5849.1 arm: 33 lines → `Nothing kept — line 33: Too many stages — a
     project takes at most 32.`; 32 lines → kept.

### E3-P2-8 — MAJOR · design-gap — a reading P1 allows crashes the repaint, and the crash takes every draft
- **Where:** LLR-5843.2/.4 (`:457-488`), and graph `verdict_rows` / `header_text` / `_reread`.
- **Evidence:**
  - P1's LLR-5826.5 (`incP1/01-requirements.md:581-587`) returns `latest_start = None` for a late
    plan when no day clears the solo slots (`deadline.no_clear`).
  - P2's late arm prints `it needed to start <Ddd Mon D>` and has no `None` arm. `day_label(None)`
    raises inside `on_text_area_changed`, and an uncaught handler error stops Textual.
  - Drafts are session-only, so one bad keystroke loses all of them. That is the very loss
    R-OWN-8-3 exists to prevent.
- **Proposed ruling:**
  1. Add the `None` arm, a new `copy` key: `no start day clears the solo slots`.
  2. `_reread` is total. An exception from the engine keeps the last good reading and paints one
     `over` problem row, `the plan could not be read: <ExceptionName>`. Nothing ever raises into
     the app.
  3. Add a TC with P1's `no_clear` case.

### E3-P2-9 — MAJOR · design-gap — the live-cost threshold allows visible typing lag
- **Where:** LLR-5842.7 (`:429-435`, "before it handles the next key"), LLR-5842.8 (`:436-442`,
  0.25 s), graph `on_text_area_changed` (`:51-57`), and `examples.json` `perf.rule`.
- **Evidence:**
  - A synchronous re-read and repaint per keystroke at 0.25 s caps input at 4 keys/s. A normal
    typist (6–8 keys/s) builds a backlog that keeps growing.
  - The closest shipped analog, the stage gantt (`views.stage_gantt`) at 196×62 on a 500-task
    board with 20 staged projects, already costs 0.10 s per frame on this machine. That leaves
    little room for the Plan's head, field rows and foot, before Textual's own layout and before
    the slower windows-latest runner.
    ```
    $ HOME=$(mktemp -d) python /tmp/e3p2-probe/perf_probe.py
    scope active: 20
    stage_gantt 196x62 seconds: [0.2729, 0.1022, 0.104, 0.103, 0.1022]
    60 rows x 196 cells Text build: 0.0075
    ```
  - `perf.rule` cites "the capture pad's LLR-5536 rule". LLR-5536.x are highlight rules
    (`REQUIREMENTS.md:1364-1370`), not a timing rule.
- **Proposed ruling:**
  1. *Restate LLR-5842.7.* When the text changes, the screen shows the reading of the **latest**
     text within one refresh after keys stop arriving. Redraws are coalesced (a dirty flag plus
     `call_after_refresh`). No keystroke is lost, because the field holds the text.
  2. *Cache.* The board rows and solo-slot rows are cached per axis `(start, k, w)`.
  3. *Restate LLR-5842.8.* A burst of 20 keys sent with no pause on the `perf` board ends on the
     final text's frame within 1.0 s, and one key's repaint is ≤ 0.10 s, second fastest of 5, on
     Linux. E5 records the windows-latest figure.
  4. Fix the citation.

### E3-P2-10 — MAJOR · design-gap — other boards are read through `board_lanes`/`peek_board`: each file is read twice, and a FIFO is opened
- **Where:** graph `readable_boards → board_lanes` (`graph-P2.cw.md:313-319`, `:444`), LLR-5844.2
  (`:509-516`, "reads each other active board at most once"), and LLR-5844.3.
- **Evidence:**
  - `board_lanes` (`app.py:990-1018`) reads another board through `peek_board`
    (`boards.py:625-642`). That function reads the file to check it, then reads it again in
    `Board.load`. Run:
    ```
    $ HOME=$(mktemp -d) python /tmp/e3p2-probe/peek_probe.py
    peek_board reads of the file: 2
    read_board_quiet reads of the file: 1
    ```
    The graph's own design therefore fails TC-6827's "at most once".
  - `peek_board` checks only `exists()`. A registry path that is a FIFO or a device would block, or
    read without end, when the Plan opens. Canon LLR-5733.6 / R-E5-7 forbids this for the start
    notice, and incG4's `read_board_quiet` (`app.py:1024-1035`) is the no-write, regular-file-only
    reader that exists for it.
  - P0's live groups use that reader, so this batch would have two readers for "another board".
  - Accuracy note: `peek_board` writes no `.corrupt` sidecar, because it filters unparseable files
    before `Board.load`.
- **Proposed ruling:**
  1. `readable_boards` reads other boards with `read_board_quiet`, the same reader P0 uses, and
     builds each board's calendar (I-P1-3). A `file missing` / `file unreadable` state counts as
     unreadable.
  2. Add a TC: a FIFO in the registry, then `p` opens the Plan with `copy.unreadable_one`.

### E3-P2-11 — MINOR · design-gap — the interface drifted after the E1 rulings (a second seat for P1's rules)
- **`solo_slots`.** Graph `solo_slots` (`:321-327`) and the "Solo slots" definition (`:94-96`)
  restate P1's `busy_solo` (I-P1-4, `incP1/01-requirements.md:543-550`). Use P1's.
- **The wait label.** LLR-5843.5 (`:489-495`) and graph `wait_rows` name the blocker "by
  overlap". P1 gives `Row.behind` (I-P1-5, `:527-532`; when several intervals overlap, the
  blocker is the one ending last). Use `Row.behind`.
- **`plan_records`.** LLR-5848.1 and the graph call `plan_records(schedule, project_id)`. The
  ruling is `(schedule, project_id, phase)` (I-P1-6), and P1's own text still says
  `(list[Stage], …)` while I-P1-6 says `list[dict]`. Pin `list[dict]` and the phase as
  `board.phases[0]`.
- **`readable_boards`.** It returns `(name, board)` pairs. I-P1-3 needs triples with each board's
  calendar.

### E3-P2-12 — MINOR · design-gap — stored names that hold a newline or tab break the rows
- **Where:** LLR-5846.3 (`:619-629`) covers markup and wide glyphs only.
- **Evidence:**
  - The load door's `clean_strings` (`models.py:543`) removes ESC but keeps `\t` and `\n` in
    project names, from the board file and from a teammate's `team.json`.
  - A `Static` given such a name paints it two rows tall and expands the tab. Run:
    ```
    row height: 2
    0 '▾ Acme\x1b[2J                               '
    1 'X       Y ┣━━┫                          '
    ```
    The ESC in this probe is not reachable from a file, because the load door strips it. The
    newline and the tab are.
  - The stage gantt already solved this with `views._plain_line` / `_literal_cell` (E3-G3-9,
    `views.py:4105-4120`).
- **Proposed ruling:**
  1. LLR-5846.3 requires `_plain_line` (controls removed, tab and newline read as one space)
     before the cell cut, for project names, board names, busy labels and `Finished.project`.
  2. Add a payload: a project `Acme\nX\tY` on another board.

### E3-P2-13 — MINOR · design-gap — the Plan's own clock interval breaks the "one shared clock" convention
- **Where:** R-E1-P2-10 (`e1-notes.md:21`), and graph `on_mount` ("a 1 s interval").
- **Evidence:** `app.py:82` and `:3496` say "ONE shared clock interval for the whole app (never
  per-widget)". `ribbon.py:5-6` calls it a pitfall. Also, the Plan's TODAY stays the opening day
  after midnight: `_tick` refreshes only the main view (`app.py:3937-3942`).
- **Proposed ruling (conductor):**
  1. The shared `_tick` also updates `self.screen.query("#ribbon")` when the top screen has one.
     P0 already edits `_tick` (P0 slice row 20).
  2. The Plan runs no interval, and re-reads with the new TODAY at the date change.

### E3-P2-14 — MINOR · design-gap — keep does not re-check the project
- **Where:** LLR-5848.1 (`:663-671`).
- **Evidence:** while the Plan is open, the team-sync timer (`app.py:3850-3860`, through
  `apply_config_to_board`) can replace, archive, delete or add stages to the planned project.
- **Proposed ruling:** if at `ctrl+s` the project is missing, archived or has stages, keep
  nothing, show a notice (a new `copy` key, or `refuse_has_stages`), and leave the Plan open.

### E3-P2-15 — MINOR · design-gap — three undo edges are unstated
- **Where:** LLR-5850.2 and LLR-5850.3 (`:738-762`).
- **Proposed ruling, edge by edge:**
  1. *Nothing left to remove.* When none of the entry's ids is still present, and no due date to
     restore (E3-P2-1), the entry is stale: skip it with no write, as the shipped `created` branch
     does (`app.py:5459-5463`).
  2. *Undo in a lens.* `u` pressed in a lens works on `_real_board()` and recomposes the lens, as
     the shipped undo does (`app.py:5437-5444`).
  3. *Project deleted after the keep.* `Board.delete_project` turns the kept tasks into Inbox tasks
     (`models.py:1819-1825`). LLR-5850.3's skip leaves them there, and the requirement should say
     so.

### E3-P2-16 — MINOR · design-gap — no rule for screens under 80×24
- **Where:** the width tiers (`:100-102`), LLR-5841.1/.3, and graph `plan_widths` ("at least 10").
- **Evidence:** below 80 columns the gantt field reaches 10 or less, and the rows exceed the width.
  Below 16 rows the foot's row count goes negative. A herdr split can produce such a pane. Shipped
  views clamp (`views.py:85`, `:837`).
- **Proposed ruling:** below 80×24 the Plan keeps the 80-tier columns, with a gantt field of at
  least 10, foot rows of at least 0, and the terminal clipping the rest. It never raises. Add a TC
  at 60×16.

### E3-P2-17 — MINOR · impl — LLR-5844.2 promises more than the Plan controls
- **Where:** LLR-5844.2 (`:509-516`), "read no board file and write no file while open".
- **Evidence:** in team mode the sync timer keeps reading `team.json` and saving the board while
  the Plan is open. P0 re-reads the other boards at the date change.
- **Proposed ruling:** scope it to "the Plan's own code path". The spy test runs without team mode.

### E3-P2-18 — MINOR · impl — the `p`→`Q` test inventory misses one press
- **Missed:** `tests/test_emoji_picker.py:214` presses `p` and expects a `ProjectModal`. It is not
  in `e1-notes.md` §4.
- **Checked and unaffected:** `test_report_export_app.py:311` and `:330` (`p` is the `H` dialog's
  scope key) and `test_gantt_link.py:246` (`p` typed into the link filter).

### E3-P2-19 — MINOR · impl — the test cases need four corrections
1. **LLR-5851.2/3** (HLR-1603 visibility) is a layer-0 row marked `full`. Visibility needs the
   painted modal, so it should be a pilot.
2. **Add the arm where the line grows.** Run with P2's seat rows patched in (the gantt view, `?`):
   ```
   before: 110x24 inner=97 global_rows=2 visible=True · 118x30 inner=103 rows=2
   after:  110x24 inner=97 global_rows=3 visible=True · 112x24 inner=99 rows=3 visible=True
           80x24 inner=69 rows=4 visible=True (unchanged) · 118x30 rows=2 (unchanged)
   ```
   HLR-1603 holds. Add a 110×24 arm, where the line grows from 2 to 3 rows.
3. **Fix the wording.** "Every other node … skips RED" contradicts "every node fails RED on its
   own". A skip is not RED.
4. **Add TC rows for the new requirements** of E3-P2-1, -2, -4, -7 and -8.

The other full/partial marks were re-checked and stand: LLR-5842.9 and LLR-5845.7 at layer 0 are
the routes those requirements name.

### E3-P2-20 — MINOR · design-gap — P0's hints promise `y` on the Plan, where `y` types into the field
- **Where:** the P0/P2 seam, I-P0-3.
- **Evidence:**
  - P0 paints the toast row as `▌ … · y ` and the counter as `… y notices` on every screen
    (`incP0/01-requirements.md:84-94`, LLR-5803.2).
  - On the Plan, `y` types a letter (P0 LLR-5808.3, `:572-577`).
- **Proposed ruling (conductor / P0):** drop the `· y` suffix and the `y notices` part on a screen
  where `y` does not open the tray, or accept the gap and tell the owner.

### E3-P2-21 — MINOR · impl — small text fixes
1. The §7 table (`:912`) says `|` is shifted on latam. It is the unshifted key left of `1`.
2. LLR-5850.4 is listed before LLR-5850.3.
3. LLR-5847.3 should name the draft key exactly: `str(self.board.path)` as the app holds it, the
   same string the `esc` and `p` paths use.

---

## Engine-dependent requirements (values from the P1 mirror, regenerated after E3-P2-6)

**Thresholds that depend on P1's dates, sizes, sources, waits or messages:**
- **The frame:** LLR-5841.4 (`scroll.end_chips`), LLR-5841.5 (`axis.*`; the `▼` cell follows the
  shipped date reading, but the axis comes from P1's rows), LLR-5841.7 (the glyph frames).
- **The bars:** LLR-5842.1 (chips, fills, end chips, cells), LLR-5842.2 (`~5d !`, the `┄` run from
  the wait), LLR-5842.3 (the task run on Diseño's cells), LLR-5842.4 (the guide cells),
  LLR-5842.5 (P1's problem text), LLR-5842.6 (`57wd`, `Mar 9`), LLR-5842.7 (`scenarios.live`:
  partial words through P1's word rule and ladder).
- **The words:** LLR-5843.2, .3, .4, .5 (header, read-back, verdict, wait rows).
- **The foot:** LLR-5844.1 (sources, medians, basis order, board range), LLR-5844.3 (the sizes),
  LLR-5844.4 (the label format), LLR-5844.6 (the overflow `<N>` depends on the count of WHERE
  rows).
- **The keys:** LLR-5845.2 (`sizekey.header_right`).
- **Edge text:** LLR-5846.4 (P1's behaviour near the calendar's ends).
- **Keep and refusals:** LLR-5848.1 (stage and task dates), LLR-5848.4 (`plan finish` in the
  outcome), LLR-5849.1 (P1's message), LLR-5849.3 (unreachable, E3-P2-7).
- **Colour:** LLR-5852.1/.2 (the cell positions of the accent and the marks).

**Independent of the engine:** LLR-5840.*, LLR-5841.1–.3, .6, LLR-5843.1, LLR-5844.2, .5, .7,
LLR-5845.1, .3–.7, LLR-5846.1–.3, LLR-5847.*, LLR-5848.2, .3, .5, .6, LLR-5849.2, .4,
LLR-5850.*, LLR-5851.*.

## The `p`/`Q` move — inventory as reviewed

| Surface | What changes | Covered by |
|---|---|---|
| Seat | `keymap.py:180`; `Q` is unbound today (checked: no `Q` binding in `taskboard/`) | LLR-5851.2 |
| `?` help | the pinned line; HLR-1603 holds (run above) | LLR-5851.2; add the 110×24 arm (E3-P2-19) |
| README | the row is gone on main; the guards are red on main | E3-P2-3 |
| In-app text | `views.py:2016`, `:7503`, `modals.py:2034` | E3-P2-4 |
| Tests that press `p` | `e1-notes.md` §4 list, plus `test_emoji_picker.py:214` | E3-P2-18 |
| Law tests | `test_keymap.py:66` `GLOBAL_ACTIONS`; `test_project_tags.py:334` | listed by E1 |

`SEAT_ACTIONS` is derived from `KEYMAP` (`app.py:97`), so `plan` is held behind the home and the
other full screens with no hand-edit. `BOARD_ACTIONS` (`app.py:3137`) is a hand list that only
tests read. Adding `plan` to it is optional, for consistency.

## Checks run (no finding)

- **The board is written once.** `action_view` writes nothing (`app.py:5821-5834`). The keep's
  path in the graph has one `save_atomic` and no `add_task` or `history.append`. R-OWN-8-2's due
  date goes into the same write.
- **No cross-board undo.** The undo stack is cleared on a board switch (`app.py:3609`) and after a
  project move (`app.py:3295`), so a `plan` entry never meets another board's project with the
  same id.
- **Undo byte equality.** It is reachable: stages are written only when non-empty
  (`models.py:1546-1553`), so removing them all restores the bytes, given E3-P2-1's exact
  `due_before`.
- **I-P0-3.** P0's toast row is an overlay widget on the top screen, and its counter reads app
  state on any `StatusLine` (`incP0/e1-notes.md:86-89`, `:119-122`). The Plan's
  `Ribbon` + `StatusLine` composition satisfies it, so R-2 / IP-6 is resolved by P0's design. The
  remaining issues are E3-P2-13 and E3-P2-20.
- **The App query base.** `App._get_dom_base` returns `default_screen` (Textual 8.2.8,
  `app.py:941-943`), which confirms E1's reading.
- **Notice size.** P1's echoing message is `dates.refusal_notice`, which caps the echo at 32
  characters (`dates.py:114-126`). Every other P1 message is fixed text.

## Checks not run, and why

- **No run against P1's engine.** `compute_examples.py` was not run against `taskboard/plan.py`,
  which does not exist at 5ad0f21. The drift in E3-P2-6 comes from comparing the two increments'
  examples files.
- **No real Plan timing.** There is no code yet. The cost figure is a shipped analog on Linux;
  windows-latest was not measured.
- **No live key delivery.** Windows Terminal and kitty were not tested live. E1's `XTermParser`
  run (`e1-notes.md` §6.2) was relied on and not repeated.
- **Few suites run.** The branch's suites and law guards were not run. Only the README guards ran,
  on an origin/main snapshot, and they failed there (E3-P2-3).
- **Shots not viewed.** The round's PNGs, the `kept` shot among them, were not opened; the
  requirements text was used.
- **Keyboard layout.** The latam `|` claim (E3-P2-21) comes from layout knowledge, not a physical
  keyboard.
