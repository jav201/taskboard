"""The `H` report's postmortem section and the «Closed projects» table (batch
2026-12-18-batch-02, incR3b · US-5907): HLR-5984..HLR-5986, HLR-5988, their LLRs, AT-5984..AT-5986,
AT-5988, TC-7469..TC-7482, TC-7487..TC-7489, TC-7460, TC-7493 (and R-E3-B9-22's call sites).

Layer: `report_html.extract` on R2's fixture board written to `tmp_path` (its history written by
R1's writer, R-E3-B9-11) and on R3a's hostile board; the written workspace file parsed with the
standard library's `html.parser` (R-E3-B9-21); the deck's bytes; the timed extractions; the app
(`H` on R3a's postmortem, the `H` menu, the presentation's `x`) and the CLI (`--report`) as the
routes that call `extract`. Every expected value is read from `incR3b/examples/examples.json`
(`R.EX`) or computed here from R2's real compilation; none is retyped.

RED on base: the extraction has no `postmortem` key, `extract` takes no `postmortem=` keyword,
`report_html` has no `section_html` / `closed_row_html`, the app has no `r`; each node fails in
its own body (`R.part_of`, `R.need`). The browser arms are in `test_postmortem_report_page.py`.
"""
from __future__ import annotations

import copy
import dataclasses
import json
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

import postmortem_fixture as PF
import postmortem_report_fixture as R
import pytest
import report_fixture as F
from plan_fixture import assert_within, timed
from test_report_html import TOP_KEYS

from taskboard import history, models, report_deck, report_html, report_workspace, views

EX = R.EX
HTML = EX["html"]
COPY = R.COPY
ACME, APP, GLOBEX, INITECH = (R.pkey(p) for p in ("p-acme", "p-app", "p-globex", "p-initech"))
CLOSED_KEYS = [r["project"] for r in R.CLOSED]
TOL = 0.75          # px: one SVG coordinate written with one decimal, and its rounding


@pytest.fixture
def board(tmp_path):
    """R2's fixture board «Desarrollo» and its 135 history lines (R1's writer)."""
    return R.fixture_board(tmp_path / "desarrollo")


def section(board, pid: str) -> tuple[str, R.Tree]:
    key = R.pkey(pid)
    html = R.project_part(R.extract([R.lane(board)], key), key)
    return html, R.parse(html)


def all_rows(board) -> dict:
    return {r["project"]: r["html"] for r in R.closed_rows(R.extract([R.lane(board)]))}


def row_cells(row_html: str) -> list[str]:
    trs = R.parse(row_html).root.find_all("tr")
    assert len(trs) == 1, f"{len(trs)} rows in one closed row's html"
    return R.cells(trs[0])


def compiled(board, pid: str):
    """R2's real compilation of `pid`, its records read by R1's reader (the oracle's input)."""
    records, _skipped = history.read(board.path, every_kind=True)
    return PF.compile_postmortem()(board, records, pid, models.board_calendar(board), R.TODAY)


def flat(pairs) -> list[str]:
    return [s for pair in pairs for s in pair]


def globex_closing_day_unknown(monkeypatch) -> None:
    """R2's compilation of Campaña Globex with its end found by no record (`end_basis` today),
    as the examples' `variants.basis_today_*` were built (E3-R3-3)."""
    def before(orig, args, kwargs):
        if R.compiled_pid(args, kwargs) == "p-globex":
            return dataclasses.replace(orig(*args, **kwargs), end_basis="today", end=R.TODAY)
        return None
    R.compile_spy(monkeypatch, before)


# =========================================================================== #
# HLR-5984 — the extraction carries the postmortem
# =========================================================================== #
def _cli(monkeypatch, path: Path, *args) -> list[Path]:
    from taskboard import __main__ as cli
    R.frozen_today(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["taskboard", "--board", str(path), "--report", *args])
    cli.main()
    return sorted((Path(path).parent / "reports").glob("*.html"))


def test_at_5984_extract_carries_the_part(tmp_path, monkeypatch, capsys):
    """AT-5984 (HLR-5984): `taskboard --report "Portal Acme"` on R2's board writes a workspace
    file whose data holds Acme's project part (its `<h2>` the examples'); `taskboard --report`
    writes the all-projects file whose part is the «Closed projects» rows, newest end first."""
    path = R.fixture_board(tmp_path / R.APP_BOARD_DIR).path
    name = R.closed_by_key(ACME)["name"]
    (one,) = _cli(monkeypatch, path, name, "--report-kind", "workspace")
    _, d = R.data_element(one.read_text(encoding="utf-8"))
    key = d["meta"]["scope"]["project"]
    assert key.endswith(":p-acme")
    html = R.project_part(d, key)
    assert html.startswith(EX["tc_7460"]["html_starts"])
    assert R.norm(R.parse(html).root.find_all("h2")[0].text()) == HTML["p-acme"]["h2"]
    one.unlink()
    (every,) = _cli(monkeypatch, path, "--report-kind", "workspace")
    _, d = R.data_element(every.read_text(encoding="utf-8"))
    assert [r["project"].split(":")[1] for r in R.closed_rows(d)] == \
        [k.split(":")[1] for k in CLOSED_KEYS]
    capsys.readouterr()


def test_tc_7469_key_always_present():
    """TC-7469 (LLR-5984.1): the shipped report fixture (no closed project with a stage) →
    `postmortem` is None and the top keys are TC-3101's plus `top_keys_added` (1/1)."""
    d = report_html.extract(F.lanes(), F.PEOPLE, F.MARKS, F.TODAY)
    assert R.part_of(d) is None
    assert set(d) == set(TOP_KEYS) | set(EX["top_keys_added"])
    assert set(EX["top_keys_added"]) == {"postmortem"}


def test_tc_7470_project_part_acme(board):
    """TC-7470 (LLR-5984.2/1): project `dev:p-acme` → `{"kind": "project", "project": key,
    "html": …}`, the `html` starting `tc_7460.html_starts`, its `<h2>` `html.p-acme.h2`."""
    d = R.extract([R.lane(board)], ACME)
    html = R.project_part(d, ACME)
    assert set(R.part_of(d)) == {"kind", "project", "html"}
    assert html.startswith(EX["tc_7460"]["html_starts"])
    assert R.norm(R.parse(html).root.find_all("h2")[0].text()) == HTML["p-acme"]["h2"]


def test_tc_7470_project_part_initech(board):
    """TC-7470 (LLR-5984.2/2): an open project's part → its `<h2>` `html.p-initech.h2`."""
    html, tree = section(board, "p-initech")
    assert html.startswith(EX["tc_7460"]["html_starts"])
    assert R.norm(tree.root.find_all("h2")[0].text()) == HTML["p-initech"]["h2"]


