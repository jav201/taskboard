"""Compute the examples for incG3 (the gantt with stages and the log band, variant A).

Run from the repository root with the project's interpreter and a throwaway HOME:

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
        .dev-flow/2026-12-17-batch-03/incG3/examples/compute_examples.py

It writes `examples.json` beside this file.  It imports the throwaway prototype
`prototypes/stages/common.py` and `v_a_log.py` (stubbing `capture`, which is not
in this snapshot), which build their fixture in a fresh temporary HOME and freeze
today to 2026-12-17.  Nothing outside the temporary HOME is written; the clipboard
is stubbed by `common` before `taskboard` is imported; no network and no git.
Every width, cut, date, fold and label the requirements quote is read from the
JSON this script writes, never typed by hand.
"""
from __future__ import annotations

import atexit
import json
import os
import shutil
import sys
import tempfile
import types
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

# SAFETY: a throwaway HOME before anything imports taskboard (common also sets one).
_TMP = tempfile.mkdtemp(prefix="incg3-examples-")
os.environ["HOME"] = _TMP
atexit.register(lambda: shutil.rmtree(_TMP, ignore_errors=True))

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "prototypes" / "stages"))

if "capture" not in sys.modules:
    _cap = types.ModuleType("capture")

    class Scene:  # noqa: D401 - only the module-level SCENES list needs the name
        def __init__(self, *args, **kwargs):
            pass

    _cap.Scene = Scene
    sys.modules["capture"] = _cap

import common as cm  # noqa: E402  (imports taskboard after setting HOME)
import v_a_log as va  # noqa: E402
from taskboard import views  # noqa: E402

atexit.register(lambda: shutil.rmtree(getattr(cm, "_last_home", ""), ignore_errors=True))

TODAY = cm.TODAY
app = cm.make_app(va.AppA)
# the prototype's on_mount would attach the directory; the script builds the app
# without running it, so attach it here (the view reads board.people).
app.board.people = app.people.people
app.__dict__.pop("_peeked", None)

SIZES = {
    "196x62": (196, 59, 62),
    "194x29": (194, 26, 29),
    "118x30": (118, 27, 30),
    "80x24": (80, 21, 24),
}

LEGEND = ("┣━┫ stage  ● on track  ▲ blocked  ✓ done  ○ upcoming   LOG: ● note  ▲ roadblock  "
          "• follow-up  ◇ follow-up date  ┄ no follow-up  ✓ resolved  + task   E entry")


def set_scope(name: str) -> None:
    app.scope_project = None
    app.scope_tag = None
    app.sel = None
    if name == "project":
        app.scope_project = ("dev", "p-portal")
    elif name == "board":
        pass
    elif name == "lens_acme":
        app.scope_tag = "acme"
    elif name == "all":
        app.scope_tag = "*"
    elif name == "retro":
        app.scope_project = ("com", "c-q4")
    else:
        raise KeyError(name)


def parts(name: str):
    set_scope(name)
    scs = app.scoped()
    single = len(scs) == 1
    retro = single and cm.is_finished(scs[0].board, scs[0].p)
    active = scs if single else [s for s in scs if not cm.is_finished(s.board, s.p)]
    finished = [] if single else [s for s in scs if cm.is_finished(s.board, s.p)]
    return scs, active, finished, single, retro


def plain(markup: str) -> str:
    return views._strip(markup)


def rule_plain(title_plain: str, w: int, right_plain: str = "") -> str:
    head = "── " + title_plain + " "
    tail = (" " + right_plain + " ──") if right_plain else ""
    gap = max(0, w - views.vis(head) - views.vis(tail))
    return (head + "─" * gap + tail).rstrip()


def follow_human(e: dict) -> str:
    state, n, _tone, words = cm.follow_state(e)
    if state == "silent":
        return f" NO FOLLOW-UP · {n}d  was {cm.md(cm.pd(e['next']))}"
    return words


def follow_narrow(e: dict) -> str:
    state, n, _tone, words = cm.follow_state(e)
    if state == "silent":
        return f" NO FOLLOW-UP · {n}d "
    return words


def owner_text(e: dict) -> str:
    return f"@{e['owner']}" if e.get("owner") else "sin responsable"


def owner_display(people: dict, handle: str | None) -> str:
    if handle is None:
        return "sin responsable"
    return cm.person_words(people, handle)


