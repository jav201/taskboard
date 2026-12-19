"""The workspace page shows the postmortem part (batch 2026-12-18-batch-02, incR3b · US-5907):
HLR-5987, LLR-5987.1..LLR-5987.4, AT-5987, TC-7483..TC-7486, and LLR-5985.6's browser arm
(TC-7480, R-E3-B9-21).

Black-box, as `tests/test_report_workspace.py`: each page is written by
`report_html.write_reports` (the call `H` makes), opened from disk in headless Chromium
(`report_browser`), and driven by clicks, typed hashes and the download control; the assertions
read the rows and texts the page shows and the bytes of the saved file. Every page also counts
console errors, page errors, dialogs and foreign requests, which must stay at zero.

`require_browser()` skips the browser nodes unless `TASKBOARD_REQUIRE_BROWSER=1` (CI), where a
missing Playwright is a failure: Playwright is not installed on this machine, so these nodes skip
here and run on the CI; a skip is reported as a skip, never as a pass. The shell law (TC-7486)
needs no browser and runs everywhere.

Expected values come from `incR3b/examples/examples.json` (`R.EX`: `html`, `closed_projects`,
`download`, `hostile`, `copy`) or from LLR-3102.2's truth table applied to the extraction in
Python (`test_report_workspace.expected`); none is read back from the page.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import postmortem_report_fixture as R
import pytest
import report_fixture as F
from report_browser import box, chip, new_context, open_page, require_browser, shown_ids
from test_report_workspace import absent, embedded, expected, fetch, open_projects

from taskboard import report_html, report_workspace, views

EX = R.EX
ACME = R.pkey("p-acme")
INITECH = R.pkey("p-initech")
DL = EX["download"]
RB = EX["html"]["p-acme"]["rb_rows"]


@pytest.fixture(scope="module")
def browser():
    api = require_browser()
    pw = api.sync_playwright().start()
    b = pw.chromium.launch()
    yield b
    b.close()
    pw.stop()


@pytest.fixture
def ctx(browser):
    c = new_context(browser)
    yield c
    c.close()


@pytest.fixture(scope="module")
def pages(tmp_path_factory):
    """The written pages: Acme's project report and the all-projects report of R2's board;
    Acme's report with one of its tasks archived; the shipped fixture report (no part); the
    hostile board's project and all-projects reports."""
    root = tmp_path_factory.mktemp("r3b-pages")
    board = R.fixture_board(root / "desarrollo")
    arch = R.fixture_board(root / "archivado")
    arch.task_by_id("a01").archived = True
    hostile = R.hostile_board(root / "hostil")
    hkey = R.pkey(R.HOSTILE_PID, R.HOSTILE_KEY)
    ds = {"acme": R.extract([R.lane(board)], ACME),
          "all": R.extract([R.lane(board)]),
          "arch": R.extract([R.lane(arch)], ACME),
          "fixture": report_html.extract(F.lanes(), F.PEOPLE, F.MARKS, F.TODAY),
          "hostile_project": R.extract([R.hostile_lane(hostile)], hkey),
          "hostile_all": R.extract([R.hostile_lane(hostile)])}
    files = {k: R.write_page(d, root / k) for k, d in ds.items()}
    return SimpleNamespace(d=ds, f=files, hkey=hkey)


# ---- the page's own reads ----------------------------------------------------------------------
ROWS = """() => [...document.querySelectorAll('#s-postmortem tr')]
    .filter(r => r.getClientRects().length > 0)
    .map(r => [...r.children].map(c => c.textContent.replace(/\\s+/g, ' ').trim()))"""
SECTION_CHIPS = """() => [...document.querySelectorAll('nav button[data-group="sections"]')]
    .map(b => b.dataset.value)"""
SECTION_HOLDS = """() => { const s = document.getElementById('s-postmortem');
    return {img: s.querySelectorAll('img').length, script: s.querySelectorAll('script').length,
            on: [...s.querySelectorAll('*')].filter(e => [...e.attributes]
                .some(a => a.name.toLowerCase().startsWith('on'))).length}; }"""
BEFORE_GANTT = """() => !!(document.getElementById('s-postmortem')
    .compareDocumentPosition(document.getElementById('s-gantt')) & Node.DOCUMENT_POSITION_FOLLOWING)"""


