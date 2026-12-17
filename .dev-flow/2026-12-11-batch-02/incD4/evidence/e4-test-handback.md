Hand-back — E4 tester, incD4 (recent block + visual pass), base tree /home/javierg/github/taskboard-wt/d4-test.

WHAT I WROTE (git state untouched: no commits, no taskboard/ edit)
  tests/test_capture_recent.py        the 39 TCs, TC-5821..TC-5859 (52 test items with the parametrisation)
  tests/test_capture_recent_app.py    the 6 ATs, AT-5531..AT-5536 (real keys, app.run_test, board + store in tmp_path)
  .dev-flow/.../incD4/02-test-cases-D4.md   refined in place (ids kept): the layer split, the frozen clock, how the
                                      recent rows / header / hostile title are asserted, and the precise re-baseline list
Both files reach every private seam lazily (fx.need / importlib + getattr) so they collect on base and each test is
its own RED. No clipboard read or write anywhere; the pad is driven by fx.set_pad and real keys only.

RED TRANSCRIPT ON THIS BASE TREE (printed first, from the worktree root)

  $ /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
  taskboard.__file__ = /home/javierg/github/taskboard-wt/d4-test/taskboard/__init__.py

  $ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
        tests/test_capture_recent.py tests/test_capture_recent_app.py
  ... (50 FAILED lines from tests/test_capture_recent.py, 6 from tests/test_capture_recent_app.py) ...
  FAILED tests/test_capture_recent.py::test_TC_5859_the_three_states_sum_to_the_notes
  FAILED tests/test_capture_recent_app.py::test_AT_5531_the_recent_block_under_the_notes
  FAILED tests/test_capture_recent_app.py::test_AT_5532_the_block_hides_when_there_is_nothing
  FAILED tests/test_capture_recent_app.py::test_AT_5533_alt_r_opens_the_added_list_on_the_filing
  FAILED tests/test_capture_recent_app.py::test_AT_5534_the_pads_highlights - A...
  FAILED tests/test_capture_recent_app.py::test_AT_5535_the_rails_colours_and_the_loose_line
  FAILED tests/test_capture_recent_app.py::test_AT_5536_the_headers_counts_and_tones
  56 failed, 4 passed in 29.14s

WHY EACH IS RED — behaviour absent on base (the seam does not exist)
  TC-5832..TC-5836 (15 items)   `taskboard.app.age_label missing (not built yet)`
  TC-5846, TC-5849, TC-5850     `taskboard.app.pad_highlights missing (not built yet)`
  TC-5859                       `taskboard.app.head_counts missing (not built yet)`
  TC-5855, TC-5856, TC-5858 ×2  `capture_head() takes from 3 to 4 positional arguments but 6 were given`
  (recent_rows is never a test's first assert, so it reports through the rail instead.)

WHY EACH IS RED — base behaves differently (the shipped behaviour this increment supersedes)
  TC-5821 ×2, 5822, 5823[100], 5825, 5826, 5838[kept]   no block: the rail ends
        `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days` (R-E1-46 supersedes LLR-4405.13)
  TC-5824, 5827, 5828, 5829, 5830, 5831                 the `✓ dumped` line is the last line, no `recent` rows
  TC-5851 / AT-5535                                     a task destination's title is ink `#e6edf3`, not its project's blue
  TC-5852                                               the `why` words are mut `#8b98a5`, not dim
  TC-5853                                               a loose note shows `→ + new project` / `no project shares a word`
  TC-5855..5859 / AT-5536                               the head reads `CAPTURE  <n> notes · suggestions read every board`
  TC-5839, 5841, 5842 ×2 / AT-5533                      `alt+r` is bound nowhere: the stack stays ['Screen','CaptureView']
  TC-5840                                               the key row has no `alt+r recent`
  TC-5843, 5844, 5845, 5847, 5848 / AT-5534             the pad paints no `pad.*`: no bold, no bright, no soon, no underline

GREEN ON BASE BY DESIGN (the guard half of a case; listed, not a gap)
  TC-5823[99 cells]  no block in the narrow layout (shipped)
  TC-5837            no store, no block (trivially true on base; its NC is the heading over an empty store)
  TC-5838[8-day]     every stamp too old, no block (its kept half is the RED one)
  TC-5854            incD3's `⧗ …` line then the dim `then → …` (kept unchanged, E3-incD4-18)

TRACE CHECK (from the repository root)
  $ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
        --req .dev-flow/2026-12-11-batch-02/incD4/01-requirements.md --tests tests --ids 'HLR-553*' 'LLR-553*'
  trace_check: 47 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)

SHIPPED TESTS THAT STILL PASS HERE, AND THE ONES THE INCREMENT WILL RE-BASELINE
  tests/test_capture_view.py, test_capture_links*, test_capture_append*, test_capture_wait*: 287 passed on base —
  my files add tests and change nothing they import.
  The increment (not my files) supersedes these five and their tests must be re-baselined, never weakened:
   - test_TC_4409_the_head_row_counts_the_notes (test_capture_view.py:330-331) and
     test_AT_4401_type_divide_and_close_a_pad (:2060, :2068) — LLR-4401.9 → LLR-5538.1's four counts;
     the ` · <U> board not read` suffix stays (test_TC_4480, :816, still green).
   - test_TC_4410_the_key_row_names_every_pad_key (:356, the 80x24 literal key row) — LLR-5535.2 adds `alt+r recent`.
   - test_TC_4553_the_wide_rail_counts_the_kept_dumps (:1764-1775) — LLR-4405.13 → LLR-5531.4's recent block.
   - test_TC_5794_the_header_counts_waiting (test_capture_wait.py:409-421), AT-5521 (:203) and AT-5525 (:290) in
     test_capture_wait_app.py — E3-incD4-7; capture_head's signature is re-ordered to (notes, to_file, waiting,
     loose, unread, width).
  test_TC_4631_the_pad_colours_spans_live (:1996-2007) needs NO re-baselining (R-E1-47 keeps the pen's hue on a first line).

GAPS LEFT OPEN
  1. GREEN was not run on any real build: the recent block, the header and `alt+r` (30 TCs + 5 ATs' worth of asserts)
     are exercised only on this base tree; the implementer's GREEN is the first real proof of them.
  2. The pad layer (TC-5843..5850, AT-5534) WAS proven against a throwaway shim (`pad_highlights` + the four
     `pad.*` styles, all ten passing) — that shim is deleted and is not part of the hand-back's deliverable.
  3. TC-5827's hostile title reads `recent_rows([record], {}, now)` at layer 0: `projects` is passed empty because
     interfaces.md does not pin that mapping's shape; a build that expects a non-empty mapping still passes.
  4. TC-5849's 250 ms repaint is measured at 99x30 (narrow) so the measurement is the pad's 2 000-line highlight
     pass, not the wide layout's 1 000 rail-note rows (base: 0.08-0.11 s for the median of three keystrokes).
  5. TC-5854 (incD3's waiting drawing) is GREEN here by design and only re-asserts the drawing this increment keeps.
