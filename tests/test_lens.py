"""incT3 — the lens across boards: layer-0 tests.

US-5603 · HLR-5621..5629 · LLR-5621.3/.7, LLR-5622.1-.6, LLR-5623.1/.2,
LLR-5625.1/.3, LLR-5627.1/.3, LLR-5629.1-.4 · TC-5983, TC-5987, TC-5988,
TC-5989, TC-5990, TC-5992, TC-5993, TC-5998, TC-6003, TC-6005, TC-6012,
TC-6013, TC-6014, TC-6015, TC-6017, TC-6024 · AT-5621..AT-5625, AT-5629.

Every expected value is read from `.dev-flow/2026-12-17-batch-01/incT3/examples/
examples.json`; nothing is retyped or hand-counted.  The new module and its
symbols are reached lazily inside the test bodies, so the suite collects on the
base tree and every node fails INDIVIDUALLY on an assertion (never a module-level
import error).
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

from lens_fixture import (COM_DEPS, COM_SPEC, DEV_EXTRA_TASKS, DEV_SPEC,
                          EXAMPLES, OPS_SPEC, PHASES, app_single, app_three,
                          board_ids, build_three, example_row_shape,
                          folder_snapshot, make_board, origin_dict, row_shape)


def _module(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name == name:
            raise AssertionError(f"{name} is missing") from None
        raise


def _need(module_name: str, symbol: str):
    mod = _module(module_name)
    obj = getattr(mod, symbol, None)
    assert obj is not None, f"{module_name}.{symbol} is missing"
    return obj


def _sources(open_id: str = "dev"):
    """Composition-ordered sources of the three-board fixture, loaded boards."""
    from taskboard.models import Board
    from taskboard.boards import Registry  # noqa: F401  (import stays on base)
    import tempfile
    root = Path(tempfile.mkdtemp(prefix="inct3-layer0-"))
    paths = {
        "dev": root / "dev.json", "com": root / "com.json",
        "ops": root / "ops.json",
    }
    make_board(paths["dev"], DEV_SPEC, extra_tasks=DEV_EXTRA_TASKS)
    make_board(paths["com"], COM_SPEC, deps=COM_DEPS)
    make_board(paths["ops"], OPS_SPEC)
    boards = {bid: Board.load(p) for bid, p in paths.items()}
    meta = {"dev": ("Desarrollo", "sky"), "com": ("Comercial", "lime"),
            "ops": ("Operación", "violet")}
    order = [open_id] + [b for b in ("dev", "com", "ops") if b != open_id]
    sources = [(bid, meta[bid][0], meta[bid][1], boards[bid], "")
               for bid in order]
    return sources, boards, paths


def _task(board, tid):
    return next((t for t in board.tasks if t.id == tid), None)


def _project(board, pid):
    return next((p for p in board.projects if p.id == pid), None)


# =========================================================================== #
# HLR-5621 / LLR-5621.3 — TagRow and tag_rows (TC-5983)
# =========================================================================== #
def test_TC_5983_tag_row_shapes_for_dev_ops_archived_no_tags_and_hostile():
    """TC-5983 (HLR-5621, LLR-5621.3, LLR-5629.1-.3): every row equals the full
    `TagRow(tag, boards: tuple[(name, colour)], projects, open)` shape of the
    committed examples."""
    tag_rows = _need("taskboard.lens", "tag_rows")
    ex = EXAMPLES["picker"]

    for open_id, rows_key in (("dev", "rows_open_dev"), ("ops", "rows_open_ops")):
        sources, _boards, _paths = _sources(open_id)
        rows = tag_rows(sources)
        assert [row_shape(r) for r in rows] == [
            example_row_shape(r) for r in ex[rows_key]
        ], open_id

    # archived tagged project is in no row
    sources, boards, _paths = _sources("dev")
    from taskboard.models import Board, Project, Task
    arch = Board([Project("Live", color="lime", tags=["acme"], id="p1"),
                  Project("Old", color="green", tags=["acme"], id="p2")],
                 [Task("One", project_id="p1", phase="Doing", id="t1")],
                 Path("/nonexistent/arch.json"), phases=PHASES)
    arch.projects[1].archived = True
    rows = tag_rows([("arch", "Archivo", "violet", arch, "")])
    assert [row_shape(r) for r in rows] == [
        example_row_shape(r) for r in EXAMPLES["tag_rows_archived"]
    ]

    # no tags anywhere: only `* every board`
    no_tag_path = Path("/nonexistent-notags.json")
    from taskboard.models import Board as B2, Project as P2, Task as T2
    plain = B2([P2("Plain", color="lime", id="p1")],
               [T2("One", project_id="p1", phase="Doing", id="t1")],
               no_tag_path, phases=PHASES)
    rows = tag_rows([("nt", "No tags", "lime", plain, "")])
    assert [row_shape(r) for r in rows] == [
        example_row_shape(r) for r in ex["no_tag_rows"]
    ]

    # hostile stored tags: stored 7 / "acme" / null / {} read as no tags
    from taskboard import models
    for hostile in EXAMPLES["hostile_tags"]:
        b = B2([P2("P", color="lime", id="p1")],
               [T2("T", project_id="p1", phase="Doing", id="t1")],
               Path("/nonexistent-hostile.json"), phases=PHASES)
        b.projects[0].tags = hostile["stored"]
        assert models.project_tags(b.projects[0]) == tuple(hostile["tags"])
        rows = tag_rows([("h", "H", "lime", b, "")])
        assert len(rows) == hostile["row_count"], hostile
        assert row_shape(rows[0]) == (None, (("H", "lime"),), 1, 1)


def test_TC_6014_hostile_stored_tags_read_as_no_tags_and_never_raise(tmp_path):
    """TC-6014 (LLR-5629.3): stored tags `7`, `"acme"`, `null`, `{}` all read
    through `models.project_tags` as `()`; only the `* every board` row remains
    and still counts the project (1 project · 1 open), with no crash."""
    from taskboard import models
    from taskboard.models import Board, Project, Task
    tag_rows = _need("taskboard.lens", "tag_rows")
    for hostile in EXAMPLES["hostile_tags"]:
        board = Board([Project("P", color="lime", id="p1")],
                      [Task("T", project_id="p1", phase="Doing", id="t1")],
                      tmp_path / "hostile.json", phases=PHASES)
        board.projects[0].tags = hostile["stored"]
        assert models.project_tags(board.projects[0]) == tuple(hostile["tags"])
        rows = tag_rows([("h", "H", "lime", board, "")])
        assert len(rows) == hostile["row_count"]
        assert row_shape(rows[0]) == (None, (("H", "lime"),), 1, 1)


# =========================================================================== #
# HLR-5622 / LLR-5622.1-.4, LLR-5622.6 — compose (TC-5987..5990, TC-6024)
# =========================================================================== #
def test_TC_5987_compose_puts_the_open_board_first_and_keeps_orders():
    """TC-5987 (LLR-5622.1): composition order per board, each board's project
    and task order inside; open Operación is not registry order."""
    compose = _need("taskboard.lens", "compose")
    lenses = EXAMPLES["lenses"]

    sources, _boards, _paths = _sources("dev")
    lens = compose(sources, "dev", "acme")
    assert [p.id for p in lens.projects] == lenses["acme"]["project_ids"]
    assert [t.id for t in lens.tasks] == lenses["acme"]["task_ids"]
    every = compose(sources, "dev", None)
    assert [p.id for p in every.projects] == lenses["every"]["project_ids"]
    assert [t.id for t in every.tasks] == lenses["every"]["task_ids"]

    sources_ops, _boards_ops, _paths_ops = _sources("ops")
    lens_ops = compose(sources_ops, "ops", "acme")
    assert [p.id for p in lens_ops.projects] == lenses["acme_open_ops"]["project_ids"]
    assert [t.id for t in lens_ops.tasks] == lenses["acme_open_ops"]["task_ids"]


def test_TC_5988_open_objects_are_real_foreign_objects_are_copies():
    """TC-5988 (LLR-5622.2): DEV's project/task are the same objects; COM's are
    copies, never COM's own objects."""
    compose = _need("taskboard.lens", "compose")
    sources, boards, _paths = _sources("dev")
    dev, com = boards["dev"], boards["com"]
    lens = compose(sources, "dev", "acme")
    assert _project(lens, "p-portal") is _project(dev, "p-portal")
    assert _task(lens, "t-sso") is _task(dev, "t-sso")
    assert _project(lens, "com:c-acme") is not _project(com, "c-acme")
    assert _task(lens, "com:t-renov") is not _task(com, "t-renov")
    # and the originals were not mutated into the lens
    assert _task(com, "t-renov").id == "t-renov"


