# Test cases — incD4, recent and the visual pass (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5504 · HLR-5531..5538 · LLR-5531.1–5538.5 · AT-5531..5536).
Tests: `tests/test_capture_recent.py` (every TC — layer 0 over `pad_highlights`, `age_label`,
`recent_rows` and `head_counts`, plus the key-driven and painted TCs through Textual's pilot)
and `tests/test_capture_recent_app.py` (the six black-box ATs, real keys on `TaskboardApp`).
Every expected age, row text, rule, header line and highlight row is read from
`incD4/examples/examples.json` (produced by `examples/compute_examples.py`); none is retyped by
hand. The example clock is the frozen now `2026-12-11T09:30:00` (`examples.json` `now`); the tests
freeze today to 2026-12-11 through the `date` seam in `models`/`views`/`app`/`inbox` and now to
`examples.json`'s `now` through the `datetime` seam in `app`/`inbox`, and build every store stamp as
`now − recent.records[*].offset_s` (and `ages.*.offset_s`), so every age comes out exactly as the
example says and the 604 800 s keep-window's kept half is exact (no clock drift).

Layer split: `pad_highlights`, `age_label`, `head_counts`, `capture_head`'s text and `recent_rows`' cut
title are layer 0; the rail's block, the pad's painted tones, the keys (`alt+r`, `alt+l`, typing), the
Added list's cursor and the header's painted cells are app behaviour driven through the pilot. The
recent-block cases are asserted on the rail the product paints (that is the case's expected result);
the `projects` mapping `recent_rows` takes is not pinned by `interfaces.md`, so the tests never build
it — the one layer-0 call passes `{}` (no readable project), where the record's own project text stands
in and the row's `title` is read. All the TCs live in `tests/test_capture_recent.py`; the six ATs live in
`tests/test_capture_recent_app.py`. The seams are reached LAZILY inside each test body
(`importlib.import_module` + `getattr`, through `capture_fixture.need`), so both files collect on the
base tree. On base, `pad_highlights`, `age_label`, `recent_rows` and `head_counts` do not exist and
`capture_head` keeps its three-argument signature: those layer-0 TCs FAIL there with
`taskboard.app.<name> missing (not built yet)` (a missing function is the feature absent — the modules
import fine, so this is not an import error). Every pilot TC fails RED there: the base rail has no block
and ends `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days`, the base head reads
`CAPTURE  <n> notes · suggestions read every board`, `alt+r` is bound nowhere, the base pad has no
`pad.*` styles, and `AddedList` opens on its first row. Four guard halves are GREEN on base by design
(the behaviour they protect exists there): TC-5823's 99-cell half, TC-5837, the 8-day half of TC-5838 and
TC-5854 (incD3's `⧗`/`then →` drawing, kept unchanged by this increment).

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5531/1 | AT-5531 | test_AT_5531_the_recent_block_under_the_notes | partial |
| HLR-5531/2 | AT-5532 | test_AT_5532_the_block_hides_when_there_is_nothing | partial |
| HLR-5532/1 | AT-5531 | test_AT_5531_the_recent_block_under_the_notes | partial |
| HLR-5533/1 | AT-5531 | test_AT_5531_the_recent_block_under_the_notes | partial |
| HLR-5534/1 | AT-5532 | test_AT_5532_the_block_hides_when_there_is_nothing | full |
| HLR-5535/1 | AT-5533 | test_AT_5533_alt_r_opens_the_added_list_on_the_filing | partial |
| HLR-5536/1 | AT-5534 | test_AT_5534_the_pads_highlights | partial |
| HLR-5537/1 | AT-5535 | test_AT_5535_the_rails_colours_and_the_loose_line | partial |
| HLR-5538/1 | AT-5536 | test_AT_5536_the_headers_counts_and_tones | full |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5531.1/1 | `rule.rule` | test_TC_5821_the_block_opens_with_a_forty_dash_rule | full |
| LLR-5531.1/2 | `rule.rule` | test_TC_5821_the_block_opens_with_a_forty_dash_rule | full |
| LLR-5531.2/1 | `tones.dim` | test_TC_5822_the_rule_and_recent_are_dim | full |
| LLR-5531.2/2 | `tones.dim` | test_TC_5822_the_rule_and_recent_are_dim | full |
| LLR-5531.3/1 | `recent_heading` | test_TC_5823_no_block_in_the_narrow_layout | full |
| LLR-5531.3/2 | `recent_heading` | test_TC_5823_no_block_in_the_narrow_layout | full |
| LLR-5531.4/1 | `recent.rows_text` | test_TC_5824_the_dumped_line_is_gone | full |
| LLR-5531.4/2 | `recent.rows_text` | test_TC_5824_the_dumped_line_is_gone | full |
| LLR-5531.5/1 | `recent.rows_text` | test_TC_5825_the_block_over_an_empty_pad | full |
| LLR-5531.5/2 | `recent.rows_text` | test_TC_5825_the_block_over_an_empty_pad | full |
| LLR-5532.1/1 | `recent.rows_text` | test_TC_5826_five_filings_newest_first | full |
| LLR-5532.1/2 | `recent.omitted` | test_TC_5826_five_filings_newest_first | full |
| LLR-5532.2/1 | `recent.rows_text[0]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/2 | `recent.rows_text[1]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/3 | `recent.rows_text[2]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/4 | `recent.rows_text[3]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/5 | `recent.rows_text[4]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/6 | `recent.long_row` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/7 | `tones` / `recent.rows_text[0]` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.2/8 | `recent.hostile` | test_TC_5827_each_row_reads_tick_title_project_age | full |
| LLR-5532.3/1 | `recent.rows_text[4]` | test_TC_5828_an_unknown_project_shows_its_text | full |
| LLR-5532.3/2 | `recent.rows_text[2]` | test_TC_5828_an_unknown_project_shows_its_text | full |
| LLR-5532.3/3 | `recent.unknown_text` | test_TC_5828_an_unknown_project_shows_its_text | full |
| LLR-5532.3/4 | `recent.append.rows_text[1]` | test_TC_5828_an_unknown_project_shows_its_text | full |
| LLR-5532.3/5 | `recent.append.rows_text[0]` | test_TC_5828_an_unknown_project_shows_its_text | full |
| LLR-5532.4/1 | `recent.rows_text` | test_TC_5829_a_bad_stamp_is_left_out | full |
| LLR-5532.4/2 | `recent.rows_text` | test_TC_5829_a_bad_stamp_is_left_out | full |
| LLR-5532.5/1 | `recent.dropped` | test_TC_5830_a_stamp_past_seven_days_is_left_out | full |
| LLR-5532.5/2 | `ages.seven_days_604800s` | test_TC_5830_a_stamp_past_seven_days_is_left_out | full |
| LLR-5532.6/1 | `tones.blue` | test_TC_5831_the_projects_name_in_its_colour | full |
| LLR-5532.6/2 | `tones.green` | test_TC_5831_the_projects_name_in_its_colour | full |
| LLR-5532.6/3 | `tones.fuchsia` | test_TC_5831_the_projects_name_in_its_colour | full |
| LLR-5533.1/1 | `ages.now_30s` | test_TC_5832_under_a_minute_is_just_now | full |
| LLR-5533.2/1 | `ages.one_min_60s` | test_TC_5833_minutes_round_to_the_nearest | full |
| LLR-5533.2/2 | `ages.ninety_s_90s` | test_TC_5833_minutes_round_to_the_nearest | full |
| LLR-5533.2/3 | `ages.two_min_150s` | test_TC_5833_minutes_round_to_the_nearest | full |
| LLR-5533.2/4 | `ages.three_min_180s` | test_TC_5833_minutes_round_to_the_nearest | full |
| LLR-5533.2/5 | `ages.fiftynine_min_3540s` | test_TC_5833_minutes_round_to_the_nearest | full |
| LLR-5533.3/1 | `ages.fiftynine_half_3570s` | test_TC_5834_hours_round_to_the_nearest | full |
| LLR-5533.3/2 | `ages.one_hour_3600s` | test_TC_5834_hours_round_to_the_nearest | full |
| LLR-5533.3/3 | `ages.ninety_min_5400s` | test_TC_5834_hours_round_to_the_nearest | full |
| LLR-5533.3/4 | `ages.twentythree_h_82800s` | test_TC_5834_hours_round_to_the_nearest | full |
| LLR-5533.4/1 | `ages.one_day_86400s` | test_TC_5835_days_one_and_many | full |
| LLR-5533.4/2 | `ages.thirty_six_h_129600s` | test_TC_5835_days_one_and_many | full |
| LLR-5533.4/3 | `ages.two_days_172800s` | test_TC_5835_days_one_and_many | full |
| LLR-5533.4/4 | `ages.seven_days_604800s` | test_TC_5835_days_one_and_many | full |
| LLR-5533.5/1 | `ages.future_30s` | test_TC_5836_a_future_stamp_is_just_now | full |
| LLR-5534.1/1 | (none) | test_TC_5837_no_store_no_block | full |
| LLR-5534.1/2 | (none) | test_TC_5837_no_store_no_block | full |
| LLR-5534.2/1 | `recent.records[0]` | test_TC_5838_every_stamp_too_old_no_block | full |
| LLR-5534.2/2 | `ages.seven_days_604800s` | test_TC_5838_every_stamp_too_old_no_block | full |
| LLR-5535.1/1 | (pilot) | test_TC_5839_alt_r_opens_the_list_on_the_filings_task | full |
| LLR-5535.1/2 | (pilot) | test_TC_5839_alt_r_opens_the_list_on_the_filings_task | full |
| LLR-5535.2/1 | (pilot) | test_TC_5840_the_key_row_names_alt_r | full |
| LLR-5535.3/1 | (pilot) | test_TC_5841_no_filing_opens_the_list_at_its_first_row | full |
| LLR-5535.4/1 | (pilot) | test_TC_5842_a_task_gone_from_the_list_opens_at_its_first_row | full |
| LLR-5535.4/2 | (pilot) | test_TC_5842_a_task_gone_from_the_list_opens_at_its_first_row | full |
| LLR-5536.1/1 | `pad.titles` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.1/2 | `pad.titles` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.1/3 | `pad.titles` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.1/4 | `pad.titles` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.1/5 | `pad.title_pen` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.1/6 | `pad.nonascii.spans["0"]` | test_TC_5843_the_first_line_is_bold_and_takes_its_tone | full |
| LLR-5536.2/1 | `pad.waits` | test_TC_5844_the_wait_line_is_soon | full |
| LLR-5536.2/2 | `pad.lines[4]` | test_TC_5844_the_wait_line_is_soon | full |
| LLR-5536.2/3 | `pad.nonascii.spans["4"]` | test_TC_5844_the_wait_line_is_soon | full |
| LLR-5536.2/4 | `pad.wait_pad` / `pad.wait_cases` | test_TC_5844_the_wait_line_is_soon | full |
| LLR-5536.3/1 | `pad.urls["1"]` | test_TC_5845_a_url_is_underlined | full |
| LLR-5536.3/2 | `pad.url_cases.twice` | test_TC_5845_a_url_is_underlined | full |
| LLR-5536.3/3 | `pad.url_cases.inside` | test_TC_5845_a_url_is_underlined | full |
| LLR-5536.3/4 | `pad.url_cases.paren` | test_TC_5845_a_url_is_underlined | full |
| LLR-5536.3/5 | `pad.nonascii.spans["1"]` | test_TC_5845_a_url_is_underlined | full |
| LLR-5536.4/1 | `tones.dim` | test_TC_5846_the_divider_is_the_dim_rule | full |
| LLR-5536.4/2 | (pilot) | test_TC_5846_the_divider_is_the_dim_rule | full |
| LLR-5536.4/3 | `pad.nonascii.spans["0"]` | test_TC_5846_the_divider_is_the_dim_rule | full |
| LLR-5536.5/1 | `pad.titles[1]` | test_TC_5847_the_first_line_wins | full |
| LLR-5536.5/2 | `pad.titles[3]` | test_TC_5847_the_first_line_wins | full |
| LLR-5536.5/3 | `pad.nonascii.spans["9"]` | test_TC_5847_the_first_line_wins | full |
| LLR-5536.6/1 | `pad.pen_line` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.6/2 | `pad.pen_line` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.6/3 | `pad.title_pen` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.6/4 | `pad.pen_url` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.6/5 | `pad.pen_wait` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.6/6 | `pad.nonascii.spans["7"]` | test_TC_5848_the_pen_colours_are_kept | full |
| LLR-5536.7/1 | `pad.long_nonascii` | test_TC_5849_a_long_line_has_no_pad_span | full |
| LLR-5536.7/2 | `pad.long_nonascii.spans` | test_TC_5849_a_long_line_has_no_pad_span | full |
| LLR-5536.7/3 | `pad.cap_rows` | test_TC_5849_a_long_line_has_no_pad_span | full |
| LLR-5536.8/1 | `\ud800` | test_TC_5850_an_unencodable_pad_keeps_working | full |
| LLR-5536.8/2 | `\ud800` | test_TC_5850_an_unencodable_pad_keeps_working | full |
| LLR-5537.1/1 | `tones.green` | test_TC_5851_the_destination_is_in_its_project_colour | full |
| LLR-5537.1/2 | `tones.blue` | test_TC_5851_the_destination_is_in_its_project_colour | full |
| LLR-5537.1/3 | `tones.blue` | test_TC_5851_the_destination_is_in_its_project_colour | full |
| LLR-5537.2/1 | `tones.dim` | test_TC_5852_the_why_words_are_dim | full |
| LLR-5537.2/2 | `tones.mut` | test_TC_5852_the_why_words_are_dim | full |
| LLR-5537.3/1 | `loose_line` | test_TC_5853_a_loose_note_reads_loose_stays_here | full |
| LLR-5537.3/2 | `loose_line` | test_TC_5853_a_loose_note_reads_loose_stays_here | full |
| LLR-5537.4/1 | (pilot) | test_TC_5854_a_waiting_note_shows_no_loose_line | full |
| LLR-5537.4/2 | (pilot) | test_TC_5854_a_waiting_note_shows_no_loose_line | full |
| LLR-5537.4/3 | (pilot) | test_TC_5854_a_waiting_note_shows_no_loose_line | full |
| LLR-5538.1/1 | `header.eleven` | test_TC_5855_the_header_reads_the_four_counts | full |
| LLR-5538.1/2 | `header.one` | test_TC_5855_the_header_reads_the_four_counts | full |
| LLR-5538.1/3 | `header.empty` | test_TC_5855_the_header_reads_the_four_counts | full |
| LLR-5538.1/4 | `header.started` | test_TC_5855_the_header_reads_the_four_counts | full |
| LLR-5538.2/1 | `tones.mut` | test_TC_5856_each_count_in_its_tone | full |
| LLR-5538.2/2 | `tones.accent` | test_TC_5856_each_count_in_its_tone | full |
| LLR-5538.2/3 | `tones.soon` | test_TC_5856_each_count_in_its_tone | full |
| LLR-5538.2/4 | `tones.dim` | test_TC_5856_each_count_in_its_tone | full |
| LLR-5538.3/1 | `header.recount` | test_TC_5857_the_counts_follow_the_pad | full |
| LLR-5538.3/2 | `header.recount` | test_TC_5857_the_counts_follow_the_pad | full |
| LLR-5538.4/1 | `header.unread` | test_TC_5858_the_unread_board_suffix | full |
| LLR-5538.4/2 | `header.unread_two` | test_TC_5858_the_unread_board_suffix | full |
| LLR-5538.5/1 | `header.eleven` | test_TC_5859_the_three_states_sum_to_the_notes | full |
| LLR-5538.5/2 | (pilot) | test_TC_5859_the_three_states_sum_to_the_notes | full |
| LLR-5538.5/3 | `header.started` | test_TC_5859_the_three_states_sum_to_the_notes | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5531/1 | HLR-5531, HLR-5532, HLR-5533, LLR-5532.2, LLR-5532.3, LLR-5532.6 | test_AT_5531_the_recent_block_under_the_notes | full |
| AT-5532/1 | HLR-5534, LLR-5531.5 | test_AT_5532_the_block_hides_when_there_is_nothing | full |
| AT-5533/1 | HLR-5535, LLR-5535.1 | test_AT_5533_alt_r_opens_the_added_list_on_the_filing | full |
| AT-5534/1 | HLR-5536, LLR-5536.1–.7 | test_AT_5534_the_pads_highlights | full |
| AT-5535/1 | HLR-5537, LLR-5537.1–.4 | test_AT_5535_the_rails_colours_and_the_loose_line | full |
| AT-5536/1 | HLR-5538, LLR-5538.1 | test_AT_5536_the_headers_counts_and_tones | full |

## Notes on how the tests reach the behaviour

- Every expected age, row, rule width and header line is loaded from `examples.json` (`ages.*`,
  `recent.rows_text`, `recent.records[*].offset_s`, `recent.omitted`, `recent.dropped`,
  `recent.long_full_len`, `recent.long_row_len`, `recent.unknown_text`, `rule.*`, `header.*`,
  `tones.*`, `pad.titles`, `pad.waits`, `pad.urls`, `pad.spans`, `pad.title_pen`, `loose_line`,
  `recent_heading`) — never retyped and never hand-counted. A rendered position or width is
  asserted only on the text the widget actually produces.
- The layer-0 tests reach `taskboard.app` lazily (`importlib.import_module` + `getattr` inside the
  test body). On base, `pad_highlights`, `age_label`, `recent_rows` and `head_counts` do not exist
  and `capture_head` still takes three arguments, so those TCs FAIL there with
  `taskboard.app.<name> missing (not built yet)` (TC-5832..5836, TC-5849, TC-5850, TC-5859 and
  the layer-0 halves of 5843..5848, 5855, 5856 and 5858). Every pilot TC runs RED there:
  the base rail ends `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days`, the base head reads
  `CAPTURE  <n> notes · suggestions read every board`, `alt+r` is bound nowhere and the base pad
  has no `pad.*` styles.
- The ages are tested twice: at layer 0 over `age_label(at, now)` with the example `at` and the
  frozen `now`, which is what pins the boundaries (90 s, 150 s, 3 570 s, 5 400 s, 1 day); through
  the pilot on the rail's rows, whose stamps are built `now − offset_s` from the same file, so the
  elapsed test time never moves a bucket. The keep window's kept half (TC-5830, TC-5838) needs no
  fudge: the clock is frozen at the example's `now`, so a record at exactly 604 800 s is kept and
  read as `7 days` both at layer 0 and through the pilot.
- The block's fixture: `Casa`, a board carrying the five example projects (ids `p-portal`,
  `p-ingest`, `p-huerta`, `p-coche`, `p-reforma`, colours as the round-2 design gives them,
  `prototypes/capture_pad/common.py:116-148`), tasks `t-0` … `t-6` with the example titles (plus
  the `Old one` / `Newer` pair TC-5839's cursor needs), and the store written with
  `fx.write_store(home, pad=…, dumped=[fx.entry(…, at=at_of(offset_s), task=…, board=…) for …])`
  in the example's record order (oldest first, `inbox.py:629`). The rows are asserted on the rail
  the product paints; the `projects` mapping `recent_rows` takes is not pinned by
  `interfaces.md`, so only the hostile-title call goes to layer 0, with `{}`.
- The `AddedList` cursor (TC-5839, TC-5841, TC-5842) is driven by the real key: `n` opens the
  capture view, `alt+r` pushes the list. TC-5842's two alternatives seed the filing's task as
  archived (so `added_order` hides it, `views.py:10043`) and deleted (a `task` id no board holds).
  The tests drive the key and never the constructor, so on base they are RED at the key press,
  not at an import.
- The pad's TCs read the painted result — foreground from `fx.painted` (as TC-4631 does,
  `tests/test_capture_view.py:1988`) and bold/underline from the pad's rendered line's segment
  styles (a local `_segments` helper, the shape `tests/test_colour_pens.py:946-948` reads) — and
  the span map where the requirement names it: TC-5846's divider row (`pad._highlights` has no
  entry), TC-5849, which is layer 0 over `pad_highlights` for the 2 001-cell line and the 120-row
  cap, and TC-5844's fourth alternative, which is layer 0 over `pad_highlights` for `wait` and
  `wait:`. TC-5843's fifth and sixth alternatives and TC-5848's third read
  `pad.title_pen`: R-E1-47's pen on a first line is bold and keeps its hue, and no cell of that
  row is bright. TC-5844's third, TC-5845's fifth and TC-5848's sixth read the non-ASCII pad
  (R-E3-2: every highlight threshold has one); TC-5848's fourth and fifth read `pad.pen_url` and
  `pad.pen_wait` (R-E3-9: a pen's cells survive beside a URL and the wait tone).
- The append rows (TC-5828's fourth and fifth alternatives) are asserted on the rail with a record
  whose `text` is deliberately not its `title` (I-D2-1, E3-incD4-8), so a build that reads the
  note's title fails them.
- The hostile store (TC-5827's eighth alternative) seeds a title of 2 MB with newlines; the case is
  read at layer 0 through `recent_rows([record], {}, now)` (no readable project, so the record's own
  text stands in), whose `title` must be `recent.hostile.row_title` — `recent.hostile.row_title_len`
  cells, no newline — and through the pilot, where the block holds `recent.hostile.rows` row(s) and
  no newline (E3-incD4-11).
- The started note (TC-5855's fourth and TC-5859's third alternatives) is layer 0 over
  `head_counts` with the rail notes `_paint` builds plus the started note's (no title, no chosen
  option), so `N` is `note_count` and `L` gains one (R-E3-10).
- The divider's "out of the highlight map" (TC-5846) is the shipped rule LLR-4402.18:
  `pad._highlights` has no entry for any row whose line is a `____` divider (the pad's own lines are
  scanned for them, no position is typed), as `tests/test_capture_view.py:678` asserts for row 1
  today. The pad's new spans must not add one.
- The header's tones (TC-5856) are read at layer 0 from `capture_head(*counts, unread, width)`'s own
  spans at each count phrase's position (`head.plain.index("6 to file")`), and through the pilot from
  the painted head row with each phrase's span found by `re.search(r"(\d+) to file", head)`, so no
  cell position is typed.
- TC-5849's third alternative measures the repaint at 99x30 (the narrow layout): the pad's 2 000-line
  highlight pass is what the measurement is about, and the wide layout's 1 000 rail-note rows would
  dominate it. The median of three single-character insertions must be under 250 ms.
- TC-5839's fixture: a board whose task `Old one` carries `created="2026-01-01T09:00:00"` and
  whose task `Newer` carries `created="2026-02-01T09:00:00"`; the store's newest kept filing
  names `Old one`. The list, opened newest-added-first, puts `Newer` on its first row, so the
  cursor's row is the assertion's whole point. `↵` then opens `Old one` on its board
  (`open_on_board`, shipped), proving the "jump to it" of US-5504.
- TC-5857 (the recount) types: `alt+l` after the fourth note and then a fifth note's text; the
  header must read `header.recount`. On base the head never changes after mount for these
  fixtures' counts (it is repainted but the old text has no state counts), so the NC is the
  stale-count mutant, not a base failure.
- Every test that asserts "no X" also asserts the positive half (the row's other cells, the
  other rows), so a blank or absent rail cannot pass it: TC-5822 checks the rule's cells are
  dim *and* `recent`'s; TC-5824 checks the rows are there; TC-5837 checks the notes are there.

## Open gaps

- GREEN was not run here: this tree is the base tree, and the slice lands in another worktree. The
  layer-0 TCs were checked against the rules in `compute_examples.py`, and the whole pad layer
  (TC-5843..5850, AT-5534) was checked against a throwaway, deleted shim (`pad_highlights` + the four
  `pad.*` styles) that is NOT in this tree — every one of them passed against it. The recent block,
  the header and `alt+r` were not exercised against any build; they are RED on base and await the
  implementer's GREEN.
- Five shipped tests pin the superseded text and must be re-baselined (never weakened) by the
  implementer, in this increment (R-E1-46):
  - `tests/test_capture_view.py:330-331` (`test_TC_4409_the_head_row_counts_the_notes`,
    LLR-4401.9's head) and `:2060`, `:2068` (`test_AT_4401_type_divide_and_close_a_pad`) — the new
    head is LLR-5538.1's; the suffix ` · <U> board not read` stays (`test_TC_4480...`,
    `tests/test_capture_view.py:816`, still green);
  - `tests/test_capture_view.py:356` (`test_TC_4410_the_key_row_names_every_pad_key`'s literal key
    row at 80x24) — `CAPTURE_KEYS` gains `alt+r recent` (LLR-5535.2), so the literal row and its
    word list move;
  - `tests/test_capture_view.py:1764-1775` (`test_TC_4553_the_wide_rail_counts_the_kept_dumps`,
    LLR-4405.13's `✓ dumped 2` line) — superseded by LLR-5531.4.
- incD3's head assertions are re-baselined by this increment too (E3-incD4-7), never weakened:
  `tests/test_capture_wait.py:409-421` (`test_TC_5794_the_header_counts_waiting`, the `head.one` /
  `head.two` / `head.none` values), `tests/test_capture_wait_app.py:203` (AT-5521) and `:290`
  (AT-5525) — their head is LLR-5538.1's four counts, and `capture_head`'s signature is re-ordered
  from incD3's `(count, unread, width, waiting=0)` to `(notes, to_file, waiting, loose, unread,
  width)`, so a keyword call in those tests is updated.
- `tests/test_capture_view.py:1996-2007` (`test_TC_4631_the_pad_colours_spans_live`) needs NO
  re-baselining: its pen sits on a note's first line, and R-E1-47 keeps that pen's hue there with
  the line bold (LLR-5536.1, LLR-5536.6), so the blue cell it asserts stays blue. The new
  `pad.title_pen` alternatives draw the same case beside it, with no bright cell.
- The rail's `why` words change from `mut` to `dim` (LLR-5537.2). No shipped test asserts that
  hue (`grep` over the capture tests finds `#8b98a5` nowhere), so nothing else moves.
- `tests/test_view_survival.py` and the colour-budget tests do not read the pad's highlight names;
  the new `pad.*` styles are registered in the pad's own theme, so the global colour budget
  (`test_colour_budget*.py`) is untouched. If a law guard scans theme names, the implementer must
  run it and report — not weaken it.
