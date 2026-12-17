# Test cases — incD3, waiting (`alt+w`) on the capture pad (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5503 · HLR-5521..5526 · LLR-5521.1–5526.2 ·
AT-5521..5527).

Tests: `tests/test_capture_wait.py` (every TC, both layers — layer 0 over
`taskboard.inbox.wait_target`, `taskboard.inbox.wait_of`, `taskboard.inbox.wait_key`,
`taskboard.inbox.wait_since_label`, `taskboard.inbox.Inbox`, `taskboard.inbox.dump_note`,
`taskboard.inbox._unchanged`, `taskboard.inbox.undo_dump`, `taskboard.inbox.append_note` and
`taskboard.inbox.undo_append`, plus the key-driven TCs through Textual's pilot) and
`tests/test_capture_wait_app.py` (the seven black-box ATs, real keys on `TaskboardApp`).

The two files reuse `tests/capture_fixture.py` (`fx.build_f`, `fx.build_s`, `fx.write_store`,
`fx.read_store`, `fx.open_capture`, `fx.cursor_to`, `fx.press`, `fx.post_key`, `fx.type_text`,
`fx.pad_of`, `fx.head`, `fx.keys_row`, `fx.rail_lines`, `fx.painted`, `fx.notified`) and carry a
local `capture()` context manager copied from `tests/test_capture_view.py:62-77` (fixture F on
disk, the store written before the app starts, the app opened, `escape` off the home, `n`).

Every expected date, day count, rail label and cut row is read from
`incD3/examples/examples.json` (produced by `examples/compute_examples.py`); none is retyped by
hand. TODAY is the requirements' fixed Friday 2026-12-11 (`examples.json` `today`), frozen in
`taskboard.app` and `taskboard.inbox` by replacing each module's `datetime` with a `datetime`
subclass whose `now()` is `2026-12-11T12:00` (the same shape `tests/test_all_agenda.py:26-43`
uses to freeze `date`).

Layer split: `wait_target`/`wait_of`/`wait_key` (the reading and the store key),
`wait_since_label` (the date arithmetic, E3-incD3-3), `Inbox.load`/`Inbox.write_pad` (the store),
`dump_note` (the blocked task) and `_unchanged`/`undo_dump`/`append_note`/`undo_append` (the undo)
are tested at layer 0; `alt+w`, the rail, the header, the notices and the board file are app
behaviour driven through the pilot. The seams are reached LAZILY inside each test body (`fx.inbox()`
+ `fx.need(inbox, "wait_target")`, `fx.need(inbox, "wait_of")`, `fx.need(inbox, "wait_key")`,
`fx.need(inbox, "wait_since_label")`, `fx.need(inbox, "_unchanged")`), so both files collect on the
base tree and each test fails RED on its own there with a `… missing (not built yet)` message — no
collection error. Every other test whose behaviour exists on base fails RED for the base's own
reason — `Inbox.load` keeps no `wait_seen`, `dump_note` creates the task with `blocked` off,
`_unchanged` compares `blocked` at its default, the rail draws the destination line for a waiting
note, the header holds no `waiting`, and `CaptureView.BINDINGS` has no `alt+w`. Three tests are
GREEN on the base by design: TC-5790 (the key row is a guard — it asserts `CAPTURE_KEYS` did not
grow), TC-5808 (a non-waiting note is `blocked` off, the base's default; its NC is setting the flag
on every note) and TC-5814[delete] (the gone path is incD2's, R-E3-5; only the archived arm is
incD3's RED here).

The `then →` rows in TC-5810, TC-5811, AT-5521 and AT-5526 are computed in the test from fixture
F's own options through `suggest_all` (the pad's mixed project+task list, I-D2-1) and the shipped
`hit_text`, then cut the way `rail_rows` cuts them. `examples.json` `then_row` is now regenerated
from the same mixed list (R-E5-5): N1 + `\nwait @maria` offers three rows — the open task
`Question bank`, the project `Eval harness` of board `Client A`, then the open task `Pilot rollout`
— so `then_row.hit`/`.cursor`/`.other`/`.next`/`.wrap` and `scores.n1_wait` name the rows the pad
draws, cut to the rail's 48 cells (`…` as the last cell of the two task rows). `then_row.new` (the
`+ new project` row) is unchanged.

