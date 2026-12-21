"""R0 audit probe (batch 2026-12-18-batch-02, US-5901): the `?` legends, the `?`→`?` palette and
the `ctrl+p` palette, view by view, on the REAL `TaskboardApp` driven by keys through `run_test`.

For each context — views 1-9 and 0 of the main screen, the home `B`, the lens `#` (the kanban on
`* every board`), the capture pad `n` and the Plan screen `p` — it records:
  * `?`: what opens; when it is the help modal, the Keys band and the Global line as painted;
  * the help's `?` palette (`modals.CommandPalette`): its rows, and its rows for the owner's words;
  * `ctrl+p` (Textual's `CommandPalette`): its discovery rows and its rows for the owner's words;
  * for every seat key the help's palette lists there, what choosing it does — a FRESH app per
    (context, key): acts / refuses (the exact notice) / silent / crash.

HOME is a temp folder (set before `taskboard` is imported); the clipboard is stubbed; TODAY is
frozen at Friday 2026-12-18. Writes only `audit.json` beside this file.

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python probe_r0.py [--part N/M]
"""
from __future__ import annotations

import asyncio
import atexit
import importlib
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time
import traceback
from datetime import date, datetime, timedelta, timezone

HOME = tempfile.mkdtemp(prefix="tb-r0-audit-")          # never the operator's home
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]
sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parents[4]
assert (ROOT / "taskboard").is_dir(), ROOT
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
OUT = pathlib.Path(__file__).resolve().parent
TODAY = date(2026, 12, 18)
SIZE = (196, 62)                         # the owner's lone-pane size: the help needs no scroll
OWNER_WORDS = ("plan", "new project", "notices", "tray", "avisos")


class _Today(date):
    @classmethod
    def today(cls):
        return _Today(TODAY.year, TODAY.month, TODAY.day)


class _Now(datetime):
    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(2026, 12, 18, 9, 5, 0)
        return cls(2026, 12, 18, 15, 5, 0, tzinfo=timezone.utc)

    @classmethod
    def today(cls):
        return cls.now()


import taskboard  # noqa: E402
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve())
import plan_view_fixture as pf  # noqa: E402


def freeze() -> None:
    for name in ("taskboard.app", "taskboard.plan_view", "taskboard.tray", "taskboard.ribbon"):
        importlib.import_module(name)
    for name, mod in list(sys.modules.items()):
        if not (name == "taskboard" or name.startswith("taskboard.")) or mod is None:
            continue
        if getattr(mod, "date", None) is date:
            mod.date = _Today
        if getattr(mod, "datetime", None) is datetime:
            mod.datetime = _Now
    from taskboard import app as app_mod, models, modals
    for m in (models, app_mod, modals):
        for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                        ("grab_clipboard_image", None)):
            if hasattr(m, fn):
                setattr(m, fn, lambda *a, _r=ret, **k: _r)


freeze()
from taskboard import app as app_mod, keymap  # noqa: E402
from taskboard.keymap import KEYMAP  # noqa: E402

STORE = pathlib.Path(HOME) / ".taskboard"
NOTES: list[tuple[str, str, str]] = []          # (severity, title, message) of every notify
OUTCOMES: list[str] = []                        # every status-line outcome

_notify = app_mod.TaskboardApp.notify
_say = app_mod.TaskboardApp.say_outcome


def _rec_notify(self, message, *, title="", severity="information", timeout=None, markup=True):
    NOTES.append((severity, str(title), str(message)))
    return _notify(self, message, title=title, severity=severity, timeout=timeout, markup=markup)


def _rec_say(self, text, undo=True):
    OUTCOMES.append(str(text))
    return _say(self, text, undo)


app_mod.TaskboardApp.notify = _rec_notify
app_mod.TaskboardApp.say_outcome = _rec_say


def write_fixture() -> None:
    shutil.rmtree(STORE, ignore_errors=True)
    pf.build(STORE)


def open_app():
    from taskboard.__main__ import open_app as _open
    return _open(None)


async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def press(pilot, *keys) -> None:
    for k in keys:
        await pilot.press(k)
        await settle(pilot, 2)


async def type_text(pilot, text: str) -> None:
    for ch in text:
        await pilot.press({" ": "space"}.get(ch, ch))
    await settle(pilot, 2)


def top(app) -> str:
    return type(app.screen).__name__


def screen_text(app) -> str:
    from rich.console import Console
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    return "\n".join(r.rstrip() for r in con.export_text(clear=False).split("\n")[:h])


async def base(pilot) -> None:
    """Leave the home, the kanban, Portal Globex (no stages) focused: `p` can act."""
    app = pilot.app
    await settle(pilot)
    if top(app) == "BoardsHome":
        await press(pilot, "escape")
    await press(pilot, "4")
    for _ in range(8):
        p = app.board.project_by_id(app.focused_project_id)
        if p is not None and p.name == pf.PROJECT:
            break
        await press(pilot, "F")
    assert app.board.project_by_id(app.focused_project_id).name == pf.PROJECT


