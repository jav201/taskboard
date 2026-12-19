# Validation — incR2, the metrics engine (batch 2026-12-18-batch-02, US-5904, US-5905)

**Verdict: validated at every planned level that runs on Linux.** No BLOCKER or MAJOR from E3 or
E5 is open. Windows CI and the batch-end full battery are pending (below).
- **Scope:** HLR-5930..HLR-5942; 13 HLR + 67 active LLR = 80 requirements (LLR-5931.5 and
  LLR-5931.7 withdrawn), at the ~80 bound.
  - `postmortem.compile_postmortem` is pure. It compiles one project from the board, R1's
    every-kind records, the calendar and TODAY.
  - It covers all eight of the owner's metrics: stages planned against actual (with
    `StageRow.size_end`, R-E3-B9-19), roadblocks, silence in working days, roadblocks by owner,
    entries by kind per ISO week, tasks added after the start, date slips, phase lead times.
  - Its stage days equal the Plan's ladder (`plan.stage_days`, now public).
  - A partial history says so; hostile stored values never raise.
  - Files: `postmortem.py` (new), `plan.py`.
- **E3:** `e3-review.md`: 1 BLOCKER, 7 MAJOR, 8 MINOR; 16/16 applied (`e3-corrections.md`), ruled
  with the owner's R3 verdict.
  - R-E3-B9-11, the BLOCKER: every fixture comes from R1's real writer and reader.
  - R-E3-B9-12..16: `plan.stage_days` public; the `records=None` branch removed; the round's
    definitions win; the result shape feeds R3; a moved start is not a slip.
  - R-E3-B9-19 adds `size_end`. `trace_check` for R2 uses `--base d6d9681` (R0a, R0b and R1
    integrated).
- **E4:** GREEN at the R2 integration (`713f033`).
  - R-E4-B9-I5, a code-side rename: the index class back to the graph's `_Workdays`.
  - `size_end` was added test first: 4 RED, then 106 passed.
  - R-E4-B9-I6, accepted: `size_end` is None when the day is out of reach.
  - R-E4-B9-13: LLR-5942.5's NC is the per-week scan (713 ms); LLR-5942.1 gains a
    sealed-environment arm; the `after_end` stage is in `examples.json`.
  - R-E4-B9-I7: 17 helpers carry public names, unlike the graph. The batch-end extraction updates
    the graph, a record-only fix.
- **E5:** `../e5-review-r23.md`: OK to advance, 0 BLOCKER, 0 MAJOR.
  - E5-B9-11's R2 part was fixed in the E5 fix pass, an inspection test first: `stage_section`
    drops its unused `project` and `today`, and the two aliases and an always-true test go. No
    behaviour changed.
  - E5-B9-8 (each open reads and compiles the whole history on the UI thread) goes to backlog
    B9-9. It is R3a's door, with R1's and R2's cost.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 tester RED on base | `c703663` + R2's tests, worktree `r2-test` (committed `5ee6b17`) | 103 failed (every new test); law guards and the ladder suites on base 105 passed; the tester's oracle mutants (the index off by one RED on 17 nodes, the day-by-day count RED on TC-7256) | `evidence/e4-tester-red-base.txt`, `evidence/e4-tester-guards-ladder-base.txt`, `evidence/e4-tester-oracle-mutants.txt` |
