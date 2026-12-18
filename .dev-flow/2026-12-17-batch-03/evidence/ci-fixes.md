# CI corrective pass — batch 2026-12-17-batch-03 (batches 5–7 on `main` 132d8fd)

**All six new CI failures are test or environment defects. None is a product defect on
Windows.** Each fix keeps every assertion and makes it hold on both platforms:

- Two Windows failures came from the checkout: git's `core.autocrlf` rewrites LF goldens
  as CRLF.
- One Windows failure came from the test's no-network guard. It refused the loopback
  connect that `socket.socketpair()` uses on Windows, so asyncio's event loop could not
  start.
- Two Windows failures were wait races with Textual's wall clock: a 0.2 s animated scroll,
  and a 1/120 s resize timer. `Pilot.pause()` returns sooner on Windows.
- The Linux failure came from the Python version: on Python 3.12, `Path.exists()` raises
  on a mode-000 folder instead of returning False.

Every cause was reproduced on Linux by simulating the Windows (or 3.12) condition:
RED on the `main` test code, GREEN with the fix. The touched files and the law guards are
GREEN on Linux: 329 passed on Python 3.14.10 and 329 passed on Python 3.12.16.

- Worktree `/home/javierg/github/taskboard-wt/ci-fix`, branch `fix/ci-b567` from `main`
  `132d8fd`. No git command that changes state was run. Nothing was committed or pushed.
- Every python run used `HOME=$(mktemp -d)`. Interpreters: the project venv (Python
  3.14.10), and a scratch venv `/tmp/tb312` (Python 3.12.16, the CI's exact patch level,
  `pip install -r requirements.txt`).
- CI logs: `gh run view --job 155143897426 --log` (ubuntu) and `--job 155143897669`
  (windows), run 50297805982. Pre-existing failures are not touched: Linux TC-2409 and
  AT-4656.
- RED runs used a scratch copy of the tree, `/tmp/cifix/crlf-copy`, with the `main` test
  files restored from `git show 132d8fd:<file>`. They never ran on the worktree.
- The simulation plugins are in `evidence/ci-sim/`. Load them with `PYTHONPATH=<ci-sim>
  python -m pytest -p <plugin>`:
  - `sim_win_socketpair.py`: `socket.socketpair = socket._fallback_socketpair`. This is
    the Windows build of the pair.
  - `sim_win_idle.py`: Pilot's idle check passes after its first 20 ms window. This is
    what a 15.6 ms `process_time()` tick allows on Windows.
  - `sim_win_idle0.py`: a harsher version. The idle check passes with no wall-clock
    window, so only the message ordering of `_wait_for_screen` remains.
  - `guard_nc_probe.py`: the negative control for the narrowed network guard.

