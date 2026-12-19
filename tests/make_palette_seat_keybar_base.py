"""Generate `tests/palette_seat_keybar_base.json` — the key bar as shipped (base `b59f502`).

LLR-5905.4 (batch 2026-12-18-batch-02, incR0a, TC-7026): "the system shall keep the key bar as
shipped in every view, layer and width, `^p` never on it" — `keymap.key_bar_plain(w, view,
layer)` equal to the shipped for w ∈ {80, 118, 194, 196}, the 10 views and both layers (80
cases). This very worktree IS the base, so this script reads the bar the base draws now and
writes it to a committed file the test loads (the test never retypes a bar).

The widths and the views are read from the requirement's own records: the widths from
LLR-5905.4's threshold in `incR0a/01-requirements.md`, the views from `incR0a/examples/
examples.json` (`seat_shipped.views`).

Usage, from the repository root (HOME a throwaway folder, as for every process that imports
`taskboard`):

    HOME=$(mktemp -d) python tests/make_palette_seat_keybar_base.py

It writes `tests/palette_seat_keybar_base.json` (path relative to this file).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import taskboard  # noqa: E402
from taskboard import keymap  # noqa: E402

assert Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve()), taskboard.__file__
INC = ROOT / ".dev-flow" / "2026-12-18-batch-02" / "incR0a"
EX = json.loads((INC / "examples" / "examples.json").read_text(encoding="utf-8"))
REQ = (INC / "01-requirements.md").read_text(encoding="utf-8")
WIDTHS = [int(w) for w in re.search(r"w ∈ \{([0-9, ]+)\}", " ".join(REQ.split())).group(1).split(",")]
VIEWS = list(EX["seat_shipped"]["views"])
LAYERS = ("primary", "more")

head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                      capture_output=True, text=True).stdout.strip()
out = {"base": head, "widths": WIDTHS, "views": VIEWS, "layers": list(LAYERS),
       "has_ctrl_p": any(k.keys == "ctrl+p" for k in keymap.KEYMAP),
       "bars": {view: {str(w): {layer: keymap.key_bar_plain(w, view, layer) for layer in LAYERS}
                       for w in WIDTHS}
                for view in VIEWS}}
assert out["has_ctrl_p"] is False, "run this on the base tree (no ctrl+p seat row yet)"
path = Path(__file__).with_name("palette_seat_keybar_base.json")
path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"{path.name}: base {head}, {len(VIEWS)} views x {len(WIDTHS)} widths x {len(LAYERS)} "
      f"layers = {len(VIEWS) * len(WIDTHS) * len(LAYERS)} bars")
