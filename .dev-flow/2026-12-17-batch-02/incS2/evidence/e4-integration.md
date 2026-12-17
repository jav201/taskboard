# E4 integration — incS2 (batch 2026-12-17-batch-02)

Worktree `s2-integ` (branch `e4-incS2-integ`), base `0b09a31`, package `taskboard`.
Every Python run used a throwaway `HOME`; no clipboard or network touched; no git state changed.

## First run of the touched set (before fixes)

Package `__file__` at the top of the transcript:

```
/home/javierg/github/taskboard-wt/s2-integ/taskboard/__init__.py
```

The single invocation of all 24 touched files hit the 600 s foreground timeout after 738 of
823 tests; the progress transcript showed 4 failures:

```
...........F............................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 26%]
........................................................................ [ 34%]
........................................................................ [ 43%]
........................................................................ [ 52%]
........................................................................ [ 61%]
...........................F......................FF.................... [ 69%]
........................................................................ [ 78%]
........................................................................ [ 87%]
..................
```

Mapping the progress positions to the collected node ids and re-running those files gave:

```
FAILED tests/test_quick_add.py::test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert
FAILED tests/test_emoji_picker.py::test_both_editors_say_the_key_exists
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]
```

## Failures: cause, side, requirement, fix

1. **`tests/test_quick_add.py::test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert`**
   - Cause: the test asserted the raw typed line `Call [red] the printer fri` is contained in the
     painted echo, and sliced spans at that full line. The required echo
     (Definitions *Echo texts (exact)*, `examples.json` `markup.case.echo`) is
     `new task Call [red] the printer · in Inbox · Backlog · due Dec 18`: the trailing date word
     `fri` is the due and is removed from the title, so the raw line never appears in the echo.
   - Side: **test**.
   - Requirement: LLR-5663.4 / HLR-5663 (`markup.case.echo` painted literally, no markup span).
   - Fix: `tests/test_quick_add.py:554-560` — check the literal title `markup.case.title`
     (`Call [red] the printer`) in the plain echo and test the span over that title; the full
     `painted == ex("markup", "case", "echo")` assertion at line 551 is unchanged.

2. **`tests/test_emoji_picker.py::test_both_editors_say_the_key_exists`**
   - Cause: a main-screen `a` → `TaskModal` site missed by the re-baseline: `a` now opens the add
     strip and `⇥` (`tab`) opens the prefilled `TaskModal` (the test pressed only `a` and then
     asserted `isinstance(app.screen, TaskModal)`).
   - Side: **test** (re-baseline required by `§ Tests this changes`: every main-screen `a` that
     asserts `TaskModal` becomes `a`, `tab`).
   - Requirement: HLR-5661 / LLR-5666.1 and `§ Tests this changes`.
   - Fix: `tests/test_emoji_picker.py:214-220` — for the `a`/`TaskModal` arm press `a`, pause,
     `tab`, pause before the screen assertion; the `p`/`ProjectModal` arm is unchanged.

3. **`tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0|size1]`**
   - Cause: **pre-existing on the base tree** (`0b09a31`). The `home` fixture freezes `date` in
     `taskboard.app`, `taskboard.modals` and `taskboard.views` but not `taskboard.models`, so
     `Board.auto_archive_done()` reads the real clock (2026-12-17) against the fixture's
     `phase_changed` (2026-10-18) and fires the `Archived old work` notification. With
     `notifications=True`, the toast rack overlays the right of `MarkForm` and clips the key line
     at `tests/test_marks_manager.py:491`.
   - Side: **test** (fixture date freeze; not incS2 code).
   - Requirement: canon HLR-2606 (outside incS2; the only incS2 re-baseline named in this file is
     `tests/test_marks_manager.py:415`).
   - Fix: **none applied** — the line is a shipped test outside the increment's acknowledged
     re-baseline and outside the incS2 slice; changing it would need a conductor ruling. It
     reproduces identically with the base tree as cwd:
     ```
     /home/javierg/github/taskboard/taskboard/__init__.py
     FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]
     FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]
     2 failed, 16 deselected in 1.26s
     EXIT:1
     ```

## Amended-canon CASE rows

Added to `.dev-flow/2026-12-17-batch-02/incS2/02-test-cases-S2.md` (lines 160-170) mapping each
of the 11 amended/touched canon ids trace_check reported to its verifying test:
`HLR-001/1`, `HLR-1103/1`, `HLR-2407/1`, `HLR-4301/1`, `HLR-5404/1`, `HLR-5506/1`,
`LLR-202.1/1`, `LLR-2503.2/1`, `LLR-2706.3/1`, `LLR-4301.2/1`, `LLR-4303.21/1`.

