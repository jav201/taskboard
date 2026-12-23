# Requirements — inc11C (batch 2026-12-22-batch-01)

Variant A right-docked `ProjectInfoDrawer`, split `InkArea` editor (`ProjectInfoEditModal`),
assisted migration confirmation modal (`MigrateInfoModal`), in-drawer quick-open shortcuts
(`1..9`, `o`, `O`, `e`, `M`, `↑/↓/j/k`, `esc`, `D`), on-demand `ctrl+p` command
(`"Move task into Project info"`), atomic persistence with rollback, single `PINFO_TITLE`
notify seat, and single-step `u` undo for Batch 11 (`US-6103`, `I-11-4`).

Base commit: `main` `1bf4ae8` (stacked on `inc11A` `f67260d` and `inc11B` `ba50fc6`).
Examples: `inc11C/examples/examples.json` (computed by `inc11C/examples/compute_examples.py`
directly from the live codebase).

## User stories

- **US-6103** — Variant A Side Drawer, split `InkArea` editor, migration modal, quick-open,
  and `u` undo: as the owner, pressing `D` opens a right-docked Project Info drawer beside the
  live board (`>= 120` cols; full-width below `120`) displaying ink-highlighted notes,
  `@mentions`, numbered quick-open links (`1..9` / `o`), inline image previews (`O` raw open),
  an `e` split `InkArea` editor (`alt+1..6`, `@mentions`, `alt+i` paste, `alt+s` save), an
  `M` migration confirmation modal (`a` archive / `k` keep) plus an on-demand `ctrl+p`
  migration action for any selected task, with atomic saves and full `u` undo.

## Canon rows amended

| Canon id | How inc11C amends it |
|---|---|
| `LLR-5901.5` | On the main screen (`screen is screen_stack[0]`), `TaskboardApp.get_system_commands(screen)` appends `SystemCommand("Move task into Project info", ..., self.action_migrate_task_to_project_info)`, so the main screen's `ctrl+p` system-command tail becomes `["Keys", "Move task into Project info", "Screenshot", "Theme"]` (sorted by title), while modal screens such as `PlanView` keep their exact pre-Batch-11 `textual_offered` / `textual_listed` untouched. |
| `LLR-5808.2` | `TaskboardApp.action_focus_exit` (`esc`) closes an open `ProjectInfoDrawer` (or open `TrayPanel`, which are mutually exclusive) before clearing search/focus/lens; opening either panel closes the other. |

## High-level requirements

- **HLR-6120 — Event (US-6103).** When `open_project_info(project_id, from_list=...)` is
  invoked, the system shall show a responsive right-docked `ProjectInfoDrawer` (Variant A)
  beside `#viewport` at width `68` (`width >= 145`) or `56` (`120 <= width < 145`) and height
  `max(1, H - 3)`, switch to full-width `.-full` hiding `#viewport` below
  `PANEL_SIDE_MIN = 120`, re-place dynamically on resize, stay mutually exclusive with
  `TrayPanel` (`y`), close on board switch, toggle closed on `D` for the same project
  (switching project when invoked for another project), close on `esc` before clearing
  search/focus/lens, and below `120` cols close before any non-drawer action in `run_action`.
  - Threshold: exact agreement with `examples.json["geometry"]` across widths `196`, `145`,
    `144`, `120`, `119`, `80`; drawer and tray are never simultaneously visible; `esc` closes
    drawer without clearing an active search or focus.
  - *NC:* leave `#viewport` visible below `120`, leave `TrayPanel` open beside drawer, clear
    search on the same `esc` that closes the drawer, or fail to close below `120` before a
    non-drawer action: RED. (AT-6120)
