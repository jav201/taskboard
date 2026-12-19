"""incR0a's seams (batch 2026-12-18-batch-02 · US-5901 · HLR-5901..HLR-5906): one palette on
`ctrl+p` that lists the key seat, finds a command by its key, its name or a listed Spanish word,
runs it where its key acts and says plainly where it works elsewhere; and the `?` legends.

Every expected value is read from `incR0a/examples/examples.json` (`EX`, `ex(...)`), from the
E1 audit of the shipped app (`incR0/audit/audit.json`, `audit-table.md`, `probe-ctrl-p.txt`),
or from the base tree's own key bar (`palette_seat_keybar_base.json`, written by
`make_palette_seat_keybar_base.py` on the base). None is retyped; no position or width is
counted by hand (tester card rule 2).

The product's new names (`keymap.palette_rows`, `palette_tier`, `works_in`, `refuse_view`,
`refuse_screen`, `app.SeatCommands`) do not exist on the base tree. They are reached lazily
(`need(...)` inside a test body, never at import or in a pytest fixture), so every file collects
on the base and each node fails RED there on its own. The pilot tests reach nothing private:
they press keys and read Textual's own `CommandPalette` (its `CommandInput` and `CommandList`).

TODAY is Friday 2026-12-18, frozen by `plan_view_fixture.freeze`; the boards are P2's round
(`plan_view_fixture.build`) under the test's own `tmp_path`; `Path.home()` is faked by
`tests/conftest.py`; the clipboard is stubbed; no network. incR0b's tests do not import this
module (R-E3-B9-1).
"""
from __future__ import annotations

import ast
import copy
import functools
import inspect
import json
import os
import re
import time
from pathlib import Path

import plan_view_fixture as pf
from taskboard import models

_REPO = Path(__file__).resolve().parents[1]
_BATCH = _REPO / ".dev-flow" / "2026-12-18-batch-02"
_INC = _BATCH / "incR0a"
_AUDIT = _BATCH / "incR0" / "audit"
EX = json.loads((_INC / "examples" / "examples.json").read_text(encoding="utf-8"))
AUDIT = json.loads((_AUDIT / "audit.json").read_text(encoding="utf-8"))
AUDIT_TABLE = (_AUDIT / "audit-table.md").read_text(encoding="utf-8")
PROBE_TXT = (_AUDIT / "probe-ctrl-p.txt").read_text(encoding="utf-8")
PROBE_PY = (_AUDIT / "probe_ctrl_p.py").read_text(encoding="utf-8")
REQ = (_INC / "01-requirements.md").read_text(encoding="utf-8")
README = _REPO / "README.md"
KEYBAR_BASE = json.loads(Path(__file__).with_name("palette_seat_keybar_base.json")
                         .read_text(encoding="utf-8"))

assert EX["today"] == pf.TODAY.isoformat() and EX["today_weekday"] == "Friday", EX["today"]
assert AUDIT["today"] == EX["today"]

SIZE = tuple(AUDIT["size"])                       # 196x62: the owner's lone pane, as audited
VIEWS = list(EX["seat_shipped"]["views"])         # swimlanes … setup, the view keys' order
VIEW_KEY = {mode: v["key"] for mode, v in EX["seat_shipped"]["views"].items()}
# the 10 other screens (E3-R0-15), by this suite's name → the examples' `gate_screens` key: the
# agenda of every board and the people directory are named apart from the views `agenda` and
# `people`
SCREEN_EX = {"home": "home", "capture": "capture", "plan": "plan", "form": "form",
             "all-agenda": "agenda", "directory": "people", "marks": "marks", "added": "added",
             "present": "present", "picker": "picker"}
