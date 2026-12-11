# E5 review — incC1, the calendar section in Setup (batch 2026-12-11-batch-01)

Code + security lens, one pass, at the increment's GREEN commit (`5242e7f`, branch
`e5-incC1-review`). Diff reviewed: `git diff 32062a1 HEAD -- taskboard/ tests/` — 4 source
files (`app.py`, `dates.py`, `models.py`, `views.py`) and 2 new test files. No files changed,
no git state touched, nothing edited in `taskboard/` or `tests/`.

Every requirement (LLR-5401.1 … LLR-5408.2, R-E1-1 … R-E1-7, R-E1-22 … R-E1-26, R-E1-33,
R-E3-1 … R-E3-5) is implemented as written. The staging/save split, the four-section cycle,
the `space`/`↵`/`a`/`x` dispatch, the `next off:` preview (up to five, 366-day window, `none`
when empty, drawn not selectable), the inert `counters` row, names-on-screen/codes-in-file, and
the R-E3-1 HOLIDAY_CODES reordering (staged and saved) are all present and match the graphs.
The interfaces I-C1-1 … I-C1-4 match `interfaces.md` exactly (signature, dict shape, section
index 3, `9 + len(add) + len(drop)` rows, preview takes no cursor).

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-C1-1 | impl | MINOR | The lenient reader (`staged_calendar`) and the writer (`calendar_setting`) read `add` and `drop` independently, so a board file holding the same ISO date in BOTH lists stages it into both, `render_setup` shows it under both `own days off` and `not a day off`, and a no-touch `ctrl+s` re-saves it into both. The LLR-5405.3 invariant "a date is never both added and dropped" is maintained only by the UI's move rule, not by the reader. `board_calendar` is unaffected (its `(holidays \| add) - drop` resolves the overlap, drop wins). | models.py:2245-2259 (`staged_calendar`), models.py:2262-2280 (`calendar_setting`); run 4 below | Either reconcile on read (drop a date that is in both, or drop-wins) and pin it in I-C1-2, or document that the reader preserves overlap and the invariant is a UI-only guarantee. |
| E5-C1-2 | impl | MINOR | TC-5520 is marked `full` for LLR-5404.5's 4 alternatives, but it exercises only the >32-char branch of the short-form refusal (`"x" * 40`); no control-character string is fed through the calendar's date prompt. The control-char short form is inherited incB2 behaviour proven only in `test_date_words.py` (LLR-5112.3), not through `_on_setup_date_added`. The threshold names "a control character" explicitly, so the mark rests on incB2's test, not on the incC1 path. | tests/test_setup_calendar.py:437-450 (TC-5520 body); 01-requirements.md:250-256 (LLR-5404.5 threshold); 02-test-cases-C1.md:80-83 (marked full); test_date_words.py:162-168 | Add one control-character `_type_date` input to TC-5520 (or AT-5403) so the incC1 prompt path proves the short form for a control char, or re-mark LLR-5404.5/3 partial. |
| E5-C1-3 | impl | MINOR | `render_setup` derives the holiday window (`first_year..last_year`) from the drop dates' own years with no bound, unlike `board_calendar`'s fixed `year − 1 .. year + 8`. A hostile board file (or a typed date within `LIMIT_DAYS` = 20 years) can request `national_holidays` over years up to 1..9999. No DoS in practice: the `holidays` library clamps to 2001-2035 (run 5, 0.06 s), but it emits a `UserWarning` per uncached window, and a dropped national holiday beyond 2035 is silently untagged (no `(Mexico)`), so far-future dropped holidays lose their tag. | views.py:8799-8805 (the `years` window); dates.py:225-248 (`national_holidays`); models.py:2214-2235 (`board_calendar`'s bounded window); run 5 | Bound the window like `board_calendar` (year of `today` and of `scan_end`, plus drop years clamped to the library's range), or accept the clamp and silence the warning. |
| E5-C1-4 | impl | MINOR | `staged_calendar` reuses `_calendar_codes`, which keeps only the FIRST 10 entries of a `countries` list (`_MAX_COUNTRIES = 10`). A hostile board whose valid codes sit after 10 junk entries stages no countries (all off). Safe direction (bounded, no DoS; the user can re-add), but the 10-entry cap is undocumented in I-C1-2 and LLR-5406.3, which promise only "valid codes … kept". | models.py:2177-2187 (`_calendar_codes`, the `raw[:_MAX_COUNTRIES]` slice); interfaces.md:12-15 (I-C1-2); 01-requirements.md:295-300 (LLR-5406.3); run 3 | Document the inherited `_MAX_COUNTRIES` cap in I-C1-2/LLR-5406.3, or scan all entries (there are only 5 valid codes, so a full scan is cheap and bounded). |

## Runs

Run 1 — the increment's tests (both layers + the five ATs):

```
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest tests/test_setup_calendar.py tests/test_setup_calendar_app.py -q
36 passed in 12.82s
```

Run 2 — the E4 "green integrated" scope plus `test_date_words.py` (superset of the 227 the
integrator pinned):