| # | CI job | test | cause | side | requirement | fix (file:line) |
|---|---|---|---|---|---|---|
| 1 | windows | `tests/test_lens_drawn.py::test_TC_6054_no_lens_goldens_unchanged` | `core.autocrlf` checks the LF golden JSONs out as CRLF. The raw-byte SHA-256 then differs: `bb332531…` is exactly the CRLF form of `band_shed_base_frames.json`. | test (environment: checkout EOL) | LLR-5637.2 (TC-6054) | `tests/lens_drawn_fixture.py:31` new `golden_sha256(path)` hashes the bytes with CRLF folded to LF. `tests/test_lens_drawn.py:805`, `:812` use it. |
| 2 | windows | `tests/test_lens_drawn_app.py::test_AT_5637_no_lens_goldens_and_origin_probe` | Same as 1. | test (environment: checkout EOL) | AT-5637 / HLR-5637 | `tests/test_lens_drawn_app.py:632`, `:639` use `golden_sha256`. |
| 3 | windows | `tests/test_entries_app.py::test_at_5715_owner_stakeholders_and_the_default_follow_up` (setup ERROR) | `nothing_sent` patched `socket.socket.connect` to refuse. Windows has no AF_UNIX `socketpair`, so `_fallback_socketpair` connects over loopback, and the Proactor loop's `_make_self_pipe` needs that pair. The loop never started. | test (no-network guard too wide) | AT-5715 (LLR-5715.1-.3, "no connection is opened") | `tests/entries_fixture.py:244-277`: a connect passes only inside `socket.socketpair()`, which is wrapped at `:265` and patched at `:274`. Every other `connect`/`create_connection` is still refused and recorded (`:260`, `:272`). |
| 4 | windows | `tests/test_stage_editor_app.py::test_tc_6510_a_stage_name_holding_markup_is_shown_literally` | `ol.scroll_visible()` starts a 0.2 s animated scroll of `#modal-box`, and the test waits only 2 pauses. On Linux they happen to last about 0.2 s; on Windows they return sooner, so the frame is read with the form not yet scrolled and the stage rows below the fold. The painted screen was the modal over the home, not a lost modal. | test (wait race) | LLR-5704.7 (TC-6510) | `tests/test_stage_editor_app.py:352`, `:355`: `scroll_visible(animate=False)`. This is the same form the file already uses at `:792`. |
| 5 | windows | `tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | `pilot.resize_terminal` posts the Resize and pauses once. Textual hands the screen the Resize from a 1/120 s timer (`App._on_resize`), and the heal runs in `BoardView.on_resize → refresh_view`. On Windows the one pause ended before that timer fired. `await press(pilot)` with no keys waits for nothing. | test (wait race) | LLR-5729.1 (TC-6411) | `tests/test_stage_gantt_keys.py:70` new `_resize(pilot, size)`: resize, wait (bounded, failing loudly) until `#board` is laid out at a new size, then `settle(pilot, 2)` so the board's own Resize is handled. Used at `:354`, `:362`, and `:432` (the same race in the addendum test, see §5). |
| 6 | ubuntu | `tests/test_followup_notice.py::test_TC_6465_LLR_5733_3_a_locked_board_is_unreadable_not_missing` | The `PermissionError` is not a teardown problem: the `finally` already restores `0o700`. On Python 3.12, `pathlib.Path.exists()` ignores only ENOENT/ENOTDIR/EBADF/ELOOP and re-raises EACCES. On 3.14, where the examples were computed, `Path.exists()` calls `os.path.exists` and returns False. The test's own control line crashed. | test (Python-version portability) | LLR-5733.3 (TC-6465) | `tests/test_followup_notice.py:400`: `os.path.exists(locked / "board.json")`. It is False on 3.12 and 3.14, so the assertion `exists is locked_path_exists_says` (False) is unchanged. The docstring at `:383-390` says why. |

## 1–2. The no-lens goldens (TC-6054, AT-5637) — CRLF checkout

CI traceback (windows-latest):

```
tests\test_lens_drawn.py:805: AssertionError
>           assert hashlib.sha256(path.read_bytes()).hexdigest() == g["sha256"], key
E           AssertionError: band_base
E           assert 'bb332531e8de...903eac3a046ca' == '7bd88ab2a2b9...79d756fb4252c'
tests\test_lens_drawn_app.py:632: AssertionError   (same values)
```

**Cause.** The CI's hash is the CRLF form of the committed LF file. The two other goldens
would differ the same way:

```
$ python3 -c "...sha256(Path(f).read_bytes().replace(b'\n', b'\r\n'))..."
tests/band_shed_base_frames.json      bb332531e8deffaaf4e74863a6155db85b9ab44057dc7180e5c903eac3a046ca   <- the CI value
tests/band_shed_app_frames.json       2d811cf71b9c6a45817f2a8a0926410c6b87a49bde03751b38554c6b431bcbe4
tests/milestone_row_present_base.json 74c187e1c6914946b09673cf0568272467de0772ceac80b0389dce2229bb406a
```

All three files have 0 CR bytes in git, and `.gitattributes` gives them no attribute. The
Windows runner's git checks them out with `core.autocrlf=true`.

**Side: the test, with the environment as trigger.** The requirement is that the shipped
goldens are unchanged. A checkout-time EOL rewrite is not a change to them.

**Fix.** Both tests now use `lens_drawn_fixture.golden_sha256(path)`, which is
`sha256(bytes.replace(b"\r\n", b"\n"))`. Two alternatives were rejected:

- `.gitattributes` `-text`/`eol=lf` for the three files would fix fresh clones only. An
  existing Windows clone, such as the owner's, keeps its CRLF files until re-checkout.
- Re-recording per-platform hashes would need two oracles for one content.

