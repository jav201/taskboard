# Batch end — 2026-12-17-batch-03 (variant A, batch 7: project stages and the entry log)

**Status: built, reviewed and corrected on `feat/ux-a-batch7-stages` (`86eee1c`). The owner's
decision is pending.**
- The branch was opened at batch 6's head and re-based before E4 on the integrated batches 5+6
  (`5f49908`, on top of `integ/batch5-batch6` at `f4ef20b`). It carries batches 5, 6 and 7.
- **Merged at the batch end (conductor, `37cadac`):** the last three commits of `integ/batch5-batch6`
  (`ce1c5c5` batch 5+6 records, `b40a650` their R-BE-1/R-BE-2, `fdb3947`) and the four E5 review branches
  (`e5-incG1-rev`…`e5-incG4-rev`, whose earlier merge had used a wrong branch name). The touched suites on the
  merged tree: 369 passed (`evidence/batch-end-postmerge-suites.txt`); trace 0 gaps on 621
  (`evidence/batch-end-trace-check.txt`).

  `integ/batch5-batch6` must be merged into this branch before it is pushed. Then the push covers
  batches 5, 6 and 7. Not done here: it changes git state.
- One full battery, one trace_check and this review page cover the batch: `review.html`, built by
  `evidence/build_review.py`, export id `2026-12-17-batch-7`.

## Increments

| inc | what | E3 | E5 | mutants | validation |
|---|---|---|---|---|---|
| incG1 | Stages in the model: `Stage(id, name, start, end, state, closed)`, `Task.stage`, one total reader; the stage editor in the project form (`alt+n` adds, `alt+x` deletes, `n`/`x` in the list; name, start, end, state); the stage fields disabled with `alt+n adds a stage` while the list is empty; a deleted stage leaves its tasks in no stage; the people directory gains `email` (stored, shown, never sent) | 1 B, 7 M, 3 m | 0 B, 2 M (fixed test first), 5 m | 63/63 | `incG1/04-validation.md` |
| incG2 | The entry log on `E`: `[kind:] text [@owner] [+stakeholder] [next <day>] [<day>]` with cues and blanks; kinds `b`/`n`/`t`/`r` and the exact Spanish and English words; a roadblock with no owner accepted; follow-up and resolve on a selected roadblock; stakeholders from the directory; unknown names refused in place; a 1,000-entry cap; one undo | 2 B, 6 M, 13 m | 0 B, 1 M (fixed test first), 5 m (1 raised to a fix) | 45/45 | `incG2/04-validation.md` |
| incG3 | The stage gantt, variant A: stage rows with their tasks; a stage in rose while a roadblock is open; the LOG band on the same axis; OPEN ROADBLOCKS with `NO FOLLOW-UP · Nd`; AHEAD; THREAD at 45 rows or more; the `no stage` group; `<`/`>` move a task between stages; scope per project, lens or all; a board without stages draws the shipped gantt byte for byte | 4 B, 9 M, 2 m | 0 B, 2 M (fixed test first), 3 m | 59/59 | `incG3/04-validation.md` |
| incG4 | The "no follow-up" notice at start across every active board, read without writing; archived projects not counted; `e`/`E` in `R` show and hide the entries (shown by default); the `x` HTML follows; entries of hidden tasks left out | 2 B, 5 M, 7 m | 0 B, 0 M, 3 m (1 raised to a fix, 1 to a text amendment) | 45/45 | `incG4/04-validation.md` |

B = BLOCKER, M = MAJOR, m = MINOR. The E3 and E5 counts are the tables of `00-e3-rulings.md` and
`00-e5-rulings.md`.

Mutants: **212/212** after the ruled re-runs. Each first pass is kept in its transcript
(`inc*/evidence/e4-inc*-mutants.txt`).
- **incG1:** first pass 56/63. Two survivors were equivalent mutants (LLR-5704.6, LLR-5710.2),
  rebuilt and KILLED in the `ruled` section. The five real survivors (HLR-5702, HLR-5703,
  HLR-5705, HLR-5710, LLR-5701.3) were KILLED after TC-6507 and TC-6303 were strengthened and three
  HLR NC lines were retargeted (`incG1/evidence/e4-survivors.md`).
