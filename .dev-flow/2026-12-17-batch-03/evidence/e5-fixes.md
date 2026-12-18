# E5 fixes — batch 2026-12-17-batch-03 (batch 7: project stages and the entry log)

Fixer: Claude (Opus 5.5), one pass. Worktree `taskboard-wt/b7-fix`, branch `e5-batch07-fix`,
HEAD `774e125` (all four increments integrated; rulings `00-e5-rulings.md` R-E5-1..R-E5-9).
The four `e5-review.md` files are not in this tree; they were read from their commits
(`031421d` G1, `06a9d67` G2, `ec3249c` G3, `21ed360` G4) with `git show`, nothing checked out.

Every python run had `HOME=$(mktemp -d)` and `PYTHONDONTWRITEBYTECODE=1`. No git command that
changes state was run; no clipboard, no `~/.taskboard`, no other worktree touched. The whole
suite was not run (the owner's rule).

**How RED is shown.** Each test was written first and run on this tree before its fix (pastes
marked *pre-fix tree*). After all fixes, the FINAL text of every new or re-baselined test was
run once more against an untouched copy of HEAD's `taskboard/` (`git archive HEAD taskboard`
→ `/tmp/e5fix/head`, pytest started from there so `taskboard` imports from the copy; marked
*HEAD copy*). Result of that run: **19 failed, 4 passed** — the 4 passes are the two R-E5-1
re-baselines and the R-E5-8 amended-threshold test (both rulings are requirement amendments:
nothing in the product changes, so their tests are GREEN on HEAD by design) and one control
row of R-E5-5 (see there).

Source files changed: `modals.py` (G1), `entries.py`, `strip.py`, `app.py` (G2), `views.py`,
`app.py` (G3), `app.py` (G4) — at most 3 per increment.

---

## R-E5-1 — E5-G1-1: TC-6338 and AT-5709 re-baselined (requirement amendment)

- **Tests:** `tests/test_stage_save_app.py::test_tc_6338_every_view_renders_the_same_with_and_without_stages`
  and `::test_at_5709_no_other_surface_changed`, both through the new helper `_gantt_by_rule`
  (`tests/test_stage_save_app.py:411`): kanban, agenda and presentation still equal with and
  without stages (unchanged assertions); the gantt of the staged board equals
  `views.stage_gantt` on `views._stage_scope` and begins `◆ GANTT · STAGES`; the bare board's
  gantt equals the shipped `views.render_gantt` (plain and spans) and has no stage head; the
  two differ. Nothing that still holds was dropped: the only removed comparison is
  "staged gantt == bare gantt", which incG3's LLR-5721.4 makes false by design.
- **RED (pre-fix tree, the old assertions):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  E           AssertionError: gantt
  E           assert ('◆ GANTT · S...6edf3'), ...]) == ('◆ GANTT    ...34154'), ...])
  tests/test_stage_save_app.py:674: AssertionError
  FAILED tests/test_stage_save_app.py::test_tc_6338_every_view_renders_the_same_with_and_without_stages
  FAILED tests/test_stage_save_app.py::test_at_5709_no_other_surface_changed - ...
  2 failed, 13 deselected in 0.58s
  ```
- **Fix:** none in the product (test re-baseline only).
- **GREEN:**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  ..                                                                       [100%]
  2 passed, 13 deselected in 2.08s
  ```
- **Requirement change (incG1):** HLR-5709 statement and NC, LLR-5709.1 statement, threshold
  (118×30 and 100×30, 4/4) and NC, AT-5709 text amended; `02-test-cases-G1.md` rows
  LLR-5709.1/2 and HLR-5709/1 annotated.

## R-E5-2 — E5-G1-2: an empty stage list disables the fields (new LLR-5708.5)

- **Test:** `tests/test_stage_editor_app.py::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint`
  (`:678`). On `p`: the four stage fields disabled, the name placeholder `alt+n adds a stage`,
  a focus call and `tab` never rest on them, `Obra` typed in `#f-name` lands there; `alt+n`
  enables them with `stage name` and `Diseño` is saved as the stage; on the three-stage
  project `alt+x` ×3 from inside `#f-stage-name` disables them again, the focus goes to
  `#f-stages` (not to `#f-name`, whose selected text the next key would replace — found while
  writing the test: Textual moves the focus of a disabled widget to `#f-name`), `abc` changes
  nothing, `alt+n` re-enables.