`rail_lines` keeps a row's leading spaces and strips its trailing ones; the round-2 shots add one
cell of pane padding, so the expected row is `examples.json` `wait_row.plain` — three spaces before
`⧗` — not the four the shot file shows.

## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5521/1 | AT-5522 | test_AT_5522_alt_w_writes_the_wait_line | partial |
| HLR-5522/1 | AT-5522 | test_AT_5522_alt_w_writes_the_wait_line | partial |
| HLR-5523/1 | AT-5521 | test_AT_5521_the_waiting_note_in_the_rail_and_the_header | partial |
| HLR-5524/1 | AT-5523 | test_AT_5523_the_first_date_and_the_drop | partial |
| HLR-5524/2 | AT-5525 | test_AT_5525_a_hostile_store_reads_leniently | partial |
| HLR-5525/1 | AT-5524 | test_AT_5524_filing_creates_the_task_blocked | partial |
| HLR-5525/2 | AT-5526 | test_AT_5526_filing_to_an_existing_task_blocks_it | partial |
| HLR-5526/1 | AT-5527 | test_AT_5527_the_undo_of_a_waiting_filing | full |

## LLR rows — one per alternative of the requirement's threshold

LLR-5524.7/6–.7 name the two other date spellings `date.fromisoformat` accepts (E5-D3-2); they are
recorded from `examples.json` `date_forms` and no test drives them.

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5521.1/1 | TC-5781 | test_TC_5781_a_wait_line_is_recognised | full |
| LLR-5521.1/2 | TC-5781 | test_TC_5781_a_wait_line_is_recognised | full |
| LLR-5521.1/3 | TC-5781 | test_TC_5781_a_wait_line_is_recognised | full |
| LLR-5521.1/4 | TC-5781 | test_TC_5781_a_wait_line_is_recognised | full |
| LLR-5521.2/1 | TC-5782 | test_TC_5782_the_at_handle_is_who | full |
| LLR-5521.2/2 | TC-5782 | test_TC_5782_the_at_handle_is_who | full |
| LLR-5521.3/1 | TC-5783 | test_TC_5783_the_rest_is_who | full |
| LLR-5521.3/2 | TC-5783 | test_TC_5783_the_rest_is_who | full |
| LLR-5521.3/3 | TC-5783 | test_TC_5783_the_rest_is_who | full |
| LLR-5521.3/4 | TC-5783 | test_TC_5783_the_rest_is_who | full |
| LLR-5521.4/1 | TC-5784 | test_TC_5784_the_first_wait_line_wins | full |
| LLR-5521.4/2 | TC-5784 | test_TC_5784_the_first_wait_line_wins | full |
| LLR-5521.5/1 | TC-5785 | test_TC_5785_a_control_byte_is_dropped | full |
| LLR-5521.5/2 | TC-5785 | test_TC_5785_a_control_byte_is_dropped | full |
| LLR-5521.6/1 | TC-5809 | test_TC_5809_a_plain_line_is_not_a_wait_line | full |
| LLR-5521.6/2 | TC-5809 | test_TC_5809_a_plain_line_is_not_a_wait_line | full |
| LLR-5521.6/3 | TC-5809 | test_TC_5809_a_plain_line_is_not_a_wait_line | full |
| LLR-5521.6/4 | TC-5809 | test_TC_5809_a_plain_line_is_not_a_wait_line | full |
| LLR-5522.1/1 | TC-5786 | test_TC_5786_alt_w_appends_the_wait_line | full |
| LLR-5522.1/2 | TC-5786 | test_TC_5786_alt_w_appends_the_wait_line | full |
| LLR-5522.2/1 | TC-5787 | test_TC_5787_alt_w_on_a_waiting_note_refuses | full |
| LLR-5522.2/2 | TC-5787 | test_TC_5787_alt_w_on_a_waiting_note_refuses | full |
| LLR-5522.3/1 | TC-5788 | test_TC_5788_alt_w_is_inert_with_the_field_open | full |
| LLR-5522.4/1 | TC-5789 | test_TC_5789_alt_w_without_a_note_refuses | full |
| LLR-5522.4/2 | TC-5789 | test_TC_5789_alt_w_without_a_note_refuses | full |
| LLR-5522.5/1 | TC-5790 | test_TC_5790_the_key_row_is_unchanged | full |
| LLR-5523.1/1 | TC-5791 | test_TC_5791_the_waiting_rail_line | full |
| LLR-5523.1/2 | TC-5791 | test_TC_5791_the_waiting_rail_line | full |
| LLR-5523.2/1 | TC-5792 | test_TC_5792_the_waiting_line_is_soon | full |
| LLR-5523.2/2 | TC-5792 | test_TC_5792_the_waiting_line_is_soon | full |
| LLR-5523.3/1 | TC-5793 | test_TC_5793_no_destination_line_when_waiting | full |
| LLR-5523.3/2 | TC-5793 | test_TC_5793_no_destination_line_when_waiting | full |
| LLR-5523.4/1 | TC-5794 | test_TC_5794_the_header_counts_waiting | full |
| LLR-5523.4/2 | TC-5794 | test_TC_5794_the_header_counts_waiting | full |
| LLR-5523.4/3 | TC-5794 | test_TC_5794_the_header_counts_waiting | full |
| LLR-5523.5/1 | TC-5795 | test_TC_5795_a_wide_waiting_line_is_cut | full |
| LLR-5523.6/1 | TC-5810 | test_TC_5810_the_then_line_shows_the_destination | full |
| LLR-5523.6/2 | TC-5810 | test_TC_5810_the_then_line_shows_the_destination | full |
| LLR-5523.6/3 | TC-5810 | test_TC_5810_the_then_line_shows_the_destination | full |
| LLR-5523.7/1 | TC-5811 | test_TC_5811_alt_o_still_cycles_a_waiting_note | full |
| LLR-5523.7/2 | TC-5811 | test_TC_5811_alt_o_still_cycles_a_waiting_note | full |
| LLR-5524.1/1 | TC-5796 | test_TC_5796_the_first_seen_date_and_day_count | full |
| LLR-5524.1/2 | TC-5796 | test_TC_5796_the_first_seen_date_and_day_count | full |
| LLR-5524.1/3 | TC-5796 | test_TC_5796_the_first_seen_date_and_day_count | full |
| LLR-5524.1/4 | TC-5796 | test_TC_5796_the_first_seen_date_and_day_count | full |
| LLR-5524.2/1 | TC-5797 | test_TC_5797_today_is_recorded_once | full |
| LLR-5524.2/2 | TC-5797 | test_TC_5797_today_is_recorded_once | full |
| LLR-5524.2/3 | TC-5797 | test_TC_5797_today_is_recorded_once | full |
| LLR-5524.3/1 | TC-5798 | test_TC_5798_no_entry_reads_today | full |
| LLR-5524.3/2 | TC-5798 | test_TC_5798_no_entry_reads_today | full |
| LLR-5524.4/1 | TC-5799 | test_TC_5799_a_departed_note_loses_its_entry | full |
| LLR-5524.4/2 | TC-5799 | test_TC_5799_a_departed_note_loses_its_entry | full |
| LLR-5524.5/1 | TC-5801 | test_TC_5801_an_absent_map_holds_no_entry | full |
| LLR-5524.6/1 | TC-5802 | test_TC_5802_a_map_of_the_wrong_type_holds_no_entry | full |
| LLR-5524.6/2 | TC-5802 | test_TC_5802_a_map_of_the_wrong_type_holds_no_entry | full |
| LLR-5524.6/3 | TC-5802 | test_TC_5802_a_map_of_the_wrong_type_holds_no_entry | full |
| LLR-5524.7/1 | TC-5803 | test_TC_5803_a_bad_date_reads_today | full |
| LLR-5524.7/2 | TC-5803 | test_TC_5803_a_bad_date_reads_today | full |
| LLR-5524.7/3 | TC-5803 | test_TC_5803_a_bad_date_reads_today | full |
| LLR-5524.7/4 | TC-5803 | test_TC_5803_a_bad_date_reads_today | full |
| LLR-5524.7/5 | TC-5803 | test_TC_5803_a_bad_date_reads_today | full |
| LLR-5524.7/6 | `date_forms` | — (no test; recorded only, E5-D3-2) | partial |
| LLR-5524.7/7 | `date_forms` | — (no test; recorded only, E5-D3-2) | partial |
| LLR-5524.8/1 | TC-5804 | test_TC_5804_over_the_cap_holds_no_entry | full |
| LLR-5524.8/2 | TC-5804 | test_TC_5804_over_the_cap_holds_no_entry | full |
| LLR-5524.9/1 | TC-5805 | test_TC_5805_the_store_keeps_its_other_keys | full |
| LLR-5524.9/2 | TC-5805 | test_TC_5805_the_store_keeps_its_other_keys | full |
| LLR-5524.10/1 | TC-5812 | test_TC_5812_a_future_date_reads_today | full |
| LLR-5524.10/2 | TC-5812 | test_TC_5812_a_future_date_reads_today | full |
| LLR-5524.10/3 | TC-5812 | test_TC_5812_a_future_date_reads_today | full |
| LLR-5525.1/1 | TC-5806 | test_TC_5806_filing_creates_a_blocked_task | full |
| LLR-5525.1/2 | TC-5806 | test_TC_5806_filing_creates_a_blocked_task | full |
| LLR-5525.1/3 | TC-5806 | test_TC_5806_filing_creates_a_blocked_task | full |
| LLR-5525.2/1 | TC-5807 | test_TC_5807_filing_to_a_task_blocks_it | full |
| LLR-5525.3/1 | TC-5808 | test_TC_5808_a_plain_note_is_not_blocked | full |
| LLR-5525.4/1 | TC-5815 | test_TC_5815_undo_of_a_waiting_append_restores_blocked | full |
| LLR-5526.1/1 | TC-5813 | test_TC_5813_undo_of_a_waiting_filing | full |
| LLR-5526.1/2 | TC-5813 | test_TC_5813_undo_of_a_waiting_filing | full |
| LLR-5526.1/3 | TC-5813 | test_TC_5813_undo_of_a_waiting_filing | full |
| LLR-5526.2/1 | TC-5814 | test_TC_5814_undo_when_the_task_is_gone | full |
| LLR-5526.2/2 | TC-5814 | test_TC_5814_undo_when_the_task_is_gone | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5521/1 | HLR-5523, LLR-5523.1–.4, LLR-5523.6, LLR-5523.7 | test_AT_5521_the_waiting_note_in_the_rail_and_the_header | partial |
| AT-5522/1 | HLR-5521, HLR-5522, LLR-5521.1, LLR-5522.1, LLR-5522.2, LLR-5524.3 | test_AT_5522_alt_w_writes_the_wait_line | partial |
| AT-5523/1 | HLR-5524, LLR-5524.2, LLR-5524.4 | test_AT_5523_the_first_date_and_the_drop | partial |
| AT-5524/1 | HLR-5525, LLR-5525.1 | test_AT_5524_filing_creates_the_task_blocked | partial |
| AT-5525/1 | LLR-5524.6, LLR-5524.7, LLR-5524.8 | test_AT_5525_a_hostile_store_reads_leniently | partial |
| AT-5526/1 | HLR-5525, LLR-5525.2 | test_AT_5526_filing_to_an_existing_task_blocks_it | full |
| AT-5527/1 | HLR-5526, LLR-5526.1, LLR-5526.2 | test_AT_5527_the_undo_of_a_waiting_filing | full |

