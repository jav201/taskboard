# E4 deviations and rulings — incB4

The two implementers (G1: `dates.py`, `models.py`, `pyproject.toml`, `requirements.txt`;
G2: `views.py`, `app.py`) and the tester were DeepSeek v4 Pro via Hermes. The conductor
(Opus 5.5) integrated the work.

- **G1 notes, accepted.**
  - The cache holds the holiday frozenset, the expensive part, keyed by the normalized
    tuples and the year (R-E3-19). The cheap frozen `Calendar` is rebuilt per call.
  - `HOLIDAY_CODES` is declared in both `dates.py` and `models.py`, because both must
    filter to the five codes.
- **G2 note, accepted.** `_gantt_frame` computes `board_calendar` on the hidden-task view
  of the board, which shares `settings`, so the result is the same.
- **R-E4-13 — the notice names the countries in full, because a law guard forbids
  "us".**
  - `tests/test_prism_laws.py::test_no_literal_in_the_source_can_emit_the_second_person`
    reads the literal `US` as the pronoun "us".
  - Law guards are never weakened. The wording changes instead: `This board now counts
    working days (Mon–Fri, Mexico and United States holidays off)`.
  - Amended: the requirements' definition (LLR-5135.1), the G2 graph, the E1 rulings, the
    code and the two test constants.
  - The stored codes `["MX", "US"]` are shorter than the law's four-character floor, and
    they are data, not painted text.
- **R-E4-14 — incB3 oracles that assumed no holidays carry the default holidays.**
  - `test_cascade.py` TC-618 and TC-619 and the `_CAL` of `test_cascade_app.py` now build
    `Calendar(holidays=national_holidays(("MX", "US"), year − 1, year + 8))`, the product's
    default (I-B4-1).
  - The pushes cross US Columbus Day 2026-10-12 (TC-618) and US MLK Day 2027-01-18
    (TC-637).
  - These boards' dates follow the real today, so the oracle must carry the same set the
    product uses.
- **R-E4-15 — TC-618's strict-push contrast is asserted where it lives.**
  - With the holidays, the strict repair no longer reaches tm5, so the project-over
    contrast disappears in this scenario.
  - The test now asserts what the contrast is: strict pushes each dependent further than
    `push_delta` (3 and 4 working days against 1 and 1, since strict also repairs the
    pre-existing overlap), and it leaves no new overlap.
- **The tester re-baselined four incB3 tests** (TC-5301, TC-5302, TC-5303, AT-5124) to the
  incB4 notice and setting (HLR-5135).
- **R-E4-16 — the pins that the default holidays move are re-baselined, each diff
  checked.**
  - `test_gantt_polish.py`'s `weekend_cells` oracle counts the cells whose days are all
    non-working under the default calendar (HLR-5134). With `holidays=False` it still
    pins the 22 weekend cells alone.
  - The C-2b frames: Website Redesign `▲3 wd over` → `▲2 wd over`, and API Platform `10 wd
    spare` → `9 wd spare`, both from US Columbus Day 2026-10-12.
  - TC-306's pinned band text follows the same change.
  - `milestone_row_link_golden.json`: its plain text is unchanged. Its markup gains only
    ` on #1a1d22`, the weekend background, on the holiday columns (2026-10-12,
    2026-11-11, 2026-11-16, 2026-11-26).
- **Full suite** on the integrated tree: 4561 passed, 39 skipped, 12 failed. After the fixes
  above, the files of those 12 plus the incB4 suites: 456 passed, 5 failed. The 5 are the
  failures that already fail on the base on this Linux machine (`evidence/e4-incB4-green.txt`).
