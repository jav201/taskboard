"""Variant A Project Info drawer, split InkArea editor, and migration confirmation modal.

Batch 2026-12-22-batch-01 · inc11C · US-6103 (HLR-6120..HLR-6126, LLR-6120.1..LLR-6126.2).
One-way layered imports from models, views, keymap, modals, and tray; never imports
textual_image (zero stdin probes) and never passes user-authored strings to a markup parser.
"""
from __future__ import annotations

import os
import re
from functools import partial
from pathlib import Path

from PIL import Image
from rich.text import Text
from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Static, TextArea

from .keymap import key_line
from .modals import (ADD_KEYS, DROP_ROWS, DROP_W, MENTION_AT, NOTICE_CHANGED, NOTICE_NOTHING,
                     NOTICE_PEN, NOTICE_VISIBLE, PEN_BINDINGS, PICK_KEYS, ColourPalette, InkArea,
                     MentionDrop, colour_target, notes_preview, pen_label, pick_rows, recolour,
                     visible_text)
from .models import (IMAGE_EXTS, Board, Project, Task, find_info_tasks, grab_clipboard_image,
                     project_has_info, save_pil_image)
from .people import Directory, mention_ids
from .views import HEX, PEN_CODES, Span, colour_spans, valid_url

DRAWER_W_WIDE = 68
DRAWER_W_MID = 56
DRAWER_WIDE_MIN = 145
PALETTE_MOVE_INFO_TITLE = "Move task into Project info"

_MENTION_RE = re.compile(r"@([A-Za-z0-9_-]+)")
_SCHEME_RE = re.compile(r"^https?://", re.IGNORECASE)


# --------------------------------------------------------------------------- #
# Pure markup-inert formatters (every Rich builder annotated -> Text)
# --------------------------------------------------------------------------- #
def short_host(url: str) -> str:
    """Compact human label for a URL: scheme stripped, capped at 44 chars."""
    cleaned = _SCHEME_RE.sub("", url.strip())
    return cleaned if len(cleaned) <= 44 else cleaned[:41] + "..."


def format_drawer_header(project: Project) -> Text:
    """Top header of the Project Info drawer (plain Text, never markup)."""
    hue = HEX.get(project.color, HEX["violet"])
    due_s = f"due {project.due_date}" if project.due_date else "no due"
    return Text.assemble(
        ("▐ ", hue),
        (project.name, f"bold {hue}"),
        ("  ·  PROJECT INFO", f"bold {HEX['bright']}"),
        (f"   ({project.status} · {due_s})", HEX["mut"]),
    )


def format_drawer_stats(project: Project) -> Text:
    """Line, link, image, and unique @mention counts for the drawer subtitle."""
    n_lines = len([ln for ln in project.notes.splitlines() if ln.strip()])
    n_mentions = len(set(_MENTION_RE.findall(project.notes)))
    summary = (
        f"  {n_lines} note lines · {len(project.urls)} links · {len(project.images)} images"
        + (f" · {n_mentions} @mentions" if n_mentions else "")
    )
    return Text(summary, style=HEX["mut"])


def format_mig_banner(task: Task) -> Text:
    """Amber banner shown when a legacy INFO task is detected on the project."""
    n_lines = len([ln for ln in task.notes.splitlines() if ln.strip()])
    return Text.assemble(
        ("▲ ", f"bold {HEX['soon']}"),
        (f'Legacy task "{task.title}" found ', f"bold {HEX['bright']}"),
        (f"({n_lines} lines, {len(task.urls)} URLs, {len(task.images)} img) — ", HEX["mut"]),
        ("M", f"bold {HEX['soon']}"),
        (" migrate here", HEX["ink"]),
    )


def render_links_text(urls: list[str], *, compact: bool = False) -> Text:
    """Numbered [1]..[N] link list or dim empty-state prompt."""
    if not urls:
        return Text("No links yet — press e to add URLs.", style=HEX["dim"])
    out = Text()
    for i, url in enumerate(urls, 1):
        if i > 1:
            out.append("\n")
        out.append(f"[{i}] ", style=f"bold {HEX['accent']}")
        out.append(short_host(url) if compact else url, style=HEX["ink"])
    return out


