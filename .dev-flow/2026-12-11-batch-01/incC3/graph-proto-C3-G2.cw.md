# Code-Wire prototype — incC3 group G2 (modals.py, app.py) — the Team select, the hint, the save

Only the differences from `graph-baseline-C3.cw.md`. Reads I-C3-1 from group G1
(`interfaces.md`); provides I-C3-2. TODAY Friday 2026-12-11; the hint texts are literal, the
dates come from `examples/examples.json`. R-E1-14: `country` reaches `extra` in NO existing
path, so the app pops it and writes `extra["country"]` itself.

## Nodes

TaskModal.compose
req: LLR-5423.1, LLR-5423.2, LLR-5423.3, LLR-5423.6
in: TaskModal self
out: ComposeResult result
func: CHANGED (R-E5-3): the `Team` select (`#f-team`) sits in the TITLE ROW, after `Show in presentation` (`#f-present`) — not in the chip row — and the separate hint Label is dropped: its first option reads `Default (<Name>)` for the project's country, else `Default (board)`, then the five names in `HOLIDAY_CODES` order. The select preselects the task's stored country, `Default` when none or unknown
module: taskboard/modals.py
examples: (TC-5621) the options are `Default (board), Mexico, United States, Germany, India, Czech Republic`, exactly, in order
examples: (TC-5622) a task in a project with `extra["country"] == "IN"` → first option `Default (India)`, and no `#team-hint` label in the dialog
examples: (TC-5623) a board with MX and US on → `Default (board)`; a board with no country on → `Default (board)`
examples: (TC-5626) a task with `extra["country"] == "JP"` → `Default` selected, the dialog still opens
examples: (TC-5628) at 80x24 `#f-team` is `#task-head`'s child right after `#f-present`, wholly on screen, and `#task-chips` holds no `f-team`

TaskModal._save
req: LLR-5423.4, LLR-5423.5
in: TaskModal self
out: None
func: CHANGED: adds `country` to the returned dict — the chosen option's code, or `None` for `Default` (the app removes the key on `None`)
module: taskboard/modals.py
examples: (TC-5624) choose India, save → `task.extra["country"] == "IN"`
examples: (TC-5625) choose `Default`, save → the key `country` is absent from `task.extra`

TaskModal.on_select_changed
req: LLR-5423.7
in: TaskModal self
out: None
func: CHANGED (R-E1-27, R-E5-3): on every `#f-project` change, rewrites the `Team` select's first option at once to the new project's default and keeps the country the user chose
module: taskboard/modals.py
examples: (TC-5627) the first option reads `Default (board)`; change `#f-project` to a project with `extra["country"] == "IN"` → it reads `Default (India)` at once, with the chosen country kept

ProjectModal.__init__
req: LLR-5424.2
in: Project project?; str board_hint
out: ProjectModal modal
func: CHANGED: gains `board_hint: str` — each caller (`ProjectPicker.action_edit`, the app's new-project path) computes it with `calendar_names(board)` (R-E3-7); `compose` shows it verbatim as the `(board: <names>)` hint
module: taskboard/modals.py
examples: (TC-5632) a board with MX and US on → the caller passes `Mexico + United States` and the hint reads `(board: Mexico + United States)`

ProjectModal.compose
req: LLR-5424.1, LLR-5424.2, LLR-5424.5
in: ProjectModal self
out: ComposeResult result
func: CHANGED: adds the `Team` select (`#f-team`) — `Board` then the five names in `HOLIDAY_CODES` order — and the hint `(board: <board_hint>)`, `board_hint` the caller-computed `calendar_names(board)` passed to the ctor (R-E3-7). Preselects the project's stored country, `Board` when none or unknown
module: taskboard/modals.py
examples: (TC-5631) the options are `Board, Mexico, United States, Germany, India, Czech Republic`, exactly, in order
examples: (TC-5632) a board with MX and US on → `(board: Mexico + United States)`; a board with no country on → `(board: no national holidays)`
examples: (TC-5635) a project with `extra["country"] == "ZZ"` → `Board` selected

ProjectModal._save
req: LLR-5424.3, LLR-5424.4
in: ProjectModal self
out: None
func: CHANGED: adds `country` to the returned dict — the chosen option's code, or `None` for `Board`
module: taskboard/modals.py
examples: (TC-5633) choose Germany, save → `project.extra["country"] == "DE"`
examples: (TC-5634) choose `Board`, save → the key `country` is absent from `project.extra`

ProjectPicker.action_edit
req: LLR-5424.2
in: ProjectPicker self
out: None
func: CHANGED: computes `calendar_names(self.board)` and passes it as `board_hint` to `ProjectModal(proj, board_hint=...)` (R-E3-7)
module: taskboard/modals.py
examples: (TC-5632) edit a project on a board with MX and US on → the editor's hint reads `(board: Mexico + United States)`

ProjectPicker._on_edited
req: LLR-5424.3, LLR-5424.4
in: ProjectPicker self; Project proj; dict? data
out: None
func: CHANGED: routes the `country` key to `proj.extra["country"]` (and removes it on `None`), like `date_links`
module: taskboard/modals.py
examples: edit a project, save Germany → `proj.extra["country"] == "DE"`; save `Board` → the key removed

TaskboardApp._on_task_added
req: LLR-5423.4, LLR-5423.5, LLR-5421.4
in: TaskboardApp self; dict? data
out: None
func: CHANGED: pops `country` before `Task(**data)`; writes `task.extra["country"]` (the code) or removes it on `None`
module: taskboard/app.py
examples: (AT-5421) add a task, choose India → the saved task's `extra["country"] == "IN"`; choose `Default` → the key `country` is gone

TaskboardApp._on_task_edited
req: LLR-5423.4, LLR-5423.5, LLR-5421.4
in: TaskboardApp self; Task task; dict? data
out: None
func: CHANGED: pops `country` before the `setattr` loop; writes `task.extra["country"]` (the code) or removes it on `None`
module: taskboard/app.py
examples: (TC-5604) save a task whose country is IN → the task's JSON holds `"country": "IN"`; reload → `extra["country"] == "IN"`

TaskboardApp.action_add_project
req: LLR-5424.2
in: TaskboardApp self
out: None
func: CHANGED: computes `calendar_names(self.board)` and passes it as `board_hint` to `ProjectModal(board_hint=...)` (R-E3-7)
module: taskboard/app.py
examples: (AT-5422) `p` on a board with MX and US on → the new-project dialog's hint reads `(board: Mexico + United States)`

TaskboardApp._on_project_added
req: LLR-5424.3, LLR-5424.4, LLR-5421.4
in: TaskboardApp self; dict? data
out: None
func: CHANGED: pops `country` before `Project(**data)`; writes `proj.extra["country"]` (the code) or removes it on `None`, beside `date_links`
module: taskboard/app.py
examples: (AT-5422) add a project, choose Germany → `project.extra["country"] == "DE"`; choose `Board` → the key removed

## Entities

[Interface: ProjectModal board_hint (I-C3-2)]
desc: `ProjectModal(..., board_hint: str)` — each caller computes it with `calendar_names(board)` (R-E3-7); the dialogs still return `country` (an offered code, or `None` to remove) and the app pops it and writes `extra["country"]` itself (R-E1-14)

## Edges

TaskModal.compose ──▶ country_code
TaskModal.on_select_changed ──▶ country_code
ProjectModal.compose ──▶ country_code
ProjectPicker.action_edit ──▶ calendar_names
TaskboardApp.action_add_project ──▶ calendar_names
