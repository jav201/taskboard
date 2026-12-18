# E4 tester hand-back — incG3 (batch 2026-12-17-batch-03, US-5703)

Worktree: `/home/javierg/github/taskboard-wt/g3-test` (BASE: incG1 + incG2 merged, no incG3).
No git state changed; no product file touched; every python run with `HOME=$(mktemp -d)`.

## Files written

- `.dev-flow/2026-12-17-batch-03/incG3/02-test-cases-G3.md` — 159 case rows (every HLR/LLR alternative).
- `tests/stage_gantt_fixture.py` — the three-board fixture (Desarrollo / Comercial / Operación) in the
  product's stored shape, frozen TODAY, recorded clipboard, pilot and frame-reading helpers.
- `tests/test_stage_gantt_frame.py` — 24 tests (HLR-5721, -5722, -5723, -5728).
- `tests/test_stage_gantt_lower.py` — 22 tests (HLR-5724..-5727).
- `tests/test_stage_gantt_keys.py` — 20 tests (HLR-5729, LLR-5721.6/.7, LLR-5727.2/.7/.8/.9).
- No existing test changed.

## trace_check (run from the repository root)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md --tests tests --ids "US-5703" "HLR-572*" "LLR-572*" "AT-572*" "TC-638*" "TC-639*" "TC-640*" "TC-641*" "TC-648*" "TC-649*"
trace_check: 59 active requirements match --ids, checks run: CASE, TEST, 0 gap(s)
exit=0
```

## RED on base (all three test files; package `__file__` first)

66 failed, 0 passed. Every node fails on an assertion about the absent stage gantt, except
TC-6384's last check, which fails with `TypeError` on the absent `render_view(stage_sel=, stage_rows=)`
keywords (its byte-identity checks against the shipped `render_gantt` pass on base before it).

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c 'import taskboard; print(taskboard.__file__)'   (cwd: /home/javierg/github/taskboard-wt/g3-test, the BASE tree: incG1+incG2 merged, no incG3)
/home/javierg/github/taskboard-wt/g3-test/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider --tb=line -rf tests/test_stage_gantt_frame.py tests/test_stage_gantt_lower.py tests/test_stage_gantt_keys.py
FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF       [100%]
=================================== FAILURES ===================================
E   AssertionError: ('project', ' Desarrollo  ◆ GANTT (focused: Portal Acme)                                                                                                                                        nothing past due')
    assert '◆ GANTT · STAGES (focused: Portal Acme)' in ' Desarrollo  ◆ GANTT (focused: Portal Acme)                                                                                                                                        nothing past due'
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:53: AssertionError: ('project', ' Desarrollo  ◆ GANTT (focused: Portal Acme)                                                                                                                                        nothing past due')
E   AssertionError: ('project', '196x62', '◆ dates · Portal Acme          December 2026       17                            ┃January 2027               ◆                                 ┃February                                            ')
    assert 'December 202...             ' == 'November 202...            ┃'
      
      - November 2026                   ┃December                       17                            ┃January 2027               ◆                                 ┃
      + December 2026       17                            ┃January 2027               ◆                                 ┃February
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:83: AssertionError: ('project', '196x62', '◆ dates · Portal Acme          December 2026       17                            ┃January 2027               ◆                                 ┃February                                            ')
E   AssertionError: ('project', '196x62')
    assert ['▾ Portal Ac...  Jan 6', ...] == ['▾ Portal Ac...      ✓', ...]
      
      At index 0 diff: '▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends Jan 15 · on the due········┆·············┆·············┆·············┆··  Jan 15' != '▾ Portal Acme ▲1               ··──────────────────────────────────────────────────────────────╎●────────────────────────────────────────────────────────◆·····┆·············┆·············┆  Jan 15'
      Right contains 4 more items, first extra item: '  ○ Lanzamiento                ··┆·············┆·············┆·············┆·············┆·····╎·······┆·······...
      
      ...Full output truncated (2 lines hidden), use '-vv' to show
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:97: AssertionError: ('project', '196x62')
E   TypeError: render_view() got an unexpected keyword argument 'stage_sel'
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:151: TypeError: render_view() got an unexpected keyword argument 'stage_sel'
E   AssertionError: assert '<absent>' is None
     +  where '<absent>' = getattr(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}), 'stage_sel', '<absent>')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:186: AssertionError: assert '<absent>' is None
E   AssertionError: assert ['◆ dates · P...          22'] == ['           ...           1']
      
      At index 0 diff: '◆ dates · Portal Acme          December 2026       17                            ┃January 2027               ◆                                 ┃February' != '             today Thu Dec 17  November 2026                   ┃December                       17                            ┃January 2027               ◆                                 ┃'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:210: AssertionError: assert ['◆ dates · P...          22'] == ['           ...           1']
E   AssertionError: assert ('◆ GANTT · STAGES' in ' Desarrollo  ◆ GANTT                                                                                                                                                               nothing past due')
     +  where '◆ GANTT · STAGES' = ex('headers', 'board', 'title')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:226: AssertionError: assert ('◆ GANTT · STAGES' in ' Desarrollo  ◆ GANTT                                                                                                                                                               nothing past due')
E   AssertionError: no frame row holds '✓ Descubrimiento'
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:38: AssertionError: no frame row holds '✓ Descubrimiento'
E   AssertionError: no frame row holds '✓ Descubrimiento'
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:38: AssertionError: no frame row holds '✓ Descubrimiento'
E   AssertionError: no frame row holds '✓ Producción'
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:38: AssertionError: no frame row holds '✓ Producción'
E   AssertionError: no frame row holds '✓ Estrategia'
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:38: AssertionError: no frame row holds '✓ Estrategia'
E   AssertionError: no frame row holds '▲ Integración'
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:38: AssertionError: no frame row holds '▲ Integración'
E   AssertionError: ('project', '196x62')
    assert (None is not None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:378: AssertionError: ('project', '196x62')
E   assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:391: assert None is not None
E   assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:427: assert None is not None
E   AssertionError: no LOG rule
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:476: AssertionError: no LOG rule
E   assert (None is not None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:495: assert (None is not None)
E   AssertionError: ('project', '194x29')
    assert ['▾ Portal Ac...  Jan 6', ...] == ['▾ Portal Ac... Dec 22', ...]
      
      At index 0 diff: '▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends Jan 15 · on the due········┆·············┆·············┆·············┆  Jan 15' != '▾ Portal Acme ▲1               ··──────────────────────────────────────────────────────────────╎●────────────────────────────────────────────────────────◆·····┆·············┆············  Jan 15'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:511: AssertionError: ('project', '194x29')
E   AssertionError: 196x62
    assert (None is not None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:539: AssertionError: 196x62
E   assert False
     +  where False = any(<generator object test_TC_6418_LLR_5728_3_every_line_exactly_the_width.<locals>.<genexpr> at 0x7f3e0331f790>)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:573: assert False
E   AssertionError: ('project', '196x62', 0)
    assert 11 == 15
     +  where 11 = len(['▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends ...╌╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...])
     +  and   15 = len(['▾ Portal Acme ▲1               ··──────────────────────────────────────────────────────────────╎●───────────────────...·····┆·····╎·······┆·············┆·············┆·············┆·············┆·············┆·············┆       ✓', ...])
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:589: AssertionError: ('project', '196x62', 0)
E   AssertionError: ('80x24', 'Descubrimiento', ' 2▸')
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:623: AssertionError: ('80x24', 'Descubrimiento', ' 2▸')
E   AssertionError: no legend row
/home/javierg/github/taskboard-wt/g3-test/tests/stage_gantt_fixture.py:656: AssertionError: no legend row
E   AssertionError: assert ['▾ Portal Ac...  Jan 6', ...] == ['▾ Portal Ac...      ✓', ...]
      
      At index 0 diff: '▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends Jan 15 · on the due········┆·············┆·············┆·············┆··  Jan 15' != '▾ Portal Acme ▲1               ··──────────────────────────────────────────────────────────────╎●────────────────────────────────────────────────────────◆·····┆·············┆·············┆  Jan 15'
      Right contains 4 more items, first extra item: '  ○ Lanzamiento                ··┆·············┆·············┆·············┆·············┆·····╎·······┆·······...
      
      ...Full output truncated (2 lines hidden), use '-vv' to show
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_frame.py:664: AssertionError: assert ['▾ Portal Ac...  Jan 6', ...] == ['▾ Portal Ac...      ✓', ...]
E   assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:88: assert None is not None
E   assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:119: assert None is not None
E   AssertionError: ('196x62', [])
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:149: AssertionError: ('196x62', [])
E   AssertionError: 118x30
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:166: AssertionError: 118x30
E   AssertionError: 118x30
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:182: AssertionError: 118x30
E   AssertionError: 196x62
    assert None is not None
     +  where None = block_at([' Desarrollo  ◆ GANTT (focused: Portal Acme)                                                                         ...···┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆··  Dec 21', ...], [' ▲ El proveedor no entrega la API de pagos   Integración · Portal Acme     @maria    since Wed Dec 9 · 8d       NO F...   @luis     since Tue Dec 15 · 2d     next Fri Dec 18                  last Dec 16: Luis reinstala el servidor de QA'])
     +    where [' ▲ El proveedor no entrega la API de pagos   Integración · Portal Acme     @maria    since Wed Dec 9 · 8d       NO F...   @luis     since Tue Dec 15 · 2d     next Fri Dec 18                  last Dec 16: Luis reinstala el servidor de QA'] = ex('roadblocks', 'project', '196x62', 'rows')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:196: AssertionError: 196x62
E   assert (None is not None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:214: assert (None is not None)
E   AssertionError: 196x62
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:233: AssertionError: 196x62
E   assert (None is not None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:261: assert (None is not None)
E   AssertionError: assert [] == ['── THREAD ·...────────────']
      
      Right contains one more item: '── THREAD · «El proveedor no entrega la API de pagos» · Integración · Portal Acme ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:275: AssertionError: assert [] == ['── THREAD ·...────────────']
E   AssertionError: assert [] == ['   Wed Dec ...nce · 2 days']
      
      Right contains 4 more items, first extra item: '   Wed Dec 9   ▲ opened · owner María Torres <maria.torres@estudio.mx>'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:293: AssertionError: assert [] == ['   Wed Dec ...nce · 2 days']
E   AssertionError: []
    assert ([])
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:327: AssertionError: []
E   AssertionError: ('project', '194x29')
    assert None is not None
     +  where None = block_at([' Desarrollo  ◆ GANTT (focused: Portal Acme)                                                                         ...·····┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆  Dec 21', ...], [' ▲ El proveedor no entrega la API de pagos   Integración · Portal Acme     @maria    since Wed Dec 9 · 8d       NO F...   @luis     since Tue Dec 15 · 2d     next Fri Dec 18                  last Dec 16: Luis reinstala el servidor de QA'])
     +    where [' ▲ El proveedor no entrega la API de pagos   Integración · Portal Acme     @maria    since Wed Dec 9 · 8d       NO F...   @luis     since Tue Dec 15 · 2d     next Fri Dec 18                  last Dec 16: Luis reinstala el servidor de QA'] = ex('roadblocks', 'project', '194x29', 'rows')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:351: AssertionError: ('project', '194x29')
E   AssertionError: 0
    assert 0 == 13
     +  where 0 = len([])
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:372: AssertionError: 0
E   AssertionError: assert [] == ['── THREAD ·...z@pagosya.mx']
      
      Right contains 6 more items, first extra item: '── THREAD · «El proveedor no entrega la API de pagos» · Integración · Portal Acme ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:387: AssertionError: assert [] == ['── THREAD ·...z@pagosya.mx']
E   AssertionError: ('all', ['▌▾ Portal Acme             ✓4  ◂───────────────────╎●───────────────────────────────────────────────────────...╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...])
    assert ['Portal Acme...Soporte Acme'] == ['Portal Acme...Soporte Acme']
      
      At index 2 diff: 'Campaña Q4' != 'Soporte Acme'
      Left contains one more item: 'Soporte Acme'
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:410: AssertionError: ('all', ['▌▾ Portal Acme             ✓4  ◂───────────────────╎●───────────────────────────────────────────────────────...╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...])
E   assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:429: assert None is not None
E   AssertionError: assert False
     +  where False = <built-in method endswith of str object at 0x7f3e058048f0>('finished · read back')
     +    where <built-in method endswith of str object at 0x7f3e058048f0> = ' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                                                                                 nothing past due'.endswith
     +      where ' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                                                                                 nothing past due' = <built-in method rstrip of str object at 0x7f3e04032f50>()
     +        where <built-in method rstrip of str object at 0x7f3e04032f50> = ' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                                                                                 nothing past due '.rstrip
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:461: AssertionError: assert False
E   AssertionError: assert None is not None
     +  where None = block_at([' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                  ...···┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆··       ✓', ...], [' ✓ El estudio de video cambia de director    Producción · Campaña Q4       @carla    Oct 22 → Oct 27 · held 5d   1 f...Lanzamiento · Campaña Q4      @carla    Nov 12 → Nov 13 · held 1d   0 follow-ups    ✓ Anuncios corregidos y aprobados'])
     +    where [' ✓ El estudio de video cambia de director    Producción · Campaña Q4       @carla    Oct 22 → Oct 27 · held 5d   1 f...Lanzamiento · Campaña Q4      @carla    Nov 12 → Nov 13 · held 1d   0 follow-ups    ✓ Anuncios corregidos y aprobados'] = ex('retro', 'blocks')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:484: AssertionError: assert None is not None
E   AssertionError: assert ['▾ Portal Ac...····  Dec 22'] == ['▾ Portal Ac...···┆  Jan 15']
      
      At index 0 diff: '▾ Portal Acme                  ◂─●─╎─────────┤───────────────────────────────────────────────◆·ends Dec 22 · 18 wd spare·······┆·············┆·············┆·············┆·············┆····  Jan 15' != '▾ Portal Acme ▲1               ··──────────────────────────────────────────────────────────────╎●────────────────────────────────────────────────────────◆·····┆·············┆·············┆  Jan 15'
      Right contains 4 more items, first extra item: '  ✓ Diseño                     ··┆·············┆·············┣━━━━━━━━━━━━━━━━━━━━━━┫····┆·····╎·······┆·······...
      
      ...Full output truncated (2 lines hidden), use '-vv' to show
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:512: AssertionError: assert ['▾ Portal Ac...····  Dec 22'] == ['▾ Portal Ac...···┆  Jan 15']
E   AssertionError: assert ('   … +480 more' in [' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                  ...·┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆····       ✓', ...])
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:555: AssertionError: assert ('   … +480 more' in [' every board  3 boards · 4 projects  ◆ GANTT (focused: Campaña Q4)                                                  ...·┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆····       ✓', ...])
E   AssertionError: assert '✓ Campaña Q4 · Comercial · finished Nov 27 · F reads its log back' in [' every board  3 boards · 4 projects  ◆ GANTT                                                                        ...·····┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆  Dec 21', ...]
     +  where '✓ Campaña Q4 · Comercial · finished Nov 27 · F reads its log back' = _finished_line()
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_lower.py:581: AssertionError: assert '✓ Campaña Q4 · Comercial · finished Nov 27 · F reads its log back' in [' every board  3 boards · 4 projects  ◆ GANTT                                                                        ...·····┆·············┆·············┆·············┆·············┆·············┆·············┆·············┆  Dec 21', ...]
E   AssertionError: assert '<absent>' is None
     +  where '<absent>' = getattr(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}), 'stage_sel', '<absent>')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:80: AssertionError: assert '<absent>' is None
E   AssertionError: ['▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends ...╌╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...]
    assert []
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:118: AssertionError: ['▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends ...╌╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...]
E   AssertionError: assert (['▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends ...╌╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...] and '◆ GANTT · STAGES' in ' Desarrollo  ◆ GANTT                                                                                                                                                               nothing past due ')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:141: AssertionError: assert (['▾ Portal Acme              ✓4  ◂───────────────────╎●────────────────────────────────────────────────────────◆·ends ...╌╌╌╌╌╌╌╌○········┆·············┆·············┆·············┆·············┆·············┆·············┆··   Jan 6', ...] and '◆ GANTT · STAGES' in ' Desarrollo  ◆ GANTT                                                                                                                                                               nothing past due ')
E   AssertionError: assert ['p-portal', ...', 'p-ingest'] == ['p-portal', 'p-app', None]
      
      At index 2 diff: 'p-ingest' != None
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:176: AssertionError: assert ['p-portal', ...', 'p-ingest'] == ['p-portal', 'p-app', None]
E   AssertionError: assert None is not None
     +  where None = getattr(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}), 'stage_sel', None)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:194: AssertionError: assert None is not None
E   AssertionError: assert '<absent>' is None
     +  where '<absent>' = getattr(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}), 'stage_sel', '<absent>')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:220: AssertionError: assert '<absent>' is None
E   AssertionError: assert '<absent>' is None
     +  where '<absent>' = getattr(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}), 'stage_sel', '<absent>')
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:241: AssertionError: assert '<absent>' is None
E   AssertionError: TaskboardApp._stage_rows is None
/home/javierg/github/taskboard-wt/g3-test/tests/stage_gantt_fixture.py:694: AssertionError: TaskboardApp._stage_rows is None
E   assert False
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:316: assert False
E   AssertionError: TaskboardApp._stage_rows is None
/home/javierg/github/taskboard-wt/g3-test/tests/stage_gantt_fixture.py:694: AssertionError: TaskboardApp._stage_rows is None
E   AssertionError: TaskboardApp._stage_rows is None
/home/javierg/github/taskboard-wt/g3-test/tests/stage_gantt_fixture.py:694: AssertionError: TaskboardApp._stage_rows is None
E   AssertionError: assert [] == [('less_than_...t',), 'task')]
      
      Right contains 2 more items, first extra item: ('less_than_sign', '<', 'stage_move(-1)', 'Stage−', ('gantt',), 'task')
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:421: AssertionError: assert [] == [('less_than_...t',), 'task')]
E   AssertionError: stage_move(-1)
    assert 'stage_move(-1)' in {'legend': ['?'], 'layer_toggle': [';'], 'quit': ['q'], 'boards': ['B'], ...}
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:448: AssertionError: stage_move(-1)
E   assert False
     +  where False = any(<generator object test_TC_6413_LLR_5729_3_every_surface_paints_names_literally.<locals>.<genexpr> at 0x7f3e02f86340>)
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:518: assert False
E   AssertionError: no Lanzamiento stage row
    assert None is not None
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:562: AssertionError: no Lanzamiento stage row
E   AssertionError: TaskboardApp._stage_rows is None
/home/javierg/github/taskboard-wt/g3-test/tests/stage_gantt_fixture.py:694: AssertionError: TaskboardApp._stage_rows is None
E   assert False
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:670: assert False
E   AssertionError: less_than_sign
    assert ("This task's project has no stages.", 'warning', False) in []
     +  where [] = toasts(TaskboardApp(title='taskboard', classes={'-dark-mode'}, pseudo_classes={'focus', 'dark'}))
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:701: AssertionError: less_than_sign
E   assert False
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:727: assert False
E   AssertionError: assert ['<absent>', ...absent>', ...] == [('stage', 'p...vision'), ...]
      
      At index 0 diff: '<absent>' != ('stage', 'p-portal', 's1')
      Use -v to get more diff
/home/javierg/github/taskboard-wt/g3-test/tests/test_stage_gantt_keys.py:765: AssertionError: assert ['<absent>', ...absent>', ...] == [('stage', 'p...vision'), ...]
=========================== short test summary info ============================
FAILED tests/test_stage_gantt_frame.py::test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip
FAILED tests/test_stage_gantt_frame.py::test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today
FAILED tests/test_stage_gantt_frame.py::test_TC_6383_LLR_5721_3_project_stage_and_task_rows
FAILED tests/test_stage_gantt_frame.py::test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte
FAILED tests/test_stage_gantt_frame.py::test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh
FAILED tests/test_stage_gantt_frame.py::test_TC_6480_LLR_5721_5_ruler_and_goal_marks
FAILED tests/test_stage_gantt_frame.py::test_AT_5721_HLR_5721_the_stage_gantt_and_the_shipped_fallback
FAILED tests/test_stage_gantt_frame.py::test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones
FAILED tests/test_stage_gantt_frame.py::test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today
FAILED tests/test_stage_gantt_frame.py::test_TC_6387_LLR_5722_3_overrun_run_and_close_in_soon
FAILED tests/test_stage_gantt_frame.py::test_TC_6416_LLR_5722_3_no_overrun_when_closed_on_or_before_plan
FAILED tests/test_stage_gantt_frame.py::test_AT_5722_HLR_5722_stage_colour_and_overrun
FAILED tests/test_stage_gantt_frame.py::test_TC_6388_LLR_5723_1_log_rule_rows_and_lanes
FAILED tests/test_stage_gantt_frame.py::test_TC_6389_LLR_5723_2_closed_entry_marks_and_tones
FAILED tests/test_stage_gantt_frame.py::test_TC_6390_LLR_5723_3_open_roadblock_lanes
FAILED tests/test_stage_gantt_frame.py::test_TC_6391_LLR_5723_4_entries_outside_the_window
FAILED tests/test_stage_gantt_frame.py::test_AT_5723_HLR_5723_the_log_band - ...
FAILED tests/test_stage_gantt_frame.py::test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order
FAILED tests/test_stage_gantt_frame.py::test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend
FAILED tests/test_stage_gantt_frame.py::test_TC_6418_LLR_5728_3_every_line_exactly_the_width
FAILED tests/test_stage_gantt_frame.py::test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes
FAILED tests/test_stage_gantt_frame.py::test_TC_6488_LLR_5728_5_fold_marks - ...
FAILED tests/test_stage_gantt_frame.py::test_TC_6409_LLR_5728_6_overflow_keeps_every_row_and_scrolls
FAILED tests/test_stage_gantt_frame.py::test_AT_5728_HLR_5728_folds_and_frame_at_four_sizes
FAILED tests/test_stage_gantt_lower.py::test_TC_6392_LLR_5724_1_rule_order_and_none_open
FAILED tests/test_stage_gantt_lower.py::test_TC_6393_LLR_5724_2_wide_rows_follow_up_cell_and_last_note
FAILED tests/test_stage_gantt_lower.py::test_TC_6394_LLR_5724_3_ownerless_roadblock_sin_responsable
FAILED tests/test_stage_gantt_lower.py::test_TC_6395_LLR_5724_4_narrow_column_sets
FAILED tests/test_stage_gantt_lower.py::test_TC_6417_LLR_5724_4_narrow_rows_padded_and_ownerless_80
FAILED tests/test_stage_gantt_lower.py::test_AT_5724_HLR_5724_open_roadblocks
FAILED tests/test_stage_gantt_lower.py::test_TC_6396_LLR_5725_1_ahead_events_and_order
FAILED tests/test_stage_gantt_lower.py::test_TC_6397_LLR_5725_2_ahead_fit_and_empty
FAILED tests/test_stage_gantt_lower.py::test_AT_5725_HLR_5725_the_ahead_line
FAILED tests/test_stage_gantt_lower.py::test_TC_6398_LLR_5726_1_thread_pick_and_header
FAILED tests/test_stage_gantt_lower.py::test_TC_6399_LLR_5726_2_thread_fact_lines
FAILED tests/test_stage_gantt_lower.py::test_TC_6400_LLR_5726_3_stakeholder_lines
FAILED tests/test_stage_gantt_lower.py::test_TC_6482_LLR_5726_4_no_thread_below_45_rows
FAILED tests/test_stage_gantt_lower.py::test_TC_6483_LLR_5726_5_thread_keeps_the_8_latest_follow_ups
FAILED tests/test_stage_gantt_lower.py::test_AT_5726_HLR_5726_the_thread - As...
FAILED tests/test_stage_gantt_lower.py::test_TC_6401_LLR_5727_1_scope_from_the_view_state
FAILED tests/test_stage_gantt_lower.py::test_TC_6403_LLR_5727_3_finished_project_in_a_multi_project_scope
FAILED tests/test_stage_gantt_lower.py::test_TC_6404_LLR_5727_4_retro_head_rule_and_facts
FAILED tests/test_stage_gantt_lower.py::test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back
FAILED tests/test_stage_gantt_lower.py::test_TC_6406_LLR_5727_6_search_filters_only_task_rows
FAILED tests/test_stage_gantt_lower.py::test_TC_6487_LLR_5727_10_retro_caps
FAILED tests/test_stage_gantt_lower.py::test_AT_5727_HLR_5727_scope_and_finished_project
FAILED tests/test_stage_gantt_keys.py::test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode
FAILED tests/test_stage_gantt_keys.py::test_TC_6492_LLR_5721_7_no_stage_group_and_its_move
FAILED tests/test_stage_gantt_keys.py::test_TC_6493_LLR_5721_7_no_group_without_unstaged_tasks_or_stages
FAILED tests/test_stage_gantt_keys.py::test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off
FAILED tests/test_stage_gantt_keys.py::test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker
FAILED tests/test_stage_gantt_keys.py::test_TC_6485_LLR_5727_8_esc_clears_search_then_focus_then_the_lens
FAILED tests/test_stage_gantt_keys.py::test_TC_6486_LLR_5727_9_E_keeps_stage_sel_as_its_selection
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks
FAILED tests/test_stage_gantt_keys.py::test_TC_6411_LLR_5729_1_addendum_E3_G3_14_scroll_and_heal_repaint
FAILED tests/test_stage_gantt_keys.py::test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings
FAILED tests/test_stage_gantt_keys.py::test_TC_6419_LLR_5729_9_windows_delivery_and_palette_fallback
FAILED tests/test_stage_gantt_keys.py::test_TC_6413_LLR_5729_3_every_surface_paints_names_literally
FAILED tests/test_stage_gantt_keys.py::test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values
FAILED tests/test_stage_gantt_keys.py::test_TC_6420_LLR_5729_5_stage_moves_and_refusals
FAILED tests/test_stage_gantt_keys.py::test_TC_6489_LLR_5729_6_save_failure_rolls_the_move_back
FAILED tests/test_stage_gantt_keys.py::test_TC_6490_LLR_5729_7_refused_off_the_stage_mode
FAILED tests/test_stage_gantt_keys.py::test_TC_6491_LLR_5729_8_undo_restores_the_previous_stage
FAILED tests/test_stage_gantt_keys.py::test_AT_5729_HLR_5729_selection_keys_and_markup_safety
66 failed in 66.57s (0:01:06)
```

