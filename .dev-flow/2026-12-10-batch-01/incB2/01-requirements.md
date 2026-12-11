# Requirements — taskboard — incB2, date words with refusal (batch 2026-12-10-batch-01)

E1 rulings: `.dev-flow/2026-12-10-batch-01/00-e1-rulings.md`

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5111, HLR-5111..5112, LLR-5111.n..5112.n, AT-5111..5113.
> - Test cases: LLR-5111.n → TC-(5220+n); LLR-5112.n → TC-(5240+n).
>
> Base: `cb239a1` (branch `feat/ux-a-batch2`). Commission: `COMMISSION.md` (incB2). Plan:
> `PLAN-A.md` §2 A3 (`fri`, `+3d`, `+2w`, `jan 11`, `eom`; «no junk date reaches disk; no
> golden frame moves»). Verdict: P3, date words (`VERDICT.md`).

## 1. Scope

**In:**
- The start and due fields of the task dialog (`TaskModal._save`, `modals.py:1353`).
- The start and due fields of the project dialog (`ProjectModal._save`, `modals.py:1460`).
- A new pure module `taskboard/dates.py` that reads a date word.

**Not in:**
- Date arithmetic: moves, cascades, gaps.
- Working days (incB3): no `wd` word in this increment.
- The calendar picker (`CalendarModal`): it already returns `YYYY-MM-DD`.
- Labels and placeholders: no visible chrome changes (R-E1-4).
- Board loading: a junk date already on disk keeps loading leniently, as on base.
- Spanish words and full weekday names.

**Definitions.**
- *Date field:* the `#f-start` and `#f-due` inputs of the task dialog and of the project
  dialog.
- *Today:* the local calendar date when the dialog is saved.
- *Field name:* `start` for `#f-start`, `due` for `#f-due`.
- *Date words* (any letter case, leading and trailing spaces ignored):
  - `YYYY-MM-DD`: an ISO date.
  - `mon` `tue` `wed` `thu` `fri` `sat` `sun`: a weekday.
  - `+<N>d` and `+<N>w`, where `<N>` is 1 to 3 ASCII digits: N days or N weeks.
  - `<mon> <D>`: a month `jan` … `dec`, one or more spaces, and a day of 1 or 2 ASCII
    digits.
  - `eom`: the end of the month.
- *Refusal notice* (exact):
  `Not a date: <field> "<text>" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`.
- *Short refusal notice* (exact):
  `Not a date: <field> — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`.

## 2. Source user story

- **US-5111.** As the owner, I want to type `fri`, `+2w` or `jan 11` in a date field instead
  of an ISO date, and I want a mistyped date refused on the spot, so that dates are fast to
  enter and no unreadable date is ever saved to a board.

## 3. High-level requirements

### HLR-5111 — a date field reads date words
- **Traceability:** US-5111 · COMMISSION incB2 · PLAN-A A3 · VERDICT P3 · R-E1-3. Amends LLR-001.3 (R-E1-5).
- **Statement:** The system shall store a date field's date word as the date it names, in the form `YYYY-MM-DD`.
- **Validation:** `test` — `read_date_word` (layer 0) and the two dialogs' save (pilot).
- **Numeric pass threshold:** all LLR-5111.n thresholds.
- **Acceptance test(s):** AT-5111, AT-5112.
- **Negative control:** store the field text unread (base): TC-5221 RED.

### HLR-5112 — a date field refuses anything else
- **Traceability:** US-5111 · COMMISSION incB2 · PLAN-A A3 ("no junk date reaches disk") · R-E1-3, R-E1-4.
- **Statement:** The system shall refuse a date field whose text is neither empty nor a date word, and save nothing from that dialog.
- **Validation:** `test` — the two dialogs (pilot) and the board file bytes.
- **Numeric pass threshold:** all LLR-5112.n thresholds.
- **Acceptance test(s):** AT-5113.
- **Negative control:** store the text as typed (base): TC-5241 RED.

## 4. Low-level requirements

### 4.1 Reading (HLR-5111)

TODAY for every threshold below is Wednesday 2026-12-09 unless stated.

