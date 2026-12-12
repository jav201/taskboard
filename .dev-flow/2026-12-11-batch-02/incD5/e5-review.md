# E5 review — incD5, the typed-date echo in the dialogs' key lines (batch 2026-12-11-batch-02)

Code + security lens, one pass, at the increment's GREEN commit
(`e88d1552105df933f2d254eba28f597b046a59ec`). No files changed (never `taskboard/`, `tests/`,
the requirements, the graphs or the interfaces); no git state touched. Every Python run used
`HOME` in a temporary folder under the session scratch, and `tests/conftest.py` also points
`Path.home()` at a temp folder.

The change reviewed is incD5's slice — the echo in `taskboard/modals.py`. The command
`git diff f423298 HEAD -- taskboard/ tests/` also carries incD4 (f423298 is the incD2 fix merge,
before incD4); incD4 has its own E5 review in the `d4-review` worktree, so this pass reads the
echo slice only: `date_echo`, `DatePickerMixin`'s echo methods (`echo_calendar`, `date_field`,
`echo_line`, `show_echo`, `hide_echo`, `on_input_changed`, `on_descendant_focus`,
`on_descendant_blur`), the two `echo_calendar` overrides, `DATE_EXAMPLES`/`DAY3`/`MON3`,
`TaskModal._fit_width`'s guard and the two `compose` changes (the `date-keys` class and the
project dialog's `start`/`due` placeholders) — and the two incD5 test files.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-D5-1 | impl | MAJOR | **The three calendar negative controls survive: the suite cannot fail on the board's countries, the `Team` select, or the focus-time recompute.** Both `_assert_echo` helpers test `expected in row`. Every expectation without ` · off` is therefore satisfied by a wrong echo that carries the suffix, so the no-` · off` arms pass on a wrong calendar. Run 8 applies the requirements' own NCs as mutants on a scratch copy of HEAD, and the whole incD5 suite passes on each: **M12** (LLR-5542.3's NC — `board_calendar` hard-codes MX + US) → 24 TCs + 4 ATs pass; **M13** (LLR-5542.5's NC — both dialogs ignore `#f-team`) → 24 + 4 pass; **M11** (LLR-5542.6's NC — the calendar fixed at the first echo) → 24 + 4 pass. The product code is right (Run 6 shows Default 2027-01-26 ` · off`, Team MX 2027-01-26 with no suffix), but the suite cannot protect it: LLR-5542.3's "hard-code the MX + US holiday set → RED", LLR-5542.5's "ignore the select → RED" and LLR-5542.6's "fix the calendar → RED" do not go RED, contrary to the NC lines and to `02-test-cases-D5.md`'s "Every NC … is proven by the E4 mutant battery" (no E4 mutant evidence for incD5 is committed at all — see checks not run). Run 8b shows the proposed one-line helper addition kills M12/M13/M11 and leaves the real code green. | tests/test_date_echo.py:226-234 (`_assert_echo`, `expected in r` at :230); tests/test_date_echo_app.py:198-205 (same, :201); 02-test-cases-D5.md:78-94 (the calendar LLR rows, all `full`), :181-186 (the E4-battery claim); 01-requirements.md:228-261 (LLR-5542.3/.5/.6 and their NC lines); runs 8, 8b | In both `_assert_echo` helpers, when the expected line does **not** contain ` · off`, also assert the key-line row does not contain it (`assert " · off" not in rows[y]`), keeping the existing substring and only-on-the-key-line checks; alternatively assert the key-line row's trimmed visible text equals the expected line. Add M11/M12/M13 to the E4 battery and paste the kills. Until the fix lands, re-mark **`partial`**: HLR-5542/1, AT-5542/1, and the no-off alternatives **LLR-5542.3/2, /4, LLR-5542.5/1, /3, LLR-5542.6/2** (the off arms are genuine). The requirements and the graph need no change — the code already matches them. |
| E5-D5-2 | impl | MINOR | **The tone arms sample one cell, not the segment the requirement names.** `_fg` finds the needle and returns the foreground of its **first** cell. LLR-5541.5/1-3, LLR-5542.7/1-2 and LLR-5543.2/1-2 all say "the painted **segment** … has the colour", but a line painted only on its first character passes. Run 9 shows **M14** (only the first character of `not a date` in `over`, the rest in `mut`) passes TC-5870, TC-5879 and TC-5883, and **M15** (only the first space of ` · off` in `soon`, `· off` in `mut`) passes TC-5883. The product code paints the whole segment (Run 5 shows all ten `not a date` cells `#f43f5e`), so this is a test-strength gap, not a product defect. | tests/test_date_echo.py:259-267 (`_fg`, one cell); tests/test_date_echo_app.py:215-230 (same); 01-requirements.md:196-204 (LLR-5541.5), :262-265 (LLR-5542.7), :275-280 (LLR-5543.2); run 9 | In `_fg`, collect `cells[i:i+len(needle)]` and assert they hold **one** non-null tone (the `assert_seg` shape `tests/test_capture_recent.py` already uses), then return it. Re-run: Run 9 shows the fix kills M14 and M15 and keeps `tests/test_date_echo.py` 24/24 green. If the fix is not made in this increment, re-mark the eight tone alternatives **`partial`** (LLR-5541.5/1-3, LLR-5542.7/1-2, LLR-5543.2/1-2). |
| E5-D5-3 | impl | MINOR | **A wrong-typed project id in the board file makes the echo read the board's calendar, not the project's.** `TaskModal.echo_calendar` does `proj = str(self.query_one("#f-project", Select).value)` and then `project_calendar(self.board, proj)`. `Board.load`/`Project.from_dict` keep a non-string `id` verbatim (`id=d.get("id")`) and `Task.from_dict` keeps a non-string `project_id` verbatim, so a hostile board with `"id": 5, "project_id": 5` is loadable; the Select holds `5`, `str(5)` is `"5"`, and `project_by_id("5")` compares `5 == "5"` → False, so the echo falls back to `board_calendar`. Run 10: the task is in a project whose `country` is `IN` and the board has no countries, `jan 26` paints `start → Tue Jan 26` where the project's own calendar says 2027-01-26 is not a workday; ` · off` is missing. The save path already stringifies (`_val`), so an int id is an invalid board — but the loader keeps it, and the task's hostile-content check ("wrong types") reaches this seat. | taskboard/modals.py:1014 (`str(...)`), :1015 (`project_calendar`); taskboard/models.py:988 (`id=d.get("id")`), :1077 (`project_id=d.get("project_id")`), :1329-1332 (`project_by_id` compares `p.id == pid`); graph-proto-D5.cw.md:58 (`project_calendar(self.board, <#f-project's id>)` — no coercion); run 10 | Pass the select value through unchanged: `proj = self.query_one("#f-project", Select).value; return project_calendar(self.board, None if proj == NONE_VALUE else proj)`. Run 10 shows the one-line fix paints `start → Tue Jan 26 · off` and keeps the incD5 suite 28/28 green. Add a wrong-typed-id arm to TC-5868 (or a new TC) so the hostile case is pinned. No requirement or graph change: both already say "the project its `#f-project` select holds". |
| E5-D5-4 | design-gap | MINOR | **`interfaces.md` §incD5 names a function the increment does not call.** It says the echo calendar follows the selects "through `task_calendar`/`project_calendar` and `_country_calendar`"; the increment calls `project_calendar`, `board_calendar` and `_country_calendar`, and never `task_calendar` (grep: no call in `modals.py`). The requirements (§1 "The dialog's calendar") and the graph already name `project_calendar`/`board_calendar`, so the code is right and the pinned interface note is stale — it would send the next corrector looking for a `task_calendar` call that must not exist (the echo reads the dialog's current choices, not the stored task's own country, which `task_calendar` would prefer). | .dev-flow/2026-12-11-batch-02/interfaces.md:85-88 (`task_calendar` at :87); taskboard/modals.py:1015 (`project_calendar`), :459 and :1676 (`board_calendar`), :1013 and :1675 (`_country_calendar`); 01-requirements.md:67-74; graph-proto-D5.cw.md:58, :69 | Amend `interfaces.md` §incD5 to "through `project_calendar`/`board_calendar` and `_country_calendar` of the calendar batch". No requirement or graph change — they already name the right functions. |