def closed_table(page) -> tuple[list, list]:
    """The «Closed projects» table as shown: its head and its rows' cells."""
    rows = page.evaluate(ROWS)
    return (rows[0] if rows else []), rows[1:]


def names_of(keys) -> list[str]:
    return [R.closed_by_key(k)["name"] for k in keys]


def hidden(page, selector: str) -> bool:
    return page.eval_on_selector(selector, "e => e.hidden || e.getClientRects().length === 0")


# =========================================================================== #
# AT-5987
# =========================================================================== #
def test_at_5987_the_page_shows_the_part(ctx, pages, tmp_path):
    """AT-5987 (HLR-5987): Acme's report shows the section before the gantt with its chip
    pressed, the heading `html.p-acme.h2`; the all-projects report shows «Closed projects» with
    the three rows; «Download this view» with no filter keeps Acme's part; nothing errs."""
    o = open_page(ctx, pages.f["acme"])
    page = o.page
    assert not hidden(page, "#s-postmortem")
    assert page.evaluate(BEFORE_GANTT)
    assert chip(page, "sections", "postmortem").get_attribute("aria-pressed") == "true"
    assert EX["html"]["p-acme"]["h2"] in R.norm(page.text_content("#s-postmortem"))
    path, _ = fetch(page, "#dl-view", tmp_path)
    _, d2 = embedded(path.read_text(encoding="utf-8"))
    assert d2["postmortem"] == pages.d["acme"]["postmortem"]
    a = open_page(ctx, pages.f["all"])
    head, rows = closed_table(a.page)
    assert head == [R.norm(h) for h in EX["copy"]["closed_head"]]
    assert rows == [R.closed_cells(c) for c in R.CLOSED]
    assert o.problems() == [] and a.problems() == []


# =========================================================================== #
# LLR-5987.1 — the section and its chip
# =========================================================================== #
def test_tc_7483_chip_shown_and_toggles(ctx, pages):
    """TC-7483 (LLR-5987.1/1): Acme's report → `postmortem` is the first `sections` chip,
    pressed; pressed off, the section hides; on again, it shows."""
    o = open_page(ctx, pages.f["acme"])
    page = o.page
    assert page.evaluate(SECTION_CHIPS)[0] == "postmortem"
    assert not hidden(page, "#s-postmortem")
    chip(page, "sections", "postmortem").click()
    assert chip(page, "sections", "postmortem").get_attribute("aria-pressed") == "false"
    assert hidden(page, "#s-postmortem")
    chip(page, "sections", "postmortem").click()
    assert not hidden(page, "#s-postmortem")
    assert o.problems() == []


def test_tc_7483_hash_carries_the_section(ctx, pages):
    """TC-7483 (LLR-5987.1/2): the chip off is written to the hash; the page opened on that
    hash shows the section hidden and its chip off."""
    o = open_page(ctx, pages.f["acme"])
    chip(o.page, "sections", "postmortem").click()
    h = o.page.evaluate("location.hash")
    sec = dict(p.split("=", 1) for p in h.lstrip("#").split("&") if "=" in p).get("sec")
    assert sec is not None and "postmortem" not in sec.split(","), h
    again = open_page(ctx, pages.f["acme"], hash=h)
    assert hidden(again.page, "#s-postmortem")
    assert chip(again.page, "sections", "postmortem").get_attribute("aria-pressed") == "false"
    assert o.problems() == [] and again.problems() == []


def test_tc_7483_no_chip_without_a_part(ctx, pages):
    """TC-7483 (LLR-5987.1/3): the shipped fixture report (part null) → no `postmortem` chip,
    the section hidden (NC: a chip toggling an empty section)."""
    assert pages.d["fixture"]["postmortem"] is None
    o = open_page(ctx, pages.f["fixture"])
    assert "postmortem" not in o.page.evaluate(SECTION_CHIPS)
    assert chip(o.page, "sections", "postmortem").count() == 0
    assert hidden(o.page, "#s-postmortem")
    assert o.problems() == []


# =========================================================================== #
# LLR-5987.2 — the section filled from the data; the closed rows follow the project filter
# =========================================================================== #
def test_tc_7484_project_section_shown(ctx, pages):
    """TC-7484 (LLR-5987.2/1): Acme's report → the section's text holds `html.p-acme.h2` and
    the stage table's names (the part's `html` as its content)."""
    o = open_page(ctx, pages.f["acme"])
    text = R.norm(o.page.text_content("#s-postmortem"))
    assert EX["html"]["p-acme"]["h2"] in text
    assert all(R.norm(r[0]) in text for r in EX["html"]["p-acme"]["stage_rows"])
    assert o.problems() == []