def render_image_halfblock(path: Path, cols: int, rows: int) -> Text:
    """Render a local image into deterministic truecolor half-blocks (`▀`) via Pillow.

    Never imports textual_image or probes stdin; degrades to a dim fallback Text on
    missing, unreadable, corrupt, or decompression-bomb images.
    """
    if not path.is_file():
        return Text(f"missing image: {path.name}", style=HEX["dim"])
    try:
        with Image.open(path) as im:
            rgb = im.convert("RGB")
            tw, th = max(2, cols), max(2, rows * 2)
            scale = min(tw / max(1, rgb.width), th / max(1, rgb.height))
            nw = max(2, min(tw, int(round(rgb.width * scale))))
            nh = max(2, min(th, int(round(rgb.height * scale))))
            if nh % 2:
                nh = nh - 1 if nh > 2 else 2
            rgb = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
            px = rgb.load()
            out = Text(no_wrap=True)
            for y in range(0, nh, 2):
                if y:
                    out.append("\n")
                for x in range(nw):
                    r1, g1, b1 = px[x, y]
                    r2, g2, b2 = px[x, y + 1] if y + 1 < nh else (11, 17, 26)
                    out.append("▀", style=f"rgb({r1},{g1},{b1}) on rgb({r2},{g2},{b2})")
            return out
    except (OSError, Image.DecompressionBombError, ValueError):
        return Text(f"unreadable image: {path.name}", style=HEX["dim"])


def render_images_text(refs: list[str], *, max_width: int = 56, max_height: int = 9) -> Text:
    """Render up to two inline half-block image previews (or safe link/missing notes) as one Text."""
    if not refs:
        return Text("No images — press e then alt+i to paste.", style=HEX["dim"])
    out = Text()
    for idx, ref in enumerate(refs[:2]):
        if idx:
            out.append("\n\n")
        if valid_url(ref):
            out.append(f"image link · {short_host(ref)}", style=HEX["accent"])
            continue
        p = Path(ref)
        if not p.is_file():
            out.append(f"missing image: {p.name}", style=HEX["dim"])
            continue
        out.append_text(render_image_halfblock(p, max_width, max_height))
        out.append(f"\n  {p.name}", style=HEX["mut"])
    extra = len(refs) - 2
    if extra > 0:
        out.append(
            f"\n\n  +{extra} more image{'s' if extra != 1 else ''} — press O to open all",
            style=HEX["mut"],
        )
    return out


def drawer_key_pairs(project: Project, has_mig: bool) -> list[tuple[str, str]]:
    """Context-sensitive footer shortcut pairs for ProjectInfoDrawer."""
    pairs: list[tuple[str, str]] = [("e", "Edit")]
    if project.urls:
        n = min(9, len(project.urls))
        pairs.append((f"1-{n}" if n > 1 else "1", "URL"))
        pairs.append(("o", "All URLs"))
    if project.images:
        pairs.append(("O", "Images"))
    if has_mig:
        pairs.append(("M", "Migrate"))
    pairs.append(("esc", "Close"))
    return pairs


def _section_rule(title: str, width: int) -> Text:
    rule_w = max(8, width - len(title) - 6)
    return Text.assemble((f"{title} ", f"bold {HEX['mut']}"), ("─" * rule_w, HEX["frame"]))


def _notes_or_empty(notes: str, people: dict | None) -> Text:
    if notes.strip():
        return notes_preview(notes, people)
    return Text(
        "No project notes yet.\n"
        "Press e to start writing (supports alt+1..6 ink pens & @mentions).",
        style=HEX["dim"],
    )


