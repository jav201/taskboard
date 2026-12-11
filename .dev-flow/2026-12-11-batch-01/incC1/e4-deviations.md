# incC1 — E4 deviations and integration rulings

The implementer and tester are DeepSeek v4 Pro (Hermes), each in its own worktree from
`32062a1`. The integrator is Opus 5.5.

## The implementer's deviations from the graph (`evidence/e4-implementer-handback.md`)

1. `staged_calendar` also sorts the `add`/`drop` dates. **Accepted:** the rows show dates
   ascending, and `x` removes by staged index, so the two orders must agree.
2. `render_setup` draws the calendar rows with a local `cal_row` helper. **Accepted:** the shared
   `row()` caps labels at 24 columns, and `Nov 25 2027 (United States)` is 28.
3. `_on_setup_date_added(group, value)`: the group was added as the first argument.
   **Reverted to the graph's signature at integration:** `_on_setup_date_added(value, group=None)`.
   The prompt is modal, so with no group the handler takes it from the cursor's row. The prompt
   passes `group=` by keyword. This made TC-5521 and TC-5523, which call the seam as the graph
   pins it, reach the handler.
4. The notices are toasts titled `Calendar`, with warning severity and `markup=False`.
   **Accepted:** the house style. The requirements pin only the text.

## The tester's defects fixed at integration (`tests/test_setup_calendar.py`)

- `_render_setup` returned rich `Text`, and three tests called `.index`/`.splitlines` on it
  (TC-5502, TC-5506, TC-5507). It now returns `.plain`.
- `_type_date` queried the prompt after a single pause. A pushed screen mounts over more than one
  idle cycle, so the helper now waits for `#f-text`, up to ten pauses.
- TC-5516 and TC-5517 typed the second date at the fixed row of `not a day off`. After one date
  is added above, that group moves down a row (I-C1-4), so they now use `ROW_NOT + len(add)`.
- TC-5521 and TC-5523 read `app._notifications` right after calling the handler. A notice is
  posted to the app loop, so the tests now pause first.
- TC-5534 never moved the cursor to the calendar section. It now sets section 3.

None of these weakens an assertion. Each fix makes the test reach the behaviour its requirement
names.

## Result

`evidence/green-integrated.txt`: 227 passed. The set is incC1's 36 tests, the Setup tests, the
law guards (`test_english`, `test_markup_census`, `test_markup_sites`, `test_keymap`,
`test_view_survival`), and the batch-2 holiday and working-day suites.
The RED transcript on the base tree is in `evidence/e4-tester-handback.md`.
