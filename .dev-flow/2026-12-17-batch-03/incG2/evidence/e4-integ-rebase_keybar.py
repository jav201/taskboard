"""Recompute ONLY the key-bar-derived fields of incT2 and incS3 examples.json from the
REAL merged KEYMAP, with each generator's own formulas (the generators cannot run whole on
the merged tree: incT2 asserts K/J are absent, incS3 trips on a later batch's
`_real_board`). incT2's `_keymap_with_project_rows` and incS3's `_post_incs1_keymap` model
rows the merged KEYMAP already carries, so the real KEYMAP is used as is."""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))
import taskboard                                         # noqa: E402
print(taskboard.__file__)
from taskboard import keymap                             # noqa: E402

assert any(k.action == "week_later" for k in keymap.KEYMAP)          # incS1 rows present
assert any(k.keys == "K,shift+up" for k in keymap.KEYMAP)            # incT2 rows present
assert any(k.show == "E" for k in keymap.KEYMAP)                     # incG2 row present

# incT2 (compute_examples.py:584-604): keys.bar.widths
p = ROOT / ".dev-flow/2026-12-17-batch-01/incT2/examples/examples.json"
raw = p.read_text(encoding="utf-8")
o = json.loads(raw)
assert json.dumps(o, indent=1, ensure_ascii=False) + "\n" == raw     # round-trips
for width in (196, 194, 118, 80):
    entries, dropped = keymap.fit_bar(width, "kanban", "more")
    o["keys"]["bar"]["widths"][str(width)] = {
        "plain": keymap.key_bar_plain(width, "kanban", "more"),
        "dropped": dropped,
        "shows_K": any(show == "K" for show, _label in entries),
        "shows_J": any(show == "J" for show, _label in entries),
    }
p.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# incS3 (compute_examples.py:350-354): keybar.primary/more at widths["118"]["content"], bindings
p = ROOT / ".dev-flow/2026-12-17-batch-02/incS3/examples/examples.json"
raw = p.read_text(encoding="utf-8")
o = json.loads(raw)
assert json.dumps(o, indent=1, ensure_ascii=False) + "\n" == raw
width = o["widths"]["118"]["content"]
assert o["keybar"]["width"] == width
o["keybar"]["primary"] = keymap.key_bar_plain(width, "swimlanes", "primary")
o["keybar"]["more"] = keymap.key_bar_plain(width, "swimlanes", "more")
o["bindings"] = [{"keys": k.keys, "action": k.action, "label": k.label,
                  "priority": k.priority} for k in keymap.KEYMAP]
p.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("rewrote incT2 keys.bar.widths and incS3 keybar/bindings")
