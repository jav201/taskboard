# Shared Interfaces — batch 2026-12-22-batch-01 (batch 11: Project Info)

All cross-increment seams pinned before `inc11A` implementation so `inc11A → inc11B → inc11C → inc11D` compose with one-way layered imports and zero drift.

## I-11-1 — `models.Project` Project Info fields & serialization (`inc11A`, read by `inc11B/C/D`)

- Dataclass fields appended **after `stages`** (preserving every positional constructor call):
  ```python
  notes: str = ""
  urls: list[str] = field(default_factory=list)
  images: list[str] = field(default_factory=list)
  ```
- `_PROJECT_KEYS` adds `"notes"`, `"urls"`, `"images"`.
- `Project.from_dict(d)` is total (never raises on hostile types):
  - `notes`: `d.get("notes") if isinstance(d.get("notes"), str) else ""`.
  - `urls`: `[u for u in raw if isinstance(u, str) and u.strip()]` when `isinstance(raw := d.get("urls"), list)` else `[]`.
  - `images`: `[i for i in raw if isinstance(i, str) and i.strip()]` when `isinstance(raw := d.get("images"), list)` else `[]`.
- `Board._to_dict(item, with_created: bool = False)` for `Project`:
  - Pops `"notes"`, `"urls"`, `"images"` from both `extra` and `d` so stale/legacy values in `extra` never resurrect.
  - Writes `"notes"` only when `isinstance(item.notes, str) and item.notes.strip()` (exact string preserved; whitespace-only notes omitted to align with `project_has_info`, `R-E3-11A-1`).
  - Writes `"urls"` only when non-empty (`[u for u in item.urls if isinstance(u, str) and u.strip()]`).
  - Writes `"images"` only when non-empty (`[i for i in item.images if isinstance(i, str) and i.strip()]`).
  - Result: any project with empty Project Info serializes **byte-for-byte identically** to pre-Batch-11 `board.json`.

## I-11-2 — Pure Project Info helpers in `models.py` (`inc11A`, consumed by `inc11B/C/D`)

- `INFO_TASK_TITLE_RE = re.compile(r"^\s*(?:project\s+)?info\b", re.IGNORECASE)`
- `project_has_info(project: Project | None) -> bool`:
  - Total (accepts `None` or arbitrary object). Returns `True` iff `project` has non-whitespace `notes`, at least one non-blank string in `urls`, or at least one non-blank string in `images`.
- `find_info_tasks(board: Board, project_id: str) -> list[Task]`:
  - Returns non-archived tasks belonging to `project_id` whose `title` matches `INFO_TASK_TITLE_RE` AND that carry non-empty `notes.strip()`, `urls`, or `images`, preserving board task order.
- `MigrateResult(NamedTuple)`:
  ```python
  class MigrateResult(NamedTuple):
      added_notes: bool
      added_urls: int
      added_images: int
      archived: bool
      changed: bool
  ```
- `migrate_task_to_project_info(project: Project, task: Task, *, archive: bool = True) -> MigrateResult`:
  - Pure in-memory mutation (caller handles atomic persistence and undo snapshot):
  - Notes: if `task.notes.strip()`: sets `project.notes = task.notes.strip()` when `project.notes.strip()` is empty, else appends `"\n\n---\n" + task.notes.strip()`.
  - URLs: appends each non-blank `u` from `task.urls` not already in `project.urls` (preserving order).
  - Images: appends each non-blank `ref` from `task.images` not already in `project.images` (preserving order).
  - Archive: sets `task.archived = True` when `archive=True` (does not alter `task.archived` when `archive=False`).
  - `changed` is `True` iff notes, urls, images, or `task.archived` actually changed.

## I-11-3 — Cross-board project image carry in `boards.py` (`inc11A`, consumed by `P → m`)

- `boards._refusal(src, dst, project_id, mine)` checks `dst.image_dir(pid).exists()` alongside `dst.image_dir(t.id).exists()` so a move never overwrites an existing target `images/<project_id>/`.
- `boards.move_project(...)`:
  - Includes `proj.id` in `img_src` whenever `src.image_dir(proj.id).is_dir()` and `src.image_dir(proj.id).resolve().parent == images` (identical symlink/junction boundary to task images).
  - Rewrites absolute paths inside `proj.images` pointing under `src.image_dir(proj.id)` to `dst.image_dir(proj.id)` while preserving external paths and remote URLs unchanged.
  - Moves `images/<project_id>/` atomically via `.{pid}.moving` + `os.replace` and records `f"moved images/{proj.id}"` in `steps`.

## I-11-4 — Key seat `D`, `· info` indicator, and `P` list seam (`inc11B`, wired by `inc11C`)

- `keymap.KEYMAP` seats `Key("D", "D", "project_info", "Project info", group="misc", bar=False, views=("kanban", "gantt"), also="the P list", words=("dossier", "brief", "notes", "links", "info", "wiki"))` immediately after `r Postmortem`.
- `TaskboardApp.open_project_info(self, project_id: str, from_list: bool = False) -> None` and `TaskboardApp.action_project_info(self) -> None`: called by `D` on Kanban/Gantt, `ctrl+p`, and `ProjectPicker.action_project_info`.
- `ProjectPicker` (`modals.py`): binds `D` → `action_project_info`, updates two-line title with `D info`, appends dim/accent `· info` when `project_has_info(p)` else amber `· INFO↑` when `find_info_tasks(self.board, p.id)` is non-empty.

## I-11-5 — HTML report extraction & offline image caps (`inc11D`)

- `report_html.py` constants: `INFO_IMG_MAX_BYTES = 2 * 1024 * 1024` (2 MiB/image), `INFO_IMG_TOTAL_MAX_BYTES = 10 * 1024 * 1024` (10 MiB/report).
- `report_html.extract(...)` adds `"info"` dict to each `out_projects` entry only when `project_has_info(p)` (else `None`):
  ```python
  {
      "notes_html": str,      # from report_html.notes_html(p.notes, people)
      "notes_text": str,      # plain text for search/copy
      "urls": list[str],      # validated http/https URLs only
      "images": list[dict],   # {"name": basename_only, "data_uri": str | None, "note": str | None}
  }
  ```
- Privacy/security invariant: exported HTML NEVER embeds raw local filesystem paths — only `Path(ref).name` (basename) and validated `data:image/<mime>;base64,...` (or safe fallback note if missing/unreadable/over-cap/remote URL).
