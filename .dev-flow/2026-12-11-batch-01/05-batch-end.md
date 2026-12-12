# Batch end — 2026-12-11-batch-01 (variant A, batch 3: the calendar, finished)

**Status: closed; the owner approved incC1-incC3, the Team placement, and push and merge.** Branch `feat/ux-a-batch3-calendar`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incC1 | the calendar section in Setup | 0 B, 3 M, 6 m | 0 B, 0 M, 4 m, plus the conductor's R-E5-5 (M, fixed test first) | 31/31 | `incC1/04-validation.md` |
| incC2 | the counters setting (calendar days / working days / working days without holidays, `wd`) | 0 B, 4 M, 2 m | 0 B, 2 M (fixed test first), 1 m | 21/21 | `incC2/04-validation.md` |
| incC3 | a country per step (dialogs, gantt slot and row shading, moves) | 0 B, 1 M, 5 m | 1 B, 3 M (fixed test first), 5 m, plus R-E5-6 | 27/27 | `incC3/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR. incC4, the typed-date echo (US-5404), is not built. The
commission held it until the owner's verdict on its mock, and that verdict (echo A) came mid-batch.
Whether to build it now or in the next batch is a question on the review page.

Models:
- Opus 5.5 wrote the E1 rulings, reviewed every draft, integrated, and ruled every finding.
- DeepSeek v4 Pro (Hermes) drafted the requirements and graphs, built, tested, reviewed and ran
  mutants, until its account ran out of credit in mid-E5.
- MiniMax-M4 (Hermes) did the rest: the incC2 E5 fix resumed, incC3's mutants, review and fix, and
  the canon draft.

## Full suite

`evidence/batch-end-full-suite.txt`, on `acaeca9`: **4675 passed, 5 failed, 39 skipped**. The five
are the pre-existing ones: TC-2409, AT-2601 ×2, `test_precommit_gate` (the git hook is unset), and
AT-4656.
- `22d7b8a` then moved the Team select's width from `taskboard.tcss` into `modals.py`, to keep
  incC3 within its four source files. The dialog suites on that tree gave 230 passed, plus the
  2 pre-existing AT-2601.
- Earlier full runs found what the touched-suite runs missed:
  - the present geometry and the TC-2203 Setup frame (incC2);
  - TC-1605 and TC-4290 (R-E5-6).

  All are fixed.

## E2 extraction

`evidence/batch-end-e2-extraction.md`: `marks=58 graph_nodes=60 findings=54 parse_failures=0`.
The findings are ruled R-BE-1..4:
- a tool limit;
- parameters made optional at E4/E5;
- pre-existing signatures;
- tuple notation.

There is no behaviour drift.

## Canon fold

`evidence/batch-end-canon-report.md`: **102 rows added, 29 amended**. The draft is MiniMax's; the
conductor reviewed it, added LLR-5423.8, and adjusted HLR-001's tab clause for R-E5-6.

## What the owner must know

- **One deviation from an approved mock.** `MOCK_B6_DIALOG` drew the task dialog's `Team` on a row
  of its own, with a hint label.
  - At 80x24 that row would take one of the 10 note rows HLR-001 requires, and no other seat leaves
    the title its 20 cells (TC-1605).
  - So `Team` sits in the title row from 96 columns on, and its first option carries the hint:
    `Default (India)` / `Default (board)`.
  - Below 96 columns it is hidden, and the country is kept.
  - The owner's terminals are 194 and 196 columns wide.
- **Defects the process caught late, and how:**
  - the kanban card's age, which R-E1-9 had missed (an AT found it, R-E4-1);
  - two more counter seats (the E5 review, R-E5-1/2);
  - the task dialog's chip row (the E5 review, a BLOCKER that the conductor's integration-test
    selection had missed);
  - Setup cut off at 194x29 (the conductor's captures, R-E5-5).
- **Incidents:**
  - A DeepSeek corrector reported incC1's E3 fixes without writing them. The conductor caught it
    from the diff, and it was redone with a pasted diff.
  - DeepSeek's account ran out of credit mid-E5, and the work moved to MiniMax.
  - The incC3 E5 reviewer ran app checks outside pytest. The conductor's E5 brief had not required
    a temporary HOME. The operator's `~/.taskboard/open` presence folder changed at 16:07; it is
    empty, and nothing else changed.
  - The conductor edited `views.py` while one full suite ran (that run measures `121fbac` only).
- **Interpretations confirmed on the capture-pad page** ("con tus recomendaciones"):
  - counters write `wd`;
  - the reports stay in calendar days;
  - a step's country calendar is its national holidays only;
  - the first option reads `Default`.

## Backlog

- E5-C1-1: a date that is both added and dropped in a hand-edited board file.
- E5-C1-3: the dropped dates' holiday window.
- E5-C1-4: the `countries` 10-entry bound, to be documented.
- E5-C3-6: `u` after an editor save does not restore a changed country.
- incC4: the typed-date echo (mock A approved); the owner chooses when.

## trace_check

```
trace_check: 3 US, 102 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Owner decision

`evidence/owner-verdict.json`, exported from `review.html`:
- incC1, incC2, incC3: **approved**.
- `Team` in the title row, hidden below 96 columns (R-E5-3/R-E5-6, the deviation from
  `MOCK_B6_DIALOG`): **de acuerdo**.
- incC4, the typed-date echo: **built in the capture-pad batch**.
- Push and merge: **yes**.

## Remote CI after the merge

- Run 48905748283 on `main` at the merge `ae21177`: 4 failed, 4676 passed, 39 skipped (suite,
  Python 3.12). `evidence/remote-ci-48905748283.txt`.
- Run 48817984779, the previous run on `main` at `c58f5bc`, failed the same 4 tests; no failure is
  new: TC-2409, AT-2601 ×2, AT-4656.
- The fifth local failure, `test_precommit_gate`, passes on CI.
