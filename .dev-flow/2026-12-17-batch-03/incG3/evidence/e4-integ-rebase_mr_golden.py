"""Recompute ONLY `hint` and `keys_window` of `tests/milestone_row_present_base.json` (E4
integration of incG3+G4; the G4 tester re-baselined `bindings` and `keys_lines` of the same
oracle for TC-4926 but left these two, which incG4 moves too).

    hint.<v>-<W>x<H>    LLR-5734.4 + incG4 §9 rows HLR-1904/HLR-2002/HLR-2405 (`e entries`)
    keys_window.<v>     LLR-5734.3 + incG4 §9 row LLR-2403.2 (the `e E` row in the window)

Each value is read the way its tests read it: the hint row through the app
(`test_present_milestone_row_at.py::test_AT_4655`: `R` on `tm2`, the view's key, the
`#present-hint` text), the window as the `?` key paints it (`#pk-text`) in views 1, 2, 3.
`--check` proves the formula: on the batch base 597412a every recomputed value must equal
the committed oracle (captured on 8ca174c).

Usage (throwaway HOME):
    python e4-integ-rebase_mr_golden.py <tree root> --check | --write
"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
MODE = sys.argv[2]
assert MODE in ("--check", "--write")
HOME = Path(tempfile.mkdtemp(prefix="mr-golden-"))
os.environ["HOME"] = str(HOME)
Path.home = classmethod(lambda cls: HOME)                # as the tests' `home` fixture
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
import taskboard                                         # noqa: E402
print(taskboard.__file__)
import milestone_row_present_fixture as mp               # noqa: E402

GOLD = ROOT / "tests" / "milestone_row_present_base.json"
raw = GOLD.read_text(encoding="utf-8")
gold = json.loads(raw)


async def _hints(size) -> dict:
    W, H = size
    out = {}
    async with mp.present(HOME / ".taskboard", size, sel="tm2") as (app, pilot):
        for v in (1, 2, 3):
            await mp.keys(pilot, str(v))
            out[f"{v}-{W}x{H}"] = mp.hint(app)
    return out


async def _windows() -> dict:
    out = {}
    async with mp.present(HOME / ".taskboard", (118, 30), sel="tm2") as (app, pilot):
        for v in (1, 2, 3):
            await mp.keys(pilot, str(v), "question_mark")
            c = app.screen.query_one("#pk-text").content
            out[str(v)] = c.plain if hasattr(c, "plain") else str(c)
            await mp.keys(pilot, "escape")
    return out


new_hint = {}
for size in mp.SIZES:
    new_hint.update(asyncio.run(_hints(size)))
new_win = asyncio.run(_windows())
same = 0
for field, new in (("hint", new_hint), ("keys_window", new_win)):
    if new == gold[field]:
        same += 1
        print(f"SAME     {field}")
    else:
        for k in new:
            if new[k] != gold[field].get(k):
                print(f"CHANGED  {field}.{k}\n  was {gold[field].get(k)!r}\n  now {new[k]!r}")
if MODE == "--check":
    print(f"check: {same}/2 fields equal the committed oracle")
    sys.exit(0 if same == 2 else 1)
assert set(new_hint) == set(gold["hint"]) and set(new_win) == set(gold["keys_window"])
gold["hint"], gold["keys_window"] = new_hint, new_win
# keep the file's own layout: the committed oracle round-trips with indent=1
assert json.dumps(json.loads(raw), indent=1, ensure_ascii=False) + "\n" == raw
GOLD.write_text(json.dumps(gold, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {GOLD}")
