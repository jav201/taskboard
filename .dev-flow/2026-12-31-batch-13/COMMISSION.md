# Commission — batch 2026-12-31-batch-13 (Batch 13: Linux portability and hardening)

**Status:** commissioned by the owner on 2026-12-31 (Track 3 hardening and Linux fixes first, before Batch 14 Full Mouse Support), awaiting increment-list approval at the E0 gate.

- **Branch:** `feat/batch13-linux-hardening`, opened from `main` at `59b6bc5` (Batch 12 merged, PR 18).
- **Preceding housekeeping completed:** local Python 3.12 `.venv` created from `requirements.txt`, CLI symlink repointed, and 5 clean stale worktrees removed (`present-e` held for operator confirmation because of one untracked Oct 2026 decisions log).

## Scope

1. **inc13a — Linux portability (PR 8 harvest) and non-blocking board file doors (`B8-3`):**
   - **US-6301:** Executable cross-platform `.githooks/pre-commit` (`0755`, prefers `python3` on PATH with fallback to `python`).
   - **US-6302:** Portable local image opening in `taskboard/app.py` (`_open_local_image`), matching `_open_report` and Project Info (`os.startfile` where available, else `webbrowser.open(Path(ref).resolve().as_uri())`, keeping every existing path/extension safety gate).
   - **US-6303:** POSIX `PermissionError` fast-fail in `taskboard/boards.py` (`file_lock`), retrying `PermissionError` only on Windows (`os.name == "nt"`).
   - **US-6304 (`B8-3`):** Regular-file gate (`stat.S_ISREG`) in `taskboard/boards.py` (`peek_board`) and `taskboard/models.py` (`Board.load` and `_quarantine_corrupt_file`) so a POSIX FIFO, socket, device, or directory returns `file_unreadable` immediately without blocking or hanging startup.

2. **inc13b — Notification markup resilience (`B8-1`) and full atomic undo (`B8-5` remainder):**
   - **US-6305 (`B8-1`):** Malformed markup resilience in `taskboard/app.py` (`TaskboardApp.notify`), downgrading `markup=True` to `markup=False` when Textual's markup parser rejects `message`, so `Toast.render` never raises `MarkupError` while preserving tray recording, toast row rendering, and valid markup notices.
   - **US-6306 (`B8-5` remainder):** Atomic board writes (`Board.save_atomic`) across all remaining `action_undo` branches (`created`, `entry`, `milestones`, `migration`, single-task `cascade`, `templates`, and single-task/delete restore), joining the four branches (`plan`, `project_info`, `project_order`, multi-task `cascade`) that already save atomically.

## Explicitly excluded (verified already closed on `59b6bc5`)

- `B8-2` (first-outcome status-line room beside `y notices`) and `B8-5` for Plan keep undo were already closed in Batch 10 (`2026-12-21-batch-01`, `inc10A`, `US-6002`).
- Wayland/X11 clipboard fallback, idle tick repaint removal, `_strip`/`_pad` LRU memo, and Ubuntu+Windows Python 3.12 CI from PR 8 are already on `main`; PR 8 will be closed after Batch 13 merges.
- No UI layout changes in Batch 13; no prototype round required (Batch 14 Full Mouse Support will open with a prototype round).

## ID allocation

- **inc13a:** `US-6301..6304`, `HLR-6301..6304`, `LLR-6301.x..6304.x`, `TC-8101..8139`, `AT-6301..6304`.
- **inc13b:** `US-6305..6306`, `HLR-6305..6306`, `LLR-6305.x..6306.x`, `TC-8140..8169`, `AT-6305..6306`.
