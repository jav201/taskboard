"""incR0a's seams (batch 2026-12-18-batch-02 · US-5901 · HLR-5901..HLR-5906): one palette on
`ctrl+p` that lists the key seat, finds a command by its key, its name or a listed Spanish word,
runs it where its key acts and says plainly where it works elsewhere; and the `?` legends.

Every expected value is read from `incR0a/examples/examples.json` (`EX`, `ex(...)`), from the
E1 audit of the shipped app (`incR0/audit/audit.json`, `audit-table.md`, `probe-ctrl-p.txt`),
or from the base tree's own key bar (`palette_seat_keybar_base.json`, written by
`make_palette_seat_keybar_base.py` on the base). None is retyped; no position or width is
counted by hand (tester card rule 2). incR3a's one seat row, `r  Postmortem`, is placed in R0a's
values by `_with_r3a` (re-baselined by R-E1-B9-8 / R-E1-R3-6, the R3 integration).

The product's new names (`keymap.palette_rows`, `palette_tier`, `works_in`, `refuse_view`,
`refuse_screen`, `app.SeatCommands`) do not exist on the base tree. They are reached lazily
(`need(...)` inside a test body, never at import or in a pytest fixture), so every file collects
on the base and each node fails RED there on its own. The pilot tests reach nothing private:
they press keys and read Textual's own `CommandPalette` (its `CommandInput` and `CommandList`).

TODAY is Friday 2026-12-18, frozen by `plan_view_fixture.freeze`; the boards are P2's round
(`plan_view_fixture.build`) under the test's own `tmp_path`; `Path.home()` is faked by
`tests/conftest.py`; the clipboard is stubbed; no network. incR0b's tests do not import this
module (R-E3-B9-1).
"""
from __future__ import annotations

import ast
import copy
import functools
import inspect
import json
import os
import re
import time
from pathlib import Path

import plan_view_fixture as pf
from taskboard import models

_REPO = Path(__file__).resolve().parents[1]
_BATCH = _REPO / ".dev-flow" / "2026-12-18-batch-02"
_INC = _BATCH / "incR0a"
_AUDIT = _BATCH / "incR0" / "audit"
EX = json.loads((_INC / "examples" / "examples.json").read_text(encoding="utf-8"))
AUDIT = json.loads((_AUDIT / "audit.json").read_text(encoding="utf-8"))
AUDIT_TABLE = (_AUDIT / "audit-table.md").read_text(encoding="utf-8")
PROBE_TXT = (_AUDIT / "probe-ctrl-p.txt").read_text(encoding="utf-8")
PROBE_PY = (_AUDIT / "probe_ctrl_p.py").read_text(encoding="utf-8")
REQ = (_INC / "01-requirements.md").read_text(encoding="utf-8")
README = _REPO / "README.md"
KEYBAR_BASE = json.loads(Path(__file__).with_name("palette_seat_keybar_base.json")
                         .read_text(encoding="utf-8"))

assert EX["today"] == pf.TODAY.isoformat() and EX["today_weekday"] == "Friday", EX["today"]
assert AUDIT["today"] == EX["today"]

SIZE = tuple(AUDIT["size"])                       # 196x62: the owner's lone pane, as audited
VIEWS = list(EX["seat_shipped"]["views"])         # swimlanes … setup, the view keys' order
VIEW_KEY = {mode: v["key"] for mode, v in EX["seat_shipped"]["views"].items()}
# the 10 other screens (E3-R0-15), by this suite's name → the examples' `gate_screens` key: the
# agenda of every board and the people directory are named apart from the views `agenda` and
# `people`
SCREEN_EX = {"home": "home", "capture": "capture", "plan": "plan", "form": "form",
             "all-agenda": "agenda", "directory": "people", "marks": "marks", "added": "added",
             "present": "present", "picker": "picker"}
assert sorted(SCREEN_EX.values()) == sorted(c for c in EX["gate_screens"] if c != "kanban")
OTHER = list(SCREEN_EX)
GATHER = "--textual-command-palette-gather-commands"     # Textual 8.2.8's gather worker group
NO_MATCHES = "--no-matches"                              # Textual's `No matches found` option
# Textual's commands the palette does not re-list (LLR-5901.5): what Textual offered in some
# context and the examples did not list there (`Quit`, `Maximize`)
DROPPED = sorted({t for g in EX["gate_screens"].values() for t in g["textual_offered"]}
                 - {t for g in EX["gate_screens"].values() for t in g["textual_listed"]})

# how each context is reached from the kanban (the examples' own route, `gate_screens`), and
# the help (`?`) the requirements add as a context of LLR-5906.2
ENTER_KEY = {"home": "B", "capture": "n", "form": "Q", "all-agenda": "A", "directory": "at",
             "marks": "percent_sign", "added": "N", "present": "R", "picker": "number_sign",
             "help": "question_mark"}


def ex(*path):
    """One committed expected value, by its path in `examples.json` (a deep copy), with incR3a's
    `r  Postmortem` row placed in it (`_with_r3a`)."""
    node = _with_r3a()
    for key in path:
        node = node[key]
    return copy.deepcopy(node)


