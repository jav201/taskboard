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
