# Code-Wire prototype — incB2 — date words with refusal

Only the differences from `graph-baseline-B2.cw.md` (`cb239a1`). New module `taskboard/dates.py` (pure, stdlib only) with three nodes; one new mixin method; two changed saves. TODAY is Wednesday 2026-12-09 unless stated; the examples are the thresholds of `01-requirements.md`, computed by `examples/compute_examples.py`.

## Nodes

DateWordError
req: LLR-5112.1, LLR-5112.4, LLR-5112.5
in: str text
out: DateWordError error
func: NEW. A `ValueError` subclass raised by `read_date_word` for a text that is not empty and is not a date word; it carries nothing but the message `not a date word`, so the caller builds the notice from the field's own text
module: taskboard/dates.py
examples: (TC-5241) `junk` → raised

read_date_word
req: LLR-5111.1, LLR-5111.2, LLR-5111.3, LLR-5111.4, LLR-5111.5, LLR-5111.6, LLR-5111.7, LLR-5111.8, LLR-5111.9, LLR-5112.1, LLR-5112.4, LLR-5112.5, LLR-5112.8
in: str text; date today
out: date? day
func: NEW, pure (I-B2-1); the verdicted engine's grammar (R-E3-1, `prototypes/ux_revamp/engine.py::_read_date`). `w = " ".join(text.lower().split())`; empty → None. Any character outside printable ASCII (`' ' <= ch <= '~'`) → DateWordError, before matching. Then exactly one form, `re.fullmatch` with ASCII-only classes (`[0-9]`, never `\d`): `today`; `tomorrow` (+1 day); `eom` (the last day of today's month); `\+([0-9]{1,4})([dw])` (N days, or 7N days); `[0-9]{4}-[0-9]{2}-[0-9]{2}` (`date.fromisoformat`); a weekday full or 3-letter → today + ((k - today.weekday()) % 7 or 7); `([a-z]+) ([0-9]{1,2})` or `([0-9]{1,2}) ([a-z]+)` with a month full or 3-letter → `date(today.year + ((m, d) < (today.month, today.day)), m, d)` (the year settled before the day is checked). Any other text → DateWordError. A `ValueError` or `OverflowError` from date construction or arithmetic → DateWordError. A result more than 7320 days (366 × 20) from today → DateWordError. Calendar arithmetic only: no weekend, holiday or working-day input (R-E3-2)
module: taskboard/dates.py
examples: (TC-5221) `2026-01-31` → 2026-01-31; `2028-02-29` → 2028-02-29
examples: (TC-5222) `fri` and `friday` → 2026-12-11; `wed` → 2026-12-16; `MON` → 2026-12-14
examples: (TC-5223) `+3d` → 2026-12-12; `+1000d` → 2029-09-04
examples: (TC-5224) `+2w` → 2026-12-23; `+1W` → 2026-12-16; `+999w` → 2046-01-31
examples: (TC-5225) `jan 11`, `11 jan`, `January 11`, `Jan  11` → 2027-01-11; `dec 9` → 2026-12-09; `dec 1` → 2027-12-01; TODAY 2027-12-01 `feb 29` → 2028-02-29
examples: (TC-5226) `eom` → 2026-12-31; TODAY 2027-02-10 → 2027-02-28
examples: (TC-5227) `""` and `"   "` → None
examples: (TC-5228) `  FRI ` → 2026-12-11; `Eom` → 2026-12-31
examples: (TC-5229) `today` → 2026-12-09; `tomorrow` → 2026-12-10
examples: (TC-5241) `junk`, `+3`, `-3d`, `2026-1-31`, `jan`, `+10000d`, `next fri`, `sept 3` → DateWordError
examples: (TC-5244) `2026-02-30`, `feb 30`, `apr 31`, `jan 0`, `2026-13-01`, `feb 29` (TODAY 2026-12-09 and 2027-02-10) → DateWordError
examples: (TC-5245) `+３d`, `ｆri`, `fri` + U+200B → DateWordError
examples: (TC-5248) `+9999d`, `+1046w`, `2050-01-01`, `2000-01-01` → DateWordError; `+999w` with today 9999-01-01 → DateWordError (never OverflowError)

