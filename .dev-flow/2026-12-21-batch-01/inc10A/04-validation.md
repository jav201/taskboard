# Validation — inc10A (batch 2026-12-21-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: English-only `ctrl+p` palette (`A-R0a-4`), Batch 9's two visual nits
(`POSTMORTEM KEYS` Scroll line wrap and `Transition log` 32 MiB `FULL_MESSAGE` truncation),
first-outcome cascade room (`B8-2`), and atomic Plan keep undo (`B8-5`).

- **Source files changed (4, ≤ 4 cap):** `taskboard/keymap.py`, `taskboard/postmortem_view.py`,
  `taskboard/history.py`, `taskboard/app.py` *(+ `README.md`)*.
- **Requirements:** 2 US (`US-6001`–`US-6002`), 5 HLR (`HLR-6001`–`HLR-6005`), 14 LLR
  (`LLR-6001.1`–`LLR-6005.2`); 19 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-10A.md` (19 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-10A.cw.md` and `graph-10A.cw.md` both lint
  `not read=0 nodes=6 entities=5 edges=5`.

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `1918093` (before any source edit):** `evidence/e4-red.txt` (temp user
   paths redacted) — **24 failed, 0 passed** on `tests/test_batch10_inc10a.py`.
2. **GREEN inc10A + unit & palette suites:** `evidence/e4-green.txt` — **168 passed, 0 failed**
   in 70.67 s (`tests/test_batch10_inc10a.py` 24/24, `tests/test_palette_seat_units.py`,
   `tests/test_history_log.py`, `tests/test_postmortem_view_units.py`, and all 9 amended tests
   of `tests/test_palette_seat_app.py`).
3. **GREEN remaining amended shipped app tests:** `evidence/e4-green-amended.txt` — **27 passed,
   0 failed** in 38.02 s (`tests/test_history_app_project.py`, `tests/test_plan_keep_app.py`,
   `tests/test_postmortem_view_app.py`).
4. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed, 0 failed**
   in 132.64 s (`test_markup_census`, `test_markup_sites`, `test_keymap`, `test_readme`,
   `test_colour_budget_app`, `test_hygiene`, `test_english` with `Key(words=...)` exemption
   removed, `test_prism_laws`, `test_help_keys`, `test_privacy_sweep`).
5. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_10a.py`) — **7/7
   killed** (0 survived, 0 timeout). First pass caught a stale local-variable bug in
   `test_at_6004_tc_7512` (`M5-LLR-6004.1/3` survived); fixed to mutate
   `app.board.task_by_id("t1")` and re-ran to 7/7 killed.

## E5 review

- Diff audited line by line (`+25/-26` across the 4 source files + `README.md`): zero dead code,
  zero markup-unsafe strings, zero privacy leaks, zero unintended scope creep.
- Amended shipped Batch 9 tests updated strictly for the 4 owner-amended contracts (`LLR-5902.3`,
  `LLR-5905.5`, `LLR-5919.1`, `LLR-5982.9`) plus `B8-5` (`LLR-6005.1`); no test weakened
  (`LLR-5902.9` accent-blind and `LLR-5902.10` any-order tests preserved on English queries;
  `test_english.py` strengthened by removing the `R-E4-B9-4` exemption).

## What was not run

- The full ~7,300-test suite (runs once at batch end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 10 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Run with `--req .dev-flow/2026-12-21-batch-01/inc10A/01-requirements.md --base 488facf --src taskboard`:

```
trace_check: 2 US, 19 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
