"""Shared seams for incR3a's tests (batch 2026-12-18-batch-02 · US-5906): the postmortem view,
`r` from the kanban, the gantt and `P`'s list, its seat row, palette row and `?` legend row.

HLR-5970..HLR-5983 · LLR-5970.1..LLR-5983.5 · AT-5970..AT-5983 · TC-7400..TC-7468 (TC-7460 is
R3b's) and TC-7490..TC-7492.

Every expected value is read from `incR3a/examples/examples.json` (`EX`, through `ex()`), or
computed in the test from R2's real compilation (`taskboard.postmortem`, integrated) through the
formats the requirements pin; none is retyped and no width or position is counted by hand.
The inputs the examples do not store (the board variants, the hostile project, the big board)
are rebuilt here as `incR3a/examples/compute_examples.py` built them, and each rebuild is
checked against a number the examples state before it is used. The format inputs the examples
store only as outputs (`formats.chips`, `phase_bars`, `owner_bars`, `stage_active`,
`start_shift_right`) are read from that script's source (`script_inputs`), never retyped.

The route (R-E3-B9-11): the board is R2's `fixture.board_json` written to a real board file and
opened by a real `TaskboardApp` through a registry (two boards, so the head carries the board's
chip ` Desarrollo `); its `history.jsonl` holds the lines R1's writer wrote (through
`history.append_records`) plus the two damaged lines R1's reader still accepts, so the reader
gives R2's 120 records and skips none — the examples' frames are painted with the reader's
skipped count 0 (`compute_examples.py` `frame(..., skipped=0)`).

This file is new (the case table names `tests/postmortem_fixture.py`, which R2 already owns: a
tester writes only new files named for its increment, so the shared seams live here; R3b can
import this module).

`taskboard.postmortem_view` does not exist on the base tree: it is reached lazily (`pmv()`
inside each test body, never at import or in a pytest fixture), so every file collects on base
and each node fails RED there on its own. TODAY is Friday 2026-12-18, frozen by
`plan_view_fixture.freeze`; `Path.home()` is faked by `tests/conftest.py`; the clipboard is
stubbed; the opener and the report clock are patched where a test needs them; no network.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import gc
import importlib
import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from rich.cells import cell_len
from rich.console import Console

import plan_view_fixture as pf
import postmortem_fixture as r2
from taskboard import entries, history, models, views

_REPO = Path(__file__).resolve().parents[1]
INC = _REPO / ".dev-flow" / "2026-12-18-batch-02" / "incR3a"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))
SCRIPT = (INC / "examples" / "compute_examples.py").read_text(encoding="utf-8")
README = _REPO / "README.md"

TODAY = date.fromisoformat(EX["today"])
assert TODAY.strftime("%A") == EX["today_weekday"] == "Friday"
assert TODAY == r2.TODAY == pf.TODAY, "the R3a, R2 and P2 fixtures share one TODAY"
ONE = timedelta(days=1)
SIZES = {"196x62": (196, 62), "194x29": (194, 29), "80x24": (80, 24)}
SMALL = {"60x16": (60, 16), "40x12": (40, 12)}
ALL_SIZES = {**SIZES, **SMALL}
C = EX["constants"]
COPY = EX["copy"]
SEAT = EX["seat"]
PINNED, BOTTOM = C["pinned_rows"], C["bottom_rows"]
TITLE = COPY["title"]
HEX = views.HEX

DEV_ID, DEV_NAME, DEV_COLOUR = "desarrollo", "Desarrollo", "sky"
assert views.board_chip_text((DEV_NAME, DEV_COLOUR)).plain == EX["board_chip"]
TAG = "web"
OTHER_SPEC = {"id": "p-otro", "name": "Proyecto Comercial", "colour": "pink",
              "cards": ["Propuesta comercial"], "tags": [TAG]}


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy)."""
    node = EX
    for key in path:
        node = node[str(key)] if isinstance(node, dict) else node[key]
    return copy.deepcopy(node)


def need(module: str, name: str | None = None):
    """A product seam, reached lazily: absent on base, so the test fails RED there."""
    mod = importlib.import_module(module)
    if name is None:
        return mod
    assert hasattr(mod, name), f"{module}.{name} does not exist"
    return getattr(mod, name)


def pmv(name: str):
    """`taskboard.postmortem_view.<name>`, reached inside the test body."""
    return need("taskboard.postmortem_view", name)


def view_class():
    return pmv("PostmortemView")


