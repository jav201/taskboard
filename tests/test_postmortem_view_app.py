"""incR3a — the postmortem view through the pilot (batch 2026-12-18-batch-02 · US-5906).

AT-5970..AT-5983 · HLR-5970..HLR-5983 · LLR-5970.1-.8, LLR-5971.1-.5, LLR-5972.1-.5,
LLR-5973.1-.7, LLR-5974.1-.7, LLR-5975.1-.4, LLR-5976.1-.5, LLR-5977.1-.2, LLR-5978.1-.3,
LLR-5979.1-.2, LLR-5980.1-.3, LLR-5981.1-.5, LLR-5982.1-.9, LLR-5983.1-.5 · TC-7400..TC-7468
(TC-7460 is R3b's) and TC-7490..TC-7492. The layer-0 rows are in
`test_postmortem_view_units.py`.

Why it matters: when a project closes the owner presses `r` and reads, on one screen and one
day axis, its plan against actual, its roadblocks and who held them, its entries per week, the
tasks added after the start, its date slips and its phase lead times. If `r` opened the wrong
project, refused where it should act (or acted where it should refuse), the palette or the `?`
legend forgot it, a row ran one cell wide, a stored name reached a markup parser, a seat key
acted behind the screen, or `H` promised a file `o` could not open, he would close a project on
wrong numbers — or not find the screen at all.

Every frame is the painted screen of a running `TaskboardApp` (`render_strips`) at the owner's
terminal sizes (196×62, 194×29, 80×24, and 60×16 / 40×12 below), on R2's fixture board opened
from its file with its history written by R1's writer; every expected value is read from
`incR3a/examples/examples.json` or computed from R2's real compilation (`taskboard.postmortem`)
through the formats the requirements pin. `taskboard.postmortem_view` is reached lazily
(`pmv`), so on the base tree each node fails on its own. A variant of the compilation the
examples hold (`variants.*`) is produced by a patched engine (`fx.engine(..., transform)`): R2's
real result with the one field the variant names changed, painted by the real route.
"""
from __future__ import annotations

import os
import platform
import unicodedata
from datetime import date, datetime, timedelta

import pytest
from rich.cells import cell_len

import palette_fixture as pal
import plan_fixture
import postmortem_view_fixture as fx
from postmortem_view_fixture import (C, COPY, ONE, SEAT, TITLE, TODAY, Scene, ddd, day, ex,
                                     fill, frame, mon_d, note, notes_since, on_pm, open_pm,
                                     pm_of, pmv, press, rows, select, settle, stack, window,
                                     want_window)
from taskboard import models, views

SIZE3 = list(fx.SIZES)
GANTT_CARD = "a12"          # Acme's card the stage gantt shows (its done cards are hidden)
R1_LINES = fx.r2.R1_LINES
PIDS3 = ("p-acme", "p-initech", "p-app")


def scene(tmp_path, monkeypatch, size="196x62", sub="round", **kw) -> Scene:
    return Scene(tmp_path / sub, monkeypatch, size, **kw)


async def boot_open(s: Scene, pilot, pid="p-acme", view="4", card=None):
    await s.boot(pilot)
    await open_pm(pilot, s.app, pid, view, card=card)


def assert_pinned(app, f: dict):
    """Rows 1–4 of the painted screen: the head, the legend and the two ruler rows."""
    got = rows(app)
    assert got[0] == f["head"], got[0]
    assert got[1] == f["legend"], got[1]
    assert got[2:4] == f["ruler"], got[2:4]


def assert_window(app, f: dict, size: str, offset: int = 0):
    assert window(app, size) == want_window(f["body"], offset, size)


def assert_bottom(app, f: dict, size: str):
    """The last three rows: the ribbon, P0's status row, the key line."""
    from taskboard.ribbon import Ribbon, StatusRow
    W, H = fx.ALL_SIZES[size]
    assert [w.region.y for w in app.screen.query(Ribbon)] == [H - 3]
    assert [w.region.y for w in app.screen.query(StatusRow)] == [H - 2]
    assert rows(app)[H - 1].strip() == f["key_line"].strip()


def assert_widths(app, size: str):
    W, H = fx.ALL_SIZES[size]
    g = fx.grid(app)
    assert len(g) == H and all(len(r) == W for r in g)


async def resize(pilot, size: str):
    await pilot.resize_terminal(*fx.ALL_SIZES[size])
    await settle(pilot, 4)


def make(name: str, coro, *args, doc: str = ""):
    """A named test from a shared body (the case table names each row's test)."""
    async def test(tmp_path, monkeypatch):
        await coro(tmp_path, monkeypatch, *args)
    test.__name__ = test.__qualname__ = name
    test.__doc__ = doc
    globals()[name] = test


# =========================================================================== #
# HLR-5970 — `r` opens the postmortem from the kanban and the gantt (TC-7400..TC-7407)
# =========================================================================== #
async def test_at_5970_r_opens_and_refuses(tmp_path, monkeypatch):
    """AT-5970 (HLR-5970): `r` in the kanban (Acme focused, Initech, Globex) and in the gantt
    (a card of Acme selected) opens each project's postmortem; in the agenda and the chain map
    it refuses with `copy.refuse_view`; with nothing planned `copy.refuse_no_project`; on a
    stageless project `copy.refuse_no_stages`; with the engine raising `copy.refuse_failed`.
    NC resolve by the selected card only: the `F` arm opens nothing: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid, view, card in (("p-acme", "4", None), ("p-acme", "3", GANTT_CARD),
                                ("p-initech", "4", None), ("p-globex", "4", None)):
            await open_pm(pilot, app, pid, view, card=card)
            await press(pilot, "escape")
            assert stack(app) == ["Screen"]
        for key in ("2", "6"):
            await press(pilot, key)
            n = len(fx.notes(app))
            await press(pilot, "r")
            assert notes_since(app, n) == [note(COPY["refuse_view"])]
        await press(pilot, "4")
        await fx.focus(pilot, app, None)
        fx.deselect(app)
        n = len(fx.notes(app))
        await press(pilot, "r")
        assert notes_since(app, n) == [note(COPY["refuse_no_project"])]
        assert stack(app) == ["Screen"]
    s2 = scene(tmp_path, monkeypatch, sub="stageless", bj=fx.stageless_globex(fx.board_json()))
    async with s2.run() as pilot:
        await s2.boot(pilot)
        await fx.focus(pilot, s2.app, "p-globex")
        await press(pilot, "r")
        assert notes_since(s2.app, 0)[-1:] == [note(ex("copy_examples",
                                                       "refuse_no_stages_globex"))]
    s3 = scene(tmp_path, monkeypatch, sub="raise")
    fx.engine(monkeypatch, raises=ValueError("boom"))
    async with s3.run() as pilot:
        await s3.boot(pilot)
        await fx.focus(pilot, s3.app, "p-acme")
        await press(pilot, "r")
        assert notes_since(s3.app, 0)[-1:] == [note(ex("copy_examples", "refuse_failed_value"))]
        assert stack(s3.app) == ["Screen"]


async def _opens(tmp_path, monkeypatch, pid, view, card):
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid, view, card)
        assert stack(s.app) == ["Screen", "PostmortemView"]
        assert notes_since(s.app, 0) == []


make("test_tc_7400_r_opens_the_focused_project", _opens, "p-acme", "4", None,
     doc="""TC-7400 (LLR-5970.1/1): the kanban, `F` until Portal Acme is focused, no card
     selected, `r` → the postmortem for `p-acme` on top. NC resolve by the selected card
     only: nothing opens: RED.""")
make("test_tc_7400_r_opens_the_selected_cards_project_in_the_gantt", _opens, "p-acme", "3",
     GANTT_CARD, doc="""TC-7400 (LLR-5970.1/2): the gantt, a card of Acme selected and no
     focus, `r` → the postmortem for `p-acme`. The stage gantt hides done cards, so the
     requirement's «Maquetar home» (done) cannot hold the gantt's selection; the arm selects
     Acme's card the gantt shows, «Nota sin fecha» (`GANTT_CARD`).""")
make("test_tc_7400_r_opens_an_open_project", _opens, "p-initech", "4", None,
     doc="""TC-7400 (LLR-5970.1/3): the kanban, Sitio Initech (open) focused → `p-initech`.""")
make("test_tc_7400_r_opens_a_cancelled_project", _opens, "p-globex", "4", None,
     doc="""TC-7400 (LLR-5970.1/4): the kanban, Campaña Globex (cancelled) focused →
     `p-globex`.""")


async def _refuses_in_view(tmp_path, monkeypatch, key):
    # R1's lines only: the two out-of-reach records R1's reader accepts (years 0001 and 9999)
    # crash the shipped FLOW view (7) on base (`views._flow_heatmap`, OverflowError), which
    # is not R3a's; the refusal reads no history
    s = scene(tmp_path, monkeypatch, lines=list(R1_LINES))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-acme")
        await press(pilot, key)
        n = len(fx.notes(app))
        before = stack(app)
        await press(pilot, "r")
        await settle(pilot, 3)
        assert notes_since(app, n) == [note(COPY["refuse_view"])]
        assert stack(app) == before


for _k in ("1", "2", "5", "6", "7", "8", "9", "0"):
    make(f"test_tc_7401_r_refuses_in_view_{_k}", _refuses_in_view, _k,
         doc=f"""TC-7401 (LLR-5970.2): view {_k}, Acme focused, `r` → exactly one notice
         `copy.refuse_view`, titled `copy.title`, severity warning, markup off; the screen
         stack unchanged. NC open from the agenda too: the postmortem is pushed: RED.""")


