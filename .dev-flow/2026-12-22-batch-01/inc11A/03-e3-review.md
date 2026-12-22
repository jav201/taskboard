# E3 Design & Security Review — inc11A (batch 2026-12-22-batch-01)

**Verdict: OK to advance to E4 (0 BLOCKER, 0 MAJOR, 0 MINOR — 1 alignment refinement applied inline as `R-E3-11A-1`).**

Reviewed shared interfaces `I-11-1`, `I-11-2`, `I-11-3` across `inc11A/01-requirements.md`,
`interfaces.md`, `graph-baseline-11A.cw.md`, `graph-11A.cw.md`, and `inc11A/examples/examples.json`.

## Architecture & layering checks

1. **Positional constructor compatibility (`I-11-1`):** `notes`, `urls`, `images` append
   strictly after `stages` on `models.Project`. All 13 pre-existing fields preserve exact order
   and defaults (`baseline_project_fields` prefix unchanged).
2. **One-way layered imports:** Keeping `INFO_TASK_TITLE_RE`, `MigrateResult`,
   `project_has_info`, `find_info_tasks`, and `migrate_task_to_project_info` in `models.py`
   (zero Textual imports) allows `views.py`, `boards.py`, `modals.py`, `report_html.py`,
   `project_info_view.py`, and `app.py` to read from one shared seat with zero circular imports.
3. **Inline alignment (`R-E3-11A-1`):** Aligned `Board._to_dict` (`LLR-6102.1`) with
   `project_has_info` (`LLR-6103.1`) so whitespace-only `notes` (e.g. `"   \n"`) are also
   omitted on serialization; `project_has_info(p)` is now equivalent to having at least one of
   `notes`/`urls`/`images` written to `board.json`.
4. **Forward compatibility (`inc11B`–`inc11D`):**
   - `inc11B` (`views.py`, `modals.py`) reads `models.project_has_info` and
     `models.find_info_tasks` directly.
   - `inc11C` (`project_info_view.py`, `app.py`) calls `models.migrate_task_to_project_info`
     inside an atomic `save_atomic()` + undo snapshot transaction, and stores pasted project
     images via existing `Board.image_dir(project.id)`.
   - `inc11D` (`report_html.py`) checks `models.project_has_info(p)` before extracting `"info"`
     and enforces the 2 MiB / 10 MiB offline embedding caps without reading local absolute paths
     into exported HTML.

## Security & I/O checks (external filesystem / untrusted JSON)

1. **Hostile JSON (`Project.from_dict`, `HLR-404` / `LLR-6101.3`):** Control bytes are stripped
   at `Board.load` (`clean_strings`); direct `Project.from_dict` calls coerce any non-`str`
   `notes` to `""` and filter `urls`/`images` to non-blank `str` items only, never raising.
2. **Team sync privacy (`team_sync.py:push`):** Verified `TeamState.push` serializes tasks
   only (`board._to_dict(t)`), never `Project` dicts — local project image paths never leave
   the machine via team sync.
3. **Cross-board image move (`boards.py`, `LLR-6105.1`–`.3`):**
   - `_refusal` already validates `pid` against `_ID` regex (blocks `..`, `/`, `\`) before
     checking `dst.image_dir(pid).exists()`.
   - `move_project` applies the exact `resolve().parent == images` boundary to `proj.id` so a
     symlink pointing outside `images/` is never followed, copied, deleted, or rewritten.
   - Atomic folder replacement uses `.{pid}.moving` + `os.replace` with cleanup on `OSError`.
   - Zero shared helper duplication: `move_project` can reuse one small `_rewrite_image_refs`
     helper across `proj` and `moving` tasks.
