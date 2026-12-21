"""Computed examples for incR0a (batch 2026-12-18-batch-02): the `ctrl+p` palette's rows, search
and refusals, and the `?` legends' Global line. Every value `01-requirements.md` cites is read
from `examples.json`, which this script writes; none is typed.

Derived from incR0's E1 script (`incR0/examples/compute_examples.py`) at E3, with the rulings
applied: the Spanish search words, accent-blind and in any order (R-E1-B9-1, R-E3-B9-5); the key
names as extra words (E3-R0-13); over the capture pad and the Plan only `q` runs (R-E3-B9-2);
no `B Boards` row over the boards home (E3-R0-20); Textual's commands but `Quit`, `Maximize` and
`Minimize`, matched by the same tiers after the seat rows (E3-R0-12); the held screens, the
presentation and a picker as contexts (E3-R0-15). The 80x24 drawing moved to incR0b.

How:
- HOME is a throwaway folder, set BEFORE `taskboard` is imported; the clipboard is stubbed;
  TODAY is frozen at Friday 2026-12-18 (`tests/plan_view_fixture.freeze`).
- The shipped facts come from the shipped code (`keymap.KEYMAP`, `modals.global_lines`, the real
  `TaskboardApp` through `run_test`).
- R0a's rules are MIRRORED below (`r0a_*`, `tier`, `search`, `gate_*`), each function the text of
  one requirement in code.
- Writes only `examples.json` beside this file (and board files under the throwaway HOME).

    /home/javierg/github/taskboard/.venv/bin/python compute_examples.py   (from any folder)
"""
from __future__ import annotations

import asyncio
import atexit
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HOME = tempfile.mkdtemp(prefix="tb-r0a-examples-")
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]
sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
assert (ROOT / "taskboard").is_dir(), ROOT
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

import taskboard  # noqa: E402
assert pathlib.Path(taskboard.__file__).resolve().is_relative_to(ROOT.resolve())
import plan_view_fixture as pf  # noqa: E402

MP = pytest.MonkeyPatch()
pf.freeze(MP)
from taskboard import app as app_mod, keymap, modals, models  # noqa: E402

for m in (models, app_mod, modals):
    for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                    ("grab_clipboard_image", None)):
        if hasattr(m, fn):
            MP.setattr(m, fn, lambda *a, _r=ret, **k: _r)

TODAY = pf.TODAY
OUT: dict = {"today": TODAY.isoformat(), "today_weekday": TODAY.strftime("%A")}
assert OUT["today"] == "2026-12-18" and OUT["today_weekday"] == "Friday"
import importlib.metadata  # noqa: E402
OUT["textual"] = importlib.metadata.version("textual")


# =============================================================================================
# The seat, shipped
# =============================================================================================
def row_of(k) -> dict:
    return {"keys": k.keys, "show": k.show, "action": k.action, "label": k.label,
            "universal": k.universal, "priority": k.priority,
            "views": list(k.views) if k.views else None, "primary": k.primary,
            "group": k.group, "bar": k.bar, "words": []}


SHIPPED = [row_of(k) for k in keymap.KEYMAP]
VIEW_ROWS = [r for r in SHIPPED if r["action"].startswith("view(")]
VIEW_OF = {r["action"][6:-2]: (r["show"], r["label"]) for r in VIEW_ROWS}     # mode -> (key, label)
VIEW_ORDER = [r["action"][6:-2] for r in VIEW_ROWS]                             # 1..9, 0
OUT["seat_shipped"] = {
    "rows": len(SHIPPED),
    "q_row": next(r for r in SHIPPED if r["show"] == "Q"),
    "p_row": next(r for r in SHIPPED if r["show"] == "p"),
    "y_row": next(r for r in SHIPPED if r["show"] == "y"),
    "has_ctrl_p": any(r["keys"] == "ctrl+p" for r in SHIPPED),
    "view_scoped": [r["show"] for r in SHIPPED if r["views"]],
    "views": {mode: {"key": VIEW_OF[mode][0], "label": VIEW_OF[mode][1]} for mode in VIEW_ORDER},
}

