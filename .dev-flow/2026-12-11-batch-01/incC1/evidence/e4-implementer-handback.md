Implementation complete and verified. Here is the hand-back.

## Deviations from the graph

1. `staged_calendar` also sorts the `add`/`drop` date tuples (the graph/interface only pins re-sorting the codes by `HOLIDAY_CODES` index). Why: the section must show date rows in ascending order (LLR-5402.3) and `x`/remove indexes the staged list directly, so display order and staged order must agree or a cursor row could remove the wrong date.
2. `render_setup` draws the calendar rows with a local `cal_row` helper instead of the shared `row()` helper. Why: `row()` caps the label at 24 columns and a dropped-date tag like `Nov 25 2027 (United States)` is 28 chars — the full `<Mon D YYYY> (Country)` text was truncated, failing LLR-5402.5.
3. `_on_setup_date_added` takes a `group` (`"add"`/`"drop"`) captured at prompt-open time, where the graph node lists only `value` as input. Why: the prompt is modal and the handler must know which list the `a` was pressed on.
4. Calendar notices are toasts with `title="Calendar", severity="warning", markup=False` (and the typed-date refusal `severity="warning", markup=False`); the requirements pin the exact notice text but not title/severity, so I matched the house style.

## Examples — node by node (all held unless marked)

Interpreter: `/home/javierg/github/taskboard/.venv/bin/python`, run from the worktree root, `HOME` set to a temp dir, `taskboard.__file__ = /home/javierg/github/taskboard-wt/c1-impl/taskboard/__init__.py`.

COUNTRY_NAMES (G1, TC-5507/5510): `COUNTRY_NAMES` = `{'MX': 'Mexico', 'US': 'United States', 'DE': 'Germany', 'IN': 'India', 'CZ': 'Czech Republic'}`; MX→Mexico, US→United States. held.

staged_calendar (G1, TC-5527/5528): no-cal → `(('MX','US'),(),())`; `{"calendar":7}` → `(('MX','US'),(),())`; `["XX","US","MX","US"]` → `('MX','US')`; `["US","MX"]` → `('MX','US')`; `add:["banana","2027-01-28",123]` → `(date(2027,1,28),)`. held.

calendar_setting (G1, TC-5529): `({},("US","DE"),(1-28,1-27),(2-1))` → `{'weekend':[5,6],'countries':['US','DE'],'add':['2027-01-27','2027-01-28'],'drop':['2027-02-01']}`; `("US","CZ","DE")` → `['US','DE','CZ']`; non-dict `old=7` → default; `old` with `counters`/`note` → both kept, `add`/`drop` written `[]`. held.

_stage_setup_state (G2, TC-5527): default board → `state["calendar"] == {'countries':['MX','US'],'add':[],'drop':[]}`. held.

_setup_cursor_item (G2, TC-5534): default board, calendar section → `('calendar', 0, 9)`; preview is not among the 9 rows (drawn as a plain line). held.

action_setup_section (G2, TC-5503): tab×3 → section 3 (calendar), tab×4 → section 0 (team). held.

action_setup_toggle (G2, TC-5511/5512/5536): space on MX `['MX','US']`→`['US']`→`['MX','US']`; DE → `['MX','US','DE']`; space on `working days` → no change; MX+US both off → `[]`, no warning. held.

action_setup_add (G2, TC-5516): `a` on `own days off` group (row 6) opens `TextPrompt`. held.

_on_setup_date_added (G2, TC-5517/5518/5520/5521/5522/5523): `2027-01-28` → staged `[date(2027,1,28)]`; empty/cancel → nothing; `banana` → `Not a date: date "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, no row; full 366 list + `2027-01-01` → `Calendar: at most 366 dates in a list`, list stays 366; duplicate `2027-01-28` → `Calendar: Jan 28 2027 is already listed`; `2027-02-01` dropped then added to `own days off` → moves (add `[2027-02-01]`, drop `[]`); move into a full list → refused, both unchanged. held.

action_setup_remove (G2, TC-5519): `x` on `Jan 28 2027` row → removed. held.

action_setup_save (G2, TC-5529/5526): staged edits leave `board.settings` unchanged until `ctrl+s`; after `ctrl+s` the file holds `{'weekend':[5,6],'countries':['US','DE'],'add':['2027-01-27','2027-01-28'],'drop':['2027-02-01']}`. held. `esc` (LLR-5406.5) leaves the file byte-identical: held.

action_setup_edit (G2, TC-5513): `↵` on MX flips `['MX','US']`→`['US']`; `↵` on `own days off` group opens the prompt; `↵` on `working days` does nothing; cancel stages nothing. held.

render_setup (G2, TC-5501/5502/5506/5507/5508/5509/5510/5531/5532/5533/5535): header `SETUP · team · projects · roster · calendar`; `roster` before `calendar`; `working days` + `Mon–Fri`; five country rows (Mexico/United States on, Germany/India/Czech Republic off); `own days off`/`not a day off` headings; `counters` + `calendar days` (inert); preview default `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15`; MX-only `next off: Dec 25 · Jan 1 · Feb 1 · Mar 15 · Sep 16`; all-off `next off: none`; `+2027-03-04` `next off: Mar 4`; tags `Feb 1 2027 (Mexico)`, `Nov 25 2027 (United States)`, `Oct 4 2027` (no tag), `Dec 25 2027 (Mexico)`, `May 8 2027 (Czech Republic)`. All held.

## Law-guard run tail

Command: `PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_setup_help.py tests/test_sync_fields.py tests/test_view_survival.py tests/test_keymap.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py`

```
........................................................................ [ 50%]
......................................................................   [100%]
142 passed in 140.55s (0:02:20)
```

No test pins the old 3-section Setup, so no test-related deviation. Also ran `tests/test_holidays_app.py tests/test_working_days_app.py tests/test_working_days.py` as a regression sanity check: 31 passed.

Files changed (only my group's four): `taskboard/dates.py`, `taskboard/models.py`, `taskboard/app.py`, `taskboard/views.py`. Git state untouched (no commit/add/checkout).
