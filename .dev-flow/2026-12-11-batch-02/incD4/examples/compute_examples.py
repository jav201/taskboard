"""Compute the examples quoted in incD4/01-requirements.md (US-5504, R-E1-16..18).

Nothing here is retyped by hand in the requirements: the ages, the `recent`
rows, the rule widths, the header lines and the pad's highlight rows are all
computed here and written to `examples.json`.

The two rules mirrored from the design (the approved round-2 prototype,
`prototypes/capture_pad/v2_pad.py`):

- `age_label` — `v2_pad.py:60-76`: under 60 s `just now`; then `N min` with
  `round(secs / 60)`, `N h` with `round(secs / 3600)`, and `1 day` / `N days`
  with `round(secs / 86400)`. Python's `round` is round-half-to-even, so 150 s
  is `2 min` and 36 h is `2 days`.
- `recent_rows` — `v2_pad.py:306-341`: the store's `dumped` list is in append
  order (oldest first, `inbox.py:629`), so the rows are the pruned list
  reversed, newest first, at most five; an unknown project id stands in for the
  project's name.

The pad's highlight rows follow R-E1-17 and `v2_pad.py:105-131`: each note's
first non-blank, non-image line is its title; a `wait` line of another row is a
wait row; URLs on any other line are the underlined tokens. R-E1-47 adds the pen
on a first line: the line is bold and keeps the pen's hue, and the bright tone is
used only when no pen is on it, so the pen map is taken from the shipped
`ink_highlights` and the title span is `pad.title_bold` (bold only) before it.
The note split is the shipped `inbox.note_parts`, the image-line test the shipped
`inbox.image_name`, the divider test the shipped `inbox.is_divider`, the pen
tokeniser the shipped `ink_highlights`, and the keep window the shipped
`inbox.prune_dumped` — imported, never copied.

TODAY is the frozen 2026-12-11 (a Friday); NOW is 09:30 that morning. The
process sets HOME to a fresh temporary folder before it imports `taskboard`
(never the operator's home).
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

# 1. the repo root (this file is .dev-flow/<batch>/incD4/examples/…)
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
# 2. never the operator's home, before any taskboard import
os.environ["HOME"] = tempfile.mkdtemp(prefix="incd4-examples-home-")
os.environ.pop("XDG_CONFIG_HOME", None)

from taskboard.inbox import (KEEP_SECONDS, image_name, is_divider,  # noqa: E402
                             note_parts, prune_dumped)
from taskboard.modals import INK_MAX_LINE, _byte_offsets, ink_highlights  # noqa: E402
from taskboard.views import HEX  # noqa: E402
from rich.text import Text  # noqa: E402

TODAY = datetime(2026, 12, 11)          # a Friday
NOW = TODAY.replace(hour=9, minute=30)


# ---- the age ladder (v2_pad.py:60-76) ---------------------------------------
def age_label(at: str, now: datetime = NOW) -> str:
    then = datetime.fromisoformat(at)
    secs = (now - then).total_seconds()
    if secs < 60:
        return "just now"
    mins = round(secs / 60)
    if mins < 60:
        return f"{mins} min"
    hours = round(secs / 3600)
    if hours < 24:
        return f"{hours} h"
    days = round(secs / 86400)
    return f"{days} day" if days == 1 else f"{days} days"


def stamp(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


# ---- the recent rows (v2_pad.py:306-341) ------------------------------------
PROJECTS = {          # id -> (name, colour), the projects on the readable boards
    "p-portal": ("Portal cliente", "blue"),
    "p-ingest": ("Ingest de datos", "indigo"),
    "p-huerta": ("Huerta", "green"),
    "p-coche": ("Coche", "fuchsia"),
    "p-reforma": ("Reforma", "pink"),
}

# the store's `dumped`, in its append order (oldest first); the last one is the
# newest filing. Offsets are seconds before NOW.
RECORDS = [
    (691200, "Leer el libro", "p-gone"),        # 8 days: past the keep window
    (518400, "Pintar las paredes", "p-reforma"),  # 6 days: kept, not in the five
    (432000, "Documentar la API", "p-gone"),    # 5 days: unknown project id
    (345600, "Llamar a la abuela", "p-ingest"),  # 4 days
    (172800, "Regar los tomates", "p-huerta"),  # 2 days
    (86400, "Cambiar ruedas", "p-coche"),       # 1 day
    (180, "Arreglar el login", "p-portal"),     # 3 min: the newest filing
]


def entries_of(recs, prefix="t"):
    return [{"at": stamp(NOW - timedelta(seconds=off)), "text": title,
             "task": f"{prefix}-{k}", "title": title, "board": "/b/board.json",
             "project": pid, "new_project": False, "images": []}
            for k, (off, title, pid) in enumerate(recs)]


def entries():
    return entries_of(RECORDS)


def recent_rows(rows_entries, projects, now=NOW, n=5):
    out = []
    for e in reversed(prune_dumped(rows_entries, now)):
        name, colour = projects.get(e["project"], (e["project"], "violet"))
        out.append({"title": e["title"], "project": name, "colour": colour,
                    "age": age_label(e["at"], now)})
        if len(out) == n:
            break
    return out


# ---- the header (v2_pad.py:252-264 + LLR-4403.20's suffix) -------------------
def header(notes, to_file, waiting, loose, unread=0):
    line = (f"CAPTURE  {notes} note{'' if notes == 1 else 's'} · "
            f"{to_file} to file · {waiting} waiting · {loose} loose")
    if unread:
        line += f" · {unread} board{'' if unread == 1 else 's'} not read"
    return line


# ---- the pad's rows (R-E1-17, v2_pad.py:105-131) -----------------------------
URL_RE = re.compile(r"https?://[^\s\"'<>`\[\]()]+")


def is_wait(line: str) -> bool:
    """R-E1-11: a line starting `wait` then a space or a colon, case ignored."""
    s = line.strip().lower()
    return s in ("wait", "wait:") or s.startswith("wait ") or s.startswith("wait:")


def pad_rows(lines):
    text = "\n".join(lines)
    titles, waits, urls = set(), set(), {}
    for part in note_parts(text):
        if not part.is_note:
            continue
        for i in range(part.start, part.end + 1):
            if lines[i].strip() and image_name(lines[i]) is None:
                titles.add(i)
                break
    for row, line in enumerate(lines):
        if row in titles:
            continue
        if is_wait(line):
            waits.add(row)
            continue
        spans = [[m.start(), m.end()] for m in URL_RE.finditer(line)
                 if len(m.group(0)) <= 2000]
        if spans:
            urls[str(row)] = spans
    return {"lines": lines, "titles": sorted(titles), "waits": sorted(waits),
            "urls": urls}


def pad_spans(lines):
    """R-E1-17/R-E1-47: the pad's spans per row, in the order the pad applies
    them — a title row `pad.title`, or `pad.title_bold` (bold only) before its
    pen spans when a pen colour is on the first line (R-E1-47); a wait row
    `pad.wait` (the wait tone wins over a URL on the same line); a URL `pad.url`;
    a divider row and a line over `INK_MAX_LINE` no span. Offsets are the map's
    UTF-8 bytes; every row quoted in the requirements is ASCII, so cells equal
    bytes."""
    rows = pad_rows(lines)
    pen = ink_highlights(lines)
    out = {}
    for row, line in enumerate(lines):
        if len(line) > INK_MAX_LINE or is_divider(line):
            continue
        spans = []
        if row in rows["titles"]:
            if pen.get(row):
                spans.append([0, len(line), "pad.title_bold"])
                spans.extend([a, b, name] for a, b, name in pen[row])
            else:
                spans.append([0, len(line), "pad.title"])
        elif row in rows["waits"]:
            spans.append([0, len(line), "pad.wait"])
        else:
            off = _byte_offsets(line)
            for a, b in rows["urls"].get(str(row), []):
                spans.append([off[a], off[b], "pad.url"])
        if spans:
            out[row] = spans
    return out


PAD = [
    "Arreglar el login",
    "ver https://portal.example.com/login hoy",
    "____",
    "wait @maria",
    "sin fecha",
    "____",
    "Confirmar el presupuesto",
    "wait @maria https://hint.example/w",
    "____",
    "https://api.example.com/docs",
    "revisar",
]

# a note whose first line holds a pen colour (R-E1-47): the line is bold and
# keeps the pen's hue, and no cell of it takes the bright tone
PAD_PEN = [
    "::b:: Arreglar el login",
    "el botón no responde",
    "____",
    "Comprar pan",
]

o = {
    "today": TODAY.date().isoformat(),
    "today_weekday": TODAY.strftime("%A"),
    "now": stamp(NOW),
    "keep_seconds": KEEP_SECONDS,
    "tones": {k: HEX[k] for k in
              ("bright", "dim", "mut", "ink", "hd", "accent", "soon", "sky",
               "done", "violet", "blue", "green", "fuchsia", "indigo", "pink",
               "amber")},
}

# 1. the ages: boundaries and the four words (LLR-5533.1–.5)
OFFSETS = [("now_30s", 30), ("one_min_60s", 60), ("ninety_s_90s", 90),
           ("two_min_150s", 150), ("three_min_180s", 180),
           ("fiftynine_min_3540s", 3540), ("one_hour_3600s", 3600),
           ("ninety_min_5400s", 5400), ("two_hours_7200s", 7200),
           ("twentythree_h_82800s", 82800), ("one_day_86400s", 86400),
           ("thirty_six_h_129600s", 129600), ("two_days_172800s", 172800),
           ("six_days_518400s", 518400), ("seven_days_604800s", KEEP_SECONDS),
           ("future_30s", -30)]
o["ages"] = {name: {"at": stamp(NOW - timedelta(seconds=off)),
                    "offset_s": off, "label": age_label(
                        stamp(NOW - timedelta(seconds=off)))}
             for name, off in OFFSETS}

# 2. the recent block (LLR-5532.1–.3, .5; LLR-5534.1)
kept = prune_dumped(entries(), NOW)
rows = recent_rows(entries(), PROJECTS)
o["recent"] = {
    "records": [{"at": e["at"], "offset_s": off, "title": e["title"],
                 "project": e["project"], "task": e["task"]}
                for (off, title, _pid), e in zip(RECORDS, entries())],
    "kept": len(kept),
    "dropped": [e["title"] for e in entries() if e not in kept],
    "rows": rows,
    "newest_kept": {"title": kept[-1]["title"], "project": kept[-1]["project"]},
    "omitted": [e["title"] for e in kept[:-5]],
}
o["recent"]["rows_text"] = [
    f"✓ {r['title']} · {r['project']} · {r['age']}" for r in rows]
# a row longer than the rail's 48 cells: cut to the width, ending `…` (LLR-5532.2)
LONG_TITLE = "Documentar la API del portal para el equipo de integración del cliente"
_long = Text(f"✓ {LONG_TITLE} · Portal cliente · 3 min", no_wrap=True)
o["recent"]["long_full"] = _long.plain
o["recent"]["long_full_len"] = len(_long.plain)
_long.truncate(48, overflow="ellipsis")
o["recent"]["long_title"] = LONG_TITLE
o["recent"]["long_row"] = _long.plain
o["recent"]["long_row_len"] = len(_long.plain)

# an unknown project id: R-E1-40 shows the project TEXT the record stored, never
# a guess; the fallback is drawn in the violet tone (the prototype, v2_pad.py:315)
UNKNOWN = [
    (7200, "Pintar la valla", "Huerta antigua"),   # stored text, no board's id
    (3600, "Regar los tomates", "p-huerta"),       # stored id, a board holds it
]
_unknown_rows = recent_rows(entries_of(UNKNOWN, "u"), PROJECTS)
o["recent"]["unknown_text"] = {
    "rows": _unknown_rows,
    "rows_text": [f"✓ {r['title']} · {r['project']} · {r['age']}"
                  for r in _unknown_rows],
}

# 3. the rule (LLR-5531.1) and the block's words (LLR-5531.2)
o["rule"] = {"rail_width": 48, "dashes": 40, "rule": "─" * 40}
o["recent_heading"] = "recent"
o["loose_line"] = "· loose — stays here"

# 4. the header lines (LLR-5538.1, .2, .4)
o["header"] = {
    "eleven": header(11, 6, 1, 4),
    "one": header(1, 0, 0, 1),
    "empty": header(0, 0, 0, 0),
    "four": header(4, 2, 1, 1),
    "unread": header(2, 1, 0, 1, unread=1),
    "unread_two": header(2, 1, 0, 1, unread=2),
    "recount": header(5, 2, 1, 2),
    "notes_one_note": "1 note",
    "notes_many": "11 notes",
}

# 5. the pad's highlights (LLR-5536.1–.6): titles, wait rows, URL spans, the pen
o["pad"] = pad_rows(PAD)
o["pad"]["spans"] = pad_spans(PAD)
o["pad"]["pen_line"] = {"line": "nota ::b:: ask ::", "coloured": "ask",
                        "hex": HEX["blue"]}
_pen_spans = pad_spans(PAD_PEN)
_pen_spans_row = [s for s in _pen_spans[0] if s[2] != "pad.title_bold"]
_inner = next(s for s in _pen_spans_row if s[2].startswith("pen.")
              and s[2] != "pen.mark")
o["pad"]["title_pen"] = {
    "lines": PAD_PEN,
    "row": 0,
    "spans": _pen_spans[0],
    "mark": next(s[:2] for s in _pen_spans_row if s[2] == "pen.mark"),
    "inner": _inner[:2],
    "tone": _inner[2].split(".", 1)[1],
    "hex": HEX[_inner[2].split(".", 1)[1]],
    "mark_hex": HEX["dim"],
    "titles": sorted(k for k, v in _pen_spans.items()
                     if any(s[2].startswith("pad.title") for s in v)),
}

# ---- the invariants the requirements quote ----------------------------------
assert o["recent"]["kept"] == 6, o["recent"]["kept"]
assert o["recent"]["dropped"] == ["Leer el libro"], o["recent"]["dropped"]
assert len(o["recent"]["rows_text"]) == 5, o["recent"]["rows_text"]
assert o["recent"]["omitted"] == ["Pintar las paredes"], o["recent"]["omitted"]
assert o["recent"]["rows_text"][0] == "✓ Arreglar el login · Portal cliente · 3 min"
assert o["recent"]["rows_text"][-1] == "✓ Documentar la API · p-gone · 5 days"
assert o["ages"]["two_min_150s"]["label"] == "2 min", o["ages"]["two_min_150s"]
assert o["ages"]["ninety_s_90s"]["label"] == "2 min", o["ages"]["ninety_s_90s"]
assert o["ages"]["ninety_min_5400s"]["label"] == "2 h", o["ages"]["ninety_min_5400s"]
assert o["ages"]["thirty_six_h_129600s"]["label"] == "2 days"
assert o["ages"]["future_30s"]["label"] == "just now"
assert o["pad"]["titles"] == [0, 3, 6, 9], o["pad"]["titles"]
assert o["pad"]["waits"] == [7], o["pad"]["waits"]
assert o["pad"]["urls"] == {"1": [[4, 36]]}, o["pad"]["urls"]
assert sorted(o["pad"]["spans"]) == [0, 1, 3, 6, 7, 9], o["pad"]["spans"]
assert o["pad"]["spans"][1] == [[4, 36, "pad.url"]], o["pad"]["spans"][1]
assert o["pad"]["spans"][3] == [[0, 11, "pad.title"]], o["pad"]["spans"][3]
assert o["pad"]["spans"][7] == [[0, 34, "pad.wait"]], o["pad"]["spans"][7]
assert o["pad"]["title_pen"]["titles"] == [0, 3], o["pad"]["title_pen"]
assert [s[2] for s in o["pad"]["title_pen"]["spans"]] == \
    ["pad.title_bold", "pen.mark", "pen.blue"], o["pad"]["title_pen"]["spans"]
assert o["pad"]["title_pen"]["tone"] == "blue"
assert o["recent"]["unknown_text"]["rows_text"][1] == \
    "✓ Pintar la valla · Huerta antigua · 2 h", o["recent"]["unknown_text"]
assert o["recent"]["unknown_text"]["rows"][1]["colour"] == "violet"
assert o["recent"]["long_row_len"] == 48 and o["recent"]["long_full_len"] > 48
assert o["header"]["eleven"] == "CAPTURE  11 notes · 6 to file · 1 waiting · 4 loose"
assert len(o["recent"]["long_row"]) == 48 and o["recent"]["long_row"].endswith("…"), \
    o["recent"]["long_row"]

print(json.dumps(o, indent=1, ensure_ascii=False))