On an LF checkout the bytes are hashed unchanged, so Linux behaviour is identical.

**Linux evidence** (scratch copy with the three goldens rewritten LF→CRLF, as autocrlf
writes them):

```
== BASE tests on CRLF goldens ==
E           AssertionError: band_base
E           assert 'bb332531e8de...903eac3a046ca' == '7bd88ab2a2b9...79d756fb4252c'
E           AssertionError: assert 'bb332531e8de...903eac3a046ca' == '7bd88ab2a2b9...79d756fb4252c'
2 failed in 0.37s
== FIXED tests on CRLF goldens ==
2 passed in 1.61s
== FIXED tests, one golden byte changed (NC) ==
E           AssertionError: band_app
E           assert 'fe34d1493a8c...1f6754249838a' == '07d9489b8290...c05308cdd60cb'
2 failed in 0.24s
```

The NC shows the check still fails on a single changed content byte.

**Only the Windows CI can confirm the rest of each test.** On Windows both tests stopped at
the first hash, so nothing after it has ever run there:

- TC-6054: the live kanban/chainmap band frames, the presentation rows and hints, the l0
  deck hashes, and the app band frames read through `run_test`.
- AT-5637: the lens origin probe.

## 3. AT-5715 — the no-network guard refused asyncio's own socketpair

CI traceback (windows-latest, ERROR at setup):

```
C:\...\asyncio\proactor_events.py:787: in _make_self_pipe
    self._ssock, self._csock = socket.socketpair()
C:\...\Lib\socket.py:623: in _fallback_socketpair
    csock.connect((addr, port))
args = (<socket.socket [closed] fd=-1, family=2, type=1, proto=0>, ('127.0.0.1', 59123))
>       raise OSError("no network in this test")
E       OSError: no network in this test
tests\entries_fixture.py:250: OSError
```

The PytestUnraisableExceptionWarning on the next test, `'ProactorEventLoop' object has no
attribute '_ssock'`, is the half-built loop of this setup being collected.

**Cause.** `nothing_sent` replaced `socket.socket.connect` for the whole test, the loop's
setup included. On Linux `socket.socketpair` is a native AF_UNIX pair with no `connect`.
On Windows it is `_fallback_socketpair`, a loopback AF_INET connect between two sockets of
the process.

**Side: the test.** The guard was wider than its purpose: the app opens no connection
there.

**Fix.** The guard is in `tests/entries_fixture.py:244-277`:

- `socket.socketpair` is wrapped. Only while it runs does the patched `connect` call the
  real one.
- Every other `socket.socket.connect`, every `socket.create_connection` and
  `webbrowser.open` is still refused and recorded.
- `assert nothing_sent == []` at `tests/test_entries_app.py:566` is unchanged.

**Linux evidence.** RED on the `main` fixture with Windows' socketpair simulated, GREEN
with the fix:

```
== BASE, Windows socketpair simulated ==   (-p sim_win_socketpair)
E       OSError: no network in this test
ERROR tests/test_entries_app.py::test_at_5715_owner_stakeholders_and_the_default_follow_up
1 error in 0.39s
== BASE, plain Linux ==          1 passed in 2.34s
== FIXED -p sim_win_socketpair == 1 passed in 2.36s
== FIXED  ==                     1 passed in 2.36s
```

The negative control `evidence/ci-sim/guard_nc_probe.py` passes with and without
`-p sim_win_socketpair` (`1 passed` ×2). In that probe:

- `socket.socketpair()` passes and records nothing.
- A `socket().connect(("127.0.0.1", 9))` and a `create_connection(("example.com", 25))`
  each raise `no network in this test`.
- After them, the guard has recorded 2 calls.

**Only the Windows CI can confirm the test body.** AT-5715 has never run past setup on
Windows. This is its first Windows run.

## 4. TC-6510 — an animated scroll read too early

CI traceback (windows-latest):

```
tests\test_stage_editor_app.py:351: AssertionError
>               assert h["row_plain"] in _painted(app), h["raw"]
E               AssertionError: [b]x[/b]
E               assert '[b]x[/b]' in '\u25c6 TASKBOARD \xb7 grid 2\xd71   ...   0 open \xb7 0 due... ? Map  ; More  q Quit  B Boards ...'
```

