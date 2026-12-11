# Requirements — taskboard — incC2, the counters setting (batch 2026-12-11-batch-01)

E1 rulings: `.dev-flow/2026-12-11-batch-01/00-e1-rulings.md` (R-E1-8..13)

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5402, HLR-5411..5416, LLR-5411.n..5416.n, AT-5411..5414.
> - Test cases: LLR-541k.n → TC-(5540 + 10·(k−1) + n), so LLR-5411.n → TC-554n,
>   LLR-5416.n → TC-559n.
>
> Base: the batch branch after incC1 is merged — incC2 adds one row to the Setup calendar
> section incC1 builds (R-E1-3 row 5) and makes every relative-day counter on screen follow the
> board's counter unit. Commission: `COMMISSION.md` (incC2); the owner's note, verbatim:
> «Tengamos días calendario por default en los contadores, en "settings" tengamos la opción de
> usar días hábiles y días hábiles junto con días feriados.»

## 1. Scope

**In:**
- The `settings["calendar"]["counters"]` setting and its lenient reader.
- One `counters` row in the Setup calendar section, cycled with `space`.
- Every relative-day counter listed in R-E1-9 following the unit (calendar days, working days,
  or working days with holidays off).
- The `wd` unit (R-E1-10) and the working-day count (R-E1-11).
- The calendar each mode counts with (R-E1-12) and the cost floor (R-E1-13).

**Not in (R-E1-9):**
- Axis scales and ruler labels (they paint dates, never a count).
- Bucket and urgency thresholds (they classify and paint no count).
- The home screen's `opened Nd ago` (a board's age).
- The plan-finish texts (already `wd` since incB3).
- The reports and exports (`report*.py`), which stay in calendar days.
- Per-step calendars (incC3) and typed-date echo/hints (incC4).