async def test_tc_7402_no_project_nothing_selected(tmp_path, monkeypatch):
    """TC-7402 (LLR-5970.3/1): the kanban, no card selected and no focus, `r` → the notice
    `copy.refuse_no_project` once, no postmortem.
    NC fall back to the first visible project: it opens: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, None)
        fx.deselect(app)
        await press(pilot, "r")
        assert notes_since(app, 0) == [note(COPY["refuse_no_project"])]
        assert stack(app) == ["Screen"]


async def test_tc_7402_no_project_inbox_card(tmp_path, monkeypatch):
    """TC-7402 (LLR-5970.3/2): an Inbox card (no project) selected, no focus, `r` →
    `copy.refuse_no_project` once. NC open the first project: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.with_inbox_card(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await select(pilot, app, "inbox-1")
        await fx.focus(pilot, app, None)
        assert app.selected_task_id == "inbox-1"
        await press(pilot, "r")
        assert notes_since(app, 0) == [note(COPY["refuse_no_project"])]
        assert stack(app) == ["Screen"]


async def test_tc_7403_no_stages_refusal(tmp_path, monkeypatch):
    """TC-7403 (LLR-5970.4/1): the stageless «Portal Globex» focused, `r` → exactly
    `copy_examples.refuse_no_stages_globex`, nothing pushed.
    NC open it with empty sections: the postmortem is pushed: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.stageless_globex(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-globex")
        await press(pilot, "r")
        assert notes_since(app, 0) == [note(ex("copy_examples", "refuse_no_stages_globex"))]
        assert stack(app) == ["Screen"]


async def test_tc_7403_no_stages_refusal_paints_markup_literally(tmp_path, monkeypatch):
    """TC-7403 (LLR-5970.4/2): a stageless project named the hostile name (markup, an HTML
    payload, an ESC byte) → the notice `copy.refuse_no_stages` with the name's plain line,
    markup off, painted literally (`[b]Hostil[/b]` visible), no `MarkupError`.
    NC markup on: `[b]` is parsed away (or raises): RED."""
    proj, _t, _w = fx.hostile_parts()
    s = scene(tmp_path, monkeypatch,
              bj=fx.stageless_globex(fx.board_json(), name=proj.name))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-globex")
        name = views._plain_line(app.board.project_by_id("p-globex").name)
        await press(pilot, "r")
        await settle(pilot, 3)
        assert notes_since(app, 0) == [note(fill(COPY["refuse_no_stages"], name=name))]
        assert ex("hostile", "markup_payloads")[0] in fx.screen_text(app)
        assert stack(app) == ["Screen"]


async def _lens(tmp_path, monkeypatch, which):
    s = scene(tmp_path, monkeypatch, bj=fx.tagged(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await press(pilot, "number_sign")
        assert fx.top(app) == "TagPicker", stack(app)
        picker = app.screen
        at = next(i for i, r in enumerate(picker.rows) if r.tag == fx.TAG)
        while picker.cursor != at:
            await press(pilot, "down" if picker.cursor < at else "up")
        await press(pilot, "enter")
        assert app._lens_on()
        tid = next(t.id for t in app.board.tasks
                   if (t.project_id == "p-acme" if which == "open"
                       else t.title == fx.OTHER_SPEC["cards"][0]))
        await select(pilot, app, tid)
        n = len(fx.notes(app))
        await press(pilot, "r")
        assert notes_since(app, n) == [note(COPY["lens"], title=f"# {fx.TAG}")]
        assert app._lens_on() and stack(app) == ["Screen"], which


make("test_tc_7404_lens_refusal_open_board_row", _lens, "open",
     doc="""TC-7404 (LLR-5970.5/1): the `# web` lens, a row of the open board selected, `r` →
     `copy.lens` titled `# web`, the lens kept, no postmortem.
     NC skip the lens check: the postmortem opens on the lens copy: RED.""")
make("test_tc_7404_lens_refusal_other_board_row", _lens, "other",
     doc="""TC-7404 (LLR-5970.5/2): the `# web` lens, another board's row selected, `r` →
     `copy.lens` titled `# web`, the lens kept.""")


async def test_tc_7405_one_read_one_compile_per_opening(tmp_path, monkeypatch):
    """TC-7405 (LLR-5970.6/1): one opening reads the open board's history once
    (`history.read(<board path>, every_kind=True)`) and compiles once, with those records,
    `models.board_calendar(<board>)` and today; a second opening (after `esc`) once more each.
    NC read the history at the mount and again in the compile: 2 reads: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    calls = fx.engine(monkeypatch)
    reads = fx.reads(monkeypatch)
    async with s.run() as pilot:
        await s.boot(pilot)
        n_r, n_c = len(fx.every_kind_reads(reads)), len(calls)
        await open_pm(pilot, app, "p-acme")
        got_r = fx.every_kind_reads(reads)[n_r:]
        assert len(got_r) == 1 and len(calls) - n_c == 1
        (args, kw, (recs, skipped)) = got_r[0]
        path = args[0] if args else next(iter(kw.values()))
        assert str(path) == str(app.board.path)
        got, _pm = calls[-1]
        assert got["records"] == recs and got["project_id"] == "p-acme"
        assert got["today"] == TODAY and got["board"] is app.board
        assert got["cal"].holidays == models.board_calendar(app.board).holidays
        await press(pilot, "escape")
        await open_pm(pilot, app, "p-acme")
        # Re-baselined (batch 2026-12-23-batch-01 inc12C, B9-8 / LLR-6224.1 amending
        # LLR-5970.6): unchanged history.jsonl reuses _HISTORY_CACHE (1 disk read) while
        # compile_postmortem still runs fresh (2 compiles); appending invalidates to 2 reads.
        assert len(fx.every_kind_reads(reads)) - n_r == 1 and len(calls) - n_c == 2
        await press(pilot, "escape")
        from taskboard import history as _hist
        with _hist.history_path(app.board.path).open("a", encoding="utf-8") as _fh:
            _fh.write('{"kind":"status","project":"p-acme","from":"on_track","to":"on_track","at":"2026-12-18T11:00:00"}\n')
        await open_pm(pilot, app, "p-acme")
        assert len(fx.every_kind_reads(reads)) - n_r == 2 and len(calls) - n_c == 3


async def test_tc_7405_unreadable_history_passes_an_empty_list(tmp_path, monkeypatch):
    """TC-7405 (LLR-5970.6/2): the history file unreadable (R1's reader → `([], 1)`) → the
    compile receives `[]` (a list, never `None`, R-E3-B9-13) and the foot reads
    `variants.foot.unreadable`. NC pass `None` when the reader returns no record: RED."""
    s = scene(tmp_path, monkeypatch, unreadable=True)
    app = s.app
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        records = calls[-1][0]["records"]
        assert records == [] and isinstance(records, list)
        body = await fx.painted_body(pilot, app, s.size)
        assert body[-1].rstrip() == ex("variants", "foot", "unreadable")


async def test_tc_7405_no_file_written_while_open(tmp_path, monkeypatch):
    """TC-7405 (LLR-5970.6/3): from `r` to `esc`, through `tab`, `j`, `pgdn` and a resize, no
    file under the boards' folder or the home folder is written (write spy 0).
    NC save the board on opening: a write: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    spy = pf_spy(monkeypatch, s)
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-acme")
        await select(pilot, app, None)
        spy.clear()
        await press(pilot, "r")
        assert on_pm(app)
        await press(pilot, "tab", "j", "pagedown")
        await resize(pilot, "80x24")
        await press(pilot, "escape")
        assert spy.of("write") == [], spy.of("write")


def pf_spy(monkeypatch, s):
    import plan_view_fixture as pf
    from pathlib import Path
    return pf.FileSpy(monkeypatch, [s.built.root, Path.home()])


async def test_tc_7406_a_raising_compilation_opens_nothing(tmp_path, monkeypatch):
    """TC-7406 (LLR-5970.7/1): `compile_postmortem` raising `ValueError` → exactly
    `copy_examples.refuse_failed_value`, titled `copy.title`, severity warning; the stack
    unchanged; no exception reaches the app. NC let it escape: the app dies: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    fx.engine(monkeypatch, raises=ValueError("broken"))
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-acme")
        await press(pilot, "r")
        await settle(pilot, 3)
        assert notes_since(app, 0) == [note(ex("copy_examples", "refuse_failed_value"))]
        assert stack(app) == ["Screen"] and app.is_running


async def test_tc_7406_no_compilation_opens_nothing(tmp_path, monkeypatch):
    """TC-7406 (LLR-5970.7/2): R2's `None` (no compilation) → exactly
    `copy_examples.refuse_failed_none`, nothing pushed. NC push it: `None` is painted: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    fx.engine(monkeypatch, returns_none=True)
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-acme")
        await press(pilot, "r")
        await settle(pilot, 3)
        assert notes_since(app, 0) == [note(ex("copy_examples", "refuse_failed_none"))]
        assert stack(app) == ["Screen"]


async def test_tc_7407_opens_whatever_the_status(tmp_path, monkeypatch):
    """TC-7407 (LLR-5970.8/1): Acme (completed), Globex (cancelled), Initech (open), and
    Acme archived with `v` on → each opens. NC refuse an open project: Initech refuses: RED."""
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid in ("p-acme", "p-globex", "p-initech"):
            await open_pm(pilot, s.app, pid)
            await press(pilot, "escape")
    s2 = scene(tmp_path, monkeypatch, sub="archived", bj=fx.archived_acme(fx.board_json()))
    async with s2.run() as pilot:
        await s2.boot(pilot)
        await press(pilot, "v")
        assert s2.app.show_archived
        await open_pm(pilot, s2.app, "p-acme")


# =========================================================================== #
# HLR-5971 — `r` on `P`'s list (TC-7408..TC-7412)
# =========================================================================== #
async def open_list(pilot, app, pid: str | None = "p-acme"):
    """`P` from the agenda (2), the list's row of `pid` highlighted."""
    await press(pilot, "2")
    await press(pilot, "P")
    await settle(pilot, 3)
    assert fx.top(app) == "ProjectPicker", stack(app)
    ol = app.screen.query_one("#proj-list")
    if pid is not None:
        ol.highlighted = [p.id for p in app.board.projects].index(pid)
        await settle(pilot)
    return ol


def picker_lines(app) -> list[str]:
    ol = app.screen.query_one("#proj-list")
    return [fx.plain(ol.get_option_at_index(i).prompt) for i in range(ol.option_count)]


async def test_at_5971_the_p_list_opens_the_postmortem(tmp_path, monkeypatch):
    """AT-5971 (HLR-5971): `P` titles its list in two rows naming `r postmortem`, marks each
    completed project with a stage `✓ r`; `r` on Acme pushes its postmortem over the list,
    `esc` brings the list back; `r` on a stageless project refuses and keeps the list.
    NC no `r` on the list: `r` does nothing: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        text = fx.screen_text(app)
        t1, t2 = ex("picker", "title")
        # Amended by inc11B (LLR-6112.1): row 2 adds `D info` right after `r postmortem`.
        t2_inc11b = t2.replace("r postmortem · esc close", "r postmortem · D info · esc close")
        assert t1 in text and t2_inc11b in text
        assert picker_lines(app) == [ex("picker", "lines", p.id) for p in app.board.projects]
        await press(pilot, "r")
        assert stack(app) == ["Screen", "ProjectPicker", "PostmortemView"]
        assert pm_of(app) == "p-acme"
        await press(pilot, "escape")
        assert fx.top(app) == "ProjectPicker"
    s2 = scene(tmp_path, monkeypatch, sub="stageless", bj=fx.stageless_globex(fx.board_json()))
    async with s2.run() as pilot:
        await s2.boot(pilot)
        await open_list(pilot, s2.app, "p-globex")
        await press(pilot, "r")
        assert notes_since(s2.app, 0) == [note(ex("copy_examples",
                                                  "refuse_no_stages_list_globex"))]
        assert fx.top(s2.app) == "ProjectPicker"


async def test_tc_7408_r_on_the_list_pushes_over_it(tmp_path, monkeypatch):
    """TC-7408 (LLR-5971.1/1): `P` from the agenda, Portal Acme highlighted, `r` → the stack
    is main, list, postmortem for `p-acme`. NC no `r` binding on the list: nothing: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        await press(pilot, "r")
        assert stack(app) == ["Screen", "ProjectPicker", "PostmortemView"]
        assert pm_of(app) == "p-acme"


async def test_tc_7408_esc_returns_to_the_list(tmp_path, monkeypatch):
    """TC-7408 (LLR-5971.1/2): `esc` on that postmortem → the list on top, row 0 (Acme) still
    highlighted. NC dismiss the list before pushing: `esc` lands on the board: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        await press(pilot, "r")
        assert on_pm(app)
        await press(pilot, "escape")
        assert stack(app) == ["Screen", "ProjectPicker"]
        assert app.screen.query_one("#proj-list").highlighted == 0


async def test_tc_7409_stageless_row_refuses_and_keeps_the_list(tmp_path, monkeypatch):
    """TC-7409 (LLR-5971.2/1): a stageless «Portal Globex» highlighted, `r` → exactly
    `copy_examples.refuse_no_stages_list_globex` once, the list on top.
    NC close the list with the refusal: the list is gone: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.stageless_globex(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app, "p-globex")
        await press(pilot, "r")
        assert notes_since(app, 0) == [note(ex("copy_examples",
                                               "refuse_no_stages_list_globex"))]
        assert stack(app) == ["Screen", "ProjectPicker"]


async def test_tc_7410_empty_list_r_does_nothing(tmp_path, monkeypatch):
    """TC-7410 (LLR-5971.3/1): a board with no project (the `No projects yet — …` row), `r` →
    the stack unchanged, no notice, no error. NC read the disabled row's id: an error: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.no_projects(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app, None)
        keys = [b[0] if isinstance(b, tuple) else b.key for b in type(app.screen).BINDINGS]
        assert "r" in keys, "the list binds no `r` (LLR-5971.1)"
        await press(pilot, "r")
        await settle(pilot, 3)
        assert stack(app) == ["Screen", "ProjectPicker"]
        assert notes_since(app, 0) == [] and app.is_running


async def _list_title(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        painted = fx.screen_text(app).split("\n")
        t1, t2 = ex("picker", "title")
        assert [cell_len(t1), cell_len(t2)] == ex("picker", "title_widths")
        # Amended by inc11B (LLR-6112.1): row 2 adds `D info` right after `r postmortem`.
        t2_inc11b = t2.replace("r postmortem · esc close", "r postmortem · D info · esc close")
        r1 = next(i for i, r in enumerate(painted) if t1 in r)
        assert t2_inc11b in painted[r1 + 1], painted[r1:r1 + 2]
        assert "esc close" in painted[r1 + 1]


make("test_tc_7411_two_title_rows_196x62", _list_title, "196x62",
     doc="""TC-7411 (LLR-5971.4/1): at 196×62 the list's box shows `picker.title[0]` and,
     on the next row, `picker.title[1]` whole (42 and 42 cells), `esc close` visible.
     NC the shipped one-row title with `r postmortem` added: `esc close` is cut: RED.""")
make("test_tc_7411_two_title_rows_80x24", _list_title, "80x24",
     doc="""TC-7411 (LLR-5971.4/2): the same at 80×24.""")


async def _list_line(tmp_path, monkeypatch, pid):
    pmv("PostmortemView")       # the chip promises `r`; a line without it is unchanged on base
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app, None)
        i = [p.id for p in app.board.projects].index(pid)
        want = ex("picker", "lines", pid)
        assert picker_lines(app)[i] == want
        assert want in fx.screen_text(app)


for _pid in ("p-acme", "p-app", "p-globex", "p-initech", "p-hostil"):
    make(f"test_tc_7412_line_{_pid.replace('-', '_')}", _list_line, _pid,
         doc=f"""TC-7412 (LLR-5971.5): `{_pid}`'s line in `P`'s list equals
         `picker.lines.{_pid}` (a completed project with a stage ends `  ·  ✓ r`).
         NC mark every completed project, or none: RED.""")


async def test_tc_7412_stageless_completed_has_no_chip(tmp_path, monkeypatch):
    """TC-7412 (LLR-5971.5/6): a completed project with no stage → its line equals
    `picker.stageless_completed_line`, no `✓ r` (`r` refuses it).
    NC mark every completed project: the stageless line ends `✓ r`: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.stageless_globex(fx.board_json()))
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app, None)
        i = [p.id for p in app.board.projects].index("p-globex")
        assert picker_lines(app)[i] == ex("picker", "stageless_completed_line")
        assert picker_lines(app)[0] == ex("picker", "lines", "p-acme")


# =========================================================================== #
# HLR-5972 — the seat row in the palette, the `?` legend, the entry strip (TC-7413..TC-7417)
# =========================================================================== #
DISPLAY = SEAT["palette_display"]


def palette_option(app, display: str):
    from textual.command import CommandList
    lst = app.screen.query_one(CommandList)
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        if opt.id == pal.NO_MATCHES:
            continue
        if fx.plain(opt.prompt).partition("\n")[0] == display:
            return opt
    return None


async def open_palette(pilot):
    await press(pilot, "ctrl+p")
    assert pal.is_palette(pilot.app.screen), stack(pilot.app)
    await pal.settled(pilot)


async def choose(pilot, display: str, query: str):
    """`ctrl+p`, `query` in the field, the row `display` chosen with `↓` and `↵`."""
    app = pilot.app
    if not pal.is_palette(app.screen):
        await open_palette(pilot)
    await pal.put_query(pilot, query)
    got = pal.heads(app)
    assert display in got, (display, query, got[:10])
    for _ in range(got.index(display)):
        await pilot.press("down")
    await settle(pilot)
    await pilot.press("enter")
    await settle(pilot, 6)
    assert not pal.is_palette(app.screen), stack(app)


def seat_display(action: str) -> str:
    k = seat_key(action)
    return f"{k.show}  {k.label}"


def seat_key(action: str):
    from taskboard.keymap import KEYMAP
    hits = [k for k in KEYMAP if k.action == action]
    assert len(hits) == 1, f"no seat row runs `{action}`"
    return hits[0]


async def test_at_5972_palette_legend_readme(tmp_path, monkeypatch):
    """AT-5972 (HLR-5972): in the kanban the palette finds `r  Postmortem` by `post`, `cierre`
    and `metricas` and runs it (Acme's postmortem); in the agenda it refuses with
    `seat.palette_refuse_view`; over `P`'s list it runs the list's `r`; `?` in the kanban and
    the gantt lists `r Postmortem` after `p Plan`, in the agenda not; the README has its row.
    NC `views=None`: the agenda's Global line lists it: RED."""
    from taskboard.app import PALETTE_TITLE
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        for q in ("post", "retro", "metrics"):
            await open_palette(pilot)
            await pal.put_query(pilot, q)
            assert DISPLAY in pal.heads(app), q
            await press(pilot, "escape")
        await fx.focus(pilot, app, "p-acme")
        await choose(pilot, DISPLAY, "post")
        assert on_pm(app) and pm_of(app) == "p-acme"
        await press(pilot, "escape")
        for view, has in (("4", True), ("3", True), ("2", False)):
            await press(pilot, view)
            await press(pilot, "question_mark")
            await settle(pilot, 3)
            glob = pal.global_entries(pal.label_text(app, "#help-global"))
            assert ("r Postmortem" in glob) is has, view
            if has:
                assert glob.index("r Postmortem") == glob.index("p Plan") + 1
            await press(pilot, "escape")
        n = len(fx.notes(app))
        await choose(pilot, DISPLAY, "post")
        assert notes_since(app, n) == [note(SEAT["palette_refuse_view"], PALETTE_TITLE)]
        await open_list(pilot, app)
        await choose(pilot, DISPLAY, "post")
        assert stack(app) == ["Screen", "ProjectPicker", "PostmortemView"]
    lines = fx.README.read_text(encoding="utf-8").splitlines()
    assert lines.count(SEAT["readme_row"]) == 1


async def test_tc_7413_the_entry_strip_types_r(tmp_path, monkeypatch):
    """TC-7413 (LLR-5972.1/4): the kanban, an Acme card selected, `E` opens the entry strip;
    `r` is typed into its field and opens nothing. NC `priority=True`: the strip's `r` opens
    the postmortem: RED."""
    from entries_fixture import the_strip
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await select(pilot, app, "a01")
        await press(pilot, "E")
        _st, inp, _e, _h = the_strip(app)
        before = inp.value
        await press(pilot, "r")
        _st, inp, _e, _h = the_strip(app)
        assert inp.value == before + "r"
        assert not fx.pm_screens(app)
        from taskboard.keymap import KEYMAP
        assert any(k.action == SEAT["row"]["action"] and k.keys == "r" for k in KEYMAP)


_PM_TIERS_10A = {"r": 3, "post": 2, "retro": 2, "metrics": 2, "MÉTRICS": 2,
                 "cierre": 0, "lecciones": 0, "retrospectiva": 0, "plan": 0}


async def _tier(tmp_path, monkeypatch, query):
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_palette(pilot)
        assert DISPLAY in pal.heads(app), "the palette does not list the row"
        await pal.put_query(pilot, query)
        tier = _PM_TIERS_10A[query]
        opt = palette_option(app, DISPLAY)
        if tier:
            assert opt is not None, (query, pal.heads(app)[:10])
            assert opt.hit.score == tier
        else:
            assert opt is None, query


for _q, _n in (("r", "r"), ("post", "post"), ("retro", "retro"), ("metrics", "metrics"),
               ("MÉTRICS", "métrics"), ("cierre", "cierre"), ("lecciones", "lecciones"),
               ("retrospectiva", "retrospectiva")):
    make(f"test_tc_7414_palette_finds_{_n}", _tier, _q,
         doc=f"""TC-7414 (LLR-5972.2, amended by LLR-6001.1/.2 inc10A): query `{_q}` →
         tier `_PM_TIERS_10A['{_q}']` (English key/name/words match, retired Spanish words do
         not; accents and case ignored).""")
make("test_tc_7414_plan_does_not_find_postmortem", _tier, "plan",
     doc="""TC-7414 (LLR-5972.2/9): query `plan` → `r  Postmortem` is not a hit
     (`seat.palette_tiers['plan']` 0). NC `plan` among its words: a hit: RED.""")


async def test_tc_7414_row_text_and_position(tmp_path, monkeypatch):
    """TC-7414 (LLR-5972.2/10): the palette over the kanban with no text lists
    `seat.palette_display` at `seat.palette_kanban_position` of its rows.
    NC the row after the views' rows of other views: another position: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_palette(pilot)
        heads = pal.heads(app)
        assert DISPLAY in heads
        assert heads.index(DISPLAY) == SEAT["palette_kanban_position"]


async def test_tc_7414_help_names_the_p_list(tmp_path, monkeypatch):
    """TC-7414 (LLR-5972.2/11): the row's help line equals `seat.palette_help` («works in
    Gantt, Kanban or the P list»). NC drop `also` from the join: `works in Gantt or Kanban`:
    RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_palette(pilot)
        helps = dict(pal.listed(app))
        assert helps.get(DISPLAY) == SEAT["palette_help"]


async def test_tc_7415_palette_row_opens(tmp_path, monkeypatch):
    """TC-7415 (LLR-5972.3/1): the kanban, Acme focused, `ctrl+p`, `post`, `↵` → the
    postmortem for `p-acme`. NC the row runs nothing: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await select(pilot, app, None)
        await fx.focus(pilot, app, "p-acme")
        await choose(pilot, DISPLAY, "post")
        assert stack(app) == ["Screen", "PostmortemView"] and pm_of(app) == "p-acme"


async def test_tc_7415_palette_row_refuses_like_the_key(tmp_path, monkeypatch):
    """TC-7415 (LLR-5972.3/2): the kanban, the stageless «Portal Globex» focused, the palette's
    row → `copy.refuse_no_stages` for it (as `r` there). NC refuse with another text: RED."""
    s = scene(tmp_path, monkeypatch, bj=fx.stageless_globex(fx.board_json()))
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await fx.focus(pilot, app, "p-globex")
        n = len(fx.notes(app))
        await choose(pilot, DISPLAY, "post")
        assert notes_since(app, n) == [note(ex("copy_examples", "refuse_no_stages_globex"))]
        assert stack(app) == ["Screen"]


async def test_tc_7415_palette_row_runs_the_lists_r(tmp_path, monkeypatch):
    """TC-7415 (LLR-5972.3/3): `P` with Acme highlighted, `ctrl+p`, `post`, `↵` → the
    postmortem for `p-acme` over the list. NC R0a's gate unchanged: the row refuses with
    `seat.palette_refuse_screen`: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        n = len(fx.notes(app))
        await choose(pilot, DISPLAY, "post")
        assert stack(app) == ["Screen", "ProjectPicker", "PostmortemView"]
        assert pm_of(app) == "p-acme"
        assert notes_since(app, n) == []


