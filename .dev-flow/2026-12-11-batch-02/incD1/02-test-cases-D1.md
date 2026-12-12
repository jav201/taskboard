# Test cases — incD1, images and URLs (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5501 · HLR-5501..5507 · LLR-5501.1–5507.4 · AT-5501..5505).
Tests: `tests/test_capture_links.py` (TC-5701..TC-5732 — the platform's clipboard readers and
writers, the image, the URL rule, the rail and the filing; layer 0 over `taskboard.models`,
`taskboard.inbox` and `taskboard.app.rail_rows`, plus the keys `ctrl+v`, `ctrl+c`, `alt+i` and
`alt+d` through Textual's pilot) and `tests/test_capture_links_app.py` (the five black-box ATs,
real keys on `TaskboardApp`).

Every expected URL list, count, notes text, rail row and notice is read from
`incD1/examples/examples.json` (produced by `examples/compute_examples.py`); none is retyped and
none is hand-counted. TODAY is the requirements' frozen Friday 2026-12-11 (a key of
`examples.json`); incD1 uses no date.

**Windows first (R-E1-2).** Every platform branch has its own TC that fakes the platform
(`monkeypatch.setattr(sys, "platform", …)`), the environment (`WAYLAND_DISPLAY`), the process
(`subprocess.run`, recording each argv) or the Win32 seam (`models._win_clipboard_text`,
`_win_clipboard_set`); no test reads or writes the operator's real clipboard, and the Win32 TCs are
layer 0 only — no `app.run_test` runs with `sys.platform` faked to `win32`, so Textual's own
platform branches are never disturbed. The owner's manual Windows checklist (paste text, a URL, an
image) is the conductor's, on the batch's review page.

Layer split: `grab_clipboard_text`, `stash_clipboard_text`, `grab_clipboard_image`,
`attach_images`, `url_spans`, `note_urls`, `note_task`, `rail_rows` and `dump_note` are layer 0; the keys
(`ctrl+v`, `ctrl+c`, `alt+i`, `alt+d`, `alt+n`, `alt+u`), the rail as painted and the board file are
driven through the pilot. The seams are reached LAZILY inside each test body
(`importlib.import_module` + `getattr`), so every file collects on the base tree.

**What is RED on the base, and what is a pin.** The base already has the paste, copy and image
functions, so the increment's RED cases are the ones the rulings change: TC-5703, TC-5704 (the
Wayland-first read order, and the empty `wl-paste` answer that must fall through — R-E1-24), TC-5711
(the Wayland-first write order), TC-5712 (a missing `xclip` that never reached `xsel` —
`models.py:679-687`, the ruling's cited defect), TC-5720 and TC-5721 (their rail rows carry no
count on the base), TC-5722..TC-5724 (a rail with no link count, and the `↗ 1 link` of R-E1-21),
TC-5725, TC-5726 (a filed task with `urls` empty), TC-5728..TC-5730 (a URL-only line kept in the
notes, one URL or several) and TC-5731 (a URL-only first line whose URL never reaches `urls`).
TC-5701, TC-5702, TC-5705..TC-5710, TC-5713..TC-5718 and TC-5727 PASS on the base: they
pin the behaviour R-E1-2 and R-E1-5 say must stay byte for byte (the Win32 pair, `pbpaste`/`pbcopy`,
the cleaning and the 100,000 cap, the shipped refusals, and the undo of a filing). Each of them
still carries an *NC* in `01-requirements.md` that turns it RED, so none is a test that cannot
fail. TC-5719 SKIPs on the base: `inbox.note_urls` and `NoteTask.urls` do not exist there, and an
import error proves nothing. TC-5732 SKIPs the same way (`inbox.url_spans` does not exist).

**The ATs on the base.** AT-5501, AT-5502 and AT-5503 are the three RED acceptance tests: the base
rail has no `↗`, the base filing writes no `urls` and keeps every URL-only line, and the base copy
never reaches `xsel` after a missing `xclip`. AT-5504 and AT-5505 base-PASS: they pin the shipped
image refusals and the shipped paste refusal/cleaning, which this increment leaves byte for byte
(their RED is the *NC*, not the base).

