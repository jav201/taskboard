"""incG1 — the project form's stage editor, through the pilot.

Batch 2026-12-17-batch-03 · US-5701 · HLR-5702, HLR-5704, HLR-5705, HLR-5708 ·
LLR-5704.1-.8, LLR-5705.1-.4, LLR-5708.1-.4 · AT-5702, AT-5704, AT-5705, AT-5708 ·
TC-6319..TC-6328, TC-6335..TC-6337, TC-6510, TC-6512, TC-6515.

Why it matters: the stage editor is the only place the owner gives a project its
plan. A plain `n` or `x` stolen from a field would eat what he types; a refused date
that saved the rest would put a stage on the wrong days without a word; a stage name
read as markup could carry a click action into the form; a second run of the date
echo would leave the `#f-start` key line wrong.

Every AT and TC drives the real `TaskboardApp` with real keys over a board under
`tmp_path` (the conftest fakes `Path.home`); `alt+n`/`alt+x` arrive as the terminal
sends them (`Key("alt+n", "n")`, a printable key). TODAY is the examples' Thursday.
Every expected row, field, notice, width and key line is read from
`incG1/examples/examples.json`. The `#f-stage*` widgets do not exist on the base tree,
so every test fails RED there on its first query.
"""
from __future__ import annotations

import re

import pytest
from rich.cells import cell_len
from rich.text import Text
from textual import events
from textual._xterm_parser import XTermParser
from textual.pilot import OutOfBounds
from textual.widgets import Button, Input, Label, OptionList, Select

from stages_fixture import (EX, PORTAL, add_stage, boot, ex, fields, fill, focus,  # noqa: F401
                            focused_id, frozen, highlight, make_app, no_clipboard,
                            open_edit, open_new, plain, portal_board, post_key, project,
                            record, record_named, retype, rows, save, set_state, settle,
                            stage_list, type_text, warnings_with, write_board)
from taskboard import keymap, modals

STAGE_IDS = ("f-stages-label", "f-stages", "f-stage-name", "f-stage-start", "f-stage-end",
             "f-stage-state")
STAGE_FIELDS = ("f-stage-name", "f-stage-start", "f-stage-end", "f-stage-state")
# the shipped project form (modals.py ProjectModal.compose on the base tree)
SHIPPED_ORDER = ("f-name", "f-color", "f-status", "f-pinned", "f-start", "cal-f-start",
                 "f-due", "cal-f-due", "f-team", "f-date-links", "save", "cancel")
SHIPPED_BUTTONS = {"save", "cancel", "cal-f-start", "cal-f-due"}
PREFILL = ex("form", "prefill")
EMPTY_HINT = "alt+n adds a stage"      # R-E5-2's exact words (LLR-5708.5)


def _fields_of(stage: dict) -> dict:
    return {"name": stage["name"], "start": stage["start"] or "", "end": stage["end"] or "",
            "state": stage["state"]}


def _dom_ids(screen) -> list[str]:
    return [w.id for w in screen.query("*") if w.id]


def _assert_editor(screen) -> None:
    """LLR-5704.1: the label, the list and the four fields, after Linked dates and before
    the buttons, none inside `.modal-grid`, no new button."""
    label = screen.query_one("#f-stages-label", Label)
    assert isinstance(label.content, Text), type(label.content)
    assert plain(label.content) == EX["stage_label"]
    assert cell_len(EX["stage_label"]) == EX["stage_label_width"]
    assert label.outer_size.width <= EX["modal_content_width"]
    ph = PREFILL["placeholders"]
    # an empty list shows the hint in the name field instead (LLR-5708.5, R-E5-2)
    name_ph = EMPTY_HINT if stage_list(screen).option_count == 0 else ph["name"]
    assert screen.query_one("#f-stage-name", Input).placeholder == name_ph
    assert screen.query_one("#f-stage-start", Input).placeholder == ph["start"]
    assert screen.query_one("#f-stage-end", Input).placeholder == ph["end"]
    sel = screen.query_one("#f-stage-state", Select)
    assert [v for _p, v in sel._options] == PREFILL["state_options"]
    assert [plain(p) for p, _v in sel._options] == PREFILL["state_options"]
    grid = screen.query_one(".modal-grid")
    assert [wid for wid in STAGE_IDS if grid.query(f"#{wid}")] == []
    assert {b.id for b in screen.query(Button)} == SHIPPED_BUTTONS
    ids = _dom_ids(screen)
    assert [i for i in ids if i in SHIPPED_ORDER] == list(SHIPPED_ORDER)
    at = [ids.index(w) for w in STAGE_IDS]
    assert at == sorted(at), ids
    assert ids.index("f-date-links") < min(at) and max(at) < ids.index("save"), ids


def _key_line(screen) -> str:
    return plain(screen.query_one(".modal-keys", Label).content)


async def _end_of(pilot, screen, wid: str):
    """Focus a field and put the cursor after its text (focus selects the whole text)."""
    w = await focus(pilot, screen, wid)
    await pilot.press("end")
    await pilot.pause()
    return w


def _painted(app) -> str:
    return "\n".join(s.text for s in app.screen._compositor.render_strips(app.screen.size))


def _parse(data: str) -> list[tuple[str, str | None]]:
    """What the terminal's bytes become (the parser Windows Terminal's input feeds)."""
    parser = XTermParser()
    return [(e.key, e.character) for e in list(parser.feed(data)) + list(parser.feed(""))
            if isinstance(e, events.Key)]


def _thirty_two(n: int) -> list[dict]:
    return [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(n)]


# =========================================================================== #
# LLR-5704.1 — the stage editor in the form (TC-6319)
# =========================================================================== #
async def test_tc_6319_the_stage_editor_shows_in_the_new_and_the_edit_form(frozen, tmp_path):
    """TC-6319 (LLR-5704.1): at 118×30, `p` and `P` → `e` both show the `Stages` label
    (`stage_label`, `stage_label_width` inside `modal_content_width`), the list and the
    four fields with their placeholders and the three states, outside `.modal-grid`
    after Linked dates, and exactly the shipped four buttons. NC: a widget missing or
    inside the grid, or a fifth button."""
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        _assert_editor(await open_new(pilot))
        await pilot.press("escape")
        await settle(pilot)
        _assert_editor(await open_edit(pilot, "p1"))


