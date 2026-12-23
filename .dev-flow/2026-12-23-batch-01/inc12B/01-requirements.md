# Requirements — inc12B (batch 2026-12-23-batch-01)

Zero-flake cross-platform CI determinism and `CaptureView._flush` autosave timer hygiene
(`US-6202`, `I-12-3`).

Base commit: `43e440c`. Examples: `.dev-flow/2026-12-23-batch-01/inc12B/examples/examples.json`
(computed by `.dev-flow/2026-12-23-batch-01/inc12B/examples/compute_examples.py` directly
against `43e440c`).

## User stories

- **US-6202** — Zero-flake cross-platform CI and clean autosave timer hygiene: as the owner,
  both `ubuntu-latest` and `windows-latest` CI runs pass deterministically regardless of UTC
  midnight rollover or runner VM load, and explicit pad flushes cancel redundant autosave
  timers.

## Canon rows amended

| Canon id | How inc12B amends it |
|---|---|
| `LLR-4407.15` | `CaptureView._flush()` stops and clears any pending debounce timer `self._timer` upon a clean no-op (`not self._unsaved()`) or successful `inbox.write_pad`, preventing delayed duplicate `_idle()` flushes after explicit flushes such as `ctrl+q`. |
| `LLR-5860.6` | Explicit pad flush prior to quit question (`test_tc_6909[capture-guard-first]`) cancels the pending autosave timer so no redundant second `('flush', True)` fires after the quit confirmation modal opens. |
| `LLR-5942.4` | Retain the 200 ms wall-clock load test (`TC-7256`) and augment it with CPU-independent deterministic operation-count assertions (`B9-7`): `workdays_between == 0`, `is_workday <= 672` (measured baseline from `plan.stage_days`), and `records` passes `== 1` (`yielded == 50,000`). |
| `LLR-5942.5` | Retain the 200 ms wall-clock 40-year entry span test (`TC-7257`) and augment it with CPU-independent deterministic operation-count assertions (`B9-7`): `postmortem.Days.__call__ <= 8002` (`O(entries)` vs nested `weeks × entries` scan). |

## High-level requirements

- **HLR-6210 — Event (US-6202).** When `CaptureView._flush()` finishes cleanly (either
  `not self._unsaved()` or `inbox.write_pad` succeeds), the system shall stop and clear any
  pending `self._timer`, while preserving `OSError` warning and `_quit_armed` behavior with
  zero new `.notify(...)` call sites in `taskboard/app.py`.
  - Threshold: `flush_cancels_timer_before` flips from `false` to `true`; waiting past
    `debounce_seconds` (`1.0 s`) after an explicit flush triggers `0` redundant flushes;
    `test_tc_6909[capture-guard-first]` observes `[["flush", true], ["push", "ConfirmModal"]]`;
    `test_tc_6909[capture-armed]` observes `[["flush", false], ["push", "ConfirmModal"]]`.
  - *NC:* leave `self._timer` armed after a clean flush (causing a second `_idle()` flush),
    or swallow `OSError` / add a new `.notify` call site: RED. (AT-6210)
- **HLR-6211 — Event (US-6202).** `tests/test_report_cli.py` shall remove import-time frozen
  `TODAY` and bracket each CLI invocation with `(before, after)` ISO dates, enforcing one
  consistent date `d ∈ {before, after}` across emitted files and in-process byte comparison.
  - Threshold: zero module-level `TODAY` references (`today_ref_count_before == 20` reduced to
    `0`); `resolve_report_day(before, after, names)` passes `same_day`, `rollover_next`, and
    `rollover_prev`, and rejects `reject_out_of_bracket`, `reject_mixed_dates`, and
    `reject_no_dated_files`.
  - *NC:* retain import-time frozen `TODAY` or accept mixed/out-of-bracket report dates: RED.
    (AT-6211)
- **HLR-6212 — Event (US-6202).** `tests/test_plan_view_app.py` shall verify PlanView burst
  debounce (`test_at_5842_the_bars_live` and
  `test_tc_6818_the_preview_after_each_idle[burst-one-preview]`) deterministically via a
  `PlanView.set_timer` spy pinning `IDLE_MS == 120`, prior timer `.stop()` cancellation, zero
  eager reads, and a single preview on timer fire.
  - Threshold: for `burst_keys = "QA final 4"` (`10` keys), spy observes `10` schedules at
    `0.12 s`, `9` stopped prior timers, `0` eager `read_plan` calls before firing the sole
    live timer, `1` `read_plan` call with full burst text after firing, final chip `"4d"`, and
    passes even with `simulated_stall_seconds = 0.15` injected mid-burst.
  - *NC:* rely on real wall-clock `<120 ms` burst timing (flakes under `0.15 s` stall), run
    `_preview` eagerly, or omit `.stop()` on prior timers: RED. (AT-6212)
