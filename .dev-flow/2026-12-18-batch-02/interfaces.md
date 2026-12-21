# Interfaces — batch 2026-12-18-batch-02 (pinned by the conductor at E0)

E1/E2 may refine names. A change to a shape is a proposal to the conductor, never made by one
group alone.

## R1 → R2: the history records (`taskboard/history.py`, owned by R1)

- One JSON object per line in `history.jsonl`, the existing file:
  `{"at": <ISO datetime>, "kind": <str>, ...}`.
- Today's phase-move records stay readable as they are.
- R1 defines each new `kind`, with its exact fields. Every record carries:
  - the ids it touches: `project`, and `task`/`stage`/`entry` where they apply;
  - for a change, `from` and `to`.
- `history.read(board_path) -> (records, skipped)` stays the reader. A damaged line is skipped and
  counted.

## R2 → R3: `taskboard/postmortem.py` (new, owned by R2; pure: no I/O, no app, no clock read)

- `compile_postmortem(board, records, project_id, cal, today) -> Postmortem` builds the
  compilation of one project, closed or not, from the board in memory, its history records and
  its calendar.
- `Postmortem` holds:
  - the stages planned against actual;
  - the roadblocks, with their owners;
  - the entries by kind over time;
  - the unforeseen tasks;
  - the date slips;
  - the phase lead times.
- Each section says when its data is missing, for example a project whose history began before
  R1.

## Shared files (one owner per edit)

| File | R0 | R1 | R3 |
|---|---|---|---|
| app.py | palette provider, legend rows | the recording calls at each action | postmortem key and screen push |
| keymap.py | the audit's fixes | — | the postmortem key |
| views.py | lone `┫`, `deadli…` | — | — |
| modals.py | the help's Legend column | — | — |
| models.py / entries.py | — | recording hooks | — |

## Amended at E1 (`00-e1-rulings.md`)

- **R0 is split into R0a and R0b** (R-E1-B9-1).
  - R0a owns `keymap.py`, `app.py` (the palette provider and gate, the legend rows), `modals.py`
    (the palette) and its README rows.
  - R0b owns `views.py` (`_stage_cells`), `plan_view.py` (`plan_widths`), `modals.py` (the help's
    stacked columns) and `tray.py` (working days, R-OWN-9-2).
  - The palette is generated from `KEYMAP` (I-R0-1), so R3 adds only a seat row.
- **R1** owns `history.py`, `models.py`, `app.py` and `boards.py`, which replaces `entries.py`
  (I-R1-1).
  - `read(board_path, every_kind=False)` is unchanged for existing callers (I-R1-2).
  - The record table is in `incR1/01-requirements.md` (I-R1-3): `undo: true` marks an undo's
    records, and the first `kind` line marks the start of R1 data (I-R1-4).
  - A `status` kind records project status changes (I-R2-2).
  - Project start and due changes are recorded too (R-E1-B9-3).
- **R2** owns `postmortem.py` (new) and `plan.py` (`stage_days` becomes public, I-R2-5).
  - `compile_postmortem` returns the shape `incR2/01-requirements.md` pins (I-R2-3).
  - `records=None` means the history could not be read (I-R2-4).
- **R-E3-B9-10:**
  - Phase-move lines (`kind`-less, legacy and new) never carry `project`.
  - R2 reconstructs a task's project on a given day from R1's reassignment records.
  - R1's every-kind output shapes are pinned in `incR1/01-requirements.md` §1 and in
    `examples.json` `reader_shapes.by_name` (14 kinds).