The five `partial` rows are the E5-D3-4 / E5-D3-3 re-marks: the alternative named is the one the AT
does not drive, and the TC that owns it is in the LLR table.

- AT-5521/1 presses `alt+o` once; the wrap after the last option is TC-5811's.
- AT-5522/1 never reads the key row (TC-5790) and does not drive the colon or mixed-case forms
  (`Wait: …`, `WAIT: …`; TC-5781/5782).
- AT-5523/1 asserts the record and the drop, not the lenient read (AT-5525) or a future date
  (TC-5812).
- AT-5524/1 files a note that scores `+ new project`, so "no project was added" is not asserted and
  the clause is dropped from the AT (E5-D3-3).
- AT-5525/1 runs `wait_seen` as `7`, one `"nope"` value and 1,001 entries; `[]` and `"x"` are
  TC-5802's, and the four bad date forms — including the number `12` — are TC-5803's.

## Notes on how the tests reach the behaviour

- TC-5781..5785 and TC-5809 are layer 0 over `taskboard.inbox.wait_target` (the line) and
  `taskboard.inbox.wait_of` (the note), reached through `fx.need(fx.inbox(), "wait_target")` and
  `fx.need(fx.inbox(), "wait_of")` inside the body, so both files collect on the base. Their inputs
  and expected `<who>` values are `examples.json` `who_examples` / `control_example`; a `null` `who`
  is "this line is not a wait line". TC-5781 is the positive direction (four lines that wait, the
  fourth `  wait @maria` with two leading spaces, R-E1-35) and TC-5809 the negative one (four lines
  that do not).
