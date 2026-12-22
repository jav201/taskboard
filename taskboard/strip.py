"""The one-line when strip on `d` (incS1; I-S1-1).

One docked one-line input at the bottom of the main screen (above the status
bar and key bar), never a modal, one strip at a time.  The pure preview
`echo_due(board, task_or_none, text, today) -> Echo` computes exactly what
Enter will do, without touching the board, and its text is painted in a one-row
markup-inert Static.  Dates are read ONLY through `dates.read_date_word`; every
refusal's words come from `dates.refusal_notice`.  The one cleaning rule
(`clean_line`, R-E1-2 / R-E2-1) lives in `WhenStripInput` and covers typed
text, bracketed paste (`events.Paste`) and `ctrl+v`, and is shared by every
strip kind (incS2 extends this widget, never a second one: R-E3-2).  The
entry log's line on `E` is its third kind, `entry` (batch 2026-12-17-batch-03
incG2, I-G2-2): the pure `echo_entry(board, selection, text, today)`.

Requirements: HLR-5652, HLR-5653, HLR-5654, HLR-5655, HLR-5657, HLR-5659;
LLR-5652.1-.3, LLR-5653.1-.7, LLR-5654.1-.6, LLR-5655.1-.3, LLR-5657.1-.5,
LLR-5659.1-.3, LLR-5659.5.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from rich.cells import cell_len, set_cell_size
from rich.text import Text
from textual import events
from textual.binding import Binding
from textual.containers import Vertical
from textual.widgets import Input, Static

from . import dates, entries, models
from .models import _md, parse_iso, plan_move, project_end, resolve_mode
from .keymap import key_line
from .views import GRID_MONTHS

# The one cap shared by every strip kind (I-S1-1 / R-E1-2 / R-E2-1).
STRIP_MAX_CHARS = 200

# The add strip's exact texts (incS2; Definitions / examples.json).
ADD_PLACEHOLDER = "Call the printer fri"
ADD_EMPTY_ECHO = "a title, then a date word if wanted"
ADD_EMPTY_REFUSAL = "Nothing added: the line has no title."

# The entry strip's exact texts (incG2; examples.json `placeholder`, `cue`,
# `hint.pairs`). No `⇥ form` pair: the entry form is not in incG2.
ENTRY_PLACEHOLDER = entries.MESSAGES["placeholder"]
ENTRY_CUE = entries.MESSAGES["cue"]
ENTRY_HINT_PAIRS = [("b:", "roadblock"), ("n:", "note"), ("t:", "task"),
                    ("r:", "resolve"), ("@", "owner"), ("+", "stakeholder"),
                    ("next", "<day>"), ("↵", "log it"), ("esc", "close")]

_LINEBREAKS = re.compile(r"\r\n|\r|\n")
_WHITESPACE_RUN = re.compile(r"\s+")


@dataclass
class WhenPlan:
    """The commit payload stored in `Echo.plan` (E3-S1-7)."""

    kind: str                       # "cascade" | "set" | "clear"
    field: str                      # "due" | "start"
    target_iso: str | None          # resolved ISO date, None for a clear
    sd: int                         # stored cascade start delta (0 for set/clear)
    dd: int                         # stored cascade due delta (0 for set/clear)
    old_iso: str | None             # pre-commit stored date, or None


@dataclass
class Echo:
    """What the strip shows before Enter (I-S1-1)."""

    text: str
    ok: bool
    plan: object | None = None


@dataclass
class AddPlan:
    """The add strip's commit payload stored in `Echo.plan` (incS2)."""

    title: str
    due_date: str | None          # ISO YYYY-MM-DD, or None for no due
    project_id: str | None        # landing project id, None for Inbox
    phase: str                    # board.phases[0]


@dataclass
class EntryPlan:
    """The entry strip's commit payload stored in `Echo.plan` (incG2): the
    fields the committed entry is written with (`examples.json plans.*`), plus
    the trailing due of a `task` line. Dates are ISO strings."""

    kind: str                     # roadblock | note | task | followup | resolved
    project_id: str
    stage: str | None             # a follow-up/resolution keeps its roadblock's stage
    at: str
    text: str
    owner: str | None
    next: str | None
    stakeholders: list[str]
    parent: str | None
    task_id: str | None = None    # set at commit, once the task exists
    due: str | None = None        # a `task` line's due, None otherwise