Law guards run on base with the new files present: `tests/test_hygiene.py tests/test_markup_census.py
tests/test_markup_sites.py` — 14 passed.

## Open gaps (one line each)

1. LLR-5729.2/4: the key re-baselines of slice unit 28 (`tests/test_quick_add.py` TC-6175 `len(KEYMAP) == 71`, `tests/test_colour_budget_app.py` `KEYBAR_BASE`, the incS1 key-bar snapshots) are NOT done by E4 — they depend on where the builder seats `<`/`>`; TC-6175 goes RED after the build until re-baselined.
2. LLR-5729.3/4: the `tests/test_markup_census.py` EXEMPT source key (slice unit 29) is the builder's; the census acceptance is covered only by that law guard.
3. Conflict LLR-5727.6: the threshold puts the first selectable row at index 6; `examples.json` `search.project.first_selectable_row` reads 2 — the test computes `stage_rows.project.196x62[0][0] + 2` (= 6).
4. Conflict LLR-5727.9 / AT-5727: `E` must open the strip on the lens targets (`lens_*`, `closed_retro`), but incG2's `action_entry_strip` refuses `E` in a lens (R-E3-7) — only `stage_sel` unchanged is asserted there.
5. Conflict LLR-5729.4: "an entry with `at` `nope` … the project chip still counts it" — I-G2-1's `project_entries` drops such an entry and views read I-G2-1 only; the chip count is not asserted (no mark, no raise are).
6. Examples: `roadblocks.*.80x24.rule` is 94 cells, wider than 80 (LLR-5728.3 demands exactly 80) — the rule is asserted only at 118+; at 80 only the width is.
7. E3-G3-15 still open (the `▌` mark on a FOCUSED lens project): `rows.retro.*` carry it, Definitions say no mark — TC-6410 accepts either form for the `retro` scope only.
8. LLR-5721.2/2: the window end (`hi`) is not visible in a frame; start and scale are pinned through the shipped ruler on the example axis.
9. LLR-5729.9/2: the Windows `KEY_EVENT` driver path cannot run on Linux; `XTermParser` and `_character_to_key` are asserted against the seat (Windows CI / manual checklist remain).
10. LLR-5721.4/6 and LLR-5729.1/4 are partial: the test writes the new stages / the resolution entry into the model in memory, not through incG1's editor or incG2's strip.
11. LLR-5721.6/1 partial: `↓`/`↑` off the stage mode are asserted to move and return, not against a recomputed `nav_model` order.
12. LLR-5728.1/4 partial: fold 2 with a selected stage is observed at 80×25 (where fold 2 is chosen), not inside the 80×24 fold computation.
13. Fixture inputs mirror the untracked `prototypes/stages/common.py` (not importable from the repo); the stored stage `state` (done/active/planned) is mapped from `stage_info.*.state`.
14. `MERGED_KEYMAP_LEN = 71` in TC-6412 is the law value pinned by `tests/test_quick_add.py` TC-6175, not recomputed.
15. GREEN not run: this worktree holds no implementation.