- TC-5791..5795 drive the rail and the header through the pilot. TC-5791, TC-5792 and TC-5795
  use the store pad `Confirmar el presupuesto\nwait @maria` plus a second, non-waiting note, so the
  cursor can sit off the waiting note: `wait_seen` maps the key to `2026-12-09`, and the rows are
  `examples.json` `wait_row.plain` / `wait_row.cursor`; `fx.painted(app)` checks the hexes (every
  cell from `⧗` to `)` is `#fbbf24`; the marker cell `▌` is `view.HEX["accent"]`). TC-5793 drives
  fixture F's `N1` + `\nwait @maria` (a note that scores a real destination on the mixed list) plus
  `N2`, which does not wait and keeps its `→ ` line, and splits the rail at its numbered title rows
  (`fx.rail_lines` truncates a title, so the block is found by position, not by title text); it
  asserts no line of the waiting note's block matches `^[ ▌]  → ` (the existing `arrow_rows`
  pattern, `tests/test_capture_view.py:88`). TC-5794 asserts the header equals `examples.json`
  `head.one` / `head.two` at 118x30, and that with no waiting note it equals `head.none` (no
  `waiting` token). TC-5795 uses `examples.json` `truncated_row.row` and its `rail_width` length.
- TC-5810 and TC-5811 drive the two rail lines a waiting note gains. TC-5810 reads the `then →`
  row after the `⧗` row (plain and cursor rows computed from fixture F's own `suggest_all` options
  through `hit_text`, every cell `#5b6675`, and no `why` line in the block) and, for a note that
  scores no project (`Confirmar el presupuesto\nwait @maria`), `examples.json` `then_row.new`;
  TC-5811 presses `alt+o` on the waiting note and asserts the pad's text is byte-identical and the
  row moves to the next computed destination, then wraps back after one press per option. Both use
  `fx.rail_lines(app)` and `fx.painted(app)`; `alt+o` is pressed with the pilot's own
  `press("alt+o")` (the key carries no alt character, as shipped).
