# E5 review — incT2 (kanban project order), batch 2026-12-17-batch-01

Worktree `/home/javierg/github/taskboard-wt/t2-rev`, HEAD `4b08cb4`, batch base `3e5cfa0`.
Reviewed one pass, code and security, the parts of the diff serving incT2: `Board.move_project`,
`TaskboardApp.action_project_move`, `action_undo`'s `project_order` branch, the two `KEYMAP` rows,
the README rows/prose, the incT2 tests, requirements, `interfaces.md`, rulings, corrections and
e4 evidence, plus the batch-5 lens safety checks. All runs used `HOME=$(mktemp -d)` and the venv
python; no git state, network or clipboard was touched.

## Findings

| id | tag (impl/design-gap) | severity (BLOCKER/MAJOR/MINOR) | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-T2-1 | impl | MINOR | `Board.move_project` accepts non-integer deltas that compare equal to ±1 and can raise. `delta not in (-1, 1)` lets `1.0`/`-1.0` through, then `j = idx + delta` is a float and `self.projects[j]` raises `TypeError`; `delta=True` is accepted as +1 and moves the project. This breaks LLR-5618.3's "delta other than −1 or +1 … unchanged, never raising" for hostile typed input. (Not reachable from the keymap, which passes literal ints; `action_project_move` also labels any non-(-1) False as "already last" if called directly.) | `taskboard/models.py:1489-1499`. Run (board `a,b,c`; `move_project("b", delta)`): `True -> True ['a','c','b'] unchanged False`; `False -> False unchanged True`; `1.0 RAISED TypeError list indices must be integers or slices, not float`; `-1.0 RAISED TypeError list indices must be integers or slices, not float`; `'1'`, `None`, `2`, `0` -> `False`, unchanged. | Require an actual int -1 or +1: `if (not isinstance(delta, int) or isinstance(delta, bool) or delta not in (-1, 1)): return False` (or `type(delta) is not int`), and add `1.0`, `-1.0`, `True` to `hostile_deltas` / TC-5969. In `action_project_move`, choose the end notice from the actual ±1 only (or guard the action too). |
| E5-T2-2 | design-gap | MINOR | AT-5612 reverses the kanban presentation `tab` cycle: it says "the matrix row (`tab` twice) and the lanes card (`tab`)", while the shipped cycle is `grouped → matrix → lanes`, so matrix is one `tab` and lanes two. The tests use 1 for matrix and 2 for lanes, matching the code; a reader following AT-5612 lands in the wrong presentation. | `01-requirements.md:612-613`; `taskboard/app.py:5522-5525` (`modes = ("grouped", "matrix", "lanes")`); `tests/test_project_order_app.py:140-141` (`matrix_row` tabs=1, `lanes_card` tabs=2) and `853-854`. `tests/test_project_order.py`/`_app.py` ran green (below). | Swap the parentheticals in AT-5612: matrix row (`tab` once), lanes card (`tab` twice). The proto graph's AT-5612 example carries no tab counts, so only the requirement text changes. |
| E5-T2-3 | design-gap | MINOR | The pinned interface I-T2-1 was never amended with the E3-T2-13 delta contract adopted by the requirements, graph, examples and tests: it still says only "by `delta` (-1 up, +1 down) by swapping places in `board.projects`; False when it cannot move (an end, unknown id, archived)" and omits that any delta other than integer -1/+1 returns `False` with the order unchanged. The test-case document records this as an open proposal for the conductor. | `interfaces.md:14-17`; `01-requirements.md:525-535` (LLR-5618.3), `graph-proto-T2.cw.md:19`; `02-test-cases-T2.md:204-207` (Gaps and notes 1). | Amend I-T2-1: `delta` must be the integer `-1` or `+1`; any other value (including `bool`/`float`) returns `False`, leaving `board.projects` unchanged, never raising. |
| E5-T2-4 | design-gap | MINOR | The single-move undo example is misstated in both the requirement and the proto graph. LLR-5615.2's threshold says "`undo.one_undo` after one `u`", and the graph example says a stack top holding `{"project_order": undo.initial}` undoes to `undo.one_undo` (`["p-app",...]`). In `examples.json`, `undo.initial` is `["p-portal","p-app","p-old","p-ingest","p-infra"]`; a single move from `initial` records `initial` and one `u` restores `initial` (not `one_undo`, which is `after_first` from the two-move sequence). TC-5956 asserts `undo.initial` (fixed at E4 integration) and passes; the graph/requirement example contradicts it. | `01-requirements.md:382-389`; `graph-proto-T2.cw.md:59`; `incT2/examples/examples.json` `undo.initial` vs `undo.one_undo`; `tests/test_project_order_app.py:335-340` (K then `u` expects `undo.initial`); `evidence/e4-integration.md:19-28`. | In LLR-5615.2 name the scenario: single move from `undo.initial`, one `u` restores `undo.initial` (archived `p-old` back at index 2), or point to LLR-5615.1's two-move sequence (`after_first` → one `u` → `one_undo`). Fix the graph example to `stack top {"project_order": undo.after_first}, u → undo.one_undo` (or `undo.initial → u → undo.initial`). No code change. |
| E5-T2-5 | impl | MINOR | Two rows of `02-test-cases-T2.md` name a check that the named test does not assert. (a) LLR-5617.3/1 says `test_TC_5963_the_bars_and_help_list_the_keys_only_in_the_kanban (bar/palette/help)`, but `test_TC_5963` never opens HelpModal/`?`; the help band assertion is in `test_AT_5617` (`#help-keys`). (b) LLR-5617.4/3 says `test_TC_5964 … (re-baselined README oracles)`, but `test_TC_5964` only reads README text and does not invoke `tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat` or `tests/test_readme.py::test_TC_120_every_key_the_readme_documents_is_bound`; those shipped oracles are re-baselined and pass. The product is asserted overall, so the marks stay `full`. | `02-test-cases-T2.md:86-92`; `tests/test_project_order.py:209-249`; `tests/test_project_order_app.py:1160-1169` (HelpModal); `tests/test_readme.py:142-143`; run below: `test_readme.py` and `test_keymap.py` pass (61 passed). | Add the `?`/HelpModal assertion to TC-5963 (or append `; test_AT_5617_the_keys_and_the_maps` to the row), and name the two shipped oracle tests in LLR-5617.4/3 (or have TC-5964 invoke them). |

