# E3 review — incR2, the metrics engine (batch 2026-12-18-batch-02)

Reviewer: Claude (Opus 5.5), E3, design and security lens, one round. No code exists; the
reference engine `incR2/examples/compute_examples.py` stands in for it.

**Inputs read:** `COMMISSION.md`, `interfaces.md` (amended at E1), `00-e1-rulings.md`; `incR2/`
(`01-requirements.md`, `e1-notes.md`, both graphs, `02-test-cases-R2.md`, `examples/`);
`incR1/01-requirements.md` and `incR1/e1-notes.md` (the record table, the reader);
`incR0/01-requirements.md` (the tray rows); the product code (`plan.py`, `entries.py`,
`models.py`, `dates.py`, `plan_view.py`, `tests/plan_fixture.py`, `.github/workflows/ci.yml`);
`REQUIREMENTS.md` (LLR-5712.x, LLR-5848.x); the R3 round
(`/home/javierg/github/taskboard/prototypes/postmortem/round.html` and its throwaway engine
`common.py`).

**Result: 16 findings — 1 BLOCKER, 7 MAJOR, 8 MINOR.**

What the requirements get right, checked by run: the actual days agree with the Plan's ladder on
every stage (19 stages, 0 mismatches), and the import closure is pure.

The three findings that matter most:
- **E3-R2-1 (BLOCKER).** R3 will pass the records of R1's every-kind reader. That reader turns
  every legacy line into a `phase` kind line, so «the action log's first day» collapses to the
  first phase move. A partial history then reads as whole. The tests feed a record shape R1
  never produces, so they pass anyway.
- **E3-R2-3 (MAJOR).** The binding ruling I-R2-5 is not applied. LLR-5933.3 still says
  `plan.py` does not change, and its test TC-7223/1 fails on CI's shallow checkout (exit 128).
- **E3-R2-8 (MAJOR).** The result shape lacks fields that variant A, variant B and the H section
  draw. Each of these fields needs a working-day count, and R3 must not redo that count.

---

## Findings

### E3-R2-1 — BLOCKER · design-gap — «the action log's first day» under R1's every-kind view

- **Where:**
  - Definitions, «The action log's first day» (`01-requirements.md:109-111`);
  - LLR-5940.1 and LLR-5940.2 (`:673-685`);
  - graph `_read` (`graph-R2.cw.md:97-105`: «`since` `log` the earliest day of a record with a
    text `kind`»);
  - the reference engine, `compute_examples.py:217` (`if "kind" in r:`).
- **Evidence:**
  - R2's caller reads with `history.read(board_path, every_kind=True)` (`01-requirements.md:55-56`,
    `:859-861`).
  - R1's LLR-5922.1 (`incR1/01-requirements.md:674-680`) returns a legacy line from that view as
    `{"kind": "phase", "task", "project": null, "from", "to", "at"}`. Every phase move therefore
    carries a text `kind`.
  - The fixture's records (`fixture.history_jsonl`) are kind-less legacy lines that also carry
    `project`, for example `{"task": "a01", "from": null, "to": "Backlog", "project": "p-acme", …}`.
    R1 never writes that shape: LLR-5910.3, whose NC is «add `project` to the legacy line:
    TC-4305's exact dict differs». R1's reader never returns it either.
  - Run (probe A, below): the same history fed in R1's every-kind shape gives

    ```
    p-app fixture : stages.since 2026-09-01 stages.notes ('no data before 2026-09-01',) slips.notes ('no data before 2026-09-01',)
    p-app R1 view : stages.since 2026-05-25 stages.notes () slips.notes ()
    ```
- **Effect:**
  - In the app, App móvil's stage and slip sections claim complete data for a project that
    started before the log. That is the opposite of HLR-5940.
  - Every AT and TC fed by `fixture.history_jsonl` passes while the real route is wrong.
