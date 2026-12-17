All 26 previously failing test ids now pass. Hand-back below.

```
RUN TAIL (the required command, whole list)
........................................................................ [ 13%]
........................................................................ [ 27%]
........................................................................ [ 40%]
........................................................................ [ 54%]
........................................................................ [ 68%]
........................................................................ [ 81%]
......................................................s................. [ 95%]
.........................                                                [100%]
528 passed, 1 skipped in 402.68s (0:06:42)
```

```
test                                                        class  what changed
----------------------------------------------------------  -----  --------------------------------------------------------------
recent.py::TC_5828_an_unknown_project_shows_its_text          B    test built the store's records/newest-first; the store appends
                                                                   and the block reads it in reverse (R-E1-45, LLR-5532.1), so the
                                                                   two records (and the two appends) are now written oldest first
recent.py::TC_5842_...[archive]                                D    the fixture edited board.json but the Added list reads the *open*
                                                                   board from memory (board_lanes); the same archive now lands on
                                                                   app.board too
recent.py::TC_5842_...[delete]                                 D    same; the task is removed from app.board.tasks as well
recent.py::TC_5848_the_pen_colours_are_kept                    B    it compared the pad-only seam with the *painted* map; the pad's
                                                                   spans are now merged before the pen's, as PadArea does
                                                                   (LLR-5536.6, R-E3-9)
recent_app.py::AT_5531_the_recent_block_under_the_notes         B    same store-order defect: the append records are written older
                                                                   (2 h) first, newer (30 min) last
wait.py::TC_5794_the_header_counts_waiting                     A    head re-baselined to the four counts (LLR-5538.1, R-E1-18);
                                                                   the "no `waiting` when W = 0" check replaced by the full
                                                                   equality incl. `· 0 waiting ·` (incD3's rule superseded)
wait_app.py::AT_5521_..._rail_and_the_header                   A    head → `CAPTURE  2 notes · 1 to file · 1 waiting · 0 loose`
wait_app.py::AT_5525_...[wrong-type]                           A    head → `CAPTURE  1 note · 0 to file · 1 waiting · 0 loose`
wait_app.py::AT_5525_...[bad-date]                             A    same
wait_app.py::AT_5525_...[over-cap]                             A    same
append.py::TC_5741_only_open_tasks_are_offered                 A    loose note's row → `· loose — stays here`, nothing after it
                                                                   (R-E1-18, LLR-5537.3); equality kept plus `len(loose) == 2`
append.py::TC_5745_an_unreadable_board_is_left_out             A    `capture_head(1, unread, 120)` → `(1, 0, 0, 0, unread, 120)`
                                                                   (LLR-5538.1's signature order, E3-incD4-7)
append_app.py::AT_5515_the_project_destination_and_the_loose   A    loose note's rows[1] → `· loose — stays here`, rows[2] pinned
                                                                   to the spacer "" (no `why` line)
view.py::TC_4409_the_head_row_counts_the_notes[3 notes]        A    head → `CAPTURE  3 notes · 2 to file · 0 waiting · 1 loose`
                                                                   (LLR-5538.1 supersedes LLR-4401.9; N1,N2 → tasks, N3 loose)
view.py::TC_4409_the_head_row_counts_the_notes[1 note]         A    head → `CAPTURE  1 note · 1 to file · 0 waiting · 0 loose`
view.py::TC_4410_the_key_row_names_every_pad_key[size0=80]     A    the test's own CAPTURE_KEYS copy gained `alt+r recent`, and the
                                                                   80x24 literal became `alt+d alt+o alt+r alt+n alt+a alt+i
                                                                   alt+u ctrl+v ctrl+c esc`
view.py::TC_4410_the_key_row_names_every_pad_key[size1=118]    A    same table; at 118x30 the words after `alt+a review` no longer
                                                                   fit (the key row degrades by dropping words first); the full
                                                                   five pairs are pinned at 196x62 by TC-5840
view.py::TC_4475_the_rail_shows_each_note_its_option_and_why   A    RAIL_123's loose block (2 lines) → one `▌  · loose — stays here`
view.py::TC_4478_a_note_no_project_shares_a_word_with          A    `["   · loose — stays here", ""]` (no `→`, no reason row)
view.py::TC_4479_a_weak_note_names_its_weak_words              A    `→` + `weak:` lines replaced by `· loose — stays here`; the
                                                                   `or` line stays (LLR-5537.3 does not remove it)
view.py::TC_4484b_a_dump_rebuilds_the_suggestions              A    "no project shares a word" → "· loose — stays here"
view.py::TC_4485b_no_project_anywhere_offers_a_new_project     A    `["▌1 rotation plan", "▌  · loose — stays here"]`
view.py::TC_4553_the_wide_rail_counts_the_kept_dumps[2]        A    shipped `✓ dumped 2 · alt+u undo · kept 7 days` → no `✓ dumped`,
                                                                   rail ends `─*40`, `recent`, `✓ Kept 1 … · 1 day`,
                                                                   `✓ Kept 0 … · 1 day` (LLR-5531.4/5532.1, R-E1-46)
view.py::AT_4401_type_divide_and_close_a_pad[size0]            A    empty head → `CAPTURE  0 notes · 0 to file · 0 waiting · 0 loose`;
                                                                   after the divider → `CAPTURE  2 notes · 0 to file · 0 waiting
                                                                   · 2 loose` (R-E3-10)
view.py::AT_4401_type_divide_and_close_a_pad[size1]            A    same two
view.py::AT_4403_a_weak_note_goes_to_a_new_project_...         A    loose rows `["▌  · loose — stays here", "▌    or Pilot rollout ·
                                                                   Client A ▰▱▱"]`; after cycling back to `+ new project` the
                                                                   note is loose again, so the test asserts the loose row and
                                                                   no `→` row instead of `▌  → + new project`
```

No class (C) — no product defect found: every disagreement traced to a test's expectation or fixture, with the requirement backing the shipped product. `taskboard/` untouched, no git state changed, no probe file left behind (`tests/test_zz_probe.py` was temporary and is deleted).

```
git diff --stat
 tests/test_capture_append.py     | 14 +++---
 tests/test_capture_append_app.py |  6 ++-
 tests/test_capture_recent.py     | 21 +++++++--
 tests/test_capture_recent_app.py | 12 ++---
 tests/test_capture_view.py       | 96 ++++++++++++++++++++++++----------------
 tests/test_capture_wait.py       | 16 ++++---
 tests/test_capture_wait_app.py   |  7 ++-
 7 files changed, 109 insertions(+), 63 deletions(-)
```
