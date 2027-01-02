"""THE KEY BAR IS A CONTRACT.

    EVERY KEY SHOWN WORKS. EVERY KEY THAT WORKS IS SHOWN.
    A capability whose key is not on screen does not exist.

This module is the ONE seat. `KEYMAP` below is the only place a key is declared,
and both halves are generated from it: the app's `BINDINGS` and the bar the user
reads. They cannot drift because there are not two lists.

What this replaced: Textual's `Footer`, which in 8.2.8 reported its bindings
ready and then mounted ZERO children — all 24 live keys rendered as a blank row.
The capabilities were live and the display was empty, which is the exact defect
this law exists to make impossible.

When the row runs out of width, LABELS go, KEYS NEVER DO — a key without its
word is still discoverable, a key that is absent is not. Universal keys sort
first so they can never be the ones lost.
"""

from __future__ import annotations

from typing import NamedTuple

from rich.text import Text
from textual import events
from textual.binding import Binding
from textual.widgets import Static

from .views import HEX, vis

VIEWS = ("swimlanes", "agenda", "gantt", "kanban", "focus")

# THE COLOUR BUDGET (round 7, `variants_polish.BUDGET` "key"): every key is
# bold bright and its word muted, in both layers. The eight per-group hues the
# more layer wore spent the accent and seven identity/severity hues on chrome
# (batch 2026-10-02-batch-02, HLR-202).
KEY_STYLE = f"b {HEX['bright']}"


class Key(NamedTuple):
    keys: str                       # what Textual binds — may be an alias list
    show: str                       # what the bar prints
    action: str                     # the action, exactly as Textual runs it
    label: str                      # the word, first thing to go when it is tight
    universal: bool = False         # sorts first, dropped last
    priority: bool = False          # Textual priority binding
    views: tuple[str, ...] | None = None    # None = live in every view
    primary: bool = False           # shown in the compact primary layer
    group: str = "misc"             # category used by the more-layer grouping
    bar: bool = True                # shown in the docked key bar (False = palette-only)
    words: tuple[str, ...] = ()     # extra English/key-name search words: matched, never painted
    also: str = ""                  # a place besides the views where the row works (LLR-5972.1)


