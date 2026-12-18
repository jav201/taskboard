# Batch-end corrective pass — batch 2026-12-17-batch-03 (batch 7)

**Both capture findings are fixed, test first.** R-BE-1 (F-CAP-1, incG1) and R-BE-2
(F-CAP-2, incG4) were each RED on the tree before the fix and GREEN after. The batch-7
capture script, re-run on the fixed tree, prints no `FINDING` line. The touched set and the
law guards gave 230 passed and 2 failed. The 2 failures are pre-existing on `85d68c4` and
unrelated to this pass: AT-5608's `tag` substring matches `stage` (see the touched-set
section).

- Worktree `/home/javierg/github/taskboard-wt/b7-cap`, branch `b7-capfix-batch07`, base HEAD
  `85d68c4`. No git command that changes state was run.
- Every python run used `HOME=$(mktemp -d)`.
- The findings and their measurements: `git show 431ce11:.dev-flow/2026-12-17-batch-03/incG1/04-validation.md`
  (F-CAP-1) and `…/incG4/04-validation.md` (F-CAP-2).

| id | test | cause | side | requirement | fix |
|---|---|---|---|---|---|
| R-BE-1 (F-CAP-1) | `tests/test_stage_editor_app.py::test_tc_6515_every_row_of_the_form_keeps_its_readable_height[196×62, 194×29, 118×30]` (TC-6515) | The Team and Linked dates rows are plain `Horizontal`s, which default to `height: 1fr`. The stage editor makes the form taller than its `max-height: 90%`, so the `1fr` rows shrink to 1 cell. Their selects then paint only their top border. | product (layout) | new LLR-5704.8 (State) under HLR-5704, `incG1/01-requirements.md:552`; case row LLR-5704.8/1 in `incG1/02-test-cases-G1.md` | `taskboard/modals.py:1663` (`.form-row { height: auto; }` in `ProjectModal.DEFAULT_CSS`); `taskboard/modals.py:1725` and `:1733` (the two rows get `classes="form-row"`). `#modal-box` already scrolls as a whole, and its key line stays docked. |
| R-BE-2 (F-CAP-2) | `tests/test_followup_notice.py::test_TC_6431_LLR_5733_5_each_cut_line_fits_the_painted_toast[196×62, 194×29, 118×30, 80×24]` (TC-6431) | The cut width `min(60, W // 2) - 2` was typed from the `Toast` CSS alone. The painted toast holds fewer cells, for two reasons. The rack's `overflow-y: scroll` keeps a 2-cell vertical scrollbar, so `max-width: 50%` applies to W − 2. The warning toast's `border-left: outer` takes 1 more cell. The result was 58/57/38 against a paint of 57/55/36, so every cut line wrapped. | product (width rule) + examples (oracle) | LLR-5733.5 threshold and NC amended, and the *Notice line width* definition, in `incG4/01-requirements.md:114` and `:425`; case row LLR-5733.5/3 in `incG4/02-test-cases-G4.md` | `taskboard/app.py:1065` new `toast_content_width(app)`. It measures the width and never types it: the app's stylesheet plus Textual's own `ToastRack`/`Toast` rules are applied to a detached rack and toast, then Textual's box model resolves them. It takes off the rack's scrollbar and the toast's gutter. `taskboard/app.py:1095`/`:1119`: `followup_notice_lines(lanes, today, content_width)` cuts to the measured width. `taskboard/app.py:3519`: `_notify_followups` passes `toast_content_width(self)`. The hand-typed `TOAST_WIDTH, TOAST_PAD_H = 60, 1` are removed. |

## R-BE-1 — RED on the tree before the fix

```
$ HOME=$(mktemp -d) python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/b7-cap/taskboard/__init__.py
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_stage_editor_app.py -k tc_6515 -q
>               assert _short_rows(screen) == {}, (size, opener.__name__)
E               AssertionError: ((196, 62), 'open_edit')
E                 {'row 0 (Team)': (1, 3), 'row 1 (Linked dates)': (1, 3)}
E               AssertionError: ((194, 29), 'open_new')
E                 {'row 0 (Team)': (1, 3), 'row 1 (Linked dates)': (1, 3)}
E               AssertionError: ((118, 30), 'open_new')
E                 {'row 0 (Team)': (1, 3), 'row 1 (Linked dates)': (1, 3)}
3 failed, 22 deselected in 2.74s
```