assert sorted(SCREEN_EX.values()) == sorted(c for c in EX["gate_screens"] if c != "kanban")
OTHER = list(SCREEN_EX)
GATHER = "--textual-command-palette-gather-commands"     # Textual 8.2.8's gather worker group
NO_MATCHES = "--no-matches"                              # Textual's `No matches found` option
# Textual's commands the palette does not re-list (LLR-5901.5): what Textual offered in some
# context and the examples did not list there (`Quit`, `Maximize`)
DROPPED = sorted({t for g in EX["gate_screens"].values() for t in g["textual_offered"]}
                 - {t for g in EX["gate_screens"].values() for t in g["textual_listed"]})

# how each context is reached from the kanban (the examples' own route, `gate_screens`), and
# the help (`?`) the requirements add as a context of LLR-5906.2
ENTER_KEY = {"home": "B", "capture": "n", "form": "Q", "all-agenda": "A", "directory": "at",
             "marks": "percent_sign", "added": "N", "present": "R", "picker": "number_sign",
             "help": "question_mark"}


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy)."""
    node = EX
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


def gs(ctx: str, *path):
    """`gate_screens.<ctx>…` for one of the 10 other screens, by this suite's name."""
    return ex("gate_screens", SCREEN_EX[ctx], *path)


def more(query: str):
    """`search_more` for `query`: the examples key it by `repr(query)[:60]`."""
    return ex("search_more", repr(query)[:60])


need = pf.need


def km(name: str):
    """`taskboard.keymap.<name>`, reached inside the test body."""
    return need("taskboard.keymap", name)


def seat_commands():
    """`taskboard.app.SeatCommands` (the palette's provider), reached inside the test body."""
    return need("taskboard.app", "SeatCommands")


def head_label(row: str) -> str:
    """A seat row's name: `<key>  <name>` → `<name>` (a Textual row reads its title)."""
    return row.split("  ", 1)[1] if "  " in row else row


def seat_row(row: str):
    """The seat's `Key` painted as `row` (`<show>  <label>`)."""
    from taskboard.keymap import KEYMAP
    hits = [k for k in KEYMAP if f"{k.show}  {k.label}" == row]
    assert len(hits) == 1, (row, hits)
    return hits[0]


def by_show(show: str):
    from taskboard.keymap import KEYMAP
    hits = [k for k in KEYMAP if k.show == show]
    assert len(hits) == 1, (show, hits)
    return hits[0]


def clean(q: str) -> str:
    """The requirement's *Cleaned* query, through the shipped `models.strip_controls`."""
    return " ".join(models.strip_controls(q).split())


def fold(q: str) -> str:
    """The requirement's *Folded* query, through the shipped `models._fold`, then casefold."""
    return models._fold(clean(q)).casefold()


def help_prefix() -> str:
    """The text every help line starts with (`works in `), read off the examples."""
    return os.path.commonprefix(list(ex("palette", "kanban", "help").values()))


# --------------------------------------------------------------------------- #
# the app
# --------------------------------------------------------------------------- #
def stub_clipboard(monkeypatch) -> None:
    from taskboard import app as app_mod, modals
    for m in (models, app_mod, modals):
        for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                        ("grab_clipboard_image", None)):
            if hasattr(m, fn):
                monkeypatch.setattr(m, fn, lambda *a, _r=ret, **k: _r)


def start(tmp_path, monkeypatch, **kw):
    """P2's round under `tmp_path`, TODAY frozen, the clipboard stubbed; returns (app, built)."""
    pf.freeze(monkeypatch)
    stub_clipboard(monkeypatch)
    built = pf.build(Path(tmp_path) / "round", **kw)
    return pf.make_app(built), built


def stack(app) -> list[str]:
    return [type(s).__name__ for s in app.screen_stack]


def top(app) -> str:
    return type(app.screen).__name__


async def pick_lens(pilot, app):
    """The `#` lens on every board: `#`, the picker's `*` row (the row with no tag), `↵` —
    the audit's route (`probe_r0.enter('#')`)."""
    await pf.press(pilot, "number_sign")
    assert top(app) == "TagPicker", stack(app)
    picker = app.screen
    star = next(i for i, r in enumerate(picker.rows) if r.tag is None)
    while picker.cursor != star:
        await pf.press(pilot, "down" if picker.cursor < star else "up")
    await pf.press(pilot, "enter")
    assert app._lens_on(), "no lens"


