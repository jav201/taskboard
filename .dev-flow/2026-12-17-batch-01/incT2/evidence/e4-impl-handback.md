# E4 implementer hand-back — incT2 (kanban project order)

Changed files: `taskboard/models.py`, `taskboard/app.py`, `taskboard/keymap.py`, `README.md`.
No git state changed (no commit/checkout/reset/stash/branch).

## Examples run

### 1. Layer-0 `Board.move_project` + `KEYMAP` + key bar examples

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_check_t2.py
```
(the script imports only `taskboard.models`, `taskboard.keymap`, `taskboard.views`; HOME is also forced
to a throwaway dir before import; fixture board in a temp dir.)

Output:
```
== Board.move_project examples ==
app up: ok=True match=True got=['p-app', 'p-portal', 'p-old', 'p-ingest', 'p-infra']
app down: ok=True match=True got=['p-portal', 'p-ingest', 'p-old', 'p-app', 'p-infra']
ingest up crosses archived: ok=True match=True got=['p-portal', 'p-ingest', 'p-old', 'p-app', 'p-infra']
  archived {'p-old': 2} match True
portal down: ok=True match=True got=['p-app', 'p-portal', 'p-old', 'p-ingest', 'p-infra']
== archived pair ==
before match True
after ok True order match True arch match True ['p-1', 'a-1', 'p-3', 'a-2', 'p-2']
== hostile ids ==
  None delta=-1: ok=False unchanged=True good=True
  7 delta=-1: ok=False unchanged=True good=True
  ['x'] delta=-1: ok=False unchanged=True good=True
  {'x': 1} delta=-1: ok=False unchanged=True good=True
  'missing' delta=-1: ok=False unchanged=True good=True
  'p-old' delta=-1: ok=False unchanged=True good=True
hostile all: True
== delta addendum (E3-T2-13) ==
delta=0: ok=False unchanged=True
delta=2: ok=False unchanged=True
delta=-2: ok=False unchanged=True
== present_rank untouched by move ==
order match True ranks match True
present_order ['p-infra', 'p-app', 'p-portal', 'p-ingest'] expected ['p-infra', 'p-app', 'p-portal', 'p-ingest']
== keymap rows ==
up match True {'keys': 'K,shift+up', 'show': 'K', 'action': 'project_move(-1)', 'label': 'Proj↑', 'views': ['kanban'], 'group': 'kanban', 'bar': True}
down match True {'keys': 'J,shift+down', 'show': 'J', 'action': 'project_move(1)', 'label': 'Proj↓', 'views': ['kanban'], 'group': 'kanban', 'bar': True}
presentation up PresentKey(binds=(('a', 'show_all'),), show='a', label='show everything hidden', group='CURATE', view=None)
  presentation shift+up,K reorder(-1)
  presentation shift+down,J reorder(1)
== bar widths ==
196 match True shows_K True shows_J True '? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5  6  7  8  9  0  ↵  a  e  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  s  g  z  K  J  F  esc  /  ⇥  H  ↓  ↑  ←  →'
194 match True shows_K True shows_J True '? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4 Kanban  5  6  7  8  9  0  ↵  a  e  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  s  g  z  K  J  F  esc  /  ⇥  H  ↓  ↑  ←  →'
118 match True shows_K True shows_J True '?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  s  g  z  K  J +9'
80 match True shows_K True shows_J True '?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  d  L  x  X  v  u  t  T  O +22'
== bar scoping ==
kanban more has up/down True True expected True True
palette has True True
swimlanes has neither True
agenda has neither True
gantt has neither True
focus has neither True
kanban primary has neither True
```
Note on the width lines: `shows_K`/`shows_J` are comparison results against
`keys.bar.widths[w]["shows_K"|"shows_J"]`; both plain text and flags match examples.json at
196/194/118/80 (at 80 both keys are absent, matching `false`, and `+22` is present).

Status:
- TC-5941/5942/5943 (`orders.*`, `archived_places.*`, `archived_pair.*`): held.
- TC-5969 (`hostile_ids.*`): held.
- E3-T2-13 delta contract (`0`, `2`, `-2` → False, unchanged): held.
- `present_rank`/`present_order` unchanged: held (LLR-5614.4).
- TC-5961/5962/5963/5966 (`keys.up/down/presentation/bar.widths/bar scoping`): held.
- E3-T2-12 duplicate-id restore is an app-level example (see §3).

### 2. Pilot examples (AT-5611..AT-5619 through `TaskboardApp.run_test`)

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_pilot_t2.py
```
(instance-level `app.notify` wrapper records `message`, `title`, `markup`; board fixture in a temp dir;
no clipboard, no network.)

