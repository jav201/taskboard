# Batch end — 2026-12-10-batch-01 (variant A, batch 2: the calendar)

**Status: closed, awaiting the owner's decision. Not pushed.** Branch `feat/ux-a-batch2`.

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

## Owner review items (on `review.html`)

- Interpretations to confirm:
  - R-E1-1: "the finish last" read as shed priority, not position.
  - R-E1-2: a late due is kept.
  - R-E3-1: the engine's date grammar, so `dec 1` typed on Dec 9 is next year.
  - R-E1-6: countdown chips and on-screen overlaps stay in calendar days, with R-E4-7's
    consequence.
- Recorded:
  - R-E1-8: a typed Saturday is honoured.
  - R-E4-10: the gantt emptiness bound goes from 29.5 to 29.6.
  - R-E4-13: the notice names the countries in full.
  - E5-B4-2: a missing `holidays` package means weekends only, plus a warning.
- The prototype round for incB5 and incB6: P1 (where the calendar is chosen), P2 (a step
  of another country on the gantt), P3 (a dependent moves by its own calendar).
- Push and merge.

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
