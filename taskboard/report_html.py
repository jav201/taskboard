"""The one extraction behind the HTML reports (the workspace and the deck).

READ-ONLY, like `report.py`: `extract` takes loaded boards and returns plain,
JSON-able facts; nothing here saves a board. Both renderers read ONLY that
dict, so they cannot disagree on a project, a task, a status or a due word.

ONE STATUS RULE, here and nowhere else: archived > done > late (not done, due
before today) > open. The page and the deck read `status` and `due_word`; they
never re-derive them. Due words are the CLI report's own (`report._due_word`);
finished work (done, archived) is never late: it gets the plain distance (`-3d`).

UNTRUSTED TEXT. Board strings reach HTML only escaped (`esc` = `report._e`), or
through the page's `textContent`; `notes_html` is built here from escaped
pieces in constant tags, and so is the postmortem part's `html` (`section_html`,
`closed_row_html`: constant tags, every board string through `esc(_plain_line(..))`); `embed_json` makes the data unable to close its
`<script>` element. Task URLs keep only what `views.valid_url` accepts.
"""
from __future__ import annotations

import base64
import json
import os
import stat
from datetime import date, timedelta
from pathlib import Path

from . import history, models, postmortem_view as pmv
from .models import days_in_phase, parse_iso
from .people import mention_ids, split_mentions
from .report import _due_word, _e
from .views import (GRID_MONTHS, HEX, _entry_flat, _plain_line, _stage_cut, highlight_segments,
                    lane_facts, sitting, valid_url)

esc = _e
flat = _entry_flat      # the renderers' one-line rule for a board string (LLR-5738.3)

SHAPE_VERSION = 1

# Offline Project Info image embedding caps (batch 2026-12-22-batch-01, inc11D, I-11-5)
INFO_IMG_MAX_BYTES = 2 * 1024 * 1024          # 2 MiB per image
INFO_IMG_TOTAL_MAX_BYTES = 10 * 1024 * 1024   # 10 MiB cumulative raw bytes per report
_INFO_IMG_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
}


def _detect_image_mime(head: bytes, suffix: str) -> str | None:
    """Validate raster image suffix + magic header bytes (rejects SVG and spoofed files)."""
    mime = _INFO_IMG_MIME.get(suffix.lower())
    if mime is None:
        return None
    if mime == "image/png" and head.startswith(b"\x89PNG\r\n\x1a\n"):
        return mime
    if mime == "image/jpeg" and head.startswith(b"\xff\xd8\xff"):
        return mime
    if mime == "image/gif" and head.startswith((b"GIF87a", b"GIF89a")):
        return mime
    if mime == "image/webp" and len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return mime
    if mime == "image/bmp" and head.startswith(b"BM"):
        return mime
    return None


