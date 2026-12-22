# Batch-end corrective pass — batch 2026-12-21-batch-01 (Batch 10)

The full suite ran once on `b255247` across 6 parallel balanced groups (217 test files, isolated
temp `HOME`s, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8):

- **Total:** 7,389 passed, 64 skipped (Windows-only + Playwright browser tests), 3 failed.
- **0 product defects.**
- **1 pre-existing local clone check (not a Batch 10 failure; passes on CI):**
  - `tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` —
    asserts local `git config core.hooksPath == .githooks`; `.github/workflows/ci.yml` sets it
    explicitly on CI runs, and the local checkout leaves hooks config to the operator (same
    pre-existing item noted in Batch 9 `05-batch-end.md`).
- **2 Batch-10 test re-baselines (0 product edits, 0 weakened assertions):**
  1. **R-BE-B10-1 (`tests/test_week_shift_app.py::test_TC_6124_LLR_5656_1_w_moves_a_week_through_cascade`,
     `inc10A` / `B8-2` / `LLR-6004.1`):** `when_strip_fixture.p0_cut` was a Batch 8 workaround
     specifically expecting `B8-2`'s clipped first-outcome line (`m change for… · u undo`). With
     `B8-2` fixed, `_cascade_toast` now reserves `#counter`'s post-notice width (96 cells at 118
     cols), so `week_later_dueonly` degrades cleanly on the ladder to `m change · u undo` and
     `week_later_milestone` shortens `Client A portal` → `Client` with zero `…` clipping. Updated
     the two expected strings to the exact unclipped ladder rungs.
  2. **R-BE-B10-2 (`tests/test_history_app_project.py::test_tc_7154_the_flow_view_unchanged`,
     `inc10B` / `B9-1` / `LLR-6013.1`):** `incR1/examples/examples.json`'s `flow_legacy_text`
     snapshot pinned `Backlog 17d` (calendar days, 2026-11-30 → 2026-12-17) before `B9-1`
     switched FLOW cycle times to working days (`13wd` on the default calendar). Re-baselined the
     single Backlog line in `want` from `  17d` → ` 13wd` (exact 68-cell width), keeping
     `mixed["flow"] == legacy["flow"]` and `mixed["flow68"][:len(want)] == want` unchanged.

## Verification re-run (targeted, 0 failed)

`env -u NO_COLOR PYTHONDONTWRITEBYTECODE=1 HOME=/tmp/tb-b10-befix2 .venv/bin/python -m pytest tests/test_week_shift_app.py tests/test_history_app_project.py -k "TC_6124 or TC_6125 or TC_6126 or tc_7154" -q`:

```
......                                                                   [100%]
6 passed, 40 deselected in 8.07s
```