async def enter(pilot, app, ctx: str):
    """From the kanban (`plan_view_fixture.boot`), reach `ctx`: a view (its mode name), `lens`,
    `plan` (P2's Plan on the Portal Globex card, its field focused) or a screen of `ENTER_KEY`."""
    if ctx in VIEW_KEY:
        await pf.press(pilot, VIEW_KEY[ctx])
        assert app.view_mode == ctx, (ctx, app.view_mode)
    elif ctx == "lens":
        await pick_lens(pilot, app)
    elif ctx == "plan":
        await pf.open_plan(pilot, app)
    else:
        await pf.press(pilot, ENTER_KEY[ctx])
        await pf.settle(pilot, 3)
        want = "HelpModal" if ctx == "help" else gs(ctx, "screen")
        assert top(app) == want, (ctx, stack(app))


def rows_for(ctx: str) -> list[str]:
    """The seat rows the palette lists over `ctx` with no text typed (LLR-5901.1/.4/.7)."""
    if ctx in VIEW_KEY:
        return ex("palette", ctx, "rows")
    if ctx == "home":
        return ex("palette", "home", "rows")
    return ex("palette", "kanban", "rows")       # the lens, the help and every other screen:
    #                                             the kanban is the current view there


def tail_for(ctx: str) -> list[str]:
    """Textual's own rows after the seat (LLR-5901.5)."""
    if ctx in SCREEN_EX:
        return gs(ctx, "textual_listed")
    if ctx == "kanban":
        return ex("gate_screens", "kanban", "textual_listed")
    return ex("textual_listed")


# --------------------------------------------------------------------------- #
# Textual's palette, read and driven through its own widgets
# --------------------------------------------------------------------------- #
def is_palette(screen) -> bool:
    from textual.command import CommandPalette
    return isinstance(screen, CommandPalette)


def palettes(app) -> int:
    return sum(is_palette(s) for s in app.screen_stack)


async def settled(pilot, timeout: float = 15.0):
    """Wait until the palette's gather worker has finished (bounded)."""
    from textual.worker import WorkerState
    app = pilot.app
    await pilot.pause()                 # the field's `Changed` handled: the gather started
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        busy = [w for w in app.workers
                if w.group == GATHER and w.state in (WorkerState.PENDING, WorkerState.RUNNING)]
        if not busy:
            break
        await pilot.pause(0.01)
    await pilot.pause()


def listed(app) -> list[tuple[str, str]]:
    """The palette's rows as painted: (the row, its help line or ''), `No matches` left out."""
    from textual.command import CommandList
    lst = app.screen.query_one(CommandList)
    out = []
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        if opt.id == NO_MATCHES:
            continue
        p = opt.prompt
        plain = p.plain if hasattr(p, "plain") else str(p)
        row, _nl, help_ = plain.partition("\n")
        out.append((row, help_))
    return out


def heads(app) -> list[str]:
    return [r for r, _h in listed(app)]


def no_matches(app) -> bool:
    from textual.command import CommandList
    lst = app.screen.query_one(CommandList)
    return any(lst.get_option_at_index(i).id == NO_MATCHES for i in range(lst.option_count))


def the_input(app):
    from textual.command import CommandInput
    return app.screen.query_one(CommandInput)


async def open_palette(pilot, key: str = "ctrl+p"):
    """Press `key` (or `?` in the help); the top screen must be Textual's palette listing the
    seat (its first row the examples' `palette.kanban.first`, `?  Map`, universal and first)."""
    app = pilot.app
    await pf.press(pilot, key)
    assert is_palette(app.screen), f"{key} opened no palette: {stack(app)}"
    await settled(pilot)
    got = heads(app)
    assert got and got[0] == ex("palette", "kanban", "first"), \
        f"the palette lists no seat row: {got[:8]}"
    return app.screen


