# E4 tester hand-back — incT4 (the lens drawn and presented)

Batch 2026-12-17-batch-01. Written:
`02-test-cases-T4.md`, `tests/lens_drawn_fixture.py`,
`tests/test_lens_drawn.py` (layer 0, goldens, deck, AST, keys),
`tests/test_lens_drawn_app.py` (AT-5631..AT-5639 through keys plus TC-6046
and TC-6059).
Re-baselined for the accepted ruling R-E3-3 / LLR-5639.4:
`tests/test_marks_manager.py` line 284 (`# Milestone classes` -> `% Milestone
classes`); that node is RED on base until `views.render_marks` changes its head.

Every expected value is loaded from
`.dev-flow/2026-12-17-batch-01/incT4/examples/examples.json`; nothing is
retyped or hand-counted. The lens is composed by the product
(`taskboard.lens.compose`) over real boards under each test's `tmp_path`; no
real home, registry, clipboard or network is touched. Private seams are reached
lazily inside the test bodies, so both files collect on the base tree and each
node fails individually there (never a collection error).

Addenda for E4: E3-T4-9 is covered by
`test_TC_6047_lane_overview_order_follows_present_order_with_ranks` (a
present_rank fixture proving lanes/overview/cover follow `present_order(lens)`);
E3-T4-11's plain-Board `origin` totality is covered by TC-6053 / AT-5637;
E3-T4-8 (presentation curation on a lens) has no requirement/AT/TC in
`01-requirements.md` and remains deferred (see open gaps).

## trace_check

Command run from the repository root (`/home/javierg/github/taskboard-wt/t4-test`),
with the card's shorthand expanded to fnmatch wildcards (as in the T3 hand-back):

```
$ /home/javierg/github/taskboard/.venv/bin/python \
    /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md \
    --tests tests --ids "US-5604" "HLR-563*" "LLR-563*" "AT-563*" "TC-60[3-6]*"
trace_check: 45 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exited 0
```

The 45 active matched requirements are HLR-5631..5639 (9) and
LLR-5631.1..LLR-5639.4 (36); every requirement alternative in
`02-test-cases-T4.md` carries a
`<requirement id>/<n> | example id | test name | full` row, and every row
says `full`.

## RED transcript — base tree (package `__file__` printed at the top)

