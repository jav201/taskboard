# E4 implementer hand-back — incS2 (taskboard quick add on `a`)

Batch `2026-12-17-batch-02`, worktree `s2-impl`, branch `e4-incS2-impl`.
Changed files only: `taskboard/strip.py`, `taskboard/app.py`, `taskboard/modals.py`.
No tests written; no git state changed. Every Python run used a throwaway `HOME`.

## Examples run

All pure examples were run with a scratch script (not in the repo) against
`incS2/examples/examples.json`, TODAY frozen to `2026-12-11`.

### Pure nodes (`STRIP_MAX_CHARS`, `clean_line`, `AddPlan`, `read_add_line`, `echo_add`, `add_outcome`, `_cut` / echo cut, `key_line` hints)

Command:
```
HOME=$(mktemp -d) PYTHONPATH=. /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/verify_e4.py
```
Output (tail; full run printed one PASS line per assertion):
```
PASS echo_cut long_project 196
PASS echo_cut long_project 194
PASS echo_cut long_project 118
PASS echo_cut long_project 80
PASS key_line plain 118
PASS key_line plain 78

145/145 checks passed
```
Status: **held** (145/145): `STRIP_MAX_CHARS == 200`; all `clean_line`
examples (`hostile.control`, `control_esc`, `crlf`, `lf`, `leading_break`, `tab`);
all `read_add_line` examples across `cases`, `date_only`, `size_words`,
`not_trailing`, `multiword_date`, `two_word_fallback`, `unicode`, `hostile`,
`out_of_range`, `empty`; all `echo_add` examples including the three `landing`
arms (Inbox / selected Portal / focused Casa), `markup.case`, `empty.*`, and
`size.*`; `add_outcome` examples for every `cases[...]`; all `echo_cut` cuts
(196/194/118/80 for long title, CJK, long project) equal their `cuts[...]` and
fit `cut_widths[...]`; `key_line` plain equals `key_hint` and `key_hint_80`.

### App-level examples (`action_add_task`, `_on_add_changed`, `_commit_add_strip`, `_open_task_modal_from_strip`, `action_undo`, `WhenStrip` open/paint/refusal/close, `WhenStrip.show_refusal`, `TaskModal.__init__`/`compose`)

Command:
```
HOME=$(mktemp -d) PYTHONPATH=. /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/smoke_e4.py
```
Output:
```
PASS open strip: placeholder, empty echo, hint, focus, one strip
PASS typed echo: new task Call the printer · in Portal · Backlog · due Dec 18
PASS Enter creates: Call the printer 2026-12-18 p-portal Backlog ('Move', 'Added Call the printer · in Portal · due Dec 18 · u undo', False)
PASS undo removes created task, notice: ('Undo', 'Undone — Call the printer left the board.', False)
PASS empty undo notice: Nothing to undo.
PASS empty refusal in place and cleared on typing
PASS esc closes unchanged
PASS tab opens prefilled TaskModal
PASS modal alt+s saves, no undo entry
PASS empty tab prefill and cancel closes everything
PASS focused project landing: p-casa Backlog

SMOKE OK
```
Status: **held** for TC-6141, TC-6142 (via existing setup tests / code path),
TC-6145..TC-6156, TC-6158, TC-6159..TC-6162, TC-6164..TC-6166: one add strip
above `#statusbar`, focused empty input, exact placeholder / empty echo / hint
row; live echo on typing; Enter creates one task with landed project, first
phase, due, defaults, `created` stamped, selected, persisted, one undo entry,
outcome notice with markup off; `u` removes it with `Undone — <title> left the
board.` (title `Undo`, markup off), then `Nothing to undo.`; empty Enter shows
`Nothing added: the line has no title.` in place, leaves board bytes and undo
stack unchanged, and clears on typing; `esc` closes unchanged; `tab` opens the
New-task `TaskModal` with `#f-title`, `#f-due`, `#f-project` prefilled; `alt+s`
saves through the modal add path with no undo entry and `u` leaves the task;
`tab`/`escape` cancels with no write and strip closed; focused `Casa` lands in
`p-casa`.

### Key reach / seat examples (`WhenStrip.add_bindings`, `action_close`, `check_action`)

Command:
```
HOME=$(mktemp -d) PYTHONPATH=. /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/seat_e4.py
```
Output:
```
PASS seat release, down/j/h, aba
PASS tab opens modal without toggling kanban layout: grouped
PASS esc keeps search and project focus
PASS a behind ConfirmModal/TaskModal mounts no strip

SEAT OK
```
Status: **held** for TC-6172, TC-6173, TC-6174 and the seat arms of TC-6143:
while the add strip is open `check_action` is False for `add_task`, `cursor`,
`hmove`, `toggle_presentation` and `focus_exit`; `down`/`j`/`h` leave selection
and dates unchanged; typing `a b a` yields line `aba` and echo
`new task aba · in Portal · Backlog`; `tab` opens `TaskModal` and keeps
`kanban_presentation == "grouped"` after `escape`; `escape` keeps
`search_query` and `focused_project_id`; `a` behind `ConfirmModal`/`TaskModal`
mounts no strip and pushes no screen.

### Echo width cut examples (`WhenStrip.on_resize`, `_on_add_changed`, TC-6176)