### What holds

All 24 LLRs are implemented as the requirements state, and the two E3 rulings hold in the
code and in a run: `show_echo` remembers the key line once (`if self._keys_under_echo is
None`, `modals.py:494-495`), and Textual dispatches one `show_echo` per focus move (Run 6:
1, 1, 0 — no `super()` double call); there is no `Select.Changed` trigger, and the echo
re-reads the selects on focus (Run 6's Default/Team lines, which are the real ` · off` moving).
The echo lives on the key line only (Run 5), its tones are `mut`/`soon`/`over` (Runs 5, 1), the
examples and the `start`/`due` placeholders are as R-E1-48 asks (Runs 1, 5), the echo writes
nothing (Run 5: bytes unchanged, and the two save pins are TC-5876/TC-5878), and 80x24 is
unchanged (Run 3; Run 5 measures the same key row at `y=23` and notes region). The board's huge
lists, wrong types and control characters do not crash the echo (Run 7); the one wrong-type
seat the echo itself owns is E5-D5-3. So the increment's **product** behaviour is right; the
gaps E5-D5-1 and E5-D5-2 are that the tests cannot prove it.

### The marks

The HLR table's four `partial` rows (HLR-5543/1, /2, HLR-5546/1, /2) and the AT table's two
`partial` rows (AT-5541/1, AT-5543/1) are right. The LLR table's 85 `full` rows overstate **13**
alternatives: the 5 no-` · off` calendar alternatives in E5-D5-1 (LLR-5542.3/2, /4, 5542.5/1,
/3, 5542.6/2) and the 8 tone alternatives in E5-D5-2 (LLR-5541.5/1-3, 5542.7/1-2,
5543.2/1-2), plus HLR-5542/1 and AT-5542/1 in the HLR/AT tables. Fix the two helpers (Runs 8b,
9) and those marks can stay `full`; otherwise re-mark them `partial`.

## Runs

Run 1 — the increment's GREEN suite, at HEAD, with `HOME` in a temp folder (the suite's own
`conftest.py` also fakes `Path.home()`):

