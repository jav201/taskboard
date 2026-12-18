"""incG4 (batch 2026-12-17-batch-03 · US-5704): the follow-up notice at start —
re-baselined by incP0 (batch 2026-12-18-batch-01, ruling R-E1-P0-1): batch 7's 60-s box
became the notice tray. Its title, lines, footer, 8-row cap and toast-width cut are
superseded (HLR-5732, LLR-5732.1/.2, LLR-5733.4/.5 → incP0 HLR-5810, LLR-5810.3,
LLR-5811.3, LLR-5803.4, LLR-5802.6); what stays is re-pointed at incP0's live groups and
its start toast row:

HLR-5731 / LLR-5731.1-.3 (amended) · AT-5731 · TC-6421, TC-6422, TC-6423 — when it shows:
one start toast row on the clock row (incP0 LLR-5807.1), once per application run, after
the first board starts, never under the boards home; no toolkit notification (LLR-5807.2).
LLR-5732.3 (amended) · TC-6426 — the live groups' canon order: lanes, projects, entries.
HLR-5733 / LLR-5733.1-.3, .6 (amended) · AT-5733 · TC-6427, TC-6428, TC-6429, TC-6460,
TC-6464, TC-6465, TC-6466 — every active board read without a write; unreadable and
missing boards named as rows of the first group (incP0 LLR-5806.3).
LLR-5738.3 (TC-6450, amended: the toast row and the panel row), LLR-5738.5 (TC-6452),
LLR-5739.3 (TC-6455) on the start's side.

Every incG4 value is read from `incG4/examples/examples.json` (`EX`); every incP0 row is
computed through incP0's own seams (`tray.live_groups`, `tray.toast_room`,
`tray.start_toast_row`, `ribbon.format_counter`), reached lazily (`need`) so each node
fails RED alone on base — never retyped.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from followup_present_fixture import (EX, FX, LANES, PORTAL, TODAY, board_fx_path,
                                      fixture_g, fixture_g_app, followup_toasts, frozen,
                                      load, need, no_clipboard, press, project_rec, settle,
                                      single_app, snapshot, write_board)

__all__ = ["frozen", "no_clipboard"]          # the fixtures this module uses

NOTICE = EX["notice"]
P0 = json.loads((Path(__file__).resolve().parents[1] / ".dev-flow" / "2026-12-18-batch-01"
                 / "incP0" / "examples" / "examples.json").read_text(encoding="utf-8"))
# the start toast row's lead `▌ ▲` (incP0 § Definitions), read off its committed row
START_MARK = " ".join(P0["start_toast_fixture"]["row_196"].split(" ")[:2])
N_TWO = int(NOTICE["title_two"].split()[0])     # Fixture G's roadblocks without follow-up
N_ONE = int(NOTICE["one"]["title"].split()[0])  # Desarrollo alone


def live(lanes):
    """incP0's `tray.live_groups(lanes, today)` (LLR-5806.1-.3) over `notice_lanes`'
    `(name, colour, board | None, state)` lanes — the pure builder that replaced
    `followup_notice_lines` (R-E1-P0-1)."""
    fn = need("taskboard.tray", "live_groups")
    return fn(lanes, TODAY)


def _group(groups, name: str) -> list:
    return list(groups[name] if isinstance(groups, dict) else getattr(groups, name))


def _f(row, *names):
    """A field of a live row (a dataclass, a NamedTuple or a dict), by its first name
    the row holds (the graph's entity names the fields, not their spelling)."""
    for n in names:
        if isinstance(row, dict) and n in row:
            return row[n]
        if not isinstance(row, dict) and hasattr(row, n):
            return getattr(row, n)
    raise AssertionError(f"a live row holds none of {names}: {row!r}")


def silent(groups) -> list[tuple]:
    """G1's roadblocks as (project, text, owner text, days) — `days` is `silent_days`."""
    return [(_f(r, "project", "project_name"), _f(r, "text"), _f(r, "owner", "owner_text"),
             _f(r, "silent_days", "days")) for r in _group(groups, "silent")]


def bad(groups) -> list[str]:
    """G1's bad-board rows as `<name>: <state>` (LLR-5806.3)."""
    return [f"{_f(r, 'board', 'name')}: {_f(r, 'state')}" for r in _group(groups, "bad")]


def g_lanes(root: Path, *, lanes=None, silent=True):
    """Fixture G's lanes `(name, colour, board | None, state)` in registry order, every
    readable board loaded from its file (the shipped `Board.load`)."""
    fixture_g(root, silent=silent, lanes=lanes)
    out = []
    for bid, name, colour, board_fx, state in (LANES if lanes is None else lanes):
        board = load(board_fx_path(root, bid)) if board_fx is not None else None
        out.append((name, colour, board, state))
    return out


def owner_text(src: dict) -> str:
    return f"@{src['owner']}" if src["owner"] else EX["entries"]["owner_none"]


# =========================================================================== #
# HLR-5732 — superseded by incP0's panel (R-E1-P0-1): no title, lines or footer
# =========================================================================== #
# TC-6424 (LLR-5732.1) superseded by incP0 LLR-5810.1/.2: no title and no footer — the
# panel's title row and group rules (`incP0/02-test-cases-P0.md`, TC-6653, TC-6654).
# TC-6425 (LLR-5732.2) superseded by incP0 LLR-5810.3: the roadblock line became the
# two-line panel row; its owner text (`no owner`, never `@None`) is pinned below on the
# live groups and by TC-6655.


# re-baselined (R-E1-P0-1, incP0): the order now reads off the live groups' first group
# (amended LLR-5732.3), not off the notice's lines.
def test_TC_6426_LLR_5732_3_order_is_lanes_then_projects_then_entries(tmp_path):
    """TC-6426 (LLR-5732.3 as amended by incP0): Fixture G's first group lists Portal
    Acme's `e4` (2d) before Soporte Acme's `o-e2` (3d) — registry order, not days; the
    same boards in the other lane order list Soporte first; each row's owner text is
    `@maria` / `no owner`, never `@None` (1/1). NC: sort by silent days → RED."""
    lanes = g_lanes(tmp_path / "g")
    src = NOTICE["sources"]["silent"]
    want = [(s["project"], s["text"], owner_text(s), s["days"]) for s in src]
    assert [s["project"] for s in src] == ["Portal Acme", "Soporte Acme"]
    assert src[0]["days"] < src[1]["days"]               # not sorted by days
    assert silent(live(lanes)) == want
    swapped = [lanes[2], lanes[1], lanes[0]] + lanes[3:]  # Operación before Desarrollo
    assert silent(live(swapped)) == want[::-1]
    assert not any("@None" in str(row) for row in silent(live(lanes)))


# =========================================================================== #
# HLR-5733 — unreadable and missing boards (re-pointed at the live groups)
# =========================================================================== #
# re-baselined (R-E1-P0-1, incP0): the bad boards are rows of the first group after its
# roadblock rows (amended LLR-5733.2/.3 → incP0 LLR-5806.3); no footer to stand before.
def test_TC_6428_TC_6429_LLR_5733_2_3_bad_boards_named_before_the_footer(tmp_path):
    """TC-6428 / TC-6429 (LLR-5733.2, LLR-5733.3 as amended by incP0 LLR-5806.3): Calidad
    (not JSON) is `Calidad: file unreadable` and Legal (no file) `Legal: file missing`,
    each its own row of the first group, after the readable boards' two roadblocks, which
    are still listed (2/2 + 2/2)."""
    groups = live(g_lanes(tmp_path / "g"))
    assert len(silent(groups)) == N_TWO
    assert bad(groups) == NOTICE["sources"]["bad"]
    assert bad(groups) == [NOTICE["unreadable"]["unreadable"], NOTICE["unreadable"]["missing"]]


# re-baselined (R-E1-P0-1, incP0): "no notice" is now "no roadblock row, the bad rows
# alone" — and so no start toast (incP0 LLR-5807.3; its pilot is TC-6464's AT below).
def test_TC_6464_LLR_5733_2_only_bad_boards_give_no_notice(tmp_path):
    """TC-6464 (LLR-5733.2 → incP0 LLR-5807.3): with only the unreadable Calidad and the
    missing Legal and no silent roadblock, the first group holds `notice.only_bad.count`
    roadblocks (0) and the two bad rows `notice.only_bad.bad` (1/1)."""
    lanes = [lane for lane in g_lanes(tmp_path / "g") if lane[2] is None]
    groups = live(lanes)
    assert len(silent(groups)) == NOTICE["only_bad"]["count"]
    assert bad(groups) == NOTICE["only_bad"]["bad"]
    assert NOTICE["only_bad"]["shows"] is False


# TC-6430 (LLR-5733.4) superseded by incP0 LLR-5811.3: no 8-row cap, the panel scrolls.
# TC-6431 (LLR-5733.5, both nodes) superseded by incP0 LLR-5803.4 and LLR-5802.6: no
# toolkit toast width; toast rows and panel rows are cut in cells to their own rooms
# (incP0 TC-6612, TC-6616).


# re-baselined (R-E1-P0-1, incP0): the flattened text is read off the live row (amended
# LLR-5738.3: "toast row and panel row"), not off a notice line.
def test_TC_6450_LLR_5738_3_control_characters_flattened_in_a_notice_line(tmp_path):
    """TC-6450 (LLR-5738.3 as amended by incP0): a silent roadblock whose text is
    `control.text` gives one live row whose text is `control.flattened`, with no control
    byte in any of its fields."""
    rec = project_rec(PORTAL)
    for e in rec["entries"]:
        if e["id"] == "e4":
            e["text"] = FX["CONTROL_TEXT"]
    write_board(tmp_path / "c.json", [rec])
    groups = live([("Desarrollo", "sky", load(tmp_path / "c.json"), "")])
    rows = silent(groups)
    assert len(rows) == 1, rows
    src = NOTICE["sources"]["silent"][0]                 # Portal's `e4`
    assert rows[0][1] == EX["control"]["flattened"]
    assert rows[0][2:] == (owner_text(src), src["days"])
    flat = "".join(str(x) for x in rows[0])
    assert not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in flat)