| E4 tester trace | the same | 79 active requirements, CASE and TEST, 0 gaps | `evidence/e4-tester-trace.txt` |
| E4 implementation | `postmortem.py`, `plan.py` (committed `31f5e0f`) | the product's examples byte-identical to the oracle's; 2,000 tasks / 50,000 records in 0.13 s | `evidence/run_product_examples.py`, `evidence/examples.json` |
| E4 GREEN, R2 integrated | `7157514` + the integrator's edits (committed `713f033`) | as merged 2 failed (R-E4-B9-I5), 337 passed; final: R2's tests 106 passed, ladder 142 passed, law guards 94 passed; AT-5942 load 128.6 ms, wide 40.5 ms (bound 200 ms); 5 negative controls on the product all RED; conductor re-run 145 passed (recorded in `../steps.log`, no transcript) | `../evidence/e4-integ-r2.md`, `../evidence/e4-integ-r2-runs.txt`, `../evidence/e4-integ-r2-red.txt`, `../evidence/e4-integ-r2-mutants.txt` |
| E4 mutants | scratch copies of `713f033` | first pass 81/84 (3 weak mutants of the runner, corrected); final 84/84 killed | `../evidence/e4-mutants-r2.md`, `../evidence/e4-mutants-r2.json`, `../evidence/e4-mutants-r2-pass1.json` |
| E5 review | `98a76d0` (branch `e5/review-r23`) | 0 BLOCKER, 0 MAJOR, 6 MINOR (E5-B9-8 and E5-B9-11 touch R2); OK to advance | `../e5-review-r23.md`, `../00-e5-rulings.md` |
| E5 fix pass, E5-B9-11 | worktree `e5fix-b9` at `3fa1ed4` (committed `09a2e4a`) | the inspection test RED, then GREEN; g2 `test_postmortem.py` + `test_postmortem_bounds.py` 107 passed; law guards 103 passed | `../evidence/e5-fixes.md` |
| batch-end full suite | the batch tree | pending: one run at the batch end | — |

**Mutant score: 84/84 killed** (first pass 81/84). The 84 are the 67 active LLR controls, 4 second
variants the NC text names, and the 13 HLR controls; none n/a. **Fragile kill (B9-7):** TC-7256
kills the day-by-day NC at 206 ms against its 200 ms bound, about 3 % over (the shipped engine
measures 132 ms), so a faster CPU could let it pass. **Stale anchors:** E5-B9-11 inlined
`count = wd.through` and `upto = end`, so LLR-5932.4's and LLR-5932.8's anchors match 0 times on
HEAD (checked with the runner's own anchor rule). The mutants were not re-run after E5. Refresh
those anchors before any re-run.

## Not run

- **Windows.** CI (`windows-latest`) has not run this branch, and the TIMING lines (AT-5942,
  TC-7256, TC-7257) have not been read there.
- **The full battery.** Only the touched suites and the law guards ran. One full battery runs at
  the batch end.

## Open for the batch end

- **R-E1-B9-9, the owner's question:** «ADDED AFTER THE START» counts the tasks added after the
  project's start. Should the count start when the plan was kept instead, as the round's title
  said? That is a small R2 change, made only if he wants it.
- **The record-only graph update R-E4-B9-I7:** the 17 helper names in `graph-R2.cw.md` (the
  batch-end E2 extraction).
- **The divergences R2 kept beyond R-E3-B9-14** (stage actual, the unforeseen cut, owner order,
  the end of silence) are shown on the review page.
- **Backlog:**
  - B9-7: an operation-count spy would make TC-7256 independent of the CPU.
  - B9-9 (E5-B9-8): the open's read and compile on the UI thread.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-02/incR2/01-requirements.md" --base d6d9681 --src taskboard
SLICE  taskboard/__main__.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/app.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/keymap.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/modals.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/postmortem_view.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/report_html.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/report_workspace.py changed since d6d9681 and no requirement file names it
SLICE  taskboard/views.py changed since d6d9681 and no requirement file names it
trace_check: 2 US, 80 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 8 gap(s)
```

The 8 SLICE lines name files of sibling increments, changed since `d6d9681` and named by their own requirement files. They are not incR2 gaps:
- `__main__.py`: R3b (`postmortem=False` at the CLI, R-E3-B9-22; E5-B9-10);
- `app.py`: R3a (and R3b's two call sites);
- `keymap.py`: R3a (the `r` row);
- `modals.py`: R3a (`r` on the `P` list);
- `postmortem_view.py`: R3a;
- `report_html.py`: R3b;
- `report_workspace.py`: R3b;
- `views.py`: no increment: the FLOW view fixes R-E4-B9-16 F2 and E5-B9-9, folded into the canon (R-E5-B9-1); R0b's `views.py` change predates `d6d9681`.

`--base d6d9681` is the conductor's rule for R2 and R3 (`00-e3-rulings.md`): R0a, R0b and R1 were integrated there.

The run over the six increments' requirement files together, at the batch base:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-02/inc{R0a,R0b,R1,R2,R3a,R3b}/01-requirements.md --base 6c7221d --src taskboard
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```

The glob `inc*/01-requirements.md` also matches `incR0/` and `incR3/`, the pointer files of the two E3 splits, which define no requirement and have no `04-validation.md`; so the six files are listed.
