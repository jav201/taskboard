"""The one-line when strip on `d` (incS1; I-S1-1).

One docked one-line input at the bottom of the main screen (above the status
bar and key bar), never a modal, one strip at a time.  The pure preview
`echo_due(board, task_or_none, text, today) -> Echo` computes exactly what
Enter will do, without touching the board, and its text is painted in a one-row
markup-inert Static.  Dates are read ONLY through `dates.read_date_word`; every
refusal's words come from `dates.refusal_notice`.  The one cleaning rule
(`clean_line`, R-E1-2 / R-E2-1) lives in `WhenStripInput` and covers typed
text, bracketed paste (`events.Paste`) and `ctrl+v`, and is shared by every
strip kind (incS2 extends this widget, never a second one: R-E3-2).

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

from . import dates, models
from .models import _md, parse_iso, plan_move, project_end, resolve_mode

# The one cap shared by every strip kind (I-S1-1 / R-E1-2 / R-E2-1).
STRIP_MAX_CHARS = 200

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
    old = stored_due if field == "due" else stored_start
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
        sd, dd = 0, (when - (stored_due or today)).days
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
    """

    BINDINGS = [
        Binding("escape", "cancel", "Close", priority=True, show=False),
        Binding("tab", "noop", "", show=False),
        Binding("shift+tab", "noop", "", show=False),
    ]

    def __init__(self, app=None, task=None, *, echo: Echo | None = None,
                 kind: str = "due", **kwargs) -> None:
        kwargs.setdefault("id", "when-strip")
        super().__init__(**kwargs)
        self._app_ref = app
        self.when_task = task
        self.kind = kind
        self.echo: Echo | None = echo
        self.when_input = WhenStripInput(id="when-input")
        self.echo_line = Static("", id="when-echo", markup=False)

    # -- overridable hooks for the shared base (incS2 extends this widget) ----
    def add_bindings(self) -> list:
        return []

    def add_hint(self) -> str:
        return ""

    # -- composition and focus -------------------------------------------------
    def compose(self):
        yield self.when_input
        yield self.echo_line

    def on_mount(self) -> None:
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
        if self.echo is None:
            return
        cut = _cut(self.echo.text, self.echo_width())
        try:
            self.echo_line.update(Text(cut), layout=False)
        except Exception:
            pass

    def paint_echo(self, echo: Echo) -> None:
        self.echo = echo
        self._paint_echo()

    def show_refusal(self, text: str) -> None:
        self.paint_echo(Echo(text, False, None))

    def on_resize(self, event) -> None:
        callback = getattr(self.app, "_on_when_changed", None)
        if callback is not None:
            callback(self.when_input.value)
        else:
            self._paint_echo()

    # -- input events / bindings ----------------------------------------------
    def on_input_changed(self, event: Input.Changed) -> None:
        self.app._on_when_changed(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()
        self.app._on_when_submitted(event.value)

    def action_cancel(self) -> None:
        self.app._on_when_cancelled()

    def action_noop(self) -> None:
        pass