- **HLR-6213 — Event (US-6202).** `tests/test_milestone_row_at.py::board_frame` shall pause
  for Textual layout settlement after `pilot.resize_terminal(*grown)` and before
  `app.refresh_view()`, eliminating stale `#viewport` height folding races
  (`test_AT_4602_folding`, sole `main` CI failure `51356461536`).
  - Threshold: `pilot.pause()` occurs between `resize_terminal(*grown)` and `refresh_view()`;
    `test_AT_4601_the_row_at_rest` (`80x24`) and `test_AT_4602_folding` (`118x12`) pass with
    zero `+N not shown` fold artifacts across repeated runs.
  - *NC:* call `app.refresh_view()` immediately after `resize_terminal(*grown)` before layout
    settlement: RED. (AT-6213)
- **HLR-6214 — Event (US-6202).** `tests/test_postmortem_bounds.py` shall add CPU-independent
  deterministic operation-count verification for `TC-7256` and `TC-7257` (`B9-7`) alongside
  the existing 200 ms wall-clock tests.
  - Threshold: on `load` (`50,000` records, `32` stages), `dates.workdays_between` calls
    `== 0`, `dates.Calendar.is_workday` calls `<= 672`, `records` iteration passes `== 1`
    (`yielded == 50,000`), and result equals `performance.load_result`; on `wide` (`1,000`
    entries, `1,997` weeks), `postmortem.Days.__call__` count `<= 8,002` and result equals
    `performance.wide_result`.
  - *NC:* swap `_Workdays.between` to `dates.workdays_between` (`DAY_BY_DAY`), rescan
    `records` per section, or scan all entries per week (`>2,000,000` `Days.__call__` calls):
    RED regardless of CPU speed. (AT-6214)

## Low-level requirements

- **LLR-6210.1 — Event (HLR-6210).** In `CaptureView._flush()`, when `not self._unsaved()`
  or after `inbox.write_pad(text)` succeeds, if `self._timer is not None`, the system shall
  call `self._timer.stop()` and set `self._timer = None`.
  - Threshold: after typing into `CaptureView` and calling `_flush()` (or pressing `ctrl+q`),
    `view._timer is None`, waiting `>1.0 s` triggers `0` additional `_flush()` calls, and
    `test_tc_6909[capture-guard-first]` observes `[["flush", true], ["push", "ConfirmModal"]]`.
  - *NC:* leave `self._timer` non-`None` after a clean no-op or successful `write_pad`: RED.
    (TC-8030)
- **LLR-6210.2 — Unwanted behaviour (HLR-6210).** If `inbox.write_pad(text)` raises
  `OSError` inside `CaptureView._flush()`, then the system shall emit the existing warning,
  return `False`, preserve `self._unsaved() is True`, leave `_quit_armed` semantics intact,
  and add zero new `.notify(...)` call sites in `taskboard/app.py`.
  - Threshold: `test_tc_6909[capture-armed]` observes
    `[["flush", false], ["push", "ConfirmModal"]]` and `test_hygiene` passes with unchanged
    `.notify` count.
  - *NC:* clear `self._unsaved()` on `OSError`, return `True`, or add a new `.notify` call
    site: RED. (TC-8031)
- **LLR-6211.1 — Event (HLR-6211).** `tests/test_report_cli.py` shall remove module-level
  `TODAY = date.today().isoformat()` and export `resolve_report_day(before, after, names)`
  returning the single ISO date `d ∈ {before, after}` shared by every dated report filename
  in `names`, raising `AssertionError` otherwise.
  - Threshold: passes `same_day` (`"2026-12-23"`), `rollover_next` (`"2026-12-23"`), and
    `rollover_prev` (`"2026-12-22"`); raises `AssertionError` on `reject_out_of_bracket`,
    `reject_mixed_dates`, and `reject_no_dated_files`.
  - *NC:* keep `TODAY = date.today().isoformat()` at import time or fail to reject mixed or
    out-of-bracket dates: RED. (TC-8032)
- **LLR-6211.2 — Event (HLR-6211).** Every CLI report assertion in `tests/test_report_cli.py`
  (including `test_TC_4107` in-process byte equality) shall compute its expected date from a
  `(before, after)` ISO-date bracket captured immediately around `cli(...)` via
  `resolve_report_day`.
  - Threshold: `re.findall(r"\bTODAY\b", test_report_cli_src)` is empty (`0` matches) and all
    non-Playwright tests in `tests/test_report_cli.py` pass.
  - *NC:* reference a frozen import-time date in any CLI report test: RED. (TC-8033)
