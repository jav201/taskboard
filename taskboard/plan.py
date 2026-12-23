"""The Plan engine (batch 8, incP1): a typed plan text read into steps, sized, laid on the
working-day calendar and turned into the records a keep stores.

Pure: it imports `models`, `dates` and `suggest` only, and reads no file, no clock, no
environment and no app (LLR-5829.1). Every date comes in as an argument (`today`) and every
board as a value, so the same input gives the same plan and a test needs no terminal.

The text is one grammar, read and rewritten here (HLR-5820):

    ! Diseño 3        a stage line: marks (`!` solo, `|` alongside), a name, a size slot
      - Mockups       a task of the stage above
    by mar 26         the deadline

A size slot is the last word when it is a size (`3`, `3d`, `2w`) or exactly `~`, the estimate
mark (R-OWN-8-1): `Fase 2 ~` is the stage `Fase 2`, sized by the engine. `with_size` and
`with_solo` rewrite a line through the same anatomy `read_plan` reads (`_stage_parts`).

Requirements: HLR-5820..HLR-5827, HLR-5829.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from typing import NamedTuple

from . import dates, models, suggest
from .dates import Calendar

# --- constants ------------------------------------------------------------------------------
SIZE_MAX = 260                  # working days: 52 weeks of 5
WEEK_DAYS = 5                   # `2w` is 10
DEFAULT_DAYS = 3                # the last rung of the sizing ladder
TASKS_MAX = 200
TASK_TITLE_MAX = 200
SCAN_BACK = 520                 # working days each bounded search covers (R-E3-B8-6)
WORD_MIN = 2
ESTIMATE = "~"                  # the trailing estimate mark (R-OWN-8-1)
EDGE_DAYS = (date.min, date.max)    # the edge of the date range (LLR-5729.4, R-E3-B8-7)
# Spanish function words the shipped English stop list lacks. Data, never painted (the English
# law guard exempts it).
PLAN_STOP = ("al", "con", "lo", "sin", "unas", "unos")
STOP_WORDS = frozenset(suggest.STOP) | frozenset(PLAN_STOP)

_ONE = timedelta(days=1)
_SIZE_RE = re.compile(r"([0-9]{1,4})([dDwW]?)")
_SIZE_LIKE_RE = re.compile(r"[+\-~]?[0-9]")     # a size attempt: `~5` too (E3-P1-1)
_WORD_RE = re.compile(r"[a-z0-9]+")

# --- problem messages (exact; plain text, never markup) ------------------------------------
# The first three equal the project form's notices (`modals.STAGE_NO_NAME`,
# `STAGE_NAME_TOO_LONG`, `STAGES_TOO_MANY`); this module may not import `modals`.
NO_NAME = "A stage needs a name."
NAME_LONG = f"A stage name takes at most {models.STAGE_NAME_MAX} characters."
STAGES_MANY = f"Too many stages — a project takes at most {models.STAGES_MAX}."
_KEEP_NUMBER = "to keep a number in the name, end the line with ~ or a size."
NOT_SIZE = f"Not a size — use 3, 3d or 2w; {_KEEP_NUMBER}"
SIZE_RANGE = f"A size takes 1 to {SIZE_MAX} working days; {_KEEP_NUMBER}"
BAR_FIRST = '"|" runs alongside the stage above, and there is none.'
TASK_FIRST = "A task needs a stage above it."
TASK_LONG = f"A task title takes at most {TASK_TITLE_MAX} characters."
TASKS_MANY = f"Too many tasks — a plan adds at most {TASKS_MAX}."
DEADLINE_TWICE = "The deadline is already set on line {line}."


# --- the read text -------------------------------------------------------------------------
@dataclass(frozen=True)
class Step:
    """One read stage line. `size` is the typed working days or None; `tasks` and
    `task_lines` are parallel, in line order."""
    name: str
    line_no: int
    size: int | None
    solo: bool
    alongside: bool
    tasks: tuple[str, ...]
    task_lines: tuple[int, ...]


@dataclass(frozen=True)
class PlanText:
    """The read text: steps in line order, the one deadline and its line, the problems in line
    order (at most one per line)."""
    steps: tuple[Step, ...]
    deadline: date | None
    deadline_line: int | None
    problems: tuple[tuple[int, str], ...]


class StageParts(NamedTuple):
    """The one anatomy of a cleaned stage line."""
    indent: str             # the leading whitespace
    marks_end: int          # the end of the leading run of `!`, `|` and whitespace
    solo: bool              # a `!` in the marks
    alongside: bool         # a `|` in the marks
    tokens: list[str]       # the words after the marks
    slot: str | None        # the last token when a size word or exactly `~`, else None
    words: list[str]        # the tokens less the slot


def _stage_parts(line: str) -> StageParts:
    """The anatomy of a cleaned stage line, shared by `read_plan`, `with_size` and `with_solo`
    (engineering rule 7: one grammar, one reader)."""
    n, i = len(line), 0
    while i < n and line[i].isspace():
        i += 1
    j, solo, alongside = i, False, False
    while j < n and (line[j] in "!|" or line[j].isspace()):
        solo = solo or line[j] == "!"
        alongside = alongside or line[j] == "|"
        j += 1
    tokens = line[j:].split()
    slot = None
    if tokens and (tokens[-1] == ESTIMATE or _SIZE_RE.fullmatch(tokens[-1])):
        slot = tokens[-1]
    return StageParts(line[:i], j, solo, alongside, tokens, slot,
                      tokens[:-1] if slot is not None else tokens)


def _kind(body: str) -> str:
    """A cleaned, trimmed line's kind: blank, task, deadline or stage."""
    if not body:
        return "blank"
    if body.startswith("-"):
        return "task"
    if body.split()[0].casefold() == "by":
        return "deadline"
    return "stage"


