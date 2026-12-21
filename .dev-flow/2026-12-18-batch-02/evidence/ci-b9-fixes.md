# CI fixes: run 50834369625 (main `a0b495b`, batch 9)

Branch `fix/b9-ci` (from `main` `a0b495b`). Compared against the baseline `main` CI run
`50547864052` (`a58a7f5`):

- `windows-latest` (Python 3.12.10): `6 failed, 7328 passed, 61 skipped` (1h34m). Pre-existing:
  `TC-518` (`[2.046875, 2.078125, 2.046875]` vs `2.0 s`). **5 new failures:** `TC-7136`
  (`(996, 0) == (1000, 0)`), `AT-5942` (232.2 ms / 200 ms), `TC-7256` (221.5 ms / 200 ms),
  `AT-601` (`2026-12-28` vs `2026-12-26`), `AT-5542` (run 4 stale key line). Passing
  near-misses: `TC-7464` **998.2 ms** / 1000 ms; `TC-7465` 196×62 **142.2 ms** / 150 ms.
- `ubuntu-latest` (Python 3.12.16): `6 failed, 7325 passed, 64 skipped` (1h24m). Pre-existing:
  `TC-2409`, `AT-4656`. **4 new failures:** `AT-5942` (219.1 ms / 200 ms), `TC-7256`
  (218.7 ms / 200 ms), `TC-7465` 196×62 (151.6 ms / 150 ms), `AT-601` (`2026-12-28` vs
  `2026-12-26`). Passing near-miss: `TC-7464` **991.9 ms** / 1000 ms.

Out of scope for this increment (left untouched by owner scope): pre-existing `TC-518`
(`2.0 s` D-526 bound), pre-existing `TC-2409` / `AT-4656`, and `.github/workflows/ci.yml`
(Playwright browser tests).

| Ruling | Test(s) | Side | Changed files |
|---|---|---|---|
| `R-CI-B9-1` | `TC-7136` two-process append (`LLR-5918.1`, `LLR-5924.1`) | **PRODUCT** (Windows non-atomic `a+b` append) | `taskboard/history.py`, `tests/test_history_log.py`, `.dev-flow/2026-12-18-batch-02/incR1/01-requirements.md`, `incR1/02-test-cases-R1.md` |
| `R-CI-B9-2` | `AT-5942`, `TC-7256` (`HLR-5942`, `LLR-5942.4`) | **PRODUCT** (engine + cold history reader hotspots) | `taskboard/postmortem.py`, `taskboard/history.py`, `tests/test_postmortem_bounds.py`, `incR2/02-test-cases-R2.md` |
| `R-CI-B9-3` | `TC-7465`, `TC-7464` (`LLR-5984.4/.5`) | **PRODUCT** (redundant stage normalisation + duplicate resize paint) | `taskboard/postmortem_view.py` |
| `R-CI-B9-4` | `AT-601` milestone `+` bump (`tests/test_milestones.py`) | **TEST** (calendar-day hardcoding breaks when `due` lands on Friday) | `tests/test_milestones.py` |
| `R-CI-B9-5` | `AT-5542` date echo on focus (`tests/test_date_echo_app.py`) | **TEST** (1-pause layout/paint race under Windows 15.6 ms clock) | `tests/test_date_echo_app.py` |

Local runtime for every check below: Linux x86_64, Python 3.14.10, Textual 8.2.8. CI uses
Python 3.12 (`windows-latest` 3.12.10, `ubuntu-latest` 3.12.16). No Python 3.12 interpreter
exists on this machine.

---

## 1. `R-CI-B9-1` — `TC-7136` two-process append on Windows (`assert (996, 0) == (1000, 0)`)

### CI excerpt (`windows-latest`, Python 3.12.10)

```
E       assert (996, 0) == (1000, 0)
tests\test_history_log.py:425: AssertionError
```

### Root cause (PRODUCT)

On POSIX, `open(path, "a+b")` sets `O_APPEND`, so the kernel atomically seeks to EOF per
`write(2)` across processes. On Windows UCRT, `"a+b"` uses `GENERIC_READ | GENERIC_WRITE`
with non-atomic `SetFilePointer(END) + WriteFile`; two processes appending equal-length lines
simultaneously seek to the same EOF and overwrite 4 of 1,000 lines with 0 torn lines
(`skipped == 0`).

### Fix

