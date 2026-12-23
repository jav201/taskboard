# Validation — inc12B (batch 2026-12-23-batch-01)

Zero-flake cross-platform CI determinism and `CaptureView._flush` autosave timer hygiene
(`US-6202`, `HLR-6210..6214`, `LLR-6210.1..6214.2`, `AT-6210..6214`, `TC-8030..TC-8037`).

## Scope & slice verification

- **Source files modified (1 ≤ 4 cap):**
  - `taskboard/app.py` (`CaptureView._flush`: stops and clears `self._timer` on clean no-op `not self._unsaved()` and after successful `inbox.write_pad`; preserves `OSError` warning and `_quit_armed` semantics; 0 new `.notify` sites, 0 new markup sites).
- **Test files updated / added:**
  - Added: `tests/test_batch12_inc12b.py` (`13` tests: `TC-8030..TC-8037`, `AT-6210..AT-6214`).
  - Updated: `tests/test_report_cli.py` (removed import-time frozen `TODAY`; added `(day_before, day_after)` bracketing in `cli(...)` and `resolve_report_day` across all CLI report assertions including `test_TC_4107`).
  - Updated: `tests/test_plan_view_app.py` (added deterministic `_run_burst_deterministic` timer spy pinning `IDLE_MS == 120` and intermediate `.stop()` calls, wired into `test_tc_6818[burst-one-preview]` and `test_at_5842_the_bars_live`).
  - Updated: `tests/test_milestone_row_at.py` (`board_frame` pauses and verifies `#viewport.size.height >= target_vp_h` after `pilot.resize_terminal(*grown)` before calling `app.refresh_view()`, eliminating the `test_AT_4602_folding` stale-height race from `main` CI `51356461536`).
  - Updated: `tests/test_postmortem_bounds.py` (added CPU-independent `test_tc_7256_deterministic_op_counts` and `test_tc_7257_deterministic_op_counts` alongside the existing 200 ms wall-clock tests, closing `B9-7`).

## Evidence summary

| Gate | Artifact / command | Result |
|---|---|---|
| RED baseline (before implementation, on `054aa83`) | `.dev-flow/2026-12-23-batch-01/inc12B/evidence/e4-red.txt` | **13 failed in 2.36s** (100% RED on base) |
| GREEN `inc12B` suite | `.dev-flow/2026-12-23-batch-01/inc12B/evidence/e4-green.txt` | **13 passed in 12.29s** |
| Targeted mutant battery (`M01..M09`) | `.dev-flow/2026-12-23-batch-01/inc12B/evidence/e4-mutants.md` | **9/9 killed, 0 survived** in `12s` (including CPU-independent `M08` `DAY_BY_DAY` and `M09` nested `weeks × entries` scan) |
| Touched existing suites | `.dev-flow/2026-12-23-batch-01/inc12B/evidence/e5-touched-suites.txt` | **90 passed, 1 skipped** (`test_AT_4106` browser skip) across `test_plan_quit_app`, `test_report_cli`, `test_milestone_row_at`, `test_postmortem_bounds` + **12 passed** across `test_tc_6818` & `test_at_5842` (**0 failed**) |
| 9 law guards + privacy sweep | `.dev-flow/2026-12-23-batch-01/inc12B/evidence/e5-law-guards.txt` | **111 passed in 132.28s** (`test_keymap`, `test_colour_budget_app`, `test_help_keys`, `test_readme`, `test_markup_census`, `test_markup_sites`, `test_hygiene`, `test_english`, `test_prism_laws`, `test_privacy_sweep`) |
| Traceability check | `trace_check.py --req .dev-flow/2026-12-23-batch-01/inc12B/01-requirements.md --base 43e440c --src taskboard` | Verified post-commit (`0 gap(s)`) |
| Privacy & hygiene sweep | Case-insensitive grep over diff + new files + `test_privacy_sweep.py` | **0 leaks** |

## Requirement coverage matrix

| Req ID | Verified by | Negative control / mutant | Status |
|---|---|---|---|
| `HLR-6210` / `LLR-6210.1` | `TC-8030`, `AT-6210`, `test_plan_quit_app::test_tc_6909` | `M01-LLR-6210.1-flush-timer-write`, `M02-LLR-6210.1-flush-timer-noop` (KILLED) | PASS |
| `LLR-6210.2` | `TC-8031`, `AT-6210`, `test_hygiene` | `M03-LLR-6210.2-flush-oserror` (KILLED) | PASS |
| `HLR-6211` / `LLR-6211.1` | `TC-8032`, `AT-6211` | `M04-LLR-6211.1-mixed-dates`, `M05-LLR-6211.1-bracket` (KILLED) | PASS |
| `LLR-6211.2` | `TC-8033`, `AT-6211`, `test_report_cli` | Bracketed `cli(...)` + `test_TC_4107` byte equality | PASS |
| `HLR-6212` / `LLR-6212.1` | `TC-8034`, `AT-6212`, `test_plan_view_app` (`test_tc_6818`, `test_at_5842`) | `M06-LLR-6212.1-no-stop` (KILLED) + `0.15 s` stall arm | PASS |
| `HLR-6213` / `LLR-6213.1` | `TC-8035`, `AT-6213`, `test_milestone_row_at` (`test_AT_4601`, `test_AT_4602`) | `M07-LLR-6213.1-no-pause` (KILLED) + delayed-resize simulation | PASS |
| `HLR-6214` / `LLR-6214.1` | `TC-8036`, `AT-6214`, `test_postmortem_bounds::test_tc_7256_*` | `M08-LLR-6214.1-day-by-day` (KILLED, CPU-independent) | PASS |
| `LLR-6214.2` | `TC-8037`, `AT-6214`, `test_postmortem_bounds::test_tc_7257_*` | `M09-LLR-6214.2-wide-rescan` (KILLED, CPU-independent) | PASS |
