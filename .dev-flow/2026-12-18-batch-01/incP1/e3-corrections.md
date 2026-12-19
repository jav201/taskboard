# E3 corrections — incP1, the Plan engine (batch 2026-12-18-batch-01)

Corrector: E3 (Claude, Opus 5.5), one pass of targeted edits, no rewrite. Inputs:
`00-e1-rulings.md`, `00-e3-rulings.md` (binding; the conductor's R-E3-B8-n override the reviewer
where they differ), `interfaces.md` (I-P1-7 pinned by the conductor at `ca0485d`, as applied
here), `incP1/e3-review.md` (0 BLOCKER, 5 MAJOR, 10 MINOR), the increment's records, P2's
alt-key requirements (`incP2/01-requirements.md` LLR-5845.2–.5, read only) and the shipped code
(`taskboard/models.py`, `dates.py`, `boards.py`). Nothing outside `incP1/` was written, and no
git command changed state.

**Outcome:** 15 of 15 findings ruled and applied. Every MAJOR is visible in the requirements diff
and in the graph diff. Every MINOR was fixed in place, except two that also leave work for later:
E3-P1-12 (a line on the batch-end review page) and E3-P1-15 (seam items, routed to § For P2/P3).
There are now **81 requirements** (10 HLR + 71 LLR, was 76). LLR-5820.12, LLR-5820.13,
LLR-5820.14, LLR-5822.6 and LLR-5825.6 are new, with TC-6766..TC-6770. Every other correction
was folded into an existing requirement. The lint gives `not read=0`. The trace shows only TEST
(79) and EVID (1) gaps.

**Size.** 81 is one over the ~80 bound, as P0's 81 was (ruled, no split). If the conductor wants
a split, it is the `models.py` group: HLR-5828 with LLR-5828.1–.5 (6 requirements, slice rows
9–11). Its one link to `plan.py` is that `plan_records`' stage dicts carry `solo` through the
amended loader. P1 would keep 75.

**Note on the commit.** The conductor's commit `ca0485d` (10:05) took in this increment's
`01-requirements.md`, `compute_examples.py` and `examples.json` while this pass was running. The
files on disk now equal that commit for those three. `graph-P1.cw.md`, `02-test-cases-P1.md`,
`e1-notes.md`, this file and `evidence/` are still uncommitted.

## Rulings applied, per finding

### MAJOR

