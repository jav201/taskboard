"""incG4 (batch 2026-12-17-batch-03 · US-5704): the follow-up notice at start.

HLR-5731 / LLR-5731.1-.3 · AT-5731 · TC-6421, TC-6422, TC-6423 — when it shows: once per
application start, after the first board starts, never under the boards home.
HLR-5732 / LLR-5732.1-.3 · AT-5732 · TC-6424, TC-6425, TC-6426 — its exact title, lines,
owner text (`no owner`) and order.
HLR-5733 / LLR-5733.1-.5 · AT-5733 · TC-6427 … TC-6431, TC-6460, TC-6464, TC-6465 — every
active board read without a write, unreadable and missing boards named, the 8-row cap and
the cut to the toast's content width.
LLR-5738.3 (TC-6450), LLR-5738.5 (TC-6452), LLR-5739.3 (TC-6455) on the notice's side.

Every expected value is read from `incG4/examples/examples.json`; the inputs are the
examples script's own (`followup_present_fixture`). The pure formatter, the no-write
reader and the lanes are reached lazily (`need`) so each node fails RED alone on base.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from followup_present_fixture import (EX, FX, LANES, PORTAL, TODAY, WIDTHS, board_fx_path,
                                      ex, fixture_g, fixture_g_app, followup_toasts, frozen,
                                      load, need, no_clipboard, press, project_rec, settle,
                                      single_app, snapshot, write_board)

__all__ = ["frozen", "no_clipboard"]          # the fixtures this module uses

NOTICE = EX["notice"]
ROW_RE = re.compile(r"^«(?P<text>.*)» · @(?P<owner>\S+) · (?P<days>\d+)d · (?P<project>.*)$")


def notice_lines(lanes, width):
    """`app.followup_notice_lines(lanes, today, content_width)` → (title, message, count)
    at terminal width `width`: the app measures the painted toast's content width and
    hands it to the formatter (R-BE-2); here it is the examples' `toast.content_width`."""
    fn = need("taskboard.app", "followup_notice_lines")
    title, message, count = fn(lanes, TODAY, EX["toast"]["content_width"][str(width)])
    return title, message, count


def g_lanes(root: Path, *, lanes=None, silent=True):
    """Fixture G's lanes `(name, colour, board | None, state)` in registry order, every
    readable board loaded from its file (the shipped `Board.load`)."""
    fixture_g(root, silent=silent, lanes=lanes)
    out = []
    for bid, name, colour, board_fx, state in (LANES if lanes is None else lanes):
        board = load(board_fx_path(root, bid)) if board_fx is not None else None
        out.append((name, colour, board, state))
    return out


def full_row(src: dict) -> str:
    """A notice line before its cut, from `notice.sources.silent` (HLR-5732's format)."""
    owner = f"@{src['owner']}" if src["owner"] else ex("entries", "owner_none")
    return f"«{src['text']}» · {owner} · {src['days']}d · {src['project']}"


def roadblock_board(path: Path, rows: list[str]):
    """A board holding Portal Acme with one silent roadblock per notice row: opened the
    day before its follow-up date, which is `<N>` days before TODAY (so `<N>d`)."""
    from datetime import timedelta
    entries = []
    for i, row in enumerate(rows, 1):
        m = ROW_RE.match(row)
        assert m, row
        days = int(m["days"])
        nxt = TODAY - timedelta(days=days)
        entries.append({"id": f"rb{i}", "stage": "s3", "kind": "roadblock",
                        "at": (nxt - timedelta(days=1)).isoformat(), "text": m["text"],
                        "owner": m["owner"], "next": nxt.isoformat(), "stakeholders": [],
                        "parent": None, "task_id": None})
    assert all(ROW_RE.match(r)["project"] == PORTAL.name for r in rows)
    write_board(path, [project_rec(PORTAL, entries=entries)])
    return load(path)