- **HLR-6121 — Event (US-6103).** When `ProjectInfoDrawer` loads a project, it shall paint
  the project hue border/bar, name, status, due date, stats (note lines, link count, image
  count, unique `@mention` count), ink-rendered notes via `notes_preview(project.notes, people)`
  (or an empty-state prompt), numbered links `[1]..[N]`, deterministic truecolor half-block
  (`▀`) image previews via Pillow (`render_image_halfblock`, zero `textual_image` stdin
  probes, zero network fetches, safe fallback on missing/corrupt/oversized/remote refs), an
  amber legacy `"INFO"` banner when `find_info_tasks(board, project.id)` is non-empty, and a
  context-sensitive `key_line` footer. Every user-authored string shall reach Textual strictly
  as a `Text` piece built without a markup parser or `notify(..., markup=False)`.
  - Threshold: hostile markup strings in `examples.json["hostile_markup"]` render verbatim;
    `test_markup_census.py` passes with zero new `EXEMPT` entries; half-block renderer returns
    a `Text` within `(cols, rows)` for valid images and a dim fallback for missing/corrupt
    files without raising.
  - *NC:* pass user text through markup parsing, import `textual_image`, fetch remote image
    URLs, or show the `"INFO"` banner when `find_info_tasks` is empty: RED. (AT-6121)
- **HLR-6122 — Event (US-6103).** While `_pinfo_active()` is `True` (`_pinfo_open` and
  `len(screen_stack) == 1`), the system shall route `1..9` to open the Nth valid `http(s)` URL
  in `project.urls` (out-of-range digit is a no-op and never switches views), `o` to open all
  valid `http(s)` URLs (honouring an unexpired `H` report offer first), `O` to open all
  `project.images` raw using cross-platform safety gates (never opening `MoveTarget`),
  `↑`/`↓`/`j`/`k` to scroll `#pinfo-scroll` without moving board selection, `e` to open
  `ProjectInfoEditModal`, and `M` to open `MigrateInfoModal` for the first detected `"INFO"`
  task (warning notice if none, never triggering `milestone_toggle`).
  - Threshold: every valid `http(s)` URL dispatches to `webbrowser.open`; UNC `\\`/`//`,
    `file://`, non-`IMAGE_EXTS`, and missing local paths are silently refused; out-of-range
    digits leave `view_mode` unchanged; `M` leaves `task.milestone` unchanged.
  - *NC:* switch views on an out-of-range digit, open `MoveTarget` on `O`, toggle milestone on
    `M`, or pass UNC/`file://`/non-image paths to the OS opener: RED. (AT-6122)
- **HLR-6123 — Event (US-6103).** When `e` opens `ProjectInfoEditModal`, the system shall
  provide a split `InkArea` notes editor (`alt+1..6`, `alt+0`, `alt+c` `ColourPalette`, live
  `notes_preview`, and `@mentions` `MentionDrop` including inline person add), URLs `TextArea`,
  Images `TextArea`, `alt+i` clipboard image paste saving raw bitmaps under
  `board.image_dir(project.id)` via `save_pil_image` (filtering copied file lists to existing
  `IMAGE_EXTS` files), `alt+s` / Save returning validated `{"notes", "urls", "images"}`
  (`valid_url` filters non-`http(s)` URLs, `_lift_pen()` removes empty pen spans), and `esc` /
  Cancel dismissing `None` without mutating the board.
  - Threshold: valid `http(s)` URLs preserved and rejected schemes from
    `examples.json["url_validation"]` dropped; raw pasted PIL bitmap saved inside
    `board.image_dir(project.id)`; Cancel leaves `project.notes`/`urls`/`images` untouched.
  - *NC:* persist `javascript:` or `file://` URLs, save outside `board.image_dir(project.id)`,
    accept non-`IMAGE_EXTS` copied files, or mutate the board on Cancel: RED. (AT-6123)
- **HLR-6124 — Event (US-6103).** When `M` or the main-screen `ctrl+p` command
  `"Move task into Project info"` opens `MigrateInfoModal`, the modal shall preview source
  task title, phase, line/URL/image counts, ink notes, short URLs, image basenames only (no
  parent directory paths), and direct-fill vs `---` append behavior, with direct bindings
  `a` (`"archive"` — Move & archive, recommended), `k` (`"keep"` — Move & keep), and `esc`
  (`None` — Cancel). On the main screen only (`screen is screen_stack[0]`),
  `TaskboardApp.get_system_commands` shall expose `"Move task into Project info"` for ANY
  selected non-archived project task with non-empty notes, URLs, or images regardless of
  title, refusing via `_pinfo_refuse` when in a lens, outside task context, on an Inbox task
  (`project_id is None`), or on an empty task.
  - Threshold: exact agreement with `examples.json["palette_command"]` and
    `examples.json["migration_oracle"]`; modal screens such as `PlanView` keep their exact
    pre-Batch-11 `textual_offered` list; image preview names contain basenames only.
  - *NC:* expose `"Move task into Project info"` on `PlanView`, allow migrating an Inbox or
    empty task, leak parent directory paths in `MigrateInfoModal`, or archive when `k` is
    pressed: RED. (AT-6124)
