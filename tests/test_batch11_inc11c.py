"""Batch 11 inc11C tests — Variant A ProjectInfoDrawer, split InkArea editor,
MigrateInfoModal, quick-open shortcuts, ctrl+p task migration, atomic save, and u undo.

Requirements: .dev-flow/2026-12-22-batch-01/inc11C/01-requirements.md
  US-6103 · HLR-6120..6126 · LLR-6120.1..6126.2 · AT-6120..6126 · TC-7900..7917
"""
from __future__ import annotations

import ast
import importlib
import json
import os
import webbrowser
from pathlib import Path

import pytest
from PIL import Image
from rich.text import Text
from textual.widgets import Static, TextArea

from taskboard import boards, modals, models
from taskboard.app import PINFO_TITLE, PlanView, TaskboardApp

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-22-batch-01/inc11C/examples/examples.json").read_text(
        encoding="utf-8"
    )
)


def _piv():
    """Import taskboard.project_info_view lazily so every test fails RED on base."""
    return importlib.import_module("taskboard.project_info_view")


def _make_png(path: Path, size: tuple[int, int] = (40, 20), color: str = "#a78bfa") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, color)
    im.save(path)
    return path


def _sample_board(tmp_path: Path, *, with_image: bool = False) -> models.Board:
    tmp_path.mkdir(parents=True, exist_ok=True)
    imgs: list[str] = []
    if with_image:
        imgs.append(str(_make_png(tmp_path / "images" / "p-portal" / "arch.png")))
    p_pop = models.Project(
        name="Client Portal", color="violet", id="p-portal",
        start_date="2026-12-01", due_date="2027-01-22",
        notes="::b:: Staging ::\nDeploy with @ana",
        urls=["https://github.com/acme/portal", "https://docs.example.invalid/api"],
        images=imgs,
        stages=[{"id": "st1", "name": "Build", "start": "2026-12-01",
                 "end": "2027-01-10", "state": "active"}],
    )
    p_mig = models.Project(
        name="Mobile Checkout", color="sky", id="p-mobile",
        start_date="2026-12-07", due_date="2027-01-08",
    )
    p_empty = models.Project(
        name="Legacy Cleanup", color="lime", id="p-legacy",
        due_date="2027-01-29",
    )
    tasks = [
        models.Task(id="t-p1", project_id="p-portal", title="OAuth flow",
                    phase="Doing", due_date="2026-12-29", stage="st1",
                    notes="Token rotation steps",
                    urls=["https://auth.example.invalid/spec"]),
        models.Task(id="t-m-info", project_id="p-mobile", title="INFO",
                    phase="Backlog", notes="Sandbox BIN 4111",
                    urls=["https://sandbox.example.invalid"]),
        models.Task(id="t-m-other", project_id="p-mobile", title="Architecture notes",
                    phase="Doing", notes="Payment retry rules",
                    urls=["https://retry.example.invalid"]),
        models.Task(id="t-l-empty", project_id="p-legacy", title="Empty task",
                    phase="Doing"),
        models.Task(id="t-inbox", project_id=None, title="Standalone note",
                    phase="Backlog", notes="Inbox note"),
    ]
    b = models.Board(
        [p_pop, p_mig, p_empty], tasks, path=tmp_path / "board.json",
        settings={
            "migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True,
            "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]},
        },
    )
    b.save_atomic()
    return b


def _make_app(board: models.Board, *, registry: boards.Registry | None = None) -> TaskboardApp:
    return TaskboardApp(board_path=str(board.path), team_sync_interval=1e9, registry=registry)