- **Proposed ruling (R2 only; no change to R1):**
  1. Define an *R1-era record* as a record whose text `kind` is not `phase`, or a `phase` record
     carrying `"undo": true`. This works because R1 writes every other phase change as a legacy
     line (LLR-5910.3, LLR-5916.2).
     - The action log's first day is the earliest R1-era record.
     - A kind-less line still reads as legacy.
     - Rewrite the Definitions entry, LLR-5940.1 (statement and NC) and the graph's `_read`
       text.
  2. The fixture drops `project` from its legacy lines, as R1 writes them. The ATs compile the
     records in both shapes: the file's kind-less lines, and R1's every-kind view (legacy as
     `phase` with `project` null). The two must compile to the same result.
  3. Add a route TC, runnable once R1 has landed (R1 builds first):
     - write `fixture.history_jsonl` to `tmp_path/history.jsonl`;
     - read it with `history.read(board_path, every_kind=True)`;
     - compile;
     - expect `app.stages.notes == ["no data before 2026-09-01"]`.

### E3-R2-2 — MAJOR · design-gap — which project a project-less phase move belongs to

- **Where:** LLR-5931.3 (`01-requirements.md:392-400`); graph `_belongs` (`graph-R2.cw.md:89-95`).
- **Evidence:**
  - I-R2-1 asked R1 to write `project` on the legacy line. R1 refused (R-E1-R1-2,
    `incR1/e1-notes.md:27`; LLR-5910.3).
  - The ruling R-E1-B9-5 reads «R2 reads R1's kinds as R1 has them now»
    (`00-e1-rulings.md:46`).
  - LLR-5931.3's threshold (`Backlog` count 10) depends on `"project": "p-initech"` on a09's
    legacy birth line.
  - Probe A, in R1's shape:

    ```
    p-acme fixture : phases [('Backlog', 10, 9, 63, 0), …]
    p-acme R1 view : phases [('Backlog', 11, 13, 63, 0), …]
    ```

    The Backlog median moves from 9 to 13.
- **Proposed ruling:** a phase move or date change with `project` absent or null belongs to the
  project its task was in at that moment, read from the task's own `project` records:
  - before its first such record: that record's `from`;
  - after a record: that record's `to`;
  - with no such record: the task's current project.

  Two consequences:
  - `_fields_read` for `project` also checks that `from` is null or text.
  - The threshold stays at Backlog 10 in R1's shape, and the NC stays
    `mutants.by_current_project` (11).

  Fallback, if the conductor prefers removal: keep the current-project rule, set the threshold to
  11 and add a note. Not recommended, because medians move.

### E3-R2-3 — MAJOR · design-gap — I-R2-5 not applied; TC-7223/1 fails on CI

- **Where:**
  - LLR-5933.3 (`01-requirements.md:488-493`);
  - §6, the `plan.py` row «reused, unchanged» (`:813`) and the count (`:818-823`);
  - §8;
  - graph `_ladder_days` (`graph-R2.cw.md:136-143`) and the «Reused seats … unchanged» note
    (`:14-18`);
  - `02-test-cases-R2.md`, row `LLR-5933.3/1`.
- **Evidence:**
  - `00-e1-rulings.md:50` and `interfaces.md:57`: «`plan.stage_days` becomes public; R2 owns the
    edit in `plan.py`».
  - TC-7223/1 runs `git diff --quiet 489c32c -- taskboard/plan.py`. CI checks out with
    `actions/checkout@v4` at the default depth (`.github/workflows/ci.yml:42`). A depth-1 clone of
    this branch:

    ```
    fatal: bad revision '489c32c'
    exit=128
    ```

  - Once merged, the test would also pin `plan.py` against every later batch.
- **Proposed ruling:**
  - **LLR-5933.3 rewritten:** «The system shall count a finished stage's working days through one
    public `plan.stage_days(stage, cal) -> int | None` that `plan.finished_stages` calls for each
    stage (`None` for a stage the ladder leaves out), so the ladder and the compilation read one
    count.»
    - Threshold: batch 8's ladder suite stays green, and `finished_stages` days equal
      `stage_days` for every fixture stage (19 stages, 11 days).
    - NC: a second count in `postmortem.py`.
  - `_ladder_days` becomes a call to `plan.stage_days`; the one-stage `SimpleNamespace` view goes.
  - Withdraw TC-7223/1.
  - §6 and §8 list two source files.
  - Optional, the conductor's choice: make `plan._median` public in the same edit (R-E1-R2-8
    flags it).

