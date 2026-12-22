# Validation — inc10C (batch 2026-12-21-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: `models.migrate_links` bitmask reverse-BFS optimization (`TC-518`, `D-526`),
remaining Batch 9 simplicity cleanup (`B9-6`: `E5-B9-3/4/5` across `app.py`, `modals.py`,
`history.py`, and `models.py`), and cross-platform Linux/Windows CI parity (`TC-2409`,
`AT-4656`).

- **Source files changed (4, ≤ 4 cap):** `taskboard/models.py`, `taskboard/app.py`,
  `taskboard/modals.py`, `taskboard/history.py`.
- **CI test files updated (2):** `tests/test_boards_backlog_round.py` (`TC-2409`),
  `tests/test_present_milestone_row_at.py` (`AT-4656`).
- **Requirements:** 1 US (`US-6005`), 5 HLR (`HLR-6020`–`HLR-6024`), 9 LLR
  (`LLR-6020.1`–`LLR-6024.1`); 14 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-10C.md` (14 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-10C.cw.md` (`not read=0 nodes=6 entities=4 edges=4`)
  and `graph-10C.cw.md` (`not read=0 nodes=6 entities=4 edges=5`).

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `d5ca2af` (before any source/test edit):** `evidence/e4-red.txt` (temp
   user paths redacted) — **12 failed, 0 passed** in 17.55 s on `tests/test_batch10_inc10c.py`
   (including `TC-7700`: 320,000 `is_open` calls; `TC-7701`: rotating min CPU 1.41 s ≥ 0.5 s;
   `TC-2409` and `AT-4656` failing on Linux).
2. **GREEN inc10C + all 7 touched suites:** `evidence/e4-green.txt` — **289 passed, 1 skipped
   (Windows-only), 0 failed**:
   - Chunk 1 (`test_batch10_inc10c`, `test_link_migration`, `test_boards_backlog_round`,
     `test_present_milestone_row`, `test_present_milestone_row_at`, `test_palette_seat_units`,
     `test_history_log`, `test_privacy_sweep`): **269 passed, 1 skipped** in 44.09 s.
   - Chunk 2 (`test_r0_80x24_app`): **20 passed** in 30.32 s.
3. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed, 0 failed**
   in 130.54 s (`test_markup_census`, `test_markup_sites`, `test_keymap`, `test_readme`,
   `test_colour_budget_app`, `test_hygiene`, `test_english`, `test_prism_laws`,
   `test_help_keys`, `test_privacy_sweep`).
4. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_10c.py`) —
   **10/10 killed** (0 survived, 0 timeout) in 10 s on the final tree.

## E5 review

- Product diff audited line by line (`+52/-38` across `models.py`, `app.py`, `modals.py`,
  `history.py`): zero dead code, zero private cross-module imports (`keymap._fold` removed from
  `app.py`), single source of truth for `SCREEN_KEYS` and `MILESTONE_CLASS_SUFFIX`, zero
  markup-unsafe strings, zero privacy leaks.
- `TC-2409` and `AT-4656` were strengthened rather than weakened: `TC-2409` now verifies both
  POSIX case-sensitivity and patched case-folding on Linux (plus native case-folding on
  Windows), and `AT-4656` verifies raw OS-native bytes plus both LF (`deck_l0`) and CRLF
  (`deck_app`) SHA-256 digests across views 1, 2 and 3.

## What was not run

- The full ~7,300-test suite (runs once next, at Batch 10 End).
- Windows / Python 3.12 CI (runs when Batch 10 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Run with `--req .dev-flow/2026-12-21-batch-01/inc10A/01-requirements.md .dev-flow/2026-12-21-batch-01/inc10B/01-requirements.md .dev-flow/2026-12-21-batch-01/inc10C/01-requirements.md --base 488facf --src taskboard`:

```
trace_check: 5 US, 54 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