# --------------------------------------------------------------------------- #
# HLR-6120 / LLR-6120.1..3 — Responsive drawer geometry, lifecycle, coexistence
# --------------------------------------------------------------------------- #
async def test_tc_7900_drawer_geometry_and_resize(tmp_path):
    """TC-7900 (LLR-6120.1): drawer constants, -mid/-full classes, height H-3, viewport toggle."""
    piv = _piv()
    geo = EXAMPLES["geometry"]
    assert piv.DRAWER_W_WIDE == geo["drawer_w_wide"]
    assert piv.DRAWER_W_MID == geo["drawer_w_mid"]
    assert piv.DRAWER_WIDE_MIN == geo["drawer_wide_min"]

    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(196, 62)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.focused_project_id = "p-portal"
        await pilot.press("D")
        await pilot.pause()
        dr = app.query_one("#pinfo-drawer", piv.ProjectInfoDrawer)
        vp = app.query_one("#viewport")
        assert dr.display is True

        for case in geo["cases"]:
            w = case["width"]
            h = 62 if w == 196 else (24 if w == 80 else 30)
            await pilot.resize_terminal(w, h)
            await pilot.pause()
            assert dr.display is True, case
            assert dr.has_class("-full") is case["full"], case
            assert dr.has_class("-mid") is case["mid"], case
            assert vp.display is case["viewport_visible"], case
            assert dr.styles.height is not None and dr.styles.height.value == max(1, h - 3)


