All reads and runs are complete. Here is the review.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-B4-1 | design-gap | MAJOR | The year window is anchored to the wall clock with no injection seam. `board_calendar(board)` (I-B3-2) has no `today` parameter; the graph computes `national_holidays(codes, today.year-1, today.year+8)` where `today = date.today()`. The examples are frozen to `YEARS = 2025..2034` on the strength of "TODAY is Wednesday 2026-12-09", so every threshold that names a 2027 date (TC-5341, AT-5133 "TODAY 2027-01-27") is correct only while the real year is 2020–2028. Once CI runs in 2029 the window becomes 2028–2037, 2027-02-01 is no longer a holiday, and the shading/count tests silently fail. The spec also conflates two TODAYs: the canonical examples-TODAY (2026-12-09) and the render `today` passed to `_gantt_frame`; nothing says a test must freeze `models.date` (the existing `monkeypatch` pattern in tests/test_tick_label.py:263-267) separately from the frame's `today`. | interfaces.md:40 (`board_calendar(board)`); graph-proto-B4-G1.cw.md:21 ("today is `date.today()`", "cached by … today.year"); graph-proto-B4-G2.cw.md:27 (`cal = board_calendar(board)`, no today threading); 01-requirements.md:52 vs :199/:228; examples/compute_examples.py:13 (`YEARS = range(2025, 2035)`) | Thread `today: date \| None = None` into `board_calendar` (default `date.today()`), pass the frame's `today` through `_gantt_frame`/`gantt_day_row`, and pin in the requirement that the window anchor is that `today` (or a frozen reference date) so examples and tests are deterministic forever. Updates I-B3-2, I-B4-2, and the G1/G2 graphs. |
| E3-B4-2 | design-gap | MINOR | LLR-5133.3's negative control is mis-specified: "pass unknown codes to the package → an exception for `FR`… or `XX`". `FR` is a *valid* country in the package (returns 11 holidays incl. Bastille Day); it does not raise. Only `XX` (and lowercase `mx`) raise `NotImplementedError`. The real defect the NC should guard against is a foreign country's holidays silently leaking in, not an exception. The design is correct (codes are filtered to the five before the package is touched), but the NC describes a defect that cannot occur. | run "FR/XX/mx"; 01-requirements.md:179-180 | Reword the NC: "pass a non-five code (e.g. `FR`) → a foreign country's holidays appear; pass `XX` → `NotImplementedError`". No code change. |
| E3-B4-3 | impl | MINOR | `import holidays` costs ~34 ms. R-E1-14 pins "one import seat" but not whether it is top-level or lazy. If the import sits at the top of `dates.py` (imported on every launch), every app start pays ~34 ms even when no board calendar is ever computed. | run "import holidays: 33.6 ms"; R-E1-14; graph-proto-B4-G1.cw.md:11 | Pin a function-local `import holidays` inside `national_holidays` (keeps the one-seat rule and defers the cost to first use). |
| E3-B4-4 | design-gap | MINOR | The holiday set is "the dates the package lists … observed days included", which keeps BOTH the actual and observed date. A holiday that falls on a weekend is therefore listed twice: US 2027 has 06-19 (Sat) + 06-18 (observed Fri), 07-04 (Sun) + 07-05 (observed Mon), 12-25 (Sat) + 12-24 (observed Fri). No correctness impact (is_workday already excludes weekends), but for a hand-edited board file `drop` of a weekend-falling holiday (e.g. "2027-07-04") is a no-op for counts, and "US 15" = 12 weekdays + 3 weekend-day holidays. | run "US 2027"; examples.json `count_2027` US:15; R-E1-10 | State in the requirement definition that a weekend-falling holiday stays in the set alongside its observed weekday (so drop targets the weekday date). |
| E3-B4-5 | impl | MINOR | The board_calendar cache key must be built from the *normalized* `(codes, add, drop, year)`, never the raw setting. `add`/`drop` arrive as JSON lists (unhashable — `lru_cache` raises on a list key) and `countries` may repeat codes, so an unnormalized key either crashes or misses the cache per call and grows it. The graph says "normalized" but does not pin the normalization. Growth is otherwise bounded (one entry per normalized setting per year; `national_holidays` is `lru_cache`d at 128), and no setting misses across renders within a year (the app re-renders on the date roll that changes `today.year`). | graph-proto-B4-G1.cw.md:21; interfaces.md:88-91 ("Cached") | Pin the key in I-B4-2: `codes` de-duplicated in order to a tuple, `add`/`drop` normalized to `frozenset[date]`, keyed with `today.year`. |

## Runs

Run 1 — package version and 2027 counts (confirms R-E1-10 / examples.json):

```
version 0.110
MX 2027 count 7    [01-01, 02-01, 03-15, 05-01, 09-16, 11-15, 12-25]
US 2027 count 15   [01-01, 01-18, 02-15, 05-31, 06-18, 06-19, 07-04, 07-05, 09-06, 10-11, 11-11, 11-25, 12-24, 12-25, 12-31]
DE 2027 count 9    [01-01, 03-26, 03-29, 05-01, 05-06, 05-17, 10-03, 12-25, 12-26]
IN 2027 count 18
CZ 2027 count 13
```

Run 2 — observed days keep both actual and observed (E3-B4-4):

