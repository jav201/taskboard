# Requirements — inc12C (batch 2026-12-23-batch-01)

Plan & Postmortem speed and small guards (`US-6203`, `I-12-3`, `B8-4`, `B8-6`, `B8-7`,
`B9-8`): fast ordinal workday lookup in `plan.py` + `date.min`/`date.max` guards,
incremental/cached painting and sub-80-col horizontal bar clipping in `plan_view.py`, and
`stat`-keyed `history.read` caching in `postmortem_view.py::compile_for`.

Base commit: `eff9cbc`. Examples: `.dev-flow/2026-12-23-batch-01/inc12C/examples/examples.json`
(computed by `.dev-flow/2026-12-23-batch-01/inc12C/examples/compute_examples.py` directly
against `eff9cbc`).

## User stories

- **US-6203** — Fast Plan keystrokes and instant repeat Postmortem opens: as the owner, `p`
  Plan schedules and repaints with large headroom below 50 ms even on loaded Windows
  machines, handles edge dates and sub-80-col widths safely, and `r` Postmortem reuses a
  `stat`-validated history cache when `history.jsonl` has not changed.

## Canon rows amended

| Canon id | How inc12C amends it |
|---|---|
| `LLR-5829.2` | `plan.schedule` uses a private `_WorkdayTable` ordinal lookup when `type(cal) is dates.Calendar` (fallback for `Calendar` subclasses and out-of-window dates), replacing 418 `dates.workdays_between` + 2,814 `dates.add_workdays` per-day loops with `O(1)` array lookups while keeping bit-for-bit identical `Schedule` outputs. |
| `LLR-5827.1` | `plan._blocks`, `_window`, `_real_days`, and `schedule` guard `date.min` and `date.max` arithmetic (`B8-6`) so direct engine calls with a solo slot on `date.min` never raise `OverflowError`. |
| `LLR-5841.8` | Below 80 columns (`40×12`, `60×16`), `PlanView` clips `#pv-bars` rows horizontally to `max(0, w - widths.field)` with `text-wrap: nowrap; text-overflow: clip;` (`B8-7`) so rows never wrap onto subsequent lines while ≥80-col frames remain byte-identical. |
| `LLR-5842.8` | `PlanView` caches reading-and-size invariant frame components (`head`, `keys`, `ax`, `geo`, `foot_tail`, per-line `bar_cache`) across cursor moves and vertical scrolls (`B8-4`), eliminating redundant `plan_axis` and `board_rows` rebuilds. |
| `LLR-5970.6` | `postmortem_view.compile_for` caches `history.read(board_path, every_kind=True)` results by `(resolved_path, st_mtime_ns, st_size, id(history.read))` (`B9-8`, max 16 boards) so repeat opens against an unchanged `history.jsonl` skip disk parsing while still running a fresh `compile_postmortem` and invalidating immediately on edit, deletion, `OSError`, or reader replacement. |
| `LLR-5983.3` | On midnight date change (`PostmortemView.on_date_change`), `compile_for` still recompiles with the new day (`+1` `compile_postmortem`), reusing the `stat`-validated cached records when `history.jsonl` has not changed on disk (`0` extra `history.read` calls) and re-reading immediately if `history.jsonl` changed. |

## High-level requirements

- **HLR-6220 — Event (US-6203).** When `plan.schedule(...)` runs with a plain `dates.Calendar`,
  the system shall use an internal ordinal workday lookup table (`plan._WorkdayTable`) to
  compute blocks, layouts, search windows, and bisections in `O(1)` per workday operation
  without invoking `dates.workdays_between` or `dates.add_workdays` inside the schedule hot
  path, while preserving bit-for-bit identical `Schedule` outputs across plain calendars and
  `Calendar` subclasses.
  - Threshold: `schedule(...)` on the `incP1` `keystroke` fixture invokes
    `dates.workdays_between` `0` times (down from `418`) and `dates.add_workdays` `0` times
    (down from `2,814`); output matches `examples.json["plan_engine"]["keystroke_schedule_result"]`
    identically; `test_tc_6764` and `test_at_5829` pass well under `50 ms` (down from
    `25.57 ms` Linux baseline).
  - *NC:* fall back to `dates.workdays_between` / `dates.add_workdays` on a plain `Calendar`,
    or diverge by 1 day from baseline on custom weekends/holidays or a `Calendar` subclass:
    RED. (AT-6220)