def clean_line(raw: str) -> str:
    """The one shared cleaning rule (R-E1-2 / R-E2-1): CR, LF or CRLF read as
    one space; `models.strip_controls`; whitespace runs (tab included) collapsed
    to one space; outer whitespace stripped; cut to `STRIP_MAX_CHARS`.

    Non-ASCII printable characters stay as typed so the parser refuses them.
    """
    spaced = _LINEBREAKS.sub(" ", raw) if raw else ""
    no_controls = models.strip_controls(spaced)
    return " ".join(no_controls.split())[:STRIP_MAX_CHARS]


def parse_when(raw: str) -> tuple[str, str, str]:
    """Clean and split the strip text into `(kind, field, word)`.

    kind is `"empty" | "clear" | "date"`; a leading `start` word (any case)
    followed by non-empty text selects the start field; `none` (any case) is
    the clear word and is never a date word; a bare `start` stays a due word.
    """
    s = clean_line(raw).strip()
    if not s:
        return "empty", "due", ""
    if s.casefold() == "none":
        return "clear", "due", "none"
    parts = s.split(None, 1)
    if parts[0].casefold() == "start" and len(parts) == 2 and parts[1].strip():
        field, word = "start", parts[1].strip()
    else:
        field, word = "due", s
    if word.casefold() == "none":
        return "clear", field, word
    return "date", field, word


def _plan_payload(kind: str, field: str, target: date | None,
                  sd: int, dd: int, old: date | None) -> WhenPlan:
    return WhenPlan(
        kind=kind,
        field=field,
        target_iso=target.isoformat() if target is not None else None,
        sd=sd,
        dd=dd,
        old_iso=old.isoformat() if old is not None else None,
    )


def echo_due(board, task_or_none, text: str, today: date) -> Echo:
    """Pure preview of the due/start strip text (I-S1-1).

    Reads dates ONLY through `dates.read_date_word` (never passes `none`),
    builds refusals ONLY with `dates.refusal_notice`, and plans only with
    `plan_move` / `resolve_mode` / `project_end`.  Never writes the board,
    its projects or the board file.
    """
    if task_or_none is None:
        return Echo("", False, None)

    task = task_or_none
    kind, field, word = parse_when(text)
    title = task.title
    stored_start = parse_iso(task.start_date)
    stored_due = parse_iso(task.due_date)
    # a milestone has ONE date, its due: a start-only milestone's stored start
    # is that due for a date word (LLR-5656.4), so a word for that date is
    # unchanged instead of inventing a due or reporting a move that never was
    due_base = stored_due
    if kind == "date" and field == "due" and task.milestone and stored_due is None:
        due_base = stored_start
    old = due_base if field == "due" else stored_start
    old_s = _md(old) if old is not None else "none"

    def unchanged(body: str) -> Echo:
        return Echo(body, False, None)

    def refusal_notice_for(field_name: str, word_text: str) -> Echo:
        return Echo(dates.refusal_notice(field_name, word_text), False, None)

    def ends_clause(before: date | None, after: date | None) -> str:
        if before == after:
            return ""
        fmt = lambda d: _md(d) if d is not None else "no due"
        return f" · ends {fmt(before)} → {fmt(after)}"

    # ANY `start` word on a milestone is refused here, before empty, clear or
    # date handling (so `start none` cannot clear a milestone's start).
    if field == "start" and task.milestone:
        return unchanged("A milestone has one date, its due — type the date word alone")

    if kind == "empty":
        body = (f"due of {title} · now {_md(stored_due) if stored_due else 'none'}"
                " · type a date word, none clears it, or start <date word> sets the start")
        return unchanged(body)

    if kind == "clear":
        if old is None:
            return unchanged(f"{field} of {title}: none (unchanged) · ↵ keeps it")
        ends_before = project_end(board, task.project_id)
        ends_after = (project_end(board, task.project_id,
                                  {task.id: (stored_start, None)})
                      if field == "due" else ends_before)
        body = (f"{field} of {title}: {old_s} → none · pushes nothing"
                f"{ends_clause(ends_before, ends_after)} · ↵ clears it")
        return Echo(body, True,
                    _plan_payload("clear", field, None, 0, 0, old))

    # a date word, read through the one parser
    try:
        when = dates.read_date_word(word, today)
    except dates.DateWordError:
        return refusal_notice_for(field, word)
    if when is None:                    # unreachable: word is non-empty
        return refusal_notice_for(field, word)

    if (field == "due" and not task.milestone and stored_start is not None
            and when < stored_start):
        return unchanged(f"due {_md(when)} is before the start of {title} "
                         f"({_md(stored_start)}) · ↵ does nothing")
    if (field == "start" and not task.milestone and stored_due is not None
            and when > stored_due):
        return unchanged(f"start {_md(when)} is after the due of {title} "
                         f"({_md(stored_due)}) · ↵ does nothing")

    if when == old:
        return unchanged(f"{field} of {title}: {_md(when)} (unchanged) · ↵ keeps it")

    if field == "due":
        sd, dd = 0, (when - (due_base or today)).days
    else:
        sd, dd = (when - (stored_start or today)).days, 0

    if sd == 0 and dd == 0:                     # absent field given today's date
        ends_before = project_end(board, task.project_id)
        ends_after = (project_end(board, task.project_id,
                                  {task.id: (stored_start, when)})
                      if field == "due" else ends_before)
        body = (f"{field} of {title}: {old_s} → {_md(when)} (+0 wd)"
                f" · pushes nothing{ends_clause(ends_before, ends_after)} · ↵ sets it")
        return Echo(body, True, _plan_payload("set", field, when, 0, 0, old))

    plan = plan_move(board, task.id, sd, dd, resolve_mode(board, task.id), today)
    ns, nd = plan.moved[task.id]
    new = nd if field == "due" else ns
    others = sorted((t for t in plan.moved if t != task.id
                     and plan.moved[t] != (None, None)),
                    key=lambda t: (plan.moved[t][1] is None,
                                   plan.moved[t][1] or date.min))
    names = [board.task_by_id(t).title for t in others]
    if names:
        push = " · pushes " + ", ".join(names[:3]) + (
            f" and {len(names) - 3} more" if len(names) > 3 else "")
    else:
        push = " · pushes nothing"
    ends = ""
    if plan.project_end_before != plan.project_end_after:
        before = plan.project_end_before
        after = plan.project_end_after
        ends = (f" · ends {_md(before) if before else 'no due'} → "
                f"{_md(after) if after else 'no due'}")
    body = (f"{field} of {title}: {old_s} → {_md(new)} ({plan.lead_wd:+d} wd)"
            f"{push}{ends} · ↵ sets it")
    return Echo(body, True, _plan_payload("cascade", field, new, sd, dd, old))