# --------------------------------------------------------------------------- #
# incR3a's seat row in R0a's oracle (the R3 integration)
# --------------------------------------------------------------------------- #
# re-baselined (R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md; batch 2026-12-18-batch-02 incR3a,
# LLR-5972.1, LLR-5972.2, LLR-5972.5, LLR-5903.7 as amended by E3-R3-6): R3a declares one seat
# row, `r  Postmortem`, right after `p  Plan`, live in the kanban and the gantt, with its words
# and the help «works in Gantt, Kanban or the P list». R0a's committed `examples.json` stays as
# written; that one row is placed in it by R0a's own rules, as incR0a's script mirrors them
# (LLR-5901.4 the order, LLR-5902.2 the tiers, LLR-5902.6 the empty query, LLR-5905.2 the
# Global line), the row's fields read from incR3a's `examples.json`, never retyped. The Global
# line's wrapped rows are R3a's own (`seat.global_lines`); a width neither file holds is laid
# out at the measured width by the shipped `modals.global_lines`, as TC-7024 does (R-E4-B9-16
# F1). Only what the row changes is changed; every other expected value is R0a's.
R3A_SEAT = json.loads((_BATCH / "incR3a" / "examples" / "examples.json")
                      .read_text(encoding="utf-8"))["seat"]
INC11B_SEAT = json.loads(
    (_REPO / ".dev-flow" / "2026-12-22-batch-01" / "inc11B" / "examples" / "examples.json")
    .read_text(encoding="utf-8")
)["seat"]
INC11C_CMD = json.loads(
    (_REPO / ".dev-flow" / "2026-12-22-batch-01" / "inc11C" / "examples" / "examples.json")
    .read_text(encoding="utf-8")
)["palette_command"]["title"]
INC12A_SEAT = json.loads(
    (_REPO / ".dev-flow" / "2026-12-23-batch-01" / "inc12A" / "examples" / "examples.json")
    .read_text(encoding="utf-8")
)["seat"]


def _row_parts(text: str) -> tuple[str, str, list[str]]:
    """A listed row → (key, name, R0a's extra words); a Textual command → ("", title, [])."""
    if "  " not in text:
        return "", text, []
    show, label = text.split("  ", 1)
    extra = list(EX["seat_r0a"]["words"].get(show, []))
    if show == R3A_SEAT["row"]["show"]:
        extra = list(R3A_SEAT["row"]["words"])
    elif show == INC11B_SEAT["show"]:
        extra = list(INC11B_SEAT["words"])
    return show, label, extra


def _tier(show: str, label: str, words: list[str], q: str) -> int:
    """LLR-5902.2's tiers, as incR0a's script mirrors them (`tier`)."""
    cq, f = clean(q), fold(q)
    name = fold(label)
    extra = [fold(w) for w in words]
    held = name.split() + extra + [p for w in extra for p in w.split()]
    if (show and cq == show) or f == name:
        return 3
    if name.startswith(f) or any(w.startswith(f) for w in held):
        return 2
    fields = [fold(show), name] + extra
    if all(any(part in fld for fld in fields) for part in f.split()):
        return 1
    return 0


