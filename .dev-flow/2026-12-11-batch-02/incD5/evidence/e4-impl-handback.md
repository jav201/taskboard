HAND-BACK — E4 implementer, incD5 (typed-date echo), worktree /home/javierg/github/taskboard-wt/d5-impl

Changed file: taskboard/modals.py only (git status: `M taskboard/modals.py`; no git state touched, no tests written).

Probe command and import provenance
    cd /home/javierg/github/taskboard-wt/d5-impl
    HOME=$(mktemp -d) .../python -c "import taskboard; print(taskboard.__file__)"
    -> /home/javierg/github/taskboard-wt/d5-impl/taskboard/__init__.py

    PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python \
        /home/javierg/.hermes/cache/scratch/incd5_probe.py
    -> 104/104 checks HELD   (exit 0)
The probe sets HOME to its own fresh temp dir before importing taskboard, freezes
modals.date/models.date/views.date/app.date to Friday 2026-12-11, builds every board under
a temp dir, and reads the painted row with app.screen._compositor.render_strips. Every
expected value is read from incD5/examples/examples.json, none retyped. Output file:
/home/javierg/.hermes/cache/scratch/incd5_probe.out

DEVIATIONS FROM THE GRAPH (one line each)
1. `.dates` import also gained `Calendar` — `date_echo(text, today, cal: Calendar)` needs the
   annotation type; §6 item 15 named only the three `models` names.
2. `_keys_under_echo` is declared as a class attribute (`Text | None = None`) on
   `DatePickerMixin` — every instance then gets its own on the first `show_echo`; the graph
   says when it is remembered, not where it starts.
3. `hide_echo` restores with `update(Text.assemble(self._keys_under_echo))` rather than a bare
   `update(self._keys_under_echo)`: the markup census (tests/test_markup_census.py, TC-401)
   cannot prove a remembered attribute is markup-inert, so the same Text is re-assembled and
   the sink is handed a Text piece. Painted result is identical (blur arms held; the census
   suite is green).
4. `hide_echo` re-fits through `getattr(self, "_fit_width", None)` instead of an unconditional
   call, because `ProjectModal` has no `_fit_width` and the mixin is shared; the task dialog
   still re-fits exactly as the node says.
5. `DAY3`/`MON3` are built as `tuple(name[:3].title() for name in dates._WEEKDAYS/_MONTHS)` —
   the graph says "the shipped tables shortened"; `.title()` is the exact spelling the oracle
   (`examples/compute_examples.py`) uses, so oracle and code cannot drift.
6. Not a deviation, stated for the record: `TaskModal` already had an `on_descendant_focus`
   (the mention drop). The mixin adds its own; Textual's dispatcher runs both and neither calls
   `super()` (verified through the echo arms), as R-E3-11 requires.

NODE EXAMPLES — each snippet above was the runner; the check name is the probe's printed line.
Layer-0 checks call `modals.date_echo(text, TODAY, board_calendar(board))` and friends directly.

DATE_EXAMPLES (TC-5874)
  DATE_EXAMPLES = "fri · +3d · jan 11 · eom · YYYY-MM-DD"
  check "DATE_EXAMPLES" -> held (equals examples.json `date_examples`).