- **LLR-6212.1 — Event (HLR-6212).** A deterministic burst helper in
  `tests/test_plan_view_app.py` (used by both `test_at_5842_the_bars_live` and
  `test_tc_6818_the_preview_after_each_idle[burst-one-preview]`) shall assert
  `plan_view.IDLE_MS == 120`, intercept `PlanView.set_timer` for `screen._preview`, verify
  every keystroke schedules `0.12 s`, verify `len(keys) - 1` (`9`) prior timers are
  `.stop()`ped, verify `0` `read_plan` calls before firing the sole live timer, and verify
  `1` `read_plan` call with full burst text `"QA final 4"` and final chip `"4d"` after
  firing — surviving an injected `0.15 s` mid-burst pause.
  - Threshold: `10` schedules at `0.12 s`, `9` stopped prior timers, `0` eager reads, `1`
    fired read, chip `"4d"`, passing with `0.15 s` injected mid-burst delay.
  - *NC:* run `_preview` eagerly, drop `.stop()` on prior timer replacement, or depend on
    wall-clock `<0.12 s` burst completion: RED. (TC-8034)
- **LLR-6213.1 — Event (HLR-6213).** `tests/test_milestone_row_at.py::board_frame` shall run
  `await pilot.resize_terminal(*grown)` → `await pilot.pause()` → `app.refresh_view()` →
  `await pilot.pause()` so `#viewport.size.height` reflects `grown` before repaint.
  - Threshold: `pause_before_refresh_before` becomes `true`; `#viewport.size.height` matches
    the grown frame before `refresh_view()`; `test_AT_4601_the_row_at_rest` and
    `test_AT_4602_folding` pass with zero `+N not shown` artifacts.
  - *NC:* omit `await pilot.pause()` between `resize_terminal(*grown)` and `refresh_view()`:
    RED. (TC-8035)
- **LLR-6214.1 — Event (HLR-6214).** `tests/test_postmortem_bounds.py` shall add a
  deterministic operation-count test for `TC-7256` on the `load` fixture (`2,000` tasks, `32`
  stages, `1,000` entries, `50,000` records) asserting `dates.workdays_between` calls `== 0`,
  `dates.Calendar.is_workday` calls `<= 672` (baseline from `plan.stage_days` across the `32`
  stages; forward-compatible if `inc12C` optimizes `plan._real_days`), `records` iteration
  passes `== 1` (`yielded == 50,000`), and compiled result equals `performance.load_result`.
  - Threshold: `workdays_between_calls == 0`, `is_workday_calls <= 672`, `passes == 1`,
    `yielded == 50,000`, exact `performance.load_result` equality.
  - *NC:* Batch 9 `DAY_BY_DAY` mutant (`workdays_between` called inside `_Workdays.between`)
    or per-section `records` rescan (`passes > 1`): RED deterministically on any CPU.
    (TC-8036)
- **LLR-6214.2 — Event (HLR-6214).** `tests/test_postmortem_bounds.py` shall add a
  deterministic operation-count test for `TC-7257` on the `wide` fixture (`1,000` entries
  over `1,997` weeks) asserting `postmortem.Days.__call__` count `<= 8,002` (`O(entries)`,
  baseline `4,001`) and compiled result equals `performance.wide_result`.
  - Threshold: `wide_days_calls <= 8,002`, exact `performance.wide_result` equality.
  - *NC:* nested `weeks × entries` scan (`>2,000,000` `Days.__call__` invocations): RED
    deterministically on any CPU. (TC-8037)

## Vertical slice (1 source file, ≤ 4 cap)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/app.py` | Stop and clear `self._timer` in `CaptureView._flush()` on clean no-op or successful `inbox.write_pad`; preserve `OSError` warning and `_quit_armed` semantics. | `HLR-6210`, `LLR-6210.1`, `LLR-6210.2` |
| test | `tests/test_report_cli.py` | Remove import-time `TODAY`; add `resolve_report_day(before, after, names)` and bracket each `cli(...)` call. | `HLR-6211`, `LLR-6211.1`, `LLR-6211.2` |
| test | `tests/test_plan_view_app.py` | Add deterministic `set_timer` burst spy helper used by `test_at_5842_the_bars_live` and `test_tc_6818[burst-one-preview]`. | `HLR-6212`, `LLR-6212.1` |
| test | `tests/test_milestone_row_at.py` | Pause for layout settlement after `pilot.resize_terminal(*grown)` before `app.refresh_view()` in `board_frame`. | `HLR-6213`, `LLR-6213.1` |
| test | `tests/test_postmortem_bounds.py` | Add deterministic op-count checks for `TC-7256` and `TC-7257` (`B9-7`). | `HLR-6214`, `LLR-6214.1`, `LLR-6214.2` |
| test | `tests/test_batch12_inc12b.py` | Increment verification suite (`TC-8030..TC-8037`, `AT-6210..AT-6214`). | `US-6202`, `HLR-6210`–`HLR-6214` |

## Counts

- User stories: 1 (`US-6202`)
- High-level requirements: 5 (`HLR-6210`–`HLR-6214`)
- Low-level requirements: 8 (`LLR-6210.1`–`LLR-6214.2`)
- Total active requirements: 13 (0 withdrawn)
- Source files in slice: 1 (`taskboard/app.py`)
