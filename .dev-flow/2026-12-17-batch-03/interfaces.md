# Shared interfaces — batch 2026-12-17-batch-03 (pinned by the conductor before E1)

An increment may PROPOSE a change in its E1/E2 output; it never changes an interface alone.

## I-G1-1 · stages (incG1; read by incG2, incG3, incG4)
- `models.project_stages(project) -> tuple[Stage, ...]`, the only reader. It is total on any stored
  value.
- `Stage(id: str, name: str, start: str | None, end: str | None, state: str)`:
  - `state` is one of `planned`, `active`, `done`;
  - "blocked" is derived from open roadblocks (incG2/incG3), never stored.
- `models.task_stage(project, task) -> str | None` (as amended by R-E1-3: `project` first) returns
  a task's stage id, read from the `Task.stage` field (R-E3-2). It is None when the task has no
  stage or (when `project` is not None) the id names no stage of `project`.

## I-G2-1 · entries (incG2; read by incG3, incG4)
- `entries.project_entries(project) -> tuple[Entry, ...]`, the only reader, total.
- `Entry`:
  - `id: str`;
  - `stage: str | None`;
  - `kind: str` — `roadblock` | `note` | `task` | `followup` | `resolved`;
  - `at: str` (ISO date);
  - `text: str`;
  - `owner: str | None` (people handle; None = «sin responsable»);
  - `next: str | None` (follow-up date);
  - `stakeholders: tuple[str, ...]`;
  - `parent: str | None` (the roadblock that a `followup` or `resolved` entry belongs to);
  - `task_id: str | None` (for `task`).
- `entries.open_roadblocks(project, today) -> tuple[Roadblock, ...]` with:
  - `opened: str` (ISO date `YYYY-MM-DD`);
  - `last_note: str` (ISO date);
  - `next: str | None` (ISO date);
  - `owner`;
  - `silent_days: int | None` — days since a passed follow-up date with nothing written since;
    None while it is followed.
- `entries.stage_blocked(project, stage_id, today) -> bool`.

## I-G2-2 · the strip (from batch 6, I-S1-1)
- incG2 adds an entry kind to batch 6's one strip widget. Its `echo_entry(board, selection, text,
  today) -> Echo` is pure.
- The strip shares `clean_line` and `STRIP_MAX_CHARS`.
- Outcomes go through batch 6's one outcome seat (`_outcome` → the status line).

## I-G3-1 · drawing (incG3, incG4)
- `views` reads I-G1-1 and I-G2-1 only.
- Scope comes from the app's view state: the open board, the batch-5 lens (`lens.origin`) or one
  focused project.

## Amendments after E1 (00-e1-rulings.md)
- I-G1-1 + R-E1-3: `Stage(id, name, start, end, state, closed)`; `task_stage(project, task)`.
- I-G2-1 + R-E1-3: `Roadblock(entry, opened, last_note, next, owner, silent_days)`.
- R-E1-1: the people directory's `email` belongs to incG1 (`people.py` + the `@` form).
- R-E1-2: `<`/`>` (stage move) belong to incG3 (`keymap.py` + `app.py`).
- R-E3-2: a task's stage is the `Task.stage` field (legacy `extra["stage"]` read only when absent).
- R-E3-1 (E3-G2-7): `Roadblock.opened` and `last_note` are ISO date strings and `next` an ISO date
  string or None, as `Stage.start`/`end` and `Entry.at` are.
- R-E3-3: `TaskboardApp.stage_sel` ∈ {`("stage", pid, sid)`, `("task", tid)`, `("entry", pid, eid)`,
  None}; set by incG3 from `views.stage_gantt(...)`'s row map; read by incG2.
