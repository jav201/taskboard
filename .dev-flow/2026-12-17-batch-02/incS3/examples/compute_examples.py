"""Compute the status-line examples quoted in incS3/01-requirements.md.

Mirrors the incS3 ruling for the one status line (A8, US-5653):

* the seat: one row of height 1 inside `#statusbar`, under the ribbon clock
  row and above the key bar; the statusbar becomes 3 rows (the shipped
  `taskboard.tcss` `#statusbar` height is read here, plus the new status row);
* the content width: the screen width less the one-cell padding on each side
  (the same `padding: 0 1` the ribbon and the key bar carry in the stylesheet);
* the outcome line: an outcome text cleaned through the pad's one control rule
  (`models.strip_controls`) with each tab or newline replaced by one space, the
  suffix ` · u undo` when undo is true, measured in display cells (`views.vis`,
  Rich `cell_len`), the outcome cut to the room the suffix leaves with `…` as
  its last cell (`views.clip`, the same `set_cell_size` + `…` rule the board
  uses, so a wide glyph is never split), and the suffix kept whole;
* the clock row: the shipped `Ribbon.update_clock` markup at a frozen instant,
  parsed to plain text and measured in cells;
* the cascade outcome: the shipped `_cascade_toast` on a small board with the
  ` · u undo` segment removed (the status line adds it back as the suffix),
  measured against the status-line outcome room (content width - 9) so the
  ladder degrades before the line formatter cuts (E3-S3-2), including a rung
  in the two-cell band at 118 and 80 columns;
* the moved outcomes' example lines (phase done, milestone set/clear including
  the moved/late variants, links, migration, offer, undo confirmations) as the
  app forms them, then run through the same line rule;
* the key bar and `app_bindings()` on the post-incS1 tree (incS1's `d`/`w`/`W`
  rows and `delete` shown `del`; E3-S3-5), unchanged by incS3;
* the resize cuts and wide-glyph/cell-width examples;
* the shared markup/control examples.

TODAY is the frozen 2026-12-11 (a Friday). Every width, row count, label, cut
and line quoted in the requirements is read from examples.json, never typed by
hand. The script imports the shipped modules read-only and edits nothing under
`taskboard/` or `tests/`.

Run from the repository root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-02/incS3/examples/compute_examples.py`
(paths resolve from this file; HOME is forced to a throwaway folder before any
taskboard import).
"""
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="incs3-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from rich.text import Text                                    # noqa: E402

from taskboard import app as app_module                       # noqa: E402
from taskboard import keymap                                  # noqa: E402
from taskboard import models                                  # noqa: E402
from taskboard import ribbon as ribbon_module                 # noqa: E402
from taskboard import views                                   # noqa: E402
from taskboard.models import (Board, Project, Task, plan_move,  # noqa: E402
                              strip_controls, MIGRATION_BACKUP, MILESTONE_BACKUP)

TODAY = date(2026, 12, 11)                 # a Friday (the frozen TODAY)
assert TODAY.weekday() == 4, "TODAY must be a Friday"

SUFFIX = " · u undo"
SCREEN_WIDTHS = (196, 194, 118, 80)
HALF_SPLIT = (194, 29)                     # the owner's half-split screen

# --- stylesheet facts: statusbar height and horizontal padding (read, not typed)
CSS_PATH = ROOT / "taskboard" / "taskboard.tcss"
CSS = CSS_PATH.read_text(encoding="utf-8")


def css_block(selector: str) -> str:
    m = re.search(re.escape(selector) + r"\s*\{(.*?)\}", CSS, re.S)
    assert m, selector
    return m.group(1)


sb_height = int(re.search(r"height:\s*(\d+)", css_block("#statusbar")).group(1))
ribbon_pad = re.search(r"padding:\s*(\d+)\s+(\d+)", css_block("Ribbon"))
assert ribbon_pad, "Ribbon padding rule missing"
STATUS_PAD = int(ribbon_pad.group(2)) * 2
new_statusbar_height = sb_height + 1       # clock row + the new status row + key bar


def clean_outcome(text: str) -> str:
    """The one-row control rule: strip_controls, then each tab/newline -> space."""
    s = strip_controls(text)
    return "".join(" " if c in "\t\n" else c for c in s)