# re-baselined (R-E1-P0-1, incP0): the project and board names are read off the live
# rows (amended LLR-5738.3), where the panel row takes them.
def test_TC_6450_LLR_5738_3_a_CR_LF_TAB_project_and_board_name_flattened(tmp_path):
    """TC-6450 (LLR-5738.3 as amended by incP0, E5 mutant ruling F-3): a silent roadblock
    in a project named `Portal\\tAcme\\r\\nDos` and an unreadable board named
    `Calidad\\r\\n\\tInterna` give one roadblock row of project `Portal Acme Dos` and one
    bad row `Calidad Interna: file unreadable`, with no control byte left (3/3)."""
    rec = project_rec(PORTAL)
    rec["name"] = "Portal\tAcme\r\nDos"
    for e in rec["entries"]:
        if e["id"] == "e4":
            e["text"] = "API"
    write_board(tmp_path / "n.json", [rec])
    lanes = [("Desarrollo", "sky", load(tmp_path / "n.json"), ""),
             ("Calidad\r\n\tInterna", "orange", None, "file unreadable")]
    groups = live(lanes)
    rows = silent(groups)
    assert len(rows) == 1 and rows[0][0] == "Portal Acme Dos", rows
    assert bad(groups) == ["Calidad Interna: file unreadable"]
    flat = "".join(str(x) for x in rows[0]) + "".join(bad(groups))
    assert not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in flat)


