# Requirements — inc11A (batch 2026-12-22-batch-01)

Project Info data model, omit-when-empty JSON persistence, pure detection and `"INFO"` task
migration helpers (`models.py`), and cross-board project image folder carry (`boards.py`)
for Batch 11 (`US-6101`, `I-11-1`–`I-11-3`).

Base commit: `main` `1bf4ae8`. Examples: `inc11A/examples/examples.json` (computed by
`inc11A/examples/compute_examples.py` directly against the live codebase).

## User stories

- **US-6101** — Project Info data model, persistence, migration engine, and cross-board image
  carry: as the owner, each project persists rich notes, URLs, and images safely alongside
  existing project fields without altering JSON bytes for projects with no Project Info,
  provides total helpers to detect and migrate legacy `"INFO"` tasks (with deduplication and
  archive/keep control), and carries project-owned images safely when moving a project between
  boards.

## Canon rows amended

| Canon id | How inc11A amends it |
|---|---|
| `HLR-404` | `Project.from_dict` extends its total loading rule to `notes`, `urls`, and `images` (never raising on hostile types from `board.json` or `team.json`). |
| `LLR-5701.9` | `Project` appends `notes`, `urls`, and `images` after `stages` (which remains immediately after `id`, preserving all positional callers). |
| `LLR-2205.2` | `boards._refusal` and `boards.move_project` apply the same collision refusal, symlink boundary, reference rewrite, and atomic move to `images/<project_id>/` and `project.images` as to task image folders. |

## High-level requirements

- **HLR-6101 — Ubiquitous (US-6101).** The system shall store `notes`, `urls`, and `images`
  as first-class fields on `models.Project` (appended after `stages`) with total loading in
  `Project.from_dict`.
  - Threshold: `Project` field order preserves all pre-existing positional fields before
    `notes`/`urls`/`images`; `_PROJECT_KEYS` contains `{"notes", "urls", "images"}`; 100% of
    hostile cases in `examples.json["hostile_from_dict"]` load without raising.
  - *NC:* drop `"notes"`/`"urls"`/`"images"` from `_PROJECT_KEYS` or raise on non-str/non-list
    input: RED. (AT-6101)
- **HLR-6102 — Event (US-6101).** When `Board._to_dict` serializes a `Project`, the system
  shall omit empty `notes`/`urls`/`images` keys so projects without Project Info produce
  byte-identical JSON to `main` `1bf4ae8`, and shall write non-empty keys while stripping any
  stale legacy copies from `extra`.
  - Threshold: 0 byte diff between baseline and new `Board._serialized()` for empty-info
    projects (`examples.json["empty_roundtrip_sha256"]`); 100% lossless round-trip for populated
    projects (`Board.save_atomic()` → `Board.load()`).
  - *NC:* write `"notes": ""` or `"urls": []` for empty projects, or let `extra["notes"]`
    resurrect after clearing: RED. (AT-6102)
- **HLR-6103 — Ubiquitous (US-6101).** The system shall provide total pure helpers
  `models.project_has_info` and `models.find_info_tasks` to report whether a project carries
  Project Info and which non-archived tasks match a legacy `"INFO"` task.
  - Threshold: 100% exact boolean and ordered task-id agreement across all cases in
    `examples.json["detection"]`; `project_has_info(None)` returns `False` without raising.
  - *NC:* treat whitespace-only notes as info, include archived/empty `"INFO"` tasks, or match
    `"Information architecture"`: RED. (AT-6103)
- **HLR-6104 — Event (US-6101).** When `models.migrate_task_to_project_info` migrates a task
  into a project, the system shall copy or append (`"\n\n---\n"`) non-empty notes, append
  deduplicated URLs and images in order, archive the task if and only if `archive=True`, and
  return an accurate `MigrateResult`.
  - Threshold: exact match on `project.notes`, `project.urls`, `project.images`, `task.archived`,
    and all 5 `MigrateResult` fields across `examples.json["migration"]` (initial fill, append
    onto existing info, keep vs archive, and no-op task).
  - *NC:* overwrite existing project notes instead of appending, duplicate existing URLs/images,
    or archive when `archive=False`: RED. (AT-6104)
- **HLR-6105 — Event (US-6101).** When moving a project between boards via `boards.move_plan`
  and `boards.move_project`, the system shall refuse if the target already holds
  `images/<project_id>`, and otherwise atomically move a real project-owned
  `images/<project_id>/` folder while rewriting project-owned absolute `project.images`
  references and refusing to follow symlinks pointing outside `images/`.
  - Threshold: exact refusal text on collision (`"the target already holds images/<pid>"`);
    moved file bytes identical, source folder removed, rewritten absolute refs point into
    target `images/<pid>/`, external paths & remote URLs preserved verbatim, external symlink
    target untouched (`examples.json["move_project"]`).
  - *NC:* skip `images/<project_id>` collision check, fail to rewrite `project.images`, or
    follow a symlink outside `images/`: RED. (AT-6105)

