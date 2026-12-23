# Interfaces — batch 2026-12-23-batch-01 (batch 12)

Shared cross-module seams introduced or extended in Batch 12 (`inc12A`–`inc12C`).

## I-12-1 · Gantt layout presentation seam (`views.py` ↔ `app.py`)

- **`TaskboardApp.gantt_presentation: str = "stages"`** (session-level posture, matching
  `kanban_presentation`, `focus_presentation`, and `lanes_presentation`; values `"stages"`
  and `"tasks"`).
- **`views.render_view(..., gantt_presentation: str = "stages")`** (optional keyword-only
  default `"stages"` so every existing caller keeps exact pre-Batch-12 behavior).
  - When `mode == "gantt"` and `gantt_presentation == "tasks"`, `render_view` bypasses
    `stage_gantt` and calls `render_gantt(..., staged_hint=has_staged)`, where `has_staged`
    is `True` iff the board in scope holds at least one unarchived staged project.
  - When `mode == "gantt"` and `gantt_presentation == "stages"`, `render_view` runs the
    existing `_stage_scope` dispatch unchanged.
- **`views.render_gantt(..., staged_hint: bool = False)`** and
  **`views._gantt_frame(..., staged_hint: bool = False)`**:
  - When `staged_hint` is `False` (default), frame output is 100% byte-for-byte identical to
    `main` `588823e`.
  - When `staged_hint` is `True`, appends a subtle dim header cue (`" · all projects (⇥ stages)"`
    when unfocused, or `" · ⇥ stages"` when focused) if and only if it fits beside `right`
    with at least 2 spaces of separation.
- **`views.stage_gantt(...)`**:
  - When `scope.focused is None`, counts unarchived projects without stages on `board`; when
    `unstaged_n > 0`, appends a subtle dim header cue
    `f" · {unstaged_n} without stages (⇥ all)"` after `title` if and only if it fits beside
    `right` with at least 2 spaces of separation (preserving `"◆ GANTT · STAGES"` in head and
    `head.endswith(right)`).

## I-12-2 · Key seat `Tab` scoping (`keymap.py` ↔ `app.py` ↔ `README.md`)

- **`keymap.KEYMAP`** updates the existing `tab` (`⇥`, `toggle_presentation`, `Layout`) row
  in place from `views=("kanban", "focus", "swimlanes")` to
  `views=("kanban", "focus", "swimlanes", "gantt")`.
  - `len(KEYMAP)` remains `78` (no new row added; `Global` line unchanged).
  - `bar_keys("gantt")` includes `⇥ Layout`; `ctrl+p` Palette lists `⇥  Layout` as live in
    Gantt (`works in Gantt, Kanban, Focus or Lanes`).
  - `TaskboardApp.action_toggle_presentation` adds an `elif self.view_mode == "gantt":`
    branch with `modes = ("stages", "tasks")` (automatically discovered by
    `test_colour_budget_app.py::presentations()`).

## I-12-3 · Internal performance seams (`inc12B` / `inc12C`)

- **`CaptureView._flush`** (`taskboard/app.py`): cancels any pending `self._timer` after a
  successful pad flush (prevents duplicate timer-driven flushes).
- **`plan._WorkdayTable`** (`taskboard/plan.py`, private helper inside `schedule`): precomputes
  ordinal workday lookup tables over the active schedule window so `_layout`, `_window`, and
  `_latest_fit` preserve exact results of `dates.*` while avoiding per-day `Calendar` loops.
- **`postmortem_view._HISTORY_CACHE`** (`taskboard/postmortem_view.py`, private cache inside
  `compile_for`): keyed by `(resolved_path, st_mtime_ns, st_size)` with automatic invalidation
  on stat mismatch or `OSError` (never alters `postmortem.compile_postmortem` purity).
