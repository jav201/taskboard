#!/usr/bin/env python3
"""Mutant battery for inc A1 (dev-flow E4 negative controls).

Adapted from mutant_runner_template.py for a two-file product
(taskboard/app.py + taskboard/views.py).  Contract unchanged:

- Each mutant is applied to the PRISTINE working-tree copy of the product
  file, one mutant at a time, in a scratch copy of the tree (never the
  working tree itself).
- Every replacement anchor is validated against the pristine file BEFORE the
  battery runs; a missing (or non-unique) anchor is ANCHOR-MISSING and never
  a verdict.
- Verdicts: KILLED / SURVIVED / ANCHOR-MISSING / TIMEOUT.
- pytest runs with the project interpreter, `-p no:cacheprovider`, one node
  family per mutant via `-k`.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/tmp/claude-1000/s/237172654234/scratchpad/mut-A1")
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-08-batch-01/evidence/e4-incA1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path("/home/javierg/.hermes/cache/scratch") / "incA1-mutants"
)
TREE = SCRATCH / "tree"

# (name, product file, [(old, new), ...], pytest -k expression, test file)
# old/new are exact source snippets from the PRISTINE file; each `old` must
# occur exactly once.  Multi-part mutants use several replacements in one
# entry.  Every mutant makes ONE named observable wrong that its target
# node asserts.
APP = "taskboard/app.py"
VIEWS = "taskboard/views.py"
TEST = "tests/test_perf_floor.py"

TICK_BLOCK = (
    "        ribbons = self.query(\"#ribbon\")\n"
    "        if ribbons:\n"
    "            ribbons.first(Ribbon).update_clock()\n"
    "        self._tick_n += 1"
)
TICK_BLOCK_NO_CLOCK = "        self._tick_n += 1"
TICK_BLOCK_REPAINT = (
    "        ribbons = self.query(\"#ribbon\")\n"
    "        if ribbons:\n"
    "            ribbons.first(Ribbon).update_clock()\n"
    "        self.refresh_view()\n"
    "        self._tick_n += 1"
)
GATE_30 = (
    "        if self._tick_n % 30 == 0 and self._presence is not None"
    " and not renew(self._presence):"
)
GATE_NONE = (
    "        if self._presence is not None and not renew(self._presence):"
)
UPDATE_THEN_SCROLL = (
    "        board_widget.update(content)\n"
    "        self._scroll_selected_into_view()"
)
UPDATE_THEN_SCROLL_DOUBLE = (
    "        board_widget.update(content)\n"
    "        render_view(self.view_mode, self.board, self.show_archived,\n"
    "                    self.selected_task_id, width=w, height=h,"
    " line_map=self._line_map,\n"
    "                    tick=_RENDER_TICK)\n"
    "        self._scroll_selected_into_view()"
)
TICK_KWARG = "presentation=self.kanban_presentation, tick=_RENDER_TICK,"
TICK_KWARG_ADVANCING = "presentation=self.kanban_presentation, tick=self._tick_n,"

STRIP_DECOR = (
    "@functools.lru_cache(maxsize=_STRIP_CACHE_MAX)\n"
    "def _strip(markup: str) -> str:"
)
STRIP_DECOR_UNBOUNDED = (
    "@functools.lru_cache(maxsize=None)\n"
    "def _strip(markup: str) -> str:"
)
STRIP_DECOR_FIFO = (
    "_strip_fifo = {}\n"
    "\n"
    "def _strip(markup: str) -> str:"
)
STRIP_BODY = (
    "    try:\n"
    "        return Text.from_markup(markup, emoji=False).plain\n"
    "    except Exception:\n"
    "        return markup"
)
STRIP_BODY_FIFO = (
    "    if markup in _strip_fifo:\n"
    "        return _strip_fifo[markup]\n"
    "    try:\n"
    "        value = Text.from_markup(markup, emoji=False).plain\n"
    "    except Exception:\n"
    "        value = markup\n"
    "    _strip_fifo[markup] = value\n"
    "    if len(_strip_fifo) > _STRIP_CACHE_MAX:\n"
    "        _strip_fifo.popitem(last=False)\n"
    "    return value"
)
PAD_RETURN = "    return vis(_strip(markup))"
PAD_RETURN_OFFBYONE = "    return vis(_strip(markup)) + 1"
PAD_RETURN_BYPASS = "    return vis(markup)"

MUTANTS = [
    # HLR-5001 / LLR-5001.1 — the tick still drives the clock (TC-5101)
    ("HLR-5001", APP, [(TICK_BLOCK, TICK_BLOCK_NO_CLOCK)], "5101", TEST),
    ("LLR-5001.1", APP, [(TICK_BLOCK, TICK_BLOCK_NO_CLOCK)], "5101", TEST),
    # HLR-5002 / LLR-5002.1 — presence renewed only on every 30th tick (TC-5111)
    ("HLR-5002", APP, [(GATE_30, GATE_NONE)], "5111", TEST),
    ("LLR-5002.1", APP, [(GATE_30, GATE_NONE)], "5111", TEST),
    # HLR-5003 / LLR-5003.1 / LLR-5003.2 — the idle floor (TC-5121/5122)
    ("HLR-5003", APP, [(TICK_BLOCK, TICK_BLOCK_REPAINT)], "5121_5122", TEST),
    ("LLR-5003.1", APP, [(TICK_BLOCK, TICK_BLOCK_REPAINT)], "5121 and not swimlanes", TEST),
    ("LLR-5003.2", APP, [(TICK_BLOCK, TICK_BLOCK_REPAINT)], "swimlanes", TEST),
    # LLR-5003.3 — one render per selection key (TC-5123)
    ("LLR-5003.3", APP, [(UPDATE_THEN_SCROLL, UPDATE_THEN_SCROLL_DOUBLE)], "5123", TEST),
    # HLR-5004 / LLR-5004.1 / LLR-5004.2 — the frozen tick (TC-5131/5132)
    ("HLR-5004", APP, [(TICK_KWARG, TICK_KWARG_ADVANCING)], "5131", TEST),
    ("LLR-5004.1", APP, [(TICK_KWARG, TICK_KWARG_ADVANCING)], "5131", TEST),
    ("LLR-5004.2", APP, [(TICK_KWARG, TICK_KWARG_ADVANCING)], "5132", TEST),
    # HLR-5005 / LLR-5005.1 — the pointer rests (TC-5141)
    ("HLR-5005", APP, [("    auto_links = False", "    auto_links = True")], "5141", TEST),
    ("LLR-5005.1", APP, [("    auto_links = False", "    auto_links = True")], "5141", TEST),
    # HLR-5006 / LLR-5006.1 — no drag selection (TC-5151)
    ("HLR-5006", APP, [("    ALLOW_SELECT = False", "    ALLOW_SELECT = True")], "5151", TEST),
    ("LLR-5006.1", APP, [("    ALLOW_SELECT = False", "    ALLOW_SELECT = True")], "5151", TEST),
    # HLR-5007 / LLR-5007.1 — the memo is bounded (TC-5161)
    ("HLR-5007", VIEWS, [(STRIP_DECOR, STRIP_DECOR_UNBOUNDED)], "5161", TEST),
    ("LLR-5007.1", VIEWS, [(STRIP_DECOR, STRIP_DECOR_UNBOUNDED)], "5161", TEST),
    # LLR-5007.2 — LRU eviction, not FIFO (TC-5162)
    ("LLR-5007.2", VIEWS, [(STRIP_DECOR, STRIP_DECOR_FIFO), (STRIP_BODY, STRIP_BODY_FIFO)], "5162", TEST),
    # HLR-5008 / LLR-5008.1 — byte-identical output: width off by one (TC-5171)
    ("HLR-5008", VIEWS, [(PAD_RETURN, PAD_RETURN_OFFBYONE)], "5171", TEST),
    ("LLR-5008.1", VIEWS, [(PAD_RETURN, PAD_RETURN_OFFBYONE)], "5171", TEST),
    # LLR-5008.2 — the memo bypasses _strip (TC-5172)
    ("LLR-5008.2", VIEWS, [(PAD_RETURN, PAD_RETURN_BYPASS)], "5172", TEST),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    missing = []
    for name, product, replacements, _k, _tf in MUTANTS:
        text = (REPO / product).read_text(encoding="utf-8")
        for old, _new in replacements:
            if old not in text or text.count(old) != 1:
                missing.append(f"{name}: {product}: {old[:60]!r} "
                               f"(count={text.count(old)})")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):          # project dirs the tests need
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("pyproject.toml",):             # pytest rootdir config
        shutil.copy2(REPO / name, TREE / name)


def run_pytest(k: str, testfile: str, timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls", ""]
    for name, product, replacements, k, testfile in MUTANTS:
        source = TREE / product
        pristine = source.read_text(encoding="utf-8")
        text = pristine
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        source.write_text(pristine, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
