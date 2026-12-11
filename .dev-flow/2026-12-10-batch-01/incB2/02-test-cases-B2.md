# Test cases — incB2, date words with refusal (batch 2026-12-10-batch-01)

Requirements: `01-requirements.md` (US-5111 · HLR-5111..5112 · LLR-5111.1–5112.8 · AT-5111..5113).
Tests: `tests/test_date_words.py` (layer 0 over the pure `taskboard.dates`) and
`tests/test_date_words_dialogs.py` (the dialogs through the pilot, and the three ATs).
Every expected date is read from `incB2/examples/examples.json` (the requirement's own
thresholds, computed by `examples/compute_examples.py`); none is retyped by hand. TODAY is the
requirements' fixed Wednesday 2026-12-09, a key of `examples.json`, unless a row names another
TODAY (also a key of `examples.json`).

Layer split: `read_date_word` and `refusal_notice` are pure and are tested at layer 0 in
`tests/test_date_words.py`; focus and the board-file bytes are dialog behaviour and are tested in
`tests/test_date_words_dialogs.py`. TC-5241 and TC-5242 have both a pure arm (layer 0) and a
dialog arm; TC-5246 and TC-5247 are dialog-only (no pure function under `taskboard.dates`).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5111/1 | AT-5111 | test_AT_5111_the_task_dialog_reads_words | partial |
| HLR-5111/2 | AT-5112 | test_AT_5112_the_project_dialog_reads_words | full |
| HLR-5112/1 | AT-5113 | test_AT_5113_refusal_in_place | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5111.1/1 | TC-5221 | test_TC_5221_iso_dates_read_as_themselves | full |
| LLR-5111.1/2 | TC-5221 | test_TC_5221_iso_dates_read_as_themselves | full |
| LLR-5111.2/1 | TC-5222 | test_TC_5222_weekday_words_read_the_next_weekday | full |
| LLR-5111.2/2 | TC-5222 | test_TC_5222_weekday_words_read_the_next_weekday | full |
| LLR-5111.2/3 | TC-5222 | test_TC_5222_weekday_words_read_the_next_weekday | full |
| LLR-5111.2/4 | TC-5222 | test_TC_5222_weekday_words_read_the_next_weekday | full |
| LLR-5111.3/1 | TC-5223 | test_TC_5223_plus_N_d_reads_N_days_after | full |
| LLR-5111.3/2 | TC-5223 | test_TC_5223_plus_N_d_reads_N_days_after | full |
| LLR-5111.4/1 | TC-5224 | test_TC_5224_plus_N_w_reads_seven_N_days_after | full |
| LLR-5111.4/2 | TC-5224 | test_TC_5224_plus_N_w_reads_seven_N_days_after | full |
| LLR-5111.4/3 | TC-5224 | test_TC_5224_plus_N_w_reads_seven_N_days_after | full |
| LLR-5111.5/1 | TC-5225 | test_TC_5225_month_day_reads_next_on_or_after | full |
| LLR-5111.5/2 | TC-5225 | test_TC_5225_month_day_reads_next_on_or_after | full |
| LLR-5111.5/3 | TC-5225 | test_TC_5225_month_day_reads_next_on_or_after | full |
| LLR-5111.5/4 | TC-5225 | test_TC_5225_month_day_reads_next_on_or_after | full |
| LLR-5111.6/1 | TC-5226 | test_TC_5226_eom_reads_the_last_day_of_the_month | full |
| LLR-5111.6/2 | TC-5226 | test_TC_5226_eom_reads_the_last_day_of_the_month | full |
| LLR-5111.7/1 | TC-5227 | test_TC_5227_empty_and_spaces_read_None | full |
| LLR-5111.7/2 | TC-5227 | test_TC_5227_empty_and_spaces_read_None | full |
| LLR-5111.8/1 | TC-5228 | test_TC_5228_case_and_spaces_are_normalised | full |
| LLR-5111.8/2 | TC-5228 | test_TC_5228_case_and_spaces_are_normalised | full |
| LLR-5111.8/3 | TC-5228 | test_TC_5228_case_and_spaces_are_normalised | full |
| LLR-5111.9/1 | TC-5229 | test_TC_5229_today_and_tomorrow_read_today_and_after | full |
| LLR-5111.9/2 | TC-5229 | test_TC_5229_today_and_tomorrow_read_today_and_after | full |
| LLR-5112.1/1 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/2 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/3 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/4 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/5 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/6 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/7 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.1/8 | TC-5241 | test_TC_5241_not_a_date_word_raises_DateWordError | full |
| LLR-5112.2/1 | TC-5242 | test_TC_5242_refusal_notice_holds_field_and_text | full |
| LLR-5112.2/2 | TC-5242 | test_TC_5242_refusal_notice_holds_field_and_text | full |
| LLR-5112.3/1 | TC-5243 | test_TC_5243_long_or_control_text_gets_the_short_notice | full |
| LLR-5112.3/2 | TC-5243 | test_TC_5243_long_or_control_text_gets_the_short_notice | full |
| LLR-5112.4/1 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/2 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/3 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/4 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/5 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/6 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.4/7 | TC-5244 | test_TC_5244_nonexistent_calendar_days_raise | full |
| LLR-5112.5/1 | TC-5245 | test_TC_5245_non_printable_ascii_raises | full |
| LLR-5112.5/2 | TC-5245 | test_TC_5245_non_printable_ascii_raises | full |
| LLR-5112.5/3 | TC-5245 | test_TC_5245_non_printable_ascii_raises | full |
| LLR-5112.6/1 | TC-5246 | test_TC_5246_refusal_moves_the_focus_to_the_field | full |
| LLR-5112.7/1 | TC-5247 | test_TC_5247_both_refused_reports_and_focuses_start | full |
| LLR-5112.8/1 | TC-5248 | test_TC_5248_beyond_the_20_year_bound_raises | full |
| LLR-5112.8/2 | TC-5248 | test_TC_5248_beyond_the_20_year_bound_raises | full |
| LLR-5112.8/3 | TC-5248 | test_TC_5248_beyond_the_20_year_bound_raises | full |
| LLR-5112.8/4 | TC-5248 | test_TC_5248_beyond_the_20_year_bound_raises | full |
| LLR-5112.8/5 | TC-5248 | test_TC_5248_plus999w_at_the_year_9999_raises_DateWordError_never_OverflowError | full |

