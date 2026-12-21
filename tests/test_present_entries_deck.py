"""incG4 (batch 2026-12-17-batch-03 · US-5704): the HTML deck `x` writes follows the
presentation's shown / hidden entries.

HLR-5737 / LLR-5737.1-.4 · AT-5737 · TC-6444 … TC-6447, TC-6457 — with entries shown each
project slide in scope lists every entry under `Entries` (no cap); hidden, no entry data
and no heading reach the file; a project the deck leaves out contributes nothing; the
write error keeps the shipped notice.
HLR-5738 / LLR-5738.1, LLR-5738.3 · AT-5738 · TC-6448, TC-6458, TC-6450 — every entry row
escaped through `report._e`, controls flattened.

Expected sections, items and rows are `incG4/examples/examples.json`'s (`deck`, `markup`,
`control`). `report_deck._entries` and `views.present_entries_data` are reached lazily;
the decks are written through the pilot's real `x`.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from followup_present_fixture import (APP, EX, FX, PORTAL, SMALL_P1, TODAY, dev_board,
                                      frozen, load, need, no_clipboard, open_present, press,
                                      project_rec, single_app, snapshot)

__all__ = ["frozen", "no_clipboard"]

# re-baselined for incR0b (R-OWN-9-2, R-E3-B9-3; LLR-5735.3 amended): a silent roadblock's
# LOG block and `x` deck token reads `NO FOLLOW-UP · <W>wd`, `<W>` its days without
# follow-up in working days on the fixture boards' own calendar
# (`r0b_fixture.rebase_tokens`); every other committed value as it is
from followup_present_fixture import settings as _fp_settings  # noqa: E402
from r0b_fixture import rebase_tokens, settings_calendar, wd_of  # noqa: E402,F401

_CAL = settings_calendar(_fp_settings())
EX = rebase_tokens(EX, TODAY, _CAL)

DECK = EX["deck"]


def _slides(page: str) -> dict[str, str]:
    """Each project slide's HTML by the project id in its `data-project` key."""
    out = {}
    for m in re.finditer(r'<section class="slide" data-project="([^"]*)">(.*?)</section>',
                         page, re.S):
        out[html.unescape(m.group(1)).rsplit(":", 1)[1]] = m.group(2)
    return out


def _deck(folder: Path) -> str:
    found = sorted((folder / "reports").glob("present-*.html"))
    assert len(found) == 1, found
    return found[0].read_text(encoding="utf-8")


def _entry_texts(*projects) -> list[str]:
    return [e.text for p in projects for e in p.entries]


# =========================================================================== #
# layer 0 — the section and the rows
# =========================================================================== #
def test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows(tmp_path):
    """TC-6444 / TC-6447 (LLR-5737.1, LLR-5737.4): Portal Acme's deck rows are `deck.rows`
    (all 11, no cap; Fixture P's Portal `deck.small_rows`); the section built from them is
    `deck.section` (`deck.heading` then the 11 `deck.items`); a key with no rows gives
    `deck.empty_section` (3/3)."""
    data = need("taskboard.views", "present_entries_data")
    section = need("taskboard.report_deck", "_entries")
    g = load(dev_board(tmp_path / "g.json"))
    rows = data(g, ("p-portal",), TODAY)
    assert rows == {"p-portal": DECK["rows"]}
    assert len(DECK["rows"]) == EX["entries"]["portal_entries_count"] > EX["entries"]["max_rows"]
    from followup_present_fixture import small_board
    p = load(small_board(tmp_path / "p.json"))
    assert data(p, ("sp1",), TODAY) == {"sp1": DECK["small_rows"]}
    html_ = section({"k:p-portal": DECK["rows"]}, "k:p-portal")
    assert html_ == DECK["section"]
    assert html_.startswith(DECK["heading"]) and all(i in html_ for i in DECK["items"])
    assert section({"k:p-portal": DECK["rows"]}, "k:p-app") == DECK["empty_section"]
    assert section({}, "k:p-portal") == DECK["empty_section"]