def stage_name(sc, e: dict) -> str:
    st = cm.stage_by_id(sc.p, e.get("stage"))
    return st["name"] if st is not None else "(no stage)"


def block_row_plain(sc, e: dict, w: int, *, owner_w: int = 8, retro: bool = False) -> str:
    """Mirror of the requirements' responsive OPEN ROADBLOCKS row (plain text)."""
    glyph = "▲" if cm.is_open(e) else "✓"
    title = e["text"]
    where = f"{stage_name(sc, e)} · {sc.p.name}"
    owner = owner_text(e)
    people = sc.board.people
    opened = cm.pd(e["date"])
    if retro:
        res = e["resolved"]
        rd = cm.pd(res["date"])
        held = (rd - opened).days
        mid = f"{cm.md(opened)} → {cm.md(rd)} · held {held}d"
        nf = len(e.get("follow", []))
        fol = f"{nf} follow-up{'' if nf == 1 else 's'}"
        last = "✓ " + res["text"]
        if w >= 180:
            tw, ww, mw, fw = 40, 28, 26, 14
        elif w >= 100:
            tw, ww, mw, fw = 26, 16, 26, 14
        else:
            tw, ww, mw, fw = None, None, 26, 14
    else:
        age = max(0, (TODAY - opened).days)
        mid = f"since {cm.wmd(opened)} · {age}d"
        fol = follow_human(e)
        fs = e.get("follow", [])
        last = (f"last {cm.md(cm.pd(fs[-1]['date']))}: {fs[-1]['text']}"
                if fs else "no follow-up yet")
        stake = list(e.get("people", []))
        if stake:
            last += "  +" + ", ".join(cm.person_words(people, h, mail=False) for h in stake)
        if w >= 180:
            tw, ww, mw, fw = 40, 28, 24, 31
        elif w >= 100:
            tw, ww, mw, fw = 26, 20, 22, 31
        else:
            tw, ww, mw, fw = None, None, 22, 19
            fol = follow_narrow(e)

    if w >= 180:
        fields = [views.fit(title, tw), views.fit(where, ww), views.fit(owner, owner_w),
                  views.fit(mid, mw), views.fit(fol, fw)]
        row = " " + glyph + " " + "  ".join(fields)
        room = w - views.vis(row) - 2
        if room > 4:
            row += "  " + views.fit(last, room).rstrip()
        return row.rstrip()
    if w >= 100:
        rest = "  ".join([views.fit(where, ww), views.fit(owner, owner_w),
                          views.fit(mid, mw), views.fit(fol, fw)])
        title_w = min(tw, max(1, w - (3 + 2 + views.vis(rest))))
        row = " " + glyph + " " + views.fit(title, title_w) + "  " + rest
        room = w - views.vis(row) - 2
        if room > 4 and views.vis(last) > 0:
            row += "  " + views.fit(last, room).rstrip()
        return row.rstrip()
    rest = "  ".join([views.fit(owner, owner_w), views.fit(mid, mw), views.fit(fol, fw)])
    title_w = max(1, w - (3 + 2 + views.vis(rest)))
    row = " " + glyph + " " + views.fit(title, title_w) + "  " + rest
    return row.rstrip()


def scope_row(name: str) -> dict:
    _scs, active, finished, single, retro = parts(name)
    return {
        "active": [f"{s.bid}/{s.p.id}" for s in active],
        "active_names": [s.p.name for s in active],
        "finished": [f"{s.bid}/{s.p.id}" for s in finished],
        "single": single,
        "retro": retro,
    }


