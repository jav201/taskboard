# Mutant battery — inc10A (batch 2026-12-21-batch-01)

Score: **7/7 killed** (0 survived, 0 timeout). Every anchor verified unique (count == 1) before running in an isolated temp copy.

| Mutant | File | Change | Result | Summary |
|---|---|---|---|---|
| `M1-LLR-6001.1/2/3` | `taskboard/keymap.py` | Re-introduce Spanish word 'avisos' on y row | **KILLED** | `2 failed, 9 passed, 22 deselected in 2.11s` |
| `M2-LLR-6001.4` | `README.md` | Restore 'or a Spanish word' in README ctrl+p row | **KILLED** | `1 failed, 23 deselected in 0.53s` |
| `M3-LLR-6002.1/2` | `taskboard/postmortem_view.py` | Restore 53-char wrapped Scroll description in PM_KEYS | **KILLED** | `4 failed, 20 deselected in 2.25s` |
| `M4-LLR-6003.1/2/3` | `taskboard/history.py` | Restore 116-char clipped FULL_MESSAGE | **KILLED** | `6 failed, 18 deselected in 1.60s` |
| `M5-LLR-6004.1/3` | `taskboard/app.py` | Omit with_notice=True in _cascade_toast (B8-2 regression) | **KILLED** | `2 failed, 4 passed, 18 deselected in 2.01s` |
| `M6-LLR-6004.2` | `taskboard/app.py` | Ignore existing notices in _counter_text | **KILLED** | `4 failed, 1 passed, 19 deselected in 1.27s` |
| `M7-LLR-6005.1/2` | `taskboard/app.py` | Revert Plan keep undo to non-atomic board.save() (B8-5 regression) | **KILLED** | `2 failed, 22 deselected in 2.83s` |