def read_plan(text: str, today: date) -> PlanText:
    """Read the typed plan text. Lines come from `text.splitlines()`, numbered from 1, each
    cleaned of control bytes and trimmed; blank lines are skipped. A `-` line is a task of the
    nearest stage line above; a first word `by` is the deadline; any other line is a stage
    line. A refusal is an exact problem, one per line, and the line reads as nothing. At most
    32 steps and 200 tasks. Never raises."""
    if not isinstance(text, str):
        return PlanText((), None, None, ())
    steps: list[dict] = []
    problems: list[tuple[int, str]] = []
    deadline: date | None = None
    deadline_line: int | None = None
    above = None                  # None | "unread" | the index of the read step above
    ntasks = 0
    for line_no, raw in enumerate(text.splitlines(), 1):
        body = models.strip_controls(raw).strip()
        kind = _kind(body)                 # the one rule the line helpers use (E5-B8-6)
        if kind == "blank":
            continue
        if kind == "task":
            title = " ".join(body[1:].split())
            if not title:
                continue
            if above is None:
                problems.append((line_no, TASK_FIRST))
                continue
            if above == "unread":
                continue
            if len(title) > TASK_TITLE_MAX:
                problems.append((line_no, TASK_LONG))
                continue
            if ntasks >= TASKS_MAX:
                problems.append((line_no, TASKS_MANY))
                continue
            steps[above]["tasks"].append(title)
            steps[above]["task_lines"].append(line_no)
            ntasks += 1
            continue
        if kind == "deadline":
            rest = body[len(body.split()[0]):].strip()
            if deadline is not None:
                problems.append((line_no, DEADLINE_TWICE.format(line=deadline_line)))
                continue
            try:
                found = dates.read_date_word(rest, today)
            except dates.DateWordError:
                found = None
            if found is None:
                problems.append((line_no, dates.refusal_notice("deadline", rest)))
                continue
            deadline, deadline_line = found, line_no
            continue
        parts = _stage_parts(body)
        tokens = parts.words
        size: int | None = None
        problem = None
        if parts.slot is not None and parts.slot != ESTIMATE:
            m = _SIZE_RE.fullmatch(parts.slot)
            size = int(m[1]) * (WEEK_DAYS if m[2].lower() == "w" else 1)
            if not 1 <= size <= SIZE_MAX:
                problem = SIZE_RANGE
        elif parts.slot is None and tokens and _SIZE_LIKE_RE.match(tokens[-1]):
            problem = NOT_SIZE
        name = " ".join(tokens)
        if problem is None and not name:
            problem = NO_NAME
        if problem is None and len(name) > models.STAGE_NAME_MAX:
            problem = NAME_LONG
        if problem is None and parts.alongside and not steps:
            problem = BAR_FIRST
        if problem is None and len(steps) >= models.STAGES_MAX:
            problem = STAGES_MANY
        if problem is not None:
            problems.append((line_no, problem))
            above = "unread"
            continue
        steps.append({"name": name, "line_no": line_no, "size": size, "solo": parts.solo,
                      "alongside": parts.alongside, "tasks": [], "task_lines": []})
        above = len(steps) - 1
    out = tuple(Step(s["name"], s["line_no"], s["size"], s["solo"], s["alongside"],
                     tuple(s["tasks"]), tuple(s["task_lines"])) for s in steps)
    return PlanText(out, deadline, deadline_line, tuple(problems))