def plain(x) -> str:
    """A painter's result as plain text (a Rich `Text`, a Textual `Content` or a str)."""
    return x if isinstance(x, str) else str(getattr(x, "plain", x))


def fill(template: str, **values) -> str:
    """A `copy` text with its `{placeholders}` filled (the examples' own `str.format`)."""
    return template.format(**values)


def day(text):
    return None if text is None else date.fromisoformat(text)


def ddd(d: date) -> str:
    return entries.day_label(d)


def mon_d(d: date) -> str:
    return entries.mon_d(d)


# --------------------------------------------------------------------------- #
# the format inputs the examples store only as outputs, read off the script
# --------------------------------------------------------------------------- #
_FORMAT_NS = {"N": SimpleNamespace, "date": date, "timedelta": timedelta, "TODAY": TODAY,
              "Facts": lambda *a, **k: SimpleNamespace(args=a, kw=k)}


def _format_fn() -> ast.FunctionDef:
    tree = ast.parse(SCRIPT)
    return next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                and n.name == "format_examples")


def script_inputs() -> dict:
    """`compute_examples.py` `format_examples()`'s inputs, evaluated from its source: the
    names it assigns (`rb`, `fol`, `sil`, `chain`, `st`, `active`, `far`, …) and, per key of
    `chips`, `phase_bars`, `owner_bars` and `start_shift_right`, the arguments it passed."""
    fn = _format_fn()
    names: dict = {}
    for node in fn.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            try:
                names[node.targets[0].id] = eval(compile(ast.Expression(node.value), "<script>",
                                                         "eval"), dict(_FORMAT_NS))
            except NameError:
                continue
    ret = next(n for n in fn.body if isinstance(n, ast.Return)).value

    def call(node):
        """(function name, evaluated arguments) of a `name(args)` call, else None."""
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "rstrip"):            # `phase_bar(...).rstrip()`
            node = node.func.value
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
            return None
        try:
            return node.func.id, [eval(compile(ast.Expression(a), "<script>", "eval"),
                                       dict(_FORMAT_NS)) for a in node.args]
        except NameError:
            return None
    calls: dict = {}
    for k, v in zip(ret.keys, ret.values):
        key = ast.literal_eval(k)
        if isinstance(v, ast.Dict):
            got = {ast.literal_eval(kk): call(vv) for kk, vv in zip(v.keys, v.values)}
            calls[key] = {kk: vv for kk, vv in got.items() if vv is not None}
        elif call(v) is not None:
            calls[key] = call(v)
    names["calls"] = calls
    return names


def formats_axis() -> views.GanttAxis:
    """The axis `formats.*` were drawn on (`formats.axis`: start, k, w)."""
    a = ex("formats", "axis")
    return views.GanttAxis(day(a["start"]), a["k"], a["w"], TODAY)


def formats_cols():
    """The columns `formats.*` were drawn with (`formats.axis.cols`), as the view's `Cols`."""
    cols = ex("formats", "axis", "cols")
    Cols = pmv("Cols")
    try:
        return Cols(**cols)
    except TypeError:                       # a `Cols` that derives its gutters
        cols.pop("gutters")
        return Cols(**cols)


def formats_end() -> date:
    """The project end the script drew `formats.*` against (its `Facts(N(end=...))`)."""
    return script_inputs()["f"].args[0].end


def frame_axis(pid: str, size: str) -> views.GanttAxis:
    a = ex("frames", pid, size, "axis")
    return views.GanttAxis(day(a["start"]), a["k"], a["w"], TODAY)


# --------------------------------------------------------------------------- #
# the fixture board, its history, its variants
# --------------------------------------------------------------------------- #
def board_json() -> dict:
    """R2's board (`fixture.board_json`) with the app's seen-once flags (P2's `_settings`) so
    no first-run notice or migration writes the board; its calendar (MX) kept."""
    bj = copy.deepcopy(r2.FX["board_json"])
    flags = {k: v for k, v in pf._settings().items() if k != "calendar"}
    bj["settings"] = {**flags, **bj["settings"]}
    return bj


def project_json(bj: dict, pid: str) -> dict:
    return next(p for p in bj["projects"] if p["id"] == pid)


def task_json(bj: dict, tid: str) -> dict:
    return next(t for t in bj["tasks"] if t["id"] == tid)


_ACCEPTED: list[str] | None = None
_SKIPPED: list[str] | None = None