@functools.lru_cache(maxsize=1)
def _with_r3a() -> dict:
    """R0a's oracle with incR3a's `r` row placed in it (read once, inside a test body: the
    other rows' seat order is the shipped `KEYMAP`'s, R0a's pinned seat)."""
    from taskboard.keymap import KEYMAP
    out = copy.deepcopy(EX)
    row = R3A_SEAT["row"]
    r_text = R3A_SEAT["palette_display"]
    r_parts = (row["show"], row["label"], list(row["words"]))
    r_views = list(row["views"])
    p = EX["seat_shipped"]["p_row"]
    p_text = f"{p['show']}  {p['label']}"
    seat_at = {f"{k.show}  {k.label}": i for i, k in enumerate(KEYMAP)}
    r_at = R3A_SEAT["index_in_seat"]

    def place_row(rows: list[str], view: str, live_n: int) -> list[str]:
        rows = list(rows)
        if view in r_views:          # live, not universal: right after `p  Plan` (live everywhere)
            rows.insert(rows.index(p_text) + 1, r_text)
        else:                        # among the rows not live here, in seat order
            later = [i for i in range(live_n, len(rows)) if seat_at[rows[i]] > r_at]
            rows.insert(later[0] if later else len(rows), r_text)
        return rows

    pal = out["palette"]
    rows_of = {}
    for view in VIEWS:
        live_n = EX["palette"][view]["live"]
        rows_of[view] = pal[view]["rows"] = place_row(EX["palette"][view]["rows"], view, live_n)
        pal[view]["live"] = live_n + (view in r_views)
        pal[view]["help"][r_text] = R3A_SEAT["palette_help"]
    assert "kanban" in r_views           # the home lists the kanban's rows but `B  Boards`
    rows_of["home"] = pal["home"]["rows"] = place_row(EX["palette"]["home"]["rows"], "kanban", 0)
    out["refuse_view"][row["show"]] = R3A_SEAT["palette_refuse_view"]       # LLR-5972.4
    out["refuse_screen"][row["show"]] = R3A_SEAT["palette_refuse_screen"]
    s = out["seat_r0a"]
    s["rows"] += 1
    s["palette_rows"] += 1
    s["palette_rows_home"] += 1
    s["words"][row["show"]] = list(row["words"])
    for ctx in out["gate_screens"].values():
        if "listed" in ctx:
            ctx["listed"] += 1

    def place(found: list[str], view: str, q: str, cut: bool = False) -> list[str]:
        """`search(view, q)` with the row: every row on an empty folded query (LLR-5902.6), else
        by tier, ties in discovery order; `cut`: `found` is only the search's head."""
        rows = rows_of[view]
        found = list(found)
        if not fold(q):
            found.insert(rows.index(r_text), r_text)
            return found
        t = _tier(*r_parts, q)
        if not t:
            return found
        mine = (-t, rows.index(r_text))
        for i, text in enumerate(found):
            disc = rows.index(text) if text in rows else len(rows) + 1
            if (-_tier(*_row_parts(text), q), disc) > mine:
                found.insert(i, r_text)
                return found
        if not cut:
            found.append(r_text)
        return found

    for view, by_word in out["search"].items():
        for w in by_word:
            by_word[w] = place(by_word[w], view, w)
    for w, found in EX["search_es"].items():                     # the search's first three
        out["search_es"][w] = place(found, "kanban", w, cut=len(found) >= 3)[:3]
    for key in ("search_es_first", "search_keynames_first"):
        for w in out[key]:
            out[key][w] = place([out[key][w]], "kanban", w, cut=True)[0]
    for key, found in EX["search_more"].items():                # keyed by `repr(query)[:60]`
        try:
            q = ast.literal_eval(key)
        except (SyntaxError, ValueError):     # a repr cut at 60: the 10,000-character query
            assert len(key) == 60 and found == [], key
            continue
        assert repr(q)[:60] == key, key
        out["search_more"][key] = place(found, "kanban", q)
    out["search_max_over_plan"] = place(EX["search_max_over_plan"], "kanban", "max")
    s_list = out["search_more"][repr("s")]
    out["search_s_screenshot_index"] = s_list.index("Screenshot")
    out["search_s_seat_tier2_last"] = max(i for i, t in enumerate(s_list)
                                          if t in rows_of["kanban"]
                                          and _tier(*_row_parts(t), "s") == 2)
    if r_text in s_list:
        out["search_s_tiers"][r_text] = _tier(*r_parts, "s")
    for w, found in out["search_es_casefold_only"].items():      # the E1 rule (the NC)
        hay = row["label"].casefold() + " " + " ".join(x.casefold() for x in row["words"])
        assert " ".join(models.strip_controls(w).split()).casefold() not in hay, w

    entry = f"{row['show']} {row['label']}"
    p_entry = f"{p['show']} {p['label']}"
    for view, g in out["global"].items():
        lines = R3A_SEAT["global_lines"].get(view, {})
        if view in r_views:
            g["r0a"].insert(g["r0a"].index(p_entry) + 1, entry)
            g["rows_r0a"] = {w: lines[w]["after"] for w in lines}
        else:
            for w in lines:
                assert lines[w]["after"] == g["rows_r0a"][w], (view, w)

    # re-baselined (batch 2026-12-22-batch-01 inc11B, LLR-6110.1): `D  Project info` sits
    # immediately after `r  Postmortem` with the same scoping (`kanban`, `gantt`, `the P list`).
    from taskboard.modals import global_lines as _global_lines
    d_show, d_label = INC11B_SEAT["show"], INC11B_SEAT["label"]
    d_words = list(INC11B_SEAT["words"])
    d_views = list(INC11B_SEAT["views"])
    d_text = f"{d_show}  {d_label}"
    d_parts = (d_show, d_label, d_words)
    d_at = seat_at[d_text]

    def place_d_row(rows: list[str], view: str, live_n: int) -> list[str]:
        rows = list(rows)
        if view in d_views:
            rows.insert(rows.index(r_text) + 1, d_text)
        else:
            later = [i for i in range(live_n, len(rows)) if seat_at[rows[i]] > d_at]
            rows.insert(later[0] if later else len(rows), d_text)
        return rows

    for view in VIEWS:
        live_n = pal[view]["live"]
        rows_of[view] = pal[view]["rows"] = place_d_row(pal[view]["rows"], view, live_n)
        pal[view]["live"] = live_n + (view in d_views)
        pal[view]["help"][d_text] = R3A_SEAT["palette_help"]
    rows_of["home"] = pal["home"]["rows"] = place_d_row(pal["home"]["rows"], "kanban", 0)
    out["refuse_view"][d_show] = R3A_SEAT["palette_refuse_view"].replace(
        row["label"], d_label, 1)
    out["refuse_screen"][d_show] = R3A_SEAT["palette_refuse_screen"].replace(
        row["label"], d_label, 1)
    s["rows"] += 1
    s["palette_rows"] += 1
    s["palette_rows_home"] += 1
    s["words"][d_show] = d_words
    for ctx in out["gate_screens"].values():
        if "listed" in ctx:
            ctx["listed"] += 1

    def place_d(found: list[str], view: str, q: str, cut: bool = False) -> list[str]:
        rows = rows_of[view]
        found = list(found)
        if not fold(q):
            found.insert(rows.index(d_text), d_text)
            return found
        t = _tier(*d_parts, q)
        if not t:
            return found
        mine = (-t, rows.index(d_text))
        for i, text in enumerate(found):
            disc = rows.index(text) if text in rows else len(rows) + 1
            if (-_tier(*_row_parts(text), q), disc) > mine:
                found.insert(i, d_text)
                return found
        if not cut:
            found.append(d_text)
        return found

    for view, by_word in out["search"].items():
        for w in by_word:
            by_word[w] = place_d(by_word[w], view, w)
    for w, found in list(out["search_es"].items()):
        out["search_es"][w] = place_d(found, "kanban", w, cut=len(found) >= 3)[:3]
    for key in ("search_es_first", "search_keynames_first"):
        for w in out[key]:
            out[key][w] = place_d([out[key][w]], "kanban", w, cut=True)[0]
    for key, found in list(out["search_more"].items()):
        try:
            q = ast.literal_eval(key)
        except (SyntaxError, ValueError):
            continue
        out["search_more"][key] = place_d(found, "kanban", q)
    out["search_max_over_plan"] = place_d(out["search_max_over_plan"], "kanban", "max")
    s_list = out["search_more"][repr("s")]
    out["search_s_screenshot_index"] = s_list.index("Screenshot")
    out["search_s_seat_tier2_last"] = max(i for i, t in enumerate(s_list)
                                          if t in rows_of["kanban"]
                                          and _tier(*_row_parts(t), "s") == 2)
    if d_text in s_list:
        out["search_s_tiers"][d_text] = _tier(*d_parts, "s")
    d_entry = f"{d_show} {d_label}"
    for view, g in out["global"].items():
        if view in d_views:
            g["r0a"].insert(g["r0a"].index(entry) + 1, d_entry)
            g["rows_r0a"] = {w: _global_lines(g["r0a"], int(w)) for w in g["rows_r0a"]}

    # re-baselined (batch 2026-12-22-batch-01 inc11C, LLR-5901.5 amended): on the main screen
    # (`screen is screen_stack[0]`), `TaskboardApp.get_system_commands` appends
    # `"Move task into Project info"` sorted alphabetically among Textual's commands; modal
    # screens (PlanView, Home, Capture, etc.) keep their exact pre-Batch-11 tail untouched.
    out["textual_listed"] = sorted(out["textual_listed"] + [INC11C_CMD])
    out["gate_screens"]["kanban"]["textual_listed"] = sorted(
        out["gate_screens"]["kanban"]["textual_listed"] + [INC11C_CMD]
    )
    tail_order = list(out["textual_listed"])

    def place_sys_cmd(found: list[str], view: str, q: str, cut: bool = False) -> list[str]:
        rows = rows_of[view]
        found = list(found)
        if not fold(q):
            # Empty query lists seat rows then tail_order sorted by title
            pos = len(rows) + tail_order.index(INC11C_CMD)
            found.insert(pos, INC11C_CMD)
            return found
        t = _tier("", INC11C_CMD, [], q)
        if not t:
            return found
        mine = (-t, 1, tail_order.index(INC11C_CMD))
        for i, text in enumerate(found):
            if text in rows:
                other = (-_tier(*_row_parts(text), q), 0, rows.index(text))
            else:
                other = (
                    -_tier("", text, [], q),
                    1,
                    tail_order.index(text) if text in tail_order else len(tail_order),
                )
            if other > mine:
                found.insert(i, INC11C_CMD)
                return found
        if not cut:
            found.append(INC11C_CMD)
        return found

    for view, by_word in out["search"].items():
        for w in by_word:
            by_word[w] = place_sys_cmd(by_word[w], view, w)
    for w, found in list(out["search_es"].items()):
        out["search_es"][w] = place_sys_cmd(found, "kanban", w, cut=len(found) >= 3)[:3]
    for key in ("search_es_first", "search_keynames_first"):
        for w in out[key]:
            out[key][w] = place_sys_cmd([out[key][w]], "kanban", w, cut=True)[0]
    for key, found in list(out["search_more"].items()):
        try:
            q = ast.literal_eval(key)
        except (SyntaxError, ValueError):
            continue
        out["search_more"][key] = place_sys_cmd(found, "kanban", q)
    s_list = out["search_more"][repr("s")]
    out["search_s_screenshot_index"] = s_list.index("Screenshot")

    # re-baselined (batch 2026-12-23-batch-01 inc12A, LLR-6201.1 / LLR-202.2 amended):
    # `⇥  Layout` expands `views` to include `"gantt"`, so in Gantt it joins the live
    # prefix in seat order, its help/refusal texts name Gantt (`3`), and Gantt's gate
    # runs it instead of refusing.
    tab_show, tab_label = INC12A_SEAT["tab_show"], INC12A_SEAT["tab_label"]
    tab_text = f"{tab_show}  {tab_label}"
    tab_at = seat_at[tab_text]
    tab_help = f"works in {INC12A_SEAT['works_in_after'][0]}"
    tab_refuse = INC12A_SEAT["refuse_view_after"]
    g_rows = list(pal["gantt"]["rows"])
    g_live = pal["gantt"]["live"]
    g_rows.remove(tab_text)
    univ_n = sum(1 for k in KEYMAP if k.universal and k.action != "command_palette")
    later = [i for i in range(univ_n, g_live) if seat_at[g_rows[i]] > tab_at]
    g_rows.insert(later[0] if later else g_live, tab_text)
    rows_of["gantt"] = pal["gantt"]["rows"] = g_rows
    pal["gantt"]["live"] = g_live + 1
    for view in VIEWS:
        pal[view]["help"][tab_text] = tab_help
    out["refuse_view"][tab_show] = tab_refuse
    out["gate_main"]["gantt"][tab_text] = "run"
    out["gate_main_counts"]["gantt"] -= 1
    for view in VIEWS:
        if out["gate_main"][view].get(tab_text) != "run":
            out["gate_main"][view][tab_text] = tab_refuse
    return out


