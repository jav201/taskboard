# E4 mutant survivor ruling — incT3 (batch 2026-12-17-batch-01)

Survivor ruled: `LLR-5621.3_NC_every-board-last` [TC-5983], target
`tests/test_lens_app.py`.

## Cause

Mutant edit (`taskboard/lens.py`, `tag_rows`):

```diff
-    order: list[str | None] = [None] + sorted(k for k in rows if k is not None)
+    order: list[str | None] = sorted(k for k in rows if k is not None) + [None]
```

The target test `test_TC_5983_painted_picker_lines_dev_ops_and_no_tags` stayed
green because `_assert_picker_lines` called `_row_entries(app, probes)` which
looked up each probe by text anywhere in the painted frame and returned entries
in `probes` order, not in painted vertical order. It verified each row's
content and cursor marker, but never that the rows appeared in the required
order (`* every board` first, then tags ascending). Under the mutant the picker
painted the same four lines (acme, globex, lanzamiento, then every board) with
the cursor still on acme (the first tagged row became index 0), so every
per-line content assertion still passed. The layer test in `tests/test_lens.py`
compares row shapes in list order and would reject the mutant, but the NC's
chosen painted target in `tests/test_lens_app.py` could not see the order
requirement.

## Fix (test strengthened, nothing weakened)

In `tests/test_lens_app.py`, `_assert_picker_lines` now also checks the
vertical positions of the painted picker rows against the expected order from
`examples/examples.json` (`lines_open_dev` / `lines_open_ops` / `no_tag_lines`
and the `DEV_ROW_PROBES` derived from `picker.rows_open_dev`):

```python
def _assert_picker_lines(app, expected_lines, probes):
    entries = _row_entries(app, probes)
    assert len(entries) == len(expected_lines), entries
    for (_probe, _cur, got), want in zip(entries, expected_lines):
        assert got.startswith(want), (got, want)
    painted = _paint_lines(app)
    positions = []
    for probe in probes:
        idx = next((i for i, line in enumerate(painted)
                    if probe in line and ("project" in line or "open" in line)),
                   None)
        assert idx is not None, (probe, painted)
        positions.append(idx)
    assert positions == sorted(positions) and len(set(positions)) == len(positions), \
        ("painted picker rows out of order", list(zip(probes, positions)))
```

No expected value is typed: lines, tags, and order come from
`.dev-flow/2026-12-17-batch-01/incT3/examples/examples.json` via `EXAMPLES`
and `DEV_ROW_PROBES`. Shared users of the helper (`TC_5983`, `AT_5621`) were
re-run GREEN on the product (`2 passed, 43 deselected in 4.16s`).

## RED proof — strengthened test in scratch copy with mutant applied

Scratch tree copied from the worktree (including the strengthened test), mutant
applied to its `taskboard/lens.py`; pytest HOME and XDG dirs in a fresh scratch
HOME; interpreter `/home/javierg/github/taskboard/.venv/bin/python`.