async def test_tc_7460_h_on_the_postmortem_writes_the_section(monkeypatch):
    """TC-7460 (LLR-5984.2/3, R3a's LLR-5982.5 joined with R3b): in the app on R2's board
    (registered as «Desarrollo», key `dev`, in a folder whose name holds a space and `ñ`),
    kanban, `F` until Portal Acme is focused, `r` opens R3a's postmortem, `H` writes exactly
    `tc_7460.file` beside the board in `reports/`; its data element's `postmortem` is Acme's
    project part (`html` starting `<h2>`, the `<h2>` `html.p-acme.h2`). `H` again overwrites the
    same file (one file, the report again)."""
    path = R.app_home()
    view = R.need("taskboard.postmortem_view", "PostmortemView")
    R.frozen_today(monkeypatch)
    name = EX["tc_7460"]["file"]
    app = R.open_app()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await R.enter_board(pilot)
        await R.press(pilot, "4")
        assert app.view_mode == "kanban"
        for _ in range(len(app.board.projects) + 1):
            if app.focused_project_id == "p-acme":
                break
            await R.press(pilot, "F")
        assert app.focused_project_id == "p-acme"
        await R.press(pilot, "r")
        assert isinstance(app.screen, view), app.screen
        await R.press(pilot, "H")
        assert R.reports(path) == [name]
        written = path.parent / "reports" / name
        first = written.read_text(encoding="utf-8")
        written.write_text("stale", encoding="utf-8")
        await R.press(pilot, "H")
        assert R.reports(path) == [name]
        again = written.read_text(encoding="utf-8")
    assert again != "stale"
    for raw in (first, again):
        _, d = R.data_element(raw)
        html = R.project_part(d, EX["tc_7460"]["project_key"])
        assert html.startswith(EX["tc_7460"]["html_starts"])
        assert R.norm(R.parse(html).root.find_all("h2")[0].text()) == HTML["p-acme"]["h2"]


def test_tc_7471_stageless_project_none(tmp_path):
    """TC-7471 (LLR-5984.3/1): a project with no stage → `postmortem` None."""
    b = R.fixture_board(tmp_path / "d", R.board_json(**{"p-acme": {"stages": []}}))
    assert models.project_stages(b.project_by_id("p-acme")) == ()
    d = R.extract([R.lane(b)], ACME)
    assert [p["key"] for p in d["projects"]] == [ACME]
    assert R.part_of(d) is None


def test_tc_7471_inbox_none(tmp_path):
    """TC-7471 (LLR-5984.3/2): the `<board>:inbox` key → `postmortem` None."""
    bj = R.board_json()
    loose = copy.deepcopy(bj["tasks"][0])
    loose.update(id="in1", project_id=None, title="Sin proyecto")
    bj["tasks"].append(loose)
    b = R.fixture_board(tmp_path / "d", bj)
    key = R.pkey("inbox")
    d = R.extract([R.lane(b)], key)
    assert [p["key"] for p in d["projects"]] == [key]
    assert R.part_of(d) is None


def test_tc_7472_closed_rows_keys_and_order(board):
    """TC-7472 (LLR-5984.4/1): all scope → three rows, keys `closed_projects[*].project` in
    that order, each `{"project", "html"}`."""
    rows = R.closed_rows(R.extract([R.lane(board)]))
    assert [r["project"] for r in rows] == CLOSED_KEYS
    assert all(set(r) == {"project", "html"} for r in rows)


def test_tc_7472_stageless_closed_project_has_no_row(board):
    """TC-7472 (LLR-5984.4/2, E3-R3-16): a completed project with no stage added → the same
    keys (`variants.stageless_completed_rows`)."""
    board.projects.append(models.Project(id="p-portal-globex", name="Portal Globex",
                                         status="completed", stages=[]))
    rows = R.closed_rows(R.extract([R.lane(board)]))
    assert [r["project"] for r in rows] == EX["variants"]["stageless_completed_rows"]


def test_tc_7472_no_closed_project_none(tmp_path):
    """TC-7472 (LLR-5984.4/3): a board with no closed project → `postmortem` None."""
    bj = R.board_json()
    bj["projects"] = [p for p in bj["projects"] if p["id"] == "p-initech"]
    bj["tasks"] = [t for t in bj["tasks"] if t["project_id"] == "p-initech"]
    b = R.fixture_board(tmp_path / "d", bj)
    assert [p.status for p in b.projects] == ["on_track"]
    assert R.part_of(R.extract([R.lane(b)])) is None


def test_tc_7472_archived_closed_project_has_a_row(board):
    """TC-7472 (LLR-5984.4/4): Portal Acme archived → its row is still there, its cells
    `closed_projects[0]` (NC: skip the archived ones)."""
    board.project_by_id("p-acme").archived = True
    rows = all_rows(board)
    assert list(rows) == CLOSED_KEYS
    assert row_cells(rows[ACME]) == R.closed_cells(R.closed_by_key(ACME))


def test_tc_7473_one_read_per_board(tmp_path, monkeypatch):
    """TC-7473 (LLR-5984.5/1): all scope over two boards that hold the three closed projects
    between them (R2's board less App móvil; and one holding App móvil and Sitio Initech, open),
    in folders whose names hold a space and `ñ` → 2 reads, each `history.read(<that board's
    path>, every_kind=True)`, and 3 compiles (NC: 3 reads)."""
    # integrator fix (R3 integration, test side): the threshold's «two boards with three closed
    # projects» puts a closed project on each board; the tester's second board held only the
    # open Sitio Initech, which LLR-5984.5's «at most once» does not require to be read
    def only(ids):
        bj = R.board_json()
        bj["projects"] = [p for p in bj["projects"] if p["id"] in ids]
        bj["tasks"] = [t for t in bj["tasks"] if t["project_id"] in ids]
        return bj
    ids = [p["id"] for p in R.board_json()["projects"]]
    a = R.fixture_board(tmp_path / R.APP_BOARD_DIR, only([i for i in ids if i != "p-app"]))
    b = R.fixture_board(tmp_path / "otro tablero", only(["p-app", "p-initech"]))
    reads = R.read_spy(monkeypatch)
    comps = R.compile_spy(monkeypatch)
    d = R.extract([R.lane(a), R.lane(b, key="b", name="Otro")])
    assert [r["project"] for r in R.closed_rows(d)] == \
        [k if k != APP else "b:p-app" for k in CLOSED_KEYS]
    assert len(reads) == 2, reads
    assert sorted(Path(args[0]) for args, _kw in reads) == sorted([Path(a.path), Path(b.path)])
    assert all(kw.get("every_kind", args[1] if len(args) > 1 else False) is True
               for args, kw in reads)
    assert sorted(R.compiled_pid(args, kw) for args, kw in comps) == \
        sorted(k.split(":")[1] for k in CLOSED_KEYS)