# =========================================================================== #
# LLR-5704.2 — rows and prefill (TC-6320)
# =========================================================================== #
async def test_tc_6320_the_list_and_the_fields_are_prefilled(frozen, tmp_path):
    """TC-6320 (LLR-5704.2, `form.prefill`): the three-stage project lists its rows in
    stored order, row 0 highlighted, the fields showing it; a new project's list is
    empty, nothing highlighted, the fields blank with `planned`; a new draft reads
    `(unnamed stage)` and a named one its name — 5/5. NC: reversed rows or blank fields."""
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        assert rows(screen) == PREFILL["rows"]
        assert stage_list(screen).highlighted == PREFILL["highlighted"]
        assert fields(screen) == PREFILL["fields"]
        await pilot.press("escape")
        await settle(pilot)
        await pilot.press("escape")
        await settle(pilot)
        screen = await open_new(pilot)
        empty = PREFILL["empty_project"]
        assert rows(screen) == empty["rows"]
        assert stage_list(screen).highlighted == empty["highlighted"]
        assert fields(screen) == empty["fields"]
        await post_key(pilot, "alt+n", "n")
        draft = ex("form", "add_draft")
        assert rows(screen) == [ex("form", "row_unnamed")] == [draft["row"]]
        assert fields(screen) == {k: draft[k] for k in ("name", "start", "end", "state")}
        await fill(pilot, screen, "f-stage-name", ex("form", "row_named"))
        assert rows(screen) == [ex("form", "row_named")]


# =========================================================================== #
# LLR-5704.3 — highlight → fields, fields → draft (TC-6321)
# =========================================================================== #
async def test_tc_6321_the_highlight_shows_the_draft_and_typing_updates_it(frozen, tmp_path):
    """TC-6321 (LLR-5704.3): from row 0, `tab` to the list and `down` → row 1's fields;
    typing `Diseño 2` in `#f-stage-name` → row 1 reads `Diseño 2`, the board file
    unchanged; back to row 0 and to row 1 again → the typed name, dates and state are
    still the draft's — 3/3. NC: the fields reloaded from the board, or the draft never
    updated."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        await focus(pilot, screen, "f-date-links")
        await pilot.press("tab")
        await pilot.pause()
        assert focused_id(app) == "f-stages"
        await pilot.press("down")
        await settle(pilot, 2)
        assert stage_list(screen).highlighted == 1
        assert fields(screen) == _fields_of(PORTAL[1])
        typed = PORTAL[1]["name"] + " 2"
        await retype(pilot, screen, "f-stage-name", typed)
        await fill(pilot, screen, "f-stage-start", ex("form", "saved_stage", "start"))
        await set_state(pilot, screen, "done")
        assert rows(screen)[1] == typed
        assert path.read_bytes() == before
        await highlight(pilot, screen, 0)
        assert fields(screen) == PREFILL["fields"]
        await highlight(pilot, screen, 1)
        assert fields(screen) == {"name": typed, "start": ex("form", "saved_stage", "start"),
                                  "end": PORTAL[1]["end"], "state": "done"}
        await retype(pilot, screen, "f-name", "Otro")         # the project's name: no stage
        assert rows(screen) == [PREFILL["rows"][0], typed, PREFILL["rows"][2]]
        assert path.read_bytes() == before


# =========================================================================== #
# LLR-5704.4 — alt+n / n adds a draft (TC-6322)
# =========================================================================== #
async def test_tc_6322_alt_n_and_n_in_the_list_add_a_draft(frozen, tmp_path):
    """TC-6322 (LLR-5704.4, `form.add_draft`, `new_id`): `alt+n` → 4 rows, row 3
    highlighted reading `(unnamed stage)`, blank fields with `planned`, focus on
    `#f-stage-name`; `n` with the list focused adds a second; `n` typed in the name
    inserts `n` and adds none; saved, each new id is 8 lowercase hex, unique and none of
    `s1`/`s2`/`s3` — 4/4. NC: `alt+n` unbound, or a plain `n` in an input steals the key."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    draft = ex("form", "add_draft")
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        name = await _end_of(pilot, screen, "f-name")          # alt+n from inside an input
        was = name.value
        await post_key(pilot, "alt+n", "n")
        assert name.value == was
        assert rows(screen) == PREFILL["rows"] + [draft["row"]]
        assert stage_list(screen).highlighted == len(PORTAL)
        assert fields(screen) == {k: draft[k] for k in ("name", "start", "end", "state")}
        assert focused_id(app) == "f-stage-name"
        await fill(pilot, screen, "f-stage-name", "Nueva")
        await focus(pilot, screen, "f-stages")
        await pilot.press("n")
        await settle(pilot, 2)
        assert rows(screen) == PREFILL["rows"] + ["Nueva", draft["row"]]
        assert focused_id(app) == "f-stage-name"
        await pilot.press("n")
        await settle(pilot, 2)
        assert screen.query_one("#f-stage-name", Input).value == "n"
        assert rows(screen) == PREFILL["rows"] + ["Nueva", "n"]
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    stored = [s["id"] for s in record(path, "p1")["stages"]]
    assert stored[:3] == [s["id"] for s in PORTAL]
    pattern = re.compile(EX["new_id"]["pattern"])
    for sid in stored[3:]:
        assert pattern.fullmatch(sid) and len(sid) == EX["new_id"]["length"], sid
    assert len(set(stored)) == len(stored) == len(PORTAL) + 2


# =========================================================================== #
# LLR-5704.5 — the 32-stage cap (TC-6323)
# =========================================================================== #
async def test_tc_6323_a_full_draft_adds_nothing_and_says_so(frozen, tmp_path):
    """TC-6323 (LLR-5704.5, `form.too_many`): a 32-stage draft + `alt+n` (and `n` in the
    list) keeps 32 rows, the highlight and the fields, with one warning
    `form.too_many.notice` (markup off) per press; a 31-stage draft adds the 32nd — 2/2.
    NC: a 33rd stage, or no notice."""
    tm = ex("form", "too_many")
    path = write_board(tmp_path / "board.json", [
        project("p32", "Full", _thirty_two(tm["draft_count"])),
        project("p31", "Almost", _thirty_two(tm["draft_count"] - 1))])
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p32")
        await highlight(pilot, screen, 5)
        shown = fields(screen)
        await post_key(pilot, "alt+n", "n")
        assert len(rows(screen)) == tm["after_add_count"] == EX["stages_max"]
        assert stage_list(screen).highlighted == 5 and fields(screen) == shown
        assert len(warnings_with(app, tm["notice"])) == 1
        await focus(pilot, screen, "f-stages")
        await pilot.press("n")
        await settle(pilot, 2)
        assert len(rows(screen)) == tm["after_add_count"]
        assert len(warnings_with(app, tm["notice"])) == 2
        await pilot.press("escape")
        await settle(pilot)
        await pilot.press("escape")
        await settle(pilot)
        app.clear_notifications()
        screen = await open_edit(pilot, "p31")
        await post_key(pilot, "alt+n", "n")
        assert len(rows(screen)) == tm["draft_count"]
        assert warnings_with(app, tm["notice"]) == []


