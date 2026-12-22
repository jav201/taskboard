# Code-Wire prototype — inc11B (keymap.py, views.py, modals.py, app.py)

Differences from `graph-baseline-11B.cw.md` for inc11B (`US-6102`, `HLR-6110`–`HLR-6113`,
`I-11-4`). Every oracle value is read from `inc11B/examples/examples.json`.

## Nodes

_band_facts
req: LLR-6111.1
in: KanbanBand band; date today; Board board; str finish = ""; bool show_info = False
out: list
func: CHANGED: inserts (" · info", "mut") immediately after open/high counts when show_info is True and band.project is not None; leaves output identical when show_info is False
module: taskboard/views.py
examples: (TC-7852) show_info=True inserts " · info" after high/open count

band_rule_facts
req: LLR-6111.1
in: Board board; KanbanBand band; date today; bool show_archived; int w
out: tuple
func: CHANGED: checks project_has_info(p); prefers (show_info + finish), then (show_info only), then (finish only), then bare, accepting a candidate only when its milestone run equals bare_run and total visible width <= w
module: taskboard/views.py
examples: (TC-7852) populated band shows " · info" without shrinking milestones; empty band matches empty_band_plain_194

_gantt_group_label
req: LLR-6111.2
in: GanttGroup g; int label_w; bool paged = False; Board? lens_board = None
out: str
func: CHANGED: appends ("info", "mut") last in bits when project_has_info(g.project) and wide (label_w >= 26), so narrow labels shed info first while preserving exact width label_w
module: taskboard/views.py
examples: (TC-7853) shows dim "info" at label_w=30, sheds when narrow, absent on empty project

_stage_gantt_rows
req: LLR-6111.3
in: list projs; Board board; GanttAxis ax; object geo; int label_w; int chip_w; int w; int fold; object sel; dict rows; int top; date today; str? query = None; dict? tids = None
out: list
func: CHANGED: appends c(" · info", "mut") after project name on span rows when project_has_info(p) and vis(p.name) + 7 <= lw - 2 - vis(tail_plain); never truncates project name or counts
module: taskboard/views.py
examples: (TC-7854) shows " · info" on populated project with room; omits when tight or empty

ProjectPicker.compose
req: LLR-6112.1
in: (none)
out: ComposeResult
func: CHANGED: two-line .modal-title reads "m move to board · r postmortem · D info · esc close"
module: taskboard/modals.py
examples: (TC-7855) title contains picker_title_snippet

ProjectPicker._project_line
req: LLR-6112.2
in: Project p
out: Text
func: CHANGED: appends "  ·  info" (HEX["accent"]) when project_has_info(p), else "  ·  INFO↑" (HEX["soon"]) when find_info_tasks(self.board, p.id) is non-empty, else unchanged — pure Text.append
module: taskboard/modals.py
examples: (TC-7856) matches all 3 rows in examples.json["picker_rows"]

ProjectPicker.action_project_info
req: LLR-6112.1
in: (none)
out: None
func: NEW: resolves highlighted project via self._current() and calls self.app.open_project_info(proj.id, from_list=True)
module: taskboard/modals.py
examples: (TC-7855) pressing D in ProjectPicker invokes app.open_project_info(pid, from_list=True)

TaskboardApp.action_project_info
req: LLR-6113.1
in: (none)
out: None
func: NEW: checks _board_wide_refusal("Project info"), validates view_mode in ("kanban", "gantt"), resolves focused_project_id else selected task's project_id, warns via notify(..., markup=False) on refusal, else calls open_project_info(pid, from_list=False)
module: taskboard/app.py
examples: (TC-7857) dispatches on Kanban/Gantt; refuses with warning on Agenda or Inbox task

TaskboardApp.open_project_info
req: LLR-6113.1
in: str project_id; bool from_list = False
out: None
func: NEW: validates board.project_by_id(project_id) and opens Project Info (seat seam wired to ProjectInfoDrawer in inc11C)
module: taskboard/app.py
examples: (TC-7857) called by D on Kanban/Gantt and D in ProjectPicker

TaskboardApp.palette_run
req: LLR-6113.2
in: str action
out: None
func: CHANGED: forwards name == "project_info" over ProjectPicker to self.screen.action_project_info() (exact sibling of postmortem)
module: taskboard/app.py
examples: (TC-7858) ctrl+p Project info over P list calls open_project_info(pid, from_list=True)

## Entities

[Data: KEYMAP]
in: tuple
desc: CHANGED: adds Key("D", "D", "project_info", "Project info", group="misc", bar=False, views=("kanban", "gantt"), also="the P list", words=("dossier", "brief", "notes", "links", "info", "wiki")) right after r Postmortem

[Data: ProjectPicker.BINDINGS]
in: list
desc: CHANGED: adds Binding("D", "project_info", "Project info")

## Edges

_band_facts ──▶ band_rule_facts
[Data: KEYMAP] ──▶ TaskboardApp.palette_run
[Data: KEYMAP] ──▶ TaskboardApp.action_project_info
TaskboardApp.action_project_info ──▶ TaskboardApp.open_project_info
TaskboardApp.palette_run ──▶ ProjectPicker.action_project_info
ProjectPicker.action_project_info ──▶ TaskboardApp.open_project_info
[Data: ProjectPicker.BINDINGS] ──▶ ProjectPicker.action_project_info
[Data: ProjectPicker.BINDINGS] ──▶ ProjectPicker.compose