# --- the line helpers (I-P1-7): rewrite a line through the one anatomy --------------------
def with_size(line: str, days: int | None) -> str:
    """The line with its size slot replaced by ` <days>` (appended when it has none) or, for
    None, removed; ` ~` is then written when the line would otherwise end in a size word, a
    size attempt or `~`, so a number in the name stays in it (R-OWN-8-1). A line that is not a
    stage line (blank, `-`, `by`) comes back unchanged. `days` is 1 to 260."""
    if days is not None and not (isinstance(days, int) and 1 <= days <= SIZE_MAX):
        raise ValueError(f"a size takes 1 to {SIZE_MAX} working days, not {days!r}")
    cleaned = models.strip_controls(line)
    if _kind(cleaned.strip()) != "stage":
        return line
    text = cleaned.rstrip()
    slot = _stage_parts(text).slot
    if slot is not None:
        text = text[:len(text) - len(slot)].rstrip()
    if days is None:
        left = _stage_parts(text).tokens
        if left and (left[-1] == ESTIMATE or _SIZE_LIKE_RE.match(left[-1])):
            return f"{text} {ESTIMATE}"
        return text
    return f"{text} {days}" if text else str(days)


def with_solo(line: str, on: bool) -> str:
    """The line with its solo mark set to `on`: unchanged when it is not a stage line or
    already is, else its indentation, `| ` when its marks hold `|`, `! ` when `on`, then the
    line after its marks (controls removed). Unchanged too when that would read as another
    kind (E5-B8-3): a solo stage named `by …` or `- …` has no spelling without its mark."""
    cleaned = models.strip_controls(line)
    if _kind(cleaned.strip()) != "stage":
        return line
    parts = _stage_parts(cleaned)
    if parts.solo == bool(on):
        return line
    out = (parts.indent + ("| " if parts.alongside else "") + ("! " if on else "")
           + cleaned[parts.marks_end:])
    return out if _kind(out.strip()) == "stage" else line


# --- history: the finished stages ---------------------------------------------------------
def words(name: str) -> frozenset[str]:
    """The comparable words of a stage name: `suggest.fold`, runs of `[a-z0-9]`, kept when
    2 or more characters, not all digits and not a stop word."""
    return frozenset(w for w in _WORD_RE.findall(suggest.fold(name))
                     if len(w) >= WORD_MIN and not w.isdigit() and w not in STOP_WORDS)


@dataclass(frozen=True)
class Finished:
    """One finished stage with its real working days, start through closed day. `board` is
    the board's name (painted), `board_key` its key (matched), `words` its stage name's words
    computed once (the index of R-E3-B8-6)."""
    project: str
    stage: str
    board: str
    days: int
    board_key: str
    words: frozenset[str]


def _real_days(start: date, closed: date, cal: Calendar) -> int:
    """Working days start through closed, both counted; a stage with none counts 1. The count
    stops past SIZE_MAX. Guards date.max overflow (B8-6, LLR-6221.2)."""
    n, d = 0, start
    while d <= closed:
        if cal.is_workday(d):
            n += 1
            if n > SIZE_MAX:
                return n
        if d == date.max:
            break
        d += _ONE
    return max(1, n)


def stage_days(stage, cal: Calendar) -> int | None:
    """The working days the ladder keeps for one stage, start through closed day: None unless
    it is `done` with a readable start and a closed day not before it, none of its start, end
    or closed an edge day, and at most SIZE_MAX days. `finished_stages` counts each stage so."""
    if stage.state != "done":
        return None
    start, closed = models.parse_iso(stage.start), models.parse_iso(stage.closed)
    if start is None or closed is None or closed < start:
        return None
    if {start, closed, models.parse_iso(stage.end)} & set(EDGE_DAYS):
        return None
    n = _real_days(start, closed, cal)
    return None if n > SIZE_MAX else n


