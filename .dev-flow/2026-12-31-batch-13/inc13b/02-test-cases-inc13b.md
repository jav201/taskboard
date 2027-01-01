# Cases, inc13b

| Case | Example | Test | Full or partial |
|---|---|---|---|
| LLR-6305.1/1 | malformed markup, lone closing tag, control chars, and non-str inputs downgrade safely in Toast.render | tests/test_batch13_inc13b.py::test_tc_8140_llr_6305_1_notify_malformed_and_non_str_safe | full |
| LLR-6305.2/1 | valid markup keeps toolkit markup enabled and records parsed plain text in tray and toast | tests/test_batch13_inc13b.py::test_tc_8141_llr_6305_2_notify_valid_markup_preserved | full |
| LLR-6306.1/1 | all 7 remaining undo branches call Board.save_atomic once with zero Board.save calls | tests/test_batch13_inc13b.py::test_tc_8142_llr_6306_1_all_seven_undo_branches_atomic | full |
| LLR-6306.2/1 | all 7 undo branches roll back memory, clear log queue, restore stack, preserve disk, and warn plain on atomic failure | tests/test_batch13_inc13b.py::test_tc_8143_llr_6306_2_all_seven_undo_branches_rollback_and_clear_log | full |
| LLR-6306.3/1 | Board.delete_task and LensBoard.delete_task honor atomic=True vs default atomic=False | tests/test_batch13_inc13b.py::test_tc_8144_llr_6306_3_delete_task_atomic_flag_board_and_lens | full |
