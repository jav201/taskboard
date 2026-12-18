"""Compute the tag examples quoted in incT1/01-requirements.md.

Mirrors the incT1 rules before they exist in the package (the same way incD3's
script mirrored its wait line):

* a tag entry is read from text after the app's one control-byte rule
  (`models.strip_controls`), Unicode NFC normalisation, trimming, one leading
  `#` ignored and Unicode lower-casing (`normalise_tag_entry`);
* commas and whitespace separate entries (`lanzamiento q1` is two tags; `#acme`
  is one); an entry that is empty after a leading `#`, or is exactly `#`, is
  ignored; the field is read by `parse_tag_field`;
* a tag is 1..`MAX_TAG_LEN` characters of Unicode letters (category L*),
  decimal digits (category Nd), hyphen `-` or underscore `_`, starting and
  ending with a letter or a digit;
* stored tags: invalid entries are ignored; duplicates keep the first; order is
  kept; at most `MAX_TAGS` are kept; a stored value that is not a list, a
  non-string entry (nested lists included), a huge entry, controls and a list
  of thousands of entries are all read totally;
* the form's field: an invalid entry or more than `MAX_TAGS` distinct tags is
  refused in place, with the exact notices computed here (`dates.refusal_notice`
  style: text echoed only when at most `NOTICE_ECHO_MAX` characters and free of
  control characters);
* the `Tags` label: `Tags  · in use: <tag> <projects> · …` over every
  NON-ARCHIVED project of every active readable board, ordered by count
  descending then tag ascending; `Tags  · in use: none` when empty;
* the stored shape: `"tags": [...]` written only when non-empty;
* the shipped project-dialog key line and box width (unchanged by incT1).

HOME is forced to a throwaway folder before any `taskboard` import. Run from
the repository root with the project interpreter:
`/home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-01/incT1/examples/compute_examples.py`
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import textwrap
import unicodedata
from pathlib import Path
from types import SimpleNamespace

os.environ["HOME"] = tempfile.mkdtemp(prefix="inct1-examples-")
os.environ["USERPROFILE"] = os.environ["HOME"]
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]          # the repository root
sys.path.insert(0, str(ROOT))

from taskboard import keymap                              # noqa: E402
from taskboard.models import Project, strip_controls      # noqa: E402

MAX_TAG_LEN = 24
MAX_TAGS = 8
NOTICE_ECHO_MAX = 32

_TOKEN_SPLIT = re.compile(r"[,\s]+")


def is_letter(ch: str) -> bool:
    return unicodedata.category(ch).startswith("L")


def is_digit(ch: str) -> bool:
    return unicodedata.category(ch) == "Nd"


def valid_tag(tag: str) -> bool:
    if not 1 <= len(tag) <= MAX_TAG_LEN:
        return False
    if not (is_letter(tag[0]) or is_digit(tag[0])):
        return False
    if not (is_letter(tag[-1]) or is_digit(tag[-1])):
        return False
    return all(is_letter(c) or is_digit(c) or c in "-_" for c in tag)


def entries(text: str) -> list[str]:
    """Comma/whitespace separated entries, controls removed, NFC, trimmed."""
    cleaned = unicodedata.normalize("NFC", strip_controls(text))
    return [tok for tok in _TOKEN_SPLIT.split(cleaned) if tok]


def normalise_tag_entry(raw: str) -> str | None:
    """One tag entry -> its tag, or None when it is empty or invalid.

    The exact order: `strip_controls` -> NFC -> trim -> drop one leading `#` ->
    lower-case -> validate; a piece that is exactly `#` is empty after the drop.
    """
    entry = unicodedata.normalize("NFC", strip_controls(raw)).strip()
    if entry.startswith("#"):
        entry = entry[1:]
    if not entry:
        return None
    tag = entry.lower()
    return tag if valid_tag(tag) else None


def parse_tag_field(text: str) -> tuple[tuple[str, ...], str | None]:
    """The form's reading of its Tags field: (tags, refusal notice or None)."""
    out: list[str] = []
    for raw in entries(text):
        if raw.strip() == "#":
            continue                    # a piece that is exactly `#` is ignored
        tag = normalise_tag_entry(raw)
        if tag is None:
            return (), tag_refusal(raw)
        if tag not in out:
            out.append(tag)
    if len(out) > MAX_TAGS:
        return (), too_many_notice()
    return tuple(out), None


def stored_tags(value) -> list[str]:
    """models.project_tags' rule over any stored value; total."""
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        if not isinstance(item, str):
            continue
        if len(item) > MAX_TAG_LEN and not _TOKEN_SPLIT.search(item):
            continue                    # a huge single token: refused before any copy
        for raw in entries(item):
            tag = normalise_tag_entry(raw)
            if tag is None or tag in out:
                continue
            out.append(tag)
            if len(out) == MAX_TAGS:
                return out
    return out


_TAG_TAIL = (f"use letters, digits, hyphen or underscore "
             f"(1-{MAX_TAG_LEN} characters).")


