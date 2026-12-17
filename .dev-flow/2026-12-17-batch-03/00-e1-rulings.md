# E1 rulings — batch 2026-12-17-batch-03 (conductor, Opus 5.5)

The drafts come from MiniMax-M4, run through Hermes with one disposable snapshot per increment, in
parallel:

| inc | requirements |
|---|---|
| G1 | 48 |
| G2 | 45 |
| G3 | 43 |
| G4 | 44 |

## R-E1-1. File ownership moved: the people directory's email goes to incG1 (G2 Q1, Q2)

- **incG1** owns `people.py` and the `@` people form's email field. Its files are `models.py`,
  `modals.py`, `app.py` and `people.py`.
- **incG2** owns the `E` row in `keymap.py`. Its files are `entries.py`, `strip.py`, `app.py` and
  `keymap.py`.
- Every increment stays within 4 source files.
- The email is stored, shown and never sent. Hostile values get `If` requirements: control
  characters, length, a shape that is not an address. An address that does not parse is kept as
  text and shown as given.

## R-E1-2. An existing task can enter a stage (G1 Q4)

- Without this, the owner's existing tasks would never sit in a stage. It is **added to incG3**,
  whose files are `views.py`, `app.py` and `keymap.py`.
- `<` and `>` move the selected task to the previous or next stage of its project, in the order
  of the stages' starts.
  - From no stage, `>` puts the task in the first stage and `<` refuses.
  - At the ends, the key refuses with an exact message.
  - Each move takes one undo entry, and its outcome goes to the status line through `_outcome`.
  - Both keys are refused in a lens on another board's row, as R-E3-2 of batch 5 refuses edits.
- Record delivery on Windows Terminal: `less_than_sign` and `greater_than_sign`, shift plus the
  key on latam. The fallback is to be named.
- A stage select in the task editor goes to the backlog.

## R-E1-3. Interface amendments (G3 Q1, Q2; G4 Q1; G1 Q2)

- **I-G1-1:**
  - `Stage` gains `closed: str | None`, the ISO day the stage was set done (None otherwise).
    incG1's editor writes it when the state becomes `done` and clears it when the state leaves
    `done`.
  - `task_stage(project, task)` takes the project.
- **I-G2-1:** `Roadblock` gains `entry: Entry` (the roadblock entry: id, stage, text, owner,
  stakeholders). The five derived fields stay. Follow-up and resolution entries are read by
  `parent`.

## R-E1-4. Accepted as proposed

| inc | questions accepted |
|---|---|
| G1 | Q1 (fields), Q3 (stage editor), Q5 (bounds), Q6 (keys on the label), Q7 (title `Project`), Q8 (team.json) |
| G2 | Q3, Q4 (blank text only for `r:`), Q5 (unknown or ambiguous names refused in place), Q6, Q7 |
| G3 | Q3, Q4, Q5, Q6 (responsive columns), Q7 (never drop a section; the viewport scrolls), Q8 |
| G4 | Q2 to Q9 (notice caps and clip; entries shown by default, `e`/`E` toggle in `R`; the LOG block in the presentation; deck entries in `report_deck.py` only; scope as drafted) |

- **G2 Q5:** the refusal also says how to add the person: `… — add them in People (@)`.

## Test scope (the owner's rule)

Segmented. The full battery runs once, when this batch is done.
