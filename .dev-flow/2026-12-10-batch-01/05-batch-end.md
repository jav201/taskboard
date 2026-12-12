# Batch end — 2026-12-10-batch-01 (variant A, batch 2: the calendar)

**Status: the four increments approved by the owner; two corrective passes after the review (BE-5, BE-6); push and merge approved by the owner on a clean full suite, which it was.** Branch `feat/ux-a-batch2`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incB1 | the owner's band rulings (R-OWN-1, R-OWN-2) | not run | 0 B, 0 M, 4 m | 9/9 | `incB1/04-validation.md` |
| incB2 | date words with refusal | 0 B, 3 M, 3 m | 0 B, 0 M, 4 m | 17/17 (one test fixed) | `incB2/04-validation.md` |
| incB3 | working days | 0 B, 3 M, 5 m | 0 B, 1 M (fixed, test first), 4 m | 20/20 | `incB3/04-validation.md` |
| incB4 | national holidays per board | 0 B, 1 M, 4 m | 0 B, 3 M (fixed, test first), 4 m | 16/16 | `incB4/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR.

The reviewers and the build workers were DeepSeek v4 Pro via Hermes, at the owner's request
to save Claude's tokens. Opus 5.5 designed E1 and E2, ruled every finding, integrated, and
corrected the workers' output where it was wrong:
- incB3: regenerated base frames were reverted, and two new tests were fixed;
- incB4: the oracles were brought to the holiday calendar;
- the stated errors of my own are recorded in each `04-validation.md` and in `steps.log`.

## Full suite

`evidence/batch-end-full-suite.txt`, on `3a45a0d`: **4573 passed, 5 failed, 39 skipped**.
The five failures are the ones that fail on the batch base on this Linux machine, and the
first four also fail on `main`'s CI:
- `test_marks_manager` AT-2601 ×2
- `test_boards_backlog_round` TC-2409
- `test_precommit_gate`, with the git hook unset
- `test_present_milestone_row_at` AT-4656

No corrective pass was needed.

## E2 extraction

`evidence/batch-end-e2-extraction.md`. A first run found graph-text errors: the class name
`TaskboardApp`, the gantt signatures and the `gantt_day_row` return. They were corrected.
The remaining list is ruled R-BE-1..4:
- class nodes the marker does not mark;
- an aggregate node;
- the config node;
- pre-existing unannotated signatures;
- one default value written wrong in the graph;
- one equivalent type written two ways.

No behaviour drift.

## Canon fold

`evidence/batch-end-canon-report.md`: 80 rows added and 13 amended.
- The amended rows: LLR-001.3, HLR-209, LLR-209.1, HLR-604, LLR-604.1, LLR-604.2, HLR-801,
  LLR-801.1, LLR-5012.4, LLR-5013.2, LLR-5014.1, LLR-5014.2, LLR-5014.3.
- LLR-5126.1 and LLR-5126.2 are superseded by LLR-5135.1 and LLR-5135.2 within the batch.
- The draft was by DeepSeek; the conductor corrected two statuses.

## Owner decision

`evidence/owner-verdict.json` holds the exported form verbatim and the owner's follow-up.

- **incB1, incB2, incB3, incB4: approved.**
- **i1, the finish last (R-E1-1):** left undecided, then "ve con tus recomendaciones". Kept:
  `ends` is the first fact shed, at its approved place. At narrow widths both readings
  behave the same; they differ only at 196/194, where moving `ends` after the milestones
  would part it from the project facts it is compared with.
- **i2, keep `project Nd late` (R-E1-2):** "no, quítalo también" → **R-OWN-3**, corrective
  pass BE-5 below.
- **i3, `dec 1` names the next Dec 1 (R-E3-1):** left undecided, then the recommendation.
  Kept. The next batch adds a live echo of the resolved date beside the field, so the year
  is seen before saving.
- **i4, counters in calendar days (R-E1-6):** "sí, así". The owner's note adds a setting,
  carried to the next batch: counters in calendar days by default, or in working days, or
  in working days without holidays.
- **P1:** B, a calendar section in Setup (`0`).
- **P2:** A, the country code before the title and that country's holidays shaded on its own
  gantt row.
- **P3:** left undecided, then the recommendation: a dependent moves by its own calendar.
  The owner's note: "idealmente se debería mover con el paso del que depende... y al menos si
  es de otro país visualizar los días feriados" — the cascade already moves it with the step
  it waits on, and P2-A shows its country's holidays on its row.
- **Typed dates (the owner's note):** the guards stand (refusal in place, nothing saved,
  printable ASCII only, no roll-over of a day the month lacks, a 20-year bound). The gap is
  guidance before a mistake: the next batch adds the live echo and example hints in an empty
  date field.
- **Push and merge:** not decided on the form. After BE-5 and BE-6 the owner approved them
  ("ok") on the condition that one full suite on the real date shows only the five
  pre-existing failures. It did (below).

## Corrective passes after the owner's review

- **BE-5 (R-OWN-3, the owner's i2).** HLR-5102 and LLR-5102.2 amended in
  `incB1/01-requirements.md` and in the canon (with LLR-5014.1): the band no longer repeats a
  past due its finish already names. Test first: TC-5212 amended and RED on `ecdbd40`
  (`evidence/owner-i2/red.txt`), GREEN after the one-condition change in `_band_facts`
  (`evidence/owner-i2/green.txt`). The negative control is the pre-verdict rule itself, which
  the RED run is. The lateness stays visible: the band's milestone fact (`◆ Nov 1 Pilot
  sign-off · 3d late`) and the cards' `-Nd` chips. Files: `taskboard/views.py`,
  `tests/test_band_shed.py`.
- **BE-6 (a batch defect the review run found): ATs that passed only on a Thursday.**
  - What: after incB3 made `+`/`-` and the cascade move in working days (HLR-5122,
    HLR-5124), some app-level ATs still held calendar-day expectations, or calendar offsets
    executed on one day, over boards whose dates follow `date.today()`:
    - AT-014 and AT-015 (`+`, `-`, `=` on a due, `tests/test_app.py`);
    - AT-607, AT-608, AT-609, AT-610, TC-633 and TC-637 (`tests/test_cascade_app.py`);
    - AT-802 (`tests/test_chainmap_app.py`).
  - How it hid: the batch-end suite ran once, on 2026-12-10, a Thursday — the one day of
    the week on which every limb's offsets are also working days. Of the 18 selected tests,
    6 fail on 2026-12-11, a Friday, and 9 with today pinned to 2026-12-12, a Saturday
    (the matrix below). incB3's tester re-baselined
    these files on that same Thursday.
  - Fix, tests only:
    - AT-014, AT-015 and AT-802 re-derive the working day in the test from the board's
      saved weekend and holidays, so they hold on any today;
    - `test_cascade_app.py` pins today to 2026-12-10, the day its thresholds were executed,
      as the milestone-row tests do. Its cascade offsets would need the push law re-derived
      to float, and the working-day law itself is proven for every weekday by
      `test_working_days.py`.
  - Evidence: `evidence/BE-6-due-bump-any-day.txt`. Over 12 pinned days (a whole week, the
    eve of Christmas, the Monday after it, New Year's Eve and Day, MLK Day) the old tests
    pass on 1 day of 12, the fixed ones on 12 of 12 (18 tests each). The pinning plugin is
    `evidence/pin_today_plugin.py`, and the per-day script is `evidence/BE-6-matrix_one.sh`.
  - Not a defect: with today pinned, `test_report_cli` TC-4107 differs by one digit
    because its CLI runs in a child process that the pin does not reach. It passes on the
    real date.

- **The full suite after BE-5 and BE-6: not complete.** It was started on five dates at once
  (the real date and today pinned to 2026-12-12, 12-24, 12-28 and 2027-01-01). The system
  stopped all five at about 60 % for low memory. Up to that point each run had the same three
  failures, at the positions of TC-2409 and the two AT-2601 cases, which are pre-existing;
  their names were not printed, because the runs never reached their summaries. The touched
  files ran whole: `test_band_shed.py` 14 passed (`evidence/owner-i2/green.txt`), and the
  18 date-dependent tests passed on 12 of 12 days.
- **The full suite after BE-5 and BE-6, one run on the real date, 2026-12-11:**
  `evidence/batch-end-full-suite-after-owner.txt` — **4573 passed, 5 failed, 39 skipped**.
  The five are the pre-existing ones listed under Full suite.
- trace_check after the passes, with `--fixes` and `--canon`: 0 gaps
  (`evidence/batch-end-trace-check-after-owner.txt`).

## Carried to the next batch

- incB5: the calendar section in Setup (P1-B): countries (MX and US by default; DE, IN and CZ
  optional), added and dropped dates, and the counters setting (calendar days by default,
  working days, working days without holidays).
- incB6: a country per step (the project's default, then the board's), the code and its
  holidays on its gantt row (P2-A), and the cascade by the dependent's own calendar (P3).
- incB2 follow-up: a live echo of the resolved typed date beside the field, and example
  hints in an empty date field.

## Backlog

Recorded on the page and in each `04-validation.md`:
- team sync date validation;
- the picker past 20 years;
- format characters in the long notice;
- escaping the chain-map finish text;
- the `?` legend under collapse (pre-existing);
- the linear working-day walk on extreme dates;
- `together` no-op entries;
- unbounded holiday caches;
- the `countries > 10` test;
- the wording of TC-5336's control.

## trace_check

```
trace_check: 4 US, 80 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Remote CI after the merge

- Run 48817984779 on `main` at the merge `c58f5bc`: 4 failed, 4574 passed, 39 skipped
  (suite, Python 3.12). `evidence/remote-ci-48817984779.txt`.
- Run 48679483206, the previous run on `main` at `cb239a1`, failed the same 4 tests; no
  failure is new: TC-2409, AT-2601 ×2, AT-4656.
- The fifth local failure on Linux, `test_precommit_gate`, passes on CI.