def finished_stages(boards: Iterable[tuple[str, str, object, Calendar]]) -> list[Finished]:
    """Every `done` stage of every project (archived included) of each `(board key, board
    name, board, calendar)`, in order, with a readable start and a closed day not before it,
    none of its start, end or closed an edge day; counted on that board's calendar; a stage
    past 260 working days is left out. The list is the index P2 builds once. Never raises."""
    out: list[Finished] = []
    for board_key, board_name, board, cal in boards:
        for project in getattr(board, "projects", None) or ():
            for st in models.project_stages(project):
                n = stage_days(st, cal)
                if n is None:
                    continue
                out.append(Finished(getattr(project, "name", ""), st.name, board_name, n,
                                    board_key, words(st.name)))
    return out


@dataclass(frozen=True)
class Size:
    """A step's size; `rung` is one of `typed`, `similar`, `board`, `default`."""
    days: int
    estimated: bool
    rung: str
    basis: tuple[Finished, ...]


def _median(days: Sequence[int]) -> int:
    """The middle value; for an even count the mean of the two middle values, rounded up."""
    xs = sorted(days)
    k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2] + 1) // 2


def size_of(step: Step, finished: Sequence[Finished], board_key: str) -> Size:
    """The typed size; else the median of the finished stages on any board sharing a word with
    the step's name; else the median of the finished stages of this board; else 3."""
    if step.size is not None:
        return Size(step.size, False, "typed", ())
    step_words = words(step.name)
    if step_words:
        similar = tuple(f for f in finished if not step_words.isdisjoint(f.words))
        if similar:
            return Size(_median([f.days for f in similar]), True, "similar", similar)
    own = tuple(f for f in finished if f.board_key == board_key)
    if own:
        return Size(_median([f.days for f in own]), True, "board", own)
    return Size(DEFAULT_DAYS, True, "default", ())


# --- the calendar: slots, rows, the layout ------------------------------------------------
def _in_reach(d: date, today: date) -> bool:
    return abs((d - today).days) <= dates.LIMIT_DAYS


def busy_solo(board, project_id: str, today: date) -> tuple[tuple[date, date, str], ...]:
    """The slots other projects' solo stages hold: every solo stage of the board's projects
    other than `project_id`, not archived, not `done`, with a readable start and end both
    within `dates.LIMIT_DAYS` of `today`, as `(start, end, "<project> · <stage>")`; an `active`
    stage whose end is before `today` holds `(start, today)`. In board order. Never raises."""
    out: list[tuple[date, date, str]] = []
    for project in getattr(board, "projects", None) or ():
        if getattr(project, "id", None) == project_id or getattr(project, "archived", False):
            continue
        for st in models.project_stages(project):
            if not st.solo or st.state == "done":
                continue
            start, end = models.parse_iso(st.start), models.parse_iso(st.end)
            if start is None or end is None:
                continue
            if not (_in_reach(start, today) and _in_reach(end, today)):
                continue
            if end < today:
                if st.state != "active":
                    continue
                end = today
            out.append((start, end, f"{getattr(project, 'name', '')} · {st.name}"))
    return tuple(out)


@dataclass(frozen=True)
class Row:
    """One step dated. `wait` is the working days a solo step waited from its group's start;
    `behind` the label it starts right after; 0 and "" when it did not move."""
    step: Step
    size: Size
    start: date
    end: date
    wait: int
    behind: str


@dataclass(frozen=True)
class Schedule:
    """The dated plan. `fits` is None with no deadline or no step; `latest_start` the laid-back
    start, or the day it should have started (None when no day of the search window would
    do); `short` the working days missing, 0 when it fits."""
    rows: tuple[Row, ...]
    fits: bool | None
    latest_start: date | None
    short: int


_ORD_MIN = date.min.toordinal()
_ORD_MAX = date.max.toordinal()