def test_tc_7473_today_passed(board, monkeypatch):
    """TC-7473 (LLR-5984.5/2): every compile receives the extraction's `today` (a day that is
    not the clock's), the records list R1's reader gives and `models.board_calendar(board)`."""
    day = R.TODAY + timedelta(days=1)
    comps = R.compile_spy(monkeypatch)
    R.closed_rows(R.extract([R.lane(board)], today=day))
    assert len(comps) == len(CLOSED_KEYS)
    cal = models.board_calendar(board)
    recs, _ = history.read(board.path, every_kind=True)
    for args, kw in comps:
        got = dict(zip(("board", "records", "project_id", "cal", "today"), args), **kw)
        assert got["today"] == day
        assert got["board"] is board
        assert isinstance(got["records"], list) and len(got["records"]) == len(recs)
        assert (got["cal"].holidays, got["cal"].weekend) == (cal.holidays, cal.weekend)


def test_tc_7473_no_write(board, tmp_path, monkeypatch):
    """TC-7473 (LLR-5984.5/3): a project and an all-projects extraction write no file: the
    write spies count 0 and the folder's files are unchanged."""
    before = R.tree_state(tmp_path)
    with monkeypatch.context() as mp:
        writes = R.WriteSpy(mp)
        writes.arm()
        dp = R.extract([R.lane(board)], ACME)
        da = R.extract([R.lane(board)])
    assert writes.writes == []
    assert R.tree_state(tmp_path) == before
    R.project_part(dp, ACME)
    assert len(R.closed_rows(da)) == len(CLOSED_KEYS)


def _raise_for_app(orig, args, kwargs):
    if R.compiled_pid(args, kwargs) == "p-app":
        raise ValueError("p-app")
    return None


def _failed_row_and_the_others(rows: dict) -> None:
    assert sorted(rows) == sorted(CLOSED_KEYS)
    assert row_cells(rows[APP])[0] == EX["copy_examples"]["refuse_failed_value"]
    for key in (ACME, GLOBEX):
        assert row_cells(rows[key]) == R.closed_cells(R.closed_by_key(key)), key


def test_tc_7474_raising_compile_row(board, monkeypatch):
    """TC-7474 (LLR-5984.6/1): the engine raising `ValueError` for App móvil only → its row
    reads `copy_examples.refuse_failed_value` in its first cell; the two others whole."""
    R.compile_spy(monkeypatch, _raise_for_app)
    _failed_row_and_the_others(all_rows(board))


def test_tc_7474_raising_row_builder(board, monkeypatch):
    """TC-7474 (LLR-5984.6/2): the row builder raising for App móvil only → the same (NC:
    guard the compile only — the raise kills the whole export)."""
    R.need("taskboard.report_html", "closed_row_html")

    def make(orig):
        def boom(pm, *a, **k):
            if pm.project_id == "p-app":
                raise ValueError("p-app")
            return orig(pm, *a, **k)
        return boom
    R.patch_everywhere(monkeypatch, "taskboard.report_html", "closed_row_html", make)
    _failed_row_and_the_others(all_rows(board))


def test_tc_7474_raising_section_builder(board, monkeypatch):
    """TC-7474 (LLR-5984.6/3): the section builder raising → the project part's `html` is the
    one paragraph `copy_examples.refuse_failed_value`."""
    R.need("taskboard.report_html", "section_html")

    def make(_orig):
        def boom(*a, **k):
            raise ValueError("section")
        return boom
    R.patch_everywhere(monkeypatch, "taskboard.report_html", "section_html", make)
    html, tree = section(board, "p-acme")
    assert [n.tag for n in tree.root.walk()] == ["p"]
    assert R.norm(tree.text()) == EX["copy_examples"]["refuse_failed_value"]


def test_tc_7493_no_part_no_read_all(board, monkeypatch):
    """TC-7493 (LLR-5984.7/1): all scope with `postmortem=False` → None, 0 reads, 0 compiles
    (NC: read the histories before looking at the flag)."""
    reads, comps = R.read_spy(monkeypatch), R.compile_spy(monkeypatch)
    d = R.extract([R.lane(board)], postmortem=False)
    assert R.part_of(d) is None
    assert (len(reads), len(comps)) == (0, 0)


def test_tc_7493_no_part_no_read_project(board, monkeypatch):
    """TC-7493 (LLR-5984.7/2): project scope with `postmortem=False` → None, 0 reads."""
    reads, comps = R.read_spy(monkeypatch), R.compile_spy(monkeypatch)
    d = R.extract([R.lane(board)], ACME, postmortem=False)
    assert R.part_of(d) is None
    assert (len(reads), len(comps)) == (0, 0)


def test_tc_7493_default_builds_the_part(board):
    """TC-7493 (LLR-5984.7/3): the default builds the parts, and equals `postmortem=True`."""
    for scope in (None, ACME):
        d = R.extract([R.lane(board)], scope)
        assert R.part_of(d) is not None
        assert R.extract([R.lane(board)], scope, postmortem=True) == d
    assert R.extract([R.lane(board)], ACME, postmortem=False) == \
        dict(R.extract([R.lane(board)], ACME), postmortem=None)


# ---- R-E3-B9-22: the callers of `extract` that write no workspace pass `postmortem=False` ----

def _extract_spy(monkeypatch) -> list:
    calls: list = []
    R.spy(monkeypatch, "taskboard.report_html", "extract", calls)
    return calls


async def _h_menu(monkeypatch, key: str):
    path = R.app_home()
    R.frozen_today(monkeypatch)
    calls = _extract_spy(monkeypatch)
    app = R.open_app()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await R.enter_board(pilot)
        await R.press(pilot, "H")
        assert type(app.screen).__name__ == "ReportExport"
        await R.press(pilot, key)
    return path, calls


async def test_tc_7493_call_site_h_deck_only(monkeypatch):
    """TC-7493 (LLR-5984.7, R-E3-B9-22, app.py `_on_report_chosen`): `H`, `c` (the deck only)
    calls `extract` with `postmortem=False`; the deck is written."""
    path, calls = await _h_menu(monkeypatch, "c")
    assert len(calls) == 1 and calls[0][1].get("postmortem", True) is False
    assert [n.split("-")[0] for n in R.reports(path)] == ["deck"]


async def test_tc_7493_call_site_h_workspace(monkeypatch):
    """TC-7493 (LLR-5984.7, R-E3-B9-22): `H`, `b` (the workspace) keeps the part: the call
    does not pass `postmortem=False` and the written file holds the three closed rows."""
    path, calls = await _h_menu(monkeypatch, "b")
    assert len(calls) == 1 and calls[0][1].get("postmortem", True) is True
    (name,) = R.reports(path)
    _, d = R.data_element((path.parent / "reports" / name).read_text(encoding="utf-8"))
    assert [r["project"] for r in R.closed_rows(d)] == CLOSED_KEYS


