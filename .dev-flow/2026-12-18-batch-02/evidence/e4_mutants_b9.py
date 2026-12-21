#!/usr/bin/env python3
"""E4 mutant battery, batch 2026-12-18-batch-02, increments R0a (one palette on ctrl+p),
R0b (80x24 fixes, roadblock working days) and R1 (the action log).

Adapted from `dev-flow/scripts/mutant_runner_template.py` and batch 8's `e4_mutants_p2p3.py`: one
mutant at a time on a scratch copy of the tree, every anchor validated against the pristine file
BEFORE the battery, KILLED / SURVIVED / TIMEOUT / COMPILE-ERROR / ANCHOR-MISSING / NOT-APPLICABLE
(a timeout is a finding and never a kill), several scratch trees in parallel (one mutant per tree
at a time), the mutated Python file compiled first so a syntax error is never counted as a kill.

Each mutant is the minimal edit its requirement's NC (negative control) names, run against only
that requirement's tests (`-k tc_<n>` over the test files that name the TC).

usage:  python e4_mutants_b9.py validate
        python e4_mutants_b9.py run [--workers N] [--only KEY,KEY] [--fresh]
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]          # worktree root
PY = "/home/javierg/github/taskboard/.venv/bin/python"
SCRATCH = Path(os.environ.get("E4_SCRATCH", "/tmp/e4mut-b9"))
OUT_JSON = Path(__file__).with_name("e4-mutants-b9.json")
TIMEOUT = 300

TEST_FILES = sorted(str(p.relative_to(REPO)) for p in (REPO / "tests").glob("test_*.py"))

MUTANTS: list[dict] = []
AP, KM, MD, HI, MO, BO, VW, PV, TR, RM = (
    "taskboard/app.py", "taskboard/keymap.py", "taskboard/modals.py", "taskboard/history.py",
    "taskboard/models.py", "taskboard/boards.py", "taskboard/views.py", "taskboard/plan_view.py",
    "taskboard/tray.py", "README.md")


def M(req, nc, edits, tcs, group, serial=False, note="", ident=""):
    """edits: list of (file, old, new)."""
    MUTANTS.append(dict(req=req, nc=nc, edits=list(edits), tcs=list(tcs), group=group,
                        serial=serial, note=note, ident=ident))


def NA(req, nc, reason, group):
    MUTANTS.append(dict(req=req, nc=nc, edits=[], tcs=[], group=group, serial=False, note=reason,
                        na=True, ident=""))


# ====================================== R0a ==================================================
g = "R0a"
M("LLR-5901.1", "list only the rows live in the view", [(KM,
    "    return sorted(rows, key=lambda k: (not live(k), not (k.universal and live(k))))",
    "    return sorted([k for k in rows if live(k)], key=lambda k: (not live(k), not (k.universal and live(k))))")],
  [7001], g)
M("LLR-5901.2", "one space between key and name", [(AP,
    '            text = f"{key.show}  {key.label}"', '            text = f"{key.show} {key.label}"')], [7002], g)
M("LLR-5901.3", "keep the views tuple's own order", [(KM,
    "    seen = [v for v in _view_names() if v[0] in (key.views or ())]",
    "    seen = [v for m in (key.views or ()) for v in _view_names() if v[0] == m]")], [7003], g)
M("LLR-5901.4", "seat order alone", [(KM,
    "    return sorted(rows, key=lambda k: (not live(k), not (k.universal and live(k))))",
    "    return rows")], [7004], g)
M("LLR-5901.5", "re-list every command Textual offers", [(AP,
    "                 if c.title not in PALETTE_DROPPED]", "                 if True]")], [7005], g)
M("LLR-5901.6", "yield Textual's commands before the seat's", [(AP,
    """        for key, shown, text, help_, command in self._seat():
            tier = palette_tier(key, cleaned, folded)
            if tier:
                yield Hit(tier, shown, command, text=text, help=help_)
        for c in self._textual():
            tier = title_tier("", c.title, (), cleaned, folded)
            if tier:
                yield Hit(tier, Text(c.title), c.callback, text=c.title, help=c.help)
""",
    """        for c in self._textual():
            tier = title_tier("", c.title, (), cleaned, folded)
            if tier:
                yield Hit(tier, Text(c.title), c.callback, text=c.title, help=c.help)
        for key, shown, text, help_, command in self._seat():
            tier = palette_tier(key, cleaned, folded)
            if tier:
                yield Hit(tier, shown, command, text=text, help=help_)