def test_TC_5989_prefixed_ids_project_id_and_dependency_remap():
    """TC-5989 (LLR-5622.3): copied ids `<entry id>:<id>`, project_id and
    depends_on remapped; open board ids unprefixed."""
    compose = _need("taskboard.lens", "compose")
    ex = EXAMPLES["lenses"]["acme"]
    sources, boards, _paths = _sources("dev")
    lens = compose(sources, "dev", "acme")
    assert [p.id for p in lens.projects] == ex["project_ids"]
    assert [t.id for t in lens.tasks] == ex["task_ids"]
    anexo = _task(lens, EXAMPLES["remapped_dep"]["task"])
    assert anexo is not None
    assert anexo.depends_on == EXAMPLES["remapped_dep"]["depends_on"]
    assert anexo.project_id == "com:c-acme"
    # open board ids have no prefix; the open board's lens project keeps its id
    dev_ids = ([p.id for p in boards["dev"].projects],
               [t.id for t in boards["dev"].tasks])
    lens_ids = ([p.id for p in lens.projects], [t.id for t in lens.tasks])
    for pid in dev_ids[0] + dev_ids[1]:
        assert not pid.startswith("dev:")
    assert "p-portal" in lens_ids[0]
    assert not any(i.startswith("dev:") for i in lens_ids[0] + lens_ids[1])
    for tid in ("t-sso", "t-carga", "t-metricas", "t-pdf", "t-mockups"):
        assert tid in lens_ids[1]
        assert f"dev:{tid}" not in lens_ids[1]