def fold_info(name: str, w: int, h: int, sel=None) -> dict:
    _scs, active, finished, single, retro = parts(name)
    app.sel = sel
    lw, cw, fw = views.gantt_columns(w)
    ax = cm.axis_for(active, fw)
    top_len = 3
    log = va._log_rows(app, active, ax, lw, cw, w)
    opens = [(sc, e) for sc in active for e in cm.entries_of(sc.p) if cm.is_open(e)]
    if retro:
        sc = active[0]
        facts = cm.retro_facts(sc.board, sc.p)
        blocks = [e for e in cm.entries_of(sc.p) if cm.is_block(e)]
        low = 1 + len(facts) + len(blocks)
        if h >= 45:
            es = sorted(cm.entries_of(sc.p), key=lambda e: e["date"])
            low += 2 + len(es) + sum(len(e.get("follow", [])) for e in es) \
                + sum(1 for e in es if e.get("resolved"))
            low += 0
    else:
        low = 1 + max(1, len(opens)) + 1
        if h >= 45:
            low += 1 + len(va._thread(app, active, w))
        low += len(finished)
    fixed = top_len + 1 + (1 + len(log))
    room = h - fixed - low
    counts = {}
    chosen = 4
    rows = []
    for fold in (0, 1, 2, 3, 4):
        r = va._gantt_rows(app, active, ax, lw, cw, w, fold, [])
        counts[str(fold)] = len(r)
        if len(r) <= room:
            chosen = fold
            rows = r
            break
        rows = r
    spare = room - len(rows)
    gap1 = 1 if spare >= 1 else 0
    gap2 = 1 if spare >= 2 else 0
    frame_rows = top_len + len(rows) + gap1 + 1 + len(log) + gap2 + low
    total = frame_rows + 1
    return {
        "chosen": chosen,
        "room": room,
        "fixed": fixed,
        "low": low,
        "log_rows": len(log),
        "rows_by_fold": counts,
        "rows": len(rows),
        "spare": spare,
        "frame_rows": frame_rows,
        "total_rows": total,
        "height": h,
        "scrolls": total > h,
    }


def gantt_rows(name: str, w: int, fold: int) -> list[str]:
    _scs, active, _finished, _single, _retro = parts(name)
    app.sel = None
    lw, cw, fw = views.gantt_columns(w)
    ax = cm.axis_for(active, fw)
    keys: list = []
    rows = va._gantt_rows(app, active, ax, lw, cw, w, fold, keys)
    return [plain(r).rstrip() for r in rows]


def log_lines(name: str, w: int) -> dict:
    _scs, active, _finished, _single, _retro = parts(name)
    app.sel = None
    lw, cw, fw = views.gantt_columns(w)
    ax = cm.axis_for(active, fw)
    rule = rule_plain("LOG · the entries on the same days", w)
    rows = [plain(r).rstrip() for r in va._log_rows(app, active, ax, lw, cw, w)]
    return {"rule": rule, "rows": rows}


def roadblocks_info(name: str, w: int) -> dict:
    _scs, active, _finished, _single, _retro = parts(name)
    app.sel = None
    opens = [(sc, e) for sc in active for e in cm.entries_of(sc.p) if cm.is_open(e)]
    opens.sort(key=lambda x: (cm.follow_state(x[1])[0] != "silent", -cm.follow_state(x[1])[1]))
    _b, n_open, n_silent = cm.roadblock_summary(active)
    title = f"OPEN ROADBLOCKS {n_open}" + (
        f" · {n_silent} without follow-up" if n_silent else " · all followed up")
    rule = rule_plain(title, w, "owner · open since · next follow-up · last note")
    owner_w = 15 if any(e.get("owner") is None for _sc, e in opens) else 8
    rows = [block_row_plain(sc, e, w, owner_w=owner_w) for sc, e in opens]
    return {"rule": rule, "rows": rows, "order": [e["id"] for _sc, e in opens],
            "count": n_open, "silent": n_silent, "owner_w": owner_w}


def thread_info(name: str, w: int, sel=None) -> list[str]:
    _scs, active, _finished, _single, _retro = parts(name)
    app.sel = sel
    return [plain(x).rstrip() for x in va._thread(app, active, w)]


# the fixture's static facts -----------------------------------------------------------------
hexes = {k: views.HEX[k] for k in
         ("over", "soon", "reached", "done", "dim", "mut", "accent", "bright", "ink",
          "hd", "amber", "rose", "blue", "pink", "lime", "violet")}

scopes = {n: scope_row(n) for n in ("project", "board", "lens_acme", "all", "retro")}

columns = {}
for size, (w, _h, _sh) in SIZES.items():
    lw, cw, fw = views.gantt_columns(w)
    columns[str(w)] = {"label_w": lw, "chip_w": cw, "field_w": fw}