**Cause: not a product difference.** The middle of that string is cut by pytest. The home
header and footer are in every paint of this modal, on Linux too: `_painted` renders the
modal over its background screen.

What differs is time:

- `ol.scroll_visible()` animates `#modal-box.scroll_y` over 0.2 s of wall clock.
- `settle(pilot, 2)` is two `Pilot.pause()` calls. Each ends when Textual's
  `wait_for_idle` sees less than 1 ms of CPU in a 20 ms window.
- Windows' `process_time()` ticks in 15.6 ms steps, so that idle check passes at the first
  window.

The Linux probe shows the margin is already thin:

```
after scroll_visible, 0 pause   row0 painted: False  scroll_y: []
1 pause 0.052s                  row0 painted: False  scroll_y: [('modal-box', 9.40)]
2 pause 0.202s                  row0 painted: True   scroll_y: [('modal-box', 20.99)]   (end value 21, duration=0.2)
```

**Side: the test** (a wait race). **Requirement:** LLR-5704.7. The requirement is about
what is painted, not about the scroll animation.

**Fix.** `ol.scroll_visible(animate=False)` at `tests/test_stage_editor_app.py:352` and
`:355` (the second call precedes the click sweep). TC-6515 in the same file already does
this at `:792`.

**Linux evidence.** With `-p sim_win_idle` the `main` test fails with the CI's exact
message. The fix passes under both simulations and plainly on 3.14 and 3.12:

```
== BASE, sim_win_idle ==
E               AssertionError: [b]x[/b]
E               assert '[b]x[/b]' in '◆ TASKBOARD · grid 2×1 ... 0 open · 0 due... ? Map  ; More  q Quit  B Boards ...'
FAILED tests/test_stage_editor_app.py::test_tc_6510_a_stage_name_holding_markup_is_shown_literally
== FIXED, sim_win_idle ==   3 passed      (with the two TC-6411 tests)
== FIXED, sim_win_idle0 ==  3 passed
== FIXED, plain Linux 3.14 == 3 passed
== FIXED, plain Linux 3.12 == 3 passed
```

**Only the Windows CI can confirm the rest of the test.** On Windows it stopped at the
first row, so these have not run there yet:

- the other two hostile rows;
- the click sweep: `app.is_running` and the modal still open.

## 5. TC-6411 — the resize heal read before the resize reached the board

CI traceback (windows-latest):

```
tests\test_stage_gantt_keys.py:339: AssertionError
>           assert app.stage_sel == as_key(heal["task_t_pagos_80x24"])
E           AssertionError: assert ('task', 't-pagos') == ('stage', 'p-portal', 's3')
```

**Cause.** The resize reaches the heal through this chain:

1. `pilot.resize_terminal` posts `Resize` to the app and pauses once.
2. `App._on_resize` arms `set_timer(1/120, _check_resize)`.
3. The timer posts the Resize to the screen, and the screen lays out again.
4. `#board` (`BoardView`) gets its own Resize.
5. `on_resize → refresh_view → _stage_sel_reset` performs the heal.

Step 2 is wall-clock. On Windows the single pause can end before the timer fires. The next
line, `await press(pilot)` with no keys, waits for nothing. The selection is then read
un-healed.

Traced on Linux with no idle window (`sim_win_idle0`): 8 pauses later the board was still
196×59, the resize timer still armed, and the selection `('task','t-pagos')`. The heal is
correct once the chain runs: see GREEN below.

**Side: the test** (a wait race). **Requirement:** LLR-5729.1.

**Fix.** `tests/test_stage_gantt_keys.py:70` adds `_resize(pilot, size)`:

- It resizes, then polls `pilot.pause(0.01)`, which is real time, until `#board`'s size
  changes. It gives up after 200 polls with an `AssertionError`, so it cannot pass
  silently.
- It then runs `settle(pilot, 2)`. The first pause's `_wait_for_screen` drains the
  board's queued Resize, so `refresh_view` has run.

It replaces `resize_terminal` + `press(pilot)` at `:354` and `:362` (TC-6411 a/b). It is
also used at `:432` in `test_TC_6411_LLR_5729_1_addendum_E3_G3_14_scroll_and_heal_repaint`.
That test has the same race. It passed on Windows CI by timing. With the race lost it
fails with `IndexError: tuple index out of range` at `healed[2]`, as shown under
`sim_win_idle0` below. It never checks a stale selection silently.