VIEW_KEYS = {"1": "swimlanes", "2": "agenda", "3": "gantt", "4": "kanban", "5": "focus",
             "6": "chainmap", "7": "flow", "8": "standup", "9": "people", "0": "setup"}
CONTEXTS = [*VIEW_KEYS, "B", "#", "n", "p"]
CONTEXT_NAME = {**{k: f"{k} {v}" for k, v in VIEW_KEYS.items()}, "B": "B home",
                "#": "# lens (kanban, every board)", "n": "n capture pad", "p": "p Plan"}


async def enter(pilot, ctx: str) -> None:
    app = pilot.app
    await base(pilot)
    if ctx in VIEW_KEYS:
        await press(pilot, ctx)
        assert app.view_mode == VIEW_KEYS[ctx], (ctx, app.view_mode)
    elif ctx == "B":
        await press(pilot, "B")
        assert top(app) == "BoardsHome", top(app)
    elif ctx == "#":
        await press(pilot, "number_sign")
        assert top(app) == "TagPicker", top(app)
        picker = app.screen
        star = next(i for i, r in enumerate(picker.rows) if r.tag is None)
        while picker.cursor != star:
            await press(pilot, "down" if picker.cursor < star else "up")
        await press(pilot, "enter")
        assert app._lens_on(), "no lens"
    elif ctx == "n":
        await press(pilot, "n")
        assert top(app) == "CaptureView", top(app)
    elif ctx == "p":
        await press(pilot, "p")
        await pilot.pause(pf.IDLE_S)
        await settle(pilot)
        assert top(app) == "PlanView", top(app)


def help_texts(app) -> tuple[str, str]:
    from textual.widgets import Label
    scr = app.screen
    band = str(scr.query_one("#help-keys", Label).render())
    glob = str(scr.query_one("#help-global", Label).render())
    return band, glob


def mpalette_rows(app) -> list[str]:
    scr = app.screen
    return [f"{s}  {l}" for s, l, _a in scr._filtered]


async def mpalette_query(pilot, word: str) -> list[str]:
    from textual.widgets import Input
    app = pilot.app
    inp = app.screen.query_one("#palette-input", Input)
    inp.value = word
    await settle(pilot, 3)
    rows = mpalette_rows(app)
    inp.value = ""
    await settle(pilot, 2)
    return rows


async def tpalette_rows(pilot, word: str) -> list[str]:
    """Textual's `ctrl+p` palette: its option prompts for `word` (discovery when empty)."""
    from textual.command import CommandInput, CommandList
    app = pilot.app
    inp = app.screen.query_one(CommandInput)
    inp.value = word
    await pilot.pause(0.9)
    await settle(pilot, 3)
    lst = app.screen.query_one(CommandList)
    rows = []
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        rows.append(" ".join(str(opt.prompt).split()))
    inp.value = ""
    await pilot.pause(0.3)
    return rows


def key_entry(k) -> dict:
    return {"show": k.show, "label": k.label, "action": k.action,
            "views": list(k.views) if k.views else None, "bar": k.bar}


async def survey(ctx: str) -> dict:
    """One context: `?`, the help's palette, `ctrl+p`. One app."""
    write_fixture()
    NOTES.clear()
    app = open_app()
    out: dict = {"context": CONTEXT_NAME[ctx]}
    async with app.run_test(size=SIZE) as pilot:
        await enter(pilot, ctx)
        out["screen"] = top(app)
        out["view_mode"] = app.view_mode
        out["lens"] = app._lens_on()
        rows = screen_text(app).split("\n")
        out["bottom_rows"] = rows[-3:]
        await press(pilot, "question_mark")
        out["question_opens"] = top(app)
        if top(app) == "HelpModal":
            band, glob = help_texts(app)
            out["help_band"] = band
            out["help_global"] = glob
            await press(pilot, "question_mark")
            out["help_question_opens"] = top(app)
            if top(app) == "CommandPalette":
                out["mpalette_all"] = mpalette_rows(app)
                out["mpalette_words"] = {w: await mpalette_query(pilot, w) for w in OWNER_WORDS}
                await press(pilot, "escape")
            while top(app) == "HelpModal":
                await press(pilot, "escape")
        else:
            out["after_question_rows"] = screen_text(app).split("\n")[-3:]
            if top(app) != out["screen"]:
                await press(pilot, "escape")
        before = top(app)
        await press(pilot, "ctrl+p")
        out["ctrlp_opens"] = top(app)
        if top(app) == "CommandPalette":
            out["ctrlp_discovery"] = await tpalette_rows(pilot, "")
            out["ctrlp_words"] = {w: await tpalette_rows(pilot, w) for w in OWNER_WORDS}
            await press(pilot, "escape")
        out["ctrlp_closed_back_to"] = top(app)
    return out