def _hostile_projects() -> list[dict]:
    """LLR-5738.5's hostile stored entries: `7`, `[None, {"text": 12}]`, a list nested 40
    deep beside a valid entry, and a 100,000-character text."""
    valid = FX["_control_project"].entries[0]._asdict()
    valid = dict(valid, stakeholders=[], text="Nota válida")
    huge = dict(valid, id="h4-e1", text="x" * 100_000)
    return [dict(project_rec(PORTAL, entries=7), id="h1", name="Hostil uno"),
            dict(project_rec(PORTAL, entries=[None, {"text": 12}]), id="h2", name="Hostil dos"),
            dict(project_rec(PORTAL, entries=[FX["_nest"](40, "x", "list"), valid]),
                 id="h3", name="Hostil tres"),
            dict(project_rec(PORTAL, entries=[huge]), id="h4", name="Hostil cuatro")]


# re-baselined (R-E1-P0-1, incP0): the hostile board is read by the live-group builder
# (LLR-5738.5 on incP0's read), not by the notice formatter.
def test_TC_6452_LLR_5738_5_hostile_stored_entries_never_raise(tmp_path):
    """TC-6452 (LLR-5738.5): a board of hostile stored entries between Desarrollo and
    Operación raises nothing in the live-group builder; its first group still lists the
    readable boards' two silent roadblocks (`notice.sources.silent`), in order."""
    g = g_lanes(tmp_path / "g")
    write_board(tmp_path / "hostile.json", _hostile_projects())
    lanes = [g[0], ("Hostil", "orange", load(tmp_path / "hostile.json"), ""), g[2]]
    groups = live(lanes)
    assert [(p, t) for p, t, _o, _d in silent(groups)] == [
        (s["project"], s["text"]) for s in NOTICE["sources"]["silent"]]
    assert bad(groups) == []


# =========================================================================== #
# HLR-5733 — the no-write read of another board
# =========================================================================== #
def _probe(folder: Path) -> None:
    import json
    folder.mkdir(parents=True)
    (folder / "deep1000.json").write_text(json.dumps(FX["_deep1000"]), encoding="utf-8")
    (folder / "deep40.json").write_text(json.dumps(FX["_deep40"]), encoding="utf-8")
    (folder / "calidad.json").write_text("{ not json", encoding="utf-8")
    (folder / "array.json").write_text("[1, 2]", encoding="utf-8")


