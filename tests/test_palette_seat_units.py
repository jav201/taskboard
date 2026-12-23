"""incR0a — the palette's seat, search and texts at layer 0 (batch 2026-12-18-batch-02 · US-5901).

HLR-5901, HLR-5902, HLR-5903, HLR-5904, HLR-5905, HLR-5906 · LLR-5901.2, LLR-5901.4, LLR-5901.6,
LLR-5901.8, LLR-5902.1-.4, LLR-5902.8, LLR-5902.9, LLR-5903.7, LLR-5904.1, LLR-5905.1,
LLR-5905.4, LLR-5905.5, LLR-5906.1 · TC-7002, TC-7004, TC-7006-TC-7009, TC-7013, TC-7020,
TC-7022, TC-7023, TC-7026-TC-7028, TC-7053, TC-7055, TC-7056, TC-7059 (the layer-0 rows of
`incR0a/02-test-cases-R0a.md`; the pilot rows are in `test_palette_seat_app.py`).

Why it matters: the owner finds a command by typing a word he knows — English or Spanish, with
or without its accent, in any order — and reads where it works. If the provider painted a row
through the markup parser, folded only the case, ranked Textual's own commands above the seat,
or slowed down on a pasted wall of text, the palette would hide the command he typed or freeze;
if the seat bound `ctrl+p` twice, dropped it on the bar, or the README forgot it, the key-bar
law (every key that works is shown) would break.

The provider (`app.SeatCommands`) is asked exactly as Textual 8.2.8 asks it: `discover()` for an
empty query, `search(query.strip())` otherwise, its hits sorted by score, stably
(`CommandPalette._refresh_command_list`). Every expected value is read from `examples.json`,
the audit or the base's key bar; the product's new names are reached lazily, so each node
fails RED on the base tree on its own.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

import palette_fixture as fx
import plan_view_fixture as pf
from palette_fixture import EX, ex, km, more
from taskboard import keymap

_INC10A = json.loads(
    (Path(__file__).resolve().parents[1] / ".dev-flow" / "2026-12-21-batch-01"
     / "inc10A" / "examples" / "examples.json").read_text(encoding="utf-8"))
_SPANISH_REMOVED = set(_INC10A["palette"]["retired_spanish"])
_SPANISH_S_ONLY = {"4  Kanban", "9  People"}


async def _app(tmp_path, monkeypatch):
    app, _built = fx.start(tmp_path, monkeypatch)
    return app


def _plain(visual) -> str:
    return visual.plain if hasattr(visual, "plain") else str(visual)


async def _discover(app) -> list:
    prov = fx.seat_commands()(app.screen)
    return [h async for h in prov.discover()]


async def _search(app, query: str) -> list:
    """The hits Textual lists for `query`: `discover()` when the stripped query is empty, else
    `search(stripped)`; sorted by score, highest first, stably."""
    prov = fx.seat_commands()(app.screen)
    q = query.strip()
    hits = [h async for h in (prov.search(q) if q else prov.discover())]
    return sorted(hits, key=lambda h: h.score, reverse=True)


def _rows(hits) -> list[str]:
    return [_plain(h.prompt) for h in hits]


# =========================================================================== #
# LLR-5901.2 · LLR-5901.4 — the rows as discovered
# =========================================================================== #
async def test_tc_7002_row_text_is_plain(tmp_path, monkeypatch):
    """TC-7002 (LLR-5901.2/2, partial): every seat hit `discover()` yields in the kanban is a
    plain `Text` — so Textual paints it with `Content.from_rich_text`, never through the markup
    parser — reading `<key>  <name>` (`palette.kanban.rows`), with no style span.
    NC paint through markup (a `str` prompt): `[  Phase−` is not a `Text`: RED."""
    from rich.text import Text
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        hits = await _discover(app)
        want = ex("palette", "kanban", "rows")
        seat = hits[:len(want)]
        assert all(isinstance(h.prompt, Text) for h in seat), \
            [type(h.prompt).__name__ for h in seat[:5]]
        assert [h.prompt.plain for h in seat] == want
        assert [h.prompt.plain for h in seat if h.prompt.spans] == []


def test_tc_7004_palette_rows_layer0():
    """TC-7004 (LLR-5901.4, LLR-5901.1, LLR-5901.7; layer 0, partial beside the pilot's
    TC-7004): `keymap.palette_rows(view)` paints `palette.<view>.rows` in each of the 10 views
    (live rows first, universal first, then seat order; `^p` never), and
    `palette_rows("kanban", home=True)` paints `palette.home.rows` (no `B  Boards`).
    NC seat order alone: the gantt lists `s  Sort` before `F  Focus`: RED."""
    palette_rows = km("palette_rows")
    for view in fx.VIEWS:
        got = [f"{k.show}  {k.label}" for k in palette_rows(view)]
        assert got == ex("palette", view, "rows"), view
        assert len(got) == ex("seat_r0a", "palette_rows")
    home = [f"{k.show}  {k.label}" for k in palette_rows("kanban", home=True)]
    assert home == ex("palette", "home", "rows")
    assert len(home) == ex("seat_r0a", "palette_rows_home")


# =========================================================================== #
# LLR-5901.6 — Textual's commands ranked by the same tiers, after the seat
# =========================================================================== #
@pytest.mark.parametrize("query", ["theme", "keys", "quit"])
async def test_tc_7053_textual_rows_by_tier(tmp_path, monkeypatch, query):
    """TC-7053 (LLR-5901.6/1 [titles], partial): `theme` → `Theme`, `keys` → `Keys`, `quit` →
    `q  Quit` alone (Textual's `Quit` is not re-listed) — `search_more`.
    NC re-list every Textual command: `quit` lists `q  Quit` and `Quit`: RED."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        assert _rows(await _search(app, query)) == more(query)


# =========================================================================== #
# LLR-5901.8 — a help line is escaped before Textual reads it as markup
# =========================================================================== #
async def test_tc_7055_help_line_escaped(tmp_path, monkeypatch):
    """TC-7055 (LLR-5901.8/1): a view-scoped row's help holding `help_markup.raw` (`works in
    [b]Kanban[/b]`) paints as written (`help_markup.painted_escaped`) once Textual reads it as
    markup, as `CommandPalette._gather_commands` does (`Content.from_markup(hit.help)`); every
    help line of `palette.kanban.help` paints as written too.
    NC hand the help to Textual unescaped: it paints `help_markup.painted_unescaped`: RED."""
    from textual.content import Content
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        hits = (await _discover(app))[:ex("seat_r0a", "palette_rows")]     # the seat's hits
        want = ex("palette", "kanban", "help")
        got = {_plain(h.prompt): Content.from_markup(h.help).plain for h in hits if h.help}
        assert got == want
        # the hostile one: the row's views read back as markup-looking text
        raw = ex("help_markup", "raw")
        hostile = raw[len(fx.help_prefix()):]
        works_in = km("works_in")

        def hostile_works_in(key):
            _views, keys = works_in(key)
            return hostile, keys
        monkeypatch.setattr(keymap, "works_in", hostile_works_in)
        app_mod = sys.modules["taskboard.app"]
        if getattr(app_mod, "works_in", None) is works_in:
            monkeypatch.setattr(app_mod, "works_in", hostile_works_in)
        hits = (await _discover(app))[:ex("seat_r0a", "palette_rows")]
        helps = {Content.from_markup(h.help).plain for h in hits if h.help}
        assert helps == {ex("help_markup", "painted_escaped")}, helps
        assert ex("help_markup", "painted_unescaped") not in helps


# =========================================================================== #
# LLR-5902.1-.4, .8, .9 — the search
# =========================================================================== #
async def test_tc_7006_owner_words_search(tmp_path, monkeypatch):
    """TC-7006 (LLR-5902.1/2, amended by LLR-6001.1/.2 inc10A): English owner words match in all
    10 views; retired Spanish aliases return empty."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        for view in fx.VIEWS:
            await fx.enter(pilot, app, view)
            for word in EX["owner_words"]:
                want = [] if word in _SPANISH_REMOVED else ex("search", view, word)
                assert _rows(await _search(app, word)) == want, (view, word)


@pytest.mark.parametrize("arm", ["key-case", "order"])
async def test_tc_7007_tiers(tmp_path, monkeypatch, arm):
    """TC-7007 (LLR-5902.2/1 [key-case], /2 [order], amended by LLR-6001.1 inc10A): `'Q'` →
    `Q  New project`, `q  Quit`; `'q'` → `q  Quit`, `Q  New project`; `focus` and `proj` in tier
    order (`search_more`). Each English seat row of `'s'` has its tier."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        for q in (("Q", "q") if arm == "key-case" else ("focus", "proj")):
            want = [r for r in more(q) if not (q in ("Q", "q") and r == "5  Focus")]
            assert _rows(await _search(app, q)) == want, q
    if arm == "order":
        palette_tier = km("palette_tier")
        from taskboard.keymap import KEYMAP
        seat = {f"{k.show}  {k.label}": k for k in KEYMAP}
        for row, tier in ex("search_s_tiers").items():
            if row in seat:
                want_tier = 0 if row in _SPANISH_S_ONLY else tier
                assert palette_tier(seat[row], fx.clean("s"), fx.fold("s")) == want_tier, row


@pytest.mark.parametrize("arm", ["seat"])
def test_tc_7008_names_and_words(arm):
    """TC-7008 (LLR-5902.3/1 [seat], amended by LLR-6001.1 inc10A): `Q` is named
    `seat_r0a.q_label.after`; the seat rows carry only English/key-name extra words
    (`inc10A` `palette.words`, 8 rows) and every other row none; `Key.words` defaults to none."""
    q = [k for k in keymap.KEYMAP if k.keys == ex("seat_shipped", "q_row", "keys")]
    assert [k.label for k in q] == [ex("seat_r0a", "q_label", "after")]
    words = {k.show: list(k.words) for k in keymap.KEYMAP if getattr(k, "words", ())}
    # Amended by inc11B (LLR-6110.1): `D Project info` adds English-only search words.
    want_words = {**_INC10A["palette"]["words"],
                  fx.INC11B_SEAT["show"]: list(fx.INC11B_SEAT["words"])}
    assert words == want_words
    assert words["y"] == ["tray"]
    assert keymap.Key("x", "x", "x", "x").words == ()


async def test_tc_7059_keys_named_as_words(tmp_path, monkeypatch):
    """TC-7059 (LLR-5902.3/4): the keys named as words find their rows first —
    `search_keynames_first` (`tab` → `⇥  Layout`, `enter` → `↵  Details`, `delete` →
    `del  Del`, …).
    NC no key-name words: `tab` finds nothing: RED."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        for word, first in ex("search_keynames_first").items():
            got = _rows(await _search(app, word))
            assert got and got[0] == first, (word, got[:3])


@pytest.mark.parametrize("arm", ["escape"])
async def test_tc_7009_controls(tmp_path, monkeypatch, arm):
    """TC-7009 (LLR-5902.4/2 [escape], partial): `'pl\\x1b[31man'` → no row (the escape byte
    removed, the rest literal) and `'pl\\x00an'` → `p  Plan` (`search_more`).
    NC match the raw query: `'pl\\x00an'` lists nothing: RED."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        for q in ("pl\x1b[31man", "pl\x00an"):
            assert _rows(await _search(app, q)) == more(q), repr(q)


async def test_tc_7011_spaces_search_direct(tmp_path, monkeypatch):
    """TC-7011 (LLR-5902.6/1, partial; R-E4-B9-11): `SeatCommands.search` called directly —
    Textual strips the typed query before the provider sees it (`event.value.strip()`), so
    the pilot arm cannot reach the provider's own cleaning; these calls do. `'   '` lists
    every row as with no text (`search_more["'   '"]`, 78). The *Cleaned* query (§
    Definitions: outer whitespace trimmed, inner runs one space) is what the tiers read:
    `'  NEW   Project '` lists `search_more["'  NEW   Project '"]` (`Q  New project`), the
    whitespace never matched as text. (`'   '` alone cannot show the NC: `models._fold`
    strips too, so the folded query is empty either way — mutfix b9.)
    NC match the spaces as text (not trimmed, one substring): `'  NEW   Project '` lists no
    row: RED."""
    app = await _app(tmp_path, monkeypatch)
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        prov = fx.seat_commands()(app.screen)
        got = {}
        for q in ("   ", "  NEW   Project "):
            hits = [h async for h in prov.search(q)]
            got[q] = _rows(sorted(hits, key=lambda h: h.score, reverse=True))
    assert got["   "] == more("   ")
    assert got["  NEW   Project "] == more("  NEW   Project ") != []


async def test_tc_7013_long_query_timed(tmp_path, monkeypatch):
    """TC-7013 (LLR-5902.8/1): the provider's search of 10,000 `x` in the kanban → no row, best
    of 3 under 0.1 s (the query is cleaned and folded once, C-R0a-2; the mirror took
    `search_timing_mirror_s`). Runs on the CI's windows-latest too.
    NC Textual's fuzzy `Matcher` over the query: over 0.1 s: RED."""
    app = await _app(tmp_path, monkeypatch)
    query = "x" * 10_000
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        prov = fx.seat_commands()(app.screen)
        times, rows = [], None
        for _ in range(3):
            t0 = time.perf_counter()
            rows = [h async for h in prov.search(query)]
            times.append(time.perf_counter() - t0)
    pf.timed_lines("TC-7013", 0.1, times)
    assert _rows(rows) == more(query) == []
    assert min(times) < 0.1, times


async def test_tc_7056_accents_ignored_tier(tmp_path, monkeypatch):
    """TC-7056 (LLR-5902.9/2, amended by LLR-6001.1 inc10A): folding by `str.casefold` alone
    finds nothing for accented English queries (`plán`, `nótices`, `métrics`); the provider's
    accent-blind fold matches their rows first with tier > 0.
    NC fold by casefold alone: `plán` finds nothing: RED."""
    app = await _app(tmp_path, monkeypatch)
    palette_tier = km("palette_tier")
    async with app.run_test(size=(118, 30)) as pilot:
        await pf.boot(pilot, app)
        for word, want in (("plán", "p  Plan"), ("nótices", "y  Notices"),
                           ("métrics", "r  Postmortem")):
            got = _rows(await _search(app, word))
            assert got and got[0] == want, (word, got[:3])
            assert palette_tier(fx.seat_row(got[0]), fx.clean(word), fx.fold(word)) > 0


# =========================================================================== #
# LLR-5903.7 — the join of views and keys; the refusal texts
# =========================================================================== #
def test_tc_7020_join():
    """TC-7020 (LLR-5903.7/1, partial): `works_in(key)` joins the row's views and their keys in
    the view keys' order — one (`join_or.one`), two (`join_or.two`), six (`join_or.six`) — and
    `refuse_view`/`refuse_screen` are `refuse_view.<show>`/`refuse_screen.<show>` for every row;
    each help line of `palette.kanban.help` is the help prefix and the views.
    NC join with `and`: `Gantt and Kanban`: RED."""
    works_in, refuse_view, refuse_screen = km("works_in"), km("refuse_view"), km("refuse_screen")
    help_ = ex("palette", "kanban", "help")
    prefix = fx.help_prefix()
    joins = {}
    for row, line in help_.items():
        k = fx.seat_row(row)
        views, keys = works_in(k)
        assert prefix + views == line, row
        assert refuse_view(k) == ex("refuse_view", k.show), row
        assert keys in refuse_view(k), row
        joins[views] = row
    for which in ("one", "two", "six"):
        assert ex("join_or", which) in joins, which
    esc = fx.by_show("esc")
    assert refuse_view(esc) == ex("refuse_view", "esc")
    for show, text in ex("refuse_screen").items():
        assert refuse_screen(fx.by_show(show)) == text, show


# =========================================================================== #
# LLR-5904.1 — one palette class
# =========================================================================== #
def test_tc_7022_one_palette_class():
    """TC-7022 (LLR-5904.1/2, partial): `taskboard.modals` has no `CommandPalette` (the help's
    own list retired, R-OWN-9-1); the help's hint row stays as the requirement quotes it.
    NC keep `modals.CommandPalette`: RED."""
    import inspect

    from taskboard import modals
    assert not hasattr(modals, "CommandPalette")
    hint = fx.requirement_quote("the help's hint row stays `", "`")
    assert hint in inspect.getsource(modals.HelpModal)


# =========================================================================== #
# LLR-5905.1 — `ctrl+p` in the seat; LLR-5905.4 — the key bar; LLR-5905.5 — the README
# =========================================================================== #
def test_tc_7023_ctrl_p_in_the_seat():
    """TC-7023 (LLR-5905.1/1): the seat row `seat_r0a.ctrl_p_row` at index
    `seat_r0a.ctrl_p_index` (right after `B Boards`), `seat_r0a.rows` rows; the generated
    bindings hold exactly one `command_palette`, a priority one on `ctrl+p`.
    NC no seat row: Textual's own binding, and `^p` on no Global line: RED."""
    want = ex("seat_r0a", "ctrl_p_row")
    i = ex("seat_r0a", "ctrl_p_index")
    assert len(keymap.KEYMAP) == ex("seat_r0a", "rows")
    k = keymap.KEYMAP[i]
    got = {f: (list(getattr(k, f)) if f in ("views", "words") and getattr(k, f) is not None
               else getattr(k, f, None)) for f in want}
    assert got == want
    assert keymap.KEYMAP[i - 1].action == "boards"
    binds = [b for b in keymap.app_bindings() if b.action == "command_palette"]
    assert [(b.key, b.priority) for b in binds] == [(want["keys"], True)]


def test_tc_7026_key_bar_unchanged():
    """TC-7026 (LLR-5905.4/1): with `^p` in the seat, `key_bar_plain(w, view, layer)` equals
    the base's bar (`palette_seat_keybar_base.json`, read off `b59f502`) for w ∈ {80, 118, 194,
    196}, the 10 views and both layers — 80 cases — and `^p` is on no bar.
    NC `bar=True` on the `^p` row: `^p Palette` on every bar: RED."""
    assert any(k.action == "command_palette" for k in keymap.KEYMAP), "no ^p seat row"
    base = fx.KEYBAR_BASE
    n = 0
    for view in base["views"]:
        for w in base["widths"]:
            for layer in base["layers"]:
                got = keymap.key_bar_plain(w, view, layer)
                assert got == base["bars"][view][str(w)][layer], (view, w, layer)
                assert "^p" not in got.split()
                n += 1
    assert n == 80


def _readme_row() -> str:
    """LLR-5905.5's row as amended by LLR-6001.4 (inc10A: English-only palette)."""
    return _INC10A["palette"]["readme_ctrl_p_row"]


def test_tc_7027_readme_row():
    """TC-7027 (LLR-5905.5/1): the README's `## Keys` table holds LLR-5905.5's `ctrl+p` row
    once, after the `B` row.
    NC no README row: RED."""
    row = _readme_row()
    lines = fx.README.read_text(encoding="utf-8").splitlines()
    keys = lines[lines.index("## Keys"):]
    assert keys.count(row) == 1, row
    b_row = next(i for i, ln in enumerate(keys) if ln.startswith("| `B` |"))
    assert keys.index(row) > b_row


def test_tc_7027_readme_law():
    """TC-7027 (LLR-5905.5/2): with the `^p` row in the seat, the law guard
    `test_the_readme_keybinding_table_matches_the_seat` passes (the README documents it).
    NC no README row: the law guard fails on `^p`: RED."""
    assert any(k.keys == ex("seat_r0a", "ctrl_p_row", "keys") for k in keymap.KEYMAP), \
        "no ctrl+p seat row"
    import test_keymap
    test_keymap.test_the_readme_keybinding_table_matches_the_seat()


# =========================================================================== #
# LLR-5906.1 — the key forms reach the seat's binding
# =========================================================================== #
@pytest.mark.parametrize("form", ["windows", "kitty"])
def test_tc_7028_key_forms(form):
    """TC-7028 (LLR-5906.1/1 [windows], /2 [kitty], partial): Textual's `XTermParser` reads
    Windows Terminal's byte 0x10 and kitty's `CSI 112;5 u` as `probe-ctrl-p.txt` recorded
    (`ctrl+p`), and that key is the seat's priority binding for `command_palette`.
    NC bind `ctrl+shift+p`: neither form triggers it: RED."""
    from textual import events
    from textual._xterm_parser import XTermParser
    cases = fx.probe_cases()
    name, seq, want = next(c for c in cases
                           if ("0x10" in c[0] if form == "windows"
                               else c[0] == "kitty CSI 112;5 u"))
    parser = XTermParser()
    got = [(e.key, e.character) for e in list(parser.feed(seq)) + list(parser.feed(""))
           if isinstance(e, events.Key)]
    assert got == want, (name, got)
    bound = {k.strip(): b for b in keymap.app_bindings() for k in b.key.split(",")}
    key = got[0][0]
    assert key in bound and bound[key].action == "command_palette", (key, name)
    assert bound[key].priority is True
