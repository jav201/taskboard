# Batch end — 2026-12-23-batch-01 (batch 12: Gantt Tab Toggle, Zero-Flake CI, Plan & Postmortem Speed)

**Status: ready for owner push/PR approval (not yet pushed or merged).**
- Branch `feat/ux-a-batch12-ci-perf-gantt-tab` opened at `main` `588823e` (PR #17 merged).
- All 3 increments (`inc12A`, `inc12B`, `inc12C`) completed full `dev-flow`, verified GREEN
  with **33/33 mutants killed** (0 survived, 0 timeout) and **111/111 law guards + privacy
  sweep** (0 new markup exemptions, 0 new `.notify` call sites).
- Total source footprint across `taskboard/` and `README.md`: **7 files, +506 / -83 lines**.
- One full-suite battery ran at batch end (`7,504 passed, 64 skipped, 5 failed`, **0 real
  product defects**), followed by one corrective pass (`R-BE-B12-1..2`: 0 source files
  modified, 2 pre-existing `KEYMAP` seat test files re-baselined for `inc12A`'s `⇥ Layout`
  seat in Gantt, 0 weakened assertions), Code-Wire E2 extraction (**0 real behavioral
  drift**), canon fold (**+45 new rows, 18 amended**), and `trace_check --canon`
  (**0 gap(s)**).

## Increments

| Inc | Commit | Scope | Source files (≤ 4) | E3 | E5 | Mutants | Validation |
|---|---|---|---|---|---|---|---|
| `inc12A` | `43e440c` | Gantt (`3`) `Tab` layout toggle (`Stages` ↔ `Tasks` all-projects view), subtle dim unstaged/stages header cues, sticky session posture with clean selection & focus handoff, `#` lens parity, and keybar/`?`/`ctrl+p`/`README.md` update | `keymap.py`, `views.py`, `app.py` *(+ `README.md`)* | n/a | 0 B, 0 M, 0 m | **12/12 killed** | `inc12A/04-validation.md` |
| `inc12B` | `eff9cbc` | `CaptureView._flush()` debounce timer cancel on clean no-op/save (0 new `.notify` sites) + cross-platform CI determinism: `test_report_cli.py` UTC-midnight date bracketing (`resolve_report_day`), `test_plan_view_app.py` deterministic `set_timer` burst spy, `test_milestone_row_at.py::board_frame` `#viewport` settlement pause (`test_AT_4602_folding`), and `test_postmortem_bounds.py` `B9-7` CPU-independent op-count checks | `app.py` *(+ 4 test files)* | n/a | 0 B, 0 M, 0 m | **9/9 killed** | `inc12B/04-validation.md` |
| `inc12C` | `f297903` | `plan.py` `_WorkdayTable` fast ordinal lookup (`keystroke` `25.57 ms → 12.6 ms`, `0` `dates.*` calls; `schedule_fit` `1.8 ms`, `schedule_late` `2.8 ms`) + `B8-6` `date.min`/`date.max` guards; `plan_view.py` `B8-4` `_frame_cache` (`0` `plan_axis`/`board_rows` rebuilds on cursor move) + `B8-7` sub-80-col horizontal bar clipping (`text-wrap: nowrap; text-overflow: clip`); `postmortem_view.py` `B9-8` 16-entry `stat`-keyed `_HISTORY_CACHE` (`TC-7464` big-board open `474 ms → 273.1 ms`) | `plan.py`, `plan_view.py`, `postmortem_view.py` | n/a | 0 B, 0 M, 0 m | **12/12 killed** | `inc12C/04-validation.md` |

- **Total mutants:** **33/33 killed** (0 survived, 0 timeout, 0 n/a).
  - `inc12A`: **12/12 killed** (strengthened `test_tc_8005` for `M04` first-project
    coincidence).
  - `inc12B`: **9/9 killed** (`test_tc_8035` simulates 1-tick delayed `Resize` settlement).
  - `inc12C`: **12/12 killed** (strengthened `test_tc_8060` to cross Jan 13 for `M01` and
    `test_tc_8068` to mutate a cache-hit list for `M11`).
- **Total active requirements:** 3 US (`US-6201`–`US-6203`), 14 HLR (`HLR-6201`–`HLR-6204`,
  `HLR-6210`–`HLR-6214`, `HLR-6220`–`HLR-6224`), 28 LLR; **42 active HLR+LLR (0 withdrawn)**.

## Full suite

Ran once on `f297903` across 6 balanced parallel chunks covering all 224 test files (`HOME`
isolated per chunk, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8).
- **Evidence:** `evidence/full-suite-batch12.txt`.
- **Result:** **7,504 passed, 64 skipped, 5 failed.**
  - Chunk 1 (38 files): 1,533 passed, 24 skipped, 3 failed.
  - Chunk 2 (38 files): 1,510 passed, 7 skipped, 1 failed.
  - Chunk 3 (37 files): 1,040 passed, 26 skipped, 0 failed.
  - Chunk 4 (37 files): 1,198 passed, 2 skipped, 1 failed.
  - Chunk 5 (37 files): 1,077 passed, 1 skipped, 0 failed.
  - Chunk 6 (37 files): 1,146 passed, 4 skipped, 0 failed.
- **0 real product defects.**
  - Skips are Windows-only arms and Playwright browser tests (run on CI with
    `TASKBOARD_REQUIRE_BROWSER=1`).
  - `test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` is the
    pre-existing local-clone check (`git config core.hooksPath` is unset locally; CI sets
    `git config core.hooksPath .githooks` in `.github/workflows/ci.yml`).

## Corrective pass (`R-BE-B12-1..2`)

`evidence/batch-end-fixes.md` — **0 source files modified, 2 pre-existing `KEYMAP` seat test
files re-baselined, 0 weakened assertions, 0 law guards modified.**
1. **`R-BE-B12-1` (`tests/test_present_html_export.py::test_TC_4751`, `test_TC_4752`,
   `test_TC_4753` `[80-gantt]` only, `inc12A` / `LLR-6201.1` / `LLR-4505.1`–`.2`):** added
   `H_OVERFLOW_AT_80 = {("gantt", 80)}` (moving `("gantt", 80)` out of `SHED_AT_80`, which
   retains `("kanban", 80)`) because primary `⇥ Layout` sits before `H` and fills the 25th
   seat on Gantt's 80-col bar, overflowing `H` into `+3` (`entries == base_entries`,
   `base_dropped == 2`, `dropped == 3`, `"H"` kept in `bar_keys("gantt", "primary")`). All
   other 19 `(view, width)` cells remain unchanged.
