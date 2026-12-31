# Rulings, inc13a

E3 builder: gemini-pro

E5 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

E5 reviewer: code-security-gemini (gemini-pro)

E5 reviewer: code-security-qwen (qwen3.5-9b-16k)

| Id | Stage | Severity | Ruling | Where |
|---|---|---|---|---|
| F-1 | E3 | BLOCKER | fixed | `inc13a/01-requirements.md` LLR-6302.2 and `inc13a/graph.md` TaskboardApp._open_local_image |
| F-2 | E3 | MAJOR | fixed | `inc13a/01-requirements.md` LLR-6304.4 and `inc13a/graph.md` file_state, TaskboardApp.action_details |
| F-3 | E3 | MAJOR | fixed | `inc13a/01-requirements.md` LLR-6304.1, LLR-6304.2 and `inc13a/graph.md` peek_board, Board.load |
| F-4 | E3 | MAJOR | fixed | `inc13a/01-requirements.md` LLR-6304.1, LLR-6304.3 and `inc13a/graph.md` peek_board, Board._from_raw, _quarantine_corrupt_file |
| F-5 | E3 | MAJOR | fixed | `inc13a/01-requirements.md` LLR-6301.2 and `inc13a/graph.md` pre_commit_hook |
| F-6 | E3 | MAJOR | fixed | `inc13a/01-requirements.md` LLR-6302.2, LLR-6304.4 and `inc13a/graph.md` _pinfo_open_images_raw, tags_in_use, _read_board_path |
| F-7 | E3 | MINOR | fixed | `inc13a/01-requirements.md` LLR-6304.2 and `inc13a/graph.md` TaskboardApp._warn_if_rescued |
| F-8 | E3 | MINOR | fixed | `inc13a/01-requirements.md` LLR-6303.1, LLR-6303.2, LLR-6304.1, LLR-6304.2 and `inc13a/graph.md` peek_board, Board.load |
| F-9 | E5 | MAJOR | fixed | `taskboard/models.py` _quarantine_corrupt_file |
| F-10 | E5 | MAJOR | fixed | `taskboard/models.py` _quarantine_corrupt_file |
| F-11 | E5 | MAJOR | fixed | `taskboard/boards.py` file_state |
| F-12 | E5 | MAJOR | fixed | `taskboard/app.py` open_all_images_raw and _pinfo_open_images_raw |
| F-13 | E5 | MAJOR | fixed | `tests/test_batch13_inc13a.py` test_tc_8110_llr_6304_4_file_state_tags_and_lens_non_regular |
| F-14 | E5 | MAJOR | fixed | `tests/test_batch13_inc13a.py` test_tc_8102, test_tc_8104, test_tc_8109, test_tc_8110 |
| F-15 | E5 | MINOR | fixed | `tests/test_batch13_inc13a.py` test_tc_8102_llr_6301_2_hook_dispatches_python3_and_falls_back |
| F-16 | E5 | MINOR | fixed | `tests/test_batch13_inc13a.py` test_tc_8103 and test_tc_8110 |