# =========================================================================== #
# LLR-5704.6 — alt+x / x deletes the highlighted draft (TC-6324)
# =========================================================================== #
async def test_tc_6324_alt_x_and_x_in_the_list_delete_the_highlighted_draft(frozen, tmp_path):
    """TC-6324 (LLR-5704.6): row 1 + `alt+x` → `Descubrimiento`, `Integración`, row 1
    highlighted with Integración's fields; `x` typed in the name inserts `x`; `x` with
    the list focused deletes; the last draft deleted leaves an empty list, no highlight,
    blank fields, `planned`; `alt+x` on an empty list changes nothing; the board file
    unchanged throughout — 5/5. NC: the wrong row deleted, or a typed `x` eaten."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 1)
        await post_key(pilot, "alt+x", "x")
        assert rows(screen) == [PREFILL["rows"][0], PREFILL["rows"][2]]
        assert stage_list(screen).highlighted == 1
        assert fields(screen) == _fields_of(PORTAL[2])
        await _end_of(pilot, screen, "f-stage-name")
        await pilot.press("x")
        await settle(pilot, 2)
        assert screen.query_one("#f-stage-name", Input).value == PORTAL[2]["name"] + "x"
        assert len(rows(screen)) == 2
        await focus(pilot, screen, "f-stages")
        await pilot.press("x")
        await settle(pilot, 2)
        assert rows(screen) == [PREFILL["rows"][0]]
        assert stage_list(screen).highlighted == 0
        assert fields(screen) == PREFILL["fields"]
        await post_key(pilot, "alt+x", "x")
        empty = PREFILL["empty_project"]
        assert rows(screen) == empty["rows"]
        assert stage_list(screen).highlighted == empty["highlighted"]
        assert fields(screen) == empty["fields"]
        await post_key(pilot, "alt+x", "x")
        assert rows(screen) == [] and fields(screen) == empty["fields"]
        assert type(app.screen).__name__ == "ProjectModal"
        assert path.read_bytes() == before


# =========================================================================== #
# LLR-5704.7 — rows are Text pieces (TC-6510)
# =========================================================================== #
async def test_tc_6510_a_stage_name_holding_markup_is_shown_literally(frozen, tmp_path):
    """TC-6510 (LLR-5704.7, `form.hostile_rows`): names `[b]x[/b]`,
    `[@click=app.quit]x[/]` and `[link=…]x[/link]` each show a `Text` row whose plain text
    is the name with no span, painted literally, and a click on the rows runs nothing;
    the label's plain text is `stage_label` — 4/4. NC: `Option(str)` or the markup
    parser reads `x` with one span."""
    hostile = ex("form", "hostile_rows")
    stages = [{"id": f"h{i}", "name": h["raw"]} for i, h in enumerate(hostile)]
    app = make_app(write_board(tmp_path / "board.json", [project("p1", "Hostile", stages)]))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        label = screen.query_one("#f-stages-label", Label)
        assert isinstance(label.content, Text) and label.content.plain == EX["stage_label"]
        ol = stage_list(screen)
        for i, h in enumerate(hostile):
            prompt = ol.get_option_at_index(i).prompt
            assert isinstance(prompt, Text), type(prompt)
            assert prompt.plain == h["row_plain"]
            assert len(prompt.spans) == h["row_spans"]
            await highlight(pilot, screen, i)
            # no scroll animation: an animated scroll runs 0.2 s of wall clock, and
            # two pauses outlast it on Linux but not on Windows (CI windows-latest:
            # the row was not on the frame — the form not yet scrolled down to it)
            ol.scroll_visible(animate=False)
            await settle(pilot, 2)
            assert h["row_plain"] in _painted(app), h["raw"]
        ol.scroll_visible(animate=False)
        await settle(pilot, 2)
        for y in range(ol.option_count + 2):
            for x in range(1, 4):
                try:
                    await pilot.click(ol, offset=(x, y))
                except OutOfBounds:
                    continue
                await pilot.pause()
        assert app.is_running
        assert type(app.screen).__name__ == "ProjectModal"


# =========================================================================== #
# LLR-5705.1 — dates through the shipped date words (TC-6325)
# =========================================================================== #
async def test_tc_6325_stage_dates_are_read_through_the_date_words(frozen, tmp_path):
    """TC-6325 (LLR-5705.1, `date_words`, `form.saved_stage`): `fri`, `+3d`, `dec 11`,
    `eom`, `jan 11`, `today`, `2026-12-01` typed as starts and ends save their ISO days; a
    blank end saves `null`; `s2`'s start set to `2026-12-01` saves `form.saved_stage` —
    9/9. NC: a word outside `read_date_word` refused, or only ISO parsed."""
    words = ex("date_words")
    order = sorted(words, key=lambda w: words[w])          # pairs start <= end
    pairs = [(order[i], order[i + 1] if i + 1 < len(order) else "")
             for i in range(0, len(order), 2)]
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_new(pilot)
        await fill(pilot, screen, "f-name", "Fechas")
        for n, (start, end) in enumerate(pairs):
            await post_key(pilot, "alt+n", "n")
            await fill(pilot, screen, "f-stage-name", f"Etapa {n}")
            await retype(pilot, screen, "f-stage-start", start)
            if end:
                await retype(pilot, screen, "f-stage-end", end)
        await save(pilot)
        assert type(app.screen).__name__ != "ProjectModal"
        saved = record_named(path, "Fechas")["stages"]
        assert [(s["start"], s["end"]) for s in saved] == \
            [(words[a], words[b] if b else None) for a, b in pairs]
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 1)
        await fill(pilot, screen, "f-stage-start", ex("form", "saved_stage", "start"))
        await save(pilot)
    assert record(path, "p1")["stages"][1] == ex("form", "saved_stage")


# =========================================================================== #
# LLR-5705.2 — an unreadable date is refused in place (TC-6326)
# =========================================================================== #
_REFUSALS = [("start_banana", "f-stage-start", "banana"),
             ("end_banana", "f-stage-end", "banana"),
             ("start_ime", "f-stage-start", "mañana"),
             ("start_control", "f-stage-start", "fri\x07"),
             ("start_long", "f-stage-start", "a" * 100_000)]


async def test_tc_6326_an_unreadable_stage_date_is_refused_in_place(frozen, tmp_path):
    """TC-6326 (LLR-5705.2, `date_refusals`): `banana` in start, `banana` in end, `mañana`,
    `fri\\x07` and 100,000 `a` → the form stays open, the offending stage (row 1, while
    row 0 is highlighted) is highlighted again, its field focused, the board file
    unchanged and one warning with the exact `dates.refusal_notice` text — 5/5. NC: the
    stage saved with the date dropped, or a hand-written notice."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        for key, wid, text in _REFUSALS:
            app.clear_notifications()
            await highlight(pilot, screen, 1)
            good = fields(screen)
            await fill(pilot, screen, wid, text)
            await highlight(pilot, screen, 0)
            await save(pilot)
            assert type(app.screen).__name__ == "ProjectModal", key
            assert stage_list(screen).highlighted == 1, key
            assert focused_id(app) == wid, key
            assert len(warnings_with(app, ex("date_refusals", key))) == 1, key
            assert path.read_bytes() == before, key
            field = "start" if wid.endswith("start") else "end"
            await fill(pilot, screen, wid, good[field])