def _board_print(board) -> str:
    """The board in memory: every task's and project's fields (a change the screen does not
    draw still counts as acting)."""
    rows = [sorted((k, repr(v)) for k, v in vars(t).items()) for t in board.tasks]
    rows += [sorted((k, repr(v)) for k, v in vars(p).items()) for p in board.projects]
    return repr(rows)


def _state(app) -> dict:
    """The app's plain attributes (view state, toggles, selection), the clock's excluded."""
    return {k: repr(v) for k, v in vars(app).items()
            if isinstance(v, (str, int, bool, float, type(None), tuple, frozenset))
            and not k.startswith("_clock")
            and k not in ("_last_idle", "cursor_position", "_tick_n", "_tray_counted")}


def snapshot(app) -> dict:
    return {"stack": [type(s).__name__ for s in app.screen_stack],
            "view": app.view_mode, "tray": bool(getattr(app, "_tray_open", False)),
            "lens": app._lens_on(), "text": screen_text(app),
            "board": _board_print(app._real_board()), "state": _state(app)}


async def invoke(ctx: str, show: str, label: str, action: str) -> dict:
    """A fresh app: enter `ctx`, `?`, `?`, type the label, move to the row, `↵`."""
    write_fixture()
    NOTES.clear()
    OUTCOMES.clear()
    app = open_app()
    res: dict = {"context": CONTEXT_NAME[ctx], "show": show, "label": label, "action": action}
    try:
        async with app.run_test(size=SIZE) as pilot:
            await enter(pilot, ctx)
            NOTES.clear()
            OUTCOMES.clear()
            snap0 = snapshot(app)
            await press(pilot, "question_mark")
            assert top(app) == "HelpModal", top(app)
            await press(pilot, "question_mark")
            assert top(app) == "CommandPalette", top(app)
            from textual.widgets import Input
            pal = app.screen
            pal.query_one("#palette-input", Input).value = label
            await settle(pilot, 3)
            idx = next(i for i, c in enumerate(pal._filtered) if c[2] == action)
            for _ in range(idx):
                await press(pilot, "down")
            await press(pilot, "enter")
            await settle(pilot, 4)
            await pilot.pause(0.2)
            snap1 = snapshot(app)
            res["notes"] = list(NOTES)
            res["outcomes"] = list(OUTCOMES)
            res["stack_after"] = snap1["stack"]
            res["view_after"] = snap1["view"]
            changed = [k for k in ("stack", "view", "tray", "lens") if snap0[k] != snap1[k]]
            res["changed"] = changed
            res["text_changed"] = snap0["text"] != snap1["text"]
            res["board_changed"] = snap0["board"] != snap1["board"]
            res["state_changed"] = sorted(k for k in set(snap0["state"]) | set(snap1["state"])
                                          if snap0["state"].get(k) != snap1["state"].get(k))
            warn = [n for n in NOTES if n[0] in ("warning", "error")]
            if warn:
                res["verdict"] = "refuses"
            elif changed or res["text_changed"] or OUTCOMES or NOTES:
                res["verdict"] = "acts"
            elif res["board_changed"] or res["state_changed"]:
                res["verdict"] = "acts unseen"
            else:
                res["verdict"] = "silent"
    except Exception as exc:                       # the app or the probe raised
        res["verdict"] = "crash"
        res["error"] = "".join(traceback.format_exception_only(type(exc), exc)).strip()
    return res


async def main() -> None:
    part = (0, 1)
    if "--part" in sys.argv:
        a, b = sys.argv[sys.argv.index("--part") + 1].split("/")
        part = (int(a), int(b))
    only = [a for a in sys.argv[1:] if a in CONTEXTS]
    ctxs = only or CONTEXTS
    t0 = time.time()
    surveys = {}
    for ctx in ctxs:
        surveys[ctx] = await survey(ctx)
    jobs = []
    for ctx in ctxs:
        listed = surveys[ctx].get("mpalette_all") or []
        for k in KEYMAP:
            if k.action == "quit":
                continue
            if f"{k.show}  {k.label}" in listed:
                jobs.append((ctx, k.show, k.label, k.action))
    jobs = [j for i, j in enumerate(jobs) if i % part[1] == part[0]]
    results = []
    for job in jobs:
        results.append(await invoke(*job))
    name = "audit.json" if part == (0, 1) else f"audit.part{part[0]}.json"
    (OUT / name).write_text(json.dumps({
        "textual": importlib.metadata.version("textual"),
        "size": SIZE, "today": TODAY.isoformat(), "owner_words": OWNER_WORDS,
        "keymap": [key_entry(k) for k in KEYMAP],
        "surveys": surveys, "invocations": results,
        "seconds": round(time.time() - t0, 1)}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(f"{len(surveys)} contexts, {len(results)} invocations, {time.time() - t0:.1f}s → {name}")


if __name__ == "__main__":
    import importlib.metadata
    asyncio.run(main())