No BLOCKER or MAJOR finding: the shipped production paths for incT2 are correct against
HLR-5611..5619, all incT2 notices are literal with `markup=False` and the required title, the
atomic save/rollback path holds on a real read-only-file `PermissionError`, and the lens
guards hold.

## Full/partial re-check (card point 4)

Re-checked all 160 rows of `02-test-cases-T2.md` (the increment table plus the §8 canon table):
**160/160 remain `full`, 0 changes to `partial`.** Every expected value is read from
`incT2/examples/examples.json` (nothing retyped), and every row names a test that drives the
product itself — the real `TaskboardApp` pilot for app cases, `Board.move_project` for layer 0,
the real `views.kanban_order`/`gantt_plan`/`_kanban_matrix`/`_kanban_lanes` renderers, the raw
`KEYMAP`, and the raw README. No test stubs or mirrors the move algorithm; the only monkeypatch
is `taskboard.models.write_atomic` to spy/fail the real atomic writer (the failure path itself).
The only caveats are the E5-T2-5 test-name/parenthetical gaps and the E5-T2-4 requirement example
typo (TC-5956 itself asserts the right value, `undo.initial`); neither makes a test partial.

## Safety runs (card point 3)

Touched incT2 tests + law guards (touched files only, never the whole suite):

```
$ cd /home/javierg/github/taskboard-wt/t2-rev
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_project_order.py tests/test_keymap.py tests/test_readme.py \
    tests/test_markup_census.py tests/test_markup_sites.py tests/test_hygiene.py
61 passed in 108.55s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_project_order_app.py
32 passed in 48.45s
```

Lens safety (R-E3-2 refusals, R-E1-8/no-foreign-write, R-E4-1):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens.py tests/test_lens_app.py \
    -k "5994 or 5995 or 5997 or 6020 or 6021 or 5999 or AT_5624 or AT_5625 or 6017 or 6013 or 5991 or 5996"
14 passed, 49 deselected in 44.58s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens_app.py::test_AT_5629_hostile_and_windows_reads \
    tests/test_lens_drawn_app.py::test_AT_5639_key_delivery_and_marks_head \
    tests/test_lens.py::test_TC_6015_reader_seam_receives_the_registry_path_verbatim