async def test_tc_7493_call_site_h_both(monkeypatch):
    """TC-7493 (LLR-5984.7, R-E3-B9-22): `H`, `a` (both) keeps the part for the workspace."""
    path, calls = await _h_menu(monkeypatch, "a")
    assert len(calls) == 1 and calls[0][1].get("postmortem", True) is True
    (name,) = [n for n in R.reports(path) if n.startswith("workspace-")]
    _, d = R.data_element((path.parent / "reports" / name).read_text(encoding="utf-8"))
    assert [r["project"] for r in R.closed_rows(d)] == CLOSED_KEYS


async def test_tc_7493_call_site_present_x(monkeypatch):
    """TC-7493 (LLR-5984.7, R-E3-B9-22, app.py `PresentScreen.action_export`): the
    presentation's `x` writes the deck only and calls `extract` with `postmortem=False`."""
    path = R.app_home()
    R.frozen_today(monkeypatch)
    calls = _extract_spy(monkeypatch)
    app = R.open_app()
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await R.enter_board(pilot)
        app.selected_task_id = "a03"
        await R.press(pilot, "R")
        assert type(app.screen).__name__ == "PresentScreen"
        await R.press(pilot, "x")
    assert len(calls) == 1 and calls[0][1].get("postmortem", True) is False
    assert R.reports(path) and all(n.startswith("present-") for n in R.reports(path))


def test_tc_7493_call_site_cli_deck(tmp_path, monkeypatch, capsys):
    """TC-7493 (LLR-5984.7, R-E3-B9-22, `__main__.py` `run_report`): `--report-kind deck`
    calls `extract` with `postmortem=False`."""
    path = R.fixture_board(tmp_path / R.APP_BOARD_DIR).path
    calls = _extract_spy(monkeypatch)
    written = _cli(monkeypatch, path, "--report-kind", "deck")
    assert [p.name.split("-")[0] for p in written] == ["deck"]
    assert len(calls) == 1 and calls[0][1].get("postmortem", True) is False
    capsys.readouterr()


def test_tc_7493_call_site_cli_workspace(tmp_path, monkeypatch, capsys):
    """TC-7493 (LLR-5984.7, R-E3-B9-22): `--report-kind workspace` and `both` keep the part."""
    path = R.fixture_board(tmp_path / R.APP_BOARD_DIR).path
    calls = _extract_spy(monkeypatch)
    for kind in ("workspace", "both"):
        for p in (Path(path).parent / "reports").glob("*.html"):
            p.unlink()
        written = _cli(monkeypatch, path, "--report-kind", kind)
        (ws,) = [p for p in written if p.name.startswith("workspace-")]
        _, d = R.data_element(ws.read_text(encoding="utf-8"))
        # integrator fix (R3 integration, test side): the CLI opens the board by its path, not
        # under the registry's key, so its lanes' key is `#0` (`__main__.run_report`); the rows
        # are compared by project, in order, as AT-5984's CLI arm does
        assert [r["project"].split(":")[1] for r in R.closed_rows(d)] == \
            [k.split(":")[1] for k in CLOSED_KEYS]
    assert len(calls) == 2 and all(kw.get("postmortem", True) is True for _a, kw in calls)
    capsys.readouterr()


# =========================================================================== #
# HLR-5985 — the section's HTML
# =========================================================================== #
def test_at_5985_the_section_html(board, tmp_path):
    """AT-5985 (HLR-5985): Acme's workspace file written to disk; its part's HTML, parsed with
    `html.parser`, holds the heading, the sub-line, the six tiles, the four tables, the chart
    and R2's note, every value the examples'."""
    raw = R.write_page(R.extract([R.lane(board)], ACME), tmp_path / "out").read_text(
        encoding="utf-8")
    _, d = R.data_element(raw)
    tree = R.parse(R.project_part(d, ACME))
    ex = HTML["p-acme"]
    assert R.norm(tree.root.find_all("h2")[0].text()) == ex["h2"]
    assert R.norm(tree.root.find_all("p")[0].text()) == ex["sub"]
    assert R.in_order(tree.root, flat(ex["tiles"]))
    for head, key in (("stage_head", "stage_rows"), ("rb_head", "rb_rows"),
                      ("slip_head", "slip_rows"), ("added_head", "added_rows")):
        assert R.table_rows(tree.root, COPY[head]) == R.as_cells(ex[key]), key
    assert len(tree.root.find_all("svg")) >= 1
    assert Counter(missing_notes(tree)) == Counter(ex["notes"])


def test_tc_7475_heading_closed(board):
    """TC-7475 (LLR-5985.1/1): Acme → `<h2>` `html.p-acme.h2`, then the paragraph
    `html.p-acme.sub`."""
    _html, tree = section(board, "p-acme")
    assert R.norm(tree.root.find_all("h2")[0].text()) == HTML["p-acme"]["h2"]
    assert R.norm(tree.root.find_all("p")[0].text()) == HTML["p-acme"]["sub"]


def test_tc_7475_heading_open(board):
    """TC-7475 (LLR-5985.1/2): Sitio Initech (open) → `html.p-initech.h2` and its sub-line."""
    _html, tree = section(board, "p-initech")
    assert R.norm(tree.root.find_all("h2")[0].text()) == HTML["p-initech"]["h2"]
    assert R.norm(tree.root.find_all("p")[0].text()) == HTML["p-initech"]["sub"]


def test_tc_7475_heading_last_activity(board):
    """TC-7475 (LLR-5985.1/3): App móvil, closed before the log began → `html.p-app.h2`
    (`completed — last activity …`; NC: ignore the end basis) and the no-plan sub-line."""
    _html, tree = section(board, "p-app")
    assert compiled(board, "p-app").end_basis == R.closed_by_key(APP)["end_basis"]
    assert R.norm(tree.root.find_all("h2")[0].text()) == HTML["p-app"]["h2"]
    assert R.norm(tree.root.find_all("p")[0].text()) == HTML["p-app"]["sub"]


def test_tc_7475_heading_closing_day_unknown(board, monkeypatch):
    """TC-7475 (LLR-5985.1/4): a closed project whose end only today gives →
    `variants.basis_today_h2` (`… — closing day unknown`)."""
    globex_closing_day_unknown(monkeypatch)
    _html, tree = section(board, "p-globex")
    assert R.norm(tree.root.find_all("h2")[0].text()) == EX["variants"]["basis_today_h2"]


def _tiles(board, pid):
    _html, tree = section(board, pid)
    assert R.in_order(tree.root, flat(HTML[pid]["tiles"])), HTML[pid]["tiles"]
    assert "None" not in tree.text()


def test_tc_7476_tiles_acme(board):
    """TC-7476 (LLR-5985.2/1): Acme's six tiles, values and labels `html.p-acme.tiles` in
    order."""
    _tiles(board, "p-acme")