def _edit_modal_header(project: Project) -> Text:
    hue = HEX.get(project.color, HEX["violet"])
    return Text.assemble(
        ("▐ ", hue),
        (project.name, f"bold {hue}"),
        ("  ·  EDIT PROJECT INFO", f"bold {HEX['bright']}"),
        ("   (same InkArea pens & @mentions as tasks)", HEX["mut"]),
    )


def _mig_modal_header(project: Project) -> Text:
    hue = HEX.get(project.color, HEX["violet"])
    return Text.assemble(
        ("MIGRATE TASK INTO PROJECT INFO  ·  ", f"bold {HEX['soon']}"),
        ("▐ ", hue),
        (project.name, f"bold {hue}"),
    )


def _mig_modal_source(task: Task) -> Text:
    n_lines = len([ln for ln in task.notes.splitlines() if ln.strip()])
    return Text.assemble(
        ("Source task: ", HEX["mut"]),
        (f'"{task.title}"', f"bold {HEX['bright']}"),
        (f"  ({task.phase})  —  ", HEX["mut"]),
        (f"{n_lines} note lines · {len(task.urls)} URLs · {len(task.images)} image(s)", HEX["ink"]),
    )


def _mig_modal_urls(urls: list[str]) -> Text:
    return Text("URLs: " + "  ·  ".join(short_host(u) for u in urls), style=HEX["accent"])


def _mig_modal_images(images: list[str]) -> Text:
    names = ", ".join(Path(x).name for x in images)
    return Text(f"Images: {names}", style=HEX["mut"])


def _mig_modal_mode_note(project: Project) -> Text:
    if project_has_info(project):
        return Text(
            "Appends after existing Project Info notes (separated by ---); "
            "deduplicates URLs & images.",
            style=HEX["mut"],
        )
    return Text(
        "Populates empty Project Info directly; reversible with u undo.",
        style=HEX["mut"],
    )


# --------------------------------------------------------------------------- #
# Variant A right-docked ProjectInfoDrawer
# --------------------------------------------------------------------------- #
class ProjectInfoDrawer(Vertical):
    """Right-docked living dossier beside the live board (`dock: right`, `.-full` below 120)."""

    def compose(self) -> ComposeResult:
        yield Static(id="pinfo-head", markup=False)
        yield Static(id="pinfo-stats", markup=False)
        yield Static(id="pinfo-mig", markup=False)
        with VerticalScroll(id="pinfo-scroll", can_focus=False):
            with Vertical(id="pinfo-body"):
                yield Static(id="pinfo-notes-hdr", classes="pinfo-sec-first", markup=False)
                yield Static(id="pinfo-notes", markup=False)
                yield Static(id="pinfo-links-hdr", classes="pinfo-sec-hdr", markup=False)
                yield Static(id="pinfo-links", markup=False)
                yield Static(id="pinfo-imgs-hdr", classes="pinfo-sec-hdr", markup=False)
                yield Static(id="pinfo-imgs", markup=False)
        yield Static(id="pinfo-keys", markup=False)

    def load_project(self, board: Board, project: Project, width: int) -> None:
        hue = HEX.get(project.color, HEX["violet"])
        self.styles.border_left = ("heavy", hue)

        self.query_one("#pinfo-head", Static).update(format_drawer_header(project))
        self.query_one("#pinfo-stats", Static).update(format_drawer_stats(project))

        mig_box = self.query_one("#pinfo-mig", Static)
        cands = find_info_tasks(board, project.id)
        if cands:
            mig_box.update(format_mig_banner(cands[0]))
            mig_box.add_class("-show")
        else:
            mig_box.remove_class("-show")

        self.query_one("#pinfo-notes-hdr", Static).update(_section_rule("NOTES", width))
        self.query_one("#pinfo-notes", Static).update(_notes_or_empty(project.notes, board.people))

        self.query_one("#pinfo-links-hdr", Static).update(
            _section_rule(f"LINKS ({len(project.urls)})", width)
        )
        self.query_one("#pinfo-links", Static).update(
            render_links_text(project.urls, compact=True)
        )

        self.query_one("#pinfo-imgs-hdr", Static).update(
            _section_rule(f"IMAGES ({len(project.images)})", width)
        )
        max_h = 9 if width >= 60 else 7
        max_w = max(24, min(58, width - 6))
        self.query_one("#pinfo-imgs", Static).update(
            render_images_text(project.images, max_width=max_w, max_height=max_h)
        )

        self.query_one("#pinfo-keys", Static).update(
            key_line(drawer_key_pairs(project, bool(cands)), width=max(30, width - 4))
        )

    def scroll_body(self, delta: int) -> None:
        self.query_one("#pinfo-scroll", VerticalScroll).scroll_relative(y=delta, animate=False)


