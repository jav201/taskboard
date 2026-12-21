# E1/E2 notes — incR2, the metrics engine (batch 2026-12-18-batch-02)

Author: Claude (Opus 5.5), E1 + E2 for R2. Inputs read: `COMMISSION.md`, `interfaces.md`,
`e1-brief.md`, PLAN-A §"project postmortem metrics, as batch 9"
(`.dev-flow/2026-12-08-batch-01/PLAN-A.md:266`), batch 8's model records (`incP1/01-requirements.md`,
`examples/compute_examples.py`, `graph-baseline-P1.cw.md`, `graph-P1.cw.md`,
`02-test-cases-P1.md`, `e1-notes.md`, `00-e1-rulings.md`), the canon (`REQUIREMENTS.md`
HLR-5712/LLR-5712.1–.2, HLR-5822/LLR-5822.x, LLR-5823.6, LLR-4304.2), the code in scope
(`history.py`, `models.py` — `Project`, `Stage`, `Task`, `Board`, `project_stages`, `parse_iso`,
`board_calendar` —, `entries.py`, `plan.py`, `dates.py`, the FLOW view and the added list in
`views.py`), and R1's draft as it appeared during this work (`incR1/examples/compute_examples.py`
`KIND_KEYS`, read 19:51; `incR1/01-requirements.md` HLR-5922, read 19:58). The brief names
`CLAUDE.md`/`AGENTS.md` at the repository root: neither exists in this worktree or in the main
checkout; the law guards were read instead.

Deliverables: `01-requirements.md` (13 HLR, 59 LLR, 13 AT, 59 TC), `examples/compute_examples.py`
+ `examples/examples.json`, `graph-baseline-R2.cw.md`, `graph-R2.cw.md`, `02-test-cases-R2.md`
(95 rows), this file.

## E3 status (2026-12-19)

