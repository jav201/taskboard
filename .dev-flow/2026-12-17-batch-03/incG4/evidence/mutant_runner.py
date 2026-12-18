#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls — incG4 (batch 2026-12-17-batch-03).

Filled from the dev-flow template (`skills/dev-flow/scripts/mutant_runner_template.py`),
with the batch's harness extensions already used by incG1/incG2 (several product files
per mutant, a fresh HOME per run, a pristine baseline, NO-TESTS and MUTANT-BROKEN). One
mutant per negative control (NC) of `incG4/01-requirements.md`: the 9 HLR NCs and the 36
LLR NCs (every one names a code change). Generated evidence, never typed by hand.

Variant rule (an NC naming several alternatives gets ONE mutant): the NC's first-named
alternative. When that alternative is a defect another NC of this battery already
realizes (an HLR restating its LLR, or two LLRs with the same NC text), the mutant takes
the NC's first alternative not yet realized; when every alternative is realized, the same
named defect at a different code site or by a different mechanism (never the same code
change twice). Applied:
- HLR-5731 vs LLR-5731.2: the notice called in `on_mount` AFTER the home is pushed (the
  HLR's words, "while the home is pushed") vs BEFORE it is pushed (the LLR's words).
- HLR-5733: its first alternative (`Board.load` on a missing board) is LLR-5733.1's; it
  takes its second, `peek_board` for every other board (in `notice_lanes`).
- HLR-5736 / LLR-5736.1 (same alternatives): the LLR takes the empty LOG rule, the HLR
  the blank reserved row.
- HLR-5737: its first alternative (always include) is LLR-5737.2's; it takes its second,
  never include (TC-6444).
- HLR-5738: both alternatives are LLR-5738.1's (raw `<li>`) and LLR-5738.2's (a markup
  parser); it realizes the first by another mechanism: a hand-rolled `&`-only escape in
  place of `report._e`.
- HLR-5739: its example `alt+e` is LLR-5739.2's; it takes the shifted key (`shift+e`).
- LLR-5735.5 / LLR-5738.4 (same NC text "measure with len()"): LLR-5735.5 at the row's
  cut (`present_entry_row`), LLR-5738.4 at the shared cell ruler `views.clip`.

Target rule: `-k` holds the TC ids the NC line names (`TC_<n>`, as the tests are named);
the test files are every one of the four incG4 test files defining a test whose name holds
one of those ids (computed by `files_for`, never typed per mutant).