- **HLR-6221 — Unwanted behaviour (US-6203).** If `plan._blocks`, `plan._window`,
  `plan._real_days`, or `plan.schedule` is called directly with boundary dates (`date.min`
  or `date.max`, `B8-6`), then the system shall handle them without raising `OverflowError`
  and return valid working-day results.
  - Threshold: `plan._blocks([(date.min, date(1, 1, 5), "early")], cal)` returns
    `[(date(1, 1, 1), date(1, 1, 5), "early")]` (was `OverflowError: date value out of range`);
    `plan.schedule` with `date.min` solo slot or `today=date.min` succeeds without raising;
    `plan._real_days(date.max, date.max, cal)` returns `1` without raising.
  - *NC:* compute `start - _ONE` on `date.min`, `d -= _ONE` past `date.min`, or `d += _ONE`
    past `date.max`: RED. (AT-6221)
- **HLR-6222 — Event (US-6203).** While `PlanView` is open and the cursor moves or the field
  scrolls without changing the reading or terminal size (`B8-4`), the system shall reuse
  cached reading-invariant frame components (`head`, `keys`, `ax`, `geo`, footer tail, and
  unchanged bar rows) and paint 100% plain-and-span identical frames to an uncached compose.
  - Threshold: 4 consecutive cursor moves invoke `plan_view.plan_axis` `0` times (down from
    `4`) and `plan_view.board_rows` `0` times (down from `4`), recomputing only affected bar
    rows and `readback_text`; cache invalidates on new `reading`, resize, or line-count
    change; painted widgets match uncached `_compose_frame` identically at `196x62`, `118x30`,
    and `80x24`.
  - *NC:* rebuild `plan_axis` or `board_rows` on cursor moves, or fail to invalidate the cache
    when `reading` or size changes: RED. (AT-6222)
- **HLR-6223 — Event (US-6203).** When `PlanView` renders at terminal widths below 80 columns
  (`40×12`, `60×16`, `B8-7`), the system shall clip each `#pv-bars` row horizontally to
  `max(0, w - widths.field)` with `text-wrap: nowrap; text-overflow: clip;` instead of
  wrapping bars onto subsequent rows, keeping every stage/task line 1:1 aligned with its own
  chip while leaving ≥80-col frames 100% identical to baseline.
  - Threshold: at `40×12`, `#pv-bars` has `text-wrap: nowrap`, every bar row has
    `cell_len <= 16` (`40 - 24`), and row 6 (`- Mockups`) paints its own `"task"` chip on row
    6 (was `false` on baseline because row 5 wrapped onto rows 6–7); `test_tc_6869_under_80x24`
    and all ≥80-col PlanView tests pass unchanged.
  - *NC:* wrap `#pv-bars` lines at `40×12` onto subsequent rows or alter `plan_widths(w)` /
    ≥80-col output: RED. (AT-6223)
- **HLR-6224 — Event (US-6203).** When `postmortem_view.compile_for` is called repeatedly for
  the same board whose `history.jsonl` has unchanged `(st_mtime_ns, st_size)` (`B9-8`), the
  system shall reuse the cached `(records, skipped)` tuple from `_HISTORY_CACHE` without
  re-reading disk while still compiling fresh with the live `board`, `project_id`, and
  `today`, and shall invalidate or bypass immediately upon file edit, deletion, `OSError`, or
  a different `history.read` callable.
  - Threshold: two consecutive `compile_for` calls on an unchanged board invoke `history.read`
    `1` time (down from `2`); appending a line to `history.jsonl` invokes `history.read` a
    `2`nd time and reflects the new record; deleting or making `history.jsonl` unreadable
    evicts the entry and reads fresh; cache holds at most `16` boards and passes a fresh
    shallow `list` copy to `compile_postmortem`.
  - *NC:* re-read disk on unchanged repeat open, serve stale records after an append or
    deletion, or share a mutable cached list across calls: RED. (AT-6224)

## Low-level requirements

- **LLR-6220.1 — Event (HLR-6220).** `taskboard/plan.py` shall define a private `_WorkdayTable`
  built once per `schedule(...)` call when `type(cal) is Calendar`, providing `O(1)` ordinal
  lookups (`first_after`, `last_on_or_before`, `add_workdays`, `workdays_between`, and
  `window`) over the active schedule window, falling back cleanly to `dates.*` for
  out-of-window ordinals or `Calendar` subclasses; `schedule(...)` outputs shall match
  baseline across `incP1` scenarios, randomized custom calendars, and `Calendar` subclasses.
  - Threshold: exact `Schedule` equality across plain `Calendar`, custom weekend/holidays,
    and a `Calendar` subclass overriding `is_workday`.
  - *NC:* ignore `Calendar` subclass overrides or produce an off-by-one date on weekend or
    holiday boundaries: RED. (TC-8060)