# THE SEAT. Nothing else in the app may declare a key.
# Primary layer: only the essentials a daily user needs. More layer: everything,
# grouped by category and tinted so the eye can travel.
KEYMAP: tuple[Key, ...] = (
    # -- system / layer -------------------------------------------------------
    Key("?", "?", "legend", "Map", universal=True, primary=True, group="system"),
    Key(";", ";", "layer_toggle", "More", universal=True, primary=True, group="system"),
    Key("q", "q", "quit", "Quit", universal=True, primary=True, group="system"),
    # `B` — the home of boards (batch 2026-10-20-batch-01, HLR-2204); lowercase `b`
    # is Blocked
    Key("B", "B", "boards", "Boards", universal=True, primary=True, group="system"),
    # `ctrl+p` — the one palette (batch 2026-12-18-batch-02, incR0a, HLR-5905): declared here so
    # Textual adds no binding of its own; off the bar, first on the `?` Global line
    Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True,
        group="system", bar=False),

    # -- views ----------------------------------------------------------------
    Key("1", "1", "view('swimlanes')", "Lanes", primary=True, group="views"),
    Key("2", "2", "view('agenda')", "Agenda", primary=True, group="views"),
    Key("3", "3", "view('gantt')", "Gantt", primary=True, group="views"),
    Key("4", "4", "view('kanban')", "Kanban", primary=True, group="views"),
    Key("5", "5", "view('focus')", "Focus", primary=True, group="views"),
    Key("6", "6", "view('chainmap')", "Chains", primary=True, group="views"),
    Key("7", "7", "view('flow')", "Flow", primary=True, group="views"),
    Key("8", "8", "view('standup')", "Standup", primary=True, group="views"),
    Key("9", "9", "view('people')", "People", primary=True, group="views"),
    Key("0", "0", "view('setup')", "Setup", primary=True, group="views"),

    # -- task -----------------------------------------------------------------
    Key("enter", "↵", "details", "Details", primary=True, group="task", words=("enter",)),
    Key("a", "a", "add_task", "Add", primary=True, group="task"),
    # `E` — the entry log's one line (batch 2026-12-17-batch-03 incG2,
    # LLR-5713.1): the `entry` kind of the one strip, live in every view;
    # lowercase `e` stays Edit.
    Key("E", "E", "entry_strip", "Entry", primary=True, group="task"),
    Key("e", "e", "edit", "Edit", primary=True, group="task"),
    Key("delete", "del", "delete", "Del", primary=True, group="task", words=("delete",)),
    # `d` — the one-line when strip for the selected task (incS1, HLR-5651):
    # the due field by default, `start <date word>` for the start field.
    Key("d", "d", "due", "Due", primary=True, group="task",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),
    # `L` — "this task waits on…": the picker, or the link mode in the gantt
    # (batch 2026-10-04-batch-01, LLR-502.1). Only where a task is selected.
    Key("L", "L", "link", "Link", primary=True, group="task",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),
    Key("x", "x", "archive", "Archive", group="task"),
    Key("X", "X", "purge_done", "Purge done", group="task"),
    Key("v", "v", "toggle_archived", "Archived", group="task"),
    Key("u", "u", "undo", "Undo", group="task"),
    Key("t", "t", "pin_toggle", "Pin task", group="task"),
    Key("T", "T", "project_pin_toggle", "Pin proj", group="task"),
    # `O` — the selected task leaves for ANOTHER board (hotfix 2026-11-05, the
    # operator's item 2: moving one task meant delete-and-create). Same
    # machinery as the project move (`P` → `m`): the board picker, the target
    # project's picker, the confirm, the lock, the backups, the log. Where a
    # task can be selected, like `L`.
    Key("O", "O", "task_move_board", "Move board", primary=True, group="task",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),
    # `M` — one date, its due: a milestone (batch 2026-10-04-batch-02, D-604).
    # Shifted like `L`; its lowercase `m` is the chain's mode key below (B2b).
    Key("M", "M", "milestone_toggle", "Milestone", group="task",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus")),

    # -- phase / priority -----------------------------------------------------
    Key("[", "[", "phase_move(-1)", "Phase−", group="phase"),
    Key("]", "]", "phase_move(1)", "Phase+", group="phase"),
    # `<` / `>` — the selected task to the previous / next stage of its project
    # (batch 2026-12-17-batch-03 incG3, R-E1-2, LLR-5729.2): gantt only; on a
    # latam layout Shift+`,`/Shift+`.`, delivered as `less_than_sign` /
    # `greater_than_sign`; the palette `;` is their fallback.
    Key("less_than_sign", "<", "stage_move(-1)", "Stage−", views=("gantt",), group="task"),
    Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), group="task"),
    Key("!", "!", "prio_cycle", "Prio", group="phase"),
    Key("b", "b", "toggle_blocked", "Blocked", group="phase"),

    # -- date -----------------------------------------------------------------
    Key("+,=", "+", "due_bump(1)", "Due+", group="date"),
    Key("-", "-", "due_bump(-1)", "Due-", group="date"),
    # `w` / `W` — the selected task's dates one week later / earlier through
    # the cascade (incS1, HLR-5656); scoped like `L`/`O` to where a task can
    # be selected.
    Key("w", "w", "week_later", "Week later", group="date",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),
    Key("W", "W", "week_earlier", "Week earlier", group="date",
        views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")),
    # `m` — re-apply the last date move under the next mode (B2b, LLR-604.4):
    # the chain's rule is per project, the override is per move. (Was reserved
    # for this batch since the milestone key landed.)
    Key("m", "m", "cascade_mode", "Chain", group="date"),
    # `C` — the critical chain's own switch (hotfix 2026-11-05, the operator's
    # item 1: "no veo los keywords para apagar la cadena principal"). Drawn only
    # where the chain is drawn — the gantt and the chain map — so that is where
    # the key is shown; `?` lists it with the view's band. `c` (lowercase) is
    # the Clocks modal.
    Key("C", "C", "chain_toggle", "Chain", primary=True, group="date",
        views=("gantt", "chainmap")),

    # -- kanban-only ----------------------------------------------------------
    # `s`/`g` reshape kanban columns only, so — like Tab below — they are only
    # claimed there: advertised where they work, guarded no-ops everywhere else.
    Key("s", "s", "kanban_sort", "Sort", views=("kanban",), group="kanban"),
    Key("g", "g", "kanban_group", "Group", views=("kanban",), group="kanban"),
    # `z` collapses THE LAST phase column to one `✓ N` row — same kanban-only
    # scoping as its sort/group siblings, but it needs no selection and fires
    # from anywhere in the view (§6.5 AMD-02).
    Key("z", "z", "collapse_toggle", "Collapse", views=("kanban",), group="kanban"),
    # `K`/`J` move the selected card's project one place up/down in the board's
    # file order (`project_move`); `shift+up`/`shift+down` are the secondary
    # aliases (Windows first: the letters are the guaranteed delivery).
    Key("K,shift+up", "K", "project_move(-1)", "Proj↑", views=("kanban",), group="kanban"),
    Key("J,shift+down", "J", "project_move(1)", "Proj↓", views=("kanban",), group="kanban"),
    # `F` focuses ONE project (kanban and gantt); the escape companion leaves
    # it — and is a guarded no-op with no focus active, so it never eats
    # another screen's escape (§6.5 AMD-03).
    Key("F", "F", "focus_cycle", "Focus", views=("kanban", "gantt"), group="kanban"),
    Key("escape", "esc", "focus_exit", "Focus off", views=("kanban", "gantt", "setup"), group="kanban",
        words=("escape",)),
    Key("/", "/", "search", "Search", views=("kanban", "gantt"), group="kanban"),
    # `#` — the tag picker of every board (I-T3-2, LLR-5627.1): kanban/gantt,
    # on the bar; `%` below opens/closes the milestone classes everywhere.
    Key("number_sign", "#", "tag_lens", "Tags", primary=True,
        views=("kanban", "gantt"), group="kanban"),
    # Tab cycles layouts in kanban, focus, swimlanes, and gantt (stages <->
    # all-projects tasks, batch 12 inc12A LLR-6201.1) — the action itself
    # (toggle_presentation) decides which view state to cycle.
    Key("tab", "⇥", "toggle_presentation", "Layout", priority=True,
        views=("kanban", "focus", "swimlanes", "gantt"), primary=True, group="nav",
        words=("tab",)),

    # -- misc -----------------------------------------------------------------
    # Global commands: always bound, reachable from `?`/palette, but not drawn
    # in the per-view key bar — the bar's real estate belongs to the view.
    Key("o", "o", "open_url", "URL", group="misc", bar=False),
    Key("i", "i", "open_images", "Images", group="misc", bar=False),
    Key("p", "p", "plan", "Plan", group="misc", bar=False),
    # `r` — the postmortem (batch 2026-12-18-batch-02, R3a, LLR-5972.1): palette-only, live in
    # the kanban and the gantt, and on `P`'s list (`also`)
    Key("r", "r", "postmortem", "Postmortem", group="misc", bar=False,
        views=("kanban", "gantt"), also="the P list",
        words=("retro", "metrics")),
    # `D` — project info (batch 2026-12-22-batch-01, inc11B, LLR-6110.1): palette-only,
    # live in kanban and gantt, and on `P`'s list (`also`)
    Key("D", "D", "project_info", "Project info", group="misc", bar=False,
        views=("kanban", "gantt"), also="the P list",
        words=("dossier", "brief", "notes", "links", "info", "wiki")),
    Key("Q", "Q", "add_project", "New project", group="misc", bar=False),
    Key("P", "P", "manage_projects", "Projects", group="misc", bar=False),
    Key("f", "f", "manage_phases", "Phases", group="misc", bar=False),
    Key("c", "c", "clocks", "Clocks", group="misc", bar=False),
    Key("R", "R", "present", "Present", group="misc", bar=False),
    # `A` — the agenda of every board (batch 2026-10-20-batch-03, the round's item 1 C):
    # global, off the bar, like `R`; the home's key row names it too
    Key("A", "A", "agenda_all", "All boards", group="misc", bar=False),
    # `N` — the added-order list of every task of every board (Inc L, LLR-4303.1):
    # global, off the bar, like `A`; it sits right after `A` so the palette
    # reads "… A All boards  N Added list  H Report …"
    Key("N", "N", "added_list", "Added list", group="misc", bar=False),
    # `n` — the capture view (Inc K, LLR-4401.1): global, off the bar, like `N`
    Key("n", "n", "capture", "Capture", group="misc", bar=False),
    # `H` — export an HTML report, the workspace and/or the deck (batch 2026-10-29-batch-01,
    # HLR-3107): global, ON the bar in both layers at its seat between `n` and `@`
    # (`H Report` first fits at ~193 columns; Inc X / HLR-4505)
    Key("H", "H", "report_export", "Report", primary=True, group="misc"),
    # `@` — the people directory's view (batch 2026-10-21-batch-01, the round's item 1):
    # global, off the bar, like `A`; named apart from view 9's team `People` (D4)
    Key("at", "@", "people_directory", "People directory", group="misc", bar=False),
    # `%` — the milestone classes (I-T3-2, LLR-5627.1; amended HLR-2606): global,
    # off the bar, like `@`; the manager's own key line names its keys. `#` is
    # the tag picker in the kanban and gantt above.
    Key("percent_sign", "%", "marks_manager", "Milestone classes", group="misc", bar=False),
    # `I` — insert a process template (batch 2026-10-07-batch-07, HLR-1301):
    # global, palette-only, like `R` (shifted, not scoped to a view).
    Key("I", "I", "templates", "Templates", group="misc", bar=False),
    # `,` — save the selected tile's chain as a template (batch-08, HLR-1401):
    # scoped to the chain map, where the tile is the chain it names. Bound as the
    # key NAME `comma` (a literal `,` is Textual's alias separator).
    Key("comma", ",", "chain_template_save", "Save chain tpl",
        views=("chainmap",), group="task"),
    # `S` reads the week (shifted, like X/P/R — a rarer, bigger gesture); it
    # derives from the board in ANY view, so — like `R` — it is not scoped.
    Key("S", "S", "standup", "Standup", group="misc", bar=False),
    # `y` opens the notice panel (batch 2026-12-18-batch-01, incP0, HLR-5808): main
    # screen only, palette-only and listed in `?` like `S`, never on the key bar.
    Key("y", "y", "tray", "Notices", group="misc", bar=False,
        words=("tray",)),

    # -- navigation -----------------------------------------------------------
    # Declared LAST on purpose, and drawn FIRST in the more layer: `universal`
    # is what moves them, not their position here.
    Key("down,j", "↓", "cursor(1)", "Down", priority=True, primary=True, group="nav"),
    Key("up,k", "↑", "cursor(-1)", "Up", priority=True, primary=True, group="nav"),
    Key("left,h", "←", "hmove(-1)", "Left", priority=True, group="nav"),
    Key("right,l", "→", "hmove(1)", "Right", priority=True, group="nav"),

    # -- setup-only -----------------------------------------------------------
    # tab/enter/a/x reuse their board bindings and dispatch on view_mode.
    Key("space", "␣", "setup_toggle", "Toggle", views=("setup",), group="setup",
        words=("space",)),
    Key("ctrl+s", "^s", "setup_save", "Save", views=("setup",), group="setup",
        words=("ctrl+s",)),
)


