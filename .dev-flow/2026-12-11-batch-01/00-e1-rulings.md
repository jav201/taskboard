# E1 rulings — batch 2026-12-11-batch-01 (the calendar, finished)

The conductor (Opus 5.5) wrote these from the commission, the owner's approved mocks and
the code survey. They are the design. Each increment's `01-requirements.md` turns them into
EARS requirements. A requirement that contradicts a ruling is a defect in the requirement.

The approved mocks live in `.dev-flow/2026-12-10-batch-01/evidence/build_review.py`:
`MOCK_B5_B` (P1-B), `MOCK_B6_A` (P2-A) and `MOCK_B6_DIALOG`. The owner chose P1-B and P2-A.
`MOCK_B5_B` drew an idealised Setup. The real Setup (`render_setup`, `views.py:8673`) has the
sections team, team projects and roster, so the calendar becomes a fourth section of the real
Setup, keeping its row content.

## Shared

- **R-E1-1 — country names.** One table maps the offered codes to the names shown on
  screen: MX Mexico, US United States, DE Germany, IN India, CZ Czech Republic. The codes
  stay `HOLIDAY_CODES`. Every screen string shows the name; a gantt slot shows the code
  (P2-A).
- **R-E1-2 — dates typed in Setup reuse incB2.** A date typed in the calendar section is
  read by `read_date_word`. A refusal shows `refusal_notice("date", text)` and stages
  nothing. This answers the owner's concern about guards: one parser, one refusal path.

## incC1 — the calendar section in Setup (US-5401)

- **R-E1-3 — the section.** The calendar is the fourth section of Setup, after roster.
  `tab` cycles four sections. Its header line names the section, `calendar`. Its rows, in
  order:
  1. `working days` → `Mon–Fri`. This row is read-only: the weekend is fixed (R-E1-7 of
     batch 2).
  2. One row per offered country, in `HOLIDAY_CODES` order, with the name and `on` or
     `off`. `space` toggles it.
  3. `own days off`, then one row per added date (`Jan 28 2027`). `a` on that group adds a
     date and `x` on a date row removes it.
  4. `not a day off`, then one row per dropped date, written `Feb 1 2027 (Mexico)` when the
     date is a national holiday of an on country. The name is the first such country in
     `HOLIDAY_CODES` order; the parentheses are left out otherwise. `a` and `x` work as in
     row 3.
  5. `counters`, added by incC2.
  6. A preview line, `next off: Dec 25 · Jan 1 · …`. It lists the next five dates after
     today that the staged calendar takes off and are not weekend days. It reads the
     staged state, so a toggle shows its effect before saving.
- **R-E1-4 — staging, as the rest of Setup.** Edits go to the staged copy. `ctrl+s`
  writes `settings["calendar"]`; `esc` discards.
  - The save writes `countries` (on codes, in `HOLIDAY_CODES` order), `add` and `drop`
    (ISO strings, sorted, without duplicates) and `counters` (incC2).
  - The save keeps `weekend` as `[5, 6]` and any other key it does not own.
  - A board with no `calendar` setting stages the default: MX and US on, nothing added or
    dropped.
- **R-E1-5 — limits.** A list holds at most 366 dates (`_MAX_DATES`).
  - Adding to a full list is refused in place with the notice
    `Calendar: at most 366 dates in a list`.
  - Adding a date already in that list changes nothing, and the notice says
    `Calendar: <Mon D YYYY> is already listed`.
  - Adding a date that is in the other list moves it: a date is never both added and
    dropped.
- **R-E1-6 — no country on is allowed.** The calendar is then the weekend plus the own
  days off. The countries' rows all say `off`, and nothing else warns.
- **R-E1-7 — names on screen, codes in the file.** The rows show names (R-E1-1). The file
  keeps codes.

## incC2 — the counters setting (US-5402)

- **R-E1-8 — the setting.** `settings["calendar"]["counters"]` holds `calendar` (the
  default), `workdays` or `workdays_holidays`. A missing, unknown or non-string value
  reads as `calendar`. The Setup row reads `counters` and one of `calendar days`,
  `working days (Mon–Fri)` or `working days, holidays off`. `space` cycles the three, in
  that order.
