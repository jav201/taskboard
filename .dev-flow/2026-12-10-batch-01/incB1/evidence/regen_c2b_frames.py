"""Regenerate the C-2b oracle frames (TC-801, TC-802) from the product, under R-E4-4.

R-OWN-1 makes a chain-map band shed its `ends` fact first, so the 118x30 and 80x24
frames that batch 2026-12-08-batch-01 regenerated with `ends` first (R-E5-5) change.
The frames are this renderer's bytes on the same frozen fixture, written CRLF as they
ship. Run from the repository root: `PYTHONPATH=.:tests python <this file>`.
"""
import sys
from pathlib import Path
from tempfile import mkdtemp

import kg_board
from kg_board import TODAY
from taskboard import models, views

ROOT = Path(__file__).resolve().parents[4]
FRAMES = ROOT / ".dev-flow" / "2026-10-07-batch-06" / "evidence" / "frames"


class _Today(kg_board.date):
    @classmethod
    def today(cls):
        return TODAY


views.date = models.date = kg_board.date = _Today
b = kg_board.shifted(Path(mkdtemp()) / "board.json")
b.project_by_id("pdwh").extra["date_links"] = "together"
b.save()
for (w, h) in ((118, 30), (80, 24)):
    rows = views.render_chainmap(b, False, "tm3", TODAY, width=w, height=h).plain.split("\n")
    (FRAMES / f"C-2b-{w}x{h}.txt").write_bytes(("\r\n".join(rows) + "\r\n").encode("utf-8"))
    print(f"C-2b-{w}x{h}.txt", len(rows), "rows from", views.__file__)
