# Batch-end corrective pass — integ/batch5-batch6 (9d1e99e), 2026-12-17

Tree: `/home/javierg/github/taskboard-wt/integ56`, branch `integ/batch5-batch6`, HEAD `9d1e99e`.
Scope: the 8 NEW failures of `full-suite-integ56-first.txt` (11 failed / 5265 passed / 39 skipped).
The three pre-existing failures (TC-2409, the precommit hook test, AT-4656) were left alone.
Every pytest ran with a throwaway `HOME`; nothing was committed, staged or checked out.

**Verdict: all 8 are test-side re-baselines. No product code changed.** Each failure follows a
requirement that one of the two batches changed on purpose. No regression was found that the
batches did not intend.

## Where each failure comes from (executed, not inferred)

The 8 nodes ran on `git archive` exports of the merge base and both batch heads, under `/tmp/integfix/<rev>`.
These are throwaway copies outside every worktree.

```
=== 3e5cfa0 (merge base)
10 passed in 11.51s
=== 693a7e8 (batch 5 head)
FAILED tests/test_added_list.py::test_TC_4321_N_is_one_global_key_of_the_seat
FAILED tests/test_capture_view.py::test_TC_4415_the_other_n_keys_keep_their_meaning
2 failed, 8 passed in 11.18s
=== 7b39eb8 (batch 6 head)
FAILED tests/test_chainmap_app.py::test_AT_802_the_rule_switch_cycles_and_bumps_follow_it
FAILED tests/test_chainmap_app.py::test_AT_801c_a_resize_heals_the_selection_in_one_refresh
FAILED tests/test_help_keys.py::test_AT_1603_the_help_shows_the_global_keys_without_scrolling[80x24]
FAILED tests/test_milestone_row_at.py::test_AT_4601_the_row_at_rest[size1] - ...
FAILED tests/test_milestone_row_at.py::test_AT_4602_folding - AssertionError:...
FAILED tests/test_report_export_app.py::test_TC_3117_H_is_seated_once_on_the_bar
6 failed, 4 passed in 11.90s
```

So 2 failures come from batch 5 alone and 6 from batch 6 alone. None is caused by the merge itself.

## RED on this tree, before any edit (all 8 together)

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/integ56/taskboard/__init__.py
…/tests/test_added_list.py:881: AssertionError: assert ['o', 'i', 'p...'f', 'c', ...] == ['o', 'i', 'p...'f', 'c', ...]   (At index 11 diff: '%' != '#')
…/tests/test_capture_view.py:475: AssertionError: ('#', ['Screen', 'CaptureView'])
…/asyncio/base_events.py:720: RuntimeError: coroutine raised StopIteration        (AT-802: `_band(.., "Data Warehouse")` found no band)
…/tests/test_chainmap_app.py:345: AssertionError: {'tw1': 2, 'tw2': 2, 'tw4': 2, 'tw5': 2, ...}   (ta4 not drawn at 80x24)
…/tests/test_help_keys.py:170: AssertionError: ('L   Link', '…')
…/tests/test_milestone_row_at.py:108: AssertionError: ◆ GANTT …   (assert (4 == 4 and not [15]) — Docs & handover folded at 80x24)
…/tests/test_milestone_row_at.py:132: AssertionError:   +3 not shown
…/tests/test_report_export_app.py:272: AssertionError: assert 'H Report' in ' ? Map  ; More  q Quit  B Boards … a Add  e Edit  del Del  d Due  L Link  O Move board  ⇥  H  ↓  ↑ '
FAILED tests/test_added_list.py::test_TC_4321_N_is_one_global_key_of_the_seat
FAILED tests/test_capture_view.py::test_TC_4415_the_other_n_keys_keep_their_meaning
FAILED tests/test_chainmap_app.py::test_AT_802_the_rule_switch_cycles_and_bumps_follow_it
FAILED tests/test_chainmap_app.py::test_AT_801c_a_resize_heals_the_selection_in_one_refresh
FAILED tests/test_help_keys.py::test_AT_1603_the_help_shows_the_global_keys_without_scrolling[80x24]
FAILED tests/test_milestone_row_at.py::test_AT_4601_the_row_at_rest[size1] - ...
FAILED tests/test_milestone_row_at.py::test_AT_4602_folding - AssertionError:...
FAILED tests/test_report_export_app.py::test_TC_3117_H_is_seated_once_on_the_bar
8 failed, 2 passed in 10.81s
```

## GREEN on this tree, after the re-baselines (the same 8 nodes)

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/integ56/taskboard/__init__.py
PASSED tests/test_added_list.py::test_TC_4321_N_is_one_global_key_of_the_seat
PASSED tests/test_capture_view.py::test_TC_4415_the_other_n_keys_keep_their_meaning
PASSED tests/test_chainmap_app.py::test_AT_802_the_rule_switch_cycles_and_bumps_follow_it
PASSED tests/test_chainmap_app.py::test_AT_801c_a_resize_heals_the_selection_in_one_refresh
PASSED tests/test_help_keys.py::test_AT_1603_the_help_shows_the_global_keys_without_scrolling[118x30]
PASSED tests/test_help_keys.py::test_AT_1603_the_help_shows_the_global_keys_without_scrolling[80x24]
PASSED tests/test_milestone_row_at.py::test_AT_4601_the_row_at_rest[size0]
PASSED tests/test_milestone_row_at.py::test_AT_4601_the_row_at_rest[size1]
PASSED tests/test_milestone_row_at.py::test_AT_4602_folding
PASSED tests/test_report_export_app.py::test_TC_3117_H_is_seated_once_on_the_bar
10 passed in 12.94s
```

