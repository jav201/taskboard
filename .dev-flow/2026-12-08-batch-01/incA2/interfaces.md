# incA2 — shared interfaces (pinned by the conductor before E2; an agent proposes changes here, never alone)

| id | owner group | interface | contract |
|---|---|---|---|
| I-1 | models | `project_end(board: Board, project_id: str, moved: dict[str, tuple[date \| None, date \| None]] \| None = None) -> date \| None` | pure; latest readable due among the project's open tasks (not in the last phase, not archived), milestones included; start-only tasks excluded; `moved` maps task id → (start, due) `date` objects, the shape `Plan.moved` already holds, overriding stored dates (the after-view of a plan); `None` when no open task has a readable due (LLR-5011.1–.5, LLR-5015.1) |
| I-2 | models | `Plan.project_end_before: date \| None`, `Plan.project_end_after: date \| None` | new dataclass fields with default `None`; set by `plan_move` for the moved task's project via I-1 (after-view from the plan's planned dates); never derived from `project_over` (LLR-5015.1) |
| I-3 | views | `plan_finish_text(end: date \| None, due: date \| None) -> str` | pure; `''` when `end` is None; else `ends <Mon> <D>` + gap clause: ` · <N>d spare` / ` · ▲<N>d over` / ` · on the due` / ` · no due` (calendar days, R-A2-6); shared by the gantt field, the kanban band and the chain-map band (LLR-5012.2/.4/.5, LLR-5014.1/.2) |
| I-4 | models (owner) ← app (caller) | `models._md(d) -> str` (`models.py:2332`, shipped) gives the toast's `<Mon> <D>`; the toast segment is `ends <before> → <after>` with `<Mon> <D>` or `no due` (LLR-5015.3) | amended at E2 (R-E2-2): the toast needs the date form only, not `plan_finish_text`'s gap clause; no app → views helper import |

Owner groups: **models** = `taskboard/models.py` (I-1, I-2); **views** = `taskboard/views.py` (I-3, the field placement, the `┤` cap, bands, legend); **app** = `taskboard/app.py` (`_cascade_toast`). Three source files, under the 4-file cap.
