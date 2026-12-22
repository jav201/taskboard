"""Batch 11 inc11A tests — Project Info model, persistence, migration engine, and move_project.

Requirements: .dev-flow/2026-12-22-batch-01/inc11A/01-requirements.md
  US-6101 · HLR-6101..6105 · LLR-6101.1..6105.3 · AT-6101..6105 · TC-7801..7813
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from taskboard import boards, models

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-22-batch-01/inc11A/examples/examples.json").read_text(
        encoding="utf-8"
    )
)


# --------------------------------------------------------------------------- #
# HLR-6101 / LLR-6101.1..3 — Project fields & total Project.from_dict
# --------------------------------------------------------------------------- #
def test_tc_7801_project_fields_order_and_project_keys():
    """TC-7801 (LLR-6101.1): notes/urls/images appended after stages; _PROJECT_KEYS updated."""
    fields = list(models.Project.__dataclass_fields__)
    assert fields == EXAMPLES["target_project_fields"]
    assert fields[-3:] == ["notes", "urls", "images"]
    assert {"notes", "urls", "images"} <= models._PROJECT_KEYS
    # Positional construction keeps pre-existing semantics untouched
    p = models.Project("Alpha", "blue", "paused")
    assert (p.name, p.color, p.status) == ("Alpha", "blue", "paused")
    assert (p.notes, p.urls, p.images) == ("", [], [])
    # Distinct default list instances per project (no shared mutable default)
    p2 = models.Project("Beta")
    p.urls.append("https://a.invalid")
    p.images.append("a.png")
    assert p2.urls == [] and p2.images == []


def test_tc_7802_from_dict_valid_fields_excluded_from_extra():
    """TC-7802 (LLR-6101.2): valid notes/urls/images stored in order, never leaked to extra."""
    case = next(c for c in EXAMPLES["hostile_from_dict"] if c["case"] == "valid_full")
    raw = {**case["in"], "custom_unknown": "keep-me"}
    p = models.Project.from_dict(raw)
    assert p.notes == case["want"]["notes"]
    assert p.urls == case["want"]["urls"]
    assert p.images == case["want"]["images"]
    assert "notes" not in p.extra
    assert "urls" not in p.extra
    assert "images" not in p.extra
    assert p.extra == {"custom_unknown": "keep-me"}


def test_tc_7803_from_dict_hostile_payloads_total():
    """TC-7803 (LLR-6101.3): hostile/non-str/non-list payloads never raise and normalize cleanly."""
    for entry in EXAMPLES["hostile_from_dict"]:
        p = models.Project.from_dict(dict(entry["in"]))
        assert p.notes == entry["want"]["notes"], entry["case"]
        assert p.urls == entry["want"]["urls"], entry["case"]
        assert p.images == entry["want"]["images"], entry["case"]
        assert {"notes", "urls", "images"}.isdisjoint(p.extra), entry["case"]


def test_at_6101_project_info_fields_and_total_from_dict():
    """AT-6101 (HLR-6101): end-to-end field order, _PROJECT_KEYS, and hostile load safety."""
    test_tc_7801_project_fields_order_and_project_keys()
    test_tc_7802_from_dict_valid_fields_excluded_from_extra()
    test_tc_7803_from_dict_hostile_payloads_total()


# --------------------------------------------------------------------------- #
# HLR-6102 / LLR-6102.1..2 — Omit-when-empty serialization & lossless round-trip
# --------------------------------------------------------------------------- #
def test_tc_7804_to_dict_omits_empty_and_whitespace_fields(tmp_path):
    """TC-7804 (LLR-6102.1): empty/whitespace notes/urls/images omitted; SHA-256 matches main."""
    bpath = tmp_path / "board.json"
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
    d = board._to_dict(p, with_created=True)
    assert {"notes", "urls", "images"}.isdisjoint(d)
    sha = hashlib.sha256(board._serialized().encode("utf-8")).hexdigest()
    assert sha == EXAMPLES["empty_roundtrip_sha256"]

    # Whitespace-only notes and blank list entries are also omitted (R-E3-11A-1)
    p_ws = models.Project(name="WS", notes="   \n\t ", urls=["", "  "], images=["\n"])
    d_ws = board._to_dict(p_ws, with_created=True)
    assert {"notes", "urls", "images"}.isdisjoint(d_ws)


def test_tc_7805_to_dict_roundtrip_and_no_extra_resurrection(tmp_path):
    """TC-7805 (LLR-6102.2): populated fields round-trip losslessly; cleared fields never resurrect."""
    bpath = tmp_path / "board.json"
    case = next(c for c in EXAMPLES["hostile_from_dict"] if c["case"] == "valid_full")["want"]
    p = models.Project(
        name="Client Portal",
        id="p-portal",
        notes=case["notes"],
        urls=list(case["urls"]),
        images=list(case["images"]),
        extra={"notes": "STALE", "urls": ["https://stale.invalid"], "images": ["stale.png"], "keep": 1},
    )
    board = models.Board([p], [], path=bpath)
    board.save_atomic()
    loaded = models.Board.load(bpath)
    lp = loaded.project_by_id("p-portal")
    assert lp is not None
    assert lp.notes == case["notes"]
    assert lp.urls == case["urls"]
    assert lp.images == case["images"]
    assert lp.extra == {"keep": 1}

    # Partial population writes only the non-empty key
    p_url_only = models.Project(name="UrlOnly", id="p-u", urls=["https://u.invalid"])
    du = board._to_dict(p_url_only, with_created=True)
    assert "urls" in du and "notes" not in du and "images" not in du

    # Clearing fields must never resurrect stale extra values
    lp.notes = ""
    lp.urls = []
    lp.images = []
    lp.extra["notes"] = "ZOMBIE"
    lp.extra["urls"] = ["https://zombie.invalid"]
    lp.extra["images"] = ["zombie.png"]
    loaded.save_atomic()
    reloaded = models.Board.load(bpath)
    rp = reloaded.project_by_id("p-portal")
    assert rp is not None
    assert (rp.notes, rp.urls, rp.images) == ("", [], [])
    raw_proj = json.loads(bpath.read_text(encoding="utf-8"))["projects"][0]
    assert {"notes", "urls", "images"}.isdisjoint(raw_proj)


def test_at_6102_omit_when_empty_and_lossless_roundtrip(tmp_path):
    """AT-6102 (HLR-6102): omit-when-empty parity and lossless save/load round-trip."""
    (tmp_path / "empty").mkdir()
    (tmp_path / "full").mkdir()
    test_tc_7804_to_dict_omits_empty_and_whitespace_fields(tmp_path / "empty")
    test_tc_7805_to_dict_roundtrip_and_no_extra_resurrection(tmp_path / "full")


# --------------------------------------------------------------------------- #
# HLR-6103 / LLR-6103.1..2 — project_has_info & find_info_tasks
# --------------------------------------------------------------------------- #
def test_tc_7806_project_has_info_total():
    """TC-7806 (LLR-6103.1): project_has_info handles every case and never raises."""
    for entry in EXAMPLES["detection"]["has_info"]:
        if entry.get("special") == "None":
            obj = None
        elif entry.get("special") == "object":
            obj = object()
        else:
            obj = models.Project(
                name=entry["case"],
                notes=entry["notes"],
                urls=list(entry["urls"]),
                images=list(entry["images"]),
            )
        assert models.project_has_info(obj) is entry["want"], entry["case"]


def test_tc_7807_find_info_tasks_filtering_and_order(tmp_path):
    """TC-7807 (LLR-6103.2): find_info_tasks filters title, project, archived, and payload."""
    spec = EXAMPLES["detection"]["find_info_tasks"]
    projs = [models.Project(name="P1", id="p1"), models.Project(name="P2", id="p2")]
    tasks = [
        models.Task(
            id=item["id"],
            project_id=item["project_id"],
            title=item["title"],
            phase="Backlog",
            notes=item.get("notes", ""),
            urls=list(item.get("urls", [])),
            images=list(item.get("images", [])),
            archived=item["archived"],
        )
        for item in spec["tasks"]
    ]
    board = models.Board(projs, tasks, path=tmp_path / "board.json")
    found = models.find_info_tasks(board, spec["project_id"])
    assert [t.id for t in found] == spec["want_ids"]


def test_at_6103_project_info_detection_helpers(tmp_path):
    """AT-6103 (HLR-6103): both pure detection helpers satisfy all positive & negative cases."""
    test_tc_7806_project_has_info_total()
    test_tc_7807_find_info_tasks_filtering_and_order(tmp_path)


# --------------------------------------------------------------------------- #
# HLR-6104 / LLR-6104.1..3 — migrate_task_to_project_info
# --------------------------------------------------------------------------- #
def _run_migration_case(key: str):
    spec = EXAMPLES["migration"][key]
    p = models.Project(
        name="Portal",
        id="p1",
        notes=spec["before_project"]["notes"],
        urls=list(spec["before_project"]["urls"]),
        images=list(spec["before_project"]["images"]),
    )
    t = models.Task(
        id="t-info",
        project_id="p1",
        title="INFO",
        phase="Backlog",
        notes=spec["task"]["notes"],
        urls=list(spec["task"]["urls"]),
        images=list(spec["task"]["images"]),
        archived=spec["task"]["archived"],
    )
    res = models.migrate_task_to_project_info(p, t, archive=spec["archive"])
    assert isinstance(res, models.MigrateResult)
    assert p.notes == spec["want_project"]["notes"]
    assert p.urls == spec["want_project"]["urls"]
    assert p.images == spec["want_project"]["images"]
    assert t.archived is spec["want_task_archived"]
    assert res._asdict() == spec["want_result"]


def test_tc_7808_migrate_initial_fill_and_archive():
    """TC-7808 (LLR-6104.1): initial fill strips outer blanks, deduplicates, archives task."""
    _run_migration_case("initial_archive")


def test_tc_7809_migrate_append_dedup_and_keep():
    """TC-7809 (LLR-6104.2): append uses \\n\\n---\\n separator, deduplicates, keeps task."""
    _run_migration_case("append_keep")


def test_tc_7810_migrate_noop_blank_or_duplicate():
    """TC-7810 (LLR-6104.3): blank/duplicate task with archive=False is a clean no-op."""
    _run_migration_case("noop_keep")


def test_at_6104_migrate_task_to_project_info():
    """AT-6104 (HLR-6104): initial fill, append+dedup, keep vs archive, and no-op."""
    test_tc_7808_migrate_initial_fill_and_archive()
    test_tc_7809_migrate_append_dedup_and_keep()
    test_tc_7810_migrate_noop_blank_or_duplicate()


# --------------------------------------------------------------------------- #
# HLR-6105 / LLR-6105.1..3 — Cross-board move_project image carry
# --------------------------------------------------------------------------- #
def _two_boards(tmp_path: Path):
    src_dir, dst_dir = tmp_path / "src", tmp_path / "dst"
    src_dir.mkdir(parents=True, exist_ok=True)
    dst_dir.mkdir(parents=True, exist_ok=True)
    p = models.Project(name="Portal", id="proj01", notes="Runbook", urls=["https://a.invalid"])
    t = models.Task(id="task01", project_id="proj01", title="Work", phase="Doing")
    src = models.Board([p], [t], path=src_dir / "board.json",
                       settings={"migrations": {"links": 1, "milestones": 1}})
    dst = models.Board([], [], path=dst_dir / "board.json",
                       settings={"migrations": {"links": 1, "milestones": 1}})
    src.save_atomic()
    dst.save_atomic()
    return src, dst


def test_tc_7811_move_refuses_existing_target_project_images(tmp_path):
    """TC-7811 (LLR-6105.1): plan_move refuses when dst already holds images/<project_id>."""
    src, dst = _two_boards(tmp_path)
    dst_img = dst.image_dir("proj01")
    dst_img.mkdir(parents=True, exist_ok=True)
    sentinel = dst_img / "keep.png"
    sentinel.write_bytes(b"KEEP")

    plan = boards.move_plan(src, dst, "proj01", set(), set())
    want = EXAMPLES["move_project"]["refusal_template"].format(pid="proj01")
    assert plan.refusal == want
    with pytest.raises(OSError, match="images/proj01"):
        boards.move_project(src, dst, "proj01", plan, "2026-12-22", ("Src", "Dst"))
    assert sentinel.read_bytes() == b"KEEP"
    assert models.Board.load(src.path).project_by_id("proj01") is not None


def test_tc_7812_move_project_carries_owned_images_and_rewrites(tmp_path):
    """TC-7812 (LLR-6105.2): owned project images move atomically and refs rewrite; external stay."""
    src, dst = _two_boards(tmp_path)
    p = src.project_by_id("proj01")
    assert p is not None
    owned_dir = src.image_dir("proj01")
    owned_dir.mkdir(parents=True, exist_ok=True)
    owned_file = owned_dir / "arch.png"
    owned_file.write_bytes(b"\x89PNG-ARCH")
    ext_file = tmp_path / "external.png"
    ext_file.write_bytes(b"\x89PNG-EXT")
    ext_url = EXAMPLES["move_project"]["external_url"]
    p.images = [str(owned_file.resolve()), str(ext_file.resolve()), ext_url]
    src.save_atomic()

    plan = boards.move_plan(src, dst, "proj01", set(), set())
    assert plan.refusal is None
    new_src, steps = boards.move_project(src, dst, "proj01", plan, "2026-12-22", ("Src", "Dst"))
    step_want = EXAMPLES["move_project"]["step_template"].format(pid="proj01")
    assert step_want in steps
    assert new_src.project_by_id("proj01") is None
    assert not owned_dir.exists()

    loaded_dst = models.Board.load(dst.path)
    dp = loaded_dst.project_by_id("proj01")
    assert dp is not None
    expected_moved = dst.image_dir("proj01") / "arch.png"
    assert expected_moved.read_bytes() == b"\x89PNG-ARCH"
    assert dp.images == [str(expected_moved), str(ext_file.resolve()), ext_url]
    assert dp.notes == "Runbook"
    assert dp.urls == ["https://a.invalid"]


def test_tc_7813_move_project_refuses_external_image_symlink(tmp_path):
    """TC-7813 (LLR-6105.3): symlink outside images/ is never followed, moved, or rewritten."""
    src, dst = _two_boards(tmp_path)
    outside = tmp_path / "outside_secret"
    outside.mkdir()
    secret_file = outside / "diagram.png"
    secret_file.write_bytes(b"SECRET")
    images_root = src.path.parent / "images"
    images_root.mkdir(parents=True, exist_ok=True)
    link_dir = images_root / "proj01"
    try:
        os.symlink(outside, link_dir, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks unavailable in this environment")

    p = src.project_by_id("proj01")
    assert p is not None
    orig_ref = str(link_dir / "diagram.png")
    p.images = [orig_ref]
    src.save_atomic()

    plan = boards.move_plan(src, dst, "proj01", set(), set())
    assert plan.refusal is None
    _new_src, steps = boards.move_project(src, dst, "proj01", plan, "2026-12-22", ("Src", "Dst"))
    step_want = EXAMPLES["move_project"]["step_template"].format(pid="proj01")
    assert step_want not in steps
    assert secret_file.read_bytes() == b"SECRET"
    assert not dst.image_dir("proj01").exists()
    dp = models.Board.load(dst.path).project_by_id("proj01")
    assert dp is not None
    assert dp.images == [orig_ref]


def test_at_6105_cross_board_move_project_images(tmp_path):
    """AT-6105 (HLR-6105): collision refusal, owned move + rewrite, and symlink boundary."""
    test_tc_7811_move_refuses_existing_target_project_images(tmp_path / "c1")
    test_tc_7812_move_project_carries_owned_images_and_rewrites(tmp_path / "c2")
    test_tc_7813_move_project_refuses_external_image_symlink(tmp_path / "c3")