# =========================================================================== #
# LLR-5705.3 — an end before the start (TC-6327)
# =========================================================================== #
async def test_tc_6327_an_end_before_the_start_is_refused_and_the_same_day_saves(frozen, tmp_path):
    """TC-6327 (LLR-5705.3, `form.refusals.end_before_start`, `hostile.end_before_start`):
    start `2026-12-11`, end `2026-12-01` → the form open, the notice, `#f-stage-end`
    focused, the file unchanged; the same day saves both; an end alone saves with start
    `null` — 3/3. NC: the reversed pair saved, or the same day refused."""
    ebs = ex("hostile", "end_before_start")
    path = write_board(tmp_path / "board.json",
                       [project("p1", "Fechas", [{"id": ebs["same_day"]["id"],
                                                  "name": ebs["same_day"]["name"]}])])
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        await fill(pilot, screen, "f-stage-start", ebs["before"]["start"])
        await fill(pilot, screen, "f-stage-end", ebs["before"]["end"])
        await focus(pilot, screen, "f-name")
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectModal"
        assert focused_id(app) == "f-stage-end"
        assert len(warnings_with(app, ex("form", "refusals", "end_before_start"))) == 1
        assert path.read_bytes() == before
        await fill(pilot, screen, "f-stage-end", ebs["same_day"]["end"])
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
        assert record(path, "p1")["stages"] == [ebs["same_day"]]
        screen = await open_edit(pilot, "p1")
        await fill(pilot, screen, "f-stage-start", "")
        await save(pilot)
    assert record(path, "p1")["stages"] == [ebs["end_only"]]