async def _palette_refuses(tmp_path, monkeypatch, view):
    from taskboard.app import PALETTE_TITLE
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await press(pilot, view)
        n = len(fx.notes(app))
        await choose(pilot, DISPLAY, "post")
        assert notes_since(app, n) == [note(SEAT["palette_refuse_view"], PALETTE_TITLE)]
        assert stack(app) == ["Screen"]


make("test_tc_7416_palette_refuses_in_the_agenda", _palette_refuses, "2",
     doc="""TC-7416 (LLR-5972.4/1): the agenda, the palette's `r  Postmortem` → exactly
     `seat.palette_refuse_view` («Postmortem works in Gantt, Kanban or the P list — press 3
     or 4 first.»), titled `Palette`. NC run it everywhere: `copy.refuse_view`: RED.""")
make("test_tc_7416_palette_refuses_in_the_chain_map", _palette_refuses, "6",
     doc="""TC-7416 (LLR-5972.4/2): the same in the chain map (6).""")


async def _help_global(tmp_path, monkeypatch, view_key, view, size, width):
    """`?` in `view`: the Global line holds the examples' entries (`r Postmortem` right after
    `p Plan` where it acts), laid out as `seat.global_lines.<view>.<width>.after` when the box
    gives that content width, else by the shipped `modals.global_lines` at the width it gives
    (R0a's TC-7024 rule: at 196×62 the box shows no scrollbar, so its content is 104, not the
    examples' 103); its row count is `after_rows`, as many as without the row (LLR-1603.2)."""
    from taskboard.keymap import KEYMAP
    from taskboard.modals import global_lines
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await press(pilot, view_key)
        await press(pilot, "question_mark")
        await settle(pilot, 3)
        assert fx.top(app) == "HelpModal", stack(app)
        box = app.screen.query_one("#help-modal-box").scrollable_content_region.width
        want = SEAT["global_lines"][view][str(width)]
        entries = pal.global_entries("\n".join(want["after"]))
        # Amended by inc11B (LLR-6110.1): `D Project info` sits right after `r Postmortem`
        # on Kanban and Gantt (omitted on other views).
        if want["has_r"]:
            entries.insert(entries.index("r Postmortem") + 1, "D Project info")
        lines = global_lines(entries, box)
        got = [r.rstrip() for r in pal.label_text(app, "#help-global").split("\n")]
        assert pal.global_entries("\n".join(got)) == entries
        assert got == [r.rstrip() for r in lines], (view, box)
        assert len(got) == len(lines)
        without = global_lines([e for e in entries if e != "r Postmortem"], box)
        assert len(without) <= len(got), (view, box)
        assert ("r Postmortem" in entries) is want["has_r"]
        if want["has_r"]:
            assert entries.index("r Postmortem") == entries.index("p Plan") + 1
        seat_rows = [k for k in KEYMAP if k.action == SEAT["row"]["action"]]
        assert len(seat_rows) == 1, "no `r Postmortem` seat row"
        assert (view in seat_rows[0].views) is want["has_r"]


for _vk, _view in (("4", "kanban"), ("3", "gantt")):
    for _size, _w in (("196x62", 103), ("80x24", 69)):
        make(f"test_tc_7417_help_global_{_view}_{_size}", _help_global, _vk, _view, _size, _w,
             doc=f"""TC-7417 (LLR-5972.5): `?` in the {_view} at {_size} → the Global line
             holds `seat.global_lines.{_view}.{_w}.after`'s entries (`r Postmortem` right
             after `p Plan`), laid out for the box's content width, `after_rows` rows =
             `before_rows`.
             NC no legend row: `r Postmortem` missing: RED.""")
for _vk, _view, _n in (("2", "agenda", "agenda"), ("1", "swimlanes", "lanes"),
                       ("5", "focus", "focus")):
    make(f"test_tc_7417_no_r_in_the_{_n}_help", _help_global, _vk, _view, "196x62", 103,
         doc=f"""TC-7417 (LLR-5972.5): `?` in the {_view} → its Global line
         `seat.global_lines.{_view}.103.after`, with no `r Postmortem` (`r` only refuses
         there). NC `views=None`: the line lists it: RED.""")


# =========================================================================== #
# HLR-5973 — the frame (TC-7419..TC-7425)
# =========================================================================== #
async def test_at_5973_the_frame_at_three_sizes(tmp_path, monkeypatch):
    """AT-5973 (HLR-5973): Acme at 196×62, 194×29, 80×24 and 60×16 — every painted row
    against `frames.p-acme.<size>` (the head, the legend, the ruler, every body row scrolled
    into view, the key line), every row `W` cells; the two-year variant at 80×24 ends on its
    last day. NC one tier for every width: the 80×24 rows overflow: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        for size in (*SIZE3, "60x16"):
            await resize(pilot, size)
            f = frame("p-acme", size)
            assert_widths(app, size)
            assert_pinned(app, f)
            assert await fx.painted_body(pilot, app, size) == f["body"]
            assert rows(app)[-1].strip() == f["key_line"].strip()
    s2 = scene(tmp_path, monkeypatch, "80x24", sub="long")
    fx.engine(monkeypatch, fx.v_long)
    async with s2.run() as pilot:
        await boot_open(s2, pilot)
        v = ex("variants", "long_80x24")
        assert rows(s2.app)[2:4] == v["ruler"]
        assert window(s2.app, "80x24")[0] == v["project_row"]


async def _frame_rows(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        assert fx.body_n(size) == f["body_rows"]
        assert_widths(app, size)
        assert_pinned(app, f)
        assert_window(app, f, size)
        assert_bottom(app, f, size)


for _size in SIZE3:
    make(f"test_tc_7419_frame_rows_{_size}", _frame_rows, _size,
         doc=f"""TC-7419 (LLR-5973.1): Acme at {_size} → rows 1–4 equal
         `frames.p-acme.{_size}` head, legend, ruler; the body shows `body_rows` rows from
         `body[0]`; the last three rows are the ribbon, the status row and the key line;
         every row `W` cells. NC drop the day row: the body starts on row 4: RED.""")


async def _columns(tmp_path, monkeypatch, pid, size):
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, size)
        cols = f["cols"]
        bw = fx.bw_of(size)
        assert cols["label"] + cols["chip"] + cols["field"] + cols["end"] + cols["right"] \
            + cols["gutters"] == bw or cols["right"] == 0
        g = fx.grid(app)[fx.PINNED:fx.PINNED + fx.body_n(size)]
        x0 = fx.field_x0(cols)
        n_rows = 1 + ex("refusals", pid, "stages")
        for i in range(n_rows):
            row = g[i]
            want = f["body"][i]
            assert fx.text_of(row, 0, bw) == want, i
            gaps = [cols["label"], cols["label"] + 1 + cols["chip"], x0 + cols["field"]]
            if cols["end"] and cols["right"]:
                gaps.append(x0 + cols["field"] + (1 + cols["end"] if cols["end"] else 0))
            assert all(fx.text_of(row, x, x + 1) == " " for x in gaps), (i, gaps)
            assert fx.text_of(row, x0, x0 + cols["field"]) == want[x0:x0 + cols["field"]]
        month = rows(app)[2]
        assert set(month[x0:x0 + cols["field"]]) - {" "}, "the ruler's field is empty"


for _pid in ("p-acme", "p-initech"):
    for _size in SIZE3:
        make(f"test_tc_7420_columns_{_pid.replace('-', '_')}_{_size}", _columns, _pid, _size,
             doc=f"""TC-7420 (LLR-5973.2): `{_pid}` at {_size} → the columns
             `frames.{_pid}.{_size}.cols` measured on the painted project and stage rows (the
             gutters blank, the field at label + chip + 2, its cells the examples').
             NC one tier for every width: at 80×24 the rows overflow: RED.""")


async def test_tc_7420_a_two_year_span_ends_on_its_last_day(tmp_path, monkeypatch):
    """TC-7420 (LLR-5973.2/7): Acme with a two-year span at 80×24 → the axis is cut
    (`variants.long_80x24.axis`: k 7, w 54, start 2025-12-08), the ruler `◂`-marked equals
    `variants.long_80x24.ruler`, the project row `.project_row`, and the end day's `▼` sits
    inside the field. NC start the span at `lo`: the `▼` falls off the field: RED."""
    s = scene(tmp_path, monkeypatch, "80x24")
    fx.engine(monkeypatch, fx.v_long)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        v = ex("variants", "long_80x24")
        got = rows(app)
        assert got[2:4] == v["ruler"]
        assert window(app, "80x24")[0] == v["project_row"]
        a = v["axis"]
        assert a["cut"] is True
        cols = frame("p-acme", "80x24")["cols"]
        x0 = fx.field_x0(cols)
        assert x0 <= got[2].index("▼") < x0 + a["w"]
        assert got[2][x0] == COPY["cut_mark"]


async def test_tc_7421_axis_holds_the_moved_stage_end(tmp_path, monkeypatch):
    """TC-7421 (LLR-5973.3/10): Initech at 194×29 → the ruler `frames.p-initech.194x29.ruler`,
    whose axis ends two days after Diseño's end moved to Dec 23 (R2's stage-end slip value):
    `frames.p-initech.194x29.axis.hi` `2026-12-25`. NC leave slip values out of the span: the
    axis ends Dec 20: RED."""
    s = scene(tmp_path, monkeypatch, "194x29")
    app = s.app
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        pm = calls[-1][1]
        moved = max(v for r in pm.slips.rows if r.scope == "stage" for v in r.values)
        assert day(frame("p-initech", "194x29")["axis"]["hi"]) == moved + 2 * ONE
        assert rows(app)[2:4] == frame("p-initech", "194x29")["ruler"]


async def test_tc_7421_a_far_slip_value_leaves_the_span(tmp_path, monkeypatch):
    """TC-7421 (LLR-5973.3/11): Acme with a stage end typed `2062-11-13` → the axis is Acme's
    own (`variants.slip_far_196x62.axis` = `frames.p-acme.196x62.axis`), the ruler unchanged,
    the far value clipped (`.clipped`). NC take every slip value: the axis runs to 2062: RED."""
    s = scene(tmp_path, monkeypatch)
    calls = fx.engine(monkeypatch, fx.v_slip_far)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        assert ex("variants", "slip_far_196x62", "axis") == frame("p-acme", "196x62")["axis"]
        assert rows(app)[2:4] == frame("p-acme", "196x62")["ruler"]
        lo, hi, clipped = pmv("axis_span")(calls[-1][1])
        assert [d.isoformat() for d in clipped] == ex("variants", "slip_far_196x62", "clipped")


async def _ruler(tmp_path, monkeypatch, pid, size):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, size)
        assert rows(s.app)[2:4] == f["ruler"]
        if pid == "p-initech":
            assert "▼" not in rows(s.app)[2]


for _pid in ("p-acme", "p-initech"):
    for _size in SIZE3:
        make(f"test_tc_7422_ruler_{_pid.replace('-', '_')}_{_size}", _ruler, _pid, _size,
             doc=f"""TC-7422 (LLR-5973.4): `{_pid}` at {_size} → the month and day rows equal
             `frames.{_pid}.{_size}.ruler` (`▽` at the planned end, `▼` at the end day of a
             closed project only, `today <Ddd Mon D>` at the left).
             NC `▼` on an open project: Initech's month row holds `▼`: RED.""")


async def test_tc_7422_ruler_no_end_mark_for_basis_today(tmp_path, monkeypatch):
    """TC-7422 (LLR-5973.4/7): Campaña Globex with the end basis `today` → the ruler
    `variants.basis_today_196x62.ruler`, no `▼`. NC `▼` for every closed project: RED."""
    s = scene(tmp_path, monkeypatch)
    fx.engine(monkeypatch, fx.v_basis_today)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-globex")
        assert rows(s.app)[2:4] == ex("variants", "basis_today_196x62", "ruler")
        assert "▼" not in rows(s.app)[2]


async def test_tc_7422_ruler_marks_the_cut_start(tmp_path, monkeypatch):
    """TC-7422 (LLR-5973.4/8): the two-year variant at 80×24 → `◂` (mut) on the month row's
    first field cell (`variants.long_80x24.ruler`). NC no mark: the cut is hidden: RED."""
    s = scene(tmp_path, monkeypatch, "80x24")
    fx.engine(monkeypatch, fx.v_long)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        assert rows(app)[2:4] == ex("variants", "long_80x24", "ruler")
        x0 = fx.field_x0(frame("p-acme", "80x24")["cols"])
        cell = fx.grid(app)[2][x0]
        assert cell[0] == COPY["cut_mark"]
        assert fx.cell_style(cell) == fx.tone_style(ex("tones", "axis_cut"))


