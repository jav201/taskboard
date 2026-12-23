# E3 Design & Security Review — inc11C (batch 2026-12-22-batch-01)

**Verdict: OK to advance to E4 (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Reviewed `inc11C/01-requirements.md`, `inc11C/examples/examples.json`,
`inc11C/graph-baseline-11C.cw.md`, and `inc11C/graph-11C.cw.md` against the approved Variant A
prototype verdict and Batch 11 shared interfaces (`I-11-1`–`I-11-4`).

## 1. Architecture & one-way layering

- Strictly **3 source files** (under the ≤ 4 cap): `taskboard/project_info_view.py` (new),
  `taskboard/app.py`, and `taskboard/taskboard.tcss`. Zero edits to `modals.py`, `models.py`,
  `boards.py`, `views.py`, or `keymap.py`.
- `project_info_view.py` imports one-way from `models.py`, `views.py`, `keymap.py`,
  `modals.py` (`InkArea`, `MentionDrop`, `ColourPalette`, `PEN_BINDINGS`, `notes_preview`,
  `pen_label`), and `tray.py` (`PANEL_SIDE_MIN`). `app.py` imports `project_info_view.py`.
  Zero circular imports.
- CSS rules in `taskboard.tcss` are scoped exclusively to `ProjectInfoDrawer`,
  `ProjectInfoEditModal`, `MigrateInfoModal`, and `#pinfo-*` IDs, leaving every existing modal
  and layout selector untouched.

## 2. Markup safety (`test_markup_census.py`)

- Every pure formatter in `project_info_view.py` (`format_drawer_header`,
  `format_drawer_stats`, `format_mig_banner`, `render_links_text`, `render_image_halfblock`)
  returns `Text` constructed exclusively via `Text` / `Text.append` / `Text.assemble`, never
  calling `from_markup`, `_rich`, or `from_ansi`.
- All `Static` / `Label` sinks displaying user-authored or synced data pass `markup=False` or
  parser-free `Text` pieces, preserving hostile strings (`[LINK=http://e]x`,
  `[@click=app.quit]boom[/]`, `[b]evil[/b] \\ :smile:`) verbatim.
- **Zero new `EXEMPT` entries** required in `tests/test_markup_census.py`.

## 3. URL & local image security

- **URLs:** `ProjectInfoEditModal` and in-drawer `1..9` / `o` validate every URL through
  `views.valid_url` (`http://` and `https://` only). `javascript:`, `file://`, `ftp://`, and
  malformed strings are dropped on save and never handed to `webbrowser.open`.
- **Raw image open (`O`):** `_pinfo_open_images_raw` applies cross-platform safety gates
  before opening any ref: valid `http(s)` URL → `webbrowser.open`; local refs starting with
  `\\`, `//`, or `file://` are refused; suffix must match `models.IMAGE_EXTS`; path must be
  an existing regular file; uses `os.startfile` when present (Windows) else
  `webbrowser.open(Path(ref).resolve().as_uri())` (POSIX); swallows `OSError` so a keypress
  never crashes the app.
- **Inline half-block preview:** `render_image_halfblock` uses Pillow directly (deterministic
  truecolor `▀` cells). `textual_image` is NOT imported (zero stdin TGP cell-size probes),
  remote `http(s)` image URLs render as text captions only (zero network fetches), and
  `OSError` / `UnidentifiedImageError` / `DecompressionBombError` degrade cleanly to a dim
  fallback `Text`.
- **Path privacy in `MigrateInfoModal`:** image previews list `Path(ref).name` (basename
  only), never exposing parent directory paths.

## 4. Clipboard paste & image storage

- `ProjectInfoEditModal.action_paste_image` (`alt+i`) reuses `grab_clipboard_image()` and
  `save_pil_image(board.image_dir(project.id), grabbed)` so project-owned pasted bitmaps sit
  in the exact per-project directory already carried atomically by `inc11A`'s cross-board
  `boards.move_project`.
- Copied file path lists filter strictly to existing regular files whose suffix is in
  `models.IMAGE_EXTS`; `None` or empty lists notify a plain warning (`markup=False`) without
  modifying `#pinfo-f-images`.

## 5. Atomic persistence, rollback & notify census

- Both `_save_project_info` and `_apply_project_info_migration` snapshot prior
  `(notes, urls, images)` (plus `task.archived` for migration), mutate, persist via
  `board.save_atomic()`, and on `(OSError, PermissionError)` roll back every mutated field in
  memory without pushing an undo entry.
- `action_undo` restores `"project_info"` entries (including `task.archived` for migrations)
  as ONE atomic LIFO step via `board.log_next(undo=True)` + `board.save_atomic()`, delegating
  write-failure rollback and stack re-push to the existing `fail_save` helper.
- Every Project Info warning/refusal in `taskboard/app.py` funnels through the single
  `_pinfo_refuse(text)` helper (`title=PINFO_TITLE, severity="warning", markup=False`),
  keeping the `PINFO_TITLE` `.notify(...)` call-site count in `app.py` at **exactly `1`**
  (preserving `test_tray_model.py::test_TC_6601` and `test_tray_app.py::test_AT_5801`).

## 6. Key routing, Drawer/Tray coexistence & `ctrl+p` amendment

- `_pinfo_active()` (`_pinfo_open and len(screen_stack) == 1`) routes `1..9`, `o` (after any
  unexpired `_report_offer`), `O`, `e`, `M`, `↑`/`↓`/`j`/`k`, and `esc` directly through
  `TaskboardApp` action methods, avoiding focus-fragile widget bindings and ensuring digits
  never switch views, `O` never pushes `MoveTarget`, and `M` never toggles `task.milestone`.
- `ProjectInfoDrawer` and `TrayPanel` are mutually exclusive; `switch_board` closes the
  drawer; below `PANEL_SIDE_MIN = 120` cols `run_action` closes the drawer before any
  non-drawer action; `palette_run("view(...)")` closes the drawer before switching views.
- `TaskboardApp.get_system_commands(screen)` yields `"Move task into Project info"` **only**
  when `screen is self.screen_stack[0]`, keeping `PlanView` and all other modal screens'
  `textual_offered` / `textual_listed` untouched (`LLR-5901.5` amendment).
- Note on `inc11C` E4 test updates: `tests/palette_fixture.py`,
  `tests/test_palette_seat_units.py`, and `tests/test_palette_seat_app.py` (main-screen
  `textual_listed` assertions) will be cleanly re-baselined in E4 for the declared
  `LLR-5901.5` amendment.