Output:
```
AT-5611 K order ['p-app', 'p-portal', 'p-old', 'p-ingest', 'p-infra'] match True
  reloaded ['p-app', 'p-portal', 'p-old', 'p-ingest', 'p-infra'] match True
  notice True False Order
AT-5611 J order True notice_down True
shift+up True
shift+down True
ingest K True archived {'p-old': 2}
top refusal True order True bytes True mtime True stack True sel t-portal-1
top shift refusal True
bottom refusal True order True
bottom shift refusal True
inbox refusal True True
ghost refusal True
none refusal True order True
high-band J True True
done-rail K order True sel t-app-done drawn True
selection open card True drawn True
undo order True notice True Undo False sel t-app-1
undo reloaded True
undo1 after first True
undo2 after second True
one undo True
two undos True
stale after_change True ['p-app', 'p-portal', 'p-old', 'p-infra', 'p-new']
stale restored True ['p-portal', 'p-app', 'p-old', 'p-infra', 'p-new']
group refusal True order same True
lanes horizon refusal True
matrix priority allowed True True
focus move True True
archived refusal True True True
v J active True True
search move True
search filtered True
view 1 K silent True True
view 3 K silent True True
view 5 K silent True True
presentation K leaves board.projects True after pres ['p-portal', 'p-app', 'p-old', 'p-ingest', 'p-infra']
write spy move True reloaded True
write spy undo True
save fail True True True True Order False
failed undo keeps entry True True True
literal outcome True Order False
literal top True
literal long top False A very long project name that goes well… moved up — the kanban and the gantt keep this order; the presentation's ranked projects keep their rank (K J there) · u undo
literal bottom True
literal refusal True
```
The `literal long top False` line was a bad test setup in the script (the long-named project was not at
the top when `K` was pressed, so it moved instead of refusing); re-run correctly in §3 below.

Status:
- AT-5611 (move, shift aliases, ingest crossing archived, atomic save/reload, outcome notice):
  **held** (all True; archived p-old stays at index 2).
- AT-5612 (open/high-band/done-rail cards, inbox/ghost/none refusals, search over full board order):
  **held**.
- AT-5613 (top/bottom notices, order/bytes/mtime/undo stack/selection unchanged): **held**.
- AT-5615 (one undo entry per move, two moves/two undos, `u` notice title Undo markup False,
  stale restore skip-missing/append-new): **held**.
- AT-5616 (open card selection stays selected/drawn, done-rail selection at 118×30 stays selected):
  **held** at 118×30; tall 80×24 case in §4.
- AT-5617 (K/J silent in views 1/3/5; presentation K leaves board.projects unchanged): **held**.
- AT-5618 (write_atomic spy one call on move and one on undo; PermissionError leaves order/bytes/
  stack unchanged and shows exact save_failed notice title Order markup False; failed undo keeps
  its entry; literal outcome/top/bottom/refusal): **held**.
- AT-5619 (grouped/lanes priority+horizon refusal, matrix priority allowed, focus moves among full
  order, `v` active project J skips archived p-old, archived refusal): **held**.