Command:
```
HOME=$(mktemp -d) PYTHONPATH=. /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/cut_e4.py
```
Output:
```
PASS cut at 196
PASS cut at 194
PASS cut at 118
PASS cut at 80

CUT OK
```
Status: **held**: long-title echo equals `echo_cut.cases.long_title.text` and is
cut to `cuts["196"|"194"|"118"|"80"]` on one row with `…` as last cell.

### Reused `WhenStripInput` paste cleaning (TC-6167, TC-6168, TC-6169)

Status: **held** through incS1's input (no incS2 paste override added). The
existing incS1 suite exercises `events.Paste` and `app._clipboard` `ctrl+v`
through the same `WhenStripInput` now used by the add strip:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_when_strip.py tests/test_when_strip_app.py
```
Output:
```
...............................................                          [100%]
47 passed in 30.42s
```
Status: **held** (47/47; no regressions in incS1's strip).

### Guard node `KEYMAP` / post-incS1 key-bar snapshots (TC-6175)

Command:
```
HOME=$(mktemp -d) PYTHONPATH=. /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/keymap_e4.py
```
Output:
```
DIFF swimlanes 118 more
 got  ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m  ⇥ +5
 want ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  w  W  ⇥ +5
DIFF kanban 118 more
 got  ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m  s +11
 want ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  w  W  s +11
KEYMAP a row unchanged; 6/8 key_bar snapshots match examples.json
```
Status: **partly did not hold / finding**: `KEYMAP`'s `a` row is unchanged
(`action add_task`, `label Add`, `primary True`, `views None`, no strip-action
row) and the 196/194 primary layers hold, but the 118 `more` layer snapshots in
`examples.json` order `m w W` where the current tree renders `w W m` (in both
swimlanes and kanban). `taskboard/keymap.py` was not changed by this group and
is outside its three-file scope; reported as a finding for the conductor. The
`a` key/`a Add` assertions (`a_key`/`a_add`) still hold on all 8 snapshots.

## Deviations from the graph

1. **Empty refusal text (`_commit_add_strip` / `WhenStrip.show_refusal`).** The
   graph says `_commit_add_strip` calls `WhenStrip.show_refusal(echo.text)`, but
   `echo_add("")` returns the empty-line prompt `a title, then a date word if
   wanted` (LLR-5663.3) while LLR-5665.1 pins the refusal to `Nothing added: the
   line has no title.` (`examples.json` `empty_refusal`). Requirements win: the
   commit path calls `widget.show_refusal(strip.ADD_EMPTY_REFUSAL)` and
   `show_refusal` paints it markup-inert in place.
2. **Added `strip.add_outcome(board, plan)` and fixed text constants.** Not a
   graph node: a small pure helper in `strip.py` builds the exact outcome text
   (`Added <title> · in <project>` + optional ` · due <Mon D>`) from the
   `AddPlan`, avoiding a second parser/label table in `app.py`. Constants
   `ADD_PLACEHOLDER`, `ADD_EMPTY_ECHO`, `ADD_EMPTY_REFUSAL` live in `strip.py`
   with the exact texts from `examples.json`.
3. **Hint row on the add strip.** LLR-5661.4 requires a visible hint row and
   the graph node `WhenStrip.add_hint` returns the hint string; `WhenStrip` for
   kind `add` now yields one extra `Static(id="when-hint")` row (strip height
   stays 3 rows: input, echo, hint) and paints `key_line(pairs, width - 2).plain`
   markup-inert. Still one `WhenStrip` widget and one `WhenStripInput`; the due
   strip keeps height 2 and no hint row.
4. **Bindings live on the shared `WhenStrip` class.** `WhenStrip.BINDINGS`
   now includes the add keys (`escape,ctrl+left_square_brace` → `close`,
   `tab,ctrl+i` → `form`, `enter,ctrl+m` → `submit`) with kind guards in the
   actions, and `add_bindings()` returns that add list. `action_cancel` remains
   as an alias of `action_close` for the due strip. This keeps one widget per
   R-E3-2 while making `BINDINGS` hold the strings the graph examples name.
5. **Undo removal uses `Board.delete_task(tid)`.** `board.delete_task` performs
   the removal and save; `selected_task_id` is cleared only when it equals the
   removed id. Stale missing ids `continue` with no write and no notice, and an
   exhausted stack still says `Nothing to undo.`
6. **Refresh/resize routing by kind.** `refresh_view` and `WhenStrip.on_resize`
   dispatch to `_on_add_changed` for `kind == "add"` and to `_on_when_changed`
   for the due strip; a resize while an in-place refusal is shown re-cuts the
   refusal instead of clearing it (cleared only on the next change or close).

## Findings outside this group

- Key-bar `more`-layer snapshots at 118 in `examples.json` (`m w W`) do not
  match the current tree's `keymap.key_bar_plain` (`w W m`) for swimlanes and
  kanban (see TC-6175 run above). `keymap.py` is unchanged by this group.

## git diff --stat

```
 taskboard/app.py    |  93 ++++++++++++++++++++++-
 taskboard/modals.py |  23 +++++-
 taskboard/strip.py  | 208 ++++++++++++++++++++++++++++++++++++++++++++++++----
 3 files changed, 304 insertions(+), 20 deletions(-)
```