| finding | ruling applied | where |
|---|---|---|
| **E3-P1-1** the `~` escape (R-OWN-8-1) is missing from the grammar | **R-OWN-8-1, the reviewer's definition.** The *size slot* is the last word after the marks when it is a size word or exactly `~`. With `~` the step has no typed size; the `~` leaves the name, and the word before it stays in the name, whatever it is. `~<digit>…` (`QA ~5`) and `Fase 2~` are size attempts, refused. `~` and `! ~` read `A stage needs a name.` The problem order reads the slot where the size word was. Both size refusals name the way out: `Not a size — use 3, 3d or 2w; to keep a number in the name, end the line with ~ or a size.` and `A size takes 1 to 260 working days; to keep a number in the name, end the line with ~ or a size.` The conductor did not word the hint, so the reviewer's wording is used. | Requirements: § Definitions (*Size word*/*size attempt*, new *Estimate mark*, *Size slot*, *Name*, *Problem messages*); HLR-5820 statement and traceability; LLR-5820.3 (+`Fase 2 5d`, 12/12); new **LLR-5820.12** (TC-6766); LLR-5821.1 (+`~`, `! ~`, 6/6); LLR-5821.3 (new copy, +`QA ~5`, `Fase 2~`, 9/9); LLR-5821.4 (new copy, +`Lanzamiento 2027`, 9/9); LLR-5821.14 (the order); AT-5820. Graph: `read_plan` func, req and examples; new `_stage_parts`; the messages entity. Examples: `grammar.estimate` (11 rows), `messages.not_size`, `messages.size_range`. Cases: LLR-5820.3/3, LLR-5820.12/1, LLR-5821.1/1, .3/1, .4/1. `e1-notes.md` R-E1-P1-3 and Q1 (closed). |
| **E3-P1-2** `plan_records` returns `Stage` objects against I-P1-6, and they are lost on save | **I-P1-6 as ruled.** Each stage is the stored dict `normalise_stage_entry` returns, built through it: keys `id`, `name`, `start`, `end`, `state`, `closed`, then `"solo": true` only for a solo step. LLR-5827.4 now reads `normalise_stage_entry(rec) == rec` under the loader as amended by LLR-5828.2. HLR-5827's NC and LLR-5827.1's NC are now "return `models.Stage` values → dropped on save". | Requirements: § Definitions (*Records*); HLR-5827 (statement, traceability, NC); LLR-5827.1 (statement, `stage_keys`, `all_dicts`, NC); LLR-5827.4; AT-5827; slice row 8. Graph: `plan_records` `out: tuple[list[dict], list[Task]]`, func, examples; edge `plan_records ──▶ Stage` replaced by `──▶ normalise_stage_entry`, `──▶ _new_id`, `──▶ Task`. Examples: `records.stages` (dicts), `records.stage_keys`, `records.all_dicts`, `records.loader_unchanged`, `records.shipped_loader_unchanged` (false: the base RED). Cases: LLR-5827.1/1, LLR-5827.4/1. `e1-notes.md` R-E1-P1-10, I-P1-6. |
| **E3-P1-3** the engine raises `OverflowError` on stored dates at the edge of the date range | **R-E3-B8-7** (canon LLR-5729.4). Two rules, one per function, as the reviewer proposed. (1) `finished_stages` does not learn from a stage whose stored start, end or closed day is an *edge day* (`0001-01-01`, `9999-12-31`). With those left out, no count ever steps past `date.max` or before `date.min`; stages one day inside the edge are counted (4 each). (2) `busy_solo` gives no interval for a solo stage whose start or end lies more than `dates.LIMIT_DAYS` (7,320) days from TODAY; this range covers the edge days. Every slot, and so every plan, stays within about 20 + 33 years of TODAY, so `schedule` cannot pass `date.max`. HLR-5829 states "never raising". | Requirements: § Definitions (*Edge day*, *Within reach*); § 1 Scope; HLR-5822 (statement, traceability); new **LLR-5822.6** (TC-6769); HLR-5825 traceability; LLR-5825.5 ("within reach"); new **LLR-5825.6** (TC-6770); HLR-5829 (statement, traceability); AT-5822, AT-5825; slice rows 1, 4, 6 and the count note (the `start − 1 day` formula is safe only after LLR-5822.6 and LLR-5825.6). Graph: `finished_stages` and `busy_solo` func, req and examples. Examples: `finished.edge_dates_input`, `finished.edge` (w10–w14), `busy_solo.edge` (y9–y12), `busy_solo.reach`, `busy_solo.edge_only`. Cases: LLR-5822.6/1–2, LLR-5825.6/1–2. |
| **E3-P1-4** the bound cases miss the worst case; the fit search is unbounded | **R-E3-B8-6.** Both searches are a bisection over a *search window* of at most 520 working days. The fit search runs from the latest start that ignores the slots down to the first day. When no day of its window fits, the plan is laid from the first day, which fits; `performance.schedule_fit` shows it, with a slot in 2042. The late search runs down from the earlier of that start and the working day before the first day; `None` when no day of the window fits. The thresholds are from the ruling: 0.05 s for 32 `size_of` calls and `schedule` against 5,000 finished stages with the index built (`performance.keystroke`), and 0.2 s for each bound case (`performance.schedule`, `schedule_fit`, `schedule_late`), measured on windows-latest and Linux. For the index (the reviewer's point 3), `Finished` carries its stage name's `words`, computed once by `finished_stages` (I-P1-8). The list it returns is the index that P2 builds once when the Plan opens. Point 4 is routed to P2 below. | Requirements: § Definitions (*Finished stage*, *Index of finished stages*, *Search window*); § 1 Not in; HLR-5826 (statement, traceability); LLR-5826.2 (+`schedule_fit`, 5/5); LLR-5826.5 (+`schedule_late`, 5/5); HLR-5829; LLR-5829.2 rewritten (4 cases, two thresholds, NC "search day by day"); AT-5829; slice rows 1, 5, 7. Graph: `schedule` func and examples, `Finished`, `size_of`. Examples: `performance.keystroke`, `schedule_fit`, `schedule_late`, `performance.schedule.threshold_seconds` 0.2, `schedule.bisection_check`, `finished.round_words`. Cases: LLR-5826.2/5, LLR-5826.5/5, LLR-5829.2/1–2. `e1-notes.md` R-E1-P1-9, I-P1-8. |
| **E3-P1-5** P2's alt keys need P1's line anatomy, or `alt+0` types `Fase 2` as size 2 | **R-E3-B8-5 / I-P1-7** (the conductor's helpers, which replace the reviewer's `line_parts`). The new functions are `with_size(line, days | None)` and `with_solo(line, on)`, over one private anatomy `_stage_parts` that `read_plan` also reads. `with_size` changes only the size slot. `None` removes the slot and writes ` ~` when the line would otherwise end in a size word, a size attempt or `~`, so `Fase 2 5d` becomes `Fase 2 ~`. `with_solo` rebuilds the marks: indentation, `| ` if alongside, `! ` if on. It returns the line unchanged when it already has that mark. Both return a line that is not a stage line unchanged. On all 32 stage lines of the grammar examples, both helpers keep the name and the marks (`line_helpers.round_trip`, 32/32 for each of the 4 counts). | Requirements: § 1 Scope; § Definitions (*Line helpers*, *Size slot*); HLR-5820 (statement: one grammar, read and rewritten); new **LLR-5820.13** (TC-6767), **LLR-5820.14** (TC-6768); AT-5820; slice row 2b; § Cross-increment seams. Graph: new nodes `_stage_parts`, `with_size`, `with_solo`; edges `read_plan`/`with_size`/`with_solo ──▶ _stage_parts`, `with_size`/`with_solo ──▶ strip_controls`. Examples: `line_helpers.with_size` (20), `with_solo` (14), `round_trip`. Cases: LLR-5820.13/1–3, LLR-5820.14/1–3. `e1-notes.md` I-P1-7. |

### MINOR

| finding | ruling applied | where |
|---|---|---|
| E3-P1-6 the `board` rung matches by display name | Fixed in place, with the reviewer's first option. `finished_stages` takes `(board_key, board_name, Board, Calendar)`, where the key is the registry id, or the path of an unlisted board. `Finished` gains `board_key` (I-P1-8), and `size_of(step, finished, board_key)` matches on it. `Finished.board` stays the painted name. | § 1 Not in; § Definitions; HLR-5823; LLR-5822.5; LLR-5823.4 (+`ladder.same_name_boards` 5, not 9; the NC is "match by name"); AT-5822, AT-5823; slice rows 4, 5. Graph `Finished`, `finished_stages`, `size_of`. Examples `KEYS`, `ladder.same_name_boards`, keys in every `basis`. Case LLR-5823.4/2. `e1-notes.md` I-P1-3. |
| E3-P1-7 the board calendar holds holidays only from last year to 8 years ahead | Accepted with no code change. The text now says "the holidays that calendar holds" (TODAY's year − 1 to + 8). | § Definitions (*Real working days*); LLR-5822.1. |
| E3-P1-8 LLR-5829.1's equality cannot hold for fresh ids | Fixed in place: each stage's `id` is masked, and each task's `stage` is compared as its stage's index. | LLR-5829.1; AT-5829; case LLR-5829.1/1. |
| E3-P1-9 amended canon rows use "…" | Fixed in place: LLR-5701.3 and LLR-5706.2 are written in full, from `REQUIREMENTS.md:1755` and `:1787`. | § Amended canon requirements. |
| E3-P1-10 "the shipped stage loader" is ambiguous | Fixed in place: the text says "the stage loader (as amended by LLR-5828.2)" wherever the amended rule is meant. The remaining "shipped loader" mentions are the baseline and NCs on purpose (HLR-5828 NC, LLR-5828.4 NC, `records.shipped_loader_unchanged`). | HLR-5827, LLR-5822.5, LLR-5827.4, AT-5827, § Definitions (*Records*). |
| E3-P1-11 an overdue active solo stage holds no slot | Fixed in place, with the reviewer's rule: an `active` solo stage whose end is before TODAY holds `(start, TODAY)`; a `planned` one past its dates holds none. It also goes on the review page (addendum A2). | HLR-5825 traceability; LLR-5825.5 (statement, +`busy_solo.overdue_active`, 3/3). Graph `busy_solo`. Examples `busy_solo.edge` (`Solo vencido` held, `Solo atrasado` out), `busy_solo.overdue_active` (`! QA 2` waits 1). Case LLR-5825.5/3. |
| E3-P1-12 R-E1-P1-1 changes a number the owner saw | R-E1-P1-1 is kept. The review-page line is addendum A1. | `e1-notes.md` R-E1-P1-1; addendum A1. |
| E3-P1-13 graph completeness and a shadowed name | Fixed in place. `schedule`'s parameter is `busy`, and `_layout`'s is `blocks`. The edges `plan_records ──▶ _new_id` and `──▶ Task` were added. E3-P1-1, -2 and -5 are folded into the graph, and the graph was re-linted. | `graph-P1.cw.md` (21 nodes, 38 edges); slice row 7. |
| E3-P1-14 AT-5828's form arm is marked full without piloting the form | Fixed in place: AT-5828's form arm reuses TC-6762/3's pilot (`P` → `e` → rename → `alt+s`), so `full` holds. | AT-5828; case HLR-5828/1. |
| E3-P1-15 seam notes for P2 | P1's side is done: the interface text is in the requirements' § Definitions and § Cross-increment seams. Every item P2 or P3 must change is routed to § For P2/P3 below. | § Cross-increment seams; § For P2/P3. |

### Other rulings that bind P1

- **R-OWN-8-1** (owner): applied as E3-P1-1 and in `with_size(…, None)`.
- **R-E3-B8-5** (I-P1-7): applied as E3-P1-5, with the same signatures the conductor pinned in
  `interfaces.md` at `ca0485d`.
- **R-E3-B8-6**: applied as E3-P1-4. P1 owns the bounded searches, the thresholds and the
  index's shape. When the index is built, and the 120 ms idle preview, are P2's.
- **R-E3-B8-7**: applied as E3-P1-3. The ruling allows "clamps or skips"; P1 skips. A stage with
  such a date is not learned from and holds no slot, as the ruling says. For `busy_solo`, the
  skip covers any day out of reach (`dates.LIMIT_DAYS` from TODAY), not only the two edge days.
  A slot ending at, say, `9999-12-20` would still overflow a plan laid after it, and 20 years is
  the bound the date words already keep (LLR-5112.8).
- **I-P1-6** (stored dicts): applied as E3-P1-2.

## Interface changes for the conductor (`interfaces.md` is outside `incP1/`, so it is not edited here)

- **I-P1-3, amended (E3-P1-6):** `finished_stages(boards: Iterable[(board_key, board_name,
  Board, Calendar)]) -> list[Finished]`.
- **I-P1-7:** as pinned. `with_size(line, days | None) -> str` takes `days` from 1 to 260.
  `with_solo(line, on: bool) -> str`.
- **I-P1-8 (new, E3-P1-4 + E3-P1-6):** `Finished(project, stage, board, days, board_key,
  words: frozenset[str])`; `size_of(step, finished, board_key)`.
- **Rename (E3-P1-13):** `schedule(steps, sizes, busy, cal, today, deadline)`. Only the
  parameter's name changes.

## For P2/P3

P2's and P3's correctors run after this one and read this list. Each item names what P1 now
gives, and the P2/P3 text that must change. Items (a)–(g) are the reviewer's E3-P1-15; (h)–(n)
come from this pass.

- **(a) The finished stages call.** Pass one `(registry id or path, name, Board,
  models.board_calendar(board))` per readable board, with each board read once through
  `read_board_quiet` (R-E3-B8-8). Call it once when the Plan opens and again when a board changes
  on disk (R-E3-B8-6). Keep the list: it is the index. P2's graph calls
  `finished_stages(boards, cal)` with one calendar (`incP2/graph-P2.cw.md:37`, `:428`).
- **(b) The phase.** Call `plan_records(schedule, project_id, board.phases[0])`. Under R-E3-B8-1
  the keep is P3's: P2's LLR-5848.1 (`incP2/01-requirements.md:663-665`) moves to P3 with the
  `phase`.
- **(c) One slot rule.** Drop P2's own `solo_slots(board, project_id, today)`
  (`incP2/graph-P2.cw.md:321-327`, slice row 7) and call `plan.busy_solo(board, project_id,
  today)`. It now also holds an overdue `active` solo stage through TODAY (E3-P1-11), and it
  leaves out a stage with a day out of reach (R-E3-B8-7). "The board in those weeks" should
  paint the same intervals.
- **(d) Which slot is named.** Paint `Row.behind`, the interval the row starts right after
  (LLR-5825.2). The would-be start is `dates.add_workdays(row.start, −row.wait, cal)`, which is
  the group's start (IP-5). P2's LLR-5843.5 and its NC (`incP2/01-requirements.md:489-495`)
  re-base on it.
- **(e) No day clears.** `Schedule.latest_start` is `None` when no day of the late search window
  fits (`deadline.no_clear`, `performance.schedule_late`). P2's late verdict `it needed to start
  <Ddd Mon D>` (LLR-5843.4) needs a `None` form. When nothing in the fit window fits, a fitting
  plan's `latest_start` is the first day (`performance.schedule_fit`); the fit copy reads as it
  is.
- **(f) Stand-in numbers.** Regenerate P2's and P3's examples from this mirror,
  `incP1/examples/compute_examples.py`, which is the reference until `taskboard/plan.py` exists.
  The plan starts Fri Dec 18; QA waits 3 working days; Jan 1 is a holiday; `by mar 26` gives
  start by Tue Jan 12 (15 working days); `by feb 26` gives needed to start Dec 9, 7 short.
- **(g) The deadline as the due date.** R-OWN-8-2 (P3) reads `PlanText.deadline`. P2's
  `01-requirements.md:71` still says «a keep writes no `start_date`/`due_date`… (Q-P2-1)».
- **(h) The alt keys call the helpers (I-P1-7).**
  - `alt+1…6` call `plan.with_size(line, n)`, `alt+0` calls `plan.with_size(line, None)`, and
    `alt+s` calls `plan.with_solo(line, not step.solo)`.
  - P2's `size_line`/`solo_line` (slice row 5) go away, and LLR-5845.2–.4 re-base on the
    helpers.
  - Regenerate `keys_on_line`. `Lanzamiento 2` + `alt+0` → `Lanzamiento` still holds;
    `Fase 2 5d` + `alt+0` → `Fase 2 ~`; `Desarrollo 3w` + `alt+3` → `Desarrollo 3`.
  - The helpers return a line with controls removed and trailing whitespace dropped. P2 places
    the cursor.
- **(i) A problem line.** The helpers also rewrite a stage line that has a problem: `QA 0` +
  `alt+2` → `QA 2`, which fixes it. P2's LLR-5845.5 lists "a problem line" among the lines left
  unchanged. P2 decides whether to keep that clause (call the helper only on a read step) or drop
  it, and words it. Task, deadline and blank lines are unchanged either way.
- **(j) The board key.** `size_of(step, finished, board_key)` takes the open board's registry id
  (or path), not its name. Paint `Finished.board` (the name) in "where each `~` comes from".
- **(k) The copy shows `~`.** The "how to write it" block (P2, R-OWN-8-1) shows the trailing
  `~`. The two size refusals now end `…; to keep a number in the name, end the line with ~ or a
  size.` P2 paints them with markup off, as before.
- **(l) The keystroke budget (E3-P1-4 point 4).** P1's 0.05 s covers the 32 `size_of` calls and
  `schedule`, with the index built. `read_plan`'s 1 s threshold is for a 100,000-line paste,
  not a keystroke. P2's preview budget is P1's share plus `read_plan` of the editor's text plus
  the paint, after the 120 ms idle (R-E3-B8-6).
- **(m) Records are dicts.** P3 appends `plan_records`' stage dicts to `project.stages` as they
  are; no conversion. The undo removes exactly those ids.
- **(n) Typing `~`.** On some Spanish layouts `~` is an AltGr dead key. The reviewer did not
  check `~` on the owner's Windows Terminal or on kitty with the latam layout. Key delivery is
  P2's and E5's, and the owner's Windows pass confirms it.

## Addenda for E4

- **A1 (E3-P1-12), the batch-end review page:** «QA waits 3 working days, not 2: the plan now
  starts today, as the verdict said».
- **A2 (E3-P1-11), the batch-end review page:** an overdue `active` solo stage holds its slot
  through today. The owner saw only a stage inside its dates.
- **A3 (R-E3-B8-6), the review page or the PR:** in a plan where a slot pushes the start more
  than 520 working days, a fitting plan is laid from today rather than from its true latest
  start. `performance.schedule_fit` is such a case: a 15-year plan with a slot in 2042 starts on
  2026-12-18, where the unbounded search found 2027-04-21.
- **A4 (R-E3-B8-6), timings:** run the five timed cases on the CI's windows-latest as well as on
  Linux, and record both in `04-validation.md`. The mirror's Linux reference (best of 3) gives
  `keystroke` 0.031 s of 0.05, `schedule` 0.023, `schedule_fit` 0.020 and `schedule_late` 0.050
  of 0.2 s. `keystroke` has the least room. A pure-Python `plan.py` should keep the records'
  words precomputed and stay within the bisection.
- **A5, the bisection's assumption:** the bisection assumes a later start never ends the layout
  earlier. This was checked, not proven: 402 cases, 0 differing (`schedule.bisection_check`, seed
  5826). TC-6749/TC-6752 may reuse that seed to compare `plan.schedule` with a scan of the whole
  window. If a counterexample ever shows, LLR-5826.2/.5 say "found by bisection", and the scan
  is the fallback.
- **A6, the law guards:** `tests/test_english.py` gains `plan.STOP_WORDS` in its data exemptions
  (already in `00-e1-rulings.md`). The two new message texts are English and carry `~`. Run
  `test_english.py` on them.
- **A7, `plan.py` stays pure:** `EDGE_DAYS` is `plan.py`'s own constant. Do not import
  `views.STAGE_AXIS_ROOM` (LLR-5829.1).
- **A8, `with_size`'s domain:** `days` outside 1..260 is a programming error, since P2 passes 1
  to 6. E4 chooses between an assertion and a `ValueError`; no requirement pins it.

## Not applied, or applied differently from the reviewer

- **New ids** (LLR-5820.12–.14, LLR-5822.6, LLR-5825.6, TC-6766..TC-6770): the reviewer asked
  for "new ids from the conductor", and no ruling gave any. These are the next free ids of P1's
  own range; none is used by P0 (TC-6601..6676), P2 (TC-6800..6866) or P3 (TC-6900..).
- **E3-P1-5:** the conductor's `with_size`/`with_solo` replace the reviewer's exported
  `line_parts` (R-E3-B8-5). The anatomy stays private (`_stage_parts`).
- **E3-P1-3:** two LLRs, as the reviewer proposed; the "never raises" clause is in HLR-5829. The
  `busy_solo` rule is "out of reach", the reviewer's `dates.LIMIT_DAYS`, not the two edge days
  alone (see above).
- **E3-P1-4:** the conductor's window (at most 520 working days) and bisection, in place of the
  reviewer's free implementation. The bound changes the answer only in the case in A3. The
  reviewer's threshold of 32 × 5,000 `size_of` calls within 0.1 s became the ruling's 0.05 s for
  `size_of` and `schedule` together.
- **Count:** 81, one over ~80. The split is named above and is not made.

## Checks

1. **Examples, regenerated, never typed.** `compute_examples.py` was edited: the grammar with the
   size slot and the helpers, `Finished` keyed and with words, the edge and reach rules,
   `busy_solo`'s overdue rule, the bisection, dict records, and the timed cases. It was run twice
   with a throwaway HOME, and both runs gave the same `examples.json` (sha256 below). Every value
   that existed before E3 is unchanged except where a finding changed it: the owner's plan, both
   deadlines, `performance.schedule.result`, `ladder.owner` days and every `deadline.*` are
   byte-equal. A diff against the E1 file listed only the keys named in the tables above.
2. **Lint:** `not read=0` on the prototype and the baseline graphs.
3. **trace_check:** 4 US, 81 active requirements, 80 gaps: TEST 79 (no tests exist before E4) and
   EVID 1 (no `04-validation.md` yet). US, CASE and SLICE gaps: 0.
4. **Coverage of the cases:** every TC id of `01-requirements.md` (71) appears in a test name of
   `02-test-cases-P1.md`. There are 141 rows: 10 AT and 131 LLR rows.

### Examples run (pasted; also `evidence/e3-examples-run.txt`)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-18-batch-01/incP1/examples/compute_examples.py | tail -2
reference timings (not stored, best of 3): read_plan 100k lines 0.176 s; schedule perf case 0.023 s (11 layouts); schedule_fit 0.020 s (2 layouts); schedule_late 0.050 s (2 layouts); keystroke (size_of x32 + schedule) 0.031 s (11 layouts); finished 5,024 stages 0.281 s; bisection check 402 cases, 0 differ
wrote /home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/incP1/examples/examples.json
0dcd36106b314f067c99c03d7aac63b61d1b67939bad6f9afdf77c27270d111c  .dev-flow/2026-12-18-batch-01/incP1/examples/examples.json
$ (second run)
wrote /home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/incP1/examples/examples.json
0dcd36106b314f067c99c03d7aac63b61d1b67939bad6f9afdf77c27270d111c  .dev-flow/2026-12-18-batch-01/incP1/examples/examples.json
```

### Lint output (pasted; also `evidence/e3-lint.txt`)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP1/graph-P1.cw.md
not read=0 nodes=21 entities=3 edges=38
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP1/graph-baseline-P1.cw.md
not read=0 nodes=17 entities=3 edges=13
```

### Trace output (pasted, full; also `evidence/e3-trace-check.txt`)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP1/01-requirements.md" --base 5b329ce --src taskboard
TEST   HLR-5820 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5821 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5823 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5824 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5825 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5826 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5827 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5829 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.10 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.11 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.12 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.13 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.14 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5820.9 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.10 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.11 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.12 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.13 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.14 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.15 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5821.9 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5822.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5823.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5824.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5825.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5826.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5827.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5827.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5827.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5827.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5828.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5828.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5828.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5828.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5828.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5829.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5829.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5829.3 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP1/01-requirements.md
trace_check: 4 US, 81 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 80 gap(s)
```