- **incG2:** first pass 43/45 (R-E4-1). HLR-5713, the one-strip guard, is KILLED by the new
  TC-6349. LLR-5711.3's mutant is EQUIVALENT (the reader's catch-all already returns `()`); its NC
  was rewritten to drop the catch-all, and that mutant is KILLED.
- **incG3:** first pass 56/59. Three test strengthenings, no product change: LLR-5721.1 (TC-6381),
  LLR-5727.9 (TC-6486), LLR-5729.3 (TC-6413).
- **incG4:** first pass 42/45. LLR-5733.5 (TC-6431) and LLR-5737.3 (TC-6446, re-anchored on F-4's
  fix) were strengthenings. LLR-5738.3 (TC-6450) was a product gap, fixed test first (F-3). The
  re-run was repeated on the final code after the TC-3104 correction.

## Rulings

E1 (`00-e1-rulings.md`), drafts G1 48, G2 45, G3 43, G4 44 requirements:
- **R-E1-1:** the people email moved to incG1 (`people.py` and the `@` form); incG2 owns the `E`
  row in `keymap.py`.
- **R-E1-2:** `<`/`>` move a task between stages, added to incG3.
- **R-E1-3:** `Stage.closed`; `task_stage(project, task)`; `Roadblock.entry`.
- **R-E1-4:** the drafts' other questions accepted as proposed (notice caps, entries shown by
  default, the LOG block in the presentation).

E3 (`00-e3-rulings.md`):
- **R-E3-1:** every BLOCKER and MAJOR accepted with the reviewer's fix; MINOR to E4 as addenda.
- **R-E3-2:** a task's stage is the `Task.stage` field; `extra["stage"]` is read only as a legacy
  value.
- **R-E3-3:** `TaskboardApp.stage_sel` is the one selection in the stage gantt.
- **R-E3-4:** the start notice reads other boards without writing anything.
- **R-E3-5:** the `no stage` group (LLR-5721.7).
- **R-E3-6:** incG1's TC-6341..6353 renumbered to TC-6501..6513.
- **R-E3-7:** incG3 grows to 58 requirements; incG4's dates are ISO strings; `E` on another
  board's row in a lens places nothing.

E4:
- **R-E4-1:** incG2's survivors (above), and the tool note that `trace_check` reads only the first
  id of a §9 amended-canon row.
- **R-E4-2:** incG4 at integration: the `e`/`E` row in `PRESENT_KEYS`; archived projects not
  counted; view 3's LOG block shortens first at small heights.
- **R-E4-3:** incG3 at integration: the requirement wins over the examples; F1 (an unreadable entry
  date is dropped); F2 (`E` refused in a lens); the law-guard re-baselines computed; F5 (500 open
  roadblocks, about 580 ms per frame) to the backlog.
- Integration runs: incG1 356 passed (conductor); incG2 680 passed (integrator), 258 passed
  (conductor re-run); incG3+incG4 1099 passed (integrator), 655 passed (conductor re-run).

E5 (`00-e5-rulings.md`; fixes in `evidence/e5-fixes.md`, RED then GREEN; touched set and law
guards 487 passed):
- **R-E5-1 (E5-G1-1):** LLR-5709.1 / HLR-5709 amended (the gantt draws the stage gantt for a staged
  board); TC-6338 and AT-5709 re-baselined.
- **R-E5-2 (E5-G1-2):** with an empty stage list the stage fields are disabled and show
  `alt+n adds a stage` (new LLR-5708.5).
- **R-E5-3 (E5-G2-1):** an entry is only appended, never replaces a stored log; at the 1,000 cap it
  is refused and nothing is written; `u` restores the exact prior value.
- **R-E5-4 (E5-G2-2, a MINOR raised):** kind words are exact. `Re: llamada` and `No: hay acuerdo`
  are notes.
- **R-E5-5 (E5-G3-1):** the stage gantt clamps every stored date; `0001-01-01` and `9999-12-31`
  never raise.
- **R-E5-6 (E5-G3-2):** `jump_to` and the other external selectors set `stage_sel` (new
  LLR-5729.10).