# --------------------------------------------------------------------------- #
# Split InkArea Editor Modal
# --------------------------------------------------------------------------- #
class ProjectInfoEditModal(ModalScreen[dict | None]):
    """Split InkArea editor for Project Info with @mentions, live preview, URLs, and images."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel", priority=True, show=False),
        Binding("alt+s", "save", "Save", priority=True, show=False),
        Binding("alt+i", "paste_image", "Paste image", priority=True, show=False),
        Binding("alt+c", "colour", "Colour", priority=True, show=False),
        Binding("down", "drop_move(1)", "", priority=True, show=False),
        Binding("up", "drop_move(-1)", "", priority=True, show=False),
        Binding("enter", "drop_pick", "", priority=True, show=False),
        Binding("enter", "pen_enter", "", priority=True, show=False),
        Binding("tab", "drop_field", "", priority=True, show=False),
        *PEN_BINDINGS,
    ]

    def __init__(self, board: Board, project: Project, *, people: Directory | None = None,
                 on_directory_changed=None):
        super().__init__()
        self._board = board
        self._project = project
        self._people = people
        self._on_directory_changed = on_directory_changed
        self.pen: int | None = None
        self._pen_at: tuple[int, int, str] | None = None
        self._mention: str | None = None
        self._q = ""
        self._at = 0
        self._row = 0
        self._sel = 0
        self._opts: list[tuple[str, object]] = []

    def compose(self) -> ComposeResult:
        p = self._project
        with Vertical(id="pinfo-edit-box"):
            yield Static(_edit_modal_header(p), id="pinfo-edit-title", markup=False)
            with Horizontal(id="pinfo-edit-split"):
                with Vertical(id="pinfo-edit-left"):
                    yield Label(pen_label(self.pen), id="pinfo-pen-lbl")
                    yield InkArea(p.notes, id="pinfo-f-notes")
                with VerticalScroll(id="pinfo-edit-right", can_focus=False):
                    yield Label(Text("LIVE PREVIEW", style=f"bold {HEX['mut']}"))
                    yield Static(
                        notes_preview(p.notes, self._board.people)
                        if p.notes.strip() else Text("—", style=HEX["dim"]),
                        id="pinfo-live-prev",
                        markup=False,
                    )
            with Horizontal(id="pinfo-edit-foot"):
                with Vertical(classes="pinfo-foot-col"):
                    yield Label(Text("URLs (one per line)", style=HEX["mut"]))
                    yield TextArea("\n".join(p.urls), id="pinfo-f-urls")
                with Vertical(classes="pinfo-foot-col"):
                    yield Label(Text("Images (path or URL · alt+i paste)", style=HEX["mut"]))
                    yield TextArea("\n".join(p.images), id="pinfo-f-images")
                with Vertical(id="pinfo-edit-actions"):
                    yield Button("Paste image", id="pinfo-paste", variant="default")
                    yield Button("Save", id="pinfo-save", variant="primary")
                    yield Button("Cancel", id="pinfo-cancel", variant="default")
            yield Static(
                key_line([
                    ("alt+s", "Save"), ("alt+1..6", "Ink pen"), ("alt+0", "Lift"),
                    ("alt+c", "Colour"), ("alt+i", "Paste image"), ("esc", "Cancel"),
                ]),
                id="pinfo-edit-keys",
                markup=False,
            )
        yield MentionDrop(id="pinfo-mdrop")

    def on_mount(self) -> None:
        self.query_one("#pinfo-f-notes", InkArea).focus()

    def check_action(self, action: str, parameters: tuple[object, ...]) -> bool | None:
        if action in ("drop_move", "drop_pick"):
            return self._drop_gate()
        if action == "pen_enter":
            if self._drop_gate():
                return False
            notes = self.query_one("#pinfo-f-notes", TextArea)
            return notes.has_focus and self.pen is not None and self._pen_span() is not None
        return True

    def _drop_gate(self) -> bool:
        if self._mention == "add":
            return self.query_one("#pinfo-mdrop", MentionDrop).has_focus_within
        return self._mention == "list" and bool(self._opts)

    def on_text_area_changed(self, event: TextArea.Changed) -> None:
        if event.text_area.id == "pinfo-f-notes":
            txt = event.text_area.text
            self.query_one("#pinfo-live-prev", Static).update(
                notes_preview(txt, self._board.people)
                if txt.strip() else Text("—", style=HEX["dim"])
            )
            if self._people is not None:
                if self._mention == "add" and event.text_area.has_focus:
                    self._close_drop()
                if self._mention != "add":
                    self.call_after_refresh(self._scan)

    def on_text_area_selection_changed(self, event: TextArea.SelectionChanged) -> None:
        if event.text_area.id == "pinfo-f-notes":
            if self._mention == "list":
                self._scan()
            self._pen_follow()

    def on_descendant_focus(self, event: events.DescendantFocus) -> None:
        here = (self.query_one("#pinfo-mdrop", MentionDrop).has_focus_within
                if self._mention == "add"
                else self.query_one("#pinfo-f-notes", TextArea).has_focus)
        if self._mention is not None and not here:
            self._close_drop()

    # ---- ink pens & colour palette -----------------------------------------
    def _pen_span(self) -> Span | None:
        if self.pen is None:
            return None
        notes = self.query_one("#pinfo-f-notes", TextArea)
        if not notes.selection.is_empty:
            return None
        row, col = notes.cursor_location
        code = PEN_CODES[self.pen][0]
        for s in colour_spans(notes.document.get_line(row)):
            if s.code == code and s.inner_start <= col <= s.inner_end:
                return s
        return None

    def _pen_label(self) -> None:
        self.query_one("#pinfo-pen-lbl", Label).update(pen_label(self.pen))

    def _drop_remembered_span(self) -> None:
        if self.pen is None or self._pen_at is None:
            return
        notes = self.query_one("#pinfo-f-notes", TextArea)
        row0, start0, text0 = self._pen_at
        if row0 >= notes.document.line_count or notes.document.get_line(row0) != text0:
            return
        code = PEN_CODES[self.pen][0]
        target = next((sp for sp in colour_spans(text0)
                       if sp.start == start0 and sp.code == code
                       and sp.inner_start == sp.inner_end), None)
        if target is None:
            return
        row, col = notes.cursor_location
        notes.replace("", (row0, target.start), (row0, target.end))
        if row == row0:
            if col < start0:
                new_col = col
            elif col <= target.end:
                new_col = start0
            else:
                new_col = col - (target.end - target.start)
            notes.move_cursor((row0, new_col))

    def _lift_pen(self) -> None:
        if self.pen is None:
            return
        s = self._pen_span()
        notes = self.query_one("#pinfo-f-notes", TextArea)
        if s is None:
            self._drop_remembered_span()
            self.pen = None
            self._pen_at = None
            self._pen_label()
            return
        row, _col = notes.cursor_location
        if s.inner_start == s.inner_end:
            notes.replace("", (row, s.start), (row, s.end))
            notes.move_cursor((row, s.start))
        elif s.end == s.inner_end:
            notes.insert(" ::", (row, s.inner_end))
            notes.move_cursor((row, s.inner_end + 3))
        else:
            notes.move_cursor((row, s.end))
        self.pen = None
        self._pen_at = None
        self._pen_label()

    def _pen_follow(self) -> None:
        if self.pen is None:
            return
        notes = self.query_one("#pinfo-f-notes", TextArea)
        s = self._pen_span()
        if s is not None:
            row, _col = notes.cursor_location
            self._pen_at = (row, s.start, notes.document.get_line(row))
            return
        self._drop_remembered_span()
        self.pen = None
        self._pen_at = None
        self._pen_label()

    def action_pen(self, i: int) -> None:
        notes = self.query_one("#pinfo-f-notes", TextArea)
        if not notes.has_focus:
            return
        if i == self.pen:
            return
        if self.pen is None and i >= 0:
            if not notes.selection.is_empty:
                self.notify(NOTICE_PEN, severity="warning", markup=False)
                return
            row, col = notes.cursor_location
            for s in colour_spans(notes.document.get_line(row)):
                if s.start < col < s.end:
                    self.notify(NOTICE_PEN, severity="warning", markup=False)
                    return
        if self.pen is not None:
            self._lift_pen()
        if i >= 0:
            row, col = notes.cursor_location
            line = notes.document.get_line(row)
            code = PEN_CODES[i][0]
            pair = f"::{code}::  ::"
            new_line = line[:col] + pair + line[col:]
            if visible_text(new_line) != visible_text(line):
                self.notify(NOTICE_VISIBLE, severity="warning", markup=False)
                return
            notes.insert(pair, (row, col))
            notes.move_cursor((row, col + 6))
            self.pen = i
            self._pen_at = (row, col, new_line)
        self._pen_label()

    def action_pen_enter(self) -> None:
        if self.pen is None:
            return
        notes = self.query_one("#pinfo-f-notes", TextArea)
        row, col = notes.cursor_location
        code = PEN_CODES[self.pen][0]
        notes.insert(f" ::\n::{code}:: ", (row, col))
        notes.move_cursor((row + 1, 6))
        self._pen_at = (row + 1, 0, notes.document.get_line(row + 1))

    def action_colour(self) -> None:
        notes = self.query_one("#pinfo-f-notes", TextArea)
        if not notes.has_focus:
            return
        row = notes.cursor_location[0]
        s = self._pen_span()
        self._lift_pen()
        if s is not None:
            if s.inner_start < s.inner_end:
                target = (row, s.inner_start, s.inner_end)
            else:
                self.notify(NOTICE_NOTHING, severity="warning", markup=False)
                return
        else:
            target, notice = colour_target(
                notes.document.lines, notes.selection.start, notes.selection.end
            )
            if notice is not None:
                self.notify(notice, severity="warning", markup=False)
                return
        trow, a, b = target
        line_at_open = notes.document.get_line(trow)
        self.app.push_screen(
            ColourPalette(notes.cursor_screen_offset),
            partial(self._apply_colour, trow, a, b, line_at_open),
        )

    def _apply_colour(self, row: int, a: int, b: int, line_at_open: str,
                      code: str | None) -> None:
        if code is None:
            return
        notes = self.query_one("#pinfo-f-notes", TextArea)
        if row >= notes.document.line_count or notes.document.get_line(row) != line_at_open:
            self.notify(NOTICE_CHANGED, severity="warning", markup=False)
            return
        new_line, col = recolour(line_at_open, a, b, code)
        if col is None:
            return
        if visible_text(new_line) != visible_text(line_at_open):
            self.notify(NOTICE_VISIBLE, severity="warning", markup=False)
            return
        notes.replace(new_line, (row, 0), (row, len(line_at_open)))
        notes.move_cursor((row, col))

    # ---- @mention picker ---------------------------------------------------
    def _scan(self) -> None:
        if self._mention == "add" or self._people is None:
            return
        notes = self.query_one("#pinfo-f-notes", TextArea)
        row, col = notes.cursor_location
        m = MENTION_AT.search(notes.document.get_line(row)[:col])
        if m is None or any(self._people.get(h) for h in mention_ids("@" + m.group(1))):
            self._close_drop()
            return
        if (self._mention, self._q) != ("list", m.group(1)):
            self._sel = 0
        self._mention, self._q, self._at, self._row = "list", m.group(1), m.start(), row
        self._draw_drop()

    def _draw_drop(self) -> None:
        if self._people is None:
            return
        drop = self.query_one("#pinfo-mdrop", MentionDrop)
        name = drop.query_one("#md-name", Input)
        role = drop.query_one("#md-role", Input)
        listing = drop.query_one("#md-list", Static)
        head = Text(no_wrap=True)
        if self._mention == "list":
            rows, self._opts = pick_rows(self._people, self._q, self._sel, DROP_W, DROP_ROWS)
            if self._opts and self._sel >= len(self._opts):
                self._sel = len(self._opts) - 1
                rows, self._opts = pick_rows(self._people, self._q, self._sel, DROP_W, DROP_ROWS)
            head.append("@", f"b {HEX['pink']}")
            head.append(self._q, f"b {HEX['ink']}")
            head.append("▌", HEX["accent"])
            head.append("   mention a person", HEX["dim"])
            listing.update(Text.assemble(Text("\n").join(rows)))
            keys = PICK_KEYS
        else:
            head.append("New person", f"b {HEX['green']}")
            head.append("  · for every board", HEX["dim"])
            keys = ADD_KEYS
        head.truncate(DROP_W)
        drop.query_one("#md-head", Static).update(head)
        listing.display = self._mention == "list"
        name.display = role.display = self._mention == "add"
        drop.query_one("#md-keys", Static).update(key_line(keys, DROP_W))
        drop.display = True
        off = self.query_one("#pinfo-f-notes", TextArea).cursor_screen_offset
        sw, sh = self.app.size
        x = max(0, min(off.x - len(self._q) - 1, sw - (DROP_W + 4)))
        y = off.y + 1 if off.y + 11 <= sh else max(0, off.y - 10)
        drop.styles.offset = (x, y)

    def _close_drop(self) -> None:
        self._mention = None
        self.query_one("#pinfo-mdrop", MentionDrop).display = False

    def _insert_mention(self, handle: str) -> None:
        notes = self.query_one("#pinfo-f-notes", TextArea)
        end = self._at + 1 + len(self._q)
        self._close_drop()
        if notes.document.get_line(self._row)[self._at:end] == "@" + self._q:
            notes.replace(f"@{handle} ", (self._row, self._at), (self._row, end))
        notes.focus()

    def action_drop_move(self, delta: int) -> None:
        if self._mention == "list" and self._opts:
            self._sel = max(0, min(len(self._opts) - 1, self._sel + delta))
            self._draw_drop()

    def action_drop_field(self) -> None:
        if self._mention != "add":
            self.focus_next()
            return
        name = self.query_one("#md-name", Input)
        (self.query_one("#md-role", Input) if name.has_focus else name).focus()

    def action_drop_pick(self) -> None:
        if self._people is None:
            return
        if self._mention == "add":
            name = self.query_one("#md-name", Input).value
            role = self.query_one("#md-role", Input).value
            try:
                person = self._people.add(name, role)
            except (OSError, ValueError) as err:
                self.notify(f"The person was not added: {err}", title="People",
                            severity="error", markup=False)
                return
            if self._on_directory_changed is not None:
                self._on_directory_changed()
            self._insert_mention(person.id)
            return
        if not self._opts:
            return
        kind, val = self._opts[self._sel]
        if kind == "p":
            self._insert_mention(val.id)
            return
        self._mention = "add"
        self.query_one("#md-name", Input).value = str(val)
        self.query_one("#md-role", Input).value = ""
        self._draw_drop()
        self.query_one("#md-role", Input).focus()

    # ---- clipboard paste, save & cancel ------------------------------------
    def action_paste_image(self) -> None:
        grabbed = grab_clipboard_image()
        if grabbed is None:
            self.notify("No image found in the clipboard.", severity="warning", markup=False)
            return
        added: list[str] = []
        if isinstance(grabbed, list):
            for p in grabbed:
                if Path(p).suffix.lower() in IMAGE_EXTS and os.path.isfile(p):
                    added.append(p)
            if not added:
                self.notify("Clipboard holds no image files.", severity="warning", markup=False)
                return
        else:
            dest = save_pil_image(self._board.image_dir(self._project.id), grabbed)
            added.append(str(dest))
        area = self.query_one("#pinfo-f-images", TextArea)
        existing = area.text.rstrip("\n")
        area.text = (existing + "\n" if existing else "") + "\n".join(added)
        self.notify(f"Added {len(added)} image{'' if len(added) == 1 else 's'}.", markup=False)

    def action_save(self) -> None:
        self._lift_pen()
        notes = self.query_one("#pinfo-f-notes", TextArea).text
        raw_urls = self.query_one("#pinfo-f-urls", TextArea).text.splitlines()
        urls = [v for v in (valid_url(ln.strip()) for ln in raw_urls) if v]
        raw_imgs = self.query_one("#pinfo-f-images", TextArea).text.splitlines()
        images = [ln.strip() for ln in raw_imgs if ln.strip()]
        self.dismiss({"notes": notes, "urls": urls, "images": images})

    def action_cancel(self) -> None:
        if self._mention == "add":
            self._mention = "list"
            self._draw_drop()
            self.query_one("#pinfo-f-notes", TextArea).focus()
        elif self._mention == "list":
            self._close_drop()
        else:
            self.dismiss(None)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "pinfo-save":
            self.action_save()
        elif bid == "pinfo-paste":
            self.action_paste_image()
        else:
            self.action_cancel()


# --------------------------------------------------------------------------- #
# Assisted Legacy Task Migration Confirmation Modal
# --------------------------------------------------------------------------- #
class MigrateInfoModal(ModalScreen[str | None]):
    """Confirm moving a task's notes, URLs, and images into Project Info."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel", priority=True, show=False),
        Binding("a", "archive", "Move & archive", priority=True, show=False),
        Binding("k", "keep", "Move & keep", priority=True, show=False),
    ]

    def __init__(self, board: Board, project: Project, task: Task):
        super().__init__()
        self._board = board
        self._project = project
        self._mig_task = task

    def compose(self) -> ComposeResult:
        t = self._mig_task
        p = self._project
        with Vertical(id="pinfo-mig-box"):
            yield Static(_mig_modal_header(p), id="pinfo-mig-head", markup=False)
            yield Static(_mig_modal_source(t), id="pinfo-mig-src", markup=False)
            with VerticalScroll(id="pinfo-mig-preview", can_focus=False):
                if t.notes.strip():
                    yield Static(notes_preview(t.notes, self._board.people), markup=False)
                if t.urls:
                    yield Static(_mig_modal_urls(t.urls), markup=False)
                if t.images:
                    yield Static(_mig_modal_images(t.images), markup=False)
            yield Static(_mig_modal_mode_note(p), id="pinfo-mig-note", markup=False)
            with Horizontal(id="pinfo-mig-btns"):
                yield Button("Move & archive task (a)", id="pinfo-mig-archive", variant="primary")
                yield Button("Move & keep task (k)", id="pinfo-mig-keep", variant="default")
                yield Button("Cancel (esc)", id="pinfo-mig-cancel", variant="default")
            yield Static(
                key_line([
                    ("a", "Move & archive (recommended)"),
                    ("k", "Move & keep"),
                    ("esc", "Cancel"),
                ]),
                id="pinfo-mig-keys",
                markup=False,
            )

    def action_archive(self) -> None:
        self.dismiss("archive")

    def action_keep(self) -> None:
        self.dismiss("keep")

    def action_cancel(self) -> None:
        self.dismiss(None)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "pinfo-mig-archive":
            self.action_archive()
        elif bid == "pinfo-mig-keep":
            self.action_keep()
        else:
            self.action_cancel()
