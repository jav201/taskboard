"""incG3 — selection, keys, the stage move and markup safety in the stage gantt
(batch 2026-12-17-batch-03 · US-5703).

AT-5729 · HLR-5729 · LLR-5721.6, LLR-5721.7, LLR-5727.2, LLR-5727.7-.9, LLR-5729.1-.9 ·
TC-6402, TC-6411..TC-6414, TC-6419, TC-6420, TC-6481, TC-6484..TC-6486, TC-6489..TC-6493.

Why it matters: the owner walks the stages, tasks and open roadblocks with the arrows
and hands the ONE selection (`TaskboardApp.stage_sel`, R-E3-3) to the entry line `E`;
`<`/`>` put an existing task in the previous or next stage — refused, with the exact
words, where a move makes no sense, undone by one `u`, rolled back when the board cannot
be saved. Off the stage gantt every key keeps its shipped behaviour. Names come from
his boards and his people: a bracket or a control byte in one must paint as typed,
never as markup, and a stage or entry with broken dates must never stop the view.

Every check drives the real `TaskboardApp` (`app.run_test`, real keys: `less_than_sign`,
`greater_than_sign`, `number_sign`, `F`, `E`, `u`, arrows); every expected value is read
from `incG3/examples/examples.json` (`ex`) or computed from it. Board saves that must
fail are made to fail by a monkeypatched `Board.save_atomic`/`Board.save`.
"""
from __future__ import annotations

import importlib
import json
import re

import pytest

from stage_gantt_fixture import (HEXES, PEOPLE, SIZES, BOARDS, as_key, block_at, boot,  # noqa: F401
                                 build, cols, fg, fixture_projects, focus, frame, frozen,
                                 gantt_rows, lines, make_app, need, no_clipboard,
                                 no_stage_projects, open_scope, pick_tag, press, rows_map,
                                 rule_at, search, section, shot, state, status_plain, stripped,
                                 settle, style_at, to_gantt, toasts, walk_to)
from stage_gantt_fixture import ex as _g3_ex


def ex(*path):
    """One committed incG3 expected value (`stage_gantt_fixture.ex`), re-baselined for incR0b
    (R-OWN-9-2, R-E3-B9-3; LLR-5723.3, LLR-5724.2/.4, LLR-5726.2 amended): a silent
    roadblock's LOG lane chip `<W>wd`, its OPEN ROADBLOCKS cell ` NO FOLLOW-UP · <W>wd `
    (21 cells below 100 columns, the title giving the 2) and its THREAD line `· <W>wd` —
    `<W>` its days without follow-up in working days on the fixture boards' own calendar
    (`r0b_fixture.rebase_stage`); every other value as committed."""
    import stage_gantt_fixture as sg
    from r0b_fixture import rebase_stage, settings_calendar
    titles = [e["text"] for ps in sg.PROJECTS.values() for p in ps for e in p["entries"]]
    return rebase_stage(_g3_ex(*path), path, sg.TODAY, settings_calendar(sg._settings()),
                        titles)


H = ex("literal", "hostile")


def _said(app, msg: str) -> bool:
    """A refusal or outcome reached the owner: a toast or the status line."""
    return any(m == msg for m, _s, _k in toasts(app)) or msg in status_plain(app)


def _strips(app) -> list:
    mod = importlib.import_module("taskboard.strip")
    out = []
    for screen in app.screen_stack:
        out.extend(w for w in screen.query(mod.WhenStrip)
                   if getattr(w, "kind", None) == "entry")
    return out


def _unstage(projects, tid):
    for plist in projects.values():
        for p in plist:
            for t in p["tasks"]:
                if t["id"] == tid:
                    t["stage"] = None
    return projects


def _record(path, tid):
    raw = json.loads(path.read_text(encoding="utf-8"))
    return next(t for t in raw["tasks"] if t["id"] == tid)


def _task(app, tid):
    return app.board.task_by_id(tid)


async def _resize(pilot, size) -> None:
    """`resize_terminal`, then wait until `#board` is laid out at the new size and its
    own Resize (`refresh_view`, where the heal runs) is handled. Textual hands the
    screen the Resize from a 1/120 s timer, and `Pilot.pause()` calls the app idle by
    the CPU clock — 15.6 ms ticks on Windows — so there one pause can end before that
    timer fires (CI windows-latest: the selection was read before the heal)."""
    before = pilot.app.query_one("#board").size
    await pilot.resize_terminal(*size)
    for _ in range(200):
        if pilot.app.query_one("#board").size != before:
            break
        await pilot.pause(0.01)
    else:
        raise AssertionError(f"#board never laid out at {size}")
    await settle(pilot, 2)


# =========================================================================== #
# LLR-5721.6 / LLR-5721.7 — off the stage mode; the `no stage` group
# =========================================================================== #
async def test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode(tmp_path):
    """TC-6481 (LLR-5721.6): on a board with no stages in the gantt, `↓`/`↑` move
    `selected_task_id` as shipped, `F` cycles `board.visible_projects` then off, `esc`
    clears the search then the focus — and after every key `stage_sel` is `None` and the
    drawn row map is empty."""
    app = make_app(build(tmp_path / "plain", no_stage_projects()))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await to_gantt(pilot)

        def quiet():
            assert getattr(app, "stage_sel", "<absent>") is None
            assert getattr(app, "_stage_rows", "<absent>") == {}
        s0 = app.selected_task_id
        await press(pilot, "down")
        s1 = app.selected_task_id
        assert s1 is not None and s1 != s0
        quiet()
        await press(pilot, "up")
        assert app.selected_task_id == s0
        quiet()
        visible = [p.id for p in app.board.visible_projects(app.show_archived)]
        seen = []
        for _ in range(len(visible) + 1):
            await press(pilot, "F")
            seen.append(app.focused_project_id)
            quiet()
        assert seen == visible + [None]
        await press(pilot, "F")
        await search(pilot, "pagos")
        await press(pilot, "escape")
        assert app.search_query is None and app.focused_project_id == visible[0]
        await press(pilot, "escape")
        assert app.focused_project_id is None
        quiet()


