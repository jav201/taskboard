# CI windows-latest fixes: run 50424813557 (main 6c7221d, batch 8)

Branch `fix/b8-windows`. Both Windows-only failures are on the **test side**. Neither is a
product defect, and batch 8 did not change the path either test measures. Linux job
155583651802 fails only the 2 known pre-existing tests (TC-2409, AT-4656). Windows job
155583651365 fails those 2 plus these 2: 2 failed, 6410 passed, 40 skipped, 1:14:08.

| # | Test | Side | Fix |
|---|------|------|-----|
| 1 | `test_tray_app.py::test_TC_6676_LLR_5811_7_enter_closes_after_the_jump[80x24]` | test (layout race) | `tests/test_tray_app.py:2558` new `_a3_layout_settled`; called at `:3222` |
| 2 | `test_link_migration.py::test_TC_518_migration_cost_is_bounded_on_hostile_boards` | environment (timing noise on a thin margin) | `tests/test_link_migration.py:308` new `_migration_cpu`; used at `:365-367`; bound unchanged |

Local runtime for every check below: Linux, Python 3.14.10, Textual 8.2.8. CI uses Python 3.12.
No Python 3.12 interpreter exists on this machine.

---

## 1. TC-6676 `enter_closes_after_the_jump[80x24]`: `assert 79 == 80`

### CI excerpt (job 155583651365)

```
    async def test_TC_6676_LLR_5811_7_enter_closes_after_the_jump(tmp_path, frozen, size):
            await _a3_ready(app, pilot, frozen)
            await _a3_open(pilot)
            await press(pilot, "enter")
            assert not _a3_is_open(app)
            _a3_at(app, ex("jump", "portal_e1"))
>           assert _a3_board_width(app) == size[0]
E           AssertionError: assert 79 == 80
E            +  where 79 = _a3_board_width(TaskboardApp(title='taskboard', ...))
tests\test_tray_app.py:3185: AssertionError
```

The brief said a strip was 79 wide. That is not what failed. The failing value is
`#board`'s `region.width` after `↵` closes the panel and the gantt is shown. The add-strip
test (`strip.region.width == size[0]`) passed on Windows.

### Cause

The missing column is the scrollbar of `#viewport`, and it is there for only one layout
pass. The steady state is 80 wide on both platforms.

1. Below 120 columns the panel is `-full` and covers the board. `#board` is 0×0 behind it.
   With `w=0, h=0`, `refresh_view` renders 24 lines.
2. `↵` jumps (the view becomes the gantt) and closes the panel. The first layout pass gives
   `#viewport` 80×21, but the board still holds 24 lines. The viewport (`VerticalScroll`,
   `scrollbar-size: 1 1`) shows its scrollbar, so `#board` is 79 wide.
3. `BoardView.on_resize` calls `refresh_view`, which renders 21 lines at 79. The next layout
   pass hides the scrollbar, and `#board` is 80 wide again.

Trace of `render_view` calls on Linux around the `↵` (a spy on `taskboard.app.render_view`).
The transient also happens on Linux:

```
render gantt w=0 h=0 lines=24
render gantt w=0 h=0 lines=24
render gantt w=80 h=21 lines=21
render gantt w=80 h=21 lines=21
render gantt w=79 h=21 lines=21     <- scrollbar pass
render gantt w=79 h=21 lines=21
render gantt w=80 h=21 lines=21     <- settled
```

**Why only Windows reads it.** Each `pilot.pause()` forces one layout pass
(`screen._on_timer_update()`). Textual's `wait_for_idle(0)` also sleeps 20 ms inside
`pilot.press`/`pilot.pause`. On Linux the screen's 60 fps update timer usually fires during
that sleep and adds a layout pass. Windows' clock ticks every 15.6 ms, so the timer often
misses that window. As a result, `press(pilot, "enter")` (`pilot.press` plus 2 pauses) reads
the board one pass before it settles. The 118x30 case passed on both platforms, in CI and
here.

### Fix (test, deterministic, bounded, fails loudly)

The new `_a3_layout_settled(pilot)` is at `tests/test_tray_app.py:2558`. It follows the same
pattern as `when_strip_fixture.hold_no_selection`, the earlier Windows flake fix B-6-win.

