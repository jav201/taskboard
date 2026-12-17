# E5 review — incS1, the when strip on `d` and the week shift on `w`/`W` (batch 2026-12-17-batch-02)

Code + security lens, one pass, at the batch GREEN commit `6d12b1f` (worktree
`/home/javierg/github/taskboard-wt/s1-rev`, branch `e5-incS1-review`, clean). Read:
`git diff 3e5cfa0 HEAD -- taskboard/strip.py taskboard/app.py taskboard/keymap.py
taskboard/models.py`, the incS1 requirements, interfaces, rulings 00-e1/e2/e3,
`e3-corrections.md`, the E4 evidence (`e4-impl-handback.md`, `e4-test-handback.md`,
`e4-integration.md`, `e4-survivors.md`), `02-test-cases-S1.md`, and the three incS1 test
files plus `tests/when_strip_fixture.py`. No file under `taskboard/` or `tests/` was changed;
no git state was touched; every process importing `taskboard` ran with `HOME` (and XDG dirs)
in a fresh temp folder. The only file written in the repository is this review.

The main paths of the increment are present and mostly sound: one parser through
`dates.read_date_word`/`refusal_notice`, the pure echo and `WhenPlan`, the direct/clear
pre-mutation snapshot and `save_atomic` rollback, the single outcome seat, the FIXED 7
`apply_plan` write, the key seat change (`d`→strip, `delete`→delete, `w`/`W`), markup-inert
`Text` echo, focus trapping and the shared `clean_line` for pasted input. Two data-safety
defects remain (a save failure on the cascade path, and a malformed milestone board), plus
MINOR cleaning/echo/mark/requirement gaps below.