**Re-baselined shipped tests.** `test_TC_4531` (`tests/test_capture_view.py:1513-1526`) is
re-baselined by E3-incD1-4: its `t.urls == []` and `rec.get("urls") == []` become
`["https://example.com/spec"]`, the URL its note carries inside a sentence (LLR-5506.1 writes it;
its rail expectation is unchanged because that note is a layer-0 dump, not a rail row).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5501/1 | AT-5501 | test_AT_5501_paste_a_url_and_the_rail_counts_it | partial |
| HLR-5501/2 | AT-5505 | test_AT_5505_the_paste_refusal_and_its_cleaning | partial |
| HLR-5502/1 | AT-5503 | test_AT_5503_copy_through_wayland_and_its_fall_through | partial |
| HLR-5503/1 | AT-5504 | test_AT_5504_the_image_paste_on_each_answer | partial |
| HLR-5504/1 | AT-5501 | test_AT_5501_paste_a_url_and_the_rail_counts_it | partial |
| HLR-5504/2 | AT-5502 | test_AT_5502_filing_writes_the_links_and_the_notes | partial |
| HLR-5505/1 | AT-5501 | test_AT_5501_paste_a_url_and_the_rail_counts_it | partial |
| HLR-5506/1 | AT-5502 | test_AT_5502_filing_writes_the_links_and_the_notes | partial |
| HLR-5507/1 | AT-5502 | test_AT_5502_filing_writes_the_links_and_the_notes | partial |