Contract (the template's, kept):
- Each mutant is applied to the PRISTINE copy of the product file(s), one mutant at a
  time, in a scratch copy of the tree (never the working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the battery
  runs (`validate_anchors()`); a missing (or non-unique) anchor is ANCHOR-MISSING and
  never a verdict.
- Verdicts: KILLED (target test went RED, exit != 0) / SURVIVED (test stayed green — a
  finding) / ANCHOR-MISSING / TIMEOUT (a finding to rule, never a kill) / NO-TESTS
  (pytest exit 5: the -k selected nothing — never a kill) / MUTANT-BROKEN (the mutated
  file does not compile — never a kill).
- pytest runs with the project's own interpreter as an absolute path and
  `-p no:cacheprovider`, ONE node family per mutant with `-k`, HOME pointed at a fresh
  temporary folder for every run. A pristine baseline of every target runs first: a
  red baseline voids the battery.

Usage: HOME=$(mktemp -d) <PY> <this file> <scratch dir from mktemp -d> [--validate]
"""
from __future__ import annotations

import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/g4-mut")
PY = "/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-03/incG4/evidence/e4-incG4-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
    else Path(tempfile.mkdtemp(prefix="incG4-mutants-"))
TREE = SCRATCH / "tree"

APP = "taskboard/app.py"
VIEWS = "taskboard/views.py"
KEYMAP = "taskboard/keymap.py"
DECK = "taskboard/report_deck.py"

TEST_FILES = ("tests/test_followup_notice.py", "tests/test_present_entries_views.py",
              "tests/test_present_entries_keys.py", "tests/test_present_entries_deck.py")

# --- shared pristine snippets ---------------------------------------------------
HOME_PUSH = ('            self.push_screen(BoardsHome())\n'
             '            self._mount_board(at_mount=True)\n')
OWNER_PART = '                            f"{\'@\' + owner if owner else \'sin responsable\'} · "\n'
NOTICE_ROW = ('                rows.append(f"«{_entry_flat(rb.entry.text)}» · "\n'
              + OWNER_PART
              + '                            f"{rb.silent_days}d · {_entry_flat(p.name)}")\n')
NOTICE_CAP = ('    n = len(rows)\n'
              '    shown = rows[:START_NOTICE_MAX]\n'
              '    if n > START_NOTICE_MAX:\n'
              '        shown.append(f"… +{n - START_NOTICE_MAX} more")\n')
NOTICE_BAD = ('        if state:\n'
              '            bad.append(f"{_entry_flat(name)}: {state}")\n'
              '            continue\n')
QUIET_MISSING = ('    except FileNotFoundError:\n'
                 '        return None, "file missing"\n')
NOTIFY_GUARD = ('        if self._followup_noticed:\n'
                '            return\n'
                '        self._followup_noticed = True\n')
ENTRIES_ACTION = ('        if self._narrow():\n'
                  '            return\n'
                  '        self._entries = not self._entries\n'
                  '        self._scroll = 0\n'
                  '        self._paint()\n')
ENTRIES_KEY_ROW = ('    PresentKey((("e", "entries"), ("E", "entries")), "e E", '
                   '"show / hide the entries", "CURATE"),\n')
HINTS_NOW = '''        if self._all() and w >= PRESENT_RAIL_MIN:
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
'''
# the shipped wordings (base 597412a's `_keys_hint`, read with `git show`)
HINTS_SHIPPED = '''        if self._all() and w >= PRESENT_RAIL_MIN:
            wordings = (
                ("  ", "⇥ next · ↑↓ move · ←→ rail/timeline · ␣ hide · ⇧↑↓/K J reorder"
                       " · enter fold · a show all · x export · esc leave"),
                ("  ", "⇥ · ↑↓ · ←→ rail · ␣ hide · K J order · enter fold · a all · x · esc"),
                (" ", "⇥ ↑↓ ←→ ␣ K J enter a x esc"),
                (" ", "esc"),
            )
        elif self._all():
            wordings = (
                ("  ", "⇥ next · ←→ ↑↓ move · ␣ hide · ⇧↑↓/K J reorder · enter fold"
                       " · a show all · x export · esc leave"),
                ("  ", "⇥ · ←→ ↑↓ · ␣ hide · K J order · enter fold · a all · x · esc"),
                (" ", "⇥ ←→ ↑↓ ␣ K J enter a x esc"),
                (" ", "esc"),
            )
        else:
            split = PRESENT_SCREEN_VIEWS[self._view] == "split"
            wordings = (
                ("  ", ("pgdn notes · " if split else "")
                 + "⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave"),
                ("  ", ("pgdn · " if split else "")
                 + "⇥ next · ←→ ↑↓ · ␣ hide · a show all · x export · esc"),
                (" ", ("pgdn · " if split else "") + "⇥ · ←→ · ␣ hide · a all · x export · esc"),
                (" ", ("pgdn " if split else "") + "⇥ ←→ ␣ x esc"),
                (" ", "esc"),
            )
'''
EXPORT_GATE = ('        if self._entries:\n'
               '            # the scope\'s entries under the keys `extract` gives the projects\n')
EXPORT_SCOPE = ('                ids = tuple(p.id for p in proxy.projects)\n'
                '                for pid, rows in present_entries_data(proxy, ids, today).items():\n')
RP_BLOCK = ('    if entries:\n'
            '        lines += present_entries_block(board, (proj.id,), today, width)\n')
ROW_CUT = ('    cut = clip(plain, width)\n'
           '    rb = ctx[0].get(entry.id) if entry.kind == "roadblock" else None\n')
ROW_BODY = ('    else:\n'
            '        body = _literal(cut)\n'
            '    return _pad(body, width)\n')
IN_ORDER = '    return sorted(project_entries(project), key=lambda e: e.at)\n'
FLAT = ('    text = models.strip_controls("" if value is None else str(value))\n'
        '    return re.sub(r"\\s+", " ", text).strip()\n')
TL_BLOCK = ('    pids = tuple(p.id for p, _ in plan)\n'
            '    block = present_entries_block(board, pids, today, width, project_suffix=True)'
            ' if entries else []\n')
TL_STOPS = ('    if rows and max(rows.values()) >= height:   # the overflow row takes the last row:\n'
            '        stops = [s for s in stops if rows[s] < height - 1]   # what it covers is no stop\n')
RAIL_JOIN = '    joined = [rail[y] + c("│", "frame") + lines[y] for y in range(height)]\n'
DATA_ROWS = ('                    f"{present_entry_tail(p, e, today, ctx=ctx)}"\n'
             '                    for e in _entries_in_order(p)]\n')
DECK_EMPTY = ('    if not rows:\n'
              '        return ""\n'
              '    return ("<h3>Entries</h3><ul>"\n')
DECK_ITEM = '''            + "".join(f'<li class="entry">{esc(r)}</li>' for r in rows) + "</ul>")\n'''

# (name, [(file, old, new), ...], pytest -k expression)
# Every `old` is an exact snippet of the PRISTINE file and must occur exactly once.
MUTANTS = [
    # ---------------------------------------------------------------- HLR NCs
    ("HLR-5731 the notice evaluated in on_mount while the home is pushed", [(APP,
        HOME_PUSH, HOME_PUSH + "            self._notify_followups()\n")],
     "TC_6422"),
    ("HLR-5732 the owner part omitted from a notice line", [(APP,
        NOTICE_ROW, NOTICE_ROW.replace(OWNER_PART, ""))],
     "TC_6425"),
    ("HLR-5733 every other board read through peek_board (quarantines a deep board)", [(APP,
        '            board, state = read_board_quiet(e.path)\n',
        '            board, state = peek_board(e.path), ""\n')],
     "TC_6427 or TC_6428 or TC_6460"),
    ("HLR-5734 e bound but no repaint on the press", [(APP,
        ENTRIES_ACTION, ENTRIES_ACTION.replace("        self._paint()\n", ""))],
     "TC_6432"),
    ("HLR-5735 view 3 entries in board order with no project suffix", [(VIEWS,
        TL_BLOCK,
        '    pids = tuple(p.id for p in board.projects if p.id in {q.id for q, _ in plan})\n'
        '    block = present_entries_block(board, pids, today, width, project_suffix=False)'
        ' if entries else []\n')],
     "TC_6439 or TC_6440"),
    ("HLR-5736 a blank reserved row while entries are hidden (views 1/2)", [(VIEWS,
        RP_BLOCK, RP_BLOCK + '    else:\n        lines.append(" " * width)\n')],
     "TC_6442"),
    ("HLR-5737 the entries never included in the deck", [(APP,
        '            d["entries"] = log\n',
        '            d["entries"] = {}\n')],
     "TC_6444"),
    ("HLR-5738 a deck row escaped by hand (& only) instead of report._e", [(DECK,
        DECK_ITEM, DECK_ITEM.replace("{esc(r)}", '{r.replace("&", "&amp;")}'))],
     "TC_6448"),
    ("HLR-5739 only a shifted key (shift+e) bound, no letter fallback", [(KEYMAP,
        ENTRIES_KEY_ROW,
        '    PresentKey((("shift+e", "entries"),), "e E", "show / hide the entries", "CURATE"),\n')],
     "TC_6453 or TC_6454"),
    # ---------------------------------------------------------------- LLR NCs
    ("LLR-5731.1 the app marked noticed before reading the lanes (never shown)", [(APP,
        '        self._followup_noticed = False     # the start\'s follow-up notice was evaluated\n',
        '        self._followup_noticed = True      # NC: marked before the lanes are read\n')],
     "TC_6421"),
    ("LLR-5731.2 the notice called in on_mount before the home is pushed", [(APP,
        HOME_PUSH, "            self._notify_followups()\n" + HOME_PUSH)],
     "TC_6422"),
    ("LLR-5731.3 no session flag: every board start evaluates the notice", [(APP,
        NOTIFY_GUARD, "        self._followup_noticed = True\n")],
     "TC_6423"),
    ("LLR-5732.1 the title always plural (roadblocks)", [(APP,
        '    title = f"{n} roadblock{\'\' if n == 1 else \'s\'} without follow-up"\n',
        '    title = f"{n} roadblocks without follow-up"\n')],
     "TC_6424"),
    ("LLR-5732.2 @None printed for a roadblock without owner", [(APP,
        NOTICE_ROW, NOTICE_ROW.replace(
            OWNER_PART, '                            f"@{rb.owner} · "\n'))],
     "TC_6425"),
    ("LLR-5732.3 the notice rows sorted by descending silent days", [(APP,
        NOTICE_CAP,
        '    rows.sort(key=lambda r: -int(r.rsplit("d · ", 1)[0].rsplit(" · ", 1)[1]))\n'
        + NOTICE_CAP)],
     "TC_6426"),
    ("LLR-5733.1 Board.load on the missing board (seeds and saves it)", [(APP,
        QUIET_MISSING,
        '    except FileNotFoundError:\n'
        '        Board.load(p)\n'
        '        return None, "file missing"\n')],
     "TC_6427 or TC_6460"),
    ("LLR-5733.2 the missing board skipped silently", [(APP,
        NOTICE_BAD,
        '        if state:\n'
        '            if state != "file missing":\n'
        '                bad.append(f"{_entry_flat(name)}: {state}")\n'
        '            continue\n')],
     "TC_6428 or TC_6464"),
    ("LLR-5733.3 the parse error propagated (ValueError not caught)", [(APP,
        '    except (OSError, ValueError, TypeError, RecursionError):\n'
        '        return None, "file unreadable"\n',
        '    except (OSError, TypeError, RecursionError):\n'
        '        return None, "file unreadable"\n')],
     "TC_6429 or TC_6465"),
    ("LLR-5733.4 all roadblocks listed, no elision", [(APP,
        NOTICE_CAP, '    n = len(rows)\n    shown = list(rows)\n')],
     "TC_6430"),
    ("LLR-5733.5 notice lines cut with Python len()", [(APP,
        '    lines = [clip(line, cw) for line in shown + bad + [NOTICE_FOOTER]]\n',
        '    lines = [line if len(line) <= cw else line[:cw - 1] + "…"\n'
        '             for line in shown + bad + [NOTICE_FOOTER]]\n')],
     "TC_6431"),
    ("LLR-5734.1 e/E ignored (the toggle does nothing)", [(APP,
        ENTRIES_ACTION, ENTRIES_ACTION.replace("        if self._narrow():\n",
                                               "        if True:\n"))],
     "TC_6432"),
    ("LLR-5734.2 the entries state reset to shown on every view switch", [(APP,
        '        self._view, self._scroll = index, 0\n',
        '        self._view, self._scroll, self._entries = index, 0, True\n')],
     "TC_6433"),
    ("LLR-5734.3 the entries row omitted from PRESENT_KEYS", [(KEYMAP,
        ENTRIES_KEY_ROW, "")],
     "TC_6434"),
    ("LLR-5734.4 the hint wordings left as shipped (no e entries / e token)", [(APP,
        HINTS_NOW, HINTS_SHIPPED)],
     "TC_6435"),
    ("LLR-5734.5 e/E bound only in PresentScreen.BINDINGS, not in the seat", [(KEYMAP,
        ENTRIES_KEY_ROW, ""), (APP,
        '    BINDINGS = present_bindings()\n',
        '    BINDINGS = present_bindings() + [Binding("e,E", "entries", "", priority=True)]\n')],
     "TC_6436"),
    ("LLR-5735.1 more than five entry rows (cap 6)", [(VIEWS,
        'PRESENT_ENTRY_MAX = 5 ',
        'PRESENT_ENTRY_MAX = 6 ')],
     "TC_6437"),
    ("LLR-5735.2 the view 3 block drawn across the full screen width (over the rail)", [(VIEWS,
        RAIL_JOIN, RAIL_JOIN
        + '    over = (present_entries_block(board, tuple(p.id for p, _ in _all_plan(board)),\n'
          '                                  today, width, project_suffix=True)\n'
          '            if entries else [])\n'
          '    at = next((y for y in range(height) if PRESENT_LOG_RULE[:6] in lines[y]), None)\n'
          '    if at is not None:\n'
          '        for k, row in enumerate(over[:height - at]):\n'
          '            joined[at + k] = row\n')],
     "TC_6438"),
    ("LLR-5735.3 an open roadblock drawn with the resolved glyph", [(VIEWS,
        '        return "▲" if entry.id in opens else "✓"\n',
        '        return "✓"\n')],
     "TC_6439 or TC_6463"),
    ("LLR-5735.4 the entries sorted by text", [(VIEWS,
        IN_ORDER, '    return sorted(project_entries(project), key=lambda e: e.text)\n')],
     "TC_6440"),
    ("LLR-5735.5 the entry row measured and cut with Python len()", [(VIEWS,
        ROW_CUT, ROW_CUT.replace(
            '    cut = clip(plain, width)\n',
            '    cut = plain if len(plain) <= width else plain[:width - 1] + "…"\n'))],
     "TC_6441"),
    ("LLR-5735.6 the entry rows returned unpadded", [(VIEWS,
        ROW_BODY, '    else:\n        body = _literal(cut)\n    return body\n')],
     "TC_6461"),
    ("LLR-5736.1 an empty LOG rule left while entries are hidden (views 1/2)", [(VIEWS,
        RP_BLOCK, RP_BLOCK
        + '    else:\n'
          '        lines.append(_pad(c(_literal(clip(PRESENT_LOG_RULE, width)), "frame"), width))\n')],
     "TC_6442"),
    ("LLR-5736.2 the entry rows made view 3 cursor stops", [(VIEWS,
        TL_STOPS, TL_STOPS
        + '    if block:\n'
          '        stops = stops + [("entry", e.id) for p, _ in plan for e in _entries_in_order(p)]\n')],
     "TC_6443"),
    ("LLR-5737.1 the deck renders only the five rows the frame shows", [(VIEWS,
        DATA_ROWS, DATA_ROWS.replace("for e in _entries_in_order(p)]",
                                     "for e in _entries_in_order(p)[:PRESENT_ENTRY_MAX]]"))],
     "TC_6444"),
    ("LLR-5737.2 the entries passed to the deck regardless of the toggle", [(APP,
        EXPORT_GATE, EXPORT_GATE.replace("        if self._entries:\n", "        if True:\n"))],
     "TC_6445"),
    ("LLR-5737.3 the source board's projects iterated instead of the deck's", [(APP,
        EXPORT_SCOPE,
        '                ids = tuple(p.id for p in self._board.projects)\n'
        '                for pid, rows in present_entries_data(self._board, ids, today).items():\n')],
     "TC_6446"),
    ("LLR-5737.4 <h3>Entries</h3> emitted on a slide with no entries", [(DECK,
        DECK_EMPTY, DECK_EMPTY.replace('        return ""\n',
                                       '        return "<h3>Entries</h3>"\n'))],
     "TC_6447"),
    ("LLR-5738.1 the deck row inserted raw into the <li>", [(DECK,
        DECK_ITEM, DECK_ITEM.replace("{esc(r)}", "{r}"))],
     "TC_6448"),
    ("LLR-5738.2 the entry row handed to the markup parser (no _literal)", [(VIEWS,
        ROW_BODY, '    else:\n        body = cut\n    return _pad(body, width)\n')],
     "TC_6449 or TC_6462"),
    ("LLR-5738.3 rows composed before stripping/flattening", [(VIEWS,
        FLAT, '    return "" if value is None else str(value)\n')],
     "TC_6450"),
    ("LLR-5738.4 the shared cell ruler clip measures with Python len()", [(VIEWS,
        '    return s if vis(s) <= w else set_cell_size(s, w - 1) + "…"\n',
        '    return s if len(s) <= w else s[:w - 1] + "…"\n')],
     "TC_6451"),
    ("LLR-5738.5 the stored entries list indexed without the reader's type checks", [(VIEWS,
        IN_ORDER,
        '    return sorted((entries.Entry(**{k: e.get(k) for k in entries.Entry.__dataclass_fields__})\n'
        '                   for e in (project.extra.get("entries") or [])), key=lambda e: e.at)\n')],
     "TC_6452"),
    ("LLR-5739.1 e/E added as a main-screen key (KEYMAP row to entries)", [(KEYMAP,
        '    Key("e", "e", "edit", "Edit", primary=True, group="task"),\n',
        '    Key("e", "e", "edit", "Edit", primary=True, group="task"),\n'
        '    Key("e,E", "e E", "entries", "Entries", group="task"),\n')],
     "TC_6453"),
    ("LLR-5739.2 only alt+e bound, no letter", [(KEYMAP,
        ENTRIES_KEY_ROW,
        '    PresentKey((("alt+e", "entries"),), "e E", "show / hide the entries", "CURATE"),\n')],
     "TC_6454"),
    ("LLR-5739.3 a 0 roadblocks without follow-up toast shown", [(APP,
        '        if count:\n'
        '            self.notify(message, title=title, severity="warning", timeout=60, markup=False)\n',
        '        if True:\n'
        '            self.notify(message, title=title, severity="warning", timeout=60, markup=False)\n')],
     "TC_6455"),
]


def files_for(k: str) -> list[str]:
    """The incG4 test files defining a test whose name holds one of the TC ids in `k`."""
    tokens = re.findall(r"TC_\d+", k)
    out = []
    for tf in TEST_FILES:
        text = (REPO / tf).read_text(encoding="utf-8")
        if any(re.search(rf"def test_\w*{t}", text) for t in tokens):
            out.append(tf)
    return out


class AnchorMissing(Exception):
    pass


def validate_anchors(mutants=None) -> list[str]:
    """Every `old` must occur exactly once in the pristine file (0 = missing,
    >1 = ambiguous: both are ANCHOR-MISSING, never a verdict)."""
    missing = []
    for name, replacements, _k in (MUTANTS if mutants is None else mutants):
        for path, old, _new in replacements:
            text = (REPO / path).read_text(encoding="utf-8")
            n = text.count(old)
            if n != 1:
                missing.append(f"{name}: {path} x{n} {old[:70]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    # the product, the tests, and the committed examples the tests read
    for name in ("taskboard", "tests", ".dev-flow/2026-12-17-batch-03"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):                # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)


def _env() -> dict:
    """A fresh temporary HOME for every run: no test can reach the real home."""
    home = Path(tempfile.mkdtemp(prefix="home-", dir=SCRATCH))
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_DATA_HOME"] = str(home / ".local" / "share")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env.pop("PYTHONPATH", None)
    return env


def run_pytest(k: str, testfiles: list[str], timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf", *testfiles, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_env(),
    )
    out = proc.stdout.strip().splitlines()
    failed = [ln for ln in out if ln.startswith("FAILED")][:4]
    tail = "\n".join(failed + out[-1:] if failed else out[-2:])
    return proc.returncode, tail


def baseline() -> list[str]:
    """The pristine tree: `taskboard` imports from the scratch tree, and every
    target node family is green. Returns transcript lines; raises on a red one."""
    lines = []
    probe = subprocess.run([PY, "-c", "import taskboard; print(taskboard.__file__)"],
                           cwd=TREE, capture_output=True, text=True, env=_env())
    where = probe.stdout.strip()
    lines.append(f"baseline: taskboard imported from {where}")
    if not where.startswith(str(TREE)):
        raise SystemExit(f"taskboard is not imported from the scratch tree: {where!r}")
    by_file: dict[str, set[str]] = {}
    for _name, _r, k in MUTANTS:
        for tf in files_for(k):
            by_file.setdefault(tf, set()).update(x.strip() for x in k.split(" or "))
    for tf, ks in sorted(by_file.items()):
        k = " or ".join(sorted(ks))
        code, tail = run_pytest(k, [tf], timeout=1800)
        lines.append(f"baseline {tf}: exit {code} target -k {k}")
        lines.extend(f"    {t}" for t in tail.splitlines())
        if code != 0:
            print("\n".join(lines))
            raise SystemExit(f"pristine baseline RED for {tf}: the battery is void")
    lines.append("")
    return lines


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    no_files = [name for name, _r, k in MUTANTS if not files_for(k)]
    if no_files:
        print("NO TEST FILE for:", no_files)
        return 2
    if "--validate" in sys.argv:
        print(f"anchors OK: {len(MUTANTS)} mutants, every anchor unique in its pristine file")
        for name, _r, k in MUTANTS:
            print(f"  {name} -> -k {k} in {' '.join(files_for(k))}")
        return 0
    prepare_tree()
    pristine = {}
    for _name, replacements, _k in MUTANTS:
        for path, _old, _new in replacements:
            pristine.setdefault(path, (TREE / path).read_text(encoding="utf-8"))
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls (incG4, batch 2026-12-17-batch-03)",
             f"tree: scratch copy {TREE} of {REPO} (the worktree is never edited)", ""]
    lines += baseline()
    counts: dict[str, int] = {}
    for name, replacements, k in MUTANTS:
        testfiles = files_for(k)
        texts = dict(pristine)
        for path, old, new in replacements:
            texts[path] = texts[path].replace(old, new, 1)
        touched = sorted({path for path, _o, _n in replacements})
        for path in touched:
            (TREE / path).write_text(texts[path], encoding="utf-8")
        broken = []
        for path in touched:
            try:
                py_compile.compile(str(TREE / path), doraise=True,
                                   cfile=str(SCRATCH / "compile-check.pyc"))
            except py_compile.PyCompileError as exc:
                broken.append(f"{path}: {exc.msg.strip().splitlines()[-1]}")
        if broken:
            verdict, code, tail = "MUTANT-BROKEN", None, "\n".join(broken)
        else:
            try:
                code, tail = run_pytest(k, testfiles)
                verdict = ("NO-TESTS" if code == 5 else "KILLED" if code != 0 else "SURVIVED")
            except subprocess.TimeoutExpired:
                verdict, code, tail = "TIMEOUT", None, "(needs ruling)"
        for path in touched:
            (TREE / path).write_text(pristine[path], encoding="utf-8")
        counts[verdict] = counts.get(verdict, 0) + 1
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k} in {' '.join(testfiles)}"
                     f" [mutated: {', '.join(touched)}]")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        print(lines[-2 - len(tail.splitlines())], flush=True)
    lines.append("counts: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items()))
                 + f" — total {len(MUTANTS)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