def test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing(tmp_path):
    """TC-6460 / TC-6427 / TC-6429 (LLR-5733.1-.3): `read_board_quiet` classifies the
    probe's files as `notice.readonly.states` — the 1,000-deep board and the non-object
    and non-JSON files `file unreadable`, the absent Legal `file missing`, the 40-deep
    board readable with `deep40_projects` and `deep40_entries_kept` — and the folder's
    files are the same after (`notice.readonly.new_files` is `[]`, no `.corrupt`)."""
    quiet = need("taskboard.app", "read_board_quiet")
    ro = NOTICE["readonly"]
    folder = tmp_path / "quiet"
    _probe(folder)
    before = snapshot(folder)
    states = {}
    for name in ro["states"]:
        board, state = quiet(folder / name)
        states[name] = state
        assert (board is None) == (state != ""), (name, board, state)
    assert states == ro["states"]
    board, _ = quiet(folder / "deep40.json")
    assert [p.name for p in board.projects] == ro["deep40_projects"]
    entries = need("taskboard.entries", "project_entries")
    assert len(entries(board.projects[0])) == ro["deep40_entries_kept"]
    assert snapshot(folder) == before
    assert sorted(set(snapshot(folder)) - set(before)) == ro["new_files"]
    assert not (folder / "legal.json").exists()


def test_TC_6466_LLR_5733_6_a_path_that_is_not_a_regular_file_is_never_opened(tmp_path,
                                                                             monkeypatch):
    """TC-6466 (LLR-5733.6, R-E5-7): a registry path that is not a regular file — a FIFO,
    a folder, the `/dev/null` device — reads `notice.readonly.locked_state` (`file
    unreadable`) and is never opened, so the start cannot hang on it; a regular board
    and a missing one still read as before. Why: the read opened every path, and a FIFO
    in `boards.json` blocked the start for ever with no writer (E5-G4-1). NC: open the
    path before checking what it is → the FIFO read blocks (released by this test after
    2 s) and every such path shows in the opened list: RED."""
    import threading
    quiet = need("taskboard.app", "read_board_quiet")
    unreadable = NOTICE["readonly"]["locked_state"]
    opened: list[str] = []
    real = Path.read_text

    def spy(self, *args, **kwargs):
        opened.append(str(self))
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", spy)
    odd = [tmp_path / "folder.json"]
    odd[0].mkdir()
    if Path("/dev/null").exists():
        odd.append(Path("/dev/null"))
    if hasattr(os, "mkfifo"):
        fifo = tmp_path / "fifo.json"
        os.mkfifo(fifo)
        got: dict = {}
        t = threading.Thread(target=lambda: got.setdefault("fifo", quiet(fifo)), daemon=True)
        t.start()
        t.join(2.0)
        hung = t.is_alive()
        if hung:                    # release the blocked open so the test can end
            os.close(os.open(fifo, os.O_WRONLY | os.O_NONBLOCK))
            t.join(2.0)
        assert not hung, "the read opened the FIFO and blocked"
        assert got["fifo"] == (None, unreadable)
        odd.append(fifo)
    for path in odd:
        assert quiet(path) == (None, unreadable), path
    assert [o for o in opened if o in {str(p) for p in odd}] == []
    good = tmp_path / "good.json"
    good.write_text('{"projects": []}', encoding="utf-8")
    board, state = quiet(good)
    assert board is not None and state == ""
    assert quiet(tmp_path / "absent.json") == (None, "file missing")


@pytest.mark.skipif(os.name != "posix" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="a mode-000 folder denies reading only to a non-root POSIX user")
def test_TC_6465_LLR_5733_3_a_locked_board_is_unreadable_not_missing(tmp_path):
    """TC-6465 (LLR-5733.3): a board in a mode-000 folder reads `notice.readonly.
    locked_state` although `Path.exists()` says `locked_path_exists_says` (1/1).

    The existence probe is `os.path.exists`, which is what `Path.exists()` calls on
    Python 3.14 (where the examples were computed): False for a path it cannot stat.
    On 3.12 — the floor `pyproject.toml` declares and CI runs — `Path.exists()`
    re-raises the EACCES as `PermissionError` instead, so calling it here crashed the
    test rather than show the trap; `os.path.exists` says False on both."""
    import json
    quiet = need("taskboard.app", "read_board_quiet")
    locked = tmp_path / "locked"
    locked.mkdir()
    (locked / "board.json").write_text(json.dumps({"projects": [], "tasks": []}),
                                       encoding="utf-8")
    os.chmod(locked, 0)
    try:
        board, state = quiet(locked / "board.json")
        exists = os.path.exists(locked / "board.json")
    finally:
        os.chmod(locked, 0o700)
    assert (board, state) == (None, NOTICE["readonly"]["locked_state"])
    assert exists is NOTICE["readonly"]["locked_path_exists_says"]


