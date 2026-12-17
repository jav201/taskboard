# Commission — batch 2026-12-17-batch-03 (variant A, batch 7: project stages and the entry log)

**Status: approved by the owner on 2026-12-17.**
- The increments, «Aprobado así»: G1 → G2 → G3 → G4.
- Batch 8 (the Plan) comes after this batch. Batch 9 (postmortem metrics and the every-action log)
  comes after that.
- His answers:
  - a roadblock with no owner is accepted and marked «sin responsable»;
  - the Plan's sizes come from finished stages (batch 8);
  - the design runs in parallel while batches 5 and 6 close.

## Sources

- **Brief, with the owner's words verbatim:** `prototypes/stages/BRIEF.md`.
- **The prototype round:** `prototypes/stages/round.html` and its shots.
  - The modules are `prototypes/stages/common.py` and `v_a_log.py`, throwaway and untracked.
  - The verdict is in `prototypes/stages/verdict-2026-12-17.json`:
    - **variant A**, the log under the gantt;
    - the entry line on `E` as shown, **with cues and blanks allowed**. The owner: «con queues para
      poder llenarla o dejar espacios sin llenar (no siempre se tiene toda la información)»;
    - follow-up **in the view and as a notice at start**;
    - **the whole stage red** while a roadblock is open;
    - build together with the Plan (sequenced as batch 8);
    - new, from the owner: «En el report (binding R) valdría la pena tener keys para mostrar y
      ocultar los entries».
- **PLAN-A:** the sections added on 2026-12-17.

## The prototype's design, as the owner saw it (the starting point, not yet requirements)

- **Storage:** stages and entries live in the project in its board file (`project.extra`). A
  task's stage is `task.extra["stage"]`. E1 decides between a field and `extra`, as incT1 did for
  tags.
- **The entry line on `E`:** `[kind:] text [@owner] [+stakeholder] [next <day>] [<day>]`.
  - The kinds are `b:` (roadblock), `n:` (note), `t:` (task) and `r:` (resolved). The first letter
    is enough, and the Spanish words also work. No kind means a note.
  - A roadblock with no `@owner` is ACCEPTED and marked «sin responsable». This replaces the
    prototype's refusal.
  - With no `next`, the follow-up defaults to 2 working days.
  - With a roadblock selected, `n:` is its follow-up and `r:` resolves it.
  - On a task, a trailing date word is its due.
  - An entry lands on the selected stage, task or entry's stage, dated today.
  - **Cues:** the empty line shows what each field takes, and any field may stay blank.
- **"No follow-up":** the follow-up date has passed and nothing was written since. The view shows
  `NO FOLLOW-UP · Nd` in reverse rose, the header counts it, and a notice at start lists them
  across every board. Only the `@owner` answers for a roadblock.
- **Stage colour:**
  - rose while any roadblock is open;
  - grey when done;
  - the project's hue otherwise;
  - an amber dashed overrun when a stage closes after its plan.
- **Stakeholder:** `+handle` attaches a person from the people directory, which gains an `email`
  field. Nothing is ever sent.
- **Keys:** `E` for an entry (free today), `#` for the scope (batch 5's lens), `F` for one
  project.

## Branch and base

- **Branch:** `feat/ux-a-batch7-stages`, opened at batch 6's head.
- It will be rebased on `integ/batch5-batch6` once that merge is committed. It needs the lens
  (batch 5), the one-line strip and the status line (batch 6).
- **E1–E3 snapshots** hold batch 6's tree, plus batch 5's `taskboard/` as a read-only reference in
  `ref-batch5/`.

## Stories

- **US-5701.** As the owner, I give each project its stages (name, start, end, state) and place
  each task in a stage, so the plan's time ranges are visible apart from the kanban's phase
  columns.
- **US-5702.** As the owner, I log what happens to a stage as dated entries on one line (`E`), and
  any field may stay blank:
  - a roadblock with an owner and a next follow-up date;
  - a note;
  - a task;
  - a follow-up or a resolution.

  I can attach a stakeholder (a person with email). Nothing that happens on a project is lost.
- **US-5703.** As the owner, I read the gantt with its stages and, under it, on the same axis, the
  log, the open roadblocks with their follow-up, and what is ahead, with today as the pivot. The
  scope is one project, a tag (`#`) or every board. I see when problems started and whether anyone
  follows them up.
- **US-5704.** As the owner, I am told at start which roadblocks have no follow-up. In the
  presentation (`R`) I show or hide the entries, and its HTML follows, so I can present with or
  without the log.

## Increments (approved order)

| inc | story | what | source files (≤ 4, E1 confirms) |
|---|---|---|---|
| incG1 | US-5701 | **Stages in the model.** Stored shape, the one reader, hostile input; each task's stage; a simple stage editor in the project form (add, rename, dates, state) until the Plan; deleting a stage moves its tasks to no stage. | `models.py`, `modals.py`, `app.py` |
| incG2 | US-5702 | **The entry log.** Entry shapes, the `E` line with cues and blanks, kinds, owner and follow-up («sin responsable»), stakeholders (`+handle`; the people directory gains `email`), follow-up and resolve on a selected roadblock, undo. | new `entries.py` (or `models.py`), `strip.py`, `app.py`, `people.py` |
| incG3 | US-5703 | **The gantt with stages and the log band (variant A).** Stage rows with their tasks, the stage colour rule, the LOG band on the same axis, OPEN ROADBLOCKS, the AHEAD line, the THREAD of the selected roadblock; scope per project, lens, all; widths 196 / 194 / 118 / 80. | `views.py`, `app.py` |
| incG4 | US-5704 | **Follow-up at start and the presentation.** The "no follow-up" notice at start (every board); keys in `R` to show or hide the entries; the HTML export follows. | `app.py`, `views.py`, the presentation-export module |

## Rules every increment carries

- **Windows first.**
  - Every key is checked for delivery on Windows Terminal (`E`, and `R`'s new keys), with a letter
    fallback.
  - `PermissionError` on save follows batch 6's R-E5-1 pattern: rollback, the undo stack
    unchanged, a warning.
  - Typed text handles CRLF and IME paste.
- **Hostile input.** The stored stages and entries, the registry, other boards, typed text.
- **Segmented tests (the owner's rule).** Only the touched suites and the law guards run. The
  full battery runs once, when this batch and its neighbours are done.

## Interfaces

See `interfaces.md`.
