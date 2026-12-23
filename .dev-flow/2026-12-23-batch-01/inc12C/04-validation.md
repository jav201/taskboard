# Validation — inc12C (batch 2026-12-23-batch-01)

Plan & Postmortem speed and small guards (`US-6203`, `HLR-6220..6224`, `LLR-6220.1..6224.2`,
`AT-6220..6224`, `TC-8060..TC-8069`; `B8-4`, `B8-6`, `B8-7`, `B9-8`).

## Scope & slice verification

- **Source files modified (3 ≤ 4 cap):**
  - `taskboard/plan.py` (added private `_WorkdayTable` ordinal workday lookup inside `schedule`/`_layout`/`_window`/`_blocks` with `Calendar` subclass and out-of-window fallback; added `B8-6` `date.min`/`date.max` guards in `_blocks`, `_window`, `_real_days`, and `schedule`).
  - `taskboard/plan_view.py` (added `B8-4` `_frame_cache` on `PlanView` caching `ax`, `geo`, `head`, `keys`, invariant footer tail, and per-line `bar_cache`; added `B8-7` `text-wrap: nowrap; text-overflow: clip;` on `#pv-head`/`#pv-bars`/`#pv-foot` and horizontal bar clipping to `max(0, w - widths.field)` below 80 cols).
  - `taskboard/postmortem_view.py` (added `B9-8` bounded 16-entry `stat`-keyed `_HISTORY_CACHE` + `_clear_history_cache()` in `compile_for` keyed by `(resolved_path, st_mtime_ns, st_size, id(history.read))`).
- **Test files added / re-baselined:**
  - Added: `tests/test_batch12_inc12c.py` (`15` tests: `TC-8060..TC-8069`, `AT-6220..AT-6224`).
  - Re-baselined (declared `LLR-5970.6` / `LLR-5983.3` amendment for `B9-8`): `tests/test_postmortem_view_app.py` (`test_tc_7405`, `test_at_5983`, `test_tc_7466`: unchanged `history.jsonl` hits cache (`1` read, `2` compiles); `test_tc_7405` strengthened to append a record and assert `2` reads / `3` compiles).

## Evidence summary

| Gate | Artifact / command | Result |
|---|---|---|
| RED baseline (before implementation, on `04f4710`) | `.dev-flow/2026-12-23-batch-01/inc12C/evidence/e4-red.txt` | **15 failed in 6.67s** (100% RED on base) |
| GREEN `inc12C` suite | `.dev-flow/2026-12-23-batch-01/inc12C/evidence/e4-green.txt` | **15 passed in 17.78s** |
| Targeted mutant battery (`M01..M12`) | `.dev-flow/2026-12-23-batch-01/inc12C/evidence/e4-mutants.md` | **12/12 killed, 0 survived** (`M01` and `M11` initially survived; tightened `test_tc_8060` to cross Jan 13 and `test_tc_8068` to mutate a cache-hit list before a 3rd call, then killed both) |
| Touched existing suites | `.dev-flow/2026-12-23-batch-01/inc12C/evidence/e5-touched-suites.txt` | **104 passed** (`test_plan_schedule`, `test_plan_view_units`), **6 passed / 1 windows-only skipped** (`test_plan_view_app`), **8 passed** (`test_postmortem_view_app`), **0 failed**; measured `keystroke` `25.57 ms → 12.6 ms`, `schedule_fit` `1.8 ms`, `schedule_late` `2.8 ms`, `TC-7464` big-board open `474 ms → 273.1 ms` |
| 9 law guards + privacy sweep | `.dev-flow/2026-12-23-batch-01/inc12C/evidence/e5-law-guards.txt` | **111 passed in 133.90s** (`test_keymap`, `test_colour_budget_app`, `test_help_keys`, `test_readme`, `test_markup_census`, `test_markup_sites`, `test_hygiene`, `test_english`, `test_prism_laws`, `test_privacy_sweep`) |
| Traceability check | `trace_check.py --req .dev-flow/2026-12-23-batch-01/inc12C/01-requirements.md --base eff9cbc --src taskboard` | Verified post-commit (`0 gap(s)`) |
| Privacy & hygiene sweep | Case-insensitive grep over diff + new files + `test_privacy_sweep.py` | **0 leaks** |

## Requirement coverage matrix

| Req ID | Verified by | Negative control / mutant | Status |
|---|---|---|---|
| `HLR-6220` / `LLR-6220.1` | `TC-8060`, `AT-6220`, `test_plan_schedule` | `M01-LLR-6220.1-subclass-bypass` (KILLED) | PASS |
| `LLR-6220.2` | `TC-8061`, `AT-6220`, `test_plan_schedule::test_tc_6764` | `M02-LLR-6220.2-disable-table` (KILLED) | PASS |
| `HLR-6221` / `LLR-6221.1` | `TC-8062`, `AT-6221` | `M03-LLR-6221.1-date-min-blocks` (KILLED) | PASS |
| `LLR-6221.2` | `TC-8063`, `AT-6221` | `M04-LLR-6221.2-window-min`, `M05-LLR-6221.2-real-days-max` (KILLED) | PASS |
| `HLR-6222` / `LLR-6222.1` | `TC-8064`, `AT-6222` | `M06-LLR-6222.1-disable-cache` (KILLED) | PASS |
| `LLR-6222.2` | `TC-8065`, `AT-6222` | `M07-LLR-6222.2-stale-cursor-bar` (KILLED) | PASS |
| `HLR-6223` / `LLR-6223.1` | `TC-8066`, `AT-6223` | `M08-LLR-6223.1-bars-wrap-css`, `M09-LLR-6223.1-no-bars-crop` (KILLED) | PASS |
| `LLR-6223.2` | `TC-8067`, `AT-6223`, `test_plan_view_app::test_tc_6869` | Wide-width preservation verified | PASS |
| `HLR-6224` / `LLR-6224.1` | `TC-8068`, `AT-6224`, `test_postmortem_view_app::test_tc_7405` | `M10-LLR-6224.1-disable-pm-cache`, `M11-LLR-6224.1-no-copy-list` (KILLED) | PASS |
| `LLR-6224.2` | `TC-8069`, `AT-6224`, `test_postmortem_view_app` | `M12-LLR-6224.2-ignore-stat-sig` (KILLED) | PASS |
