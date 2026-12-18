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

## R-BE-4 … R-BE-7: the four failures left by the first full battery (conductor's second pass)

**All four are GREEN, with no assertion weakened.**
- Two are code fixes, test first. R-BE-5 is TC-206 and R-BE-7 is TC-2604. Both were RED on `5b86686`.
- Two are test re-baselines that follow a requirement or ruling. R-BE-4 is TC-5928 (as R-BE-3). R-BE-6 is TC-508 (the ruled 80-column shed).

The four files, the law guards and the stage, presentation-entry and tags-app files pass, together
with the rename's direct consumers. See the run at the end.

- Worktree `/home/javierg/github/taskboard-wt/b7`, branch `feat/ux-a-batch7-stages`, HEAD
  `5b86686`. No git command that changes state was run. `git archive` (read) is the only git
  write-free export used.
- Every python run used `HOME=$(mktemp -d)`. The interpreter was
  `/home/javierg/github/taskboard/.venv/bin/python`, and `taskboard.__file__` was
  `/home/javierg/github/taskboard-wt/b7/taskboard/__init__.py`.
- Source files touched: `taskboard/views.py`, `app.py`, `strip.py` and `entries.py` (4).

| id | test | cause | side | requirement | fix |
|---|---|---|---|---|---|
| R-BE-4 | `tests/test_project_tags.py::test_TC_5928_keymap_keeps_p_P_and_binds_no_tags_key` | The same class as R-BE-3. The guard matched the substring `"tag"` in `k.action`, so incG3's `stage_move(-1)`/`stage_move(1)` hit it ("s·tag·e"). | test (over-broad guard) | LLR-5607.3 (no tags key except `tag_lens`) | `tests/test_project_tags.py:347` (+ `import re` `:18`): `tag` is matched as a token not surrounded by letters, `(^\|[^a-z])tags?([^a-z]\|$)`. It was checked on these strings: `stage_move(-1)`, `stage_move(1)` and `stages` → no match; `tags_edit`, `tag_edit`, `add_tags`, `edit_tag(1)`, `tag` → match. |
| R-BE-5 | `tests/test_english.py::test_TC_206_no_literal_in_the_source_carries_the_old_copy` | There were three batch-7 literals, not one. The first full run printed only `offenders[:5]`. (a) `sin responsable` is painted at 5 sites: `app.py:1113` (start notice, incG4 `cbc270b`), `strip.py:446`/`:471` (echo, outcome, incG2 `d3181a7`), `views.py:4062` `STAGE_OWNERLESS` (OPEN ROADBLOCKS rows and THREAD, incG3 `486e94a`) and `views.py:8456` (presentation tail, incG4). These are the RED tree's lines; the fix lines are the fixed tree's. (b) The strip placeholder `b: el proveedor no entrega la API @maria next fri` (`entries.py:60`, painted, word `entrega`). (c) The kind word `tarea` (`entries.py:42`, R-E5-4 `d83bcdd`). | (a)/(b) product copy against the copy law (HLR-204): the requirements pinned the Spanish copy. (c) test: the law scanned typed input that is never painted. | (a) incG2 HLR-5715/LLR-5715.1 and AT-5715; incG3 LLR-5724.3, the *Owner text*/*Owner display* definitions and LLR-5726.3; incG4 the *Owner text* definition, LLR-5732.2 and LLR-5735.3. (b) incG2 Definitions, *The placeholder*. (c) LLR-5714.1 and the commission ("the Spanish words also work"), `00-e5-rulings.md:40`. | (a) The owner text is now `no owner` at all 5 sites (docstrings/comments `entries.py:81`, `app.py:1097`, `views.py:4629`, `:8454` too). (b) The placeholder is now `b: vendor won't deliver the API @maria next fri`: 47 cells, under the old 49, so no width changes. (c) `tests/test_english.py:134`/`:154` exempt the exact literals of `entries.KIND_WORDS` (the same form as its `STOP`/`CITY_TO_ZONE` data exemptions). The guard at `:142` shows the exemption is exact-only: `revisa la tarea` stays seen. |
| R-BE-6 | `tests/test_link_picker.py::test_TC_508_L_is_one_new_key_painted_at_80_columns` | `L` **is** painted (bar index 20 of 27). The failing half is "no key counted as dropped": the 80-column kanban/gantt bars end ` +2`. incG2's primary `E Entry` (LLR-5713.1) makes the 27 keys need 81 cells, so the fit rule sheds the rightmost `↓ ↑` and counts them. The cause was already bisected at incG3's integration (`incG3/evidence/e4-integration.md` item 3, TC-4752 G-7: green at `5f49908`, red at `597412a`). TC-508 was missed there. | requirement conflict, already ruled: the conductor accepted the 80-column shed ("the 80-column shed is the shipped fit rule"). | LLR-502.1 pins only `L` → `link`, not the empty overflow. The "no key dropped" clause is TC-508's own (ux UX-3). LLR-4505.2 is amended in the canon (`REQUIREMENTS.md:882`, "amended by 2026-12-17-batch-03, LLR-5713.1"). | Test re-baseline, `tests/test_link_picker.py:181-194`, computed from `keymap.fit_bar`/`bar_keys`, never typed. `L` is painted. The painted keys are the head of the bar order, with `L` inside it. `dropped == len(order) - len(shown)`. The painted ` +N` equals `dropped`. The docstring is updated (`:171-175`). |
| R-BE-7 | `tests/test_milestone_marks.py::test_TC_2604_the_sites_enumeration_every_milestone_mark_routes_through_the_seat` | There were four undeclared `◆` code lines, all from incG3. The run stops at the first one. (1) `views.py:4345` `_stage_axis`: the ruler's goal mark. (2) `:4405` `_stage_gantt_rows.task_row`: a stage task row's milestone label. (3) `:4779` `_ahead_line`: the AHEAD goal. (4) `:5040`: the head `◆ GANTT · STAGES`. A goal is a milestone task (`_goal_of`: "the project's last non-archived milestone task"), so (1)–(3) are milestone marks drawn outside the seat. (4) is a view-title glyph. | (1)–(3) product; (4) the census (a new title glyph) | LLR-2604.2 (every milestone site takes its mark from the seat; title glyphs are excluded). It conflicts with **LLR-5721.5** (the ruler goal "`◆` in its project hue"; TC-6480 asserts `PORTAL_HUE`). (4): LLR-5721.1 pins the head `◆ GANTT · STAGES`. | Code: the glyph comes from the seat and the hue stays the project's, the same at all three sites. `views.py:4347` (`_stage_axis` gains `board`, `:4315`, caller `:5041`), `:4406`, `:4782` (`_ahead_line` gains `board`, `:4752`, caller `:5064`). The census: `tests/test_milestone_marks.py:185` declares `c("◆ GANTT · STAGES", "bright", bold=True)`: 1 in `EXCLUSION_LINES` (the title-glyph class, precedent `◆ GANTT · LINK`). For an unclassed open milestone, which is every fixture, nothing changes. A classed goal or stage milestone now draws its class shape, and a reached one the hollow glyph, in the project hue. |

### RED on `5b86686` (before any change)

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider <the four nodes> -q
E   AssertionError: Key(keys='less_than_sign', show='<', action='stage_move(-1)', label='Stage−', ...)
E   'tag' is contained here:  stage_move(-1)                                    (TC-5928)
E   AssertionError: [('app.py', 1113, 'sin responsable'), ('entries.py', 60, 'b: el proveedor no entrega la API @maria next fri'),
E     ('entries.py', 42, 'tarea'), ('strip.py', 446, 'sin responsable'), ('strip.py', 471, ' · sin responsable')]   (TC-206;
E     a probe of the same walk also lists views.py:4062 and views.py:8456)
E   AssertionError: ?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  E  e  del  d  L  O  #  ⇥  H +2              (TC-508)
E   AssertionError: views.py:4345 draws ◆ outside the census: 'marks[x] = ("◆", _stage_hue(sp.project))'      (TC-2604)
4 failed in 1.62s
```

After the first R-BE-7 edit (the ruler goal only), TC-2604 stayed RED on the next site, `views.py:4405
'label = "     " + c("◆", hue) + …'`. A probe of the census's own sweep then listed the four lines
above, and after the fix it lists none.

### GREEN after: R-BE-7 with the stage gantt

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_milestone_marks.py tests/test_stage_gantt_*.py -q
97 passed in 245.10s (0:04:05)
```

The stage rows, ruler (`ruler_project_196`, `goal_cells`, TC-6480's hue) and AHEAD examples are
unchanged.

### R-BE-5: the examples, computed and never typed

The generators' own `sin responsable` literals and incG2's placeholder were changed to the new copy.
Then each `examples.json` was regenerated **outside the tree** and diffed key by key against `HEAD`.
Only the keys below changed:

- **incG2:** the full generator, from a `/tmp` copy importing this tree's `taskboard` (symlink, no
  bytecode written). The keys `placeholder`, `messages.placeholder`,
  `echo.roadblock_no_owner_default`, `echo.roadblock_default_with_holiday` and
  `outcomes.roadblock_no_owner` changed (5).
- **incG3:** the full generator on a `git archive 7b39eb8` copy with `prototypes/stages/*.py` copied
  in. This is the only place it runs, per `incG3/evidence/e4-integration.md`. The keys
  `ownerless.owner_text` and `ownerless.row_196/118/80` changed (4). The owner cell stays 15 cells,
  so `no owner` is padded with 7 spaces.
- **incG4:**
  - R-BE-2's `evidence/regen_notice_examples.py`, unchanged, from a `/tmp` copy. The full generator
    still stops at its hint rows, which is the pre-existing break. It changed `notice.{196,194,118}.message` and
    `.lines[1]` (6). The shorter owner text now lets each cut line show `· 3d · So…`.
  - `entries.owner_none` was then set from the generator's own dict literal, read with `ast` (1).
  - `toast`, `notice.80`, `one`, `many` and `long` are unchanged.

The other edits:
- **Requirements, amended in place:** `incG2/01-requirements.md` (the placeholder definition carries
  an R-BE-5 note), `incG3/01-requirements.md` and `incG4/01-requirements.md`. LLR-5715.1, LLR-5724.3,
  incG3's *Owner display* and incG4's *Owner text* each carry an R-BE-5 note.
- **LLR-5724.3's NC is rewritten.** "cut `sin responsable` in an 8-cell column … holds `sin re…`" has
  no teeth now, because `no owner` is exactly 8 cells. It now reads "draw its owner column 8 cells
  wide: the row … differs from `ownerless.row_<w>`".
- **Records:** the case rows in `02-test-cases-G2/G3/G4.md` and `interfaces.md:23`.
- **Kept verbatim:** the quotations of the owner's words: `COMMISSION.md`, the traceability lines
  `incG2:248`, `incG3:261` and `incG4:192`, and the verdict summaries `incG2:8` and `incG3:11`.
- **Tests:** `tests/test_entries.py:419` (`assert "no owner" in got.text`) and the docstrings that
  quoted the literal in `test_entries.py`, `test_entries_app.py`, `test_followup_notice.py`,
  `test_present_entries_views.py` and `test_stage_gantt_lower.py`.
- **The capture harness** `evidence/capture_batch7.py:425`, `:503` and `:538` and its docstrings,
  so a re-run asserts the painted copy.
- **Not touched**, as historical records: `steps.log`, `incG2/graph-proto-G2.cw.md`,
  `incG4/04-validation.md`, `incG3/evidence/e4-impl-harness/*` and
  `incG4/evidence/{mutant_runner.py, e4-impl-harness/pure.py}`.

### Canon amendments needed (`REQUIREMENTS.md`, not edited here)

- **`sin responsable` → `no owner`** in the rows HLR-5715 (`:1809`), LLR-5715.1 (`:1830`), LLR-5717.5
  (`:1841`), LLR-5719.2 (`:1846`), HLR-5724 (`:1853`), LLR-5724.3 (`:1875`, with the NC as above),
  LLR-5732.2 (`:1923`) and LLR-5735.3 (`:1938`).
- **LLR-2604.2 (`:335`).** The enumeration gains the stage gantt's three milestone sites:
  `_stage_axis` (the ruler goal), `_stage_gantt_rows.task_row` (the milestone label) and
  `_ahead_line` (the AHEAD goal). Each takes its glyph from the seat and its hue from the project
  (LLR-5721.5). The title-glyph exclusions gain the `◆ GANTT · STAGES` head.
- **LLR-5721.5 (`:1863`).** "the goal marked with the seat's glyph (`◆` for an unclassed open goal) in
  its project hue".
- **LLR-502.1 needs no change.** TC-508's own "no key counted as dropped" clause now follows the
  amended LLR-4505.2. The 80-column kanban/gantt shed is counted and lies after `L`.

### Open, for the conductor or the owner

- **The English copy `no owner` is my choice.** It is the app's own word, as in `@owner`, the cue,
  and the echo's `owner <name>` against `no owner`. It needs the owner's eye. The THREAD line now
  reads `opened · owner no owner`, which is awkward. Changing it would be a copy change beyond the
  literal.
- **The 15-cell owner column (LLR-5724.3/.4) exists only to fit `sin responsable`.** It is vestigial
  now: `no owner` fits the 8-cell column. The layout was kept unchanged, which is surgical. Dropping
  the widening is a layout change for a ruling.
- **R-BE-7 leaves a residual conflict.** At the three stage sites the seat gives the glyph, but the
  hue stays the project's, as LLR-5721.5 and TC-6480 require. The seat's class colour is not used. A
  full seat style would turn every plain goal from the project hue to `mut`, against LLR-5721.5.
- **`tarea` keeps the copy law blind to exactly the `KIND_WORDS` literals.** This follows the owner's
  "the Spanish words also work". If he wants the law to win, the Spanish kind words go, which is an
  LLR-5714.1 change.

### The set, GREEN after

The run covered:
- the four tests' files;
- the law guards (`test_markup_census`, `test_markup_sites`, `test_keymap`, `test_readme`, `test_colour_budget_app`, `test_hygiene`);
- `test_stage_gantt_*.py`, `test_present_entries_*.py` and `test_project_tags_app.py`;
- the rename's direct consumers (`test_entries.py`, `test_entries_app.py`, `test_followup_notice.py`).

```
$ HOME=$(mktemp -d) python -m pytest -p no:cacheprovider tests/test_project_tags.py tests/test_english.py \
    tests/test_link_picker.py tests/test_milestone_marks.py tests/test_markup_census.py tests/test_markup_sites.py \
    tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py \
    tests/test_stage_gantt_*.py tests/test_present_entries_*.py tests/test_project_tags_app.py \
    tests/test_entries.py tests/test_entries_app.py tests/test_followup_notice.py -q
taskboard /home/javierg/github/taskboard-wt/b7/taskboard/__init__.py
464 passed in 528.67s (0:08:48)
```

The whole suite was not run here. Every other consumer of the regenerated incG2/G3/G4 examples
(`test_present_*`, `test_stage_save_app`, `test_people_email`, …) is left to the next full battery.

## R-BE-8: the ownerless roadblock's THREAD line (conductor)

- **Cause:** after R-BE-5 renamed the owner text to `no owner`, the THREAD read
  `opened · owner no owner`.
- **Side:** product copy.
- **Requirement:** incG3's TC-6400 clause (LLR-5726.3), amended to read `opened · no owner`.
- **Fix:** `taskboard/views.py`, `_stage_thread_rows`' opened line. It writes
  `opened · owner <display>` with an owner, and `opened · no owner` without one.
- **Test:** `tests/test_stage_gantt_lower.py` TC-6400. It is RED before the fix (`1 failed`) and
  GREEN after; the stage-gantt suites plus the markup-census and English laws gave `97 passed`.