# =========================================================================== #
# HLR-5731 / AT-5731 — the start toast's timing and lifetime (through the pilot)
# =========================================================================== #
def _rows(app) -> list[str]:
    """The top screen's painted rows (the compositor's strips)."""
    return ["".join(seg.text for seg in strip)
            for strip in app.screen._compositor.render_strips(app.screen.size)]


def clock_row(app) -> str:
    """The main screen's clock row, `H − 3` (incP0's toast seat on the main screen)."""
    return _rows(app)[app.size[1] - 3]


def start_row(app, n: int) -> str:
    """The start toast row the app must paint (incP0 LLR-5807.1), computed through incP0's
    own seams: `start_toast_row(n, toast_room(W, C), main=True)`, `C` the Ribbon's left
    padding plus its painted clock text (incP0 § Definitions, *Clock cells*)."""
    from taskboard import views
    rendered = app.screen_stack[0].query_one("#ribbon").render()
    cells = 1 + views.vis(str(getattr(rendered, "plain", rendered)))
    room = need("taskboard.tray", "toast_room")(app.size[0], cells)
    row = need("taskboard.tray", "start_toast_row")(n, room, True)
    return str(getattr(row, "plain", row))


def counter(app) -> str:
    """The main screen's `#counter` span as painted text ("" while not displayed)."""
    found = app.screen_stack[0].query("#counter")
    assert found, "no #counter span on the status line's row (incP0 LLR-5804.3)"
    w = found.first()
    if not w.display:
        return ""
    rendered = w.render()
    return str(getattr(rendered, "plain", rendered)).strip()


def counter_form(app, n: int, m: int, y_part: bool) -> str:
    """incP0's counter at the app's status-line content width (`W − 2`, LLR-5804.1)."""
    text = need("taskboard.ribbon", "format_counter")(n, m, y_part, app.size[0] - 2)
    return str(getattr(text, "plain", text))


def tray_rows(app) -> list[str]:
    """The open `y` panel's painted content rows (incP0 HLR-5809/5810)."""
    found = app.screen_stack[0].query("#tray")
    assert found, "no #tray panel (incP0 HLR-5809)"
    r = found.first().content_region
    strips = app.screen._compositor.render_strips(app.screen.size)
    return [s.crop(r.x, r.x + r.width).text for s in strips[r.y:r.y + r.height]]


def toast_clock(app) -> list[float]:
    """incP0's toast clock seam `TaskboardApp._tray_clock` (E3-P0-12), replaced on the
    app instance before the start toast shows; the returned cell is its time."""
    assert hasattr(type(app), "_tray_clock"), "TaskboardApp._tray_clock does not exist"
    now = [1000.0]
    app._tray_clock = lambda: now[0]
    return now


async def expire_toast(app, pilot, now: list[float]) -> None:
    """The toast's 6 s pass on the toast clock (incP0 LLR-5803.1); one shared tick."""
    now[0] += P0["constants"]["toast_seconds"]
    app._tick()
    await settle(pilot)


