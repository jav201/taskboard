"""Compute the incD1 examples quoted in `incD1/01-requirements.md`.

The rules computed here are the E1 rulings, not this file's invention:

- R-E1-3 / R-E1-4: the reader and writer argv orders (Wayland first on Linux),
  Windows and macOS beside them.
- R-E1-6 / R-E1-21 / R-E1-22 / R-E1-23: a URL is a whitespace-separated token
  of the note that passes `views.valid_url` once the app's one control-byte rule
  has been applied; the distinct ones in order of first appearance are the
  note's URLs; the rail shows `↗ 1 link`, `↗ <N> links`, `↗ 99+ links` above 99;
  a filing writes the first 50 that the task does not already hold, and a line
  holding only URLs (one or more) leaves the notes text when every URL on it was
  written — the lines of the URLs past the 50th stay, and a URL-only first line
  stays the title.

`valid_url` and `strip_controls` are the REAL ones, imported from the package in
this tree (`from taskboard import models, views`), so an example can never drift
from the shipped rule. HOME is moved to a temporary folder before the import (no
process that imports `taskboard` reads the operator's home). TODAY is the frozen
2026-12-11, recorded for the record only: incD1 has no date in it.

Run from this increment's folder root, with the project interpreter:

    cd .dev-flow/2026-12-11-batch-02/incD1
    /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

# before any `taskboard` import: no real home is ever read
os.environ["HOME"] = tempfile.mkdtemp(prefix="incd1-examples-")

# the tree this file lives in, so the import reads the real `views.valid_url`
ROOT = Path(__file__).resolve().parents[4]     # examples → incD1 → batch → .dev-flow → tree
sys.path.insert(0, str(ROOT))

from taskboard import inbox, models, views          # noqa: E402  (after the HOME move)

TODAY = "2026-12-11"                          # a Friday; incD1 uses no date
URL_LIMIT = 2_000                             # R-E1-6: longer than this is text
ADD_LIMIT = 50                                # R-E1-6: at most 50 per note
RAIL_MAX = 99                                 # R-E1-6: above 99 reads `99+`

# R-E1-3 / R-E1-4, the Linux halves (Windows is the Win32 API, macOS pbpaste/pbcopy)
READ_WAYLAND = [["wl-paste", "--no-newline"],
                ["xclip", "-selection", "clipboard", "-o"],
                ["xsel", "-b", "-o"]]
READ_X11 = [["xclip", "-selection", "clipboard", "-o"],
            ["xsel", "-b", "-o"]]
READ_MACOS = [["pbpaste"]]
WRITE_WAYLAND = [["wl-copy"],
                 ["xclip", "-selection", "clipboard", "-i"],
                 ["xsel", "-b", "-i"]]
WRITE_X11 = [["xclip", "-selection", "clipboard", "-i"],
             ["xsel", "-b", "-i"]]
WRITE_MACOS = [["pbcopy"]]


# ---- R-E1-6: the URL rule, exactly as the ruling words it -------------------
def token_url(token: str) -> str | None:
    """The token's URL, or None: the one control-byte rule first, then `valid_url`,
    then the ruling's 2,000-character limit (`valid_url` has no length rule)."""
    u = views.valid_url(models.strip_controls(token))
    return u if u is not None and len(u) <= URL_LIMIT else None


def note_urls(text: str) -> list[str]:
    """The distinct URLs in order of first appearance (whitespace split)."""
    out: list[str] = []
    for token in text.split():
        u = token_url(token)
        if u is not None and u not in out:
            out.append(u)
    return out


def url_spans(line: str) -> list[tuple[int, int]]:
    """The character spans of the line's `valid_url` tokens, in order (R-E3-1);
    a token longer than 2,000 characters is not one. `note_urls` is built on it."""
    out: list[tuple[int, int]] = []
    for m in re.finditer(r"\S+", line):
        u = token_url(m.group())
        if u is not None:
            out.append((m.start(), m.end()))
    return out


def url_only_line(line: str) -> list[str]:
    """The URLs of a line that holds one or more URLs and nothing else
    (R-E1-22); `[]` for every other line."""
    toks = line.split()
    urls = [token_url(t) for t in toks]
    if toks and all(u is not None for u in urls):
        return urls                        # type: ignore[return-value]
    return []


def url_only_lines(text: str) -> dict[int, list[str]]:
    """The indexes of the lines that hold only URLs, with their URLs."""
    out: dict[int, list[str]] = {}
    for i, line in enumerate(text.split("\n")):
        urls = url_only_line(line)
        if urls:
            out[i] = urls
    return out