def test_tc_7476_tiles_initech(board):
    """TC-7476 (LLR-5985.2/2): Initech's six tiles (`—` for no lead time)."""
    _tiles(board, "p-initech")


def test_tc_7476_tiles_app(board):
    """TC-7476 (LLR-5985.2/3): App móvil's six tiles."""
    _tiles(board, "p-app")


def test_tc_7476_not_started_tile_holds_no_none(board):
    """TC-7476 (LLR-5985.2/4, E3-R3-4): Initech with no started stage → the tiles
    `variants.unstarted_initech_tiles` (`not started` · `plan 29 wd`), and no `None` anywhere
    (`variants.unstarted_holds_none` false; NC: the E1 f-strings)."""
    p = board.project_by_id("p-initech")
    for s in p.stages:
        s["start"], s["closed"], s["state"] = None, None, "planned"
    p.start_date = None
    assert not EX["variants"]["unstarted_holds_none"]
    _html, tree = section(board, "p-initech")
    assert R.in_order(tree.root, flat(EX["variants"]["unstarted_initech_tiles"]))
    assert "None" not in tree.text()


# ---- the chart (LLR-5985.3): rows read off the SVG by their marks ------------------------------
def _style(node, prop: str) -> str:
    value = node.attrs.get(prop, "")
    for decl in node.attrs.get("style", "").split(";"):
        k, _, v = decl.partition(":")
        if k.strip() == prop:
            value = v
    return value.strip().lower()


def _tone(paint: str, *keys) -> bool:
    return any(f"--{k}" in paint or paint == views.HEX.get(k, "").lower() for k in keys)


def _dashed(node) -> bool:
    return "stroke-dasharray" in node.attrs or "stroke-dasharray" in node.attrs.get("style", "")


def _mid(node) -> float:
    return float(node.attrs.get("y", 0)) + float(node.attrs.get("height", 0)) / 2


def chart(tree: R.Tree):
    """The section's first SVG: its plan outlines (dashed rects), actual rects in the project's
    colour, `--soon` rects, and roadblock open lines (`--over`, solid)."""
    svg = tree.root.find_all("svg")[0]
    rects = [n for n in svg.walk() if n.tag == "rect"]
    plans = sorted((r for r in rects if _dashed(r)), key=_mid)
    lines = [n for n in svg.walk() if n.tag == "line"
             and _tone(_style(n, "stroke"), "over") and not _dashed(n)]
    return svg, rects, plans, lines


def test_tc_7477_chart_stage_rows(board):
    """TC-7477 (LLR-5985.3/1): Acme's chart → one plan outline per stage
    (`html.p-acme.chart.stage_rows`; a project row above them allowed), on one day scale
    (every outline's x is the same linear map of its planned start), the first stage's actual
    rect (the project's colour) starting at the x of its actual start (Sep 7)."""
    pm = compiled(board, "p-acme")
    rows = pm.stages.rows
    assert len(rows) == HTML["p-acme"]["chart"]["stage_rows"]
    _html, tree = section(board, "p-acme")
    _svg, rects, plans, _lines = chart(tree)
    assert len(plans) in (len(rows), len(rows) + 1), len(plans)
    stage_plans = plans[-len(rows):]
    xs = [float(p.attrs["x"]) for p in stage_plans]
    ds = [r.planned_start.toordinal() for r in rows]
    b = (xs[-1] - xs[0]) / (ds[-1] - ds[0])
    a = xs[0] - b * ds[0]
    assert b > 0 and all(abs(a + b * d - x) <= TOL for d, x in zip(ds, xs)), (xs, ds)
    hue = views.HEX[board.project_by_id("p-acme").color].lower()
    colour = board.project_by_id("p-acme").color
    actual = [r for r in rects if not _dashed(r)
              and (_style(r, "fill") == hue or f"--{colour}" in _style(r, "fill"))]
    first = min((r for r in actual), key=lambda r: abs(_mid(r) - _mid(stage_plans[0])))
    assert abs(float(first.attrs["x"]) - (a + b * rows[0].start.toordinal())) <= TOL


def test_tc_7477_chart_roadblock_rows_and_size_end(board):
    """TC-7477 (LLR-5985.3/2, R-E3-B9-19): Acme's chart → 4 roadblock open lines
    (`html.p-acme.chart.roadblock_rows`); each stage's `--soon` part starts after the x of R2's
    `size_end` (`html.p-acme.chart.size_end`), at the next day's x."""
    pm = compiled(board, "p-acme")
    rows = pm.stages.rows
    ex = HTML["p-acme"]["chart"]
    assert {r.stage_id: r.size_end.isoformat() for r in rows} == ex["size_end"]
    _html, tree = section(board, "p-acme")
    _svg, rects, plans, lines = chart(tree)
    assert len(lines) == ex["roadblock_rows"]
    stage_plans = plans[-len(rows):]
    xs = [float(p.attrs["x"]) for p in stage_plans]
    ds = [r.planned_start.toordinal() for r in rows]
    b = (xs[-1] - xs[0]) / (ds[-1] - ds[0])
    a = xs[0] - b * ds[0]
    soon = [r for r in rects if not _dashed(r) and _tone(_style(r, "fill"), "soon")]
    for i, r in enumerate(rows):
        assert r.closed > r.size_end, r          # every Acme stage ran past its size
        mine = [s for s in soon
                if min(range(len(plans)), key=lambda j: abs(_mid(s) - _mid(plans[j])))
                == len(plans) - len(rows) + i]
        assert len(mine) == 1, (r.stage_id, len(mine))
        x_end = a + b * r.size_end.toordinal()
        assert x_end < float(mine[0].attrs["x"]) <= x_end + b + TOL, r.stage_id


def test_tc_7477_chart_cut_at_50(hostile):
    """TC-7477 (LLR-5985.3/3): the hostile project's 1,000 roadblocks → 50 open lines
    (`hostile.chart_roadblock_rows`; NC: every roadblock)."""
    tree = R.parse(R.project_part(hostile["project"], hostile["key"]))
    _svg, _rects, _plans, lines = chart(tree)
    assert len(lines) == R.HOSTILE["chart_roadblock_rows"] == COPY["chart_cap"]


def _table(board, pid, head, key):
    _html, tree = section(board, pid)
    assert R.table_rows(tree.root, COPY[head]) == R.as_cells(HTML[pid][key])


def test_tc_7478_table_stage_rows(board):
    """TC-7478 (LLR-5985.4/1): Acme's stages table → head `copy.stage_head`, cells
    `html.p-acme.stage_rows`."""
    _table(board, "p-acme", "stage_head", "stage_rows")


def test_tc_7478_table_rb_rows(board):
    """TC-7478 (LLR-5985.4/2): the roadblocks table → `html.p-acme.rb_rows`."""
    _table(board, "p-acme", "rb_head", "rb_rows")