axes: dict = {}
headers: dict = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    _scs, active, _finished, _single, retro = parts(name)
    axes[name] = {}
    for size, (w, _h, _sh) in SIZES.items():
        lw, cw, fw = views.gantt_columns(w)
        ax = cm.axis_for(active, fw)
        goals = {}
        for sc in active:
            g = cm.goal_of(sc.board, sc.p)
            if g is not None and cm.pd(g.due_date):
                goals[sc.p.id] = ax.cell(cm.pd(g.due_date))
        axes[name][str(w)] = {
            "lo": cm.window_of(active)[0].isoformat(),
            "hi": cm.window_of(active)[1].isoformat(),
            "start": ax.start.isoformat(),
            "k": ax.k,
            "tc": ax.tc,
            "w": ax.w,
            "goal_cells": goals,
        }
    app.scope_project = None
    app.scope_tag = None
    set_scope(name)
    title_markup = views.c("◆ GANTT · STAGES", "bright", bold=True)
    if app.scope_project is not None:
        title_markup += views.c(f" (focused: {active[0].p.name})", "mut")
    title_plain = plain(title_markup)
    if retro:
        right_plain = "finished · read back"
    else:
        right_plain = plain(cm.summary_right(active))
    head196 = plain(cm.header_line(app, title_markup, cm.c("x", "mut") if False else
                                   (views.c("finished · read back", "done") if retro
                                    else cm.summary_right(active)), 196)).rstrip()
    headers[name] = {
        "title": title_plain,
        "right": right_plain,
        "head_196": head196,
        "chip": list(app.scope_chip()) if app.scope_chip() else None,
    }