def gs(ctx: str, *path):
    """`gate_screens.<ctx>…` for one of the 10 other screens, by this suite's name."""
    return ex("gate_screens", SCREEN_EX[ctx], *path)


def more(query: str):
    """`search_more` for `query`: the examples key it by `repr(query)[:60]`."""
    return ex("search_more", repr(query)[:60])


need = pf.need


def km(name: str):
    """`taskboard.keymap.<name>`, reached inside the test body."""
    return need("taskboard.keymap", name)


def seat_commands():
    """`taskboard.app.SeatCommands` (the palette's provider), reached inside the test body."""
    return need("taskboard.app", "SeatCommands")


def head_label(row: str) -> str:
    """A seat row's name: `<key>  <name>` → `<name>` (a Textual row reads its title)."""
    return row.split("  ", 1)[1] if "  " in row else row


def seat_row(row: str):
    """The seat's `Key` painted as `row` (`<show>  <label>`)."""
    from taskboard.keymap import KEYMAP
    hits = [k for k in KEYMAP if f"{k.show}  {k.label}" == row]
    assert len(hits) == 1, (row, hits)
    return hits[0]


def by_show(show: str):
    from taskboard.keymap import KEYMAP
    hits = [k for k in KEYMAP if k.show == show]
    assert len(hits) == 1, (show, hits)
    return hits[0]


