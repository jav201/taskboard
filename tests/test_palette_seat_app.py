"""incR0a — one palette on `ctrl+p`, and the `?` legends, through the pilot (batch
2026-12-18-batch-02 · US-5901).

AT-5901..AT-5906 (TC-7044..TC-7049) · HLR-5901..HLR-5906 · LLR-5901.1-.5, .7, .8,
LLR-5902.1-.7, .9, .10, LLR-5903.1-.6, .8, LLR-5904.1, LLR-5905.1-.3, LLR-5906.2, .3 ·
TC-7001-TC-7012, TC-7014-TC-7019, TC-7021-TC-7025, TC-7029, TC-7030, TC-7053-TC-7057 (the pilot
rows of `incR0a/02-test-cases-R0a.md`; the layer-0 rows are in `test_palette_seat_units.py`).

Why it matters: the owner's standing rule — «la paleta que aparecen con control+p ... me ha
ayudado mucho a buscar comandos cuando los necesito, sólo que revisa bien como escribirlos o
manejarlos porque tenemos bindings que aplican según la vista». If `ctrl+p` listed Textual's
four commands only, a word he types (`avisos`, `nuevo proyecto`, `reunion`) found nothing, a
command chosen in a view where it does not work did nothing and said nothing, or a letter
chosen over the capture pad or the Plan ran a board command behind his typing, the palette he
relies on would lie to him.

Every test drives the real `TaskboardApp` by keys (`ctrl+p`, `?`, typing, `↓`, `↵`) and reads
Textual's own `CommandPalette` (its `CommandList` rows as painted, their help lines) and the
app's own notices. Every expected value is read from `incR0a/examples/examples.json` or the E1
audit (`incR0/audit/`); none is retyped. On the base tree `ctrl+p` opens Textual's palette with
its system commands only and `? ?` opens the help's own list, so each node fails RED there.
"""
from __future__ import annotations

import pytest

import palette_fixture as fx
import plan_view_fixture as pf
from palette_fixture import EX, ex, more

SMALL = (118, 30)            # the owner's split pane; the palette does not depend on the size
VIEW_IDS = fx.VIEWS


def _title() -> str:
    return ex("palette_title")


def _refusal(text: str) -> tuple:
    """A palette refusal as `notify` receives it (LLR-5903.6)."""
    return (text, _title(), "warning", False)


def _row_of(show: str) -> str:
    """The palette row of the seat key shown `show` (read off `palette.kanban.rows`)."""
    hits = [r for r in ex("palette", "kanban", "rows") if r.split("  ", 1)[0] == show]
    assert len(hits) == 1, (show, hits)
    return hits[0]


def _light(app) -> tuple:
    return (fx.stack(app), app.view_mode, fx.board_print(app))


async def _restore(pilot, app, depth: int = 1):
    """Back to `depth` screens, the panel closed (test housekeeping between choices)."""
    for _ in range(8):
        if len(app.screen_stack) <= depth:
            break
        await pf.press(pilot, "escape")
    while len(app.screen_stack) > depth:
        app.pop_screen()
        await pf.settle(pilot)
    if fx.panel_open(app):
        await pf.press(pilot, "y")


# =========================================================================== #
# HLR-5901 — the palette lists the seat
# =========================================================================== #
@pytest.mark.parametrize("arm", ["views", "screens"])
async def test_tc_7001_rows_in_every_context(tmp_path, monkeypatch, arm):
    """TC-7001 (LLR-5901.1/1 [views], /2 [screens]): with no text typed, `ctrl+p` lists every
    seat row but `^p Palette` — `seat_r0a.palette_rows` (75) — in each of the 10 views and the
    lens, and over the capture pad, the Plan, the New project form, the agenda, the people
    directory, the milestone classes, the added list, the presentation and the tag picker
    (`gate_screens.<ctx>.listed`).
    NC list only the rows live in the view (the shipped `palette_commands`): the gantt lists
    66: RED."""
    n = ex("seat_r0a", "palette_rows")
    if arm == "views":
        app, _b = fx.start(tmp_path, monkeypatch)
        async with app.run_test(size=SMALL) as pilot:
            await pf.boot(pilot, app)
            for ctx in VIEW_IDS + ["lens"]:
                if ctx == "lens":
                    await fx.enter(pilot, app, "kanban")
                await fx.enter(pilot, app, ctx)
                await fx.open_palette(pilot)
                seat = fx.heads(app)[:n]
                assert sorted(seat) == sorted(fx.rows_for(ctx)), ctx
                assert "^p  Palette" not in fx.heads(app)
                await pf.press(pilot, "escape")
        return
    for ctx in [c for c in fx.OTHER if c != "home"]:
        app, _b = fx.start(tmp_path / ctx, monkeypatch)
        async with app.run_test(size=SMALL) as pilot:
            await pf.boot(pilot, app)
            await fx.enter(pilot, app, ctx)
            await fx.open_palette(pilot)
            got = fx.heads(app)
            seat = [r for r in got if r not in fx.tail_for(ctx)]
            assert len(seat) == fx.gs(ctx, "listed") == n, ctx
            assert sorted(seat) == sorted(fx.rows_for(ctx)), ctx


async def test_tc_7002_row_text(tmp_path, monkeypatch):
    """TC-7002 (LLR-5901.2/1): the kanban's rows read `<key>  <name>` as plain text —
    `palette.kanban.rows`, 75/75 (`?  Map`, `[  Phase−`, `^s  Save` among them).
    NC one space between key and name: `?  Map` reads `? Map`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        want = ex("palette", "kanban", "rows")
        assert fx.heads(app)[:len(want)] == want


@pytest.mark.parametrize("arm", ["scoped", "none"])
async def test_tc_7003_help_lines(tmp_path, monkeypatch, arm):
    """TC-7003 (LLR-5901.3/1 [scoped], /2 [none]): each view-scoped row carries the help line
    `palette.kanban.help` (22: `s  Sort` → `works in Kanban`, `F  Focus` → `works in Gantt or
    Kanban`, …); the 53 other seat rows carry none.
    NC keep the `views` tuple's own order: `F  Focus` reads `works in Kanban or Gantt`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        want = ex("palette", "kanban", "help")
        seat = fx.listed(app)[:ex("seat_r0a", "palette_rows")]
        if arm == "scoped":
            assert {r: h for r, h in seat if r in want} == want
        else:
            bare = [(r, h) for r, h in seat if r not in want]
            assert len(bare) == ex("seat_r0a", "palette_rows") - len(want)
            assert [r for r, h in bare if h] == []


