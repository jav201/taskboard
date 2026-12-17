#!/usr/bin/env python3
"""Mutant battery for incD4's E1 negative controls (batch 2026-12-11-batch-02).

Copied from `/home/javierg/.claude/skills/dev-flow/scripts/mutant_runner_template.py`
(dev-flow E4) and filled in: REPO / PY / OUT, the scratch tree, and one MUTANTS
entry per `*NC:*` line of `incD4/01-requirements.md` (39 controls, TC-5821 ..
TC-5859, one per LLR).

Contract, kept from the template:
- Each mutant is applied to the PRISTINE working-tree copy of its product file,
  one mutant at a time, in a scratch copy of the tree (never the working tree).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs; a missing (or non-unique) anchor is ANCHOR-MISSING, never a
  verdict.
- Verdicts: KILLED (the target test went RED, exit != 0) / SURVIVED (the test
  stayed green — a finding) / TIMEOUT (the run outlived the per-mutant budget —
  a finding to rule, never a kill).
- pytest runs with the project's own interpreter, `-p no:cacheprovider`, one
  node family per mutant selected with `-k`, and HOME on a scratch folder.

Run: <project python> .dev-flow/2026-12-11-batch-02/incD4/evidence/mutant_runner.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]                       # the worktree root
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-11-batch-02/incD4/evidence/e4-incD4-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path("/home/javierg/.hermes/cache/scratch") / "incD4-mutants"
)
TREE = SCRATCH / "tree"
HOME_DIR = SCRATCH / "home"
BASELINE_K = "TC_58"
TESTFILE = "tests/test_capture_recent.py"
APP = "taskboard/app.py"
MODALS = "taskboard/modals.py"

# (control id, what it makes wrong, product file, [(old, new), ...], -k, test file)
MUTANTS = [
    # ---- HLR-5531: the block and its place (TC-5821 .. TC-5825) --------------
    ("NC-5531.1", "start the block at `recent` with no rule", APP, [(
        '    out = Text()\n'
        '    out.append("─" * min(40, max(width, 0)), HEX["dim"])\n'
        '    out.append("\\n")\n'
        '    out.append("recent", f"b {HEX[\'dim\']}")',
        '    out = Text()\n'
        '    out.append("recent", f"b {HEX[\'dim\']}")',
    )], "TC_5821", TESTFILE),
    ("NC-5531.2", "draw `recent` in the bright tone", APP, [(
        '    out.append("recent", f"b {HEX[\'dim\']}")',
        '    out.append("recent", f"b {HEX[\'bright\']}")',
    )], "TC_5822", TESTFILE),
    ("NC-5531.3", "draw the block in the narrow layout too", APP, [(
        '    if wide and rows_recent:\n'
        '        out.append_text(_recent_block(rows_recent, width))\n'
        '    return out',
        '    if rows_recent:\n'
        '        out.append_text(_recent_block(rows_recent, width))\n'
        '    return out',
    )], "TC_5823", TESTFILE),
    ("NC-5531.4", "draw the shipped `✓ dumped` line instead of the block", APP, [(
        '    if wide and rows_recent:\n'
        '        out.append_text(_recent_block(rows_recent, width))\n'
        '    return out',
        '    if wide and rows_recent:\n'
        '        out.append(f"✓ dumped {len(rows_recent)}  ·  alt+u undo  ·  kept 7 days",\n'
        '                   HEX["dim"])\n'
        '    return out',
    )], "TC_5824", TESTFILE),
    ("NC-5531.5", "return after `no notes yet`, as the prototype's early return", APP, [(
        '    if not notes:\n'
        '        out.append("no notes yet", HEX["dim"])\n'
        '        if wide and rows_recent:\n'
        '            out.append("\\n")\n'
        '            out.append_text(_recent_block(rows_recent, width))\n'
        '        return out',
        '    if not notes:\n'
        '        out.append("no notes yet", HEX["dim"])\n'
        '        return out',
    )], "TC_5825", TESTFILE),
    # ---- HLR-5532: the five filings (TC-5826 .. TC-5831) ---------------------
    ("NC-5532.1", "list the kept filings oldest first", APP, [(
        '    for e in reversed(prune_dumped(entries, now)):',
        '    for e in prune_dumped(entries, now):',
    )], "TC_5826", TESTFILE),
    ("NC-5532.2", "separate the row's parts with ` | `", APP, [(
        '        r.append(row["title"], HEX["ink"])\n'
        '        r.append(" · ", HEX["dim"])',
        '        r.append(row["title"], HEX["ink"])\n'
        '        r.append(" | ", HEX["dim"])',
    ), (
        '        r.append(row["project"], HEX.get(row.get("colour", ""), HEX["violet"]))\n'
        '        r.append(" · ", HEX["dim"])',
        '        r.append(row["project"], HEX.get(row.get("colour", ""), HEX["violet"]))\n'
        '        r.append(" | ", HEX["dim"])',
    )], "TC_5827", TESTFILE),
    ("NC-5532.3", "leave the project's place empty for an unknown id", APP, [(
        '            name, colour = pid, "violet"',
        '            name, colour = "", "violet"',
    )], "TC_5828", TESTFILE),
    ("NC-5532.4", "show the bad stamp with the age `?`", APP, [(
        '    for e in reversed(prune_dumped(entries, now)):',
        '    for e in reversed(list(entries)):',
    ), (
        '        out.append({"title": _one_line(e.get("title", "")), "project": name,\n'
        '                    "colour": colour, "age": age_label(e["at"], now)})',
        '        try:\n'
        '            age = age_label(e["at"], now)\n'
        '        except (TypeError, ValueError):\n'
        '            age = "?"\n'
        '        out.append({"title": _one_line(e.get("title", "")), "project": name,\n'
        '                    "colour": colour, "age": age})',
    )], "TC_5829", TESTFILE),
    ("NC-5532.5", "keep the 8-day filing (no age window)", APP, [(
        '    for e in reversed(prune_dumped(entries, now)):',
        '    for e in reversed([x for x in entries\n'
        '                       if isinstance(x.get("at"), str) and "T" in x["at"]]):',
    )], "TC_5830", TESTFILE),
    ("NC-5532.6", "draw every project name in the ink tone", APP, [(
        '        r.append(row["project"], HEX.get(row.get("colour", ""), HEX["violet"]))',
        '        r.append(row["project"], HEX["ink"])',
    )], "TC_5831", TESTFILE),
    # ---- HLR-5533: the ages (TC-5832 .. TC-5836, layer 0) --------------------
    ("NC-5533.1", "write `0 min` under a minute", APP, [(
        '    if secs < 60:\n'
        '        return "just now"',
        '    if secs < 60:\n'
        '        return "0 min"',
    )], "TC_5832", TESTFILE),
    ("NC-5533.2", "round the minutes down", APP, [(
        '    mins = round(secs / 60)',
        '    mins = int(secs // 60)',
    )], "TC_5833", TESTFILE),
    ("NC-5533.3", "round the hours down", APP, [(
        '    hours = round(secs / 3600)',
        '    hours = int(secs // 3600)',
    )], "TC_5834", TESTFILE),
    ("NC-5533.4", "always write `N days`", APP, [(
        '    return f"{days} day" if days == 1 else f"{days} days"',
        '    return f"{days} days"',
    )], "TC_5835", TESTFILE),
    ("NC-5533.5", "write `-1 min` for a future stamp", APP, [(
        '    if secs < 60:\n'
        '        return "just now"',
        '    if secs < 0:\n'
        '        return "-1 min"\n'
        '    if secs < 60:\n'
        '        return "just now"',
    )], "TC_5836", TESTFILE),
    # ---- HLR-5534: the hidden block (TC-5837, TC-5838) ----------------------
    ("NC-5534.1", "draw the heading over an empty store", APP, [(
        '    if wide and rows_recent:\n'
        '        out.append_text(_recent_block(rows_recent, width))\n'
        '    return out',
        '    if wide:\n'
        '        out.append_text(_recent_block(rows_recent, width))\n'
        '    return out',
    )], "TC_5837", TESTFILE),
    ("NC-5534.2", "decide on the unpruned store's list", APP, [(
        '    for e in reversed(prune_dumped(entries, now)):',
        '    for e in reversed(list(entries)):',
    )], "TC_5838", TESTFILE),
    # ---- HLR-5535: alt+r and the Added list (TC-5839 .. TC-5842) ------------
    ("NC-5535.1", "open the list at its first row (the newest added task)", APP, [(
        '        entry = self.app.inbox.last_dump(datetime.now())\n'
        '        target = (entry["board"], entry["task"]) if entry is not None else None\n'
        '        self.app.push_screen(AddedList(target))',
        '        self.app.push_screen(AddedList(None))',
    )], "TC_5839", TESTFILE),
    ("NC-5535.2", "leave `CAPTURE_KEYS` without `alt+r`", APP, [(
        'CAPTURE_KEYS = [("alt+d", "dump"), ("alt+o", "other"), ("alt+r", "recent"),\n'
        '                ("alt+n", "new project"),',
        'CAPTURE_KEYS = [("alt+d", "dump"), ("alt+o", "other"),\n'
        '                ("alt+n", "new project"),',
    )], "TC_5840", TESTFILE),
    ("NC-5535.3", "do nothing when the store holds no kept filing", APP, [(
        '        entry = self.app.inbox.last_dump(datetime.now())\n'
        '        target = (entry["board"], entry["task"]) if entry is not None else None',
        '        entry = self.app.inbox.last_dump(datetime.now())\n'
        '        if entry is None:\n'
        '            return\n'
        '        target = (entry["board"], entry["task"])',
    )], "TC_5841", TESTFILE),
    ("NC-5535.4", "raise when the filing's task is not a list row", APP, [(
        '        want = (str(self.target[0]), str(self.target[1]))\n'
        '        for i, row in enumerate(self._ordered()):\n'
        '            if (str(row.board.path), str(row.task.id)) == want:\n'
        '                self.sel = i\n'
        '                return',
        '        want = (str(self.target[0]), str(self.target[1]))\n'
        '        for i, row in enumerate(self._ordered()):\n'
        '            if (str(row.board.path), str(row.task.id)) == want:\n'
        '                self.sel = i\n'
        '                return\n'
        '        raise LookupError(want)',
    )], "TC_5842", TESTFILE),
    # ---- HLR-5536: the pad's highlights (TC-5843 .. TC-5850) ---------------
    ("NC-5536.1", "leave the first line in the ink tone and unbold", APP, [(
        '            "pad.title": Style(color=HEX["bright"], bold=True),',
        '            "pad.title": Style(color=HEX["ink"]),',
    )], "TC_5843", TESTFILE),
    ("NC-5536.2", "draw the wait line in the ink tone", APP, [(
        '            "pad.wait": Style(color=HEX["soon"]),',
        '            "pad.wait": Style(color=HEX["ink"]),',
    )], "TC_5844", TESTFILE),
    ("NC-5536.3", "draw the URL without its underline", APP, [(
        '            "pad.url": Style(underline=True),',
        '            "pad.url": Style(),',
    )], "TC_5845", TESTFILE),
    ("NC-5536.4", "put a pad span on the divider row", APP, [(
        '        if row >= INK_MAX_ROWS or len(line) > INK_MAX_LINE or is_divider(line):',
        '        if row >= INK_MAX_ROWS or len(line) > INK_MAX_LINE:',
    ), (
        '        if spans:\n'
        '            out[row] = spans\n'
        '    return out',
        '        if is_divider(line):\n'
        '            spans.append((0, end, "pad.wait"))\n'
        '        if spans:\n'
        '            out[row] = spans\n'
        '    return out',
    )], "TC_5846", TESTFILE),
    ("NC-5536.5", "apply the URL underline to the first line too", APP, [(
        '        if row not in titles:\n'
        '            for a, b in url_spans(line):\n'
        '                spans.append((off[a], off[b], "pad.url"))',
        '        for a, b in url_spans(line):\n'
        '            spans.append((off[a], off[b], "pad.url"))',
    )], "TC_5847", TESTFILE),
    ("NC-5536.6", "let the pad's row replace the pen's list", APP, [(
        '            for row, spans in pad_highlights(self.document.lines, pen).items():\n'
        '                self._highlights[row] = list(spans) + list(self._highlights.get(row, []))',
        '            for row, spans in pad_highlights(self.document.lines, pen).items():\n'
        '                self._highlights[row] = list(spans)',
    )], "TC_5848", TESTFILE),
    ("NC-5536.7", "highlight a row past the 120-row cap", APP, [(
        '        if row >= INK_MAX_ROWS or len(line) > INK_MAX_LINE or is_divider(line):',
        '        if len(line) > INK_MAX_LINE or is_divider(line):',
    )], "TC_5849", TESTFILE),
    ("NC-5536.8", "drop the unencodable-text guard `InkArea._build_highlight_map` keeps",
     MODALS, [(
        '            text = self.document.text\n'
        '            new = ink_highlights(self.document.lines)\n'
        '            if not text.isascii():\n'
        '                try:\n'
        '                    text.encode("utf-8")\n'
        '                except UnicodeEncodeError:\n'
        '                    new = {}       # a lone surrogate: Textual\'s strict paint would raise (SEC-6)\n'
        '            super()._build_highlight_map()',
        '            text = self.document.text\n'
        '            new = ink_highlights(self.document.lines)\n'
        '            super()._build_highlight_map()',
    )], "TC_5850", TESTFILE),
    # ---- HLR-5537: the rail's colours (TC-5851 .. TC-5854) ------------------
    ("NC-5537.1", "draw the task destination's title in the ink tone", APP, [(
        '            t.append(doc.task_title, f"b {colour}")',
        '            t.append(doc.task_title, f"b {HEX[\'ink\']}")',
    )], "TC_5851", TESTFILE),
    ("NC-5537.2", "keep the `why` words in the mut tone", APP, [(
        '            r.append("    why ", HEX["dim"])\n'
        '            r.append(" · ".join(note.chosen.why[:3]), HEX["dim"])',
        '            r.append("    why ", HEX["dim"])\n'
        '            r.append(" · ".join(note.chosen.why[:3]), HEX["mut"])',
    )], "TC_5852", TESTFILE),
    ("NC-5537.3", "draw `→ + new project` where the loose line goes", APP, [(
        '            r.append("  · loose — stays here", HEX["dim"])',
        '            r.append("  → + new project  no project shares a word", HEX["accent"])',
    )], "TC_5853", TESTFILE),
    ("NC-5537.4", "draw the loose line as well as the waiting note's lines", APP, [(
        '            r.append_text(dest)\n'
        '            r.truncate(width, overflow="ellipsis")\n'
        '            out.append_text(r)\n'
        '            out.append("\\n")\n'
        '        elif option_key(note.chosen) == NEW_KEY:',
        '            r.append_text(dest)\n'
        '            r.truncate(width, overflow="ellipsis")\n'
        '            out.append_text(r)\n'
        '            out.append("\\n")\n'
        '            r = Text(no_wrap=True)\n'
        '            r.append(p, HEX["accent"] if is_cur else None)\n'
        '            r.append("  · loose — stays here", HEX["dim"])\n'
        '            r.truncate(width, overflow="ellipsis")\n'
        '            out.append_text(r)\n'
        '            out.append("\\n")\n'
        '        elif option_key(note.chosen) == NEW_KEY:',
    )], "TC_5854", TESTFILE),
    # ---- HLR-5538: the header (TC-5855 .. TC-5859) -------------------------
    ("NC-5538.1", "keep `suggestions read every board` in the header", APP, [(
        '    t.append(f"  {notes} note{\'\' if notes == 1 else \'s\'}", HEX["mut"])',
        '    t.append(f"  {notes} note{\'\' if notes == 1 else \'s\'}'
        ' · suggestions read every board", HEX["mut"])',
    )], "TC_5855", TESTFILE),
    ("NC-5538.2", "draw `<W> waiting` in the mut tone", APP, [(
        '    t.append(f"{waiting} waiting", HEX["soon"])',
        '    t.append(f"{waiting} waiting", HEX["mut"])',
    )], "TC_5856", TESTFILE),
    ("NC-5538.3", "count the notes once, at mount", APP, [(
        '        self.query_one("#cap-head", Static).update(\n'
        '            capture_head(*head_counts(head_notes), self.unread, w - 2))',
        '        head_line = getattr(self, "_head_line", None)\n'
        '        if head_line is None:\n'
        '            head_line = capture_head(*head_counts(head_notes), self.unread, w - 2)\n'
        '            self._head_line = head_line\n'
        '        self.query_one("#cap-head", Static).update(head_line)',
    )], "TC_5857", TESTFILE),
    ("NC-5538.4", "drop the unreadable-board suffix", APP, [(
        '    if unread > 0:\n'
        '        t.append(f" · {unread} board{\'\' if unread == 1 else \'s\'} not read", HEX["amber"])\n'
        '    t.truncate(width, overflow="ellipsis")',
        '    t.truncate(width, overflow="ellipsis")',
    )], "TC_5858", TESTFILE),
    ("NC-5538.5", "count any hit as to file (the prototype's rule)", APP, [(
        '    to_file = sum(1 for n in rail_notes\n'
        '                  if n.wait is None and option_key(n.chosen) != NEW_KEY)',
        '    to_file = sum(1 for n in rail_notes\n'
        '                  if n.wait is None and (n.chosen is not None or n.hits))',
    )], "TC_5859", TESTFILE),
]

PER_MUTANT_TIMEOUT = 300

# Second pass (`DO`: an NC whose designated TC cannot see the fault also runs
# against the AT that drives the code).  NC-5536.8's TC-5850 opens the pad on
# `\ud800 x` but puts no ink on it, so the guard it removes has nothing to
# blank; AT-5534 is the acceptance test that drives the pad's highlights.
ATFILE = "tests/test_capture_recent_app.py"
SECOND_PASS = [
    ("NC-5536.8", MODALS,
     [m[3][0] for m in MUTANTS if m[0] == "NC-5536.8"], "AT_5534", ATFILE),
]

# A survivor's fault is probed on the input it needs and the designated test
# does not supply (scratch-only test file, never part of the worktree): a pad
# whose line 0 carries a pen and whose line 1 holds the lone surrogate, so the
# highlight map is non-empty and Textual's `_utf8_encode` runs on the paint.
PROBE_FILE = "tests/test_zz_nc5536_8_probe.py"
PROBE_SOURCE = '''"""SCRATCH-ONLY probe for the NC-5536.8 survivor (generated by the E4 runner)."""
from __future__ import annotations

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from test_capture_recent import capture


async def test_probe_ink_plus_surrogate(home):
    async with capture(home, pad="") as (app, pilot, _p):
        pad = await fx.set_pad(pilot, app, "::b:: ask ::\\n\\ud800 x")
        await pilot.pause()
        print("PROBE highlights", {k: list(v) for k, v in pad._highlights.items()})
        await pilot.press("y")
        await pilot.pause()
        print("PROBE typed y reached the pad:", "y" in pad.text)
        assert "y" in pad.text
'''


def validate_anchors() -> list[str]:
    """Every `old` must occur exactly once in its pristine product file."""
    problems: list[str] = []
    cache: dict[str, str] = {}
    for cid, _name, product, replacements, _k, _tf in MUTANTS:
        text = cache.get(product)
        if text is None:
            text = (REPO / product).read_text(encoding="utf-8")
            cache[product] = text
        for old, _new in replacements:
            n = text.count(old)
            if n != 1:
                problems.append(f"{cid} [{product}] count={n}: {old[:70]!r}")
    return problems


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(REPO / name, TREE / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("pyproject.toml", "requirements.txt"):
        shutil.copy2(REPO / name, TREE / name)
    # the tests read incD4/examples/examples.json through REPO = tests/..
    examples = Path(".dev-flow/2026-12-11-batch-02/incD4/examples")
    shutil.copytree(REPO / examples, TREE / examples)
    HOME_DIR.mkdir(parents=True, exist_ok=True)


def env() -> dict[str, str]:
    e = dict(os.environ)
    e["HOME"] = str(HOME_DIR)
    e["XDG_DATA_HOME"] = str(HOME_DIR / ".local" / "share")
    e["XDG_CONFIG_HOME"] = str(HOME_DIR / ".config")
    e["XDG_CACHE_HOME"] = str(HOME_DIR / ".cache")
    e["TMPDIR"] = str(SCRATCH / "tmp")
    (SCRATCH / "tmp").mkdir(parents=True, exist_ok=True)
    for key in ("XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        Path(e[key]).mkdir(parents=True, exist_ok=True)
    return e


def run_pytest(k: str, testfile: str, timeout: int = PER_MUTANT_TIMEOUT,
               extra: tuple[str, ...] = ()) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", *extra,
         testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env(),
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-4:])
    return proc.returncode, tail


def main() -> int:
    problems = validate_anchors()
    if problems:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in problems:
            print("  ", line)
        return 2
    prepare_tree()

    pristine = {p: (TREE / p).read_text(encoding="utf-8") for p in (APP, MODALS)}
    lines = [
        "mutant-run: incD4 (batch 2026-12-11-batch-02) — the E1 negative controls",
        f"mutants: {len(MUTANTS)} (one per LLR-5531.1 .. LLR-5538.5, TC-5821 .. TC-5859)",
        f"tree under test: {TREE} (scratch copy of {REPO})",
        f"interpreter: {PY}   per-mutant timeout: {PER_MUTANT_TIMEOUT} s",
        f"HOME for every run: {HOME_DIR}",
        "",
    ]

    code, tail = run_pytest(BASELINE_K, TESTFILE)
    lines.append(f"baseline (pristine tree, -k {BASELINE_K} {TESTFILE}): "
                 f"{'GREEN' if code == 0 else 'RED — battery aborted'} (exit {code})")
    lines.append(f"    {tail}")
    lines.append("")
    if code != 0:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text("\n".join(lines), encoding="utf-8")
        print("\n".join(lines))
        print(f"TRANSCRIPT {OUT}")
        return 3

    rows: list[tuple[str, str, str, str]] = []
    for cid, name, product, replacements, k, testfile in MUTANTS:
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        (TREE / product).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            rows.append((cid, product, k, "TIMEOUT (needs ruling)"))
            (TREE / product).write_text(pristine[product], encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        rows.append((cid, product, k, f"{verdict} (exit {code})"))
        lines.append(f"{cid} — {name} [{product}] target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        (TREE / product).write_text(pristine[product], encoding="utf-8")

    for p, text in pristine.items():
        (TREE / p).write_text(text, encoding="utf-8")

    width = max(len(r[0]) for r in rows) + 2
    lines.append("control".ljust(width) + "file".ljust(20) + "TC".ljust(9) + "verdict")
    lines.append("-" * (width + 20 + 9 + 24))
    for cid, product, k, verdict in rows:
        lines.append(cid.ljust(width) + product.ljust(20) + k.ljust(9) + verdict)

    killed = sum(1 for r in rows if r[3].startswith("KILLED"))
    survived = [r for r in rows if r[3].startswith("SURVIVED")]
    timed = [r for r in rows if r[3].startswith("TIMEOUT")]
    lines += ["", f"totals: KILLED {killed} / SURVIVED {len(survived)} / "
                  f"TIMEOUT {len(timed)} / ANCHOR-MISSING 0  (of {len(MUTANTS)})"]
    for cid, product, k, verdict in survived:
        lines.append(f"  SURVIVED {cid} [{product}] target {k} — a finding")

    lines += ["", "second pass — an NC whose designated TC cannot see the fault, "
                  "run also against the AT that drives the code", ""]
    for cid, product, replacements, k, testfile in SECOND_PASS:
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        (TREE / product).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{cid} [{product}] {k} ({testfile}): TIMEOUT (needs ruling)")
            (TREE / product).write_text(pristine[product], encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{cid} [{product}] {k} ({testfile}): {verdict} (exit {code})")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        (TREE / product).write_text(pristine[product], encoding="utf-8")

    lines += ["", "survivor probe — the fault on the input its designated test does not "
                  "supply (scratch-only test file, never the worktree)", ""]
    (TREE / PROBE_FILE).write_text(PROBE_SOURCE, encoding="utf-8")
    code, tail = run_pytest("probe_ink_plus_surrogate", PROBE_FILE, extra=("-s",))
    lines.append(f"pristine tree, probe: {'GREEN (no fault present)' if code == 0 else 'RED'}"
                 f" (exit {code})")
    lines += [f"    {x}" for x in tail.splitlines()]
    lines.append("")
    for cid, product, replacements, _k, _tf in SECOND_PASS:
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        (TREE / product).write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest("probe_ink_plus_surrogate", PROBE_FILE, extra=("-s",))
        except subprocess.TimeoutExpired:
            lines.append(f"{cid} applied to {product}, probe: TIMEOUT (needs ruling)")
            (TREE / product).write_text(pristine[product], encoding="utf-8")
            continue
        verdict = "KILLED by the probe" if code != 0 else "still SURVIVED"
        lines.append(f"{cid} applied to {product}, probe: {verdict} (exit {code})")
        lines += [f"    {x}" for x in tail.splitlines()]
        lines.append("")
        (TREE / product).write_text(pristine[product], encoding="utf-8")
    (TREE / PROBE_FILE).unlink()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