def clean(q: str) -> str:
    """The requirement's *Cleaned* query, through the shipped `models.strip_controls`."""
    return " ".join(models.strip_controls(q).split())


def fold(q: str) -> str:
    """The requirement's *Folded* query, through the shipped `models._fold`, then casefold."""
    return models._fold(clean(q)).casefold()


def help_prefix() -> str:
    """The text every help line starts with (`works in `), read off the examples."""
    return os.path.commonprefix(list(ex("palette", "kanban", "help").values()))


# --------------------------------------------------------------------------- #
# the app
# --------------------------------------------------------------------------- #
def stub_clipboard(monkeypatch) -> None:
    from taskboard import app as app_mod, modals
    for m in (models, app_mod, modals):
        for fn, ret in (("grab_clipboard_text", None), ("stash_clipboard_text", False),
                        ("grab_clipboard_image", None)):
            if hasattr(m, fn):
                monkeypatch.setattr(m, fn, lambda *a, _r=ret, **k: _r)


def start(tmp_path, monkeypatch, **kw):
    """P2's round under `tmp_path`, TODAY frozen, the clipboard stubbed; returns (app, built)."""
    pf.freeze(monkeypatch)
    stub_clipboard(monkeypatch)
    built = pf.build(Path(tmp_path) / "round", **kw)
    return pf.make_app(built), built


def stack(app) -> list[str]:
    return [type(s).__name__ for s in app.screen_stack]


def top(app) -> str:
    return type(app.screen).__name__


async def pick_lens(pilot, app):
    """The `#` lens on every board: `#`, the picker's `*` row (the row with no tag), `↵` —
    the audit's route (`probe_r0.enter('#')`)."""
    await pf.press(pilot, "number_sign")
    assert top(app) == "TagPicker", stack(app)
    picker = app.screen
    star = next(i for i, r in enumerate(picker.rows) if r.tag is None)
    while picker.cursor != star:
        await pf.press(pilot, "down" if picker.cursor < star else "up")
    await pf.press(pilot, "enter")
    assert app._lens_on(), "no lens"


async def enter(pilot, app, ctx: str):
    """From the kanban (`plan_view_fixture.boot`), reach `ctx`: a view (its mode name), `lens`,
    `plan` (P2's Plan on the Portal Globex card, its field focused) or a screen of `ENTER_KEY`."""
    if ctx in VIEW_KEY:
        await pf.press(pilot, VIEW_KEY[ctx])
        assert app.view_mode == ctx, (ctx, app.view_mode)
    elif ctx == "lens":
        await pick_lens(pilot, app)
    elif ctx == "plan":
        await pf.open_plan(pilot, app)
    else:
        await pf.press(pilot, ENTER_KEY[ctx])
        await pf.settle(pilot, 3)
        want = "HelpModal" if ctx == "help" else gs(ctx, "screen")
        assert top(app) == want, (ctx, stack(app))