## Findings

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-S1-1 | impl | MAJOR | **A board-save failure on the cascade commit path is unhandled and leaves the task mutated in memory with an undo entry pushed, then raises out of the input submit handler.** `_commit_when` dispatches a cascade `WhenPlan` straight to `_apply_cascade`; `_apply_cascade` calls `self.board.save_atomic()` (more than one moved task) or `self.board.save()` (single task) with no `try/except`, after `apply_plan` and the undo push. On a read-only/locked board (`PermissionError`/`OSError`, Windows-first lens), `Input.Submitted` → `_on_when_submitted` → `_commit_when` → `_apply_cascade` raises; Textual surfaces the exception (Run B: `run_test` re-raised it), the in-memory task keeps the new date, the undo stack keeps the entry, the file is unchanged, no warning/outcome is shown, and the strip does not close cleanly. The direct/clear path got the E3-S1-14 rollback wrap; the cascade path (used by `d`+date and `w`/`W`) did not. | `taskboard/app.py:4480-4486` (`_commit_when` cascade), `:4660-4682` (`_apply_cascade` save at `:4677/:4679`), `:4534-4554` (`_week_shift`), `:4500-4517` (direct/clear rollback for contrast); Run B; E3-S1-14 addendum `incS1/e3-corrections.md:29`; `01-requirements.md:432-443` (LLR-5655.1) | Wrap the save in `_apply_cascade` (or at the strip/week callers) in `try/except (OSError, PermissionError)`: `restore(self.board, snap)`, pop the pushed cascade undo entry, `refresh_view()`, `notify("Could not save the board: …", severity="warning", markup=False)`; return a failure so the strip stays open (same contract as direct/clear). Add a cascade save-failure test (single-task and multi-task) and the Windows CI test; record parity in the new requirement/graph from E5-S1-6. |
| E5-S1-2 | impl | MAJOR | **A milestone whose only stored date is a start (due `None`) is mishandled by `w`/`W` and by due-word echoes: `w` reports success with `+0 wd` without moving anything, and a due word invents a due and moves the start by a different delta, corrupting the milestone one-date invariant.** `_week_shift` derives `sd` from start and `dd` from due; for start-only it passes `sd=7, dd=0`; `plan_move` forces `start_delta = due_delta` for a milestone, so the start delta becomes 0 and `_cascade_dates` only mirrors due→start when due exists. Run C shows after `w`: dates still `('2026-12-18', None)`, one undo entry pushed, status `▌M starts Dec 18 (+0 wd) …`. A due-word echo on the same task (`fri`) returns `ok=True` and commits `('2026-12-25', '2026-12-18')` — a due invented and start not equal due (Run C commit). `Board.load` accepts such a board (hand-edited/synced), and `apply_plan` then writes the broken pair. | `taskboard/app.py:4534-4554` (`_week_shift`), `taskboard/models.py:2125-2131` (`_cascade_dates`), `:2507-2519` (`plan_move` milestone `start_delta = due_delta`); LLR-5656.1 `01-requirements.md:480-491`; Run C | Treat a milestone's one date consistently in `plan_move`/`_cascade_dates` (e.g. when `t.milestone`, derive its single date from `d or s`, set both planned ends to that date plus the requested move, and do not use `date_base(None, today)` to invent the other end), or normalise/refuse a start-only milestone at load; make `_week_shift` move the one readable date without inventing a field. Add a start-only milestone test (`w`, `W`, `d fri` enter). |
| E5-S1-3 | impl | MINOR | **Typed text is not cleaned to the shared rule: `WhenStripInput._typed_insert` applies `_soft_clean` to each key chunk only, never `clean_line` to the value, so typed outer whitespace and repeated spaces stay in the input while the echo/commit read the cleaned text.** Typing `' start  fri'` leaves `inp.value == ' start  fri'` and `clean_line(inp.value) == 'start fri'`; the echo reads `start fri` (Run D). This contradicts Definitions *Strip text* ("The input displays the cleaned text", collapse whitespace runs, strip outer), HLR-5657 and LLR-5657.2 (typed text), and the proto graph's `WhenStripInput` ("inserting `clean_line(raw)`"). Pasted text goes through `clean_line`; typed text does not. | `taskboard/strip.py:346-364` (`_soft_clean`/`_typed_insert`), `:366-378` (`_insert_cleaned`); `01-requirements.md:70-75`, `:234-247` (HLR-5657), `:518-525` (LLR-5657.2); `incS1/graph-proto-S1.cw.md:94`; Run D | Route typed insertion through `clean_line` over the combined value (with cursor preservation) and cover a typed leading/double-space arm in the app test; keep the existing paste arms. |
| E5-S1-4 | impl | MINOR | **The echo push clause breaks due ties by `plan.moved` insertion order, not board order.** The requirement pins the order `(due is None, due, board order)`; the sort key in `echo_due` omits the board index, and `plan_move` inserts dependents in BFS traversal order. With board order `Lead, C (depends B), B (depends Lead)`, `C` and `B` sharing a due, the echo names `B first level, C second level` while board order is `C` then `B` (Run E). | `taskboard/strip.py:215-222` (sort key), `taskboard/models.py:2548-2565` (BFS `plan.moved` insertion); Definitions *Push clause* `01-requirements.md:112-115`; LLR-5654.2 `:391-398`; Run E | Add the board-order index as the final tie-breaker (`{t.id: i for i, t in enumerate(board.tasks)}`), and add a tie-order test. |
| E5-S1-5 | impl | MINOR | **The echo line does not clean control characters in board titles.** `echo_due` interpolates `task.title` raw into `Echo.text`; `models.strip_controls` deliberately keeps `\n` and `\t`, so a title containing a newline paints only the first line in the one-row echo (`due of X`; the date/change/tail disappear), and a tab expands to cells while `_cut` measures it (Run F). Markup is already inert (Run 1), but board text with line breaks is still not rendered as a one-row plain echo. | `taskboard/strip.py:138`, `:231-233` (`echo_due` title), `:527-537` (`_paint_echo`), `taskboard/models.py:530-541` (`strip_controls` keeps `\n`,`\t`); LLR-5654.6 `01-requirements.md:421-428`; Run F | Clean the echo's title/board strings for display (`strip_controls` plus tab/newline → one space, as `ribbon.format_outcome` does for the status line) before cutting/painting, or do it inside `echo_due` and pin the exact text; add a hostile-title (newline/tab) arm. |
| E5-S1-6 | design-gap | MINOR | **The E3-S1-14 addendum was implemented in code/tests but never applied to the requirements, graph, slice table or counts.** `01-requirements.md` has no `If` requirement/NC for a failed/read-only direct/clear board write, slice unit 13 still says only "save", the proto graph's `_commit_when` has no `save_atomic`/OSError rollback node or wording, and `02-test-cases-S1.md` adds rows `LLR-5655.2/4` and `LLR-5655.3/4` under example id `E3-S1-14` (not a key in `examples.json`, and those LLR thresholds are 2/2, not 4 arms) while §7 still counts only TC-6101..6137 with TC-6138/6139 as headroom. `trace_check` therefore cannot see the new path as requirement-backed. | `incS1/e3-corrections.md:24,29`; `01-requirements.md:444-463` (LLR-5655.2/.3), `:703-706` (counts), `:688` (slice unit 13); `incS1/graph-proto-S1.cw.md:203,214`; `02-test-cases-S1.md:87,91`; `tests/test_when_strip_app.py:490-566` | Add the new If requirement + NC + threshold (for both direct/clear and cascade failure, per E5-S1-1), update slice unit 13 and the proto graph (`save_atomic`, rollback, warning) and re-lint; update §7 counts and re-home TC-6138/6139 to the new requirement with a real examples key; add the Windows CI test named by the addendum. |
| E5-S1-7 | impl | MINOR | **The "no outcome" assertions of the strip tests still inspect only `app._notifications`, which no longer receives `_outcome` after incS3.** `TC-6104`, `TC-6109` (app arm), `TC-6123`, `TC-6129`, `TC-6130`, `TC-6131` (and `TC-6105`) assert `_notes(app) == []`; after the incS3 integration `_outcome` calls `say_outcome` → `StatusLine`, not `notify`. A regression that emitted a spurious status-line outcome on a refusal/no-selection/no-change path would pass these tests. The positive outcome tests were migrated to `_assert_outcome`, the negative ones were not. | `tests/test_when_strip_app.py:208-228` (TC-6104), `:262-285` (TC-6109), `:595-622` (TC-6123), `:719-748` (TC-6129), `:751-795` (TC-6130/6131), `:92-118` (`_notes`/`_assert_outcome`); `taskboard/app.py:3543-3550` (`say_outcome`); LLR-5652.2 `:309-317`, LLR-5653.4 `:351-357`, LLR-5655.5 `:470-476` | Add a `_assert_no_outcome` helper that checks the status line is blank/unchanged (and the notifications stay as now), use it in those arms, then re-mark the affected LLR rows (see below). |
| E5-S1-8 | impl | MINOR | **`02-test-cases-S1.md` marks every one of its 135 rows `full`; the HLR rows and several LLR rows are over-stated.** All 30 HLR rows (19 incS1 + 11 amended-canon rows) map to a single TC/layer/AT test that covers only one clause/alternative of its HLR (e.g. `HLR-5651/1` is raw `KEYMAP` only, not delete and not `w`/`W`; `HLR-5659/1` is typed `d`/`w`/`W` only, not `esc`/`enter`/`delete`/tabs; `HLR-5658/1` is the layer-0 test only, not the strip arm), so under the batch's "full only when one test drives the whole HLR" convention they are `partial`. Seven LLR rows are partial for the negative-outcome gap (E5-S1-7), and `LLR-5658.1/2` names example `fixed7.plan` although its app test loads `echo.start_on_empty` (Run 1 shows the test source; it never reads `fixed7`). The two `E3-S1-14` rows are spurious for LLR-5655.2/.3 (E5-S1-6). | `02-test-cases-S1.md:10-28` (19 incS1 HLR rows), `:132-142` (11 canon HLR rows), `:87,91`, `:121`; `tests/test_when_strip_app.py:625-653`; LLR-5652.2/5653.4/5655.5 thresholds (`01-requirements.md:309-317,351-357,470-476`) | Re-mark all 30 HLR rows `partial`, re-mark `LLR-5652.2/1-2`, `LLR-5653.4/2`, `LLR-5655.5/1-4` `partial` until E5-S1-7's assertions are added, remove/re-home the two `E3-S1-14` rows under the new requirement, and correct `LLR-5658.1/2`'s example id to `echo.start_on_empty.moved` (or have the test load `fixed7.plan`). |