refusal_notice
req: LLR-5112.2, LLR-5112.3
in: str field; str text
out: str notice
func: NEW, pure (I-B2-2). `text` is stripped of leading and trailing spaces. When it is at most 32 characters and holds no control character (category Cc), returns `Not a date: <field> "<text>" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`; otherwise returns `Not a date: <field> — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`. Plain text, never markup: the caller notifies with `markup=False` (LLR-5112.2, R-E3-6)
module: taskboard/dates.py
examples: (TC-5242) (`due`, `junk`) → `Not a date: due "junk" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`; (`due`, `[red]x[/red]`) → the notice holds `[red]x[/red]` verbatim
examples: (TC-5243) (`due`, 33 × `x`) → `Not a date: due — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`; (`due`, `ab` ESC `[2Jcd`) → the short notice, no ESC in it

DatePickerMixin._read_dates
req: LLR-5112.1, LLR-5112.2, LLR-5112.6, LLR-5112.7
in: DatePickerMixin self
out: tuple[str?, str?]? dates
func: NEW. Reads `#f-start` then `#f-due` with `read_date_word(value, date.today())`. On the first DateWordError it notifies `refusal_notice(<field name>, value)` (severity `warning`, `markup=False`), focuses that input and returns None. Otherwise returns `(start_iso, due_iso)`, each `date.isoformat()` or None
module: taskboard/modals.py
examples: (TC-5246) due `junk` → None, notice for `due "junk"`, focus `#f-due`
examples: (TC-5247) start `aa`, due `bb` → None, notice names `start "aa"`, focus `#f-start`
examples: start `fri`, due `+2w` → (`2026-12-11`, `2026-12-23`)

TaskModal._save
req: LLR-5111.1, LLR-5111.7, LLR-5112.1
in: TaskModal self
out: None
func: CHANGED. Calls `self._read_dates()` first, after `_lift_pen`; on None it returns without dismissing (the dialog stays, nothing is saved); otherwise `start_date` and `due_date` in the dict are the two returned values. Every other field as on base
module: taskboard/modals.py
examples: (AT-5111) title `x`, start `fri`, due `+2w` → dismissed with `start_date` `2026-12-11`, `due_date` `2026-12-23`
examples: (AT-5113) due `junk` → not dismissed; board file byte-identical

ProjectModal._save
req: LLR-5111.1, LLR-5111.7, LLR-5112.1
in: ProjectModal self
out: None
func: CHANGED. The same as `TaskModal._save`: `_read_dates()` first, return on None, else the two values
module: taskboard/modals.py
examples: (AT-5112) due `jan 11`, start `eom` → `due_date` `2027-01-11`, `start_date` `2026-12-31`

## Entities

[Interface: read_date_word (I-B2-1)]
desc: `read_date_word(text: str, today: date) -> date | None`, raising `DateWordError`. Pure, stdlib only, calendar arithmetic only (R-E3-2). incB3 adds working-day functions BESIDE it in `dates.py`, each taking a calendar argument (weekend, holidays); incB4 fills the holidays. Neither changes this signature, and no `wd` date word is added, so the refusal notice stays as pinned

[Interface: refusal_notice (I-B2-2)]
desc: `refusal_notice(field: str, text: str) -> str` — the exact notice text, plain (never markup)

## Edges

DatePickerMixin._read_dates ──▶ read_date_word
DatePickerMixin._read_dates ──▶ refusal_notice
TaskModal._save ──▶ DatePickerMixin._read_dates
ProjectModal._save ──▶ DatePickerMixin._read_dates
read_date_word ──▶ DateWordError