def rows_for(ctx: str) -> list[str]:
    """The seat rows the palette lists over `ctx` with no text typed (LLR-5901.1/.4/.7)."""
    if ctx in VIEW_KEY:
        return ex("palette", ctx, "rows")
    if ctx == "home":
        return ex("palette", "home", "rows")
    return ex("palette", "kanban", "rows")       # the lens, the help and every other screen:
    #                                             the kanban is the current view there


def tail_for(ctx: str) -> list[str]:
    """Textual's own rows after the seat (LLR-5901.5)."""
    if ctx in SCREEN_EX:
        return gs(ctx, "textual_listed")
    if ctx == "kanban":
        return ex("gate_screens", "kanban", "textual_listed")
    return ex("textual_listed")


# --------------------------------------------------------------------------- #
# Textual's palette, read and driven through its own widgets
# --------------------------------------------------------------------------- #
def is_palette(screen) -> bool:
    from textual.command import CommandPalette
    return isinstance(screen, CommandPalette)


def palettes(app) -> int:
    return sum(is_palette(s) for s in app.screen_stack)


async def settled(pilot, timeout: float = 15.0):
    """Wait until the palette's gather worker has finished (bounded)."""
    from textual.worker import WorkerState
    app = pilot.app
    await pilot.pause()                 # the field's `Changed` handled: the gather started
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        busy = [w for w in app.workers
                if w.group == GATHER and w.state in (WorkerState.PENDING, WorkerState.RUNNING)]
        if not busy:
            break
        await pilot.pause(0.01)
    await pilot.pause()


def listed(app) -> list[tuple[str, str]]:
    """The palette's rows as painted: (the row, its help line or ''), `No matches` left out."""
    from textual.command import CommandList
    lst = app.screen.query_one(CommandList)
    out = []
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        if opt.id == NO_MATCHES:
            continue
        p = opt.prompt
        plain = p.plain if hasattr(p, "plain") else str(p)
        row, _nl, help_ = plain.partition("\n")
        out.append((row, help_))
    return out


def heads(app) -> list[str]:
    return [r for r, _h in listed(app)]


def no_matches(app) -> bool:
    from textual.command import CommandList
    lst = app.screen.query_one(CommandList)
    return any(lst.get_option_at_index(i).id == NO_MATCHES for i in range(lst.option_count))


def the_input(app):
    from textual.command import CommandInput
    return app.screen.query_one(CommandInput)


async def open_palette(pilot, key: str = "ctrl+p"):
    """Press `key` (or `?` in the help); the top screen must be Textual's palette listing the
    seat (its first row the examples' `palette.kanban.first`, `?  Map`, universal and first)."""
    app = pilot.app
    await pf.press(pilot, key)
    assert is_palette(app.screen), f"{key} opened no palette: {stack(app)}"
    await settled(pilot)
    got = heads(app)
    assert got and got[0] == ex("palette", "kanban", "first"), \
        f"the palette lists no seat row: {got[:8]}"
    return app.screen


async def put_query(pilot, text: str):
    """The palette's field holds `text` (its own value: Textual's `Input.Changed` follows)."""
    inp = the_input(pilot.app)
    inp.value = text
    await settled(pilot)


async def type_query(pilot, text: str):
    """Type `text` key by key into the palette's field, as the owner does."""
    for ch in text:
        await pilot.press("space" if ch == " " else ch)
    await settled(pilot)


async def paste_query(pilot, text: str):
    """Paste `text` into the palette's field (a terminal's bracketed paste)."""
    from textual import events
    inp = the_input(pilot.app)
    inp.post_message(events.Paste(text))
    await settled(pilot)


async def wait_no_matches(pilot, timeout: float = 3.0) -> bool:
    """Textual shows `No matches found` 0.5 s after an empty search: wait for it (bounded)."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if no_matches(pilot.app):
            return True
        await pilot.pause(0.05)
    return no_matches(pilot.app)


async def choose(pilot, row: str, query: str | None = None, *, typed: bool = False):
    """Choose `row` from the palette (opened with `ctrl+p` if none is open): its name typed
    (or `query`), the cursor moved down to it, `↵`. Returns once the chosen command has run."""
    app = pilot.app
    if not is_palette(app.screen):
        await open_palette(pilot)
    q = head_label(row) if query is None else query
    if typed:
        await type_query(pilot, q)
    else:
        await put_query(pilot, q)
    got = heads(app)
    assert row in got, f"{row!r} not listed for {q!r}: {got[:10]}"
    for _ in range(got.index(row)):
        await pilot.press("down")
    await pf.settle(pilot)
    await pilot.press("enter")
    await pf.settle(pilot, 6)


async def choose_listed(pilot, row: str):
    """Choose `row` from the palette with no text typed (the discovery list): the highlight
    set on its option, `↵` — for the gate's bulk passes (one search per choice)."""
    from textual.command import CommandList
    app = pilot.app
    if not is_palette(app.screen):
        await open_palette(pilot)
    got = heads(app)
    assert row in got, f"{row!r} not listed: {got[:10]}"
    app.screen.query_one(CommandList).highlighted = got.index(row)
    await pf.settle(pilot)
    await pilot.press("enter")
    await pf.settle(pilot, 6)