---

## 1. tests/test_added_list.py::test_TC_4321_N_is_one_global_key_of_the_seat

- **Cause:** the oracle list of `keymap.global_keys("gantt")` still had `#` at index 11. Batch 5
  moved `marks_manager` to `percent_sign` (shown `%`, `bar=False`, so it is global). It also made `#`
  the tag picker `tag_lens`, with `bar=True`. A key with `bar=True` is not global, so `%` now
  holds the place where `#` was.
- **Side:** test (the change was intended).
- **Requirement:** batch 5 incT3 **HLR-5627 / LLR-5627.1**. Canon `REQUIREMENTS.md:1504`, `:1539`.
- **Fix:** `tests/test_added_list.py:881-884`. In the expected list, `"#"` → `"%"`, with a comment
  naming LLR-5627.1. Every other entry and every other assertion is unchanged. The key order was
  checked against the merged `KEYMAP`:
  `['o','i','p','P','f','c','R','A','N','n','@','%','I','S']`.
- **Evidence:** RED `test_added_list.py:881 … At index 11 diff: '%' != '#'` → GREEN (above).

## 2. tests/test_capture_view.py::test_TC_4415_the_other_n_keys_keep_their_meaning

- **Cause:** the guard opened the marks manager with `#`. On this tree, `#` is `tag_lens`. That key
  lives only in the kanban and the gantt views, so in the start view it did nothing. The following
  `n` then opened the capture view instead of `MarkForm`.
- **Side:** test.
- **Requirement:** batch 5 incT3 **LLR-5627.2**: `%` opens the marks manager from the main screen or
  the home. Its re-baseline list (incT3 §8) did not name this test.
- **Fix:** `tests/test_capture_view.py:470-471`. The opener `("#", "MarkForm")` became
  `("%", "MarkForm")`. The assertions are unchanged: the form is `MarkForm` and no capture view is
  on the stack.
- **Evidence:** RED `test_capture_view.py:475: AssertionError: ('#', ['Screen', 'CaptureView'])` →
  GREEN (above).

## 3. tests/test_chainmap_app.py::test_AT_802_the_rule_switch_cycles_and_bumps_follow_it

