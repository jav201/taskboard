"""R-BE-2 (batch end, F-CAP-2): re-derive incG4's width-dependent notice examples.

The full generator (`incG4/examples/compute_examples.py`) stops on this tree in its
hint-rows section (`ast.literal_eval` of `tests/test_present_narrow.py`'s THRESHOLDS
no longer parses — a pre-existing break, outside this pass). This driver runs the
generator's OWN source only up to its `# ---- the entries of the presentation` section
(the fixtures and the start notice, the toast width measured on the paint) and
rewrites in `examples.json` exactly the keys that depend on the toast's content width:
`toast` and `notice.{196,194,118,80,one,many,long}`. Every other key keeps its value.

    HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 \\
        python .dev-flow/2026-12-17-batch-03/evidence/regen_notice_examples.py
"""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path

sys.dont_write_bytecode = True
GEN = Path(__file__).resolve().parents[1] / "incG4" / "examples" / "compute_examples.py"
OUT = GEN.with_name("examples.json")
MARK = "# ---- the entries of the presentation"

src = GEN.read_text(encoding="utf-8")
assert src.count(MARK) == 1, "the generator's section marker moved"
mod = types.ModuleType("compute_examples_notice")       # dataclasses look their module up
mod.__file__ = str(GEN)
sys.modules[mod.__name__] = mod
ns = mod.__dict__
exec(compile(src[:src.index(MARK)], str(GEN), "exec"), ns)

ex = json.loads(OUT.read_text(encoding="utf-8"))
ex["toast"] = {"width": ns["TOAST_WIDTH"], "max_pct": ns["TOAST_MAX_PCT"],
               "pad_h": ns["TOAST_PAD_H"], "rack_bar": ns["TOAST_RACK_BAR"],
               "border_left": ns["TOAST_BORDER_LEFT"],
               "content_width": {str(w): ns["toast_content_width"](w) for w in ns["WIDTHS"]}}
for w in ns["WIDTHS"]:
    ex["notice"][str(w)] = ns["NOTICE"][str(w)]
ex["notice"]["one"] = ns["ONE_NOTICE"]
ex["notice"]["many"] = ns["MANY_NOTICE"]
ex["notice"]["long"] = ns["LONG_NOTICE"]
OUT.write_text(json.dumps(ex, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", OUT, "toast.content_width", ex["toast"]["content_width"])