def key_line(pairs: list[tuple[str, str]], width: int | None = None) -> Text:
    """A screen's key line (batch 2026-10-20-batch-03, D-6): every key in the key
    bar's style — bold bright, its word muted — three spaces between pairs; a ` / `
    between alternative keys (`n / esc`) is dim. Fitted to `width` the way the bar
    degrades: the words go first, from the right, then the keys."""
    def build(n_keys: int, n_words: int) -> Text:
        out = Text(no_wrap=True)
        for i, (key, word) in enumerate(pairs[:n_keys]):
            if i:
                out.append("   ")
            for j, part in enumerate(key.split(" / ")):
                if j:
                    out.append(" / ", style=HEX["dim"])
                out.append(part, style=KEY_STYLE)
            if word and i < n_words:
                out.append(f" {word}", style=HEX["mut"])
        return out

    n_keys = n_words = len(pairs)
    line = build(n_keys, n_words)
    while width is not None and line.cell_len > width and (n_words or n_keys):
        if n_words:
            n_words -= 1
        else:
            n_keys -= 1
        line = build(n_keys, n_words)
    return line


class PresentKey(NamedTuple):
    binds: tuple[tuple[str, str], ...]   # (Textual key list, action) pairs this row binds
    show: str                            # the keys as the `?` window prints them
    label: str                           # the words
    group: str                           # VIEWS · MOVE · CURATE · OUT
    view: str | None = None              # the one view the row acts in (None = every view)


