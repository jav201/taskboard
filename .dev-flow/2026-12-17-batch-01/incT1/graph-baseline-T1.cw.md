# Code-Wire baseline — incT1 — tags on projects, the slice as the code stands

The code incT1 touches, as it stands on the base: the projects' stored shape in `models.py`
(`Project`, `Project.from_dict`, `Board._to_dict`, `_PROJECT_KEYS`, and the reused
`strip_controls`), the project form in `modals.py` (`ProjectModal.__init__`, `compose`, `_save`
and the unchanged `_read_dates` it calls; `ProjectPicker.action_edit` and the unchanged
`_on_edited`), and `app.py` (`TaskboardApp.action_add_project`, the unchanged
`_on_project_added` and `board_lanes`), plus the unchanged `team_sync.TeamState.apply_config_to_board`
that `team.json` projects pass through. TODAY Thursday 2026-12-17. No `tags` field exists yet; a
`tags` key in a board file or `team.json` lands in `Project.extra` and is written back verbatim.

## Nodes

strip_controls
req: LLR-5602.1, LLR-5603.3, LLR-5606.3
in: object value
out: object cleaned
func: the one control-byte rule: a str loses every C0 byte but tab and newline, DEL and every C1 byte; any other value is returned unchanged
module: taskboard/models.py
examples: (TC-5903) `ac\x07me` → `acme`

Project
req: HLR-5601, LLR-5601.1, LLR-5601.2
in: str name; str color = "violet"; str status = "on_track"; bool archived = False; bool pinned = False; str? start_date = None; str? due_date = None; bool show_in_present = True; int? present_rank = None; dict extra = {}; str id = new
out: Project project
func: the project record: name, color, status, archived, pinned, start_date, due_date, show_in_present, present_rank, extra and id; no `tags` field today, so a stored `tags` key lands in `extra`
module: taskboard/models.py
examples: (AT-5606) `Project.from_dict({"name": "App", "tags": ["Acme"]})` → project has no `tags` field and `extra` holds `{"tags": ["Acme"]}` verbatim

Project.from_dict
req: HLR-5601, HLR-5603, LLR-5601.1, LLR-5603.1, LLR-5603.6
in: dict d
out: Project project
func: the loading rule for a project from a board file or a teammate's `team.json` alike: bad name becomes `Untitled`, bad dates None, unknown status or colour the default, flags True only as boolean True, unknown keys kept verbatim in `extra`; `tags` is unknown today
module: taskboard/models.py
examples: (TC-5908) d `{"name": "Acme", "tags": "acme"}` → loads without raising, `extra` holds `"tags"` `"acme"`
examples: (AT-5604) team.json project `{"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"]], "diseño": 1}` → `extra` keeps the raw `tags` list unchanged

Board._to_dict
req: HLR-5601, LLR-5601.1
in: object item; bool with_created = False
out: dict d
func: serializes a Project/Task, merging its preserved `extra` back in with known fields winning; a raw `extra["tags"]` is written back verbatim today since `tags` is not a field
module: taskboard/models.py
examples: (TC-5901) a project loaded with extra `{"tags": ["Acme"]}` → the dict holds `"tags": ["Acme"]` as stored, not normalised
examples: (TC-5901) a project with no `tags` key → the dict has no `"tags"` key

ProjectModal.__init__
req: LLR-5604.1, LLR-5604.2
in: ProjectModal self; Project? project = None; str? board_hint = None
out: None
func: stores `project` and `board_hint` (the caller-computed `calendar_names(board)` hint); no `tags_in_use` today
module: taskboard/modals.py
examples: (AT-5605) `ProjectModal(None, board_hint="")` → `board_hint` `""`, no tags-in-use data kept

ProjectModal.compose
req: LLR-5604.1, LLR-5604.5, LLR-5607.1, LLR-5608.2
in: ProjectModal self
out: ComposeResult widgets
func: title, Name label and `#f-name`, then `.modal-grid` (Color, Status, Pinned, Start, Due), Team, board hint, Linked dates, Save/Cancel buttons and the key line; no Tags label or `#f-tags` input today
module: taskboard/modals.py
examples: (AT-5608) compose of the project form → box outer width `62`, `.modal-grid` children heights `[2, 3, 2, 3, 2, 3, 2, 3, 2, 3]`, key line `alt+s save   alt+t start   alt+d due   esc cancel`

ProjectModal._save
req: HLR-5605, HLR-5606, LLR-5605.1, LLR-5606.4
in: ProjectModal self
out: None
func: `_read_dates` first (a refused date notifies, focuses and returns without dismissing), then builds the payload `name`, `color`, `status`, `pinned`, `start_date`, `due_date`, `date_links`, `country` and dismisses; no tags are read or written
module: taskboard/modals.py
examples: (AT-5607) `#f-start` `banana`, `alt+s` → dates `None`, the form stays open and no payload is dismissed
examples: (TC-5919) a valid form → payload has eight keys, no `"tags"`