`full` only where one AT drives the whole HLR. Every row above is `partial`: each AT drives one
platform or one answer of its HLR (AT-5501 the Wayland reader; AT-5503 Wayland plus xsel, not
Win32/macOS/the refusal; AT-5504 the image and `None`, not the file list; AT-5505 the refusal and
the cap, not the readers' order), and the rest of each HLR lives at layer 0 or in another AT
(§ "What is RED on the base"; the layer-0 split below).

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5501.1/1 | — | test_TC_5701_windows_paste_reads_win32_with_no_process | full |
| LLR-5501.1/2 | — | test_TC_5701_windows_paste_reads_win32_with_no_process | full |
| LLR-5501.2/1 | readers_macos | test_TC_5702_macos_paste_runs_pbpaste | full |
| LLR-5501.3/1 | readers_wayland | test_TC_5703_wayland_paste_tries_wl_paste_first | full |
| LLR-5501.3/2 | readers_wayland | test_TC_5703_wayland_paste_tries_wl_paste_first | full |
| LLR-5501.3/3 | readers_wayland | test_TC_5703_wayland_paste_tries_wl_paste_first | full |
| LLR-5501.3/4 | readers_wayland | test_TC_5703_wayland_paste_tries_wl_paste_first | full |
| LLR-5501.4/1 | readers_x11 | test_TC_5704_x11_paste_runs_xclip_then_xsel | full |
| LLR-5501.4/2 | readers_x11 | test_TC_5704_x11_paste_runs_xclip_then_xsel | full |
| LLR-5501.4/3 | readers_x11 | test_TC_5704_x11_paste_runs_xclip_then_xsel | full |
| LLR-5501.5/1 | — | test_TC_5705_a_missing_or_slow_reader_falls_through | full |
| LLR-5501.5/2 | — | test_TC_5705_a_missing_or_slow_reader_falls_through | full |
| LLR-5501.6/1 | paste_refusal | test_TC_5706_no_reader_is_the_no_text_refusal | full |
| LLR-5501.6/2 | paste_refusal | test_TC_5706_no_reader_is_the_no_text_refusal | full |
| LLR-5501.7/1 | — | test_TC_5707_paste_is_control_stripped_and_capped | full |
| LLR-5501.7/2 | paste_cap_chars | test_TC_5707_paste_is_control_stripped_and_capped | full |
| LLR-5501.8/1 | — | test_TC_5708_a_bracketed_paste_lands_in_the_pad | full |
| LLR-5502.1/1 | copy_notice | test_TC_5709_windows_copy_writes_win32_with_no_process | full |
| LLR-5502.1/2 | copy_notice | test_TC_5709_windows_copy_writes_win32_with_no_process | full |
| LLR-5502.1/3 | — | test_TC_5709_windows_copy_writes_win32_with_no_process | full |
| LLR-5502.2/1 | writers_macos | test_TC_5710_macos_copy_runs_pbcopy_only | full |
| LLR-5502.2/2 | copy_refusal | test_TC_5710_macos_copy_runs_pbcopy_only | full |
| LLR-5502.3/1 | writers_wayland | test_TC_5711_wayland_copy_tries_wl_copy_first | full |
| LLR-5502.3/2 | writers_wayland | test_TC_5711_wayland_copy_tries_wl_copy_first | full |
| LLR-5502.3/3 | writers_wayland | test_TC_5711_wayland_copy_tries_wl_copy_first | full |
| LLR-5502.4/1 | writers_x11 | test_TC_5712_a_missing_writer_falls_through | full |
| LLR-5502.4/2 | — | test_TC_5712_a_missing_writer_falls_through | full |
| LLR-5502.5/1 | copy_refusal | test_TC_5713_no_writer_is_the_could_not_write_notice | full |
| LLR-5503.1/1 | image_line | test_TC_5714_the_image_answer_comes_from_pillow_on_every_platform | full |
| LLR-5503.1/2 | image_line | test_TC_5714_the_image_answer_comes_from_pillow_on_every_platform | full |
| LLR-5503.1/3 | image_line | test_TC_5714_the_image_answer_comes_from_pillow_on_every_platform | full |
| LLR-5503.2/1 | image_line | test_TC_5715_an_image_lands_after_the_notes_last_line | full |
| LLR-5503.2/2 | — | test_TC_5715_an_image_lands_after_the_notes_last_line | full |
| LLR-5503.3/1 | — | test_TC_5716_copied_files_are_copied_not_moved | full |
| LLR-5503.3/2 | — | test_TC_5716_copied_files_are_copied_not_moved | full |
| LLR-5503.3/3 | — | test_TC_5716_copied_files_are_copied_not_moved | full |
| LLR-5503.4/1 | image_notice | test_TC_5717_no_image_is_the_shipped_refusal | full |
| LLR-5503.4/2 | image_notice | test_TC_5717_no_image_is_the_shipped_refusal | full |
| LLR-5503.5/1 | image_files_notice | test_TC_5718_a_list_without_an_image_file_is_refused | full |
| LLR-5503.5/2 | image_files_notice | test_TC_5718_a_list_without_an_image_file_is_refused | full |
| LLR-5504.1/1 | s1_urls | test_TC_5719_a_notes_urls_are_its_whole_tokens_in_order | full |
| LLR-5504.1/2 | s1_urls | test_TC_5719_a_notes_urls_are_its_whole_tokens_in_order | full |
| LLR-5504.1/3 | s6_urls | test_TC_5719_a_notes_urls_are_its_whole_tokens_in_order | full |
| LLR-5504.2/1 | bracket_is_link | test_TC_5720_brackets_and_over_2000_are_not_links | full |
| LLR-5504.2/2 | s5_is_link | test_TC_5720_brackets_and_over_2000_are_not_links | full |
| LLR-5504.2/3 | s5_over_is_link | test_TC_5720_brackets_and_over_2000_are_not_links | full |
| LLR-5504.2/4 | s5_over_rail | test_TC_5720_brackets_and_over_2000_are_not_links | full |
| LLR-5504.3/1 | s2_urls | test_TC_5721_a_repeated_url_counts_once | full |
| LLR-5504.3/2 | s2_rail | test_TC_5721_a_repeated_url_counts_once | full |
| LLR-5504.4/1 | s1_line2_spans | test_TC_5732_a_line_gives_its_url_spans | full |
| LLR-5504.4/2 | s9_line2_spans | test_TC_5732_a_line_gives_its_url_spans | full |
| LLR-5504.4/3 | s5_over_line2_spans | test_TC_5732_a_line_gives_its_url_spans | full |
| LLR-5505.1/1 | s1_rail | test_TC_5722_the_rail_shows_the_link_count | full |
| LLR-5505.1/2 | s1_rail_cur | test_TC_5722_the_rail_shows_the_link_count | full |
| LLR-5505.1/3 | s1_rail_images | test_TC_5722_the_rail_shows_the_link_count | full |
| LLR-5505.1/4 | one_url_rail | test_TC_5722_the_rail_shows_the_link_count | full |
| LLR-5505.2/1 | s7_rail | test_TC_5723_a_note_without_a_url_shows_no_count | full |
| LLR-5505.3/1 | s4_rail | test_TC_5724_above_99_reads_99_plus | full |
| LLR-5505.3/2 | s99_rail | test_TC_5724_above_99_reads_99_plus | full |
| LLR-5505.5/1 | two URLs and three images | test_TC_5734_a_long_title_keeps_its_counts_whole | full |
| LLR-5505.5/2 | one URL | test_TC_5734_a_long_title_keeps_its_counts_whole | full |
| LLR-5505.5/3 | no count | test_TC_5734_a_long_title_keeps_its_counts_whole | full |
| LLR-5506.1/1 | s1_urls | test_TC_5725_filing_writes_the_urls_into_the_links | full |
| LLR-5506.1/2 | s1_title | test_TC_5725_filing_writes_the_urls_into_the_links | full |
| LLR-5506.1/3 | s2_urls | test_TC_5725_filing_writes_the_urls_into_the_links | full |
| LLR-5506.1/4 | — | test_TC_5725_filing_writes_the_urls_into_the_links | full |
| LLR-5506.1/5 | — | test_TC_5725_filing_writes_the_urls_into_the_links | full |
| LLR-5506.2/1 | s3_urls_filed | test_TC_5726_at_most_fifty_links_per_note | full |
| LLR-5506.3/1 | s1_note | test_TC_5727_undo_still_undoes_a_note_with_links | full |
| LLR-5506.3/2 | — | test_TC_5727_undo_still_undoes_a_note_with_links | full |
| LLR-5506.3/3 | — | test_TC_5727_undo_still_undoes_a_note_with_links | full |
| LLR-5506.3/4 | s1_urls | test_TC_5727_undo_still_undoes_a_note_with_links | full |
| LLR-5507.1/1 | s1_notes | test_TC_5728_a_url_only_line_leaves_the_notes | full |
| LLR-5507.1/2 | s2_notes | test_TC_5728_a_url_only_line_leaves_the_notes | full |
| LLR-5507.1/3 | s9_notes | test_TC_5728_a_url_only_line_leaves_the_notes | full |
| LLR-5507.2/1 | s1_notes | test_TC_5729_a_url_in_a_sentence_stays | full |
| LLR-5507.2/2 | s2_notes | test_TC_5729_a_url_in_a_sentence_stays | full |
| LLR-5507.3/1 | s3_notes | test_TC_5730_the_lines_past_the_fiftieth_stay | full |
| LLR-5507.3/2 | s3_notes | test_TC_5730_the_lines_past_the_fiftieth_stay | full |
| LLR-5507.3/3 | s10_notes | test_TC_5730_the_lines_past_the_fiftieth_stay | full |
| LLR-5507.4/1 | s8_title | test_TC_5731_a_url_first_line_stays_the_title | full |
| LLR-5507.4/2 | s8_urls | test_TC_5731_a_url_first_line_stays_the_title | full |
| LLR-5507.4/3 | s8_notes | test_TC_5731_a_url_first_line_stays_the_title | full |
| LLR-5507.4/4 | s8_rail | test_TC_5731_a_url_first_line_stays_the_title | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5501/1 | one_url_rail, at1_rail, at1_note | test_AT_5501_paste_a_url_and_the_rail_counts_it | full |
| AT-5502/1 | s1_urls, s1_notes, s2_urls, s2_notes | test_AT_5502_filing_writes_the_links_and_the_notes | full |
| AT-5503/1 | copy_notice | test_AT_5503_copy_through_wayland_and_its_fall_through | full |
| AT-5504/1 | image_line, image_notice | test_AT_5504_the_image_paste_on_each_answer | full |
| AT-5505/1 | paste_refusal, paste_cap_chars | test_AT_5505_the_paste_refusal_and_its_cleaning | full |

## Notes on how the tests reach the behaviour

- **The platform, the environment, the process.** `models` imports `sys` and `subprocess` inside the
  clipboard functions, so `monkeypatch.setattr(sys, "platform", "linux")` and
  `monkeypatch.setattr(subprocess, "run", fake)` are read at call time; the environment is faked
  with `monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")` / `monkeypatch.delenv(..., raising=False)`.
  The fake returns `subprocess.CompletedProcess(argv, rc, out, "")` — the shape the shipped suite
  already uses (`tests/test_app.py:1354`) — and appends `argv` to a list the assertions read, so an
  order is asserted from what ran, never from a counter. The Win32 branches are faked at their seam,
  `models._win_clipboard_text` / `_win_clipboard_set` (`tests/test_app.py:1017` already does the
  read side), and a process fake that raises `AssertionError` proves "no process".
- **The image.** Layer 0 fakes `app_module.grab_clipboard_image` / `models.grab_clipboard_image`
  (the shipped way, `tests/test_capture_view.py:1885`) and calls `attach_images` with a real
  `PIL.Image.new("RGB", (2, 2))` for the bitmap answer, a list of two freshly written PNGs in
  `tmp_path` for the file answer, `None` and an exception for the refusals. TC-5716 asserts the
  source paths still exist (the copy, never a move) and the names in the pad's image folder.
- **The rail.** `capture_fixture.rail_lines(app)` (`plain(...)`) gives the rows; each row is
  compared whole against `examples.json`'s `s1_rail` / `s1_rail_cur` / `one_url_rail` / `s7_rail` /
  `s4_rail` / `s99_rail` (a membership check for `s1_rail_images`, whose number the row itself
  carries), so a row position is never hand-counted. TC-5722 also asserts the count sits before the
  `▣` suffix by comparing the whole row, not two substrings.
- **The URL rule** (TC-5719..5721) is reached twice: layer 0 through `inbox.note_urls` and
  `inbox.note_task(...).urls`, and once through the rail (TC-5722/5723) so the count is provable
  end to end. The 52-URL, 100-URL and 99-URL notes are read from `examples.json`'s `s3_note` /
  `s4_note` / `s99_note`, the two-URLs-on-one-line note (`s9_note`) and the cap-straddling note
  (`s10_note`) the same way, and the limits from its `add_limit` / `rail_max` — never typed out and
  never hand-counted.
- **The filing** (TC-5725..5731, AT-5502) goes through `inbox.dump_note` on a board file in
  `tmp_path` (`capture_fixture.build_s`) and through `alt+n` + `enter` for the AT; the task is read
  back with `Board.load(path)`/`capture_fixture.tasks_of(path)`, never from the in-memory board
  alone. TC-5727 is the one that guards the shipped undo: with the change landing and neither
  `_unchanged` (`inbox.py:983`) nor `undo_dump`'s note check (`inbox.py:1010`) given the links,
  `alt+u` refuses with `<title> changed since the dump — undo left it.` and this TC is RED.
  TC-5731 files `s8_note` (its first line is only a URL, R-E1-23) and reads back the title, `urls`
  and notes; it needs `NoteTask.urls`, so it SKIPs on the base like TC-5719.
- The ATs use the shipped fixture (`capture_fixture.build_f`, `open_f_app`, `open_capture`,
  `type_text`, `set_pad`, `messages`); `tests/conftest.py` already points `Path.home()` at a
  temporary folder, and the board, `inbox.json` and `inbox-images/` all live under `tmp_path`.
  AT-5503/AT-5505 fake only `sys.platform`, the environment and `subprocess.run`; AT-5504 fakes
  only Pillow's answer.

## Open gaps

- GREEN was not run here: this worktree is the base, and the slice lands in the three groups
  (G1 `models.py`, G2 `inbox.py`, G3 `app.py`). The layer-0 expectations were read from
  `examples.json`, which is computed against the tree's real `views.valid_url` and
  `models.strip_controls`, never against a stub.
- `tests/test_capture_view.py` (136 tests) pins the rail rows and the dump notes. No fixture note
  there holds a bare-URL line (checked: the only URL in it is `see https://example.com/spec`, inside
  a sentence, `tests/test_capture_view.py:1520`), so no rail row gains a `↗` suffix and no notes
  text loses a line under LLR-5505/LLR-5507. The one shipped assertion the increment breaks is
  TC-4531's `t.urls == []` / `rec.get("urls") == []` for that very note: E3-incD1-4 re-baselines it
  to `["https://example.com/spec"]`, and it is named under "What is RED on the base" above.
- The shipped clipboard tests (`tests/test_app.py:1013` `test_grab_clipboard_text_dispatch_and_never_raises`,
  `tests/test_hotfix_2026_11_05.py` HF-3) stay valid: the dispatch test patches `subprocess.run` to
  raise `OSError` on every reader and still expects `None`; HF-3 fakes the app-level names.
- The Win32 real-clipboard test (`tests/test_hotfix_2026_11_05.py:413`) is `skipif` off Windows and
  unchanged; the owner's manual checklist at the batch end is what proves the Windows path on
  Windows (R-E1-2).