def line_plain(text: str, undo: bool, width: int) -> str:
    """The status line's plain text at `width` cells (the incS3 ruling)."""
    body = clean_outcome(text)
    suffix = SUFFIX if undo else ""
    if width <= 0:
        return ""
    if undo and width >= views.vis(suffix):
        room = width - views.vis(suffix)
        shown = views.clip(body, room) if room > 0 else ""
        return shown + suffix
    return views.clip(body + suffix, width)


# --- the shipped clock row at a frozen instant (Ribbon.update_clock, read only)
class _FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(2026, 12, 11, 12, 34, 56)
        return cls(2026, 12, 11, 18, 34, 56, tzinfo=timezone.utc)


class _ClockProbe(ribbon_module.Ribbon):
    """A real Ribbon; only the screen write is stubbed (the census test's probe)."""

    def update(self, renderable="", **kw):
        self._last = renderable
        return None


_real_ribbon_datetime = ribbon_module.datetime
ribbon_module.datetime = _FixedDateTime
try:
    clock_markup = _ClockProbe().update_clock()
finally:
    ribbon_module.datetime = _real_ribbon_datetime
clock_plain = Text.from_markup(clock_markup).plain
clock_width = views.vis(clock_plain)

# --- widths: content = screen - padding, room = content - suffix
suffix_width = views.vis(SUFFIX)
widths = {}
for w in SCREEN_WIDTHS:
    content = w - STATUS_PAD
    widths[str(w)] = {
        "screen": w,
        "content": content,
        "suffix_cells": suffix_width,
        "outcome_room": content - suffix_width,
    }

# --- the half split budget: 29 rows less the statusbar
viewport_before = HALF_SPLIT[1] - sb_height
viewport_after = HALF_SPLIT[1] - new_statusbar_height

# --- the long outcome (cut at every width, suffix kept whole)
LONG_TITLE = ("Rebuild the invoicing export pipeline for the regional offices "
              "across every warehouse, subsidiary and distribution centre before "
              "the external audit begins in December and the quarterly reports "
              "are due to the board")
LONG_TEXT = f"{LONG_TITLE} done · kept on the gantt"
assert views.vis(LONG_TEXT) > widths["196"]["outcome_room"], "long example must cut at 196"
long_lines = {str(w): line_plain(LONG_TEXT, True, widths[str(w)]["content"])
              for w in SCREEN_WIDTHS}

LONG_NO_UNDO_TEXT = f"Undone — {LONG_TITLE} is back as it was."
assert views.vis(LONG_NO_UNDO_TEXT) > widths["196"]["content"]
long_no_undo_lines = {str(w): line_plain(LONG_NO_UNDO_TEXT, False, widths[str(w)]["content"])
                      for w in SCREEN_WIDTHS}

# --- a short outcome that fits everywhere
SHORT_TEXT = "Build component library done · kept on the gantt"
short_lines = {str(w): line_plain(SHORT_TEXT, True, widths[str(w)]["content"])
               for w in SCREEN_WIDTHS}

# --- wide glyphs: CJK title, measured in cells not codepoints
WIDE_TITLE = "重新设计发票导出流水线并覆盖所有区域办公室和子公司的审计准备工作"
WIDE_TEXT = f"{WIDE_TITLE} done · kept on the gantt"
assert views.vis(WIDE_TEXT) != len(WIDE_TEXT), "wide example must differ from codepoint length"
wide_80 = line_plain(WIDE_TEXT, True, widths["80"]["content"])
wide_118 = line_plain(WIDE_TEXT, True, widths["118"]["content"])
assert views.vis(wide_80) == widths["80"]["content"]
assert views.vis(wide_118) <= widths["118"]["content"]

# --- markup-like user text: rendered literally
MARKUP_TEXT = "[b]Fix[/b] [@click=app.quit]now[/]"
markup_plain = line_plain(MARKUP_TEXT, True, widths["118"]["content"])

# --- control characters / CRLF / tab: one row, controls gone
CONTROL_RAW = "Fix\r\nbug\x07\tnow"
control_cleaned = clean_outcome(CONTROL_RAW)
control_line = line_plain(CONTROL_RAW, False, widths["118"]["content"])

