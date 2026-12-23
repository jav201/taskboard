# Code-Wire prototype — inc11A (models.py, boards.py)

Differences from `graph-baseline-11A.cw.md` for inc11A (`US-6101`, `HLR-6101`–`HLR-6105`,
`I-11-1`–`I-11-3`). Every oracle value is read from `inc11A/examples/examples.json`.

## Nodes

Project.from_dict
req: LLR-6101.1, LLR-6101.2, LLR-6101.3
in: dict d
out: Project
func: CHANGED: _PROJECT_KEYS includes "notes", "urls", "images"; parses notes (str else ""), urls (list of non-blank str else []), images (list of non-blank str else []) totally without raising on hostile inputs, excluding all three keys from extra
module: taskboard/models.py
examples: (TC-7802) valid notes/urls/images stored in order and absent from extra
examples: (TC-7803) all 8 hostile payloads in examples.json["hostile_from_dict"] coerce cleanly without raising

Board._to_dict
req: LLR-6102.1, LLR-6102.2
in: object item; bool with_created = False
out: dict
func: CHANGED: for Project, pops "notes", "urls", "images" from both extra and d, then writes each key only when non-empty (notes has non-whitespace str, urls/images non-blank strings) so empty-info projects remain byte-identical to main 1bf4ae8
module: taskboard/models.py
examples: (TC-7804) empty Project omits notes/urls/images and matches empty_roundtrip_sha256
examples: (TC-7805) populated Project round-trips losslessly and cleared fields never resurrect stale extra values

project_has_info
req: LLR-6103.1
in: object project
out: bool
func: NEW: total predicate returning True iff project has non-whitespace str notes, or at least one non-blank str in urls, or at least one non-blank str in images; returns False for None or arbitrary objects
module: taskboard/models.py
examples: (TC-7806) matches all 8 cases in examples.json["detection"]["has_info"]

find_info_tasks
req: LLR-6103.2
in: Board board; str project_id
out: list
func: NEW: returns non-archived tasks in project_id whose title matches INFO_TASK_TITLE_RE and that carry non-empty notes.strip(), urls, or images, preserving stored board order
module: taskboard/models.py
examples: (TC-7807) returns ["t1", "t2", "t3", "t9"] on the 9-task detection fixture

migrate_task_to_project_info
req: LLR-6104.1, LLR-6104.2, LLR-6104.3
in: Project project; Task task; bool archive = True
out: MigrateResult
func: NEW: sets or appends ("\n\n---\n") task.notes.strip() onto project.notes, appends deduplicated non-blank urls and images in order, sets task.archived = True iff archive is True, returns MigrateResult with exact added counts and changed flag
module: taskboard/models.py
examples: (TC-7808) initial fill + archive=True sets notes/urls/images, archives task, changed=True
examples: (TC-7809) append onto existing notes with archive=False preserves prior notes, deduplicates, leaves task unarchived
examples: (TC-7810) blank/duplicate task with archive=False returns MigrateResult(False, 0, 0, False, False)

_refusal
req: LLR-6105.1
in: Board src; Board dst; str pid; list mine
out: str?
func: CHANGED: checks dst.image_dir(x).exists() for x in [pid] + [t.id for t in mine], returning "the target already holds images/{pid}" on project image folder collision
module: taskboard/boards.py
examples: (TC-7811) refuses when dst.image_dir(pid) exists

move_project
req: LLR-6105.2, LLR-6105.3
in: Board src; Board dst; str project_id; MovePlan plan; str day; tuple names
out: tuple
func: CHANGED: includes proj.id in img_src under the same resolve().parent == images symlink boundary as task folders, rewrites proj.images entries inside src.image_dir(proj.id) to dst.image_dir(proj.id) (preserving external paths and URLs), moves images/{proj.id} atomically via .{pid}.moving, and appends "moved images/{proj.id}" to steps
module: taskboard/boards.py
examples: (TC-7812) real project image folder moves atomically, rewrites owned paths, keeps external URL verbatim
examples: (TC-7813) symlink pointing outside images/ is never followed, moved, or rewritten

## Entities

[Data: Project]
in: dataclass
desc: project record in taskboard/models.py (notes, urls, images appended after stages; _PROJECT_KEYS updated)

[Data: Task]
in: dataclass
desc: task record in taskboard/models.py (carries notes, urls, images, archived)

[Data: Board]
in: class
desc: board container with projects, tasks, path, settings, phases, image_dir()

[Data: MigrateResult]
in: NamedTuple
desc: NEW: (added_notes, added_urls, added_images, archived, changed)

[Data: MovePlan]
in: dataclass
desc: cross-board project move plan (project_id, tasks, refusal, dst_stamp)

## Edges

Project.from_dict ──▶ [Data: Project]
[Data: Project] ──▶ Board._to_dict
[Data: Project] ──▶ project_has_info
[Data: Board] ──▶ find_info_tasks
[Data: Task] ──▶ find_info_tasks
[Data: Project] ──▶ migrate_task_to_project_info
[Data: Task] ──▶ migrate_task_to_project_info
migrate_task_to_project_info ──▶ [Data: MigrateResult]
[Data: Board] ──▶ _refusal
[Data: MovePlan] ──▶ move_project
[Data: Board] ──▶ move_project
[Data: Project] ──▶ move_project