- **Re-baseline flagged:** `_assert_editor` (TC-6319, AT-5708) asserted the `p` form's name
  placeholder `stage name`; with an empty list it is now the ruled hint. The helper asserts the
  hint when the list is empty and `stage name` otherwise — an exact value either way.
- **RED (pre-fix tree):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  >           assert _stage_fields_state(screen) == [True] * 4
  E           assert [False, False, False, False] == [True, True, True, True]
  tests/test_stage_editor_app.py:697: AssertionError
  FAILED tests/test_stage_editor_app.py::test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint
  1 failed, 21 deselected in 1.10s
  ```
  HEAD copy, final text: `FAILED …test_tc_6514_…` and `FAILED …test_tc_6319_…` (the hint).
- **Fix:** `taskboard/modals.py:1622-1623` (`STAGE_NAME_PLACEHOLDER`, `STAGE_EMPTY_HINT`),
  `:1630` (`_STAGE_FIELD_IDS`), `:1743` (the name input's placeholder constant),
  `:1800-1804` (focus to `#f-stages` when the last stage goes from inside a field),
  `:1812-1817` (`disabled` and the placeholder follow "is there a draft") in
  `ProjectModal._show_stage`.
- **GREEN:** `tests/test_stage_editor_app.py tests/test_stage_save_app.py` → `37 passed in 107.10s`.
- **Requirement change (incG1):** new **LLR-5708.5** (State, threshold 6/6, NC → TC-6514);
  HLR-5708 statement; LLR-5704.1 (the hint replaces the name placeholder while empty) and
  LLR-5704.2 (empty → disabled) amended; counts 54 LLR / 54 TC; case rows LLR-5708.5/1-6 and
  the LLR-5704.1/1 note.

## R-E5-3 — E5-G2-1: an entry never replaces a stored log

- **Tests:** `tests/test_entries.py::test_tc_6378_an_over_cap_log_refuses_the_line_too`
  (`:712`, layer 0); `tests/test_entries_app.py::test_tc_6378_an_over_cap_log_refuses_and_keeps_every_item`
  (`:992`, pilot: 1,001 items → `commit_hostile.over_max_echo`, Enter leaves bytes, the 1,001
  items and the undo stack, strip open); `::test_tc_6374_undo_restores_the_exact_stored_value[empty_list|not_a_list]`
  (`:1021`: stored `[]` stays `[]`, stored `7` comes back after `u`, bytes equal).
- **Superseded case flagged:** `TC-6377[over_max]` asserted the replacement this ruling
  removes. That parameter is gone from TC-6377 and its examples key `commit_hostile.over_max`
  with it; the 1,001-item input is now asserted REFUSED (the reverse expectation) by the two
  TC-6378 over-cap tests, layer 0 and pilot.
