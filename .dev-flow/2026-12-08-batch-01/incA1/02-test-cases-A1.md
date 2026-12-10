# Test cases — group A1 (taskboard/app.py, taskboard/views.py) — Inc A1, the performance floor

One row per alternative of a requirement: `<requirement id>/<n> | example id | test name | full or partial`.
The tests are `tests/test_perf_floor.py`. Every expected value is computed in the test (widths through
`views.vis`, packet columns and today-rule glyphs read out of the painted text, the byte-identity oracle
re-rendered with the memo cold); nothing is typed by hand.

| requirement | example | test | verdict |
|---|---|---|---|
| HLR-5001/1 | TC-5101 | test_TC_5101_the_tick_updates_the_ribbon_clock_once | full |
| HLR-5002/1 | TC-5111 | test_TC_5111_presence_is_renewed_on_every_thirtieth_tick | full |
| HLR-5003/1 | TC-5121 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[3-gantt] | full |
| HLR-5003/2 | TC-5122 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[1-swimlanes] | full |
| HLR-5003/3 | TC-5123 | test_TC_5123_each_selection_key_renders_exactly_once | full |
| HLR-5003/4 | TC-5124 | test_TC_5124_the_tick_renders_once_when_the_date_changes | full |
| HLR-5004/1 | TC-5131 | test_TC_5131_every_render_receives_the_same_tick | full |
| HLR-5004/2 | TC-5132 | test_TC_5132_the_packet_and_the_today_rule_do_not_move | full |
| HLR-5005/1 | TC-5141 | test_TC_5141_the_pointer_neither_repaints_nor_highlights[3-gantt] | full |
| HLR-5006/1 | TC-5151 | test_TC_5151_a_drag_selects_nothing | partial |
| HLR-5007/1 | TC-5161 | test_TC_5161_the_row_memo_never_grows_past_the_bound | full |
| HLR-5007/2 | TC-5162 | test_TC_5162_the_row_memo_evicts_the_least_recently_used | full |
| HLR-5008/1 | TC-5171 | test_TC_5171_pad_is_byte_identical_to_the_unmemoized_pad | full |
| HLR-5008/2 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width | partial |
| HLR-5008/3 | AT-5005 | test_AT_5005_every_view_frame_equals_the_memo_bypassed_frame | partial |
| LLR-5001.1/1 | TC-5101 | test_TC_5101_the_tick_updates_the_ribbon_clock_once | full |
| LLR-5001.1/2 | TC-5101 | test_TC_5101_the_tick_updates_the_ribbon_clock_once | full |
| LLR-5002.1/1 | TC-5111 | test_TC_5111_presence_is_renewed_on_every_thirtieth_tick | full |
| LLR-5002.1/2 | TC-5111 | test_TC_5111_presence_is_renewed_on_every_thirtieth_tick | full |
| LLR-5003.1/1 | TC-5121 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[3-gantt] | full |
| LLR-5003.1/2 | TC-5121 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[3-gantt] | full |
| LLR-5003.2/1 | TC-5122 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[1-swimlanes] | full |
| LLR-5003.2/2 | TC-5122 | test_TC_5121_5122_the_tick_renders_nothing_on_gantt_and_lanes[1-swimlanes] | full |
| LLR-5003.3/1 | TC-5123 | test_TC_5123_each_selection_key_renders_exactly_once | full |
| LLR-5003.3/2 | TC-5123 | test_TC_5123_each_selection_key_renders_exactly_once | full |
| LLR-5003.3/3 | TC-5123 | test_TC_5123_each_selection_key_renders_exactly_once | full |
| LLR-5003.4/1 | TC-5124 | test_TC_5124_the_tick_renders_once_when_the_date_changes | full |
| LLR-5003.4/2 | TC-5124 | test_TC_5124_the_tick_renders_once_when_the_date_changes | full |
| LLR-5004.1/1 | TC-5131 | test_TC_5131_every_render_receives_the_same_tick | full |
| LLR-5004.1/2 | TC-5131 | test_TC_5131_every_render_receives_the_same_tick | full |
| LLR-5004.2/1 | TC-5132 | test_TC_5132_the_packet_and_the_today_rule_do_not_move | full |
| LLR-5004.2/2 | TC-5132 | test_TC_5132_the_packet_and_the_today_rule_do_not_move | full |
| LLR-5005.1/1 | TC-5141 | test_TC_5141_the_pointer_neither_repaints_nor_highlights[3-gantt] | full |
| LLR-5005.1/2 | TC-5141 | test_TC_5141_the_pointer_neither_repaints_nor_highlights[1-swimlanes] | full |
| LLR-5005.1/3 | TC-5141 | test_TC_5141_the_pointer_neither_repaints_nor_highlights[4-kanban] | full |
| LLR-5006.1/1 | TC-5151 | test_TC_5151_a_drag_selects_nothing | full |
| LLR-5006.1/2 | TC-5151 | test_TC_5151_a_drag_selects_nothing | partial |
| LLR-5006.1/3 | TC-5151 | test_TC_5151_a_drag_selects_nothing | full |
| LLR-5007.1/1 | TC-5161 | test_TC_5161_the_row_memo_never_grows_past_the_bound | full |
| LLR-5007.1/2 | TC-5161 | test_TC_5161_the_row_memo_never_grows_past_the_bound | full |
| LLR-5007.1/3 | TC-5161 | test_TC_5161_the_row_memo_never_grows_past_the_bound | full |
| LLR-5007.2/1 | TC-5162 | test_TC_5162_the_row_memo_evicts_the_least_recently_used | full |
| LLR-5007.2/2 | TC-5162 | test_TC_5162_the_row_memo_evicts_the_least_recently_used | full |
| LLR-5007.2/3 | TC-5162 | test_TC_5162_the_row_memo_evicts_the_least_recently_used | full |
| LLR-5008.1/1 | TC-5171 | test_TC_5171_pad_is_byte_identical_to_the_unmemoized_pad | full |
| LLR-5008.1/2 | TC-5171 | test_TC_5171_pad_is_byte_identical_to_the_unmemoized_pad | full |
| LLR-5008.1/3 | TC-5171 | test_TC_5171_pad_is_byte_identical_to_the_unmemoized_pad | full |
| LLR-5008.2/1 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[a]b[/]] | full |
| LLR-5008.2/2 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[[@click=app.quit]x] | full |
| LLR-5008.2/3 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[\] | full |
| LLR-5008.2/4 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[x\] | full |
| LLR-5008.2/5 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[a\[b]] | full |
| LLR-5008.2/6 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[日本語のタイトル] | full |
| LLR-5008.2/7 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[ctl\x07char] | partial |
| LLR-5008.2/8 | TC-5172 | test_TC_5172_hostile_titles_stay_literal_and_exact_width[LLLL…] | full |