- `taskboard/history.py:65-105` (`_LOCK_TIMEOUT`, `_LOCK_OFFSET`, `_LOCKER`, `_lock_win`,
  `_unlock_win`) and `:382-425` (`append_records`):
  - On Windows (`os.name == "nt"`, or when the test seam `_LOCKER` is set), acquire a 1-byte
    non-blocking byte-range lock (`msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)`) at `_LOCK_OFFSET`
    (`0x4000_0000`, 1 GiB — past `READ_MAX` 64 MiB so mandatory Windows locks never collide
    with concurrent `history.read` on bytes `0..EOF`, and below signed 32-bit `long` max).
  - Exponential backoff (`0.5 ms` → `20 ms`, capped at `5.0 s`).
  - Explicit `f.seek(0, os.SEEK_END)` before `f.write(lead + data)`, `f.flush()` before
    `finally: _unlock_win(f, _LOCKER)`.
  - Preserves 1 `open`, 1 `write`, ≤ 1 byte read, 0 extra files, and `note_failure` without
    raising on error or timeout.
- `incR1/01-requirements.md` (`LLR-5924.1` Threshold) and `tests/test_history_log.py` (`TC-7161`
  `ALLOWED`): added stdlib `msvcrt` and `time` (still zero network, socket, HTTP, process or
  subprocess imports).
- New unit test `tests/test_history_log.py::test_tc_7136_windows_lock_protocol_retries_flushes_and_unlocks`:
  verifies retry, acquire at `_LOCK_OFFSET`, flush-before-unlock (`fstat` size at `LK_UNLCK`),
  zero sparse extension, unlock in `finally` on cap refusal, and timeout exhaustion noting
  failure and returning 0.

### What only Windows CI can confirm

That real two-process `TC-7136` on NTFS (`windows-latest`) achieves `(1000, 0)` with
`msvcrt.locking` at `_LOCK_OFFSET`.

---

## 2. `R-CI-B9-2` — `AT-5942` & `TC-7256` compile bound (200 ms)

### CI excerpts (run `50834369625`)

- `windows-latest`: `AT-5942 load` **232.2 ms** (`[239.2, 232.2, 242.5, 246.2, 233.2]`);
  `TC-7256 load` **221.5 ms** (`[234.8, 242.6, 268.1, 231.6, 221.5]`).
- `ubuntu-latest`: `AT-5942 load` **219.1 ms**; `TC-7256 load` **218.7 ms**.

### Root cause (PRODUCT)

Batch 9's local Python 3.14.10 timings (~130 ms) had thin margin (`B9-7` in backlog) against
Python 3.12 on CI (~1.7× slower):

1. `taskboard/postmortem.py`: `_Workdays.__init__` ran ~29,200 `cal.is_workday(date.fromordinal(o))`
   calls (~12 ms); `read_records` parsed 50,000 `datetime.fromisoformat`, ran 26,000
   `project_on`/`bisect_right` lookups, and globally sorted 46,000 interleaved `PHASE`/`DATE`
   tuples; `slip_section` and `phase_section` repeatedly called `days(...)`, `.toordinal()` and
   `wd.between(...)` across 50,000 records.
2. `taskboard/history.py`: cold `read(..., every_kind=True)` (also inside `TC-7464` open)
   re-executed `from . import entries, models` ~90,000 times inside the 50,000-line loop.

### Fix (bounds unchanged at 200 ms)

- `taskboard/postmortem.py`:
  - `_Workdays.__init__` (`:47`): C-level 7-day boolean pattern tiling + holiday ordinal clear
    + `itertools.accumulate` when `type(cal) is dates.Calendar` (subclass fallback preserved).
  - `read_records` (`:211`) + `_read_records_slow` (`:142`): canonical 19-char
    `YYYY-MM-DDTHH:MM:SS` fast path with per-call `day_cache`, precomputed `(sort_key, i, d,
    o, r)` 5-tuples, single-move dict vs multi-move `bisect_right` split, and fallback to
    `_read_records_slow` for any non-19-char ISO string. Defers `PHASE`/`DATE` sorting to
    per-item buckets inside `phase_section` and `slip_section`; `end_day` (`:536`) uses
    `max(row[2] for row in rows)`.
  - `slip_section` (`:742`) & `phase_section` (`:874`): per-item Timsort, fast paths for items
    with no `undo` records, per-call ordinal cache and inline `wd.cum` lookups, with
    `began >= 0 and ph == last` guard so re-entering the last phase never double-counts lead
    time.