# =============================================================================================
# R0a's rules, mirrored
# =============================================================================================
CTRL_P = {"keys": "ctrl+p", "show": "^p", "action": "command_palette", "label": "Palette",
          "universal": True, "priority": True, "views": None, "primary": False,
          "group": "system", "bar": False, "words": []}
Q_NAME = "New project"
# LLR-5902.3 (R-E1-B9-1, R-E3-B9-5, E3-R0-13): the extra words, by the row's shown key. Data,
# matched and never painted. `p` is found by `plan` through its own name; `2 Agenda` by its
# own name; `postmortem` is R3's row (I-R0-1).
WORDS = {
    "y": ["tray", "avisos", "bandeja"],
    "Q": ["nuevo proyecto"],
    "1": ["carriles"], "3": ["cronograma"], "4": ["tarjetas"], "5": ["enfoque"],
    "6": ["cadenas"], "7": ["flujo"], "8": ["reunión"], "9": ["personas"],
    "0": ["configuración", "ajustes"],
    "⇥": ["tab"], "↵": ["enter"], "␣": ["space"], "^s": ["ctrl+s"], "esc": ["escape"],
    "del": ["delete"],
}
PALETTE_TITLE = "Palette"
SCREEN_KEYS = ("quit", "agenda_all", "people_directory", "marks_manager", "added_list", "capture")
TEXT_SCREENS = ("CaptureView", "PlanView")          # R-E3-B9-2: keys are typed text there
TEXTUAL_DROPPED = ("Quit", "Maximize", "Minimize")  # E3-R0-12: removed, not guarded


def r0a_seat() -> list[dict]:
    """LLR-5905.1/.2, LLR-5902.3: the shipped rows, `Q` named `New project`, the extra words,
    and the `ctrl+p` row declared right after `B Boards` (the system group)."""
    rows = []
    for r in SHIPPED:
        r = dict(r)
        if r["show"] == "Q":
            r["label"] = Q_NAME
        r["words"] = list(WORDS.get(r["show"], []))
        rows.append(r)
        if r["show"] == "B":
            rows.append(dict(CTRL_P))
    return rows


SEAT = r0a_seat()
assert all(any(r["show"] == k for r in SEAT) for k in WORDS), "a WORDS key names no seat row"


def join_or(items: list[str]) -> str:
    """`A`, `A or B`, `A, B or C` (LLR-5903.7)."""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " or " + items[-1]


def where_views(row: dict) -> list[str]:
    """The row's views in the view keys' order (1, 2, … 9, 0)."""
    return [m for m in VIEW_ORDER if m in (row["views"] or ())]


def where_phrase(row: dict) -> str:
    return join_or([VIEW_OF[m][1] for m in where_views(row)])


def where_keys(row: dict) -> str:
    return join_or([VIEW_OF[m][0] for m in where_views(row)])


def help_of(row: dict) -> str:
    """LLR-5901.3: a view-scoped row's help line; every other row has none."""
    return f"works in {where_phrase(row)}" if row["views"] else ""


def refuse_view(row: dict) -> str:
    """LLR-5903.2."""
    return f"{row['label']} works in {where_phrase(row)} — press {where_keys(row)} first."


def refuse_screen(row: dict) -> str:
    """LLR-5903.3."""
    return f"{row['label']} works on the board — esc leaves this screen first."


def live(row: dict, view: str) -> bool:
    return row["views"] is None or view in row["views"]


def palette_rows(view: str, home: bool = False) -> list[dict]:
    """LLR-5901.4: every seat row but the palette's own, the rows live in `view` first —
    universal first, then seat order — then the others in seat order. LLR-5901.7: over the
    boards home, no `B Boards` row."""
    rows = [r for r in SEAT if r["action"] != "command_palette"
            and not (home and r["action"] == "boards")]
    return sorted(rows, key=lambda r: (not live(r, view), not (r["universal"] and live(r, view))))


def row_text(r: dict) -> str:
    """LLR-5901.2: `<show>  <name>`; a Textual command reads its title."""
    return f"{r['show']}  {r['label']}" if r["show"] else r["label"]


def clean(q: str) -> str:
    """Control characters removed (the shipped `models.strip_controls`), outer whitespace
    trimmed, inner runs of whitespace one space; case and accents kept."""
    return " ".join(models.strip_controls(q).split())


