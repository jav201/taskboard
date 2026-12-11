# 05 — Batch end, 2026-12-08-batch-01

Branch `feat/ux-a-batch1`, merge `56b14cb` (incA1 `9f87ee8` + incA2 `858bf3e`). Not pushed.

## Full suite

On `56b14cb`, Linux / Python 3.14 / Textual 8.2.8, 135 files in 4 sequential chunks
(`.dev-flow/2026-12-08-batch-01/evidence/batch-end-full-suite.txt`): **4451 passed, 5 failed,
37 skipped**.

All 5 failures predate the batch. Each fails the same way on `ae43f24` (the batch base,
product code equal to `2050ec4`) and on `e7b2b82`; the reproduction is in `incA2/04-validation.md`:
- `tests/test_boards_backlog_round.py::test_TC_2409_the_markers`: an upper-cased path on a
  case-sensitive file system.
- `tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives` ×2: an archive
  notice toast painted over the MarkForm key line.
- `tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script`:
  `core.hooksPath` is not set in this clone.
- `tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck`: the
  deck's hash on this platform.

Ruling: not caused by this batch and left alone. No corrective pass was owed. The 37 skips
are environmental: Windows clipboard, symlink, hardlink and junction, and the read-only bit.

## E2 extraction on the whole batch

A throwaway clone of `56b14cb` was marked with all six graphs (`--layered`, baselines then
prototypes), and its `taskboard/` slice was extracted
(`.dev-flow/2026-12-08-batch-01/evidence/batch-end-e2-extraction.md`): 15 marks, 17 graph
nodes, 27 real calls, no signature drift. The findings and the rulings:
- Ruling R-BE-1. `BoardView` has no mark: its change is two class attributes, and the
  extractor marks only defs. TC-5141 and TC-5151 carry them. No drift.
- Ruling R-BE-2. `TaskboardApp._repaint_flow` has no mark because it was deleted on purpose
  (LLR-5003.3). No drift.
- Ruling R-BE-3. Nine parameters have no annotation (`_cascade_toast`'s `plan`,
  `_gantt_span`'s `project`, `render_chainmap`'s seven): these are base signatures, and they
  are not annotated here (surgical change). No drift.
- Ruling R-BE-4. The call `TaskboardApp._tick → TaskboardApp.refresh_view` is the E5
  addition (LLR-5003.4, R-E5-2). The graph is updated: `incA1/graph-proto-A1.cw.md` gains the
  requirement on both nodes, the `_last_render_date` entity, the TC-5124 example and the
  edge. The lint gives `not read=0 nodes=6 entities=3 edges=6`.

## Canon fold

`REQUIREMENTS.md` gains 60 rows owned by `2026-12-08-batch-01`: incA1 has 8 HLR and 14 LLR;
incA2 has 6 HLR and 32 LLR, one of them withdrawn (LLR-5016.2). There are no duplicate ids.
DeepSeek v4 Pro drafted the fold on a snapshot, and the integrator corrected it. The draft's
report is `.dev-flow/2026-12-08-batch-01/evidence/batch-end-canon-report.md`.

Seven existing rows are amended:
- LLR-101.7: motion clause superseded by HLR-5003 and HLR-5004 (R-A1-6).
- LLR-102.5: the legend entry for ┤ (LLR-5016.1).
- LLR-303.1: the kanban band fact (LLR-5014.1).
- LLR-401.1: one board repaint (R-E5-3, which closes R5-A1-3).
- LLR-604.2: the `ends A → B` toast segment (LLR-5015.2).
- HLR-801 and LLR-801.1: the band head and its shed points (R-E5-8, R-E4-6).

The integrator made four corrections to the draft:
- HLR-801 named a shed from a different fixture's board; that clause was removed.
- LLR-101.7's partial supersede was moved into the status column, in the canon's
  `(… clause only)` form.
- HLR-5003 now names the date-change exception (R-E5-2).
- HLR-5008 now states the memo identity that AT-5005 tests (R-E5-1).

The same two HLR amendments are made in `incA1/01-requirements.md`.

## Owner review items

These are on the review page, `review.html`:
- The breathing and pulse animation is frozen (R-A1-6).
- Bands lose facts below about 160 columns: none are lost at 196 or 194 (R-E5-8).
- The kanban band repeats the due at 80 and 118 columns (R-E5-8).
- Gaps are counted in calendar days until batch 2.
- The five open questions for batch 2 are on the page.

## trace_check

```
trace_check: 1 US, 59 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## Owner decision

The owner exported the review form; the answers are in `evidence/owner-verdict.json`.

- incA1: approved. incA2: approved.
- Push and merge to `main`: approved.
- Two rulings change shipped behaviour. They are carried to the next batch, which
  opens with them; the reviewed code is merged as it was reviewed.
  - **R-OWN-1 (shed order):** at narrow widths the planned finish goes last. The
    `ends …` fact is the first to be shed, so the chain-map band keeps
    `N open not linked` and the kanban band keeps its milestone. This reverses
    the shed points of HLR-801 (R-E5-8).
  - **R-OWN-2 (kanban due):** when the finish falls on the due, the kanban band
    drops the repeated `project due +Nd`.
- Answers for batch 2:
  - Working days: on (Monday to Friday) for existing boards.
  - Holidays: a list per board. The general note adds Mexico and the US as
    defaults, with Germany, India and the Czech Republic as options. The form's
    radio said "list per board only", so the note is taken as the more specific
    answer; this is an interpretation to confirm in batch 2's E1.
  - Plan key: `p` = Plan; New project moves to `Q`.
  - Sizes from finished tasks: yes, applied directly.
  - Filing a capture note: `alt+y` inside the pad.
- New scope from the general note: some phases depend on teams in specific
  countries, so a phase needs its own holiday calendar. This is not in PLAN-A;
  it goes to batch 2's commission for design.
- The owner notes that the capture pad revamp is not visible yet. That is
  expected: it is PLAN-A batch 3 (A7).

## Remote CI after the merge

- Run 48679483206 on `main` at the merge `cb239a1`: 4 failed, 4452 passed,
  37 skipped (suite, Python 3.12).
- Run 42336186737, the previous run on `main` at `2050ec4`, failed the same 4 tests;
  no failure is new:
  - `tests/test_boards_backlog_round.py::test_TC_2409_the_markers`
  - `tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]`
  - `tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]`
  - `tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck`
- The fifth local failure on Linux passes on CI.