- **R-E5-7 (E5-G4-1, a MINOR raised):** a registry path that is not a regular file is named
  unreadable and never opened (new LLR-5733.6).
- **R-E5-8 (E5-G4-2):** LLR-5733.1's threshold amended: the notice's own read writes nothing.
- **R-E5-9:** the other MINORs go to the backlog below.

Second fix round (`evidence/e5-mutfixes.md`, touched set and law guards 448 passed):
- **F-3:** CR/LF/TAB project, stage and board names reach the deck, the notice and view 3's LOG
  rows flattened (LLR-5738.3, TC-6450).
- **F-4:** the entries of a task the presentation hides leave the LOG block and the `x` deck
  (LLR-4502.1).

## Models

- **Opus 5.5 (conductor):** ruled E1 to E5 and the batch end; re-ran the lints and the touched
  suites; committed the hand-backs; R-BE-3 to R-BE-8; built the review page and this record.
- **MiniMax-M4 (Hermes):** drafted the requirements (E1), applied the E1 corrections and drew the
  graphs (E2), and reviewed at E3. **It ran out of credit during E3.**
- **Claude subagents:** the E3 corrections, E4 implementation, tests and mutants, the E5 reviews and
  fixes, and the second fix round (the commits and `00-e5-rulings.md` say so).
- **The batch-end workers** (validation and captures, canon fold, E2 extraction, R-BE-1/R-BE-2):
  Claude subagents, per the conductor; their own records do not name the model. MiniMax was out of
  credit by then.

## Full suite

The owner's scope: segmented runs during the batch, one full battery at its end.

- `evidence/full-suite-batch7-first.txt`, on `85d68c4`, batches 5+6+7: **5636 passed, 9 failed,
  39 skipped** (0:41:34).
- **3 pre-existing:** TC-2409; `test_precommit_gate` (the git hook is unset locally); AT-4656, which
  fails on Linux only and has been RED since an earlier batch.
- **6 corrected** (next section): AT-5608 ×2 (R-BE-3), TC-5928 (R-BE-4), TC-206 (R-BE-5), TC-508
  (R-BE-6), TC-2604 (R-BE-7).