# =========================================================================== #
# LLR-5705.4 — a blank or long name is refused, a typed one cleaned (TC-6328)
# =========================================================================== #
async def test_tc_6328_a_blank_or_long_name_is_refused_and_a_typed_one_cleaned(frozen, tmp_path):
    """TC-6328 (LLR-5705.4, `form.refusals`, `hostile.controls`): a blank name →
    `A stage needs a name.`; 81 `a` → `A stage name takes at most 80 characters.`, each
    with the stage highlighted, `#f-stage-name` focused, the file unchanged; 80 `a` is
    accepted; `Dise\\xf1o\\x07  r\\x00apido\\n` saves `Diseño rapido` — 4/4. NC: a blank or
    81-character name saved, or the raw text counted before collapsing."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    limit = EX["stage_name_max"]
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        for text, key in (("   ", "no_name"), ("a" * (limit + 1), "name_too_long")):
            app.clear_notifications()
            await highlight(pilot, screen, 1)
            await fill(pilot, screen, "f-stage-name", text)
            await highlight(pilot, screen, 0)
            await save(pilot)
            assert type(app.screen).__name__ == "ProjectModal", key
            assert stage_list(screen).highlighted == 1, key
            assert focused_id(app) == "f-stage-name", key
            assert len(warnings_with(app, ex("form", "refusals", key))) == 1, key
            assert path.read_bytes() == before, key
        await highlight(pilot, screen, 1)
        await fill(pilot, screen, "f-stage-name", "a" * limit)
        await highlight(pilot, screen, 2)
        await fill(pilot, screen, "f-stage-name", ex("hostile", "controls", "raw", "name"))
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    names = [s["name"] for s in record(path, "p1")["stages"]]
    assert names == [PORTAL[0]["name"], "a" * limit, ex("hostile", "controls", "stage", "name")]


# =========================================================================== #
# LLR-5708.1 — the terminal's alt keys and the plain fallback (TC-6335)
# =========================================================================== #
async def test_tc_6335_terminal_alt_keys_act_and_plain_letters_stay_text(frozen, tmp_path):
    """TC-6335 (LLR-5708.1, E3-G1-9): `ESC n`/`ESC x` parse as `alt+n`/`alt+x`; posted as
    the terminal delivers them they add and remove a draft; `n`/`x` with `#f-stages`
    focused do the same; `n`/`x` in `#f-stage-name`, `#f-stage-start`, `#f-stage-end`
    and `#f-name` insert their characters and change no stage; on `#f-color` and on
    `#save` they change no stage either — 4/4. NC: `alt+n` unbound, or a plain binding
    firing while an input or another widget has focus."""
    assert _parse("\x1bn") + _parse("\x1bx") == [("alt+n", "n"), ("alt+x", "x")]
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        project_name = await _end_of(pilot, screen, "f-name")
        was = project_name.value
        await post_key(pilot, "alt+n", "n")                 # from inside an input
        assert len(rows(screen)) == len(PORTAL) + 1
        assert project_name.value == was
        await fill(pilot, screen, "f-stage-name", "Nueva")
        await _end_of(pilot, screen, "f-stage-name")
        await post_key(pilot, "alt+x", "x")
        assert rows(screen) == PREFILL["rows"]
        await focus(pilot, screen, "f-stages")
        await pilot.press("n")
        await settle(pilot, 2)
        assert len(rows(screen)) == len(PORTAL) + 1
        await focus(pilot, screen, "f-stages")
        await pilot.press("x")
        await settle(pilot, 2)
        assert rows(screen) == PREFILL["rows"]
        await highlight(pilot, screen, 0)
        for wid in ("f-stage-name", "f-stage-start", "f-stage-end", "f-name"):
            inp = await _end_of(pilot, screen, wid)
            was = inp.value
            await pilot.press("n", "x")
            await settle(pilot, 2)
            assert inp.value == was + "nx", wid
            assert len(rows(screen)) == len(PORTAL), wid
        now = rows(screen)
        for wid in ("f-color", "save"):
            await focus(pilot, screen, wid)
            await pilot.press("n", "x")
            await settle(pilot, 2)
            assert type(app.screen).__name__ == "ProjectModal", wid
            assert rows(screen) == now, wid


# =========================================================================== #
# LLR-5708.2 — shipped keys, key line, ids, tab order (TC-6336)
# =========================================================================== #
@pytest.mark.parametrize("size", [(118, 30), (80, 24)])
async def test_tc_6336_the_shipped_keys_key_line_ids_and_tab_order_stand(frozen, tmp_path, size):
    """TC-6336 (LLR-5708.2, `project_key_line`): at 118×30 and 80×24 the key line equals
    `project_key_line`; the shipped ids keep their relative order; `tab` from
    `#f-date-links` reaches `#f-stages` first and only stage widgets before `Save`;
    `p`, `P` → `e`, `alt+t`, `alt+d`, `escape` and `alt+s` still act — 4/4. NC: a word
    of the key line changed, or the stage widgets moved before `#f-name`."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=size) as pilot:
        await boot(pilot)
        screen = await open_new(pilot)
        assert _key_line(screen) == EX["project_key_line"]
        ids = _dom_ids(screen)
        assert [i for i in ids if i in SHIPPED_ORDER] == list(SHIPPED_ORDER)
        await focus(pilot, screen, "f-date-links")
        seen = []
        for _ in range(len(STAGE_FIELDS) + 3):
            await pilot.press("tab")
            await pilot.pause()
            seen.append(focused_id(app))
            if seen[-1] == "save":
                break
        assert seen[0] == "f-stages", seen
        assert seen[-1] == "save" and set(seen[:-1]) <= set(STAGE_IDS), seen
        await pilot.press("escape")
        await settle(pilot)
        assert type(app.screen).__name__ not in ("ProjectModal",)
        screen = await open_edit(pilot, "p1")
        assert _key_line(screen) == EX["project_key_line"]
        for key in ("alt+t", "alt+d"):
            await pilot.press(key)
            await settle(pilot)
            assert type(app.screen).__name__ == "CalendarModal", key
            await pilot.press("escape")
            await settle(pilot)
            assert type(app.screen).__name__ == "ProjectModal", key
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"


# =========================================================================== #
# LLR-5708.3 — the stage keys live on the form only (TC-6337)
# =========================================================================== #
async def test_tc_6337_the_stage_keys_are_bound_only_on_the_form(frozen, tmp_path):
    """TC-6337 (LLR-5708.3): `ProjectModal.BINDINGS` holds priority `alt+n` → `stage_add`
    and `alt+x` → `stage_delete`; no `KEYMAP` row binds `alt+n`/`alt+x` or a stage
    add/delete action; the label names both keys; the button set is the shipped one —
    4/4. NC: a stage row in `KEYMAP` or a stage button."""
    from textual.binding import Binding
    found = {}
    for b in modals.ProjectModal.BINDINGS:
        key, action, prio = ((b.key, b.action, b.priority) if isinstance(b, Binding)
                             else (b[0], b[1], False))
        for k in key.split(","):
            found[k.strip()] = (action, prio)
    assert found.get("alt+n") == ("stage_add", True)
    assert found.get("alt+x") == ("stage_delete", True)
    for k in keymap.KEYMAP:
        keys = {x.strip() for x in k.keys.split(",")}
        assert not keys & {"alt+n", "alt+x"}, k
        assert not k.action.startswith(("stage_add", "stage_delete")), k
    assert "alt+n" in EX["stage_label"] and "alt+x" in EX["stage_label"]
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        assert plain(screen.query_one("#f-stages-label", Label).content) == EX["stage_label"]
        assert {b.id for b in screen.query(Button)} == SHIPPED_BUTTONS


# =========================================================================== #
# LLR-5708.4 — the shipped date echo runs once beside the stage handler (TC-6512)
# =========================================================================== #
async def test_tc_6512_the_date_echo_runs_once_and_stage_typing_leaves_it(frozen, tmp_path,
                                                                          monkeypatch):
    """TC-6512 (LLR-5708.4): `fri` in `#f-start` shows the shipped echo (`date_echo` under
    the dialog's calendar), the mixin's handler runs once for the change and no stage
    draft changes; typing `Diseño 2` in `#f-stage-name` changes the highlighted row and
    leaves the key line at `project_key_line` with no further echo run — 3/3. NC: the
    mixin's handler shadowed (no echo) or called again through `super()` (twice)."""
    runs: list[str] = []
    shipped = modals.DatePickerMixin.__dict__["on_input_changed"]

    def counted(self, event):
        runs.append(event.input.id)
        return shipped(self, event)

    monkeypatch.setattr(modals.DatePickerMixin, "on_input_changed", counted)
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        await focus(pilot, screen, "f-start")
        runs.clear()
        screen.query_one("#f-start", Input).value = "fri"
        await settle(pilot, 2)
        assert runs.count("f-start") == 1, runs
        echo = modals.date_echo("fri", frozen, screen.echo_calendar())
        assert _key_line(screen) == "start → " + echo.plain
        assert "start → " + echo.plain in _painted(app)          # painted, not only set
        assert rows(screen) == PREFILL["rows"] and fields(screen) == PREFILL["fields"]
        await retype(pilot, screen, "f-stage-name", PORTAL[1]["name"] + " 2")
        assert rows(screen)[0] == PORTAL[1]["name"] + " 2"
        assert _key_line(screen) == EX["project_key_line"]
        assert runs.count("f-start") == 1, runs