- TC-5786..5789 press `alt+w` with `fx.post_key(pilot, "alt+w", "w")` — a real terminal delivers
  `Key("alt+w", "w")`, and the pilot's own `press("alt+w")` sends char `None` (the note on
  `tests/capture_fixture.py:331-339`). TC-5786 asserts the pad text and `fx.pad_of(app).cursor_location`;
  TC-5787 asserts the pad is byte-identical and `fx.notified(app, "This note already waits.")` is
  one notice; TC-5788 first asserts the pad's `BINDINGS` hold a priority `alt+w` (the base is RED
  there, not on the inertness), then opens the field with `alt+n`; TC-5789 uses an empty pad and the
  pad `____\nb` with the cursor on the divider row 0 (no note above it), and asserts
  `fx.notified(app, "No note under the cursor.")`.
- TC-5790 asserts `fx.keys_row(app) == keymap.key_line(app_module.CAPTURE_KEYS, 116).plain` at
  118x30 and `"alt+w" not in fx.keys_row(app)` (the shipped nine entries; the existing TC-4410
  keeps passing because `CAPTURE_KEYS` is untouched).
- TC-5796 and TC-5812 are layer 0 over `wait_since_label` with the example dates; TC-5798 is the
  same label plus one pilot run with no `wait_seen`, asserting the `⧗` row equals
  `examples.json` `wait_label[@maria|today]`. The store tests (TC-5797, TC-5799, TC-5801..5805) go
  through `taskboard.inbox.Inbox`: `fx.write_store(…, raw=…)` writes the exact bytes (a `wait_seen`
  of the wrong type, a bad date, 1,001 entries) — the base helper has no `wait_seen` keyword, so the
  tester passes `raw=json.dumps({...})` — `Inbox.load(home / "inbox.json")` reads it, and the test
  asserts the entry map the `Inbox` holds and the label the date yields.
  TC-5797 drives `Inbox.write_pad` with a pad holding a waiting note and asserts the file's
  `wait_seen` equals `examples.json` `store_example`, then writes again with an entry already
  `2026-12-09` and asserts it is kept (the "first date" rule), then writes the two notes whose title
  line is a wait line (`wait @maria\nmañana`, `wait @maria\nluego`) and asserts one entry under the
  shared key `wait @maria\nwait @maria` (`examples.json` `wait_keys`) — the accepted collision.
  TC-5799 writes two waiting notes, then writes the pad without the first and asserts the file holds
  only the second's key. TC-5805 writes a store holding a pad, one dumped entry and
  `divider_notice: true`, then a pad write, and asserts `version`, the dumped entry and the notice
  round-trip and `wait_seen` is added. TC-5804 builds the two maps of 1,001 and 1,000 entries in the
  test (`examples.json` `wait_seen_max` = 1000; never by 1,000 keypresses).