- **R-E1-9 — which counters follow it.** Every relative-day counter painted for a task in
  the TUI follows it:
  - `reldue_token`: agenda and kanban cards (`-2d`, `+5d`);
  - `date_chip`: focus (`due +3d`, `start -1d`);
  - the card age `·Nd` (`card_cell`);
  - `_due_fact` in the kanban band (`project due +Nd`, `project Nd late`);
  - `band_milestone_facts` (`Nd late`, `in Nd`);
  - the chain-map tiles (`▲Nd`, two sites);
  - `gantt_due_chip` (`▲Nd`);
  - `gantt_milestone_chip` (`▲Nd`, `in Nd`);
  - `_present_due` (`▲Nd`, `in Nd`);
  - `_agenda_when` (`▲Nd`);
  - `_rail_cells` (`done Nd ago`, `Nd ago`).

  These do not follow it:
  - axis scales and ruler labels;
  - bucket and urgency thresholds, which classify and paint no count;
  - the home screen's `opened Nd ago`, which is a board's age;
  - the plan-finish texts, already in `wd` since batch 2;
  - the reports and exports (`report*.py`), which stay in calendar days. This is an owner
    question on the review page.
- **R-E1-10 — the unit.** In either working-day mode a counter writes `wd` where the
  calendar mode writes `d`: `+3wd`, `▲2wd`, `2wd late`, `in 4wd`, `done 3wd ago`, `·5wd`.
  `today` stays `today`. This is an interpretation, consistent with batch 2's `wd`, and an
  owner question on the review page. The calendar mode stays byte-identical to today.
- **R-E1-11 — the count.** In a working-day mode a counter is
  `workdays_between(back(a), back(b), cal)`, where `back` is `last_workday_on_or_before`.
  This is the gap rule of batch 2's plan-finish texts.
  - For a due: `a` is today and `b` is the due. 0 → `today`.
  - For an age: `a` is the phase stamp and `b` is today.
  - Example: a due on Saturday read on Friday is `today`.
- **R-E1-12 — which calendar.** `workdays` counts with `Calendar()`, weekend only.
  `workdays_holidays` counts with `task_calendar(board, task)`, which is per step after
  incC3.
- **R-E1-13 — cost.** The perf-floor tests (`tests/test_perf_floor.py`) stay within their
  bounds with the setting on `workdays_holidays`. A linear day walk per token on every
  frame is not acceptable for far dates: the count is arithmetic, whole weeks plus the
  remainder minus the holidays in the range, or memoised. Which is the E2 graph's choice.

## incC3 — a country per step (US-5403)

- **R-E1-14 — storage.** A step's country is `task.extra["country"]` and a project's
  default is `project.extra["country"]`, both a code from `HOLIDAY_CODES`. Anything else
  reads as none, leniently, and never raises. No dataclass field is added: `extra` is the
  house seat, as `project.extra["date_links"]` already is.
- **R-E1-15 — resolution.** `task_calendar(board, task)` takes the task's country, else its
  project's, else the board's calendar. `project_calendar(board, pid)` takes the project's
  country, else the board's.
  - A country calendar is the fixed weekend plus that one country's national holidays.
  - The board's own `add` and `drop` dates apply to the board's calendar only. They are
    the board team's office days, not another country's team. This is an interpretation
    and an owner question on the review page.
- **R-E1-16 — the task dialog.** A `Team` select follows `MOCK_B6_DIALOG`:
  - the first option is `Default`, then the five names;
  - a hint after it reads `(project default: India)` or
    `(project default: Board — Mexico + United States)`, the board's on names joined by
    ` + `.
  - The mock's first option read `Board`. `Default` is used because a project default may
    be a country, and the hint names what it resolves to.
  - Saving `Default` removes `extra["country"]`.
- **R-E1-17 — the project dialog.** A `Team` select offers `Board` and then the five
  names, with the hint `(board: Mexico + United States)`. Saving `Board` removes
  `extra["country"]`.
- **R-E1-18 — the gantt (P2-A).**
  - When at least one drawn task row has an effective country (its own or its project's),
    every task row's title gets a 3-cell slot first: the code and a space, or `·` and two
    spaces.
  - The row of a step with an effective country shades that country's non-working days.
    The ruler and the other rows keep the board's shading.
  - With no country anywhere, the gantt is byte-identical to today.
- **R-E1-19 — where the country shows.** Only the gantt and the two dialogs show it in
  this batch. Other views are unchanged.
- **R-E1-20 — the moves.** `+`/`-` (`action_due_bump`) and the cascade (`plan_move`)
  already read `task_calendar`. Once incC3 resolves the country they follow it with no
  further change. An AT proves it: a dependent in India moves past Republic Day,
  2027-01-26.

## incC4 — the typed-date echo (US-5404)

Waits for the owner's verdict on its mock. Not ruled here.