- It counts `refresh_view` calls and pauses until 3 pauses in a row have no
  `refresh_view` call and the same `#board` region.
- It is bounded at 50 pauses. If the layout never settles it raises
  `AssertionError("the layout never settled: …")`.

The test calls it at `:3222`, just before `assert _a3_board_width(app) == size[0]`. The
assertion and its expected value are unchanged.

### Linux evidence

The Windows condition is simulated with `/tmp/b8sim/coarse_timer.py`, a pytest plugin. It
replaces `textual.app.wait_for_idle` and `textual.pilot.wait_for_idle` with `sleep(0)`, so
the update timer gets no window and only the pass each pause forces runs.

| Run | Before the fix | After the fix |
|-----|----------------|---------------|
| Linux, as is | 2 passed | 2 passed |
| Linux + `coarse_timer` (Windows simulated) | **80x24 FAILED `assert 79 == 80`**, 118x30 passed (the CI result exactly) | 2 passed |
| Width per pause under the simulation | `[79, 80, 80, 80, 80, 80, 80]`: settled one pause later | — |
| Negative control `eat_column` (`#viewport` always shows its scrollbar: a real one-column defect) | — | **FAILED** `79 == 80` and `117 == 118`, with and without `coarse_timer` |
| Negative control: a board that never stops refreshing (`set_interval(0.005, refresh_view)`) | — | `_a3_layout_settled` raises `the layout never settled: … 8389 refreshes in 50 pauses` |

The NC in the test's docstring ("close before `details`") is untouched. The check reads the
same width; it now reads it once the layout has settled.

### Product note (not fixed: outside this pass, pre-existing)

While the board is hidden, the board renders a 24-line fallback. As a result, closing the
full-width panel (and the first start, which shows the same 79→80 sequence) lays out one
pass with a scrollbar. In a real terminal that would be at most a one-frame flicker of a
1-column scrollbar. The steady state is correct. It could be avoided by not rendering, or
rendering for the coming size, while `#board` is 0×0. That is a product change for the
owner to decide on.

### What only Windows CI can confirm

That the settled width is 80 on windows-latest, which the Linux simulation predicts, and that
50 pauses are enough there. Under the simulation, one more pause was enough.

---

## 2. TC-518 `migration_cost_is_bounded_on_hostile_boards`: `assert (718.453125 - 716.4375) < 2.0`

### CI excerpt (job 155583651365)

```
        for tasks, bound in ((closed_chain, 1.0), (rotating, 2.0)):
            b = Board([], tasks, tmp_path / "h.json", phases=["Doing", "Done"])
            t0 = time.process_time()
            migrate_links(b)
>           assert time.process_time() - t0 < bound
E           assert (718.453125 - 716.4375) < 2.0
E            +  where 718.453125 = <built-in function process_time>()
tests\test_link_migration.py:344: AssertionError
```

The brief said this was a memory delta in MB. It is not. The numbers are
`time.process_time()` CPU seconds: 716 s of process CPU had been used before this test.
The rotating arm measured **2.015625 s** against **2.0 s**. That is 129 × 1/64 s: one Windows
`process_time` tick (15.625 ms) over the bound.

### What the requirement says

TC-518, the security note S3-2 in the test, and **D-526** (`2026-10-04-batch-01/01-requirements.md:466`):
*"A dense rotating closed board (800 × 400 links) migrates in < 2 s, once at start."*

- It is a bound on the migration's own CPU cost.
- The test's RED is an algorithm that searches per link or dedupes linearly.
- The margin was already flagged at design time (increment-001 review, N2 LOW): "~1.2 s
  (bounded 2 s, D-526; margin thin on a slow host)".

### Did batch 8 add cost? No

- **Code.** `git diff 47bc102 6c7221d -- taskboard/models.py` touches only `Stage.solo`,
  `normalise_stage_entry`, `apply_project_stages`, and `Board.writes`, which is set in
  `__init__` and incremented in `save`/`save_atomic`. None of these is called by
  `migrate_links`. `migrate_links`, `is_open` and `Task` are unchanged. The test is
  unchanged since 47bc102.