The paint half of TC-6515 is not vacuous. With the row check switched off (a probe under
`/tmp`, not committed), the unfixed tree fails on the paint alone. The select paints only its
top border:

```
E   AssertionError: ((196, 62), 'open_edit', 'f-team', 'Mexico', '▊▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▎')
E   AssertionError: ((194, 29), 'open_new', 'f-team', 'Board', '▊▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▎')
E   AssertionError: ((118, 30), 'open_new', 'f-team', 'Board', '▊▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▎')
```

## R-BE-1 — GREEN after the fix

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_stage_editor_app.py -k tc_6515 -q
3 passed, 22 deselected in 5.55s
```

These are the row heights after the fix (height / tallest child), measured with a probe under
`/tmp`. "edit3" and "edit4" are the edit form with 3 and 4 stages. Before the fix the same
probe gave Team 1/3 and Linked dates 1/3 or 2/3 on every edit, and at 194×29 and 118×30 on the
new form too:

```
(196, 62) new    Horizontal.form-row:3/3 Horizontal.form-row:3/3 f-stage-row:3/3 Horizontal.modal-buttons:3/3
(196, 62) edit4  Horizontal.form-row:3/3 Horizontal.form-row:3/3 f-stage-row:3/3 Horizontal.modal-buttons:3/3
(194, 29) edit4  Horizontal.form-row:3/3 Horizontal.form-row:3/3 f-stage-row:3/3 Horizontal.modal-buttons:3/3
(118, 30) edit4  Horizontal.form-row:3/3 Horizontal.form-row:3/3 f-stage-row:3/3 Horizontal.modal-buttons:3/3
```

## R-BE-2 — RED on the tree before the fix

The run below is the new test alone, before the examples were re-baselined. The painted
`Toast.content_size.width` is the third tuple field:

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_followup_notice.py -k painted_toast -q
E   AssertionError: ((196, 62), 57, ['«El proveedor no entrega la API de pagos» · @maria · 2d ·…', '«Falta acceso VPN a la red de Acme» · ...ponsable · 3…', ...])
E   assert ['«El proveed...onsable · 3…'] == []
E   AssertionError: ((194, 29), 57, [...same two 58-cell lines...])
E   AssertionError: ((118, 30), 55, ['«El proveedor no entrega la API de pagos» · @maria · 2d …', '«Falta acceso VPN a la red de Acme» · s...sponsable · …', ...])
E   AssertionError: ((80, 24), 36, ['«El proveedor no entrega la API de pa…', '«Falta acceso VPN a la red de Acme» ·…', ..., '3 opens the gantt · # every board sho…'])
4 failed, 25 deselected in 2.09s
```

Next, the examples were re-baselined to the painted widths. The test helper also changed: it
hands the formatter the content width instead of the terminal width. The unfixed product
then failed the whole notice file:

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_followup_notice.py -q
21 failed, 8 passed in 6.69s
```

## R-BE-2 — GREEN after the fix

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_followup_notice.py -q
29 passed in 7.16s
```

## The examples (incG4's oracle)

- `incG4/examples/compute_examples.py` now measures the toast's content width on the paint.
  `_painted_toast(w)` reads `Toast.content_size.width` from a bare Textual app, with no
  taskboard code. The formula `min(60, (W - rack_bar) * 50 // 100) - 2 - border_left` is
  asserted equal to that paint at 196, 194, 118 and 80.
- `rack_bar` (2) and `border_left` (1) are read from the painted `ToastRack` and `Toast`.
- The full generator still stops at its hint-rows section on this tree. Its
  `ast.literal_eval` of `tests/test_present_narrow.py`'s `THRESHOLDS` no longer parses. This
  break is pre-existing (reproduced on a `git archive` copy of `85d68c4`) and is outside this
  pass.
- So `evidence/regen_notice_examples.py` runs the generator's own source up to its
  presentation section and rewrites only the width-dependent keys:
  - `toast`, which gains `rack_bar` and `border_left`;
  - `content_width` 57, 57, 55, 36;
  - `notice.{196,194,118,80,one,long}`.
- `notice.many` came out unchanged. A key-by-key diff against `HEAD` shows no other key
  changed.

