# Corrections, Batch 14

No failures occurred in the batch-end full-suite verification (`222` importer test files / `7,463` tests passed in `inc14c` `E5-tests`, plus `7` remaining non-importer test files / `107` tests passed in `5.80s`; `229/229` test files, `7,570` tests, `0` failures).

Adjustments made and sealed during increment execution prior to each increment's `E5 PASS` seal:

1. `tests/test_modal_keys.py::INVENTORY` (`inc14b`)
   - **Cause:** New modal class `ContextMenu` added in `taskboard/modals.py` must be registered in the modal key-binding census.
   - **Requirement:** `LLR-6403.1`, `LLR-6403.3` (floating right-click context menu modal).
   - **Files changed:** `tests/test_modal_keys.py` (registered `"ContextMenu": {}`).

2. `tests/test_batch14_inc14a.py::test_tc_8203_llr_6401_3_left_click_selects_targets_and_ignores_invalid` (`inc14b`)
   - **Cause:** `inc14a` verified non-left board clicks using `button=3` before `inc14b` assigned right-click (`button=3`) to the context menu.
   - **Requirement:** `LLR-6401.3`, `LLR-6403.1`.
   - **Files changed:** `tests/test_batch14_inc14a.py` (updated the ignored non-left button assertion to middle-click `button=2`).

3. `tests/test_perf_floor.py::test_TC_5151_a_drag_selects_nothing` (`inc14c`, E3 ruling `F-2`)
   - **Cause:** `TC-5151` dragged from `(2, 5)` to `(60, 5)` on a populated Kanban board, which is now a valid Kanban card drag that commits on drop; `HLR-5006` / `LLR-5006.1` (`ALLOW_SELECT = False` and zero text selection during drag) remains intact.
   - **Requirement:** `LLR-6406.2`, `LLR-6406.4` (Kanban card drag without enabling Textual text selection).
   - **Files changed:** `tests/test_perf_floor.py` (verifies zero-repaint drag on empty Kanban canvas plus zero text-selection and zero pre-drop board repaints during `(2, 5) -> (60, 5)` card drag while keeping `ALLOW_SELECT = False`).

4. `taskboard/app.py::_board_drag_end` (`inc14c`, E5 ruling `F-17`)
   - **Cause:** Adding a new `self.notify(...)` call site on atomic save failure in `_board_drag_end` incremented the `app.py` `notify()` AST call-site count by 1 (`154` vs `153` shipped / `203` vs `202` total), failing `tests/test_tray_model.py::test_TC_6601_LLR_5801_1_call_sites_unchanged` and `tests/test_tray_app.py::test_AT_5801_every_notice_is_kept` during `inc14c` `E5-tests`.
   - **Requirement:** `LLR-6406.2` (rollback on write failure) and `HLR-5801` / `LLR-5801.1` (call-site census preserved).
   - **Files changed:** `taskboard/app.py` (reported rollback write failure via `self.say_outcome(..., undo=False)` so status line and notice tray record the error without modifying legacy HLR-5801 census tests), `tests/test_batch14_inc14c.py` (asserted save-failure status-line outcome).
