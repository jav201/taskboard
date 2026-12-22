# Validation — inc10B (batch 2026-12-21-batch-01)

**Verdict: OK to advance (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Increment scope: working-days consistency across OPEN ROADBLOCKS open age, entry strip resolve
echo, RETRO facts/rows, THREAD longest-held, and FLOW view cycle times (`B9-2`, `B9-1`),
per-origin board calendar in the `#` lens (`B9-3`, `I-10-2`), lean `LensBoard` initialization
and `log_next` delegation (`B9-5`, `E5-B9-2`), and `models.default_calendar()` /
`views.MILESTONE_CLASS_SUFFIX` / `_ctx_cal` cleanups (`I-10-1`, `I-10-3`, `E5-B9-4/5`).

- **Source files changed (4, ≤ 4 cap):** `taskboard/models.py`, `taskboard/lens.py`,
  `taskboard/strip.py`, `taskboard/views.py`.
- **Requirements:** 2 US (`US-6003`–`US-6004`), 6 HLR (`HLR-6010`–`HLR-6015`), 15 LLR
  (`LLR-6010.1`–`LLR-6015.3`); 21 active requirements, 0 withdrawn.
- **Test cases:** `02-test-cases-10B.md` (21 rows, 100% full coverage).
- **Code-Wire graphs:** `graph-baseline-10B.cw.md` (`not read=0 nodes=20 entities=3 edges=19`)
  and `graph-10B.cw.md` (`not read=0 nodes=23 entities=4 edges=33`).
- **E3 design review:** `03-e3-review.md` — 0 BLOCKER, 0 MAJOR, 0 MINOR (shared interfaces
  `I-10-1`, `I-10-2`, `I-10-3` verified compatible with `inc10C`).

## Runs and evidence (Linux x86_64, Python 3.14.10, Textual 8.2.8, isolated `HOME`, `NO_COLOR` unset)

1. **RED baseline on `23cdba3` (before any source edit):** `evidence/e4-red.txt` (temp user
   paths redacted) — **21 failed, 0 passed** in 2.04 s on `tests/test_batch10_inc10b.py`.
2. **GREEN inc10B + all 12 touched/amended suites (4 parallel chunks):** `evidence/e4-green.txt`
   — **535 passed, 0 failed** total:
   - Chunk 1 (`test_batch10_inc10b`, `test_flow_view`, `test_entries`, `test_lens`,
     `test_lens_drawn`, `test_present_entries_views`, `test_present_entries_deck`,
     `test_holidays`, `test_history_log`): **407 passed** in 20.70 s.
   - Chunk 2 (`test_roadblock_workdays`, `test_stage_gantt_frame`): **50 passed** in 87.36 s.
   - Chunk 3 (`test_stage_gantt_lower`): **22 passed** in 55.11 s.
   - Chunk 4 (`test_entries_app`): **56 passed** in 59.77 s.
3. **All 9 law guards + privacy sweep:** `evidence/e5-law-guards.txt` — **111 passed, 0 failed**
   in 131.65 s (`test_markup_census`, `test_markup_sites`, `test_keymap`, `test_readme`,
   `test_colour_budget_app`, `test_hygiene`, `test_english`, `test_prism_laws`,
   `test_help_keys`, `test_privacy_sweep`).
4. **Mutant battery:** `evidence/e4-mutants.md` (runner `evidence/e4_mutants_10b.py`) —
   **16/16 killed** (0 survived, 0 timeout) in 15 s, covering every LLR negative control.

## E5 review

- Product diff audited line by line (`+127/-70` across `models.py`, `lens.py`, `strip.py`,
  `views.py`): zero dead code, zero markup-unsafe strings, zero privacy leaks, zero unintended
  scope creep, `Origin`'s 5-field `NamedTuple` preserved (`LLR-5625.1`), `views.py` → `plan`
  pure one-way import.
- Shipped tests re-baselined strictly for the amended working-days contracts (`B9-1`, `B9-2`)
  in `tests/test_flow_view.py`, `tests/entries_fixture.py`, `tests/r0b_fixture.py`, and
  `tests/test_roadblock_workdays.py` — every re-baseline computes expected values directly from
  `dates.workdays_between` on the fixture's own calendar with zero weakened assertions.

## What was not run

- The full ~7,300-test suite (runs once at batch end per dev-flow policy).
- Windows / Python 3.12 CI (runs when Batch 10 is pushed).
- `~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Run with `--req .dev-flow/2026-12-21-batch-01/inc10A/01-requirements.md .dev-flow/2026-12-21-batch-01/inc10B/01-requirements.md --base 488facf --src taskboard`:

```
trace_check: 4 US, 40 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
