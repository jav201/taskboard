E4 incD1 hand-back — images and URLs, Windows first.

Files changed (only my group's three): taskboard/models.py, taskboard/inbox.py, taskboard/app.py.
Interpreter proof:
  $ /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
  /home/javierg/github/taskboard-wt/d1-impl/taskboard/__init__.py
`git status --short` is exactly: M taskboard/app.py, M taskboard/inbox.py, M taskboard/models.py. No git state touched; the Win32 paths (`_win_clipboard_text`, `_win_clipboard_set`) are byte-for-byte unchanged.

DEVIATIONS FROM THE GRAPH (one line each)
1. Added private helper `_url_only_written(line, written)` instead of inlining the "only URLs, all written" test in `_task_fields` — keeps the one URL-only rule (R-E1-22, LLR-5507.1/.3) in one place; behaviour identical.
2. Added module constant `URL_MAX_CHARS = 2000` instead of the literal in `url_spans` — the graph cites 2,000 inline; the named limit is the one seam (LLR-5504.2).
3. `entry_for` writes the optional `urls` key only when the filing wrote at least one URL (graph says "plus the optional urls") — R-E3-3 says optional "when present"; a no-URL filing therefore keeps the shipped eight keys and TC-4583's eight-field assertion (the graph's TC-5727 example is an s1 filing, which does get the key).
4. `_unchanged` and `undo_dump` treat a record's `urls` as present only when it is a list, else recompute `note_urls(text)[:50]` — this is the lenient read R-E3-3 names (a shipped eight-key record still undoes).
5. The rail's link count is drawn in `HEX["amber"]`, the same tone as the neighbouring `▣` count — the graph fixes the words and spacing, not the tone; incD4 owns the final colours.
6. `_text_readers()`/`_text_writers()` are never called on `win32` (grab/stash branch to Win32 first), so if called directly on Windows they return the X11 list; "Windows never asks for it" is honoured and no Win32 path moved.
7. Test that pins the old behaviour, not edited: `test_TC_4531_the_other_fields_stay_at_the_task_defaults` still asserts `t.urls == []`; E3-incD1-4 amends LLR-4404.31 and re-baselines it to expect `["https://example.com/spec"]` (LLR-5506.1). This is the only law-guard failure.

EXAMPLES

G1 — models clipboard readers/writers (23 examples)
Command:
  $ cd /home/javierg/github/taskboard-wt/d1-impl
  $ TMPHOME=$(mktemp -d) HOME="$TMPHOME" PYTHONPATH=$PWD PYTHONDONTWRITEBYTECODE=1 \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_examples.py
Output:
  PASS _text_readers darwin
  PASS _text_readers wayland
  PASS _text_readers x11
  PASS _text_readers empty wayland
  PASS _text_writers darwin
  PASS _text_writers wayland
  PASS _text_writers x11
  PASS grab win32 text
  PASS grab win32 no process
  PASS grab wayland empty falls through
  PASS grab wayland missing xclip fail -> xsel
  PASS grab xclip timeout -> xsel
  PASS grab every reader missing
  PASS grab cap chars
  PASS stash win32
  PASS stash win32 no process
  PASS stash darwin pbcopy fail
  PASS stash darwin only pbcopy
  PASS stash wayland wl-copy
  PASS stash wayland only wl-copy
  PASS stash x11 xclip missing -> xsel
  PASS stash x11 xsel ran
  PASS stash every writer missing
  23/23 held
Status: held. (All calls fake sys.platform, WAYLAND_DISPLAY and subprocess.run; no real clipboard tool ran.)

G1 — grab_clipboard_image (unchanged node, Pillow faked: bitmap / None / exception, linux/win32/darwin)
Command:
  $ TMPHOME=$(mktemp -d) HOME="$TMPHOME" PYTHONPATH=$PWD PYTHONDONTWRITEBYTECODE=1 \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_image.py
Output:
  PASS image on linux
  PASS image on win32
  PASS image on darwin
  PASS image None
  PASS image exception
  5/5 held
Status: held. (subprocess.run replaced with a thrower, never called.)

G2 — inbox url_spans / note_urls / note_task / _task_fields / dumps / undo / entry (and G3 rail_rows in the same run)
Command:
  $ TMPHOME=$(mktemp -d) HOME="$TMPHOME" PYTHONPATH=$PWD PYTHONDONTWRITEBYTECODE=1 \
      /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_examples_g2g3.py
