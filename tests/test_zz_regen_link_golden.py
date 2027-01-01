"""Regenerate tests/milestone_row_link_golden.json from the product (incB3, R-E4-11).

Run only on purpose: `REGEN_LINK_GOLDEN=1 python -m pytest tests/test_zz_regen_link_golden.py`.
The link frame is the gantt with a linking overlay; incB3 changes its project rows' gap
text (`8d spare` -> `6 wd spare`), so the golden is rewritten from the product and its
diff checked to hold only that text.
"""
import json
import os

import pytest

from test_milestone_row import GOLDEN, _pin_today, gantt, home, keys  # noqa: F401  (fixtures; _pin_today freezes the date, autouse)


def test_link_golden_holds_expected_sizes():
    """Verify the committed link golden artifact exists and holds both expected sizes."""
    assert GOLDEN.is_file(), f"missing golden file: {GOLDEN}"
    data = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert set(data.get("frames", ())) == {"118x30", "80x24"}


@pytest.mark.skipif(not os.environ.get("REGEN_LINK_GOLDEN"), reason="regeneration only")
@pytest.mark.parametrize("size", [(118, 30), (80, 24)])
async def test_regen(home, size):
    async with gantt(home, size=size, sel="tm4") as (app, pilot):
        await keys(pilot, "L")
        t = app.screen.query_one("#glink-frame").content
        data = json.loads(GOLDEN.read_text(encoding="utf-8"))
        data["frames"][f"{size[0]}x{size[1]}"] = {"plain": t.plain, "markup": t.markup}
        GOLDEN.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