# THE PRESENTATION'S SEAT (batch 2026-10-20-batch-03, the round's item 3 A): the bindings
# of `app.PresentScreen` and the `?` window of `modals.PresentKeys` are both generated
# from it, so the window lists exactly the keys that act. Apart from `KEYMAP`: `a`, `u`,
# `x`, `1`-`3` mean other things on the main screen.
PRESENT_KEYS: tuple[PresentKey, ...] = (
    PresentKey((("1", "view(0)"), ("2", "view(1)"), ("3", "view(2)")),
               "1 2 3", "gantt · split · all", "VIEWS"),
    PresentKey((("tab", "cycle(1)"), ("shift+tab", "cycle(-1)")),
               "⇥ ⇧⇥", "next / previous view", "VIEWS"),
    PresentKey((("up,k", "move(-1)"), ("down,j", "move(1)")), "↑↓", "move the cursor", "MOVE"),
    PresentKey((("left,h", "side(-1)"), ("right,l", "side(1)")),
               "←→", "move · in all: rail ↔ timeline", "MOVE"),
    PresentKey((("pageup", "scroll(-1)"), ("pagedown", "scroll(1)")),
               "pgdn pgup", "scroll the notes", "MOVE", "split"),
    PresentKey((("space", "hide"),), "␣", "hide the cursor's row", "CURATE"),
    PresentKey((("a", "show_all"),), "a", "show everything hidden", "CURATE"),
    PresentKey((("u", "hidden_picker"),), "u", "list what is hidden", "CURATE"),
    # `e`/`E` — show / hide the entry log in `R` and its `x` deck (batch
    # 2026-12-17-batch-03 incG4, LLR-5734.5; landed at integration, R-E4-2)
    PresentKey((("e", "entries"), ("E", "entries")), "e E", "show / hide the entries", "CURATE"),
    # `K`/`J` beside shift+arrows: letters every terminal passes (the round's item 5 A)
    PresentKey((("shift+up,K", "reorder(-1)"), ("shift+down,J", "reorder(1)")),
               "⇧↑↓ K J", "move a project up / down", "CURATE", "all"),
    PresentKey((("enter", "fold"),), "enter", "fold a project", "CURATE", "all"),
    PresentKey((("x", "export"),), "x", "export this view · HTML deck", "OUT"),
    PresentKey((("o", "open_export"),), "o", "open the last export (10 s)", "OUT"),
    PresentKey((("escape,q", "close"),), "esc q", "leave", "OUT"),
    PresentKey((("question_mark", "keys"),), "?", "these keys", "OUT"),
)