def _sort_damaged(folder: Path) -> None:
    """Which of R2's damaged lines R1's reader still accepts (a record out of the calendar's
    reach) and which it skips: each read alone through R1's own reader."""
    global _ACCEPTED, _SKIPPED
    if _ACCEPTED is not None:
        return
    acc, skip = [], []
    for i, line in enumerate(r2.DAMAGED):
        recs, skipped = r2.records(folder / f"damaged-{i}", [line])
        (acc if recs else skip).append(line)
        assert (len(recs), skipped) in ((1, 0), (0, 1)), line
    _ACCEPTED, _SKIPPED = acc, skip


def main_lines(folder: Path) -> list[str]:
    """R1's lines and the damaged lines R1's reader accepts: R2's 120 records, 0 skipped."""
    _sort_damaged(folder)
    return list(r2.R1_LINES) + list(_ACCEPTED)


def skipped_lines(folder: Path, n: int) -> list[str]:
    """`n` of R2's damaged lines that R1's reader skips (one skipped count each)."""
    _sort_damaged(folder)
    assert len(_SKIPPED) >= n
    return list(_SKIPPED[:n])


def stageless_globex(bj: dict, name: str = "Portal Globex", status: str = "completed") -> dict:
    """The requirements' stageless project: R2's Campaña Globex renamed, its stages removed
    (`copy_examples.refuse_no_stages_globex`, `picker.stageless_completed_line`)."""
    p = project_json(bj, "p-globex")
    p["name"], p["status"], p["stages"] = name, status, []
    return bj


def unstart(bj: dict, keep_start: bool) -> dict:
    """`variants.unstarted` (E3-R3-4): Initech's stages unstarted; its own start kept or not."""
    p = project_json(bj, "p-initech")
    for s in p["stages"]:
        s["start"], s["closed"], s["state"] = None, None, "planned"
    if not keep_start:
        p["start_date"] = None
    return bj


def stages_today(bj: dict, clear_a09: bool) -> dict:
    """`variants.tally_today` (E3-R3-11): a03 in Diseño (s2); a09 in Desarrollo (s3) or none."""
    task_json(bj, "a03")["stage"] = "s2"
    task_json(bj, "a09")["stage"] = None if clear_a09 else "s3"
    return bj


def with_inbox_card(bj: dict) -> dict:
    """An Inbox card (no project) for LLR-5970.3's second arm."""
    t = copy.deepcopy(task_json(bj, "a12"))
    t.update({"id": "inbox-1", "title": "Tarjeta suelta", "project_id": None, "stage": None})
    bj["tasks"].append(t)
    return bj


def tagged(bj: dict) -> dict:
    """Portal Acme tagged `web`, as the other board's project is: the `# web` lens holds a
    row of the open board and a row of another board."""
    project_json(bj, "p-acme").setdefault("tags", []).append(TAG)
    return bj


def archived_acme(bj: dict) -> dict:
    project_json(bj, "p-acme")["archived"] = True
    return bj


def no_projects(bj: dict) -> dict:
    bj["projects"], bj["tasks"] = [], []
    return bj


# --------------------------------------------------------------------------- #
# the hostile project at the stored limits (`compute_examples.py` hostile_project)
# --------------------------------------------------------------------------- #
HTML = EX["hostile"]["html_payloads"]


def _task(tid, title, pid, phase, created=None, due=None):
    return models.Task(id=tid, title=title, project_id=pid, phase=phase, created=created,
                       due_date=due, start_date=None)