## Real-app captures re-run

`capture_batch7.py` from `431ce11` ran from a `/tmp` copy with `TASKBOARD_ROOT` set to this
worktree and `CAPTURE_OUT=/tmp/b7capfix/caps`. The scenes were `stage-editor`,
`stage-editor-empty` and `start-notice`. Every scene's assertions held and **no `FINDING`
line was printed**. In the PNGs:
- the edit form at 196×62 paints `Team  Board ▼` and `Linked dates  push ▼` at full height;
- the start notice at 80×24 paints one row per line with `…` at its end.

## Touched set and law guards

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_stage_editor_app.py tests/test_stage_save_app.py tests/test_followup_notice.py tests/test_modal_keys.py tests/test_details_grid.py tests/test_project_tags_app.py tests/test_date_echo_app.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py -q
FAILED tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input[118x30]
FAILED tests/test_project_tags_app.py::test_AT_5608_keys_geometry_and_typed_input[80x24]
2 failed, 230 passed in 373.25s (0:06:13)
```

**230 passed, 2 failed. Both failures are pre-existing and are not caused by this pass.**
`git archive` of `85d68c4` was extracted to `/tmp/b7capfix/snap` (`taskboard.__file__` =
`/tmp/b7capfix/snap/taskboard/__init__.py`), and the same two nodes fail there identically:

```
E   AssertionError: Key(keys='less_than_sign', show='<', action='stage_move(-1)', label='Stage−', ...)
E   assert ('tag' not in 'less_than_s...-1) stage− <' ... or 'stage_move(-1)' == 'tag_lens'
E     'tag' is contained here:  less_than_sign stage_move(-1) stage− <
2 failed in 13.38s
```

- **Cause.** Batch 6's AT-5608 checks that no `KEYMAP` row mentions `tag` other than
  `tag_lens`. It matches the substring, so `s·tag·e` in incG3's `<`/`>` stage-move row hits.
- **Status.** This is a test defect for the conductor's ruling: a re-baseline of
  `tests/test_project_tags_app.py:685`, for example a word match. It is outside R-BE-1 and
  R-BE-2 and is not touched here. All the other 230 nodes of the set pass, the law guards
  included.

## trace_check

```
$ python ~/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG{1,2,3,4}/01-requirements.md --base 5f49908 --src taskboard
EVID   no 04-validation.md beside …/incG1/01-requirements.md   (and incG2, incG3, incG4)
trace_check: 4 US, 250 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
```

- 250 active requirements: 249 plus the new LLR-5704.8.
- CASE and TEST report no gap.
- The four EVID gaps are the `04-validation.md` files. They live in `431ce11`, which is not
  merged into this tree.

## Not done, open

- The full battery was not run here: the owner's rule, and a battery is running elsewhere.
- **Notes for the conductor's batch-end records (outside this pass's files):**
  - incG1's graph (`graph-proto-G1.cw.md`) does not carry LLR-5704.8.
  - incG4's graph does not carry the amended LLR-5733.5.
  - The `04-validation.md` files in `431ce11` still call F-CAP-1 and F-CAP-2 open.
- `toast_content_width` reads Textual internals: `Widget._get_default_css`,
  `Widget._get_box_model` and `textual.widgets._toast`. A Textual upgrade can move them. TC-6431's
  painted-toast test compares the result with the real paint at four sizes, so a drift fails
  RED and never passes silently.

## R-BE-3: `tests/test_project_tags_app.py::test_AT_5608…[118x30, 80x24]` (conductor)

- **Cause:** the guard looked for the substring `"tag"` in every KEYMAP row's text. incG3's
  stage-move rows (`stage_move`, `Stage−`, `Stage+`) hold the letters "tag" inside "stage".
- **Side:** the test was over-broad. It belongs with batch 5's R-E4-1.
- **Requirement:** LLR-5607.3 (no tags key except `tag_lens`).
- **Fix:** `tests/test_project_tags_app.py:686`, a test change. "tag" is matched as a token not
  surrounded by letters, `(^|[^a-z])tags?([^a-z]|$)`.
  - It still catches `tags_edit`, `# tags` and "add tags".
  - It no longer matches `stage_move` or "stages". This was checked on those strings.
- **GREEN:** `2 passed` (AT-5608 at both sizes).
