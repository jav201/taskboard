"""Turn `audit.json` (probe_r0.py's run) into the markdown tables pasted in `e1-notes.md`.
Reads only `audit.json`; prints to stdout. Stdlib only.

    python3 -I audit_table.py > audit-table.md
"""
import json
import pathlib
import re

D = json.loads((pathlib.Path(__file__).parent / "audit.json").read_text(encoding="utf-8"))
KM = D["keymap"]
SURV = D["surveys"]
INV = {(r["context"], r["show"]): r for r in D["invocations"]}
CTX = list(SURV)
BATCH8 = ["p", "Q", "y"]
SCOPED = [k["show"] for k in KM if k["views"]]
AUDITED = BATCH8 + SCOPED
BY_SHOW = {k["show"]: k for k in KM}

msgs: dict[str, str] = {}


def msg_id(text: str) -> str:
    for mid, t in msgs.items():
        if t == text:
            return mid
    mid = f"m{len(msgs) + 1}"
    msgs[mid] = text
    return mid


def entries(text: str) -> set[str]:
    """`<show> <label>` entries of a band or global text (whitespace runs collapsed)."""
    return set(re.sub(r"\s+", " ", text).strip().split("  ")) if text else set()


def legend_cell(s: dict, k: dict) -> str:
    if s.get("question_opens") != "HelpModal":
        return "n/a"
    band = re.sub(r"[ ]{2,}", "  ", s["help_band"])
    glob = s["help_global"]
    want_b = f"{k['show']:<3} {k['label']}".strip()
    want_g = f"{k['show']} {k['label']}"
    in_b = any(re.sub(r"\s+", " ", line).find(re.sub(r"\s+", " ", want_b)) >= 0
               for line in s["help_band"].split("\n"))
    in_g = want_g in re.sub(r"\s+", " ", glob)
    return "B" if in_b else ("G" if in_g else "–")


def palette_cell(s: dict, k: dict) -> str:
    rows = s.get("mpalette_all")
    if rows is None:
        return "n/a"
    return "P" if f"{k['show']}  {k['label']}" in rows else "–"


def invoke_cell(s: dict, k: dict) -> str:
    r = INV.get((s["context"], k["show"]))
    if r is None:
        return "–" if s.get("mpalette_all") is not None else "n/a"
    v = r["verdict"]
    if v == "refuses":
        warn = [n[2] for n in r["notes"] if n[0] in ("warning", "error")]
        return "R:" + msg_id(warn[0])
    return {"acts": "A", "acts unseen": "U", "silent": "S", "crash": "X"}[v]


def short(ctx: str) -> str:
    return ctx.split()[0]


print("### A. Per key and context: `?` legend · `?`→`?` palette · what choosing it there does\n")
print("Cell = legend/palette/choice. Legend: `B` the view's Keys band, `G` the Global line, `–` "
      "not listed, `n/a` `?` opens no help there. Palette (`?` then `?`, `modals.CommandPalette`): "
      "`P` listed, `–` not listed, `n/a` unreachable. Choice from that palette: `A` acts, "
      "`R:mN` refuses with notice mN, `U` changes the board or the app's state but nothing on the screen, `S` nothing changes at all, `X` crash, `–` not listed.\n")
head = "| key | " + " | ".join(short(SURV[c]["context"]) for c in CTX) + " |"
print(head)
print("|" + "---|" * (len(CTX) + 1))
for show in AUDITED:
    k = BY_SHOW[show]
    cells = []
    for c in CTX:
        s = SURV[c]
        cells.append(f"{legend_cell(s, k)}/{palette_cell(s, k)}/{invoke_cell(s, k)}")
    views = ",".join(k["views"]) if k["views"] else "all"
    print(f"| `{show}` {k['label']} ({views}) | " + " | ".join(cells) + " |")
print()
print("Contexts: " + " · ".join(f"`{short(SURV[c]['context'])}` {SURV[c]['context']}"
                                 for c in CTX) + ".\n")
print("Notices:\n")
for mid, t in msgs.items():
    print(f"- **{mid}** `{t}`")
print()

print("### B. The owner's words in both palettes\n")
print("| context | palette | " + " | ".join(f"`{w}`" for w in D["owner_words"]) + " |")
print("|" + "---|" * (len(D["owner_words"]) + 2))
for c in CTX:
    s = SURV[c]
    if s.get("mpalette_words") is not None:
        cells = [", ".join(f"`{x}`" for x in s["mpalette_words"][w]) or "none"
                 for w in D["owner_words"]]
        print(f"| {short(s['context'])} | `?`→`?` | " + " | ".join(cells) + " |")
    if s.get("ctrlp_words") is not None:
        cells = []
        for w in D["owner_words"]:
            rows = s["ctrlp_words"][w]
            cells.append("none" if not rows or all("No matches" in r for r in rows)
                         else ", ".join(f"`{r[:30]}`" for r in rows))
        print(f"| {short(s['context'])} | `ctrl+p` | " + " | ".join(cells) + " |")
print()
print("### C. `ctrl+p` with an empty query (its discovery rows), per context\n")
seen = {}
for c in CTX:
    s = SURV[c]
    key = tuple(r.split(" ")[0] for r in (s.get("ctrlp_discovery") or []))
    seen.setdefault(key, []).append(short(s["context"]))
for key, cs in seen.items():
    print(f"- {', '.join(cs)}: " + ", ".join(f"`{x}`" for x in key))
print()
print("### D. What `?` does where it opens no help\n")
for c in CTX:
    s = SURV[c]
    if s.get("question_opens") != "HelpModal":
        print(f"- {s['context']}: the top screen stays `{s['question_opens']}`; its bottom row "
              f"after `?`: `{(s.get('after_question_rows') or [''])[-1].strip()[:110]}`")
print()
print("### E. Every choice from the `?`→`?` palette that changed nothing at all (`S`)\n")
by: dict = {}
for r in D["invocations"]:
    if r["verdict"] == "silent":
        by.setdefault(f"`{r['show']}` {r['label']}", []).append(short(r["context"]))
for k, cs in by.items():
    print(f"- {k}: {', '.join(cs)}")
print()
from collections import Counter
cnt = Counter(r["verdict"] for r in D["invocations"])
print(f"Totals: {len(D['invocations'])} choices — " + ", ".join(f"{v} {n}" for v, n in
                                                                  sorted(cnt.items())) + ".")