## Dialog rows — the refusal behaviour as it shows in the dialogs

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5112.1/1 | TC-5241 | test_TC_5241_a_refused_due_keeps_the_dialog_and_the_board_file | full |
| LLR-5112.2/1 | TC-5242 | test_TC_5242_the_refusal_notice_is_plain_text_not_markup | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5111/1 | LLR-5111.2, LLR-5111.4 | test_AT_5111_the_task_dialog_reads_words | partial |
| AT-5112/1 | LLR-5111.5, LLR-5111.6 | test_AT_5112_the_project_dialog_reads_words | full |
| AT-5113/1 | LLR-5112.1, LLR-5112.2, LLR-5112.6 | test_AT_5113_refusal_in_place | full |

## Notes on how the tests reach the behaviour

- Layer-0 tests reach `taskboard.dates` lazily (`importlib.import_module` inside each test body) so
  the files collect on base; on base the module is missing and every layer-0 test SKIPs (an import
  error proves nothing). The dialog tests import only names that exist on base (`modals`, `models`,
  `app`), so TC-5241 (board-file bytes) and AT-5113 run RED on base, where a junk due is stored as
  typed.
- Expected values are pulled from `examples.json`: `read_date_word` is asserted to return
  `date.isoformat() == <the JSON value>` (or `None` for `null`, or `DateWordError` for `REFUSED`).
  The three non-printable-ASCII texts of TC-5245 are taken from the JSON keys themselves, never
  retyped. The only value not in `examples.json` is LLR-5112.8's `date(9999, 1, 1)` overflow arm;
  its input is written in the test (it is an input today, not an expected date), and its expected
  result is the exception type `DateWordError`, never `OverflowError`.
- The refusal notice is one source of truth in the test, built as
  `Not a date: <field> "<text>" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` (short form without
  the quoted text), matching the requirement's pinned text; it is asserted exactly at layer 0 and
  via `Notification.markup is False` in the dialog.
- The dialogs are driven with the shipped keys: `a` opens the task dialog, `P` then `e` opens the
  project dialog on the highlighted project, `alt+s` saves. The `date` seen by `modals` is patched
  to 2026-12-09 (the same `_Today` seam the suite's other dialog tests use), and boards live under
  `tmp_path` only — the operator's home and boards are never touched.

## Open gaps

- AT-5111's third clause, "every view frame of the rest of the board is unchanged", is not
  re-asserted byte-for-byte in this test: the test asserts the saved dates and the dialog dismissal
  (the reading), and the no-visible-chrome-change arm rests on the suite's pre-existing golden-frame
  tests (R-E1-4). The HLR row above is therefore full for the reading it names, with this one
  sub-clause left to the golden-frame suite.
- GREEN was not run here: this worktree is the base (f3d2c0c, no `taskboard/dates.py`); the
  implementation lands in another worktree. The layer-0 tests were smoke-verified GREEN (52/52)
  against a spec-conforming scratch stub built from `compute_examples.py`, never against the real
  implementation.
- The card names an `interfaces.md` that is not present in the tree; the interface was taken from
  `graph-proto-B2.cw.md`'s `[Interface]` nodes (`read_date_word(text, today) -> date | None` raising
  `DateWordError`; `refusal_notice(field, text) -> str`).