date_echo (TC-5863, .5865, .5866, .5869, .5870, .5871, .5873, .5879, .5883)
  check "date_echo('fri') text"                 -> held  (Fri Dec 18, no suffix)
  check "date_echo(fri) mut span"               -> held  (span #8b98a5)
  check "date_echo('+3d') text"                 -> held  (Mon Dec 14)
  check "date_echo('+2w') text"                 -> held  (Fri Dec 25 · off)
  check "date_echo(+2w) soon span"              -> held  (" · off" #fbbf24)
  check "date_echo('sat') text"                 -> held  (Sat Dec 12 · off)
  check "date_echo('banana') text"              -> held  (not a date)
  check "date_echo(banana) over span"           -> held  (not a date #f43f5e, not mut)
  check "date_echo(hostile '\x07banana')"       -> held  (not a date)
  check "date_echo(hostile 'dreißig')"          -> held  (not a date)
  check "date_echo(hostile 'x'*4000)"           -> held  (not a date)
  check "date_echo('')"                         -> held  (None)
  check "date_echo('   ')"                      -> held  (None)
  held; none did not hold; none could not run.

DatePickerMixin.date_field (TC-5861, TC-5864)
  check "date_field() is f-start when focused"  -> held
  check "date_field() is f-due when focused"    -> held
  check "date_field() None when no date field focused" -> held
  check "date_field() None (#f-name focused, due holding fri)" -> held

DatePickerMixin.echo_calendar (TC-5867)
  check "DatePickerMixin.echo_calendar base is the board's" -> held (unbound method, stand-in
        object holding a board: equals board_calendar(board))
  check "base cal: jan 18 not workday"          -> held  (default board MX+US)
  check "mx cal: jan 18 workday"                -> held  (MX-only board)

TaskModal.echo_calendar (TC-5868, TC-5881, TC-5882)
  check "IN-project team Default 'jan 26'"      -> held  (start → Tue Jan 26 · off)
  check "IN-project team Default 'jan 18'"      -> held  (start → Mon Jan 18)
  check "no-country-project task 'jan 26'"      -> held  (start → Tue Jan 26)
  check "no-country-project task 'jan 18'"      -> held  (start → Mon Jan 18 · off)
  check "task Team MX jan 18"                   -> held  (start → Mon Jan 18)
  check "task Team MX jan 1"                    -> held  (start → Fri Jan 1 · off)
  check "TC-5882 team MX jan 26"                -> held  (select focused, changed, field focused
                                                        again with no keystroke)
  check "TC-5882 team Default back jan 26"      -> held  (back to the project's calendar, · off)

ProjectModal.echo_calendar (TC-5867, TC-5881)
  check "project 'jan 18'"                      -> held  (start → Mon Jan 18 · off, Board)
  check "project Team MX jan 18"                -> held  (start → Mon Jan 18)
  check "project Team MX jan 1"                 -> held  (start → Fri Jan 1 · off)
  check "mx-board project 'jan 18'"             -> held  (no suffix)
  check "no-country project 'sat'"              -> held  (Sat Dec 12 · off)

DatePickerMixin.echo_line
  (TC-5861) check "echo_line(f-start, 138) fri" -> held (start → Fri Dec 18)
  (TC-5863) check "echo_line(f-start, 54) 2026-12-28" -> held (start → Mon Dec 28)
  (TC-5864) check "echo_line(f-due, 54) banana" -> held (due → not a date)
  (TC-5874) check "echo_line(f-due, 54) empty"  -> held (due: fri · +3d · jan 11 · eom · YYYY-MM-DD)
  (TC-5875) check "echo_line(f-start, 54) holds no examples" -> held (False) and "echo_line
            filled text" -> held (start → Fri Dec 18)
  (TC-5872) check "echo_line markup hostile"    -> held (start → not a date, no MarkupError)
  (AT-5544 root action_paste_text) check "hostile '[LINK=ht' echoed" / "… dialog alive" -> held
  (AT-5541 root on_input_changed) check "TC-5873 cleared field shows examples" -> held
  (AT-5543 root on_descendant_focus) check "project start empty shows examples" -> held

DatePickerMixin.show_echo
  (AT-5541) check "TC-5862 after typing 'fri'"  -> held (start → Fri Dec 18)
  (AT-5542) check "project 'jan 18'"/"IN-project team Default 'jan 18'" -> held ( · off line)
  (TC-5862) checks after 'f', 'fr', 'frix', backspace -> held (not a date ×3, then Fri Dec 18)
  (TC-5882) check "TC-5882 team MX jan 26"      -> held (new calendar on focus, no keystroke)
  (TC-5876) check "TC-5876 echo leaves bytes/field" -> held (file bytes, #f-start.value "fri");
            "TC-5876 project echo bytes/values" -> held

DatePickerMixin.hide_echo
  (TC-5880) check "TC-5880 keys back on blur (project)" -> held ("alt+s save", no "due →");
            "TC-5880 keys back on blur (task)" -> held ("alt+s save", no "start →")

DatePickerMixin.on_input_changed
  (TC-5862) rewriting from the whole text -> held (the keystroke arms)
  (TC-5861) check "TC-5861 typing #f-name keeps the keys" -> held (keys, no "due →")

DatePickerMixin.on_descendant_focus
  (TC-5874) check "task start empty shows examples" / "task due empty shows examples" -> held
  (TC-5861) focusing #f-name leaves the key line unchanged -> held (same check above)

DatePickerMixin.on_descendant_blur
  (TC-5880) check "TC-5880 keys back on blur (task)" -> held
  (TC-5864) focus f-start → f-due then type sat -> held ("TC-5861 due sat" = due → Sat Dec 12 · off;
            the keys did not come back)

TaskModal._fit_width
  (TC-5880 @80x24) check "80 cols, no date field focused shows the keys" -> held
  (TC-5880 @80x24) check "80 cols, date field focused keeps the echo" -> held
  plus "80x24 key line still one row at y=23" -> held (HLR-001: nothing new takes a row)

TaskModal.compose (TC-5861)
  check "task #task-keys carries date-keys" -> held; "task #f-start stays 13x1" -> held;
  "task #f-start/#f-due placeholder" -> held (start/due)

ProjectModal.compose (TC-5884, TC-5861)
  check "project #f-start placeholder" / "#f-due placeholder" -> held (start/due)
  check ".modal-keys carries date-keys" -> held

DatePickerMixin._read_dates (UNCHANGED — the save pin)
  (TC-5878) check "TC-5878 saved start" (task) -> held (2026-12-18);
            "TC-5878 project start"/"project due" -> held (2026-12-18 / 2026-12-14)
  (TC-5877) checks "row before save", "dialog stays", "notice", "markup=False",
            "bytes unchanged", "row still not a date" -> held (toast exactly
            `Not a date: start "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`)
  (AT-5543) same arms -> held
  (AT-5544) check "AT-5544 short due notice" -> held (short form for the 4,000-char due);
            "due refusal keeps the dialog"/"keeps the bytes" -> held; "AT-5544 bytes unchanged"
            -> held (all four pastes)

No node example did not hold; none could not run. Every value is read from examples.json.

LAW-GUARD RUN TAIL
    PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q \
      -p no:cacheprovider tests/test_edit_window.py tests/test_modal_keys.py \
      tests/test_date_words.py tests/test_date_words_dialogs.py tests/test_team_country.py \
      tests/test_app.py tests/test_present_hide.py tests/test_colour_palette.py \
      tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py \
      tests/test_keymap.py
    ........................................................................ [ 44%]
    .........s.......s...................................................... [ 59%]
    ........................................................................ [ 74%]
    ........................................................................ [ 89%]
    ....................................................                     [100%]
    482 passed, 2 skipped in 298.72s (0:04:58)
(exit 0; file: /home/javierg/.hermes/cache/scratch/incd5_lawguard.out)

NOTE ON A SHIPPED TEST OUTSIDE THE GUARD SET
  I also ran tests/test_details_grid.py, tests/test_emoji_picker.py, tests/test_marks_manager.py:
  50 passed, and test_AT_2601_a_class_is_created_and_survives[size0/size1] fails because an
  "Archived old work" toast paints over MarkForm's key row. The same two failures occur on the
  batch head 72c5b83 in the primary tree (no incD5 code there), so it is pre-existing and not
  caused by this slice; modals.py's MarkForm is untouched.
