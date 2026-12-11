All reads and runs are complete. Here is the E5 review of incB4.

## Findings

| id | tag | severity | finding | evidence | proposed fix |
|---|---|---|---|---|---|
| E5-B4-1 | impl | MAJOR | The 10 MB-list guard is a *count* bound (366), not a *size* bound. `date.fromisoformat` is O(n) in the string length, and `board_calendar` re-parses `settings["calendar"]` on every call — per kanban/chainmap band (views.py:5997, 6913) and per gantt frame (views.py:3683, 3763). A hand-edited board with a 10 MB `add`/`drop` string costs ~13.7 ms per parse, re-done per band per frame; 366 such strings (or many project bands) freezes the TUI. | run "date.fromisoformat scale" (0.1 µs @ 10 chars → 13 720 µs @ 10 MB, linear); models.py:2189-2202 (`_calendar_dates` has no length guard, only `raw[:_MAX_DATES]`); models.py:2213-2226 re-parses each call | Length-cap each candidate string (e.g. `len(s) <= 10` for ISO dates) before `date.fromisoformat`, or cache the normalized parse; fix the class (the same O(n) parse sits in `parse_iso`). |
| E5-B4-2 | impl | MAJOR | The lazy `import holidays` is unguarded and unconditional. If `holidays` is missing or broken, the app *does* start (default swimlanes view computes no calendar), then crashes with a bare ImportError on the first gantt/kanban/chainmap render or the first `+`/`-` bump. Even a board with `countries: []` (no holidays wanted, LLR-5132.3) still runs the import and crashes. | run "no_holidays pytest": `test_app_starts_without_holidays` passed (view_mode=swimlanes, holidays not imported); `test_app_crashes_on_first_calendar_view` traceback shows ImportError from dates.py:213 → board_calendar → band_rule_facts → render_kanban → refresh_view; dates.py:213 does `import holidays` before the empty-code loop | Skip the import when `not codes`; wrap it in `try/except ImportError` returning `frozenset()` plus a one-time notice, or fail fast at startup with a clear message. |
| E5-B4-3 | impl | MAJOR | R-E3-15 (the E3-B4-1 MAJOR fix) was applied only to `test_holidays.py`/`test_holidays_app.py`. The re-baselined golden-frame tests (`test_gantt_polish`, C-2b frames in `test_chainmap`, TC-306 in `test_kanban_readable`, `milestone_row`/`marks_manager` goldens) use the fixed kg board TODAY 2026-09-30 and fixed-window oracles but do not freeze `models.date`, so `board_calendar` still reads the wall-clock year. Once `date.today().year >= 2028` the window becomes 2027..2036, the board's 2026 holidays drop out, and these tests fail on the holiday columns. | run "year-window probe": 2026-10-12 in prod holidays True @2026, False @2028; oracle (2020..2040) always True → disagreement from 2028; test_gantt_polish.py:234 (fixed oracle) vs models.py:2225 (`date.today()`) | Freeze `models.date` in the re-baselined golden tests (autouse fixture / conftest) per R-E3-15, or anchor their oracles to `date.today().year` symmetrically. |
| E5-B4-4 | impl | MINOR | Both caches are `@lru_cache(maxsize=None)`. `_board_holidays` is keyed `(codes, add, drop, year)`; `add`/`drop` are order-sensitive tuples up to 366 dates. The multi-board app accumulates one entry per distinct board setting with no eviction, so the ruling's "one entry per setting per year" growth bound is only per-board, not across boards. | run "cache probe": 24 entries after 20 distinct add tuples, `maxsize=None`; models.py:2205, dates.py:206 | Bound `maxsize` (e.g. 128) or clear per board switch. |
| E5-B4-5 | impl | MINOR | LLR-5133.5 has two arms — `countries` > 10 and `add`/`drop` > 366 — but only the `add` > 366 arm is tested (TC-5335). The `countries` > 10 bound is implemented (`_calendar_codes` `raw[:10]`) yet untested, and 02-test-cases-B4.md:61 marks the row "full". | test_holidays.py:312-327 (TC-5335, add only); no test matches a >10-countries list (grep across tests/) | Add a countries>10 test or re-mark LLR-5133.5/1 "partial". |
| E5-B4-6 | impl | MINOR | TC-5336's negative control ("iterate a string → RED") cannot fire: iterating the string `"2027-01-28"` yields 10 single chars, none a valid ISO date, so a string-iterating implementation still yields an empty `add` and the test stays GREEN. The test still catches "treat the whole string as one date", but not the documented reason. | 01-requirements.md:196 (NC "iterate a string → RED"); test_holidays.py:330-336 | Reword the NC to the bug it can actually catch, or use an `add` string that contains a readable ISO date substring. |
| E5-B4-7 | design-gap | MINOR | The notice writes `{"weekend": [5, 6], ...}` into settings (app.py:2806) but `board_calendar` never reads `weekend` — it is fixed to {5, 6} (models.py:2216). A hand-edited `weekend` value is inert dead data until incB5 reads it (R-E1-7). Record-only, by design. | app.py:2806 vs models.py:2213-2226; interfaces.md I-B4-1 | Record as deferred; either drop `weekend` from the stored setting until incB5, or note in the requirement that `weekend` is written-but-not-read in incB4. |