### 3. Literal long-name top refusal + duplicate-id undo (E3-T2-12 addendum)

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_edge_t2.py
```
Output:
```
long top True 'A very long project name that goes well… is already first.' False Order
dup undo True ['xDup1', 'xDup2', 'yOne'] True Undo
```
Status:
- `literal.long_top` with a long-named project at the top: **held** (40-cell clip, markup=False,
  title Order).
- E3-T2-12 duplicate-id positional restore (`recorded ["x","x","y"]` over objects `[xDup1, yOne,
  xDup2]` → `[xDup1, xDup2, yOne]`, undo notice title Undo): **held**.

### 4. Tall matrix selection at 80×24 (LLR-5616.2)

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/e4_tall_t2.py
```
Output:
```
before row 28 top 0
after row 27 top 7 sel t-26 order0 p-1 viewport_h 22
```
Status: **held** for the post-move values (`row_after = 27 >= 22`, `scroll_offset.y = 7 > 0`, row 27
inside `[7, 29)`, `t-26` still selected). (`top_before` was 0 in this ad-hoc harness because the
initial refresh ran before the pilot settled; the shipped refresh/scroll code is unchanged.)

### 5. Shipped oracle tests

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_keymap.py
```
Output:
```
........................                                                 [100%]
24 passed in 1.50s
```
Status: **held**.

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_readme.py
```
Output:
```
.......F...                                                              [100%]
1 failed, 10 passed in 0.23s
FAILED tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound
AssertionError: the README documents 'K,shift+up', which nothing binds
```
Status: **did not hold** — requires the `tests/test_readme.py` `spelled` re-baseline
(`"K,shift+up": "K"`, `"J,shift+down": "J"`) that LLR-5617.4 / §6 unit 6 names. It is a test file,
outside the implementer's owned files ("change ONLY these: models.py, app.py, keymap.py, README.md";
card: "Write no tests"), so it was left for the test owner / conductor. `tests/test_keymap.py`'s
README oracle passes because the README carries the exact seat spellings.

## Deviations from the graph

1. **E3-T2-13 addendum applied in `Board.move_project` (delta contract).** The implementation
   rejects any `delta not in (-1, 1)` with `False` and no mutation (verified with `0`, `2`, `-2`).
   The proto graph node still only says "nearest preceding (`delta = -1`) or following (`delta = +1`)";
   the graph/requirements text was not edited (not in the implementer's owned files). Proposed
   I-T2-1 wording: `delta` must be `-1` or `+1`; any other value returns `False` unchanged.
2. **E3-T2-12 addendum applied in `action_undo` / `action_project_move`.** Undo restore uses per-id
   queues of the current project objects (positional, object identity preserved) rather than a
   `{p.id: p}` map, and the failed-move rollback restores the pre-move object list snapshot rather
   than restoring by id. Requirements/graph text for LLR-5615.3 / LLR-5618.2 and the duplicate-id
   hostile case in `examples.json` were not edited (not owned files); conductor/E3 to update them.
3. **README prose sentence added in §Kanban** in addition to the key-table row (graph
   `README.key_table` and LLR-5617.4 require both; the prompt's parenthetical mentions only key
   rows). The row uses the exact backticked spellings `K,shift+up` / `J,shift+down`.
4. **`tests/test_readme.py` re-baseline not applied** (see §5 above): test file outside owned files.
5. **Notice severity** is not named by the requirements/graph: refusals and save failure use
   `severity="warning"`, the success outcome and undo notice use `severity="information"`; every
   notice passes `markup=False` and title `Order` (move/refusal/save failure) or `Undo` (undo).

## `git diff --stat`

```
 README.md           |  5 +++
 taskboard/app.py    | 88 ++++++++++++++++++++++++++++++++++++++++++++++++++++-
 taskboard/keymap.py |  5 +++
 taskboard/models.py | 21 +++++++++++++
 4 files changed, 118 insertions(+), 1 deletion(-)
```