# =========================================================================== #
# HLR-5732 — the notice's exact text, owner text and order (pure formatter)
# =========================================================================== #
def test_TC_6424_LLR_5732_1_plural_title_and_footer(tmp_path):
    """TC-6424 (LLR-5732.1): Fixture G (N = 2) is titled `notice.title_two`; one silent
    roadblock is titled `notice.title_one` (`notice.one`); the footer is the last line
    at every width — cut to the content width where it does not fit, as
    `notice.80.lines[-1]` is (3/3)."""
    from taskboard import views
    lanes = g_lanes(tmp_path / "g")
    for w in WIDTHS:
        title, message, count = notice_lines(lanes, w)
        assert (title, count) == (NOTICE["title_two"], 2), (w, title, count)
        # the footer, cut like every line to the content width (at 80: `notice.80.lines[-1]`)
        cw = EX["toast"]["content_width"][str(w)]
        assert message.split("\n")[-1] == views.clip(NOTICE["footer"], cw), (w, message)
        assert message.split("\n")[-1] == NOTICE[str(w)]["lines"][-1], w
    one = [lanes[0]]                         # Desarrollo alone: only Portal's `e4` is silent
    title, message, count = notice_lines(one, 196)
    assert (title, count) == (NOTICE["title_one"], 1)
    assert title == NOTICE["one"]["title"]
    assert message == NOTICE["one"]["message"]


def test_TC_6425_LLR_5732_2_line_format_and_owner_text(tmp_path):
    """TC-6425 (LLR-5732.2): at 118 columns the two roadblock lines are
    `notice.118.lines[:2]`, each the cut of its full row `«<text>» · <owner text> · <N>d ·
    <project>` from `notice.sources.silent` — `@maria` for Portal's, `no owner` for
    Soporte's owner-less one, never `@None` (2/2)."""
    lanes = g_lanes(tmp_path / "g")
    from taskboard import views
    for w in WIDTHS:
        _title, message, _n = notice_lines(lanes, w)
        lines = message.split("\n")
        cw = EX["toast"]["content_width"][str(w)]
        want = [views.clip(full_row(src), cw) for src in NOTICE["sources"]["silent"]]
        assert lines[:2] == want, (w, lines[:2], want)
        assert lines[:2] == NOTICE[str(w)]["lines"][:2], w
        assert "@None" not in message
    src = NOTICE["sources"]["silent"]
    assert src[0]["owner"] is not None and f" · @{src[0]['owner']} · " in full_row(src[0])
    assert src[1]["owner"] is None
    assert f" · {ex('entries', 'owner_none')} · " in full_row(src[1])


def test_TC_6426_LLR_5732_3_order_is_lanes_then_projects_then_entries(tmp_path):
    """TC-6426 (LLR-5732.3): Fixture G lists Portal Acme's `e4` (2d) before Soporte
    Acme's `o-e2` (3d) — registry order, not days; the same boards in the other lane
    order list Soporte first (1/1)."""
    lanes = g_lanes(tmp_path / "g")
    _t, message, _n = notice_lines(lanes, 196)
    lines = message.split("\n")
    assert lines[:2] == NOTICE["196"]["lines"][:2]
    src = NOTICE["sources"]["silent"]
    assert [s["project"] for s in src] == ["Portal Acme", "Soporte Acme"]
    assert src[0]["days"] < src[1]["days"]               # not sorted by days
    swapped = [lanes[2], lanes[1], lanes[0]] + lanes[3:]  # Operación before Desarrollo
    _t, message2, _n = notice_lines(swapped, 196)
    assert message2.split("\n")[:2] == NOTICE["196"]["lines"][1::-1]