## What each alternative asserts

- **LLR-5001.1/1** 60 fired ticks → 60 `Ribbon.update_clock` calls. **/2** the ribbon's painted text across
  two consecutive ticks differs only in its `HH:MM:SS` field (clock frozen one second per tick).
- **LLR-5002.1/1** marker set and `renew` falsy → `announce` at ticks 30 and 60 only. **/2** no marker → no
  `announce` and no `renew`.
- **LLR-5003.1/1, .2/1** 60 ticks → `render_view` call-count delta 0. **/2** the `#board` text is
  byte-identical before and after.
- **LLR-5003.3/1..3** `↓`, `↑` and `j` each make exactly one `render_view` call (the cursor is stepped into
  range first, because a cursor key at the end of its column is a no-op by design).
- **LLR-5003.4/1** the tick whose patched calendar date differs from the date of the last board render makes
  exactly one `render_view` call. **/2** the later ticks of that same date make zero (the `date` seam is
  patched to a rolling clock and stepped across midnight between the two arms).
- **LLR-5004.1/1** the `tick` kwarg of the render at start and of the render after five ticks and a key are
  equal. **/2** that value is the named `_RENDER_TICK`, pinned to 0 (R-A1-1).
- **LLR-5004.2/1** the set of `▬` packet columns is identical across five key-driven refreshes interleaved
  with ticks. **/2** the lanes today-rule glyphs are identical across the same five refreshes.
- **LLR-5005.1/1** the mounted board's `auto_links` is False (the gantt instance). **/2** a pointer sweep
  that crosses a task's link region paints no board line and asks for no repaint (the lanes instance). **/3**
  no link is highlighted and the painted lines are unchanged (the kanban instance). The sweep is parametrized
  over the gantt, the lanes and the kanban (R-E5-4); the sweep is asserted to have landed on the board and
  on a link in each.
- **LLR-5006.1/1** the mounted board's `ALLOW_SELECT` is False. **/2** after mouse-down, drag and mouse-up
  the screen holds no selection. **/3** the painted lines are unchanged — no reverse video.
- **LLR-5007.1/1..3** three batches of 900 distinct rows; after each, every row-measurement memo holds
  1..`_STRIP_CACHE_MAX` entries. **LLR-5007.2/1** the re-touched oldest entry is still cached. **/2** the
  next-oldest is the one evicted. **/3** the memo is still within the bound.
- **LLR-5008.1/1..3** `_pad(row, w)` equals base's `row + " " * max(0, w - vis(_strip(row)))` and measures
  exactly `w` cells, at 48, 68 and 96 columns, over rows the product itself composes.
- **LLR-5008.2/1..8** each hostile title: no exception, every row exactly the view width, the title drawn as
  literal text (or its own `…` cut), and the frame byte-identical to the same render with the memo cold.
- **HLR-5008/3 (AT-5005)** for each of the ten views, the frame rendered with the row-measurement memos
  bypassed (`_strip`/`_pad_width` `__wrapped__`) is byte-identical — plain and markup — to the frame
  rendered with the memos warm (rendered twice, the second kept).

## The partial rows

- **LLR-5006.1/2 — "no `Selected` event posted".** Textual 8.2.8 posts `events.TextSelected` on EVERY
  mouse-up, with or without a selection (measured: 1 event on the changed tree, where `ALLOW_SELECT` is
  False). No implementation can satisfy the clause as written, so the test asserts the product observable
  it stands for — no selection state, nothing painted — and the row stays partial until the requirement is
  reworded.
- **LLR-5008.2/7 — the control-character title.** The renderer drops C0 control bytes (`ctl\x07char` paints
  as `ctlchar`), and `Board.load` strips them at the file door anyway, so "the plain text holds the title
  literally" cannot hold for this arm. The test asserts the sanitised title is drawn literally, plus the
  width law and the byte-identity with the cold-memo render; the literal clause itself is not assertable.
- **HLR-5008/3 (AT-5005) — no frozen base oracle.** The test compares the frame rendered with the memos
  bypassed against the frame rendered with the memos warm, so a memo that mismeasures a row reds it; but it
  does not capture a `2050ec4` oracle, because incA2 changes three of the frames on purpose and would
  re-baseline it at once. Base byte-identity across the batch rests on this test plus the pre-existing
  golden-frame and width-law suites (R-E5-1).