- `taskboard/history.py`:
  - `_day_ok` (`:444`), `_stage_dict_ok` (`:457`), `_norm_kind` (`:466`), `_read_file`
    (`:594`): hoisted `from . import entries, models` out of the line loop and added per-call
    local `day_cache` and `at_cache` (zero module state; `every_kind=True` still always reads
    from disk per `LLR-5925.4`). Cold 50k-record read dropped from **244.7 ms → 152.4 ms**
    locally.
- Added equivalence regression tests in `tests/test_postmortem_bounds.py`:
  `test_tc_7255_workdays_fast_path_custom_calendar_and_subclass_fallback`,
  `test_tc_7256_read_records_slow_path_matches_canonical_fast_path`, and
  `test_tc_7246_reentering_last_phase_does_not_double_count_lead`.

### Local timings (Linux x86_64, Python 3.14.10, best of 5 after warm-up)

| Test | Bound | CI before (Linux / Win, Py 3.12) | Local before (Py 3.14) | Local after (Py 3.14) | Predicted CI (~1.76×) |
|---|---|---|---|---|---|
| `AT-5942 load` | 200 ms | 219.1 / 232.2 ms | 131.6 ms | **76.2–78.1 ms** | ~134–138 ms |
| `AT-5942 wide` | 200 ms | pass | — | **29.5–30.2 ms** | ~53 ms |
| `TC-7256 load` | 200 ms | 218.7 / 221.5 ms | 129.6 ms | **78.8–82.8 ms** | ~139–146 ms |

### What only CI (Python 3.12) can confirm

Real best-of-5 wall times under 200 ms on both `ubuntu-latest` (Python 3.12.16) and
`windows-latest` (Python 3.12.10).

---

## 3. `R-CI-B9-3` — `TC-7465` repaint (150 ms) & `TC-7464` open (1000 ms)

### CI excerpts (run `50834369625`)

- `ubuntu-latest`: `TC-7465` 196×62 **151.6 ms** / 150 ms (`[161.0, 151.6, 155.1, 151.8,
  154.3]`); `TC-7464` **991.9 ms** / 1000 ms.
- `windows-latest`: `TC-7465` 196×62 **142.2 ms** / 150 ms; `TC-7464` **998.2 ms** / 1000 ms.

### Root cause (PRODUCT)

1. `per_stage` and `added_rows` in `taskboard/postmortem_view.py` called `models.task_stage`
   4,049 times per repaint, re-running `models.project_stages` normalisation ~129,568 times
   per repaint on the big board.
2. `PostmortemView.on_resize` fired `_paint()` twice at identical dimensions during resize
   (`33.8 ms + 29.0 ms = 62.7 ms` locally while compositor `render_strips` was only `1.3 ms`).

### Fix (bounds unchanged: 1000 ms open, 150 ms repaint)

- `taskboard/postmortem_view.py`:
  - `_stage_ids_by_project` (`:354`) & `_task_stage_fast` (`:361`), used by `per_stage` (`:574`)
    and `added_rows` (`:752`): precompute valid stage IDs once per project per paint.
  - `_fit_text` (`:337`) in `row` (`:383`): avoids copy when `cell_len == width`.
  - `_join_rows` (`:345`): joins rows via `Text("\n", ...).join(rows)` into an inert `Text`
    (passes `TC-401` markup census).
  - `_painted_pm` / `_painted_key` guard in `PostmortemView._paint` (`:1188`): skips duplicate
    full body rebuild when `(width, today, reader_skipped, unreadable, board.writes)` and `pm`
    are unchanged.

### Local timings (Linux x86_64, Python 3.14.10, best of 5 after warm-up)

| Test | Bound | CI before (Linux / Win, Py 3.12) | Local before (Py 3.14) | Local after (Py 3.14) | Predicted CI |
|---|---|---|---|---|---|
| `TC-7464 open` | 1000 ms | 991.9 / 998.2 ms | 620.1 ms | **408.2 ms** | ~655 ms (~1.6×) |
| `TC-7465 repaint 80x24` | 150 ms | pass / 95.6 ms | 43.6 ms | **24.5 ms** | ~59 ms (~2.4×) |
| `TC-7465 repaint 196x62` | 150 ms | **151.6** / 142.2 ms | 62.3 ms | **39.4 ms** | ~95 ms (~2.4×) |

### What only CI (Python 3.12) can confirm

Real open and repaint times on `ubuntu-latest` and `windows-latest` Python 3.12.

---

## 4. `R-CI-B9-4` — `AT-601` milestone `+` bump (`tests/test_milestones.py:510`)

### CI excerpt (both `ubuntu-latest` and `windows-latest`)