- **Cause:** batch 6's status line keeps its own row. The statusbar grew from 2 rows to 3, so the
  board lost one row: at 118x32 the board has 29 rows, not 30. The chain map's fold law (canon
  LLR-1105.1) then drops the whole Data Warehouse band, and `_band(…, "Data Warehouse")` raised
  `StopIteration`. Executed probe, board height and band presence:
  ```
  integ56: (118, 31) board h 28 DW band: False | (118, 32) board h 29 DW band: False | (118, 33) board h 30 DW band: True
  base   : (118, 31) board h 29 DW band: False | (118, 32) board h 30 DW band: True
  ```
- **Side:** test. The lost row is intended: R-E1-7 says "the status line keeps a reserved row …
  costs one board row".
- **Requirement:** batch 6 incS3 **HLR-5671 / LLR-5671.3** (canon `REQUIREMENTS.md:1695`, `:1706`),
  together with ruling R-E1-7 (`00-e1-rulings.md`).
- **Fix:** `tests/test_chainmap_app.py:71`, new `_status_row(app)`. It returns the height of
  `#statusline`, measured on the running app. Lines `:190` and `:252` (both apps of the AT) call
  `resize_terminal(118, 32 + _status_row(app))` before `6`. The board gets its 30 rows back. The
  scene and every assertion are unchanged, and no height is typed.
- **Evidence:** RED (`StopIteration` at `_band`) → GREEN (above).

## 4. tests/test_chainmap_app.py::test_AT_801c_a_resize_heals_the_selection_in_one_refresh

- **Cause:** the same lost row. API's chain (ta4) needs 22 board rows. At 80x24 the board now has 21,
  so ta4 is not drawn before the heal resize. Probe output:
  ```
  integ56: (80, 24) ta4 drawn: False board h 21 | (80, 25) ta4 drawn: True board h 22
  base   : (80, 24) ta4 drawn: True  board h 22
  ```
- **Side:** test.
- **Requirement:** batch 6 incS3 **HLR-5671 / LLR-5671.3**, R-E1-7. The AT's subject, LLR-1105.1
  (the heal happens in one refresh), is unchanged.
- **Fix:** `tests/test_chainmap_app.py:350-351`. The test measures `status = _status_row(app)` and
  resizes to `(80, 24 + status)` before the scene is set up. The heal resize at `:358` becomes
  `(80, 18 + status)`. The heal arm is untouched: there is still no second `refresh_view` after the
  heal resize.
- **Evidence:** RED `test_chainmap_app.py:345: AssertionError: {'tw1': 2, …}` → GREEN (above).

## 5. tests/test_help_keys.py::test_AT_1603_the_help_shows_the_global_keys_without_scrolling[80x24]

- **Cause:** batch 6 added `del`, `w` and `W` to the gantt keys. `W   Week earlier` is 16 cells, the
  widest cell of the band. By canon LLR-1603.1 the column width is the widest cell + 2 = 18. At the
  80-column inner width of 70, that gives 3 columns instead of 4, so the band has 16 rows instead
  of 11. The scroll window at 80x24 is about 13 rows. After `end`, `L   Link` sits one row above
  the window. The help box geometry did not change (measured: `help-modal-box` is 76x21 on both trees).
  ```
  integ56: gantt keys 47 band rows @70: 16   widest: (16, 'W   Week earlier')
  base   : gantt keys 43 band rows @70: 11   widest: (14, 'X   Purge done')
  ```
- **Side:** test. Canon HLR-1603 (`REQUIREMENTS.md:200`) puts the band "inside the scrolled body".
  Only the global line is owed "without scrolling". The 2026-10-16 review (A-1) already noted that
  the band cannot be fully shown unscrolled at 80×24. The AT's own outcome wording is "the Keys band,
  *scrolled into view*, paints the gantt keys whole". Seeing every pair at once after `end` was a
  side effect of the old key count; no requirement asks for it.
- **Requirement:** batch 6 incS1 **LLR-5651.2** (the `w`/`W` rows, label `Week earlier`; canon
  `:1610`) and **LLR-5651.1** (`del`). Canon HLR-1603 and LLR-1603.1 still hold.