async def put_query(pilot, text: str):
    """The palette's field holds `text` (its own value: Textual's `Input.Changed` follows)."""
    inp = the_input(pilot.app)
    inp.value = text
    await settled(pilot)


async def type_query(pilot, text: str):
    """Type `text` key by key into the palette's field, as the owner does."""
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await settled(pilot)


async def paste_query(pilot, text: str):
    """Paste `text` into the palette's field (a terminal's bracketed paste)."""
    from textual import events
    inp = the_input(pilot.app)
    inp.post_message(events.Paste(text))
    await settled(pilot)


async def wait_no_matches(pilot, timeout: float = 3.0) -> bool:
    """Textual shows `No matches found` 0.5 s after an empty search: wait for it (bounded)."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if no_matches(pilot.app):
            return True
        await pilot.pause(0.05)
    return no_matches(pilot.app)


async def choose(pilot, row: str, query: str | None = None, *, typed: bool = False):
    """Choose `row` from the palette (opened with `ctrl+p` if none is open): its name typed
    (or `query`), the cursor moved down to it, `↵`. Returns once the chosen command has run."""
    app = pilot.app
    if not is_palette(app.screen):
        await open_palette(pilot)
    q = head_label(row) if query is None else query
    if typed:
        await type_query(pilot, q)
    else:
        await put_query(pilot, q)
    got = heads(app)
    assert row in got, f"{row!r} not listed for {q!r}: {got[:10]}"
    for _ in range(got.index(row)):
        await pilot.press("down")
    await pf.settle(pilot)
    await pilot.press("enter")
    await pf.settle(pilot, 6)


async def choose_listed(pilot, row: str):
    """Choose `row` from the palette with no text typed (the discovery list): the highlight
    set on its option, `↵` — for the gate's bulk passes (one search per choice)."""
    from textual.command import CommandList
    app = pilot.app
    if not is_palette(app.screen):
        await open_palette(pilot)
    got = heads(app)
    assert row in got, f"{row!r} not listed: {got[:10]}"
    app.screen.query_one(CommandList).highlighted = got.index(row)
    await pf.settle(pilot)
    await pilot.press("enter")
    await pf.settle(pilot, 6)


async def listed_commands(pilot) -> dict:
    """Open the palette (no text typed) and read, off each listed option, the command its hit
    carries — the callable Textual calls once that row is chosen — then close it with `esc`."""
    from textual.command import CommandList
    app = pilot.app
    await open_palette(pilot)
    lst = app.screen.query_one(CommandList)
    out = {}
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        if opt.id == NO_MATCHES:
            continue
        p = opt.prompt
        plain = p.plain if hasattr(p, "plain") else str(p)
        out[plain.partition("\n")[0]] = opt.hit.command
    await pf.press(pilot, "escape")
    assert not is_palette(app.screen), stack(app)
    return out


async def run_chosen(pilot, command):
    """What Textual does with a chosen row once its palette has closed
    (`CommandPalette._select_or_command`): `app.call_later(<the hit's command>)`."""
    pilot.app.call_later(command)
    await pf.settle(pilot, 2)


def panel_open(app) -> bool:
    """The notice panel is on screen (`tray_fixture.panel_open`)."""
    got = app.query("#tray")
    return bool(got) and got.first().display and got.first().region.width > 0


# --------------------------------------------------------------------------- #
# what happened: notices, outcomes, actions, the app's state
# --------------------------------------------------------------------------- #
class Notes:
    """Every `notify` the app makes, recorded (and passed on): (message, title, severity,
    markup)."""

    def __init__(self, monkeypatch):
        from taskboard.app import TaskboardApp
        self.items: list[tuple[str, str, str, bool]] = []
        real = TaskboardApp.notify
        rec = self.items

        @functools.wraps(real)
        def notify(app_self, message, *, title="", severity="information", timeout=None,
                   markup=True):
            rec.append((str(message), str(title), severity, markup))
            return real(app_self, message, title=title, severity=severity, timeout=timeout,
                        markup=markup)
        monkeypatch.setattr(TaskboardApp, "notify", notify)

    def since(self, n: int) -> list[tuple[str, str, str, bool]]:
        return self.items[n:]


