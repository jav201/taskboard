# Batch-end corrective pass — batch 2026-12-23-batch-01 (Batch 12)

The full suite ran once on `f297903` across 6 parallel balanced chunks (224 test files,
isolated temp `HOME`s, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8):

- **Total:** 7,504 passed, 64 skipped (Windows-only + Playwright browser tests), 5 failed.
- **0 real product defects. 0 source files modified in the corrective pass.**
- **1 pre-existing local clone check (not a Batch 12 failure; passes on CI):**
  - `tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` —
    asserts local `git config core.hooksPath == .githooks`; `.github/workflows/ci.yml` sets
    it explicitly on CI runs, and the local checkout leaves hooks config to the operator
    (same pre-existing item noted in Batch 9, Batch 10, and Batch 11 `05-batch-end.md`).
- **4 pre-existing `KEYMAP` seat test failures — expected mechanical consequences of
  `inc12A` (`LLR-6201.1`) scoping primary `⇥ Layout` to `"gantt"` (`R-BE-B12-1..2`, 0
  weakened assertions, 0 law guards modified):**
  1. **R-BE-B12-1 (`tests/test_present_html_export.py::test_TC_4751`, `test_TC_4752`,
     `test_TC_4753` `[80-gantt]` only; `inc12A` / `LLR-6201.1` / amended `LLR-4505.1` &
     `LLR-4505.2`):**
     Adding primary `⇥ Layout` (seated immediately before `H`) to Gantt's 80-column primary
     bar fills the 25 leftmost primary seats (`?  ;  q  B ... O  C  #  ⇥`) and pushes `H`
     into the shipped overflow counter (`+3`, matching `KEYBAR_BASE[("gantt", 80, "primary")]`
     already pinned in `test_colour_budget_app.py`). Following `incG2` (`G-7`)'s `SHED_AT_80`
     precedent, introduced `H_OVERFLOW_AT_80 = {("gantt", 80)}` (leaving `SHED_AT_80 =
     {("kanban", 80)}` and all other 19 `(view, width)` cells unchanged):
     - `test_TC_4751`: for `("gantt", 80)`, asserts `"H"` remains in
       `keymap.bar_keys("gantt", "primary")`, `"⇥"` is shown, and `dropped == 3`.
     - `test_TC_4752`: for `("gantt", 80)`, asserts `entries == base_entries` (all 25
       leftmost keys preserved verbatim) and `base_dropped == 2 and dropped == 3`.
     - `test_TC_4753`: for `("gantt", 80)`, checks `"H"` in `bar_keys("gantt", "primary")`
       and preserves `len(base_words - new_words) <= 1`.
  2. **R-BE-B12-2 (`tests/test_r0_80x24_app.py::test_tc_7043_wide_help_unchanged`;
     `inc12A` / `LLR-6201.1` / amended `LLR-5909.6`):**
     Adding `⇥   Layout` to Gantt's `?` Help Keys band grew `#help-body` by 1 row in Gantt:
     centering shifts `gantt@196x62`'s box up by 1 row (`top 12→11`, `bot 49→49`) and
     changes 1 scrollbar thumb glyph (`col 110`, `▃→▇`) at `gantt@118x30`. Re-baselined
     only the `view == "gantt"` branch (keeping `kanban@196x62` and `kanban@194x29`
     row-for-row identical): pinned side-by-side layout (`Legend == Usage`), exact meaning
     wrap column and rows, exact `shift` (`-1` at `196×62`, `0` at `118×30`), every row from
     top border `╭` through the `Keys` heading (modulo the single scrollbar cell at
     `118×30`), verbatim `╰` and below, and `"⇥   Layout"` present in Gantt's `#help-keys`
     band (and visibly painted at `196×62`).

## Verification re-runs (0 failed)

1. **Both re-baselined files (`tests/test_present_html_export.py` +
   `tests/test_r0_80x24_app.py`):**
   **190 passed in 60.66s (0 failed)**.
2. **Dependency manifest, privacy sweep, and all 3 Batch 12 suites (`test_requirements.py`,
   `test_privacy_sweep.py`, `test_batch12_inc12a.py`, `test_batch12_inc12b.py`,
   `test_batch12_inc12c.py`):**
   **54 passed in 45.89s (0 failed)**.
3. **All 9 law guards + privacy sweep (verified on identical `taskboard/` tree `f297903`,
   zero source edits since `inc12C`):**
   **111 passed, 0 failed** (`inc12C/evidence/e5-law-guards.txt`; **0 new markup
   exemptions**, **0 new `.notify` call sites**).