## Runs (all with `HOME` in a fresh temp folder; no real clipboard/network)

Run 1 — the increment's tests, the markup census/sites, and the keymap (covers the safe
claims: markup-inert echo, direct/clear rollback TC-6138/6139, key rows, pasted cleaning):

```
$ HOME=$(mktemp -d) XDG_CONFIG_HOME=… XDG_DATA_HOME=… XDG_CACHE_HOME=… XDG_STATE_HOME=… \
  /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_when_strip.py tests/test_when_strip_app.py tests/test_week_shift_app.py \
  tests/test_markup_census.py tests/test_keymap.py tests/test_markup_sites.py
........................................................................ [ 83%]
..............                                                           [100%]
86 passed in 140.61s (0:02:20)
```

Run B — cascade save failure through `d` + `+3d` + Enter (single task `t-dueonly`; `Board.save`,
`Board.save_atomic` and `models.write_atomic` made to raise `PermissionError`, not a real Windows
read-only file):

```
exception: None  (the exception surfaced at run_test exit, traceback from Input.Submitted)
PermissionError: [Errno 13] Permission denied
  taskboard/strip.py:587 on_input_submitted
  taskboard/app.py:4443 _on_when_submitted
  taskboard/app.py:4486 _commit_when
  taskboard/app.py:4679 _apply_cascade -> self.board.save()
in-memory changed: {'t-dueonly': ((None, '2026-12-18'), (None, '2026-12-14'))}
undo_before: 0 undo_after: 1
file bytes same: True
strip mounted: 0
notifications: []
status line: 
```

