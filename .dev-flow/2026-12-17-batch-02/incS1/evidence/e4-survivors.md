# E4 survivor ruling — incS1, batch 2026-12-17-batch-02

## Survivor: NC-LLR-5659.1 (target TC_6133, tests/test_when_strip_app.py)

### Cause

The mutant makes two edits:

1. `taskboard/app.py` — removes the `check_action` strip guard that returned
   `False` for `SEAT_ACTIONS` and `focus_next`/`focus_previous`/`escape`/`tab`/
   `shift+tab` while `_when_strip` is mounted, replacing it with
   `pass  # mutant: no strip key guard`.
2. `taskboard/strip.py` — makes `WhenStripInput._on_key` return early for
   printable keys without calling `event.stop()`/`event.prevent_default()` and
   without `_typed_insert`.

The test stayed GREEN because the two edits cancel each other for the typed
`d`/`w`/`W` path: Textual's private-handler dispatch (`message_pump.py`
`_get_dispatch_methods`) walks the widget MRO and invokes both
`WhenStripInput._on_key` and the base `Input._on_key` unless the event was
prevented. In the product, the subclass prevents default, so the base handler
is skipped. In the mutant, the subclass returns; the base `Input._on_key` then
runs (calling `self.insert_text_at_cursor`, overridden by `WhenStripInput`,
which still cleans and caps the text), stops the key and inserts it. So
`inp.value` is still `dwW`, no board action fires, and the strip/board state is
unchanged — exactly what TC_6133 asserted.

The `check_action` half is nevertheless a real observable defect: under the
mutant `app.check_action("due", ())` is `True` while the strip is mounted
(product: `False`). TC_6133 could not see it because it only pressed keys and
checked the resulting state. The mutant is therefore not equivalent; the test
was strengthened to see the missing guard.

### Fix (strengthened TC_6133, product untouched)

Added to `test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action`, after the
strip is probed mounted and before the key presses:

```python
        keys = ("d", "w", "W")
        from taskboard.keymap import KEYMAP
        for key in keys:
            rows = [row for row in KEYMAP
                    if key in [part.strip() for part in row.keys.split(",")]]
            assert len(rows) == 1, (key, [row.action for row in rows])
            assert app.check_action(rows[0].action, ()) is False, (
                f"main-screen action {rows[0].action!r} stays allowed for {key!r}")
```