- **HLR-6125 — Event (US-6103).** When saving edits from `ProjectInfoEditModal` or applying a
  migration from `MigrateInfoModal`, the system shall snapshot prior
  `(notes, urls, images, task.archived)`, apply the change (`models.migrate_task_to_project_info`
  for migration), persist via `board.save_atomic()`, roll back in-memory state cleanly
  without pushing an undo entry and warn via the single `_pinfo_refuse` helper on
  `(OSError, PermissionError)`, emit `say_outcome(..., undo=True)` on success, refresh both
  the board view and the open drawer, and keep the `PINFO_TITLE` `.notify(...)` call-site
  count in `taskboard/app.py` at exactly `1`.
  - Threshold: AST count of `.notify(..., title=PINFO_TITLE)` in `taskboard/app.py` equals
    `1`; `test_tray_model.py::test_TC_6601` and `test_tray_app.py::test_AT_5801` pass without
    loosening; simulated `OSError` on `save_atomic` leaves memory and `_undo_stack` unchanged.
  - *NC:* add a second `PINFO_TITLE` `.notify(...)` site in `app.py`, skip rollback on
    `OSError`, push an undo entry when save fails, or omit `say_outcome(..., undo=True)`: RED.
    (AT-6125)
- **HLR-6126 — Event (US-6103).** When `u` (`TaskboardApp.action_undo`) pops a
  `"project_info"` entry, the system shall restore prior `project.notes`, `project.urls`,
  `project.images`, and (when migrated and the task still exists) prior `task.archived` as ONE
  atomic LIFO step, persisting via `board.log_next(undo=True)` + `board.save_atomic()` with
  rollback via `fail_save` on `(OSError, PermissionError)`, skipping stale entries whose
  project was deleted, refreshing both board view and open drawer, and emitting
  `say_outcome(..., undo=False)`.
  - Threshold: edit + `u` restores exact pre-edit fields; migrate (`a` or `k`) + `u` restores
    exact pre-migration fields AND `task.archived` in a single `u`; `OSError` during undo
    re-pushes the entry and rolls back memory; stale deleted-project entry is skipped cleanly.
  - *NC:* leave `task.archived=True` after undoing `"Move & archive"`, require two `u`
    presses for one migration, drop the undo entry on `OSError`, or crash on a deleted
    project: RED. (AT-6126)

## Low-level requirements

- **LLR-6120.1 — Event (HLR-6120).** `project_info_view.py` defines `DRAWER_W_WIDE = 68`,
  `DRAWER_W_MID = 56`, `DRAWER_WIDE_MIN = 145` (reusing `tray.PANEL_SIDE_MIN = 120`).
  `TaskboardApp._pinfo_place(size)` sets `-full` when `width < PANEL_SIDE_MIN` (hiding
  `#viewport`), `-mid` when `PANEL_SIDE_MIN <= width < DRAWER_WIDE_MIN`, drawer height
  `max(1, height - 3)`, and `on_resize` calls `_pinfo_place(event.size)` whenever
  `_pinfo_open` is `True`.
  - Threshold: exact match with `examples.json["geometry"]["cases"]` for all 6 widths
    (`196`, `145`, `144`, `120`, `119`, `80`).
  - *NC:* show `#viewport` at width `119`, use width `68` at `144`, or skip re-placement on
    resize: RED. (TC-7900)