async def _key_line(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        assert rows(s.app)[-1].strip() == f["key_line"].strip()


for _size in SIZE3:
    make(f"test_tc_7423_key_line_{_size}", _key_line, _size,
         doc=f"""TC-7423 (LLR-5973.5): Acme at {_size} → the key line equals
         `frames.p-acme.{_size}.key_line` (`keymap.key_line` over the pairs of
         `constants.pm_keys`). NC the E1 words: `H` and `o` lose their words at 80×24: RED.""")


async def test_tc_7423_h_and_o_keep_their_words_at_80x24(tmp_path, monkeypatch):
    """TC-7423 (LLR-5973.5/4): at 80×24 every word of `key_line_80_keeps` that is true is on
    the key line (`Close`, `Section`, `Scroll`, `Report`, `Open`); `?` keeps its key.
    NC the E1 words (`Report with this section`, `Open it (10 s)`): dropped: RED."""
    s = scene(tmp_path, monkeypatch, "80x24")
    async with s.run() as pilot:
        await boot_open(s, pilot)
        line = rows(s.app)[-1]
        pairs = dict((label, show) for show, label in C["key_pairs"])
        for word, kept in ex("key_line_80_keeps").items():
            assert (f"{pairs[word]} {word}" in line) is kept, word
        assert line.rstrip().endswith(pairs["Keys"])


async def test_tc_7423_the_clock_row_ticks_with_the_app(tmp_path, monkeypatch):
    """TC-7423 (LLR-5973.5/5): on the postmortem one `_tick` with the clock a second later →
    the clock row (third from last) shows the new second; the screen runs no interval of its
    own. NC an interval on the screen: a timer of its own: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        app._tick()
        await settle(pilot)
        s.clock.now = s.clock.now + timedelta(seconds=1)
        app._tick()
        await settle(pilot)
        assert s.clock.now.strftime("%H:%M:%S") in rows(app)[-3]
        screen = app.screen
        # E4-P23-2: Textual 8.2.8 gives every Screen its own `screen_update` interval; it is
        # the toolkit's, not one the postmortem runs
        own = [t for t in screen._timers if getattr(t, "_repeat", 0) != 0
               and t.name != "screen_update"]
        for rib in screen.query("#ribbon"):
            own += [t for t in rib._timers if getattr(t, "_repeat", 0) != 0]
        assert own == [], own


async def _small(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        assert f["cols"]["field"] >= 10
        assert_widths(app, size)
        assert_pinned(app, f)
        assert fx.body_n(size) == f["body_rows"]
        assert_window(app, f, size)
        assert app.is_running


make("test_tc_7424_60x16_paints", _small, "60x16",
     doc="""TC-7424 (LLR-5973.6/1): Acme at 60×16 → the head, legend and ruler equal
     `frames.p-acme.60x16`, the body shows its 9 rows, nothing raises.
     NC the field unclamped: RED only at 30 columns (TC-7424/3, R-E4-B9-17).""")
make("test_tc_7424_40x12_paints", _small, "40x12",
     doc="""TC-7424 (LLR-5973.6/2): Acme at 40×12 → `frames.p-acme.40x12` (a field of 10
     cells at least), 5 body rows. The field clamp acts only under 36 columns (the narrow
     tier's label, chip and gutters take 25 of the 39 body cells here, R-E4-B9-17): its NC is
     killed by the 30-column case below.""")


async def test_tc_7424_30x12_paints(tmp_path, monkeypatch):
    """TC-7424 (LLR-5973.6/3, R-E4-B9-17): Acme opened at 40×12, the terminal then 30×12 →
    the postmortem repaints at 29 body cells with the narrow tier (label, chip and end of
    `frames.p-acme.40x12.cols`) and a field of at least 10 cells — the narrow tier's columns
    leave 29 − 25 = 4, so only the clamp gives 10 — on an axis as wide as the field; every
    painted row is 30 cells and nothing raises. NC the field as the width less the columns,
    unclamped (the mutant runner's edit): a field of 4 cells: RED."""
    import sys
    s = scene(tmp_path, monkeypatch, "40x12")
    app = s.app
    real = fx.pmv("cols_for")
    seen = []

    def spy(bw, pm, today=None):
        out = real(bw, pm, today)
        seen.append((bw, out))
        return out
    monkeypatch.setattr(sys.modules[real.__module__], "cols_for", spy)
    narrow = frame("p-acme", "40x12")["cols"]
    async with s.run() as pilot:
        await boot_open(s, pilot)
        await pilot.resize_terminal(30, 12)
        await settle(pilot, 4)
        assert app.is_running and on_pm(app)
        bw, (cols, ax, _cut) = seen[-1]
        assert bw == 30 - C["scrollbar"]
        assert (cols.label, cols.chip, cols.end) == \
            (narrow["label"], narrow["chip"], narrow["end"])
        assert bw - cols.label - cols.chip - cols.end - cols.gutters < 10
        assert cols.field >= 10 and ax.w == cols.field
        g = fx.grid(app)
        assert len(g) == 12 and all(len(r) == 30 for r in g)


def stored_chars(board: models.Board, pm) -> set[str]:
    """Every character of the board file's stored strings (names, titles, texts, owners,
    phases) and of R2's notes: they are text, not the view's glyphs."""
    import json
    from pathlib import Path

    def walk(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, dict):
            for k, v in x.items():
                yield from walk(k)
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)
    out = set(fx.DEV_NAME)
    for text in walk(json.loads(Path(board.path).read_text(encoding="utf-8"))):
        out |= set(text)
    for sec in (pm.stages, pm.roadblocks, pm.entries, pm.unforeseen, pm.slips, pm.phases):
        for n_ in getattr(sec, "notes", ()) or ():
            out |= set(str(n_))
    return out


def copy_chars() -> set[str]:
    out = set()
    for v in COPY.values():
        for t in (v.values() if isinstance(v, dict) else [v]):
            out |= set(t)
    return out


async def painted_glyphs(pilot, app, size) -> set[str]:
    """The non-ASCII characters the postmortem paints at `size`: the head, the legend, the
    ruler, every body row (scrolled into view, the scrollbar column off) and the key line."""
    out = set("".join(rows(app)[:fx.PINNED]))
    out |= set("".join(await fx.painted_body(pilot, app, size)))
    out |= set(rows(app)[-1])
    return {ch for ch in out if ord(ch) > 127}


async def test_tc_7425_painted_glyphs_are_in_the_table(tmp_path, monkeypatch):
    """TC-7425 (LLR-5973.7/2): the characters painted at the three sizes for Acme, Initech
    and App móvil, and in `variants.long_80x24`, less those of the board's stored strings and
    of the view's words (`copy`), are a subset of `glyphs`, each one cell and EAW N/Na/A.
    NC the opened mark `🚧`: outside the table, and the row one cell too wide: RED."""
    # R-E4-B9-16 F6 (00-e3-rulings.md): `—` (`copy.unknown`) is painted as a mark, so the glyph
    # table gains it (one cell, EAW A), checked below with the examples' own glyphs
    table = set(ex("glyphs")) | {ex("copy", "unknown")}
    s = scene(tmp_path, monkeypatch)
    app = s.app
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid in PIDS3:
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            text = stored_chars(app.board, calls[-1][1]) | copy_chars()
            for size in SIZE3:
                await resize(pilot, size)
                assert_widths(app, size)
                extra = await painted_glyphs(pilot, app, size) - text - table
                assert extra == set(), (pid, size, extra)
            await press(pilot, "escape")
    s2 = scene(tmp_path, monkeypatch, "80x24", sub="long")
    lcalls = fx.engine(monkeypatch, fx.v_long)
    async with s2.run() as pilot:
        await boot_open(s2, pilot)
        extra = await painted_glyphs(pilot, s2.app, "80x24") - copy_chars() - table - \
            stored_chars(s2.app.board, lcalls[-1][1])
        assert extra == set(), extra
    for g in table:
        assert cell_len(g) == 1 and unicodedata.east_asian_width(g) in ("N", "Na", "A"), g


# =========================================================================== #
# HLR-5974 — the head and the legend (TC-7426..TC-7431, TC-7491)
# =========================================================================== #
async def test_at_5974_head_and_legend(tmp_path, monkeypatch):
    """AT-5974 (HLR-5974): rows 1–2 of Acme, Initech and App móvil at the three sizes and of
    Acme at 60×16 equal their frames; the unstarted Initech and Globex with the basis `today`
    equal their variants. NC «completed» for every project: Initech's head: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid in PIDS3:
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            for size in (*SIZE3, *(["60x16"] if pid == "p-acme" else [])):
                await resize(pilot, size)
                f = frame(pid, size)
                assert rows(app)[:2] == [f["head"], f["legend"]], (pid, size)
            await press(pilot, "escape")
    s2 = scene(tmp_path, monkeypatch, sub="unstarted",
               bj=fx.unstart(fx.board_json(), keep_start=False))
    async with s2.run() as pilot:
        await boot_open(s2, pilot, "p-initech")
        v = ex("variants", "unstarted", "initech_no_start", "frames", "196x62")
        assert rows(s2.app)[0] == v["head"]
    s3 = scene(tmp_path, monkeypatch, sub="today")
    fx.engine(monkeypatch, fx.v_basis_today)
    async with s3.run() as pilot:
        await boot_open(s3, pilot, "p-globex")
        v = ex("variants", "basis_today_196x62")
        assert rows(s3.app)[:2] == [v["head"], v["legend"]]


async def _head(tmp_path, monkeypatch, pid, size, part="head"):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, size)
        got = rows(s.app)
        if part == "head":
            assert got[0] == f["head"]
        else:
            assert got[1] == f["legend"]
        return got


make("test_tc_7426_head_closed_acme", _head, "p-acme", "196x62",
     doc="""TC-7426 (LLR-5974.1/1): Acme's head `frames.p-acme.196x62.head` (`completed Fri
     Dec 11 · 12 tasks · 5 stages`, `plan 51 wd → actual 68 wd · +17 wd (+33%)`).
     NC the percent against the actual days: `+25%`: RED.""")
make("test_tc_7426_head_closed_app", _head, "p-app", "196x62",
     doc="""TC-7426 (LLR-5974.1/2): App móvil's head `frames.p-app.196x62.head` (`completed —
     last activity Mon Sep 7`).""")


async def test_tc_7427_head_open_initech(tmp_path, monkeypatch):
    """TC-7427 (LLR-5974.2/1): Initech's head `frames.p-initech.196x62.head` (`OPEN — numbers
    to Fri Dec 18`, `plan 29 wd to Dec 11 · 34 wd so far`); with the compilation's end set to
    Dec 17 by a patched engine the head still reads TODAY's day.
    NC the end day instead of TODAY: `numbers to Thu Dec 17`: RED."""
    await _head(tmp_path, monkeypatch, "p-initech", "196x62")
    s = scene(tmp_path, monkeypatch, sub="dec17")
    fx.engine(monkeypatch, fx.v_end_dec_17)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        head = rows(s.app)[0]
        assert fill(COPY["head_open"], day=ddd(TODAY)) in head
        assert ddd(TODAY - ONE) not in head


make("test_tc_7428_head_80x24", _head, "p-acme", "80x24",
     doc="""TC-7428 (LLR-5974.3/1): at 80×24 the tasks-and-stages piece and the long right
     part go, the status stays and the short right form `51→68wd +17` is kept
     (`frames.p-acme.80x24.head`). NC drop the right part first: RED.""")
make("test_tc_7428_head_60x16", _head, "p-acme", "60x16",
     doc="""TC-7428 (LLR-5974.3/2): at 60×16 the status piece goes too
     (`frames.p-acme.60x16.head`).""")


async def _hostile_scene(tmp_path, monkeypatch, size="196x62", sub="hostile"):
    bj, writes = fx.hostile_json()
    return scene(tmp_path, monkeypatch, size, sub=sub, bj=bj, writes=writes)


async def test_tc_7428_head_hostile_80x24(tmp_path, monkeypatch):
    """TC-7428 (LLR-5974.3/3): the hostile project at 80×24 → the right part dropped too
    (`hostile.frames.80x24.head`). NC keep the right part: the head runs past `W`: RED."""
    s = await _hostile_scene(tmp_path, monkeypatch, "80x24")
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-big")
        assert rows(s.app)[0].rstrip() == ex("hostile", "frames", "80x24", "head")


async def _unstarted(tmp_path, monkeypatch, key, size):
    s = scene(tmp_path, monkeypatch, size, bj=fx.unstart(fx.board_json(),
                                                         keep_start=key.endswith("kept")))
    app = s.app
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        v = ex("variants", "unstarted", key)
        pm = calls[-1][1]
        assert (None if pm.start is None else pm.start.isoformat()) == v["r2_start"]
        assert pm.summary.actual_days == v["r2_actual_days"]
        fr = v["frames"][size]
        got = rows(app)
        assert got[0] == fr["head"]
        assert got[2:4] == fr["ruler"]
        assert window(app, size)[:len(fr["body"])] == fr["body"]


make("test_tc_7429_not_started_start_kept_196x62", _unstarted, "initech_start_kept", "196x62",
     doc="""TC-7429 (LLR-5974.4/2): Initech with no started stage, its stored start kept
     (R2's start Oct 26, actual 39) → head, project row and stage rows equal
     `variants.unstarted.initech_start_kept.frames.196x62` (`plan 29 wd to Dec 11 · not
     started`; chip `not started`). NC no not-started rule: `39 wd so far`: RED.""")
make("test_tc_7429_not_started_no_start_196x62", _unstarted, "initech_no_start", "196x62",
     doc="""TC-7429 (LLR-5974.4/3): its stored start removed too (R2's start None) →
     `variants.unstarted.initech_no_start.frames.196x62`. NC the E1 painter: `None wd so
     far`: RED.""")
make("test_tc_7429_not_started_no_start_194x29", _unstarted, "initech_no_start", "194x29",
     doc="""TC-7429 (LLR-5974.4/4): the same at 194×29 (chip `not started` at 11 cells).""")
make("test_tc_7429_not_started_no_start_80x24", _unstarted, "initech_no_start", "80x24",
     doc="""TC-7429 (LLR-5974.4/5): the same at 80×24 (the 7-cell chip reads `—`).""")


async def test_tc_7429_no_painted_row_holds_none(tmp_path, monkeypatch):
    """TC-7429 (LLR-5974.4/6): for both unstarted variants at the three sizes, no painted row
    — head, legend, ruler, every body row — holds the text `None`
    (`variants.unstarted.*.holds_none` false). NC f-strings over R2's values: RED."""
    for key in ("initech_start_kept", "initech_no_start"):
        assert ex("variants", "unstarted", key, "holds_none") is False
        s = scene(tmp_path, monkeypatch, sub=key,
                  bj=fx.unstart(fx.board_json(), keep_start=key.endswith("kept")))
        async with s.run() as pilot:
            await boot_open(s, pilot, "p-initech")
            for size in SIZE3:
                await resize(pilot, size)
                painted = rows(s.app)[:fx.PINNED] + await fx.painted_body(pilot, s.app, size)
                assert not [r for r in painted if "None" in r], (key, size)


make("test_tc_7430_legend_kept", _head, "p-acme", "196x62", "legend",
     doc="""TC-7430 (LLR-5974.5/1): Acme's legend `frames.p-acme.196x62.legend` (`the plan as
     kept`). NC read the first stage only: the mixed case misreads (TC-7430/3): RED.""")
make("test_tc_7430_legend_stored", _head, "p-app", "196x62", "legend",
     doc="""TC-7430 (LLR-5974.5/2): App móvil's legend `frames.p-app.196x62.legend` (`the
     stages' dates as they are now (no plan was kept)`).""")
make("test_tc_7431_legend_key_196x62", _head, "p-acme", "196x62", "legend",
     doc="""TC-7431 (LLR-5974.6/1): at 196×62 the full key and `▼ closed`
     (`frames.p-acme.196x62.legend`). NC always the full key: the 80×24 legend overflows: RED.""")
make("test_tc_7431_legend_key_80x24", _head, "p-acme", "80x24", "legend",
     doc="""TC-7431 (LLR-5974.6/2): at 80×24 the short key (`frames.p-acme.80x24.legend`).""")
make("test_tc_7431_legend_key_60x16", _head, "p-acme", "60x16", "legend",
     doc="""TC-7431 (LLR-5974.6/3): at 60×16 no key (`frames.p-acme.60x16.legend`).""")
make("test_tc_7431_legend_key_last_activity", _head, "p-app", "196x62", "legend",
     doc="""TC-7431 (LLR-5974.6/4): App móvil → `▼ last activity`
     (`frames.p-app.196x62.legend`).""")
make("test_tc_7431_legend_key_open_project", _head, "p-initech", "196x62", "legend",
     doc="""TC-7431 (LLR-5974.6/5): Initech (open) → no `▼` piece
     (`frames.p-initech.196x62.legend`). NC `▼ closed` everywhere: RED.""")
make("test_tc_7491_head_last_activity", _head, "p-app", "196x62",
     doc="""TC-7491 (LLR-5974.7/1): App móvil (basis `last activity`) → `completed — last
     activity Mon Sep 7` (`frames.p-app.196x62.head`). NC ignore `end_basis`: `completed Mon
     Sep 7`: RED.""")


async def test_tc_7491_end_mark_at_the_last_activity(tmp_path, monkeypatch):
    """TC-7491 (LLR-5974.7/2): App móvil's ruler `frames.p-app.196x62.ruler`: the `▼` on the
    last activity's cell. NC no `▼` for that basis: RED."""
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-app")
        assert ex("frames", "p-app", "end_basis") == "last activity"
        assert rows(s.app)[2:4] == frame("p-app", "196x62")["ruler"]
        assert "▼" in rows(s.app)[2]


async def _basis_today(tmp_path, monkeypatch, part):
    s = scene(tmp_path, monkeypatch)
    fx.engine(monkeypatch, fx.v_basis_today)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-globex")
        v = ex("variants", "basis_today_196x62")
        if part == "head":
            assert rows(s.app)[0] == v["head"]
        else:
            assert window(s.app, "196x62")[0] == v["project_row"]


make("test_tc_7491_head_closing_day_unknown", _basis_today, "head",
     doc="""TC-7491 (LLR-5974.7/3): Campaña Globex with the basis `today` →
     `variants.basis_today_196x62.head` (`cancelled — closing day unknown`).
     NC `cancelled Fri Dec 18`: RED.""")
make("test_tc_7491_project_row_to_today", _basis_today, "row",
     doc="""TC-7491 (LLR-5974.7/4): its project row `variants.basis_today_196x62.project_row`
     (end chip `—`, `plan end Nov 13 · +9 wd to today`). NC `closed +9 wd`: RED.""")


# =========================================================================== #
# HLR-5975 — PLAN VS ACTUAL (TC-7432..TC-7435)
# =========================================================================== #
async def test_at_5975_plan_vs_actual(tmp_path, monkeypatch):
    """AT-5975 (HLR-5975): the project row and the stage rows of Acme, Initech and App móvil
    at the three sizes equal `frames.<p>.<size>.body` from the body's top.
    NC paint the whole actual in the hue: Diseño's `┅` are `━`: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid in PIDS3:
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            n = 1 + ex("refusals", pid, "stages")
            for size in SIZE3:
                await resize(pilot, size)
                f = frame(pid, size)
                lead = f["anchors"]["stages"]
                body = await fx.painted_body(pilot, app, size)
                notes_n = next(i for i, r in enumerate(f["body"]) if r.startswith(" ▾ "))
                assert body[lead:notes_n + n] == f["body"][lead:notes_n + n], (pid, size)
            await press(pilot, "escape")


async def _row(tmp_path, monkeypatch, pid, size, i):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        assert window(s.app, size)[i] == frame(pid, size)["body"][i]


for _pid in ("p-acme", "p-initech"):
    for _size in SIZE3:
        make(f"test_tc_7432_project_row_{_pid.replace('-', '_')}_{_size}", _row, _pid, _size,
             0, doc=f"""TC-7432 (LLR-5975.1): `{_pid}` at {_size} → the project row
             `frames.{_pid}.{_size}.body[0]` (`┤` closed, `▶` open, `┄` past the plan).
             NC the open project's end as `┤`: Initech's row has no `▶`: RED.""")
make("test_tc_7433_active_stage_chip", _row, "p-initech", "194x29", 2,
     doc="""TC-7433 (LLR-5975.2/6): Initech's Diseño (active, 19 planned, 24 so far) →
     `19→24wd +5` in `frames.p-initech.194x29.body[2]`. NC ignore `so_far`: `19wd`: RED.""")
for _i in range(1, 6):
    make(f"test_tc_7434_stage_row_{_i}", _row, "p-acme", "196x62", _i,
         doc=f"""TC-7434 (LLR-5975.3): Acme's stage row `frames.p-acme.196x62.body[{_i}]`
         (`━` through R2's size end, `┅` past it, `┫` on the closed day).
         NC ignore `size_end`: RED.""")


def right_x(cols: dict) -> int:
    """The right column's first cell (Definitions *Row*)."""
    x = fx.field_x0(cols) + cols["field"] + 1
    return x + cols["end"] + 1 if cols["end"] else x


async def _right(tmp_path, monkeypatch, i):
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        x = right_x(f["cols"])
        got = window(s.app, "196x62")[i]
        assert got[x:] == f["body"][i][x:]
        assert got[x:].strip(), "the right part is empty"


for _i in range(1, 6):
    make(f"test_tc_7435_stage_right_{_i}", _right, _i,
         doc=f"""TC-7435 (LLR-5975.4): Acme's stage row {_i}: its right part equals that of
         `frames.p-acme.196x62.body[{_i}]` (Desarrollo `▲ 1 · 2 slips`).
         NC count every slip on its first stage: Descubrimiento reads `14 slips`: RED.""")


def expected_right(pm, sid: str, slips: dict, added: dict) -> str:
    """LLR-5975.4's right part of stage `sid`, from R2's compilation and the tallies the
    examples state (`variants.tally_today`): `still open` / `why`, `started <n> wd late`,
    `▲ <n>`, `<n> slip(s)`, `+<n> added`, joined by ` · `."""
    r = next(x for x in pm.stages.rows if x.stage_id == sid)
    out = []
    if r.state == "active":
        out.append("still open")
    elif r.actual_days is None and r.why:
        out.append(r.why)
    if r.start_shift and r.start_shift > 0:
        out.append(f"started {r.start_shift} wd late")
    rbs = sum(1 for x in pm.roadblocks.rows if x.stage_id == sid)
    if rbs:
        out.append(f"▲ {rbs}")
    n = slips.get(sid, 0)
    if n:
        out.append(f"{n} slip" + ("s" if n != 1 else ""))
    if added.get(sid):
        out.append(f"+{added[sid]} added")
    return " · ".join(out)


async def _tally(tmp_path, monkeypatch, key):
    clear = key == "a09_left_its_stage"
    s = scene(tmp_path, monkeypatch, bj=fx.stages_today(fx.board_json(), clear))
    app = s.app
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        pm = calls[-1][1]
        f = frame("p-acme", "196x62")
        cols, x = f["cols"], right_x(f["cols"])
        # the composition rule reproduces the shipped frame first (no task has a stage there)
        base = {}
        for r in pm.slips.rows:
            if r.scope == "stage":
                base[r.ref_id] = base.get(r.ref_id, 0) + r.slips
        for i, r in enumerate(pm.stages.rows, start=1):
            assert views.fit(expected_right(pm, r.stage_id, base, {}), cols["right"]) == \
                f["body"][i][x:], r.stage_id
        t = ex("variants", "tally_today", key)
        win = window(app, "196x62")
        for i, r in enumerate(pm.stages.rows, start=1):
            want = expected_right(pm, r.stage_id, t["slips"], t["added"])
            assert win[i][x:] == views.fit(want, cols["right"]), r.stage_id
        added = win[f["anchors"]["added"]]
        assert f" {t['section_added']} of " in added, added
        return pm, t


async def test_tc_7435_tallies_by_the_tasks_stage_today(tmp_path, monkeypatch):
    """TC-7435 (LLR-5975.4/7): a03 in Diseño and a09 in Desarrollo today → Diseño counts
    `3 slips` (its end's and a03's due), Desarrollo `+1 added` (`variants.tally_today.
    a03_s2_a09_s3`). NC count by the stage the task had when it slipped (none): `1 slip`: RED."""
    await _tally(tmp_path, monkeypatch, "a03_s2_a09_s3")


async def test_tc_7435_a_task_that_left_its_stage_drops_out(tmp_path, monkeypatch):
    """TC-7435 (LLR-5975.4/8): a09 out of its stage → no stage counts it (`added` empty)
    while the ADDED rule still counts 4 (`variants.tally_today.a09_left_its_stage`).
    NC count it on its old stage: `+1 added`: RED."""
    _pm, t = await _tally(tmp_path, monkeypatch, "a09_left_its_stage")
    assert t["added"] == {} and t["added_sum"] == 0


# =========================================================================== #
# HLR-5976 — ROADBLOCKS and BY OWNER (TC-7436..TC-7440)
# =========================================================================== #
async def test_at_5976_roadblocks_and_owners(tmp_path, monkeypatch):
    """AT-5976 (HLR-5976): Acme's ROADBLOCKS and BY OWNER rows at the three sizes equal
    `frames.p-acme.<size>.body` from the sections' anchors; Globex's empty lines.
    NC no silent span: El proveedor's `┄` are `─`: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        for size in SIZE3:
            await resize(pilot, size)
            f = frame("p-acme", size)
            body = await fx.painted_body(pilot, app, size)
            a = f["anchors"]
            assert body[a["roadblocks"]:a["entries"]] == f["body"][a["roadblocks"]:a["entries"]]
        await press(pilot, "escape")
        await resize(pilot, "196x62")
        await open_pm(pilot, app, "p-globex")
        body = window(app, "196x62")
        for key in ("roadblocks", "owners"):
            i = fx.rule_index(body, key)
            assert body[i + 1].rstrip() == COPY["rb_empty"]


async def _rule(tmp_path, monkeypatch, pid, size, section, check_key=True):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, size)
        body = await fx.painted_body(pilot, s.app, size)
        i = f["anchors"][section]
        assert body[i] == f["body"][i]
        assert body[i].startswith("── " + C["titles"][section])
        return body, f


async def test_tc_7436_roadblocks_rule_196x62(tmp_path, monkeypatch):
    """TC-7436 (LLR-5976.1/1): Acme's ROADBLOCKS rule `frames.p-acme.196x62.body[anchors.
    roadblocks]` (`· 4 · 26 wd open · 14 wd without follow-up · 1 still open`, the key at the
    right). NC omit the still-open piece: RED."""
    body, f = await _rule(tmp_path, monkeypatch, "p-acme", "196x62", "roadblocks")
    assert fill(COPY["rb_still"], k=1) in body[f["anchors"]["roadblocks"]]
    assert body[f["anchors"]["roadblocks"]].rstrip().endswith(COPY["rb_key"])


async def test_tc_7436_roadblocks_rule_80x24(tmp_path, monkeypatch):
    """TC-7436 (LLR-5976.1/2): the same rule at 80×24, no key (`frames.p-acme.80x24`)."""
    body, f = await _rule(tmp_path, monkeypatch, "p-acme", "80x24", "roadblocks")
    assert COPY["rb_key"] not in body[f["anchors"]["roadblocks"]]


for _i in range(8, 12):
    make(f"test_tc_7437_roadblock_row_{_i}", _row, "p-acme", "196x62", _i,
         doc=f"""TC-7437 (LLR-5976.2): Acme's roadblock row `frames.p-acme.196x62.body[{_i}]`
         (` ▲ <text>`, `<n>wd`, the end chip, `@<owner>` or `no owner` · stage · silent days).
         NC the owner's stored handle bare: `maria` for `@maria`: RED.""")


async def _rb_field(tmp_path, monkeypatch, i):
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        x0, w = fx.field_x0(f["cols"]), f["cols"]["field"]
        assert window(s.app, "196x62")[i][x0:x0 + w] == f["body"][i][x0:x0 + w]


for _i in range(8, 11):
    make(f"test_tc_7438_roadblock_field_{_i}", _rb_field, _i,
         doc=f"""TC-7438 (LLR-5976.3): the field of Acme's roadblock row {_i} equals that of
         `frames.p-acme.196x62.body[{_i}]` (`▲` opened, `─` open, `┄` silent, `•` follow-up,
         `✓` / `▶`). NC no silent span: `┄` are `─`: RED.""")


async def _owners(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        body = await fx.painted_body(pilot, s.app, size)
        a = f["anchors"]
        got, want = body[a["owners"]:a["entries"] - 1], f["body"][a["owners"]:a["entries"] - 1]
        assert got == want
        assert not any("┆" in r for r in got[1:]), "an owner bar on the day lattice"


make("test_tc_7439_owner_rows_196x62", _owners, "196x62",
     doc="""TC-7439 (LLR-5976.4/1): Acme's BY OWNER rule and three owner rows at 196×62 equal
     `frames.p-acme.196x62.body[13..16]`. NC the bar on the day lattice: `┆`: RED.""")
make("test_tc_7439_owner_rows_80x24", _owners, "80x24",
     doc="""TC-7439 (LLR-5976.4/2): the same at 80×24 (the count alone under a 10-cell chip).""")


async def _globex_empty(tmp_path, monkeypatch, section, copy_key):
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-globex")
        body = await fx.painted_body(pilot, s.app, "196x62")
        i = fx.rule_index(body, section)
        assert body[i + 1].rstrip() == COPY[copy_key]


make("test_tc_7440_no_roadblock_line", _globex_empty, "roadblocks", "rb_empty",
     doc="""TC-7440 (LLR-5976.5/1): Campaña Globex (no roadblock) → `copy.rb_empty` right under
     the ROADBLOCKS rule. NC draw nothing: the blank row follows: RED.""")
make("test_tc_7440_no_owner_line", _globex_empty, "owners", "rb_empty",
     doc="""TC-7440 (LLR-5976.5/2): `copy.rb_empty` under the BY OWNER rule too.""")


# =========================================================================== #
# HLR-5977 — ENTRIES BY KIND (TC-7441, TC-7442)
# =========================================================================== #
async def test_at_5977_entries_by_kind(tmp_path, monkeypatch):
    """AT-5977 (HLR-5977): Acme's ENTRIES BY KIND rule and five kind rows at the three sizes,
    and Initech's rule, equal their frames. NC each kind on its own scale: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        for size in SIZE3:
            await resize(pilot, size)
            f = frame("p-acme", size)
            body = await fx.painted_body(pilot, app, size)
            a = f["anchors"]
            assert body[a["entries"]:a["added"]] == f["body"][a["entries"]:a["added"]]
        await press(pilot, "escape")
        await resize(pilot, "196x62")
        await open_pm(pilot, app, "p-initech")
        f = frame("p-initech", "196x62")
        assert window(app, "196x62")[f["anchors"]["entries"]] == \
            f["body"][f["anchors"]["entries"]]


async def test_tc_7441_entries_rule_acme(tmp_path, monkeypatch):
    """TC-7441 (LLR-5977.1/1): Acme's rule (`15 in 14 weeks`, tallest 1) equals
    `frames.p-acme.196x62.body[anchors.entries]`. NC always `weeks`: RED (TC-7441/2)."""
    await _rule(tmp_path, monkeypatch, "p-acme", "196x62", "entries")


async def test_tc_7441_entries_rule_one_week(tmp_path, monkeypatch):
    """TC-7441 (LLR-5977.1/2): Initech's rule (`1 in 1 week`) equals
    `frames.p-initech.196x62.body[anchors.entries]`. NC always `weeks`: `1 in 1 weeks`: RED."""
    body, f = await _rule(tmp_path, monkeypatch, "p-initech", "196x62", "entries")
    assert "1 in 1 week " in body[f["anchors"]["entries"]]


async def _kinds(tmp_path, monkeypatch, size):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        body = await fx.painted_body(pilot, s.app, size)
        a = f["anchors"]
        assert body[a["entries"] + 1:a["added"] - 1] == f["body"][a["entries"] + 1:a["added"] - 1]


make("test_tc_7442_kind_rows_196x62", _kinds, "196x62",
     doc="""TC-7442 (LLR-5977.2/1): Acme's five kind rows at 196×62 (the total chip, each
     week's working-day cells at eighths of the tallest week, `<total> <label> · busiest week
     <Mon D>`). NC each kind on its own tallest week: RED.""")
make("test_tc_7442_kind_rows_80x24", _kinds, "80x24",
     doc="""TC-7442 (LLR-5977.2/2): the same at 80×24.""")


# =========================================================================== #
# HLR-5978 — ADDED AFTER THE START (TC-7443..TC-7445)
# =========================================================================== #
async def test_at_5978_added_after_the_start(tmp_path, monkeypatch):
    """AT-5978 (HLR-5978): Acme's ADDED section (rule, note, four rows) and App móvil's rule
    at 196×62 and 80×24 equal their frames; Globex's empty line.
    NC omit the cut day: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid in ("p-acme", "p-app"):
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            for size in ("196x62", "80x24"):
                await resize(pilot, size)
                f = frame(pid, size)
                a = f["anchors"]
                body = await fx.painted_body(pilot, app, size)
                assert body[a["added"]:a["slips"]] == f["body"][a["added"]:a["slips"]]
            await press(pilot, "escape")
        await resize(pilot, "196x62")
        await open_pm(pilot, app, "p-globex")
        body = await fx.painted_body(pilot, app, "196x62")
        assert body[fx.rule_index(body, "added") + 1].rstrip() == COPY["added_empty"]


async def test_tc_7443_added_rule_acme(tmp_path, monkeypatch):
    """TC-7443 (LLR-5978.1/1): Acme's rule `4 of 12 tasks (33%) · after Mon Sep 7`
    (`frames.p-acme.196x62.body[anchors.added]`). NC omit the day: RED."""
    body, f = await _rule(tmp_path, monkeypatch, "p-acme", "196x62", "added")
    assert body[f["anchors"]["added"]] == f["body"][f["anchors"]["added"]]


async def test_tc_7443_added_rule_app(tmp_path, monkeypatch):
    """TC-7443 (LLR-5978.1/2): App móvil's rule `1 of 4 tasks (25%) · after Mon Jun 1`
    (`frames.p-app.196x62.body[anchors.added]`)."""
    await _rule(tmp_path, monkeypatch, "p-app", "196x62", "added")


async def _added_row(tmp_path, monkeypatch, k):
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        a = f["anchors"]["added"]
        rows_ = f["body"][a + 1:f["anchors"]["slips"] - 1]
        adds = [i for i, r in enumerate(rows_) if r.startswith(" + ")]
        i = a + 1 + adds[k - 1]
        assert window(app, "196x62")[i] == f["body"][i]
        x0, w = fx.field_x0(f["cols"]), f["cols"]["field"]
        g = fx.grid(app)[fx.PINNED + i]
        mark = [g[x] for x in range(x0, x0 + w) if g[x][0] == "+"]
        assert len(mark) == 1
        assert fx.cell_style(mark[0]) == fx.tone_style(ex("tones", "added_mark"))


for _k in range(1, 5):
    make(f"test_tc_7444_added_row_{_k}", _added_row, _k,
         doc=f"""TC-7444 (LLR-5978.2): Acme's added row {_k} equals its frame row (` + <title>`,
         `+` on its added day, `<Mon D>`, its stage today, ` · moved in` for a moved task);
         its `+` bold `bright` (`tones.added_mark`). NC `+` in the accent: RED.""")


async def test_tc_7445_no_task_added_after_the_start(tmp_path, monkeypatch):
    """TC-7445 (LLR-5978.3/1): Campaña Globex → `copy.added_empty` under the rule.
    NC draw nothing: RED."""
    await _globex_empty(tmp_path, monkeypatch, "added", "added_empty")


# =========================================================================== #
# HLR-5979 — DATE SLIPS (TC-7446, TC-7447)
# =========================================================================== #
async def test_at_5979_date_slips(tmp_path, monkeypatch):
    """AT-5979 (HLR-5979): Acme's DATE SLIPS section at the three sizes and App móvil's at
    196×62 equal their frames. NC only the first and last values: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid, sizes in (("p-acme", SIZE3), ("p-app", ["196x62"])):
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            for size in sizes:
                await resize(pilot, size)
                f = frame(pid, size)
                a = f["anchors"]
                body = await fx.painted_body(pilot, app, size)
                assert body[a["slips"]:a["phases"]] == f["body"][a["slips"]:a["phases"]]
            await press(pilot, "escape")


async def test_tc_7446_slips_rule_acme(tmp_path, monkeypatch):
    """TC-7446 (LLR-5979.1/1): Acme's rule `14 dates moved later, 11 items · the project's due
    2× (+8 wd)` (`frames.p-acme.196x62.body[anchors.slips]`). NC count the rows: `11 dates`:
    RED."""
    await _rule(tmp_path, monkeypatch, "p-acme", "196x62", "slips")


async def test_tc_7446_slips_no_data(tmp_path, monkeypatch):
    """TC-7446 (LLR-5979.1/2): App móvil's rule ends `· no data` and its note `   ◌ no data
    before 2026-09-01` follows (`frames.p-app.196x62.body`). NC drop the note: RED."""
    body, f = await _rule(tmp_path, monkeypatch, "p-app", "196x62", "slips")
    i = f["anchors"]["slips"]
    assert COPY["slips_nodata"] in body[i]
    assert body[i + 1] == f["body"][i + 1] and body[i + 1].lstrip().startswith("◌")


async def test_tc_7447_slip_rows_acme(tmp_path, monkeypatch):
    """TC-7447 (LLR-5979.2/2): Acme's eleven slip rows at 196×62 equal their frames (`◇` the
    first kept, `◆` each later, bold on the last; `<scope> · <n>× · <values →>`).
    NC only the first and last values: Maquetar home's middle `◆` is `╌`: RED."""
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        a = f["anchors"]
        got = window(s.app, "196x62")[a["slips"] + 1:a["phases"] - 1]
        want = f["body"][a["slips"] + 1:a["phases"] - 1]
        assert len(want) == 11 and got == want


async def test_tc_7447_far_value_row(tmp_path, monkeypatch):
    """TC-7447 (LLR-5979.2/4): Acme with a stage end typed 2062 → that row equals
    `variants.slip_far_196x62.row` (`▸` on the field's last cell).
    NC no clip: the walk runs off: RED."""
    s = scene(tmp_path, monkeypatch)
    fx.engine(monkeypatch, fx.v_slip_far)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        want = ex("variants", "slip_far_196x62", "row")
        got = [r.rstrip() for r in window(s.app, "196x62")]
        assert want in got


async def test_tc_7447_removed_stage_words(tmp_path, monkeypatch):
    """TC-7447 (LLR-5979.2/5): a stage-end slip row with no title (its stage removed) →
    its label reads `copy.removed_stage`. NC `copy.deleted` for every untitled row: RED."""
    def untitled(pm):
        srows = list(pm.slips.rows)
        j = next(k for k, r in enumerate(srows) if r.scope == "stage")
        srows[j] = fx.R(srows[j], title=None)
        return fx.R(pm, slips=fx.R(pm.slips, rows=tuple(srows)))
    s = scene(tmp_path, monkeypatch)
    fx.engine(monkeypatch, untitled)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        body = window(s.app, "196x62")
        rows_ = fx.section_rows(body, "slips")
        assert any(r.startswith("   " + COPY["removed_stage"]) for r in rows_), rows_


# =========================================================================== #
# HLR-5980 — PHASE LEAD TIMES (TC-7448..TC-7450)
# =========================================================================== #
async def test_at_5980_phase_lead_times(tmp_path, monkeypatch):
    """AT-5980 (HLR-5980): Acme's PHASE LEAD TIMES section at the three sizes and Initech's
    and App móvil's at 196×62 equal their frames. NC `Next → Done`: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        for pid, sizes in (("p-acme", SIZE3), ("p-initech", ["196x62"]), ("p-app", ["196x62"])):
            await resize(pilot, "196x62")
            await open_pm(pilot, app, pid)
            for size in sizes:
                await resize(pilot, size)
                f = frame(pid, size)
                a = f["anchors"]["phases"]
                body = await fx.painted_body(pilot, app, size)
                end = next(i for i in range(a, len(body)) if not f["body"][i].strip())
                assert body[a:end] == f["body"][a:end]
            await press(pilot, "escape")


async def test_tc_7448_phases_rule(tmp_path, monkeypatch):
    """TC-7448 (LLR-5980.1/1): Acme's rule `frames.p-acme.196x62.body[anchors.phases]` with
    `copy.phases_key` at its right. NC no key: RED."""
    body, f = await _rule(tmp_path, monkeypatch, "p-acme", "196x62", "phases")
    assert body[f["anchors"]["phases"]].rstrip().endswith(COPY["phases_key"])


async def test_tc_7449_phase_rows_acme(tmp_path, monkeypatch):
    """TC-7449 (LLR-5980.2/1): Acme's four phase rows at 196×62 (chip `<median>wd`, `━`
    median and `╌` to the p90 ending `┤` or `▸`, `<n> tasks · p90 · max`, the first phase's
    note). NC scale on the first phase's p90: Doing is 1 cell a day: RED."""
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        a = f["anchors"]["phases"]
        n = len(s.app.board.phases)
        assert window(s.app, "196x62")[a + 1:a + 1 + n] == f["body"][a + 1:a + 1 + n]


async def test_tc_7450_lead_row_names_the_boards_phases(tmp_path, monkeypatch):
    """TC-7450 (LLR-5980.3/1): Acme's lead row reads `copy.lead_label` with the board's second
    and last phases (`lead time  Doing → Done`), chip `8wd`; label and chip bold `bright`.
    NC `Next → Done` whatever the board: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "196x62")
        ph = list(app.board.phases)
        label = "   " + fill(COPY["lead_label"], a=ph[1], z=ph[-1])
        win = window(app, "196x62")
        i = next(k for k, r in enumerate(win) if r.startswith(label))
        assert win[i] == f["body"][i]
        cell = fx.grid(app)[fx.PINNED + i][3]
        assert fx.cell_style(cell) == fx.tone_style(ex("tones", "lead_median"))


# =========================================================================== #
# HLR-5981 — gaps, long lists, the foot, stored text (TC-7451..TC-7455)
# =========================================================================== #
async def test_at_5981_gaps_caps_foot_and_hostile_text(tmp_path, monkeypatch):
    """AT-5981 (HLR-5981): App móvil's notes; the foot's counts (R2's 2, the reader's 3);
    the hostile project at the three sizes: ROADBLOCKS and BY OWNER cut at 50 with the
    `… n more` line, the head's name cut at 40 cells, every payload painted literally.
    NC paint every roadblock: 1,000 rows: RED."""
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-app")
        body = await fx.painted_body(pilot, s.app, "196x62")
        assert body == frame("p-app", "196x62")["body"]
    s2 = scene(tmp_path, monkeypatch, sub="reader3",
               extra_lines=fx.skipped_lines(tmp_path / "probe", 3))
    async with s2.run() as pilot:
        await boot_open(s2, pilot)
        body = await fx.painted_body(pilot, s2.app, "196x62")
        assert body[-1].rstrip() == ex("skipped_foot")
    s3 = await _hostile_scene(tmp_path, monkeypatch)
    async with s3.run() as pilot:
        await boot_open(s3, pilot, "p-big")
        for size in SIZE3:
            await resize(pilot, size)
            hf = ex("hostile", "frames", size)
            body = await fx.painted_body(pilot, s3.app, size)
            rb = fx.section_rows(body, "roadblocks")
            ow = fx.section_rows(body, "owners")
            assert (len(rb), len(ow)) == (hf["roadblock_rows"], hf["owner_rows"])
            assert rb[1].rstrip() == hf["first"] and rb[-1].rstrip() == hf["last"]
            assert ow[-1].rstrip() == hf["owner_last"]
            assert rows(s3.app)[0].rstrip() == hf["head"]


async def _note(tmp_path, monkeypatch, pid, section):
    s = scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, "196x62")
        body = await fx.painted_body(pilot, s.app, "196x62")
        i = f["anchors"][section]
        assert body[i + 1] == f["body"][i + 1]
        assert body[i + 1].startswith(COPY["note_row"].split("{")[0])
        cell = fx.grid(s.app)[fx.PINNED + i + 1][3]
        assert fx.cell_style(cell) == fx.tone_style(ex("tones", "note"))


make("test_tc_7451_slips_note_app", _note, "p-app", "slips",
     doc="""TC-7451 (LLR-5981.1/1): App móvil's DATE SLIPS note `   ◌ no data before
     2026-09-01` right under the rule, in `soon`. NC drop the notes: RED.""")
make("test_tc_7451_added_note_acme", _note, "p-acme", "added",
     doc="""TC-7451 (LLR-5981.1/2): Acme's ADDED note `   ◌ 1 task has no known added day`
     right under the rule.""")


async def _cap(tmp_path, monkeypatch, section):
    s = await _hostile_scene(tmp_path, monkeypatch)
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-big")
        pm = calls[-1][1]
        assert len(pm.roadblocks.rows) == ex("hostile", "roadblocks")
        assert len(pm.roadblocks.owners) == ex("hostile", "owners")
        for size in SIZE3:
            await resize(pilot, size)
            hf = ex("hostile", "frames", size)
            body = await fx.painted_body(pilot, s.app, size)
            got = fx.section_rows(body, section)
            if section == "roadblocks":
                assert len(got) == hf["roadblock_rows"]
                assert got[-1].rstrip() == hf["last"] == ex("copy_examples",
                                                            "more_roadblocks_950")
            else:
                assert len(got) == hf["owner_rows"] and got[-1].rstrip() == hf["owner_last"]
            assert len(got) - 2 == C["row_cap"]


make("test_tc_7452_roadblocks_cut_at_50", _cap, "roadblocks",
     doc="""TC-7452 (LLR-5981.2/1): the hostile project's 1,000 roadblocks → at each size 52
     rows under ROADBLOCKS (the rule, 50 rows, `copy_examples.more_roadblocks_950`).
     NC paint every row: 1,001 rows: RED.""")
make("test_tc_7452_owners_cut_at_50", _cap, "owners",
     doc="""TC-7452 (LLR-5981.2/2): its 62 owners → 52 rows under BY OWNER, the last
     `hostile.frames.<size>.owner_last`. NC paint every owner: RED.""")


async def _foot(tmp_path, monkeypatch, which):
    kw, pid = {}, "p-acme"
    if which == "reader3":
        kw = {"extra_lines": fx.skipped_lines(tmp_path / "probe", 3)}
    elif which == "unreadable":
        kw = {"unreadable": True}
    elif which == "hostil":
        pid = "p-hostil"
    s = scene(tmp_path, monkeypatch, **kw)
    calls = fx.engine(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        body = await fx.painted_body(pilot, s.app, "196x62")
        if which == "acme":
            assert body[-1].rstrip() == ex("variants", "foot", "acme")
            codes = models.staged_calendar(s.app.board)[0]
            assert body[-2] == frame("p-acme", "196x62")["body"][-2]
            assert fill(COPY["foot"], codes=", ".join(codes)) == body[-2].rstrip()
        elif which == "reader3":
            assert body[-1].rstrip() == ex("skipped_foot")
        elif which == "unreadable":
            assert body[-1].rstrip() == ex("variants", "foot", "unreadable")
        else:
            pm = calls[-1][1]
            h = ex("variants", "foot", "hostil")
            assert (pm.skipped_records, pm.skipped_entries, pm.phases.left_out) == \
                (h["skipped_records"], h["skipped_entries"], h["left_out"])
            assert body[-1].rstrip() == h["line"]


make("test_tc_7453_foot_r2_records", _foot, "acme",
     doc="""TC-7453 (LLR-5981.3/1): Acme → the foot `copy.foot` with the board's calendar codes
     (MX), then `variants.foot.acme` (`   ◌ 2 history records out of the calendar's reach`).
     NC no counts row: R2's 2 unnamed: RED.""")
make("test_tc_7453_foot_names_each_count", _foot, "reader3",
     doc="""TC-7453 (LLR-5981.3/2): the reader's 3 skipped lines beside R2's 2 → `skipped_foot`
     (`3 history lines skipped · 2 history records out of the calendar's reach`).
     NC one sum: `5 history lines skipped`: RED.""")
make("test_tc_7453_foot_unreadable_history", _foot, "unreadable",
     doc="""TC-7453 (LLR-5981.3/3): an unreadable history (reader `([], 1)`) →
     `variants.foot.unreadable`. NC `1 history line skipped`: RED.""")
make("test_tc_7453_foot_entries_and_left_out", _foot, "hostil",
     doc="""TC-7453 (LLR-5981.3/4): R2's Hostil (2, 2, 1) → `variants.foot.hostil.line`.
     NC drop `skipped_entries`: RED.""")


async def _hostile_body(pilot, app, size):
    return rows(app)[:fx.PINNED] + await fx.painted_body(pilot, app, size)


async def _literal(tmp_path, monkeypatch, which):
    s = await _hostile_scene(tmp_path, monkeypatch)
    app = s.app
    exits = fx.keep_running(monkeypatch, app)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-big")
        for size in (SIZE3 if which in ("markup", "emoji", "control") else ["196x62"]):
            await resize(pilot, size)
            hf = ex("hostile", "frames", size)
            painted = await _hostile_body(pilot, app, size)
            text = "\n".join(painted)
            assert painted[0].rstrip() == hf["head"]
            if which == "markup":
                assert "[b]Hos" in painted[0]
                assert all(text[i - 3:i] == "[b]" for i in range(len(text))
                           if text.startswith("Hos", i)), "a `[b]` was parsed away"
                rb = fx.section_rows(painted[fx.PINNED:], "roadblocks")
                assert rb[1].rstrip() == hf["first"]
            elif which == "click":
                head = rows(app)[0]
                cut = ex("hostile", "name_head_cut")
                at = head.index(cut)
                for x in range(at, at + cell_len(cut)):     # every cell of the painted name
                    await pilot.click(offset=(x, 0))
                await settle(pilot, 3)
                assert exits == [] and on_pm(app) and app.is_running
                assert rows(app)[0] == head
            elif which == "emoji":
                assert "😄" not in text
                assert all(cell_len(ch) == 1 for ch in text if ch != "\n")
            elif which == "control":
                for strip in app.screen._compositor.render_strips(app.screen.size):
                    for seg in strip:
                        assert "\x1b" not in seg.text and "\x07" not in seg.text
            else:
                for field, value in ex("hostile", "html_payload_fields").items():
                    shown = value[:12]
                    assert shown in text, (field, shown)
                assert ex("hostile", "added_titles_seen") and ex("hostile",
                                                                 "slipped_titles_seen")


make("test_tc_7454_hostile_literal_markup", _literal, "markup",
     doc="""TC-7454 (LLR-5981.4/1): the hostile project at the three sizes → the name's
     `[b]Hostil[/b]` and the roadblocks' `[red]rojo[/red]` painted literally where they are
     painted (the head `hostile.frames.<size>.head`, the first roadblock row `.first`), every
     `Hos` after a literal `[b]`. NC `Static.update(<str>)`: `[b]` parsed or `MarkupError`:
     RED.""")
make("test_tc_7454_hostile_literal_click_action", _literal, "click",
     doc="""TC-7454 (LLR-5981.4/2): the name holds `[@click=quit]x`: a click on every painted
     cell of the head runs no action (the app does not quit). NC markup on: a click quits:
     RED.""")
make("test_tc_7454_hostile_literal_emoji_code", _literal, "emoji",
     doc="""TC-7454 (LLR-5981.4/3): `:smile:` never becomes an emoji: no `😄`, every painted
     character one cell. NC emoji codes on: a 2-cell `😄`: RED.""")
make("test_tc_7454_hostile_literal_control_bytes", _literal, "control",
     doc="""TC-7454 (LLR-5981.4/4): no ESC or BEL byte reaches any strip (the stored ESC
     `[31m` and BEL are removed by the plain line). NC the raw name: ESC in a strip: RED.""")
make("test_tc_7454_hostile_html_text_literal", _literal, "html",
     doc="""TC-7454 (LLR-5981.4/5): the HTML payloads of `hostile.html_payload_fields` (project,
     stage, roadblock, owner, an added and a slipped task title) are painted literally (their
     first 12 characters as stored, no entity escaping). NC escape them: `&lt;img`: RED.""")


async def test_tc_7455_head_name_cut(tmp_path, monkeypatch):
    """TC-7455 (LLR-5981.5/1): the hostile name cut to 40 cells with `…` in the head
    (`hostile.name_head_cut` in `hostile.frames.196x62.head`). NC no cut: RED."""
    s = await _hostile_scene(tmp_path, monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-big")
        head = rows(s.app)[0]
        assert ex("hostile", "name_head_cut") in head
        assert head.rstrip() == ex("hostile", "frames", "196x62", "head")
        assert cell_len(ex("hostile", "name_head_cut")) == C["head_name"]


async def _label_cut(tmp_path, monkeypatch, size):
    s = await _hostile_scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-big")
        body = await fx.painted_body(pilot, s.app, size)
        rb = fx.section_rows(body, "roadblocks")
        assert rb[1].rstrip() == ex("hostile", "frames", size, "first")


make("test_tc_7455_label_cut_196x62", _label_cut, "196x62",
     doc="""TC-7455 (LLR-5981.5/2): the first roadblock label cut with `…` at 196×62
     (`hostile.frames.196x62.first`, `Bloqueo 0 [red]rojo[/r…`). NC no cut: RED.""")
make("test_tc_7455_label_cut_80x24", _label_cut, "80x24",
     doc="""TC-7455 (LLR-5981.5/3): the same at 80×24 (`hostile.frames.80x24.first`).""")


# =========================================================================== #
# HLR-5982 — the postmortem's keys (TC-7456..TC-7463, TC-7490..TC-7492)
# =========================================================================== #
async def test_at_5982_the_keys(tmp_path, monkeypatch):
    """AT-5982 (HLR-5982): on Acme at 194×29 `tab` jumps to the added section, `j`, `pgdn`
    scroll, `?` lists the keys and closes, `H` writes the report and `o` opens it, `A` does
    nothing, `esc` returns to the kanban with its focus. NC leave the seat open: `A` opens the
    agenda over it: RED."""
    s = scene(tmp_path, monkeypatch, "194x29")
    app = s.app
    opened: list = []
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "194x29")
        await press(pilot, *["tab"] * 4)
        assert_window(app, f, "194x29", f["anchors"]["added"])
        await press(pilot, "j")
        assert_window(app, f, "194x29", f["anchors"]["added"] + 1)
        await press(pilot, "question_mark")
        want_keys = [ln.replace("scrolls the body a row or a page (the mouse wheel too)",
                                "scrolls a row or a page (mouse wheel too)")
                     for ln in ex("keys_window")]
        assert keys_text(app) == want_keys
        await press(pilot, "question_mark")
        assert on_pm(app)
        app._report_clock = lambda: 100.0
        app._open_report = lambda path: opened.append(path)
        await press(pilot, "H")
        await settle(pilot, 4)
        await press(pilot, "o")
        assert len(opened) == 1
        await press(pilot, "A")
        assert on_pm(app) and len(app.screen_stack) == 2
        await press(pilot, "escape")
        assert stack(app) == ["Screen"] and app.focused_project_id == "p-acme"


async def test_tc_7456_esc_back_to_the_kanban(tmp_path, monkeypatch):
    """TC-7456 (LLR-5982.1/1): from the kanban (Acme focused) `esc` → the kanban, its focus
    and selection unchanged. NC `esc` also leaves the focus: the focus is off: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        before = (app.view_mode, app.focused_project_id, app.selected_task_id)
        await press(pilot, "escape")
        assert stack(app) == ["Screen"]
        assert (app.view_mode, app.focused_project_id, app.selected_task_id) == before


async def test_tc_7456_esc_back_to_the_list(tmp_path, monkeypatch):
    """TC-7456 (LLR-5982.1/2): from `P`'s list `esc` → the list (LLR-5971.1)."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    pmv("PostmortemView")
    async with s.run() as pilot:
        await s.boot(pilot)
        await open_list(pilot, app)
        await press(pilot, "r")
        assert on_pm(app)
        await press(pilot, "escape")
        assert stack(app) == ["Screen", "ProjectPicker"]


async def _tab(tmp_path, monkeypatch, pid, keys, target):
    s = scene(tmp_path, monkeypatch, "194x29")
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        f = frame(pid, "194x29")
        await press(pilot, *keys)
        want = 0 if target is None else min(f["anchors"][target], f["max_scroll"])
        assert_window(app, f, "194x29", want)
        assert fx.offset(app) == want
        if target is not None:
            title = "── " + C["titles"][target]
            assert any(r.startswith(title) for r in window(app, "194x29")), target


make("test_tc_7457_tab_reaches_added", _tab, "p-acme", ["tab"] * 4, "added",
     doc="""TC-7457 (LLR-5982.2/1): Acme at 194×29, `tab` ×4 → the offset `anchors.added`, the
     body's top row `body[anchors.added]`. NC six stops (BY OWNER skipped): DATE SLIPS: RED.""")
make("test_tc_7457_tab_reaches_date_slips_clamped", _tab, "p-acme", ["tab"] * 5, "slips",
     doc="""TC-7457 (LLR-5982.2/2): `tab` ×5 → the offset `min(anchors.slips, max_scroll)`,
     the DATE SLIPS rule on screen.""")
make("test_tc_7457_shift_tab_wraps_to_the_end", _tab, "p-initech", ["shift+tab"], "phases",
     doc="""TC-7457 (LLR-5982.2/3): Initech at 194×29, `⇧tab` from the top → the offset
     `max_scroll`, the PHASE LEAD TIMES rule on screen. NC no wrap: offset 0: RED.""")
make("test_tc_7457_tab_wraps_to_the_top", _tab, "p-acme", ["tab"] * 7, None,
     doc="""TC-7457 (LLR-5982.2/4): `tab` ×7 → back to offset 0 (seven stops).
     NC six stops: offset not 0: RED.""")


async def _scroll(tmp_path, monkeypatch, case):
    s = scene(tmp_path, monkeypatch, "194x29")
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "194x29")
        page = max(1, f["body_rows"] - 2)
        if case == "j":
            await press(pilot, "j")
            want = 1
        elif case == "k":
            await press(pilot, "j", "k")
            want = 0
        elif case == "pgdn":
            await press(pilot, "pagedown")
            want = page
        elif case == "pgup":
            await press(pilot, "pagedown", "pageup")
            want = 0
        else:
            await press(pilot, *["pagedown"] * 3)
            assert fx.offset(app) == f["max_scroll"]
            await press(pilot, "j", "down")
            want = f["max_scroll"]
        assert fx.offset(app) == want
        assert_window(app, f, "194x29", want)


make("test_tc_7458_j_scrolls_one", _scroll, "j",
     doc="""TC-7458 (LLR-5982.3/1): `j` → offset 1. NC no binding: 0: RED.""")
make("test_tc_7458_k_scrolls_back", _scroll, "k",
     doc="""TC-7458 (LLR-5982.3/2): `j` then `k` → 0.""")
make("test_tc_7458_pgdn", _scroll, "pgdn",
     doc="""TC-7458 (LLR-5982.3/3): `pgdn` → the body's rows less 2 (20 at 194×29).
     NC a whole page: 22: RED.""")
make("test_tc_7458_pgup", _scroll, "pgup",
     doc="""TC-7458 (LLR-5982.3/4): `pgdn` then `pgup` → 0.""")
make("test_tc_7458_j_at_the_end", _scroll, "end",
     doc="""TC-7458 (LLR-5982.3/5): at the end `j` (and `↓`) keep `max_scroll`.""")


async def test_tc_7459_wheel_scrolls_the_body_only(tmp_path, monkeypatch):
    """TC-7459 (LLR-5982.4/1): one wheel-down over the body at 194×29 → the offset grows by
    Textual's wheel step (`App.scroll_sensitivity_y`, read from the app), rows 1–4 unchanged.
    NC one static for the whole screen: the head scrolls away: RED."""
    from textual import events
    s = scene(tmp_path, monkeypatch, "194x29")
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", "194x29")
        pinned = rows(app)[:fx.PINNED]
        await pilot._post_mouse_events([events.MouseScrollDown], offset=(5, fx.PINNED + 3))
        await settle(pilot, 4)
        step = int(app.scroll_sensitivity_y)
        assert fx.offset(app) == step
        assert rows(app)[:fx.PINNED] == pinned
        assert_window(app, f, "194x29", step)


def report_name(app, pid="p-acme") -> str:
    from taskboard import report_html
    name = app.board.project_by_id(pid).name
    return report_html.report_name("workspace", TODAY, report_html.slug(fx.DEV_NAME),
                                   report_html.slug(name))


async def _report(tmp_path, monkeypatch, check):
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        app._report_clock = lambda: 500.0
        n = len(fx.notes(app))
        await press(pilot, "H")
        await settle(pilot, 4)
        folder = s.built.open.parent / "reports"
        files = sorted(p.name for p in folder.iterdir()) if folder.exists() else []
        name = report_name(app)
        if check == "file":
            assert files == [name]
        elif check == "toast":
            msgs = [m for m, _t, _s, _mk in notes_since(app, n)]
            assert len(msgs) == 1 and name in msgs[0] and "o opens it (10 s)" in msgs[0]
        else:
            assert app._report_offer == (folder / name, 510.0)
        assert on_pm(app)


make("test_tc_7490_h_writes_the_project_report", _report, "file",
     doc="""TC-7490 (LLR-5982.5/1): `H` on Acme's postmortem → exactly one file,
     `workspace-<board slug>-portal-acme-2026-12-18.html` (`report_html.report_name`), in the
     board's `reports/`. NC write the deck too: two files: RED.""")
make("test_tc_7490_h_toast", _report, "toast",
     doc="""TC-7490 (LLR-5982.5/2): the shipped write toast names it and says `o opens it
     (10 s)`. NC no toast: RED.""")
make("test_tc_7490_h_sets_the_offer", _report, "offer",
     doc="""TC-7490 (LLR-5982.5/3): `_report_offer` holds its path and the report clock + 10.
     NC no offer: `o` opens nothing: RED.""")


async def _open_offer(tmp_path, monkeypatch, later):
    s = scene(tmp_path, monkeypatch)
    app = s.app
    opened: list = []
    clock = [500.0]
    async with s.run() as pilot:
        await boot_open(s, pilot)
        app._report_clock = lambda: clock[0]
        app._open_report = lambda path: opened.append(path)
        await press(pilot, "H")
        await settle(pilot, 4)
        clock[0] += later
        await press(pilot, "o")
        want = [s.built.open.parent / "reports" / report_name(app)] if later < 10 else []
        assert opened == want
        assert app._report_offer is None
        assert on_pm(app)


make("test_tc_7461_o_opens_the_report", _open_offer, 3.0,
     doc="""TC-7461 (LLR-5982.6/1): `H`, then `o` 3 s later → the shipped opener called once
     with the path, the offer cleared. NC `o` unbound: nothing opens: RED.""")
make("test_tc_7461_o_after_the_offer_does_nothing", _open_offer, 11.0,
     doc="""TC-7461 (LLR-5982.6/2): `o` 11 s later → the opener not called.
     NC no deadline: it opens: RED.""")


async def test_tc_7462_write_failure_notice_no_offer(tmp_path, monkeypatch):
    """TC-7462 (LLR-5982.7/1): `write_reports` raising `PermissionError` → the shipped notice
    `Report not (fully) written: <error>`, `_report_offer` None, the postmortem on top.
    NC set the offer anyway: RED."""
    from taskboard import report_html
    s = scene(tmp_path, monkeypatch)
    app = s.app
    err = PermissionError("denied")

    def boom(*_a, **_k):
        raise err
    async with s.run() as pilot:
        await boot_open(s, pilot)
        fx.patch_everywhere(monkeypatch, report_html.write_reports, boom)
        n = len(fx.notes(app))
        await press(pilot, "H")
        await settle(pilot, 4)
        msgs = [m for m, _t, _s, _mk in notes_since(app, n)]
        assert msgs == [f"Report not (fully) written: {err}"]
        assert app._report_offer is None and on_pm(app)


async def test_tc_7462_a_lone_surrogate_notice_no_offer_no_file(tmp_path, monkeypatch):
    """TC-7462 (LLR-5982.7/2, E5-B9-10): the board file holds a lone surrogate in one of
    Acme's task notes (a hand-edited `board.json`: `\\ud800`, JSON-escaped; `Board.load` keeps
    it) → `H` on Acme's postmortem shows one notice `Report not (fully) written: <error>`
    naming the `UnicodeEncodeError`, sets no offer, writes no file into the board's `reports/`,
    and the app runs with the postmortem on top. NC catch `OSError` only: the
    `UnicodeEncodeError` leaves the action and ends the app: RED."""
    import json
    from pathlib import Path
    s = scene(tmp_path, monkeypatch)
    path = Path(s.built.open)
    data = json.loads(path.read_text(encoding="utf-8"))
    task = next(t for t in data["tasks"] if t["project_id"] == "p-acme")
    task["notes"] = "una nota \ud800 rota"
    path.write_text(json.dumps(data), encoding="ascii")
    s.app = app = fx.make_app(s.built)
    assert "\ud800" in app.board.task_by_id(task["id"]).notes
    async with s.run() as pilot:
        await boot_open(s, pilot)
        n = len(fx.notes(app))
        await press(pilot, "H")
        await settle(pilot, 4)
        msgs = [m for m, _t, _s, _mk in notes_since(app, n)]
        assert len(msgs) == 1 and msgs[0].startswith("Report not (fully) written: ")
        assert "surrogate" in msgs[0]
        assert app._report_offer is None and app.is_running and on_pm(app)
        assert list((path.parent / "reports").glob("*")) == []


async def _held(tmp_path, monkeypatch, spec):
    s = scene(tmp_path, monkeypatch)
    app = s.app
    exits = fx.keep_running(monkeypatch, app)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        before = fx.state(app)
        painted = rows(app)
        n = len(fx.notes(app))
        for key in fx.held_keys(spec):
            await press(pilot, key)
            await settle(pilot, 2)
            assert fx.state(app) == before, (spec, key)
            assert notes_since(app, n) == [], (spec, key)
            assert on_pm(app) and pm_of(app) == "p-acme", (spec, key)
            now = rows(app)
            assert now[:-3] == painted[:-3] and now[-1] == painted[-1], (spec, key)
        assert exits == []


@pytest.mark.parametrize("spec", [h["keys"] for h in SEAT["held_keys"]],
                         ids=[h["action"] for h in SEAT["held_keys"]])
async def test_tc_7463_every_held_seat_key_does_nothing(tmp_path, monkeypatch, spec):
    """TC-7463 (LLR-5982.8/1, R-E3-B9-20): on Acme's postmortem each key of `seat.held_keys`
    (68 rows: every seat row's keys but `q`, `ctrl+p` and the postmortem's own), pressed as the
    terminals send it → no seat action runs: the stack, the view, the kanban's sort, group and
    focus, the selection, the board unchanged, no notice, the screen unchanged.
    NC leave the postmortem out of `check_action`'s early clause: `A` opens the agenda: RED."""
    assert len(SEAT["held_keys"]) == 68
    await _held(tmp_path, monkeypatch, spec)


for _spec, _n in (("A", "A"), ("at", "at"), ("percent_sign", "percent"), ("N", "N"),
                  ("n", "n")):
    assert any(h["keys"] == _spec for h in SEAT["held_named"])
    make(f"test_tc_7463_seat_held_{_n}", _held, _spec,
         doc=f"""TC-7463 (LLR-5982.8, `seat.held_named`): `{_spec}` over the postmortem →
         nothing (no screen pushed over it, no notice). NC the five screen actions allowed
         over a non-modal screen: it opens over the postmortem: RED.""")


async def test_tc_7463_q_quits(tmp_path, monkeypatch):
    """TC-7463 (LLR-5982.8/7): `q` on the postmortem quits as on the board (no draft waits:
    the app exits). NC hold `q` too: no exit: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    exits = fx.keep_running(monkeypatch, app)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        await press(pilot, "q")
        await settle(pilot, 3)
        assert len(exits) == 1


async def test_tc_7463_palette_refuses_over_the_postmortem(tmp_path, monkeypatch):
    """TC-7463 (LLR-5982.8/8): `ctrl+p` opens the palette over the postmortem; its rows `A`,
    `n` and `r` refuse with R0a's `refuse_screen` (`r`: `seat.palette_refuse_screen`), titled
    `Palette`, and the postmortem stays. NC run them: the agenda opens over it: RED."""
    from taskboard.app import PALETTE_TITLE
    from taskboard.keymap import refuse_screen
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        assert refuse_screen(seat_key("postmortem")) == SEAT["palette_refuse_screen"]
        for action in ("agenda_all", "capture", "postmortem"):
            k = seat_key(action)
            n = len(fx.notes(app))
            await choose(pilot, seat_display(action), k.label)
            assert notes_since(app, n) == [note(refuse_screen(k), PALETTE_TITLE)], action
            assert on_pm(app) and len(app.screen_stack) == 2, (action, stack(app))


async def test_tc_7463_palette_names_the_postmortems_own_keys(tmp_path, monkeypatch):
    """TC-7463 (LLR-5982.8/9): over the postmortem the palette's `H`, `o` and `?` rows refuse
    with exactly `seat.palette_own.<action>` («On the postmortem, H writes this project's
    report.» …). NC `refuse_screen` for them: «… esc leaves this screen first.»: RED."""
    from taskboard.app import PALETTE_TITLE
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot)
        for action, text in SEAT["palette_own"].items():
            n = len(fx.notes(app))
            await choose(pilot, seat_display(action), seat_key(action).label)
            assert notes_since(app, n) == [note(text, PALETTE_TITLE)], action
            assert on_pm(app) and len(app.screen_stack) == 2, (action, stack(app))


def keys_text(app) -> list[str]:
    """The `?` window's text: every Static of the window on top, line by line."""
    from textual.widgets import Static
    lines = []
    for w in app.screen.query(Static):
        lines += fx.plain(w.render()).split("\n")
    return [ln.rstrip() for ln in lines if ln.strip()]


async def _keys(tmp_path, monkeypatch, size, case):
    s = scene(tmp_path, monkeypatch, size)
    app = s.app
    exits = fx.keep_running(monkeypatch, app)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        f = frame("p-acme", size)
        k = min(2, f["max_scroll"])            # Acme fits 196×62 whole: no scroll there
        await press(pilot, *["j"] * k)
        assert fx.offset(app) == k
        await press(pilot, "question_mark")
        await settle(pilot, 3)
        assert not on_pm(app) and isinstance(app.screen_stack[-2], fx.view_class())
        want_keys = [ln.replace("scrolls the body a row or a page (the mouse wheel too)",
                                "scrolls a row or a page (mouse wheel too)").rstrip()
                     for ln in ex("keys_window")]
        assert keys_text(app) == want_keys
        if case == "open":
            return
        closers = ["question_mark"] if case == "again" else ["escape", "q"]
        for i, key in enumerate(closers):
            if i:                           # open the window again for the next closer
                await press(pilot, "question_mark")
                assert not on_pm(app)
            await press(pilot, key)
            await settle(pilot, 3)
            assert on_pm(app), key
            assert fx.offset(app) == k
            assert_window(app, f, size, k)
        assert exits == []


make("test_tc_7492_question_mark_shows_the_keys_196x62", _keys, "196x62", "open",
     doc="""TC-7492 (LLR-5982.9/1): `?` on Acme's postmortem at 196×62 → a window whose text
     equals `keys_window` (one line per row of `constants.pm_keys`, `o` and `?` included), the
     postmortem under it. NC a hand-written window without the `o` row: RED.""")
make("test_tc_7492_question_mark_shows_the_keys_80x24", _keys, "80x24", "open",
     doc="""TC-7492 (LLR-5982.9/2): the same at 80×24.""")
make("test_tc_7492_question_mark_closes_the_window", _keys, "194x29", "again",
     doc="""TC-7492 (LLR-5982.9/3): at 194×29, scrolled 2 rows, `?` again → the postmortem on
     top, its scroll offset (2) kept. NC `?` reaches the seat's legend: RED.""")
make("test_tc_7492_esc_and_q_close_the_window", _keys, "194x29", "close",
     doc="""TC-7492 (LLR-5982.9/4): `esc`, and `q`, each close the window back to the
     postmortem the same way (the scroll kept; `q` does not quit there).
     NC `q` quits from the window: RED.""")


# =========================================================================== #
# HLR-5983 — cost, the date change, colour (TC-7464..TC-7468)
# =========================================================================== #
async def test_at_5983_cost_date_colour(tmp_path, monkeypatch):
    """AT-5983 (HLR-5983): Initech open; a resize repaints with no read and no compile; the
    clock moved to Sat Dec 19 and one `_tick` compiles again (`numbers to Sat Dec 19`); the
    accent only on today's marks; Acme's `┅` in `soon`. NC compile on every repaint: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    calls = fx.engine(monkeypatch)
    reads = fx.reads(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        c0, r0 = len(calls), len(fx.every_kind_reads(reads))
        await resize(pilot, "80x24")
        await resize(pilot, "196x62")
        assert (len(calls), len(fx.every_kind_reads(reads))) == (c0, r0)
        assert_accent_only_today(app, "p-initech", "196x62")
        new = TODAY + ONE
        s.clock.today = new
        s.clock.now = datetime(new.year, new.month, new.day, 0, 0, 1)
        app._tick()
        await settle(pilot, 4)
        assert fill(COPY["head_open"], day=ddd(new)) in rows(app)[0]
        # Re-baselined (inc12C, B9-8 / LLR-6224.1 amending LLR-5983.3): date change
        # recompiles fresh (+1 compile) reusing cached history when file stat is unchanged.
        assert (len(calls), len(fx.every_kind_reads(reads))) == (c0 + 1, r0)


async def test_tc_7464_open_within_bound(tmp_path, monkeypatch):
    """TC-7464 (LLR-5983.1/1, /2 on windows-latest): the big board (R2's 2,000 tasks and
    50,000 records, plus 1,000 roadblocks): `r` → the postmortem read, compiled and painted
    within `perf.open_seconds` (1 s): warm-up, best of 5, GC paused, a `TIMING` line.
    NC paint every roadblock row: over the bound: RED."""
    pmv("PostmortemView")
    s = Scene(tmp_path, monkeypatch, built=fx.build_big(tmp_path / "big"))
    app = s.app
    async with s.run() as pilot:
        await s.boot(pilot)
        await select(pilot, app, None)
        await fx.focus(pilot, app, "p-perf")

        name = app.board.project_by_id("p-perf").name

        async def one():                    # `r` → the postmortem read, compiled, painted
            await pilot.press("r")
            while not on_pm(app):
                await pilot.pause()
            await settle(pilot, 1)
            assert name in rows(app)[0]
        await one()                         # the warm-up (its close is not timed)
        await press(pilot, "escape")
        import gc
        import time
        times = []
        gc.collect()
        gc.disable()
        try:
            for _ in range(plan_fixture.RUNS):
                t0 = time.perf_counter()
                await one()
                times.append(time.perf_counter() - t0)
                await press(pilot, "escape")
        finally:
            gc.enable()
        plan_fixture.assert_within("TC-7464 postmortem open (big board)",
                                   ex("perf", "open_seconds"), min(times), times)


async def test_tc_7465_resize_repaint_within_bound(tmp_path, monkeypatch):
    """TC-7465 (LLR-5983.2/1): the big board's postmortem resized 196×62 → 80×24 → 196×62:
    each repaint — the view's own `_paint` on that resize (graph `on_resize → _paint`) and one
    full render of its screen (`render_strips`) — within `perf.paint_seconds` (150 ms), best of
    5 after a warm-up, GC paused, a `TIMING` line each; no read, no compile. The pilot's own
    resize round trip (about 100–170 ms on the kanban alone, measured at E4) and the screens
    under it are not the postmortem's repaint, so they are left out (P2's `timed_preview`
    rule). NC compile on every repaint: over the bound, and the compile spy counts: RED."""
    import gc
    import time
    View = pmv("PostmortemView")
    spent: list = []
    real_paint = View._paint

    def timed_paint(self, *a, **kw):
        t0 = time.perf_counter()
        try:
            return real_paint(self, *a, **kw)
        finally:
            spent.append(time.perf_counter() - t0)
    monkeypatch.setattr(View, "_paint", timed_paint)
    s = Scene(tmp_path, monkeypatch, built=fx.build_big(tmp_path / "big"))
    app = s.app
    calls = fx.engine(monkeypatch)
    reads = fx.reads(monkeypatch)
    async with s.run() as pilot:
        await s.boot(pilot)
        await select(pilot, app, None)
        await fx.focus(pilot, app, "p-perf")
        await press(pilot, "r")
        await settle(pilot, 3)
        assert on_pm(app)
        c0, r0 = len(calls), len(fx.every_kind_reads(reads))
        for target in ("80x24", "196x62"):
            await resize(pilot, target)          # warm-up
        for target in ("80x24", "196x62"):
            back = "196x62" if target == "80x24" else "80x24"
            times = []
            gc.collect()
            gc.disable()
            try:
                for _ in range(plan_fixture.RUNS):
                    await resize(pilot, back)
                    spent.clear()
                    await resize(pilot, target)
                    assert spent, "no repaint ran on the resize"
                    t0 = time.perf_counter()
                    app.screen._compositor.render_strips(app.screen.size)
                    times.append(sum(spent) + time.perf_counter() - t0)
            finally:
                gc.enable()
            plan_fixture.assert_within(f"TC-7465 postmortem repaint to {target} (big board)",
                                       ex("perf", "paint_seconds"), min(times), times)
        assert (len(calls), len(fx.every_kind_reads(reads))) == (c0, r0)


async def test_tc_7465_repaint_reads_and_compiles_nothing(tmp_path, monkeypatch):
    """TC-7465 (LLR-5983.2/2): Acme's postmortem resized 196×62 → 80×24 → 196×62 → the read
    and compile spies unchanged after the opening, the 196×62 frame painted again.
    NC compile on every repaint: the compile spy counts 2: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    calls = fx.engine(monkeypatch)
    reads = fx.reads(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot)
        c0, r0 = len(calls), len(fx.every_kind_reads(reads))
        assert c0 == 1
        await resize(pilot, "80x24")
        assert_pinned(app, frame("p-acme", "80x24"))
        await resize(pilot, "196x62")
        assert_pinned(app, frame("p-acme", "196x62"))
        assert (len(calls), len(fx.every_kind_reads(reads))) == (c0, r0)


