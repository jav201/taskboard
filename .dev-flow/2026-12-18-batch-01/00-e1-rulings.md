# E1 rulings — batch 2026-12-18-batch-01 (conductor, 2026-12-18)

The authors' proposed rulings are accepted as written unless a ruling below changes them:
- `incP0/e1-notes.md`, R-E1-P0-1..13;
- `incP1/e1-notes.md`, R-E1-P1-1..14;
- `incP2/e1-notes.md`, R-E1-P2-1..13.

## Owner answers (AskUserQuestion, 2026-12-18)

- **R-OWN-8-1, «Fase 2».** The owner chose «Como en la ronda + escape ~».
  - The last number on a step line is its size, as in the round: `Lanzamiento 2` is 2 working days.
  - To keep a number in the name, the line ends in `~` (size from history, `Fase 2 ~`) or in an
    explicit size (`Fase 2 5d`).
  - Owner: P1. The grammar gains the trailing `~`, which means "estimate from history". The
    "how to write it" block of P2 shows it.
- **R-OWN-8-2, deadline to the project's due date.** The owner chose «Solo si el proyecto no
  tiene».
  - On `ctrl+s` with a deadline, the project's due date is set to the deadline only when the
    project has none.
  - If it has one, the date is left as it is, and the keep outcome line says so.
  - The undo restores the empty due date.
  - Owner: P2. This answers Q-P2-1, against the author's proposal of no.
- **R-OWN-8-3, quit with a waiting draft.** The owner chose «Sí, solo si hay borrador».
  - While at least one Plan draft waits, `q` asks: `A plan draft waits for <project> — quit
    anyway?`, with the count when there are several.
  - With no draft, quit behaves as today.
  - Owner: P2. This answers Q-P2-2. Caps Lock swaps `q` and `Q`, which is the reason.

## Conductor rulings on the open questions that code and the verdict answer

- **R-E1-B8-1, outcomes do not count as new (P0 Q1).** Status-line outcomes go into the tray but
  do not raise the counter's `new`. Only notices raised through `notify` do. Reason: an outcome
  is the answer to the owner's own action and is already on the status line, and counting it
  would make the counter noise. This follows the author's proposal.
- **R-E1-B8-2, the one-line toast may cover the date, week and cities (P0 Q2).** At 120 and 80
  columns the toast may cover the date, week and city clocks for its 6 s, never the time. Reason:
  the round's decisions list showed it at 80 columns, and the owner approved «una línea en la fila
  del reloj».
- **R-E1-B8-3, `alt+7`–`alt+9` dropped (R-E1-P2).** Windows Terminal delivers them as characters.
  The key line reads `alt+1…6`. This is a visible change from the shot, and the review page says
  so.

## Interfaces (`interfaces.md` is updated to match)

- **I-P0-1:** P0's fourth file is `ribbon.py`, where `StatusLine` lives, not `strip.py`.
- **I-P0-2:** `Target = (board_path, project_id, kind, id)`. `Tray.rows` splits into
  `live_groups()` and `panel_lines()`.
- **I-P0-3 / IP-6:** P2's Plan screen yields `Ribbon` + `StatusLine`, so the counter and the toast
  show while the Plan is open. P2 owns this, and P0 owns the widgets.
- **I-P0-4:** the counter's two narrower forms, as P0 specified.
- **I-P1-1 / IP-1:** `Step.task_lines`, and `PlanText.deadline_line`.
- **I-P1-2:** `PlanText.deadline_line`, the same change as IP-1.
- **I-P1-3:** `finished_stages(boards: Iterable[(name, Board, Calendar)])`. The caller builds the
  calendars, so `plan.py` reads no clock.
- **I-P1-4:** `busy_solo(board, project_id, today)` returns labelled busy intervals.
- **I-P1-5:** `Row.behind`.
- **I-P1-6 / IP-4:** `plan_records(schedule, project_id, phase) -> (list[dict], list[Task])`. The
  stages come back as stored dicts, in the shape `normalise_stages` takes. Tasks carry
  `created=None`, and P2's insert stamps it.
- **IP-5:** `Row.wait` counts working days from the would-be start to the start.
- **IP-7, shared app.py functions:**
  - `__init__`: P0 adds the tray state, P2 adds `plan_drafts`.
  - `check_action`: P0 adds `tray`, P2 adds `plan`.
  - `action_undo`: P2 adds a `plan` branch.
  - Each group edits only its own lines; the integrator merges them.
- **IP-2, IP-3, IP-8:** accepted as P2 wrote them.

## Law-guard changes E4 must make, each recorded as a re-baseline with its reason

- `tests/test_english.py`: `plan.STOP_WORDS` goes into the data exemptions. It holds Spanish
  stop-words, which are data and not copy.
- `tests/test_markup_sites.py`: the painted toast row and the tray panel row become sites.
- Re-baseline these:
  - `test_followup_notice.py`, because batch 7's box became the tray;
  - `test_status_line.py`;
  - `test_help_keys.py`;
  - about 16 tests that press `p` for New project and now press `Q` (`incP2/e1-notes.md` §4);
  - HLR-1603's check of the `?` help key line, which grows to 3 rows at width 96.