@pytest.mark.parametrize("arm", ["views", "plan"])
async def test_tc_7004_discovery_order(tmp_path, monkeypatch, arm):
    """TC-7004 (LLR-5901.4/1 [views], /2 [plan]): with no text typed the seat rows are in
    `palette.<view>.rows` order — the rows live in the view first, universal first, then seat
    order; then the others — in each of the 10 views; over the Plan, the current view's
    (the kanban's) order.
    NC seat order alone: the gantt's `s  Sort` before `F  Focus`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for ctx in (VIEW_IDS if arm == "views" else ["plan"]):
            await fx.enter(pilot, app, ctx)
            await fx.open_palette(pilot)
            want = fx.rows_for(ctx)
            assert fx.heads(app)[:len(want)] == want, ctx
            await pf.press(pilot, "escape")


@pytest.mark.parametrize("arm", ["kanban", "plan", "no-second-quit"])
async def test_tc_7005_textual_rows_after(tmp_path, monkeypatch, arm):
    """TC-7005 (LLR-5901.5/1 [kanban], /2 [plan], /3 [no-second-quit]): after the seat rows,
    Textual's own commands but `Quit`, `Maximize` and `Minimize`, by title (`textual_listed`);
    over the Plan Textual offers `Maximize` too (`gate_screens.plan.textual_offered`) and it is
    not listed; `quit` lists one row, `q  Quit` (`search_more`).
    NC re-list every command Textual offers: over the Plan `Maximize` is listed, whose `esc`
    closes the Plan: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        ctx = "plan" if arm == "plan" else "kanban"
        if arm == "plan":
            await fx.enter(pilot, app, "plan")
            offered = [c.title for c in app.get_system_commands(app.screen)]
            assert sorted(offered) == sorted(fx.gs("plan", "textual_offered"))
        await fx.open_palette(pilot)
        n = len(fx.rows_for(ctx))
        if arm == "no-second-quit":
            await fx.put_query(pilot, "quit")
            assert fx.heads(app) == more("quit")
        else:
            assert fx.heads(app)[n:] == fx.tail_for(ctx)
            assert not set(fx.DROPPED) & set(fx.heads(app))


@pytest.mark.parametrize("arm", ["after-seat", "no-maximize"])
async def test_tc_7053_textual_rows_by_tier(tmp_path, monkeypatch, arm):
    """TC-7053 (LLR-5901.6/2 [after-seat], /3 [no-maximize]): `s` typed in the kanban lists
    `search_more['s']`, `Screenshot` at `search_s_screenshot_index`, right after the last
    tier-2 seat row (`search_s_seat_tier2_last`); `max` over the Plan lists no row
    (`search_max_over_plan`) and Textual says `No matches found`.
    NC yield Textual's commands before the seat's: `s` lists `Screenshot` before
    `8  Standup`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if arm == "after-seat":
            await fx.open_palette(pilot)
            await fx.type_query(pilot, "s")
            got = fx.heads(app)
            assert got == more("s")
            assert got.index("Screenshot") == ex("search_s_screenshot_index")
            assert got.index("Screenshot") == ex("search_s_seat_tier2_last") + 1
        else:
            await fx.enter(pilot, app, "plan")
            await fx.open_palette(pilot)
            await fx.type_query(pilot, "max")
            assert fx.heads(app) == ex("search_max_over_plan") == []
            assert await fx.wait_no_matches(pilot)


async def test_tc_7054_no_boards_row_on_the_home(tmp_path, monkeypatch):
    """TC-7054 (LLR-5901.7/1): over the boards home the palette lists `palette.home.rows`
    (`gate_screens.home.listed`, 74), no `B  Boards`.
    NC list it: chosen on the home it says `refuse_screen.B` on the home itself: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.enter(pilot, app, "home")
        await fx.open_palette(pilot)
        want = ex("palette", "home", "rows")
        got = fx.heads(app)
        assert got == want + fx.tail_for("home")
        assert len(want) == fx.gs("home", "listed") == ex("seat_r0a", "palette_rows_home")
        assert _row_of("B") not in got


async def test_tc_7055_help_line_escaped_in_the_palette(tmp_path, monkeypatch):
    """TC-7055 (LLR-5901.8/2): every help line of `palette.kanban.help` paints as written in the
    open palette (Textual reads a help line as markup).
    NC hand the help line to Textual unescaped: a help holding markup loses it: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        want = ex("palette", "kanban", "help")
        seat = fx.listed(app)[:ex("seat_r0a", "palette_rows")]
        assert {r: h for r, h in seat if h} == want


async def test_at_5901_the_palette_lists_the_seat_everywhere(tmp_path, monkeypatch):
    """AT-5901 (HLR-5901, LLR-5901.1-.8; TC-7044): `ctrl+p` in the kanban, the gantt, the flow,
    the lens, the home, the capture pad, the Plan and the agenda lists the seat rows in
    `palette.<view>.rows` order (74 over the home, no `B  Boards`), each help line as
    `palette.<view>.help`, then `Keys`, `Screenshot`, `Theme`.
    NC the shipped `App.COMMANDS`: the kanban lists `Keys`, `Quit`, `Screenshot`, `Theme`
    only: RED."""
    for ctx in ("kanban", "gantt", "flow", "lens", "home", "capture", "plan", "all-agenda"):
        app, _b = fx.start(tmp_path / ctx, monkeypatch)
        async with app.run_test(size=SMALL) as pilot:
            await pf.boot(pilot, app)
            await fx.enter(pilot, app, ctx)
            await fx.open_palette(pilot)
            helps = ex("palette", ctx if ctx in fx.VIEW_KEY else "kanban", "help")
            rows = fx.rows_for(ctx)
            got = fx.listed(app)
            assert got[:len(rows)] == [(r, helps.get(r, "")) for r in rows], ctx
            assert [r for r, _h in got[len(rows):]] == fx.tail_for(ctx), ctx


# =========================================================================== #
# HLR-5902 — finding a command
# =========================================================================== #
async def test_tc_7006_owner_words(tmp_path, monkeypatch):
    """TC-7006 (LLR-5902.1/1): in each of the 10 views, `plan` → `p  Plan`; `new project`,
    `nuevo proyecto`, `proyecto nuevo` → `Q  New project`; `notices`, `tray`, `avisos`,
    `bandeja` → `y  Notices` — `search.<view>.<word>`, 80/80.
    NC match the label and key only (the shipped filter): `tray`, `avisos`, `bandeja` and
    `nuevo proyecto` list nothing: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await fx.open_palette(pilot)
            for word in EX["owner_words"]:
                await fx.put_query(pilot, word)
                assert fx.heads(app) == ex("search", view, word), (view, word)
            await pf.press(pilot, "escape")