2. **`R-BE-B12-2` (`tests/test_r0_80x24_app.py::test_tc_7043_wide_help_unchanged`,
   `inc12A` / `LLR-6201.1` / `LLR-5909.6`):** re-baselined `view == "gantt"` only (keeping
   `kanban@196x62` and `kanban@194x29` row-for-row identical) to account for `+1` row in
   Gantt's `?` Help Keys band from `⇥   Layout` (`shift = -1` at `196×62`, 1-cell scrollbar
   glyph at `118×30`), pinning Legend/Example/Usage rows verbatim, `╰` and below verbatim,
   and `"⇥   Layout"` presence in Gantt's `#help-keys` band.

- **Verification re-runs:**
  - Both re-baselined test files (`test_present_html_export.py` + `test_r0_80x24_app.py`):
    **190 passed in 60.66s (0 failed)**.
  - Dependency manifest, privacy sweep, and all 3 Batch 12 suites (`test_requirements.py`,
    `test_privacy_sweep.py`, `test_batch12_inc12a.py`, `test_batch12_inc12b.py`,
    `test_batch12_inc12c.py`): **54 passed in 45.89s (0 failed)**.
  - All 9 law guards + privacy sweep (verified on identical `taskboard/` tree `f297903`,
    zero source edits since `inc12C`): **111 passed, 0 failed** (**0 new markup exemptions**,
    **0 new `.notify` call sites**).

