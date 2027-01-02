"""Rendering for the four board views — RESPONSIVE to the viewport size.

Each ``render_*`` takes the current ``width`` (total line width in cells) and
``height`` (available rows) and produces box-art that fills that width and, when
the content is shorter than the viewport, fills the height too. Every line of a
given view is padded to exactly ``width`` cells so the widget's content size
tracks the viewport (and box-drawing stays aligned at any size).

All untrusted text (task titles, urls) is escaped with ``rich.markup.escape``
BEFORE it enters the markup string (pitfall A1). Only width-1 glyphs are used so
alignment survives across monospace fonts (M22 ambiguous-glyph trap).
"""

from __future__ import annotations

import copy
import functools
import math
import re
import textwrap
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import NamedTuple

from rich.cells import cell_len, set_cell_size
from rich.console import Console
from rich.markup import escape
from rich.style import Style
from rich.table import Table
from rich.text import Text

from . import entries, history, models, plan
from .boards import name_for
from .dates import (COUNTRY_NAMES, HOLIDAY_CODES, Calendar,
                    last_workday_on_or_before, national_holidays, workdays_between)
from .people import MENTION_RE, mention_ids, mention_line, split_mentions
from .lens import LensBoard, origin
from .models import (Board, CASCADE_DEFAULT_MODE, CASCADE_MODES, PROJECT_COLORS, Project, Task,
                     board_calendar, counter_days, counter_mode, critical_chain, days_in_phase, effective_country, is_open, link_conflicts, link_marks,
                     open_predecessors, parse_iso, present_order, project_calendar, project_end,
                     project_has_info, task_calendar, unblocks_count, _md)
from .team_sync import TeamState, sync_tone
from .entries import open_roadblocks, project_entries
from .wave import DOT_ROWS, Bitmap, load_curve

# --- palette (hexes from the approved mockup; all survive rich quantization) --
HEX = {
    "frame": "#334154",
    "mut": "#8b98a5",
    "dim": "#5b6675",
    "ink": "#e6edf3",
    "hd": "#c9d4e0",
    "accent": "#2dd4bf",
    "violet": "#a78bfa",
    "sky": "#38bdf8",
    "amber": "#fbbf24",
    "rose": "#fb7185",
    "green": "#4ade80",
    "orange": "#fb923c",
    "lime": "#a3e635",
    "cyan": "#22d3ee",
    "blue": "#60a5fa",
    "indigo": "#818cf8",
    "fuchsia": "#e879f9",
    "pink": "#f472b6",
    "over": "#f43f5e",
    "ash": "#6b4a3f",     # the CONSUMED field: days already spent (Prism's 4th house)
    "reached": "#7a828c",  # a reached milestone, the presentation's quiet marks: 4.9:1 on #0d1117
                           # (operator verdict UXV-5: the ash was ~2.4:1, near illegible)
    "bright": "#e6edf7",
    "soon": "#fbbf24",
    "later": "#64748b",
    "done": "#3f9c6d",
    "weekend": "#1a1d22",  # a background only: weekends on the gantt field (HLR-209)
}
# The ink-on-colour chips (views.HEX): no `bold` here so callers add `b`/`bold`
# (LLR-5631.1, LLR-5634.1, LLR-5638.4). Every PROJECT_COLORS hue gets a chip key
# and an unknown/hostile colour maps to `chip-violet`, never a raw HEX lookup.
for _colour in PROJECT_COLORS:
    HEX[f"chip-{_colour}"] = f"#0d1117 on {HEX[_colour]}"
HEX["chip-violet"] = f"#0d1117 on {HEX['violet']}"
HEX["lens-chip"] = f"#0d1117 on {HEX['accent']}"

MIN_WIDTH = 24   # below this we render at MIN_WIDTH and let the terminal clip


def c(text: str, key: str, bold: bool = False) -> str:
    """Wrap already-escaped, width-correct text in a palette color."""
    b = "b " if bold else ""
    return f"[{b}{HEX[key]}]{text}[/]"


# ---------------------------------------------------------------------------
# plain-text fitting (width math happens BEFORE escaping / coloring)
# ---------------------------------------------------------------------------
def vis(s: str) -> int:
    """How wide `s` is ON SCREEN, in cells — the only ruler this file may use.

    `len()` counts codepoints and the terminal draws cells, and the two disagree
    constantly: an emoji and a CJK glyph are 2 cells, a combining mark is 0. A
    row measured with `len` leans as soon as a human types one of those into a
    task, and a column layout that leans is the one failure it cannot absorb.
    Pass PLAIN text — strip the markup first (`_strip`) or the tags get counted."""
    return cell_len(s)


def _board_name(name: str) -> str:
    """A board name flattened to one line: runs of space/tab/newline/CR become
    one space and the ends strip (LLR-5638.1, LLR-5638.3)."""
    return re.sub(r"[ \t\r\n]+", " ", str(name)).strip()


def fit(s: str, width: int, align: str = "left") -> str:
    if width <= 0:
        return ""
    if vis(s) > width:
        # `set_cell_size` cuts on a GLYPH boundary (padding a cell when a wide
        # one straddles the cut), so the result is exactly width-1 cells and can
        # never come back holding half a character. '…' is the remaining cell.
        return set_cell_size(s, width - 1) + "…"
    pad = width - vis(s)
    if align == "right":
        return " " * pad + s
    if align == "center":
        left = pad // 2
        return " " * left + s + " " * (pad - left)
    return s + " " * pad


def distribute(total: int, n: int) -> list[int]:
    """Split `total` cells across `n` columns as evenly as possible."""
    if total < 0:
        total = 0
    base, rem = divmod(total, n)
    return [base + (1 if i < rem else 0) for i in range(n)]


# ---------------------------------------------------------------------------
# the shared day axis and the field
#
# ONE DOT COLUMN = ONE DAY, and every row of a view shares the same axis, so
# `today` sits in the same screen column on every line. The field is drawn with
# the dot engine (`.wave`) and packed to braille; whatever the engine leaves
# unlit is DRAWN as its own lattice — ash behind today, dim ahead — never left
# as void. Pure helpers: no view calls them yet.
# ---------------------------------------------------------------------------
RULE = "╎"        # the today boundary at rest
# THE AMBIENT: the rule breathes, and it does so in the GLYPH, never in colour.
# Four phases on the app's one shared 1 s clock = a 4 s cycle, which clears the
# ≥2 s floor for an always-open surface (the 400-2000 ms band reads as a fault).
RULE_PHASES = ("╎", "╽", "╎", "╿")
LATTICE = "·"
OFF_LEFT, OFF_RIGHT = "◂", "▸"


class FieldGeo(NamedTuple):
    """The geometry every row of the view shares. Ported from the proposal's
    `Geo` (`_tui_prism_proposal/prototype.py:162`)."""
    width: int
    height: int
    large: bool
    label_w: int
    figs_w: int
    field_x: int
    field_w: int
    dot_w: int
    today_dc: int
    today_cell: int
    profile_rows: int


def field_geometry(width: int, height: int) -> FieldGeo:
    large = width >= 88 and height >= 26
    label_w = 15 if large else 12
    figs_w = 13 if large else 11
    field_w = max(8, width - label_w - figs_w - 1)
    dot_w = field_w * 2
    # today lands on an EVEN dot column so no cell straddles the boundary
    today_dc = (int(dot_w * 0.30) // 2) * 2
    return FieldGeo(width=width, height=height, large=large, label_w=label_w,
                    figs_w=figs_w, field_x=label_w, field_w=field_w, dot_w=dot_w,
                    today_dc=today_dc, today_cell=label_w + today_dc // 2,
                    profile_rows=4 if large else 2)


def day_col(d: date, today: date, geo: FieldGeo) -> int | tuple[str, int]:
    """The dot column of a date — or ``("L"|"R", clamped)`` when it falls
    outside the window. CLIP AND FLAG: a date beyond the window is never
    silently pinned to the edge, because a mark at the edge and a mark past it
    would then be the same picture."""
    x = geo.today_dc + (d - today).days
    if x < 0:
        return ("L", 0)
    if x >= geo.dot_w:
        return ("R", geo.dot_w - 1)
    return x


def off_window_glyph(col: int | tuple[str, int]) -> str:
    """The mark a flagged column earns, or "" for one that fits. This is the
    half `Geo.day_dc` never had: it returned the flag and every caller in the
    proposal dropped it (`prototype.py:218`), so nothing was ever drawn."""
    if isinstance(col, tuple):
        return OFF_LEFT if col[0] == "L" else OFF_RIGHT
    return ""


def field_rows(bm: Bitmap, geo: FieldGeo, hue: str, *,
               off_left: bool = False, off_right: bool = False,
               phase: int = 0) -> list[str]:
    """Pack a dot bitmap to cells and colour them: the figure in `hue` (ash once
    it is behind today), the unlit ground as the lattice, and the today rule in
    the attention hue. Every row is EXACTLY `geo.field_w` cells.

    `off_left`/`off_right` replace the edge cell with `◂`/`▸` — something is out
    there that this window cannot show. The mark is neutral: it judges nothing
    and names nothing, it reports the window."""
    rows = []
    for chars in bm.to_braille():
        cells = list(chars[:geo.field_w])
        cells += [" "] * (geo.field_w - len(cells))
        out = []
        for i, ch in enumerate(cells):
            past = (2 * i + 1) < geo.today_dc
            if ch == " ":
                if i == geo.today_dc // 2:
                    out.append(c(RULE_PHASES[phase % len(RULE_PHASES)], "accent"))
                else:
                    out.append(c(LATTICE, "ash" if past else "dim"))
            else:
                out.append(c(ch, "ash" if past else hue))
        if off_left:
            out[0] = c(OFF_LEFT, "mut")
        if off_right:
            out[-1] = c(OFF_RIGHT, "mut")
        rows.append("".join(out))
    return rows


# ---------------------------------------------------------------------------
# glyphs
# ---------------------------------------------------------------------------
# ARCHIVED IS A STATE, AND IT NEEDED A SEAT. Archived work is SPENT, so it takes
# the spent house — `ash`, the same tone the field uses for days already gone and
# the gantt for work at rest. It may not take a hue (a hue NAMES a project) and it
# may not take `over`/`soon` (those JUDGE, and nothing is expected of archived
# work, so nothing about it can be late).
#
# The glyph is `▣`: a box with its contents put away, which is what archiving is.
# It is not `✓` — that is DONE, a different fact, and a task can be archived
# without ever having been finished. Geometric Shapes is the block the app already
# draws a width-1 indicator from (`▤`, images), so it costs one cell like the rest.
ARCHIVED_MARK = "▣"


def status_glyph(board: Board, task: Task) -> tuple[str, str]:
    if task.archived:
        # ahead of `done` and `blocked` on purpose: archived is TERMINAL. A task
        # that is both archived and overdue is not overdue — it is put away.
        return (ARCHIVED_MARK, "ash")
    if board.is_done(task):
        return ("✓", "done")
    if task.blocked:
        return ("▲", "over")
    if board.phase_index(task) == 0:
        return ("○", "dim")
    return ("◐", "hd")


def project_color(board: Board, task: Task) -> str:
    p = board.project_by_id(task.project_id)
    return p.color if p else "dim"  # standalone tasks are grey


def first_valid_url(task: Task) -> str | None:
    """The first URL that passes ``valid_url`` (the OSC-8 link target), else None."""
    for u in task.urls:
        v = valid_url(u)
        if v:
            return v
    return None


def has_url(task: Task) -> bool:
    return first_valid_url(task) is not None


def valid_url(url: str | None) -> str | None:
    if not url:
        return None
    u = url.strip()
    if not (u.startswith("http://") or u.startswith("https://")):
        return None
    if any(ch in u for ch in " []\n\t"):
        return None
    return u


def title_markup(task: Task, width: int, selected: bool, arrow: bool = True) -> str:
    """A fixed-`width` task-title cell: escaped, optional OSC-8 link, ↗ glyph.

    `arrow=False` omits the inline ↗ (used where ↗ is drawn as a separate,
    space-reserved right indicator so it can never collide with the title)."""
    suffix = " ↗" if (first_valid_url(task) and arrow) else ""
    return _title_piece(task, fit(task.title + suffix, width), selected)


def _literal(text: str) -> str:
    """Markup that prints `text` exactly — a cut piece of a title or a name.

    `escape` escapes only TAG-shaped brackets and assumes a tag follows, so a
    cut piece prints wrong in two ways (P3, TC-302's hostile titles): rich
    drops the backslash before ANY bracket (backslash-bracket-ellipsis prints
    bracket-ellipsis), and a trailing backslash prints twice when spaces
    follow. Rich's rule, measured on 15.0: before a tag-shaped `[` a run of k
    backslashes prints k // 2, before any other `[` it prints k - 1. So each
    `[` gets the run that prints the k it had, and a trailing run is doubled
    and closed by a tag."""
    out, i = [], 0
    for m in re.finditer(r"(\\*)\[", text):
        k = len(m.group(1))
        tag = re.match(r"\[[a-z#/@][^[]*?]", text[m.end() - 1:]) is not None
        out.append(text[i:m.start()] + "\\" * (2 * k + 1 if tag else k + 1) + "[")
        i = m.end()
    out.append(text[i:])
    body = "".join(out)
    tail = len(text) - len(text.rstrip("\\"))
    if tail:
        body = f"[none]{body}{chr(92) * tail}[/none]"
    return body


def _title_piece(task: Task, text: str, selected: bool) -> str:
    """A piece of `task`'s title already cut to its cells: escaped AFTER the cut
    (escaping first and cutting after can split an escape and open a tag), linked
    to the task's first valid URL, reverse when selected."""
    url = first_valid_url(task)          # OSC-8 target = the FIRST valid URL (F6)
    body = _literal(text)
    if url:
        body = f"[link={url}]{body}[/link]"
    if selected:
        body = f"[reverse]{body}[/reverse]"
    return body


def _fit_indicators(tokens: list[tuple[str, str]], budget: int) -> tuple[str, int]:
    """Right-aligned indicator glyphs, each rendered as ' <glyph>'.

    Keeps as many as fit within `budget`, dropping from the LEFT (so the
    rightmost/most-important marker survives when space is tight). Returns
    (markup, used_width). `tokens` is [(glyph, color_key), ...]; a token's
    cost is 1 + its own cell width, so a multi-cell token (the aging `·Nd`,
    LLR-006.1) sheds under width pressure exactly like its 1-cell siblings."""
    kept: list[tuple[str, str]] = []
    cost = 0
    for glyph, col in reversed(tokens):
        w = 1 + cell_len(glyph)
        if cost + w <= budget:
            kept.insert(0, (glyph, col))
            cost += w
        else:
            break
    markup = "".join(c(" " + _literal(g), col) for g, col in kept)   # a tag is user text
    return markup, cost


# The kanban priority badge (owner verdict 2026-09-30, "el uso de insignias,
# reusando !!, == y ++ para 3 colores"): the notes highlight vocabulary, worn in
# reverse video by every OPEN kanban card. Same tokens and tones as
# `_highlight_markup`, so the board speaks one colour language.
PRIORITY_BADGE = {"high": ("!!", "over"), "normal": ("==", "soon"),
                  "low": ("++", "green")}


def _link_tokens(task: Task, board: Board,
                 marks: dict[str, tuple[int, int]] | None) -> list[tuple[str, str]]:
    """`▸M` then `◂N` (each only when ≥ 1) in the muted tone the `⛓` wore
    (D-506). Only a BOARD task carries them: a teammate's task — the same id
    or not — is not in the board, so it paints none (A-11, S-8)."""
    if board.task_by_id(task.id) is not task:
        return []
    waits, unblocks = (marks if marks is not None else link_marks(board)).get(task.id, (0, 0))
    out = []
    if unblocks:
        out.append((f"▸{unblocks}", "mut"))
    if waits:
        out.append((f"◂{waits}", "mut"))
    return out


# The lanes' title floor (operator D-529): 5 characters and `…`. The kanban
# readability measure counts a title only once its first word shows
# (`kg_board._visible_chars`), and the kg board's median first word is 5.
CARD_TITLE_FLOOR = 6


def _counter_unit(board: Board | None) -> str:
    """`wd` in either working-day mode, `d` in calendar mode (R-E1-10). The
    calendar mode stays byte-identical to today. A lane that carries no board
    (an R-E4-2 old caller) reads `d`, like `counter_mode` reads no settings."""
    return "d" if counter_mode(board) == "calendar" else "wd"


def _age_count(task: Task, today: date, board: Board) -> int | None:
    """The task's phase age in the board's counter unit, clamped to >= 0, or
    None when the board never recorded the stamp — unknown is no token, never a
    lying zero (E3-C2-5, R-E1-11)."""
    stamp = parse_iso(task.phase_changed)
    if stamp is None:
        return None
    return max(0, counter_days(stamp, today, board, task))


# The Setup counters row's on-screen labels (LLR-5412.1): the staged unit maps
# to exactly one of these three, the default `calendar days` when unknown.
COUNTER_LABELS = {
    "calendar": "calendar days",
    "workdays": "working days (Mon–Fri)",
    "workdays_holidays": "working days, holidays off",
}


def card_cell(task: Task, board: Board, wc: int, selected: bool, *,
              prefix: str = "", prefix_color: str = "mut",
              allow_priority: bool = True, today: date | None = None,
              marks: dict[str, tuple[int, int]] | None = None,
              readonly: bool = False, badge: bool = False,
              title_floor: int = 0, mark: str | None = None) -> str:
    """A width-exact card: `prefix` + [badge] + truncated title + right
    indicators (↗ ! ▤ ·Nd ▸N ◂N +Nd ▣).

    `badge=True` (the kanban) puts the PRIORITY_BADGE of an open card between
    the prefix and the title and drops the `!` token, which the badge replaces;
    a done or archived card wears neither. The badge costs 3 cells and is shed
    when the cell cannot hold it.

    Title is truncated with … so it can NEVER share a cell with the trailing
    indicators, at any width down to 0. Always returns exactly `wc` cells.
    The `·Nd` aging token (HLR-006, LLR-006.1) is how long the task has sat
    in its current phase — `days_in_phase` off `phase_changed` — shown only
    while the task is NOT done and the stamp is KNOWN (None is unknown, never
    zero: an unstamped card renders no token rather than a lying `·0d`, and
    done work rests — its age is not work-in-progress information).

    `marks` is `link_marks(board)` — ``{task_id: (◂, ▸)}`` — computed once per
    render, so a pass pays for the links once, not per card (O(tasks²) trap).
    When it is omitted the helper derives it (unit tests).

    `title_floor` (the lanes pass CARD_TITLE_FLOOR): the title keeps that many
    cells (or its whole length) before any indicator is kept — the age is shed
    first, then `▸M`, then the rest from the left, and `◂N` last (D-533). 0
    (every other caller) keeps the shipped law: an indicator is kept the moment
    its cells fit."""
    if wc <= 0:
        return ""
    if mark and wc > 1:
        return mark + card_cell(
            task, board, wc - 1, selected, prefix=prefix, prefix_color=prefix_color,
            allow_priority=allow_priority, today=today, marks=marks,
            readonly=readonly, badge=badge, title_floor=title_floor)
    if wc < len(prefix):
        return c(fit(prefix, wc), prefix_color)
    tokens: list[tuple[str, str]] = []
    if has_url(task):
        tokens.append(("↗", "mut"))       # a link affordance, not focus (round-7 budget)
    if readonly:
        # Foreign team cards are merged read-only; the mark sits in the quiet
        # mut house so it never competes with urgency or project colour.
        tokens.append(("◦", "mut"))
    # THE GLYPH HOUSE. High priority used to be a ◉ in `amber` — the exact hex
    # (#fbbf24) the app uses for "due today". Two meanings, one colour, so the
    # mark could not be read; priority moved to the SHAPE `!` in the neutral ink
    # tone, which claims neither the identity nor the judging house. That is
    # still the mark wherever `badge` is off (the Focus rail, People).
    #
    # 2026-09-30, the owner's choice after the kanban priority round: on kanban
    # cards priority is the reverse-video PRIORITY_BADGE, REUSING the notes
    # highlight colours on purpose — one vocabulary for "this matters" across
    # notes and cards. Known conflicts, ALL accepted by the owner on 2026-09-30:
    # `==` wears `soon`, the due-today amber family; `!!` wears `over`, the hue
    # of the overdue `-Nd` chip (and of the blocked `▲` beside it); `++` wears
    # `green`, which is also an offered PROJECT hue, so on a green project the
    # stripe and the low badge share a colour. The tokens differ, so no meaning
    # rests on colour alone.
    badge_markup, badge_w = "", 0
    if (badge and not board.is_done(task) and not task.archived
            and wc - len(prefix) >= 3):
        token, tone = PRIORITY_BADGE.get(task.priority, PRIORITY_BADGE["normal"])
        badge_markup, badge_w = f"[b reverse {HEX[tone]}]{token}[/] ", 3
    if (allow_priority and not badge and task.priority == "high"
            and not board.is_done(task)):
        tokens.append(("!", "ink"))
    if task.images:
        # `mut`, not `sky`: an attachment is an ATTRIBUTE of one task, and `sky`
        # is an offered PROJECT hue. An identity tone worn by a task attribute
        # says "this task belongs to the sky project" to anyone reading the
        # board by colour. Its siblings already sit in neutral houses (↗ accent,
        # ! ink); this is the quietest of the three and takes the quietest tone.
        tokens.append(("▤", "mut"))     # width-1 image indicator, distinct from ↗/!
    age_token = None
    if not board.is_done(task):
        age = _age_count(task, today or date.today(), board)
        if age is not None:
            # Age is a FACT about sitting still, not a judgement on it — the
            # quiet dim house (the same house date distances wear), never a
            # severity hue and never a project colour.
            age_token = (f"·{age}{_counter_unit(board)}", "dim")
            tokens.append(age_token)
    # the links (batch 2026-10-04-batch-01, HLR-501): ▸N = N open tasks wait on
    # this one, ◂N = it waits on N open tasks. Before the due token, so under
    # width pressure ▸ goes first, then ◂, and the deadline is kept longest.
    link_tokens = _link_tokens(task, board, marks)
    tokens.extend(link_tokens)
    if not task.archived:
        # The deadline countdown (operator, 2026-08-24): days until the due
        # date rides EVERY dated card, the last phase included — a done card
        # keeps the FACT in the quiet dim house, never a judging hue
        # (reldue_token's include_done seat). Listed after the link marks, so
        # they are shed before it. Put-away work shows nothing: an archived
        # task has no live deadline.
        dtok, dcol = reldue_token(task, today or date.today(), board,
                                  include_done=True)
        if dtok:
            tokens.append((dtok, dcol))
    if task.archived:
        # LAST in the list so it is the last thing shed under width pressure —
        # it is the only token here that says the row is not live work.
        tokens.append((ARCHIVED_MARK, "ash"))
    room = wc - len(prefix) - badge_w
    budget = room - max(0, min(title_floor, room, cell_len(task.title)))
    if title_floor:
        # operator D-533 "Dejar ◂ solo, quitar la edad antes" (A-12): under the
        # floor the age goes first, then `▸`, then the other meta from the left;
        # `◂` (waits on N open) is the last to go
        waits = [tk for tk in link_tokens if tk[0].startswith("◂")]
        order = ([age_token] if age_token in tokens else []) + \
            [tk for tk in link_tokens if tk not in waits] + \
            [tk for tk in tokens if tk != age_token and tk not in link_tokens] + waits
        for tk in order:
            if sum(1 + cell_len(g) for g, _ in tokens) <= budget:
                break
            tokens.remove(tk)
    ind_markup, used = _fit_indicators(tokens, budget)
    title_w = max(0, wc - len(prefix) - badge_w - used)
    pre = c(prefix, prefix_color) if prefix else ""
    return (pre + badge_markup + title_markup(task, title_w, selected, arrow=False)
            + ind_markup)


# ---------------------------------------------------------------------------
# urgency
# ---------------------------------------------------------------------------
def urgency(task: Task, today: date, board: Board) -> str:
    if board.is_done(task):
        return "done"
    d = parse_iso(task.due_date)
    if d is None:
        return "none"
    delta = (d - today).days
    if delta < 0:
        return "overdue"
    if delta == 0:
        return "today"
    if delta <= 7:
        return "week"
    return "later"


# The columns view renders each task's urgency as ONE block-ramp cell (the "heat"
# glyph). Kept as a module-level dict so the mapping (glyph + palette key) is
# testable on its own. ``urgency`` already returns "done" for last-phase tasks,
# so a done card wins the ✓ without any extra check here.
HEAT = {
    "overdue": ("█", "over"),
    "today":   ("▓", "soon"),
    "week":    ("▒", "accent"),
    "later":   ("░", "dim"),
    "none":    ("·", "dim"),
    "done":    ("✓", "done"),
}


def reldue_token(task: Task, today: date, board: Board, *,
                 include_done: bool = False) -> tuple[str, str]:
    """A short relative-due token + color-key: '-2d' / 'today' / '+5d', or ''
    when the task has no due date (or is done). Colored by the same urgency.

    `include_done` (kanban cards, operator 2026-08-24): a DONE task keeps the
    FACT of its deadline but not the JUDGEMENT — the same text in the quiet
    dim house, never over/soon/mut, because nothing is expected of
    finished work. The default keeps the old law: done returns ''."""
    u = urgency(task, today, board)
    d = parse_iso(task.due_date)
    if d is None or u == "none" or (u == "done" and not include_done):
        return "", "dim"
    n = counter_days(today, d, board, task)
    unit = _counter_unit(board)
    resting = u == "done"
    if n < 0:
        return f"{n}{unit}", ("dim" if resting else "over")
    if n == 0:
        return "today", ("dim" if resting else "soon")
    if n <= 7:
        return f"+{n}{unit}", ("dim" if resting else "soon")  # soon: amber, not focus
    return f"+{n}{unit}", "dim"


def sort_by_due(tasks: list[Task]) -> list[Task]:
    """A COPY of `tasks` ordered by due date (soonest first); undated tasks sink
    to the bottom. Stable within a group; never mutates the input list."""
    return sorted(tasks, key=lambda t: (parse_iso(t.due_date) is None,
                                        parse_iso(t.due_date) or date.max))


def focus_tasks(board: Board, show_archived: bool) -> list[Task]:
    """The Focus Board's content: individually pinned tasks plus every task of
    a pinned project. Each task appears once, archived filtered by the viewer."""
    tasks = board.visible_tasks(show_archived)
    pinned_project_ids = {p.id for p in board.visible_projects(show_archived)
                          if p.pinned}
    return [t for t in tasks if t.pinned or t.project_id in pinned_project_ids]


def _focus_sort_key(board: Board, show_archived: bool, t: Task, today: date):
    """Order pinned tasks by project (board order) then due date; Inbox last."""
    projects = board.visible_projects(show_archived)
    p_index = next((i for i, p in enumerate(projects) if p.id == t.project_id),
                   len(projects))
    d = parse_iso(t.due_date)
    return (p_index, d is None, d or date.max)


def stale_order(board: Board, tasks: list[Task], today: date,
                show_archived: bool = False) -> list[Task]:
    """Project groups ordered by their stalest task; tasks stale-first inside
    the group; Inbox last. Unknown `phase_changed` stamps sink — never read
    as zero."""
    def age(t: Task) -> int:
        a = days_in_phase(t, today)
        return a if a is not None else -1

    order: list[str | None] = [p.id for p in board.visible_projects(show_archived)]
    order.append(None)
    groups: dict[str | None, list[Task]] = {key: [] for key in order}
    for t in tasks:
        key = t.project_id if board.project_by_id(t.project_id) else None
        groups.setdefault(key, []).append(t)
    keyed = [(max((age(t) for t in groups[k]), default=-1), k)
             for k in order if groups.get(k)]
    keyed.sort(key=lambda x: (-x[0], x[1] is None))
    out: list[Task] = []
    for _, k in keyed:
        out.extend(sorted(groups[k], key=age, reverse=True))
    return out


_URG_COLOR = {"overdue": "over", "today": "soon", "week": "later",
              "later": "later", "none": "dim", "done": "done"}


def date_chip(task: Task, today: date, board: Board) -> tuple[str, str]:
    u = urgency(task, today, board)
    if u == "done":
        return "done", "done"
    d = parse_iso(task.due_date)
    if d is None:
        return "—", "dim"
    label = d.strftime("%b %d").replace(" 0", " ")
    n = counter_days(today, d, board, task)
    unit = _counter_unit(board)
    if n < 0:
        return f"{label} {n}{unit}", "over"
    if n == 0:
        return f"{label} today", "soon"
    return f"{label} +{n}{unit}", _URG_COLOR[u]


# ---------------------------------------------------------------------------
# frame helpers (all take the OUTER width `w`)
# ---------------------------------------------------------------------------

# The bound of both row-measurement memos (R-A1-2): `_strip`'s plain-text cache
# and `_pad`'s width cache each hold at most this many entries, LRU-evicted.
_STRIP_CACHE_MAX = 1024


@functools.lru_cache(maxsize=_STRIP_CACHE_MAX)
def _strip(markup: str) -> str:
    r"""The visible text of a markup row — rich's own parse, never a regex.

    A regex cannot tell a style tag from a bracket the user printed: `_literal`
    (the hostile-text exact-print escape) emits runs rich prints as literal
    `[bold]`, and the old `\[/?[^\]]*\]` deletion ate those as if they were
    tags — undercounting the row, so `_pad` over-padded and the frame grew
    past its width while `_present_finish`'s assert agreed with the wrong
    number (found by TC-1003, batch 2026-10-07-batch-04). `emoji=False` is
    load-bearing like at `to_text`: with it on, rich rewrites a `:bug:`
    shortcode to a 2-cell glyph inside the measure while the painters priced
    it as 5 literal cells (the test_cells width law)."""
    try:
        return Text.from_markup(markup, emoji=False).plain
    except Exception:
        return markup


def header(title: str, right: str, w: int, tone: str = "bright",
           chip: tuple[str, str] | None = None) -> str:
    """THE HEAD ROW. No box: this design commits with RULES, not boxes — the
    prototype's closure law, which the frame was the last thing failing.

    The row carries facts (what the view is, what it counts) across its whole
    width; `head_rule` under it is the only box-drawing left, and it is one row
    rather than a border on all four sides.

    `chip` (a `Board.label`) opens the row with the open board's name when the
    app knows more than one board (batch 2026-10-20-batch-01)."""
    title = board_chip(chip) + title
    tvis, rvis = vis(_strip(title)), vis(_strip(right))
    if tvis + rvis + 3 > w:               # too tight -> the right content goes
        right, rvis = "", 0
    if tvis + 2 > w:                      # still tight -> truncate the title
        # in the title's own tone: every title is bold `bright` (the colour
        # budget, batches 2026-10-02-batch-01 and -02)
        return c(escape(fit(_strip(title), w)), tone, bold=True)
    gap = max(1, w - tvis - rvis - 1)
    return title + " " * gap + right + " "


def board_chip(label: tuple[str, str] | None) -> str:
    """The open board's chip (batch 2026-10-20-batch-01, HLR-2203): its name, cut
    to 24 cells and escaped, in bold board-background ink on the board's colour,
    a space each side — then one more. Empty without a label (one board)."""
    if not label:
        return ""
    if len(label) == 2 and label[1] == "lens":
        word, _, rest = label[0].partition(" · ")
        return (f"[b {HEX['lens-chip']}] {escape(word)} [/]"
                f"[{HEX['mut']}] {escape(rest)} [/] ")
    name, colour = label
    return (f"[b #0d1117 on {board_hex(colour)}] "
            f"{escape(fit(_board_name(name), 24).rstrip())} [/] ")


def board_chip_text(label: tuple[str, str] | None) -> Text:
    """`board_chip` as a `Text` — no markup parser reads a board's name (batch
    2026-10-20-batch-03): ` <name cut to 24> ` bold in board-background ink on the
    board's colour, then a space; empty without a label."""
    if not label:
        return Text()
    if len(label) == 2 and label[1] == "lens":
        word, _, rest = label[0].partition(" · ")
        # each part its own span: a `Text(..., style=)` base style would paint the
        # appended rest on the accent too (batch-end R-BE-1)
        return Text.assemble((f" {word} ", f"bold {HEX['lens-chip']}"),
                             (f" {rest} ", HEX["mut"]))
    name, colour = label
    out = Text(f" {fit(_board_name(name), 24).rstrip()} ",
               style=f"bold #0d1117 on {board_hex(colour)}")
    out.append(" ")
    return out


def board_hex(colour) -> str:
    """A board's colour as a hex: a project colour's, else violet's — one rule for
    the chip, the home's card and its strip (code review F5)."""
    return HEX[colour] if colour in PROJECT_COLORS else HEX["violet"]


def _head(board, title: str, right: str, w: int, tone: str = "bright") -> str:
    """A main-screen view's head row: `header` with the board's chip."""
    return header(title, right, w, tone, chip=getattr(board, "label", None))


def head_rule(w: int) -> str:
    return c("─" * max(0, w), "frame")


def line(inner: str, w: int | None = None) -> str:
    """A body row IS its content now — there are no side borders to add."""
    return inner


def blank_line(w: int) -> str:
    return " " * w


def rule_row(junctions: dict[int, str], w: int) -> str:
    """The rule under a set of columns, in the SAME coordinates as the columns.

    This replaces a framed builder that reserved column 0 for a `├` and column
    w-1 for a `┤`, and therefore wrote every junction one cell to the RIGHT of
    the `│` it was supposed to sit under. That was invisible while the design had
    side borders and became a visible lean the moment it went frameless: measured
    at 120 cells, the kanban headers separated at 30·60·90 and the rule crossed
    at 31·61·91, with two stray corner glyphs the other rows do not have.

    A rule is a body row like any other here — it spends the full width and it
    owns no edges. `_matrix_junctions` (and the kanban's own separators) return content
    coordinates, so they are used as-is."""
    chars = ["─"] * w
    for pos, ch in junctions.items():
        if 0 <= pos < w:
            chars[pos] = ch
    return c("".join(chars), "frame")


def bottom(junctions: dict[int, str] | None, w: int) -> str:
    """Kept as a seam for callers, but a frameless view closes with nothing."""
    return ""


def fill_height(lines: list[str], height: int, w: int,
                pinned: int = 0) -> list[str]:
    """Pad blank rows so the view fills the viewport when content is short.

    `pinned` is how many TRAILING rows are an axis that belongs at the bottom of
    the screen; the pad goes above those and everything else stays at the top.

    It used to be assumed rather than passed — the pad always went above the last
    row, "which is the axis every view closes with". Two views close with no axis
    at all, so their last TASK was pinned to the bottom of the viewport with a
    field of blank rows above it: on a real board, 84 swept kanban sizes and 44
    agenda sizes stranded a row that way. The lanes and the gantt do close with an
    axis, which is why they always looked right and the assumption survived. An
    axis is now something a view SAYS it has."""
    lines = [x for x in lines if x != ""]          # a frameless close adds none
    if not height or len(lines) >= height:
        return lines                               # taller than the viewport: it scrolls
    pad = height - len(lines)
    keep = pinned if 0 < pinned <= len(lines) else 0
    if not keep:
        return lines + [blank_line(w)] * pad
    return lines[:-keep] + [blank_line(w)] * pad + lines[-keep:]


def _clamp_width(width: int) -> int:
    return max(MIN_WIDTH, int(width) if width else MIN_WIDTH)


# ---------------------------------------------------------------------------
# span economy: say the same colors with fewer runs
# ---------------------------------------------------------------------------
# `c()` wraps EVERY cell it colors, so a 60-cell band of one tone leaves 60
# `[#hex]…[/]` pairs where one would do. That redundancy is not cosmetic: each
# run becomes its own rich Span, then its own Segment, and Textual stamps a
# per-run `{"offset": (x, y)}` into each Segment's style meta
# (textual/content.py). rich's `Style.__hash__` includes `_meta`, so two
# segments that look identical NEVER compare equal — which means
# `Strip.simplify()` can merge none of them. The run count we emit is the run
# count we pay, all the way to the terminal. So we pay it once, here.
_TAGS = re.compile(r"((\\*)\[([a-z#/@][^[]*?)])")


def _tag_name(content: str) -> str:
    """The name rich matches a closing tag against ('link' of 'link=url')."""
    return content.partition("=")[0].strip()


def collapse_runs(markup: str) -> str:
    """Drop a close tag that is immediately followed by re-opening the SAME
    style. Purely syntactic: the rendered text and every character's style are
    unchanged (tests/test_span_economy.py fixes that), only the run count drops.

    Anything this does not understand is left exactly as it was found — the
    optimization may under-collapse, but it may never alter what is drawn."""
    if "[" not in markup:
        return markup
    out: list[str] = []
    stack: list[str] = []          # open tag CONTENTS, outermost first
    pending: str | None = None     # a close tag held back, awaiting its neighbour
    pos = 0

    def flush() -> None:
        """Emit the held close and retire the tag it closes."""
        nonlocal pending
        if pending is None:
            return
        name = _tag_name(pending[1:])
        if not name:                                   # bare '[/]' closes the top
            if stack:
                stack.pop()
        else:                                          # named close: innermost match
            for i in range(len(stack) - 1, -1, -1):
                if _tag_name(stack[i]) == name:
                    stack.pop(i)
                    break
        out.append(f"[{pending}]")
        pending = None

    for m in _TAGS.finditer(markup):
        start, end = m.span()
        full, escapes, content = m.groups()
        if start > pos:                                # literal text between tags
            flush()
            out.append(markup[pos:start])
        if escapes and len(escapes) % 2:               # '\[' -> an escaped brace,
            flush()                                    # literal text, not a tag
            out.append(full)
            pos = end
            continue
        if escapes:                                    # even backslashes: real tag,
            flush()                                    # but the slashes are text
            out.append(escapes)
        if content.startswith("/"):
            flush()                                    # a close ends any held close
            pending = content
        else:
            # THE ONE COLLAPSE: the held close retires exactly this style, and
            # this reopens it verbatim -> both tags are noise. Only when the
            # closed tag is the one on top, so nesting order is never rewritten.
            if pending is not None and stack and stack[-1] == content:
                closing = _tag_name(pending[1:])
                if not closing or closing == _tag_name(content):
                    pending = None                     # cancel the pair, keep the
                    pos = end                          # style open across the seam
                    continue
            flush()
            out.append(f"[{content}]")
            stack.append(content)
        pos = end

    flush()
    out.append(markup[pos:])
    return "".join(out)


def to_text(lines: list[str], height: int, w: int, pinned: int = 0) -> Text:
    """The ONE seam where a view's markup becomes a Text. Every view closes
    through here so span economy is not something a new view can forget.

    `emoji=False` is LOAD-BEARING, not a tuning knob. With it on, rich rewrites
    `:bug:` into a 2-cell glyph INSIDE this call — after every width the row
    builders computed. `fit` measured 5 cells and the terminal drew 2, so the
    row came out 3 short and leaned against every other row (measured: 93 in a
    96-cell view). No amount of correct measuring can reach a substitution that
    happens downstream of all measuring, so the substitution goes. Emoji still
    work — you type the glyph itself, which is a real character `vis()` can
    measure, and the picker inserts exactly that."""
    return Text.from_markup(collapse_runs("\n".join(fill_height(lines, height, w, pinned))),
                            emoji=False)


# ---------------------------------------------------------------------------
# view: SWIMLANES  (rows = projects + Inbox, cols = the board's phases)
# ---------------------------------------------------------------------------
def phase_buckets(board: Board, tasks: list[Task]) -> list[list[Task]]:
    """One bucket per board phase, in phase order. A blocked task stays in its
    own phase (blocked is a flag, not a column); an unknown phase falls into the
    first bucket. This is THE grouping every view uses."""
    index = {name: i for i, name in enumerate(board.phases)}
    buckets: list[list[Task]] = [[] for _ in board.phases]
    for t in tasks:
        buckets[index.get(t.phase, 0)].append(t)
    return buckets


# --- the lane row's own vocabulary ------------------------------------------
# A project's status is a ONE-CELL mark, and `on_track` has none — so what is
# marked is the exception the eye should find.
STATUS_MARK = {"paused": "‖", "cancelled": "╳", "completed": "✓"}

# the phase glyph: one cell, the dot CLIMBS as the task advances
_PHASE_DOTS = [0xC0, 0x24, 0x12, 0x09]          # bottom row -> top row, full width


def phase_glyph(rows: set[int]) -> str:
    m = 0
    for r in rows:
        m |= _PHASE_DOTS[max(0, min(3, r))]
    return chr(0x2800 + m)


def clip(s: str, w: int) -> str:
    """Truncate with a VISIBLE mark — silent truncation is a lie about width."""
    if w <= 0:
        return ""
    if w <= 0:
        return ""
    return s if vis(s) <= w else set_cell_size(s, w - 1) + "…"


class LaneFacts(NamedTuple):
    """What the view reads about one project. Ported from the proposal's `Lane`
    minus its ranking (that arrives with the allocator)."""
    name: str
    hue: str
    status: str
    tasks: list
    open: list
    late: list
    done_n: int
    total: int
    today_n: int
    high: int
    due_in: int | None
    start_in: int | None
    worst: int
    board: Board | None = None

    @property
    def resting(self) -> bool:
        return not self.open

    @property
    def closed(self) -> bool:
        return self.status in ("completed", "cancelled")


def lane_facts(board: Board, today: date, name: str, hue: str, status: str,
               due_date: str | None, rows: list[Task], *,
               start_date: str | None = None) -> LaneFacts:
    """`rows` are already this lane's tasks — the Inbox is a lane too, and its
    tasks are the ones whose project is missing, not the ones with a matching id."""
    # ARCHIVED WORK IS NOT OPEN WORK. Nothing is expected of it, so nothing
    # about it can be late, it exerts no pressure on the ranking, and it is not
    # counted among what is still to do. Before this, turning `v` on silently
    # re-ranked the board and hung a ▲ severity chip on work that was put away.
    open_ = [t for t in rows if not board.is_done(t) and not t.archived]
    late = [t for t in open_
            if (d := parse_iso(t.due_date)) is not None and d < today]
    pd = parse_iso(due_date)
    due_in = (pd - today).days if pd else None
    ps = parse_iso(start_date)
    start_in = (ps - today).days if ps else None
    worst = max(((today - parse_iso(t.due_date)).days for t in late), default=0)
    if due_in is not None and due_in < 0 and open_:
        worst = max(worst, -due_in)
    return LaneFacts(
        name=name, hue=hue, status=status,
        tasks=rows, open=open_, late=late, done_n=len(rows) - len(open_),
        total=len(rows),
        today_n=sum(1 for t in open_ if parse_iso(t.due_date) == today),
        high=sum(1 for t in open_ if t.priority == "high"),
        due_in=due_in, start_in=start_in, worst=worst, board=board)


def lane_pressure(lane: LaneFacts) -> tuple:
    """What puts a project at the top: how much of it is already late, how late
    the worst of it is, how much falls due today, and how close its own date is.
    THE ORDER IS THE HIERARCHY — the view does not ask the reader to scan for
    the project that needs them."""
    return (-len(lane.late), -lane.worst, -lane.today_n,
            lane.due_in if lane.due_in is not None else 9999)


def lanes_of(board: Board, show_archived: bool, today: date) -> list[LaneFacts]:
    """Every project as a lane, then the Inbox if it has anything — RANKED by
    pressure. Work with nothing open sinks to the bottom, and so does work
    nobody expects anything from (cancelled, completed)."""
    tasks = board.visible_tasks(show_archived)
    out = [lane_facts(board, today, p.name, p.color, p.status, p.due_date,
                      [t for t in tasks if t.project_id == p.id],
                      start_date=p.start_date)
           for p in board.visible_projects(show_archived)]
    inbox = [t for t in tasks if board.project_by_id(t.project_id) is None]
    if inbox:
        out.append(lane_facts(board, today, "Inbox", "dim", "on_track", None,
                              inbox, start_date=None))
    return sorted(out, key=lambda ln: (ln.resting, ln.closed, lane_pressure(ln)))


# ---------------------------------------------------------------------------
# Lanes grid presentation (variant G2) — ported from prototypes/lanes_gauge
# ---------------------------------------------------------------------------
GRID_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _shade_hex(hex6: str, k: float) -> str:
    """A brightness tier of a hex — the honest 'shader': flat per facet."""
    r = min(255, int(int(hex6[1:3], 16) * k))
    g = min(255, int(int(hex6[3:5], 16) * k))
    b = min(255, int(int(hex6[5:7], 16) * k))
    return f"#{r:02x}{g:02x}{b:02x}"


def _noise(x: int, y: int) -> float:
    """Deterministic per-dot hash in [0,1) — the sand grain."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def _grid_chip(t: Task, today: date) -> tuple[str, str]:
    d = parse_iso(t.due_date)
    if d is None:
        return "—", "dim"
    txt = f"{GRID_MONTHS[d.month - 1]} {d.day}"
    delta = (d - today).days
    if delta < 0:
        return txt, "over"
    if delta == 0:
        return txt, "accent"
    if delta <= 7:
        return txt, "soon"
    return txt, "mut"


def _grid_list_order(lane: LaneFacts) -> list[Task]:
    dated = [t for t in lane.open if parse_iso(t.due_date)]
    undated = [t for t in lane.open if not parse_iso(t.due_date)]
    return sorted(dated, key=lambda t: parse_iso(t.due_date)) + undated


def _grid_c_hub(lane: LaneFacts, today: date) -> tuple[str, int | None]:
    """(hub markup, next-due offset or None) — shared by the whole family.  The
    `▲Nd` chip counts in the lane's counter unit (R-E5-2); the returned offset
    stays calendar days (the sediment bar's scale)."""
    dues = [(parse_iso(t.due_date) - today).days
            for t in lane.open if parse_iso(t.due_date)]
    if not dues:
        return c(f"{len(lane.open)} open · no dates", "dim"), None
    days = min(dues)
    nxt = min((t for t in lane.open if parse_iso(t.due_date)),
              key=lambda t: parse_iso(t.due_date))
    d = parse_iso(nxt.due_date)
    chip = f"{GRID_MONTHS[d.month - 1]} {d.day}"
    n = counter_days(today, d, lane.board, nxt)
    hub = (c(chip, "over") + c(f" ▲{-n}{_counter_unit(lane.board)}", "over") if days < 0
           else c(chip, "accent" if days == 0 else "mut"))
    return hub + c(f" ·{len(lane.open)}", "dim"), days


def _grid_sediment_rows(lane: LaneFacts, today: date, col_w: int,
                        sweep: float = 1.0):
    """E3 · the sediment bar: the countdown window as a 2-row textured band."""
    span = (-7, 21)
    frac_of = lambda d: (d - span[0]) / (span[1] - span[0])   # noqa: E731
    hub, days = _grid_c_hub(lane, today)
    target = (frac_of(max(span[0], min(span[1], days))) * sweep
              if days is not None else None)
    today_i = round(frac_of(0) * (col_w - 1))
    bar, studs = [], [" "] * col_w
    off_l = off_r = 0
    for i in range(col_w):
        f = i / (col_w - 1)
        d = span[0] + (span[1] - span[0]) * f
        zone = HEX["over"] if d < 0 else HEX["soon"] if d < 7 else HEX["dim"]
        if i == today_i:
            bar.append(c("╎", "accent"))
        elif target is not None and f <= target:
            n = _noise(i, 11)
            g = "▓" if n < 0.34 else "▒" if n < 0.67 else "░"
            bar.append(f"[{_shade_hex(zone, 0.9 + 0.35 * _noise(i, 5))}]{g}[/]")
        else:
            bar.append(c("·", "dim"))
    for t in lane.open:
        d = parse_iso(t.due_date)
        if d is None:
            continue
        f = frac_of((d - today).days)
        if not (0 <= f <= 1):
            off_l += 1 if f < 0 else 0
            off_r += 1 if f > 1 else 0
            continue
        tone = ("over" if d < today else "accent" if d == today
                else lane.hue)
        studs[round(f * (col_w - 1))] = c("▄", tone)
    labels = (c(f"{span[0]}d", "dim"), c(f"+{span[1]}d", "dim"))
    return ["".join(bar), "".join(studs)], (off_l, off_r), hub, labels


def _grid_task_row(t: Task, board: Board, lane: LaneFacts, wc: int,
                   selected: bool, today: date) -> str:
    """The roomier row: prefix, title, then indicators AND the absolute date. A
    milestone wears its mark beside the title (CL-9, marker only)."""
    prefix = "▲ " if t.blocked else "▊ "
    pcol = "over" if t.blocked else lane.hue
    right: list[tuple[str, str]] = []
    if t.priority == "high" and not board.is_done(t):
        right.append(("!", "ink"))
    if t.images:
        right.append(("▤", "mut"))
    if t.urls:
        right.append(("↗", "mut"))
    right.append(_grid_chip(t, today))
    rw = sum(vis(x) for x, _ in right) + len(right)
    ms = "◆" if t.milestone else ""
    title_w = max(0, wc - len(prefix) - rw - 1 - (2 if ms else 0))
    shown = clip(t.title, title_w)
    body = escape(shown)
    if selected:
        body = f"[reverse]{body}[/reverse]"
    marker = ""
    if ms:
        glyph, mstyle, _chip = milestone_mark(t, board, today)
        marker = c(glyph, mstyle) + " "
    pad = " " * max(0, wc - len(prefix) - (2 if ms else 0) - vis(shown) - rw - 1)
    return (c(prefix, pcol) + marker + c(body, "mut") + pad + " "
            + " ".join(c(x, k) for x, k in right))


def _grid_col_header(lane: LaneFacts, wc: int) -> str:
    return (c("▐ ", lane.hue)
            + c(escape(fit(clip(lane.name, wc - 2), wc - 2)),
                lane.hue, bold=True))


def _grid_center(markup: str, wc: int) -> str:
    pad = max(0, wc - vis(_strip(markup)))
    return " " * (pad // 2) + markup + " " * (pad - pad // 2)


def _grid_panel_rows(lane: LaneFacts, board: Board, today: date, wc: int,
                     n_rows: int, selected_id: str | None,
                     sweep: float = 1.0) -> list[Row]:
    """One panel's content rows (WITHOUT the mercury prefix)."""
    bar_rows, (off_l, off_r), hub, labels = _grid_sediment_rows(
        lane, today, wc, sweep)
    head = (_grid_col_header(lane, wc - 5)
            + c(fit(f"{len(lane.open)}", 4, "right"), lane.hue))
    rows: list[Row] = [(head, None)]
    rows += [(r, None) for r in bar_rows]
    rows.append((_grid_center(hub, wc), None))
    if labels:
        lft, rgt = labels
        if off_l:
            lft = c("◂ ", "mut") + lft
        if off_r:
            rgt = rgt + c(" ▸", "mut")
        rows.append((lft + " " * max(1, wc - vis(_strip(lft))
                                       - vis(_strip(rgt))) + rgt, None))
    tasks = _grid_list_order(lane)
    room = n_rows - len(rows) - 1                    # footer is pinned
    shown_t = tasks if len(tasks) <= room else tasks[:max(0, room - 1)]
    for t in shown_t:
        rows.append((_grid_task_row(t, board, lane, wc, t.id == selected_id,
                                    today), t.id))
    if len(tasks) > len(shown_t):
        rows.append((c(fit(f"+{len(tasks) - len(shown_t)} more", wc), "dim"),
                     None))
    rows = rows[:n_rows - 1]
    rows += [("", None)] * (n_rows - 1 - len(rows))
    rows.append((c(f"{lane.done_n}/{lane.total} done", "dim"), None))
    return rows


def _grid_mercury_cell(lane: LaneFacts, today: date, r: int, n_rows: int,
                       sweep: float = 1.0) -> str:
    """The panel spine, 2 cells per panel row: start bottom, due top."""
    start = (today + timedelta(days=lane.start_in)) if lane.start_in is not None else None
    due = (today + timedelta(days=lane.due_in)) if lane.due_in is not None else None
    if r == 0:
        return "  "
    if not (start and due and due > start):
        return " " + c("│", "dim")
    span = (due - start).days
    top, bot = 1, n_rows - 1
    f = 1 - (r - top) / max(1, bot - top)
    f_today = 1 - ((today - start).days / span) * sweep
    rail, rail_tone = "│", "dim"
    for t in lane.open:
        d = parse_iso(t.due_date)
        if d is None:
            continue
        ft = 1 - (d - start).days / span
        if abs(ft - f) * max(1, bot - top) < 1.0:
            rail, rail_tone = "▪", ("over" if d < today else
                                    "accent" if d == today else lane.hue)
    if f_today < 0:
        if r == top:
            return f"[{HEX['over']}]▲[/]" + c(rail, rail_tone)
        return (f"[{_shade_hex(HEX['over'], 0.85 + 0.2 * _noise(r, 7))}]█[/]"
                + c(rail, rail_tone))
    if f >= f_today - 1e-9:
        return (f"[{_shade_hex(HEX.get(lane.hue, HEX['mut']), 0.85 + 0.2 * _noise(r, 7))}]█[/]"
                + c(rail, rail_tone))
    if abs(f - f_today) * max(1, bot - top) < 1.0:
        return " " + c("╎", "accent")
    return " " + c(rail, rail_tone)


def _add_hit(hit_map: dict | None, y: int, x0: int, x1: int,
             kind: str, target) -> None:
    """Append one horizontal hit span `(x0, x1, kind, target)` on frame row `y`."""
    if not isinstance(hit_map, dict) or y < 0 or x1 <= x0:
        return
    rows = hit_map.setdefault("rows", {})
    rows.setdefault(y, []).append((x0, x1, kind, target))


def _shift_hit_map(hit_map: dict | None, delta: int, min_y: int = 0) -> None:
    """Shift hit rows, gantt bar rows, and kanban body_y0 at or below `min_y` by `delta`."""
    if not isinstance(hit_map, dict) or delta == 0:
        return
    rows = hit_map.get("rows")
    if isinstance(rows, dict):
        shifted: dict[int, list] = {}
        for y, spans in rows.items():
            ny = y + delta if y >= min_y else y
            if ny >= 0:
                shifted.setdefault(ny, []).extend(spans)
        hit_map["rows"] = shifted
    gt = hit_map.get("gantt")
    if isinstance(gt, dict) and isinstance(gt.get("bars"), dict):
        shifted_bars = {}
        for tid, (by, bx0, bx1) in gt["bars"].items():
            ny = by + delta if by >= min_y else by
            if ny >= 0:
                shifted_bars[tid] = (ny, bx0, bx1)
        gt["bars"] = shifted_bars
    kb = hit_map.get("kanban")
    if isinstance(kb, dict):
        for key in ("body_y0", "body_y1"):
            val = kb.get(key)
            if isinstance(val, int) and not isinstance(val, bool) and val >= min_y:
                kb[key] = max(0, val + delta)


def hit_at(hit_map, x, y) -> tuple[str, object] | None:
    """Resolve `(x, y)` in `hit_map` to `(kind, target)` or `None` with strict validation."""
    if (isinstance(x, bool) or isinstance(y, bool)
            or not isinstance(x, int) or not isinstance(y, int)
            or x < 0 or y < 0):
        return None
    if not isinstance(hit_map, dict):
        return None
    rows = hit_map.get("rows")
    if not isinstance(rows, dict):
        return None
    spans = rows.get(y)
    if not isinstance(spans, (list, tuple)):
        return None
    for span in spans:
        if isinstance(span, tuple) and len(span) == 4:
            x0, x1, kind, target = span
            if (not isinstance(x0, bool) and not isinstance(x1, bool)
                    and isinstance(x0, int) and isinstance(x1, int)
                    and x0 <= x < x1):
                return (kind, target)
    return None


def _task_bar_bounds(t: Task, ax: GanttAxis, field_x0: int) -> tuple[int, int] | None:
    """Screen-column half-open `[x0, x1)` bounds for a dated task bar on `ax`."""
    if ax.w <= 0:
        return None
    s = parse_iso(t.start_date)
    d = parse_iso(t.due_date)
    if t.milestone:
        if d is None or ax.w < 3:
            return None
        c = max(0, min(ax.w - 1, ax.cell(d)))
        return (field_x0 + c, field_x0 + c + 1)
    if s is None and d is None:
        return None
    if s is not None and d is not None and s == d:
        c = ax.cell(d)
        if 0 <= c < ax.w:
            return (field_x0 + c, field_x0 + c + 1)
        return None
    a = ax.cell(s or ax.today)
    b = ax.end_cell(d or ax.today)
    if b < a:
        a, b = b, a
    lo, hi = a, b + 1
    c0 = max(0, min(ax.w, lo))
    c1 = max(c0, min(ax.w, hi))
    if c1 <= c0:
        c0 = min(max(0, lo), ax.w - 1)
        c1 = c0 + 1
    return (field_x0 + c0, field_x0 + c1)


def gantt_drag_mode(hit_map, x, y) -> tuple[str, str] | None:
    """Classify `(x, y)` on a Gantt bar as `("resize", tid)` or `("move", tid)`, or `None`."""
    if (isinstance(x, bool) or isinstance(y, bool)
            or not isinstance(x, int) or not isinstance(y, int)
            or x < 0 or y < 0):
        return None
    if not isinstance(hit_map, dict):
        return None
    gt = hit_map.get("gantt")
    if not isinstance(gt, dict):
        return None
    bars = gt.get("bars")
    if not isinstance(bars, dict):
        return None
    for tid, rect in bars.items():
        if not isinstance(tid, str) or not isinstance(rect, tuple) or len(rect) != 3:
            continue
        by, bx0, bx1 = rect
        if (isinstance(by, bool) or isinstance(bx0, bool) or isinstance(bx1, bool)
                or not isinstance(by, int) or not isinstance(bx0, int) or not isinstance(bx1, int)):
            continue
        if by == y and bx0 <= x < bx1:
            if bx1 - bx0 >= 2 and x == bx1 - 1:
                return ("resize", tid)
            return ("move", tid)
    return None


def gantt_drag_delta(hit_map, start_x, cur_x) -> int:
    """Convert bounded horizontal pointer motion `(start_x -> cur_x)` into exact integer calendar-day shift."""
    if (isinstance(start_x, bool) or isinstance(cur_x, bool)
            or not isinstance(start_x, int) or not isinstance(cur_x, int)
            or start_x < 0 or cur_x < 0):
        return 0
    if not isinstance(hit_map, dict):
        return 0
    gt = hit_map.get("gantt")
    if not isinstance(gt, dict):
        return 0
    ax = gt.get("ax")
    field_x0 = gt.get("field_x0")
    if (not isinstance(ax, GanttAxis)
            or isinstance(field_x0, bool) or not isinstance(field_x0, int) or field_x0 < 0
            or isinstance(ax.w, bool) or not isinstance(ax.w, int) or ax.w <= 0
            or isinstance(ax.k, bool) or not isinstance(ax.k, (int, float))
            or not math.isfinite(ax.k) or ax.k <= 0):
        return 0
    chip_w = gt.get("chip_w", 0)
    if isinstance(chip_w, bool) or not isinstance(chip_w, int) or chip_w < 0:
        chip_w = 0
    if not (field_x0 <= start_x < field_x0 + ax.w):
        return 0
    if cur_x >= field_x0 + ax.w + chip_w:
        return 0
    try:
        d0 = ax.day(start_x - field_x0)
        d1 = ax.day(cur_x - field_x0)
    except (OverflowError, ValueError, TypeError):
        return 0
    return (d1 - d0).days


def kanban_col_at(hit_map, x, y) -> tuple[str, bool] | None:
    """Resolve `(x, y)` inside Kanban column body bounds to `(phase_name, is_rail)` or `None`."""
    if (isinstance(x, bool) or isinstance(y, bool)
            or not isinstance(x, int) or not isinstance(y, int)
            or x < 0 or y < 0):
        return None
    if not isinstance(hit_map, dict):
        return None
    kb = hit_map.get("kanban")
    if not isinstance(kb, dict):
        return None
    by0 = kb.get("body_y0")
    if isinstance(by0, bool) or not isinstance(by0, int) or by0 < 0 or y < by0:
        return None
    if "body_y1" in kb:
        by1 = kb.get("body_y1")
        if isinstance(by1, bool) or not isinstance(by1, int) or y >= by1:
            return None
    cols = kb.get("cols")
    if not isinstance(cols, (list, tuple)):
        return None
    for item in cols:
        if not isinstance(item, tuple) or len(item) != 4:
            continue
        cx0, cx1, phase, is_rail = item
        if (isinstance(cx0, bool) or isinstance(cx1, bool)
                or not isinstance(cx0, int) or not isinstance(cx1, int)
                or not isinstance(phase, str) or not phase
                or not isinstance(is_rail, bool)):
            continue
        if 0 <= cx0 < cx1 and cx0 <= x < cx1:
            return (phase, is_rail)
    return None


def _grid_render(board: Board, show_archived: bool,
                 selected_id: str | None, today: date,
                 width: int, height: int, sweep: float = 1.0,
                 line_map: dict[str, int] | None = None,
                 hit_map: dict | None = None) -> Text:
    """The grid: 2×3 panels with mercury spine + sediment bar + task rows."""
    today = today or date.today()
    w = _clamp_width(width)
    inner = w
    h = height or 24
    lanes = list(lanes_of(board, show_archived, today))

    n_cols = max(1, min(2, inner // 19))
    col_w = (inner - (n_cols - 1)) // n_cols
    layers_n = max(1, -(-len(lanes) // n_cols))
    cap = n_cols * layers_n
    shown, hidden = lanes[:cap], lanes[cap:]

    tasks = board.visible_tasks(show_archived)
    live = [t for t in tasks if not t.archived]
    open_n = sum(1 for t in live if not board.is_done(t))
    due_n = sum(1 for t in live
                if (d := parse_iso(t.due_date)) is not None
                and (d - today).days <= 0 and not board.is_done(t))
    right = c(f"{open_n} open · ", "mut") + c(f"{due_n} due", "over", bold=True)
    if hidden:
        right = c(f"+{len(hidden)} lanes ", "dim") + right
    lines = [_head(board, c("◆ TASKBOARD", "bright", bold=True)
                    + c(f" · grid {n_cols}×{layers_n}", "mut"), right, w)]

    body = h - 1
    panel_h = (body - (layers_n - 1)) // layers_n
    sep = c("│", "frame")
    pw = col_w - 3

    for li in range(layers_n):
        chunk = shown[li * n_cols:(li + 1) * n_cols]
        panels: list[tuple[LaneFacts, list[Row]]] = []
        for lane in chunk:
            rows = _grid_panel_rows(lane, board, today, pw, panel_h,
                                    selected_id, sweep)
            panels.append((lane, rows))
        for r_ in range(panel_h):
            parts = []
            for lane, rows in panels:
                prefix = _grid_mercury_cell(lane, today, r_, panel_h, sweep)
                markup, tid = rows[r_] if r_ < len(rows) else ("", None)
                parts.append(prefix + " " + _pad(markup, pw))
            for _ in range(n_cols - len(panels)):
                parts.append(" " * (col_w - 1))
            lines.append(line(_pad(sep.join(parts), inner)))
            y_row = len(lines) - 1
            for ci, (lane, rows) in enumerate(panels):
                _, tid = rows[r_] if r_ < len(rows) else ("", None)
                if tid is not None:
                    if line_map is not None:
                        line_map[tid] = y_row
                    if hit_map is not None:
                        cx0 = ci * (col_w + 1)
                        _add_hit(hit_map, y_row, cx0, cx0 + col_w, "task", tid)
        if li < layers_n - 1:
            lines.append(line(c("─" * inner, "frame")))
    lines.append(bottom(None, w))
    return to_text(lines, h, w, pinned=0)


def allocate(geo: FieldGeo, opens: list[int], n_rest: int,
             room: int) -> tuple[int, int, int]:
    """(titles per stacked project, rows for the lead's bench, wave rows each).

    Space is INFORMATION-PROPORTIONAL IN BOTH DIRECTIONS: the search maximises
    rows actually used, breaking ties toward titles first (a named task outranks
    a taller curve on a mission-control surface) and toward a taller LEAD before
    taller stack waves — five equal waves would be a tie of near-equals, and the
    lead would stop being the hero.

    THE CHARGE, AND IT IS ONLY HALF THE MODEL. This bills
    `prof + sum(wrows + min(titles, o)) + n_rest`, but `lead_band` DRAWS
    `prof + 2` -- a head and a tail that `prof` does not count. The missing two
    rows are paid at the call site (`swimlane_plan`), which is where the whole
    identity is written down. Read either half on its own and the model is off
    by two in whichever direction you read it; that mistake, in both directions,
    is what `.dev-flow/05-postmortem.md` is about. `tests/test_row_cost.py`
    pins the two halves together, so neither can move alone."""
    floor = geo.profile_rows
    # The bench ceiling is the HERO'S DESIGNED SIZE and stays a constant. The
    # wave cap of 2 was the arbitrary one, and it is why a CALM board exhausted
    # the ladder with a third of the panel still void: everything was named,
    # resolution was at its cap, and eleven rows had nothing they were allowed
    # to buy. Rung two now stops where it runs out of ROOM or of LEAD, not at a
    # round number someone typed.
    ceil = 10 if geo.large else 6
    # Rung one's ceiling is INFORMATION, not a constant: naming beyond the
    # fullest lane buys nothing, and stopping short of it strands the reader.
    # The old cap of 3 was a hole — a lane with 8 open tasks could name 3, and
    # the prohibition then froze the field at one row, so the rest went void.
    most = max(opens, default=0)
    best, best_score = (0, floor, 1), (-1, -1, -1)
    for titles in range(0, most + 1):
        unnamed = sum(max(0, o - titles) for o in opens)
        for prof in range(floor, ceil + 1):
            # THE PROHIBITION. The field may NOT grow while a task is still
            # unnamed: a task the reader cannot see is the most expensive
            # absence on the screen, and buying resolution first is decoration
            # paid for with information they never get to read. Name, then
            # resolve, then say what is not there — in that order and no other.
            #
            # And THE LEAD STAYS THE HERO: a stack wave may never reach the
            # lead's own bench. That is what bounds the field once the room
            # stops bounding it — five equal waves would be a tie of near-equals.
            top = 1 if unnamed else max(1, prof - 1)
            for wrows in range(1, top + 1):
                need = prof + sum(wrows + min(titles, o) for o in opens) + n_rest
                if need <= room and (need, titles, prof) > best_score:
                    best_score, best = (need, titles, prof), (titles, prof, wrows)

    # RUNG FOUR — the hero absorbs what nothing else can use. Rungs one and two
    # answer to information, so on a CALM board they both saturate with rows to
    # spare: everything is named and the wave has reached the lead. Those rows
    # cannot buy anything, and a taller hero is worth more than void — but ONE
    # row is left unspent, because rung three still has to say what is not there
    # and rung four must never outbid a rung above it.
    # It needs no guard against firing while work is unnamed: if anything were
    # unnamed then some lane has more open work than `titles`, so buying one
    # more title would RAISE `need` — and the search maximises `need`. Surplus
    # and unnamed work cannot coexist. The order is enforced by the search, not
    # by a condition, and a condition that cannot be false is not a safeguard.
    titles, prof, wrows = best
    if best_score[0] > 0:
        prof += max(0, room - best_score[0] - 1)
    return titles, prof, wrows


def lane_titles(lane: LaneFacts, limit: int) -> list[Task]:
    """The open work this lane NAMES, soonest first, undated last. One source of
    truth: the renderer draws these and `nav_model` walks these."""
    undated = [t for t in lane.open if parse_iso(t.due_date) is None]
    dated = sorted([t for t in lane.open if parse_iso(t.due_date)],
                   key=lambda t: parse_iso(t.due_date))
    # archived work is named LAST when there is room left: it is spent, so live
    # work outranks it for the naming the allocator paid for
    put_away = [t for t in lane.tasks if t.archived]
    return (dated + undated + put_away)[:max(0, limit)]


def pressure_chip(lane: LaneFacts, today: date | None = None) -> tuple[str, str]:
    """SEVERITY'S ONE SEAT: the `▲Nd` chip, and it is worn by a DATE-DISTANCE.
    A cancelled or completed project is never judged — nothing is expected of
    it, so nothing about it can be late.  The distance counts in the lane's
    counter unit (R-E5-2): the lane's own due and its worst late task read
    `counter_days` and the unit, and a count of 0 paints `today` as every
    other due counter does (R-E1-11).  `today=None` — or a lane that carries
    no board — keeps the calendar-day lane fields (the R-E4-2 default for an
    old caller), so the calendar mode stays byte-identical."""
    board = lane.board
    unit = _counter_unit(board)
    if board is not None and today is not None:
        due_in = (counter_days(today, today + timedelta(days=lane.due_in), board)
                  if lane.due_in is not None else None)
        worst = max((-counter_days(today, parse_iso(t.due_date), board, t)
                     for t in lane.late), default=0)
        if due_in is not None and due_in < 0 and lane.open:
            worst = max(worst, -due_in)
    else:
        due_in, worst = lane.due_in, lane.worst
    # R-E1-11: a working-day count of 0 is `today` (a due on Saturday read on
    # Friday); the calendar mode keeps its `+0d` byte for byte.
    zero = unit == "wd" and due_in == 0
    if lane.closed:
        if due_in is None:
            return "—", "dim"
        return ("today" if zero else f"{due_in:+d}{unit}"), "dim"
    if lane.late:
        return f"▲{worst}{unit}", "over"
    if due_in is not None and due_in < 0 and lane.open:
        return f"▲{-due_in}{unit}", "over"
    if lane.today_n or zero:
        return "today", "accent"
    if due_in is not None:
        return f"+{due_in}{unit}", "mut"
    return "—", "dim"


def due_token(task: Task, today: date) -> tuple[str, str]:
    d = parse_iso(task.due_date)
    if d is None:
        return "—", "dim"
    n = (d - today).days
    if n < 0:
        return f"▲{-n}d", "over"
    if n == 0:
        return "today", "accent"
    return f"+{n}d", "mut"


METER_W = 6            # the right edge of a row, in cells

# The due meter's categories, and the length each one draws. LENGTH IS THE TIME
# THAT REMAINS, so a SHORT bar means act now — triage without reading a number.
# The scale is categorical, not linear: a linear one spends all its resolution
# on a distant future where nothing is decided.
_METER_FILL = {"overdue": 0, "today": 1, "week": 2, "month": 4, "later": 6}


def days_until(iso: str | None, today: date) -> int | None:
    d = parse_iso(iso)
    return (d - today).days if d else None


def _right(cells: list[tuple[str, str]], width: int,
           pad_tone: str = "ash") -> list[tuple[str, str]]:
    """Right-align the reading in the edge's `width` cells, over the board's own
    ground rather than over blanks.

    The bar this replaced filled its unlit cells with `·`, and the occupancy law
    counts them: padding with spaces instead would have quietly emptied six cells
    on every row of the board — the exact dead space the design spent a whole
    pass removing."""
    cells = cells[:width]
    return [("·", pad_tone)] * (width - len(cells)) + cells


def due_meter(task_or_lane_days: int | None, done: bool, width: int = METER_W
              ) -> list[tuple[str, str]]:
    """The six-cell right edge, as (glyph, tone) cells. IT SAYS THE NUMBER.

    This was a BAR whose length stood for a band of urgency, on the argument
    that triage is pre-attentive and nobody reads a number to tell overdue from
    distant. Reversed after living with it: the bar could not tell 4 days from
    5 — both landed in the same `week` band and drew the same two cells — so the
    one column whose entire job is "how long have I got" answered in buckets.
    A number costs the same six cells and is exact.

    It still answers WHEN, never WHOSE: identity travels in the spine at the
    other end of the row, so this edge stays in neutral tones whatever the board
    holds. Severity keeps its single seat — overdue lights the `▲` cap, and the
    count beside it does not."""
    if width <= 0:
        return []
    if done:                                    # spent, complete, and wordless
        return _right([(ch, "ash") for ch in "done"], width, "ash")
    if task_or_lane_days is None:               # no date: nothing to measure
        return _right([("—", "dim")], width, "dim")
    d = task_or_lane_days
    if d < 0:
        # the cap wears the severity hue; the number beside it stays neutral, so
        # `over` keeps meaning exactly one thing on this row
        return _right([("▲", "over")] + [(ch, "mut") for ch in _days(-d, width - 1)],
                      width)
    if d == 0:
        return _right([(ch, "accent") for ch in "today"], width)
    return _right([(ch, "mut") for ch in _days(d, width)], width)


def _days(n: int, room: int) -> str:
    """`Nd`, and it never silently truncates: a distance too wide for the edge
    comes back capped with a `+` so the reading stays true rather than short."""
    text = f"{n}d"
    if len(text) <= room:
        return text
    cap = 10 ** max(1, room - 2) - 1            # room for the digits, 'd' and '+'
    return f"{cap}d+"




def meter_markup(cells: list[tuple[str, str]]) -> str:
    return "".join(c(g, tone) for g, tone in cells)


def lane_due_days(lane: LaneFacts) -> int | None:
    """What the lane's meter measures: its own due date if it has one, else the
    soonest thing it still owes."""
    if lane.due_in is not None:
        return lane.due_in
    return None


def _figures(lane: LaneFacts, width: int) -> str:
    """The row's right edge: the due meter, and nothing else.

    `n/N` is gone at the root — the project's own wave already draws its
    progress, and a figure repeating the field beside it is exactly the
    duplication this edge exists to remove. `!N` moved to the leader's band,
    where a digit earns its cells."""
    if width <= 0:
        return ""
    # A CLOSED project is never judged — nothing is expected of it, so nothing
    # about it can be late. Its edge is the spent form whatever its dates say.
    cells = due_meter(None if lane.closed else lane_due_days(lane),
                      done=lane.closed, width=min(METER_W, width))
    pad = " " * max(0, width - len(cells))
    return pad + meter_markup(cells)


def _lane_label(lane: LaneFacts, label_w: int) -> str:
    """Spine · name · status mark, in exactly `label_w` cells."""
    if label_w < 6:
        return c(fit("▎" + lane.name, label_w), lane.hue)
    body = fit(clip(lane.name, label_w - 5), label_w - 5)
    return (c("▎", lane.hue) + " " + c(escape(body), lane.hue) + " "
            + c(STATUS_MARK.get(lane.status, " "), "dim") + " ")


def _scale_cells(geo: FieldGeo,
                 months: dict[int, str] | None = None) -> tuple[list[str], set[int]]:
    """The axis body as plain cells, plus the columns carrying a month name.

    ONE ROW, TWO SCALES. The day figures answer "how far does this window
    reach?" and the month names answer "reach until WHEN?" — the operator asked
    for the second and the row already carried the first. The day figures are the
    anchors and keep their cells; a month name that cannot stand clear of them
    (with a blank either side) is dropped WHOLE, which is exactly the rule the
    day labels themselves already follow. A half-printed month is a wrong date,
    not a partial one."""
    span = geo.field_w
    body = [" "] * span
    left, right = f"-{geo.today_dc}d", f"+{geo.dot_w - 1 - geo.today_dc}d"

    def place(text: str, at: int) -> None:
        for i, ch in enumerate(text):
            if 0 <= at + i < span:
                body[at + i] = ch

    # Labels are dropped whole rather than allowed to collide: two numbers run
    # together ("-8today") is worse than one number missing.
    mid = geo.today_dc // 2 - 2
    if 0 <= mid and mid + 5 <= span:
        place("today", mid)
        if len(left) < mid:
            place(left, 0)
        if span - len(right) >= mid + 6:
            place(right, span - len(right))
    elif len(left) + len(right) + 1 <= span:
        place(left, 0)
        place(right, span - len(right))

    month_cols: set[int] = set()
    for at in sorted(months or {}):
        name = months[at]
        if at < 0 or at + len(name) > span:
            continue
        if any(body[at + i] != " " for i in range(-1, len(name) + 1)
               if 0 <= at + i < span):
            continue
        place(name, at)
        month_cols.update(range(at, at + len(name)))
    return body, month_cols


def _tone_runs(body: list[str], month_cols: set[int]) -> str:
    """The two scales in two tones, coalesced into runs.

    The months take `mut` and the day figures keep `dim`: the calendar is the
    coarse gauge a reader lands on first, the day offsets are the fine print
    under it. Runs are coalesced here rather than per cell so the second tone
    costs a handful of extra spans, not one per column."""
    out, i, n = [], 0, len(body)
    while i < n:
        j, is_month = i, i in month_cols
        while j < n and (j in month_cols) == is_month:
            j += 1
        out.append(c("".join(body[i:j]), "mut" if is_month else "dim"))
        i = j
    return "".join(out)


def _scale_row(geo: FieldGeo, inner: int,
               months: dict[int, str] | None = None) -> str:
    """The axis says what it measures — without it the field is a stripe.
    Exactly `inner` cells. With no `months` this is byte-identical to what the
    views that carry no calendar have always drawn."""
    body, month_cols = _scale_cells(geo, months)
    return (" " * geo.label_w + _tone_runs(body, month_cols)
            + " " * max(0, inner - geo.label_w - geo.field_w))


def wave_edge(lane: LaneFacts, geo: FieldGeo, today: date) -> int:
    """The last dot column the bank may occupy: the project's OWN due date.
    Past it there is no more life to spend, so a plateau running to the right
    edge would be saying nothing."""
    if lane.due_in is not None:
        col = day_col(today + timedelta(days=lane.due_in), today, geo)
        edge = col[1] if isinstance(col, tuple) else col
    else:
        dues = [day_col(d, today, geo) for d in
                (parse_iso(t.due_date) for t in lane.open) if d]
        edge = max((cl[1] if isinstance(cl, tuple) else cl for cl in dues),
                   default=geo.today_dc)
    return max(geo.today_dc, min(max(0, geo.dot_w - 1), edge))


def project_wave(lane: LaneFacts, geo: FieldGeo, today: date, rows: int,
                 carve_count: bool = False) -> Bitmap:
    """The project's own cumulative bank, with time CARVED into it: a notch per
    day that fell due and did not land, and today as a hole through every wave.

    `carve_count` cuts the open count out of the field as digits — a figure the
    field gives up, never a label printed on top of it."""
    bm = Bitmap(geo.dot_w, rows * DOT_ROWS)
    cols = []
    for t in lane.open:
        d = parse_iso(t.due_date)
        if d is None:
            continue
        col = day_col(d, today, geo)
        cols.append(col[1] if isinstance(col, tuple) else col)
    steps = [sum(1 for cl in cols if cl <= x) for x in range(geo.dot_w)]
    edge = wave_edge(lane, geo, today)
    load_curve(bm, steps, max(1, lane.total), edge)
    for t in lane.late:
        col = day_col(parse_iso(t.due_date), today, geo)
        bm.carve_notch(col[1] if isinstance(col, tuple) else col, 2)
    if carve_count and rows >= 3 and lane.open:
        txt = str(len(lane.open))
        gw = len(txt) * 5
        x = max(geo.today_dc + 2, edge - gw - 1)
        if bm.ink_at(x) >= 7:                  # only carve where there IS field
            bm.carve_text(txt, x, (bm.h - 7) // 2)
    bm.carve_col(geo.today_dc)
    return bm


def _off_window(lane: LaneFacts, geo: FieldGeo, today: date) -> tuple[bool, bool]:
    """Does this project have work the window cannot show? Marked, never crushed."""
    left = right = False
    dates = [d for d in (parse_iso(t.due_date) for t in lane.open) if d]
    if lane.due_in is not None:
        dates.append(today + timedelta(days=lane.due_in))
    for d in dates:
        flag = off_window_glyph(day_col(d, today, geo))
        left = left or flag == OFF_LEFT
        right = right or flag == OFF_RIGHT
    return left, right


LANE_TITLES = 2      # the allocator's default when no height is known


def lane_geometry(inner: int, height: int) -> FieldGeo:
    """`field_geometry` is a faithful port and its `field_w` has a floor of 8,
    so below 32 columns its parts add up to more than the width. The VIEW is
    the place that has to fit: here the label and figures give way first, and
    the field takes exactly what is left."""
    g = field_geometry(inner, height)
    label_w = min(g.label_w, max(6, inner // 3))
    # THE BAND THE METER FREED. The port reserves 13 (L) / 11 (S) for the old
    # `n/N !N ▲Nd` group; the meter needs six cells and a space, and the rest
    # goes to the field — measured at +6 cells (L) and +4 (S).
    figs_w = min(METER_W + 1, max(4, inner // 3))
    field_w = max(0, inner - label_w - figs_w - 1)
    if (label_w, figs_w, field_w) == (g.label_w, g.figs_w, g.field_w):
        return g
    dot_w = field_w * 2
    today_dc = (int(dot_w * 0.30) // 2) * 2
    return g._replace(label_w=label_w, figs_w=figs_w, field_x=label_w,
                      field_w=field_w, dot_w=dot_w, today_dc=today_dc,
                      today_cell=label_w + today_dc // 2)


@functools.lru_cache(maxsize=_STRIP_CACHE_MAX)
def _pad_width(markup: str) -> int:
    """The measured visible-cell width of a composed markup row — the quantity
    `_pad` pads with, memoized on the row's markup (bounded LRU, R-A1-2)."""
    return vis(_strip(markup))


def _pad(markup: str, width: int) -> str:
    """Pad a composed row out to `width` visible cells. Never truncates: every
    piece is built to its own exact width, so a short row is a rounding gap and
    a long one is a bug the width tests must catch, not hide."""
    return markup + " " * max(0, width - _pad_width(markup))


Row = tuple[str, "str | None"]      # (markup, the task this row names)


def lattice_tail(geo: FieldGeo, from_col: int, to_col: int, phase: int = 0) -> str:
    """The field's own lattice, drawn behind a row that is mostly text.

    NAMING WAS COSTING EMPTINESS: a title row was nearly blank while a field row
    is lattice, so trading field rows for title rows RAISED dead space — the
    ladder was right and the result was worse. The cure is that a named row
    carries the field too, on the same geometry.

    It also buys something nobody asked for: the today boundary becomes ONE
    CONTINUOUS VERTICAL LINE down the whole panel instead of appearing only on
    the rows that draw a wave."""
    out = []
    rule_col = geo.label_w + geo.today_dc // 2
    for col in range(max(geo.label_w, from_col), max(geo.label_w, to_col)):
        i = col - geo.label_w
        if col == rule_col:
            out.append(c(RULE_PHASES[phase % len(RULE_PHASES)], "accent"))
        else:
            past = (2 * i + 1) < geo.today_dc
            out.append(c(LATTICE, "ash" if past else "dim"))
    return "".join(out)


def _title_row(task: Task, board: Board, lane: LaneFacts, today: date,
               inner: int, selected: bool, geo: FieldGeo) -> Row:
    """A named task: spine, its phase glyph, its title — and the FIELD behind
    the tail, which is what keeps naming from costing emptiness. A milestone
    wears its mark beside the title (CL-9, marker only)."""
    due = parse_iso(task.due_date)
    days = (due - today).days if due else None
    # archived work is SPENT: its meter is the spent form and its title drops to
    # the spent tone, so a row that is not live work never reads as live work
    cells = due_meter(None if task.archived else days,
                      done=board.is_done(task) or task.archived)
    ms = "◆" if task.milestone else ""
    title_w = max(0, inner - 5 - len(cells) - 1 - (2 if ms else 0))
    shown = clip(task.title, title_w)
    body = escape(shown)
    if selected:
        body = f"[reverse]{body}[/reverse]"
    lead = 5 + (2 if ms else 0)
    tail_from = lead + vis(shown)
    tail_to = max(tail_from, inner - len(cells) - 1)
    gap = " " * max(0, min(geo.label_w, tail_to) - tail_from)
    glyph, gcol = ((ARCHIVED_MARK, "ash") if task.archived
                   else (phase_glyph({min(3, board.phase_index(task))}), lane.hue))
    marker = ""
    if ms:
        mglyph, mstyle, _chip = milestone_mark(task, board, today)
        marker = c(mglyph, mstyle) + " "
    return ((c("▎", "ash" if task.archived else lane.hue) + "  "
             + c(glyph, gcol) + " "
             + marker + c(body, "ash" if task.archived else "mut") + gap
             + lattice_tail(geo, tail_from, tail_to) + " "
             + meter_markup(cells)), task.id)


def stack_block(lane: LaneFacts, geo: FieldGeo, board: Board, today: date,
                inner: int, titles: int, wrows: int, selected_id,
                phase: int = 0) -> list[Row]:
    """A project: its own wave in its own hue, then its next-due work named."""
    offl, offr = _off_window(lane, geo, today)
    field = field_rows(project_wave(lane, geo, today, wrows), geo, lane.hue,
                       off_left=offl, off_right=offr, phase=phase)
    gap = " " * max(0, inner - geo.label_w - geo.field_w - geo.figs_w)
    rows: list[Row] = [(_lane_label(lane, geo.label_w) + field[0] + gap
                        + _figures(lane, geo.figs_w), None)]
    for extra in field[1:]:
        rows.append((c("▎", lane.hue) + " " * (geo.label_w - 1) + extra, None))
    for t in lane_titles(lane, titles):
        rows.append(_title_row(t, board, lane, today, inner,
                               t.id == selected_id, geo))
    return rows


def resting_row(lane: LaneFacts, geo: FieldGeo, inner: int) -> Row:
    """Nothing open. This is the state a repeated element spends most of its
    life in, so it is DESIGNED rather than inherited: a thin spine, everything
    on the quiet step, no field — and it still says what it is."""
    word = {"completed": "completed", "cancelled": "cancelled",
            "paused": "paused"}.get(lane.status, "nothing open")
    body = list(" " * geo.field_w)
    for i in range(0, geo.field_w, 2):
        body[i] = LATTICE
    done = f" {lane.done_n}/{lane.total} done "
    body[:len(done)] = list(done[:geo.field_w])
    label = (c("▏", "dim") + " " + c(escape(fit(clip(lane.name, geo.label_w - 5),
                                                geo.label_w - 5)), "mut") + " "
             + c(STATUS_MARK.get(lane.status, " "), "dim") + " ")
    # A resting row carries NO meter, so its word is not squeezed into the six
    # cells the meter would have taken — it is right-aligned across everything
    # the row has left. (`completed` is 9 characters; the band is 7.)
    span = max(0, inner - geo.label_w)
    body = set_cell_size("".join(body[:geo.field_w]), max(0, span - vis(word) - 1))
    return (label + c(body, "dim") + " " * max(0, span - vis(body) - vis(word))
            + c(word, "dim"), None)


def sitting(lane: LaneFacts, today: date) -> str:
    """How long the lead's most stagnant open task has sat in its phase.

    THE ONE HONEST FORM THIS CAN TAKE. The board stores a phase-change date
    only from the moment that field existed, so a task that has never moved
    since has no age — and `views.py` already ruled for the gantt that a figure
    the data cannot support must not be invented. So: a number only when every
    named-in-this-figure task is dated, and the word `unaged` when the board
    simply does not know. Never a zero standing in for a blank."""
    if not lane.open:
        return ""
    ages = [days_in_phase(t, today) for t in lane.open]
    known = [a for a in ages if a is not None]
    if not known:
        return "unaged"
    worst = max(known)
    unknown = len(ages) - len(known)
    return f"{worst}d in phase" + (f" · {unknown} unaged" if unknown else "")


def _rights_w(rights: list[tuple[str, str]]) -> int:
    """Visible width of a right-hand block joined by two spaces."""
    return sum(len(t) for t, _ in rights) + 2 * max(0, len(rights) - 1)


def _bank_edge_task(lane: LaneFacts, today: date):
    """The open task whose due date ENDS the bank (the wave edge names it):
    a task due on the project's own due when the project is dated, else the
    latest-due open one. None when nothing open is dated."""
    if lane.due_in is not None:
        edge = today + timedelta(days=lane.due_in)
        return next((t for t in lane.open if parse_iso(t.due_date) == edge), None)
    dated = [t for t in lane.open if parse_iso(t.due_date)]
    return max(dated, key=lambda t: parse_iso(t.due_date), default=None)


def _bank_edge_mark(task, board: Board | None, today: date, hue: str) -> str:
    """The bank's end diamond — the bank edge of LLR-2604.2: a MILESTONE there
    wears its class through the seat; otherwise the project's hue, as today —
    the edge then names the project, not a task."""
    if board is not None and task is not None and task.milestone:
        glyph, style, _chip = milestone_mark(task, board, today)
        return c(glyph, style)
    return c("◆", hue)


def lead_band(lane: LaneFacts, geo: FieldGeo, today: date, inner: int,
              prof: int, phase: int = 0, board: Board | None = None) -> list[Row]:
    """The one project that needs you now, given a DRAWN, CARVED field: its own
    bank several rows tall, ending in `◆` — its own due date (a class mark when
    a milestone ends the bank, batch 2026-10-24-batch-01) — so the air left
    ABOVE the curve before that diamond is the work that cannot land in time."""
    chip, chip_key = pressure_chip(lane, today)
    # The head is width-exact by construction, and it sheds from the LEFT of the
    # right-hand block: momentum goes first (it is context), then the open count,
    # and the chip goes last because it is the only one that says anything is
    # wrong. [PROPOSAL 4.2, the order of loss]
    rights = [(t, k) for t, k in ((sitting(lane, today), "dim"),
                                  (f"!{lane.high}" if lane.high else "", "ink"),
                                  (f"{len(lane.open)} open", "mut"),
                                  (chip, chip_key)) if t]
    while rights and 2 + 4 + _rights_w(rights) > inner:
        rights.pop(0)
    rw = _rights_w(rights)
    name_w = max(0, inner - 3 - rw)
    shown = clip(lane.name.upper(), name_w)
    # the hero's own row carries the field too, so the today line runs the FULL
    # height of the panel rather than stopping just below the top
    head_w = 2 + vis(shown)
    tail_to = max(head_w, inner - rw - 1)
    gap = " " * max(0, min(geo.label_w, tail_to) - head_w)
    head = (c("▌ ", lane.hue) + c(escape(shown), lane.hue, bold=True) + gap
            + lattice_tail(geo, head_w, tail_to) + " "
            + "  ".join(c(t, k) for t, k in rights))
    rows: list[Row] = [(head, None)]

    bm = project_wave(lane, geo, today, prof, carve_count=True)
    offl, offr = _off_window(lane, geo, today)
    field = field_rows(bm, geo, lane.hue, off_left=offl, off_right=offr,
                       phase=phase)
    edge_cell = min(geo.field_w - 1, wave_edge(lane, geo, today) // 2 + 1)
    edge_t = _bank_edge_task(lane, today)
    for i, row in enumerate(field):
        body = row
        if i == 0 and 0 <= edge_cell < geo.field_w:
            body = _put_cell(row, edge_cell, _bank_edge_mark(edge_t, board, today, lane.hue))
        rows.append((" " * geo.label_w + body, None))

    # the lead's tail NAMES a task, so it carries the field behind it too —
    # otherwise it is the one row that breaks the today line
    if lane.late:
        worst = sorted(lane.late, key=lambda t: parse_iso(t.due_date))[0]
        n = counter_days(today, parse_iso(worst.due_date), lane.board, worst)
        tok, tid = f"▲{-n}{_counter_unit(lane.board)}", worst.id
        label = escape(clip(worst.title, max(0, inner - vis(tok) - 4)))
        shown, tone = label, "mut"
    else:
        tok, tid = "", None
        shown, tone = escape("nothing late"), "dim"
    head_w = 2 + vis(_strip(shown))
    tail_to = max(head_w, inner - vis(tok) - 1)
    gap = " " * max(0, min(geo.label_w, tail_to) - head_w)
    rows.append(("  " + c(shown, tone) + gap
                 + lattice_tail(geo, head_w, tail_to) + " "
                 + (c(tok, "over") if tok else ""), tid))
    return rows


def _put_cell(row_markup: str, index: int, replacement: str) -> str:
    """Swap ONE visible cell of an already-composed row. The field is built as
    `[hex]x[/]` segments of one cell each, so a cell is a segment."""
    parts = row_markup.split("[/]")
    if 0 <= index < len(parts) - 1:
        parts[index] = replacement.rsplit("[/]", 1)[0]
    return "[/]".join(parts)


def absence_line(lanes: list[LaneFacts], today: date, inner: int) -> str:
    """STEP 3 OF THE SPEND LADDER: when naming is exhausted and resolution is
    bought, the cells left say WHAT IS NOT THERE.

    A calm board is not an empty screen — it is a board with little to report,
    and the difference has to be stated. Every clause is a fact about the world
    (`nothing late`), never about the reader and never a compliment."""
    n_p = len(lanes)
    open_n = sum(len(ln.open) for ln in lanes)
    late = sum(len(ln.late) for ln in lanes)
    week = sum(1 for ln in lanes for t in ln.open
               if (d := parse_iso(t.due_date)) and 0 <= (d - today).days <= 7)
    parts = [f"{n_p} project{'s' if n_p != 1 else ''}",
             f"{open_n} open" if open_n else "nothing open",
             f"{late} late" if late else "nothing late",
             f"{week} due this week" if week else "nothing due this week"]
    body = " · ".join(parts)
    if vis(body) + 4 > inner:
        return ""
    pad = (inner - vis(body) - 4) // 2
    return (" " * pad + c("· ", "frame") + c(body, "mut") + c(" ·", "frame"))


def render_swimlanes(board, show_archived, selected_id, today=None,
                     width=68, height=0, line_map=None, tick=0,
                     presentation="waves", hit_map=None) -> Text:
    """Lanes: projects RANKED by pressure on one shared axis of days. The one
    that needs you now gets a drawn field; the rest get a row each; the ones
    with nothing open rest at the bottom. Nothing is ever dropped in silence —
    what does not fit is counted.

    Presentations:
      * "waves" — the classic stacked lanes (default).
      * "grid"  — 2×3 panel grid with mercury spine + sediment bar.
    """
    today = today or date.today()
    if presentation == "grid":
        return _grid_render(board, show_archived, selected_id, today,
                            width, height, line_map=line_map, hit_map=hit_map)
    w = _clamp_width(width)
    inner = w
    h = height or 24
    lanes, geo, titles, prof, wrows = swimlane_plan(
        board, show_archived, today, w, h)

    tasks = board.visible_tasks(show_archived)
    # the same law the lanes obey: archived work is not open and is never due,
    # so pressing `v` may not change what the header says is still to do
    live = [t for t in tasks if not t.archived]
    open_n = sum(1 for t in live if not board.is_done(t))
    due_n = sum(1 for t in live if urgency(t, today, board) in ("overdue", "today"))
    right = c(f"{open_n} open · ", "mut") + c(f"{due_n} due", "over", bold=True)
    lines = [_head(board, c("◆ TASKBOARD", "bright", bold=True), right, w)]

    if not lanes:
        lines.append(line(c(fit("  (no projects — press 'Q' to add one)", inner), "dim")))
        lines.append(line(_pad(_scale_row(geo, inner), inner)))
        lines.append(bottom(None, w))
        return to_text(lines, height, w, pinned=1)

    active = [ln for ln in lanes if not ln.resting]
    resting = [ln for ln in lanes if ln.resting]
    stack = active[1:]

    blocks: list[list[Row]] = []
    if active:
        blocks.append(lead_band(active[0], geo, today, inner, prof, tick, board))
    blocks += [stack_block(ln, geo, board, today, inner, titles, wrows,
                           selected_id, tick)
               for ln in stack]
    blocks += [[resting_row(ln, geo, inner)] for ln in resting]

    body: list[Row] = []
    shed = 0
    for i, blk in enumerate(blocks):
        if len(body) + len(blk) > max(0, h - 2):
            shed = len(blocks) - i
            break
        body += blk

    for markup, tid in body:
        lines.append(line(_pad(markup, inner)))
        if tid is not None:
            y_row = len(lines) - 1
            if line_map is not None:
                line_map[tid] = y_row
            if hit_map is not None:
                _add_hit(hit_map, y_row, 0, inner, "task", tid)

    # the ladder's third step, and only when the first two are exhausted:
    # nothing was shed, and there are cells the body did not want
    if not shed and h - len(lines) - 2 >= 0:
        absence = absence_line(lanes, today, inner)
        if absence:
            lines.append(line(_pad(absence, inner)))
    scale = (_scale_with_note(geo, inner, f"+{shed} not shown") if shed
             else _scale_row(geo, inner))
    lines.append(line(_pad(scale, inner)))
    lines.append(bottom(None, w))
    return to_text(lines, height, w, pinned=1)


def _scale_with_note(geo: FieldGeo, inner: int, note: str,
                     months: dict[int, str] | None = None) -> str:
    """The axis, plus what the height could not show. A view that drops rows in
    silence is lying about how much work there is.

    The month tone survives the truncation: the mask is by column, so cutting the
    tail drops trailing columns without recolouring what is left."""
    body, month_cols = _scale_cells(geo, months)
    keep = max(0, inner - vis(note) - 1)
    full = ([" "] * geo.label_w + body
            + [" "] * max(0, inner - geo.label_w - geo.field_w))
    full = (full + [" "] * keep)[:keep]
    base = _tone_runs(full, {i + geo.label_w for i in month_cols})
    return base + " " * max(0, inner - keep - vis(note)) + c(note, "mut")


# ---------------------------------------------------------------------------
# view: AGENDA  (grouped by urgency)
# ---------------------------------------------------------------------------
AGENDA_GROUPS = [("OVERDUE", "overdue", "over"), ("TODAY", "today", "soon"),
                 ("THIS WEEK", "week", "mut"), ("LATER", "later", "later"),
                 ("NO DATE", "none", "dim")]


def agenda_bucket(task: Task, today: date) -> str:
    d = parse_iso(task.due_date)
    if d is None:
        return "none"
    delta = (d - today).days
    if delta < 0:
        return "overdue"
    if delta == 0:
        return "today"
    if delta <= 7:
        return "week"
    return "later"


def render_agenda(board, show_archived, selected_id, today=None,
                  width=68, height=0, line_map=None) -> Text:
    """A due dot-plot: every task with a due date is a ● on ONE shared day-axis
    (1 cell = 1 day) with a full-height teal today rule ┃. Distance from the rule
    is urgency; a vertical stack of dots at one column is a crunch day. Rows are
    sorted by due, so no OVERDUE/TODAY/THIS-WEEK sub-headers are needed. Tasks
    with no due date collect under a 'no date' group at the bottom."""
    today = today or date.today()
    w = _clamp_width(width)
    inner = w

    tasks = board.visible_tasks(show_archived)
    # archived work is never overdue and never due today: nothing is expected of
    # it, so pressing `v` may not change what this header says is wrong
    judged = [t for t in tasks if not t.archived]
    overdue_n = sum(1 for t in judged if agenda_bucket(t, today) == "overdue")
    today_n = sum(1 for t in judged if agenda_bucket(t, today) == "today")
    right = (c(f"▲ {overdue_n} overdue", "over", bold=True) + c(" · ", "mut")
             + c(f"{today_n} today", "soon"))
    lines = [_head(board, c("AGENDA", "bright", bold=True), right, w)]

    dated = sort_by_due([t for t in tasks if parse_iso(t.due_date) is not None])
    undated = [t for t in tasks if parse_iso(t.due_date) is None]

    # geometry: a row is chip(2) title(TW) proj(8) state(1) axis(AX) due(6) with
    # single-space gaps (21 fixed cells); TW + AX share the rest. Below ~budget 20
    # there is no room for a usable axis, so fall back to a compact chip+title row.
    PROJ_W, DUE_W = 8, 6
    budget = inner - 21
    axis_w = max(12, min(44, (budget * 6) // 10)) if budget >= 20 else 0
    title_w = budget - axis_w
    compact = axis_w < 12 or title_w < 8
    today_col = max(1, min(axis_w - 2, round((axis_w - 1) * 14 / 43))) if not compact else 0

    def cells_markup(cells: list[tuple[str, str | None]]) -> str:
        """Merge a per-cell [(char, color-key|None), ...] list into markup,
        coalescing runs of the same colour. Visible width == len(cells)."""
        sentinel = object()
        out: list[str] = []
        run: list[str] = []
        key: object = sentinel
        for ch, k in cells:
            if k == key:
                run.append(ch)
            else:
                if run:
                    s = escape("".join(run))
                    out.append(s if key is None else c(s, key))  # type: ignore[arg-type]
                run, key = [ch], k
        if run:
            s = escape("".join(run))
            out.append(s if key is None else c(s, key))  # type: ignore[arg-type]
        return "".join(out)

    _DOT_KEY = {"overdue": "over", "today": "soon", "week": "hd",
                "later": "hd", "done": "done"}

    def axis_markup(t: Task, has_due: bool) -> str:
        cells: list[tuple[str, str | None]] = [(" ", None)] * axis_w
        cells[today_col] = ("┃", "accent")           # teal rule, every row, one column
        if has_due:
            delta = (parse_iso(t.due_date) - today).days
            col = today_col + delta
            clamp_l, clamp_r = col < 0, col > axis_w - 1
            col = max(0, min(axis_w - 1, col))
            lo, hi = (col, today_col) if col < today_col else (today_col, col)
            for i in range(lo + 1, hi):               # thin tail rule->dot (not the rule)
                if cells[i][0] == " ":
                    cells[i] = ("─", "dim")
            if t.milestone:
                glyph, key, _chip = milestone_mark(t, board, today)
            else:
                glyph = "◂" if clamp_l else "▸" if clamp_r else "●"
                key = _DOT_KEY[urgency(t, today, board)]
            cells[col] = (glyph, key)
        return cells_markup(cells)

    def due_tok(t: Task) -> tuple[str, str]:
        if t.archived:
            return "archived", "ash"      # spent: it reports no distance to a date
        if board.is_done(t):
            return "done", "done"
        txt, col = reldue_token(t, today, board)
        return (txt, col) if txt else ("—", "dim")

    def row_markup(t: Task, has_due: bool) -> str:
        sel = t.id == selected_id
        pcol = project_color(board, t)
        dtxt, dcol = due_tok(t)
        if compact:                                   # narrow: chip + title + due
            return (c("▊", pcol) + " " + title_markup(t, inner - 9, sel) + " "
                    + c(fit(dtxt, DUE_W, "right"), dcol))
        p_obj = board.project_by_id(t.project_id)
        pname = p_obj.name if p_obj else "Inbox"
        sg, sgcol = status_glyph(board, t)
        return (c("▊", pcol) + " " + title_markup(t, title_w, sel) + " "
                + c(escape(fit(pname, PROJ_W)), "dim") + " "
                + c(sg, sgcol) + " " + axis_markup(t, has_due) + " "
                + c(fit(dtxt, DUE_W, "right"), dcol))

    if not compact and (dated or undated):            # a small date scale over the axis
        scale: list[tuple[str, str | None]] = [(" ", None)] * axis_w

        def put(idx: int, text: str, k: str) -> None:
            for j, ch in enumerate(text):
                if 0 <= idx + j < axis_w:
                    scale[idx + j] = (ch, k)

        put(0, f"-{today_col}d", "mut")
        rlbl = f"+{axis_w - 1 - today_col}d"
        put(axis_w - len(rlbl), rlbl, "mut")
        if axis_w >= 24:
            put(max(0, today_col - 2), "today", "accent")
        lines.append(line(" " * (title_w + 14) + cells_markup(scale) + " " * 7))

    for t in dated:
        lines.append(line(row_markup(t, True)))
        if line_map is not None:
            line_map[t.id] = len(lines) - 1

    if undated:
        label = " no date "
        lines.append(line(c(label, "dim")
                          + c("─" * max(0, inner - vis(label)), "frame")))
        for t in undated:
            lines.append(line(row_markup(t, False)))
            if line_map is not None:
                line_map[t.id] = len(lines) - 1

    if not dated and not undated:
        lines.append(line(c(fit("  (nothing scheduled — press 'a' to add a task)", inner), "dim")))
    lines.append(bottom(None, w))
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# view: GANTT  (the whole board on a fitted window; a date ruler on top)
# ---------------------------------------------------------------------------

# --------------------------------------------------------------------------- #
# the GANTT FIELD's texture — shade, not scatter
# --------------------------------------------------------------------------- #
# The field used braille for its bars: reach 8/8 `⣿`, progress 4/8 `⣤`, a task
# 2/8 `⣀`. Braille buys SUB-CELL RESOLUTION, and a curve needs it — which is why
# the lanes wave keeps it. A gantt bar is a SPAN: it has a start, an end, and
# nothing in between to resolve. So the field was paying braille's scatter and
# buying nothing with it, and the row that pays most is the task row, the most
# numerous one on screen: 2 dots of 8 read as a dotted line, not as duration.
#
# Shade blocks cover the whole cell, so a bar reads as one continuous run, and
# they keep the three-weight hierarchy the design encodes (reach > progress >
# task) as three densities instead of three dot-counts. Vocabulary borrowed from
# s19_app's bands (`█` filled / `░` gap / the ▁▂▃▄▅▆▇█ ramp).
#
# `FIELD_REACH` was `█`, and a full block is what the operator saw as "bloques muy
# grandes": a long project span drew as an unbroken slab that shouted over every
# task bar under it and left no room for the guide to show through. The approved
# prototype (`_prototypes/proto.py:345`) draws the project's reach as a THIN RULE
# in the project's own hue. The three-weight hierarchy is intact — reach still
# outranks progress outranks task — the top weight just stopped shouting, and a
# rule lets the week guide read THROUGH the span instead of being buried by it.
#
# 2026-08-07 — THE SHADED BAND IS GONE AND THE WEIGHTS DROPPED AGAIN. The
# operator, seeing the `━`/`▓▓▓▌` pair shipped above: "las barras de tiempo
# mejoraron pero siguen siendo muy grandes... en vez del cuadro sombreado, opta
# por lo que se prototipó, una línea y el círculo". Approved from a rendered
# prototype (`_prototypes/gantt_line_circle.py`, variant A′).
#
# `FIELD_PROGRESS` no longer draws a second row under each project: progress is
# now ONE CELL, `PROGRESS_DOT`, riding on the span itself. The constant stays as
# the name of the weight the hierarchy test keeps distinct (2026-10-02: the
# half-cell `FIELD_HALF` went with the 2-day axis that needed it).
#
# THE TWO RULES MUST NOT BE THE SAME RULE. Both were `─` for one commit and
# `test_the_project_reach_is_a_rule_not_a_slab` caught it immediately — "two
# weights collapsed into one". The hierarchy reach > task is load-bearing: a
# project's span has to out-rank the task bars living under it. Solid `─` for
# the span, dashed `╌` for a task, so the rank survives the loss of shading.
#
# Splitting them also paid for itself in the census: `─` is in `_census`'s
# frame set and a task reach is most of the field's cells, so moving tasks off
# it took chrome 5.0 -> 3.1 and `marked` 67.8 -> 69.8, back over its floor,
# with no amendment to the law at all.
FIELD_REACH = "─"     # a project's span            (was ⣿, █, then ━)
FIELD_PROGRESS = "▓"  # how far the work actually got (was ⣤)
FIELD_TASK = "╌"      # a task's reach              (was ⣀, ▒, briefly ─)

# WHERE THE WORK ACTUALLY IS, in one cell instead of a whole row. The gap
# between this and the project's `◆` is the slip, read as a LENGTH — which is
# what the two-row design existed to show, and it shows it in half the rows.
PROGRESS_DOT = "●"

# AND IT BREATHES, BUT ONLY WHEN IT HAS SOMETHING TO SAY.
#
# The gantt was already not still: the flow packet crosses a task's reach one
# cell per tick. A second motion therefore has to earn its place, and an
# ambient that ran on every project would be five circles competing with nine
# packets while carrying no information at all.
#
# So the pulse is RATIONED the way this codebase rations red: a circle breathes
# only where the work sits LEFT of where the calendar says it should be. Motion
# then means "this one is slipping", and a board with nothing behind it is
# completely still.
#
# Four phases on the app's one shared clock, same as `RULE_PHASES`: `●◉◎◉` is a
# breath rather than a blink — weight rises and falls and the cycle closes — and
# 4 x TICK_SECONDS clears the >= 2 s floor below which an ambient reads as a
# fault flashing. Glyph only; the hue never moves.
PULSE_PHASES = ("●", "◉", "◎", "◉")

# THE WEEK GUIDE: the thing the operator said was missing — "no hay gauges de
# semana y mes", a bar measured against nothing.
#
# The prototype rules weeks with `│`. Copying that glyph literally is MEASURED to
# be wrong here: `│` is in the census FRAME set (`tests/test_gantt.py:192`), the
# gantt's chrome is 0.0 % today because the frame was deliberately removed, and
# ~22 guides x ~25 rows would put it near 17 % against a `< 10 %` law. `┆` is a
# dashed vertical that is not a frame character, is quieter than the today rule
# `╎` (which must stay the loudest vertical), and no other view's legend uses it.
#
# It is painted in THE LATTICE'S OWN TONE — the glyph changes, the colour does
# not. That is what keeps it ground rather than data, and it is also why it costs
# ZERO extra runs: `collapse_runs` coalesces by style, not by character.
FIELD_WEEK = "┆"      # the Monday column, drawn in the lattice's tone

# The tip that says WHICH PHASE the task is in, in the field's own alphabet.
# `phase_glyph` keeps encoding phase as a CLIMBING DOT — it is still right for
# the lanes, where one cell must carry a SET of phases and dots can be OR'd
# together. A gantt bar carries exactly one, and a braille dot at the end of a
# shaded run reads as the bar fading out rather than as its tip. Same meaning,
# rising fill instead of climbing dot, so the tip belongs to the bar it ends.
# The floor is 3/8, not 1/8: a tip lighter than the bar it ends reads as the
# bar fading out, which is the exact complaint this whole change answers. The
# ceiling stops below `█` so the tip can never be mistaken for a reach cell.
#
# 2026-08-07 — the rising-fill BLOCKS became rising-fill CIRCLES. The bar they
# end is a rule now, not a shaded run, so a block tip reads as a lump on a
# wire; a filling circle is the same "how far through its phases" reading in
# the same one cell, and it rhymes with the project's own `PROGRESS_DOT`
# instead of shouting over it. Order still climbs, so the floor/ceiling
# argument above survives the change of alphabet.
FIELD_PHASE_TIP = ("○", "◔", "◑", "◕")


def gantt_tasks(board: Board, tasks: list[Task], project_id: str | None) -> list[Task]:
    """One project's tasks in the order the gantt lists them: WORK STILL OPEN
    FIRST, finished work at the tail, each group by due date (soonest first,
    undated last).

    Was: raw board order, so a task finished in May sat between two live ones.
    The renderer and `nav_model` both call this, so the cursor cannot walk an
    order the screen does not show."""
    rows = [t for t in tasks if t.project_id == project_id]
    return (sort_by_due([t for t in rows if not board.is_done(t)])
            + sort_by_due([t for t in rows if board.is_done(t)]))


def _flowing(board: Board, task: Task) -> bool:
    """A task is "in progress" — worth animating a flow packet on — when it
    has left the first phase, is not done, is not blocked and waits on no open
    task (D-519: before the links had a meaning of their own, a waiting task
    was always blocked, so its stillness is unchanged)."""
    # and NOT archived: a bar that animates is claiming to be work in motion,
    # which is the one thing put-away work is not
    return (not board.is_done(task) and not task.blocked and not task.archived
            and board.phase_index(task) > 0 and not open_predecessors(board, task))


def _behind(c0: int, c1: int, today_cell: int, progress: float) -> bool:
    """Is the work LEFT of where the calendar says it should be?

    Compared in the span's own coordinates rather than in days, so it answers
    the question the reader is actually asking of THIS row: the dot is behind
    when it sits left of the today rule crossing the same span.

    A project whose span has not started, or has already ended, is never
    behind: `elapsed` clamps to [0, 1] and a zero-length span short-circuits,
    so neither can produce a pulse from arithmetic alone.

    The 0.02 margin is not decoration. Progress and elapsed are both quantised
    to whole cells, so a project exactly on schedule lands within a cell of
    itself and would otherwise flicker in and out of "behind" as the day moves
    — motion that means nothing, which is the one thing the ration exists to
    prevent."""
    if c1 <= c0:
        return False
    elapsed = max(0.0, min(1.0, (today_cell - c0) / (c1 - c0)))
    return progress < elapsed - 0.02


def _progress_glyph(c0: int, c1: int, today_cell: int, progress: float,
                    tick: int) -> str:
    """`PROGRESS_DOT` at rest; a phase of the breath when the work is behind."""
    if not _behind(c0, c1, today_cell, progress):
        return PROGRESS_DOT
    return PULSE_PHASES[tick % len(PULSE_PHASES)]


def _priority_hue(priority: str) -> str:
    """Hue for a task bar in the gantt: priority is the primary semantic channel."""
    return {"high": "rose", "normal": "sky", "low": "mut"}.get(priority, "sky")


GANTT_SCALES = (0.5, 1, 2, 3, 7)        # days per cell; the smallest that fits wins
GANTT_MARGIN = 2                         # days of air either side of the open work
GANTT_RULER_ROWS = 2                     # month row + day row, pinned under the header
CRITICAL_REACH = "━"                     # the critical chain: structure, not hue
# Weekends, shaded at a day per cell or finer (answer D5; the round-5 frames).
# The prototype's #161d27 quantises to the field's own 256-colour index (16), so
# it vanished on a 256-colour terminal; #1a1d22 keeps its luminance and lands on
# index 234 (measured, batch 2026-10-02-batch-02 P-4 / D-205).
WEEKEND_BG = HEX["weekend"]
ECHO_OPEN, ECHO_FILL, ECHO_CLOSE = "⟦", "━", "⟧"


class GanttAxis:
    """A day axis of `k` days per cell from `start`, `w` cells wide.

    The shipped axis was two days per cell with today pinned at 30 % of the
    field, whatever the board held. A fitted window needs a variable `k`, so
    the cell arithmetic lives here instead of in `day_col`."""

    def __init__(self, start: date, k: float, w: int, today: date):
        self.start, self.k, self.w, self.today = start, k, w, today
        self.tc = self.cell(today)

    def cell(self, d: date) -> int:
        return math.floor((d - self.start).days / self.k)

    def end_cell(self, d: date) -> int:
        """The LAST cell a day occupies — a day is two cells at k = 0.5."""
        return self.cell(d) + max(0, int(round(1 / self.k)) - 1)

    def day(self, x: int) -> date:
        return self.start + timedelta(days=math.floor(x * self.k))

    def days_in(self, x: int) -> list[date]:
        a = self.day(x)
        return [a + timedelta(days=i) for i in range(max(1, (self.day(x + 1) - a).days))]

    def window_days(self) -> list[date]:
        """Every day whose cell is inside the field, in order."""
        out, d = [], self.start
        while self.cell(d) < self.w:
            if self.cell(d) >= 0:
                out.append(d)
            d += timedelta(days=1)
        return out

    def weekends(self, cal: Calendar | None = None) -> frozenset[int]:
        """The field cells whose days are all non-working, while a cell is at
        most a day (k <= 1); none at coarser scales, where a cell mixes working
        and non-working days. With `cal`, a non-working day is any the calendar
        names — a holiday shades like a weekend (LLR-5134.1); without it, only
        Saturday and Sunday (the presentation seats keep today's output)."""
        if self.k > 1:
            return frozenset()

        def off(d: date) -> bool:
            return not cal.is_workday(d) if cal is not None else d.weekday() >= 5

        return frozenset(x for x in range(self.w)
                         if all(off(d) for d in self.days_in(x)))

    def guides(self) -> frozenset[int]:
        """The calendar ruled through the ground: Mondays while a week is at
        least a few cells wide (k <= 2), the 1st of each month above that.
        Never on the today column, which the today rule owns."""
        out = set()
        for x in range(self.w):
            if x == self.tc:
                continue
            ds = self.days_in(x)
            if self.k <= 2:
                if any(d.weekday() == 0 and self.cell(d) == x for d in ds):
                    out.add(x)
            elif any(d.day == 1 for d in ds):
                out.add(x)
        return frozenset(out)


def gantt_axis(field_w: int, today: date, lo: date, hi: date, ctx: date) -> GanttAxis:
    """THE FITTED WINDOW: the smallest days-per-cell that holds [lo, hi]; the
    cells left over buy PAST context back to `ctx` (where the open work began),
    never more than that, and the rest is left on the right. A week-per-cell
    window starts on a Monday so its guides fall on whole weeks."""
    w = max(1, field_w)
    need = (hi - lo).days + 1
    k = next((s for s in GANTT_SCALES if need <= w * s), GANTT_SCALES[-1])
    spare = int(w * k) - need
    start = lo - timedelta(days=max(0, min(spare, (lo - ctx).days)))
    if k == 7:
        start -= timedelta(days=start.weekday())
        if math.floor((hi - start).days / k) >= w:     # the Monday shift spent
            start = lo - timedelta(days=lo.weekday())  # the context: give it back
        if math.floor((hi - start).days / k) >= w:     # and if even lo's Monday
            start = lo                                 # cannot hold hi, keep lo
    return GanttAxis(start, k, w, today)


def gantt_columns(width: int) -> tuple[int, int, int]:
    """(label_w, chip_w, field_w): label + gutter(1) + field + space + chip == width."""
    if width >= 100:
        label_w, chip_w = 30, 7
    elif width >= 60:
        label_w, chip_w = 20, 6
    else:
        label_w, chip_w = max(6, width // 3), (6 if width >= 40 else 0)
    field_w = width - label_w - 1 - (chip_w + 1 if chip_w else 0)
    return label_w, chip_w, max(1, field_w)


class GanttGroup(NamedTuple):
    project: object | None          # None = the Inbox
    open: list[Task]
    rest: list[Task]
    late: int
    unfolded: bool
    # what the group DRAWS (LLR-602.1): its open work and, while it has any, its
    # reached milestones, merged by due; with `done_rows` the board's gantt also
    # keeps its done work visible, quietly, at the tail (2026-10-26). `open` and
    # `rest` keep their counts.
    rows: tuple = ()
    # the group's drawn milestones in walk order (SEAM-1); set only under
    # `done_rows` (the board gantt), else `()`.
    lane: tuple = ()


# The Inbox's key as a gantt group, beside the project ids (None means "no
# previous group"): the two must never collide (batch 2026-10-02-batch-02, qa N-1).
INBOX_GROUP = ""


def group_key(project) -> str:
    """A gantt group's key: its project's id, or the Inbox's."""
    return project.id if project is not None else INBOX_GROUP


def gantt_group_key(board: Board, t: Task) -> str:
    """The gantt group a task is drawn in: its project's id, or the Inbox."""
    return group_key(board.project_by_id(t.project_id))


def _gantt_open(board: Board, t: Task) -> bool:
    return not board.is_done(t) and not t.archived


def milestone_walk_key(t: Task) -> tuple:
    """The board and the presentation's ONE walk order for milestones (SEAM-1):
    by due, undated last, then title, then id — lifted unchanged from
    `gantt_plan`'s nested `walk_key` so the board gantt and `R` share it."""
    d = parse_iso(t.due_date)
    return (d is None, d or date.max, t.title, t.id)


def gantt_plan(board: Board, show_archived: bool, selected_id: str | None,
               today: date, body_rows: int,
               focus: str | None = None, previous: str | None = None,
               pinned: str | None = None, done_rows: bool = False) -> list[GanttGroup]:
    """THE ONE SEAT for what the gantt draws and in what order — the renderer
    and `nav_model` both read it, so the cursor cannot walk an order the screen
    does not show (F-3).

    Every group gets its span row. The selected task's group unfolds first;
    the others unfold most-URGENT first — open tasks due today or earlier, then
    the most due today, then the earliest open due (batch 2026-10-02-batch-02,
    HLR-208: due today counts) — while ALL of a group's open rows still fit.
    `previous` is the group the selection was in before its current one: it is
    offered rows right after the selected group, so walking into the next
    project does not fold the one just left (answer UXV-2, HLR-207).

    Folding and pressure count OPEN work only, but what a group DRAWS is its
    open rows (its reached milestones merged by due while it has open work,
    D-606) and, when `done_rows` — only the board's gantt view sets it — its
    DONE, NOT-archived, non-milestone tasks at the tail, sorted by due: a done
    task stays visible until it is archived (the operator, 2026-10-26). Archived
    work never draws a row: it is only counted in the `✓n` on its span row."""
    if done_rows and _hidden_class_ids(board):
        board = _hide(board)          # N-5: THE ONE SEAT of the class filter (R-4)
    tasks = board.visible_tasks(show_archived)
    raw: list[tuple[object | None, list[Task], list[Task]]] = []
    for p in board.visible_projects(show_archived):
        if focus and p.id != focus:
            continue
        own = gantt_tasks(board, tasks, p.id)
        raw.append((p, [t for t in own if _gantt_open(board, t)],
                    [t for t in own if not _gantt_open(board, t)]))
    loose = [t for t in tasks if board.project_by_id(t.project_id) is None]
    if loose and not focus:
        raw.append((None, sort_by_due([t for t in loose if _gantt_open(board, t)]),
                    [t for t in loose if not _gantt_open(board, t)]))

    def late_n(ts):
        return sum(1 for t in ts if (d := parse_iso(t.due_date)) and d < today)

    def done_tail(r: list[Task]) -> list[Task]:
        # the operator, 2026-10-26: "en el GANTT no quiero que desaparezca...
        # sólo deberían dejar de ser visibles si están archivadas"
        return (sort_by_due([t for t in r if not t.milestone
                             and board.is_done(t) and not t.archived])
                if done_rows else [])

    # a reached milestone is a row among its group's open rows, by date, while the
    # group has open work (D-606, M-1: "◆✓ reached"); done work follows at the
    # tail, so a group of only-done work still shows it (2026-10-26)
    rows = [tuple((sort_by_due(o + [t for t in r if t.milestone and board.is_done(t)
                                    and not t.archived]) if o else [])
                  + done_tail(r))
            for _p, o, r in raw]

    def lane_anchor(ms: list[Task]) -> Task | None:
        """The anchor (LLR-4604.2): first in walk order open with a due on or
        after today, else the first open one, else the first."""
        if not ms:
            return None
        opn = [t for t in ms if not board.is_done(t)]
        fut = [t for t in opn if (d := parse_iso(t.due_date)) and d >= today]
        return (fut or opn or ms)[0]

    lanes: list[tuple[Task, ...]] = []
    if done_rows:
        # the shared row (SEAM-1, SEAM-2): milestones leave `rows` for `lane` in
        # walk order; the stop is the selected member, else the anchor; with no
        # member, no stop. The fold budget below counts `len(rows)`, so the row
        # costs 1.
        new_rows = []
        for g_rows in rows:
            ms = tuple(sorted((t for t in g_rows if t.milestone), key=milestone_walk_key))
            rest = tuple(t for t in g_rows if not t.milestone)
            stop = next((t for t in ms if t.id == selected_id), None)
            if stop is None:
                stop = lane_anchor(list(ms))
            lanes.append(ms)
            new_rows.append((stop,) + rest if stop is not None else rest)
        rows = new_rows
    else:
        lanes = [() for _ in rows]

    sel = board.task_by_id(selected_id) if selected_id else None
    sel_i = next((i for i, (p, o, r) in enumerate(raw)
                  if sel is not None and sel in o + r), None)
    left = body_rows - len(raw)
    unfold = [False] * len(raw)
    if sel_i is not None:
        unfold[sel_i] = True
        left -= len(rows[sel_i])
    # `pinned` (the gantt link mode's waiter, D-528) unfolds like the selection:
    # the link is drawn between two rows, so neither may fold. None elsewhere.
    pin_i = next((i for i, (p, o, r) in enumerate(raw)
                  if pinned is not None and group_key(p) == pinned), None)
    if pin_i is not None and pin_i != sel_i:
        unfold[pin_i] = True
        left -= len(rows[pin_i])

    def pressure(i):
        ts = raw[i][1]
        dues = [d for t in ts if (d := parse_iso(t.due_date))]
        urgent = sum(1 for d in dues if d <= today)
        due_today = sum(1 for d in dues if d == today)
        return (previous is None or group_key(raw[i][0]) != previous,
                -urgent, -due_today, min(dues or [date.max]))

    for i in sorted((i for i in range(len(raw)) if i not in (sel_i, pin_i)), key=pressure):
        n = len(rows[i])
        if n and n <= left:
            unfold[i] = True
            left -= n
    return [GanttGroup(p, o, r, late_n(o), unfold[i], rows[i], lanes[i])
            for i, (p, o, r) in enumerate(raw)]


def gantt_lane(board: Board, show_archived: bool, selected_id: str | None,
               today: date, focus: str | None = None) -> tuple[Task, ...]:
    """The lane of drawn milestones (walk order) that holds `selected_id`, over
    the hidden-class-filtered board (N-5: the filter is inside `gantt_plan`,
    none here); `()` when the selection is None or not on a milestone row
    (SEAM-3). S passes `_view_board()`, so the `/` query is already applied."""
    if selected_id is None:
        return ()
    groups = gantt_plan(board, show_archived, selected_id, today, 10 ** 6, focus,
                        done_rows=True)
    for g in groups:
        if g.lane and any(t.id == selected_id for t in g.lane):
            return g.lane
    return ()


def gantt_window(groups: list[GanttGroup], today: date
                 ) -> tuple[date, date, date]:
    """(lo, hi, ctx): the open work's dues and its projects' committed dues,
    today always inside, two days of air either side; ctx is where the open
    work STARTED, which the spare cells may spend as past context."""
    open_t = [t for g in groups for t in g.open]
    dues = [d for t in open_t if (d := parse_iso(t.due_date))]
    starts = [d for t in open_t if (d := parse_iso(t.start_date))]
    pdues = [d for g in groups if g.project is not None and g.open
             and (d := parse_iso(g.project.due_date))]
    margin = timedelta(days=GANTT_MARGIN)
    lo = min(dues + [today]) - margin
    hi = max(dues + pdues + [today]) + margin
    return lo, hi, min(starts + [lo])


def gantt_due_chip(due_iso: str | None, today: date, width: int, board: Board | None = None,
                   task: Task | None = None, *, project_id: str | None = None) -> str:
    """One right-aligned due chip, exactly `width` cells: `▲3d` past due,
    `today`, `Oct 6`, or `no due`. Only open work is ever chipped. The late
    `▲Nd` counts in the board's unit; a project's due passes `project_id`
    (R-E3-6), a task's passes the task."""
    if width <= 0:
        return ""
    d = parse_iso(due_iso)
    if d is None:
        lab, tone = "no due", "dim"
    elif d < today:
        lab, tone = f"▲{-counter_days(today, d, board, task, project_id=project_id)}{_counter_unit(board)}", "over"
    elif d == today:
        lab, tone = "today", "soon"
    else:
        lab, tone = f"{d:%b} {d.day}", "mut"
    return c(fit(lab, width, "right"), tone)


def gantt_dep_mark(task: Task, board: Board, chain: set[str]) -> str:
    """The dependency mark, in its own one-cell gutter so it never covers a
    label or a bar: a task that waits on an OPEN predecessor (archived ones are
    closed — LLR-501.3). `over` when a predecessor's due overlaps its plan by a
    day or more (the one measure, D-503: a start ON the due day conflicts); bold
    bright on the critical chain (structure, not hue); muted otherwise; blank
    when nothing open is waited on."""
    if not open_predecessors(board, task):
        return " "
    if link_conflicts(board, task):
        return c("↳", "over")
    if task.id in chain:
        return c("↳", "bright", bold=True)
    return c("↳", "mut")


def milestone_tone(task: Task, board: Board, today: date) -> str:
    """A milestone's tone (LLR-602.2): the reached grey once reached, over late,
    else its project's hue (dim in the Inbox) — identity, not urgency, until it is
    late."""
    if board.is_done(task):
        return "reached"
    d = parse_iso(task.due_date)
    if d is not None and d < today:
        return "over"
    return project_color(board, task)


#: the reached-state map shape → hollow glyph (the round's, proto.py:83).
HOLLOW = {"◆": "◇", "▲": "△", "●": "○", "■": "□", "★": "☆", "▼": "▽",
          "⬟": "⬠", "⬢": "⬡", "✦": "✧", "⚑": "⚐"}
#: every glyph a milestone mark can wear: the unclassified diamond and its
#: hollow twin, the manager's shapes and theirs (`●` is excluded — MM-D5 — so
#: its hollow twin `○`, a bar's phase tip, is no mark: the cursor recolor in
#: the presentation matches a mark by these, never by colour).
MARK_GLYPHS = frozenset(["◆", "◇", "▲", "△", "■", "□", "⬢", "⬡", "★", "☆",
                         "⬟", "⬠", "▼", "▽", "✦", "✧", "⚑", "⚐"])


def milestone_mark(task: Task, board: Board, today: date) -> tuple[str, str, str]:
    """THE seat every milestone mark renders through (LLR-2604.1, MM-D1,
    variant B): the class's shape and colour say the class — an unset or
    unknown id keeps `◆` in the neutral `mut`; when late, the caller's date
    renders `over` and `late_chip` is `▲Nd`; when reached, the glyph is hollow
    (`HOLLOW`) and the chip carries `✓` in `reached`. A non-empty chip implies
    the date is `over` — one channel out of the seat, no site re-deriving
    lateness."""
    cls = (getattr(board, "marks", None) or {}).get(task.mark or "")
    glyph = cls.shape if cls is not None else "◆"
    style = cls.colour if cls is not None else "mut"
    if board.is_done(task):
        return HOLLOW.get(glyph, glyph), style, "✓"
    d = parse_iso(task.due_date)
    if d is not None and d < today:
        n = counter_days(today, d, board, task)
        return glyph, style, f"▲{-n}{_counter_unit(board)}"
    return glyph, style, ""


def render_marks(directory, sel: int, w: int, h: int,
                 counts: dict | None = None) -> Text:
    """The `#` manager's frame (LLR-2606.3, the ARQ's A-1 fold): one row per
    class — its shape in its colour, its name, the open/all milestone counts
    (`counts`, id → (open, all), every board of the registry read at open —
    the manager passes them; without them the row names the class alone), its
    hidden state dimmed with what hiding means — the chosen row marked `▶` and
    shaded, then the `◆ (no class)` row for the plain milestone and the key
    line. Every row exactly `w` cells of explicit-style `Text` pieces, the
    people view's pattern (`render_people_directory`). Pure: unwired until the
    manager ships (D-4's accepted cost)."""
    w = max(1, w)
    rows: list[Text] = []

    def row(cells: list[tuple[str, str]], on: bool = False) -> Text:
        r = Text(no_wrap=True)
        for text, style in cells:
            r.append(text, style=style)
        r.truncate(w, overflow="ellipsis", pad=True)
        if on:
            r.stylize("on #1d2a3a")
        return r

    def cells_len(cells: list[tuple[str, str]]) -> int:
        return sum(cell_len(t) for t, _ in cells)

    head = Text(no_wrap=True)
    head.append("% Milestone classes", style=f"b {HEX['accent']}")
    head.append("  · every board · marks.json", style=HEX["dim"])
    head.truncate(w, overflow="ellipsis", pad=True)
    rows.append(head)
    rows.append(Text(" " * w))

    ids = list(directory.marks)
    sel = max(0, min(sel, len(ids) - 1)) if ids else 0
    for j, cid in enumerate(ids):
        m = directory.marks[cid]
        on, off = j == sel, m.hidden
        dim = HEX["dim"]
        cells: list[tuple[str, str]] = [
            ("▶ " if on else "  ", HEX["accent"]),
            ("[ ] " if off else "[x] ", dim if off else HEX["green"]),
            (m.shape, dim if off else HEX[m.colour]),
            (f" {m.name}", dim if off else HEX["ink"]),
        ]
        tail: list[tuple[str, str]] = []
        if counts is not None:
            o, a = counts.get(cid, (0, 0))
            tail.append((f"  {o} open {a} in all", HEX["mut"]))
        if off:
            tail.append(("   hidden: gantt + present", HEX["amber"]))
        if counts is not None and cells_len(cells + tail) > w:
            # narrow: the counts give way first, then the name clips (TC-2606)
            tail = [c for c in tail if "open" not in c[0]]
        rows.append(row(cells + tail, on))

    if not ids:
        rows.append(row([("  No classes yet.", HEX["mut"])]))
        rows.append(row([("  n adds the first class.", HEX["dim"])]))
    plain = Text(no_wrap=True)
    plain.append("        ◆", style=HEX["mut"])
    plain.append(" (no class)   the plain milestone", style=HEX["dim"])
    plain.truncate(w, overflow="ellipsis", pad=True)
    rows.append(plain)

    pairs = [("↑↓", "move"), ("␣", "hide/show"), ("n", "new"), ("e", "edit"),
             ("esc", "close")]               # the keymap's key_line shape and
    words = len(pairs)                        # degradation (views cannot import
    while True:                               # keymap — keymap imports views)
        keys = Text(no_wrap=True)
        for i, (key, word) in enumerate(pairs):
            if i:
                keys.append("   ")
            keys.append(key, style=f"b {HEX['bright']}")
            if i < words:
                keys.append(f" {word}", style=HEX["mut"])
        if keys.cell_len <= w or not words:
            break
        words -= 1                            # narrow: the words go first, from the right
    key_row = Text(no_wrap=True)
    key_row.append_text(keys)
    key_row.truncate(w, overflow="ellipsis", pad=True)
    rows.append(Text(" " * w))
    rows.append(key_row)

    out = Text()
    for i, r in enumerate(rows[:max(1, h)]):
        if i:
            out.append("\n")
        out.append_text(r)
    return out


def _milestone_title(task: Task, board: Board, today: date, width: int,
                     selected: bool, arrow: bool = True) -> str:
    """`title_markup`, prefixed with a milestone's mark from the seat (LLR-2604.1)
    — marker only; the text keeps `width - 2` cells."""
    if not task.milestone:
        return title_markup(task, width, selected, arrow=arrow)
    glyph, style, _chip = milestone_mark(task, board, today)
    return (c(glyph, style) + " "
            + title_markup(task, max(0, width - 2), selected, arrow=arrow))


def gantt_milestone_cells(task: Task, board: Board, ax: GanttAxis, today: date
                          ) -> list[tuple[str, str]]:
    """A milestone's field (M-1): its mark on its date (`✓` reached after it)
    and the date beside it — after it, or before it when it does not fit —
    never a bar. Off the window: the edge glyph and the mark beside it. No
    due: nothing. The mark and the lateness channel come from the seat
    (`milestone_mark`): the glyph in its class colour, the date `over` when
    the seat's chip is `▲Nd` (one channel), `soon` on the due day."""
    cells = [(" ", "dim")] * ax.w
    d = parse_iso(task.due_date)
    if d is None or ax.w < 3:
        return cells
    glyph, style, chip = milestone_mark(task, board, today)
    marks = [(glyph, style)] + ([("✓", "reached")] if chip == "✓" else [])
    x = ax.cell(d)
    if x < 0:
        cells[0] = (OFF_LEFT, "mut")
        x = 1
    elif x >= ax.w:
        cells[-1] = (OFF_RIGHT, "mut")
        x = ax.w - 1 - len(marks)
    elif x + len(marks) > ax.w:
        marks = marks[:1]          # the last cell keeps its day; the chip says ✓ (G-2)
    x = max(0, min(x, ax.w - len(marks)))
    for i, m in enumerate(marks):
        cells[x + i] = m
    key = ("reached" if chip == "✓" else
           "over" if chip else "soon" if d == today else "mut")
    lab = _md(d)
    after, before = x + len(marks) + 1, x - 1 - len(lab)
    at = after if after + len(lab) <= ax.w else (before if before >= 0 else None)
    if at is not None:
        for i, ch in enumerate(lab):
            cells[at + i] = (ch, key) if ch != " " else (" ", "gap")
        cells[at - 1 if at == after else at + len(lab)] = (" ", "gap")   # `◆ Oct 10`
    return cells


def gantt_milestone_chip(task: Task, board: Board, today: date, width: int) -> str:
    """A milestone's chip (LLR-602.2): how far it is, not a date — `in Nd`,
    `today`, `▲Nd` late, `✓ done` reached, `no due`. The `in Nd`/`▲Nd` count
    in the board's unit, `today` when the count is 0 (R-E1-11)."""
    if width <= 0:
        return ""
    d = parse_iso(task.due_date)
    if board.is_done(task):
        lab, tone = "✓ done", "reached"
    elif d is None:
        lab, tone = "no due", "dim"
    else:
        n = counter_days(today, d, board, task)
        unit = _counter_unit(board)
        if n < 0:
            lab, tone = f"▲{-n}{unit}", "over"
        elif n == 0:
            lab, tone = "today", "soon"
        else:
            lab, tone = f"in {n}{unit}", "mut"
    return c(fit(lab, width, "right"), tone)


class _LaneMark(NamedTuple):
    """One occupied cell of the milestone row (`_lane_marks`)."""
    members: list[Task]
    cell: int
    start: int
    length: int
    seq: list[tuple[str, str]]
    left: bool
    right: bool


def _lane_marks(lane: tuple[Task, ...], selected_id: str | None, board: Board,
                ax: GanttAxis, today: date) -> list[_LaneMark]:
    """The milestone row's marks, one record per occupied cell in cell order:
    its members in walk order (the "share one cell" rule, R-6 F-1, an N-8
    collision joining the earlier bucket), its start, length, glyph run and
    edge flags. `gantt_milestone_row` draws them; `gantt_lane_label` counts
    its ` i/N` from the same buckets."""
    W = ax.w
    buckets: dict[int, list[Task]] = {}
    for t in lane:
        d = parse_iso(t.due_date)
        if d is None:
            continue
        x = ax.cell(d)
        buckets.setdefault(min(max(x, 0), W - 1), []).append(t)

    def flags(members: list[Task]) -> tuple[bool, bool]:
        left = any(ax.cell(parse_iso(t.due_date)) < 0 for t in members)
        right = any(ax.cell(parse_iso(t.due_date)) >= W for t in members)
        return left, right

    def geom(members: list[Task], cell: int):
        """(start, length, seq, left, right) for one bucket's mark."""
        left, right = flags(members)
        on = next((t for t in members if t.id == selected_id), None)
        lead = on or members[0]
        glyph, style, chip = milestone_mark(lead, board, today)
        tone = f"rev:{style}" if on else style
        if len(members) > 1:
            seq = [(glyph, tone),
                   (str(len(members)) if len(members) < 10 else "+",
                    "bright" if on else style)]
        elif chip == "✓":
            seq = [(glyph, tone), ("✓", "reached")]
        else:
            seq = [(glyph, tone)]
        length = len(seq)
        if left:
            start = 1
        elif right:
            start = W - 1 - length
        else:
            start = min(cell, W - length)
        return start, length, seq, left, right

    placed: list[_LaneMark] = []
    for cell in sorted(buckets):
        members = buckets[cell]
        start, length, seq, left, right = geom(members, cell)
        while placed:
            prev = placed[-1]
            if prev.start + prev.length > start:   # N-8: marks collide
                members = prev.members + members
                cell = prev.cell
                placed.pop()
                start, length, seq, left, right = geom(members, cell)
                continue
            break
        placed.append(_LaneMark(members, cell, start, length, seq, left, right))
    return placed


def gantt_milestone_row(lane: tuple[Task, ...], selected_id: str | None, board: Board,
                        ax: GanttAxis, today: date) -> list[tuple[str, str]]:
    """The milestone row's field (Inc MR-a): `ax.w` cells of (glyph, tone) for
    `_gantt_field` (SEAM-7).

    Pass 1 draws the marks, one per occupied cell (LLR-4602): a lone milestone
    its class glyph, a reached one alone `<hollow>✓`, two to nine sharing one
    cell `<glyph><N>` and ten or more `<glyph>+`; the glyph is the cell's
    lead's (its selected member, else its first in walk order). The selected
    mark's tone is `rev:<style>`; the count digit and `+` are `bright` beside
    it, else the class style (N-7). Off the window, `◂`/`▸` in the edge cell
    and the mark next inward; a two-cell mark whose cell is `w-1` starts at
    `w-2` (SEC-3), and a member whose cell falls inside an earlier mark's
    footprint joins that bucket (N-8). Pass 2 draws the selected member's
    title in `bright`, whole one blank cell after its mark else before, else
    cut on the roomier side when that side has 6 cells or more. Pass 3 draws
    the other marks' lead date `Mon D` (or its `▲Nd` in `over` when late),
    whole only. Every label follows the LABEL PATH (R-7): room in cells, `fit`
    on the PLAIN text, `_literal` once whole, then one run in the first cell
    and `""` in the cells it covers."""
    W = ax.w
    cells: list[tuple[str, str]] = [(" ", "dim")] * W
    if W < 3 or not lane:
        return cells

    placed = _lane_marks(lane, selected_id, board, ax, today)

    occ: set[int] = set()
    for rec in placed:
        if rec.left:
            cells[0] = (OFF_LEFT, "mut")
            occ.add(0)
        if rec.right:
            cells[W - 1] = (OFF_RIGHT, "mut")
            occ.add(W - 1)
        for i, (g, t) in enumerate(rec.seq):
            ci = rec.start + i
            if 0 <= ci < W:
                cells[ci] = (g, t)
                occ.add(ci)

    def room_right(a: int) -> int:
        n, i = 0, a + 1
        while 0 <= i < W and i not in occ and (i + 1 >= W or i + 1 not in occ):
            n += 1
            i += 1
        return n

    def room_left(a: int) -> int:
        n, i = 0, a - 1
        while 0 <= i < W and i not in occ and (i - 1 < 0 or i - 1 not in occ):
            n += 1
            i -= 1
        return n

    def put_label(start: int, text: str, tone: str) -> None:
        n = cell_len(text)
        if n <= 0:                       # SEC-6: a 0-cell label is not drawn
            return
        piece = _literal(text)           # R-7 step 3: escaped once, whole
        cells[start] = (piece, f"run:{tone}")   # SEC-9: the run is marked, not inferred
        for k in range(1, n):
            cells[start + k] = ("", tone)
        for k in range(n):
            occ.add(start + k)

    # Pass 2 — the selected member's title
    for rec in placed:
        on = next((t for t in rec.members if t.id == selected_id), None)
        if on is None:
            continue
        title = on.title
        ra = room_right(rec.start + rec.length - 1) - 1
        rb = room_left(rec.start) - 1
        w_t = cell_len(title)
        if ra >= w_t:
            put_label(rec.start + rec.length + 1, title, "bright")
        elif rb >= w_t:
            put_label(rec.start - 1 - w_t, title, "bright")
        elif max(ra, rb) >= 6:
            cut = fit(title, max(ra, rb))
            if ra >= rb:
                put_label(rec.start + rec.length + 1, cut, "bright")
            else:
                put_label(rec.start - 1 - cell_len(cut), cut, "bright")
        break

    # Pass 3 — the other marks' dates, left to right
    for rec in placed:
        on = next((t for t in rec.members if t.id == selected_id), None)
        if on is not None:
            continue
        lead = rec.members[0]
        _glyph, _style, chip = milestone_mark(lead, board, today)
        d = parse_iso(lead.due_date)
        if chip.startswith("▲"):
            text, tone = chip, "over"
        else:
            text, tone = _md(d), ("reached" if chip == "✓" else "soon" if d == today
                                  else "mut")
        ra = room_right(rec.start + rec.length - 1) - 1
        rb = room_left(rec.start) - 1
        w_t = cell_len(text)
        if ra >= w_t:
            put_label(rec.start + rec.length + 1, text, tone)
        elif rb >= w_t:
            put_label(rec.start - 1 - w_t, text, tone)
    return cells


def gantt_lane_label(lane: tuple[Task, ...], selected_id: str | None, board: Board,
                     ax: GanttAxis, today: date, label_w: int) -> str:
    """The milestone row's label column, padded to `label_w` (V-internal, N-6).

    Nothing selected: `◆ <N> milestones` (`milestone` when N = 1) at `label_w`
    24 or more, else `◆ <N> ms`, then ` ▲<L>` in `over` when L are late. A
    member selected: its glyph in its style, its title through
    `title_markup(…, selected=True)` (escaped, cut to the column, wearing the
    selection cue, N-7), and ` <i>/<N>` in `mut` when it is the i-th of N
    members that share its cell — the row's own buckets on `ax` (`_lane_marks`,
    R-6 F-1), so at k > 1 two days in one cell count together; the tag is kept
    and the title is cut first."""
    on = next((t for t in lane if t.id == selected_id), None)
    if on is not None:
        glyph, style, _chip = milestone_mark(on, board, today)
        same = next((r.members for r in _lane_marks(lane, selected_id, board, ax, today)
                     if on in r.members), [on])
        tag = f" {same.index(on) + 1}/{len(same)}" if len(same) > 1 else ""
        title = title_markup(on, max(1, label_w - 4 - len(tag)), True)
        return " " + c(glyph, style) + " " + title + c(tag, "mut") + " "
    n = len(lane)
    late = sum(1 for t in lane if milestone_mark(t, board, today)[2].startswith("▲"))
    text = f"{n} milestone{'s' if n != 1 else ''}" if label_w >= 24 else f"{n} ms"
    return (" " + c("◆", "mut") + " " + c(text, "mut")
            + (" " + c(f"▲{late}", "over") if late else ""))


def _gantt_span(project, ax: GanttAxis, progress: float, tick: int,
                finish: date | None = None) -> list[tuple[str, str]]:
    """The project span on the fitted axis: ash behind today, hue ahead, `◆`
    on the committed due, `●` where the work got to (breathing only while it
    is behind — the shipped ration, `_progress_glyph`), and — only when the
    board gantt's `span_row` passes a `finish` — a `┤` cap in the project hue
    at the plan-finish cell (R-A2-4). The cap is written before the shipped
    `◆` line below, so a committed due on the same cell overwrites it
    (R-E2-5 by construction); no dashed run is ever drawn."""
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(project.start_date), parse_iso(project.due_date)
    if s is None and e is None:
        if finish is not None:
            fc = ax.cell(finish)
            if 0 <= fc < ax.w:
                cells[fc] = ("┤", project.color)   # the plan-finish cap (LLR-5013.1)
        return cells
    c0, c1 = ax.cell(s or ax.today), ax.cell(e or ax.today)
    if c1 < c0:
        c0, c1 = c1, c0
    a, b = max(0, c0), min(ax.w - 1, c1)
    for x in range(a, b + 1):
        cells[x] = (FIELD_REACH, "ash" if x < ax.tc else project.color)
    if finish is not None:
        fc = ax.cell(finish)
        if 0 <= fc < ax.w:
            cells[fc] = ("┤", project.color)   # the plan-finish cap (LLR-5013.1)
    if e is not None and 0 <= c1 < ax.w:
        cells[c1] = ("◆", project.color)
    if c0 < 0:
        cells[0] = (OFF_LEFT, "mut")
    if c1 >= ax.w:
        cells[-1] = (OFF_RIGHT, "mut")
    if a <= ax.tc <= b and cells[ax.tc][0] == FIELD_REACH:
        cells[ax.tc] = (" ", "dim")            # the today rule crosses the span
    dot = c0 + int(round((c1 - c0) * max(0.0, min(1.0, progress))))
    if dot < 0:
        cells[0] = (OFF_LEFT, project.color)   # progress is out there, left
    elif a <= b:
        dot = min(max(dot, a), b)
        cells[dot] = (_progress_glyph(c0, c1, ax.tc, progress, tick), project.color)
    return cells


def plan_finish_text(end: date | None, due: date | None, cal: Calendar) -> str:
    """The plan-finish words (I-3, R-A2-6): `ends <Mon> <D>` (`_md`, no leading
    zero) plus the gap clause — ` · <N> wd spare` when the finish is before the
    committed due, ` · ▲<N> wd over` when after it, ` · on the due` when equal,
    ` · no due` when there is none — in working days, each date first taken back
    to the last working day on or before it (LLR-5124.1, R-E1-9). `''` when there
    is no finish. The words `forecast` and `predicted` never appear. Shared by the
    gantt field, the kanban band and the chain-map band."""
    if end is None:
        return ""
    text = f"ends {_md(end)}"
    if due is None:
        return text + " · no due"
    n = workdays_between(last_workday_on_or_before(end, cal),
                         last_workday_on_or_before(due, cal), cal)
    if n > 0:
        return f"{text} · {n} wd spare"
    if n < 0:
        return f"{text} · ▲{-n} wd over"
    return text + " · on the due"


def _place_finish(cells: list[tuple[str, str]], text: str, cap_c: int | None,
                  diamond_c: int | None, tc: int, field_w: int
                  ) -> list[tuple[str, str]]:
    """Place the gantt plan-finish field text (I-5, LLR-5012.6): one glyph per
    cell, starting two cells right of the rightmost of the `┤` cap and the `◆`
    (a `None` counts as absent), shedding the gap clause then the whole text
    when it would not end before the field's last cell or would cover the
    today-rule cell or a non-blank cell. No text when `ends <Mon> <D>` still
    does not fit (the cap stays), and no text when the finish is outside the
    window (`cap_c` None). Generated from dates only, one glyph per cell —
    never a `run:` tone writer (SEC-9)."""
    if cap_c is None or not text:
        return cells
    cells = list(cells)
    right = cap_c if diamond_c is None else max(cap_c, diamond_c)
    start = right + 2
    head, _sep, _gap = text.partition(" · ")
    for piece in (text, head):
        n = vis(piece)
        end = start + n
        if n and end <= field_w - 1 and not (start <= tc < end) \
                and all(cells[i][0] == " " for i in range(start, end)):
            for i, ch in enumerate(piece):
                cells[start + i] = (ch, "mut") if ch != " " else (" ", "gap")
            return cells
    return cells


def _gantt_bar(task: Task, board: Board, ax: GanttAxis, chain: set[str],
               tick: int) -> list[tuple[str, str]]:
    """An open task's reach on the fitted axis, its phase tip at the due, in
    its priority hue — or as heavy bright structure on the critical chain. A
    one-date task is a `◆`. In-progress work carries the flow packet."""
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(task.start_date), parse_iso(task.due_date)
    if s is None and e is None:
        return cells
    crit = task.id in chain
    tone = "crit" if crit else _priority_hue(task.priority)
    if s is not None and e is not None and s == e:
        x = ax.cell(e)
        if 0 <= x < ax.w:
            if task.milestone:             # the seat is keyed by milestone
                glyph, style, _chip = milestone_mark(task, board, ax.today)
                cells[x] = (glyph, style)
            else:                          # a one-date TASK: its priority hue,
                cells[x] = ("◆", tone)     # not a milestone mark
        return cells
    a, b = ax.cell(s or ax.today), ax.end_cell(e or ax.today)
    if b < a:
        a, b = b, a
    for x in range(max(0, a), min(ax.w, b)):
        cells[x] = (CRITICAL_REACH if crit else FIELD_TASK, tone)
    if 0 <= b < ax.w:
        cells[b] = (FIELD_PHASE_TIP[min(3, board.phase_index(task))], tone)
    if a < 0:
        cells[0] = (OFF_LEFT, "mut")
    if b >= ax.w:
        cells[-1] = (OFF_RIGHT, "mut")
    lo, hi = max(0, a) + (1 if a < 0 else 0), min(ax.w - 1, b)   # clear of `◂`
    if hi > lo and _flowing(board, task):
        cells[lo + tick % (hi - lo)] = ("▬", "mut")
    return cells


def _gantt_done_bar(task: Task, board: Board, ax: GanttAxis
                    ) -> list[tuple[str, str]]:
    """A DONE task's reach (2026-10-26): the same geometry as an open bar, but
    all in the quiet `reached` tone — no flow packet, no priority hue, no
    critical-chain weight: finished work reads as finished, never as late. Off
    the window it clips to the edge like any bar (G3)."""
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(task.start_date), parse_iso(task.due_date)
    if s is None and e is None:
        return cells
    if s is not None and e is not None and s == e:
        x = ax.cell(e)
        if 0 <= x < ax.w:
            cells[x] = ("◆", "reached")
        return cells
    a, b = ax.cell(s or ax.today), ax.end_cell(e or ax.today)
    if b < a:
        a, b = b, a
    for x in range(max(0, a), min(ax.w, b)):
        cells[x] = (FIELD_TASK, "reached")
    if 0 <= b < ax.w:
        cells[b] = (FIELD_PHASE_TIP[min(3, board.phase_index(task))], "reached")
    if a < 0:
        cells[0] = (OFF_LEFT, "mut")
    if b >= ax.w:
        cells[-1] = (OFF_RIGHT, "mut")
    return cells


def _on_weekend(cell: str) -> str:
    """One field cell's markup (`[style]g[/]`) with the weekend background in
    the SAME tag — `[style on #bg]g[/]` — so neighbouring cells of one style
    still collapse into a single run (the span-economy law); a second wrapping
    tag per cell would not."""
    close = cell.index("]")
    return f"{cell[:close]} on {WEEKEND_BG}{cell[close:]}"


def _gantt_field(cells: list[tuple[str, str]], ax: GanttAxis,
                 guides: frozenset[int], weekends: frozenset[int] = frozenset()) -> str:
    """Cells to markup over the field's own ground: lattice `·` (ash behind
    today, dim ahead), the calendar guide `┆`, and the today rule `╎` in any
    cell nothing else took; a weekend cell carries the weekend background
    under whatever it holds. A cell whose tone is `run:<tone>` is a field label
    run (cut by `fit` and escaped once, whole, by `_literal` upstream, R-7) of
    any length, one codepoint included: it is painted as given, in its tone,
    never split or re-measured, and never shaded by the weekend ground (N-9).
    Only `gantt_milestone_row.put_label` writes that tone (SEC-9). A `""` glyph
    (a consumed label cell) paints nothing. A `rev:<style>` tone paints its
    glyph reverse-video and bold in `HEX[<style>]` (SEAM-8)."""
    out = []
    for x, (glyph, tone) in enumerate(cells):
        if glyph == "":                     # a consumed cell of a label run
            continue
        if tone.startswith("run:"):          # a field label run, escaped whole
            out.append(c(glyph, tone[4:]))
            continue
        if tone == "gap":                      # a space inside a written date
            m = c(" ", "dim")
        elif tone.startswith("rev:"):
            m = f"[b reverse {HEX[tone[4:]]}]{glyph}[/]"
        elif glyph != " ":
            m = (c(glyph, "bright", bold=True) if tone == "crit" else c(glyph, tone))
        elif x == ax.tc:
            m = c(RULE, "accent")
        else:
            m = c(FIELD_WEEK if x in guides else LATTICE, "ash" if x < ax.tc else "dim")
        out.append(_on_weekend(m) if x in weekends else m)
    return "".join(out)


def gantt_field_text(cells: list[tuple[str, str]], ax: GanttAxis,
                     guides: frozenset[int], weekends: frozenset[int] = frozenset()) -> Text:
    """`_gantt_field`'s ground as a Rich `Text` for a Textual screen (batch 8, LLR-5842.1,
    LLR-5846.3): the same cells, glyph for glyph and tone for tone, built from pieces with
    no markup parser (the cells hold app glyphs only). One tone more: `bold:<key>` paints
    the glyph bold in `HEX[<key>]` (the Plan's solo `!` and deadline marks); runs of one
    style are merged into one piece."""
    pieces: list[tuple[str, str]] = []
    for x, (glyph, tone) in enumerate(cells):
        if glyph == "":                     # a consumed cell of a label run
            continue
        shade = x in weekends
        if tone.startswith("run:"):
            style, shade = HEX[tone[4:]], False
        elif tone == "gap":
            glyph, style = " ", HEX["dim"]
        elif tone.startswith("rev:"):
            style = f"bold reverse {HEX[tone[4:]]}"
        elif glyph != " ":
            if tone == "crit":
                style = f"bold {HEX['bright']}"
            elif tone.startswith("bold:"):
                style = f"bold {HEX[tone[5:]]}"
            else:
                style = HEX[tone]
        elif x == ax.tc:
            glyph, style = RULE, HEX["accent"]
        else:
            glyph = FIELD_WEEK if x in guides else LATTICE
            style = HEX["ash" if x < ax.tc else "dim"]
        if shade:
            style += f" on {WEEKEND_BG}"
        if pieces and pieces[-1][1] == style:
            pieces[-1] = (pieces[-1][0] + glyph, style)
        else:
            pieces.append((glyph, style))
    return Text.assemble(*pieces, no_wrap=True, end="")


# --------------------------------------------------------------------------- #
# the ruler (AX-2): months and day numbers on top, answering for the selection
# --------------------------------------------------------------------------- #
GANTT_CADENCES = {
    "daily": lambda d: True,
    "Mondays": lambda d: d.weekday() == 0,
    "1st/15th": lambda d: d.day in (1, 15),
    "1st": lambda d: d.day == 1,
}


def gantt_cadence(ax: GanttAxis) -> tuple[str, list[tuple[date, int]]]:
    """THE CADENCE RULE: every day at >= 3 cells per day, Mondays at >= 1,
    the 1st and 15th while every gap between them stays >= 3 cells (two
    digits and a blank), else the 1st alone. Returns the name and the
    (day, cell) of every tick it schedules inside the window."""
    days = ax.window_days()
    cpd = 1 / ax.k
    if cpd >= 3:
        name = "daily"
    elif cpd >= 1:
        name = "Mondays"
    else:
        xs = [ax.cell(d) for d in days if d.day in (1, 15)]
        name = "1st/15th" if all(b - a >= 3 for a, b in zip(xs, xs[1:])) else "1st"
    pred = GANTT_CADENCES[name]
    return name, [(d, ax.cell(d)) for d in days if pred(d)]


def gantt_echo(task: Task, board: Board, ax: GanttAxis, today: date):
    """The selection on the ruler, EXACT dates only (never a cell's rounded
    date): (cells {x: glyph}, tone, label options in preference order, the
    full text for the label column). None when the task has no date. A
    milestone's glyph comes from the seat (its class shape; the echo keeps its
    own tone law — the `over` selection cue predates marks, so the class colour
    is NOT adopted here, declared in increment 002's packet §6, finding F1)."""
    s, e = parse_iso(task.start_date), parse_iso(task.due_date)
    if s is None and e is None:
        return None
    w = ax.w
    tone = "over" if (e and e < today and _gantt_open(board, task)) else "bright"
    if s is not None and e is not None and s == e:
        x = min(max(ax.cell(e), 0), w - 1)
        lab = _md(e)
        glyph = "◆"
        if task.milestone:
            glyph, _style, _chip = milestone_mark(task, board, today)
        return ({x: glyph}, tone, [[(x + 2, lab)], [(x - 1 - len(lab), lab)]],
                f"{glyph} {lab}")
    if s is not None and e is not None:
        a = min(max(ax.cell(s), 0), w - 1)
        b = min(max(ax.end_cell(e), 0), w - 1)
        if b <= a:
            b = min(w - 1, a + 1)
        cells = {x: ECHO_FILL for x in range(a + 1, b)}
        # a clipped end says so, as the bars do (UXV-7): the bracket would claim
        # the task starts (or ends) on the window's edge
        cells[a] = OFF_LEFT if ax.cell(s) < 0 else ECHO_OPEN
        cells[b] = OFF_RIGHT if ax.end_cell(e) >= w else ECHO_CLOSE
        L, R = _md(s), _md(e)
        both = f"{L}–{e.day}" if (s.year, s.month) == (e.year, e.month) else f"{L}–{R}"
        return (cells, tone,
                [[(a - 1 - len(L), L), (b + 2, R)],
                 [(a - 1 - len(both), both)],
                 [(b + 2, both)]],
                f"{L} → {R}")
    if e is not None:
        b = min(max(ax.end_cell(e), 0), w - 1)
        txt = f"no start · due {_md(e)}"
        close = OFF_RIGHT if ax.end_cell(e) >= w else ECHO_CLOSE
        return ({b: close}, tone, [[(b + 2, txt)], [(b - 1 - len(txt), txt)]], txt)
    a = min(max(ax.cell(s), 0), w - 1)
    txt = f"starts {_md(s)} · no due"
    opening = OFF_LEFT if ax.cell(s) < 0 else ECHO_OPEN
    return ({a: opening}, tone, [[(a + 2, txt)], [(a - 1 - len(txt), txt)]], txt)


def _ruler_cell(ch: str, key: str, bold: bool = False, reverse: bool = False) -> str:
    style = ("b " if bold else "") + ("reverse " if reverse else "") + HEX[key]
    return f"[{style}]{escape(ch)}[/]"


def gantt_day_row(ax: GanttAxis, today: date, echo, *,
                  shade_weekends: bool = True,
                  cal: Calendar | None = None) -> tuple[list[str], dict]:
    """The day row's field cells (markup, one per cell) and what was placed.

    Layers, in order: the echo, then each tick where it and one blank either
    side are free (a tick ends on its own cell at the right edge), then the
    today rule where today's column is still blank — or today's tick, lit.
    The presentation passes `shade_weekends=False`: its field shades none.
    `cal`, when given, shades the cells whose days are all non-working days of
    the calendar (a holiday like a weekend, LLR-5134.1)."""
    w = ax.w
    glyph: list = [None] * w
    owner = [""] * w
    meta: dict = {"ticks": [], "echo": None, "echo_label": None}

    def free(lo: int, hi: int, gap: int) -> bool:
        return 0 <= lo and hi <= w and all(
            owner[i] == "" for i in range(max(0, lo - gap), min(w, hi + gap)))

    def write(pos: int, text: str, key: str, who: str, bold: bool = False) -> None:
        for i, ch in enumerate(text):
            glyph[pos + i] = (ch, key, bold)
            owner[pos + i] = who

    if echo is not None:
        cells, tone, options, full = echo
        for x, g in cells.items():
            glyph[x] = (g, tone, True)
            owner[x] = "echo"
        chosen = next((opt for opt in options
                       if all(free(p, p + len(t), 0) for p, t in opt)), None)
        if chosen is None:
            meta["echo_label"] = full
        else:
            for p, t in chosen:
                write(p, t, tone, "echo", True)
        meta["echo"] = [t for _, t in chosen] if chosen else [full]

    meta["cadence"], ticks = gantt_cadence(ax)
    for d, x in ticks:
        lab = str(d.day)
        p = x if x + len(lab) <= w else w - len(lab)
        if free(p, p + len(lab), 1):
            write(p, lab, "mut", "tick")
            meta["ticks"].append((d, x, p))
        else:
            meta["ticks"].append((d, x, None))

    tc = ax.tc
    if 0 <= tc < w:
        if glyph[tc] is None:
            glyph[tc] = (RULE, "accent", False)
        elif owner[tc] == "tick":
            for d, _x, p in meta["ticks"]:
                if p is not None and p <= tc < p + len(str(d.day)):
                    write(p, str(d.day), "accent", "tick", True)
    guides, weekends = ax.guides(), ax.weekends(cal)
    out = []
    for x in range(w):
        if glyph[x] is None:
            near = any(owner[i] != "" for i in (x - 1, x + 1) if 0 <= i < w)
            m = c(FIELD_WEEK if x in guides and not near else " ", "frame")
        else:
            ch, key, bold = glyph[x]
            m = _ruler_cell(ch, key, bold)
        out.append(_on_weekend(m) if shade_weekends and x in weekends else m)
    return out, meta


def gantt_month_row(ax: GanttAxis, today: date,
                    marks: dict[int, tuple[str, str]]) -> list[str]:
    """Month bands: `┃` on each month's first cell after the window's first,
    the project's `◆` marks next (never covered), today's number lit on or
    hugging the today column, then each band's name in its first free run —
    the full name with the year on the first band and on January, the full
    name, or the three-letter form, whichever fits first."""
    w = ax.w
    keys = [(ax.day(x).year, ax.day(x).month) for x in range(w)]
    starts = [0] + [x for x in range(1, w) if keys[x] != keys[x - 1]]
    bands = [(keys[s], s, (starts + [w])[i + 1]) for i, s in enumerate(starts)]
    glyph: list = [None] * w
    for _ym, x0, _x1 in bands:
        if x0 > 0:
            glyph[x0] = ("┃", "frame", False, False)
    for x, (g, key) in marks.items():
        if 0 <= x < w:
            glyph[x] = (g, key, True, False)
    tlab, tc = str(today.day), ax.tc
    for p in (tc, tc - len(tlab) + 1, tc + 1, tc - len(tlab)):
        if 0 <= p and p + len(tlab) <= w and all(glyph[i] is None
                                                  for i in range(p, p + len(tlab))):
            for j, ch in enumerate(tlab):
                glyph[p + j] = (ch, "accent", True, True)
            break
    for i, ((y, m), x0, x1) in enumerate(bands):
        d1 = date(y, m, 1)
        forms = ([f"{d1:%B} {y}"] if (i == 0 or m == 1) else []) + [f"{d1:%B}", f"{d1:%b}"]
        first = x0 + (1 if x0 > 0 else 0)
        runs, x = [], first
        while x < x1:
            if glyph[x] is None:
                e = x
                while e < x1 and glyph[e] is None:
                    e += 1
                runs.append((x + (1 if x > first else 0), e))
                x = e
            else:
                x += 1
        placed = None
        for rs, re_ in runs:
            room = re_ - rs - (0 if re_ in (w, x1) else 1)
            f = next((f for f in forms if len(f) <= room), None)
            if f:
                placed = (rs, f)
                break
        if placed:
            rs, f = placed
            key = "ink" if (y, m) == (today.year, today.month) else "hd"
            for j, ch in enumerate(f):
                glyph[rs + j] = (ch, key, True, False)
    out = [" " if g is None else _ruler_cell(*g) for g in glyph]
    return out


def gantt_ruler_texts(ax: GanttAxis, today: date,
                      marks: dict[int, tuple[str, str]]) -> tuple[Text, Text]:
    """The shipped month row and day row (`gantt_month_row`, `gantt_day_row` with the weekend
    shade) as Rich `Text`, for a Textual screen (batch 8, LLR-5841.5). The cells are app
    glyphs and month names only, so the parser reads app literals."""
    month = "".join(gantt_month_row(ax, today, marks))
    day = "".join(gantt_day_row(ax, today, None)[0])
    return (Text.from_markup(month, emoji=False, end=""),
            Text.from_markup(day, emoji=False, end=""))


def _gantt_tick_label(selected: Task | None, echo, meta: dict, label_w: int) -> str:
    """The tick row's label, one rule for the gantt view and the presentation:
    it names what the row's lit dates belong to — `selected task ▸` in the
    echo's tone, the echo's own text when it did not fit the field,
    `selected: no dates` for a selection with none — and is blank with nothing
    selected. Never the axis scale: «No agrega valor» (operator, 2026-10-17)."""
    if echo is not None:
        text = meta["echo_label"] or "selected task"
        return c(fit(text + " ▸", label_w - 1, "right") + " ", echo[1], bold=True)
    if selected is not None:
        return c(fit("selected: no dates", label_w - 1, "right") + " ", "dim")
    return ""


# --------------------------------------------------------------------------- #
# labels and the renderer
# --------------------------------------------------------------------------- #
def _origin_mark(origin: object) -> str:
    """The one-cell `▌` board mark in the origin board's colour, not bold
    (LLR-5632.1, LLR-5633.1, LLR-5631.6–.8, LLR-5638.4). Unknown colours fall
    back to violet through `board_hex`, never a raw `HEX` lookup."""
    if origin is None:
        return ""
    return f"[{board_hex(getattr(origin, 'board_colour', None))}]▌[/]"


def _gantt_group_label(g: GanttGroup, label_w: int, paged: bool = False,
                       *, lens_board: Board | None = None) -> str:
    """`▾ name  ▲2 ✓1` unfolded, `▸ name  4 open ✓1` folded — the counts the
    folded rows no longer show, in the cells the name does not need. In a lens,
    a `▌` board mark precedes the shipped label, which runs in `label_w - 1`
    cells (LLR-5632.1, LLR-5632.2)."""
    if lens_board is not None and g.project is not None:
        o = origin(lens_board, g.project)
        if o is not None:
            return _origin_mark(o) + _gantt_group_label(g, label_w - 1, paged)
    wide = label_w >= 26
    bits: list[tuple[str, str]] = []
    if not g.unfolded or paged:
        bits.append((f"{len(g.open)} open" if wide else f"{len(g.open)}", "mut"))
    if g.late:
        bits.append((f"▲{g.late}", "over"))
    if g.rest and wide:
        bits.append((f"✓{len(g.rest)}", "done"))
    if wide and project_has_info(g.project):
        bits.append(("info", "mut"))      # lowest retention priority: sheds first (LLR-6111.2)
    while bits and label_w - 2 - vis(" ".join(t for t, _ in bits)) - 2 < 1:
        bits.pop()                        # a narrow label sheds info, then ✓n, then ▲n, then N
    plain = " ".join(t for t, _ in bits)
    name_w = label_w - 2 - vis(plain) - (2 if bits else 1)
    hue = g.project.color if g.project is not None else "dim"
    name = g.project.name if g.project is not None else "Inbox"
    head = c("▾ " if g.unfolded else "▸ ", hue)
    body = c(escape(fit(name, max(0, name_w))), hue, bold=True)
    tail = (" " + " ".join(c(t, k) for t, k in bits)) if bits else ""
    return _pad(head + body + tail, label_w)


def _hidden_class_ids(board) -> set[str]:
    """The ids of the directory's hidden classes (LLR-2608.1) — empty when the
    board carries no directory, so the wrappers below stay the identity."""
    return {cid for cid, m in (getattr(board, "marks", None) or {}).items()
            if m.hidden}


def _hide(board: Board) -> Board:
    """The shallow board proxy that drops the milestones of hidden classes
    (LLR-2608.1, the round's `_hide`, proto.py:294): applied at the gantt
    frame's entry, so a hidden class leaves the cells, the title markers and
    the fold counts alike. The board object itself is never touched — the
    proxy never reaches `Board.save`."""
    hidden = _hidden_class_ids(board)
    proxy = copy.copy(board)
    proxy.tasks = [t for t in board.tasks
                   if not (t.milestone and t.mark and t.mark in hidden)]
    return proxy


def _find_class(marks, q: str):
    """The class whose name starts with `q`, lower case — the directory's
    prefix `find` (LLR-2608.2, ARCH-2) over a live dict: sorted by (name, id),
    the first match, never a match inside the name."""
    q = q.strip().lower()
    return next((m for m in sorted((marks or {}).values(),
                                   key=lambda m: (m.name.lower(), m.id))
                 if m.name.lower().startswith(q)), None)


def _drawn_class_marks(board) -> list:
    """The classes that have a milestone on this board (the round's
    `classes_on`, proto.py:241): non-archived milestones only, hidden classes
    never — the gantt fits the whole board, so this IS the drawn set."""
    used = {t.mark for t in board.tasks if t.milestone and not t.archived and t.mark}
    return [m for cid, m in (getattr(board, "marks", None) or {}).items()
            if not m.hidden and cid in used]


def _legend_row(marks, hidden_n: int, w: int, lead: str = " ") -> str:
    """The strips' one row, always exactly `w` cells: each class its shape in
    its colour and its name, joined dim, then `N hidden`. Whole classes give
    way from the right; a lone over-long name is cut from its right (TC-2607's
    80-cell arm)."""
    parts = [(f"{m.shape} {m.name}", m.colour) for m in marks]
    tail = f"{hidden_n} hidden"

    def width(ps) -> int:
        return sum(vis(p) for p, _ in ps) + 3 * max(0, len(ps) - 1)

    room = max(1, w - vis(lead) - 3 - len(tail))
    while len(parts) > 1 and width(parts) > room:
        parts.pop()
    if width(parts) > room:
        text, colour = parts[0]
        shape, _, name = text.partition(" ")
        parts[0] = (f"{shape} {fit(name, max(1, room - 2))}", colour)
    cells: list[tuple[str, str]] = [(lead, "dim")]
    for i, (text, colour) in enumerate(parts):
        if i:
            cells.append((" · ", "dim"))
        cells.append((text[0] + " ", colour))
        cells.append((escape(text[2:]), "mut"))
    cells.append(("   ", "dim"))
    cells.append((tail, "dim"))
    return _pad("".join(c(t, k) for t, k in cells), w)


def legend_strip(board, w: int, lead: str = " ") -> str:
    """The legend strip under the gantt's ruler (LLR-2607.1, the round's
    `legend_strip`, proto.py:246): only the classes drawn in the frame — each
    its shape in its colour and its name — then how many classes are hidden.
    Nothing when no classed milestone is in view. The round's `◆ unclassed`
    part does NOT port: the `◆ milestone` entry of `_gantt_legend` (the spare
    row's details line) is that part's one home (delta A8 — no double ◆)."""
    drawn = _drawn_class_marks(board)
    if not drawn:
        return ""
    return _legend_row(drawn, len(_hidden_class_ids(board)), w, lead)


def _gantt_legend(width: int, drawn: set[str], classes: tuple = (),
                  chain_off: bool = False) -> str:
    """One row naming the marks this frame draws — only those — when the
    height has a row to spare. The class entries ride between the selection
    and the stock entries (LLR-2607.2): the shape in the class colour beside
    the name; `◆ milestone` among the stock entries is the unclassified
    mark's one mention (delta A8). The `┤` plan-finish entry appears only
    when the frame drew the cap. When the operator turned the critical
    chain off (`C`, hotfix 2026-11-05), the chain's seat says so, and names
    the key that turns it back on, instead of listing the chain."""
    wide = width >= 100
    items = [("⟦━⟧", "bright", "selected, exact dates", "selected"),
             # right after the selection, as the M-1 frames place them (D-624)
             ("◆", "mut", "milestone", "milestone"),
             ("◆✓", "reached", "reached", "reached"),
             ("↳", "mut", "waits on open work" if wide else "waits", "waits"),
             ("↳", "over", "starts before its dependency is due" if wide else "starts early",
              "early"),
             (CRITICAL_REACH, "crit", "critical chain" if wide else "chain", "crit"),
             ("·", "dim", "chain off · C", "chainoff"),
             ("●", "mut", "progress", "progress"),
             ("◆", "mut", "committed due" if wide else "due", "due"),
             ("┤", "mut", "plan finish", "finish"),
             ("◂▸", "mut", "beyond window", "beyond")]
    items = [it for it in items if it[3] in drawn or (it[3] == "chainoff" and chain_off)]
    if classes:
        sel = [it for it in items if it[3] == "selected"]
        items = sel + [(m.shape, m.colour, escape(m.name), None) for m in classes] + \
            [it for it in items if it[3] != "selected"]
    while items:
        out = " " + c(" · ", "dim").join(
            (c(g, "bright", bold=True) if k == "crit" else c(g, k)) + " " + c(t, "dim")
            for g, k, t, _ in items)
        if vis(_strip(out)) <= width:
            return _pad(out, width)
        items = items[:-1]
    return ""


def render_gantt(board, show_archived, selected_id, today=None,
                 width=68, height=0, line_map=None, tick=0,
                 focus: str | None = None, previous: str | None = None,
                 staged_hint: bool = False, hit_map=None) -> Text:
    """The gantt as the app paints it: `_gantt_frame`'s rows, closed by the
    one-line legend when a row is spare (LLR-101.10)."""
    lines, drawn, _groups, _ax = _gantt_frame(board, show_archived, selected_id, today,
                                              width, height, line_map, tick, focus,
                                              previous, done_rows=True,
                                              staged_hint=staged_hint, hit_map=hit_map)
    w = _clamp_width(width)
    pinned = 0
    if len(lines) < (height or 24):
        legend = _gantt_legend(w, drawn, tuple(_drawn_class_marks(board)),
                               chain_off=not board.chain_shown())
        if legend:
            lines.append(legend)
            pinned = 1
    return to_text(lines, height, w, pinned=pinned)


def _gantt_frame(board, show_archived, selected_id, today=None, width=68, height=0,
                 line_map=None, tick=0, focus: str | None = None,
                 previous: str | None = None, pinned_id: str | None = None,
                 done_rows: bool = False, staged_hint: bool = False,
                 hit_map=None):
    """THE WHOLE BOARD, FITTED (G-A), WITH A RULER THAT ANSWERS (AX-2).

    The shipped gantt laid every board on two days per cell with today at 30 %
    of the field and drew rows until the height ran out — "+9 not shown" on the
    board the operator judged it on, a whole project invisible. Now the window
    is fitted to the open work, projects fold to one span row when rows run
    out, finished work is counted as `✓n` on its span row, and the dates sit on
    a two-row ruler at the top instead of an axis that dropped the month you
    were in. With `done_rows` — the board's gantt view — a group's done,
    not-archived tasks also keep their own quiet rows at the tail
    (2026-10-26); the presentation and the link mode leave the flag off, so
    their output is unchanged.

    `focus` is a project id; when set only that project is drawn, and the
    Inbox is hidden, as in the kanban. Returns the rows (header, ruler, body),
    the marks they draw, the plan and the axis — the legend asks THIS frame
    what it shows (LLR-102.5)."""
    today = today or date.today()
    raw = board
    if _hidden_class_ids(board):
        board = _hide(board)          # hidden classes leave the frame (LLR-2608.1)
    w = _clamp_width(width)
    h = height or 24
    label_w, chip_w, field_w = gantt_columns(w)
    strip = legend_strip(board, w)    # the classes this frame draws (LLR-2607.1)
    body_rows = max(0, h - 1 - GANTT_RULER_ROWS - (1 if strip else 0)) if height else 10 ** 6
    pinned_t = board.task_by_id(pinned_id) if pinned_id else None
    # the board gantt's plan applies the class filter itself (N-5: its one seat)
    groups = gantt_plan(raw if done_rows else board, show_archived, selected_id, today,
                        body_rows, focus, previous,
                        gantt_group_key(board, pinned_t) if pinned_t else None, done_rows)
    ax = gantt_axis(field_w, today, *gantt_window(groups, today))
    cal = board_calendar(board)
    guides, weekends = ax.guides(), ax.weekends(cal)
    chain = set(critical_chain(board)) if board.chain_shown() else set()
    sel = board.task_by_id(selected_id) if selected_id else None
    drawn: set[str] = set()

    def row(label: str, gut: str, cells: list[tuple[str, str]], chip: str,
            weekends: frozenset[int] = weekends) -> str:
        if any(g in (OFF_LEFT, OFF_RIGHT) for g, _ in cells):
            drawn.add("beyond")
        out = _pad(label, label_w) + gut + _gantt_field(cells, ax, guides, weekends)
        if chip_w:
            out += " " + chip
        return _pad(out, w)

    # the head: what is late, and how long the critical chain is
    late_n = sum(g.late for g in groups)
    focus_p = board.project_by_id(focus) if focus else None
    chip_w_hdr = vis(_strip(board_chip(getattr(board, "label", None))))
    hdr_chips: list[tuple[int, int, str]] = []
    title = c("◆ GANTT", "bright", bold=True)
    if focus_p is not None:
        fx0 = chip_w_hdr + vis(_strip(title))
        title += c(escape(" (focused: " + clip(focus_p.name, 40) + ")"), "mut")
        hdr_chips.append((fx0, chip_w_hdr + vis(_strip(title)), "focus_exit"))
    elif focus:
        fx0 = chip_w_hdr + vis(_strip(title))
        title += c(" (focused)", "mut")
        hdr_chips.append((fx0, chip_w_hdr + vis(_strip(title)), "focus_exit"))
    right_bits = [c(f"▲{late_n} past due", "over", bold=True) if late_n
                  else c("nothing past due", "dim")]
    if chain:
        right_bits.append(c(f"chain {len(chain)}", "hd"))
    right_str = c(" · ", "dim").join(right_bits)
    if staged_hint:
        cue = " · all projects (⇥ stages)" if focus is None else " · ⇥ stages"
        if chip_w_hdr + vis(_strip(title)) + len(cue) + vis(_strip(right_str)) + 3 <= w:
            tx0 = chip_w_hdr + vis(_strip(title))
            title += c(cue, "mut")
            hdr_chips.append((tx0, chip_w_hdr + vis(_strip(title)), "toggle_presentation"))
    if hit_map is not None and hdr_chips:
        tvis = chip_w_hdr + vis(_strip(title))
        limit = (w - 1) if tvis > w else w
        for cx0, cx1, act in hdr_chips:
            if cx0 < limit and min(cx1, limit) > cx0:
                _add_hit(hit_map, 0, cx0, min(cx1, limit), "chip", act)
    lines = [_head(board, title, right_str, w, tone="bright")]

    # the ruler
    marks: dict[int, tuple[str, str]] = {}
    sel_p = board.project_by_id(sel.project_id) if sel is not None else None
    if sel_p is not None and (pd := parse_iso(sel_p.due_date)) and 0 <= ax.cell(pd) < ax.w:
        marks[ax.cell(pd)] = ("◆", sel_p.color)
    if sel_p is not None:          # the project's milestones on the ruler (AX-2, M-1)
        for t in board.visible_tasks(show_archived):
            if (t.project_id == sel_p.id and t.milestone and not t.archived
                    and (md_ := parse_iso(t.due_date))
                    and 0 <= (mc := ax.cell(md_)) < ax.w and mc not in marks):
                # `mc not in marks`: the project due's mark is never covered
                # (gantt_month_row) — once classed, a milestone no longer hides
                # it by matching its hue; a side effect: same-day
                # milestone-vs-milestone keeps the first drawn, not the last
                # (batch 2026-10-24-batch-01)
                glyph, style, _chip = milestone_mark(t, board, today)
                marks[mc] = (glyph, style)
    echo = gantt_echo(sel, board, ax, today) if sel is not None else None
    if echo is not None:
        drawn.add("selected")
    mcells = gantt_month_row(ax, today, marks)
    dcells, dmeta = gantt_day_row(ax, today, echo, cal=cal)
    if sel_p is not None:
        tag = "◆ dates · " if label_w >= 16 else "◆ "
        name = fit(sel_p.name, max(0, label_w - 1 - len(tag)))
        mlabel = (" " * max(0, label_w - 1 - len(tag) - vis(name)) + c("◆", sel_p.color)
                  + c(tag[1:], "dim") + c(escape(name), sel_p.color, bold=True) + " ")
    else:
        mlabel = c(fit(f"today {today:%a} {_md(today)}", label_w - 1, "right") + " ", "accent")
    dlabel = _gantt_tick_label(sel, echo, dmeta, label_w)
    tail = " " * (chip_w + 1) if chip_w else ""
    lines.append(_pad(_pad(mlabel, label_w) + " " + "".join(mcells) + tail, w))
    lines.append(_pad(_pad(dlabel, label_w) + " " + "".join(dcells) + tail, w))

    # the body
    def span_row(g: GanttGroup, paged: bool = False) -> str:
        if g.project is not None:
            prog = board.project_progress(g.project.id, show_archived)
            finish = project_end(board, g.project.id)
            cells = _gantt_span(g.project, ax, prog, tick, finish)
            if any(gl == "◆" for gl, _ in cells):
                drawn.add("due")
            if any(gl == "┤" for gl, _ in cells):
                drawn.add("finish")
            if any(gl == PROGRESS_DOT or gl in PULSE_PHASES for gl, _ in cells):
                drawn.add("progress")
            chip = (gantt_due_chip(g.project.due_date, today, chip_w, board,
                                   project_id=g.project.id) if g.open
                    else " " * chip_w)
            due = parse_iso(g.project.due_date)
            cap_c = ax.cell(finish) if finish is not None and 0 <= ax.cell(finish) < ax.w else None
            diamond_c = ax.cell(due) if due is not None and 0 <= ax.cell(due) < ax.w else None
            cells = _place_finish(cells, plan_finish_text(finish, due,
                                                          project_calendar(board, g.project.id)),
                                  cap_c, diamond_c, ax.tc, ax.w)
        else:
            cells, chip = [(" ", "dim")] * ax.w, " " * chip_w
        return row(_gantt_group_label(g, label_w, paged, lens_board=board),
                   " ", cells, chip)

    lane_by_stop: dict[str, tuple[Task, ...]] = {}
    for g in groups:
        if g.lane and g.unfolded and g.rows:
            lane_by_stop[g.rows[0].id] = g.lane

    # incC3 (LLR-5425.1, R-E3-8, R-E3-10, R-E5-4): the 3-cell country slot appears
    # only when some DRAWN task row has an effective country — and the gantt's
    # task list is read BEFORE folding and windowing, so the selection, the fold
    # and the terminal height never toggle the slot. A lane stop draws the lane
    # row, which takes no slot (R-E1-29); its stops are read board-wide too, for
    # the same reason.
    lane_stops = {g.rows[0].id for g in groups if g.lane and g.rows}
    slot_on = any(t.id not in lane_stops and effective_country(board, t)
                  for g in groups for t in g.rows)

    def slot(code: str | None) -> str:
        # the 3-cell slot: `<code> ` for a country, `·  ` (dot + two spaces) for none.
        return c(code, "mut") + " " if code else c("·", "dim") + "  "

    def task_row(t: Task) -> str:
        lane = lane_by_stop.get(t.id)
        if lane is not None:
            # the shared milestone row: a blank gutter (LLR-4601.8, R-6 F-5) —
            # no gantt_dep_mark, so no `waits`/`early` from this row.
            for m in lane:
                if parse_iso(m.due_date) is not None:
                    drawn.add("reached" if board.is_done(m) else "milestone")
            on = next((m for m in lane if m.id == selected_id), None)
            nxt = on or next((m for m in lane
                              if not board.is_done(m)
                              and (d := parse_iso(m.due_date)) and d >= today), None)
            chip = (gantt_milestone_chip(nxt, board, today, chip_w) if nxt
                    else " " * chip_w)
            return row(gantt_lane_label(lane, selected_id, board, ax, today, label_w),
                       " ", gantt_milestone_row(lane, selected_id, board, ax, today),
                       chip)
        code = effective_country(board, t)   # own -> project -> none (R-E3-8)
        wk = ax.weekends(task_calendar(board, t)) if code else weekends
        prefix = slot(code) if slot_on else ""
        slot_w = 3 if slot_on else 0         # the title sheds 3 cells for the slot
        mark = gantt_dep_mark(t, board, chain)
        if "↳" in mark:
            drawn.add("early" if HEX["over"] in mark else "waits")
        if t.milestone:            # one date, no bar (M-1, LLR-602.2)
            glyph, style, _chip = milestone_mark(t, board, today)
            drawn.add("reached" if board.is_done(t) else "milestone")
            title = title_markup(t, label_w - 4 - slot_w, t.id == selected_id)
            if board.is_done(t):           # reached: the label goes quiet too (M-1)
                title = c(title, "reached")
            label = " " + c(glyph, style) + " " + prefix + title + " "
            return row(label, mark, gantt_milestone_cells(t, board, ax, today),
                       gantt_milestone_chip(t, board, today, chip_w), wk)
        # the slot goes before the title, after the row's indent (P2-A: `   IN Build API`)
        label = "  " + prefix + title_markup(t, label_w - 3 - slot_w,
                                             t.id == selected_id) + " "
        if board.is_done(t):       # done but not archived: a quiet row, kept
            label = ("  " + prefix + c(title_markup(t, label_w - 3 - slot_w,
                                                    t.id == selected_id),
                                       "reached") + " ")
            return row(label, mark, _gantt_done_bar(t, board, ax),
                       c(fit("✓", chip_w, "right"), "reached") if chip_w else "", wk)
        cells = _gantt_bar(t, board, ax, chain, tick)
        if any(tone == "crit" for _, tone in cells):
            drawn.add("crit")
        return row(label, mark, cells, gantt_due_chip(t.due_date, today, chip_w,
                                                     board, task=t), wk)

    rows: list[tuple[str, str | None]] = []
    sel_g = next((i for i, g in enumerate(groups) if g.unfolded
                  and any(t.id == selected_id for t in g.open + g.rest)), None)
    sel_open = sel_g is not None and sel in groups[sel_g].rows
    if len(groups) > body_rows or (len(groups) == body_rows and sel_open):
        # the span rows alone fill the body (D8): the page of groups that
        # holds the selection, its selected task under its span, and a count
        # of the rest — every row of it inside the body, so the selection is
        # always drawn (F-3)
        if body_rows <= 2:                 # no room for a page: the selection
            if sel_open:
                rows = ([(span_row(groups[sel_g]), None)] if body_rows == 2 else [])
                rows.append((task_row(sel), sel.id))
            else:
                rows = [(span_row(g), None) for g in groups[:body_rows]]
        else:
            keep = body_rows - 2
            i0 = 0 if sel_g is None else (sel_g // keep) * keep    # page-aligned
            page = range(i0, min(len(groups), i0 + keep))
            for i in page:
                rows.append((span_row(groups[i]), None))
                if i == sel_g and sel_open:
                    rows.append((task_row(sel), sel.id))
            rows.append((_pad(c(f"  +{len(groups) - len(page)} not shown", "mut"), w),
                         None))
    else:
        # the link mode's pin (D-528): when the selected group and the pinned one
        # cannot both be drawn whole, they share the rows left — the pinned group
        # half, the selection the rest — instead of each counting the other whole
        share: dict[int, int] = {}
        pin_g = next((i for i, g in enumerate(groups) if g.unfolded and pinned_id
                      and any(t.id == pinned_id for t in g.rows)), None)
        avail = body_rows - len(groups)
        if (pin_g is not None and sel_g is not None and pin_g != sel_g
                and len(groups[pin_g].rows) + len(groups[sel_g].rows) > avail):
            share[pin_g] = min(len(groups[pin_g].rows), max(0, avail // 2))
            share[sel_g] = avail - share[pin_g]
        for gi, g in enumerate(groups):
            shown, paged, hint = (list(g.rows) if g.unfolded else []), False, ""
            if g.unfolded:
                room = share.get(gi, body_rows - len(groups) - sum(
                    len(x.rows) for x in groups if x.unfolded and x is not g))
                if len(shown) > room:     # the selected group, taller than the body
                    if room < 1:          # only when groups == body and the
                        shown, paged = [], True   # selection is rest work: no row owed
                    else:
                        # pages of the rows left, less one for the hint row
                        # under the page (answer D9) when there are two or more
                        size = room - 1 if room >= 2 else room
                        ids = [t.id for t in shown]       # the page holds the selection,
                        i = (ids.index(selected_id) if selected_id in ids     # else the
                             else ids.index(pinned_id) if pinned_id in ids else 0)  # pin
                        first = (i // size) * size
                        if (selected_id in ids and pinned_id in ids
                                and abs(ids.index(pinned_id) - i) < size):
                            # the link's two rows in one group: a page that
                            # holds both, whenever one can (code review 006 M1)
                            hi = max(i, ids.index(pinned_id))
                            lo = min(i, ids.index(pinned_id))
                            if not first <= lo or not hi < first + size:
                                first = hi - size + 1
                        above, below = first, max(0, len(shown) - first - size)
                        shown, paged = shown[first:first + size], True
                        if room >= 2:
                            hint = " / ".join(p for p in (above and f"▲ {above} above",
                                                          below and f"▼ {below} below") if p)
            rows.append((span_row(g, paged), None))
            rows.extend((task_row(t), t.id) for t in shown)
            if hint:
                rows.append((_pad(c(escape(fit("  " + hint, w)), "dim"), w), None))

    if not groups:
        lines.append(_pad(c("  (nothing scheduled — press 'a' to add a task)", "dim"), w))
    field_x0 = label_w + 1
    bars: dict[str, tuple[int, int, int]] = {}
    for markup, tid in rows:
        lines.append(markup)
        y_row = len(lines) - 1
        if tid is not None:
            lane = lane_by_stop.get(tid)
            if line_map is not None:
                line_map[tid] = y_row
                if lane is not None:
                    for m in lane:
                        line_map[m.id] = y_row
            if hit_map is not None:
                if lane is not None:
                    for rec in _lane_marks(lane, selected_id, board, ax, today):
                        lead = next((m for m in rec.members if m.id == selected_id),
                                    rec.members[0])
                        _add_hit(hit_map, y_row, field_x0 + rec.start,
                                 field_x0 + rec.start + rec.length, "task", lead.id)
                    _add_hit(hit_map, y_row, 0, w, "task", tid)
                else:
                    _add_hit(hit_map, y_row, 0, w, "task", tid)
                    task_obj = board.task_by_id(tid)
                    if task_obj is not None:
                        bounds = _task_bar_bounds(task_obj, ax, field_x0)
                        if bounds is not None:
                            bars[tid] = (y_row, bounds[0], bounds[1])
    if hit_map is not None:
        hit_map["gantt"] = {
            "ax": ax,
            "label_w": label_w,
            "field_x0": field_x0,
            "field_w": field_w,
            "chip_w": chip_w,
            "bars": bars,
        }
    if strip:
        lines.insert(1 + GANTT_RULER_ROWS, strip)
        if line_map is not None:
            for tid in list(line_map):
                if line_map[tid] >= 1 + GANTT_RULER_ROWS:
                    line_map[tid] += 1
        if hit_map is not None:
            _shift_hit_map(hit_map, 1, min_y=1 + GANTT_RULER_ROWS)
    return lines, drawn, groups, ax


# ---------------------------------------------------------------------------
# view: GANTT · STAGES — the gantt with stages, the LOG band on the same axis
# and the lower half (batch 2026-12-17-batch-03, incG3, US-5703, variant A).
#
# `render_view`'s gantt branch is the ONE dispatcher (R-E3-3): a scope that
# holds a staged project draws `stage_gantt`; any other scope draws the
# shipped `render_gantt`, untouched (LLR-5721.4). The view reads I-G1-1
# (`models.project_stages`, `models.task_stage`) and I-G2-1 (`entries`) only,
# writes nothing, and paints every stored string as a literal cell.
# ---------------------------------------------------------------------------
STAGE_LEGEND = ("┣━┫ stage  ● on track  ▲ blocked  ✓ done  ○ upcoming   LOG: ● note  "
                "▲ roadblock  • follow-up  ◇ follow-up date  ┄ no follow-up  ✓ resolved  "
                "+ task   E entry")
STAGE_THREAD_MIN_ROWS = 45     # THREAD and the read-back need a frame this tall (LLR-5726.4)
STAGE_PAST_CAP_DAYS = 32       # a multi-project window looks back at most this far (LLR-5721.2)
# the stage axis's days are clamped to Python's date range less this much room for
# the one-day margins and a week window's Monday shift (LLR-5729.4, R-E5-5): a
# stored `0001-01-01` or `9999-12-31` never raises `OverflowError`
STAGE_AXIS_ROOM = timedelta(days=8)
THREAD_FOLLOW_MAX = 8          # the THREAD's latest follow-ups kept (LLR-5726.5)
RETRO_ROWS_MAX = 20            # the RETRO roadblock rows kept (LLR-5727.10)
READ_BACK_MAX = 60             # THE LOG, READ BACK lines kept (LLR-5727.10)
STAGE_NO_STAGE = "no stage"    # the group of a staged project's open tasks in no stage (R-E3-5)
STAGE_OWNERLESS = "no owner"
_STAGE_GLYPH = {"done": ("✓", "done"), "blocked": ("▲", "over"), "late": ("▲", "over"),
                "upcoming": ("○", "dim"), "on track": ("●", None)}
_STAGE_TOP_KINDS = ("roadblock", "note", "task")
_NO_STAGE_KEY = object()       # the `no stage` group in a fold's selected-stage test


class StageScoped(NamedTuple):
    """One project of the stage gantt's scope, with the board it lives on."""
    project: Project
    board_name: str
    board_colour: str
    mark: bool                 # the `▌` board mark before its project rows
    finished: bool


class StageScope(NamedTuple):
    """The stage gantt's scope (LLR-5727.1): `None` from `_stage_scope` is the
    stage-mode predicate's false."""
    active: tuple
    finished: tuple
    scoped: tuple              # every staged project in scope, composition order
    single: bool
    retro: bool
    focused: object            # the focused project, or None
    chip: object               # the head's chip: the board in scope's label


class _StageProj(NamedTuple):
    """One active project, read ONCE per frame (stages, entries, roadblocks)."""
    sc: StageScoped
    project: Project
    stages: tuple              # `Stage`s in stage order
    states: dict               # stage id -> display state
    top: tuple                 # the roadblock / note / task entries, stored order
    opens: tuple               # `Roadblock`s, stored order
    follows: dict              # roadblock id -> its follow-up entries, date order
    resolution: dict           # roadblock id -> its resolution entry
    tasks: dict                # stage id -> tasks in stage task order; None -> no stage
    goal: object               # the project's goal task, or None


def _plain_line(text) -> str:
    """A stored string as one plain line: control bytes removed, a tab and a
    newline read as one space each."""
    s = models.strip_controls(text if isinstance(text, str) else str(text))
    return s.replace("\t", " ").replace("\n", " ")


def _literal_cell(text, width: int, align: str = "left", *, pad: bool = True) -> str:
    """A stored string made paintable (E3-G3-9): `strip_controls`, tab/newline
    as one space, `fit` on the PLAIN string, then the shipped `_literal` —
    never `rich.markup.escape` — so `[`, `]` and a trailing `\\` print as typed.
    `pad=False` drops `fit`'s padding (the cut keeps its `…`)."""
    cut = fit(_plain_line(text), width, align)
    if not pad:
        cut = cut.rstrip(" ")
    return _literal(cut)


def _stage_cut(text, width: int) -> str:
    """The PLAIN cut of a stored string to at most `width` cells, unpadded."""
    return fit(_plain_line(text), width).rstrip(" ") if width > 0 else ""


def _stage_hue(project) -> str:
    colour = getattr(project, "color", None)
    return colour if colour in HEX else "violet"


def _stage_fit_row(markup: str, w: int) -> str:
    """A composed row exactly `w` cells: padded, or — only when a hostile value
    still overflows it — cut on its plain text (LLR-5728.3)."""
    if _pad_width(markup) > w:
        return c(_literal(fit(_strip(markup), w)), "mut")
    return _pad(markup, w)


def stage_order(project) -> tuple:
    """A project's stages in stage order: ascending start, an absent or
    unreadable start after the dated ones, ties in `project_stages` order."""
    return tuple(sorted(models.project_stages(project),
                        key=lambda s: (parse_iso(s.start) is None,
                                       parse_iso(s.start) or date.max)))


def _is_finished(board, project, today: date) -> bool:
    """At least one unarchived task, every unarchived task done, and no open
    roadblock (Definitions *Finished project*)."""
    ts = [t for t in board.tasks if t.project_id == project.id and not t.archived]
    return (bool(ts) and all(board.is_done(t) for t in ts)
            and not entries.open_roadblocks(project, today))


def _finish_date(project) -> date | None:
    """A project's latest stage end: its plan end, or its closed day when later."""
    days = []
    for st in models.project_stages(project):
        for value in (st.end, st.closed):
            d = parse_iso(value)
            if d is not None:
                days.append(d)
    return max(days) if days else None


def _goal_of(board, project):
    """The project's last non-archived milestone task in board task order."""
    ms = [t for t in board.tasks
          if t.project_id == project.id and t.milestone and not t.archived]
    return ms[-1] if ms else None


def _stage_scope(board, focus=None, show_archived: bool = False,
                 today: date | None = None) -> StageScope | None:
    """The stage gantt's scope (LLR-5727.1): the board in scope's unarchived
    staged projects in its own (composition) order — the open board, or batch
    5's `LensBoard` — or the one focused staged project; `None` when no staged
    project is in scope, the stage-mode predicate (E3-G3-5). Board name and
    colour come through `lens.origin` in a lens. Always the unfiltered board."""
    today = today or date.today()
    projects = [p for p in board.projects
                if not p.archived and models.project_stages(p)]
    focused = None
    if focus is not None:
        focused = next((p for p in projects if p.id == focus), None)
        if focused is None:
            return None
        projects = [focused]
    if not projects:
        return None
    lens_on = isinstance(board, LensBoard)
    label = getattr(board, "label", None)
    if isinstance(label, tuple) and len(label) == 2 and label[1] != "lens":
        own = (str(label[0]), str(label[1]))
    else:
        own = (name_for(board.path), "violet")
    out = []
    for p in projects:
        rec = origin(board, p) if lens_on else None
        bname, bcol = (rec.board_name, rec.board_colour) if rec is not None else own
        out.append(StageScoped(p, bname, bcol, lens_on, _is_finished(board, p, today)))
    single = len(out) == 1
    active = tuple(out) if single else tuple(s for s in out if not s.finished)
    finished = () if single else tuple(s for s in out if s.finished)
    return StageScope(active, finished, tuple(out), single, single and out[0].finished,
                      focused, label)


def _stage_state(board, project, stage, today: date, opens=None) -> str:
    """The display state (Definitions): blocked, done, upcoming, late, on track;
    an absent or unreadable date is guarded, never compared. `opens`, the
    project's open roadblocks already read, spares re-reading them per stage
    (the same answer as `entries.stage_blocked` for a stage of the project)."""
    blocked = (any(rb.entry.stage == stage.id for rb in opens) if opens is not None
               else entries.stage_blocked(project, stage.id, today))
    if blocked:
        return "blocked"
    if stage.state == "done":
        return "done"
    start, end = parse_iso(stage.start), parse_iso(stage.end)
    if start is not None and start > today:
        return "upcoming"
    if end is not None and end < today:
        return "late"
    return "on track"


def _stage_chip(stage, state: str, chip_w: int) -> str:
    """`✓` in `done` when done, else the plan end `<md>` in `over` when blocked
    or late and `mut` otherwise; blank when the end does not read."""
    if chip_w <= 0:
        return ""
    if state == "done":
        return c(fit("✓", chip_w, "right"), "done")
    end = parse_iso(stage.end)
    if end is None:
        return " " * chip_w
    return c(fit(entries.mon_d(end), chip_w, "right"),
             "over" if state in ("blocked", "late") else "mut")


def _stage_cells(ax: GanttAxis, stage, tone: str, today: date | None = None,
                 state: str | None = None, fill: str = "━",
                 form: bool = True) -> list[tuple[str, str]]:
    """A stage on the axis (LLR-5722.2/.3): `┣` at its start, `fill` (`━`; the
    Plan's `╍` for an estimated size, LLR-5842.1) through its plan end, `┫`
    there, in `tone`; past the plan end through its closed day the overrun `┅`
    and a closing `┫` in `soon`; `◂`/`▸` at a window edge; the today column
    left blank inside the span. No bar without both dates. A span that falls in one
    cell draws `┣┫` in that cell and the next (the cell before when it is the field's
    last) while `form` is on, i.e. where the stage owns its row (LLR-5907.1-.6)."""
    cells = [(" ", "dim")] * ax.w
    s, e = parse_iso(stage.start), parse_iso(stage.end)
    if s is None or e is None:
        return cells
    a0 = a = ax.cell(s)
    b0 = b = ax.end_cell(e)
    one = form and a == b and 0 <= a < ax.w and ax.w >= 2
    if one:
        a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)
    for x in range(max(0, a), min(ax.w, b + 1)):
        cells[x] = (fill, tone)
    if 0 <= a < ax.w:
        cells[a] = ("┣", tone)
    if 0 <= b < ax.w:
        cells[b] = ("┫", tone)
    reach = b0
    closed = parse_iso(stage.closed)
    if closed is not None and closed > e:
        z = ax.end_cell(closed)
        reach = z
        if one and z <= b:
            cells[b] = ("┫", "soon")
        else:
            for x in range(max(0, b + 1), min(ax.w, z + 1)):
                cells[x] = ("┅", "soon")
            if 0 <= z < ax.w:
                cells[z] = ("┫", "soon")
            b = z
    if a < 0:
        cells[0] = (OFF_LEFT, "mut")
    if b >= ax.w:
        cells[-1] = (OFF_RIGHT, "mut")
    if a0 < ax.tc <= reach and 0 <= ax.tc < ax.w:
        cells[ax.tc] = (" ", "dim")            # the today rule crosses the stage
    return cells


def stage_cells(ax: GanttAxis, start: date, end: date, tone: str, today: date,
                fill: str = "━", closed: date | None = None,
                form: bool = True) -> list[tuple[str, str]]:
    """The one bar drawing for two dates (batch 8, LLR-5842.1, LLR-5844.4/.5): a `Stage`
    stub over `_stage_cells`, so the Plan's bars are the stage gantt's own. `closed` is
    the optional day the overrun `┅` reaches (an active stage past its plan end)."""
    stub = models.Stage(id="plan", name="", start=start.isoformat(), end=end.isoformat(),
                        closed=closed.isoformat() if closed is not None else None)
    return _stage_cells(ax, stub, tone, today, None, fill, form)


MILESTONE_CLASS_SUFFIX = " · a milestone class"


def _board_cal_for(board, project_id: str | None, fallback):
    """The origin board's calendar for `project_id` on a `LensBoard`, else `fallback`."""
    cal_for = getattr(board, "calendar_for", None)
    if cal_for is not None and project_id is not None:
        return cal_for(project_id)
    return fallback


def silent_wd(next_iso: str | None, today: date, cal=None) -> int:
    """A roadblock's days without follow-up in working days (R-OWN-9-2, LLR-5960.1): the
    working days strictly after `next` and not after TODAY on `cal` (the default calendar
    when none is given), by the arithmetic seat, never a per-day walk (LLR-5960.5)."""
    nxt = parse_iso(next_iso)
    if nxt is None:
        return 0
    if cal is None:
        cal = models.default_calendar()
    return models._workdays_between(nxt, today, cal)


def _stage_proj(board, sc: StageScoped, today: date) -> _StageProj:
    """Read one active project once: its stages, states, entries and tasks."""
    p = sc.project
    stages = stage_order(p)
    opens = entries.open_roadblocks(p, today)
    states = {st.id: _stage_state(board, p, st, today, opens) for st in stages}
    every = entries.project_entries(p)
    top = tuple(e for e in every if e.kind in _STAGE_TOP_KINDS)
    follows: dict = {}
    resolution: dict = {}
    for e in every:
        if e.kind == "followup" and e.parent:
            follows.setdefault(e.parent, []).append(e)
        elif e.kind == "resolved" and e.parent and e.parent not in resolution:
            resolution[e.parent] = e
    for fs in follows.values():
        fs.sort(key=lambda x: x.at)
    ids = {st.id for st in stages}
    tasks: dict = {st.id: [] for st in stages}
    tasks[None] = []
    for t in board.tasks:
        if t.project_id != p.id or t.archived:
            continue
        sid = models.task_stage(p, t)
        if sid in ids:
            tasks[sid].append(t)
        elif not board.is_done(t):
            tasks[None].append(t)              # the `no stage` group: open work only

    def order(t):
        return (t.milestone, parse_iso(t.start_date) or date.max,
                parse_iso(t.due_date) or date.max)
    for ts in tasks.values():
        ts.sort(key=order)
    return _StageProj(sc, p, stages, states, top, opens, follows, resolution, tasks,
                      _goal_of(board, p))


def _stage_axis(projs, field_w: int, today: date, board) -> tuple[GanttAxis, dict]:
    """The window (LLR-5721.2): the stages (start to plan end or closed day),
    the entries' dates, the active goals and TODAY, one day's margin either
    side, no more than 32 days back when several projects; the smallest
    shipped scale holding it. Returns the axis and the goals' ruler marks."""
    days = [today]
    for sp in projs:
        for st in sp.stages:
            for value in (st.start, st.end, st.closed):
                d = parse_iso(value)
                if d is not None:
                    days.append(d)
        for e in sp.top:
            d = parse_iso(e.at)
            if d is not None:
                days.append(d)
        if sp.goal is not None and (d := parse_iso(sp.goal.due_date)) is not None:
            days.append(d)
    floor, ceiling = date.min + STAGE_AXIS_ROOM, date.max - STAGE_AXIS_ROOM
    days = [min(max(d, floor), ceiling) for d in days]
    lo = min(days) - timedelta(days=1)
    hi = max(days) + timedelta(days=1)
    if len(projs) > 1:
        lo = max(lo, today - timedelta(days=STAGE_PAST_CAP_DAYS))
    ax = gantt_axis(field_w, today, lo, hi, lo)
    marks: dict[int, tuple[str, str]] = {}
    for sp in projs:
        if sp.goal is not None and (d := parse_iso(sp.goal.due_date)) is not None:
            x = ax.cell(d)
            if 0 <= x < ax.w:
                # the goal is a milestone task: its glyph comes from the seat
                # (LLR-2604.2, batch 7 R-BE-7); its hue stays the project's (LLR-5721.5)
                glyph, _style, _chip = milestone_mark(sp.goal, board, today)
                marks[x] = (glyph, _stage_hue(sp.project))
    return ax, marks


def _stage_grow(ax: GanttAxis, geo, label: str, cells, chip: str, label_w: int,
                chip_w: int, w: int) -> str:
    """One gantt/LOG row: label, gutter, the field over its ground, the chip."""
    guides, weekends = geo
    out = _pad(label, label_w) + " " + _gantt_field(cells, ax, guides, weekends)
    if chip_w:
        out += " " + chip
    return _pad(out, w)


def _stage_mark(sc: StageScoped) -> str:
    return f"[{board_hex(sc.board_colour)}]▌[/]" if sc.mark else ""


def _stage_title(task: Task, width: int, selected: bool) -> str:
    """A task title cell: the literal cell of the title (and its `↗`), linked,
    reverse when selected — the shipped `_title_piece` over a cleaned cut."""
    suffix = " ↗" if first_valid_url(task) else ""
    return _title_piece(task, fit(_plain_line(task.title + suffix), width), selected)


def _stage_gantt_rows(projs, board, ax: GanttAxis, geo, label_w: int, chip_w: int,
                      w: int, fold: int, sel, rows: dict, top: int, today: date,
                      query: str | None = None, tids: dict | None = None) -> list[str]:
    """The gantt body at `fold` (LLR-5721.3, LLR-5728.1, LLR-5728.5): per active
    project its span row (not selectable), its stage rows and the tasks under
    each in stage task order, then its `no stage` group (R-E3-5); under a query
    only matching tasks, and no rows for a project with none. Each stage row's
    `("stage", project_id, stage_id)` and task row's `("task", task_id)` go to
    `rows` at its frame index (`top` + its index here)."""
    out: list[str] = []
    sel_stage = None
    if isinstance(sel, tuple) and sel:
        if sel[0] == "stage" and len(sel) == 3:
            sel_stage = (sel[1], sel[2])
        elif sel[0] == "task" and len(sel) == 2:
            t = board.task_by_id(sel[1])
            p = board.project_by_id(t.project_id) if t is not None else None
            if p is not None:
                sid = models.task_stage(p, t)
                sel_stage = (p.id, sid if sid is not None else _NO_STAGE_KEY)

    def add(markup: str, key=None, tid: str | None = None) -> None:
        if key is not None:
            rows[top + len(out)] = key
        if tid is not None and tids is not None:
            tids[tid] = top + len(out)
        out.append(markup)

    def task_row(sp: _StageProj, t: Task) -> str:
        hue = _stage_hue(sp.project)
        on = sel == ("task", t.id)
        if t.milestone:
            # the glyph from the seat (LLR-2604.2, R-BE-7); the stage rows keep the project hue
            glyph, _style, _chip = milestone_mark(t, board, today)
            label = "     " + c(glyph, hue) + " " + _stage_title(t, label_w - 7, on)
            cells = gantt_milestone_cells(t, board, ax, today)
            chip = gantt_due_chip(t.due_date, today, chip_w, board, task=t)
        elif board.is_done(t):
            label = "     " + c(_stage_title(t, label_w - 6, on), "reached")
            cells = _gantt_done_bar(t, board, ax)
            chip = c(fit("✓", chip_w, "right"), "reached") if chip_w else ""
        else:
            mark = c("▲", "over") if t.blocked else " "
            label = "    " + mark + _stage_title(t, label_w - 6, on)
            cells = _gantt_bar(t, board, ax, set(), 0)
            chip = gantt_due_chip(t.due_date, today, chip_w, board, task=t)
        return _stage_grow(ax, geo, label, cells, chip, label_w, chip_w, w)

    for sp in projs:
        p, hue = sp.project, _stage_hue(sp.project)
        tasks = sp.tasks
        if query:
            tasks = {k: [t for t in ts if matches(t, board, query)] for k, ts in tasks.items()}
            if not any(tasks.values()):
                continue
        n_done = sum(1 for st in sp.stages if sp.states[st.id] == "done")
        blocked = sum(1 for st in sp.stages if sp.states[st.id] == "blocked")
        hidden = n_done if fold >= 4 else 0
        tail_plain = (f" ▲{blocked}" if blocked else "") + (f" ✓{hidden}" if hidden else "")
        tail = ((c(f" ▲{blocked}", "over") if blocked else "")
                + (c(f" ✓{hidden}", "done") if hidden else ""))
        mark = _stage_mark(sp.sc)
        lw = label_w - (1 if mark else 0)
        room = lw - 2 - vis(tail_plain)
        info_tag = (c(" · info", "mut")
                    if project_has_info(p) and vis(p.name) + 7 <= room else "")
        name = c(_literal_cell(p.name, room - (7 if info_tag else 0), pad=False), hue, bold=True)
        label = mark + c("▾ ", hue) + name + info_tag + tail
        cells = _gantt_span(p, ax, board.project_progress(p.id, False), 0)
        chip = (c(fit("✓", chip_w, "right"), "done") if sp.sc.finished and chip_w
                else gantt_due_chip(p.due_date, today, chip_w, board, project_id=p.id))
        add(_stage_grow(ax, geo, label, cells, chip, label_w, chip_w, w))
        for st in sp.stages:
            state = sp.states[st.id]
            if fold >= 4 and state == "done":
                continue
            ts = tasks.get(st.id, [])
            show = (fold == 0 or (fold == 1 and state != "done")
                    or (fold == 2 and (sel_stage == (p.id, st.id)
                                       or (sel_stage is None and state == "blocked"))))
            g, gt = _STAGE_GLYPH[state]
            folded = f" {len(ts)}▸" if (not show and ts) else ""
            room = label_w - 4 - vis(folded)
            sname = c(_literal_cell(st.name, room, pad=False),
                      "reached" if state == "done" else hue,
                      bold=state in ("blocked", "on track"))
            if sel == ("stage", p.id, st.id):
                sname = f"[reverse]{sname}[/reverse]"
            slabel = "  " + c(g, gt or hue) + " " + sname + (c(folded, "dim") if folded else "")
            tone = {"done": "reached", "blocked": "over"}.get(state, hue)
            add(_stage_grow(ax, geo, slabel, _stage_cells(ax, st, tone, today, state),
                            _stage_chip(st, state, chip_w), label_w, chip_w, w),
                key=("stage", p.id, st.id))
            if show:
                for t in ts:
                    add(task_row(sp, t), key=("task", t.id), tid=t.id)
        loose = tasks.get(None, [])
        if loose:
            show = fold <= 1 or (fold == 2 and sel_stage == (p.id, _NO_STAGE_KEY))
            folded = "" if show else f" {len(loose)}▸"
            nlabel = "  " + c("·", "dim") + " " + c(STAGE_NO_STAGE + folded, "dim")
            add(_stage_grow(ax, geo, nlabel, [(" ", "dim")] * ax.w,
                            " " * chip_w, label_w, chip_w, w))
            if show:
                for t in loose:
                    add(task_row(sp, t), key=("task", t.id), tid=t.id)
    return out


def _log_run(cells, ax: GanttAxis, a: date | None, b: date | None, glyph: str,
             tone: str) -> None:
    """Cells from day `a` through day `b`, clipped to the field."""
    if a is None or b is None:
        return
    for x in range(max(0, ax.cell(a)), min(ax.w, ax.end_cell(b) + 1)):
        cells[x] = (glyph, tone)


def _log_put(cells, ax: GanttAxis, d: date | None, glyph: str, tone: str) -> None:
    """One mark on a day's cell; nothing for a day outside the field."""
    if d is None:
        return
    x = ax.cell(d)
    if 0 <= x < len(cells):
        cells[x] = (glyph, tone)


def _log_point_marks(cells, ax: GanttAxis, entry) -> None:
    """One closed point (LLR-5723.2): a note `●` in `hd`, a task `+` in `sky`."""
    d = parse_iso(entry.at)
    if entry.kind == "note":
        _log_put(cells, ax, d, "●", "hd")
    elif entry.kind == "task":
        _log_put(cells, ax, d, "+", "sky")


def _log_block_marks(cells, ax: GanttAxis, roadblock, follows, today: date) -> None:
    """One OPEN roadblock's lane (LLR-5723.3): `▲` at its opening, `━` through
    the day before TODAY (through the missed date while silent), `•` at each
    follow-up, `◇` at the next date (`soon` today, `ink` after); while silent
    `┄` from the missed date through the day before TODAY and `◇` in `over`."""
    o, nxt = parse_iso(roadblock.opened), parse_iso(roadblock.next)
    yesterday = today - timedelta(days=1)
    if roadblock.silent_days is not None and nxt is not None:
        _log_run(cells, ax, o, nxt, "━", "over")
        _log_run(cells, ax, nxt, yesterday, "┄", "over")
        _log_put(cells, ax, nxt, "◇", "over")
    else:
        _log_run(cells, ax, o, yesterday, "━", "over")
        if nxt is not None and nxt >= today:
            _log_put(cells, ax, nxt, "◇", "soon" if nxt == today else "ink")
    for f in follows:
        _log_put(cells, ax, parse_iso(f.at), "•", "over")
    _log_put(cells, ax, o, "▲", "over")


def _log_cells(ax: GanttAxis, sp: _StageProj, items) -> list[tuple[str, str]]:
    """A LOG row's closed entries (LLR-5723.2): each resolved roadblock as its
    life — `─` in `reached` through its resolution, `•` at its follow-ups,
    `△` in `mut` at its opening, `✓` in `done` at its resolution — under the
    notes and tasks, which win a shared day."""
    cells = [(" ", "dim")] * ax.w
    for e in items:
        if e.kind != "roadblock":
            continue
        o = parse_iso(e.at)
        res = sp.resolution.get(e.id)
        r = parse_iso(res.at) if res is not None else None
        _log_run(cells, ax, o, r, "─", "reached")
        for f in sp.follows.get(e.id, ()):
            _log_put(cells, ax, parse_iso(f.at), "•", "reached")
        _log_put(cells, ax, o, "△", "mut")
        _log_put(cells, ax, r, "✓", "done")
    for e in items:
        _log_point_marks(cells, ax, e)
    return cells


def _log_rows(projs, ax: GanttAxis, geo, label_w: int, chip_w: int, w: int, sel,
              today: date, cal=None, cals=None) -> list[str]:
    """The LOG band (LLR-5723.1): one row per stage holding an entry (one
    project) or per project (several), its closed entries on their days and
    its entry count; one lane per open roadblock right under it."""
    out: list[str] = []

    def lane(sp: _StageProj, rb) -> str:
        cells = [(" ", "dim")] * ax.w
        _log_block_marks(cells, ax, rb, sp.follows.get(rb.entry.id, ()), today)
        text = c(_literal_cell(rb.entry.text, label_w - 7), "over")
        if sel == ("entry", sp.project.id, rb.entry.id):
            text = f"[reverse]{text}[/reverse]"
        label = "    " + c("▲ ", "over") + text
        if not chip_w:
            chip = ""
        elif rb.silent_days is not None:
            pcal = cals.get(sp.project.id, cal) if cals is not None else cal
            chip = c(fit(f"{silent_wd(rb.next, today, pcal)}wd", chip_w, "right"), "over",
                     bold=True)
        else:
            chip = c(fit("open", chip_w, "right"), "mut")
        return _stage_grow(ax, geo, label, cells, chip, label_w, chip_w, w)

    def count(n: int) -> str:
        return c(fit(str(n), chip_w, "right"), "dim") if chip_w else ""

    if len(projs) == 1:
        sp = projs[0]
        hue = _stage_hue(sp.project)
        open_ids = {rb.entry.id for rb in sp.opens}
        for st in sp.stages:
            es = [e for e in sp.top if e.stage == st.id]
            if not es:
                continue
            tone = "reached" if sp.states[st.id] == "done" else hue
            label = "  " + c(_literal_cell(st.name, label_w - 3), tone)
            cells = _log_cells(ax, sp, [e for e in es if e.id not in open_ids])
            out.append(_stage_grow(ax, geo, label, cells, count(len(es)), label_w, chip_w, w))
            out += [lane(sp, rb) for rb in sp.opens if rb.entry.stage == st.id]
        return out
    for sp in projs:
        hue = _stage_hue(sp.project)
        open_ids = {rb.entry.id for rb in sp.opens}
        label = (_stage_mark(sp.sc) + " "
                 + c(_literal_cell(sp.project.name, label_w - 3), hue))
        cells = _log_cells(ax, sp, [e for e in sp.top if e.id not in open_ids])
        out.append(_stage_grow(ax, geo, label, cells, count(len(sp.top)), label_w, chip_w, w))
        out += [lane(sp, rb) for rb in sp.opens]
    return out


def _frame_rule(title: str, width: int, right: str = "") -> str:
    """A section rule `── <title> ───…── <right> ──` exactly `width` cells in
    `frame`; the right part goes first, then the title is cut, when tight."""
    head = c("── ", "frame") + title + " "
    tail = (" " + right + c(" ──", "frame")) if right else ""
    hv, tv = _pad_width(head), _pad_width(tail)
    if hv + tv > width:
        tail, tv = "", 0
    if hv > width:
        head = (c("── ", "frame")
                + c(_literal(fit(_strip(title), max(0, width - 4))), "bright", bold=True) + " ")
        hv = _pad_width(head)
    return _stage_fit_row(head + c("─" * max(0, width - hv - tv), "frame") + tail, width)


def _stage_legend(width: int) -> str:
    """The pinned one-line legend, fitted to the width in `dim` (LLR-5728.2)."""
    return c(fit(STAGE_LEGEND, width), "dim")


def _stage_stage_name(sp: _StageProj, sid) -> str:
    st = next((s for s in sp.stages if s.id == sid), None)
    return st.name if st is not None else STAGE_NO_STAGE


def _owner_text(owner) -> str:
    return f"@{owner}" if owner else STAGE_OWNERLESS


def _owner_display(people, owner) -> str:
    """`<name> <<email>>`, the name alone, `@<handle>` when the directory does
    not hold it, `no owner` when there is no owner."""
    if not owner:
        return STAGE_OWNERLESS
    person = (people or {}).get(owner)
    if person is None:
        return f"@{owner}"
    email = getattr(person, "email", "") or ""
    return f"{person.name} <{email}>" if email else person.name


def _person_name(people, handle) -> str:
    person = (people or {}).get(handle)
    return person.name if person is not None else f"@{handle}"


def _roadblock_order(projs, today: date) -> list:
    """Open roadblocks (Definitions *Roadblock order*): the silent first by
    descending silent days, then the followed by ascending days to their next
    follow-up (none last); ties keep entry order."""
    items = [(sp, rb) for sp in projs for rb in sp.opens]

    def key(item):
        rb = item[1]
        if rb.silent_days is not None:
            return (0, -rb.silent_days, 0)
        nxt = parse_iso(rb.next)
        return (1, 0, (nxt - today).days) if nxt is not None else (1, 1, 0)
    return sorted(items, key=key)


def _follow_words(rb, today: date) -> tuple[str, str]:
    """The follow-up words of a followed roadblock and their tone."""
    nxt = parse_iso(rb.next)
    if nxt is None:
        return "no follow-up date", "soon"
    if nxt > today:
        return f"next {entries.day_label(nxt)}", "mut"
    if nxt == today:
        return "follow-up today", "soon"
    return "followed · no next date", "soon"


def _roadblock_row(sp: _StageProj, rb, width: int, owner_w: int, selected: bool,
                   today: date, people, cal=None) -> str:
    """One OPEN ROADBLOCKS row (LLR-5724.2-.4), responsive at 180+, 100-179
    and below 100 columns, exactly `width` cells."""
    e = rb.entry
    where = f"{_stage_stage_name(sp, e.stage)} · {sp.project.name}"
    opened = parse_iso(rb.opened)
    cal_use = cal if cal is not None else models.default_calendar()
    age = max(0, models._workdays_between(opened, today, cal_use)) if opened is not None else 0
    since = f"since {entries.day_label(opened)} · {age}wd" if opened is not None else "since ?"
    if e.owner:
        owner = c(_literal_cell(_owner_text(e.owner), owner_w), "ink")
    else:
        owner = c(fit(STAGE_OWNERLESS, owner_w), "over", bold=True)
    wide, narrow = width >= 180, width < 100
    fol_w = 21 if narrow else 31          # 21: ` NO FOLLOW-UP · 99wd ` whole (LLR-5961.3)
    if rb.silent_days is not None:
        word = f" NO FOLLOW-UP · {silent_wd(rb.next, today, cal_use)}wd "
        if vis(word) > fol_w:
            word = fit(word, fol_w)
        fol = f"[b reverse {HEX['over']}]{word}[/]"
        nxt = parse_iso(rb.next)
        if not narrow and nxt is not None:
            was = f" was {entries.mon_d(nxt)}"
            if vis(word) + vis(was) <= fol_w:
                fol += c(was, "over")
        fol = _pad(fol, fol_w)
    else:
        words, tone = _follow_words(rb, today)
        fol = c(fit(words, fol_w), tone)
    mid = c(fit(since, 22 if not wide else 24), "mut")
    fs = sp.follows.get(e.id, ())
    last = (f"last {entries.mon_d(parse_iso(fs[-1].at))}: {fs[-1].text}"
            if fs and parse_iso(fs[-1].at) is not None else "no follow-up yet")
    if e.stakeholders:
        last += "  +" + ", ".join(_person_name(people, h) for h in e.stakeholders)

    def title(n: int) -> str:
        body = c(_literal_cell(e.text, n), "bright", bold=True)
        return f"[reverse]{body}[/reverse]" if selected else body
    glyph = " " + c("▲", "over") + " "
    if wide:
        row = (glyph + title(40) + "  " + c(_literal_cell(where, 28), "mut") + "  " + owner
               + "  " + mid + "  " + fol)
    elif not narrow:
        rest = (c(_literal_cell(where, 20), "mut") + "  " + owner + "  " + mid + "  " + fol)
        tw = min(26, max(1, width - (5 + _pad_width(rest))))
        row = glyph + title(tw) + "  " + rest
    else:
        rest = owner + "  " + mid + "  " + fol
        tw = max(1, width - (5 + _pad_width(rest)))
        return _stage_fit_row(glyph + title(tw) + "  " + rest, width)
    room = width - _pad_width(row) - 2
    if room > 4:
        row += "  " + c(_literal_cell(last, room, pad=False), "mut")
    return _stage_fit_row(row, width)


def _roadblock_rows(projs, width: int, sel, rows: dict, top: int, today: date,
                    people, cal=None, cals=None) -> list[str]:
    """OPEN ROADBLOCKS (LLR-5724.1): the rule with its counts, one row per open
    roadblock in roadblock order — each `("entry", project_id, entry_id)` into
    `rows` at its frame index — or `   none open`."""
    order = _roadblock_order(projs, today)
    n_open = len(order)
    silent = sum(1 for _sp, rb in order if rb.silent_days is not None)
    title = (c(f"OPEN ROADBLOCKS {n_open}", "bright", bold=True)
             + (c(f" · {silent} without follow-up", "over", bold=True) if silent
                else c(" · all followed up", "done")))
    out = [_frame_rule(title, width,
                       c("owner · open since · next follow-up · last note", "dim"))]
    if not order:
        out.append(_pad(c("   none open", "dim"), width))
        return out
    owner_w = 15 if any(not rb.entry.owner for _sp, rb in order) else 8
    for sp, rb in order:
        key = ("entry", sp.project.id, rb.entry.id)
        rows[top + len(out)] = key
        pcal = cals.get(sp.project.id, cal) if cals is not None else cal
        out.append(_roadblock_row(sp, rb, width, owner_w, sel == key, today, people, pcal))
    return out


def _ahead_line(projs, width: int, today: date, board) -> str:
    """AHEAD (LLR-5725.1/.2): from TODAY on, the open roadblocks' next
    follow-ups, the non-done stages' starts and ends and the goals, by date
    (a goal first on a shared day), as many whole pieces as fit `width - 1`."""
    ev = []
    for sp in projs:
        hue = _stage_hue(sp.project)
        for rb in sp.opens:
            nxt = parse_iso(rb.next)
            if nxt is not None and nxt >= today:
                ev.append((nxt, 1, c("◇", "ink"),
                           f"follow-up «{rb.entry.text}» {_owner_text(rb.entry.owner)}", "ink"))
        for st in sp.stages:
            state = sp.states[st.id]
            if state == "done":
                continue
            start = parse_iso(st.start)
            if start is not None and start > today:
                ev.append((start, 1, c("┣", hue), f"{st.name} starts", "mut"))
            ends = [d for d in (parse_iso(st.end), parse_iso(st.closed)) if d is not None]
            end = max(ends) if ends else None
            if end is not None and end >= today:
                blk = state == "blocked"
                ev.append((end, 1, c("┫", "over" if blk else hue),
                           f"{st.name} ends" + (" · blocked" if blk else ""),
                           "over" if blk else "mut"))
        g = sp.goal
        due = parse_iso(g.due_date) if g is not None else None
        if due is not None and due >= today:
            # the goal's glyph from the seat (LLR-2604.2, R-BE-7), in the project hue
            glyph, _style, _chip = milestone_mark(g, board, today)
            ev.append((due, 0, c(glyph, hue), f"{g.title} · {sp.project.name}", "bright"))
    ev.sort(key=lambda x: (x[0], x[1]))
    out = c(" AHEAD ", "bright", bold=True)
    used = vis(" AHEAD ")
    for d, _rank, glyph, words, tone in ev:
        when = f"  {entries.day_label(d)} "
        plain = _plain_line(words)
        n = vis(when) + 1 + 1 + vis(plain)
        if used + n > width - 1:
            break
        out += c(when, "accent") + glyph + c(" " + _literal(plain), tone)
        used += n
    return _pad(out, width)


def _thread_lines(projs, sel, width: int, height: int, today: date, people,
                  cal=None, cals=None) -> list[str]:
    """THREAD (LLR-5726.1-.5), on frames at least 45 rows tall: the selected
    roadblock, else the most urgent open one, else the longest held; its
    opening, at most its 8 latest follow-ups, its silence, resolution or next
    date, and its stakeholders the directory holds."""
    if height < STAGE_THREAD_MIN_ROWS:
        return []
    blocks = [(sp, e) for sp in projs for e in sp.top if e.kind == "roadblock"]
    if not blocks:
        return []
    pick = None
    if isinstance(sel, tuple) and len(sel) == 3 and sel[0] == "entry":
        pick = next(((sp, e) for sp, e in blocks
                     if sp.project.id == sel[1] and e.id == sel[2]), None)
    if pick is None:
        order = _roadblock_order(projs, today)
        if order:
            pick = (order[0][0], order[0][1].entry)
        else:
            def held(item):
                sp, e = item
                o, r = parse_iso(e.at), sp.resolution.get(e.id)
                r = parse_iso(r.at) if r is not None else None
                if o is None or r is None:
                    return -1
                pcal = cals.get(sp.project.id, cal) if cals is not None else cal
                if pcal is None:
                    pcal = models.default_calendar()
                return max(0, models._workdays_between(o, r, pcal))
            pick = max(blocks, key=held)
    sp, e = pick
    rb = next((r for r in sp.opens if r.entry.id == e.id), None)
    pcal = cals.get(sp.project.id, cal) if cals is not None else cal
    head = (c("THREAD", "bright", bold=True)
            + c(_literal(_plain_line(f" · «{e.text}» · {_stage_stage_name(sp, e.stage)}"
                                     f" · {sp.project.name}")), "mut"))
    out = [" " * width, _frame_rule(head, width)]
    room = max(0, width - 17)

    def ln(d, glyph: str, tone: str, words: str, wtone: str = "ink") -> str:
        day = entries.day_label(d) if d is not None else ""
        return _stage_fit_row("   " + c(fit(day, 11), "mut") + " " + c(glyph, tone) + " "
                              + c(_literal_cell(words, room, pad=False), wtone), width)

    out.append(ln(parse_iso(e.at), "▲", "over",
                  (f"opened · owner {_owner_display(people, e.owner)}" if e.owner
                   else f"opened · {STAGE_OWNERLESS}")))
    fs = list(sp.follows.get(e.id, ()))
    more = max(0, len(fs) - THREAD_FOLLOW_MAX)
    if more:
        out.append(_pad(c(f"   … +{more} more", "dim"), width))
        fs = fs[more:]
    for f in fs:
        out.append(ln(parse_iso(f.at), "•", "over", f.text))
    res = sp.resolution.get(e.id)
    nxt = parse_iso(rb.next) if rb is not None else None
    if rb is not None and rb.silent_days is not None:
        out.append(ln(nxt, "◇", "over", "follow-up was due · nothing written since · "
                      f"{silent_wd(rb.next, today, pcal)}wd", "over"))
    elif res is not None:
        out.append(ln(parse_iso(res.at), "✓", "done", res.text, "done"))
    elif nxt is not None and nxt >= today:
        out.append(ln(nxt, "◇", "ink", "next follow-up"))
    for h in e.stakeholders:
        person = (people or {}).get(h)
        if person is None:
            continue
        rest = "".join(f" · {x}" for x in (person.role, getattr(person, "email", ""))
                       if x)
        name = _stage_cut(person.name, room)
        tail = _stage_cut(rest, room - vis(name))
        out.append(_stage_fit_row(" " * 15 + c("+ ", "accent") + c(_literal(name), "bright")
                                  + c(_literal(tail), "mut"), width))
    return out


def _retro_facts(board, project, today: date, cal=None) -> list[tuple[str, str]]:
    """RETRO facts (LLR-5727.4, LLR-6012.1/.2): the roadblock count and total
    held working days, the longest, each stage closed after its plan by at least
    one working day, and each lesson note."""
    cal_use = (cal if cal is not None
               else _board_cal_for(board, project.id, models.board_calendar(board)))
    every = entries.project_entries(project)
    res = {}
    for e in every:
        if e.kind == "resolved" and e.parent and e.parent not in res:
            res[e.parent] = e
    blocks = [e for e in every if e.kind == "roadblock"]

    def held(e) -> int:
        o, r = parse_iso(e.at), res.get(e.id)
        r = parse_iso(r.at) if r is not None else None
        return max(0, models._workdays_between(o, r, cal_use)) if (o is not None and r is not None) else 0
    total = sum(held(e) for e in blocks if e.id in res)
    out = [(f"{len(blocks)} roadblocks · {total} wd blocked in total", "ink")]
    if blocks:
        longest = max(blocks, key=held)
        out.append((f"longest: «{longest.text}» · {held(longest)}wd · "
                    f"{_owner_text(longest.owner)}", "mut"))
    for st in stage_order(project):
        end, closed = parse_iso(st.end), parse_iso(st.closed)
        if end is not None and closed is not None and closed > end:
            slip = models._workdays_between(end, closed, cal_use)
            if slip > 0:
                out.append((f"{st.name} ended {entries.mon_d(closed)}, {slip} "
                            f"wd after its plan ({entries.mon_d(end)})", "soon"))
    for e in every:
        if e.kind == "note" and e.text.casefold().startswith(("lección", "leccion")):
            out.append((e.text, "accent"))
    return out


def _retro_rows(board, sp: _StageProj, width: int, height: int, sel, rows: dict,
                top: int, today: date, cal=None) -> list[str]:
    """The read-back of a single finished project (LLR-5727.4/.5/.10): the RETRO
    rule and facts, one row per roadblock (at most 20, then `… +K more`) — each
    `("entry", project_id, entry_id)` into `rows` — and on frames at least 45
    rows tall THE LOG, READ BACK (at most 60 lines, then `… +K more`)."""
    p = sp.project
    cal_use = (cal if cal is not None
               else _board_cal_for(board, p.id, models.board_calendar(board)))
    fin = _finish_date(p)
    head = (c("RETRO", "bright", bold=True)
            + c(_literal(_plain_line(f" · {p.name} finished "
                                     f"{entries.day_label(fin) if fin else ''}".rstrip())),
                "mut"))
    out = [_frame_rule(head, width)]
    for words, tone in _retro_facts(board, p, today, cal_use):
        out.append(_stage_fit_row("   " + c(_literal_cell(words, width - 3, pad=False), tone),
                                  width))
    blocks = [e for e in sp.top if e.kind == "roadblock"]
    wide, narrow = width >= 180, width < 100
    owner_w = 15 if any(not e.owner for e in blocks) else 8
    for e in blocks[:RETRO_ROWS_MAX]:
        key = ("entry", p.id, e.id)
        rows[top + len(out)] = key
        res = sp.resolution.get(e.id)
        o = parse_iso(e.at)
        r = parse_iso(res.at) if res is not None else None
        held = max(0, models._workdays_between(o, r, cal_use)) if (o is not None and r is not None) else 0
        mid = (f"{entries.mon_d(o) if o else '?'} → {entries.mon_d(r) if r else 'open'}"
               f" · held {held}wd")
        nf = len(sp.follows.get(e.id, ()))
        fol = c(fit(f"{nf} follow-up{'' if nf == 1 else 's'}", 14), "dim")
        owner = (c(_literal_cell(_owner_text(e.owner), owner_w), "ink") if e.owner
                 else c(fit(STAGE_OWNERLESS, owner_w), "over", bold=True))
        where = f"{_stage_stage_name(sp, e.stage)} · {p.name}"
        glyph = " " + (c("✓", "done") if res is not None else c("▲", "over")) + " "

        def title(n: int) -> str:
            body = c(_literal_cell(e.text, n), "ink")
            return f"[reverse]{body}[/reverse]" if sel == key else body
        mid_m = c(fit(mid, 26), "mut")
        if wide:
            row = (glyph + title(40) + "  " + c(_literal_cell(where, 28), "mut") + "  "
                   + owner + "  " + mid_m + "  " + fol)
        elif not narrow:
            rest = (c(_literal_cell(where, 16), "mut") + "  " + owner + "  " + mid_m
                    + "  " + fol)
            row = glyph + title(min(26, max(1, width - (5 + _pad_width(rest))))) + "  " + rest
        else:
            rest = owner + "  " + mid_m + "  " + fol
            row = glyph + title(max(1, width - (5 + _pad_width(rest)))) + "  " + rest
        room = width - _pad_width(row) - 2
        if not narrow and room > 4 and res is not None:
            row += "  " + c(_literal_cell("✓ " + res.text, room, pad=False), "done")
        out.append(_stage_fit_row(row, width))
    if len(blocks) > RETRO_ROWS_MAX:
        out.append(_pad(c(f"   … +{len(blocks) - RETRO_ROWS_MAX} more", "dim"), width))
    if height < STAGE_THREAD_MIN_ROWS:
        return out
    out += [" " * width, _frame_rule(c("THE LOG, READ BACK", "bright", bold=True), width)]
    glyphs = {"roadblock": ("▲", "over"), "note": ("●", "hd"), "task": ("+", "sky")}
    total = sum(1 + (len(sp.follows.get(e.id, ())) + (1 if e.id in sp.resolution else 0)
                     if e.kind == "roadblock" else 0) for e in sp.top)
    lines: list[str] = []

    def day(value) -> str:
        d = parse_iso(value)
        return c(fit(entries.day_label(d) if d is not None else "", 11), "mut")
    for e in sorted(sp.top, key=lambda x: x.at):
        if len(lines) >= READ_BACK_MAX:
            break
        g, gt = glyphs[e.kind]
        room = width - 17
        text = _stage_cut(e.text, room)
        tail = _stage_cut(f"  · {_stage_stage_name(sp, e.stage)}", room - vis(text))
        lines.append(_stage_fit_row("   " + day(e.at) + " " + c(g, gt) + " "
                                    + c(_literal(text), "ink") + c(_literal(tail), "dim"),
                                    width))
        if e.kind != "roadblock":
            continue
        subs = [(f, "• ", "mut") for f in sp.follows.get(e.id, ())]
        if e.id in sp.resolution:
            subs.append((sp.resolution[e.id], "✓ ", "done"))
        for f, mark, tone in subs:
            if len(lines) >= READ_BACK_MAX:
                break
            lines.append(_stage_fit_row("   " + day(f.at) + "   " + c(mark, tone)
                                        + c(_literal_cell(f.text, width - 19, pad=False),
                                            tone), width))
    out += lines[:READ_BACK_MAX]
    if total > READ_BACK_MAX:
        out.append(_pad(c(f"   … +{total - READ_BACK_MAX} more", "dim"), width))
    return out


def _stage_board_chip(label) -> str:
    """The head's scope chip as the shipped `board_chip` draws it — the board's
    name, or the lens's words — with its stored words as literal cells
    (LLR-5729.3): identical bytes for a plain name, one `\\` for a trailing one."""
    if not label:
        return ""
    if len(label) == 2 and label[1] == "lens":
        word, _, rest = str(label[0]).partition(" · ")
        return (f"[b {HEX['lens-chip']}] {_literal(_plain_line(word))} [/]"
                f"[{HEX['mut']}] {_literal(_plain_line(rest))} [/] ")
    name, colour = label
    return (f"[b #0d1117 on {board_hex(colour)}] "
            f"{_literal(fit(_board_name(_plain_line(name)), 24).rstrip())} [/] ")


def _stage_summary(projs) -> str:
    """The head's right: `▲<B> blocked stage(s) · <N> open roadblock(s) · <S>
    without follow-up`, each part but the open count only when non-zero."""
    blocked = sum(1 for sp in projs for st in sp.stages if sp.states[st.id] == "blocked")
    n_open = sum(len(sp.opens) for sp in projs)
    silent = sum(1 for sp in projs for rb in sp.opens if rb.silent_days is not None)
    bits = []
    if blocked:
        bits.append(c(f"▲{blocked} blocked stage{'s' if blocked > 1 else ''}", "over",
                      bold=True))
    bits.append(c(f"{n_open} open roadblock{'s' if n_open != 1 else ''}",
                  "ink" if n_open else "dim"))
    if silent:
        bits.append(c(f"{silent} without follow-up", "over", bold=True))
    return c(" · ", "dim").join(bits)


def stage_gantt(board, scope: StageScope, sel, today: date | None, width: int, height: int,
                search_query: str | None = None, line_map: dict | None = None,
                hit_map: dict | None = None
                ) -> tuple[Text, dict]:
    """THE GANTT WITH STAGES (HLR-5721..5729): the head, the shipped two-row
    ruler on the stage window, the gantt rows at the first fold that fits, the
    LOG band, the lower half — OPEN ROADBLOCKS and AHEAD (and THREAD at 45 rows
    or more), or a finished project's RETRO — the finished lines and the pinned
    legend; every line exactly the width; nothing dropped when the frame is
    taller than `height` (the viewport scrolls). Returns the frame and its row
    map (frame line -> `stage_sel` key, R-E3-3); drawn task rows go to
    `line_map`. A `/` query filters only the task rows."""
    today = today or date.today()
    sel = tuple(sel) if isinstance(sel, (list, tuple)) and sel else None
    w = _clamp_width(width)
    h = height or 24
    label_w, chip_w, field_w = gantt_columns(w)
    people = getattr(board, "people", None) or {}
    projs = [_stage_proj(board, sc, today) for sc in scope.active]
    ax, marks = _stage_axis(projs, field_w, today, board)
    geo = (ax.guides(), ax.weekends())

    chip_prefix = _stage_board_chip(getattr(board, "label", None))
    title = c("◆ GANTT · STAGES", "bright", bold=True)
    right = c("finished · read back", "done") if scope.retro else _stage_summary(projs)
    hdr_chips: list[tuple[int, int, str]] = []
    if scope.focused is not None:
        fx0 = vis(_strip(chip_prefix + title))
        title += c(" (focused: " + _literal_cell(scope.focused.name, 40, pad=False) + ")",
                   "mut")
        hdr_chips.append((fx0, vis(_strip(chip_prefix + title)), "focus_exit"))
    else:
        unstaged_n = sum(1 for p in board.projects
                         if not p.archived and not models.project_stages(p))
        if unstaged_n:
            cue = f" · {unstaged_n} without stages (⇥ all)"
            if vis(_strip(chip_prefix + title)) + len(cue) + vis(_strip(right)) + 3 <= w:
                tx0 = vis(_strip(chip_prefix + title))
                title += c(cue, "mut")
                hdr_chips.append((tx0, vis(_strip(chip_prefix + title)), "toggle_presentation"))
    if hit_map is not None and hdr_chips:
        tvis = vis(_strip(chip_prefix + title))
        limit = (w - 1) if tvis > w else w
        for cx0, cx1, act in hdr_chips:
            if cx0 < limit and min(cx1, limit) > cx0:
                _add_hit(hit_map, 0, cx0, min(cx1, limit), "chip", act)
    top = [_pad(header(chip_prefix + title, right, w, "bright"), w)]
    mcells = gantt_month_row(ax, today, marks)
    dcells, _meta = gantt_day_row(ax, today, None)
    mlabel = c(fit(f"today {entries.day_label(today)}", label_w - 1, "right") + " ", "accent")
    tail = " " * (chip_w + 1) if chip_w else ""
    top.append(_pad(_pad(mlabel, label_w) + " " + "".join(mcells) + tail, w))
    top.append(_pad(" " * label_w + " " + "".join(dcells) + tail, w))

    cal = models.board_calendar(board)       # once per frame (LLR-5961.6)
    cals = {sp.project.id: _board_cal_for(board, sp.project.id, cal) for sp in projs}
    log = _log_rows(projs, ax, geo, label_w, chip_w, w, sel, today, cal, cals)
    low_keys: dict = {}
    if scope.retro and projs:
        p0 = projs[0]
        low = _retro_rows(board, p0, w, h, sel, low_keys, 0, today, cals[p0.project.id])
    else:
        low = _roadblock_rows(projs, w, sel, low_keys, 0, today, people, cal, cals)
        low.append(_ahead_line(projs, w, today, board))
    for sc in scope.finished:
        p = sc.project
        fin = _finish_date(p)
        rest = _plain_line(f" · {sc.board_name} · finished"
                           + (f" {entries.mon_d(fin)}" if fin else "")
                           + " · F reads its log back")
        name = _stage_cut(p.name, max(1, w - 2 - vis(rest)))
        low.append(_stage_fit_row(c("✓ ", "done") + c(_literal(name), _stage_hue(p), bold=True)
                                  + c(_literal(rest), "mut"), w))
    # THREAD after the finished lines in every scope, the retro read-back included
    # (LLR-5728.2's section order; LLR-5726.1's longest-held pick serves a finished
    # project) — E4 integration of incG3, TC-6399
    low += _thread_lines(projs, sel, w, h, today, people, cal, cals)

    q = (search_query or "").strip().lower() or None
    room = h - (len(top) + 1 + 1 + len(log)) - len(low)
    for fold in range(5):
        keys: dict = {}
        tids: dict = {}
        rows = _stage_gantt_rows(projs, board, ax, geo, label_w, chip_w, w, fold, sel, keys,
                                 len(top), today, q, tids)
        if len(rows) <= room:
            break
    spare = room - len(rows)
    lines = top + rows
    if spare >= 1:
        lines.append(" " * w)
    lines.append(_frame_rule(c("LOG", "bright", bold=True)
                             + c(" · the entries on the same days", "mut"), w))
    lines += log
    if spare >= 2:
        lines.append(" " * w)
    lower = len(lines)
    lines += low
    lines.append(_stage_legend(w))
    for i, key in low_keys.items():
        keys[lower + i] = key
    if line_map is not None:
        line_map.update(tids)
    if hit_map is not None:
        field_x0 = label_w + 1
        bars: dict[str, tuple[int, int, int]] = {}
        for y_row, key in sorted(keys.items()):
            if isinstance(key, tuple) and key:
                if key[0] == "task" and len(key) >= 2:
                    tid = key[1]
                    _add_hit(hit_map, y_row, 0, w, "task", tid)
                    task_obj = board.task_by_id(tid)
                    if task_obj is not None:
                        bounds = _task_bar_bounds(task_obj, ax, field_x0)
                        if bounds is not None:
                            bars[tid] = (y_row, bounds[0], bounds[1])
                else:
                    _add_hit(hit_map, y_row, 0, w, key[0], key)
        hit_map["gantt"] = {
            "ax": ax,
            "label_w": label_w,
            "field_x0": field_x0,
            "field_w": field_w,
            "chip_w": chip_w,
            "bars": bars,
        }
    return to_text(lines, h, w, pinned=1), dict(sorted(keys.items()))


# ---------------------------------------------------------------------------
# view: FOCUS  (pinned tasks and tasks of pinned projects, three presentations)
# ---------------------------------------------------------------------------

# Highlight syntax for notes inside the Focus Board. The delimiters are chosen
# to be easy to type and unlikely to collide with ordinary markdown/URLs.
_HIGHLIGHT_RE = re.compile(r"==(.*?)==|!!(.*?)!!|\+\+(.*?)\+\+")

# The six pen tones of the notes' colour syntax, in pen order 1..6: the code,
# its tone (a key of HEX) and its name. Read by colour_spans, the legends, the
# pen label, the palette and the live ink (LLR-4201.1, LLR-4201.9, TC-4226).
PEN_CODES: tuple[tuple[str, str, str], ...] = (
    ("r", "over", "red"),
    ("o", "orange", "orange"),
    ("y", "soon", "yellow"),
    ("g", "green", "green"),
    ("b", "blue", "blue"),
    ("v", "violet", "violet"),
)

_TONE_BY_CODE = {code: tone for code, tone, _name in PEN_CODES}

# A colour span's opener: `::<code>::` plus at most one following space. The code
# class is built from PEN_CODES (lower case only, LLR-4201.5); group 2 is the one
# optional space that belongs to the opener.
_OPENER_RE = re.compile(
    r"::([" + "".join(code for code, _tone, _name in PEN_CODES) + r"])::( ?)")


class Span(NamedTuple):
    """One span of one line: str offsets start <= inner_start <= inner_end <= end.

    `text[start:inner_start]` and `text[inner_end:end]` are the markers (the
    optional spaces belong to the markers); `code` is None for a legacy span."""
    start: int
    inner_start: int
    inner_end: int
    end: int
    tone: str
    code: str | None


def colour_spans(text: str) -> list[Span]:
    """The one scanner behind the notes' colour and legacy syntax (LLR-4201).

    Repeatedly the leftmost of the next legacy match and the next opener; an open
    colour span ends at the next opener (no space dropped; at `:::<c>::` the
    opener at j + 1 wins, ARCH-11), at a closer `::` (one preceding space taken
    as marker, never the opener's), or at `\n` / the text end. Spans come out in
    order, non-overlapping, never holding `\n`. Linear in len(text)
    (LLR-4201.10): each kind's next match is cached and searched again only once
    the scan has passed its start (SEC-1), and the inner end is found with
    `str.find`, never a per-character loop."""
    spans: list[Span] = []
    pos = 0
    lm = _HIGHLIGHT_RE.search(text, 0)
    om = _OPENER_RE.search(text, 0)
    while True:
        # SEC-1 / LLR-4201.10: a cached match is re-searched only when the scan
        # has passed its start; a kind that returned None is never searched again.
        if lm is not None and lm.start() < pos:
            lm = _HIGHLIGHT_RE.search(text, pos)
        if om is not None and om.start() < pos:
            om = _OPENER_RE.search(text, pos)
        if lm is None and om is None:
            break
        if om is not None and (lm is None or om.start() < lm.start()):
            code = om.group(1)
            start = om.start()
            inner_start = om.end()          # the opener's optional space is a marker
            j = text.find("::", inner_start)
            # bounded by j, so each character is looked at once per span and the
            # spans stay disjoint (linear).
            nl = text.find("\n", inner_start, j if j >= 0 else len(text))
            if nl >= 0 or j < 0:
                inner_end = end = nl if nl >= 0 else len(text)   # `\n` not consumed
            elif _OPENER_RE.match(text, j):
                inner_end = end = j            # the next opener ends it, no space dropped
            elif text[j:j + 3] == ":::" and _OPENER_RE.match(text, j + 1):
                inner_end = end = j + 1        # `:::<c>::`: the opener at j + 1 wins
            else:
                # a closer: one preceding space taken as marker, never the opener's
                inner_end = j - 1 if j - 1 >= inner_start and text[j - 1] == " " else j
                end = j + 2
            spans.append(Span(start, inner_start, inner_end, end,
                              _TONE_BY_CODE[code], code))
            pos = end
        else:
            # the legacy span wins: its markers stay literal (LLR-4201.7)
            if lm.group(1) is not None:
                tone, g = "soon", 1
            elif lm.group(2) is not None:
                tone, g = "over", 2
            else:
                tone, g = "green", 3
            spans.append(Span(lm.start(), lm.start(g), lm.end(g), lm.end(), tone, None))
            pos = lm.end()
    return spans


def highlight_segments(text: str) -> list[tuple[str, str]]:
    """The one tokeniser of the notes' highlight syntax: ==text== `soon`,
    !!text!! `over`, ++text++ `green`, `::<code>:: text ::` in the code's tone,
    everything else `mut` — as (segment, tone) pairs, markers dropped
    (LLR-4201). Derived from `colour_spans` (no regex of its own); the board's
    markup (`_highlight_markup`) and the details / editor preview's Text pieces
    (`modals.notes_preview`) both read it, so the two seats cannot disagree on
    what a note highlights (D-411)."""
    out: list[tuple[str, str]] = []
    last = 0
    for sp in colour_spans(text):
        if sp.start > last:
            out.append((text[last:sp.start], "mut"))
        out.append((text[sp.inner_start:sp.inner_end], sp.tone))
        last = sp.end
    if last < len(text):
        out.append((text[last:], "mut"))
    return out


NBSP = "\u00a0"


def mention_names(task: Task, people: dict) -> list[str]:
    """The names of the directory's people (`people`, handle → Person) a task's notes
    mention, first mention first (batch
    2026-10-21-batch-01); a handle the directory does not hold is not a person."""
    return [people[h].name for h in mention_ids(task.notes) if h in people]


def present_mentions(text: str, people: dict | None) -> str:
    """`text` with each mention of a person the directory holds written `@Name`, the
    name's spaces made non-breaking so a wrap never splits it (the presentation's
    notes, item 4 A); any other text is left as typed."""
    if not people:
        return text or ""

    def name(m: re.Match) -> str:
        p = people.get(m.group(2) or m.group(3))
        return m.group(0) if p is None else "@" + p.name.replace(" ", NBSP)
    return MENTION_RE.sub(name, text or "")


def mention_marks(people: dict | None) -> tuple[str, ...]:
    """What `present_mentions` writes for each person, longest first: the pieces
    `_present_note_markup` paints."""
    return tuple(sorted({"@" + p.name.replace(" ", NBSP) for p in (people or {}).values()},
                        key=len, reverse=True))


def notes_text(text: str, people: dict | None = None) -> Text:
    """A note as Text pieces, never parsed: each line through `highlight_segments`;
    with `people`, a mention of someone it holds drawn `@Name` bold pink inside any
    highlight, a mention of a handle it does not hold kept as typed and dimmed
    (`modals.notes_preview` is this, batch 2026-10-21-batch-01)."""
    out = Text()
    for i, ln in enumerate(text.split("\n")):
        if i:
            out.append("\n")
        if not ln.strip():
            continue
        for segment, tone in highlight_segments(ln):
            if not people:                      # no directory, or an empty one: as before
                out.append(segment, HEX[tone])
                continue
            for piece, handle in split_mentions(segment):
                person = people.get(handle) if handle else None
                if person is not None:
                    out.append("@" + person.name, f"b {HEX['pink']}")
                else:
                    out.append(piece, HEX["dim" if handle else tone])
    return out


def _highlight_markup(text: str) -> str:
    """Render ==text== (yellow), !!text!! (red), ++text++ (green). The
    non-highlighted text is returned in the 'mut' tone so the caller can use the
    result directly without wrapping it again."""
    parts = [c(escape(segment), tone) for segment, tone in highlight_segments(text)]
    return "".join(parts) if parts else c(escape(text), "mut")


def _focus_note_snippet(notes: str, width: int) -> str:
    """First non-empty note line with inline highlights; empty -> empty string."""
    if not notes or not notes.strip():
        return ""
    lines = [ln.strip() for ln in notes.splitlines() if ln.strip()]
    if not lines:
        return ""
    text = lines[0]
    if len(lines) > 1:
        text += " …"
    return _highlight_markup(clip(text, width))


def _focus_attachments(task: Task, width: int) -> str:
    """Image / URL counts, or empty when the task has neither."""
    parts: list[str] = []
    if task.images:
        parts.append(c(f"▤ {len(task.images)} image{'s' if len(task.images) != 1 else ''}",
                       "mut"))
    if task.urls:
        parts.append(c(f"↗ {len(task.urls)} url{'s' if len(task.urls) != 1 else ''}",
                       "mut"))
    if not parts:
        return ""
    body = "  ".join(parts)
    # truncate as a unit so counts never read as a lie
    return c(escape(clip(body, width)), "mut") if vis(body) > width else body


def _focus_detail_lines(board: Board, task: Task, today: date, width: int) -> list[str]:
    """Right-pane lines for the inspector presentation. Each line is exactly
    `width` visual cells once markup is stripped."""
    out: list[str] = []
    p = board.project_by_id(task.project_id)
    pname = p.name if p else "Inbox"
    pcol = p.color if p else "dim"

    out.append(c(escape(fit(clip(task.title, width), width)), "ink", bold=True))

    dt, dcol = date_chip(task, today, board)
    sg, sgcol = status_glyph(board, task)
    meta = (c(f"Project: {escape(fit(clip(pname, max(0, width - 24)), max(0, width - 24)))}",
              pcol)
            + "  " + c(dt, dcol) + "  " + c(sg, sgcol))
    out.append(meta + " " * max(0, width - vis(_strip(meta))))

    notes = (task.notes or "").strip()
    out.append(c(escape(fit("Notes", width)), "hd", bold=True))
    if notes:
        for ln in notes.splitlines()[:8]:
            stripped = ln.strip()
            if stripped:
                plain = clip(stripped, width)
                rendered = _highlight_markup(plain)
                out.append(rendered + " " * max(0, width - vis(plain)))
    else:
        out.append(c(escape(fit("No notes", width)), "dim"))

    if task.urls:
        out.append(c(escape(fit("URLs", width)), "hd", bold=True))
        for u in task.urls[:5]:
            out.append(c(escape(fit(clip(u, width), width)), "mut"))

    if task.images:
        out.append(c(escape(fit(f"Images ({len(task.images)})", width)), "hd", bold=True))
        for img in task.images[:5]:
            out.append(c(escape(fit(clip(img, width), width)), "mut"))

    open_boxes = len(re.findall(r"^\s*[-*]\s+\[ \]", notes, re.M))
    done_boxes = len(re.findall(r"^\s*[-*]\s+\[[xX]\]", notes, re.M))
    if open_boxes or done_boxes:
        out.append(c(escape(fit(f"Checklist: {done_boxes}/{open_boxes + done_boxes}",
                                width)),
                     "hd", bold=True))

    return out


def _focus_cards(board: Board, tasks: list[Task], selected_id: str | None,
                 today: date, inner: int, line_map: dict | None,
                 hit_map: dict | None = None, base_y: int = 0) -> list[str]:
    """Card-stream presentation: one vertical card per pinned task."""
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]
    for t in tasks:
        sel = t.id == selected_id
        p = board.project_by_id(t.project_id)
        pcol = p.color if p else "dim"
        spine = c("▌" if sel else "▎", pcol)
        start_y = len(lines)
        lines.append(line(spine + " "
                          + _milestone_title(t, board, today, max(0, inner - 3), sel)))
        if line_map is not None:
            line_map[t.id] = len(lines) - 1

        dt, dcol = date_chip(t, today, board)
        sg, sgcol = status_glyph(board, t)
        meta = c(dt, dcol) + "  " + c(sg, sgcol)
        lines.append(line("  " + meta))

        note = _focus_note_snippet(t.notes, max(0, inner - 4))
        if note:
            lines.append(line("  " + note))

        att = _focus_attachments(t, max(0, inner - 4))
        if att:
            lines.append(line("  " + att))

        if hit_map is not None:
            for row_i in range(start_y, len(lines)):
                _add_hit(hit_map, base_y + row_i, 0, inner, "task", t.id)

        lines.append(line(c("─" * max(0, inner), "frame")))
    return lines


def _image_thumbnail_markup(path: str, width: int = 18, height: int = 4) -> str:
    """Render a local image as a tiny half-block thumbnail in Rich markup.

    Returns an empty string for remote URLs, missing files, or any load error.
    The caller decides whether to fall back to a text counter.
    """
    if not path or valid_url(path):
        return ""
    p = Path(path)
    if not p.is_file():
        return ""
    try:
        from PIL import Image as PilImage
        img = PilImage.open(p).convert("RGB")
        img = img.resize((width, height))
    except Exception:          # malformed image, missing codec, etc.
        return ""
    rows: list[str] = []
    for y in range(0, height, 2):
        parts: list[str] = []
        for x in range(width):
            r1, g1, b1 = img.getpixel((x, y))
            if y + 1 < height:
                r2, g2, b2 = img.getpixel((x, y + 1))
            else:
                r2 = g2 = b2 = 0
            fg = f"#{r1:02x}{g1:02x}{b1:02x}"
            bg = f"#{r2:02x}{g2:02x}{b2:02x}"
            parts.append(f"[{fg} on {bg}]▀[/]")
        rows.append("".join(parts))
    return "\n".join(rows)


def _focus_tiles(board: Board, tasks: list[Task], selected_id: str | None,
                 today: date, inner: int, line_map: dict | None,
                 show_project_headers: bool = True,
                 hit_map: dict | None = None, base_y: int = 0) -> list[str]:
    """Tile-grid presentation: large, dense project-framed cards.

    Each tile is 58 cells wide and 11 rows tall, grouped under project headers.
    It shows title, project, priority/status, phase, dates, three note lines
    with highlights, checklist progress, and either a tiny half-block image
    thumbnail or attachment names.
    """
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]

    TILE_W = 58
    GAP = 1
    cols = max(1, inner // (TILE_W + GAP))
    content_w = TILE_W - 1          # space left of the right-hand frame/border

    def pad_right(markup: str, width: int) -> str:
        stripped = _strip(markup)
        pad = width - vis(stripped)
        if pad > 0:
            return markup + " " * pad
        return markup

    def tile_lines(t: Task) -> list[str]:
        sel = t.id == selected_id
        p = board.project_by_id(t.project_id)
        pcol = p.color if p else "dim"
        pname = p.name if p else "Inbox"

        top = c("█" * TILE_W, pcol) if sel else c("─" * TILE_W, pcol)
        bottom = c("█" * TILE_W, pcol) if sel else c("━" * TILE_W, pcol)
        spine = c("█" if sel else "▌", pcol)

        title = _milestone_title(t, board, today, content_w - 1, sel, arrow=False)
        title_line = spine + " " + title

        sg, sgcol = status_glyph(board, t)
        flags = [c(sg, sgcol)]
        if t.priority == "high":
            flags.append(c("high", "over"))
        if t.blocked:
            flags.append(c("blocked", "over"))
        if t.archived:
            flags.append(c("arch", "ash"))
        project_line = (spine + " "
                        + pad_right(c(escape(fit(clip(pname, 22), 22)), pcol)
                                    + "  "
                                    + "  ".join(flags), content_w - 1))

        dt, dcol = date_chip(t, today, board)
        date_parts = [c(escape(fit(clip(t.phase or "", 16), 16)), "mut"),
                      c(dt, dcol)]
        if t.start_date:
            date_parts.append(c(f"start {t.start_date}", "dim"))
        if t.due_date:
            date_parts.append(c(f"due {t.due_date}", dcol))
        phase_line = spine + " " + pad_right("  ".join(date_parts), content_w - 1)

        note_rows: list[str] = []
        if t.notes:
            for nl in [ln.strip() for ln in t.notes.splitlines() if ln.strip()][:3]:
                note_rows.append(_highlight_markup(clip(nl, content_w - 2)))
        note_rows += [""] * (3 - len(note_rows))
        note_lines = []
        for nr in note_rows:
            note_lines.append(spine + " "
                              + pad_right(nr if nr else c("·", "dim"),
                                          content_w - 1))

        notes = (t.notes or "").strip()
        open_boxes = len(re.findall(r"^\s*[-*]\s+\[ \]", notes, re.M))
        done_boxes = len(re.findall(r"^\s*[-*]\s+\[[xX]\]", notes, re.M))
        checklist_parts: list[str] = []
        if open_boxes or done_boxes:
            checklist_parts.append(c(f"☑ {done_boxes}/{open_boxes + done_boxes}", "hd"))
            for ln in notes.splitlines():
                m = re.match(r"^\s*[-*]\s+\[ \]\s*(.*)", ln)
                if m:
                    item = m.group(1).strip()
                    checklist_parts.append(c(escape(clip(item, 28)), "mut"))
                    break
        checklist_line = (spine + " "
                          + pad_right("  ".join(checklist_parts) if checklist_parts
                                      else c("·", "dim"), content_w - 1))

        # Try a tiny half-block thumbnail for the first local image; fall back
        # to text counters for URLs / missing files.
        media_lines: list[str] = []
        thumb_rendered = False
        if t.images:
            candidate = Path(t.images[0])
            if not candidate.is_file() and board.path:
                candidate = board.image_dir(t.id) / t.images[0]
            if candidate.is_file():
                thumb = _image_thumbnail_markup(str(candidate), width=18, height=4)
                if thumb:
                    for tl in thumb.splitlines():
                        media_lines.append(spine + " "
                                           + pad_right(tl, content_w - 1))
                    thumb_rendered = True

        if not thumb_rendered:
            attach_lines: list[str] = []
            if t.images:
                attach_lines.append(f"▤ {len(t.images)} image{'s' if len(t.images) != 1 else ''}")
                first_img = Path(t.images[0]).name
                attach_lines.append(escape(fit(clip(first_img, content_w - 4), content_w - 4)))
            elif t.urls:
                attach_lines.append(f"↗ {len(t.urls)} url{'s' if len(t.urls) != 1 else ''}")
                first_url = escape(clip(t.urls[0], content_w - 4))
                attach_lines.append(first_url)
            if attach_lines:
                media_lines.append(spine + " "
                                   + pad_right(c(attach_lines[0], "mut"),
                                               content_w - 1))
                media_lines.append(spine + " "
                                   + pad_right(c(attach_lines[1],
                                                  "mut"),
                                               content_w - 1))
            else:
                media_lines.append(spine + " "
                                   + pad_right(c("·", "dim"), content_w - 1))

        # keep every tile exactly the same height
        while len(media_lines) < 2:
            media_lines.append(spine + " " + " " * (content_w - 1))

        return [top, title_line, project_line, phase_line,
                note_lines[0], note_lines[1], note_lines[2],
                checklist_line, media_lines[0], media_lines[1], bottom]

    last_project_id = None
    for i in range(0, len(tasks), cols):
        row_tasks = tasks[i:i + cols]
        first = row_tasks[0]

        # project header when the owning project changes
        if show_project_headers and first.project_id != last_project_id:
            p = board.project_by_id(first.project_id)
            pcol = p.color if p else "dim"
            pname = p.name if p else "Inbox"
            header = c(f"▐ {escape(pname)}", pcol, bold=True)
            header_pad = " " * max(0, inner - vis(_strip(header)))
            lines.append(line(header + c(header_pad, "frame")))
            last_project_id = first.project_id

        n = len(row_tasks)
        row_tile_lines = [tile_lines(t) for t in row_tasks]

        # Distribute leftover width as extra space BETWEEN tiles, never as
        # trailing padding. Rich strips trailing spaces on markup lines, which
        # was making the grid ragged on rows that ended with styled text.
        fixed_w = n * TILE_W + (n - 1) * GAP
        slack = max(0, inner - fixed_w)
        gaps = n - 1
        if gaps:
            base, rem = divmod(slack, gaps)
            gap_widths = [GAP + base + (1 if j < rem else 0) for j in range(gaps)]
        else:
            gap_widths = []

        row_top = len(lines)
        if line_map is not None:
            for t in row_tasks:
                line_map[t.id] = row_top
        for r in range(11):
            parts = [tl[r] for tl in row_tile_lines]
            combined = ""
            rx = 0
            for j, part in enumerate(parts):
                combined += part
                if hit_map is not None:
                    pw = vis(_strip(part))
                    _add_hit(hit_map, base_y + row_top + r, rx, rx + pw,
                             "task", row_tasks[j].id)
                    rx += pw
                if j < len(parts) - 1:
                    combined += " " * gap_widths[j]
                    if hit_map is not None:
                        rx += gap_widths[j]
            lines.append(line(combined))
    return lines


def _focus_review(board: Board, tasks: list[Task], selected_id: str | None,
                  today: date, inner: int, line_map: dict | None,
                  hit_map: dict | None = None) -> list[str]:
    """Review queue: one task full-size left, the rest in a stale-first rail."""
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]

    ordered = stale_order(board, tasks, today)
    marks = link_marks(board)
    try:
        idx = next(i for i, t in enumerate(ordered) if t.id == selected_id)
    except StopIteration:
        idx = 0
    t = ordered[idx]
    p = board.project_by_id(t.project_id)
    pcol = p.color if p else "dim"
    pname = p.name if p else "Inbox"

    w_l = min(64, max(24, inner // 2 - 2))
    gap = 3 if inner - w_l - 3 >= 12 else 1
    w_r = max(12, inner - w_l - gap)
    spine = c("█", pcol)

    def pad_m(markup: str, width: int) -> str:
        pad = width - vis(_strip(markup))
        return markup + " " * max(0, pad)

    left_rows: list[str] = [c("█" * w_l, pcol)]
    cmark = ""
    if t.milestone:
        cglyph, cstyle, _chip = milestone_mark(t, board, today)
        cmark = c(cglyph, cstyle) + " "
    left_rows.append(spine + " " + cmark
                     + c(escape(fit(t.title, w_l - 3 - (2 if t.milestone else 0))),
                         "ink", bold=True))
    left_rows.append(spine)
    sg, sgcol = status_glyph(board, t)
    flags = [c(sg, sgcol)]
    if t.priority == "high":
        flags.append(c("high", "over"))
    if t.blocked:
        flags.append(c("blocked", "over"))
    left_rows.append(spine + " " + pad_m(
        c(escape(fit(clip(pname, 22), 22)), pcol) + "  " + "  ".join(flags),
        w_l - 1))
    dt, dcol = date_chip(t, today, board)
    when = [c(escape(fit(clip(t.phase or "", 16), 16)), "mut"), c(dt, dcol)]
    if t.start_date:
        when.append(c(f"start {t.start_date}", "dim"))
    if t.due_date:
        when.append(c(f"due {t.due_date}", dcol))
    left_rows.append(spine + " " + pad_m("  ".join(when), w_l - 1))
    left_rows.append(spine)
    note_lines = [ln.strip() for ln in (t.notes or "").splitlines()
                  if ln.strip() and not re.match(r"^\s*[-*]\s+\[", ln)]
    for ln_txt in note_lines[:6]:
        left_rows.append(spine + " " + _highlight_markup(clip(ln_txt, w_l - 3)))
    if not note_lines:
        left_rows.append(spine + " " + c("·", "dim"))
    open_items = [m.group(1).strip()
                  for m in (re.match(r"^\s*[-*]\s+\[ \]\s*(.*)", ln)
                            for ln in (t.notes or "").splitlines()) if m]
    done_n = len(re.findall(r"^\s*[-*]\s+\[[xX]\]",
                            t.notes or "", re.M))
    if open_items or done_n:
        left_rows.append(spine)
        left_rows.append(spine + " " + c(f"☑ {done_n}/{done_n + len(open_items)}", "hd"))
        for item in open_items[:3]:
            left_rows.append(spine + " " + c(escape(clip(item, w_l - 5)), "mut"))
    attach = _focus_attachments(t, w_l - 3)
    if attach:
        left_rows.append(spine)
        left_rows.append(spine + " " + attach)
    left_rows.append(c("━" * w_l, pcol))

    rail_rows: list[tuple[str, str | None]] = [
        (c("QUEUE — stale first", "dim"), None),
        ("", None),
    ]
    for i, q in enumerate(ordered):
        rail_rows.append((card_cell(q, board, w_r, False,
                                    prefix="▸ " if i == idx else "▊ ",
                                    prefix_color="accent" if i == idx
                                    else project_color(board, q),
                                    today=today,
                                    marks=marks), q.id))

    title = c("◆ FOCUS", "bright", bold=True) + c(" · review", "mut")
    right = c(f"{idx + 1}/{len(ordered)} · stale first", "mut")
    lines = [_head(board, title, right, inner)]
    selected_line = 1
    n_rows = max(len(left_rows), len(rail_rows))
    for r in range(n_rows):
        lft = pad_m(left_rows[r], w_l) if r < len(left_rows) else " " * w_l
        rgt, tid = rail_rows[r] if r < len(rail_rows) else ("", None)
        rgt_padded = pad_m(rgt, w_r)
        lines.append(line(lft + " " * gap + rgt_padded))
        y_row = len(lines) - 1
        if line_map is not None:
            if tid and tid != t.id:
                line_map[tid] = y_row
        if hit_map is not None:
            lw = vis(_strip(lft))
            if r < len(left_rows):
                _add_hit(hit_map, y_row, 0, lw, "task", t.id)
            if tid:
                rw = vis(_strip(rgt_padded))
                _add_hit(hit_map, y_row, lw + gap, lw + gap + rw, "task", tid)
    if line_map is not None:
        line_map[t.id] = selected_line
    return lines


def _focus_stale(board: Board, tasks: list[Task], selected_id: str | None,
                 today: date, inner: int, line_map: dict | None,
                 hit_map: dict | None = None) -> list[str]:
    """Stale-first tiles: the shipped tile grid reordered by `stale_order`,
    with a pressure strip and project headers suppressed so the order is honest."""
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]

    overdue = [t for t in tasks if urgency(t, today, board) == "overdue"]
    stale = [t for t in tasks
             if (days_in_phase(t, today) or 0) >= 7 and not board.is_done(t)]
    title = c("◆ FOCUS", "bright", bold=True) + c(" · stale first", "mut")
    right = c(f"{len(tasks)} pinned", "mut")
    lines = [_head(board, title, right, inner)]
    lines.append(line(c(f"▲ {len(overdue)} overdue", "over")
                      + c("    ", "dim")
                      + c(f"■ {len(stale)} sitting ≥7d", "soon")
                      + c("    ordered by days in phase", "dim")))
    ordered = stale_order(board, tasks, today)
    lines += _focus_tiles(board, ordered, selected_id, today, inner, line_map,
                          show_project_headers=False, hit_map=hit_map, base_y=len(lines))
    return lines


# ---------------------------------------------------------------------------
# view: SEARCH overlay (used by kanban + gantt)
# ---------------------------------------------------------------------------
_SEARCH_CONSOLE = Console(force_terminal=True, color_system="truecolor",
                          width=9999, height=9999)
_SEARCH_CONT = Style(dim=True)


def matches_m(task: Task, board: Board, q: str) -> str | None:
    """A `#cls` query keeps exactly the milestones of the class the directory's
    prefix rule resolves (LLR-2608.2, the round's `matches_m`, proto.py:505) —
    open or done, the `"class"` kind, nothing else. A name that resolves to no
    class keeps no task: nothing invented."""
    cls = _find_class(getattr(board, "marks", None), q[1:])
    if cls is None or not task.milestone or task.mark != cls.id:
        return None
    return "class"


def matches(task: Task, board: Board, q: str) -> str | None:
    """Why a task matches, strongest first: title > project > notes. A query
    `@handle` is a person (batch 2026-10-21-batch-01, the round's item 3 A): the
    tasks whose notes mention exactly that handle, `person`, and nothing else;
    a `#cls` query is a milestone class (batch 2026-10-24-batch-01)."""
    if q.startswith("@"):
        return "person" if q[1:] in mention_ids(task.notes) else None
    if q.startswith("#"):
        return matches_m(task, board, q)
    p = board.project_by_id(task.project_id)
    if q in task.title.lower():
        return "title"
    if p is not None and q in p.name.lower():
        return "project"
    if q in (task.notes or "").lower():
        return "notes"
    return None


def filtered_board(board: Board, query: str, show_archived: bool) -> Board:
    """A shallow Board whose tasks/projects are the query's hits.

    The real views render it untouched; this is the seat of filtering so the
    tally and the hidden lanes stay coherent by construction."""
    q = query.lower()
    proxy = copy.copy(board)
    proxy.tasks = [t for t in board.visible_tasks(show_archived)
                   if matches(t, board, q)]
    keep = {t.project_id for t in proxy.tasks}
    proxy.projects = [p for p in board.visible_projects(show_archived)
                      if p.id in keep]
    return proxy


def filter_bar_m(query: str, hits: int, total: int, w: int,
                 marks: dict | None = None) -> list[str]:
    """The `#cls` bar (LLR-2608.2, the round's `filter_bar_m`, proto.py:512):
    `/ <shape> <Name>  milestones of this class only` — the class in its
    colour, bold. A query that resolves to no class keeps the plain bar (it
    names nothing). `marks` is the board's live directory: the seat has no
    board argument (the round read a module global; the PDR's §6 ruling puts
    the directory on `Board.marks` instead, so the seat takes the dict)."""
    right = c(f"{hits}/{total} tasks", "mut") + c(" · esc clears", "dim")
    cls = _find_class(marks, query[1:])
    if cls is None:
        left = c("/", "accent", bold=True) + " " + escape(query) + c("▌", "accent")
        return [header(left, right, w), head_rule(w)]
    left = (c("/", "accent", bold=True) + " "
            + c(escape(f"{cls.shape} {cls.name}"), cls.colour, bold=True)
            + c("  milestones of this class only", "mut"))
    return [header(left, right, w), head_rule(w)]


def filter_bar(query: str, hits: int, total: int, w: int,
               people: dict | None = None, marks: dict | None = None) -> list[str]:
    """The `/` bar: query + cursor left, tally right; a person's query (`@handle` of
    someone in `people`) says who: `/ @Name  role · tasks that mention them`; a
    `#cls` query names the class (batch 2026-10-24-batch-01)."""
    # handles are lowercase, and the filter lowercases the query (code review CR-3)
    person = (people or {}).get(query[1:].lower()) if query.startswith("@") else None
    if person is not None:
        left = (c("/", "accent", bold=True) + " " + c(escape("@" + person.name), "pink", bold=True)
                + c(escape(f"  {person.role + ' · ' if person.role else ''}"
                           "tasks that mention them"), "mut"))
    elif query.startswith("#"):
        return filter_bar_m(query, hits, total, w, marks)
    else:
        left = c("/", "accent", bold=True) + " " + escape(query) + c("▌", "accent")
    right = c(f"{hits}/{total} tasks", "mut") + c(" · esc clears", "dim")
    return [header(left, right, w), head_rule(w)]


def _search_to_grid(text: Text, w: int, h: int) -> list[list[list]]:
    """A rendered Text -> (char, style) grid, one cell per screen column."""
    grid: list[list[list]] = []
    for ln in text.split("\n"):
        row: list[list] = []
        for seg in ln.render(_SEARCH_CONSOLE):
            for ch in seg.text:
                if ch == "\n":
                    continue
                row.append([ch, seg.style])
                for _ in range(cell_len(ch) - 1):
                    row.append(["", _SEARCH_CONT])
        grid.append((row + [[" ", None]] * w)[:w])
    while len(grid) < h:
        grid.append([[" ", None]] * w)
    return grid[:h]


def _search_grid_text(grid: list[list[list]]) -> Text:
    """Grid back to a Text, merging same-style runs."""
    t = Text()
    for ri, row in enumerate(grid):
        run: list[str] = []
        run_st = None
        for ch, st in row + [["", _SEARCH_CONT]]:
            if st is not run_st:
                if run:
                    t.append("".join(run), style=run_st)
                run, run_st = ([], None) if st is _SEARCH_CONT else ([ch], st)
            else:
                run.append(ch)
        if ri < len(grid) - 1:
            t.append("\n")
    return t


def _highlight_grid(grid: list[list[list]], query: str) -> None:
    """Reverse-video every case-insensitive occurrence of `query`."""
    q = query.lower()
    if not q:
        return
    for row in grid:
        s = "".join(ch for ch, _ in row).lower()
        start = 0
        while True:
            i = s.find(q, start)
            if i < 0:
                break
            for j in range(i, min(i + len(q), len(row))):
                ch, st = row[j]
                if st is _SEARCH_CONT:
                    continue
                row[j][1] = (Style.combine([st, Style(reverse=True)])
                             if st else Style(reverse=True))
            start = i + len(q)


def _apply_search_overlay(text: Text, query: str, hits: int, total: int,
                          w: int, people: dict | None = None,
                          marks: dict | None = None) -> Text:
    """Insert the `/` bar under the view header and reverse-lit matches (a
    person's query lights nothing: the cards draw names, not the handle; a
    class query neither — the bar names the class instead)."""
    lines = text.split("\n")
    h = len(lines)
    grid = _search_to_grid(text, w, h)
    if not query.startswith(("@", "#")):
        _highlight_grid(grid, query)
    bar_text = Text.from_markup("\n".join(filter_bar(query, hits, total, w, people, marks)),
                                emoji=False)
    bar_grid = _search_to_grid(bar_text, w, 2)
    grid = [grid[0]] + bar_grid + grid[1:]
    return _search_grid_text(grid)


def _focus_inspector(board: Board, tasks: list[Task], selected_id: str | None,
                     today: date, inner: int, line_map: dict | None,
                     hit_map: dict | None = None, base_y: int = 0) -> list[str]:
    """Two-pane presentation: list left, detail right."""
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]

    ids = {t.id for t in tasks}
    selected = board.task_by_id(selected_id)
    if selected is None or selected.id not in ids:
        selected = tasks[0]

    left_w = max(12, inner // 3)
    right_w = inner - left_w - 1
    sep = c("│", "frame")

    left_rows: list[tuple[str, str]] = []
    for t in tasks:
        sel = t.id == selected.id
        p = board.project_by_id(t.project_id)
        pcol = p.color if p else "dim"
        spine = c("▌" if sel else "▎", pcol)
        left_rows.append((spine + " "
                          + _milestone_title(t, board, today, max(0, left_w - 3), sel),
                          t.id))

    right_lines = _focus_detail_lines(board, selected, today, max(0, right_w))

    max_rows = max(len(left_rows), len(right_lines))
    for i in range(max_rows):
        lpart, tid = left_rows[i] if i < len(left_rows) else (" " * left_w, None)
        rpart = right_lines[i] if i < len(right_lines) else " " * right_w
        lines.append(line(lpart + sep + rpart))
        y_local = len(lines) - 1
        if tid is not None and line_map is not None:
            line_map[tid] = y_local
        if hit_map is not None:
            lw = vis(_strip(lpart))
            if tid is not None:
                _add_hit(hit_map, base_y + y_local, 0, lw, "task", tid)
            if i < len(right_lines):
                _add_hit(hit_map, base_y + y_local, lw + 1, inner, "task", selected.id)
    return lines


def _focus_image_card(board: Board, t: Task, selected_id: str | None,
                      today: date, inner: int) -> list[str]:
    """A compact card for the image-first presentation."""
    sel = t.id == selected_id
    p = board.project_by_id(t.project_id)
    pcol = p.color if p else "dim"
    spine = c("▌" if sel else "▎", pcol)
    dt, dcol = date_chip(t, today, board)
    title = _milestone_title(t, board, today, max(0, inner - 4 - 6), sel)
    row1 = spine + " " + title + " " + c(fit(dt, 6, "right"), dcol)
    img_text = f"🖼 {len(t.images)} image{'s' if len(t.images) != 1 else ''}"
    row2 = "  " + c(escape(clip(img_text, max(0, inner - 4))), "mut")
    return [line(row1), line(row2)]


def _focus_compact_card(board: Board, t: Task, selected_id: str | None,
                        today: date, inner: int) -> list[str]:
    """A single-line card for image-first tasks without images."""
    sel = t.id == selected_id
    p = board.project_by_id(t.project_id)
    pcol = p.color if p else "dim"
    spine = c("▌" if sel else "▎", pcol)
    dt, dcol = date_chip(t, today, board)
    title = _milestone_title(t, board, today, max(0, inner - 4 - 6), sel)
    return [line(spine + " " + title + " " + c(fit(dt, 6, "right"), dcol))]


def _focus_images(board: Board, tasks: list[Task], selected_id: str | None,
                  today: date, inner: int, line_map: dict | None,
                  hit_map: dict | None = None, base_y: int = 0) -> list[str]:
    """Image-first presentation: tasks with images lead, then compact rows."""
    lines: list[str] = []
    if not tasks:
        return [line(c(fit("  (no pinned tasks — press 't' on a task to pin it)",
                           inner), "dim"))]

    with_img = [t for t in tasks if t.images]
    without = [t for t in tasks if not t.images]

    if with_img:
        label = f" with images ({len(with_img)}) "
        lines.append(line(c(label, "hd")
                          + c("─" * max(0, inner - vis(label)), "frame")))
        for t in with_img:
            base = len(lines)
            for cl in _focus_image_card(board, t, selected_id, today, inner):
                lines.append(cl)
                if hit_map is not None:
                    _add_hit(hit_map, base_y + len(lines) - 1, 0, inner, "task", t.id)
            if line_map is not None:
                line_map[t.id] = base

    if without:
        label = f" without images ({len(without)}) "
        lines.append(line(c(label, "hd")
                          + c("─" * max(0, inner - vis(label)), "frame")))
        for t in without:
            base = len(lines)
            for cl in _focus_compact_card(board, t, selected_id, today, inner):
                lines.append(cl)
                if hit_map is not None:
                    _add_hit(hit_map, base_y + len(lines) - 1, 0, inner, "task", t.id)
            if line_map is not None:
                line_map[t.id] = base

    return lines


def render_focus(board, show_archived, selected_id, today=None,
                 width=68, height=0, line_map=None, presentation="tiles",
                 hit_map=None) -> Text:
    """The Focus Board: pinned tasks and tasks of pinned projects.

    Presentations:
      * "tiles"    — responsive tile grid with project-coloured frames
      * "inspector"— two-pane list + detail
      * "images"   — image tasks first, then compact list
      * "review"   — one full-size task + stale-first queue rail
      * "stale"    — tile grid ordered stale-first with a pressure strip
    """
    today = today or date.today()
    w = _clamp_width(width)
    inner = w
    tasks = focus_tasks(board, show_archived)

    if presentation == "review":
        lines = _focus_review(board, tasks, selected_id, today, inner, line_map,
                              hit_map=hit_map)
        lines.append(bottom(None, w))
        return to_text(lines, height, w)
    if presentation == "stale":
        lines = _focus_stale(board, tasks, selected_id, today, inner, line_map,
                             hit_map=hit_map)
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    tasks.sort(key=lambda t: _focus_sort_key(board, show_archived, t, today))

    right = c(f"{len(tasks)} pinned", "mut")
    title = c("◆ FOCUS", "bright", bold=True) + c(f" · {presentation}", "mut")
    lines = [_head(board, title, right, w)]

    if presentation == "inspector":
        lines += _focus_inspector(board, tasks, selected_id, today, inner, line_map,
                                  hit_map=hit_map, base_y=1)
    elif presentation == "images":
        lines += _focus_images(board, tasks, selected_id, today, inner, line_map,
                               hit_map=hit_map, base_y=1)
    elif presentation == "tiles":
        lines += _focus_tiles(board, tasks, selected_id, today, inner, line_map,
                              hit_map=hit_map, base_y=1)
    else:
        lines += _focus_cards(board, tasks, selected_id, today, inner, line_map,
                              hit_map=hit_map, base_y=1)

    lines.append(bottom(None, w))
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# view: FLOW  (cycle time, heatmap, throughput — derived from history.jsonl)
# ---------------------------------------------------------------------------
_FLOW_WEEKS = 8
_FLOW_RAMP = (" ", "░", "▒", "▓", "█")


def _flow_parse_at(value: str) -> datetime | None:
    """Parse an ISO timestamp from the log; a malformed one is ignored, and so is one with a
    UTC offset: the log's times carry no zone (R1's rule, LLR-5922.4), and an aware time beside
    a naive one cannot be compared (E5-B9-9)."""
    try:
        at = datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None
    return at if at.tzinfo is None else None


def _flow_week_key(d: date) -> str:
    """ISO week key used for every bucket: ``2026-W33``."""
    return d.strftime("%G-W%V")


def _flow_last_weeks(today: date, n: int = _FLOW_WEEKS) -> list[str]:
    """The last ``n`` ISO weeks ending at ``today``, current rightmost."""
    weeks: list[str] = []
    d = today
    for _ in range(n):
        weeks.append(_flow_week_key(d))
        d -= timedelta(weeks=1)
    weeks.reverse()
    return weeks


def _flow_intervals(records: list[dict]) -> dict[str, list[tuple[str, datetime, datetime | None]]]:
    """Per task, ordered list of (phase, start, end) intervals.

    A record opens an interval in its ``to`` phase; the task's next record
    closes it.  The final interval is open and closes at "now"."""
    by_task: dict[str, list[dict]] = {}
    for r in records:
        by_task.setdefault(r.get("task", ""), []).append(r)
    intervals: dict[str, list[tuple[str, datetime, datetime | None]]] = {}
    for tid, recs in by_task.items():
        recs = [r for r in recs if _flow_parse_at(r.get("at", "")) is not None]
        recs.sort(key=lambda r: _flow_parse_at(r["at"]))  # type: ignore[arg-type]
        task_intervals: list[tuple[str, datetime, datetime | None]] = []
        for i, r in enumerate(recs):
            start = _flow_parse_at(r["at"])
            end = _flow_parse_at(recs[i + 1]["at"]) if i + 1 < len(recs) else None
            task_intervals.append((r.get("to", ""), start, end))  # type: ignore[arg-type]
        intervals[tid] = task_intervals
    return intervals


def _flow_cycle_times(intervals: dict[str, list[tuple[str, datetime, datetime | None]]],
                      phases: list[str],
                      cal: Calendar | None = None) -> dict[str, tuple[int | None, int]]:
    """Median working days per phase over closed intervals; open-count when none.

    Returns ``{phase: (median_wd, open_count)}``.  ``median_wd`` is ``None``
    when the phase has no closed interval; ``open_count`` is then the number of
    still-open intervals (so the view can say "open n=N"). Uses the integer
    half-up median (`plan._median`, matching Postmortem; B9-1, LLR-6013.1)."""
    cal_use = cal if cal is not None else models.default_calendar()
    closed: dict[str, list[int]] = {p: [] for p in phases}
    open_n: dict[str, int] = {p: 0 for p in phases}
    for task_intervals in intervals.values():
        for phase, start, end in task_intervals:
            if phase not in closed:
                continue
            if end is None:
                open_n[phase] += 1
            else:
                a, b = start.date(), end.date()
                if b >= a:
                    closed[phase].append(models._workdays_between(a, b, cal_use))
    result: dict[str, tuple[int | None, int]] = {}
    for phase in phases:
        vals = closed[phase]
        if vals:
            result[phase] = (plan._median(vals), 0)
        else:
            result[phase] = (None, open_n[phase])
    return result


def _flow_heatmap(intervals: dict[str, list[tuple[str, datetime, datetime | None]]],
                  phases: list[str], weeks: list[str]) -> dict[str, list[float]]:
    """Task-days per phase per ISO week over the last ``_FLOW_WEEKS`` weeks.

    Only the window's days are walked, so a stored day at the edge of the date range
    (``0001-01-01``, ``9999-12-31``) is clamped to it and never raises (R-E4-B9-16, LLR-5729.4)."""
    values: dict[str, list[float]] = {p: [0.0] * len(weeks) for p in phases}
    index = {w: i for i, w in enumerate(weeks)}
    if not weeks:
        return values
    lo = date.fromisocalendar(*map(int, weeks[0].split("-W")), 1)
    hi = date.fromisocalendar(*map(int, weeks[-1].split("-W")), 7)
    now = datetime.now()
    for task_intervals in intervals.values():
        for phase, start, end in task_intervals:
            if phase not in values:
                continue
            end_dt = end or now
            d = max(start.date(), lo)
            last = min(end_dt.date(), hi)
            while d <= last:
                wk = _flow_week_key(d)
                if wk in index:
                    values[phase][index[wk]] += 1.0
                d += timedelta(days=1)
    return values


def _flow_throughput(records: list[dict], terminal_phase: str,
                     weeks: list[str]) -> list[int]:
    """Tasks whose ``to`` phase is the current terminal phase, per week."""
    counts = [0] * len(weeks)
    index = {w: i for i, w in enumerate(weeks)}
    for r in records:
        if r.get("to") != terminal_phase:
            continue
        at = _flow_parse_at(r.get("at", ""))
        if at is None:
            continue
        wk = _flow_week_key(at.date())
        if wk in index:
            counts[index[wk]] += 1
    return counts


def _flow_ramp_char(value: float, max_val: float) -> str:
    """One of the four block-ramp glyphs, or a space for zero."""
    if max_val <= 0 or value <= 0:
        return _FLOW_RAMP[0]
    ratio = value / max_val
    if ratio < 0.25:
        return _FLOW_RAMP[1]
    if ratio < 0.5:
        return _FLOW_RAMP[2]
    if ratio < 0.75:
        return _FLOW_RAMP[3]
    return _FLOW_RAMP[4]


def _flow_format_median(median: int | float) -> str:
    """Whole working-day median (`<M>wd`, matching Postmortem; B9-1, LLR-6013.1)."""
    return f"{int(median)}wd"


def render_flow(board, show_archived, selected_id, today=None,
                width=68, height=0, line_map=None) -> Text:
    """A read-only dashboard of work movement: cycle time, heatmap, throughput.

    Derived entirely from the append-only ``history.jsonl`` sidecar.  With no
    history the body states the fact honestly in one sentence and draws no
    metric glyphs; with even a single transition it renders all three artifacts.
    Phase labels are untrusted input — intersected with ``board.phases`` and
    escaped at render."""
    today = today or date.today()
    w = _clamp_width(width)
    inner = w

    records, _skipped = history.read(board.path)
    known = {t.id for t in board.visible_tasks(True)}
    records = [r for r in records if r.get("task") in known]

    lines = [_head(board, c("FLOW", "bright", bold=True), "", w)]
    lines.append(head_rule(w))

    if not records:
        msg = "no history yet — it builds from today"
        lines.append(line(c(fit(escape(msg), inner), "mut")))
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    # phases that actually appear in history, in the board's declared order
    history_phases = {r.get("to") for r in records}
    phases = [p for p in board.phases if p in history_phases]
    if not phases:
        phases = list(board.phases)

    cal = models.board_calendar(board)
    weeks = _flow_last_weeks(today)
    intervals = _flow_intervals(records)
    cycle = _flow_cycle_times(intervals, phases, cal)
    heatmap = _flow_heatmap(intervals, phases, weeks)
    terminal = board.phases[-1] if board.phases else ""
    throughput = _flow_throughput(records, terminal, weeks)

    # ---- cycle time ---------------------------------------------------------
    lines.append(line(c(fit("CYCLE", inner), "hd", bold=True)))
    cycle_label_w = max(8, inner - 17)  # leaves room for "open n=N"
    for phase in phases:
        median, open_n = cycle.get(phase, (None, 0))
        if median is not None:
            value = _flow_format_median(median)
            value_col = "ink"
        elif open_n:
            value = f"open n={open_n}"
            value_col = "mut"
        else:
            value = "—"
            value_col = "dim"
        left = "  " + fit(phase, cycle_label_w)
        right_w = max(4, inner - vis(left) - 1)
        right = fit(value, right_w, "right")
        lines.append(line(c(left, "ink") + " " + c(right, value_col)))

    # ---- heatmap ------------------------------------------------------------
    lines.append(line(c(fit("HEATMAP", inner), "hd", bold=True)))
    max_val = max((v for vals in heatmap.values() for v in vals), default=0)
    label_w = min(10, max(4, inner // 5))
    data_start = label_w + 1
    data_w = max(0, inner - data_start)
    if data_w >= _FLOW_WEEKS:
        # week-number header ("26 27 ...") if it fits
        if data_w >= _FLOW_WEEKS * 2 - 1:
            nums = [wk.split("-W")[1] for wk in weeks]
            parts = []
            pos = 0
            for i, num in enumerate(nums):
                parts.append(num)
                pos += 2
                if i < len(nums) - 1 and pos < data_w:
                    parts.append(" ")
                    pos += 1
            header_row = " " * data_start + "".join(parts)
            lines.append(line(c(fit(header_row, inner), "mut")))
        for phase in phases:
            vals = heatmap.get(phase, [0.0] * len(weeks))
            cells = []
            pos = 0
            for i, v in enumerate(vals):
                cells.append(_flow_ramp_char(v, max_val))
                pos += 1
                if i < len(vals) - 1 and pos < data_w:
                    cells.append(" ")
                    pos += 1
            row = fit(phase, label_w) + " " + "".join(cells)
            lines.append(line(c(fit(row, inner), "mut")))

    # ---- throughput ---------------------------------------------------------
    lines.append(line(c(fit("THROUGHPUT", inner), "hd", bold=True)))
    total = sum(throughput)
    max_tp = max(throughput) if throughput else 0
    if data_w >= _FLOW_WEEKS:
        nums = [wk.split("-W")[1] for wk in weeks]
        parts = []
        pos = 0
        for i, num in enumerate(nums):
            parts.append(num)
            pos += 2
            if i < len(nums) - 1 and pos < data_w:
                parts.append(" ")
                pos += 1
        header_row = " " * data_start + "".join(parts)
        lines.append(line(c(fit(header_row, inner), "mut")))
        count_cells = []
        pos = 0
        for i, n in enumerate(throughput):
            s = str(n)
            count_cells.append(s)
            pos += len(s)
            if i < len(throughput) - 1 and pos < data_w:
                count_cells.append(" ")
                pos += 1
        count_row = " " * data_start + "".join(count_cells)
        lines.append(line(c(fit(count_row, inner), "ink")))
        bar_cells = []
        pos = 0
        for i, n in enumerate(throughput):
            bar_cells.append(_flow_ramp_char(float(n), float(max_tp)) if max_tp else " ")
            pos += 1
            if i < len(throughput) - 1 and pos < data_w:
                bar_cells.append(" ")
                pos += 1
        bar_row = " " * data_start + "".join(bar_cells)
        lines.append(line(c(fit(bar_row, inner), "hd")))
    summary = f"total {total}"
    lines.append(line(c(fit(summary, inner, "right"), "mut")))

    lines.append(bottom(None, w))
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# team classification filter chrome (V2/V3)
# ---------------------------------------------------------------------------
TEAM_FILTER_MODES = ("todo", "equipo", "personal")
# what each stored mode is CALLED on screen (batch 2026-10-02-batch-02, HLR-204):
# the values are data and stay as they are; only the painted word is English
TEAM_FILTER_LABELS = {"todo": "all", "equipo": "team", "personal": "personal"}


def render_team_filter_chrome(active: str) -> str:
    """The segmented control `all · team · personal` as markup.

    The active segment is bold `bright`; the others wear the quiet dim
    house (the colour budget: the accent marks focus, not a chosen value).
    The separator is neutral so the three segments read as one control.

    Semantics of each mode when applied to a member's task list:

    * ``todo`` — every visible task, regardless of project.
    * ``equipo`` — only tasks whose ``project_id`` is in the authoritative
      ``team.json`` shared project list.
    * ``personal`` — only tasks whose ``project_id`` is NOT in the shared
      project list (including Inbox / project-less tasks).
    """
    out: list[str] = []
    for mode in TEAM_FILTER_MODES:
        label = TEAM_FILTER_LABELS[mode]
        out.append(c(label, "bright", bold=True) if mode == active else c(label, "dim"))
    return " · ".join(out)


def _member_tasks_for_filter(board: Board, team_state: TeamState,
                             uid: str, team_filter: str):
    """The tasks that belong to ``uid`` after applying the classification filter.

    The operator's own tasks come from the local ``board``; everyone else's come
    from ``team_state.foreign_tasks()`` filtered by owner.  The filter semantics
    are documented in ``render_team_filter_chrome``.
    """
    team_ids = team_state.team_project_ids()
    if uid == team_state.user_id:
        tasks = list(board.tasks)
    else:
        tasks = [t for t, owner in team_state.foreign_tasks() if owner == uid]
    if team_filter == "todo":
        return tasks
    if team_filter == "equipo":
        return [t for t in tasks if t.project_id in team_ids]
    if team_filter == "personal":
        return [t for t in tasks if t.project_id not in team_ids]
    return tasks


def _self_sync_age_minutes(team_state: TeamState) -> int | None:
    """Minutes since the operator's own last push, or None if never pushed."""
    pushed_at = team_state.last_push_at
    if not isinstance(pushed_at, str):
        return None
    try:
        from datetime import datetime, timezone
        dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
        return int((datetime.now(timezone.utc) - dt).total_seconds() // 60)
    except ValueError:
        return None


def _format_sync_age(age: int | None) -> str:
    """A short, width-honest age label."""
    if age is None:
        return "—"
    if age < 60:
        return f"{age}m"
    return f"{age // 60}h{age % 60:02d}"


# ---------------------------------------------------------------------------
# view: STANDUP  (V3 team home — one row per roster member)
# ---------------------------------------------------------------------------
def render_standup(board, show_archived, selected_id, today=None,
                   width=68, height=0, line_map=None,
                   team_state: TeamState | None = None,
                   team_filter: str = "equipo") -> Text:
    """The V3 team home: one row per roster member.

    Each row shows the member name, a load bar (``▰▱``) of open team tasks
    against a sensible maximum, the member's top open task title + phase, and
    the sync age. The operator's own row carries a bright spine. Stale rows
    wear the ``over`` tone; fresh rows wear ``mut``.

    When team mode is off ``team_state`` is ``None`` and the body says so.
    """
    today = today or date.today()
    w = _clamp_width(width)
    inner = w

    chrome = render_team_filter_chrome(team_filter)
    lines = [_head(board, c("STANDUP", "bright", bold=True) + c(" · ", "mut") + chrome,
                    "", w)]
    lines.append(head_rule(w))

    if team_state is None:
        msg = "team mode off — set a shared directory"
        lines.append(line(c(fit(escape(msg), inner), "mut")))
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    roster = team_state.roster()
    if not roster:
        msg = "no roster — check team.json"
        lines.append(line(c(fit(escape(msg), inner), "mut")))
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    names = team_state.member_names()
    hues = team_state.member_hues()
    max_load = 5
    load_bar_w = max_load

    for member in roster:
        uid = member["id"]
        name = escape(names.get(uid, uid))
        hue = hues.get(uid, "mut")
        is_self = uid == team_state.user_id

        tasks = _member_tasks_for_filter(board, team_state, uid, team_filter)
        open_tasks = [t for t in tasks if not board.is_done(t)]
        load = min(len(open_tasks), max_load)
        bar = "▰" * load + "▱" * (max_load - load)

        # top task: first open task by due date, or first task overall if none open
        candidates = sort_by_due(open_tasks) if open_tasks else sort_by_due(tasks)
        top = candidates[0] if candidates else None

        if uid == team_state.user_id:
            age = _self_sync_age_minutes(team_state)
        else:
            age = team_state.sync_age(uid)
        age_text = _format_sync_age(age)

        tone = sync_tone(team_state, uid)
        # the operator's own row is identifiable by a bright spine
        prefix = c("▌", "bright") + " " if is_self else c("▎", hue) + " "
        prefix_w = 2

        # right side: sync age, with a little breathing room
        right = c(age_text, "over" if tone == "over" else "dim")
        right_w = vis(age_text)

        # name column: generous but not greedy
        name_w = min(12, max(4, inner - prefix_w - load_bar_w - 1 - right_w - 1 - 1))
        name_field = c(fit(name, name_w), tone, bold=is_self)

        # task column fills the rest
        task_x = prefix_w + name_w + 1 + load_bar_w + 1
        task_w = max(0, inner - task_x - right_w - 1)
        if top is not None:
            phase = escape(str(top.phase))
            tail = f" · {phase}"
            tail_w = vis(tail)
            title_w = max(0, task_w - tail_w)
            title = escape(fit(top.title, title_w))
            task_field = c(title, tone) + c(tail, "dim")
        else:
            task_field = c(fit("—", task_w), "dim")

        row = prefix + name_field + " " + c(bar, "mut") + " " + task_field
        # pad to inner exactly, then append right with one space
        row_vis = vis(_strip(row))
        pad = max(0, inner - row_vis - right_w - 1)
        if pad:
            row += " " * pad
        row += " " + right
        lines.append(line(row))

    lines.append(bottom(None, w))
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# view: PEOPLE  (V2 people lanes — axis is WHO, not project)
# ---------------------------------------------------------------------------
def render_people(board, show_archived, selected_id, today=None,
                  width=68, height=0, line_map=None,
                  team_state: TeamState | None = None,
                  team_filter: str = "equipo") -> Text:
    """The V2 people-lanes view: one lane per roster member.

    Each lane header names the member and shows their sync age; the operator's
    own lane carries a bright spine and a bold label. Cards below the header
    are drawn with ``card_cell``; foreign cards carry the read-only ``◦`` mark
    in the quiet mut house. The classification filter changes which tasks are
    visible in each lane without touching the merged model.
    """
    today = today or date.today()
    w = _clamp_width(width)
    inner = w
    marks = link_marks(board)            # board tasks only; a teammate's paint none

    chrome = render_team_filter_chrome(team_filter)
    lines = [_head(board, c("PEOPLE", "bright", bold=True) + c(" · ", "mut") + chrome,
                    "", w)]
    lines.append(head_rule(w))

    if team_state is None:
        msg = "team mode off — set a shared directory"
        lines.append(line(c(fit(escape(msg), inner), "mut")))
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    roster = team_state.roster()
    if not roster:
        msg = "no roster — check team.json"
        lines.append(line(c(fit(escape(msg), inner), "mut")))
        lines.append(bottom(None, w))
        return to_text(lines, height, w)

    names = team_state.member_names()
    hues = team_state.member_hues()
    prefix_w = 2

    for member in roster:
        uid = member["id"]
        name = escape(names.get(uid, uid))
        hue = hues.get(uid, "mut")
        is_self = uid == team_state.user_id

        tasks = _member_tasks_for_filter(board, team_state, uid, team_filter)
        tasks = sort_by_due(tasks)

        if uid == team_state.user_id:
            age = _self_sync_age_minutes(team_state)
        else:
            age = team_state.sync_age(uid)
        age_text = _format_sync_age(age)
        tone = sync_tone(team_state, uid)

        # lane header: spine + name + sync age
        prefix = c("▌", "bright") + " " if is_self else c("▎", hue) + " "
        right = c(age_text, "over" if tone == "over" else "dim")
        right_w = vis(age_text)
        name_w = max(0, inner - prefix_w - 1 - right_w)
        name_field = c(fit(name, name_w), tone, bold=is_self)
        header_row = prefix + name_field + " " + right
        lines.append(line(header_row))

        if not tasks:
            lines.append(line("  " + c(fit("—", max(0, inner - prefix_w)), "dim")))
        else:
            for t in tasks:
                readonly = not is_self
                card = card_cell(t, board, max(0, inner - prefix_w),
                                 t.id == selected_id, today=today,
                                 readonly=readonly, marks=marks)
                lines.append(line("  " + card))
                if line_map is not None:
                    line_map[t.id] = len(lines) - 1

    lines.append(bottom(None, w))
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# view: KANBAN  (one column per phase with EVERY task, grouped by project;
#                `tab` switches to a project x phase matrix)
# ---------------------------------------------------------------------------
MIN_COL = 12        # a phase column narrower than this shows nothing useful


def _phase_window(board: Board, grid: int, selected: Task | None,
                  min_col: int = MIN_COL) -> tuple[int, list[int]]:
    """(start, widths) for the phases that fit in `grid` cells at >= `min_col`.

    `grid` includes the 1-cell separators between columns. When not every phase
    fits, the window follows the selected task's phase so navigating into a
    hidden phase brings it on screen."""
    n = len(board.phases)
    fits = max(1, min(n, (grid + 1) // (min_col + 1)))
    if fits >= n:
        start = 0
    else:
        sel = board.phase_index(selected) if selected is not None else 0
        start = max(0, min(n - fits, sel - (fits - 1) // 2))
    return start, distribute(grid - (fits - 1), fits)


def _windowed_header(board: Board, start: int, widths: list[int],
                     tasks: list[Task], n: int | None = None) -> list[str]:
    """Phase-name header cells, with `◂` / `▸ N` marks for hidden phases.

    Every cell ends with the WIP tag (HLR-005, LLR-005.2): ` n/limit` when the
    phase has a limit, bare ` n` when it does not — `n` counted from
    `phase_buckets` over the view's visible tasks. The tag is laid out LAST
    and the phase name is truncated BEFORE it, so the count survives width
    pressure (the tag-last layout of the approved proto). It burns in the
    `over` tone ONLY when strictly over the limit — exactly AT the limit is
    calm (the off-by-one is the cheapest mutation here)."""
    n = len(board.phases) if n is None else n   # the phases a window can hide
    end = start + len(widths)
    buckets = phase_buckets(board, tasks)
    cells = []
    for i, wc in enumerate(widths):
        phase = board.phases[start + i]
        count = len(buckets[start + i])
        limit = board.wip_limit(phase)
        tag = f" {count}/{limit}" if limit is not None else f" {count}"
        tone = "over" if (limit is not None and count > limit) else "mut"
        pre = "◂ " if (i == 0 and start > 0) else ""
        suf = f" ▸ {n - end}" if (i == len(widths) - 1 and end < n) else ""
        avail = wc - len(pre) - len(suf)
        if avail < 1:                       # no room for a label -> markers only
            cells.append(c(fit((pre + suf).strip(), wc), "mut"))
            continue
        name_w = max(0, avail - vis(tag))   # the tag survives width pressure
        cells.append(c(pre, "mut")
                     + c(escape(fit(phase.upper(), name_w)), "hd", bold=True)
                     + c(fit(tag, avail - name_w), tone)
                     + c(suf, "mut"))
    return cells


def kanban_work(tasks: list[Task]) -> list[Task]:
    """The kanban lays out WORK: a milestone is never a card, a count or a WIP
    tag in any presentation (LLR-603.1, D-607) — it rides its project's band
    rule. ONE seat, read by every presentation, the nav and the `/` counts."""
    return [t for t in tasks if not t.milestone]


def _kanban_groups(board, tasks, show_archived) -> list[tuple[str, str, list[Task]]]:
    """(name, color, tasks) per project that owns any of `tasks`, Inbox last."""
    groups = []
    for p in board.visible_projects(show_archived):
        items = [t for t in tasks if t.project_id == p.id]
        if items:
            groups.append((p.name, p.color, items))
    inbox = [t for t in tasks if board.project_by_id(t.project_id) is None]
    if inbox:
        groups.append(("Inbox", "dim", inbox))
    return groups


# --- THE ONE ordering seat (HLR-003/HLR-004, LLR-003.1) -----------------------
# Sort and group modes are VIEW state, held on the app and passed in. This seat
# answers "in what order do this column's tasks appear" for BOTH the renderer
# and the navigator — the batch's named trap is a second ordering site that
# silently keeps the default, so there is exactly one function and two callers.
_KANBAN_SORT_MODES = ("project", "priority", "due", "recent", "unblock")
_KANBAN_GROUP_MODES = ("project", "priority", "horizon")
_PRIO_RANK = {"high": 0, "normal": 1, "low": 2}


def _recent_first(tasks: list[Task]) -> list[Task]:
    """`phase_changed` newest first, unknown stamps sunk, ties in board order
    (ISO date stamps sort lexicographically; sorted() is stable, and `reverse`
    does not disturb equal keys). None is UNKNOWN and sinks — never read as 0."""
    return sorted(tasks, key=lambda t: t.phase_changed or "", reverse=True)


# The name of the band group `kanban_order(band=True)` puts first. NUL-led so
# no user-typed project name can equal it; only the grouped renderer reads it,
# and it draws the band's own divider instead of a group header.
KANBAN_BAND = "\x00high-band"


def kanban_order(board, tasks, show_archived, *, group="project",
                 sort="project", collapsed=False, focus=None,
                 today=None, band=False) -> list[tuple[str, str, list[Task]]]:
    """The ordered `(name, color, tasks)` groups for ONE kanban column, under
    the active group/sort modes. Pure: no I/O, no mutation of `board`/`tasks`.

    Sort (intra-group, ALL modes STABLE — a tie the keys leave open keeps the
    board's pre-sort order, §6.5 AMD-09): `project` = board order as given;
    `priority` = blocked first, then high→normal→low, ties by due (undated
    sink); `due` = `sort_by_due` semantics with blocked first; `recent` =
    `_recent_first`; `unblock` = unblocked tasks with the most dependents first,
    blocked tasks sink. Group: `project` = `_kanban_groups` verbatim (Inbox
    last); `priority` = High/Normal/Low; `horizon` = Overdue/This week/Later/
    No date by `urgency()`, plus a trailing `Done` group — dim tone, its OWN
    pinned `phase_changed`-desc order regardless of the sort mode (§6.5
    AMD-04/D-11: `urgency()` reports done before reading any date). Empty
    groups are omitted — an empty group header is a ghost mark.

    `band=True` (K4, owner verdict 2026-09-30) lifts the column's OPEN high
    cards — not done, not archived, blocked included — out of their groups into
    a first group named KANBAN_BAND, after the focus filter and sorted like any
    group. Only the grouped presentation asks for it (renderer AND navigator,
    so the cursor walks what is drawn); with group=priority the High group
    already is the band, so none is added."""
    if collapsed:            # a collapsed column contributes NOTHING (R-07)
        return []
    if focus is not None:    # a project focus hides every other project (R-08)
        tasks = [t for t in tasks if t.project_id == focus]
    band_items: list[Task] = []
    if band and group != "priority":
        band_items = [t for t in tasks if t.priority == "high"
                      and not board.is_done(t) and not t.archived]
        lifted = {id(t) for t in band_items}
        tasks = [t for t in tasks if id(t) not in lifted]
    pinned: str | None = None
    if group == "priority":
        groups = [(label, color, [t for t in tasks if t.priority == value])
                  for value, label, color in (("high", "High", "over"),
                                              ("normal", "Normal", "mut"),
                                              ("low", "Low", "dim"))]
        groups = [g for g in groups if g[2]]
    elif group == "horizon":
        today = today or date.today()
        buckets: dict[str, list[Task]] = {"overdue": [], "week": [],
                                          "later": [], "none": [], "done": []}
        for t in tasks:
            u = urgency(t, today, board)
            buckets["week" if u == "today" else u].append(t)
        groups = [(label, color, buckets[key])
                  for key, label, color in (("overdue", "Overdue", "over"),
                                            ("week", "This week", "hd"),
                                            ("later", "Later", "mut"),
                                            ("none", "No date", "dim"))]
        groups = [g for g in groups if g[2]]
        if buckets["done"]:
            pinned = "Done"
            groups.append(("Done", "dim", _recent_first(buckets["done"])))
    else:                    # "project" — today's grouping, Inbox last
        groups = _kanban_groups(board, tasks, show_archived)
    if band_items:
        groups.insert(0, (KANBAN_BAND, "ink", band_items))
    if sort == "project":
        return groups
    if sort == "recent":
        def order(items: list[Task]) -> list[Task]:
            return _recent_first(items)
    elif sort == "priority":
        def order(items: list[Task]) -> list[Task]:
            return sorted(items, key=lambda t: (
                not t.blocked, _PRIO_RANK.get(t.priority, 1),
                parse_iso(t.due_date) is None,
                parse_iso(t.due_date) or date.max))
    elif sort == "unblock":
        # board-wide dependency counts, computed once per call
        counts = {t.id: unblocks_count(board, t)
                  for t in board.tasks
                  if not board.is_done(t) and not t.archived}

        def order(items: list[Task]) -> list[Task]:
            return sorted(items, key=lambda t: (
                t.blocked, -counts.get(t.id, 0)))
    else:                    # "due" — sort_by_due semantics, blocked first
        def order(items: list[Task]) -> list[Task]:
            return sorted(items, key=lambda t: (
                not t.blocked, parse_iso(t.due_date) is None,
                parse_iso(t.due_date) or date.max))
    return [(name, color, items if name == pinned else order(items))
            for name, color, items in groups]


# --- the readable board (batch 2026-10-02-batch-03: K-A + R-1b) -------------
# The grouped presentation draws BANDS across the columns: a band rule names a
# group ONCE, the group's cards sit under it column by column, two rows each,
# and the last phase is a narrow rail on the right. The open high cards ride ONE
# band above every other, capped at two thirds of the body. Renderer and navigator both
# read `kanban_plan` — one seat, so the cursor walks what is drawn (F-3).
KANBAN_RAIL_WIDE = 16       # the rail drawing done titles, from KANBAN_WIDE cells
KANBAN_RAIL_NARROW = 7      # the rail as a count (narrower, or collapsed)
KANBAN_WIDE = 100
KANBAN_HEAD_ROWS = 3        # the head row, the phase row, the rule


class KanbanBand(NamedTuple):
    name: str
    color: str
    project: object          # the band's Project, or None (Inbox, another group mode)
    cols: list               # per open phase: the band's cards, in seat order
    done: list               # every done task of the band, newest first
    rail: list               # the done tasks the rail draws as titles
    n_open: int              # the group's open cards, its highs in the high band included
    n_high: int              # the group's cards drawn in the high band


class KanbanPlan(NamedTuple):
    tasks: list              # the visible tasks, after the focus
    start: int               # the first open phase drawn
    widths: list             # the drawn open columns' widths
    rail_w: int
    rail_titles: bool        # done tasks drawn as selectable titles
    high: list               # per open phase: the high band's cards
    overflow: list           # per open phase: open highs the cap left in their bands
    bands: list


def _cell_rows(n: int) -> int:
    """The rows `n` stacked two-row cards take, a `┈` row between each two."""
    return 3 * n - 1 if n else 0


def _kanban_widths(room: int, desired: list[int]) -> list[int]:
    """`room` cells over the columns by what their titles want (LLR-302.1): in
    proportion to the wants (the approved frames' rule), the remainder to the
    widest wants first; when that leaves a column under MIN_COL, every column
    gets MIN_COL first and the rest goes by the want above it. Sums to `room`."""
    k = len(desired)
    if room < k * MIN_COL:
        return distribute(room, k)

    def split(total: int, weights: list[int]) -> list[int]:
        if not sum(weights):
            return distribute(total, k)
        shares = [total * x // sum(weights) for x in weights]
        for i in sorted(range(k), key=lambda i: (-desired[i], i))[:total - sum(shares)]:
            shares[i] += 1
        return shares

    widths = split(room, desired)
    if min(widths) >= MIN_COL:
        return widths
    return [MIN_COL + s for s in split(room - k * MIN_COL, [d - MIN_COL for d in desired])]


def kanban_plan(board, show_archived, selected_id, today, width, height, *,
                sort="project", group="project", collapsed=False,
                focus=None) -> KanbanPlan:
    """THE seat of the grouped kanban (LLR-301.1): which cards each band holds
    per column, the high band and its cap, the rail and the column window —
    all through `kanban_order`, never a second ordering."""
    today = today or date.today()
    w = _clamp_width(width)
    tasks = kanban_work(board.visible_tasks(show_archived))
    if focus is not None and board.project_by_id(focus) is not None:
        tasks = [t for t in tasks if t.project_id == focus]
    n_open = len(board.phases) - 1
    buckets = phase_buckets(board, tasks)
    seat = {"group": group, "sort": sort, "focus": focus, "today": today}
    cap = max(5, 2 * (height - KANBAN_HEAD_ROWS) // 3) if height else None  # LLR-306.1
    high, overflow, rest = [], [], []
    for bucket in buckets[:n_open]:
        groups = kanban_order(board, bucket, show_archived, band=True, **seat)
        lifted = groups[0][2] if groups and groups[0][0] == KANBAN_BAND else []
        shown = lifted
        if cap is not None and _cell_rows(len(lifted)) > cap:
            shown = lifted[:cap // 3]
        high.append(shown)
        overflow.append(len(lifted) - len(shown))
        drawn = {id(t) for t in shown}
        rest.append([t for t in bucket if id(t) not in drawn])

    def keyed(items_by_group) -> dict:
        """The seat's groups by identity — two projects may share a name."""
        out: dict = {}
        for name, color, items in items_by_group:
            p = board.project_by_id(items[0].project_id) if group == "project" else None
            out.setdefault((name, p.id if p else None), (color, p, []))[2].extend(items)
        return out

    cols = [keyed(kanban_order(board, r, show_archived, **seat)) for r in rest]
    done = keyed(kanban_order(board, buckets[-1], show_archived, **seat)) if buckets else {}
    in_high = keyed(kanban_order(board, [t for col in high for t in col],
                                 show_archived, **seat))
    rail_titles = w >= KANBAN_WIDE and not collapsed
    grouped = keyed(kanban_order(board, tasks, show_archived, **seat))
    if group == "project":
        # D-623: a project whose only open items are milestones still draws its
        # rule-only band (its head counts the milestones). The work-card groups
        # above never saw it — admit it here, in project order.
        for p in board.visible_projects(show_archived):
            if focus is not None and p.id != focus:
                continue
            if (p.name, p.id) not in grouped:
                ms = band_milestones(board, p, today, show_archived)
                if ms:
                    grouped[(p.name, p.id)] = (p.color, p, [])
    bands = []
    for key, (color, project, _all) in grouped.items():
        band_cols = [c_.get(key, (None, None, []))[2] for c_ in cols]
        band_done = _recent_first(done.get(key, (None, None, []))[2])
        ms = (band_milestones(board, project, today, show_archived)
              if project is not None else [])
        if not any(band_cols) and not band_done and not ms:
            continue
        rail = band_done if rail_titles else []
        room = max([_cell_rows(len(c_)) for c_ in band_cols] + [3])
        if 2 * len(rail) > room:
            rail = rail[:(room - 1) // 2]
        n_high = len(in_high.get(key, (None, None, []))[2])
        band_open = (sum(1 for c_ in band_cols for t in c_ if not t.archived) + n_high)
        if not band_open and not band_done and ms:
            band_open = sum(1 for kind, _t in ms if kind != "reached")
        bands.append(KanbanBand(key[0], color, project, band_cols, band_done, rail,
                                band_open, n_high))
    rail_w = KANBAN_RAIL_WIDE if rail_titles else KANBAN_RAIL_NARROW
    if not n_open:                  # one phase: nothing is open, the rail is the board
        rail_w = w
    start, widths = 0, []
    if n_open:
        grid = w - rail_w - 1                  # the open columns and their `│`s
        fits = max(1, min(n_open, (grid + 1) // (MIN_COL + 1)))
        if fits < n_open:                      # the shipped window: follow the selection
            sel = board.task_by_id(selected_id)
            s = min(board.phase_index(sel), n_open - 1) if sel is not None else 0
            start = max(0, min(n_open - fits, s - (fits - 1) // 2))
        desired = [max([MIN_COL] + [vis(t.title) + 5 for t in buckets[i]])
                   for i in range(start, start + fits)]
        widths = _kanban_widths(grid - (fits - 1), desired)
    return KanbanPlan(tasks, start, widths, rail_w, rail_titles, high, overflow, bands)


def kanban_nav(plan: KanbanPlan) -> list[list[str]]:
    """The arrow-key columns: one per open phase, then the rail when it draws
    titles — every card the board draws when nothing is windowed, in draw order
    (the window follows the selection, as the phase window always has)."""
    cols = [[t.id for t in plan.high[i]] + [t.id for b in plan.bands for t in b.cols[i]]
            for i in range(len(plan.high))]
    if plan.rail_titles:
        cols.append([t.id for b in plan.bands for t in b.rail])
    return cols


def _wrap_title(title: str, w: int) -> tuple[str, str]:
    """(head, rest): the title cut on a word boundary at `w` cells. A first word
    wider than `w` is cut with `…` and leaves no rest."""
    if vis(title) <= w:
        return title, ""
    words, head = title.split(" "), ""
    for i, word in enumerate(words):
        cand = f"{head} {word}" if head else word
        if vis(cand) > w:
            break
        head = cand
    if not head:
        return fit(title, w), ""
    return head, " ".join(words[i:])


def _card_meta(task, board, today, marks, tag) -> list[tuple[str, str]]:
    """Row 2's tokens, the least needed first: `_fit_indicators` sheds from the
    left, so the due token is the last to go (LLR-301.2)."""
    toks: list[tuple[str, str]] = []
    if has_url(task):
        toks.append(("↗", "mut"))
    if task.images:
        toks.append(("▤", "mut"))
    if not board.is_done(task):
        # the kanban card's age follows the counter unit too (R-E4-1: R-E1-9 named
        # only `card_cell`; AT-5412 found this seat)
        age = _age_count(task, today, board)
        if age is not None:
            toks.append((f"·{age}{_counter_unit(board)}", "dim"))
    # the link marks go before the project tag (shed first): the high band's
    # tag says whose card it is, an accepted mark (A2 R-1b) — amendment A-3
    toks.extend(_link_tokens(task, board, marks))
    if tag:
        toks.append(tag)
    names = mention_names(task, board.people)
    if names:
        # `@Ana+1` just before the last token (the due), so it goes before the date
        # does when the row is tight (batch 2026-10-21-batch-01, item 4 A)
        toks.append((f"@{names[0].split()[0]}" + (f"+{len(names) - 1}" if len(names) > 1 else ""),
                     "pink"))
    if task.archived:
        toks.append((ARCHIVED_MARK, "ash"))
    else:
        dtok, dcol = reldue_token(task, today, board, include_done=True)
        if dtok:
            toks.append((dtok, dcol))
    return toks


def kanban_card(task, board, wc, selected, *, today, marks=None,
                tag=None, lens_mark: bool = False) -> tuple[str, str]:
    """A kanban card as two rows of exactly `wc` cells (LLR-301.2): the title
    across the column on row 1 (after the shipped badge), its rest and the
    meta strip on row 2. Widths are measured on PLAIN text; each title piece is
    escaped after it is cut. With `lens_mark` a card in a priority/horizon
    lens grouping prefixes its origin board's `▌` and lays the card out in
    `wc - 1` cells (LLR-5631.8)."""
    if wc <= 0:
        return "", ""
    if lens_mark and wc > 1:
        p = board.project_by_id(task.project_id)
        o = origin(board, p) if p is not None else None
        if o is not None:
            r1, r2 = kanban_card(task, board, wc - 1, selected,
                                 today=today, marks=marks, tag=tag)
            return _origin_mark(o) + r1, " " + r2
    hue = project_color(board, task)
    spine1 = c("▲", "over") if task.blocked else c("▊", hue)
    if wc == 1:
        return spine1, c("▊", hue)
    badge, bw = "", 0
    if not board.is_done(task) and not task.archived and wc >= 9:
        token, tone = PRIORITY_BADGE.get(task.priority, PRIORITY_BADGE["normal"])
        badge, bw = f"[b reverse {HEX[tone]}]{token}[/] ", 3
    tw = wc - 2 - bw
    head, rest = _wrap_title(task.title, tw)
    tokens = _card_meta(task, board, today, marks, tag)
    keep = tw - (1 + cell_len(tokens[-1][0]) if tokens else 0)
    if rest and keep < 2:
        # no room for the rest beside the last fact: row 1 says the title goes
        # on (`…`) and row 2 keeps the due token (LLR-301.2)
        head, rest = fit(task.title, tw), ""
    row1 = spine1 + " " + badge + _title_piece(task, fit(head, tw), selected)
    if rest:
        if vis(rest) > keep:
            rest = fit(rest, keep)
        room = tw - vis(rest)
        meta, used = _fit_indicators(tokens, room)
        row2 = (c("▊", hue) + " " + " " * bw + _title_piece(task, rest, selected)
                + meta + " " * (room - used))
    else:
        meta, used = _fit_indicators(tokens, wc - 1)
        row2 = c("▊", hue) + meta + " " * (wc - 1 - used)
    return row1, row2


def _project_tags(board) -> dict:
    """{project id: tag}: the shortest run of leading words of the name that no
    other visible project's name starts with (D-307), the whole name if none."""
    names = {p.id: p.name for p in board.visible_projects(True)}
    out = {}
    for pid, name in names.items():
        words = name.split(" ")
        others = [n for q, n in names.items() if q != pid]
        out[pid] = next((" ".join(words[:k]) for k in range(1, len(words))
                         if not any(o.split(" ")[:k] == words[:k] for o in others)),
                        name)
    return out


def _kanban_cell(cards, board, wc, selected_id, today, marks,
                 tags=None, *, lens_mark: bool = False) -> list[tuple[str, str | None]]:
    """One band's rows in one column: its cards, one `┈` row between each two.
    In a lens priority/horizon grouping (`lens_mark`) each card carries its
    origin board's `▌` (LLR-5631.8)."""
    rows: list[tuple[str, str | None]] = []
    for k, t in enumerate(cards):
        if k:
            rows.append((c("┈" * wc, "frame"), None))
        tag = None
        if tags is not None:
            p = board.project_by_id(t.project_id)
            tag = (tags.get(p.id, p.name), p.color) if p else ("Inbox", "dim")
        kw = {"lens_mark": True} if lens_mark else {}
        r1, r2 = kanban_card(t, board, wc, t.id == selected_id, today=today,
                             marks=marks, tag=tag, **kw)
        rows += [(r1, t.id), (r2, None)]
    return rows


def _due_fact(d: date, today: date, board: Board | None = None,
              project_id: str | None = None) -> tuple[str, str]:
    n = counter_days(today, d, board, project_id=project_id)
    unit = _counter_unit(board)
    if n < 0:
        return f"{-n}{unit} late", "over"
    if n == 0:
        return "due today", "soon"
    return f"due +{n}{unit}", "soon" if n <= 7 else "dim"


def _band_rule(facts: list[tuple], seps: list[int], w: int) -> str:
    """A band rule (LLR-303.1): `(text, tone[, bold])` facts left to right,
    clipped at `w`, then a `─` rule with `┼` under each column separator past
    the text."""
    out, used = [], 0
    for text, tone, *bold in facts:
        if used >= w:
            break
        text = fit(text, w - used) if vis(text) > w - used else text
        out.append(c(_literal(text), tone, bool(bold) and bold[0]))
        used += vis(text)
    if used < w:
        tail = ["─"] * (w - used - 1)
        for x in seps:
            if 0 <= x - used - 1 < len(tail):
                tail[x - used - 1] = "┼"
        out.append(" " + c("".join(tail), "frame"))
    return "".join(out)


def _band_facts(band: KanbanBand, today: date, board: Board,
                finish: str = "", show_info: bool = False) -> list[tuple]:
    """The band's facts left to right. The plan-finish text is NOT built here:
    the caller passes the `finish` it decided to draw (`""` for none), inserted
    at its base place — after `at risk`, before `project …` (LLR-5101.3). The
    ` · project <due fact>` is appended when the project has a readable due,
    except when `finish` says ` · on the due` (LLR-5102.1, R-E1-2) — a past due
    included (LLR-5102.2, the owner's verdict i2, R-OWN-3). When `show_info` is
    True, inserts dim ` · info` after the open/high counts (LLR-6111.1)."""
    facts = [("▐ ", band.color), (band.name, band.color, True),
             (f"  {band.n_open} open", "mut")]
    if band.n_high:
        facts.append((f" · {band.n_high} high ↑", "mut"))
    p = band.project
    if p is not None:
        if show_info:
            facts.append((" · info", "mut"))
        o = origin(board, p)
        if o is not None:
            name = fit(_board_name(o.board_name), 14).rstrip()
            tone = (f"chip-{o.board_colour}"
                    if o.board_colour in PROJECT_COLORS else "chip-violet")
            facts = [(f" {name} ", tone, True), (" ", "mut")] + facts
        if p.status == "at_risk":
            facts.append((" · at risk", "over"))
        if finish:
            facts.append((" · " + finish, "mut"))
        due = parse_iso(p.due_date)
        if due is not None and not finish.endswith(" · on the due"):
            text, tone = _due_fact(due, today, board, p.id)
            facts.append((" · project " + text, tone))
    return facts


def band_milestones(board: Board, project, today: date,
                    show_archived: bool = False) -> list[tuple[str, Task]]:
    """`(kind, task)` for a project's band rule (LLR-603.2, M-2): its visible,
    non-archived, dated milestones — the late ones first (by due), then the
    upcoming ones (by due), then the ONE reached milestone with the latest due."""
    ms = [t for t in board.visible_tasks(show_archived)
          if t.project_id == project.id and t.milestone and not t.archived
          and parse_iso(t.due_date) is not None]
    open_ = sort_by_due([t for t in ms if not board.is_done(t)])
    late = [("late", t) for t in open_ if parse_iso(t.due_date) < today]
    ahead = [("ahead", t) for t in open_ if parse_iso(t.due_date) >= today]
    reached = sort_by_due([t for t in ms if board.is_done(t)])[-1:]
    return late + ahead + [("reached", t) for t in reached]


def band_milestone_facts(items: list[tuple[str, Task]], room: int, color: str,
                         today: date, board: Board) -> list[tuple]:
    """Lay the band's milestones into `room` cells (LLR-603.2): as many as can keep
    a title of at least 8 cells, the first ones whole first; then dates only; then
    `── +N ◆` for the open ones left out (reached never counted); and when not
    one date fits, `+N ◆` alone if it fits (D-619). Facts for `_band_rule`.
    Each milestone's glyph piece is its mark from the seat — the class shape in
    the class colour, `◆` in `mut` unclassified — while the date and the state
    text keep their per-kind tones (LLR-2604.2); the `+N ◆` tails count open
    milestones of every class, so they keep the plain diamond."""
    def piece(kind, t, tw):
        d = parse_iso(t.due_date)
        n = counter_days(today, d, board, t)
        unit = _counter_unit(board)
        if kind == "late":
            tone, dk, tk, rel, rk = "over", "over", "hd", f" · {-n}{unit} late", "over"
        elif kind == "ahead":
            tone, dk, tk, rk = color, "ink", "hd", "soon" if n == 0 else "mut"
            rel = " · today" if n == 0 else f" · in {n}{unit}"
        else:
            tone, dk, tk, rel, rk = "reached", "reached", "reached", " ✓", "reached"
        glyph, style, _chip = milestone_mark(t, board, today)
        out = [(glyph + " ", style), (_md(d), dk)]
        if tw:
            out.append((" " + fit(t.title, tw), tk))
        return out + [(rel, rk)]

    def plen(fs):
        return sum(vis(f[0]) for f in fs)

    def lay(n, tws):
        out = []
        for i, ((kind, t), tw) in enumerate(zip(items[:n], tws)):
            out += ([(" ── ", "frame")] if i else []) + piece(kind, t, tw)
        more = sum(1 for kind, _t in items[n:] if kind != "reached")
        return out + ([(f" ── +{more} ◆", "mut")] if more else [])

    for n in range(len(items), 0, -1):
        spare, tws = room - plen(lay(n, [0] * n)), []
        for i, (_kind, t) in enumerate(items[:n]):
            tw = min(vis(t.title), spare - 9 * (n - 1 - i) - 1)
            if tw < 8:
                break
            tws.append(tw)
            spare -= tw + 1
        if len(tws) == n:
            return lay(n, tws)
    for n in range(len(items), 0, -1):
        out = lay(n, [0] * n)
        if plen(out) <= room:
            return out
    more = sum(1 for kind, _t in items if kind != "reached")
    return [(f"+{more} ◆", "mut")] if more and len(f"+{more} ◆") <= room else []


def band_rule_facts(board: Board, band: KanbanBand, today: date, show_archived: bool,
                    w: int) -> tuple[list[tuple], bool]:
    """(facts, carries a ◆) for one band rule — THE seat both the renderer and the
    `?` legend read, so the legend names `◆` exactly when a rule draws one (code
    review K-1, the no-ghost law). Only the project grouping's bands have a project
    (D-607). A project band draws its `ends` fact only when the milestone run is
    unchanged by it and the whole rule fits `w` (LLR-5101.1, LLR-5101.4); the
    finish is the first fact given up, whole (R-E1-1), and the `project …` due
    fact is dropped when the drawn finish says `on the due` (LLR-5102.1/.2)."""
    facts = _band_facts(band, today, board)
    if band.project is None:
        return facts, False
    p = band.project
    finish = plan_finish_text(project_end(board, p.id), parse_iso(p.due_date),
                              project_calendar(board, p.id))
    items = band_milestones(board, p, today, show_archived)

    def run_for(candidate: list[tuple]) -> list[tuple]:
        room = w - sum(vis(f[0]) for f in candidate) - 4 - 2
        return band_milestone_facts(items, room, band.color, today, board) if items else []

    bare_run = run_for(facts)
    bare = facts + ([(" ── ", "frame")] + bare_run if bare_run else [])
    has_info = project_has_info(p)
    # Preference order when room permits without altering milestones (LLR-6111.1):
    # (info + finish) -> (info only) -> (finish only) -> bare.
    attempts: list[tuple[str, bool]] = []
    if has_info and finish:
        attempts.append((finish, True))
    if has_info:
        attempts.append(("", True))
    if finish:
        attempts.append((finish, False))
    for fin_txt, want_info in attempts:
        cand_facts = _band_facts(band, today, board, fin_txt, show_info=want_info)
        cand_run = run_for(cand_facts)
        cand = cand_facts + ([(" ── ", "frame")] + cand_run if cand_run else [])
        if cand_run == bare_run and sum(vis(f[0]) for f in cand) <= w:
            return cand, bool(cand_run)
    return bare, bool(bare_run)


def _rail_cells(band: KanbanBand, plan: KanbanPlan, selected_id, today,
                board: Board) -> list[str]:
    """The band's rail cells (LLR-304.1): done titles over `done Nd ago`, the
    rest counted; or the count over the newest one's age. The age counts in the
    board's unit, never negative, no token for an unknown stamp (E3-C2-5)."""
    rw, out = plan.rail_w, []
    if not band.done:
        return out
    unit = _counter_unit(board)
    if not plan.rail_titles:
        age = _age_count(band.done[0], today, board)
        return [c(fit(f"✓{len(band.done)}", rw), "done"),
                c(fit(f"{age}{unit} ago" if age is not None else "", rw), "dim")]
    for t in band.rail:
        age = _age_count(t, today, board)
        out += [c("✓", "done") + " "
                + c(_title_piece(t, fit(t.title, rw - 2), t.id == selected_id), "mut"),
                c(fit(f"  done {age}{unit} ago" if age is not None else "", rw), "dim")]
    if len(band.done) > len(band.rail):
        out.append(c(fit(f"  +{len(band.done) - len(band.rail)} more", rw), "mut"))
    return out


def _kanban_grouped(board, show_archived, selected_id, today, w, height, line_map,
                    *, sort="project", group="project", collapsed=False,
                    focus=None, hit_map=None) -> tuple[list[str], int]:
    """(rows, pinned): the readable board — the chrome, the high band, the
    bands windowed around the selection, and the fold row (pinned) when bands
    are folded."""
    plan = kanban_plan(board, show_archived, selected_id, today, w, height, sort=sort,
                       group=group, collapsed=collapsed, focus=focus)
    focused = board.project_by_id(focus) if focus is not None else None
    n_open = len(board.phases) - 1
    marks = link_marks(board)
    sep = c("│", "frame")
    seps, x = [], 0
    col_bounds: list[tuple[int, int, str, bool]] = []
    for ci, wc in enumerate(plan.widths):
        col_bounds.append((x, x + wc, board.phases[plan.start + ci], False))
        x += wc
        seps.append(x)
        x += 1
    rail_x0 = x if plan.widths else 0
    if board.phases and plan.rail_w > 0:
        col_bounds.append((rail_x0, rail_x0 + plan.rail_w, board.phases[-1], True))

    right = c(f"{len(plan.tasks)} tasks", "mut")
    mode = c(" · grouped", "mut")
    if sort != "project":
        mode += c(f" · sort: {sort}", "mut")
    if group != "project":
        mode += c(f" · group: {group}", "mut")
    focus_span: tuple[int, int] | None = None
    if focused is not None:
        chip_w_hdr = vis(_strip(board_chip(getattr(board, "label", None))))
        fx0 = chip_w_hdr + vis(_strip(c("KANBAN", "bright", bold=True) + mode))
        mode += (c(" · focus: ", "mut")
                 + c(escape(focused.name), "mut"))
        focus_span = (fx0, chip_w_hdr + vis(_strip(c("KANBAN", "bright", bold=True) + mode)))
    head = [_head(board, c("KANBAN", "bright", bold=True) + mode, right, w, tone="bright")]
    n_done = len(phase_buckets(board, plan.tasks)[-1]) if board.phases else 0
    last = board.phases[-1].upper() if board.phases else ""
    rail_head = c(fit(f"✓ {last} {n_done}" if plan.rail_titles else f"✓{n_done}",
                      plan.rail_w), "done", bold=True)
    head.append(sep.join(_windowed_header(board, plan.start, plan.widths, plan.tasks,
                                          n=n_open))
                + (sep if plan.widths else "") + rail_head)
    head.append(rule_row({sx: "┼" for sx in seps}, w))
    if hit_map is not None:
        hit_map["kanban"] = {"cols": col_bounds, "body_y0": len(head)}
        if focus_span is not None:
            limit = (w - 1) if focus_span[1] > w else w
            if focus_span[0] < limit and min(focus_span[1], limit) > focus_span[0]:
                _add_hit(hit_map, 0, focus_span[0], min(focus_span[1], limit), "chip", "focus_exit")
        if board.phases and plan.rail_w > 0:
            _add_hit(hit_map, 1, rail_x0, rail_x0 + plan.rail_w, "chip", "collapse_toggle")
    if not plan.tasks and not plan.bands:
        if hit_map is not None:
            hit_map["kanban"]["body_y1"] = max(len(head) + 1, height)
        return head + [c(fit("  (no tasks — press 'a' to add one)", w), "dim")], 0

    shown = range(plan.start, plan.start + len(plan.widths))

    def block(cells: list[list], rail: list[str],
              rail_ids: list[str] | None = None) -> list[tuple[str, list, list]]:
        """Rows across the drawn columns and the rail, with ids and hit spans."""
        n = max([len(col) for col in cells] + [len(rail)])
        rows = []
        r_ids = rail_ids or []
        for r in range(n):
            parts = [col[r][0] if r < len(col) else " " * wc
                     for col, wc in zip(cells, plan.widths)]
            ids = [col[r][1] for col in cells if r < len(col) and col[r][1]]
            spans: list[tuple[int, int, str]] = []
            for ci, col in enumerate(cells):
                if r < len(col):
                    tid = col[r][1]
                    if tid is None and r > 0 and col[r - 1][1] is not None:
                        tid = col[r - 1][1]
                    if tid is not None:
                        cx0, cx1 = col_bounds[ci][0], col_bounds[ci][1]
                        spans.append((cx0, cx1, tid))
            if r_ids and r // 2 < len(r_ids) and plan.rail_w > 0:
                spans.append((rail_x0, rail_x0 + plan.rail_w, r_ids[r // 2]))
            rail_cell = rail[r] if r < len(rail) else " " * plan.rail_w
            rows.append((sep.join(parts) + (sep if parts else "") + rail_cell, ids, spans))
        return rows

    pinned_rows: list[tuple[str, list, list]] = []
    card_marks = (group in ("priority", "horizon")
                  and any(origin(board, p) is not None for p in board.projects))
    if any(plan.high):
        tags = _project_tags(board)
        cells = []
        for i, wc in zip(shown, plan.widths):
            col = _kanban_cell(plan.high[i], board, wc, selected_id, today, marks, tags,
                               lens_mark=card_marks)
            if plan.overflow[i]:
                col.append((c(fit(f"+{plan.overflow[i]} more ↓", wc), "mut"), None))
            cells.append(col)
        drawn = [t for col in plan.high for t in col]
        n_proj = len({t.project_id for t in drawn})
        facts = [("── ", "frame"), ("high", "ink", True),
                 (f"  {len(drawn)} open · {n_proj} project{'s' if n_proj != 1 else ''}",
                  "mut")]
        pinned_rows = [(_band_rule(facts, seps, w), [], [])] + block(cells, [])
    bands = []
    for band in plan.bands:
        cells = [_kanban_cell(band.cols[i], board, wc, selected_id, today, marks,
                              lens_mark=card_marks)
                 for i, wc in zip(shown, plan.widths)]
        rail = _rail_cells(band, plan, selected_id, today, board)
        facts, _ms = band_rule_facts(board, band, today, show_archived, w)
        rail_ids = [t.id for t in band.rail]
        rows = [(_band_rule(facts, seps, w), [], [])] + block(cells, rail, rail_ids)
        for k, tid in enumerate(rail_ids):
            rows[1 + 2 * k][1].append(tid)
        bands.append(rows)

    band_rows = [len(b) for b in bands]
    ids = [{t for r in b for t in r[1]} for b in bands]
    room = (height - len(head) - len(pinned_rows) - 1) if height else None
    keep = _fold_keep(band_rows, ids, selected_id, room)
    drawn = [r for k in keep for r in bands[k]]
    whole = keep == list(range(len(bands)))
    cut = None
    if (room is not None and room >= 3 and len(keep) == 1
            and len(drawn) > room + whole):
        body = drawn[1:]
        rows = (room - 1) - room % 3
        at = next((i for i, r in enumerate(body) if selected_id in r[1]), 0)
        start = -(-max(0, at + 2 - rows) // 3) * 3
        start = min(start, at)
        band = plan.bands[keep[0]]
        cards = {t.id for col in band.cols for t in col}
        cut = (band.name,
               len(cards & {t for r in body[:start] for t in r[1]}),
               len(cards & {t for r in body[start + rows:] for t in r[1]}))
        drawn = [drawn[0]] + body[start:start + rows]
    lines = list(head)
    for markup, row_ids, row_spans in pinned_rows + drawn:
        lines.append(markup)
        y_row = len(lines) - 1
        if line_map is not None:
            for tid in row_ids:
                line_map[tid] = y_row
        if hit_map is not None:
            for sx0, sx1, stid in row_spans:
                _add_hit(hit_map, y_row, sx0, sx1, "task", stid)
    if keep == list(range(len(bands))) and cut is None:
        if hit_map is not None:
            hit_map["kanban"]["body_y1"] = max(len(lines), height)
        return lines, 0
    # UX2-2: a late milestone folded off below marks the fold row (▲N ◆).
    late_ms = sum(
        1 for band in plan.bands[keep[-1] + 1:] if band.project is not None
        for kind, _t in band_milestones(board, band.project, today, show_archived)
        if kind == "late")
    if hit_map is not None:
        hit_map["kanban"]["body_y1"] = max(len(lines) + 1, height) - 1
    return lines + [_fold_row(plan.bands, keep, w, cut, late_ms)], 1


def _fold_keep(band_rows: list[int], ids: list[set[str]], selected_id: str | None,
               room: int | None) -> list[int]:
    """The band indices the fold keeps drawn (LLR-309.1): the earliest start that
    still draws the selection's band, then the bands below it while they fit — a
    `down` into a band already on screen moves nothing (P2 UX-14). ONE seat, read
    by both the renderer and the `?` legend, so the legend names only what the
    screen draws (CL-7)."""
    keep = list(range(len(band_rows)))
    if room is not None and sum(band_rows) > room + 1:
        s = next((i for i, x in enumerate(ids) if selected_id in x), 0)
        first = s
        while first > 0 and sum(band_rows[first - 1:s + 1]) <= room:
            first -= 1
        used, end = sum(band_rows[first:s + 1]), s + 1
        while end < len(band_rows) and used + band_rows[end] <= room:
            used += band_rows[end]
            end += 1
        keep = list(range(first, end))
    return keep


def _fold_row(bands: list, keep: list[int], w: int, cut=None, late_ms: int = 0) -> str:
    """`▲ N above: …   ▼ M below: …` (LLR-309.1 — the SHIPPED shape; the BACKLOG's
    `▾ N more` note predated it and loses), and for a band cut to the room
    `▲ k more in NAME` / `▼ m more in NAME` between them (LLR-309.2). Every count
    always prints: when the row does not fit, the `▲` names go first (P2 UX-15),
    then the cut band's name, and only then is the `▼` list clipped. A late
    milestone folded off below appends `· ▲N ◆` to the `▼` side (UX2-2)."""
    names = [f"{b.name} ({b.n_open} open)" for b in bands]
    above, below = names[:keep[0]], names[keep[-1] + 1:]
    up = f"▲ {len(above)} above" if above else ""
    down = f"▼ {len(below)} below" if below else ""
    inside = []
    if cut is not None:
        name, k, m = cut
        inside = [x for x in (f"▲ {k} more in {name}" if k else "",
                              f"▼ {m} more in {name}" if m else "") if x]
    tail = [down + (": " + ", ".join(below) if below else "")]
    full = "   ".join(x for x in [up + (": " + ", ".join(above) if above else "")] + inside
                      + tail if x)
    if vis(full) > w and (up or inside) and (inside or down):
        # the `▲` side keeps only its count; the `▼` side is clipped after its
        # own, as the approved 80×24 frame shows it
        full = "   ".join(x for x in [up] + inside + tail if x)
    if inside and vis("   ".join(x for x in [up] + inside + [down] if x)) > w:
        # even the bare counts overflow: the cut band's rule is on screen, so
        # its counts drop its name
        short = [x.split(" in ")[0] for x in inside]
        full = "   ".join(x for x in [up] + short + tail if x)
    if late_ms:
        full += f" · ▲{late_ms} ◆"
    return c(_literal(fit(full, w)), "mut")


def _kanban_band_geometry(plan: KanbanPlan, selected_id: str | None, today: date,
                          board: Board):
    """(row-counts, ids) per band — the fold's inputs, derived from the plan
    alone so the renderer and the `?` legend agree on which bands are drawn
    (CL-7)."""
    shown = range(plan.start, plan.start + len(plan.widths))
    rows, ids = [], []
    for band in plan.bands:
        cells = max([_cell_rows(len(band.cols[i])) for i in shown] or [0])
        rail = len(_rail_cells(band, plan, selected_id, today, board))
        rows.append(1 + max(cells, rail))
        ids.append({t.id for col in band.cols for t in col} | {t.id for t in band.rail})
    return rows, ids


def _kanban_high_rows(plan: KanbanPlan) -> int:
    """The high band's row-count (its rule + its cards), 0 when it draws none."""
    if not any(plan.high):
        return 0
    shown = range(plan.start, plan.start + len(plan.widths))
    return 1 + max([_cell_rows(len(plan.high[i])) + (1 if plan.overflow[i] else 0)
                    for i in shown] or [0])


def _matrix_junctions(label_w: int, widths: list[int], mid: str) -> dict[int, str]:
    j, pos = {}, label_w
    j[pos] = mid
    pos += 1
    for wc in widths:
        pos += wc
        j[pos] = mid
        pos += 1
    return j


def _kanban_matrix(board, show_archived, selected_id, today, w, height, line_map,
                   hit_map=None) -> list[str]:
    inner = w
    tasks = kanban_work(board.visible_tasks(show_archived))
    label_w = max(6, min(14, inner // 5))
    prog_w = 5
    selected = board.task_by_id(selected_id)
    start, widths = _phase_window(board, inner - label_w - prog_w - 2, selected)
    sep = c("│", "frame")

    right = c(f"{len(tasks)} tasks", "mut")
    lines = [_head(board, c("KANBAN", "bright", bold=True) + c(" · matrix", "mut"), right, w,
                     tone="bright")]
    lines.append(line(fit("", label_w) + sep
                      + sep.join(_windowed_header(board, start, widths, tasks)) + sep
                      + c(fit("prog", prog_w, "right"), "hd", bold=True)))
    lines.append(rule_row(_matrix_junctions(label_w, widths, "┼"), w))

    rows: list[tuple[str, str, str | None, list[Task]]] = [
        (p.name, p.color, p.id, [t for t in tasks if t.project_id == p.id])
        for p in board.visible_projects(show_archived)]
    inbox = [t for t in tasks if board.project_by_id(t.project_id) is None]
    if inbox:
        rows.append(("Inbox", "dim", None, inbox))
    if not rows:
        lines.append(line(c(fit("  (no projects — press 'Q' to add one)", inner), "dim")))

    for name, color, pid, items in rows:
        buckets = phase_buckets(board, items)
        cells = []
        for i, wc in enumerate(widths):
            bucket = buckets[start + i]
            cells.append(c(fit(" " + ("▊" * len(bucket) if bucket else "·"), wc),
                           color if bucket else "dim"))
        pct = (f"{int(round(100 * board.project_progress(pid, show_archived)))}%"
               if pid else "—")
        p_obj = board.project_by_id(pid) if pid is not None else None
        o = origin(board, p_obj) if p_obj is not None else None
        mark = _origin_mark(o) if o is not None else ""
        name_w = label_w - 3 if o is not None else label_w - 2
        lines.append(line(mark + c("▐ ", color)
                          + c(escape(fit(name, name_w)), color, bold=True)
                          + sep + sep.join(cells) + sep
                          + c(fit(pct, prog_w, "right"), "hd" if pid else "dim")))
        y_row = len(lines) - 1
        if line_map is not None:
            for t in items:
                line_map[t.id] = y_row
        if hit_map is not None and items:
            _add_hit(hit_map, y_row, 0, label_w, "task", items[0].id)
            cx = label_w + 1
            for i, wc in enumerate(widths):
                bucket = buckets[start + i]
                if bucket:
                    _add_hit(hit_map, y_row, cx, cx + wc, "task", bucket[0].id)
                cx += wc + 1

    lines.append(rule_row(_matrix_junctions(label_w, widths, "┴"), w))
    if selected is None:
        lines.append(line(c(fit("  (no selection)", inner), "dim")))
    else:
        p_obj = board.project_by_id(selected.project_id)
        tail = (f"{p_obj.name if p_obj else 'Inbox'} · {selected.phase} · "
                f"{board.phase_index(selected) + 1}/{len(board.phases)}")
        avail = max(0, inner - 4)
        tail_w = min(len(tail), avail // 2)
        lines.append(line(" " + c("▲" if selected.blocked else "▊",
                                  "over" if selected.blocked else project_color(board, selected))
                          + " " + title_markup(selected, avail - tail_w, False)
                          + " " + c(escape(fit(tail, tail_w)), "mut")))
    lines.append(bottom(None, w))
    return lines


def _kanban_cell_order(board, tasks, sort, today):
    """Flat ordering for the cards inside ONE lane×phase cell."""
    if sort == "project":
        return list(tasks)
    if sort == "recent":
        return _recent_first(tasks)
    if sort == "priority":
        return sorted(tasks, key=lambda t: (
            not t.blocked, _PRIO_RANK.get(t.priority, 1),
            parse_iso(t.due_date) is None,
            parse_iso(t.due_date) or date.max))
    if sort == "unblock":
        counts = {t.id: unblocks_count(board, t)
                  for t in board.tasks
                  if not board.is_done(t) and not t.archived}
        return sorted(tasks, key=lambda t: (
            t.blocked, -counts.get(t.id, 0)))
    # "due" — sort_by_due semantics, blocked first
    return sorted(tasks, key=lambda t: (
        not t.blocked, parse_iso(t.due_date) is None,
        parse_iso(t.due_date) or date.max))


def _kanban_lanes(board, show_archived, selected_id, today, w, height, line_map,
                  *, sort="project", group="project", collapsed=False,
                  focus=None, hit_map=None) -> list[str]:
    """Third kanban presentation: lanes (one per active group) × phase columns.

    The lane is the current `kanban_group` (`project`, `priority` or `horizon`).
    Empty lanes are omitted, overflowing cells close with `+N more`, and every
    card keeps the real `card_cell` indicators."""
    inner = w
    tasks = kanban_work(board.visible_tasks(show_archived))
    focused = board.project_by_id(focus) if focus is not None else None
    if focused is not None:
        tasks = [t for t in tasks if t.project_id == focus]
    selected = board.task_by_id(selected_id)
    label_w = 18
    grid_w = max(0, inner - label_w - 1)
    start, widths = _phase_window(board, grid_w, selected)
    n_ph = len(widths)
    sep = c("│", "frame")
    juncs = _matrix_junctions(label_w, widths, "┼")
    feet = {k: "┴" for k in juncs}

    lanes = kanban_order(board, tasks, show_archived, group=group, sort=sort,
                         collapsed=collapsed, focus=focus, today=today)
    # the link marks are a board-wide fact: compute once, use everywhere.
    marks = link_marks(board)

    right = c(f"{len(tasks)} tasks", "mut")
    mode = c(" · lanes", "mut")
    if group != "project":
        mode += c(f" · group: {group}", "mut")
    if sort != "project":
        mode += c(f" · sort: {sort}", "mut")
    focus_span: tuple[int, int] | None = None
    if focused is not None:
        chip_w_hdr = vis(_strip(board_chip(getattr(board, "label", None))))
        fx0 = chip_w_hdr + vis(_strip(c("KANBAN", "bright", bold=True) + mode))
        mode += (c(" · focus: ", "mut")
                 + c(escape(focused.name), "mut"))
        focus_span = (fx0, chip_w_hdr + vis(_strip(c("KANBAN", "bright", bold=True) + mode)))
    lines = [_head(board, c("KANBAN", "bright", bold=True) + mode, right, w, tone="bright")]
    lines.append(line(" " * label_w + sep
                      + sep.join(_windowed_header(board, start, widths, tasks))))
    lines.append(rule_row(juncs, w))
    lane_col_bounds: list[tuple[int, int, str, bool]] = []
    cx = label_w + 1
    for i, wc in enumerate(widths):
        lane_col_bounds.append((cx, cx + wc, board.phases[start + i], False))
        cx += wc + 1
    if hit_map is not None:
        hit_map["kanban"] = {"cols": lane_col_bounds, "body_y0": len(lines)}
        if focus_span is not None:
            limit = (w - 1) if focus_span[1] > w else w
            if focus_span[0] < limit and min(focus_span[1], limit) > focus_span[0]:
                _add_hit(hit_map, 0, focus_span[0], min(focus_span[1], limit), "chip", "focus_exit")

    ph_idx = {ph: i for i, ph in enumerate(board.phases)}
    max_needed = 0
    lane_buckets: list[list[list[Task]]] = []
    for _name, _color, lane_tasks in lanes:
        buckets: list[list[Task]] = [[] for _ in range(n_ph)]
        for t in lane_tasks:
            pidx = ph_idx.get(t.phase, 0) - start
            if 0 <= pidx < n_ph:
                buckets[pidx].append(t)
        for b in buckets:
            b[:] = _kanban_cell_order(board, b, sort, today)
            max_needed = max(max_needed, len(b))
        lane_buckets.append(buckets)

    chrome = 4  # header + phase header + rule + bottom rule
    if height <= chrome or not lanes:
        lane_h = max(1, max_needed)
    else:
        avail = max(0, height - chrome - (len(lanes) - 1))
        lane_h = max(1, avail // max(1, len(lanes)))

    for li, ((name, color, _lane_tasks), buckets) in enumerate(zip(lanes, lane_buckets)):
        lane_origin = None
        if group == "project" and _lane_tasks:
            lp = board.project_by_id(_lane_tasks[0].project_id)
            lane_origin = origin(board, lp) if lp is not None else None

        def card_board_mark(t: Task) -> str | None:
            if group not in ("priority", "horizon") or board is None:
                return None
            cp = board.project_by_id(t.project_id)
            co = origin(board, cp) if cp is not None else None
            return _origin_mark(co) if co is not None else None

        def cell_rows(bucket: list[Task], wc: int) -> list[tuple[str, str | None]]:
            cap = lane_h
            shown = bucket if len(bucket) <= cap else bucket[:cap - 1]
            rows: list[tuple[str, str | None]] = [
                (card_cell(t, board, wc, t.id == selected_id,
                           prefix="▊ ",
                           prefix_color=project_color(board, t),
                           today=today,
                           marks=marks, badge=True,
                           title_floor=CARD_TITLE_FLOOR,
                           mark=card_board_mark(t)), t.id)
                for t in shown]
            if len(bucket) > cap:
                rows.append((c(fit(f"+{len(bucket) - cap + 1} more", wc), "dim"), None))
            rows += [(" " * wc, None)] * (lane_h - len(rows))
            return rows[:lane_h]

        cells = [cell_rows(buckets[i], widths[i]) for i in range(n_ph)]
        for r in range(lane_h):
            if r == 0:
                if lane_origin is not None:
                    label = (_origin_mark(lane_origin) + c("▐ ", color)
                             + c(escape(fit(name.upper(), label_w - 3)),
                                 color, bold=True))
                else:
                    label = (c("▐ ", color)
                             + c(escape(fit(name.upper(), label_w - 2)),
                                 color, bold=True))
            elif r == 1:
                label = c(fit(f"  {len(_lane_tasks)}", label_w), "dim")
            else:
                label = " " * label_w
            row = label + sep + sep.join(cells[i][r][0] for i in range(n_ph))
            lines.append(line(row))
            y_row = len(lines) - 1
            for i in range(n_ph):
                tid = cells[i][r][1]
                if tid:
                    if line_map is not None:
                        line_map[tid] = y_row
                    if hit_map is not None:
                        cx0, cx1 = lane_col_bounds[i][0], lane_col_bounds[i][1]
                        _add_hit(hit_map, y_row, cx0, cx1, "task", tid)
        if li < len(lanes) - 1:
            lines.append(rule_row(juncs, w))

    lines.append(rule_row(feet, w))
    if hit_map is not None:
        hit_map["kanban"]["body_y1"] = len(lines) - 1
    return lines


def render_kanban(board, show_archived, selected_id, today=None,
                  width=68, height=0, line_map=None, presentation="grouped",
                  sort="project", group="project", collapsed=False,
                  focus=None, hit_map=None) -> Text:
    today = today or date.today()
    w = _clamp_width(width)
    if presentation == "matrix":
        lines = _kanban_matrix(board, show_archived, selected_id, today, w,
                               height, line_map, hit_map=hit_map)
    elif presentation == "lanes":
        lines = _kanban_lanes(board, show_archived, selected_id, today, w,
                              height, line_map, sort=sort, group=group,
                              collapsed=collapsed, focus=focus, hit_map=hit_map)
    else:
        lines, pinned = _kanban_grouped(board, show_archived, selected_id, today, w,
                                        height, line_map, sort=sort, group=group,
                                        collapsed=collapsed, focus=focus,
                                        hit_map=hit_map)
        return to_text(lines, height, w, pinned)
    return to_text(lines, height, w)


# ---------------------------------------------------------------------------
# view: CHAIN MAP (the C-2b oracle, batch 2026-10-07-batch-02)
#
# The dependency web as a grid: one band per project that has links, tiles laid
# left to right by dependency depth, edges routed in the gaps (a depth +2 skip
# rides its own lane under the band). The critical chain is STRUCTURE — heavy
# `━`/`┃` and bold — never hue. The per-project dates switch reads `date_links`
# through the shipped lenient read (absent or junk resolves to the default) and
# paints the LABELS, never the stored strings.
# ---------------------------------------------------------------------------
# the labels↔stored map (the contract's): stay↔flag / push↔push_delta /
# together↔together. The STORED strings never paint.
CHAINMAP_SHORT = {"flag": "stay", "push_delta": "push", "together": "together"}
CHAINMAP_LABELS = {"flag": "Keep others, flag conflicts",
                   "push_delta": "Push what it collides with",
                   "together": "Move the whole chain"}
CHAINMAP_WHY = {"flag": "only the moved task moves; overlaps are flagged",
                "push_delta": "a move pushes waiting tasks by the overlap it adds",
                "together": "a move shifts every later task by the same days"}
CHAINMAP_WHY_SHORT = {"flag": "nothing else moves; overlaps flagged",
                      "push_delta": "waiters move by the overlap this adds",
                      "together": "all downstream shifts the same days"}

# the chain map's selection follows the app-wide budget: bright, never accent.

# box-drawing connectors with per-direction weight (light ─ / heavy ━), derived
# from Unicode names — the same table the C-2b prototype built.
_CH_U, _CH_D, _CH_L, _CH_R = 1, 2, 4, 8
_CH_DIR = {"UP": (_CH_U,), "DOWN": (_CH_D,), "LEFT": (_CH_L,), "RIGHT": (_CH_R,),
           "HORIZONTAL": (_CH_L, _CH_R), "VERTICAL": (_CH_U, _CH_D)}


def _chainmap_box_table():
    out = {}
    for cp in range(0x2500, 0x2580):
        words = unicodedata.name(chr(cp), "").replace("BOX DRAWINGS ", "").split()
        if not words or set(words) & {"DOUBLE", "DASH", "TRIPLE", "QUADRUPLE",
                                      "ARC", "DIAGONAL", "SINGLE"}:
            continue
        w: dict[int, bool] = {}
        if words[0] in ("LIGHT", "HEAVY"):
            for x in words[1:]:
                for d in _CH_DIR.get(x, ()):
                    w[d] = words[0] == "HEAVY"
        else:
            pend: list[int] = []
            for x in words:
                if x in _CH_DIR:
                    pend += _CH_DIR[x]
                elif x in ("LIGHT", "HEAVY"):
                    for d in pend:
                        w[d] = x == "HEAVY"
                    pend = []
        if w:
            out.setdefault(frozenset(w.items()), chr(cp))
    for bits, ch in {_CH_D | _CH_L: "╮", _CH_D | _CH_R: "╭",
                     _CH_U | _CH_L: "╯", _CH_U | _CH_R: "╰"}.items():
        out[frozenset((d, False) for d in (_CH_U, _CH_D, _CH_L, _CH_R) if bits & d)] = ch
    return out


_CHAINMAP_BOX = _chainmap_box_table()


def _chainmap_box(bits: int, heavy: int) -> str:
    if bits in (_CH_L, _CH_R):
        bits, heavy = _CH_L | _CH_R, (_CH_L | _CH_R) if heavy else 0
    if bits in (_CH_U, _CH_D):
        bits, heavy = _CH_U | _CH_D, (_CH_U | _CH_D) if heavy else 0
    key = frozenset((d, bool(heavy & d)) for d in (_CH_U, _CH_D, _CH_L, _CH_R) if bits & d)
    return _CHAINMAP_BOX.get(key) or _CHAINMAP_BOX[frozenset(
        (d, bool(heavy)) for d in (_CH_U, _CH_D, _CH_L, _CH_R) if bits & d)]


def _chainmap_st(text: str, fg: str, bg: str | None = None, bold: bool = False) -> str:
    """Markup with an explicit hex fg (and bg); `text` must be plain, unescaped."""
    return f"[{'bold ' if bold else ''}{fg}{' on ' + bg if bg else ''}]{escape(text)}[/]"


def _chainmap_pad(markup: str, width: int) -> str:
    """Pad `markup` out to `width` cells, measured by its RENDERED width — an
    escaped `[` is one cell here, where `_strip` would read it as a tag (S1)."""
    return markup + " " * max(0, width - Text.from_markup(markup, emoji=False).cell_len)


def _chainmap_mode(pr) -> str:
    """The band's rule, read leniently: absent or junk resolves to the default."""
    v = pr.extra.get("date_links") if pr is not None else None
    return v if v in CASCADE_MODES else CASCADE_DEFAULT_MODE


def _chainmap_conflict_days(board: Board, waiter: Task, pred: Task, today: date) -> int:
    """Days the waiter starts (or today, if undated) before `pred` is due — the
    prototype's plain `(pred.due − start).days`, not `link_overlap`'s +1."""
    s = parse_iso(waiter.start_date) or today
    d = parse_iso(pred.due_date)
    return (d - s).days if d and d > s else 0


def _chainmap_depths(board: Board, tasks: list[Task]) -> dict[str, int]:
    """Longest path from a task with no (in-band) predecessor; a stored cycle is
    cut by the `seen` set so the render always terminates."""
    ids = {t.id for t in tasks}
    memo: dict[str, int] = {}

    def depth(t: Task, seen=()) -> int:
        if t.id in memo:
            return memo[t.id]
        ps = [p for x in t.depends_on if x in ids and x not in seen
              and (p := board.task_by_id(x))]
        memo[t.id] = 0 if not ps else 1 + max(depth(p, seen + (t.id,)) for p in ps)
        return memo[t.id]
    for t in tasks:
        depth(t)
    return memo


def _chainmap_plan(board: Board, show_archived: bool):
    """(tasks, linked, depth, chain, ncol, bands, bare) — the one answer the
    renderer and the navigator share, so a cursor can never rest on a tile the
    view does not draw (the F-3 law). `bands` is (project, linked, unlinked):
    the open unlinked tasks a band draws as one-row `○` tiles (LLR-1201.1),
    FIFO by due — they are the head's `open not linked` count. `bare` is only
    a project with no open work at all (no linked task, no open unlinked task)."""
    tasks = list(board.visible_tasks(show_archived))
    tid = {t.id for t in tasks}
    linked = [t for t in tasks if any(x in tid for x in t.depends_on)
              or any(t.id in o.depends_on for o in tasks)]
    depth = _chainmap_depths(board, linked)
    chain = set(critical_chain(board)) if board.chain_shown() else set()
    ncol = max(depth.values()) + 1 if depth else 1
    # CM-1: cap the columns so the tile width can never crash the wrapper (the
    # 24-column floor gives tile_w >= 3 -> inner >= 1); the oracle frames use
    # ncol 4, so the cap never moves them. Deeper chains pile into the last
    # column instead of raising.
    ncol = min(ncol, 4)
    depth = {tid: min(d, ncol - 1) for tid, d in depth.items()}
    linked_ids = {t.id for t in linked}
    projects = board.visible_projects(show_archived)
    bands = []
    bare = []
    for pr in projects:
        ts = [t for t in linked if t.project_id == pr.id]
        unlinked = sort_by_due([t for t in tasks
                                if t.project_id == pr.id
                                and t.id not in linked_ids
                                and not board.is_done(t)])
        if ts or unlinked:
            bands.append((pr, ts, unlinked))
        else:
            bare.append(pr)
    return tasks, linked, depth, chain, ncol, bands, bare


def _chainmap_switch(mode: str, wide: bool, custom: bool) -> str:
    """The per-band `dates` switch: `○`/`●` per mode, `set here` when custom."""
    parts = []
    for m in CASCADE_MODES:
        on = m == mode
        parts.append(c("●" if on else "○", "bright" if on else "dim")
                     + (" " if wide else "")
                     + c(CHAINMAP_SHORT[m], "bright" if on else "dim", bold=on))
    lead = (c("set here  ", "hd") if custom else "") + (c("dates  ", "mut") if wide else "")
    return lead + ("  " if wide else " ").join(parts)


def _chainmap_band_rule(pr, facts: list[str], switch: str, width: int,
                        finish: str = "") -> str:
    """`─▌Name  facts ─────── switch ─` (exactly `width` cells); the rule wears
    the project's hue shaded 50%, the name the project hue; facts shed from the
    right while the row is too wide. The `ends` fact (`finish`) is drawn right
    after the name, whole, only when it and every other fact fit (LLR-5101.2,
    LLR-5101.3); otherwise it is omitted whole and the other facts shed from the
    right as on base (R-E1-1)."""
    rc = _shade_hex(HEX[pr.color], 0.5)
    head = _chainmap_st("─", rc) + c("▌", pr.color) + c(escape(pr.name), pr.color, bold=True)
    sw_w = vis(_strip(switch))
    facts = list(facts)
    if finish:
        whole = [c(finish, "mut")] + facts
        f = c("  ", "dim") + c(" · ", "dim").join(whole)
        used = vis(_strip(head + f)) + 1 + (1 + sw_w + 1 if switch else 0) + 1
        if used + 2 <= width:
            fill = width - used
            return head + f + " " + _chainmap_st("─" * max(1, fill), rc) \
                + ((" " + switch + " ") if switch else "") + _chainmap_st("─", rc)
    while True:
        f = (c("  ", "dim") + c(" · ", "dim").join(facts)) if facts else ""
        used = vis(_strip(head + f)) + 1 + (1 + sw_w + 1 if switch else 0) + 1
        if used + 2 <= width or not facts:
            break
        facts.pop()
    fill = width - used
    return head + f + " " + _chainmap_st("─" * max(1, fill), rc) \
        + ((" " + switch + " ") if switch else "") + _chainmap_st("─", rc)


def _chainmap_keys(items) -> str:
    """Key hints out of the accent: bold bright keys, muted verbs."""
    return c(" · ", "dim").join(c(k, "bright", bold=True) + (" " + c(v, "mut") if v else "")
                                for k, v in items)


def _chainmap_edge_style(k: str) -> str:
    return {"crit": f"bold {HEX['bright']}", "over": HEX["over"],
            "ash": HEX["ash"]}.get(k, HEX["mut"])


def _chainmap_legend(width: int, items) -> str:
    """The legend row, shedding entries from the right until it fits."""
    while items:
        out = " " + c(" · ", "dim").join(c(g, k) + " " + c(escape(t), "dim") for g, k, t in items)
        if vis(_strip(out)) <= width:
            return _pad(out, width)
        items = items[:-1]
    return " " * width


class _ChainmapCanvas:
    """Cells of (glyph, style); rows are joined into runs at the end."""

    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.g = [[(" ", "")] * w for _ in range(h)]

    def put(self, r: int, x: int, s: str, style: str) -> None:
        for i, ch in enumerate(s):
            if 0 <= r < self.h and 0 <= x + i < self.w:
                self.g[r][x + i] = (ch, style)

    def line(self, r: int) -> str:
        out, run, st = [], "", None
        for ch, s in self.g[r] + [("", "END")]:
            if s != st:
                if run:
                    out.append(f"[{st}]{escape(run)}[/]" if st else escape(run))
                run, st = "", s
            run += ch
        return "".join(out)


class _ChainmapWires:
    """Connector bits + heavy bits per cell; the highest-ranked tone colours it."""
    RANK = {"crit": 3, "over": 2, "mut": 1, "ash": 0}

    def __init__(self):
        self.bits: dict[tuple[int, int], int] = {}
        self.heavy: dict[tuple[int, int], int] = {}
        self.tone: dict[tuple[int, int], str] = {}

    def set(self, r, x, bit, k, heavy=None):
        self.bits[(r, x)] = self.bits.get((r, x), 0) | bit
        if heavy if heavy is not None else k == "crit":
            self.heavy[(r, x)] = self.heavy.get((r, x), 0) | bit
        if (r, x) not in self.tone or self.RANK[k] >= self.RANK[self.tone[(r, x)]]:
            self.tone[(r, x)] = k

    def hseg(self, r, x0, x1, k, heavy=None):
        a, z = sorted((x0, x1))
        for x in range(a, z + 1):
            self.set(r, x, (_CH_L if x > a else 0) | (_CH_R if x < z else 0), k, heavy)

    def vseg(self, x, r0, r1, k, heavy=None):
        a, z = sorted((r0, r1))
        for r in range(a, z + 1):
            self.set(r, x, (_CH_U if r > a else 0) | (_CH_D if r < z else 0), k, heavy)

    def path(self, pts, k, heavy=None):
        for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
            if r0 == r1:
                self.hseg(r0, x0, x1, k, heavy)
            else:
                self.vseg(x0, r0, r1, k, heavy)

    def draw(self, cv: _ChainmapCanvas) -> None:
        for (r, x), bt in self.bits.items():
            k = self.tone[(r, x)]
            cv.put(r, x, _chainmap_box(bt, self.heavy.get((r, x), 0)), _chainmap_edge_style(k))


def _chainmap_tile(cv: _ChainmapCanvas, board: Board, t: Task, rr: int, x: int,
                   tile_w: int, is_sel: bool, is_crit: bool, today: date,
                   wide: bool) -> bool:
    """D-C's two-row tile, inked by the C-2b budget. Returns is_sel."""
    is_done = board.is_done(t)
    d = parse_iso(t.due_date)
    late = d and d < today and not is_done
    pre = open_predecessors(board, t)
    ready = not is_done and t.depends_on and not pre
    bad = any(_chainmap_conflict_days(board, t, q, today) for q in pre)
    inner = tile_w - 2
    words = textwrap.wrap(t.title, inner) or [""]
    l1, rest = fit(words[0], inner), " ".join(words[1:])
    if is_done:
        mk, mk_k = "✓", "ash"
    elif pre:
        mk, mk_k = f"◂{len(pre)}", "over" if bad else "hd"
    elif ready:
        mk, mk_k = ("▷ ready" if wide else "▷"), "done"
    else:
        mk, mk_k = "○", "mut"
    meta, meta_k = ("", "ash") if is_done else (f"▲{-counter_days(today, d, board, t)}{_counter_unit(board)}", "over") if late \
        else ((_md(d), "mut") if d else ("", "mut"))
    if rest and vis(rest) > inner - vis(mk) - vis(meta) - 2 and not late:
        meta = ""
    mid_w = inner - vis(mk) - vis(meta) - 2
    l2_mid = fit(rest, max(0, mid_w)) if rest and mid_w > 3 else " " * max(0, mid_w)
    crit = is_crit and not is_done
    if is_done:
        bg, fg = "", HEX["ash"]
    elif is_sel:
        # the app-wide budget: accent is the today's-rule/studs/cursor seat --
        # the selection is bright+bold like every other view (AT-201)
        bg, fg = f" on {HEX['frame']}", HEX["bright"]
    else:
        bg, fg = f" on {HEX['frame']}", HEX["over"] if late else HEX["bright"] if crit else HEX["hd"]
    bold = "bold " if (is_sel or crit) and not is_done else ""
    cv.put(rr, x, " " + l1 + " ", f"{bold}{fg}{bg}")
    cv.put(rr + 1, x, " ", f"{fg}{bg}".strip() if bg else "")
    cv.put(rr + 1, x + 1, mk, f"{HEX['bright'] if is_sel else HEX[mk_k]}{bg}")
    cv.put(rr + 1, x + 1 + vis(mk), " " + l2_mid + " ", f"{fg}{bg}")
    cv.put(rr + 1, x + 1 + vis(mk) + 1 + vis(l2_mid) + 1, meta + " ",
           f"{HEX['bright'] if is_sel else HEX[meta_k]}{bg}")
    if crit:                                     # the structural critical mark: a heavy left edge
        for r in (rr, rr + 1):
            cv.put(r, x, "┃", f"bold {HEX['bright']}{bg}")
    return is_sel


def _chainmap_open_tile(cv: _ChainmapCanvas, board: Board, t: Task, rr: int, x: int,
                        w: int, is_sel: bool, today: date, wide: bool) -> bool:
    """One-row `○` tile for an open unlinked task (LLR-1201.1): the chain-head
    chrome — `○`, title, due chip, late mark — no connectors, no meta row. The
    row spans the panel width (nothing to align: no connectors)."""
    inner = w - 2
    d = parse_iso(t.due_date)
    late = d and d < today
    meta, meta_k = (f"▲{-counter_days(today, d, board, t)}{_counter_unit(board)}", "over") if late \
        else ((_md(d), "mut") if d else ("", "mut"))
    fg = HEX["bright"] if is_sel else (HEX["over"] if late else HEX["hd"])
    bg = f" on {HEX['frame']}"
    bold = "bold " if is_sel else ""
    title = clip(t.title, max(0, inner - vis(meta) - 2))
    cv.put(rr, x, " ", f"{bold}{fg}{bg}")
    cv.put(rr, x + 1, "○", f"{HEX['bright'] if is_sel else HEX['mut']}{bg}")
    cv.put(rr, x + 2, " " + title, f"{bold}{fg}{bg}")
    if meta:
        cv.put(rr, x + 3 + vis(title), " " + meta,
               f"{HEX['bright'] if is_sel else HEX[meta_k]}{bg}")
    return is_sel


def render_chainmap(board, show_archived, selected_id, today=None,
                    width=68, height=0, line_map=None, hit_map=None) -> Text:
    """The chain map (the C-2b oracle): who waits on whom, per project, with the
    per-band dates switch and the heavy critical chain, fitting the screen at
    118x30 and 80x24."""
    today = today or date.today()
    w = _clamp_width(width)
    if line_map is not None:
        line_map.clear()          # CM-2: the drawn set is rebuilt every render
    tasks, linked, depth, chain, ncol, bands, bare = _chainmap_plan(board, show_archived)
    sel = board.task_by_id(selected_id)
    if sel is None or sel not in tasks:
        sel = linked[0] if linked else next(
            (t for _pr, _ts, u in bands for t in u), None)
    wide = w >= 100
    gap = 5 if wide else 3
    tile_w = (w - 2 - gap * (ncol - 1)) // ncol
    col_x = [1 + d * (tile_w + gap) for d in range(ncol)]

    plans = []
    for pr, ts, unlinked in bands:
        slot: dict[str, int] = {}
        used: dict[int, set] = {}
        for d in range(ncol):
            for t in (t for t in ts if depth[t.id] == d):
                pre = [slot[x] for x in t.depends_on if x in slot]
                s = sorted(pre)[len(pre) // 2] if pre else 0
                while s in used.setdefault(d, set()):
                    s += 1
                used[d].add(s)
                slot[t.id] = s
        edges = [(board.task_by_id(x), t) for t in ts for x in t.depends_on if x in slot]
        skips = [e for e in edges if depth[e[1].id] - depth[e[0].id] > 1]
        nslot = max(slot.values()) + 1 if slot else 0
        chain_h = (3 * nslot - 1 + len(skips)) if slot else 0
        plans.append(dict(pr=pr, ts=ts, unlinked=unlinked, slot=slot, edges=edges,
                          skips=skips, nslot=nslot,
                          tiles_h=chain_h + len(unlinked)))

    # vertical rhythm: ONE padding pair for every band, the most that fits
    foot = 3
    body_h = height - 1 - foot - 1      # header + footer(3) + mode footer(1)
    core = sum(1 + p["tiles_h"] for p in plans) + (1 if bare else 0)
    pad = leg = None
    for want_leg in (True, False):
        for pa, pb in ((1, 1), (0, 1), (0, 0)):
            if core + len(plans) * (pa + pb) + want_leg <= body_h:
                pad, leg = (pa, pb), want_leg
                break
        if pad:
            break
    pad = pad or (0, 0)

    def edge_tone(p, t):
        if board.is_done(p):
            return "ash"
        if _chainmap_conflict_days(board, t, p, today):
            return "over"
        return "crit" if (p.id in chain and t.id in chain and not board.is_done(p)) else "mut"

    def is_crit(p, t):
        return p.id in chain and t.id in chain and not board.is_done(p)

    body: list[str] = []
    for p in plans:
        pr, ts, unlinked = p["pr"], p["ts"], p["unlinked"]
        slot = p["slot"]
        nslot = p["nslot"]
        n_open = len(unlinked)
        seg_h = 1 + pad[0] + p["tiles_h"] + pad[1]
        if len(body) + seg_h > body_h:
            # CM-2 amended (LED .1): a band that fits PARTLY draws its fitting
            # chains + `○` tiles + one `+N more ↓` tail (the kanban law); a band
            # whose FIRST row does not fit still drops whole — no head without
            # its canvas.
            remaining = body_h - len(body)
            limit = 0
            for k in range(nslot, 0, -1):
                drawn_ids = {t.id for t in ts if slot[t.id] < k}
                nskip = sum(1 for pt, t in p["edges"]
                            if pt.id in drawn_ids and t.id in drawn_ids
                            and depth[t.id] - depth[pt.id] > 1)
                if 1 + pad[0] + (3 * k - 1 + nskip) + 1 <= remaining:
                    limit = k
                    break
            drawn = [t for t in ts if slot[t.id] < limit]
            drawn_ids = {t.id for t in drawn}
            edges = [(pt, t) for pt, t in p["edges"]
                     if pt.id in drawn_ids and t.id in drawn_ids]
            skips = [e for e in edges if depth[e[1].id] - depth[e[0].id] > 1]
            chain_h = (3 * limit - 1 + len(skips)) if limit else 0
            n_tiles = max(0, min(n_open, remaining - 1 - pad[0] - chain_h - 1))
            if (nslot and limit == 0) or (not nslot and n_tiles == 0):
                break            # the first row does not fit: drop whole
            tiles_h = chain_h + n_tiles
            tail_n = (nslot - limit) + (n_open - n_tiles)
        else:
            drawn = ts
            edges = p["edges"]
            skips = p["skips"]
            chain_h = (3 * nslot - 1 + len(skips)) if slot else 0
            tiles_h = p["tiles_h"]
            limit = nslot
            n_tiles = n_open
            tail_n = 0
        own = [t for t in tasks if t.project_id == pr.id]
        n_un = sum(1 for t in own if t not in ts and not board.is_done(t))
        facts = [c(f"{len(ts)} linked", "dim")] \
            + ([c(f"{n_un} open not linked", "dim")] if n_un else [])
        if any(t.id in chain for t in ts):
            facts.insert(1, _chainmap_st("━", HEX["bright"], None, True) + c(" critical chain", "hd"))
        finish_text = plan_finish_text(project_end(board, pr.id), parse_iso(pr.due_date),
                                       project_calendar(board, pr.id))
        mode = _chainmap_mode(pr)
        body.append(_chainmap_band_rule(pr, facts, _chainmap_switch(mode, wide,
                                                                    mode != CASCADE_DEFAULT_MODE), w,
                                        finish=finish_text))
        body += [" " * w] * pad[0]
        cv = _ChainmapCanvas(w, tiles_h)
        wires = _ChainmapWires()
        arrows: dict[tuple[int, int], str] = {}
        lane0 = 3 * limit - 1
        for pt, t in edges:
            k = edge_tone(pt, t)
            x_s, x_t = col_x[depth[pt.id]] + tile_w, col_x[depth[t.id]] - 1
            r1, r2 = 3 * slot[pt.id], 3 * slot[t.id]
            if (pt, t) in skips:
                lane = lane0 + skips.index((pt, t))
                m1, m2 = x_s + gap // 2, col_x[depth[t.id]] - 1 - gap // 2
                wires.path([(x_s, r1), (m1, r1), (m1, lane), (m2, lane), (m2, r2), (x_t, r2)],
                           k, is_crit(pt, t))
            else:
                m = x_s + gap // 2
                wires.path([(x_s, r1), (m, r1), (m, r2), (x_t, r2)], k, is_crit(pt, t))
            arrows[(r2, x_t)] = k
        wires.draw(cv)
        for (rr, x), k in arrows.items():
            cv.put(rr, x, "▸", _chainmap_edge_style(k))
        top = 1 + len(body)
        max_y = 1 + max(0, body_h)
        for t in drawn:
            rr, x = 3 * slot[t.id], col_x[depth[t.id]]
            _chainmap_tile(cv, board, t, rr, x, tile_w, t.id == (sel.id if sel else None),
                           t.id in chain, today, wide)
            if line_map is not None:
                line_map[t.id] = top + rr
            if hit_map is not None:
                for dr in (0, 1):
                    if top + rr + dr < max_y:
                        _add_hit(hit_map, top + rr + dr, x, x + tile_w, "task", t.id)
        for i, t in enumerate(unlinked[:n_tiles]):
            rr = chain_h + i
            _chainmap_open_tile(cv, board, t, rr, 0, w,
                                t.id == (sel.id if sel else None), today, wide)
            if line_map is not None:
                line_map[t.id] = top + rr
            if hit_map is not None and top + rr < max_y:
                _add_hit(hit_map, top + rr, 0, w, "task", t.id)
        body += [cv.line(r) for r in range(cv.h)]
        if tail_n:
            body.append(_chainmap_pad(c(f"+{tail_n} more ↓", "mut"), w))
            break
        body += [" " * w] * pad[1]
    if bare:
        for pr in bare:
            n = sum(1 for t in tasks if t.project_id == pr.id and not board.is_done(t))
            body.append(_chainmap_band_rule(pr, [c(f"{n} open", "dim"), c("no links", "dim")], "", w))
    body = body[:body_h]
    body += [" " * w] * (body_h - len(body))
    if leg:
        # chain off (`C`, hotfix 2026-11-05): the seat says so and names the key
        chain_item = (("━", "bright", "critical chain") if board.chain_shown()
                      else ("·", "dim", "chain off · C"))
        body[-1] = _chainmap_legend(w, [("✓", "ash", "done"), ("▷", "done", "ready"),
                                        ("◂N", "hd", "waits on N"), chain_item,
                                        ("─", "over", "starts before due"),
                                        ("─", "ash", "satisfied"), ("▲", "over", "late")])

    # footer: the selected task's links (both directions), keys out of accent
    if sel is not None:
        pre_all = [board.task_by_id(x) for x in sel.depends_on if board.task_by_id(x)]
        succ = [t for t in tasks if sel.id in t.depends_on]
    else:
        pre_all, succ = [], []

    def ref(t, focus=False, waiter=None):
        w_, p_ = (sel, t) if waiter is None else (waiter, sel)
        g = _chainmap_conflict_days(board, w_, p_, today)
        k = "ash" if board.is_done(t) else "over" if g else "ink"
        s = clip(t.title, 24 if wide else 16)
        extra = c(f" (starts {g}d early)", "over") if g else (c(" ✓", "ash") if board.is_done(t) else "")
        return (c("›", "bright", bold=True) if focus else " ") + c(escape(s), k, bold=focus) + extra

    ft1 = c(" ◂ waits on  ", "mut") + (c(" · ", "dim").join(ref(t, i == 0) for i, t in enumerate(pre_all))
                                       if pre_all else c("nothing yet", "dim"))
    ft2 = c(" ▸ unblocks  ", "mut") + (c(" · ", "dim").join(ref(t, waiter=t) for t in succ)
                                       if succ else c("nothing waits on it", "dim"))
    keys = [("x", "remove the › link"), ("L", "link"), ("↵", "open"), ("←→↑↓", "move")] if wide \
        else [("x", "remove ›"), ("L", "link"), ("↵", "open")]
    kb = _chainmap_keys(keys)
    kb_raw = " · ".join((f"{k} {v}" if v else k) for k, v in keys)
    seltitle_raw = clip(sel.title, 30 if wide else 22) if sel else ""
    seltxt = c(" " + escape(seltitle_raw), "bright", bold=True) if sel else ""
    # measured RAW, so a hostile title's `[` never inflates the gap (S1)
    gap = max(1, w - (1 + vis(seltitle_raw) if sel else 0) - vis(kb_raw) - 1)
    ft3 = seltxt + " " * gap + kb + " "

    def _foot_row(ln: str) -> str:
        if Text.from_markup(ln, emoji=False).cell_len <= w:
            return _chainmap_pad(ln, w)
        return c(fit(_strip(ln), w), "mut")

    footer = [_foot_row(ln) for ln in (ft3, ft1, ft2)]

    n_late = sum(1 for t in linked if (d := parse_iso(t.due_date)) and d < today and not board.is_done(t))
    title = c("◆ CHAIN MAP", "bright", bold=True) + c(" · who waits on whom", "mut")
    n_drawn = sum(len(ts) for _pr, ts, _u in bands)
    right = (c(f"{n_drawn} linked tasks", "mut") + c(" · ", "dim") + c(f"▲{n_late} late", "over")
             + c(" · ", "dim") + _chainmap_st("━", HEX["bright"], None, True)
             + c(f" chain {len(chain)}", "hd"))
    lines = ([_head(board, title, right, w)]
             + [_chainmap_pad(x, w) for x in body]
             + [_chainmap_pad(x, w) for x in footer])

    # the mode footer: the selected chain's rule (LONG labels + explainers)
    if sel is not None and (pr := board.project_by_id(sel.project_id)) is not None:
        mode = _chainmap_mode(pr)
        src = "set here" if mode != CASCADE_DEFAULT_MODE else "default"
        if wide:
            foot = (c(" ▌", pr.color) + c(f"{escape(pr.name)} · ", "mut")
                    + c(CHAINMAP_LABELS[mode], "bright", bold=True) + c(f" ({src}): ", "dim")
                    + c(CHAINMAP_WHY[mode], "ink") + c(" · ", "dim") + _chainmap_keys([("m", "change")]))
        else:
            foot = (c(" ▌", pr.color) + c(CHAINMAP_SHORT[mode], "bright", bold=True) + c(": ", "dim")
                    + c(CHAINMAP_WHY_SHORT[mode], "ink") + c(" · ", "dim")
                    + _chainmap_keys([("m", "change for this chain")]))
        if Text.from_markup(foot, emoji=False).cell_len > w:
            foot = c(fit(_strip(foot), w), "mut")
        lines.append(_chainmap_pad(foot, w))
    else:
        lines.append(" " * w)

    return to_text(lines, height, w)


def _chainmap_nav(board: Board, show_archived: bool) -> list[list[str]]:
    """The chain map's on-screen order: one column per depth, tasks top-to-bottom
    (band order, then draw order) — left/right walks the chain, up/down a column.
    The `○` tiles sit at the depth-0 column, after the band's chains (LLR-1201.2)."""
    _tasks, linked, depth, _chain, ncol, bands, _bare = _chainmap_plan(board, show_archived)
    cols: list[list[str]] = [[] for _ in range(ncol)]
    for _pr, ts, unlinked in bands:
        for t in ts:
            cols[depth[t.id]].append(t.id)
        for t in unlinked:
            cols[0].append(t.id)
    return cols


# ---------------------------------------------------------------------------
# presentation: two views, the gantt field on top of each
# ---------------------------------------------------------------------------
# `R` opens the presentation of the selected task's project (the focused project
# when set). The renderer only draws; it never writes the board.
# The layout is byte-faithful to the PRES-V3 oracle frames of batch
# 2026-10-18-batch-01 (`gantt` and `split`, each with the variant-B ruler and the
# start–end chips): the label/chip/field split, the `⟦━⟧` cursor (bright in the
# field), the gantt view's own two-row ruler above the span row (today accent,
# as in the gantt view — the operator's verdict; the field's today rule stays
# bright). Below `PRESENT_MIN_WIDTH` the frame is one line saying how wide it
# must be. S1: every untrusted string is escaped and clipped before it enters
# markup; every row is exactly `width` cells.

class _PresentGeo(NamedTuple):
    width: int
    label_w: int
    chip_w: int
    field_w: int
    ax: GanttAxis
    chain: set
    today: date
    wide: bool
    hue: str
    board: Board | None = None     # incC2: the counters' unit; None reads calendar days (R-E4-2)


def present_project_id(board: Board, selected_id: str | None,
                       focused_id: str | None) -> str | None:
    """The project the presentation shows: the selected task's project, else the
    focused one, else the first visible project. None only when the board has no
    visible project at all."""
    task = board.task_by_id(selected_id)
    if task is not None and task.project_id is not None:
        return task.project_id
    if focused_id is not None:
        return focused_id
    projects = board.visible_projects(False)
    return projects[0].id if projects else None


def present_tasks(board: Board, project_id: str | None) -> tuple[list[Task], list[Task]]:
    """(open tasks by due, all tasks) of one project in gantt order — the same
    split the gantt lists: work still open first, finished work at the tail.
    Only the tasks shown in the presentation: a hidden one leaves the field,
    the brief, the counts and the axis alike."""
    tasks = [t for t in _present_pool(board, project_id) if t.show_in_present]
    return [t for t in tasks if not board.is_done(t)], tasks


def present_tasks_m(board: Board, project_id: str | None) -> tuple[list[Task], list[Task]]:
    """`present_tasks` with the hidden classes left out (LLR-2608.1, the round's
    `present_tasks_m`, proto.py:367): a hidden class's milestones leave the
    presentation's three views — the field, the briefs, the
    counts and the axis alike. With no hidden class this is the identity."""
    open_t, tasks = present_tasks(board, project_id)
    hidden = _hidden_class_ids(board)
    if not hidden:
        return open_t, tasks
    keep = [t for t in tasks if not (t.milestone and t.mark and t.mark in hidden)]
    return [t for t in open_t if t in keep], keep


def present_stop_order(open_t: list[Task]) -> list[Task]:
    """One project's stop order (SEAM-2): its milestones in walk order, then
    its other open shown tasks in their given (base) order. Pure: it adds and
    drops nothing (`open_t` is already `present_tasks_m(…)[0]`). The ONE source
    of the order for the field, the briefs, the blocks, the view-3 stops and
    the views-1/2 cursor."""
    ms = sorted((t for t in open_t if t.milestone), key=milestone_walk_key)
    return ms + [t for t in open_t if not t.milestone]


def legend_strip_project(board, proj, w: int) -> str:
    """The presentation's strip (LLR-2607.1, the round's
    `legend_strip_project`, proto.py:353): the classes of the milestones this
    project shows, then how many classes are hidden — drawn under the ruler of
    the gantt and split views alike. Nothing when
    the project shows no classed milestone. The round's `◆ milestone` part
    stays the `_gantt_legend` entry's one home (delta A8 — no double ◆)."""
    used = {t.mark for t in board.tasks
            if t.milestone and t.project_id == proj.id and t.show_in_present and t.mark}
    drawn = [m for cid, m in (getattr(board, "marks", None) or {}).items()
             if not m.hidden and cid in used]
    if not drawn:
        return ""
    return _legend_row(drawn, len(_hidden_class_ids(board)), w, "  ")


def present_hidden(board: Board, project_id: str | None) -> list[Task]:
    """The project's tasks left out of the presentation — the ones
    `present_tasks` would otherwise return (visible, open or done)."""
    return [t for t in _present_pool(board, project_id) if not t.show_in_present]


def _present_pool(board: Board, project_id: str | None) -> list[Task]:
    """The one population both split: the project's visible tasks, gantt order."""
    return gantt_tasks(board, board.visible_tasks(False), project_id)


# --- the entries of the presentation (batch 2026-12-17-batch-03, incG4) ------
# The LOG block of views 1/2/3 and the `x` deck's entry rows, read through the
# I-G1-1 (`models.project_stages`) and I-G2-1 (`entries.project_entries`,
# `entries.open_roadblocks`) readers only. Every board string is flattened
# (controls removed, whitespace runs to one space) before a row is composed; a
# frame row is clipped PLAIN with `clip` (cells, `…` last on a glyph boundary),
# made literal with `_literal` and padded with `_pad` to exactly its width.
# HLR-5735, HLR-5736, HLR-5737, HLR-5738.
PRESENT_ENTRY_MAX = 5           # entry rows a LOG block draws before `… +K more entries`
PRESENT_LOG_RULE = "── LOG · the entries on the same days "
PRESENT_NO_FOLLOW_UP = "NO FOLLOW-UP"
ENTRY_GLYPHS = {"note": "●", "task": "+", "followup": "•", "resolved": "✓"}


def _entry_flat(value) -> str:
    """The load rule (`models.strip_controls`), then every whitespace run to one
    space and the ends stripped (LLR-5738.3)."""
    text = models.strip_controls("" if value is None else str(value))
    return re.sub(r"\s+", " ", text).strip()


def _entry_md(iso: str | None) -> str:
    """`<Mon D>` from the locale-free `GRID_MONTHS`; "" for an unreadable date."""
    d = parse_iso(iso)
    return f"{GRID_MONTHS[d.month - 1]} {d.day}" if d is not None else ""


def _entry_ctx(project, today: date, cal=None) -> tuple[dict, dict, object]:
    """(open roadblocks by entry id, stage names by id, the drawn board's calendar or
    None for the default) — read once per project, so a long log costs one
    `open_roadblocks` pass, not one per row."""
    return ({rb.entry.id: rb for rb in open_roadblocks(project, today)},
            {s.id: s.name for s in models.project_stages(project)}, cal)


def present_entry_glyph(project, entry, today: date, *, ctx=None) -> str:
    """`▲` an open roadblock, `✓` a resolved roadblock or a `resolved` entry,
    `●` a note, `+` a task, `•` a follow-up (LLR-5735.3)."""
    opens = (ctx or _entry_ctx(project, today))[0]
    if entry.kind == "roadblock":
        return "▲" if entry.id in opens else "✓"
    return ENTRY_GLYPHS.get(entry.kind, "●")


def present_entry_tail(project, entry, today: date, *, ctx=None) -> str:
    """A roadblock's plain tail: ` · @<handle>` (` · no owner` with no
    owner), then for an open one ` · NO FOLLOW-UP · <N>wd` while it is without
    follow-up, else ` · next <Mon D>` when its `Roadblock.next` (an ISO string)
    reads through `parse_iso`; an absent or unreadable next adds nothing. Other
    kinds have no tail (LLR-5735.3)."""
    if entry.kind != "roadblock":
        return ""
    ctx = ctx or _entry_ctx(project, today)
    rb = ctx[0].get(entry.id)
    handle = _entry_flat(rb.owner if rb is not None else entry.owner)
    tail = f" · @{handle}" if handle else " · no owner"
    if rb is not None:
        if rb.silent_days is not None:
            tail += f" · {PRESENT_NO_FOLLOW_UP} · {silent_wd(rb.next, today, ctx[2])}wd"
        elif (nxt := parse_iso(rb.next)) is not None:
            tail += f" · next {GRID_MONTHS[nxt.month - 1]} {nxt.day}"
    return tail


def _entry_head(project, entry, today: date, ctx, project_suffix: bool) -> str:
    """`<glyph> <text> · <stage>` (+ ` · <project>`), every board string flat."""
    stage = ctx[1].get(entry.stage) if entry.stage is not None else None
    proj = f" · {_entry_flat(project.name)}" if project_suffix else ""
    return (f"{present_entry_glyph(project, entry, today, ctx=ctx)} {_entry_flat(entry.text)}"
            f" · {_entry_flat(stage) if stage is not None else 'no stage'}{proj}")


def present_entry_row(project, entry, today: date, width: int, *,
                      project_suffix: bool = False, ctx=None) -> str:
    """One LOG row as markup exactly `width` cells:
    `  <Mon D>  <glyph> <text> · <stage>[ · <project>]<tail>`, clipped plain
    (`…` last on a glyph boundary), painted literally, its whole
    `NO FOLLOW-UP · <N>wd` token reverse `over` only when the clip leaves it
    whole (LLR-5735.3, .5, .6, LLR-5738.2-.4)."""
    ctx = ctx or _entry_ctx(project, today)
    tail = present_entry_tail(project, entry, today, ctx=ctx)
    plain = (f"  {_entry_md(entry.at)}  {_entry_head(project, entry, today, ctx, project_suffix)}"
             f"{tail}")
    cut = clip(plain, width)
    rb = ctx[0].get(entry.id) if entry.kind == "roadblock" else None
    if rb is not None and rb.silent_days is not None and cut == plain:
        token = (f"{PRESENT_NO_FOLLOW_UP} · "
                 f"{silent_wd(rb.next, today, ctx[2])}wd")        # the tail's last token
        body = (_literal(plain[:len(plain) - len(token)])
                + f"[b reverse {HEX['over']}]{_literal(token)}[/]")
    else:
        body = _literal(cut)
    return _pad(body, width)


def _present_hidden_task_ids(board: Board, project) -> frozenset[str]:
    """The ids, as `project`'s entries store them, of the tasks of its board the
    presentation hides — `show_in_present` off, or a hidden class's milestone
    (`present_tasks_m`'s two rules). An entry naming one by `task_id` (the
    `task` entry that created it) leaves the LOG block and the `x` deck with it
    (HLR-4502 / LLR-4502.1 as amended by incG4: no entry of a hidden task). In a
    lens a task counts on its project's origin board only, by its original id."""
    classes = _hidden_class_ids(board)
    home = origin(board, project)
    home_id = home.board_id if home is not None else None
    out = set()
    for t in board.tasks:
        if t.show_in_present and not (t.milestone and t.mark and t.mark in classes):
            continue
        o = origin(board, t)
        if (o.board_id if o is not None else None) == home_id:
            out.add(o.original_id if o is not None else t.id)
    return frozenset(out)


def _entries_in_order(board: Board, project) -> list:
    """The project's entries by `at` ascending, stored order on equal dates —
    less every entry naming a task the presentation hides (`board` the
    presented board itself, never the `x` proxy, which drops those tasks)."""
    hidden = _present_hidden_task_ids(board, project)
    return sorted((e for e in project_entries(project) if e.task_id not in hidden),
                  key=lambda e: e.at)


def present_entries_block(board: Board, project_ids, today: date, width: int, *,
                          project_suffix: bool = False,
                          max_lines: int | None = None) -> list[str]:
    """The LOG block over `project_ids` in that order (each project's entries by
    date): the rule, up to `PRESENT_ENTRY_MAX` rows, then `  … +<K> more
    entries` — every line exactly `width` cells; [] when the scope has no entry.
    `max_lines` (view 3's room left under its projects) elides the block's own
    rows first: rule + rows + the elision line within it, nothing below 2
    (LLR-5735.1, .2, .4-.6; E3-G4-9)."""
    rows = []
    cal = models.board_calendar(board)
    for pid in project_ids:
        p = board.project_by_id(pid)
        if p is None:
            continue
        ctx = _entry_ctx(p, today, _board_cal_for(board, p.id, cal))
        rows += [(p, e, ctx) for e in _entries_in_order(board, p)]
    if not rows:
        return []
    cap = PRESENT_ENTRY_MAX
    if max_lines is not None:
        if max_lines < 2:
            return []
        if 1 + min(len(rows), cap) + (len(rows) > cap) > max_lines:
            cap = max_lines - 2
    rule = (PRESENT_LOG_RULE + "─" * (width - vis(PRESENT_LOG_RULE))
            if vis(PRESENT_LOG_RULE) < width else clip(PRESENT_LOG_RULE, width))
    out = [_pad(c(_literal(rule), "frame"), width)]
    out += [present_entry_row(p, e, today, width, project_suffix=project_suffix, ctx=ctx)
            for p, e, ctx in rows[:cap]]
    if len(rows) > cap:
        more = clip(f"  … +{len(rows) - cap} more entries", width)
        out.append(_pad(c(_literal(more), "dim"), width))
    return out


def present_entries_data(board: Board, project_ids, today: date) -> dict[str, list[str]]:
    """The `x` deck's entry rows per project id, in `project_ids` order:
    `<Mon D> · <glyph> <text> · <stage><tail>` plain (the deck escapes them),
    every entry in date order, no cap, no project suffix (LLR-5737.1, .3) —
    less a hidden task's entries, so `board` is the presented board itself,
    not the `x` proxy (LLR-4502.1 as amended)."""
    out: dict[str, list[str]] = {}
    cal = models.board_calendar(board)
    for pid in project_ids:
        p = board.project_by_id(pid)
        if p is None:
            continue
        ctx = _entry_ctx(p, today, _board_cal_for(board, p.id, cal))
        out[pid] = [f"{_entry_md(e.at)} · {_entry_head(p, e, today, ctx, False)}"
                    f"{present_entry_tail(p, e, today, ctx=ctx)}"
                    for e in _entries_in_order(board, p)]
    return out


def _present_cols(width: int, wide: bool) -> tuple[int, int, int]:
    """label + gutter + field + space + chip == width. The chip is 13 at every
    width: `Aug 21–Oct 10` is 13 (12 clipped it at 80)."""
    label_w = 30 if wide else 20
    chip_w = 13
    field_w = width - label_w - 1 - 1 - chip_w
    return label_w, chip_w, field_w


def _present_axis(board: Board, proj: Project, open_t: list[Task],
                  field_w: int, today: date) -> GanttAxis:
    dues = [d for t in open_t if (d := parse_iso(t.due_date))]
    starts = [d for t in open_t if (d := parse_iso(t.start_date))]
    pdue = parse_iso(proj.due_date)
    margin = timedelta(days=2)
    lo = min(dues + [today]) - margin
    hi = max(dues + ([pdue] if pdue else []) + [today]) + margin
    ctx = min(starts + [lo])
    return gantt_axis(field_w, today, lo, hi, ctx)


def _present_field(cells: list[tuple[str, str]], ax: GanttAxis) -> str:
    """Cells to markup over the field's own ground. The ONE change from the
    shipped `_gantt_field`: the today rule is `bright` bold, NOT accent — the
    field keeps the C-2b budget (the ruler above it lights today accent, as the
    gantt view does: the operator's verdict of 2026-10-16). The three MR-a cell
    tones (`""` consumed, `run:<tone>` label run, `rev:<style>` reverse mark)
    paint as `_gantt_field` does (SEAM-8); every other cell as at base. No
    caller sends a weekend set: the present field has no shading."""
    guides = ax.guides()
    out = []
    for x, (glyph, tone) in enumerate(cells):
        if glyph == "":                     # a consumed cell of a label run
            continue
        if tone.startswith("run:"):          # a field label run, escaped whole
            out.append(c(glyph, tone[4:]))
            continue
        if tone == "gap":
            m = c(" ", "dim")
        elif tone.startswith("rev:"):
            m = f"[b reverse {HEX[tone[4:]]}]{glyph}[/]"
        elif glyph != " ":
            m = c(glyph, "bright", bold=True) if tone in ("crit", "accent") else c(glyph, tone)
        elif x == ax.tc:
            m = c(RULE, "bright", bold=True)
        else:
            m = c(FIELD_WEEK if x in guides else LATTICE, "ash" if x < ax.tc else "dim")
        out.append(m)
    return "".join(out)


def present_span_label(start: date | None, due: date | None) -> str:
    """Both dates of a field row, no arithmetic for the room: `Sep 24–28`,
    `Aug 21–Oct 10` (across months, and across years with no year), `due Oct 14`
    (no start), `Oct 6` (start == due), `from Sep 3` (no due), `no dates`."""
    if due is None:
        return f"from {_md(start)}" if start else "no dates"
    if start is None:
        return f"due {_md(due)}"
    if start == due:
        return _md(due)
    if (start.year, start.month) == (due.year, due.month):
        return f"{_md(start)}–{due.day}"
    return f"{_md(start)}–{_md(due)}"


def _present_chip(start_iso: str | None, due_iso: str | None, today: date,
                  width: int) -> str:
    """The field row's chip: its start–end, `over` once the due has passed."""
    s, d = parse_iso(start_iso), parse_iso(due_iso)
    if s is None and d is None:
        tone = "dim"
    elif d is not None and d < today:
        tone = "over"
    else:
        tone = "mut"
    return c(fit(present_span_label(s, d), width, "right"), tone)


def _present_due(d: date | None, today: date, board: Board,
                 task: Task | None = None, *, project_id: str | None = None) -> tuple[str, str]:
    if d is None:
        return "no due", "dim"
    n = counter_days(today, d, board, task, project_id=project_id)
    unit = _counter_unit(board)
    if n < 0:
        return f"▲{-n}{unit}", "over"
    if n == 0:
        return "today", "soon"
    return f"in {n}{unit}", "mut"


def _present_title(task: Task, width: int) -> str:
    return c(title_markup(task, max(0, width), False), "bright", bold=True)


PRESENT_VIEWS = ("gantt", "split")
PRESENT_MIN_WIDTH = 36     # the narrowest frame whose gantt field keeps one cell
# below it, the longest of these that fits: the number and the way out last longest
PRESENT_NARROW = tuple(r.format(PRESENT_MIN_WIDTH) for r in (
    "widen to {}+ columns · esc leave", "widen to {}+ columns", "needs {}+ cols", "{}+ cols", "{}+"))
_PRESENT_ITEM = re.compile(r"\d{1,3}\. ")


def present_note_lines(notes: str, w: int, people: dict | None = None
                       ) -> list[tuple[str, list[tuple[str, str]]]]:
    """A task's notes as (lead, pieces) rows that fit `w` cells: every line
    break kept, a run of blank lines collapsed to one blank row, `- ` / `* ` /
    `• ` items drawn `• ` and `1. ` items keeping their number, each item's
    wrapped rows hanging under its text (the prototype's `wrap_notes`); the
    highlights are tokenised before the wrap (`highlight_segments` — the one
    tokeniser, batch 2026-10-25-batch-02) and each row's `pieces` carry their
    tone, `mut` mapped to the presentation's base `ink`; with `people`, a
    mention is written `@Name` (`present_mentions`)."""
    out: list[tuple[str, list[tuple[str, str]]]] = []
    for para in present_mentions(notes, people).strip().split("\n"):
        body = para.strip()
        if not body:
            if out and out[-1][1]:
                out.append(("", []))
            continue
        lead = ""
        if body[:2] in ("- ", "* ", "• "):
            lead, body = "• ", body[2:]
        elif m := _PRESENT_ITEM.match(body):
            lead, body = m.group(0), body[m.end():]
        tw = max(4, w - vis(lead))
        pieces = [(seg, "ink" if tone == "mut" else tone)
                  for seg, tone in highlight_segments(body)]
        plain = "".join(seg for seg, _ in pieces)
        rows = (textwrap.wrap(plain, tw) if vis(plain) == len(plain)
                else _wrap_cells(plain, tw)) or [""]
        flat = [(ch, tone) for seg, tone in pieces for ch in seg]
        toned, at = [], 0
        for r in rows:
            p, at = _tone_walk(r, flat, at)
            toned.append(p)
        out.append((lead, toned[0]))
        out += [(" " * vis(lead), p) for p in toned[1:]]
    return out


def _wrap_cells(text: str, w: int) -> list[str]:
    """A greedy word wrap measured in cells, for text holding wide or zero-width
    glyphs (CJK, emoji), which `textwrap` counts as one column each; a word
    wider than `w` is split between glyphs."""
    rows, line = [], ""
    for word in text.split(" "):
        cand = f"{line} {word}" if line else word
        if vis(cand) <= w:
            line = cand
            continue
        if line:
            rows.append(line)
        while vis(word) > w:
            cut = ""
            for ch in word:
                if vis(cut + ch) > w:
                    break
                cut += ch
            cut = cut or word[0]
            rows.append(cut)
            word = word[len(cut):]
        line = word
    return rows + ([line] if line else [])


def _tone_row(row: str, pieces: list[tuple[str, str]], start: int = 0
              ) -> tuple[list[tuple[str, str]], int]:
    """A wrapped row (plain, marker-free) re-attributed to its toned `pieces`:
    a two-pointer walk over the row's chars and the flattened (char, tone)
    stream, grouping consecutive same-tone chars.

    The wrap's whitespace draws diverge THREE ways, all inside the whitespace
    domain (code review F1: the test is the general `str.isspace()`, not an
    ASCII set — textwrap's own drop test is `chunk.strip() == ''`):
    1. the wrap DROPS whitespace at a row break (`drop_whitespace` — Unicode
       whitespace too: NBSP, em space, NEL);
    2. it SUBSTITUTES one whitespace char for another (`replace_whitespace`
       draws `\\t \\n \\r \\f \\v`, NBSP, ... as a space);
    3. `expand_tabs` draws one tab as SEVERAL spaces, the extra drawn spaces
       having no stream char.
    Three draws where PDR C3 specified two — a deliberate widening the
    implementation generalized (same class: whitespace in, whitespace out);
    without the third, legitimate tabbed notes raised.

    `start` is the stream index the row begins at (the caller wrapping a
    paragraph threads the returned index, so the whole note walks the stream
    once); the default 0 attributes a first row. Returns the row's pieces and
    the index just past its last consumed char; an empty row stays put.
    A divergence OUTSIDE the whitespace domain is a wrap that mutated
    non-whitespace — the AssertionError, a bug alarm."""
    return _tone_walk(row, [(ch, tone) for seg, tone in pieces for ch in seg], start)


def _tone_walk(row: str, flat: list[tuple[str, str]], start: int = 0
               ) -> tuple[list[tuple[str, str]], int]:
    """`_tone_row` over an already-flattened stream — `present_note_lines`
    flattens a paragraph's pieces once and walks every row against that one
    list, so a long note is attributed in one linear pass. The whitespace
    draws are the three named in `_tone_row`'s docstring; both sides of the
    matcher take the general `str.isspace()` test."""
    if not row:
        return [("", "ink")], start
    out: list[tuple[str, str]] = []
    i = start
    for ch in row:
        skip = False
        while True:
            if i >= len(flat):
                raise AssertionError(f"the wrap emitted {ch!r} past the segment stream")
            fch, tone = flat[i]
            if fch == ch or (fch.isspace() and ch.isspace()):
                break                         # kept, or a whitespace drawn differently
            if fch.isspace():
                i += 1                        # whitespace dropped at a row break
                continue
            if ch.isspace():
                skip = True                   # expand_tabs: a drawn space, no stream char
                break
            raise AssertionError(f"the wrap turned {fch!r} into {ch!r}")
        fch, tone = flat[i]
        if out and out[-1][1] == tone:
            out[-1] = (out[-1][0] + ch, tone)
        else:
            out.append((ch, tone))
        if not skip:
            i += 1
    return out, i


@functools.lru_cache(maxsize=8)
def _marks_re(marks: tuple[str, ...]) -> re.Pattern:
    """`marks` as one pattern, built once per directory, not per row (security N-2); a
    mark ends at a word end, so `@Anabel` is not painted as `@Ana` (code review CR-3)."""
    return re.compile("(?:" + "|".join(re.escape(k) for k in marks) + r")(?!\w)")


def _paint_group(key: tuple[str, bool], chars: list[tuple[str, str]]) -> str:
    """One run of same-style chars as markup — a `marks` mention bold pink, a
    piece's chars in its tone; the text escaped before it enters markup."""
    text = "".join(ch for ch, _ in chars)
    return c(escape(text), "pink", bold=True) if key[1] else c(escape(text), key[0])


def _paint_marks(pieces: list[tuple[str, str]], marks: tuple[str, ...]) -> str:
    """A row's `pieces` as markup: every char in its piece's tone, each of
    `marks` (`mention_marks`) found in the row's plain text bold pink inside
    whatever span holds it; every user byte escaped, the only tags constant
    HEX colours. A row with no pieces paints one empty `ink` group — the blank
    row's shape since batch 2026-10-18-batch-01."""
    flat = [(ch, tone) for seg, tone in pieces for ch in seg]
    if not flat:
        return c("", "ink")
    marked = [False] * len(flat)
    if marks:
        plain = "".join(ch for ch, _ in flat)
        for m in _marks_re(marks).finditer(plain):
            marked[m.start():m.end()] = [True] * (m.end() - m.start())
    out, start, key = "", 0, None
    for i, ((ch, tone), mk) in enumerate(zip(flat, marked)):
        k = ("pink", True) if mk else (tone, False)
        if key is None:
            key, start = k, i
        elif k != key:
            out += _paint_group(key, flat[start:i])
            key, start = k, i
    return out + _paint_group(key, flat[start:])


def _present_note_markup(row: tuple[str, list[tuple[str, str]]], w: int,
                         marks: tuple[str, ...] = ()) -> str:
    """One note row; the lead in `mut`, each piece in its tone, `marks` bold
    pink. The pieces are clipped to `w - vis(lead)` cells BEFORE the paint —
    walking them by cells, a glyph straddling the cut dropped (mirroring
    `set_cell_size`), the cut declared `…` in the tone of the piece being cut
    (mirroring `clip`); a row that fits is untouched, then padded to `w`."""
    lead, pieces = row
    budget = w - vis(lead)
    kept: list[tuple[str, str]] = []
    used, cut_tone = 0, None
    for seg, tone in pieces:
        part = ""
        for ch in seg:
            if used + vis(ch) > budget:
                cut_tone = tone
                break
            part += ch
            used += vis(ch)
        if part:
            kept.append((part, tone))
        if cut_tone is not None:
            break
    if cut_tone is not None and used + 1 < budget:   # the `…` must fit the remaining cells
        if kept and kept[-1][1] == cut_tone:
            kept[-1] = (kept[-1][0] + "…", cut_tone)
        else:
            kept.append(("…", cut_tone))
    return _pad(c(escape(lead), "mut") + _paint_marks(kept, marks), w)


def _present_cut(rows: list[tuple[str, list[tuple[str, str]]]], k: int, w: int,
                 marks: tuple[str, ...] = ()) -> list[str]:
    """`k` rows of a note, `w` cells each; a cut is always declared: the last
    row says `… +N lines`, and a note kept to one row is its first line, cut,
    with ` … +N lines` beside it."""
    if k >= len(rows):
        return [_present_note_markup(r, w, marks) for r in rows]
    if k <= 0:
        return []
    if k == 1:
        tag = f" … +{len(rows) - 1} lines"
        lead, pieces = rows[0]
        flat = ([(ch, "mut") for ch in lead]
                + [(ch, tone) for seg, tone in pieces for ch in seg])
        if vis("".join(ch for ch, _ in flat)) > w - vis(tag):   # the cut mark already says "more"
            budget = max(0, w - vis(tag))
            kept, used = [], 0
            for ch, tone in flat:
                if used + vis(ch) > budget:      # a glyph straddling the cut is dropped
                    break
                kept.append((ch, tone))
                used += vis(ch)
            while kept and kept[-1][0].isspace():
                kept.pop()                       # the rstrip, on the flat char list
            flat = kept
        nlead = next((i for i, (_ch, tone) in enumerate(flat) if tone != "mut"), len(flat))
        lead_txt = "".join(ch for ch, _ in flat[:nlead])
        lead_mk = c(escape(lead_txt), "mut") if lead_txt else ""
        return [_pad(lead_mk + _paint_marks(flat[nlead:], marks)
                     + c(escape(clip(tag, w)), "reached"), w)]
    more = c(escape(clip(f"… +{len(rows) - k + 1} lines", w)), "reached")
    return [_present_note_markup(r, w, marks) for r in rows[:k - 1]] + [_pad(more, w)]


def _present_scrolled(rows: list[str], room: int, page: int, w: int) -> list[str]:
    """Page `page` of `rows` (markup, `w` cells) in `room` rows. The pages tile
    the rows with no gap — page 0 shows the first `room - 1`, every later page
    the next `room - 2` under `↑ N lines above`, the last page ends on the last
    row — and the edge rows say what is out of view (`↓ N more lines`), never
    a silent cut."""
    if room <= 0:
        return []
    if len(rows) <= room:
        return list(rows)
    if room < 3:                         # no room for a page: the count only
        return rows[:room - 1] + [_present_mark(f"↓ {len(rows) - room + 1} more lines", w)]
    return _present_window(rows, room, 0 if page <= 0 else room - 1 + (page - 1) * (room - 2), w)


def _present_window(rows: list[str], room: int, start: int, w: int) -> list[str]:
    """`room` rows of `rows` from row `start` (clamped so the window ends on
    the last row at most), `↑ N lines above` first when `start > 0` and
    `↓ N more lines` last when rows remain; `len(rows) > room >= 3`."""
    start = max(0, min(start, len(rows) - room + 1))
    last = start + room - (1 if start else 0) >= len(rows)
    shown = rows[start:] if last else rows[start:start + room - (2 if start else 1)]
    out = ([_present_mark(f"↑ {start} lines above", w)] if start else []) + shown
    below = len(rows) - start - len(shown)
    return out + ([_present_mark(f"↓ {below} more lines", w)] if below else [])


def _present_mark(text: str, w: int) -> str:
    """An edge row of a paged window: what is out of view, `reached`."""
    return _pad(c(escape(clip(text, w)), "reached"), w)


def present_alloc(ns: list[int], cur: int, room: int, floor_n: int = 2) -> list[int]:
    """Note rows per task in the split view: every note whole when they fit.
    Otherwise the cursor's note is promised up to half the room, every other
    note `floor_n` rows (1 when even that does not fit: its first line and the
    cut count), then the cursor takes what is left first and the rest share it
    round-robin. A task with no notes gets 0 (its heading says `no notes`).
    Below one row per note the cursor's note still keeps one row and the
    column ends on `↓ N more lines` (the prototype's `alloc`, that floor
    added)."""
    if sum(ns) <= room:
        return list(ns)
    has_cur = 0 <= cur < len(ns)
    want_c = min(ns[cur], max(floor_n, room // 2)) if has_cur else 0
    ks = [0 if i == cur else min(n, floor_n) for i, n in enumerate(ns)]
    while sum(ks) + want_c > room and max(ks, default=0) > 1:
        ks[ks.index(max(ks))] -= 1
    if has_cur:                          # the cursor's note keeps a row, even over the room
        ks[cur] = max(min(1, ns[cur]), min(want_c, room - sum(ks)))
    left = room - sum(ks)
    if has_cur:
        add = max(0, min(left, ns[cur] - ks[cur]))
        ks[cur] += add
        left -= add
    while left > 0:
        grew = False
        for i in range(len(ns)):
            if left and ks[i] < ns[i]:
                ks[i] += 1
                left -= 1
                grew = True
        if not grew:
            break
    return ks


def _present_heading(task: Task, w: int, on: bool, hue: str, today: date,
                     empty: bool, board: Board) -> str:
    """A split-view block's first row: `▌ Title ··· Sep 24–28 ▲2d` — the
    accent bar and title are the cursor; a task with no notes says so here."""
    bar = c("▌ ", "accent") if on else c("▎ ", hue)
    due, dtone = _present_due(parse_iso(task.due_date), today, board, task)
    right = c(escape(present_span_label(parse_iso(task.start_date), parse_iso(task.due_date))),
              "mut") + " " + c(due, dtone)
    if empty:
        right = c("no notes", "dim") + c("  ·  ", "dim") + right
    rw = vis(_strip(right))
    if w - 2 - rw - 1 < 4:                 # too narrow for the dates: the title only
        right, rw = "", -1
    tw = max(1, w - 2 - rw - 1)
    title = c(_literal(clip(task.title, tw)), "accent" if on else "bright", bold=True)
    return _pad(bar + _pad(title, tw) + (" " + right if right else ""), w)


class _PresentColumn(NamedTuple):
    tasks: list
    notes: list          # present_note_lines per task
    cur: int             # the cursor's index in `tasks`, -1 when it is not here
    ks: list             # note rows per task (`present_alloc`)

    def note_scrolls(self) -> bool:
        """pgdn moves the cursor's note: it is cut and keeps 3 rows or more."""
        return self.cur >= 0 and 3 <= self.ks[self.cur] < len(self.notes[self.cur])


def _present_column(tasks: list[Task], cursor: Task | None, room: int, w: int,
                    people: dict | None = None) -> _PresentColumn:
    notes = [present_note_lines(t.notes, w - 2, people) for t in tasks]
    cur = next((i for i, t in enumerate(tasks) if cursor is not None and t.id == cursor.id), -1)
    return _PresentColumn(tasks, notes, cur,
                          present_alloc([len(n) for n in notes], cur, max(0, room - len(tasks))))


def _present_stack(col: _PresentColumn, room: int, w: int, hue: str, today: date,
                   scroll: int, whole: bool, board: Board,
                   marks: tuple[str, ...] = ()) -> list[str]:
    """One column of the split view, exactly `room` rows of `w` cells: a block
    per task — its heading, then its note in the rows `present_alloc` gives it.
    `scroll` is a page: it pages the cursor's note (`note_scrolls`), or, with
    `whole` (no cursor's note in the frame can scroll), the column's whole
    text with every note whole — page 1 opens it at its top. At page 0 a
    column whose blocks overflow the room ends on `↓ N more lines`."""
    tasks, notes, cur, ks = col
    bars = [c("▌ ", "accent") if i == cur else c("▎ ", hue) for i in range(len(tasks))]

    def blocks(sizes: list[int], note_scroll: int = 0) -> list[str]:
        out = []
        for i, t in enumerate(tasks):
            out.append(_present_heading(t, w, i == cur, hue, today, not notes[i],
                                        board))
            if i == cur and note_scroll and sizes[i] < len(notes[i]):
                body = [_present_note_markup(r, w - 2, marks) for r in notes[i]]
                seg = _present_scrolled(body, sizes[i], note_scroll, w - 2)
            else:
                seg = _present_cut(notes[i], sizes[i], w - 2, marks)
            out += [_pad(bars[i] + s, w) for s in seg]
        return out

    summary = blocks(ks)
    end = sum(1 + k for k in ks[:cur + 1]) if cur >= 0 else 0      # the row after it
    top = end - (room - 2) if len(summary) > room >= 3 and end > room - 1 else 0
    if whole and scroll:
        # the whole text pages on from the first block page 0 showed, never back
        first = next((i for i in range(len(tasks)) if sum(1 + k for k in ks[:i + 1]) > top), 0)
        base = sum(1 + len(n) for n in notes[:first])
        full = blocks([len(n) for n in notes])
        out = (_present_scrolled(full, room, scroll - 1, w) if base == 0 else
               _present_window(full, room, base + (scroll - 1) * (room - 2), w))
    elif scroll and col.note_scrolls():
        out = blocks(ks, scroll)
    elif top:                                                  # keep the cursor's block in view
        out = _present_window(summary, room, top, w)
    else:
        out = _present_scrolled(summary, room, 0, w)
    return out + [" " * w] * (room - len(out))


def _present_span_row(proj: Project, board: Board, p: _PresentGeo) -> str:
    progress = board.project_progress(proj.id)
    cells = _gantt_span(proj, p.ax, progress, 0)
    label = c("▌ ", p.hue) + c(escape(fit(proj.name.upper(), p.label_w - 2)), p.hue, bold=True)
    chip = " " + _present_chip(proj.start_date, proj.due_date, p.today, p.chip_w)
    return _pad(label + " " + _present_field(cells, p.ax) + chip, p.width)


def _present_lane_row(lane: tuple[Task, ...], cursor_id: str | None, board: Board,
                      p: _PresentGeo) -> str:
    """The presentation's milestone row (SEAM-4, SEAM-5): MR-a's field and
    label column re-seated in the present columns. `sel` is the cursor when it
    names a member of `lane`, else None. The label column is ` `, the lead (`⟦`
    accent bold when `sel`, else a blank), `▎` in the project's hue, then
    `gantt_lane_label(…, p.label_w - 3)`, padded to `p.label_w`. The gutter is
    one blank (LLR-4651.8); the field is MR-a's `gantt_milestone_row`; the chip
    is the `sel` member's, else the first member in walk order with a due on or
    after today, else blanks. Every label is MR-a's (R-7): nothing here cuts,
    escapes or lays a title."""
    sel = cursor_id if any(t.id == cursor_id for t in lane) else None
    lead = c("⟦", "accent", bold=True) if sel else " "
    label = " " + lead + c("▎", p.hue) + gantt_lane_label(lane, sel, board, p.ax,
                                                           p.today, p.label_w - 3)
    cells = gantt_milestone_row(lane, sel, board, p.ax, p.today)
    on = next((t for t in lane if t.id == sel), None) if sel else None
    if on is None:
        on = next((t for t in lane
                   if (d := parse_iso(t.due_date)) and d >= p.today), None)
    chip = (" " + _present_chip(None, on.due_date, p.today, p.chip_w)) if on else (" " * (p.chip_w + 1))
    return _pad(_pad(label, p.label_w) + " " + _present_field(cells, p.ax) + chip, p.width)


def _present_task_row(task: Task, board: Board, p: _PresentGeo, cursor: bool = False) -> str:
    """One field row for a non-milestone task (A-2): its bar (`⟦━⟧` on the
    cursor), the dependency gutter and its start–end chip. A milestone is drawn
    only by `_present_lane_row`; both callers pass only non-milestones."""
    cells = _gantt_bar(task, board, p.ax, p.chain, 0)
    if cursor:
        lo = next((x for x, (g, _) in enumerate(cells) if g != " "), None)
        hi = next((x for x in range(len(cells) - 1, -1, -1) if cells[x][0] != " "), None)
        if lo is not None and hi is not None:
            for x in range(lo, hi + 1):          # the echo `⟦━⟧`: heavy fill in focus
                cells[x] = ("━", "accent")
            cells[lo] = ("⟦", "accent")
            cells[hi] = ("⟧", "accent")
    label = "  " + c("▎", p.hue) + " " + _present_title(task, p.label_w - 4)
    gut = gantt_dep_mark(task, board, p.chain)
    chip = " " + _present_chip(task.start_date, task.due_date, p.today, p.chip_w)
    return _pad(label + gut + _present_field(cells, p.ax) + chip, p.width)


def _present_ruler(proj: Project, board: Board, p: _PresentGeo,
                   cursor: Task | None) -> list[str]:
    """The gantt view's two ruler rows re-seated in the present columns (label |
    gutter | field | space + chip blank): the month row with the project's due
    `◆` and `today <Wkd> <Mon D>` in the label; the tick row with the cursor
    task's exact dates (`gantt_echo`), labelled by `_gantt_tick_label` — the
    gantt view's rule: `selected task ▸`, the echo's own text when it did not
    fit, `selected: no dates`, blank with no cursor. No weekend shading: the
    present field has none."""
    ax, today = p.ax, p.today
    marks: dict[int, tuple[str, str]] = {}
    if (pd := parse_iso(proj.due_date)) and 0 <= ax.cell(pd) < ax.w:
        marks[ax.cell(pd)] = ("◆", proj.color)
    echo = gantt_echo(cursor, board, ax, today) if cursor is not None else None
    mcells = gantt_month_row(ax, today, marks)
    dcells, meta = gantt_day_row(ax, today, echo, shade_weekends=False)
    mlabel = c(fit(f"today {today:%a} {_md(today)}", p.label_w - 1, "right") + " ", "accent")
    dlabel = _gantt_tick_label(cursor, echo, meta, p.label_w)
    tail = " " * (p.chip_w + 1)
    rows = [_pad(_pad(mlabel, p.label_w) + " " + "".join(mcells) + tail, p.width),
            _pad(_pad(dlabel, p.label_w) + " " + "".join(dcells) + tail, p.width)]
    strip = legend_strip_project(board, proj, p.width)
    if strip:
        rows.append(strip)          # under the ruler
    return rows


def _present_brief(task: Task, p: _PresentGeo, cursor: bool, width: int) -> str:
    d = parse_iso(task.due_date)
    due_label, due_tone = _present_due(d, p.today, p.board, task)
    due_w = 11 if p.wide else 9
    due = c(fit(due_label, due_w, "right"), due_tone)
    max_title = width - 6 - due_w
    tone = "accent" if cursor else "bright"
    txt = clip(task.title, max_title)
    gap = max_title - vis(txt)
    open_, close = (c("⟦", "accent", bold=True), c("⟧", "accent", bold=True)) if cursor else (" ", " ")
    return _pad("  " + open_ + c(_literal(txt), tone, bold=True) + close + " " * gap
                + "  " + due, width)


def _present_counts(open_t: list[Task], tasks: list[Task], today: date) -> tuple[int, int, int]:
    late = sum(1 for t in open_t if (d := parse_iso(t.due_date)) and d < today)
    return late, len(open_t), len(tasks) - len(open_t)


def _present_finish(lines: list[str], height: int, width: int) -> Text:
    if len(lines) > height:
        over = len(lines) - height
        lines = lines[:height - 1]
        lines.append(_pad(c(escape(fit(f"  +{over} more rows not shown", width)), "dim"), width))
    lines = list(lines)
    if len(lines) < height:
        lines += [" " * width] * (height - len(lines))
    for ln in lines:
        assert vis(_strip(ln)) == width, (vis(_strip(ln)), width, _strip(ln))
    return to_text(lines, height, width)


def render_present(board: Board, project_id: str | None, cursor_id: str | None,
                   today: date, width: int, height: int, view: str = "gantt",
                   scroll: int = 0, entries: bool = True) -> Text:
    """The presentation frame in one of its two views (`PRESENT_VIEWS`); the
    header names the view in a quiet word. Both draw the date ruler and the
    project's gantt field with start–end chips, and only the shown open tasks.
    `gantt`: the brief one-liners below, a `⟦━⟧` cursor across them, the cursor
    task's note in the rows left under them (3 at least; batch
    2026-10-18-batch-03), its line breaks and list items kept, a cut declared.
    `split` (the prototype's D2 · stacked): below the field every shown open
    task gets a block — a heading and its whole note when they fit, else a fair
    share (`present_alloc`), each cut declared — two columns from 100 wide, one
    below; `scroll` scrolls the notes (`_present_stack`). Byte-faithful to the
    PRES-V3 oracle frames (batch 2026-10-18-batch-01) at 118x30 and 80x24, and,
    for a cursor note longer than 3 rows, to the PRES-V4 gantt-notes frames
    (batch 2026-10-18-batch-03); the quiet marks (the view word, the cut and
    edge marks) are `reached`.
    Below `PRESENT_MIN_WIDTH` no view fits: one `mut` line, the longest rung of
    `PRESENT_NARROW` that fits, whatever the view, cursor or scroll.
    `entries` (the presentation's `e`/`E` state, batch 2026-12-17-batch-03):
    while True and the project has entries, the LOG block
    (`present_entries_block`) sits under the `─` separator; False, or no entry,
    leaves the frame byte-identical (LLR-5735.1, LLR-5736.1)."""
    if width < PRESENT_MIN_WIDTH:
        msg = next((m for m in PRESENT_NARROW if vis(m) <= width), PRESENT_NARROW[-1])
        return to_text([_pad(c(escape(fit(msg, width)), "mut"), width)], height, width)
    proj = board.project_by_id(project_id)
    if proj is None:
        projects = board.visible_projects(False)
        if not projects:
            return to_text([_pad(c(escape("no project to present"), "dim"), width)], height, width)
        proj = projects[0]
    open_t, tasks = present_tasks_m(board, project_id)
    late, open_n, done = _present_counts(open_t, tasks, today)
    wide = width >= 100
    label_w, chip_w, field_w = _present_cols(width, wide)
    ax = _present_axis(board, proj, open_t, field_w, today)
    chain = set(critical_chain(board)) if board.chain_shown() else set()
    p = _PresentGeo(width, label_w, chip_w, field_w, ax, chain, today, wide, proj.color,
                    board)

    stops = present_stop_order(open_t)
    lane = tuple(t for t in stops if t.milestone)
    if open_t:
        wanted = board.task_by_id(cursor_id)
        cursor = wanted if wanted in open_t else stops[0]
    else:
        cursor = None

    title = (c("◆ PRESENT", "bright", bold=True) + c(" · ", "dim")
             + c(escape(proj.name), proj.color, bold=True) + c(f"  {escape(view)}", "reached"))
    right = c(f"{open_n} open", "mut") + c(" · ", "dim") \
        + (c(f"▲{late} past due", "over", bold=True) if late else c(f"{done} done", "done"))
    lines = [header(title, right, width)]

    lines += _present_ruler(proj, board, p, cursor)
    lines.append(_present_span_row(proj, board, p))
    if lane:
        lines.append(_present_lane_row(lane, cursor.id if cursor is not None else None, board, p))
    for t in stops[len(lane):]:
        lines.append(_present_task_row(t, board, p, cursor=cursor is not None and t.id == cursor.id))
    lines.append(_pad(c("─" * width, "frame"), width))
    if entries:
        lines += present_entries_block(board, (proj.id,), today, width)

    if view == "split" and stops:
        room = max(0, height - len(lines))
        half = (len(stops) + 1) // 2 if wide else len(stops)
        cw = (width - 2 - 3) // 2 if wide else width - 2
        cols = [_present_column(ts, cursor, room, cw, board.people)
                for ts in (stops[:half], stops[half:])]
        whole = not any(col.note_scrolls() for col in cols)
        marks = mention_marks(board.people)
        a, b = (_present_stack(col, room, cw, proj.color, today, scroll, whole,
                               board, marks)
                for col in cols)
        if wide:
            lines += [_pad(" " + a[y] + c(" │ ", "frame") + b[y], width) for y in range(room)]
        else:
            lines += [_pad(" " + r, width) for r in a]
        return _present_finish(lines, height, width)

    room = max(3, height - len(lines) - len(open_t))     # the free rows under the briefs, 3 at least
    for t in stops:
        on = cursor is not None and t.id == cursor.id
        lines.append(_present_brief(t, p, on, width))
        if on:
            rows = present_note_lines(t.notes, width - 6, board.people)
            lines += [_pad("  " + c("· ", "dim") + r, width)
                      for r in _present_cut(rows, room, width - 6, mention_marks(board.people))]
    return _present_finish(lines, height, width)


def present_deck_boards(lane: tuple[str | None, str, str, Board],
                        project_id: str | None) -> list[tuple[str | None, str, str, Board]]:
    """The `x` export's scope: the presented board as a shallow proxy holding
    exactly what the presentation does not hide. Views 1/2 hold the presented
    project — whatever its own `show_in_present` — resolved exactly as
    `render_present` does; view 3 (`project_id` None) holds every shown
    project in `present_order`. The held tasks are the shown ones
    (`present_tasks_m`, open and done, folds never read) as per-task shallow
    copies in board order with their `urls` rebound to [] — the source board's
    projects, tasks and URLs are never touched, and the proxy reaches only
    `report_html.extract`, never `save` or a cache. In a lens (`origin` is
    read per project), the scope is split into one lane per origin board in
    first-appearance presentation order, each lane named by its origin board
    and holding only its own in-scope projects and their shown tasks
    (LLR-5636.1–.5, LLR-5637.1)."""
    bid, name, colour, board = lane
    if project_id is None:
        scope = [p for p in present_order(board) if p.show_in_present]
    else:
        p = board.project_by_id(project_id)
        if p is None:                       # `render_present`'s first-visible fallback
            visible = board.visible_projects(False)
            p = visible[0] if visible else None
        scope = [] if p is None else [p]
    pairs = [(p, origin(board, p)) for p in scope]
    if any(o is not None for _, o in pairs):
        order: list = []
        by: dict = {}
        for p, o in pairs:
            if o is None:
                continue
            if o.board_id not in by:
                by[o.board_id] = {"name": _board_name(o.board_name),
                                  "colour": o.board_colour,
                                  "projects": []}
                order.append(o.board_id)
            by[o.board_id]["projects"].append(p)
        pos = {t.id: i for i, t in enumerate(board.tasks)}
        out = []
        for key in order:
            info = by[key]
            proxy = copy.copy(board)
            proxy.projects = list(info["projects"])
            held: list[Task] = []
            for p in proxy.projects:
                for t in present_tasks_m(board, p.id)[1]:
                    t2 = copy.copy(t)
                    t2.urls = []            # a copy's list: the board's own URLs stay
                    held.append(t2)
            proxy.tasks = sorted(held, key=lambda t: pos[t.id])
            out.append((key, info["name"], info["colour"], proxy))
        return out
    proxy = copy.copy(board)
    proxy.projects = scope
    pos = {t.id: i for i, t in enumerate(board.tasks)}
    held: list[Task] = []
    for p in proxy.projects:
        for t in present_tasks_m(board, p.id)[1]:
            t2 = copy.copy(t)
            t2.urls = []                    # a copy's list: the board's own URLs stay
            held.append(t2)
    proxy.tasks = sorted(held, key=lambda t: pos[t.id])
    return [(bid, name, colour, proxy)]


def present_name(project_name: str | None, today: date) -> str:
    """The `x` export's file name in the board's `reports/` folder (rulings 9
    and 21/F-11): `present-<project slug>-<date>.html`, `project` when the
    slug is empty; view 3 (`None`) is the collision-free
    `present-<date>.html`. Never the `deck-…`/`workspace-…` names, so `x`
    never overwrites `H`'s files."""
    from .report_html import slug          # function-local: the module level is circular
    if project_name is None:
        return f"present-{today.isoformat()}.html"
    return f"present-{slug(project_name) or 'project'}-{today.isoformat()}.html"


# --------------------------------------------------------------------------- #
# Present view 3 `all` (batch 2026-10-19-batch-01): every shown project on one
# ruler beside a curate rail — variant C of the present-portfolio round
# (`prototypes/present_portfolio/portfolio_proto.py`, its A/C path, moved here).
# S1: every board-file string is escaped and clipped before it enters markup;
# every row is exactly its width.
# --------------------------------------------------------------------------- #
PRESENT_SCREEN_VIEWS = PRESENT_VIEWS + ("all",)
PRESENT_RAIL_MIN = 100     # below it view 3 draws no rail (the round's 80 columns cut names to 10 cells)
PRESENT_RAIL_W = 24


class PresentAll(NamedTuple):
    frame: Text            # what the screen paints
    timeline: Text         # the frame without the rail
    timeline_w: int
    stops: list            # the timeline's drawn rows, ("proj" | "task", id), screen order
    rail_stops: list       # every visible project on the rail; empty without a rail
    cursor: tuple | None   # the cursor as drawn on the timeline


def _all_plan(board: Board) -> list[tuple[Project, list[Task]]]:
    """(project, its shown open tasks in stop order) for every shown project,
    in presentation order."""
    return [(p, present_stop_order(present_tasks_m(board, p.id)[0]))
            for p in present_order(board) if p.show_in_present]


def _all_late(tasks: list[Task], today: date) -> int:
    return sum(1 for t in tasks if (d := parse_iso(t.due_date)) and d < today)


def _all_axis(plan, field_w: int, today: date) -> GanttAxis:
    """`gantt_window`'s rule over the shown projects' open work."""
    open_t = [t for _, ts in plan for t in ts]
    dues = [d for t in open_t if (d := parse_iso(t.due_date))]
    starts = [d for t in open_t if (d := parse_iso(t.start_date))]
    pdues = [d for p, ts in plan if ts and (d := parse_iso(p.due_date))]
    m = timedelta(days=GANTT_MARGIN)
    lo = min(dues + [today]) - m
    hi = max(dues + pdues + [today]) + m
    return gantt_axis(field_w, today, lo, hi, min(starts + [lo]))


def _all_label(p: Project, ts: list[Task], g: _PresentGeo, on: bool, caret: str,
               *, lens_board: Board | None = None) -> str:
    """`▾ ■ Name   5 open ▲2 in 18d` — the bits the label has room for, shed
    countdown first, then the open count; the late count is kept longest. In a
    lens, a `▌` board mark precedes the shipped label, which runs in one fewer
    cell (LLR-5633.1, LLR-5633.2)."""
    if lens_board is not None:
        o = origin(lens_board, p)
        if o is not None:
            return _origin_mark(o) + _all_label(
                p, ts, g._replace(label_w=g.label_w - 1), on, caret)
    late = _all_late(ts, g.today)
    due, dtone = _present_due(parse_iso(p.due_date), g.today, g.board,
                              project_id=p.id)
    bits = [(f"{len(ts)} open" if g.wide else f"{len(ts)}", "mut", 1)]
    if late:
        bits.append((f"▲{late}", "over", 2))
    if g.wide:
        bits.append((due, dtone, 0))
    want = min(vis(p.name), 16)                     # the name keeps 16 cells first
    while bits and g.label_w - 4 - vis(" ".join(b[0] for b in bits)) - 2 < want:
        bits.remove(min(bits, key=lambda b: b[2]))
    plain = " ".join(b[0] for b in bits)
    name_w = g.label_w - 4 - vis(plain) - (2 if bits else 1)
    head = (c("⟦", "accent", bold=True) if on else c(caret, p.color)) + " " + c("■", p.color) + " "
    body = c(escape(fit(p.name, max(0, name_w))), "accent" if on else p.color, bold=True)
    tail = (" " + " ".join(c(t, k) for t, k, _ in bits)) if bits else ""
    return _pad(head + body + tail, g.label_w)


def _all_echo_span(cells: list[tuple[str, str]], on: bool) -> list[tuple[str, str]]:
    if not on:
        return cells
    xs = [x for x, (gl, _) in enumerate(cells) if gl != " "]
    if not xs:
        return cells
    out = list(cells)
    for x in range(xs[0], xs[-1] + 1):
        out[x] = ("━", "accent")
    out[xs[0]], out[xs[-1]] = ("⟦", "accent"), ("⟧", "accent")
    return out


def _all_head_row(board: Board, p: Project, ts: list[Task], g: _PresentGeo, on: bool,
                  folded: bool) -> str:
    cells = _all_echo_span(_gantt_span(p, g.ax, board.project_progress(p.id), 0), on)
    chip = " " + _present_chip(p.start_date, p.due_date, g.today, g.chip_w)
    return _pad(_all_label(p, ts, g, on, "▸" if folded else "▾", lens_board=board)
                + " " + _present_field(cells, g.ax) + chip, g.width)


def _all_ruler(board: Board, g: _PresentGeo, kind: str | None, obj, proj) -> list[str]:
    """The present ruler for the portfolio: the month row marks the cursor's
    project due `◆`; the tick row echoes the cursor's exact dates — a task's
    (`_gantt_tick_label`), or on a header its project's span (`project span ▸`)."""
    ax, today = g.ax, g.today
    marks: dict[int, tuple[str, str]] = {}
    if proj is not None and (pd := parse_iso(proj.due_date)) and 0 <= ax.cell(pd) < ax.w:
        marks[ax.cell(pd)] = ("◆", proj.color)
    if kind == "task":
        echo = gantt_echo(obj, board, ax, today)
    elif kind == "proj":
        span = Task(title="", start_date=obj.start_date, due_date=obj.due_date)
        echo = gantt_echo(span, board, ax, today)
    else:
        echo = None
    mcells = gantt_month_row(ax, today, marks)
    dcells, meta = gantt_day_row(ax, today, echo, shade_weekends=False)
    mlabel = c(fit(f"today {today:%a} {_md(today)}", g.label_w - 1, "right") + " ", "accent")
    if kind == "task":
        dlabel = _gantt_tick_label(obj, echo, meta, g.label_w)
    elif kind == "proj":
        txt = (meta["echo_label"] or "project span") + " ▸" if echo else "project: no dates"
        dlabel = c(fit(txt, g.label_w - 1, "right") + " ", echo[1] if echo else "dim",
                   bold=echo is not None)
    else:
        dlabel = ""
    tail = " " * (g.chip_w + 1)
    return [_pad(_pad(mlabel, g.label_w) + " " + "".join(mcells) + tail, g.width),
            _pad(_pad(dlabel, g.label_w) + " " + "".join(dcells) + tail, g.width)]


def _all_layout(plan, cur_pid: str | None, folded, room: int, entries_rows: int = 0):
    """Which projects draw their tasks, whether a blank row parts them, and the
    timeline's stops in screen order. An unfolded project costs one head, one
    milestone row when it has a milestone, and one row per non-milestone; each
    milestone stop maps to the one milestone-row line, each task to its own.
    Folded by hand stays folded; while the rows overflow, the projects furthest
    from the cursor's fold to their header (the cursor's own never).
    `entries_rows` (the LOG block under the projects) is taken off the room
    first; the stops never hold an entry (LLR-5735.2, LLR-5736.2)."""
    room -= entries_rows
    open_ = {p.id: p.id not in folded for p, _ in plan}
    ci = next((i for i, (p, _) in enumerate(plan) if p.id == cur_pid), 0)

    def cost(p, ts) -> int:
        if not open_[p.id]:
            return 1
        return 1 + (1 if any(t.milestone for t in ts) else 0) + sum(1 for t in ts if not t.milestone)

    def need(gap: bool) -> int:
        return sum(cost(p, ts) for p, ts in plan) + (len(plan) - 1 if gap else 0)

    for i in sorted(range(len(plan)), key=lambda i: (-abs(i - ci), -i)):
        if need(False) <= room:
            break
        p, ts = plan[i]
        if p.id != cur_pid and open_[p.id] and ts:
            open_[p.id] = False
    gap = need(True) <= room
    stops, rows, y = [], {}, 3        # each stop and its row under the header and ruler
    for i, (p, ts) in enumerate(plan):
        y += 1 if gap and i else 0
        ms = [t for t in ts if t.milestone]
        tasks = [t for t in ts if not t.milestone]
        stops.append(("proj", p.id))
        rows[("proj", p.id)], y = y, y + 1
        if open_[p.id]:
            if ms:
                for m in ms:
                    stops.append(("task", m.id))
                    rows[("task", m.id)] = y
                y += 1
            for t in tasks:
                stops.append(("task", t.id))
                rows[("task", t.id)], y = y, y + 1
    return open_, gap, stops, rows


def _all_resolve(board: Board, cur):
    """A cursor key -> (kind, object, its project), or (None, None, None)."""
    if cur is None:
        return None, None, None
    kind, oid = cur
    if kind == "proj":
        p = board.project_by_id(oid)
        return ("proj", p, p) if p else (None, None, None)
    t = board.task_by_id(oid)
    return ("task", t, board.project_by_id(t.project_id)) if t else (None, None, None)


def _all_fit(lines: list[str], height: int, width: int) -> list[str]:
    """`_present_finish`'s overflow rule, kept as rows (for the rail join)."""
    if len(lines) > height:
        over = len(lines) - height
        lines = lines[:height - 1] + [
            _pad(c(escape(fit(f"  +{over} more rows not shown", width)), "dim"), width)]
    return lines + [" " * width] * (height - len(lines))


def _all_timeline(board: Board, width: int, height: int, today: date, cur, folded,
                  rail_focus: bool, entries: bool = True):
    """The cursor's project anchors the layout — batch 2026-10-20-batch-03.
    With `entries`, the LOG block over every shown project (presentation order,
    each row naming its project) follows the last project row inside `width`;
    its rows are reserved in the layout, and where even the folded projects
    leave less room the block elides its own rows (LLR-5735.2, E3-G4-9)."""
    plan = _all_plan(board)
    pids = tuple(p.id for p, _ in plan)
    block = present_entries_block(board, pids, today, width, project_suffix=True) if entries else []
    wide = width >= 100
    label_w, chip_w, field_w = _present_cols(width, wide)
    ax = _all_axis(plan, field_w, today)
    g = _PresentGeo(width, label_w, chip_w, field_w, ax,
                    set(critical_chain(board)) if board.chain_shown() else set(), today,
                    wide, "dim", board)
    _, _, cur_proj = _all_resolve(board, cur)
    around = cur_proj.id if cur_proj else None
    open_, gap, stops, rows = _all_layout(plan, around, folded, height - 3, len(block))
    if rows and max(rows.values()) >= height:   # the overflow row takes the last row:
        stops = [s for s in stops if rows[s] < height - 1]   # what it covers is no stop
    if cur not in stops:
        if rail_focus:                 # the rail's cursor on a hidden project: none here
            cur = None
        elif cur_proj is not None and ("proj", cur_proj.id) in stops:
            cur = ("proj", cur_proj.id)   # a task folded away or cut: its project's header
        elif cur in rows and stops:
            cur = stops[-1]               # cut by the overflow row: the last drawn stop
        else:
            cur = stops[0] if stops else None
    kind, obj, proj = _all_resolve(board, cur)
    open_t = [t for _, ts in plan for t in ts]
    late = _all_late(open_t, today)
    title = (c("◆ PRESENT", "bright", bold=True) + c(" · ", "dim")
             + c(f"{len(plan)} projects", "bright", bold=True) + c("  all", "reached"))
    right = c(f"{len(open_t)} open", "mut") + c(" · ", "dim") + (
        c(f"▲{late} past due", "over", bold=True) if late else c("nothing past due", "dim"))
    lines = [header(title, right, width)] + _all_ruler(board, g, kind, obj, proj)
    for i, (p, ts) in enumerate(plan):
        if gap and i:
            lines.append(" " * width)
        lines.append(_all_head_row(board, p, ts, g, cur == ("proj", p.id), not open_[p.id]))
        if open_[p.id]:
            pg = g._replace(hue=p.color)
            lane = tuple(t for t in ts if t.milestone)
            if lane:
                sel = cur[1] if cur is not None and cur[0] == "task" else None
                lines.append(_present_lane_row(lane, sel, board, pg))
            for t in (t for t in ts if not t.milestone):
                lines.append(_present_task_row(t, board, pg, cursor=cur == ("task", t.id)))
    if block and len(lines) + len(block) > height:
        block = present_entries_block(board, pids, today, width, project_suffix=True,
                                      max_lines=height - len(lines))
    return _all_fit(lines + block, height, width), stops, cur


def _all_rail(board: Board, height: int, cur_pid: str | None, focus: bool) -> list[str]:
    rw = PRESENT_RAIL_W
    ps = present_order(board)
    lines = [_pad(c("PROJECTS", "hd", bold=True), rw), " " * rw, " " * rw]
    for i, p in enumerate(ps):
        on = p.id == cur_pid
        mark = c("●", p.color) if p.show_in_present else c("○", "dim")
        num = c(f"{i + 1:>2}", "accent" if on else "dim")
        lead = (c("▶", "accent", bold=True) if focus else c("›", "accent")) if on else " "
        tone = "accent" if on else ("ink" if p.show_in_present else "dim")
        name = c(escape(fit(p.name, rw - 8)), tone, bold=on)
        lines.append(_pad(lead + num + " " + mark + " " + name, rw))
    hidden_p = sum(1 for p in ps if not p.show_in_present)
    hidden_t = sum(len(present_hidden(board, p.id)) for p in ps)
    lines.append(" " * rw)
    lines.append(_pad(c(fit(f" {len(ps) - hidden_p} shown · {hidden_p} hidden", rw), "mut"), rw))
    if hidden_t:
        lines.append(_pad(c(fit(f" {hidden_t} task{'s' if hidden_t > 1 else ''} hidden", rw),
                            "dim"), rw))
    return _all_fit(lines, height, rw)


def render_present_all(board: Board, cursor, today: date, width: int, height: int,
                       folded=frozenset(), rail_focus: bool = False,
                       entries: bool = True) -> PresentAll:
    """Present view 3 `all`: the header, the ruler fitted to the shown projects'
    open work, and per shown project in `present_order` a header row and its
    shown open tasks (folded by hand, or — when the rows do not fit — the
    projects furthest from the cursor's). From `PRESENT_RAIL_MIN` columns a
    `PRESENT_RAIL_W`-cell rail and a `│` at the left list every visible project
    (`●` shown, `○` hidden); `rail_focus` puts the cursor there. Below
    `PRESENT_MIN_WIDTH` the narrow frame of `render_present`. `entries` (the
    presentation's `e`/`E` state): the LOG block under the timeline's projects
    (`_all_timeline`); False leaves the shipped frame (LLR-5735.2, LLR-5736.1)."""
    if width < PRESENT_MIN_WIDTH:
        narrow = render_present(board, None, None, today, width, height)
        return PresentAll(narrow, narrow, width, [], [], None)
    if width < PRESENT_RAIL_MIN:
        lines, stops, drawn = _all_timeline(board, width, height, today, cursor, folded, False,
                                            entries)
        text = _present_finish(lines, height, width)
        return PresentAll(text, text, width, stops, [], drawn)
    tw = width - PRESENT_RAIL_W - 1
    lines, stops, drawn = _all_timeline(board, tw, height, today, cursor, folded, rail_focus,
                                        entries)
    _, _, proj = _all_resolve(board, cursor)
    rail = _all_rail(board, height, proj.id if proj else None, rail_focus)
    joined = [rail[y] + c("│", "frame") + lines[y] for y in range(height)]
    return PresentAll(_present_finish(joined, height, width), _present_finish(lines, height, tw),
                      tw, stops, [("proj", p.id) for p in present_order(board)], drawn)


def present_hidden_rows(board: Board, project_id: str | None,
                        all_view: bool) -> list[tuple[str, str, int]]:
    """What `u` lists, as `(kind, id, depth)`: in views 1/2 the project's hidden
    tasks; in view 3, per project of `present_order` that is hidden or holds
    hidden tasks, the project, then its hidden tasks (batch 2026-10-19-batch-01)."""
    if not all_view:
        return [("task", t.id, 0) for t in present_hidden(board, project_id)]
    rows: list[tuple[str, str, int]] = []
    for p in present_order(board):
        tasks = present_hidden(board, p.id)
        if not p.show_in_present or tasks:
            rows.append(("proj", p.id, 0))
            rows += [("task", t.id, 1) for t in tasks]
    return rows


# ---------------------------------------------------------------------------
# dispatcher
# ---------------------------------------------------------------------------
RENDERERS = {
    "swimlanes": render_swimlanes,
    "agenda": render_agenda,
    "gantt": render_gantt,
    "kanban": render_kanban,
    "focus": render_focus,
    "flow": render_flow,
    "standup": render_standup,
    "people": render_people,
    "chainmap": render_chainmap,
}


# ---------------------------------------------------------------------------
# the home: one card per board (batch 2026-10-20-batch-01, HLR-2204) — variant C
# of the multi-board round. Pure renders of a card's body; the screen (its
# borders, titles and the grid) is `app.BoardsHome`.
# ---------------------------------------------------------------------------
HOME_KEYS = (("←→↑↓", "move"), ("↵", "open"), ("n", "new"), ("e", "name/colour"),
             ("x", "archive"), ("A", "all boards"), ("esc", "back"), ("q", "quit"))


# ---------------------------------------------------------------------------
# the agenda of every board (batch 2026-10-20-batch-03, the round's item 1, variant C:
# `prototypes/backlog_round/proto.py` `AgendaRuler`, made pure). The screen is
# `app.AllBoardsAgenda`; it passes plain lanes — no registry type reaches `views`.
# ---------------------------------------------------------------------------
class AgendaItem(NamedTuple):
    bucket: object          # "late" or the due date
    lane: int               # the lane's index
    board_name: str
    colour: str
    task: Task
    project: str
    due: date
    board: Board | None = None    # the lane's board: a milestone's mark reads it


def _week_end(today: date) -> date:
    return today + timedelta(days=6 - today.weekday())


def agenda_buckets(today: date) -> list[tuple[object, str]]:
    """`LATE`, `TODAY`, then each later day to Sunday (`Wed 21`; never `%-d`)."""
    days = [today + timedelta(days=k) for k in range((_week_end(today) - today).days + 1)]
    return [("late", "LATE")] + [(d, "TODAY" if d == today else f"{d:%a} {d.day}")
                                 for d in days]


def all_agenda(lanes, today: date) -> list[AgendaItem]:
    """Every open task with a due date on or before Sunday, of every lane's board
    (`lanes = [(name, colour, board | None, state)]`), late before today, ordered by
    due date, then lane, then the board's own order."""
    out = []
    end = _week_end(today)
    for li, (name, colour, board, _state) in enumerate(lanes):
        if board is None:
            continue
        names = {p.id: p.name for p in board.projects}
        for t in board.tasks:
            d = parse_iso(t.due_date)
            if d is None or d > end or not is_open(board, t):
                continue
            out.append(AgendaItem("late" if d < today else d, li, name, colour, t,
                                  names.get(t.project_id, ""), d, board))
    return sorted(out, key=lambda x: (x.due, x.lane))     # stable: board order kept


def _agenda_when(d: date, today: date, board: Board, task: Task) -> tuple[str, str]:
    if d < today:
        n = -counter_days(today, d, board, task)
        return f"▲{n}{_counter_unit(board)}", HEX["over"]
    if d == today:
        return "today", HEX["soon"]
    return f"{d:%a} {d.day}", HEX["hd"]


def _agenda_head(lanes, items, today: date, inner: int) -> Text:
    n = {"late": sum(1 for x in items if x.bucket == "late"),
         "today": sum(1 for x in items if x.bucket == today)}
    n["week"] = len(items) - n["late"] - n["today"]
    boards = len(lanes)
    t = Text(no_wrap=True)
    left = "◆ ALL BOARDS"
    sub = f"  {boards} board{'' if boards == 1 else 's'} · read-only"
    right = f"▲{n['late']} late · {n['today']} today · {n['week']} to Sun {_week_end(today).day}"
    t.append(left, style=f"bold {HEX['bright']}")
    t.append(sub, style=HEX["mut"])
    t.append(" " * max(1, inner - len(left) - len(sub) - len(right)))
    t.append(right, style=HEX["dim"])
    t.truncate(inner)
    t.pad_right(inner - t.cell_len)
    return t


def _agenda_row(it: AgendaItem, on: bool, inner: int, today: date) -> Text:
    bw = 12 if inner >= 100 else 10
    pw = 22 if inner >= 100 else 0
    hexc = board_hex(it.colour)
    r = Text(no_wrap=True)
    r.append("▶ " if on else "  ", style=HEX["accent"])
    r.append("▌", style=hexc)
    r.append(fit(it.board_name, bw), style=hexc)
    r.append(" ")
    if pw:
        r.append(fit(it.project, pw), style=HEX["dim"])
        r.append(" ")
    wl, wc = _agenda_when(it.due, today, it.board, it.task)
    tw = max(1, inner - 3 - bw - 1 - (pw + 1 if pw else 0) - 8)
    if it.task.milestone:
        glyph, style, _chip = milestone_mark(it.task, it.board, today)
        r.append(f"{glyph} ", style=HEX[style])   # the mark before the title; the
        tw = max(1, tw - 2)                       # title gives up its two cells
    r.append(fit(it.task.title, tw), style=f"bold {HEX['bright']}" if on else HEX["ink"])
    r.append(f"{wl:>8}", style=wc)
    r.truncate(inner)
    r.pad_right(inner - r.cell_len)
    if on:
        r.stylize("on #1d2a3a")
    return r


def render_all_agenda(lanes, items, day: int, row: int, today: date, width: int,
                      height: int) -> Text:
    """The agenda's rows (without its key row), each exactly `width` cells: the head,
    the bucket row (the chosen one `▼` and shaded), a lane per board (`●` per due,
    `·` none; a board with a `state` dimmed, its state shown from 100 cells), a rule,
    the chosen bucket's head and its tasks scrolled to keep `row` on screen. Every
    board string is a plain Text piece cut with `fit`, never markup."""
    inner = max(1, width)
    bks = agenda_buckets(today)
    day = max(0, min(len(bks) - 1, day))
    lw = 12 if inner >= 100 else 10
    cw = max(3, min(13, (inner - lw) // len(bks)))
    rows = [_agenda_head(lanes, items, today, inner), Text(" " * inner)]
    r = Text(" " * lw, no_wrap=True)
    for i, (_k, lab) in enumerate(bks):
        on = i == day
        col = HEX["over"] if i == 0 else HEX["soon"] if i == 1 else HEX["hd"]
        r.append(fit(("▼ " if on else "  ") + lab, cw),
                 style=f"bold {col}" + (" on #16202c" if on else ""))
    rows.append(r)
    for li, (name, colour, _board, state) in enumerate(lanes):
        hexc = board_hex(colour)
        r = Text(no_wrap=True)
        r.append("▌", style=HEX["dim"] if state else hexc)
        r.append(fit(name, lw - 1), style=HEX["dim"] if state else f"bold {hexc}")
        if state and inner >= 100:
            r.append(fit(state, cw * len(bks)), style=HEX["dim"])
        else:
            for i, (key, _lab) in enumerate(bks):
                n = sum(1 for x in items if x.lane == li and x.bucket == key)
                bg = " on #16202c" if i == day else ""
                dots = ("●" * min(n, cw - 4) + ("+" if n > cw - 4 else "")) if n else "·"
                r.append("  ", style=bg.strip() or None)
                r.append(fit(dots, cw - 2), style=(hexc if n else HEX["frame"]) + bg)
        rows.append(r)
    rows.append(Text("─" * inner, style=HEX["frame"]))
    key, lab = bks[day]
    chosen = [x for x in items if x.bucket == key]
    n_b = len({x.lane for x in chosen})
    head = Text(no_wrap=True)
    col = HEX["over"] if day == 0 else HEX["soon"] if day == 1 else HEX["hd"]
    head.append(f"{lab.upper()} · {len(chosen)} due", style=f"bold {col}")
    head.append(f" across {n_b} board{'' if n_b == 1 else 's'}", style=HEX["mut"])
    rows.append(head)
    room = max(1, height - len(rows))
    row = max(0, min(row, len(chosen) - 1))
    start = max(0, min(row - room + 1, len(chosen) - room))
    for ri in range(start, min(len(chosen), start + room)):
        rows.append(_agenda_row(chosen[ri], ri == row, inner, today))
    if not chosen:
        rows.append(Text("  nothing due", style=HEX["dim"]))
    out = Text()
    for i, t in enumerate(rows[:max(1, height)]):
        t = t.copy()
        t.truncate(inner)
        t.pad_right(inner - t.cell_len)
        if i:
            out.append("\n")
        out.append_text(t)
    return out


def board_summary(board: Board, today: date) -> dict:
    """What a card counts: open, late, due this week (today to Sunday), the next
    open dues by date, how many fall due per day from today, the projects."""
    open_ = [t for t in board.tasks if is_open(board, t)]
    dues = [(d, t) for t in open_ if (d := parse_iso(t.due_date)) is not None]
    late = [x for x in dues if x[0] < today]
    upcoming = sorted([x for x in dues if x[0] >= today], key=lambda x: x[0])
    week_end = today + timedelta(days=6 - today.weekday())
    by_day: dict[int, int] = {}
    for d, _t in upcoming:
        by_day[(d - today).days] = by_day.get((d - today).days, 0) + 1
    return {"open": len(open_), "late": len(late),
            "week": sum(1 for d, _ in upcoming if d <= week_end),
            "next": upcoming, "by_day": by_day,
            "projects": [p for p in board.projects if not p.archived]}


def ago(iso: str | None, now: datetime) -> str:
    """`opened …` on a card: just now, minutes, hours, days — or never."""
    try:
        then = datetime.fromisoformat(iso) if isinstance(iso, str) else None
    except ValueError:
        then = None
    if then is None:
        return "never opened"
    if then.tzinfo is not None:      # a hand-edited "+00:00": read as local time (code review F1)
        then = then.replace(tzinfo=None)
    mins = int((now - then).total_seconds() // 60)
    if mins < 2:
        return "just now"
    if mins < 60:
        return f"{mins}m ago"
    if mins < 60 * 24:
        return f"{mins // 60}h ago"
    return f"{mins // (60 * 24)}d ago"


def due_strip(summary: dict, inner: int, colour: str, today: date) -> tuple[Text, Text]:
    """The late badge, then one or two cells per day from today (the widest
    window that fits), each day's height its count of open dues; and its axis:
    today's day number, then each Monday's."""
    late = summary["late"]
    badge = f"▲{late} " if late else "   "
    room = inner - len(badge) - 1
    for days, cw in ((28, 2), (21, 2), (14, 2), (28, 1), (21, 1), (14, 1), (7, 1)):
        if days * cw <= room:
            break
    bars, axis = Text(no_wrap=True), Text(no_wrap=True)
    bars.append(badge, style=f"bold {HEX['over']}" if late else HEX["dim"])
    axis.append(" " * len(badge))
    glyph = {0: "·", 1: "▃", 2: "▅", 3: "▇"}
    hexc = board_hex(colour)
    for i in range(days):
        d = today + timedelta(days=i)
        n = summary["by_day"].get(i, 0)
        style = HEX["dim"] if n == 0 else (HEX["soon"] if i == 0 else hexc)
        if n == 0 and d.weekday() >= 5:
            style = "#3a4350"
        bars.append(glyph.get(n, "█").ljust(cw) if n == 0 else glyph.get(n, "█") * cw,
                    style=style)
    row = [" "] * (days * cw)
    marks = [(0, str(today.day))] + [(i, str((today + timedelta(days=i)).day))
                                     for i in range(1, days)
                                     if (today + timedelta(days=i)).weekday() == 0]
    for i, lab in marks:
        for j, ch in enumerate(lab):
            if i * cw + j < len(row):
                row[i * cw + j] = ch
    text = "".join(row)
    first = len(str(today.day))
    axis.append(text[:first], style=f"bold {HEX['soon']}")
    axis.append(text[first:], style=HEX["dim"])
    return bars, axis


def home_card(summary: dict, colour: str, inner: int, n_next: int, show_projects: bool,
              today: date) -> Text:
    """A card's body: the counts row, the due strip and its axis, the next dues,
    and — with room — the projects. Names are appended as plain text."""
    t = Text()
    s = summary
    parts = [(f"{s['open']} open", f"bold {HEX['bright']}"),
             (f"▲{s['late']} late" if s["late"] else "0 late",
              f"bold {HEX['over']}" if s["late"] else HEX["dim"]),
             (f"{s['week']} due this week", HEX["hd"]),
             (f"{len(s['projects'])} projects", HEX["dim"])]
    if sum(len(a) + 5 for a, _ in parts) > inner:
        parts = parts[:3]
        parts[2] = (f"{s['week']} this week", HEX["hd"])
    for j, (a, st) in enumerate(parts):
        if j:
            t.append("  ·  " if inner > 50 else " · ", style=HEX["dim"])
        t.append(a, style=st)
    bars, axis = due_strip(s, inner, colour, today)
    t.append("\n")
    t.append_text(bars)
    t.append("\n")
    t.append_text(axis)
    for d, task in s["next"][:n_next]:
        t.append("\n")
        lab = "today" if d == today else f"{d:%b} {d.day}"
        t.append(f"{lab:>6}  ", style=HEX["soon"] if d == today else HEX["hd"])
        t.append(fit(task.title, inner - 8).rstrip(), style=HEX["mut"])
    if not s["next"]:
        t.append("\n")
        t.append("nothing due", style=HEX["dim"])
    if show_projects:
        line_ = Text()
        for p in s["projects"]:
            line_.append("■ ", style=HEX.get(p.color, HEX["violet"]))
            line_.append(p.name + "   ", style=HEX["mut"])
        line_.truncate(inner, overflow="ellipsis")
        t.append("\n")
        t.append_text(line_)
    return t


def home_missing(path: str, inner: int, why: str = "file missing") -> Text:
    """The card of a board whose file is not there (an unmounted drive, a deleted
    folder) or cannot be read: said, never drawn as an empty board (ux-reviewer
    UX-1; code review F6)."""
    t = Text(why, style=f"bold {HEX['over']}")
    t.append("\n")
    t.append(fit(path, inner).rstrip(), style=HEX["dim"])
    return t


def home_title(n: int, late: int, today: date, w: int) -> Text:
    title = Text(no_wrap=True)
    title.append("◆ TASKBOARD", style=f"bold {HEX['bright']}")
    title.append("  boards", style=HEX["mut"])
    right = f"{n} boards · ▲{late} late · {today:%a %d %b}"
    title.append(" " * max(1, w - 2 - title.cell_len - len(right)))
    title.append(right, style=HEX["dim"])
    return title


def home_keys(w: int) -> Text:
    """The home's key row; too narrow, the words go first, from the right, so every
    key stays (batch 2026-10-20-batch-03: `A all boards` joined it, as the multi-board round drew it)."""
    words = len(HOME_KEYS)
    while True:
        k = Text(no_wrap=True)
        for i, (key, lab) in enumerate(HOME_KEYS):
            k.append(key, style=f"b {HEX['bright']}")
            k.append(f" {lab}  " if i < words else "  ", style=HEX["mut"])
        if k.cell_len - 2 <= w - 2 or not words:
            break
        words -= 1
    k.rstrip()
    k.truncate(w - 2)
    return k


def render_view(mode, board, show_archived, selected_id, today=None,
                width=68, height=0, line_map=None, presentation="grouped", tick=0,
                kanban_sort="project", kanban_group="project",
                kanban_collapsed=False, kanban_focus=None,
                gantt_focus=None, gantt_previous=None, lanes_presentation="waves",
                focus_presentation="cards",
                gantt_presentation: str = "stages",
                search_query: str | None = None,
                team_state: TeamState | None = None,
                team_filter: str = "equipo",
                setup_state: dict | None = None,
                stage_sel: tuple | None = None,
                stage_rows: dict | None = None,
                hit_map: dict | None = None) -> Text:
    query = (search_query or "").strip()
    w = _clamp_width(width)
    bar_h = max(1, height - 2) if height else height
    if mode == "focus":
        return render_focus(board, show_archived, selected_id, today, width, height,
                            line_map, presentation=focus_presentation, hit_map=hit_map)
    if mode == "kanban":
        if query:
            fb = filtered_board(board, query, show_archived)
            total = len(kanban_work(board.visible_tasks(show_archived)))
            hits = len(kanban_work(fb.visible_tasks(show_archived)))
            text = render_kanban(fb, show_archived, selected_id, today, width, bar_h,
                                 line_map, presentation, sort=kanban_sort,
                                 group=kanban_group, collapsed=kanban_collapsed,
                                 focus=kanban_focus, hit_map=hit_map)
            if line_map is not None:
                for tid in list(line_map.keys()):
                    line_map[tid] += 2
            _shift_hit_map(hit_map, 2, min_y=1)
            return _apply_search_overlay(text, query, hits, total, w, board.people,
                                         board.marks)
        return render_kanban(board, show_archived, selected_id, today, width, height,
                             line_map, presentation, sort=kanban_sort,
                             group=kanban_group, collapsed=kanban_collapsed,
                             focus=kanban_focus, hit_map=hit_map)
    if mode == "gantt":
        scope = (None if gantt_presentation == "tasks"
                 else _stage_scope(board, gantt_focus, show_archived, today or date.today()))
        if scope is not None:
            text, rows = stage_gantt(board, scope, stage_sel, today or date.today(), width,
                                     bar_h if query else height, query or None, line_map,
                                     hit_map=hit_map)
            if query:
                fb = filtered_board(board, query, show_archived)
                total = len(board.visible_tasks(show_archived))
                hits = len(fb.visible_tasks(show_archived))
                if line_map is not None:
                    for tid in list(line_map.keys()):
                        line_map[tid] += 2
                rows = {i + 2: key for i, key in rows.items()}
                _shift_hit_map(hit_map, 2, min_y=1)
                text = _apply_search_overlay(text, query, hits, total, w, board.people,
                                             board.marks)
            if stage_rows is not None:
                stage_rows.update(rows)
            return text
        staged_hint = (gantt_presentation == "tasks"
                       and any(not p.archived and models.project_stages(p)
                               for p in board.projects))
        if query:
            fb = filtered_board(board, query, show_archived)
            total = len(board.visible_tasks(show_archived))
            hits = len(fb.visible_tasks(show_archived))
            text = render_gantt(fb, show_archived, selected_id, today, width, bar_h,
                                line_map, tick=tick, focus=gantt_focus,
                                previous=gantt_previous, staged_hint=staged_hint,
                                hit_map=hit_map)
            if line_map is not None:
                for tid in list(line_map.keys()):
                    line_map[tid] += 2
            _shift_hit_map(hit_map, 2, min_y=1)
            return _apply_search_overlay(text, query, hits, total, w, board.people,
                                         board.marks)
        return render_gantt(board, show_archived, selected_id, today, width, height,
                            line_map, tick=tick, focus=gantt_focus,
                            previous=gantt_previous, staged_hint=staged_hint,
                            hit_map=hit_map)
    if mode == "swimlanes":
        return render_swimlanes(board, show_archived, selected_id, today, width,
                                height, line_map, tick=tick,
                                presentation=lanes_presentation, hit_map=hit_map)
    if mode == "chainmap":
        return render_chainmap(board, show_archived, selected_id, today, width,
                               height, line_map, hit_map=hit_map)
    if mode == "flow":
        return render_flow(board, show_archived, selected_id, today, width, height,
                           line_map)
    if mode == "standup":
        return render_standup(board, show_archived, selected_id, today, width, height,
                              line_map, team_state=team_state, team_filter=team_filter)
    if mode == "people":
        return render_people(board, show_archived, selected_id, today, width, height,
                             line_map, team_state=team_state, team_filter=team_filter)
    if mode == "setup":
        return render_setup(setup_state, board, width=width, height=height,
                            team_state=team_state, hit_map=hit_map)
    lm = line_map if line_map is not None else ({} if hit_map is not None else None)
    fn = RENDERERS.get(mode, render_swimlanes)
    text = fn(board, show_archived, selected_id, today, width, height, lm)
    if hit_map is not None and lm is not None:
        for tid, y_row in lm.items():
            _add_hit(hit_map, y_row, 0, w, "task", tid)
    return text


# ---------------------------------------------------------------------------
# navigation model — the ON-SCREEN order of each view, so cursor moves follow
# what the user sees (never board/data order). Returns a list of columns; each
# column is an ordered list of task-ids. Linear views return a single column.
# ---------------------------------------------------------------------------
def _is_dated(task: Task) -> bool:
    return (parse_iso(task.start_date) or parse_iso(task.due_date)) is not None


def swimlane_plan(board, show_archived, today: date, width: int,
                  height: int) -> tuple[list[LaneFacts], FieldGeo, int, int, int]:
    """(lanes ranked, geometry, titles, lead rows, wave rows) — the single answer
    both the renderer and navigation work from. The allocator spends the space
    it is actually given, so the answer depends on BOTH dimensions; asking it
    twice with different numbers is how a cursor ends up on an undrawn task.

    THE ROW COST MODEL, in one place, because it was derived three times and
    disagreed with itself each time:

        PANEL (h rows)                 BODY
          1  header                      lead    = prof + 2   [only when active]
          B  body                        stack_i = wrows + min(titles, nameable_i)
          A  absence line, A in {0,1}    rest    = n_rest
          1  axis
          0  close -- `bottom()` returns "", the view being frameless

        room = h - 2 - 2*[active]      need = prof + sum(...) + n_rest
        BODY == need + 2*[active]      2 + BODY + A == h

    THE TWO `2`s ARE NOT THE SAME `2`. The `h - 2` is the panel's OWN CHROME --
    the header and the axis. The `- 2*[active]` is THE LEAD BAND'S head and
    tail, the two rows `allocate` never bills for. Collapse them in either
    direction and the panel overflows (shedding work it should have drawn) or
    pads (on a view whose whole design is that it does not).

    REGIME -- the identity holds when a lane is active AND an allocation fits.
    Outside it two things happen, both documented and neither a defect: with NO
    active lane, `prof` is billed for a bench nothing draws and the view PADS;
    with no feasible allocation, the renderer sheds blocks and says `+N not
    shown`. `tests/test_row_cost.py` pins all three cases."""
    h = height or 24
    geo = lane_geometry(_clamp_width(width) - 2, h)
    lanes = lanes_of(board, show_archived, today)
    active = [ln for ln in lanes if not ln.resting]
    # what the ladder pays to NAME is what the view can name: with `v` on the
    # reader has asked to see archived work, so it becomes nameable and rung one
    # buys rows for it. With `v` off it is not on screen and costs nothing.
    nameable = [len(ln.open) + sum(1 for t in ln.tasks if t.archived)
                for ln in active[1:]]
    titles, prof, wrows = allocate(
        geo, nameable,
        len([ln for ln in lanes if ln.resting]), h - 2 - (2 if active else 0))
    return lanes, geo, titles, prof, wrows


def swimlane_nav(board, show_archived, today: date, width: int,
                 height: int) -> list[str]:
    """The task ids the lanes view NAMES, in the order it draws them."""
    lanes, _geo, titles, _prof, _wrows = swimlane_plan(
        board, show_archived, today, width, height)
    active = [ln for ln in lanes if not ln.resting]
    out: list[str] = []
    if active and active[0].late:
        out.append(sorted(active[0].late, key=lambda t: parse_iso(t.due_date))[0].id)
    for lane in active[1:]:
        out += [t.id for t in lane_titles(lane, titles)]
    return out


def grid_nav(board, show_archived, today: date, width: int,
             height: int) -> list[list[str]]:
    """2D nav for the grid presentation: one column per panel x-position,
    tasks ordered top-to-bottom across layers exactly as the renderer draws."""
    lanes = lanes_of(board, show_archived, today)
    inner = _clamp_width(width) - 2
    h = height or 24
    n_cols = max(1, min(2, inner // 19))
    layers_n = max(1, -(-len(lanes) // n_cols))
    cap = n_cols * layers_n
    shown = lanes[:cap]
    cols: list[list[str]] = [[] for _ in range(n_cols)]
    for li in range(layers_n):
        chunk = shown[li * n_cols:(li + 1) * n_cols]
        for x, lane in enumerate(chunk):
            cols[x] += [t.id for t in _grid_list_order(lane)]
    return cols


def _fit_text(t: Text, width: int) -> Text:
    """`fit` for a styled Text: the same cut (`…` in the last cell) and padding,
    with the styles kept."""
    out = t.copy()
    if out.cell_len > width:
        out.truncate(max(0, width - 1))
        out.append("…")
    out.pad_right(max(0, width - out.cell_len))
    return out


def render_setup(setup_state: dict | None, board, width: int = 68,
                 height: int = 0, *, team_state: TeamState | None = None,
                 hit_map: dict | None = None) -> Text:
    """The in-app team setup screen.  It edits a staged copy of the team
    configuration; nothing on disk changes until `ctrl+s` commits."""
    from .team_sync import probe_setup_health

    w = _clamp_width(width)
    state = setup_state or {}
    enabled = bool(state.get("enabled"))
    shared_dir = state.get("shared_dir", "")
    interval = state.get("interval_minutes", 30)
    user_id = state.get("user_id")
    projects = state.get("projects", [])
    roster = state.get("roster", [])
    cursor_section = state.get("cursor_section", 0)
    cursor_row = state.get("cursor_row", 0)
    checks = probe_setup_health(state, team_state)

    # Header
    lines: list[Text] = []
    row_targets: dict[int, tuple[int, int]] = {}
    head = (Text.from_markup(board_chip(getattr(board, "label", None)), emoji=False)
            + Text.assemble(("SETUP", f"bold {HEX['bright']}"),
                            (" · team · projects · roster · calendar", HEX["mut"])))
    head.truncate(w)
    lines.append(head)
    lines.append(Text("─" * w, style=HEX["dim"]))
    lines.append(Text())

    def section(name: str) -> None:
        lines.append(Text())
        lines.append(Text(f"  {name}", style=f"bold {HEX['bright']}"))

    def fmt_check(key: str) -> tuple[str, str] | None:
        if key not in checks:
            return None
        ok, note = checks[key]
        glyph = "✓" if ok else "!"
        tone = "done" if ok else "soon"
        return (glyph, tone), note

    def row(label: str, control: Text, check_key: str | None,
            selected: bool = False) -> None:
        check, note = (None, "") if check_key is None else fmt_check(check_key)
        glyph = ""
        tone = "mut"
        if check is not None:
            glyph, tone = check
        prefix = "> " if selected else "  "
        label_text = Text.assemble((prefix, HEX["accent"] if selected else ""),
                                   (label, f"bold {HEX['ink']}" if selected else HEX["mut"]))
        check_text = Text(glyph, style=HEX.get(tone, tone))
        # pad to columns: label 24, control 30, check 4 — fitted as styled Text:
        # `str()` of a styled Text keeps its words and drops its styles, which
        # painted the cursor, the chosen chip and the checks plain (P2 UX-1)
        line = Text.assemble(
            _fit_text(label_text, 24), " ", _fit_text(control, 30), " ",
            _fit_text(check_text, 4), " ", (note, HEX["dim"]))
        lines.append(line)

    equipo_rows = [
        ("team mode",
         Text.assemble(
             (" on ", f"bold {HEX['bright']}" if enabled else HEX["mut"]),
             ("  off", HEX["mut"] if enabled else f"bold {HEX['bright']}")),
         "modo"),
        ("shared folder",
         Text.assemble(("▌", HEX["mut"]), (shared_dir or "—", HEX["ink"])),
         "carpeta"),
        ("  reach",
         Text(""),
         "alcance"),
        ("sync every",
         Text.assemble((" - ", HEX["mut"]),
                       (str(interval), HEX["ink"]),
                       (" + ", HEX["mut"]),
                       ("min", HEX["mut"])),
         "sync"),
        ("my identity",
         (Text.assemble((f" {user_id} ", f"bold #0b0f14 on {HEX.get(next((r.get('hue', 'mut') for r in roster if r.get('id') == user_id), 'mut'), HEX['mut'])}"))
          if user_id and roster else Text("—", style=HEX["mut"])),
         "identidad"),
    ]

    section("team")
    for i, (label, control, check_key) in enumerate(equipo_rows):
        row_targets[len(lines)] = (0, i)
        row(label, control, check_key,
            selected=(cursor_section == 0 and cursor_row == i))

    section("team projects")
    for i, proj in enumerate(projects):
        shared = bool(proj.get("shared"))
        name = proj.get("name", proj.get("id", "?"))
        color = proj.get("color", "mut")
        color_hex = ((HEX.get(color) or (color if re.fullmatch(r"#[0-9a-fA-F]{6}", color)
                                         else None)) if isinstance(color, str) else None
                     ) or HEX["mut"]
        control = Text.assemble(
            (" shared ", f"bold {HEX['bright']}" if shared else HEX["mut"]),
            ("   hue ", HEX["mut"]),
            ("██", color_hex),
        )
        row_targets[len(lines)] = (1, i)
        row(f"▐ {name}", control, None,
            selected=(cursor_section == 1 and cursor_row == i))

    section("roster")
    for i, member in enumerate(roster):
        mid = member.get("id", "")
        name = member.get("name", mid)
        hue = HEX.get(member.get("hue", "mut"), HEX["mut"])
        control = Text.assemble((f"{name:<10}", HEX["ink"]),
                                (" hue ", HEX["mut"]),
                                ("██", hue))
        row_targets[len(lines)] = (2, i)
        row(f"██ {mid}", control, "roster" if i == 0 else None,
            selected=(cursor_section == 2 and cursor_row == i))

    section("calendar")
    cal = state.get("calendar") or {}
    cal_countries = list(cal.get("countries", []))
    add_dates = sorted(cal.get("add", []))
    drop_dates = sorted(cal.get("drop", []))
    # today through the `models.date` seam, as `board_calendar` does (R-E3-4);
    # the preview scans the next 366 days and the dropped-date tags read each
    # date's own year, so the holiday window covers both.
    today = models.date.today()
    scan_end = today + timedelta(days=366)
    years = {today.year, scan_end.year} | {d.year for d in drop_dates}
    first_year, last_year = min(years), max(years)
    on_codes = tuple(c for c in HOLIDAY_CODES if c in cal_countries)
    holiday_sets = {code: national_holidays((code,), first_year, last_year)
                    for code in on_codes}
    on_holidays: set = set()
    for hs in holiday_sets.values():
        on_holidays |= hs

    def dropped_tag(d: date) -> str:
        """` (Mexico)` for a dropped date that is a national holiday of an on
        country, naming the first such country in `HOLIDAY_CODES` order, else
        nothing (LLR-5402.5)."""
        for code in on_codes:
            if d in holiday_sets[code]:
                return f" ({COUNTRY_NAMES[code]})"
        return ""

    def cal_row(label: str, control: Text, selected: bool) -> None:
        # the calendar section's rows carry the full label (a dropped-date tag
        # like `(United States)` is longer than the 24-column label the other
        # sections' `row()` fits), so they are drawn without that cap.
        prefix = "> " if selected else "  "
        label_text = Text.assemble((prefix, HEX["accent"] if selected else ""),
                                   (label, f"bold {HEX['ink']}" if selected
                                    else HEX["mut"]))
        lines.append(Text.assemble(label_text, " ", control))

    row_targets[len(lines)] = (3, 0)
    cal_row("working days",
            Text.assemble(("Mon–Fri", HEX["ink"])),
            cursor_section == 3 and cursor_row == 0)
    for i, code in enumerate(HOLIDAY_CODES):
        on = code in cal_countries
        control = Text.assemble((f"{'on' if on else 'off'}",
                                 f"bold {HEX['bright']}" if on else HEX["mut"]))
        row_targets[len(lines)] = (3, 1 + i)
        cal_row(COUNTRY_NAMES[code], control,
                cursor_section == 3 and cursor_row == 1 + i)
    row_targets[len(lines)] = (3, 6)
    cal_row("own days off", Text(""),
            cursor_section == 3 and cursor_row == 6)
    for i, d in enumerate(add_dates):
        row_targets[len(lines)] = (3, 7 + i)
        cal_row(f"{d:%b} {d.day} {d.year}", Text(""),
                cursor_section == 3 and cursor_row == 7 + i)
    not_row = 7 + len(add_dates)
    row_targets[len(lines)] = (3, not_row)
    cal_row("not a day off", Text(""),
            cursor_section == 3 and cursor_row == not_row)
    for i, d in enumerate(drop_dates):
        row_targets[len(lines)] = (3, not_row + 1 + i)
        cal_row(f"{d:%b} {d.day} {d.year}{dropped_tag(d)}", Text(""),
                cursor_section == 3 and cursor_row == not_row + 1 + i)
    counters = cal.get("counters")
    counters_label = COUNTER_LABELS.get(counters, COUNTER_LABELS["calendar"])
    row_targets[len(lines)] = (3, 8 + len(add_dates) + len(drop_dates))
    cal_row("counters", Text.assemble((counters_label, HEX["ink"])),
            cursor_section == 3 and cursor_row == 8 + len(add_dates)
            + len(drop_dates))

    # the `next off:` preview (LLR-5407.1-.5, R-E1-22, R-E3-2): the next five
    # non-weekend days off within the next 366 days, read from the staged state
    # so a toggle or an add shows its effect before saving; `none` when none.
    add_set, drop_set = set(add_dates), set(drop_dates)
    preview_days: list[str] = []
    d = today + timedelta(days=1)
    while d <= scan_end and len(preview_days) < 5:
        if d.weekday() not in (5, 6):
            if (d in on_holidays or d in add_set) and d not in drop_set:
                preview_days.append(f"{d:%b} {d.day}")
        d += timedelta(days=1)
    preview = " · ".join(preview_days) if preview_days else "none"
    lines.append(Text(f"  next off: {preview}", style=HEX["dim"]))

    lines.append(Text())
    lines.append(Text("─" * w, style=HEX["dim"]))
    KEY = f"bold {HEX['bright']}"
    lines.append(Text.assemble(
        ("tab", KEY), (" section   ", HEX["mut"]),
        ("↵", KEY), (" edit   ", HEX["mut"]),
        ("space", KEY), (" toggle   ", HEX["mut"]),
        ("a", KEY), (" add   ", HEX["mut"]),
        ("x", KEY), (" remove   ", HEX["mut"]),
        ("ctrl+s", KEY), (" save   ", HEX["mut"]),
        ("esc", KEY), (" cancel", HEX["mut"]),
    ))

    # LLR-5409.1: taller than the screen (the owner's half split, 194x29, cut off the
    # calendar section's lower rows), the view keeps its header and key line and shows
    # a window of rows that holds the cursor's row, with a `more` marker on a cut side.
    head, foot = lines[:3], lines[-3:]
    body = lines[3:-3]
    room = height - len(head) - len(foot)
    windowed = height > 0 and len(lines) > height and room >= 3
    if windowed:
        at = next((i for i, ln in enumerate(body) if ln.plain.startswith("> ")), 0)
        start = max(0, min(at - room // 2, len(body) - room))
        window = body[start:start + room]
        replaced: set[int] = set()
        if start > 0 and at != start:
            window[0] = Text("  ↑ more", style=HEX["dim"])
            replaced.add(0)
        if start + room < len(body) and at != start + room - 1:
            window[-1] = Text("  ↓ more", style=HEX["dim"])
            replaced.add(len(window) - 1)
        if hit_map is not None:
            for wi in range(len(window)):
                if wi not in replaced:
                    tgt = row_targets.get(3 + start + wi)
                    if tgt is not None:
                        _add_hit(hit_map, 3 + wi, 0, w, "setup", tgt)
        lines = head + window + foot
    elif hit_map is not None:
        for orig_y, tgt in sorted(row_targets.items()):
            _add_hit(hit_map, orig_y, 0, w, "setup", tgt)
    return Text("\n").join(lines)


def nav_model(mode, board, show_archived, today=None, width: int = 68,
              height: int = 0, *, selected_id: str | None = None,
              kanban_sort="project",
              kanban_group="project", kanban_collapsed=False,
              kanban_focus=None, gantt_focus=None,
              presentation="grouped", focus_presentation="cards",
              team_state: TeamState | None = None,
              team_filter: str = "equipo") -> list[list[str]]:
    today = today or date.today()
    tasks = board.visible_tasks(show_archived)

    if mode == "setup":
        return []
    if mode == "focus":
        pinned = focus_tasks(board, show_archived)
        if focus_presentation in ("review", "stale"):
            ordered = stale_order(board, pinned, today, show_archived)
            return [[t.id for t in ordered]]
        pinned.sort(key=lambda t: _focus_sort_key(board, show_archived, t, today))
        return [[t.id for t in pinned]]

    if mode == "people":
        # Key `9` is ungated, so people IS reachable with team mode off, and
        # `render_people` answers that with a body that says so. Nav is the
        # other seat on that entry point and must agree with the render: a view
        # that draws no cards offers no rows to walk. The disagreement was not
        # merely the F-3 trap (a cursor parked where the screen draws nothing);
        # it was an AttributeError on the first cursor key.
        if team_state is None:
            return []
        ids: list[str] = []
        for member in team_state.roster():
            uid = member["id"]
            tasks = _member_tasks_for_filter(board, team_state, uid, team_filter)
            tasks = sort_by_due(tasks)
            ids.extend(t.id for t in tasks)
        return [ids]

    if mode in ("flow", "standup"):  # read-only dashboards: no selectable rows
        return []

    if mode == "chainmap":     # one column per depth; arrows walk the chains
        return _chainmap_nav(board, show_archived)

    if mode == "kanban":       # the phase columns, in THE shared seat's order
        tasks = kanban_work(tasks)       # a milestone is never a card (LLR-603.1)
        # The matrix presentation renders through `_kanban_matrix`, which does
        # NOT consume the modes (render_kanban routes it before the seat): if
        # nav honored sort/group/collapse/focus there, the cursor could park
        # on a task the screen does not draw — the F-3 trap, carried three
        # times (sort/group Inc-006, collapse Inc-008, focus Inc-009) and
        # ruled at Phase 4: in matrix BOTH seats ignore the modes, so the nav
        # walks exactly what the matrix draws.
        if presentation == "matrix":
            kanban_sort, kanban_group = "project", "project"
            kanban_collapsed, kanban_focus = False, None
        # A collapsed terminal phase is ABSENT from the nav model — not an
        # empty column (LLR-007.1): a column that IS there but holds nothing
        # is still a place the horizontal walk can reason about; the collapsed
        # one no longer exists. The flag goes through the seat here too —
        # and so does the focus (R-08): a filter that hid cards from the
        # render but left them in the nav model would park the cursor on a
        # task the board does not draw.
        if presentation == "lanes":
            label_w = 18
            grid_w = max(0, width - label_w - 1)
            selected = board.task_by_id(selected_id)
            start, widths = _phase_window(board, grid_w, selected)
            lanes = kanban_order(board, tasks, show_archived,
                                 group=kanban_group, sort=kanban_sort,
                                 collapsed=kanban_collapsed, focus=kanban_focus,
                                 today=today)
            ph_idx = {ph: i for i, ph in enumerate(board.phases)}
            cols = [[] for _ in widths]
            for _name, _color, lane_tasks in lanes:
                buckets = [[] for _ in widths]
                for t in lane_tasks:
                    pidx = ph_idx.get(t.phase, 0) - start
                    if 0 <= pidx < len(widths):
                        buckets[pidx].append(t)
                for i, bucket in enumerate(buckets):
                    bucket = _kanban_cell_order(board, bucket, kanban_sort, today)
                    cols[i].extend(t.id for t in bucket)
            return cols

        if presentation == "grouped":
            # the readable board: THE seat its renderer reads (LLR-301.1, F-3)
            return kanban_nav(kanban_plan(board, show_archived, selected_id, today,
                                          width, height, sort=kanban_sort,
                                          group=kanban_group,
                                          collapsed=kanban_collapsed,
                                          focus=kanban_focus))
        cols = []                  # the matrix: every phase, in the seat's order
        last = len(board.phases) - 1
        for i, bucket in enumerate(phase_buckets(board, tasks)):
            is_collapsed = kanban_collapsed and i == last
            groups = kanban_order(board, bucket, show_archived,
                                  group=kanban_group, sort=kanban_sort,
                                  collapsed=is_collapsed, focus=kanban_focus,
                                  today=today)
            if is_collapsed:
                continue
            cols.append([t.id for _name, _color, items in groups
                         for t in items])
        return cols

    if mode == "swimlanes":
        # The renderer and the navigator MUST read from the same seat; the
        # grid lays panels in 2D columns, while waves keeps the classic stack.
        if presentation == "grid":
            return grid_nav(board, show_archived, today, width, height)
        # ONE column: the view is a stack of lanes, and the only selectable
        # things in it are the tasks it NAMES, in the order it names them — the
        # lead's worst late task first, then each stacked lane's titles. The
        # allocator decides how many, so the height is part of the question.
        return [swimlane_nav(board, show_archived, today, width, height)]

    if mode == "agenda":       # dated (sorted by due), then undated — matches render
        dated = [t for t in tasks if parse_iso(t.due_date) is not None]
        undated = [t for t in tasks if parse_iso(t.due_date) is None]
        return [[t.id for t in sort_by_due(dated)] + [t.id for t in undated]]

    if mode == "gantt":       # THE renderer's seat: its rows, in draw order —
        # open work first, then done work kept visible at each group's tail
        body = max(0, height - 1 - GANTT_RULER_ROWS) if height else 10 ** 6
        groups = gantt_plan(board, show_archived, selected_id, today, body, gantt_focus,
                            done_rows=True)
        return [[t.id for g in groups for t in g.rows]]

    return [[t.id for t in tasks]]


# ---------------------------------------------------------------------------
# the legend — what `?` explains, per view
#
# THREE COMMITMENTS, and they are what make it impossible for this to lie:
#   1. every swatch is drawn by CALLING the same function that draws the mark in
#      the view, so there is no second copy of the art to drift;
#   2. it is per view — the gantt's legend is not the lanes';
#   3. it explains ONLY what is on screen. If this board has no cancelled
#      project, the `╳` entry does not appear: sending the reader to look for an
#      absent mark is another way of lying. (The proposal's own law caught seven
#      such ghost marks in its first version.)
#
# Register: it DESCRIBES MARKS. It never addresses the reader and never judges
# the work — "overdue" is a fact about a date.
# ---------------------------------------------------------------------------
def _legend_board_facts(board: Board, today: date) -> dict:
    tasks = board.visible_tasks(False)
    projects = board.visible_projects(False)
    open_ = [t for t in tasks if not board.is_done(t)]
    dues = [(parse_iso(t.due_date), t) for t in tasks]
    return {
        "projects": projects,
        "tasks": tasks,
        "statuses": {p.status for p in projects},
        "phases": {min(3, board.phase_index(t)) for t in open_},
        "high": any(t.priority == "high" for t in open_),
        "open_priorities": {t.priority if t.priority in PRIORITY_BADGE else "normal"
                            for t in open_},
        "done": any(board.is_done(t) for t in tasks),
        "overdue": any(d and d < today and not board.is_done(t) for d, t in dues),
        "today": any(d == today and not board.is_done(t) for d, t in dues),
        "week": any(d and 0 < (d - today).days <= 7 for d, t in dues),
        "later": any(d and (d - today).days > 7 for d, t in dues),
        "undated": any(d is None for d, _t in dues),
        "project_due": any(p.due_date for p in projects),
        "blocked": any(t.blocked for t in open_),
    }


def _meter_swatch(days, done=False) -> str:
    return meter_markup(due_meter(days, done=done))


# ---------------------------------------------------------------------------
# per-view help copy — the usage text and annotated example for each view.
# The authoritative copy lives in prototypes/team_sync/generate.py; this is
# the runtime mirror used by HelpModal.
# ---------------------------------------------------------------------------
def help_usage(mode: str) -> list[tuple[str, list[str]]]:
    """(section heading, bullet lines) for the active view's help. English, like
    every string the app paints (batch 2026-10-02-batch-02, HLR-204); each
    bullet fits the help column's 44 cells."""
    if mode == "kanban":
        return [
            ("what it is for", ["run the work: move tasks between phases,",
                                "group by project, priority or horizon."]),
            ("first thing to do", ["j/k down and up · ↵ opens the card.",
                                   "then: s sort · g group · z collapse.",
                                   "more phases than fit — the window follows",
                                   "the selection (j/k into a later column) ·",
                                   "◂ ▸ mark the hidden sides"]),
            ("the card's numbers", ["·Nd = days IN the phase (ageing)",
                                    "+Nd = days UNTIL the deadline (countdown)",
                                    "+/- move a date · m: the move again,",
                                    "next mode (stay / push / together)",
                                    "◂N = waits on N open tasks · L links",
                                    "▸N = N open tasks wait on this one"]),
            ("the board", ["!! high · == normal · ++ low (open only)",
                           "open highs ride one band on top of the",
                           "grouped board; +N more ↓ when it is full",
                           "▐ band rule: a project once, across columns",
                           "◆ on a band rule: a milestone, never a card",
                           "┈ splits cards · ✓ the done rail (✓N narrow)",
                            "▲ above · ▼ below: bands folded off screen",
                            "I inserts · New template... authors",
                            "notes stay JSON-only at this version",
                            "a class's shape + colour names it —",
                            "◆ = no class · # manage the classes,",
                            "/#cls filters to one class"]),
        ]
    if mode == "swimlanes":
        return [
            ("what it is for", ["see the board at a glance: the project under",
                                "most pressure first, its load field drawn."]),
            ("first thing to do", ["read the leader's field — the curve ends",
                                   "at ◆ (its due date). then: tab layout."]),
            ("the marks", ["◆ = the project's due date on the curve",
                           "· lattice = field with no work (ground)",
                           "ash = projects at rest"]),
        ]
    if mode == "agenda":
        return [
            ("what it is for", ["scan what is due: each dated task is a ●",
                                "on ONE shared axis of days."]),
            ("first thing to do", ["read each ●'s distance to today's rule",
                                   "╎ — the order already says the urgency."]),
            ("the marks", ["● = a task on its day",
                           "╎ = today (breathes slowly, same column)",
                           "no meter on purpose: the row says it twice"]),
        ]
    if mode == "gantt":
        return [
            ("what it is for", ["the whole board, fitted to the open work.",
                                "▾ open · ▸ folded when it does not fit."]),
            ("first thing to do", ["read the ruler on top: months and days;",
                                   "⟦━⟧ marks the task's exact dates."]),
            ("the marks", ["─ span · ● progress · ◆ due",
                           "╌ task, tip ○◔◑◕ = phase · ━ critical chain",
                           "↳ waits on another · ✓n done · ▲n late",
                           "◆ title = a milestone · ◆✓ reached · M",
                           "a class's shape + colour names it —",
                           "◆ = no class · # manage the classes,",
                           "/#cls filters to one class"]),
        ]
    if mode == "focus":
        return [
            ("what it is for", ["read and annotate the PINNED work, without",
                                "the noise of the rest of the board."]),
            ("first thing to do", ["tab changes the layout (tiles, inspector,",
                                   "images, review, stale). t pins the task."]),
            ("the layouts", ["tiles = cards · inspector = master/detail",
                             "stale = what has sat still too long"]),
        ]
    if mode == "flow":
        return [
            ("what it is for", ["measure MOVEMENT: how long work takes per",
                                "phase, where it ages, how much finishes."]),
            ("first thing to do", ["the heatmap: the busiest cell is where",
                                   "work gets stuck. empty: 'no history yet'."]),
            ("the numbers", ["cycle = median days per phase (closed)",
                             "open n=N = open intervals, never a number",
                             "throughput = finished per week"]),
        ]
    if mode == "standup":
        return [
            ("what it is for", ["the team view to READ: load, current front",
                                "and how fresh each person's data is."]),
            ("first thing to do", ["one row per person; stale is judged, not",
                                   "hidden. ↵ opens their board (read-only)."]),
            ("the marks", ["▰▱ = load (tasks in Doing)",
                           "the sync age always on the right",
                           "red = past the tolerance (45 min)"]),
        ]
    if mode == "people":
        return [
            ("what it is for", ["work with shared visibility: the lanes'",
                                "axis is WHO, not the project."]),
            ("first thing to do", ["the operator's row on top, editable; others",
                                   "◦ read-only · filter: all · team · personal"]),
            ("the marks", ["◦ = read-only (a teammate's)",
                           "the sync age rides on the person's label",
                           "the +Nd countdown works as in the kanban"]),
        ]
    if mode == "setup":
        return [
            ("what it is for", ["set up the team inside the app: shared dir,",
                                "interval, identity, shared projects, roster."]),
            ("first thing to do", ["move with tab/j/k; ↵ edits; space toggles;",
                                   "a add · x remove · ctrl+s save · esc cancel"]),
            ("the checks", ["✓ = verified · ! = needs attention",
                            "advisory: they never block editing",
                            "recomputed on open and after ctrl+s"]),
        ]
    if mode == "chainmap":
        return [
            ("what it is for", ["the dependency web: who waits on whom, per",
                                "project, with ready/waits/late marks."]),
            ("first thing to do", ["6 opens it; arrows walk the chains; ↵ opens",
                                   "x unlinks · , saves the chain as a template."]),
            ("the marks", ["✓ done · ▷ ready · ○ chain head · ◂N waits",
                           "┃ heavy = the critical chain · ▲Nd late",
                           "dates switch = the rule a move follows",
                           "set here = that project rule is custom",
                           "○ an open task with no links yet — L starts",
                           "its chain here"]),
        ]
    return []


def help_example(mode: str) -> tuple[str, str]:
    """(annotated example line, what it means) for the active view."""
    if mode == "kanban":
        return ("▊ !! sync daemon ↗ ·3d ▸2 ◂1 +4d",
                "!! high (== normal, ++ low) · ↗ url · 3d in phase · "
                "2 wait on it · waits on 1 · due in 4d")
    if mode == "swimlanes":
        return ("▎ platform ████▒░◆ 12d",
                "the curve is the load; the air before ◆ is what does not fit")
    if mode == "agenda":
        return ("────●──╎──●────●──",
                "the distance to ╎ IS the urgency; nothing else is needed")
    if mode == "gantt":
        return ("▸ Ops     4 open  ◂───╎──●────◆··",
                "folded: its row says how much is still open; ▾ opens it")
    if mode == "focus":
        return ("▊ write the ADR ◔ ·12d",
                "pinned 12 days ago, untouched — stale is naming it")
    if mode == "flow":
        return ("Doing ░▒▓█▓▒░░",
                "week 4 in Doing carried everything — that is where it stuck")
    if mode == "standup":
        return ("▐ ana ▰▰▱▱▱ 2 doing · landing hero · 3 h ago",
                "her data is 3 hours old — read it with that age in mind")
    if mode == "people":
        return ("▐ ANA 12 min ago · landing hero ◦ -3d",
                "hers, read-only, due in 3 days, data from 12 min ago")
    if mode == "setup":
        return ("▌ D:/team/taskboard  ✓  exists and is writable",
                "each row shows its check and its note")
    if mode == "chainmap":
        return ("┃Audit dependencies ━━▸┃Add push notifications",
                "the heavy chain is the critical path; each tile's mark says its state")
    return ("", "")


def legend_entries(mode: str, board: Board, today: date | None = None,
                   width: int = 96, height: int = 30,
                   show_archived: bool = False,
                   team_state: TeamState | None = None,
                   team_filter: str = "equipo",
                   selected_id: str | None = None,
                   gantt_focus: str | None = None,
                   gantt_previous: str | None = None,
                   kanban_presentation: str = "grouped",
                   kanban_group: str = "project",
                   kanban_focus: str | None = None) -> list[tuple[str, str]]:
    """(swatch, what it means) for the marks THIS view is currently drawing.

    The size is part of the question: the lanes allocator decides how many tasks
    are NAMED, and a phase glyph only exists on a named row. Explaining a phase
    the screen never draws is the same ghost as explaining an absent status."""
    today = today or date.today()
    f = _legend_board_facts(board, today)
    hue = f["projects"][0].color if f["projects"] else "violet"
    out: list[tuple[str, str]] = []

    # The spine has two forms and the view chooses by rank: the leader wears the
    # heavy one, the stacked lanes the thin one. A board whose only project leads
    # draws no thin spine at all — so neither does its legend.
    active = [p for p in f["projects"]
              if any(t.project_id == p.id and not board.is_done(t) for t in f["tasks"])]
    if mode == "kanban" and f["projects"]:
        # kanban draws the project header with ▐ and each card with ▊ — the
        # lanes spine ▎ is a different view's glyph and does not belong here
        out.append((c("▐", hue), "project band, by colour"))
        if f["tasks"]:
            out.append((c("▊", hue), "a task card, in its project's colour"))
    if mode == "swimlanes":
        if active:
            out.append((c("▌", active[0].color), "the project under most pressure"))
        if len(active) > 1:
            out.append((c("▎", hue), "spine: the project, by colour"))
        if len(active) < len(f["projects"]):
            out.append((c("▏", "dim"), "a project with nothing open, at rest"))
        out.append((c(LATTICE, "ash") + c(LATTICE, "dim") + c(RULE, "accent"),
                    "field: ash spent · dim still to spend · ╎ today"))
        if f["project_due"]:
            out.append((c("◆", hue), "the project's own due date"))
        for st in ("paused", "cancelled", "completed"):
            if st in f["statuses"]:
                out.append((c(STATUS_MARK[st], "dim"), f"project {st}"))
        lanes, _geo, titles, _prof, _wr = swimlane_plan(board, False, today,
                                                        width, height)
        active_lanes = [ln for ln in lanes if not ln.resting]
        named = [t for lane in active_lanes[1:] for t in lane_titles(lane, titles)]
        for i in sorted({min(3, board.phase_index(t)) for t in named}):
            out.append((c(phase_glyph({i}), hue),
                        f"task in phase {i + 1}: the dot climbs as it advances"))
        # CL-5: a milestone is drawn when a stacked lane names one (or the lead's
        # worst-late row is one) — then the legend names its `◆`.
        ms_drawn = any(t.milestone for t in named)
        if not ms_drawn and active_lanes and active_lanes[0].late:
            ms_drawn = sorted(active_lanes[0].late,
                              key=lambda t: parse_iso(t.due_date))[0].milestone
        if ms_drawn:
            out.append((c("◆", hue), "a milestone: one date, no bar"))
        if f["high"]:
            out.append((c("!N", "ink"), "high-priority work still open"))
    if mode == "gantt":
        # EVERY ENTRY IS ASKED OF THE FRAME THE SCREEN SHOWS (G-A + AX-2): the
        # same selection, archive toggle and focus the renderer was given, so a
        # mark the frame does not draw cannot be explained, and one it draws
        # cannot be missing (code review F3, batch 2026-10-02-batch-01).
        g_lines, drawn, groups, gax = _gantt_frame(board, show_archived, selected_id,
                                                   today, width, height, None, 0,
                                                   gantt_focus, gantt_previous,
                                                   done_rows=True)
        body = "\n".join(g_lines[1 + GANTT_RULER_ROWS:])
        g_label = gantt_columns(_clamp_width(width))[0]
        if any(g.project is not None for g in groups):
            out.append((c(FIELD_REACH * 2, "ash") + c(FIELD_REACH * 2, hue),
                        "the span: ash is elapsed, colour is what remains"))
        if "progress" in drawn:
            out.append((c(PROGRESS_DOT, hue), "how far the work actually got"))
        if "due" in drawn:
            out.append((c("◆", hue), "the project's committed due date"))
        if "finish" in drawn:
            out.append((c("┤", hue), "the plan finish: where the open dated work ends"))
        out.append((c(RULE, "accent"), "today"))
        if gax.guides():
            out.append((c(LATTICE + FIELD_WEEK + LATTICE, "dim"),
                        "calendar guide: Mondays, or the 1st"))
        if "┃" in g_lines[1]:
            out.append((c("┃", "frame"), "the ruler: a month starts here"))
        if "selected" in drawn:
            out.append((c(ECHO_OPEN + ECHO_FILL + ECHO_CLOSE, "bright", bold=True),
                        "the ruler: the selected task's exact dates"))
        if "milestone" in drawn:
            out.append((c("◆", hue), "a milestone: one date, no bar"))
        if "reached" in drawn:
            out.append((c("◆", "reached") + c("✓", "reached"), "a milestone reached"))
        # the classes the frame draws, beside the ◆ entry for the plain one
        # (LLR-2607.2): the swatch is the class shape in its class colour.
        for m in _drawn_class_marks(board):
            out.append((c(m.shape, m.colour), f"{m.name}{MILESTONE_CLASS_SUFFIX}"))
        if FIELD_TASK in body:
            out.append((c(FIELD_TASK * 2, hue) + c(FIELD_PHASE_TIP[1], hue),
                        "a task's reach, tipped by its phase"))
        if "crit" in drawn:
            out.append((c(CRITICAL_REACH * 2, "bright", bold=True),
                        "the critical chain"))
        elif not board.chain_shown():
            out.append((c("·", "dim"), "chain off · C"))
        if "waits" in drawn or "early" in drawn:
            out.append((c("↳", "mut"), "waits on open work (red: starts too early)"))
        if "beyond" in drawn:
            out.append((c(OFF_LEFT + OFF_RIGHT, "mut"), "the work runs beyond the window"))
        if any(not g.unfolded for g in groups):
            out.append((c("▸", hue), "a folded project: its open count, no rows"))
        if g_label >= 26 and re.search(r"✓\d", body):
            out.append((c("✓2", "reached"), "finished work, kept as a quiet row"))
    if mode == "agenda":
        out.append((c("●", "over"), "a task's due date, on the shared day axis"))
        out.append((c("─", "dim"), "its reach: from today to that date"))
        out.append((c("┃", "accent"), "today"))
        if f["blocked"]:
            out.append((c("▲", "over"), "blocked"))
    if mode == "flow":
        records, _ = history.read(board.path)
        if records:
            out.append((c("3wd", "ink"), "median working days in phase (closed)"))
            out.append((c("open n=1", "mut"), "open intervals: not a cycle yet"))
            out.append((c("░▒▓█", "mut"), "heatmap: task-days per phase × week"))
            out.append((c("█", "hd"), "throughput: tasks reaching the terminal phase"))
    if mode == "standup":
        out.append((c("▌", "bright"), "operator row"))
        out.append((c("▎", "mut"), "teammate row"))
        out.append((c("▰▱", "mut"), "open task load"))
        if team_state is not None:
            out.append((render_team_filter_chrome(team_filter),
                        "classification filter"))
    if mode == "people":
        out.append((c("▌", "bright"), "operator lane"))
        out.append((c("▎", "mut"), "teammate lane"))
        out.append((c("◦", "mut"), "foreign card: read-only"))
        if team_state is not None:
            out.append((render_team_filter_chrome(team_filter),
                        "classification filter"))
    if mode == "focus":
        pinned = focus_tasks(board, show_archived)
        if pinned:
            out.append((c("▎", hue), "project spine (colour = project)"))
            out.append((c("::", "mut")
                        + " ".join(c(code, tone) for code, tone, _name in PEN_CODES)
                        + c("::", "mut"), "colour: ::code:: text ::"))
            out.append((c("==text==", "soon"), "highlight: yellow / warning"))
            out.append((c("!!text!!", "over"), "highlight: red / attention"))
            out.append((c("++text++", "green"), "highlight: green / resolved"))
            if any(t.images for t in pinned):
                out.append((c("▤", "mut"), "task has images"))
    if mode == "chainmap":
        out.append((c("✓", "ash"), "done"))
        out.append((c("▷", "done"), "ready"))
        out.append((c("◂N", "hd"), "waits on N open"))
        if board.chain_shown():
            out.append((c("━", "bright"), "critical chain"))
        else:
            out.append((c("·", "dim"), "chain off · C"))
        out.append((c("─", "over"), "starts before due"))
        out.append((c("─", "ash"), "satisfied"))
        out.append((c("▲", "over"), "late"))
    if mode == "swimlanes":
        for present, days, label in (("overdue", -1, "days overdue — ▲ is the only alert"),
                                     ("today", 0, "due today"),
                                     ("week", 3, "due this week"),
                                     ("later", 40, "due later")):
            if f[present]:
                out.append((_meter_swatch(days), label))
        if f["done"]:
            out.append((_meter_swatch(None, done=True), "finished, and no longer counting down"))
        if f["undated"]:
            out.append((_meter_swatch(None), "no date to count down to"))
    if mode == "kanban":
        # the badges an open card wears (PRIORITY_BADGE) — each explained only
        # while some visible open card wears it
        for prio, meaning in (("high", "high priority, open"),
                              ("normal", "normal priority, open"),
                              ("low", "low priority, open")):
            if prio in f["open_priorities"]:
                token, tone = PRIORITY_BADGE[prio]
                out.append((f"[b reverse {HEX[tone]}]{token}[/]", meaning))
        # `◆` on a band rule: asked of the same seat that draws it (code review K-1)
        if kanban_presentation == "grouped" and kanban_group == "project":
            kw = _clamp_width(width)
            plan = kanban_plan(board, show_archived, selected_id, today, kw, height,
                               group=kanban_group, focus=kanban_focus)
            band_rows, ids = _kanban_band_geometry(plan, selected_id, today, board)
            room = (height - 3 - _kanban_high_rows(plan) - 1) if height else None
            drawn = _fold_keep(band_rows, ids, selected_id, room)
            if any(band_rule_facts(board, plan.bands[i], today, show_archived, kw)[1]
                   for i in drawn):
                out.append((c("◆", "mut"), "a milestone on its project's band rule"))
    # THE NO-GHOST LAW, and archived is its clearest case: the mark exists on
    # screen only while `v` is on AND something is actually archived. Explaining
    # a mark the reader cannot see is the same fault as hiding one they can.
    if show_archived and any(t.archived for t in board.visible_tasks(True)):
        # the gantt draws no row for rest work (D2, batch 2026-10-02-batch-01):
        # archived work is a count on its project's span row, never a `▣` row
        drawn = mode != "gantt"
        if mode == "swimlanes":
            # the lanes view NAMES a bounded set, and the lead band names only
            # its worst-late task — so a board whose only archived work sits in
            # the lead draws no mark at all, and must not be told about one.
            # Same test the phase-glyph entries above already apply.
            lanes_, _g, tt, _pf, _wr = swimlane_plan(board, True, today, width, height)
            act = [ln for ln in lanes_ if not ln.resting]
            drawn = any(t.archived for ln in act[1:] for t in lane_titles(ln, tt))
        if drawn:
            out.append((c(ARCHIVED_MARK, "ash"),
                        "archived: put away, not deleted — x brings it back"))
    return out


# ---------------------------------------------------------------------------
# the gantt link mode's frame (batch 2026-10-04-batch-01, LLR-502.3, D-A)
# ---------------------------------------------------------------------------
LINK_BACKGROUND = {" ", LATTICE, FIELD_WEEK} | set(RULE_PHASES)


def _cell_index(plain: str, col: int) -> int | None:
    """The index of the character painted at cell `col` (a wide glyph in a label
    takes two cells), or None past the end."""
    w = 0
    for i, ch in enumerate(plain):
        if w == col:
            return i
        w += cell_len(ch)
        if w > col:
            return None
    return None


def gantt_link_order(board: Board, show_archived: bool, today: date,
                     previous: str | None = None) -> list[Task]:
    """The open rows, in the order the gantt draws them (every group unfolded; a
    reached milestone's row is not a candidate): the link mode's candidate cycle."""
    groups = gantt_plan(board, show_archived, None, today, 10 ** 6, None, previous)
    return [t for g in groups for t in g.open]


def gantt_link_frame(board: Board, show_archived: bool, waiter: Task, cand: Task | None,
                     today: date, width: int, height: int, right: str,
                     loops: set[str]) -> tuple[Text, dict]:
    """The gantt as link mode paints it: the candidate is the selection (its group
    unfolds), the waiter's group is kept open as the previous one, the header says
    `GANTT · LINK` with `right`, each loop row wears `⟲` in its gutter, and
    `gantt_link_overlay` draws the proposed link on the FIELD only. Returns the
    Text and the facts the tests read (`label_w`, rows, the `═` and connector
    cells)."""
    w = _clamp_width(width)
    line_map: dict[str, int] = {}
    lines, _drawn, _groups, ax = _gantt_frame(
        board, show_archived, cand.id if cand else None, today, w, height, line_map, 0,
        None, gantt_group_key(board, waiter), waiter.id)
    lines[0] = _head(board, c("◆ GANTT · LINK", "bright", bold=True), c(escape(right), "mut"), w,
                      tone="bright")
    label_w = gantt_columns(w)[0]
    text = Text()
    rows = [Text.from_markup(ln) for ln in lines]
    for tid in loops:
        r = line_map.get(tid)
        i = _cell_index(rows[r].plain, label_w) if r is not None else None
        if i is not None:
            rows[r] = rows[r][:i] + Text("⟲", style=HEX["mut"]) + rows[r][i + 1:]
    facts = gantt_link_overlay(rows, line_map, ax, label_w, waiter, cand)
    for i, r in enumerate(rows[:height] if height else rows):
        if i:
            text.append("\n")
        text.append_text(r)
    facts.update(label_w=label_w, line_map=line_map)
    return text, facts


def gantt_link_overlay(rows: list[Text], line_map: dict[str, int], ax: GanttAxis,
                       label_w: int, waiter: Task, cand: Task | None) -> dict:
    """Draw the proposed link on the painted rows, in place (LLR-502.3): from the
    cell after the candidate's due, a connector in the bright tone toward the
    waiter's row, over BACKGROUND cells only; on the waiter's row the overlap days
    (the one measure) as `═` in the over tone — none for a waiter with no start.
    Never in the label column or the gutter: every cell written is right of
    `label_w`. Returns the columns it wrote."""
    out = {"overlap": [], "connector": []}
    if cand is None:
        return out
    pdue, start = parse_iso(cand.due_date), parse_iso(waiter.start_date)
    rw, rc = line_map.get(waiter.id), line_map.get(cand.id)
    first = label_w + 1                                 # the field's first column

    def put(r: int, col: int, glyph: str, tone: str, only_background: bool) -> bool:
        if col < first or col >= first + ax.w or r >= len(rows):
            return False
        i = _cell_index(rows[r].plain, col)
        if i is None:
            return False
        if only_background and rows[r].plain[i] not in LINK_BACKGROUND:
            return False
        rows[r] = rows[r][:i] + Text(glyph, style=HEX[tone]) + rows[r][i + 1:]
        return True

    if rw is not None and pdue is not None and start is not None and start <= pdue:
        for x in range(max(0, ax.cell(start)), min(ax.w - 1, ax.end_cell(pdue)) + 1):
            if put(rw, first + x, "═", "over", False):
                out["overlap"].append(first + x)
    if rw is not None and rc is not None and pdue is not None and rw != rc:
        col = first + ax.end_cell(pdue) + 1
        down = rw > rc
        if put(rc, col, "╮" if down else "╯", "bright", True):
            out["connector"].append((rc, col))
        lo, hi = (rc, rw) if down else (rw, rc)
        for r in range(lo + 1, hi):
            if put(r, col, "│", "bright", True):
                out["connector"].append((r, col))
        if put(rw, col, "╯" if down else "╮", "bright", True):
            out["connector"].append((rw, col))
    return out


# ---------------------------------------------------------------------------
# the people directory's view, `@` (batch 2026-10-21-batch-01, the round's item 1:
# variant A's two panes, C's note line under each task, B's progress box)
# ---------------------------------------------------------------------------
class PersonItem(NamedTuple):
    band: str            # "late", "today", "week", "later", "nodate"
    lane: int            # the lane's index (the board it is on)
    board_name: str
    colour: str
    task: Task
    project: str
    due: date | None
    board: Board | None = None    # the lane's board: a milestone's mark reads it


PERSON_BANDS = ("late", "today", "week", "later", "nodate")


def person_items(lanes, handle: str, today: date) -> list[PersonItem]:
    """Every open task of every lane's board (`lanes` as the agenda's) whose notes
    mention `handle`, banded — late, today, to Sunday, later, no date — and ordered
    by band, due date, then lane, then the board's own order."""
    end = _week_end(today)
    out = []
    for li, (name, colour, board, _state) in enumerate(lanes):
        if board is None:
            continue
        names = {p.id: p.name for p in board.projects}
        for t in board.tasks:
            if not is_open(board, t) or handle not in mention_ids(t.notes):
                continue
            d = parse_iso(t.due_date)
            band = ("nodate" if d is None else "late" if d < today else "today" if d == today
                    else "week" if d <= end else "later")
            out.append(PersonItem(band, li, name, colour, t, names.get(t.project_id, ""), d,
                                  board))
    return sorted(out, key=lambda x: (PERSON_BANDS.index(x.band), x.due or date.max, x.lane))


def person_counts(items: list[PersonItem]) -> tuple[int, int, int]:
    """(late, today, open) of one person's items."""
    return (sum(x.band == "late" for x in items), sum(x.band == "today" for x in items),
            len(items))


def people_by_urgency(people: list, items: dict) -> list:
    """Who needs the operator most first: most late, then most due today, then most
    open, then by name."""
    def key(p):
        late, today, n = person_counts(items.get(p.id, []))
        return (-late, -today, -n, unicodedata.normalize("NFKD", p.name.lower()), p.id)
    return sorted(people, key=key)


def _band_head(band: str, today: date) -> tuple[str, str]:
    return {"late": ("LATE", HEX["over"]), "today": ("TODAY", HEX["soon"]),
            "week": (f"THIS WEEK · to Sun {_week_end(today).day}", HEX["hd"]),
            "later": ("LATER", HEX["hd"]), "nodate": ("NO DATE", HEX["mut"])}[band]


def _person_when(d: date | None, today: date, board: Board, task: Task) -> tuple[str, str]:
    return ("—", HEX["dim"]) if d is None else _agenda_when(d, today, board, task)


def _line(*parts, w: int) -> Text:
    """One row of plain pieces — `(text, style)` or a Text — cut and padded to `w`."""
    t = Text(no_wrap=True)
    for p in parts:
        t.append_text(p) if isinstance(p, Text) else t.append(*p)
    t.truncate(w, pad=True)
    return t


def progress_box(items: list[PersonItem], w: int) -> list[Text]:
    """B's progress box, three rows at most `w` cells: a block per open task —
    red late, amber today, grey the rest — then `N late · N today · N open`."""
    late, today, n = person_counts(items)
    inner = Text(no_wrap=True)
    if n:
        bar = min(n, max(1, w - 30))           # a long list keeps its words: blocks are cut
        k_late, k_today = min(late, bar), min(today, max(0, bar - late))
        inner.append("█" * k_late, HEX["over"])
        inner.append("█" * k_today, HEX["soon"])
        inner.append("█" * (bar - k_late - k_today), HEX["later"])
        inner.append("  ")
        words = ([(f"{late} late", f"b {HEX['over']}")] if late else []) \
            + ([(f"{today} today", f"b {HEX['soon']}")] if today else []) + [(f"{n} open", HEX["hd"])]
        for i, (word, style) in enumerate(words):
            if i:
                inner.append(" · ", HEX["dim"])
            inner.append(word, style)
    else:
        inner.append("nothing open", HEX["dim"])
    bw = max(4, min(w, inner.cell_len + 4))
    inner.truncate(bw - 4, pad=True)
    frame = HEX["frame"]
    return [Text("╭" + "─" * (bw - 2) + "╮", frame),
            Text.assemble(("│ ", frame), inner, (" │", frame)),
            Text("╰" + "─" * (bw - 2) + "╯", frame)]


def _task_rows(items: list[PersonItem], sel: int | None, w: int, handle: str, people: dict,
               today: date) -> tuple[list[Text], int, list]:
    """The banded rows of one person's tasks: a band head, then per task its row
    (cursor, the board's chip, the title, from 78 cells the project, the due) and,
    under it, the note line that mentions the person between quotes (C's context).
    Returns the rows, the cursor's row and, per row, `("task" | "quote", i)` or None."""
    rows: list[Text] = []
    kinds: list = []
    cur_row, band = 0, None
    chip_w = 10 if w >= 70 else 9
    pw = 18 if w >= 78 else 0
    for i, it in enumerate(items):
        if it.band != band:
            band = it.band
            lab, col = _band_head(band, today)
            if rows:
                rows.append(Text(" " * w))
                kinds.append(None)
            rows.append(_line((lab, f"b {col}"), (" " + "─" * w, HEX["frame"]), w=w))
            kinds.append(None)
        on = sel == i
        if on:
            cur_row = len(rows)
        when, wcol = _person_when(it.due, today, it.board, it.task)
        tw = max(1, w - 2 - chip_w - 1 - (pw + 1 if pw else 0) - 8)
        pieces: list = [("▶ " if on else "  ", HEX["accent"]),
                        (fit(f" {it.board_name}", chip_w),
                         f"b #0d1117 on {board_hex(it.colour)}")]
        if it.task.milestone:            # the mark before the title, in its class
            glyph, style, _chip = milestone_mark(it.task, it.board, today)  # colour
            pieces.append((" " + glyph + " ", HEX[style]))
            tw = max(1, tw - 2)          # the title gives up two cells
        pieces.append((fit(it.task.title, tw), f"b {HEX['bright']}" if on else HEX["ink"]))
        pieces += [(" " + fit(it.project, pw), HEX["dim"])] if pw else []
        pieces.append((f"{when:>8}", wcol))
        r = _line(*pieces, w=w)
        if on:                              # the cursor's band, around the chip (it keeps its hue)
            r.stylize("on #16202c", 0, 2)
            r.stylize("on #16202c", 2 + chip_w)
        rows.append(r)
        kinds.append(("task", i))
        quote = mention_line(it.task.notes, handle)
        if quote:
            ctx = Text(" " * (3 + chip_w), no_wrap=True)
            ctx.append("“", HEX["dim"])
            ctx.append_text(notes_text(quote, people))
            ctx.append("”", HEX["dim"])
            ctx.truncate(w, overflow="ellipsis", pad=True)
            rows.append(ctx)
            kinds.append(("quote", i))
    if not items:
        rows.append(_line(("  nothing open with this person", HEX["mut"]), w=w))
        kinds.append(None)
    return rows, cur_row, kinds


def _scroll_tasks(trs: list[Text], kinds: list, cur: int, follow: bool, room: int,
                  w: int) -> list[Text]:
    """`room` rows of the task list: from the top, or around the cursor's task and its
    quote when `follow`; never a quote without its task above it, and when tasks lie
    below, the last row says how many (`↓ N more below`, ux UX-5)."""
    def quote(i: int) -> bool:
        return kinds[i] is not None and kinds[i][0] == "quote"

    if len(trs) <= room:
        return trs
    avail = max(1, room - 1)                      # one row for the marker
    # the window ends on the cursor's task and its quote (code review CR-1 of increment
    # 004: moving the top up to dodge an orphan quote cut the cursor's own quote)
    end = max(avail, cur + 2) if follow else avail
    if end >= len(trs):                           # the rest fits whole: no marker
        top = len(trs) - room
        return ([Text(" " * w)] + trs[top + 1:]) if quote(top) else trs[top:]
    top = end - avail
    rows = trs[top:end]
    if quote(top):
        rows[0] = Text(" " * w)                   # a quote without its task is not shown
    below = sum(1 for k in kinds[end:] if k is not None and k[0] == "task")
    return rows + [_line((f"  ↓ {below} more below", HEX["dim"]), w=w)]


PEOPLE_TITLE = "PEOPLE · directory"     # D4: view 9 is the team's `People`


def render_people_directory(people: list, items: dict, sel: int, pane: str, row: int,
                            today: date, width: int, height: int,
                            directory: dict | None = None) -> Text:
    """The `@` view's rows (without its key row), each exactly `width` cells: the
    head, then two panes — the people (name and `▲late ●today open`, the role
    under it; `people` already ordered) and the chosen person's work: name and
    role, the note, the progress box, then their open tasks of every board, banded,
    each with its mentioning note line, scrolled to keep the cursor's task on
    screen. `pane` is "people" or "tasks"; `items` maps a handle to its
    `PersonItem`s; `directory` (handle → Person) draws the quoted mentions. Every name, role, note and
    board string is a plain Text piece cut with `fit`, never markup."""
    inner = max(1, width)
    directory = directory or {}
    head = Text(no_wrap=True)
    head.append("◆ " + PEOPLE_TITLE, f"bold {HEX['bright']}")
    head.append("  who do I owe what · every board", HEX["mut"])
    right = f"{len(people)} in the directory · tasks read-only"
    if head.cell_len + len(right) + 1 > inner:
        right = f"{len(people)} {'person' if len(people) == 1 else 'people'} · tasks read-only"
        if head.cell_len + len(right) + 1 > inner:      # 80 columns: the subtitle shortens
            head = Text("◆ " + PEOPLE_TITLE, f"bold {HEX['bright']}", no_wrap=True)
            head.append("  who do I owe what", HEX["mut"])
    head.append(" " * max(1, inner - head.cell_len - len(right)))
    head.append(right, HEX["dim"])
    out = [head, Text(" " * inner)]
    body_h = max(1, height - 2)
    if not people:
        out += [_line(("  No one in the directory yet.", HEX["ink"]), w=inner),
                _line(("  n adds a person · an @ in a task's notes mentions one",
                       HEX["mut"]), w=inner)]
    else:
        sel = max(0, min(sel, len(people) - 1))
        lw = 32 if inner >= 100 else 24
        rw = max(10, inner - lw - 3)
        left: list[Text] = []
        for i, p in enumerate(people):
            on = i == sel
            late, today_n, n = person_counts(items.get(p.id, []))
            ct = Text(no_wrap=True)
            ct.append(f"▲{late}" if late else "  ", f"b {HEX['over']}")
            ct.append(" ")
            ct.append(f"●{today_n}" if today_n else "  ", f"b {HEX['soon']}")
            ct.append(" ")
            ct.append(f"{n:>2}", HEX["hd"])
            # the cursor of the pane `↑↓` does not move is dimmed (ux UX-6)
            nm = _line(("▶ " if on else "  ", HEX["accent" if pane == "people" else "dim"]),
                       (fit(p.name, lw - 3 - ct.cell_len), f"b {HEX['bright']}" if on else HEX["ink"]),
                       " ", ct, w=lw)
            rl = _line(("  " + fit(p.role, lw - 2), HEX["dim"]), w=lw)
            if on:
                bg = "on #16202c" if pane == "people" else "on #121a24"
                nm.stylize(bg)
                rl.stylize(bg)
            left += [nm, rl]
        top_l = max(0, min(2 * sel - body_h + 2, len(left) - body_h))
        left = left[top_l:]
        per = people[sel]
        mine = items.get(per.id, [])
        right_rows = [_line((per.name, f"b {HEX['pink']}"), ("  " + per.role, HEX["hd"]), w=rw),
                      _line((per.note or "no note", HEX["mut"] if per.note else HEX["dim"]), w=rw)]
        right_rows += progress_box(mine, rw)
        right_rows.append(Text(" " * rw))
        trs, cur, kinds = _task_rows(mine, row if pane == "tasks" else None, rw, per.id,
                                     directory, today)
        right_rows += _scroll_tasks(trs, kinds, cur, pane == "tasks",
                                    max(1, body_h - len(right_rows)), rw)
        for y in range(body_h):
            lft = left[y] if y < len(left) else Text(" " * lw)
            rgt = right_rows[y] if y < len(right_rows) else Text(" " * rw)
            out.append(Text.assemble(lft, (" │ ", HEX["frame"]), rgt))
    text = Text()
    for i, t in enumerate(out[:max(1, height)]):
        t = t.copy()
        t.truncate(inner)
        t.pad_right(inner - t.cell_len)
        if i:
            text.append("\n")
        text.append_text(t)
    return text


# ---------------------------------------------------------------------------
# Added list (Inc L, the added-order list view — `N`)
# ---------------------------------------------------------------------------
# Group V owns the rows, the inference, the order and the whole body of the
# list view. The six interface nodes (`added_rows`, `added_moment`,
# `added_order`, `first_created`, `state_boxes`, `render_added_list`) carry the
# contracts of graph-interfaces.cw.md; the `_added_*` helpers and
# `added_time_label` / `added_source_line` / `_one_line` are this group's
# internals. Everything shown to the user is built from plain `Text` pieces
# (`Text.append(str, style)`), never a markup parser, because titles and names
# read from hand-edited files may hold Rich markup (LLR-4303.20), and a tab or
# newline inside a single-line piece would split the body row and shift the
# whole layout (P-V-9).

ADDED_LEGEND = "  ·  time = created  ≈ = history  ? = unknown"


class AddedRow(NamedTuple):
    """One listed task with everything the list needs to place and draw it
    (graph-interfaces.cw.md `[Data: AddedRow]`): `lane` indexes the lanes and
    the screen's `ids` (open_on_board needs `ids[lane]`), `source` is one of
    `"c"` (created), `"h"` (history birth) and `"?"` (unknown), `pos` is the
    task's file position, and `at` is its added moment (`None` when unknown)."""
    task: Task
    lane: int
    bname: str
    bcolour: str
    board: Board
    source: str
    at: datetime | None
    pos: int


def added_moment(value: object) -> datetime | None:
    """A `created`/birth-`at` value as its added moment, or `None` when it is
    not valid (Inc L, LLR-4304.8, LLR-4304.13). A string `datetime.fromisoformat`
    parses to a NAIVE datetime is the moment; an offset-aware result is not
    valid (ARCH-3: no conversion, the app writes only naive local stamps — a
    `astimezone()` here would fail on Windows for years before 1970 and at the
    bounds, P-V-2), and anything else — `None`, a non-string, an unparseable
    string — is `None`. Never raises."""
    if not isinstance(value, str):
        return None
    try:
        m = datetime.fromisoformat(value)
    except ValueError:
        return None
    return m if m.tzinfo is None else None


def state_boxes(phases: list[str], phase: str) -> str:
    """The state column for one row (HLR-4305, LLR-4305.1, LLR-4305.2): one box
    per phase of the task's board, `■` up to and including the task's phase and
    `□` for each later phase; a board with more than 8 phases is drawn as 8
    boxes with `ceil(8 × (index + 1) / phases)` filled. `phases` is never empty
    (`Board.__init__` falls back to `DEFAULT_PHASES`), so `n >= 1`."""
    n = len(phases)
    i = phases.index(phase) if phase in phases else 0
    if n <= 8:
        return "■" * (i + 1) + "□" * (n - i - 1)
    f = math.ceil(8 * (i + 1) / n)
    return "■" * f + "□" * (8 - f)


def added_rows(lanes: list[tuple[str, str, Board | None, str]]) -> list[AddedRow]:
    """One `AddedRow` per task of every lane whose board is not None, archived
    tasks included, in lane order then file position (LLR-4303.5, LLR-4304.1,
    LLR-4304.2, LLR-4304.3). Per board, births map each task id to its FIRST
    birth `at` — the first `history.read` record with `from` None whose `task`
    is a str (LLR-4304.12 widened: the read is guarded for `OSError`,
    `ValueError` — a non-UTF-8 byte, P-V-1 — and `RecursionError` — a deeply
    nested line, SEC-2 — so one stray history file never crashes `N`). Per task
    the added moment is its valid `created` (source `c`), else its first birth
    (source `h`), else unknown (source `?`); the birth lookup runs only for a
    str id, so a list/dict id is unhashable and never reaches a dict lookup
    (SEC-3, LLR-4304.17). Never writes; never sets `task.created`."""
    out: list[AddedRow] = []
    for li, (name, colour, board, _state) in enumerate(lanes):
        if board is None:
            continue
        try:
            recs, _skip = history.read(board.path)
        except (OSError, ValueError, RecursionError):
            recs = []
        births: dict = {}
        for r in recs:
            # the first VALID birth record per id (LLR-4304.2, CR-1): an
            # offset-aware or garbage `at` must not hide a later valid one
            if (r.get("from") is None and isinstance(r.get("task"), str)
                    and r["task"] not in births and added_moment(r.get("at")) is not None):
                births[r["task"]] = r["at"]
        for pos, t in enumerate(board.tasks):
            m = added_moment(t.created)
            if m is not None:
                out.append(AddedRow(t, li, name, colour, board, "c", m, pos))
                continue
            birth = births.get(t.id) if isinstance(t.id, str) else None
            m = added_moment(birth)
            if m is not None:
                out.append(AddedRow(t, li, name, colour, board, "h", m, pos))
            else:
                out.append(AddedRow(t, li, name, colour, board, "?", None, pos))
    return out


def added_order(rows: list[AddedRow], newest: bool, show_archived: bool) -> list[AddedRow]:
    """The listed rows in display order (LLR-4304.4, LLR-4304.5, LLR-4304.6):
    archived rows dropped unless `show_archived` (LLR-4306.1); oldest-first is
    every unknown row — sorted by `(lane, pos)`, board order then file position
    — before every dated row — sorted by `(at, lane, pos)`; `newest` is the
    exact reverse. The explicit `(lane, pos)` tie-breaks stay even though
    `added_rows` emits lane-major order: they make the order independent of that
    contract, and the hand-shuffled inputs of TC-4364/TC-4365 pin them
    (ARCH-1)."""
    rows = [r for r in rows if show_archived or not r.task.archived]
    unk = sorted((r for r in rows if r.at is None), key=lambda r: (r.lane, r.pos))
    dat = sorted((r for r in rows if r.at is not None), key=lambda r: (r.at, r.lane, r.pos))
    old = unk + dat
    return old[::-1] if newest else old


def first_created(rows: list[AddedRow]) -> datetime | None:
    """The earliest `at` among rows whose source is `c`, else `None`
    (LLR-4304.10, LLR-4304.11). The input is every task the list read —
    archived included, so a stamp that only lives on an archived task still
    heads the unknown rows `BEFORE <its date> · ?` rather than `BEFORE ANY
    RECORD · ?` (ARCH-8)."""
    return min((r.at for r in rows if r.source == "c"), default=None)


# ---- group V internals ----------------------------------------------------

def _one_line(s: object) -> str:
    """`str(s)` with every `\\r`, `\\n` and `\\t` drawn as one space
    (LLR-4303.8, LLR-4303.20): a title or name from a hand-edited file keeps
    tab/newline through `strip_controls`, and one inside a body line would
    split it and shift the whole layout (P-V-9)."""
    return str(s).replace("\r", " ").replace("\n", " ").replace("\t", " ")


def _added_day_label(day: date, today: date) -> str:
    """A day header: `TODAY`, `YESTERDAY`, else the date as `%a %b %d` upper
    case (zero-padded day, as LLR-4303.9 writes); a day after today (a created
    stamped ahead of the clock) keeps its date."""
    if day == today:
        return "TODAY"
    if day == today - timedelta(days=1):
        return "YESTERDAY"
    return f"{day:%a %b %d}".upper()


def _added_plan(rows: list[AddedRow], today: date, first: datetime | None) -> list[tuple[int, str]]:
    """The list area's line plan, O(len(rows)) and no `Text` built
    (LLR-4303.9, LLR-4304.11). One pass marks, per calendar date of a dated
    row, whether EVERY row of that date is source `h` (`hist_only`); a second
    pass emits `(-1, label)` whenever the row's day key differs from the
    previous row's, then `(i, "")`. A date known only from history ends ` ≈`;
    unknown rows sit under `BEFORE <first created date> · ?` (never `%-d`,
    P-V-4), or `BEFORE ANY RECORD · ?` when no created is known."""
    hist_only: dict = {}
    for r in rows:
        if r.at is not None:
            k = r.at.date()
            hist_only[k] = hist_only.get(k, True) and r.source == "h"
    unk = ("BEFORE " + _md(first).upper() + " · ?") if first else "BEFORE ANY RECORD · ?"
    plan: list[tuple[int, str]] = []
    last: object = object()
    for i, r in enumerate(rows):
        key = r.at.date() if r.at is not None else None
        if key != last:
            if key is None:
                lab = unk
            else:
                lab = _added_day_label(key, today) + (" ≈" if hist_only[key] else "")
            plan.append((-1, lab))
            last = key
        plan.append((i, ""))
    return plan


def added_time_label(row: AddedRow) -> tuple[str, str]:
    """A row's time label and its style (LLR-4304.9): the moment's `HH:MM` for
    source `c`, `≈HH:MM` for `h`, `?` for `?`; the row pads it to 7 cells."""
    if row.source == "c":
        return f"{row.at:%H:%M}", HEX["ink"]
    if row.source == "h":
        return f"≈{row.at:%H:%M}", HEX["mut"]
    return "?", HEX["dim"]


def _added_row(row: AddedRow, on: bool, sw: int, lw: int) -> Text:
    """One list row, exactly `lw` cells (LLR-4303.8, LLR-4305.3, LLR-4305.4):
    the cursor mark `▶`/space, the time label in 7 cells, the state column
    (`■` run in ink, `□` run in dim — no other style, LLR-4305.4) padded to the
    widest `sw`, a space, `▍` in the task's project hue, then the title clipped
    to the cells left; an archived title dims (LLR-4306.5)."""
    t = Text(no_wrap=True)
    t.append("▶" if on else " ", HEX["accent"])
    lab, st = added_time_label(row)
    t.append(fit(lab, 7), st)
    boxes = state_boxes(row.board.phases, row.task.phase)
    k = boxes.count("■")
    t.append(boxes[:k], HEX["ink"])
    t.append(boxes[k:], HEX["dim"])
    t.append(" " * (sw - len(boxes)) + " ")
    t.append("▍", HEX[project_color(row.board, row.task)])
    tw = max(0, lw - 10 - sw)
    if row.task.archived:
        st = f"b {HEX['dim']}" if on else HEX["dim"]
    else:
        st = f"b {HEX['ink']}" if on else HEX["hd"]
    t.append(clip(_one_line(row.task.title), tw), st)
    t.truncate(lw)
    t.pad_right(lw - t.cell_len)
    return t


def _added_head(n: int, newest: bool, show_archived: bool, hidden: int,
                unread: int, width: int) -> Text:
    """The head row (LLR-4304.14, LLR-4303.6, LLR-4306.6): `ADDED`, the row
    count and `every board`, the order word, the legend, then the tail — the
    not-read boards and the archived count/shown piece, which the row always
    ENDS with. When it does not fit (below ~70 cells), `every board · ` drops
    first, then the legend is clipped or omitted, so the order word and the
    counts survive (P-V-6)."""
    tail: list[tuple[str, str]] = []
    if unread:
        tail.append((f" · {unread} board{'s' if unread != 1 else ''} not read", HEX["soon"]))
    if show_archived:
        tail.append((" · archived shown", HEX["mut"]))
    elif hidden > 0:
        tail.append((f" · {hidden} archived hidden", HEX["mut"]))
    a = ("ADDED", f"b {HEX['accent']}")
    b = f"  {n} task{'s' if n != 1 else ''} · every board · "
    c = ("newest first" if newest else "oldest first", f"b {HEX['ink']}")
    tl = sum(vis(x) for x, _s in tail)
    if vis(a[0]) + vis(b) + vis(c[0]) + vis(ADDED_LEGEND) + tl > width:
        b = f"  {n} task{'s' if n != 1 else ''} · "
    room = width - vis(a[0]) - vis(b) - vis(c[0]) - tl
    leg = ADDED_LEGEND if room >= vis(ADDED_LEGEND) else (clip(ADDED_LEGEND, room) if room >= 20 else "")
    t = Text(no_wrap=True)
    t.append(*a)
    t.append(b, HEX["mut"])
    t.append(*c)
    t.append(leg, HEX["dim"])
    for x, s in tail:
        t.append(x, s)
    t.truncate(width, overflow="ellipsis")
    t.pad_right(width - t.cell_len)
    return t


def added_source_line(row: AddedRow, first: datetime | None) -> str:
    """The pane's source line (LLR-4304.10, LLR-4304.15): where the added
    moment is known from — the created field, the first history birth, or
    unknown (named by file position and board when the list read no created)."""
    if row.source == "c":
        return f"added {row.at:%a %b %d · %H:%M} · the created field"
    if row.source == "h":
        return f"added ≈ {row.at:%a %b %d · %H:%M} · from history.jsonl"
    where = f"#{row.pos + 1} in {_one_line(row.bname)}'s board file"
    return f"added: unknown, before {_md(first)} · {where}" if first else f"added: unknown · {where}"


def _added_meta(row: AddedRow, people: dict, today: date, rw: int) -> list[Text]:
    """The pane's meta line(s) (LLR-4303.11, LLR-4306.7): the phase (done /
    first-phase / otherwise), `archived`, the priority, the start→due dates when
    set (overdue and due-today coloured only while open), the milestone mark,
    the `@people`, and the link/image counts. Pieces are packed greedily into
    lines of at most `rw` cells with two spaces between them, a piece never
    split (one wider than `rw` is clipped) — one line at 118x30, two at 80x24
    (P-V-3)."""
    t, b = row.task, row.board
    done = b.is_done(t)
    ps = [(t.phase, HEX["done"] if done else HEX["mut"] if b.phase_index(t) == 0 else HEX["sky"])]
    if t.archived:
        ps.append(("archived", HEX["dim"]))
    ps.append({"high": ("▲ high", HEX["rose"]),
               "low": ("▽ low", HEX["dim"])}.get(t.priority, ("· normal", HEX["dim"])))
    s, d = parse_iso(t.start_date), parse_iso(t.due_date)
    if s or d:
        txt = f"{_md(s)}→{_md(d)}" if s and d else (f"due {_md(d)}" if d else f"from {_md(s)}")
        st = HEX["mut"]
        if d and not done:
            st = HEX["over"] if d < today else HEX["soon"] if d == today else HEX["mut"]
        ps.append((txt, st))
    if t.milestone:
        glyph, style, _chip = milestone_mark(t, b, today)
        cls = (getattr(b, "marks", None) or {}).get(t.mark or "")
        ps.append((f"{glyph} {_one_line(cls.name) if cls is not None else 'milestone'}", HEX[style]))
    names = mention_names(t, people or {})
    if names:
        ps.append((" ".join("@" + _one_line(n) for n in names), f"b {HEX['pink']}"))
    if t.urls:
        ps.append((f"↗ {len(t.urls)}", HEX["mut"]))
    if t.images:
        ps.append((f"▤ {len(t.images)}", HEX["mut"]))
    lines: list[Text] = []
    cur: Text | None = None
    for x, st in ps:
        x = clip(x, rw)
        if cur is not None and cur.cell_len + 2 + vis(x) <= rw:
            cur.append("  ")
            cur.append(x, st)
            continue
        cur = Text(no_wrap=True)
        cur.append(x, st)
        lines.append(cur)
    return lines


def _added_pane(row: AddedRow, first: datetime | None, people: dict, today: date,
                rw: int, room: int) -> tuple[list[Text], bool]:
    """The detail pane for the cursor's ONE task (LLR-4303.10, LLR-4303.12,
    LLR-4303.13, LLR-4303.20, LLR-4304.17): the title, the project · board chip,
    the meta line(s), the source line (wrapped, never clipped), a rule, then
    the notes through `notes_text` wrapped to `rw`, then each URL, each image
    file name and `after:` with the titles of the tasks it waits on (a non-str
    id resolves no link, SEC-3). The note is cut BEFORE any markup or wrap: at
    most `room × (rw + 1)` characters reach `notes_text`, so a multi-megabyte
    note costs a slice, not a wrap on every paint (SEC-4 / A-3); `cut` reports
    whether it was cut. `([], False)` when `rw <= 0`."""
    if rw <= 0:
        return [], False
    t, b = row.task, row.board
    out = [Text(clip(_one_line(t.title), rw), f"b {HEX['ink']}")]
    p = b.project_by_id(t.project_id)
    bpart = clip(_one_line(row.bname), max(1, rw // 2))
    ppart = clip(_one_line(p.name if p else "Inbox"), max(1, rw - 3 - vis(bpart)))
    chip = Text(no_wrap=True)
    chip.append(ppart, HEX[project_color(b, t)])
    chip.append(" · ", HEX["dim"])
    chip.append(bpart, board_hex(row.bcolour))
    out.append(chip)
    out.extend(_added_meta(row, people, today, rw))
    src = Text(added_source_line(row, first), HEX["dim"] if row.source == "?" else HEX["mut"])
    out.extend(src.wrap(_SEARCH_CONSOLE, rw, overflow="fold"))
    out.append(Text("─" * rw, HEX["frame"]))
    n = (t.notes or "").strip("\n")
    nroom = max(0, room - len(out))
    cap = nroom * (rw + 1)
    cut = len(n) > cap
    n = n[:cap]
    nt = notes_text(n, people) if n.strip() else Text("no notes", HEX["dim"])
    out.extend(nt.wrap(_SEARCH_CONSOLE, rw, overflow="fold"))
    for u in t.urls:
        out.append(Text(clip("↗ " + _one_line(u), rw), HEX["cyan"]))
    for im in t.images:
        out.append(Text(clip("▤ " + _one_line(Path(im).name), rw), HEX["mut"]))
    if t.depends_on:
        titles = {x.id: x.title for x in b.tasks if isinstance(x.id, str)}
        out.append(Text(clip("after: " + ", ".join(_one_line(titles.get(d, d)) for d in t.depends_on), rw),
                        HEX["mut"]))
    return out, cut


def _added_top(plan: list[tuple[int, str]], sel: int, room: int) -> int:
    """The scroll window, a pure function of the cursor (LLR-4303.15): `si` is
    the plan index of the cursor's row, and `top = max(0, min(si - room + 1,
    len(plan) - room))` — the cursor's line is the last visible one once it
    passes the first page, and the window never runs past the plan's end (the
    formula of `render_all_agenda`, P-V-8)."""
    si = next((k for k, (i, _l) in enumerate(plan) if i == sel), 0)
    return max(0, min(si - room + 1, len(plan) - room))


def render_added_list(rows: list[AddedRow], sel: int, newest: bool,
                      show_archived: bool, hidden: int, unread: int,
                      first: datetime | None, today: date, people: dict,
                      width: int, height: int) -> Text:
    """The whole body above the key row (HLR-4303, LLR-4303.7, LLR-4303.8,
    LLR-4303.9, LLR-4303.10, LLR-4303.15, LLR-4303.17, LLR-4305.3,
    LLR-4304.14, LLR-4306.6): `height` lines of at most `width` cells — line 0
    the head, line 1 blank, then `height - 2` lines of list (left `lw` cells) +
    ` │ ` + detail pane. `rows` arrive ordered and filtered (`added_order`);
    `sel` indexes them. Pure: reads its inputs, writes nothing."""
    width = max(1, width)
    lw = 46 if width >= 100 else 34
    rw = max(0, width - lw - 3)
    room = max(0, height - 2)
    lines = [_added_head(len(rows), newest, show_archived, hidden, unread, width), Text(" " * width)]
    left: list[Text] = []
    right: list[Text] = []
    if rows:
        sel = max(0, min(sel, len(rows) - 1))
        sw = max(min(8, len(r.board.phases)) for r in rows)
        plan = _added_plan(rows, today, first)
        top = _added_top(plan, sel, room)
        for i, lab in plan[top:top + room]:
            if i < 0:
                st = f"b {HEX['dim']}" if lab.startswith("BEFORE ") else f"b {HEX['hd']}"
                # a span, not the Text's base style: a base style would run on
                # over the separator and the pane appended to this line (E4 seam)
                left.append(Text.assemble((fit(lab, lw), st)))
            else:
                left.append(_added_row(rows[i], i == sel, sw, lw))
        right, cut = _added_pane(rows[sel], first, people, today, rw, room)
        if cut:
            # A-3 / SEC-4: the note was cut before the wrap, so its real length
            # is unknown — no count, just the dim tail.
            right = right[:min(len(right), max(0, room - 1))]
            right.append(Text(clip("… more lines", rw), HEX["dim"]))
        elif len(right) > room:
            more = len(right) - room + 1
            right = right[:room - 1] + [Text(clip(f"… {more} more lines", rw), HEX["dim"])]
    else:
        left.append(Text.assemble((fit("no tasks to list", lw), HEX["dim"])))
    for k in range(room):
        ln = left[k].copy() if k < len(left) else Text(" " * lw)
        ln.append(" │ ", HEX["frame"])
        if k < len(right):
            rr = right[k].copy()
            rr.no_wrap = True
            rr.truncate(rw, overflow="ellipsis")
            ln.append_text(rr)
        ln.truncate(width)
        ln.pad_right(width - ln.cell_len)
        lines.append(ln)
    out = Text()
    for k, ln in enumerate(lines[:max(1, height)]):
        if k:
            out.append("\n")
        out.append_text(ln)
    return out