async def test_TC_6492_LLR_5721_7_no_stage_group_and_its_move(tmp_path):
    """TC-6492 (LLR-5721.7, R-E3-5): App móvil's task with no stage is drawn under a
    `no stage` row after the project's last stage rows, and `>` on it moves it to the
    project's first stage."""
    projects = _unstage(fixture_projects(), "t-push")
    built = build(tmp_path / "ns", projects)
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "board")
        ls = gantt_rows(lines(frame(app)))
        label_w = cols(196)[0]
        stage_rows = [i for i, r in enumerate(ls) if "Publicación" in r[:label_w]]
        assert stage_rows, ls
        last_stage = max(stage_rows)
        ns = [i for i, r in enumerate(ls) if r[:label_w].strip().endswith("no stage")]
        assert len(ns) == 1 and ns[0] > last_stage, ls
        assert "Notificaciones push" in ls[ns[0] + 1]
        assert await walk_to(pilot, ("task", "t-push"))
        await press(pilot, "greater_than_sign")
        first = ex("stage_info", "p-app")
        first_id = min(first, key=lambda sid: first[sid]["start"])
        assert _task(app, "t-push").stage == first_id


async def test_TC_6493_LLR_5721_7_no_group_without_unstaged_tasks_or_stages(tmp_path):
    """TC-6493 (LLR-5721.7): a staged project whose tasks all sit in stages draws no
    `no stage` row, and a project with no stages draws no such row either (nor any row)."""
    projects = fixture_projects()
    app_p = projects["dev"][1]
    app_p["stages"], app_p["entries"] = [], []
    for t in app_p["tasks"]:
        t["stage"] = None
    txt, _st = await shot(tmp_path / "b", "196x62", "board", projects=projects)
    rows = gantt_rows(lines(txt))
    label_w = cols(196)[0]
    assert rows and "◆ GANTT · STAGES" in lines(txt)[0]
    assert not [r for r in rows if r[:label_w].strip().endswith("no stage")]
    assert not [r for r in rows if "App móvil" in r]


# =========================================================================== #
# LLR-5727.2 / .7 / .8 / .9 — F, #, esc and E in the stage mode
# =========================================================================== #
def _with_stage_less(projects):
    projects["dev"].append(dict(id="p-ingest", name="Ingest de datos", color="amber",
                                tags=[], start=None, due=None, stages=[], entries=[],
                                tasks=[dict(id="t-noct", title="Pipeline nocturno",
                                            stage=None, phase="Doing", s="12-10", e="12-20",
                                            prio="normal", blocked=False, milestone=False,
                                            people=[])]))
    projects["ops"].append(dict(id="o-guard", name="Guardias Acme", color="green",
                                tags=["acme"], start=None, due=None, stages=[], entries=[],
                                tasks=[dict(id="t-rol", title="Rol de guardias", stage=None,
                                            phase="Doing", s="12-10", e="12-30",
                                            prio="normal", blocked=False, milestone=False,
                                            people=[])]))
    return projects


async def test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off(tmp_path):
    """TC-6402 (LLR-5727.2): on Desarrollo `F` goes Portal Acme → App móvil → off, never
    to the stage-less Ingest de datos; on `# acme` Portal Acme → Soporte Acme → off, never
    to the stage-less Guardias Acme."""
    app = make_app(build(tmp_path / "f", _with_stage_less(fixture_projects())))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await to_gantt(pilot)
        seen = []
        for _ in range(3):
            await press(pilot, "F")
            seen.append(app.focused_project_id)
        assert seen == [a.split("/")[1] for a in ex("scopes", "board", "active")] + [None]
        await pick_tag(pilot, "acme")
        seen = []
        for _ in range(3):
            await press(pilot, "F")
            seen.append(app.focused_project_id)
        assert [s.split(":")[-1] if s else s for s in seen] == [
            a.split("/")[1] for a in ex("scopes", "lens_acme", "active")] + [None]