async def test_tc_7007_tiers_in_the_palette(tmp_path, monkeypatch):
    """TC-7007 (LLR-5902.2/3): `Q` typed in the palette lists `search_more['Q']` — `Q  New
    project` first (the key, case kept), then `q  Quit`, then `5  Focus` (its word `enfoque`).
    NC compare the key case-folded: `q  Quit` first: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await fx.type_query(pilot, "Q")
        assert fx.heads(app) == more("Q")


@pytest.mark.parametrize("arm", ["painted", "spanish"])
async def test_tc_7008_names_and_words(tmp_path, monkeypatch, arm):
    """TC-7008 (LLR-5902.3/2 [painted], /3 [spanish]): `avisos` and `AVISOS` find the row that
    reads `y  Notices` and paints none of its words (`seat_r0a.y_words`); each Spanish view word
    typed finds its row first, its first three as `search_es` (`carriles` → `1  Lanes`,
    `ajustes` → `0  Setup`, …).
    NC paint the extra words: the row reads `y  Notices (tray, avisos, bandeja)`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        if arm == "painted":
            for q, want in (("avisos", ex("search", "kanban", "avisos")),
                            ("AVISOS", more("AVISOS"))):
                await fx.put_query(pilot, q)
                got = fx.listed(app)
                assert [r for r, _h in got] == want == [_row_of("y")], q
                painted = " ".join(r + " " + h for r, h in got)
                assert not [w for w in ex("seat_r0a", "y_words") if w in painted], painted
        else:
            for word, first3 in ex("search_es").items():
                await fx.put_query(pilot, word)
                got = fx.heads(app)
                assert got[:3] == first3 and got[0] == ex("search_es_first", word), word


@pytest.mark.parametrize("arm", ["nul"])
async def test_tc_7009_controls(tmp_path, monkeypatch, arm):
    """TC-7009 (LLR-5902.4/1 [nul]): `pl\\x00an` pasted into the palette's field lists
    `search_more['pl\\x00an']` (`p  Plan`): the control character is removed before matching.
    NC match the raw query: nothing listed: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    q = "pl\x00an"
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await fx.paste_query(pilot, q)
        assert fx.the_input(app).value == q
        assert fx.heads(app) == more(q)


async def test_tc_7010_markup_is_literal(tmp_path, monkeypatch):
    """TC-7010 (LLR-5902.5/1): `[b]plan[/b]` typed lists no row (`search_more`), Textual says
    `No matches found`, and nothing raises (the palette is still open over the main screen).
    NC read the query as markup: it finds `p  Plan`: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    q = "[b]plan[/b]"
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await fx.put_query(pilot, q)
        assert fx.heads(app) == more(q) == []
        assert await fx.wait_no_matches(pilot)
        assert fx.is_palette(app.screen) and len(app.screen_stack) == 2


