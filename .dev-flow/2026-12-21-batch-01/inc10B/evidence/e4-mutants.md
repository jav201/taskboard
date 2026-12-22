# Mutant battery — inc10B (batch 2026-12-21-batch-01)

Score: **16/16 killed** (0 survived/timeout). Every anchor verified unique (count == 1) before running in an isolated temp copy.

| Mutant | File | Change | Result | Summary |
|---|---|---|---|---|
| `M1-LLR-6010.1` | `taskboard/views.py` | Use calendar days in _roadblock_row open age | **KILLED** | `1 failed, 20 deselected in 0.63s` |
| `M2-LLR-6010.2` | `taskboard/views.py` | Drop max(0, ...) clamp on future opened date in _roadblock_row | **KILLED** | `1 failed, 20 deselected in 0.61s` |
| `M3-LLR-6011.1` | `taskboard/strip.py` | Use calendar days in strip.echo_entry resolve echo | **KILLED** | `1 failed, 20 deselected in 0.58s` |
| `M4-LLR-6011.2` | `taskboard/strip.py` | Drop max(0, ...) clamp on future rb.at in strip.echo_entry | **KILLED** | `1 failed, 20 deselected in 0.57s` |
| `M5-LLR-6012.1` | `taskboard/views.py` | Use calendar days for RETRO roadblock held time | **KILLED** | `1 failed, 20 deselected in 0.57s` |
| `M6-LLR-6012.2` | `taskboard/views.py` | Emit 0-wd late-stage line for weekend-only stage close in RETRO | **KILLED** | `1 failed, 20 deselected in 0.58s` |
| `M7-LLR-6012.3` | `taskboard/views.py` | Rank THREAD all-resolved fallback by calendar days instead of wd | **KILLED** | `1 failed, 20 deselected in 0.61s` |
| `M8-LLR-6013.1a` | `taskboard/views.py` | Count FLOW cycle times in calendar days instead of working days | **KILLED** | `1 failed, 20 deselected in 0.59s` |
| `M9-LLR-6013.1b` | `taskboard/views.py` | Round even-count FLOW median down instead of half-up (plan._median) | **KILLED** | `1 failed, 20 deselected in 0.60s` |
| `M10-LLR-6013.2` | `taskboard/views.py` | Restore old 3.5d legend row for FLOW view | **KILLED** | `1 failed, 20 deselected in 0.58s` |
| `M11-LLR-6013.3` | `taskboard/views.py` | Accept negative FLOW intervals (end < start) | **KILLED** | `1 failed, 20 deselected in 0.62s` |
| `M12-LLR-6014.1` | `taskboard/lens.py` | Return open board calendar unconditionally in LensBoard.calendar_for | **KILLED** | `1 failed, 20 deselected in 0.56s` |
| `M13-LLR-6014.2` | `taskboard/views.py` | Ignore LensBoard.calendar_for in _board_cal_for (B9-3 regression) | **KILLED** | `1 failed, 20 deselected in 0.56s` |
| `M14-LLR-6015.1` | `taskboard/lens.py` | Omit _baseline=False in LensBoard.__init__ (B9-5 regression) | **KILLED** | `1 failed, 20 deselected in 0.56s` |
| `M15-LLR-6015.2` | `taskboard/lens.py` | Strand log_next queue on LensBoard instead of delegating (B9-5 regression) | **KILLED** | `1 failed, 20 deselected in 0.55s` |
| `M16-LLR-6015.3` | `taskboard/views.py` | Restore throwaway Board construction in silent_wd(cal=None) (E5-B9-5 regression) | **KILLED** | `1 failed, 20 deselected in 0.61s` |