- **The full battery was not re-run after the corrections** (the owner's rule). CI runs it on push.
  The expected result is the three pre-existing failures.

## Corrective passes

`evidence/batch-end-fixes.md`. Each fix was RED before and GREEN after.

| id | from | test | side | fix |
|---|---|---|---|---|
| R-BE-1 | capture F-CAP-1 (incG1) | TC-6515 | product (layout) | the project form's Team and Linked dates rows keep their height with the stage editor (`.form-row { height: auto }`); new LLR-5704.8 |
| R-BE-2 | capture F-CAP-2 (incG4) | TC-6431 | product (width rule) + examples | the start notice is cut to the painted toast width, measured with `toast_content_width(app)`, never typed; LLR-5733.5 amended |
| R-BE-3 | battery | AT-5608 [118x30, 80x24] | test | the tags guard matches `tag` as a word, not inside `stage` |
| R-BE-4 | battery | TC-5928 | test | the same guard, the same fix |
| R-BE-5 | battery | TC-206 | product copy + test | the owner text is `no owner` at the five painted sites; the `E` placeholder is `b: vendor won't deliver the API @maria next fri`; the copy law exempts exactly `entries.KIND_WORDS` |
| R-BE-6 | battery | TC-508 | test | the 80-column kanban/gantt shed of `↓ ↑` (ruled at incG3's integration) is computed from `fit_bar`, `L` is painted |
| R-BE-7 | battery | TC-2604 | product + census | the stage gantt's three milestone sites (`_stage_axis`, `_stage_gantt_rows.task_row`, `_ahead_line`) take the glyph from the seat in the project hue; `◆ GANTT · STAGES` declared as a title glyph |
| R-BE-8 | follow-up to R-BE-5 | TC-6400 | product copy | the ownerless THREAD line reads `opened · no owner` |

Runs after the corrections (touched files and law guards only):
- after R-BE-1/R-BE-2: 230 passed, 2 failed. The 2 were AT-5608, pre-existing on `85d68c4`, which
  R-BE-3 then fixed (2 passed);
- after R-BE-4 to R-BE-7: 464 passed; R-BE-7's stage-gantt set 97 passed; after R-BE-8, 97 passed.

Open from the pass (owner or conductor):
- `no owner` is the conductor's choice of English copy; the form asks the owner.
- The 15-cell owner column (LLR-5724.3/.4) only existed to fit `sin responsable`. It is now
  vestigial; dropping it is a layout change.
- R-BE-7's residual conflict: the seat's class colour is not used at the three stage sites,
  because LLR-5721.5 and TC-6480 require the project hue.
- The copy law is blind to exactly the `KIND_WORDS` literals (`tarea` and the other Spanish words).
- `toast_content_width` reads Textual internals. TC-6431 compares it with the real paint at four
  sizes, so a Textual upgrade fails RED, never silently.

## E2 extraction

`evidence/batch-end-e2-extraction.md`: `marks=118 graph_nodes=126 calls=223 findings=200
parse_failures=0`. Its rulings are also numbered R-BE-1 to R-BE-6; they are the extraction's
classes, not the corrective passes above.
- 6 not a function, 2 container names, 117 pre-existing signatures, 74 notation, 1 layered info.
- **0 real drift.** The 9 E5-era behaviour deltas (E5-a to E5-i) each implement an amended or new
  requirement with a RED-first test. The graphs stay the E2 record.
- Record fix proposed: the stale "no task in no stage" phrase in `incG3/graph-proto-G3.cw.md:77`.

## Canon fold

`evidence/batch-end-canon-report.md`:
- **215 rows added:** 64 incG1, 45 incG2, 60 incG3, 46 incG4. incG3's own counts section said 59;
  it defines 60 (LLR-5721.7 and LLR-5729.10), and all 60 were folded.
- **69 rows amended:** 11 incG1, 15 incG2, 18 incG3, 25 incG4 (incG2's count includes
  LLR-4505.2, the 80-column shed).
- **0 superseded.**
- **Batch-end sync (`86eee1c`):** LLR-5704.8 added (R-BE-1); 8 rows rewritten to `no owner`
  (HLR-5715, LLR-5715.1, LLR-5717.5, LLR-5719.2, HLR-5724, LLR-5724.3, LLR-5732.2, LLR-5735.3);
  LLR-2604.2 names the stage gantt's three milestone sites and the `◆ GANTT · STAGES` exclusion.
  `REQUIREMENTS.md` holds no `sin responsable`.
- **Not synced:** LLR-5721.5, which `batch-end-fixes.md` listed as needing "the goal marked with
  the seat's glyph". The canon and `incG3/01-requirements.md` still read `◆`. For an unclassed open
  goal the seat gives `◆`, so every fixture agrees; a classed or reached goal now draws its class
  shape. Backlog.

## trace_check

`evidence/batch-end-trace-check.txt`, on `86eee1c` (run for this record; the conductor's commit
message gives the same count). The three batches were checked together with
`--base 3e5cfa0 --src taskboard --fixes <batch 6's and batch 7's batch-end-fixes.md> --canon REQUIREMENTS.md`:

```
trace_check: 11 US, 620 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 0 gap(s)
```

After `integ/batch5-batch6` is merged, LLR-5652.4 (its R-BE-2) joins the set; re-run then.

## Windows

- **CI baseline:** `../2026-12-17-batch-01/evidence/ci-windows-baseline.md`, `main` before
  batches 5 and 6: ubuntu 4 failed, 4901 passed, 39 skipped; windows 2 failed (AT-2601 ×2), 4908
  passed, 34 skipped.
- **This branch has not run on CI.** It is not pushed.
- Key delivery was checked through Textual's Windows driver path in the pilot tests (`alt+n`/
  `alt+x` TC-6335, a pasted CRLF line TC-6352, `<`/`>` TC-6419, `e`/`E` in `R` TC-6454). That is
  not runtime evidence on Windows Terminal; the owner's checklist is.
- E5-G3-3: the `keymap.py` comment and the requirements say `<`/`>` are Shift+`,`/Shift+`.` on a
  latam layout. On the Spanish and Latin American layouts they sit on the ISO key left of `Z`.
  Delivery is unaffected (the console reports the character); the checklist states the key.
- **The checklist** is on `review.html`, 11 steps: stages in the form, the stage gantt, `<`/`>`,
  `b:` / `n:` / `r:` on `E`, `R` with `e` and `x`, the start notice, a multi-line paste into `E`.

## What the owner must know

- **«sin responsable» is painted as `no owner`** (R-BE-5): the UI is English by the copy law. His
  Spanish kind words (`bloqueo:`, `nota:`, `tarea:`, `resuelto:`) are still accepted. The form
  asks whether `no owner` is right.
- **Only the exact kind words count** (R-E5-4): `Re: llamada` is a note and does not resolve.
- **In a lens, `E` is refused**, and `d`, `w`, `W`, `<`, `>` are refused on another board's rows.
- **At 80 columns the key bar sheds `↓ ↑`** for the new `E` (`+2`). At 118 the gantt's "more"
  layer sends `C`, `W` and `m` to `+N`. At 194/196 every key shows, but `4 Kanban  5 Focus` shrink
  to `4  5` (E5-G2-5, E5-G3-4).
- **500 open roadblocks in one project cost about 580 ms per frame** (the fixture: about 16 ms).
- **MiniMax ran out of credit;** Claude subagents did the work from the E3 corrections on.
- **Batches 5 and 6's page still waits for his decisions** (the status-line row, `Week+`/`Week−`,
  the lanes order). This branch lacks the last three `integ/batch5-batch6` commits (above); merge
  them before the push.