async def test_tc_7466_date_change_compiles_again(tmp_path, monkeypatch):
    """TC-7466 (LLR-5983.3/1): Initech open, the clock moved to Sat Dec 19 and one `_tick` →
    the head reads `numbers to Sat Dec 19`; one more read and one more compile, with the new
    day. NC leave the postmortem out of `_tick`'s date loop: `Fri Dec 18` stays: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    calls = fx.engine(monkeypatch)
    reads = fx.reads(monkeypatch)
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        c0, r0 = len(calls), len(fx.every_kind_reads(reads))
        new = TODAY + ONE
        assert new.strftime("%A") == "Saturday"
        s.clock.today = new
        s.clock.now = datetime(new.year, new.month, new.day, 0, 0, 1)
        app._tick()
        await settle(pilot, 4)
        assert fill(COPY["head_open"], day=ddd(new)) in rows(app)[0]
        # Re-baselined (inc12C, B9-8 / LLR-6224.1 amending LLR-5983.3): date change
        # recompiles fresh (+1 compile) reusing cached history when file stat is unchanged.
        assert len(calls) == c0 + 1 and len(fx.every_kind_reads(reads)) == r0
        assert calls[-1][0]["today"] == new


async def test_tc_e5_b9_7_a_raising_recompile_keeps_the_postmortem(tmp_path, monkeypatch):
    """TC-E5-B9-7 (LLR-5983.6/1): Initech open; then the compilation raises `ValueError` and
    the date changes (Sat Dec 19, one `_tick`, a timer callback) → `_tick` returns, the app
    runs, the postmortem stays on top with its held compilation and day (the head still reads
    `numbers to Fri Dec 18`), and exactly one notice `copy_examples.refuse_failed_value`
    (opening's own refusal, LLR-5970.7) is shown. A second tick the same day adds none. NC
    recompile unguarded, as before E5-B9-7: the exception leaves `_tick` and ends the app at
    midnight: RED."""
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        await boot_open(s, pilot, "p-initech")
        head = rows(app)[0]
        assert fill(COPY["head_open"], day=ddd(TODAY)) in head
        calls = fx.engine(monkeypatch, raises=ValueError("broken"))
        n = len(fx.notes(app))
        new = TODAY + ONE
        s.clock.today = new
        s.clock.now = datetime(new.year, new.month, new.day, 0, 0, 1)
        app._tick()
        await settle(pilot, 4)
        app._tick()
        await settle(pilot, 2)
        assert len(calls) == 1 and calls[0][0]["today"] == new
        assert app.is_running and on_pm(app) and pm_of(app) == "p-initech"
        assert notes_since(app, n) == [note(ex("copy_examples", "refuse_failed_value"))]
        assert rows(app)[0] == head
        assert app.screen.today == TODAY


def assert_accent_only_today(app, pid, size):
    """Every accent cell of the painted postmortem (rows 1–4, the body, the key line) is on
    `accent_roles`: the ruler's `today <Ddd Mon D>` label (left of the field), the shipped
    ruler's today marks (`views.gantt_ruler_texts` on the frame's axis), or the ground's today
    column on a body row."""
    f = frame(pid, size)
    cols = f["cols"]
    x0 = fx.field_x0(cols)
    ax = fx.frame_axis(pid, size)
    month, dayrow = views.gantt_ruler_texts(ax, TODAY, {})
    ruler_ok = {2: {x0 + x for x in fx.accent_cells_of(month)},
                3: {x0 + x for x in fx.accent_cells_of(dayrow)}}
    today_x = x0 + ax.tc if 0 <= ax.tc < ax.w else None
    W, H = fx.ALL_SIZES[size]
    accent = views.HEX["accent"].lower()
    g = fx.grid(app)
    bad = []
    for y, row in enumerate(g):
        if y in (H - 3, H - 2):
            continue                        # the shipped clock row and status row
        for x, cell in enumerate(row):
            if fx.fg(cell[1]) != accent:
                continue
            if y == 2 and x < x0:
                continue                    # `today <Ddd Mon D>`
            if y in ruler_ok and x in ruler_ok[y]:
                continue
            if fx.PINNED <= y < fx.PINNED + fx.body_n(size) and x == today_x:
                continue
            bad.append((y, x, cell[0]))
    assert bad == [], bad
    label = f"today {ddd(TODAY)}"
    row2 = fx.text_of(g[2], 0, x0)
    i = row2.index(label)
    assert all(fx.fg(g[2][x][1]) == accent for x in range(i, i + len(label)))


async def _accent(tmp_path, monkeypatch, pid, size):
    s = scene(tmp_path, monkeypatch, size)
    async with s.run() as pilot:
        await boot_open(s, pilot, pid)
        assert_accent_only_today(s.app, pid, size)


for _pid in ("p-acme", "p-initech"):
    for _size in SIZE3:
        make(f"test_tc_7467_accent_only_today_{_pid.replace('-', '_')}_{_size}", _accent,
             _pid, _size, doc=f"""TC-7467 (LLR-5983.4): `{_pid}` at {_size} → every accent
             cell is the ruler's today label, the shipped ruler's today mark or the ground's
             today column (`accent_roles`). NC the approved shot's accent `+` and lead row: an
             accent run on an ADDED row: RED.""")


def field_cells(app, i: int, cols: dict) -> list:
    x0 = fx.field_x0(cols)
    return fx.grid(app)[fx.PINNED + i][x0:x0 + cols["field"]]


async def _tone(tmp_path, monkeypatch, mark):
    pid = "p-app" if mark == "legend_plan_stored" else "p-acme"
    s = scene(tmp_path, monkeypatch)
    app = s.app
    async with s.run() as pilot:
        if mark == "picker_chip":
            await s.boot(pilot)
            await open_list(pilot, app, None)
            line = ex("picker", "lines", "p-app")
            g = fx.grid(app)
            ys = [k for k, r in enumerate(g) if line in fx.text_of(r)]
            assert len(ys) == 1, f"the line {line!r} is not painted"
            y = ys[0]
            x = fx.text_of(g[y]).index(line) + line.index("✓")
            assert g[y][x][0] == "✓"
            assert fx.fg(g[y][x][1]) == fx.tone_style(ex("tones", mark))[0]
            return
        await boot_open(s, pilot, pid)
        f = frame(pid, "196x62")
        cols = f["cols"]
        hue = views._stage_hue(app.board.project_by_id(pid))
        want = fx.tone_style(ex("tones", mark), hue)
        if mark in ("actual", "past"):
            glyph = "━" if mark == "actual" else "┅"
            cell = next(c for c in field_cells(app, 1, cols) if c[0] == glyph)
        elif mark in ("rb_opened", "rb_resolved"):
            glyph = "▲" if mark == "rb_opened" else "✓"
            cell = next(c for c in field_cells(app, f["anchors"]["roadblocks"] + 1, cols)
                        if c[0] == glyph)
        elif mark in ("slip_first", "slip_last"):
            cells = [c for c in field_cells(app, f["anchors"]["slips"] + 1, cols)
                     if c[0] in "◇◆"]
            cell = cells[0] if mark == "slip_first" else cells[-1]
            assert cell[0] == ("◇" if mark == "slip_first" else "◆")
        else:
            g = fx.grid(app)[1]
            text = fx.text_of(g)
            i = text.index(COPY["plan_stored"])
            styles = {fx.cell_style(c) for c in g[i:i + len(COPY["plan_stored"])]}
            assert styles == {want}
            return
        assert fx.cell_style(cell) == want, (mark, cell[0])


for _mark in ("actual", "past", "rb_opened", "rb_resolved", "slip_first", "slip_last",
              "legend_plan_stored", "picker_chip"):
    make(f"test_tc_7468_tone_{_mark}", _tone, _mark,
         doc=f"""TC-7468 (LLR-5983.5): the painted style of one `{_mark}` mark equals its tone
         `tones.{_mark}` (fg `HEX[<tone>]`, bold as the tone says).
         NC `┅` in the hue: the `past` mark in violet: RED.""")
