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
import contextlib
import copy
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
    # E4 integration (R-E4-3, LLR-5728.3): the rule is exactly the frame width, so when
    # it is tight the right part goes first, then the title is cut (the product's
    # `views._frame_rule`); the prototype let an 80-column OPEN ROADBLOCKS rule run on.
    if views.vis(head) + views.vis(tail) > w:
        tail = ""
    if views.vis(head) > w:
        head = "── " + views.fit(title_plain, max(0, w - 4)) + " "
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


def retro_thread_rows(sc, w: int, sel=None) -> int:
    """E4 integration (LLR-5728.2, LLR-5726.1): a finished project's frame at 45+ rows ends
    with one blank row and the THREAD of the selected closed roadblock, else of the longest
    held one (the RETRO facts' `longest`, `cm.retro_facts`'s pick) — the prototype drew none.
    The prototype's `_thread` draws it when the pick is the selection."""
    blocks = [e for e in cm.entries_of(sc.p) if cm.is_block(e)]
    if not blocks:
        return 0
    pick = next((e for e in blocks if sel == ("entry", sc.bid, sc.p.id, e["id"])), None)
    if pick is None:
        pick = max(blocks, key=lambda e: cm.follow_state(e)[1])
    keep = app.sel
    app.sel = ("entry", sc.bid, sc.p.id, pick["id"])
    n = 1 + len(va._thread(app, [sc], w))
    app.sel = keep
    return n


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
            low += retro_thread_rows(sc, w, sel)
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

# E4 integration (R-E4-3; LLR-5728.3 read with LLR-5728.6): a frame taller than its view
# scrolls in the shipped `#viewport`, whose vertical scrollbar takes its cells off the
# board's width, so that frame is drawn at the content width left — every line exactly it.
# The scrollbar's size is read from the stylesheet, never typed.
_VP = (ROOT / "taskboard" / "taskboard.tcss").read_text(encoding="utf-8").split("#viewport {", 1)[1]
_VP = _VP.split("}", 1)[0]
VIEWPORT_SCROLLBAR = int(next(ln for ln in _VP.splitlines()
                              if "scrollbar-size:" in ln).split(":", 1)[1].split()[1].rstrip(";"))
for name in folds:
    for size, f in folds[name].items():
        w = SIZES[size][0] if size in SIZES else 80          # selected_stage_s3_80x24
        f["content_w"] = w - VIEWPORT_SCROLLBAR if f["scrolls"] else w


def content_w(name: str, size: str) -> int:
    return folds[name][size]["content_w"]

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
        rows_by_size[name][size] = gantt_rows(name, content_w(name, size),
                                              folds[name][size]["chosen"])