**Linux evidence:**

```
== BASE, sim_win_idle0 ==
FAILED tests/test_stage_editor_app.py::test_tc_6510_a_stage_name_holding_markup_is_shown_literally
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock
       E AssertionError: assert ('task', 't-pagos') == ('stage', 'p-portal', 's3')     <- the CI's assertion
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_addendum_E3_G3_14_scroll_and_heal_repaint
       E IndexError: tuple index out of range   (healed[2] on the un-healed task key)
3 failed in 3.51s
== FIXED, sim_win_idle0 ==  3 passed in 6.27s
```

With the milder `sim_win_idle`, the `main` TC-6411 still passed on Linux. The CI run is
the RED evidence for the milder timing, and `sim_win_idle0` reproduces it.

**Only the Windows CI can confirm the later sub-cases.** TC-6411 b (fold 4 at 194×29) and
c (a closed roadblock heals to `None`) have not run on Windows yet.

## 6. TC-6465 (Linux) — `Path.exists()` raises on Python 3.12

CI traceback (ubuntu-latest, Python 3.12.16):

```
>           exists = (locked / "board.json").exists()
tests/test_followup_notice.py:394:
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/pathlib.py:860: in exists
    self.stat(follow_symlinks=follow_symlinks)
E       PermissionError: [Errno 13] Permission denied: '/tmp/pytest-of-runner/.../locked/board.json'
```

**Cause.** It is not cleanup: the `finally` restores `0o700` before pytest's teardown. The
cause is the stdlib version:

```
3.12.16 os.path.exists -> False; Path.exists raises PermissionError
3.14.10 os.path.exists -> False; Path.exists -> False      (3.14's Path.exists is `return os.path.exists(self)`)
```

The examples were computed with the project venv, which is 3.14. CI and the `pyproject`
floor are 3.12.

**Side: the test** (Python-version portability).

**Requirement.** LLR-5733.3: the locked board is `file unreadable` although an existence
probe calls it absent. The product reader `read_board_quiet` returned the right state on
3.12. The failure was on the test's next line.

**Fix.** `tests/test_followup_notice.py:400` uses `os.path.exists(...)`, which is what 3.14's
`Path.exists` is. Both assertions are unchanged, and the docstring explains the choice.

**Linux evidence:**

```
== BASE, Python 3.12 ==   E PermissionError: [Errno 13] Permission denied: '.../locked/board.json'   1 failed
== FIXED, Python 3.12.16 == 1 passed
== FIXED, Python 3.14.10 == 1 passed
```

**Windows.** The test is skipped there by design (POSIX non-root only).

## Touched files and the law guards (Linux)

This run covers the seven touched test files, the other user of `entries_fixture`
(`tests/test_entries.py`) and the six law guards. It is not the whole suite.

```
$ HOME=$(mktemp -d) python -m pytest -q -p no:cacheprovider tests/test_lens_drawn.py \
    tests/test_lens_drawn_app.py tests/test_followup_notice.py tests/test_entries_app.py \
    tests/test_entries.py tests/test_stage_editor_app.py tests/test_stage_gantt_keys.py \
    tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py \
    tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
Python 3.14.10 (project venv):  329 passed in 417.11s (0:06:57)
Python 3.12.16 (/tmp/tb312):    329 passed in 438.55s (0:07:18)
```

Only test code changed: `git status` shows 7 modified files under `tests/` and the new
`evidence/ci-fixes.md` and `evidence/ci-sim/`. No file under `taskboard/` changed.

## Found, not fixed (out of this pass's scope)

*(The crash is now fixed: see "Product fix: an inaccessible registered board" below. The
3.14 mislabel stays backlog.)*

**On Python 3.12, a registered board in a locked folder raises in the lane readers.** On
3.14 it is mislabelled `file missing` instead. Two pre-existing places probe existence
with `Path.exists()`:

- `taskboard/app.py:1000` (`board_lanes`: agenda, people view, `H` report) and `:847`;
- `taskboard/boards.py:619` (`peek_board`).