def test_tc_7484_closed_table_shown(ctx, pages):
    """TC-7484 (LLR-5987.2/2): the all-projects report → `copy.closed_h2`, the head
    `copy.closed_head`, the rows `download.all_report_closed_rows.no_filter` (Campaña Globex's,
    with 0 tasks, included; NC: rows of projects with a kept task only)."""
    o = open_page(ctx, pages.f["all"])
    page = o.page
    assert R.norm(page.text_content("#s-postmortem h2")) == EX["copy"]["closed_h2"]
    head, rows = closed_table(page)
    assert head == [R.norm(h) for h in EX["copy"]["closed_head"]]
    assert [r[0] for r in rows] == names_of(DL["all_report_closed_rows"]["no_filter"])
    assert DL["globex_tasks"] == 0
    assert o.problems() == []


def test_tc_7484_closed_rows_follow_the_project_filter(ctx, pages):
    """TC-7484 (LLR-5987.2/3): the project filter on Acme alone → one row,
    `download.all_report_closed_rows.project_filter_acme`."""
    o = open_page(ctx, pages.f["all"])
    open_projects(o.page)
    o.page.click("#p-none")
    box(o.page, ACME).check()
    _head, rows = closed_table(o.page)
    assert [r[0] for r in rows] == names_of(DL["all_report_closed_rows"]["project_filter_acme"])
    assert o.problems() == []


def test_tc_7484_status_filter_keeps_every_closed_row(ctx, pages):
    """TC-7484 (LLR-5987.2/4): a status filter (done only) → all three rows
    (`download.all_report_closed_rows.status_done_only`)."""
    o = open_page(ctx, pages.f["all"], hash="v=1&s=done")
    assert o.page.evaluate("activeKinds(view)") == ["status"]
    _head, rows = closed_table(o.page)
    assert [r[0] for r in rows] == names_of(DL["all_report_closed_rows"]["status_done_only"])
    assert o.problems() == []


def test_tc_7484_print_shows_the_same_rows(ctx, pages):
    """TC-7484 (LLR-5987.2/5): printed (print media), the page shows the same closed rows, and
    with the project filter on Acme alone, the one row."""
    o = open_page(ctx, pages.f["all"])
    page = o.page
    on_screen = closed_table(page)
    page.emulate_media(media="print")
    assert closed_table(page) == on_screen
    page.emulate_media(media="screen")
    open_projects(page)
    page.click("#p-none")
    box(page, ACME).check()
    page.emulate_media(media="print")
    assert [r[0] for r in closed_table(page)[1]] == \
        names_of(DL["all_report_closed_rows"]["project_filter_acme"])
    assert o.problems() == []


# =========================================================================== #
# LLR-5987.3 — «Download this view» keeps the part only where nothing of its project is left out
# =========================================================================== #
def _acme_keys(d) -> set:
    return {t["key"] for t in d["tasks"] if t["project"] == ACME}


def _hidden_text(d, kept: set) -> list[str]:
    """The Acme strings a view leaving out `kept`'s complement must not carry: the left-out
    tasks' titles, the roadblocks' texts and their owners as the section writes them — minus
    any string a kept task or the page's constant text also holds."""
    blob = "\n".join([report_workspace.CSS, report_workspace.JS, report_workspace.SHELL]
                     + [json.dumps(t, ensure_ascii=False) for t in d["tasks"] if t["key"] in kept])
    titles = [t["title"] for t in d["tasks"] if t["project"] == ACME and t["key"] not in kept]
    section = [r[0] for r in RB] + [r[2] for r in RB if r[2].startswith("@")]
    assert all(s not in blob for s in section)
    return [s for s in titles + section if s not in blob]


def _download(ctx, path, tmp_path, act=None, hash=""):
    o = open_page(ctx, path, hash=hash)
    if act is not None:
        act(o.page)
    kept = set(shown_ids(o.page))
    state = o.page.evaluate("""k => ({kinds: activeKinds(view), notes: view.sec.has('notes'),
        pm: view.sec.has('postmortem'), acme: view.p.has(k)})""", ACME)
    saved, _ = fetch(o.page, "#dl-view", tmp_path)
    raw = saved.read_text(encoding="utf-8")
    _, d2 = embedded(raw)
    assert o.problems() == []
    return raw, d2, kept, state