def _embed_info_image(ref: str, budget: list[int]) -> dict:
    """Embed one local raster image as a data URI within size caps; never leaks parent paths."""
    s = (ref or "").strip()
    if valid_url(s):
        name = Path(s.split("?", 1)[0]).name or "image"
        return {"name": name, "data_uri": None, "note": "remote image (offline)"}
    base_name = Path(s.replace("\\", "/")).name or "image"
    if s.startswith(("\\\\", "//")) or s.lower().startswith("file://"):
        return {"name": base_name, "data_uri": None, "note": "unsupported image format"}
    p = Path(s)
    suffix = p.suffix.lower()
    if suffix not in _INFO_IMG_MIME:
        return {"name": base_name, "data_uri": None, "note": "unsupported image format"}
    try:
        st = os.stat(p)
    except OSError:
        return {"name": base_name, "data_uri": None, "note": "missing"}
    if not stat.S_ISREG(st.st_mode):
        return {"name": base_name, "data_uri": None, "note": "missing"}
    size = st.st_size
    if size <= 0:
        return {"name": base_name, "data_uri": None, "note": "unsupported image format"}
    if size > INFO_IMG_MAX_BYTES:
        return {"name": base_name, "data_uri": None, "note": "over 2 MiB limit"}
    if size > budget[0]:
        return {"name": base_name, "data_uri": None, "note": "report 10 MiB image limit reached"}
    try:
        raw = p.read_bytes()
    except OSError:
        return {"name": base_name, "data_uri": None, "note": "unreadable"}
    if len(raw) > INFO_IMG_MAX_BYTES:
        return {"name": base_name, "data_uri": None, "note": "over 2 MiB limit"}
    if len(raw) > budget[0]:
        return {"name": base_name, "data_uri": None, "note": "report 10 MiB image limit reached"}
    mime = _detect_image_mime(raw[:16], suffix)
    if mime is None:
        return {"name": base_name, "data_uri": None, "note": "unsupported image format"}
    budget[0] -= len(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    return {"name": base_name, "data_uri": f"data:{mime};base64,{b64}", "note": None}


def _extract_project_info(p, people: dict, budget: list[int]) -> dict | None:
    """Extract Project Info dict or None when the project holds no Project Info (I-11-5)."""
    if p is None or not models.project_has_info(p):
        return None
    return {
        "notes_html": notes_html(p.notes, people),
        "notes_text": _notes_text(p.notes),
        "urls": [u for u in map(valid_url, p.urls) if u],
        "images": [_embed_info_image(ref, budget) for ref in p.images],
    }


def _hex(name: str | None) -> str:
    return HEX.get(name or "", HEX["mut"])


def _iso(value: str | None) -> str | None:
    d = parse_iso(value)
    return d.isoformat() if d else None


def notes_html(text: str, people: dict) -> str:
    """Notes as inert HTML: ==soon== / !!over!! / ++green++ tones and @mentions
    of directory people as `@Name`; every piece escaped, only constant tags."""
    if not text:
        return ""
    lines = []
    for line in text.split("\n"):
        parts = []
        for seg, tone in highlight_segments(line):
            for piece, handle in split_mentions(seg):
                if handle is not None and handle in people:
                    parts.append(f'<span class="hl-{tone} mention">@{esc(people[handle].name)}</span>')
                else:
                    parts.append(f'<span class="hl-{tone}">{esc(piece)}</span>')
        lines.append("".join(parts))
    return "<br>".join(lines)


def _notes_text(text: str) -> str:
    return "\n".join("".join(seg for seg, _ in highlight_segments(line))
                     for line in (text or "").split("\n"))


def embed_json(d: dict) -> str:
    """JSON safe inside `<script type="application/json">`: no `<`, `>` or `&`."""
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def _status(board, t, today: date) -> str:
    if t.archived:
        return "archived"
    if board.is_done(t):
        return "done"
    due = parse_iso(t.due_date)
    if due is not None and due < today:
        return "late"
    return "open"


def _chains(tasks: list[dict]) -> None:
    kids: dict[str, list[str]] = {}
    for t in tasks:
        for d in t["deps"]:
            kids.setdefault(d, []).append(t["key"])
    for t in tasks:
        chain, seen, stack = [], {t["key"]}, [t["key"]]
        while stack:
            for kid in kids.get(stack.pop(), []):
                if kid not in seen:
                    seen.add(kid)
                    chain.append(kid)
                    stack.append(kid)
        t["chain"] = chain


def extract(boards: list, people: dict, marks: dict, today: date,
            project: str | None = None, postmortem: bool = True) -> dict:
    """`boards`: `(registry id | None, name, colour, Board)` per loaded board.
    `project`: None for every project, or one project KEY (`<board key>:<id>`).
    `postmortem`: False builds no postmortem part and reads no history (E3-R3-14)."""
    out_boards, out_projects, out_tasks = [], [], []
    img_budget = [INFO_IMG_TOTAL_MAX_BYTES]
    for pos, (bid, bname, bcolour, board) in enumerate(boards):
        bkey = bid if bid is not None else f"#{pos}"
        rows = []
        for p in board.projects:
            rows.append((f"{bkey}:{p.id}", p, [t for t in board.tasks if t.project_id == p.id]))
        inbox = [t for t in board.tasks if board.project_by_id(t.project_id) is None]
        if inbox:
            rows.append((f"{bkey}:inbox", None, inbox))
        rows = [r for r in rows if project is None or r[0] == project]
        if not rows and project is not None:
            continue
        out_boards.append({"key": bkey, "name": bname, "colour": _hex(bcolour)})
        in_scope = {t.id for _, _, ts in rows for t in ts}
        for pkey, p, ts in rows:
            if p is None:
                lane = lane_facts(board, today, "Inbox", "dim", "on_track", None, ts)
            else:
                lane = lane_facts(board, today, p.name, p.color, p.status, p.due_date, ts,
                                  start_date=p.start_date)
            out_projects.append({
                "key": pkey, "board": bkey, "id": p.id if p else None,
                "name": lane.name, "colour": _hex(lane.hue),
                "archived": bool(p and p.archived), "status": lane.status,
                "momentum": sitting(lane, today) or "nothing open",
                "open": len(lane.open), "late": len(lane.late),
                "done": sum(1 for t in ts if not t.archived and board.is_done(t)),
                "worst": lane.worst or None, "high": lane.high,
                "due": _iso(p.due_date) if p else None,
                "due_word": _due_word(lane.due_in, lane.closed),
                "phases": list(board.phases),
                "info": _extract_project_info(p, people, img_budget),
            })
            for t in ts:
                due = parse_iso(t.due_date)
                due_in = (due - today).days if due else None
                mark = t.mark if t.milestone and t.mark in marks else None
                status = _status(board, t, today)
                out_tasks.append({
                    "key": f"{bkey}:{t.id}", "project": pkey, "board": bkey,
                    "title": t.title, "phase": t.phase, "priority": t.priority,
                    "start": _iso(t.start_date), "due": due.isoformat() if due else None,
                    "due_in": due_in, "age": days_in_phase(t, today),
                    "done": board.is_done(t), "archived": t.archived,
                    "status": status, "blocked": t.blocked,
                    "milestone": t.milestone, "mark": mark,
                    "mentions": [h for h in mention_ids(t.notes) if h in people],
                    "deps": [f"{bkey}:{d}" for d in t.depends_on if d in in_scope],
                    "chain": [],
                    "due_word": _due_word(due_in, closed=status in ("done", "archived")),
                    "notes_html": notes_html(t.notes, people),
                    "notes_text": _notes_text(t.notes),
                    "urls": [u for u in map(valid_url, t.urls) if u],
                })
    if project is not None and not out_projects:
        raise ValueError(f"no project with the key {project!r} on the given boards")
    _chains(out_tasks)
    mentioned = {h for t in out_tasks for h in t["mentions"]}
    used = {t["mark"] for t in out_tasks if t["mark"]}
    return {
        "v": SHAPE_VERSION,
        "meta": {"generated": today.isoformat(), "today": today.isoformat(),
                 "scope": {"kind": "all" if project is None else "project",
                           "project": project,
                           "boards": [b["name"] for b in out_boards]},
                 "view": None},
        "boards": out_boards,
        "projects": out_projects,
        "tasks": out_tasks,
        "people": [{"id": h, "name": p.name, "role": p.role}
                   for h, p in people.items() if h in mentioned],
        "marks": [{"key": k, "name": m.name, "shape": m.shape, "colour": _hex(m.colour)}
                  for k, m in marks.items() if k in used],
        "postmortem": postmortem_part(boards, today, project) if postmortem else None,
    }


# ---- the postmortem part (LLR-5984, LLR-5985, LLR-5986) --------------------------------------
CLOSED = ("completed", "cancelled")
CHART_CAP = 50                      # roadblock rows the chart draws; the tables hold every one
REPORT_COPY = {
    "report_h2_closed": "Postmortem · {name} · {status} {day}, {year}",
    "report_h2_closed_last": "Postmortem · {name} · {status} — last activity {day}, {year}",
    "report_h2_closed_unknown": "Postmortem · {name} · {status} — closing day unknown",
    "report_h2_open": "Postmortem · {name} · open — numbers to {day}",
    "report_sub": "Plan = {plan}. Working days on the board's calendar ({codes}). Every number "
                  "comes from the board and its history.",
    "closed_h2": "Closed projects",
    "closed_head": ["project", "board", "closed", "plan → actual", "Δ wd", "roadblocks",
                    "wd without follow-up", "dates moved later"],
    "closed_cell_last": "last activity {day}",
    "closed_cell_unknown": "unknown",
    "stage_head": ["stage", "plan", "actual", "plan wd", "actual wd", "Δ", "start",
                   "roadblocks", "slips", "added"],
    "rb_head": ["roadblock", "stage", "owner", "opened", "resolved", "wd open",
                "without follow-up", "follow-ups"],
    "slip_head": ["item", "what", "dates", "slips", "+wd"],
    "added_head": ["task", "stage", "added", "how"],
    "tiles": ["past the plan · {p} → {a}", "roadblocks · {open} wd open", "without follow-up",
              "dates moved later", "tasks added after the start", "median lead time"],
    "tile_not_started": ["not started", "plan {p} wd"],
}
_TONE_VAR = {"over": "var(--over)", "soon": "var(--soon)", "done": "var(--green)",
             "bright": "var(--ink)", "hd": "var(--mut)"}


def _t(value) -> str:
    """A board string as inert text: its plain line first, then escaped."""
    return esc(_plain_line(value))


def _cell(v, right: bool) -> str:
    text, cls = v if isinstance(v, tuple) else (v, "")
    cls = " ".join(c for c in (cls, "r" if right else "") if c)
    return f'<td class="{cls}">{_t(text)}</td>' if cls else f"<td>{_t(text)}</td>"


def _table(head: list, rows: list, right=()) -> str:
    th = "".join(f'<th class="r">{_t(h)}</th>' if i in right else f"<th>{_t(h)}</th>"
                 for i, h in enumerate(head))
    body = "".join("<tr>" + "".join(_cell(v, i in right) for i, v in enumerate(r)) + "</tr>"
                   for r in rows)
    return (f'<div class="tbl-wrap"><table class="pm-table"><thead><tr>{th}</tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def _notes(notes) -> str:
    return "".join(f'<p class="pm-missing">{_t(n)}</p>' for n in notes)


def _failed(exc: Exception) -> str:
    return pmv.COPY["refuse_failed"].format(reason=type(exc).__name__)


def h2_text(pm) -> str:
    c = REPORT_COPY
    if not pm.closed:
        return c["report_h2_open"].format(name=_plain_line(pm.name),
                                          day=pmv.day_label(pm.end))
    key = {"closed": "report_h2_closed", "last activity": "report_h2_closed_last"}.get(
        pm.end_basis, "report_h2_closed_unknown")
    return c[key].format(name=_plain_line(pm.name), status=pm.status,
                         day=pmv.day_label(pm.end), year=pm.end.year)


def _tiles(pm) -> str:
    s, c = pm.summary, REPORT_COPY
    unknown = pmv.COPY["unknown"]
    if pmv.not_started(pm):
        first = (c["tile_not_started"][0],
                 c["tile_not_started"][1].format(p=pmv.num(s.planned_days)), "")
    else:
        tone = "" if s.delta is None else ("soon" if s.delta > 0 else "green")
        first = (f"{pmv.sgn(s.delta)} wd" if s.delta is not None else unknown,
                 c["tiles"][0].format(p=pmv.num(s.planned_days), a=pmv.num(s.actual_days)), tone)
    tiles = [first,
             (str(s.roadblocks), c["tiles"][1].format(open=s.days_open), "over"),
             (f"{s.days_silent} wd", c["tiles"][2], "over"),
             (str(s.slips), c["tiles"][3], "soon"),
             (f"{s.unforeseen}/{s.tasks}", c["tiles"][4], "accent"),
             (f"{s.lead_median:g} wd" if s.lead_median is not None else unknown,
              c["tiles"][5], "")]
    return '<div class="tiles">' + "".join(
        f'<div class="tile"><div class="n{" pm-" + tone if tone else ""}">{_t(n)}</div>'
        f'<div class="k">{_t(k)}</div></div>' for n, k, tone in tiles) + "</div>"


def _chart_svg(pm, hue: str, today: date) -> str:
    """Plan against actual on one day scale (R3a's `axis_span`, no calendar of its own): the plan
    as a dashed outline, the actual in the project's colour up to R2's `size_end` and in `--soon`
    from the day after it; the roadblocks below on the same days, at most `CHART_CAP`."""
    lo, hi, _clipped = pmv.axis_span(pm)
    one = timedelta(days=1)
    W, X0, X1, RH = 1120, 330, 1080, 22
    px = (X1 - X0) / ((hi - lo).days + 1)

    def x(d) -> float:
        return X0 + max(0, min((d - lo).days, (hi - lo).days + 1)) * px

    rbs = pm.roadblocks.rows[:CHART_CAP]
    rows = 1 + len(pm.stages.rows) + 1 + len(rbs)
    H = 46 + rows * RH + 10
    out = [f'<svg class="pm-gantt" viewBox="0 0 {W} {H}" width="100%" role="img" '
           f'aria-label="plan against actual per stage, and the roadblocks">']
    d = lo
    while d <= hi:
        if d.weekday() == 0:
            out.append(f'<line x1="{x(d):.1f}" y1="34" x2="{x(d):.1f}" y2="{H - 6}" '
                       f'style="stroke:var(--line)" stroke-width="1"/>'
                       f'<text x="{x(d) + 2:.1f}" y="30" class="pm-tick">{d.day}</text>')
        if d.day == 1 or d == lo:
            out.append(f'<text x="{x(d) + 2:.1f}" y="14" class="pm-month">'
                       f"{GRID_MONTHS[d.month - 1]}</text>")
        d += one
    if lo <= today <= hi:
        tx = x(today) + px / 2
        out.append(f'<line x1="{tx:.1f}" y1="18" x2="{tx:.1f}" y2="{H - 6}" '
                   f'style="stroke:var(--accent)" stroke-dasharray="3 3"/>'
                   f'<text x="{tx - 3:.1f}" y="14" text-anchor="end" class="pm-today">today</text>')
    y = 46

    def label(text, chip, cls="", chip_cls=""):
        return (f'<text x="8" y="{y + 15}" class="pm-lbl {cls}">{_t(text)}</text>'
                f'<text x="{X0 - 10}" y="{y + 15}" text-anchor="end" class="pm-chip {chip_cls}">'
                f"{_t(chip)}</text>")

    s = pm.summary
    out.append(label(pm.name, f"{pmv.num(s.planned_days)} → {pmv.num(s.actual_days)} wd", "pm-b"))
    if s.planned_start and s.planned_end:
        out.append(f'<rect x="{x(s.planned_start):.1f}" y="{y + 6}" '
                   f'width="{x(s.planned_end) + px - x(s.planned_start):.1f}" height="9" rx="2" '
                   f'fill="none" style="stroke:var(--mut)" stroke-dasharray="4 3"/>')
    if pm.start and pm.start <= pm.end:
        out.append(f'<rect x="{x(pm.start):.1f}" y="{y + 8}" '
                   f'width="{x(pm.end) + px - x(pm.start):.1f}" height="5" rx="2" fill="{hue}"/>')
    y += RH
    for r in pm.stages.rows:
        over = r.delta
        chip = (f"{pmv.num(r.planned_days)} → {r.actual_days} wd" + (f"  {over:+d}" if over else "  =")
                if r.actual_days is not None else f"{pmv.num(r.planned_days)} wd")
        out.append(label(r.name, chip, "", "pm-soon" if over and over > 0 else ""))
        if r.planned_start and r.planned_end:
            out.append(f'<rect x="{x(r.planned_start):.1f}" y="{y + 4}" '
                       f'width="{x(r.planned_end) + px - x(r.planned_start):.1f}" height="14" '
                       f'rx="2" fill="none" style="stroke:var(--mut)" stroke-dasharray="4 3"/>')
        if r.start:
            stop = r.closed or pm.end
            if stop >= r.start:
                size_end = r.size_end
                mid = min(size_end, stop) if size_end else stop
                out.append(f'<rect x="{x(r.start):.1f}" y="{y + 6}" '
                           f'width="{x(mid) + px - x(r.start):.1f}" height="10" rx="2" '
                           f'fill="{hue}"/>')
                if size_end and stop > size_end:
                    out.append(f'<rect x="{x(size_end + one):.1f}" y="{y + 6}" '
                               f'width="{x(stop) + px - x(size_end + one):.1f}" height="10" '
                               f'rx="2" style="fill:var(--soon)"/>')
        y += RH
    out.append(f'<text x="8" y="{y + 15}" class="pm-lbl pm-b">Roadblocks</text>')
    y += RH
    for r in rbs:
        out.append(label(_stage_cut(r.text, 30),
                         f"{r.days_open} wd · {_stage_cut(pmv.owner_label(r.owner), 14)}",
                         "", "pm-over" if r.days_silent else ""))
        stop = r.resolved or pm.end
        cy = y + 11
        out.append(f'<line x1="{x(r.opened) + px / 2:.1f}" y1="{cy}" '
                   f'x2="{x(stop) + px / 2:.1f}" y2="{cy}" style="stroke:var(--over)" '
                   f'stroke-width="2"/>')
        for sp in r.silent:
            out.append(f'<line x1="{x(sp.start):.1f}" y1="{cy}" x2="{x(sp.end) + px:.1f}" '
                       f'y2="{cy}" style="stroke:var(--over)" stroke-width="5" '
                       f'stroke-dasharray="2 2"/>')
        for f in r.followups:
            out.append(f'<circle cx="{x(f) + px / 2:.1f}" cy="{cy}" r="3.5" '
                       f'style="fill:var(--ink)"/>')
        ox = x(r.opened) + px / 2
        out.append(f'<path d="M{ox - 5:.1f},{cy + 5} L{ox:.1f},{cy - 6} L{ox + 5:.1f},{cy + 5} Z" '
                   f'style="fill:var(--over)"/>')
        if r.resolved:
            out.append(f'<text x="{x(r.resolved) + px / 2 - 5:.1f}" y="{cy + 5}" '
                       f'class="pm-ok">✓</text>')
        y += RH
    out.append("</svg>")
    return "".join(out)


def _weeks_svg(ew) -> str:
    """The entries per week: a row per kind, a column per week, the height the week's count."""
    if not ew.weeks or not ew.kinds:
        return ""
    weeks = len(ew.weeks)
    top = max((n for w in ew.weeks for n in w.counts), default=1) or 1
    W, X0, RH = 560, 110, 26
    cw = (W - X0 - 10) / weeks
    H = len(ew.kinds) * RH + 22
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:{W}px" role="img" '
           f'aria-label="entries by kind per week">']
    for i, kind in enumerate(ew.kinds):
        y = i * RH
        tone = _TONE_VAR.get(pmv.KIND_TONE.get(kind, "hd"), "var(--mut)")
        out.append(f'<text x="0" y="{y + 17}" class="pm-lbl">'
                   f"{_t(pmv.KIND_LABEL.get(kind, kind))} · {ew.totals[i]}</text>")
        for j, w in enumerate(ew.weeks):
            n = w.counts[i]
            if n:
                h = max(3, 20 * n / top)
                out.append(f'<rect x="{X0 + j * cw:.1f}" y="{y + 22 - h:.1f}" '
                           f'width="{max(1, cw - 3):.1f}" height="{h:.1f}" rx="1" '
                           f'style="fill:{tone}"/>')
            else:
                out.append(f'<rect x="{X0 + j * cw:.1f}" y="{y + 21}" width="{max(1, cw - 3):.1f}" '
                           f'height="1" style="fill:var(--line)"/>')
    for j, w in enumerate(ew.weeks):
        if j % 2 == 0:
            out.append(f'<text x="{X0 + j * cw:.1f}" y="{H - 2}" class="pm-tick">'
                       f"{pmv.mon_d(w.monday)}</text>")
    out.append("</svg>")
    return "".join(out)


def _bar(name: str, track: str, value: str, name_cls: str = "") -> str:
    return (f'<div class="pm-bar"><span class="pm-bn {name_cls}">{_t(name)}</span>'
            f'<span class="pm-bt">{track}</span><span class="pm-bv">{_t(value)}</span></div>')


def _fill(left: float, width: float, bg: str) -> str:
    return f'<span class="pm-f" style="left:{left:.0f}%;width:{width:.0f}%;background:{bg}"></span>'


def section_html(pm, board, hue: str, today: date, codes: str) -> str:
    """The project's section, inner HTML from its `<h2>`: constant tags, every board string
    escaped; the numbers are R2's, the names and tallies R3a's (`postmortem_view`)."""
    c = REPORT_COPY
    names = pmv.stage_names(board, pm.project_id)
    rb_by, slip_by, add_by = pmv.per_stage(pm, board)
    unknown = pmv.COPY["unknown"]
    mon_d = pmv.mon_d
    out = [f"<h2>{_t(h2_text(pm))}</h2>",
           f'<p class="pm-sub">{_t(c["report_sub"].format(plan=pmv.baseline(pm), codes=codes))}</p>',
           _tiles(pm),
           "<h3>Plan against actual, per stage — and the roadblocks on the same days</h3>",
           _notes(pm.stages.notes), _chart_svg(pm, hue, today),
           '<div class="pm-key"><span>plan: dashed outline, as kept</span>'
           f'<span><span class="pm-sw" style="background:{hue}"></span>actual, within its '
           'planned size</span><span><span class="pm-sw" style="background:var(--soon)"></span>'
           'past it</span><span><span class="pm-sw" style="background:var(--over)"></span>'
           'roadblock open</span><span>dashed red: no follow-up past the promised day</span>'
           "<span>● follow-up · ✓ resolved</span></div>"]
    stage_rows = []
    for r in pm.stages.rows:
        shift = r.start_shift
        stage_rows.append([
            r.name,
            f"{mon_d(r.planned_start)} – {mon_d(r.planned_end)}"
            if r.planned_start and r.planned_end else unknown,
            (f"{mon_d(r.start)} – {mon_d(r.closed)}" if r.start and r.closed else
             (f"{mon_d(r.start)} – open" if r.start else unknown)),
            pmv.num(r.planned_days), pmv.num(r.actual_days),
            ((f"{r.delta:+d}" if r.delta else "=", "soon" if r.delta and r.delta > 0 else "ok")
             if r.delta is not None else unknown),
            ((f"{shift} wd late", "soon") if shift and shift > 0 else
             ("on time", "mut") if shift is not None else unknown),
            rb_by.get(r.stage_id, 0), slip_by.get(r.stage_id, 0), add_by.get(r.stage_id, 0)])
    out.append(_table(c["stage_head"], stage_rows, {3, 4, 5, 7, 8, 9}))
    # owners and entries per week
    out.append('<div class="pm-cols"><div><h3>Roadblocks by owner</h3>')
    owners = pm.roadblocks.owners
    top = max((o.days_open for o in owners), default=1) or 1
    for o in owners:
        track = (_fill(0, 100 * o.days_open / top, "var(--over)")
                 + _fill(100 * (o.days_open - o.days_silent) / top,
                         100 * o.days_silent / top,
                         "repeating-linear-gradient(90deg,var(--over) 0 3px,transparent 3px 6px)"))
        out.append(_bar(o.label, track,
                        f"{o.count} · {o.days_open} wd open · {o.days_silent} silent",
                        "pm-soon" if o.owner is None else ""))
    out.append("</div><div><h3>Entries by kind, per week</h3>")
    out.append(_notes(pm.entries.notes) + _weeks_svg(pm.entries) + "</div></div>")
    out.append("<h3>Roadblocks</h3>" + _notes(pm.roadblocks.notes))
    out.append(_table(c["rb_head"], [
        [r.text, names.get(r.stage_id, unknown), (pmv.owner_label(r.owner), "soon" if not r.owner else ""),
         mon_d(r.opened), mon_d(r.resolved) if r.resolved else "open", r.days_open,
         (r.days_silent, "over" if r.days_silent else "mut"), len(r.followups)]
        for r in pm.roadblocks.rows], {5, 6, 7}))
    # slips and added tasks
    proj = next((r for r in pm.slips.rows if r.scope == "project"), None)
    slips_h = "Date slips" + (pmv.COPY["slips_project"].format(n=proj.slips, d=proj.days)
                              if proj else "")
    out.append(f'<div class="pm-cols"><div><h3>{_t(slips_h)}</h3>{_notes(pm.slips.notes)}')
    out.append(_table(c["slip_head"], [
        [pmv.slip_name(r.scope, r.title), pmv.SCOPE_WORDS.get(r.scope, r.scope),
         " → ".join(mon_d(v) for v in r.values), r.slips, (f"+{r.days}", "soon")]
        for r in pm.slips.rows], {3, 4}))
    u = pm.unforeseen
    out.append(f"</div><div><h3>Added after the start · {pm.summary.unforeseen} of "
               f"{pm.summary.tasks} tasks</h3>{_notes(u.notes)}")
    out.append(_table(c["added_head"], [
        [a.title if a.title is not None else pmv.COPY["deleted"],
         names.get(pmv.task_stage(board, a.task_id), unknown), mon_d(a.added), a.source]
        for a in u.rows]))
    # phases
    out.append("<h3>Phase lead times (median · p90, working days)</h3>" + _notes(pm.phases.notes))
    lead = pm.phases.lead if pm.phases.lead and pm.phases.lead.count else None
    allp = list(pm.phases.rows) + ([lead] if lead else [])
    # R3a's rule (LLR-5980.2), by position, never by a phase's name (E5-B9-6): the scale is
    # the largest p90 of every row but the first, the note sits on the board's first phase
    rest = allp[1:] or allp
    top = max(((p.p90 if p.p90 is not None else (p.max or 0)) for p in rest), default=1) or 1
    phases = list(getattr(board, "phases", ()) or ())
    for p in allp:
        is_lead = p is lead
        med = p.median if p.median is not None else 0
        p90 = p.p90 if p.p90 is not None else 0
        track = (_fill(0, min(100, 100 * p90 / top), "var(--line)")
                 + _fill(0, min(100, 100 * med / top), "var(--accent)" if is_lead else "var(--mut)"))
        text = (f"{pmv.num(p.median):g} · p90 {pmv.num(p.p90)}" if isinstance(p.median, (int, float))
                else f"{unknown} · p90 {pmv.num(p.p90)}")
        out.append(_bar("lead time" if is_lead else p.phase, track, text,
                        "pm-accent" if is_lead else ""))
    if phases and pm.phases.rows and pm.phases.rows[0].phase == phases[0]:
        out.append(f'<p class="pm-sub">{_t(phases[0])}: the tasks the plan made wait there for '
                   'their stage.</p>')
    out.append("</div></div>")
    return "".join(out)


def _closed_cell(pm) -> str:
    if pm.end_basis == "closed":
        return pmv.mon_d(pm.end)
    if pm.end_basis == "last activity":
        return REPORT_COPY["closed_cell_last"].format(day=pmv.mon_d(pm.end))
    return REPORT_COPY["closed_cell_unknown"]


def closed_row_html(pm, board_name: str) -> str:
    """One `<tr>` of the «Closed projects» table: names and numbers from the summary, no task
    text (R-E3-B9-18)."""
    s = pm.summary
    cells = [pm.name, board_name, _closed_cell(pm),
             f"{pmv.num(s.planned_days)} → {pmv.num(s.actual_days)}", pmv.sgn(s.delta),
             f"{s.roadblocks} · {s.days_open} wd open", s.days_silent, s.slips]
    return "<tr>" + "".join(_cell(v, i >= 3) for i, v in enumerate(cells)) + "</tr>"


def _failed_row(exc: Exception) -> str:
    return f'<tr><td colspan="8">{_t(_failed(exc))}</td></tr>'


def postmortem_part(boards: list, today: date, project: str | None):
    """The extraction's `postmortem` value: one project's section, or the closed projects' rows.
    Each board's history is read once; a project that fails gives its own paragraph."""
    scoped = []                                      # (board key, board name, board, [projects])
    for pos, (bid, bname, _bc, board) in enumerate(boards):
        bkey = bid if bid is not None else f"#{pos}"
        projs = [p for p in board.projects
                 if models.project_stages(p)
                 and (project is None and p.status in CLOSED or project == f"{bkey}:{p.id}")]
        if projs:
            scoped.append((bkey, bname, board, projs))
    if not scoped:
        return None
    pending = []                                     # (sort key, project key, html)
    for bpos, (bkey, bname, board, projs) in enumerate(scoped):
        records, _skipped = history.read(board.path, every_kind=True)
        records = list(records) if records else []
        cal = models.board_calendar(board)
        codes = ", ".join(models.staged_calendar(board)[0])
        for ppos, p in enumerate(projs):
            key = f"{bkey}:{p.id}"
            hue = HEX[p.color if p.color in HEX else "violet"]
            try:
                pm = pmv.compile_postmortem(board, records, p.id, cal, today)
                if project is None:
                    html, order = closed_row_html(pm, bname), pm.end.toordinal()
                else:
                    html, order = section_html(pm, board, hue, today, codes), 0
            except Exception as exc:                 # E3-R3-15: one project's failure is its own
                html = _failed_row(exc) if project is None else \
                    f'<p class="pm-missing">{_t(_failed(exc))}</p>'
                order = 0
            pending.append((-order, bpos, ppos, key, html))
    if project is not None:
        return {"kind": "project", "project": pending[0][3], "html": pending[0][4]}
    pending.sort(key=lambda r: r[:3])
    return {"kind": "closed", "rows": [{"project": k, "html": h} for _o, _b, _p, k, h in pending]}


def slug(name: str) -> str:
    """The CLI report's slug rule (`report.report_path`), pinned by TC-3123."""
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in name).strip("-")[:40]