### E3-R2-4 — MAJOR · design-gap — the project's own due slips (R-E1-B9-3) are not compiled

- **Where:** HLR-5938 and LLR-5938.1 (`01-requirements.md:258-267`, `:615-622`); R-E1-R2-7
  (`e1-notes.md:66-69`); the kind table (§6 row 1; `graph-R2.cw.md:262`).
- **Evidence:**
  - `00-e1-rulings.md:38-40`: «The postmortem round shows "the project's due 2× (+8 wd)" as a date
    slip, so R1 records a project's own start and due changes as R1 kinds».
  - `round.html#decisiones`: «El número que importa es el del proyecto».
  - The prototype's engine groups a `project due` slip (`common.py:766-782`).
  - R2 has no kind and no field for it.
  - **Dependency:** R1's every-kind view skips and counts any kind missing from its table
    (LLR-5922.2, `incR1/01-requirements.md:681-684`). Until R1's corrector adds `status` and the
    project-date kind, neither reaches R2. Without `status`, the end day falls back to the last
    activity with no note.
- **Proposed ruling:**
  - Add R1's project-date kind (the name R1's corrector pins; field `due`) to `KINDS`.
  - `Slips` gains `project_slips`, `project_days`, `project_first_due` and `project_due`, under
    the rules of LLR-5938.1, .3 and .5: later by at least 1 working day, and an undo withdraws the
    slip.
  - One new LLR, with an example that reproduces the round's «2× (+8 wd)».
  - Changes to the project's start are not slips.
  - The route TC of E3-R2-1 covers a `status` record and a project due change through R1's
    reader.

### E3-R2-5 — MAJOR · design-gap — an undone phase move splits a stay

- **Where:**
  - LLR-5931.2's threshold (`01-requirements.md:383-391`: «`hostil` `Doing` 1 stay of 0 closed by
    the undo's `phase` line»);
  - LLR-5939.1;
  - graph `_phases` (`graph-R2.cw.md:241-248`);
  - `compute_examples.py:690`.
- **Evidence:**
  - R1 writes `u`'s phase change as a `phase` line with `undo: true` (LLR-5916.2).
  - R2 withdraws an undone slip (LLR-5938.5; R-E1-R2-7: «a mistaken move undone at once never
    happened»). It reads an undone phase move, however, as two real moves.
  - Probe 2: one mistaken `]` on a07 (Doing → Revisión, 2026-11-10), then `u` a minute later:

    ```
    acme phases, fixture       : {'Doing': (10, 7, 22), 'Revisión': (5, 4, 5), …}
    acme phases, move + its undo: {'Doing': (11, 6, 22), 'Revisión': (6, 3, 5), …}
    ```

    One undo shifts two medians.
- **Proposed ruling:** new LLR-5939.4 (Event): «When a phase move carries `"undo": true`, the
  system shall withdraw the task's latest phase move whose `from` and `to` are its `to` and
  `from`, so the stay it closed continues.»
  - This is the slip rule applied to stays.
  - LLR-5931.2's `hostil` threshold changes: the Doing row goes and the Backlog stay stays open.
  - NC: the probe's numbers.

### E3-R2-6 — MAJOR · design-gap — `records=None` can never reach R2

- **Where:** I-R2-4 (`00-e1-rulings.md:49`, `interfaces.md:59`); `01-requirements.md:55-58`
  (§1 Not in) and `:859-862` (seams); LLR-5931.7.