async def listed_commands(pilot) -> dict:
    """Open the palette (no text typed) and read, off each listed option, the command its hit
    carries — the callable Textual calls once that row is chosen — then close it with `esc`."""
    from textual.command import CommandList
    app = pilot.app
    await open_palette(pilot)
    lst = app.screen.query_one(CommandList)
    out = {}
    for i in range(lst.option_count):
        opt = lst.get_option_at_index(i)
        if opt.id == NO_MATCHES:
            continue
        p = opt.prompt
        plain = p.plain if hasattr(p, "plain") else str(p)
        out[plain.partition("\n")[0]] = opt.hit.command
    await pf.press(pilot, "escape")
    assert not is_palette(app.screen), stack(app)
    return out


async def run_chosen(pilot, command):
    """What Textual does with a chosen row once its palette has closed
    (`CommandPalette._select_or_command`): `app.call_later(<the hit's command>)`."""
    pilot.app.call_later(command)
    await pf.settle(pilot, 2)


def panel_open(app) -> bool:
    """The notice panel is on screen (`tray_fixture.panel_open`)."""
    got = app.query("#tray")
    return bool(got) and got.first().display and got.first().region.width > 0


# --------------------------------------------------------------------------- #
# what happened: notices, outcomes, actions, the app's state
# --------------------------------------------------------------------------- #
class Notes:
    """Every `notify` the app makes, recorded (and passed on): (message, title, severity,
    markup)."""

    def __init__(self, monkeypatch):
        from taskboard.app import TaskboardApp
        self.items: list[tuple[str, str, str, bool]] = []
        real = TaskboardApp.notify
        rec = self.items

        @functools.wraps(real)
        def notify(app_self, message, *, title="", severity="information", timeout=None,
                   markup=True):
            rec.append((str(message), str(title), severity, markup))
            return real(app_self, message, title=title, severity=severity, timeout=timeout,
                        markup=markup)
        monkeypatch.setattr(TaskboardApp, "notify", notify)

    def since(self, n: int) -> list[tuple[str, str, str, bool]]:
        return self.items[n:]


class Outcomes:
    """Every status-line outcome (`say_outcome`), recorded and passed on."""

    def __init__(self, monkeypatch):
        from taskboard.app import TaskboardApp
        self.items: list[str] = []
        real = TaskboardApp.say_outcome
        rec = self.items

        @functools.wraps(real)
        def say(app_self, text, *a, **kw):
            rec.append(str(text))
            return real(app_self, text, *a, **kw)
        monkeypatch.setattr(TaskboardApp, "say_outcome", say)


def spy_actions(monkeypatch, names) -> list[str]:
    """Record each call of `TaskboardApp.action_<name>` (then run it as shipped)."""
    from taskboard.app import TaskboardApp
    calls: list[str] = []
    for name in names:
        real = getattr(TaskboardApp, f"action_{name}")
        if inspect.iscoroutinefunction(real):
            @functools.wraps(real)
            async def wrapper(self, *a, _n=name, _r=real, **k):
                calls.append(_n)
                return await _r(self, *a, **k)
        else:
            @functools.wraps(real)
            def wrapper(self, *a, _n=name, _r=real, **k):
                calls.append(_n)
                return _r(self, *a, **k)
        monkeypatch.setattr(TaskboardApp, f"action_{name}", wrapper)
    return calls


def keep_running(monkeypatch, app) -> list[tuple]:
    """`app.exit` recorded instead of ending the pilot (a chosen `q  Quit` would)."""
    exits: list[tuple] = []
    monkeypatch.setattr(app, "exit", lambda *a, **k: exits.append(a))
    return exits


def board_print(app) -> str:
    """The board in memory, every task's and project's fields (the audit's `_board_print`)."""
    board = app._real_board()
    rows = [sorted((k, repr(v)) for k, v in vars(t).items()) for t in board.tasks]
    rows += [sorted((k, repr(v)) for k, v in vars(p).items()) for p in board.projects]
    return repr(rows)


def app_state(app) -> dict:
    """The app's plain attributes (the audit's `_state`, the clock's and the idle's out)."""
    return {k: repr(v) for k, v in vars(app).items()
            if isinstance(v, (str, int, bool, float, type(None), tuple, frozenset))
            and not k.startswith("_clock")
            and k not in ("_last_idle", "cursor_position", "_tick_n", "_tray_counted")}


def snapshot(app) -> dict:
    """The audit's `snapshot`: stack, view, panel, lens, painted text, board and state."""
    return {"stack": stack(app), "view": app.view_mode,
            "tray": bool(getattr(app, "_tray_open", False)), "lens": app._lens_on(),
            "text": "\n".join(pf.lines(app)), "board": board_print(app), "state": app_state(app)}