# =========================================================================== #
# LLR-5708.5 — an empty stage list disables the fields (TC-6514, R-E5-2, E5-G1-2)
# =========================================================================== #
def _stage_fields_state(screen) -> list[bool]:
    return [screen.query_one(f"#{wid}").disabled for wid in STAGE_FIELDS]


async def test_tc_6514_an_empty_stage_list_disables_the_fields_and_shows_the_hint(frozen,
                                                                                   tmp_path):
    """TC-6514 (LLR-5708.5, R-E5-2): while the stage list is empty — a new project, and
    an edit after its last stage is deleted — the four stage fields are disabled, the
    name field shows `alt+n adds a stage`, focus never rests on one of them (`tab` goes
    from the list straight to Save) and text typed then lands in the focused enabled
    field, never in a stage field; `alt+n` enables them with the shipped placeholders
    and the typed name becomes the saved stage. Why: the owner's first move on a new
    project is to type a stage name, and text typed with no stage to hold it was
    dropped on save without a word (E5-G1-2). NC: leave the fields enabled with no
    draft → the typed name is accepted and silently lost on save: RED."""
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        # 1. a new project: the list is empty
        screen = await open_new(pilot)
        assert rows(screen) == []
        assert _stage_fields_state(screen) == [True] * 4
        assert screen.query_one("#f-stage-name", Input).placeholder == EMPTY_HINT
        await focus(pilot, screen, "f-stage-name")
        assert focused_id(app) not in STAGE_FIELDS
        await focus(pilot, screen, "f-date-links")
        await pilot.press("tab")
        await pilot.pause()
        assert focused_id(app) == "f-stages"
        await pilot.press("tab")
        await pilot.pause()
        assert focused_id(app) == "save"
        await focus(pilot, screen, "f-name")
        await type_text(pilot, "Obra")
        assert screen.query_one("#f-name", Input).value == "Obra"
        assert fields(screen)["name"] == ""
        # 2. alt+n: the fields wake with the shipped placeholders
        await post_key(pilot, "alt+n", "n")
        ph = PREFILL["placeholders"]
        assert _stage_fields_state(screen) == [False] * 4
        assert screen.query_one("#f-stage-name", Input).placeholder == ph["name"]
        assert focused_id(app) == "f-stage-name"
        await type_text(pilot, "Diseño")
        assert rows(screen) == ["Diseño"]
        await save(pilot)
        assert [st["name"] for st in record_named(path, "Obra")["stages"]] == ["Diseño"]
        # 3. an edit: delete every stage from inside the name field
        screen = await open_edit(pilot, "p1")
        assert _stage_fields_state(screen) == [False] * 4
        await focus(pilot, screen, "f-stage-name")
        for _ in PORTAL:
            await post_key(pilot, "alt+x", "x")
        assert rows(screen) == []
        assert _stage_fields_state(screen) == [True] * 4
        assert screen.query_one("#f-stage-name", Input).placeholder == EMPTY_HINT
        # the list takes the focus (its `n` adds a stage), never the project name,
        # whose selected text the next key would replace
        assert focused_id(app) == "f-stages"
        await type_text(pilot, "abc")
        assert rows(screen) == [] and fields(screen)["name"] == ""
        assert screen.query_one("#f-name", Input).value == "Portal"
        await post_key(pilot, "alt+n", "n")
        assert _stage_fields_state(screen) == [False] * 4
        assert screen.query_one("#f-stage-name", Input).placeholder == ph["name"]


# =========================================================================== #
# LLR-5704.8 — every row keeps its readable height (TC-6515, R-BE-1, F-CAP-1)
# =========================================================================== #
def _short_rows(screen) -> dict:
    """The `Horizontal` rows of `#modal-box` shorter than their tallest child (its
    outer height plus its vertical margin): `{row: (height, needed)}`."""
    from textual.containers import Horizontal
    out = {}
    for i, row in enumerate(screen.query_one("#modal-box").query_children(Horizontal)):
        need = max(c.outer_size.height + c.styles.margin.top + c.styles.margin.bottom
                   for c in row.children)
        if row.outer_size.height < need:
            out[row.id or f"row {i} ({row.children[0].id or plain(row.children[0].content)})"] = \
                (row.outer_size.height, need)
    return out


def _painted_in(app, widget) -> str:
    """What the screen paints inside `widget`'s visible part (its region cut by its clip)."""
    geo = app.screen.find_widget(widget)
    r = geo.region.intersection(geo.clip)
    strips = app.screen._compositor.render_strips(app.screen.size)
    return "\n".join(strips[y].crop(r.x, r.right).text for y in range(r.y, r.bottom))


@pytest.mark.parametrize("size", [(196, 62), (194, 29), (118, 30)])
async def test_tc_6515_every_row_of_the_form_keeps_its_readable_height(frozen, tmp_path, size):
    """TC-6515 (LLR-5704.8, R-BE-1): at 196×62, 194×29 and 118×30, on `p` and on `P` →
    `e` with a full stage list (`stages_max` stages: `#f-stages` at its bounded height),
    no `Horizontal` row of the form is shorter than its tallest child, the `.modal-grid`
    cells are `grid_heights`, and `#f-team` and `#f-date-links`, scrolled into view,
    paint their chosen value — 6/6. Why: the batch-end capture (F-CAP-1) showed the stage
    editor squashing the shipped Team and Linked dates rows to one cell at 196×62 — the
    owner could no longer read or check his team country or his linked-dates rule. NC:
    leave either row at Textual's default `height: 1fr` → the row shrinks to 1 cell, its
    select paints only its top border: RED."""
    path = portal_board(tmp_path / "board.json", stages=_thirty_two(EX["stages_max"]))
    app = make_app(path)
    async with app.run_test(size=size) as pilot:
        await boot(pilot)
        for opener in (open_new, open_edit):
            screen = await opener(pilot)
            assert _short_rows(screen) == {}, (size, opener.__name__)
            assert [w.outer_size.height for w in screen.query_one(".modal-grid").children] \
                == EX["grid_heights"]
            for wid in ("f-team", "f-date-links"):
                sel = screen.query_one(f"#{wid}", Select)
                label = next(plain(p) for p, v in sel._options if v == sel.value)
                sel.scroll_visible(animate=False)
                await settle(pilot)
                shown = _painted_in(app, sel)
                assert label in shown, (size, opener.__name__, wid, label, shown)
            await pilot.press("escape")
            await settle(pilot)
            if type(app.screen).__name__ == "ProjectPicker":
                await pilot.press("escape")
                await settle(pilot)