- TC-5806 and TC-5808 are layer 0 over `taskboard.inbox.dump_note` on fixture S (`fx.build_s`): a
  `DumpTarget` on `S/a/board.json` with `live=None`, one note, then the board's task record read
  back (`fx.tasks_of`) — `"blocked": true` with the wait line in `notes` for the waiting note,
  `"blocked": false` with no `wait` line for the plain one. TC-5806's third alternative files
  `wait @maria\nmañana` and asserts `title` `wait @maria` with `notes` `mañana`, once
  (`examples.json` `filing[2]`, R-E1-36). The task's `blocked` round-trips because `models.Task`
  carries it (`models.py:976`) and `_to_dict` writes every field (`models.py:1176`).
- TC-5813 and TC-5814 are layer 0 over `taskboard.inbox.undo_dump` (and `_unchanged` directly):
  TC-5813 dumps `filing[0]` into fixture S's `Eval harness`, reads the record (it holds
  `"blocked_before": false`, after `images`), then asserts the unchanged check with the record
  (true), with the field removed and the task blocked (false, the shipped expectation), and with a
  pre-field record and an unblocked task (true, R-E3-3) — then undoes → state `undone`, the board
  holds no such task, and the note text returns. TC-5814 undoes after the task was deleted and, in a
  second parametrised run, archived: state `gone`, and the record still names the title the app's
  R-E1-31 wording uses (asserted through the pilot in AT-5527; the wording itself is incD2's,
  R-E3-5).
- TC-5807 and TC-5815 drive incD2's append path at layer 0 (`inbox.append_note` on fixture F's open
  `Question bank`): the task reads `blocked` true and the record `blocked_before` false; the undo
  restores the flag and the notes. On the base the append exists but never sets the flag, so both
  are RED there; AT-5526 drives the same path through `alt+d` and `alt+u`. TC-5807 also asserts no
  task was added; TC-5815 that none of the appended lines is left after the undo
  (LLR-5525.2/.4, R-E3-4).
- The store's `wait_seen` is read and written by `Inbox.load`/`Inbox.write_pad`, so the tests never
  need the app to inspect the map; AT-5523 asserts the same file-level effect through the 1.0 s
  debounce (`await pilot.pause(1.3)`).

## Open gaps

- GREEN was not run here: this worktree is the base (`770eb64`); the slice lands in the increment's
  worktree. The layer-0 expectations were checked against `examples/compute_examples.py`'s run and
  the tests' own computed rows, not against an implementation. Three tests are GREEN on the base by
  design (see the layer-split note): TC-5790, TC-5808 and TC-5814[delete].
- `examples.json` `then_row` is now computed with the pad's mixed list (`suggest_all`, I-D2-1,
  R-E5-5): three rows for N1 + `\nwait @maria`, its `options`, `kinds`, `hit`, `cursor`, `other`,
  `next` and `wrap` the rows the pad draws and `scores.n1_wait` the same three destinations. TC-5810,
  TC-5811, AT-5521 and AT-5526 still build every `then →` row from fixture F's own options, so they
  do not depend on the example file.