class Outcomes:
    """Every status-line outcome (`say_outcome`), recorded and passed on."""

    def __init__(self, monkeypatch):
        from taskboard.app import TaskboardApp
        self.items: list[str] = []
        real = TaskboardApp.say_outcome
        rec = self.items

        @functools.wraps(real)
        def say(app_self, text, *a, **kw):
            rec.append(str(text))
            return real(app_self, text, *a, **kw)
        monkeypatch.setattr(TaskboardApp, "say_outcome", say)


def spy_actions(monkeypatch, names) -> list[str]:
    """Record each call of `TaskboardApp.action_<name>` (then run it as shipped)."""
    from taskboard.app import TaskboardApp
    calls: list[str] = []
    for name in names:
        real = getattr(TaskboardApp, f"action_{name}")
        if inspect.iscoroutinefunction(real):
            @functools.wraps(real)
            async def wrapper(self, *a, _n=name, _r=real, **k):
                calls.append(_n)
                return await _r(self, *a, **k)
        else:
            @functools.wraps(real)
            def wrapper(self, *a, _n=name, _r=real, **k):
                calls.append(_n)
                return _r(self, *a, **k)
        monkeypatch.setattr(TaskboardApp, f"action_{name}", wrapper)
    return calls


def keep_running(monkeypatch, app) -> list[tuple]:
    """`app.exit` recorded instead of ending the pilot (a chosen `q  Quit` would)."""
    exits: list[tuple] = []
    monkeypatch.setattr(app, "exit", lambda *a, **k: exits.append(a))
    return exits


def board_print(app) -> str:
    """The board in memory, every task's and project's fields (the audit's `_board_print`)."""
    board = app._real_board()
    rows = [sorted((k, repr(v)) for k, v in vars(t).items()) for t in board.tasks]
    rows += [sorted((k, repr(v)) for k, v in vars(p).items()) for p in board.projects]
    return repr(rows)


def app_state(app) -> dict:
    """The app's plain attributes (the audit's `_state`, the clock's and the idle's out)."""
    return {k: repr(v) for k, v in vars(app).items()
            if isinstance(v, (str, int, bool, float, type(None), tuple, frozenset))
            and not k.startswith("_clock")
            and k not in ("_last_idle", "cursor_position", "_tick_n", "_tray_counted")}


def snapshot(app) -> dict:
    """The audit's `snapshot`: stack, view, panel, lens, painted text, board and state."""
    return {"stack": stack(app), "view": app.view_mode,
            "tray": bool(getattr(app, "_tray_open", False)), "lens": app._lens_on(),
            "text": "\n".join(pf.lines(app)), "board": board_print(app), "state": app_state(app)}


def verdict(s0: dict, s1: dict, notes: list, outcomes: list) -> str:
    """The audit's verdict (`probe_r0.invoke`) on two snapshots."""
    changed = [k for k in ("stack", "view", "tray", "lens") if s0[k] != s1[k]]
    if [n for n in notes if n[2] in ("warning", "error")]:
        return "refuses"
    if changed or s0["text"] != s1["text"] or outcomes or notes:
        return "acts"
    if s0["board"] != s1["board"] or s0["state"] != s1["state"]:
        return "acts unseen"
    return "silent"


async def audit_base(pilot, app):
    """The audit's starting point (`probe_r0.base`): the kanban, Portal Globex focused."""
    await pf.boot(pilot, app)
    for _ in range(8):
        p = app.board.project_by_id(app.focused_project_id)
        if p is not None and p.name == pf.PROJECT:
            break
        await pf.press(pilot, "F")
    assert app.board.project_by_id(app.focused_project_id).name == pf.PROJECT


AUDIT_CONTEXT = {s["context"]: ctx for ctx, s in AUDIT["surveys"].items()}