def _case(name):
    case = DL["project_report_acme"][name]
    return case["flags"], case["postmortem"]


def _check(pages, key, raw, d2, kept, state):
    """The case's flags are the page's state (premises), then the saved file's part is the
    case's: the project part unchanged, or null with no left-out Acme text in the file."""
    flags, want = _case(key)
    d = pages.d["arch" if key == "an_archived_task_default_view" else "acme"]
    assert state == {"kinds": flags["active_kinds"], "notes": flags["notes_on"],
                     "pm": flags["postmortem_on"], "acme": flags["project_kept"]}, state
    assert (kept == _acme_keys(d)) == flags["keeps_every_task"]
    if want == EX["tc_7460"]["part_kind"]:
        assert d2["postmortem"] == d["postmortem"]
        return
    assert want is None and d2["postmortem"] is None
    leaked = [s for s in _hidden_text(d, kept) if not absent(raw, s)]
    assert leaked == []


def test_tc_7485_download_no_filter_keeps_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/1): no filter → the saved file's `postmortem` is Acme's part."""
    _check(pages, "no_filter", *_download(ctx, pages.f["acme"], tmp_path))


def test_tc_7485_download_status_filter_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/2): a status filter (done only) → null, and no left-out Acme task
    title, roadblock text or owner in the file (NC: the E1 rule, by project only)."""
    _check(pages, "status_done_only", *_download(ctx, pages.f["acme"], tmp_path,
                                                 hash="v=1&s=done"))


def test_tc_7485_download_search_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/3): a search leaving tasks out (`api`) → null, nothing left out
    in the file."""
    raw, d2, kept, state = _download(ctx, pages.f["acme"], tmp_path, hash="v=1&q=api")
    assert kept == expected(pages.d["acme"], q="api")
    _check(pages, "search_api", raw, d2, kept, state)


def test_tc_7485_download_any_search_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/4, C-R3b-3): a search keeping every Acme task (its project's name)
    → still null (no filter kind but projects)."""
    word = R.closed_by_key(ACME)["name"].split()[-1].lower()
    _check(pages, "search_keeps_all", *_download(ctx, pages.f["acme"], tmp_path,
                                                 hash=f"v=1&q={word}"))


def test_tc_7485_download_notes_off_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/5): the notes section off → null."""
    _check(pages, "notes_off", *_download(
        ctx, pages.f["acme"], tmp_path, act=lambda p: chip(p, "sections", "notes").click()))


def test_tc_7485_download_chip_off_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/6): the postmortem chip off → null."""
    _check(pages, "postmortem_off", *_download(
        ctx, pages.f["acme"], tmp_path, act=lambda p: chip(p, "sections", "postmortem").click()))


def test_tc_7485_download_hidden_archived_task_drops_the_part(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/7): an archived Acme task, the default view (archived hidden) →
    null, the archived task's title not in the file."""
    _check(pages, "an_archived_task_default_view",
           *_download(ctx, pages.f["arch"], tmp_path))


def test_tc_7485_download_drops_the_section(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/8): Acme filtered out → null, no Acme text in the file."""
    def out(page):
        open_projects(page)
        box(page, ACME).uncheck()
    _check(pages, "project_filtered_out",
           *_download(ctx, pages.f["acme"], tmp_path, act=out))


def test_tc_7485_download_keeps_every_closed_row(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/9, C-R3b-2): the all-projects report, no filter → the three closed
    rows, Campaña Globex among the file's projects, and the file reopens on the same rows."""
    raw, d2, _kept, _state = _download(ctx, pages.f["all"], tmp_path)
    keys = DL["all_report_closed_rows"]["no_filter"]
    assert [r["project"] for r in d2["postmortem"]["rows"]] == keys
    assert R.closed_by_key(R.pkey("p-globex"))["name"] in [p["name"] for p in d2["projects"]]
    saved = tmp_path / "reopened.html"
    saved.write_text(raw, encoding="utf-8")
    again = open_page(ctx, saved)
    assert [r[0] for r in closed_table(again.page)[1]] == names_of(keys)
    assert again.problems() == []