Output:
  PASS url_spans s1 line2
  PASS url_spans s9 line2
  PASS url_spans s5_over line2
  PASS note_urls s1
  PASS note_urls s6
  PASS note_urls bracket
  PASS note_urls s5
  PASS note_urls s5_over
  PASS note_urls s2
  PASS note_task s2 urls
  PASS note_task s2 title
  PASS note_task s2 notes shipped
  PASS note_task s8 title
  PASS note_task s8 urls
  PASS note_task at1 urls
  PASS _task_fields s1
  PASS _task_fields s9
  PASS _task_fields s2
  PASS _task_fields s3
  PASS _task_fields s10
  PASS _task_fields s8
  PASS _dump_open s1 ok
  PASS _dump_open s1 urls
  PASS _dump_open s1 notes
  PASS _dump_open s1 title
  PASS _dump_open s1 project
  PASS _dump_open s1 phase
  PASS _dump_open s1 saved urls
  PASS _dump_open s3 urls
  PASS _dump_open s3 notes
  PASS _dump_other s2 ok
  PASS _dump_other s2 urls
  PASS _dump_other s2 notes
  PASS entry_for s1 urls
  PASS entry_for s1 eight keys
  PASS entry_for s7 eight keys only
  PASS _entry shipped kept
  PASS _entry urls string drops
  PASS _entry urls list kept
  PASS _unchanged s1 same
  PASS _unchanged s1 after a link added
  PASS undo_dump s1 state
  PASS undo_dump s1 note back
  PASS undo_dump s1 task gone from file
  PASS undo_dump shipped record state
  PASS undo_dump shipped record note back
  PASS rail s1
  PASS rail s1 cursor
  PASS rail images
  PASS rail s7
  PASS rail one url
  PASS rail s4
  PASS rail s99
  PASS rail s5
  PASS rail s5_over
  PASS rail s8
  56/56 held
Status: held, with one example/prose note: the rail probe strips the one-column cursor gutter, as `compute_examples.py` did; the cursor row keeps its `▌` (`s1_rail_cur`) and that example also held.

G3 — CaptureView._paint (the example that needs the app; run through pytest, which is the only permitted way to start it)
Snippet (scratch probe outside the repo, uses tests/capture_fixture):
  pad = s1_note; open capture; rail row read; the only note is under the cursor so its row wears ▌:
  assert got.lstrip("▌") == EX["s1_rail"]
Command:
  $ TMPHOME=$(mktemp -d) HOME="$TMPHOME" PYTHONPATH=$PWD:$PWD/tests PYTHONDONTWRITEBYTECODE=1 \
      /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
      -c pyproject.toml --rootdir . /home/javierg/.hermes/cache/scratch/test_e4_paint_probe.py
Output:
  .                                                                        [100%]
  1 passed in 1.11s
Status: held. (Prose/example note: the example shows `s1_rail` without the gutter, but a one-note pad puts the cursor on that note, which by the shipped rule wears ▌ — `s1_rail_cur` = "▌" + `s1_rail`. The count reaching the rail is what the node changes.)

G3 — unchanged action nodes (action_paste_text, action_copy_text, action_image)
The graph's examples for these are pilot-level and the actions are unchanged; I ran their shipped pilots instead:
  $ pytest -q -p no:cacheprovider tests/test_hotfix_2026_11_05.py -k "HF3_ctrl_v or HF3_ctrl_c or HF3_the_editor"
  4 passed, 9 deselected in 4.99s
  $ pytest -q -p no:cacheprovider tests/test_capture_view.py -k "TC_4614 or TC_4616b or TC_4617b or TC_4618"
  5 passed, 150 deselected in 4.66s
Status: held (via the shipped pilots; TC-5706/5708 paste and TC-5711/5713 copy through the hotfix pilots, TC-5715/5717 image through the TC-4614/4616b/4617b/4618 pilots).

LAW GUARDS
The literal command names tests/test_clipboard*.py, which matches no file in this worktree; I substituted tests/test_hotfix_2026_11_05.py (the clipboard pilots) for that term.
Command:
  $ PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
      tests/test_capture_view.py tests/test_inbox_store.py tests/test_suggest.py tests/test_hotfix_2026_11_05.py \
      tests/test_app.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py
Tail:
  =================================== FAILURES ===================================
  ___________ test_TC_4531_the_other_fields_stay_at_the_task_defaults ____________
  ...
  >       assert (t.urls, t.depends_on, t.milestone, t.mark) == ([], [], False, None)
  E       AssertionError: assert (['https://ex..., False, None) == ([], [], False, None)
  E         At index 0 diff: ['https://example.com/spec'] != []
  =========================== short test summary info ============================
  FAILED tests/test_capture_view.py::test_TC_4531_the_other_fields_stay_at_the_task_defaults
  1 failed, 560 passed, 4 skipped in 423.47s (0:07:03)

That failure is the named old pin: TC-4531 asserts the pre-incD1 `urls == []` and is re-baselined by E3-incD1-4/LLR-4404.31 to expect the note's URL (LLR-5506.1). No other law-guard test moved; the real-clipboard round-trip test in the hotfix file stayed skipped (4 skipped, none calling a real tool).
