# E5 review — incG3, the stage gantt and the log band (batch 2026-12-17-batch-03)

Reviewer: E5 code and security, one pass (Claude Opus 5.5). Tree: `/home/javierg/github/taskboard-wt/g3-rev`,
HEAD `21bfde0` (all four increments merged, GREEN). Diff read: `git diff 5f49908 HEAD -- taskboard/views.py
taskboard/app.py taskboard/keymap.py` (the incG3 parts: `_stage_scope` … `stage_gantt`, the `render_view`
dispatcher, `stage_sel`/`_stage_rows`, `action_cursor`/`_select_first`/`_stage_sel_reset`/`refresh_view`
stage branches, `action_stage_move`, the focus/lens hooks, the `<`/`>` seat rows). Also read: incG3
`01-requirements.md` (§1, HLR-5721..5729, LLR-5729.*, §9), `02-test-cases-G3.md`, `00-e1-rulings.md`,
`00-e3-rulings.md`, `tests/stage_gantt_fixture.py`, `tests/test_stage_gantt_{keys,frame,lower}.py`, the
law-guard diffs.

Every process that imported `taskboard` ran with `HOME=$(mktemp -d)`, `PYTHONDONTWRITEBYTECODE=1` and
`-p no:cacheprovider`. The probes live outside the worktree in `/tmp/e5probe/g3/` and build their boards
under pytest's `tmp_path` with the suite's fixture (frozen today 2026-12-17, recorded clipboard). No git
command changed state. This file is the only file written in the worktree.

**Counts: 0 BLOCKER · 2 MAJOR · 3 MINOR.**