# =========================================================================== #
# AT-5702 — a hostile board opens in the form
# =========================================================================== #
async def test_at_5702_a_hostile_board_opens_the_form_with_safe_stages(frozen, tmp_path):
    """AT-5702 (HLR-5702; LLR-5702.1-.9): a raw board whose projects hold a non-list,
    non-objects, bad and duplicate ids, 5,000 entries, long and blank names, controls,
    unreadable dates, an end before a start and unknown states opens; `P` → `e` on each
    lists the `hostile` rows and fields with no traceback; saving the 5,000 project
    writes only the 32 normalised stages."""
    h = ex("hostile")
    bad = [{"id": c["raw_id"], "name": c["stage"]["name"] if c["stage"] else f"Bad {i}"}
           for i, c in enumerate(h["bad_ids"])]
    names = [{"id": f"n{i}", "name": c["raw"]} for i, c in enumerate(h["names"])]
    dates = [{"id": f"d{i}", "name": f"D{i}", "start": c["raw"]} for i, c in enumerate(h["dates"])]
    states = [{"id": f"st{i}", "name": f"S{i}", "state": c["raw"]} for i, c in enumerate(h["states"])]
    many = [{"id": f"s{i}", "name": f"Stage {i}"} for i in range(h["count"]["raw_count"])]
    spec = {
        "notlist": (h["not_list"][0]["raw"], []),
        "nonobj": (h["non_objects"]["raw"], [s["name"] for s in h["non_objects"]["stages"]]),
        "badids": (bad, [c["stage"]["name"] for c in h["bad_ids"] if c["stage"]]),
        "dups": (h["duplicates"]["raw"], [s["name"] for s in h["duplicates"]["stages"]]),
        "many": (many, [s["name"] for s in h["count"]["stages"]]),
        "names": (names, [c["name"] for c in h["names"]]),
        "ctl": ([h["controls"]["raw"]], [h["controls"]["stage"]["name"]]),
        "dates": (dates, [s["name"] for s in dates]),
        "ebs": ([h["end_before_start"]["before"]], [h["end_before_start"]["stage"]["name"]]),
        "states": (states, [s["name"] for s in states]),
    }
    path = write_board(tmp_path / "board.json",
                       [project(pid, pid, raw) for pid, (raw, _r) in spec.items()])
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        for pid, (_raw, want) in spec.items():
            screen = await open_edit(pilot, pid)
            assert rows(screen) == want, pid
            if pid == "ctl":
                assert fields(screen) == _fields_of(h["controls"]["stage"])
            if pid == "ebs":
                assert fields(screen) == _fields_of(h["end_before_start"]["stage"])
            if pid in ("dates", "states"):
                for i, c in enumerate(h[pid]):
                    await highlight(pilot, screen, i)
                    got = fields(screen)
                    if pid == "dates":
                        assert got["start"] == (c["date"] or ""), c["raw"]
                    else:
                        assert got["state"] == c["state"], c["raw"]
            if pid == "many":
                await save(pilot)
                assert type(app.screen).__name__ == "ProjectPicker"
            else:
                await pilot.press("escape")
                await settle(pilot)
            await pilot.press("escape")
            await settle(pilot)
        assert app.is_running
    assert record(path, "many")["stages"] == h["count"]["stages"]


# =========================================================================== #
# AT-5704 — the stage editor
# =========================================================================== #
async def test_at_5704_the_stage_editor(frozen, tmp_path):
    """AT-5704 (HLR-5704, HLR-5708): `P` → `e` on the three-stage project shows the label,
    the rows and row 0's fields; row 1's name edited → its row follows; `alt+n` adds an
    `(unnamed stage)` row and focuses the name; a name typed, `tab` walks start → end →
    state; `alt+x` removes the highlighted row; a 32-stage draft refuses `alt+n` with the
    notice; `n`/`x` act in the list and stay text in an input; hostile names show
    literally; saved, the new stage's id matches `new_id.pattern`."""
    hostile = [{"id": f"h{i}", "name": r["raw"]} for i, r in enumerate(ex("form", "hostile_rows"))]
    path = portal_board(tmp_path / "board.json", extra_projects=[
        project("p32", "Full", _thirty_two(EX["stages_max"])),
        project("ph", "Hostile", hostile)])
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        screen = await open_edit(pilot, "p1")
        assert plain(screen.query_one("#f-stages-label", Label).content) == EX["stage_label"]
        assert rows(screen) == PREFILL["rows"] and stage_list(screen).highlighted == 0
        assert fields(screen) == PREFILL["fields"]
        await highlight(pilot, screen, 1)
        await retype(pilot, screen, "f-stage-name", PORTAL[1]["name"] + " 2")
        assert rows(screen)[1] == PORTAL[1]["name"] + " 2"
        await post_key(pilot, "alt+n", "n")
        assert rows(screen)[-1] == EX["unnamed_row"] and focused_id(app) == "f-stage-name"
        await type_text(pilot, "Cierre")
        walk = []
        for _ in range(3):
            await pilot.press("tab")
            await pilot.pause()
            walk.append(focused_id(app))
        assert walk == ["f-stage-start", "f-stage-end", "f-stage-state"]
        await highlight(pilot, screen, 2)
        await post_key(pilot, "alt+x", "x")
        assert rows(screen) == [PREFILL["rows"][0], PORTAL[1]["name"] + " 2", "Cierre"]
        inp = await _end_of(pilot, screen, "f-stage-name")
        was = inp.value
        await pilot.press("n", "x")
        await settle(pilot, 2)
        assert inp.value == was + "nx" and len(rows(screen)) == 3
        await fill(pilot, screen, "f-stage-name", was)
        await focus(pilot, screen, "f-stages")
        await pilot.press("n")
        await settle(pilot, 2)
        assert len(rows(screen)) == 4
        await focus(pilot, screen, "f-stages")
        await pilot.press("x")
        await settle(pilot, 2)
        assert len(rows(screen)) == 3
        await save(pilot)
        new_id = record(path, "p1")["stages"][-1]["id"]
        assert re.fullmatch(EX["new_id"]["pattern"], new_id)
        await pilot.press("escape")
        await settle(pilot)
        screen = await open_edit(pilot, "p32")
        await post_key(pilot, "alt+n", "n")
        assert len(rows(screen)) == EX["stages_max"]
        assert len(warnings_with(app, ex("form", "too_many", "notice"))) == 1
        await pilot.press("escape")
        await settle(pilot)
        await pilot.press("escape")
        await settle(pilot)
        screen = await open_edit(pilot, "ph")
        ol = stage_list(screen)
        for i, r in enumerate(ex("form", "hostile_rows")):
            prompt = ol.get_option_at_index(i).prompt
            assert isinstance(prompt, Text) and prompt.plain == r["row_plain"]
            assert len(prompt.spans) == r["row_spans"]