```
E           AssertionError: assert ('2026-12-28', '2026-12-28', True) == ('2026-12-26', '2026-12-26', True)
tests/test_milestones.py:510: AssertionError
```

### Root cause & fix (TEST)

The `+` key advances `due` by 1 working day on the task's calendar (`add_workdays`). When CI
ran on Monday 2026-12-21, `ta4`'s shifted `due` landed on Friday 2026-12-25, so `+` correctly
skipped the weekend to Monday 2026-12-28, while the test hardcoded
`date.fromisoformat(due) + timedelta(days=1)` → Saturday 2026-12-26. Reproduced 100% locally.
Updated `tests/test_milestones.py:508-513` to compute the expected date via
`add_workdays(date.fromisoformat(due), 1, task_calendar(app.board, app.board.task_by_id("ta4")))`.

---

## 5. `R-CI-B9-5` — `AT-5542` date echo on focus (`tests/test_date_echo_app.py:204`)

### CI excerpt (`windows-latest`)

```
E       AssertionError: AT-5542 run 4, Team MX, no keystroke: the key line (row 39) does not hold 'start → Tue Jan 26': ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel ...'
tests\test_date_echo_app.py:204: AssertionError
```

### Root cause & fix (TEST)

`_focus` called `Input.focus()` followed by a single `await pilot.pause()`. Under Windows'
15.6 ms clock tick, `wait_for_idle(0)` can return before Textual's 60 fps screen timer runs an
extra paint pass after `DescendantFocus -> show_echo() -> Static.update()`, so
`render_strips` reads the prior key line.

- **Simulation (`coarse_timer.py`, replacing `wait_for_idle` with `asyncio.sleep(0)`):**
  - Before fix: `test_AT_5542_the_calendar_is_the_dialogs` **FAILED** with the exact CI error
    verbatim on run 4.
  - After fix (two `await pilot.pause()` calls in `_focus`, `tests/test_date_echo_app.py:130`):
    all 4 ATs (`AT-5541`..`AT-5544`) **PASSED** (`4 passed in 3.50s`) under `coarse_timer` and
    normally.

### What only Windows CI can confirm

That `AT-5542` passes on `windows-latest` without flakiness.

---

## Suites run (Linux, Python 3.14.10, isolated `HOME`, `NO_COLOR` unset)

1. Touched suites (15 files: `test_history.py`, `test_history_log.py`, `test_history_models.py`,
   `test_history_moves.py`, `test_history_app.py`, `test_history_app_project.py`,
   `test_postmortem.py`, `test_postmortem_bounds.py`, `test_postmortem_view_units.py`,
   `test_postmortem_view_app.py`, `test_postmortem_report.py`, `test_postmortem_report_page.py`,
   `test_milestones.py`, `test_date_echo_app.py`, `test_flow_view.py`):
   - Initial run: `930 passed, 21 skipped, 1 failed` (the 1 failure was a missing `import os` in
     the new `test_tc_7136_windows_lock_protocol_retries_flushes_and_unlocks`; the 21 skips are
     the existing Playwright browser tests in `test_postmortem_report_page.py`).
   - Re-run after adding `import os`, `_LOCK_OFFSET`, and 3 `R-CI-B9-2` regression tests
     (`test_history.py`, `test_history_log.py`, `test_postmortem.py`,
     `test_postmortem_bounds.py`, `test_date_echo_app.py`, `test_markup_census.py`,
     `test_hygiene.py`, `test_english.py`): **206 passed, 0 failed** in 34.78s.
   - `test_date_echo_app.py` with `-p coarse_timer`: **4 passed, 0 failed** in 3.50s.
   - Performance targets (`AT-5942`, `TC-7256`, `TC-7464`, `TC-7465`): **4 passed, 0 failed** in
     14.85s.
2. All 9 law guards (`test_markup_census.py`, `test_markup_sites.py`, `test_keymap.py`,
   `test_readme.py`, `test_colour_budget_app.py`, `test_hygiene.py`, `test_english.py`,
   `test_prism_laws.py`, `test_help_keys.py`): **103 passed, 0 failed** in 129.57s.

The full 7,300+ test suite was not re-run (segmented incremental run per dev-flow policy).
`~/.taskboard` and the OS clipboard were not touched.

## `trace_check`

Run against both `--base a0b495b` (this branch from `main`) and `--base a58a7f5` (full batch 9
plus CI fixes) with `--src taskboard --canon REQUIREMENTS.md` and `--fixes`:

```
trace_check: 8 US, 355 active requirements (2 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```