async def test_tc_7901_drawer_open_toggle_switch_and_esc_priority(tmp_path):
    """TC-7901 (LLR-6120.2): toggle same pid, switch other pid, P list pop, esc keeps search."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.search_query = "OAuth"
        app.focused_project_id = "p-portal"

        # Open on p-portal
        await pilot.press("D")
        await pilot.pause()
        dr = app.query_one("#pinfo-drawer", piv.ProjectInfoDrawer)
        assert app._pinfo_open and app._pinfo_pid == "p-portal" and dr.display

        # Switch to p-mobile while drawer is open
        app.focused_project_id = "p-mobile"
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open and app._pinfo_pid == "p-mobile"

        # Same project D toggles closed
        await pilot.press("D")
        await pilot.pause()
        assert not app._pinfo_open and not dr.display

        # From ProjectPicker (P -> D) opens p-portal and pops picker (never toggles closed)
        await pilot.press("P")
        await pilot.pause()
        assert isinstance(app.screen, modals.ProjectPicker)
        app.screen.query_one("#proj-list").highlighted = 0
        await pilot.press("D")
        await pilot.pause()
        assert len(app.screen_stack) == 1
        assert app._pinfo_open and app._pinfo_pid == "p-portal"

        # Pressing esc closes drawer FIRST while preserving search_query and focused_project_id
        await pilot.press("escape")
        await pilot.pause()
        assert not app._pinfo_open
        assert app.search_query == "OAuth"
        assert app.focused_project_id == "p-mobile"


async def test_tc_7902_drawer_tray_board_switch_and_narrow_close(tmp_path):
    """TC-7902 (LLR-6120.3): drawer/tray mutual exclusion, board switch close, narrow run_action."""
    _piv()
    b1 = _sample_board(tmp_path / "b1")
    b2 = _sample_board(tmp_path / "b2")
    reg = boards.Registry(
        path=tmp_path / "boards.json",
        entries=[
            boards.BoardEntry(id="b1", name="Alpha", color="violet", path=str(b1.path)),
            boards.BoardEntry(id="b2", name="Beta", color="sky", path=str(b2.path)),
        ],
        last="b1",
    )
    reg.save()
    app = _make_app(b1, registry=reg)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        if len(app.screen_stack) > 1:
            await pilot.press("enter")
            await pilot.pause()
        app.action_view("kanban")
        app.focused_project_id = "p-portal"

        # Open drawer -> press y opens tray and closes drawer
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open and not app._tray_open
        await pilot.press("y")
        await pilot.pause()
        assert app._tray_open and not app._pinfo_open

        # Open drawer while tray is open -> closes tray
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open and not app._tray_open

        # switch_board closes drawer
        app.switch_board("b2")
        await pilot.pause()
        assert not app._pinfo_open

        # palette_run view switch closes drawer
        app.focused_project_id = "p-portal"
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open
        await app.palette_run("view('agenda')")
        await pilot.pause()
        assert not app._pinfo_open and app.view_mode == "agenda"

        # Below PANEL_SIDE_MIN (118 cols), external action closes drawer first
        app.action_view("kanban")
        await pilot.resize_terminal(118, 30)
        await pilot.pause()
        app.focused_project_id = "p-portal"
        await pilot.press("D")
        await pilot.pause()
        assert app._pinfo_open and not app.query_one("#viewport").display
        await app.run_action("toggle_archived")
        await pilot.pause()
        assert not app._pinfo_open and app.query_one("#viewport").display


async def test_at_6120_responsive_drawer_lifecycle_and_coexistence(tmp_path):
    """AT-6120 (HLR-6120): geometry, lifecycle, and coexistence."""
    await test_tc_7900_drawer_geometry_and_resize(tmp_path / "g")
    await test_tc_7901_drawer_open_toggle_switch_and_esc_priority(tmp_path / "l")
    await test_tc_7902_drawer_tray_board_switch_and_narrow_close(tmp_path / "c")


# --------------------------------------------------------------------------- #
# HLR-6121 / LLR-6121.1..3 — Pure formatters, half-block images, drawer banner
# --------------------------------------------------------------------------- #
def test_tc_7903_pure_formatters_markup_inert():
    """TC-7903 (LLR-6121.1): pure formatters return Text and keep hostile markup verbatim."""
    piv = _piv()
    hostile = EXAMPLES["hostile_markup"]
    p = models.Project(
        name=hostile[0], color="violet", id="p-h",
        notes=f"{hostile[1]}\nPing @ana and @marco",
        urls=[f"https://example.invalid/{hostile[2]}"],
        images=["diagram.png"],
    )
    t = models.Task(id="t-h", project_id="p-h", title=hostile[2], phase="Backlog", notes="n1")
    hdr = piv.format_drawer_header(p)
    stats = piv.format_drawer_stats(p)
    banner = piv.format_mig_banner(t)
    links = piv.render_links_text(p.urls, compact=True)
    assert isinstance(hdr, Text) and hostile[0] in hdr.plain
    assert isinstance(stats, Text) and "2 note lines" in stats.plain and "2 @mentions" in stats.plain
    assert isinstance(banner, Text) and hostile[2] in banner.plain
    assert isinstance(links, Text) and "[1]" in links.plain
    assert "No links yet" in piv.render_links_text([]).plain


def test_tc_7904_halfblock_image_renderer_and_fallbacks(tmp_path):
    """TC-7904 (LLR-6121.2): Pillow half-block rendering, safe fallbacks, zero textual_image."""
    piv = _piv()
    src_tree = ast.parse((ROOT / "taskboard/project_info_view.py").read_text(encoding="utf-8"))
    for node in ast.walk(src_tree):
        if isinstance(node, ast.Import):
            assert all("textual_image" not in a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert "textual_image" not in (node.module or "")

    png = _make_png(tmp_path / "ok.png", size=(80, 40))
    rendered = piv.render_image_halfblock(png, cols=30, rows=6)
    assert isinstance(rendered, Text)
    lines = rendered.plain.splitlines()
    assert 1 <= len(lines) <= 6
    assert all(len(ln) <= 30 for ln in lines)
    assert "▀" in rendered.plain

    # Missing file -> safe dim fallback
    missing = piv.render_image_halfblock(tmp_path / "nope.png", cols=30, rows=6)
    assert isinstance(missing, Text) and "nope.png" in missing.plain

    # Corrupt file -> safe dim fallback (no raise)
    corrupt = tmp_path / "bad.png"
    corrupt.write_bytes(b"not a valid png")
    bad_txt = piv.render_image_halfblock(corrupt, cols=30, rows=6)
    assert isinstance(bad_txt, Text) and "bad.png" in bad_txt.plain

    # Remote http(s) URL renders caption without network
    remote_txt = piv.render_images_text(["https://cdn.example.invalid/diagram.png"], max_width=40)
    assert isinstance(remote_txt, Text) and "cdn.example.invalid/diagram.png" in remote_txt.plain


async def test_tc_7905_drawer_mig_banner_and_empty_state(tmp_path):
    """TC-7905 (LLR-6121.3): #pinfo-mig.-show reflects find_info_tasks; empty prompt shown."""
    piv = _piv()
    b = _sample_board(tmp_path, with_image=True)
    app = _make_app(b)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        app.action_view("kanban")

        # p-mobile: empty project WITH legacy INFO task
        app.open_project_info("p-mobile")
        await pilot.pause()
        dr = app.query_one("#pinfo-drawer", piv.ProjectInfoDrawer)
        assert dr.query_one("#pinfo-mig", Static).has_class("-show")
        assert "No project notes yet" in str(dr.query_one("#pinfo-notes", Static).render())

        # p-portal: populated project WITHOUT legacy INFO task
        app.open_project_info("p-portal")
        await pilot.pause()
        assert not dr.query_one("#pinfo-mig", Static).has_class("-show")
        assert "Staging" in str(dr.query_one("#pinfo-notes", Static).render())


