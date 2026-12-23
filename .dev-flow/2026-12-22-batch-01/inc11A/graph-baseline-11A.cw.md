# Code-Wire baseline — inc11A (models.py, boards.py on main 1bf4ae8)

Existing functions changed by inc11A before Batch 11 edits.

## Nodes

Project.from_dict
req: HLR-404
in: dict d
out: Project
func: TOTAL: parses name, color, status, archived, pinned, start_date, due_date, show_in_present, present_rank, tags, stages, and puts unknown keys into extra via _extra_keys(d, _PROJECT_KEYS); notes/urls/images are currently unknown and land raw in extra
module: taskboard/models.py
examples: Project.from_dict({"id": "p1", "name": "A"}) -> Project(id="p1", name="A")

Board._to_dict
req: LLR-4302.1, LLR-5701.1
in: object item; bool with_created = False
out: dict
func: serializes Project/Task via asdict(item), strips default/empty optional keys (tags, stages, stage, created, mark, present_rank, show_in_present), and merges {**extra, **d}
module: taskboard/models.py
examples: empty Project omits tags and stages

_refusal
req: LLR-2205.2
in: Board src; Board dst; str pid; list mine
out: str?
func: checks id folder validity, id clashes, target image_dir collisions for tasks in mine only (not pid), and target phases
module: taskboard/boards.py
examples: returns "the target already holds images/<tid>" if dst.image_dir(t.id).exists()

move_project
req: LLR-2205.2
in: Board src; Board dst; str project_id; MovePlan plan; str day; tuple names
out: tuple
func: locks dst, backs up src/dst/history, deep-copies boards, builds img_src for moving tasks only (checking resolve().parent == images), rewrites task.images paths, saves dst then src atomically, moves task image folders via .{tid}.moving, splits history
module: taskboard/boards.py
examples: returns (new_src, steps) with "moved images/<tid>" for task folders only

## Entities

[Data: Project]
in: dataclass
desc: project record in taskboard/models.py (fields ending at id, stages)

[Data: Task]
in: dataclass
desc: task record in taskboard/models.py (carries notes, urls, images, archived)

[Data: Board]
in: class
desc: board container with projects, tasks, path, settings, phases, image_dir()

[Data: MovePlan]
in: dataclass
desc: cross-board project move plan (project_id, tasks, refusal, dst_stamp)

## Edges

Project.from_dict ──▶ [Data: Project]
[Data: Project] ──▶ Board._to_dict
[Data: Board] ──▶ _refusal
[Data: MovePlan] ──▶ move_project
[Data: Board] ──▶ move_project