**Definitions.**
- *Counter unit:* one of `calendar` (calendar days, the default), `workdays` (working days,
  Monday to Friday), `workdays_holidays` (working days with the calendar's holidays also off).
- *A counter:* a relative-day token painted for a task — a due counter (`-2d`, `+5d`,
  `due +3d`, `in 4d`, `▲2d`, `Nd late`) or an age counter (`·Nd`, `Nd ago`, `done Nd ago`).
- *The gap rule (R-E1-11):* in a working-day mode a counter is
  `workdays_between(back(a), back(b), cal)`, `back` = `last_workday_on_or_before`. For a due,
  `a` is today and `b` is the due, and a count of 0 paints `today`; for an age, `a` is the phase
  stamp and `b` is today, and the count is never negative.
- *`workdays` calendar (R-E1-12):* `Calendar()`, weekends only, no holidays.
- *`workdays_holidays` calendar (R-E1-12):* `task_calendar(board, task)` — the board's calendar
  before incC3, the step's after incC3.

The counter sites, verified at file:line on the batch branch (base `d8126ff`):

| # | site (R-E1-9) | file:line | literal today | follows? |
|---|---|---|---|---|
| 1 | `reldue_token` (agenda, kanban cards) | `views.py:536` | `-2d` / `today` / `+5d` | yes |
| 2 | `date_chip` (focus) | `views.py:613` | `Dec 14 +3d` / `Dec 8 -2d` / `Dec 11 today` | yes |
| 3 | card age (kanban/lanes) | `views.py:381` (token `views.py:460`) | `·5d` | yes |
| 4 | `_due_fact` (kanban band) | `views.py:5859` (caller `views.py:5908`) | `project due +3d` / `project 3d late` / `due today` | yes |
| 5 | `band_milestone_facts` | `views.py:5928` (n at `views.py:5940`) | ` · 3d late` / ` · in 4d` / ` · today` | yes |
| 6 | chain-map tiles (two sites) | `views.py:6728` (`:6749`), `views.py:6777` (`:6785`) | `▲3d` | yes |
| 7 | `gantt_due_chip` | `views.py:2613` | `▲3d` | yes |
| 8 | `gantt_milestone_chip` | `views.py:2830` | `▲3d` / `in 4d` | yes |
| 9 | `_present_due` | `views.py:7230` | `▲3d` / `in 4d` | yes |
| 10 | `_agenda_when` (all-agenda) | `views.py:8232` | `▲3d` | yes |
| 11 | `_rail_cells` (kanban rail) | `views.py:6014` (`:6023`, `:6028`) | `done 3d ago` / `3d ago` | yes |
| 12 | `milestone_mark`'s late chip — the gantt milestone lane and the `M` toast (R-E5-1) | `views.py:2715` (painted `views.py:3052`, `app.py:3617`) | `▲3d` | yes |
| 13 | `pressure_chip` (swimlanes lead band, R-E5-2) | `views.py:1376` (painted `views.py:1837`) | `▲3d` / `+3d` / `-3d` | yes |
| 14 | `_grid_c_hub` (lanes grid hub, R-E5-2) | `views.py:1082` (painted `views.py:1092`, `:1171`) | `▲3d` | yes |
| 15 | the lead band's late tail (R-E5-2) | `views.py:1878` | `▲3d` | yes |
| — | axis scales, ruler labels | `views.py:2118-2122` | `-Nd` / `today` / `+Nd` | no |
| — | `urgency` (classifies) | `views.py:506` | overdue/today/week/later | no |
| — | home `opened Nd ago` | `views.py:8364` (caller `app.py:773`) | `opened 3d ago` | no |
| — | plan-finish texts | `views.py:3103` | `N wd spare` (already `wd`) | no |
| — | reports/exports | `report.py:85`, `report_html.py`, `report_deck.py` | `in 14d`, `3d overdue` | no |

Note: the survey claims `done Nd ago` does not exist; it does — `views.py:6028` paints
`  done {age}d ago` and `views.py:6023` paints `{age}d ago`.

TODAY is Friday 2026-12-11 (frozen). Every expected count and token is in
`incC2/examples/examples.json`, computed by `examples/compute_examples.py` with `holidays`
0.110 (the `holidays` package, national level, observed days — R-E1-1).

## 2. Source user story

- **US-5402.** As the board owner, I choose whether the counters (`due +Nd`, `Nd late`,
  `done Nd ago` and the like) count calendar days, which is the default, or working days, or
  working days with holidays also skipped.

## 3. High-level requirements

### HLR-5411 — the counter unit is read leniently
- **Traceability:** US-5402 · R-E1-8.
- **Statement:** The system shall read the board's counter unit from
  `settings["calendar"]["counters"]` as `calendar`, `workdays` or `workdays_holidays`, and count
  calendar days when the value is missing, unknown or not a string.
- **Validation:** `test` — the reader at layer 0.
- **Numeric pass threshold:** all LLR-5411.n thresholds.
- **Acceptance test(s):** AT-5414.
- **Negative control:** read an unknown value as `workdays`: TC-5543 RED.

### HLR-5412 — the Setup counters row
- **Traceability:** US-5402 · R-E1-3 (row 5) · R-E1-8.
- **Statement:** The system shall show the counters row in the Setup calendar section, cycle its
  unit with `space`, and save the chosen unit to `settings["calendar"]["counters"]`.
- **Validation:** `test` — `render_setup` and the Setup keys through the pilot.
- **Numeric pass threshold:** all LLR-5412.n thresholds.
- **Acceptance test(s):** AT-5411.
- **Negative control:** never write `counters` on save: TC-5553 RED.

### HLR-5413 — a counter counts in the chosen unit
- **Traceability:** US-5402 · R-E1-10 (calendar mode byte-identical) · R-E1-11 (the gap rule).
- **Statement:** The system shall count each listed counter in the chosen unit — calendar days in
  calendar mode, and the working days between the two dates each first taken back to the last
  working day on or before it in a working-day mode.
- **Validation:** `test` — each counter site at layer 0, and the surfaces through keys.
- **Numeric pass threshold:** all LLR-5413.n thresholds.
- **Acceptance test(s):** AT-5412, AT-5414.
- **Negative control:** keep the calendar-day count and change only the unit: TC-5562 RED.

### HLR-5414 — the listed counters write `wd`; the rest stay
- **Traceability:** US-5402 · R-E1-9 (which counters follow) · R-E1-10 (the `wd` unit).
- **Statement:** The system shall write `wd` in place of `d` on every listed counter in a
  working-day mode, keep `today` as `today`, and leave the excluded counts in calendar days.
- **Validation:** `test` — the token strings at layer 0 and the surfaces through keys.
- **Numeric pass threshold:** all LLR-5414.n thresholds.
- **Acceptance test(s):** AT-5412, AT-5413.
- **Negative control:** keep the `d` unit on a listed counter: TC-5571 RED.

### HLR-5415 — the calendar each working-day mode counts with
- **Traceability:** US-5402 · R-E1-12.
- **Statement:** The system shall count `workdays` with the fixed Monday-to-Friday calendar and
  `workdays_holidays` with the calendar the task resolves to.
- **Validation:** `test` — the counting helper at layer 0.
- **Numeric pass threshold:** all LLR-5415.n thresholds.
- **Acceptance test(s):** AT-5413.
- **Negative control:** `workdays` with holidays, or `workdays_holidays` with weekends only:
  TC-5581, TC-5582 RED.

### HLR-5416 — the working-day count stays within the perf floor
- **Traceability:** US-5402 · R-E1-13.
- **Statement:** The system shall count a counter's working days equal to the day-by-day
  `workdays_between` reference, and keep every perf-floor test within its bounds with the unit
  `workdays_holidays`.
- **Validation:** `test` — the counting helper against the linear reference, and the perf-floor
  suite with the setting on.
- **Numeric pass threshold:** all LLR-5416.n thresholds.
- **Acceptance test(s):** none — validated by TC-5591 and TC-5592 (layer 0 and the perf floor).
- **Negative control:** a linear day walk per token: TC-5591, TC-5592 RED.

## 4. Low-level requirements

### 4.1 The setting (HLR-5411)

- **LLR-5411.1 — Ubiquitous.** The system shall recognise `calendar`, `workdays` and
  `workdays_holidays` as the three counter units, and no other value.
  - Threshold: `{"counters": "calendar"}` → calendar; `"workdays"` → workdays;
    `"workdays_holidays"` → workdays_holidays; 3/3.
  - *NC:* read `workdays_holidays` as `workdays` → a due 2026-12-25 reads `+10wd` instead of
    `+9wd`: RED. (TC-5541)
- **LLR-5411.2 — Unwanted.** If the board's settings hold no `calendar` entry, or a `calendar`
  value that is not a mapping, then the system shall count calendar days.
  - Threshold: no `calendar` key → calendar; `"calendar": 5` → calendar; `"calendar": null` →
    calendar; 3/3.
  - *NC:* read a missing calendar as `workdays_holidays` → a bare board's due 2026-12-14 reads
    `+1wd`: RED. (TC-5542)
- **LLR-5411.3 — Unwanted.** If the `counters` value is absent, not a string, or a string other
  than the three units, then the system shall count calendar days.
  - Threshold: missing → calendar; `7` → calendar; `"weekdays"` → calendar; `"CALENDAR"` →
    calendar; `["calendar"]` → calendar; `"calendar\x00"` (a control character) → calendar;
    6/6.
  - *NC:* treat an unknown string as `workdays` → `"weekdays"` reads `+1wd` for a due
    2026-12-14: RED. (TC-5543)

### 4.2 The Setup row (HLR-5412)

- **LLR-5412.1 — Ubiquitous.** The system shall show, in the Setup calendar section, a row
  labelled `counters` whose control reads exactly `calendar days`, `working days (Mon–Fri)` or
  `working days, holidays off` for the staged unit.
  - Threshold: staged `calendar` → `calendar days`; staged `workdays` → `working days (Mon–Fri)`;
    staged `workdays_holidays` → `working days, holidays off`; 3/3.
  - *NC:* write the raw value `workdays` instead of the label → the Setup frame lacks
    `working days (Mon–Fri)`: RED. (TC-5551)
- **LLR-5412.2 — Event.** When `space` is pressed with the counters row selected, the system
  shall cycle the staged unit to the next of `calendar` → `workdays` → `workdays_holidays` →
  `calendar`.
  - Threshold: `calendar`→`workdays`; `workdays`→`workdays_holidays`;
    `workdays_holidays`→`calendar`; 3/3.
  - *NC:* cycle only `calendar`↔`workdays` → a third `space` does not reach
    `workdays_holidays`: RED. (TC-5552)
- **LLR-5412.3 — Event.** When Setup saves with `ctrl+s`, the system shall write
  `settings["calendar"]["counters"]` as the staged unit's string — always, the default
  `calendar` included — leaving every other `settings["calendar"]` key exactly as incC1's save
  writes it.
  - Threshold: staged `workdays` → `"workdays"`; staged `workdays_holidays` →
    `"workdays_holidays"`; staged `calendar` → `"calendar"`; 3/3.
  - *NC:* omit `counters` when the staged unit is the default `calendar` → the key is absent
    after save: RED. (TC-5553)
- **LLR-5412.4 — Event.** When Setup is left with `esc` after a counter change, the system shall
  leave the board file's `settings["calendar"]["counters"]` unchanged.
  - Threshold: cycle to `workdays`, then `esc` → the board file is byte-identical to before;
    1/1.
  - *NC:* write on `esc` → the file changed: RED. (TC-5554)
- **LLR-5412.5 — Event.** When `↵` is pressed with the counters row selected, the system shall
  act as `space` and cycle the staged unit to the next of `calendar` → `workdays` →
  `workdays_holidays` → `calendar` — the `↵` case lives in `action_setup_edit`'s calendar-section
  branch (I-C1-4); `action_setup_toggle` stays `space`-only.
  - Threshold: `↵` on `calendar` → `workdays`; `↵` on `workdays` → `workdays_holidays`; `↵` on
    `workdays_holidays` → `calendar`; 3/3.
  - *NC:* `↵` on the counters row does nothing → the staged unit is unchanged: RED. (TC-5555)

### 4.3 The count (HLR-5413)

- **LLR-5413.1 — State.** While the counter unit is `calendar`, the system shall paint each
  listed counter as the signed calendar-day difference, byte-identical to today.
  - Threshold: due 2026-12-14 → `+3d`; due 2026-12-25 → `+14d`; age stamp 2026-12-04 → `·7d`;
    due 2026-12-04 → `▲7d` and `7d late`; and the committed golden frames stay byte-identical;
    5/5. E5 fix pass (R-E5-1/R-E5-2): the new seats — the gantt milestone lane's late chip, the
    milestone-toggle toast, `pressure_chip`, `_grid_c_hub` and the lead tail — stay `▲7d` in
    calendar mode, and a lane due today still reads its `+0d`; 6/6.
  - *NC:* write `wd` in calendar mode → `+3wd` appears: RED. (TC-5561, TC-5579)
- **LLR-5413.2 — State.** While the counter unit is a working-day mode, the system shall count a
  due counter as the working days between the last working day on or before today and the last
  working day on or before the due, and paint `today` when that count is 0.
  - Threshold (TODAY 2026-12-11, `workdays`): due 12-11 → `today`; 12-12 → `today`; 12-13 →
    `today`; 12-14 → `+1wd`; 12-18 → `+5wd`; 12-25 → `+10wd`; 6/6.
  - *NC:* count calendar days and change only the unit → due 12-14 reads `+3wd`: RED. (TC-5562)
- **LLR-5413.3 — State.** While the counter unit is a working-day mode, the system shall count
  an age counter (`·Nd`, `Nd ago`, `done Nd ago`) as the working days between the last working
  day on or before the phase stamp and the last working day on or before today, never negative.
  - Threshold (TODAY 2026-12-11, `workdays`): stamp 12-08 → `·3wd`; stamp 12-05 (a Saturday) →
    `·5wd`; stamp 12-04 → `·5wd`; 3/3.
  - *NC:* count calendar days → stamp 12-04 reads `·7wd`: RED. (TC-5563)
- **LLR-5413.4 — Unwanted.** If a counter's date is unreadable (no due date, or no phase stamp),
  then the system shall paint its existing form unchanged, in every unit.
  - Threshold: a task with no due → `''`/`—`/`no due` as today; a task with no phase stamp →
    no age token; 2/2.
  - *NC:* turn a missing due into `today` → an undated card shows `today`: RED. (TC-5564)

### 4.4 The unit `wd` and the exclusions (HLR-5414)

- **LLR-5414.1 — State.** While the counter unit is a working-day mode, the system shall write
  `wd` in place of `d` on the signed due tokens: the agenda and kanban due token, the focus due
  chip, and the kanban band's project due fact.
  - Threshold (TODAY 2026-12-11, `workdays`): due 12-14 → `+1wd`; due 12-04 → `-5wd`; focus
    chip → `Dec 14 +1wd`; band fact → `project due +1wd` and `project 5wd late`; 5/5.
  - *NC:* keep the `d` unit → `+3d` found: RED. (TC-5571)
- **LLR-5414.2 — State.** While the counter unit is a working-day mode, the system shall write
  `wd` in place of `d` on the late and ahead chips: the chain-map tiles (both), the gantt due and
  milestone chips, `milestone_mark`'s late chip — on the gantt milestone lane and in the
  milestone-toggle toast (R-E5-1) — the present due chip, the all-agenda due chip, the band
  milestones, and the swimlanes' due counters — `pressure_chip`, `_grid_c_hub` and the lead tail
  (R-E5-2).
  - Threshold (TODAY 2026-12-11, `workdays`): due 12-04 → `▲5wd`; due 12-14 → `in 1wd`; due
    12-18 → `in 5wd`; milestone fact → ` · 5wd late`; 4/4. E5 fix pass (R-E5-1/R-E5-2): the
    gantt milestone lane's late chip → `▲5wd`; the milestone-toggle toast → `▲5wd`; and
    `pressure_chip`, `_grid_c_hub` and the lead tail → `▲5wd`; 5/5. A lane whose own due is
    Saturday 12-12 reads `today`, never `+0wd` (R-E1-11's example); 1/1.
  - *NC:* keep `▲7d` and `in 3d` → RED. (TC-5572, TC-5576, TC-5577, TC-5578)
- **LLR-5414.3 — State.** While the counter unit is a working-day mode, the system shall write
  `wd` in place of `d` on the age tokens: the card age `·Nd` and the kanban rail ages.
  - Threshold (TODAY 2026-12-11, `workdays`): stamp 12-04 → `·5wd`, `done 5wd ago`, `5wd ago`;
    3/3.
  - *NC:* keep `·7d` → RED. (TC-5573)
- **LLR-5414.4 — Ubiquitous.** The system shall paint `today` as `today` in every unit and on
  every site.
  - Threshold: due 12-11 → `today` in all three units; due 12-12 → `today` in both working-day
    modes; 2/2.
  - *NC:* render `+0wd` → RED. (TC-5574)
- **LLR-5414.5 — Ubiquitous.** The system shall leave in calendar days the axis scales and ruler
  labels, the bucket and urgency thresholds, the home screen's `opened Nd ago`, the plan-finish
  texts, and the reports and exports, whatever the counter unit.
  - Threshold (a board with `workdays_holidays`): a due 12-14's urgency is still `week`; the
    home `opened 3d ago` stays `3d ago`; a plan-finish ` · N wd spare` text is unchanged; a
    report's `in 14d` stays `14d`; 4/4.
  - *NC:* the home age reads `wd` → RED. (TC-5575)

### 4.5 The calendars (HLR-5415)

- **LLR-5415.1 — State.** While the counter unit is `workdays`, the system shall count weekends
  only as non-working days, holidays included as working days.
  - Threshold (TODAY 2026-12-11): due 12-25 → `+10wd`; due 12-12 → `today`; due 12-14 →
    `+1wd`; 3/3.
  - *NC:* subtract holidays in `workdays` → due 12-25 reads `+9wd`: RED. (TC-5581)
- **LLR-5415.2 — State.** While the counter unit is `workdays_holidays`, the system shall count
  with the calendar the task resolves to (`task_calendar`), the board's before incC3.
  - Threshold (TODAY 2026-12-11, MX and US on): due 12-25 → `+9wd`; due 2027-01-01 → `+13wd`;
    due 12-14 → `+1wd`; 3/3.
  - *NC:* count `workdays_holidays` with weekends only → due 12-25 reads `+10wd`: RED. (TC-5582)

### 4.6 The cost (HLR-5416)

- **LLR-5416.1 — Ubiquitous.** The system shall count a counter's working days so that the count
  equals the day-by-day `workdays_between` reference on every example pair, and shall count the
  far range 2026-12-11 → 2028-12-11 without calling the calendar's day check more than 60 times.
  - Threshold: the count equals the linear reference on every example in `examples.json`
    (`arithmetic_verified`); the far range 2026-12-11 → 2028-12-11 gives 491 working days; the
    same far count calls the calendar's day check at most 60 times; 3/3.
  - *NC:* exceed 60 day-check calls for the far range (a linear per-day walk) → RED. (TC-5591)
- **LLR-5416.2 — State.** While the counter unit is `workdays_holidays`, the system shall keep
  every perf-floor test within its bounds.
  - Threshold: `tests/test_perf_floor.py` green on a board with `counters: workdays_holidays`
    and a far due (2028-12-11); 1/1 suite.
  - *NC:* walk each token's days linearly → the idle-floor/gantt render test RED. (TC-5592)

## 5. Acceptance tests (black-box, through keys)

- **AT-5411** — the Setup row. A board with no calendar setting (the default). Key `0` (Setup),
  `tab` to the calendar section, cursor to the `counters` row:
  - the control reads `calendar days`;
  - `space` → `working days (Mon–Fri)`, `space` → `working days, holidays off`, `space` →
    `calendar days`;
  - `space` once more to `working days (Mon–Fri)`, then `ctrl+s`;
  - the board file's `settings["calendar"]["counters"]` is `"workdays"`, and a due 2026-12-14
    now reads `+1wd`.
  - Covers LLR-5412.1, .2, .3.
- **AT-5412** — the counts on screen. A board with `counters: workdays`, tasks due 12-12
  (Saturday), due 12-14 (Monday) and one stamped 12-04, TODAY 2026-12-11:
  - on the agenda and the kanban the due tokens read `today` and `+1wd`;
  - the card age reads `·5wd`.
  - Covers LLR-5413.2, .3, LLR-5414.1, .3.
- **AT-5413** — the holidays. A board with `counters: workdays_holidays` (MX and US on), tasks
  due 12-25 and due 2027-01-01, TODAY 2026-12-11:
  - the agenda due tokens read `+9wd` and `+13wd`.
  - Covers LLR-5414.1, LLR-5415.2.
- **AT-5414** — calendar mode. A board with no counters setting (the default), tasks due 12-14,
  due 12-25 and one stamped 12-04, TODAY 2026-12-11:
  - the agenda, kanban and focus counters read `+3d`, `+14d`, `·7d`, `▲7d`;
  - the committed golden frames stay byte-identical.
  - Covers LLR-5413.1, LLR-5414.4.

## 6. Slice of functions to change (verified at file:line on base `d8126ff`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | views.py | `reldue_token` (`536`) | changed: count in the unit; `wd` | LLR-5413.2, 5414.1, 5414.4 |
| 2 | views.py | `date_chip` (`613`) | changed: count in the unit; `wd` | LLR-5413.2, 5414.1, 5414.4 |
| 3 | views.py | `card_cell` (`381`, age at `460`) | changed: age count in the unit | LLR-5413.3, 5414.3 |
| 3b | views.py | `_card_meta` (the kanban card's row 2, age token) | changed: the age token through `_age_count`/`_counter_unit` (R-E4-1) | LLR-5413.3, 5414.3 |
| 4 | views.py | `_due_fact` (`5859`) | changed: gains `board` + `project_id`; count in the unit; `wd` | LLR-5413.2, 5414.1 |
| 5 | views.py | `band_milestone_facts` (`5928`) | changed: count in the unit; `wd` | LLR-5413.2, 5414.2 |
| 6 | views.py | `_chainmap_tile` (`6728`), `_chainmap_open_tile` (`6777`) | changed: count in the unit; `wd` | LLR-5413.2, 5414.2 |
| 7 | views.py | `gantt_due_chip` (`2613`) | changed: gains `board`; `task=None, *, project_id=None`; `wd` | LLR-5413.2, 5414.2 |
| 8 | views.py | `gantt_milestone_chip` (`2830`) | changed: count in the unit; `wd` | LLR-5413.2, 5414.2 |
| 9 | views.py | `_present_due` (`7230`) | changed: gains `board`; `task=None, *, project_id=None`; `wd` | LLR-5413.2, 5414.2 |
| 10 | views.py | `_agenda_when` (`8232`) | changed: gains `board`/`task`; `wd` | LLR-5413.2, 5414.2 |
| 11 | views.py | `_rail_cells` (`6014`) | changed: gains `board`; clamp ≥ 0, unknown stamp no token; `wd` | LLR-5413.3, 5414.3 |
| 12 | views.py | `render_setup` (`8673`) | changed: the `counters` row (row 5 of the calendar section) | LLR-5412.1 |
| 13 | models.py | `counter_mode(board) -> str` | new: the lenient setting reader | LLR-5411.1–.3 |
| 14 | models.py | `counter_days(a, b, board, task=None, *, project_id=None) -> int` | new: the unit count (the gap rule) | LLR-5413.2, .3, 5415.1, .2, 5416.1 |
| 15 | app.py | `action_setup_toggle` (`4448`) | changed: the counters row's `space` cycle (space only) | LLR-5412.2 |
| 16 | app.py | `action_setup_edit` (`4381`) | changed: the calendar-section branch (incC1, I-C1-4) gains the counters row's `↵` case | LLR-5412.5 |
| 17 | app.py | `action_setup_save` (`4294`) | changed: write `settings["calendar"]["counters"]` | LLR-5412.3 |
| 18 | app.py | `_stage_setup_state` (`2947`) | changed: seed the staged `counters` from the setting | LLR-5412.1 |
| 19 | views.py | `_PresentGeo` (`7066`) | changed: gains a `board` field | LLR-5413.2, 5414.2 |
| 20 | views.py | `_present_stack` (`7588`) | changed: threads `board` to `_present_heading` | LLR-5413.2, 5414.2 |
| 21 | views.py | `_present_heading` (`7551`) | changed: threads `board` to `_present_due` | LLR-5413.2, 5414.2 |
| 22 | views.py | `_present_brief` (`7708`) | changed: threads `p.board` to `_present_due` | LLR-5413.2, 5414.2 |
| 23 | views.py | `_all_label` (`7913`) | changed: threads `g.board` + `project_id` to `_present_due` (the project header) | LLR-5413.2, 5414.2 |
| 24 | views.py | `_person_when` (`9535`) | changed: threads `board`/`task` to `_agenda_when` | LLR-5413.2, 5414.2 |
| 25 | views.py | `milestone_mark` (`2700`) | changed: the late chip counts in the unit; `wd` (R-E5-1) — the gantt milestone lane (`3052`) and the milestone-toggle toast (`app.py:3617`) both read this seat, so neither changes | LLR-5413.2, 5414.2 |
| 26 | views.py | `LaneFacts`/`lane_facts` (`949`/`975`) | changed: `LaneFacts` gains a `board` field (default `None`); `lane_facts` sets it (R-E5-2) | LLR-5413.2, 5414.2 |
| 27 | views.py | `pressure_chip` (`1376`) | changed: gains an optional `today`; the lane's own due and its worst late task count in the unit, `wd`, and a working-day count of 0 paints `today` (R-E5-2, R-E1-11); `today=None` keeps the calendar-day fields (R-E4-2) | LLR-5413.2, 5414.2 |
| 28 | views.py | `_grid_c_hub` (`1082`) | changed: the `▲Nd` hub counts in the unit; `wd`; the returned offset stays calendar days (R-E5-2) | LLR-5413.2, 5414.2 |
| 29 | views.py | `lead_band` (`1878`) | changed: the lead tail `▲Nd` counts in the unit, `wd`, and `today` reaches `pressure_chip` (R-E5-2) | LLR-5413.2, 5414.2 |

**Count:** 29 slice units in 3 source files (`views.py`, `models.py`, `app.py`) — within the
4-file budget; `dates.py` is not touched (the count lives in `models.py`, R-E1-13). The E5 fix
pass (R-E5-1, R-E5-2) adds rows 25–29: `milestone_mark`'s late chip and the three swimlanes
seats were missed by R-E1-9's survey and stay in calendar days until now.

The shared interface (`counter_mode` and `counter_days(a, b, board, task=None, *, project_id=None)`,
both pure over `board`/`task`/`project_id` plus the existing `Calendar`, `workdays_between`,
`last_workday_on_or_before`, `task_calendar` and `project_calendar`) is pinned in `interfaces.md`
(I-C2-1, I-C2-2). R-E3-6: every counter of a project's due passes `project_id` — `_due_fact`,
the gantt span row's due chip, and the present view's project header.

## 7. Counts

6 HLR, 21 LLR, 4 AT; 3 source files.

## 8. Rulings applied

R-E1-8, R-E1-9, R-E1-10, R-E1-11, R-E1-12, R-E1-13, R-E1-21, R-E1-24, R-E1-25, R-E1-30, R-E1-31
(see `00-e1-rulings.md`); the Setup section and its row order are incC1's (R-E1-3).
E3 rulings: R-E3-6 (every counter of a project's due passes `project_id`) and E3-C2-1, E3-C2-3,
E3-C2-4, E3-C2-5, E3-C2-6 (see `00-e3-rulings.md`).
E5 rulings (`00-e5-rulings.md`): **R-E5-1** — `milestone_mark`'s late chip follows the unit, on
the gantt milestone lane and in the milestone-toggle toast; **R-E5-2** — the swimlanes' due
counters (`pressure_chip`, `_grid_c_hub`, the lead tail) follow the unit, through `lane_facts`
carrying the board. R-E4-2's house rule holds: every new parameter is optional and defaults to
calendar days.

## 9. Open questions

- R-E1-9's `date_chip: focus (due +3d, start -1d)` — answered by **R-E1-21**: `date_chip` counts
  the due only; the focus `start …` text is a literal date, not a counter, and stays as it is.
  No change to LLR-5414.1 (it already covered the due chip only).
- R-E1-4's `counters` among the save's keys — answered by **R-E1-25**: from incC2 on the save
  writes `counters` always, the default `calendar` included; LLR-5412.3 states it.
- No open question remains.