async def test_at_6121_drawer_content_markup_safety_images_and_banner(tmp_path):
    """AT-6121 (HLR-6121): formatters, half-block images, and drawer banner/empty state."""
    test_tc_7903_pure_formatters_markup_inert()
    test_tc_7904_halfblock_image_renderer_and_fallbacks(tmp_path / "i")
    await test_tc_7905_drawer_mig_banner_and_empty_state(tmp_path / "d")


# --------------------------------------------------------------------------- #
# HLR-6122 / LLR-6122.1..3 — In-drawer keyboard shortcuts & safety gates
# --------------------------------------------------------------------------- #
async def test_tc_7906_drawer_digits_and_o_open_urls(tmp_path, monkeypatch):
    """TC-7906 (LLR-6122.1): 1..9 open Nth URL without view switch; o opens all valid URLs."""
    _piv()
    opened: list[str] = []
    monkeypatch.setattr(webbrowser, "open", lambda u, *a, **k: opened.append(u) or True)

    b = _sample_board(tmp_path)
    p = b.project_by_id("p-portal")
    p.urls.append("javascript:alert(1)")
    b.save_atomic()

    app = _make_app(b)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-portal")
        await pilot.pause()

        await pilot.press("1")
        await pilot.pause()
        assert opened == ["https://github.com/acme/portal"]
        assert app.view_mode == "kanban"

        # Out-of-range digit 9: no-op, never switches view
        opened.clear()
        await pilot.press("9")
        await pilot.pause()
        assert opened == []
        assert app.view_mode == "kanban"

        # `o` opens all valid http(s) URLs, skipping javascript:
        await pilot.press("o")
        await pilot.pause()
        assert opened == [
            "https://github.com/acme/portal",
            "https://docs.example.invalid/api",
        ]


async def test_tc_7907_drawer_O_opens_images_raw_safely(tmp_path, monkeypatch):
    """TC-7907 (LLR-6122.2): O opens images raw with safety gates and never pushes MoveTarget."""
    _piv()
    opened: list[str] = []
    monkeypatch.setattr(webbrowser, "open", lambda u, *a, **k: opened.append(u) or True)
    if hasattr(os, "startfile"):
        monkeypatch.setattr(os, "startfile", lambda p: opened.append(str(p)))

    b = _sample_board(tmp_path, with_image=True)
    p = b.project_by_id("p-portal")
    arch_png = p.images[0]
    unc_existing = "//" + arch_png.lstrip("/")
    rejected = EXAMPLES["image_gate"]["rejected_refs"]
    p.images.extend(rejected + [unc_existing, "https://cdn.example.invalid/pic.png"])
    b.save_atomic()

    app = _make_app(b)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-portal")
        await pilot.pause()

        await pilot.press("O")
        await pilot.pause()
        assert len(app.screen_stack) == 1  # MoveTarget never pushed
        assert len(opened) == 2
        assert any("arch.png" in x for x in opened)
        assert "https://cdn.example.invalid/pic.png" in opened
        for bad in rejected:
            assert all(bad not in x for x in opened)