The rulings and interface changes below are E1's proposals. `00-e1-rulings.md` accepted them, and
`00-e3-rulings.md` (R-E3-B9-9..15 and the owner's verdict on the R3 round) amended them as
follows. `e3-corrections.md` lists every change by file and section.
- **R-E1-R2-3:** the alternative is taken. `plan.stage_days` is public, and `plan.py` is R2's
  second source file (R-E3-B9-12).
- **R-E1-R2-4 and Q-R2-1:** answered by the owner (R-OWN-9-2, «Hábiles en ambos»). The tray
  counts working days since R0b, so the conflict is gone; TC-7269 checks one count against the
  other.
- **R-E1-R2-7:** slips now cover a task's due, a stage's end and the project's own due,
  cascades included; a start change is never a slip (R-E3-B9-14).
- **R-E1-R2-8:** the p90 and the lead time are added (R-E3-B9-14), and an undone move cancels
  (E3-R2-5).
- **R-E1-R2-10:** the action log's first day is the earliest R1-era record (R-E3-B9-11). The
  note `no data — the history could not be read` is gone (R-E3-B9-13).
- **R-E1-R2-12:** `skipped_records` counts only records whose moment is out of reach. R1's reader
  skips and counts every damaged line, and R3 shows that count.
- **I-R2-1:** settled without a new field (R-E3-B9-10). Legacy lines keep `project` null, and
  R2 reconstructs a task's project per day from R1's `project` records.
- **I-R2-2:** accepted as R-E3-B9-6 (`status`, `project_date`). **I-R2-3:** amended by
  R-E3-B9-15. **I-R2-4:** withdrawn. **I-R2-5:** taken (R-E3-B9-12).

## Proposed rulings

- **R-E1-R2-1 — the closed project and its end day.** Closed = status `completed` or `cancelled`
  (the two closing values of `models.PROJECT_STATUSES`); `archived` hides a project and does not
  close it (an archived on-track project compiles as open). The engine compiles any project
  (interfaces: "closed or not"); `closed` only fixes the *end day*, the day open things are
  counted up to: the latest status change to a closing value (needs I-R2-2); else the project's
  last dated activity (stages' closed days, entries, its records), at most TODAY; else TODAY. An
  open project ends TODAY. Reason: counting an unresolved roadblock of a project closed in
  October up to today would grow every day after the close.
- **R-E1-R2-2 — one unit, two counts.** Every number is working days on the board's calendar
  (the brief). Two counts, each where it means something: an *elapsed* count (working days after
  a, through b: `workdays_between`) for the time between two events — days open, days without
  follow-up, slips, lead times — so a same-day event is 0; a *span* count (a through b, both
  ends, at least 1) for a stage's work, planned and actual, because that is the ladder's count
  (LLR-5822.1) and the two must compare.
- **R-E1-R2-3 — the actual days are the ladder's, by construction (US-5905).** `_ladder_days`
  calls the shipped `plan.finished_stages` over a one-project, one-stage view and takes its
  `days`; no second count exists, so they cannot drift. Cost: at most 32 calls per compile, each
  ≤ 261 days. Alternative left to the conductor: a public `plan.stage_days(stage, cal)` that
  `finished_stages` would call — cleaner, but it adds `plan.py` to R2's one-file budget. The
  stage the ladder leaves out gets no actual and a reason (`not done` … `over 260 working days`);
  the reason is a label read after the fact, never a second count.
- **R-E1-R2-4 — days without follow-up: batch 7's rule over a roadblock's life, in working days.**
  Note by note: the follow-up date in force after a note (the latest follow-up's `next`, else the
  roadblock's own — LLR-5712.1's choice), counted from that date to the next note's day (or the
  resolution, or the end day) when the note was written before it. At the end it equals the tray's
  silence for an open roadblock in kind, but the unit differs: the tray counts calendar days
  (LLR-5712.2), the compilation working days. Example: Portal Acme's open roadblock reads `9d
  silent` in the tray today and 2 working days to its close in the compilation
  (`shipped.acme_open_at_close`). **Conflict surfaced, not averaged** (engineering rule 7):
  working days chosen for the compilation (the brief, and a postmortem compares with plans made
  in working days); the tray is batch 7's and unchanged; Q-R2-1 asks the owner whether the tray
  should follow.
- **R-E1-R2-5 — the plan as first set.** A stage's planned start (end) is the first stored day in
  its records in order: a `stage_added`'s value, then each `stage_changed`'s `from` then `to`. A
  first record with a readable `from` therefore gives the value the stage had before the log saw
  it. With no record, the stored value (`planned_from` `stored`), which is also the first set
  when the stage never changed after the log began.
- **R-E1-R2-6 — start and the unforeseen.** The start day is the earliest stored stage start not
  after the end day (the stage that "started first"), else the project's `start_date`; the added
  day of a task is its latest move into the project that is not an undo, else its `created`,
  else its first birth record in file order (the `N` view's LLR-4304.2 rule); unforeseen means
  added strictly after the start day: a task written on the kickoff day is planned work. A task
  moved in after the start is unforeseen (it joined the project's scope late). Deleted tasks are
  gone from the board and are not counted.
- **R-E1-R2-7 — slips.** Due dates only (US-5904 "date slips"; a stage's overrun is the stages
  section). A slip moves the due later by at least one working day: a pull-in, a set from empty,
  a clear, and a Friday-to-Saturday move are not slips. An undo of a slip withdraws it (R1 marks
  undo records `"undo": true`): a mistaken move undone at once never happened.
- **R-E1-R2-8 — lead times.** The FLOW view's interval rule (a phase move opens a stay in its
  `to` phase; the task's next move closes it), in elapsed working days, with the Plan's median
  (LLR-5823.6, `plan._median`, reused: one median rule). FLOW itself counts calendar days with a
  `.5` median: **conflict surfaced**, FLOW unchanged, the compilation follows the Plan (it feeds
  the Plan's world, US-5905). Only the board's phases get rows; a stay in a phase the board no
  longer has (renamed, deleted) is counted in `left_out`, so no history text is painted as a
  phase name. `plan._median` is private: reused rather than copied; flagged for a rename if the
  conductor prefers.
- **R-E1-R2-9 — entries over time.** ISO weeks, Monday first, keyed `YYYY-Www` like FLOW; every
  week from the first to the last holding an entry, empty weeks zero, so a chart shows the gaps.
  Bounded by the reach window (at most 2,093 weeks; 1,999 timed).
- **R-E1-R2-10 — a partial history says so.** The action log began for the whole board, so the
  `since` of the stage and slip sections is the first day of a record with a text `kind` on the
  board (R1's era), and of the lead times the first phase move. A project that started before it
  reads `no data before <since>`; with no such record, `no data — the history holds no <what>
  yet`; with no readable history (`records` `None`), `no data — the history could not be read`.
  Days in notes are ISO (`YYYY-MM-DD`): the engine imports no view and no month table.
- **R-E1-R2-11 — reach.** Every day more than 7,320 days from TODAY (P1's "within reach",
  LLR-5112.8) is no day: a record with such a moment is skipped and counted; a stored day is read
  as none. The working-day index covers exactly that window, so no count can index past it
  (the `no_reach` mutant raises `IndexError`).
- **R-E1-R2-12 — what is skipped.** `skipped_records` counts the board's records the compilation
  could not read (not an object, no naive moment within reach, a `kind` not text, a kind it reads
  with a wrong field). A text kind it does not read (`blocked`, `deleted`, …) is ignored, not
  counted. `skipped_entries` counts the project's entries dated out of reach. R3 may add
  `history.read`'s own skipped count.
- **R-E1-R2-13 — texts as held.** Names, titles, entry texts and handles come back as the board
  holds them (markup kept; the loader already removes control characters from titles); R3
  paints them as plain text. Only `OwnerRow.label` and the notes and reasons are engine text.
- **R-E1-R2-14 — order.** Records are read by moment, ties by file order, so a reordered file
  compiles the same; rows are ordered by a rule of their own (slips by working days, then slips,
  then board order) so a tie never depends on the file.
- **R-E1-R2-15 — the owner label.** `@<handle>`, or `no owner` (a copy of
  `views.STAGE_OWNERLESS`, which the engine cannot import; TC-7232/2 pins the equality, as P1 did
  for the project form's notices).
- **R-E1-R2-16 — the bound.** 2,000 tasks, 32 stages, 1,000 entries and 50,000 records compile
  within 0.2 s, best of 3, on Linux and windows-latest. The reference engine takes 0.118–0.127 s
  on this machine: one pass over the records keeping only the project's, grouped by kind; a
  cumulative working-day index (two lookups per count); each stored day read once per compile.
  Windows CI is slower than this machine; if the margin proves thin there, the first lever is the
  record pass (about 40 ms of it).

## Proposed interface changes (`interfaces.md`; to the conductor, not made here)

- **I-R2-1 — the record shapes R2 reads (§R1→R2).** R2 reads R1's draft kinds as they stood on
  2026-12-18 (`KIND_KEYS`): phase moves (kind-less legacy line, or `kind` `phase` for an undo),
  `date` (`field` `due`/`start`), `project` (a task moved; `to` the new project), `stage_added`
  (`to` the stage object), `stage_changed` (`field` `start`/`end`/…), and `undo: true` on any
  record. One request to R1: **carry `project` on the kind-less phase line** (an extra key the
  legacy readers ignore) **and keep it in the every-kind view** (today R1's draft normalises a
  legacy line to `"project": null`). Without it, a task moved between projects counts its stays
  before the move in its new project (the rule falls back to the task's current project); with
  it, `Integrar pasarela de pagos`'s Backlog stay in Sitio Initech stays there
  (`mutants.by_current_project` shows the difference: Portal Acme's Backlog 11 stays, not 10).
  R2's kind table is one tuple, so a final rename costs one line.
- **I-R2-2 — record a project's status change (§R1→R2).** `{"kind": "status", "project",
  "from", "to", "at"}` when a project's status changes. Neither US-5902's list nor R1's draft
  (R-E1-R1-4 leaves a project's own fields out) records it. Without it, a closed project's end
  day is always its last activity (LLR-5930.4; Portal Acme would end 2026-12-10, its launch
  note, not 2026-12-11, the day it was marked completed). LLR-5930.3 stays valid and simply never
  fires. Owner of the decision: the conductor with R1.
- **I-R2-3 — the result shape (§R2→R3).** `compile_postmortem(board, records, project_id, cal,
  today) -> Postmortem | None` as pinned; `Postmortem` and its six sections field by field as
  `01-requirements.md` §Definitions lists them (`Stages`/`StageRow`, `Roadblocks`/`RoadblockRow`/
  `OwnerRow`, `EntryWeeks`/`WeekRow`, `Unforeseen`/`AddedRow`, `Slips`/`SlipRow`,
  `Phases`/`PhaseRow`), each section with its `notes`; `None` for an unknown project.
- **I-R2-4 — `records=None` means "the history could not be read" (§R2→R3).** R3 calls
  `history.read(board.path, every_kind=True)` (R1's HLR-5922) and passes `None` when it raises,
  as the added list guards its read (LLR-4304.12); the sections fed by the history then say so.
  R3 passes `models.board_calendar(board)` and `date.today()`.
- **I-R2-5 (optional) — `plan.stage_days(stage, cal) -> int | None`.** Only if the conductor
  prefers it to R-E1-R2-3's one-stage view; it would put `plan.py` in R2's file list (an
  extraction with no behaviour change, guarded by batch 8's ladder tests).

## Open questions for the owner

- **Q-R2-1 (R-E1-R2-4)** — *answered at E1 (`00-e1-rulings.md` R-OWN-9-2, «Hábiles en ambos»): working days in both.* — In the postmortem, «días sin seguimiento» and «días abierto» count
  working days on the board's calendar (as the brief and the Plan do). The tray and the stage
  strip count calendar days (`9d silent` today for a roadblock the postmortem shows as 2 working
  days to its close). Proposed answer: keep working days in the postmortem and label the unit;
  whether the tray should also move to working days is a backlog item, not this batch.

Questions the conductor answers, not the owner: I-R2-1 (R1's `project` on phase lines) and I-R2-2
(the status record).

## Split

Not needed: 72 requirements (13 HLR + 59 LLR), under the ~80 bound. The slice is one new file
(14 slice units, 27 graph nodes), so the card's split by file ownership does not apply; if E3
wants two builders, the seam is `_read` + `_Workdays` + `compile_postmortem` (one group) against
the six section functions (another), which share only the shapes of `_read`'s output.

## Checks run

1. **Examples.** `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python
   .dev-flow/2026-12-18-batch-02/incR2/examples/compute_examples.py` from the worktree root:

   ```
   reference timings (not stored): perf 0.123 s; wide 0.043 s
   wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR2/examples/examples.json
   ```

   Over the runs of this session the load case took 0.118–0.127 s and the wide case 0.040–0.044 s
   (threshold 0.2 s each). The script asserts, before writing: the agreement with the ladder (0
   mismatches), the index against `dates.workdays_between` (0 of 852), and that the fixture
   rebuilt from `fixture.board_json` by `Board.load` compiles the same (`round_trip_equal`).
   A first fixture held a title with an ESC byte in memory; the loader removes it, so every
   example now compiles the loaded board and `texts.in_memory_title` keeps the in-memory case.
2. **Every value quoted in `01-requirements.md` against `examples.json`:** a script compared 48
   quoted facts (planned/actual/deltas, the four roadblocks, owners, weeks, unforeseen, slips,
   lead times, notes, since days, skipped cases, end days, start days, the mutants' values):
   `48 checked 48 ok`.
3. **Negative controls computed, not argued:** `mutants` holds the result of 23 rule flips run
   through the reference engine (e.g. `actual_to_end` 10 vs 11, `undo_ignored` `a07` 2 / 9,
   `no_reach` raises `IndexError`); each LLR's *NC* names its key.
4. **Lint, baseline:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-R2.cw.md`

   ```
   not read=0 nodes=15 entities=3 edges=13
   ```
5. **Lint, prototype:** `… codewire_lint.py graph-R2.cw.md`

   ```
   not read=0 nodes=27 entities=9 edges=56
   ```
6. **Earlier graph against the code (E2 extraction, not a gate).** Throwaway clone
   `/tmp/r2-cw-KDTC/clone` (`git clone --no-hardlinks` of this worktree at `489c32c`; the worktree
   untouched), marked with batch 8's `incP1/graph-P1.cw.md` layered under
   `graph-baseline-R2.cw.md`: `25 marks written, 9 nodes without code, 2 nodes replaced by a
   later graph: finished_stages, _median` (the 9: dataclasses and classes the marker cannot mark,
   and `set_task_phase`, a method). Extraction `--path taskboard/plan.py`: `marks=13
   graph_nodes=34 calls=8 findings=26 parse_failures=0` — no contract drift in the reused seats:
   one input finding (`finished_stages` takes `object` boards in code, `Board` in the graph: an
   annotation, same contract) and one output finding (`models.Task` vs `Task`: spelling). The
   only real call R2 relies on, `finished_stages ──▶ _real_days`, is there. `--path
   taskboard/entries.py`: `marks=2 … findings=35` (2 unannotated `project` parameters; real call
   `open_roadblocks ──▶ project_entries`); `--path taskboard/history.py`: one "call" `read ──▶
   append` that is `records.append` resolved by name — a false positive of the name-based
   resolver. Ruling: the baseline describes the code; nothing to update before designing.
7. **trace_check:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/.claude/skills/dev-flow/trace_check.py --req
   .dev-flow/2026-12-18-batch-02/incR2/01-requirements.md --base 489c32c --src taskboard`

   ```
   trace_check: 2 US, 72 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 68 gap(s)
   ```

   67 TEST + 1 EVID, the expected mid-batch gaps; US, CASE and SLICE are 0. HLR-5934, HLR-5937,
   HLR-5939, HLR-5941 and LLR-5933.3 show no TEST gap only because they name canon ids
   (LLR-5712.2, LLR-4304.2, LLR-5823.6, LLR-5729.4, TC-6726…) that batch 7 and 8 tests name:
   they have no test of their own yet (E4).
8. **Purity of the import closure.** `HOME=$(mktemp -d) … python -c "import taskboard.plan,
   taskboard.entries; …"` → `['taskboard', 'taskboard.boards', 'taskboard.dates',
   'taskboard.entries', 'taskboard.history', 'taskboard.models', 'taskboard.people',
   'taskboard.plan', 'taskboard.suggest']`: no Textual, app or views, so `postmortem.py` can
   import `plan` and `entries`. `entries.mon_d`/`day_label` import `views` lazily and are not
   used (hence ISO days in the notes).
9. **R1's shapes read, not written.** R1's folder was empty when E1 began; its draft appeared at
   19:45–19:58 and the reference engine, the fixture, the definitions and the graph were
   realigned to it (kinds `project`, `stage_added`, `stage_changed`, field `due`, `undo`,
   legacy phase lines; R1's every-kind view gives a legacy line `"project": null`, which R2 reads
   as "the task's current project"). Nothing was written under `incR1/`. If R1's final names
   differ, the table `KINDS` and `DUE` change; the requirements' examples do not.
10. **Law guards in view.** `postmortem.py`'s literals are English (`test_english.py`); it paints
    nothing (`test_markup_*`); no key (`test_keymap.py`, `test_readme.py`); no test binds an
    unread name (`test_hygiene.py`). No re-baseline is needed for R2.
