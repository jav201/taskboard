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

The pad's highlight rows follow R-E1-17, R-E3-1, R-E3-2 and R-E3-9: each note's
first line is the row the shipped `_title_row` gives (visible text, controls
dropped); a `wait` line of another row is a wait row (`wait_target`, I-D3-1); a
URL is exactly a `url_spans` token (I-D1-1), converted to the map's UTF-8 byte
offsets in this one place. R-E3-9 sets the precedence: the pad's spans are placed
before the pen's, so a pen keeps its hue, the wait tone colours only the cells no
pen colours, and a URL's underline and a title's bold add to their cells. R-E1-47
keeps `pad.title_bold` (bold only) before the pen's spans on a first line. The
note split is the shipped `inbox.note_parts`, the first-line rule the shipped
`inbox._title_row`, the image-line test the shipped `inbox.image_name`, the
divider test the shipped `inbox.is_divider`, the pen tokeniser the shipped
`ink_highlights`, and the keep window the shipped `inbox.prune_dumped` —
imported, never copied.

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

from taskboard.inbox import (KEEP_SECONDS, _title_row, image_name,  # noqa: E402
                             is_divider, note_count, note_parts,
                             prune_dumped)
from taskboard.modals import INK_MAX_LINE, _byte_offsets, ink_highlights  # noqa: E402
from taskboard.views import HEX, valid_url  # noqa: E402
from rich.text import Text  # noqa: E402

# I-D1-1 and I-D3-1 are built by incD1/incD3, which are not on this base tree
# yet. The fallbacks mirror the pinned seams exactly, so the values computed
# here are the ones the built increment reads.
try:  # incD1
    from taskboard.inbox import url_spans  # noqa: E402
except ImportError:
    def url_spans(line):
        """I-D1-1: the character spans of a line's `valid_url` tokens; a token
        over 2,000 characters is not one."""
        out = []
        for m in re.finditer(r"\S+", line):
            token = m.group(0)
            if len(token) <= 2000 and valid_url(token) is not None:
                out.append((m.start(), m.end()))
        return out

try:  # incD3
    from taskboard.inbox import wait_target  # noqa: E402
except ImportError:
    def wait_target(line):
        """I-D3-1: what a wait line waits on, or None — leading spaces ignored,
        `wait` then one space or one colon, case ignored."""
        s = line.lstrip()
        if s[:4].lower() != "wait":
            return None
        rest = s[4:]
        if rest[:1] in (" ", ":"):
            return rest[1:]
        return None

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


def _one_line(value: str) -> str:
    """A record's title/project cut at its first newline and to the rail's 48
    characters before any Text is built (E3-incD4-11: a hostile record adds no
    line and costs no 2 MB layout)."""
    return value.split("\n", 1)[0].split("\r", 1)[0][:48]


def recent_rows(rows_entries, projects, now=NOW, n=5):
    by_name = {name: colour for name, colour in projects.values()}
    out = []
    for e in reversed(prune_dumped(rows_entries, now)):
        pid = _one_line(e["project"])
        if pid in projects:                      # a dump record's project id
            name, colour = projects[pid]
        elif pid in by_name:                     # an append record's project name
            name, colour = pid, by_name[pid]
        else:
            name, colour = pid, "violet"         # R-E1-40's stored text
        out.append({"title": _one_line(e["title"]), "project": name,
                    "colour": colour, "age": age_label(e["at"], now)})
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


# ---- the pad's rows (R-E1-17, R-E3-1, R-E3-2, R-E3-9) ------------------------
# app.py's row cap (E3-incD4-12), mirrored so the cap's example computes.
INK_MAX_ROWS = 120


def pad_rows(lines):
    text = "\n".join(lines)
    titles, waits, urls = set(), set(), {}
    for part in note_parts(text):
        if not part.is_note:
            continue
        base = next(j for j in range(part.start, part.end + 1) if lines[j].strip())
        r = _title_row(lines[base:part.end + 1])
        if r is not None:
            titles.add(base + r)
    for row, line in enumerate(lines):
        if row not in titles and wait_target(line) is not None:
            waits.add(row)
        spans = [[a, b] for a, b in url_spans(line)]
        if spans:
            urls[str(row)] = spans
    return {"lines": lines, "titles": sorted(titles), "waits": sorted(waits),
            "urls": urls}


def _gaps(start, end, spans):
    """The byte ranges of [start, end) no pen span covers, in order."""
    out, at = [], start
    for a, b, _name in sorted(spans):
        if b <= at:
            continue
        if a > at:
            out.append((at, min(a, end)))
        at = max(at, b)
    if at < end:
        out.append((at, end))
    return out