- **LLR-6120.2 — Event (HLR-6120).** `TaskboardApp.open_project_info(project_id,
  from_list=False)` pops `ProjectPicker` when `from_list=True`; toggles the drawer closed when
  `_pinfo_open and _pinfo_pid == project_id and not from_list`; switches to `project_id`
  when another project is requested; and `action_focus_exit` (`esc`) closes the drawer first
  while leaving `search_query`, `focused_project_id`, and any active lens untouched.
  - Threshold: same-pid `D` closes; different-pid `D` switches; `from_list=True` pops picker
    and opens even if same `pid`; `esc` closes drawer with `search_query` and
    `focused_project_id` preserved.
  - *NC:* toggle closed when `from_list=True`, refuse switching projects, or clear
    `search_query` on drawer `esc`: RED. (TC-7901)
- **LLR-6120.3 — Event (HLR-6120).** Opening `ProjectInfoDrawer` closes `TrayPanel`;
  `action_tray` (`y`) closes `ProjectInfoDrawer`; `switch_board` closes `ProjectInfoDrawer`;
  below `PANEL_SIDE_MIN` cols `run_action` closes the drawer before executing any action not in
  the drawer's own allowlist; and `palette_run("view(...)")` closes the drawer before
  switching views.
  - Threshold: `_tray_open` and `_pinfo_open` are never both `True`; `switch_board` sets
    `_pinfo_open = False`; below `120` cols an external action closes `_pinfo_open`.
  - *NC:* leave both drawer and tray open, keep stale project drawer open across
    `switch_board`, or leave full-width drawer covering a view switch below `120`: RED.
    (TC-7902)
- **LLR-6121.1 — Ubiquitous (HLR-6121).** Pure formatters in `project_info_view.py`
  (`short_host`, `render_links_text`, `format_drawer_header`, `format_drawer_stats`,
  `format_mig_banner`, `drawer_key_pairs`) are annotated `-> Text` (or `-> str` / `-> list`)
  and construct every user-derived value via `Text` / `Text.append` / `Text.assemble` with
  zero markup parser calls.
  - Threshold: all inputs from `examples.json["hostile_markup"]` survive verbatim in `.plain`
    and `test_markup_census.py` passes with zero new `EXEMPT` entries.
  - *NC:* pass project name, note text, URL, or task title through markup parsing: RED.
    (TC-7903)
- **LLR-6121.2 — Event (HLR-6121).** `render_image_halfblock(path, cols, rows) -> Text`
  renders valid local PNG/JPG/GIF/WEBP/BMP files via Pillow into truecolor `▀` cells sized
  within `(cols, rows)` without importing `textual_image` or probing stdin, and returns a
  dim fallback `Text` on missing, unreadable, corrupt, or `DecompressionBombError` files;
  `render_image_preview_items(ref, ...)` renders `http(s)` image URLs as link captions with
  zero network access.
  - Threshold: real temp PNG renders `▀` glyphs with `max_line_len <= cols` and
    `line_count <= rows`; missing and corrupt files return fallback `Text` without raising;
    remote `https://` URL yields a caption `Text` mentioning the URL without network I/O.
  - *NC:* import `textual_image`, raise on missing/corrupt image, or open a socket for remote
    URLs: RED. (TC-7904)
- **LLR-6121.3 — Event (HLR-6121).** `ProjectInfoDrawer.load_project(board, project, width)`
  adds `-show` on `#pinfo-mig` iff `find_info_tasks(board, project.id)` is non-empty, renders
  the empty-state prompt when `not project_has_info(project)`, renders `notes_preview` when
  notes exist, and updates immediately after edit, migration, or undo.
  - Threshold: empty project with `"INFO"` task shows `#pinfo-mig.-show` and empty-state
    notes prompt; populated project without `"INFO"` task hides `#pinfo-mig`; post-migration
    reload hides `#pinfo-mig` and shows migrated notes.
  - *NC:* leave `#pinfo-mig` visible after archiving the last `"INFO"` task or omit
    empty-state prompt: RED. (TC-7905)