def test_tc_7478_table_slip_rows(board):
    """TC-7478 (LLR-5985.4/3): the slips table → `html.p-acme.slip_rows` (a deleted task as
    `(deleted task)`)."""
    _table(board, "p-acme", "slip_head", "slip_rows")


def test_tc_7478_table_added_rows(board):
    """TC-7478 (LLR-5985.4/4): the added table → `html.p-acme.added_rows`."""
    _table(board, "p-acme", "added_head", "added_rows")


def test_tc_7478_tables_hold_every_row(hostile):
    """TC-7478 (LLR-5985.4/5): the hostile project's roadblocks table holds all 1,000 rows
    (NC: cap the tables at 50)."""
    tree = R.parse(R.project_part(hostile["project"], hostile["key"]))
    assert len(R.table_rows(tree.root, COPY["rb_head"])) == R.HOSTILE["roadblocks"]


def _phase_bars(board) -> tuple[list, list]:
    """Acme's phase bars in order as (name, [the p90 fill's width %, the median fill's]), and
    the section's `pm-sub` lines from the phase heading on."""
    html, _tree = section(board, "p-acme")
    tail = R.parse(html[html.index("<h3>Phase lead times"):])
    bars = []
    for div in tail.root.find_all("div"):
        if "pm-bar" in div.classes():
            name, track = [n for n in div.children if isinstance(n, R.Node)][:2]
            bars.append((R.norm(name.text()),
                         [f.attrs["style"].split("width:")[1].split("%")[0]
                          for f in track.find_all("span")]))
    subs = [R.norm(p.text()) for p in tail.root.find_all("p") if "pm-sub" in p.classes()]
    return bars, subs


def test_tc_7478_phase_bars_find_the_first_phase_by_position(tmp_path):
    """TC-7478 (LLR-5985.4/6, E5-B9-6): the phase bars keep R3a's rule (LLR-5980.2) by
    position, never by the name «Backlog»: the scale is the largest p90 of every row but the
    first, and the first phase's note sits on the board's first phase. The board's first phase
    renamed `Pendiente` (in the board and in its history lines, as a Spanish-first owner's
    board holds it) → every bar's widths equal the unrenamed board's, the first bar is named
    `Pendiente`, and the first phase's note names it. NC leave out the row named «Backlog» and
    gate the note on that name: the first phase's long wait sets the scale (Doing's p90 width
    20 %, not 73 %) and the note is gone: RED."""
    base = R.fixture_board(tmp_path / "base")
    renamed_json = json.loads(json.dumps(PF.FX["board_json"]).replace('"Backlog"', '"Pendiente"'))
    renamed = R.fixture_board(tmp_path / "renamed", renamed_json,
                              [ln.replace('"Backlog"', '"Pendiente"') for ln in PF.LINES])
    assert (list(base.phases)[0], list(renamed.phases)[0]) == ("Backlog", "Pendiente")
    bars0, subs0 = _phase_bars(base)
    bars1, subs1 = _phase_bars(renamed)
    # the unrenamed board on R3a's rule, from R2's own compilation
    ph = compiled(base, "p-acme").phases
    allp = list(ph.rows) + [ph.lead]
    top = max(p.p90 for p in allp[1:] if p.p90 is not None)
    assert [w[0] for _n, w in bars0] == \
        [f"{min(100, 100 * (p.p90 or 0) / top):.0f}" for p in allp]
    # the renamed board draws the same bars, its own first phase named
    assert [w for _n, w in bars1] == [w for _n, w in bars0]
    assert [n for n, _w in bars1] == ["Pendiente" if n == "Backlog" else n for n, _w in bars0]
    first = [s for s in subs0 if s.startswith("Backlog: ")]
    assert len(first) == 1
    assert subs1 == [("Pendiente" + s[len("Backlog"):]) if s in first else s for s in subs0]


def missing_notes(tree: R.Tree) -> list[str]:
    return [R.norm(p.text()) for p in tree.root.find_all("p") if "pm-missing" in p.classes()]


def test_tc_7479_missing_note_app(board):
    """TC-7479 (LLR-5985.5/1): App móvil → one `pm-missing` paragraph per R2 note
    (`html.p-app.notes`), the slips note under the slips block (after the roadblocks table,
    before the added table)."""
    pm = compiled(board, "p-app")
    _html, tree = section(board, "p-app")
    assert Counter(missing_notes(tree)) == Counter(HTML["p-app"]["notes"])
    (slip_note,) = pm.slips.notes
    order = list(tree.root.walk())
    rb = next(t for t in tree.root.find_all("table")
              if R.cells(t.find_all("tr")[0]) == [R.norm(h) for h in COPY["rb_head"]])
    added = next(t for t in tree.root.find_all("table")
                 if R.cells(t.find_all("tr")[0]) == [R.norm(h) for h in COPY["added_head"]])
    notes_at = [order.index(p) for p in tree.root.find_all("p")
                if "pm-missing" in p.classes() and R.norm(p.text()) == slip_note]
    assert any(order.index(rb) < i < order.index(added) for i in notes_at), notes_at


def test_tc_7479_missing_note_acme(board):
    """TC-7479 (LLR-5985.5/2): Acme → the one paragraph `1 task has no known added day`
    (`html.p-acme.notes`)."""
    _html, tree = section(board, "p-acme")
    assert missing_notes(tree) == HTML["p-acme"]["notes"]


# ---- LLR-5985.6: hostile payloads, the written file parsed with html.parser (R-E3-B9-21) ------
@pytest.fixture(scope="module")
def hostile(tmp_path_factory):
    """R3a's hostile board (its history by R1's writer), its project and all-projects
    extractions, each written as a workspace file."""
    root = tmp_path_factory.mktemp("hostil")
    b = R.hostile_board(root / "board")
    lanes = [R.hostile_lane(b)]
    key = R.pkey(R.HOSTILE_PID, R.HOSTILE_KEY)
    dp = R.extract(lanes, key)
    da = R.extract(lanes)
    return {"board": b, "key": key, "project": dp, "all": da,
            "project_raw": R.write_page(dp, root / "p").read_text(encoding="utf-8"),
            "all_raw": R.write_page(da, root / "a").read_text(encoding="utf-8")}


def _parts(hostile) -> list[R.Tree]:
    """The parsed HTML of the project section and of every closed row, as the page's script
    receives them from the written files' data elements."""
    _, dp = R.data_element(hostile["project_raw"])
    _, da = R.data_element(hostile["all_raw"])
    return [R.parse(R.project_part(dp, hostile["key"]))] + \
        [R.parse(r["html"]) for r in R.closed_rows(da)]


FIELDS = R.HOSTILE["fields"]