def test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped(tmp_path):
    """TC-6448 / TC-6458 (LLR-5738.1): the hostile deck row `markup.deck_row_plain` is the
    data's row for the hostile project, and its item is `markup.deck_item`
    (`markup.deck_row_escaped`: `&lt;script&gt;`, `&amp;`, `&quot;`) with no raw `<script>`
    or `<b>` (3/3)."""
    from followup_present_fixture import write_board
    data = need("taskboard.views", "present_entries_data")
    section = need("taskboard.report_deck", "_entries")
    board = load(write_board(tmp_path / "h.json", [project_rec(FX["HOSTILE_PROJECT"])]))
    rows = data(board, ("hp",), TODAY)["hp"]
    assert rows == [EX["markup"]["deck_row_plain"]]
    got = section({"k:hp": rows}, "k:hp")
    assert EX["markup"]["deck_item"] in got
    assert EX["markup"]["deck_row_escaped"] in got
    assert ("<script>" in got) is EX["markup"]["raw_script_in_escaped"]
    assert ("<b>" in got) is EX["markup"]["raw_bracket_in_escaped"]


def test_TC_6450_LLR_5738_3_a_control_row_in_the_deck_is_one_line(tmp_path):
    """TC-6450 (LLR-5738.3): the control text's deck row holds `control.flattened` and no
    control byte or newline (1/1)."""
    from followup_present_fixture import write_board
    data = need("taskboard.views", "present_entries_data")
    board = load(write_board(tmp_path / "c.json", [project_rec(FX["_control_project"])]))
    (row,) = data(board, ("cp",), TODAY)["cp"]
    assert EX["control"]["flattened"] in row
    assert not any(ord(ch) < 0x20 or ord(ch) == 0x7f for ch in row)


def test_LLR_5737_3_the_H_deck_dict_carries_no_entries(tmp_path):
    """LLR-5737.3 / HLR-3101 amended: a deck rendered from `report_html.extract` alone (H's
    dict, no `entries` key) holds no `Entries` heading and no entry text — shipped slides."""
    from taskboard import report_deck, report_html
    g = load(dev_board(tmp_path / "g.json"))
    d = report_html.extract([("dev", "Desarrollo", "sky", g)], {}, {}, TODAY)
    assert "entries" not in d
    page = report_deck.render(d)
    assert DECK["heading"] not in page
    assert not any(html.escape(t, quote=True) in page for t in _entry_texts(PORTAL))


# =========================================================================== #
# the pilot — `x` with entries shown and hidden
# =========================================================================== #
async def test_TC_6444_AT_5737_LLR_5737_1_x_with_entries_shown(tmp_path, frozen):
    """TC-6444 (LLR-5737.1): Fixture G view 1 at 118x30, `x` → Portal Acme's slide holds
    `deck.section` (the heading and all 11 `deck.items`) after its notes and before its
    footer (1/1)."""
    app = single_app(tmp_path / "g" / "board.json", [project_rec(PORTAL), project_rec(APP)])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "x")
    slide = _slides(_deck(tmp_path / "g"))["p-portal"]
    assert DECK["section"] in slide
    assert slide.index(DECK["section"]) < slide.index('<p class="foot">')
    assert [m for m in re.findall(r'<li class="entry">.*?</li>', slide)] == DECK["items"]


async def test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden(tmp_path, frozen):
    """TC-6445 (LLR-5737.2): `e` then `x` → the deck holds no `Entries` heading, no entry
    text (`Kickoff con Acme…`, `El proveedor…`, `María escribió…`), no `NO FOLLOW-UP`, no
    owner handle and no entry stage name; with entries shown the same deck holds them (2/2)."""
    texts = [html.escape(t, quote=True) for t in _entry_texts(PORTAL)]
    stages = {s.name for s in PORTAL.stages}
    owners = {f"@{e.owner}" for e in PORTAL.entries if e.owner}
    for hide, folder in ((True, "hidden"), (False, "shown")):
        app = single_app(tmp_path / folder / "board.json",
                         [project_rec(PORTAL), project_rec(APP)])
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await open_present(pilot)
            if hide:
                await press(pilot, "e")
            await press(pilot, "x")
        page = _deck(tmp_path / folder)
        found = [t for t in texts if t in page]
        if hide:
            assert DECK["heading"] not in page and "Entries" not in page
            assert found == [], found
            assert EX["entries"]["no_follow_up"] not in page
            assert not [o for o in owners if o in page]
            assert not [s for s in stages if html.escape(s) in page]
        else:
            assert DECK["heading"] in page and found == texts
            assert EX["entries"]["no_follow_up"] in page