def pad_highlights(lines, pen=None):
    """The pad's own spans per row, in Textual's UTF-8 byte offsets (R-E3-2):
    a first row `pad.title`, or `pad.title_bold` (bold only) when a pen colour
    lies on it (R-E1-47); a wait row `pad.wait` over the cells no pen colours
    (R-E3-9); a URL `pad.url` (R-E3-1), which also underlines a wait line's URL;
    a first row that is a wait line or holds a URL takes only its title span
    (LLR-5536.5). A divider row, a row at or below `INK_MAX_ROWS`, a line over
    `INK_MAX_LINE` and a text that cannot be UTF-8 encoded give no span. The
    pad's spans are placed before the pen's by the caller, so no pen cell is
    lost."""
    rows = pad_rows(lines)
    if pen is None:
        pen = ink_highlights(lines)
    try:
        "\n".join(lines).encode("utf-8")
    except UnicodeEncodeError:
        return {}
    out = {}
    for row, line in enumerate(lines):
        if (row >= INK_MAX_ROWS or len(line) > INK_MAX_LINE
                or is_divider(line)):
            continue
        off = _byte_offsets(line)
        end = off[-1]
        spans = []
        if row in rows["titles"]:
            spans.append((0, end, "pad.title_bold" if pen.get(row)
                          else "pad.title"))
        elif row in rows["waits"]:
            for a, b in _gaps(0, end, pen.get(row, [])):
                spans.append((a, b, "pad.wait"))
        if row not in rows["titles"]:
            for a, b in rows["urls"].get(str(row), []):
                spans.append((off[a], off[b], "pad.url"))
        if spans:
            out[row] = spans
    return out


def merged_spans(lines):
    """The map the pad paints: the pad's spans first, the pen's after, per row
    (R-E3-9), so a pen keeps its hue and the pad's bold/underline add."""
    pen = ink_highlights(lines)
    pad = pad_highlights(lines, pen)
    out = {}
    for row in sorted(set(pad) | set(pen)):
        out[row] = [list(s) for s in pad.get(row, [])] + \
                   [list(s) for s in pen.get(row, [])]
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

# R-E3-9: a body row holding a pen and a URL — the pen keeps its hue on the URL
# cells and the underline adds there; a wait row holding a pen — the pen keeps
# its cells and the wait tone colours the rest.
PAD_PEN_URL = [
    "Arreglar el login",
    "nota ::b:: ver https://x.example/w ::",
]
PAD_PEN_WAIT = [
    "Confirmar el presupuesto",
    "wait @maria ::b:: luego :: y espera",
]

# R-E3-2: every highlight threshold carries a non-ASCII row. `Arreglar el botón`
# is 17 characters, 18 UTF-8 bytes; `wait @maría` and the pen line are non-ASCII
# too, and row 9 is a first line that holds a URL (LLR-5536.5).
PAD_NONASCII = [
    "Arreglar el botón",
    "ver el botón https://x.example/a hoy",
    "____",
    "Confirmar el presupuesto",
    "wait @maría",
    "____",
    "Revisar la señal",
    "nota ::b:: arreglar el botón ::",
    "____",
    "Arreglar el botón https://x.example/b",
    "sin fecha",
]

# LLR-5536.7: a 2,001-character line with a non-ASCII start, and a pad of 1,000
# notes (one title row each) the 120-row cap leaves partly unspanned.
PAD_LONG = ["Revisar la señal", "Acción " + "x" * 1994]
PAD_MANY = [line for k in range(1000) for line in (f"nota {k}", "____")]

# E3-incD4-9: `wait` alone is not a wait line (I-D3-1 needs a space or a
# colon), `wait:` is; `waiting` is not.
PAD_WAIT = ["nota uno", "wait", "____", "nota dos", "wait:"]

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
           ("fiftynine_min_3540s", 3540), ("fiftynine_half_3570s", 3570),
           ("one_hour_3600s", 3600),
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

# I-D2-1 + R-E3-3: an append record's `title` is the target TASK's title (never
# the note's) and its `project` the project's name, or `no project` for a
# standalone task. The note's own text is deliberately different from the title.
APPEND = [
    {"at": stamp(NOW - timedelta(seconds=7200)), "text": "pegar la nota del cliente",
     "task": "t-a", "title": "Revisar el widget", "board": "/b/board.json",
     "project": "Huerta", "new_project": False, "images": [], "kind": "append"},
    {"at": stamp(NOW - timedelta(seconds=1800)), "text": "otra nota pegada",
     "task": "t-b", "title": "Llamar al gestor", "board": "/b/board.json",
     "project": "no project", "new_project": False, "images": [], "kind": "append"},
]
_append_rows = recent_rows(APPEND, PROJECTS)
o["recent"]["append"] = {
    "rows": _append_rows,
    "rows_text": [f"✓ {r['title']} · {r['project']} · {r['age']}"
                  for r in _append_rows],
    "standalone": next(r for r in _append_rows
                       if r["project"] == "no project"),
}