```
$ HOME=<scratch> PYTHONPATH=<tree> .../python -m pytest tests/test_date_echo.py tests/test_date_echo_app.py -q
............................                                             [100%]
28 passed in 55.33s
```

Run 2 — the same two files on the pre-D5 tree (`eef5916`, everything before the echo), to show
the tests can fail: 26 failed, 2 passed. The two that pass are the save pins TC-5876 (an echo
writes nothing) and TC-5878 (the save stores the resolved date), as `02-test-cases-D5.md:17-20`
says; TC-5877 fails on its last arm (the echo on the line).

```
$ (in a scratch export of eef5916)
26 failed, 2 passed in 22.33s
...
FAILED tests/test_date_echo.py::test_TC_5861_the_echo_is_the_key_line - Asser...
FAILED tests/test_date_echo.py::test_TC_5862_the_echo_follows_every_keystroke
...
FAILED tests/test_date_echo_app.py::test_AT_5544_a_hostile_paste_into_a_date_field - Asse...
$ ... pytest tests/test_date_echo.py::test_TC_5876... ::test_TC_5877... ::test_TC_5878...
1 failed, 2 passed in 4.45s
```

Run 3 — the regressions the key line and the dialogs touch, plus HLR-001's 10 note rows at
80x24:

```
$ ... pytest tests/test_modal_keys.py tests/test_date_words_dialogs.py tests/test_details_grid.py -q
53 passed in 54.42s
$ ... pytest tests/test_edit_window.py -q
37 passed in 32.77s
```

`tests/test_modal_keys.py` includes the exact 80x24 key-line row; `tests/test_edit_window.py`
asserts `>= 10` note rows at 80x24. Neither moves.

Run 4 — the example oracle reproduces byte for byte (the E3-incD5-8 hostile entries are now in
it: `line.start["\x07banana"]`, `line.start["dreißig"]`, `line.start["x"*4000]`):

```
$ cd .dev-flow/2026-12-11-batch-02/incD5
$ HOME=<scratch> PYTHONPATH=<tree> .../python examples/compute_examples.py > <scratch>/out.json
$ diff examples/examples.json <scratch>/out.json
EXAMPLES IDENTICAL
# HOME used: <scratch>/incd5-examples-home-xy83_8db
```

Run 5 — the two surfaces at 80x24, the echo, the tones, blur, and "nothing writes" (a
`TaskboardApp` over a `tmp` board):

