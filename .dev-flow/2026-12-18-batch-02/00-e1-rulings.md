# E1 rulings — batch 2026-12-18-batch-02 (conductor, 2026-12-18)

The authors' proposed rulings are accepted as written unless a ruling below changes them:
- `incR0/e1-notes.md`, R-E1-R0-1..10;
- `incR1/e1-notes.md`, R-E1-R1-1..14;
- `incR2/e1-notes.md`, R-E1-R2-1..16.

## Owner answers (AskUserQuestion, 2026-12-18)

- **R-OWN-9-1, one palette on `ctrl+p` (answers Q-R0-1 and Q-R0-2).** The owner chose «Sí, una sola
  paleta en ctrl+p».
  - `ctrl+p` lists every app command, searchable in English and Spanish, and Textual's own
    commands after them, from any view.
  - A command chosen where it does not apply says where it works.
  - `? ?` opens the same palette.
  - Textual's `Keys` panel stays.
- **R-OWN-9-2, working days everywhere (answers Q-R2-1).** The owner chose «Hábiles en ambos».
  - The tray's counts of days without follow-up change from calendar days to working days, on the
    board's calendar, written `wd`. The postmortem and the Plan already count working days.
  - This amends batch 8's P0 canon rows that count days. R0b owns the change in `tray.py`.

## Conductor rulings

- **R-E1-B9-1, R0 is split** (6 source files once R-OWN-9-2 lands; the cap is 4).
  - **R0a, palette and legends** (HLR-5901..5906):
    - `keymap.py`, `app.py` (the `SeatCommands` provider and the palette gate), `modals.py`;
    - Q-R0-3's Spanish search words: `avisos`, `bandeja`, `plan`, `nuevo proyecto`, `postmortem`
      and the Spanish names of each view. The R0a corrector lists them in the requirement.
  - **R0b, the 80×24 flaws and the tray's working days** (HLR-5907..5909, plus new rows for
    R-OWN-9-2):
    - `views.py` (`_stage_cells`), `plan_view.py` (`plan_widths`), `modals.py` (the help's stacked
      columns), `tray.py`;
    - the Plan's lone `╴` under a one-cell stage (R0's e1-notes §5) is folded in.
  - New R0b ids continue at HLR-5960. R3 starts at HLR-5970 / TC-7400.
- **R-E1-B9-2, R1 stays at 82 requirements**, two over the bound, as P0 and P1 were in batch 8.
  - I-R1-1 is accepted: `boards.py` replaces `entries.py`, so a move between boards is recorded.
  - R1's files are `history.py`, `models.py`, `app.py`, `boards.py`.
- **R-E1-B9-3, project start and due changes are logged (Q-R1-1).** The postmortem round shows
  "the project's due 2× (+8 wd)" as a date slip, so R1 records a project's own start and due
  changes as R1 kinds.
- **R-E1-B9-4, the log stops at its cap (Q-R1-2).** At 32 MiB, about 9.5 years at 100 changes per
  working day, the log stops and says so once. It does not rotate, because rotating would drop the
  oldest records a postmortem needs. If a real board ever comes near the cap, this comes back to
  the owner.
- **R-E1-B9-5, R2's interface proposals.**
  - **I-R2-1:** accepted. R2 reads R1's kinds as R1 has them now.
  - **I-R2-2:** accepted. R1 adds a `status` kind for project status changes; R1 owns it.
  - **I-R2-3:** accepted, and pinned in `interfaces.md`.
  - **I-R2-4:** accepted.
  - **I-R2-5:** accepted. `plan.stage_days` becomes public; R2 owns the edit in `plan.py`, which
    puts R2 at 2 files.
- **R-E1-B9-6, the FLOW view keeps its 0.5 median and its calendar days.** It is a different view,
  outside this batch. Its conflict with the working-day rule is logged for a later batch: B9-1.
- **R3 waits** for the owner's verdict on `prototypes/postmortem/round.html`.

## Interfaces

- `interfaces.md` is amended to match:
  - I-R0-1: the palette is generated from `KEYMAP`, so R3 only adds a seat row.
  - I-R0-2: R0b owns `plan_view.py`.
  - I-R0-3: R0a owns its rows in `app.py` and in the README.
  - I-R1-1..5.
  - I-R2-1..5.

## R3 (`incR3/`, written after the owner's postmortem verdict)

- **R-E1-B9-7, R3 is split** (109 requirements, 6 files). This follows the author's R-E1-R3-1.
  - **R3a, the view** (HLR-5970..5983, 83 requirements, accepted at 3 over the bound):
    `postmortem_view.py` (new), `app.py`, `keymap.py`, `modals.py` (the `r` on the `P` list),
    plus the README row.
  - **R3b, the H section and the «Closed projects» table** (HLR-5984..5988, 26 requirements):
    `report_html.py`, `report_workspace.py`. The page law (LLR-3102.1) keeps board text out of the
    shell.
  - The corrector creates `incR3a/` and `incR3b/` with the ids kept.
- **R-E1-B9-8, the author's deviations from the round are accepted.** The review page lists each
  one.
  - `r` acts in the kanban and the gantt, plus the `P` list (R-E1-R3-2).
  - `H` on the postmortem writes the project's workspace report, and the key line gains `o Open it`
    (R-E1-R3-3).
  - There are seven tab stops, because BY OWNER is its own stop (R-E1-R3-4).
  - The accent colour stays reserved for today's marks, so the `+` marks, the lead-time row and
    `✓ r` are not teal (R-E1-R3-5).
  - Long lists in the view stop at 50 rows with «… n more — H writes them all» (R-E1-R3-8).
  - The re-baselines are named exactly (R-E1-R3-6):
    - the seat-length count goes from 76 to 77 in TC-6646, `test_quick_add.py:1620` and
      `test_stage_gantt_keys.py:485`;
    - `TOP_KEYS` in TC-3101 gains `postmortem`.
  - The author's own R-E1-R3-9..15 are accepted.
- **R-E1-B9-9, the unforeseen tasks (Q-R3-1).** R2 counts tasks added after the project's start, the
  rule its E4 is building now. The section is titled «ADDED AFTER THE START» (R-E1-R3-7), so the
  title states what the number counts.
  - At the batch end the owner is asked whether the count should start when the plan was kept
    instead, as the round's title said. That would be a small R2 change, made only if he wants it.
- **Interfaces:**
  - I-R3-1 (the field list R3 reads), I-R3-2 (the shared-file rows) and I-R3-3 (`extract` gets a
    `postmortem` top key) are accepted.
  - I-R3-4 (a shared pass for many closed projects) is declined, with a bound of 0.25 s per closed
    project.
