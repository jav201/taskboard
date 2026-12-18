# E5 review — incT4 (batch 2026-12-17-batch-01) — code and security

Reviewed `git diff 3e5cfa0 HEAD` for `taskboard/views.py`, `taskboard/app.py` and
`taskboard/report_deck.py` (report_deck.py is unchanged), the incT4 requirements
(`01-requirements.md`), `interfaces.md`, `00-e1-rulings.md`, `00-e3-rulings.md`,
`e3-corrections.md`, the e4 hand-backs, `02-test-cases-T4.md`, the incT4 tests and
their fixture, `tests/test_lens.py` / `tests/test_lens_app.py` for the batch-5
lens/R-E3-2 surfaces, and `taskboard/lens.py` / `taskboard/keymap.py` /
`taskboard/models.py` where incT4 reads them. Every command that imports
`taskboard` ran with a throwaway `HOME`; no real home, clipboard, network or git
state was touched.

## Findings

| id | tag (impl/design-gap) | severity (BLOCKER/MAJOR/MINOR) | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-T4-1 | impl | MAJOR | Presentation curation writes are unguarded: `PresentScreen.action_hide` / `_hide_all` / `action_show_all` / `action_reorder` (all touched by incT4's E3-T4-8 gating) call `self._board.save()` with no `try/except OSError`. In a lens `LensBoard.save()` delegates to the open board's `Board.save()` (`write_text`, non-atomic). A Windows `PermissionError` (locked/read-only board file) escapes the key action and crashes the app; the in-memory `show_in_present` / `present_rank` change is not rolled back. No requirement, AT/TC or graph node covers curation failure (incT1 explicitly deferred save-failure handling as backlog; incT2's atomic/rollback pattern is not used here). | `taskboard/app.py:559-562, 576-577, 587-588, 613-614, 627-628, 662-663`; `taskboard/lens.py:246-247`; `taskboard/models.py:1379-1381`; reproduced run below (`PermissionError` traceback through `_hide_all` → `LensBoard.save` → `fail`). | Wrap every curation save in `try/except OSError`, restore the pre-key value/order in memory, notify with `markup=False` (use the incT2 `Order` pattern and preferably `save_atomic()`), add a requirement + AT/NC and a PresentScreen curation graph node. |
| E5-T4-2 | impl | MINOR | `board_chip` mispaints a trailing backslash. Both the non-lens board chip and the lens chip word are built as `" {escape(text)} [/]"` (space between escaped text and `[/]`); Rich prints a trailing escaped backslash twice and the visible cell count grows by one. This violates LLR-5638.1 / HLR-5638 ("a trailing backslash ... paint the text literally ... measured and cut"); `board_chip_text`, `_band_rule` (`_literal`) and the gantt/present labels (escape immediately before `[/]`) are correct. The hostile examples only put a trailing backslash on the project name, never on a board name or lens tag, so TC-6055 / AT-5638 missed it. | `taskboard/views.py:731-741`; probe: board name `"x\\"` → `_strip(board_chip)` `' x\\\\  '` len 6 (literal `' x\\  '` len 5); lens label `"# acme\\ · 1 board · 1 project"` → plain len 32 vs literal 31. | Use `views._literal` on the flattened/cut plain text in both `board_chip` branches (as `_band_rule` already does); add trailing-backslash board-name and lens-tag arms to `LLR-5638.1` / examples / TC-6055 / AT-5638; update the `board_chip` graph function text (it currently prescribes `escape`). |
| E5-T4-3 | design-gap | MINOR | E3-T4-8 (presentation curation on a lens) was implemented in `app.py` beyond the proto graph (`_curation_notice`, `_curate_own`, refusal of `space`/`a`/`K`/`J` on foreign rows, save-skip on copies, own-only renumber) but has no requirement, AT/TC id, graph node or test anywhere. Its notice wording/title/timeout is unpinned; `02-test-cases-T4.md` has no row for it; the E3-corrections addendum for E4 remains unapplied; the e4-tester hand-back says no test asserts it. Our probe shows the intended behaviour currently holds (below), but a regression in the data-safety gate would not be caught. | `taskboard/app.py:340-361, 556-664`; `grep -n "curation\|_curation_notice\|_curate_own" .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md` (no clause), `02-test-cases-T4.md` (no row), `graph-proto-T4.cw.md` (no node); `e3-corrections.md:68-72`; `e4-test-handback.md:24-25, 348`. | Add the requirement/AT/NC (exact notice, title, `markup=False`, skip `save()` when only copies changed, own-only dense renumber), graph nodes/edges, and tests; or revert the unrequired deviation. |
| E5-T4-4 | design-gap | MINOR | The E3-T4-11 addendum for E4 was not applied to the graph: `graph-proto-T4.cw.md` still has no `_band_rule`, `_hint` or `origin`/I-T3-1 node/edge, and `_all_head_row` still carries the `LLR-5639.1`/`LLR-5639.2` req tags that `e3-corrections.md` says to drop; the plain-Board `origin` totality test was added in incT4's `test_TC_6053` rather than in incT3 as requested. The lint is valid (`not read=0`) but the graph diverges from the corrected design/requirements. | `graph-proto-T4.cw.md:127-128` (`_all_head_row` tags), node list lines 20-211 (no `_band_rule`, `_hint`, `origin`), `e3-corrections.md:75-80`, `tests/test_lens_drawn.py:742-743`; lint run below. | Update `graph-proto-T4.cw.md` (and baseline if needed) with the missing nodes/edges and corrected req tags; place/add the plain-Board origin test in incT3; re-run codewire_lint. |
| E5-T4-5 | impl | MINOR | `test_TC_6066` is weaker than the LLR-5631.8 threshold it is marked full for: `all("▌" in ln for ln in hits)` is tautological (`hits` is defined as lines containing `▌`), and marker colours are checked as `set(cols) == set(marker_hex)` plus membership rather than the exact per-card board→colour mapping, so a swapped board colour (e.g. Contrato in sky, Portal in lime) passes. `02-test-cases-T4.md` row `LLR-5631.8/4` should be `partial` until strengthened. | `tests/test_lens_drawn.py:304-324` (`n_marks` count, `assert all("▌" in ln for ln in hits)`, `set(cols)`); `01-requirements.md:349-354`; `02-test-cases-T4.md:55`. | Compare the ordered marker colours against the per-board origin colours (or derive expected per card from `lens.origin`), assert each card row starts with the mark, and re-mark `LLR-5631.8/4` full after the fix. |
| E5-T4-6 | impl | MINOR | `test_TC_6054`'s live app presentation-deck arm is missing and its comment is misleading: line 890 says "live APP presentation decks equal deck_app (views 1, 2, 3)" but line 891 only asserts the key set `{"1", "2", "3"}`; only layer-0 `mp.deck_bytes` is compared, to `deck_l0`, never the live app deck to `deck_app` (the conductor note records the Linux/Windows oracle mismatch and reverted AT-4656's oracle change). Thus the live app deck byte-identity clause of HLR-5637 / LLR-5637.2 is untested; row `LLR-5637.2/2` marked `full` should be `partial` or the test fixed with the Windows-correct oracle. | `tests/test_lens_drawn.py:793-891` (`890-891`), `e4-integration.md:51-58, 125-132`. | Add a live app deck comparison against the Windows-correct oracle (or explicitly mark the row partial and record the deferred oracle); do not weaken the golden file. |
| E5-T4-7 | impl | MINOR | The foreign-project view 1/2 export key path (graph `PresentScreen.action_export` unit 10 / §7 row 10; the `com:com:c-acme` key) has no test: `test_TC_6050` calls `report_html.extract(..., project=None)` for the foreign project (so `action_export`'s changed key is not used), and `test_AT_5636` exports only the own project `p-portal` in view 1. A regression in the returned-lane-id key would pass the suite. | `tests/test_lens_drawn.py:114-120, 622-645`; `tests/test_lens_drawn_app.py:480-519`; `graph-proto-T4.cw.md:158-161`; manual probe below passes (`present-contrato-acme-2026-12-17.html`, Comercial only). | Add an app test selecting a foreign lens project (`com:t-renov`) and pressing `x` in view 1/2, asserting the file name, the single Comercial lane and key; keep the layer-0 foreign lane test. |

## Safety runs (pasted)

Touched incT4 tests + R-E4-1 test (no failures):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/t4-rev/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens_drawn.py tests/test_lens_drawn_app.py tests/test_marks_manager.py tests/test_project_tags.py
........................................................................ [ 82%]
...............                                                          [100%]
87 passed in 53.51s
```

R-E3-2 / lens incT3 suite re-run (45 passed in 122.41s):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_lens_app.py
.............................................                            [100%]
45 passed in 122.41s (0:02:02)
```

Law guards + hygiene + modal keys + milestone marks (503 passed in 202.25s;
includes `test_markup_census.py`, `test_markup_sites.py`, `test_keymap.py`,
`test_english.py`, `test_prism_laws.py`, `test_readme.py`, `test_privacy_sweep.py`,
`test_cells.py`, `test_colour_budget*.py`, `test_palette_ration.py`,
`test_span_economy.py`, `test_hygiene.py`, `test_modal_keys.py`,
`test_milestone_marks.py`):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_cells.py tests/test_colour_budget_app.py tests/test_colour_budget.py \
    tests/test_colour_palette.py tests/test_palette_ration.py tests/test_prism_laws.py \
    tests/test_english.py tests/test_keymap.py tests/test_markup_census.py \
    tests/test_markup_sites.py tests/test_readme.py tests/test_privacy_sweep.py \
    tests/test_span_economy.py tests/test_hygiene.py tests/test_modal_keys.py \
    tests/test_milestone_marks.py
........................................................................ [ 14%]
...
........................................................................ [100%]
503 passed in 202.25s (0:03:22)
```

Targeted safety/lens nodes (nothing writes another board, open board has no
foreign rows, PermissionError reader, other-drive path, R-E3-2 refusals, hostile
reads; 9 passed in 22.77s):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens.py::test_TC_6017_lens_board_delegates_path_serialized_save_and_save_atomic \
    tests/test_lens.py::test_TC_6013_permission_error_from_injected_reader_is_unreadable \
    tests/test_lens.py::test_TC_6015_reader_seam_receives_the_registry_path_verbatim \
    tests/test_lens_app.py::test_TC_5999_nothing_writes_another_boards_file_in_a_session \
    tests/test_lens_app.py::test_AT_5625_origin_and_no_foreign_writes \
    tests/test_lens_app.py::test_TC_5994_foreign_row_refuses_all_thirteen_keys_and_clips_title \
    tests/test_lens_app.py::test_TC_6020_board_wide_keys_refuse_on_own_and_foreign_rows \
    tests/test_lens_app.py::test_AT_5629_hostile_and_windows_reads \
    tests/test_boards_home.py::test_TC_2203_board_chip
.........                                                                [100%]
9 passed in 22.77s
```

Shipped present/regression surfaces + board-chip test (364 passed in 118.86s):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_present_all.py tests/test_present_hide.py tests/test_present_html_export.py \
    tests/test_present_milestone_row.py tests/test_milestone_marks.py tests/test_marks_manager.py \
    tests/test_lens_drawn.py::test_TC_6031_band_chip_fact_and_styles
364 passed in 118.86s (0:01:58)
```

Lens safety probe (real `TaskboardApp` + `lens.compose`; own-row edit/undo,
foreign and own presentation curation, export; all board files/folders
byte-identical, open board holds no prefixed/foreign row):

```
lens open: ('# acme · 3 boards · 3 projects', 'lens') projects ['p-portal', 'com:c-acme', 'ops:o-acme']
cursor on ('proj', 'com:c-acme') origin ('com', 'Comercial', 'lime', False, 'c-acme')
space on foreign project notes: [('Contrato Acme lives on Comercial. The lens changes only the open board.', '# acme')]
foreign project show_in_present: True
own cursor ('proj', 'p-portal') origin ('dev', 'Desarrollo', 'sky', True, 'p-portal')
space on own project changed show_in_present: True -> False
reorder cursor (foreign) ('proj', 'com:c-acme') ('com', 'Comercial', 'lime', False, 'c-acme')
foreign J reorder ranks unchanged: True
reports files: ['present-2026-12-17.html']
other reports: []
dev ids with prefix: []
dev holds foreign names/titles: [] []
COM/OPS byte-identical: True True
folder snapshots identical: True True
```

Own-project lens reorder probe (only open-board ranks written; COM/OPS
byte-identical; no prefixed/foreign rows):

```
before order lens: [('p-portal', None), ('com:c-acme', None), ('ops:o-acme', None)]
after J lens: [('p-portal', 0), ('com:c-acme', None), ('ops:o-acme', None)]
dev ranks in file: [('p-portal', 0), ('p-app', None), ('p-ingest', None), ('p-infra', None)]
com/ops bytes identical: True True
prefixed ids in dev: []
foreign project names in dev: []
```

Foreign view 1/2 export probe (no test covers this key path; see E5-T4-7):

```
PresentScreen view: 0 project_id: com:c-acme project_name: Contrato Acme
notifications: [('Report written: present-contrato-acme-2026-12-17.html\n/tmp/foreign-export-400091/dev/reports\no opens it (10 s)', 'Report')]
dev reports: ['present-contrato-acme-2026-12-17.html']
slide boards: [..., 'Comercial · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged']
has Comercial: True has Desarrollo: False has Operación: False
other reports: []
```

Hostile/markup probe (board chip defect E5-T4-2; band/gantt/present correct):

```
input name repr: 'x\\\\' len 2
  markup repr: '[b #0d1117 on #38bdf8] x\\\\\\\\ [/] '
  strip plain repr: ' x\\\\\\\\  ' len 6
  text plain repr: ' x\\\\  ' len 5 cells 5
input name repr: 'portal [b]x[/b]\\\\' len 16
  strip plain repr: ' portal [b]x[/b]\\\\\\\\  ' len 20
  text plain repr: ' portal [b]x[/b]\\\\  ' len 19 cells 19
input name repr: '# acme\\\\ · 1 board · 1 project' len 29
  strip plain repr: ' # acme\\\\\\\\  1 board · 1 project  ' len 32
  text plain repr: ' # acme\\\\  1 board · 1 project ' len 30 cells 30
```

Key delivery / keymap conflict probe:

```
'#' -> ['number_sign']
'%' -> ['percent_sign']
'R' -> ['R']
'x' -> ['x']
'1' -> ['1']
'2' -> ['2']
'3' -> ['3']
'\t' -> ['tab']
'\x1b[Z' -> ['shift+tab']
tags_actions: [('number_sign', 'tag_lens')]
duplicate key bindings: {}
```

Windows/permission/path probe:

```
chmod-000 read raises: PermissionError          (sources/tests catch it as 'unreadable')
other-drive verbatim path: G:\boards\ops\board.json
```

Save-failure probe (E5-T4-1; traceback excerpt):

```
PermissionError: [Errno 13] Permission denied: '/tmp/savefail-.../dev/board.json'
  File "taskboard/app.py", line 549, in action_hide
    self._hide_all()
  File "taskboard/app.py", line 577, in _hide_all
    self._board.save()
  File "taskboard/lens.py", line 247, in save
    return self.open_board.save()
```

Graph lint (E5-T4-4):

```
$ ... codewire_lint.py .dev-flow/2026-12-17-batch-01/incT4/graph-proto-T4.cw.md
not read=0 nodes=18 entities=2 edges=20
$ ... codewire_lint.py .dev-flow/2026-12-17-batch-01/incT4/graph-baseline-T4.cw.md
not read=0 nodes=16 entities=2 edges=10
```

## Full/partial re-check (card point 4)

`02-test-cases-T4.md` has 195 table rows (the 150 case rows plus the amended-canon
rows); every one is marked `full`. I re-read each mapped test and re-ran all 46
incT4 test functions plus the referenced shipped `test_TC_2203_board_chip`. The
re-check changes/re-marks 2 rows, not a broad change:

- `LLR-5631.8/4` (and the colour/`all_marked` clause of `test_TC_6066`): should be
  `partial` until the per-card board→colour mapping is asserted and the tautological
  `all_marked` assertion is replaced (E5-T4-5).
- `LLR-5637.2/2` (`goldens.present`): should be `partial` until the live app
  presentation-deck arm is asserted against the Windows-correct oracle, or the
  deferral is recorded in the row (E5-T4-6).

Every other row's named example arms are produced by the unmocked product and
asserted exactly; `LLR-5638.1/1`'s trailing-backslash arm for board/tag is a
separate missing arm (E5-T4-2), and the foreign view-1/2 export key path is an
uncovered graph slice unit rather than a wrongly marked example row (E5-T4-7).

## Checks not run, and why

- **Windows Terminal runtime, Windows CI job and the owner's manual checklist** —
  no Windows host/job here; Textual 8.2.8 `win32.py`/`_xterm_parser.py` were read
  and the parser/binding probe above was run on POSIX. Actual AltGr `#`, Shift+5
  `%`, `R`, `1/2/3`, `tab/shift+tab`, `x` delivery, `PermissionError` on a real
  Windows locked file, and CRLF round-trips were not executed; the `PermissionError`
  probes used an injected save failure and `chmod 000`/the read seam.
- **Full test suite** — the owner's scope rule is touched test files + law guards +
  the batch-specific surfaces; I did not run the whole suite. The conductor's 509
  passed re-run is in `evidence/e4-green-conductor.txt` and was read, not repeated.
  `tests/test_present_milestone_row_at.py` (AT-4656, pre-existing Linux/Windows
  oracle mismatch) was not re-run; the conductor's note and Windows baseline were read.
- **`compute_examples.py` end-to-end** — it regenerates `examples.json` in the
  tree; the write-one-file rule forbids that. The examples were exercised by the
  tests (all 46 incT4 nodes) and the saved values match the code paths probed above.
- **Interactive/PTY visual captures and real terminal rendering** — assertions are
  on Textual `Text`/rendered plain output and spans; no screenshot/PTY capture was
  inspected. No clipboard, network or real board/home was touched.
- **Mutation testing / new negative-control runs** — the E5 pass is review-only; I
  did not run the mutant runner, though the missing assertions in E5-T4-5/6/7 were
  identified by code/test reading and probes.
- **E3-T4-8 notice wording** — the implementation's notice text/title/timeout is
  unpinned; the probe shows the current output, but no requirement fixes it.

**Counts: 0 BLOCKER, 1 MAJOR, 6 MINOR** (E5-T4-1 MAJOR; E5-T4-2..7 MINOR; tags:
E5-T4-3 and E5-T4-4 design-gap, the other five impl).