def report_name(kind: str, today: date, board_slug: str | None = None,
                project_slug: str | None = None) -> str:
    if kind not in ("workspace", "deck"):
        raise ValueError(f"unknown report kind: {kind}")
    if project_slug is None:
        return f"{kind}-{today.isoformat()}.html"
    return f"{kind}-{board_slug}-{project_slug}-{today.isoformat()}.html"


def _scope_slugs(d: dict) -> tuple[str | None, str | None]:
    key = d["meta"]["scope"]["project"]
    if key is None:
        return None, None
    proj = next((p for p in d["projects"] if p["key"] == key), None)
    if proj is None:
        raise ValueError(f"no project with the key {key!r} in the dict")
    board = next(b for b in d["boards"] if b["key"] == proj["board"])
    return slug(board["name"]), slug(proj["name"])


def write_reports(d: dict, kinds: tuple[str, ...], folder: Path, today: date) -> list[Path]:
    """Render each kind from the dict and write it into `folder` (a same-day
    file is overwritten). Every kind is checked, rendered and encoded before the folder or any
    file is touched, so a bad kind, or a page UTF-8 cannot encode (a lone surrogate the board
    loader kept: `UnicodeEncodeError`, E5-B9-10), writes nothing. The renderers are imported
    here, not at module level: they import this module."""
    bad = [k for k in kinds if k not in ("workspace", "deck")]
    if bad:
        raise ValueError(f"unknown report kind: {bad[0]}")
    board_slug, project_slug = _scope_slugs(d)
    folder = Path(folder)
    pages = []
    for kind in kinds:
        if kind == "workspace":
            from . import report_workspace as renderer
        else:
            from . import report_deck as renderer
        text = renderer.render(d)
        text.encode("utf-8")            # raises before any file is opened
        pages.append((folder / report_name(kind, today, board_slug, project_slug), text))
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for path, text in pages:
        path.write_text(text, encoding="utf-8")
        out.append(path)
    return out