Run C — malformed milestone (start only, due None), `w` then `d fri` enter:

```
== PROBE B: w on milestone with start only (due None) ==
after w: ('2026-12-18', None) undo: 1
status line: ▌M starts Dec 18 (+0 wd) · m change for this move · u undo
echo due fri: due of M: none → Dec 18 (+5 wd) · pushes nothing · ends no due → Dec 18 · ↵ sets it
echo ok True plan WhenPlan(kind='cascade', field='due', target_iso='2026-12-18', sd=0, dd=7, old_iso=None)
after commit: ('2026-12-25', '2026-12-18') milestone True undo 1
```

Run D — typed leading/double spaces (strip input vs cleaned):

```
input repr: ' start  fri'
clean_line(input): 'start fri'
echo rendered: start Dec 18 is after the due of Design system (Dec 10) · ↵ does nothing
```

Run E — echo push order with tied dues:

```
board order of linked tasks: ['C second level', 'B first level']
echo: due of Lead: Dec 10 → Dec 24 (+10 wd) · pushes B first level, C second level · ends Dec 12 → Dec 24 · ↵ sets it
moved order: ['Lead', 'B first level', 'C second level']
moved dues: {'Lead': ('None', '2026-12-24'), 'B first level': ('None', '2026-12-24'),
             'C second level': ('None', '2026-12-24')}
```

Run F — hostile board title in the echo line (newline/tab/BEL; BEL is removed at `Board.load`,
newline and tab are kept by `models.strip_controls`):

```
title 'X\\nY due' region Region(x=0, y=26, width=118, height=1)
  painted rows: ['due of X']
  render plain: 'due of X\\nY due: Dec 18 → Dec 14 (-4 wd) · pushes nothing · ends Dec 18 → Dec 14 · ↵ sets it'
title 'X\\tY due' painted rows: ['due of X        Y due: Dec 18 → Dec 14 (-4 wd) · pushes nothing · ends Dec 18 → Dec 14 · ↵ sets it']
```