class _WorkdayTable:
    """Ordinal workday lookup over `[lo, hi]` for plain `dates.Calendar` (inc12C, HLR-6220).

    Provides O(1) workday arithmetic (`first_after`, `first_on_or_after`, `last_on_or_before`,
    `add_workdays`, `workdays_between`, `window`) with exact fallback to `dates.*` outside
    `[lo, hi]`. Built once per `schedule(...)` call; no module-level state (pure, LLR-5829.1).
    """

    def __init__(self, cal: Calendar, lo: int, hi: int) -> None:
        self.cal = cal
        lo = max(_ORD_MIN, lo)
        hi = min(_ORD_MAX, max(lo, hi))
        self.lo = lo
        self.hi = hi
        weekend = cal.weekend
        wk = [0 if w in weekend else 1 for w in range(7)]
        shift = (lo - 1) % 7
        pat = wk[shift:] + wk[:shift]
        n = hi - lo + 1
        flags = (pat * (n // 7 + 1))[:n]
        for h in cal.holidays:
            ho = h.toordinal()
            if lo <= ho <= hi:
                flags[ho - lo] = 0
        self.cum = [0, *itertools.accumulate(flags)]
        self.w_ords = [lo + i for i, f in enumerate(flags) if f]
        self._n = n

    def first_after(self, o: int) -> int:
        i = o - self.lo + 1
        if 0 <= i <= self._n:
            idx = self.cum[i]
            if idx < len(self.w_ords):
                return self.w_ords[idx]
        return dates.first_workday_after(date.fromordinal(o), self.cal).toordinal()

    def first_on_or_after(self, o: int) -> int:
        i = o - self.lo
        if 0 <= i <= self._n:
            idx = self.cum[i]
            if idx < len(self.w_ords):
                return self.w_ords[idx]
        d = date.fromordinal(o)
        return o if self.cal.is_workday(d) else dates.first_workday_after(d, self.cal).toordinal()

    def last_on_or_before(self, o: int) -> int:
        i = o - self.lo + 1
        if 0 <= i <= self._n:
            idx = self.cum[i] - 1
            if idx >= 0:
                return self.w_ords[idx]
        return dates.last_workday_on_or_before(date.fromordinal(o), self.cal).toordinal()

    def add_workdays(self, o: int, n: int) -> int:
        if n == 0:
            return o
        if self.lo <= o <= self.hi:
            idx = self.cum[o - self.lo + 1] + n - 1 if n > 0 else self.cum[o - self.lo] + n
            if 0 <= idx < len(self.w_ords):
                return self.w_ords[idx]
        return dates.add_workdays(date.fromordinal(o), n, self.cal).toordinal()

    def workdays_between(self, a_o: int, b_o: int) -> int:
        if b_o < a_o:
            return -self.workdays_between(b_o, a_o)
        if b_o == a_o:
            return 0
        if self.lo - 1 <= a_o and b_o <= self.hi:
            return self.cum[b_o - self.lo + 1] - self.cum[a_o - self.lo + 1]
        return dates.workdays_between(date.fromordinal(a_o), date.fromordinal(b_o), self.cal)

    def window(self, top_o: int, floor_o: int | None) -> list[int]:
        if self.lo <= top_o <= self.hi:
            top_end = self.cum[top_o - self.lo + 1]
            start_idx = top_end - SCAN_BACK
            if floor_o is not None:
                if floor_o >= self.lo:
                    start_idx = max(start_idx, self.cum[floor_o - self.lo])
                elif self.lo > _ORD_MIN:
                    return [d.toordinal() for d in _window(
                        date.fromordinal(top_o), date.fromordinal(floor_o), self.cal
                    )]
            if start_idx >= 0 or self.lo == _ORD_MIN:
                return self.w_ords[max(0, start_idx):top_end]
        return [d.toordinal() for d in _window(
            date.fromordinal(top_o),
            None if floor_o is None else date.fromordinal(floor_o),
            self.cal,
        )]


def _first_on_or_after(d: date, cal: Calendar) -> date:
    """First working day on or after `d`, safe when `d == date.min` (B8-6, LLR-6221.1)."""
    return d if cal.is_workday(d) else dates.first_workday_after(d, cal)


def _blocks(busy: Sequence[tuple[date, date, str]], cal: Calendar,
            wd: _WorkdayTable | None = None):
    """The busy intervals as working-day blocks: an interval holding no working day, or
    ending before it starts, is dropped. Safe on `date.min` (B8-6, LLR-6221.1)."""
    out = []
    if wd is not None:
        for start, end, label in busy:
            if end < start:
                continue
            a_o = wd.first_on_or_after(start.toordinal())
            b_o = wd.last_on_or_before(end.toordinal())
            if a_o <= b_o:
                out.append((date.fromordinal(a_o), date.fromordinal(b_o), label))
        return out
    for start, end, label in busy:
        if end < start:
            continue
        a = _first_on_or_after(start, cal)
        b = dates.last_workday_on_or_before(end, cal)
        if a <= b:
            out.append((a, b, label))
    return out


def _blocks_ords(busy: Sequence[tuple[date, date, str]], wd: _WorkdayTable):
    """Ordinal working-day blocks for the fast `_WorkdayTable` schedule path."""
    out = []
    for start, end, label in busy:
        if end < start:
            continue
        a_o = wd.first_on_or_after(start.toordinal())
        b_o = wd.last_on_or_before(end.toordinal())
        if a_o <= b_o:
            out.append((a_o, b_o, label))
    return out


def _layout_ords_end(steps: Sequence[Step], sizes: Sequence[Size],
                     blocks: list[tuple[int, int, str]], wd: _WorkdayTable,
                     first_o: int) -> int:
    """Fast ordinal end-date computation for bisection `fits()` (avoids Row/date allocation)."""
    placed: list[tuple[int, int, str]] = []
    gstart_o, gend_o = first_o, 0
    max_end = first_o
    for i, (step, size) in enumerate(zip(steps, sizes)):
        if i > 0 and not step.alongside:
            gstart_o, gend_o = wd.first_after(gend_o), 0
        start_o = gstart_o
        delta = size.days - 1
        end_o = wd.add_workdays(start_o, delta)
        if step.solo:
            while True:
                best_end = 0
                for b0, b1, _ in blocks:
                    if b0 <= end_o and start_o <= b1 and b1 > best_end:
                        best_end = b1
                for b0, b1, _ in placed:
                    if b0 <= end_o and start_o <= b1 and b1 > best_end:
                        best_end = b1
                if not best_end:
                    break
                start_o = wd.first_after(best_end)
                end_o = wd.add_workdays(start_o, delta)
            placed.append((start_o, end_o, step.name))
        if gend_o == 0 or end_o > gend_o:
            gend_o = end_o
        if end_o > max_end:
            max_end = end_o
    return max_end


def _layout_ords(steps: Sequence[Step], sizes: Sequence[Size],
                 blocks: list[tuple[int, int, str]], wd: _WorkdayTable,
                 first_o: int) -> tuple[Row, ...]:
    """Fast ordinal layout materializing `Row` records using `_WorkdayTable`."""
    rows: list[Row] = []
    placed: list[tuple[int, int, str]] = []
    gstart_o, gend_o = first_o, 0
    from_ord = date.fromordinal
    for i, (step, size) in enumerate(zip(steps, sizes)):
        if i > 0 and not step.alongside:
            gstart_o, gend_o = wd.first_after(gend_o), 0
        start_o, behind = gstart_o, ""
        delta = size.days - 1
        end_o = wd.add_workdays(start_o, delta)
        if step.solo:
            while True:
                best_end, best_lbl = 0, ""
                for b0, b1, lbl in blocks:
                    if b0 <= end_o and start_o <= b1 and b1 > best_end:
                        best_end, best_lbl = b1, lbl
                for b0, b1, lbl in placed:
                    if b0 <= end_o and start_o <= b1 and b1 > best_end:
                        best_end, best_lbl = b1, lbl
                if not best_end:
                    break
                start_o = wd.first_after(best_end)
                end_o = wd.add_workdays(start_o, delta)
                behind = best_lbl
            placed.append((start_o, end_o, step.name))
        wait = wd.workdays_between(gstart_o, start_o)
        if gend_o == 0 or end_o > gend_o:
            gend_o = end_o
        rows.append(Row(step, size, from_ord(start_o), from_ord(end_o),
                        wait, behind if wait else ""))
    return tuple(rows)


def _layout(steps: Sequence[Step], sizes: Sequence[Size], blocks, cal: Calendar,
            first: date, wd: _WorkdayTable | None = None) -> tuple[Row, ...]:
    """Groups in line order, each starting the working day after the group above ends; each
    step spans its size in working days from its group's start; a solo step moves past the
    block or earlier solo step in its way that ends last, until its whole span is clear."""
    if wd is not None:
        b_ords = [(a.toordinal(), b.toordinal(), lbl) for a, b, lbl in blocks]
        return _layout_ords(steps, sizes, b_ords, wd, first.toordinal())
    rows: list[Row] = []
    placed: list[tuple[date, date, str]] = []
    gstart, gend = first, None
    for i, (step, size) in enumerate(zip(steps, sizes)):
        if i > 0 and not step.alongside:
            gstart, gend = dates.first_workday_after(gend, cal), None
        start, behind = gstart, ""
        end = dates.add_workdays(start, size.days - 1, cal)
        if step.solo:
            while True:
                hits = [b for b in blocks + placed if b[0] <= end and start <= b[1]]
                if not hits:
                    break
                hit = max(hits, key=lambda blk: blk[1])
                start = dates.first_workday_after(hit[1], cal)
                end = dates.add_workdays(start, size.days - 1, cal)
                behind = hit[2]
            placed.append((start, end, step.name))
        wait = dates.workdays_between(gstart, start, cal)
        gend = end if gend is None else max(gend, end)
        rows.append(Row(step, size, start, end, wait, behind if wait else ""))
    return tuple(rows)


def _window(top: date, floor: date | None, cal: Calendar,
            wd: _WorkdayTable | None = None) -> list[date]:
    """The search window (R-E3-B8-6): at most SCAN_BACK working days from `top` down, none
    before `floor` (None: no floor), in ascending order. `top` is a working day. Guards
    `date.min` underflow (B8-6, LLR-6221.2)."""
    if wd is not None:
        ords = wd.window(top.toordinal(), None if floor is None else floor.toordinal())
        return [date.fromordinal(o) for o in ords]
    out, d = [], top
    while len(out) < SCAN_BACK and (floor is None or d >= floor):
        if cal.is_workday(d):
            out.append(d)
        if d == date.min:
            break
        d -= _ONE
    return out[::-1]


def _latest_fit(fits, cand):
    """The latest candidate whose layout fits, given that the first candidate's does and the
    last's does not: a bisection."""
    a, b = 0, len(cand) - 1
    while b - a > 1:
        m = (a + b) // 2
        if fits(cand[m]):
            a = m
        else:
            b = m
    return cand[a]


def _make_table(steps: Sequence[Step], sizes: Sequence[Size],
                busy: Sequence[tuple[date, date, str]], cal: Calendar,
                today: date, deadline: date | None) -> _WorkdayTable | None:
    """Build a compact `_WorkdayTable` for plain `Calendar`, or None for subclasses."""
    if type(cal) is not Calendar:
        return None
    t_ord = today.toordinal()
    refs = [t_ord]
    if deadline is not None and abs(deadline.toordinal() - t_ord) <= dates.LIMIT_DAYS:
        refs.append(deadline.toordinal())
    for s, e, _ in busy:
        if e < s:
            continue
        so, eo = s.toordinal(), e.toordinal()
        if abs(so - t_ord) <= dates.LIMIT_DAYS:
            refs.append(so)
        if abs(eo - t_ord) <= dates.LIMIT_DAYS:
            refs.append(eo)
    wk_per_week = 7 - len(cal.weekend)
    scale = (7 // wk_per_week) + 2
    total_days = sum(sz.days for sz in sizes)
    pad_back = (SCAN_BACK + total_days + 60) * scale
    pad_fwd = (total_days + len(busy) * 30 + 120) * scale
    return _WorkdayTable(cal, min(refs) - pad_back, max(refs) + pad_fwd)


def schedule(steps: Sequence[Step], sizes: Sequence[Size],
             busy: Sequence[tuple[date, date, str]], cal: Calendar, today: date,
             deadline: date | None) -> Schedule:
    """Lay the plan from the first day (`today` when working, else the next working day).
    With a deadline, the limit is the deadline or the working day before it: the plan fits
    when the forward layout ends by it, and is then laid from the latest start that still
    ends by it (a bisection over a window of at most 520 working days; from the first day
    when no day of the window does). Else the forward layout is kept, `short` counts the
    working days after the limit through its end, and `latest_start` is the day it should
    have started (the same bisection, downward; None when no day of the window clears the
    slots). Never raises for a `today` and slots within `dates.LIMIT_DAYS` of it."""
    if not steps:
        return Schedule((), None, None, 0)
    wd = _make_table(steps, sizes, busy, cal, today, deadline)
    if wd is not None:
        b_ords = _blocks_ords(busy, wd)
        first_o = wd.first_on_or_after(today.toordinal())
        rows = _layout_ords(steps, sizes, b_ords, wd, first_o)
        if deadline is None:
            return Schedule(rows, None, None, 0)
        limit_o = wd.last_on_or_before(deadline.toordinal())
        bare_end_o = _layout_ords_end([_unsolo(s) for s in steps], sizes, [], wd, first_o)
        total = wd.workdays_between(first_o, bare_end_o) + 1
        try:
            latest_o = wd.add_workdays(limit_o, -(total - 1))
        except (OverflowError, ValueError):
            latest_o = _ORD_MIN

        def fits_o(start_o: int) -> bool:
            return _layout_ords_end(steps, sizes, b_ords, wd, start_o) <= limit_o

        rows_end_o = max(r.end.toordinal() for r in rows)
        if rows_end_o <= limit_o:
            cand = wd.window(latest_o, first_o)
            if not cand:
                start_o = first_o
            elif fits_o(cand[-1]):
                start_o = cand[-1]
            elif cand[0] != first_o and not fits_o(cand[0]):
                start_o = first_o
            else:
                start_o = _latest_fit(fits_o, cand)
            return Schedule(_layout_ords(steps, sizes, b_ords, wd, start_o),
                            True, date.fromordinal(start_o), 0)
        short = wd.workdays_between(limit_o, rows_end_o)
        if first_o <= _ORD_MIN:
            return Schedule(rows, False, None, short)
        try:
            prev_first_o = wd.add_workdays(first_o, -1)
        except (OverflowError, ValueError):
            return Schedule(rows, False, None, short)
        cand = wd.window(min(latest_o, prev_first_o), None)
        if not cand or not fits_o(cand[0]):
            found = None
        elif fits_o(cand[-1]):
            found = date.fromordinal(cand[-1])
        else:
            found = date.fromordinal(_latest_fit(fits_o, cand))
        return Schedule(rows, False, found, short)

    blocks = _blocks(busy, cal)
    first = _first_on_or_after(today, cal)
    rows = _layout(steps, sizes, blocks, cal, first)
    if deadline is None:
        return Schedule(rows, None, None, 0)
    limit = dates.last_workday_on_or_before(deadline, cal)
    bare = _layout([_unsolo(s) for s in steps], sizes, [], cal, first)
    total = dates.workdays_between(first, max(r.end for r in bare), cal) + 1
    try:
        latest = dates.add_workdays(limit, -(total - 1), cal)    # ignoring every slot
    except (OverflowError, ValueError):
        latest = date.min

    def fits(start: date) -> bool:
        return max(r.end for r in _layout(steps, sizes, blocks, cal, start)) <= limit

    if max(r.end for r in rows) <= limit:
        cand = _window(latest, first, cal)
        if not cand:
            start = first
        elif fits(cand[-1]):
            start = cand[-1]
        elif cand[0] != first and not fits(cand[0]):
            start = first
        else:
            start = _latest_fit(fits, cand)
        return Schedule(_layout(steps, sizes, blocks, cal, start), True, start, 0)
    short = dates.workdays_between(limit, max(r.end for r in rows), cal)
    if first == date.min:
        return Schedule(rows, False, None, short)
    try:
        prev_first = dates.add_workdays(first, -1, cal)
    except (OverflowError, ValueError):
        return Schedule(rows, False, None, short)
    cand = _window(min(latest, prev_first), None, cal)
    if not cand or not fits(cand[0]):
        found = None
    elif fits(cand[-1]):
        found = cand[-1]
    else:
        found = _latest_fit(fits, cand)
    return Schedule(rows, False, found, short)


def _unsolo(step: Step) -> Step:
    """The step as if it were not solo: the length of the plan ignoring every slot."""
    return Step(step.name, step.line_no, step.size, False, step.alongside, step.tasks,
                step.task_lines)


# --- the keep's records ---------------------------------------------------------------------
def plan_records(schedule: Schedule, project_id: str,
                 phase: str) -> tuple[list[dict], list[models.Task]]:
    """One stored stage dict per row, in order, built through
    `models.normalise_stage_entry` (so the loader returns each unchanged): keys `id`, `name`,
    `start`, `end`, `state` (`planned`), `closed` (None), then `"solo": true` for a solo step;
    a fresh 8-hex id, unique in the plan. And one Task per task title, in line order, dated as
    its stage."""
    stages: list[dict] = []
    tasks: list[models.Task] = []
    used: set[str] = set()
    for row in schedule.rows:
        sid = models._new_id()
        while sid in used:
            sid = models._new_id()
        used.add(sid)
        start, end = row.start.isoformat(), row.end.isoformat()
        stages.append(models.normalise_stage_entry(
            {"id": sid, "name": row.step.name, "start": start, "end": end,
             "state": "planned", "closed": None, "solo": row.step.solo}))
        for title in row.step.tasks:
            tasks.append(models.Task(title=title, project_id=project_id, phase=phase,
                                     start_date=start, due_date=end, stage=sid))
    return stages, tasks