def hostile_parts():
    """The hostile project rebuilt as the script builds it; returns (board in memory, the
    history writes), each part checked against what the examples state."""
    name = (HTML[0] + " [b]Hostil[/b] \x1b[31m" + "Proyecto muy largo " * 15
            + ":smile: [@click=quit]x")
    assert len(name) == EX["hostile"]["name_len"]
    assert views._plain_line(name)[:60] == EX["hostile"]["name_plain"]
    first = date(2025, 1, 6)
    stages = [r2._stage(f"h{k:02d}", (HTML[2] if k == 0 else "") + f"[i]Etapa[/i] {k} "
                        + "x" * 70, (first + timedelta(days=21 * k)).isoformat(),
                        (first + timedelta(days=21 * k + 18)).isoformat(), "done",
                        (first + timedelta(days=21 * k + 20)).isoformat()) for k in range(32)]
    es = [r2._entry(f"hb{k:04d}", f"h{k % 32:02d}", "roadblock",
                    (first + timedelta(days=(k * 7) % 640)).isoformat(),
                    (HTML[3] + " " if k == 1 else "") + f"Bloqueo {k} [red]rojo[/red] \x07"
                    + "y" * 50,
                    owner=(HTML[4] + "<b>" if k == 2 else
                           (f"owner{k % 60}" if k % 7 else None)),
                    nxt=(first + timedelta(days=(k * 7) % 640 + 2)).isoformat())
          for k in range(1000)]
    fields = EX["hostile"]["html_payload_fields"]
    assert fields["stage_name"] in stages[0]["name"]
    assert es[1]["text"].startswith(fields["roadblock_text"])
    assert es[2]["owner"] == fields["owner_handle"]
    proj = models.Project(id="p-big", name=name, status="completed", stages=stages,
                          start_date=first.isoformat())
    proj.extra["entries"] = es
    tasks = [_task(f"hk{k:04d}", f"Tarea {k}", "p-big", "Done",
                   f"2025-01-0{1 + k % 5}T09:00:00", (first + timedelta(days=k % 600)).isoformat())
             for k in range(2000)]
    tasks.append(_task("hk-add", fields["added_task_title"], "p-big", "Done",
                       "2025-03-03T09:00:00", "2025-03-20"))
    tasks.append(_task("hk-slip", fields["slipped_task_title"], "p-big", "Done",
                       "2025-01-02T09:00:00", "2025-02-17"))
    assert len(tasks) == EX["hostile"]["tasks"]
    writes = []

    def rec(d, hm, *records):
        stamp = f"{d}T{hm}:00"
        writes.append((stamp, [dict(r, at=stamp) for r in records]))

    rec("2025-01-02", "09:00", {"task": "hk-slip", "from": None, "to": "Backlog"})
    rec("2025-01-02", "09:05", {"kind": "date", "task": "hk-slip", "project": "p-big",
                                "field": "due", "from": None, "to": "2025-02-03"})
    rec("2025-01-31", "11:00", {"kind": "date", "task": "hk-slip", "project": "p-big",
                                "field": "due", "from": "2025-02-03", "to": "2025-02-17"})
    rec("2025-03-03", "09:00", {"task": "hk-add", "from": None, "to": "Backlog"})
    return proj, tasks, writes


def hostile_json() -> tuple[dict, list]:
    """The hostile board as a board file's JSON (R2's phases, MX), and its history writes."""
    proj, tasks, writes = hostile_parts()
    b = models.Board([proj], tasks, "unused.json", settings=board_json()["settings"],
                     phases=list(r2.FX["phases"]))
    return json.loads(b._serialized()), writes


def write_writes(board_path: Path, writes) -> None:
    """R1's writer appends each write in time order (the script's `write_history`)."""
    path = history.history_path(board_path)
    if path.exists():
        path.unlink()
    for _stamp, recs in sorted(writes, key=lambda w: w[0]):
        assert history.append_records(board_path, recs) == len(recs), recs


# --------------------------------------------------------------------------- #
# writing the boards and the registry
# --------------------------------------------------------------------------- #
@dataclasses.dataclass
class Built:
    root: Path
    open: Path
    other: Path
    registry: object
    lines: list


