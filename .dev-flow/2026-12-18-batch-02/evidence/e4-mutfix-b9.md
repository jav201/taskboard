# E4 mutfix pass — batch 2026-12-18-batch-02, increments R0a, R0b, R1 (R-E4-B9-11)

Tree: `e4/mutfix-b9` (= `feat/ux-a-batch9-postmortem` at 3b80702, GREEN). The table and runner: `e4-mutants-b9.md` (re-run section appended; the first pass kept), `e4_mutants_b9.py` (unchanged), raw `e4-mutants-b9.json` (first pass, untouched) and `e4-mutants-b9-rerun.json` (the re-run).

## Result

- **7 of 7 fixable survivors are now KILLED:** 5902.6, 5960.8, 5914.2, 5915.2, 5920.5, 5920.5#b and 5922.2. For each one, one new test in the increment's own test file, named by its TC id, is RED with the runner's exact anchor/edit applied and GREEN without. Both runs are pasted below. No product file was touched. No assertion was weakened. No law guard was edited. TC-7042 is unchanged.
- **5909.5 is NOT recorded as equivalent. This conflicts with R-E4-B9-11 and needs a ruling.** The ruling's premise is false. It says "the widest Legend line already forces the stack". In the chainmap at 80×24 it does not: the Example line forces the stack there. The same mutant edit fails `test_tc_7038_stacked_when_narrow[80x24]` and `test_at_5909_the_legend_column`. It survived only because the runner ran it under TC-7042's selection. It is a killed mutant whose selection missed the test that kills it, not an equivalent one. No test was added for it.
- **5902.6 deviates from the ruling's approach.** The ruling's direct call `search('   ')` cannot kill q3: `keymap._fold` → `models._fold` does `text.strip()`, so the folded query is empty either way. The kill comes from a second arm of the same direct call, the committed example `'  NEW   Project '` (`search_more`), which was unused until now.
- **Dead code: none found, none removed.** The RecursionError guard (5920.5) is reachable by a line ≤ `LINE_MAX`. `clean_query`'s `" ".join(…split())` (5902.6) is live: its inner-run collapse is reachable through the pilot, since Textual only strips the outer whitespace.
- **GREEN run:** the 5 touched test files + the 8 law guards: **243 passed, 0 failed, 0 skipped** (148 s). The whole suite was not run.

## Per survivor

### LLR-5902.6#q3 (R0a) — `tests/test_palette_seat_units.py::test_tc_7011_spaces_search_direct`