# E3-incD4-11: a hostile record's 2 MB title with newlines adds no rail line and
# is cut at its first newline and to 200 characters before any Text is built.
HOSTILE_TITLE = "A" * 2_000_000 + "\nrecent\n✓ fake"
_hostile_entry = {"at": stamp(NOW - timedelta(seconds=30)),
                  "text": "hostile", "task": "t-h", "title": HOSTILE_TITLE,
                  "board": "/b/board.json", "project": "no project",
                  "new_project": False, "images": []}
_hostile_rows = recent_rows([_hostile_entry], PROJECTS)
o["recent"]["hostile"] = {
    "title_len": len(HOSTILE_TITLE),
    "rows": len(_hostile_rows),
    "row_title": _hostile_rows[0]["title"],
    "row_title_len": len(_hostile_rows[0]["title"]),
    "row_has_newline": "\n" in _hostile_rows[0]["title"],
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
# R-E3-10: N is `note_count`; `a\n____\n` counts the note being started, which
# is loose, so A + W + L = N.
_STARTED = note_count("a\n____\n")
o["header"]["started"] = header(_STARTED, 0, 0, _STARTED)
o["header"]["started_count"] = _STARTED

# 5. the pad's highlights (LLR-5536.1–.8): titles, wait rows, URL spans, the pen
o["pad"] = pad_rows(PAD)
o["pad"]["spans"] = merged_spans(PAD)
o["pad"]["pen_line"] = {"line": "nota ::b:: ask ::", "coloured": "ask",
                        "hex": HEX["blue"]}
_pen_spans = merged_spans(PAD_PEN)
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

# R-E3-2: the non-ASCII pad — char spans converted to UTF-8 bytes once.
o["pad"]["nonascii"] = pad_rows(PAD_NONASCII)
o["pad"]["nonascii"]["spans"] = merged_spans(PAD_NONASCII)

# R-E3-9: a pen and a URL on one body row, and a pen on a wait row.
o["pad"]["pen_url"] = {"lines": PAD_PEN_URL, "row": 1,
                       "spans": merged_spans(PAD_PEN_URL)[1]}
o["pad"]["pen_url"]["url"] = next(s[:2] for s in o["pad"]["pen_url"]["spans"]
                                  if s[2] == "pad.url")
o["pad"]["pen_url"]["pen"] = [s[:3] for s in o["pad"]["pen_url"]["spans"]
                              if s[2].startswith("pen.")]
o["pad"]["pen_wait"] = {"lines": PAD_PEN_WAIT, "row": 1,
                        "spans": merged_spans(PAD_PEN_WAIT)[1]}
o["pad"]["pen_wait"]["wait"] = [s[:3] for s in o["pad"]["pen_wait"]["spans"]
                                if s[2] == "pad.wait"]
o["pad"]["pen_wait"]["pen"] = [s[:3] for s in o["pad"]["pen_wait"]["spans"]
                               if s[2].startswith("pen.")]

# LLR-5536.7: the 2,001-character line, the 120-row cap and the unencodable pad.
_LONG_LINE = PAD_LONG[1]
o["pad"]["long_nonascii"] = {
    "lines": PAD_LONG, "row": 1, "chars": len(_LONG_LINE),
    "bytes": len(_LONG_LINE.encode("utf-8")),
    "spans": merged_spans(PAD_LONG),
}
_many = pad_highlights(PAD_MANY)
o["pad"]["cap_rows"] = {
    "notes": 1000, "lines": len(PAD_MANY), "cap": INK_MAX_ROWS,
    "spanned": len(_many),
    "first_unspanned": min(r for r in range(0, len(PAD_MANY), 2)
                           if r not in _many),
}
o["pad"]["unencodable"] = {"spans": pad_highlights(["\ud800 x"])}

# R-E3-1: a URL twice on a line, a token that merely contains `http://`, a
# parenthesised URL, and a trailing comma. I-D1-1's `url_spans` decides.
URL_CASES = {
    "twice": "ver https://x.example/a y https://x.example/a",
    "inside": "foohttps://x.example/a",
    "paren": "ver https://x.example/a(b) hoy",
    "comma": "ver https://x.com, hoy",
}
o["pad"]["url_cases"] = {
    name: {"line": line, "spans": [[a, b] for a, b in url_spans(line)]}
    for name, line in URL_CASES.items()}

# E3-incD4-9: `wait` and `wait:` through I-D3-1, and the pad that holds both.
WAIT_CASES = {"bare": "wait", "space": "wait ", "colon": "wait:",
              "indented": " wait @maria", "waiting": "waiting @maria",
              "upper_colon": "WAIT: pay"}
o["pad"]["wait_cases"] = {name: wait_target(line)
                          for name, line in WAIT_CASES.items()}
o["pad"]["wait_pad"] = pad_rows(PAD_WAIT)
o["pad"]["wait_pad"]["spans"] = merged_spans(PAD_WAIT)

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
assert o["pad"]["urls"] == {"1": [[4, 36]], "7": [[12, 34]], "9": [[0, 28]]}, \
    o["pad"]["urls"]
assert sorted(o["pad"]["spans"]) == [0, 1, 3, 6, 7, 9], o["pad"]["spans"]
assert o["pad"]["spans"][1] == [[4, 36, "pad.url"]], o["pad"]["spans"][1]
assert o["pad"]["spans"][3] == [[0, 11, "pad.title"]], o["pad"]["spans"][3]
assert o["pad"]["spans"][7] == [[0, 34, "pad.wait"], [12, 34, "pad.url"]], \
    o["pad"]["spans"][7]
assert o["pad"]["spans"][9] == [[0, 28, "pad.title"]], o["pad"]["spans"][9]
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
# R-E3-2: the char/byte seam — `Arreglar el botón` is 17 chars, 18 bytes.
assert len("Arreglar el botón") == 17 and \
    len("Arreglar el botón".encode("utf-8")) == 18
assert o["pad"]["nonascii"]["spans"][0] == [[0, 18, "pad.title"]], \
    o["pad"]["nonascii"]["spans"][0]
assert o["pad"]["nonascii"]["spans"][4] == [[0, 12, "pad.wait"]], \
    o["pad"]["nonascii"]["spans"][4]
assert o["pad"]["nonascii"]["spans"][9] == [[0, 38, "pad.title"]], \
    o["pad"]["nonascii"]["spans"][9]
# R-E3-9: the pen's cells survive beside the URL / the wait tone.
assert o["pad"]["pen_url"]["pen"] and o["pad"]["pen_url"]["url"]
assert any(s[0] <= o["pad"]["pen_url"]["url"][0] < s[1]
           for s in o["pad"]["pen_url"]["pen"])
assert len(o["pad"]["pen_wait"]["wait"]) == 2, o["pad"]["pen_wait"]["wait"]
assert o["pad"]["pen_wait"]["pen"], o["pad"]["pen_wait"]["pen"]
# LLR-5536.7 / E3-incD4-12: the row cap and the unencodable pad.
assert o["pad"]["long_nonascii"]["chars"] == 2001
assert o["pad"]["long_nonascii"]["spans"] == {0: [[0, 17, "pad.title"]]}
assert o["pad"]["cap_rows"]["cap"] == 120
assert o["pad"]["cap_rows"]["first_unspanned"] == 120
assert o["pad"]["unencodable"]["spans"] == {}
# R-E3-1: the URL detector is I-D1-1, not a regex.
assert o["pad"]["url_cases"]["twice"]["spans"] == [[4, 23], [26, 45]]
assert o["pad"]["url_cases"]["inside"]["spans"] == []
assert o["pad"]["url_cases"]["paren"]["spans"] == [[4, 26]]
# E3-incD4-9: `wait` alone is no wait; `wait:` is.
assert o["pad"]["wait_cases"]["bare"] is None
assert o["pad"]["wait_cases"]["colon"] == ""
assert o["pad"]["wait_pad"]["waits"] == [4]
assert "1" not in o["pad"]["wait_pad"]["spans"]
# I-D2-1/E3-incD4-8: an append record's title is the task's; `no project` is text.
assert o["recent"]["append"]["rows_text"] == [
    "✓ Llamar al gestor · no project · 30 min",
    "✓ Revisar el widget · Huerta · 2 h"], o["recent"]["append"]
assert o["recent"]["append"]["rows"][1]["colour"] == "green"
# E3-incD4-11: a hostile title adds no line.
assert o["recent"]["hostile"]["rows"] == 1
assert o["recent"]["hostile"]["row_title_len"] == 48
assert not o["recent"]["hostile"]["row_has_newline"]
# R-E3-10: the started note counts, as loose.
assert o["header"]["started_count"] == 2
assert o["header"]["started"] == "CAPTURE  2 notes · 0 to file · 0 waiting · 2 loose"
# E3-incD4-14: the rounded boundary.
assert o["ages"]["two_min_150s"]["label"] == "2 min"
assert o["ages"]["fiftynine_half_3570s"]["label"] == "1 h"

print(json.dumps(o, indent=1, ensure_ascii=False))
