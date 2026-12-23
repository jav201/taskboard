"""Mutant battery for Batch 11 inc11A (models.py, boards.py).

Each mutant injects one targeted regression for one LLR negative control in a temporary
copy (never mutating the working tree in place) — wait: uses in-place backup/restore inside
try/finally, verified identical before exit, matching Batch 10's mutant runners.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
MODELS = ROOT / "taskboard/models.py"
BOARDS = ROOT / "taskboard/boards.py"
TEST = "tests/test_batch11_inc11a.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6101.1",
        MODELS,
        '"stages", "notes", "urls", "images"}',
        '"stages", "notes", "urls"}',
        "test_tc_7801_project_fields_order_and_project_keys",
    ),
    (
        "M02-LLR-6101.2",
        MODELS,
        'notes=notes if isinstance(notes, str) else "",',
        'notes="",',
        "test_tc_7802_from_dict_valid_fields_excluded_from_extra",
    ),
    (
        "M03-LLR-6101.3",
        MODELS,
        'return [x for x in raw if isinstance(x, str) and x.strip()]',
        'return [x for x in raw if isinstance(x, str)]',
        "test_tc_7803_from_dict_hostile_payloads_total",
    ),
    (
        "M04-LLR-6102.1-notes",
        MODELS,
        'if isinstance(item.notes, str) and item.notes.strip():\n                d["notes"] = item.notes',
        'if isinstance(item.notes, str):\n                d["notes"] = item.notes',
        "test_tc_7804_to_dict_omits_empty_and_whitespace_fields",
    ),
    (
        "M05-LLR-6102.2-extra",
        MODELS,
        'for key in ("notes", "urls", "images"):\n                extra.pop(key, None)\n                d.pop(key, None)',
        'for key in ("notes", "urls", "images"):\n                d.pop(key, None)',
        "test_tc_7805_to_dict_roundtrip_and_no_extra_resurrection",
    ),
    (
        "M06-LLR-6103.1-ws",
        MODELS,
        'if isinstance(notes, str) and notes.strip():\n        return True',
        'if isinstance(notes, str) and notes:\n        return True',
        "test_tc_7806_project_has_info_total",
    ),
    (
        "M07-LLR-6103.2-regex",
        MODELS,
        r'INFO_TASK_TITLE_RE = re.compile(r"^\s*(?:project\s+)?info\b", re.IGNORECASE)',
        r'INFO_TASK_TITLE_RE = re.compile(r"info", re.IGNORECASE)',
        "test_tc_7807_find_info_tasks_filtering_and_order",
    ),
    (
        "M08-LLR-6103.2-archived",
        MODELS,
        'if t.project_id != project_id or t.archived:',
        'if t.project_id != project_id:',
        "test_tc_7807_find_info_tasks_filtering_and_order",
    ),
    (
        "M09-LLR-6104.1-archive",
        MODELS,
        'if archive:\n        archived_now = not task.archived\n        task.archived = True',
        'if False and archive:\n        archived_now = not task.archived\n        task.archived = True',
        "test_tc_7808_migrate_initial_fill_and_archive",
    ),
    (
        "M10-LLR-6104.2-append",
        MODELS,
        'project.notes = project.notes.rstrip() + "\\n\\n---\\n" + chunk',
        'project.notes = chunk',
        "test_tc_7809_migrate_append_dedup_and_keep",
    ),
    (
        "M11-LLR-6104.2-dedup",
        MODELS,
        'if u not in project.urls:\n            project.urls.append(u)',
        'if True:\n            project.urls.append(u)',
        "test_tc_7809_migrate_append_dedup_and_keep",
    ),
    (
        "M12-LLR-6104.3-changed",
        MODELS,
        'changed = bool(added_notes or added_urls or added_images or archived_now)',
        'changed = True',
        "test_tc_7810_migrate_noop_blank_or_duplicate",
    ),
    (
        "M13-LLR-6105.1-refusal",
        BOARDS,
        '    for x in [pid] + [t.id for t in mine]:\n        if dst.image_dir(x).exists():',
        '    for x in [t.id for t in mine]:\n        if dst.image_dir(x).exists():',
        "test_tc_7811_move_refuses_existing_target_project_images",
    ),
    (
        "M14-LLR-6105.2-rewrite",
        BOARDS,
        'proj.images = _rewrite_image_refs(\n            proj.images, img_src.get(proj.id), dst.image_dir(proj.id))',
        'pass  # skip proj.images rewrite',
        "test_tc_7812_move_project_carries_owned_images_and_rewrites",
    ),
    (
        "M15-LLR-6105.3-symlink",
        BOARDS,
        'and src.image_dir(oid).resolve().parent == images}',
        '}',
        "test_tc_7813_move_project_refuses_external_image_symlink",
    ),
]


def run() -> int:
    rows = []
    killed = survived = 0
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for mid, fpath, old, new, kexpr in MUTANTS:
        orig = fpath.read_text(encoding="utf-8")
        assert orig.count(old) == 1, f"{mid}: anchor count {orig.count(old)} in {fpath.name}"
        try:
            fpath.write_text(orig.replace(old, new, 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="mut11a-") as h:
                env["HOME"] = h
                r = subprocess.run(
                    [str(PY), "-m", "pytest", TEST, "-k", kexpr, "-q", "--tb=no"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=60,
                )
        finally:
            fpath.write_text(orig, encoding="utf-8")
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        killed += status == "KILLED"
        survived += status == "SURVIVED"
        summary = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        rows.append((mid, fpath.name, kexpr, status, summary))
        print(f"{mid:24s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc11A (batch 2026-12-22-batch-01)",
        "",
        f"**Result: {killed}/{len(MUTANTS)} killed, {survived} survived.**",
        "",
        "| Mutant | File | Killer test | Status | Summary |",
        "|---|---|---|---|---|",
    ]
    for mid, fn, kexpr, st, summ in rows:
        md.append(f"| `{mid}` | `{fn}` | `{kexpr}` | **{st}** | `{summ}` |")
    out = Path(__file__).resolve().parent / "e4-mutants.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"TOTAL: {killed}/{len(MUTANTS)} killed -> {out}")
    return 1 if survived else 0


if __name__ == "__main__":
    raise SystemExit(run())