## RED on base (base tree as cwd, package `__file__` printed)

```
/home/javierg/github/taskboard/taskboard/__init__.py
...
42 failed, 3 passed in 14.46s
EXIT:1
```

and the re-baselined modal key test:

```
/home/javierg/github/taskboard/taskboard/__init__.py
FF                                                                       [100%]
FAILED ../taskboard-wt/s2-integ/tests/test_modal_keys.py::test_AT_2407_alt_s_saves_and_letters_type[size0]
FAILED ../taskboard-wt/s2-integ/tests/test_modal_keys.py::test_AT_2407_alt_s_saves_and_letters_type[size1]
2 failed, 33 deselected in 3.53s
EXIT:1
```

## Final GREEN run of the touched set (worktree as cwd)

Package `__file__` at the top of every chunk transcript:

```
/home/javierg/github/taskboard-wt/s2-integ/taskboard/__init__.py
```

Chunk A — `tests/test_quick_add.py`:

```
.............................................                            [100%]
45 passed in 137.37s (0:02:17)
EXIT:0
```

Chunk B — `test_added_list.py test_app.py test_capture_view.py test_date_echo.py
test_date_echo_app.py test_date_words_dialogs.py test_edit_window.py test_emoji_picker.py`:

```
........................................................................ [ 14%]
................................................................s....... [ 29%]
s....................................................................... [ 43%]
........................................................................ [ 58%]
........................................................................ [ 73%]
........................................................................ [ 87%]
.............................................................            [100%]
491 passed, 2 skipped in 346.03s (0:05:46)
EXIT:0
```

Chunk C — `test_marks_manager.py test_milestones.py test_modal_keys.py test_present_hide.py
test_task_created.py test_team_country.py test_team_country_app.py test_when_strip.py
test_when_strip_app.py test_markup_census.py test_markup_sites.py test_keymap.py
test_readme.py test_colour_budget_app.py test_hygiene.py`:

```
................FF...................................................... [ 25%]
........................................................................ [ 50%]
........................................................................ [ 75%]
.....................................................................    [100%]
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]
FAILED tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]
2 failed, 283 passed in 241.99s (0:04:01)
EXIT:1
```

Touched-set totals: **819 passed, 2 skipped, 2 failed** (the 2 failures are the pre-existing
`AT_2601` pair reproduced on base `0b09a31`; every incS2 test and every other touched/law-guard
test is green).

## trace_check output

Command (from repository root):

```
python /home/javierg/.claude/skills/dev-flow/trace_check.py \
  --req .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md \
  --base 0b09a31 --src taskboard
```

Output:

```
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md
trace_check: 1 US, 56 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the expected pre-E5 `EVID` line remains; no other gap line.

## Findings for the conductor

- **Pre-existing touched-set failure** `tests/test_marks_manager.py::test_AT_2601...` (both sizes):
  the `home` fixture does not patch `taskboard.models.date`, so `auto_archive_done` uses the real
  date and fires the `Archived old work` notification, whose toast rack overlays `MarkForm` and
  clips the key line. Reproduced on base `0b09a31`. Not fixed (shipped test outside the incS2
  re-baseline/ruling; fixture outside the slice).
- **Key-bar 118 `more`-layer snapshots** in `examples.json` (`m w W`) still disagree with the
  actual post-incS1 tree's `keymap.key_bar_plain` (`w W m`) for swimlanes and kanban.
  `taskboard/keymap.py` is unchanged per scope; TC-6175/AT-5669 assert exact primary layers and
  token-set equality on the more layer. R-E3-3's re-snapshot on the post-incS1 tree should be
  applied to `incS2/examples/examples.json` (as already noted in the impl hand-back).
- **LLR-2706.3 mapping**: the CASE row maps to the existing
  `test_AT_2706_the_directories_stay_fresh` (which exercises the edit open's directory re-read).
  The add-strip `⇥` open calls `_refresh_directories` in `taskboard/app.py:5592`; no dedicated
  added assertion pins the add-open re-read, so that remains a test-depth note.

## For the next workers

- `AT_2601` in `test_marks_manager.py` is a date-dependent pre-existing failure (models.date not frozen in its fixture); do not attribute it to the strip.
- Compare markup-inert echo literals against `markup.case.title`/`markup.case.echo`, never the raw line (the trailing date word is stripped into the due).
- Re-snapshot `incS2/examples/examples.json` `key_bar` 118 more layer on the real post-incS1 KEYMAP (`w W m`, not `m w W`).