def _date_label(d: date) -> str:
    """`<Mon D>` from the locale-free month table (views.GRID_MONTHS)."""
    return f"{GRID_MONTHS[d.month - 1]} {d.day}"


def read_add_line(text: str, today: date) -> tuple[str, str, date | None]:
    """Clean and read the add strip's line (incS2, HLR-5662).

    Returns `(cleaned, title, due)`.  The due is the longest trailing date
    word — two words then one — read only through `dates.read_date_word` and
    only when at least one word remains before it as the title; a two-word
    tail that does not read falls back to the last word alone.  `DateWordError`
    means "not a date word" and leaves the word in the title with no due.
    There is no second parser and no size/duration concept.
    """
    cleaned = clean_line(text)
    words = cleaned.split()
    if not words:
        return cleaned, "", None
    for tail_len in (2, 1):
        if len(words) <= tail_len:
            continue
        candidate = " ".join(words[-tail_len:])
        try:
            due = dates.read_date_word(candidate, today)
        except dates.DateWordError:
            continue
        if due is not None:
            return cleaned, " ".join(words[:-tail_len]), due
    return cleaned, cleaned, None


def _landing_project(board, task_or_none, focused_project_id: str | None):
    """The landing project (R-E1-3): focused project when F is on, else the
    selected task's project when it has one on the board, else Inbox (None)."""
    if focused_project_id is not None:
        proj = board.project_by_id(focused_project_id)
        if proj is not None:
            return proj
    if task_or_none is not None and task_or_none.project_id:
        proj = board.project_by_id(task_or_none.project_id)
        if proj is not None:
            return proj
    return None