- **LLR-6220.2 — Event (HLR-6220).** On `incP1`'s `keystroke` benchmark (`32` steps, `16`
  solo, `5,000` finished stages, `200` busy slots, `by +52w`), `plan.schedule` with plain
  `dates.Calendar` shall make `0` calls to `dates.workdays_between` and `0` calls to
  `dates.add_workdays`, matching `keystroke_schedule_result` identically and completing well
  within `50 ms`.
  - Threshold: `wb_calls == 0`, `aw_calls == 0`, exact `keystroke_schedule_result` equality,
    and `keystroke` runtime `< 50 ms` (target `< 15 ms` on Linux).
  - *NC:* call `dates.workdays_between` or `dates.add_workdays` inside `schedule` for plain
    `Calendar`: RED. (TC-8061)
- **LLR-6221.1 — Unwanted behaviour (HLR-6221).** `plan._blocks` and `plan.schedule` shall
  compute the first working day on or after `start` without evaluating `start - _ONE`, so a
  solo slot beginning on `date.min` succeeds without raising `OverflowError`.
  - Threshold: `plan._blocks([(date.min, date(1, 1, 5), "early")], cal)` equals
    `[(date(1, 1, 1), date(1, 1, 5), "early")]`; `plan.schedule` with that slot returns a
    valid `Schedule`.
  - *NC:* evaluate `start - _ONE` in `_blocks`: RED with `OverflowError`. (TC-8062)
- **LLR-6221.2 — Unwanted behaviour (HLR-6221).** `plan._window`, `plan._real_days`, and
  `plan.schedule` shall stop cleanly at `date.min` / `date.max` without underflowing or
  overflowing `timedelta(days=1)`.
  - Threshold: `plan._window(date(1, 1, 5), None, cal)` ends at `date(1, 1, 1)` without
    raising; `plan.schedule` with `today=date.min` and `deadline=date(1, 1, 10)` succeeds
    without raising; `plan._real_days(date.max, date.max, cal)` returns `1` without raising.
  - *NC:* decrement past `date.min` in `_window` or increment past `date.max` in `_real_days`:
    RED with `OverflowError`. (TC-8063)
- **LLR-6222.1 — Event (HLR-6222).** `PlanView` shall maintain a per-screen `_frame_cache`
  keyed by `(id(reading), w, h, lines, blank_text, n_tasks, self.unreadable)` caching `ax`,
  `geo`, `widths`, `head`, `keys`, invariant footer tail sections (`slot_rows`, `verdict_rows`,
  `wait_rows`, `where_rows`, `board_rows`, `cue_rows`), and per-line `bar_cache[(ln, is_cur)]`
  so cursor movement and scrolling invoke `plan_axis` `0` times and `board_rows` `0` times.
  - Threshold: across 4 cursor moves in `PlanView`, `plan_axis` calls `== 0` and `board_rows`
    calls `== 0`; changing text (`_preview`) or resizing invalidates the cache cleanly.
  - *NC:* recompute `plan_axis` or `board_rows` on cursor movement, or retain stale cache
    after a new `reading` or resize: RED. (TC-8064)
- **LLR-6222.2 — Event (HLR-6222).** Cached `PlanView._compose_frame(reading)` shall produce
  100% plain-text and style-span identical `#pv-head`, `#pv-bars`, `#pv-foot`, and `#pv-keys`
  renderables to a fresh uncached compose after cursor movement and vertical scrolling at
  `196x62`, `118x30`, and `80x24`.
  - Threshold: exact `(plain, spans)` equality for all 4 widgets across all 3 sizes after
    cursor moves and scroll offsets.
  - *NC:* leave old cursor highlight on previous bar row or stale readback in `#pv-foot`:
    RED. (TC-8065)
- **LLR-6223.1 — Event (HLR-6223).** `PlanView.DEFAULT_CSS` shall set `text-wrap: nowrap;
  text-overflow: clip;` on `#pv-head`, `#pv-bars`, and `#pv-foot`, and `_compose_frame` shall
  clip each `#pv-bars` row to `bars_w = max(0, w - widths.field)` (with `overflow="crop"`)
  when `bars_w < widths.bars`, keeping every stage/task line aligned with its own row at
  `40×12` and `60×16`.
  - Threshold: at `40×12`, `bars_w == 16`, every bar row has `cell_len <= 16`, row 6
    (`- Mockups`) carries `"task"` on row 6, and `bars.styles.text_wrap == "nowrap"`; at
    `60×16`, every row fits `60` cells without wrapping.
  - *NC:* leave `text-wrap: wrap` on `#pv-bars` or omit horizontal crop below 80 cols (causing
    row 5 to spill onto row 6): RED. (TC-8066)