def test_TC_5990_tasks_follow_projects_and_archived_state():
    """TC-5990 (LLR-5622.4): every task whose project is in the lens, no task
    without a project, archived state kept, lanzamiento disjoint from acme."""
    compose = _need("taskboard.lens", "compose")
    lenses = EXAMPLES["lenses"]
    sources, _boards, _paths = _sources("dev")

    every = compose(sources, "dev", None)
    ids = [t.id for t in every.tasks]
    assert len(ids) == lenses["every"]["task_count"]
    assert ids == lenses["every"]["task_ids"]
    assert "t-inbox" not in ids

    acme = compose(sources, "dev", "acme")
    acme_ids = [t.id for t in acme.tasks]
    assert acme_ids == lenses["acme"]["task_ids"]
    assert "t-mockups" in acme_ids
    lanz = compose(sources, "dev", "lanzamiento")
    lanz_ids = [t.id for t in lanz.tasks]
    assert lanz_ids == lenses["lanzamiento"]["task_ids"]
    assert set(acme_ids).isdisjoint(lanz_ids)

    # archived task state is preserved on copies
    from taskboard.models import Board, Project, Task
    b = Board([Project("P", color="lime", tags=["acme"], id="p1")],
              [Task("Open", project_id="p1", phase="Doing", id="t1"),
               Task("Old", project_id="p1", phase="Doing", id="t2",
                    archived=True)],
              Path("/nonexistent-arch-task.json"), phases=PHASES)
    lens = compose([("b", "B", "lime", b, "")], "b", "acme")
    assert _task(lens, "t2").archived is True
    assert _task(lens, "t1").archived is False


def test_TC_5992_merged_phases_and_last_phase_mapping():
    """TC-5992 (LLR-5623.1): each other board's last phase maps to the open
    board's last; unknown names insert before it in composition order."""
    compose = _need("taskboard.lens", "compose")
    pm = EXAMPLES["phase_merge"]
    from taskboard.models import Board, Project, Task
    open_b = Board([Project("Open", color="sky", tags=["acme"], id="p1")],
                   [Task("Open task", project_id="p1", phase="Done", id="t-open")],
                   Path("/nonexistent/open.json"), phases=pm["open"])
    ship_b = Board([Project("Shipped thing", color="lime", tags=["acme"], id="p2")],
                   [Task("Shipped task", project_id="p2", phase="Shipped",
                         id="t-shipped"),
                    Task("Doing task", project_id="p2", phase="Doing",
                         id="t-doing")],
                   Path("/nonexistent/ship.json"), phases=pm["others"][0])
    idea_b = Board([Project("Idea thing", color="violet", tags=["acme"], id="p3")],
                   [Task("Idea task", project_id="p3", phase="Idea", id="t-idea")],
                   Path("/nonexistent/idea.json"), phases=pm["others"][1])
    lens = compose([("open", "Open board", "sky", open_b, ""),
                    ("ship", "Shipped board", "lime", ship_b, ""),
                    ("idea", "Idea board", "violet", idea_b, "")],
                   "open", "acme")
    assert [str(p) for p in lens.phases] == pm["merged"]
    shipped = _task(lens, pm["task_phases"]["shipped"]["task"])
    doing = _task(lens, pm["task_phases"]["doing"]["task"])
    assert shipped is not None and shipped.phase == pm["task_phases"]["shipped"]["phase"]
    assert doing is not None and doing.phase == pm["task_phases"]["doing"]["phase"]

    # equal phase lists stay the fixture's phases
    sources, _boards, _paths = _sources("dev")
    acme = compose(sources, "dev", "acme")
    assert [str(p) for p in acme.phases] == EXAMPLES["lenses"]["acme"]["phases"]


