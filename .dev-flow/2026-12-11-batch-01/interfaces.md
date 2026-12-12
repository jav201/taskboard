# Shared interfaces — batch 2026-12-11-batch-01

Pinned by the conductor before E3 from the three increments' prototype graphs. An increment
proposes a change here; it never changes an interface alone. The increments build in order
C1 → C2 → C3, each on the previous one's tree.

## I-C1-1 — `COUNTRY_NAMES` (`taskboard/dates.py`, incC1)
`COUNTRY_NAMES: dict[str, str]`, insertion order = `HOLIDAY_CODES`:
`{"MX": "Mexico", "US": "United States", "DE": "Germany", "IN": "India", "CZ": "Czech Republic"}`.
Users: the Setup calendar rows (incC1), the dialogs' `Team` selects and hints (incC3).

## I-C1-2 — `staged_calendar(board) -> tuple[tuple[str, ...], tuple[date, ...], tuple[date, ...]]` (`taskboard/models.py`, incC1)
`(countries, add, drop)` from `settings["calendar"]`, lenient. Codes are in `HOLIDAY_CODES` order whatever the file's order (R-E3-1). A missing or non-dict entry gives
`(("MX", "US"), (), ())`. Codes are kept in `HOLIDAY_CODES` order, de-duplicated; at most 366 dates
per list.

## I-C1-3 — `calendar_setting(old, countries, add, drop, *, counters=None) -> dict` (`taskboard/models.py`, incC1; `counters` added by incC2)
- Writes `weekend: [5, 6]`.
- Writes `countries` (on codes in `HOLIDAY_CODES` order, R-E3-1). A non-dict `old` is read as `{}` (R-E3-3).
- Writes `add`/`drop` (sorted unique ISO strings, `[]` when empty).
- Keeps every other key of `old`.
- `counters=None` keeps `old`'s `counters` key, if any. A string writes it; from incC2 on the save
  always passes one (R-E1-25).

## I-C1-4 — the Setup state's calendar part (`taskboard/app.py`, incC1)
`setup_state["calendar"] = {"countries": list[str], "add": list[date], "drop": list[date]}`, and
from incC2 also `"counters": str`.

Section index 3 (`cursor_section == 3`). Its rows, in order:
1. `working days`;
2. the 5 countries;
3. the `own days off` group, then one row per added date;
4. the `not a day off` group, then one row per dropped date;
5. `counters`.

That makes `9 + len(add) + len(drop)` selectable rows. The preview line takes no cursor. The
`↵` dispatch for the section lives in incC1's `action_setup_edit` branch; incC2 adds the counters
row's case.

## I-C2-1 — `counter_mode(board) -> str` (`taskboard/models.py`, incC2)
Returns one of `calendar` | `workdays` | `workdays_holidays`. Anything else gives `calendar`.

## I-C2-2 — `counter_days(a, b, board, task=None, *, project_id=None) -> int` (`taskboard/models.py`, incC2)
- In the calendar mode: `(b - a).days`.
- In a working-day mode: `workdays_between(back(a), back(b), cal)`, where `back` is
  `last_workday_on_or_before`.
- `cal` depends on the mode:
  - `workdays`: `Calendar()`;
  - `workdays_holidays`: `task_calendar(board, task)` when a task is given, else
    `project_calendar(board, project_id)` (R-E1-32).
- It equals the day-by-day count, and counts a 2-year span in at most 60 day checks (R-E1-30).
- Users: every counter site of R-E1-9. A project's due passes `project_id` (R-E3-6): `_due_fact`, `gantt_due_chip` from the span row, `_present_due` from the project heading.

## I-C3-1 — `country_code(raw) -> str | None` and the calendars (`taskboard/models.py`, incC3)
- `country_code(raw)` returns `raw` only when it is exactly one of `HOLIDAY_CODES`.
- `task_calendar(board, task)` resolves in order:
  1. the task's `extra["country"]`, through `_country_calendar`;
  2. else its project's `extra["country"]`;
  3. else `board_calendar(board)`.
- `project_calendar(board, pid)` resolves the project's country, else `board_calendar(board)`.
- `_country_calendar(code, year)` is the weekend plus that one country's national holidays. The
  board's `add`/`drop` are not applied (R-E1-15). `year` comes from the `models.date` seam (R-E3-9).
- `effective_country(board, task) -> str | None` returns the task's code, else its project's, else
  `None`, never the board's codes (R-E3-8). The gantt slot and per-row shading read it.
- Users: `counter_days` (incC2) and `plan_move`/`action_due_bump` (already wired). The gantt's
  per-row shading and slot (incC3 G2) take the effective code from the same reader.

## I-C3-2 — `calendar_names(board) -> str` and `ProjectModal(..., board_hint=...)` (incC3, R-E3-7)
- `calendar_names(board)` (`taskboard/models.py`) returns the board's on country names joined by
  ` + `, or `no national holidays`.
- The task dialog's hint uses it.
- `ProjectModal` takes `board_hint: str`, computed by each caller (`ProjectPicker`, the app's
  new-project path) with `calendar_names(board)`.
