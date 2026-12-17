# E4 implementer hand-back — incG2 (the entry log on `E`)

Worktree `/home/javierg/github/taskboard-wt/g2-impl`. Files changed: `taskboard/entries.py` (NEW),
`taskboard/strip.py`, `taskboard/app.py`, `taskboard/keymap.py`. No test written, no git state changed.

## Summary

- Every example of the graph was run: **179/179 held** at layer 0 (entries.*, strip.echo_entry,
  strip.entry_outcome, hint, KEYMAP), **119/119 held** through the pilot (TaskboardApp.*,
  strip.WhenStrip.*), **2/2 held** for two decisions (setup view, lens). Nothing did not hold;
  nothing could not run.
- Law guards (the owner's test scope): `2 failed, 71 passed`. Both failures are expected and outside
  the four source files (findings F1 and F2 below).

## Findings for the conductor

- **F1 (README, required by §9 / E3-G2-20, not in my files).**
  `tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat` fails:
  `E (Entry) is bound but the README never mentions it`. README.md is not one of incG2's four files.
  Proposed row, after the `a` / `e` row (README.md:158):
  `| \`E\` | Entry | One line logs what happens to the selected stage: \`b:\` roadblock, \`n:\` note, \`t:\` task, \`r:\` resolve the selected roadblock; \`@owner\` \`+stakeholder\` \`next <day>\`; \`enter\` logs it, \`esc\` closes, \`u\` undoes |`
- **F2 (key-bar law snapshot; a consequence of the pinned primary `E` row).**
  `tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words`
  fails at `KEYBAR_BASE[("gantt", 80, "primary")]`:
  was `?  ;  q  B  1 … 0  ↵  a  e  del  d  L  O  C  #  H  ↓  ↑`,
  now `?  ;  q  B  1 … 0  ↵  a  E  e  del  d  L  O  C  #  H +2`.
  At 80 columns the gantt primary bar no longer fits `↓ ↑`; the bar counts them (`+2`), it does not
  hide them silently. Every earlier batch's note says "every key remains" here, so this is a
  decision for the conductor/owner: re-baseline with `+2`, or change the pinned row (LLR-5713.1
  pins `primary=True`, so I did not change it). The owner's terminals (196/194 columns) are not
  affected. The `tests/test_status_line.py` bindings and key-bar snapshots (§9) were not run (not
  in my scope); they need re-baselining with `E Entry`, as §9 says.

## Deviations from the graph (and decisions on the E3 addenda)

1. **New pure helper `strip.entry_outcome(board, plan)`** (beside the shipped `add_outcome`), not
   a graph node. `_commit_entry` passes its text to `_outcome(..., undo=True)`. Private helpers,
   also not nodes: `strip._person_name`, `strip._log_full`, `WhenStrip._changed_callback`, and
   in `entries`: `find_people`, `_date_word`, `_field`, `_opt`, `_iso`, `_stored`,
   `_stage_by_id`, `_kind_of`. New constants: `entries.UNDO_TEXTS`, `entries.STAGE_GONE`
   (`the log`), `strip.ENTRY_HINT_PAIRS`.
2. **E3-G2-15:** `WhenStrip.action_close` for the `entry` kind calls `app._close_when_strip()`
   directly, as its edge says. There is no `_on_entry_cancelled`.
3. **R-E3-7 addendum (lens):** `action_entry_strip` refuses in a lens through the shipped
   `_board_wide_refusal("Entry")`, as `a` does. The message is `Entry works on one board — esc
   leaves the lens first.` So no entry is placed from a lens row. The graph lists no lens guard.
   The guard for a pushed screen is `len(self.screen_stack) > 1`; it covers a modal, the home, the
   capture view and the Added list.
4. **HD-5:** `action_entry_strip` calls `_refresh_directories()` before it opens, because the
   strip names people. This is not in the graph.
5. **E3-G2-16 (setup view):** `E` opens the strip in the setup view, like in every other view. The
   row is `views=None`, so a key shown there works. Verified in `extra_out.txt`.
6. **E3-G2-17 (per-kind tokens):** `@owner` and `next <day>` are carried into every plan's
   `owner`/`next` fields and the stored entry. Nothing is dropped and the echo is unchanged. This
   differs from the mirror in two cases, and no example covers either:
   - a `t:` entry stores its `next` (the mirror drops it);
   - an `r:` entry stores its `owner` and `next` (the mirror writes None).
   Every example plan is unchanged.
7. **E3-G2-10:** `open_roadblocks` takes `next` from the follow-up with the latest `at` (ties by
   stored order), not the mirror's last-in-stored-order. Same values on the fixture.
8. **`EntryPlan`:**
   - a dataclass whose `due` is always present (None except for a task);
   - `task_id` defaults to None and is set at commit, once the task exists;
   - `stakeholders` is a `list`, to match `plans.*`. `Entry.stakeholders` stays a tuple (I-G2-1).
9. **Hint width:** the entry hint is `key_line(ENTRY_HINT_PAIRS, width - 2)`, the add strip's
   shipped convention, not the bare content width. `key_line(...,78)` and `key_line(...,80)` give
   the same `hint.plain_80`. 194 and 118 give the full line. All held.
10. **E3-G2-21:** `strip` imports `entries` at the top. `entries` imports `strip.clean_line` lazily
    inside `parse_entry`, and `views.GRID_MONTHS` lazily inside `mon_d`, so incG3's `views` can
    import `entries` without a cycle. Fresh imports were checked both ways.
11. **Commit:**
    - the selection is left unchanged after a `t:` commit (the add strip selects its task; nothing
      pins this here);
    - the save-failure notice is titled `Entry`;
    - entry ids are unique against both the readable ids and the raw stored ids.
12. **Undo:**
    - a record whose `t:` task was deleted by hand removes only the entry, with the non-task
      confirmation;
    - the undo save failure reuses the shipped `fail_save` (title `When`).
13. **`entry_target(board, None, today)`:** "the board's single non-archived project" is read as
    `[p for p in board.projects if not p.archived]`. The mirror counts every project.

## How the examples were run

Scripts and raw outputs are copied to `.dev-flow/2026-12-17-batch-03/incG2/evidence/e4-impl/`.
They were run from `/home/javierg/.hermes/cache/scratch/b56-e4/G2/e4run`. Every expected value is
read from `incG2/examples/examples.json`; none is typed. Each script freezes `date.today()` to
2026-12-17 in `models`, `views`, `app`, `modals`, `dates`, `strip` and `entries`. The pilot runs
`TaskboardApp.run_test` at 196x40 (and 194, 118, 80 for the widths) over boards in temporary
folders. Selections are set through `app.stage_sel`.

- Layer 0: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python run_layer0.py`
- Pilot: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python run_pilot.py`
- Decisions: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python run_extra.py`
- Law guards: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py`

**A script defect, fixed (it was not a code defect).** In its first version, the pilot's no-target
cases (`None` and a stale stage id on the two-project board) committed. The app selects the first
task on every refresh, so `_entry_selection` fell through to `("task", "t-sso")`. That is what
LLR-5717.8 asks for (`selection.stale_stage_then_project`). Those two cases now run on a board with
no task, and every case measures its own baseline. The layer-0 echo already held `echo.no_target`.

Status: every line below marked HELD held. No line did not hold and none could not run.

### Layer 0 output (`run_layer0.py`)

```
HELD      TC-6342 order
HELD      TC-6342 e4 entry
HELD      TC-6342 Entry fields
HELD      TC-6342 stored.roadblock
HELD      TC-6342 stored.with_no_owner
HELD      TC-6342 stored.note
HELD      TC-6342 stored.task
HELD      TC-6342 stored.followup
HELD      TC-6342 stored.resolved
HELD      TC-6343 not_a_list
HELD      TC-6343 non_dicts
HELD      TC-6343 bad_kind
HELD      TC-6343 bad_at
HELD      TC-6343 no_id
HELD      TC-6343 duplicate_id
HELD      TC-6343 over_max_len
HELD      TC-6343 at_max_len
HELD      TC-6343 none_project_len
HELD      TC-6343 non_project_len
HELD      TC-6344 hostile_fields
HELD      TC-6344 hostile_fields_text_len
HELD      TC-6345 open ids
HELD      TC-6345 open_roadblocks.e4
HELD      TC-6345 types.e4
HELD      TC-6345 open_roadblocks.e6
HELD      TC-6345 types.e6
HELD      TC-6346 silent_by_today.e4.2026-12-14
HELD      TC-6346 silent_by_today.e4.2026-12-15
HELD      TC-6346 silent_by_today.e4.2026-12-16
HELD      TC-6346 silent_by_today.e4.2026-12-17
HELD      TC-6346 silent_by_today.e6.2026-12-17
HELD      TC-6346 silent_by_today.e6.2026-12-18
HELD      TC-6346 silent_by_today.e6.2026-12-19
HELD      TC-6346 silent_after_due_followed
HELD      TC-6347 stage_blocked.s1
HELD      TC-6347 stage_blocked.s2
HELD      TC-6347 stage_blocked.s3
HELD      TC-6347 stage_blocked.s4
HELD      TC-6347 stage_blocked.sx
HELD      TC-6347 stage_blocked.None
HELD      TC-6347 ghost.open_roadblocks
HELD      TC-6347 ghost.stage_blocked_s3
HELD      TC-6360 day_label.2026-12-09
HELD      TC-6360 day_label.2026-12-15
HELD      TC-6360 day_label.2026-12-17
HELD      TC-6360 day_label.2026-12-18
HELD      TC-6360 day_label.2026-12-21
HELD      TC-6360 day_label.2026-12-22
HELD      TC-6368 labels.2026-12-09.mon_d
HELD      TC-6368 labels.2026-12-15.mon_d
HELD      TC-6368 labels.2026-12-17.mon_d
HELD      TC-6368 labels.2026-12-18.mon_d
HELD      TC-6368 labels.2026-12-21.mon_d
HELD      TC-6368 labels.2026-12-22.mon_d
HELD      today_label
HELD      TC-6354..6356 parse['el proveedor no entrega la API']
HELD      TC-6354..6356 parse['b: api caída @maria next fri +jlo']
HELD      TC-6354..6356 parse['bloqueo: api caída @maria']
HELD      TC-6354..6356 parse['nota: acme pide facturación']
HELD      TC-6354..6356 parse['tarea: revisar contrato']
HELD      TC-6354..6356 parse['resuelto: servidor de QA reinstalado']
HELD      TC-6354..6356 parse['resolve: servidor de QA reinstalado']
HELD      TC-6354..6356 parse['x: no es tipo']
HELD      TC-6354..6356 parse['t: probar pagos en sandbox fri +jlopez']
HELD      TC-6354..6356 parse['t: revisar contrato']
HELD      TC-6354..6356 parse['t: mañana']
HELD      TC-6354..6356 parse['t: llamar jan 11']
HELD      TC-6354..6356 parse['t: llamar 9999-12-31']
HELD      TC-6354..6356 parse['b: con next no fecha @maria']
HELD      TC-6354..6356 parse['b: con next fri']
HELD      TC-6354..6356 parse['b: next 2026-12-20 y listo']
HELD      TC-6354..6356 parse['r:']
HELD      TC-6354..6356 parse['  b:  api   caída  ']
HELD      TC-6354..6356 parse['B: mayúscula']
HELD      TC-6354..6356 parse['n: ácido']
HELD      TC-6354..6356 parse['n: texto next']
HELD      TC-6359 duplicate +laura
HELD      TC-6359 21 stakeholders
HELD      TC-6352 clean.crlf
HELD      TC-6352 clean.control
HELD      TC-6352 clean.tabs
HELD      TC-6352 clean.unicode
HELD      TC-6352 clean.long_len
HELD      TC-6352 clean.long_tail
HELD      TC-6364 current_stage.2026-11-01
HELD      TC-6364 current_stage.2026-11-20
HELD      TC-6364 current_stage.2026-12-05
HELD      TC-6364 current_stage.2026-12-17
HELD      TC-6364 current_stage.2026-12-31
HELD      TC-6364 current_stage.2027-02-01
HELD      TC-6364/6365 targets.project
HELD      TC-6364/6365 targets.stage_s2
HELD      TC-6364/6365 targets.entry_e5
HELD      TC-6364/6365 targets.entry_e4
HELD      TC-6364/6365 targets.task_t_sso
HELD      TC-6364/6365 targets.none
HELD      TC-6364/6365 targets.unknown_stage
HELD      TC-6364/6365 targets.task_no_stage
HELD      TC-6364/6365 targets.task_ghost_stage
HELD      TC-6364/6365 targets.foreign_entry
HELD      TC-6379 ghost.target_e6
HELD      echo.roadblock_owner_mail
HELD      echo.roadblock_no_owner_default
HELD      echo.note
HELD      echo.note_no_email_stakeholder
HELD      echo.task_with_due
HELD      echo.task_no_due
HELD      echo.followup_next
HELD      echo.followup_no_next
HELD      echo.followup_followed
HELD      echo.resolve_stays_blocked
HELD      echo.resolve_blank_stays_blocked
HELD      echo.resolve_no_roadblock
HELD      echo.no_target
HELD      echo.state_only_cue
HELD      echo.partial_cue
HELD      echo.unknown_owner
HELD      echo.ambiguous_owner
HELD      echo.many_owners
HELD      echo.unknown_stake
HELD      echo.ambiguous_stake
HELD      echo.resolve_with_stake
HELD      echo.empty_no_target
HELD      echo.resolve_none_multi
HELD      echo.resolve_no_roadblock_e3
HELD      echo.resolve_no_roadblock_e5
HELD      echo.b: alone
HELD      echo.resolve_no_roadblock_none_single
HELD      echo.empty_single_cue
HELD      TC-6360 echo.roadblock_default_with_holiday
HELD      TC-6360 holiday plan next
HELD      TC-6362 echo.resolve_back_on_track
HELD      TC-6378 commit_hostile.at_max_echo
HELD      TC-6378 999 accepted
HELD      TC-6379 ghost.followup_echo
HELD      TC-6379 ghost.resolve_echo
HELD      TC-6379 ghost.roadblock_refused
HELD      TC-6379 ghost.note_on_task_entry_refused
HELD      TC-6379 ghost.followup_plan
HELD      TC-6379 ghost.resolve_plan
HELD      plans.roadblock_owner (no due)
HELD      plans.roadblock_owner
HELD      plans.roadblock_no_owner (no due)
HELD      plans.roadblock_no_owner
HELD      plans.note_s2 (no due)
HELD      plans.note_s2
HELD      plans.followup (no due)
HELD      plans.followup
HELD      plans.followup_no_next (no due)
HELD      plans.followup_no_next
HELD      plans.resolved (no due)
HELD      plans.resolved
HELD      plans.resolved_blank (no due)
HELD      plans.resolved_blank
HELD      plans.task
HELD      TC-6350 echo_cut.full_len
HELD      TC-6350 echo_cut.cut_194
HELD      TC-6350 echo_cut.cut_194_len
HELD      TC-6350 echo_cut.cut_80
HELD      TC-6350 echo_cut.cut_80_len
HELD      TC-6373 outcomes.roadblock_owner
HELD      TC-6373 outcomes.roadblock_no_owner
HELD      TC-6373 outcomes.note
HELD      TC-6373 outcomes.followup_next
HELD      TC-6373 outcomes.followup_no_next
HELD      TC-6373 outcomes.resolved
HELD      TC-6373 outcomes.task
HELD      hint.pairs
HELD      TC-6350 hint.plain_194
HELD      TC-6350 hint.plain_118
HELD      TC-6350 hint.plain_80
HELD      placeholder
HELD      cue
HELD      messages
HELD      constants
HELD      TC-6348 one E row
HELD      TC-6348 key_row
HELD      TC-6348 after add_task
HELD      TC-6348 key_token in primary bar

179/179 held
```

### Pilot output (`run_pilot.py`)

```
HELD      AT-5713 E opens one entry strip (view 3)
HELD      AT-5713 focused, empty, placeholder (view 3)
HELD      AT-5713 height 3 + hint row (view 3)
HELD      AT-5713 empty echo is the cue (view 3)
HELD      AT-5713 hint at 196 (view 3)
HELD      AT-5713 E again: one strip, typed (view 3)
HELD      TC-6351 esc closes unchanged (view 3)
HELD      AT-5713 E opens one entry strip (view 4)
HELD      AT-5713 focused, empty, placeholder (view 4)
HELD      AT-5713 height 3 + hint row (view 4)
HELD      AT-5713 empty echo is the cue (view 4)
HELD      AT-5713 hint at 196 (view 4)
HELD      AT-5713 E again: one strip, typed (view 4)
HELD      TC-6351 esc closes unchanged (view 4)
HELD      AT-5713 E while the add strip is open: one strip
HELD      TC-6350 partial line shows the cue
HELD      TC-6351 tab/shift+tab keep focus on the strip input
HELD      TC-6357 enter on the cue: strip open, no write
HELD      AT-5713 E over the help modal opens no strip
HELD      AT-5713 E over the added list opens no strip
HELD      AT-5713 E over the capture view opens no strip
HELD      TC-6350 hint at 194
HELD      TC-6350 echo cut at 194
HELD      TC-6350 hint at 80
HELD      TC-6350 echo cut at 80
HELD      TC-6350 hint at 118
HELD      TC-6353 key names insert text, no seat action
HELD      TC-6352 pasted CRLF/controls cleaned
HELD      TC-6352 250-char paste capped
HELD      AT-5719 roadblock_owner: one save, strip closed, one undo record
HELD      TC-6373 roadblock_owner: outcome on the status line, no toast
HELD      LLR-5717.3 roadblock_owner: ten keys in order, at today, id
HELD      AT-5711 stored.roadblock except id
HELD      AT-5711 no-entry project gains no key
HELD      TC-6373 status_line.roadblock_owner
HELD      TC-6374 roadblock_owner: u removes only that entry (one save)
HELD      TC-6374 roadblock_owner: undo confirmation
HELD      AT-5719 roadblock_no_owner: one save, strip closed, one undo record
HELD      TC-6373 roadblock_no_owner: outcome on the status line, no toast
HELD      LLR-5717.3 roadblock_no_owner: ten keys in order, at today, id
HELD      TC-6358 stored.with_no_owner except id
HELD      TC-6374 roadblock_no_owner: u removes only that entry (one save)
HELD      TC-6374 roadblock_no_owner: undo confirmation
HELD      AT-5719 note: one save, strip closed, one undo record
HELD      TC-6373 note: outcome on the status line, no toast
HELD      LLR-5717.3 note: ten keys in order, at today, id
HELD      TC-6366 plans.note_s2 stored
HELD      TC-6374 note: u removes only that entry (one save)
HELD      AT-5719 followup_next: one save, strip closed, one undo record
HELD      TC-6373 followup_next: outcome on the status line, no toast
HELD      LLR-5717.3 followup_next: ten keys in order, at today, id
HELD      TC-6361 followup_next stored
HELD      TC-6361 followup_next: e4 next/silent after commit
HELD      TC-6374 followup_next: u removes only that entry (one save)
HELD      TC-6374 followed roadblock reverts
HELD      AT-5719 followup_no_next: one save, strip closed, one undo record
HELD      TC-6373 followup_no_next: outcome on the status line, no toast
HELD      LLR-5717.3 followup_no_next: ten keys in order, at today, id
HELD      TC-6361 followup_no_next stored
HELD      TC-6361 followup_no_next: e4 next/silent after commit
HELD      TC-6374 followup_no_next: u removes only that entry (one save)
HELD      AT-5719 resolved: one save, strip closed, one undo record
HELD      TC-6373 resolved: outcome on the status line, no toast
HELD      LLR-5717.3 resolved: ten keys in order, at today, id
HELD      TC-6362 resolved: only e4 open, s3 still blocked
HELD      TC-6374 resolved: u removes only that entry (one save)
HELD      TC-6374 resolved: undo confirmation
HELD      TC-6374 resolved roadblock open again
HELD      AT-5719 task: one save, strip closed, one undo record
HELD      TC-6373 task: outcome on the status line, no toast
HELD      LLR-5717.3 task: ten keys in order, at today, id
HELD      TC-6367 plans.task_fields
HELD      TC-6367 task_id == task.id; created stamped
HELD      TC-6367 entry equals stored.task except ids
HELD      TC-6367 board file task holds stage s3, created, no extra stage
HELD      TC-6367 task_stage after reload
HELD      TC-6373 status_line.task
HELD      TC-6374 task: u removes only that entry (one save)
HELD      TC-6374 task: u removes the task too
HELD      TC-6374 task: undo confirmation
HELD      TC-6351 ctrl+m commits one entry, no modal
HELD      TC-6374 commit wrote an entries key
HELD      TC-6374 commit + undo on an entry-less project restore the bytes
HELD      TC-6374 undo.stage_gone
HELD      TC-6374 undo.task_stage_gone
HELD      TC-6374 record whose entry is gone: skipped, no write
HELD      TC-6374 record whose stored value became 7: skipped, no write
HELD      TC-6375 save failure on 'n: algo': memory, stack, strip, notice, file
HELD      TC-6375 save failure on 't: algo fri': memory, stack, strip, notice, file
HELD      TC-6375 one birth line stays after the failed t: commit
HELD      TC-6376 undo save failure after 'n: algo': restored, record re-pushed, notice
HELD      TC-6376 second u after the fix removes it ('n: algo')
HELD      TC-6376 undo save failure after 't: algo fri': restored, record re-pushed, notice
HELD      TC-6376 second u after the fix removes it ('t: algo fri')
HELD      TC-6363/6365/6358/6359 enter refused 'n: algo' on ('task', 't-nostage')
HELD      TC-6363/6365/6358/6359 enter refused 'n: algo' on ('task', 't-ghost')
HELD      TC-6363/6365/6358/6359 enter refused 'r: listo' on ('stage', 'p-portal', 's3')
HELD      TC-6363/6365/6358/6359 enter refused 'r: listo' on ('entry', 'p-portal', 'e3')
HELD      TC-6363/6365/6358/6359 enter refused 'r: listo' on ('entry', 'p-portal', 'e5')
HELD      TC-6363/6365/6358/6359 enter refused 'b: algo @nadie' on ('stage', 'p-portal', 's3')
HELD      TC-6363/6365/6358/6359 enter refused 'b: algo @ma' on ('stage', 'p-portal', 's3')
HELD      TC-6363/6365/6358/6359 enter refused 'b: algo @maria @luis' on ('stage', 'p-portal', 's3')
HELD      TC-6363/6365/6358/6359 enter refused 'n: algo +nadie' on ('stage', 'p-portal', 's3')
HELD      TC-6363/6365/6358/6359 enter refused 'n: algo +ma' on ('stage', 'p-portal', 's3')
HELD      TC-6365 enter refused 'n: algo' on None (two projects, no task)
HELD      TC-6365 enter refused 'n: algo' on ('stage', 'p-portal', 'nope') (two projects, no task)
HELD      TC-6363 r: with no selection on a one-project board
HELD      TC-6377 commit_hostile.not_a_list
HELD      TC-6377 commit_hostile.over_max
HELD      TC-6377 commit_hostile.non_dict_items
HELD      TC-6377 non_dict_items_stored_len
HELD      TC-6378 full log refused, nothing written
HELD      TC-6380 selection.stage_sel_entry_e5
HELD      TC-6380 selection.stage_sel_stage_s2
HELD      TC-6380 selection.stage_sel_task_t_sso
HELD      TC-6380 selection.foreign_entry_then_task
HELD      TC-6380 selection.stale_stage_then_project
HELD      TC-6380 selection.nothing
HELD      TC-6380 no incG2 selection attribute

119/119 held
```

### Decisions output (`run_extra.py`)

```
HELD      D5 E in the setup view opens the entry strip
HELD      D4 E in a lens is refused like a (no strip, one warning)

2/2 held (extra)
```

### Law guards (pytest, the six files)

```
FAILED tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat
FAILED tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words
2 failed, 71 passed in 116.74s (0:01:56)
```
The first is F1 (the README row) and the second is F2 (`KEYBAR_BASE` gantt 80 primary). The markup
census and markup sites passed with no new exemption.

## git diff --stat

```
 taskboard/app.py    | 181 ++++++++++++++++++++++++++++++++++++++++++++++-
 taskboard/keymap.py |   4 ++
 taskboard/strip.py  | 199 +++++++++++++++++++++++++++++++++++++++++++++++++---
 3 files changed, 371 insertions(+), 13 deletions(-)

?? taskboard/entries.py (new, untracked):
394 taskboard/entries.py
```
