# E4 implementer hand-back — incT4 (taskboard, batch 2026-12-17-batch-01)

Files changed: `taskboard/views.py`, `taskboard/app.py` (the presentation-export
module, `report_html.py`/`report_deck.py`, needed no change and was untouched).

## git diff --stat

```
 taskboard/app.py   |  58 +++++++++++++++--
 taskboard/views.py | 185 +++++++++++++++++++++++++++++++++++++++++++++--------
 2 files changed, 213 insertions(+), 30 deletions(-)
```

## Examples run

All examples were run with a throwaway HOME and the real `taskboard.lens`
fixture (the three boards Desarrollo `sky`, Comercial `lime`, Operación
`violet`, the same projects/tasks/dates as `examples/compute_examples.py`).
The checker is `/home/javierg/.hermes/cache/scratch/validate_t4.py`; its
running command and final output:

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/validate_t4.py
checks=238 fails=0
```

Every example below is one of those 238 assertions; all **held**.

### board_chip / board_chip_text · HEX (LLR-5634.1, LLR-5638.1, LLR-5638.3, LLR-5638.4)

Command snippet (from `validate_t4.py`):

```python
views.board_chip(ACME.label)
views.board_chip_text(ACME.label).plain, views.board_chip_text(ACME.label).cell_len
views.board_chip_text(EVERY.label).plain, views.board_chip_text(EVERY.label).cell_len
views.HEX["lens-chip"], views.HEX["chip-sky"]
```

Output:

```
[b #0d1117 on #2dd4bf] # acme [/][#8b98a5] 3 boards · 3 projects [/]
' # acme  3 boards · 3 projects  ' 31
' every board  3 boards · 10 projects ' 37
'#0d1117 on #2dd4bf'
```

Examples: `head.acme.board_chip_markup`, `head.acme.board_chip_plain`,
`head.acme.chip_text_plain`, `head.acme.chip_text_cells`,
`head.every.*`, `tag_chip_colour`, `head.fallback.plain` — **held**.
Checks `board_chip_markup`, `board_chip_plain`, `chip_text_plain`,
`chip_text_cells` (6/6) and fallback passed in `checks=238 fails=0`.

### board_chip_cut (LLR-5631.2, LLR-5638.2)

Snippet: `views.vis(name)` and `views.fit(name, 14).rstrip()` for all four names.

```
Desarrollo -> 'Desarrollo'
Plataforma de operaciones del equipo -> 'Plataforma de…'
開発チーム東京本社 -> '開発チーム東 …'
A😀B -> 'A😀B'
```

Examples `board_chip_cut` (4/4, vis/fitted/fitted_vis/fact/fact_cells) —
**held** in the 238 checks.

### _band_facts / kanban (LLR-5631.1, LLR-5631.3, LLR-5631.4, LLR-5631.5, LLR-5638.3, LLR-5638.4)

Snippet:

```python
for w in (196, 194, 118, 80):
    lines = views.render_kanban(ACME, False, None, TODAY, width=w, height=60).plain.split("\n")
    bands = [ln for ln in lines if " ▐ " in ln][:3]
    print(w, len(bands), [views.vis(ln) for ln in bands], repr(bands[0].rstrip()[:95]))
```

Output:

```
196 3 [196, 196, 196] ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───────────────────────────'
194 3 [194, 194, 194] ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───────────────────────────'
118 3 [118, 118, 118] ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───────────┼───────────────'
80 3 [80, 80, 80] ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ────┼───────'
80 high: '── high  2 open · 2 projects ──────────┼─────────────────┼──────────────┼───────'
```

Also checked exactly against `examples.json`:
`kanban[196/194/118/80].bands`, `band_plain_lengths`, `high_band`,
`band_chip_styles` (`bold #0d1117 on #38bdf8/#a3e635/#a78bfa`),
`kanban_long[196/194/118/80]`, `unknown_colour_band.not_a_colour` and
`.hostile_colour` (tone `chip-violet`, style `bold #0d1117 on #a78bfa`),
`whitespace_board_name.short/long` (`band`, `head`, `non_lens_head`,
`chip_markup`, `chip_plain`, `chip_text_plain`, flat/fitted) — **held**.
Rendered style check: `kanban chip ' Desarrollo ' style bold #0d1117 on #38bdf8`.

### _kanban_matrix / _kanban_lanes / _kanban_grouped / _kanban_cell / kanban_card / card_cell (LLR-5631.6, LLR-5631.7, LLR-5631.8)

Snippet: render at 196/194/118/80 in `presentation="matrix"`,
`presentation="lanes", group="project"`, and grouped + lanes with
`group="priority"` and `group="horizon"`.

Outputs (196 samples; all widths/counts matched in the 238-check run):

```
matrix 196 rows: ['▌▐ Portal Acme│ ...', '▌▐ Contrato A…│ ...', '▌▐ Soporte Ac…│ ...']
lanes 196 rows : ['▌▐ PORTAL ACME    │ ...', '▌▐ CONTRATO ACME  │ ...', '▌▐ SOPORTE ACME   │ ...']
priority 196 grouped marked_cards=10, lanes marked_cards=11, all_marked=true
priority 196 sample: '...│▌▊ !! Login con SSO                       │...'
horizon  196 grouped marked_cards=10, lanes marked_cards=11, all_marked=true
horizon  196-lanes sample: '▐ THIS WEEK       │...│▌▊ !! Login con SSO             +3d│▌▊ == Pruebas de carga         +1d│'
```

Examples `kanban_modes.matrix[196/194/118/80].rows` and `.marker_hex`,
`kanban_modes.lanes[196/194/118/80].rows` and `.marker_hex`,
`kanban_modes.priority` and `.horizon` at all widths (`<w>` and `<w>-lanes`:
`marked_cards`, `sample`, `all_marked`) — **held** (36/36).

### _gantt_group_label / _gantt_frame (LLR-5632.1, LLR-5632.2)

Snippet:

```python
for w in (196, 118, 80):
    lw = views.gantt_columns(w)[0]
    labs = [ln[:lw].rstrip() for ln in views.render_gantt(ACME, False, None, TODAY, width=w, height=40).plain.split("\n") if ln.startswith("▌")]
    print(w, labs)
```

Output:

```
196 ['▌▾ Portal Acme             ✓1', '▌▾ Contrato Acme', '▌▾ Soporte Acme']
118 ['▌▾ Portal Acme             ✓1', '▌▾ Contrato Acme', '▌▾ Soporte Acme']
80 ['▌▾ Portal Acme', '▌▾ Contrato Acme', '▌▾ Soporte Acme']
```

Also `gantt_long[196/118/80].label` (`▌▾ Portal Acme — migración c…` /
`▌▾ Portal Acme — m…`), `gantt[<w>].label_w`, `marker_hex`
(`#38bdf8`, `#a3e635`, `#a78bfa`), and rendered marker styles
`▌ style #38bdf8 / #a3e635 / #a78bfa` — **held** (all checks in 238 pass).

### _all_label / _all_head_row (LLR-5633.1, LLR-5633.2)

Snippet: `views.render_present_all(ACME, ("proj", ACME.projects[0].id), TODAY, w, h)`
for 196×62, 194×29, 118×30, 80×24, plus the long project and the SHED
boundary with `lens_board=SHED`.

Output:

```
196 ['▌⟦ ■ Portal Acme       4 open', '▌▾ ■ Contrato Acme     3 open', '▌▾ ■ Soporte Acme      3 open']
194 ['▌⟦ ■ Portal Acme       4 open', '▌▾ ■ Contrato Acme     3 open', '▌▾ ■ Soporte Acme      3 open']
118 ['▌⟦ ■ Portal Acme  4', '▌▾ ■ Contrato Acme', '▌▾ ■ Soporte Acme 3']
80  ['▌⟦ ■ Portal Acme  4', '▌▾ ■ Contrato Acme', '▌▾ ■ Soporte Acme 3']
present_labels.long-118 / long-80: '▌⟦ ■ Portal Acme —…'
present_label_shed.with_marker: '▌⟦ ■ Acme Web       1 open ▲1'
present_label_shed.no_marker:   '⟦ ■ Acme Web 1 open ▲1 no due'
```

Examples `present_labels[196/194/118/80].labels`, `.header`, `.timeline_w`,
`.label_w`, `present_labels.long-118/80.label`, `present_label_shed` — **held**.

### heads / head fallback (LLR-5634.2)

Snippet: first line of `render_kanban` and `render_gantt` for ACME and EVERY
at 196/118/80; `views.header(..., 20, chip=ACME.label)`.

Output (118):

```
acme  ' # acme  3 boards · 3 projects  KANBAN · grouped                                                             11 tasks'
acme  ' # acme  3 boards · 3 projects  ◆ GANTT                                                              nothing past due'
every ' every board  3 boards · 10 projects  KANBAN · grouped                                                       23 tasks'
every ' every board  3 boards · 10 projects  ◆ GANTT                                                        nothing past due'
fallback ' # acme  3 boards ·…'
```

Examples `head.<acme|every>.kanban_head_196/118/80`,
`gantt_head_196/118/80`, `head.fallback.plain` — **held** (13/13).

### present_hint / PresentScreen._hint (LLR-5634.3, LLR-5634.4)

Snippet: `app_module.PresentScreen(lens, ...)._hint(196/118/80)` and
`chip.copy().truncate(36 - 2 - 9, overflow="ellipsis")`.

Output (118):

```
acme  ' # acme  3 boards · 3 projects 1 gantt 2 split 3 all ⇥ · ←→ · ␣ hide · a all · x export · esc  ? keys'
acme cut36 ' # acme  3 boards · 3 pr…'
every ' every board  3 boards · 10 projects 1 gantt 2 split 3 all ⇥ · ←→ · ␣ hide · a all · x export · esc  ? keys'
every cut36 ' every board  3 boards ·…'
```

Examples `present_hint.acme/every` at 196/118/80, `chip_cells`,
`chip_cut_36`, and `present_frame_no_chip.acme/every` (`has_tag=false`) — **held**.

### R presents the lens / present_project_id / present_name (LLR-5635.1–.4)

Snippet: `render_present` gantt/split, `render_present_all`, foreign ids
`com:c-acme`/`com:t-renov`, `present_project_id`, `present_name`.

Output:

```
gantt   '◆ PRESENT · Portal Acme  gantt                                                                        4 open · 1 done'
split   '◆ PRESENT · Portal Acme  split                                                                        4 open · 1 done'
foreign '◆ PRESENT · Contrato Acme  gantt                                                                      3 open · 0 done'
all     '◆ PRESENT · 3 projects  all                                       10 open · nothing past due'
ids p-portal com:c-acme
names present-portal-acme-2026-12-17.html present-2026-12-17.html
empty_present.present_project_id: None
```

Examples `present_headers.gantt/split/all/foreign_gantt`,
`present_project_id`, `present_project_id_foreign`,
`present_headers.file_view12/file_view3`, `empty_present.present_project_id`
— **held**. Through the pilot (below): `R` opened view 1 on the lens,
foreign `com:t-renov` presented `Contrato Acme`, no-visible-project refusal
is the shipped `No project to present.` path (unchanged).

### present_deck_boards / action_export (LLR-5636.1–.6)

Snippet: `views.present_deck_boards(("dev","Desarrollo","sky",ACME), None)` →
`report_html.extract` → `report_deck.render`; same for `p-portal`.

Output:

```
lanes [('dev', 'Desarrollo', 'sky'), ('com', 'Comercial', 'lime'), ('ops', 'Operación', 'violet')]
overview boards ['Desarrollo', 'Comercial', 'Operación']
sha256 9ebc9cd5ce3fc06903ae42a290dd11a38230eed5a988bcd0df452c85d2b1f3ec
view1 lanes [('dev', 'Desarrollo')]
```

Also checked `deck.slides` sub lines (`Desarrollo · open 4 …`,
`Comercial · open 3 …`, `Operación · open 3 …`), `deck.cover_rows`,
`deck.view1_slide_boards`, `deck.excluded_projects_absent` (`App móvil`,
`Propuesta Globex`, `Guardias` absent), `hostile.deck_raw_script=false`,
`deck_escaped_board=true`, `deck_escaped_project=true`, `chip_plain` — **held**.
Through the pilot: view 3 `x` wrote `reports/present-2026-12-17.html` under
the open board (`dev`) with all three boards and no excluded project; view 1 `x`
on foreign selection wrote `reports/present-contrato-acme-<today>.html` with
only the Comercial lane; com/ops folders untouched.

### render_marks (LLR-5639.4)

Snippet: `views.render_marks(Directory(...), 0, 196/118/80, 8).plain.split("\n")[0].rstrip()`

```
196 '% Milestone classes  · every board · marks.json'
118 '% Milestone classes  · every board · marks.json'
80  '% Milestone classes  · every board · marks.json'
```

Examples `marks_head[196/118/80]` — **held**.

### keys (LLR-5639.1–.3; unchanged keymap)

Snippet: `keymap.KEYMAP` present entry and `keymap.PRESENT_KEYS` bindings.

```
present R
present_bindings ['1', '2', '3', 'tab', 'shift+tab', 'up,k', 'down,j', 'left,h', 'right,l', 'pageup', 'pagedown', 'space', 'a', 'u', 'shift+up,K', 'shift+down,J', 'enter', 'x', 'o', 'escape,q', 'question_mark']
```

Matches `examples.json` `keys.present`, `keys.present_bindings` — **held**
(no keymap change; `x` alone binds export).

### Pilot through the app (exports + E3-T4-8 curation)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/pilot_t4.py
PILOT OK: exports + curation gates held
```

### E3-T4-9 addendum (non-null present_rank lane order)

Snippet setting `present_rank` on ACME projects to
`{ops:o-acme: 0, p-portal: 1, com:c-acme: 2}` and reading
`present_deck_boards(..., None)` and `report_html.extract`.

```
present_order: ['Soporte Acme', 'Portal Acme', 'Contrato Acme']
deck lanes   : [('ops', 'Operación'), ('dev', 'Desarrollo'), ('com', 'Comercial')]
deck projects: ['Soporte Acme', 'Portal Acme', 'Contrato Acme']
band_base 7bd88ab2a2b9686f OK
band_app 07d9489b8290caef OK
present 7b9c70baa92a010c OK
ORDER + GOLDEN CHECK OK
```

### No-lens goldens / regressions (LLR-5637.2)

Golden SHA-256s are unchanged (see ORDER + GOLDEN CHECK above). Tests run:

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_band_shed.py tests/test_markup_census.py tests/test_present_html_export.py \
    tests/test_present_all.py tests/test_present_views.py tests/test_present_views_app.py
297 passed in 106.07s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens.py tests/test_present_milestone_row.py
117 passed in 4.35s

$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_lens_app.py
45 passed in 121.92s
```

Existing stale test (finding, not code): `tests/test_marks_manager.py`
TC-2606 still asserts `"# Milestone classes" in painted`; LLR-5639.4 /
R-E3-3 supersedes it with `% Milestone classes`:

```
2 failed, 16 passed in 17.62s
assert "# Milestone classes" in painted
       -> '% Milestone classes  · every board · marks.json'
```

This is the required head change; the test expectation needs updating by
whoever owns tests.

## Deviations from the graph / addenda notes

1. **E3-T4-8 (Addenda for E4) implemented beyond the proto graph.** The graph
   has no PresentScreen curation node; I added `PresentScreen._curation_notice`
   and `_curate_own` in `app.py` and gated `space` (`action_hide`/`_hide_all`),
   `a` (`action_show_all`) and reorder (`action_reorder`) on
   `origin(self._board, item).own`, refusing a foreign row with a lens notice
   (`<name> lives on <board>. The lens changes only the open board.`, title
   `# <tag>`/`every board`, `markup=False`, warning), skipping `save()` when only
   copies were hidden, and renumbering only own projects densely from their
   relative lens order. The notice wording is not pinned by requirements.
2. **`kanban_card` / `_kanban_cell` flag parameter name.** The graph says "the
   per-card mark flag" without naming it; I named it keyword-only `lens_mark`
   (and `card_cell` uses the graph's `mark` parameter). `_kanban_cell` passes it
   only when true.
3. **`_origin_mark` parameter.** Named `origin` per the graph; it accepts the
   `Origin` and returns `[<board_hex(board_colour)>]▌[/]` (violet fallback via
   `board_hex`, never a raw `HEX` lookup).
4. **`present_deck_boards` lens detection** is `origin(board, p)` over the
   in-scope projects (any non-None origin enters the lens branch); the non-lens
   single-lane path is otherwise byte-identical. Lens lane names are flattened
   with `_board_name` before entering the deck (LLR-5638.3, hostile/whitespace
   board names in the export).
5. **E3-T4-11 (Addenda for E4).** `views` imports `from .lens import origin`
   and uses `lens_board` parameter names; `_gantt_group_label` guards
   `g.project is not None`. incT3's `origin` is already total on a plain
   `Board` (`isinstance(lens, LensBoard)` check returns `None`), and `lens.py`
   / its plain-Board test are outside my owned files, so no `lens.py` change.
6. **E3-T4-9 remainder (fixture/threshold).** No fixture or test was added
   (tests/examples are outside my owned files); the ordering behaviour was
   verified manually above with non-null `present_rank`.
7. **`R` / views 1–3 behaviour** needed no `action_present` change: incT3
   already sets `app.board` to the lens, and `present_project_id` resolves
   foreign lens ids (`com:t-renov` → `com:c-acme`), verified through the pilot
   and layer-0 checks.
8. **Presentation-export module** (`report_html.py`, `report_deck.py`,
   `report_workspace.py`) needed no edit: `extract` already takes the lane list
   and escapes through `report._e`; deck outputs matched the recorded SHA-256
   `9ebc9cd5ce3fc06903ae42a290dd11a38230eed5a988bcd0df452c85d2b1f3ec`.
