"""Recompute ONLY the incT4 examples.json fields that incG4 moves (E4 integration of incG3+G4,
brief item (a): the G4 tester's gap G-1).

    present_hint.<acme|every>.<196|118|80>   LLR-5734.4 + incG4 §9 row HLR-2402 (the hint
                                             wordings gain `e entries`; the chip stays first)
    keys.present_bindings                    LLR-5734.5 + incG4 §9 row HLR-2403 (the `e E` row)
    goldens.present                          tests/milestone_row_present_base.json, re-baselined
                                             by the G4 tester for TC-4926 (§9 HLR-4506)

Each value uses the generator's own formula (`incT4/examples/compute_examples.py`: the hint at
:668-680, the bindings at :868, `_counts` at :884-903) on the REAL product.  The generator cannot
run whole on the merged tree (its in-memory lens and prototype wrappers predate batch 5's shipped
lens), so the lens comes from the test fixture's `three_lens` — the composition TC-6042 itself
uses.  `--check` proves the formula on a tree: every recomputed field must equal the committed
value (run it on the batch base 597412a, where nothing of incG4 is in).

Usage (throwaway HOME):
    python e4-integ-rebase_inct4.py <tree root> --check     # compare, write nothing
    python e4-integ-rebase_inct4.py <tree root> --write     # write the three fields
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
MODE = sys.argv[2]
assert MODE in ("--check", "--write")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
import taskboard                                         # noqa: E402
print(taskboard.__file__)
from taskboard import app as app_module, keymap          # noqa: E402
from lens_drawn_fixture import three_lens                # noqa: E402

EX = ROOT / ".dev-flow/2026-12-17-batch-01/incT4/examples/examples.json"
raw = EX.read_text(encoding="utf-8")
o = json.loads(raw)
assert json.dumps(o, indent=1, ensure_ascii=False) + "\n" == raw     # round-trips

new = {"present_hint": {}, "present_bindings": None, "present": None}
tmp = Path(tempfile.mkdtemp(prefix="inct4-rebase-"))
for key, tag in (("acme", "acme"), ("every", None)):
    lens, _built = three_lens(tmp / key, tag=tag)
    scr = app_module.PresentScreen(lens, lens.projects[0].id, lens.projects[0].name, None)
    new["present_hint"][key] = {str(w): scr._hint(w).plain.rstrip() for w in (196, 118, 80)}
new["present_bindings"] = [b for row in keymap.PRESENT_KEYS for b, _a in row.binds]


def _counts(path: Path) -> dict:                         # compute_examples.py:884-895
    d = json.loads(path.read_text(encoding="utf-8"))
    out = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    out["rows"] = sum(len(v) for v in d["rows"].values())
    out["row_frames"] = len(d["rows"])
    out["hints"] = len(d["hint"])
    out["deck_hashes"] = len(d["deck_l0"]) + len(d["deck_app"])
    return out


new["present"] = {"path": "tests/milestone_row_present_base.json",
                  **_counts(ROOT / "tests/milestone_row_present_base.json")}
assert new["present"]["rows"] == 22 and new["present"]["hints"] == 6
assert new["present"]["deck_hashes"] == 6                 # compute_examples.py:907-909

old = {"present_hint": {k: {w: o["present_hint"][k][w] for w in ("196", "118", "80")}
                        for k in ("acme", "every")},
       "present_bindings": o["keys"]["present_bindings"],
       "present": o["goldens"]["present"]}
same = 0
for field in ("present_hint", "present_bindings", "present"):
    if new[field] == old[field]:
        same += 1
        print(f"SAME     {field}")
    else:
        print(f"CHANGED  {field}\n  was {json.dumps(old[field], ensure_ascii=False)}"
              f"\n  now {json.dumps(new[field], ensure_ascii=False)}")
if MODE == "--check":
    print(f"check: {same}/3 fields equal the committed examples")
    sys.exit(0 if same == 3 else 1)
for k in ("acme", "every"):
    o["present_hint"][k].update(new["present_hint"][k])
o["keys"]["present_bindings"] = new["present_bindings"]
o["goldens"]["present"] = new["present"]
EX.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {EX}")