# =========================================================================== #
# AT-5705 — date words, state and refusals in place
# =========================================================================== #
async def test_at_5705_date_words_state_and_refusals(frozen, tmp_path):
    """AT-5705 (HLR-5705): on `s2` the date words save their ISO days and a blank date
    `null`; `banana` in start or end, `mañana`, `fri\\x07` and 100,000 characters each
    refuse with their `date_refusals` text, the board unchanged; a reversed pair refuses
    with `end_before_start`; the same day saves; a blank and an 81-character name refuse;
    a name with controls saves cleaned; the state Select offers the three states and
    saves the chosen one."""
    words = ex("date_words")
    path = portal_board(tmp_path / "board.json")
    app = make_app(path)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        for word, iso in words.items():
            screen = await open_edit(pilot, "p1")
            await highlight(pilot, screen, 1)
            await retype(pilot, screen, "f-stage-start", word)
            await fill(pilot, screen, "f-stage-end", "")
            await save(pilot)
            assert type(app.screen).__name__ == "ProjectPicker", word
            s2 = record(path, "p1")["stages"][1]
            assert (s2["start"], s2["end"]) == (iso, None), word
            await pilot.press("escape")
            await settle(pilot)
        before = path.read_bytes()
        screen = await open_edit(pilot, "p1")
        await highlight(pilot, screen, 1)
        for key, wid, text in _REFUSALS:
            app.clear_notifications()
            await fill(pilot, screen, wid, text)
            await save(pilot)
            assert len(warnings_with(app, ex("date_refusals", key))) == 1, key
            assert type(app.screen).__name__ == "ProjectModal" and path.read_bytes() == before
            await fill(pilot, screen, wid, "")
        ebs = ex("hostile", "end_before_start")
        await fill(pilot, screen, "f-stage-start", ebs["before"]["start"])
        await fill(pilot, screen, "f-stage-end", ebs["before"]["end"])
        await save(pilot)
        assert len(warnings_with(app, ex("form", "refusals", "end_before_start"))) == 1
        for text, key in (("   ", "no_name"), ("a" * (EX["stage_name_max"] + 1), "name_too_long")):
            await fill(pilot, screen, "f-stage-name", text)
            await save(pilot)
            assert len(warnings_with(app, ex("form", "refusals", key))) == 1, key
        assert path.read_bytes() == before
        await fill(pilot, screen, "f-stage-end", ebs["same_day"]["end"])
        await fill(pilot, screen, "f-stage-name", ex("hostile", "controls", "raw", "name"))
        sel = screen.query_one("#f-stage-state", Select)
        assert [v for _p, v in sel._options] == EX["stage_states"]
        await set_state(pilot, screen, EX["stage_states"][2])
        await save(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
    s2 = record(path, "p1")["stages"][1]
    assert (s2["name"], s2["start"], s2["end"], s2["state"]) == (
        ex("hostile", "controls", "stage", "name"), ebs["same_day"]["start"],
        ebs["same_day"]["end"], EX["stage_states"][2])


# =========================================================================== #
# AT-5708 — keys, Windows-first and modal geometry
# =========================================================================== #
@pytest.mark.parametrize("size", [(118, 30), (80, 24)])
async def test_at_5708_keys_windows_first_and_the_modal_geometry(frozen, tmp_path, monkeypatch,
                                                                 size):
    """AT-5708 (HLR-5708, HLR-5709): `p` and `P` → `e` open the form; the stage widgets
    sit after Linked dates and before Save in DOM and tab order; the key line is
    `project_key_line`; the box is `project_box_width`; the `.modal-grid` children are
    `grid_heights`; the buttons are the shipped four; no `KEYMAP` row binds a stage key;
    the label names `alt+n`/`alt+x`; `fri` in `#f-start` echoes once and typing in the
    stage name leaves the key line."""
    runs: list[str] = []
    shipped = modals.DatePickerMixin.__dict__["on_input_changed"]

    def counted(self, event):
        runs.append(event.input.id)
        return shipped(self, event)

    monkeypatch.setattr(modals.DatePickerMixin, "on_input_changed", counted)
    app = make_app(portal_board(tmp_path / "board.json"))
    async with app.run_test(size=size) as pilot:
        await boot(pilot)
        screen = await open_new(pilot)
        _assert_editor(screen)
        await pilot.press("escape")
        await settle(pilot)
        screen = await open_edit(pilot, "p1")
        _assert_editor(screen)
        assert _key_line(screen) == EX["project_key_line"]
        assert screen.query_one("#modal-box").outer_size.width == EX["project_box_width"]
        assert [w.outer_size.height for w in screen.query_one(".modal-grid").children] == \
            EX["grid_heights"]
        assert not any(k.action.startswith(("stage_add", "stage_delete")) for k in keymap.KEYMAP)
        await focus(pilot, screen, "f-date-links")
        await pilot.press("tab")
        await pilot.pause()
        assert focused_id(app) == "f-stages"
        await focus(pilot, screen, "f-start")
        runs.clear()
        screen.query_one("#f-start", Input).value = "fri"
        await settle(pilot, 2)
        assert runs.count("f-start") == 1
        assert _key_line(screen) == "start → " + modals.date_echo(
            "fri", frozen, screen.echo_calendar()).plain
        await retype(pilot, screen, "f-stage-name", "Uno")
        assert _key_line(screen) == EX["project_key_line"] and runs.count("f-start") == 1
        await pilot.press("escape")
        await settle(pilot)
        assert type(app.screen).__name__ == "ProjectPicker"