def echo_add(board, task_or_none, text: str, today: date,
             focused_project_id: str | None = None) -> Echo:
    """Pure echo/plan for the add strip (incS2, I-S1-1; HLR-5663).

    Computed without touching the board.  The plan is an `AddPlan` even when
    `ok` is False (empty line: title `""`, no due, the landing project and
    phase) per R-E2-2.
    """
    _, title, due = read_add_line(text, today)
    phase = board.phases[0] if board.phases else models.DEFAULT_PHASES[0]
    proj = _landing_project(board, task_or_none, focused_project_id)
    plan = AddPlan(title=title,
                   due_date=due.isoformat() if due is not None else None,
                   project_id=proj.id if proj is not None else None,
                   phase=phase)
    if not title:
        return Echo(ADD_EMPTY_ECHO, False, plan)
    project_name = proj.name if proj is not None else "Inbox"
    body = f"new task {title} · in {project_name} · {phase}"
    if due is not None:
        body += f" · due {_date_label(due)}"
    return Echo(body, True, plan)


def add_outcome(board, plan: AddPlan) -> str:
    """The exact outcome text for a committed add plan, without ` · u undo`."""
    proj = board.project_by_id(plan.project_id) if plan.project_id else None
    project_name = proj.name if proj is not None else "Inbox"
    text = f"Added {plan.title} · in {project_name}"
    if plan.due_date:
        text += f" · due {_date_label(date.fromisoformat(plan.due_date))}"
    return text


def _person_name(people: dict, handle: str, mail: bool = False) -> str:
    """A person as an echo shows them: the name, `Name <email>` for a
    stakeholder with an email (read, never sent); the handle when unknown."""
    person = people.get(handle)
    if person is None:
        return handle
    email = getattr(person, "email", "") if mail else ""
    return f"{person.name} <{email}>" if email else person.name


def _log_full(project) -> bool:
    """A stored list at or over `ENTRIES_MAX` takes no more (LLR-5717.7, R-E5-3):
    one more would make the whole value unreadable to the one reader, and an
    over-cap list is never replaced — its entries stay on disk."""
    raw = project.extra.get("entries") if isinstance(project.extra, dict) else None
    return isinstance(raw, list) and len(raw) >= entries.ENTRIES_MAX


def echo_entry(board, selection, text: str, today: date) -> Echo:
    """Pure echo/plan of the entry strip (I-G2-2; HLR-5714..5717). Refusals in
    the pinned order (E3-G2-6): no target -> the cue for a line with no text
    (but `r:`) -> the first parse error -> the kind refusal -> a full log ->
    ok. Never writes the board, its projects or a file."""
    target = entries.entry_target(board, selection, today)
    if target is None:
        return Echo(entries.MESSAGES["no_target"], False, None)
    project, stage, sel_entry = target
    people = getattr(board, "people", None)
    people = people if isinstance(people, dict) else {}
    r = entries.parse_entry(text, people, today)
    if not r["text"] and r["kind"] != "resolved":
        return Echo(ENTRY_CUE, False, None)
    if r["errors"]:
        return Echo(r["errors"][0], False, None)
    open_rbs = entries.open_roadblocks(project, today)
    block = None
    if sel_entry is not None and sel_entry.kind == "roadblock":
        block = next((rb for rb in open_rbs if rb.entry.id == sel_entry.id), None)
    stake = ""
    if r["stakeholders"]:
        stake = " · stakeholder " + ", ".join(
            _person_name(people, h, mail=True) for h in r["stakeholders"])
    nxt = r["next"]

    def plan(kind, stage_id, next_iso, parent=None, due=None):
        return EntryPlan(kind=kind, project_id=project.id, stage=stage_id,
                         at=today.isoformat(), text=r["text"], owner=r["owner"],
                         next=next_iso, stakeholders=list(r["stakeholders"]),
                         parent=parent, due=due)

    if r["kind"] == "resolved":
        if block is None:
            return Echo(entries.MESSAGES["resolve_needs_roadblock"], False, None)
        if _log_full(project):
            return Echo(entries.MESSAGES["entries_full"], False, None)
        rb = block.entry
        cal_for = getattr(board, "calendar_for", None)
        cal = cal_for(project.id) if cal_for is not None else models.board_calendar(board)
        opened = models.parse_iso(rb.at)
        days = max(0, models._workdays_between(opened, today, cal)) if opened is not None else 0
        body = f"resolves «{rb.text}» · open {days} wd"
        if r["text"]:
            body += f" · «{r['text']}»"
        if stage is not None:               # a deleted stage: no stage clause
            others = [o for o in open_rbs if o.entry.stage == rb.stage and o.entry.id != rb.id]
            if others:
                body += f" · {stage.name} stays blocked ({len(others)} more)"
            else:
                body += f" · {stage.name} back on track"
        body += stake
        return Echo(body, True, plan("resolved", rb.stage,
                                     nxt.isoformat() if nxt else None, parent=rb.id))

    if r["kind"] == "note" and block is not None:
        if _log_full(project):
            return Echo(entries.MESSAGES["entries_full"], False, None)
        rb = block.entry
        body = (f"follow-up on «{rb.text}» · «{r['text']}» · "
                + (f"next follow-up {entries.day_label(nxt)}" if nxt
                   else "no new date (add next <day>)"))
        if block.silent_days is not None:
            body += " · clears «no follow-up»"
        body += stake
        return Echo(body, True, plan("followup", rb.stage,
                                     nxt.isoformat() if nxt else None, parent=rb.id))

    if stage is None:
        # a selected entry on a deleted stage: only a follow-up or a resolution lands
        return Echo(entries.MESSAGES["no_target"], False, None)
    if _log_full(project):
        return Echo(entries.MESSAGES["entries_full"], False, None)
    where = f"{stage.name} ({project.name})"

    if r["kind"] == "roadblock":
        follow = nxt or dates.add_workdays(today, entries.DEFAULT_FOLLOW_WD,
                                           models.project_calendar(board, project.id))
        default = "" if nxt else f" ({entries.DEFAULT_FOLLOW_WD} wd, default)"
        owner = (f"owner {_person_name(people, r['owner'])}" if r["owner"]
                 else "no owner")
        body = (f"roadblock «{r['text']}» · in {where} · {owner} · "
                f"follow-up {entries.day_label(follow)}{default}{stake} · "
                f"the stage turns blocked")
        return Echo(body, True, plan("roadblock", stage.id, follow.isoformat()))

    if r["kind"] == "task":
        due = r["due"]
        body = (f"new task «{r['text']}» · in {where} · "
                f"{'due ' + entries.day_label(due) if due else 'no due'}{stake}")
        return Echo(body, True, plan("task", stage.id, nxt.isoformat() if nxt else None,
                                     due=due.isoformat() if due else None))

    body = f"note «{r['text']}» · in {where} · {entries.day_label(today)}{stake}"
    return Echo(body, True, plan("note", stage.id, nxt.isoformat() if nxt else None))