## E2 extraction (`R-E2X-B12-1`)

`evidence/batch-end-e2-extraction.md` (raw report: `evidence/batch-end-e2-diff-report.md`):
- Ran `codewire_marks.py --layered` + `codewire_extract.py --layered --path taskboard` across
  all 3 Batch 12 prototype graphs (`inc12A/graph-12A.cw.md`, `inc12B/graph-12B.cw.md`,
  `inc12C/graph-12C.cw.md`) in a throwaway clone of `f297903` (deleted immediately).
- **Result:** `marks=20`, `graph_nodes=29`, `calls=20`, `findings=78` (`72` drift, `6` info),
  `parse_failures=0`, **0 real behavioral drift** (8 test-module functions outside
  `taskboard/` + 1 `class` node `plan._WorkdayTable`, 40 pre-existing unannotated params + 4
  unannotated returns, 9 `out:` shorthand artifacts, 7 pre-existing/nullable annotation
  shorthands, 3 untouched `render_view` defaults, 6 bare-container `Info` entries).

## Canon fold & `trace_check`

- **Canon (`REQUIREMENTS.md`):** appended **45 new rows** (3 US, 14 HLR, 28 LLR) and marked
  **18 pre-existing canon rows** with `(amended by 2026-12-23-batch-01, ...)` (`LLR-104.1`,
  `LLR-4407.15`, `LLR-4505.1`, `LLR-4505.2`, `LLR-5721.1`, `LLR-5721.4`, `LLR-5727.1`,
  `LLR-5727.2`, `LLR-5827.1`, `LLR-5829.2`, `LLR-5841.8`, `LLR-5842.8`, `LLR-5860.6`,
  `LLR-5909.6`, `LLR-5942.4`, `LLR-5942.5`, `LLR-5970.6`, `LLR-5983.3`; note: `inc12A`'s
  requirements table cited `LLR-202.2` by mistake — which governs Ribbon/statusline styling —
  so canon fold accurately amends `LLR-104.1`, `LLR-4505.1`, `LLR-4505.2`, and `LLR-5909.6`
  instead).
- **`trace_check --canon`** run across `inc12A`, `inc12B`, and `inc12C` against
  `--base 588823e --src taskboard --fixes .dev-flow/2026-12-23-batch-01/evidence/batch-end-fixes.md --canon REQUIREMENTS.md`:

```
trace_check: 3 US, 42 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

## What awaits CI (not yet observed locally)

This branch has **not been pushed** yet. Local verification ran on Linux x86_64, Python
3.14.10, without Playwright (and with local `git config core.hooksPath` unset). Pushing and
opening PR #18 will run CI on:
1. **`ubuntu-latest` (Python 3.12 + Playwright):** confirm **0 failed** across all 224 test
   files including `test_precommit_gate`, `test_milestone_row_at::test_AT_4602_folding`,
   `test_plan_view_app::test_tc_6818[burst-one-preview]`, `test_report_cli`, and Playwright
   browser tests under `TASKBOARD_REQUIRE_BROWSER=1`.
2. **`windows-latest` (Python 3.12 + Playwright):** confirm **0 failed** across all 224 test
   files, verifying `plan.schedule` `_WorkdayTable` headroom under `50 ms` on Windows CI,
   `PlanView` `_frame_cache` + sub-80-col clipping, `postmortem_view` `_HISTORY_CACHE`, and
   zero UTC-midnight / layout-settlement flakes.

## Deferred items

- **Windows Terminal manual checklist (batches 4–12):** deferred to the joint manual pass
  after Batch 12 merges (includes pressing `Tab` in Gantt `3` on a mixed board to toggle
  `Stages` ↔ `Tasks`, inspecting subtle dim header cues, and testing `p` Plan responsiveness
  and `r` Postmortem repeat opens).
- **Backlog item (B) / future batches:** awaits owner commissioning after PR #18 merges.
