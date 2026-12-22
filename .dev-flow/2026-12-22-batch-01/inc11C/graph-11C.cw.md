# Code-Wire prototype — inc11C (project_info_view.py, app.py, taskboard.tcss)

Differences from `graph-baseline-11C.cw.md` for inc11C (`US-6103`, `HLR-6120`–`HLR-6126`,
`I-11-4`). Every oracle value is read from `inc11C/examples/examples.json`.

## Nodes

short_host
req: LLR-6121.1
in: str url
out: str
func: NEW: strips http(s) scheme and caps display length at 44 chars with ellipsis for compact link rows
module: taskboard/project_info_view.py
examples: (TC-7903) returns compact host + path tail without markup

render_links_text
req: LLR-6121.1
in: list urls; bool compact = False
out: Text
func: NEW: builds plain numbered [1]..[N] Rich Text lines or dim empty prompt with zero markup parser calls
module: taskboard/project_info_view.py
examples: (TC-7903) preserves hostile_markup literals verbatim

render_image_halfblock
req: LLR-6121.2
in: Path path; int cols; int rows
out: Text
func: NEW: renders valid local PNG/JPG/GIF/WEBP/BMP files via Pillow into truecolor half-block glyphs within (cols, rows), trapping missing/corrupt/DecompressionBombError with dim fallback Text and zero stdin probes
module: taskboard/project_info_view.py
examples: (TC-7904) valid PNG produces half-block cells; corrupt file returns fallback Text

format_drawer_header
req: LLR-6121.1
in: Project project
out: Text
func: NEW: builds plain Text header with project hue bar, name, status, and due date
module: taskboard/project_info_view.py
examples: (TC-7903) hostile project name renders verbatim

format_drawer_stats
req: LLR-6121.1
in: Project project
out: Text
func: NEW: counts non-blank note lines, URLs, images, and unique @mentions as plain Text
module: taskboard/project_info_view.py
examples: (TC-7903) returns stats line in muted tone

format_mig_banner
req: LLR-6121.1, LLR-6121.3
in: Task task
out: Text
func: NEW: builds amber legacy INFO task migration banner citing title, line/URL/image counts, and M shortcut as plain Text
module: taskboard/project_info_view.py
examples: (TC-7903, TC-7905) hostile task title renders verbatim

ProjectInfoDrawer
req: LLR-6120.1, LLR-6121.3
in: Widget
out: ComposeResult
func: NEW: right-docked Vertical widget with drawer header, stats, legacy #pinfo-mig banner, #pinfo-scroll body (notes_preview, numbered links, inline half-block images), and key_line footer; load_project updates hue, sections, and banner
module: taskboard/project_info_view.py
examples: (TC-7900, TC-7905) toggles -mid/-full classes and #pinfo-mig.-show

ProjectInfoEditModal
req: LLR-6123.1, LLR-6123.2
in: Board board; Project project; Directory? people = None
out: dict?
func: NEW: split InkArea editor modal with alt+1..6/alt+0/alt+c ColourPalette, MentionDrop @mentions (inline add), live notes_preview, URLs/Images TextAreas, alt+i clipboard paste via save_pil_image(board.image_dir(project.id)), alt+s returning validated dict, and esc returning None
module: taskboard/project_info_view.py
examples: (TC-7909, TC-7910) filters invalid urls from examples.json["url_validation"]; saves PIL bitmap under project image_dir

MigrateInfoModal
req: LLR-6124.1
in: Board board; Project project; Task task
out: str?
func: NEW: confirmation modal previewing task title, phase, counts, ink notes, short URLs, image basenames only, and fill-vs-append mode; binds a -> "archive", k -> "keep", esc -> None
module: taskboard/project_info_view.py
examples: (TC-7911) never exposes parent directory paths of attached images

TaskboardApp.compose
req: LLR-6120.1
in: (none)
out: ComposeResult
func: CHANGED: yields ProjectInfoDrawer(id="pinfo-drawer") after TrayPanel
module: taskboard/app.py
examples: (TC-7900) main screen mounts #pinfo-drawer