## Findings

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-G3-1 | design-gap | MAJOR | **A stored date at the edge of Python's range crashes the app when the stage gantt is drawn.** A stage `start` of `0001-01-01`, an `end` or a `closed` of `9999-12-31`, or an entry `at` of `0001-01-01` makes `_stage_axis` raise `OverflowError` (`lo = min(days) - timedelta(days=1)` / `hi = max(days) + timedelta(days=1)`, `views.py:4329-4330`). The exception escapes `refresh_view`, so `3` kills the app. The multi-project 32-day cap is applied only after the subtraction, so every scope is affected, `* every board` included: one hostile board in the registry crashes the owner's gantt. HLR-5729 says the view never raises on a hostile stage or entry. LLR-5729.4 covers only absent or unparsable dates, so the requirement missed this case. The editor's date words refuse `9999-12-31` and `0001-01-01` (`read_date_word` → `DateWordError`), so the path is a stored, synced or lens-read file, not typing. The shipped gantt has the same defect for a task date (P5 below): the class already existed, and incG3 adds four new inputs to it. | Run P4/P5, pasted below. | In `_stage_axis`, drop or clamp days outside a bounded window (for example TODAY ± N years, never closer than one day to `date.min`/`date.max`) before the margins, and let `◂`/`▸` mark the cut bars. Amend LLR-5729.4 with an *out-of-range date* clause, add TC-6414 rows for `0001-01-01`/`9999-12-31` in start, end, closed and `at`, and update the graph. Record the task-date twin in `gantt_axis` (shipped) for the backlog. |
| E5-G3-2 | design-gap | MAJOR | **In the stage mode, a selection made outside the row walk is thrown away.** `_select_first`'s stage branch (`app.py:4241-4246`) calls `_mirror_stage_sel()`, which overwrites `selected_task_id` from `stage_sel` (`app.py:4349-4353`). Nothing ever sets `stage_sel` from `selected_task_id`. So `jump_to` (`app.py:4911-4929`) sets the task, `refresh_view` erases it, and `jump_to` then reports a **false** `«<title>» is not drawn in this view`. This regresses shipped flows whenever the target board has stages: `↵` on another board's row in a lens (the very flow the `<`/`>` refusal names, «↵ opens it there»), the agenda `A` and list `N` `↵`, the details-view link jumps, and undo's reselect (`u` leaves the selection on the stage row, not the restored task). It writes no data, but it breaks navigation, and the refusal message points the user to a dead end. LLR-5729.1 defines `stage_sel` only from the drawn rows and says nothing about outside selections. | Run P6/P7, pasted below. Shipped control: the same jump on the stage-less fixture selects `t-mesa` with no toast. | In the stage mode, take an outside `selected_task_id` into `stage_sel = ("task", id)` when that row is drawn, healing it otherwise. Do it in `jump_to`, or in `_select_first` when `selected_task_id` is set and differs from the `stage_sel` task; undo's and add's selections follow. Add an LLR-5729.1 clause and tests: `↵` from `# acme` onto Operación selects `t-mesa` with no toast, the agenda `↵`, and `<` then `u` reselecting `t-pagos`. |
| E5-G3-3 | design-gap | MINOR | **The Windows/latam key record names the wrong physical keys.** The `keymap.py:113-117` comment and requirements §9 say `<`/`>` are Shift+`,`/Shift+`.` on a Spanish/latam layout. On the standard Spain-Spanish and Latin American layouts they sit on the dedicated ISO key left of `Z` (`<`, and `>` with Shift); Shift+`,` gives `;` and Shift+`.` gives `:`. That is layout knowledge; I did not run it on Windows. Delivery is unaffected, because the console reports the character and `_character_to_key("<") == "less_than_sign"` (TC-6419 green). But the owner's manual Windows checklist would test the wrong keys, and an ANSI-shaped latam laptop without the 102nd key reaches `<`/`>` only by AltGr or the palette. | `keymap.py:113-117`; §9 rows `<`/`>`; TC-6419 PASSED (pasted). | Correct the comment and the §9 text (the ISO `<>` key; on keyboards without it, the palette `;` → `< Stage−`/`> Stage+`). No code change. |
| E5-G3-4 | impl | MINOR | **The gantt key bar shows fewer keys (accepted re-baseline, recorded for the owner).** In the gantt's more layer at 118 columns, `W` and `m` (Chain, a view the owner uses) now overflow into `+12`; `C` was already lost to incG2's `E`. At 196/194, the owner's widths, every key still shows, but `4 Kanban  5 Focus` shrink to bare `4  5`. R-E4-3 accepted the computed baselines, and the law guards pass. | Key bars base vs HEAD, pasted below; `test_TC_203…` PASSED. | None required. If the owner wants the words back, give `<`/`>` a lower show priority in the more layer. |
| E5-G3-5 | impl | MINOR | **Two safety tests assert less than their case rows claim.** (a) TC-6413's `head` surface is passed by the board chip: `line.find(H)` finds the chip's `H` first. The focus suffix is checked only by `"(focused: " + H in ls[0]`, which still holds if a trailing backslash is doubled. (b) TC-6489 checks the warning with `in toasts(app)`, so a double `notify` also passes, although the threshold says *one* warning. The product is correct on both (P3 prints `'(focused: [Ops] «[b]x[/b]» \\) '`, one backslash then `)`; P1 shows exactly one toast). | Test code `tests/test_stage_gantt_keys.py:502, 515, 689`; P1/P3 pasted. | (a) Assert `("(focused: " + H + ")") in ls[0]`. (b) Assert that the count of `(msg, "warning", False)` is 1. |

## Runs (pasted)

**Targeted test files plus law guards.** `test_stage_gantt_{keys,frame,lower}.py`, `test_markup_census.py`,
`test_keymap.py`, `test_readme.py`:
```
107 passed in 205.81s (0:03:25)
exit=0
```
**The safety nodes, verbose:**
```
tests/test_stage_gantt_keys.py::test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings PASSED
tests/test_stage_gantt_keys.py::test_TC_6419_LLR_5729_9_windows_delivery_and_palette_fallback PASSED
tests/test_stage_gantt_keys.py::test_TC_6413_LLR_5729_3_every_surface_paints_names_literally PASSED
tests/test_stage_gantt_keys.py::test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values PASSED
tests/test_stage_gantt_keys.py::test_TC_6420_LLR_5729_5_stage_moves_and_refusals PASSED
tests/test_stage_gantt_keys.py::test_TC_6489_LLR_5729_6_save_failure_rolls_the_move_back PASSED
tests/test_stage_gantt_keys.py::test_TC_6490_LLR_5729_7_refused_off_the_stage_mode PASSED
tests/test_stage_gantt_keys.py::test_TC_6491_LLR_5729_8_undo_restores_the_previous_stage PASSED
====================== 8 passed, 12 deselected in 28.43s =======================
tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words PASSED
tests/test_quick_add.py::test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged PASSED
```

