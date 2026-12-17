# CI after the merge — batch 2026-12-11-batch-02 (main 3e5cfa0, run 50095566454)

Pushed and merged on the owner's approval (2026-12-17). `gh run view 50095566454 --log-failed`:

```
4 failed, 4901 passed, 39 skipped in 1652.59s (0:27:32)
FAILED tests/test_boards_backlog_round.py::test_TC_2409_the_markers
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]
FAILED tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck
```

**Compared with the previous run on main** (49607227499, `d204cc2`), which had 5 failed and
4675 passed:
- the same four failures;
- plus `tests/test_milestones.py::test_AT_601…`, a date assertion (`2026-12-21` against
  `2026-12-20`) that does not recur here.

**Compared with the local runs:**
- Locally there are the same four failures, plus `test_precommit_gate`, which passes on CI.
- No failure is new with this batch.
