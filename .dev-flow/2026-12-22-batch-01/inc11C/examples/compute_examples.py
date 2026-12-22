"""Compute inc11C examples oracle directly from the live codebase (inc11B ba50fc6)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from taskboard import models, tray, views  # noqa: E402

DRAWER_W_WIDE = 68
DRAWER_W_MID = 56
DRAWER_WIDE_MIN = 145
PALETTE_CMD_TITLE = "Move task into Project info"


def _geometry_case(width: int) -> dict:
    side = width >= tray.PANEL_SIDE_MIN
    full = not side
    mid = side and width < DRAWER_WIDE_MIN
    panel_w = width if full else (DRAWER_W_MID if mid else DRAWER_W_WIDE)
    return {
        "width": width,
        "side": side,
        "full": full,
        "mid": mid,
        "panel_w": panel_w,
        "viewport_visible": side,
    }


def _migration_oracle() -> dict:
    # Scenario 1: empty project + legacy INFO task -> archive=True
    p1 = models.Project(name="Mobile Checkout", color="sky", id="p-mobile")
    t1 = models.Task(
        id="t-m-info", project_id="p-mobile", title="INFO", phase="Backlog",
        notes="Sandbox BIN 4111", urls=["https://sandbox.example.invalid"],
        images=["diagram.png"],
    )
    b1 = models.Board([p1], [t1], path=Path("/tmp/nonexistent-b11c-1.json"))
    found_1 = [t.id for t in models.find_info_tasks(b1, p1.id)]
    res_1 = models.migrate_task_to_project_info(p1, t1, archive=True)

    # Scenario 2: populated project + second task with overlapping URL/image -> archive=False
    p2 = models.Project(
        name="Client Portal", color="violet", id="p-portal",
        notes="Existing notes", urls=["https://a.example.invalid"],
        images=["arch.png"],
    )
    t2 = models.Task(
        id="t-p-info", project_id="p-portal", title="Project Info update", phase="Backlog",
        notes="New line",
        urls=["https://a.example.invalid", "https://b.example.invalid"],
        images=["arch.png", "deploy.png"],
    )
    b2 = models.Board([p2], [t2], path=Path("/tmp/nonexistent-b11c-2.json"))
    found_2 = [t.id for t in models.find_info_tasks(b2, p2.id)]
    res_2 = models.migrate_task_to_project_info(p2, t2, archive=False)

    return {
        "initial_archive": {
            "detected_ids": found_1,
            "result": res_1._asdict(),
            "notes_after": p1.notes,
            "urls_after": list(p1.urls),
            "images_after": list(p1.images),
            "task_archived_after": t1.archived,
        },
        "append_dedup_keep": {
            "detected_ids": found_2,
            "result": res_2._asdict(),
            "notes_after": p2.notes,
            "urls_after": list(p2.urls),
            "images_after": list(p2.images),
            "task_archived_after": t2.archived,
        },
    }


def compute() -> dict:
    r0a_ex_path = ROOT / ".dev-flow/2026-12-18-batch-02/incR0a/examples/examples.json"
    r0a_ex = json.loads(r0a_ex_path.read_text(encoding="utf-8"))
    base_textual = list(r0a_ex["textual_listed"])
    after_textual = sorted(base_textual + [PALETTE_CMD_TITLE])

    urls_probe = [
        "https://github.com/acme/portal",
        "http://local.example.invalid",
        "javascript:alert(1)",
        "file:///etc/passwd",
        "ftp://files.example.invalid",
        "not-a-url",
    ]
    url_validation = {u: views.valid_url(u) for u in urls_probe}

    return {
        "geometry": {
            "panel_side_min": tray.PANEL_SIDE_MIN,
            "drawer_w_wide": DRAWER_W_WIDE,
            "drawer_w_mid": DRAWER_W_MID,
            "drawer_wide_min": DRAWER_WIDE_MIN,
            "cases": [_geometry_case(w) for w in (196, 145, 144, 120, 119, 80)],
        },
        "palette_command": {
            "title": PALETTE_CMD_TITLE,
            "main_textual_before": base_textual,
            "main_textual_after": after_textual,
        },
        "url_validation": url_validation,
        "image_gate": {
            "allowed_exts": sorted(models.IMAGE_EXTS),
            "rejected_refs": [
                r"\\server\share\a.png",
                "//server/share/a.png",
                "file:///tmp/a.png",
                "notes.exe",
            ],
        },
        "migration_oracle": _migration_oracle(),
        "hostile_markup": [
            "[LINK=http://e]x",
            "[b]evil[/b] \\ :smile:",
            "[@click=app.quit]boom[/]",
        ],
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "examples.json"
    data = compute()
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {out} "
        f"(panel_side_min={data['geometry']['panel_side_min']}, "
        f"textual_after={data['palette_command']['main_textual_after']})"
    )
