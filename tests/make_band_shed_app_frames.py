"""Write `band_shed_app_frames.json`: the band lines the APP paints at 196x62 on the
batch base (keys 4 and 6), for AT-5102 (LLR-5101.5).

The direct-render base frames (`band_shed_base_frames.json`) differ from what the app
paints: the app opens `kg_board` with API Platform `on_track`, so its band has no
`at risk` (on the base too). AT-5102 drives the app, so it is judged against frames
the app painted on the base. Run this with the BASE tree as the working directory:

    PYTHONPATH=. python tests/make_band_shed_app_frames.py
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pytest  # noqa: E402  (MonkeyPatch only)

import test_band_shed as tbs  # noqa: E402
import test_project_finish as tpf  # noqa: E402
import kg_board  # noqa: E402

OUT = Path(__file__).with_name("band_shed_app_frames.json")


async def _frames(board, today) -> dict:
    mp = pytest.MonkeyPatch()
    try:
        tbs._freeze(mp, today)
        app = tbs._mk_app(tbs._saved(board))
        out = {}
        async with app.run_test(size=(196, 62), notifications=True) as pilot:
            await pilot.press("4")
            await pilot.pause()
            out["kanban"] = tbs._band_lines(tbs._painted(app), "▐ ")
            await pilot.press("6")
            await pilot.pause()
            out["chainmap"] = tbs._band_lines(tbs._painted(app), "─▌")
        return out
    finally:
        mp.undo()


async def main() -> None:
    import taskboard
    root = Path(tempfile.mkdtemp())
    # never the operator's real home (tests/conftest.py's rule, outside pytest too)
    fake_home = root / "home"
    fake_home.mkdir()
    Path.home = classmethod(lambda cls: fake_home)
    # the milestone offer is answered, as tests/conftest.py's seam does
    import taskboard.app as app_mod
    app_mod.milestones_marked = lambda settings: True
    (root / "f").mkdir()
    (root / "k").mkdir()
    data = {"package": taskboard.__file__,
            "fixture_f": await _frames(tbs._fixture_f(root / "f"), tpf.TODAY),
            "kg_board": await _frames(tbs._kg(root / "k"), kg_board.TODAY)}
    data.pop("package")
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", OUT, "from", taskboard.__file__)


if __name__ == "__main__":
    asyncio.run(main())