- **Fix:** `tests/test_help_keys.py:171-188`, docstring `:140-151`. After `end` and the same bounded
  paint wait, the test walks the body up one `up` at a time, bounded, until every hard-coded pair
  has painted whole. It now also asserts `R Present` and `S Standup` **in every frame of the walk**,
  where it used to check only after `end`. That is a stronger check of the global line being pinned.
  `GANTT_PAIRS` is unchanged. Executed check: at 118x30 every pair is painted at `end` and no key is
  pressed after it. At 80x24, one `up` paints `L   Link`, and R/S stay on screen:
  ```
  (118, 30) missing at end: []            ups: 0 all seen: True
  (80, 24)  missing at end: ['L   Link']  up 1 R/S on screen: True  ups: 1 all seen: True
  ```
- **Evidence:** RED `test_help_keys.py:170: AssertionError: ('L   Link', …)` → GREEN (both sizes, above).

## 6. tests/test_milestone_row_at.py::test_AT_4601_the_row_at_rest[size1] (80x24)

- **Cause:** the same lost row. MR-F's 4 groups need 22 board rows. At 80x24 the board now has 21,
  and the gantt fold law (canon LLR-101.3: a group unfolds only when its rows ≤ rows left) folds
  `Docs & handover`. The AT's "0 folded groups at 80x24" clause failed. A second, related problem
  was in the module's `Screen` helper. It read the board as `painted(app)[:H - 2]`, which assumed a
  2-row statusbar, so with 3 rows it also read in the ribbon clock row.
- **Side:** test.
- **Requirement:** batch 6 incS3 **HLR-5671 / LLR-5671.3**, R-E1-7.
- **Fix:**
  - `tests/test_milestone_row_at.py:57-59`. `Screen` now reads the rows above `#statusbar`, using
    its `region.y` measured on the app. This gives exactly the rows `H - 2` gave on the base tree.
  - `:100-111`, new `board_frame(app, pilot, size)`. It grows the terminal by the measured height of
    `#statusline`, then calls the fixture's own `app.refresh_view()`. The refresh is needed because a
    taller terminal alone does not repaint the board. That is the same on the base tree, checked by
    resizing 118x11→118x12 on `3e5cfa0`: board h stays 9.
  - `:122-124`. The 80x24 arm reads its scene on that grown frame. The 118x30 arm is unchanged
    because it still holds the scene. Every assertion is unchanged.
- **Evidence:** RED `test_milestone_row_at.py:108 … assert (4 == 4 and not [15])` → GREEN (above).
  The whole file passes (11/11).

## 7. tests/test_milestone_row_at.py::test_AT_4602_folding (118x12)

- **Cause:** the same lost row. The board has 9 rows at 118x12 instead of 10. At 9 rows the shipped
  gantt draws the same scene the base tree draws at 9 rows, ending in a `+3 not shown` tail. Base
  at 118x11 and integ56 at 118x12 paint identical rows. integ56 at 118x13 paints the scene base
  paints at 118x12, where every folded group is followed by a span row. The AT's oracle (the row
  after a folded group is a span row, blank, or the legend) failed on the `+3 not shown` row. The
  oracle was not widened to accept that row.
- **Side:** test.
- **Requirement:** batch 6 incS3 **HLR-5671 / LLR-5671.3**, R-E1-7. The fold law is canon
  LLR-101.3 and LLR-4601.5/.6, both unchanged.
- **Fix:** `tests/test_milestone_row_at.py:145`. The AT runs on `board_frame(app, pilot, (118, 12))`.
  The `Screen` fix (§6) is also needed here: without it the ribbon row would follow the last folded
  group (`Inbox`).
- **Evidence:** RED `test_milestone_row_at.py:132: AssertionError:   +3 not shown` → GREEN (above).

## 8. tests/test_report_export_app.py::test_TC_3117_H_is_seated_once_on_the_bar