def audit_rank(ctx_key: str, show: str) -> int:
    """Where `show`'s row stood among the rows the audit's help palette filtered for its name
    (`probe_r0.invoke` typed the name, then pressed `↓` that many times). The help palette's
    list opened with no row highlighted, so for a row not first the audit recorded the row
    above it (C in the gantt: `m`'s notice; F in the gantt: `5 Focus`'s view switch); such an
    outcome is not an oracle for the row."""
    view = AUDIT["surveys"][ctx_key]["view_mode"]
    label = next(k["label"] for k in AUDIT["keymap"] if k["show"] == show)
    live = [k for k in AUDIT["keymap"] if k["views"] is None or view in k["views"]]
    t = label.lower()
    hits = [k["show"] for k in live if t in k["label"].lower() or t in k["show"].lower()]
    return hits.index(show)


def audit_outcome(ctx_key: str, show: str) -> dict:
    """The audit's invocation of `show` in context `ctx_key` (`1`…`0`, `#`)."""
    name = AUDIT["surveys"][ctx_key]["context"]
    hits = [r for r in AUDIT["invocations"] if r["context"] == name and r["show"] == show]
    assert len(hits) == 1, (ctx_key, show, len(hits))
    return hits[0]


# --------------------------------------------------------------------------- #
# the `?` help, as painted
# --------------------------------------------------------------------------- #
def label_text(app, wid: str) -> str:
    from textual.widgets import Label
    r = app.screen.query_one(wid, Label).render()
    return r.plain if hasattr(r, "plain") else str(r)


def band_has(band: str, show: str, label: str) -> bool:
    """`<show:<3> <label>` is one cell of the Keys band (a cell starts a row or follows a
    space, and ends the row or two spaces)."""
    cell = re.escape(f"{show:<3} {label}")
    return any(re.search(rf"(?:^|(?<= )){cell}(?:  |$)", line) for line in band.split("\n"))


def global_entries(glob: str) -> list[str]:
    from taskboard.modals import GLOBAL_LEAD
    out = []
    for line in glob.split("\n"):
        body = line[len(GLOBAL_LEAD):] if line.startswith(GLOBAL_LEAD.strip()) else line
        out += [e.strip() for e in body.split("  ") if e.strip()]
    return out


def audit_legend() -> dict[str, dict]:
    """audit-table §A: per key (its show) its label and the legend cell per context
    (`1`…`0`, `B`, `#`, `n`, `p`): `B`, `G`, `–` or `n` (n/a)."""
    section = AUDIT_TABLE.split("### A.", 1)[1].split("\n### ", 1)[0]
    lines = section.split("\n")
    header = next(ln for ln in lines if ln.startswith("| key |"))
    cols = [c.strip() for c in header.strip("|").split("|")][1:]
    out = {}
    for ln in lines:
        m = re.match(r"^\| `(.+?)` (.+?) \((.+?)\) \|(.*)\|\s*$", ln)
        if not m:
            continue
        cells = [c.strip().split("/")[0] for c in m.group(4).split("|")]
        out[m.group(1)] = {"label": m.group(2), "cells": dict(zip(cols, cells))}
    return out


def requirement_quote(after: str, until: str) -> str:
    """A text the requirements quote, whitespace runs joined (it may wrap over lines)."""
    flat = " ".join(REQ.split())
    start = flat.index(after) + len(after)
    return flat[start:flat.index(until, start)]


def probe_cases() -> list[tuple[str, str, list]]:
    """`probe_ctrl_p.py`'s cases (name, bytes) with the parse `probe-ctrl-p.txt` recorded."""
    tree = ast.parse(PROBE_PY)
    cases = next(ast.literal_eval(n.value) for n in ast.walk(tree)
                 if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "cases")
    out = []
    for name, seq in cases.items():
        line = next(ln for ln in PROBE_TXT.splitlines() if ln.startswith(name))
        out.append((name, seq, ast.literal_eval(line.split("->", 1)[1].strip())))
    return out
