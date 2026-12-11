# Code-Wire prototype — incB4 group G1 (dates.py, models.py, pyproject.toml, requirements.txt) — the holiday set

Only the differences from `graph-baseline-B4.cw.md`. Provides I-B4-2; reads I-B4-1 (the setting shape). TODAY Wednesday 2026-12-09; every expected date is in `examples/examples.json` (holidays 0.110).

## Nodes

national_holidays
req: LLR-5131.1, LLR-5132.2
in: tuple[str, ...] codes; int first_year; int last_year
out: frozenset[date] days
func: NEW (I-B4-2), the only importer of `holidays` (R-E1-14), imported lazily inside the function so an app start that computes no calendar pays nothing (R-E3-17); `functools.lru_cache`d; the union over the codes that are among MX, US, DE, IN, CZ of `holidays.country_holidays(code, years=range(first_year, last_year + 1)).keys()` (no subdivision, observed days kept); other codes are skipped, never passed to the package
module: taskboard/dates.py
examples: (TC-5311) (("MX", "US"), 2025, 2034) holds 2027-02-01 and 2027-11-25, not 2027-10-04 nor 2027-03-29
examples: (TC-5322) (("DE",), …) holds 2027-03-29; (("IN",), …) holds 2027-10-29 and not 2027-11-25; (("CZ",), …) holds 2027-07-06
examples: (TC-5333) (("XX",), …) → empty

board_calendar
req: LLR-5131.1, LLR-5131.2, LLR-5131.3, LLR-5131.4, LLR-5132.1, LLR-5132.2, LLR-5132.3, LLR-5133.1, LLR-5133.2, LLR-5133.3, LLR-5133.4, LLR-5133.5, LLR-5133.6
in: Board board
out: Calendar cal
func: CHANGED. Reads `board.settings.get("calendar")` leniently. Not a dict → the default. `countries`: absent or not a list → ("MX", "US"); a list → its first 10 entries kept when they are exact strings among the five codes, de-duplicated in order (`[]` → none). `add` and `drop`: not a list → empty; else their first 366 entries kept when each is a `str` that `date.fromisoformat` reads (anything else skipped). holidays = `national_holidays(codes, today.year - 1, today.year + 8)` ∪ add − drop, where today is `date.today()`. The result is cached by the NORMALIZED key `(codes tuple, add tuple, drop tuple, today.year)` — tuples of the kept entries in their order, never the raw JSON lists — so equal settings share one entry and a render builds it once (R-E3-19). Weekend stays {5, 6} (incB5 reads `weekend`)
module: taskboard/models.py
examples: (TC-5311) no setting → 2027-02-01 and 2027-11-25 non-working
examples: (TC-5312) default: `add_workdays(2027-01-29, 1)` → 2027-02-02; from 2027-11-24 → 2027-11-26; `workdays_between(2027-01-29, 2027-02-03)` → 2
examples: (TC-5313) add ["2027-01-28"], drop ["2027-02-01"] → from 2027-01-27 → 2027-01-29; from 2027-01-29 → 2027-02-01
examples: (TC-5314) 2036-01-01 working by default; non-working with add ["2036-01-01"]
examples: (TC-5321) `{"weekend": [5, 6]}` → MX and US
examples: (TC-5322) ["MX", "US", "DE"] → from 2027-03-25 → 2027-03-30; ["IN"] → 2027-10-29 non-working, 2027-11-25 working
examples: (TC-5323) [] → 2027-02-01 working
examples: (TC-5331) "junk", [1, 2], null → the default
examples: (TC-5332) "MX", {"MX": 1}, 5 → MX and US
examples: (TC-5333) ["DE", "FR", 7, "mx", "US"] → DE and US; ["XX"] → none
examples: (TC-5334) add ["2027-02-30", "fri", 5, "2027-01-28"] → only 2027-01-28
examples: (TC-5335) add of 400 dates whose 367th is 2027-02-03 → 2027-02-03 working
examples: (TC-5336) "add": "2027-01-28" → 2027-01-28 working

dependencies
req: HLR-5131
in: str spec
out: str spec
func: CHANGED: `pyproject.toml` `dependencies` gains `"holidays>=0.110"`; `requirements.txt` gains the same line
module: pyproject.toml
examples: `pip install -e .` in a clean venv pulls holidays and python-dateutil

## Entities

[Interface: national_holidays (I-B4-2)]
desc: `national_holidays(codes, first_year, last_year) -> frozenset[date]`, cached, the only importer of `holidays`

## Edges

board_calendar ──▶ national_holidays