## Runs

Run 1 — year-window anchoring (E5-B4-3):
```
year 2026 -> 2026-10-12 in prod holidays: True
oracle (2020..2040) -> 2026-10-12 in oracle holidays: True
year 2028 -> 2026-10-12 in prod holidays: False
=> prod shading and oracle DISAGREE once wall clock year >= 2028
```

Run 2 — `date.fromisoformat` is O(n) in string length (E5-B4-1):
```
len=       10:          0.1 us/call
len=      100:          0.4 us/call
len=    10000:         10.9 us/call
len=   100000:        133.9 us/call
len=  1000000:       1654.0 us/call
len= 10000000:      13720.0 us/call
```
Plus: `board_calendar` warm with a 1.3M-entry `add`/`drop` list = 27.7 ms (count-bound holds); cache-warm re-parse at 366 dates = 40.5 µs/call.

Run 3 — missing `holidays` failure mode (E5-B4-2), via pytest:
```
test_app_starts_without_holidays PASSED   (view_mode=swimlanes, holidays NOT imported)
test_app_crashes_on_first_calendar_view  FAILED (by design: the crash is the evidence)
    ImportError: No module named 'holidays' (simulated)
    dates.py:213 import holidays
    -> models.py:2210 _board_holidays -> models.py:2226 board_calendar
    -> models.py:2239 project_calendar -> views.py:5997 band_rule_facts
    -> views.py:6108 _kanban_grouped -> views.py:6442 render_kanban
    -> views.py:8535 render_view -> app.py:4195 refresh_view -> app.py:4270 action_view
```
Library probe: `board_calendar` raised `ImportError` directly when `holidays` was absent.

Run 4 — hostile settings, bounded and lenient (no finding beyond E5-B4-1):
```
10MB-list board_calendar (cold): 182.6 ms, 71 holidays (import + compute, bounded)
'junk' / [1,2] / None / {'countries':'MX'} / {'add':'2027-01-28'} -> default MX+US, no crash
['DE','FR',7,'mx','US','MX','US'] -> DE+US only (233 holidays)
['2027-02-30','fri',5,'2027-01-28','2027-01-28'] -> only 2027-01-28
fromisoformat('20270128') -> 2027-01-28   (basic ISO format accepted; leniency, not a bug)
```

Run 5 — cache growth (E5-B4-4):
```
after 5 years: _board_holidays CacheInfo(hits=0, misses=5, maxsize=None, currsize=5)
after 20 distinct add tuples: CacheInfo(hits=1, misses=24, maxsize=None, currsize=24)
```

Run 6 — suite GREEN on the current date (year 2026):
```
tests/test_holidays.py tests/test_gantt_polish.py tests/test_cascade.py : 62 passed
tests/test_holidays_app.py tests/test_working_days_app.py             : 19 passed
tests/test_cascade_app.py                                             : 15 passed
```

## verdict: 0 BLOCKER, 3 MAJOR, 4 MINOR

## checks not run

- A live New-Year's-Eve soak (app left open across midnight): the `_tick` year-roll re-render was read (app.py:2975-2980) but not executed; E5-B4-3 rests on the year-window probe plus code read, not a wall-clock run.
- Full 4561-test suite: ran only the incB4 and re-baselined files (96 tests). The evidence file already records the full-suite result (12 failed, re-baselined to 5 pre-existing failures), which I did not re-run in ~21 minutes.
- A simulated 2028 run of `test_gantt_polish`/the golden tests through pytest: E5-B4-3 is shown by the probe (prod vs oracle disagree at year 2028) plus code read; I did not patch `models.date` and re-execute the full golden tests, because injecting a date patch into the snapshot's `tests/conftest.py` would write inside the tree.
- The `countries > 10` arm of LLR-5133.5 (E5-B4-5) and a re-marked partial: identified by code/grep, not by a new failing test (there is no such test to run).
- An actual 366×10 MB (3.6 GB) board file: E5-B4-1 is demonstrated at the single-string and 1.3M-entry scales; the full 366-huge-strings amplification is arithmetic on the measured per-parse cost, not a live run.

Full/partial re-check (card point 4): all 32 LLR + 5 HLR + 3 AT rows are marked "full"; every row but two is accurate. Two are wrong: LLR-5133.5/1 covers only the `add`>366 arm (E5-B4-5, should be "partial"), and LLR-5133.6/1 (TC-5336) is marked full but its named negative control cannot fail (E5-B4-6). The earlier "24% of a pilot's cases changed" pattern did not recur here — the change is two rows, not a broad re-mark.
