# Code-Wire baseline — inc11D (report_html.py, report_workspace.py, report_deck.py on inc11C a766cd8)

Existing functions changed by inc11D before edits.

## Nodes

report_html.extract
req: LLR-3101.1, LLR-5984.1
in: list boards; dict people; dict marks; date today; str? project = None; bool postmortem = True
out: dict
func: extracts read-only JSON-able boards, projects (16 keys, no "info"), tasks, people, marks, and optional postmortem
module: taskboard/report_html.py
examples: out_projects entries carry 16 keys without "info"

report_workspace.render
req: LLR-3102.1, LLR-3103.1
in: dict d
out: str
func: renders interactive workspace HTML with SECTIONS (optional postmortem, gantt, table, notes, milestones) and Download this view reduce(); no Project Info section
module: taskboard/report_workspace.py
examples: shell holds #s-postmortem before #s-gantt; no #s-project-info

report_deck._project_slide
req: LLR-3105.1
in: dict p; list tasks; dict boards; dict marks; date today; int n; dict? entries = None
out: str
func: renders project slide header, subtitle, wide/narrow SVG Gantt, task notes, optional entries, and footer count; no Project Brief card
module: taskboard/report_deck.py
examples: emits slide without .pi-deck

## Entities

[Data: report_workspace.SHELL]
in: str
desc: HTML shell with #s-postmortem, #s-gantt, #s-table, #s-notes, #s-milestones

[Data: report_workspace.JS]
in: str
desc: inline offline JS with SECTIONS, render(), and reduce()

[Data: report_deck.CSS]
in: str
desc: inline offline CSS for deck slides, cover, overview, and print

## Edges

report_html.extract ──▶ report_workspace.render
report_html.extract ──▶ report_deck._project_slide
[Data: report_workspace.SHELL] ──▶ report_workspace.render
[Data: report_workspace.JS] ──▶ report_workspace.render
[Data: report_deck.CSS] ──▶ report_deck._project_slide
