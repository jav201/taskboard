"""Compute inc11D examples oracle directly from the live codebase (inc11C a766cd8)."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import models, people as people_mod, report_html, views  # noqa: E402

TODAY = date(2026, 12, 22)
INFO_IMG_MAX_BYTES = 2 * 1024 * 1024
INFO_IMG_TOTAL_MAX_BYTES = 10 * 1024 * 1024


def compute() -> dict:
    # 1. Baseline project keys from live extract on a minimal board
    p_empty = models.Project(name="Legacy Cleanup", color="lime", id="p-legacy")
    t_empty = models.Task(id="t1", project_id="p-legacy", title="Clean", phase="Doing")
    b = models.Board([p_empty], [t_empty], path=Path("/tmp/nonexistent-b11d.json"))
    d_base = report_html.extract([("eng", "Engineering", "violet", b)], {}, {}, TODAY,
                                 postmortem=False)
    base_proj_keys = sorted(d_base["projects"][0].keys())
    target_proj_keys = sorted(set(base_proj_keys) | {"info"})

    # 2. Live notes_html & valid_url outputs for Project Info
    ppl = {"ana": people_mod.Person(id="ana", name="Ana Torres", role="Lead")}
    sample_notes = "::b:: Staging ::\nDeploy with @ana & <b>escape</b>"
    sample_notes_html = report_html.notes_html(sample_notes, ppl)
    sample_notes_text = report_html._notes_text(sample_notes)

    url_probe = [
        "https://github.com/acme/portal",
        "http://staging.example.invalid",
        "javascript:alert(1)",
        "file:///etc/passwd",
        "data:text/html,<b>x</b>",
    ]
    url_results = {u: views.valid_url(u) for u in url_probe}

    return {
        "schema": {
            "baseline_project_keys": base_proj_keys,
            "target_project_keys": target_proj_keys,
            "info_keys": ["images", "notes_html", "notes_text", "urls"],
            "image_entry_keys": ["data_uri", "name", "note"],
        },
        "notes_oracle": {
            "raw": sample_notes,
            "notes_html": sample_notes_html,
            "notes_text": sample_notes_text,
        },
        "url_validation": url_results,
        "image_caps": {
            "max_bytes_per_image": INFO_IMG_MAX_BYTES,
            "max_total_bytes_per_report": INFO_IMG_TOTAL_MAX_BYTES,
            "allowed_mimes": {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".webp": "image/webp",
                ".bmp": "image/bmp",
            },
            "notes": {
                "over_single": "over 2 MiB limit",
                "over_total": "report 10 MiB image limit reached",
                "remote": "remote image (offline)",
                "missing": "missing",
                "unsupported": "unsupported image format",
                "unreadable": "unreadable",
            },
        },
        "image_security": {
            "rejected_uris": [
                "data:image/svg+xml;base64,PHN2Zz4=",
                "data:text/html;base64,PGI+eDwvYj4=",
                "javascript:alert(1)",
                "https://cdn.example.invalid/pic.png",
            ],
            "rejected_local_refs": [
                r"\\server\share\a.png",
                "//server/share/a.png",
                "file:///tmp/a.png",
                "vector.svg",
            ],
            "parent_marker": "secret_local_parent_dir_99",
        },
        "workspace_sections": {
            "section_id": "s-project-info",
            "section_key": "project-info",
            "sections_when_empty": ["gantt", "table", "notes", "milestones"],
            "sections_when_populated": ["project-info", "gantt", "table", "notes", "milestones"],
        },
        "deck_brief": {
            "css_class": "pi-deck",
        },
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "examples.json"
    data = compute()
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {out} "
        f"(proj_keys={len(data['schema']['baseline_project_keys'])}->"
        f"{len(data['schema']['target_project_keys'])}, "
        f"caps={data['image_caps']['max_bytes_per_image']}/"
        f"{data['image_caps']['max_total_bytes_per_report']})"
    )
