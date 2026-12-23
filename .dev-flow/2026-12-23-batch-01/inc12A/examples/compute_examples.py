"""Compute committed expected examples for Batch 12 inc12A against live main (588823e)."""
from __future__ import annotations

import hashlib
import json
import tempfile
from datetime import date
from pathlib import Path

from taskboard import keymap, models, views

TODAY = date(2026, 12, 23)
OUT = Path(__file__).resolve().parent / "examples.json"


def _stageless_board(tmp_path: Path) -> models.Board:
    p1 = models.Project(name="Alpha Unstaged", color="sky", id="p-alpha", due_date="2027-01-20")
    p2 = models.Project(name="Beta Unstaged", color="lime", id="p-beta", due_date="2027-01-28")
    tasks = [
        models.Task(id="t1", project_id="p-alpha", title="API cleanup", phase="Doing",
                    start_date="2026-12-21", due_date="2027-01-05"),
        models.Task(id="t2", project_id="p-beta", title="Migrate auth", phase="Backlog",
                    due_date="2027-01-12"),
        models.Task(id="t3", project_id=None, title="Inbox note", phase="Backlog"),
    ]
    return models.Board(
        [p1, p2], tasks, path=tmp_path / "board.json",
        settings={"migrations": {"links": 1, "milestones": 1},
                  "seen_view_renumber_2026_07": True,
                  "calendar": {"weekend": [5, 6], "countries": ["MX", "US"]}},
    )


def main() -> None:
    tab = next(k for k in keymap.KEYMAP if k.action == "toggle_presentation")
    with tempfile.TemporaryDirectory(prefix="ex12a_") as td:
        b = _stageless_board(Path(td))
        base_118 = views.render_gantt(b, False, "t1", today=TODAY, width=118, height=30)
        base_80 = views.render_gantt(b, False, "t1", today=TODAY, width=80, height=24)

    # Expected works_in string after adding "gantt" to tab.views (keymap.VIEW_ORDER order:
    # swimlanes=Lanes, gantt=Gantt, kanban=Kanban, focus=Focus -> keymap.works_in order!)
    sim_tab = keymap.Key(
        tab.keys, tab.show, tab.action, tab.label,
        universal=tab.universal, priority=tab.priority,
        views=("kanban", "focus", "swimlanes", "gantt"),
        primary=tab.primary, group=tab.group, bar=tab.bar,
        words=tab.words, also=tab.also,
    )
    works_after = keymap.works_in(sim_tab)

    data = {
        "today": TODAY.isoformat(),
        "seat": {
            "keymap_len": len(keymap.KEYMAP),
            "tab_views_before": list(tab.views or ()),
            "tab_views_after": ["kanban", "focus", "swimlanes", "gantt"],
            "tab_show": tab.show,
            "tab_label": tab.label,
            "tab_action": tab.action,
            "works_in_before": keymap.works_in(tab),
            "works_in_after": works_after,
            "refuse_view_after": keymap.refuse_view(sim_tab),
        },
        "empty_stages_outcome": "No project has stages yet — press p in Kanban to plan stages.",
        "cues": {
            "stages_unstaged_2": " · 2 without stages (⇥ all)",
            "stages_unstaged_1": " · 1 without stages (⇥ all)",
            "tasks_unfocused": " · all projects (⇥ stages)",
            "tasks_focused": " · ⇥ stages",
        },
        "stageless_gantt_sha256": {
            "118x30": hashlib.sha256(base_118.plain.encode("utf-8")).hexdigest(),
            "80x24": hashlib.sha256(base_80.plain.encode("utf-8")).hexdigest(),
        },
        "colour_budget_pairs_after": 18,
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"WROTE {OUT}")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