```
US 2027 observed: [..., '2027-06-18', '2027-06-19', '2027-07-04', '2027-07-05', ..., '2027-12-24', '2027-12-25', ...]
juneteenth 06-18 in US: True  06-19: True
```

Run 3 — subdivision exclusion (no state holidays leak at national level):

```
DE national count 9
DE-BY count 12
state-only dates: ['2027-01-06', '2027-05-27', '2027-11-01']   # Epiphany, Corpus Christi, All Saints
```

Run 4 — the LLR-5133.3 NC premise (E3-B4-2):

```
FR ok, count 11, bastille 2027-07-14 in FR: True
XX raised NotImplementedError Country XX not available
mx raised NotImplementedError Country mx not available
```

Run 5 — import and compute cost (E3-B4-3):

```
import holidays: 33.6 ms
5 countries x 10 years: 10.4 ms, 452 dates
MX x 10 years: 0.4 ms
```

Run 6 — compute_examples.py reproduces the checked-in examples.json exactly (0 disagreements):

```
exit=0
keys equal: True
--- done diff check ---
```

Run 7 — independent recompute of the thresholds (add/drop, DE Easter, 2036, default working dates):

```
add 2027-01-28 drop 2027-02-01: from 01-27 -> 2027-01-29 | from 01-29 -> 2027-02-01
DE: from 03-25 -> 2027-03-30
2036-01-01 weekday: Tuesday | in mxus: False
2027-10-04 work: True | 2027-03-29 work: True
```

Run 8 — notice and stored-setting strings are byte-exact across requirement and graph (en-dash U+2013):

```
req  'This board now counts working days (Mon–Fri, MX and US\n  holidays off)'
g2   'This board now counts working days (Mon–Fri, MX and US holidays off)'
setting exact (both): {"weekend": [5, 6], "countries": ["MX", "US"]}
```

## Checks that ran clean (no finding)

- Team sync cannot inject a calendar setting: `team.json` config carries only `version`, `phases`, `roster`, `projects`, `sync_tolerance_minutes` (team_sync.py:95-119), and `apply_config_to_board` copies only phases and project fields `name/color/status/start_date/due_date/archived` (team_sync.py:258-290). It never reads or writes `board.settings`. A teammate's file is out of the calendar path.
- No category beyond public holidays sneaks in: DE's state (religious) holidays are excluded without a subdivision (Run 3); IN's set includes religious observances (Eid, Diwali, Holi, Buddha Purnima) but those are Indian national public holidays, not subdivisions.
- Cache staleness at the year roll: `_tick` re-renders when `date.today()` changes (app.py:2975-2980); `national_holidays` is keyed by explicit `(first_year, last_year)`, so an old window can never be served for a new year.
- `?` legend: a shaded holiday needs no new entry. `_gantt_legend` lists marks only, never the weekend background (views.py:3588-3600); the weekend background has no help/legend entry today, and LLR-5134.1 already says holidays draw "with the weekend background" — so reusing it adds nothing to the legend.
- Cell wider than one day: `weekends(cal)` keeps the existing `k > 1 → empty` guard and the all-days-non-working test at `k <= 1` (views.py:2358-2365, graph-proto-B4-G2.cw.md:11), so a holiday shades correctly at day-per-cell and half-day-per-cell, and not at coarser scales — matching the base weekend behavior and LLR-5134.1.
- Presentation/report seats: `gantt_day_row(..., shade_weekends=False)` at views.py:7681 and 7956 and the SVG `gweekend` path (report_workspace.py:519) are out of scope (reports and presentation are "Not in", 01-requirements.md:32) and do not receive `cal`, so their output is unchanged — consistent with G2's "any other caller keeps today's output".
- incB5/incB6 fit I-B4-1/I-B4-2 unchanged: incB5 writes `countries`/`add`/`drop` into the I-B4-1 shape (a dialog only offers the five codes, under the 10/366 bounds); incB6 adds per-step/per-project codes in task/project `extra` (not the board setting) and only changes the bodies of `task_calendar`/`project_calendar` (R-E3-9), calling `national_holidays((code,), …)` with a single-code tuple — the I-B4-2 signature and its five-code filter already cover it.

## verdict: 0 BLOCKER, 1 MAJOR, 4 MINOR

## checks not run

- Full pytest / build on this snapshot: incB3 and incB4 are unbuilt (`taskboard/dates.py` is still incB2-only — no `Calendar`, no `board_calendar`, no `holidays` import); the base suite would not exercise any holiday rule. A design review only.
- Textual pilot / black-box AT-5131..5133: requires the built increment and a live TUI; not possible in a read-only snapshot.
- Test-case `full`/`partial` re-mark: no marks file exists at E3 — `steps.log` records "TEST/CASE/EVID pending E4" and incB4 has no `02-test-cases-B4.md`; the marks are produced at E4 from the pilot, so there is nothing to re-check here.
- Post-incB3 merge cross-check: incB3 is built in parallel; the exact post-merge call sites of `_announce_working_days` and `board_calendar` in `app.py`/`models.py` could not be re-read (the snapshot's `app.py` has no `_announce_working_days` yet, and `models.py` has no `board_calendar`).
- A real New-Year's-Eve runtime soak (leave the app open across midnight): the `_tick` rollover was read (app.py:2975-2980) but not executed; the staleness claim rests on code-read plus the keyed-cache argument, not a live run.