async def test_tc_7908_drawer_scroll_edit_and_migrate_keys(tmp_path):
    """TC-7908 (LLR-6122.3): j/k keep board selection; e edits; M migrates, never toggles milestone."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 32)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.selected_task_id = "t-p1"
        app.open_project_info("p-portal")
        await pilot.pause()

        # j/k preserve selected_task_id
        await pilot.press("j")
        await pilot.pause()
        assert app.selected_task_id == "t-p1"

        # M on p-portal (no INFO task): never mutates milestone
        assert b.task_by_id("t-p1").milestone is False
        await pilot.press("M")
        await pilot.pause()
        assert app.board.task_by_id("t-p1").milestone is False
        assert len(app.screen_stack) == 1

        # e opens ProjectInfoEditModal
        await pilot.press("e")
        await pilot.pause()
        assert isinstance(app.screen, piv.ProjectInfoEditModal)
        await pilot.press("escape")
        await pilot.pause()

        # M on p-mobile (has INFO task) opens MigrateInfoModal
        app.open_project_info("p-mobile")
        await pilot.pause()
        await pilot.press("M")
        await pilot.pause()
        assert isinstance(app.screen, piv.MigrateInfoModal)
        await pilot.press("escape")


async def test_at_6122_in_drawer_shortcuts_and_safety_gates(tmp_path, monkeypatch):
    """AT-6122 (HLR-6122): in-drawer 1..9, o, O, j/k, e, M shortcuts."""
    await test_tc_7906_drawer_digits_and_o_open_urls(tmp_path / "u", monkeypatch)
    await test_tc_7907_drawer_O_opens_images_raw_safely(tmp_path / "i", monkeypatch)
    await test_tc_7908_drawer_scroll_edit_and_migrate_keys(tmp_path / "k")


# --------------------------------------------------------------------------- #
# HLR-6123 / LLR-6123.1..2 — Split InkArea editor & clipboard image paste
# --------------------------------------------------------------------------- #
async def test_tc_7909_edit_modal_ink_mentions_preview_and_validation(tmp_path):
    """TC-7909 (LLR-6123.1): InkArea pens, live preview, URL filtering, esc cancel vs alt+s save."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 40)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-portal")
        await pilot.pause()

        # Cancel path leaves project untouched
        await pilot.press("e")
        await pilot.pause()
        assert isinstance(app.screen, piv.ProjectInfoEditModal)
        notes_area = app.screen.query_one("#pinfo-f-notes", modals.InkArea)
        notes_area.text = "Should be discarded"
        await pilot.press("escape")
        await pilot.pause()
        assert app.board.project_by_id("p-portal").notes == "::b:: Staging ::\nDeploy with @ana"

        # Save path: open empty pen + lift on save, live preview updates, invalid URLs filtered
        await pilot.press("e")
        await pilot.pause()
        scr = app.screen
        notes_area = scr.query_one("#pinfo-f-notes", modals.InkArea)
        notes_area.text = "::g:: Prod ready ::"
        await pilot.pause()
        assert "Prod ready" in str(scr.query_one("#pinfo-live-prev", Static).render())

        # Activate pen 1 leaving an empty span, verify save lifts it cleanly
        notes_area.focus()
        notes_area.move_cursor((0, len(notes_area.text)))
        await pilot.press("alt+1")
        await pilot.pause()

        urls_area = scr.query_one("#pinfo-f-urls", TextArea)
        urls_area.text = "\n".join(EXAMPLES["url_validation"].keys())
        await pilot.press("alt+s")
        await pilot.pause()

        p = app.board.project_by_id("p-portal")
        assert p.notes == "::g:: Prod ready ::"
        want_urls = [v for v in EXAMPLES["url_validation"].values() if v]
        assert p.urls == want_urls