- **RED (pre-fix tree):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  E       {'ok': True} != {'ok': False}
  E       {'text': 'note «Algo» · in Integración (Portal Acme) · Thu Dec 17'} != {'text': "This project's log is full — it keeps at most 1000 entries."}
  E           AssertionError: assert '<absent>' == []
  /home/javierg/github/taskboard-wt/b7-fix/tests/test_entries_app.py:1039: AssertionError: assert '<absent>' == 7
  FAILED tests/test_entries.py::test_tc_6378_an_over_cap_log_refuses_the_line_too
  FAILED tests/test_entries_app.py::test_tc_6378_an_over_cap_log_refuses_and_keeps_every_item
  FAILED tests/test_entries_app.py::test_tc_6374_undo_restores_the_exact_stored_value[empty_list]
  FAILED tests/test_entries_app.py::test_tc_6374_undo_restores_the_exact_stored_value[not_a_list]
  4 failed, 107 deselected in 2.62s
  ```
- **Fix:** `taskboard/strip.py:362-366` (`_log_full`: `>=` the cap — the echo, and so the
  commit, refuses an over-cap list); `taskboard/app.py:6590-6600` (`_commit_entry`: a list is
  only appended to; a non-list is replaced and kept in the undo record as `prior`, with `had`
  for the key), `:6617` (the record pushed), `:5456-5464` (undo: a replaced non-list comes
  back, a stored `[]` stays, a key the commit created goes), `:5` (`import copy`). The
  existing TC-6374 bytes test caught a first-draft bug (an absent key restored as `null`),
  fixed by keeping `prior` only when the key existed.
- **GREEN:** `tests/test_entries.py tests/test_entries_app.py` → `121 passed in 57.65s`.
- **Examples:** the incG2 generator mirror (`examples/compute_examples.py`) now refuses at or
  over the cap and drops `over_max`; it adds `commit_hostile.over_max_echo` (the cap message,
  `ok` false). Re-run from the repository root; `git diff` of `examples.json` shows only
  `over_max` → `over_max_echo` for this ruling (the generator was first re-run unchanged:
  no diff, so it is deterministic).
- **Requirement change (incG2):** LLR-5717.6 (non-list only, kept for undo; 2/2), LLR-5717.7
  ("or more"; 5/5, second NC), LLR-5719.3 (exact restore; 11/11, NC extended) amended;
  slice row 15 and counts note; case rows LLR-5717.6/2 removed-and-renumbered, LLR-5717.7/4-5,
  LLR-5719.3/9-10 added.

## R-E5-4 — kind words are exact

- **Test:** `tests/test_entries.py::test_tc_6354_only_the_exact_kind_words_are_kinds` (`:312`):
  `roadblock:`, `note:`, `task:`, `resolved:` read their kinds; `Re:`, `No:`, `Ta:`, `block:`,
  `bloq:`, `res:` are notes keeping the word; on open roadblock `e4` `Re: llamada con el
  proveedor` echoes `echo.re_on_roadblock` (a follow-up); on `s3` `No: hay acuerdo` echoes
  `echo.no_on_stage`. The existing `test_tc_6354_the_kind_word` keeps its 9 rows; its
  `resolve:` row now reads its regenerated example (a note, `Resolve: …`) — the ruling drops
  `resolve` from the kind words.
- **RED (pre-fix tree):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  /home/javierg/github/taskboard-wt/b7-fix/tests/test_entries.py:294: AssertionError: ('roadblock: api caída @maria', 'kind', 'note', 'roadblock')
  FAILED tests/test_entries.py::test_tc_6354_the_kind_word - AssertionError: ('...
  FAILED tests/test_entries.py::test_tc_6354_only_the_exact_kind_words_are_kinds
  2 failed, 63 deselected in 0.55s
  ```
  The kind read itself, HEAD copy vs this tree:
  ```
  taskboard.__file__ = /tmp/e5fix/head/taskboard/__init__.py
  {'Re': 'resolved', 'No': 'note', 'Ta': 'task', 'resolve': 'resolved', 'roadblock': None, 'block': 'roadblock', 'res': 'resolved'}
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  {'Re': None, 'No': None, 'Ta': None, 'resolve': None, 'roadblock': 'roadblock', 'block': None, 'res': None}
  ```
- **Fix:** `taskboard/entries.py:36-44` (`KIND_WORDS`: `b`/`bloqueo`/`roadblock`,
  `n`/`nota`/`note`, `t`/`tarea`/`task`, `r`/`resuelto`/`resolved`), `:225` (`h in words`, an
  exact folded match, no prefix).
- **GREEN:** in the `121 passed` run above (it ran after both G2 fixes).
- **Examples:** the generator's `KIND_WORDS`/`kind_of` mirror the rule; ten `parse` rows and
  two echo rows added; the `resolve:` row changes from `resolved` to a note.
- **Requirement change (incG2):** HLR-5714 statement and LLR-5714.1 statement, threshold
  (21/21) and NC amended; case rows LLR-5714.1/6 annotated, LLR-5714.1/11-13 added.

## R-E5-5 — E5-G3-1: an extreme stored date never crashes the stage gantt

- **Test:** `tests/test_stage_gantt_keys.py::test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises`
  (`:597`), 8 cases: `0001-01-01` and `9999-12-31` in stage s3's start, end, closed day and in
  an entry's `at`; each on the one-project and the whole-board scope at 118×30, `3` must draw
  the stage head and the `Integración` row.
