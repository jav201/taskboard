# Cases, inc13a

| Case | Example | Test | Full or partial |
|---|---|---|---|
| LLR-6301.1/1 | tracked hook mode 100755 and POSIX exec bit | tests/test_batch13_inc13a.py::test_tc_8101_llr_6301_1_hook_executable_permissions | full |
| LLR-6301.2/1 | python3 clean pass, leak refusal, and broken-stub fallback to python | tests/test_batch13_inc13a.py::test_tc_8102_llr_6301_2_hook_dispatches_python3_and_falls_back | full |
| LLR-6302.1/1 | existing local png opens via file URI off Windows and startfile on Windows | tests/test_batch13_inc13a.py::test_tc_8103_llr_6302_1_open_local_image_portable_fallback | full |
| LLR-6302.2/1 | hostile paths, symlink to svg, and webbrowser.Error rejected in task and project image openers | tests/test_batch13_inc13a.py::test_tc_8104_llr_6302_2_image_open_hostile_and_symlink_guards | full |
| LLR-6303.1/1 | unwritable POSIX directory raises PermissionError promptly | tests/test_batch13_inc13a.py::test_tc_8105_llr_6303_1_file_lock_posix_permission_fast_fail | full |
| LLR-6303.2/1 | simulated Windows transient retry succeeds and persistent retry times out with busy error | tests/test_batch13_inc13a.py::test_tc_8106_llr_6303_2_file_lock_windows_retries_permission_error | full |
| LLR-6304.1/1 | peek rejects FIFO, directory, dangling symlink, loop, null byte, and reads regular board once | tests/test_batch13_inc13a.py::test_tc_8107_llr_6304_1_peek_board_single_read_and_non_regular_reject | full |
| LLR-6304.2/1 | Board.load rejects FIFO, directory, dangling symlink without seeding, loop, null byte, and honest warning | tests/test_batch13_inc13a.py::test_tc_8108_llr_6304_2_board_load_non_regular_and_warn_copy | full |
| LLR-6304.3/1 | quarantine skips FIFO, directory, null byte, and backup symlink while copying valid corrupt file | tests/test_batch13_inc13a.py::test_tc_8109_llr_6304_3_quarantine_corrupt_file_guards | full |
| LLR-6304.4/1 | file_state, tags_in_use, lens._read_board_path, and lens jump reject FIFO and dangling symlink | tests/test_batch13_inc13a.py::test_tc_8110_llr_6304_4_file_state_tags_and_lens_non_regular | full |