def _attached(d: dict) -> set[str]:
    """The project ids the deck dict's `entries` attaches rows to — each key one of the
    deck's own project keys (`<board key>:<project id>`)."""
    keys = set(d.get("entries", {}))
    assert keys <= {p["key"] for p in d["projects"]}, (keys, [p["key"] for p in d["projects"]])
    return {k.rsplit(":", 1)[1] for k in keys}


async def test_TC_6446_TC_6457_AT_5737_LLR_5737_3_only_the_decks_scope(tmp_path, frozen,
                                                                       monkeypatch):
    """TC-6446 / TC-6457 (LLR-5737.3): view 1 on Portal Acme leaves App móvil's entries
    out; view 3 on Fixture P lists Portal Acme's `deck.small_rows`, and with App móvil
    hidden neither its slide nor its entries; an archived project's entries are absent; the
    board file and its history keep their bytes (3/3). The dict `x` hands the renderer
    attaches entries only under the deck's own project keys — Portal Acme alone in view 1;
    Fixture P's shown projects in view 3, never the hidden or the archived one (E5 mutant
    ruling F-2: the renderer looks rows up by its slides' keys, so the written bytes alone
    cannot show a scope read off the source board)."""
    from followup_present_fixture import write_board
    from taskboard import report_deck
    handed = []
    real_render = report_deck.render

    def spy(d):
        handed.append(d)
        return real_render(d)

    monkeypatch.setattr(report_deck, "render", spy)
    app = single_app(tmp_path / "v1" / "board.json", [project_rec(PORTAL), project_rec(APP)])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "x")
    page = _deck(tmp_path / "v1")
    assert not [t for t in _entry_texts(APP) if html.escape(t, quote=True) in page]
    assert len(handed) == 1 and _attached(handed[0]) == {PORTAL.id}
    from followup_present_fixture import CAMPAIGN
    archived = dict(project_rec(CAMPAIGN), archived=True)       # it holds a task, too
    p2 = FX["SMALL_P2"]
    for hidden, folder in ((False, "v3"), (True, "v3h")):
        path = tmp_path / folder / "board.json"
        app = single_app(path, [project_rec(SMALL_P1), project_rec(p2, show=not hidden),
                                archived])
        before = snapshot(path.parent)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await open_present(pilot, task="sp-pagos")
            await press(pilot, "3", "x")
        after = {k: v for k, v in snapshot(path.parent).items() if not k.startswith("reports")}
        assert after == before
        page = _deck(tmp_path / folder)
        slides = _slides(page)
        sp1 = slides["sp1"]
        items = re.findall(r'<li class="entry">(.*?)</li>', sp1)
        assert [html.unescape(i) for i in items] == DECK["small_rows"]
        assert ("sp2" in slides) is not hidden
        p2_in = [t for t in _entry_texts(p2) if html.escape(t, quote=True) in page]
        assert (p2_in == []) is hidden, p2_in
        assert CAMPAIGN.id not in slides
        assert not [t for t in _entry_texts(CAMPAIGN) if html.escape(t, quote=True) in page]
        shown = {SMALL_P1.id} | (set() if hidden else {p2.id})
        assert _attached(handed[-1]) == shown, (folder, handed[-1].get("entries"))


async def test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error(tmp_path, frozen,
                                                                           monkeypatch):
    """TC-6447 (LLR-5737.4): in view 3 a slide whose project has no entry holds no
    `Entries` heading; with the deck's write raising `PermissionError(13, "Permission
    denied")` the toast is `Report not (fully) written: <error>`, no offer is live and the
    board keeps its bytes (3/3)."""
    path = tmp_path / "e" / "board.json"
    bare = dict(project_rec(APP, entries=None), id="p-bare", name="Sin entradas")
    app = single_app(path, [project_rec(PORTAL), bare])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "3", "x")
    slides = _slides(_deck(path.parent))
    assert DECK["heading"] in slides["p-portal"]
    assert DECK["heading"] not in slides["p-bare"]
    err = PermissionError(13, "Permission denied")
    real = Path.write_text

    def deny(self, *a, **kw):
        if self.suffix == ".html":
            raise err
        return real(self, *a, **kw)

    app = single_app(tmp_path / "w" / "board.json", [project_rec(PORTAL), bare])
    before = snapshot(tmp_path / "w")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        monkeypatch.setattr(Path, "write_text", deny)
        await press(pilot, "x")
        monkeypatch.setattr(Path, "write_text", real)
        toasts = [n for n in app._notifications if n.title == "Report"]
        assert [str(n.message) for n in toasts] == [f"Report not (fully) written: {err}"]
        assert app._report_offer is None
    assert snapshot(tmp_path / "w") == before