def tag_refusal(raw: str) -> str:
    text = raw.strip()
    if len(text) <= NOTICE_ECHO_MAX and not any(
            unicodedata.category(ch) == "Cc" for ch in text):
        return f'Not a tag: "{text}" — {_TAG_TAIL}'
    return f"Not a tag — {_TAG_TAIL}"


def too_many_notice() -> str:
    return f"Too many tags — a project takes at most {MAX_TAGS}."


_MISSING = object()


def project_tags_of(project) -> tuple[str, ...]:
    """The site-independent mirror: () for None/non-Project; legacy extra only
    when the `tags` attribute is absent (never when present and empty)."""
    if project is None:
        return ()
    raw = getattr(project, "tags", _MISSING)
    if raw is _MISSING:
        extra = getattr(project, "extra", None)
        raw = extra.get("tags") if isinstance(extra, dict) else None
    return tuple(stored_tags(raw))


# ============================================================================
# 1. normalisation examples (field inputs)
# ============================================================================
FIELD_INPUTS = [
    "Acme",
    "acme-corp",
    "ACME ",
    "lanzamiento q1",
    "#acme",
    "diseño",
    "DISEÑO",
    "acme, lanzamiento",
    "Acme,  ACME ",
    "acme, beta, acme, diseño",
    "acme_2",
    "a" * MAX_TAG_LEN,
    "ac\x07me",
    "acme/corp",
    "-acme",
    "acme-",
    "##acme",
    "a" * (MAX_TAG_LEN + 1),
    "a" * 100_000,
    ", ".join(chr(ord("a") + i) for i in range(MAX_TAGS)),
    ", ".join(chr(ord("a") + i) for i in range(MAX_TAGS + 1)),
    "diseño, Acme-2 #q1",
    ",,",
    "#",
]

normalization = []
for text in FIELD_INPUTS:
    tags, err = parse_tag_field(text)
    normalization.append({
        "input": text if len(text) <= 80 else text[:8] + f"… ({len(text)} chars)",
        "length": len(text),
        "tags": list(tags),
        "error": err,
    })

# ============================================================================
# 2. stored values (hostile)
# ============================================================================
stored = [
    {"label": "case, duplicates and unicode",
     "value": ["Acme", "beta", "ACME", "diseño"],
     "tags": stored_tags(["Acme", "beta", "ACME", "diseño"])},
    {"label": "a stored string with a space splits",
     "value": ["lanzamiento q1"],
     "tags": stored_tags(["lanzamiento q1"])},
    {"label": "empty list",
     "value": [],
     "tags": stored_tags([])},
]

hostile = {
    "not_list": [
        {"value": value, "tags": stored_tags(value)}
        for value in ("acme", {"acme": 1}, 7, True, None)
    ],
    "non_strings": {
        "value": ["acme", 7, None, True, {"x": 1}, ["nested"]],
        "tags": stored_tags(["acme", 7, None, True, {"x": 1}, ["nested"]]),
    },
    "nested": {
        "value": [["acme"], "beta"],
        "tags": stored_tags([["acme"], "beta"]),
    },
    "huge": {
        "entry_length": 100_000,
        "value_sample": ["a" * 8 + "…", "acme"],
        "tags": stored_tags(["a" * 100_000, "acme"]),
    },
    "controls": {
        "value": ["ac\x07me", "be\x00ta", "diseño"],
        "tags": stored_tags(["ac\x07me", "be\x00ta", "diseño"]),
    },
    "thousands": {
        "count": 5_000,
        "value_sample": ["tag0", "tag1", "tag2", "…", "tag4999"],
        "tags": stored_tags([f"tag{i}" for i in range(5_000)]),
    },
    "over_max": {
        "value": [f"t{i}" for i in range(MAX_TAGS + 4)],
        "tags": stored_tags([f"t{i}" for i in range(MAX_TAGS + 4)]),
    },
}

# ============================================================================
# 3. the `Tags` label: tags in use on every active board
# ============================================================================
BOARDS = [
    [
        {"name": "Portal Acme", "tags": ["acme"]},
        {"name": "App móvil", "tags": ["lanzamiento"]},
        {"name": "Ingest de datos", "tags": []},
        {"name": "Infra", "tags": []},
        {"name": "Viejo", "tags": ["acme", "viejo"], "archived": True},
    ],
    [
        {"name": "Contrato Acme", "tags": ["acme"]},
        {"name": "Campaña Q1", "tags": ["lanzamiento"]},
        {"name": "Propuesta Globex", "tags": ["globex"]},
    ],
    [
        {"name": "Soporte Acme", "tags": ["acme"]},
        {"name": "Onboarding Globex", "tags": ["globex"]},
        {"name": "Guardias", "tags": []},
    ],
]