- **LLR-6122.1 — Event (HLR-6122).** While `_pinfo_active()` is `True`, digits `1..9`
  (intercepted in `action_view` for `VIEW_ORDER[:9]`) call `_pinfo_open_url_index(idx)` to
  open `valid_url(project.urls[idx])` via `webbrowser.open` (out-of-range digit is a no-op and
  never changes `view_mode`); `o` (`action_open_url`, after checking any unexpired
  `_report_offer`) calls `_pinfo_open_urls()` to open every valid `http(s)` URL in
  `project.urls`.
  - Threshold: pressing `1` opens `urls[0]`; pressing `9` with 2 URLs opens nothing and keeps
    `view_mode` unchanged; pressing `o` opens all valid `http(s)` URLs and skips invalid
    schemes; active `_report_offer` still takes precedence on `o`.
  - *NC:* switch views on `1..9` while drawer is open, ignore `_report_offer`, or pass
    `javascript:`/`file://` to `webbrowser.open`: RED. (TC-7906)
- **LLR-6122.2 — Event (HLR-6122).** While `_pinfo_active()` is `True`, `O`
  (intercepted in `action_task_move_board`) calls `_pinfo_open_images_raw()` over
  `project.images` using cross-platform safety gates (valid `http(s)` URL → `webbrowser.open`;
  local existing regular file with suffix in `IMAGE_EXTS` → `os.startfile` if available else
  `webbrowser.open(Path(ref).resolve().as_uri())`; UNC `\\`/`//`, `file://`, non-`IMAGE_EXTS`,
  and missing paths silently refused; `OSError` swallowed) and never opens `MoveTarget`.
  - Threshold: matches `examples.json["image_gate"]`; valid PNG opens once; all rejected refs
    open 0 times; `MoveTarget` is never pushed while drawer is open.
  - *NC:* push `MoveTarget` on `O`, allow UNC/`file://`/`.exe`, or crash when `os.startfile`
    is absent on POSIX or raises `OSError`: RED. (TC-7907)
- **LLR-6122.3 — Event (HLR-6122).** While `_pinfo_active()` is `True`, `action_cursor(delta)`
  scrolls `#pinfo-scroll` relative without changing `selected_task_id`; `action_edit()` opens
  `ProjectInfoEditModal` for the drawer's project; and `action_milestone_toggle()` (`M`)
  opens `MigrateInfoModal` for `find_info_tasks(board, pid)[0]` (calling `_pinfo_refuse` if
  none) and never mutates `task.milestone`.
  - Threshold: `j`/`k`/`↑`/`↓` preserve `selected_task_id`; `e` pushes `ProjectInfoEditModal`;
    `M` pushes `MigrateInfoModal` when an `"INFO"` task exists and leaves `task.milestone`
    unchanged otherwise.
  - *NC:* move board selection on `j`/`k`, edit the selected task on `e`, or toggle milestone
    on `M` while drawer is open: RED. (TC-7908)
- **LLR-6123.1 — Event (HLR-6123).** `ProjectInfoEditModal(board, project, people=...)`
  composes `InkArea` (`#pinfo-f-notes`), `MentionDrop` (`#pinfo-mdrop`), live preview
  (`#pinfo-live-prev`), URLs `TextArea` (`#pinfo-f-urls`), Images `TextArea`
  (`#pinfo-f-images`), wires `alt+1..6`, `alt+0`, `alt+c` (`ColourPalette`), and `@` mention
  picker (including inline person add), updates live preview on `TextArea.Changed`, lifts any
  empty pen span on save, filters URLs via `valid_url`, strips blank image lines, and
  dismisses `{"notes", "urls", "images"}` on `alt+s` / Save or `None` on `esc` / Cancel.
  - Threshold: invalid URLs from `examples.json["url_validation"]` are dropped on save;
    `esc` dismisses `None` with zero board mutation; live preview reflects edits.
  - *NC:* keep `javascript:`/`file://` URLs, leave an empty pen span on save, or return a dict
    on `esc`: RED. (TC-7909)