async def test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup(tmp_path, frozen):
    """TC-6448 (LLR-5738.1): `x` on the hostile project's presentation writes a deck whose
    item is `markup.deck_item`, with no raw `<script>alert…` or `<b>Acme` and no external
    request (1/1)."""
    path = tmp_path / "h" / "board.json"
    hp = FX["HOSTILE_PROJECT"]
    app = single_app(path, [project_rec(hp)])
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot, task="t-hp")
        await press(pilot, "x")
    page = _deck(path.parent)
    assert EX["markup"]["deck_item"] in page
    assert '<script>alert("x")</script>' not in page and "<b>Acme" not in page
    assert not re.findall(r'(?:src|href)\s*=\s*["\']?https?:', page)


async def test_LLR_4502_1_x_holds_no_entry_of_a_hidden_task(tmp_path, frozen):
    """HLR-4502 / LLR-4502.1 as amended by incG4 (`01-requirements.md` § Amended canon:
    "the deck holds no entry of a hidden project/task"; E4 case rows): Fixture G view 1
    with `t-sso` hidden from the presentation, `x` with entries shown — the deck holds no
    item of the entry whose `task_id` is that task (Portal's `e7`), while Portal Acme's
    other entries are listed. Reading: "an entry of a hidden task" = an entry whose
    `task_id` names a task the presentation hides."""
    import json
    from taskboard.app import TaskboardApp
    path = dev_board(tmp_path / "g" / "board.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    for t in data["tasks"]:
        if t["id"] == "t-sso":
            t["show_in_present"] = False
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    hidden = [e for e in PORTAL.entries if e.task_id == "t-sso"]
    assert hidden, "Fixture G's Portal holds the entry that created t-sso"
    app = TaskboardApp(board_path=str(path), team_sync_interval=1e9)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "x")
    slide = _slides(_deck(tmp_path / "g"))["p-portal"]
    items = [html.unescape(i) for i in re.findall(r'<li class="entry">(.*?)</li>', slide)]
    assert not [i for i in items for e in hidden if e.text in i], items
    assert len(items) == len(PORTAL.entries) - len(hidden), items


async def test_TC_6450_LLR_5738_3_a_CR_LF_TAB_name_reaches_the_deck_flat(tmp_path, frozen):
    """TC-6450 (LLR-5738.3, E5 mutant ruling F-3): the control rows above carry the
    control in an entry's TEXT, which the entries reader already flattens. Here the PROJECT
    is named `Portal\\tAcme\\r\\nDos` and stage s3 `Integra\\r\\nción\\tfinal`: `x` with entries
    shown writes the project name flat — `Portal Acme Dos` on the cover's scope line, the
    overview and the slide head, no tab, CR or newline left in it — and every entry row
    on one line with the stage `Integra ción final` (3/3)."""
    import json
    from taskboard.app import TaskboardApp
    path = dev_board(tmp_path / "f" / "board.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    for p in data["projects"]:
        if p["id"] == PORTAL.id:
            p["name"] = "Portal\tAcme\r\nDos"
            for s in p["stages"]:
                if s["id"] == "s3":
                    s["name"] = "Integra\r\nción\tfinal"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    app = TaskboardApp(board_path=str(path), team_sync_interval=1e9)
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await open_present(pilot)
        await press(pilot, "x")
    page = _deck(tmp_path / "f")
    flat = "Portal Acme Dos"
    assert f'<span class="pname">{flat}</span>' in page
    assert f"<p class=\"scope\">Project {flat} on " in page
    assert page.count(f">{flat}</text>") >= 1                 # the overview's row label
    assert not re.search(r"Portal\s*Acme[\t\r\n]|Portal[\t\r\n]|Acme[\t\r\n]+Dos", page)
    items = [html.unescape(i)
             for i in re.findall(r'<li class="entry">(.*?)</li>', _slides(page)[PORTAL.id], re.S)]
    assert len(items) == len(PORTAL.entries), items
    assert not [i for i in items if any(ch in i for ch in "\t\r\n")], items
    assert any(i.endswith(" · Integra ción final") or " · Integra ción final · " in i
               for i in items), items