def test_tc_7485_download_keeps_kept_closed_rows(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/10): the project filter on Acme alone → one row; neither Campaña
    Globex nor App móvil in the file in any form (AT-3103's `absent`)."""
    def acme_only(page):
        open_projects(page)
        page.click("#p-none")
        box(page, ACME).check()
    raw, d2, _kept, _state = _download(ctx, pages.f["all"], tmp_path, act=acme_only)
    assert [r["project"] for r in d2["postmortem"]["rows"]] == \
        DL["all_report_closed_rows"]["project_filter_acme"]
    for key in (R.pkey("p-globex"), R.pkey("p-app")):
        assert absent(raw, R.closed_by_key(key)["name"]), key


def test_tc_7485_download_no_closed_row_null(ctx, pages, tmp_path):
    """TC-7485 (LLR-5987.3/11): the project filter on Sitio Initech alone (open) → no closed
    row is kept, the part null."""
    def initech_only(page):
        open_projects(page)
        page.click("#p-none")
        box(page, INITECH).check()
    _raw, d2, _kept, _state = _download(ctx, pages.f["all"], tmp_path, act=initech_only)
    assert DL["all_report_closed_rows"]["project_filter_initech"] == []
    assert DL["all_report_closed_rows_none_kept"] is None
    assert d2["postmortem"] is None


# =========================================================================== #
# LLR-5987.4 — the shell holds no board text (no browser needed)
# =========================================================================== #
def _shell_law(pages, name: str, words: list[str]) -> None:
    raw = pages.f[name].read_text(encoding="utf-8")
    _data, d = R.data_element(raw)
    part = json.dumps(R.part_of(d), ensure_ascii=False)
    shell = R.shell_of(raw)
    assert shell.index('<section id="s-postmortem"') < shell.index('<section id="s-gantt"')
    for w in words:
        assert w in part, w                   # the word travels, in the data element only
        assert w not in shell, w
    assert "@maria" not in shell


def test_tc_7486_shell_holds_no_board_text_project(pages):
    """TC-7486 (LLR-5987.4/1, LLR-3102.1 as amended): Acme's report → `Portal Acme`, the stage
    `Desarrollo` and `@maria` are in the part, never in the shell; the section's slot precedes
    the gantt's (NC: the section rendered into `SHELL`)."""
    ex = EX["html"]["p-acme"]
    _shell_law(pages, "acme", [R.CLOSED[0]["name"], ex["stage_rows"][2][0], ex["rb_rows"][0][2]])


def test_tc_7486_shell_holds_no_board_text_all(pages):
    """TC-7486 (LLR-5987.4/2): the all-projects report → the closed rows' names and board are
    in the part, never in the shell."""
    _shell_law(pages, "all", [c["name"] for c in R.CLOSED] + [R.BOARD_NAME])


# =========================================================================== #
# LLR-5985.6's browser arm — the hostile pages in Chromium (R-E3-B9-21)
# =========================================================================== #
def _hostile_checks(o, keys) -> None:
    page = o.page
    page.hover("#s-postmortem")
    assert page.evaluate("typeof window.__x") == R.HOSTILE["window_x"]
    assert len(o.dialogs) == R.HOSTILE["dialogs"]
    assert page.evaluate(SECTION_HOLDS) == {"img": 0, "script": 0, "on": 0}
    text = page.text_content("#s-postmortem")
    for k in keys:
        assert views._plain_line(R.HOSTILE["fields"][k]) in text, k
    assert o.problems() == []


def test_tc_7480_hostile_pages_in_a_browser(ctx, pages, tmp_path):
    """TC-7480 (LLR-5985.6/6): the hostile project's report, the hostile board's all-projects
    report and a downloaded view of it, opened in Chromium → `window.__x` undefined, 0 dialogs,
    no `img`, `script` or `on*` attribute in `#s-postmortem`, each payload shown as text."""
    fields = list(R.HOSTILE["fields"])
    o = open_page(ctx, pages.f["hostile_project"])
    _hostile_checks(o, [k for k in fields if k != "board_name"])
    a = open_page(ctx, pages.f["hostile_all"])
    _hostile_checks(a, ["project_name", "board_name"])
    path, _ = fetch(a.page, "#dl-view", tmp_path)
    again = open_page(ctx, path)
    _hostile_checks(again, ["project_name", "board_name"])
