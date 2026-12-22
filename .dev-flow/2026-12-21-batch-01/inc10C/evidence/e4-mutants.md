# Mutant battery — inc10C (batch 2026-12-21-batch-01)

Score: **10/10 killed** (0 survived/timeout). Every anchor verified unique (count == 1) before running in an isolated temp copy.

| Mutant | File | Change | Result | Summary |
|---|---|---|---|---|
| `M1-LLR-6020.1a` | `taskboard/models.py` | Drop cycle elimination in migrate_links | **KILLED** | `1 failed, 11 deselected in 0.52s` |
| `M2-LLR-6020.1b` | `taskboard/models.py` | Exit reverse-BFS unconditionally after 1 hop (misses 3-hop cycle) | **KILLED** | `1 failed, 11 deselected in 0.51s` |
| `M3-LLR-6020.2` | `taskboard/models.py` | Call is_open per edge instead of precomputed open_flag (O(E) regression) | **KILLED** | `1 failed, 11 deselected in 1.78s` |
| `M4-LLR-6021.1` | `taskboard/app.py` | Re-inline duplicated 5-tuple in TaskboardApp.check_action (E5-B9-3) | **KILLED** | `1 failed, 11 deselected in 0.51s` |
| `M5-LLR-6021.2` | `taskboard/modals.py` | Drop MILESTONE_CLASS_SUFFIX filter in HelpModal._need (E5-B9-4) | **KILLED** | `1 failed, 11 deselected in 0.85s` |
| `M6-LLR-6021.3` | `taskboard/models.py` | Drop .casefold() in models.fold_text (breaks Strasse parity) | **KILLED** | `1 failed, 11 deselected in 0.51s` |
| `M7-LLR-6022.1` | `taskboard/history.py` | Re-introduce unused KINDS dict in history.py (E5-B9-5) | **KILLED** | `1 failed, 11 deselected in 0.51s` |
| `M8-LLR-6022.2` | `taskboard/history.py` | Re-introduce dead try/except in history.note_failure (E5-B9-5) | **KILLED** | `1 failed, 11 deselected in 0.52s` |
| `M9-LLR-6023.1` | `tests/test_boards_backlog_round.py` | Restore unconditional uppercase path alias check on POSIX (TC-2409) | **KILLED** | `1 failed, 11 deselected in 0.60s` |
| `M10-LLR-6024.1` | `tests/test_present_milestone_row_at.py` | Compare Linux LF raw bytes directly to Windows CRLF deck_app (AT-4656) | **KILLED** | `1 failed, 11 deselected in 1.06s` |