async def test_tc_7910_edit_modal_clipboard_paste_image(tmp_path, monkeypatch):
    """TC-7910 (LLR-6123.2): alt+i saves PIL bitmap in board.image_dir(pid), filters file lists."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    real_img = _make_png(tmp_path / "copied.png")
    bad_txt = tmp_path / "secret.txt"
    bad_txt.write_text("no", encoding="utf-8")

    state = {"clip": Image.new("RGB", (20, 20), "#2dd4bf")}
    monkeypatch.setattr(piv, "grab_clipboard_image", lambda: state["clip"])

    async with app.run_test(size=(150, 40)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-portal")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        scr = app.screen

        # 1. Raw PIL bitmap -> saved under board.image_dir("p-portal")
        await pilot.press("alt+i")
        await pilot.pause()
        lines_1 = [ln.strip() for ln in scr.query_one("#pinfo-f-images", TextArea).text.splitlines() if ln.strip()]
        assert len(lines_1) == 1
        saved_p = Path(lines_1[0])
        assert saved_p.is_file() and saved_p.parent == app.board.image_dir("p-portal")

        # 2. Copied file list -> keeps .png, rejects .txt and missing
        state["clip"] = [str(real_img), str(bad_txt), str(tmp_path / "missing.png")]
        await pilot.press("alt+i")
        await pilot.pause()
        lines_2 = [ln.strip() for ln in scr.query_one("#pinfo-f-images", TextArea).text.splitlines() if ln.strip()]
        assert len(lines_2) == 2 and lines_2[1] == str(real_img)

        # 3. Empty clipboard -> no change, no crash
        state["clip"] = None
        await pilot.press("alt+i")
        await pilot.pause()
        lines_3 = [ln.strip() for ln in scr.query_one("#pinfo-f-images", TextArea).text.splitlines() if ln.strip()]
        assert lines_3 == lines_2
        await pilot.press("escape")


async def test_at_6123_split_ink_editor_and_clipboard_paste(tmp_path, monkeypatch):
    """AT-6123 (HLR-6123): split InkArea editor + clipboard paste."""
    await test_tc_7909_edit_modal_ink_mentions_preview_and_validation(tmp_path / "e")
    await test_tc_7910_edit_modal_clipboard_paste_image(tmp_path / "p", monkeypatch)


# --------------------------------------------------------------------------- #
# HLR-6124 / LLR-6124.1..3 — MigrateInfoModal & ctrl+p on-demand migration
# --------------------------------------------------------------------------- #
async def test_tc_7911_migrate_modal_preview_basenames_and_choices(tmp_path):
    """TC-7911 (LLR-6124.1): preview hides parent dirs; a/k/esc return archive/keep/None."""
    piv = _piv()
    b = _sample_board(tmp_path)
    secret_dir = tmp_path / "private_parent_dir_xyz"
    img = _make_png(secret_dir / "diagram.png")
    t = b.task_by_id("t-m-info")
    t.images = [str(img)]
    p = b.project_by_id("p-mobile")
    b.save_atomic()

    app = _make_app(b)
    results: list[str | None] = []
    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        for key, want in (("a", "archive"), ("k", "keep"), ("escape", None)):
            app.push_screen(piv.MigrateInfoModal(app.board, p, t), results.append)
            await pilot.pause()
            # Inspect all Static widgets inside modal: basename visible, parent dir never leaked
            all_txt = "\n".join(str(w.render()) for w in app.screen.query(Static))
            assert "diagram.png" in all_txt
            assert "private_parent_dir_xyz" not in all_txt
            await pilot.press(key)
            await pilot.pause()
    assert results == ["archive", "keep", None]


async def test_tc_7912_palette_system_command_main_screen_only(tmp_path):
    """TC-7912 (LLR-6124.2): main screen exposes Move task into Project info; PlanView does not."""
    _piv()
    cmd_spec = EXAMPLES["palette_command"]
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        main_titles = sorted(
            c.title for c in app.get_system_commands(app.screen)
            if c.title not in ("Quit", "Maximize", "Minimize")
        )
        assert main_titles == cmd_spec["main_textual_after"]

        # Modal screen (PlanView / ProjectPicker): command is NOT yielded
        await pilot.press("P")
        await pilot.pause()
        modal_titles = [c.title for c in app.get_system_commands(app.screen)]
        assert cmd_spec["title"] not in modal_titles
        await pilot.press("escape")
        assert PlanView is not None


async def test_tc_7913_palette_migrate_any_project_task_and_refusals(tmp_path):
    """TC-7913 (LLR-6124.3): any non-empty project task migrates; Inbox/empty/lens refused."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    notices: list[str] = []
    orig_notify = app.notify

    def _spy(msg, *a, **k):
        notices.append(str(msg))
        return orig_notify(msg, *a, **k)

    app.notify = _spy

    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        app.action_view("kanban")

        # 1. Arbitrary-title non-empty project task opens MigrateInfoModal
        app.selected_task_id = "t-m-other"
        app.action_migrate_task_to_project_info()
        await pilot.pause()
        assert isinstance(app.screen, piv.MigrateInfoModal)
        await pilot.press("k")
        await pilot.pause()
        p_mob = app.board.project_by_id("p-mobile")
        assert "Payment retry rules" in p_mob.notes
        assert app.board.task_by_id("t-m-other").archived is False

        # 2. Inbox task -> refused
        notices.clear()
        app.selected_task_id = "t-inbox"
        app.action_migrate_task_to_project_info()
        await pilot.pause()
        assert len(app.screen_stack) == 1 and notices

        # 3. Empty project task -> refused
        notices.clear()
        app.selected_task_id = "t-l-empty"
        app.action_migrate_task_to_project_info()
        await pilot.pause()
        assert len(app.screen_stack) == 1 and notices