def test_TC_6024_unlisted_open_board_is_prepended_and_unprefixed(tmp_path):
    """TC-6024 (LLR-5622.6): an `--open` unlisted board has entry id None, its
    real objects/unprefixed ids, colour pink, board_id None in origin; the
    listed foreign board keeps its registry id."""
    lens_mod = _module("taskboard.lens")
    compose = _need("taskboard.lens", "compose")
    origin = _need("taskboard.lens", "origin")
    sources_fn = _need("taskboard.lens", "sources")
    from lens_fixture import app_unlisted
    ex = EXAMPLES["unlisted"]

    app, built = app_unlisted(tmp_path / "unlisted")
    sources = sources_fn(app)
    assert sources[0][0] is None
    assert sources[0][1] == "unlisted" and sources[0][2] == "pink"
    assert sources[0][3] is app.board
    assert sources[0][4] == ""
    assert sources[1][0] == "listed"

    lens = compose(sources, None, "acme")
    assert [p.id for p in lens.projects] == ex["project_ids"]
    assert [t.id for t in lens.tasks] == ex["task_ids"]
    assert lens.label == (ex["label"], ex["label_colour"])
    assert _project(lens, "p-u") is _project(app.board, "p-u")
    assert origin(lens, _project(lens, "p-u")) is not None
    assert origin_dict(origin(lens, _project(lens, "p-u"))) == ex["origins"]["open"]
    assert origin_dict(origin(lens, _project(lens, "listed:p-l"))) == ex["origins"]["foreign"]


# =========================================================================== #
# HLR-5623 / LLR-5623.2 — the lens label function (TC-5993)
# =========================================================================== #
def test_TC_5993_lens_label_text_colour_and_singulars():
    """TC-5993 (LLR-5623.2): the label tuple for acme, every board, solo and
    archived; colour is `"lens"`, never a board colour."""
    lens_label = _need("taskboard.lens", "lens_label")
    lenses = EXAMPLES["lenses"]
    cases = [
        ("acme", lenses["acme"]["board_count"], lenses["acme"]["project_count"],
         lenses["acme"]),
        (None, lenses["every"]["board_count"], lenses["every"]["project_count"],
         lenses["every"]),
        ("acme", lenses["solo"]["board_count"], lenses["solo"]["project_count"],
         lenses["solo"]),
        ("acme", lenses["archived"]["board_count"], lenses["archived"]["project_count"],
         lenses["archived"]),
    ]
    for tag, b_count, p_count, expected in cases:
        got = lens_label(tag, b_count, p_count)
        assert tuple(got) == (expected["label"], expected["label_colour"])
        assert got[1] == "lens"
        assert got[1] not in {"sky", "lime", "violet"}


# =========================================================================== #
# HLR-5625 / LLR-5625.1 — origin (TC-5998)
# =========================================================================== #
def test_TC_5998_origin_for_open_foreign_and_outside():
    """TC-5998 (LLR-5625.1): Origin fields for an own project/task and a
    foreign project/task; None outside a lens or for an item not in it."""
    compose = _need("taskboard.lens", "compose")
    origin = _need("taskboard.lens", "origin")
    ex = EXAMPLES["origins"]
    sources, boards, _paths = _sources("dev")
    lens = compose(sources, "dev", "acme")

    assert origin_dict(origin(lens, _project(lens, "p-portal"))) == ex["open_project"]
    assert origin_dict(origin(lens, _project(lens, "com:c-acme"))) == ex["foreign_project"]
    assert origin_dict(origin(lens, _task(lens, "ops:t-mesa"))) == ex["foreign_task"]
    assert origin_dict(origin(lens, _task(lens, "t-sso"))) == ex["open_task"]
    assert origin(None, _project(boards["dev"], "p-portal")) is ex["outside"]
    assert origin(boards["dev"], _project(boards["dev"], "p-portal")) is ex["outside"]
    from taskboard.models import Project
    assert origin(lens, Project("Not in lens", id="nope")) is ex["outside"]