## Low-level requirements

- **LLR-6101.1 — Ubiquitous (HLR-6101).** `models.Project` shall declare `notes: str = ""`,
  `urls: list[str] = field(default_factory=list)`, and
  `images: list[str] = field(default_factory=list)` immediately after `stages`, and
  `models._PROJECT_KEYS` shall contain `"notes"`, `"urls"`, and `"images"`.
  - Threshold: `list(Project.__dataclass_fields__)[-3:] == ["notes", "urls", "images"]`;
    `{"notes", "urls", "images"} <= _PROJECT_KEYS`.
  - *NC:* insert before `id` or omit any key from `_PROJECT_KEYS`: RED. (TC-7801)
- **LLR-6101.2 — Event (HLR-6101).** When `Project.from_dict(d)` receives string `notes` and
  lists of non-blank strings for `urls` and `images`, it shall store them on `Project` in
  input order and exclude `"notes"`, `"urls"`, and `"images"` from `project.extra`.
  - Threshold: exact equality on `notes`, `urls`, `images`, and `"notes" not in p.extra` /
    `"urls" not in p.extra` / `"images" not in p.extra`.
  - *NC:* leak any of the 3 keys into `project.extra` or reorder lists: RED. (TC-7802)
- **LLR-6101.3 — Unwanted behaviour (HLR-6101).** If `Project.from_dict(d)` receives
  non-string `notes` (e.g. `None`, `int`, `bool`, `dict`, `list`) or non-list / mixed-element
  `urls` or `images` (e.g. `None`, scalar string, `int`, blank/whitespace entries), then it
  shall not raise, shall set invalid `notes` to `""`, and shall keep only non-blank `str`
  entries in `urls` and `images`.
  - Threshold: 0 exceptions across all 8 hostile payloads in `examples.json["hostile_from_dict"]`;
    output equals expected normalized fields.
  - *NC:* raise `TypeError`/`AttributeError` or retain blank/non-string items: RED. (TC-7803)
- **LLR-6102.1 — Event (HLR-6102).** When `Board._to_dict(project)` serializes a `Project`
  whose `notes` is empty or whitespace-only and whose `urls` and `images` contain no non-blank
  strings, it shall omit `"notes"`, `"urls"`, and `"images"` from the returned dict.
  - Threshold: `{"notes", "urls", "images"}.isdisjoint(Board._to_dict(p))` and
    `sha256(board._serialized()) == examples.json["empty_roundtrip_sha256"]`.
  - *NC:* emit `"notes": ""`, `"urls": []`, or `"images": []`: RED. (TC-7804)
- **LLR-6102.2 — Event (HLR-6102).** When `Board._to_dict(project)` serializes a `Project`
  with non-empty `notes`, `urls`, or `images`, it shall write only the non-empty keys, strip
  stale `"notes"`/`"urls"`/`"images"` entries from `project.extra`, and round-trip losslessly
  through `Board.save_atomic()` and `Board.load()`.
  - Threshold: exact round-trip equality of `notes`, `urls`, `images`, and stale `extra`
    values never resurrect when a field is cleared back to empty.
  - *NC:* resurrect stale `extra["notes"]` or drop non-empty `urls`/`images` on save: RED.
    (TC-7805)
- **LLR-6103.1 — Ubiquitous (HLR-6103).** `models.project_has_info(project)` shall return
  `True` if and only if `project` has non-whitespace string `notes`, at least one non-blank
  string in `urls`, or at least one non-blank string in `images`; if `project` is `None` or
  lacks those attributes, then it shall return `False` without raising.
  - Threshold: exact boolean across all 8 cases in `examples.json["detection"]["has_info"]`
    (empty, whitespace-only notes, notes-only, url-only, image-only, blank-url-list, `None`,
    non-Project object).
  - *NC:* return `True` for `"   \n\t "` notes or raise on `None`: RED. (TC-7806)