**P1: a failed save rolls the move back (data safety, R-E5-1 pattern).** `Board.save_atomic` raises
`PermissionError(13, "Permission denied")`, then `<` on `t-pagos`:
```
P1 stage after <: s3 | undo len 0 -> 0 | files unchanged: True | toasts: [('Could not save the board: [Errno 13] Permission denied', 'warning', False)] | status has outcome: False
```

**P2: a lens own-row move writes only the open board, and undo reverts the file.** `* every board`, `t-pagos` (own row), `<`, then `u`:
```
P2 walked to own t-pagos: True ('task', 't-pagos')
P2 after <: file stage = s2 | status: ['Pasarela de pagos moved to Diseño · u undo'] | other boards unchanged: True | still in lens: True | stage_sel: ('task', 't-pagos')
P2 after u: file stage = s3
```
A foreign row writes nothing: TC-6420 part 4 compares every board's bytes after `<` and `>` on `ops:t-mesa`. PASSED above.

**P3: board text never becomes markup.** The project is named `[Ops] «[b]x[/b]» \`. Stage s3 and entry e6 hold
`[@click=app.quit]Q[/]` plus CR-LF and TAB:
```
P3 head focus suffix: '(focused: [Ops] «[b]x[/b]» \\) '
P3 lines with literal [@click: 7
    '  ▲ [@click=app.quit]Q[/] a b… ··┆·············┆·············┆·············┣━━━━━━━━━━━━━━━━━━━╎━━━━━━━━━━━━┫········┆··'
    '  [@click=app.quit]Q[/] a b c  ··┆·············┆·············┆·············┆·············┆···+·╎·······┆·············┆··'
    '    ▲ [@click=app.quit]Q[/] …  ··┆·············┆·············┆·············┆·············┆·▲━•━╎·◇·····┆·············┆··'
P3 spans carrying meta (@click): 0
P3 CR/LF/TAB in plain: False False | 'a b c' kept: True
```
By reading only, not run: the stage-move outcome goes to `StatusLine`, a `Static(markup=False)`
(`ribbon.py:91`, `markup=False` at `:114`), and every refusal uses `notify(..., markup=False)`.

**P4/P5: dates at the edge of the range (E5-G3-1).** The fixture board with one field changed, scope `board`, keys `3`:
```
P4 stage_start_year1: raised -> OverflowError: date value out of range (3.01s)
P4 stage_end_9999: raised -> OverflowError: date value out of range (3.13s)
P4 entry_at_year1: raised -> OverflowError: date value out of range (3.09s)
P4 stage_closed_9999: raised -> OverflowError: date value out of range (3.11s)
P4 stage_start_1900: raised -> None: None (0.50s)
```
Traceback, innermost frames: `app.py:5765 action_view → app.py:5664 refresh_view → views.py:10013
render_view → views.py:5028 stage_gantt → views.py:4329 _stage_axis` → `OverflowError: date value out of range`.
Shipped twin, a milestone due `9999-12-31`:
```
P5 staged=False: milestone due 9999-12-31 -> raised OverflowError
P5 staged=True: milestone due 9999-12-31 -> raised OverflowError
```
The editor refuses both dates: `read_date_word("9999-12-31")` and `("0001-01-01")` raise `DateWordError not a date word`.

**P6/P7: a selection from outside the walk (E5-G3-2).** `# acme` lens, `ops:t-mesa` selected, `↵`:
```
P6 staged=True: on ops:t-mesa=True sel=ops:t-mesa
P6 staged=True: after ↵ board=ops lens=False view=gantt selected_task_id=None stage_sel=None
P6 staged=True: toasts: ['Mesa de ayuda Acme is not drawn in this view']
P6 staged=False: on ops:t-mesa=True sel=ops:t-mesa
P6 staged=False: after ↵ board=ops lens=False view=gantt selected_task_id=t-mesa stage_sel=None
P6 staged=False: toasts: []
P7 before u: stage_sel ('stage', 'p-portal', 's2') selected None
P7 after u: t-pagos stage s3 | stage_sel ('stage', 'p-portal', 's2') | selected None
```
The P6 core, for the record:
```python
await open_scope(pilot, "lens_acme"); await walk_to(pilot, ("task", "ops:t-mesa"))
await press(pilot, "enter")   # → board ops, gantt, stage mode
print(app.selected_task_id, app.stage_sel, [str(n.message) for n in app._notifications])
```

**Key bars, base `5f49908` vs HEAD (E5-G3-4)**, `key_bar_plain(w, "gantt", "more")`:
```
base 118 | ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m  C +9
HEAD 118 | ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  <  >  !  b  +  -  w +12
base 196 | ? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5 Focus  6  7 … ←  →
HEAD 196 | ? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4  5  6  7 … ←  →
```

**Lenses checked, nothing found:**
- **Key conflicts.** No other binding uses `less_than_sign`/`greater_than_sign` in `taskboard/*.py`. TC-6412 passes.
- **Undo.** Plain-entry `{"task_id", "fields": {"stage": before}}`. TC-6491 passes. P2 confirms that undo writes the open board in a lens.
- **The legacy store.** `extra["stage"]` is never written (`models._to_dict` pops it).
- **The shipped gantt without stages.** It stays byte-identical (TC-6384 in the 107-pass run).
- **Hostile names.** Every stored name reaches the frame through `_literal_cell`/`_literal` after a plain cut. The `[reverse]` and `c()` wrappers enclose only escaped text. `_stage_fit_row` re-literalises the plain text on overflow.

## Full/partial re-check (card point 4)

I re-read every row of `02-test-cases-G3.md` against its test. Changes:

| case | was | now | why |
|---|---|---|---|
| LLR-5729.4/3 | partial | **full** | Since R-E4-3 F1 the test asserts `ls[i].rstrip() == base.rstrip()`, the whole LOG row with its count chip. That is the amended threshold (the `nope` entry is not counted). The row's reason is stale. |
| LLR-5729.3/1 | full | **partial** | The `head` surface is passed by the board chip's occurrence, and the focus suffix's trailing backslash is not pinned (E5-G3-5a). The product is correct (P3). |
| LLR-5729.6/1 | full | **partial** | "One warning" is asserted with `in`, not a count. Repaint is not asserted (E5-G3-5b). The product is correct (P1). |
| LLR-5729.2/4 | partial | partial (new reason) | The key bars were re-baselined at integration (R-E4-3), and TC-203/TC-6175 pass. The case's reason "not re-baselined by E4" is stale. It stays partial because `KEYBAR_BASE` is a literal in the test, so the test cannot show "derived from the seat, never typed". |

Every other mark holds as written: the 107-pass run confirms that each named test exists and passes, and the
assertions I read match the thresholds. The remaining partials are justified as stated: LLR-5721.2/2,
5721.4/6, 5721.6/1, 5727.6/4, 5727.9/2, 5728.1/4, 5728.4/2 (retro), 5729.1/4, 5729.3/4 and 5729.9/2.
**Net: 3 marks changed (1 partial→full, 2 full→partial) and 1 reason updated, of 159 rows.**

## Checks not run, and why

- **Windows Terminal runtime for `3`, `#`, `F`, `E`, `<`, `>`, `↵`:** there is no Windows host here. Delivery rests on §9's
  source reading and TC-6419 (XTermParser and `_character_to_key`), which passed. E5-G3-3's layout claim is
  standard-layout knowledge, not a run.
- **The owner's Linux path (kitty keyboard protocol through herdr, latam layout):** no real terminal was driven.
  Only Textual's parser was exercised.
- **CRLF/IME paste in the `E` line:** that is incG2's strip code, outside incG3's diff. For incG3 I verified only that
  stored CR/LF/TAB in names and entries paint as single spaces with no control byte (P3).
- **A real `PermissionError` from the filesystem on a stage move (chmod or a Windows file lock), and
  `write_atomic`'s `os.replace` on Windows:** the failure was simulated by monkeypatching `save_atomic`
  (P1, TC-6489). The real errno and Windows replace semantics were not exercised.
- **Frame cost of repeated `_stage_scope` calls per key** (`_is_finished` → `open_roadblocks`, up to 3 renders per
  refresh): not measured. It is already a backlog item (R-E4-3 F5).
- **The `L` link mode and the `?` help opened from the stage gantt:** they draw the shipped gantt and legend by
  design (§10 Q2) and were not reviewed.
- **The whole suite and a mutation re-run:** excluded by the owner's segmented-test rule. Mutation testing is E4's.