- **The `x` HTML carries the log by default** (his ruling: entries shown). Before sharing it with a
  client, `e` then `x` (E5-G4-3).
- **Seen in a capture while building the page, not tested:** after Enter closes the `E` line, its
  three rows stay blank above the clock (`evidence/captures/entry-logged-194x29.png`). It looks like
  the batch-6 strip defect fixed by `b40a650`, now merged (the capture predates the merge).
- **The captures predate every batch-end correction** (`431ce11`). The stage-editor frames show
  R-BE-1's squashed rows; the start-notice frames show R-BE-2's wrapped lines and «sin
  responsable»; `entry-cues` shows the old Spanish placeholder. The page's captions say so.
  R-BE-1/R-BE-2 re-ran the capture script to `/tmp` (no `FINDING` line); the committed PNGs were not
  re-taken.
- **The public repo:** the `.dev-flow` records carry `/home/javierg/…` paths, like the earlier
  batches.

## Records not in this branch

- The four E5 review files are merged (`inc*/e5-review.md`).
- `evidence/batch-end-trace-check.txt` and `evidence/build_review.py` were written for this record.

## Backlog

MINOR findings from the E5 reviews, per R-E5-9 (the E3 MINORs went to E4 as addenda, R-E3-1):
- **E5-G1-3:** the loader keeps any `parse_iso` stage date, but the editor re-reads stored dates
  through `read_date_word` (±20 years); a project holding such a stage cannot be saved, not even
  renamed.
- **E5-G1-4:** the stage editor opens below the fold at 118×30, 80×24 and 194×29; its keys on the
  label are not visible on open.
- **E5-G1-5:** `Directory.edit(..., email="")` would erase a stored email for a three-argument
  caller (latent; the only caller passes it).