# =========================================================================== #
# HLR-5733 — unreadable and missing boards, the cap and the cut (pure formatter)
# =========================================================================== #
def test_TC_6428_TC_6429_LLR_5733_2_3_bad_boards_named_before_the_footer(tmp_path):
    """TC-6428 / TC-6429 (LLR-5733.2, LLR-5733.3): Calidad (not JSON) is
    `Calidad: file unreadable` and Legal (no file) `Legal: file missing`, each on its own
    line after the roadblock lines and before the footer, and the readable boards'
    roadblocks are still listed (2/2 + 2/2)."""
    lanes = g_lanes(tmp_path / "g")
    _t, message, count = notice_lines(lanes, 196)
    lines = message.split("\n")
    assert count == 2
    assert lines[2:4] == NOTICE["sources"]["bad"]
    assert lines[2] == NOTICE["unreadable"]["unreadable"]
    assert lines[3] == NOTICE["unreadable"]["missing"]
    assert lines[-1] == NOTICE["footer"] and len(lines) == 5
    assert lines == NOTICE["196"]["lines"]


def test_TC_6464_LLR_5733_2_only_bad_boards_give_no_notice(tmp_path):
    """TC-6464 (LLR-5733.2): with only the unreadable Calidad and missing Legal boards and
    no silent roadblock, the count is `notice.only_bad.count` and nothing shows (1/1)."""
    bad = [lane for lane in g_lanes(tmp_path / "g") if lane[2] is None]
    _t, _m, count = notice_lines(bad, 196)
    assert count == NOTICE["only_bad"]["count"]
    assert NOTICE["only_bad"]["shows"] is False


def test_TC_6430_LLR_5733_4_eight_rows_then_the_elision(tmp_path):
    """TC-6430 (LLR-5733.4): 10 silent roadblocks at 196 columns → `notice.many`: the
    title, eight lines, `… +2 more` and the footer (1/1)."""
    board = roadblock_board(tmp_path / "many.json", FX["MANY_ROWS"])
    title, message, count = notice_lines([("Desarrollo", "sky", board, "")], 196)
    lines = message.split("\n")
    assert (title, count) == (NOTICE["many"]["title"], 10)
    assert lines == NOTICE["many"]["lines"]
    assert lines[NOTICE["max_rows"]] == NOTICE["many"]["elision"]
    assert message == NOTICE["many"]["message"]