async def test_at_6124_migrate_modal_and_palette_task_migration(tmp_path):
    """AT-6124 (HLR-6124): MigrateInfoModal + ctrl+p command."""
    await test_tc_7911_migrate_modal_preview_basenames_and_choices(tmp_path / "m")
    await test_tc_7912_palette_system_command_main_screen_only(tmp_path / "p")
    await test_tc_7913_palette_migrate_any_project_task_and_refusals(tmp_path / "r")


# --------------------------------------------------------------------------- #
# HLR-6125 / LLR-6125.1..2 — Atomic save, rollback, single PINFO_TITLE notify
# --------------------------------------------------------------------------- #
async def test_tc_7914_atomic_save_and_rollback_on_oserror(tmp_path, monkeypatch):
    """TC-7914 (LLR-6125.1): atomic persistence + complete rollback on OSError."""
    _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-mobile")
        await pilot.pause()

        # Simulate OSError on save_atomic during migration
        def _boom():
            raise OSError("disk full")

        monkeypatch.setattr(app.board, "save_atomic", _boom)
        before_undo = len(app._undo_stack)
        app._apply_project_info_migration(
            app.board.project_by_id("p-mobile"),
            app.board.task_by_id("t-m-info"),
            "archive",
        )
        await pilot.pause()
        p = app.board.project_by_id("p-mobile")
        t = app.board.task_by_id("t-m-info")
        assert p.notes == "" and p.urls == [] and t.archived is False
        assert len(app._undo_stack) == before_undo

        # Also simulate OSError during edit save
        app._save_project_info(p, {"notes": "fail", "urls": ["https://x.invalid"], "images": []})
        assert p.notes == "" and p.urls == []
        assert len(app._undo_stack) == before_undo


def test_tc_7915_single_pinfo_notify_site_in_app():
    """TC-7915 (LLR-6125.2): taskboard/app.py has exactly 1 PINFO_TITLE notify site (_pinfo_refuse)."""
    _piv()
    src = (ROOT / "taskboard/app.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    count = 0
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "notify"):
            title = next((k.value for k in node.keywords if k.arg == "title"), None)
            if isinstance(title, ast.Name) and title.id == "PINFO_TITLE":
                count += 1
    assert count == 1, f"expected 1 PINFO_TITLE notify call site in app.py, got {count}"
    assert hasattr(TaskboardApp, "_pinfo_refuse") and PINFO_TITLE == "Project info"