def filed_urls(text: str, already: list[str] = ()) -> list[str]:
    """What a filing adds: the distinct URLs the task does not hold, at most 50."""
    return [u for u in note_urls(text) if u not in already][:ADD_LIMIT]


def filed_notes(text: str, already: list[str] = ()) -> str:
    """The notes text a filing writes: a line holding only URLs leaves when
    every URL on it was written (R-E1-22); the rest stay verbatim (the title
    line is the shipped rule's and is never removed — R-E1-23)."""
    added = set(filed_urls(text, already))
    lines = text.split("\n")[1:]              # the shipped rule: line 0 is the title
    kept = [ln for i, ln in enumerate(lines, 1)
            if not (i in url_only_lines(text)
                    and all(u in added for u in url_only_lines(text)[i]))]
    return models.strip_controls("\n".join(kept).strip("\n"))


def rail(k: int, title: str, text: str, images: int = 0) -> str:
    """One rail row as `rail_rows` draws it: `k title  ↗ N link(s)  ▣ N`
    (R-E1-21: `1 link` for one, `N links` up to 99, `99+ links` above)."""
    n = len(note_urls(text))
    row = f" {k} {title}"             # a note off the cursor: one space, as the shipped rail
    if n == 1:
        row += "  ↗ 1 link"
    elif n:
        row += f"  ↗ {n} links" if n <= RAIL_MAX else f"  ↗ {RAIL_MAX}+ links"
    if images:
        row += f"  ▣ {images}"
    return row


def linked(n: int, stem: str = "https://cap.example/page-") -> str:
    return "\n".join(f"{stem}{i:02d}" for i in range(1, n + 1))


def note_title(text: str) -> str:
    """The shipped title rule, read from `inbox` itself (R-E1-23 keeps it): the
    first line that is no image line and whose visible text is not blank."""
    lines = text.split("\n")
    r = inbox._title_row(lines)
    return models.strip_controls(inbox._visible(lines[r])).strip() if r is not None else ""


# ---- the sample notes -------------------------------------------------------
S1 = ("Reindex the nightly ingest\n"
      "the pipeline stalled on https://pipeline.example.com/runs/42 again\n"
      "https://pipeline.example.com/status")
S1_TITLE = note_title(S1)

S2 = ("Quote for the vendor\n"
      "see (https://vendor.example.com/q1) for the numbers\n"
      "https://vendor.example.com/q1\n"
      "https://vendor.example.com/q1\n"
      "http://short.example/x")

S3 = "Sweep the cap\n" + linked(52)                 # 52 URL-only lines
S4 = "Sweep the rail\n" + linked(100, "https://many.example/p-")
S99 = "Nearly a hundred\n" + linked(99, "https://some.example/p-")
S5 = "A very long link\n" + ("https://len.example/" + "a" * (URL_LIMIT - 20))
S5_OVER = S5 + "a"
S6 = "A control in the link\n" + "https://ctl.example/a\x01b"
S7 = "No link here\nthe vendor never sent the quote"
S8 = "https://title.example/space\nask about the timing"        # R-E1-23: URL first line
S9 = ("Check the two links\n"
      "https://a.example/1 https://b.example/2\n"                # R-E1-22: two on one line
      "and that is all")
S10 = ("At the cap\n" + linked(49)                              # the 50th URL straddles a line
       + "\nhttps://cap.example/page-50 https://cap.example/page-51"
       + "\nhttps://cap.example/page-52")

o = {
    "today": TODAY,
    "url_limit": URL_LIMIT,
    "add_limit": ADD_LIMIT,
    "rail_max": RAIL_MAX,
    "readers_wayland": READ_WAYLAND,
    "readers_x11": READ_X11,
    "readers_macos": READ_MACOS,
    "writers_wayland": WRITE_WAYLAND,
    "writers_x11": WRITE_X11,
    "writers_macos": WRITE_MACOS,
    "paste_cap_chars": models._MAX_PASTE_CHARS,
    "image_line": "img: paste-001.png",
    "image_notice": "No image found in the clipboard.",
    "image_files_notice": "Clipboard holds no image files.",
    "paste_refusal": "Clipboard has no text.",
    "copy_refusal": "The clipboard could not be written.",
    "copy_notice": f"Copied {len('copy me out')} characters.",
}

# the two sample notes, their URLs, the notes text and the rail row
for name, text in (("s1", S1), ("s2", S2), ("s7", S7)):
    o[f"{name}_note"] = text
    o[f"{name}_title"] = note_title(text)
    o[f"{name}_urls"] = note_urls(text)
    o[f"{name}_notes"] = filed_notes(text)
    o[f"{name}_rail"] = rail(1, note_title(text), text)   # each test draws the note alone: note 1