The incG4 corrections (`incG4/e3-corrections.md:128-132`, E3-G4-10) record the mislabel as
backlog. On 3.12, the declared floor, it is worse. Measured with `/tmp/tb312`:

```
3.12.16 peek_board raises PermissionError
3.14.10 peek_board -> {}
```

These are product paths outside the six failures, so they are reported here and not
changed. Windows 3.12 is likely the same for an ACL-denied path, because WinError 5 is not
among pathlib's ignored errors there. That has not been measured.

**Two items only a Windows CI run can settle:**

- The six tests above, past the lines that failed. The tails that never ran on Windows are
  listed per section.
- Whether any other test in the suite has the same wait pattern and passes on Windows only
  by timing. Only the three resize sites and the two scroll calls in the failing files
  were changed.

## Product fix: an inaccessible registered board

**One registered board whose path the OS cannot check no longer crashes the app.** The
home `B`, the agenda `A`, the list `N`, the people view, `H`, the lens `#`, the capture
pad's suggester, the move pickers and the capture pad's filing all treat that board as
`file unreadable`. Nothing raises and nothing is written. The open board's own load
(`Board.load`, `models.py:1466`) is unchanged.

**Requirement R-CI-1** (EARS, unwanted behaviour; the canon row and id are the
conductor's):

> If a registered board's path cannot be checked (the OS raises), then the system shall
> treat that board as unreadable — `file unreadable` where the board's state is shown (the
> home card, the lanes of the agenda, the list, the people view, `H` and the capture
> pad's suggester, the lens notice), a refusal where the board would be opened, moved to,
> filed into or undone in — and shall raise no exception and write no file.

- **Threshold:** 14/14 cases pass on Python 3.12.16 and 3.14.10. That is 7 tests, each
  with 2 OS errors: `PermissionError` (a locked folder) and `OSError(21, …)` (WinError 21,
  a drive that is not ready). In all 14: 0 unhandled exceptions and 0 changed bytes
  under the board's folder.
- **NC:** RED on the tree before the fix (14/14 failed). Each of 10 sites, reverted
  alone, fails at least one case (below).

**Cause.** Python < 3.14 `Path.exists()` re-raises every stat error except ENOENT, ENOTDIR,
EBADF and ELOOP, and except WinError 21, 123 and 1921 on Windows (3.12's
`pathlib._ignore_error`). An EACCES (WinError 5) or an I/O error from a sync client
therefore raises. 3.14 returns False. Note that 3.12 itself ignores WinError 21: there the
board reads as `file missing` and does not crash. The tests raise `OSError(21, …)`
directly, as a stand-in for any error 3.12 does not ignore.

**Fix** (3 source files). A helper `boards.file_state(path)` (`boards.py:614`) returns
`""`, `file missing`, or `file unreadable` when `exists()` raises. It is used at every
existence check on another registered board's path:

| site | before | now |
|---|---|---|
| `boards.py:307` `Registry.opening` | raised at start when the last board was inaccessible | skipped like a missing file (the next board opens) |
| `boards.py:625` `peek_board` | raised | the check moved inside its `try`: `file_unreadable` |
| `boards.py:691` `_stamp`, `:710` `_refusal`, `:926` `_task_refusal` (move plans) | raised | `the target board's file cannot be read` |
| `app.py:848` `BoardsHome._load` (start, `B`) | raised | `peek_board` → card `file unreadable` |
| `app.py:1001` `board_lanes` (`A`, `N`, people, `H`, the suggester) | raised | lane `(…, None, "file unreadable")` |
| `app.py:3582` `switch_board` (`↵` on a card) | raised | `<name>: its file cannot be read (<path>). Nothing was opened.` |
| `app.py:6720` `↵` on another board's row in the lens | raised | the read fails: `<name>: file unreadable`, the lens is kept |
| `inbox.py:1249`, `:1427`, `:1705`, `:1781` (filing, appending and undoing into another board) | raised | the locked read's `except OSError` refuses |

Already safe and not changed: the start notice (`read_board_quiet`), the lens sources
(`lens.sources`), the added list's history read, and `--open`/`--report`
(`_a_board_file`). The move itself (`move_project`, `move_task`) runs inside the callers'
`except OSError`.

**Test.** `tests/test_boards_inaccessible.py` (new) has 7 tests, each run with both
errors. The fixture `lock(folder)` makes every `Path.exists/is_file/is_dir/stat/
read_text/read_bytes` and every `os.stat` under the folder raise. This is how 3.12 behaves
for such a folder, and the fixture reproduces it on any Python. The two pilot tests open
each view and assert it by screen class (`AllBoardsAgenda`, `AddedList`, `TagPicker`,
`CaptureView`), so neither can pass without reaching the view.

**RED** (worktree before the fix, `taskboard.__file__` =
`/home/javierg/github/taskboard-wt/ci-fix/taskboard/__init__.py`, Python 3.14.10). Each
failure is at the site it targets:

```
test_R_CI_1_peek_board_reads_it_as_unreadable[*]          taskboard/boards.py:619: in peek_board
test_R_CI_1_board_lanes_label_it_file_unreadable[*]       taskboard/app.py:1000: in board_lanes
test_R_CI_1_the_start_never_opens_it[*]                   taskboard/boards.py:307: in opening
test_R_CI_1_a_move_to_it_is_refused_as_unreadable[*]      taskboard/boards.py:619: in peek_board
test_R_CI_1_the_capture_pad_files_nothing_into_it[*]      taskboard/inbox.py:1249: in dump_note
test_R_CI_1_every_view_over_the_boards_survives_it[*]     taskboard/app.py:847: in _load  (the app dies at start)
test_R_CI_1_enter_on_its_row_in_the_lens_keeps_the_lens[*] taskboard/app.py:6716: in action_details
14 failed in 4.38s
```

The final test file was also run against `git archive HEAD` copied to
`/tmp/cifix-inacc/base` (`taskboard.__file__` = `/tmp/cifix-inacc/base/taskboard/__init__.py`):
14 failed on 3.14.10, and 14 failed on 3.12.16.

**GREEN** (the fixed worktree): `14 passed in 5.01s` (3.14.10) and `14 passed in 5.27s`
(3.12.16).

**Per-site NC** (`/tmp/cifix-inacc/scripts/nc.sh`). One site is reverted at a time in a
scratch copy:

```
file_state lets the OSError through      12 failed   (all but peek_board's 2)
peek_board check back outside its try     8 failed
opening back to Path.exists               2 failed   the_start_never_opens_it
board_lanes back to Path.exists           4 failed   board_lanes…, every_view…
home _load back to Path.exists            2 failed   every_view…
switch_board: unreadable treated as ok    2 failed   every_view…
lens enter back to Path.exists            2 failed   enter_on_its_row_in_the_lens…
_stamp lets the OSError through           2 failed   a_move_to_it…
dump_note back to Path.exists             2 failed   the_capture_pad…
undo (dump) back to Path.exists           2 failed   the_capture_pad…
```

**Real OS control, no simulation** (`evidence/ci-sim/real_lock_probe.py`). The probe uses a
mode-000 folder:

```
HEAD   3.12.16  peek_board raises PermissionError
HEAD   3.14.10  peek_board -> empty board (read as missing)
fixed  3.12.16  peek_board -> file_unreadable
fixed  3.14.10  peek_board -> empty board (read as missing)
```

**Still open (backlog, unchanged):**

- Where `exists()` returns False instead of raising, the board is still labelled
  `file missing`. That happens on 3.14, and for the errors 3.12 ignores (WinError 21).
  This is E3-G4-10.
- Task image thumbnails probe `Path.is_file()` on image paths (`views.py:5412`, `:5531`).
  Those paths are not board paths, so they were not changed.
- On Windows, only the Windows CI can confirm the fix.

**Suites (Linux):** the new file, its neighbours (`test_boards_home`, `test_lens`,
`test_followup_notice`, `test_all_agenda`, `test_boards`, `test_boards_move`,
`test_lens_app`, `test_capture_view`, `test_capture_append`, `test_suggest`,
`test_added_list`) and the six law guards. `tests/test_agenda_all.py` does not exist;
`test_all_agenda.py` is its suite. This is not the whole suite.

```
Python 3.14.10: 583 passed in 504.94s (0:08:24)
Python 3.12.16: 583 passed in 517.62s (0:08:37)
```