- **Evidence:**
  - R3 is told to pass `None` «when that read raises `OSError`, `ValueError` or
    `RecursionError`».
  - R1's reader never raises: HLR-5920. LLR-5920.2 (`incR1/01-requirements.md:620-623`) returns
    `([], 1)` for a file that cannot be opened.
  - The note `no data — the history could not be read` is therefore dead code in the app. An
    unreadable or locked file reads «the history holds no stage changes yet», which is the wrong
    message.
- **Proposed ruling:** reword I-R2-4.
  - R3 passes `None` when `history.read(path, every_kind=True)` returns no record and a skipped
    count of 1 or more; otherwise it passes the records.
  - R3 shows the reader's skipped count beside `skipped_records` (R-E1-R2-12).
  - No change to R2's code. Update §1, the seams section and R3's brief.

### E3-R2-7 — MAJOR · design-gap — the metric definitions differ from the round the owner is judging

- **Where:** HLR-5932, HLR-5934, HLR-5937, HLR-5938 and HLR-5939, against `round.html#igual` and
  `#decisiones`, and the round's engine (`common.py:665-848`). The round says «Ningún número está
  escrito a mano». Its numbers come from a throwaway engine whose rules differ from R2's.

| metric | the round | R2 | decided by |
|---|---|---|---|
| plan baseline | the `plan_kept` record, else the first `from`, else stored | first set: `stage_added` (the keep writes it, LLR-5848.1 and R1's LLR-5913.1), then `from`/`to`, else stored | equivalent; no change |
| stage actual | from the day it became active to its closed day | stored start through closed day, the ladder's count | US-5905 decides for R2; **the round's text is wrong; tell the owner** |
| over-run | duration against duration, plus «started N wd late» | duration against duration; no start shift | the shape (E3-R2-8) |
| unforeseen | `created` after the plan was kept, plus their work days | added after the start day (the earliest stage start) | US-5904's words («after the start») decide for R2; tell the owner |
| date slips | stage end, task due and project due; cascades count | task due only; cascades count | project due: R-E1-B9-3 (E3-R2-4); **stage end: open** |
| days without follow-up | working days after `next`, through the day before the next note | through the day the next note was written, which is the tray's count that day (LLR-5712.2) | R2 (the tray's rule); the round's numbers are one lower per interval |
| phase times | median and p90 per phase; lead time Next → Done | median, max and open stays; no lead time | **open** (owner's question 6) |
| owner order | by days open | by count, then by days open | R2; minor |

- **Proposed ruling:**
  - Before R3's E1, the conductor puts one line per divergence next to the owner's verdict on the
    round.
  - Where a story or a ruling decides a row, R2's definition stands.
  - The two open rows (stage-end slips; p90 and the lead time) are decided with the verdict. Each
    either becomes an R2 amendment before E4 builds `Slips` and `Phases`, or is explicitly left
    out.
  - The other sections of R2 can build now.

### E3-R2-8 — MAJOR · design-gap — the result shape is not complete for variant A, variant B and the H section

- **Where:** the Definitions entry «Result» (`01-requirements.md:128-142`); the graph's entities
  (`graph-R2.cw.md:268-294`). Compared against what the round draws (`round.html`; the
  prototype's types `common.py:528-633`; the H mock `html_section.py:53-280`).

| # | what R3 draws | where | in R2? | proposed |
|---|---|---|---|---|
| 1 | the project's plan against actual («+8 wd past the plan · 10 → 13») | B's first tile; H's first tile; A's header | no | `Postmortem.planned_days` (the first planned start through the last planned end), `actual_days` (start day through end day), `delta` |
| 2 | «started 8 wd late» | A, H | no | `StageRow.start_shift`: signed working days from the planned start to the stored start |
| 3 | an active stage «so far» in an open project («MVP … ya se pasó 5 días») | A (App móvil) | no; `why` = `not done` | `StageRow.so_far`: start through end day for an active stage, kept apart from `actual_days`, which stays the ladder's (US-5905) |
| 4 | each roadblock's life: ▲ opened, • follow-up, ┄ silence, ✓ resolved | A, B's detail view | only the totals | `RoadblockRow.followups` (the days of the counted notes) and `silent` (the spans as day pairs); the note-by-note pass already computes both |
| 5 | the slip chain ◇ → ◆◆◆ («3 cambios, +10 wd») | A, H | first due and current due only | `SlipRow.values` (the stored days in order); a scope (task, stage end, project) per E3-R2-4 and E3-R2-7 |
| 6 | «los días hábiles de trabajo que agregaron» | H's table | no | **drop**: not in the owner's words. The stage of an added task R3 reads from the board |
| 7 | p90 and the lead time | A, B, H | no | after the verdict (E3-R2-7) |
| 8 | tile totals (roadblocks, days open, silent days, slips, entries) | B, H | derivable by summing | none |

- **Proposed ruling:**
  - Add rows 1–5 now, each with an LLR and an example. Every one needs a working-day count, and
    the view and H must show the same compilation (US-5907), so the count belongs in R2 and R3
    must not redo it.
  - Drop row 6.
  - Row 7 follows E3-R2-7.
  - About 8 LLRs more; R2 stays near the ~80 bound.

### E3-R2-9 — MINOR · design-gap — the owner's answer R-OWN-9-2 is not reflected

- **Where:** `01-requirements.md:61-63` («the tray's «no follow-up» in calendar days … unchanged»);
  §Amended canon (`:840-843`); `e1-notes.md` Q-R2-1, still marked open.
- **Evidence:** the owner chose «Hábiles en ambos». The tray moves to working days (R0b).
- **Proposed ruling:**
  - Update both texts.
  - Add one cross-check TC, once R0b has landed: for an open roadblock of an open project (end
    day = TODAY, Initech's `i01`), R2's last silent interval equals R0b's working-day tray count.
    Both use `models.board_calendar`.

### E3-R2-10 — MINOR · impl — `StageRow.start` and `closed` are not bounded to the reach window

- **Where:** LLR-5941.2 (`01-requirements.md:704-709`: a stage's start, end or closed day out of
  reach reads as no day); `compute_examples.py:522` (`models.parse_iso(s.start)`, unbounded).
- **Evidence:** `examples.json` `hostil.stages.rows`, `Borde`: `"start": "0001-01-01"` is returned
  to R3. If R3 does day arithmetic on its axis, `date.min − 1 day` raises `OverflowError`.
- **Proposed ruling:** `start` and `closed` go through `_day` (within reach). `_why` keeps reading
  the raw days, so the edge reason is unchanged.

### E3-R2-11 — MINOR · design-gap — the bound covers 50,000 records; reachable input is larger; timing convention

- **Where:** LLR-5942.4 and LLR-5942.5 (`01-requirements.md:738-751`); `02-test-cases-R2.md:14`
  (best of 3).
- **Evidence:**
  - R1's cap is 32 MiB, at 140.9 bytes a record ≈ 238,000 records. R1's reader reads up to 64 MiB
    (LLR-5919.1, LLR-5920.6).
  - Probe B, on this Linux machine, records in R1's shape:

    ```
    50k (R1 view shape)        best of 3: 0.128 s
    250k (cap-size file)       best of 3: 0.270 s
    ```

  - The 0.2 s bound leaves 36 % headroom on Linux. windows-latest has not been measured.
  - The timing convention conflicts with batch 8's. R2 copies batch 4's best of 3
    (`tests/test_added_list.py:631-637`). Batch 8's `plan_fixture.timed` and `assert_within`
    (`tests/plan_fixture.py:446-477`: a warm-up, best of 5, GC paused, a printed `TIMING` line;
    R-E4-B8-12) are newer and are what batch 8's Windows runs used. Rule 7: take the newer one.
- **Proposed ruling:**
  - Keep 0.2 s at 50,000 records.
  - Reuse `plan_fixture.timed` and `assert_within`.
  - Build the load case in R1's every-kind shape.
  - State in HLR-5942 that the cost is linear in the records, measured at 0.27 s for 250,000
    records, so R3 can decide whether to compile in a worker.

### E3-R2-12 — MINOR · design-gap (backlog) — the board calendar holds holidays for only part of the reach window

- **Where:** `models.py:2635-2655`: `board_calendar` holds the national holidays of
  `today.year − 1` … `+ 8`. R2's `cal` comes from it.
- **Evidence:**
  - A postmortem of a project from before last year counts that year's holidays as working days.
  - Its numbers change on 1 January, when the window moves.
  - The ladder behaves the same way, so the agreement still holds.
- **Proposed ruling:** no change in R2: `models.py` is R1's file in this batch. Log B9-2: widen
  the board calendar's holiday window to the reach window (`dates.LIMIT_DAYS`).

### E3-R2-13 — MINOR · impl — the day memo is module state

- **Where:** graph `_day` («each distinct text read once per compile»,
  `graph-R2.cw.md:73-79`); `compute_examples.py:142-154` (the module-level dict `_DAYS`, cleared
  at the start of each compile).
- **Evidence:** a build that copies this is not reentrant. R3 may run a compile in a thread worker
  while the H report runs another. The memo also keeps state between calls, against
  LLR-5942.1's spirit.
- **Proposed ruling:** keep the memo local to one call, and say so in `_day`'s func.

### E3-R2-14 — MINOR · design-gap (text) — stale and ambiguous texts

- `graph-R2.cw.md:316`: the edge `_read ──▶ [Data: history.jsonl]` reads as a file read from a
  pure module. Replace it with an entity for the records as R1's every-kind view gives them.
- `graph-R2.cw.md:262` and `01-requirements.md:100`: `status` is still «proposed». It was accepted
  (R-E1-B9-5).
- `01-requirements.md:31-32`: «rulings … proposed». They are now accepted, under the E1 rulings'
  numbering.

### E3-R2-15 — MINOR · design-gap (seam note to R3) — `markup=False` does not remove control characters

- **Where:** the seams section (`01-requirements.md:862-864`): R3 «paints every name, title, text
  and note as plain text (`markup=False` or escaped)».
- **Evidence:** LLR-5941.1 pins that a title held in memory comes back with its ESC byte
  (`texts.in_memory_title`). `OwnerRow.label` is engine text wrapped around a stored handle.
- **Proposed ruling:** the seam line adds «… and through `models.strip_controls`». The label is
  painted the same way.

### E3-R2-16 — MINOR · note to R3 — the H «Closed projects» table would compile each project separately

- **Where:** `round.html:112` (question 5); `interfaces.md` §R2→R3 (one project per call).
- **Evidence:** N closed projects means N passes over every record and N index builds:
  ≈ 0.13 s each at 50,000 records, 0.27 s at 250,000.
- **Proposed ruling:** no change to R2 now. If the owner approves question 5, R3's E1 asks for a
  variant that shares one pass, or accepts N times the cost within a stated bound.

---

## Lens items with no finding

- **Agreement with the ladder:** 19 stages, 11 ladder records, 0 mismatches (probe 2, run against
  the whole board's `plan.finished_stages`).
- **Purity of the import closure:** importing `plan`, `entries`, `models` and `dates` leaves no
  `textual` and no `rich` in `sys.modules` (run below).
- **Closed project:**
  - `completed` and `cancelled` close a project; `archived` does not.
  - The end day is capped at TODAY.
  - An open project ends TODAY.
  - A roadblock opened after the end day counts 0.
- **Archived tasks** stay in `board.tasks` (`models.py:1720`) and are counted, as the round
  assumes.
- **Hostile values:** entry texts and handles are cleaned by the entry reader (`entries._field`,
  `strip_controls`), and titles by the loader.
- **The Plan's keep** appends stages as `stage_added` (LLR-5848.1), so «first set» is the kept
  plan.
- **Not applicable to a pure engine:**
  - keys and Windows Terminal reachability;
  - paths, line endings and widths;
  - unreadable board files of other boards (LLR-2202.2);
  - the board file written once;
  - data loss on esc or quit.

## Full / partial re-check (card rule 4)

- **History-fed rows are marked `full`.** These are AT-5930, AT-5931, AT-5932, AT-5937, AT-5938,
  AT-5939 and AT-5940, and LLR-5931.x, LLR-5932.2/.3, LLR-5937.1, LLR-5938.x, LLR-5939.x and
  LLR-5940.x.
  - They are **partial** for the real route. They compile records in a shape no route produces:
    kind-less lines carrying `project`. The real route is `history.read(every_kind=True)` →
    `compile_postmortem`.
  - They become `full` with E3-R2-1's two shapes and its route TC.
- **Board-fed rows are correctly `full`:** roadblocks, owners, weeks, the ladder and the stage
  actuals, purity, the bounds.
- **TC-7255/1** is correctly `partial`.
- **TC-7223/1** is marked `full` but is a process check that fails on CI. Withdraw it
  (E3-R2-3).

## Checks run

Every Python process below ran with `HOME=$(mktemp -d)`. Nothing was written under the
worktree. The probes import the reference engine from `incR2/examples/`, whose import writes its
fixture board under that throwaway HOME.

1. **Probe A — the fixture's records against R1's every-kind shape.** Legacy lines were turned
   into `{"kind": "phase", …, "project": null}`.

   ```
   p-app fixture : stages.since 2026-09-01 stages.notes ('no data before 2026-09-01',) slips.notes ('no data before 2026-09-01',)
   p-app R1 view : stages.since 2026-05-25 stages.notes () slips.notes ()
   p-acme fixture : phases [('Backlog', 10, 9, 63, 0), ('Doing', 10, 7, 22, 0), ('Revisión', 5, 4, 5, 0), ('Done', 0, None, None, 11)]
   p-acme R1 view : phases [('Backlog', 11, 13, 63, 0), ('Doing', 10, 7, 22, 0), ('Revisión', 5, 4, 5, 0), ('Done', 0, None, None, 11)]
   ```

2. **Probe B — the bound.** The load recipe (seed 5942) in R1's shape, then with 200,000 records
   of another project added:

   ```
   50k (R1 view shape)        best of 3: 0.128 s
   records 250000
   250k (cap-size file)       best of 3: 0.270 s
   ```

3. **Probe 2 — the ladder's agreement and an undone phase move:**

   ```
   stages 19, ladder records 11, mismatches 0
   acme phases, fixture       : {'Backlog': (10, 9, 63), 'Doing': (10, 7, 22), 'Revisión': (5, 4, 5), 'Done': (0, None, None)}
   acme phases, move + its undo: {'Backlog': (10, 9, 63), 'Doing': (11, 6, 22), 'Revisión': (6, 3, 5), 'Done': (0, None, None)}
   ```

4. **TC-7223/1 under a shallow checkout.** A throwaway `git clone --depth 1` of this branch under
   `/tmp`, removed afterwards; the worktree was not touched:

   ```
   fatal: bad revision '489c32c'
   exit=128
   ```

5. **Import closure:**

   ```
   ['taskboard', 'taskboard.boards', 'taskboard.dates', 'taskboard.entries', 'taskboard.history', 'taskboard.models', 'taskboard.people', 'taskboard.plan', 'taskboard.suggest'] False False
   ```

## Checks not run, and why

- **windows-latest timing.** It needs CI; there is no Windows machine here. E3-R2-11 asks E4 to
  print `TIMING` there.
- **R1's real reader.** It does not exist yet. Probe A imitates LLR-5922.1's output by hand, so
  the route TC of E3-R2-1 is the real check.
- **R0b's tray count in working days.** Not written yet; the cross-check of E3-R2-9 waits for it.
- **The reference engine's `main()`.** Not re-run: it rewrites `examples.json`, and nothing
  outside this file may change. Its stored values were read, not regenerated.
- **R3's real view and H section.** They do not exist. The shape check of E3-R2-8 uses the
  round's throwaway engine and the H mock as R3's stand-in.
