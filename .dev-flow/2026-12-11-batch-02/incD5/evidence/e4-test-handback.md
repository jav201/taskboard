Hand-back — E4 tester, incD5 (typed-date echo), base worktree d5-test.

WHAT I WROTE

  tests/test_date_echo.py      24 TCs (TC-5861..TC-5884), one test per case, every arm through
                               Textual's pilot, echo read off the painted screen on the dialog's
                               key-line row (#task-keys / .modal-keys).
  tests/test_date_echo_app.py  4 black-box ATs (AT-5541..AT-5544), real keys on TaskboardApp,
                               board file in tmp_path, clipboard stubbed at
                               taskboard.modals.grab_clipboard_text.
  .dev-flow/2026-12-11-batch-02/incD5/02-test-cases-D5.md — refined, ids unchanged: the layer-0
                               claim is replaced (no test calls date_echo/echo_line or any new
                               name), row LLR-5541.4/4 now states the LLR-5541.6-consistent arm,
                               and the open gaps name the arm-4 conflict.

No shipped test is broken (nothing under taskboard/ was touched; full tests/ collection is clean,
4879 items; the neighbouring shipped files test_date_words_dialogs/test_holidays_app/
test_capture_view ran 168 passed).

RED TRANSCRIPT (base tree, cwd = this worktree)

  taskboard.__file__ = /home/javierg/github/taskboard-wt/d5-test/taskboard/__init__.py

  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q \
      -p no:cacheprovider tests/test_date_echo.py tests/test_date_echo_app.py

  typical first assertions:
    test_date_echo.py:231  the key line (row 39) does not hold 'start → Fri Dec 18':
                           ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel …'
    test_date_echo.py:231  the key line (row 35) does not hold 'start → Mon Jan 18 · off':
                           ' │ …  alt+s save   alt+t start   alt+d due   esc cancel …'
    test_date_echo.py:724  the project dialog's f-start: 'optional' != 'start'
    test_date_echo_app.py:202  AT-5543, empty f-start: the key line (row 35) does not hold
                           'start: fri · +3d · jan 11 · eom · YYYY-MM-DD'

  FAILED test_TC_5861_the_echo_is_the_key_line, TC_5862, TC_5863, TC_5864, TC_5879, TC_5880,
         TC_5865, TC_5866, TC_5867, TC_5868, TC_5881, TC_5882, TC_5883, TC_5869, TC_5870,
         TC_5871, TC_5872, TC_5873, TC_5874, TC_5875, TC_5884, TC_5877
  FAILED test_AT_5541_the_echo_while_typing, test_AT_5542_the_calendar_is_the_dialogs,
         test_AT_5543_the_examples_and_the_save_untouched,
         test_AT_5544_a_hostile_paste_into_a_date_field
  26 failed, 2 passed in 22.62s

TRACE CHECK

  /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
      --req .dev-flow/2026-12-11-batch-02/incD5/01-requirements.md --tests tests \
      --ids 'HLR-554*' 'LLR-554*'
  trace_check: 30 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)

RED CAUSES

  Behaviour absent on base (no echo anywhere; the key lines never move):
    HLR-5541 — TC-5861, 5862, 5863, 5864, 5879, 5880, AT-5541
    HLR-5542 — TC-5865, 5866, 5867, 5868, 5881, 5882, 5883, AT-5542
    HLR-5543 — TC-5869, 5870, 5871, 5872 (also AT-5541/AT-5544)
    HLR-5544 — TC-5873, AT-5541
    HLR-5545 — TC-5874, 5875 (examples line absent on both key lines)
    HLR-5546 — TC-5877 (RED on its last arm only: the line must still read start → not a date)
  Base behaves differently (the feature exists with the shipped value):
    HLR-5545 — TC-5884 RED at the project dialog's placeholder 'optional' (task dialog already
               'start'/'due'); its two task arms pass on base.
  Pass on base by design (incB2 regression pins, full but not RED-on-base):
    HLR-5546 — TC-5876 (no write), TC-5878 (resolved ISO stored). They go RED only if the echo is
               wired into the save.
  All 26 RED tests fail on their own first painted/placeholder assertion — no error, no skip.

GAPS LEFT OPEN

1. LLR-5541.4 arm 4 contradicts LLR-5541.6/AT-5541: as written it wants `due → Fri Dec 18` while
   `#f-name` has focus, but R-E1-48/R-E3-11 and AT-5541's `#f-title` arm bring the keys back on any
   blur. TC-5864 follows LLR-5541.6 (keys back under #f-name, echo back on refocus); needs a
   conductor ruling — one-line change either way.
2. GREEN was not run on the increment: this worktree is the base, the implementation lives elsewhere.
   RED above is the base evidence; a scratch copy in the session cache with the 15 slice units
   written from graph-proto-D5.cw.md makes all 28 pass (28/28), which is a satisfiability check of
   the tests, not evidence about the increment's code.
3. HLR-5541's "echo builder at layer 0 (modals.date_echo)" validation is not exercised by a direct
   call: every case is product-level (painted key line, field values, placeholders, bytes, saved
   dates). The builder runs behind every painted echo, but the fixed DAY3/MON3 table and its
   locale-independence are not isolated by a test of their own.
4. The default board (no settings["calendar"]) toasts the incB4 landing notice at start; the toast
   overlay covers the tail of the 44-cell examples line at 140x40. Both test files call
   app.clear_notifications() after mount, as tests/test_links.py does; no product change asked.