def present_bindings() -> list[Binding]:
    """`PresentScreen.BINDINGS`, generated: one priority binding per (keys, action)."""
    return [Binding(keys, action, "", priority=True)
            for row in PRESENT_KEYS for keys, action in row.binds]


def app_bindings() -> list[Binding]:
    """The app's BINDINGS, generated. Half of the contract."""
    return [Binding(k.keys, k.action, k.label, priority=k.priority) for k in KEYMAP]


def _live_keys(view: str) -> list[Key]:
    """Every key live in `view`, regardless of layer or bar flag."""
    return [k for k in KEYMAP if k.views is None or view in k.views]


def _layer_keys(view: str, layer: str) -> list[Key]:
    """Keys to display in `layer` for `view`, universal ones first."""
    live = _live_keys(view)
    if layer == "primary":
        live = [k for k in live if k.primary]
    return sorted(live, key=lambda k: not k.universal)


def bar_keys(view: str, layer: str = "more") -> list[Key]:
    """The keys drawn in the per-view key bar: view-local + universal, with
    `bar=False` global commands kept for the palette only.

    Sorted stably, so the declaration order is the reading order within each
    group and the bar does not reshuffle itself as the user switches views or
    layers."""
    return [k for k in _layer_keys(view, layer) if k.bar]


def global_keys(view: str) -> list[Key]:
    """The live keys the bar never draws (`bar=False`: R Present, S Standup, …),
    in seat order — the `?` help pins them so they are found without the palette."""
    return [k for k in _live_keys(view) if not k.bar]


