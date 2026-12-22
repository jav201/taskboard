# Batch end — 2026-12-21-batch-01 (batch 10: B8/B9 polish, 100% English palette, working-days consistency, and green CI)

**Status: ready for owner push/PR approval (not yet pushed or merged).**
- Branch `feat/ux-a-batch10-polish-ci` opened at `main` `488facf` (PR #15 merged).
- All 3 increments (`inc10A`, `inc10B`, `inc10C`) completed full `dev-flow`, verified GREEN with
  **33/33 mutants killed** (0 survived, 0 timeout) and **111/111 law guards + privacy sweep**.
- Total source footprint across `taskboard/` and `README.md`: **10 files, +203 / -133 lines**.
- One full-suite battery ran at batch end (`7,389 passed, 64 skipped, 3 failed`, **0 product
  defects**), followed by one corrective pass (`R-BE-B10-1..2`, 0 product edits, 0 weakened
  assertions), Code-Wire E2 extraction (**0 drift**), canon fold (**+59 rows, 20 amended**),
  and `trace_check --canon` (**0 gap(s)**).

## Increments

| Inc | Commit | Scope | Source files (≤ 4) | E3 | E5 | Mutants | Validation |
|---|---|---|---|---|---|---|---|
| `inc10A` | `1adc1ee` | English-only `ctrl+p` palette (`A-R0a-4`), `POSTMORTEM KEYS` unwrap & `FULL_MESSAGE` clock-row fit, `B8-2` first-outcome cascade room, `B8-5` atomic Plan keep undo | `keymap.py`, `postmortem_view.py`, `history.py`, `app.py` *(+ `README.md`)* | n/a | 0 B, 0 M, 0 m | **7/7 killed** | `inc10A/04-validation.md` |
| `inc10B` | `141101b` | Working-days consistency (`B9-2` open age, strip echo, RETRO, THREAD; `B9-1` FLOW integer `wd` median + `3wd` legend, keeping 8-week calendar heatmap), per-origin `#` lens calendar (`B9-3`, `LensBoard.calendar_for`, 5-field `Origin` preserved), lean `LensBoard` (`_baseline=False`, `log_next` delegation, `B9-5`), `models.default_calendar()` / `MILESTONE_CLASS_SUFFIX` / `_ctx_cal` cleanup (`I-10-1/3`, `E5-B9-4/5`) | `models.py`, `lens.py`, `strip.py`, `views.py` | 0 B, 0 M, 0 m (`03-e3-review.md`) | 0 B, 0 M, 0 m | **16/16 killed** | `inc10B/04-validation.md` |
| `inc10C` | `b255247` | `models.migrate_links` bitmask reverse-BFS speedup (`TC-518`, rotating 800×400 ~1.41–3.11 s → ~0.12 s CPU, bit-identical across 6 stress + 50 seeded random boards), remaining `B9-6` simplicity (`SCREEN_KEYS`, public `models.fold_text`, shared `MILESTONE_CLASS_SUFFIX`, dropped unused `KINDS` & dead `try/except`), cross-platform CI parity (`TC-2409`, `AT-4656`) | `models.py`, `app.py`, `modals.py`, `history.py` | n/a | 0 B, 0 M, 0 m | **10/10 killed** | `inc10C/04-validation.md` |

- **Total mutants:** **33/33 killed** (0 survived, 0 timeout, 0 n/a).
  - `inc10A`: first pass 6/7 (caught stale local-variable fixture in `test_at_6004_tc_7512`); fixed
    and re-ran to **7/7 killed**.
  - `inc10B`: **16/16 killed** on first pass.
  - `inc10C`: **10/10 killed** on final tree.
- **Total active requirements:** 5 US (`US-6001`–`US-6005`), 16 HLR (`HLR-6001`–`HLR-6005`,
  `HLR-6010`–`HLR-6015`, `HLR-6020`–`HLR-6024`), 38 LLR; **54 active HLR+LLR (0 withdrawn)**.

## Full suite

Ran once on `b255247` across 6 balanced parallel chunks covering all 217 test files (`HOME`
isolated per group, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8).
- **Evidence:** `evidence/full-suite-batch10.txt`.
- **Result:** **7,389 passed, 64 skipped, 3 failed.**
  - G1 (35 files): 919 passed, 2 skipped, 0 failed (`TC-2409` and `AT-4656` both PASSED on Linux).
  - G2 (36 files): 1,012 passed, 6 skipped, 1 failed (`test_week_shift_app.py::test_TC_6124...`).
  - G3 (37 files): 1,447 passed, 22 skipped, 0 failed.
  - G4 (37 files): 1,397 passed, 3 skipped, 1 failed (`test_history_app_project.py::test_tc_7154...`).
  - G5 (36 files): 1,375 passed, 6 skipped, 0 failed (`TC-518` PASSED).
  - G6 (36 files): 1,239 passed, 25 skipped, 1 failed (`test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script`).
- **0 product defects.**
  - Skips are Windows-only arms and Playwright browser tests (run on CI with
    `TASKBOARD_REQUIRE_BROWSER=1`).
  - `test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` is the
    pre-existing local-clone check (`git config core.hooksPath` is unset locally; CI sets
    `git config core.hooksPath .githooks` in `.github/workflows/ci.yml`).

## Corrective pass (`R-BE-B10-1..2`)

`evidence/batch-end-fixes.md` — **0 product files edited, 0 assertions weakened, 0 law guards
modified.**
1. **`R-BE-B10-1` (`tests/test_week_shift_app.py::test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade`,
   `inc10A` / `B8-2`):** removed the pre-`B8-2` `p0_cut` workaround that expected a clipped
   first-outcome cascade notice; pinned the exact unclipped ladder rungs (`m change · u undo` on
   `week_later_dueonly`, shortened project name `Client` on `week_later_milestone`).
2. **`R-BE-B10-2` (`tests/test_history_app_project.py::test_tc_7154_the_flow_view_unchanged`,
   `inc10B` / `B9-1`):** re-baselined the frozen 68-cell `Backlog` median row in `want` from
   `  17d` (calendar days) to ` 13wd` (working days on the default calendar).
- Targeted verification re-run: **6 passed, 0 failed** in 8.07 s.

## E2 extraction (`R-E2X-B10-0..1`)

`evidence/batch-end-e2-extraction.md` (raw report: `evidence/batch-end-e2-diff-report.md`):
- Ran `codewire_marks.py` + `codewire_extract.py --layered` across all 6 Batch 10 graphs in a
  throwaway git clone (deleted immediately).
- **Result:** `marks=35`, `graph_nodes=37`, `calls=91`, `findings=92`, `parse_failures=0`,
  **0 real behavioral drift** (2 expected unmarkable nodes — `Key` dataclass and removed
  `_ctx_cal`; 52 unannotated params + 2 unannotated returns matching repo style; 28 extractor
  `out:` shorthand artifacts; 5 pre-existing `stage_gantt` / `LensBoard.__init__` signature
  details; 3 info entries).
- Record-only notation fix (`R-E2X-B10-0`): replaced space-containing `out: dict[str, ...]`
  with bare `out: dict` on 4 lines across `inc10B/graph-baseline-10B.cw.md` and
  `inc10B/graph-10B.cw.md`; both re-linted `not read=0`.

## Canon fold & `trace_check`

- **Canon (`REQUIREMENTS.md`):** appended **59 new rows** (5 US, 16 HLR, 38 LLR) and marked
  **20 pre-existing canon rows** with `(amended by 2026-12-21-batch-01, ...)`.
- **`trace_check --canon`** run across `inc10A`, `inc10B`, and `inc10C` against `--base 488facf
  --src taskboard --canon REQUIREMENTS.md`:

```
trace_check: 5 US, 54 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## What awaits CI (not yet observed locally)

This branch has **not been pushed** yet. Local verification ran on Linux x86_64, Python 3.14.10,
without Playwright. Pushing and opening a PR will run CI on:
1. **`ubuntu-latest` (Python 3.12 + Playwright):** confirm **0 failed** (including `TC-2409`,
   `AT-4656`, `test_precommit_gate`, and the 21+ browser tests under
   `TASKBOARD_REQUIRE_BROWSER=1`), compared against `main` `488facf` baseline run `50867169696`
   (which had 2 Linux failures: `TC-2409`, `AT-4656`).
2. **`windows-latest` (Python 3.12 + Playwright):** confirm **0 failed** and verify `TC-518`
   (`migrate_links` rotating 800×400) stays well under D-526's 2.0 s bound (previously ~2.05 s
   on Windows CI; ~0.12 s locally after bitmask reverse-BFS).

## Deferred items (per owner decision)

- **Windows Terminal manual checklist (batches 4–10):** deferred to the joint manual pass at the
  end.
- **Deferred backlog:** `B9-8`/`B9-9` (postmortem history caching/worker — monitor Windows CI
  timings first), `B8-1`/`B8-3`/`B8-4`/`B8-6`/`B8-7`/`B9-7`, and cosmetic doc debt.
- **Next batch after Batch 10 merges to `main`:** **Batch 11 — Project Info**, opening with a
  truecolor TUI prototype round (`round.html` verdict page) covering rich `InkArea` notes,
  URLs + Images, `H`/`x` inclusion, project-band indicator, and `"INFO"` task migration.