def test_TC_6431_LLR_5733_5_lines_cut_to_the_toast_content_width(tmp_path):
    """TC-6431 (LLR-5733.5, amended at the batch end by R-BE-2): the content width is
    `toast.content_width` (57, 57, 55, 36: the painted toast's, its rack's scrollbar and
    its left border taken); Fixture G's lines are `notice.<w>.lines` and the long example
    `notice.long.<w>.lines`; every line fits its width in display cells and a cut line
    ends `…` (4/4)."""
    from taskboard import views
    lanes = g_lanes(tmp_path / "g")
    long_board = roadblock_board(tmp_path / "long.json", FX["LONG"]["rows"])
    long_name = FX["LONG"]["bad"][0].rsplit(": ", 1)[0]
    long_lanes = [("Desarrollo", "sky", long_board, ""),
                  (long_name, "orange", None, "file unreadable")]
    for w in WIDTHS:
        cw = EX["toast"]["content_width"][str(w)]
        t = EX["toast"]
        assert cw == max(1, min(t["width"], (w - t["rack_bar"]) * t["max_pct"] // 100)
                         - 2 * t["pad_h"] - t["border_left"])
        for got_lanes, want in ((lanes, NOTICE[str(w)]["lines"]),
                                (long_lanes, NOTICE["long"][str(w)]["lines"])):
            _t, message, _n = notice_lines(got_lanes, w)
            lines = message.split("\n")
            assert lines == want, (w, lines)
            for line in lines:
                assert views.vis(line) <= cw, (w, line)
            assert any(line.endswith("…") for line in lines), w


def test_TC_6431_LLR_5733_5_a_wide_glyph_line_is_cut_in_cells(tmp_path):
    """TC-6431 (LLR-5733.5, E5 mutant ruling F-1): every example line above is one cell per
    character, where `len()` and display cells agree. A roadblock text of 40 CJK glyphs (2
    cells each) makes a 70-character line 110 cells wide: at every width it is cut to the
    content width in CELLS, `…` its last cell, never inside a glyph — at 57 one wide glyph
    no longer fits the 55 cells left, so a space fills that cell (4/4). A `len()` cut
    leaves it 2x too wide."""
    from taskboard import views
    wide = "接口" * 20
    full = f"«{wide}» · @maria · 2d · {PORTAL.name}"
    assert len(full) == 70 and views.vis(full) == 110
    lanes = [("Desarrollo", "sky", roadblock_board(tmp_path / "w.json", [full]), "")]
    for w in WIDTHS:
        cw = EX["toast"]["content_width"][str(w)]
        k = (cw - 2) // 2                   # the glyphs after `«` within cw - 1 cells
        want = "«" + wide[:k] + " " * (cw - 2 - 2 * k) + "…"
        _t, message, _n = notice_lines(lanes, w)
        line = message.split("\n")[0]
        assert line == want, (w, line)
        assert views.vis(line) == cw, (w, line)


def test_TC_6450_LLR_5738_3_control_characters_flattened_in_a_notice_line(tmp_path):
    """TC-6450 (LLR-5738.3): a silent roadblock whose text is `control.text` gives one
    notice line holding `«<control.flattened>»`, with no control byte and no second line."""
    rec = project_rec(PORTAL)
    for e in rec["entries"]:
        if e["id"] == "e4":
            e["text"] = FX["CONTROL_TEXT"]
    write_board(tmp_path / "c.json", [rec])
    _t, message, count = notice_lines([("Desarrollo", "sky", load(tmp_path / "c.json"), "")],
                                      196)
    lines = message.split("\n")
    assert count == 1 and len(lines) == 2, lines
    assert lines[0].startswith(f"«{EX['control']['flattened']}» · @maria · 2d")
    assert not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in message.replace("\n", ""))


def test_TC_6450_LLR_5738_3_a_CR_LF_TAB_project_and_board_name_flattened(tmp_path):
    """TC-6450 (LLR-5738.3, E5 mutant ruling F-3): the controls above sit in an entry's
    text, which the entries reader already flattens; the project and board names reach the
    notice only through the notice's own flatten. A silent roadblock in a project named
    `Portal\\tAcme\\r\\nDos` and an unreadable board named `Calidad\\r\\n\\tInterna` give
    exactly three lines — the row ending `· Portal Acme Dos`, `Calidad Interna: file
    unreadable` and the footer — with no control byte left (3/3)."""
    rec = project_rec(PORTAL)
    rec["name"] = "Portal\tAcme\r\nDos"
    for e in rec["entries"]:
        if e["id"] == "e4":
            e["text"] = "API"                   # a short row: the name is never cut off
    write_board(tmp_path / "n.json", [rec])
    lanes = [("Desarrollo", "sky", load(tmp_path / "n.json"), ""),
             ("Calidad\r\n\tInterna", "orange", None, "file unreadable")]
    _t, message, count = notice_lines(lanes, 196)
    lines = message.split("\n")
    assert count == 1 and len(lines) == 3, lines
    assert lines[0].endswith(" · Portal Acme Dos"), lines
    assert lines[1] == "Calidad Interna: file unreadable", lines
    assert not any(ord(ch) < 0x20 or 0x7f <= ord(ch) < 0xa0 for ch in message.replace("\n", ""))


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