async def test_at_6125_atomic_persistence_rollback_and_single_notify(tmp_path, monkeypatch):
    """AT-6125 (HLR-6125): atomic save, rollback, and single notify census."""
    await test_tc_7914_atomic_save_and_rollback_on_oserror(tmp_path, monkeypatch)
    test_tc_7915_single_pinfo_notify_site_in_app()


# --------------------------------------------------------------------------- #
# HLR-6126 / LLR-6126.1..2 — Single-step u undo for edit & migration
# --------------------------------------------------------------------------- #
async def test_tc_7916_undo_project_info_edit_and_error_rollback(tmp_path, monkeypatch):
    """TC-7916 (LLR-6126.1): u restores pre-edit fields and updates drawer; OSError rolls back."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-portal")
        await pilot.pause()

        p = app.board.project_by_id("p-portal")
        orig_notes, orig_urls = p.notes, list(p.urls)
        app._save_project_info(p, {"notes": "Edited notes", "urls": [], "images": []})
        await pilot.pause()
        assert p.notes == "Edited notes" and p.urls == []
        dr = app.query_one("#pinfo-drawer", piv.ProjectInfoDrawer)
        assert "Edited notes" in str(dr.query_one("#pinfo-notes", Static).render())

        # OSError on undo rolls back memory and keeps entry on stack
        orig_save = app.board.save_atomic
        monkeypatch.setattr(app.board, "save_atomic", lambda: (_ for _ in ()).throw(OSError("ro")))
        await pilot.press("u")
        await pilot.pause()
        assert p.notes == "Edited notes" and len(app._undo_stack) == 1

        # Real save succeeds -> restores exact prior state + refreshes drawer
        monkeypatch.setattr(app.board, "save_atomic", orig_save)
        await pilot.press("u")
        await pilot.pause()
        assert p.notes == orig_notes and p.urls == orig_urls
        assert "Staging" in str(dr.query_one("#pinfo-notes", Static).render())


async def test_tc_7917_undo_project_info_migration_and_stale_skip(tmp_path):
    """TC-7917 (LLR-6126.2): single u undoes migration + archive; deleted project entry skipped."""
    piv = _piv()
    b = _sample_board(tmp_path)
    app = _make_app(b)
    async with app.run_test(size=(150, 36)) as pilot:
        await pilot.pause()
        app.action_view("kanban")
        app.open_project_info("p-mobile")
        await pilot.pause()

        p = app.board.project_by_id("p-mobile")
        t = app.board.task_by_id("t-m-info")
        app._apply_project_info_migration(p, t, "archive")
        await pilot.pause()
        assert p.notes == "Sandbox BIN 4111" and t.archived is True
        dr = app.query_one("#pinfo-drawer", piv.ProjectInfoDrawer)
        assert not dr.query_one("#pinfo-mig", Static).has_class("-show")

        # Single `u` restores BOTH project fields and task.archived
        await pilot.press("u")
        await pilot.pause()
        assert p.notes == "" and p.urls == [] and t.archived is False
        assert dr.query_one("#pinfo-mig", Static).has_class("-show")

        # Stale entry whose project was deleted skips cleanly without raising
        app._undo_stack.append({
            "project_info": {
                "project_id": "p-deleted-gone",
                "notes": "x", "urls": [], "images": [],
                "task_id": None, "task_archived": None, "label": "gone",
            }
        })
        await pilot.press("u")
        await pilot.pause()
        assert app._undo_stack == []


async def test_at_6126_single_step_undo_for_edit_and_migration(tmp_path, monkeypatch):
    """AT-6126 (HLR-6126): u undo for edit, migration, and stale skip."""
    await test_tc_7916_undo_project_info_edit_and_error_rollback(tmp_path / "e", monkeypatch)
    await test_tc_7917_undo_project_info_migration_and_stale_skip(tmp_path / "m")