BOARDS_TWELVE = [
    [
        {"name": "Portal Acme", "tags": ["acme"]},
        {"name": "App móvil", "tags": ["lanzamiento", "diseño"]},
        {"name": "Infra", "tags": ["infra"]},
        {"name": "Datos", "tags": ["datos"]},
        {"name": "Soporte", "tags": ["soporte"]},
        {"name": "Viejo", "tags": ["viejo"], "archived": True},
    ],
    [
        {"name": "Contrato Acme", "tags": ["acme", "globex"]},
        {"name": "Campaña Q1", "tags": ["q1"]},
        {"name": "Propuesta Globex", "tags": ["globex", "propuesta"]},
    ],
    [
        {"name": "Onboarding", "tags": ["onboarding"]},
        {"name": "Guardias", "tags": ["guardias"]},
        {"name": "Informe", "tags": ["informe"]},
    ],
]


def in_use_for(board_set):
    """The in-use counts, order and label over one board set."""
    counts: dict[str, int] = {}
    for board in board_set:
        for pd in board:
            proj = Project.from_dict({k: v for k, v in pd.items() if k != "tags"})
            if pd.get("archived"):
                proj.archived = True
            if proj.archived:
                continue
            raw = pd.get("tags", [])
            for tag in stored_tags(raw):
                counts[tag] = counts.get(tag, 0) + 1
    order = sorted(counts, key=lambda tag: (-counts[tag], tag))
    label = ("Tags  · in use: " + " · ".join(f"{tag} {counts[tag]}" for tag in order)
             if order else "Tags  · in use: none")
    return counts, order, label


counts, order, label = in_use_for(BOARDS)
label_none = "Tags  · in use: none"
open_counts, open_order, open_label = in_use_for([BOARDS[0]])
twelve_counts, twelve_order, twelve_label = in_use_for(BOARDS_TWELVE)

project_tags_examples = {
    "none": list(project_tags_of(None)),
    "non_project_dict": list(project_tags_of({})),
    "non_project_int": list(project_tags_of(7)),
    "empty_field_with_legacy_extra": list(project_tags_of(
        SimpleNamespace(tags=[], extra={"tags": ["old"]}))),
    "present_field_ignores_legacy_extra": list(project_tags_of(
        SimpleNamespace(tags=["new"], extra={"tags": ["old"]}))),
    "legacy_absent_field": list(project_tags_of(
        SimpleNamespace(extra={"tags": ["Acme"]}))),
}

prefill_tags = stored_tags(["Diseño", "ACME"])
prefill = {
    "with_tags": ", ".join(prefill_tags),
    "single": ", ".join(stored_tags(["lanzamiento"])),
    "none": "",
    "placeholder": ", ".join(stored_tags(["acme", "lanzamiento"])),
}

# ============================================================================
# 4. messages and the stored shape
# ============================================================================
messages = {
    "invalid_echo": tag_refusal("acme/corp"),
    "invalid_too_long_echo": tag_refusal("a" * (MAX_TAG_LEN + 1)),
    "invalid_no_echo": tag_refusal("a" * 100_000),
    "too_many": too_many_notice(),
}

stored_shape = {
    "with_tags": {"tags": stored_tags(["Acme", "lanzamiento"])},
    "without_tags": {},
}

# ============================================================================
# 5. the shipped project-dialog box width and key line (unchanged by incT1)
# ============================================================================
tcss = (ROOT / "taskboard" / "taskboard.tcss").read_text(encoding="utf-8")
m = re.search(r"\.modal\s*\{[^}]*?(?<![\w-])width:\s*(\d+)", tcss)
box_width = int(m.group(1)) if m else 0
key_line = keymap.key_line(
    [("alt+s", "save"), ("alt+t", "start"), ("alt+d", "due"), ("esc", "cancel")],
    box_width - 8).plain
wrap_width = box_width - 8                 # MODAL_KEYS_W: 62 minus border/padding/scrollbar
label_width_max = box_width - 6            # box content minus border and padding
twelve_rows = len(textwrap.wrap(twelve_label, width=wrap_width))
if twelve_rows < 2:
    raise SystemExit("12-tag fixture must wrap to at least 2 rows")

o = {
    "max_tag_len": MAX_TAG_LEN,
    "max_tags": MAX_TAGS,
    "notice_echo_max": NOTICE_ECHO_MAX,
    "normalization": normalization,
    "stored": stored,
    "hostile": hostile,
    "project_tags": project_tags_examples,
    "in_use": {
        "label": label,
        "label_none": label_none,
        "counts": {tag: counts[tag] for tag in order},
        "order": order,
        "archived_excluded": True,
        "open_only": {
            "label": open_label,
            "counts": {tag: open_counts[tag] for tag in open_order},
        },
        "twelve": {
            "label": twelve_label,
            "count": len(twelve_order),
            "counts": {tag: twelve_counts[tag] for tag in twelve_order},
            "order": twelve_order,
            "label_width_max": label_width_max,
            "wrap_width": wrap_width,
            "wrapped_rows": twelve_rows,
        },
    },
    "prefill": prefill,
    "messages": messages,
    "stored_shape": stored_shape,
    "project_box_width": box_width,
    "project_key_line": key_line,
}

out = Path(__file__).with_name("examples.json")
out.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(o, indent=1, ensure_ascii=False))
print(f"\nwrote {out}")