- **LLR-6123.2 — Event (HLR-6123).** `ProjectInfoEditModal.action_paste_image()` (`alt+i` /
  Paste button) calls `grab_clipboard_image()`; when a PIL image is returned, saves it via
  `save_pil_image(board.image_dir(project.id), grabbed)` and appends the path to
  `#pinfo-f-images`; when a list of file paths is returned, appends only existing regular
  files with suffix in `IMAGE_EXTS`; otherwise notifies warning (`markup=False`).
  - Threshold: raw PIL bitmap writes a PNG inside `board.image_dir(project.id)`; mixed file
    list keeps `.png` and drops `.txt`/missing files; `None` notifies warning without editing
    `#pinfo-f-images`.
  - *NC:* save raw bitmap outside `board.image_dir(project.id)`, accept `.txt`, or raise on
    `None`: RED. (TC-7910)
- **LLR-6124.1 — Event (HLR-6124).** `MigrateInfoModal(board, project, task)` displays task
  title, phase, note line count, URL count, image count, ink-rendered note preview, short URL
  hosts, image basenames only (`Path(ref).name`, never parent directory paths), and direct-fill
  vs `---` append explanation; binds `a` → `dismiss("archive")`, `k` → `dismiss("keep")`,
  `esc` → `dismiss(None)`.
  - Threshold: `a`/`k`/`esc` dismiss exact strings; full parent directory path of an attached
    image never appears in modal text.
  - *NC:* swap `a`/`k` dismiss values, omit task counts, or paint full local parent directory
    paths: RED. (TC-7911)
- **LLR-6124.2 — Event (HLR-6124).** `TaskboardApp.get_system_commands(screen)` yields all
  super commands plus `SystemCommand("Move task into Project info", ...,
  self.action_migrate_task_to_project_info)` ONLY when `screen is self.screen_stack[0]`.
  - Threshold: main screen `textual_listed` tail matches
    `examples.json["palette_command"]["main_textual_after"]`; modal screens such as
    `PlanView` do NOT receive `"Move task into Project info"`.
  - *NC:* yield the command on modal screens (breaking `PlanView` `textual_offered`) or omit
    it on the main screen: RED. (TC-7912)
- **LLR-6124.3 — Event (HLR-6124).** `TaskboardApp.action_migrate_task_to_project_info()`
  opens `MigrateInfoModal` for ANY selected non-archived project task with non-empty notes,
  URLs, or images regardless of title; refuses via `_pinfo_refuse` when in a lens, outside
  Kanban/Gantt/board task context (or when no task is selected), on an Inbox task
  (`project_id is None`), or when the selected task has empty notes, URLs, and images.
  - Threshold: arbitrary-title task `"Architecture notes"` with notes opens
    `MigrateInfoModal`; Inbox task, empty task, archived task, and lens mode each call
    `_pinfo_refuse` and push no modal.
  - *NC:* restrict on-demand `ctrl+p` migration to `INFO_TASK_TITLE_RE`, allow migrating an
    Inbox or empty task, or bypass lens refusal: RED. (TC-7913)
- **LLR-6125.1 — Event (HLR-6125).** `_save_project_info` and `_apply_project_info_migration`
  snapshot prior `(notes, urls, images)` (and `task.archived` for migration), mutate, call
  `board.save_atomic()`, push one `"project_info"` undo entry, refresh both view and open
  drawer, and call `say_outcome(..., undo=True)`; on `(OSError, PermissionError)`, restore
  every field in memory, push nothing to `_undo_stack`, and call `_pinfo_refuse`.
  - Threshold: matches `examples.json["migration_oracle"]` on happy path; injected `OSError`
    restores exact pre-call `(notes, urls, images, task.archived)` and leaves
    `len(_undo_stack)` unchanged.
  - *NC:* leave mutated fields in memory on `OSError`, push a bogus undo entry on save
    failure, or forget to refresh the open drawer: RED. (TC-7914)
- **LLR-6125.2 — Ubiquitous (HLR-6125).** All Project Info warning/refusal notices in
  `taskboard/app.py` call `self._pinfo_refuse(text)`, which holds the single
  `self.notify(text, title=PINFO_TITLE, severity="warning", markup=False)` call site in
  `app.py`.
  - Threshold: AST count of `.notify(..., title=PINFO_TITLE)` in `taskboard/app.py` is `1`;
    `tests/test_tray_model.py::test_TC_6601_LLR_5801_1_call_sites_unchanged` and
    `tests/test_tray_app.py::test_AT_5801_every_notice_is_kept` pass.
  - *NC:* add a second `title=PINFO_TITLE` `.notify(...)` call in `app.py`: RED. (TC-7915)