def palette_rows(view: str, home: bool = False) -> list[Key]:
    """The `ctrl+p` palette's seat rows (HLR-5901): every seat row but the palette's own
    and, over the boards home, `B Boards`. The rows live in `view` come first — universal
    ones first, then seat order — then the others in seat order. Generated from `KEYMAP`,
    so a key added to the seat is listed, found and refused with no further code."""
    rows = [k for k in KEYMAP if k.action != "command_palette"
            and not (home and k.action == "boards")]

    def live(k: Key) -> bool:
        return k.views is None or view in k.views

    return sorted(rows, key=lambda k: (not live(k), not (k.universal and live(k))))


def _fold(text: str) -> str:
    """The query's and the rows' one fold: accents dropped (`models._fold`), then casefold."""
    from .models import _fold as drop_accents
    return drop_accents(text).casefold()


def clean_query(query: str) -> str:
    """The query cleaned: control characters removed, outer whitespace trimmed, inner runs
    of whitespace one space (LLR-5902.4, LLR-5902.6)."""
    from .models import strip_controls
    return " ".join(strip_controls(query).split())


def palette_tier(key: Key, cleaned: str, folded: str) -> int:
    """How well `key` matches a query the caller cleaned and folded ONCE (LLR-5902.2, .8):
    3 the cleaned query is the key (case kept) or the folded name; 2 the folded name, one
    of its words, an extra word or one of its words starts with the folded query; 1 every
    word of the folded query is held by the key, the name or an extra word (any order);
    0 no match."""
    return title_tier(key.show, key.label, key.words, cleaned, folded)


def title_tier(show: str, label: str, words: tuple[str, ...], cleaned: str, folded: str) -> int:
    """`palette_tier` for any row: a seat row's parts, or a Textual command's title alone."""
    name = _fold(label)
    extra = [_fold(w) for w in words]
    if (show and cleaned == show) or folded == name:
        return 3
    starts = name.split() + extra + [p for w in extra for p in w.split()]
    if name.startswith(folded) or any(w.startswith(folded) for w in starts):
        return 2
    fields = [_fold(show), name, *extra]
    if all(any(part in fld for fld in fields) for part in folded.split()):
        return 1
    return 0


def _view_names() -> list[tuple[str, str, str]]:
    """(view mode, key, name) of the ten views, in the view keys' order 1..9, 0."""
    out = []
    for k in KEYMAP:
        if k.action.startswith("view('"):
            out.append((k.action[6:-2], k.show, k.label))
    return out


def _join_or(items: list[str]) -> str:
    """`A`; `A or B`; `A, B or C`."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]


def works_in(key: Key) -> tuple[str, str]:
    """(the views, their keys) a view-scoped row works in, each joined in the view keys'
    order (LLR-5903.7); ("", "") for a row live everywhere."""
    seen = [v for v in _view_names() if v[0] in (key.views or ())]
    if not seen:
        return "", ""
    names = [n for _m, _k, n in seen] + ([key.also] if key.also else [])
    return _join_or(names), _join_or([k for _m, k, _n in seen])


def help_line(key: Key) -> str:
    """The palette's help line for a view-scoped row; "" for any other (LLR-5901.3)."""
    views, _keys = works_in(key)
    return f"works in {views}" if views else ""


def refuse_view(key: Key) -> str:
    """The notice for a row chosen where it is not live (LLR-5903.2)."""
    views, keys = works_in(key)
    return f"{key.label} works in {views} \u2014 press {keys} first."


def refuse_screen(key: Key) -> str:
    """The notice for a row chosen over another screen (LLR-5903.3)."""
    return f"{key.label} works on the board \u2014 esc leaves this screen first."


SEP = "  "
GROUP_SEP = "  "


def _width(entries: list[tuple[str, str]], dropped: int) -> int:
    body = SEP.join(f"{show} {label}".strip() for show, label in entries)
    return len(body) + (len(f" +{dropped}") if dropped else 0)