def test_tc_7480_constant_tags(hostile):
    """TC-7480 (LLR-5985.6/1): the parsed section and rows hold only `hostile.constant_tags`;
    the written files' own elements are the shell's (the same tags as a page of no data)."""
    allowed = set(R.HOSTILE["constant_tags"])
    for tree in _parts(hostile):
        assert set(tree.tags) <= allowed, set(tree.tags) - allowed
    for d, raw in ((hostile["project"], hostile["project_raw"]),
                   (hostile["all"], hostile["all_raw"])):
        plain = report_workspace.render(dict(d, postmortem=None))
        assert Counter(R.parse(raw).tags) == Counter(R.parse(plain).tags)


ON = ("on",)
LINKS = {"href", "src", "xlink:href", "srcset", "action", "formaction", "background", "poster",
         "data", "ping"}


def test_tc_7480_no_event_attribute_no_comment(hostile):
    """TC-7480 (LLR-5985.6/2): no `on*` attribute and no comment or declaration in the parsed
    section and rows, and none in the written files beyond the shell's."""
    for tree in _parts(hostile):
        assert [k for k, _v in tree.attrs if k.startswith(ON)] == []
        assert (tree.comments, tree.decls) == ([], [])
    for d, raw in ((hostile["project"], hostile["project_raw"]),
                   (hostile["all"], hostile["all_raw"])):
        got, plain = R.parse(raw), R.parse(report_workspace.render(dict(d, postmortem=None)))
        assert [k for k, _v in got.attrs if k.startswith(ON)] == []
        assert (got.comments, got.decls) == (plain.comments, plain.decls)


def test_tc_7480_no_link_or_resource(hostile):
    """TC-7480 (LLR-5985.6/3): no `href`/`src` (nor any other URL attribute) and no attribute
    value from the data (`window.__x`, `url(`, `javascript:`)."""
    for tree in _parts(hostile):
        assert [k for k, _v in tree.attrs if k in LINKS] == []
        for _k, v in tree.attrs:
            assert not any(s in v.lower() for s in ("window.__x", "url(", "javascript:")), v


def test_tc_7480_hostile_payloads_are_text(hostile):
    """TC-7480 (LLR-5985.6/4): every hostile field's plain line is text of the parse
    (`hostile.fields`: the project, stage, roadblock, owner, added and slipped task names in
    the project section; the project and board names in its closed row), and its escaped form
    (`hostile.escaped`) is in the source."""
    _, dp = R.data_element(hostile["project_raw"])
    _, da = R.data_element(hostile["all_raw"])
    section_html = R.project_part(dp, hostile["key"])
    (row,) = R.closed_rows(da)
    in_section = [k for k in FIELDS if k != "board_name"]
    in_row = ["project_name", "board_name"]
    # R-E4-B9-15 (00-e3-rulings.md): R2 stores the hostile stage name at 80 characters, so the
    # stage name is the engine's stored one — its plain line, and its escaped form by
    # `hostile.escaped`'s own recipe (`report_html.esc(views._plain_line(…))`) — not the
    # 112-character input; every other field is the examples' value
    b = hostile["board"]
    records, _skipped = history.read(b.path, every_kind=True)
    pm = R.need("taskboard.postmortem", "compile_postmortem")(
        b, records, R.HOSTILE_PID, models.board_calendar(b), R.TODAY)
    (stored,) = [r.name for r in pm.stages.rows if r.stage_id == "h00"]   # stage 0: the payload
    assert len(stored) < len(FIELDS["stage_name"]) and FIELDS["stage_name"].startswith(stored)
    plain = {k: views._plain_line(v) for k, v in FIELDS.items()}
    escaped = dict(R.HOSTILE["escaped"])
    plain["stage_name"] = views._plain_line(stored)
    escaped["stage_name"] = report_html.esc(views._plain_line(stored))
    for html, keys in ((section_html, in_section), (row["html"], in_row)):
        text = R.parse(html).text()
        for k in keys:
            assert plain[k] in text, k
            assert escaped[k] in html, k


def test_tc_7480_data_element_is_script_safe(hostile):
    """TC-7480 (LLR-5985.6/5): the data element of each written file holds no raw `<`, `>` or
    `&`, and carries the part."""
    for raw in (hostile["project_raw"], hostile["all_raw"]):
        data, d = R.data_element(raw)
        assert not any(c in data for c in "<>&")
        assert R.part_of(d) is not None


# =========================================================================== #
# HLR-5986 — the «Closed projects» rows
# =========================================================================== #
def test_at_5986_closed_rows(board, tmp_path):
    """AT-5986 (HLR-5986): the all-projects workspace file written to disk; its closed rows,
    parsed, are `closed_projects` cell for cell, newest end first, and carry no task text."""
    raw = R.write_page(R.extract([R.lane(board)]), tmp_path / "out").read_text(encoding="utf-8")
    _, d = R.data_element(raw)
    rows = R.closed_rows(d)
    assert [r["project"] for r in rows] == CLOSED_KEYS
    assert [row_cells(r["html"]) for r in rows] == [R.closed_cells(c) for c in R.CLOSED]
    titles = [t.title for t in board.tasks]
    assert [t for t in titles for r in rows if t in R.parse(r["html"]).text()] == []


def test_tc_7481_closed_row_0(board):
    """TC-7481 (LLR-5986.1/1): Portal Acme's row → `closed_projects[0]`."""
    assert row_cells(all_rows(board)[ACME]) == R.closed_cells(R.CLOSED[0])


def test_tc_7481_closed_row_1(board):
    """TC-7481 (LLR-5986.1/2): Campaña Globex's row (0 tasks) → `closed_projects[1]`."""
    assert row_cells(all_rows(board)[GLOBEX]) == R.closed_cells(R.CLOSED[1])


def test_tc_7481_closed_row_2(board):
    """TC-7481 (LLR-5986.1/3): App móvil's row → `closed_projects[2]` (`last activity Sep 7`)."""
    assert row_cells(all_rows(board)[APP]) == R.closed_cells(R.CLOSED[2])


def test_tc_7481_closed_cell_unknown(board, monkeypatch):
    """TC-7481 (LLR-5986.1/4): a closed project whose end only today gives → its closed cell
    `variants.basis_today_closed_cell` (`unknown`)."""
    globex_closing_day_unknown(monkeypatch)
    cells = row_cells(all_rows(board)[GLOBEX])
    head = [R.norm(h) for h in COPY["closed_head"]]
    assert cells[head.index("closed")] == EX["variants"]["basis_today_closed_cell"]


def test_tc_7482_order_newest_first(board):
    """TC-7482 (LLR-5986.2/1): Acme (Dec 11), Campaña Globex (Nov 27), App móvil (Sep 7) — by
    end day, newest first (NC: project order puts App móvil first)."""
    assert [c["closed"] for c in R.CLOSED] == sorted((c["closed"] for c in R.CLOSED),
                                                     reverse=True)
    assert list(all_rows(board)) == CLOSED_KEYS
    assert [p.id for p in board.projects].index("p-app") < \
        [p.id for p in board.projects].index("p-globex")


