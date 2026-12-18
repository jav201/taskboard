# E1 corrections — incG3 (batch 2026-12-17-batch-03)

Rulings from `.dev-flow/2026-12-17-batch-03/00-e1-rulings.md` applied to
`incG3/01-requirements.md` and `incG3/examples/` before the E2 graph.

## R-E1-1 — file ownership (no direct change to incG3's files)
- `people.py` and the people directory's `email` remain incG1's; the `E` row remains incG2's.
  incG3's slice stays within the 4-file budget: `views.py`, `app.py`, `keymap.py` (3 files).
- §1 Not in now names only `models.py`, `entries.py`, `modals.py`, `people.py` as other
  increments' files; `keymap.py` is named as gaining only the two `<`/`>` rows (R-E1-2).

## R-E1-2 — `<`/`>` stage move in incG3
- `keymap.py` added to the slice: unit 25 adds exactly `Key("less_than_sign", "<",
  "stage_move(-1)", "Stage−", views=("gantt",), group="task")` and
  `Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), group="task")`.
  Unit 26 adds `TaskboardApp.action_stage_move` (`app.py`).
- New requirement **LLR-5729.5 (Event)** under HLR-5729, with TC-6420: previous/next stage in
  the stages' start order; `>` from no stage goes to the first stage and `<` refuses; exact
  refusal messages at the ends and on a lens row of another board (batch 5's R-E3-2 wording);
  one undo entry; outcome through `_outcome` to the status line.
- Definitions: added *Stage order*; §1 Not in records that a stage select in the task editor
  goes to the backlog.
- HLR-5729 statement/validation updated to include the stage moves; LLR-5729.2 now allows
  exactly the two stage-move rows/bindings (and still no other key), and adds `<`/`>` to the
  Windows delivery list and palette fallbacks (`< Stage−`, `> Stage+`).
- §5 AT-5729 and threshold updated to cover LLR-5729.5; LLR-5727.2 threshold narrowed to "no
  new entry for `F`, `#`, `esc` or `E`" (the two stage-move rows are LLR-5729.2's).
- §9 Windows key delivery record: added the `<`/`>` rows (`less_than_sign`/`greater_than_sign`,
  Shift+`,` / Shift+`.` on latam), verified in the venv, and named the palette fallbacks.
- §6 slice and §7 counts updated: 26 slice units in 3 files, 35 LLR, 40 TC (TC-6381..TC-6420),
  44 total requirements (HLR + LLR).
- `examples/compute_examples.py` extended with `stage_move` (stage order, `t-pagos` moves,
  no-stage `t-carga`, end refusals `t-entrev`/`t-golive`, `# acme` foreign `t-mesa` refusal),
  re-run with a throwaway HOME; `examples/examples.json` now carries `stage_move`.

## R-E1-3 — interface amendments
- `Stage.closed` drives the overrun: Definitions now cite `stage.closed` as pinned I-G1-1,
  dropping "as proposed in §10" (LLR-5722.3, LLR-5727.4, LLR-5721.2).
- `Roadblock.entry`: Definitions gained *Roadblock entry* (entry `id`, `stage`, `text`,
  `stakeholders` read from `Roadblock.entry`; follow-up/resolution entries from
  `project_entries` by `parent`; the five derived fields stay) — LLR-5724.1/.2, LLR-5726.1–.3,
  LLR-5723.1/.3.
- `models.task_stage(project, task)` signature used in Definitions and the §6 slice note
  (LLR-5721.3, LLR-5729.5).

## R-E1-4 — accepted answers
- Removed the answered questions G3 Q1–Q8 from `## 10. Questions for the conductor` (Q1/Q2 by
  R-E1-3, Q3–Q8 by R-E1-4); left the unanswered Q9–Q11, renumbered 1–3.
- Recorded the accepted Q5 accessor (`TaskboardApp.stage_sel`, read by incG2's strip target;
  `selected_task_id` only on task rows) in the §6 slice note (LLR-5729.1, LLR-5727.2).
- Q3/Q4/Q6/Q7/Q8 were already written into Definitions, LLR-5722.1/.2, LLR-5724.4,
  LLR-5728.3 and LLR-5724.1/LLR-5726.1; no wording change beyond dropping the questions and
  keeping the pinned statements.