TaskboardApp.open_project_info
req: LLR-6120.2, LLR-6120.3
in: str project_id; bool from_list = False
out: None
func: CHANGED: pops ProjectPicker when from_list=True; toggles closed on same pid when not from_list; closes TrayPanel first; sets _pinfo_open/_pinfo_pid and calls _pinfo_place
module: taskboard/app.py
examples: (TC-7901, TC-7902) toggles same pid, switches other pid, closes tray

TaskboardApp._pinfo_place
req: LLR-6120.1
in: Size? size = None
out: None
func: NEW: sets -full below PANEL_SIDE_MIN (hiding #viewport), -mid below DRAWER_WIDE_MIN, height max(1, H - 3), displays drawer, and calls drawer.load_project with computed panel_w
module: taskboard/app.py
examples: (TC-7900) matches all 6 cases in examples.json["geometry"]["cases"]

TaskboardApp._pinfo_close
req: LLR-6120.2, LLR-6120.3
in: (none)
out: None
func: NEW: hides ProjectInfoDrawer, restores #viewport visibility, clears _pinfo_open, and schedules refresh_view
module: taskboard/app.py
examples: (TC-7901) restores #viewport cleanly

TaskboardApp._pinfo_refuse
req: LLR-6125.2
in: str text
out: None
func: NEW: single PINFO_TITLE notify call site in app.py (severity="warning", markup=False) reused by action_project_info, drawer M, migration command, and save failure rollbacks
module: taskboard/app.py
examples: (TC-7915) keeps PINFO_TITLE notify AST count == 1

TaskboardApp._pinfo_edit
req: LLR-6122.3
in: (none)
out: None
func: NEW: pushes ProjectInfoEditModal for the open drawer project and routes result to _save_project_info
module: taskboard/app.py
examples: (TC-7908) e opens ProjectInfoEditModal

TaskboardApp._save_project_info
req: LLR-6125.1
in: Project project; dict data
out: None
func: NEW: snapshots prior (notes, urls, images), applies edit, persists via board.save_atomic(), pushes project_info undo entry, refreshes view + drawer, emits say_outcome(..., undo=True), and rolls back cleanly with _pinfo_refuse on OSError/PermissionError
module: taskboard/app.py
examples: (TC-7914) rollback leaves memory and _undo_stack unchanged on OSError

TaskboardApp._pinfo_migrate_detected
req: LLR-6122.3
in: (none)
out: None
func: NEW: looks up find_info_tasks(board, _pinfo_pid); pushes MigrateInfoModal for first match or calls _pinfo_refuse if none
module: taskboard/app.py
examples: (TC-7908) M opens MigrateInfoModal instead of toggling milestone

TaskboardApp.action_migrate_task_to_project_info
req: LLR-6124.3
in: (none)
out: None
func: NEW: validates non-lens board task context, non-Inbox project_id, and non-empty notes/urls/images on any selected task regardless of title; pushes MigrateInfoModal or calls _pinfo_refuse
module: taskboard/app.py
examples: (TC-7913) migrates arbitrary-title task; refuses Inbox or empty task

TaskboardApp._apply_project_info_migration
req: LLR-6125.1
in: Project project; Task task; str choice
out: None
func: NEW: snapshots prior (notes, urls, images, task.archived), calls models.migrate_task_to_project_info(archive=choice=="archive"), persists via board.save_atomic(), pushes single project_info undo entry with task_id, refreshes view + drawer, emits say_outcome(..., undo=True), or rolls back on OSError/PermissionError
module: taskboard/app.py
examples: (TC-7914) matches examples.json["migration_oracle"]

TaskboardApp._pinfo_open_url_index
req: LLR-6122.1
in: int idx
out: None
func: NEW: opens valid_url(project.urls[idx]) via webbrowser.open when idx is in range; no-op otherwise
module: taskboard/app.py
examples: (TC-7906) digit 1 opens first URL; digit 9 out of range is a no-op

TaskboardApp._pinfo_open_urls
req: LLR-6122.1
in: (none)
out: None
func: NEW: opens every valid http(s) URL in drawer project.urls via webbrowser.open
module: taskboard/app.py
examples: (TC-7906) skips javascript: and file:// URLs

TaskboardApp._pinfo_open_images_raw
req: LLR-6122.2
in: (none)
out: None
func: NEW: opens project.images via cross-platform safety gates (valid http(s) URL, reject UNC and file://, IMAGE_EXTS allowlist, existing file, os.startfile on Windows else webbrowser.open(as_uri()), swallow OSError)
module: taskboard/app.py
examples: (TC-7907) refuses all examples.json["image_gate"]["rejected_refs"]

TaskboardApp.get_system_commands
req: LLR-6124.2
in: Screen screen
out: Iterable
func: NEW: yields super commands plus SystemCommand("Move task into Project info", ...) ONLY when screen is self.screen_stack[0]
module: taskboard/app.py
examples: (TC-7912) main screen matches main_textual_after; PlanView unchanged

TaskboardApp.action_undo
req: LLR-6126.1, LLR-6126.2
in: (none)
out: None
func: CHANGED: handles "project_info" LIFO entries restoring prior project (notes, urls, images) and optional task.archived in one atomic save_atomic() step with fail_save rollback, skipping deleted projects, refreshing view + drawer
module: taskboard/app.py
examples: (TC-7916, TC-7917) single u undoes edit or migrate+archive

TaskboardApp.action_view
req: LLR-6122.1
in: str mode
out: None
func: CHANGED: while _pinfo_active() and mode in VIEW_ORDER[:9], routes to _pinfo_open_url_index without switching view
module: taskboard/app.py
examples: (TC-7906) digit 1..9 never switches views behind drawer

TaskboardApp.action_edit
req: LLR-6122.3
in: (none)
out: None
func: CHANGED: while _pinfo_active(), routes e to _pinfo_edit instead of editing the selected task
module: taskboard/app.py
examples: (TC-7908) e edits Project Info when drawer is open

TaskboardApp.action_open_url
req: LLR-6122.1
in: (none)
out: None
func: CHANGED: after checking unexpired _report_offer, routes o to _pinfo_open_urls while _pinfo_active()
module: taskboard/app.py
examples: (TC-7906) o opens project URLs when drawer is open

TaskboardApp.action_task_move_board
req: LLR-6122.2
in: (none)
out: None
func: CHANGED: while _pinfo_active(), routes O to _pinfo_open_images_raw instead of opening MoveTarget
module: taskboard/app.py
examples: (TC-7907) O opens project images raw

TaskboardApp.action_milestone_toggle
req: LLR-6122.3
in: (none)
out: None
func: CHANGED: while _pinfo_active(), routes M to _pinfo_migrate_detected instead of toggling task.milestone
module: taskboard/app.py
examples: (TC-7908) M opens MigrateInfoModal when drawer is open

TaskboardApp.action_cursor
req: LLR-6122.3
in: int delta
out: None
func: CHANGED: while _pinfo_active(), scrolls #pinfo-scroll relative by delta without moving selected_task_id
module: taskboard/app.py
examples: (TC-7908) j/k scroll drawer body

TaskboardApp.action_focus_exit
req: LLR-6120.2
in: (none)
out: None
func: CHANGED: closes active ProjectInfoDrawer first (before clearing search/focus/lens), alongside TrayPanel
module: taskboard/app.py
examples: (TC-7901) esc closes drawer keeping search_query

TaskboardApp.action_tray
req: LLR-6120.3
in: (none)
out: None
func: CHANGED: closes open ProjectInfoDrawer before opening TrayPanel
module: taskboard/app.py
examples: (TC-7902) y closes drawer before opening tray

TaskboardApp.switch_board
req: LLR-6120.3
in: str bid
out: None
func: CHANGED: closes open ProjectInfoDrawer when switching boards
module: taskboard/app.py
examples: (TC-7902) drawer closes on board switch

TaskboardApp.run_action
req: LLR-6120.3
in: object action; object? default_namespace = None; object? namespaces = None
out: bool
func: CHANGED: below PANEL_SIDE_MIN closes open ProjectInfoDrawer before any non-drawer action
module: taskboard/app.py
examples: (TC-7902) external action closes full-width drawer

TaskboardApp.on_resize
req: LLR-6120.1
in: Resize event
out: None
func: CHANGED: calls _pinfo_place(event.size) when _pinfo_open is True
module: taskboard/app.py
examples: (TC-7900) resize moves drawer between side and full modes

TaskboardApp.palette_run
req: LLR-6120.3
in: str action
out: None
func: CHANGED: closes open ProjectInfoDrawer before running view(...) actions from the palette
module: taskboard/app.py
examples: (TC-7902) ctrl+p view switch closes drawer

## Entities

[Data: taskboard.tcss]
in: css
desc: CHANGED: adds scoped styles for ProjectInfoDrawer (.-mid, .-full, #pinfo-mig.-show, #pinfo-scroll, #pinfo-keys), ProjectInfoEditModal, and MigrateInfoModal

[Data: _undo_stack]
in: list
desc: CHANGED: supports "project_info" entries with project_id, prior notes/urls/images, and optional task_id/prior_archived

[Data: PINFO_TITLE]
in: str
desc: single constant "Project info" used by the sole _pinfo_refuse notify site in app.py

[Data: Board.image_dir]
in: method
desc: existing per-id image directory reused for pasted project images (board.image_dir(project.id))

## Edges

ProjectInfoDrawer ──▶ format_drawer_header
ProjectInfoDrawer ──▶ format_drawer_stats
ProjectInfoDrawer ──▶ format_mig_banner
ProjectInfoDrawer ──▶ render_links_text
ProjectInfoDrawer ──▶ render_image_halfblock
MigrateInfoModal ──▶ short_host
ProjectInfoEditModal ──▶ [Data: Board.image_dir]
TaskboardApp.compose ──▶ ProjectInfoDrawer
TaskboardApp.compose ──▶ [Data: taskboard.tcss]
TaskboardApp.open_project_info ──▶ TaskboardApp._pinfo_place
TaskboardApp._pinfo_place ──▶ ProjectInfoDrawer
TaskboardApp.action_focus_exit ──▶ TaskboardApp._pinfo_close
TaskboardApp.action_tray ──▶ TaskboardApp._pinfo_close
TaskboardApp.switch_board ──▶ TaskboardApp._pinfo_close
TaskboardApp.run_action ──▶ TaskboardApp._pinfo_close
TaskboardApp.palette_run ──▶ TaskboardApp._pinfo_close
TaskboardApp.on_resize ──▶ TaskboardApp._pinfo_place
TaskboardApp.action_view ──▶ TaskboardApp._pinfo_open_url_index
TaskboardApp.action_open_url ──▶ TaskboardApp._pinfo_open_urls
TaskboardApp.action_task_move_board ──▶ TaskboardApp._pinfo_open_images_raw
TaskboardApp.action_cursor ──▶ ProjectInfoDrawer
TaskboardApp.action_edit ──▶ TaskboardApp._pinfo_edit
TaskboardApp._pinfo_edit ──▶ ProjectInfoEditModal
TaskboardApp._pinfo_edit ──▶ TaskboardApp._save_project_info
TaskboardApp.action_milestone_toggle ──▶ TaskboardApp._pinfo_migrate_detected
TaskboardApp._pinfo_migrate_detected ──▶ MigrateInfoModal
TaskboardApp._pinfo_migrate_detected ──▶ TaskboardApp._pinfo_refuse
TaskboardApp._pinfo_migrate_detected ──▶ TaskboardApp._apply_project_info_migration
TaskboardApp.get_system_commands ──▶ TaskboardApp.action_migrate_task_to_project_info
TaskboardApp.action_migrate_task_to_project_info ──▶ MigrateInfoModal
TaskboardApp.action_migrate_task_to_project_info ──▶ TaskboardApp._pinfo_refuse
TaskboardApp.action_migrate_task_to_project_info ──▶ TaskboardApp._apply_project_info_migration
TaskboardApp._save_project_info ──▶ TaskboardApp._pinfo_refuse
TaskboardApp._save_project_info ──▶ [Data: _undo_stack]
TaskboardApp._apply_project_info_migration ──▶ TaskboardApp._pinfo_refuse
TaskboardApp._apply_project_info_migration ──▶ [Data: _undo_stack]
TaskboardApp._pinfo_refuse ──▶ [Data: PINFO_TITLE]
TaskboardApp.action_undo ──▶ [Data: _undo_stack]
TaskboardApp.action_undo ──▶ TaskboardApp._pinfo_place
