"""Compute deterministic examples for inc10A (batch 2026-12-21-batch-01).

Run from repo root:
    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python .dev-flow/2026-12-21-batch-01/inc10A/examples/compute_examples.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from rich.cells import cell_len

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))

from taskboard import ribbon, tray

OUT = HERE / "examples.json"

ENGLISH_WORDS = {
    "↵": ["enter"],
    "del": ["delete"],
    "esc": ["escape"],
    "⇥": ["tab"],
    "r": ["retro", "metrics"],
    "y": ["tray"],
    "␣": ["space"],
    "^s": ["ctrl+s"],
}

RETIRED_SPANISH = [
    "carriles", "cronograma", "tarjetas", "enfoque", "cadenas", "flujo",
    "reunión", "reunion", "personas", "configuración", "configuracion",
    "ajustes", "retrospectiva", "cierre", "métricas", "metricas",
    "lecciones aprendidas", "nuevo proyecto", "proyecto nuevo", "avisos", "bandeja",
]

README_CTRL_P_ROW = (
    "| `ctrl+p` | Palette | Find any command by its key, its name or an English alias and run it; "
    "in a view where it does not work it says where it does. `?` in the help opens it too, "
    "and Textual's own commands (Keys, Theme, Screenshot) follow the app's |"
)

PM_KEYS_NEW = [
    ("esc", "Close", "closes the postmortem"),
    ("⇥ ⇧⇥", "Section", "jumps to the next / previous section"),
    ("↑↓ j k pgup pgdn", "Scroll", "scrolls a row or a page (mouse wheel too)"),
    ("H", "Report", "writes this project's report"),
    ("o", "Open", "opens the report H wrote (10 s)"),
    ("?", "Keys", "lists these keys"),
]

PM_BOX_WIDTH = 72
PM_BOX_INNER = PM_BOX_WIDTH - 6  # border: round (2) + padding: 0 2 (4)

FULL_MESSAGE_OLD = (
    "history.jsonl is full (32 MiB): this change was not logged \u2014 rename "
    "the file to start a new log. The board is saved."
)
FULL_MESSAGE_NEW = (
    "history.jsonl full (32 MiB): not logged \u2014 rename to restart. The board is saved."
)


def main() -> None:
    pm_lines = ["  " + f"{show:<18}" + does for show, _lbl, does in PM_KEYS_NEW]
    pm_widths = [cell_len(ln) for ln in pm_lines]
    assert max(pm_widths) <= PM_BOX_INNER, (pm_widths, PM_BOX_INNER)

    clock_cells = 72
    toast_check = {}
    for w in (196, 194, 120, 80):
        room = tray.toast_room(w, clock_cells)
        rendered_new = tray.toast_row("warning", "Transition log", FULL_MESSAGE_NEW, room,
                                      main=True).plain
        rendered_old = tray.toast_row("warning", "Transition log", FULL_MESSAGE_OLD, room,
                                      main=True).plain
        toast_check[str(w)] = {
            "room": room,
            "new_plain": rendered_new,
            "new_cells": cell_len(rendered_new),
            "new_has_saved": "The board is saved." in rendered_new,
            "new_clipped": rendered_new.endswith("\u2026") or ("\u2026  \u00b7 y" in rendered_new),
            "old_has_saved": "The board is saved." in rendered_old,
        }

    # B8-2: first-outcome counter cells vs empty tray at standard widths
    counter_room = {}
    for w in (196, 194, 118, 80):
        cw = w - 2
        c_empty = ribbon.format_counter(0, 0, False, cw).cell_len
        c_first = ribbon.format_counter(0, 0, True, cw).cell_len
        counter_room[str(w)] = {
            "content_width": cw,
            "empty_counter_cells": c_empty,
            "first_outcome_counter_cells": c_first,
            "old_ladder_width": ribbon.outcome_room(cw, c_empty) - 9,
            "new_ladder_width": ribbon.outcome_room(cw, c_first) - 9,
            "delta_cells": (ribbon.outcome_room(cw, c_empty) - ribbon.outcome_room(cw, c_first)),
        }

    data = {
        "palette": {
            "words": ENGLISH_WORDS,
            "rows_with_words": len(ENGLISH_WORDS),
            "retired_spanish": RETIRED_SPANISH,
            "readme_ctrl_p_row": README_CTRL_P_ROW,
        },
        "pm_keys": {
            "box_width": PM_BOX_WIDTH,
            "box_inner": PM_BOX_INNER,
            "scroll_does_old": "scrolls the body a row or a page (the mouse wheel too)",
            "scroll_does_new": PM_KEYS_NEW[2][2],
            "lines": pm_lines,
            "line_widths": pm_widths,
            "max_line_width": max(pm_widths),
        },
        "full_message": {
            "old": FULL_MESSAGE_OLD,
            "old_len": len(FULL_MESSAGE_OLD),
            "new": FULL_MESSAGE_NEW,
            "new_len": len(FULL_MESSAGE_NEW),
            "clock_cells": clock_cells,
            "toast_at_width": toast_check,
        },
        "first_outcome": {
            "widths": counter_room,
        },
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