def fit_bar(width: int, view: str, layer: str = "more") -> tuple[list[tuple[str, str]], int]:
    """(what the bar shows, how many keys did not fit) at `width` cells.

    Degradation, in order: the WORDS go first, from the right, one at a time.
    Only when every word is gone and the keys THEMSELVES still overflow does a
    key drop — and then it is counted, never silently swallowed."""
    entries = [[k.show, k.label] for k in bar_keys(view, layer)]
    for i in range(len(entries) - 1, -1, -1):
        if _width([tuple(e) for e in entries], 0) <= width:
            break
        entries[i][1] = ""                    # drop this word, keep its key
    dropped = 0
    while entries and _width([tuple(e) for e in entries], dropped) > width:
        entries.pop()
        dropped += 1
    return [tuple(e) for e in entries], dropped


def _note(entries: list[tuple[str, str]], dropped: int, width: int) -> str:
    """The overflow count, only if IT fits too. Below a handful of cells there
    is no honest bar to draw, and a count that overflows is just another lie."""
    if not dropped:
        return ""
    body = len(SEP.join(f"{show} {label}".strip() for show, label in entries))
    note = f" +{dropped}"
    return note if body + len(note) <= width else ""


def key_bar_plain(width: int, view: str, layer: str = "more") -> str:
    """Exactly what a reader sees, as plain text."""
    entries, dropped = fit_bar(width, view, layer)
    body = SEP.join(f"{show} {label}".strip() for show, label in entries)
    return body + _note(entries, dropped, width)


def _mshow(text: str) -> str:
    """Textual-markup escape for the ONE hostile glyph a key show can hold.

    Neither `rich.markup.escape` nor `textual.markup.escape` touches a bare
    `[` (both only neutralize tag-LOOKING sequences), but the Content parser
    reads `[#hex][[/]` as the literal text `[[/]` — three phantom cells the
    fit math never counted, so a bar that "fit" overflowed its row and the
    last key silently clipped (measured 2026-08-15, kanban bar at 118)."""
    return text.replace("[", "\\[")


def render_key_bar(width: int, view: str, layer: str = "more") -> str:
    """The bar as markup: keys bold bright, words in the quiet house."""
    entries, dropped = fit_bar(width, view, layer)
    out = [f"[{KEY_STYLE}]{_mshow(show)}[/]" + (f" [{HEX['mut']}]{_mshow(label)}[/]" if label else "")
           for show, label in entries]
    markup = SEP.join(out)
    note = _note(entries, dropped, width)
    return markup + (f"[{HEX['dim']}]{note}[/]" if note else "")


def bar_hit_map(width: int, view: str, layer: str = "more") -> list[tuple[int, int, Key]]:
    """Pure horizontal display-cell spans `[(x0, x1, Key), ...]` matching `render_key_bar`."""
    keys = bar_keys(view, layer)
    entries, _dropped = fit_bar(width, view, layer)
    spans: list[tuple[int, int, Key]] = []
    pos = 0
    sep_w = vis(SEP)
    for idx, (show, label) in enumerate(entries):
        if idx:
            pos += sep_w
        text = f"{show} {label}".strip()
        w = vis(text)
        spans.append((pos, pos + w, keys[idx]))
        pos += w
    return spans


class KeyBar(Static):
    """The docked key row. It re-reads the contract on every resize and on every
    view change, so what it shows is never a snapshot of an older state."""

    view_mode: str = "swimlanes"
    bar_layer: str = "primary"

    def on_mount(self) -> None:
        self.refresh_bar()

    def on_resize(self, event) -> None:
        self.refresh_bar()

    def set_layer(self, layer: str) -> None:
        self.bar_layer = layer
        self.refresh_bar()

    def refresh_bar(self, view: str | None = None) -> str:
        if view is not None:
            self.view_mode = view
        width = self.content_size.width or self.size.width
        markup = render_key_bar(max(0, width), self.view_mode, self.bar_layer)
        self.update(markup)
        return markup

    async def on_click(self, event: events.Click) -> None:
        """Left-clicking a visible key entry dispatches its KEYMAP action on the main screen."""
        if (event.button != 1
                or len(self.app.screen_stack) != 1
                or self.screen is not self.app.screen):
            return
        if event.y != self.styles.padding.top:
            return
        cx = event.x - self.styles.padding.left
        if cx < 0:
            return
        width = max(0, self.content_size.width or self.size.width)
        for x0, x1, key in bar_hit_map(width, self.view_mode, self.bar_layer):
            if x0 <= cx < x1:
                event.stop()
                await self.app.run_action(key.action)
                return