""")], [7053], g)
M("LLR-5901.7", "list B Boards over the home", [(KM,
    '    rows = [k for k in KEYMAP if k.action != "command_palette"\n            and not (home and k.action == "boards")]',
    '    rows = [k for k in KEYMAP if k.action != "command_palette"]')], [7054], g)
M("LLR-5901.8", "hand the help line to Textual unescaped", [(AP,
    "escape_markup(help_) if help_ else None", "help_ if help_ else None")], [7055], g)
M("LLR-5902.1", "match the label and key only (extra words ignored)", [(KM,
    "    extra = [_fold(w) for w in words]", "    extra = []")], [7006], g)
M("LLR-5902.2", "compare the key case-folded", [(KM,
    "    if (show and cleaned == show) or folded == name:",
    "    if (show and folded == _fold(show)) or folded == name:")], [7007], g)
M("LLR-5902.3", "paint the extra words", [(AP,
    '            text = f"{key.show}  {key.label}"',
    '''            text = f"{key.show}  {key.label}" + (f" ({', '.join(key.words)})" if key.words else "")''')],
  [7008], g)
M("LLR-5902.4", "match the raw query (control characters kept)", [(KM,
    '    return " ".join(strip_controls(query).split())', '    return " ".join(query.split())')],
  [7009], g, ident="q1")
M("LLR-5902.5", "read the query through Text.from_markup", [(KM,
    '    return " ".join(strip_controls(query).split())',
    '    from rich.text import Text as _T\n    return " ".join(_T.from_markup(strip_controls(query)).plain.split())')],
  [7010], g, ident="q2")
M("LLR-5902.6", "match the spaces as text (query not trimmed, matched as one substring)", [
    (KM, '    return " ".join(strip_controls(query).split())', "    return strip_controls(query)"),
    (KM, "    if all(any(part in fld for fld in fields) for part in folded.split()):",
     "    if all(any(part in fld for fld in fields) for part in [folded]):")],
  [7011], g, ident="q3")
M("LLR-5902.7", "list a row at tier 0 (a command is highlighted on no match)", [(AP,
    """            tier = palette_tier(key, cleaned, folded)
            if tier:
                yield Hit(tier, shown, command, text=text, help=help_)""",
    """            tier = palette_tier(key, cleaned, folded)
            if True:
                yield Hit(tier or 1, shown, command, text=text, help=help_)""")], [7012], g,
  note="NC is a Textual-side behaviour (run the last highlighted row); approximated by listing "
       "every row on a no-match query")
M("LLR-5902.8", "O(len(query)) extra work per row (Matcher-style scan of every window)", [(KM,
    "    name = _fold(label)\n",
    "    name = _fold(label)\n    for _i in range(len(folded)):\n        for _j in range(1, 9):\n            folded[_i:_i + _j] in name\n")],
  [7013], g, serial=True, note="timing test: run serially so the machine load does not decide it")
M("LLR-5902.9", "fold by casefold alone (accents kept)", [(KM,
    "    return drop_accents(text).casefold()", "    return text.casefold()")], [7056], g)
M("LLR-5902.10", "match the whole query as one substring", [(KM,
    "    if all(any(part in fld for fld in fields) for part in folded.split()):",
    "    if all(any(part in fld for fld in fields) for part in [folded]):")], [7057], g)
M("LLR-5903.1", "treat a row with no views as not live", [(AP,
    "            if key.views is not None and self.view_mode not in key.views:",
    "            if key.views is None or self.view_mode not in key.views:")], [7014], g)
M("LLR-5903.2", "run the action where it is not live (the shipped path)", [(AP,
    "            if key.views is not None and self.view_mode not in key.views:", "            if False:")],
  [7015], g)
M("LLR-5903.3", "use the shipped check_action alone over other screens", [(AP,
    "        elif name not in PALETTE_SCREEN_KEYS or not self.check_action(name, ()):",
    "        elif not self.check_action(name, ()):")], [7016], g)
M("LLR-5903.4", "E1's rule over a text screen (check_action alone)", [(AP,
    '            if name != "quit" or not self.check_action(name, ()):',
    "            if not self.check_action(name, ()):")], [7017], g)
M("LLR-5903.5", "decide with the help on top", [(AP,
    "        while isinstance(self.screen, (HelpModal, HelpScreen)):", "        while False:")], [7018], g)
M("LLR-5903.6", "refusal title Commands", [(AP, 'PALETTE_TITLE = "Palette"', 'PALETTE_TITLE = "Commands"')],
  [7019], g)
M("LLR-5903.7", "join with and", [(KM,
    '    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]',
    '    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]')],
  [7020], g)
NA("LLR-5903.8", "run the highlighted row on close",
   "no product seam: closing the palette with esc / a click outside is Textual's own "
   "CommandPalette (it dismisses with no command); the NC would be an edit to the library",
   g)
M("LLR-5904.1", "the help's ? does not open the palette", [(MD,
    "    def action_palette(self) -> None:\n        self.app.action_command_palette()",
    "    def action_palette(self) -> None:\n        pass")], [7022], g,
  note="the NC (re-open the shipped modals.CommandPalette) cannot be restored from the tree; "
       "approximated by an action_palette that opens nothing")
M("LLR-5905.1", "no seat row for ctrl+p", [(KM,
    '''    Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True,
        group="system", bar=False),
''', "")], [7023], g)
M("LLR-5905.2", "the shipped Global line (no ^p, Q New proj)", [
    (KM, "    return [k for k in _live_keys(view) if not k.bar]",
     '    return [k for k in _live_keys(view) if not k.bar and k.action != "command_palette"]'),
    (KM, 'Key("Q", "Q", "add_project", "New project", group="misc", bar=False,',
     'Key("Q", "Q", "add_project", "New proj", group="misc", bar=False,')], [7024], g)
M("LLR-5905.3", "list every key in every band", [(MD,
    '        band = keys_grid([f"{k.show:<3} {k.label}" for k in bar_keys(self._mode)], width)',
    '        from .keymap import KEYMAP as _KM\n        band = keys_grid([f"{k.show:<3} {k.label}" for k in _KM if k.bar], width)')],
  [7025], g)
M("LLR-5905.4", "bar=True on the ^p row", [(KM,
    '''    Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True,
        group="system", bar=False),''',
    '''    Key("ctrl+p", "^p", "command_palette", "Palette", universal=True, priority=True,
        group="system", bar=True),''')], [7026], g)
M("LLR-5905.5", "no README row for ctrl+p", [(RM, "| `ctrl+p` | Palette |", "| `ctrl+shift+f12` | Palette |")],
  [7027], g, note="README edit: the law guard reads the README table")
M("LLR-5906.1", "bind ctrl+shift+p", [(KM, 'Key("ctrl+p", "^p", "command_palette"',
                                        'Key("ctrl+shift+p", "^p", "command_palette"')], [7028], g)
M("LLR-5906.2", "ctrl+p not allowed over the held screens", [(AP,
    '            return action in ("quit", "command_palette")', '            return action == "quit"')],
  [7029], g)
M("LLR-5906.3", "allow command_palette before the strip's check", [(AP,
    '''        if (getattr(self, "_when_strip", None) is not None
                and (action in SEAT_ACTIONS''',
    '''        if action == "command_palette":
            return True
        if (getattr(self, "_when_strip", None) is not None
                and (action in SEAT_ACTIONS''')], [7030], g)

# ====================================== R0b ==================================================
g = "R0b"
SC_A = "    one = form and a == b and 0 <= a < ax.w and ax.w >= 2\n"
M("LLR-5907.1", "the shipped drawing (no one-cell form)", [(VW, SC_A, "    one = False\n")], [7031], g)
M("LLR-5907.2", "always draw into the next cell", [(VW,
    "        a, b = (a, a + 1) if a + 1 < ax.w else (a - 1, a)\n    for x in range(max(0, a), min(ax.w, b + 1)):\n        cells[x] = (fill, tone)",
    "        a, b = (a, a + 1)\n    for x in range(max(0, a), min(ax.w, b + 1)):\n        cells[x] = (fill, tone)")],
  [7032], g)
M("LLR-5907.3", "start the overrun after the stage's own cell", [(VW,
    '            for x in range(max(0, b + 1), min(ax.w, z + 1)):\n                cells[x] = ("┅", "soon")',
    '            for x in range(max(0, b0 + 1), min(ax.w, z + 1)):\n                cells[x] = ("┅", "soon")')],
  [7033], g)
M("LLR-5907.4", "read the form's cells as the span (today rule)", [(VW,
    "    if a0 < ax.tc <= reach and 0 <= ax.tc < ax.w:", "    if a < ax.tc <= b and 0 <= ax.tc < ax.w:")],
  [7034], g)
M("LLR-5907.5", "widen every span by one cell", [(VW,
    "    b0 = b = ax.end_cell(e)\n", "    b0 = b = ax.end_cell(e) + 1\n")], [7035], g)
M("LLR-5907.6", "the form in every row (Plan board rows)", [(PV,
    '                                     today, "━", closed, form=False)',
    '                                     today, "━", closed)')], [7074], g)
M("LLR-5907.7", "the shipped task branch (no ╶╴ under a one-cell stage)", [(PV,
    "        if a == b and 0 <= a < ax.w and ax.w >= 2:", "        if False:")], [7075], g)
M("LLR-5908.1", "the shipped tier (chip 7 at 80)", [(PV,
    "        fld, chip = 24, 8 ", "        fld, chip = 24, 7 ")], [7036], g)
M("LLR-5908.2", "the shipped Plan (deadline clipped to `deadli…`)", [(PV,
    "        fld, chip = 24, 8 ", "        fld, chip = 24, 7 ")], [7037], g,
  note="same product edit as LLR-5908.1 (the one tier line is the only seat of both)")
M("LLR-5909.1", "the shipped layout (never stack)", [(MD,
    "        return width - 48 < self._need", "        return False")], [7038], g)
M("LLR-5909.2", "keep the DOM order when stacked", [(MD,
    "                for box in ((right, left) if stacked else (left, right)):",
    "                for box in (left, right):")], [7039], g)
M("LLR-5909.3", "clip at the side-by-side right column (need = 0)", [(MD,
    "        self._need = max([ln._prefix.cell_len + cell_len(ln._tail) for ln in lines\n",
    "        self._need = 0 * max([ln._prefix.cell_len + cell_len(ln._tail) for ln in lines\n")],
  [7040], g)
M("LLR-5909.4", "the shipped Label (no #help-meaning)", [(MD,
    '                            yield Label(Text(example_meaning, style="dim"), id="help-meaning")',
    '                            yield Label(Text(example_meaning, style="dim"))')], [7041], g)
M("LLR-5909.5", "an Example line does not count in the need", [(MD,
    "                         + [ex.content.cell_len if ex is not None else 0])",
    "                         + [0])")], [7042], g)
M("LLR-5909.6", "always stack", [(MD, "        return width - 48 < self._need", "        return True")],
  [7043], g)
M("LLR-5960.1", "calendar days", [(VW,
    "    return models._workdays_between(nxt, today, cal)", "    return (today - nxt).days")], [7060], g)
M("LLR-5960.2", "the shipped `<N>d silent`", [(TR,
    'f"{x.silent_wd}wd silent"', 'f"{x.silent_days}d silent"')], [7061], g)
M("LLR-5960.3", "paint only the digits in over", [(TR,
    '    out = [_line([(head, tone), (text, HEX["ink"]), (gap, ""), (right, tone)], w, on),',
    '    out = [_line([(head, tone), (text, HEX["ink"]), (gap, ""), (right.split("wd")[0], tone),\n               (right[len(right.split("wd")[0]):], HEX["ink"])], w, on),')],
  [7062], g)
M("LLR-5960.4", "the default calendar, not the roadblock's board's", [(TR,
    "        cal = models.board_calendar(board)       # the lane's own board, once",
    "        cal = models.board_calendar(models.Board([], [], __import__('pathlib').Path('')))")],
  [7063], g, note="the NC reads the OPEN board's calendar; tray.live_groups has no open board in "
                  "scope, so the default calendar stands for 'a calendar that is not this lane's'")
M("LLR-5960.5", "the per-day dates.workdays_between", [(VW,
    "    return models._workdays_between(nxt, today, cal)",
    "    from .dates import workdays_between as _wb\n    return _wb(nxt, today, cal)")], [7064], g,
  serial=True, note="timing test: run serially")
M("LLR-5960.6", "count a silent row only while its working days are above 0", [(TR,
    "                (silent if rb.silent_days is not None else due).append(row)",
    "                (silent if row.silent_wd else due).append(row)")], [7065], g)
M("LLR-5960.7", "read the calendar setting strictly", [(MO,
    '    setting = board.settings.get("calendar")\n    if not isinstance(setting, dict):\n        codes, add, drop = ("MX", "US"), (), ()',
    '    setting = board.settings["calendar"]\n    if not isinstance(setting, dict):\n        codes, add, drop = ("MX", "US"), (), ()')],
  [7066], g)
M("LLR-5960.8", "key the held stamp by the roadblocks alone, not board.writes", [(AP,
    "    return (board, board.writes, today, tuple(shape))", "    return (board, today, tuple(shape))")],
  [7067], g)
M("LLR-5961.1", "calendar days in the LOG chip", [(VW,
    '            chip = c(fit(f"{silent_wd(rb.next, today, cal)}wd", chip_w, "right"), "over",\n                     bold=True)',
    '            chip = c(fit(f"{rb.silent_days}d", chip_w, "right"), "over",\n                     bold=True)')], [7068], g)
M("LLR-5961.2", "calendar days in the NO FOLLOW-UP word", [(VW,
    '        word = f" NO FOLLOW-UP · {silent_wd(rb.next, today, cal)}wd "',
    '        word = f" NO FOLLOW-UP · {rb.silent_days}d "')], [7069], g)
M("LLR-5961.3", "keep 19 cells", [(VW,
    "    fol_w = 21 if narrow else 31", "    fol_w = 19 if narrow else 31")], [7070], g)
M("LLR-5961.4", "the shipped words in the THREAD", [(VW,
    '"follow-up was due · nothing written since · "\n                      f"{silent_wd(rb.next, today, cal)}wd", "over"))',
    '"follow-up was due · nothing written since · "\n                      f"{rb.silent_days} days", "over"))')], [7071], g)
M("LLR-5961.5", "calendar days in the LOG block / present rows", [
    (VW, '            tail += f" · {PRESENT_NO_FOLLOW_UP} · {silent_wd(rb.next, today, _ctx_cal(ctx))}wd"',
     '            tail += f" · {PRESENT_NO_FOLLOW_UP} · {rb.silent_days}d"'),
    (VW, '''        token = (f"{PRESENT_NO_FOLLOW_UP} · "
                 f"{silent_wd(rb.next, today, _ctx_cal(ctx))}wd")''',
     '''        token = (f"{PRESENT_NO_FOLLOW_UP} · "
                 f"{rb.silent_days}d")''')], [7072], g)
M("LLR-5961.6", "the board's counter unit (calendar days when counters = calendar)", [
    (VW, "    cal = models.board_calendar(board)       # once per frame (LLR-5961.6)",
     '    cal = "days" if models.counter_mode(board) == "calendar" else models.board_calendar(board)'),
    (VW, "    nxt = parse_iso(next_iso)\n    if nxt is None:\n        return 0\n    if cal is None:",
     '    nxt = parse_iso(next_iso)\n    if nxt is None:\n        return 0\n    if cal == "days":\n        return (today - nxt).days\n    if cal is None:')],
  [7073], g)

# ====================================== R1 ===================================================
g = "R1"
FIN_LEG = '            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": at})'
UNDO_MARK = '        if undo:\n            rec["undo"] = True\n        rec["at"] = own or at'
M("LLR-5910.1", "at first in the record", [(HI,
    "        rec = {k: r[k] for k in KIND_KEYS[kind] if k in r}",
    '        rec = {"at": own or at, **{k: r[k] for k in KIND_KEYS[kind] if k in r}}')], [7100], g)
M("LLR-5910.2", "write undo: false on ordinary records", [(HI, UNDO_MARK,
    '        rec["undo"] = bool(undo)\n        rec["at"] = own or at')], [7101], g)
M("LLR-5910.3", "add project to the legacy line", [(HI, FIN_LEG,
    '            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": at, "project": r.get("project")})')],
  [7102, 4305], g)
M("LLR-5910.4", "projects before tasks", [(HI, "    return out\n\n\ndef deleted(",
    '    return sorted(out, key=lambda r: "task" in r)\n\n\ndef deleted(')], [7103], g)
M("LLR-5910.5", "track archived (xor into blocked)", [(HI,
    "                              bool(t.blocked), t.stage)",
    "                              bool(t.blocked) ^ bool(getattr(t, 'archived', False)), t.stage)")],
  [7104], g)
M("LLR-5911.1", "the shipped set_task_phase append kept as well", [(MO,
    "        task.phase = phase\n        task.phase_changed = (today or date.today()).isoformat()\n        return True",
    '        history.append(self.path, {"task": task.id, "from": task.phase, "to": phase})\n        task.phase = phase\n        task.phase_changed = (today or date.today()).isoformat()\n        return True')],
  [7105], g, ident="sp")
M("LLR-5911.2", "record the moved task only (not the cascade's dependents)", [(HI,
    "    old_projects = before[\"projects\"]\n",
    '    out = [r for r in out if r["task"] == out[0]["task"]] if out else out\n    old_projects = before["projects"]\n')],
  [7106], g)
M("LLR-5911.3", "no blocked record (a handler-level seat misses the capture filing)", [(HI,
    '        if was["blocked"] != now_["blocked"]:', "        if False:")], [7107], g,
  note="approximated: the NC moves `b` to its handler; here the blocked difference is not recorded")
M("LLR-5911.4", "project = the old project on a project record", [(HI,
    '            out.append({"kind": "project", "task": tid, "project": pid,',
    '            out.append({"kind": "project", "task": tid, "project": was["project"],')], [7108], g)
M("LLR-5911.5", "skip the tasks the form changed (stage moves not recorded)", [(HI,
    '        if was["stage"] != now_["stage"]:', "        if False:")], [7109], g)
M("LLR-5911.6", "compare raw date strings", [(HI,
    '        for f in ("start", "due"):\n            if was[f] != now_[f]:\n                out.append({"kind": "date"',
    '        for f in ("start", "due"):\n            if old[2 if f == "start" else 3] != raw[2 if f == "start" else 3]:\n                out.append({"kind": "date"')],
  [7110], g)
M("LLR-5911.7", "key by id, last holder wins", [(HI,
    "            if tid not in tasks and _recordable(tid):", "            if _recordable(tid):")], [7111], g)
M("LLR-5911.8", "write the stored project list", [(HI,
    '"project": _id_or_none(project),', '"project": project,')], [7112], g)
M("LLR-5911.9", "baseline not moved with a phase rename", [(MO,
    "                moved[t.id] = new\n        history.rephase(self._logged, moved)",
    "                moved[t.id] = new\n        pass")], [7113], g)
M("LLR-5912.1", "stamp the birth with the log's clock", [(MO,
    '"at": task.created if isinstance(task.created, str) else stamp(now)}])',
    '"at": history.now().isoformat(timespec="seconds")}])')], [7114], g)
M("LLR-5912.2", "the shipped order (append before the save)", [(MO,
    '''        self.log_next([{"task": task.id, "from": None, "to": task.phase,
                        "at": task.created if isinstance(task.created, str) else stamp(now)}])''',
    '''        history.append(self.path, {"task": task.id, "from": None, "to": task.phase}, at=now)''')],
  [7115], g)
M("LLR-5912.3", "no deletion record", [(MO,
    "            self.log_next([history.deleted(first)])", "            pass")], [7116], g)
M("LLR-5912.4", "queue births in _on_template_picked", [(AP,
    "        self.selected_task_id = created[0].id\n        self.board.save()",
    '        self.selected_task_id = created[0].id\n        self.board.log_next([{"task": t.id, "from": None, "to": t.phase} for t in created])\n        self.board.save()')],
  [7117, 4303], g)
M("LLR-5913.1", "`to` without solo", [(HI,
    '"from": None, "to": dict(st)})',
    '"from": None, "to": {k: v for k, v in st.items() if k != "solo"}})')], [7118], g)
M("LLR-5913.2", "from read from the board now (gone): null", [(HI,
    '                                "from": dict(st), "to": None})',
    '                                "from": None, "to": None})')], [7119], g)
M("LLR-5913.3", "track closed", [
    (HI, 'STAGE_FIELDS = ("name", "start", "end", "state", "solo")',
     'STAGE_FIELDS = ("name", "start", "end", "state", "solo", "closed")'),
    (HI, '"state": st["state"], "solo": st.get("solo") is True}',
     '"state": st["state"], "solo": st.get("solo") is True, "closed": st.get("closed")}')], [7120], g)
M("LLR-5913.4", "compare the raw stage lists (not normalised)", [(HI,
    "    for st in models.normalise_stages(raw):", "    for st in [s for s in raw if s.get('id')]:")],
  [7121], g)
M("LLR-5913.5", "status not tracked", [(HI,
    '            if (was_p["status"] != now_p["status"] and was_p["status"] is not None',
    '            if (False and was_p["status"] != now_p["status"] and was_p["status"] is not None')],
  [7166], g)
M("LLR-5913.6", "a project's date as a `date` record with task null", [(HI,
    '                    out.append({"kind": "project_date", "project": pid, "field": f,',
    '                    out.append({"kind": "date", "task": None, "project": pid, "field": f,')],
  [7167], g)
M("LLR-5914.1", "no parent on an entry record", [(HI,
    '"entry": eid, "parent": e["parent"], "from": None,', '"entry": eid, "parent": None, "from": None,')],
  [7122], g)
M("LLR-5914.2", "entries compared by count, not id", [(HI,
    "        if old[1] != ekey:",
    "        if (len(old[1]) != len(ekey) if isinstance(old[1], tuple) and isinstance(ekey, tuple) else old[1] != ekey):")],
  [7123], g)
M("LLR-5915.1", "the record in the source's file", [
    (BO, 'history.append_records(dst.path, [{"kind": "board", "project": project_id,',
     'history.append_records(src.path, [{"kind": "board", "project": project_id,'),
    (BO, 'history.append_records(dst.path, [{"kind": "board", "task": task_id,',
     'history.append_records(src.path, [{"kind": "board", "task": task_id,')], [7124], g)
M("LLR-5915.2", "project = the source project (a task move)", [(BO,
    '"project": target_pid, "from": names[0],', '"project": src.task_by_id(task_id).project_id, "from": names[0],')],
  [7125], g)
M("LLR-5915.3", "the shipped history-line matcher (the moved task's lines only)", [(BO,
    """                mine = ((isinstance(task, str) and task in ids)
                        or (isinstance(rec, dict) and isinstance(rec.get("kind"), str)
                            and rec.get("project") == project_id))""",
    "                mine = isinstance(task, str) and task in ids")], [7126], g)
M("LLR-5916.1", "the undo mark left out", [(HI, UNDO_MARK, '        rec["at"] = own or at')],
  [7127], g, ident="um")
M("LLR-5916.2", "a legacy line with undo", [(HI,
    '        if kind == "phase" and not undo:', '        if kind == "phase":')], [7128], g)
M("LLR-5916.3", "a birth line instead of the deleted-back record", [(AP,
    "                back = [history.deleted(gone, back=True)]",
    '                back = [{"task": gone.id, "from": None, "to": gone.phase}]')], [7129], g)
M("LLR-5916.4", "rely on the difference (no queued deletions on the undo)", [
    (AP, "                    board.log_next([history.deleted(t) for t in removed], undo=True)",
     "                    board.log_next(undo=True)"),
    (AP, "                    board.log_next([history.deleted(t) for t in gone_tasks], undo=True)",
     "                    board.log_next(undo=True)")], [7130], g)
M("LLR-5917.1", "history first (the shipped append at set_task_phase / add_task)", [(MO,
    "        task.phase = phase\n        task.phase_changed = (today or date.today()).isoformat()\n        return True",
    '        history.append(self.path, {"task": task.id, "from": task.phase, "to": phase})\n        task.phase = phase\n        task.phase_changed = (today or date.today()).isoformat()\n        return True')],
  [7131], g, ident="sp")
M("LLR-5917.2", "take the baseline on a failed write", [(MO,
    "        if not wrote:\n            return\n        try:\n            now = self._take_baseline()",
    "        if not wrote:\n            self._logged = self._take_baseline()\n            return\n        try:\n            now = self._take_baseline()")],
  [7132], g)
M("LLR-5917.3", "catch OSError only in the writer's guard", [(MO,
    "                                   undo)\n        except Exception as exc:",
    "                                   undo)\n        except OSError as exc:")], [7133], g, ident="g1")
M("LLR-5917.3", "the baseline unguarded (OSError only)", [(MO,
    '        except Exception as exc:\n            history.note_failure(f"{type(exc).__name__}: {exc}")\n            return {"tasks": {}, "projects": {}}',
    '        except OSError as exc:\n            history.note_failure(f"{type(exc).__name__}: {exc}")\n            return {"tasks": {}, "projects": {}}')],
  [7133], g, ident="g2")
M("LLR-5917.4", "keep the old baseline after a failed append", [(MO,
    """            before, self._logged = self._logged, now
            history.append_records(self.path, list(queue) + history.changes(before, now),
                                   undo)""",
    """            before = self._logged
            if history.append_records(self.path, list(queue) + history.changes(before, now),
                                      undo):
                self._logged = now""")], [7134], g)
M("LLR-5917.5", "open the file even with nothing to write", [(HI,
    "    if not records:\n        return 0\n    try:\n        at = now()", "    if False:\n        return 0\n    try:\n        at = now()")],
  [7135], g)
M("LLR-5918.1", "one append per record", [(MO,
    """            history.append_records(self.path, list(queue) + history.changes(before, now),
                                   undo)""",
    """            for _r in list(queue) + history.changes(before, now):
                history.append_records(self.path, [_r], undo)""")], [7136], g)
M("LLR-5918.2", "read the file to check its last line", [(HI,
    '                f.seek(-1, os.SEEK_END)\n                if f.read(1) != b"\\n":',
    '                f.seek(0)\n                if not f.read().endswith(b"\\n"):')], [7137], g)
M("LLR-5918.3", "no newline guard", [(HI, '                    lead = b"\\n"', '                    lead = b""')], [7138], g)
M("LLR-5918.4", "ensure_ascii=False", [(HI,
    'json.dumps(r, ensure_ascii=True)', 'json.dumps(r, ensure_ascii=False)')], [7139], g)
M("LLR-5918.5", "escape the markup in text", [(HI,
    "    return models.strip_controls(v)[:TEXT_MAX] if isinstance(v, str) else None",
    '    return models.strip_controls(v)[:TEXT_MAX].replace("[", "\\\\[") if isinstance(v, str) else None')],
  [7140], g)
M("LLR-5918.6", "one clock read per record", [
    (HI, '            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": at})',
     '            out.append({"task": r["task"], "from": r["from"], "to": r["to"], "at": now().isoformat(timespec="seconds")})'),
    (HI, '        rec["at"] = own or at\n        out.append(rec)',
     '        rec["at"] = own or now().isoformat(timespec="seconds")\n        out.append(rec)')],
  [7141], g)
M("LLR-5918.7", "diff against the file on disk (the baseline read before each write)", [
    (MO, "    def save(self) -> None:\n        self.writes += 1\n        wrote = False\n        try:\n",
     "    def save(self) -> None:\n        self.writes += 1\n        wrote = False\n        try:\n            self._logged = history.snapshot(type(self).load(self.path))\n        except Exception:\n            pass\n        try:\n"),
    (MO, "        never a truncated half (`write_atomic`).\"\"\"\n        self.writes += 1\n        wrote = False\n        try:\n",
     "        never a truncated half (`write_atomic`).\"\"\"\n        self.writes += 1\n        wrote = False\n        try:\n            self._logged = history.snapshot(type(self).load(self.path))\n        except Exception:\n            pass\n        try:\n")],
  [7142], g)
M("LLR-5919.1", ">= for > at the cap", [(HI,
    "    if size + len(lead) + len(data) > CAP_BYTES or (", "    if size + len(lead) + len(data) >= CAP_BYTES or (")], [7143], g, ident="a")
M("LLR-5919.1", "no stop after a refusal", [(HI,
    "key in STOPPED and size >= STOPPED[key]", "False and key in STOPPED and size >= STOPPED[key]")],
  [7143], g, ident="b")
M("LLR-5919.1", "the refusal not counted", [(HI, "                note_failure(FULL_MESSAGE)\n", "                pass\n")],
  [7143], g, ident="c")
M("LLR-5919.2", "rotate at the cap", [(HI,
    "                STOPPED[key] = min(size, STOPPED.get(key, size))\n                note_failure(FULL_MESSAGE)\n                return 0",
    '                os.replace(path, path.with_name("history-rotated.jsonl"))\n                path.write_bytes(data)\n                return len(finished)')],
  [7144], g)
M("LLR-5920.1", "count a missing file as one skipped", [(HI,
    "        except FileNotFoundError:\n            return [], 0", "        except FileNotFoundError:\n            return [], 1")],
  [7145], g)
M("LLR-5920.2", "the shipped reader (IsADirectoryError raised)", [
    (HI, "    except OSError:\n        return [], 1, False", "    except FileNotFoundError:\n        return [], 1, False"),
    (HI, "    except Exception:\n        return [], 1", "    except ZeroDivisionError:\n        return [], 1")],
  [7146], g)
M("LLR-5920.3", "the shipped text-mode read (UnicodeDecodeError not caught per line)", [(HI,
    "        except UnicodeDecodeError:", "        except ZeroDivisionError:")], [7147], g)
M("LLR-5920.4", "no line bound", [(HI, "        if len(raw) > LINE_MAX:", "        if False:")], [7148], g)
M("LLR-5920.5", "RecursionError not caught on a deep line", [(HI,
    "        except (ValueError, RecursionError):", "        except ValueError:")], [7149], g)
M("LLR-5920.5", "RecursionError raised (neither the line's nor the reader's guard)", [
    (HI, "        except (ValueError, RecursionError):", "        except ValueError:"),
    (HI, "    except Exception:\n        return [], 1", "    except ZeroDivisionError:\n        return [], 1")],
  [7149], g, ident="b")
M("LLR-5920.6", "read the file whole (no 64 MiB bound)", [
    (HI, "            data = f.read(READ_MAX + 1)", "            data = f.read()"),
    (HI, "    rest = len(data) > READ_MAX", "    rest = False")],
  [7150], g)
M("LLR-5920.7", "count blank lines", [(HI,
    "        if not raw:\n            continue", "        if not raw:\n            skipped += 1\n            continue")], [7151], g)
M("LLR-5921.1", "normalise the legacy records (add kind)", [(HI,
    "        elif _legacy_ok(obj):\n            out.append(obj)", '        elif _legacy_ok(obj):\n            out.append({"kind": "phase", **obj})')],
  [7152], g)
M("LLR-5921.2", "parse and judge kind lines by today's shape", [(HI,
    "        if not every_kind and s.startswith(KIND_PREFIX):", "        if False and s.startswith(KIND_PREFIX):")],
  [7153], g)
M("LLR-5921.3", "the shipped reader (kind lines not passed over)", [(HI,
    """KIND_PREFIX = '{"kind":'""", """KIND_PREFIX = '{"zzz":'""")], [7154], g)
M("LLR-5922.1", "return legacy lines without kind", [(HI,
    '        return {"kind": "phase", "task": obj["task"], "project": None,',
    '        return {"task": obj["task"], "project": None,')], [7155], g)
M("LLR-5922.2", "return unknown kinds", [(HI,
    "    if not isinstance(kind, str) or kind not in KIND_KEYS:", "    if not isinstance(kind, str):")], [7156], g)
M("LLR-5922.3", "check types only for ids", [(HI,
    "        return (v is None and opt and k in obj) or _recordable(v)",
    "        return (v is None and opt and k in obj) or isinstance(v, str)")], [7157], g)
M("LLR-5922.4", "accept a zone", [(HI,
    "    if when is None or when.tzinfo is not None:", "    if when is None:")], [7158], g)
M("LLR-5923.1", "the shipped seats (no warn at the repaint)", [(AP,
    "        self._warn_history_error()    # every screen's board writes are said at the repaint\n", "")],
  [7159], g, ident="a")
M("LLR-5923.1", "the shipped HISTORY_ERROR as the text", [(AP,
    "        err = history.LAST_FAILURE", "        err = history.HISTORY_ERROR")], [7159], g, ident="b")
M("LLR-5923.2", "gate on the text alone", [(AP,
    "        if count == self._history_failures:\n            return\n", "")], [7160], g)
M("LLR-5924.1", "import urllib.request", [(HI, "import json\nimport os\nimport re\n",
                                            "import json\nimport os\nimport re\nimport urllib.request\n")],
  [7161], g)
M("LLR-5924.2", "entry_added carries the entry's text", [
    (HI, '    return tuple((item.get("id"), item.get("kind"), item.get("at"), item.get("stage"),\n                  item.get("parent")) if isinstance(item, dict) else None for item in raw)',
     '    return tuple((item.get("id"), item.get("kind"), item.get("at"), item.get("stage"),\n                  item.get("parent"), item.get("text")) if isinstance(item, dict) else None for item in raw)'),
    (HI, 'dict(zip(("id", "kind", "at", "stage", "parent"), k))',
     'dict(zip(("id", "kind", "at", "stage", "parent", "text"), k))'),
    (HI, '            out[e.id] = {"kind": e.kind, "stage": _id_or_none(e.stage),',
     '            out[e.id] = {"kind": e.kind + ": " + e.text, "stage": _id_or_none(e.stage),')],
  [7162], g)
M("LLR-5925.1", "re-read every project through its readers at each write", [(HI,
    "                projects[pid] = (_stage_key(getattr(p, \"stages\", None)),",
    "                for _ in range(40):\n                    models_.project_stages(p)\n                    entries_.project_entries(p)\n                projects[pid] = (_stage_key(getattr(p, \"stages\", None)),"),
    (HI, "    try:\n        tasks: dict = {}\n        projects: dict = {}\n",
     "    try:\n        from . import models as models_, entries as entries_\n        tasks: dict = {}\n        projects: dict = {}\n")],
  [7163], g, serial=True, note="timing test: run serially")
M("LLR-5925.2", "normalise every stage and entry in the baseline", [(HI,
    "                projects[pid] = (_stage_key(getattr(p, \"stages\", None)),",
    "                for _ in range(40):\n                    _stages_of(_stage_key(getattr(p, \"stages\", None)))\n                    _entries_of(_entry_key(extra.get(\"entries\")))\n                projects[pid] = (_stage_key(getattr(p, \"stages\", None)),")],
  [7164], g, serial=True, note="timing test: run serially")
M("LLR-5925.3", "open the file again for each line (reader)", [(HI,
    "        raw = raw.strip()\n        if not raw:\n            continue",
    '        raw = raw.strip()\n        with open(path, "rb") as _g:\n            _g.read(4096)\n        if not raw:\n            continue')],
  [7165], g, serial=True, note="timing test: run serially")
M("LLR-5925.4", "no reuse of an unchanged file", [(HI,
    "        hit = None if every_kind else MEMO.get(key)", "        hit = None")], [7168], g)
# ==============================================================================================
SRC_DIRS = ["taskboard", "tests"]
KEEP_FILES = ["pyproject.toml", "README.md", "REQUIREMENTS.md"]


def key_of(m):
    return f"{m['group']}:{m['req']}" + (f"#{m['ident']}" if m["ident"] else "")


def tests_for(m: dict) -> list[str]:
    found = []
    for f in TEST_FILES:
        text = (REPO / f).read_text(encoding="utf-8").lower()
        if any(f"tc_{n}" in text for n in m["tcs"]):
            found.append(f)
    return found


def k_expr(m: dict) -> str:
    return " or ".join(f"tc_{n}" for n in m["tcs"])


def validate() -> list[str]:
    bad = []
    cache: dict[str, str] = {}
    seen = set()
    for m in MUTANTS:
        if key_of(m) in seen:
            bad.append(f"duplicate key {key_of(m)}")
        seen.add(key_of(m))
        if m.get("na"):
            continue
        for file, old, _new in m["edits"]:
            text = cache.setdefault(file, (REPO / file).read_text(encoding="utf-8"))
            n = text.count(old)
            if n != 1:
                line = "?" if n == 0 else text[:text.index(old)].count("\n") + 1
                bad.append(f"{key_of(m)}: anchor matches {n}x (line {line}): {old[:70]!r}")
        if not tests_for(m):
            bad.append(f"{key_of(m)}: no test file mentions TC {m['tcs']}")
    return bad


def anchor_line(m: dict) -> str:
    return ", ".join(f"{f.split('/')[-1]}:{(REPO / f).read_text(encoding='utf-8')[:(REPO / f).read_text(encoding='utf-8').index(o)].count(chr(10)) + 1}"
                     for f, o, _ in m["edits"])


def prepare(tree: Path) -> None:
    if tree.exists():
        shutil.rmtree(tree)
    tree.mkdir(parents=True)
    ign = shutil.ignore_patterns("__pycache__", "*.pyc")
    for d in SRC_DIRS:
        shutil.copytree(REPO / d, tree / d, ignore=ign)
    for f in KEEP_FILES:
        shutil.copy2(REPO / f, tree / f)
    os.symlink(REPO / ".dev-flow", tree / ".dev-flow")      # read-only inputs of the fixtures
    for d in ("docs", "tools", "brand", "prototypes"):
        if (REPO / d).exists():
            os.symlink(REPO / d, tree / d)


def run_one(m: dict, tree: Path, pristine: dict) -> dict:
    res = {"req": m["req"], "nc": m["nc"], "group": m["group"], "note": m["note"], "key": key_of(m)}
    if m.get("na"):
        res.update(result="NOT-APPLICABLE", anchor="-", tests="-", seconds=0)
        return res
    files = tests_for(m)
    res.update(anchor=anchor_line(m), tests=" ".join(f.split("/")[-1] for f in files) + f" -k '{k_expr(m)}'")
    touched: dict[str, str] = {}
    for file, old, new in m["edits"]:
        touched[file] = touched.get(file, pristine[file]).replace(old, new, 1)
    t0 = time.time()
    env = {**os.environ, "HOME": tempfile.mkdtemp(prefix="e4home-"), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        for file, text in touched.items():
            (tree / file).write_text(text, encoding="utf-8")
            if file.endswith(".py"):
                comp = subprocess.run([PY, "-c", "import sys;compile(open(sys.argv[1]).read(), sys.argv[1], 'exec')",
                                       str(tree / file)], capture_output=True, text=True)
                if comp.returncode != 0:
                    res.update(result="COMPILE-ERROR", seconds=0, detail=comp.stderr[-300:])
                    return res
        try:
            p = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", "-rf", "-x",
                                *files, "-k", k_expr(m)],
                               cwd=tree, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            res.update(result="TIMEOUT", seconds=round(time.time() - t0, 1))
            return res
        out = p.stdout
        fails = re.findall(r"^FAILED (\S+)", out, re.M)
        if p.returncode == 1:
            res.update(result="KILLED", detail=(fails[0].split("::", 1)[-1][:90] if fails else ""))
        elif p.returncode == 0:
            res.update(result="SURVIVED", detail=out.strip().splitlines()[-1][:90])
        else:
            res.update(result=f"ERROR(exit {p.returncode})", detail="\n".join(out.strip().splitlines()[-3:])[:200])
        res["seconds"] = round(time.time() - t0, 1)
        return res
    finally:
        for file in touched:
            (tree / file).write_text(pristine[file], encoding="utf-8")
        shutil.rmtree(env["HOME"], ignore_errors=True)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    bad = validate()
    print(f"{len(MUTANTS)} mutants ({sum(1 for m in MUTANTS if m.get('na'))} n-a); anchors failed: {len(bad)}")
    for b in bad:
        print("  ANCHOR-MISSING", b)
    if mode == "validate" or bad:
        return 2 if bad else 0
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    todo = [m for m in MUTANTS if (only is None or key_of(m) in only)]
    done: dict[str, dict] = {}
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        done = {r["key"]: r for r in json.loads(OUT_JSON.read_text())}
    files = {e[0] for m in MUTANTS for e in m["edits"]}
    pristine = {f: (REPO / f).read_text(encoding="utf-8") for f in files}
    lock = threading.Lock()

    def flush():
        OUT_JSON.write_text(json.dumps(list(done.values()), indent=1, ensure_ascii=False))

    def phase(batch: list[dict], n: int):
        trees = [SCRATCH / f"w{i}" for i in range(n)]
        with ThreadPoolExecutor(n) as ex:
            list(ex.map(prepare, trees))
        free = list(trees)
        sem = threading.Semaphore(n)

        def job(m):
            with sem:
                with lock:
                    tree = free.pop()
                try:
                    r = run_one(m, tree, pristine)
                finally:
                    with lock:
                        free.append(tree)
            with lock:
                done[key_of(m)] = r
                flush()
                print(f"{r['result']:9s} {key_of(m):22s} {r.get('seconds', 0):6}s  {m['nc'][:50]}", flush=True)

        with ThreadPoolExecutor(n) as ex:
            list(ex.map(job, batch))

    par = [m for m in todo if not m["serial"] and key_of(m) not in done]
    ser = [m for m in todo if m["serial"] and key_of(m) not in done]
    if par:
        phase(par, workers)
    if ser:
        phase(ser, 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