- **LLR-6223.2 — Event (HLR-6223).** At widths `>= 80` (`80×24`, `118×30`, `196×62`),
  `plan_widths(w)` and every painted cell of `PlanView` shall remain 100% unchanged from
  baseline (`test_tc_6869_under_80x24` passes unchanged).
  - Threshold: `widths.bars == w - widths.field` for `w in (80, 118, 196)`, zero diff against
    baseline `80x24` / `118x30` / `196x62` renders, and `test_tc_6869_under_80x24` passes.
  - *NC:* shrink `plan_widths(w).gantt` below `GANTT_MIN` or alter ≥80-col output: RED.
    (TC-8067)
- **LLR-6224.1 — Event (HLR-6224).** `postmortem_view.py` shall define `_HISTORY_CACHE: dict`
  (capped at `16` entries, clearable via `_clear_history_cache()`) inside `compile_for`,
  keyed by `str(history.history_path(board_path).resolve())` storing
  `(st.st_mtime_ns, st.st_size, id(history.read), records, skipped)`: when `os.stat` matches
  the cached entry and `id(history.read)` matches, `compile_for` skips `history.read` and
  passes `list(records)` to `compile_postmortem`.
  - Threshold: two consecutive `compile_for` calls on unchanged `history.jsonl` call
    `history.read` `1` time and `compile_postmortem` `2` times; mutating the list passed to
    `compile_postmortem` does not corrupt the cached entry; cache size never exceeds `16`.
  - *NC:* call `history.read` twice on an unchanged file or pass the internal cached list
    object directly without copying: RED. (TC-8068)
- **LLR-6224.2 — Unwanted behaviour (HLR-6224).** When `history.jsonl` is appended/modified
  (changing `st_size` or `st_mtime_ns`), deleted or made unreadable (`OSError` on `os.stat`),
  or `history.read` is replaced with another callable, `postmortem_view.compile_for` shall
  evict/bypass the stale cache entry and call `history.read(board_path, every_kind=True)`
  fresh.
  - Threshold: after appending a valid JSONL record, the next `compile_for` calls
    `history.read` again (total `2`) and sees the appended record; after deleting
    `history.jsonl`, the next `compile_for` returns empty history (not stale cached records);
    swapping `history.read` calls the new callable immediately.
  - *NC:* serve cached records after append, after file deletion, or when `history.read` is
    monkeypatched: RED. (TC-8069)

## Vertical slice (3 source files, ≤ 4 cap)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/plan.py` | Add private `_WorkdayTable` ordinal workday lookup inside `schedule`/`_layout`/`_window`/`_blocks` (with subclass/bounds fallback) and `B8-6` `date.min`/`date.max` guards in `_blocks`, `_window`, `_real_days`, and `schedule`. | `HLR-6220`, `HLR-6221`, `LLR-6220.1`–`LLR-6221.2` |
| 2 | `taskboard/plan_view.py` | Add `B8-4` `_frame_cache` on `PlanView` for reading/size invariant frame components + per-line `bar_cache`, and `B8-7` `text-wrap: nowrap; text-overflow: clip;` + horizontal clip of `#pv-bars` to `max(0, w - widths.field)` below 80 cols. | `HLR-6222`, `HLR-6223`, `LLR-6222.1`–`LLR-6223.2` |
| 3 | `taskboard/postmortem_view.py` | Add `B9-8` `stat`-keyed `_HISTORY_CACHE` (max 16 entries + `_clear_history_cache()`) inside `compile_for` keyed by `(resolved_path, st_mtime_ns, st_size, id(history.read))`. | `HLR-6224`, `LLR-6224.1`–`LLR-6224.2` |
| test | `tests/test_postmortem_view_app.py` | Re-baseline 3 `every_kind_reads` count lines (`test_tc_7405`, `test_at_5983`, `test_tc_7466`) for amended `LLR-5970.6` / `LLR-5983.3` (`B9-8` cache hit on unchanged file + re-read on append). | `HLR-6224`, `LLR-6224.1`–`LLR-6224.2` |
| test | `tests/test_batch12_inc12c.py` | Increment verification suite (`TC-8060..TC-8069`, `AT-6220..AT-6224`). | `US-6203`, `HLR-6220`–`HLR-6224` |

## Counts

- User stories: 1 (`US-6203`)
- High-level requirements: 5 (`HLR-6220`–`HLR-6224`)
- Low-level requirements: 10 (`LLR-6220.1`–`LLR-6224.2`)
- Total active requirements: 15 (0 withdrawn)
- Source files in slice: 3 (`taskboard/plan.py`, `taskboard/plan_view.py`, `taskboard/postmortem_view.py`)