def fold(q: str) -> str:
    """LLR-5902.9: cleaned, the accents dropped by the shipped `models._fold` (NFKD, combining
    marks removed, lower-cased), then `str.casefold`."""
    return models._fold(clean(q)).casefold()


def tier(r: dict, q: str, cq: str | None = None, fq: str | None = None) -> int:
    """LLR-5902.2: 3 the cleaned query is the key (case kept) or the folded name; 2 the folded
    name, one of its words, or an extra word (or one of its words) starts with the folded
    query; 1 every word of the folded query is held by the key, the name or an extra word
    (LLR-5902.10: any order); 0 no match. The query is cleaned and folded once per search
    (`cq`, `fq`), as the provider does (LLR-5902.8)."""
    cq = clean(q) if cq is None else cq
    f = fold(q) if fq is None else fq
    name = fold(r["label"])
    extra = [fold(w) for w in r["words"]]
    words = name.split() + extra + [p for w in extra for p in w.split()]
    if (r["show"] and cq == r["show"]) or f == name:
        return 3
    if name.startswith(f) or any(w.startswith(f) for w in words):
        return 2
    fields = [fold(r["show"]), name] + extra
    if all(any(part in fld for fld in fields) for part in f.split()):
        return 1
    return 0


def textual_rows(titles: list[str]) -> list[dict]:
    """LLR-5901.5: Textual's own commands as rows with no key, `Quit`, `Maximize` and
    `Minimize` removed, sorted by title."""
    return [{"show": "", "label": t, "words": [], "views": None, "universal": False,
             "action": f"textual:{t}"} for t in sorted(titles) if t not in TEXTUAL_DROPPED]


def search(view: str, q: str, titles=("Keys", "Quit", "Screenshot", "Theme"),
           home: bool = False) -> list[str]:
    """LLR-5902.1/.2, LLR-5901.6: the matching rows by tier, ties in discovery order (the seat
    rows, then Textual's); an empty folded query lists every row (LLR-5902.6)."""
    rows = palette_rows(view, home) + textual_rows(list(titles))
    cq = clean(q)
    fq = models._fold(cq).casefold()
    if not fq:
        return [row_text(r) for r in rows]
    tiers = [(tier(r, q, cq, fq), i, r) for i, r in enumerate(rows)]
    return [row_text(r) for _t, _i, r in sorted((-t, i, r) for t, i, r in tiers if t)]


# =============================================================================================
# Palette: rows, search, refusals
# =============================================================================================
OUT["seat_r0a"] = {
    "ctrl_p_row": CTRL_P,
    "ctrl_p_index": next(i for i, r in enumerate(SEAT) if r["action"] == "command_palette"),
    "q_label": {"before": OUT["seat_shipped"]["q_row"]["label"], "after": Q_NAME},
    "words": {r["show"]: r["words"] for r in SEAT if r["words"]},
    "y_words": WORDS["y"],
    "rows": len(SEAT),
    "palette_rows": len(SEAT) - 1,
    "palette_rows_home": len(palette_rows("kanban", home=True)),
}

pal = {}
for view in VIEW_ORDER:
    rows = palette_rows(view)
    pal[view] = {
        "live": sum(live(r, view) for r in rows),
        "rows": [row_text(r) for r in rows],
        "help": {row_text(r): help_of(r) for r in rows if help_of(r)},
        "first": row_text(rows[0]),
    }
pal["home"] = {"rows": [row_text(r) for r in palette_rows("kanban", home=True)]}
OUT["palette"] = pal
OUT["textual_listed"] = [r["label"] for r in textual_rows(["Keys", "Maximize", "Minimize", "Quit",
                                                           "Screenshot", "Theme"])]

OWNER_WORDS = ["plan", "new project", "notices", "tray", "avisos", "bandeja", "nuevo proyecto",
               "proyecto nuevo"]
OUT["owner_words"] = OWNER_WORDS
OUT["search"] = {view: {w: search(view, w) for w in OWNER_WORDS} for view in VIEW_ORDER}

