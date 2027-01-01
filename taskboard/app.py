"""The Textual application: view switching, selection, modals, one clock."""

from __future__ import annotations

import copy
import json
import math
import os
import stat
import time
import webbrowser
from functools import partial
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from typing import NamedTuple

from rich.style import Style
from rich.text import Text
from textual import events
from textual.actions import parse as parse_action
from textual.app import App, ComposeResult, SystemCommand
from textual.binding import Binding
from textual.color import Color
from textual.command import DiscoveryHit, Hit, Hits, Provider
from textual.containers import Grid, Horizontal, Vertical, VerticalScroll
from textual.keys import format_key
from textual.markup import escape as escape_markup, to_content
from textual.screen import ModalScreen, Screen
from textual.widgets import Input, Static

from . import dates, entries, history, models, report_html, report_deck, strip
from .dates import add_workdays
from .boards import (Registry, announce, file_state, move_task, name_for, open_elsewhere,
                     peek_board, renew, task_move_plan, withdraw)
from .boards import _key as board_key     # one spelling per board file (E5-B8-4)
from .people import PEOPLE_NAME, Directory
from .marks import MARKS_NAME, Directory as MarksDirectory
from .inbox import (INBOX_NAME, DumpTarget, Inbox, _title_row, append_entry_for,
                    append_note, attach_images, dump_note, entry_for,
                    is_divider, note_at, note_count, note_parts, note_task, prune_dumped,
                    undo_append, undo_dump, url_spans, wait_key, wait_of, wait_since_label,
                    wait_target, with_note, without_note)
from .suggest import bars, corpus, options, suggest, suggest_all
from .models import (AUTO_ARCHIVE_DAYS, IMAGE_EXTS, LINKS_MIGRATION, MILESTONES_MIGRATION,
                     _MAX_DATES, Board, Project, Task, _new_id, find_info_tasks,
                     migrate_task_to_project_info, project_stages,
                     archive_refusal, board_calendar, calendar_names, calendar_setting, chain_template, counter_mode, default_board_path, fold_text, grab_clipboard_image, grab_clipboard_text, is_open,
                     link_refusal,
                     milestone_candidates, milestones_marked, next_priority, parse_iso,
                     present_order, set_present_order,
                     normalise_stages, normalise_tags, project_tags,
                     ready_messages, run_link_migration, run_milestone_offer,
                     set_milestone, staged_calendar, stash_clipboard_text, strip_controls, templates, waiting_ids,
                     clean_strings,
                     CASCADE_MODES, apply_plan, plan_move, resolve_mode, restore,
                     snapshot, stamp, task_calendar, task_stage)
from .modals import (BoardForm, ContextMenu, PersonForm, SearchPrompt, ClockModal, GanttLinkMode, InkArea, INK_MAX_LINE, LinkPicker, ConfirmModal,
                     HelpModal, ImageViewer, MarkForm, MilestoneOffer, MoveConfirm, MoveProjectTarget, MoveTarget,
                     PhaseEditor, ProjectModal,
                     PresentHiddenPicker, PresentKeys, ProjectPicker, ReportExport, StandupModal,
                     TagPicker, TaskDetails, TaskModal,
                     TeamIdentityPicker,
                     TemplateEditor, TemplatePicker, TextPrompt, QUIT_CONFIRM, quit_question,
                     _byte_offsets, ink_highlights)
from .lens import (LensBoard, _read_board_path, compose, lens_label, origin,
                   sources, tag_notices, tag_rows)
from .keymap import (KEYMAP, KEY_STYLE, KeyBar, app_bindings, clean_query, help_line, key_line,
                     palette_rows, palette_tier, present_bindings, refuse_screen, refuse_view,
                     title_tier)
from .plan_view import (PlanView, REFUSE_HAS_STAGES, REFUSE_NO_PROJECT, REFUSE_NOT_KANBAN,
                        NOTICE_TITLE as PLAN_TITLE, _plural)
from .postmortem_view import (COPY as PM_COPY, NOTICE_TITLE as PM_TITLE, PostmortemView,
                              compile_for, palette_own)
from .project_info_view import (DRAWER_WIDE_MIN, DRAWER_W_MID, DRAWER_W_WIDE,
                                PALETTE_MOVE_INFO_TITLE, MigrateInfoModal,
                                ProjectInfoDrawer, ProjectInfoEditModal)
PINFO_TITLE = "Project info"
from .ribbon import (Counter, Ribbon, StatusLine, StatusRow, format_counter,
                     outcome_room)
from .tray import (PANEL_SIDE_MIN, LiveGroups, Notice, NoticeLine, Target, Tray,
                   TrayPanel, kept_text, live_groups, source_of, start_toast_row,
                   toast_room, toast_row)
from .team_sync import (TEAM_FILENAME, TeamState, _read_json, clean_roster,
                        probe_setup_health)
from .views import (HEX, _plain_line, ago, added_order, added_rows, agenda_buckets, all_agenda,
                    board_chip_text, board_hex, first_created, render_added_list,
                    board_summary, home_card, home_keys, render_all_agenda,
                    people_by_urgency, person_items, render_people_directory,
                    home_missing, home_title, present_deck_boards,
                    clip, filtered_board, focus_tasks, gantt_group_key, group_key,
                    gantt_plan, gantt_lane, nav_model, present_name, present_project_id,
                    present_hidden, present_hidden_rows, present_stop_order, present_tasks_m,
                    render_present, present_entries_data,
                    render_present_all, render_view, PresentAll,
                    PRESENT_MIN_WIDTH, PRESENT_RAIL_MIN, PRESENT_SCREEN_VIEWS,
                    sort_by_due, fit, vis, valid_url, _md,
                    milestone_mark, render_marks, stage_order, hit_at,
                    GanttAxis, gantt_drag_mode, gantt_drag_delta, kanban_col_at,
                    _stage_scope as views_stage_scope)


# The app's ONE shared clock. Every animated surface counts in these ticks, so
# the ambient's cycle length is this times the number of phases it rotates
# through — which is why the motion laws read it instead of assuming it.
TICK_SECONDS = 1.0

# The frozen tick value every board render is fed (R-A1-1): the renderers keep
# their `tick` parameter, but the app no longer passes the advancing counter, so
# the gantt flow packet and the lanes today-rule rest on their tick-0 glyph.
_RENDER_TICK = 0

# Written into board.json the first time the renumbering notice is shown, so it
# is shown exactly once per board rather than at every launch.
RENUMBER_NOTICE_KEY = "seen_view_renumber_2026_07"

# every action the key seat binds — the main screen's keys (the home blocks them)
SEAT_ACTIONS = frozenset(k.action.split("(")[0] for k in KEYMAP)

VIEW_ORDER = ["swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap",
              "flow", "standup", "people", "setup"]
VIEW_KEYS = {"1": "swimlanes", "2": "agenda", "3": "gantt", "4": "kanban",
             "5": "focus", "6": "chainmap", "7": "flow", "8": "standup",
             "9": "people", "0": "setup"}


class BoardView(Static, can_focus=True):
    """The main board surface; re-renders the active view whenever it resizes."""

    # The idle floor: no link tracking repaint on hover, no drag selection
    # (HLR-5005, HLR-5006). The board will own drags in batch 5 (A14).
    auto_links = False
    ALLOW_SELECT = False

    def on_resize(self, event: events.Resize) -> None:
        self.app.refresh_view()

    def on_mouse_down(self, event: events.MouseDown) -> None:
        if (isinstance(event.button, bool) or not isinstance(event.button, int)
                or isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            return
        if self.app._drag is not None:
            self.app._drag_cancel()
        self.app._suppress_click = False
        if event.button == 1 and self.app._board_drag_start(event.x, event.y):
            self.capture_mouse()
            event.stop()

    def on_click(self, event: events.Click) -> None:
        if (isinstance(event.button, bool) or not isinstance(event.button, int)
                or isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            return
        if self.app._drag is not None:
            event.stop()
            return
        if event.button == 1:
            if self.app._consume_suppressed_click():
                event.stop()
                return
            if self.app._board_click(event.x, event.y, chain=event.chain):
                event.stop()
        elif event.button == 3:
            if (isinstance(event.screen_x, bool) or isinstance(event.screen_y, bool)
                    or not isinstance(event.screen_x, int) or not isinstance(event.screen_y, int)):
                return
            if self.app._board_context_menu(event.x, event.y, event.screen_x, event.screen_y):
                event.stop()

    def on_mouse_move(self, event: events.MouseMove) -> None:
        if (isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            return
        if self.app._drag is not None:
            mx, my = event.x, event.y
            if self.app._drag.get("kind") == "kanban":
                vps = self.app.query("#viewport")
                if vps and (isinstance(event.screen_x, bool) or isinstance(event.screen_y, bool)
                            or not isinstance(event.screen_x, int) or not isinstance(event.screen_y, int)
                            or not vps.first().region.contains(event.screen_x, event.screen_y)):
                    mx, my = -1, -1
            self.app._board_drag_move(mx, my)
            event.stop()
            return
        self.app._board_hover(event.x, event.y)

    def on_mouse_up(self, event: events.MouseUp) -> None:
        if self.app._drag is None:
            return
        if isinstance(event.button, bool) or event.button not in (0, 1):
            return
        self.release_mouse()
        if (isinstance(event.x, bool) or isinstance(event.y, bool)
                or not isinstance(event.x, int) or not isinstance(event.y, int)):
            self.app._drag_cancel()
            event.stop()
            return
        mx, my = event.x, event.y
        if self.app._drag.get("kind") == "kanban":
            vps = self.app.query("#viewport")
            if vps and (isinstance(event.screen_x, bool) or isinstance(event.screen_y, bool)
                        or not isinstance(event.screen_x, int) or not isinstance(event.screen_y, int)
                        or not vps.first().region.contains(event.screen_x, event.screen_y)):
                mx, my = -1, -1
        self.app._board_drag_end(mx, my)
        event.stop()

    def on_mouse_release(self, _event: events.MouseRelease) -> None:
        if self.app._drag is not None:
            self.app._drag_cancel()

    def on_leave(self, _event: events.Leave) -> None:
        if self.app._drag is None:
            self.app._board_hover_clear()


class Viewport(VerticalScroll):
    """`#viewport`, the board's scroll surface. `refresh_view` renders the view
    for THIS widget's height, but `#board` is `height: auto`, so a change of the
    viewport's height alone resizes no `BoardView` and re-renders nothing: the
    when/add strip closing left its rows blank under the board until the next
    repaint (batch-end R-BE-2, LLR-5652.4). Re-render when the height changes —
    not on a scroll-size change, which every taller or shorter render makes."""

    _height: int | None = None

    def on_resize(self, event: events.Resize) -> None:
        height, self._height = self._height, event.size.height
        if height is not None and height != event.size.height:
            self.app.refresh_view()

    def on_mouse_scroll_up(self, event: events.MouseScrollUp) -> None:
        if self.app._board_wheel(-1):
            event.stop()
            event.prevent_default()

    def on_mouse_scroll_down(self, event: events.MouseScrollDown) -> None:
        if self.app._board_wheel(1):
            event.stop()
            event.prevent_default()


def binding_map(screen, shown: bool | None = None) -> list[tuple[str, str, Binding]]:
    """Every binding that ACTUALLY fires on `screen`, one row per action.

    Derived from `active_bindings`, never from a BINDINGS list: a hand-written
    hint drifts the moment a binding moves, and a static list cannot know what
    `check_action` dropped or which screen shadows which key. `format_key` is
    Textual's own name->glyph table (question_mark -> `?`, escape -> `esc`).

    Aliases are kept, not dropped: a binding written `d,delete` prints as
    `d/del`. A working key indicated nowhere is the defect this exists to
    prevent — and a collapsed hint prints only the FIRST key of such a binding.
    """
    keys: dict[tuple[str, str], list[str]] = {}
    firsts: dict[tuple[str, str], Binding] = {}
    for key, ab in screen.active_bindings.items():
        b = ab.binding
        if not ab.enabled or (shown is not None and b.show is not shown):
            continue
        ident = (b.action, b.description)
        keys.setdefault(ident, []).append(key)
        firsts.setdefault(ident, b)
    out = []
    for ident, ks in keys.items():
        b = firsts[ident]
        out.append((b.key_display or "/".join(format_key(k) for k in ks),
                    b.description, b))
    return out


class HelpScreen(ModalScreen[None]):
    """The `?` tier: the FULL keymap of the surface behind this one.

    The key bar can only afford the primaries; everything it drops is
    indicated here, `show=False` bindings included — the motion keys, the
    aliases, `ctrl+q`. The bar is allowed to carry less only because this
    carries everything.
    """

    BINDINGS = [Binding("escape,question_mark,q", "dismiss", "Close",
                        key_display="esc/?/q")]

    DEFAULT_CSS = """
    HelpScreen { align: center middle; }
    #help-box {
        max-width: 98%; height: auto; max-height: 90%;
        padding: 1 2; background: #0d1219; border: round #334154;
    }
    """

    def __init__(self, shown: list[tuple[str, str]],
                 hidden: list[tuple[str, str]]) -> None:
        super().__init__()
        self.sections = [("ON THIS SCREEN", shown), ("MORE KEYS", hidden)]

    def compose(self) -> ComposeResult:
        pairs = [p for _, sec in self.sections for p in sec]
        kw = max((len(k) for k, _ in pairs), default=1)
        dw = max((len(d) for _, d in pairs), default=1)   # never truncated:
        w = kw + dw + 1                                   # a clipped word lies
        cells: list[tuple[str, str, str]] = []            # (plain, markup, sect)
        for title, sec in self.sections:
            if not sec:
                continue
            cells.append((title, f"[#8b98a5]{title}[/]", ""))
            cells += [(f"{k:<{kw}} {d}",
                       f"[b #e6edf7]{k:<{kw}}[/] [#c8d3de]{d}[/]", title)
                      for k, d in sec]
            cells.append(("", "", ""))
        # TWO COLUMNS, balanced by LINES: one column of the full map is ~36
        # rows on a 30-row screen, and the rows that scrolled off the bottom
        # were exactly the hidden keys — the defect again, one layer down. The
        # split may land inside a section, so the heading is repeated: a
        # keymap running on under someone else's title is a new lie.
        if 2 * w + 9 <= self.app.size.width:
            half = (len(cells) + 1) // 2
            for j in range(max(0, half - 2), min(len(cells), half + 3)):
                if not cells[j][0] and not cells[j][2]:   # a section boundary
                    half = j + 1                          # near the balance
                    break                                 # point: snap to it
            left, right = cells[:half], cells[half:]
            if right and right[0][2]:
                head = f"{right[0][2]} (cont.)"
                right.insert(0, (head, f"[#8b98a5]{head}[/]", ""))
        else:
            left, right = cells, []
        left += [("", "", "")] * (len(right) - len(left))
        right += [("", "", "")] * (len(left) - len(right))
        # this screen's own hint, derived like every other legend here. It rides
        # ON the title: as its own bottom row it was the line the map's height
        # pushed off the screen, i.e. the way out was the thing that got clipped
        hint = " · ".join(f"{d} {t.lower()}"
                          for d, t, _ in binding_map(self, shown=True))
        plain = [f"KEYS   {hint}", ""]
        rows = [f"[b #e6edf7]KEYS[/]   [#8b98a5]{hint}[/]", ""]
        for (lp, lm, _), (rp, rm, _) in zip(left, right):
            plain.append(f"{lp:<{w}}   {rp}".rstrip())
            rows.append(f"{lm}{' ' * (w - len(lp))}   {rm}".rstrip())
        while rows and not rows[-1]:      # trailing section gaps cost rows the
            rows.pop()                    # box does not have on a 30-row screen
            plain.pop()
        # a scrollable container does not size to its content: measure the map
        # (the widest PLAIN row) and give the box that width, or the border
        # closes on an empty 4-column box. +8 = padding, border, and the
        # scrollbar gutter — without it the last column wraps.
        box = VerticalScroll(Static("\n".join(rows)), id="help-box")
        box.styles.width = max(len(p) for p in plain) + 8
        yield box

    def on_mount(self) -> None:
        # focus the box so that when the map IS taller than the screen (narrow
        # widths fall back to one column) the arrows and pgdn can reach its
        # tail — an unreachable row is an unindicated key
        self.query_one("#help-box").focus()


class PresentScreen(ModalScreen[None]):
    """`R` — the presentation, in three views: `gantt` (batch 2026-10-18-batch-01),
    the date ruler and the project's gantt field on top, the brief one-liners
    below, a `⟦━⟧` cursor across them whose task's notes expand; `split`, the
    same field on top and every shown open task's notes below at once; and `all`
    (batch 2026-10-19-batch-01), every shown project on one ruler beside a rail
    that lists every project (`render_present_all`). `R` always opens on `gantt`
    (the view is not remembered); `1` / `2` / `3` pick a view, `tab` /
    `shift+tab` cycle them, `pgdn` / `pgup` scroll the split view's notes.
    Views 1/2 share one cursor and one project's hidden tasks; view 3 has its
    own cursor over project headers and tasks (on the rail, or on the timeline:
    `←`/`→` switch where the rail is drawn), handed over both ways.
    `x` writes the HTML deck of what the presentation shows to the board's
    `reports/` folder and `o` opens it for 10 s, `esc`/`q` leave. The
    presentation writes only the "show in presentation" flags (a task's, and in
    view 3 a project's) and the projects' presentation order: `space` hides the
    cursor's row, `a` shows everything hidden, `shift+↑/↓` move a project in
    view 3, `u` opens the list of hidden items — each change saved at once.
    The keys and the hidden count ride the hint row only — the frame is what
    the room sees. With a board chip (batch 2026-10-20-batch-03)
    the hint row opens with it; `?` lists every key (`PresentKeys`); `K`/`J` reorder
    beside `shift+↑/↓`. `e`/`E` show or hide the entries — the LOG block of every
    view and the deck's `Entries` — for this presentation only (batch
    2026-12-17-batch-03)."""

    # GENERATED from the presentation's seat (batch 2026-10-20-batch-03): every key
    # priority, so the screen's own `a`/`u`/`1`-`3` beat the app's; the app's
    # priority `tab` is released while a modal is open (`TaskboardApp.check_action`)
    BINDINGS = present_bindings()

    DEFAULT_CSS = """
    PresentScreen {
        align: center middle;
        background: #0d1117;
    }
    #present-frame {
        width: 100%;
        height: 1fr;
        padding: 0;
    }
    #present-hint {
        width: 100%;
        height: 1;
        color: #8b98a5;
        padding: 0 1;
    }
    """

    def __init__(self, board: Board, project_id: str, project_name: str | None,
                 cursor_id: str | None):
        super().__init__()
        self._board = board
        self._project_id = project_id
        self._project_name = project_name
        self._today = date.today()
        self._cursor_id = cursor_id
        self._view = 0           # R always opens on the gantt view
        self._scroll = 0
        self._all_cur: tuple[str, str] | None = None   # view 3: ("proj" | "task", id)
        self._folded: set[str] = set()                  # view 3, this presentation only
        self._rail = False                              # view 3: the rail has the focus
        self._entries = True        # `e`/`E`: the entries shown, this presentation only

    def compose(self) -> ComposeResult:
        with Vertical(id="present"):
            yield Static(id="present-frame")
            yield Static(id="present-hint")

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, event: events.Resize) -> None:
        self._scroll = 0                 # the pages are cut for the old size
        self._paint()

    def _frame_height(self) -> int:
        return max(1, (self.size.height or 0) - 1)

    def _all(self) -> bool:
        return PRESENT_SCREEN_VIEWS[self._view] == "all"

    def _on_rail(self) -> bool:
        return self._rail and (self.size.width or 0) >= PRESENT_RAIL_MIN

    def _render_all(self) -> PresentAll:
        return render_present_all(self._board, self._all_cur, self._today,
                                  self.size.width or 0, self._frame_height(),
                                  frozenset(self._folded), self._on_rail(),
                                  entries=self._entries)

    def _frame_text(self, scroll: int | None = None) -> Text:
        """The current view's frame at the panel's size — what is painted."""
        if self._all():
            return self._render_all().frame
        return render_present(self._board, self._project_id, self._cursor_id,
                              self._today, self.size.width or 0, self._frame_height(),
                              PRESENT_SCREEN_VIEWS[self._view],
                              self._scroll if scroll is None else scroll,
                              entries=self._entries)

    def _paint(self) -> None:
        if self._all() and not self._narrow():
            if not self._on_rail():
                self._all_cur = self._render_all().cursor      # the cursor as drawn
            elif self._all_cur is not None and self._all_cur[0] == "task":
                # the rail's stops are projects: a task cursor (moved on the
                # timeline while the screen was under 100 columns) becomes its project
                proj = self._cursor_project()
                self._all_cur = ("proj", proj.id) if proj else None
        self.query_one("#present-frame", Static).update(self._frame_text())
        self.query_one("#present-hint", Static).update(self._hint(self.size.width or 0))

    def _narrow(self) -> bool:
        """Below `PRESENT_MIN_WIDTH` the frame shows only how wide it must be:
        no key but `esc`/`q` acts there, since nothing would show what it did."""
        return (self.size.width or 0) < PRESENT_MIN_WIDTH

    def _lens_refusal(self, verb: str) -> bool:
        """A presentation curation key on a lens is refused: the lens is
        read-only curation here (R-E5-3, LLR-5635.5). Returns True when refused."""
        if not isinstance(self._board, LensBoard):
            return False
        title_fn = getattr(self.app, "_lens_title", None)
        title = title_fn() if callable(title_fn) else "Present"
        self.app.notify(
            f"{verb} works on one board — esc leaves the lens first.",
            title=title, severity="warning", markup=False)
        return True

    def _hidden_count(self) -> int:
        """What `u` would list as hidden: the project's hidden tasks (views 1/2);
        the hidden projects and every visible project's hidden tasks (view 3)."""
        if not self._all():
            return len(present_hidden(self._board, self._project_id))
        return sum(1 for p in present_order(self._board) if not p.show_in_present) + sum(
            len(present_hidden(self._board, p.id)) for p in present_order(self._board))

    def _hint(self, w: int) -> Text:
        """The keys, under the frame: the board's chip when it has one (batch
        2026-10-20-batch-03), the view switch (the current view bright), then the
        moves, then `u` and the hidden count, then `? keys` — never painted in the
        frame. The first wording that fits, longest first; below
        `PRESENT_MIN_WIDTH` only `esc leave` and the count; whatever is left over
        is cut with a visible `…`."""
        room = w - 2
        if room <= 0:
            return Text()
        hidden = self._hidden_count()
        chip = board_chip_text(self._board.label)
        if w >= PRESENT_MIN_WIDTH and chip.cell_len:
            # the screen's width decides narrow and the rail; the chip only takes room
            # (code review CR-1, CR-2), and leaves the keys at least `…  ? keys`
            if chip.cell_len > room - 9:
                chip.truncate(room - 9, overflow="ellipsis")
            return Text.assemble(chip, self._keys_hint(w, hidden, room - chip.cell_len))
        return self._keys_hint(w, hidden, room)

    def _keys_hint(self, w: int, hidden: int, room: int) -> Text:
        """The hint after the chip: `w` the screen's width, `room` the cells it has."""
        if w < PRESENT_MIN_WIDTH:
            hint = Text("esc leave" + (f" · {hidden} hidden" if hidden else ""),
                        style="#8b98a5")
            hint.truncate(room, overflow="ellipsis")
            return hint
        tail = f" · u {hidden} hidden" if hidden else ""
        if self._all() and w >= PRESENT_RAIL_MIN:
            wordings = (
                ("  ", "⇥ next · ↑↓ move · ←→ rail/timeline · ␣ hide · ⇧↑↓/K J reorder"
                       " · enter fold · a show all · e entries · x export · esc leave"),
                ("  ", "⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all"
                       " · e entries · x · esc"),
                (" ", "⇥ ↑↓ ←→ ␣ K J enter a e x esc"),
                (" ", "esc"),
            )
        elif self._all():
            wordings = (
                ("  ", "⇥ next · ←→ ↑↓ move · ␣ hide · ⇧↑↓/K J reorder · enter fold"
                       " · a show all · e entries · x export · esc leave"),
                ("  ", "⇥ · ←→ ↑↓ · ␣ hide · K J order · enter fold · a all"
                       " · e entries · x · esc"),
                (" ", "⇥ ←→ ↑↓ ␣ K J enter a e x esc"),
                (" ", "esc"),
            )
        else:
            split = PRESENT_SCREEN_VIEWS[self._view] == "split"
            wordings = (
                ("  ", ("pgdn notes · " if split else "")
                 + "⇥ next · ←→ ↑↓ move · ␣ hide · a show all · e entries · x export · esc leave"),
                ("  ", ("pgdn · " if split else "")
                 + "⇥ next · ←→ ↑↓ · ␣ hide · a show all · e entries · x export · esc"),
                (" ", ("pgdn · " if split else "")
                 + "⇥ · ←→ · ␣ hide · a all · e entries · x export · esc"),
                (" ", ("pgdn " if split else "") + "⇥ ←→ ␣ e x esc"),
                (" ", "esc"),
            )
        help_ = "  ? keys"              # `?` opens every key (batch 2026-10-20-batch-03)
        for gap, keys in wordings:
            names = sum(vis(f"{i + 1} {n}{gap}") for i, n in enumerate(PRESENT_SCREEN_VIEWS))
            if names + vis(keys + tail + help_) <= room:
                break
        hint = Text()
        for i, name in enumerate(PRESENT_SCREEN_VIEWS):
            hint.append(f"{i + 1} {name}", style="bold #e6edf7" if i == self._view else "#5b6675")
            hint.append(gap)
        hint.append(keys + tail, style="#8b98a5")
        cut = room - vis(help_)
        hint.truncate(max(0, cut), overflow="ellipsis")
        hint.append("  ")
        hint.append("?", style="bold #e6edf7")
        hint.append(" keys", style="#8b98a5")
        return hint

    def _shown_ids(self) -> list[str]:
        """The cursor's stops in views 1/2: the stop order, read live (a flag
        change moves them)."""
        return [t.id for t in present_stop_order(present_tasks_m(self._board, self._project_id)[0])]

    def _cursor(self, ids: list[str]) -> str | None:
        """The task the frame draws the cursor on — the renderer's own rule."""
        return self._cursor_id if self._cursor_id in ids else (ids[0] if ids else None)

    def _stops(self) -> list:
        """View 3's stops: the rail's projects, or the timeline's drawn rows."""
        r = self._render_all()
        return r.rail_stops if self._on_rail() else r.stops

    def _cursor_project(self) -> Project | None:
        if self._all_cur is None:
            return None
        kind, oid = self._all_cur
        if kind == "proj":
            return self._board.project_by_id(oid)
        task = self._board.task_by_id(oid)
        return self._board.project_by_id(task.project_id) if task else None

    def action_move(self, delta: int) -> None:
        if self._narrow():
            return
        if self._all():
            stops = self._stops()
            if not stops:
                return
            i = stops.index(self._all_cur) if self._all_cur in stops else 0
            self._all_cur = stops[max(0, min(len(stops) - 1, i + delta))]
            self._paint()
            return
        ids = self._shown_ids()
        cur = self._cursor(ids)
        if cur is None:
            return
        self._cursor_id = ids[max(0, min(len(ids) - 1, ids.index(cur) + delta))]
        self._scroll = 0
        self._paint()

    def action_side(self, delta: int) -> None:
        """`←`/`→` — in view 3 where the rail is drawn, the focus to the rail /
        the timeline (a task cursor becomes its project on the rail); anywhere
        else, a move."""
        if not (self._all() and (self.size.width or 0) >= PRESENT_RAIL_MIN) or self._narrow():
            self.action_move(delta)
            return
        self._rail = delta < 0
        if self._rail and self._all_cur and self._all_cur[0] == "task":
            proj = self._cursor_project()
            self._all_cur = ("proj", proj.id) if proj else None
        self._paint()

    def action_view(self, index: int) -> None:
        """`1` / `2` / `3` — show that view, its notes scrolled back to the top.
        Leaving view 3 shows its cursor's project (and task) in views 1/2;
        entering it puts its cursor on the current project — on the rail where
        the rail is drawn, else on the cursor task's row or its project's header."""
        if self._narrow():
            return
        leaving = self._all() and PRESENT_SCREEN_VIEWS[index] != "all"
        entering = not self._all() and PRESENT_SCREEN_VIEWS[index] == "all"
        if leaving and self._all_cur is not None:
            proj = self._cursor_project()
            if proj is not None:
                self._project_id, self._project_name = proj.id, proj.name
                self._cursor_id = self._all_cur[1] if self._all_cur[0] == "task" else None
        if entering:
            self._rail = (self.size.width or 0) >= PRESENT_RAIL_MIN
            task = self._board.task_by_id(self._cursor_id)
            self._all_cur = (("task", task.id)
                             if task is not None and not self._rail
                             and task.project_id == self._project_id
                             else ("proj", self._project_id))
        self._view, self._scroll = index, 0
        self._paint()

    def action_cycle(self, delta: int) -> None:
        """`tab` / `shift+tab` — the next / previous view, wrapping."""
        self.action_view((self._view + delta) % len(PRESENT_SCREEN_VIEWS))

    def action_scroll(self, delta: int) -> None:
        """`pgdn` / `pgup` — the split view's notes one page down / up; a page
        that would paint the same frame (nothing left below) is not taken, so
        `pgup` answers at once."""
        if self._narrow():
            return
        if PRESENT_SCREEN_VIEWS[self._view] != "split":
            return
        new = max(0, self._scroll + delta)
        if new == self._scroll:
            return
        if delta > 0 and self._frame_text(new).plain == self._frame_text().plain:
            return
        self._scroll = new
        self._paint()

    def action_hide(self) -> None:
        """`space` — leave the cursor's row out of the presentation; the cursor
        moves to the next row (the previous one at the end). On view 3's rail it
        toggles the cursor project, the cursor staying on it."""
        if self._narrow():
            return
        if self._lens_refusal("Hide"):
            return
        if self._all():
            self._hide_all()
            return
        ids = self._shown_ids()
        cur = self._cursor(ids)
        if cur is None:
            return
        i = ids.index(cur)
        task = self._board.task_by_id(cur)
        if task is None:
            return
        task.show_in_present = False
        self._board.save()
        rest = ids[:i] + ids[i + 1:]
        self._cursor_id = rest[min(i, len(rest) - 1)] if rest else None
        self._scroll = 0
        self._paint()

    def action_entries(self) -> None:
        """`e` / `E` — show or hide the entries (the LOG block, and the deck `x`
        writes) in every view of this presentation; the split view's notes back
        to the top. Presentation state only: no board field, no save
        (batch 2026-12-17-batch-03, LLR-5734.1-.2)."""
        if self._narrow():
            return
        self._entries = not self._entries
        self._scroll = 0
        self._paint()

    def _hide_all(self) -> None:
        if self._lens_refusal("Hide"):
            return
        if self._all_cur is None:
            return
        kind, oid = self._all_cur
        if self._on_rail():
            proj = self._board.project_by_id(oid)
            if proj is None:
                return
            proj.show_in_present = not proj.show_in_present
            self._board.save()
            self._paint()
            return
        stops = self._stops()
        if self._all_cur not in stops:
            return
        i = stops.index(self._all_cur)
        item = self._board.project_by_id(oid) if kind == "proj" else self._board.task_by_id(oid)
        if item is None:
            return
        item.show_in_present = False
        self._board.save()
        after = self._render_all().stops
        rest = ([s for s in stops[i + 1:] if s in after]
                + [s for s in reversed(stops[:i]) if s in after])
        self._all_cur = rest[0] if rest else None
        self._paint()

    def action_show_all(self) -> None:
        """`a` — every hidden task back in the presentation (view 3: every hidden
        project and every visible project's hidden tasks, said in a notice);
        nothing hidden, nothing written."""
        if self._narrow():
            return
        if self._lens_refusal("Show all"):
            return
        if self._all():
            projects = [p for p in present_order(self._board) if not p.show_in_present]
            tasks = [t for p in present_order(self._board)
                     for t in present_hidden(self._board, p.id)]
            if not projects and not tasks:
                return
            for item in projects + tasks:
                item.show_in_present = True
            self._board.save()
            n, m = len(projects), len(tasks)
            self.app.notify(f"Shown again: {n} project{'' if n == 1 else 's'} + "
                            f"{m} task{'' if m == 1 else 's'}",
                            title="Present", timeout=6, markup=False)
            self._paint()
            return
        hidden = present_hidden(self._board, self._project_id)
        if not hidden:
            return
        for t in hidden:
            t.show_in_present = True
        self._board.save()
        self._cursor_id = self._cursor(self._shown_ids())
        self._scroll = 0
        self._paint()

    def action_reorder(self, delta: int) -> None:
        """`shift+↑` / `shift+↓` — view 3 only: the cursor's project one place up /
        down in the presentation order (among every project on the rail, among
        the shown on the timeline), every visible project's place renumbered;
        nothing at either end. In a lens every curation key is refused
        (R-E5-3, LLR-5635.5)."""
        if self._narrow():
            return
        if self._lens_refusal("Presentation order"):
            return
        if not self._all():
            return
        proj = self._cursor_project()
        if proj is None:
            return
        order = present_order(self._board)
        ids = [p.id for p in order]
        i = ids.index(proj.id)
        if self._on_rail():
            j = i + delta
        else:
            shown = [k for k, p in enumerate(order) if p.show_in_present]
            k = shown.index(i) + delta
            j = shown[k] if 0 <= k < len(shown) else -1
        if not 0 <= j < len(ids):
            return
        ids.insert(j, ids.pop(i))
        set_present_order(self._board, ids)
        self._board.save()
        self._paint()

    def action_fold(self) -> None:
        """`enter` — view 3 only: fold or unfold the cursor's project (for this
        presentation); nothing on a task."""
        if self._narrow() or not self._all() or self._all_cur is None:
            return
        if self._all_cur[0] != "proj":
            return
        self._folded.symmetric_difference_update({self._all_cur[1]})
        self._paint()

    def action_keys(self) -> None:
        """`?` — every key of the presentation (`PresentKeys`), the view's own bright."""
        if self._narrow():
            return
        self.app.push_screen(PresentKeys(PRESENT_SCREEN_VIEWS[self._view]))

    def action_hidden_picker(self) -> None:
        """`u` — the list of hidden items (`PresentHiddenPicker`); the frame
        repaints when it closes."""
        if self._narrow():
            return
        if self._lens_refusal("Hidden list"):
            return
        rows = present_hidden_rows(self._board, self._project_id, self._all())
        self.app.push_screen(PresentHiddenPicker(self._board, rows), lambda _: self._paint())

    def _deck_lane(self) -> tuple[str | None, str, str, Board]:
        """The presented board as `report_html.extract` names it — the lane
        `board_lanes` gives the open board, without reading any other board's
        file. A registry board keeps its id, name and colour; an unlisted one
        (`--open`) is keyed None and named by its label."""
        board_id = self.app.board_id
        if board_id is not None:
            entry = self.app.registry.get(board_id)
            if entry is not None:
                return (entry.id, entry.name, entry.color, self._board)
        label = self._board.label or ("this board", "pink")
        return (None, label[0], label[1], self._board)

    def action_export(self) -> None:
        if self._narrow():
            self.app.notify(f"Widen the terminal to {PRESENT_MIN_WIDTH}+ columns to export",
                            title="Present", severity="warning", timeout=6, markup=False)
            return
        lane = self._deck_lane()
        pid = None if self._all() else self._project_id
        boards = present_deck_boards(lane, pid)   # read at this press: never cached on self
        if self._view < 2:
            out_lane = boards[0] if boards else None
            project = (out_lane[3].projects[0]
                       if out_lane is not None and out_lane[3].projects else None)
            lane_id = out_lane[0] if out_lane is not None else None
            key = (None if project is None
                   else f"{lane_id if lane_id is not None else '#0'}:{project.id}")
            project_name = None if project is None else (
                self._project_name if self._board.project_by_id(pid) is not None else project.name)
        else:
            key = project_name = None
        today = date.today()
        d = report_html.extract(boards, self.app.people.people, self.app.marks.marks,
                                today, project=key, postmortem=False)   # the deck: no part
        if self._entries:
            # the scope's entries under the keys `extract` gives the projects
            # (`<board key>:<project id>`): the projects of the same proxy lanes,
            # their rows read through the presented board, which still holds the
            # tasks the proxy drops, so no entry of a hidden task is attached
            # (LLR-4502.1 as amended); hidden: no entry data at all (LLR-5737.1-.3)
            log = {}
            for pos, (bid, _name, _colour, proxy) in enumerate(boards):
                bkey = bid if bid is not None else f"#{pos}"
                ids = tuple(p.id for p in proxy.projects)
                for pid, rows in present_entries_data(self._board, ids, today).items():
                    if rows:
                        log[f"{bkey}:{pid}"] = rows
            d["entries"] = log
        folder = Path(self._board.path).parent / "reports"
        path = folder / present_name(project_name, today)

        def write() -> list[Path]:
            folder.mkdir(parents=True, exist_ok=True)
            path.write_text(report_deck.render(d), encoding="utf-8")
            return [path]

        written = self.app._write_report(write, folder)
        self.app._report_offer = (written, self.app._report_clock() + 10) if written is not None else None

    def action_open_export(self) -> None:
        """`o` — open the last export while its toast is up (10 s): the app's
        shared single-use offer, made by `H`'s and by `x`'s write toast and
        consumed here. Nothing when no offer is live; never raises"""
        offer = self.app._report_offer
        self.app._report_offer = None
        if offer is not None and self.app._report_clock() < offer[1]:
            self.app._open_report(offer[0])

    def action_close(self) -> None:
        self.dismiss(None)


class BoardCard(Static):
    """One board on the home."""


class BoardsHome(Screen[None]):
    """The home (batch 2026-10-20-batch-01, HLR-2204; variant C of the
    multi-board round): every active board as a card — its pressure at a glance
    — and the door to open one. Shown at start when more than one board is
    active, and on `B`. Each board is read once, when the home opens."""

    BINDINGS = [Binding("escape", "back", "", priority=True),
                Binding("left,h", "move(-1)", "", priority=True, show=False),
                Binding("right,l", "move(1)", "", priority=True, show=False),
                Binding("up,k", "move(-2)", "", priority=True, show=False),
                Binding("down,j", "move(2)", "", priority=True, show=False),
                Binding("enter", "open", "", priority=True, show=False),
                Binding("n", "new", "", show=False),
                Binding("e", "edit", "", show=False),
                Binding("x", "archive", "", show=False),
                Binding("q", "quit_app", "", show=False)]
    DEFAULT_CSS = """
    BoardsHome { background: #0d1117; }
    #home-title { height: 1; padding: 0 1; }
    #home-scroll { height: 1fr; scrollbar-size: 1 1; }
    #home-grid { grid-size: 2; grid-gutter: 1 2; height: auto; padding: 1 1 0 1; }
    BoardCard { height: auto; padding: 0 1; border-title-style: bold;
                border-subtitle-color: #5b6675; }
    #home-keys { dock: bottom; height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self) -> None:
        super().__init__()
        self.cursor = 0
        self.entries: list = []
        self.boards: dict = {}

    def compose(self) -> ComposeResult:
        self._load()
        self.cursor = next((i for i, e in enumerate(self.entries)
                            if e.id == self.app.board_id), 0)
        yield Static(id="home-title")
        with VerticalScroll(id="home-scroll"):
            with Grid(id="home-grid"):
                for i in range(len(self.entries)):
                    yield BoardCard(id=f"card-{i}")
        yield Static(id="home-keys")

    def on_mount(self) -> None:
        self._paint()

    def _load(self) -> None:
        """Every active board, read once: the open one is the app's own (the
        real open board behind a lens, never the lens — LLR-5628.4)."""
        self.entries = self.app.registry.active()
        self.boards = {}
        open_board = self.app._real_board() if hasattr(self.app, "_real_board") else self.app.board
        for e in self.entries:
            if e.id == self.app.board_id:
                self.boards[e.id] = open_board
            elif file_state(e.path) != "file missing":    # one the OS cannot check:
                self.boards[e.id] = peek_board(e.path)    # `file_unreadable` (R-CI-1)
            else:
                self.boards[e.id] = None

    def on_resize(self, _event) -> None:
        self._paint()

    def _paint(self) -> None:
        cards = list(self.query(BoardCard))
        if len(cards) != len(self.entries):
            return
        w, h = self.app.size
        inner = (w - 4) // 2 - 4
        n_next = 5 if h >= 40 else 3 if h >= 30 else 1
        today, now = date.today(), datetime.now()
        late_tot = 0
        for i, (e, card) in enumerate(zip(self.entries, cards)):
            board = self.boards.get(e.id)
            hexc = board_hex(e.color)
            on = i == self.cursor
            card.styles.border = ("heavy" if on else "round", hexc if on else "#334154")
            card.styles.border_title_color = hexc
            card.border_title = Text(("▶ " if on else "") + e.name)
            card.border_subtitle = Text("open now" if e.id == self.app.board_id
                                        else "opened " + ago(e.last_opened, now))
            if board is None or board.load_report.get("file_unreadable"):
                why = "file missing" if board is None else "file unreadable"
                card.update(Text.assemble(home_missing(e.path, inner, why)))
                continue
            s = board_summary(board, today)
            late_tot += s["late"]
            card.update(Text.assemble(home_card(s, e.color, inner, n_next, h >= 40, today)))
        # each body is a Text built from plain pieces (views); `Text.assemble` keeps
        # it one, so no markup parser ever reads a board's text here
        self.query_one("#home-title", Static).update(
            Text.assemble(home_title(len(self.entries), late_tot, today, w)))
        self.query_one("#home-keys", Static).update(Text.assemble(home_keys(w)))
        if cards:
            cards[self.cursor].scroll_visible(animate=False)

    def action_move(self, delta: int) -> None:
        if self.entries:
            self.cursor = max(0, min(len(self.entries) - 1, self.cursor + delta))
            self._paint()

    def action_open(self) -> None:
        if not self.entries:
            return
        entry = self.entries[self.cursor]
        if self.boards.get(entry.id) is None:
            self.app.notify(f"{entry.name}: its file is missing ({entry.path}). Nothing was "
                            "opened.", title="Boards", severity="warning", markup=False)
            return
        self.app.pop_screen()
        self.app.switch_board(entry.id)

    def action_back(self) -> None:
        self.app.pop_screen()
        # esc/back off the home is a path onto the board beneath (HD-1): the
        # deferred start runs here, exactly once; a later `B` home re-runs nothing
        # (LLR-2702.2)
        self.app._open_board()

    # ---- the boards themselves (HLR-2205) ---------------------------------
    def action_new(self) -> None:
        reg = self.app.registry
        self.app.push_screen(BoardForm(color=reg.free_color(), root=reg.path.parent,
                                       next_id=reg.next_id), self._created)

    def _created(self, result) -> None:
        if not result:
            return
        name, colour = result
        settings = {"migrations": {"links": LINKS_MIGRATION, "milestones": MILESTONES_MIGRATION},
                    RENUMBER_NOTICE_KEY: True}
        try:
            entry = self.app.registry.create(name, colour, datetime.now(), settings)
        except (OSError, ValueError) as exc:
            self.app.notify(f"The board was not created: {exc}", title="Boards",
                            severity="error", markup=False)
            return
        self.app.pop_screen()
        self.app.switch_board(entry.id)

    def action_edit(self) -> None:
        if self.entries:
            self.app.push_screen(BoardForm(self.entries[self.cursor]), self._edited)

    def _edited(self, result) -> None:
        if not result:
            return
        try:
            self.app.registry.edit(self.entries[self.cursor].id, *result)
        except OSError as exc:
            self.app.notify(f"The board was not renamed: {exc}", title="Boards",
                            severity="error", markup=False)
            return
        self.app._label_board()
        self.app.refresh_view()
        self._paint()

    def action_archive(self) -> None:
        if not self.entries:
            return
        entry = self.entries[self.cursor]
        if entry.id == self.app.board_id:
            self.app.notify("The open board cannot be archived — open another board first.",
                            title="Boards", severity="warning", markup=False)
            return
        msg = (f"Archive {entry.name}? It leaves the home; its folder is not touched. "
               f"taskboard --board {entry.path} brings it back.")
        self.app.push_screen(ConfirmModal(msg, confirm="Archive", variant="warning"),
                             lambda ok, e=entry: self._archived(e, ok))

    def _archived(self, entry, ok) -> None:
        if not ok:
            return
        try:
            self.app.registry.archive(entry.id)
        except OSError as exc:
            self.app.notify(f"The board was not archived: {exc}", title="Boards",
                            severity="error", markup=False)
            return
        self.app.notify(f"Archived {entry.name} — its folder is untouched; "
                        f"taskboard --board {entry.path} brings it back.", title="Boards",
                        markup=False)
        self.app._label_board()
        self.app.refresh_view()
        self.app.pop_screen()
        self.app.push_screen(BoardsHome())

    async def action_quit_app(self) -> None:
        await self.app.action_quit()


AGENDA_KEYS = [("←→", "day"), ("↑↓", "task"), ("↵", "open on its board"), ("esc", "back")]

ADDED_KEYS = [("↑↓", "move"), ("↵", "open on board"), ("o", "newest/oldest"),
              ("v", "archived"), ("esc / N", "back")]


def board_lanes(app) -> tuple[list, list]:
    """Every active board as a plain lane `(name, colour, board | None, state)` and
    its registry id: the open board as the app holds it (the real open board
    behind a lens), another read once (`peek_board`), None when its file is
    missing or unreadable; an unlisted board (`--open`) last, id None. What the
    agenda, the people view and the `H` report read."""
    lanes, ids = [], []
    open_board = (app._real_board() if hasattr(app, "_real_board") else app.board)
    for e in app.registry.active():
        if e.id == app.board_id:
            board, state = open_board, ""
        elif file_state(e.path) != "file missing":    # one the OS cannot check: peek_board
            board = peek_board(e.path)                # says `file_unreadable` (R-CI-1)
            state = "file unreadable" if board.load_report.get("file_unreadable") else ""
            board = None if state else board
            if board is not None:
                # a peeked board renders milestone marks too: the one live dict,
                # as the open board holds it (LLR-2601.3; never written — the
                # peeked board is never saved here)
                board.marks = app.marks.marks
        else:
            board, state = None, "file missing"
        lanes.append((e.name, e.color, board, state))
        ids.append(e.id)
    if app.board_id is None:                        # an unlisted board (`--open`)
        label = open_board.label or ("this board", "pink")
        lanes.append((label[0], label[1], open_board, ""))
        ids.append(None)
    return lanes, ids


# --- the live read of the other boards (batch 2026-12-17-batch-03, incG4) ---------


def read_board_quiet(path) -> tuple[Board | None, str]:
    """Another active board read for the notice WITHOUT any write (R-E3-4): one
    `read_text`, the load door's `clean_strings(json.loads(...))`, each stored
    project object through `Project.from_dict` into an unsaved Board — never
    `Board.load` (which seeds a missing file) or `peek_board` (which writes a
    `.corrupt` sidecar). `FileNotFoundError` is `file missing`; any other
    `OSError`, a decode, type or recursion error, or a value that is not an
    object is `file unreadable` (LLR-5733.1-.3, LLR-5738.5). A path that is not a
    regular file (a FIFO, a folder, a device) is `file unreadable` and never
    opened: a FIFO would block the start for ever (LLR-5733.6, R-E5-7). The unsaved
    board keeps the file's stored `settings` when that is an object, so its calendar is
    its own (the Plan's index, LLR-5844.8)."""
    p = Path(path)
    try:
        if not stat.S_ISREG(p.stat().st_mode):
            return None, "file unreadable"
    except FileNotFoundError:
        return None, "file missing"
    except OSError:
        return None, "file unreadable"
    try:
        raw = clean_strings(json.loads(p.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return None, "file missing"
    except (OSError, ValueError, TypeError, RecursionError):
        return None, "file unreadable"
    if not isinstance(raw, dict):
        return None, "file unreadable"
    stored = raw.get("projects")
    projects = []
    for d in stored if isinstance(stored, list) else []:
        if isinstance(d, dict):
            try:
                projects.append(Project.from_dict(d))
            except Exception:           # an unreadable project holds no readable entry
                pass
    settings = raw.get("settings")
    return Board(projects, [], p, settings if isinstance(settings, dict) else None), ""


def notice_lanes(app) -> list[tuple[str, str, Board | None, str]]:
    """The notice's lanes `(name, colour, board | None, state)` in `board_lanes`'
    order: every active registry board (the open one as the app holds it, every
    other through `read_board_quiet`), an unlisted `--open` board last. The
    agenda, the list and the lens keep `board_lanes` (LLR-5733.1)."""
    lanes = []
    open_board = app._real_board() if hasattr(app, "_real_board") else app.board
    for e in app.registry.active():
        if e.id == app.board_id:
            board, state = open_board, ""
        else:
            board, state = read_board_quiet(e.path)
        lanes.append((e.name, e.color, board, state))
    if app.board_id is None:                        # an unlisted board (`--open`)
        label = open_board.label or ("this board", "pink")
        lanes.append((label[0], label[1], open_board, ""))
    return lanes


def _held_stamp(board: Board, today: date) -> tuple:
    """What the open board's live groups depend on, cheaply (E5-B8-1): the board object,
    its write count (every change of the open board ends in a `save`), the date, and each
    project's identity, archive flag and entry list — the team sync changes those in
    memory without a write. Equal stamps: the recount would give the same groups."""
    shape = []
    for p in board.projects:
        held = p.extra.get("entries")
        shape.append((id(p), p.archived, id(held), len(held) if isinstance(held, list) else -1))
    return (board, board.writes, today, tuple(shape))


def open_on_board(app, bid, task_id: str) -> None:
    """Leave every pushed screen, open board `bid` in place when it is another (a
    switch, with a switch's own writes), then select the task there. A jump onto
    the board the home deferred starts it first (LLR-2702.3's pending start —
    code review F1 of increment 001)."""
    while len(app.screen_stack) > 1:
        app.pop_screen()
    if bid is not None and bid != app.board_id:
        app.switch_board(bid)
    elif bid is not None and app._started_board != app._started_key():
        app._open_board()
    if app.board_id == bid or bid is None:
        app.jump_to(task_id)


class AllBoardsAgenda(Screen[None]):
    """`A` — every board's dues this week, read-only (batch 2026-10-20-batch-03, the
    round's item 1, variant C): a lane per board with a dot per due in each bucket
    (`LATE`, `TODAY`, each day to Sunday), the chosen bucket's tasks below. Every
    board is read once, when it opens; `enter` opens a task on its board."""

    BINDINGS = [Binding("escape,A", "back", "", priority=True),
                Binding("left,h", "side(-1)", "", priority=True),
                Binding("right,l", "side(1)", "", priority=True),
                Binding("up,k", "move(-1)", "", priority=True),
                Binding("down,j", "move(1)", "", priority=True),
                Binding("enter", "jump", "", priority=True)]
    DEFAULT_CSS = """
    AllBoardsAgenda { background: #0d1117; overflow-y: hidden; }
    #ag-body { padding: 0 1; height: 1fr; }
    #ag-keys { dock: bottom; height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self) -> None:
        super().__init__()
        self.day, self.row = 1, 0
        self.lanes: list = []
        self.ids: list = []          # each lane's registry id (None: the unlisted board)
        self.items: list = []

    def compose(self) -> ComposeResult:
        self.lanes, self.ids = board_lanes(self.app)
        self.today = date.today()                  # a snapshot: read once, as the boards are
        self.items = all_agenda(self.lanes, self.today)
        yield Static(id="ag-body")
        yield Static(id="ag-keys")

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def _chosen(self) -> list:
        key = agenda_buckets(self.today)[self.day][0]
        return [x for x in self.items if x.bucket == key]

    def _paint(self) -> None:
        w, h = self.app.size
        # a Text built from plain pieces (views); `Text.assemble` keeps it one, as the
        # home does, so no markup parser ever reads a board's text here
        self.query_one("#ag-body", Static).update(Text.assemble(
            render_all_agenda(self.lanes, self.items, self.day, self.row, self.today,
                              w - 2, h - 1)))
        keys = key_line(AGENDA_KEYS + [("·", "read-only: nothing here edits a task")])
        if keys.cell_len > w - 2:                     # the tail goes first, never a key
            keys = key_line(AGENDA_KEYS, w - 2)
        self.query_one("#ag-keys", Static).update(keys)

    def action_side(self, delta: int) -> None:
        self.day = max(0, min(len(agenda_buckets(self.today)) - 1, self.day + delta))
        self.row = 0
        self._paint()

    def action_move(self, delta: int) -> None:
        self.row = max(0, min(len(self._chosen()) - 1, self.row + delta))
        self._paint()

    def action_jump(self) -> None:
        chosen = self._chosen()
        if not chosen:
            return
        it = chosen[min(self.row, len(chosen) - 1)]
        open_on_board(self.app, self.ids[it.lane], it.task.id)   # the home beneath it too

    def action_back(self) -> None:
        self.app.pop_screen()


class AddedList(Screen[None]):
    """`N` — every board's tasks in the order they were added (Inc L): a narrow
    list beside a detail pane for the cursor's task. Every board is read once,
    when it opens; `enter` opens a task on its board; `o` flips newest/oldest;
    `v` toggles archived. Read-only: nothing here edits a task (LLR-4302.6)."""

    BINDINGS = [Binding("escape,N", "back", "", priority=True),
                Binding("up,k", "move(-1)", "", priority=True),
                Binding("down,j", "move(1)", "", priority=True),
                Binding("o", "order", "", priority=True),
                Binding("v", "archived", "", priority=True),
                Binding("enter", "jump", "", priority=True)]
    DEFAULT_CSS = """
    AddedList { background: #0d1117; overflow-y: hidden; }
    #al-body { padding: 0 1; height: 1fr; }
    #al-keys { dock: bottom; height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self, target: tuple[str, str] | None = None) -> None:
        super().__init__()
        self.sel = 0                       # the cursor indexes _ordered() (LLR-4304.6)
        self.newest = True                 # opens newest first (LLR-4304.6)
        self.show_archived = False         # a constant start, never app.show_archived (LLR-4306.2)
        self.target = target               # incD4: `alt+r`'s (board path, task id), or None
        self.lanes: list = []              # the snapshot, filled once by compose
        self.ids: list = []                # each lane's registry id (None: the unlisted board)
        self.rows: list = []               # added_rows(lanes): archived rows included
        self.first = None                  # first_created(self.rows)
        self.today = None

    def compose(self) -> ComposeResult:
        self.lanes, self.ids = board_lanes(self.app)
        self.today = date.today()          # a snapshot: read once, as the boards are
        self.rows = added_rows(self.lanes)
        self.first = first_created(self.rows)   # the unfiltered rows, archived included
        self._place_on_target()
        yield Static(id="al-body")
        yield Static(id="al-keys")

    def _place_on_target(self) -> None:
        """Place the cursor on `alt+r`'s task (incD4, LLR-5535.1/.4): the row
        whose `(board path, task id)` is the target; a target the list does not
        hold (archived, deleted, or on a board it could not read) leaves the
        cursor on row 0 (R-E1-41)."""
        if self.target is None:
            return
        want = (str(self.target[0]), str(self.target[1]))
        for i, row in enumerate(self._ordered()):
            if (str(row.board.path), str(row.task.id)) == want:
                self.sel = i
                return

    def on_mount(self) -> None:
        self._paint()

    def on_screen_resume(self) -> None:
        # back on top (esc from the agenda/directory/marks manager, or N through
        # _bring): repaint at once, so a person or mark renamed under @/# shows
        # without waiting for the next key (addendum A-1, ARCH-5). The snapshot
        # is NOT re-read (LLR-4303.5).
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def _ordered(self) -> list:
        return added_order(self.rows, self.newest, self.show_archived)

    def _paint(self) -> None:
        w, h = self.app.size
        rows = self._ordered()
        hidden = 0 if self.show_archived else sum(1 for r in self.rows if r.task.archived)
        unread = sum(1 for lane in self.lanes if lane[2] is None)
        self.query_one("#al-body", Static).update(
            render_added_list(rows, self.sel, self.newest, self.show_archived, hidden,
                              unread, self.first, self.today, self.app.people.people,
                              w - 2, h - 1))
        keys = key_line(ADDED_KEYS + [("·", "read-only: nothing here edits a task")])
        if keys.cell_len > w - 2:                     # the tail goes first, never a key (A-2)
            keys = key_line(ADDED_KEYS, w - 2)
        self.query_one("#al-keys", Static).update(keys)

    def action_move(self, delta: int) -> None:
        n = len(self._ordered())
        if n == 0:                        # nothing to move; sel stays 0 (LLR-4303.18)
            return
        self.sel = max(0, min(n - 1, self.sel + delta))
        self._paint()

    def action_order(self) -> None:
        self.newest = not self.newest
        self.sel = 0
        self._paint()

    def action_archived(self) -> None:
        rows = self._ordered()
        key = (rows[self.sel].lane, rows[self.sel].pos) if rows else None
        self.show_archived = not self.show_archived
        new = self._ordered()
        self.sel = next((i for i, r in enumerate(new) if (r.lane, r.pos) == key), 0)
        self._paint()

    def action_jump(self) -> None:
        rows = self._ordered()
        if not rows:
            return
        r = rows[self.sel]
        open_on_board(self.app, self.ids[r.lane], r.task.id)

    def action_back(self) -> None:
        self.app.pop_screen()


# the key row says what `enter` does where the cursor is (ux UX-1), in words that fit
# 80 columns whole (ux UX-4); `e` edits the PERSON, never a task
def people_keys(pane: str) -> list[tuple[str, str]]:
    return [("↑↓", "move"), ("⇥", "panes"),
            ("↵", "their tasks" if pane == "people" else "open task"),
            ("/", "find"), ("n", "add"), ("e", "edit person"), ("esc", "back")]


class PeopleDirectory(Screen[None]):
    """`@` — the people directory (batch 2026-10-21-batch-01, the round's item 1):
    variant A's two panes, the people most in need first on the left and the
    chosen person's open tasks of every board on the right, each with the note line
    that mentions them (from C) under B's progress box. Every board is read once,
    when it opens; `enter` opens a task on its board. It edits no task: `n` and `e`
    add and edit the directory's people."""

    BINDINGS = [Binding("escape,at", "back", "", priority=True),
                Binding("up,k", "move(-1)", "", priority=True),
                Binding("down,j", "move(1)", "", priority=True),
                Binding("left,h,right,l,tab", "pane", "", priority=True),
                Binding("enter", "enter", "", priority=True),
                Binding("slash", "find", "", priority=True),
                Binding("n", "new", "", priority=True),
                Binding("e", "edit", "", priority=True)]
    DEFAULT_CSS = """
    PeopleDirectory { background: #0d1117; overflow-y: hidden; }
    #pd-body { padding: 0 1; height: 1fr; }
    #pd-keys { dock: bottom; height: 1; padding: 0 1; background: #0b0f17; }
    """

    def __init__(self, start: str | None = None) -> None:
        super().__init__()
        self.start = start
        self.pane, self.row, self.sel = "people", 0, 0

    def compose(self) -> ComposeResult:
        self.lanes, self.ids = board_lanes(self.app)
        self.today = date.today()                  # a snapshot: read once, as the boards are
        self._order(self.start)
        yield Static(id="pd-body")
        yield Static(id="pd-keys")

    def _order(self, handle: str | None) -> None:
        """Read every person's items and order the people; the cursor on `handle`."""
        directory = self.app.people
        self.items = {h: person_items(self.lanes, h, self.today) for h in directory.people}
        self.people = people_by_urgency(list(directory.people.values()), self.items)
        self.sel = next((i for i, p in enumerate(self.people) if p.id == handle), 0)

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def _mine(self) -> list:
        return self.items.get(self.people[self.sel].id, []) if self.people else []

    def _paint(self) -> None:
        w, h = self.app.size
        self.query_one("#pd-body", Static).update(Text.assemble(
            render_people_directory(self.people, self.items, self.sel, self.pane, self.row,
                                    self.today, w - 2, h - 1, self.app.people.people)))
        self.query_one("#pd-keys", Static).update(key_line(people_keys(self.pane), w - 2))

    def action_move(self, delta: int) -> None:
        if self.pane == "people":
            self.sel = max(0, min(len(self.people) - 1, self.sel + delta))
            self.row = 0
        else:
            self.row = max(0, min(len(self._mine()) - 1, self.row + delta))
        self._paint()

    def action_pane(self) -> None:
        self.pane = "tasks" if self.pane == "people" and self._mine() else "people"
        self.row = 0
        self._paint()

    def action_enter(self) -> None:
        """On the people, `enter` goes to their tasks; on a task, opens it."""
        mine = self._mine()
        if self.pane == "people":
            if mine:
                self.action_pane()
            return
        it = mine[min(self.row, len(mine) - 1)]
        open_on_board(self.app, self.ids[it.lane], it.task.id)

    def action_find(self) -> None:
        self.app.push_screen(TextPrompt("Find a name", placeholder="name or role"),
                             self._found)

    def _found(self, q: str | None) -> None:
        if not q:
            return
        hits = self.app.people.find(q)
        if not hits:
            self.notify(f"No one in the directory matches {q!r}.", title="People",
                        markup=False)
            return
        self.sel = next(i for i, p in enumerate(self.people) if p.id == hits[0].id)
        self.pane, self.row = "people", 0
        self._paint()

    def action_new(self) -> None:
        self.app.push_screen(PersonForm(), self._saved(None))

    def action_edit(self) -> None:
        if self.people:
            p = self.people[self.sel]
            self.app.push_screen(PersonForm(p), self._saved(p.id))

    def _saved(self, handle: str | None):
        def done(fields) -> None:
            if fields is None:
                return
            try:
                p = (self.app.people.add(*fields) if handle is None
                     else self.app.people.edit(handle, *fields))
            except (OSError, ValueError) as err:
                self.notify(f"The directory was not saved: {err}", title="People",
                            severity="error", markup=False)
                return
            self._order(p.id)
            self.pane, self.row = "people", 0
            self._paint()
        return done

    def action_back(self) -> None:
        self.app.pop_screen()


def mark_counts(app) -> dict[str, tuple[int, int]]:
    """Per class, the (open, all) milestones over every ACTIVE board of the
    registry — read once, when the manager opens (the people view's
    `board_lanes` precedent; no latency criterion)."""
    out: dict[str, list[int]] = {cid: [0, 0] for cid in app.marks.marks}
    for e in app.registry.active():
        try:
            b = Board.load(e.path)
        except Exception:
            continue
        for t in b.tasks:
            if t.milestone and t.mark in out:
                out[t.mark][1] += 1
                out[t.mark][0] += 0 if b.is_done(t) else 1
    return {cid: (v[0], v[1]) for cid, v in out.items()}


class MarksManager(Screen[None]):
    """`#` — the milestone classes (batch 2026-10-24-batch-01, HLR-2606): one
    window listing every class of the directory, the frame the pure
    `views.render_marks` with the live open/all counts of every board. `n` adds
    a class, `e` edits the chosen one (its id kept), `space` hides or shows it
    — persisted in `marks.json` like any other write, the board beneath
    refreshed (it reads `board.marks` live). `esc` and `#` close; `d` and `↵`
    are inert, and deletion is not offered. The frame's last row names the keys.
    It edits no task: no seat action but `quit` acts while it holds the keys."""

    BINDINGS = [Binding("escape,percent_sign", "back", "", priority=True),
                Binding("up,k", "move(-1)", "", priority=True),
                Binding("down,j", "move(1)", "", priority=True),
                Binding("space", "toggle", "", priority=True),
                Binding("n", "new", "", priority=True),
                Binding("e", "edit", "", priority=True)]
    DEFAULT_CSS = """
    MarksManager { background: #0d1117; overflow-y: hidden; }
    #mm-body { padding: 0 1; height: 1fr; }
    """

    def __init__(self) -> None:
        super().__init__()
        self.sel = 0

    def compose(self) -> ComposeResult:
        self.counts = mark_counts(self.app)
        yield Static(id="mm-body")

    def on_mount(self) -> None:
        self._paint()

    def on_resize(self, _event) -> None:
        self._paint()

    def _ids(self) -> list[str]:
        return list(self.app.marks.marks)

    def _cur(self) -> str | None:
        ids = self._ids()
        return ids[min(self.sel, len(ids) - 1)] if ids else None

    def _paint(self) -> None:
        w, h = self.app.size
        self.query_one("#mm-body", Static).update(
            render_marks(self.app.marks, self.sel, w - 2, h, self.counts))

    def action_move(self, delta: int) -> None:
        ids = self._ids()
        if ids:
            self.sel = max(0, min(len(ids) - 1, self.sel + delta))
        self._paint()

    def action_toggle(self) -> None:
        cid = self._cur()
        if cid is None:
            return
        try:
            self.app.marks.set_hidden(cid, not self.app.marks.marks[cid].hidden)
        except (OSError, ValueError) as err:
            self.notify(f"The marks directory was not saved: {err}", title="Milestone classes",
                        severity="error", markup=False)
            return
        self.app.refresh_view()         # the board beneath reads board.marks live
        self._paint()

    def action_new(self) -> None:
        self.app.push_screen(MarkForm(), self._saved)

    def action_edit(self) -> None:
        cid = self._cur()
        if cid is not None:
            self.app.push_screen(MarkForm(cid), self._saved)

    def _saved(self, saved_id: str | None) -> None:
        """The form wrote the directory (on a refused write it stays open and
        says so — nothing to do here); follow the saved class and refresh."""
        if saved_id is None:
            return
        self.sel = self._ids().index(saved_id)
        self.counts = mark_counts(self.app)
        self.app.refresh_view()
        self._paint()

    def action_back(self) -> None:
        self.app.pop_screen()


# ---- the capture view (Inc K) ----------------------------------------------

# The ghost example shown while the pad is empty (Inc K, LLR-4402.12): four
# placeholder lines, drawn by Textual only while the pad's text is "".
GHOST = ("first line → the task's title\nnext lines → its notes\n"
         + "─" * 24 + "\n____ ↵ starts the next note")

# The pad's key row (Inc K, LLR-4401.10; incD4 LLR-5535.2): every key works,
# and its word goes before a key does when the row is tight (keymap law).
# `alt+r recent` sits between `alt+o other` and `alt+n new project`.
CAPTURE_KEYS = [("alt+d", "dump"), ("alt+o", "other"), ("alt+r", "recent"),
                ("alt+n", "new project"),
                ("alt+a", "review"), ("alt+i", "image"), ("alt+u", "undo"),
                ("ctrl+v", "paste"), ("ctrl+c", "copy"), ("esc", "close")]

# The `+ new project` option's identity (Inc K, ARCH-2): the choice dict holds
# this string where the chosen option is None, never a list index.
NEW_KEY = "+ new project"


class RailNote(NamedTuple):
    """One note as the rail paints it (Inc K): no flag field (ARCH-4). A
    waiting note's `wait` carries `<who>` and `wait_since_label`'s label,
    defaulted so the shipped callers keep (incD3, I-D3-1)."""
    title: str
    images: int
    options: list | None
    chosen: object | None
    hits: list
    links: int
    wait: tuple[str, str] | None = None


class ReviewRow(NamedTuple):
    """One review-list row (Inc K): no flag field (ARCH-4)."""
    title: str
    option: object | None
    checked: bool


def option_key(opt) -> object:
    """The one option identity (incD4, I-D2-2, E3-incD4-19): `(board path,
    project id, task id)` for a task hit, `(board path, project id)` for a
    project hit, or `NEW_KEY` for `+ new project` — never an index. `head_counts`
    and `CaptureView._key` read the same sentinel, so no second `chosen is None`
    test exists."""
    if opt is None:
        return NEW_KEY
    doc = opt.doc
    if getattr(doc, "task_id", ""):
        return (str(doc.board_path), doc.project_id, doc.task_id)
    return (str(doc.board_path), doc.project_id)


def age_label(at: str, now: datetime) -> str:
    """A filing's age (incD4, HLR-5533, LLR-5533.1–.5): under 60 s `just now`;
    else `N min` with `round(secs / 60)` while under 60 min; else `N h` with
    `round(secs / 3600)` while under 24 h; else `1 day` / `N days` with
    `round(secs / 86400)` (Python's round, half to even). A stamp later than
    `now` is `just now`."""
    then = datetime.fromisoformat(at)
    secs = (now - then).total_seconds()
    if secs < 60:
        return "just now"
    mins = round(secs / 60)
    if mins < 60:
        return f"{mins} min"
    hours = round(secs / 3600)
    if hours < 24:
        return f"{hours} h"
    days = round(secs / 86400)
    return f"{days} day" if days == 1 else f"{days} days"


def _one_line(value: object) -> str:
    """A record's title or project cut at its first newline and to the rail's 48
    characters before any `Text` is built (incD4, LLR-5532.2, E3-incD4-11): a
    hostile 2 MB title with newlines adds no line and costs no layout."""
    if not isinstance(value, str):
        value = str(value)
    return value.split("\n", 1)[0].split("\r", 1)[0][:48]


def recent_rows(entries, projects, now: datetime) -> list[dict]:
    """The `recent` block's rows (incD4, HLR-5532, HLR-5534, R-E1-45): the
    store's `dumped` list pruned (`prune_dumped`) and read in reverse, so newest
    first, at most five. A dump's or an append's record (I-D2-1: an append's
    `title` is the target task's, its `project` the project's name or
    `no project`); the title and the project name actually drawn cut at their
    first newline and to the rail's 48 characters before the row is built
    (E3-incD4-11); the stored project text is looked up whole (R-E5-7). `projects` maps
    a project id to `(name, colour)`; an id no board holds and an append's
    project name fall back to the text the record stored, in violet (R-E1-40).
    No kept filing gives no rows."""
    by_name = {name: colour for name, colour in projects.values()}
    out: list[dict] = []
    for e in reversed(prune_dumped(entries, now)):
        raw = e.get("project", "")
        pid = raw if isinstance(raw, str) else _one_line(raw)   # R-E5-7: looked up whole
        if pid in projects:
            name, colour = projects[pid]
        elif pid in by_name:
            name, colour = pid, by_name[pid]
        else:
            name, colour = pid, "violet"
        out.append({"title": _one_line(e.get("title", "")), "project": _one_line(name),
                    "colour": colour, "age": age_label(e["at"], now)})
        if len(out) == 5:
            break
    return out


def hit_text(hit, width=None) -> Text:
    """A choice's text as Rich `Text` pieces — never markup (Inc K,
    LLR-4403.16, LLR-4409.4; incD2 R-E1-26, R-E1-27; incD4 LLR-5537.1): `None`
    is `+ new project`; a project is the project name in its hue, ` · `, the
    board name in the board's hue, then the confidence cue; a task is `add to: `
    in the cue's hue, the task's title, ` · `, its project's name (`no project`
    when it belongs to none), then the cue — the title and the project name in
    the project's hue, so the destination is coloured where its text is drawn
    (E3-incD4-4). A task row draws no board chip. Truncated to `width`."""
    t = Text(no_wrap=True)
    if hit is None:
        t.append("+ new project", f"b {HEX['amber']}")
    else:
        doc = hit.doc
        cue = HEX["accent"] if hit.score >= 0.16 else HEX["amber"]
        if getattr(doc, "kind", "project") == "task":
            colour = HEX.get(doc.project_colour, HEX["sky"])
            t.append("add to: ", cue)
            t.append(doc.task_title, f"b {colour}")
            t.append(" · ", HEX["dim"])
            t.append(doc.project_name or "no project", colour)
            t.append(" " + bars(hit.score), cue)
        else:
            t.append(doc.project_name, f"b {HEX.get(doc.project_colour, HEX['sky'])}")
            t.append(" · ", HEX["dim"])
            t.append(doc.board_name, board_hex(doc.board_colour))
            t.append(" " + bars(hit.score), cue)
    if width is not None:
        t.truncate(width, overflow="ellipsis")
    return t


def capture_head(notes: int, to_file: int, waiting: int, loose: int, unread: int,
                 width: int) -> Text:
    """The capture view's head row (incD4, HLR-5538, LLR-5538.1/.2/.4; supersedes
    LLR-4401.9 via R-E1-46): `CAPTURE` in accent, then the four counts —
    `  <N> note[s]` mut, ` · <A> to file` accent, ` · <W> waiting` soon,
    ` · <L> loose` dim — and the shipped ` · <U> board[s] not read` in amber
    after them, so LLR-4403.20 keeps holding (R-E1-44). Truncated to `width`."""
    t = Text(no_wrap=True)
    t.append("CAPTURE", f"b {HEX['accent']}")
    t.append(f"  {notes} note{'' if notes == 1 else 's'}", HEX["mut"])
    t.append(" · ", HEX["dim"])
    t.append(f"{to_file} to file", HEX["accent"])
    t.append(" · ", HEX["dim"])
    t.append(f"{waiting} waiting", HEX["soon"])
    t.append(" · ", HEX["dim"])
    t.append(f"{loose} loose", HEX["dim"])
    if unread > 0:
        t.append(f" · {unread} board{'' if unread == 1 else 's'} not read", HEX["amber"])
    t.truncate(width, overflow="ellipsis")
    return t


def head_counts(rail_notes) -> tuple[int, int, int, int]:
    """The header's four counts (incD4, HLR-5538, LLR-5538.3/.5, I-D4-1): one
    note per `note_count` counts, the started one included (`_paint` hands it
    with no title). A note waits when its `wait` is set; otherwise it is
    `to file` when its chosen destination is a project or a task
    (`option_key(chosen) != NEW_KEY`, one identity, E3-incD4-19) and `loose`
    when it is `+ new project`. The three state counts always sum to the note
    count (R-E3-10, R-E1-43)."""
    notes = len(rail_notes)
    waiting = sum(1 for n in rail_notes if n.wait is not None)
    to_file = sum(1 for n in rail_notes
                  if n.wait is None and option_key(n.chosen) != NEW_KEY)
    return notes, to_file, waiting, notes - to_file - waiting


def capture_hint() -> Text:
    """The hint row under the pad, shown in every state (Inc K, LLR-4402.11, R1-1).
    `ctrl+v`/`ctrl+c` are the OS clipboard pair (hotfix 2026-11-05), named here
    because the pad once had no paste key at all."""
    t = Text(no_wrap=True)
    t.append("____ ↵", KEY_STYLE)
    t.append(" new note", HEX["mut"])
    t.append(" · ", HEX["dim"])
    t.append("alt+l", KEY_STYLE)
    t.append(" divider", HEX["mut"])
    t.append(" · ", HEX["dim"])
    t.append("ctrl+v", KEY_STYLE)
    t.append(" paste", HEX["mut"])
    t.append(" · ", HEX["dim"])
    t.append("ctrl+c", KEY_STYLE)
    t.append(" copy", HEX["mut"])
    return t


def _recent_block(rows, width) -> Text:
    """The `recent` block (incD4, HLR-5531, LLR-5531.1/.2/.4, LLR-5532.2/.6):
    a forty-`─` dim rule, the word `recent`, then one row per filing —
    `✓ <title> · <project> · <age>` with the `✓` bold `done`, the title `ink`,
    each ` · ` dim, the project in its colour and the age `mut`, cut to `width`
    ending with `…` when longer (E3-incD4-13). It takes the place of the shipped
    `✓ dumped` line (R-E1-16, R-E1-46)."""
    out = Text()
    out.append("─" * min(40, max(width, 0)), HEX["dim"])
    out.append("\n")
    out.append("recent", f"b {HEX['dim']}")
    for row in rows:
        out.append("\n")
        r = Text(no_wrap=True)
        r.append("✓ ", f"b {HEX['done']}")
        r.append(row["title"], HEX["ink"])
        r.append(" · ", HEX["dim"])
        r.append(row["project"], HEX.get(row.get("colour", ""), HEX["violet"]))
        r.append(" · ", HEX["dim"])
        r.append(row["age"], HEX["mut"])
        r.truncate(width, overflow="ellipsis")
        out.append_text(r)
    return out


def rail_rows(notes, cur, width, wide, recent) -> Text:
    """The suggestion rail as Rich `Text` rows (Inc K, LLR-4401.8, LLR-4403.15,
    LLR-4408.9, LLR-4409.4, LLR-5505.1–.3; incD3 R-E1-13, R-E1-37; incD4
    R-E1-16, R-E1-18, LLR-5531.1–.5, LLR-5532.2/.6, LLR-5537.2–.4): one
    title / `→` / reason block per note (only the cursor's note when narrow), the
    note's link count between its title and its image count, the `or` line on
    the cursor's note, a spacer per note when wide, incD3's `⧗`/`then →` waiting
    lines, a loose note's dim `· loose — stays here`, the `why` words dim, and —
    wide only, in place of the shipped `✓ dumped` line — the `recent` block when
    it holds a row."""
    rows_recent = recent if isinstance(recent, list) else []
    out = Text()
    if not notes:
        out.append("no notes yet", HEX["dim"])
        if wide and rows_recent:
            out.append("\n")
            out.append_text(_recent_block(rows_recent, width))
        return out
    if not wide and cur is None:
        out.append("no note under the cursor", HEX["dim"])
        return out

    def emit(k, note, is_cur):
        p = "▌" if is_cur else " "
        r = Text(no_wrap=True)
        r.append(p, HEX["accent"] if is_cur else None)
        r.append(f"{k} ", f"b {HEX['accent']}" if is_cur else HEX["dim"])
        title = Text(note.title, f"b {HEX['ink']}" if is_cur else HEX["hd"], no_wrap=True)
        counts = Text(no_wrap=True)
        if note.links:
            if note.links == 1:
                counts.append("  ↗ 1 link", HEX["amber"])
            elif note.links <= 99:
                counts.append(f"  ↗ {note.links} links", HEX["amber"])
            else:
                counts.append("  ↗ 99+ links", HEX["amber"])
        if note.images:
            counts.append(f"  ▣ {note.images}", HEX["amber"])
        room = width - r.cell_len - counts.cell_len
        if counts and title.cell_len > room >= 4:   # R-BE-5: the counts stay whole
            title.truncate(room, overflow="ellipsis")
        r.append_text(title)
        r.append_text(counts)
        r.truncate(width, overflow="ellipsis")
        out.append_text(r)
        out.append("\n")
        if note.options is None:
            return
        if note.wait is not None:
            # a waiting note: the `⧗ …` line where its destination would be, in
            # the `soon` tone, and the dim `then → …` line where its `why` line
            # would be; no destination row (R-E1-13, R-E1-37, LLR-5523.1–.3,
            # LLR-5523.5, LLR-5523.6).
            who, label = note.wait
            r = Text(no_wrap=True)
            r.append(p, HEX["accent"] if is_cur else None)
            r.append("  ", HEX["soon"])
            r.append(f"⧗ waiting on {who} · {label}", HEX["soon"])
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
            r = Text(no_wrap=True)
            r.append(p, HEX["dim"])
            r.append("  then → ", HEX["dim"])
            dest = hit_text(note.chosen)
            dest.stylize(HEX["dim"])
            r.append_text(dest)
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
        elif option_key(note.chosen) == NEW_KEY:
            # a loose note: its destination and `why` lines give way to the dim
            # `· loose — stays here` (R-E1-18, LLR-5537.3).
            r = Text(no_wrap=True)
            r.append(p, HEX["accent"] if is_cur else None)
            r.append("  · loose — stays here", HEX["dim"])
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
        else:
            r = Text(no_wrap=True)
            r.append(p, HEX["accent"] if is_cur else None)
            r.append("  → ", HEX["accent"])
            r.append_text(hit_text(note.chosen))
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
            r = Text(no_wrap=True)
            r.append(p, HEX["accent"] if is_cur else None)
            r.append("    why ", HEX["dim"])
            r.append(" · ".join(note.chosen.why[:3]), HEX["dim"])
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
        others = [o for o in note.options if o is not note.chosen]
        if is_cur and others:
            r = Text(no_wrap=True)
            r.append(p, HEX["accent"])
            r.append("    or ", HEX["dim"])
            for j, o in enumerate(others):
                if j:
                    r.append("  ·  ", HEX["dim"])
                r.append_text(hit_text(o))
            r.truncate(width, overflow="ellipsis")
            out.append_text(r)
            out.append("\n")
        if wide:
            out.append("\n")

    if wide:
        for k, note in enumerate(notes, 1):
            emit(k, note, (k - 1) == cur)
    else:
        emit(cur + 1, notes[cur], True)
    if wide and rows_recent:
        out.append_text(_recent_block(rows_recent, width))
    return out


def review_rows(rows, sel, width) -> Text:
    """The review list's rows as Rich `Text` (Inc K, LLR-4406.2, LLR-4406.13,
    LLR-4409.4): one title line (padded to the column) and one reason line per
    note, then the key row carrying the checked count."""
    out = Text()
    tw = width - 42 if width >= 90 else width - 6
    k = sum(1 for r in rows if r.checked)
    for i, row in enumerate(rows):
        title_txt = Text(no_wrap=True)
        if row.title:
            title_txt.append(row.title, f"b {HEX['ink']}" if i == sel else HEX["hd"])
        else:
            title_txt.append("(no title line)", HEX["dim"])
        title_txt.truncate(tw, overflow="ellipsis", pad=True)
        r1 = Text(no_wrap=True)
        r1.append("▶ " if i == sel else "  ", HEX["accent"])
        if row.checked:
            r1.append("[x] ", f"b {HEX['accent']}")
        else:
            r1.append("[ ] ", HEX["dim"])
        r1.append_text(title_txt)
        if width >= 90:
            r1.append("  ")
            r1.append_text(hit_text(row.option, 34))
        out.append_text(r1)
        out.append("\n")
        r2 = Text(no_wrap=True)
        r2.append("      ")
        if width < 90:
            r2.append_text(hit_text(row.option, 34))
            r2.append("  ")
        if row.option is None:
            r2.append("needs a name: alt+n in the pad", HEX["amber"])
        else:
            r2.append("why ", HEX["dim"])
            r2.append(" · ".join(row.option.why[:3]), HEX["mut"])
        r2.truncate(width, overflow="ellipsis")
        out.append_text(r2)
        out.append("\n")
    out.append("\n")
    out.append_text(key_line([("↑↓", "move"), ("␣", "include"), ("o", "other"),
                              ("d", f"dump {k} checked"), ("u", "undo"),
                              ("esc", "back")], width))
    return out


# The pad's highlight row cap (incD4, LLR-5536.7, E3-incD4-12): a row at or
# below this index takes no pad span, so a very large pad costs nothing to paint.
INK_MAX_ROWS = 120


def _gaps(start: int, end: int, spans) -> list[tuple[int, int]]:
    """The byte ranges of `[start, end)` that no pen span covers, in order
    (incD4, R-E3-9): the wait tone colours only the cells a pen leaves."""
    out: list[tuple[int, int]] = []
    at = start
    for a, b, _name in sorted(spans):
        if b <= at:
            continue
        if a > at:
            out.append((at, min(a, end)))
        at = max(at, b)
    if at < end:
        out.append((at, end))
    return out


def pad_highlights(lines, pen=None) -> dict[int, list[tuple[int, int, str]]]:
    """The pad's own span map, in Textual's UTF-8 byte offsets (incD4,
    HLR-5536, LLR-5536.1–.8; R-E3-2: char spans are converted once, here).

    Each note's first visible row (`note_parts` + `_title_row`, E3-incD4-10) is
    `pad.title` over the row, or `pad.title_bold` (bold, no colour) when a pen
    colour already lies on it, so the pen keeps its hue (R-E1-47). A wait line
    (`wait_target`, I-D3-1) is `pad.wait` over the cells no pen colours
    (R-E3-9). A URL (`url_spans`, I-D1-1) is `pad.url`, adding its underline to
    whatever colour its cells have, a wait line's URL included. A first row that
    is a wait line or holds a URL takes only its title span (LLR-5536.5). A
    divider row, a row at or below `INK_MAX_ROWS`, a line over `INK_MAX_LINE`
    and a text that cannot be UTF-8 encoded give no span. `pen` is the map the
    caller already has; without it the one tokeniser runs once."""
    text = "\n".join(lines)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return {}
    titles: set[int] = set()
    for part in note_parts(text):
        if not part.is_note:
            continue
        r = _title_row(lines[part.start:part.end + 1])
        if r is not None:
            titles.add(part.start + r)
    if pen is None:
        pen = ink_highlights(lines)
    out: dict[int, list[tuple[int, int, str]]] = {}
    for row, line in enumerate(lines):
        if row >= INK_MAX_ROWS or len(line) > INK_MAX_LINE or is_divider(line):
            continue
        off = _byte_offsets(line)
        end = off[-1]
        spans: list[tuple[int, int, str]] = []
        if row in titles:
            spans.append((0, end, "pad.title_bold" if pen.get(row) else "pad.title"))
        elif wait_target(line) is not None:
            for a, b in _gaps(0, end, pen.get(row, [])):
                if a != b:
                    spans.append((a, b, "pad.wait"))
        if row not in titles:
            for a, b in url_spans(line):
                spans.append((off[a], off[b], "pad.url"))
        if spans:
            out[row] = spans
    return out


class PadArea(InkArea):
    """The capture pad (Inc K, LLR-4402.6, LLR-4409.1; incD4 HLR-5536): the
    live colour `InkArea` draws stays; a divider line the cursor is not on
    renders as a full-width `─` rule by the line render (never the highlight
    map, R1-5); the pad's own title/wait/URL spans are placed before the pen's
    on each row (R-E3-9)."""

    DEFAULT_CSS = """
    PadArea { height: 1fr; border: tall #1b2431; background: #0b0f17; }
    PadArea > .text-area--placeholder { color: #5b6675; }
    """

    def __init__(self, text: str = "", id: str | None = None):
        super().__init__(text, id=id, extra_styles={
            "pad.title": Style(color=HEX["bright"], bold=True),
            "pad.title_bold": Style(bold=True),
            "pad.wait": Style(color=HEX["soon"]),
            "pad.url": Style(underline=True),
        })
        self.placeholder = GHOST

    def _build_highlight_map(self) -> None:
        """`InkArea` fills the pen map (`ink_highlights`) first, then the pad's
        spans (`pad_highlights`) are placed before the pen's on each row — the
        pen's list is kept, never replaced — so a pen keeps its hue, the wait
        tone colours only the cells it leaves, and a URL's underline and a
        title's bold add (incD4, LLR-5536.5–.8, R-E3-9). A text that cannot be
        encoded, or any failure, leaves the pen map (or none) and the pad
        editable."""
        super()._build_highlight_map()
        try:
            pen = {row: list(spans) for row, spans in self._highlights.items()}
            for row, spans in pad_highlights(self.document.lines, pen).items():
                self._highlights[row] = list(spans) + list(self._highlights.get(row, []))
        except Exception:
            pass

    def get_line(self, line_index: int) -> Text:
        """Draw a divider line the cursor is not on as a full-width rule
        (Inc K, LLR-4402.6/7/18): the stored text keeps its underscores."""
        line = super().get_line(line_index)
        if line_index != self.selection.end[0] and is_divider(line.plain):
            w = self.scrollable_content_region.width
            t = Text("─" * max(w, len(line.plain)), end="", no_wrap=True)
            t.stylize(HEX["dim"])       # a span: a Text-level style is lost (P-V-1b)
            return t
        return line


class CaptureView(Screen[None]):
    """The `n` capture view (Inc K, HLR-4401): a full-screen notes pad beside a
    suggestion rail. Every pad key is a PRIORITY binding (P-V-2, LLR-4401.18),
    so the terminal form of `alt+<letter>` inserts nothing into the pad.
    `alt+enter` is not bound (R1-1); the divider key is `alt+l`. `ctrl+v` pastes
    the OS clipboard's text and `ctrl+c` copies the selection out to it (hotfix
    2026-11-05) — the same keys, through the same clipboard, as the editors."""

    BINDINGS = [Binding("escape", "close", "", priority=True),
                Binding("ctrl+v", "paste_text", "", priority=True),
                Binding("ctrl+c", "copy_text", "", priority=True),
                Binding("alt+d", "dump", "", priority=True),
                Binding("alt+o", "other", "", priority=True),
                Binding("alt+r", "recent", "", priority=True),
                Binding("alt+n", "new", "", priority=True),
                Binding("tab", "board", "", priority=True),
                Binding("alt+a", "review", "", priority=True),
                Binding("alt+i", "image", "", priority=True),
                Binding("alt+u", "undo", "", priority=True),
                Binding("alt+l", "divider", "", priority=True),
                Binding("alt+w", "wait", "", priority=True)]

    DEFAULT_CSS = """
    CaptureView { background: #0d1117; }
    #cap-head { height: 1; padding: 0 1; }
    #cap-main { height: 1fr; }
    #cap-left { width: 1fr; }
    #cap-hint { height: 1; padding: 0 1; }
    #cap-rail-box { width: 50; }
    #cap-rail { height: 1fr; padding: 0 1; }
    #cap-new { display: none; }
    #cap-new.on { display: block; }
    #cap-keys { dock: bottom; height: 1; padding: 0 1; background: #0b0f17; }
    CaptureView.-narrow #cap-main { layout: vertical; }
    CaptureView.-narrow #cap-rail-box { width: 1fr; height: 7; }
    """

    def compose(self) -> ComposeResult:
        # Re-read the store only when its stamp changed; never writes (LLR-4407.13).
        self._refreshed = self.app.inbox.refresh()
        self._rebuild_docs()
        # `_saved` is the store's pad; with a pending record the shown pad
        # differs, so the view is unsaved and its close writes (LLR-4407.42).
        self._saved = self.app.inbox.pad
        self._text = self.app.inbox.pad_now()
        self.choice = {}          # note text → option identity (ARCH-2)
        self._field = None
        self._field_lane = 0
        self._timer = None
        self._esc_armed = False
        self._quit_armed = False  # (SEC-5)
        yield Static(id="cap-head")
        with Horizontal(id="cap-main"):
            with Vertical(id="cap-left"):
                yield PadArea(self.app.inbox.pad_now(), id="cap-pad")
                yield Static(capture_hint(), id="cap-hint")
            with Vertical(id="cap-rail-box"):
                yield Static(id="cap-rail")
                yield Input(placeholder="project name", id="cap-new")
        yield Static(id="cap-keys")

    def on_mount(self) -> None:
        pad = self._pad()
        pad.focus()
        pad.move_cursor(pad.document.end)
        self.set_class(self.app.size.width < 100, "-narrow")
        app = self.app
        if app.inbox.load_report.get("unreadable") and not app._inbox_said:
            app._inbox_said = True
            backup = app.inbox.load_report["backup"]
            if app.inbox.load_report.get("read_failed"):
                self.notify("inbox.json could not be read right now; its notes merge back "
                            "on the next save.",
                            title="Capture", severity="warning", timeout=15, markup=False)
            elif backup:
                self.notify(f"inbox.json could not be read; it was copied to {Path(backup).name} "
                            f"and the pad starts empty.",
                            title="Capture", severity="warning", timeout=15, markup=False)
            else:
                self.notify("inbox.json could not be read and no copy could be kept; "
                            "the pad starts empty.",
                            title="Capture", severity="warning", timeout=15, markup=False)
        if self._refreshed is False:
            self.notify("inbox.json could not be read; the pad as loaded is kept.",
                        title="Capture", severity="warning", timeout=15, markup=False)
        self._paint()

    def on_resize(self, event) -> None:
        self.set_class(self.app.size.width < 100, "-narrow")
        self._paint()

    def on_screen_resume(self) -> None:
        # back on top after the review list: repaint at once.
        self._paint()

    def _pad(self) -> PadArea:
        return self.query_one("#cap-pad", PadArea)

    def action_paste_text(self) -> None:
        """`ctrl+v` (hotfix 2026-11-05): the OS clipboard's text lands at the
        pad's cursor — Textual's own paste reads the app-local clipboard, which
        starts empty, so before this binding the pad could never receive a
        paste."""
        target = self.app.focused
        if not isinstance(target, (Input, PadArea)):
            self.notify("Focus the pad to paste into.", title="Capture",
                        severity="warning", markup=False)
            return
        text = grab_clipboard_text()
        if not text:
            self.notify("Clipboard has no text.", title="Capture",
                        severity="warning", markup=False)
            return
        target.insert(text)

    def action_copy_text(self) -> None:
        """`ctrl+c` (hotfix 2026-11-05): the pad selection goes to the OS
        clipboard, so it can be pasted anywhere — Textual's native copy only
        reaches the app-local clipboard, which the rest of the world never
        sees."""
        target = self.app.focused
        if not isinstance(target, (Input, PadArea)):
            self.notify("Focus the pad to copy from.", title="Capture",
                        severity="warning", markup=False)
            return
        selected = target.selected_text
        if not selected:
            self.notify("Nothing selected to copy.", title="Capture",
                        severity="warning", markup=False)
            return
        if stash_clipboard_text(selected):
            self.notify(f"Copied {len(selected)} characters.", title="Capture",
                        severity="information", markup=False)
        else:
            self.notify("The clipboard could not be written.", title="Capture",
                        severity="warning", markup=False)

    def _rebuild_docs(self) -> None:
        """One corpus over every board `board_lanes` returns (Inc K, ARCH-6,
        LLR-4403.23/24): idf, vectors and norms built once; the hit cache is
        valid only for these documents."""
        self.lanes, self.ids = board_lanes(self.app)
        self.docs = corpus(self.lanes, self.app.marks.marks)
        self.unread = sum(1 for lane in self.lanes if lane[2] is None)
        self._hits = {}

    def _key(self, opt):
        """An option's identity (Inc K, ARCH-2; incD2 R-E1-7; incD4
        E3-incD4-19): `option_key`'s one identity — `(board path, project id,
        task id)` for a task hit, `(board path, project id)` for a project hit,
        or the new-project sentinel — never an index. The task id is what lets
        two hits of one project be chosen one at a time."""
        return option_key(opt)

    def options_for(self, text):
        """A note's options, its hits computed at most once per distinct text
        while the documents are unchanged (LLR-4403.21); scored on the note's
        title + notes, image lines left out (P-T-4, LLR-4403.28)."""
        hits = self._hits.get(text)
        if hits is None:
            nt = note_task(text)
            hits = suggest_all(nt.title + "\n" + nt.notes, self.docs)
            self._hits[text] = hits
        return options(hits)

    def chosen(self, text):
        """The chosen option for a note's text: the option whose identity equals
        the stored one, else the top choice (ARCH-2 — an identity no longer
        among the options falls back to the top, never a stale index)."""
        opts = self.options_for(text)
        want = self.choice.get(text)
        for o in opts:
            if self._key(o) == want:
                return o
        return opts[0]

    def _unsaved(self) -> bool:
        return strip_controls(self._text) != self._saved or bool(self.app.inbox.pending)

    def _replace_pad(self, pad, text, row=None, col=0):
        """Set the pad text and keep or clamp the cursor (P-S-8)."""
        if row is None:
            row, col = pad.cursor_location
        lines = text.split("\n")
        new_row = min(row, len(lines) - 1)
        new_col = min(col, len(lines[new_row]))
        pad.text = text
        pad.move_cursor((new_row, new_col))
        self._text = text

    def _paint(self) -> None:
        pad = self._pad()
        parts = note_parts(pad.text)
        notes = [p for p in parts if p.is_note]
        at = note_at(pad.text, pad.cursor_location[0])
        cur = notes.index(at) if at is not None else None
        w = self.app.size.width
        wide = w >= 100
        today = datetime.now().date()
        rail_notes = []
        for p in notes:
            opts = self.options_for(p.text)
            nt = note_task(p.text)
            pair = wait_of(p.text)
            wait = None
            if pair is not None:
                key = wait_key(p.text)
                raw = self.app.inbox.wait_seen.get(key) if key is not None else None
                try:
                    first = date.fromisoformat(raw) if isinstance(raw, str) else today
                except ValueError:
                    first = today        # a hostile entry reads as seen today
                wait = (pair[1], wait_since_label(first, today))
            rail_notes.append(RailNote(nt.title, len(nt.images), opts,
                                       self.chosen(p.text), self._hits[p.text],
                                       len(nt.urls), wait))
        # R-E3-10: the started note (no title line) counts in the head, never in
        # the rail; it has no chosen destination and so is loose.
        head_notes = list(rail_notes)
        if note_count(pad.text) > len(head_notes):
            head_notes.append(RailNote("", 0, None, None, [], 0, None))
        projects = {}
        for lane in self.lanes:
            board = lane[2]
            if board is None:
                continue
            for project in board.projects:
                if isinstance(project.id, str):     # R-E5-6: a hostile id never breaks the view
                    projects[project.id] = (project.name, project.color)
        recent = recent_rows(self.app.inbox.dumped, projects, datetime.now())
        self.query_one("#cap-head", Static).update(
            capture_head(*head_counts(head_notes), self.unread, w - 2))
        self.query_one("#cap-rail", Static).update(
            rail_rows(rail_notes, cur, 48 if wide else max(1, w - 2), wide, recent))
        keys = self.query_one("#cap-keys", Static)
        if self._field is None:
            keys.update(key_line(CAPTURE_KEYS, w - 2))
        else:
            keys.update(key_line([("↵", f"create on {self.lanes[self._field_lane][0]} + dump"),
                                  ("⇥", "board"), ("esc", "back")], w - 2))
        self._notice_divider()

    def _notice_divider(self) -> None:
        """The one-time divider notice (Inc K, LLR-4402.13/14/15): shown when a
        divider line is first drawn as a rule (the cursor not on it), persisted
        in the store; a failed flag write is said, and the session flag keeps it
        to once."""
        if self.app.inbox.divider_notice or self.app._divider_said:
            return
        pad = self._pad()
        cursor_row = pad.cursor_location[0]
        for i, line in enumerate(pad.text.split("\n")):
            if is_divider(line) and i != cursor_row:
                self.app._divider_said = True
                self.notify("That ____ line divides notes: the text above and below it "
                            "dump as two tasks. alt+l inserts one.",
                            title="Capture", severity="information", timeout=15, markup=False)
                try:
                    self.app.inbox.mark_notice()
                except OSError as e:
                    self.notify(f"inbox.json could not be saved: {e}", title="Capture",
                                severity="warning", timeout=15, markup=False)
                return

    def _idle(self) -> None:
        """The store-write debounce (F-7): 1.0 s after the last change."""
        self._timer = None
        self._flush()
        self._paint()

    def on_text_area_changed(self, event) -> None:
        self._text = self._pad().text
        self._esc_armed = False
        self._quit_armed = False
        if self._timer is not None:
            self._timer.stop()
        self._timer = self.set_timer(1.0, self._idle)
        self._paint()

    def on_text_area_selection_changed(self, event) -> None:
        self._esc_armed = False
        self._quit_armed = False
        self._paint()

    def _flush(self) -> bool:
        """The one pad write (Inc K, LLR-4407.15/18/21/22/23/37). G-S applies the
        Inbox's pending records and drops first (ARCH-4). Stops any pending
        autosave timer on clean no-op or successful write (inc12B, LLR-6210.1)."""
        if not self._unsaved():
            if self._timer is not None:
                self._timer.stop()
                self._timer = None
            return True
        pad = self._pad()
        text = strip_controls(pad.text)
        try:
            res = self.app.inbox.write_pad(text)
        except OSError as e:
            self.notify(f"inbox.json could not be saved: {e}", title="Capture",
                        severity="warning", timeout=15, markup=False)
            return False
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        self._saved = res.pad
        if res.written and res.pad != pad.text:
            self._replace_pad(pad, res.pad)
        if res.union:
            self.notify("inbox.json changed in another window: its notes were merged "
                        "into the pad.", title="Capture", severity="warning",
                        timeout=15, markup=False)
        return True

    def on_unmount(self) -> None:
        """A last write on close/exit (LLR-4407.17): reads `self._text`, never the
        PadArea (P-V-4 — its children are already gone)."""
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        if self._unsaved():
            try:
                self.app.inbox.write_pad(strip_controls(self._text))
            except (OSError, ValueError):
                pass

    def _lane_of_open_board(self) -> int:
        for i, lane in enumerate(self.lanes):
            if lane[2] is not None and lane[2] is self.app.board:
                return i
        return 0

    def _open_field(self, part) -> None:
        self._field = part.text
        self._field_lane = self._lane_of_open_board()
        notes = [p for p in note_parts(self._pad().text) if p.is_note]
        k = notes.index(part) + 1
        field = self.query_one("#cap-new", Input)
        field.border_title = Text(f"New project for note {k}")
        field.value = ""
        field.add_class("on")
        field.focus()
        self._paint()

    def _close_field(self) -> None:
        field = self.query_one("#cap-new", Input)
        field.remove_class("on")
        field.value = ""
        self._field = None

    def action_close(self) -> None:
        """`esc` (LLR-4401.4, LLR-4404.27, LLR-4407.24/25): close the name field
        first, else write then close; a failed write warns and arms esc."""
        if self._field is not None:
            self._close_field()
            self._pad().focus()
            self._paint()
            return
        if self._unsaved():
            if self._esc_armed:
                if self._timer is not None:
                    self._timer.stop()
                    self._timer = None
                self.app.pop_screen()
                return
            if self._flush():
                self.app.pop_screen()
                return
            self._esc_armed = True
            self.notify("inbox.json could not be saved — esc again closes without saving.",
                        title="Capture", severity="warning", timeout=15, markup=False)
            return
        self.app.pop_screen()

    def action_divider(self) -> None:
        """`alt+l` (Inc K, LLR-4402.9/10/17): a `____` line after the cursor's
        line, the cursor at the start of the new empty line after it."""
        if self._field is not None:
            return
        pad = self._pad()
        row = pad.cursor_location[0]
        line = pad.document.get_line(row)
        if line.strip() == "":
            pad.replace("____\n", (row, 0), (row, len(line)))
            pad.move_cursor((row + 1, 0))
        else:
            pad.insert("\n____\n", (row, len(line)))
            pad.move_cursor((row + 2, 0))

    def action_wait(self) -> None:
        """`alt+w` (incD3, HLR-5522, R-E1-12, LLR-5522.1–.4): the cursor's note
        gains a `wait ` line after its last non-blank line and the cursor lands
        after it; a note that already waits is refused, and no note under the
        cursor keeps the shipped refusal. The name field keeps the key inert."""
        if self._field is not None:
            return
        pad = self._pad()
        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        if wait_of(part.text) is not None:
            self.notify("This note already waits.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        j = part.end
        while j >= part.start and pad.document.get_line(j).strip() == "":
            j -= 1
        if j < part.start:
            j = part.end
        line = pad.document.get_line(j)
        pad.insert("\nwait ", (j, len(line)))
        pad.move_cursor((j + 1, 5))

    def action_dump(self) -> None:
        """`alt+d` (Inc K, LLR-4404.18/28/30): dump the cursor's note."""
        if self._field is not None:
            return
        pad = self._pad()
        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        self.dump_part(part, quiet=False)

    def dump_part(self, part, quiet=False, target=None, rebuild=True) -> bool:
        """The one dump path of `alt+d` and the review list's `d` (Inc K,
        LLR-4404.29, LLR-4406.17; incD2 R-E1-8, R-E1-32): `target` is the review
        list's fixed option. A task option appends to that task (`_append`); a
        project option or `+ new project` keeps the shipped path."""
        if note_task(part.text).title == "":
            self.notify("This note has no text line for a title.", title="Capture",
                        severity="warning", timeout=10, markup=False)
            return False
        ch = target if target is not None else self.chosen(part.text)
        if ch is None:
            if quiet:
                return False
            self._open_field(part)
            return False
        if getattr(ch.doc, "task_id", ""):
            return self._append(part, ch, quiet, rebuild)
        return self._dump(part, ch.doc.board_path, ch.doc.board_name, ch.doc.project_id,
                          None, quiet, ch.doc.project_name, rebuild)

    def _append(self, part, hit, quiet, rebuild=True) -> bool:
        """The app-side append (incD2, I-D2-1, R-E1-8, HLR-5513).

        Calls `append_note` with the hit's board and task id; a refusal shows its
        notice verbatim, the not-open arm worded here from the hit's title (the
        task may be gone, so the hit is the only place its title survives,
        E3-incD2-3). On success the note leaves the pad, the append's record goes
        to the store, the toast counts the block's lines minus the separator and
        the URLs added, and a missing pad image shows the dump's notice. The
        `rebuild` flag is forwarded, so the review list rebuilds once
        (E3-incD2-17)."""
        app = self.app
        doc = hit.doc
        board_path = Path(doc.board_path)
        target = DumpTarget(board_path, doc.board_name,
                            live=(app.board if board_path.resolve()
                                  == Path(app.board.path).resolve() else None))
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        out = append_note(target, doc.task_id, part.text, app.inbox.images_dir)
        if not out.ok:
            notice = out.notice
            if notice is None:
                notice = f"{doc.task_title} is no longer open — nothing filed."
            self.notify(notice, title="Capture", severity="warning", timeout=15,
                        markup=False)
            return False
        pad = self._pad()
        new, row = without_note(pad.text, part)
        entry = append_entry_for(out, part.text, doc.board_path, datetime.now())
        wrote_store = True
        try:
            res = app.inbox.write_pad(strip_controls(new), record=entry)
        except OSError as e:
            wrote_store = False
            self._replace_pad(pad, new, row=row, col=0)
            if self._timer is not None:
                self._timer.stop()
            self._timer = self.set_timer(1.0, self._idle)
            self.notify(f"{out.title} · {doc.board_name} got the note, but inbox.json "
                        f"could not be saved: {e} — it is retried at the next save.",
                        title="Capture", severity="warning", timeout=30, markup=False)
        else:
            self._saved = res.pad
            if res.pad != pad.text:
                self._replace_pad(pad, res.pad, row=row, col=0)
            if res.union:
                self.notify("inbox.json changed in another window: its notes were merged "
                            "into the pad.", title="Capture", severity="warning",
                            timeout=15, markup=False)
        if not quiet and wrote_store:
            lines = len(out.block.split("\n")) - 1
            links = len(out.urls)
            line_word = "line" if lines == 1 else "lines"
            link_word = "link" if links == 1 else "links"
            self.notify(f"Added to {out.title} · {out.project_name} — {lines} "
                        f"{line_word}, {links} {link_word} · alt+u undo",
                        title="Capture", severity="information", timeout=10,
                        markup=False)
        if out.missing:
            self.notify(f"{len(out.missing)} image(s) not found: {', '.join(out.missing)}",
                        title="Capture", severity="warning", timeout=15, markup=False)
        if target.live is not None:
            app.refresh_view()
        if rebuild:
            self._rebuild_docs()
        self._paint()
        return True

    def _dump(self, part, path, board, project_id, new_name, quiet, project_name="",
              rebuild=True) -> bool:
        """One note into one task (Inc K, HLR-4404): G-S does the board write; a
        successful board save whose store write fails keeps a pending record and
        the pad still loses the note (ARCH-4, LLR-4407.40)."""
        app = self.app
        target = DumpTarget(path, board,
                            live=(app.board if Path(path).resolve() == Path(app.board.path).resolve()
                                  else None))
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        out = dump_note(target, project_id, new_name, part.text, app.inbox.images_dir,
                        project_name)
        if not out.ok:
            self.notify(out.notice, title="Capture", severity="warning", timeout=15,
                        markup=False)      # G-S's refusal text, shown verbatim (P-V-13)
            return False
        pad = self._pad()
        new, row = without_note(pad.text, part)
        entry = entry_for(out, part.text, path, datetime.now())
        wrote_store = True
        try:
            res = app.inbox.write_pad(strip_controls(new), record=entry)
        except OSError as e:
            wrote_store = False
            self._replace_pad(pad, new, row=row, col=0)
            if self._timer is not None:
                self._timer.stop()
            self._timer = self.set_timer(1.0, self._idle)
            self.notify(f"{out.project_name} · {board} got the task, but inbox.json could not "
                        f"be saved: {e} — it is retried at the next save.",
                        title="Capture", severity="warning", timeout=30, markup=False)
        else:
            self._saved = res.pad
            if res.pad != pad.text:
                self._replace_pad(pad, res.pad, row=row, col=0)
            if res.union:
                self.notify("inbox.json changed in another window: its notes were merged "
                            "into the pad.", title="Capture", severity="warning",
                            timeout=15, markup=False)
        if not quiet and wrote_store:
            self.notify(f"Dumped → {out.project_name} · {board}   ·   alt+u undo",
                        title="Capture", severity="information", timeout=10, markup=False)
        if out.missing:
            self.notify(f"{len(out.missing)} image(s) not found: {', '.join(out.missing)}",
                        title="Capture", severity="warning", timeout=15, markup=False)
        if target.live is not None:
            app.refresh_view()
        if rebuild:
            self._rebuild_docs()
        self._paint()
        return True

    def _where(self, board_path, project_id):
        """Names for an undo notice (LLR-4405.9/15): the lane's name for the
        stored board path (a string test, SEC-8), else `name_for`; the project's
        name on that board when readable, else its id (P-V-8: ids only)."""
        norm = os.path.normcase(os.path.abspath(board_path))
        for lane in self.lanes:
            if lane[2] is not None and os.path.normcase(os.path.abspath(str(lane[2].path))) == norm:
                for project in lane[2].projects:
                    if project.id == project_id:
                        return project.name, lane[0]
                return project_id, lane[0]
        return project_id, name_for(board_path)

    def action_other(self) -> None:
        """`alt+o` (Inc K, LLR-4404.16/17): the next option's identity, wrapping
        after the last (ARCH-2)."""
        if self._field is not None:
            return
        pad = self._pad()
        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        opts = self.options_for(part.text)
        i = opts.index(self.chosen(part.text))
        self.choice[part.text] = self._key(opts[(i + 1) % len(opts)])
        self._paint()

    def action_recent(self) -> None:
        """`alt+r` (incD4, HLR-5535, LLR-5535.1/.3/.4; R-E1-41): open the Added
        list with its cursor on the newest kept filing's task. With no kept
        filing, or a target the list does not hold (archived, deleted, or on a
        board it could not read), the list opens with no target, on its first
        row, silently."""
        if self._field is not None:
            return
        entry = self.app.inbox.last_dump(datetime.now())
        target = (entry["board"], entry["task"]) if entry is not None else None
        self.app.push_screen(AddedList(target))

    def action_new(self) -> None:
        """`alt+n` (Inc K, LLR-4404.19/20/28): open the name field for the note."""
        if self._field is not None:
            return
        pad = self._pad()
        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        if note_task(part.text).title == "":
            self.notify("This note has no text line for a title.", title="Capture",
                        severity="warning", timeout=10, markup=False)
            return
        self._open_field(part)

    def action_board(self) -> None:
        """`tab` while the name field is open (P-V-1, LLR-4404.21): the next
        readable board, wrapping; closed → nothing."""
        if self._field is None:
            return
        n = len(self.lanes)
        for step in range(1, n + 1):
            i = (self._field_lane + step) % n
            if self.lanes[i][2] is not None:
                self._field_lane = i
                break
        self._paint()

    def on_input_submitted(self, event) -> None:
        """`enter` in the name field (Inc K, LLR-4404.23/25/26): create the
        project and dump the note in one board write; a refusal keeps the field
        open (G-S's text, verbatim)."""
        pad = self._pad()
        part = next((p for p in note_parts(pad.text) if p.is_note and p.text == self._field),
                    None)
        if part is None:
            self._close_field()
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        lane = self.lanes[self._field_lane]
        ok = self._dump(part, lane[2].path, lane[0], None, event.value, quiet=False,
                        project_name="")
        if ok:
            self._close_field()
            pad.focus()

    def action_review(self) -> None:
        """`alt+a` (Inc K, LLR-4406.1/14): the batch review list over the pad's
        notes as they are now."""
        if self._field is not None:
            return
        pad = self._pad()
        notes = [p.text for p in note_parts(pad.text) if p.is_note]
        if not notes:
            self.notify("No notes to review.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        self.app.push_screen(ReviewList(self, notes))

    def action_image(self) -> None:
        """`alt+i` (Inc K, LLR-4408.4/5/6/7/8): attach the clipboard's image as
        `img: ` lines after the note's last line, then write the store at once."""
        if self._field is not None:
            return
        pad = self._pad()
        part = note_at(pad.text, pad.cursor_location[0])
        if part is None:
            self.notify("No note under the cursor.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        res = attach_images(self.app.inbox.images_dir, grab_clipboard_image())
        if res.notice:
            self.notify(res.notice, title="Capture", severity="warning", timeout=15,
                        markup=False)
            return
        if not res.names:
            return
        j = part.end
        while j >= part.start and pad.document.get_line(j).strip() == "":
            j -= 1
        if j < part.start:
            j = part.end
        line = pad.document.get_line(j)
        pad.insert("".join("\nimg: " + n for n in res.names), (j, len(line)))
        self._text = pad.text
        self._flush()

    def action_undo(self) -> None:
        """`alt+u` (Inc K, HLR-4405): undo the newest dumped entry (at most 7
        days old); the restored note returns at the pad's end."""
        if self._field is not None:
            return
        entry = self.app.inbox.last_dump(datetime.now())
        if entry is None:
            self.notify("Nothing to undo.", title="Capture", severity="warning",
                        timeout=10, markup=False)
            return
        norm = os.path.normcase(os.path.abspath(entry["board"]))
        lane = next((ln for ln in self.lanes if ln[2] is not None
                     and os.path.normcase(os.path.abspath(str(ln[2].path))) == norm), None)
        if lane is None:
            self.notify(f"{entry['board']} is not a known board — nothing undone.",
                        title="Capture", severity="warning", timeout=15, markup=False)
            return
        live = self.app.board if lane[2] is self.app.board else None
        if entry.get("kind") == "append":
            self._undo_append_entry(entry, live)
            return
        out = undo_dump(entry, live, self.app.inbox.images_dir)
        board = self._where(entry["board"], entry["project"])[1]
        if out.state == "changed":
            self.notify(f"{entry['title']} changed since the dump — undo left it.",
                        title="Capture", severity="warning", timeout=15, markup=False)
            return
        if out.state == "needed":
            self.notify(f"Another task depends on {entry['title']} — undo left it.",
                        title="Capture", severity="warning", timeout=15, markup=False)
            return
        if out.state == "failed":
            self.notify(f"{board} could not be changed: {out.notice} — nothing undone.",
                        title="Capture", severity="warning", timeout=15, markup=False)
            return
        pad = self._pad()
        new = with_note(pad.text, out.note_text)
        saved = False
        try:
            res = self.app.inbox.write_pad(strip_controls(new),
                                           drop=dict(entry, text=out.note_text))
            saved = True
        except OSError as e:
            self._replace_pad(pad, new)
            self.notify(f"inbox.json could not be saved: {e}", title="Capture",
                        severity="warning", timeout=15, markup=False)
        if saved:
            self._saved = res.pad
            if res.pad != pad.text:
                self._replace_pad(pad, res.pad)
            if res.union:
                self.notify("inbox.json changed in another window: its notes were merged "
                            "into the pad.", title="Capture", severity="warning",
                            timeout=15, markup=False)
        if out.state == "gone":
            self.notify(f"{entry['title']} is gone — the note is back in the pad.",
                        title="Capture", severity="warning", timeout=15,
                        markup=False)
        else:
            self.notify(f"Undone: {entry['title']} left {board}; the note is back in the pad.",
                        title="Capture", severity="information", timeout=10, markup=False)
        if live is not None:
            self.app.refresh_view()
        self._rebuild_docs()
        self._paint()

    def _undo_append_entry(self, entry, live) -> None:
        """`alt+u` over an append record (incD2, R-E1-9, R-E1-25, R-E1-31,
        E3-incD2-21): `undo_append` removes exactly what the filing added.

        `changed` shows the refusal and puts the note back only; `gone` puts the
        note back and says so; a record `Inbox._entry` rejected shows
        `Nothing to undo.`; a failed board write shows the dump's notice. Every
        arm that puts the note back drops the record from the store."""
        app = self.app
        board = self._where(entry["board"], entry["project"])[1]
        out = undo_append(entry, live, app.inbox.images_dir)
        if out.state == "failed":
            if out.notice is None:
                self.notify("Nothing to undo.", title="Capture", severity="warning",
                            timeout=10, markup=False)
            else:
                self.notify(f"{board} could not be changed: {out.notice} "
                            "— nothing undone.", title="Capture", severity="warning",
                            timeout=15, markup=False)
            return
        if out.state == "changed":
            self.notify("The task changed since — nothing undone.", title="Capture",
                        severity="warning", timeout=15, markup=False)
        pad = self._pad()
        new = with_note(pad.text, out.note_text)
        saved = False
        try:
            res = app.inbox.write_pad(strip_controls(new),
                                      drop=dict(entry, text=out.note_text))
            saved = True
        except OSError as e:
            self._replace_pad(pad, new)
            self.notify(f"inbox.json could not be saved: {e}", title="Capture",
                        severity="warning", timeout=15, markup=False)
        if saved:
            self._saved = res.pad
            if res.pad != pad.text:
                self._replace_pad(pad, res.pad)
            if res.union:
                self.notify("inbox.json changed in another window: its notes were merged "
                            "into the pad.", title="Capture", severity="warning",
                            timeout=15, markup=False)
        if out.state == "gone":
            self.notify(f"{entry['title']} is gone — the note is back in the pad.",
                        title="Capture", severity="warning", timeout=15, markup=False)
        elif out.state == "undone":
            self.notify(f"Undone: {entry['title']} was appended to {board}; the note "
                        "is back in the pad.", title="Capture", severity="information",
                        timeout=10, markup=False)
        if live is not None:
            app.refresh_view()
        self._rebuild_docs()
        self._paint()


class ReviewList(ModalScreen[None]):
    """`alt+a`'s batch review (Inc K, HLR-4406, variant C): one row per note;
    `d` dumps every checked row in pad order with its option fixed before the
    first dump (ARCH-2, LLR-4406.17), then rebuilds the corpus once."""

    BINDINGS = [Binding("escape", "back", "", priority=True),
                Binding("up", "move(-1)", "", priority=True),
                Binding("down", "move(1)", "", priority=True),
                Binding("space", "toggle", "", priority=True),
                Binding("o", "other", "", priority=True),
                Binding("d", "dump", "", priority=True),
                Binding("u", "undo", "", priority=True)]

    DEFAULT_CSS = """
    ReviewList { align: center middle; }
    #rv-box { width: 96%; max-width: 112; height: auto; max-height: 90%;
              background: #0b0f17; border: round #334154; border-title-color: #e6edf7;
              border-title-style: bold;
              padding: 0 1; }
    #rv-body { height: auto; }
    """

    def __init__(self, view, texts):
        super().__init__()
        self.view = view
        self.texts = texts
        self.sel = 0
        self.on = []

    def compose(self) -> ComposeResult:
        box = Vertical(id="rv-box")
        box.border_title = "Review · dump checked"
        with box:
            yield Static(id="rv-body")

    def on_mount(self) -> None:
        self.styles.background = Color(13, 17, 23, 0.6)   # P-V-9
        self.sel = 0
        self.on = [self.view.chosen(t) is not None for t in self.texts]
        self._paint()

    def _paint(self) -> None:
        body = self.query_one("#rv-body", Static)
        width = body.content_size.width or (self.app.size.width - 10)
        rows = [ReviewRow(note_task(t).title, self.view.chosen(t), self.on[i])
                for i, t in enumerate(self.texts)]
        body.update(review_rows(rows, self.sel, width))

    def action_move(self, delta: int) -> None:
        self.sel = max(0, min(len(self.texts) - 1, self.sel + delta))
        self._paint()

    def action_toggle(self) -> None:
        t = self.texts[self.sel]
        if self.view.chosen(t) is None:
            self.notify("Needs a name: alt+n in the pad.", title="Capture",
                        severity="warning", timeout=10, markup=False)
            return
        self.on[self.sel] = not self.on[self.sel]
        self._paint()

    def action_other(self) -> None:
        """`o`: the next option's identity, stored in the shared dict exactly as
        CaptureView.action_other does (ARCH-2)."""
        t = self.texts[self.sel]
        opts = self.view.options_for(t)
        i = opts.index(self.view.chosen(t))
        self.view.choice[t] = self.view._key(opts[(i + 1) % len(opts)])
        if self.view.chosen(t) is None:
            self.on[self.sel] = False
        self._paint()

    def action_dump(self) -> None:
        """`d`: dump every checked row in pad order; the targets are fixed before
        the first dump, and the corpus rebuilds once after the batch
        (ARCH-2, LLR-4406.17, LLR-4403.24)."""
        checked = [t for t, on in zip(self.texts, self.on) if on]
        targets = {t: self.view.chosen(t) for t in checked}
        k = 0
        pad = self.view._pad()
        for t in checked:
            part = next((p for p in note_parts(pad.text) if p.is_note and p.text == t),
                        None)
            if part is None:
                continue
            if self.view.dump_part(part, quiet=True, target=targets[t], rebuild=False):
                k += 1
        if k > 0:
            self.view._rebuild_docs()
        self.notify(f"Dumped {k} of {len(checked)} checked", title="Capture",
                    severity="information", timeout=10, markup=False)
        self.dismiss(None)

    def action_undo(self) -> None:
        """`u`: undo the newest dump (as `alt+u`) and rebuild the rows."""
        self.view.action_undo()
        pad = self.view._pad()
        new_texts = [p.text for p in note_parts(pad.text) if p.is_note]
        old_texts = self.texts
        old_on = self.on
        self.on = []
        for t in new_texts:
            if t in old_texts:
                self.on.append(old_on[old_texts.index(t)])
            else:
                self.on.append(self.view.chosen(t) is not None)
        self.texts = new_texts
        self.sel = max(0, min(len(self.texts) - 1, self.sel))
        self._paint()

    def action_back(self) -> None:
        self.dismiss(None)


# Textual's own commands the palette does not re-list (E3-R0-12): `Quit` is the seat's `q`;
# `Maximize`/`Minimize` would act on a screen whose `esc` closes it instead.
PALETTE_DROPPED = ("Quit", "Maximize", "Minimize")
# the seat actions the shipped `check_action` lets act while another screen is on the stack
SCREEN_KEYS = ("agenda_all", "people_directory", "marks_manager", "added_list", "capture")
PALETTE_SCREEN_KEYS = ("quit",) + SCREEN_KEYS
# screens whose letters are typed text: over them the palette runs `q` alone (R-E3-B9-2)
PALETTE_TEXT_SCREENS = (CaptureView, PlanView)
PALETTE_TITLE = "Palette"


class SeatCommands(Provider):
    """The `ctrl+p` palette's one provider (HLR-5901, HLR-5902): every seat row, generated
    from `KEYMAP`, then Textual's own commands but `Quit`, `Maximize` and `Minimize`."""

    def _seat(self):
        """(display text, plain text, help, command) of every seat row for this screen."""
        app = self.app
        home = isinstance(self.screen, BoardsHome)
        for key in palette_rows(app.view_mode, home=home):
            text = f"{key.show}  {key.label}"
            help_ = help_line(key)
            yield (key, Text(text), text, escape_markup(help_) if help_ else None,
                   partial(app.palette_run, key.action))

    def _textual(self):
        """(title, help, callback) of Textual's listed commands, sorted by title."""
        found = [c for c in self.app.get_system_commands(self.screen)
                 if c.title not in PALETTE_DROPPED]
        return sorted(found, key=lambda c: c.title)

    async def discover(self) -> Hits:
        for _key, shown, text, help_, command in self._seat():
            yield DiscoveryHit(shown, command, text=text, help=help_)
        for c in self._textual():
            yield DiscoveryHit(Text(c.title), c.callback, text=c.title, help=c.help)

    async def search(self, query: str) -> Hits:
        cleaned = clean_query(query)
        folded = fold_text(cleaned)
        if not folded:
            async for hit in self.discover():
                yield Hit(1, hit.display, hit.command, text=hit.text, help=hit.help)
            return
        for key, shown, text, help_, command in self._seat():
            tier = palette_tier(key, cleaned, folded)
            if tier:
                yield Hit(tier, shown, command, text=text, help=help_)
        for c in self._textual():
            tier = title_tier("", c.title, (), cleaned, folded)
            if tier:
                yield Hit(tier, Text(c.title), c.callback, text=c.title, help=c.help)


class TaskboardApp(App):
    """Frameless kanban desktop widget."""

    COMMANDS = {SeatCommands}

    CSS_PATH = "taskboard.tcss"
    CSS = """
    #statusbar { height: 3; }
    Toast { visibility: hidden; }
    """
    TITLE = "taskboard"

    # GENERATED, never hand-written: the same KEYMAP that draws the key bar.
    # A binding that is not in the seat does not exist, and a binding in the seat
    # is always on screen. (`priority=True` on tab and the arrows comes from the
    # seat too: tab must reach us instead of the screen's focus_next, and the
    # arrows must beat the focused VerticalScroll's own scrolling — pitfall A6.
    # `check_action` hands them all back to modals; see below.)
    BINDINGS = app_bindings()

    # the `H` export's one clock (D16): the `o` offer's 10 s are read here; tests replace it
    _report_clock = time.monotonic
    # the toast row's 6 s are measured here; tests replace it (incP0, E3-P0-12)
    _tray_clock = time.monotonic

    def __init__(self, board_path: str | Path | None = None, *,
                 team_sync_interval: float = 1800.0, registry: Registry | None = None):
        super().__init__()
        self.board = Board.load(board_path or default_board_path())
        # the boards this app knows (batch 2026-10-20-batch-01): `open_app` passes
        # the user's registry; an app built without one knows only its own board,
        # and that registry's file would sit beside the board, never in the home
        self.registry = registry or Registry.single(self.board.path)
        entry = self.registry.entry_for(self.board.path)
        self.board_id = entry.id if entry is not None else None
        # one people directory for every board, beside the registry: the home's
        # `~/.taskboard/people.json` (batch 2026-10-21-batch-01)
        self.people = Directory.load(self.registry.path.parent / PEOPLE_NAME)
        # one milestone-class directory for every board, beside the registry:
        # the home's `~/.taskboard/marks.json` (batch 2026-10-24-batch-01)
        self.marks = MarksDirectory.load(self.registry.path.parent / MARKS_NAME)
        # one inbox store for every board, beside the registry (Inc K, LLR-4407.1);
        # it lives on the app so a pending record survives closing the view
        self.inbox = Inbox.load(self.registry.path.parent / INBOX_NAME)
        self._inbox_said = False    # the load notice of LLR-4407.8, once per app
        self._divider_said = False  # the divider notice, once per session
        self._holidays_unavailable_said = False  # the holidays-off notice, once per session
        self._team_timer = None
        self.view_mode = "swimlanes"
        self.kanban_presentation = "grouped"
        self.kanban_sort = "project"       # session-level view state (LLR-003.2):
        self.kanban_group = "project"      # never persisted, survives view hops
        self.kanban_collapsed = False      # session-level too (LLR-007.1): THE
                                           # LAST phase only — a working posture,
                                           # not board data (§6.2 D-4)
        self.focus_presentation = "tiles"  # session-level (batch-07): tiles /
                                           # inspector / images
        self.lanes_presentation = "grid"   # session-level (batch-09): grid /
                                           # waves
        self.gantt_presentation = "stages" # session-level (batch-12 inc12A):
                                           # stages / tasks (all projects)
        self.focused_project_id: str | None = None   # session-level (LLR-008.1):
                                           # the kanban project focus — None off
        self._undo_stack: list[dict] = []  # session LIFO of pre-mutation
                                           # snapshots (LLR-010.1) — never a
                                           # file format, gone on restart
        self.plan_drafts: dict[tuple[str, str], dict] = {}   # the Plan's drafts (LLR-5847.3):
                                           # `(boards._key(board.path), project_id)` →
                                           # `{"text", "project"}`, session only
        self.show_archived = False
        self.search_query: str | None = None   # session-level filter (LLR-003.2)
        self.selected_task_id: str | None = None
        self._when_strip = None            # the one open WhenStrip or None
        self._when_task_id: str | None = None   # the task the strip opened for
        # the lens across boards (I-T3-1/I-T3-2): `lens_tag` is "*" or the tag
        # while a lens is on (None off); `_lens_home_board` is the real open
        # board behind it; `_lens_prev_selection` the task selected before the
        # no-lens → lens entry; `_lens_sources` the snapshot for recomposition.
        self.lens_tag: str | None = None
        self._lens_home_board: Board | None = None
        self._lens_prev_selection: str | None = None
        self._lens_sources: list | None = None
        # the stage gantt's ONE selection (R-E3-3, incG3): ("stage", project_id,
        # stage_id), ("task", task_id), ("entry", project_id, entry_id) or None,
        # in the ids of the board in scope; `_stage_rows` is the last stage
        # frame's row map (frame line -> key), empty outside the stage mode.
        self.stage_sel: tuple | None = None
        self._stage_rows: dict[int, tuple] = {}
        # the report `H` just wrote and when `o` stops opening it: (path, deadline)
        self._report_offer: tuple[Path, float] | None = None
        # the gantt group the selection is in, and the one before it: the
        # previous group stays open while it fits (answer UXV-2, HLR-207)
        self._gantt_group: str | None = None
        self._gantt_previous: str | None = None
        self._tick_n = 0                 # tick counter; gates the % 30 presence renewal
        self._last_render_date = date.today()   # the date of the last board render (R-E5-2)
        self._last_history_error: str | None = None  # suppress duplicate warnings
        # failures counted before this app started are never shown (LLR-5923.2)
        self._history_failures = history.FAILURES
        self.team_sync_interval = team_sync_interval
        self.team_state: TeamState | None = None
        self.team_filter: str = "equipo"   # session-level classification filter
        self._setup_state: dict | None = None   # staged team config while in setup view
        self._pre_setup_view: str = "swimlanes"
        self._presence = None              # this window's marker of the open board
        self._started_board: str | None = None   # the board key the start has run
                                           # for (batch 2026-10-24-batch-02, LLR-2702.1)
        self._followup_noticed = False     # the start toast was evaluated (incG4,
                                           # LLR-5731.3, incP0): once per app, never saved
        # the notice tray (batch 2026-12-18-batch-01, incP0): in memory only
        self.tray = Tray()
        self._tray_open = False
        self._tray_cursor = 0
        self._tray_live = LiveGroups()
        self._tray_lanes: list = []        # the last full read's lanes, and their board ids
        self._tray_lane_ids: list = []
        self._tray_parts: list = []        # each lane's live groups, parallel to the lanes
        self._tray_keys: list = []         # the panel's row keys as last synced
        self._tray_reads = 0               # how many full reads happened (once per event)
        self._tray_counted = None          # the open board as last counted (`_held_stamp`)
        self._unlisted_path = self.board.path if self.board_id is None else None
        # Variant A right-docked Project Info drawer (batch 2026-12-22-batch-01, inc11C)
        self._pinfo_open = False
        self._pinfo_pid: str | None = None
        self._hit_map: dict = {}
        self._last_click: tuple | None = None
        self._last_hover_hit: tuple | None = None
        self._drag: dict | None = None
        self._suppress_click: bool = False

    def _started_key(self) -> str:
        """The board the start record names: the registry id, or a stable key for an --open board."""
        return self.board_id if self.board_id is not None else f"unlisted:{self.board.path}"

    def _lens_on(self) -> bool:
        return self.lens_tag is not None and self._lens_home_board is not None

    def _real_board(self) -> Board:
        """The real open board behind a lens, or the board itself."""
        return self._lens_home_board if self._lens_on() else self.board

    def _lens_title(self) -> str:
        """`# <tag>` or `every board` — the lens title of a notice."""
        if self.lens_tag in (None, "*"):
            return "every board"
        return f"# {self.lens_tag}"

    # keys that act on the BOARD. They stay live on pushed screens (e.g. a
    # modal) and were indicated by nothing. FALSE, not None: Textual drops a
    # binding from `active_bindings` only on `is False`; None leaves it listed
    # and merely disabled, i.e. a legend entry that does nothing.
    BOARD_ACTIONS = frozenset({
        "add_task", "add_project", "manage_projects", "manage_phases",
        "details", "edit", "delete", "archive", "purge_done", "present",
        "toggle_archived", "open_url", "open_images", "clocks", "templates",
        "phase_move", "prio_cycle", "toggle_blocked", "link",
        "kanban_sort", "kanban_group", "collapse_toggle", "project_move",
        "focus_cycle", "focus_exit", "due_bump", "undo", "standup",
        "toggle_presentation", "cursor", "hmove",
        "pin_toggle", "project_pin_toggle", "milestone_toggle"})

    def check_action(self, action: str, parameters: tuple[object, ...]) -> bool | None:
        """While a modal is open, release the board's priority arrow/vim bindings
        so the modal's own widgets (e.g. the ProjectPicker list, Select dropdowns)
        receive them instead of moving the hidden board selection; `B` (`boards`)
        too, so the home never opens over another screen. While the home or the
        agenda of every board or the people directory or the marks manager or the
        added list is on the stack, it holds the keys: no action of the key seat
        but `quit` acts. `agenda_all`, `people_directory`, `marks_manager` and
        `added_list` are always allowed here: a pushed modal holds its own keys,
        so `A`, `@`, `#` and `N` act only on a non-modal screen."""
        if action == "capture" and any(isinstance(sc, BoardsHome) for sc in self.screen_stack):
            # Inc K, ARCH-3 / LLR-4401.19: under the home the open board is mounted
            # but not started, and a dump would save it before `_open_board`'s backup;
            # the home's own `n` is "new board" and answers first.
            return False
        if (getattr(self, "_when_strip", None) is not None
                and (action in SEAT_ACTIONS
                     or action in ("focus_next", "focus_previous",
                                   "escape", "tab", "shift+tab"))):
            # while the when strip is mounted only its own keys act: no key of
            # the seat and no Textual focus traversal (tab/shift+tab) fires
            # behind it (E3-S1-6; LLR-5659.1-.5).
            return False
        if action == "tray":
            # `y` is the tray's only on the main screen with no screen pushed over it and
            # no one-line strip open (HLR-5808): a modal's own `y` (yes) is its own
            return (len(self.screen_stack) == 1
                    and getattr(self, "_when_strip", None) is None)
        if action == "tag_lens":
            # `#` opens the tag picker only on the main screen in kanban/gantt
            # (LLR-5627.1, LLR-5621.1): never behind the home, the marks
            # manager, the picker, a modal or any pushed screen.
            return (len(self.screen_stack) == 1
                    and self.view_mode in ("kanban", "gantt"))
        if action in SEAT_ACTIONS and any(isinstance(sc, PostmortemView)
                                          for sc in self.screen_stack):
            # the postmortem holds the whole seat (R-E3-B9-20): no seat action but `quit` and
            # `command_palette` acts over it, `A` `@` `%` `N` `n` included; its own keys are
            # screen bindings, not seat actions
            return action in ("quit", "command_palette")
        if action in SCREEN_KEYS:
            # the main screen and the home (batch 2026-10-20-batch-03, 2026-10-21-batch-01,
            # 2026-10-24-batch-01, Inc L, Inc K): a pushed modal (the presentation among
            # them) holds its own keys, so `A`, `@`, `#`, `N` and `n` never reach past one
            return not any(isinstance(sc, ModalScreen) for sc in self.screen_stack)
        if action in SEAT_ACTIONS and any(isinstance(sc, (BoardsHome, AllBoardsAgenda,
                                                          PeopleDirectory, MarksManager,
                                                          AddedList, CaptureView,
                                                          PlanView))
                                          for sc in self.screen_stack):
            # the home holds the keys — and the modals over it (its form, its
            # confirmation, a board's start-up modal) keep their own: no key of
            # the main screen acts behind it (architect A-9); Textual's own
            # actions (focus_next for tab in a modal) are not the seat's. The
            # capture view holds the seat too (Inc K, LLR-4401.12).
            return action in ("quit", "command_palette")
        if (action in ("cursor", "hmove", "toggle_presentation", "boards",
                       "chain_toggle", "task_move_board")
                and len(self.screen_stack) > 1):
            # `boards` too: the home never opens over the presentation or a modal;
            # `chain_toggle`/`task_move_board` push nothing over another screen
            return False
        return True

    def compose(self) -> ComposeResult:
        with Viewport(id="viewport"):
            yield BoardView(id="board")
        with Vertical(id="statusbar"):     # ribbon + status line + key bar
            yield Ribbon(id="ribbon")
            yield StatusRow(id="statusrow")  # the outcome (`#statusline`) and `#counter`
            yield KeyBar(id="keybar")
        yield TrayPanel(id="tray")
        yield ProjectInfoDrawer(id="pinfo-drawer")

    def on_mount(self) -> None:
        self._label_board()
        if len(self.registry.active()) > 1 and self.board_id is not None:
            # FIRST: the home (batch 2026-10-20-batch-01); the board beneath it is
            # rendered but NOT started — no migration, sweep, presence, team start
            # or milestone offer runs until the user leaves the home (HD-1).
            self.push_screen(BoardsHome())
            self._mount_board(at_mount=True)
            self._warn_registry()
            return
        if self._open_board(at_mount=True):
            self._warn_registry()
            if self.board_id is None:
                n = len(self.registry.active())
                self.notify(f"Opened {strip_controls(str(self.board.path))} without adding it "
                            f"to the boards (--open). B lists the {n} "
                            f"board{'' if n == 1 else 's'}; this file is not one of them.",
                            title="Boards", timeout=15, markup=False)

    def on_unmount(self) -> None:
        withdraw(self._presence)          # this window leaves the board

    def _label_board(self) -> None:
        """The chip (HLR-2203): the open board's name and colour, only when more
        than one board is active; an unlisted board (`--open`, batch
        2026-10-20-batch-03) always, as `<name> · not listed`. While a lens is
        on, the lens label tuple stays and the directories are applied to both
        the lens board and the real open board (LLR-5623.3)."""
        lens_on = self._lens_on()
        self.board.people = self.people.people
        self.board.marks = self.marks.marks
        if lens_on:
            home = self._lens_home_board
            if home is not None and home is not self.board:
                home.people = self.people.people
                home.marks = self.marks.marks
            return
        entry = self.registry.get(self.board_id) if self.board_id else None
        if self.board_id is None:
            self.board.label = (f"{name_for(self.board.path)} · not listed", "pink")
            return
        self.board.label = ((entry.name, entry.color)
                            if entry is not None and len(self.registry.active()) > 1 else None)

    def _board_name(self) -> str:
        entry = self.registry.get(self.board_id) if self.board_id else None
        return entry.name if entry is not None else name_for(self.board.path)

    def _enter_presence(self) -> None:
        """This window's marker moves to the board just opened; another window's
        fresh marker of it is said once (batch 2026-10-20-batch-03, the round's item 8 A)."""
        others = open_elsewhere(self.board.path)
        withdraw(self._presence)
        self._presence = announce(self.board.path, datetime.now())
        if not others:
            return
        known = sorted(t for t in others if t is not None)
        since = ""
        if known:
            t = known[0]
            when = (f"{t:%H:%M}" if t.date() == date.today()
                    else f"{t:%b} {t.day} {t:%H:%M}")
            since = f" (since {when})" if len(others) == 1 else f" (the first since {when})"
        where = ("another taskboard window" if len(others) == 1
                 else f"{len(others)} other taskboard windows")
        self.notify(f"{self._board_name()} is already open in {where}{since}. Both save the "
                    "same file: the last save wins. Close one of them.",
                    title="Boards · open twice", severity="warning", timeout=30, markup=False)

    @staticmethod
    def move_team_ids(board: Board) -> set[str] | None:
        """The project ids `board`'s team configuration shares (HLR-2206): empty
        out of team mode (no `team_shared_dir`), None in team mode when its
        `team.json` cannot be read — read fresh, whatever `team_state` holds."""
        state = TeamState.from_settings(board.settings.get("team_shared_dir"))
        if state is None:
            return set()
        return state.team_project_ids() if state.load_config() else None

    def after_move(self, new_src: Board) -> None:
        """A project moved out (HLR-2206): the open board becomes the move's new
        source — its label kept — and the undo stack, whose snapshots name the
        moved tasks, is cleared."""
        new_src.label = self.board.label
        new_src.people = self.board.people
        new_src.marks = self.board.marks
        self.board = new_src
        self._undo_stack = []
        if self._pinfo_open and self._real_board().project_by_id(self._pinfo_pid) is None:
            self._pinfo_close()
        self.refresh_view()

    def action_boards(self) -> None:
        """`B`: the home."""
        self.push_screen(BoardsHome())

    def _bring(self, kind: type, make) -> None:
        """The screen of `kind` on top: the one already on the stack, the screens over
        it left, or a new one — `@` and `A` never pile up (code review CR-2 of
        increment 004)."""
        if any(isinstance(sc, kind) for sc in self.screen_stack):
            while not isinstance(self.screen, kind):
                self.pop_screen()
            return
        self.push_screen(make())

    def _refresh_directories(self) -> None:
        """HD-5: the directories re-read their files before a surface that names
        them opens; a failed re-read keeps the directory and is said once."""
        for directory, title in ((self.people, "People"), (self.marks, "Marks")):
            if directory.refresh() is False:
                self.notify(f"{directory.path.name} could not be read; the directory "
                            f"as loaded is kept.", title=title, severity="warning",
                            timeout=15, markup=False)

    def action_people_directory(self) -> None:
        """`@`: the people directory's view (batch 2026-10-21-batch-01)."""
        self._refresh_directories()
        self._bring(PeopleDirectory, PeopleDirectory)

    def action_marks_manager(self) -> None:
        """`%`: the milestone classes (batch 2026-10-24-batch-01, HLR-2606;
        key moved from `#` by I-T3-2, LLR-5627.1)."""
        self._refresh_directories()
        self._bring(MarksManager, MarksManager)

    # ---- the lens across boards (I-T3-1/I-T3-2) -----------------------------
    def action_tag_lens(self) -> None:
        """`#` in kanban/gantt: read every active board now, open the picker."""
        if self.view_mode not in ("kanban", "gantt") or len(self.screen_stack) > 1:
            return
        srcs = sources(self)
        rows = tag_rows(srcs)
        notices = tag_notices(srcs)
        self.push_screen(TagPicker(rows, self.lens_tag, notices), self._on_tag)

    def _on_tag(self, choice: str | None) -> None:
        """The picker's result: choose a tag (or `*`) composes the lens; cancel
        keeps everything as it was (LLR-5621.5/.6)."""
        if choice is None:
            return
        self.enter_lens(choice)

    def enter_lens(self, tag: str | None) -> None:
        """Compose the lens for `tag` (or `*`/None for every board), reading the
        other active boards again now (LLR-5622.1, LLR-5628.2)."""
        was_on = self._lens_on()
        if not was_on:
            self._lens_home_board = self._real_board()
            self._lens_prev_selection = self.selected_task_id
        stored = "*" if tag in (None, "*") else str(tag)
        compose_tag = None if stored == "*" else stored
        srcs = sources(self)
        self._lens_sources = srcs
        lens = compose(srcs, self.board_id, compose_tag)
        self.lens_tag = stored
        self.board = lens
        self._label_board()
        self.search_query = None
        self.focused_project_id = None
        self.selected_task_id = None
        self.stage_sel = None            # a new scope: no stage row selected (LLR-5727.7)
        self._select_first()
        self._refresh_keybar()
        self.refresh_view()
        for line in tag_notices(srcs):
            self.notify(line, title="Tags", severity="warning", markup=False)

    def leave_lens(self) -> None:
        """Leave the lens: restore the open board, its ordinary label and the
        pre-lens selection when that task still exists (LLR-5626.3). Writes
        nothing."""
        if not self._lens_on():
            return
        home = self._lens_home_board
        prev = self._lens_prev_selection
        self.board = home
        self.lens_tag = None
        self._lens_home_board = None
        self._lens_prev_selection = None
        self._lens_sources = None
        self._label_board()
        self.selected_task_id = prev if (prev is not None
                                         and home.task_by_id(prev) is not None) else None
        self.stage_sel = None            # the lens ids no longer resolve (LLR-5729.1)
        self._select_first()
        self.refresh_view()

    def recompose_lens(self) -> None:
        """Compose the lens again from the held `_lens_sources` snapshot and the
        open board as it now stands, never re-reading another board."""
        if not self._lens_on() or self._lens_sources is None:
            if self._lens_on():
                self.refresh_view()
            return
        before = self.board
        before_tasks = list(getattr(before, "tasks", []))
        sel_id = self.selected_task_id
        old_idx = next((i for i, t in enumerate(before_tasks) if t.id == sel_id), None)
        band = before_tasks[old_idx].project_id if old_idx is not None else None
        tag = None if self.lens_tag == "*" else self.lens_tag
        new = compose(self._lens_sources, self.board_id, tag)
        new_tasks = list(new.tasks)
        new_ids = [t.id for t in new_tasks]
        if sel_id is not None and old_idx is not None:
            same = [t for t in new_tasks if t.project_id == band]
            if same:
                pick = min((t.id for t in same),
                           key=lambda tid: abs(new_ids.index(tid) - old_idx))
            else:
                pick = new_ids[0] if new_ids else None
        else:
            pick = new_ids[0] if new_ids else None
        self.board = new
        self._label_board()
        self.selected_task_id = pick
        self._select_first()
        self.refresh_view()

    def _foreign_refusal(self) -> bool:
        """Refuse an edit key on another board's row, with the exact message
        (LLR-5624.1). Returns True when refused."""
        if not self._lens_on():
            return False
        task = self.selected_task
        if task is None:
            return False
        rec = origin(self.board, task)
        if rec is None or rec.own:
            return False
        msg = f"{clip(task.title, 40)} lives on {rec.board_name}. ↵ opens it there."
        self.notify(msg, title=self._lens_title(), severity="warning", markup=False)
        return True

    def _board_wide_refusal(self, verb: str) -> bool:
        """Refuse a board-wide key in a lens on any row (LLR-5624.4/.5)."""
        if not self._lens_on():
            return False
        msg = f"{verb} works on one board — esc leaves the lens first."
        self.notify(msg, title=self._lens_title(), severity="warning", markup=False)
        return True

    def action_agenda_all(self) -> None:
        """`A`: the agenda of every board (batch 2026-10-20-batch-03)."""
        self._bring(AllBoardsAgenda, AllBoardsAgenda)

    def action_added_list(self) -> None:
        """`N`: the added-order list of every board (Inc L, LLR-4303.2)."""
        self._bring(AddedList, AddedList)

    def action_capture(self) -> None:
        """`n`: the capture view (Inc K, LLR-4401.2)."""
        self._bring(CaptureView, CaptureView)

    def _retry_pending_once(self) -> None:
        """A-3 (SEC R2-1): one retry of a held pending store write, before a quit
        that has no capture view to guard; on failure the note stays recoverable
        with `alt+u` for 7 days."""
        if self.inbox.pending:
            try:
                self.inbox.write_pad(strip_controls(self.inbox.pad_now()))
            except OSError:
                pass

    async def action_quit(self) -> None:
        """`q` / `ctrl+q` (Inc K, SEC-5, LLR-4407.46/47): with the capture view
        holding an unsaved pad, write first; a failed write warns and arms, and
        a second quit exits without saving. Then, while a Plan draft waits, the quit question
        asks first (batch 2026-12-18-batch-01, HLR-5860, R-E4-B8-21)."""
        view = next((sc for sc in self.screen_stack if isinstance(sc, CaptureView)), None)
        guarded = False
        if view is not None and view._unsaved():
            # the capture view's guard acts first and as shipped; where it would quit (the pad
            # written, or armed) a waiting Plan draft is still asked about (R-E4-B8-21)
            if not view._quit_armed and not view._flush():
                view._quit_armed = True
                self.notify("inbox.json could not be saved — quit again exits without saving.",
                            title="Capture", severity="warning", timeout=15, markup=False)
                return
            guarded = True
        if any(getattr(sc, "is_quit_question", False) for sc in self.screen_stack):
            return                      # one question at a time (LLR-5860.5)
        names = self.waiting_drafts()
        if names:
            ask = ConfirmModal(quit_question(names), confirm=QUIT_CONFIRM)
            ask.is_quit_question = True

            def answered(yes) -> None:
                if yes:
                    if not guarded:
                        self._retry_pending_once()
                    self.exit()

            self.push_screen(ask, answered)
            return
        if not guarded:
            self._retry_pending_once()
        self.exit()

    def waiting_drafts(self) -> list[str]:
        """The project names of the Plan drafts that wait (R-OWN-8-3, LLR-5860.1): a draft waits
        when its text, outer whitespace ignored, is not empty and differs from its kept text,
        else from the empty text. The text of a Plan on the screen stack is read from its
        field, not from the entry. Insertion order of `plan_drafts`."""
        open_plans = {(sc.board_path, sc.project_id): sc
                      for sc in self.screen_stack if isinstance(sc, PlanView)}
        out: list[str] = []
        for key, entry in self.plan_drafts.items():
            view = open_plans.pop(key, None)
            text = view.field.text if view is not None else entry.get("text", "")
            if text.strip() and text.strip() != (entry.get("kept") or "").strip():
                out.append(entry.get("project", ""))
        for key, view in open_plans.items():        # typed, the draft not held yet
            text = view.field.text
            if text.strip():
                project = self.board.project_by_id(view.project_id)
                out.append(getattr(project, "name", ""))
        return out

    def _mount_board(self, at_mount: bool = False) -> None:
        """The read-only half of a board's start: first selection, the view, the clock.
        Runs at mount under the home too (HD-1: the home shows the board without starting it)."""
        self._select_first()
        self.refresh_view()
        self._apply_clock_settings()
        if at_mount:
            # ONE shared clock interval for the whole app (never per-widget).
            self.set_interval(TICK_SECONDS, self._tick)
        self._warn_if_rescued()

    def _open_board(self, at_mount: bool = False) -> bool:
        """The start a board gets — at mount, and again at every switch to
        another board (batch 2026-10-20-batch-01, LLR-2202.1). With the home shown
        at start the write half is deferred until the user leaves the home (HD-1,
        LLR-2702.1): the record below runs the start exactly once per board."""
        if self._started_board == self._started_key():
            return True            # this board's start already ran (LLR-2702.1)
        # FIRST, before any other write: the backup must hold the file as the
        # user left it (LLR-505.3) — the renumber notice and the sweep both save.
        if not self._migrate_links(at_switch=not at_mount):
            return False           # LLR-2702.4: the record stays pending; a later path retries
        self._announce_working_days()
        self._announce_holidays_unavailable()
        self._announce_renumbering()
        self._sweep_old_done()
        self._mount_board(at_mount)
        self._enter_presence()
        self._init_team_mode()
        # LAST: the one-time milestone offer covers whatever start opened (the
        # identity picker included) until it is answered (D-615)
        self._offer_milestones()
        # the follow-up notice: once per application start, never under the home
        # (batch 2026-12-17-batch-03, LLR-5731.1-.2; incP0 LLR-5807.1). No guard: a start
        # never runs with the home on the stack — at mount the home defers it (HD-1) and
        # every way off the home pops the home first (E4 mutfix, R-E4-B8-20)
        self._notify_followups()
        self._started_board = self._started_key()
        return True

    def _notify_followups(self) -> None:
        """The start moment (incG4, LLR-5731.3; incP0, HLR-5807): once per application
        run the live groups are read across every active board (without writing), the
        counter says them, and with at least one roadblock without follow-up the start
        toast row says how many. No notice is recorded and nothing is handed to the
        toolkit's notification list."""
        if self._followup_noticed:
            return
        self._followup_noticed = True
        self._tray_read(full=True)
        n = len(self._tray_live.silent)
        if n:
            self._show_toast(lambda room, main: start_toast_row(n, room, main))

    # ---- the notice tray (batch 2026-12-18-batch-01, incP0) -------------------
    def notify(self, message: str, *, title: str = "", severity: str = "information",
               timeout: float | None = None, markup: bool = True) -> None:
        """Every notification: downgrade malformed markup, control chars, or non-string
        messages to plain text before handing to the toolkit, then record in the tray,
        counter, and one toast row on top (HLR-5801, HLR-5803, LLR-6305.1, LLR-6305.2)."""
        safe_markup = bool(markup)
        if not isinstance(message, str):
            message = str(message)
            safe_markup = False
        elif safe_markup:
            if strip_controls(message) != message:
                safe_markup = False
            else:
                try:
                    to_content(message)
                except Exception:
                    safe_markup = False
        super().notify(message, title=title, severity=severity, timeout=timeout,
                       markup=safe_markup)
        tray = getattr(self, "tray", None)
        if tray is None:
            return
        notice = Notice(at=datetime.now(), severity=severity, source=source_of(title),
                        text=kept_text(message, safe_markup), board=self._board_name(),
                        seen=self._tray_open)
        tray.record(notice)
        self._tray_changed()
        self._show_toast(lambda room, main: toast_row(severity, notice.source, notice.text,
                                                      room, main))

    def _clock_cells(self) -> int:
        """`C`: the clock row's painted cells, the Ribbon's padding included."""
        for screen in self.screen_stack:
            for ribbon in screen.query(Ribbon):
                if ribbon.cells:
                    return ribbon.cells
        return 72

    def _show_toast(self, row_for) -> None:
        """One toast row across the whole stack (E3-P0-2): every other screen's row ends,
        then the screen on top shows `row_for(room, main)` on its toast seat — its clock
        row when it holds a `Ribbon`, else its last row (R-E3-B8-4). The `y` hint is for
        the main screen only (E3-P0-11). Before any screen exists, nothing.

        A row that ends under the top screen leaves that screen's layout at once, not on the
        screen's own update timer (on Windows a timer sleeps in a thread pool and can run
        late), so the top's next paint clears its cells; the new row waits for that paint:
        no frame holds both (CI windows-latest 2026-12-19, AT-5803)."""
        try:
            stack = self.screen_stack
            if not stack:
                return
            top = stack[-1]
            ended = False
            for screen in stack[:-1]:
                lines = list(screen.query(NoticeLine))
                shown = any(line.display for line in lines)
                for line in lines:
                    line.expire()
                if shown:
                    screen._refresh_layout()    # its update timer's pass (Textual 8.2.8, pinned)
                    ended = True
            width = top.size.width or self.size.width
            if not width:
                return
            row = row_for(toast_room(width, self._clock_cells()), len(stack) == 1)
            clock_seat = bool(top.query(Ribbon))
            lines = top.query(NoticeLine)
            if lines:
                line = lines.first()
            else:
                line = NoticeLine()
                top.mount(line)
            line.show_row(row, clock_seat, top, after_paint=ended)
        except Exception as exc:       # a toast row never breaks the call that raised it
            self.log.error(f"toast row failed: {exc!r}")

    def _repaint_counter(self) -> None:
        """The counter on every screen of the stack (`app.query` sees the top one only)."""
        for screen in self.screen_stack:
            for counter in screen.query(Counter):
                counter._paint()

    def _counter_text(self, screen, *, with_notice: bool = False) -> Text:
        """The counter as `Counter` on `screen` paints it now (or once an outcome notice is
        recorded when `with_notice=True`, I-10-4 / LLR-6004.1)."""
        live, stack = self._tray_live, self.screen_stack
        rows = with_notice or bool(self.tray.notices) or live.any
        y_part = rows and bool(stack) and screen is stack[0]
        return format_counter(len(live.silent), self.tray.unseen(), y_part,
                              screen.size.width - 2)

    def _tray_changed(self) -> None:
        """The tray's rows or counts changed: the counter on every screen, and the open
        panel keeps its cursor on the same row (the same notice or roadblock while it is
        still listed, else the same index, clamped: LLR-5811.4)."""
        self._repaint_counter()
        if not self._tray_open:
            return
        keys = self._tray_row_keys()
        old = getattr(self, "_tray_keys", [])
        key = old[self._tray_cursor] if 0 <= self._tray_cursor < len(old) else None
        if key in keys:
            self._tray_cursor = keys.index(key)
        else:
            self._tray_cursor = max(0, min(self._tray_cursor, len(keys) - 1))
        self._tray_keys = keys
        self._tray_refresh_panel()

    def _tray_rows(self) -> list[tuple[str, object]]:
        """The panel's rows in order: G1 (roadblocks, bad boards), G2, G3 (newest first)."""
        live = self._tray_live
        return ([("silent", x) for x in live.silent] + [("bad", b) for b in live.bad]
                + [("due", x) for x in live.due_today]
                + [("notice", n) for n in self.tray.notices])

    def _tray_row_keys(self) -> list[tuple]:
        out = []
        for kind, obj in self._tray_rows():
            if kind in ("silent", "due"):
                out.append((kind, obj.path, obj.project_id, obj.entry_id))
            elif kind == "bad":
                out.append((kind, obj.board))
            else:
                out.append((kind, id(obj)))
        return out

    def _tray_undo_notice(self) -> Notice | None:
        """The notice whose row ends ` · u undo`: the newest outcome while the main
        status line shows that outcome with its undo suffix; read at paint, never stored
        (E3-P0-10)."""
        lines = self.screen_stack[0].query("#statusline") if self.screen_stack else []
        if not lines:
            return None
        text, undo = lines.first(StatusLine).outcome
        if not undo or not text:
            return None
        text = kept_text(text, False)
        for n in self.tray.notices:
            if n.severity == "outcome":
                return n if n.text == text else None
        return None

    def _tray_panel_data(self):
        return (self._tray_live, self.tray.notices, self._tray_cursor, date.today(),
                self._tray_undo_notice())

    def _tray_panel(self) -> TrayPanel | None:
        stack = self.screen_stack
        found = stack[0].query(TrayPanel) if stack else []
        return found.first() if found else None

    def _tray_refresh_panel(self) -> None:
        panel = self._tray_panel()
        if panel is not None and self._tray_open:
            panel.refresh()

    def _tray_read(self, full: bool) -> None:
        """The live groups (HLR-5806). `full`: every active board read again, the open
        one as held and every other through `read_board_quiet` once (no write); else only
        the open board is recounted from memory, and only when it changed since it was
        last counted (E5-B8-1, LLR-5806.5), the other boards' groups kept."""
        today = date.today()
        open_board = self._real_board()
        stamp = _held_stamp(open_board, today)
        if full or not self._tray_lanes:
            self._tray_lanes = notice_lanes(self)
            self._tray_lane_ids = ([e.id for e in self.registry.active()]
                                   + ([None] if self.board_id is None else []))
            self._tray_parts = [live_groups([lane], today) for lane in self._tray_lanes]
            self._tray_reads += 1
        elif stamp == self._tray_counted:
            return                         # a repaint with no change: nothing to recount
        else:
            for i, (lane, bid) in enumerate(zip(self._tray_lanes, self._tray_lane_ids)):
                if bid == self.board_id:
                    self._tray_lanes[i] = (lane[0], lane[1], open_board, "")
                    self._tray_parts[i] = live_groups([self._tray_lanes[i]], today)
        self._tray_counted = stamp
        live = LiveGroups(tuple(r for p in self._tray_parts for r in p.silent),
                          tuple(r for p in self._tray_parts for r in p.due_today),
                          tuple(r for p in self._tray_parts for r in p.bad))
        if live != self._tray_live:
            self._tray_live = live
            self._tray_changed()

    def _tray_place(self, size=None) -> None:
        """Show the open panel: on the right (56 columns, `H - 3` rows) from 120 columns,
        over the whole board area below (HLR-5809). The statusbar keeps its width. `size`
        is the new screen size while a resize is still being delivered (`app.size` follows
        it a moment later)."""
        size = size or self.size
        panel, side = self._tray_panel(), size.width >= PANEL_SIDE_MIN
        if panel is None:
            return
        panel.set_class(not side, "-full")
        panel.styles.height = max(1, size.height - 3)
        panel.display = True
        self.screen_stack[0].query_one("#viewport").display = side
        panel.refresh()
        self.call_after_refresh(self.refresh_view)

    def _tray_close(self) -> None:
        self._tray_open = False
        panel = self._tray_panel()
        if panel is not None:
            panel.display = False
            self.screen_stack[0].query_one("#viewport").display = True
        self.call_after_refresh(self.refresh_view)

    def action_tray(self) -> None:
        """`y` — open or close the notice panel (HLR-5808)."""
        if self._tray_open:
            self._tray_close()
            return
        if self._pinfo_open:
            self._pinfo_close()
        self._tray_read(full=True)
        self.tray.mark_seen()
        self._tray_open = True
        self._tray_cursor = 0
        self._tray_keys = self._tray_row_keys()
        self._tray_place()
        self._repaint_counter()

    def _tray_active(self) -> bool:
        """The panel owns `↑ ↓ ↵ esc`: open, with the main screen alone on the stack."""
        return self._tray_open and len(self.screen_stack) == 1

    async def run_action(self, action, default_namespace=None, namespaces=None) -> bool:
        """Below 120 columns the open panel covers the board: any action but the
        panel's own closes it first, so no board key acts under it (E3-P0-3, inc11C)."""
        if self._tray_open and self.size.width < PANEL_SIDE_MIN:
            name = action[1] if isinstance(action, tuple) else \
                str(action).split("(", 1)[0].strip().rsplit(".", 1)[-1]
            if name not in ("tray", "cursor", "details", "focus_exit"):
                self._tray_close()
        if self._pinfo_open and self.size.width < PANEL_SIDE_MIN:
            raw = action[1] if isinstance(action, tuple) else str(action)
            name = raw.split("(", 1)[0].strip().rsplit(".", 1)[-1]
            if (name not in ("project_info", "focus_exit", "cursor", "edit", "open_url",
                             "task_move_board", "milestone_toggle", "view", "undo",
                             "quit", "command_palette")
                    or raw.strip() == "view('setup')"):
                self._pinfo_close()
        return await super().run_action(action, default_namespace, namespaces)

    def on_resize(self, event: events.Resize) -> None:
        """A resize ends the toast row (its margin and room were set for the old width) and
        moves the open panel between the side and the whole width (LLR-5809.3, LLR-6120.1)."""
        for screen in self.screen_stack:
            for line in screen.query(NoticeLine):
                line.expire_on_resize(event.size)
        if self._tray_open:
            self._tray_place(event.size)
        if self._pinfo_open:
            self._pinfo_place(event.size)

    def _tray_move(self, delta: int) -> None:
        n = len(self._tray_rows())
        self._tray_cursor = max(0, min(n - 1, self._tray_cursor + delta)) if n else 0
        self._tray_refresh_panel()

    def _tray_click(self, row: int) -> None:
        self._tray_cursor = row
        self._tray_refresh_panel()
        self._tray_jump(row)

    def _outcome_target(self) -> Target | None:
        """The selection's target on the real open board (LLR-5801.3): the stage gantt's
        stage or entry, else the selected task; none in a lens or with no selection."""
        if self._lens_on():
            return None
        path, sel = str(self.board.path), self.stage_sel
        if isinstance(sel, (tuple, list)) and len(sel) == 3 and sel[0] in ("stage", "entry"):
            return Target(path, sel[1], sel[0], sel[2])
        if isinstance(sel, (tuple, list)) and len(sel) == 2 and sel[0] == "task":
            return Target(path, None, "task", sel[1])
        tid = self.selected_task_id
        return Target(path, None, "task", tid) if tid else None

    def _tray_jump(self, row: int) -> None:
        """`↵` or a click on a panel row: go to the roadblock, stage, entry or task,
        switching boards when it is on another one. Every refusal is a notice and no
        change; below 120 columns a jump that reached its board closes the panel."""
        rows = self._tray_rows()
        if not 0 <= row < len(rows):
            return
        kind, obj = rows[row]
        target = None if kind == "bad" else (obj.target)
        if target is None:
            return
        name = obj.board
        label = (f"«{obj.text}»" if kind != "notice" or target.kind == "entry"
                 else clip(obj.text, 40))

        def refuse(message: str) -> None:
            self.notify(message, title="Notices", severity="warning", markup=False)

        if self._lens_on():
            self.leave_lens()
        where = board_key(target.board_path)     # one spelling per file (E5-B8-4)
        if where != board_key(self.board.path):
            entry = next((e for e in self.registry.active() if board_key(e.path) == where),
                         None)
            if entry is None:
                if self._unlisted_path is not None and board_key(self._unlisted_path) == where:
                    refuse(f"{name} is not open and not a listed board. "
                           "Nothing was opened.")
                else:
                    refuse(f"{name} is no longer a listed board. Nothing was opened.")
                return
            self.switch_board(entry.id)
            if self.board_id != entry.id:
                return
        board = self.board
        if target.kind == "task":
            if board.task_by_id(target.id) is None:
                refuse(f"No longer on {name}: {label}")
                return
            self.jump_to(target.id)
        else:
            project = board.project_by_id(target.project_id)
            if target.kind == "entry":
                found = project is not None and any(
                    e.id == target.id for e in entries.project_entries(project))
            else:
                found = project is not None and any(
                    st.id == target.id for st in models.project_stages(project))
            if not found:
                refuse(f"No longer on {name}: {label}")
                return
            self.search_query = None
            self.action_view("gantt")
            self.focused_project_id = project.id
            key = (target.kind, project.id, target.id)
            self.stage_sel = key
            self.refresh_view()
            if self.stage_sel != key:
                refuse(f"{label} is not drawn in the gantt")
        if self._tray_open and self.size.width < PANEL_SIDE_MIN:
            self._tray_close()

    def _warn_registry(self) -> None:
        missing = self.registry.load_report.get("missing")
        if missing:
            self.notify(f"A board's file is missing ({missing}); another board was opened.",
                        title="Boards", severity="warning", timeout=15, markup=False)
        self._notify_save_error(self.registry.load_report.pop("save_error", None))
        if self.people.load_report.get("unreadable"):
            where = self.people.load_report.get("backup")
            kept = f"a copy was kept at {where}" if where else "no copy could be kept"
            self.notify(f"{PEOPLE_NAME} could not be read; {kept}. "
                        "The people directory starts empty.", title="People",
                        severity="warning", timeout=15, markup=False)
        if self.marks.load_report.get("unreadable"):
            where = self.marks.load_report.get("backup")
            kept = f"a copy was kept at {where}" if where else "no copy could be kept"
            self.notify(f"{MARKS_NAME} could not be read; {kept}. "
                        "The marks directory starts empty.", title="Marks",
                        severity="warning", timeout=15, markup=False)
        backup = self.registry.load_report.get("backup")
        if self.registry.load_report.get("unreadable"):
            where = backup or "nowhere (the copy failed)"
            self.notify(f"boards.json could not be read; a copy was kept at {where}. "
                        "The default board is open.", title="Boards", severity="warning",
                        timeout=15, markup=False)

    def switch_board(self, bid: str) -> None:
        """Open another board IN PLACE (LLR-2202.1): its file, and with it its
        history, images and reports; the per-board session state starts over, the
        view and its layouts stay. While a lens is on, choosing a board (the
        open one included) drops the lens; a failed switch rolls the lens state
        back too (LLR-5628.5)."""
        entry = self.registry.get(bid)
        if entry is None:
            return
        if bid == self.board_id:
            if self._lens_on():
                self.leave_lens()
            # the home's enter lands here; a start the home deferred still owes the
            # board its start (LLR-2702.3), an already-started board re-runs nothing
            if self._started_board != self._started_key():
                self._open_board()
            return
        state = file_state(entry.path)
        if state:
            why = "is missing" if state == "file missing" else "cannot be read"   # R-CI-1
            self.notify(f"{entry.name}: its file {why} ({entry.path}). Nothing was "
                        "opened.", title="Boards", severity="warning", markup=False)
            return
        keep = ("board", "board_id", "_started_board", "selected_task_id",
                "focused_project_id", "search_query", "_undo_stack", "_gantt_group",
                "_gantt_previous", "team_state", "view_mode", "_setup_state",
                "_last_history_error", "lens_tag", "_lens_home_board",
                "_lens_prev_selection", "_lens_sources")
        before = {k: getattr(self, k) for k in keep}
        lines = self.query("#statusline")
        prior_outcome = lines.first(StatusLine).outcome if lines else None
        board = Board.load(entry.path)
        if self._pinfo_open:
            self._pinfo_close()
        if self._team_timer is not None:
            self._team_timer.stop()
            self._team_timer = None
        self.board = board
        self.board_id = bid
        self.lens_tag = None
        self._lens_home_board = None
        self._lens_prev_selection = None
        self._lens_sources = None
        self.selected_task_id = None
        self.focused_project_id = None
        self.search_query = None
        self._undo_stack = []
        self._gantt_group = self._gantt_previous = None
        self.team_state = None
        if self.view_mode == "setup":
            self.view_mode = self._pre_setup_view
        self._setup_state = None
        self._last_history_error = None
        self._label_board()
        self._refresh_keybar()
        self._clear_outcome()
        reads = self._tray_reads
        if not self._open_board():
            # its migration failed: the board that was open comes back as it was
            # — its undo stack, search, setup staging and lens state too — without
            # its start notices again (architect A-6, ux UX-12)
            for k, v in before.items():
                setattr(self, k, v)
            self._label_board()
            self._refresh_keybar()
            self.refresh_view()
            self._start_team_daemon()
            if prior_outcome is not None:
                lines = self.query("#statusline")
                if lines:
                    lines.first(StatusLine).show(*prior_outcome)
            return
        self.registry.touch(bid, datetime.now())
        # the board is open; only its record as the last one may not be (code review N1)
        self._notify_save_error(self.registry.load_report.pop("save_error", None))
        if self._tray_reads == reads and self._followup_noticed:
            self._tray_read(full=True)      # the live groups, once per event (LLR-5806.4)

    def _notify_save_error(self, failed: str | None) -> None:
        if failed:
            self.notify(f"boards.json could not be written ({failed}); the boards are "
                        "unchanged on disk.", title="Boards", severity="warning", timeout=15,
                        markup=False)

    def _offer_milestones(self) -> None:
        """The one-time milestone offer (HLR-605): nothing on an unreadable load or
        a marked board; a board with no candidate is marked silently (a failed write
        here says nothing — no offer was shown, D-616); otherwise the offer opens
        and its answer is applied. Quitting unanswered leaves the board unmarked."""
        if self.board.load_report.get("file_unreadable") or milestones_marked(self.board.settings):
            return
        cands = milestone_candidates(self.board)
        if not cands:
            run_milestone_offer(self.board, [])
            return
        self.push_screen(MilestoneOffer(self.board, cands, date.today()),
                         self._on_offer_answered)

    def _on_offer_answered(self, chosen: list | None) -> None:
        result = run_milestone_offer(self.board, list(chosen or []), date.today())
        if result is None:
            return
        if result.error is not None:
            self.notify(f"Milestone offer stopped: {result.error}. The board file was not "
                        "changed; the offer returns at the next start.",
                        title="Milestones", severity="error", timeout=30, markup=False)
            return
        late = (f" · {result.ineligible} no longer eligible" if result.ineligible else "")
        if result.changes:
            self._undo_stack.append({"milestones": [
                {"task_id": ch["task_id"],
                 "fields": {"milestone": False, "start_date": ch["start_before"],
                            "due_date": ch["due_before"]}}
                for ch in result.changes]})
            n = len(result.changes)
            self.say_outcome(f"Milestones: {n} converted{late} · backup {result.backup}",
                             undo=True)
        elif late:
            self.notify(f"Milestones: 0 converted{late}", title="Milestones", timeout=30,
                        markup=False)
        else:
            self.notify("Not now — this offer won't show again; M makes any task a "
                        "milestone.", title="Milestones", timeout=30, markup=False)
        self.refresh_view()

    def _migrate_links(self, at_switch: bool = False) -> bool:
        """The one-time link migration (HLR-505). Returns False when it failed:
        the board file was not touched, and the app stops rather than work on
        links that would be read with the wrong meaning (D-518) — at a switch to
        another board it says so and the caller keeps the board that was open
        (batch 2026-10-20-batch-01, architect A-6). On success every changed task
        is one undo step, and the toast names the backup."""
        result = run_link_migration(self.board)
        if result is None:
            return True
        if result.error is not None and at_switch:
            self.notify(f"That board was not opened — its link migration stopped: "
                        f"{result.error}. Its file was not changed.", title="Boards",
                        severity="error", timeout=30, markup=False)
            return False
        if result.error is not None:
            # a Text piece: the reason holds a file name, and Rich would parse a
            # str printed at exit as markup (S1)
            self.exit(return_code=1, message=Text(
                f"Link migration stopped: {result.error}. The board file was not changed. "
                "Free space or write access in the board's folder, or run "
                "taskboard --board on a copy."))
            return False
        if result.changes:
            self._undo_stack.append({"migration": [
                {"task_id": ch.task_id,
                 "fields": {"blocked": ch.before[0], "depends_on": list(ch.before[1])}}
                for ch in result.changes]})
            n = len(result.changes)
            self.say_outcome(f"Links migrated: {n} task{'s' if n != 1 else ''} · "
                             f"backup {result.backup}", undo=True)
        return True

    def _announce_working_days(self) -> None:
        """Say ONCE that this board now counts working days, naming the default
        holiday countries (LLR-5135.1-.2). A board whose settings hold no
        `calendar` entry gets the notice, and the entry is set in memory —
        nothing is written now, so the read-only open stays read-only (R-E1-7);
        the board's next save stores it. Runs BEFORE the renumbering notice so
        that a renumber save on open also stores the setting and the notice
        cannot recur (R-E3-13)."""
        if "calendar" in self.board.settings:
            return
        self.board.settings["calendar"] = {"weekend": [5, 6], "countries": ["MX", "US"]}
        self.notify("This board now counts working days (Mon–Fri, Mexico and United States holidays off)",
                    title="Calendar", severity="information", markup=False)

    def _announce_holidays_unavailable(self) -> None:
        """Say ONCE that the `holidays` package could not be loaded, so this
        board counts weekends only (LLR-5133.8-.9). `board_calendar` here
        triggers the lazy import; when `taskboard.dates.HOLIDAYS_UNAVAILABLE`
        is set and this app session has not said so yet, the plain-text warning
        is shown once per session. Runs right after `_announce_working_days` so
        the board's calendar setting is already in place (R-E3-13)."""
        board_calendar(self.board)
        if dates.HOLIDAYS_UNAVAILABLE is not None and not self._holidays_unavailable_said:
            self._holidays_unavailable_said = True
            self.notify("Holidays are off: the holidays package could not be loaded",
                        title="Calendar", severity="warning", markup=False)

    def _announce_renumbering(self) -> None:
        """Say ONCE that the keys moved. Muscle memory is a real thing a user
        built, and moving `2` from columns to agenda without a word is the same
        sin as hiding a key: the screen would stop matching what they know."""
        if self.board.settings.get(RENUMBER_NOTICE_KEY):
            return
        self.board.settings[RENUMBER_NOTICE_KEY] = True
        self.board.save()
        self.notify(
            "The columns view was retired — kanban does the same job better. "
            "The views are now 1 lanes · 2 agenda · 3 gantt · 4 kanban.",
            title="View keys renumbered", severity="information", timeout=10)

    def _sweep_old_done(self) -> None:
        """Archive long-finished work at startup — and SAY SO. Tasks leaving the
        board without a word is the thing that would make a user distrust it;
        they are archived, not deleted, and `v` shows them again."""
        moved = self.board.auto_archive_done()
        if not moved:
            return
        self.board.save()
        self.notify(
            f"{len(moved)} task(s) finished more than {AUTO_ARCHIVE_DAYS} days ago "
            "were archived. Press 'v' to see archived items, 'x' to bring one back.",
            title="Archived old work", severity="information", timeout=8, markup=False)

    def _warn_if_rescued(self) -> None:
        """Surface a load that had to repair drifted/corrupt data, so the user
        knows some items were recovered (and can open them to fix them)."""
        r = self.board.load_report
        if not r:
            return
        if r.get("file_unreadable"):
            backup = r.get("backup")
            if backup:
                msg = (
                    f"board.json was unreadable; a copy was kept at {backup}. "
                    "Started empty — the original file was not overwritten."
                )
            else:
                msg = (
                    "board.json was unreadable; no backup copy was created. "
                    "Started empty — the original file was not overwritten."
                )
            self.notify(msg, title="Board recovered", severity="error", timeout=10, markup=False)
        elif r.get("tasks_rescued") or r.get("projects_rescued"):
            n = r.get("tasks_rescued", 0) + r.get("projects_rescued", 0)
            self.notify(
                f"{n} item(s) had an unreadable format and were recovered "
                "(see their notes). Nothing was lost.",
                title="Tasks recovered", severity="warning", timeout=10, markup=False)

    # ---- team sync ---------------------------------------------------------
    def _init_team_mode(self) -> None:
        """Enter team mode if ``board.settings["team_shared_dir"]`` is set.

        If the user has no ``team_user_id`` yet, ask them to pick from the
        roster before any sync runs.  A missing or unparseable ``team.json``
        cannot identify them, so team mode stays off until the directory is
        healthy.
        """
        shared_dir = self.board.settings.get("team_shared_dir")
        user_id = self.board.settings.get("team_user_id")
        self.team_state = TeamState.from_settings(shared_dir, user_id)
        if self.team_state is None:
            return
        team_file = self.team_state.shared_dir / TEAM_FILENAME
        if (not self.team_state.load_config() and team_file.exists()
                and _read_json(team_file) is None):          # unreadable, not incomplete
            self.notify(f"team.json in {shared_dir} could not be read; team sync waits "
                        "for a readable file.", title="Team sync", severity="warning",
                        markup=False)
        if self.team_state.user_id:
            self._run_team_sync()
            self._start_team_daemon()
            return
        roster = self.team_state.roster()
        if roster:
            self.push_screen(TeamIdentityPicker(roster, self.board.label),
                             self._on_identity_picked)
        else:
            # roster-less shared dir cannot identify the owner
            self.team_state = None

    def _on_identity_picked(self, user_id: str | None) -> None:
        """Persist the chosen identity, run an initial sync, and start daemon."""
        if user_id is None or self.team_state is None:
            self.team_state = None
            return
        self.board.settings["team_user_id"] = user_id
        self.team_state.user_id = user_id
        self._run_team_sync()
        self.board.save()
        self.refresh_view()
        self._start_team_daemon()

    def _start_team_daemon(self) -> None:
        """Schedule the periodic pull/push cycle when team mode is active."""
        if self.team_state is None or not self.team_state.user_id:
            return
        # kept, so a switch to another board can stop it (P-6, LLR-2202.1)
        self._team_timer = self.set_interval(self.team_sync_interval, self._team_sync_tick)

    def _run_team_sync(self) -> None:
        """One sync pass: push/pull then inherit authoritative config. While a
        lens is on, the real open board behind it is synced (LLR-5628.6)."""
        if self.team_state is None:
            return
        board = self._real_board()
        self.team_state.sync(board)
        self.team_state.apply_config_to_board(board)

    def _team_sync_tick(self) -> None:
        """Daemon callback.  Never crashes the app; a failure surfaces as a
        warning notification and the next tick tries again."""
        if self.team_state is None:
            return
        try:
            self._run_team_sync()
            self.refresh_view()
        except Exception as exc:
            self.notify(f"Team sync failed: {exc}", title="Team sync",
                        severity="warning", markup=False)

    def _setup_config(self) -> dict:
        """The authoritative team config if team mode is active, else an empty
        dict."""
        if self.team_state is None:
            return {}
        return self.team_state.config or {}

    def _stage_setup_state(self) -> dict:
        """Snapshot the current team configuration into a staged dict used by
        the setup view.  Mutations edit the staged copy; nothing is written to
        disk until `ctrl+s` commits."""
        cfg = self._setup_config()
        shared_dir = self.board.settings.get("team_shared_dir", "")
        user_id = self.board.settings.get("team_user_id")
        interval = self.board.settings.get("team_sync_interval")
        if not isinstance(interval, int) or interval < 5:
            interval = max(5, int(self.team_sync_interval // 60))
        team_projects: dict = {}
        for p in cfg.get("projects", []):
            if isinstance(p, dict) and isinstance(p.get("id"), str):
                team_projects.setdefault(p["id"], p)     # the first entry of an id wins
        projects = []
        for proj in self.board.projects:
            if proj.id in team_projects:
                # the board's values, which passed the loading rule when the
                # config was applied — never the raw synced ones (code review F3)
                template = team_projects[proj.id].get("template")
                projects.append({
                    "id": proj.id,
                    "name": proj.name,
                    "color": proj.color,
                    "status": proj.status,
                    "template": template if isinstance(template, str) else "",
                    "shared": True,
                })
            else:
                projects.append({
                    "id": proj.id,
                    "name": proj.name,
                    "color": proj.color,
                    "status": proj.status,
                    "template": "",
                    "shared": False,
                })
        roster = [{"id": r["id"], "name": r["name"], "hue": r["hue"]}
                  for r in clean_roster(cfg.get("roster", []))]
        countries, add, drop = staged_calendar(self.board)
        return {
            "enabled": self.team_state is not None,
            "shared_dir": str(shared_dir) if shared_dir else "",
            "interval_minutes": min(120, max(5, interval)),
            "user_id": user_id,
            "projects": projects,
            "roster": roster,
            # the staged calendar (I-C1-4): on codes, added dates, dropped dates,
            # and the counter unit (incC2)
            "calendar": {
                "countries": list(countries),
                "add": list(add),
                "drop": list(drop),
                "counters": counter_mode(self.board),
            },
            "cursor_section": 0,
            "cursor_row": 0,
        }

    # ---- clock -------------------------------------------------------------
    def _tick(self) -> None:
        ribbons = self.query("#ribbon")
        if ribbons:
            ribbons.first(Ribbon).update_clock()
        top = self.screen_stack[-1] if self.screen_stack else None
        if top is not None and top is not self.screen_stack[0]:
            for ribbon in top.query(Ribbon):        # the Plan's clock row (E3-P2-13)
                if ribbons and ribbon is ribbons.first(Ribbon):
                    continue
                ribbon.update_clock()
        for screen in self.screen_stack:        # a toast row whose 6 s have passed ends
            for line in screen.query(NoticeLine):
                line.check()
        self._tick_n += 1
        if self._tick_n % 30 == 0 and self._presence is not None and not renew(self._presence):
            # the marker went (removed by hand, or as stale by another window): back
            self._presence = announce(self.board.path, datetime.now())
        if date.today() != self._last_render_date:
            # the calendar rolled past midnight: one render follows the new date
            # (today rule, overdue chips, `ago` labels); the rest of the day rests (R-E5-2).
            # Recorded here too, so a screen with no board cannot make every tick retry.
            self._last_render_date = date.today()
            for screen in self.screen_stack:        # an open Plan reads again (LLR-5842.10)
                if isinstance(screen, (PlanView, PostmortemView)):
                    screen.on_date_change(date.today())
            if self._followup_noticed:
                self._tray_read(full=True)      # the live groups move with the date
            self.refresh_view()

    def _apply_clock_settings(self) -> None:
        ribbons = self.query("#ribbon")
        if not ribbons:
            return
        ribbon = ribbons.first(Ribbon)
        ribbon.clock1_key, ribbon.clock2_key = self.board.get_clocks()
        ribbon.update_clock()

    def say_outcome(self, text: str, undo: bool = True) -> None:
        """The one status-line outcome seat (I-S3-1): one outcome at a time,
        the ` · u undo` suffix when `undo` is true, replacing the previous one;
        never posts a toast. Refusals, warnings and unlisted notices stay on
        `notify`."""
        self._last_hover_hit = None
        lines = self.query("#statusline")
        if lines:
            lines.first(StatusLine).show(text, undo)
        # the outcome is also kept in the tray, already seen, with the selection's target
        # (no undo mark is stored: the panel reads the status line at paint, E3-P0-10)
        self.tray.record(Notice(at=datetime.now(), severity="outcome", source="",
                                text=kept_text(text, False), board=self._board_name(),
                                target=self._outcome_target(), undo=undo, seen=True))
        self._tray_changed()

    def _clear_outcome(self) -> None:
        """Clear the status line outcome (board switch and undo clears)."""
        self._last_hover_hit = None
        lines = self.query("#statusline")
        if lines:
            lines.first(StatusLine).clear()

    def action_legend(self) -> None:
        """`?` — the per-view help modal: usage, legend, example and keys.

        From the help modal: `m` opens the full keymap, `?` opens the command
        palette.
        """
        size, board = self.size, self.board
        if self.view_mode == "gantt":
            # the gantt's legend is asked of the frame on screen: the panel's
            # size, the selection and the focus (code review F3)
            boards, vps = self.query("#board"), self.query("#viewport")
            if boards and vps:
                size = (boards.first().size.width or size[0],
                        vps.first().size.height or size[1])
            if self.search_query:     # render_view draws a filtered view 2 rows
                size = (size[0], max(1, size[1] - 2))   # shorter (its bar)
            board = self._view_board()
        elif self.view_mode == "kanban" and self.search_query:
            # the kanban `?` legend must read the FILTERED board the screen draws
            # (K2-1): a band whose milestone the query hides is not drawn, so its
            # `◆` must not be explained. The filtered view is 2 rows shorter too.
            board = self._view_board()
            size = (size[0], max(1, size[1] - 2))
        if self._tray_open and self.view_mode != "gantt":
            # with the side panel open the legend explains the board as drawn (E3-P0-18)
            boards = self.query("#board")
            if boards:
                size = (boards.first().size.width or size[0], size[1])
        self.push_screen(HelpModal(self.view_mode, board,
                                   today=date.today(), size=size,
                                   show_archived=self.show_archived,
                                   team_state=self.team_state,
                                   team_filter=self.team_filter,
                                   selected_id=self.selected_task_id,
                                   gantt_focus=self.focused_project_id,
                                   gantt_previous=self._gantt_previous,
                                   kanban_presentation=self.kanban_presentation,
                                   kanban_group=self.kanban_group,
                                   kanban_focus=self.focused_project_id))

    async def palette_run(self, action: str) -> None:
        """Run the palette's chosen seat row where its key would act, else refuse it with
        one notice and run nothing (HLR-5903). The help screens the palette opened over
        close first; over the capture pad and the Plan, where letters are typed text, `q`
        alone runs (R-E3-B9-2)."""
        while isinstance(self.screen, (HelpModal, HelpScreen)):
            self.pop_screen()
        key = next((k for k in KEYMAP if k.action == action), None)
        if key is None:
            await self.run_action(action)
            return
        name = action.split("(")[0]
        if len(self.screen_stack) == 1:
            if key.views is not None and self.view_mode not in key.views:
                self.notify(refuse_view(key), title=PALETTE_TITLE, severity="warning",
                            markup=False)
                return
        elif any(isinstance(sc, PostmortemView) for sc in self.screen_stack):
            # over the postmortem `q` alone runs; the rows whose key it binds itself name its
            # own key, every other row is refused as over any other screen (R-E3-B9-20)
            if name != "quit" or not self.check_action(name, ()):
                self.notify(palette_own(name) or refuse_screen(key), title=PALETTE_TITLE,
                            severity="warning", markup=False)
                return
        elif name == "postmortem" and isinstance(self.screen, ProjectPicker):
            self.screen.action_postmortem()        # the list's own `r` (LLR-5972.3)
            return
        elif name == "project_info" and isinstance(self.screen, ProjectPicker):
            self.screen.action_project_info()      # the list's own `D` (LLR-6113.2)
            return
        elif any(isinstance(sc, PALETTE_TEXT_SCREENS) for sc in self.screen_stack):
            if name != "quit" or not self.check_action(name, ()):
                self.notify(refuse_screen(key), title=PALETTE_TITLE, severity="warning",
                            markup=False)
                return
        elif name not in PALETTE_SCREEN_KEYS or not self.check_action(name, ()):
            self.notify(refuse_screen(key), title=PALETTE_TITLE, severity="warning",
                        markup=False)
            return
        if self._pinfo_open and name == "view":
            self._pinfo_close()
        await self.run_action(action)

    def get_system_commands(self, screen: Screen):
        """Append on-demand task migration to Project info on the main screen (and its
        help overlay, so `? -> ?` mirrors `ctrl+p` row for row; LLR-5901.5 amended,
        LLR-5904.1, LLR-6124.2)."""
        yield from super().get_system_commands(screen)
        if self.screen_stack and (
            screen is self.screen_stack[0] or isinstance(screen, (HelpModal, HelpScreen))
        ):
            yield SystemCommand(
                PALETTE_MOVE_INFO_TITLE,
                "Copy selected task notes, URLs and images into its project's info",
                self.action_migrate_task_to_project_info,
            )

    def action_layer_toggle(self) -> None:
        """`;` -- toggle the keybar between its compact primary layer and the
        grouped more-layer. The state lives on the KeyBar so it survives view
        switches and resizes."""
        keybar = self.query_one("#keybar", KeyBar)
        # `bar_layer`, not `layer`: Textual's own `layer` is the CSS layer
        # ("default"), so reading it kept the bar on primary for good
        # (code review F3, batch 2026-10-02-batch-02)
        keybar.set_layer("more" if keybar.bar_layer == "primary" else "primary")

    def action_present(self) -> None:
        """`R` — open the presentation of the selected task's project (the
        focused project when set): the gantt field on top, the brief blocks
        below, a `⟦━⟧` cursor. The presentation replaces the HTML report the
        key used to write; `--report` from the shell writes the new HTML reports (batch
        2026-10-29-batch-02)."""
        project_id = present_project_id(self.board, self.selected_task_id,
                                        self.focused_project_id)
        if project_id is None:
            self.notify("No project to present.", title="Present",
                        severity="information", timeout=10, markup=False)
            return
        proj = self.board.project_by_id(project_id)
        self.push_screen(PresentScreen(self.board, project_id,
                                       proj.name if proj else None,
                                       self.selected_task_id))

    def action_report_export(self) -> None:
        """`H` — export an HTML report (batch 2026-10-29-batch-01, HLR-3107): every
        loaded board (`board_lanes`; a missing or unreadable one skipped and counted),
        or the current project — the selected task's, else the focused one, never
        `present_project_id`'s first-project fallback. The files land in the open
        board's `reports/` folder."""
        lanes, ids = board_lanes(self)
        boards = [(bid, name, colour, board)
                  for (name, colour, board, _state), bid in zip(lanes, ids) if board is not None]
        skipped = len(lanes) - len(boards)
        home = self._real_board()
        task = home.task_by_id(self.selected_task_id)
        pid = task.project_id if task is not None else self.focused_project_id
        proj = home.project_by_id(pid)
        pos = next((i for i, b in enumerate(boards) if b[3] is home), None)
        key = project = None
        if proj is not None and pos is not None:
            bid, bname = boards[pos][0], boards[pos][1]
            key = f"{bid if bid is not None else f'#{pos}'}:{proj.id}"   # extract's project key (C5)
            project = (proj.name, bname)
        folder = Path(home.path).parent / "reports"
        self.push_screen(ReportExport(folder, [b[1] for b in boards], project),
                         lambda res: self._on_report_chosen(res, boards, skipped, key, folder))

    def _on_report_chosen(self, res, boards: list, skipped: int, key: str | None,
                          folder: Path) -> None:
        if res is None:
            return
        kinds, scope = res
        today = date.today()
        d = report_html.extract(boards, self.people.people, self.marks.marks, today,
                                project=key if scope == "project" else None,
                                postmortem="workspace" in kinds)
        first = self._write_report(
            lambda: report_html.write_reports(d, kinds, folder, today), folder, skipped)
        self._report_offer = (first, self._report_clock() + 10) if first is not None else None

    def _write_report(self, write, folder: Path, skipped: int = 0) -> Path | None:
        """The write -> toast tail `H`'s report flow had, now shared by `H`
        and the presentation's `x`: one write, one toast naming the file(s),
        the folder and the `o` offer; the first path, or None when the write
        raised OSError (a part may be written: no offer — the caller clears
        the shared slot) or UnicodeError (a lone surrogate in a board string:
        nothing written, E5-B9-10). It stores no offer itself (F-12)."""
        try:
            paths = write()
        except (OSError, UnicodeError) as e:
            self.notify(f"Report not (fully) written: {e}", title="Report",
                        severity="error", timeout=10, markup=False)
            return None
        text = f"Report written: {' and '.join(p.name for p in paths)}"
        if skipped:
            text += f" · {skipped} board{'s' if skipped > 1 else ''} skipped"
        text += f"\n{folder}\no opens it (10 s)"     # a line each: a long path never splits the names
        self.notify(text, title="Report", severity="information", timeout=10, markup=False)
        return paths[0]

    def _open_report(self, path: Path) -> None:
        """Open a report this app just wrote in `<board dir>/reports/` (its name built
        from fixed words, the date and slugs) with the OS default handler (D9)."""
        try:
            if hasattr(os, "startfile"):
                os.startfile(path)                  # Windows
                opened = True
            else:
                opened = webbrowser.open(path.as_uri())
        except (OSError, ValueError):           # as_uri() can raise ValueError off Windows
            opened = False
        if not opened:
            self.notify(f"Could not open the report {path.name}.", title="Report",
                        severity="error", timeout=10, markup=False)

    def action_templates(self) -> None:
        """`I` — insert a process template (HLR-1301): the picker lists a
        leading `New template...` row, then the board's user templates, then the
        presets; the insert lands the tasks in the selected task's project (the
        focused project when set) as ONE undo step. `New template...` routes to
        the scratch editor instead (HLR-1501). Resolves the target project
        exactly like `action_present`; no resolvable project -> the
        `No project to insert into.` toast. In a lens `I` is refused on any
        row before the picker opens (R-E5-2, LLR-5624.7)."""
        if self._board_wide_refusal("Templates"):
            return
        project_id = present_project_id(self.board, self.selected_task_id,
                                        self.focused_project_id)
        if project_id is None:
            self.notify("No project to insert into.", title="Templates",
                        severity="information", timeout=10, markup=False)
            return
        self.push_screen(TemplatePicker(self.board),
                         lambda res: self._on_template_picked(res, project_id))

    def _on_template_picked(self, res: tuple[str, str] | None, project_id: str) -> None:
        if res is None:
            return
        kind, name = res
        if kind == "new":
            self.push_screen(TemplateEditor(), self._on_template_authored)
            return
        tpl = next((t for t in templates(self.board) if t.name == name), None)
        if tpl is None:
            return
        if not tpl.tasks:
            self.notify(f"Template '{name}' is empty.", title="Templates",
                        severity="information", markup=False)
            return
        project = self.board.project_by_id(project_id)
        pname = project.name if project else "Inbox"
        created: list[Task] = []
        when = stamp()          # ONE stamp for the whole insert (LLR-4301.3): every
        # inserted task shares this created value; a stamp per task would drift
        # across a second boundary
        for one in tpl.tasks:
            new = Task(title=one.title, project_id=project_id,
                       phase=self.board.phases[0], notes=one.notes, created=when)
            self.board.tasks.append(new)
            created.append(new)
            if one.wait is not None:
                new.depends_on = [created[one.wait].id]
        self._undo_stack.append({"templates": [t.id for t in created]})
        self.selected_task_id = created[0].id
        self.board.save()
        self.refresh_view()
        self.notify(f"Inserted '{name}' — {len(created)} tasks into {pname}",
                    title="Templates", severity="information", markup=False)

    def action_chain_template_save(self) -> None:
        """`,` — save the selected tile's connected chain as a template (HLR-1401).

        On the chain map (the key is view-scoped there), the selected tile's open
        chain — its project's component through `depends_on`, both directions — is
        stored under a name the operator types into the shipped one-line prompt,
        prefilled with the chain's first task title. Nothing selected -> the
        refusal toast; a selection carrying no open chain -> its own toast; esc or
        an empty name cancels, nothing written. On submit the entry is appended to
        `settings["templates"]` (created if absent) and the board saved, toasting
        the pinned literal. NOT an undo step: it writes settings, not tasks."""
        if self.view_mode != "chainmap":
            return
        if self.selected_task_id is None:
            self.notify("Select a chain tile to save.", title="Templates",
                        severity="information", timeout=10, markup=False)
            return
        tpl = chain_template(self.board, self.selected_task_id)
        if tpl is None:
            self.notify("The selection carries no open chain.", title="Templates",
                        severity="information", timeout=10, markup=False)
            return
        self.push_screen(TextPrompt("Save chain template", initial=tpl.tasks[0].title),
                         lambda name: self._on_chain_template_named(name, tpl))

    def _on_chain_template_named(self, name: str | None, tpl) -> None:
        if not name:                        # esc -> None, blank -> ""
            return
        tasks = []
        for one in tpl.tasks:
            entry = {"title": one.title}
            if one.notes:
                entry["notes"] = one.notes
            if one.wait is not None:
                entry["wait"] = one.wait
            tasks.append(entry)
        self.board.settings.setdefault("templates", []).append(
            {"name": name, "tasks": tasks})
        self.board.save()
        self.notify(f"Template '{name}' saved — {len(tasks)} tasks",
                    title="Templates", severity="information", markup=False)

    def _on_template_authored(self, data: dict | None) -> None:
        """`I` → `New template...` — author a template from scratch (HLR-1501).

        On save the entry is appended to `settings["templates"]` (created if
        absent) as a LINEAR chain — task i waits on i-1, task 0 waits on nothing
        — and the board saved, toasting the pinned literal. A blank name or zero
        task lines saves NOTHING and toasts one line saying why; esc returns
        None and writes nothing. NOT an undo step: it writes settings, not
        tasks (the batch-08 rule)."""
        if data is None:
            return
        name = (data.get("name") or "").strip()
        lines = [ln.strip() for ln in (data.get("tasks") or []) if ln.strip()]
        if not name or not lines:
            self.notify("Template not saved — give it a name and at least one task.",
                        title="Templates", severity="information", markup=False)
            return
        tasks = []
        for i, title in enumerate(lines):
            entry = {"title": title}
            if i:
                entry["wait"] = i - 1
            tasks.append(entry)
        self.board.settings.setdefault("templates", []).append(
            {"name": name, "tasks": tasks})
        self.board.save()
        self.notify(f"Template '{name}' saved — {len(tasks)} tasks",
                    title="Templates", severity="information", markup=False)

    def action_standup(self) -> None:
        """`S` — the week in one modal: what moved and what closed, per
        project, derived from `phase_changed` alone. Nothing is stored for
        this, and the modal mutates nothing — it is a reading, not an edit."""
        self.push_screen(StandupModal(self.board,
                                      show_archived=self.show_archived))

    def action_clocks(self) -> None:
        k1, k2 = self.board.get_clocks()
        self.push_screen(ClockModal(k1, k2), self._on_clocks_saved)

    def _on_clocks_saved(self, data: dict | None) -> None:
        if not data:
            return
        self.board.set_clocks(data["clock1"], data["clock2"])
        self._apply_clock_settings()

    # ---- selection (follows the CURRENT VIEW's on-screen order) -------------
    def _nav_columns(self) -> list[list[str]]:
        # The lanes view's allocator spends the HEIGHT it is given, so how many
        # tasks it names — and therefore what the cursor can reach — depends on
        # the viewport. Navigation asks the same question the renderer answered.
        vps = self.query("#viewport")
        h = vps.first().size.height if vps else 0
        boards = self.query("#board")
        bw = boards.first(BoardView).size.width if boards else 0
        board = self._view_board()
        if self.view_mode == "kanban" and h and (self.search_query or "").strip():
            # `render_view` draws a filtered kanban two rows shorter (the `/`
            # bar); the grouped board's cap and window read the height, so the
            # nav asks the same question the renderer answered (D-312)
            h = max(1, h - 2)
        if self.view_mode == "kanban":
            presentation = self.kanban_presentation
        elif self.view_mode == "swimlanes":
            presentation = self.lanes_presentation
        else:
            presentation = "grouped"
        cols = nav_model(self.view_mode, board, self.show_archived,
                         width=bw or 68, height=h,
                         selected_id=self.selected_task_id,
                         kanban_sort=self.kanban_sort,
                         kanban_group=self.kanban_group,
                         kanban_collapsed=self.kanban_collapsed,
                         kanban_focus=self.focused_project_id,
                         gantt_focus=self.focused_project_id,
                         presentation=presentation,
                         focus_presentation=self.focus_presentation,
                         team_state=self.team_state,
                         team_filter=self.team_filter)
        if self.view_mode == "chainmap":
            # CM-2/F-3: the map folds whole bands that do not fit -- the cursor
            # may rest only on the drawn (line_map) tiles.
            drawn = set(getattr(self, "_line_map", {}))
            cols = [[tid for tid in col if tid in drawn] for col in cols]
        return cols

    def _nav_flat(self) -> list[str]:
        return [tid for col in self._nav_columns() for tid in col]

    def _select_first(self) -> None:
        """Selection must be a currently-visible task (data validity). It may
        not be individually navigable in a compact view (e.g. a non-first
        swimlane task) — navigation snaps to nav order on the next key."""
        if self._stage_scope() is not None:
            # the stage gantt (LLR-5729.1): its one selection is `stage_sel`,
            # healed against the drawn rows right after each paint
            # (`refresh_view`); the task id only mirrors a task row
            self._mirror_stage_sel()
            return
        board = self._view_board()
        tasks = board.visible_tasks(self.show_archived)
        if self.view_mode == "focus":
            # The Focus Board draws ONLY pinned tasks and the tasks of pinned
            # projects; the selection may not rest on a card the view does
            # not draw — the F-3 law, same as the project-focus filter below.
            # Without this, `t` on the selected card removed it from the view
            # but left the cursor on it, and the next `t` toggled THAT hidden
            # card back instead of the one the user was looking at.
            tasks = focus_tasks(board, self.show_archived)
        elif (self.focused_project_id is not None
                and self.view_mode == "kanban"):
            # A focused board draws ONE project's cards; the selection may not
            # rest on a task the filter hides (hidden-but-navigable is the
            # F-3 trap in a new costume, HLR-008). The gantt's own seat
            # (`gantt_plan`, below) applies the focus itself.
            tasks = [t for t in tasks if t.project_id == self.focused_project_id]
        if self.view_mode == "gantt":
            # The gantt draws open work and its groups' done work (2026-10-26);
            # only ARCHIVED work is its group's `✓n`, so an archived selection
            # would park the cursor on a row the view does not draw (F-3). Move
            # to the neighbour it had in its group's draw order — one row away,
            # so an extra `]` cannot land on a distant task — else to the first
            # task drawn.
            order = self._nav_flat()
            if self.selected_task_id in order:
                return
            sel = board.task_by_id(self.selected_task_id)

            def group_of(t):            # the plan's groups: a project, or the Inbox
                return t.project_id if board.project_by_id(t.project_id) else None
            group = [board.task_by_id(tid) for tid in order
                     if sel is not None and group_of(board.task_by_id(tid)) == group_of(sel)]
            if group:
                ranked = sort_by_due(group + [sel])
                i = ranked.index(sel)
                pick = ranked[i + 1] if i + 1 < len(ranked) else ranked[i - 1]
                self.selected_task_id = pick.id
            else:
                self.selected_task_id = order[0] if order else None
            return
        if self.view_mode == "chainmap":
            # The chain map draws only the LINKED tasks (an unlinked task is not
            # a tile): a selection on one would park the cursor on a tile the
            # view does not draw (F-3). Move to the first linked task in draw
            # order, else off.
            order = self._nav_flat()
            if self.selected_task_id not in order:
                self.selected_task_id = order[0] if order else None
            return
        if self.view_mode == "kanban":
            # a milestone is never a kanban card (LLR-603.1, D-614): the selection
            # moves to the first card of the nearest drawn column at or left of
            # its phase, in the presentation's own column order (the `z` rule)
            tasks = [t for t in tasks if not t.milestone]
            sel = board.task_by_id(self.selected_task_id)
            if sel is not None and sel.milestone:
                cols = [col for col in self._nav_columns() if col]     # built once (K-3)
                ph, best = board.phase_index(sel), None
                for col in cols:
                    if (cp := board.phase_index(board.task_by_id(col[0]))) <= ph:
                        if best is None or cp > best[0]:
                            best = (cp, col[0])
                first = cols[0][0] if cols else None
                self.selected_task_id = best[1] if best else first
        ids = [t.id for t in tasks]
        if self.selected_task_id not in ids:
            self.selected_task_id = ids[0] if ids else None
        if (self.selected_task_id is not None and self.view_mode == "kanban"
                and self.kanban_presentation == "grouped"):
            # The readable board COUNTS done work it cannot draw (the narrow or
            # collapsed rail, past `+N more`); a selection there would rest on
            # a card the screen does not show (F-3). It moves by the `z` rule:
            # the first card of the nearest column at or left of its phase
            # (HLR-310).
            cols = self._nav_columns()
            if not any(self.selected_task_id in col for col in cols):
                sel = board.task_by_id(self.selected_task_id)
                at = min(board.phase_index(sel), len(cols) - 1)
                self.selected_task_id = next(
                    (cols[i][0] for i in range(at, -1, -1) if cols[i]), None)

    def _locate(self, cols: list[list[str]]) -> tuple[int, int] | None:
        for ci, col in enumerate(cols):
            if self.selected_task_id in col:
                return ci, col.index(self.selected_task_id)
        return None

    @property
    def selected_task(self) -> Task | None:
        return self.board.task_by_id(self.selected_task_id)

    # ---- the stage gantt (batch 2026-12-17-batch-03, incG3) -----------------
    def _stage_scope(self):
        """The stage-mode predicate (E3-G3-5; amended batch 12 inc12A LLR-6204.1):
        the scope of the board in scope (the lens board in a lens), unfiltered,
        when the gantt is shown in `stages` mode and holds a staged project;
        else None. Reads only."""
        if self.view_mode != "gantt" or self.gantt_presentation == "tasks":
            return None
        return views_stage_scope(self.board, self.focused_project_id, self.show_archived,
                                 date.today())

    def _mirror_stage_sel(self) -> None:
        """`selected_task_id` is the task of a task row, None on any other row."""
        sel = self.stage_sel
        tid = sel[1] if isinstance(sel, tuple) and len(sel) == 2 and sel[0] == "task" else None
        self.selected_task_id = tid if self.board.task_by_id(tid) is not None else None

    def _stage_sel_reset(self, rows: dict | None = None) -> tuple | None:
        """`stage_sel` healed against a row map (LLR-5729.1): a drawn key stays;
        a task -> its stage row when drawn; a stage (or a task whose stage row is
        hidden) -> the first drawn stage row of its project; anything else ->
        None. None when the stage mode is false."""
        if self._stage_scope() is None:
            return None
        keys = list((self._stage_rows if rows is None else rows).values())
        sel = self.stage_sel
        if sel is None or sel in keys:
            return sel
        if not isinstance(sel, tuple) or not sel:
            return None
        if sel[0] == "task" and len(sel) == 2:
            task = self.board.task_by_id(sel[1])
            project = self.board.project_by_id(task.project_id) if task is not None else None
            if project is None:
                return None
            cand = ("stage", project.id, task_stage(project, task))
            if cand in keys:
                return cand
            sel = cand
        if sel[0] == "stage" and len(sel) == 3:
            return next((k for k in keys if k[0] == "stage" and k[1] == sel[1]), None)
        return None

    def action_cursor(self, delta: int) -> None:
        """Up/Down: move WITHIN the current column (no jump off the ends), or
        move the setup cursor up/down within the active section. In the stage
        gantt: one drawn row of the row map, clamped (LLR-5729.1). While the notice
        panel is open the arrows are the panel's (LLR-5811.1)."""
        if self._tray_active():
            self._tray_move(delta)
            return
        if self._pinfo_active():
            self._pinfo_scroll(delta)
            return
        if self._stage_scope() is not None:
            keys = [self._stage_rows[i] for i in sorted(self._stage_rows)]
            if not keys:
                return
            if self.stage_sel in keys:
                i = keys.index(self.stage_sel)
                j = max(0, min(len(keys) - 1, i + delta))
                if j == i:
                    return
            else:
                j = 0
            self.stage_sel = keys[j]
            self._mirror_stage_sel()
            self.refresh_view()
            return
        if self.view_mode == "setup" and self._setup_state is not None:
            section, row, max_rows = self._setup_cursor_item()
            new_row = max(0, min(max_rows - 1, row + delta))
            if new_row != row:
                self._setup_state["cursor_row"] = new_row
                self.refresh_view()
            return
        cols = self._nav_columns()
        loc = self._locate(cols)
        if loc is None:
            self._select_first()
            self.refresh_view()
            return
        ci, ri = loc
        ri2 = ri + delta
        if 0 <= ri2 < len(cols[ci]):     # in-bounds only -> top/bottom is a no-op
            self.selected_task_id = cols[ci][ri2]
            self.refresh_view()

    def action_hmove(self, delta: int) -> None:
        """Left/Right: in the gantt, a selected lane milestone walks its lane
        in walk order (SEAM-3); elsewhere, jump to the nearest non-empty
        column's first task."""
        if self.view_mode == "gantt":
            lane = gantt_lane(self._view_board(), self.show_archived,
                              self.selected_task_id, date.today(),
                              self.focused_project_id)
            ids = [t.id for t in lane]
            if self.selected_task_id in ids:
                i = ids.index(self.selected_task_id) + delta
                if 0 <= i < len(ids):
                    self.selected_task_id = ids[i]
                    self.refresh_view()
                return
        cols = self._nav_columns()
        loc = self._locate(cols)
        if loc is None:
            self._select_first()
            self.refresh_view()
            return
        ci = loc[0] + delta
        while 0 <= ci < len(cols):
            if cols[ci]:
                self.selected_task_id = cols[ci][0]
                self.refresh_view()
                return
            ci += delta
        # no non-empty column that direction -> no-op

    def _warn_history_error(self) -> None:
        """Surface a history refusal or failure once per distinct message.

        Gated by the failure count (`history.FAILURES`), not by `HISTORY_ERROR`, so a
        later success never hides a failure (E3-R1-3); shows `history.LAST_FAILURE`,
        and only when it differs from the last text this app showed. A failure
        counted before the app started is never shown."""
        count = history.FAILURES
        if count == self._history_failures:
            return
        self._history_failures = count
        err = history.LAST_FAILURE
        if err and err != self._last_history_error:
            self.notify(err, title="Transition log", severity="warning", markup=False)
            self._last_history_error = err

    def action_phase_move(self, delta: int) -> None:
        """`[` / `]` — move the selected task one phase back/forward, dated.

        The move routes through `set_task_phase`, the ONLY seat allowed to
        write the `phase_changed` stamp (assigning `task.phase` here would
        leave the stamp behind and momentum unknowable). Both ends clamp to a
        silent no-op: no wrap, no re-stamp, no save, no re-render — a key that
        did nothing by design says nothing. In a lens a foreign row is refused
        first; an own row acts on the real open board and recomposes."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        lens_on = self._lens_on()
        idx = board.phase_index(task) + delta
        idx = max(0, min(idx, len(board.phases) - 1))
        snap = self._snapshot(task)      # BEFORE the mutation (LLR-010.1); a
        kanban = self.view_mode == "kanban" and self.kanban_presentation == "grouped"
        was = self._locate(self._nav_columns()) if kanban else None
        waiting = waiting_ids(board)
        if board.set_task_phase(task, board.phases[idx]):
            self._undo_stack.append(snap)  # clamped end is a no-op — nothing
            board.save()                   # executed, nothing recorded
            self._warn_history_error()
            if lens_on:
                self.recompose_lens()
                if self.view_mode == "gantt" and board.is_done(task):
                    self._notify_folded(task)
                self._say_ready(waiting, task)
                return
            if was is not None:
                cols = self._nav_columns()
                if not any(task.id in col for col in cols):
                    # the board counts the task now (a narrow rail): the card
                    # that took its place takes the cursor, else the one above
                    # (HLR-310 — the gantt's neighbour rule, not the top)
                    col = cols[was[0]] if was[0] < len(cols) else []
                    if col:
                        self.selected_task_id = col[min(was[1], len(col) - 1)]
            self.refresh_view()
            if self.view_mode == "gantt" and board.is_done(task):
                self._notify_folded(task)
            elif was is not None and self.selected_task_id != task.id:
                # only done work leaves the nav: the task was counted
                self.say_outcome(f"{task.title} done · counted in the ✓ rail", undo=True)
            self._say_ready(waiting, task)

    def action_stage_move(self, delta: int) -> None:
        """`<` / `>` — move the selected task to the previous / next stage of its
        project, in the stages' start order (R-E1-2, LLR-5729.5-.8): from no
        stage `>` enters the first stage and `<` refuses; the ends refuse; a
        lens row of another board refuses as batch 5 does. An accepted move
        writes the `Task.stage` field, pushes one undo entry (restored by the
        plain-entry path of `action_undo`), saves atomically — rolled back with
        a warning when the save fails (R-E5-1) — and reports on the status line.
        Gantt only; no selected task is a no-op."""
        if self.view_mode != "gantt":
            return
        task = self.selected_task
        if task is None:
            return

        def refuse(text: str) -> None:
            self.notify(text, title="Stage", severity="warning", markup=False)
        if self._stage_scope() is None:
            refuse("This task's project has no stages.")
            return
        if self._foreign_refusal():
            return
        project = self.board.project_by_id(task.project_id)
        order = list(stage_order(project)) if project is not None else []
        if not order:
            refuse("This task's project has no stages.")
            return
        ids = [s.id for s in order]
        current = task_stage(project, task)
        if current is None:
            if delta < 0:
                refuse("This task is in no stage: < has no previous stage.")
                return
            j = 0
        else:
            j = ids.index(current) + delta
            if j < 0:
                refuse("This task is already in the first stage.")
                return
            if j >= len(ids):
                refuse("This task is already in the last stage.")
                return
        target = order[j]
        before = task.stage
        entry = {"task_id": task.id, "fields": {"stage": before}}
        task.stage = target.id
        self._undo_stack.append(entry)
        try:
            self.board.save_atomic()
        except (OSError, PermissionError) as exc:
            task.stage = before
            if self._undo_stack and self._undo_stack[-1] is entry:
                self._undo_stack.pop()
            self.refresh_view()
            self.notify(f"Could not save the board: {exc}", title="Stage",
                        severity="warning", markup=False)
            return
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()
        self._outcome(f"{task.title} moved to {target.name}", undo=True, title="Stage")

    def _say_ready(self, waiting_before: set[str], task: Task) -> None:
        """When `task` has just reached the last phase, say once which waiting
        tasks it let go (LLR-501.4). Titles are board text: raw, markup OFF."""
        board = self._real_board()
        if not board.is_done(task):
            return
        for line in ready_messages(board, waiting_before, {task.id}):
            self.notify(line, title="Ready", severity="information", markup=False)

    def _refuse(self, task: Task, verb: str, extra: str = "") -> bool:
        """The guard (HLR-504): an open task that open tasks wait on is not
        archived or deleted. True when refused — said with the waiters named."""
        board = self._real_board()
        why = archive_refusal(board, task, verb)
        if why is None:
            return False
        self.notify(why + extra, title="Links", severity="warning", markup=False)
        return True

    def _notify_folded(self, task: Task) -> None:
        """A task `]` finished: on the gantt it keeps its quiet row now (done
        work stays visible until it is archived, 2026-10-26), so say it is done
        and stays, once, with the way back (answer D14, HLR-206). The title is
        board text: shown raw with markup OFF, never escaped (security S-1)."""
        if task.milestone:
            group = gantt_group_key(self.board, task)
            board = self._view_board()
            g = next((g for g in gantt_plan(board, self.show_archived, None, date.today(),
                                            10 ** 6, self.focused_project_id)
                      if group_key(g.project) == group), None)
            if g is not None and any(t is task for t in g.rows):
                # a reached milestone stays drawn among its group's rows (D-606, D-614)
                glyph, _style, chip = milestone_mark(task, board, date.today())
                self.say_outcome(f"{clip(task.title, 40)} reached · {glyph}{chip}",
                                 undo=True)
                return
        self.say_outcome(f"{task.title} done · kept on the gantt", undo=True)

    def action_prio_cycle(self) -> None:
        """`!` — cycle the selected task's priority low→normal→high→low."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        self._undo_stack.append(self._snapshot(task))
        task.priority = next_priority(task.priority)
        board.save()
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    def action_milestone_toggle(self) -> None:
        """`M` — the selected task becomes a milestone (one date, its due) or a
        task again (LLR-601.2). A task with no date is refused and nothing is
        written; otherwise ONE undo step, taken before the change, and a toast
        saying where the milestone now shows."""
        if self._pinfo_active():
            self._pinfo_migrate_detected()
            return
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        snap = self._snapshot(task)
        old_start = parse_iso(task.start_date)
        err = set_milestone(task, not task.milestone)
        if err:
            self.notify(err, title="Milestone", severity="warning", markup=False)
            return
        self._undo_stack.append(snap)
        board.save()
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()
        name = clip(task.title, 40)
        if not task.milestone:
            self.say_outcome(f"{name} is a task again", undo=True)
            return
        day = parse_iso(task.due_date)
        moved = (f" · start was {_md(old_start)}"
                 if old_start is not None and old_start != day else "")
        glyph, _style, chip = milestone_mark(task, board, date.today())
        late = f" · {chip}" if chip.startswith("▲") else ""
        self.say_outcome(f"{name} is a milestone · {glyph} {_md(day)}{moved}{late} · "
                         f"{self._milestone_where(task)}", undo=True)

    def _milestone_where(self, task: Task) -> str:
        """Where a milestone shows: on its project's kanban band only when that
        band is drawn here — the grouped project grouping and a project that
        still has an open card that is not a milestone (D-607, D-623)."""
        board = self._real_board()
        p = board.project_by_id(task.project_id)
        if (self.view_mode == "kanban" and self.kanban_presentation == "grouped"
                and self.kanban_group == "project" and p is not None
                and any(t.project_id == p.id and not t.milestone
                        and is_open(board, t) for t in board.tasks)):
            return f"on the {p.name} band"
        return "shown on the gantt"

    def _apply_editor_milestone(self, task: Task, want: bool,
                                prior_start: str | None = None,
                                was_milestone: bool = False) -> None:
        """The editor's milestone box, applied AFTER every other field (LLR-601.3):
        the due is the date, so a start that differs from it is replaced — and said
        when the task BECOMES a milestone or the user changed the start field (an
        existing milestone's untouched start field, still showing its old date, is
        not news: code review F-4, F2-1); a box ticked on a task with no date leaves
        it a task, and says so."""
        if not want:
            set_milestone(task, False)
            return
        start, due = parse_iso(task.start_date), parse_iso(task.due_date)
        if set_milestone(task, True):
            task.milestone = False
            self.notify("not a milestone — a milestone needs a date (other changes saved)",
                        title="Milestone", severity="warning", markup=False)
        elif (start is not None and due is not None and start != due
                and (not was_milestone or start != parse_iso(prior_start))):
            self.notify(f"milestone: the start follows the due ({_md(due)})",
                        title="Milestone", markup=False)

    def action_toggle_blocked(self) -> None:
        """`b` — the EXTERNAL block (`▲`): a block with no task to point at.
        It flips the flag and nothing else; waiting on another task is a link
        (`L`), never this flag (HLR-501, D-504)."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        self._undo_stack.append(self._snapshot(task))
        task.blocked = not task.blocked
        board.save()
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    # ---- links: `L` (HLR-502, LLR-502.1) -------------------------------------
    def action_link(self) -> None:
        """`L` — "this task waits on…": the picker (D-B2), or in the gantt the
        link mode drawn on the chart (D-A). Nothing without a selected task.
        In a lens `L` is refused on any row before either flow opens."""
        if self._board_wide_refusal("Link"):
            return
        task = self.selected_task
        if task is None:
            return
        if self.view_mode == "gantt":
            self.push_screen(GanttLinkMode(self.board, task, self.show_archived, date.today()),
                             lambda result: self._on_link_picked(task, result))
        else:
            self.open_link_picker(task)

    def open_link_picker(self, waiter: Task, after=None) -> None:
        if self._board_wide_refusal("Link"):
            return
        board = self._real_board()
        self.push_screen(LinkPicker(board, waiter),
                         lambda result: self._on_link_picked(waiter, result, after))

    def _on_link_picked(self, waiter: Task, result, after=None) -> None:
        if result:
            kind, value = result
            board = self._real_board()
            pred = board.task_by_id(value)
            if kind == "link" and pred is not None:
                self.link_tasks(waiter, pred)
            elif kind == "unlink" and pred is not None:
                self.unlink_tasks(waiter, pred)
            elif kind == "new":
                self._create_and_link(waiter, value)
            elif kind == "ask":
                self.push_screen(TextPrompt("New task it waits on", placeholder="title"),
                                 lambda title: self._ask_done(waiter, title, after))
                return
        if after is not None:
            after()

    def _ask_done(self, waiter: Task, title: str | None, after=None) -> None:
        if title:
            self._create_and_link(waiter, title)
        if after is not None:
            after()

    def link_tasks(self, waiter: Task, pred: Task) -> bool:
        """Add the link `waiter` waits on `pred` — refused with the reason when it
        is the task itself, a closed task or a loop (named by its path). One
        undo step. Titles are board text: raw, markup OFF (S1). Defence in
        depth: a predecessor id that is not a task of the open board is refused
        and never written (R-E5-1, LLR-5624.8)."""
        if self._real_board().task_by_id(pred.id) is None:
            if self._lens_on():
                self._board_wide_refusal("Link")
            else:
                self.notify(f"{clip(pred.title, 40)} is not a task of this board.",
                            title="Links", severity="warning", markup=False)
            return False
        why = link_refusal(self._real_board(), waiter, pred)
        if why is not None:
            self.notify(why, title="Links", severity="warning", markup=False)
            return False
        if pred.id in waiter.depends_on:
            return False
        self._undo_stack.append(self._snapshot(waiter))
        waiter.depends_on = [*waiter.depends_on, pred.id]
        self.board.save()
        self.refresh_view()
        self.say_outcome(f"{clip(waiter.title, 40)} waits on {clip(pred.title, 40)}",
                         undo=True)
        return True

    def unlink_tasks(self, waiter: Task, pred: Task) -> None:
        """Remove the link `waiter` waits on `pred`. One undo step."""
        if pred.id not in waiter.depends_on:
            return
        self._undo_stack.append(self._snapshot(waiter))
        waiter.depends_on = [x for x in waiter.depends_on if x != pred.id]
        self.board.save()
        self.refresh_view()
        self.say_outcome(f"{clip(waiter.title, 40)} no longer waits on "
                         f"{clip(pred.title, 40)}", undo=True)

    def _chainmap_unlink(self) -> None:
        """`x` on the chain map (LLR-801.2): remove the selected task's FIRST
        incoming link through the shipped `unlink_tasks` seat; when it waits on
        nothing, refuse with the verbatim toast and write nothing."""
        task = self.selected_task
        if task is None:
            return
        pred = self.board.task_by_id(task.depends_on[0]) if task.depends_on else None
        if pred is None:
            self.notify("nothing to remove — the selection waits on no task",
                        title="Links", severity="warning", markup=False)
            return
        self.unlink_tasks(task, pred)

    # ---- moving ONE task to another board (hotfix 2026-11-05, `O`) ------------
    def action_task_move_board(self) -> None:
        """`O` — the selected task leaves for another board, whole. The project
        move's machinery, one task wide: the board picker (`MoveTarget`), the
        target project's picker (Inbox allowed), then the confirm (`MoveConfirm`,
        `y`/`n`) — same lock, backups, history lines and move log. Links between
        the task and this board's other tasks are dropped, listed in the confirm
        and the log, exactly as a project move lists them. `u` cannot undo it;
        a task shared in team mode is refused. In a lens `O` is refused."""
        if self._pinfo_active():
            self._pinfo_open_images_raw()
            return
        if self._board_wide_refusal("Move to board"):
            return
        task = self.selected_task
        if task is None or self.board is None:
            return
        if self.board_id is None:
            self.notify("This board is not listed (--open): open it with --board to move "
                        "its tasks.", title="Boards", severity="warning", markup=False)
            return
        others = [e for e in self.registry.active() if e.id != self.board_id]
        if not others:
            self.notify("There is no other board to move it to — B, then n, creates one.",
                        title="Boards", severity="warning", markup=False)
            return
        boards = {e.id: peek_board(e.path) for e in others}
        proj = self.board.project_by_id(task.project_id)
        name, color = task.title, (proj.color if proj is not None else "sky")
        self.push_screen(MoveTarget(name, color, 1, others, boards),
                         lambda bid, t=task: self._task_move_target(t, bid))

    def _task_move_target(self, task: Task, bid: str | None) -> None:
        if not bid:
            return
        # read again now: the picker's copy may be older than the file (security F1)
        dst = peek_board(self.registry.get(bid).path)
        self.push_screen(MoveProjectTarget(task.title, self.registry.get(bid).name, dst),
                         lambda pid, t=task, d=dst, b=bid:
                         self._task_move_project(t, d, b, pid))

    def _task_move_project(self, task: Task, dst: Board, bid: str,
                           target_pid: str | None) -> None:
        if target_pid is None:
            return                       # the picker was cancelled
        plan = task_move_plan(self.board, dst, task.id, self.move_team_ids(self.board),
                              self.move_team_ids(dst))
        if plan.refusal:
            self.notify(f"{clip(task.title, 40)} was not moved to "
                        f"{self.registry.get(bid).name}: {plan.refusal}.",
                        title="Boards", severity="warning", markup=False)
            return
        src_e, dst_e = self.registry.get(self.board_id), self.registry.get(bid)
        proj = self.board.project_by_id(task.project_id)
        shown = SimpleNamespace(name=task.title, color=proj.color if proj else "sky")
        self.push_screen(MoveConfirm(plan, shown, self.board, src_e, dst_e,
                                     date.today().isoformat(), what="task"),
                         lambda ok, t=task, d=dst, b=bid, p=target_pid, pl=plan:
                         self._task_move_confirmed(t, d, b, p, pl, ok))

    def _task_move_confirmed(self, task: Task, dst: Board, bid: str,
                             target_pid: str | None, plan, ok: bool) -> None:
        if not ok:
            return
        src_e, dst_e = self.registry.get(self.board_id), self.registry.get(bid)
        try:
            new_src, _steps = move_task(self.board, dst, task.id, target_pid, plan,
                                        date.today().isoformat(), (src_e.name, dst_e.name))
        except OSError as exc:
            if getattr(exc, "board", None) is not None:
                # the source file no longer holds the task: neither may the open
                # board, or the next save would write it back (architect A-27)
                self.after_move(exc.board)
            steps = getattr(exc, "steps", [])
            backups = (f" The backups (*.pre-move-{date.today().isoformat()}) are beside "
                       "each board file." if steps else "")
            self.notify(f"The move stopped: {exc}. Done: {', '.join(steps) or 'nothing'}."
                        + backups, title="Boards", severity="error", timeout=30, markup=False)
            return
        self.after_move(new_src)
        proj_name = (dst.project_by_id(target_pid).name if target_pid else "Inbox")
        self.notify(f"Moved {clip(task.title, 40)} to {dst_e.name} · {proj_name} · "
                    f"{len(plan.crossing)} link{'s' if len(plan.crossing) != 1 else ''} "
                    "dropped", title="Boards", timeout=30, markup=False)

    def _create_and_link(self, waiter: Task, title: str) -> None:
        """The picker's create row: a new task in the waiter's project, first
        phase, no dates, and the link to it. `u` takes the link back; the task
        stays (a modal add records nothing, LLR-010.1)."""
        title = strip_controls(title).strip()
        if not title:
            return
        if len(self.board.phases) < 2:
            # a one-phase board: its first phase is the last, so the new task
            # would be closed and the link refused (code review F4)
            self.notify("a one-phase board has no open phase to create it in",
                        title="Links", severity="warning", markup=False)
            return
        new = Task(title, project_id=waiter.project_id, phase=self.board.phases[0])
        self.board.add_task(new)
        self.link_tasks(waiter, new)

    def jump_to(self, task_id: str) -> None:
        """Select a linked task from the details view: focus and search are left
        so it can be drawn; archived work hidden by `v` is said, not jumped to."""
        task = self.board.task_by_id(task_id)
        if task is None:
            return
        if task.archived and not self.show_archived:
            self.notify(f"{clip(task.title, 40)} is archived — v shows it",
                        title="Links", markup=False)
            return
        self.focused_project_id = None
        self.search_query = None
        self.selected_task_id = task.id
        # the stage gantt's one selection is `stage_sel`: the task's row, set
        # before the paint mirrors it (LLR-5729.10, R-E5-6); a row it does not
        # draw is healed by the paint, and then said below
        self.stage_sel = ("task", task.id)
        self.refresh_view()
        if self.selected_task_id != task.id:
            # this view does not draw it (finished work folded away, a view of
            # pinned work only): say so rather than select something else
            self.notify(f"{clip(task.title, 40)} is not drawn in this view",
                        title="Links", markup=False)

    def action_due_bump(self, delta: int) -> None:
        """`+` / `=` (delta +1 — ONE aliased seat entry, §6.5 AMD-06) and `-`
        (delta −1): move the selected task's due date one WORKING day — the first
        working day after (or the last before) its own due, or from today when
        undated (LLR-5122.1-.3; the base lives in the engine's today rule,
        `plan_move`). Not view-scoped: it acts on the selection, like the
        other quick keys. The move ROUTES THROUGH THE CASCADE (LLR-604.2,
        batch 2026-10-06-batch-01): the chain follows by the project's rule,
        the toast names what moved, and one `u` takes the whole move back."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        cal = task_calendar(board, task)
        base = parse_iso(task.due_date) or date.today()
        target = add_workdays(base, delta, cal)
        self._apply_cascade(task, 0, (target - base).days)

    # ---- the when strip and the week shift (incS1, HLR-5651..5659) ----------
    def action_due(self) -> None:
        """`d` — open the one-line when strip for the selected task."""
        if self._foreign_refusal():
            return
        if getattr(self, "_when_strip", None) is not None:
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        echo = strip.echo_due(board, task, "", date.today())
        widget = strip.WhenStrip(self, task, echo=echo)
        self._when_strip = widget
        self._when_task_id = task.id
        self.mount(widget, after="#viewport")

    def _on_when_changed(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None:
            return
        if getattr(widget, "kind", "due") == "entry":
            self._on_entry_changed(text)
            return
        board = self._real_board()
        task = board.task_by_id(getattr(self, "_when_task_id", None))
        echo = strip.echo_due(board, task, text, date.today())
        widget.paint_echo(echo)

    def _on_when_submitted(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None:
            return
        if getattr(widget, "kind", "due") == "entry":
            self._commit_entry(text)
            return
        board = self._real_board()
        task = board.task_by_id(getattr(self, "_when_task_id", None))
        if task is None:
            return
        echo = strip.echo_due(board, task, text, date.today())
        widget.paint_echo(echo)
        if echo.ok:
            if self._commit_when(task, echo):
                self._close_when_strip()
            return
        kind = strip.parse_when(text)[0]
        if kind == "empty" or echo.text.endswith(" (unchanged) · ↵ keeps it"):
            self._close_when_strip()
            return
        # a refusal (parser, ordering, milestone): stay open and focused, no write
        try:
            self.screen.set_focus(widget.when_input, scroll_visible=False)
        except Exception:
            widget.when_input.focus()

    def _on_when_cancelled(self) -> None:
        self._close_when_strip()

    def _close_when_strip(self) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None:
            return
        self._when_strip = None
        self._when_task_id = None
        try:
            widget.when_input.value = ""
            widget.when_input.cursor_position = 0
        except Exception:
            pass
        try:
            widget.remove()
        except Exception:
            pass
        board = self.query_one("#board", BoardView)
        try:
            self.screen.set_focus(board, scroll_visible=False)
        except Exception:
            board.focus()

    def _commit_when(self, task: Task, echo: strip.Echo) -> bool:
        """Dispatch on the `WhenPlan` payload: cascade, direct set or clear."""
        plan = echo.plan
        if not isinstance(plan, strip.WhenPlan):
            return False
        if plan.kind == "cascade":
            return self._apply_cascade(task, plan.sd, plan.dd)
        board = self._real_board()
        snap = self._snapshot(task)          # BEFORE touching the dates (E3-S1-2)
        old_date = parse_iso(plan.old_iso)
        target = parse_iso(plan.target_iso)
        if plan.kind == "set":
            if target is None:
                return False
            if plan.field == "start":
                task.start_date = plan.target_iso
            else:
                task.due_date = plan.target_iso
        elif plan.kind == "clear":
            if plan.field == "start":
                task.start_date = None
            else:
                task.due_date = None
        else:
            return False
        self._undo_stack.append(snap)
        try:
            board.save_atomic()
        except (OSError, PermissionError) as exc:
            for f, v in snap["fields"].items():
                setattr(task, f, list(v) if f == "depends_on" else v)
            if self._undo_stack and self._undo_stack[-1] is snap:
                self._undo_stack.pop()
            if self._lens_on():
                self.recompose_lens()
            else:
                self.refresh_view()
            self.notify(f"Could not save the board: {exc}", title="When",
                        severity="warning", markup=False)
            return False
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()
        if plan.kind == "clear":
            was = _md(old_date) if old_date is not None else "none"
            base = (f"▌{clip(task.title, 40)} {plan.field} cleared "
                    f"(was {was})")
        else:
            word = "due" if plan.field == "due" else "starts"
            shown = _md(target) if target is not None else "none"
            base = f"▌{clip(task.title, 40)} {word} {shown}"
        self._outcome(base, title="When")
        return True

    def _outcome(self, text: str, undo: bool = True, title: str = "Move") -> None:
        """The ONE outcome seat (I-S3-1 / R-E3-3): `text` arrives WITHOUT
        ` · u undo`; `undo` appends it. The status line replaces the toast."""
        self.say_outcome(text, undo)

    def _week_shift(self, delta: int) -> None:
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            self.notify("A week shift needs a task with dates.", title="Week",
                        severity="warning", markup=False)
            return
        s = parse_iso(task.start_date)
        d = parse_iso(task.due_date)
        if s is None and d is None:
            self.notify("A week shift needs a task with dates.", title="Week",
                        severity="warning", markup=False)
            return
        if task.milestone:
            sd, dd = 0, delta
        else:
            sd = delta if s is not None else 0
            dd = delta if d is not None else 0
        self._apply_cascade(task, sd, dd)

    def action_week_later(self) -> None:
        self._week_shift(7)

    def action_week_earlier(self) -> None:
        self._week_shift(-7)

    # ---- moving linked dates (batch 2026-10-06-batch-01) --------------------
    CASCADE_VERB = {"flag": "flagged", "push_delta": "pushed", "together": "moved",
                    "push": "pushed"}   # strict push: accepted, never offered

    @staticmethod
    def _short_title(t: str, n: int) -> str:
        words = t.split()
        if not words:
            return ""
        out = words[0]
        for w in words[1:]:
            if len(out) + 1 + len(w) > n:
                break
            out += " " + w
        return out

    def _cascade_toast(self, task: Task, plan, sd: int = 0) -> str:
        """The C-3 toast on the contract's ladder (§1.3), PLAIN TEXT: the shipped
        law is that no toast parses markup (TC-401), so the prototype frame's
        colours stay out — the text the contract pins is the whole toast. The
        dependents sort tolerates a planned `None` due (code review 1-1)."""
        # the status line's outcome room beside the counter span once this outcome is in the tray,
        # less 9 (LLR-5804.6 as amended by LLR-6004.1, B8-2)
        width = outcome_room(self.screen.size.width - 2,
                             self._counter_text(self.screen, with_notice=True).cell_len) - 9
        deps = sorted((t for t in plan.moved if t != task.id
                       and plan.moved[t] != (None, None)),   # an undated dependent
                      key=lambda t: (plan.moved[t][1] is None, plan.moved[t][1] or date.min))
        nd = plan.moved[task.id][1]
        board = self._real_board()
        pr = board.project_by_id(task.project_id)
        over = plan.project_over.get(pr.id, 0) if pr else 0
        over_before = plan.project_over_before.get(pr.id, 0) if pr else 0

        def dmd(v):
            return _md(v) if v is not None else "no due"

        # the project's plan finish before and after the move (LLR-5015.2-.6):
        # omitted when unchanged (R-A2-3) and skipped for the Inbox (LLR-5015.4);
        # no new ladder rung — the shipped `fit` keeps the row ≤ width (LLR-5015.5).
        ends_seg = ""
        if pr is not None and plan.project_end_before != plan.project_end_after:
            ends_seg = (f"ends {dmd(plan.project_end_before)} → "
                        f"{dmd(plan.project_end_after)}")

        def clause(names_w: int) -> str:
            if plan.mode == "flag":
                if not plan.new_conflicts:
                    return ""
                verb = self.CASCADE_VERB[plan.mode]
                if names_w:
                    names = ", ".join(self._short_title(
                        board.task_by_id(w).title, names_w)
                        for w, _, _ in plan.new_conflicts)
                    days = {n for _, _, n in plan.new_conflicts}
                    if len(days) == 1:
                        return f"{verb} {names} +{days.pop()}d"
                    return (f"{verb} {len(plan.new_conflicts)} overlaps (" + ", ".join(
                        f"{self._short_title(board.task_by_id(w).title, names_w)} +{n}d"
                        for w, _, n in plan.new_conflicts) + ")")
                days = sorted({n for _, _, n in plan.new_conflicts})
                if len(days) == 1:
                    return f"{verb} {len(plan.new_conflicts)} +{days[0]}d each"
                return f"{verb} {len(plan.new_conflicts)} overlaps (" + "/".join(
                    f"+{n}d" for n in days) + ")"
            if not deps:
                return ""
            shifts = {plan.shift[t] for t in deps}
            verb = self.CASCADE_VERB[plan.mode]
            if names_w and len(shifts) == 1:
                names = ", ".join(self._short_title(
                    board.task_by_id(t).title, names_w) for t in deps)
                return f"{verb} {names} {next(iter(shifts)):+d} wd each"
            if names_w:
                names = ", ".join(f"{self._short_title(board.task_by_id(t).title, names_w)} "
                                  f"{plan.shift[t]:+d} wd" for t in deps)
                return f"{verb} {len(deps)} dependents ({names})"
            if len(shifts) == 1:
                return f"{verb} {len(deps)} {next(iter(shifts)):+d} wd each"
            return f"{verb} {len(deps)} (" + "/".join(f"{plan.shift[t]:+d} wd"
                                                      for t in deps) + ")"

        def toast(title_w, names_w, proj_full, keys):
            title = task.title if title_w is None else fit(task.title, title_w).rstrip()
            moved_due = nd is not None and plan.shift[task.id] != 0
            lead = (f"▌{title} due {_md(nd)} ({plan.lead_wd:+d} wd)" if moved_due
                    else f"▌{title} starts {_md(plan.moved[task.id][0])} ({plan.lead_wd:+d} wd)")
            segs = [lead]
            mid = clause(names_w)
            if mid:
                segs.append(mid)
            if over > over_before:            # the project SLIPS FURTHER past its due
                pn = pr.name if proj_full else next(iter(pr.name.split()), "")
                segs.append(f"{pn} +{over} wd past ◆")
            if ends_seg:
                segs.append(ends_seg)
            label = ("change for this move", "change", "")[keys]
            segs.append(f"m {label}" if label else "m")
            return " · ".join(segs)

        ladder = [(None, 12, True, 0), (None, 12, False, 0), (None, 12, False, 1),
                  (None, 8, False, 1), (None, 0, True, 0), (None, 0, True, 1),
                  (None, 0, False, 1), (12, 0, False, 1), (6, 0, False, 2)]
        row = next((r for a in ladder if vis(r := toast(*a)) <= width), toast(*ladder[-1]))
        if vis(row) > width:
            row = fit(row, width)
        return row

    def _apply_cascade(self, task: Task, sd: int, dd: int, *,
                       mode: str | None = None, say_solo: bool = True) -> bool:
        """The ONE seat for a date move (LLR-604.2): plan against the resolved
        mode, snapshot, apply, push ONE multi-task undo entry, save (atomically
        when the write touches more than one task — D-634) and say it. The bump
        and `m` say every move (say_solo, the default); the EDITOR passes
        say_solo=False — LLR-604.3/D-629: its save stays silent unless the
        cascade moved others or `flag` added overlaps. A failed board write
        restores the pre-move dates and undo stack, warns plain and returns
        False (LLR-5655.6)."""
        board = self._real_board()
        plan = plan_move(board, task.id, sd, dd,
                         mode or resolve_mode(board, task.id), date.today())
        snap = snapshot(board, plan)
        apply_plan(board, plan)
        entry = {"cascade": {
            "task_id": task.id, "sd": sd, "dd": dd, "mode": plan.mode,
            "tasks": [{"task_id": i, "fields": {"start_date": s, "due_date": d}}
                      for i, (s, d) in snap.items()]}}
        self._undo_stack.append(entry)
        try:
            if len(plan.moved) > 1:
                board.save_atomic()
            else:
                board.save()
        except (OSError, PermissionError) as exc:
            restore(board, snap)
            if self._undo_stack and self._undo_stack[-1] is entry:
                self._undo_stack.pop()
            if self._lens_on():
                self.recompose_lens()
            else:
                self.refresh_view()
            self.notify(f"Could not save the board: {exc}", title="When",
                        severity="warning", markup=False)
            return False
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()
        if say_solo or len(plan.moved) > 1 or plan.new_conflicts:
            self._outcome(self._cascade_toast(task, plan, sd))
        return True

    def action_cascade_mode(self) -> None:
        """`m` — re-apply the last date move under the next mode (LLR-604.4):
        flag → push_delta → together → flag. Works only while that move is the
        top of the undo stack; otherwise the refusal, verbatim, and nothing
        moves. The cycle never offers strict `push`. On the chain map the same
        key is view-dispatched: it cycles the selected task's PROJECT rule."""
        if self._foreign_refusal():
            return
        if self.view_mode == "chainmap":
            self._chainmap_cycle_rule()
            return
        board = self._real_board()
        entry = self._undo_stack[-1] if self._undo_stack else None
        if entry is None or "cascade" not in entry:
            self.notify("m re-applies the last date move — nothing to re-apply",
                        title="Move", severity="information", markup=False)
            return
        cas = entry["cascade"]
        task = board.task_by_id(cas["task_id"])
        if task is None:                       # C-5: the moved task is gone
            self.notify("m re-applies the last date move — nothing to re-apply",
                        title="Move", severity="information", markup=False)
            return
        self._undo_stack.pop()                 # undo the entry's writes first
        restore(board, {one["task_id"]: (one["fields"]["start_date"],
                                         one["fields"]["due_date"])
                        for one in cas["tasks"]})
        nxt = CASCADE_MODES[(CASCADE_MODES.index(cas["mode"]) + 1) % len(CASCADE_MODES)]
        self._apply_cascade(task, cas["sd"], cas["dd"], mode=nxt)

    def action_chain_toggle(self) -> None:
        """`C` — the critical chain off/on, on the board, remembered (hotfix
        2026-11-05, the operator's item 1). Off takes the heavy `━` structure,
        the critical styling and the chain mentions out of every drawing site;
        the gantt and chain-map legends say `chain off · C` instead. The state
        persists in the board's settings, so the next open honours it; the
        default is on, so a never-toggled board renders as before. The toast
        names the key both ways — discoverability WAS the defect."""
        if self.board is None:
            return
        on = not self.board.chain_shown()
        self.board.set_chain_shown(on)
        self.board.save()
        self.refresh_view()
        self.notify("Critical chain off · C turns it on" if not on
                    else "Critical chain on · C turns it off",
                    title="Chain", severity="information", markup=False)

    def _chainmap_cycle_rule(self) -> None:
        """`m` on the chain map (LLR-802.1): cycle the selected task's PROJECT
        rule stay → push → together → stay via the shipped lenient read, write
        the STORED string to `extra["date_links"]`, save and refresh the footer.
        A setting, not a move — no undo entry, nothing tops the cascade stack."""
        task = self.selected_task
        if task is None:
            return
        pr = self.board.project_by_id(task.project_id)
        if pr is None:
            return
        mode = resolve_mode(self.board, task.id)
        nxt = CASCADE_MODES[(CASCADE_MODES.index(mode) + 1) % len(CASCADE_MODES)]
        pr.extra["date_links"] = nxt
        self.board.save()
        self.refresh_view()

    # ---- undo (LLR-010.1: a session LIFO of pre-mutation snapshots) --------
    # The covered domain is EXACTLY the quick keys of §3.0 plus archive `x`
    # and delete `d` (§6.5 AMD-05). Collapse/sort/group/focus are VIEW state —
    # they mutate nothing, so there is nothing to undo. A modal add records
    # NOTHING: creation is deliberate, deletion covers the destructive path.
    _UNDO_FIELDS = ("phase", "phase_changed", "priority", "blocked",
                    "due_date", "archived", "pinned", "depends_on",
                    "start_date", "milestone")

    def _snapshot(self, task: Task, *, deleted: bool = False) -> dict:
        """The pre-mutation state of ONE task: the `_UNDO_FIELDS` VERBATIM
        — the stamp included, because restoring `phase` without `phase_changed`
        would fabricate a fresh-looking card (the models.py:1016 honesty rule).
        A delete keeps the FULL task object and its position, so the
        resurrection brings back the SAME id — a copy with a new id would
        break line_map, nav and every later undo."""
        fields: dict[str, object] = {}
        for f in self._UNDO_FIELDS:
            v = getattr(task, f)
            if f == "depends_on":
                v = list(v)          # snapshot as a COPY; the blocked flow mutates the list
            fields[f] = v
        entry = {"task_id": task.id, "fields": fields}
        if deleted:
            entry["task"] = task
            entry["index"] = self._real_board().tasks.index(task)
        return entry

    def action_undo(self) -> None:
        """`u` — restore the most recent not-yet-undone mutation (one task or
        a whole cascade move; the entry's shape says which).

        LIFO, and an undo is NOT a new mutation (it pushes nothing, so `u`
        after `u` walks the stack down, never oscillates). A deleted task
        counts as restorable — its full snapshot re-inserts it with its
        original id; an entry whose task was PURGED since the snapshot (the
        one destructive route undo does not cover) is skipped; an empty or
        fully-stale stack says so through the notification channel and
        writes nothing. In a lens it undoes the open-board entry on the real
        open board behind the lens, never the lens copies, and recomposes.
        A failed board write restores the pre-key board in memory, re-pushes
        the entry and warns plain (LLR-5667.4, LLR-5678.4)."""
        board = self._real_board()
        lens_on = self._lens_on()

        def done():
            if lens_on:
                self.recompose_lens()
            else:
                self.refresh_view()

        def fail_save(exc, entry, rollback):
            board._log_write(False)
            self._undo_stack.append(entry)
            rollback()
            done()
            self.notify(f"Could not save the board: {exc}", title="When",
                        severity="warning", markup=False)

        while self._undo_stack:
            entry = self._undo_stack.pop()
            if "created" in entry:
                info = entry["created"]
                tid = info.get("task_id")
                task = board.task_by_id(tid)
                if task is None:
                    continue
                created_task = task
                idx = board.tasks.index(created_task)
                try:
                    board.log_next(undo=True)
                    board.delete_task(tid, atomic=True)
                except (OSError, PermissionError) as exc:
                    def rollback():
                        if board.task_by_id(tid) is None:
                            board.tasks.insert(min(idx, len(board.tasks)), created_task)
                    fail_save(exc, entry, rollback)
                    return
                if self.selected_task_id == tid:
                    self.selected_task_id = None
                done()
                self._outcome(f"Undone — {created_task.title} left the board.",
                              undo=False, title="Undo")
                return
            if "entry" in entry:
                # one committed entry is ONE step (incG2, LLR-5719.3): that entry
                # leaves, and the task a `t:` line created with it; a record whose
                # project or entry is gone, or whose stored value is no longer a
                # list, is stale: skipped with no write, continuing down the stack
                info = entry["entry"]
                project = board.project_by_id(info.get("project_id"))
                stored = project.extra.get("entries") if project is not None else None
                if not isinstance(stored, list):
                    continue
                idx = next((i for i, item in enumerate(stored)
                            if isinstance(item, dict) and item.get("id") == info.get("entry_id")),
                           None)
                if idx is None:
                    continue
                read = next((e for e in entries.project_entries(project)
                             if e.id == info.get("entry_id")), None)
                stage = next((s for s in project_stages(project)
                              if read is not None and s.id == read.stage), None)
                where = stage.name if stage is not None else entries.STAGE_GONE
                tid = info.get("task_id")
                task = board.task_by_id(tid) if tid else None
                before_tasks = list(board.tasks)
                rest = stored[:idx] + stored[idx + 1:]
                # the stored value as it was before the commit, exactly (R-E5-3):
                # a replaced non-list comes back, a stored `[]` stays `[]`, and a
                # key the commit created goes — commit + undo keep the bytes
                if not rest and "prior" in info:
                    project.extra["entries"] = copy.deepcopy(info["prior"])
                elif rest or info.get("had", False):
                    project.extra["entries"] = rest
                else:
                    del project.extra["entries"]
                try:
                    board.log_next(undo=True)
                    if task is not None:
                        board.delete_task(tid, atomic=True)
                    else:
                        board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        project.extra["entries"] = stored
                        board.tasks = before_tasks
                    fail_save(exc, entry, rollback)
                    return
                if task is not None and self.selected_task_id == tid:
                    self.selected_task_id = None
                done()
                said = entries.UNDO_TEXTS["task" if task is not None else "non_task"]
                self._outcome(said.format(stage=where), undo=False, title="Undo")
                return
            if "milestones" in entry:
                # the whole conversion is ONE step; the mark stays (D-610)
                prior = []
                for one in entry["milestones"]:
                    t = board.task_by_id(one["task_id"])
                    if t is not None:
                        for f, v in one["fields"].items():
                            cur = getattr(t, f)
                            prior.append((t, f, list(cur) if isinstance(cur, list) else cur))
                            setattr(t, f, v)
                try:
                    board.log_next(undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        for t, f, v in reversed(prior):
                            setattr(t, f, list(v) if isinstance(v, list) else v)
                    fail_save(exc, entry, rollback)
                    return
                done()
                self.say_outcome("Milestone conversion undone — the tasks are back as they were",
                                 undo=False)
                return
            if "migration" in entry:
                prior = []
                for one in entry["migration"]:
                    t = board.task_by_id(one["task_id"])
                    if t is not None:
                        for f, v in one["fields"].items():
                            cur = getattr(t, f)
                            prior.append((t, f, list(cur) if f == "depends_on" else cur))
                            setattr(t, f, list(v) if f == "depends_on" else v)
                try:
                    board.log_next(undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        for t, f, v in reversed(prior):
                            setattr(t, f, list(v) if f == "depends_on" else v)
                    fail_save(exc, entry, rollback)
                    return
                done()
                self.say_outcome("Links migration undone — the old links now read as waits.",
                                 undo=False)
                return
            if "cascade" in entry:
                cas = entry["cascade"]
                snap = {one["task_id"]: (one["fields"]["start_date"],
                                         one["fields"]["due_date"])
                        for one in cas["tasks"]}
                current = {}
                for tid in snap:
                    t = board.task_by_id(tid)
                    if t is not None:
                        current[tid] = (t.start_date, t.due_date)
                restore(board, snap)
                try:
                    board.log_next(undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    fail_save(exc, entry, lambda: restore(board, current))
                    return
                done()
                self._clear_outcome()
                return
            if "templates" in entry:
                n = len(entry["templates"])
                before_tasks = list(board.tasks)
                before_selected = self.selected_task_id
                removed = [t for t in board.tasks if t.id in entry["templates"]]
                board.tasks = [t for t in board.tasks
                               if t.id not in entry["templates"]]
                self.selected_task_id = None
                try:
                    board.log_next([history.deleted(t) for t in removed], undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        board.tasks = before_tasks
                        self.selected_task_id = before_selected
                    fail_save(exc, entry, rollback)
                    return
                done()
                self.say_outcome(f"Template insert undone — {n} task"
                                 f"{'s' if n != 1 else ''} removed", undo=False)
                return
            if "plan" in entry:
                # one keep is ONE step (batch 2026-12-18-batch-01, HLR-5850): its stages and
                # tasks still present leave, and the due date it set goes back while it is
                # still the one it wrote (R-OWN-8-2); a stale entry is skipped, no write
                info = entry["plan"]
                project = board.project_by_id(info.get("project_id"))
                if project is None:
                    continue
                sids, tids = set(info.get("stage_ids", ())), set(info.get("task_ids", ()))
                gone_stages = [st for st in project.stages
                               if isinstance(st, dict) and st.get("id") in sids]
                gone_tasks = [t for t in board.tasks if t.id in tids]
                give_back = bool(info.get("due_set")) and project.due_date == info.get("due_written")
                if not gone_stages and not gone_tasks and not give_back:
                    continue
                before_stages, before_tasks = list(project.stages), list(board.tasks)
                before_due = project.due_date
                project.stages[:] = [st for st in project.stages if st not in gone_stages]
                board.tasks[:] = [t for t in board.tasks if t.id not in tids]
                if give_back:
                    project.due_date = info.get("due_before")
                try:
                    board.log_next([history.deleted(t) for t in gone_tasks], undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        project.stages[:] = before_stages
                        board.tasks[:] = before_tasks
                        project.due_date = before_due
                    fail_save(exc, entry, rollback)
                    return
                held = self.plan_drafts.get((board_key(board.path), project.id))
                if held is not None:
                    held.pop("kept", None)
                done()
                self._outcome(self.PLAN_UNDONE.format(
                    stages=_plural(len(gone_stages), "stage"),
                    tasks=_plural(len(gone_tasks), "task"),
                    project=_plain_line(project.name)), undo=False, title="Undo")
                return
            if "project_info" in entry:
                # Project Info edit or task migration is ONE atomic undo step (HLR-6126):
                # restores prior notes/urls/images and optional task.archived; skips stale
                # entries whose project was deleted.
                info = entry["project_info"]
                project = board.project_by_id(info.get("project_id"))
                if project is None:
                    continue
                tid = info.get("task_id")
                task = board.task_by_id(tid) if tid else None
                before_notes = project.notes
                before_urls = list(project.urls)
                before_images = list(project.images)
                before_archived = task.archived if task is not None else None
                project.notes = info.get("notes", "")
                project.urls = list(info.get("urls", ()))
                project.images = list(info.get("images", ()))
                if task is not None and info.get("task_archived") is not None:
                    task.archived = bool(info["task_archived"])
                try:
                    board.log_next(undo=True)
                    board.save_atomic()
                except (OSError, PermissionError) as exc:
                    def rollback():
                        project.notes = before_notes
                        project.urls = before_urls
                        project.images = before_images
                        if task is not None and before_archived is not None:
                            task.archived = before_archived
                    fail_save(exc, entry, rollback)
                    return
                done()
                if self._pinfo_open:
                    self._pinfo_place()
                self.say_outcome(f"Undone — {info.get('label', 'project info')}", undo=False)
                return
            if "project_order" in entry:
                # one project move is ONE step (HLR-5615): restore the recorded
                # project ids over the current objects (per-id queues, so a
                # duplicate id restores positionally; missing skipped, new ones
                # after in their current order), save atomically, and roll back
                # in memory (keeping the consumed entry) if the write fails.
                before = list(board.projects)
                recorded = list(entry["project_order"])
                by_id: dict[object, list[Project]] = {}
                for p in board.projects:
                    by_id.setdefault(p.id, []).append(p)
                taken: dict[object, int] = {}
                restored: list[Project] = []
                for pid in recorded:
                    rows = by_id.get(pid)
                    i = taken.get(pid, 0)
                    if rows is not None and i < len(rows):
                        restored.append(rows[i])
                        taken[pid] = i + 1
                placed = {id(p) for p in restored}
                restored.extend(p for p in board.projects
                                if id(p) not in placed)
                board.projects[:] = restored
                try:
                    board.log_next(undo=True)
                    board.save_atomic()
                except OSError as exc:
                    board._log_write(False)
                    board.projects[:] = before
                    self._undo_stack.append(entry)
                    self.notify(f"The project order could not be saved: {exc}.",
                                title="Order", severity="warning", markup=False)
                    return
                done()
                self._outcome("Project order undone — the projects are back as they were.",
                              undo=False, title="Undo")
                return
            task = board.task_by_id(entry["task_id"])
            before_tasks = list(board.tasks)
            prior_fields = []
            if task is None:
                gone = entry.get("task")
                if gone is None:
                    continue
                idx = min(entry["index"], len(board.tasks))
                board.tasks.insert(idx, gone)
                task = gone
                back = [history.deleted(gone, back=True)]
            else:
                back = []
                for f, v in entry["fields"].items():
                    cur = getattr(task, f)
                    prior_fields.append((task, f, list(cur) if f == "depends_on" else cur))
                    setattr(task, f, list(v) if f == "depends_on" else v)
            try:
                board.log_next(back, undo=True)
                board.save_atomic()
            except (OSError, PermissionError) as exc:
                def rollback():
                    if prior_fields:
                        for t, f, v in reversed(prior_fields):
                            setattr(t, f, list(v) if f == "depends_on" else v)
                    else:
                        board.tasks = before_tasks
                fail_save(exc, entry, rollback)
                return
            self.selected_task_id = task.id
            self.stage_sel = ("task", task.id)     # the stage gantt's row too (R-E5-6)
            done()
            self.say_outcome(f"Undone — {task.title} is back as it was.", undo=False)
            return
        self._clear_outcome()
        self.notify("Nothing to undo.", title="Undo", severity="information", markup=False)

    # ---- rendering ---------------------------------------------------------
    def _view_board(self) -> Board:
        """The board the CURRENT view renders from: the real board, or a shallow
        filtered copy when a search query is active in kanban/gantt."""
        if not self.search_query or self.view_mode not in ("kanban", "gantt"):
            return self.board
        return filtered_board(self.board, self.search_query, self.show_archived)

    def _validate_focus(self) -> None:
        """A focus naming a project that is no longer visible — archived or
        deleted mid-session — drops to off on the next refresh (LLR-008.1),
        never strands the board behind a filter nothing can leave."""
        if self.focused_project_id is None:
            return
        visible = {p.id for p in self.board.visible_projects(self.show_archived)}
        if self.focused_project_id not in visible:
            self.focused_project_id = None

    def refresh_view(self) -> None:
        self._warn_history_error()    # every screen's board writes are said at the repaint
        self._validate_focus()
        if self._drag is not None:
            self._drag_cancel()
        # the stage gantt (incG3, E3-G3-5): its selection lives only while the
        # stage mode holds; outside it `stage_sel` is None and the row map empty
        stage = self._stage_scope() is not None
        if not stage:
            self.stage_sel = None
        elif isinstance(self.stage_sel, list):
            self.stage_sel = tuple(self.stage_sel)
        self._select_first()
        self._track_gantt_group()
        boards = self.query("#board")
        if not boards:
            self._stage_rows = {}
            self._hit_map = {}
            return
        board_widget = boards.first(BoardView)
        w = board_widget.size.width or 0
        vps = self.query("#viewport")
        h = vps.first().size.height if vps else (board_widget.size.height or 0)
        for _pass in range(3):
            # ONE `#board` update fed by `render_view` (E3-G3-11); a stage
            # selection the fresh row map no longer draws is healed and painted
            # again before the update (E3-G3-14), at most twice
            self._line_map: dict[str, int] = {}
            self._hit_map = {}
            stage_rows: dict[int, tuple] = {}
            content = render_view(self.view_mode, self.board, self.show_archived,
                                  self.selected_task_id, width=w, height=h,
                                  line_map=self._line_map,
                                  presentation=self.kanban_presentation, tick=_RENDER_TICK,
                                  kanban_sort=self.kanban_sort,
                                  kanban_group=self.kanban_group,
                                  kanban_collapsed=self.kanban_collapsed,
                                  kanban_focus=self.focused_project_id,
                                  gantt_focus=self.focused_project_id,
                                  gantt_previous=self._gantt_previous,
                                  lanes_presentation=self.lanes_presentation,
                                  focus_presentation=self.focus_presentation,
                                  gantt_presentation=self.gantt_presentation,
                                  search_query=self.search_query,
                                  team_state=self.team_state,
                                  team_filter=self.team_filter,
                                  setup_state=self._setup_state,
                                  stage_sel=self.stage_sel, stage_rows=stage_rows,
                                  hit_map=self._hit_map)
            self._stage_rows = stage_rows
            if not stage:
                break
            healed = self._stage_sel_reset(stage_rows)
            if healed == self.stage_sel:
                break
            self.stage_sel = healed
            self._mirror_stage_sel()
        board_widget.update(content)
        self._board_hover_clear()
        if stage:
            at = next((i for i, key in self._stage_rows.items() if key == self.stage_sel), None)
            if at is not None:
                self._scroll_selected_into_view(at)
        else:
            self._scroll_selected_into_view()
        self._heal_selection_after_repaint()
        self._last_render_date = date.today()
        if getattr(self, "_when_strip", None) is not None:
            widget = self._when_strip
            if getattr(widget, "kind", "due") == "add":
                self._on_add_changed(widget.when_input.value)  # type: ignore[union-attr]
            else:
                self._on_when_changed(widget.when_input.value)  # type: ignore[union-attr]
        if self._followup_noticed:
            self._tray_read(full=False)     # the open board recounted from memory (LLR-5806.5)

    def _heal_selection_after_repaint(self) -> None:
        """The resize heal in one pass (LLR-1105.1): re-verify the selection
        against the freshly-drawn `_line_map`. A selection the new frame does
        not name drops to the nearest painted row, or clears when the frame
        paints nothing. Scoped to the chain map — the one view whose selection
        must sit on a named tile — so every other view's repaint stays
        byte-identical (the grid/flow/standup views draw no task rows, and the
        kanban/gantt selections are healed by `_select_first` up front)."""
        if self.view_mode != "chainmap" or self.selected_task_id is None:
            return
        if self.selected_task_id in self._line_map:
            return
        if not self._line_map:
            self.selected_task_id = None
        else:
            self.selected_task_id = min(self._line_map, key=self._line_map.get)

    def _track_gantt_group(self) -> None:
        """In the gantt, remember the selection's group and the one it was in
        before, so the plan can keep the group just left open (LLR-207.2)."""
        task = self.selected_task
        if self.view_mode != "gantt" or task is None:
            return
        group = gantt_group_key(self.board, task)
        if group != self._gantt_group:
            if self._gantt_group is not None:
                self._gantt_previous = self._gantt_group
            self._gantt_group = group

    def _scroll_selected_into_view(self, idx: int | None = None) -> None:
        if idx is None:     # the stage gantt passes its selected row (E3-G3-14)
            idx = getattr(self, "_line_map", {}).get(self.selected_task_id)
        if idx is None:
            return
        vps = self.query("#viewport")
        if not vps:
            return
        vp = vps.first()
        h = vp.size.height or 0
        if h <= 0:
            return
        top = vp.scroll_offset.y
        if idx < top:
            vp.scroll_to(y=idx, animate=False)
        elif idx >= top + h:
            vp.scroll_to(y=idx - h + 1, animate=False)

    _WHEEL_VIEWS = frozenset(("swimlanes", "agenda", "gantt", "kanban",
                              "focus", "chainmap", "setup"))
    _CHIP_ACTIONS = frozenset(("focus_exit", "toggle_presentation", "collapse_toggle"))
    _CTX_ACTIONS = (
        "details", "edit", "due",
        "phase_move(-1)", "phase_move(1)",
        "stage_move(-1)", "stage_move(1)",
        "prio_cycle", "toggle_blocked", "pin_toggle", "milestone_toggle",
        "link", "week_later", "week_earlier", "task_move_board",
        "archive", "delete",
    )

    def _board_mouse_active(self) -> bool:
        """True when main-board pointer actions are permitted (no modal, strip, tray, or drawer)."""
        return (len(self.screen_stack) == 1
                and getattr(self, "_when_strip", None) is None
                and not self._tray_open
                and not self._pinfo_open)

    def _context_menu_items(self) -> list[tuple[str, str, str]]:
        """Derive ordered context menu entries strictly from KEYMAP filtered by view, stage scope, and check_action."""
        by_action = {k.action: k for k in KEYMAP}
        stage_on = self._stage_scope() is not None
        out: list[tuple[str, str, str]] = []
        for action in self._CTX_ACTIONS:
            k = by_action.get(action)
            if k is None:
                continue
            if k.views is not None and self.view_mode not in k.views:
                continue
            if action.startswith("stage_move(") and not stage_on:
                continue
            _ns, base, params = parse_action(k.action)
            if self.check_action(base, params) is False:
                continue
            out.append((k.show, k.label, k.action))
        return out

    def _board_context_menu(self, x: int, y: int, screen_x: int, screen_y: int) -> bool:
        """Select a right-clicked task and open the floating KEYMAP context menu anchored at the pointer."""
        if not self._board_mouse_active():
            return False
        hit = hit_at(self._hit_map, x, y)
        if hit is None or hit[0] != "task":
            return False
        task = self.board.task_by_id(hit[1])
        if task is None:
            return False
        items = self._context_menu_items()
        if not items:
            return False
        self._board_hover_clear()
        if self._stage_scope() is not None:
            self.stage_sel = ("task", task.id)
            self._mirror_stage_sel()
        else:
            self.selected_task_id = task.id
        self.refresh_view()
        offered = frozenset(act for _show, _lbl, act in items)

        async def _on_ctx(chosen: str | None) -> None:
            if chosen is not None and chosen in offered and self._board_mouse_active():
                await self.run_action(chosen)

        self.push_screen(ContextMenu(items, anchor=(screen_x, screen_y), title=task.title), _on_ctx)
        return True

    def _board_hover_clear(self) -> None:
        """Clear passive hover text on StatusLine without clobbering active outcomes."""
        self._last_hover_hit = None
        lines = self.query("#statusline")
        if lines:
            lines.first(StatusLine).set_hover("")

    def _board_hover(self, x: int, y: int) -> None:
        """Echo a quiet control-stripped hover summary on StatusLine with zero BoardView repaints."""
        if not self._board_mouse_active():
            self._board_hover_clear()
            return
        hit = hit_at(self._hit_map, x, y)
        if hit == self._last_hover_hit:
            return
        self._last_hover_hit = hit
        lines = self.query("#statusline")
        if not lines:
            return
        sl = lines.first(StatusLine)
        if hit is None:
            sl.set_hover("")
            return
        kind, target = hit
        summary = ""
        if kind == "task" and isinstance(target, str):
            t = self.board.task_by_id(target)
            if t is not None:
                parts = [strip_controls(t.title), strip_controls(t.phase or "")]
                if t.due_date:
                    parts.append(f"due {t.due_date}")
                summary = " · ".join(p for p in parts if p)
        elif kind == "stage" and isinstance(target, tuple) and len(target) == 3:
            proj = self.board.project_by_id(target[1])
            st = next((s for s in (project_stages(proj) if proj else ())
                       if s.id == target[2]), None)
            if st is not None:
                summary = f"stage · {strip_controls(st.name)}"
        elif kind == "entry" and isinstance(target, tuple) and len(target) == 3:
            proj = self.board.project_by_id(target[1])
            ent = next((e for e in (entries.project_entries(proj) if proj else ())
                        if e.id == target[2]), None)
            if ent is not None:
                summary = f"{strip_controls(ent.kind)} · {strip_controls(ent.text)}"
        elif kind == "chip" and isinstance(target, str):
            chip_labels = {
                "focus_exit": "click: clear project focus",
                "toggle_presentation": "click: switch layout (⇥)",
                "collapse_toggle": "click: toggle done rail (z)",
            }
            summary = chip_labels.get(target, "")
        elif kind == "setup" and isinstance(target, tuple) and len(target) == 2:
            summary = "click: select setup row · double-click: toggle or edit"
        sl.set_hover(summary)

    def _board_click(self, x: int, y: int, chain: int = 1) -> bool:
        """Handle a left-click (single or double) on the main board surface."""
        if not self._board_mouse_active():
            self._last_click = None
            return False
        hit = None
        if (chain >= 2 and self._last_click is not None
                and self._last_click[3] in ("task", "setup")
                and self._last_click[0] == self.view_mode
                and self._last_click[1] == x and self._last_click[2] == y):
            hit = (self._last_click[3], self._last_click[4])
        else:
            hit = hit_at(self._hit_map, x, y)
        if hit is None:
            self._last_click = None
            return False
        kind, target = hit
        if kind == "chip":
            self._last_click = None
            if not isinstance(target, str) or target not in self._CHIP_ACTIONS:
                return False
            if self.check_action(target, ()) is False:
                return False
            if target == "focus_exit":
                if self.focused_project_id is None:
                    return False
                self.focused_project_id = None
                if self._stage_scope() is not None:
                    self.stage_sel = None
                self.refresh_view()
                return True
            if target == "toggle_presentation":
                self.action_toggle_presentation()
                return True
            if target == "collapse_toggle":
                self.action_collapse_toggle()
                return True
            return False
        if chain == 1:
            self._last_click = (self.view_mode, x, y, kind, target)
        if kind == "task":
            if self.board.task_by_id(target) is None:
                self._last_click = None
                return False
            if self._stage_scope() is not None:
                self.stage_sel = ("task", target)
                self._mirror_stage_sel()
            else:
                self.selected_task_id = target
            self.refresh_view()
            if chain >= 2:
                self.action_details()
            return True
        if kind in ("stage", "entry"):
            if self._stage_scope() is None or target not in self._stage_rows.values():
                self._last_click = None
                return False
            self.stage_sel = target
            self._mirror_stage_sel()
            self.refresh_view()
            return True
        if kind == "setup" and self.view_mode == "setup" and self._setup_state is not None:
            if not (isinstance(target, tuple) and len(target) == 2
                    and all(isinstance(v, int) and not isinstance(v, bool) and v >= 0
                            for v in target)):
                self._last_click = None
                return False
            sec, row = target
            self._setup_state["cursor_section"] = sec
            self._setup_state["cursor_row"] = row
            self.refresh_view()
            if chain >= 2:
                if (sec == 0 and row in (0, 4)) or (
                        sec == 3 and self._calendar_row(row)[0] == "counters"):
                    self.action_setup_toggle()
                else:
                    self.action_setup_edit()
            return True
        return False

    def _consume_suppressed_click(self) -> bool:
        """Consume a single trailing left-click immediately after an active drag release."""
        if self._suppress_click:
            self._suppress_click = False
            return True
        return False

    def _restore_drag_status(self, prior: tuple[str, bool]) -> None:
        lines = self.query("#statusline")
        if not lines:
            return
        sl = lines.first(StatusLine)
        if prior[0]:
            sl.show(prior[0], prior[1])
        else:
            sl.clear()

    def _drag_cancel(self) -> bool:
        """Cancel any armed or active board drag, releasing capture and restoring prior status line."""
        drag = self._drag
        if drag is None:
            return False
        self._drag = None
        boards = self.query("#board")
        if boards:
            boards.first(BoardView).release_mouse()
        if drag.get("active"):
            self._suppress_click = True
            self._restore_drag_status(drag.get("prior_outcome", ("", False)))
        return True

    def _gantt_effective_deltas(self, task: Task, mode: str, delta: int) -> tuple[int, int]:
        s = parse_iso(task.start_date)
        d = parse_iso(task.due_date)
        try:
            if task.milestone:
                if d is not None:
                    _ = d + timedelta(days=delta)
                return (0, delta)
            if mode == "resize" and s is not None and d is not None:
                new_due = max(s, d + timedelta(days=delta))
                return (0, (new_due - d).days)
            if s is not None:
                _ = s + timedelta(days=delta)
            if d is not None:
                _ = d + timedelta(days=delta)
        except OverflowError:
            return (0, 0)
        return (delta if s is not None else 0, delta if d is not None else 0)

    def _board_drag_start(self, x: int, y: int) -> bool:
        """Arm a Gantt bar drag or Kanban card drag on the active main board."""
        if not self._board_mouse_active() or not isinstance(self._hit_map, dict):
            return False
        lines = self.query("#statusline")
        prior = lines.first(StatusLine).outcome if lines else ("", False)
        real_board = self._real_board()
        if self.view_mode == "gantt":
            gt = self._hit_map.get("gantt")
            if not isinstance(gt, dict):
                return False
            ax = gt.get("ax")
            field_x0 = gt.get("field_x0")
            if (not isinstance(ax, GanttAxis)
                    or isinstance(field_x0, bool) or not isinstance(field_x0, int) or field_x0 < 0
                    or isinstance(ax.w, bool) or not isinstance(ax.w, int) or ax.w <= 0
                    or isinstance(ax.k, bool) or not isinstance(ax.k, (int, float))
                    or not math.isfinite(ax.k) or ax.k <= 0
                    or not (field_x0 <= x < field_x0 + ax.w)):
                return False
            hit = gantt_drag_mode(self._hit_map, x, y)
            if hit is None:
                return False
            mode, tid = hit
            view_task = self.board.task_by_id(tid)
            if view_task is None:
                return False
            if self._lens_on():
                rec = origin(self.board, view_task)
                if rec is not None and not rec.own:
                    return False
            task = real_board.task_by_id(tid)
            if task is None:
                return False
            s = parse_iso(task.start_date)
            d = parse_iso(task.due_date)
            try:
                clipped_right = d is not None and ax.end_cell(d) >= ax.w
            except (OverflowError, ValueError, TypeError, ZeroDivisionError):
                return False
            if task.milestone or s is None or d is None or s >= d or clipped_right:
                mode = "move"
            self._drag = {
                "kind": "gantt", "mode": mode, "task_id": tid,
                "start_x": x, "start_y": y, "active": False,
                "prior_outcome": prior, "view_mode": self.view_mode,
            }
            return True
        if (self.view_mode == "kanban"
                and self.kanban_presentation in ("grouped", "lanes")
                and kanban_col_at(self._hit_map, x, y) is not None):
            hit = hit_at(self._hit_map, x, y)
            if hit is None or hit[0] != "task" or not isinstance(hit[1], str):
                return False
            tid = hit[1]
            view_task = self.board.task_by_id(tid)
            if view_task is None:
                return False
            if self._lens_on():
                rec = origin(self.board, view_task)
                if rec is not None and not rec.own:
                    return False
            task = real_board.task_by_id(tid)
            if task is None:
                return False
            self._drag = {
                "kind": "kanban", "task_id": tid, "orig_phase": task.phase,
                "start_x": x, "start_y": y, "active": False,
                "prior_outcome": prior, "view_mode": self.view_mode,
            }
            return True
        return False

    def _board_drag_move(self, x: int, y: int) -> None:
        """Update pure non-mutating live preview on StatusLine during an armed drag."""
        drag = self._drag
        if drag is None:
            return
        if not self._board_mouse_active() or drag.get("view_mode") != self.view_mode:
            self._drag_cancel()
            return
        kind = drag["kind"]
        if not drag["active"]:
            if kind == "gantt" and x == drag["start_x"]:
                return
            if kind == "kanban" and x == drag["start_x"] and y == drag["start_y"]:
                return
            drag["active"] = True
        real_board = self._real_board()
        task = real_board.task_by_id(drag["task_id"])
        if task is None:
            self._drag_cancel()
            return
        lines = self.query("#statusline")
        if not lines:
            return
        sl = lines.first(StatusLine)
        name = clip(strip_controls(task.title), 32)
        if kind == "gantt":
            raw_delta = gantt_drag_delta(self._hit_map, drag["start_x"], x)
            sd, dd = self._gantt_effective_deltas(task, drag["mode"], raw_delta)
            if sd == 0 and dd == 0:
                sl.show(f"{name} · no shift (release to cancel · esc cancel)", undo=False)
                return
            mode_rule = resolve_mode(real_board, task.id)
            try:
                plan = plan_move(real_board, task.id, sd, dd, mode_rule, date.today())
            except OverflowError:
                sl.show(f"{name} · date out of range (release to cancel · esc cancel)", undo=False)
                return
            old_end = plan.project_end_before
            new_end = plan.project_end_after
            parts = [f"{'Resize' if drag['mode'] == 'resize' else 'Move'} {name} ({dd:+d}d)"
                     if dd else f"Move {name} ({sd:+d}d)"]
            if old_end is not None and new_end is not None:
                if new_end != old_end:
                    parts.append(f"ends {_md(old_end)} → {_md(new_end)}")
                else:
                    parts.append(f"ends {_md(new_end)}")
            elif new_end is not None:
                parts.append(f"ends {_md(new_end)}")
            pushed = sum(1 for k, v in plan.moved.items()
                         if k != task.id and v != (None, None))
            if pushed:
                parts.append(f"+{pushed} pushed")
            elif plan.new_conflicts:
                n_cf = len(plan.new_conflicts)
                parts.append(f"{n_cf} conflict{'s' if n_cf != 1 else ''}")
            parts.append("esc cancel")
            sl.show(" · ".join(parts), undo=False)
            return
        col = kanban_col_at(self._hit_map, x, y)
        if col is None:
            sl.show(f"{name} · outside columns (release to cancel · esc cancel)", undo=False)
            return
        target_phase, _is_rail = col
        own_phases = {p.strip().lower(): p for p in real_board.phases}
        canon_target = own_phases.get(target_phase.strip().lower())
        if canon_target is None:
            sl.show(f"{name} · phase unavailable on open board (release to cancel)", undo=False)
            return
        if canon_target == task.phase:
            sl.show(f"{name} · {task.phase} (same column · esc cancel)", undo=False)
            return
        sl.show(f"Move {name}: {task.phase} → {canon_target} · release to drop · esc cancel", undo=False)

    def _board_drag_end(self, x: int, y: int) -> bool:
        """Commit a valid active drag with single undo entry or cancel cleanly restoring prior status line."""
        drag = self._drag
        if drag is None:
            return False
        self._drag = None
        active = bool(drag.get("active"))
        prior = drag.get("prior_outcome", ("", False))
        if not active:
            return False
        self._suppress_click = True
        if not self._board_mouse_active() or drag.get("view_mode") != self.view_mode:
            self._restore_drag_status(prior)
            return False
        real_board = self._real_board()
        task = real_board.task_by_id(drag["task_id"])
        if task is None:
            self._restore_drag_status(prior)
            return False
        if drag["kind"] == "gantt":
            raw_delta = gantt_drag_delta(self._hit_map, drag["start_x"], x)
            sd, dd = self._gantt_effective_deltas(task, drag["mode"], raw_delta)
            if sd == 0 and dd == 0:
                self._restore_drag_status(prior)
                return False
            prev_sel = self.selected_task_id
            prev_stage_sel = self.stage_sel
            if self._stage_scope() is not None:
                self.stage_sel = ("task", task.id)
                self._mirror_stage_sel()
            else:
                self.selected_task_id = task.id
            try:
                ok = self._apply_cascade(task, sd, dd)
            except OverflowError:
                ok = False
            if not ok:
                self.selected_task_id = prev_sel
                self.stage_sel = prev_stage_sel
                self._restore_drag_status(prior)
            return ok
        col = kanban_col_at(self._hit_map, x, y)
        if col is None:
            self._restore_drag_status(prior)
            return False
        target_phase, _is_rail = col
        own_phases = {p.strip().lower(): p for p in real_board.phases}
        canon_target = own_phases.get(target_phase.strip().lower())
        if canon_target is None or canon_target == task.phase:
            self._restore_drag_status(prior)
            return False
        lens_on = self._lens_on()
        kanban_grouped = self.view_mode == "kanban" and self.kanban_presentation == "grouped"
        was = None
        if kanban_grouped:
            for ci, c_ids in enumerate(self._nav_columns()):
                if task.id in c_ids:
                    was = (ci, c_ids.index(task.id))
                    break
        old_phase = task.phase
        old_changed = task.phase_changed
        snap = self._snapshot(task)
        waiting = waiting_ids(real_board)
        if not real_board.set_task_phase(task, canon_target):
            self._restore_drag_status(prior)
            return False
        self._undo_stack.append(snap)
        try:
            real_board.save_atomic()
        except (OSError, PermissionError) as exc:
            task.phase = old_phase
            task.phase_changed = old_changed
            if self._undo_stack and self._undo_stack[-1] is snap:
                self._undo_stack.pop()
            if lens_on:
                self.recompose_lens()
            else:
                self.refresh_view()
            self._restore_drag_status(prior)
            self.notify(f"Could not save the board: {exc}", title="Drag",
                        severity="warning", markup=False)
            return False
        self._warn_history_error()
        self.selected_task_id = task.id
        counted_rail = False
        if lens_on:
            self.recompose_lens()
        else:
            if was is not None:
                cols = self._nav_columns()
                if not any(task.id in c_ids for c_ids in cols):
                    counted_rail = True
                    col_list = cols[was[0]] if was[0] < len(cols) else []
                    if col_list:
                        self.selected_task_id = col_list[min(was[1], len(col_list) - 1)]
                    else:
                        self._relocate_out_of_collapsed()
            self.refresh_view()
        if counted_rail:
            self.say_outcome(f"{task.title} done · counted in the ✓ rail", undo=True)
        else:
            self.say_outcome(f"{task.title} → {canon_target}", undo=True)
        self._say_ready(waiting, task)
        return True

    def _board_wheel(self, delta: int) -> bool:
        """Handle mouse wheel scrolling on the main board viewport."""
        if not self._board_mouse_active() or self.view_mode not in self._WHEEL_VIEWS:
            return False
        self.action_cursor(delta)
        return True

    def action_view(self, mode: str) -> None:
        if mode not in VIEW_ORDER:
            return
        if self._pinfo_active() and mode in VIEW_ORDER[:9]:
            self._pinfo_open_url_index(VIEW_ORDER.index(mode))
            return
        if self._lens_on() and mode not in ("kanban", "gantt"):
            # the lens lives in the kanban and the gantt only (R-E1-5,
            # LLR-5628.3): leave it first, restoring the open board and its
            # ordinary label, before switching or staging setup
            self.leave_lens()
        if mode == "setup":
            self._pre_setup_view = self.view_mode
            self._setup_state = self._stage_setup_state()
        self.view_mode = mode
        self._refresh_keybar()      # the bar states the CURRENT view's keys
        self.refresh_view()

    def action_setup_exit(self) -> None:
        """`esc` in setup view: discard staged changes and return."""
        self._setup_state = None
        self.view_mode = self._pre_setup_view
        self._refresh_keybar()
        self.refresh_view()

    def action_setup_save(self) -> None:
        """`ctrl+s` in setup view: commit staged changes to team.json and
        board.settings, then sync and return to the previous view."""
        if self._setup_state is None:
            return
        state = self._setup_state
        enabled = state.get("enabled", False)
        shared_dir = state.get("shared_dir", "").strip()
        interval_minutes = state.get("interval_minutes", 30)
        user_id = state.get("user_id")

        self.board.settings["team_shared_dir"] = shared_dir if enabled else ""
        self.board.settings["team_user_id"] = user_id if enabled else None
        self.board.settings["team_sync_interval"] = interval_minutes

        if enabled and shared_dir:
            from .team_sync import _write_json
            path = Path(shared_dir)
            path.mkdir(parents=True, exist_ok=True)
            team_json_path = path / "team.json"
            # through the sync door: the phases and template republished below
            # come from a teammate's file (P2 A-3)
            existing = _read_json(team_json_path)
            version = 1
            if isinstance(existing, dict) and isinstance(existing.get("version"), int):
                version = existing["version"] + 1

            team_projects = []
            for p in state.get("projects", []):
                if not p.get("shared"):
                    continue
                team_projects.append({
                    "id": p.get("id"),
                    "name": p.get("name"),
                    "color": p.get("color"),
                    "status": p.get("status", "on_track"),
                    "template": p.get("template", ""),
                })
            team_data = {
                "version": version,
                "phases": (existing.get("phases") if isinstance(existing, dict) else None)
                           or ["Backlog", "Doing", "Review", "Done"],
                "template": (existing.get("template") if isinstance(existing, dict) else None)
                            or {"fields": ["title", "assignee", "due", "priority"]},
                "projects": team_projects,
                "roster": [{"id": r.get("id"), "name": r.get("name"), "hue": r.get("hue", "mut")}
                           for r in state.get("roster", [])],
                "sync_tolerance_minutes": interval_minutes,
            }
            _write_json(team_json_path, team_data)

            # Re-initialize team state with new settings and sync once.
            self.team_state = TeamState.from_settings(shared_dir, user_id)
            if self.team_state is not None:
                self.team_state.load_config()
                self.team_state.user_id = user_id
                self._run_team_sync()

        cal = state.get("calendar")
        if cal is not None:
            self.board.settings["calendar"] = calendar_setting(
                self.board.settings.get("calendar"),
                tuple(cal.get("countries", [])),
                tuple(cal.get("add", [])),
                tuple(cal.get("drop", [])),
                counters=cal.get("counters"),
            )

        self.board.save()
        self._setup_state = None
        self.view_mode = self._pre_setup_view
        self._refresh_keybar()
        self.refresh_view()

    def _setup_cursor_item(self) -> tuple[str, int, int]:
        """Return (section_name, row_index, max_rows) for the current setup cursor."""
        if self._setup_state is None:
            return ("", 0, 0)
        sec = self._setup_state.get("cursor_section", 0)
        row = self._setup_state.get("cursor_row", 0)
        equipo_max = 5
        proj_max = max(1, len(self._setup_state.get("projects", [])))
        roster_max = max(1, len(self._setup_state.get("roster", [])))
        if sec == 0:
            return ("equipo", row, equipo_max)
        if sec == 1:
            return ("proyectos", row, proj_max)
        if sec == 2:
            return ("roster", row, roster_max)
        cal = self._setup_state.get("calendar") or {}
        cal_max = 9 + len(cal.get("add", [])) + len(cal.get("drop", []))
        return ("calendar", row, cal_max)

    def action_setup_section(self) -> None:
        """`tab` cycles the active section in setup."""
        if self._setup_state is None:
            return
        self._setup_state["cursor_section"] = (self._setup_state.get("cursor_section", 0) + 1) % 4
        self._setup_state["cursor_row"] = 0
        self.refresh_view()

    def _calendar_row(self, row: int) -> tuple[str, int]:
        """Classify a calendar-section row (I-C1-4): `(kind, index)` where kind
        is `working_days`, `country`, `group_add`, `add_date`, `group_drop`,
        `drop_date`, `counters` or `none`. The section holds
        `9 + len(add) + len(drop)` selectable rows; the preview is never one."""
        cal = (self._setup_state or {}).get("calendar") or {}
        n_add = len(cal.get("add", []))
        n_drop = len(cal.get("drop", []))
        if row == 0:
            return ("working_days", 0)
        if 1 <= row <= 5:
            return ("country", row - 1)
        if row == 6:
            return ("group_add", 0)
        if 6 < row <= 6 + n_add:
            return ("add_date", row - 7)
        if row == 7 + n_add:
            return ("group_drop", 0)
        if 7 + n_add < row <= 7 + n_add + n_drop:
            return ("drop_date", row - 8 - n_add)
        if row == 8 + n_add + n_drop:
            return ("counters", 0)
        return ("none", 0)

    def _cycle_setup_counter(self) -> None:
        """Cycle the staged counter unit `calendar` → `workdays` →
        `workdays_holidays` → `calendar` (LLR-5412.2)."""
        if self._setup_state is None:
            return
        cal = self._setup_state.setdefault("calendar", {})
        order = ("calendar", "workdays", "workdays_holidays")
        cur = cal.get("counters")
        i = order.index(cur) if cur in order else 0
        cal["counters"] = order[(i + 1) % len(order)]

    def action_setup_edit(self) -> None:
        """`enter` edits the selected setup row."""
        if self._setup_state is None:
            return
        section, row, _ = self._setup_cursor_item()
        if section == "equipo" and row == 1:
            self.push_screen(TextPrompt("Shared directory", placeholder="path",
                                        initial=self._setup_state.get("shared_dir", "")),
                             self._on_setup_folder_edited)
        elif section == "equipo" and row == 3:
            self.push_screen(TextPrompt("Sync interval (minutes)", placeholder="5..120",
                                        initial=str(self._setup_state.get("interval_minutes", 30))),
                             self._on_setup_interval_edited)
        elif section == "proyectos":
            projects = self._setup_state.get("projects", [])
            if 0 <= row < len(projects):
                self.push_screen(TextPrompt("Project name", placeholder="name",
                                            initial=projects[row].get("name", "")),
                                 lambda name: self._on_setup_project_name_edited(row, name))
        elif section == "roster":
            roster = self._setup_state.get("roster", [])
            if 0 <= row < len(roster):
                self.push_screen(TextPrompt("Member name", placeholder="name",
                                            initial=roster[row].get("name", "")),
                                 lambda name: self._on_setup_member_name_edited(row, name))
        elif section == "calendar":
            # `↵` acts as `space` on a country row, as `a` on a date-group row,
            # and does nothing on `working days` or a date row (R-E1-24,
            # LLR-5403.3); on the counters row it cycles exactly as `space`
            # (LLR-5412.5).
            kind, _ = self._calendar_row(row)
            if kind == "country":
                self.action_setup_toggle()
            elif kind in ("group_add", "group_drop"):
                self.action_setup_add()
            elif kind == "counters":
                self._cycle_setup_counter()

    def _on_setup_folder_edited(self, value: str | None) -> None:
        if value is None or self._setup_state is None:
            return
        self._setup_state["shared_dir"] = value.strip()
        self.refresh_view()

    def _clamp_interval(self, value: str | None) -> int | None:
        """Parse and clamp a setup interval string to 5..120 minutes."""
        if value is None:
            return None
        try:
            minutes = int(value.strip())
        except ValueError:
            return None
        return min(120, max(5, minutes))

    def _on_setup_interval_edited(self, value: str | None) -> None:
        if self._setup_state is None:
            return
        minutes = self._clamp_interval(value)
        if minutes is None:
            return
        self._setup_state["interval_minutes"] = minutes
        self.refresh_view()

    def _on_setup_project_name_edited(self, idx: int, value: str | None) -> None:
        if value is None or self._setup_state is None:
            return
        projects = self._setup_state.get("projects", [])
        if 0 <= idx < len(projects):
            projects[idx]["name"] = value.strip() or projects[idx].get("id", "")
            self.refresh_view()

    def _on_setup_member_name_edited(self, idx: int, value: str | None) -> None:
        if value is None or self._setup_state is None:
            return
        roster = self._setup_state.get("roster", [])
        if 0 <= idx < len(roster):
            roster[idx]["name"] = value.strip() or roster[idx].get("id", "")
            self.refresh_view()

    def action_setup_toggle(self) -> None:
        """`space` toggles the selected setup control."""
        if self._setup_state is None:
            return
        section, row, _ = self._setup_cursor_item()
        if section == "equipo" and row == 0:
            self._setup_state["enabled"] = not self._setup_state.get("enabled", False)
        elif section == "equipo" and row == 4:
            # cycle identity through roster + None
            roster = self._setup_state.get("roster", [])
            ids = [None] + [r.get("id") for r in roster if r.get("id")]
            current = self._setup_state.get("user_id")
            try:
                nxt = ids[(ids.index(current) + 1) % len(ids)]
            except ValueError:
                nxt = ids[0] if ids else None
            self._setup_state["user_id"] = nxt
        elif section == "proyectos":
            projects = self._setup_state.get("projects", [])
            if 0 <= row < len(projects):
                projects[row]["shared"] = not projects[row].get("shared", False)
        elif section == "calendar":
            # `space` flips a country row and changes nothing on every other
            # calendar row (LLR-5403.1, LLR-5403.2); all countries off is
            # allowed, nothing else warns (R-E1-6, LLR-5408.1). On the
            # counters row `space` cycles the unit (LLR-5412.2, space only —
            # `↵` never reaches it).
            kind, index = self._calendar_row(row)
            if kind == "country":
                cal = self._setup_state.setdefault("calendar", {})
                countries = cal.setdefault("countries", [])
                code = dates.HOLIDAY_CODES[index]
                if code in countries:
                    countries.remove(code)
                else:
                    countries.append(code)
                    countries.sort(key=dates.HOLIDAY_CODES.index)
            elif kind == "counters":
                self._cycle_setup_counter()
        self.refresh_view()

    def action_setup_add(self) -> None:
        """`a` adds a roster member or project in setup, or opens the date
        prompt on a calendar date group."""
        if self._setup_state is None:
            return
        section, row, _ = self._setup_cursor_item()
        if section == "roster":
            self.push_screen(TextPrompt("New member id", placeholder="id"),
                             self._on_setup_member_added)
        elif section == "proyectos":
            self.push_screen(TextPrompt("New project id", placeholder="id"),
                             self._on_setup_project_added)
        elif section == "calendar":
            kind, _ = self._calendar_row(row)
            if kind in ("group_add", "group_drop"):
                group = "add" if kind == "group_add" else "drop"
                self.push_screen(
                    TextPrompt("New date", placeholder="e.g. 2027-01-28"),
                    lambda value, g=group: self._on_setup_date_added(value, group=g))

    def _on_setup_date_added(self, value: str | None, group: str | None = None) -> None:
        """The date-prompt handler (LLR-5404.2/.3/.5, LLR-5405.1-.3): reads the
        word with `read_date_word`; an empty or cancelled prompt stages nothing;
        a non-date shows `refusal_notice("date", text)`; a full list is refused
        first (R-E3-5), a duplicate in the same list changes nothing, and a date
        in the other list moves over — a date is never both added and dropped."""
        if self._setup_state is None or value is None or not value.strip():
            return
        if group is None:    # the prompt is modal: the cursor still names the list
            kind, _ = self._calendar_row(self._setup_state.get("cursor_row", 0))
            group = {"group_add": "add", "add_date": "add",
                     "group_drop": "drop", "drop_date": "drop"}.get(kind)
            if group is None:
                return
        text = value.strip()
        try:
            day = dates.read_date_word(text, date.today())
        except dates.DateWordError:
            self.notify(dates.refusal_notice("date", text),
                        severity="warning", markup=False)
            return
        if day is None:      # a blank word was screened above; never stage None
            return
        cal = self._setup_state.setdefault("calendar", {})
        target = cal.setdefault(group, [])
        other = cal.setdefault("drop" if group == "add" else "add", [])
        if len(target) >= _MAX_DATES:
            self.notify("Calendar: at most 366 dates in a list",
                        title="Calendar", severity="warning", markup=False)
            return
        if day in target:
            self.notify(f"Calendar: {day:%b} {day.day} {day.year} is already listed",
                        title="Calendar", severity="warning", markup=False)
            return
        if day in other:
            other.remove(day)
        target.append(day)
        target.sort()
        self.refresh_view()

    def _on_setup_member_added(self, value: str | None) -> None:
        if not value or self._setup_state is None:
            return
        uid = value.strip().lower()
        roster = self._setup_state.setdefault("roster", [])
        if any(r.get("id") == uid for r in roster):
            self.notify(f"Member '{uid}' already exists.", title="Setup",
                        severity="warning", markup=False)
            return
        roster.append({"id": uid, "name": uid, "hue": "mut"})
        self.refresh_view()

    def _on_setup_project_added(self, value: str | None) -> None:
        if not value or self._setup_state is None:
            return
        pid = value.strip().lower()
        projects = self._setup_state.setdefault("projects", [])
        if any(p.get("id") == pid for p in projects):
            self.notify(f"Project '{pid}' already exists.", title="Setup",
                        severity="warning", markup=False)
            return
        from .models import PROJECT_COLORS
        projects.append({"id": pid, "name": pid, "color": PROJECT_COLORS[0],
                         "status": "on_track", "template": "", "shared": False})
        self.refresh_view()

    def action_setup_remove(self) -> None:
        """`x` removes a roster member or project in setup."""
        if self._setup_state is None:
            return
        section, row, _ = self._setup_cursor_item()
        if section == "roster":
            roster = self._setup_state.get("roster", [])
            if 0 <= row < len(roster):
                removed = roster.pop(row)
                # clear user_id if it was the removed member
                if self._setup_state.get("user_id") == removed.get("id"):
                    self._setup_state["user_id"] = None
                self._setup_state["cursor_row"] = max(0, row - 1)
                self.refresh_view()
        elif section == "proyectos":
            projects = self._setup_state.get("projects", [])
            if 0 <= row < len(projects):
                projects.pop(row)
                self._setup_state["cursor_row"] = max(0, row - 1)
                self.refresh_view()
        elif section == "calendar":
            # `x` removes the date under the cursor (LLR-5404.4).
            kind, index = self._calendar_row(row)
            cal = self._setup_state.get("calendar") or {}
            if kind == "add_date":
                dates_list = cal.get("add", [])
                if 0 <= index < len(dates_list):
                    dates_list.pop(index)
                    self._setup_state["cursor_row"] = max(0, row - 1)
                    self.refresh_view()
            elif kind == "drop_date":
                dates_list = cal.get("drop", [])
                if 0 <= index < len(dates_list):
                    dates_list.pop(index)
                    self._setup_state["cursor_row"] = max(0, row - 1)
                    self.refresh_view()

    def action_team_filter_cycle(self) -> None:
        """Cycle the team-view classification filter: todo → equipo → personal.

        The filter is session-level and survives view hops. It affects both
        team views (V3 standup and V2 people lanes)."""
        modes = ("todo", "equipo", "personal")
        self.team_filter = modes[(modes.index(self.team_filter) + 1) % len(modes)]
        self.refresh_view()

    def _refresh_keybar(self) -> None:
        bars = self.query("#keybar")
        if bars:
            bars.first(KeyBar).refresh_bar(self.view_mode)

    def action_toggle_presentation(self) -> None:
        """Tab flips the kanban layout, cycles the Focus Board presentations,
        switches swimlanes grid/waves, or cycles setup sections; a no-op
        elsewhere."""
        if self.view_mode == "setup":
            self.action_setup_section()
            return
        if self.view_mode == "kanban":
            modes = ("grouped", "matrix", "lanes")
            self.kanban_presentation = modes[(modes.index(self.kanban_presentation) + 1)
                                             % len(modes)]
            self.refresh_view()
        elif self.view_mode == "focus":
            modes = ("tiles", "inspector", "images", "review", "stale")
            self.focus_presentation = modes[(modes.index(self.focus_presentation) + 1)
                                            % len(modes)]
            self.refresh_view()
        elif self.view_mode == "swimlanes":
            modes = ("grid", "waves")
            self.lanes_presentation = modes[(modes.index(self.lanes_presentation) + 1)
                                            % len(modes)]
            self.refresh_view()
        elif self.view_mode == "gantt":
            modes = ("stages", "tasks")
            if views_stage_scope(self.board, None, self.show_archived, date.today()) is None:
                self.gantt_presentation = "stages"
                self.say_outcome(
                    "No project has stages yet — press p in Kanban to plan stages.",
                    undo=False,
                )
                return
            self.gantt_presentation = modes[(modes.index(self.gantt_presentation) + 1)
                                            % len(modes)]
            if self.gantt_presentation == "tasks":
                if (self.selected_task_id is None
                        and isinstance(self.stage_sel, tuple)
                        and len(self.stage_sel) >= 2
                        and self.stage_sel[0] in ("stage", "entry")):
                    pid = self.stage_sel[1]
                    t = next((t for t in self.board.visible_tasks(self.show_archived)
                              if t.project_id == pid), None)
                    if t is not None:
                        self.selected_task_id = t.id
            else:
                if (self.focused_project_id is not None
                        and views_stage_scope(self.board, self.focused_project_id,
                                              self.show_archived, date.today()) is None):
                    self.focused_project_id = None
                if self.selected_task_id is not None:
                    t = self.board.task_by_id(self.selected_task_id)
                    p = (self.board.project_by_id(t.project_id)
                         if t is not None and t.project_id else None)
                    if p is not None and models.project_stages(p):
                        self.stage_sel = ("task", t.id)
            self.refresh_view()

    def action_pin_toggle(self) -> None:
        """`t` — pin/unpin the selected task so it appears in the Focus Board."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        self._undo_stack.append(self._snapshot(task))
        task.pinned = not task.pinned
        board.save()
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    def action_project_pin_toggle(self) -> None:
        """`T` — pin/unpin the whole project of the selected task."""
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        board = self._real_board()
        proj = board.project_by_id(task.project_id)
        if proj is None:
            self.notify("Inbox tasks have no project to pin.", title="Pin project",
                        severity="information")
            return
        proj.pinned = not proj.pinned
        board.save()
        shown = clip(proj.name, 40)
        self.notify(f'"{shown}" {"pinned" if proj.pinned else "unpinned"}',
                    title="Pin project", severity="information", markup=False)
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    def action_kanban_sort(self) -> None:
        """`s` — cycle the kanban column sort project→priority→due→recent→unblock;
        a no-op in every other view (the bar never advertises it there)."""
        if self.view_mode != "kanban":
            return
        modes = ("project", "priority", "due", "recent", "unblock")
        self.kanban_sort = modes[(modes.index(self.kanban_sort) + 1) % len(modes)]
        self.refresh_view()

    def action_kanban_group(self) -> None:
        """`g` — cycle the kanban column grouping project→priority→horizon;
        a no-op in every other view (same guard as the sort cycle)."""
        if self.view_mode != "kanban":
            return
        modes = ("project", "priority", "horizon")
        self.kanban_group = modes[(modes.index(self.kanban_group) + 1) % len(modes)]
        self.refresh_view()

    def action_project_move(self, delta: int) -> None:
        """`K`/`shift+up` and `J`/`shift+down` — move the selected card's project
        one place up/down in `board.projects` (HLR-5611..5619). Kanban only, and
        only where project bands are drawn (refused in a priority/horizon
        grouping unless the matrix layout is showing). One undo entry per move,
        saved atomically; a refused or failed save changes nothing. In a lens
        `K`/`J` are refused on any row."""
        if self._board_wide_refusal("Project order"):
            return
        if self.view_mode != "kanban":
            return
        if (self.kanban_presentation != "matrix"
                and self.kanban_group in ("priority", "horizon")):
            self.notify("Project order moves in the project grouping — press g.",
                        title="Order", severity="warning", markup=False)
            return
        task = self.selected_task
        if task is None:
            self.notify("No card selected.", title="Order",
                        severity="warning", markup=False)
            return
        proj = self.board.project_by_id(task.project_id)
        if proj is None:
            self.notify("Inbox tasks have no project to move.", title="Order",
                        severity="warning", markup=False)
            return
        shown = clip(proj.name, 40)
        if proj.archived:
            self.notify(f"{shown} is archived — an archived project keeps its place.",
                        title="Order", severity="warning", markup=False)
            return
        before = list(self.board.projects)
        if not self.board.move_project(proj.id, delta):
            text = (f"{shown} is already first." if delta == -1
                    else f"{shown} is already last.")
            self.notify(text, title="Order", severity="warning", markup=False)
            return
        entry = {"project_order": [p.id for p in before]}
        self._undo_stack.append(entry)
        try:
            self.board.save_atomic()
        except OSError as exc:
            self.board.projects[:] = before
            self._undo_stack.pop()
            self.notify(f"The project order could not be saved: {exc}.",
                        title="Order", severity="warning", markup=False)
            return
        self.refresh_view()
        direction = "up" if delta == -1 else "down"
        self._outcome(f"{shown} moved {direction} — the kanban and the gantt keep "
                      "this order; the presentation's ranked projects keep their "
                      "rank (K J there)", undo=True, title="Order")

    def action_collapse_toggle(self) -> None:
        """`z` — collapse THE LAST phase column to one `✓ N` summary row, or
        restore it. Session-level, needs NO selection, fires from anywhere in
        the kanban view (§6.5 AMD-02: the target is positional — the last
        phase in `board.phases` — never the selected task's phase); a no-op
        in every other view (same guard as the sort/group cycles)."""
        if self.view_mode != "kanban":
            return
        self.kanban_collapsed = not self.kanban_collapsed
        if self.kanban_collapsed:
            self._relocate_out_of_collapsed()
        self.refresh_view()

    def _relocate_out_of_collapsed(self) -> None:
        """A selection inside the just-collapsed terminal phase moves to the
        nearest visible task — the nearest non-empty column's FIRST card, the
        exact `action_hmove` landing rule — so the cursor never rests on a
        task the board no longer draws (HLR-007/LLR-007.1)."""
        task = self.selected_task
        if task is None or self.board.phase_index(task) != len(self.board.phases) - 1:
            return
        for col in reversed(self._nav_columns()):   # terminal phase already absent
            if col:
                self.selected_task_id = col[0]
                return
        self.selected_task_id = None

    def action_focus_cycle(self) -> None:
        """`F` — cycle the project focus through the visible projects in
        `board.visible_projects` order and then OFF (None); live in kanban and
        gantt, a view-guarded no-op elsewhere. Inbox is not a focus target
        (§6.2 D-5): focusing hides project-less tasks along with every other
        project. The filter itself lives in the shared ordering seat — this
        only holds the input."""
        if self.view_mode not in ("kanban", "gantt"):
            return
        if self._stage_scope() is not None:
            # the stage gantt (LLR-5727.2): the scope's staged projects in
            # composition order, then off — never a project without stages
            unfocused = views_stage_scope(self.board, None, self.show_archived, date.today())
            ids = [sc.project.id for sc in unfocused.scoped] if unfocused is not None else []
        else:
            ids = [p.id for p in self.board.visible_projects(self.show_archived)]
        cycle = ids + [None]
        try:
            nxt = cycle[(cycle.index(self.focused_project_id) + 1) % len(cycle)]
        except ValueError:
            nxt = cycle[0]              # a stale focus restarts the walk
        self.focused_project_id = nxt
        self.refresh_view()

    def action_focus_exit(self) -> None:
        """escape — clear search/focus in kanban/gantt, cancel setup, and do
        NOTHING otherwise (§6.5 AMD-03). In a lens it clears the search first,
        then the focus, and only with neither leaves the lens (LLR-5626.2). While the
        notice panel is open it closes it and touches nothing else (LLR-5808.2)."""
        if self._drag is not None:
            self._drag_cancel()
            return
        if self._tray_active():
            self._tray_close()
            return
        if self._pinfo_active():
            self._pinfo_close()
            return
        if self.view_mode == "setup":
            self.action_setup_exit()
            return
        if self.view_mode not in ("kanban", "gantt"):
            return
        # the stage gantt resets its selection at each change (LLR-5727.8)
        stage = self._stage_scope() is not None
        if self.search_query:
            self.search_query = None
            if stage:
                self.stage_sel = None
            self.refresh_view()
            return
        if self.focused_project_id is not None:
            self.focused_project_id = None
            if stage:
                self.stage_sel = None
            self.refresh_view()
            return
        if self._lens_on():
            self.leave_lens()

    def action_search(self) -> None:
        """`/` — prompt for a live filter query; applies to kanban and gantt.

        An empty query clears the filter. The filtered board is a shallow copy,
        so the underlying data is never touched."""
        if self.view_mode not in ("kanban", "gantt"):
            return
        self.push_screen(SearchPrompt("Filter tasks", initial=self.search_query or "",
                                      placeholder="type to filter…",
                                      people=self.people,
                                      open_person=lambda h: self.push_screen(PeopleDirectory(h)),
                                      on_directory_query=self._refresh_directories),
                         self._on_search_set)

    def _on_search_set(self, query: str | None) -> None:
        """Apply the filter query, treating an empty string as 'clear'."""
        if query is None:
            return
        self.search_query = query.strip() or None
        self.refresh_view()

    # ---- task CRUD ---------------------------------------------------------
    def action_add_task(self) -> None:
        if self._board_wide_refusal("Add task"):
            return
        if self.view_mode == "setup":
            self.action_setup_add()
            return
        if getattr(self, "_when_strip", None) is not None:
            return
        echo = strip.echo_add(self.board, self.selected_task, "",
                              date.today(),
                              focused_project_id=self.focused_project_id)
        widget = strip.WhenStrip(self, None, echo=echo, kind="add")
        self._when_strip = widget
        self._when_task_id = None
        self.mount(widget, after="#viewport")

    def _on_add_changed(self, text: str) -> None:
        """`Input.Changed` for the add strip: recompute the pure echo and paint
        it as markup-inert `Text`; clear any in-place refusal; write nothing."""
        widget = getattr(self, "_when_strip", None)
        if widget is None or getattr(widget, "kind", "due") != "add":
            return
        echo = strip.echo_add(self.board, self.selected_task, text,
                              date.today(),
                              focused_project_id=self.focused_project_id)
        widget.paint_echo(echo)

    def _on_add_cancelled(self) -> None:
        self._close_add_strip()

    def _close_add_strip(self) -> None:
        self._close_when_strip()

    def _commit_add_strip(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None or getattr(widget, "kind", "due") != "add":
            return
        echo = strip.echo_add(self.board, self.selected_task, text,
                              date.today(),
                              focused_project_id=self.focused_project_id)
        if not echo.ok or not isinstance(echo.plan, strip.AddPlan):
            widget.show_refusal(strip.ADD_EMPTY_REFUSAL)
            try:
                self.screen.set_focus(widget.when_input, scroll_visible=False)
            except Exception:
                widget.when_input.focus()
            return
        plan = echo.plan
        task = Task(title=plan.title, project_id=plan.project_id,
                    phase=plan.phase, due_date=plan.due_date)
        before_tasks = list(self.board.tasks)
        try:
            self.board.add_task(task)
        except (OSError, PermissionError) as exc:
            self.board.tasks = before_tasks
            self.refresh_view()
            self.notify(f"Could not save the board: {exc}", title="When",
                        severity="warning", markup=False)
            try:
                self.screen.set_focus(widget.when_input, scroll_visible=False)
            except Exception:
                widget.when_input.focus()
            return
        self._undo_stack.append(
            {"created": {"task_id": task.id, "title": task.title}})
        self.selected_task_id = task.id
        self._close_add_strip()
        self.refresh_view()
        self._outcome(strip.add_outcome(self.board, plan), undo=True)

    # ---- the entry log's one line (incG2, HLR-5713..5719) ---------------------
    def action_entry_strip(self) -> None:
        """`E` — open the entry kind of the one strip on the main screen: never
        a modal, never a second strip, never over a pushed screen. In a lens it
        is refused like `a` (R-E3-7: an entry is placed on no lens row)."""
        if len(self.screen_stack) > 1 or getattr(self, "_when_strip", None) is not None:
            return
        if self._board_wide_refusal("Entry"):
            return
        self._refresh_directories()
        echo = strip.echo_entry(self._real_board(), self._entry_selection(), "",
                                date.today())
        widget = strip.WhenStrip(self, None, echo=echo, kind="entry")
        self._when_strip = widget
        self._when_task_id = None
        self.mount(widget, after="#viewport")

    def _entry_selection(self):
        """The selection the entry lands on (LLR-5717.8): incG3's `stage_sel`
        when it names an entry, a stage or a task on the open board, else the
        selected task, else the focused project, else None. incG2 defines no
        selection attribute of its own."""
        board = self._real_board()
        sel = getattr(self, "stage_sel", None)
        if isinstance(sel, tuple) and sel:
            named = False
            if sel[0] == "task" and len(sel) == 2:
                named = board.task_by_id(sel[1]) is not None
            elif sel[0] in ("stage", "entry") and len(sel) == 3:
                proj = board.project_by_id(sel[1])
                if proj is not None and sel[0] == "stage":
                    named = any(s.id == sel[2] for s in project_stages(proj))
                elif proj is not None:
                    named = any(e.id == sel[2] for e in entries.project_entries(proj))
            if named:
                return sel
        tid = self.selected_task_id
        if tid is not None and board.task_by_id(tid) is not None:
            return ("task", tid)
        pid = self.focused_project_id
        if pid is not None and board.project_by_id(pid) is not None:
            return ("project", pid)
        return None

    def _on_entry_changed(self, text: str) -> None:
        """`Input.Changed` for the entry strip: recompute the pure echo and paint
        it as markup-inert `Text`; write nothing."""
        widget = getattr(self, "_when_strip", None)
        if widget is None or getattr(widget, "kind", "due") != "entry":
            return
        widget.paint_echo(strip.echo_entry(self._real_board(), self._entry_selection(),
                                           text, date.today()))

    def _commit_entry(self, text: str) -> None:
        """Enter in the entry strip (LLR-5719.1): a refused echo changes nothing
        and keeps the strip open; an accepted one is written in one save — for a
        `t:` line the task first (its `stage` field set), the entry holding its
        id, and `Board.add_task`'s own save — then one undo record, the strip
        closed, the outcome on the status line. A failed save restores the
        entries and tasks in memory and warns (R-E5-1, LLR-5719.4)."""
        widget = getattr(self, "_when_strip", None)
        if widget is None or getattr(widget, "kind", "due") != "entry":
            return
        board = self._real_board()
        today = date.today()
        echo = strip.echo_entry(board, self._entry_selection(), text, today)
        widget.paint_echo(echo)
        plan = echo.plan
        project = (board.project_by_id(plan.project_id)
                   if echo.ok and isinstance(plan, strip.EntryPlan) else None)

        def refocus():
            try:
                self.screen.set_focus(widget.when_input, scroll_visible=False)
            except Exception:
                widget.when_input.focus()

        if project is None:
            refocus()
            return
        outcome = strip.entry_outcome(board, plan)
        had_key = "entries" in project.extra
        before_value = project.extra.get("entries")
        before_tasks = list(board.tasks)
        task = None
        if plan.kind == "task":
            task = Task(title=plan.text, project_id=project.id, phase=board.phases[0],
                        start_date=plan.at, due_date=plan.due, stage=plan.stage,
                        extra={"people": list(plan.stakeholders)} if plan.stakeholders else {})
            plan.task_id = task.id
        taken = {e.id for e in entries.project_entries(project)}
        if isinstance(before_value, list):
            taken |= {item.get("id") for item in before_value if isinstance(item, dict)}
        eid = _new_id()
        while eid in taken:
            eid = _new_id()
        record = {"id": eid, "stage": plan.stage, "kind": plan.kind, "at": plan.at,
                  "text": plan.text, "owner": plan.owner, "next": plan.next,
                  "stakeholders": list(plan.stakeholders), "parent": plan.parent,
                  "task_id": plan.task_id}
        # a list is only ever appended to (R-E5-3): one at or over the cap was
        # refused by the echo above; a value that is not a list is replaced, and
        # the undo record keeps it so `u` puts it back exactly (LLR-5719.3)
        undo_info = {"project_id": project.id, "entry_id": eid, "task_id": plan.task_id,
                     "had": had_key}
        if isinstance(before_value, list):
            project.extra["entries"] = before_value + [record]
        else:
            project.extra["entries"] = [record]
            if had_key:
                undo_info["prior"] = copy.deepcopy(before_value)
        try:
            if task is not None:
                board.add_task(task)                   # its own save, the one save
            else:
                board.save()
        except (OSError, PermissionError) as exc:
            if had_key:
                project.extra["entries"] = before_value
            else:
                project.extra.pop("entries", None)
            board.tasks = before_tasks
            self.refresh_view()
            self.notify(f"{entries.MESSAGES['save_failure_prefix']}{exc}", title="Entry",
                        severity="warning", markup=False)
            refocus()
            return
        self._undo_stack.append({"entry": undo_info})
        self._close_when_strip()
        self.refresh_view()
        self._outcome(outcome, undo=True)

    def _open_task_modal_from_strip(self, text: str) -> None:
        widget = getattr(self, "_when_strip", None)
        if widget is None or getattr(widget, "kind", "due") != "add":
            return
        echo = strip.echo_add(self.board, self.selected_task, text,
                              date.today(),
                              focused_project_id=self.focused_project_id)
        plan = echo.plan if isinstance(echo.plan, strip.AddPlan) else None
        title = plan.title if plan is not None else ""
        due = plan.due_date if plan is not None else None
        project_id = plan.project_id if plan is not None else None
        self._close_add_strip()
        self._refresh_directories()
        self.push_screen(
            TaskModal(self._real_board(), None, people=self.people, marks=self.marks,
                      initial_title=title, initial_due=due,
                      initial_project=project_id),
            self._on_task_added)

    def _on_task_added(self, data: dict | None) -> None:
        if not data:
            return
        want = data.pop("milestone", False)
        country = data.pop("country", None)   # the code, or None for Default (R-E1-14)
        task = Task(**data)
        if country is not None:
            task.extra["country"] = country
        self._apply_editor_milestone(task, want)
        self.board.add_task(task)
        self.selected_task_id = task.id
        self.refresh_view()

    def action_details(self) -> None:
        """Read-only details view of the selected task (Enter), or edit the
        selected setup row when in setup view. On another board's row in a
        lens, leave the lens and open that task on its board (LLR-5626.1). While the
        notice panel is open it goes to the panel row's target (LLR-5812.1)."""
        if self._tray_active():
            self._tray_jump(self._tray_cursor)
            return
        if self.view_mode == "setup":
            self.action_setup_edit()
            return
        task = self.selected_task
        if task is None:
            return
        if self._lens_on():
            rec = origin(self.board, task)
            if rec is not None and not rec.own:
                entry = self.registry.get(rec.board_id) if rec.board_id else None
                name = entry.name if entry is not None else rec.board_name
                state = "file missing" if entry is None else file_state(entry.path)
                if state:
                    self.notify(f"{name}: {state}", title="Boards",
                                severity="warning", markup=False)
                    return
                try:
                    _read_board_path(entry.path)
                except Exception:
                    self.notify(f"{name}: file unreadable", title="Boards",
                                severity="warning", markup=False)
                    return
                # switch_board drops the lens and rolls its state back if the
                # target's migration refuses
                open_on_board(self, rec.board_id, rec.original_id)
                return
            self.push_screen(TaskDetails(task, self._real_board()))
            return
        self.push_screen(TaskDetails(task, self.board))

    def action_edit(self) -> None:
        if self._pinfo_active():
            self._pinfo_edit()
            return
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        self._refresh_directories()
        board = self._real_board()
        self.push_screen(TaskModal(board, task, people=self.people, marks=self.marks),
                        lambda data, t=task: self._on_task_edited(t, data))

    def _on_task_edited(self, task: Task, data: dict | None) -> None:
        if not data:
            return
        board = self._real_board()
        waiting = waiting_ids(board)
        archive = data.pop("archived", None)
        want = data.pop("milestone", None)
        country = data.pop("country", None)   # the code, or None for Default (R-E1-14)
        if country is not None:
            task.extra["country"] = country
        else:
            task.extra.pop("country", None)
        prior_start, was_milestone = task.start_date, task.milestone
        old_start, old_due = task.start_date, task.due_date
        new_start = data.pop("start_date", old_start)
        new_due = data.pop("due_date", old_due)
        n_s, o_s = parse_iso(new_start), parse_iso(old_start)
        sd = (n_s - o_s).days if n_s is not None and o_s is not None else 0
        n_d, o_d = parse_iso(new_due), parse_iso(old_due)
        dd = (n_d - o_d).days if n_d is not None and o_d is not None else 0
        for k, v in data.items():
            if k == "phase":
                # routed through the board so the move is DATED; assigning it
                # here would leave the stamp behind and momentum unknowable
                board.set_task_phase(task, v)
                continue
            setattr(task, k, v)
        # the DATE fields ride the cascade when they actually move (LLR-604.3):
        # the new value is written here (the milestone box reads it) and a field
        # whose change is a clean delta is put back to its OLD value so the
        # cascade applies it exactly once; a cleared/junk/undated field keeps
        # what the user typed (delta 0) and the cascade leaves it.
        task.start_date = new_start
        task.due_date = new_due
        if want is not None:
            self._apply_editor_milestone(task, want, prior_start, was_milestone)
        # the archive box is judged AFTER the edited phase (architect A-12): an
        # edit that finishes the task and archives it is allowed
        if archive is not None and not (archive and not task.archived and self._refuse(
                task, "archive", " — other changes saved")):
            task.archived = archive
        cascaded = False
        if sd or dd:
            if task.milestone:
                # the box has canonicalized (start == due, set_milestone): the
                # move that matters is the DUE's post-canonicalization delta; a
                # zero there means no date moved — the normal save persists the
                # box and the editor stays silent (code review K, TC-634)
                a, b = parse_iso(task.due_date), parse_iso(old_due)
                dd_eff = (a - b).days if a is not None and b is not None else 0
                if dd_eff:
                    task.start_date = old_start
                    task.due_date = old_due
                    self._apply_cascade(task, 0, dd_eff, say_solo=False)
                    cascaded = True
            else:
                task.start_date = old_start if sd else new_start
                task.due_date = old_due if dd else new_due
                self._apply_cascade(task, sd, dd, say_solo=False)
                cascaded = True
                # the undo entry must hold the TRUE pre-edit dates: a delta-0
                # field (a first date typed, say) kept its new value through the
                # restore dance, so put its old value back (TC-633)
                for one in self._undo_stack[-1]["cascade"]["tasks"]:
                    if one["task_id"] == task.id:
                        if not sd:
                            one["fields"]["start_date"] = old_start
                        if not dd:
                            one["fields"]["due_date"] = old_due
        if cascaded:
            self._warn_history_error()
            self._say_ready(waiting, task)
            return
        board.save()
        self._warn_history_error()
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()
        self._say_ready(waiting, task)

    def action_purge_done(self) -> None:
        """`X` — the ONE-TIME archive of finished work the board has no date for.

        Deliberate, never automatic: it says how many it is about to move and
        waits for a yes. The standing 20-day sweep cannot reach these tasks —
        an undated task is not old — so this is the only way they leave the
        board, and it is the user's decision rather than a timer's."""
        if self._board_wide_refusal("Purge done"):
            return
        pending = self.board.unstamped_done()
        if not pending:
            self.notify("No finished tasks are missing a completion date.",
                        title="Nothing to archive", severity="information")
            return
        self.push_screen(
            ConfirmModal(f"{len(pending)} finished task(s) have no completion "
                         "date, so the automatic sweep can never archive them. "
                         "Archive them now? They go to the normal archive — "
                         "'v' shows them, 'x' brings one back.",
                         confirm="Archive", variant="warning"),
            self._on_purge_confirmed)

    def _on_purge_confirmed(self, ok: bool | None) -> None:
        if not ok:
            return
        moved = self.board.archive_unstamped_done()
        self.board.save()
        self.refresh_view()
        self.notify(f"{len(moved)} finished task(s) archived. Press 'v' to see "
                    "them, 'x' to bring one back.",
                    title="Archived", severity="information", timeout=8, markup=False)

    def action_delete(self) -> None:
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None or self._refuse(task, "delete"):
            return
        self.push_screen(ConfirmModal(f"Delete '{task.title}'?"),
                        lambda ok, t=task: self._on_delete(t, ok))

    def _on_delete(self, task: Task, ok: bool) -> None:
        # judged again: a sync tick could have changed the board while the
        # confirm was open (security S-7)
        if not ok or self._foreign_refusal() or self._refuse(task, "delete"):
            return
        board = self._real_board()
        self._undo_stack.append(self._snapshot(task, deleted=True))
        board.delete_task(task.id)
        self.selected_task_id = None
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    def action_archive(self) -> None:
        """`x` — put a task away, bring it back, or remove a setup row. It SAYS
        SO EITHER WAY.

        The complaint this answers: with `v` off, archiving makes the row vanish,
        and a row vanishing is indistinguishable from a key that did nothing. The
        row disappearing IS the effect, but the screen never said which effect it
        was. So the app states the fact and names the way back — and since the
        batch-04 undo shipped, `u` also reverses it (LLR-010.1: archive is in
        the undo domain), so the pre-flip state is snapshotted first."""
        if self.view_mode == "setup":
            # FIRST: in Setup `x` removes a setup row and never touches the
            # task still selected on the board behind it (code review F2,
            # security S-7; operator: "Corregir en el 002")
            self.action_setup_remove()
            return
        if self.view_mode == "chainmap":
            # On the chain map `x` is view-dispatched (LLR-801.2): it removes
            # the selected task's first incoming link, refusing verbatim when
            # there is none. The shipped archive meaning is inert here.
            self._chainmap_unlink()
            return
        if self._foreign_refusal():
            return
        task = self.selected_task
        if task is None:
            return
        if not task.archived and self._refuse(task, "archive"):
            return
        board = self._real_board()
        self._undo_stack.append(self._snapshot(task))
        task.archived = not task.archived
        board.save()
        # the title is the user's text: shown raw with markup OFF, never escaped
        # (S1) — a title holding markup must never render as markup here
        shown = clip(task.title, 40)
        if task.archived:
            # WITH `v` OFF THE ROW LEAVES THE SCREEN, and the selection leaves
            # with it — so `x` on its own no longer targets this task. Saying
            # "x brings it back" there would be a promise the app does not keep.
            body = (f'"{shown}" archived · '
                    + ("x brings it back" if self.show_archived
                       else "v shows it, then x brings it back"))
        else:
            body = f'"{shown}" restored'
        self.notify(body, title="Archive", severity="information", markup=False)
        if self._lens_on():
            self.recompose_lens()
        else:
            self.refresh_view()

    def action_toggle_archived(self) -> None:
        self.show_archived = not self.show_archived
        self.refresh_view()

    def action_open_url(self) -> None:
        # the `H` export's offer first (PDR C8): single-use, live for the toast's 10 s;
        # after that `o` is the task's links again. Main screen only by construction:
        # a modal holds its own keys and the home's screens release only `quit`
        offer = self._report_offer
        if offer is not None:
            self._report_offer = None
            if self._report_clock() < offer[1]:
                self._open_report(offer[0])
                return
        if self._pinfo_active():
            self._pinfo_open_urls()
            return
        task = self.selected_task
        if not task:
            return
        for u in task.urls:                 # open EVERY valid http(s) URL
            v = valid_url(u)
            if v:
                webbrowser.open(v)

    def action_open_images(self) -> None:
        task = self.selected_task
        if not task:
            return
        self.push_screen(ImageViewer(task, self.board))

    def open_all_images_raw(self, task: Task) -> None:
        """Open every image on the task in its OS-default app / browser (raw)."""
        for ref in task.images:
            if not isinstance(ref, str):
                continue
            v = valid_url(ref)
            if v:
                webbrowser.open(v)
            else:
                self._open_local_image(ref)

    def _open_local_image(self, ref: str) -> None:
        """Open a validated existing regular local image path safely on Windows or POSIX."""
        if not isinstance(ref, str) or not ref or "\x00" in ref:
            return
        lead = ref.lstrip()
        if lead.replace("\\", "/").startswith("//"):
            return
        if lead.lower().startswith("file:"):
            return
        if Path(ref).suffix.lower() not in IMAGE_EXTS:
            return
        try:
            resolved = Path(ref).resolve()
            if str(resolved).replace("\\", "/").startswith("//"):
                return
            if resolved.suffix.lower() not in IMAGE_EXTS:
                return
            if not stat.S_ISREG(resolved.stat().st_mode):
                return
            if hasattr(os, "startfile"):
                os.startfile(ref)
            else:
                webbrowser.open(resolved.as_uri())
        except (OSError, ValueError, RuntimeError, webbrowser.Error):
            pass

    # ---- project -----------------------------------------------------------
    def tags_in_use(self, open_board) -> list[tuple[str, int]]:
        """`(tag, count)` pairs over every non-archived project on the active
        boards, sorted count descending then tag ascending. `open_board` is the
        real open board as the app holds it; each other active board's file is
        read once with `read_text` + `json.loads`, never `Board.load`, skipped
        on OSError/ValueError/non-dict, and never written (no sidecar)."""
        counts: dict[str, int] = {}

        def add(tags) -> None:
            for tag in tags:
                counts[tag] = counts.get(tag, 0) + 1

        def add_board_object(board) -> None:
            try:
                projects = board.projects
            except Exception:
                return
            for p in projects:
                if getattr(p, "archived", False) is True:
                    continue
                add(project_tags(p))

        def add_raw_board(raw: dict) -> None:
            projects = raw.get("projects")
            if not isinstance(projects, list):
                return
            for p in projects:
                if not isinstance(p, dict) or p.get("archived") is True:
                    continue
                add(normalise_tags(p.get("tags")))

        for e in self.registry.active():
            if e.id == self.board_id:
                add_board_object(open_board)
                continue
            try:
                ep = Path(e.path)
                if not stat.S_ISREG(ep.stat().st_mode):
                    continue
                raw = json.loads(ep.read_text(encoding="utf-8"))
            except (OSError, ValueError, RecursionError):
                continue
            if isinstance(raw, dict):
                add_raw_board(raw)
        if self.board_id is None and open_board is not None:
            add_board_object(open_board)
        return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))

    def action_add_project(self) -> None:
        if self._board_wide_refusal("New project"):
            return
        self.push_screen(
            ProjectModal(board_hint=calendar_names(self.board),
                         tags_in_use=self.tags_in_use(self.board)),
            self._on_project_added)

    PLAN_KEPT = "{project}: {stages} and {tasks} planned · plan finish {finish}"
    PLAN_DUE_SET = " · due set to {due}"
    PLAN_DUE_KEPT = " · its due date {due} kept"
    PLAN_UNDONE = "Plan undone — {stages} and {tasks} removed from {project}"
    PLAN_CHANGED = "Nothing kept — {project} is gone, archived or has stages now."
    PLAN_SAVE_FAILED = "Could not save the board: {reason}"

    def keep_plan(self, project_id: str, stages: list[dict], tasks: list, text: str,
                  deadline: date | None) -> bool:
        """`ctrl+s` on the Plan (batch 2026-12-18-batch-01, HLR-5848): add the stage dicts as
        they are and the tasks to the board, set the due date to the deadline when the project
        has none (R-OWN-8-2), ONE `save_atomic`, one undo entry, the gantt on the project.
        The project is re-checked first; a failed write rolls everything back."""
        board = self._real_board()
        key = (board_key(board.path), project_id)
        project = board.project_by_id(project_id)
        if project is None or project.archived or models.project_stages(project):
            name = self.plan_drafts.get(key, {}).get("project", "") \
                if project is None else project.name
            self.notify(self.PLAN_CHANGED.format(project=_plain_line(name)), title=PLAN_TITLE,
                        severity="warning", markup=False)
            return False
        due_before = project.due_date
        has_due = isinstance(due_before, str) and bool(due_before.strip())
        set_due = deadline is not None and not has_due
        stamped = models.stamp()
        for t in tasks:
            if t.created is None:
                t.created = stamped
        before_tasks = list(board.tasks)
        project.stages.extend(stages)
        board.tasks.extend(tasks)
        if set_due:
            project.due_date = deadline.isoformat()
        try:
            board.save_atomic()
        except (OSError, PermissionError) as exc:
            del project.stages[len(project.stages) - len(stages):]
            board.tasks[:] = before_tasks
            project.due_date = due_before
            self.notify(self.PLAN_SAVE_FAILED.format(reason=exc), title=PLAN_TITLE,
                        severity="warning", markup=False)
            return False
        self._undo_stack.append({"plan": {
            "project_id": project_id, "stage_ids": [st["id"] for st in stages],
            "task_ids": [t.id for t in tasks], "due_set": set_due, "due_before": due_before,
            "due_written": project.due_date if set_due else None}})
        entry = self.plan_drafts.setdefault(key, {})
        entry["text"] = entry["kept"] = text
        entry["project"] = project.name
        if isinstance(self.screen, PlanView):
            self.pop_screen()
        self.action_view("gantt")
        self.focused_project_id = project_id
        self.stage_sel = None
        self.refresh_view()
        finish = max((d for d in (parse_iso(st.get("end")) for st in stages) if d), default=None)
        line = self.PLAN_KEPT.format(
            project=_plain_line(project.name), stages=_plural(len(stages), "stage"),
            tasks=_plural(len(tasks), "task"),
            finish=entries.day_label(finish) if finish is not None else "")
        if set_due:
            line += self.PLAN_DUE_SET.format(due=entries.mon_d(deadline))
        elif deadline is not None:
            stored = parse_iso(due_before)
            shown = entries.mon_d(stored) if stored is not None else _plain_line(due_before)[:12]
            line += self.PLAN_DUE_KEPT.format(due=shown)
        self._outcome(line, undo=True, title=PLAN_TITLE)
        return True

    def action_plan(self) -> None:
        """`p`: the Plan (batch 2026-12-18-batch-01, HLR-5840) — a full screen for the project
        with no stage that is focused, else the one of the selected card, from the kanban."""
        if self._board_wide_refusal("Plan"):
            return

        def refuse(text: str) -> None:
            self.notify(text, title=PLAN_TITLE, severity="warning", markup=False)

        if self.view_mode != "kanban":
            return refuse(REFUSE_NOT_KANBAN)
        project = self.board.project_by_id(self.focused_project_id)
        if project is None:
            task = self.board.task_by_id(self.selected_task_id)
            project = self.board.project_by_id(task.project_id) if task is not None else None
        if project is None:
            return refuse(REFUSE_NO_PROJECT)
        if models.project_stages(project):
            return refuse(REFUSE_HAS_STAGES.format(name=_plain_line(project.name)))
        key = board_key(self.board.path)          # the drafts' board: its registry key
        draft = self.plan_drafts.get((key, project.id), {}).get("text", "")
        self.push_screen(PlanView(project.id, key, draft))

    def action_postmortem(self) -> None:
        """`r`: the postmortem (batch 2026-12-18-batch-02, HLR-5970) — a full screen with the
        closing numbers of the focused project, else of the selected card's, from the kanban or
        the gantt."""
        if self._board_wide_refusal("Postmortem"):
            return

        def refuse(text: str) -> None:
            self.notify(text, title=PM_TITLE, severity="warning", markup=False)

        if self.view_mode not in ("kanban", "gantt"):
            return refuse(PM_COPY["refuse_view"])
        project = self.board.project_by_id(self.focused_project_id)
        if project is None:
            task = self.board.task_by_id(self.selected_task_id)
            project = self.board.project_by_id(task.project_id) if task is not None else None
        if project is None:
            return refuse(PM_COPY["refuse_no_project"])
        self.open_postmortem(project.id)

    def open_postmortem(self, project_id: str, from_list: bool = False) -> None:
        """Read the history once, compile once, push the postmortem over the current screen
        (LLR-5970.6, .7); a project with no stage, a compilation that raises or gives nothing
        opens nothing and says why."""

        def refuse(text: str) -> None:
            self.notify(text, title=PM_TITLE, severity="warning", markup=False)

        board = self._real_board()
        project = board.project_by_id(project_id)
        if project is not None and not models.project_stages(project):
            key = "refuse_no_stages_list" if from_list else "refuse_no_stages"
            return refuse(PM_COPY[key].format(name=_plain_line(project.name)))
        try:
            pm, skipped, unreadable = compile_for(board, board.path, project_id, date.today())
        except Exception as exc:
            return refuse(PM_COPY["refuse_failed"].format(reason=type(exc).__name__))
        if pm is None:
            return refuse(PM_COPY["refuse_failed"].format(reason=PM_COPY["no_compilation"]))
        view = PostmortemView(project_id, board.path, pm, skipped)
        view.unreadable = unreadable
        self.push_screen(view)

    def _pinfo_refuse(self, text: str) -> None:
        """Single PINFO_TITLE warning notify site in app.py (LLR-6125.2)."""
        self.notify(text, title=PINFO_TITLE, severity="warning", markup=False)

    def _pinfo_drawer(self) -> ProjectInfoDrawer | None:
        stack = self.screen_stack
        found = stack[0].query(ProjectInfoDrawer) if stack else []
        return found.first() if found else None

    def _pinfo_active(self) -> bool:
        return self._pinfo_open and len(self.screen_stack) == 1

    def _pinfo_place(self, size=None) -> None:
        size = size or self.size
        drawer = self._pinfo_drawer()
        if drawer is None:
            return
        project = self._real_board().project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if not self._pinfo_open or project is None:
            self._pinfo_close()
            return
        side = size.width >= PANEL_SIDE_MIN
        mid = side and size.width < DRAWER_WIDE_MIN
        drawer.set_class(not side, "-full")
        drawer.set_class(mid, "-mid")
        drawer.styles.height = max(1, size.height - 3)
        drawer.display = True
        self.screen_stack[0].query_one("#viewport").display = side
        panel_w = size.width if not side else (DRAWER_W_MID if mid else DRAWER_W_WIDE)
        drawer.load_project(self._real_board(), project, panel_w)
        self.call_after_refresh(self.refresh_view)

    def _pinfo_close(self) -> None:
        self._pinfo_open = False
        drawer = self._pinfo_drawer()
        if drawer is not None:
            drawer.display = False
        if self.screen_stack and not self._tray_open:
            self.screen_stack[0].query_one("#viewport").display = True
        self.call_after_refresh(self.refresh_view)

    def _pinfo_scroll(self, delta: int) -> None:
        drawer = self._pinfo_drawer()
        if drawer is not None:
            drawer.scroll_body(delta)

    def _pinfo_open_url_index(self, idx: int) -> None:
        project = self._real_board().project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if project is None or not (0 <= idx < len(project.urls)):
            return
        v = valid_url(project.urls[idx])
        if v:
            webbrowser.open(v)

    def _pinfo_open_urls(self) -> None:
        project = self._real_board().project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if project is None:
            return
        for u in project.urls:
            v = valid_url(u)
            if v:
                webbrowser.open(v)

    def _pinfo_open_images_raw(self) -> None:
        project = self._real_board().project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if project is None:
            return
        for ref in project.images:
            if not isinstance(ref, str):
                continue
            v = valid_url(ref)
            if v:
                webbrowser.open(v)
                continue
            self._open_local_image(ref)

    def _pinfo_edit(self) -> None:
        board = self._real_board()
        project = board.project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if project is None:
            return
        self._refresh_directories()
        self.push_screen(
            ProjectInfoEditModal(board, project, people=self.people,
                                 on_directory_changed=self._refresh_directories),
            lambda data, p=project: self._save_project_info(p, data) if data is not None else None,
        )

    def _save_project_info(self, project: Project, data: dict) -> None:
        board = self._real_board()
        before_notes = project.notes
        before_urls = list(project.urls)
        before_images = list(project.images)
        project.notes = data.get("notes", "")
        project.urls = list(data.get("urls", ()))
        project.images = list(data.get("images", ()))
        label = f"{_plain_line(project.name)} project info updated"
        try:
            board.save_atomic()
        except (OSError, PermissionError) as exc:
            project.notes = before_notes
            project.urls = before_urls
            project.images = before_images
            self._pinfo_refuse(f"Could not save the board: {exc}")
            return
        self._undo_stack.append({
            "project_info": {
                "project_id": project.id,
                "notes": before_notes,
                "urls": before_urls,
                "images": before_images,
                "task_id": None,
                "task_archived": None,
                "label": label,
            }
        })
        self.refresh_view()
        if self._pinfo_open:
            self._pinfo_place()
        self.say_outcome(label, undo=True)

    def _pinfo_migrate_detected(self) -> None:
        board = self._real_board()
        project = board.project_by_id(self._pinfo_pid) if self._pinfo_pid else None
        if project is None:
            return
        cands = find_info_tasks(board, project.id)
        if not cands:
            self._pinfo_refuse(f'No "INFO" task found in {_plain_line(project.name)}.')
            return
        task = cands[0]
        self.push_screen(
            MigrateInfoModal(board, project, task),
            lambda choice, p=project, t=task: (
                self._apply_project_info_migration(p, t, choice)
                if choice in ("archive", "keep") else None
            ),
        )

    def action_migrate_task_to_project_info(self) -> None:
        """On-demand ctrl+p command: migrate any selected project task into Project Info."""
        while isinstance(self.screen, (HelpModal, HelpScreen)):
            self.pop_screen()
        if self._board_wide_refusal(PINFO_TITLE):
            return
        task = self.selected_task
        if task is None or task.archived:
            return self._pinfo_refuse("Select a non-archived project task first.")
        board = self._real_board()
        project = board.project_by_id(task.project_id) if task.project_id else None
        if project is None:
            return self._pinfo_refuse("Inbox tasks have no project — assign a project first.")
        if not (task.notes.strip() or task.urls or task.images):
            return self._pinfo_refuse("Selected task has no notes, URLs, or images to move.")
        self.push_screen(
            MigrateInfoModal(board, project, task),
            lambda choice, p=project, t=task: (
                self._apply_project_info_migration(p, t, choice)
                if choice in ("archive", "keep") else None
            ),
        )

    def _apply_project_info_migration(self, project: Project, task: Task, choice: str) -> None:
        board = self._real_board()
        before_notes = project.notes
        before_urls = list(project.urls)
        before_images = list(project.images)
        before_archived = task.archived
        res = migrate_task_to_project_info(project, task, archive=(choice == "archive"))
        if not res.changed:
            return
        verb = "moved & archived" if res.archived else "copied (task kept)"
        label = (
            f'"{_plain_line(task.title)}" {verb} into {_plain_line(project.name)} info '
            f"({res.added_urls} URLs, {res.added_images} img)"
        )
        try:
            board.save_atomic()
        except (OSError, PermissionError) as exc:
            project.notes = before_notes
            project.urls = before_urls
            project.images = before_images
            task.archived = before_archived
            self._pinfo_refuse(f"Could not save the board: {exc}")
            return
        self._undo_stack.append({
            "project_info": {
                "project_id": project.id,
                "notes": before_notes,
                "urls": before_urls,
                "images": before_images,
                "task_id": task.id,
                "task_archived": before_archived,
                "label": label,
            }
        })
        self.refresh_view()
        if self._pinfo_open:
            self._pinfo_place()
        self.say_outcome(label, undo=True)

    def action_project_info(self) -> None:
        """`D`: Project Info (batch 2026-12-22-batch-01, HLR-6113) — resolves the
        focused project, else the selected card's project, on Kanban or Gantt."""
        if self._board_wide_refusal(PINFO_TITLE):
            return
        if self.view_mode not in ("kanban", "gantt"):
            return self._pinfo_refuse(
                "Opens from Kanban or Gantt: focus a project with F, then D (or use P)."
            )
        project = self.board.project_by_id(self.focused_project_id)
        if project is None:
            task = self.board.task_by_id(self.selected_task_id)
            project = self.board.project_by_id(task.project_id) if task is not None else None
        if project is None:
            return self._pinfo_refuse("Select a task or focus a project with F, then press D.")
        self.open_project_info(project.id, from_list=False)

    def open_project_info(self, project_id: str, from_list: bool = False) -> None:
        """Open, toggle, or switch Variant A right-docked ProjectInfoDrawer (HLR-6120)."""
        project = self._real_board().project_by_id(project_id)
        if project is None:
            return
        if from_list and isinstance(self.screen, ProjectPicker):
            self.pop_screen()
        if self._pinfo_open and self._pinfo_pid == project.id and not from_list:
            self._pinfo_close()
            return
        if self._tray_open:
            self._tray_close()
        self._pinfo_open = True
        self._pinfo_pid = project.id
        self._project_info_pid = project.id
        self._pinfo_place()

    def postmortem_report(self, project_id: str) -> Path | None:
        """`H` on the postmortem: the open board's workspace report for this project, written
        into the board's `reports/` folder through the shared write toast; the `o` offer lasts
        10 s (LLR-5982.5, .7)."""
        board = self._real_board()
        entry = self.registry.get(self.board_id) if self.board_id is not None else None
        if entry is not None:
            lane = (entry.id, entry.name, entry.color, board)
        else:
            label = board.label or ("this board", "pink")
            lane = (None, label[0], label[1], board)
        today = date.today()
        key = f"{lane[0] if lane[0] is not None else '#0'}:{project_id}"
        d = report_html.extract([lane], self.people.people, self.marks.marks, today, project=key)
        folder = Path(board.path).parent / "reports"
        first = self._write_report(
            lambda: report_html.write_reports(d, ("workspace",), folder, today), folder)
        self._report_offer = (first, self._report_clock() + 10) if first is not None else None
        return first

    def _on_project_added(self, data: dict | None) -> None:
        if not data:
            return
        date_links = data.pop("date_links", None)
        country = data.pop("country", None)   # the code, or None for Board (R-E1-14)
        stages = data.pop("stages", [])       # the form always sends it (incG1, E3-G1-3)
        proj = Project(**data, stages=list(normalise_stages(stages)))
        if date_links:
            proj.extra["date_links"] = date_links
        if country is not None:
            proj.extra["country"] = country
        try:
            self.board.add_project(proj)
        except (OSError, PermissionError) as exc:
            # the R-E5-1 rollback (LLR-5707.1): the project leaves memory too, so a
            # later save cannot write what this one could not; no undo entry
            self.board.projects[:] = [p for p in self.board.projects if p is not proj]
            self.refresh_view()
            self.notify(f"Could not save the board: {exc}", title="Project",
                        severity="warning", markup=False)
            return
        self.refresh_view()

    def action_manage_projects(self) -> None:
        if self._board_wide_refusal("Projects"):
            return
        self.push_screen(ProjectPicker(self.board))

    # ---- phases ------------------------------------------------------------
    def action_manage_phases(self) -> None:
        if self._board_wide_refusal("Phases"):
            return
        self.push_screen(PhaseEditor(self.board))