The actions (`due`, `week_later`, `week_earlier`) are computed from `KEYMAP`,
not retyped; the expected refusal is `False` per LLR-5659.1 / slice 10
("run no main-screen action for it", "no board action or focus move fires
behind the strip"). Nothing existing was weakened or removed.

### RED / GREEN transcripts

Scratch copy: `/home/javierg/.hermes/cache/scratch/s1-surv-ruling.zjyRX8/`
(HOME and XDG dirs inside that scratch; interpreter
`/home/javierg/github/taskboard/.venv/bin/python`; product tree in this
worktree).

RED — strengthened TC_6133 with the NC-LLR-5659.1 mutant applied to
`taskboard/app.py` and `taskboard/strip.py`:

```
$ HOME="$SCRATCH/home" XDG_CONFIG_HOME=... XDG_DATA_HOME=... XDG_CACHE_HOME=... XDG_STATE_HOME=... PYTHONDONTWRITEBYTECODE=1 \
  /home/javierg/github/taskboard/.venv/bin/python -m pytest -p no:cacheprovider -q tests/test_when_strip_app.py -k TC_6133
F                                                                        [100%]
=================================== FAILURES ===================================
__________ test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action ___________

frozen = None
tmp_path = PosixPath('/home/javierg/.hermes/cache/scratch/pytest-of-javierg/pytest-322/test_TC_6133_LLR_5659_1_typed_0')

    async def test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action(frozen, tmp_path):
        """TC-6133 (LLR-5659.1): d, w and W insert characters while the strip is focused."""
        board = fx.make_board(tmp_path / "board.json")
        app = _app(board)
        async with app.run_test(size=(118, 30), notifications=True) as pilot:
            await _boot(pilot, app)
            await _select(pilot, app, "t-design")
            before = _dates(app.board)
            before_bytes = app.board.path.read_bytes()
            await pilot.press("d")
            await pilot.pause()
            strip, inp, echo_widget, mod = _probe(app)
            keys = ("d", "w", "W")
            from taskboard.keymap import KEYMAP
            for key in keys:
                rows = [row for row in KEYMAP
                        if key in [part.strip() for part in row.keys.split(",")]]
                assert len(rows) == 1, (key, [row.action for row in rows])
>               assert app.check_action(rows[0].action, ()) is False, (
                    f"main-screen action {rows[0].action!r} stays allowed for {key!r}")
E               AssertionError: main-screen action 'due' stays allowed for 'd'
E               assert True is False
E                +  where True = check_action('due', ())
E                +    where check_action = TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'dark', 'focus'}).check_action
E                +    and   'due' = Key(keys='d', show='d', action='due', label='Due', universal=False, priority=False, views=('swimlanes', 'agenda', 'gantt', 'kanban', 'focus', 'chainmap'), primary=True, group='task', bar=True).action

tests/test_when_strip_app.py:805: AssertionError
=========================== short test summary info ============================
FAILED tests/test_when_strip_app.py::test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action
1 failed, 23 deselected in 0.75s
exit=1
```

GREEN — strengthened TC_6133 on the pristine product:

```
$ ... pytest -p no:cacheprovider -q tests/test_when_strip_app.py -k TC_6133
.                                                                        [100%]
1 passed, 23 deselected in 1.01s
exit=0
```

GREEN — whole target file on the pristine product:

```
$ ... pytest -p no:cacheprovider -q tests/test_when_strip_app.py
........................                                                 [100%]
24 passed in 30.49s
exit=0
```

### Ruled re-run (appended to e4-incS1-mutants.txt)

Re-ran ONLY NC-LLR-5659.1 through `mutant_runner.py` (filtered to that one
entry, same anchors/scratch-copy mechanism, current strengthened tree) and
appended the section `== ruled re-run (worker, MiniMax-M4): ...` to
`.dev-flow/2026-12-17-batch-02/incS1/evidence/e4-incS1-mutants.txt`. First-pass
lines are untouched. Appended re-run lines:

```
== ruled re-run (worker, MiniMax-M4): NC-LLR-5659.1 survived the first pass because TC-6133 did not check that the d/w/W seat actions are refused while the strip is mounted. The mutant's WhenStripInput._on_key half is neutralised by Textual MRO dispatch (the base Input._on_key still runs and stops printable keys, so d/w/W still insert); its check_action half removed the strip guard, which TC-6133 could not see. TC-6133 now asserts check_action(seat action) is False for each key in d/w/W while the strip is mounted. Same mutant, filtered runner over the strengthened tree:
mutant-run: 1 mutants from the planned HLR/LLR negative controls (incS1, batch 2026-12-17-batch-02)

interpreter: /home/javierg/github/taskboard/.venv/bin/python
scratch: /home/javierg/.hermes/cache/scratch/s1-surv-ruling.zjyRX8
per-mutant timeout: 300 s

baseline (pristine scratch tree)
  tests/test_when_strip.py: GREEN (exit 0)
    .......................                                                  [100%]
    23 passed in 0.51s
  tests/test_when_strip_app.py: GREEN (exit 0)
    ........................                                                 [100%]
    24 passed in 30.64s
  tests/test_week_shift_app.py: GREEN (exit 0)
    ...                                                                      [100%]
    3 passed in 2.68s

NC-LLR-5659.1: KILLED (exit 1) target -k TC_6133 tests/test_when_strip_app.py
    =========================== short test summary info ============================
    FAILED tests/test_when_strip_app.py::test_TC_6133_LLR_5659_1_typed_d_w_W_insert_text_no_action
    1 failed, 23 deselected in 0.77s

TABLE
mutant             target     test file                          verdict
NC-LLR-5659.1      TC_6133    tests/test_when_strip_app.py       KILLED

TOTALS  KILLED=1  SURVIVED=0  TIMEOUT=0  NO-TESTS=0  mutants=1

verdict after the ruling: KILLED. Battery: 46/46 killed.
```

### Result

NC-LLR-5659.1 ruled: test gap (missing guard assertion), not an equivalent
mutant. TC-6133 strengthened; RED with the mutant, GREEN on the product;
filtered ruled re-run verdict KILLED (battery 46/46).