```
$ .../python -m pytest tests/test_setup_calendar.py tests/test_setup_calendar_app.py \
    tests/test_setup_help.py tests/test_sync_fields.py tests/test_view_survival.py \
    tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py \
    tests/test_keymap.py tests/test_holidays.py tests/test_holidays_app.py \
    tests/test_date_words.py -q
254 passed in 153.09s
```

Run 3 — hostile board content (wrong types, huge lists, control characters) and the interfaces:

```
I-C1-1 COUNTRY_NAMES {'MX': 'Mexico', 'US': 'United States', 'DE': 'Germany', 'IN': 'India', 'CZ': 'Czech Republic'}
insertion order == HOLIDAY_CODES: True
non-dict: (('MX', 'US'), (), ())
countries str: (('MX', 'US'), (), ())
huge countries (10k entries) -> ()          # first 10 are junk, bounded to _MAX_COUNTRIES
huge add (200k entries, control chars) -> () # bounded to _MAX_DATES, control chars dropped
far drop years staged -> (date(1,1,1), date(9999,12,31))
reorder US,CZ,DE -> ['US', 'DE', 'CZ']
keep counters: {'counters': 'workdays', 'note': 'x', ...}
non-dict old: {'weekend': [5,6], 'countries': ['MX','US'], 'add': [], 'drop': []}
next_off_default / next_off_mx / next_off_none / next_off_fewer: all four match examples.json
tag_2027-02-01 / -11-25 / -10-04 / -12-25: all four match (first on country in HOLIDAY_CODES order)
```

Run 4 — the add/drop overlap (E5-C1-1):

```
$ .../python -c "Board(settings={'calendar': {'add': ['2027-01-28'], 'drop': ['2027-01-28']}}) ..."
staged add: (date(2027,1,28),)  drop: (date(2027,1,28),)
saved: ['2027-01-28'] ['2027-01-28']        # both lists keep the date
```

Run 5 — the unbounded holiday window (E5-C1-3) is not a DoS:

```
$ .../python -c "from taskboard.dates import national_holidays; national_holidays(('MX','US','DE','IN','CZ'), 1, 9999)"
UserWarning: Requested Holidays are available only from 2001 to 2035.
5 codes, years 1..9999 -> 6214 holidays in 0.06s
```

Run 6 — "nothing writes outside the Setup save": a grep over the source shows exactly two
`settings["calendar"] =` sites — `app.py:4361` (inside `action_setup_save`, the incC1 write) and
`app.py:2808` (`_announce_working_days`, pre-existing batch-2, in-memory only, not part of the
increment's diff). Toggle (`action_setup_toggle`), `a` (`_on_setup_date_added`), `x`
(`action_setup_remove`) and `esc` (`action_setup_exit`) mutate only `self._setup_state` and
write nothing. TC-5526 and TC-5530 assert the file is untouched before save / after `esc`.

## full/partial marks re-check

The HLR rows are re-marked `partial` where the AT drives only part (HLR-5402/3/4/5/6/7/8 — all
correct: the corresponding ATs leave the date-row/tag, `space`-inert/`enter`-alias,
default-on-no-calendar/lenient-read, full-list/move, and list-5/none/fewer cases to the
layer-0 TCs). HLR-5401 stays `full` (AT-5401 drives the section/cycle). The implementer went one
row further than E3's proposal (HLR-5404/1, HLR-5404/2, HLR-5405/1, HLR-5407/2 are `partial`
where E3's text said "keep full"); each of those is genuinely partial — the AT drives only one
of the HLR's thresholds — so the stricter marks are the correct ones, consistent with R-E3-1.
Every LLR row is `full` and asserts its threshold's alternatives, except the control-char
alternative of LLR-5404.5 (E5-C1-2).

## checks not run, and why

- The FULL suite (500+ tests) was not run to completion: it needs ~1.5 h on this machine. The
  `-x` run reached 349 passed / 2 skipped before the first failure —
  `tests/test_boards_backlog_round.py::test_TC_2409_the_markers`, an out-of-scope,
  pre-existing failure: it asserts `boards.open_elsewhere(Path(str(p).upper()), a) == [NOW]`
  (case-insensitive presence matching), but `boards._key` (boards.py:174-176) normalises case
  only on Windows (`os.path.normcase` is a no-op on Linux), so the uppercase path finds no
  marker. Both `boards.py` and that test are outside the incC1 diff. I stopped there; other
  pre-existing, non-incC1 failures may exist later in the file.
- The RED-on-base transcript for the two new test files was not reproduced here (it lives in
  the integrator's `evidence/e4-tester-handback.md`); the files' docstrings and the base-tree
  seam design (SKIP/RED by `getattr`) were read instead. Confirming the suite can FAIL requires
  checking out `32062a1`, a git-state change this review must not make.
- A live textual pilot (manual keys in a real terminal) was not run; the five ATs are driven
  through Textual's pilot in `run_test`, which is the suite's own convention and the strongest
  key-path evidence available headlessly.

## verdict: 0 BLOCKER, 0 MAJOR, 4 MINOR