- **LLR-6103.2 — Event (HLR-6103).** When `models.find_info_tasks(board, project_id)` runs,
  it shall return non-archived tasks in `project_id` whose title matches
  `INFO_TASK_TITLE_RE` (`^\s*(?:project\s+)?info\b`, case-insensitive) and that carry at least
  one non-whitespace note, URL, or image, in stored board order.
  - Threshold: exact ordered task-id list across all 9 fixture tasks in
    `examples.json["detection"]["find_info_tasks"]` (includes `"INFO"`, `"  info - links"`,
    `"Project Info"`, excludes archived `"INFO"`, empty `"INFO"`, `"Information architecture"`,
    `"Update info"`, and other project's `"INFO"`).
  - *NC:* include archived or empty `"INFO"` task or match substring `"information"`: RED.
    (TC-7807)
- **LLR-6104.1 — Event (HLR-6104).** When `models.migrate_task_to_project_info(project, task,
  archive=True)` runs on a project with empty notes and a task carrying notes, URLs, and
  images, it shall set `project.notes = task.notes.strip()`, append deduplicated non-blank
  URLs and images, set `task.archived = True`, and return a `MigrateResult` with exact counts
  and `changed=True`.
  - Threshold: exact match against `examples.json["migration"]["initial_archive"]`.
  - *NC:* fail to strip leading/trailing blank lines, skip archiving, or report wrong counts:
    RED. (TC-7808)
- **LLR-6104.2 — Event (HLR-6104).** When `models.migrate_task_to_project_info(project, task,
  archive=False)` runs on a project that already holds notes, URLs, and images, it shall
  append `"\n\n---\n" + task.notes.strip()` onto `project.notes.rstrip()`, append only new
  URLs and images not already present (preserving existing order), leave `task.archived`
  unchanged, and return accurate counts in `MigrateResult`.
  - Threshold: exact match against `examples.json["migration"]["append_keep"]`.
  - *NC:* overwrite prior `project.notes`, duplicate existing URLs/images, or flip
    `task.archived`: RED. (TC-7809)
- **LLR-6104.3 — Unwanted behaviour (HLR-6104).** If `models.migrate_task_to_project_info(
  project, task, archive=False)` receives a task whose notes are whitespace-only and whose
  URLs and images are all blank or already on `project`, then it shall make no change and
  return `MigrateResult(False, 0, 0, False, False)`.
  - Threshold: exact `MigrateResult(False, 0, 0, False, False)` and unchanged project/task
    fields (`examples.json["migration"]["noop_keep"]`).
  - *NC:* append an empty `"---"` separator or return `changed=True`: RED. (TC-7810)
- **LLR-6105.1 — Unwanted behaviour (HLR-6105).** If the target board already has an
  `images/<project_id>` file or directory on disk when `boards.move_plan(src, dst, project_id,
  set(), set())` runs, then `boards._refusal` shall return
  `f"the target already holds images/{project_id}"`.
  - Threshold: exact refusal string on `move_plan(src, dst, pid, set(), set()).refusal`;
    `move_project` raises `OSError` and leaves both boards and existing target folder untouched.
  - *NC:* allow `move_plan` with `refusal is None` when `dst.image_dir(pid)` exists: RED.
    (TC-7811)
- **LLR-6105.2 — Event (HLR-6105).** When `boards.move_project` moves a project whose
  `src.image_dir(project_id)` is a real directory directly under `(src.path.parent / "images")
  .resolve()`, it shall rewrite absolute `project.images` paths inside `src.image_dir(pid)` to
  `dst.image_dir(pid)`, keep external paths and `https://` URLs verbatim, move the folder
  atomically to `dst.image_dir(pid)`, remove `src.image_dir(pid)`, and include
  `f"moved images/{project_id}"` in `steps`.
  - Threshold: moved bytes identical, `not src.image_dir(pid).exists()`, rewritten paths exist
    at `dst.image_dir(pid)`, external path and URL unchanged, `f"moved images/{pid}" in steps`.
  - *NC:* leave old absolute path on `dst` project, drop external URL, or fail to move folder:
    RED. (TC-7812)
- **LLR-6105.3 — Unwanted behaviour (HLR-6105).** If `src.image_dir(project_id)` is a symlink
  pointing to a directory outside `(src.path.parent / "images").resolve()`, then
  `boards.move_project` shall NOT copy or delete the symlink target and shall leave
  `project.images` references unchanged.
  - Threshold: external target file still exists on disk, `not dst.image_dir(pid).exists()`,
    `f"moved images/{pid}" not in steps`, and `project.images` entries unchanged.
  - *NC:* copy or delete the symlink target outside `images/`: RED. (TC-7813)

## Vertical slice (2 source files, ≤ 4 cap)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/models.py` | Append `notes`, `urls`, `images` to `Project` & `_PROJECT_KEYS`; total `Project.from_dict`; omit-when-empty `Board._to_dict` (pop stale `extra`); add `INFO_TASK_TITLE_RE`, `MigrateResult`, `project_has_info`, `find_info_tasks`, `migrate_task_to_project_info`. | `HLR-6101`–`HLR-6104`, `LLR-6101.1`–`LLR-6104.3` |
| 2 | `taskboard/boards.py` | Check `dst.image_dir(pid)` in `_refusal`; extend `move_project` image carry (`img_src` with symlink boundary, `proj.images` rewrite, atomic folder move, `steps`). | `HLR-6105`, `LLR-6105.1`–`LLR-6105.3` |

## Counts

- User stories: 1 (`US-6101`)
- High-level requirements: 5 (`HLR-6101`–`HLR-6105`)
- Low-level requirements: 13 (`LLR-6101.1`–`LLR-6105.3`)
- Total active requirements: 18 (0 withdrawn)
- Source files in slice: 2 (`taskboard/models.py`, `taskboard/boards.py`)