# --- the cascade move outcome from the shipped _cascade_toast (no u undo segment)
tmp = Path(tempfile.mkdtemp(prefix="incs3-board-"))
proj = Project("Web", "sky")
task = Task("Build component library", proj.id, "Doing",
            start_date="2026-12-10", due_date="2026-12-10", id="t1")
board = Board([proj], [task], tmp / "board.json")
plan = plan_move(board, task.id, 0, 1, "push_delta", TODAY)


def cascade_raw(board_obj, task_obj, plan_obj, sd: int, screen_width: int) -> str:
    """The shipped ladder at `screen_width` cells (with the `u undo` segment)."""
    fake = SimpleNamespace(
        board=board_obj,
        screen=SimpleNamespace(size=SimpleNamespace(width=screen_width)),
        CASCADE_VERB=app_module.TaskboardApp.CASCADE_VERB,
        _short_title=app_module.TaskboardApp._short_title)
    return app_module.TaskboardApp._cascade_toast(fake, task_obj, plan_obj, sd)


def cascade_text_at(board_obj, task_obj, plan_obj, sd: int, screen_width: int) -> str:
    """incS3's ladder: no `u undo` segment, measured against the outcome room.

    Every shipped rung adds the 9-cell ` · u undo` segment, so calling the
    shipped ladder with the content width (= screen - 2) rejects exactly the
    rungs whose suffix-less text exceeds screen - 11 (the outcome room).
    """
    raw = cascade_raw(board_obj, task_obj, plan_obj, sd,
                      widths[str(screen_width)]["content"])
    assert " · u undo" in raw, raw
    text = raw.replace(" · u undo", "")
    assert views.vis(text) <= widths[str(screen_width)]["outcome_room"], (screen_width, text)
    return text


shipped_cascade = cascade_raw(board, task, plan, 0, 118)
assert " · u undo" in shipped_cascade, shipped_cascade
cascade_text = cascade_text_at(board, task, plan, 0, 118)
cascade_line = line_plain(cascade_text, True, widths["118"]["content"])
assert cascade_line.endswith(SUFFIX), cascade_line

# --- E3-S3-2: a ladder rung in the two-cell band (117/118 at 118; 79/80 at 80)
band_title = "T" * 17
band_dep = "D" * 25
band_proj = Project("Web", "sky", id="bp")
band_task = Task(band_title, band_proj.id, "Doing",
                 start_date="2026-12-10", due_date="2026-12-10", id="bt1")
band_dependent = Task(band_dep, band_proj.id, "Doing",
                      start_date="2026-12-11", due_date="2026-12-11",
                      depends_on=["bt1"], id="bd1")
band_anchor = Task("Anchor", band_proj.id, "Doing", due_date="2026-12-31", id="ba1")
band_board = Board([band_proj], [band_task, band_dependent, band_anchor],
                   tmp / "band.json")
for t in band_board.tasks:
    t.phase = band_board.phases[0]
band_plan = plan_move(band_board, "bt1", 0, 1, "push_delta", TODAY)
cascade_band = {"title": band_title, "dependent": band_dep}
for w in (118, 80):
    content = widths[str(w)]["content"]
    room = widths[str(w)]["outcome_room"]
    old_raw = cascade_raw(band_board, band_task, band_plan, 0, w)
    old_rung_cells = views.vis(old_raw)
    old_text = old_raw.replace(" · u undo", "")
    old_text_cells = views.vis(old_text)
    new_text = cascade_text_at(band_board, band_task, band_plan, 0, w)
    new_line = line_plain(new_text, True, content)
    assert old_rung_cells in (w - 1, w), (w, old_rung_cells)
    assert old_text_cells > room, (w, old_text_cells, room)
    assert views.vis(new_text) <= room, (w, new_text)
    assert new_line.endswith(SUFFIX), new_line
    cascade_band[str(w)] = {
        "old_rung_cells": old_rung_cells,
        "old_text_cells": old_text_cells,
        "outcome_room": room,
        "old_cut_line": line_plain(old_text, True, content),
        "text": new_text,
        "text_cells": views.vis(new_text),
        "line": new_line,
        "line_cells": views.vis(new_line),
    }