- **Timing.** The rotating arm, process CPU, 5 runs each, measured here:

  | Source | Min | Max |
  |--------|-----|-----|
  | 6c7221d (batch 8) | 1.108 s | 1.145 s |
  | 47bc102 (before batch 8, `git archive`) | 1.101 s | 1.141 s |

  Holding 5 M extra tracked objects alive: 1.096 s. With `gc` disabled: 1.076 s. One young
  collection runs inside the window. Garbage collection does not explain the gap.
- **History.** TC-518 passed on every earlier Windows job checked: 155373560365 (47bc102),
  155341907918, 155309616358, 155198616872 and 155143897669.
- **Pace.** The first 2,880 tests, mostly files batch 8 did not touch, ran at the same pace
  on both Windows runs: ratio 1.03–1.06. So there is no evidence of a globally slower host
  either. The job's longer total (1:14 against 48:42) comes from batch 8's added tests.

### Cause

The cause is environment noise on a thin margin. The arm's cost is about 1.1 s here
(Linux, Python 3.14). On windows-latest with Python 3.12 it was about 2.0 s, and one run
landed one clock tick over. Batch 8 changed nothing it measures.

The margin of every arm, measured here (min and max of 5 runs):

| Arm | Bound | Margin |
|-----|-------|--------|
| chain | 1.0 s | ×74 |
| chain+many | 1.0 s | ×33 |
| dense | 1.0 s | ×14 |
| hub+spokes | 1.0 s | ×65 |
| closed_chain | 1.0 s | ×134 |
| **rotating** | **2.0 s** | **×1.78** |

Only the rotating arm is thin.

### Fix (test, bound unchanged)

The new `_migration_cpu(board_of, bound, runs=3)` is at `tests/test_link_migration.py:308`.

- Each run uses a fresh `Board` and calls `gc.collect()` first, then times `migrate_links`
  with `process_time`.
- It runs up to 3 times and stops at the first run under the bound.
- The assertion at `:365-367` is `min(times) < bound`. Its message carries every run, so a
  future Windows failure records the data.
- It applies to the S3-2 loop (`closed_chain` 1.0 s, `rotating` 2.0 s). The first loop is
  untouched.

**Why it still checks the requirement.** `migrate_links` is deterministic. Its cost is the
same on every run, and host noise (contention, a collection inside the window, the clock
tick) only adds to it. The best run is the standard estimate of the cost, as `timeit` takes
it. A regression over the bound is over it on every run, so the minimum still fails:

- The per-link-walk mutant (M2) ran **> 298 s on one run** (killed at the 300 s cap) against
  the 2 s bound.
- A deterministic +1.0 s on every run still fails the new test: `assert 2.0309… < 2.0`.

### Linux evidence

`/tmp/b8sim/cpu_noise.py` is a pytest plugin that burns +1.0 s of CPU in `migrate_links` on
the rotating board. The before column runs the base test (`git show HEAD:…`).

| Condition | Before the fix | After the fix |
|-----------|----------------|---------------|
| No noise | passes (~1.1 s) | passes |
| `B8_NOISE=first`: a transient on the first run only | **FAILED** `(2.7748 - 0.6729) < 2.0` | **passed** |
| `B8_NOISE=every`: a deterministic regression | **FAILED** | **FAILED** `assert 2.0309… < 2.0` |

### What only Windows CI can confirm

That the best of 3 runs on windows-latest with Python 3.12 is under 2.0 s. If the runner's
own cost for this arm is at or above 2.0 s on every run, the test will still fail, and the
message will show all 3 times. In that case D-526's bound becomes an owner decision with
data. It is not something to relax here.

---

## Suites run (Linux, `HOME=$(mktemp -d)`)

`tests/test_tray_app.py tests/test_link_migration.py tests/test_hygiene.py tests/test_english.py tests/test_markup_census.py`:
**281 passed, 3 skipped, 0 failed in 307 s.** The 3 skips are platform skips that existed
before this fix, all Windows-only tests:

- `test_link_migration.py:557`: "only Windows refuses a swap onto a read-only file"
- `test_tray_app.py:3582`: the `nt`-only case-insensitive path test
- `test_tray_app.py:3617`: its POSIX skip

The whole suite was not run, as the brief required. No git command that changes state was
run. `~/.taskboard`, the clipboard and other worktrees were not touched. The scratch files
(simulation plugins, diagnostics) live in `/tmp/b8sim` and `/tmp/b8diag`, outside the repo.