- **RED (pre-fix tree):** 8 failed; 7 of them `OverflowError` at the margins:
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
        3 /home/javierg/github/taskboard-wt/b7-fix/taskboard/views.py:4329: OverflowError: date value out of range
        4 /home/javierg/github/taskboard-wt/b7-fix/taskboard/views.py:4330: OverflowError: date value out of range
  8 failed, 20 deselected in 25.70s
  ```
  The 8th, `[end-0001-01-01]`, failed only on a wrong head assertion of the first draft
  (`startswith`; the head carries the board chip first), corrected to `in`. On the HEAD copy
  the final text gives **7 RED, `[end-0001-01-01]` GREEN**: the loader drops an end before its
  start (LLR-5702), so that row never reaches the axis — it stays as a control. A low end is
  exercised through `[start-0001-01-01]`.
- **Fix:** `taskboard/views.py:4054-4057` (`STAGE_AXIS_ROOM`, 8 days), `:4333-4334`
  (`_stage_axis` clamps every day to `date.min`/`date.max` less that room before its margins).
- **GREEN:** `8 passed, 20 deselected in 8.28s`.
- **Not done here (named for `05-batch-end.md`):** the shipped gantt's twin (a task date
  `9999-12-31` in `gantt_axis`, P5 of the review) goes to the backlog, as ruled. A UX note:
  with `0001-01-01` in a one-project scope the window starts in year 1, so the field shows
  nothing useful (it no longer crashes); a bounded window (TODAY ± N) is a possible owner ask.
- **Requirement change (incG3):** LLR-5729.4 statement (edge-of-range clause), threshold
  (12/12) and NC amended; case rows LLR-5729.4/5-12 added.

## R-E5-6 — E5-G3-2: a selection made outside the row walk (new LLR-5729.10)

- **Tests** (`tests/test_stage_gantt_keys.py`): `::test_TC_6494_LLR_5729_10_lens_enter_selects_the_task_on_its_board`
  (`:818`), `::test_TC_6494_LLR_5729_10_agenda_and_list_enter_select_a_drawn_task` (`:835`;
  `t-sso` is made due this Friday so the all-boards agenda lists it — the fixture's agenda is
  otherwise empty), `::test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task` (`:875`;
  with the 80×24 control: a task the gantt does not draw is still reported, once).
- **RED (pre-fix tree):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  tests/test_stage_gantt_keys.py:832: in test_TC_6494_LLR_5729_10_lens_enter_selects_the_task_on_its_board
  E   assert None == ('task', 't-mesa')
  tests/test_stage_gantt_keys.py:868: in test_TC_6494_LLR_5729_10_agenda_and_list_enter_select_a_drawn_task
  E   assert ('stage', 'p-portal', 's1') == ('task', 't-sso')
  tests/test_stage_gantt_keys.py:891: in test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task
  E   assert ('stage', 'p-portal', 's2') == ('task', 't-pagos')
  3 failed, 28 deselected in 6.66s
  ```