def build(root: Path, *, bj: dict | None = None, lines: list[str] | None = None,
          writes=None, unreadable: bool = False, extra_lines: list[str] = ()) -> Built:
    """The open board «Desarrollo» (R2's board by default, or `bj`) with its history (the
    main lines by default, or `lines`, or the R1 `writes`), the other board «Comercial» and
    their registry. `unreadable`: `history.jsonl` is a folder, so R1's reader gives `([], 1)`
    (its own `OSError` branch)."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    folder = root / "boards" / DEV_ID
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "board.json"
    path.write_text(json.dumps(board_json() if bj is None else bj, ensure_ascii=False),
                    encoding="utf-8")
    used: list = []
    if writes is not None:
        write_writes(path, writes)
    else:
        used = main_lines(root / "probe") if lines is None else list(lines)
        used += list(extra_lines)
        r2.write_lines(path, used)
    if unreadable:
        hp = history.history_path(path)
        if hp.exists():
            hp.unlink()
        hp.mkdir()
        assert history.read(path, every_kind=True) == ([], 1)
    other = root / "boards" / "comercial" / "board.json"
    pf.write_board(other, [OTHER_SPEC])
    reg = pf.write_registry(root, [(DEV_ID, DEV_NAME, DEV_COLOUR, path),
                                   ("comercial", "Comercial", "pink", other)], DEV_ID)
    from taskboard.boards import Registry
    return Built(root, path, other, Registry.load(reg, path), used)


def make_app(built: Built):
    from taskboard.app import TaskboardApp
    return TaskboardApp(board_path=str(built.open), registry=built.registry,
                        team_sync_interval=1e9)


def freeze(monkeypatch):
    """TODAY frozen in every loaded taskboard module, the postmortem's module included when it
    exists (P2's `freeze`); the clipboard stubbed. Returns P2's `Clock`."""
    for name in ("taskboard.app", "taskboard.postmortem_view", "taskboard.postmortem"):
        try:
            importlib.import_module(name)
        except ImportError:
            pass
    clock = pf.freeze(monkeypatch)
    from palette_fixture import stub_clipboard
    stub_clipboard(monkeypatch)
    return clock


class Scene:
    """One app over one built board at one size: `async with s.run() as pilot`."""

    def __init__(self, tmp_path, monkeypatch, size: str = "196x62", built: Built | None = None,
                 **build_kw):
        self.mp = monkeypatch
        self.clock = freeze(monkeypatch)
        self.built = built if built is not None else build(Path(tmp_path) / "round", **build_kw)
        self.app = make_app(self.built)
        self.size = size
        self.W, self.H = ALL_SIZES[size]

    def run(self):
        return self.app.run_test(size=(self.W, self.H), notifications=True)

    async def boot(self, pilot, view: str = "4"):
        await pf.boot(pilot, self.app, view)


# --------------------------------------------------------------------------- #
# the pilot: views, the planned project, the stack, notices
# --------------------------------------------------------------------------- #
settle = pf.settle
press = pf.press


def stack(app) -> list[str]:
    return [type(s).__name__ for s in app.screen_stack]


def top(app) -> str:
    return type(app.screen).__name__


def on_pm(app) -> bool:
    return isinstance(app.screen, view_class())


def pm_of(app) -> str | None:
    """The project id of the postmortem on top (the screen holds it, graph `__init__`)."""
    assert on_pm(app), stack(app)
    return getattr(app.screen, "project_id")


def pm_screens(app) -> list:
    cls = view_class()
    return [s for s in app.screen_stack if isinstance(s, cls)]


async def select(pilot, app, tid: str | None):
    app.selected_task_id = tid
    app.refresh_view()
    await settle(pilot)


async def select_card(pilot, app, tid: str):
    """Select the card `tid` as the owner does: in the stage gantt by `j` through its rows (its
    selection is the row under the cursor, so a selection set from outside does not hold);
    elsewhere set and repainted."""
    if app.view_mode == "gantt":
        for _ in range(60):
            if app.selected_task_id == tid:
                return
            await press(pilot, "j")
        assert app.selected_task_id == tid, ("the gantt never reached", tid)
    else:
        await select(pilot, app, tid)


def deselect(app) -> None:
    """No card selected: the kanban selects its first card again at its next repaint, so the
    selection is cleared after it, as the app clears it itself (e.g. a deleted card)."""
    app.selected_task_id = None


async def focus(pilot, app, pid: str | None):
    """`F` until the kanban's / gantt's focus is on `pid` (or off for None)."""
    for _ in range(len(app.board.projects) + 3):
        if app.focused_project_id == pid:
            return
        await press(pilot, "F")
    assert app.focused_project_id == pid, (app.focused_project_id, pid)


async def open_pm(pilot, app, pid: str, view: str = "4", *, card: str | None = None):
    """From the main screen: `view`, the planned project `pid` (focused with `F`, no card
    selected; or `card` selected and no focus), `r` → the postmortem of `pid` on top."""
    if app.view_mode != {"3": "gantt", "4": "kanban"}[view]:
        await press(pilot, view)
    await focus(pilot, app, None if card else pid)      # `F` moves the gantt's cursor too
    if card is None:
        await select(pilot, app, None)
    else:
        await select_card(pilot, app, card)
    assert app.selected_task_id == card or card is None, (card, app.selected_task_id)
    await press(pilot, "r")
    await settle(pilot, 3)
    assert on_pm(app) and pm_of(app) == pid, stack(app)


def notes(app) -> list[tuple]:
    return pf.notes_since(app, 0)


def notes_since(app, n: int) -> list[tuple]:
    return pf.notes_since(app, n)


def note(message: str, title: str = TITLE, severity: str = "warning") -> tuple:
    return (message, title, severity, False)


# --------------------------------------------------------------------------- #
# the painted screen
# --------------------------------------------------------------------------- #
grid = pf.grid
text_of = pf.text_of
fg, bg, bold = pf.fg, pf.bg, pf.bold


def rows(app) -> list[str]:
    return [text_of(r) for r in grid(app)]


def screen_text(app) -> str:
    """What the terminal shows: the top screen composited over the ones under it."""
    import io
    w, h = app.size
    con = Console(width=w, height=h, file=io.StringIO(), force_terminal=True,
                  color_system="truecolor", record=True, legacy_windows=False, safe_box=False)
    con.print(app.screen._compositor.render_update(full=True,
                                                   screen_stack=app._background_screens))
    return con.export_text(clear=False)


def frame(pid: str, size: str) -> dict:
    return ex("frames", pid, size)


def bw_of(size: str) -> int:
    return ALL_SIZES[size][0] - C["scrollbar"]


def body_n(size: str) -> int:
    W, H = ALL_SIZES[size]
    return max(0, H - PINNED - BOTTOM)


def window(app, size: str) -> list[str]:
    """The body rows on screen: rows 4.., the first `bw` cells (the scrollbar column off)."""
    g = grid(app)
    bw = bw_of(size)
    return [text_of(r, 0, bw) for r in g[PINNED:PINNED + body_n(size)]]


def want_window(body: list[str], offset: int, size: str) -> list[str]:
    n, bw = body_n(size), bw_of(size)
    out = body[offset:offset + n]
    return out + [" " * bw] * (n - len(out))


def scroller(app):
    """The postmortem's one scrolled body (graph `VerticalScroll#pm-scroll`)."""
    from textual.containers import ScrollableContainer
    found = list(app.screen.query(ScrollableContainer))
    if len(found) != 1:
        found = list(app.screen.query("#pm-scroll"))
    assert len(found) == 1, found
    return found[0]


async def painted_body(pilot, app, size: str) -> list[str]:
    """Every body row as painted: the body scrolled page by page (Textual's own
    `scroll_to`), the rows read off the screen; the offset put back to 0."""
    sc = scroller(app)
    n = body_n(size)
    # the body's own rows: its content (a shorter body leaves the rest of the viewport blank)
    total = sum(c.outer_size.height for c in sc.children if c.display) or \
        sc.virtual_size.height
    out: dict[int, str] = {}
    y = 0
    while True:
        sc.scroll_to(y=y, animate=False)
        await settle(pilot, 3)
        off = sc.scroll_offset.y
        for i, r in enumerate(window(app, size)):
            if off + i < total:
                out.setdefault(off + i, r)
        if off + n >= total:
            break
        y = off + n
    sc.scroll_to(y=0, animate=False)
    await settle(pilot, 3)
    assert sorted(out) == list(range(total)), (len(out), total)
    return [out[i] for i in range(total)]


def offset(app) -> int:
    return scroller(app).scroll_offset.y


def field_x0(cols: dict) -> int:
    """The field's first cell: label, a gutter, chip, a gutter (Definitions *Row*)."""
    return cols["label"] + 1 + cols["chip"] + 1


def rule_index(body: list[str], title_key: str) -> int:
    head = "── " + C["titles"][title_key]
    hits = [i for i, r in enumerate(body) if r.startswith(head)]
    assert len(hits) == 1, (title_key, hits)
    return hits[0]


def section_rows(body: list[str], title_key: str) -> list[str]:
    """A section's rows: its rule down to the blank row before the next section."""
    i = rule_index(body, title_key)
    out = []
    for r in body[i:]:
        if not r.strip():
            break
        out.append(r)
    return out


# --------------------------------------------------------------------------- #
# spies on the engine and the reader, the engine's variants (a patched engine)
# --------------------------------------------------------------------------- #
def patch_everywhere(monkeypatch, real, fake) -> int:
    """Replace `real` by `fake` in every loaded taskboard module that holds it."""
    n = 0
    for name, mod in list(sys.modules.items()):
        if mod is None or not (name == "taskboard" or name.startswith("taskboard.")):
            continue
        for attr, value in list(vars(mod).items()):
            if value is real:
                monkeypatch.setattr(mod, attr, fake)
                n += 1
    return n


def engine(monkeypatch, transform=None, *, raises: Exception | None = None,
           returns_none: bool = False) -> list:
    """Spy (and optionally change) R2's `compile_postmortem` wherever the view reaches it:
    every call recorded as `(arguments by name, result)` — `board`, `records`, `project_id`,
    `cal`, `today`, however the view passes them; `transform(pm)` replaces the result (a
    patched engine, the requirements' variants); `raises` / `returns_none` for LLR-5970.7."""
    import inspect
    pmv("PostmortemView")                       # the view's module loaded: its names patched too
    real = need("taskboard.postmortem", "compile_postmortem")
    sig = inspect.signature(real)
    calls: list = []

    def fake(*a, **kw):
        args = dict(sig.bind(*a, **kw).arguments)
        if raises is not None:
            calls.append((args, raises))
            raise raises
        out = None if returns_none else real(*a, **kw)
        if transform is not None and out is not None:
            out = transform(out)
        calls.append((args, out))
        return out
    assert patch_everywhere(monkeypatch, real, fake) >= 1
    return calls


def reads(monkeypatch) -> list:
    """Spy R1's `history.read` wherever it is bound: every call `(args, kwargs, result)`."""
    pmv("PostmortemView")
    real = history.read
    calls: list = []

    def fake(*a, **kw):
        out = real(*a, **kw)
        calls.append((a, kw, out))
        return out
    patch_everywhere(monkeypatch, real, fake)
    return calls


def every_kind_reads(calls) -> list:
    return [c for c in calls if c[1].get("every_kind") or (len(c[0]) > 1 and c[0][1])]


def R(obj, **kw):
    return dataclasses.replace(obj, **kw)


# the variants of `compute_examples.py` variants(), as transforms of R2's compilation
def v_unknown_plan(pm):
    return R(pm, summary=R(pm.summary, planned_days=None, delta=None))


def v_mixed(pm):
    rows_ = list(pm.stages.rows)
    rows_[2] = R(rows_[2], planned_from="stored")
    return R(pm, stages=R(pm.stages, rows=tuple(rows_)))


def v_stage_note(pm):
    return R(pm, stages=R(pm.stages, notes=tuple(ex("variants", "stages_note_rows")[0]
                                                 .split("◌ ", 1)[1:])))


def v_lead_0(pm):
    return R(pm, phases=R(pm.phases, lead=R(pm.phases.lead, count=0)))


def v_two_heights(pm):
    ew = pm.entries
    weeks = list(ew.weeks)
    i = next(k for k, w in enumerate(weeks) if w.counts[0])
    assert weeks[i].monday.isoformat() == ex("variants", "entries_two_heights", "week")
    counts = list(weeks[i].counts)
    counts[0] = 2
    weeks[i] = R(weeks[i], counts=tuple(counts))
    totals = list(ew.totals)
    totals[0] += 1
    return R(pm, entries=R(ew, weeks=tuple(weeks), totals=tuple(totals)))


def v_basis_today(pm):
    return R(pm, end_basis="today", end=TODAY)


LONG_START = date(2024, 11, 4)


def v_long(pm):
    """E3-R3-12's two-year span: Acme's start and first stage moved two years back (the
    script's `early`; the examples' `variants.long_80x24.axis.lo` is that day less one)."""
    assert LONG_START - ONE == day(ex("variants", "long_80x24", "axis", "lo"))
    rows_ = list(pm.stages.rows)
    rows_[0] = R(rows_[0], planned_start=LONG_START, start=LONG_START)
    return R(pm, start=LONG_START, stages=R(pm.stages, rows=tuple(rows_)),
             summary=R(pm.summary, planned_start=LONG_START))


def v_slip_far(pm):
    far = day(ex("variants", "slip_far_196x62", "clipped")[0])
    srows = list(pm.slips.rows)
    j = next(k for k, r in enumerate(srows) if r.scope == "stage")
    srows[j] = R(srows[j], values=(srows[j].values[0], far) + srows[j].values[1:])
    return R(pm, slips=R(pm.slips, rows=tuple(srows)))


def v_end_dec_17(pm):
    """LLR-5974.2's control: the compilation's end set to Dec 17 by a patched engine."""
    return R(pm, end=TODAY - ONE)


# --------------------------------------------------------------------------- #
# R2's compilation in memory (layer 0): the fixture board as R2's tests load it
# --------------------------------------------------------------------------- #
@dataclasses.dataclass
class Ref:
    board: models.Board
    records: list

    def compile(self, pid: str):
        return need("taskboard.postmortem", "compile_postmortem")(
            self.board, self.records, pid, r2.CAL, TODAY)


def reference(tmp_path) -> Ref:
    """R2's board loaded from its file and R2's 135 lines read by R1's reader (120 records):
    the compilation the examples' frames were painted from."""
    folder = Path(tmp_path) / "ref"
    board = r2.load_board(folder)
    recs, skipped = r2.records(folder, r2.LINES)
    assert (len(recs), skipped) == (r2.FX["reader"]["records"], r2.FX["reader"]["skipped"])
    return Ref(board, recs)


# --------------------------------------------------------------------------- #
# the big board (LLR-5983.1): R2's `performance()` load plus the hostile roadblocks
# --------------------------------------------------------------------------- #
def build_big(root: Path) -> Built:
    """R2's load (2,000 tasks, 32 stages, 50,000 records in `p-perf`), its 1,000 entries
    replaced by the hostile project's 1,000 roadblocks on its own stages, written as a board
    file beside the history R2's recipe wrote, and registered as «Desarrollo»."""
    root = Path(root)
    folder = root / "boards" / DEV_ID
    load = r2.build_load(folder)
    proj = load.board.projects[0]
    _p, _t, _w = hostile_parts()
    es = []
    for k, e in enumerate(_p.extra["entries"]):
        e = dict(e)
        e["stage"] = f"st{k % 32:02d}"
        es.append(e)
    proj.extra["entries"] = es
    load.board.settings = board_json()["settings"]
    assert len(load.board.tasks) == r2.EX["performance"]["load"]["tasks"]
    assert sum(1 for e in es if e["kind"] == "roadblock") == EX["hostile"]["roadblocks"]
    path = folder / "board.json"
    path.write_text(load.board._serialized(), encoding="utf-8")
    other = root / "boards" / "comercial" / "board.json"
    pf.write_board(other, [OTHER_SPEC])
    reg = pf.write_registry(root, [(DEV_ID, DEV_NAME, DEV_COLOUR, path),
                                   ("comercial", "Comercial", "pink", other)], DEV_ID)
    from taskboard.boards import Registry
    return Built(root, path, other, Registry.load(reg, path), [])


async def timed_async(make_run, runs: int = 5):
    """P1's `timed` for a pilot step: one untimed warm-up, then `runs` timed runs with the
    garbage collector paused; `make_run()` returns an awaitable timed from its start to its
    end (it paints). Returns (best, every time)."""
    await make_run()
    times = []
    enabled = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        for _ in range(runs):
            t0 = time.perf_counter()
            await make_run()
            times.append(time.perf_counter() - t0)
    finally:
        if enabled:
            gc.enable()
    return min(times), times


# --------------------------------------------------------------------------- #
# colours: the shipped ruler's accent cells, a cell's tone
# --------------------------------------------------------------------------- #
def accent_cells_of(text) -> set[int]:
    """The cells of a shipped Rich `Text` painted in `HEX['accent']`."""
    con = Console(width=10_000, file=None, force_terminal=True, color_system="truecolor",
                  legacy_windows=False)
    x, out = 0, set()
    for seg in text.render(con):
        st = seg.style
        hexv = st.color.triplet.hex.lower() if st and st.color and st.color.triplet else None
        for ch in seg.text:
            if hexv == HEX["accent"].lower():
                out.add(x)
            x += cell_len(ch)
    return out


def tone_style(tone: str, hue: str | None = None) -> tuple[str, bool]:
    """A `tones` entry → (fg hex, bold): `bold <key>` or `<key>`; `<project hue>` → `hue`."""
    is_bold = tone.startswith("bold ")
    key = tone[5:] if is_bold else tone
    if key == "<project hue>":
        key = hue
    return HEX[key].lower(), is_bold


def cell_style(cell) -> tuple[str | None, bool]:
    _ch, st = cell
    return fg(st), bold(st)


def keep_running(monkeypatch, app) -> list:
    """`app.exit` recorded instead of ending the pilot (`q` would)."""
    exits: list = []
    monkeypatch.setattr(app, "exit", lambda *a, **k: exits.append(a))
    return exits


def board_print(app) -> str:
    from palette_fixture import board_print as bp
    return bp(app)


def state(app) -> dict:
    """What a held seat key would change: the stack, the view, the kanban's sort, group and
    focus, the selection, the archived switch, the key bar's layer, the lens, the board."""
    main = app.screen_stack[0]
    bars = list(main.query("#keybar"))
    return {"stack": stack(app), "view": app.view_mode, "sort": app.kanban_sort,
            "group": app.kanban_group, "focus": app.focused_project_id,
            "selected": app.selected_task_id, "archived": app.show_archived,
            "layer": getattr(bars[0], "bar_layer", None) if bars else None,
            "lens": app._lens_on(), "board": board_print(app),
            "offer": getattr(app, "_report_offer", None)}


def held_keys(spec: str) -> list[str]:
    """A seat row's keys as the terminals send them (each alias of `a,b`)."""
    return spec.split(",")