def entry_outcome(board, plan: EntryPlan) -> str:
    """The exact outcome of a committed entry plan, without ` · u undo`
    (LLR-5719.2)."""
    project = board.project_by_id(plan.project_id)
    stage = next((s for s in models.project_stages(project) if s.id == plan.stage), None)
    where = stage.name if stage is not None else entries.STAGE_GONE
    if plan.kind == "roadblock":
        text = f"Logged roadblock «{plan.text}» · {where} is blocked"
        return text + (" · no owner" if plan.owner is None else "")
    if plan.kind == "note":
        return f"Noted «{plan.text}» · {where}"
    if plan.kind == "task":
        return f"Added task «{plan.text}» · {where}"
    parent = next((e for e in entries.project_entries(project) if e.id == plan.parent), None)
    rb_text = parent.text if parent is not None else ""
    if plan.kind == "resolved":
        return f"Resolved «{rb_text}»"
    text = f"Follow-up on «{rb_text}»"
    if plan.next:
        text += f" · next {entries.day_label(date.fromisoformat(plan.next))}"
    return text


def _cut(text: str, width: int) -> str:
    """Cut `text` to `width` cells with `…` as the last cell (`views.clip`)."""
    if width <= 0:
        return ""
    if cell_len(text) <= width:
        return text
    return set_cell_size(text, width - 1) + "…"