async def test_tc_7011_spaces_list_every_row(tmp_path, monkeypatch):
    """TC-7011 (LLR-5902.6/1): three spaces list every row as with no text —
    `search_more["'   '"]` (78: the 75 seat rows, then `Keys`, `Screenshot`, `Theme`).
    NC match the spaces as text: no row: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await fx.type_query(pilot, "   ")
        assert fx.heads(app) == more("   ")


async def test_tc_7012_no_match_runs_nothing(tmp_path, monkeypatch):
    """TC-7012 (LLR-5902.7/1): `zzz` lists no row, Textual says `No matches found`, and `↵`
    leaves the screen stack, the board and the notices as they were.
    NC run the last highlighted row: a command runs: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    notes = fx.Notes(monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await fx.type_query(pilot, "zzz")
        assert fx.heads(app) == more("zzz") == []
        assert await fx.wait_no_matches(pilot)
        before, n = _light(app), len(notes.items)
        await pf.press(pilot, "enter")
        await pf.settle(pilot, 4)
        assert _light(app) == before
        assert notes.since(n) == []


async def test_tc_7056_accents_ignored(tmp_path, monkeypatch):
    """TC-7056 (LLR-5902.9/1): `reunion`, `REUNIÓN` → `8  Standup`; `configuracion` →
    `0  Setup` (`search_es_first`) — accents and case ignored, typed in the palette.
    NC fold by `str.casefold` alone: `reunion` and `configuracion` find nothing: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        for word in ("reunion", "REUNIÓN", "configuracion"):
            await fx.put_query(pilot, word)
            got = fx.heads(app)
            assert got and got[0] == ex("search_es_first", word), (word, got[:3])


async def test_tc_7057_words_in_any_order(tmp_path, monkeypatch):
    """TC-7057 (LLR-5902.10/1): `proyecto nuevo` finds `Q  New project` in each of the 10 views
    (`search.<view>['proyecto nuevo']`), the words in the other order than its word `nuevo
    proyecto`.
    NC match the whole query as one substring: nothing: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await fx.open_palette(pilot)
            await fx.put_query(pilot, "proyecto nuevo")
            assert fx.heads(app) == ex("search", view, "proyecto nuevo"), view
            await pf.press(pilot, "escape")


async def test_at_5902_the_owners_words(tmp_path, monkeypatch):
    """AT-5902 (HLR-5902, LLR-5902.1-.10; TC-7045): in each of the 10 views the owner's 8 words
    (typed key by key in the kanban) give the first row `search.<view>.<word>[0]`; `reunion`
    and `configuracion` as `search_es_first`; `Q`, `[b]plan[/b]`, three spaces, `zzz` and
    10,000 `x` as `search_more`.
    NC the shipped help palette's filter: `new project`, `tray`, `avisos` list nothing: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await fx.open_palette(pilot)
            for word in EX["owner_words"]:
                if view == "kanban":
                    await fx.put_query(pilot, "")
                    await fx.type_query(pilot, word)
                else:
                    await fx.put_query(pilot, word)
                got = fx.heads(app)
                assert got and got[0] == ex("search", view, word)[0], (view, word, got[:3])
            await pf.press(pilot, "escape")
        await fx.enter(pilot, app, "kanban")
        await fx.open_palette(pilot)
        for word in ("reunion", "configuracion"):
            await fx.put_query(pilot, word)
            assert fx.heads(app)[0] == ex("search_es_first", word), word
        for q in ("Q", "[b]plan[/b]", "   ", "zzz", "x" * 10_000):
            await fx.put_query(pilot, q)
            assert fx.heads(app) == more(q), repr(q)[:20]


# =========================================================================== #
# HLR-5903 — choosing a command
# =========================================================================== #
def _scoped_samples() -> list[tuple[str, str]]:
    """Each view-scoped key (`seat_shipped.view_scoped`) and one view where it is live: the
    first, in the view keys' order, where the audit's choice did something; else the first.
    (`C` and `F` stood second among their name's matches in the audit's palette, so their
    recorded outcome is another row's — `fx.audit_rank` — and they are compared with their
    key pressed instead.)"""
    out = []
    for show in ex("seat_shipped", "view_scoped"):
        tried = []
        for view in fx.VIEWS:
            key = fx.VIEW_KEY[view]
            name = fx.AUDIT["surveys"][key]["context"]
            hit = [r for r in fx.AUDIT["invocations"] if r["context"] == name and r["show"] == show]
            if hit:
                tried.append((view, hit[0]["verdict"]))
        pick = next((v for v, verdict in tried if verdict not in ("silent", "crash")), tried[0][0])
        out.append((show, pick))
    return out


async def _outcome(pilot, app, show: str, notes, outcomes, *, by_key: bool) -> dict:
    """Choose `show`'s row from the palette (or press its key, `by_key`): the notices, the
    stack, the view and the audit's verdict on the snapshots around it."""
    n, m = len(notes.items), len(outcomes.items)
    s0 = fx.snapshot(app)
    if by_key:
        await pf.press(pilot, fx.by_show(show).keys.split(",")[0])
    else:
        await fx.choose(pilot, _row_of(show))
    await pf.settle(pilot, 4)
    s1 = fx.snapshot(app)
    return {"notes": [[sev, title, msg] for msg, title, sev, _mk in notes.since(n)],
            "stack_after": s1["stack"], "view_after": s1["view"],
            "verdict": fx.verdict(s0, s1, notes.since(n), outcomes.items[m:])}


async def _act_as_audited(pilot, app, ctx_key: str, show: str, notes, outcomes):
    """Choose `show`'s row and compare with the audit's choice of it in context `ctx_key`."""
    want = {k: v for k, v in fx.audit_outcome(ctx_key, show).items()
            if k in ("notes", "stack_after", "view_after", "verdict")}
    got = await _outcome(pilot, app, show, notes, outcomes, by_key=False)
    assert got == want, (ctx_key, show)


@pytest.mark.parametrize("arm", ["batch8", "scoped"])
async def test_tc_7014_live_rows_act_as_their_key(tmp_path, monkeypatch, arm):
    """TC-7014 (LLR-5903.1/1 [batch8], /2 [scoped]): chosen on the main screen where its
    command is live, a row runs as its key does — the audit's outcome of the same choice
    (`incR0/audit/audit.json`: the notices, the stack, the view and the verdict): `p`, `Q`,
    `y` in the 10 views and the lens (33; e.g. `p` in the gantt → the Plan's own refusal,
    `Q` in the lens → `New project works on one board — esc leaves the lens first.`), and every
    view-scoped row in one view where it is live (22). The audit's start: the kanban, Portal
    Globex focused, at 196x62.
    NC treat a row with no `views` as not live: `y  Notices` is refused: RED."""
    notes, outcomes = fx.Notes(monkeypatch), fx.Outcomes(monkeypatch)
    if arm == "batch8":
        for ctx_key in [fx.VIEW_KEY[v] for v in fx.VIEWS] + ["#"]:
            app, _b = fx.start(tmp_path / f"b8-{ctx_key}", monkeypatch)
            async with app.run_test(size=fx.SIZE) as pilot:
                await fx.audit_base(pilot, app)
                if ctx_key == "#":
                    await fx.pick_lens(pilot, app)
                else:
                    await pf.press(pilot, ctx_key)
                for show in ("p", "Q", "y"):
                    await _act_as_audited(pilot, app, ctx_key, show, notes, outcomes)
                    await _restore(pilot, app)
        return
    samples = _scoped_samples()
    assert len(samples) == len(ex("seat_shipped", "view_scoped"))
    for show, view in samples:
        ctx_key, got = fx.VIEW_KEY[view], {}
        trusted = fx.audit_rank(ctx_key, show) == 0
        for by_key in ((False,) if trusted else (True, False)):
            app, _b = fx.start(tmp_path / f"s-{view}-{ord(show[0])}-{by_key}", monkeypatch)
            async with app.run_test(size=fx.SIZE) as pilot:
                await fx.audit_base(pilot, app)
                await pf.press(pilot, ctx_key)
                if trusted:
                    await _act_as_audited(pilot, app, ctx_key, show, notes, outcomes)
                else:
                    got[by_key] = await _outcome(pilot, app, show, notes, outcomes,
                                                 by_key=by_key)
        if not trusted:
            assert got[False] == got[True], (view, show)


@pytest.mark.parametrize("arm", ["views", "nothing-runs"])
async def test_tc_7015_refuse_where_not_live(tmp_path, monkeypatch, arm):
    """TC-7015 (LLR-5903.2/1 [views], /2 [nothing-runs]): chosen on the main screen where its
    command is not live, a row says `refuse_view.<show>` — `gate_main.<view>`, `gate_main_counts`
    per view (the gantt's `s` → `Sort works in Kanban — press 4 first.`) — and the board, the
    view and the screen stack stay as they were; the gantt's `s  Sort` chosen by keys leaves
    the kanban's sort as it was.
    NC run the action (the shipped path): the gantt's `s` changes nothing and says nothing: RED.

    [views] takes each listed row's command off the open palette (the callable Textual calls
    once a row is chosen) and calls it as Textual does (`app.call_later`), one palette per view."""
    notes = fx.Notes(monkeypatch)
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if arm == "nothing-runs":
            await fx.enter(pilot, app, "gantt")
            before, sort, n = _light(app), app.kanban_sort, len(notes.items)
            await fx.choose(pilot, _row_of("s"), typed=True)
            assert notes.since(n) == [_refusal(ex("refuse_view", "s"))]
            assert _light(app) == before and app.kanban_sort == sort
            return
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            commands = await fx.listed_commands(pilot)
            refused = 0
            for row, outcome in ex("gate_main", view).items():
                if outcome == "run":
                    continue
                before, n = _light(app), len(notes.items)
                await fx.run_chosen(pilot, commands[row])
                assert notes.since(n) == [_refusal(outcome)], (view, row)
                assert _light(app) == before, (view, row)
                refused += 1
            assert refused == ex("gate_main_counts", view), view


async def _screen_gate(tmp_path, monkeypatch, ctx: str, notes):
    """Over `ctx`, every row the gate refuses says `refuse_screen.<show>` and runs nothing
    (`gate_screens.<ctx>.gate`); the count is `gate_screens.<ctx>.refused`."""
    app, _b = fx.start(tmp_path / ctx, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.enter(pilot, app, ctx)
        commands = await fx.listed_commands(pilot)
        gate = fx.gs(ctx, "gate")
        assert sorted(r for r in commands if r in gate) == sorted(gate), ctx
        refused = 0
        for row, outcome in gate.items():
            if outcome == "run":
                continue
            before, n = _light(app), len(notes.items)
            await fx.run_chosen(pilot, commands[row])
            assert notes.since(n) == [_refusal(outcome)], (ctx, row)
            assert _light(app) == before, (ctx, row)
            refused += 1
        assert refused == fx.gs(ctx, "refused"), ctx


@pytest.mark.parametrize("arm", ["home", "capture", "plan", "form", "held-and-modal"])
async def test_tc_7016_refuse_over_screens(tmp_path, monkeypatch, arm):
    """TC-7016 (LLR-5903.3/1-/5): over another screen, a row the gate does not run there says
    `<name> works on the board — esc leaves this screen first.` (`gate_screens.<ctx>.gate`) and
    runs nothing: the home refuses 69 of its 74 rows; the capture pad, the Plan, the New project
    form, the presentation and the tag picker 74 of 75; the agenda, the people directory, the
    milestone classes and the added list 69 of 75 (`gate_screens.<ctx>.refused`).
    NC the shipped `check_action` alone: `p` over the New project form opens the Plan over the
    form: RED."""
    notes = fx.Notes(monkeypatch)
    ctxs = (["all-agenda", "directory", "marks", "added", "present", "picker"]
            if arm == "held-and-modal" else [arm])
    for ctx in ctxs:
        await _screen_gate(tmp_path, monkeypatch, ctx, notes)


@pytest.mark.parametrize("arm", ["home", "plan", "capture", "form",
                                 pytest.param("all-agenda", id="agenda")])
async def test_tc_7017_screen_keys_run(tmp_path, monkeypatch, arm):
    """TC-7017 (LLR-5903.4/1-/5): over another screen the gate runs exactly
    `gate_screens.<ctx>.runs` — over the home `%`, `@`, `A`, `N`, `q`; over the agenda those and
    `n`; over the New project form `q` alone; over the capture pad and the Plan `q` alone (the
    Plan with a draft asks the shipped quit question first); `A  All boards` over the capture
    pad says `refuse_screen.A` and the pad and its text stay.
    NC E1's rule over a text screen (`gate_screens.capture.runs_e1_rule`): `A  All boards`
    runs over the capture pad: RED."""
    from taskboard.keymap import KEYMAP
    notes = fx.Notes(monkeypatch)
    runs = fx.gs(arm, "runs")
    actions = {f"{k.show}  {k.label}": k.action.split("(")[0] for k in KEYMAP}
    calls = fx.spy_actions(monkeypatch, sorted({actions[r] for r in runs}))
    app, _b = fx.start(tmp_path, monkeypatch)
    exits = fx.keep_running(monkeypatch, app)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if arm == "plan":
            await pf.open_plan(pilot, app, draft=pf.TEXT)
        else:
            await fx.enter(pilot, app, arm)
        depth = len(app.screen_stack)
        if arm == "capture":
            pad = app.screen.query_one("#cap-pad")
            pad.insert("nota de prueba")
            await pf.settle(pilot, 3)
            text, n = pad.text, len(notes.items)
            await fx.choose(pilot, _row_of("A"), typed=True)
            assert notes.since(n) == [_refusal(ex("refuse_screen", "A"))]
            assert fx.top(app) == "CaptureView" and pad.text == text
            assert fx.gs("capture", "runs") != fx.gs("capture", "runs_e1_rule")
        for row in runs:
            calls.clear()
            n = len(notes.items)
            await fx.choose(pilot, row, typed=True)
            assert calls == [actions[row]], (arm, row, calls)
            assert [x for x in notes.since(n) if x[1] == _title()] == [], (arm, row)
            if arm == "plan":
                assert getattr(app.screen, "is_quit_question", False), fx.stack(app)
                assert exits == []
            await _restore(pilot, app, depth)


@pytest.mark.parametrize("arm", ["help", "map"])
async def test_tc_7018_help_closes_first(tmp_path, monkeypatch, arm):
    """TC-7018 (LLR-5903.5/1 [help], /2 [map]): the kanban, `?`, `?`, `s  Sort` → the stack is
    the main screen alone and the sort changed; the gantt, `?`, `m`, `ctrl+p`, `s  Sort` → the
    help and the map closed and `refuse_view.s`.
    NC decide with the help on top: the kanban's `s` gets the screen refusal: RED."""
    notes = fx.Notes(monkeypatch)
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if arm == "help":
            sort = app.kanban_sort
            await pf.press(pilot, "question_mark")
            await fx.open_palette(pilot, "question_mark")
            n = len(notes.items)
            await fx.choose(pilot, _row_of("s"), typed=True)
            assert fx.stack(app) == ["Screen"]
            assert app.kanban_sort != sort
            assert [x for x in notes.since(n) if x[1] == _title()] == []
        else:
            await fx.enter(pilot, app, "gantt")
            await pf.press(pilot, "question_mark")
            await pf.press(pilot, "m")
            assert fx.top(app) == "HelpScreen", fx.stack(app)
            await fx.open_palette(pilot)
            n = len(notes.items)
            await fx.choose(pilot, _row_of("s"), typed=True)
            assert fx.stack(app) == ["Screen"]
            assert notes.since(n) == [_refusal(ex("refuse_view", "s"))]


async def test_tc_7019_refusal_notice(tmp_path, monkeypatch):
    """TC-7019 (LLR-5903.6/1): the gantt's `s` and the Plan's `y` notify
    `(warning, Palette, <text>)` with markup off, through the shipped `notify`, so the tray
    keeps each notice (THIS SESSION).
    NC title `Commands`: RED."""
    notes = fx.Notes(monkeypatch)
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.enter(pilot, app, "gantt")
        for where, row, text in (("gantt", _row_of("s"), ex("refuse_view", "s")),
                                 ("plan", _row_of("y"), ex("refuse_screen", "y"))):
            if where == "plan":
                await fx.enter(pilot, app, "plan")
            n = len(notes.items)
            await fx.choose(pilot, row, typed=True)
            assert notes.since(n) == [_refusal(text)], where
            kept = [t for t in app.tray.notices if t.text == text]
            assert len(kept) == 1 and kept[0].severity == "warning", where


@pytest.mark.parametrize("arm", ["kanban", "plan"])
async def test_tc_7021_close_runs_nothing(tmp_path, monkeypatch, arm):
    """TC-7021 (LLR-5903.8/1 [kanban], /2 [plan]): `ctrl+p`, `esc` → the stack, the board and
    the notices as they were; on the Plan its field keeps its text.
    NC run the highlighted row on close: a command runs: RED."""
    notes = fx.Notes(monkeypatch)
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if arm == "plan":
            await pf.open_plan(pilot, app, draft=pf.TEXT)
        before, n = _light(app), len(notes.items)
        text = pf.field(app).text if arm == "plan" else None
        await fx.open_palette(pilot)
        await pf.press(pilot, "escape")
        await pf.settle(pilot, 3)
        assert _light(app) == before and notes.since(n) == []
        if arm == "plan":
            assert pf.field(app).text == text


async def test_at_5903_choosing(tmp_path, monkeypatch):
    """AT-5903 (HLR-5903, LLR-5903.1-.8; TC-7046): the gantt `s  Sort` → `refuse_view.s`; the
    kanban `y  Notices` → the panel opens; the flow `p  Plan` → the Plan's own refusal (the
    audit's `m1`); the Plan `y  Notices` → `refuse_screen.y`; the capture pad `A  All boards`
    → `refuse_screen.A`, the pad stays; the home `A  All boards` → the agenda; `?`, `?`,
    `s  Sort` in the kanban → sorted, the help closed; `esc` → nothing.
    NC run every chosen action as the shipped `_on_palette_run` does: the gantt's `s` says
    nothing: RED."""
    notes = fx.Notes(monkeypatch)
    m1 = fx.audit_outcome(fx.VIEW_KEY["flow"], "p")["notes"]
    steps = [("gantt", "s", [_refusal(ex("refuse_view", "s"))], ["Screen"]),
             ("kanban", "y", [], ["Screen"]),
             ("flow", "p", [(msg, title, sev, False) for sev, title, msg in m1], ["Screen"]),
             ("plan", "y", [_refusal(ex("refuse_screen", "y"))], ["Screen", "PlanView"]),
             ("capture", "A", [_refusal(ex("refuse_screen", "A"))], ["Screen", "CaptureView"]),
             ("home", "A", [], ["Screen", "BoardsHome", fx.gs("all-agenda", "screen")])]
    for i, (ctx, show, want_notes, want_stack) in enumerate(steps):
        app, _b = fx.start(tmp_path / f"{i}-{ctx}", monkeypatch)
        async with app.run_test(size=fx.SIZE) as pilot:
            await pf.boot(pilot, app)
            await fx.enter(pilot, app, ctx)
            n = len(notes.items)
            await fx.choose(pilot, _row_of(show), typed=True)
            got = notes.since(n)
            assert [x for x in got if x[2] in ("warning", "error")] == want_notes, (ctx, show)
            assert fx.stack(app) == want_stack, (ctx, show)
            if (ctx, show) == ("kanban", "y"):
                assert fx.panel_open(app)
    app, _b = fx.start(tmp_path / "help", monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        sort = app.kanban_sort
        await pf.press(pilot, "question_mark")
        await fx.open_palette(pilot, "question_mark")
        await fx.choose(pilot, _row_of("s"), typed=True)
        assert fx.stack(app) == ["Screen"] and app.kanban_sort != sort
        before, n = _light(app), len(notes.items)
        await fx.open_palette(pilot)
        await pf.press(pilot, "escape")
        await pf.settle(pilot, 3)
        assert _light(app) == before and notes.since(n) == []


# =========================================================================== #
# HLR-5904 — one palette
# =========================================================================== #
async def test_tc_7022_help_opens_the_same_palette(tmp_path, monkeypatch):
    """TC-7022 (LLR-5904.1/1): the kanban, `?`, `?` → Textual's `CommandPalette` over the help
    with `palette.kanban.rows`, then `textual_listed`; the help's hint row stays as quoted.
    NC the shipped `action_palette`: `modals.CommandPalette` with its 69 live rows: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await pf.press(pilot, "question_mark")
        assert fx.top(app) == "HelpModal"
        hint = fx.label_text(app, "#help-hint")
        assert hint == fx.requirement_quote("the help's hint row stays `", "`")
        await fx.open_palette(pilot, "question_mark")
        assert fx.stack(app)[:2] == ["Screen", "HelpModal"] and fx.palettes(app) == 1
        assert fx.heads(app) == ex("palette", "kanban", "rows") + fx.tail_for("kanban")


async def test_at_5904_one_palette(tmp_path, monkeypatch):
    """AT-5904 (HLR-5904, LLR-5904.1; TC-7047): `?`, `?` in the kanban opens the `ctrl+p`
    palette — the same class and the same rows, row for row and help for help.
    NC the help's own list: another class, 69 rows: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        by_ctrl_p, cls = fx.listed(app), type(app.screen)
        await pf.press(pilot, "escape")
        await pf.press(pilot, "question_mark")
        await fx.open_palette(pilot, "question_mark")
        assert type(app.screen) is cls
        assert fx.listed(app) == by_ctrl_p
        assert [r for r, _h in by_ctrl_p][:ex("seat_r0a", "palette_rows")] == \
            ex("palette", "kanban", "rows")


# =========================================================================== #
# HLR-5905 — the seat and the `?` legends
# =========================================================================== #
async def test_tc_7023_one_palette_binding(tmp_path, monkeypatch):
    """TC-7023 (LLR-5905.1/2): the running app holds exactly one `command_palette` binding, a
    priority one on `ctrl+p`, and it is the seat's (`TaskboardApp.BINDINGS`), so Textual added
    none of its own.
    NC no seat row: the one binding is Textual's own: RED."""
    from taskboard.app import TaskboardApp
    want = ex("seat_r0a", "ctrl_p_row")
    seat = [b for b in TaskboardApp.BINDINGS if b.action == want["action"]]
    assert [(b.key, b.priority) for b in seat] == [(want["keys"], True)]
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        live = [b for _k, b in app._bindings if b.action in (want["action"],
                                                              "app." + want["action"])]
        assert [(b.key, b.priority) for b in live] == [(want["keys"], True)]


@pytest.mark.parametrize("size", [(80, 24), SMALL], ids=lambda s: f"{s[0]}x{s[1]}")
async def test_tc_7024_global_line(tmp_path, monkeypatch, size):
    """TC-7024 (LLR-5905.2/1): each view's `?` Global line paints `global.<view>.r0a` (`^p
    Palette` first, `Q New project`, … `y Notices`) laid out as `global.<view>.rows_r0a` for the
    content width the box gives (4 rows at 69, 3 at 103).
    NC the shipped seat: `global.<view>.shipped` (no `^p`, `Q New proj`): RED."""
    from taskboard.modals import global_lines
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=size) as pilot:
        await pf.boot(pilot, app)
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await pf.press(pilot, "question_mark")
            await pf.settle(pilot, 3)
            width = app.screen.query_one("#help-modal-box").scrollable_content_region.width
            got = [r.rstrip() for r in fx.label_text(app, "#help-global").split("\n")]
            entries = ex("global", view, "r0a")
            want = ex("global", view, "rows_r0a").get(str(width)) or \
                global_lines(entries, width)
            assert fx.global_entries("\n".join(got)) == entries, view
            assert got == [r.rstrip() for r in want], (view, width)
            await pf.press(pilot, "escape")


async def _legend_check(pilot, app, ctx_col: str, legend: dict):
    """`?` on the current screen: each audited key is in the Keys band (`B`), on the Global
    line (`G`) or in neither (`–`), as audit-table §A says for context column `ctx_col`."""
    q_name = ex("seat_r0a", "q_label", "after")
    await pf.press(pilot, "question_mark")
    await pf.settle(pilot, 3)
    assert fx.top(app) == "HelpModal", fx.stack(app)
    band = fx.label_text(app, "#help-keys")
    glob = fx.global_entries(fx.label_text(app, "#help-global"))
    for show, row in legend.items():
        cell = row["cells"][ctx_col]
        label = q_name if show == "Q" else row["label"]
        in_band = fx.band_has(band, show, label)
        in_glob = f"{show} {label}" in glob
        assert (in_band, in_glob) == {"B": (True, False), "G": (False, True),
                                      "–": (False, False)}[cell], (ctx_col, show, cell)
    await pf.press(pilot, "escape")


async def test_tc_7025_keys_band_where_live(tmp_path, monkeypatch):
    """TC-7025 (LLR-5905.3/1): `?` in the 10 views and the lens lists each of the 22 view-scoped
    keys in the Keys band exactly where it is live (`B`) and nowhere else (`–`), and `p`, `Q`,
    `y` on the Global line (`G`) — audit-table §A's legend cells, the lens as the kanban.
    NC list every key in every band: `s Sort` in the gantt's band: RED."""
    legend = fx.audit_legend()
    assert set(legend) == set(ex("seat_shipped", "view_scoped")) | {"p", "Q", "y"}
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=fx.SIZE) as pilot:
        await pf.boot(pilot, app)
        from taskboard.keymap import KEYMAP
        assert any(k.action == "command_palette" for k in KEYMAP), "no ^p seat row"
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await _legend_check(pilot, app, fx.VIEW_KEY[view], legend)
        await fx.enter(pilot, app, "kanban")
        await fx.pick_lens(pilot, app)
        await _legend_check(pilot, app, "#", legend)


async def test_at_5905_the_legends(tmp_path, monkeypatch):
    """AT-5905 (HLR-5905, LLR-5905.1-.5; TC-7048): `?` in each of the 10 views at 118x30 paints
    the Global line `global.<view>.rows_r0a` for its content width and the Keys band as
    audit-table §A says; the key bar is the base's at every audited width; the README holds
    LLR-5905.5's row.
    NC the shipped seat: no `^p` on the Global line, `Q New proj`: RED."""
    from taskboard import keymap
    from taskboard.modals import global_lines
    legend = fx.audit_legend()
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for view in VIEW_IDS:
            await fx.enter(pilot, app, view)
            await pf.press(pilot, "question_mark")
            await pf.settle(pilot, 3)
            width = app.screen.query_one("#help-modal-box").scrollable_content_region.width
            got = [r.rstrip() for r in fx.label_text(app, "#help-global").split("\n")]
            want = ex("global", view, "rows_r0a").get(str(width)) or \
                global_lines(ex("global", view, "r0a"), width)
            assert got == [r.rstrip() for r in want], (view, width)
            await pf.press(pilot, "escape")
            await _legend_check(pilot, app, fx.VIEW_KEY[view], legend)
            for w in fx.KEYBAR_BASE["widths"]:
                for layer in fx.KEYBAR_BASE["layers"]:
                    assert keymap.key_bar_plain(w, view, layer) == \
                        fx.KEYBAR_BASE["bars"][view][str(w)][layer], (view, w, layer)
    row = fx.requirement_quote("with the row `", "` *(E3-R0-5)*").replace("\\`", "`")
    assert fx.README.read_text(encoding="utf-8").splitlines().count(row) == 1


# =========================================================================== #
# HLR-5906 — `ctrl+p` reaches the app and opens one palette
# =========================================================================== #
CONTEXTS_22 = VIEW_IDS + ["lens", "home", "capture", "plan", "help", "form", "all-agenda",
                          "directory", "marks", "added", "present", "picker"]


@pytest.mark.parametrize("ctx", CONTEXTS_22)
async def test_tc_7029_ctrl_p_everywhere(tmp_path, monkeypatch, ctx):
    """TC-7029 (LLR-5906.2/1): `ctrl+p` over each of the 22 contexts — the 10 views, the lens,
    the home, the capture pad, the Plan (its field focused), the help, the New project form,
    the agenda, the people directory, the milestone classes, the added list, the presentation
    and the tag picker — opens one palette, the app's (its seat rows as `palette.<view>.rows`).
    NC the seat row without `command_palette` in `check_action`'s allowance over the held
    screens: nothing opens on the home, the capture pad and the Plan: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        if ctx == "lens":
            await fx.enter(pilot, app, "kanban")
        await fx.enter(pilot, app, ctx)
        if ctx == "plan":
            pf.field(app).focus()
            await pf.settle(pilot)
            assert app.screen.focused is pf.field(app)
        under = fx.stack(app)
        await fx.open_palette(pilot)
        assert fx.palettes(app) == 1 and fx.stack(app)[:-1] == under
        want = fx.rows_for(ctx)
        assert fx.heads(app)[:len(want)] == want


async def test_tc_7029_no_second_palette(tmp_path, monkeypatch):
    """TC-7029 (LLR-5906.2/2): `ctrl+p` inside the open palette opens no second one.
    NC a non-priority binding the palette's field passes on: a second palette: RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await fx.open_palette(pilot)
        await pf.press(pilot, "ctrl+p")
        await fx.settled(pilot)
        assert fx.palettes(app) == 1 and fx.is_palette(app.screen)


async def _strip_holds(pilot, app, key: str):
    """The kanban, a card selected, `key` opens the one-line strip; `ctrl+p` → no palette, the
    strip still open with the text typed into it."""
    from taskboard.strip import WhenStrip, WhenStripInput
    await pf.select(pilot, app, pf.SAP_CARD)
    await pf.press(pilot, key)
    strips = list(app.query(WhenStrip))
    assert len(strips) == 1, f"{key} opened no strip"
    field = strips[0].query_one(WhenStripInput)
    await pf.press(pilot, "x", "y")
    text = field.value
    await pf.press(pilot, "ctrl+p")
    await fx.settled(pilot)
    assert fx.palettes(app) == 0, fx.stack(app)
    assert list(app.query(WhenStrip)) == strips and field.value == text


@pytest.mark.parametrize("arm", ["when", "entry"])
async def test_tc_7030_strips_hold_ctrl_p(tmp_path, monkeypatch, arm):
    """TC-7030 (LLR-5906.3/1 [when], /2 [entry]): while the `d` strip (or the `E` entry strip)
    is open, `ctrl+p` opens no palette; the strip stays open with its text.
    NC allow `command_palette` before the strip's check: the palette opens over the strip:
    RED."""
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        await _strip_holds(pilot, app, "d" if arm == "when" else "E")


async def test_at_5906_ctrl_p_opens_once(tmp_path, monkeypatch):
    """AT-5906 (HLR-5906, LLR-5906.1-.3; TC-7049): `ctrl+p` as Windows Terminal delivers it
    (`Key('ctrl+p', '\\x10')`) and as kitty does (`Key('ctrl+p', None)`) — `probe-ctrl-p.txt` —
    opens one palette, the app's, on the kanban; so does `ctrl+p` over the home, the capture
    pad and the Plan; under the `d` and `E` strips none opens.
    NC bind `ctrl+shift+p`: neither form opens it: RED."""
    forms = [want[0] for name, _seq, want in fx.probe_cases()
             if "0x10" in name or name == "kitty CSI 112;5 u"]
    assert [k for k, _c in forms] == ["ctrl+p", "ctrl+p"], forms
    app, _b = fx.start(tmp_path, monkeypatch)
    async with app.run_test(size=SMALL) as pilot:
        await pf.boot(pilot, app)
        for key, char in forms:
            await pf.post_key(pilot, key, char)
            await fx.settled(pilot)
            assert fx.palettes(app) == 1, (key, char, fx.stack(app))
            assert fx.heads(app)[0] == ex("palette", "kanban", "first")
            await pf.press(pilot, "escape")
            assert fx.palettes(app) == 0
    for ctx in ("home", "capture", "plan"):
        app, _b = fx.start(tmp_path / ctx, monkeypatch)
        async with app.run_test(size=SMALL) as pilot:
            await pf.boot(pilot, app)
            await fx.enter(pilot, app, ctx)
            await fx.open_palette(pilot)
            assert fx.palettes(app) == 1, ctx
    for key in ("d", "E"):
        app, _b = fx.start(tmp_path / f"strip-{key}", monkeypatch)
        async with app.run_test(size=SMALL) as pilot:
            await pf.boot(pilot, app)
            await _strip_holds(pilot, app, key)
