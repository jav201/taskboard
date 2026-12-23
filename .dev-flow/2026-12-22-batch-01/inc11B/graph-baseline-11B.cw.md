# Code-Wire baseline — inc11B (keymap.py, views.py, modals.py, app.py on inc11A f67260d)

Existing functions changed by inc11B before edits.

## Nodes

_band_facts
req: LLR-5101.3
in: KanbanBand band; date today; Board board; str finish = ""
out: list
func: builds left-to-right Kanban grouped project band facts (origin chip, name, open count, high count, at risk, finish, project due); no Project Info indicator
module: taskboard/views.py
examples: returns facts without " · info"

band_rule_facts
req: LLR-5101.1
in: Board board; KanbanBand band; date today; bool show_archived; int w
out: tuple
func: computes bare facts + milestones and optionally inserts finish when milestone run is unchanged and total width <= w
module: taskboard/views.py
examples: returns (facts, has_milestone)

_gantt_group_label
req: LLR-5632.1
in: GanttGroup g; int label_w; bool paged = False; Board? lens_board = None
out: str
func: builds Gantt group label with open count, late count, done count, shedding from right when narrow; no Project Info bit
module: taskboard/views.py
examples: exact width label_w without "info"

_stage_gantt_rows
req: LLR-5721.3
in: list projs; Board board; GanttAxis ax; object geo; int label_w; int chip_w; int w; int fold; object sel; dict rows; int top; date today; str? query = None; dict? tids = None
out: list
func: draws stage gantt project span rows, stage rows, and task rows; project span label has no Project Info indicator
module: taskboard/views.py
examples: project span row carries name + blocked/hidden counts only

ProjectPicker.compose
req: LLR-5971.4
in: (none)
out: ComposeResult
func: yields two-line title ("Projects — e edit · x archive · d delete / m move to board · r postmortem · esc close") and OptionList
module: taskboard/modals.py
examples: two-line title without D info

ProjectPicker._project_line
req: LLR-5971.2
in: Project p
out: Text
func: formats project name, status, archived flag, task count, and completed postmortem marker as plain Text
module: taskboard/modals.py
examples: returns Text without info or INFO↑ suffix

TaskboardApp.palette_run
req: HLR-5903, LLR-5972.3
in: str action
out: None
func: runs seat command from palette where applicable, forwarding postmortem over ProjectPicker; has no project_info branch
module: taskboard/app.py
examples: forwards postmortem over ProjectPicker

## Entities

[Data: KEYMAP]
in: tuple
desc: seat tuple in taskboard/keymap.py (77 rows before inc11B)

[Data: ProjectPicker.BINDINGS]
in: list
desc: bindings on ProjectPicker (escape, e, x, d, m, r, j, k)

## Edges

_band_facts ──▶ band_rule_facts
[Data: KEYMAP] ──▶ TaskboardApp.palette_run
[Data: ProjectPicker.BINDINGS] ──▶ ProjectPicker.compose