# --- milestone set/clear outcomes (shipped wording, shipped milestone_mark)
mproj = Project("Plat", "sky")
mtask = Task("Rate limiting", mproj.id, "Doing", start_date="2026-12-11",
             due_date="2026-12-11", id="m1")
mtask.milestone = True
mboard = Board([mproj], [mtask], tmp / "mboard.json")
glyph, _style, chip = views.milestone_mark(mtask, mboard, TODAY)
_md = views._md
milestone_set_text = (f"{views.clip(mtask.title, 40)} is a milestone · {glyph} {_md(TODAY)}"
                      " · shown on the gantt")
milestone_clear_text = f"{views.clip(mtask.title, 40)} is a task again"
# E3-S3-13: a set whose start differed from its due, and one with a late chip
mm_proj = Project("Plat", "sky", id="mp")
mm_task = Task("Rate limiting", mm_proj.id, "Doing", start_date="2026-12-11",
               due_date="2026-12-11", id="mm1", milestone=True)
mm_board = Board([mm_proj], [mm_task], tmp / "moved.json")
mm_glyph, _mm_style, mm_chip = views.milestone_mark(mm_task, mm_board, TODAY)
milestone_set_moved_text = (
    f"{views.clip(mm_task.title, 40)} is a milestone · {mm_glyph} Dec 11"
    " · start was Dec 9 · shown on the gantt")
ml_proj = Project("Plat", "sky", id="mlp")
ml_task = Task("Rate limiting", ml_proj.id, "Doing", start_date="2026-12-03",
               due_date="2026-12-03", id="ml1", milestone=True)
ml_board = Board([ml_proj], [ml_task], tmp / "late.json")
ml_glyph, _ml_style, ml_chip = views.milestone_mark(ml_task, ml_board, TODAY)
assert ml_chip.startswith("▲"), ml_chip
milestone_set_late_text = (
    f"{views.clip(ml_task.title, 40)} is a milestone · {ml_glyph} Dec 3"
    f" · start was Dec 1 · {ml_chip} · shown on the gantt")
mtask_done = Task("Rate limiting", mproj.id, "Doing", start_date="2026-12-11",
                  due_date="2026-12-11", id="m2", milestone=True)
mtask_done.phase = mboard.phases[-1]
mboard.tasks.append(mtask_done)
glyph_done, _style_done, chip_done = views.milestone_mark(mtask_done, mboard, TODAY)

# --- phase-done, links, migration/offer, undo confirmation outcomes
phase_kept_text = f"{task.title} done · kept on the gantt"
phase_counted_text = f"{task.title} done · counted in the ✓ rail"
phase_reached_text = f"{views.clip(mtask_done.title, 40)} reached · {glyph_done}{chip_done}"
link_added_text = "Launch new homepage waits on Crash reporting"
link_removed_text = "Launch new homepage no longer waits on Crash reporting"
links_migrated_text = f"Links migrated: 6 tasks · backup board.json{MIGRATION_BACKUP}"
links_migrated_one_text = f"Links migrated: 1 task · backup board.json{MIGRATION_BACKUP}"
milestones_converted_text = (f"Milestones: 2 converted · 1 no longer eligible · "
                             f"backup board.json{MILESTONE_BACKUP}")
undo_single_text = "Undone — Write the migration guide is back as it was."
undo_milestones_text = "Milestone conversion undone — the tasks are back as they were"
undo_migration_text = "Links migration undone — the old links now read as waits."
undo_template_text = "Template insert undone — 2 tasks removed"

# --- the key bar and app_bindings() on the post-incS1 tree (E3-S3-5)
# incS1's key seat (slice units 5-7): delete shows `del` with no `d` alias,
# `d`/`w`/`W` rows in the six task views. Applied in memory only; nothing
# under taskboard/ is written.
_SIX_VIEWS = ("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")


def _post_incs1_keymap(rows):
    out = []
    for k in rows:
        if k.action == "delete":
            out.append(keymap.Key("delete", "del", "delete", "Del",
                                  primary=True, group="task"))
            out.append(keymap.Key("d", "d", "due", "Due", primary=True,
                                  group="task", views=_SIX_VIEWS))
        elif k.action == "cascade_mode":
            # incS1's two week rows sit just before `m` in the merged seat
            out.append(keymap.Key("w", "w", "week_later", "Week later",
                                  group="date", views=_SIX_VIEWS))
            out.append(keymap.Key("W", "W", "week_earlier", "Week earlier",
                                  group="date", views=_SIX_VIEWS))
            out.append(k)
        else:
            out.append(k)
    return tuple(out)


