# Corrections, Batch 13

Two existing test files required adjustments during full-suite and `E5-tests` validation of `inc13a` (committed prior to the `inc13a` E5 PASS seal; zero failures across 219 importer test files / 7,436 tests in `inc13b` E5 and zero failures across the remaining non-importer test files):

1. `tests/test_followup_notice.py::test_TC_6427`
   - **Cause:** Legacy assertion checked `added == ["boards/deep/board.json.corrupt"]`, which pinned the pre-existing `R-E3-4` bug where read-only `peek_board` created a `.corrupt` quarantine sidecar on disk when scanning an unreadable board file.
   - **Requirement:** `LLR-6304.1` (`peek_board` performs a single read-only pass and never writes quarantine sidecars).
   - **Files changed:** `tests/test_followup_notice.py` (updated assertion to `added == []`).

2. `tests/test_zz_regen_link_golden.py`
   - **Cause:** File held only `@pytest.mark.skip` manual regeneration helpers, so `E5-tests` (`tests_check.py`) rejected it for reporting zero executed tests when run standalone.
   - **Requirement:** `E5-tests` standalone importer-file execution check.
   - **Files changed:** `tests/test_zz_regen_link_golden.py` (added read-only `test_link_golden_holds_expected_sizes` verifying the committed golden fixture structure).
