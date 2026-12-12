Done. Files written: `tests/test_capture_links.py` (TC-5701..TC-5732), `tests/test_capture_links_app.py` (AT-5501..AT-5505); `.dev-flow/.../incD1/02-test-cases-D1.md` refined (ids kept, two files named); shipped `test_TC_4531` re-baselined as E3-incD1-4 names it. No git state changed, nothing under `taskboard/` touched.

RED transcript (base tree, cwd = this worktree)

  taskboard.__file__:
  /home/javierg/github/taskboard-wt/d1-test/taskboard/__init__.py
  pytest:
  ..FF......FF......sFFsFFFFF.FFFFFFF..                                    [100%]
  ...
  FAILED tests/test_capture_links.py::test_TC_5703_wayland_paste_tries_wl_paste_first
  FAILED tests/test_capture_links.py::test_TC_5704_x11_paste_runs_xclip_then_xsel
  FAILED tests/test_capture_links.py::test_TC_5711_wayland_copy_tries_wl_copy_first
  FAILED tests/test_capture_links.py::test_TC_5712_a_missing_writer_falls_through
  FAILED tests/test_capture_links.py::test_TC_5720_brackets_and_over_2000_are_not_links
  FAILED tests/test_capture_links.py::test_TC_5721_a_repeated_url_counts_once
  FAILED tests/test_capture_links.py::test_TC_5722_the_rail_shows_the_link_count
  FAILED tests/test_capture_links.py::test_TC_5723_a_note_without_a_url_shows_no_count
  FAILED tests/test_capture_links.py::test_TC_5724_above_99_reads_99_plus
  FAILED tests/test_capture_links.py::test_TC_5725_filing_writes_the_urls_into_the_links
  FAILED tests/test_capture_links.py::test_TC_5726_at_most_fifty_links_per_note
  FAILED tests/test_capture_links.py::test_TC_5728_a_url_only_line_leaves_the_notes
  FAILED tests/test_capture_links.py::test_TC_5729_a_url_in_a_sentence_stays
  FAILED tests/test_capture_links.py::test_TC_5730_the_lines_past_the_fiftieth_stay
  FAILED tests/test_capture_links.py::test_TC_5731_a_url_first_line_stays_the_title
  FAILED tests/test_capture_links_app.py::test_AT_5501_paste_a_url_and_the_rail_counts_it
  FAILED tests/test_capture_links_app.py::test_AT_5502_filing_writes_the_links_and_the_notes
  FAILED tests/test_capture_links_app.py::test_AT_5503_copy_through_wayland_and_its_fall_through
  18 failed, 17 passed, 2 skipped in 20.97s

Full transcript: /home/javierg/.hermes/cache/scratch/incD1-red-transcript.txt

RED because the behaviour does not exist on base (new seam/field missing)
- TC-5719 SKIP — `inbox.note_urls` does not exist (import error proves nothing).
- TC-5732 SKIP — `inbox.url_spans` does not exist.
- TC-5720, TC-5721 FAIL — `inbox.note_urls` missing when the URL rule is asked for its first value.
- TC-5722, TC-5723, TC-5724 FAIL — `app.RailNote` has no `links` field, so no `↗` row can be built.
- TC-5731 FAIL — `NoteTask` on base has no `urls` field (`getattr(...) -> None`).

RED because the base behaves differently (shipped code, changed by the rulings)
- TC-5703 FAIL — base runs `pbpaste`/`xclip`/`xsel`, never `wl-paste`; the empty-success arm returns None.
- TC-5704 FAIL — the argv log starts with `pbpaste` instead of `readers_x11`.
- TC-5711, TC-5712 FAIL — base hardens `xclip` in one `try`, has no `wl-copy`, and a missing `xclip` never reaches `xsel`.
- TC-5725, TC-5726 FAIL — the filing writes `urls == []` (and the saved record too).
- TC-5728, TC-5729, TC-5730 FAIL — the notes keep every URL-only line.
- AT-5501 FAIL — the pasted URL never lands (base reader order) and the rail row carries no `↗`.
- AT-5502 FAIL — filing writes no links; notes keep the URL-only lines.
- AT-5503 FAIL — base copies via `xclip`, and a missing `xclip` refuses instead of reaching `xsel`.

Base-PASS pins (17): TC-5701, 5702, 5705, 5706, 5707, 5708, 5709, 5710, 5713, 5714, 5715, 5716, 5717, 5718, 5727, AT-5504, AT-5505. The shipped `test_capture_view.py` run on base: 155 tests, only `test_TC_4531` fails (the intended re-baseline); 154 pass.

trace_check (pasted)

  $ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-11-batch-02/incD1/01-requirements.md --tests tests --ids 'HLR-550*' 'LLR-550*'
  trace_check: 39 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)

Gaps left open (one line each)
- GREEN was not run: this worktree is the base tree; the slice lands elsewhere.
- TC-5719 and TC-5732 are SKIP, not RED, on base (their seams do not exist); they need the worktree to prove GREEN.
- The real Win32 clipboard is never exercised here — the Win32 arms fake `_win_clipboard_text`/`_win_clipboard_set`; the owner's manual Windows checklist remains the batch-end proof (R-E1-2).
- No `app.run_test` runs under a faked `win32` (per the E1 test design), so TC-5709's "Copied 11 characters." arm drives the key with the app-module writer standing in; the Win32 seam itself is proved at layer 0.
- `test_TC_4531` (tests/test_capture_view.py:1516) is re-baselined to `urls == ["https://example.com/spec"]`; it is RED on base by design and needs GREEN when the slice lands.
- AT-5501 compares the painted row with the cursor mark set aside (`removeprefix("▌")`), because the pad's only note always holds the cursor while the example rows are cursor-less.
- The `frozen` fixture patches `models.date`, `views.date` and `app.date`; `inbox.py` imports only `datetime`, so there is no date seam there (incD1's examples carry no date).