- **LLR-5111.1 — Event.** When a dialog is saved with an ISO date that names a real calendar
  day in a date field, the system shall store that date.
  - Threshold: `2026-01-31` → `2026-01-31`; `2028-02-29` → `2028-02-29`; 2/2.
  - *NC:* store the field text without reading it (base) → `2026-1-31` is stored: RED.
    (TC-5221)
- **LLR-5111.2 — Event.** When a dialog is saved with a weekday word in a date field, the
  system shall store the first date after today that falls on that weekday.
  - Threshold: `fri` → `2026-12-11`; `wed` → `2026-12-16` (never today); `MON` →
    `2026-12-14`; 3/3.
  - *NC:* count from today inclusive → `wed` gives `2026-12-09`: RED. (TC-5222)
- **LLR-5111.3 — Event.** When a dialog is saved with `+<N>d` in a date field, the system
  shall store the date N days after today.
  - Threshold: `+3d` → `2026-12-12`; `+0d` → `2026-12-09`; `+999d` → `2029-09-03`; 3/3.
  - *NC:* add N weeks → `+3d` gives `2026-12-30`: RED. (TC-5223)
- **LLR-5111.4 — Event.** When a dialog is saved with `+<N>w` in a date field, the system
  shall store the date 7×N days after today.
  - Threshold: `+2w` → `2026-12-23`; `+1W` → `2026-12-16`; 2/2.
  - *NC:* add N days → `+2w` gives `2026-12-11`: RED. (TC-5224)
- **LLR-5111.5 — Event.** When a dialog is saved with `<mon> <D>` in a date field, the system
  shall store the existing date with that month and day that is nearest to today, the later
  one when two are equally near.
  - Threshold:
    - `jan 11` → `2027-01-11`;
    - `dec 1` → `2026-12-01`;
    - `jun 9` → `2027-06-09` (182 days ahead beats 183 back);
    - TODAY 2027-12-01, `jun 1` → `2028-06-01` (183 days either way: the later);
    - `feb 29` → `2028-02-29`;
    - `Jan  11` → `2027-01-11`;
    - 6/6.
  - *NC:* always take this year → `jan 11` gives `2026-01-11`: RED. (TC-5225)
  - Examples computed by `incB2/examples/compute_examples.py` (`examples.json`).
- **LLR-5111.6 — Event.** When a dialog is saved with `eom` in a date field, the system shall
  store the last day of today's month.
  - Threshold: `eom` → `2026-12-31`; TODAY 2027-02-10 → `2027-02-28`; 2/2.
  - *NC:* return the first day of the next month → `2027-01-01`: RED. (TC-5226)
- **LLR-5111.7 — Event.** When a dialog is saved with an empty or spaces-only date field, the
  system shall store no date for that field, as on the base.
  - Threshold: `""` and `"   "` → `None`; 2/2.
  - *NC:* refuse an empty field → the dialog stays open: RED. (TC-5227)
- **LLR-5111.8 — Ubiquitous.** The system shall read a date word regardless of its letter
  case and of leading and trailing spaces.
  - Threshold: `  FRI `, `Eom`, `+2W` read as `fri`, `eom`, `+2w`; 3/3.
  - *NC:* match case-sensitively → `FRI` refused: RED. (TC-5228)

### 4.2 Refusal (HLR-5112)

- **LLR-5112.1 — Unwanted.** If a date field's text is not empty and is not a date word, then
  the system shall keep the dialog open and store nothing.
  - Threshold: `junk`, `friday`, `+3`, `-3d`, `2026-1-31`, `jan`, `11 jan`, `+1000d` → the
    dialog stays open and the board file is byte-identical; 8/8.
  - *NC:* store the text as typed (base) → `junk` reaches disk: RED. (TC-5241)
- **LLR-5112.2 — Unwanted.** If a date field's text is refused, then the system shall show the
  refusal notice with the field name and the text as typed, without its leading and trailing
  spaces.
  - Threshold: due `junk` → `Not a date: due "junk" — use fri, +3d, +2w, jan 11, eom or
    YYYY-MM-DD`; 1/1.
  - *NC:* a generic `Invalid input` → RED. (TC-5242)
