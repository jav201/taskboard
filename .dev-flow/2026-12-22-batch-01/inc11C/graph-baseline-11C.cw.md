# Code-Wire baseline — inc11C (app.py, taskboard.tcss on inc11B ba50fc6)

Existing functions and data structures changed by inc11C before edits.

## Nodes

TaskboardApp.compose
req: LLR-5809.1
in: (none)
out: ComposeResult
func: yields Viewport, statusbar (Ribbon, StatusRow, KeyBar), and TrayPanel; no ProjectInfoDrawer mounted
module: taskboard/app.py
examples: main screen contains #viewport, #statusbar, and #tray only

TaskboardApp.open_project_info
req: LLR-6113.1
in: str project_id; bool from_list = False
out: None
func: validates board.project_by_id(project_id) and records self._project_info_pid; opens no drawer yet
module: taskboard/app.py
examples: sets _project_info_pid without changing #viewport or displaying a drawer

TaskboardApp.action_tray
req: HLR-5808
in: (none)
out: None
func: opens or closes TrayPanel; has no mutual-exclusion hook for ProjectInfoDrawer
module: taskboard/app.py
examples: toggles _tray_open

TaskboardApp.action_focus_exit
req: LLR-5808.2
in: (none)
out: None
func: closes active TrayPanel, else cancels setup, else clears search_query, focused_project_id, or lens
module: taskboard/app.py
examples: esc closes tray before clearing search

TaskboardApp.action_undo
req: HLR-604, HLR-5850
in: (none)
out: None
func: pops LIFO undo entries for created, entry, milestones, migration, cascade, templates, plan, and task fields; has no project_info branch
module: taskboard/app.py
examples: restores prior mutation atomically

TaskboardApp.run_action
req: E3-P0-3
in: object action; object? default_namespace = None; object? namespaces = None
out: bool
func: below PANEL_SIDE_MIN closes TrayPanel before any non-tray action and delegates to super().run_action
module: taskboard/app.py
examples: closes full-width tray on external action

TaskboardApp.on_resize
req: LLR-5809.3
in: Resize event
out: None
func: expires NoticeLine toasts and re-places open TrayPanel; has no drawer resize handler
module: taskboard/app.py
examples: calls _tray_place on resize when _tray_open

SeatCommands._textual
req: LLR-5901.5
in: (none)
out: list
func: lists get_system_commands(self.screen) excluding PALETTE_DROPPED, sorted by title; main screen tail is Keys, Screenshot, Theme
module: taskboard/app.py
examples: returns sorted Textual system commands

## Entities

[Data: taskboard.tcss]
in: css
desc: global Textual stylesheet without ProjectInfoDrawer, ProjectInfoEditModal, or MigrateInfoModal rules

[Data: _undo_stack]
in: list
desc: LIFO list of undo entry dicts held on TaskboardApp

## Edges

TaskboardApp.compose ──▶ [Data: taskboard.tcss]
TaskboardApp.action_undo ──▶ [Data: _undo_stack]
TaskboardApp.on_resize ──▶ TaskboardApp.action_tray
TaskboardApp.run_action ──▶ TaskboardApp.action_tray
