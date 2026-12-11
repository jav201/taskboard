"""Generate `tests/band_shed_base_frames.json` — the `cb239a1` band frames.

LLR-5101.3 ("every `ends` fact sits at the same cell offset as on `cb239a1`")
and LLR-5101.5 ("every band line equals the `cb239a1` frame" at 196) are judged
against the base.  This very worktree IS the base, so this script captures the
frames the base renders now and writes them to a committed file the tests load
(the tests never retype a frame).

Boards and TODAYs, from the committed fixtures (never retyped):
  - fixture F   (tests/test_project_finish.py, TODAY 2026-01-08)
  - kg_board    (tests/kg_board.py,             TODAY = kg_board.TODAY)

Both views (kanban `▐`, chain map `─▌`) at 196 columns, every band line.

Usage, from the repository root:

    python tests/make_band_shed_base_frames.py

It writes `tests/band_shed_base_frames.json` (path relative to this file).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# The repository root (the worktree) first, so `taskboard` is THIS tree, and
# the tests/ folder next, so the fixture modules import.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import kg_board  # noqa: E402
import test_project_finish as tpf  # noqa: E402
from taskboard import views as v  # noqa: E402

WIDTH = 196


def kanban_bands(b, today, width, height=60):
    lines = v.render_kanban(b, False, None, today, width=width,
                            height=height).plain.split("\n")
    return {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("▐ ")}


def chainmap_bands(b, today, width, height=60):
    lines = v.render_chainmap(b, False, None, today, width=width,
                              height=height).plain.split("\n")
    return {ln[2:].split("  ")[0]: ln for ln in lines if ln.startswith("─▌")}


def main() -> None:
    f = tpf.fixture_f("/tmp/band-shed-fixture-f-never-saved.json")
    kg = kg_board.build("/tmp/band-shed-kg-never-saved.json")
    frames = {
        "fixture_f": {
            "kanban": kanban_bands(f, tpf.TODAY, WIDTH),
            "chainmap": chainmap_bands(f, tpf.TODAY, WIDTH),
        },
        "kg_board": {
            "kanban": kanban_bands(kg, kg_board.TODAY, WIDTH),
            "chainmap": chainmap_bands(kg, kg_board.TODAY, WIDTH),
        },
    }
    out = Path(__file__).resolve().parent / "band_shed_base_frames.json"
    out.write_text(json.dumps(frames, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"wrote {out}")
    for board, views in frames.items():
        for view_name, bands in views.items():
            print(f"  {board} {view_name}: {sorted(bands)}")


if __name__ == "__main__":
    main()
