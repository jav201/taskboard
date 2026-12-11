# Commission — batch 2026-12-11-batch-01 (variant A, batch 3: the calendar, finished)

**Status: approved by the owner ("aprobado", on the conductor's increment list).**
- Increments incC1, incC2 and incC3 run now.
- incC4 waits for the owner's verdict on its mock. The mock goes on the same review
  page as the capture-pad prototype round, which runs alongside this batch.

**Sources.** All in `.dev-flow/2026-12-10-batch-01/`:
- The owner's batch-2 verdict: `05-batch-end.md` § Owner decision and
  `evidence/owner-verdict.json`.
  - P1-B: the calendar is chosen in a section of Setup (`0`).
  - P2-A: a step that follows another country's calendar shows the country code
    before its title, and that country's holidays shaded on its own gantt row.
  - P3: a dependent moves by its own calendar. This is on the conductor's
    recommendation; the owner left it to that.
  - i3: a month-and-day word names the next such day. A live echo of the resolved
    date is added (incC4).
  - Owner's note, verbatim: «Tengamos días calendario por default en los contadores,
    en "settings" tengamos la opción de usar días hábiles y días hábiles junto con días
    feriados.»
  - Owner's note on typed dates, verbatim: «asegúrate que tenga guardas para no quebrar
    la lógica de la aplicación... y haya suficiente guía para ponerlas correctamente
    (hints al usuario o similar)».
- The earlier commission's decisions, in `COMMISSION.md` of that batch:
  - A team's country attaches to a step, with the project's country and then the
    board's calendar as fallbacks.
  - National holidays only.
  - Countries offered: MX and US on by default; DE, IN and CZ available.

**Base:** `d8126ff` (main `c58f5bc` plus the batch-2 CI record). **Branch:**
`feat/ux-a-batch3-calendar`.

**Platform:** Linux (CachyOS), Python 3.14.10, Textual 8.2.8. **Interpreter:**
`/home/javierg/github/taskboard/.venv/bin/python`.

## User stories

- **US-5401:** as the board owner, I choose in Setup which countries' national holidays
  the board keeps, and I add or drop the board's own dates, without editing the board file.
- **US-5402:** as the board owner, I choose whether the counters (`due +Nd`, `Nd late`,
  `done Nd ago` and the like) count calendar days, which is the default, or working days,
  or working days with holidays also skipped.
- **US-5403:** as a planner whose phases depend on teams in other countries, I give a
  step a country, or a project a default country. Its working days, its moves and the
  cascade into it follow that country's holidays, and the gantt shows its code and its
  holidays on its own row.
- **US-5404 (incC4, waits for the mock verdict):** as someone typing a date word, I see
  the date it resolves to while I type, and examples when the field is empty.

## Increments (this batch)

- **incC1 — the calendar section in Setup (US-5401).** The section lists the countries
  with their state, and the board's own added and dropped dates. It edits and saves
  `settings["calendar"]`. Files: the Setup renderer and its keys (`views.py`, `app.py`),
  and the setting writer (`models.py`).
- **incC2 — the counters setting (US-5402).** The same section holds one row with three
  values: calendar days (the default), working days, and working days without holidays.
  Every counter on screen follows it. Files: `views.py` and `models.py`, plus `app.py`
  if the row needs a key.
- **incC3 — a country per step (US-5403).**
  - The task dialog gets a country field: none, or one of the board's offered codes.
    The project dialog gets a default country.
  - `task_calendar` resolves the step's country, then the project's, then the board's.
  - The gantt row of a step whose country differs from the board's shows the code before
    its title and shades that country's holidays on its own row.
  - The cascade already moves each dependent by its own calendar (R-E3-9 of batch 2).
  - Files: `models.py`, `modals.py`, `views.py`, `app.py`.
- **incC4 — the typed-date echo and hints (US-5404).** Waits for the owner's verdict on
  its mock. File: `modals.py`.

Order: incC1, then incC2, which builds on incC1's section, then incC3. incC4 runs after
the verdict.

## Running alongside

The capture-pad ("bloc de notas") prototype round, PLAN-A batch 3's capture part. It is a
throwaway prototype in `prototypes/`, and it touches nothing in `taskboard/`. Its review
page also carries incC4's mock and a mock of the incC1/incC2 Setup section.

Only one heavy test run at a time. On 2026-12-11 the system stopped five parallel full
suites for low memory.

## Out of scope

- Keys and the Plan view (PLAN-A batch 4).
- The capture pad's build (after its prototype round).
- The mouse (PLAN-A batch 5).
- Holiday subdivisions (owner: national only).
- Time zones.

## Ids

- Stories: US-5401 onward.
- incC1: HLR-5401.., AT-540n.
- incC2: HLR-5411.., AT-541n.
- incC3: HLR-5421.., AT-542n.
- incC4: HLR-5431.., AT-543n.
- Test cases: TC-55nn and TC-56nn.

## Owner decisions during the batch

- 2026-12-11, after the capture-pad page (asked again by AskUserQuestion, all four
  calendar items "sin decidir" on the page): **"Con tus recomendaciones"**, so:
  - incC4's echo is A, on the field's border, with examples in the empty field;
  - the Setup section is as in the mock;
  - Q1: working-day counters write `wd` (R-E1-10 confirmed);
  - Q2: the reports stay in calendar days for now (R-E1-9 confirmed);
  - Q3: the board's own dates apply to the board's team only (R-E1-15 confirmed);
  - Q4: the task dialog's first `Team` option is `Default` (R-E1-16 confirmed).
- The capture-pad round's three variants were all rejected (`prototypes/capture_pad/BRIEF.md`,
  § Verdict). The pad is out of this batch's scope, as before.
