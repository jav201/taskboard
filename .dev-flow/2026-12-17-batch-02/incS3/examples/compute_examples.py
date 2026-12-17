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
  ` · u undo` segment removed (the status line adds it back as the suffix);
* the moved outcomes' example lines (phase done, milestone, links, migration,
  offer, undo confirmations) as the app forms them, then run through the same
  line rule;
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
                              strip_controls)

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
fake_app = SimpleNamespace(board=board, screen=SimpleNamespace(size=SimpleNamespace(width=118)))
shipped_cascade = app_module.TaskboardApp._cascade_toast(fake_app, task, plan, 0)
assert " · u undo" in shipped_cascade, shipped_cascade
cascade_text = shipped_cascade.replace(" · u undo", "")
cascade_line = line_plain(cascade_text, True, widths["118"]["content"])
assert cascade_line.endswith(SUFFIX), cascade_line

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
links_migrated_text = "Links migrated: 6 tasks · backup board.json.links.bak"
links_migrated_one_text = "Links migrated: 1 task · backup board.json.links.bak"
milestones_converted_text = "Milestones: 2 converted · 1 no longer eligible · backup board.json.milestones.bak"
undo_single_text = "Undone — Write the migration guide is back as it was."
undo_milestones_text = "Milestone conversion undone — the tasks are back as they were"
undo_migration_text = "Links migration undone — the old links now read as waits."
undo_template_text = "Template insert undone — 2 tasks removed"

# --- the key bar at 118 (content width 116), unchanged rows
keybar_width = widths["118"]["content"]
keybar_primary = keymap.key_bar_plain(keybar_width, "swimlanes", "primary")
keybar_more = keymap.key_bar_plain(keybar_width, "swimlanes", "more")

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
        "phase_kept": phase_kept_text,
        "phase_counted": phase_counted_text,
        "phase_reached": phase_reached_text,
        "milestone_set": milestone_set_text,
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
        "width": keybar_width,
        "primary": keybar_primary,
        "more": keybar_more,
    },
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