- **LLR-6126.1 — Event (HLR-6126).** `TaskboardApp.action_undo()` handles `"project_info"`
  entries without `"task_id"` by restoring `project.notes`, `project.urls`, `project.images`,
  calling `board.log_next(undo=True)` + `board.save_atomic()`, refreshing board view and open
  drawer, and calling `say_outcome(..., undo=False)`; on `(OSError, PermissionError)` calls
  `fail_save` to roll back memory and re-push the entry.
  - Threshold: edit + `u` restores exact prior bytes and updates the open drawer; `OSError`
    during undo keeps `_undo_stack` intact and rolls back memory.
  - *NC:* drop undo entry on `OSError`, leave drawer stale after `u`, or emit `undo=True` on
    an undo outcome: RED. (TC-7916)
- **LLR-6126.2 — Event (HLR-6126).** `TaskboardApp.action_undo()` handles `"project_info"`
  entries carrying `"task_id"` by restoring both `project`'s prior `(notes, urls, images)` AND
  (if `task := board.task_by_id(tid)` exists) `task.archived = prior_archived` in ONE atomic
  step; skips stale entries whose `project_id` is missing without writing or crashing.
  - Threshold: migrate (`"archive"` or `"keep"`) + single `u` restores both project fields
    and `task.archived`; deleted-project entry skips cleanly to the next stack entry.
  - *NC:* fail to unarchive on `u` after `"Move & archive"`, require two `u` steps, or crash
    when the project no longer exists: RED. (TC-7917)

## Vertical slice (3 source files, ≤ 4 cap)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/project_info_view.py` *(new)* | Constants (`DRAWER_W_WIDE`, `DRAWER_W_MID`, `DRAWER_WIDE_MIN`), pure `Text` formatters, `render_image_halfblock`, `ProjectInfoDrawer`, `ProjectInfoEditModal`, `MigrateInfoModal`. | `HLR-6120`–`HLR-6124`, `LLR-6120.1`, `LLR-6121.1`–`.3`, `LLR-6123.1`–`.2`, `LLR-6124.1` |
| 2 | `taskboard/app.py` | Mount `ProjectInfoDrawer`, wire `_pinfo_*` placement/lifecycle/coexistence, single `_pinfo_refuse`, in-drawer shortcuts (`1..9`, `o`, `O`, `e`, `M`, `↑/↓/j/k`, `esc`, `D`), `get_system_commands` main-screen command, `action_migrate_task_to_project_info`, atomic save/rollback, and `action_undo` `"project_info"` handler. | `HLR-6120`, `HLR-6122`, `HLR-6124`–`HLR-6126`, `LLR-6120.2`–`.3`, `LLR-6122.1`–`.3`, `LLR-6124.2`–`.3`, `LLR-6125.1`–`.2`, `LLR-6126.1`–`.2` |
| 3 | `taskboard/taskboard.tcss` | Scoped CSS for `ProjectInfoDrawer` (`.-mid`, `.-full`, `#pinfo-mig.-show`, `#pinfo-scroll`, `#pinfo-keys`), `ProjectInfoEditModal`, and `MigrateInfoModal` (keeping existing modal rules untouched). | `HLR-6120`, `HLR-6123`, `HLR-6124`, `LLR-6120.1`, `LLR-6123.1`, `LLR-6124.1` |

## Counts

- User stories: 1 (`US-6103`)
- High-level requirements: 7 (`HLR-6120`–`HLR-6126`)
- Low-level requirements: 18 (`LLR-6120.1`–`LLR-6126.2`)
- Total active requirements: 25 (0 withdrawn)
- Source files in slice: 3 (`taskboard/project_info_view.py`, `taskboard/app.py`, `taskboard/taskboard.tcss`)