logs = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    logs[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        logs[name][size] = log_lines(name, content_w(name, size))

roadblocks = {}
for name in ("project", "board", "lens_acme", "all"):
    roadblocks[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        roadblocks[name][size] = roadblocks_info(name, content_w(name, size))

ahead = {}
for name in ("project", "board", "lens_acme", "all"):
    ahead[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        _scs, active, _finished, _single, _retro = parts(name)
        ahead[name][size] = plain(va._ahead(active, content_w(name, size))).rstrip()

threads = {}
for name in ("project", "board", "lens_acme", "all"):
    threads[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        # E4 integration (R-E4-3, LLR-5726.4): no THREAD below 45 frame rows, so the
        # drawn thread is empty there; `suppressed` keeps the prototype's lines that the
        # requirement leaves out (the negative oracle of TC-6482).
        drawn = h >= 45
        cw_ = content_w(name, size)
        proto_none = thread_info(name, cw_)
        threads[name][size] = {"sel_none": proto_none if drawn else [],
                               "sel_e6": (thread_info(name, cw_, sel=("entry", "dev", "p-portal", "e6"))
                                          if drawn else [])}
        if not drawn:
            threads[name][size]["suppressed"] = proto_none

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
for _name in folds:                       # E4: the content widths of scrolling frames too
    for _f in folds[_name].values():
        legend.setdefault(str(_f["content_w"]), views.fit(LEGEND, _f["content_w"]).rstrip())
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

# ---- E3 corrections (00-e3-rulings.md R-E3-3; E3-G3-1, -2, -3, -5, -6, -7, -9, -12) ---------
# R-E3-3: `TaskboardApp.stage_sel` is ("stage", project_id, stage_id) | ("task", task_id) |
# ("entry", project_id, entry_id) | None -- no board id, no project form. The ids are the ids
# of the board in scope: batch 5's LensBoard prefixes another board's project and task ids
# with `<registry entry id>:` (ref-batch5/taskboard/lens.py compose) and shares the project's
# stages and entries (copy.copy), so stage and entry ids stay as stored.  `retro` is reached in
# the real app through `* every board` and then F on Campaña Q4, so it is a lens scope too.
LENS_SCOPES = ("lens_acme", "all", "retro")


def sel_of(name: str, key):
    """The prototype's board-qualified key -> the R-E3-3 `stage_sel` form (None: not selectable)."""
    def lid(bid: str, iid: str) -> str:
        return iid if (name not in LENS_SCOPES or bid == app.board_id) else f"{bid}:{iid}"
    kind = key[0]
    if kind == "stage":
        return ["stage", lid(key[1], key[2]), key[3]]
    if kind == "task":
        return ["task", lid(key[1], key[2])]
    if kind == "entry":
        return ["entry", lid(key[1], key[2]), key[3]]
    return None                      # a project span row is drawn but is not selectable


@contextlib.contextmanager
def task_filter(query):
    """The `/` search on the stage gantt (E3-G3-2): only the TASK rows are filtered, by the
    shipped `views.matches`; scope, axis, stages, LOG and lower half stay unfiltered."""
    if not query:
        yield
        return
    q = query.lower()
    orig = va.stage_tasks

    def filt(board, p, sid):
        return [t for t in orig(board, p, sid) if views.matches(t, board, q)]
    va.stage_tasks = filt
    try:
        yield
    finally:
        va.stage_tasks = orig


def layout(name: str, w: int, h: int, sel=None, query=None) -> dict:
    """The stage frame's geometry: the chosen fold, the drawn gantt rows and the row ->
    selection map that `views.stage_gantt` returns (R-E3-3).  With a query the frame is drawn
    `h - 2` rows tall and every row index shifts by the two search-bar rows (shipped rule)."""
    _scs, active, finished, single, retro = parts(name)
    app.sel = sel
    hh = h - 2 if query else h
    shift = 2 if query else 0
    lw, cw, fw = views.gantt_columns(w)
    ax = cm.axis_for(active, fw)
    log = va._log_rows(app, active, ax, lw, cw, w)
    opens = [(sc, e) for sc in active for e in cm.entries_of(sc.p) if cm.is_open(e)]
    opens.sort(key=lambda x: (cm.follow_state(x[1])[0] != "silent", -cm.follow_state(x[1])[1]))
    if retro:
        sc0 = active[0]
        facts_n = len(cm.retro_facts(sc0.board, sc0.p))
        blocks = [(sc0, e) for e in cm.entries_of(sc0.p) if cm.is_block(e)]
        low = 1 + facts_n + len(blocks)
        if hh >= 45:
            es = sorted(cm.entries_of(sc0.p), key=lambda e: e["date"])
            low += 2 + len(es) + sum(len(e.get("follow", [])) for e in es) \
                + sum(1 for e in es if e.get("resolved"))
            low += retro_thread_rows(sc0, w, sel)
    else:
        low = 1 + max(1, len(opens)) + 1
        if hh >= 45:
            low += 1 + len(va._thread(app, active, w))
        low += len(finished)
    if query:
        q = query.lower()
        row_active = [sc for sc in active
                      if any(views.matches(t, sc.board, q) for st in cm.stages_of(sc.p)
                             for t in cm.stage_tasks(sc.board, sc.p, st["id"]))]
    else:
        row_active = active
    room = hh - (3 + 1 + (1 + len(log))) - low
    chosen, rows, keys = 4, [], []
    with task_filter(query):
        for fold in (0, 1, 2, 3, 4):
            keys = []
            rows = va._gantt_rows(app, row_active, ax, lw, cw, w, fold, keys)
            if len(rows) <= room:
                chosen = fold
                break
    spare = room - len(rows)
    gap1 = 1 if spare >= 1 else 0
    gap2 = 1 if spare >= 2 else 0
    geo = []
    for i, k in enumerate(keys):
        s = sel_of(name, k)
        if s is not None:
            geo.append([shift + 3 + i, s])
    lower = shift + 3 + len(rows) + gap1 + 1 + len(log) + gap2
    if retro:
        first = lower + 1 + facts_n
        geo += [[first + i, sel_of(name, ("entry", sc.bid, sc.p.id, e["id"]))]
                for i, (sc, e) in enumerate(blocks)]
    else:
        geo += [[lower + 1 + i, sel_of(name, ("entry", sc.bid, sc.p.id, e["id"]))]
                for i, (sc, e) in enumerate(opens)]
    app.sel = None
    return {"chosen": chosen, "rows": [plain(r).rstrip() for r in rows], "row_count": len(rows),
            "log_rows": len(log), "roadblock_rows": 0 if retro else len(opens),
            "frame_height": hh, "stage_rows": geo}


# the row -> selection map and the selectable-row counts (R-E3-3: no project form)
key_counts: dict = {}
stage_rows: dict = {}
for name in ("project", "board", "lens_acme", "all", "retro"):
    key_counts[name] = {}
    stage_rows[name] = {}
    for size, (w, h, _sh) in SIZES.items():
        lay = layout(name, content_w(name, size), h)
        assert lay["chosen"] == folds[name][size]["chosen"], (name, size, lay["chosen"])
        key_counts[name][size] = len(lay["stage_rows"])
        stage_rows[name][size] = lay["stage_rows"]


def _keys(name: str, size: str) -> list:
    return [k for _r, k in stage_rows[name][size]]


def _heal(name: str, size: str, sel: list):
    """LLR-5729.1's heal: a drawn key stays; a task -> its stage row when drawn; a stage (or a
    task whose stage row is hidden) -> the first drawn stage row of its project; else None."""
    keys = _keys(name, size)
    if sel in keys:
        return sel
    if sel[0] == "task":
        for sc in parts(name)[1]:
            t = sc.board.task_by_id(sel[1].split(":")[-1])
            if t is not None and t.project_id == sc.p.id:
                cand = sel_of(name, ("stage", sc.bid, sc.p.id, t.extra.get("stage")))
                if cand in keys:
                    return cand
                sel = cand
                break
    if sel[0] == "stage":
        return next((k for k in keys if k[0] == "stage" and k[1] == sel[1]), None)
    return None


def _pick(name: str, size: str, kind: str, last_id: str):
    return next(k for k in _keys(name, size) if k[0] == kind and k[-1] == last_id)


_retro_first_block = next(e["id"] for e in cm.entries_of(parts("retro")[1][0].p) if cm.is_block(e))
selection = {
    "forms": ["stage", "task", "entry"],
    "walk_project_196x62_first4": _keys("project", "196x62")[:4],
    # `E` on the stage gantt opens incG2's strip on `stage_sel` as it stands (R-E3-3)
    "e_targets": {
        "stage_s3": _pick("project", "196x62", "stage", "s3"),
        "open_e4": _pick("project", "196x62", "entry", "e4"),
        "lens_task_t_mesa": _pick("lens_acme", "196x62", "task", "ops:t-mesa"),
        "lens_stage_o2": _pick("lens_acme", "196x62", "stage", "o2"),
        "lens_entry_o_e2": _pick("lens_acme", "196x62", "entry", "o-e2"),
        "closed_retro": _pick("retro", "196x62", "entry", _retro_first_block),
    },
    "heal": {
        "task_t_pagos_80x24": _heal("project", "80x24", ["task", "t-pagos"]),
        "stage_s1_all_194x29_fold4": _heal("all", "194x29", ["stage", "p-portal", "s1"]),
        "entry_gone": _heal("project", "196x62", ["entry", "p-portal", "e3"]),
    },
}

# `/` search (E3-G3-2): the scope is the unfiltered board; only task rows (and the row of a
# project with no matching task) are filtered; the frame is two rows shorter
search: dict = {}
for name in ("project", "board"):
    lay = layout(name, 196, SIZES["196x62"][1], query="sso")
    q = "sso"
    total = len(app.board.visible_tasks(False))
    hits = len([t for t in app.board.visible_tasks(False) if views.matches(t, app.board, q)])
    search[name] = {"query": q, "rows": lay["rows"], "row_count": lay["row_count"],
                    "chosen": lay["chosen"], "frame_height": lay["frame_height"],
                    "log_rows": lay["log_rows"], "roadblock_rows": lay["roadblock_rows"],
                    # E4 integration (LLR-5727.6): the row INDEX, the two bar rows included
                    "first_selectable_row": lay["stage_rows"][0][0] if lay["stage_rows"] else None,
                    "hits": hits, "total": total}
lay = layout("project", 196, SIZES["196x62"][1], query="zzqx")
search["no_match"] = {"query": "zzqx", "row_count": lay["row_count"], "log_rows": lay["log_rows"],
                      "roadblock_rows": lay["roadblock_rows"],
                      "selectable": len(lay["stage_rows"])}

# `_literal_cell` (E3-G3-9): models.strip_controls, tab/newline as one space, `views.fit` on the
# PLAIN text, then the shipped `views._literal` -- never rich.markup.escape
from rich.markup import escape as _escape  # noqa: E402
from taskboard import models as _models  # noqa: E402


def literal_cell(text: str, width: int) -> str:
    clean = _models.strip_controls(text).replace("\t", " ").replace("\n", " ")
    return views._literal(views.fit(clean, width))


def painted(markup: str, width: int) -> str:
    return views.to_text([markup], 1, width).plain.rstrip()


def tail_backslashes(s: str) -> int:
    return len(s) - len(s.rstrip("\\"))


HOSTILE = "[Ops] «[b]x[/b]» \\"
# the prototype's trap: `seg(fit(...).rstrip())` escapes AFTER the cut and the strip, so a
# trailing backslash reaches `rich.markup.escape` and paints twice; `views._literal` paints it once
_lit_tight = painted(views._literal(views.fit(HOSTILE, 40).rstrip()), 40)
_esc_tight = painted(_escape(views.fit(HOSTILE, 40).rstrip()), 40)
literal = {
    "hostile": HOSTILE,
    "painted_40": painted(literal_cell(HOSTILE, 40), 40),
    "painted_literal_stripped_40": _lit_tight,
    "painted_escape_stripped_40": _esc_tight,
    "trailing_backslashes_literal": tail_backslashes(_lit_tight),
    "trailing_backslashes_escape": tail_backslashes(_esc_tight),
    "controls_in": "Mesa\x07 de\x1b[31m ayuda\tAcme\nOps",
    "controls_painted_40": painted(literal_cell("Mesa\x07 de\x1b[31m ayuda\tAcme\nOps", 40), 40),
    "long_400_cut_40": painted(literal_cell("a" * 400, 40), 40),
}

# hostile sizes (E3-G3-12): a roadblock holding 999 follow-ups (1,000 entries, incG2's
# ENTRIES_MAX) for THREAD, and a finished project holding 500 resolved roadblocks (500 + 500
# resolution entries = 1,000) for the RETRO rows and THE LOG, READ BACK
THREAD_FOLLOW_MAX = 8
RETRO_ROWS_MAX = 20
READ_BACK_MAX = 60


def more_line(k: int) -> str:
    return f"   … +{k} more"


set_scope("project")
_hs = parts("project")[1][0]
_e4 = next(e for e in cm.entries_of(_hs.p) if e["id"] == "e4")
_h_rb = copy.deepcopy(_e4)
_h_rb["follow"] = [{"date": _e4["follow"][0]["date"], "text": f"seguimiento {i + 1}"}
                   for i in range(999)]
_hp = copy.copy(_hs.p)
_hp.extra = dict(_hs.p.extra)
_hp.extra["entries"] = [_h_rb]
_hsc = cm.Scoped(_hs.bid, _hs.bname, _hs.bcolour, _hs.board, _hp)
_thread_full = [plain(x).rstrip() for x in va._thread(app, [_hsc], 196)]
_nf = len(_h_rb["follow"])
_k = max(0, _nf - THREAD_FOLLOW_MAX)
_thread_cut = (_thread_full[:2] + ([more_line(_k)] if _k else [])
               + _thread_full[2 + _k:])
set_scope("retro")
_rs = parts("retro")[1][0]
_q2 = next(e for e in cm.entries_of(_rs.p) if cm.is_block(e))
_many = []
for i in range(500):
    b = copy.deepcopy(_q2)
    b["id"] = f"h{i + 1}"
    b["text"] = f"bloqueo {i + 1}"
    b["follow"] = []
    _many.append(b)
_rp = copy.copy(_rs.p)
_rp.extra = dict(_rs.p.extra)
_rp.extra["entries"] = _many
_rsc = cm.Scoped(_rs.bid, _rs.bname, _rs.bcolour, _rs.board, _rp)
_retro_rows_full = [block_row_plain(_rsc, e, 194, owner_w=8, retro=True) for e in _many]
_read_back_full = []
for e in sorted(_many, key=lambda e: e["date"]):
    st = cm.stage_by_id(_rp, e.get("stage"))
    _read_back_full.append(("   " + views.fit(cm.wmd(cm.pd(e["date"])), 11) + " ▲ " + e["text"]
                            + "  · " + st["name"]).rstrip())
    if e.get("resolved"):
        r = e["resolved"]
        _read_back_full.append(("   " + views.fit(cm.wmd(cm.pd(r["date"])), 11)
                                + "   ✓ " + r["text"]).rstrip())


def capped(lines: list, cap: int) -> list:
    return lines if len(lines) <= cap else lines[:cap] + [more_line(len(lines) - cap)]


caps = {
    "thread_follow_max": THREAD_FOLLOW_MAX,
    "retro_rows_max": RETRO_ROWS_MAX,
    "read_back_max": READ_BACK_MAX,
    "thread": {"entries": 1 + _nf, "followups": _nf, "lines_uncapped": len(_thread_full),
               "lines": len(_thread_cut), "more": more_line(_k), "more_at": 2,
               "first_kept": _thread_cut[3], "last_followup": _thread_cut[2 + THREAD_FOLLOW_MAX]},
    "retro": {"entries": 2 * len(_many), "roadblocks": len(_many),
              "rows_uncapped": len(_retro_rows_full),
              "rows": len(capped(_retro_rows_full, RETRO_ROWS_MAX)),
              "rows_more": capped(_retro_rows_full, RETRO_ROWS_MAX)[-1],
              "read_back_uncapped": len(_read_back_full),
              "read_back": len(capped(_read_back_full, READ_BACK_MAX)),
              "read_back_more": capped(_read_back_full, READ_BACK_MAX)[-1]},
    "fixture_unchanged": {"thread_e4": len(threads["project"]["196x62"]["sel_none"]),
                          "read_back": len(retro_log_back), "retro_rows": len(retro_blocks)},
}
set_scope("project")

# the stage move's undo entry, save failure and refusal outside the stage gantt
# (E3-G3-3, -5, -6; R-E3-2: the move writes the `Task.stage` FIELD)
stage_move["undo_entry"] = {
    "back_from_s3": {"task_id": "t-pagos", "fields": {"stage": stage_move["back_from_s3"]["from"]}},
    "from_none": {"task_id": "t-carga", "fields": {"stage": stage_move["from_none"]["forward"]["from"]}},
}
stage_move["save_failure"] = {
    "reason": str(PermissionError(13, "Permission denied")),
    "message": f"Could not save the board: {PermissionError(13, 'Permission denied')}",
}
stage_move["no_stages"] = {"message": "This task's project has no stages."}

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
    "stage_rows": stage_rows,
    "selection": selection,
    "search": search,
    "literal": literal,
    "caps": caps,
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
