# Test cases — incD5, the typed-date echo (batch 2026-12-11-batch-02)

Requirements: `01-requirements.md` (US-5505 · HLR-5541..5546 · LLR-5541.1–5546.3 · AT-5541..5544).
Tests: `tests/test_date_echo.py` (TC-5861..TC-5884) and `tests/test_date_echo_app.py` (the four
black-box ATs, real keys on `TaskboardApp`). Every expected date, echo line, tone, notice and
placeholder is read from `incD5/examples/examples.json` (produced by `examples/compute_examples.py`);
none is retyped by hand. TODAY is the requirements' fixed Friday 2026-12-11, taken from
`examples.json` `today`.

Layer split. Every case is driven through Textual's pilot (TCs: `app.run_test` over a board file
under `tmp_path`; ATs: the same, pressing the shipped keys) and the echo is read off the PAINTED
screen (`app.screen._compositor.render_strips`), on the dialog's own key-line row — `#task-keys` in
the task dialog, `.modal-keys` in the project dialog — never off the widget's attribute, so a line
that is set but not painted fails. No test imports `modals.date_echo`/`echo_line` or any other new
name: the file collects on the base tree, and every echo arm fails RED on its own there (the shipped
dialogs write no echo into their key lines, the project dialog's date fields still carry `optional`,
and the task dialog's key line never stops showing its keys). The save arms (TC-5876, TC-5878 and
TC-5877's refusal step) are regression PINS, not RED-on-base: the incB2 save already reads the
resolved date and already refuses an unreadable one, so they pass on base by design and go RED only
if the echo is wired into the save; TC-5877 is still RED as a whole because its last arm asserts the
echo on the line. A board whose settings carry no `calendar` (the default board) toasts the incB4
landing notice at start; its overlay would cover the right end of the 44-cell examples line, so the
tests clear the notifications after mount (`app.clear_notifications()`), as `tests/test_links.py`
does. The clipboard is never read or written for real: the hostile-paste arms stub
`taskboard.modals.grab_clipboard_text`, the one seam the requirements name.


## HLR rows — the acceptance test each high-level requirement is verified by

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-5541/1 | AT-5541 | test_AT_5541_the_echo_while_typing | full |
| HLR-5542/1 | AT-5542 | test_AT_5542_the_calendar_is_the_dialogs | full |
| HLR-5543/1 | AT-5541 | test_AT_5541_the_echo_while_typing | partial |
| HLR-5543/2 | AT-5544 | test_AT_5544_a_hostile_paste_into_a_date_field | partial |
| HLR-5544/1 | AT-5541 (project dialog) | test_AT_5541_the_echo_while_typing | full |
| HLR-5545/1 | AT-5543 | test_AT_5543_the_examples_and_the_save_untouched | full |
| HLR-5546/1 | AT-5543 | test_AT_5543_the_examples_and_the_save_untouched | partial |
| HLR-5546/2 | AT-5544 | test_AT_5544_a_hostile_paste_into_a_date_field | partial |

## LLR rows — one per alternative of the requirement's threshold

| requirement | example id | test name | full or partial |
|---|---|---|---|
| LLR-5541.1/1 | TC-5861 · `line.start.fri.board` | test_TC_5861_the_echo_is_the_key_line | full |
| LLR-5541.1/2 | TC-5861 · *(the shipped keys, no `start →`)* | test_TC_5861_the_echo_is_the_key_line | full |
| LLR-5541.1/3 | TC-5861 · `line.start.fri.board` (project dialog) | test_TC_5861_the_echo_is_the_key_line | full |
| LLR-5541.1/4 | TC-5861 · *(the shipped keys, project dialog)* | test_TC_5861_the_echo_is_the_key_line | full |
| LLR-5541.2/1 | TC-5862 · `line.start.f.board` | test_TC_5862_the_echo_follows_every_keystroke | full |
| LLR-5541.2/2 | TC-5862 · `line.start.fr.board` | test_TC_5862_the_echo_follows_every_keystroke | full |
| LLR-5541.2/3 | TC-5862 · `line.start.fri.board` | test_TC_5862_the_echo_follows_every_keystroke | full |
| LLR-5541.2/4 | TC-5862 · `line.start.frix.board` | test_TC_5862_the_echo_follows_every_keystroke | full |
| LLR-5541.2/5 | TC-5862 · `line.start.fri.board` (after one backspace) | test_TC_5862_the_echo_follows_every_keystroke | full |
| LLR-5541.3/1 | TC-5863 · `line.start.fri.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.3/2 | TC-5863 · `line.start.+3d.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.3/3 | TC-5863 · `line.start.jan 11.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.3/4 | TC-5863 · `line.start.eom.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.3/5 | TC-5863 · `line.start.today.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.3/6 | TC-5863 · `line.start.2026-12-28.board` | test_TC_5863_a_date_word_echoes_day_mon_d | full |
| LLR-5541.4/1 | TC-5864 · `line.start.fri.board` | test_TC_5864_the_line_names_the_focused_field | full |
| LLR-5541.4/2 | TC-5864 · `line.due.banana.board` | test_TC_5864_the_line_names_the_focused_field | full |
| LLR-5541.4/3 | TC-5864 · `line.start.fri.board` (back to start) | test_TC_5864_the_line_names_the_focused_field | full |
| LLR-5541.4/4 | TC-5864 · `line.due.fri.board` (keys back under `#f-name`; the echo back on `#f-due`) | test_TC_5864_the_line_names_the_focused_field | full |
| LLR-5541.5/1 | TC-5879 · `mut_tone`, `line.start.fri.board` | test_TC_5879_the_echo_is_in_the_mut_tone | full |
| LLR-5541.5/2 | TC-5879 · `mut_tone` (the `start → ` prefix) | test_TC_5879_the_echo_is_in_the_mut_tone | full |
| LLR-5541.5/3 | TC-5879 · `over_tone`, `line.start.banana.board` | test_TC_5879_the_echo_is_in_the_mut_tone | full |
| LLR-5541.6/1 | TC-5880 · `line.start.fri.board` | test_TC_5880_the_keys_come_back_on_blur | full |
| LLR-5541.6/2 | TC-5880 · *(the shipped keys, `alt+s save`)* | test_TC_5880_the_keys_come_back_on_blur | full |
| LLR-5541.6/3 | TC-5880 · `line.due.sat.board` (project dialog) | test_TC_5880_the_keys_come_back_on_blur | full |
| LLR-5541.6/4 | TC-5880 · *(the shipped keys, project dialog)* | test_TC_5880_the_keys_come_back_on_blur | full |
| LLR-5542.1/1 | TC-5865 · `line.start.+2w.board` | test_TC_5865_a_non_working_day_appends_off | full |
| LLR-5542.1/2 | TC-5865 · `line.start.jan 18.board` | test_TC_5865_a_non_working_day_appends_off | full |
| LLR-5542.1/3 | TC-5865 · `line.start.2026-12-25.board` | test_TC_5865_a_non_working_day_appends_off | full |
| LLR-5542.1/4 | TC-5865 · `line.start.sat.none` | test_TC_5865_a_non_working_day_appends_off | full |
| LLR-5542.2/1 | TC-5866 · `line.start.+3d.board` | test_TC_5866_a_working_day_appends_nothing | full |
| LLR-5542.2/2 | TC-5866 · `line.start.eom.board` | test_TC_5866_a_working_day_appends_nothing | full |
| LLR-5542.2/3 | TC-5866 · `line.start.2026-12-28.board` | test_TC_5866_a_working_day_appends_nothing | full |
| LLR-5542.3/1 | TC-5867 · `line.start.jan 18.board` | test_TC_5867_the_suffix_follows_the_boards_countries | full |
| LLR-5542.3/2 | TC-5867 · `line.start.jan 18.mx` | test_TC_5867_the_suffix_follows_the_boards_countries | full |
| LLR-5542.3/3 | TC-5867 · `line.start.+2w.board` | test_TC_5867_the_suffix_follows_the_boards_countries | full |
| LLR-5542.3/4 | TC-5867 · `line.start.+2w.none` | test_TC_5867_the_suffix_follows_the_boards_countries | full |
| LLR-5542.4/1 | TC-5868 · `task_chain.team_board_project_in` (`jan 26`) | test_TC_5868_the_suffix_follows_the_projects_country | full |
| LLR-5542.4/2 | TC-5868 · `task_chain.team_board_project_in` (`jan 18`) | test_TC_5868_the_suffix_follows_the_projects_country | full |
| LLR-5542.4/3 | TC-5868 · `task_chain.team_board_no_project` (`jan 26`) | test_TC_5868_the_suffix_follows_the_projects_country | full |
| LLR-5542.4/4 | TC-5868 · `task_chain.team_board_no_project` (`jan 18`) | test_TC_5868_the_suffix_follows_the_projects_country | full |
| LLR-5542.5/1 | TC-5881 · `task_chain.team_mx` (`jan 18`) | test_TC_5881_the_team_country_decides | full |
| LLR-5542.5/2 | TC-5881 · `task_chain.team_mx` (`jan 1`) | test_TC_5881_the_team_country_decides | full |
| LLR-5542.5/3 | TC-5881 · `line.start.jan 18.mxcountry` (project dialog) | test_TC_5881_the_team_country_decides | full |
| LLR-5542.5/4 | TC-5881 · `line.start.jan 1.mxcountry` (project dialog) | test_TC_5881_the_team_country_decides | full |
| LLR-5542.6/1 | TC-5882 · `task_chain.team_board_project_in` (`jan 26`) | test_TC_5882_a_select_change_moves_the_suffix | full |
| LLR-5542.6/2 | TC-5882 · `task_chain.team_mx` (`jan 26`) | test_TC_5882_a_select_change_moves_the_suffix | full |
| LLR-5542.6/3 | TC-5882 · `task_chain.team_board_project_in` (`jan 26`, back) | test_TC_5882_a_select_change_moves_the_suffix | full |
| LLR-5542.7/1 | TC-5883 · `soon_tone`, `line.start.sat.board` | test_TC_5883_the_suffix_is_in_the_soon_tone | full |
| LLR-5542.7/2 | TC-5883 · `mut_tone`, `line.start.sat.board` | test_TC_5883_the_suffix_is_in_the_soon_tone | full |
| LLR-5543.1/1 | TC-5869 · `line.start.banana.board` | test_TC_5869_an_unreadable_text_says_not_a_date | full |
| LLR-5543.1/2 | TC-5869 · `line.start.f.board` | test_TC_5869_an_unreadable_text_says_not_a_date | full |
| LLR-5543.1/3 | TC-5869 · `line.start.fr.board` | test_TC_5869_an_unreadable_text_says_not_a_date | full |
| LLR-5543.1/4 | TC-5869 · `line.start.frix.board` | test_TC_5869_an_unreadable_text_says_not_a_date | full |
| LLR-5543.2/1 | TC-5870 · `over_tone` | test_TC_5870_not_a_date_is_in_the_over_tone | full |
| LLR-5543.2/2 | TC-5870 · `over_tone`, `line.start.fri.board` | test_TC_5870_not_a_date_is_in_the_over_tone | full |
| LLR-5543.3/1 | TC-5871 · `line.start."\x07banana".board` | test_TC_5871_a_hostile_text_says_not_a_date | full |
| LLR-5543.3/2 | TC-5871 · `line.start."dreißig".board` | test_TC_5871_a_hostile_text_says_not_a_date | full |
| LLR-5543.3/3 | TC-5871 · `line.start.<4000 x's>.board` | test_TC_5871_a_hostile_text_says_not_a_date | full |
| LLR-5543.4/1 | TC-5872 · `hostile.markup` | test_TC_5872_the_echo_never_repeats_the_typed_text | full |
| LLR-5543.4/2 | TC-5872 · `line.start.[red]x[/red].board` | test_TC_5872_the_echo_never_repeats_the_typed_text | full |
| LLR-5543.4/3 | TC-5872 · `hostile.control` | test_TC_5872_the_echo_never_repeats_the_typed_text | full |
| LLR-5544.1/1 | TC-5873 · `line.start.fri.board` | test_TC_5873_an_empty_field_has_no_date_echo | full |
| LLR-5544.1/2 | TC-5873 · `line.start..board` (cleared) | test_TC_5873_an_empty_field_has_no_date_echo | full |
| LLR-5544.1/3 | TC-5873 · `line.start..board` (three spaces) | test_TC_5873_an_empty_field_has_no_date_echo | full |
| LLR-5545.1/1 | TC-5874 · `line.start..board` | test_TC_5874_an_empty_field_shows_the_examples | full |
| LLR-5545.1/2 | TC-5874 · `line.due..board` | test_TC_5874_an_empty_field_shows_the_examples | full |
| LLR-5545.1/3 | TC-5874 · `line.start..board` (task dialog) | test_TC_5874_an_empty_field_shows_the_examples | full |
| LLR-5545.1/4 | TC-5874 · `line.due..board` (task dialog) | test_TC_5874_an_empty_field_shows_the_examples | full |
| LLR-5545.2/1 | TC-5875 · `line.start.fri.board` | test_TC_5875_a_filled_field_shows_no_examples | full |
| LLR-5545.2/2 | TC-5875 · `line.start.fri.board`, *(the field's value)* | test_TC_5875_a_filled_field_shows_no_examples | full |
| LLR-5545.3/1 | TC-5884 · `placeholders` (`start`, project dialog) | test_TC_5884_the_placeholders_name_the_fields | full |
| LLR-5545.3/2 | TC-5884 · `placeholders` (`due`, project dialog) | test_TC_5884_the_placeholders_name_the_fields | full |
| LLR-5545.3/3 | TC-5884 · `placeholders` (`start`, task dialog) | test_TC_5884_the_placeholders_name_the_fields | full |
| LLR-5545.3/4 | TC-5884 · `placeholders` (`due`, task dialog) | test_TC_5884_the_placeholders_name_the_fields | full |
| LLR-5546.1/1 | TC-5876 · *(the board file's bytes)* | test_TC_5876_an_echo_writes_nothing | full |
| LLR-5546.1/2 | TC-5876 · `line.start.fri.board` | test_TC_5876_an_echo_writes_nothing | full |
| LLR-5546.1/3 | TC-5876 · `line.due.banana.board` | test_TC_5876_an_echo_writes_nothing | full |
| LLR-5546.1/4 | TC-5876 · *(the task dialog's bytes)* | test_TC_5876_an_echo_writes_nothing | full |
| LLR-5546.2/1 | TC-5877 · `notices.start.banana` | test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5546.2/2 | TC-5877 · `notices.start.banana` (`markup=False`) | test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5546.2/3 | TC-5877 · *(the board file's bytes)* | test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5546.2/4 | TC-5877 · `line.start.banana.board` | test_TC_5877_the_refusal_is_the_shipped_one | full |
| LLR-5546.3/1 | TC-5878 · `echo.fri.board.iso`, `echo.+3d.board.iso` | test_TC_5878_the_save_stores_the_resolved_date | full |
| LLR-5546.3/2 | TC-5878 · `echo.fri.board.iso` (task dialog) | test_TC_5878_the_save_stores_the_resolved_date | full |

## AT rows — what each black-box acceptance test drives

| requirement | example id | test name | full or partial |
|---|---|---|---|
| AT-5541/1 | HLR-5541, HLR-5543 (partial), HLR-5544 | test_AT_5541_the_echo_while_typing | partial |
| AT-5542/1 | HLR-5542 | test_AT_5542_the_calendar_is_the_dialogs | full |
| AT-5543/1 | HLR-5545, HLR-5546 (partial) | test_AT_5543_the_examples_and_the_save_untouched | partial |
| AT-5544/1 | HLR-5543, HLR-5546 | test_AT_5544_a_hostile_paste_into_a_date_field | full |

## Notes on how the tests reach the behaviour

- One dialog per arm: the task dialog with `a` (a new task) or `e` on the selected task; the
  project dialog with `p` (a new project). A date field is focused and typed into as the shipped
  date-word tests do (`tests/test_date_words_dialogs.py` `_fill`); the board lives under `tmp_path`
  and `tests/conftest.py` already points `Path.home()` at a temporary folder. The `date` the app,
  the views and the dialogs read is frozen to 2026-12-11 through the same `_Today` seam, patched on
  `taskboard.app`, `taskboard.models`, `taskboard.views` and `taskboard.modals` — the echo reads
  `modals.date.today()` (like `_read_dates`) and the calendars read `models.date.today()`'s year, so
  both must be frozen together, and `_country_calendar`/`_board_holidays` are `lru_cache`d: the
  `frozen` fixture clears both around each test.
- The echo's row: `strips = app.screen._compositor.render_strips(app.screen.size)`, then
  `strips[<key line>.region.y].text`, with `<key line>` = `#task-keys` (a `Static`) in the task
  dialog and `.modal-keys` (a `Label`) in the project dialog. Both are one row and already painted
  on this tree: measured at 140x40, `#task-keys` sits at `y=39`, 138 cells wide, holding
  `alt+s save   alt+i image   alt+t start   alt+d due   esc cancel`, and `.modal-keys` at `y=35`
  inside the 62-wide box, holding `alt+s save   alt+t start   alt+d due   esc cancel`; neither line
  changes when a date field takes focus or when `fri` is typed — that is what makes the echo arms
  RED on base. TC-5870, TC-5879 and TC-5883 read a segment's `style.color` on that row and compare
  it with `over_tone` / `mut_tone` / `soon_tone`.
- The focus arms: `field.focus()` then `await pilot.pause()`; the blur arm focuses `#f-name`
  (project) or `#f-title` (task) and checks that the keys are painted again. The examples arms
  focus the empty field and read the row before any keystroke.
- TC-5867/TC-5868/TC-5881/TC-5882 need boards whose calendars differ:
  `{"calendar": {"countries": ["MX"]}}`, `{"calendar": {"countries": []}}` (`examples.json`
  `calendars`), a project whose `extra["country"]` is `"IN"`, and a `#f-team` selection made with
  `sel.value = "MX"` — the same select the dialog's save reads. The echo is read after the date
  field is focused again (R-E3-12): no `Select.Changed` handler rewrites it while the select has
  focus.
- TC-5871/TC-5872 and AT-5544 paste, rather than type, the hostile texts: `ctrl+v` in the dialog
  reaches `ClipboardPasteMixin.action_paste_text`, and the test stubs the clipboard at
  `taskboard.modals.grab_clipboard_text`. The 4,000-character text and `"\x07banana"` cannot be
  typed.
- No arm calls `date_echo`, `echo_line`, `echo_field` or any other new name: the painted key
  line, the fields' own values and placeholders, the board file's bytes and the saved dates are
  the only oracles. The date words and the hostile texts are pasted/typed into the fields, and
  the expected line for each is looked up in `examples.json` `line`, so the test never builds
  the echo itself.
- The save arms (TC-5876..TC-5878, AT-5543) compare `board.path.read_bytes()` and then read the
  saved project's `start_date`/`due_date` (or the task's) back from `app.board`, so a write that
  happens anywhere else in the dialog is caught too.
- Every NC (`keep the key line's own text`, `compute the echo once`, `echo the typed text`, `write
  both date fields on one line`, `leave the echo in place on blur`, `never append the suffix`,
  `always append it`, `hard-code MX + US`, `ignore the select`, `fix the calendar`, `keep the last
  echo`, `write not a date for an empty field`, `keep optional`, `store the echo's text`, …) is
  proven by the E4 mutant battery against the TC the requirement names; no NC is asserted a second
  time here.

## Open gaps

- **GAP 1 — LLR-5541.4's fourth arm contradicts LLR-5541.6 and AT-5541.** The requirement's text
  says "`#f-due` holding `fri` in the project dialog, focus `#f-name` and type `x` → the row still
  reads `due → Fri Dec 18`", while LLR-5541.6 (and R-E1-48/R-E3-11) say the keys come back the
  moment no date field has the focus — and AT-5541's own task-dialog arm checks exactly that on
  `#f-title`. Both cannot hold. TC-5864's fourth arm follows LLR-5541.6: with `#f-name` focused
  and `x` typed, the key line holds the dialog's keys and not the echo, and `due → Fri Dec 18`
  comes back when `#f-due` is focused again. The conductor should either rule the arm 4 wording
  superseded by R-E3-11 or restate the expectation; the test is a one-line change either way.
- **GAP 2 — RED was measured on the base tree; GREEN was not run here.** This worktree holds the
  base (`770eb64`), where the echo does not exist, so all 22 echo TCs and the four ATs run RED on
  their first painted assertion and the two save pins (TC-5876, TC-5878) pass. To prove the tests
  are satisfiable, a scratch copy of this tree (in the session's cache, never this repo) with the
  fifteen slice units written from `graph-proto-D5.cw.md` was run: 28/28 passed. That is a
  plausibility check of the tests, not evidence about the increment's implementation.
- **GAP 3 — the default board's landing notice overlays the key line's right end.** A board whose
  settings carry no `calendar` toasts the incB4 notice at start; the toast is painted over the
  bottom-right of the screen and covers the tail of the 44-cell examples line (measured at
  140x40). Every test clears the notifications after mount; without that, the examples arm would
  fail for a reason that has nothing to do with the echo. No product change is asked for.
- The task dialog's date fields are NOT given a border subtitle: R-E1-48 moved the echo to the key
  line for both dialogs, so their 13x1, borderless shape is untouched (measured; `01-requirements.md`
  §9 question 1).
- The project dialog's `optional` placeholder is not pinned by any existing test (grep: none), and
  it changes to `start`/`due` here; the placeholder is text only, so `tests/test_details_grid.py`'s
  ProjectModal cell heights (`[2, 3, 2, 3, …]`) are untouched.
- The echo replaces the key line's text while a date field has focus, so for that moment the
  dialog's keys are not on screen. R-E1-48 asks for exactly that; no arm asserts that the keys stay
  reachable by another route (the buttons are still on the dialog), so a "keys must remain visible"
  concern would be a new requirement, not a gap in this one.