# the Spanish view words, accent-blind (LLR-5902.9), and the key names (E3-R0-13)
SPANISH = ["carriles", "agenda", "cronograma", "tarjetas", "enfoque", "cadenas", "flujo",
           "reunión", "reunion", "REUNIÓN", "personas", "configuración", "configuracion",
           "ajustes", "plan"]
KEY_NAMES = ["tab", "enter", "space", "ctrl+s", "escape", "delete"]
OUT["search_es"] = {w: search("kanban", w)[:3] for w in SPANISH}
OUT["search_es_first"] = {w: search("kanban", w)[0] for w in SPANISH}
OUT["search_keynames_first"] = {w: search("kanban", w)[0] for w in KEY_NAMES}
# the E1 rule (casefold only, no accent drop) for the NC of LLR-5902.9
OUT["search_es_casefold_only"] = {
    w: [row_text(r) for r in palette_rows("kanban")
        if " ".join(models.strip_controls(w).split()).casefold()
        in (r["label"].casefold() + " " + " ".join(x.casefold() for x in r["words"]))]
    for w in ("reunion", "configuracion")}

MORE = ["q", "Q", "proj", "sort", "  NEW   Project ", "^p", "palette", "[b]plan[/b]",
        "pl\x00an", "pl\x1b[31man", "x" * 10_000, "   ", "zzz", "AVISOS", "#", "esc", "focus",
        "s", "theme", "quit", "keys", "screen", "max"]
OUT["search_more"] = {repr(q)[:60]: search("kanban", q) for q in MORE}
OUT["search_more_keys"] = [repr(q)[:60] for q in MORE]
# where Textual's `Screenshot` lands for `s`: after every seat row of its tier
_s = OUT["search_more"][repr("s")]
OUT["search_s_screenshot_index"] = _s.index("Screenshot")
_seat_text = {row_text(r): r for r in SEAT}
OUT["search_s_seat_tier2_last"] = max(i for i, t in enumerate(_s)
                                      if t in _seat_text and tier(_seat_text[t], "s") == 2)
OUT["search_s_tiers"] = {t: tier(_seat_text[t], "s") if t in _seat_text else
                         tier({"show": "", "label": t, "words": []}, "s") for t in _s}
OUT["search_max_over_plan"] = search("kanban", "max", titles=("Keys", "Maximize", "Quit",
                                                              "Screenshot", "Theme"))

_best = min((lambda t0: (search("kanban", "x" * 10_000), time.perf_counter() - t0)[1])
            (time.perf_counter()) for _ in range(3))
OUT["search_timing_mirror_s"] = round(_best, 5)


def r0a_global(view: str) -> list[str]:
    """LLR-5905.2: the `?` Global line's entries — the seat rows with `bar=False` live in the
    view, in seat order, `<show> <label>`."""
    return [f"{r['show']} {r['label']}" for r in SEAT if not r["bar"] and live(r, view)]


def shipped_global(view: str) -> list[str]:
    return [f"{k.show} {k.label}" for k in keymap.global_keys(view)]


OUT["global"] = {
    view: {"shipped": shipped_global(view), "r0a": r0a_global(view),
           "rows_r0a": {str(w): modals.global_lines(r0a_global(view), w) for w in (69, 103, 104)},
           "rows_shipped": {str(w): modals.global_lines(shipped_global(view), w)
                            for w in (69, 103, 104)}}
    for view in VIEW_ORDER
}

OUT["refuse_view"] = {r["show"]: refuse_view(r) for r in SEAT if r["views"]}
OUT["refuse_screen"] = {r["show"]: refuse_screen(r) for r in SEAT
                        if r["action"] != "command_palette"}
OUT["palette_title"] = PALETTE_TITLE
OUT["join_or"] = {"one": join_or(["Kanban"]), "two": join_or(["Gantt", "Kanban"]),
                  "six": join_or([VIEW_OF[m][1] for m in VIEW_ORDER[:6]])}
# E3-R0-9: a help line is escaped before Textual reads it as markup
from textual.markup import escape as _tx_escape  # noqa: E402
from textual.content import Content  # noqa: E402
_hostile = "works in [b]Kanban[/b]"
OUT["help_markup"] = {"raw": _hostile,
                      "painted_unescaped": Content.from_markup(_hostile).plain,
                      "painted_escaped": Content.from_markup(_tx_escape(_hostile)).plain}