class WhenStripInput(Input):
    """The shared one-line Input subclass of the strip (R-E3-2).

    Cleaning lives here: typed printable characters, bracketed paste
    (`events.Paste`) and `ctrl+v` (`action_paste`) all pass through the one
    `clean_line` rule; the displayed value is the cleaned text, at most
    `STRIP_MAX_CHARS` characters.
    """

    BINDINGS = [
        # Textual 8.2.8 aliases `ctrl+m` to `enter` for display, not for
        # binding dispatch; bind it explicitly so the Windows CR path
        # submits the strip through the Input's own submit event
        # (LLR-5659.3).
        Binding("ctrl+m", "submit", "Submit", show=False),
    ]

    def __init__(self, **kwargs) -> None:
        kwargs.setdefault("compact", True)
        super().__init__(**kwargs)

    # -- cleaning entry points -------------------------------------------------
    def _soft_clean(self, raw: str) -> str:
        """Clean a typed chunk without stripping the space the user is typing."""
        if not raw:
            return ""
        spaced = _LINEBREAKS.sub(" ", raw)
        no_controls = models.strip_controls(spaced)
        return _WHITESPACE_RUN.sub(" ", no_controls)

    def _typed_insert(self, raw: str) -> None:
        text = self._soft_clean(raw)
        if not text:
            return
        value = self.value
        start, end = sorted(self.selection)
        new_value = (value[:start] + text + value[end:])[:STRIP_MAX_CHARS]
        if new_value != value:
            self.value = new_value
        self.cursor_position = min(start + len(text), len(new_value))

    def _insert_cleaned(self, raw: str) -> None:
        raw = raw or ""
        value = self.value
        start, end = sorted(self.selection)
        combined = value[:start] + raw + value[end:]
        cleaned = clean_line(combined)
        if end >= len(value):
            pos = len(cleaned)
        else:
            pos = min(len(cleaned), start + len(clean_line(raw)))
        if cleaned != value:
            self.value = cleaned
        self.cursor_position = min(pos, len(cleaned))

    def insert_text_at_cursor(self, text: str) -> None:
        self._insert_cleaned(text)

    def _on_paste(self, event: events.Paste) -> None:
        if event.text:
            self._insert_cleaned(event.text)
        event.stop()
        event.prevent_default()

    # Public alias for callers/tests that dispatch the Textual event directly.
    def on_paste(self, event: events.Paste) -> None:
        self._on_paste(event)

    def action_paste(self) -> None:
        text = self.app.clipboard
        if text:
            self._insert_cleaned(text)

    async def _on_key(self, event: events.Key) -> None:
        self._restart_blink()
        if event.is_printable and event.character is not None:
            event.stop()
            event.prevent_default()
            self._typed_insert(event.character)
        else:
            await super()._on_key(event)