### `tests/test_lens_drawn.py`

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print('taskboard.__file__ =', taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t4-test/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_lens_drawn.py
FFFF.FFFFFFFFFF..FFFFFF.FF.FFFF...F                                      [100%]
=================================== FAILURES ===================================
E   AssertionError: assert (3 == 3 and ['▐ Portal Ac...────────────'] == [' Desarrollo...────────────']
     +  where 3 = len(['▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───┼───────────────────────────────────────┼─────────────────...───────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────'])
      
      At index 0 diff: '▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───┼───────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────' != ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ──────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────'
      Use -v to get more diff)
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:170: AssertionError: assert (3 == 3 and ['▐ Portal Ac...────────────'] == [' Desarrollo...────────────'])
E   AssertionError: ({'name': 'Desarrollo', 'vis': 10, 'fitted': 'Desarrollo', 'fitted_vis': 10, ...}, '▐ Proyecto cut  1 open · ends Dec ...──────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────')
    assert False
     +  where False = <built-in method startswith of str object at 0x7fe745a45b60>((' Desarrollo ' + ' '))
     +    where <built-in method startswith of str object at 0x7fe745a45b60> = '▐ Proyecto cut  1 open · ends Dec 22 · no due ───────────────────────────────────────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────'.startswith
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:198: AssertionError: ({'name': 'Desarrollo', 'vis': 10, 'fitted': 'Desarrollo', 'fitted_vis': 10, ...}, '▐ Proyecto cut  1 open · ends Dec ...──────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────')
E   AssertionError: 196
    assert ['▐ Portal Ac...────────────'] == [' Desarrollo...────────────']
      
      At index 0 diff: '▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ───┼───────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────' != ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ──────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:210: AssertionError: 196
E   AssertionError: 196
    assert '▐ Portal Acm...─────────────' == ' Plataforma ...─────────────'
      
      -  Plataforma de…  ▐ Portal Acme — migración completa de la plataforma  1 open · ends Dec 27 · no due ────────────────────────────────────────────┼──────────────────────────────────┼────────────────
      ? -----------------
      + ▐ Portal Acme — migración completa de la plataforma  1 open · ends Dec 27 · no due ─────────────────────────────────────────────────────────────┼──────────────────────────────────┼────────────────
      ?                                                                                    +++++++++++++++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:229: AssertionError: 196
E   AssertionError: 196
    assert ['▐ Portal Ac...      │  25%'] == ['▌▐ Portal A...      │  25%']
      
      At index 0 diff: '▐ Portal Acme │ ▊                                 │ ▊                                │ ▊                                │ ▊                                │ ▊                                │  50%' != '▌▐ Portal Acme│ ▊                                 │ ▊                                │ ▊                                │ ▊                                │ ▊                                │  50%'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:256: AssertionError: 196
E   AssertionError: 196
    assert ['▐ PORTAL AC...           │'] == ['▌▐ PORTAL A...           │']
      
      At index 0 diff: '▐ PORTAL ACME     │▊ ++ Exportar a PDF            +20d│▊ == Panel de métricas         +12d│▊ !! Login con SSO              +3d│▊ == Pruebas de carga          +1d│▊ Mockups                      -9d' != '▌▐ PORTAL ACME    │▊ ++ Exportar a PDF            +20d│▊ == Panel de métricas         +12d│▊ !! Login con SSO              +3d│▊ == Pruebas de carga          +1d│▊ Mockups                      -9d'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:279: AssertionError: 196
E   AssertionError: (196, 'priority', 'grouped')
    assert 0 == 10
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:305: AssertionError: (196, 'priority', 'grouped')
E   AssertionError: 196
    assert [] == ['▌▾ Portal A...Soporte Acme']
      
      Right contains 3 more items, first extra item: '▌▾ Portal Acme             ✓1'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:341: AssertionError: 196
E   StopIteration
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:367: StopIteration
E   AssertionError: (196, 62)
    assert ['⟦ ■ Portal ...      3 open'] == ['▌⟦ ■ Portal...      3 open']
      
      At index 0 diff: '⟦ ■ Portal Acme 4 open no due' != '▌⟦ ■ Portal Acme       4 open'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:394: AssertionError: (196, 62)
E   AssertionError: assert '⟦ ■ Acme Web...pen ▲1 no due' == '▌⟦ ■ Acme We...    1 open ▲1'
      
      - ▌⟦ ■ Acme Web       1 open ▲1
      ? -             ------
      + ⟦ ■ Acme Web 1 open ▲1 no due
      ?                       +++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:426: AssertionError: assert '⟦ ■ Acme Web...pen ▲1 no due' == '▌⟦ ■ Acme We...    1 open ▲1'
E   AssertionError: assert '[b #0d1117 o...s · 3 p… [/] ' == '[b #0d1117 o...projects [/] '
      
      - [b #0d1117 on #2dd4bf] # acme [/][#8b98a5] 3 boards · 3 projects [/] 
      ?                ^^^^           ^^^^^^^^^^^^               ^^^^^^^
      + [b #0d1117 on #a78bfa] # acme · 3 boards · 3 p… [/] 
      ?                ^^^  +         ^               ^
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:465: AssertionError: assert '[b #0d1117 o...s · 3 p… [/] ' == '[b #0d1117 o...projects [/] '
E   AssertionError: ('acme', 196)
    assert ' # acme · 3 ...     11 tasks' == ' # acme  3 b...     11 tasks'
      
      Skipping 138 identical trailing characters in diff, use -v to show
      -  # acme  3 boards · 3 projects  KANBAN · grouped         
      ?                        ^^^^^^^
      +  # acme · 3 boards · 3 p…  KANBAN · grouped              
      ?         +               ^                           +++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:494: AssertionError: ('acme', 196)
E   AssertionError: ('acme', 196)
    assert ' # acme · 3 ...leave  ? keys' == ' # acme  3 b...leave  ? keys'
      
      -  # acme  3 boards · 3 projects 1 gantt  2 split  3 all  ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave  ? keys
      ?                        ^^^^^^^
      +  # acme · 3 boards · 3 p…  1 gantt  2 split  3 all  ⇥ next · ←→ ↑↓ move · ␣ hide · a show all · x export · esc leave  ? keys
      ?         +               ^^
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:514: AssertionError: ('acme', 196)
E   AssertionError: assert ['⟦ ■ Portal ...orte Acme  3'] == ['▌⟦ ■ Portal...porte Acme 3']
      
      At index 0 diff: '⟦ ■ Portal Acme   4' != '▌⟦ ■ Portal Acme  4'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:571: AssertionError: assert ['⟦ ■ Portal ...orte Acme  3'] == ['▌⟦ ■ Portal...porte Acme 3']
E   AssertionError: assert [{'id': 'dev'...lour': 'sky'}] == [{'id': 'dev'...r': 'violet'}]
      
      Right contains 2 more items, first extra item: {'id': 'com', 'name': 'Comercial', 'colour': 'lime'}
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:585: AssertionError: assert [{'id': 'dev'...lour': 'sky'}] == [{'id': 'dev'...r': 'violet'}]
E   AssertionError: assert [{'project': ...'Desarrollo'}] == [{'project': ... 'Operación'}]
      
      At index 1 diff: {'project': 'Contrato Acme', 'sub': 'Desarrollo · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged', 'board': 'Desarrollo'} != {'project': 'Contrato Acme', 'sub': 'Comercial · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged', 'board': 'Comercial'}
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:608: AssertionError: assert [{'project': ...'Desarrollo'}] == [{'project': ... 'Operación'}]
E   AssertionError: assert ['Desarrollo'] == ['Desarrollo'..., 'Operación']
      
      Right contains 2 more items, first extra item: 'Comercial'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:618: AssertionError: assert ['Desarrollo'] == ['Desarrollo'..., 'Operación']
E   AssertionError: assert [('dev', 'Desarrollo', 'sky')] == [('com', 'Comercial', 'lime')]
      
      At index 0 diff: ('dev', 'Desarrollo', 'sky') != ('com', 'Comercial', 'lime')
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:639: AssertionError: assert [('dev', 'Desarrollo', 'sky')] == [('com', 'Comercial', 'lime')]
E   AssertionError: assert ['dev'] == ['com', 'ops', 'dev']
      
      At index 0 diff: 'dev' != 'com'
      Right contains 2 more items, first extra item: 'ops'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:666: AssertionError: assert ['dev'] == ['com', 'ops', 'dev']
E   assert ('&lt;script&gt;&amp;&quot;x&quot;' in '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, ini...y === \'End\') { show(slides.length - 1); e.preventDefault(); }\n  });\n  show(0);\n})();\n</script>\n</body></html>\n') == True
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:717: assert ('&lt;script&gt;&amp;&quot;x&quot;' in '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, ini...y === \'End\') { show(slides.length - 1); e.preventDefault(); }\n  });\n  show(0);\n})();\n</script>\n</body></html>\n') == True
E   AssertionError: views._band_facts does not read origin
    assert False
     +  where False = <function test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat.<locals>.reaches_origin at 0x7fe7458880f0>('_band_facts')
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:790: AssertionError: views._band_facts does not read origin
E   assert '▐ Portal [bo...─────────────' == ' <script>&"x...─────────────'
      
      -  <script>&"x"  ▐ Portal [bold]Acme[/bold]\  1 open · ends Dec 22 · no due ────┼──────────────────────┼────────────────
      ? ---------------
      + ▐ Portal [bold]Acme[/bold]\  1 open · ends Dec 22 · no due ───────────────────┼──────────────────────┼────────────────
      ?                                                            +++++++++++++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:912: assert '▐ Portal [bo...─────────────' == ' <script>&"x...─────────────'
E   AssertionError: ({'name': 'Desarrollo', 'vis': 10, 'fitted': 'Desarrollo', 'fitted_vis': 10, ...}, '▐ Proyecto cut  1 open · ends Dec ...──────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────')
    assert False
     +  where False = <built-in method startswith of str object at 0x7fe7458febb0>((' Desarrollo ' + ' '))
     +    where <built-in method startswith of str object at 0x7fe7458febb0> = '▐ Proyecto cut  1 open · ends Dec 22 · no due ───────────────────────────────────────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────'.startswith
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:952: AssertionError: ({'name': 'Desarrollo', 'vis': 10, 'fitted': 'Desarrollo', 'fitted_vis': 10, ...}, '▐ Proyecto cut  1 open · ends Dec ...──────────┼────────────────────────────────────────────┼────────────────────────────────────────────┼────────────────')
E   AssertionError: short
    assert '▐ Proyecto w...─────────────' == ' A B C  ▐ Pr...─────────────'
      
      -  A B C  ▐ Proyecto ws  1 open · ends Dec 22 · no due ───────────────────────┼────────────────────────┼────────────────
      ? --------
      + ▐ Proyecto ws  1 open · ends Dec 22 · no due ──────┼────────────────────────┼────────────────────────┼────────────────
      ?                                              ++++++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:978: AssertionError: short
E   AssertionError: not_a_colour
    assert '▐ Proyecto r...─────────────' == ' Tablero rar...─────────────'
      
      -  Tablero raro  ▐ Proyecto raro  1 open · ends Dec 22 · no due ──────────────┼────────────────────────┼────────────────
      ? ---------------
      + ▐ Proyecto raro  1 open · ends Dec 22 · no due ────┼────────────────────────┼────────────────────────┼────────────────
      ?                                                +++++++++++++++
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:1008: AssertionError: not_a_colour
E   AssertionError: 196
    assert '# Milestone ... · marks.json' == '% Milestone ... · marks.json'
      
      - % Milestone classes  · every board · marks.json
      ? ^
      + # Milestone classes  · every board · marks.json
      ? ^
/home/javierg/github/taskboard-wt/t4-test/tests/test_lens_drawn.py:1084: AssertionError: 196
=========================== short test summary info ============================
FAILED tests/test_lens_drawn.py::test_TC_6031_band_chip_fact_and_styles - Ass...
FAILED tests/test_lens_drawn.py::test_TC_6032_board_name_cut_to_14_cells - As...
FAILED tests/test_lens_drawn.py::test_TC_6033_band_rule_widths_at_all_four_widths
FAILED tests/test_lens_drawn.py::test_TC_6034_long_band_keeps_chip_and_drops_facts_first
FAILED tests/test_lens_drawn.py::test_TC_6064_kanban_matrix_marks_every_project_row
FAILED tests/test_lens_drawn.py::test_TC_6065_kanban_lanes_project_labels_carry_board_mark
FAILED tests/test_lens_drawn.py::test_TC_6066_priority_and_horizon_cards_carry_board_marks
FAILED tests/test_lens_drawn.py::test_TC_6036_gantt_mark_labels_and_colours
FAILED tests/test_lens_drawn.py::test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds
FAILED tests/test_lens_drawn.py::test_TC_6038_present_view3_labels_and_marker_colours
FAILED tests/test_lens_drawn.py::test_TC_6039_present_label_shed_and_long_labels
FAILED tests/test_lens_drawn.py::test_TC_6040_lens_chip_markup_text_and_label_tuple
FAILED tests/test_lens_drawn.py::test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback
FAILED tests/test_lens_drawn.py::test_TC_6042_present_key_line_opens_with_lens_chip
FAILED tests/test_lens_drawn.py::test_TC_6045_view3_presents_every_shown_project
FAILED tests/test_lens_drawn.py::test_TC_6047_deck_lanes_order_names_and_reports_folder
FAILED tests/test_lens_drawn.py::test_TC_6048_deck_slide_sub_lines_name_their_board
FAILED tests/test_lens_drawn.py::test_TC_6049_deck_overview_and_cover_group_by_origin_board
FAILED tests/test_lens_drawn.py::test_TC_6050_deck_view12_holds_only_presented_project_and_lane
FAILED tests/test_lens_drawn.py::test_TC_6047_lane_overview_order_follows_present_order_with_ranks
FAILED tests/test_lens_drawn.py::test_TC_6052_deck_escapes_hostile_board_and_project
FAILED tests/test_lens_drawn.py::test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat
FAILED tests/test_lens_drawn.py::test_TC_6055_hostile_board_project_and_tag_paint_literally
FAILED tests/test_lens_drawn.py::test_TC_6056_board_chip_cut_measures_in_cells
FAILED tests/test_lens_drawn.py::test_TC_6057_load_rule_strips_controls_and_whitespace_flattens
FAILED tests/test_lens_drawn.py::test_TC_6058_unknown_and_hostile_colours_draw_violet
FAILED tests/test_lens_drawn.py::test_TC_6063_marks_manager_head_names_percent
27 failed, 8 passed in 1.20s
exited 1
```

### `tests/test_lens_drawn_app.py`

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print('taskboard.__file__ =', taskboard.__file__)"
taskboard.__file__ = /home/javierg/github/taskboard-wt/t4-test/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=short -rf tests/test_lens_drawn_app.py
FFFFFF.FF..                                                              [100%]
=================================== FAILURES ===================================
____________________ test_AT_5631_the_kanban_band_of_a_lens ____________________
tests/test_lens_drawn_app.py:253: in test_AT_5631_the_kanban_band_of_a_lens
    _assert_painted_in_order(lines, exp["bands"], f"bands {w}")
tests/test_lens_drawn_app.py:199: in _assert_painted_in_order
    raise AssertionError(f"{what}: missing {want!r} (first lines {sample!r})") from None
E   AssertionError: bands 196: missing ' Desarrollo  ▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due ──────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────' (first lines [' # acme · 3 boards · 3 p…  KANBAN · grouped                                                                                                                                                11 tasks', 'BACKLOG                                                  3│NEXT                                  3│DOING                                  3/3│REVIEW                              1│✓ DONE 1', '──────────────────────────────────────────────────────────┼───────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────', '── high  2 open · 2 projects ─────────────────────────────┼───────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────', '                                                          │                                       │▊ !! Login con SSO                        │                                     │', '                                                          │                                       │▊ Portal +3d                              │                                     │', '                                                          │                                       │┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈│                                     │', '                                                          │                                       │▊ !! Renovación anual                     │                                     │'])
_____________________ test_AT_5632_the_gantts_board_marks ______________________
tests/test_lens_drawn_app.py:311: in test_AT_5632_the_gantts_board_marks
    assert labels == exp["labels"], w
E   AssertionError: 196
E   assert [] == ['▌▾ Portal A...Soporte Acme']
E     
E     Right contains 3 more items, first extra item: '▌▾ Portal Acme             ✓1'
E     Use -v to get more diff
__________________ test_AT_5633_the_present_view3_board_marks __________________
tests/test_lens_drawn_app.py:358: in test_AT_5633_the_present_view3_board_marks
    assert labels == exp["labels"], w
E   AssertionError: 196
E   assert ['⟦ ■ Portal ...      3 open'] == ['▌⟦ ■ Portal...      3 open']
E     
E     At index 0 diff: '⟦ ■ Portal Acme 4 open no due' != '▌⟦ ■ Portal Acme       4 open'
E     Use -v to get more diff
___________ test_AT_5634_the_lens_chip_in_the_head_row_and_key_line ____________
tests/test_lens_drawn_app.py:401: in test_AT_5634_the_lens_chip_in_the_head_row_and_key_line
    assert _board_lines(app)[0] == \
E   AssertionError: ('acme', 196)
E   assert ' # acme · 3 ...     11 tasks' == ' # acme  3 b...     11 tasks'
E     
E     Skipping 138 identical trailing characters in diff, use -v to show
E     -  # acme  3 boards · 3 projects  KANBAN · grouped         
E     ?                        ^^^^^^^
E     +  # acme · 3 boards · 3 p…  KANBAN · grouped              
E     ?         +               ^                           +++++
_______________________ test_AT_5635_r_presents_the_lens _______________________
tests/test_lens_drawn_app.py:455: in test_AT_5635_r_presents_the_lens
    assert labels == EXAMPLES["present_labels"]["118"]["labels"]
E   AssertionError: assert ['⟦ ■ Portal ...orte Acme  3'] == ['▌⟦ ■ Portal...porte Acme 3']
E     
E     At index 0 diff: '⟦ ■ Portal Acme   4' != '▌⟦ ■ Portal Acme  4'
E     Use -v to get more diff
_____________________ test_AT_5636_x_exports_the_lens_deck _____________________
tests/test_lens_drawn_app.py:492: in test_AT_5636_x_exports_the_lens_deck
    assert _slides(page) == EXAMPLES["deck"]["slides"]
E   AssertionError: assert [{'project': ...'Desarrollo'}] == [{'project': ... 'Operación'}]
E     
E     At index 1 diff: {'project': 'Contrato Acme', 'sub': 'Desarrollo · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged', 'board': 'Desarrollo'} != {'project': 'Contrato Acme', 'sub': 'Comercial · open 3 · done 0 · high 1 · 0 overdue · due no date · momentum: unaged', 'board': 'Comercial'}
E     Use -v to get more diff
______________________ test_AT_5638_hostile_and_wide_text ______________________
tests/test_lens_drawn_app.py:609: in test_AT_5638_hostile_and_wide_text
    assert band == hostile["band"]
E   assert '▐ Portal [bo...─────────────' == ' <script>&"x...─────────────'
E     
E     -  <script>&"x"  ▐ Portal [bold]Acme[/bold]\  1 open · ends Dec 22 · no due ────┼──────────────────────┼────────────────
E     ? ---------------
E     + ▐ Portal [bold]Acme[/bold]\  1 open · ends Dec 22 · no due ───────────────────┼──────────────────────┼────────────────
E     ?                                                            +++++++++++++++
___________________ test_AT_5639_key_delivery_and_marks_head ___________________
tests/test_lens_drawn_app.py:708: in test_AT_5639_key_delivery_and_marks_head
    assert first == EXAMPLES["marks_head"][str(w)], w
E   AssertionError: 196
E   assert '# Milestone ... · marks.json' == '% Milestone ... · marks.json'
E     
E     - % Milestone classes  · every board · marks.json
E     ? ^
E     + # Milestone classes  · every board · marks.json
E     ? ^
=========================== short test summary info ============================
FAILED tests/test_lens_drawn_app.py::test_AT_5631_the_kanban_band_of_a_lens
FAILED tests/test_lens_drawn_app.py::test_AT_5632_the_gantts_board_marks - As...
FAILED tests/test_lens_drawn_app.py::test_AT_5633_the_present_view3_board_marks
FAILED tests/test_lens_drawn_app.py::test_AT_5634_the_lens_chip_in_the_head_row_and_key_line
FAILED tests/test_lens_drawn_app.py::test_AT_5635_r_presents_the_lens - Asser...
FAILED tests/test_lens_drawn_app.py::test_AT_5636_x_exports_the_lens_deck - A...
FAILED tests/test_lens_drawn_app.py::test_AT_5638_hostile_and_wide_text - asser...
FAILED tests/test_lens_drawn_app.py::test_AT_5639_key_delivery_and_marks_head
8 failed, 3 passed in 9.29s
exited 1
```

Re-baselined node on base (expected RED under accepted ruling R-E3-3):

```
$ HOME=$(mktemp -d) ... pytest -q -p no:cacheprovider --tb=line tests/test_marks_manager.py::test_TC_2606_the_manager_lists_every_class_with_counts_and_the_key_row
FF                                                                       [100%]
E   AssertionError: assert ('% Milestone classes' in ' # Milestone classes  · every board · marks.json ...')
FAILED tests/test_marks_manager.py::test_TC_2606_the_manager_lists_every_class_with_counts_and_the_key_row[size0]
FAILED tests/test_marks_manager.py::test_TC_2606_the_manager_lists_every_class_with_counts_and_the_key_row[size1]
2 failed in 0.85s
```

## Open gaps (one line each)

- GREEN was not run in this base worktree (no incT4 implementation here): all 46 nodes collect cleanly on base and each fails individually; 27/35 layer0 and 8/11 app nodes are RED on base, while the remaining 8 layer0 + 3 app nodes pin already-shipped behaviour (no-lens goldens, keys, views 1/2 headers/span, deck scope, frame no-chip, empty-lens refusal, palette Present) and pass on base by design.
- E3-T4-8 (presentation curation on a lens: gate `space`/`a`/`shift+↑↓`/`K`/`J` on `origin(lens, item).own`, skip `save()` on copies, renumber only own projects) remains deferred: `01-requirements.md` carries no requirement/AT/TC id for it, so no test asserts it; implementation/conductor must add the requirement and graph node or defer it explicitly.
- E3-T4-9 ordering addendum is covered by `test_TC_6047_lane_overview_order_follows_present_order_with_ranks` (non-null `present_rank`; lanes/overview/cover follow `present_order(lens)`); E3-T4-11's plain-Board `origin` totality is covered by TC-6053 / AT-5637; graph-proto/graph-baseline alignment for `_band_rule`/`_hint`/`origin` was not edited (tester writes tests and the case file only).
- Pre-existing base failure observed outside this increment: `tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck` returns `deck_l0`'s hash (`16fc…`) where the MR-b golden expects `deck_app`'s (`0b94…`); it is not on incT4's re-baseline list, so TC-6054 verifies the golden file's SHA-256/counts (68/68), live band/rows/hints/deck_l0 and app band frames, but does not assert the live app deck against that recorded `deck_app` hash.
- No real home, clipboard, network or board outside each test's `tmp_path` was touched; every pytest invocation used `HOME=$(mktemp -d)`.
