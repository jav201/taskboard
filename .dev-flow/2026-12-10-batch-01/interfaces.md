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
- A calendar whose weekend covers all seven days cannot be built: `Calendar.__post_init__`
  raises `ValueError`. A board never builds one (R-E1-7).

## I-B3-2 — `taskboard/models.py` (incB3 G1 provides; G2 reads)

```python
def board_calendar(board: Board) -> Calendar: ...   # incB3: Calendar() for every board; incB4 adds holidays
```

## I-B3-3 — `taskboard/views.py` (incB3 G2)

```python
def plan_finish_text(end: date | None, due: date | None, cal: Calendar) -> str: ...
```

`cal` is required. All three callers pass `board_calendar(board)`.