- **LLR-5112.3 — Unwanted.** If a refused text is longer than 32 characters or holds a control
  character, then the system shall show the short refusal notice.
  - Threshold: 33 × `x` → the short notice; `ab\x1b[2Jcd` → the short notice with no ESC
    character in it; 2/2.
  - *NC:* always echo the text → the 33-character text, or the ESC, in the notice: RED.
    (TC-5243)
- **LLR-5112.4 — Unwanted.** If a date field's text has a date word's shape but names a day
  that does not exist, then the system shall refuse it as in LLR-5112.1.
  - Threshold: `2026-02-30`, `feb 30`, `apr 31`, `jan 0`, `2026-13-01` → refused; 5/5.
  - *NC:* clamp to the month's last day → `feb 30` stored as `2026-02-28`: RED. (TC-5244)
- **LLR-5112.5 — Unwanted.** If a date field's text holds a character outside printable ASCII,
  then the system shall refuse it as in LLR-5112.1.
  - Threshold: `+３d` (full-width 3), `ｆri`, `fri​` → refused; 3/3.
  - *NC:* read Unicode digits with `int()` → `+３d` stored as `2026-12-12`: RED. (TC-5245)
- **LLR-5112.6 — Unwanted.** If a date field's text is refused, then the system shall move the
  focus to that field.
  - Threshold: due `junk` → the focused widget is `#f-due`; 1/1.
  - *NC:* leave the focus where it was → RED. (TC-5246)
- **LLR-5112.7 — Unwanted.** If both date fields of a dialog are refused, then the system shall
  report and focus the start field.
  - Threshold: start `aa`, due `bb` → notice names `start "aa"`, focus `#f-start`; 1/1.
  - *NC:* check the due field first → the notice names `due`: RED. (TC-5247)

## 5. Acceptance tests (black-box, through keys)

- **AT-5111** — the task dialog reads words. On a fixture board with TODAY 2026-12-09, open
  the new-task dialog with its shipped key:
  - type a title, `fri` in start and `+2w` in due, and save with Enter;
  - the saved task has start `2026-12-11` and due `2026-12-23`;
  - every view frame of the rest of the board is unchanged.
  - Covers LLR-5111.2, .4, HLR-5111.
- **AT-5112** — the project dialog reads words. Open the project dialog on a project, type
  `jan 11` in due and `eom` in start, and save. The project stores `2027-01-11` and
  `2026-12-31`. Covers LLR-5111.5, .6.
- **AT-5113** — refusal in place. In the task dialog, type `junk` in due and save:
  - the dialog stays;
  - the notice is the exact refusal text;
  - the focus is on due;
  - the board file is byte-identical.
  - Then type `fri` and save: the task is stored.
  - Covers LLR-5112.1, .2, .6.

## 6. Slice of functions to change (verified at file:line on `cb239a1`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | dates.py (new) | `read_date_word(text, today) -> date \| None` | new, pure: `None` for empty, a `date` for a date word; raises `DateWordError` otherwise | LLR-5111.1–.8; LLR-5112.1, .4, .5 |
| 2 | dates.py (new) | `refusal_notice(field, text) -> str` | new, pure: the full or short notice | LLR-5112.2, .3 |
| 3 | modals.py | `DatePickerMixin._read_dates()` (new method on the shared mixin, `modals.py:382`) | new: read start then due; on the first refusal notify (`markup=False`), focus that input and return `None`; else return the two ISO strings or `None` | LLR-5112.1, .2, .6, .7 |
| 4 | modals.py | `TaskModal._save` (`1353-1382`) | changed: use `_read_dates()`; return without dismissing on refusal | HLR-5111, HLR-5112 |
| 5 | modals.py | `ProjectModal._save` (`1460-1470`) | changed: the same | HLR-5111, HLR-5112 |

**Count:** 5 functions in 2 source files. The `dates.py` interface is used later by incB3
and incB4, so E3 runs (the dev-flow rule: an interface a later increment uses).

## 7. Counts

2 HLR, 15 LLR, 3 AT; 2 source files.

## 8. Rulings applied

R-E1-3, R-E1-4, R-E1-5 (see `00-e1-rulings.md`).
