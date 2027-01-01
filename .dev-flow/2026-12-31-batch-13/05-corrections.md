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

3. `tests/test_batch10_inc10b.py::test_tc_7609_flow_negative_weekend_and_edge_date_intervals` and `tests/test_roadblock_workdays.py::test_tc_7060/7064/7066` (remote CI 2027-01-01 UTC rollover)
   - **Cause:** On remote CI (`ubuntu-latest` and `windows-latest`, run `53085321724`), UTC crossed into `2027-01-01`, shifting `models._board_holidays`'s `[today.year - 1, today.year + 8]` window from `2025..2034` to `2026..2035` and changing year-1/year-9999 workday counts by `+16` / `-15` against frozen 2026 `examples.json` fixtures because those tests built `board_calendar` without freezing `models.date`.
   - **Requirement:** Cross-platform CI determinism across year boundaries (`LLR-6013.3`, `LLR-5960.5`).
   - **Files changed:** `tests/test_batch10_inc10b.py`, `tests/test_roadblock_workdays.py` (froze `models.date` to the fixture date and cleared `_board_holidays` cache before building `board_calendar`).
