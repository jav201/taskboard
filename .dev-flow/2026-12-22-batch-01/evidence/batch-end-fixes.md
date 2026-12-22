# Batch-end corrective pass — batch 2026-12-22-batch-01 (Batch 11)

The full suite ran once on `642f1a1` across 6 parallel balanced groups (221 test files,
isolated temp `HOME`s, `NO_COLOR` unset, Linux x86_64, Python 3.14.10, Textual 8.2.8):

- **Total:** 7,444 passed, 64 skipped (Windows-only + Playwright browser tests), 21 failed.
- **0 real product defects.**
- **1 pre-existing local clone check (not a Batch 11 failure; passes on CI):**
  - `tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script` —
    asserts local `git config core.hooksPath == .githooks`; `.github/workflows/ci.yml` sets
    it explicitly on CI runs, and the local checkout leaves hooks config to the operator
    (same pre-existing item noted in Batch 9 and Batch 10 `05-batch-end.md`).
- **9 deck SHA-256 golden failures — resolved cleanly by 1 small CSS scoping refinement
  (`R-BE-B11-1`, 0 golden hashes modified):**
  1. **R-BE-B11-1 (`taskboard/report_deck.py`, `inc11D` / `LLR-3105.1` / `LLR-6133.1`):**
     `inc11D` had placed `.pi-deck` CSS rules unconditionally inside `CSS`, shifting the
     SHA-256 bytes of decks whose projects carry zero Project Info. Moved `.pi-deck` and its
     mobile `@media (max-width:700px)` rule into `PI_DECK_CSS`, and emitted
     `CSS + PI_DECK_CSS` in `render(d)` only when `any(p.get("info") for p, _ in entries)`.
     Decks without Project Info are now 100% byte-for-byte identical to `main` `1bf4ae8`,
     restoring all 9 deck golden tests (`AT-4656`, `TC-4931[1,2,3]`, `TC-7708`, `TC-6048`,
     `TC-6054`, `AT-5636`, `TC-6067`) without modifying a single golden hash.
- **11 pre-existing `KEYMAP` seat test failures — expected from `inc11B`'s `D Project info`
  row (`R-BE-B11-2..7`, 0 weakened assertions):**
  2. **R-BE-B11-2 (`tests/test_added_list.py::test_TC_4321_N_is_one_global_key_of_the_seat`,
     `inc11B` / `LLR-6110.1`):** inserted `"D"` immediately after `"r"` in the pinned
     `global_keys("gantt")` list.
  3. **R-BE-B11-3 (`tests/test_batch10_inc10a.py::test_tc_7501_seat_words_english_only`,
     also exercised by `test_at_6001_english_only_palette_guard_and_readme`, `inc11B` /
     `LLR-6110.1`):** pinned `inc11B`'s strictly English `D` extra words
     `["dossier", "brief", "notes", "links", "info", "wiki"]` (read from
     `inc11B/examples/examples.json`) alongside `inc10A`'s 8 rows (`+ 1` row total).
  4. **R-BE-B11-4 (`tests/test_plan_keep_units.py::test_tc_6861_the_seat_q_row_and_the_help`
     `[seat]` and `[help-76]`, `inc11B` / `LLR-6110.1`):** pinned `D Project info` between
     `r Postmortem` and `Q New project` (`order[at - 1] == d_row`, `order[at - 2] == r_row`,
     `order[at - 3] == p`), and excluded `D Project info` alongside `^p Palette` and
     `r Postmortem` when isolating P3's pre-R0a/R3a/11B help packing at width 76.
  5. **R-BE-B11-5 (`tests/test_plan_keep_app.py::_help_entries`, fixing
     `test_tc_6861_the_help_pinned_line_is_visible[80x24, 110x24, 118x30]` and
     `test_at_5851_q_is_new_project`, `inc11B` / `LLR-6110.1`):** inserted `D Project info`
     immediately after `r Postmortem` so `_help_entries()` matches
     `r0a.ex("global", "gantt", "r0a")`.
  6. **R-BE-B11-6 (`tests/test_postmortem_view_units.py::test_tc_7413_also_only_on_the_r_row`,
     `inc11B` / `LLR-6110.1`):** updated seat length to `ex("seat", "keymap_len_after") + 1`
     (78) and pinned the exact `also` map to `{"postmortem": "the P list", "project_info":
     "the P list"}` (every other row strictly `""`).
  7. **R-BE-B11-7 (`tests/test_stage_gantt_keys.py::test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings`,
     `inc11B` / `LLR-6110.1`):** updated `len(KEYMAP)` to
     `MERGED_KEYMAP_LEN + 2 + 1 + 1 + 1 + 1 + 1` (78) and pinned
     `[k.keys for k in KEYMAP].count("D") == 1`.

## Verification re-runs (0 failed)

1. **All 20 fixed tests + `test_batch11_inc11d.py` + `test_report_deck.py`:**
   **47 passed, 4 skipped (Playwright), 0 failed** in 15.53 s.
2. **`inc11D` mutant battery (`e4_mutants_11d.py`) after `R-BE-B11-1`:**
   **15/15 killed** (0 survived).
3. **Colour budget law guard (`test_colour_budget_app.py`):**
   **24 passed, 0 failed** in 4.83 s.
4. **Remaining 8 law guards + privacy sweep + `test_requirements.py` + all 4 Batch 11 suites
   (`inc11A`–`inc11D`):**
   **164 passed, 0 failed** in 163.23 s (**188 passed, 0 failed** combined across all 9 law
   guards, privacy sweep, `test_requirements`, and `inc11A`–`inc11D`; **0 new markup
   exemptions**).