def test_TC_6452_LLR_5738_5_hostile_stored_entries_never_raise(tmp_path):
    """TC-6452 (LLR-5738.5): a board of hostile stored entries between Desarrollo and
    Operación raises nothing; the notice still lists the readable boards' two silent
    roadblocks (`notice.196.lines[:2]`) under `notice.title_two`."""
    g = g_lanes(tmp_path / "g")
    write_board(tmp_path / "hostile.json", _hostile_projects())
    lanes = [g[0], ("Hostil", "orange", load(tmp_path / "hostile.json"), ""), g[2]]
    title, message, count = notice_lines(lanes, 196)
    assert (title, count) == (NOTICE["title_two"], 2)
    assert message.split("\n") == NOTICE["196"]["lines"][:2] + [NOTICE["footer"]]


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
# HLR-5731 / AT-5731 — the notice's timing and lifetime (through the pilot)
# =========================================================================== #
async def test_TC_6421_AT_5731_LLR_5731_1_a_single_board_start_shows_it_at_mount(
        tmp_path, frozen):
    """TC-6421 (LLR-5731.1): a single board (Desarrollo: Portal's `e4` is silent) shows
    one warning Toast at mount titled `notice.one.title` with `notice.one.message`,
    markup off, timeout 60; the same board with the silent roadblock removed shows none."""
    from followup_present_fixture import APP
    app = single_app(tmp_path / "one" / "board.json", [project_rec(PORTAL), project_rec(APP)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        got = followup_toasts(app)
        assert len(got) == 1, [(n.title, n.message) for n in app._notifications]
        n = got[0]
        assert (n.title, n.message) == (NOTICE["one"]["title"], NOTICE["one"]["message"])
        assert (n.severity, n.timeout, n.markup) == ("warning", 60, False)
    quiet = [e for e in project_rec(PORTAL)["entries"] if e["id"] not in ("e4", "e4f1", "e4f2")]
    app = single_app(tmp_path / "none" / "board.json",
                     [project_rec(PORTAL, entries=quiet), project_rec(APP)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert followup_toasts(app) == []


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


async def test_TC_6422_AT_5731_LLR_5731_2_never_under_the_home(tmp_path, frozen, monkeypatch):
    """TC-6422 (LLR-5731.2): Fixture G (5 active boards) opens the home; until `enter`
    no follow-up Toast exists and neither `_notify_followups` nor `notice_lanes` ran;
    after `enter` the Toast shows once, titled `notice.title_two` with
    `notice.196.message`; `B` later shows it no more (3/3)."""
    calls = _spy(monkeypatch)
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        assert type(app.screen).__name__ == "BoardsHome"
        assert followup_toasts(app) == []
        assert calls == {"notify": 0, "lanes": 0}
        await press(pilot, "enter")
        assert type(app.screen).__name__ != "BoardsHome"
        got = followup_toasts(app)
        assert [(n.title, n.message) for n in got] == [
            (NOTICE["title_two"], NOTICE["196"]["message"])]
        assert (got[0].severity, got[0].timeout, got[0].markup) == ("warning", 60, False)
        assert calls["notify"] >= 1 and calls["lanes"] == 1
        await press(pilot, "B")
        assert type(app.screen).__name__ == "BoardsHome"
        await press(pilot, "escape")
        assert len(followup_toasts(app)) == 1 and calls["lanes"] == 1


async def test_TC_6423_AT_5731_LLR_5731_3_once_per_application_start(tmp_path, frozen):
    """TC-6423 (LLR-5731.3): leave the home (the notice once), switch to Comercial,
    to Operación and back to Desarrollo through `B` — exactly one follow-up Toast in the
    session (3/3)."""
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert len(followup_toasts(app)) == 1
        for keys, bid in ((("right",), "com"), (("right",), "ops"), (("up",), "dev")):
            await press(pilot, "B")
            assert type(app.screen).__name__ == "BoardsHome"
            await press(pilot, *keys, "enter")
            assert app.board_id == bid, (bid, app.board_id)
            assert len(followup_toasts(app)) == 1, bid


async def test_TC_6455_LLR_5739_3_no_silent_roadblock_no_notice(tmp_path, frozen,
                                                               monkeypatch):
    """TC-6455 (LLR-5739.3): Fixture G with its two silent roadblocks removed — the
    notice IS evaluated after leaving the home (its lanes read once) and shows no
    follow-up Toast (no `0 roadblocks …` either) (1/1)."""
    calls = _spy(monkeypatch)
    app, _built = fixture_g_app(tmp_path, silent=False)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert calls["lanes"] == 1
        assert followup_toasts(app) == []
        assert not any("without follow-up" in str(n.title) for n in app._notifications)


@pytest.mark.parametrize("w", [196, 80])
async def test_AT_5732_the_notice_at_start_equals_the_examples(tmp_path, frozen, w):
    """AT-5732: the app at `w` columns on Fixture G — the Toast's title and message are
    `notice.title_two` and `notice.<w>.message` (the two roadblock lines, the unreadable
    and missing boards, the footer)."""
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=(w, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        got = followup_toasts(app)
        assert [(n.title, n.message) for n in got] == [
            (NOTICE["title_two"], NOTICE[str(w)]["message"])]


@pytest.mark.parametrize("size", [(196, 62), (194, 29), (118, 30), (80, 24)])
async def test_TC_6431_LLR_5733_5_each_cut_line_fits_the_painted_toast(tmp_path, frozen, size):
    """TC-6431 (LLR-5733.5 as amended at the batch end, R-BE-2, F-CAP-2): the app on
    Fixture G at 196×62, 194×29, 118×30 and 80×24 paints the notice in a Toast whose
    content width is `toast.content_width` (measured on the paint: 57, 57, 55, 36); every
    line fits it in display cells, a cut line fills it exactly with `…` last, and the Toast
    paints one row per line under its title — no line wraps (4/4). Why: the owner reads
    the notice at a glance; cut to the unpainted width (58, 38) every cut line wrapped and
    its `…` landed alone on a second row. NC: cut to `min(60, W // 2) - 2` → each cut line
    is 1-2 cells wider than the paint and wraps: RED."""
    from textual.widgets._toast import Toast
    from taskboard import views
    app, _built = fixture_g_app(tmp_path)
    async with app.run_test(size=size, notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        await settle(pilot)
        got = followup_toasts(app)
        assert len(got) == 1, [(n.title, n.message) for n in app._notifications]
        toasts = [t for t in app.screen.query(Toast) if t._notification is got[0]]
        assert len(toasts) == 1, "the notice is not painted"
        cw = toasts[0].content_size.width
        lines = got[0].message.split("\n")
        assert [ln for ln in lines if views.vis(ln) > cw] == [], (size, cw, lines)
        cut = [ln for ln in lines if ln.endswith("…")]
        assert cut and [views.vis(ln) for ln in cut] == [cw] * len(cut), (size, cw, cut)
        assert toasts[0].content_size.height == 1 + len(lines), (size, cw, lines)
        assert cw == EX["toast"]["content_width"][str(size[0])], (size, cw)
        assert lines == NOTICE[str(size[0])]["lines"], (size, lines)


async def test_TC_6464_AT_5732_only_bad_boards_show_no_toast_and_write_nothing(
        tmp_path, frozen, monkeypatch):
    """TC-6464 (LLR-5733.2): Comercial (no silent roadblock) open beside the unreadable
    Calidad and missing Legal → the notice is evaluated (its lanes read once), no
    follow-up Toast, and no file written or created."""
    calls = _spy(monkeypatch)
    lanes = [lane for lane in LANES if lane[0] in ("com", "qa", "legal")]
    app, built = fixture_g_app(tmp_path, lanes=lanes)
    before = snapshot(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        assert calls["lanes"] == 1
        assert followup_toasts(app) == []
    assert snapshot(tmp_path) == before
    assert not built["paths"]["legal"].exists()


async def test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write(tmp_path, frozen):
    """TC-6427 (LLR-5733.1): after the notice on Fixture G every board file and
    `boards.json` keep their bytes and mtime and no Legal file exists; Portal Acme's and
    Soporte Acme's roadblocks are listed (2/2)."""
    app, built = fixture_g_app(tmp_path)
    before = snapshot(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        got = followup_toasts(app)
        assert len(got) == 1 and got[0].message.split("\n")[:2] == NOTICE["196"]["lines"][:2]
    assert snapshot(tmp_path) == before
    assert not built["paths"]["legal"].exists()


async def test_TC_6427_AT_5733_through_the_home_the_notice_read_writes_nothing(
        tmp_path, frozen):
    """TC-6427 / AT-5733 (LLR-5733.1 as amended by R-E5-8): a registry start through the
    boards home, Fixture G plus a 1,000-deep valid-JSON board: the notice's own read
    (after `↵` leaves the home) changes no file — every byte and mtime equal to the
    moment the home was up — and names the deep board `file unreadable`; the only file
    the whole start adds is the shipped home's `peek_board` backup beside that
    already-corrupt board (`notice.readonly.shipped_peek_board`'s `.corrupt` suffix,
    R-E3-4, backlog). Why: LLR-5733.1 claimed the whole start wrote nothing, which only an
    `--open` start meets (E5-G4-2). NC: read the boards for the notice through
    `peek_board` or `Board.load` → a write after `↵`: RED."""
    import json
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
        got = followup_toasts(app)
        assert len(got) == 1 and "Profundo: file unreadable" in got[0].message.split("\n")
        assert snapshot(tmp_path) == at_home
    peek = NOTICE["readonly"]["shipped_peek_board"]
    suffix = peek["new_files"][0][len("deep1000.json"):]
    added = sorted(set(at_home) - set(before))
    assert added == [str(deep.relative_to(tmp_path)) + suffix]
    assert {k: v for k, v in at_home.items() if k in before} == before
    assert not built["paths"]["legal"].exists()


async def test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched(
        tmp_path, frozen):
    """TC-6460 / TC-6465 (LLR-5733.1, LLR-5733.3): an unlisted Desarrollo (`--open`, so no
    home peeks a board) beside Operación, a 1,000-deep valid-JSON board and a board in a
    mode-000 folder: both are named `<name>: file unreadable` (never `file missing`), the
    two silent roadblocks are listed, and no folder gains a file (`.corrupt` included)."""
    import json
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
            got = followup_toasts(app)
            assert len(got) == 1 and got[0].title == NOTICE["title_two"]
            lines = got[0].message.split("\n")
            assert "Profundo: file unreadable" in lines
            if lock:
                assert "Cerrado: file unreadable" in lines
                assert "Cerrado: file missing" not in lines
            assert sorted(lines[:2]) == sorted(NOTICE["196"]["lines"][:2])
    finally:
        if lock:
            os.chmod(locked.parent, 0o700)
    assert sorted(p.name for p in deep.parent.iterdir()) == [deep.name]
    assert not list(tmp_path.rglob("*.corrupt"))


async def test_TC_6452_AT_5733_a_hostile_board_does_not_stop_the_start(tmp_path, frozen):
    """TC-6452 (LLR-5738.5): a hostile board (`7`, `[None, {"text": 12}]`, a 40-deep list,
    a 100,000-character text) in place of Calidad — the start shows `notice.title_two`
    with the readable boards' two roadblock lines and no traceback."""
    hostile = write_board(board_fx_path(tmp_path, "qa"), _hostile_projects())
    lanes = [lane for lane in LANES if lane[0] in ("dev", "com", "ops")]
    app, _built = fixture_g_app(tmp_path, lanes=lanes,
                                extra=[("hostil", "Hostil", "orange", hostile)])
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await settle(pilot)
        await press(pilot, "enter")
        got = followup_toasts(app)
        assert [n.title for n in got] == [NOTICE["title_two"]]
        assert got[0].message.split("\n") == NOTICE["196"]["lines"][:2] + [NOTICE["footer"]]