o["s1_rail_cur"] = "▌" + o["s1_rail"][1:]        # the cursor's note wears ▌ in the space's place
o["one_url_note"] = "Reindex the nightly ingest\nhttps://pipeline.example.com/status"
o["one_url_rail"] = rail(1, note_title(o["one_url_note"]), o["one_url_note"])
o["s1_rail_images"] = rail(6, note_title("Documentar la API del portal"),
                           "Documentar la API del portal\n"
                           "https://api.example.com/docs\n"
                           "https://api.example.com/swagger\n"
                           "img: api.png", images=1)

# the 50 cap (R-E1-6): 52 URL-only lines, the first 50 filed, the last two stay
o["s3_note"] = S3
o["s3_urls_filed"] = filed_urls(S3)
o["s3_notes"] = filed_notes(S3)
o["s3_rail"] = rail(1, note_title(S3), S3)
o["s3_line_51"] = S3.split("\n")[51]              # the first line that stays
o["s3_line_52"] = S3.split("\n")[52]

# the rail above 99 (R-E1-6)
o["s4_note"] = S4
o["s4_count"] = len(note_urls(S4))
o["s4_rail"] = rail(1, note_title(S4), S4)
o["s99_note"] = S99
o["s99_count"] = len(note_urls(S99))
o["s99_rail"] = rail(1, note_title(S99), S99)

# the 2,000-character limit (R-E1-6)
o["s5_note"] = S5
o["s5_over_note"] = S5_OVER
o["s5_token_len"] = len(S5.split("\n")[1])
o["s5_is_link"] = token_url(S5.split("\n")[1]) is not None
o["s5_url_count"] = len(note_urls(S5))
o["s5_rail"] = rail(1, note_title(S5), S5)
o["s5_over_token_len"] = len(S5_OVER.split("\n")[1])
o["s5_over_is_link"] = token_url(S5_OVER.split("\n")[1]) is not None
o["s5_over_rail"] = rail(1, note_title(S5_OVER), S5_OVER)

# the control byte in a token: the URL written is the cleaned one (R-E1-6, S2)
o["s6_note"] = S6
o["s6_token_raw"] = "https://ctl.example/a\x01b"
o["s6_token_cleaned"] = models.strip_controls(o["s6_token_raw"])
o["s6_urls"] = note_urls(S6)

# a bracketed token is not a link (R-E1-6)
o["bracket_token"] = "(https://vendor.example.com/q1)"
o["bracket_is_link"] = token_url(o["bracket_token"]) is not None

# R-E1-23: a first line that is only a URL is the title, counted and filed
o["s8_note"] = S8
o["s8_title"] = note_title(S8)
o["s8_urls"] = note_urls(S8)
o["s8_urls_filed"] = filed_urls(S8)
o["s8_notes"] = filed_notes(S8)
o["s8_rail"] = rail(1, o["s8_title"], S8)

# R-E1-22: a line holding two URLs and nothing else leaves when both were written
o["s9_note"] = S9
o["s9_title"] = note_title(S9)
o["s9_urls"] = note_urls(S9)
o["s9_urls_filed"] = filed_urls(S9)
o["s9_notes"] = filed_notes(S9)
o["s9_rail"] = rail(1, o["s9_title"], S9)

# R-E1-22 with the 50 cap: the line whose second URL was not written stays
o["s10_note"] = S10
o["s10_title"] = note_title(S10)
o["s10_urls"] = note_urls(S10)
o["s10_urls_filed"] = filed_urls(S10)
o["s10_notes"] = filed_notes(S10)
o["s10_rail"] = rail(1, o["s10_title"], S10)
o["s10_line_50"] = S10.split("\n")[50]
o["s10_line_51"] = S10.split("\n")[51]

# R-E3-1: the line seam `url_spans` — character spans of the line's URL tokens
o["s1_line2_spans"] = url_spans(S1.split("\n")[1])
o["s1_line3_spans"] = url_spans(S1.split("\n")[2])
o["s9_line2_spans"] = url_spans(S9.split("\n")[1])
o["s5_over_line2_spans"] = url_spans(S5_OVER.split("\n")[1])

# E3-incD1-2: `note_task`'s notes stay the shipped ones — no URL-only line leaves
o["s2_notes_shipped"] = inbox.note_task(S2).notes

# E3-incD1-5: the note AT-5501's own steps build (typed title + two pasted URLs)
o["at1_note"] = "Reindex the nightly ingest\n" \
                "https://pipeline.example.com/status\n" \
                "https://pipeline.example.com/runs/42"
o["at1_urls"] = note_urls(o["at1_note"])
o["at1_rail"] = rail(1, note_title(o["at1_note"]), o["at1_note"])

print(json.dumps(o, indent=1, ensure_ascii=False))