- AT-5523, AT-5524 and AT-5527 use notes that score no project (`filing[0..2]` and the Course note's
  alternatives are `+ new project`), so the shipped `alt+d` opens the project-name field; the ATs
  type a name and `enter` to complete the dump (`file_current`). AT-5524 therefore makes no
  "no project was added" claim (E5-D3-3: the clause is dropped from the AT). AT-5527 files a
  waiting note that scores Course's `Module 4 · Volumes` directly.
- The **archived** arm of LLR-5526.2 is RED on the base and is not in §6's slice list: the base's
  `_undo_open`/`_undo_other` treat only a missing task as `gone`, while `_unchanged` sees an
  archived task as `changed`. The test asserts the requirement; the implementation must add the
  `archived` check to the undo path (or the requirement needs a ruling).
- `test_TC_4583` (`tests/test_inbox_store.py:783-793`) was re-baselined by **incD2** at `c7ecc56`,
  before this increment's base (it is an ancestor of `f993f0f`), for the record's `kind`: its nine
  keys are `at, kind, text, task, title, board, project, new_project, images`
  (`[str,str,str,str,str,str,str,bool,list]`, the function name left as `…eight_fields…`). incD3's
  diff has no store test, and a plain dump's `entry_for` returns exactly those nine:
  `blocked_before` is written only when `wait_of(note)` is not None (E5-D3-5, R-E3-3), so a waiting
  note's record is the ten keys of `examples.json` `undo_entry`. `DUMPED`'s written order is the
  shipped eight with `kind` second, then the batch's optional `urls`, `appended` and
  `blocked_before`, each only when present.
- `examples.json` `undo_entry` now reproduces (`E5-D3-7`): incD2's `entry_for` writes `"kind":
  "dump"`, and the file had predated it, so the regenerated example carries the ten keys shown
  above. TC-5813 asserts the record's `blocked_before` and the undo outcome, not `kind`; the file
  is evidence for the record's shape, not a pin on it.
- The existing capture tests pin two outputs incD3 touches: `tests/test_capture_view.py:687-697`
  (`RAIL_123`, the rail's rows for three non-waiting notes) and `:325-348` (TC-4409's header,
  TC-4410's key row). LLR-5523.1/.4 leave both unchanged for a pad with no waiting note (`RAIL_123`
  keeps its `→`/`why` lines and the header keeps `CAPTURE  3 notes · suggestions read every
  board`), so they stay green; only the `capture_head` signature (a defaulted waiting parameter)
  and the `RailNote` field need care. LLR-5523.4 shows the token only when W > 0 (R-E1-33), so
  TC-4409's header, with no waiting note, is unchanged; incD4's four-count header (R-E1-18) is
  that increment's change, not this one's.
- Two shipped pins that this increment's *behaviour* reaches are not re-baselined here:
  `tests/test_capture_view.py:1696-1705` (the old `<title> is no longer on <board>` gone notice) is
  re-baselined in incD2, which owns every undo path and R-E1-31's wording (R-E3-5); and
  `head_counts(rail_notes)`' inability to reproduce the header's N (`pad "a\n____\n"` counts 2
  notes, one rail note) is E3-incD3-12 — I-D4-1's, pinned before either, and returned to the
  conductor for incD4 (§9 of the requirements).
- `tests/test_capture_view.py:655-669` (TC-4447) scans every `BINDINGS` entry for `alt+enter`; the
  new `alt+w` binding does not collide and needs no change there.
- TC-5803 carries the four bad date values (`"2026-13-40"`, `"9 Dec"`, `12`, `"2026-12-11T09:00"`);
  the two other spellings `date.fromisoformat` accepts on Python 3.14 — `20261128` and
  `2026-W48-6`, both 2026-11-28 — are recorded in `examples.json` `date_forms` and in LLR-5524.7,
  and no test drives them (E5-D3-2: this now describes the code; the strict form is backlog).
- The `wait_seen` cap is the reader's: `Inbox._parse` reads more than 1,000 entries as `{}`
  (TC-5804), while `write_pad` caps nothing — a pad of 1,001 waiting notes writes a map the next
  load reads empty, and a waiting pad's stored key doubles its text (E5-D3-8, backlog in the
  requirements' §9). No test drives the writer's size.
- The Windows check (R-E1-2) is a manual item for the batch end: `alt+w` is a plain Textual key,
  delivered by Windows Terminal as `Key("alt+w", "w")`; the ATs post that same event.