- **What the test does:** `SeatCommands.search` is called directly, which bypasses Textual's `event.value.strip()`, with two queries:
  - `'   '` → `search_more["'   '"]` (78 rows; the ruling's arm).
  - `'  NEW   Project '` → `search_more["'  NEW   Project '"]` (`Q  New project`, and not `[]`).
- **Why the ruling's arm alone survives:** with the mutant, `clean_query('   ')` returns `'   '`, but `fold_query` = `keymap._fold` → `models._fold(text)` = `normalize(text.strip().lower())` gives `''`. So `search` still takes its `if not folded:` branch and lists every row. For an all-whitespace query the mutant behaves exactly like the product.
- **Why the second arm kills it:** the padded query with an inner run (the *Cleaned* definition: outer whitespace trimmed, inner runs one space) is the input where the mutant's "spaces as text, one substring" shows. The folded query keeps `'new   project'`, which matches no tier, so the mutant lists no row.
- **Placement:** a layer-0 (`U`) partial row beside the pilot's `test_tc_7011_spaces_list_every_row`, which is unchanged.

```
# without the mutant
.                                                                        [100%]
1 passed, 22 deselected in 0.94s
exit=0
# with R0a:LLR-5902.6#q3 (keymap.py:380 'return " ".join(strip_controls(query).split())' -> 'return strip_controls(query)';
#                          keymap.py:402 '... for part in folded.split()):' -> '... for part in [folded]):')
F                                                                        [100%]
E   AssertionError: assert [] == ['Q  New project']
      Right contains one more item: 'Q  New project'
tests/test_palette_seat_units.py:246: AssertionError: assert [] == ['Q  New project']
FAILED tests/test_palette_seat_units.py::test_tc_7011_spaces_search_direct - ...
1 failed, 22 deselected in 0.92s
exit=1
```

### LLR-5960.8 (R0b) — `tests/test_roadblock_workdays.py::test_tc_7067_recount_with_the_panel_open`

- **What the test does:** it follows the same route as the shipped TC-7067 (the tray boards, the board's own holiday added in `0` Setup, `ctrl+s`), with one difference: the panel stays open at 196 columns throughout and there is no second `y`.
- **What it asserts:** `_tray_reads` does not move, so no full read ran, and the open panel's row reads `before - 1` working days. Only the repaint's non-full recount (`_tray_read(full=False)` → `_held_stamp`) can produce that number, and only `board.writes` in the stamp tells it the board changed: same projects, same entries, same day.
- **Why the shipped TC-7067 missed it:** it reopens with `y`, which always reads `full=True`, so it never reaches the stamp.

```
# without the mutant
.                                                                        [100%]
1 passed, 21 deselected in 1.87s
exit=0
# with R0b:LLR-5960.8 (app.py:1105 'return (board, board.writes, today, tuple(shape))' -> 'return (board, today, tuple(shape))')
F                                                                        [100%]
E   AssertionError: ▲ El proveedor no entrega la API de pagos  3wd silent
    assert False
     +  where False = <built-in method endswith ...>('2wd silent')
tests/test_roadblock_workdays.py:354: AssertionError: ▲ El proveedor no entrega la API de pagos  3wd silent
FAILED tests/test_roadblock_workdays.py::test_tc_7067_recount_with_the_panel_open
1 failed, 21 deselected in 1.86s
exit=1
```

### LLR-5914.2 (R1) — `tests/test_history_models.py::test_tc_7123_one_entry_leaves_one_arrives`

- **What the test does:** in one write at the model layer, Portal Acme's one entry `e-rb1` leaves and the `t:` entry `e-t1` takes its place, so the list keeps its length.
- **What it expects:** first `routes.entry_task.lines[1]` (`entry_added` e-t1), then `writer.readers_decide.entries_over_max.lines[0]` (`entry_removed` e-rb1), in `changes`' order. Both lines are committed examples; neither is retyped.
- **Other changes:** the header now lists HLR-5914 and TC-7123 (partial, mutfix b9).

```
# without the mutant
.                                                                        [100%]
1 passed, 28 deselected in 0.53s
exit=0
# with R1:LLR-5914.2 (history.py:266 'if old[1] != ekey:' -> 'if (len(old[1]) != len(ekey) if ... else old[1] != ekey):')
F                                                                        [100%]
E   assert [] == ['{"kind": "e...8T10:30:00"}']
      Right contains 2 more items, first extra item: '{"kind": "entry_added", "project": "p-acme", "stage": "s-dev", "entry": "e-t1", "parent": null, "from": null, "to": "task", "at": "2026-12-18T10:30:00"}'
tests/test_history_models.py:643: assert [] == ['{"kind": "e...8T10:30:00"}']
FAILED tests/test_history_models.py::test_tc_7123_one_entry_leaves_one_arrives
1 failed, 28 deselected in 0.54s
exit=1
```

### LLR-5915.2 (R1) — `tests/test_history_moves.py::test_tc_7125_task_move_between_two_projects`

- **What the test does:** Pruebas, of Portal Acme (`p-acme`), moves into Sitio Initech (`p-init`). Sitio Initech is the fixture's own project, deep-copied onto the target board.
- **What it expects:** the target's last line is `moves.task_move.record_line` with this move's `task` and `project` = the target project.
- **Why the old arm missed it:** in the Inbox arm both projects are null.

```
# without the mutant
.                                                                        [100%]
1 passed, 7 deselected in 0.50s
exit=0
# with R1:LLR-5915.2 (boards.py:1054 '"project": target_pid,' -> '"project": src.task_by_id(task_id).project_id,')
F                                                                        [100%]
E   assert '{"kind": "bo...18T10:30:00"}' == '{"kind": "bo...18T10:30:00"}'
      - ject": "p-init", "from"
      + ject": "p-acme", "from"
tests/test_history_moves.py:147: assert ...
FAILED tests/test_history_moves.py::test_tc_7125_task_move_between_two_projects
1 failed, 7 deselected in 0.52s
exit=1
```

### LLR-5920.5 and LLR-5920.5#b (R1) — `tests/test_history_log.py::test_tc_7149_too_deep_under_the_line_bound`

- **The deep line:** `constants.line_max` bytes of `[`. That is the deepest line the line bound lets through to `json.loads`, since a nesting level costs at least one byte.
- **The file:** the deep line between two valid legacy lines.
- **What it expects:** each view returns the per-line counts summed (`per_line.valid_legacy` twice plus `per_line.deep`).
- **The precondition:** the test first checks that the parser raises `RecursionError` on the line (`pytest.raises`).
- **Why the line runs on a fixed 4 MiB stack** (`_on_a_fixed_stack`, a thread; the old `threading.stack_size` is restored right after the start):
  - Python 3.14 measures stack bytes. On the 8 MiB main thread, `'['*32768` reaches the end of the string, giving a ValueError and never a RecursionError. `'['*65536` overflows only at "used 8152 kB", which is too close to the edge to rely on.
  - On 4 MiB it overflows at "used 4060 kB", with about 2× headroom.
  - Python 3.12 (the CI's) stops the C json decoder at a fixed C recursion depth, far below 65,536 levels and well inside 4 MiB.
  - **Not verified:** no 3.12 interpreter exists on this machine, so the 3.12 claim is reasoned, not run. The CI's windows-latest run will be the check.

```
# without the mutants
.                                                                        [100%]
1 passed, 66 deselected in 0.63s
exit=0
# with R1:LLR-5920.5 (history.py:508 'except (ValueError, RecursionError):' -> 'except ValueError:')
F                                                                        [100%]
E   AssertionError: legacy
    assert [0, 1] == [2, 1]
tests/test_history_log.py:927: AssertionError: legacy
FAILED tests/test_history_log.py::test_tc_7149_too_deep_under_the_line_bound
1 failed, 66 deselected in 0.64s
exit=1
# with R1:LLR-5920.5#b (the same, plus history.py:554 'except Exception:' -> 'except ZeroDivisionError:')
F                                                                        [100%]
E   RecursionError: Stack overflow (used 4060 kB) while decoding a JSON array from a unicode string
FAILED tests/test_history_log.py::test_tc_7149_too_deep_under_the_line_bound
1 failed, 66 deselected in 0.65s
exit=1
```

### LLR-5922.2 (R1) — `tests/test_history_log.py::test_tc_7156_unknown_kind_whose_fields_pass`

- **The line:** the committed `entry_removed` line `writer.readers_decide.entries_over_max.lines[0]`. The test first checks that this line reads as one record and skips nothing. Its `kind` is then swapped for the `unknown_kind` case's.
- **The file:** that line between two valid legacy lines.
- **What it expects:** each view returns the per-line counts summed.
- **What the mutant does:** the unknown kind falls into the entry branch, passes the field checks and raises on `KIND_KEYS[kind]`. The reader's own guard then returns `[0, 1]` for the whole file.

```
# without the mutant
.                                                                        [100%]
1 passed, 66 deselected in 0.63s
exit=0
# with R1:LLR-5922.2 (history.py:403 'if not isinstance(kind, str) or kind not in KIND_KEYS:' -> 'if not isinstance(kind, str):')
F                                                                        [100%]
E   AssertionError: every_kind
    assert [0, 1] == [2, 1]
tests/test_history_log.py:1166: AssertionError: every_kind
FAILED tests/test_history_log.py::test_tc_7156_unknown_kind_whose_fields_pass
1 failed, 66 deselected in 0.63s
exit=1
```

### LLR-5909.5 (R0b) — not equivalent; no test changed

- **What was asked:** R-E4-B9-11 asked to record it as equivalent, because "the widest Legend line already forces the stack".
- **Why it was not:** as a check, the mutant was run against the whole `test_r0_80x24_app.py`. Two tests fail with the edit (the full file passes 20/20 without it).
- **What happens in the chainmap at 80×24:** without the Example line in `_need`, the help stays side by side. The Legend heading sits on the Usage's row (y 5 = 5), where TC-7038 wants Legend above Usage (`assert 5 < 5`). The Example (y 14) falls below the Usage (y 5), where AT-5909 wants Legend < Example < Usage (`assert 14 < 5`). So the chainmap's Legend lines alone do not force the stack at 80 columns; its Example line does.
- **Conclusion:** the edit is caught by TC-7038 (LLR-5909.1). TC-7042 is LLR-5909.5's data guard (every Example ≤ 69 cells), and the runner only selected it, so the mutant survived there. TC-7042 is unchanged.
- **Ruling needed:** either record 5909.5's mutant as KILLED by TC-7038 (a selection fix in the runner), or keep TC-7042's row as is and note that the NC's real guard is TC-7038.

```
# without the mutant (-k "tc_7038 or at_5909 or tc_7042")
.....                                                                    [100%]
5 passed, 15 deselected in 11.99s
exit=0
# with R0b:LLR-5909.5 (modals.py:4086 '+ [ex.content.cell_len if ex is not None else 0])' -> '+ [0])')
F...F                                                                    [100%]
E   AssertionError: ('chainmap', (80, 24), {'Legend': 5, 'Example': 14, 'Usage': 5, 'Keys': 21})
    assert 5 < 5
tests/test_r0_80x24_app.py:263: AssertionError: ('chainmap', (80, 24), ...)
E   AssertionError: chainmap
    assert 14 < 5
tests/test_r0_80x24_app.py:367: AssertionError: chainmap
FAILED tests/test_r0_80x24_app.py::test_tc_7038_stacked_when_narrow[80x24] - ...
FAILED tests/test_r0_80x24_app.py::test_at_5909_the_legend_column - Assertion...
2 failed, 3 passed, 15 deselected in 9.21s
exit=1
# the whole file with the mutant: 2 failed, 18 passed in 27.51s (the same two)
```

## How the runs were made

- **Paired runs:** one mutant per scratch copy, applied with the runner's own `prepare` and its exact `(file, old, new)` edits. Each anchor was asserted to match once. `HOME` was a temp dir, with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. Each pristine run used the same selection on an unmutated copy.
- **Re-run:** `e4_mutants_b9.py` was imported unchanged, with `OUT_JSON` pointed at `e4-mutants-b9-rerun.json` and `run --fresh --only <the 8 survivor keys + one 5909.5 clone with tcs [7038]> --workers 4`.
- **Scratch:** under `/tmp/mutfix-b9/` (`/tmp` had 6.4 GB free), deleted at the end.

## The GREEN run (touched files + law guards)

```
HOME=$(mktemp -d) .venv/bin/python -m pytest -p no:cacheprovider -q -rfs \
  tests/test_palette_seat_units.py tests/test_roadblock_workdays.py tests/test_history_models.py \
  tests/test_history_moves.py tests/test_history_log.py \
  tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py \
  tests/test_colour_budget_app.py tests/test_hygiene.py tests/test_english.py tests/test_prism_laws.py
243 passed in 148.43s (0:02:28)
```

## Files changed (tests only; uncommitted, no git state changed)

- `tests/test_palette_seat_units.py` (+1 test)
- `tests/test_roadblock_workdays.py` (+1 test)
- `tests/test_history_models.py` (+1 test; header lists HLR-5914 / TC-7123)
- `tests/test_history_moves.py` (+1 test)
- `tests/test_history_log.py` (+2 tests and the `_on_a_fixed_stack` helper)
- evidence: this file, the re-run section in `e4-mutants-b9.md`, `e4-mutants-b9-rerun.json`

## Pending

- **5909.5:** the owner or conductor rules on how to record it (see above). The ruling's equivalence premise is false.
- **5920.5 on Python 3.12:** the fixed-stack test's 3.12 behaviour is reasoned, not run locally. The CI (windows-latest, 3.12) is the first real run.
- **The case tables** (`incR0a/02-test-cases-R0a.md`, `incR0b/02-test-cases-R0b.md`, `incR1/02-test-cases-R1.md`) do not yet list the six new nodes. That is left for the canon fold, not done here.