class WhenStrip(Vertical):
    """The one docked when strip widget (I-S1-1): the input plus its echo row."""

    DEFAULT_CSS = """
    WhenStrip {
        height: 2;
        width: 1fr;
        padding: 0;
        background: #0b0f17;
    }
    WhenStrip WhenStripInput {
        height: 1;
        min-height: 1;
        width: 1fr;
        padding: 0;
        border: none;
    }
    WhenStrip #when-echo {
        height: 1;
        width: 1fr;
        padding: 0;
        text-wrap: nowrap;
        background: #0b0f17;
    }
    WhenStrip #when-hint {
        height: 1;
        width: 1fr;
        padding: 0;
        text-wrap: nowrap;
        background: #0b0f17;
    }
    """

    # The shared strip bindings (incS1 due strip + incS2 add strip, R-E3-2):
    # `tab`/`ctrl+i` reaches the add strip's form callback (a no-op for the due
    # strip), `escape`/`ctrl+[` closes unchanged, `enter`/`ctrl+m` submits.
    # The Input's own enter/ctrl+v bindings still handle the focused input.
    BINDINGS = [
        Binding("escape,ctrl+left_square_brace", "close", "Close",
                priority=True, show=False),
        Binding("tab,ctrl+i", "form", "", show=False),
        Binding("shift+tab", "noop", "", show=False),
        Binding("enter,ctrl+m", "submit", "", show=False),
    ]

    def __init__(self, app=None, task=None, *, echo: Echo | None = None,
                 kind: str = "due", **kwargs) -> None:
        kwargs.setdefault("id", "when-strip")
        super().__init__(**kwargs)
        self._app_ref = app
        self.when_task = task
        self.kind = kind
        self.echo: Echo | None = echo
        self.refusal: str | None = None
        placeholder = {"add": ADD_PLACEHOLDER, "entry": ENTRY_PLACEHOLDER}.get(kind, "")
        self.when_input = WhenStripInput(id="when-input", placeholder=placeholder)
        self.echo_line = Static("", id="when-echo", markup=False)
        self.hint_line = (Static("", id="when-hint", markup=False)
                          if kind in ("add", "entry") else None)
        if kind in ("add", "entry"):
            self.styles.height = 3

    # -- overridable hooks for the shared base (incS2 extends this widget) ----
    def add_bindings(self) -> list:
        return [
            Binding("tab,ctrl+i", "form", "", show=False),
            Binding("escape,ctrl+left_square_brace", "close", "Close",
                    priority=True, show=False),
            Binding("enter,ctrl+m", "submit", "", show=False),
        ]

    def add_hint(self) -> str:
        width = self.echo_width()
        content_width = max(0, width - 2) if width else None
        pairs = (ENTRY_HINT_PAIRS if self.kind == "entry"
                 else [("↵", "add"), ("⇥", "form"), ("esc", "close")])
        return key_line(pairs, content_width).plain

    def _changed_callback(self):
        """The app's echo callback for the add and entry kinds (None otherwise)."""
        name = {"add": "_on_add_changed", "entry": "_on_entry_changed"}.get(self.kind)
        return getattr(self.app, name, None) if name else None

    # -- composition and focus -------------------------------------------------
    def compose(self):
        yield self.when_input
        yield self.echo_line
        if self.hint_line is not None:
            yield self.hint_line

    def on_mount(self) -> None:
        if self.kind in ("add", "entry"):
            callback = self._changed_callback()
            if callback is not None:
                callback(self.when_input.value)
            else:
                self._paint_echo()
            self._paint_hint()
        else:
            self._paint_echo()
        self.when_input.cursor_position = len(self.when_input.value)
        try:
            self.screen.set_focus(self.when_input, scroll_visible=False)
        except Exception:
            self.when_input.focus()

    # -- echo painting / width cut --------------------------------------------
    def echo_width(self) -> int:
        candidates = []
        try:
            candidates.append(self.echo_line.content_size.width)
        except Exception:
            pass
        try:
            candidates.append(self.content_size.width)
        except Exception:
            pass
        for w in candidates:
            if w and w > 0:
                return w
        try:
            return self.app.size.width or 0
        except Exception:
            return 0

    def _paint_echo(self) -> None:
        text = self.refusal
        if text is None:
            if self.echo is None:
                return
            text = self.echo.text
        cut = _cut(text, self.echo_width())
        try:
            self.echo_line.update(Text(cut), layout=False)
        except Exception:
            pass

    def _paint_hint(self) -> None:
        if self.hint_line is None:
            return
        try:
            self.hint_line.update(Text(self.add_hint()), layout=False)
        except Exception:
            pass

    def paint_echo(self, echo: Echo) -> None:
        self.echo = echo
        self.refusal = None
        self._paint_echo()

    def show_refusal(self, text: str) -> None:
        self.refusal = text
        self.echo = Echo(text, False, None)
        self._paint_echo()

    def on_resize(self, event) -> None:
        if self.kind in ("add", "entry"):
            if self.refusal is not None:
                self._paint_echo()
            else:
                callback = self._changed_callback()
                if callback is not None:
                    callback(self.when_input.value)
                else:
                    self._paint_echo()
            self._paint_hint()
            return
        callback = getattr(self.app, "_on_when_changed", None)
        if callback is not None:
            callback(self.when_input.value)
        else:
            self._paint_echo()

    # -- input events / bindings ----------------------------------------------
    def on_input_changed(self, event: Input.Changed) -> None:
        if self.kind == "add":
            self.app._on_add_changed(event.value)
        elif self.kind == "entry":
            self.app._on_entry_changed(event.value)
        else:
            self.app._on_when_changed(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()
        if self.kind == "add":
            self.app._commit_add_strip(event.value)
        elif self.kind == "entry":
            self.app._commit_entry(event.value)
        else:
            self.app._on_when_submitted(event.value)

    def action_close(self) -> None:
        if self.kind == "add":
            self.app._on_add_cancelled()
        elif self.kind == "entry":
            self.app._close_when_strip()    # unchanged: nothing was written
        else:
            self.app._on_when_cancelled()

    def action_cancel(self) -> None:
        self.action_close()

    def action_form(self) -> None:
        if self.kind != "add":
            return
        self.app._open_task_modal_from_strip(self.when_input.value)

    def action_submit(self) -> None:
        if self.kind == "add":
            self.app._commit_add_strip(self.when_input.value)
        elif self.kind == "entry":
            self.app._commit_entry(self.when_input.value)
        else:
            self.app._on_when_submitted(self.when_input.value)

    def action_noop(self) -> None:
        pass