if not any(k.action == "week_later" for k in keymap.KEYMAP):
    # The batch base predates incS1; on the merged tree (R-E3-3 order) the seat
    # already carries incS1's rows, so apply the model only when absent.
    keymap.KEYMAP = _post_incs1_keymap(keymap.KEYMAP)
keybar_width = widths["118"]["content"]
keybar_primary = keymap.key_bar_plain(keybar_width, "swimlanes", "primary")
keybar_more = keymap.key_bar_plain(keybar_width, "swimlanes", "more")
bindings = [{"keys": k.keys, "action": k.action, "label": k.label,
             "priority": k.priority} for k in keymap.KEYMAP]

o = {
    "today": TODAY.isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "status_padding_cells": STATUS_PAD,
    "statusbar": {
        "height_before": sb_height,
        "height_after": new_statusbar_height,
        "terminal": list(HALF_SPLIT),
        "viewport_rows_before": viewport_before,
        "viewport_rows_after": viewport_after,
    },
    "clock": {
        "plain": clock_plain,
        "width_cells": clock_width,
        "remaining_at_80": widths["80"]["content"] - clock_width,
        "remaining_at_118": widths["118"]["content"] - clock_width,
    },
    "suffix": SUFFIX,
    "widths": widths,
    "short": {
        "text": SHORT_TEXT,
        "undo": True,
        "lines": short_lines,
    },
    "long": {
        "text": LONG_TEXT,
        "undo": True,
        "lines": long_lines,
        "cell_widths": {k: views.vis(v) for k, v in long_lines.items()},
        "ends_with_suffix": {k: v.endswith(SUFFIX) for k, v in long_lines.items()},
    },
    "long_no_undo": {
        "text": LONG_NO_UNDO_TEXT,
        "undo": False,
        "lines": long_no_undo_lines,
        "cell_widths": {k: views.vis(v) for k, v in long_no_undo_lines.items()},
    },
    "wide": {
        "text": WIDE_TEXT,
        "undo": True,
        "line_80": wide_80,
        "cell_width_80": views.vis(wide_80),
        "codepoints_80": len(wide_80),
        "line_118": wide_118,
        "cell_width_118": views.vis(wide_118),
    },
    "markup": {
        "text": MARKUP_TEXT,
        "undo": True,
        "line": markup_plain,
        "cell_width": views.vis(markup_plain),
    },
    "control": {
        "raw": CONTROL_RAW,
        "cleaned": control_cleaned,
        "undo": False,
        "line": control_line,
    },
    "outcomes": {
        "cascade": {
            "shipped": shipped_cascade,
            "text": cascade_text,
            "line": cascade_line,
        },
        "cascade_band": cascade_band,
        "phase_kept": phase_kept_text,
        "phase_counted": phase_counted_text,
        "phase_reached": phase_reached_text,
        "milestone_set": milestone_set_text,
        "milestone_set_moved": milestone_set_moved_text,
        "milestone_set_late": milestone_set_late_text,
        "milestone_clear": milestone_clear_text,
        "link_added": link_added_text,
        "link_removed": link_removed_text,
        "links_migrated": links_migrated_text,
        "links_migrated_one": links_migrated_one_text,
        "milestones_converted": milestones_converted_text,
        "undo_single": undo_single_text,
        "undo_milestones": undo_milestones_text,
        "undo_migration": undo_migration_text,
        "undo_template": undo_template_text,
    },
    "keybar": {
        "tree": "post-incS1",
        "width": keybar_width,
        "primary": keybar_primary,
        "more": keybar_more,
    },
    "bindings": bindings,
    "colors": {
        "outcome": views.HEX["ink"],
        "suffix": views.HEX["mut"],
        "background": "#0b0f17",
        "accent": views.HEX["accent"],
        "over": views.HEX["over"],
        "soon": views.HEX["soon"],
    },
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