## `full`/`partial` re-check

Read every row of `02-test-cases-S1.md` (135 rows: 30 HLR, 105 LLR) against the named test body
and the requirement threshold.

- **HLR rows (30/30 marked `full`): all should be `partial`.** The 19 incS1 HLR rows
  (`HLR-5651/1`…`HLR-5659/2`) and the 11 amended-canon HLR rows (`HLR-1103/1-3`,
  `HLR-5015/1-3`, `HLR-5122/1-2`, `HLR-604/1-3`) each name one TC/layer/AT test that drives only
  one clause/alternative of its HLR, not the whole HLR (examples: `HLR-5651/1` checks the raw
  `KEYMAP` delete row only, not the delete press or `w`/`W`; `HLR-5654/1` checks change-echo
  texts, not clear/empty/unchanged/width; `HLR-5658/1` checks the layer-0 `apply_plan` arm, not
  the strip arm; `HLR-5659/2` checks tab focus, not `esc`/`enter`/`delete`). This is the same
  convention used in the prior E5 reviews (full only where one test drives the whole HLR).
- **LLR rows (105/105 marked `full`): 7 should be `partial`, 2 are spurious, 1 has a wrong
  example id; the rest are `full`.** Partial: `LLR-5652.2/1-2` (TC-6104), `LLR-5653.4/2`
  (TC-6109 app), `LLR-5655.5/1-4` (TC-6123) — their "no outcome" arm only checks notifications
  after incS3 moved outcomes to the status line (E5-S1-7). Spurious: `LLR-5655.2/4` and
  `LLR-5655.3/4` (`E3-S1-14` example id and no matching requirement; E5-S1-6). Wrong example id:
  `LLR-5658.1/2` says `fixed7.plan`; its test (`tests/test_when_strip_app.py:625-653`) loads
  `echo.start_on_empty`. All other LLR rows' thresholds (N/N alternatives) were checked present
  in their named tests; notable checks that hold: LLR-5653.1's 10 words + no `none` spy,
  LLR-5654.5's four identity arms, LLR-5657.1-.5 layer+app arms, LLR-5658.1's fixed7 + vanished
  task, and LLR-5659.1-.5 Windows key/focus arms.
- **Net mark change:** 30 HLR rows `full → partial`, 7 LLR rows `full → partial`, 2 LLR rows
  removed/re-homed (39 marks wrong = 28.9 % of 135; 1 further metadata correction).

## Checks not run, and why

- **Real Windows Terminal / Windows CI key delivery (`d`, `w`, `W`, `esc`, `enter`, `Delete`),
  Windows IME/CRLF paste and a real Windows read-only board (`PermissionError`)** — this host is
  Linux and no Windows CI job is available here. The Textual 8.2.8 source evidence was read in
  `01-requirements.md` §8, and Run B fakes `PermissionError` by monkeypatch; the actual Windows
  CI job + owner's manual checklist remain outstanding (as R-E1-8 says).
- **The full pytest suite** — not re-run (the affected files, markup census/sites and keymap
  ran clean in Run 1: 86 passed); no claim is made about the rest of the 5k-test suite. No
  commit/checkout was made to measure RED-on-base; the committed RED transcripts were read.
- **`examples/compute_examples.py` re-run** — not run because it rewrites `examples.json`, and
  this review may write only this file. The examples were read and compared with the thresholds.
- **Real clipboard (`ctrl+v`) / real terminal paste** — the test suite uses injected
  `events.Paste` and `app._clipboard`; no clipboard was touched here.
- **Mouse, re-layout, and cross-increment incS2/incS3 behavior** — out of incS1's scope (the
  mouse is explicitly Not in); the status-line outcome assertions were inspected only as they
  affected incS1's negative-outcome tests (E5-S1-7).
- **`trace_check.py`** — not re-run; the E4 hand-back records its output, and the new
  E3-S1-14 requirement gap is reported from the file contents (E5-S1-6).

verdict: 0 BLOCKER, 2 MAJOR, 6 MINOR