```
== 80x24 task dialog, no date focus ==
key node region: Region(x=1, y=23, width=78, height=1)
key row text: ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel                '
notes region: Region(x=1, y=6, width=39, height=12)
after typing fri (focused='f-start'):
key row text: ' start → Fri Dec 18                                                             '
board bytes unchanged after typing: True
'not a date' cells fg set: ['#f43f5e']        # every cell, not just the first
key row: ' start → not a date                                                             '
after blur to f-title: ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel                '
== 80x24 project dialog ==
key region: Region(x=12, y=19, width=54, height=1)
key text after focus: ' │       │  start: fri · +3d · jan 11 · eom · YYYY-MM-DD              │         '
key text after fri:   ' │       │  start → Fri Dec 18                                        │         '
```

Run 6 — R-E3-11/R-E3-12: one `show_echo` per focus move (no `super()` double call), the edit
dialog's initial focus is not a date field, and the real Team/Default behaviour:

```
focus f-start from f-title -> show_echo calls: 1
focus f-due from f-start -> show_echo calls: 1
focus f-title from f-due -> show_echo calls: 0
edit dialog initial focus: f-title
edit dialog focus f-start -> calls: 1 row: ' start: fri · +3d · jan 11 · eom · YYYY-MM-DD ...'

Default jan 26: 'start → Tue Jan 26 · off'      # project IN
Default jan 18: 'start → Mon Jan 18'
Team MX jan 18: 'start → Mon Jan 18'
Team MX jan 26: 'start → Tue Jan 26'
```

Run 7 — the board file's hostile content (wrong types, huge lists, control characters): a
board whose `settings["calendar"]["add"]` holds 5,001 entries (one valid), whose `countries`
holds junk (`7`, `None`) beside `MX`/`US`, whose project carries a control character in its
name and a non-dict `extra`, and whose task project id is an int. The app opens, the echo works,
no exception:

```
hostile board: focused f-start key row: ' start: fri · +3d · jan 11 · eom · YYYY-MM-DD ...'
hostile board after 'jan 26': ' start → Tue Jan 26 · off ...'
task modal alive: TaskModal app running: True
hostile project dialog key row: ' │ ... │  start: fri · +3d · jan 11 · eom · YYYY-MM-DD ...'
project dialog alive: ProjectModal app running: True
```

(`_calendar_codes` caps `countries` at 10 entries and `_calendar_dates` caps `add`/`drop` at
366, `models.py:2217-2248`; `board_calendar` reads a non-dict setting as the default,
`models.py:2267-2270`. The one wrong-type seat the echo itself owns is E5-D5-3.)

Run 8 — the mutant battery. M1-M9 plant one defect at a time on a scratch copy of HEAD and run
the TC the requirement names; every one must be killed. **M8 is the requirements' own NC for
LLR-5542.5 and it survives.** Then the whole two files are run against the three calendar
mutants:

```
M1 show_echo writes nothing: KILLED  [1 failed]
M2 keys re-remembered every call (E3-incD5-1): KILLED  [1 failed]
M3 echo the typed text: KILLED  [2 failed]
M4 never append the off suffix: KILLED  [1 failed]
M5 always append the off suffix: KILLED  [1 failed]
M6 no echo on a text change: KILLED  [1 failed]
M7 not a date painted in mut: KILLED  [1 failed]
M8 Team select ignored (project/board only): SURVIVED  [1 passed in 3.45s]
M9 blur does not restore the keys: KILLED  [1 failed]

=== whole tests/test_date_echo.py against d5m12 (board_calendar hard-codes MX+US) === 24 passed
=== whole tests/test_date_echo_app.py against d5m12 === 4 passed
=== whole tests/test_date_echo.py against d5m13 (both dialogs ignore #f-team) === 24 passed
=== whole tests/test_date_echo_app.py against d5m13 === 4 passed
=== whole tests/test_date_echo.py against d5m11 (calendar fixed at the first echo) === 24 passed
=== whole tests/test_date_echo_app.py against d5m11 === 4 passed
```

M8's actual rows (the test's `expected in row` hides the suffix):

```
Team MX jan 26 (M8): 'start → Tue Jan 26 · off'   # expected: 'start → Tue Jan 26' → substring → PASS
```

Run 8b — the proposed helper addition (`if " · off" not in expected: assert " · off" not in
rows[key_y]`) kills the three survivors and leaves the real code green:

```
=== M12: TC-5867 should now be RED ===                              1 failed
=== M13: TC-5881 / TC-5882 should now be RED ===                    2 failed
=== M11: TC-5882 should now be RED ===                              1 failed
=== the helper fix + the str() fix against the real code ===        28 passed in 54.87s
```

Run 9 — the tone sampling (E5-D5-2). M14 paints only the first character of `not a date` in
`over`; M15 paints only the first space of ` · off` in `soon`. Both pass the original `_fg`
(the first cell is the named tone); the proposed whole-segment `_fg` kills both and stays green:

```
=== M14, ORIGINAL _fg: TC-5870 / TC-5879 / TC-5883 ===          1 passed (each)
=== M15, ORIGINAL _fg: TC-5883 ===                              1 passed
=== M14, WHOLE-SEGMENT _fg: TC-5870 ===                         1 failed
=== M15, WHOLE-SEGMENT _fg: TC-5883 ===                         1 failed
=== the whole-segment _fg against the real code: test_date_echo.py ===  24 passed
```

Run 10 — E5-D5-3, a board with a non-string project id (`"id": 5`, task `"project_id": 5`), the
project's `country` `IN`, and a board with no countries. HEAD, then the one-line fix:

```
loaded project id: 5 task project_id: 5
project select value: 5
echo for jan 26 (project IN, board has no countries): 'start → Tue Jan 26'
project_calendar(IN).is_workday(2027-01-26): False
project_calendar('5').is_workday(2027-01-26): True

# with the fix (the raw select value)
echo for jan 26 (project IN, board has no countries): 'start → Tue Jan 26 · off'
```

`project_calendar(5)` finds the project and uses `IN`; `project_calendar("5")` does not and
falls back to the board.

## checks not run, and why

- **The full suite.** Not run end to end (the batch's suites are 4,800+ tests and the dialect
  of this session is one pass). I ran the two incD5 files and the families the echo can move:
  `test_modal_keys.py`, `test_date_words_dialogs.py`, `test_details_grid.py`,
  `test_edit_window.py` (HLR-001 at 80x24), all green (Run 3).
- **The E4 mutant battery / `e4-deviations.md`.** Neither exists in the tree:
  `git log --all -- .dev-flow/2026-12-11-batch-02/incD5/e4-deviations.md` is empty, the
  `incD5/evidence/` directory is empty, and incD5's implementation commit (`247e379`) carries
  only `taskboard/modals.py`. So I could not read the deviations the task names, and I could
  not verify `02-test-cases-D5.md:181-186`'s claim that every NC was proven. I ran my own
  battery instead (Runs 8, 9), and the three calendar NCs survive (E5-D5-1).
- **Windows.** Not run. incD5 has no platform branch; the E3 locale concern (E3-incD5-4) is
  closed by construction — `DAY3`/`MON3` are fixed tables built from `dates._WEEKDAYS`/
  `_MONTHS` (`modals.py:569-571`, `dates.py:35-38`), never `strftime` — but that is a code read,
  not a Windows run.
- **The full-screen sizes beyond 140x40 and 80x24** (e.g. 196x62). Not driven; the longest echo
  is 24 cells and the longest examples 44, against the project dialog's 54 and the task
  dialog's 78 at 80 columns; both measured fits.
- **The calendar edge window.** `board_calendar`/`_country_calendar` cover `year-1..year+8`, while
  `read_date_word` accepts ±20 years; an ISO date ten years out echoes as a working day. No
  threshold uses one, and this is unchanged from E3 (not a finding there either).
- **The mouse.** Out of the requirements' scope; no mouse arm was driven.
- **The real clipboard.** Never read or written: the hostile-paste arms stub
  `taskboard.modals.grab_clipboard_text`, and every test board lives under `tmp_path`.
- **The EARS-form / NC-wording audit** beyond the LLRs whose NCs I ran (LLR-5542.3, .5, .6 and
  the tone arms) was not redone; the E3 pass covered it.
- **The incD4 slice in the same diff** (`app.py`'s recent block/head counts, `modals.py`'s
  `ink_highlights`/`InkArea`): not re-reviewed here; it is a separate increment with its own E5
  review in the `d4-review` worktree.

## verdict: 0 BLOCKER, 1 MAJOR, 3 MINOR