def test_tc_7482_ties_in_board_order(tmp_path):
    """TC-7482 (LLR-5986.2/2): the same three projects on two boards, given as `zz` then `aa`
    → each end day's two rows in board order (`zz` first), not by key."""
    z = R.fixture_board(tmp_path / "z")
    a = R.fixture_board(tmp_path / "a")
    d = R.extract([R.lane(z, key="zz", name="Zeta"), R.lane(a, key="aa", name="Alfa")])
    ids = [k.split(":")[1] for k in CLOSED_KEYS]
    assert [r["project"] for r in R.closed_rows(d)] == \
        [f"{b}:{pid}" for pid in ids for b in ("zz", "aa")]


def test_tc_7487_deck_ignores_the_part(board):
    """TC-7487 (LLR-5987.5): the deck rendered from Acme's extraction with its part equals the
    deck of the same extraction without it, byte for byte."""
    d = R.extract([R.lane(board)], ACME)
    R.project_part(d, ACME)
    bare = {k: v for k, v in d.items() if k != "postmortem"}
    assert report_deck.render(d).encode("utf-8") == report_deck.render(bare).encode("utf-8")


# =========================================================================== #
# HLR-5988 — the cost of `H` (TIMING lines; read on windows-latest at E4, E3-R3-18)
# =========================================================================== #
PERF = EX["perf"]


def test_at_5988_the_cost_of_h(tmp_path):
    """AT-5988 (HLR-5988): the project report of a 2,000-task, 1,000-roadblock project on a
    50,000-record history — extracted and written to disk — within `perf.h_project_seconds`."""
    b = R.big_board(tmp_path / "big")
    key = R.pkey("p-perf", "perf")
    folder = tmp_path / "out"

    def write():
        return R.write_page(R.extract([R.lane(b, key="perf", name="Carga")], key), folder)
    best, times, path = timed(write)
    _, d = R.data_element(path.read_text(encoding="utf-8"))
    R.project_part(d, key)
    assert_within("AT-5988 H project report written", PERF["h_project_seconds"], best, times)


def test_tc_7488_project_extract_within_bound(tmp_path):
    """TC-7488 (LLR-5988.1): the project extraction with its section, the same load, within
    `perf.h_project_seconds` (NC: the SVG with every roadblock)."""
    b = R.big_board(tmp_path / "big")
    key = R.pkey("p-perf", "perf")
    best, times, d = timed(lambda: R.extract([R.lane(b, key="perf", name="Carga")], key))
    R.project_part(d, key)
    assert_within("TC-7488 H project extract", PERF["h_project_seconds"], best, times)


def test_tc_7489_closed_extract_within_bound(tmp_path, monkeypatch):
    """TC-7489 (LLR-5988.2): 20 closed projects of 100 tasks on one board with 50,000 records →
    the extraction's time less the same extraction's with `postmortem=False` is within
    20 × `perf.h_closed_seconds_per_project`; the history is read once (NC: once per project,
    20 reads)."""
    b = R.closed_board(tmp_path / "closed")
    lanes = [R.lane(b, key="c", name="Cerrados")]
    with monkeypatch.context() as mp:
        reads = R.read_spy(mp)
        rows = R.closed_rows(R.extract(lanes))
    assert len(rows) == 20 and len(reads) == 1
    best_on, times_on, _ = timed(lambda: R.extract(lanes))
    best_off, _times_off, d = timed(lambda: R.extract(lanes, postmortem=False))
    assert R.part_of(d) is None
    assert_within("TC-7489 H closed rows, added cost of 20 projects",
                  20 * PERF["h_closed_seconds_per_project"], best_on - best_off,
                  [t - best_off for t in times_on])


# =========================================================================== #
# E5-B9-10 (batch 2026-12-18-batch-02 E5 fix pass, `00-e5-rulings.md`; pre-existing on `main`
# 6c7221d): `Board.load` keeps a JSON-escaped lone surrogate (`"\ud800"`) and the page carries
# it, so the UTF-8 write raised `UnicodeEncodeError` — not an `OSError` — after the file was
# opened: a same-day report left empty, and the app's and the CLI's catch missed it. The pages
# are now encoded before any file is touched; the routes say so (LLR-5982.7 for `H`).
# =========================================================================== #
def _surrogate_board(folder: Path) -> tuple[models.Board, str]:
    """R2's fixture with one of Acme's task notes holding a lone surrogate, as a hand-edited
    `board.json` holds it (`\\ud800`, JSON-escaped, ASCII on disk)."""
    bj = copy.deepcopy(PF.FX["board_json"])
    task = next(t for t in bj["tasks"] if t["project_id"] == "p-acme")
    task["notes"] = "una nota \ud800 rota"
    board = R.fixture_board(folder, bj)
    assert "\ud800" in board.task_by_id(task["id"]).notes        # the loader keeps it
    return board, task["id"]


def test_tc_e5_b9_10_a_lone_surrogate_writes_no_file(tmp_path):
    """TC-E5-B9-10 (LLR-5985.7/1): Acme's workspace report written once from the clean board;
    then the same report, workspace and deck, from the board whose note holds a lone surrogate
    → `write_reports` raises `UnicodeEncodeError` and the `reports/` folder holds the same one
    file with the same bytes (no deck, nothing emptied). NC write each page as it renders
    (`path.write_text`): the same-day workspace file is left empty: RED."""
    clean = R.fixture_board(tmp_path / "clean")
    folder = tmp_path / "reports"
    (first,) = report_html.write_reports(R.extract([R.lane(clean)], ACME), ("workspace",),
                                         folder, R.TODAY)
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    assert before[first.name]
    board, _tid = _surrogate_board(tmp_path / "hostil")
    d = R.extract([R.lane(board)], ACME)
    with pytest.raises(UnicodeEncodeError):
        report_html.write_reports(d, ("workspace", "deck"), folder, R.TODAY)
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == before


def test_tc_e5_b9_10_cli_exits_1_and_writes_nothing(tmp_path, monkeypatch, capsys):
    """TC-E5-B9-10 (LLR-5985.8/1): `taskboard --report "Portal Acme"` on the board whose note
    holds a lone surrogate → exit status 1, stderr `taskboard: report not written: <error>`
    (the `OSError` line's form), no file in `reports/`. NC catch `OSError` only: the
    `UnicodeEncodeError` leaves `main()` as a traceback: RED."""
    board, _tid = _surrogate_board(tmp_path / R.APP_BOARD_DIR)
    name = R.closed_by_key(ACME)["name"]
    with pytest.raises(SystemExit) as stop:
        _cli(monkeypatch, Path(board.path), name, "--report-kind", "workspace")
    assert stop.value.code == 1
    err = capsys.readouterr().err
    assert err.startswith("taskboard: report not written: ") and "surrogate" in err
    assert list((Path(board.path).parent / "reports").glob("*")) == []