# =========================================================================== #
# HLR-5625 / LLR-5625.2/.3 — LensBoard delegation and serialization (TC-6017)
# =========================================================================== #
def test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic(tmp_path):
    """TC-6017 (LLR-5625.2/.3, R-E1-8): path is DEV's path; `_serialized` is
    DEV's own; `save` and `save_atomic` write DEV only with no `<entry id>:`
    id and no foreign project or task."""
    compose = _need("taskboard.lens", "compose")
    sources, boards, paths = _sources("dev")
    dev = boards["dev"]
    lens = compose(sources, "dev", "acme")
    com_before = paths["com"].read_bytes()
    ops_before = paths["ops"].read_bytes()
    com_folder = sorted(p.name for p in paths["com"].parent.iterdir())
    ops_folder = sorted(p.name for p in paths["ops"].parent.iterdir())

    assert Path(lens.path) == Path(dev.path)
    assert lens._serialized() == dev._serialized()
    text = lens._serialized()
    assert "com:" not in text and "ops:" not in text
    assert "Contrato Acme" not in text and "Soporte Acme" not in text

    _task(lens, "t-sso").phase = "Review"
    lens.save()
    data = json.loads(paths["dev"].read_text(encoding="utf-8"))
    saved_ids = ([p["id"] for p in data["projects"]]
                 + [t["id"] for t in data["tasks"]])
    assert not any(":" in str(i) for i in saved_ids)
    names = {p["name"] for p in data["projects"]}
    assert "Contrato Acme" not in names and "Soporte Acme" not in names
    titles = {t["title"] for t in data["tasks"]}
    assert "Renovación anual" not in titles and "Mesa de ayuda Acme" not in titles
    assert next(t for t in data["tasks"] if t["id"] == "t-sso")["phase"] == "Review"

    _task(lens, "t-sso").phase = "Next"
    lens.save_atomic()
    data2 = json.loads(paths["dev"].read_text(encoding="utf-8"))
    saved_ids2 = ([p["id"] for p in data2["projects"]]
                  + [t["id"] for t in data2["tasks"]])
    assert not any(":" in str(i) for i in saved_ids2)
    assert next(t for t in data2["tasks"] if t["id"] == "t-sso")["phase"] == "Next"
    assert paths["com"].read_bytes() == com_before
    assert paths["ops"].read_bytes() == ops_before
    # re-baselined (integrator ruling R-E4-B9-I3, batch 2026-12-18-batch-02 incR1; LLR-5911.1,
    # LLR-5918.1): DEV's two writes append its phase records to the `history.jsonl` beside
    # DEV's file; the three fixture boards share one folder, so that folder gains exactly
    # that file, and it names DEV's task only — no other board's file changes
    log = paths["dev"].parent / "history.jsonl"
    assert paths["com"].parent == paths["dev"].parent == paths["ops"].parent
    assert {json.loads(ln)["task"] for ln in log.read_text(encoding="utf-8").splitlines()} \
        == {"t-sso"}
    assert sorted(p.name for p in paths["com"].parent.iterdir()) == \
        sorted(set(com_folder) | {log.name})
    assert sorted(p.name for p in paths["ops"].parent.iterdir()) == \
        sorted(set(ops_folder) | {log.name})


