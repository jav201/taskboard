"""Compute inc11A examples oracle directly from the live `main` codebase."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import models  # noqa: E402


def compute() -> dict:
    # 1. Baseline empty-project JSON digest (proves omit-when-empty leaves existing JSON untouched)
    with tempfile.TemporaryDirectory(prefix="inc11a-ex-") as tmp:
        bpath = Path(tmp) / "board.json"
        p = models.Project(
            name="Client Portal",
            color="violet",
            status="on_track",
            pinned=True,
            start_date="2026-12-01",
            due_date="2027-01-22",
            tags=["web"],
            id="p-portal",
            stages=[{"id": "st1", "name": "Build", "start": "2026-12-01",
                     "end": "2026-12-18", "state": "active"}],
        )
        t = models.Task(title="OAuth flow", project_id="p-portal", phase="Doing", id="t1")
        board = models.Board([p], [t], path=bpath, settings={"migrations": {"links": 1, "milestones": 1}})
        raw = board._serialized()
        empty_sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()

    # 2. Baseline Project dataclass fields (notes, urls, images must append AFTER stages)
    base_fields = list(models.Project.__dataclass_fields__)

    # 3. Hostile from_dict payloads & expected normalized outputs
    hostile = [
        {"case": "none_values", "in": {"id": "p1", "name": "A", "notes": None, "urls": None, "images": None},
         "want": {"notes": "", "urls": [], "images": []}},
        {"case": "int_bool_dict", "in": {"id": "p2", "name": "B", "notes": 42, "urls": True, "images": {"a": 1}},
         "want": {"notes": "", "urls": [], "images": []}},
        {"case": "scalar_url_str", "in": {"id": "p3", "name": "C", "notes": ["x"], "urls": "https://a.invalid", "images": "a.png"},
         "want": {"notes": "", "urls": [], "images": []}},
        {"case": "mixed_list_items",
         "in": {"id": "p4", "name": "D", "notes": "ok",
                "urls": ["https://a.invalid", "", "   ", 7, None, "https://b.invalid"],
                "images": ["arch.png", "", "  ", False, {}, "flow.png"]},
         "want": {"notes": "ok", "urls": ["https://a.invalid", "https://b.invalid"], "images": ["arch.png", "flow.png"]}},
        {"case": "valid_full",
         "in": {"id": "p5", "name": "E", "notes": "::b:: Access ::\n- @ana",
                "urls": ["https://docs.example.invalid"], "images": ["diagram.png"]},
         "want": {"notes": "::b:: Access ::\n- @ana", "urls": ["https://docs.example.invalid"], "images": ["diagram.png"]}},
        {"case": "missing_keys", "in": {"id": "p6", "name": "F"},
         "want": {"notes": "", "urls": [], "images": []}},
        {"case": "bool_notes", "in": {"id": "p7", "name": "G", "notes": False},
         "want": {"notes": "", "urls": [], "images": []}},
        {"case": "whitespace_only_lists", "in": {"id": "p8", "name": "H", "notes": "   ", "urls": ["\t"], "images": ["\n"]},
         "want": {"notes": "   ", "urls": [], "images": []}},
    ]

    # 4. Pure detection cases
    detection = {
        "has_info": [
            {"case": "empty", "notes": "", "urls": [], "images": [], "want": False},
            {"case": "whitespace_notes", "notes": "   \n\t ", "urls": [], "images": [], "want": False},
            {"case": "blank_list_items", "notes": "", "urls": ["", "  "], "images": ["\n"], "want": False},
            {"case": "notes_only", "notes": "Release Tue 09:00", "urls": [], "images": [], "want": True},
            {"case": "url_only", "notes": "", "urls": ["https://a.invalid"], "images": [], "want": True},
            {"case": "image_only", "notes": "", "urls": [], "images": ["arch.png"], "want": True},
            {"case": "none_input", "special": "None", "want": False},
            {"case": "non_project_obj", "special": "object", "want": False},
        ],
        "find_info_tasks": {
            "project_id": "p1",
            "tasks": [
                {"id": "t1", "project_id": "p1", "title": "INFO", "notes": "env keys", "archived": False},
                {"id": "t2", "project_id": "p1", "title": "  info - creds", "urls": ["https://a.invalid"], "archived": False},
                {"id": "t3", "project_id": "p1", "title": "Project Info", "images": ["a.png"], "archived": False},
                {"id": "t4", "project_id": "p1", "title": "INFO", "notes": "archived", "archived": True},
                {"id": "t5", "project_id": "p1", "title": "INFO", "notes": "   ", "archived": False},
                {"id": "t6", "project_id": "p1", "title": "Information architecture", "notes": "design doc", "archived": False},
                {"id": "t7", "project_id": "p1", "title": "Update info page", "notes": "copy", "archived": False},
                {"id": "t8", "project_id": "p2", "title": "INFO", "notes": "other proj", "archived": False},
                {"id": "t9", "project_id": "p1", "title": "INFO: runbook", "notes": "steps", "archived": False},
            ],
            "want_ids": ["t1", "t2", "t3", "t9"],
        },
    }

    # 5. Migration cases
    migration = {
        "initial_archive": {
            "before_project": {"notes": "", "urls": [], "images": []},
            "task": {
                "notes": "\n  ::b:: Staging ::\n- ask @ana  \n",
                "urls": ["https://a.invalid", "https://b.invalid", ""],
                "images": ["arch.png", "  "],
                "archived": False,
            },
            "archive": True,
            "want_project": {
                "notes": "::b:: Staging ::\n- ask @ana",
                "urls": ["https://a.invalid", "https://b.invalid"],
                "images": ["arch.png"],
            },
            "want_task_archived": True,
            "want_result": {"added_notes": True, "added_urls": 2, "added_images": 1, "archived": True, "changed": True},
        },
        "append_keep": {
            "before_project": {
                "notes": "Existing notes\n",
                "urls": ["https://a.invalid"],
                "images": ["arch.png"],
            },
            "task": {
                "notes": "Extra line",
                "urls": ["https://a.invalid", "https://c.invalid"],
                "images": ["arch.png", "flow.png"],
                "archived": False,
            },
            "archive": False,
            "want_project": {
                "notes": "Existing notes\n\n---\nExtra line",
                "urls": ["https://a.invalid", "https://c.invalid"],
                "images": ["arch.png", "flow.png"],
            },
            "want_task_archived": False,
            "want_result": {"added_notes": True, "added_urls": 1, "added_images": 1, "archived": False, "changed": True},
        },
        "noop_keep": {
            "before_project": {
                "notes": "Existing notes",
                "urls": ["https://a.invalid"],
                "images": ["arch.png"],
            },
            "task": {
                "notes": "   \n ",
                "urls": ["https://a.invalid", " "],
                "images": ["arch.png"],
                "archived": False,
            },
            "archive": False,
            "want_project": {
                "notes": "Existing notes",
                "urls": ["https://a.invalid"],
                "images": ["arch.png"],
            },
            "want_task_archived": False,
            "want_result": {"added_notes": False, "added_urls": 0, "added_images": 0, "archived": False, "changed": False},
        },
    }

    # 6. Cross-board move_project contract
    move_project = {
        "refusal_template": "the target already holds images/{pid}",
        "step_template": "moved images/{pid}",
        "external_url": "https://docs.example.invalid/arch.png",
    }

    return {
        "baseline_project_fields": base_fields,
        "target_project_fields": base_fields + ["notes", "urls", "images"],
        "empty_roundtrip_sha256": empty_sha,
        "hostile_from_dict": hostile,
        "detection": detection,
        "migration": migration,
        "move_project": move_project,
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "examples.json"
    data = compute()
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(data)} sections, empty_sha={data['empty_roundtrip_sha256'][:12]})")
