# Commission — batch 2026-12-10-batch-01 (variant A, batch 2: the calendar)

**Status: approved by the owner (2026-12-10), with these decisions:**
- Increments: incB1–incB4 in this batch. incB5 and incB6 go to a new batch after a
  prototype round.
- Holiday source: the `holidays` Python package, added as a runtime dependency.
- A team's country attaches to a step, with a project default and then the board's
  calendar as fallbacks (incB6).
- National holidays only. Regional dates are added as the board's own dates.

**Sources.**
- `PLAN-A.md` batch 2 (A3 date words, A4 working days), in `.dev-flow/2026-12-08-batch-01/`.
- The owner's batch-1 verdict (2026-12-10), in that batch's `05-batch-end.md` and
  `evidence/owner-verdict.json`:
  - R-OWN-1: at narrow widths the planned finish is shed first.
  - R-OWN-2: the kanban band drops the repeated `project due +Nd` when the finish
    is on the due.
  - Working days are on, Monday to Friday, for existing boards too.
  - Holidays are a list per board. Mexico and the US are on by default; Germany,
    India and the Czech Republic are available.
  - Owner's note, verbatim: «hay fases que dependen de equipos en países
    específicos, hay que hacer algo al respecto.»

**Base:** `cb239a1` on `main`. **Branch:** `feat/ux-a-batch2`.

**Platform:** Linux (CachyOS), Python 3.14.10, Textual 8.2.8. **Interpreter:**
`/home/javierg/github/taskboard/.venv/bin/python`.

## Proposed increments (this batch)

- **incB1 — owner rulings R-OWN-1 and R-OWN-2.** `views.py` only. The `ends …` fact
  becomes the first fact shed in the kanban and chain-map bands. The kanban band
  stops repeating the due when the finish is on it.
- **incB2 — date words with refusal (A3).** New `dates.py`, plus `modals.py`. A date
  field takes `fri`, `+3d`, `+2w`, `jan 11` and `eom`, and refuses anything else in
  place. Date arithmetic is unchanged.
- **incB3 — working days (A4).** `dates.py`, `models.py`, `app.py`, `views.py`.
  - The weekend is Saturday and Sunday on every board, existing boards included.
  - Spare and over counts, moves, cascades and their messages count working days
    (`wd`).
  - A board without a calendar setting shows a one-time notice.
- **incB4 — national holidays per board.** `dates.py` (and a holiday source, by the
  owner's choice), `models.py`, `views.py`.
  - A board's holidays are on by default for MX and US; DE, IN and CZ can be turned
    on.
  - The board can add its own dates and drop any date.
  - The dates come from the `holidays` package, national holidays only.
  - Working-day counts skip holidays.
  - The gantt shades a holiday like a weekend.
  - Until incB5 the countries are chosen in the board file.

## Next batch (new, inserted before PLAN-A batch 3)

These need a UI prototype round. The round runs during this batch and the owner
rules on it.
- **incB5 — the board calendar dialog:** the countries and the board's own dates.
- **incB6 — a team calendar per step.** A step, or a project as its default,
  follows one country's holidays. Its working-day counts and the cascade across
  steps with different calendars follow that country. The gantt row shades that
  calendar's holidays.

## Out of scope

- Keys and the Plan view (PLAN-A batch 4).
- The capture pad (PLAN-A batch 3).
- The mouse (PLAN-A batch 5).
- Holiday subdivisions (owner: national only).
- Time zones: the city clocks stay as they are.

## Ids

US-5101 onward.
- incB1: HLR-5101.., AT-510n.
- incB2: HLR-5111.., AT-511n.
- incB3: HLR-5121.., AT-512n.
- incB4: HLR-5131.., AT-513n.
- Test cases: TC-52nn.