# =========================================================================== #
# HLR-5624 / LLR-5624.8 — the link writer refuses a foreign predecessor (TC-6027)
# =========================================================================== #
async def test_TC_6027_link_writer_refuses_foreign_predecessor_in_a_lens(tmp_path):
    """TC-6027 (LLR-5624.8): while a lens is on, `link_tasks` refuses a
    predecessor that is not a task of the open board (a foreign copy with a
    `<entry id>:` id) with `board_wide_refusal.messages["L"]` (title `# acme`,
    markup off), changes no `depends_on`, writes no file and leaves every
    board byte-identical."""
    from lens_fixture import app_three
    app, built = app_three(tmp_path / "writer")
    async with app.run_test(size=(118, 30), notifications=True) as pilot:
        await pilot.pause()
        if type(app.screen).__name__ == "BoardsHome":
            await pilot.press("escape")
            await pilot.pause()
        await pilot.press("4")
        await pilot.pause()
        app.enter_lens("acme")
        await pilot.pause()
        lens = app.board
        waiter = _task(lens, "t-sso")
        foreign = _task(lens, "com:t-renov")
        assert waiter is not None and foreign is not None
        files_before = {k: Path(p).read_bytes() for k, p in built["paths"].items()}
        before = len(app._notifications)
        assert app.link_tasks(waiter, foreign) is False
        await pilot.pause()
        notes = [(str(n.message), n.title, n.markup)
                 for n in list(app._notifications)[before:]]
        want = EXAMPLES["board_wide_refusal"]["messages"]["L"]
        assert any(msg == want
                   and ntitle == EXAMPLES["board_wide_refusal"]["title"]
                   and markup is False for msg, ntitle, markup in notes), notes
        assert waiter.depends_on == []
        assert {k: Path(p).read_bytes() for k, p in built["paths"].items()} == files_before
        dev_data = json.loads(built["paths"]["dev"].read_text(encoding="utf-8"))
        assert all("com:" not in str(t.get("depends_on", []))
                   for t in dev_data["tasks"])


# =========================================================================== #
# HLR-5627 / LLR-5627.1, LLR-5627.3 — the key seat and picker bindings
# (TC-6003, TC-6005)
# =========================================================================== #
def test_TC_6003_keymap_seats_palette_strings_and_bars():
    """TC-6003 (LLR-5627.1/.4): `#` is `number_sign` → `tag_lens` (Tags,
    primary, kanban group, kanban/gantt views, on the bar); `%` is
    `percent_sign` → `marks_manager` (Milestone classes, misc, global off the
    bar); number_sign binds no other action; palette strings match."""
    from taskboard import keymap
    pal = EXAMPLES["palette"]
    rows = {k.action: k for k in keymap.KEYMAP}
    tag = rows.get("tag_lens")
    assert tag is not None, "KEYMAP has no tag_lens seat"
    assert tag.keys == "number_sign" and tag.show == "#"
    assert tag.label == "Tags" and tag.primary is True
    assert tag.group == "kanban"
    assert tuple(tag.views or ()) == tuple(pal["tag_lens_views"])
    assert tag.bar is True

    marks = rows.get("marks_manager")
    assert marks is not None
    assert marks.keys == "percent_sign" and marks.show == "%"
    assert marks.label == "Milestone classes" and marks.group == "misc"
    assert marks.views is None and marks.bar is False

    seated = [k for k in keymap.KEYMAP if "number_sign" in k.keys.split(",")]
    assert [k.action for k in seated] == ["tag_lens"]

    for view in ("kanban", "gantt"):
        # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
        # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
        commands = [(k.show, k.label, k.action) for k in keymap.palette_rows(view)]
        assert any(f"{s} {l}" == pal["tag_lens"] and a == "tag_lens"
                   for s, l, a in commands), view
        assert any(f"{s} {l}" == pal["marks_manager"] and a == "marks_manager"
                   for s, l, a in commands), view
        entries, _dropped = keymap.fit_bar(194, view, "more")
        assert any(show == "#" for show, _label in entries), view
        assert any(show == "#" for show, _label in keymap.fit_bar(194, view, "primary")[0]), view

    for view in ("swimlanes", "agenda", "focus"):
        entries, _dropped = keymap.fit_bar(194, view, "more")
        assert not any(show == "#" for show, _label in entries), view


def test_TC_6005_tag_picker_binds_only_the_four_priority_keys_and_no_input():
    """TC-6005 (LLR-5627.3): TagPicker binds only escape / up,k / down,j /
    enter, all priority, no text field, no other key."""
    import inspect
    TagPicker = _need("taskboard.modals", "TagPicker")
    bound = {}
    for b in TagPicker.BINDINGS:
        key = b.key if hasattr(b, "key") else b[0]
        action = b.action if hasattr(b, "action") else b[1]
        priority = b.priority if hasattr(b, "priority") else False
        for part in key.split(","):
            bound[part.strip()] = (action, priority)
    assert set(bound) == {"escape", "up", "k", "down", "j", "enter"}
    assert all(prio is True for _action, prio in bound.values())
    src = inspect.getsource(TagPicker)
    assert "Input(" not in src, "TagPicker must hold no text field"
    assert "TextArea(" not in src