- **E5-G1-6:** a multi-line paste into a stage field or the email keeps only its first line
  (Textual `Input`'s rule), unlike the strip's CR/LF → space.
- **E5-G1-7:** incG1's graph does not name `stage_add_in_list` / `stage_delete_in_list` and their
  `SkipAction`.
- **E5-G2-3:** `t:` with a past trailing date creates a task due before its start, and the echo
  drops the year.
- **E5-G2-4:** with a selected task that has no stage, `E` says `select a stage, a task or a
  roadblock first`, which the operator cannot act on outside the stage gantt.
- **E5-G2-5:** the new primary `E` sheds keys from the key bar (on the review page).
- **E5-G2-6:** a failed undo of an entry is titled `When`, not `Entry`.
- **E5-G3-3:** the `<`/`>` physical-key record names Shift+`,`/Shift+`.` (see Windows).
- **E5-G3-4:** the gantt key bar shows fewer keys at 118 (on the review page).
- **E5-G3-5:** TC-6413's `head` surface and TC-6489's one-warning check assert less than their case
  rows claim; the product is correct on both.
- **E5-G4-2 (remainder):** a start through the home can still write the shipped `peek_board`'s
  `.corrupt` backup beside a board that is already corrupt (R-E3-4, pre-existing); its FIFO twin in
  `peek_board` too.
- **E5-G4-3:** the `x` deck carries the log by default (the owner's ruling; disclosure risk raised).

From the rulings, the validations and the corrective passes:
- **R-E5-5's twin:** the shipped gantt's extreme stored task date (the same `OverflowError` class).
- **F5 (R-E4-3):** 500 open roadblocks in one project, about 580 ms per frame.
- **AT-4656** (the `x` deck sha), RED since an earlier batch.
- **Graph re-lints owed:** incG1 (LLR-5704.8, LLR-5708.5), incG2 (`commit_hostile.over_max`, removed
  by R-E5-3), incG3 (LLR-5729.10, the `no stage` phrase), incG4 (LLR-5733.6, amended LLR-5733.5).
- **LLR-5721.5 not synced** to the seat's glyph (Canon fold).
- **`02-test-cases-G1.md`:** rows LLR-5701.3/1–6 do not list TC-6303's new inputs.
- **incG4's mutant anchors** `IN_ORDER`, `DATA_ROWS`, `EXPORT_SCOPE` moved with F-4; LLR-5736.2's
  mutant calls the old `_entries_in_order(p)`. Re-anchor before any full re-run.
- **Needs a ruling:** view 3's project header (and probably view 1/2's title) paints a raw project
  name, so a TAB/LF name splits the row (`evidence/e5-mutfixes.md`).
- **Needs confirmation:** the deck takes `flat` through `report_html` (TC-3104).
- **`incG4/examples/compute_examples.py`** stops at its hint-rows section (`THRESHOLDS` of
  `tests/test_present_narrow.py` no longer parses); pre-existing.
- **The four `04-validation.md` files** still call F-CAP-1 and F-CAP-2 open; R-BE-1 and R-BE-2 fixed
  them.
- **The 15-cell owner column** is vestigial with `no owner` (above).
- **R-E1-2:** a stage select in the task editor.
- **The blank rows after the `E` line closes** (above), to re-check after the merge.

## Owner decision

**Pending.** `review.html`, export id `2026-12-17-batch-7`. The form exports one text block and one
JSON line with `round` and `batch`. It asks for:
- incG1 to incG4, each «Aprobado / Objeción (notas)»;
- `no owner` in English: «de acuerdo / prefiero otro texto (notas)»;
- the Windows checklist: «funcionó / algo falló (notas) / aún no»;
- the push: «push de la rama del lote 7 (incluye 5 y 6) y merge a main / solo push de la rama
  (pruebo en Windows antes) / todavía no». The page notes that `integ/batch5-batch6` must be merged
  first;
- notes.

Every radio starts at «sin decidir». No push has been made.


## Owner decision (2026-12-18, `evidence/owner-verdict.json`, exported from `review.html`)

- **incG1, incG2, incG3: approved.**
- **incG4: objection.** The owner, verbatim: «sobre los avisos pueden acumularse muy rápido y la
  dimensión del recuadro es amplia... debe haber otra manera de avisar sin quitar el espacio en la
  aplicación y de consulta rápida pues se desvanecen.»
  - The start notice as a toast is to be replaced: no space taken, quick to consult, and it does
    not fade.
  - This is a follow-up increment, proposed to the owner.
  - The presentation part of incG4 (`e`/`E` in `R`, the `x` deck) is not objected to.
- **`no owner` in English: agreed.**
- **Windows test: not yet.** Verbatim: «para mí sería conveniente probar hasta finalizar». The
  manual checklists of batches 4–7 run once, at the end.
- **Push: push the batch-7 branch (it carries batches 5 and 6) and merge to main.**
- The batch 5+6 page was not exported. Its open items (the status line's reserved row, the
  `Week±` labels, the Lanes ordering) stay as built until the owner rules on them.