# re-baselined (R-E1-P0-1, incP0): the 60-s warning Toast became one start toast row on
# the clock row and no toolkit notification (LLR-5731.1 superseded by LLR-5807.1/.2).
async def test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount(
        tmp_path, frozen):
    """TC-6421 (LLR-5731.1 → incP0 LLR-5807.1/.2): a single board (Desarrollo: Portal's
    `e4` is silent) paints at mount the start toast row for N = 1 at the end of the clock
    row, and the toolkit list holds no follow-up notification; the same board with the
    silent roadblock removed paints no start toast and its counter has no `▲` part."""
    from followup_present_fixture import APP
    app = single_app(tmp_path / "one" / "board.json", [project_rec(PORTAL), project_rec(APP)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert followup_toasts(app) == [], [(n.title, n.message) for n in app._notifications]
        assert clock_row(app).endswith(start_row(app, N_ONE)), clock_row(app)
        assert counter(app).startswith(counter_form(app, N_ONE, 0, False))
    quiet = [e for e in project_rec(PORTAL)["entries"] if e["id"] not in ("e4", "e4f1", "e4f2")]
    app = single_app(tmp_path / "none" / "board.json",
                     [project_rec(PORTAL, entries=quiet), project_rec(APP)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert followup_toasts(app) == []
        assert START_MARK not in clock_row(app)
        assert "▲" not in counter(app)


def _spy(monkeypatch):
    """Count `_notify_followups` and `notice_lanes` calls (both must exist)."""
    from taskboard import app as app_module
    need("taskboard.app", "notice_lanes")
    assert hasattr(app_module.TaskboardApp, "_notify_followups"), "no _notify_followups"
    calls = {"notify": 0, "lanes": 0}
    real_notify, real_lanes = app_module.TaskboardApp._notify_followups, app_module.notice_lanes

    def notify(self, *a, **kw):
        calls["notify"] += 1
        return real_notify(self, *a, **kw)

    def lanes(*a, **kw):
        calls["lanes"] += 1
        return real_lanes(*a, **kw)

    monkeypatch.setattr(app_module.TaskboardApp, "_notify_followups", notify)
    monkeypatch.setattr(app_module, "notice_lanes", lanes)
    return calls



# re-baselined (R-E1-P0-1, incP0): under the home nothing shows and nothing is read; after
# `enter` the start toast ROW shows (amended LLR-5731.2, incP0 LLR-5807.1), never again
# after `B` (amended LLR-5731.3), read on the toast clock past its 6 s.
async def test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home(tmp_path, frozen, monkeypatch):
    """TC-6422 (LLR-5731.2 as amended): Fixture G (5 active boards) opens the home; until
    `enter` no start toast is painted and neither `_notify_followups` nor `notice_lanes`
    ran; after `enter` the clock row ends with the start toast row for N = 2, the lanes
    were read once and the toolkit holds no follow-up notification; once its 6 s pass, `B`
    and `esc` show it no more and read nothing again (3/3)."""
    calls = _spy(monkeypatch)
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        assert not any(START_MARK in r for r in _rows(app))
        assert followup_toasts(app) == []
        assert calls == {"notify": 0, "lanes": 0}
        now = toast_clock(app)
        await press(pilot, "enter")
        assert type(app.screen).__name__ != "BoardsHome"
        assert followup_toasts(app) == []
        assert clock_row(app).endswith(start_row(app, N_TWO)), clock_row(app)
        assert calls["notify"] >= 1 and calls["lanes"] == 1
        await expire_toast(app, pilot, now)
        assert START_MARK not in clock_row(app)
        await press(pilot, "B")
        assert type(app.screen).__name__ == "BoardsHome"
        await press(pilot, "escape")
        assert START_MARK not in clock_row(app) and calls["lanes"] == 1
        assert followup_toasts(app) == []


# re-baselined (R-E1-P0-1, incP0): "one toolkit Toast in the session" became "one start
# toast row in the run" (amended LLR-5731.3), read on the toast clock.
async def test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start(tmp_path, frozen):
    """TC-6423 (LLR-5731.3 as amended): leave the home (the start toast once), let its 6 s
    pass, then switch to Comercial, to Operación and back to Desarrollo through `B` — no
    start toast row again, and no follow-up toolkit notification in the session (3/3)."""
    app, _built = fixture_g_app(tmp_path)
    now = toast_clock(app)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert clock_row(app).endswith(start_row(app, N_TWO)), clock_row(app)
        await expire_toast(app, pilot, now)
        for keys, bid in ((("right",), "com"), (("right",), "ops"), (("up",), "dev")):
            await press(pilot, "B")
            assert type(app.screen).__name__ == "BoardsHome"
            await press(pilot, *keys, "enter")
            assert app.board_id == bid, (bid, app.board_id)
            assert START_MARK not in clock_row(app), (bid, clock_row(app))
        assert followup_toasts(app) == []


# re-baselined (R-E1-P0-1, incP0): no start toast ROW and no toolkit notice; the bad boards
# alone give the counter its `y` part only (incP0 LLR-5807.3, LLR-5804.2).
async def test_TC_6455_LLR_5739_3_no_silent_roadblock_no_notice(tmp_path, frozen,
                                                               monkeypatch):
    """TC-6455 (LLR-5739.3 as amended): Fixture G with its two silent roadblocks removed —
    the start IS evaluated after leaving the home (its lanes read once), paints no start
    toast row (no `0 roadblocks …` either) and the counter has no `▲` part but its `y` part
    (the Calidad and Legal rows) (1/1)."""
    calls = _spy(monkeypatch)
    app, _built = fixture_g_app(tmp_path, silent=False)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert calls["lanes"] == 1
        assert followup_toasts(app) == []
        assert not any("without follow-up" in str(n.title) for n in app._notifications)
        assert START_MARK not in clock_row(app)
        assert "▲" not in counter(app)
        assert counter(app).endswith(counter_form(app, 0, 0, True))


# re-baselined (R-E1-P0-1, incP0): the notice's title and message became the start toast
# row (whole at 80, incP0 LLR-5807.1) and the counter's `▲ <N>` part (LLR-5804.1).
@pytest.mark.parametrize("w", [196, 80])
async def test_AT_5732_the_notice_at_start_equals_the_examples(tmp_path, frozen, w):
    """AT-5732 (as amended by incP0): the app at `w` columns on Fixture G, after `enter` —
    the clock row ends with the start toast row for N = 2, whole (its body is incG4's
    `notice.title_two`), the toolkit holds no follow-up notification, and the counter
    opens with `▲ 2` in its width's form."""
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=(w, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        row = start_row(app, N_TWO)
        assert NOTICE["title_two"] in row, row
        assert clock_row(app).endswith(row), clock_row(app)
        assert followup_toasts(app) == []
        assert counter(app).startswith(counter_form(app, N_TWO, 0, False)), counter(app)


# TC-6431 (LLR-5733.5, the painted-toast node) superseded by incP0 LLR-5803.3/.4: the
# start toast is one row within the toast room, never a toolkit box (incP0 TC-6639).


# re-baselined (R-E1-P0-1, incP0): "no toast" is now "no start toast row, the counter's
# `y` part alone" (incP0 LLR-5807.3); the no-write read is unchanged.
async def test_TC_6464_AT_5732_only_bad_boards_show_no_toast_and_write_nothing(
        tmp_path, frozen, monkeypatch):
    """TC-6464 (LLR-5733.2 → incP0 LLR-5807.3): Comercial (no silent roadblock) open beside
    the unreadable Calidad and missing Legal → the start is evaluated (its lanes read
    once), no start toast row, the counter shows only its `y` part, no follow-up toolkit
    notification, and no file written or created."""
    calls = _spy(monkeypatch)
    lanes = [lane for lane in LANES if lane[0] in ("com", "qa", "legal")]
    app, built = fixture_g_app(tmp_path, lanes=lanes)
    before = snapshot(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert calls["lanes"] == 1
        assert followup_toasts(app) == []
        assert START_MARK not in clock_row(app)
        assert counter(app) == counter_form(app, 0, 0, True), counter(app)
    assert snapshot(tmp_path) == before
    assert not built["paths"]["legal"].exists()


# re-baselined (R-E1-P0-1, incP0): the roadblocks are counted (`▲ 2`) and the start toast
# row painted instead of the notice's lines; the panel's re-read (`y`) writes nothing too.
async def test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write(tmp_path, frozen):
    """TC-6427 (LLR-5733.1 as amended): after the start on Fixture G — and after `y` opens
    the panel, which reads every board again (incP0 LLR-5806.4) — every board file and
    `boards.json` keep their bytes and mtime and no Legal file exists; Portal Acme's and
    Soporte Acme's roadblocks are counted (`▲ 2`) and the start toast row was painted
    (2/2)."""
    app, built = fixture_g_app(tmp_path)
    before = snapshot(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert clock_row(app).endswith(start_row(app, N_TWO)), clock_row(app)
        assert counter(app).startswith(counter_form(app, N_TWO, 0, False)), counter(app)
        await press(pilot, "y")
        assert NOTICE["unreadable"]["missing"] in [r.rstrip() for r in tray_rows(app)]
    assert snapshot(tmp_path) == before
    assert not built["paths"]["legal"].exists()


# re-baselined (R-E1-P0-1, incP0): the deep board is named as a panel row of the first
# group (incP0 LLR-5806.3) instead of a notice line; the no-write claim is unchanged.
async def test_TC_6427_AT_5733_through_the_home_the_notice_read_writes_nothing(
        tmp_path, frozen):
    """TC-6427 / AT-5733 (LLR-5733.1 as amended by R-E5-8 and incP0): a registry start
    through the boards home, Fixture G plus a 1,000-deep valid-JSON board: the start's own
    read (after `↵` leaves the home) and the panel's (`y`) change no file — every byte and
    mtime equal to the moment the home was up — and the panel names the deep board
    `Profundo: file unreadable`; the only file the whole start adds is the shipped home's
    `peek_board` backup beside that already-corrupt board (`notice.readonly.
    shipped_peek_board`'s `.corrupt` suffix, R-E3-4, backlog). NC: read the boards
    through `peek_board` or `Board.load` → a write after `↵`: RED."""
    deep = board_fx_path(tmp_path, "deep")
    deep.parent.mkdir(parents=True)
    deep.write_text(json.dumps(FX["_deep1000"]), encoding="utf-8")
    app, built = fixture_g_app(tmp_path, extra=[("deep", "Profundo", "orange", deep)])
    before = snapshot(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        at_home = snapshot(tmp_path)
        await press(pilot, "enter")
        assert followup_toasts(app) == []
        assert clock_row(app).endswith(start_row(app, N_TWO)), clock_row(app)
        await press(pilot, "y")
        assert "Profundo: file unreadable" in [r.rstrip() for r in tray_rows(app)]
        assert snapshot(tmp_path) == at_home
    peek = NOTICE["readonly"]["shipped_peek_board"]
    suffix = peek["new_files"][0][len("deep1000.json"):]
    added = sorted(set(at_home) - set(before))
    assert added == [str(deep.relative_to(tmp_path)) + suffix]
    assert {k: v for k, v in at_home.items() if k in before} == before
    assert not built["paths"]["legal"].exists()


# re-baselined (R-E1-P0-1, incP0): the deep and locked boards are named as panel rows
# (incP0 LLR-5806.3) and the roadblocks counted; no folder gains a file, as before. The
# `--open` notice raised after the start replaces the start toast row (incP0 LLR-5803.5),
# so this node reads the counter and the panel, not the clock row.
async def test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched(
        tmp_path, frozen):
    """TC-6460 / TC-6465 (LLR-5733.1, LLR-5733.3 as amended): an unlisted Desarrollo
    (`--open`, so no home peeks a board) beside Operación, a 1,000-deep valid-JSON board
    and a board in a mode-000 folder: the panel names both `<name>: file unreadable`
    (never `file missing`), the two silent roadblocks are counted (`▲ 2`), no toolkit
    follow-up notification exists, and no folder gains a file (`.corrupt` included)."""
    from taskboard.app import TaskboardApp
    from taskboard.boards import Registry
    from followup_present_fixture import write_fx_board, write_registry
    ops = write_fx_board(tmp_path, "ops", FX["OPS"])
    deep = board_fx_path(tmp_path, "deep")
    deep.parent.mkdir(parents=True)
    deep.write_text(json.dumps(FX["_deep1000"]), encoding="utf-8")
    locked = board_fx_path(tmp_path, "locked")
    locked.parent.mkdir(parents=True)
    locked.write_text(json.dumps({"projects": [], "tasks": []}), encoding="utf-8")
    reg = write_registry(tmp_path, [("ops", "Operación", "violet", ops),
                                    ("deep", "Profundo", "orange", deep),
                                    ("locked", "Cerrado", "pink", locked)], "ops")
    dev = write_fx_board(tmp_path / "unlisted", "dev", FX["DEV"])
    app = TaskboardApp(board_path=str(dev), registry=Registry.load(reg, ops),
                       team_sync_interval=1e9)
    lock = os.name == "posix" and not (hasattr(os, "geteuid") and os.geteuid() == 0)
    if lock:
        os.chmod(locked.parent, 0)
    try:
        async with app.run_test(size=(196, 62), notifications=True) as pilot:
            await settle(pilot)
            assert followup_toasts(app) == []
            assert counter(app).startswith(counter_form(app, N_TWO, 0, False)), counter(app)
            await press(pilot, "y")
            rows = [r.rstrip() for r in tray_rows(app)]
            assert "Profundo: file unreadable" in rows, rows
            if lock:
                assert "Cerrado: file unreadable" in rows
                assert "Cerrado: file missing" not in rows
    finally:
        if lock:
            os.chmod(locked.parent, 0o700)
    assert sorted(p.name for p in deep.parent.iterdir()) == [deep.name]
    assert not list(tmp_path.rglob("*.corrupt"))


# re-baselined (R-E1-P0-1, incP0): the start toast row and the counter instead of the
# notice's title and lines (LLR-5738.5 on incP0's start).
async def test_TC_6452_AT_5733_a_hostile_board_does_not_stop_the_start(tmp_path, frozen):
    """TC-6452 (LLR-5738.5): a hostile board (`7`, `[None, {"text": 12}]`, a 40-deep list,
    a 100,000-character text) in place of Calidad — the start paints the start toast row
    for the readable boards' two roadblocks, counts `▲ 2`, and raises no traceback."""
    hostile = write_board(board_fx_path(tmp_path, "qa"), _hostile_projects())
    lanes = [lane for lane in LANES if lane[0] in ("dev", "com", "ops")]
    app, _built = fixture_g_app(tmp_path, lanes=lanes,
                                extra=[("hostil", "Hostil", "orange", hostile)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert followup_toasts(app) == []
        assert clock_row(app).endswith(start_row(app, N_TWO)), clock_row(app)
        assert counter(app).startswith(counter_form(app, N_TWO, 0, False)), counter(app)
        assert app.is_running