async def test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker(tmp_path):
    """TC-6484 (LLR-5727.7): `#` in the stage gantt opens batch 5's tag picker; `↵` on
    `acme` draws Portal Acme and Soporte Acme (`scopes.lens_acme.active_names`) with the
    pre-lens `stage_sel` reset to `None`."""
    app = make_app(build(tmp_path / "t"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await to_gantt(pilot)
        await press(pilot, "down")
        assert getattr(app, "stage_sel", None) is not None
        await press(pilot, "number_sign")
        assert type(app.screen).__name__ == "TagPicker"
        scr = app.screen
        target = next(i for i, r in enumerate(scr.rows) if r.tag == "acme")
        for _ in range(abs(target - scr.cursor)):
            await press(pilot, "down" if target > scr.cursor else "up")
        await press(pilot, "enter")
        from stage_gantt_fixture import project_names
        rows = gantt_rows(lines(frame(app)))
        assert project_names(rows, 196) == ex("scopes", "lens_acme", "active_names")
        assert app.stage_sel is None


async def test_TC_6485_LLR_5727_8_esc_clears_search_then_focus_then_the_lens(tmp_path):
    """TC-6485 (LLR-5727.8): on `# acme` with a query and a focus, three `esc` clear the
    search, then the focus, then leave the lens; `stage_sel` is `None` after each."""
    app = make_app(build(tmp_path / "e"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        await press(pilot, "F")
        await search(pilot, "sso")
        assert app.search_query and app.focused_project_id and app.lens_tag
        await press(pilot, "down")
        await press(pilot, "escape")
        assert app.search_query is None and app.focused_project_id and app.lens_tag
        assert getattr(app, "stage_sel", "<absent>") is None
        await press(pilot, "down")
        await press(pilot, "escape")
        assert app.focused_project_id is None and app.lens_tag
        assert getattr(app, "stage_sel", "<absent>") is None
        await press(pilot, "down")
        await press(pilot, "escape")
        assert not app.lens_tag
        assert getattr(app, "stage_sel", "<absent>") is None


async def test_TC_6486_LLR_5727_9_E_keeps_stage_sel_as_its_selection(tmp_path, monkeypatch):
    """TC-6486 (LLR-5727.9): with each `selection.e_targets` selected, `E` leaves
    `stage_sel` equal to the target — on the open board it opens the entry strip ON it:
    the selection the strip receives (`strip.echo_entry`'s selection at the press, and the
    app's `_entry_selection()` it is read from) is that same `stage_sel`, never the
    selected task or the focused project (E5 mutant ruling F-2); with nothing selected
    `stage_sel` stays `None`. In a lens incG2 refuses `E` (R-E3-7): no strip opens and the
    selection is unchanged (LLR-5727.9 as amended, R-E4-3 F2)."""
    strip_mod = importlib.import_module("taskboard.strip")
    received = []
    real_echo = strip_mod.echo_entry

    def spy(board, selection, *rest, **kw):
        received.append(selection)
        return real_echo(board, selection, *rest, **kw)

    monkeypatch.setattr(strip_mod, "echo_entry", spy)
    t = ex("selection", "e_targets")
    app = make_app(build(tmp_path / "own"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        await press(pilot, "E")
        assert getattr(app, "stage_sel", "<absent>") is None
        if _strips(app):
            await press(pilot, "escape")
        for name in ("stage_s3", "open_e4"):
            assert await walk_to(pilot, t[name]), name
            received.clear()
            await press(pilot, "E")
            assert len(_strips(app)) == 1, name
            assert app.stage_sel == as_key(t[name]), name
            assert received and as_key(received[0]) == as_key(t[name]), (name, received)
            assert as_key(app._entry_selection()) == as_key(t[name]), name
            if _strips(app):
                await press(pilot, "escape")
    app = make_app(build(tmp_path / "lens"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        for name in ("lens_stage_o2", "lens_task_t_mesa", "lens_entry_o_e2"):
            assert await walk_to(pilot, t[name]), name
            await press(pilot, "E")
            assert not _strips(app), name          # refused in a lens (LLR-5727.9 as amended)
            assert app.stage_sel == as_key(t[name]), name
            if _strips(app):
                await press(pilot, "escape")
    app = make_app(build(tmp_path / "retro"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "retro")
        assert await walk_to(pilot, t["closed_retro"])
        await press(pilot, "E")
        assert not _strips(app)                     # refused in a lens (LLR-5727.9 as amended)
        assert app.stage_sel == as_key(t["closed_retro"])


# =========================================================================== #
# LLR-5729.1 — the one selection over the drawn rows
# =========================================================================== #
async def test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse(tmp_path):
    """TC-6411 (LLR-5729.1): Portal Acme at 196×62 holds the row map
    `stage_rows.project.196x62` (`key_counts` keys, no project row); `↓` walks
    `selection.walk_project_196x62_first4`, `↑` at the first row stays, `↓` clamps on the
    last open roadblock, whose row is reverse; a task row sets `selected_task_id`, a stage
    row clears it; `k`/`j` move like `↑`/`↓`."""
    app = make_app(build(tmp_path / "p"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        want = [(i, as_key(k)) for i, k in ex("stage_rows", "project", "196x62")]
        assert rows_map(app) == want
        assert len(want) == ex("key_counts", "project", "196x62")
        assert all(k[0] != "project" for _i, k in want)
        walk = []
        for _ in range(4):
            await press(pilot, "down")
            walk.append(app.stage_sel)
            if app.stage_sel and app.stage_sel[0] == "task":
                assert app.selected_task_id == app.stage_sel[1]
            else:
                assert app.selected_task_id is None
        assert walk == [as_key(k) for k in ex("selection", "walk_project_196x62_first4")]
        await press(pilot, "k", "k", "k", "k", "up")
        assert app.stage_sel == want[0][1]
        await press(pilot, "j")
        assert app.stage_sel == want[1][1]
        for _ in range(len(want) + 2):
            await press(pilot, "down")
        assert app.stage_sel == want[-1][1]
        txt = frame(app)
        row = want[-1][0]
        line = lines(txt)[row]
        title = ex("roadblock_fields", want[-1][1][2], "text")
        assert style_at(txt, row, line.index(title)).reverse


async def test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock(tmp_path):
    """TC-6411 (LLR-5729.1): a selection the new frame folds away heals to
    `selection.heal`: task t-pagos at 80×24 → its stage s3; stage s1 in `* every board`
    at 194×29 (fold 4) → Portal Acme's first drawn stage; a roadblock no longer open →
    `None`."""
    heal = ex("selection", "heal")
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        await _resize(pilot, SIZES["80x24"])
        assert app.stage_sel == as_key(heal["task_t_pagos_80x24"])
        assert app.stage_sel in [k for _i, k in rows_map(app)]
    app = make_app(build(tmp_path / "b"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "all")
        await press(pilot, "down")
        assert app.stage_sel == ("stage", "p-portal", "s1")
        await _resize(pilot, SIZES["194x29"])
        assert app.stage_sel == as_key(heal["stage_s1_all_194x29_fold4"])
    app = make_app(build(tmp_path / "c"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("entry", "p-portal", "e6"))
        proj = app.board.project_by_id("p-portal")
        proj.extra["entries"].append({"id": "e6-r", "stage": "s3", "kind": "resolved",
                                      "at": "2026-12-17", "text": "QA de vuelta",
                                      "owner": None, "next": None, "stakeholders": [],
                                      "parent": "e6", "task_id": None})
        app.refresh_view()
        await press(pilot)
        assert app.stage_sel == heal["entry_gone"]


async def test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks(tmp_path):
    """TC-6411 (LLR-5729.1): in `# acme` the row map is `stage_rows.lens_acme.196x62` (the
    lens board's ids `ops:o-acme`, `ops:t-mesa`) and selecting `ops:t-mesa` sets
    `selected_task_id` to it; a scope change to a lens with no staged project leaves
    `stage_sel` `None`; an own-row move that recomposes the lens keeps the selection."""
    projects = fixture_projects()
    projects["ops"].append(dict(id="o-infra", name="Infra", color="green", tags=["infra"],
                                start=None, due=None, stages=[], entries=[],
                                tasks=[dict(id="t-k8s", title="Migrar a k8s", stage=None,
                                            phase="Doing", s="12-10", e="12-30",
                                            prio="normal", blocked=False, milestone=False,
                                            people=[])]))
    app = make_app(build(tmp_path / "l", projects))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        want = [(i, as_key(k)) for i, k in ex("stage_rows", "lens_acme", "196x62")]
        assert rows_map(app) == want
        assert await walk_to(pilot, ("task", "ops:t-mesa"))
        assert app.selected_task_id == "ops:t-mesa"
        await press(pilot, "escape")                     # leave the lens
        assert app.stage_sel is None
        await press(pilot, "up")
        assert await walk_to(pilot, ("task", "t-pagos"))
        await pick_tag(pilot, "acme")
        assert app.stage_sel is None                     # enter_lens resets it
        assert await walk_to(pilot, ("task", "t-pagos"))
        await press(pilot, "greater_than_sign")          # own row: recompose
        assert _task(app, "t-pagos").stage == ex("stage_move", "forward_from_s3", "to")
        assert app.stage_sel == ("task", "t-pagos")
        await press(pilot, "escape")
        await press(pilot, "down")
        await pick_tag(pilot, "infra")                   # no staged project in scope
        assert getattr(app, "stage_sel", "<absent>") is None


async def test_TC_6411_LLR_5729_1_addendum_E3_G3_14_scroll_and_heal_repaint(tmp_path):
    """TC-6411 (LLR-5729.1, addendum E3-G3-14): on `* every board` at 80×24 (the frame
    scrolls) selecting the last open roadblock row scrolls it into view; a selection healed
    after a resize is painted reverse on its healed row in the same repaint."""
    app = make_app(build(tmp_path / "s"))
    async with app.run_test(size=SIZES["80x24"]) as pilot:
        await open_scope(pilot, "all")
        keys = rows_map(app)
        for _ in range(len(keys) + 1):
            await press(pilot, "down")
        row, key = keys[-1]
        assert app.stage_sel == key
        vp = app.query_one("#viewport")
        top, h = vp.scroll_offset.y, vp.size.height
        assert top <= row < top + h, (row, top, h)
    app = make_app(build(tmp_path / "h"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        await _resize(pilot, SIZES["80x24"])
        healed = app.stage_sel
        row = next(i for i, k in rows_map(app) if k == healed)
        txt = frame(app)
        name = ex("stage_info", "p-portal", healed[2], "name")
        assert style_at(txt, row, lines(txt)[row].index(name)).reverse


# =========================================================================== #
# LLR-5729.2 / LLR-5729.9 — the key seat and Windows delivery
# =========================================================================== #
MERGED_KEYMAP_LEN = 71      # the merged seat before incG3, pinned by tests/test_quick_add.py TC-6175


def test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings():
    """TC-6412 (LLR-5729.2): the seat gains exactly the `<`/`>` rows of slice unit 25
    (gantt-scoped, `stage_move(-1)`/`stage_move(1)`) and their two app bindings; `#`, `F`,
    `E` and `3` keep their shipped rows; `len(KEYMAP)` is the merged count plus 2; the
    README key table carries `Stage−` and `Stage+`."""
    from pathlib import Path
    from taskboard.app import TaskboardApp
    from taskboard.keymap import KEYMAP
    moves = [k for k in KEYMAP if k.action.startswith("stage_move")]
    assert [(k.keys, k.show, k.action, k.label, tuple(k.views or ()), k.group)
            for k in moves] == [
        ("less_than_sign", "<", "stage_move(-1)", "Stage−", ("gantt",), "task"),
        ("greater_than_sign", ">", "stage_move(1)", "Stage+", ("gantt",), "task")]
    binds = {(b.key, b.action) for b in TaskboardApp.BINDINGS}
    assert ("less_than_sign", "stage_move(-1)") in binds
    assert ("greater_than_sign", "stage_move(1)") in binds
    seat = {k.action: k for k in KEYMAP}
    assert seat["tag_lens"].show == "#" and seat["focus_cycle"].show == "F"
    assert seat["entry_strip"].show == "E" and seat["view('gantt')"].show == "3"
    # re-baselined (R-E4-B8-8 / E3-P0-6, batch 2026-12-18-batch-01): incP0's `y` Notices
    # row (LLR-5808.4) is the one row added after incG3; the `<`/`>` rows are unchanged;
    # re-baselined (R-E4-B8-22): incP3's `Q` New project row (LLR-5851.2) is one more;
    # re-baselined (incR0a, E3-R0-11, LLR-5905.1): the `^p Palette` seat row is one more;
    # re-baselined (R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md, batch 2026-12-18-batch-02 incR3a,
    # LLR-5972.1): the `r Postmortem` seat row is one more;
    # re-baselined (R-BE-B11-7, batch 2026-12-22-batch-01 inc11B, LLR-6110.1): the
    # `D Project info` seat row is one more
    assert len(KEYMAP) == MERGED_KEYMAP_LEN + 2 + 1 + 1 + 1 + 1 + 1
    assert [k.keys for k in KEYMAP].count("y") == 1
    assert [k.keys for k in KEYMAP].count("Q") == 1
    assert [k.keys for k in KEYMAP].count("D") == 1
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    assert "Stage−" in readme and "Stage+" in readme


def test_TC_6419_LLR_5729_9_windows_delivery_and_palette_fallback():
    """TC-6419 (LLR-5729.9): Textual's parser turns the typed `<`, `>`, `#` into the seat's
    key names, `_character_to_key` yields each stage-gantt key's seat name (`#`, `F`, `E`,
    `3`, `<`, `>`), and the palette `;` lists `# Tags`, `F Focus`, `E Entry`, `< Stage−`,
    `> Stage+` in the gantt."""
    from textual._xterm_parser import XTermParser
    from textual.keys import _character_to_key
    # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
    # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
    from taskboard.keymap import KEYMAP, palette_rows
    seat = {k.action: [x.strip() for x in k.keys.split(",")] for k in KEYMAP}
    for ch, action in (("#", "tag_lens"), ("F", "focus_cycle"), ("E", "entry_strip"),
                       ("3", "view('gantt')"), ("<", "stage_move(-1)"),
                       (">", "stage_move(1)")):
        assert action in seat, action
        assert _character_to_key(ch) in seat[action], (ch, seat[action])
    for ch, action in (("<", "stage_move(-1)"), (">", "stage_move(1)"), ("#", "tag_lens")):
        got = [getattr(m, "key", None) for m in XTermParser().feed(ch)]
        assert got and got[0] in seat[action], (ch, got)
    listed = {f"{k.show} {k.label}" for k in palette_rows("gantt")}
    for want in ("# Tags", "F Focus", "E Entry", "< Stage−", "> Stage+"):
        assert want in listed, want


# =========================================================================== #
# LLR-5729.3 / LLR-5729.4 — literal names, hostile stored values
# =========================================================================== #
def _hostile_projects():
    projects = fixture_projects()
    portal, q4, app_p = projects["dev"][0], projects["com"][0], projects["dev"][1]
    portal["name"] = H
    portal["stages"] = [s if s[0] != "s3" else (s[0], H) + tuple(s[2:])
                        for s in portal["stages"]]
    for e in portal["entries"]:
        if e["id"] == "e6":
            e["text"] = H
    q4["name"] = H
    for e in q4["entries"]:
        if e["id"] == "q-e3":
            e["text"] = H
    app_p["name"] = ex("literal", "controls_in")
    return projects


def _hostile_people():
    return [(h, H if h in ("maria", "jlopez") else n, r, no, e) for h, n, r, no, e in PEOPLE]


def _literal_ok(line: str) -> bool:
    """Every occurrence of the hostile name on `line` (at least one) ends with exactly its
    stored trailing backslash — none followed by a second one, the escaped double. Every
    occurrence, not the first: on the head the board chip comes first and is painted right
    even under `rich.markup.escape`; the focus suffix after it is where `escape` shows (E5
    mutant ruling F-3)."""
    tail = ex("literal", "trailing_backslashes_literal")
    if not H.endswith("\\" * tail):
        return False
    starts = [m.start() for m in re.finditer(re.escape(H), line)]
    return bool(starts) and all(line[i + len(H):i + len(H) + 1] != "\\" for i in starts)


async def test_TC_6413_LLR_5729_3_every_surface_paints_names_literally(tmp_path):
    """TC-6413 (LLR-5729.3): a project, stage, entry, person and board named
    `literal.hostile` paint exactly as stored — with `literal.trailing_backslashes_literal`
    trailing backslash, never the escaped double — on the head, its board chip, a stage
    row, a LOG label, an OPEN ROADBLOCKS row, the AHEAD line, a THREAD fact and stakeholder
    line, the RETRO facts, a RETRO row, a read-back line and the finished line; a name
    with control bytes paints as `literal.controls_painted_40`."""
    boards = [(BOARDS[0][0], H, BOARDS[0][2])] + list(BOARDS[1:])
    kw = dict(projects=_hostile_projects(), people=_hostile_people(), boards=boards)
    txt, _st = await shot(tmp_path / "p", "196x62", "project", **kw)
    ls = lines(txt)
    surfaces = {"head": ls[0], "chip": ls[0][:ls[0].index("◆")] if "◆" in ls[0] else ""}
    rows = gantt_rows(ls)
    surfaces["stage row"] = next((r for r in rows if ("▲ " + H) in r), "")
    surfaces["LOG label"] = next((r for r in section(ls, "LOG") if r.lstrip().startswith(H)),
                                 "")
    rb = rule_at(ls, "OPEN ROADBLOCKS")
    surfaces["OPEN ROADBLOCKS row"] = next(
        (x for x in ls[(rb or 0) + 1:] if x.startswith(" ▲ " + H)), "") if rb else ""
    surfaces["AHEAD"] = next((x for x in ls if x.startswith(" AHEAD")), "")
    th = rule_at(ls, "THREAD")
    tl = ls[th:] if th is not None else []
    surfaces["THREAD fact"] = next((x for x in tl if "opened · owner " + H in x), "")
    surfaces["stakeholder line"] = next((x for x in tl if ("+ " + H) in x), "")
    assert ("(focused: " + H + ")") in ls[0], ls[0]      # the suffix's one backslash
    txt, _st = await shot(tmp_path / "all", "196x62", "all", **kw)
    la = lines(txt)
    surfaces["finished line"] = next((x for x in la if x.rstrip().endswith(
        "F reads its log back")), "")
    assert any(ex("literal", "controls_painted_40") in x for x in la)
    assert "\x07" not in txt.plain and "\x1b" not in txt.plain
    txt, _st = await shot(tmp_path / "r", "196x62", "retro", **kw)
    lr = lines(txt)
    r = rule_at(lr, "RETRO")
    surfaces["RETRO facts"] = next((x for x in lr if ("«" + H) in x and "longest" in x), "")
    surfaces["RETRO row"] = next((x for x in lr if x.startswith(" ✓ " + H)), "")
    rb2 = rule_at(lr, "THE LOG, READ BACK")
    surfaces["read-back line"] = next((x for x in lr[(rb2 or 0):] if ("▲ " + H) in x),
                                      "") if rb2 else ""
    assert r is not None and H in lr[r]
    assert len(surfaces) == 12
    bad = {k: v for k, v in surfaces.items() if not _literal_ok(v)}
    assert not bad, bad


async def test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values(tmp_path):
    """TC-6414 (LLR-5729.4): a stage with no start keeps its label, chip and tasks and
    draws no bar; a stage whose end is `2026-13-40` draws no bar and a blank chip; an entry
    dated `nope` draws no mark and is not counted (its project's LOG row unchanged, chip
    included — LLR-5729.4 as amended, R-E4-3 F1); an entry on stage
    `ghost` in a single-project scope adds no LOG row — and nothing raises."""
    projects = fixture_projects()
    portal, app_p = projects["dev"]
    portal["stages"] = [s if s[0] != "s4" else {"id": "s4", "name": s[1], "start": None,
                                                "end": "2027-01-15", "state": s[4],
                                                "closed": None} for s in portal["stages"]]
    app_p["stages"] = [s if s[0] != "m2" else {"id": "m2", "name": s[1],
                                               "start": "2027-01-04", "end": "2026-13-40",
                                               "state": s[4], "closed": None}
                       for s in app_p["stages"]]
    ghost = fixture_projects()
    portal["entries"].append(
        {"id": "x-nope", "stage": "s3", "kind": "note", "at": "nope", "text": "Sin fecha",
         "owner": None, "next": None, "stakeholders": [], "parent": None, "task_id": None})
    ghost["dev"][0]["entries"].append(
        {"id": "x-ghost", "stage": "ghost", "kind": "note", "at": "2026-12-12",
         "text": "Etapa fantasma", "owner": None, "next": None, "stakeholders": [],
         "parent": None, "task_id": None})
    txt, _st = await shot(tmp_path / "b", "196x62", "board", projects=projects)
    ls = lines(txt)
    label_w, chip_w, fw = cols(196)
    bars = set("┣━┫◂▸┅")
    s4 = next((i for i, x in enumerate(ls) if x[:label_w].rstrip().endswith("Lanzamiento")),
              None)
    assert s4 is not None, "no Lanzamiento stage row"
    assert not bars & set(ls[s4][label_w + 1:label_w + 1 + fw]), ls[s4]
    want_chip = ex("rows", "project", "196x62")[11].rstrip()[-chip_w:].strip()
    assert ls[s4].rstrip().endswith(want_chip)
    for title in ("Manual de usuario", "Capacitación a Acme", "Go-live"):
        assert any(title in r for r in gantt_rows(ls)), title
    m2 = next((i for i, x in enumerate(ls) if x[:label_w].rstrip().endswith("Publicación")),
              None)
    assert m2 is not None, "no Publicación stage row"
    assert not bars & set(ls[m2][label_w + 1:label_w + 1 + fw]), ls[m2]
    assert ls[m2][label_w + 1 + fw:].strip() == ""
    base = ex("logs", "board", "196x62", "rows")[0]
    r = rule_at(ls, "LOG")
    assert r is not None
    i = next((k for k in range(r, len(ls))
              if ls[k][:label_w].strip() == base[:label_w].strip()), None)
    assert i is not None, "no Portal Acme LOG row"
    assert ls[i][:label_w + 1 + fw] == base[:label_w + 1 + fw]
    # LLR-5729.4 as amended (R-E4-3 F1): incG2's reader drops the `nope` entry, so the
    # project's count chip is the fixture's own — the whole row equals the example
    assert ls[i].rstrip() == base.rstrip()
    txt, _st = await shot(tmp_path / "p", "196x62", "project", projects=ghost)
    assert section(lines(txt), "LOG") == [x.rstrip() for x in ex("logs", "project", "196x62",
                                                                 "rows")]


@pytest.mark.parametrize("field,value", [
    ("start", "0001-01-01"), ("start", "9999-12-31"), ("end", "0001-01-01"),
    ("end", "9999-12-31"), ("closed", "0001-01-01"), ("closed", "9999-12-31"),
    ("at", "0001-01-01"), ("at", "9999-12-31")])
async def test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises(
        tmp_path, field, value):
    """TC-6414 (LLR-5729.4 as amended by R-E5-5): `0001-01-01` and `9999-12-31` — the
    first and last days Python can hold — in a stage's start, end or closed day, or in an
    entry's `at`, never raise: `3` draws the stage gantt (its head and the stage's row) on
    the one-project and the whole-board scope, and the app keeps running. Why: the axis
    took a day's margin past the extreme date and raised `OverflowError` out of
    `refresh_view`, so one hostile, synced or lens-read board killed the app on `3`
    (E5-G3-1). NC: take the axis margins without clamping → `OverflowError`: RED."""
    projects = fixture_projects()
    portal = projects["dev"][0]
    if field == "at":
        portal["entries"].append(
            {"id": "x-edge", "stage": "s3", "kind": "note", "at": value, "text": "Borde",
             "owner": None, "next": None, "stakeholders": [], "parent": None,
             "task_id": None})
    else:
        def edge(st):
            if st[0] != "s3":
                return st
            rec = {"id": "s3", "name": st[1], "start": "2026-12-07", "end": "2026-12-23",
                   "state": "done" if field == "closed" else st[4], "closed": "2026-12-23"
                   if field == "closed" else None}
            rec[field] = value
            return rec
        portal["stages"] = [edge(st) for st in portal["stages"]]
    for name in ("project", "board"):
        txt, _st = await shot(tmp_path / name, "118x30", name, projects=projects)
        ls = lines(txt)
        assert "◆ GANTT · STAGES" in ls[0], (name, ls[0])
        label_w, _chip_w, _fw = cols(118)
        assert any(x[:label_w].rstrip().endswith("Integración") for x in ls), (name, ls)


# =========================================================================== #
# LLR-5729.5 .. .8 — the stage move
# =========================================================================== #
async def test_TC_6420_LLR_5729_5_stage_moves_and_refusals(tmp_path):
    """TC-6420 (LLR-5729.5): Portal Acme's stages run in `stage_move.order`; `<` moves
    t-pagos to `back_from_s3.to` with `back_from_s3.message` on the status line, one undo
    entry `undo_entry.back_from_s3`, the `Task.stage` field set and saved; `>` moves it to
    `forward_from_s3.to`; from no stage `>` goes to the first stage and `<` refuses; the ends
    refuse; in `# acme` another board's row refuses and writes nothing."""
    sm = ex("stage_move")
    built = build(tmp_path / "back")
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert [k[2] for _i, k in rows_map(app) if k[0] == "stage"] == sm["order"]
        assert await walk_to(pilot, ("task", sm["back_from_s3"]["task"]))
        n0 = len(app._undo_stack)
        await press(pilot, "less_than_sign")
        t = _task(app, "t-pagos")
        assert t.stage == sm["back_from_s3"]["to"] and "stage" not in t.extra
        models = importlib.import_module("taskboard.models")
        proj = app.board.project_by_id(sm["project"])
        assert models.task_stage(proj, t) == sm["back_from_s3"]["to"]
        assert sm["back_from_s3"]["message"] in status_plain(app)
        assert len(app._undo_stack) == n0 + 1
        assert app._undo_stack[-1] == sm["undo_entry"]["back_from_s3"]
    assert _record(built["paths"]["dev"], "t-pagos")["stage"] == sm["back_from_s3"]["to"]
    reloaded = models.Board.load(built["paths"]["dev"])
    assert models.task_stage(reloaded.project_by_id(sm["project"]),
                             reloaded.task_by_id("t-pagos")) == sm["back_from_s3"]["to"]
    app = make_app(build(tmp_path / "fwd"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        await press(pilot, "greater_than_sign")
        assert _task(app, "t-pagos").stage == sm["forward_from_s3"]["to"]
        assert sm["forward_from_s3"]["message"] in status_plain(app)
        for end, key in (("first", "less_than_sign"), ("last", "greater_than_sign")):
            e = sm["ends"][end]
            assert await walk_to(pilot, ("task", e["task"])) or \
                await _walk_from_top(pilot, ("task", e["task"]))
            await press(pilot, key)
            assert _task(app, e["task"]).stage == e["from"]
            assert _said(app, e["message"]), end
    fn = sm["from_none"]
    app = make_app(build(tmp_path / "none", _unstage(fixture_projects(), fn["task"])))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", fn["task"]))
        await press(pilot, "less_than_sign")
        assert _task(app, fn["task"]).stage is None
        assert _said(app, fn["back"]["message"])
        await press(pilot, "greater_than_sign")
        assert _task(app, fn["task"]).stage == fn["forward"]["to"]
        assert fn["forward"]["message"] in status_plain(app)
    fo = sm["foreign"]
    built = build(tmp_path / "lens")
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        before = {k: p.read_bytes() for k, p in built["paths"].items()}
        assert await walk_to(pilot, ("task", "ops:" + fo["task"]))
        await press(pilot, "less_than_sign")
        assert _said(app, fo["message"])
        app.clear_notifications()
        await press(pilot, "greater_than_sign")
        assert _said(app, fo["message"])
        assert {k: p.read_bytes() for k, p in built["paths"].items()} == before


async def _walk_from_top(pilot, key) -> bool:
    for _ in range(60):
        await press(pilot, "up")
    return await walk_to(pilot, key)


async def test_TC_6489_LLR_5729_6_save_failure_rolls_the_move_back(tmp_path, monkeypatch):
    """TC-6489 (LLR-5729.6): when `save_atomic` raises `PermissionError(13, "Permission
    denied")`, `<` on t-pagos leaves `Task.stage` as it was, the undo stack unchanged, no
    outcome on the status line, and one `warning` toast `stage_move.save_failure.message`
    (markup off)."""
    sm = ex("stage_move")
    app = make_app(build(tmp_path / "f"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        models = importlib.import_module("taskboard.models")

        def boom(self, *a, **k):
            raise PermissionError(13, "Permission denied")
        monkeypatch.setattr(models.Board, "save_atomic", boom)
        monkeypatch.setattr(models.Board, "save", boom)
        n0 = len(app._undo_stack)
        app.clear_notifications()
        await press(pilot, "less_than_sign")
        assert _task(app, "t-pagos").stage == sm["back_from_s3"]["from"]
        assert len(app._undo_stack) == n0
        assert sm["back_from_s3"]["message"] not in status_plain(app)
        assert (sm["save_failure"]["message"], "warning", False) in toasts(app)


async def test_TC_6490_LLR_5729_7_refused_off_the_stage_mode(tmp_path):
    """TC-6490 (LLR-5729.7): on a board with no stages, with a task selected, `<` and `>`
    each warn `stage_move.no_stages.message` (markup off) and write nothing; with no task
    selected both keys are silent."""
    msg = ex("stage_move", "no_stages", "message")
    built = build(tmp_path / "ns", no_stage_projects())
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await to_gantt(pilot)
        assert app.selected_task_id is not None
        before = built["paths"]["dev"].read_bytes()
        n0 = len(app._undo_stack)
        for key in ("less_than_sign", "greater_than_sign"):
            app.clear_notifications()
            await press(pilot, key)
            assert (msg, "warning", False) in toasts(app), key
        assert built["paths"]["dev"].read_bytes() == before
        assert len(app._undo_stack) == n0
    empty = no_stage_projects()
    for plist in empty.values():
        for p in plist:
            p["tasks"] = []
    app = make_app(build(tmp_path / "empty", empty))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await to_gantt(pilot)
        assert app.selected_task_id is None
        app.clear_notifications()
        await press(pilot, "less_than_sign", "greater_than_sign")
        assert not [t for t in toasts(app) if t[0] == msg]
        assert getattr(app, "stage_sel", "<absent>") is None


async def test_TC_6491_LLR_5729_8_undo_restores_the_previous_stage(tmp_path):
    """TC-6491 (LLR-5729.8): `<` then `u` puts t-pagos back in
    `undo_entry.back_from_s3.fields.stage`; a task in no stage `>` then `u` is in no stage
    again (`undo_entry.from_none`) and its saved record has no `stage` key; the undo stack
    is back to its length."""
    ue = ex("stage_move", "undo_entry")
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        n0 = len(app._undo_stack)
        await press(pilot, "less_than_sign")
        assert len(app._undo_stack) == n0 + 1
        await press(pilot, "u")
        assert _task(app, "t-pagos").stage == ue["back_from_s3"]["fields"]["stage"]
        assert len(app._undo_stack) == n0
    tid = ue["from_none"]["task_id"]
    built = build(tmp_path / "b", _unstage(fixture_projects(), tid))
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", tid))
        n0 = len(app._undo_stack)
        await press(pilot, "greater_than_sign")
        assert _task(app, tid).stage is not None
        await press(pilot, "u")
        assert _task(app, tid).stage == ue["from_none"]["fields"]["stage"]
        assert len(app._undo_stack) == n0
    assert "stage" not in _record(built["paths"]["dev"], tid)


# =========================================================================== #
# LLR-5729.10 — a selection made outside the row walk (TC-6494, R-E5-6, E5-G3-2)
# =========================================================================== #
_NOT_DRAWN = "is not drawn in this view"


def _not_drawn(app) -> list:
    return [m for m, _s, _k in toasts(app) if m.endswith(_NOT_DRAWN)]


def _drawn_tasks(app) -> set:
    return {k[1] for k in app._stage_rows.values() if k[0] == "task"}


def _landed(app, tid: str) -> None:
    """The task's row is the one selection, mirrored, and nothing said it is not drawn."""
    assert app.view_mode == "gantt" and app._stage_scope() is not None
    assert app.stage_sel == ("task", tid), app.stage_sel
    assert app.selected_task_id == tid
    assert ("task", tid) in app._stage_rows.values()
    assert _not_drawn(app) == [], toasts(app)


async def test_TC_6494_LLR_5729_10_lens_enter_selects_the_task_on_its_board(tmp_path):
    """TC-6494 (LLR-5729.10, R-E5-6): in `# acme`, `↵` on another board's row
    (`ops:t-mesa`) opens Operación in the stage gantt with `t-mesa`'s row selected and no
    "is not drawn" notice. Why: `refresh_view` mirrored the empty `stage_sel` over the
    jump's selection and then reported a false «is not drawn», a dead end the `<`/`>`
    refusal itself points to (E5-G3-2). NC: `jump_to` sets only `selected_task_id` →
    `stage_sel` None and the notice: RED."""
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        assert await walk_to(pilot, ("task", "ops:t-mesa"))
        app.clear_notifications()
        await press(pilot, "enter")
        assert app.board_id == "ops"
        _landed(app, "t-mesa")


async def test_TC_6494_LLR_5729_10_agenda_and_list_enter_select_a_drawn_task(tmp_path):
    """TC-6494 (LLR-5729.10, R-E5-6): with a stage row selected (no task), `A` → `↵` and
    `N` → `↵` on a Desarrollo task the stage gantt draws come back to the gantt with that
    task's row selected and no "is not drawn" notice. NC: the jump's selection overwritten
    by the stage row's empty mirror → RED."""
    projects = fixture_projects()
    portal = projects["dev"][0]
    # the agenda lists open work due on or before Sunday: t-sso is made due this Friday
    next(t for t in portal["tasks"] if t["id"] == "t-sso")["e"] = "12-18"
    app = make_app(build(tmp_path / "a", projects))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "board")
        drawn = _drawn_tasks(app)
        assert drawn
        for key in ("A", "N"):
            for _ in range(40):                 # back up to the first stage row
                if app.stage_sel == ("stage", "p-portal", "s1"):
                    break
                await press(pilot, "up")
            assert await walk_to(pilot, ("stage", "p-portal", "s1"))
            assert app.selected_task_id is None
            app.clear_notifications()
            await press(pilot, key)
            scr = app.screen
            mod = importlib.import_module(type(scr).__module__)
            if key == "A":
                pick = next(x for x in scr.items
                            if scr.ids[x.lane] == "dev" and x.task.id in drawn)
                buckets = [b[0] for b in mod.agenda_buckets(scr.today)]
                scr.day = buckets.index(pick.bucket)
                scr.row = scr._chosen().index(pick)
            else:
                rows = scr._ordered()
                pick = next(r for r in rows if scr.ids[r.lane] == "dev" and r.task.id in drawn)
                scr.sel = rows.index(pick)
            await press(pilot, "enter")
            assert app.board_id == "dev", key
            _landed(app, pick.task.id)


async def test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task(tmp_path):
    """TC-6494 (LLR-5729.10, R-E5-6): `<` on t-pagos, a walk up to a stage row, then `u`
    puts t-pagos back in its stage AND selects its row; `jump_to` (the details links) from
    a stage row selects a drawn task with no notice; a task the stage gantt does not draw
    (t-pagos at 80×24, fold 3) is still reported and healed to its stage row. NC: undo or
    `jump_to` leave `stage_sel` on the stage row → the restored task is not selected, or
    the notice is suppressed for every task → the 80×24 control: RED."""
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert await walk_to(pilot, ("task", "t-pagos"))
        await press(pilot, "less_than_sign")
        for _ in range(12):
            if app.stage_sel[0] == "stage":
                break
            await press(pilot, "up")
        assert app.stage_sel[0] == "stage" and app.selected_task_id is None
        app.clear_notifications()
        await press(pilot, "u")
        assert _task(app, "t-pagos").stage == "s3"
        _landed(app, "t-pagos")
        assert await walk_to(pilot, ("stage", "p-portal", "s4"))
        app.clear_notifications()
        app.jump_to("t-sso")
        await settle(pilot)
        _landed(app, "t-sso")
    app = make_app(build(tmp_path / "b"))
    async with app.run_test(size=SIZES["80x24"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        assert ("task", "t-pagos") not in app._stage_rows.values()
        app.clear_notifications()
        app.jump_to("t-pagos")
        await settle(pilot)
        assert len(_not_drawn(app)) == 1, toasts(app)
        assert app.stage_sel == ("stage", "p-portal", "s3")


# =========================================================================== #
# AT-5729
# =========================================================================== #
async def test_AT_5729_HLR_5729_selection_keys_and_markup_safety(tmp_path):
    """AT-5729 (HLR-5729): Portal Acme focused at 196×62: `↓` walks stages and tasks then
    the open roadblocks (never the project row) and clamps; `<` moves t-pagos to Diseño
    with its outcome and `u` restores it; a bracketed name paints literally."""
    sm = ex("stage_move")
    app = make_app(build(tmp_path / "a"))
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "project")
        keys = [as_key(k) for _i, k in ex("stage_rows", "project", "196x62")]
        seen = []
        for _ in range(len(keys) + 1):
            await press(pilot, "down")
            seen.append(getattr(app, "stage_sel", "<absent>"))
        assert seen == keys + [keys[-1]]
        await press(pilot, *(["up"] * len(keys)))
        assert await walk_to(pilot, ("task", "t-pagos"))
        await press(pilot, "less_than_sign")
        assert _task(app, "t-pagos").stage == sm["back_from_s3"]["to"]
        assert sm["back_from_s3"]["message"] in status_plain(app)
        await press(pilot, "u")
        assert _task(app, "t-pagos").stage == sm["back_from_s3"]["from"]
    projects = fixture_projects()
    projects["dev"][0]["name"] = H
    txt, _st = await shot(tmp_path / "h", "196x62", "project", projects=projects)
    assert _literal_ok(lines(txt)[0])


# =========================================================================== #
# Amended canon (§8 of incG3/01-requirements.md): HLR-5624.5 / LLR-5624.5
# (added at the E4 mutant pass; an amendment that only extends: no RED-on-base run)
# =========================================================================== #
async def test_HLR_5624_5_LLR_5624_5_lens_refusals_on_every_stage_gantt_row(tmp_path):
    """HLR-5624.5 / LLR-5624.5 as amended by incG3: in `# acme` the stage gantt refuses the
    board-wide `a` on a stage row, a task row and an open roadblock row alike — one warning
    under the lens's title, no strip, no screen, no write; a selected stage or roadblock
    row has no task edit action (`b` changes no task); on a task row the row-edit key
    follows the row's origin (another board's row refuses with `stage_move.foreign`). Why:
    stage and roadblock rows are new selectable rows of a lens; batch 5's refusal rule must
    still hold on them, or a key would edit a board the owner is not on."""
    fo = ex("stage_move", "foreign")
    built = build(tmp_path / "lens")
    app = make_app(built)
    async with app.run_test(size=SIZES["196x62"], notifications=True) as pilot:
        await open_scope(pilot, "lens_acme")
        before = {k: p.read_bytes() for k, p in built["paths"].items()}
        keys = [k for _i, k in rows_map(app)]
        picks = [next(k for k in keys if k[0] == kind) for kind in ("stage", "task", "entry")]
        title = app._lens_title()
        assert title.endswith("acme")
        for key in picks:
            assert await walk_to(pilot, key) or await _walk_from_top(pilot, key)
            app.clear_notifications()
            await press(pilot, "a")
            assert [(n.title, n.severity) for n in app._notifications] == \
                [(title, "warning")], key
            assert getattr(app, "_when_strip", None) is None and len(app.screen_stack) == 1
        blocked = {t.id: t.blocked for t in app.board.tasks}
        for key in (picks[0], picks[2]):
            assert await walk_to(pilot, key) or await _walk_from_top(pilot, key)
            assert app.selected_task_id is None
            await press(pilot, "b")
            assert {t.id: t.blocked for t in app.board.tasks} == blocked, key
        foreign = ("task", "ops:" + fo["task"])
        assert await walk_to(pilot, foreign) or await _walk_from_top(pilot, foreign)
        app.clear_notifications()
        await press(pilot, "b")
        assert _said(app, fo["message"])
        assert {t.id: t.blocked for t in app.board.tasks} == blocked
        assert {k: p.read_bytes() for k, p in built["paths"].items()} == before