- **Fix:** `taskboard/app.py:4935-4938` (`jump_to` sets `stage_sel = ("task", id)` before
  `refresh_view`; `open_on_board` — the lens `↵`, the agenda `A` and the list `N` `↵` — goes
  through it), `:5635` (undo's reselect sets the same). A row the gantt does not draw is
  healed by the paint and still reported.
- **GREEN:** `3 passed, 28 deselected in 8.92s`.
- **Requirement change (incG3):** new **LLR-5729.10** (Event, 6/6, NC → TC-6494); HLR-5729
  statement; counts; case rows LLR-5729.10/1-5 (two `partial`: `jump_to` called directly).

## R-E5-7 — E5-G4-1: a registry path that is not a regular file (new LLR-5733.6)

- **Test:** `tests/test_followup_notice.py::test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened`
  (`:282`): a FIFO (in a daemon thread, released by the test after 2 s if it blocks), a folder
  and `/dev/null` each read `notice.readonly.locked_state` and are never opened (a
  `Path.read_text` spy); a regular board still reads, an absent path is `file missing`.
- **RED (pre-fix tree):**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  tests/test_followup_notice.py:317: in test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened
  E   AssertionError: the read opened the FIFO and blocked
  FAILED tests/test_followup_notice.py::test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened
  1 failed, 21 deselected in 2.48s
  ```
- **Fix:** `taskboard/app.py:1017-1027` (`read_board_quiet`: `stat` first — not
  `S_ISREG` → `file unreadable`, `FileNotFoundError` → `file missing`, any other `OSError` →
  `file unreadable`, so the mode-000 rule holds), `:8` (`import stat`).
- **GREEN:** `tests/test_followup_notice.py` → `22 passed in 5.01s` (TC-6465, the mode-000
  folder, included).
- **Not done here:** the shipped `peek_board` twin (home, agenda, lens) → backlog, named for
  `05-batch-end.md`.
- **Requirement change (incG4):** new **LLR-5733.6** (Unwanted, 5/5, NC → TC-6466); HLR-5733
  statement; counts 37 LLR / 46 TC; case rows LLR-5733.6/1-3.

## R-E5-8 — E5-G4-2: LLR-5733.1's threshold over-claimed (requirement amendment)

- **Test:** `tests/test_followup_notice.py::test_TC_6427_AT_5733_through_the_home_the_notice_read_writes_nothing`
  (`:501`): a registry start through the home with a 1,000-deep board; after `↵` no file
  changes against the moment the home was up; the only file the whole start added is the
  home's `peek_board` backup beside that board (suffix from
  `notice.readonly.shipped_peek_board`).
- **RED:** none is possible — the ruling changes the text, not the product; the test pins the
  amended threshold and is GREEN on this tree and on the HEAD copy. To show it can fail, a
  mutant notice read that calls `Board.load` on every path (run from `/tmp`, no file in the
  tree) is killed:
  ```
  /home/javierg/github/taskboard-wt/b7-fix/tests/test_followup_notice.py:525: AssertionError: assert {'boards/com/...9651156), ...} == {'boards/com/...9651156), ...}
  FAILED ../../../../../tmp/e5fix/probe/test_mut_r8.py::test_mutant_load_on_notice
  1 failed in 0.92s
  ```
- **Fix:** none in the product.
- **GREEN:**
  ```
  taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
  1 passed, 22 deselected in 0.83s
  ```
- **Requirement change (incG4):** LLR-5733.1 statement note (R-E3-4 backlog), threshold (the
  notice's read; `--open` for "no `.corrupt`"; the home start's only write; 4/4) and NC
  amended; AT-5733 amended; case rows LLR-5733.1/3 annotated, LLR-5733.1/4 added, HLR-5733/1.

---

## Final run — the touched set and the law guards

The 21 files (every `tests/test_stage*.py`, `tests/test_entries*.py`, `test_people_email.py`,
`test_followup_notice.py`, `test_present_entries_*.py`, `test_lens_app.py`, `test_agenda.py`, and the
law guards `test_markup_census.py test_markup_sites.py test_keymap.py test_readme.py
test_colour_budget_app.py test_hygiene.py`), one run, `-rfEs` (no failure, error or skip reported):

```
$ cd taskboard-wt/b7-fix && HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 \
    /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider -rfEs \
    tests/test_agenda.py \
    tests/test_colour_budget_app.py \
    tests/test_entries_app.py \
    tests/test_entries.py \
    tests/test_followup_notice.py \
    tests/test_hygiene.py \
    tests/test_keymap.py \
    tests/test_lens_app.py \
    tests/test_markup_census.py \
    tests/test_markup_sites.py \
    tests/test_people_email.py \
    tests/test_present_entries_deck.py \
    tests/test_present_entries_keys.py \
    tests/test_present_entries_views.py \
    tests/test_readme.py \
    tests/test_stage_editor_app.py \
    tests/test_stage_gantt_frame.py \
    tests/test_stage_gantt_keys.py \
    tests/test_stage_gantt_lower.py \
    tests/test_stage_save_app.py \
    tests/test_stages_model.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/b7-fix/taskboard/__init__.py
........................................................................ [ 14%]
........................................................................ [ 29%]
........................................................................ [ 44%]
........................................................................ [ 59%]
........................................................................ [ 73%]
........................................................................ [ 88%]
.......................................................                  [100%]
487 passed in 666.73s (0:11:06)
```

The HEAD-copy run of the final new/changed tests (see the top): `19 failed, 4 passed in 40.28s`.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req ".dev-flow/2026-12-17-batch-03/inc*/01-requirements.md" --base 5f49908 --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 4 US, 249 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
exit=1
```

The four gaps are EVID only: `04-validation.md` is written at the batch end. US, CASE, TEST
and SLICE report nothing; 249 active requirements = 246 + LLR-5708.5 + LLR-5729.10 + LLR-5733.6.

## Left for the conductor (not in this pass)

- `05-batch-end.md` does not exist yet: its items from this pass are the shipped gantt's
  task-date twin of R-E5-5, the `peek_board` FIFO twin of R-E5-7, R-E3-4 (named in R-E5-8),
  and R-E5-9's MINORs.
- The Code-Wire graphs were not updated: `incG2/graph-proto-G2.cw.md:251` still names
  `commit_hostile.over_max`, and the graphs of incG1/incG3/incG4 do not carry LLR-5708.5,
  LLR-5729.10 and LLR-5733.6. A re-lint is owed.
- R-E5-2's hint is a literal from the ruling (`alt+n adds a stage`), not an `examples.json`
  key: the incG1 examples were not regenerated.
- Windows Terminal was not exercised (Linux host); the FIFO part of TC-6466 runs only where
  `os.mkfifo` exists.
