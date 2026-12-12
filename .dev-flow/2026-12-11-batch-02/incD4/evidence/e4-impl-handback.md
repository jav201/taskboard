E4 (incD4) — hand-back

Files changed (git status: only these two)
  M taskboard/app.py
  M taskboard/modals.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/d4-impl/taskboard/__init__.py
Interpreter: /home/javierg/github/taskboard/.venv/bin/python, run from this worktree, HOME always a temp dir.

DEVIATIONS FROM THE GRAPH (each with why)
1. rail_rows' 5th argument accepts a non-list (the shipped layer-0 callers pass int 0) and reads it as "no block"; the graph types it list[dict]. Why: keeps test_capture_append.py/test_capture_links.py's direct rail_rows(..., 0) calls from raising on a pure signature change; the app always passes a list, behaviour is identical.
2. hit_text's task row draws the task title bold in the project's hue and the project name in that hue unbolded (the round-2 prototype's _destination_row); LLR-5537.1 only fixes the colour, not the weight.
3. The word `recent` is drawn bold dim (prototype _recent_text); LLR-5531.2 constrains the foreground (#5b6675), which holds.
4. No other deviation: pad_highlights, age_label, recent_rows, head_counts, capture_head, option_key, CaptureView._key, _paint, action_recent, AddedList.__init__/compose and InkArea.__init__ follow graph-proto-D4. ink_highlights is untouched and remains the one pen tokeniser; PadArea gets its spans from it and registers pad.* through the new optional extra_styles.

EXAMPLES OF THE NODES — command and output
Command (layer 0; the script sets HOME itself before importing taskboard):
  cd /home/javierg/github/taskboard-wt/d4-impl
  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/verify_incd4.py
Output (53/53 checks, every value read from incD4/examples/examples.json, now 2026-12-11T09:30:00):
  ok   age now_30s
  ok   age one_min_60s
  ok   age ninety_s_90s
  ok   age two_min_150s
  ok   age three_min_180s
  ok   age fiftynine_min_3540s
  ok   age fiftynine_half_3570s
  ok   age one_hour_3600s
  ok   age ninety_min_5400s
  ok   age two_hours_7200s
  ok   age twentythree_h_82800s
  ok   age one_day_86400s
  ok   age thirty_six_h_129600s
  ok   age two_days_172800s
  ok   age six_days_518400s
  ok   age seven_days_604800s
  ok   age future_30s
  ok   recent rows_text
  ok   recent colours
  ok   recent omitted
  ok   recent unknown_text
  ok   recent unknown colour
  ok   recent append
  ok   recent append colour
  ok   recent hostile rows
  ok   recent hostile title
  ok   recent hostile newline
  ok   recent empty
  ok   recent all stale
  ok   recent seven days
  ok   head eleven
  ok   head started
  ok   header eleven
  ok   header one
  ok   header empty
  ok   header started
  ok   header unread
  ok   header unread two
  ok   pad spans
  ok   pad titles
  ok   pad title_pen spans
  ok   pad nonascii
  ok   pad pen_url
  ok   pad pen_wait
  ok   pad long
  ok   pad wait_pad
  ok   pad unencodable
  ok   url case twice
  ok   url case inside
  ok   url case paren
  ok   url case comma
  ok   cap spanned
  ok   cap first unspanned

  ALL EXAMPLES MATCH
Status: held for every node's examples — pad_highlights (pad.spans, titles, title_pen, nonascii, pen_url, pen_wait, long_nonascii, wait_pad, url_cases, cap_rows, unencodable); age_label (all 17 ages incl. 90 s→2 min, 150 s→2 min, 3570 s→1 h, 604800 s→7 days, future→just now, and the seven-day keep); recent_rows (rows_text, unknown_text, append, hostile, omitted, dropped, empty, all-stale); head_counts ((11,6,1,4), (2,0,0,2)); capture_head (eleven/one/empty/unread/unread_two/started); option_key; url/pad byte offsets incl. non-ASCII `Arreglar el botón` [0,18), `wait @maría` [0,12), `ver el botón https://x.example/a hoy` [14,33).

Pilot-level (through Textual, inside pytest with HOME set):
  HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider -o asyncio_mode=auto /home/javierg/.hermes/cache/scratch/test_incd4_pilot.py
  ... 3 passed in 3.47s
Held: the pad's whole highlight map through the pilot equals examples `pad.spans`; pad.title bright+bold, pad.title_bold bold/no-colour, pad.wait soon, pad.url underline/no-colour in the live theme; header reads `CAPTURE  4 notes · … · 2 waiting · … loose` with A+W+L=N; the rail draws the 40-`─` rule, `recent`, newest-first `✓ Kept one · Eval harness · 3 min` then `✓ Kept two · Pilot rollout · 2 days`, and no `✓ dumped`; alt+r opens AddedList with the cursor on the filing's task; an unencodable `\ud800 x` pad opens, has no highlights and still takes a typed `y`; a 1000-note pad repaints without an exception.

LAW-GUARD RUN (command as given, minus `tests/test_clipboard*.py`, which matches no file on this tree; including it makes pytest error "file or directory not found"):
  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_capture_view.py tests/test_inbox_store.py tests/test_suggest.py tests/test_app.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py
Tail:
  FAILED tests/test_capture_view.py::test_AT_4401_type_divide_and_close_a_pad[size0]
  FAILED tests/test_capture_view.py::test_AT_4401_type_divide_and_close_a_pad[size1]
  FAILED tests/test_capture_view.py::test_AT_4403_a_weak_note_goes_to_a_new_project_on_another_board
  13 failed, 536 passed, 3 skipped in 412.13s (0:06:52)
All 13 are shipped tests pinning text this increment supersedes; test_markup_census (which caught an early `.update(extra_styles)` sink and is now green), test_app, test_inbox_store, test_suggest, test_english, test_keymap and test_markup_sites pass.

SHIPPED TESTS BROKEN — with the requirement that changes them (tests not edited)
  test_capture_view.py::test_TC_4409 (x2)        -> LLR-5538.1 / R-E1-46 (new four-count head)
  test_capture_view.py::test_TC_4410 (x2)        -> LLR-5535.2 (CAPTURE_KEYS gains alt+r recent)
  test_capture_view.py::test_AT_4401 (x2)        -> LLR-5538.1 (new head)
  test_capture_view.py::test_TC_4475             -> LLR-5537.3 / R-E1-18 (loose note's line)
  test_capture_view.py::test_TC_4478             -> LLR-5537.3 (no more `no project shares a word`)
  test_capture_view.py::test_TC_4479             -> LLR-5537.3 (no more `weak:` line for a loose note)
  test_capture_view.py::test_TC_4484b            -> LLR-5537.3
  test_capture_view.py::test_TC_4485b            -> LLR-5537.3
  test_capture_view.py::test_AT_4403             -> LLR-5537.3
  test_capture_view.py::test_TC_4553             -> LLR-5531.4 / R-E1-46 (`✓ dumped` line gone)
  test_capture_append.py::test_TC_5741           -> LLR-5537.3
  test_capture_append.py::test_TC_5745           -> E3-incD4-7 / LLR-5538.1 (capture_head's re-ordered signature; it calls capture_head(1, unread, 120))
  test_capture_wait.py::test_TC_5794             -> LLR-5538.1 / R-E1-33 (four counts replace incD3's two-count head)
  test_capture_wait_app.py::test_AT_5521         -> LLR-5538.1 / R-E1-33
  test_capture_wait_app.py::test_AT_5525 (x3)    -> LLR-5538.1 / R-E1-33 (its `head.one` is incD3's head)

I also ran the capture family separately to enumerate the shipped breakage:
  pytest tests/test_capture_append.py tests/test_capture_links.py tests/test_capture_wait.py tests/test_capture_wait_app.py
  7 failed, 112 passed in 56.70s
The seven are exactly the rows above (test_capture_links.py is green; its rail_rows(..., 0) calls use the tolerated no-block form).

No open defects known: the only law-guard failures are the superseded shipped assertions above, and every incD4 example and pilot assertion holds.