3 passed in 6.81s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_project_tags.py::test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key
1 passed in 0.22s
```

What those cover, by code seat:
- R-E3-2 refusals in a lens: `_board_wide_refusal` is the first guard of all nine keys —
  `L` (`app.py:4427`), `O` (`:4517`), `K`/`J` (`:5602`), `a` (`:5737`), `X` (`:5893`),
  `p` (`:6095`), `P` (`:6116`), `f` (`:6122`) — with the exact verbs/messages/titles in
  `incT3/examples/examples.json`; TC-5997/TC-6020/TC-5999/AT-5624 pass (own and foreign rows,
  every board-wide key, no modal, no file change). The open-board keys (`e`, `[`, `]`, `!`, `b`,
  `+`, `-`, `m`, `M`, `x`, `t`, `T`, `d`) use `_foreign_refusal`; TC-5994/TC-5995/AT-5624 pass.
- R-E1-8 / open board never receives a foreign row: `LensBoard.path/save/save_atomic/_serialized`
  delegate to the open board (`lens.py:243-250`), `compose` copies foreign rows with prefixed ids
  only into the lens (`lens.py:325-343`), and no lens path writes a foreign file. TC-5999,
  TC-6017, TC-5995 and AT-5625 pass (foreign files byte-identical, folders unchanged, no
  prefixed/foreign row in DEV's file). Direct probe of a lens session (`enter_lens("acme")`, `]`
  on own `t-sso`, `u`, `esc`):
  ```
  lens on: True label: ('# acme · 3 boards · 3 projects', 'lens')
  phase after ]: Review
  phase after u: Doing
  lens off after esc: True
  dev prefixed ids: False
  dev project names: ['Portal Acme', 'App móvil', 'Ingest de datos', 'Infra']
  dev t-sso phase: Doing
  foreign files byte-identical: True True
  foreign folders unchanged: True True
  ```
- R-E4-1: `tests/test_project_tags.py:327-344` and `tests/test_project_tags_app.py:684-685`
  replaced the keymap digest with "no actions name tags except `tag_lens`"; TC-5928 passes.
- Markup injection: every incT2 `notify` in `action_project_move`/`action_undo` passes
  `markup=False` (`app.py:5602-5647`, `:4949-4982`); `tests/test_markup_census.py` and
  `tests/test_markup_sites.py` pass. Project names are `views.clip(name, 40)`, shown raw.
- Real read-only board save failure (not monkeypatched; `chmod 0444` on the board after the app
  is in the kanban, then `K`):
  ```
  order after: ['a', 'b', 'c'] == before: True
  file bytes unchanged: True
  undo stack unchanged: True
  notices: [("The project order could not be saved: [Errno 13] Permission denied: '/…/board.json'.", 'Order', False)]
  ```
  This confirms `action_project_move` catches the real `PermissionError` (an `OSError`), restores
  the exact pre-move project list, pops the undo entry, leaves the file untouched and notifies
  with markup off, title `Order` (LLR-5618.2). The undo branch uses the same rollback shape
  (`app.py:4955-4976`) and `self._undo_stack.append(entry)` after raising; TC-5968/AT-5618 cover
  the failed undo and duplicate-id rollback and pass.
- Windows key names, statically in the venv (Textual 8.2.8):
  ```
  '#' [Key(key='number_sign', character='#', ...)]
  '%' [Key(key='percent_sign', character='%', ...)]
  'K' [Key(key='K', character='K', ...)]
  'J' [Key(key='J', character='J', ...)]
  ```
  and the read-only lens reader catches `PermissionError` as `OSError`
  (`lens.py:127-141`), with the registry path passed verbatim (`_read_board_path`,
  `lens.py:84-94`; AT-5629/TC-6015 pass).
- Undo with duplicate ids and stale members is positional (`by_id` queues, not a `{p.id: p}` map
  for restoration; `app.py:4957-4971`); TC-5957/TC-5968 pass.

## Checks not run, and why

- **Windows Terminal / Windows CI runtime key delivery** (`#` under AltGr, `%`, `K`/`J`,
  `shift+↑↓`): cannot run on this Linux host (no Windows console). Per R-E1-12 the
  `windows-latest` CI job and the owner's manual checklist are the evidence. I did verify the
  Textual 8.2.8 parser mapping above and read `win32.EventMonitor` (UnicodeChar key-down path),
  and TC-5928/AT-5629/AT-5639/incT2 key tests pass on Linux.
- **`PermissionError` on a real Windows read of another board and real cross-drive (`G:\…`)
  files**: not runnable here. I ran the injected-seam tests (`AT-5629`, TC-6013, TC-6015 — pass)
  and the real Linux read-only-file `PermissionError` save probe above; read-only `lens.sources`
  catches `OSError` (including `PermissionError`).
- **Full pytest suite**: not run, per the owner's test scope (only touched test files and law
  guards). I ran the incT2 files, `test_keymap.py`, `test_readme.py`, `test_markup_census.py`,
  `test_markup_sites.py`, `test_hygiene.py`, the lens safety tests and TC-5928; the rest of the
  batch's app test files (incT1/incT3/incT4) were not rerun here (their E4 conductor runs are in
  the increment evidence).
- **Full `trace_check.py` run**: not re-run. The E4 integration records 14 gap lines from the
  §8 amended-canon table rows and 0 increment gaps (`incT2/evidence/e4-integration.md`); I
  checked that all 18 canon test names in §8 exist under `tests/`.
- **Mutant runners / E4 mutant evidence**: not re-run; reviewed only that the evidence files
  exist and the incT2 suite is green.
- **Lanes view (view 1) pressure ranking**: R-E1-2 accepted that view 1 keeps its pressure
  ranking; incT2's slice does not change `views.lanes_of`, so no incT2 test was run for it.
- **IME, CRLF and other terminal emulators**: not exercised; incT2 adds no new path or file
  encoding handling (it uses the shipped `save_atomic`/`write_atomic`).
- **Code review of incT1/incT3/incT4 beyond the batch-5 lens safety points**: out of this E5
  card's incT2 scope; only the requested batch-5 specifics (no foreign writes, no foreign row
  in the open board, R-E3-2, R-E4-1) were reviewed.
