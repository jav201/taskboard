# Interfaces — batch 2026-12-18-batch-01 (pinned by the conductor at E0)

> **Amended at E1:** `00-e1-rulings.md` §Interfaces overrides the shapes below. It covers:
> - `ribbon.py` instead of `strip.py` for the counter;
> - `Target` with a project id;
> - `live_groups`/`panel_lines`;
> - `Step.task_lines`;
> - `PlanText.deadline_line`;
> - `finished_stages` taking triples;
> - `busy_solo(board, project_id, today)`;
> - `Row.behind`;
> - `plan_records(schedule, project_id, phase) -> (list[dict], list[Task])`;
> - the Plan screen yielding `Ribbon` + `StatusLine`;
> - the app.py function owners.

E1/E2 may refine the names. A change to a shape below is a proposal to the conductor, never made
by one group alone.

## P1 → P2: `taskboard/plan.py` (new; owned by P1; pure, with no I/O, no app, no clock read)

- `read_plan(text: str, today: date) -> PlanText`
  - `PlanText.steps: tuple[Step, ...]`
  - `PlanText.deadline: date | None`
  - `PlanText.problems: tuple[(line_no, message), ...]`
  - `Step` holds:
    - `name: str` (cleaned, as `clean_stage_name`);
    - `line_no: int`;
    - `size: int | None` (working days; `2w` = 10);
    - `solo: bool`;
    - `alongside: bool`;
    - `tasks: tuple[str, ...]`.
- `Finished(project: str, stage: str, board: str, days: int)` is a finished stage's real working
  days, start to close. It comes from `finished_stages(boards: Iterable[(board_name, Board)], cal)`;
  the caller passes readable boards only.
- `size_of(step: Step, finished: Sequence[Finished], board_name: str) -> Size`
  - `Size.days: int`
  - `Size.estimated: bool` (True means `~`)
  - `Size.rung: "typed" | "similar" | "board" | "default"`
  - `Size.basis: tuple[Finished, ...]` (the stages the median came from)
- `schedule(steps, sizes, busy_solo: Sequence[(date, date)], cal: Calendar, today: date,
  deadline: date | None) -> Schedule`
  - `Schedule.rows: tuple[Row, ...]`
  - `Row` holds `step`, `size`, `start: date`, `end: date` and `wait: int`. `wait` is the working
    days a solo stage waited for its slot.
  - `Schedule.fits: bool | None` (None when there is no deadline)
  - `Schedule.latest_start: date | None`
  - `Schedule.short: int` (working days missing, 0 when it fits)
- `plan_records(schedule, project_id) -> (list[Stage], list[Task])` builds the stages and tasks
  `ctrl+s` will add. P2 inserts them with one undo.
- `Stage.solo: bool = False` (models.py, owned by P1) is stored in the board file and kept by the
  stage loader. An unknown or non-boolean value reads as False.

## P0: `taskboard/tray.py` (new; owned by P0)

- `Notice(at: datetime, text: str, severity: "information" | "warning" | "error",
  target: Target | None)`, where `Target = (board_path: str, kind: "task" | "stage" | "entry",
  id: str)`.
- `Tray` keeps the session's notices:
  - `record(notice)`;
  - `unseen() -> int`;
  - `mark_seen()`;
  - `rows(followups, today) -> list[TrayRow]`, with groups in this order: no follow-up (recomputed
    from the data, never dismissable), follow-up due today, then the rest, newest first.
- `TaskboardApp.notify(...)` (app.py, owned by P0) is overridden. It records into the tray and shows
  the one-line toast on the clock row. Every existing `notify` call site keeps its call unchanged:
  191 sites in app.py and modals.py.
- The status-line counter (strip.py, owned by P0) reads `▲ N without follow-up · M new  y notices`.
  It takes no row, and each part is dropped when its count is 0.

## Shared files (one owner per edit)

| File | P0 owns | P1 owns | P2 owns |
|---|---|---|---|
| app.py | `notify` override, `y` binding action, tray panel mount, start-notice fold | — | `p`/`Q` actions, Plan screen push, keep + undo |
| keymap.py | `y` row | — | `p` → Plan, `Q` → New project |
| models.py | — | `Stage.solo` | — |
| views.py | — | — | shared gantt bar drawing reused by the Plan |
| README.md | the `y` key | — | `p` and `Q` |

## Amended at E3 (`00-e3-rulings.md`, P0's `e3-corrections.md`)

- **I-P0-3 (amended):** the Plan screen yields `Ribbon` + P0's `StatusRow`, which holds
  `#statusline` + `Counter#counter`. On the Plan the `y` key is typed text, so the counter there
  drops the `y notices` hint. The toast seat on the Plan is its `Ribbon`'s clock row.
- **I-P1-7 (new, owned by P1):** `with_size(line, days | None) -> str` and
  `with_solo(line, on: bool) -> str`. P2's alt chords call them (R-E3-B8-5).
- **P0's size:** 81 requirements, one past the bound. There is no split: the ruling is accepted,
  and the P0a/P0b boundary in `incP0/e1-notes.md` stays available.
- **I-P1-3 (amended at E3):** `finished_stages(boards: Iterable[(key, name, Board, Calendar)])`.
- **I-P1-8 (new):** `Finished` gains `board_key` and `words`; `size_of(step, finished, board_key)`.
  The rest of the list is in `incP1/e3-corrections.md` "For P2/P3" (a)–(n).
- **P1's size:** 81 requirements, one past the bound. There is no split: the ruling is accepted,
  and the `models.py` group (HLR-5828) stays available as the boundary.
