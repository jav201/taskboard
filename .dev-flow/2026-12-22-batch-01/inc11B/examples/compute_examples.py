"""Compute inc11B examples oracle directly from the live codebase (inc11A f67260d)."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import keymap, models, views  # noqa: E402

TODAY = date(2026, 12, 22)


def compute() -> dict:
    # 1. Baseline KEYMAP metrics
    pm_idx = next(i for i, k in enumerate(keymap.KEYMAP) if k.action == "postmortem")
    base_len = len(keymap.KEYMAP)

    # 2. Baseline band rule & gantt label on empty-info project (must stay 100% identical!)
    p_empty = models.Project(name="Legacy Cleanup", color="lime", id="p-legacy", due_date="2027-01-29")
    t_empty = models.Task(title="Drop v1 queues", project_id="p-legacy", phase="Doing", id="t-l1", due_date="2027-01-15")
    b_empty = models.Board([p_empty], [t_empty], path=Path("/tmp/nonexistent-b11b.json"))
    band_empty = views.KanbanBand(
        name="Legacy Cleanup", color="lime", project=p_empty,
        cols=[[t_empty]], done=[], rail=[], n_open=1, n_high=0,
    )
    empty_facts_194, empty_has_m = views.band_rule_facts(b_empty, band_empty, TODAY, False, 194)
    empty_band_plain = "".join(f[0] for f in empty_facts_194)

    # 3. Picker row target suffixes
    picker_rows = {
        "populated_with_info_task": "Client Portal  ·  on_track  ·  2 tasks  ·  info",
        "empty_with_info_task": "Mobile Checkout  ·  on_track  ·  1 task  ·  INFO↑",
        "empty_no_info_task": "Legacy Cleanup  ·  on_track  ·  1 task",
    }

    # 4. Indicator specs
    indicators = {
        "kanban_token": " · info",
        "gantt_token": "info",
        "stage_gantt_token": " · info",
        "empty_band_plain_194": empty_band_plain,
        "empty_band_has_milestone": empty_has_m,
        "gantt_wide_min": 26,
    }

    return {
        "seat": {
            "baseline_keymap_len": base_len,
            "target_keymap_len": base_len + 1,
            "postmortem_index": pm_idx,
            "target_project_info_index": pm_idx + 1,
            "key": "D",
            "show": "D",
            "action": "project_info",
            "label": "Project info",
            "views": ["kanban", "gantt"],
            "also": "the P list",
            "words": ["dossier", "brief", "notes", "links", "info", "wiki"],
            "global_entry": "D Project info",
        },
        "indicators": indicators,
        "picker_rows": picker_rows,
        "picker_title_snippet": "r postmortem · D info · esc close",
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "examples.json"
    data = compute()
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} (base_keymap={data['seat']['baseline_keymap_len']} -> {data['seat']['target_keymap_len']})")