# the main screen's gate: run, or refuse (the view message), per view and seat row
OUT["gate_main"] = {
    view: {row_text(r): ("run" if live(r, view) else refuse_view(r))
           for r in palette_rows(view)}
    for view in VIEW_ORDER
}
OUT["gate_main_counts"] = {view: sum(v != "run" for v in g.values())
                           for view, g in OUT["gate_main"].items()}

# =============================================================================================
# The real app: check_action and Textual's commands over every other screen
# =============================================================================================
STORE = pathlib.Path(HOME) / ".taskboard"


def fresh():
    shutil.rmtree(STORE, ignore_errors=True)
    return pf.build(STORE)


def gate_rule(name: str, stack_names: list[str], allowed: bool) -> bool:
    """LLR-5903.3/.4 (R-E3-B9-2): over the capture pad or the Plan only `quit` runs; over any
    other screen a screen key the shipped `check_action` allows there runs."""
    if any(n in TEXT_SCREENS for n in stack_names):
        return name == "quit" and allowed
    return allowed and name in SCREEN_KEYS


CONTEXTS = ("home", "capture", "plan", "form", "agenda", "people", "marks", "added",
            "present", "picker")


async def gate_screens() -> dict:
    out = {}
    for ctx in ("kanban",) + CONTEXTS:
        built = fresh()
        app = pf.make_app(built)
        async with app.run_test(size=(196, 62)) as pilot:
            await pf.boot(pilot, app)
            if ctx == "home":
                await pf.press(pilot, "B")
            elif ctx == "capture":
                await pf.press(pilot, "n")
            elif ctx == "plan":
                await pf.open_plan(pilot, app)
            elif ctx == "form":
                await pf.press(pilot, "Q")
            elif ctx == "agenda":
                await pf.press(pilot, "A")
            elif ctx == "people":
                await pf.press(pilot, "at")
            elif ctx == "marks":
                await pf.press(pilot, "percent_sign")
            elif ctx == "added":
                await pf.press(pilot, "N")
            elif ctx == "present":
                await pf.press(pilot, "R")
            elif ctx == "picker":
                await pf.press(pilot, "number_sign")
            await pf.settle(pilot, 3)
            top = type(app.screen).__name__
            stack = [type(s).__name__ for s in app.screen_stack]
            titles = [c.title for c in app.get_system_commands(app.screen)]
            entry = {"screen": top, "stack": stack, "textual_offered": titles,
                     "textual_listed": [r["label"] for r in textual_rows(titles)]}
            if ctx != "kanban":
                assert len(stack) > 1, (ctx, stack)
                home = top == "BoardsHome"
                shipped, gate = {}, {}
                for r in palette_rows(app.view_mode, home):
                    name = r["action"].split("(")[0]
                    ok = bool(app.check_action(name, ()))
                    shipped[row_text(r)] = ok
                    gate[row_text(r)] = ("run" if gate_rule(name, stack, ok)
                                         else refuse_screen(r))
                runs = sorted(k for k, v in gate.items() if v == "run")
                e1_runs = sorted(row_text(r) for r in palette_rows(app.view_mode, home)
                                 if shipped[row_text(r)]
                                 and r["action"].split("(")[0] in SCREEN_KEYS)
                entry.update({"listed": len(gate), "check_action_shipped": shipped,
                              "gate": gate, "runs": runs,
                              "refused": sum(v != "run" for v in gate.values()),
                              "runs_e1_rule": e1_runs, "view_mode": app.view_mode})
            out[ctx] = entry
    return out


async def main() -> None:
    OUT["gate_screens"] = await gate_screens()
    (HERE / "examples.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
    print("examples.json:", len(json.dumps(OUT)), "bytes;", len(OUT), "top keys")
    for ctx, g in OUT["gate_screens"].items():
        print(f"  {ctx:8} {g['screen']:22} listed={g.get('listed')} refused={g.get('refused')} "
              f"runs={g.get('runs')} textual={g['textual_listed']}")


if __name__ == "__main__":
    asyncio.run(main())
    MP.undo()
