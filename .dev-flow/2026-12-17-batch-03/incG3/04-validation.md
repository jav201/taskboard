# Validation — incG3, the gantt with stages and the log band, variant A (batch 2026-12-17-batch-03, US-5703)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 4 BLOCKER and 9 MAJOR, all applied in the design (R-E3-1):
  - the one selection `stage_sel` and `views.stage_gantt` returning the frame and its row map
    (R-E3-3);
  - a staged project's tasks with no stage drawn in a `no stage` group, and `>` from it
    (R-E3-5);
  - 58 requirements accepted (R-E3-7).
  2 MINOR to E4 addenda. At integration the requirement won over the examples where they
  disagreed (R-E4-3).
- E4: first mutant pass 56/59. The three survivors were killed by test strengthenings in the
  second fix round, with no product change:
  - **F-1 (LLR-5721.1).** The new TC-6381 node: a part whose count is 0 is left out.
  - **F-2 (LLR-5727.9).** TC-6486 spies on the selection the `E` strip receives.
  - **F-3 (LLR-5729.3).** TC-6413 checks every occurrence of the hostile literal.
- E5: 0 BLOCKER, 2 MAJOR, both done test first:
  - **R-E5-5.** The stage axis clamps `0001-01-01` and `9999-12-31` in stages and entries.
  - **R-E5-6.** `jump_to` and the other outside selectors set `stage_sel` to the task's row.

  3 MINOR go to the backlog. The shipped gantt's twin of R-E5-5 (a task's extreme date) is
  named for `05-batch-end.md`.

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `597412a` (incG1 + incG2 merged) + incG3 tests, worktree `g3-test` | 66 failed, 0 passed (each on the absent stage gantt; TC-6384's last check on the absent `render_view` keywords) | `evidence/e4-test-handback.md` |
| E4 implementation | `597412a` + `views.py`, `app.py`, `keymap.py`, worktree `g3-impl` | the harness: 344 checks held, 0 failed; 3 examples did not hold as written, where an example and a requirement disagree (ruled R-E4-3: the requirement wins) | `evidence/e4-impl-handback.md` |
| E4 GREEN, integrated with incG4 | `80e1b17` + integration fixes (worktree `g34-integ`; committed `ed42860`, merged `21bfde0`) | integrator: first run 47 failed, 1038 passed; final 6 failed, 1099 passed, 2 skipped (5 incG2 pilot premises, resolved by the conductor's follow-up; AT-4656, RED since an earlier batch); follow-up 180 passed; conductor re-run 655 passed | `evidence/e4-integration.md`, `evidence/e4-green-conductor.txt` |
| E4 mutants | scratch copies of `21bfde0` (`g3-mut`), 59 NCs | first pass 56/59 | `evidence/e4-incG3-mutants.txt`, `evidence/e4-incG3-mutant-causes.txt`, `evidence/e4-mutants-handback.md` |
| E5 review | commit `ec3249c` (the review file is not merged into this tree) | 0 BLOCKER, 2 MAJOR, 3 MINOR | read with `git show ec3249c` |
| E5 fixes | worktree `b7-fix`, branch `e5-batch07-fix` (HEAD `774e125` + fixes; committed `d83bcdd`, merged `576981d`) | R-E5-5: 7 RED (`OverflowError`) and 1 control on a copy of HEAD, then 8 passed; R-E5-6 (new LLR-5729.10): 3 RED, then 3 passed; touched set and law guards 487 passed | `../evidence/e5-fixes.md` |
| E5 second fix round (mutant rulings) | worktree `b7-mutfix`, branch `e5-batch07-mutfix` (base `59a4174`; committed `2e63241`, merged `85d68c4`), driver `evidence/e5-ruled-rerun.py` | ruled re-run 3/3 KILLED (LLR-5721.1, LLR-5727.9, LLR-5729.3), each cause checked; touched set and law guards 448 passed | `evidence/e4-incG3-mutants.txt` (section `ruled re-run`), `../evidence/e5-mutfixes.md` |
| captures | real app, `capture_batch7.py`, worktree `b7-val` at `85d68c4` | see below | ../evidence/captures/stage-gantt-*.png, no-stage-group-*.png, stage-move-forward-*.png, lens-stages-*.png (written at this batch end, not yet committed: named outside backticks so trace_check's EVID counts them once they are) |
| batch-end full suite | the batch tree | pending — one run at the batch end | — |

Mutant score: 59/59 (first pass 56/59).

### What the captures assert

- **stage-gantt** at 196×62, 194×29 and 80×24, on Portal Acme focused, with the selection on
  the roadblock «El proveedor no entrega la API de pagos»:
  - the head and, at 194 columns and wider, `▲1 blocked stage · 2 open roadblocks · 1 without
    follow-up`;
  - the four stages in plan order, the open stage with its tasks;
  - the Integración chip `▲` and every cell of its `┣━┫` bar in `over` rose (`#f43f5e`); the
    upcoming Lanzamiento is not rose;
  - the LOG band under the gantt on the same axis, with the two roadblock lanes;
  - OPEN ROADBLOCKS with `NO FOLLOW-UP · 2d` in reverse rose, the second roadblock's
    `next Fri Dec 18`, and the AHEAD line;
  - the THREAD of the selected roadblock at 62 rows, and none under 45 rows (LLR-5726.4).
- **no-stage-group**, on a copy of the fixture with `Pruebas de carga` in no stage: the
  `· no stage` group after Lanzamiento's tasks, holding the task.
- **stage-move-forward:** `>` puts the task in Descubrimiento, saves the board, and says
  `Pruebas de carga moved to Descubrimiento · u undo` on the status line; the group is gone.
  - At 196×62 the task row sits under Descubrimiento.
  - At 194×29 the done stages fold (fold 1), so the row shows `3▸` and the selection heals to
    the Descubrimiento stage row (LLR-5729.1).
  - **UX note for the owner, not a defect against the requirements:** the moved task is out of
    sight at 194×29. Only the status line says where it went.
- **lens-stages:** `#` → `acme` draws Portal Acme (Desarrollo) and Soporte Acme (Operación)
  with their stages, each marked `▌`. The head is `# acme  2 boards · 2 projects` with
  `▲2 blocked stages · 3 open roadblocks · 2 without follow-up`. OPEN ROADBLOCKS 3 holds the
  VPN roadblock `NO FOLLOW-UP · 3d`. App móvil and Campaña Q4 are not drawn. Captured at
  196×62 and 194×29.

## Not run

- **The full battery is pending.** Per the owner's rule, the segmented runs took only the
  touched suites and the law guards. ONE full battery runs on the batch tree and is recorded at
  the batch end.
- **Windows Terminal:** not run on this Linux host. The delivery of `<`/`>` and the palette
  fallback are covered by TC-6419. The real terminal is on the owner's manual checklist.

## Open for the batch end

- **AT-4656** (`test_present_milestone_row_at.py`, the `x` deck sha) has been RED since an
  earlier batch (`7b39eb8` … `597412a`). It goes to the backlog (`evidence/e4-integration.md`
  item 10).
- **F5, backlog (R-E4-3).** 500 open roadblocks in one project cost about 580 ms per frame.
- **From `../evidence/e5-fixes.md`:** incG3's graph does not carry LLR-5729.10. A re-lint is owed.
- **The E5 review file** (`ec3249c`) is not merged into this tree.

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md --base 5f49908 --src taskboard
SLICE  taskboard/report_deck.py changed since 5f49908 and no requirement file names it
SLICE  taskboard/report_html.py changed since 5f49908 and no requirement file names it
trace_check: 1 US, 60 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
```

The SLICE lines name incG4's files (`report_deck.py`, `report_html.py`). The run over the four
requirement files together:

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG1/01-requirements.md .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md .dev-flow/2026-12-17-batch-03/incG3/01-requirements.md .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 5f49908 --src taskboard
trace_check: 4 US, 249 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 0 gap(s)
```