# =========================================================================== #
# HLR-5629 / LLR-5629.1-.4 — notices, safe reader, verbatim paths
# (TC-6012, TC-6013, TC-6015)
# =========================================================================== #
def test_TC_6012_missing_board_state_rows_notice_and_lens(tmp_path):
    """TC-6012 (LLR-5629.1): Operación missing → source state `missing`, the
    notice list is [missing], rows and lens skip it, no crash; Comercial
    unreadable + Operación missing gives `notice_list` in composition order."""
    from lens_fixture import app_three
    sources_fn = _need("taskboard.lens", "sources")
    tag_rows = _need("taskboard.lens", "tag_rows")
    tag_notices = _need("taskboard.lens", "tag_notices")
    compose = _need("taskboard.lens", "compose")

    app, built = app_three(tmp_path / "missing")
    built["paths"]["ops"].unlink()
    sources = sources_fn(app)
    states = {s[0]: s[4] for s in sources}
    assert states["ops"] == "missing"
    assert states["dev"] == "" and states["com"] == ""
    assert tag_notices(sources) == [EXAMPLES["missing"]]
    rows = tag_rows(sources)
    assert all("Operación" not in [name for name, _c in r.boards] for r in rows)
    lens = compose(sources, "dev", "acme")
    assert "ops:o-acme" not in [p.id for p in lens.projects]
    assert lens.label == (EXAMPLES["lenses"]["acme"]["label"]
                          .replace("3 boards", "2 boards")
                          .replace("3 projects", "2 projects"), "lens")

    app2, built2 = app_three(tmp_path / "both")
    built2["paths"]["com"].write_text("{bad", encoding="utf-8")
    built2["paths"]["ops"].unlink()
    sources2 = sources_fn(app2)
    assert {s[0]: s[4] for s in sources2} == {"dev": "", "com": "unreadable",
                                              "ops": "missing"}
    assert tag_notices(sources2) == EXAMPLES["notice_list"]


def test_TC_6013_unreadable_forms_skip_name_and_add_no_file(tmp_path, monkeypatch):
    """TC-6013 (LLR-5629.2, E3-T3-17): invalid JSON, JSON array and too-deep
    nesting each read `unreadable`, skip Comercial, name it, add no file beside
    it and never crash; the default `_read_board_path` is read-only."""
    from taskboard.models import Board as ModelBoard, Project, Task
    from lens_fixture import app_three
    sources_fn = _need("taskboard.lens", "sources")
    tag_rows = _need("taskboard.lens", "tag_rows")
    tag_notices = _need("taskboard.lens", "tag_notices")
    _need("taskboard.lens", "_read_board_path")
    bad_values = {
        "invalid_json": "{bad",
        "json_array": "[]",
        "too_deep": "[" * 5000 + "1" + "]" * 5000,
    }
    for label, body in bad_values.items():
        root = tmp_path / label
        app, built = app_three(root)
        com_path = built["paths"]["com"]
        com_path.write_text(body, encoding="utf-8")
        com_folder = built["folders"]["com"]
        before = folder_snapshot(com_folder)
        sources = sources_fn(app)
        assert {s[0]: s[4] for s in sources}["com"] == "unreadable", label
        assert tag_notices(sources) == [EXAMPLES["unreadable"]], label
        rows = tag_rows(sources)
        assert all("Comercial" not in [name for name, _c in r.boards] for r in rows)
        assert folder_snapshot(com_folder) == before, label
        assert com_path.read_text(encoding="utf-8") == body

    # read-only: sources never goes through Board.load / peek_board for foreign
    # boards, and no file is created beside an unreadable board
    root = tmp_path / "readonly"
    app, built = app_three(root)
    built["paths"]["com"].write_text("{bad", encoding="utf-8")
    com_folder = built["folders"]["com"]
    before = folder_snapshot(com_folder)
    import taskboard.boards as boards_mod
    monkeypatch.setattr(ModelBoard, "load",
                        classmethod(lambda cls, *a, **k: (_ for _ in ()).throw(
                            AssertionError("Board.load called"))))
    monkeypatch.setattr(boards_mod, "peek_board",
                        lambda *a, **k: (_ for _ in ()).throw(
                            AssertionError("peek_board called")))
    sources = sources_fn(app)
    assert {s[0]: s[4] for s in sources}["com"] == "unreadable"
    assert folder_snapshot(com_folder) == before