```text
tree: /home/javierg/.hermes/cache/scratch/e4-incT3-surv/red/tree
scratch HOME: /home/javierg/.hermes/cache/scratch/e4-incT3-surv/red/home-p9p8za6c
mutant applied: order: list[str | None] = sorted(k for k in rows if k is not None) + [None]
F                                                                        [100%]
=================================== FAILURES ===================================
____________ test_TC_5983_painted_picker_lines_dev_ops_and_no_tags _____________

tmp_path = PosixPath('/home/javierg/.hermes/cache/scratch/pytest-of-javierg/pytest-623/test_TC_5983_painted_picker_li0')

    async def test_TC_5983_painted_picker_lines_dev_ops_and_no_tags(tmp_path):
        """TC-5983 (LLR-5621.3): painted lines equal `lines_open_dev` for Desarrollo
        and `lines_open_ops` for Operación (cursor marker included), and no tags
        paints `no_tag_lines[0]`."""
        ex = EXAMPLES["picker"]
        app, _built = app_three(tmp_path / "dev")
        async with app.run_test(size=(194, 30)) as pilot:
            await _enter_board(pilot, app)
            await _press(pilot, "number_sign")
>           _assert_picker_lines(app, [r["line"] for r in ex["lines_open_dev"]],
                                 DEV_ROW_PROBES)

tests/test_lens_app.py:332: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

app = TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'dark', 'focus'})
expected_lines = ['  * every board   10 projects · 22 open   ▌Desarrollo  ▌Comercial  ▌Operación', '▶ # acme           3 projects · 10 ...   2 projects ·  3 open   ▌Comercial  ▌Operación', '  # lanzamiento    2 projects ·  5 open   ▌Desarrollo  ▌Comercial']
probes = ['* every board', '# acme', '# globex', '# lanzamiento']

    def _assert_picker_lines(app, expected_lines, probes):
        entries = _row_entries(app, probes)
        assert len(entries) == len(expected_lines), entries
        for (_probe, _cur, got), want in zip(entries, expected_lines):
            assert got.startswith(want), (got, want)
        painted = _paint_lines(app)
        positions = []
        for probe in probes:
            idx = next((i for i, line in enumerate(painted)
                        if probe in line and ("project" in line or "open" in line)),
                       None)
            assert idx is not None, (probe, painted)
            positions.append(idx)
>       assert positions == sorted(positions) and len(set(positions)) == len(positions), \
            ("painted picker rows out of order", list(zip(probes, positions)))
E       AssertionError: ('painted picker rows out of order', [('* every board', 4), ('# acme', 1), ('# globex', 2), ('# lanzamiento', 3)])
E       assert ([4, 1, 2, 3] == [1, 2, 3, 4]
E         
E         At index 0 diff: 4 != 1
E         Use -v to get more diff)

tests/test_lens_app.py:146: AssertionError
=========================== short test summary info ============================
FAILED tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags
1 failed, 44 deselected in 1.20s
exit=1
```

## GREEN proof — product worktree, strengthened test

Command (HOME / XDG dirs in a fresh scratch HOME, `-p no:cacheprovider`):

```text
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest -p no:cacheprovider -q tests/test_lens_app.py -k TC_5983
.                                                                        [100%]
1 passed, 44 deselected in 2.33s
exit=0
```

## Appended re-run through the runner (only that mutant)

Section appended to the same transcript
`.dev-flow/2026-12-17-batch-01/incT3/evidence/e4-incT3-mutants.txt` after the
first-pass lines (first-pass lines preserved; the runner was run with
`MUTANTS` filtered to only `LLR-5621.3_NC_every-board-last` in a fresh scratch
copy, HOME under `/home/javierg/.hermes/cache/scratch/e4-incT3-surv/`):

```text
== ruled re-run (worker, MiniMax-M4): LLR-5621.3_NC_every-board-last [TC-5983] ==
strengthened target: tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags
change: _assert_picker_lines now also asserts the painted picker rows appear in the
expected vertical order from examples/examples.json (every board first, then tags).
red proof: scratch copy with mutant applied -> FAILED (exit 1)
green proof: product worktree -> 1 passed (exit 0)
single-mutant runner output:
    mutant-run: 1 mutants from the planned E1 negative controls
    worktree: /home/javierg/github/taskboard-wt/t3-surv
    interpreter: /home/javierg/github/taskboard/.venv/bin/python
    scratch HOME: /home/javierg/.hermes/cache/scratch/e4-incT3-surv/rerun-40waupre/home
    per-mutant timeout: 300 s
    
    LLR-5621.3_NC_every-board-last [TC-5983]: KILLED (exit 1) target -k TC_5983 tests/test_lens_app.py
        =========================== short test summary info ============================
        FAILED tests/test_lens_app.py::test_TC_5983_painted_picker_lines_dev_ops_and_no_tags
        1 failed, 44 deselected in 1.19s
```

Ruling: not equivalent; it is a real test gap, now closed. Strengthened test is
RED under the mutant and GREEN on the product; the single-mutant runner re-run
is KILLED (exit 1). Git state was not changed (only the test file, transcript
append and this hand-back were written in the worktree).
