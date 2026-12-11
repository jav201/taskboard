# Interfaces pinned for batch 2026-12-10-batch-01

## I-B2-1, I-B2-2 — `taskboard/dates.py` date words (incB2)

```python
class DateWordError(ValueError): ...
def read_date_word(text: str, today: date) -> date | None: ...
def refusal_notice(field: str, text: str) -> str: ...
```

These read calendar arithmetic only (R-E3-2).

## I-B3-1 — `taskboard/dates.py` working days (incB3, group G1 provides; G2 reads)

```python
@dataclass(frozen=True)
class Calendar:
    weekend: frozenset[int] = frozenset({5, 6})      # weekday numbers, Monday = 0
    holidays: frozenset[date] = frozenset()          # incB4 fills it

    def is_workday(self, d: date) -> bool: ...

def add_workdays(d: date, n: int, cal: Calendar) -> date: ...            # n == 0 -> d itself
def workdays_between(a: date, b: date, cal: Calendar) -> int: ...       # working days in (a, b]; negated when b < a
def last_workday_on_or_before(d: date, cal: Calendar) -> date: ...
def first_workday_after(d: date, cal: Calendar) -> date: ...
```

- All are pure.
- `add_workdays` with `n == 0` returns `d` unchanged, even when `d` is not a working day.
  This deliberately differs from the prototype engine's `add_workdays(d, 0)`, which returns
  the first working day on or after `d` (R-E3-10). A zero move pulls nothing (`put(w, 0)`,
  LLR-5121.2). A port of the engine in PLAN-A A9 keeps this rule.
- A calendar whose weekend covers all seven days cannot be built: `Calendar.__post_init__`
  raises `ValueError`. A board never builds one (R-E1-7).

## I-B3-2 — `taskboard/models.py` (incB3 G1 provides; G2 reads)

```python
def board_calendar(board: Board) -> Calendar: ...                     # incB3: Calendar(); incB4 adds holidays
def task_calendar(board: Board, task: Task) -> Calendar: ...          # incB3: board_calendar(board)
def project_calendar(board: Board, project_id: str | None) -> Calendar: ...  # incB3: board_calendar(board)
```

- Every working-day measure of a task uses `task_calendar` (R-E3-9).
  - A key move uses the moved task's calendar.
  - A dependent's push amount and its move use the dependent's own calendar.
- The plan-finish gap uses `project_calendar`.
- The per-step team calendar (incB6) changes only the bodies of `task_calendar` and
  `project_calendar`: step, else project, else board.

## I-B3-4 — the board setting `settings["calendar"]` (R-E3-14)

```json
{"weekend": [5, 6]}
```

- incB3 writes exactly this shape (LLR-5126.2) and reads only whether the key exists
  (R-E1-7).
- incB4 adds its holiday keys beside `weekend`, without changing it.
- incB5's dialog is the first reader of `weekend`.
- Readers stay lenient: an unreadable value means the default, never an error.

## I-B3-3 — `taskboard/views.py` (incB3 G2)

```python
def plan_finish_text(end: date | None, due: date | None, cal: Calendar) -> str: ...
```

`cal` is required. All three callers pass `project_calendar(board, project_id)`.

## I-B4-1 — the calendar setting, incB4 keys (extends I-B3-4)

```json
{"weekend": [5, 6], "countries": ["MX", "US"], "add": ["2027-01-28"], "drop": ["2027-02-01"]}
```

- `countries`: codes among `MX`, `US`, `DE`, `IN`, `CZ`. Absent means MX and US; `[]`
  means none.
- `add` and `drop`: ISO dates.
- Lenient and bounded (R-E1-12).
- incB5's dialog writes these keys. incB6 adds per-step and per-project countries in task
  and project `extra`, not here.

## I-B4-2 — `taskboard/dates.py`

```python
def national_holidays(codes: tuple[str, ...], first_year: int, last_year: int) -> frozenset[date]: ...
```

The only importer of `holidays` (R-E1-14). Cached; unknown codes are ignored.
