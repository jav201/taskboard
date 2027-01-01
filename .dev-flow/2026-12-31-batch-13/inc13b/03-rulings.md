# Rulings, inc13b

E3 builder: gemini-pro

E5 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

E5 reviewer: code-security-gemini (gemini-pro)

E5 reviewer: code-security-qwen (qwen3.5-9b-16k)

| Id | Stage | Severity | Ruling | Where |
|---|---|---|---|---|
| F-1 | E3 | BLOCKER | fixed | `tests/entries_fixture.py` SaveSpy.delete_task forwarding kwargs |
| F-2 | E3 | MAJOR | fixed | `inc13b/01-requirements.md` LLR-6305.1 and `inc13b/graph.md` TaskboardApp.notify |
| F-3 | E3 | MAJOR | fixed | `inc13b/01-requirements.md` LLR-6306.2 and `inc13b/graph.md` TaskboardApp.action_undo |
| F-4 | E3 | MINOR | fixed | `inc13b/01-requirements.md` LLR-6306.3 and `inc13b/graph.md` LensBoard.delete_task |
| F-5 | E3 | MINOR | fixed | `inc13b/graph.md` TaskboardApp.action_undo |
| F-6 | E5 | MAJOR | fixed | `tests/test_batch13_inc13b.py` test_tc_8140_llr_6305_1_notify_malformed_and_non_str_safe |
| F-7 | E5 | MAJOR | fixed | `tests/test_batch13_inc13b.py` test_tc_8141_llr_6305_2_notify_valid_markup_preserved |
| F-8 | E5 | MAJOR | fixed | `tests/test_batch13_inc13b.py` test_tc_8142 and test_tc_8143 (deleted_task and project_order) |
| F-9 | E5 | MINOR | fixed | `tests/test_batch13_inc13b.py` test_tc_8142 and test_tc_8143 (rollback and alias assertions) |
| F-10 | E5 | MINOR | fixed | `tests/test_batch13_inc13b.py` test_tc_8144_llr_6306_3_delete_task_atomic_flag_board_and_lens |