def verdict(s0: dict, s1: dict, notes: list, outcomes: list) -> str:
    """The audit's verdict (`probe_r0.invoke`) on two snapshots."""
    changed = [k for k in ("stack", "view", "tray", "lens") if s0[k] != s1[k]]
    if [n for n in notes if n[2] in ("warning", "error")]:
        return "refuses"
    if changed or s0["text"] != s1["text"] or outcomes or notes:
        return "acts"
    if s0["board"] != s1["board"] or s0["state"] != s1["state"]:
        return "acts unseen"
    return "silent"


async def audit_base(pilot, app):
    """The audit's starting point (`probe_r0.base`): the kanban, Portal Globex focused."""
    await pf.boot(pilot, app)
    for _ in range(8):
        p = app.board.project_by_id(app.focused_project_id)
        if p is not None and p.name == pf.PROJECT:
            break
        await pf.press(pilot, "F")
    assert app.board.project_by_id(app.focused_project_id).name == pf.PROJECT


AUDIT_CONTEXT = {s["context"]: ctx for ctx, s in AUDIT["surveys"].items()}


def audit_rank(ctx_key: str, show: str) -> int:
    """Where `show`'s row stood among the rows the audit's help palette filtered for its name
    (`probe_r0.invoke` typed the name, then pressed `↓` that many times). The help palette's
    list opened with no row highlighted, so for a row not first the audit recorded the row
    above it (C in the gantt: `m`'s notice; F in the gantt: `5 Focus`'s view switch); such an
    outcome is not an oracle for the row."""
    view = AUDIT["surveys"][ctx_key]["view_mode"]
    label = next(k["label"] for k in AUDIT["keymap"] if k["show"] == show)
    live = [k for k in AUDIT["keymap"] if k["views"] is None or view in k["views"]]
    t = label.lower()
    hits = [k["show"] for k in live if t in k["label"].lower() or t in k["show"].lower()]
    return hits.index(show)


def audit_outcome(ctx_key: str, show: str) -> dict:
    """The audit's invocation of `show` in context `ctx_key` (`1`…`0`, `#`)."""
    name = AUDIT["surveys"][ctx_key]["context"]
    hits = [r for r in AUDIT["invocations"] if r["context"] == name and r["show"] == show]
    assert len(hits) == 1, (ctx_key, show, len(hits))
    return hits[0]


# --------------------------------------------------------------------------- #
# the `?` help, as painted
# --------------------------------------------------------------------------- #
def label_text(app, wid: str) -> str:
    from textual.widgets import Label
    r = app.screen.query_one(wid, Label).render()
    return r.plain if hasattr(r, "plain") else str(r)


def band_has(band: str, show: str, label: str) -> bool:
    """`<show:<3> <label>` is one cell of the Keys band (a cell starts a row or follows a
    space, and ends the row or two spaces)."""
    cell = re.escape(f"{show:<3} {label}")
    return any(re.search(rf"(?:^|(?<= )){cell}(?:  |$)", line) for line in band.split("\n"))


def global_entries(glob: str) -> list[str]:
    from taskboard.modals import GLOBAL_LEAD
    out = []
    for line in glob.split("\n"):
        body = line[len(GLOBAL_LEAD):] if line.startswith(GLOBAL_LEAD.strip()) else line
        out += [e.strip() for e in body.split("  ") if e.strip()]
    return out


def audit_legend() -> dict[str, dict]:
    """audit-table §A: per key (its show) its label and the legend cell per context
    (`1`…`0`, `B`, `#`, `n`, `p`): `B`, `G`, `–` or `n` (n/a)."""
    section = AUDIT_TABLE.split("### A.", 1)[1].split("\n### ", 1)[0]
    lines = section.split("\n")
    header = next(ln for ln in lines if ln.startswith("| key |"))
    cols = [c.strip() for c in header.strip("|").split("|")][1:]
    out = {}
    for ln in lines:
        m = re.match(r"^\| `(.+?)` (.+?) \((.+?)\) \|(.*)\|\s*$", ln)
        if not m:
            continue
        cells = [c.strip().split("/")[0] for c in m.group(4).split("|")]
        out[m.group(1)] = {"label": m.group(2), "cells": dict(zip(cols, cells))}
    # re-baselined (batch 2026-12-23-batch-01 inc12A, LLR-6201.1): `⇥ Layout` is live in
    # Gantt (`3`), so `?` lists it in the Keys band (`B`) there.
    if INC12A_SEAT["tab_show"] in out:
        out[INC12A_SEAT["tab_show"]]["cells"]["3"] = "B"
    return out


def requirement_quote(after: str, until: str) -> str:
    """A text the requirements quote, whitespace runs joined (it may wrap over lines)."""
    flat = " ".join(REQ.split())
    start = flat.index(after) + len(after)
    return flat[start:flat.index(until, start)]


def probe_cases() -> list[tuple[str, str, list]]:
    """`probe_ctrl_p.py`'s cases (name, bytes) with the parse `probe-ctrl-p.txt` recorded."""
    tree = ast.parse(PROBE_PY)
    cases = next(ast.literal_eval(n.value) for n in ast.walk(tree)
                 if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "cases")
    out = []
    for name, seq in cases.items():
        line = next(ln for ln in PROBE_TXT.splitlines() if ln.startswith(name))
        out.append((name, seq, ast.literal_eval(line.split("->", 1)[1].strip())))
    return out
