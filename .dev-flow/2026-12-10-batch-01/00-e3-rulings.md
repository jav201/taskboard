# E3 rulings — batch 2026-12-10-batch-01

## incB2 (review: DeepSeek v4 Pro via Hermes, one round, `incB2/e3-review.md`)

The verdict was 0 BLOCKER, 3 MAJOR and 3 MINOR. The reviewer is Sonnet-class, not Opus-class,
because the owner asked for Hermes while Claude's tokens are low. The conductor ruled on
every finding.

- **R-E3-1 — conform to the verdicted engine grammar (conductor finding; supersedes the
  month rule of R-E1-3 and answers E3-B2-3).**
  - The prototype engine the owner approved (`prototypes/ux_revamp/engine.py::_read_date`,
    verdict P1) already defines date words:
    - `today`, `tomorrow` and `eom`;
    - `+<N>d` and `+<N>w` with up to 4 digits;
    - ISO dates;
    - full or 3-letter weekdays, the next one strictly after today;
    - `<month> <D>` or `<D> <month>`, the next one on or after today, its year settled
      before its day is checked;
    - a 20-year bound.
  - PLAN-A A9 ports that engine onto `dates.py`. Two grammars would contradict each other,
    so incB2 takes the engine's.
  - The "nearest date" rule is withdrawn. That also removes E3-B2-3's asymmetric window.
  - `examples/compute_examples.py` runs the engine on every example: 0 disagreements.
  - LLR-5111.2, .3, .4, .5 and .8 are rewritten; LLR-5111.9 is new.
- **R-E3-2 — E3-B2-1 (MAJOR) and E3-B2-2 (MINOR): `read_date_word` stays calendar-free.**
  - Date words are calendar arithmetic, as the engine states ("'+3d' is three calendar
    days").
  - incB3 puts working-day counting in sibling functions of `dates.py` that take a calendar
    (weekend, holidays). incB4 fills the holidays.
  - No `wd` date word is added, so the refusal notice stays as pinned. The I-B2-1 text in
    the graph says so.
- **R-E3-3 — E3-B2-3 (MAJOR): resolved by R-E3-1.** The month form is "next on or after
  today", with no year window.
- **R-E3-4 — E3-B2-4 (MAJOR): team sync is out of scope, recorded for the backlog.**
  - `team_sync.apply_config_to_board` copies a teammate's project dates as read from
    `team.json`. It is an import, read leniently like a board load. An unreadable date
    there loads as undated (`parse_iso` → None) and is never shown as a date.
  - US-5111 now says "typed in a dialog", and the scope's "Not in" names team sync.
  - Backlog: validate imported dates in team sync (ISO or drop).
- **R-E3-5 — E3-B2-5 (MINOR): bounded, never `OverflowError`.**
  - The engine's 20-year bound is adopted (LLR-5112.8).
  - Any `ValueError` or `OverflowError` from date construction or arithmetic becomes
    `DateWordError`, so the pure contract holds for every `today`.
- **R-E3-6 — E3-B2-6 (MINOR): plain text is a requirement.** LLR-5112.2 and .3 now say "as
  plain text, never as markup". TC-5242 adds a `[red]x[/red]` case.

## incB3 (review: DeepSeek v4 Pro via Hermes, one round, `incB3/e3-review.md`)

The verdict was 0 BLOCKER, 3 MAJOR and 5 MINOR. The conductor ruled on every finding.

- **R-E3-7 — E3-B3-1 (MAJOR): the move message speaks working days for moves.**
  - The lead's amount reads `(+<N> wd)`, from a new `plan.lead_wd`. Each dependent's amount
    reads `+<N> wd`.
  - A `flag` overlap amount stays `+<N>d`, like every on-screen overlap (R-E1-6).
  - New: LLR-5125.3.
- **R-E3-8 — E3-B3-2 (MAJOR): AT-5122's expected message is computed.** It reads `+4 wd past
  ◆` (over 3 before, 4 after: `examples.json` `at_5122_chain`), plus `(+1 wd)` and `+1 wd
  each`.
- **R-E3-9 — E3-B3-3 (MAJOR): the per-task calendar seam is pinned now.**
  - `task_calendar(board, task)` and `project_calendar(board, project_id)` both return
    `board_calendar(board)` in incB3.
  - A dependent is measured and moved by its own calendar. A key move uses the moved
    task's calendar. The plan-finish gap uses the project's calendar.
  - incB6 changes only the bodies of the two functions.
- **R-E3-10 — E3-B3-4 (MINOR): `add_workdays(d, 0)` = `d` is kept, and its divergence from the
  engine is written in `interfaces.md`.**
- **R-E3-11 — E3-B3-5 (MINOR): a no-start dependent is pushed only when its due is earlier
  than the predecessor's due.** Its target is the first working day on or after that due.
  An equal weekend due is not pushed, as on the base.
- **R-E3-12 — E3-B3-6 (MINOR): `together` moves nothing when the due moved 0 working days.**
  LLR-5123.3 says so, and the graph guards `n != 0`.
- **R-E3-13 — E3-B3-7 (MINOR): the working-day notice runs before the renumbering notice.**
  A renumber save on open then also stores the setting, so the notice cannot recur.
- **R-E3-14 — E3-B3-8 (MINOR): the setting's shape is pinned as I-B3-4.** It is `{"weekend": [5,
  6]}`. incB4 adds keys beside it.
