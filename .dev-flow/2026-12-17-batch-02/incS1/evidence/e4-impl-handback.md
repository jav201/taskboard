# E4 implementer hand-back — incS1 (taskboard, batch 2026-12-17-batch-02)

Files changed (only the owned group files):
- `taskboard/strip.py` (new, 420 lines)
- `taskboard/app.py`
- `taskboard/keymap.py`
- `taskboard/models.py`

## Git diff --stat

```
$ git diff --stat
 taskboard/app.py    | 168 +++++++++++++++++++++++++++++++++++++++++++++++++++-
 taskboard/keymap.py |  13 +++-
 taskboard/models.py |   2 +-
 3 files changed, 178 insertions(+), 5 deletions(-)
$ wc -l taskboard/strip.py
420 taskboard/strip.py
$ git status --short
 M taskboard/app.py
 M taskboard/keymap.py
 M taskboard/models.py
?? taskboard/strip.py
```

(`git diff --stat` omits the untracked new file `taskboard/strip.py`; its 420 lines are listed above.)

## Deviations from the graph / notes

1. **`BoardView` made focusable (`class BoardView(Static, can_focus=True):`)** —
   the graph says `_close_when_strip`/`_on_when_cancelled` return focus to
   `#board`; the shipped `BoardView` was a non-focusable `Static`, so
   `set_focus(#board)` would be a no-op. No graph node names `BoardView`; the
   behaviour now matches the graph (`app.focused` is `#board` after `esc`).
2. **`_week_shift(delta)` private helper** shared by `action_week_later` and
   `action_week_earlier`; both graph actions exist with the specified `sd`/`dd`
   and refusal behaviour. Structural only, no behavioural deviation.
3. **Strip widget hooks/shape.** `WhenStrip`/`WhenStripInput` use the pinned
   names; `WhenStrip` accepts `(app, task, *, echo, kind)` and exposes
   `add_bindings()`/`add_hint()` no-op hooks for incS2's rebase (E3-S1-10).
   `WhenStripInput` implements the cleaning in `_on_paste` (plus a public
   `on_paste` alias), `action_paste` and `_on_key`, with private helpers
   `_soft_clean`/`_typed_insert`/`_insert_cleaned`. `WhenStrip` also has
   `show_refusal(text)` (paints markup-inert text) for reuse.
4. **E3-S1-14 addendum (direct/clear write failure path)** — implemented in
   `_commit_when`: direct/clear uses `self.board.save_atomic()`, and on
   `OSError`/`PermissionError` restores the pre-commit snapshot fields, pops
   the pushed undo entry, refreshes, and calls
   `notify("Could not save the board: …", title="When", severity="warning",
   markup=False)`; the strip stays open. **Not done:** adding a new If
   requirement/NC to `01-requirements.md` and a Windows CI test — both are
   outside the four source files this group owns, so they are left to the
   conductor / E4 test-and-doc group.
5. **E3-S1-10 / E3-S1-5 addenda** — incS2's `StripLine*` rebase and incS3's
   key-bar fixture re-baseline are outside the owned files and were not
   edited; the pinned shared base/hooks are in place for the first.
6. **`check_action` blocks `"focus_next"`, `"focus_previous"`, `"escape"`,
   `"tab"`, `"shift+tab"`** while a strip is mounted, in addition to all
   `SEAT_ACTIONS`; this covers both Textual action names and the graph's
   example wording (`action focus_exit or escape`).
7. **Echo width note:** `echo.due_fri.text` is 120 cells; at the 118-column
   test width the echo line is cut per LLR-5654.6 (last cell `…`) while at
   ≥120 columns it equals `echo.due_fri.text` exactly. This is the required
   width cut, not a text deviation.

## Examples run

All probes were run with the throwaway HOME rule and the project interpreter,
from the repository root. Probe scripts are in `/home/javierg/.hermes/cache/scratch/`.

### 1. Pure layer (strip.Echo / WhenPlan / clean_line / parse_when / echo_due,
KEYMAP, models.apply_plan FIXED 7) — HELD

Command:

```
$ cd /home/javierg/github/taskboard-wt/s1-impl
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_s1_probe.py
```

Output:

```
PASS clean_line control
PASS clean_line control_tab
PASS clean_line crlf
PASS clean_line lf
PASS clean_line cr
PASS clean_line long
PASS clean_line ime
PASS parse_when fri
PASS parse_when start fri
PASS parse_when START fri
PASS parse_when start  jan 11
PASS parse_when start
PASS parse_when none
PASS parse_when None
PASS parse_when start none
PASS parse_when clear
PASS parse_when empty
PASS parse_when crlf
PASS echo due_fri no-mutation
PASS echo due_fri text
PASS echo due_fri ok
PASS echo due_fri plan
PASS echo four_pushes no-mutation
PASS echo four_pushes text
PASS echo four_pushes ok
PASS echo four_pushes plan
PASS echo due_plus3d no-mutation
PASS echo due_plus3d text
PASS echo due_plus3d ok
PASS echo due_plus3d plan
PASS echo start_fri no-mutation
PASS echo start_fri text
PASS echo start_fri ok
PASS echo start_fri plan
PASS echo start_on_empty no-mutation
PASS echo start_on_empty text
PASS echo start_on_empty ok
PASS echo start_on_empty plan
PASS echo due_clear no-mutation
PASS echo due_clear text
PASS echo due_clear ok
PASS echo due_clear plan
PASS echo start_clear no-mutation
PASS echo start_clear text
PASS echo start_clear ok
PASS echo start_clear plan
PASS echo empty no-mutation
PASS echo empty text
PASS echo empty ok
PASS echo empty plan
PASS echo unchanged no-mutation
PASS echo unchanged text
PASS echo unchanged ok
PASS echo unchanged plan
PASS echo clear_absent no-mutation
PASS echo clear_absent text
PASS echo clear_absent ok
PASS echo clear_absent plan
PASS echo refused no-mutation
PASS echo refused text
PASS echo refused ok
PASS echo refused plan
PASS echo refused_start no-mutation
PASS echo refused_start text
PASS echo refused_start ok
PASS echo refused_start plan
PASS echo start_alone no-mutation
PASS echo start_alone text
PASS echo start_alone ok
PASS echo start_alone plan
PASS echo clear_word_refused no-mutation
PASS echo clear_word_refused text
PASS echo clear_word_refused ok
PASS echo clear_word_refused plan
PASS echo milestone_start no-mutation
PASS echo milestone_start text
PASS echo milestone_start ok
PASS echo milestone_start plan
PASS echo milestone_start_none no-mutation
PASS echo milestone_start_none text
PASS echo milestone_start_none ok
PASS echo milestone_start_none plan
PASS echo due_before_start no-mutation
PASS echo due_before_start text
PASS echo due_before_start ok
PASS echo due_before_start plan
PASS echo start_after_due no-mutation
PASS echo start_after_due text
PASS echo start_after_due ok
PASS echo start_after_due plan
PASS echo direct_due_today no-mutation
PASS echo direct_due_today text
PASS echo direct_due_today ok
PASS echo direct_due_today plan
PASS echo direct_start_today no-mutation
PASS echo direct_start_today text
PASS echo direct_start_today ok
PASS echo direct_start_today plan
PASS echo long_cut_118 no-mutation
PASS echo long_cut_118 text
PASS echo long_cut_118 ok
PASS echo long_cut_118 plan
PASS hostile control echo
PASS hostile control_tab echo
PASS hostile crlf echo
PASS hostile lf echo
PASS hostile cr echo
PASS hostile long echo
PASS hostile ime echo
PASS hostile out_of_range echo
PASS date word fri
PASS date word +3d
PASS date word +2w
PASS date word jan 11
PASS date word eom
PASS date word today
PASS date word tomorrow
PASS date word 2026-12-18
PASS date word friday
PASS date word dec 25
PASS none not passed to read_date_word
PASS KEYMAP delete row
PASS KEYMAP d row
PASS KEYMAP d views
PASS KEYMAP w row
PASS KEYMAP w views
PASS KEYMAP W row
PASS KEYMAP W views
PASS one delete row keys delete
PASS no d delete alias
PASS fit_bar swimlanes has d/w/W
PASS fit_bar agenda has d/w/W
PASS fit_bar gantt has d/w/W
PASS fit_bar kanban has d/w/W
PASS fit_bar focus has d/w/W
PASS fit_bar chainmap has d/w/W
PASS fit_bar setup lacks d/w/W
PASS fit_bar flow lacks d/w/W
PASS fit_bar standup lacks d/w/W
PASS fit_bar people lacks d/w/W
PASS fixed7 applied
FAILURES: 0
```

Status: **held** (all pure examples: Echo, WhenPlan plans, clean_line, parse_when, echo_due texts/ok/plans/no-mutation, hostile inputs, date words, "none" never to read_date_word, KEYMAP rows/views/fit_bar, FIXED 7 apply_plan).

### 2. App pilot probe 1 — strip surface, echo, commit, clear, refusal,
hostile paste/ctrl+v/typing, week shift, keys, tabs, width cuts, markup — HELD

Command:

```
$ cd /home/javierg/github/taskboard-wt/s1-impl
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_s1_app_probe.py
```

Output:

```
PASS one WhenStrip
PASS strip focused
PASS input empty
PASS no modal
PASS initial echo
PASS strip above statusbar
PASS board still rendered
PASS second d typed
PASS backspace cleared
PASS input fri
PASS echo due_fri
PASS board bytes unchanged after typing
PASS task dates unchanged
PASS esc closes strip
PASS focus back on board
PASS dates unchanged after esc
PASS undo stack unchanged after esc
PASS moved map due_fri
PASS outcome due_fri_118
PASS outcome title Move
PASS strip closed after enter
PASS undo stack +1
PASS undo restores all
PASS typed start fri value
PASS echo start_fri
PASS direct set stored
PASS direct outcome
PASS direct title When
PASS direct undo restores None
PASS clear due None
PASS clear outcome
PASS clear undo restores
PASS refused echo
PASS refusal keeps strip
PASS refusal focus stays
PASS refusal no board write
PASS refusal no outcome
PASS paste crlf value
PASS paste crlf echo
PASS ctrl+v crlf value
PASS paste long value len
PASS paste long echo
PASS paste control value
PASS paste control echo
PASS paste tab value
PASS ime value
PASS ime echo
PASS out of range echo
PASS w moved
PASS w outcome
PASS w undo restores
PASS W moved
PASS W outcome
PASS week refusal text
PASS week refusal warning markup
PASS week refusal no write
PASS delete opens modal
PASS d opens strip not modal
PASS gantt tab focus stays
PASS gantt tab strip stays
PASS gantt shift+tab focus stays
PASS gantt escape closes
PASS agenda tab focus stays
PASS agenda tab strip stays
PASS agenda shift+tab focus stays
PASS agenda escape closes
PASS chainmap tab focus stays
PASS chainmap tab strip stays
PASS chainmap shift+tab focus stays
PASS chainmap escape closes
PASS kanban tab focus stays
PASS kanban tab strip stays
PASS kanban shift+tab focus stays
PASS kanban escape closes
PASS cut 118
PASS cut 80
PASS markup inert text
PASS markup inert no spans
FAILURES: 0
```

Status: **held** (examples TC-6103..6137 covered by this probe; at 118 the 120-cell `echo.due_fri.text` is cut by the LLR-5654.6 rule, and the probe compares it against the cut rule; the long-title cuts 118/80 equal `echo.long_cut_118.cut`/`echo.long_cut_80.cut`).

### 3. App pilot probe 2 — FIXED 7 through strip, direct start, clear start,
ordering/milestone refusals, no selection, no-change Enter, week arms,
delete, start outcome, ctrl+m — HELD

Command:

```
$ cd /home/javierg/github/taskboard-wt/s1-impl
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_s1_app_probe2.py
```

Output:

```
PASS start_on_empty echo
PASS start_on_empty moved
PASS start_on_empty outcome
PASS start_on_empty undo snap
PASS start_on_empty undo restores
PASS direct_start stored
PASS direct_start outcome
PASS direct_start title
PASS direct snapshot pre pair
PASS direct_start undo
PASS start_clear echo
PASS start_clear dates
PASS start_clear outcome
PASS start_clear snap
PASS start_clear undo
PASS ordering due echo
PASS ordering enter keeps open
PASS ordering start echo
PASS milestone start none echo
PASS milestone start none no change
PASS no selection d no strip
PASS no-change close t-design ''
PASS no-change close t-design '2026-12-10'
PASS no-change close t-solo 'none'
PASS week week_later_dueonly moved
PASS week week_later_dueonly outcome
PASS week week_later_startonly moved
PASS week week_later_startonly outcome
PASS week week_later_milestone moved
PASS week week_later_milestone outcome
PASS delete t-solo opens modal
PASS start_fri outcome
PASS ctrl+m commits
FAILURES: 0
```

Status: **held**.

### 4. Addendum E3-S1-14 direct/clear write-failure probe — HELD (behaviour)

Snippet run (throwaway HOME, frozen 2026-12-11, monkeypatched
`board.save_atomic` to raise `PermissionError` on a `none` clear):

```
$ cd /home/javierg/github/taskboard-wt/s1-impl
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python - <<'PY'
... TaskboardApp, `d`, `none`, app.board.save_atomic = raise PermissionError('read-only'), enter ...
PY
```

Output:

```
date 2026-12-10
undo 0
strip open 1
notify ('Could not save the board: read-only', {'title': 'When', 'severity': 'warning', 'markup': False})
```

Status: **held** for the labelled direct/clear failure behaviour (rollback,
undo pop, markup-off warning, strip stays open). The new If requirement/NC and
Windows CI test named by the addendum could not be added in this group (see
deviation 4).

### 5. Regression smoke of shipped seats touched by the outcome seat / BoardView

Command:

```
$ cd /home/javierg/github/taskboard-wt/s1-impl
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_app.py::test_boots_and_seeds tests/test_cascade_app.py::test_AT_607_the_bump_moves_the_chain_and_says_so tests/test_cascade_app.py::test_TC_631_an_undated_dependent_under_together_toasts_never_crashes
```

Output:

```
...                                                                      [100%]
3 passed in 1.42s
```

Status: **held**.

## Could not run / not run

- **Windows CI / real Windows Terminal key delivery (HLR-5659 runtime arm):**
  could not run — no Windows terminal/driver here. The code follows the §8
  Textual 8.2.8 key paths and the Linux pilot arms (d/w/W typed into the
  input, esc, enter/ctrl+m, delete, tab/shift+tab) all held.
- **Shipped tests pinning the old `d,delete` binding, README key table,
  `KEYBAR_BASE` (`tests/test_keymap.py`, `test_links.py`, `test_markup_sites.py`,
  `test_colour_budget_app.py`):** not run/modified — §9 assigns their
  re-baseline outside this source-only implementer card.
- **Whole test suite:** not run, per the safety rule (only named files/targets
  were run).