def test_TC_6013_permission_error_from_injected_reader_is_unreadable(tmp_path, monkeypatch):
    """TC-6013 (LLR-5629.2, E3-T3-17): an injected `_read_board_path` raising
    PermissionError reads `unreadable`, writes no file and does not crash."""
    from lens_fixture import app_three
    sources_fn = _need("taskboard.lens", "sources")
    tag_notices = _need("taskboard.lens", "tag_notices")
    _need("taskboard.lens", "_read_board_path")
    app, built = app_three(tmp_path / "perm")
    com_path = str(built["paths"]["com"])
    calls = []
    lens_mod = _module("taskboard.lens")
    real = lens_mod._read_board_path

    def deny(path):
        calls.append(path)
        if str(path) == com_path:
            raise PermissionError("denied")
        return real(path)

    monkeypatch.setattr(_module("taskboard.lens"), "_read_board_path", deny)
    com_folder = built["folders"]["com"]
    before = folder_snapshot(com_folder)
    sources = sources_fn(app)
    assert com_path in calls, calls
    assert {s[0]: s[4] for s in sources}["com"] == "unreadable"
    assert tag_notices(sources) == [EXAMPLES["unreadable"]]
    assert folder_snapshot(com_folder) == before


def test_TC_6015_reader_seam_receives_the_registry_path_verbatim(tmp_path, monkeypatch):
    """TC-6015 (LLR-5629.4, E3-T3-17): the injected `_read_board_path` seam is
    called with the stored Windows path verbatim, drive/case/`..` untouched."""
    from taskboard.app import TaskboardApp
    from taskboard.boards import BoardEntry, Registry
    from taskboard.models import Board as ModelBoard
    lens_mod = _module("taskboard.lens")
    sources_fn = _need("taskboard.lens", "sources")
    _need("taskboard.lens", "_read_board_path")
    from lens_fixture import write_registry
    root = tmp_path / "win"
    dev_path = root / "boards" / "dev" / "dev.json"
    make_board(dev_path, DEV_SPEC, extra_tasks=DEV_EXTRA_TASKS)
    cases = [r"G:\boards\ops\board.json", r"g:\Boards\ops\..\ops\board.json"]
    dummy = ModelBoard([], [], Path("/nonexistent-dummy.json"), phases=PHASES)
    for i, stored in enumerate(cases):
        reg_path = write_registry(
            root / f"reg{i}",
            [("dev", "Desarrollo", "sky", dev_path),
             ("win", "Win", "sky", stored)], "dev")
        registry = Registry.load(reg_path, dev_path)
        # POSIX `Registry._read` drops a non-absolute Windows path; the active
        # entry the requirement names is held here as the registry stores it.
        if registry.get("win") is None:
            registry.entries.append(BoardEntry("win", "Win", "sky", stored))
        app = TaskboardApp(board_path=str(dev_path), registry=registry,
                           team_sync_interval=1e9)
        seen = []

        def spy(path, _seen=seen):
            _seen.append(path)
            return dummy

        monkeypatch.setattr(lens_mod, "_read_board_path", spy)
        sources = sources_fn(app)
        assert stored in seen, (stored, seen)
        win = next(s for s in sources if s[0] == "win")
        assert win[4] == ""


# =========================================================================== #
# HLR-5627 / LLR-5627.4 — the palette fallback lists both commands (TC-6006)
# =========================================================================== #
def test_TC_6006_layer0_palette_commands_list_both_for_kanban_and_gantt():
    """TC-6006 (LLR-5627.4): palette_commands lists both `# Tags` and
    `% Milestone classes` in kanban and gantt; `?` global/view strings match
    the committed palette example."""
    from taskboard import keymap
    pal = EXAMPLES["palette"]
    for view in ("kanban", "gantt"):
        # re-baselined (R-E4-B9-8, 00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a):
        # `palette_commands` became `palette_rows` (LLR-5901.1); same assertion
        cmds = [(k.show, k.label, k.action) for k in keymap.palette_rows(view)]
        assert ("#", "Tags", "tag_lens") in cmds, view
        assert ("%", "Milestone classes", "marks_manager") in cmds, view
    global_keys = {f"{k.show} {k.label}" for k in keymap.global_keys("gantt")}
    assert set(pal["help_global"]) <= global_keys
    for view in ("kanban", "gantt"):
        band = {f"{k.show} {k.label}" for k in keymap.bar_keys(view, "more")}
        assert set(pal["help_view_keys"][view]) <= band, view