folds = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    folds[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        folds[name][size] = fold_info(name, w, h)
    folds[name]["selected_stage_s3_80x24"] = fold_info(
        name, 80, 21, sel=("stage", "dev", "p-portal", "s3"))

# selected stage changes fold 2's row count on a project that has s3
set_scope("project")
app.sel = ("stage", "dev", "p-portal", "s3")
lw, cw, fw = views.gantt_columns(80)
ax = cm.axis_for(parts("project")[1], fw)
rows_by_fold_sel = {str(f): len(va._gantt_rows(app, parts("project")[1], ax, lw, cw, 80, f, []))
                    for f in (0, 1, 2, 3, 4)}
app.sel = None

rows_by_size: dict = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    rows_by_size[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        rows_by_size[name][size] = gantt_rows(name, w, folds[name][size]["chosen"])

logs = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    logs[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        logs[name][size] = log_lines(name, w)

roadblocks = {}
for name in ("project", "board", "lens_acme", "all"):
    roadblocks[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        roadblocks[name][size] = roadblocks_info(name, w)

ahead = {}
for name in ("project", "board", "lens_acme", "all"):
    ahead[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        _scs, active, _finished, _single, _retro = parts(name)
        ahead[name][size] = plain(va._ahead(active, w)).rstrip()

threads = {}
for name in ("project", "board", "lens_acme", "all"):
    threads[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        threads[name][size] = {"sel_none": thread_info(name, w),
                               "sel_e6": thread_info(name, w, sel=("entry", "dev", "p-portal", "e6"))}

# roadblock fields
rb_fields = {}
set_scope("all")
_scs, active, _finished, _single, _retro = parts("all")
for sc in active:
    for e in cm.entries_of(sc.p):
        if not cm.is_block(e):
            continue
        state, n, tone, words = cm.follow_state(e)
        fs = e.get("follow", [])
        opened = cm.pd(e["date"])
        rb_fields[e["id"]] = {
            "text": e["text"],
            "project": sc.p.name,
            "stage": stage_name(sc, e),
            "opened": e["date"],
            "opened_md": cm.md(opened),
            "opened_wmd": cm.wmd(opened),
            "age_days": max(0, (TODAY - opened).days),
            "next": e.get("next"),
            "state": state,
            "silent_days": n if state == "silent" else None,
            "words": words,
            "human": follow_human(e),
            "owner": e.get("owner"),
            "owner_text": owner_text(e),
            "owner_display": owner_display(sc.board.people, e.get("owner")),
            "last_note": (f"last {cm.md(cm.pd(fs[-1]['date']))}: {fs[-1]['text']}"
                          if fs else "no follow-up yet"),
            "stakeholders": [cm.person_words(sc.board.people, h, mail=False)
                             for h in e.get("people", [])],
            "followups": [(f["date"], f["text"]) for f in fs],
        }

# stage states, tones and the overrun
stage_info: dict = {}
overrun: dict = {}
for name, keys in (("project", ("dev",)), ("all", ("dev", "com", "ops"))):
    set_scope("all")
    for sc in parts("all")[0]:
        if sc.bid not in keys:
            continue
        sinfo = {}
        for st in cm.stages_of(sc.p):
            state = cm.stage_state(sc.board, sc.p, st)
            tone = cm.stage_tone(state, sc.p.color)
            glyph, gtone = cm.STATE_GLYPH[state]
            sinfo[st["id"]] = {
                "name": st["name"],
                "start": st["start"],
                "end": st["end"],
                "closed": st.get("closed"),
                "state": state,
                "tone": hexes.get(tone, tone),
                "tone_name": tone,
                "glyph": glyph,
                "glyph_tone": hexes.get(gtone or sc.p.color, gtone or sc.p.color),
            }
            if st.get("closed") and cm.pd(st["closed"]) > cm.pd(st["end"]):
                overrun.setdefault(sc.p.id, {})[st["id"]] = {
                    "name": st["name"],
                    "plan_end": st["end"],
                    "plan_end_md": cm.md(cm.pd(st["end"])),
                    "closed": st["closed"],
                    "closed_md": cm.md(cm.pd(st["closed"])),
                    "late_days": (cm.pd(st["closed"]) - cm.pd(st["end"])).days,
                }
        stage_info[sc.p.id] = sinfo

# retro details
set_scope("retro")
_scs, active, _finished, _single, retro = parts("retro")
rsc = active[0]
facts = [(w, t) for w, t in cm.retro_facts(rsc.board, rsc.p)]
blocks_retro = [e for e in cm.entries_of(rsc.p) if cm.is_block(e)]
retro_blocks = [block_row_plain(rsc, e, 194, owner_w=8, retro=True) for e in blocks_retro]
retro_blocks_196 = [block_row_plain(rsc, e, 196, owner_w=8, retro=True) for e in blocks_retro]
last_end = max(cm.stage_end(st) for st in cm.stages_of(rsc.p))
retro_log_back = []
for e in sorted(cm.entries_of(rsc.p), key=lambda e: e["date"]):
    st = cm.stage_by_id(rsc.p, e.get("stage"))
    glyph = {"block": "▲", "note": "●", "task": "+"}[e["kind"]] if e["kind"] in (
        "block", "note", "task") else "?"
    retro_log_back.append(
        ("   " + views.fit(cm.wmd(cm.pd(e["date"])), 11) + " " + glyph + " " + e["text"]
         + "  · " + st["name"]).rstrip())
    for f in e.get("follow", []):
        retro_log_back.append(("   " + views.fit(cm.wmd(cm.pd(f["date"])), 11)
                               + "   • " + f["text"]).rstrip())
    if e.get("resolved"):
        r = e["resolved"]
        retro_log_back.append(("   " + views.fit(cm.wmd(cm.pd(r["date"])), 11)
                               + "   ✓ " + r["text"]).rstrip())
retro_info = {
    "project": rsc.p.name,
    "board": rsc.bname,
    "finished": last_end.isoformat(),
    "finished_wmd": cm.wmd(last_end),
    "finished_md": cm.md(last_end),
    "rule": rule_plain(f"RETRO · {rsc.p.name} finished {cm.wmd(last_end)}", 196),
    "facts": [w for w, _t in facts],
    "blocks": retro_blocks,
    "blocks_196": retro_blocks_196,
    "log_back": retro_log_back,
}

# legend (plain fitted at each width)
legend = {str(w): views.fit(LEGEND, w).rstrip() for _s, (w, _h, _sh) in SIZES.items()}
legend_raw = LEGEND

# wide rows must equal the prototype's own block_row (rstripped)
for name in ("project", "all"):
    for size in ("196x62", "194x29"):
        w = SIZES[size][0]
        set_scope(name)
        _scs, active, _finished, _single, _retro = parts(name)
        opens = [(sc, e) for sc in active for e in cm.entries_of(sc.p) if cm.is_open(e)]
        opens.sort(key=lambda x: (cm.follow_state(x[1])[0] != "silent",
                                  -cm.follow_state(x[1])[1]))
        ours = [block_row_plain(sc, e, w) for sc, e in opens]
        proto = [plain(va._block_row(app, sc, e, w, [])).rstrip() for sc, e in opens]
        assert ours == proto, (name, size, ours, proto)
set_scope("retro")
proto_retro = [plain(va._block_row(app, rsc, e, 194, [], retro=True)).rstrip()
               for e in blocks_retro]
assert proto_retro == retro_blocks, (proto_retro, retro_blocks)

# an ownerless roadblock: the owner cell is 15 cells, the text whole
set_scope("project")
_scs, active, _finished, _single, _retro = parts("project")
psc = active[0]
e_none = next(e for e in cm.entries_of(psc.p) if e["id"] == "e4").copy()
e_none["owner"] = None
ownerless = {
    "owner_text": owner_text(e_none),
    "row_196": block_row_plain(psc, e_none, 196, owner_w=15),
    "row_118": block_row_plain(psc, e_none, 118, owner_w=15),
    "row_80": block_row_plain(psc, e_none, 80, owner_w=15),
}

# cuts and counts
e4 = rb_fields["e4"]
cuts = {
    "title_fit_40": views.fit(e4["text"], 40).rstrip(),
    "title_fit_26": views.fit(e4["text"], 26).rstrip(),
    "title_fit_30": views.fit(e4["text"], 30).rstrip(),
    "log_lane_fit_23": views.fit(e4["text"], 30 - 7).rstrip(),
    "log_lane_fit_13": views.fit(e4["text"], 20 - 7).rstrip(),
    "stage_name_80": views.fit("Descubrimiento", 20 - 4).rstrip(),
    "project_label_80": views.fit("Soporte Acme", 20 - 2).rstrip(),
}

counts = {
    "project": {"stages": len(cm.stages_of(psc.p)),
                "tasks": sum(len(cm.stage_tasks(psc.board, psc.p, s["id"]))
                             for s in cm.stages_of(psc.p)),
                "entries": len(cm.entries_of(psc.p))},
    "all": {"projects": len(parts("all")[0])},
}

# the stage moves (`<` / `>`): the project's stages ordered by start, and the move examples
def stage_move_info() -> dict:
    set_scope("project")
    _scs, active, _finished, _single, _retro = parts("project")
    sc = active[0]
    sts = cm.stages_of(sc.p)
    ordered = sorted(sts, key=lambda s: (cm.pd(s.get("start")) is None,
                                         cm.pd(s.get("start")) or date.max))
    order = [s["id"] for s in ordered]
    names = {s["id"]: s["name"] for s in ordered}

    def tinfo(tid: str):
        t = sc.board.task_by_id(tid)
        return t.title, (t.extra.get("stage") if t is not None else None)

    def moved(tid: str, cur: str | None, delta: int) -> dict:
        title, _ = tinfo(tid)
        if cur is None or cur not in order:
            if delta > 0:
                return {"ok": True, "to": order[0], "stage_name": names[order[0]],
                        "message": f"{title} moved to {names[order[0]]}"}
            return {"ok": False,
                    "message": "This task is in no stage: < has no previous stage."}
        j = order.index(cur) + delta
        if j < 0:
            return {"ok": False, "message": "This task is already in the first stage."}
        if j >= len(order):
            return {"ok": False, "message": "This task is already in the last stage."}
        return {"ok": True, "to": order[j], "stage_name": names[order[j]],
                "message": f"{title} moved to {names[order[j]]}"}

    def example(tid: str, delta: int, cur=None, use_cur: bool = False) -> dict:
        title, actual = tinfo(tid)
        cur_stage = cur if use_cur else actual
        res = {"task": tid, "title": title, "from": cur_stage}
        res.update(moved(tid, cur_stage, delta))
        return res

    t_back = example("t-pagos", -1)
    t_fwd = example("t-pagos", 1)
    none_fwd = example("t-carga", 1, None, True)
    none_back = example("t-carga", -1, None, True)
    first = example("t-entrev", -1)
    last = example("t-golive", 1)

    # a lens row from another board: the batch-5 R-E3-2 refusal message
    set_scope("lens_acme")
    _scs2, active2, _f2, _s2, _r2 = parts("lens_acme")
    foreign_sc = next(s for s in active2 if s.p.id == "o-acme")
    ft = foreign_sc.board.task_by_id("t-mesa")
    foreign = {
        "scope": "lens_acme", "task": "t-mesa", "title": ft.title,
        "board": foreign_sc.bname,
        "message": f"{views.clip(ft.title, 40)} lives on {foreign_sc.bname}. ↵ opens it there.",
    }
    set_scope("project")
    return {
        "project": "p-portal",
        "order": order,
        "order_names": [names[s] for s in order],
        "back_from_s3": t_back,
        "forward_from_s3": t_fwd,
        "from_none": {"task": "t-carga", "title": none_fwd["title"],
                      "forward": none_fwd, "back": none_back},
        "ends": {"first": first, "last": last},
        "foreign": foreign,
    }


stage_move = stage_move_info()

# the ruler lines for the project scope at 196 (plain, markup stripped)
set_scope("project")
_scs, active, _finished, _single, _retro = parts("project")
lw, cw, fw = views.gantt_columns(196)
ax = cm.axis_for(active, fw)
marks = {}
for sc in active:
    g = cm.goal_of(sc.board, sc.p)
    if g is not None and cm.pd(g.due_date) and 0 <= ax.cell(cm.pd(g.due_date)) < ax.w:
        marks[ax.cell(cm.pd(g.due_date))] = ("◆", sc.p.color)
mcells = views.gantt_month_row(ax, TODAY, marks)
dcells, _dmeta = views.gantt_day_row(ax, TODAY, None)
ruler_lines = [
    (plain(" " * 0 + views._pad(views.c(views.fit(f"today {TODAY:%a} {cm.md(TODAY)}",
                                                  lw - 1, "right") + " ", "accent"),
                                lw) + " " + "".join(mcells)
           + (" " * (cw + 1) if cw else ""))).rstrip(),
    (plain(views._pad(" " * lw, lw) + " " + "".join(dcells)
           + (" " * (cw + 1) if cw else ""))).rstrip(),
]

# stage bar cells on the axis, per scope/width (for the colour/overrun thresholds)
stage_cells: dict = {}
for name in ("project", "lens_acme", "all", "retro"):
    _scs, active, _finished, _single, _retro = parts(name)
    stage_cells[name] = {}
    for size, (w, _h, _sh) in SIZES.items():
        lw, cw, fw = views.gantt_columns(w)
        ax = cm.axis_for(active, fw)
        info = {}
        for sc in active:
            for st in cm.stages_of(sc.p):
                a = ax.cell(cm.pd(st["start"]))
                b = ax.end_cell(cm.pd(st["end"]))
                closed = st.get("closed")
                over = None
                if closed and cm.pd(closed) > cm.pd(st["end"]):
                    z = ax.end_cell(cm.pd(closed))
                    over = [b + 1, z]
                info[st["id"]] = {"start_cell": a, "end_cell": b, "overrun_cells": over}
        stage_cells[name][str(w)] = info

key_counts: dict = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    key_counts[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        _scs, active, _finished, _single, retro = parts(name)
        app.sel = None
        lw, cw, fw = views.gantt_columns(w)
        ax = cm.axis_for(active, fw)
        fold = folds[name][size]["chosen"]
        keys: list = []
        va._gantt_rows(app, active, ax, lw, cw, w, fold, keys)
        if retro:
            keys += [e["id"] for e in cm.entries_of(active[0].p) if cm.is_block(e)]
        else:
            keys += [e["id"] for sc in active for e in cm.entries_of(sc.p) if cm.is_open(e)]
        key_counts[name][size] = len(keys)

out = {
    "today": TODAY.isoformat(),
    "today_wmd": cm.wmd(TODAY),
    "hex": hexes,
    "sizes": {k: {"width": w, "height": h, "screen_height": sh}
              for k, (w, h, sh) in SIZES.items()},
    "columns": columns,
    "scopes": scopes,
    "axes": axes,
    "headers": headers,
    "folds": folds,
    "rows_by_fold_sel_s3_80": rows_by_fold_sel,
    "rows": rows_by_size,
    "logs": logs,
    "roadblocks": roadblocks,
    "ahead": ahead,
    "threads": threads,
    "roadblock_fields": rb_fields,
    "stage_info": stage_info,
    "stage_cells": stage_cells,
    "key_counts": key_counts,
    "retro_log_back_count": len(retro_log_back),
    "overrun": overrun,
    "retro": retro_info,
    "legend": legend,
    "legend_raw": legend_raw,
    "ownerless": ownerless,
    "cuts": cuts,
    "counts": counts,
    "stage_move": stage_move,
    "ruler_project_196": ruler_lines,
}

(HERE / "examples.json").write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                    encoding="utf-8")
print("wrote", HERE / "examples.json")
