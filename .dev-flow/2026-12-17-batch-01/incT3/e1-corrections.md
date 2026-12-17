# E1 corrections — incT3 (batch 2026-12-17-batch-01)

Rulings from `../00-e1-rulings.md` applied to `01-requirements.md` and
`examples/compute_examples.py` → `examples/examples.json` (recomputed with a throwaway HOME via
`/home/javierg/github/taskboard/.venv/bin/python`). No computed value was typed by hand.

- **R-E1-4 (Changed Q1 — phases).**
  - *Merged phases* definition updated; **LLR-5623.1** rewritten: the open board's phases in
    order, each other board's last phase maps to the open board's last phase, every other phase
    name joins by exact name and unknown names insert immediately before the open board's last
    phase in composition order, and a task in another board's last phase takes the open board's
    last phase.
  - **LLR-5622.4** adjusted to that task phase mapping; threshold gains the `Shipped` board case
    (4/4). **HLR-5623** statement/negative control and **AT-5623** updated (`Idea` absent is the
    NC now; `Shipped` maps to `Done`).
  - `compute_examples.py`: `compose` and `merge_phases` implement last-phase mapping; new
    computed `phase_merge.task_phases` (`ship:t-shipped` → `Done`, `ship:t-doing` → `Doing`) and
    `phase_merge.lens_phases`; `examples.json` recomputed with the `Shipped` last-phase fixture.
  - Slice unit 5 (`compose`) wording now includes the last-phase mapping (requirements
    LLR-5622.1–.4, LLR-5623.1, LLR-5628.2).
- **R-E1-5 (Changed Q4 — where the lens lives).**
  - Scope, *Lens* definition, **HLR-5628** statement, **LLR-5628.2** (kanban/gantt switch only),
    **LLR-5628.3** (kanban↔gantt keep the lens; home `B`+`esc` returns; views 1, 2, 5–0 leave
    it first and draw the open board; setup never stages phases/settings on a composed board),
    and **AT-5628** updated.
  - Slice: new unit **16a** `TaskboardApp.action_view` for LLR-5628.3; count becomes 39 slice
    units, still 4 source files.
- **R-E1-6 (Changed Q8 — `clip(title, 40)`).**
  - *Refusal message (exact)* definition changed to `clip(selected task's title, 40)` with markup
    off; **LLR-5624.1** and **AT-5624** updated (threshold 18/18, 16/16 on base).
  - `compute_examples.py`: `refusal()` now uses `views.clip(title, 40)`; new computed
    `refusal.long_title` and `refusal.clipped_text`; `examples.json` recomputed.
- **R-E1-7 (Pinned — label tuple).**
  - *Lens labels* definition pinned to the tuple `(<word> · <B> board(s) · <P> project(s)`,
    `"lens"`), with `"lens"` never a board colour; **LLR-5623.2** (uses
    `lenses.*.label_colour`), **HLR-5623**, **AT-5623** and the amended canon row
    **HLR-2203 / LLR-2203.1** updated to the tuple.
- **R-E1-8 (Pinned — `LensBoard.path`, delegation, new requirement).**
  - *Lens* definition and Scope now state `LensBoard.path` is the open board's path and
    `save`, `save_atomic`, `_serialized` delegate to the open board.
  - **HLR-5625** statement and NC extended; **LLR-5625.2** extended with the path/delegation;
    new **LLR-5625.3** (State, threshold 3/3, NC `_serialized` serialising the lens, TC-6017)
    added under HLR-5625; **AT-5625** covers LLR-5625.3.
  - Slice unit 4 (`LensBoard`) now records path/delegation and own-row list mutations; counts
    become **37 LLR** and **37 TC (TC-5981..6017)** (header id range updated too).
- **R-E1-9 (Accepted Q2, Q3, Q5, Q6, Q7, Q9–Q12)** — encoded as previously drafted; no text
  change needed beyond removing the questions.
- **R-E1-12 (Windows evidence)** — §9 records the Windows CI job and the owner's manual
  checklist as the evidence and that a failed key keeps its letter fallback.
- **Questions for the conductor** — all 12 answered questions deleted; section now states none
  remain.
- **Example consistency fix** — `compute_examples.py` computed `unreadable` as
  `Comercial: file unreadable` (was `Operación`), matching LLR-5629.2's threshold; recomputed
  in `examples.json`.