ProjectModal._read_dates
req: LLR-5606.4
in: ProjectModal self
out: tuple(str? start, str? due)? dates
func: reads `#f-start` then `#f-due` as date words; on the first refusal notifies the shipped date refusal notice plain, focuses that input and returns None; else the two ISO strings or None per empty field
module: taskboard/modals.py
examples: (AT-5607) `#f-start` `banana` → dates `None`, the date refusal notice shown, form open

ProjectPicker.action_edit
req: LLR-5604.2, LLR-5604.3, LLR-5607.1, LLR-5607.3
in: ProjectPicker self
out: None
func: pushes `ProjectModal(proj, board_hint=calendar_names(self.board))` for the highlighted project with `_on_edited` as callback; passes no tags in use
module: taskboard/modals.py
examples: (AT-5608) `P` then `e` on a highlighted project → `ProjectModal` opens for that project with the board hint

ProjectPicker._on_edited
req: LLR-5605.2
in: ProjectPicker self; Project proj; dict? data
out: None
func: applies each payload key to the project (`date_links` and `country` into `extra`, the rest by `setattr`), then `board.save()`, repaints and reloads the list
module: taskboard/modals.py
examples: (AT-5606) a payload key `"tags"` `["acme", "diseño"]` → `setattr` sets an ad-hoc instance attribute today (no dataclass field), so `asdict` and `board.save()` do not write it

TaskboardApp.action_add_project
req: LLR-5604.2, LLR-5607.1, LLR-5607.3
in: TaskboardApp self
out: None
func: `p`: pushes `ProjectModal(board_hint=calendar_names(self.board))` with `_on_project_added` as callback; no tags in use passed today
module: taskboard/app.py
examples: (AT-5608) `p` → the new-project form opens with the board hint

TaskboardApp._on_project_added
req: LLR-5605.1
in: TaskboardApp self; dict? data
out: None
func: pops `date_links` and `country` from the payload, builds `Project(**data)`, puts the two into `extra`, adds the project to the board and repaints
module: taskboard/app.py
examples: (TC-5919) payload with the eight keys → the new project is added with defaults; a payload key `"tags"` would raise `TypeError` today because `tags` is not a field

board_lanes
req: LLR-5604.3, LLR-5604.4
in: app app
out: tuple(list lanes, list ids)
func: every active board as `(name, colour, board | None, state)`: the open board as the app holds it, another passed to `peek_board` and never saved, None when its file is missing or unreadable, and the open unlisted `--open` board last with id None; a peeked file is read once by `peek_board`'s JSON check and again by `Board.load`, which on a failing second read writes a `<board>.json.corrupt` quarantine sidecar beside it
module: taskboard/app.py
examples: (AT-5605) three-board registry → three lanes, the open board's object and two `peek_board` reads
examples: (TC-5917) a registry entry whose file is missing → lane with board `None`, state `file missing`

peek_board
req: LLR-5604.3, LLR-5604.4
in: path path
out: Board board
func: a board read without saving: an existing file is parsed once to check it is a JSON object, then `Board.load(p)` reads it a second time and, if that read fails, `Board.load` calls `_quarantine_corrupt_file` and writes a `.corrupt` sidecar in the board's folder; a missing file gives an empty unsaved board; an unreadable file gives an empty board with `file_unreadable` in the load report
module: taskboard/boards.py
examples: (TC-5917) a registry entry whose file is missing → empty board with state `file missing`
examples: (TC-5916) a mid-replace read on the second read → `Board.load` writes `<board>.json.corrupt` beside the other board

TeamState.apply_config_to_board
req: LLR-5603.6, LLR-5603.7
in: TeamState self; Board board
out: None
func: applies `team.json`: shared phases, shared projects whose id exists get only `name`, `color`, `status`, `start_date`, `due_date`, `archived`, a new shared project is built through `Project.from_dict`; `tags` is not in the existing-project field list
module: taskboard/team_sync.py
examples: (AT-5604) `team.json` project `{"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"]], "diseño": 1}` new to the board → `Project.from_dict` keeps the raw `tags` value in `extra` today
examples: (TC-5913) existing project holding raw `extra["tags"]` `["old"]` against a synced `["new"]` → the existing project keeps `["old"]`

## Entities

[Data: Project.extra]
in: dict
desc: the unknown project keys kept verbatim; today a stored `tags` value lives here and is written back untouched by `Board._to_dict`

[Data: models._PROJECT_KEYS]
in: set[str]
desc: the modelled project keys: id, name, color, status, archived, pinned, start_date, due_date, extra, show_in_present, present_rank; `tags` is absent today

[Data: TaskboardApp.registry]
in: board registry
desc: the active board entries `board_lanes` reads; the open board as the app holds it, other boards read with `peek_board` and never written

## Edges

[Data: models._PROJECT_KEYS] ──▶ Project.from_dict
[Data: Project.extra] ──▶ Board._to_dict
[Data: Project.extra] ──▶ ProjectModal.compose
ProjectPicker.action_edit ──▶ ProjectModal
TaskboardApp.action_add_project ──▶ ProjectModal
TaskboardApp.action_add_project ──▶ board_lanes
[Data: TaskboardApp.registry] ──▶ board_lanes
board_lanes ──▶ peek_board
ProjectModal._save ──▶ ProjectModal._read_dates
TeamState.apply_config_to_board ──▶ Project.from_dict
