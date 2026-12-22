"""Mutant battery for Batch 11 inc11C (project_info_view.py, app.py, taskboard.tcss).

Each mutant injects one targeted regression for one LLR negative control with strict
backup/restore inside try/finally so the working tree stays clean.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
PIV = ROOT / "taskboard/project_info_view.py"
APP = ROOT / "taskboard/app.py"
TEST = "tests/test_batch11_inc11c.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6120.1-side",
        APP,
        "        side = size.width >= PANEL_SIDE_MIN\n"
        "        mid = side and size.width < DRAWER_WIDE_MIN",
        "        side = True\n"
        "        mid = side and size.width < DRAWER_WIDE_MIN",
        "test_tc_7900_drawer_geometry_and_resize",
    ),
    (
        "M02-LLR-6120.1-mid",
        APP,
        "        mid = side and size.width < DRAWER_WIDE_MIN",
        "        mid = False",
        "test_tc_7900_drawer_geometry_and_resize",
    ),
    (
        "M03-LLR-6120.2-toggle",
        APP,
        "        if self._pinfo_open and self._pinfo_pid == project.id and not from_list:\n"
        "            self._pinfo_close()\n"
        "            return",
        "        if False:\n"
        "            self._pinfo_close()\n"
        "            return",
        "test_tc_7901_drawer_open_toggle_switch_and_esc_priority",
    ),
    (
        "M04-LLR-6120.2-esc",
        APP,
        "        if self._pinfo_active():\n"
        "            self._pinfo_close()\n"
        "            return",
        "        if False:\n"
        "            self._pinfo_close()\n"
        "            return",
        "test_tc_7901_drawer_open_toggle_switch_and_esc_priority",
    ),
    (
        "M05-LLR-6120.3-tray",
        APP,
        "        if self._pinfo_open:\n"
        "            self._pinfo_close()\n"
        "        self._tray_read(full=True)",
        "        if False:\n"
        "            self._pinfo_close()\n"
        "        self._tray_read(full=True)",
        "test_tc_7902_drawer_tray_board_switch_and_narrow_close",
    ),
    (
        "M06-LLR-6120.3-switch",
        APP,
        "        board = Board.load(entry.path)\n"
        "        if self._pinfo_open:\n"
        "            self._pinfo_close()",
        "        board = Board.load(entry.path)\n"
        "        if False:\n"
        "            self._pinfo_close()",
        "test_tc_7902_drawer_tray_board_switch_and_narrow_close",
    ),
    (
        "M07-LLR-6121.1-links",
        PIV,
        '        out.append(f"[{i}] ", style=f"bold {HEX[\'accent\']}")',
        '        out.append("- ", style=f"bold {HEX[\'accent\']}")',
        "test_tc_7903_pure_formatters_markup_inert",
    ),
    (
        "M08-LLR-6121.2-corrupt",
        PIV,
        "    except (OSError, Image.DecompressionBombError, ValueError):\n"
        '        return Text(f"unreadable image: {path.name}", style=HEX["dim"])',
        "    except MemoryError:\n"
        '        return Text(f"unreadable image: {path.name}", style=HEX["dim"])',
        "test_tc_7904_halfblock_image_renderer_and_fallbacks",
    ),
    (
        "M09-LLR-6121.3-migbanner",
        PIV,
        '        if cands:\n'
        '            mig_box.update(format_mig_banner(cands[0]))\n'
        '            mig_box.add_class("-show")',
        '        if False:\n'
        '            mig_box.update(format_mig_banner(cands[0]))\n'
        '            mig_box.add_class("-show")',
        "test_tc_7905_drawer_mig_banner_and_empty_state",
    ),
    (
        "M10-LLR-6122.1-digits",
        APP,
        "        if self._pinfo_active() and mode in VIEW_ORDER[:9]:\n"
        "            self._pinfo_open_url_index(VIEW_ORDER.index(mode))\n"
        "            return",
        "        if False:\n"
        "            self._pinfo_open_url_index(VIEW_ORDER.index(mode))\n"
        "            return",
        "test_tc_7906_drawer_digits_and_o_open_urls",
    ),
    (
        "M11-LLR-6122.2-img-gate",
        APP,
        '            if ref.startswith(("\\\\\\\\", "//")) or ref.lower().startswith("file://"):\n'
        "                continue",
        "            if False:\n"
        "                continue",
        "test_tc_7907_drawer_O_opens_images_raw_safely",
    ),
    (
        "M12-LLR-6122.3-migkey",
        APP,
        "        if self._pinfo_active():\n"
        "            self._pinfo_migrate_detected()\n"
        "            return",
        "        if False:\n"
        "            self._pinfo_migrate_detected()\n"
        "            return",
        "test_tc_7908_drawer_scroll_edit_and_migrate_keys",
    ),
    (
        "M13-LLR-6123.1-urlfilter",
        PIV,
        "        urls = [v for v in (valid_url(ln.strip()) for ln in raw_urls) if v]",
        "        urls = [ln.strip() for ln in raw_urls if ln.strip()]",
        "test_tc_7909_edit_modal_ink_mentions_preview_and_validation",
    ),
    (
        "M14-LLR-6123.2-pasteext",
        PIV,
        "                if Path(p).suffix.lower() in IMAGE_EXTS and os.path.isfile(p):",
        "                if os.path.isfile(p):",
        "test_tc_7910_edit_modal_clipboard_paste_image",
    ),
    (
        "M15-LLR-6124.1-basename",
        PIV,
        '    names = ", ".join(Path(x).name for x in images)',
        '    names = ", ".join(str(x) for x in images)',
        "test_tc_7911_migrate_modal_preview_basenames_and_choices",
    ),
    (
        "M16-LLR-6124.2-mainonly",
        APP,
        "        if self.screen_stack and (\n"
        "            screen is self.screen_stack[0] or isinstance(screen, (HelpModal, HelpScreen))\n"
        "        ):",
        "        if True:",
        "test_tc_7912_palette_system_command_main_screen_only",
    ),
    (
        "M17-LLR-6124.3-inbox",
        APP,
        '        if not (task.notes.strip() or task.urls or task.images):\n'
        '            return self._pinfo_refuse("Selected task has no notes, URLs, or images to move.")',
        '        if False:\n'
        '            return self._pinfo_refuse("Selected task has no notes, URLs, or images to move.")',
        "test_tc_7913_palette_migrate_any_project_task_and_refusals",
    ),
    (
        "M18-LLR-6125.1-rollback",
        APP,
        "        except (OSError, PermissionError) as exc:\n"
        "            project.notes = before_notes\n"
        "            project.urls = before_urls\n"
        "            project.images = before_images\n"
        "            task.archived = before_archived",
        "        except (OSError, PermissionError) as exc:\n"
        "            pass",
        "test_tc_7914_atomic_save_and_rollback_on_oserror",
    ),
    (
        "M19-LLR-6126.1-undo-edit",
        APP,
        '                project.notes = info.get("notes", "")\n'
        '                project.urls = list(info.get("urls", ()))',
        "                pass",
        "test_tc_7916_undo_project_info_edit_and_error_rollback",
    ),
    (
        "M20-LLR-6126.2-undo-arch",
        APP,
        '                if task is not None and info.get("task_archived") is not None:\n'
        '                    task.archived = bool(info["task_archived"])',
        "                if False:\n"
        "                    pass",
        "test_tc_7917_undo_project_info_migration_and_stale_skip",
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
            with tempfile.TemporaryDirectory(prefix="mut11c-") as h:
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
        print(f"{mid:26s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc11C (batch 2026-12-22-batch-01)",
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
