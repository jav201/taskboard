# E1 rulings — batch 2026-12-10-batch-01

## incB1

- **R-E1-1 — R-OWN-1 is read as shed priority, not as a new position.**
  - The form asked only about 118 and 80 columns: «¿está bien que el fin vaya primero
    aunque se recorte el resto de la banda?».
  - The owner approved incA2's wide layout, where `ends` sits right after the counts.
    So the `ends` fact keeps its place whenever it is drawn, and it is the first fact
    omitted when the band does not fit.
  - At 196 and 194 nothing changes (LLR-5101.5).
  - Moving the fact to the end of the band was rejected: it would change the wide
    frames the owner approved.
  - The fact is omitted whole, with no step that sheds its gap clause first. One step is
    simpler, and the gantt field keeps its own two-step rule (LLR-5012.6).
  - Amends: LLR-5014.3 ("at 118 every band shows its `ends` fact whole" no longer
    holds) and the HLR-801 / LLR-801.1 shed points recorded under R-E5-8.
- **R-E1-2 — R-OWN-2 keeps a late due.**
  - The owner's reason is repetition: `on the due` already says the finish falls on the
    due. A future due (`due +Nd`, `due today`) adds nothing the finish date does not
    show, so it is dropped (LLR-5102.1).
  - A past due (`project <N>d late`, in the `over` tone) says the due has already
    passed. `on the due` does not say that, so the late fact stays (LLR-5102.2).
  - This is an interpretation of the ruling, to be reported to the owner at the batch
    end.
  - When the `ends` fact is not drawn (narrow), the due fact is always drawn
    (LLR-5102.3), so the band never loses the due entirely.

## incB2

- **R-E1-3 — the date-word grammar is PLAN-A's five forms, plus ISO, and nothing else.**
  - Weekday words take the first matching day after today, never today itself. Typing
    a weekday means "the coming one".
  - `<mon> <D>` takes the nearest existing date, ties going to the later one. So
    `jan 11` typed in December is next January, and `dec 1` typed on Dec 9 stays this
    year. Always taking the future would push a recent past date a year ahead without
    saying so.
  - `+<N>` takes at most 3 digits. That bounds every result far below 9999-12-31, so
    no overflow path exists.
  - Not added:
    - Full weekday names, Spanish words, `today` (the picker's `t` already gives
      today, and `+0d` reads as today).
    - Negative offsets and explicit years in the month form (ISO covers a year).
- **R-E1-4 — no visible chrome change.**
  - Labels and placeholders stay as on base, so no golden frame moves (PLAN-A A3's
    success line) and no prototype round is needed.
  - The forms are taught by the refusal notice itself.
  - A junk date already on disk still loads leniently. It is refused only when that
    dialog is saved.
- **R-E1-5 — LLR-001.3 is amended, not broken.**
  - LLR-001.3 pins the task dialog's `_save` "payload keys and values".
  - incB2 keeps every key. It changes the date values from the typed text to the date
    it names, and refuses a date that is not readable.
  - The canon fold amends LLR-001.3 to say the date values are read per HLR-5111 and
    HLR-5112.

## incB3

- **R-E1-6 — what counts working days.**
  - The verdict's D2 bullets and variant A name three things: the moves («+ y - mueven
    días hábiles», «Ningún movimiento deja trabajo en sábado»), the plan finish («5 wd
    spare») and sizes. Sizes are PLAN-A batch 4.
  - incB3 converts the moves (the keys and the cascade), the plan-finish gap and the move
    message's past-due amount. That amount sits on the same line as `ends A → B`.
  - Countdown and age chips (`due +12d`, `3d late`, `done 4d ago`) tell elapsed time and
    stay in calendar days.
  - Link-overlap amounts on screen stay in calendar days. The cascade's push amount is
    computed in working days for the move only.
  - This keeps the re-baseline to the plan-finish surfaces and the move message. The
    survey found 55 count sites in all (`incB3/survey.md`).
  - To report to the owner at the batch end, as an interpretation.
- **R-E1-7 — the weekend is fixed; the notice persists on the next save.**
  - The weekend is fixed to Saturday and Sunday on every board. No reader of a stored
    weekend exists until a dialog can set one (incB5).
  - The notice is shown when a board with no `calendar` setting opens. The setting is set
    in memory, and the board's next ordinary save stores it.
  - Nothing is written on open, so the read-only paths stay read-only.
- **R-E1-8 — typed dates are honoured.**
  - The task dialog stores a typed Saturday as typed. The owner typed it.
  - Only computed moves (the keys and the cascade) are held to working days.
  - The editor's existing calendar-day deltas stay calendar deltas for the edited task.
    Its dependents move by working days.
- **R-E1-9 — the gap compares working days after taking each date back to a working day.**
  - The finish and the due are each taken back to the last working day on or before them.
    This is the engine's rule for a non-working deadline: "counts a non-working deadline
    as the working day before it".
  - So a Friday finish against a Sunday due is `on the due`, not `0 wd spare`.
  - The unit is written `<N> wd`, with a space, as in variant A.
  - The move message's past-due amount uses the same measure.

## incB4

- **R-E1-10 — the holiday source is the `holidays` package, national level, observed days
  included.**
  - The owner chose the package and national holidays only.
  - `country_holidays(code, years=…)` with no subdivision. Observed days are kept: an
    observed day is the day the office closes, such as US Juneteenth observed on Friday
    2027-06-18.
  - Measured with 0.110: the 2027 counts are MX 7, US 15, DE 9, IN 18 and CZ 13.
  - The floor `holidays>=0.110` goes into `pyproject.toml` and `requirements.txt`. Its one
    dependency is `python-dateutil`.
  - The package works offline; it computes the dates and reads nothing.
- **R-E1-11 — a fixed year window.**
  - Holidays are computed for today's year − 1 to today's year + 8 and cached. Five
    countries over 8 years measure about 10 ms, and a render calls `board_calendar` per
    band.
  - Dates outside the window are weekends only, unless the board adds them.
  - Rejected: auto-expanding package objects inside the frozen `Calendar`. That would be a
    mutable member and breaks I-B3-1's `frozenset`.
- **R-E1-12 — the setting is extended, read leniently, and bounded.**
  - Keys beside `weekend` (I-B3-4): `countries` (codes), `add` and `drop` (ISO dates).
  - An absent `countries` means MX and US, the owner's default. An empty list means none.
  - Codes are exact and upper-case, limited to the five. Anything unreadable is ignored.
  - At most 10 codes and 366 dates each are read. A hand-edited file is the input until
    incB5.
- **R-E1-13 — the notice names the default countries, and the stored setting carries
  them.**
  - Storing `countries` explicitly keeps the board's holidays fixed if the default ever
    changes.
  - The incB3 text is replaced within the same batch, so the owner never sees it.
- **R-E1-14 — one import seat.** Only `dates.national_holidays` imports `holidays`. Every
  other module reads `Calendar.holidays`.
