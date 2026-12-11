All checks complete. Here is the review.

## Findings

| id | tag | severity | finding | evidence | proposed fix |
|---|---|---|---|---|---|
| E5-B1-1 | design-gap | MINOR | The requirement and graph name `kg_board` TODAY as 2026-10-20, but the committed fixture is `kg_board.TODAY == 2026-09-30`. The shed decisions are genuinely today-invariant (verified below), so no product defect — but the fixture reference in the docs is stale. | `01-requirements.md:42`; `graph-proto-B1.cw.md:7`; `tests/kg_board.py` (`TODAY = 2026-09-30`) | Update both docs to the committed TODAY (or state the fixture's actual value). The test-cases doc already flags it (`02-test-cases-B1.md:93-97`). |
| E5-B1-2 | design-gap | MINOR | `02-test-cases-B1.md:89-91` claims "each test fails on the base", but the committed RED run shows 6/14 pass on base (TC-5203, TC-5204×3, TC-5212, TC-5214). Those four are regression guards that legitimately pass on base — the blanket claim is false. | `02-test-cases-B1.md:89-91` vs `evidence/e4-incB1-red.txt` ("8 failed, 6 passed") | Reword: only the shed/due tests go RED on base; the width/place/late-due/spare-over guards pass because base already satisfies them. |
| E5-B1-3 | impl | MINOR | `_chainmap_band_rule` wraps the `finish` string unescaped — `c(finish, "mut")` — while the project name is `escape(pr.name)`. Safe today because `plan_finish_text` is date-only (no user text, verified), but it is the one fact in the chain-map row not escaped. | `views.py:6613` vs `views.py:6609`; `c()` docstring "already-escaped" at `views.py:76-79` | `c(escape(finish), "mut")` for symmetry. Defense-in-depth only; no current injection path. |
| E5-B1-4 | design-gap | MINOR | The `?` legend's `carries a ◆` seat recomputes `kanban_plan` without `collapsed` (and without `sort`, which is harmless — band order is project order, verified). The collapse toggle shortens band rows and changes the folded set, so under collapse the legend explains `◆` for a different set than the screen draws (a drawn ◆ can go unexplained). Pre-existing — `legend_entries` is untouched by incB1 — but the requirement §6 "the legend reads the same seat, so it follows with no change" is only sound at collapsed=False. | `views.py:9325-9334` (legend seat) vs `app.py:4181` (renderer gets `kanban_collapsed`) and `app.py:3021-3023` (legend does not); repro below | Thread `collapsed` through `legend_entries`/`HelpModal`, or gate the `◆` entry on the same collapse flag. Out of incB1's changed slice. |

## Runs

1. Shed decision, all branches (direct `band_rule_facts` probe, venv python):

```
NO-PROJECT  Inbox            diamond False  ['▐ ', 'Inbox', '  1 open']
NO-FINISH   (undated task)   diamond False  ['▐ ', 'NoFin', '  1 open', ' · project due +12d']
FINISH-NO-DUE Refresh        diamond False  ['▐ ', 'Refresh', '  1 open', ' · ends Jan 10 · no due']
Retail RAG  today 2026-10-20 diamond True   [..., ' · ends Nov 1 · on the due', ' ── ', '◆ ', 'Nov 1', ' Pilot sign-off', ' · in 12d']   (no project due)
Retail RAG  today 2026-11-04 diamond True   [..., ' · ends Nov 1 · on the due', ' · project 3d late', ' ── ', '◆ ', ...]                   (late due kept)
DUE-TODAY   copy             diamond True   [' · ends Oct 20 · on the due', ...]  (no 'due today')
narrow w=40/30/24            diamond False  [..., ' · project due +12d']  (ends shed, run shed, due kept)
NO-MILESTONES                diamond False  [' · ends Jan 5 · 15d spare', ' · project due +12d']  (both kept)
```

2. Width invariant (three fixtures × 80/118/196 × both views, every band line):

```
width invariant all band lines == w: True
```

3. Markup safety (hostile name/title reaching the screen literally):

```
KANBAN band plain:  ▐ Evil[bold red]Name  1 open · project due +12d ── ◆ Jan 5 Bad [green]title[/] and [link=https://x] · 3d late ────────
name literal present: True      width ok: True
CHAINMAP band plain: ─▌Evil[bold red]Chain  ends Jan 5 · 15d spare · 0 linked · 1 open not linked ───── dates ...
name literal present: True      width ok: True
```

4. Legend `carries a ◆` reads the drawn run, and perf:

```
w=196 legend_has_diamond=True band_diamond=True
w=80  legend_has_diamond=True band_diamond=True
w=40  legend_has_diamond=True band_diamond=True
200 kanban renders of main fixture: 0.455s (2.28 ms/render)
```

The "laid twice" is bounded: `band_rule_facts` runs `_band_facts`+`band_milestone_facts` at most twice (bare and finish candidate), and the legend re-runs it once more per drawn band — a constant factor over the base, ~2.3 ms/render on the fixture.

5. Today-invariance of the `kg_board` shed decision (fixture 2026-09-30 vs stated 2026-10-20):

```
w=118 today=2026-09-30   Mobile App ends=False (only), all others ends=True
w=118 today=2026-10-20   Mobile App ends=False (only), all others ends=True
w=80  today=2026-09-30   Website/API/DataWarehouse/OpsSecurity ends=False; Mobile App ends=False, openNL=False
w=80  today=2026-10-20   identical shed pattern
```

6. Collapse-vs-legend seat mismatch (finding E5-B1-4), repro:

```
w=196 collapsed=False band_rows=[4,3,3,3,3] keep=[0,1,2,3]   (Taxes 2026 folded off)
w=196 collapsed=True  band_rows=[3,3,3,3,3] keep=[0,1,2,3,4] (Taxes 2026 drawn; legend still computes collapsed=False)
```

7. Test suite, affected files (venv python, this snapshot):

```
tests/test_band_shed.py                                   14 passed
tests/test_project_finish.py::test_AT_5013_the_bands_through_keys   2 passed
tests/test_kanban_milestones.py -k AT_603                 1 passed
tests/test_chainmap.py -k "TC_801 or TC_802"              2 passed
```

## Full/partial re-check

All 14 rows in `02-test-cases-B1.md` are marked `full`, and every one is consistent with the doc's own definition ("the product itself paints … the real renderers, the `band_rule_facts` seat, or the app through keys"). TC-5211/TC-5212 assert on the `band_rule_facts` seat at width 196 (where `_band_rule` clips nothing, so seat == screen); the screen path for the same facts is independently covered by AT-5101/AT-5102 through keys. No mark changes needed. The only caveat: TC-801/TC-802 and `band_shed_base_frames.json` are golden frames — TC-801/802 were regenerated from the product (self-referential), so they cannot independently catch a shed-decision regression; the independent guards are TC-5201/5202/5211-5214 and TC-5204 (rule-derived) plus TC-5205/AT-5102 (base frames generated on `cb239a1`).

## verdict: 0 BLOCKER, 0 MAJOR, 4 MINOR

## checks not run

- Full repository test suite (the E4 green evidence reports 1596 passed / 3 skipped in ~260s; I ran only the four affected files, 19 tests total).
- The mutation harness `evidence/mutant_runner.py` — I reviewed the committed transcript (all 9 negative-control mutants KILLED) but did not re-execute it.
- An actual `git diff cb239a1..65119af` — no `.git` in the snapshot; I read the changed functions directly as instructed, and therefore could not confirm the "legend unchanged on base" claim or the base-frame generation commit via git history.
- Live `?`-modal under the collapse toggle (the E5-B1-4 repro is structural — the seat's drawn-set is proven to differ — not a full Textual key-press walk of the help modal).