- **Cause:** batch 6 changed the primary key-bar layer. `delete` is now shown as `del Del` (it was
  `d Del`) and `d Due` is a new key. Under the seat's fit law (words shed from the right before any
  key), `H Report` now first fits at bar width **216**, up from 207. The 210-cell wide arm, which
  was typed by hand, paints a bare `H`. Computed with `keymap.key_bar_plain(w, "swimlanes",
  "primary")`: base 207, batch 5 207, batch 6 216, integ56 216.
- **Side:** test.
- **Requirement:** batch 6 incS1 **LLR-5651.1 / LLR-5651.2** (`del` and `d` with `primary=True`;
  canon `:1609`, `:1610`). LLR-3107.1 as amended by Inc X rulings 7 and 16 (the fit law) is unchanged.
- **Fix:** `tests/test_report_export_app.py:271-287`, docstring `:246-250`. The wide arm is now
  **computed**: the bar's chrome is measured on the running app (`app.size.width -
  KeyBar.content_size.width`), and the first width is the first one at which
  `keymap.key_bar_plain(w, bar.view_mode, bar.bar_layer)` holds `H Report`. The test asserts
  `H Report` at that width. It also adds the boundary: one cell narrower has no `H Report`. So the
  computed width is pinned against the painted bar, and a wrong chrome measurement cannot pass.
  This is a stronger check than the old single typed arm.
- **Evidence:** RED `test_report_export_app.py:272 … del Del  d Due  L Link  O Move board  ⇥  H  ↓  ↑`
  → GREEN (above).

---

## Findings for the conductor (no requirement was changed)

- **F-1: AT-1603 at the smallest size (owner decision, label).** At 80×24 the gantt `?` Keys band
  now needs a scroll to show its top row, because `W   Week earlier` (16 cells) is the widest cell
  (3 columns instead of 4). A label of at most 14 cells, such as `Week−`/`Week+` in the style of
  the shipped `Phase−`/`Phase+`, would give 4 columns and 12 rows, and the band would fit the
  window again. This was checked with an in-memory probe that only patched `KEYMAP` and changed
  no file: `band rows @70 with short labels: 12`, and at `(80, 24)` nothing was missing at `end`
  (`ups: 0`). That label is pinned by LLR-5651.2, so this needs an owner ruling. It is not a
  defect.
- **F-2: the reserved row at the owner's 80×24 (as R-E1-7 already flagged "for the owner at the
  batch end").** The row is visible to users. On MR-F at 80×24 the gantt now folds one group
  (`Docs & handover`), and on the kg board the chain map no longer draws API Platform's chain at
  80×24 or Data Warehouse at 118×32. These are the intended effects of the reserved row, recorded
  here so the owner sees them at the batch end.
- **F-3: existing behaviour, not caused by either batch.** Growing the terminal by one row does not
  repaint the board. The board widget's height is its content height, so `BoardView.on_resize`
  does not fire, and a blank row stays under the board until the next `refresh_view`. The same
  happens on the merge base `3e5cfa0` (118x11→118x12: board h stays 9). It is out of scope for
  this pass; the tests' `board_frame` calls `refresh_view` the way the fixture already does.

## Final run: the 6 failing tests' files + the law guards

Command (throwaway `HOME`, from the worktree root):
`HOME=$(mktemp -d) .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_added_list.py
tests/test_capture_view.py tests/test_chainmap_app.py tests/test_help_keys.py
tests/test_milestone_row_at.py tests/test_report_export_app.py tests/test_markup_census.py
tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py
tests/test_hygiene.py`

```
taskboard.__file__ = /home/javierg/github/taskboard-wt/integ56/taskboard/__init__.py
334 passed, 2 skipped in 342.37s (0:05:42)
```

The 2 skips are not caused by this pass. They come from the environment and were identified with
`-rs`: `SKIPPED [2] tests/report_browser.py:28: could not import 'playwright.sync_api': No module
named 'playwright'`. These are the browser arms of `tests/test_report_export_app.py`, and
Playwright is not installed in this venv.
