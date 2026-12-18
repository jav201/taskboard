# E1/E2 notes — incP1, the Plan engine (batch 2026-12-18-batch-01)

Author: Claude (Opus 5.5), E1 + E2 for P1. Inputs read: `COMMISSION.md`, `interfaces.md`, the
round (`prototypes/plan/round.html`, `common.py`, `v_plan_a.py`, `verdict-2026-12-18.json`), the
round's engine `prototypes/ux_revamp/engine.py`, batch 7's incG1 record and canon
(`REQUIREMENTS.md` LLR-5701.x, LLR-5706.x), and the code in scope (`taskboard/models.py`,
`dates.py`, `suggest.py`, the stage callers in `modals.py`/`app.py`/`views.py`).

Deliverables: `01-requirements.md` (10 HLR, 66 LLR, 10 AT, 66 TC), `examples/compute_examples.py`
+ `examples/examples.json`, `graph-baseline-P1.cw.md`, `graph-P1.cw.md`, `02-test-cases-P1.md`
(124 rows), this file. **After E3** (`e3-corrections.md`): 10 HLR, 71 LLR, 71 TC, 141 test-case
rows; the notes below marked *E3* changed with it.

## Proposed rulings

- **R-E1-P1-1 — the plan starts today.** The first day is TODAY when it is a working day of the
  board's calendar, else the first working day after it (LLR-5824.1). Reason: the verdict says
  «si no cabe, desde hoy» and the commission «planned from today»; the round's engine started on
  the next working day after today only because that was its `from` default (`engine.py`
  `_start_of`). Effect on what the owner saw, computed (`schedule.owner_prototype_start`,
  `deadline.prototype_start_*`): `by mar 26` still starts by Tue Jan 12, 15 working days from
  today; `by feb 26` is still 7 working days short and should have started Dec 9; the one change
  is that QA waits 3 working days for App móvil's QA instead of 2.
  - *E3 (E3-P1-12):* kept. The batch-end review page states it, as R-E1-B8-3 set the precedent:
    «QA waits 3 working days, not 2: the plan now starts today, as the verdict said».
- **R-E1-P1-2 — the grammar is the commission's forms only.** `N`/`Nd`/`Nw`, `!`, `|`, `- `,
  `by <day>`, blank lines. `from`, three-point and t-shirt sizes, `*`, `<`, `#` and `//` are
  backlog and read as ordinary stage names (the echo shows them). Reason: the commission's
  "Not in this batch" list; no silent second grammar.
- **R-E1-P1-3 — a last number is a size.** The round's engine rule: a stage line's last word that
  is 1–4 ASCII digits (with `d`/`w`) is its size, so `Fase 2` is the stage `Fase` sized 2 and
  `Fase 2 3` keeps the number; a last word that starts with a digit (or `+`/`-` and a digit) and
  is not a size is refused, its message saying how to keep the number. Full-width digits are
  text. Four digits at most, so no huge integer is ever converted. Open question Q1 asks the
  owner to confirm.
  - *E3:* the owner confirmed it and added the escape (R-OWN-8-1). A last word that is exactly
    `~` is the size slot with no typed size ("size from history"): `Fase 2 ~` is «Fase 2» from
    history, `Fase 2 5d` is «Fase 2» sized 5 (LLR-5820.12). `~<digit>…` (`QA ~5`) and `Fase 2~`
    are size attempts, refused. Both size refusals now name the way out: `…; to keep a number in
    the name, end the line with ~ or a size.`
- **R-E1-P1-4 — bounds, refused not cut.** A size takes 1–260 working days (52 weeks: catches a
  year typed as a size and bounds the plan to 32 × 260 working days); at most 200 tasks per plan
  and 200 characters per task title (the entry log's field bound); the shipped 80-character stage
  name and 32 stages. Over a bound the line is refused with an exact problem, as the project form
  refuses, never cut.
- **R-E1-P1-5 — the words of a name.** The shipped `suggest.fold` (accents and case off), runs of
  `[a-z0-9]` (the suggester's alphabet), 2 or more characters (keeps `QA`, `UX`, `BI`; the
  suggester's 3 would drop the `QA` the owner saw learned from Sitio Initech), all-digit words
  dropped (a year names an occurrence, not the kind of work), stop words = `suggest.STOP` plus
  `al`, `con`, `lo`, `sin`, `unas`, `unos` (the owner saw «sin acentos ni palabras como «de» o
  «con»»; `suggest.STOP` lacks `con`). No stemming: the owner's rule is "share a word". A name in
  a non-Latin script has no word and falls to the board's median. The one fold rule is reused
  (engineering rule 7), not a second one.
- **R-E1-P1-6 — real working days.** A `done` stage with a readable start and a closed day not
  before it; counted start through closed day on its own board's calendar; 0 counts 1; over 260
  it is not learned from (a stage left open for a year says nothing about the next one); a `done`
  stage with no closed day is not learned from (its end is a plan, not a measurement — the round's
  prototype fell back to the end); archived projects are history and count.
- **R-E1-P1-7 — median rounding.** Even count: the mean of the two middle values, half up (the
  round's `int(m + 0.5)`).
- **R-E1-P1-8 — solo slots.** Busy intervals are the open (`done` excluded) solo stages of the
  board's other projects that are not archived, with a start and an end, ending on or after today
  (the round's `busy_solo`); overlap is counted on working days, so an interval that holds none
  holds no slot; an earlier line keeps its place; a moving stage jumps past the interval in its
  way that ends last; `behind` names it `<project> · <stage>` or the plan step's name.
- **R-E1-P1-9 — the deadline.** The limit is the deadline or the last working day before it. The
  plan fits when laid from the first day it ends by the limit ("when even starting today misses
  it, planned from today"). A fitting plan is laid from the latest working day that still ends by
  the limit, searched down from the latest start that ignores the slots; it ends on the limit
  unless a solo slot leaves a gap (LLR-5826.3). A late plan keeps the forward layout; `short`
  counts the working days after the limit through its end; `latest_start` is the day it should
  have started, searched back at most 520 working days (two working years, the round engine's
  `_SCAN`), `None` when none clears the slots. A deadline in the past is a late plan, not a
  problem.
  - *E3 (R-E3-B8-6):* both searches are a bisection over a window of at most 520 working days.
    The fit search no longer walks down without bound: when no day of its window fits, the plan
    is laid from the first day (`performance.schedule_fit`, a 15-year plan with a slot in 2042).
    The bisection assumes a later start never ends the layout earlier; it matched a scan of the
    whole window on 402 cases (`schedule.bisection_check`), which is evidence, not proof.
- **R-E1-P1-10 — the records.** *E3 (I-P1-6, E3-P1-2):* the stages are the stored dicts the
  amended loader returns, not `Stage` objects, which the loader would drop on save. Every kept
  stage is `planned` (the round's prototype marked a
  stage starting on or before today `active`; a plan says when work should happen, not that it
  began); ids are 8 lowercase hex like the stage editor's (LLR-5704.4); tasks are dated with their
  stage, in the phase P2 passes, with no `created` (P2's insert stamps it).
- **R-E1-P1-11 — `Stage.solo`.** Appended after `closed` with default `False`; written only when
  true (a board without solo stages keeps its bytes, and batch 7's
  `tests/test_stages_model.py:72`, which pins six stored keys, stays green); only the JSON `true`
  reads solo; the project form keeps a kept stage's stored mark by id (the form has no solo
  control: backlog).
- **R-E1-P1-12 — empty and orphan task lines.** A `-` line with no title reads as blank. Task
  lines under a refused stage line are left out with no problem of their own: the stage line's
  problem marks the block, and giving them to an earlier stage would file them wrongly.
- **R-E1-P1-13 — problems.** One per line, the first rule that applies, in line order; plain text;
  the project form's notices are reused word for word where the meaning is the same
  (`A stage needs a name.`, `A stage name takes at most 80 characters.`, `Too many stages — a
  project takes at most 32.`) and the deadline is refused with the shipped
  `dates.refusal_notice("deadline", …)`. `plan.py` keeps its own copies of the three form notices
  (it must not import `modals`/Textual); TC-6711/2, TC-6712/3, TC-6716/2 pin their equality.
- **R-E1-P1-14 — duplicate names.** Two lines with the same name are two stages (their ids
  differ; the stage editor allows equal names too).

## Proposed interface changes (`interfaces.md` §P1→P2; to the conductor, not made here)

- **I-P1-1 — `Step.task_lines: tuple[int, ...]`**, parallel to `Step.tasks`. P2 draws each task
  line's bar on its own row (the round's A view), so it needs each task's line number.
- **I-P1-2 — `PlanText.deadline_line: int | None`.** P2 draws `▼` on the `by` row.
- **I-P1-3 — `finished_stages(boards: Iterable[(board_name, Board, Calendar)])`** — *E3
  (E3-P1-6): amended to `(board_key, board_name, Board, Calendar)`; `size_of` matches the board
  rung on the key, since the registry makes ids unique, not names.* It replaces
  `finished_stages(boards, cal)`. "Real working days … on that board's calendar" needs one calendar
  per board, and `plan.py` cannot build one: `models.board_calendar` reads the clock (`date.today()`
  for its holiday window). P2 passes `models.board_calendar(board)` for each readable board.
  P2 should pass a board name unique among the boards, since `size_of`'s `board` rung matches it.
- **I-P1-4 — `busy_solo(board, project_id, today) -> tuple[Busy, ...]`** is added to `plan.py`,
  with `Busy = (start: date, end: date, label: str)`; `schedule`'s `busy_solo` argument takes
  these triples instead of `(date, date)` pairs. Which stages hold a slot is US-P1-3's rule
  (P1's), and the label is what a waiting stage waits behind.
- **I-P1-5 — `Row.behind: str`**: what a waiting solo stage starts right after
  (`<project> · <stage>` or a plan step's name), `""` when `wait` is 0. The round's read-back said
  "QA waits 2 wd: App móvil · QA is solo too".
- **I-P1-6 — `plan_records(schedule, project_id, phase)`**: the tasks' phase (P2 passes
  `board.phases[0]`); tasks carry `created=None` and P2's insert stamps it. P2 keeps only into a
  stageless project (the commission), so ids need no `taken` set. *E3:* returns
  `(list[dict], list[Task])`, as the conductor ruled.
- **I-P1-7 (E3, R-E3-B8-5) — `with_size(line, days | None) -> str` and
  `with_solo(line, on: bool) -> str`**, over one raw editor line, through the same anatomy of a
  stage line `read_plan` uses. P2's `alt+<n>`, `alt+0` and `alt+s` call them and keep no grammar
  of their own.
- **I-P1-8 (E3, E3-P1-4, E3-P1-6) — `Finished(project, stage, board, days, board_key, words)`**:
  the key the board rung matches, and the stage name's words computed once, so the list
  `finished_stages` returns is the index R-E3-B8-6 builds when the Plan opens.
  `size_of(step, finished, board_key)`; `schedule`'s busy parameter is named `busy`.

## Open questions for the owner

- **Q1 (R-E1-P1-3)** — *answered by R-OWN-8-1 («Como en la ronda + escape ~»); closed at E3.*
  A number at the end of a step is read as its size, as in the round:
  `Fase 2` is the stage «Fase» sized 2 working days, and `Fase 2 3` is «Fase 2» sized 3. Proposed
  answer: keep it (the commission lists `3` as a size, and the problem text says how to keep a
  number in a name). The alternative — only `3d`/`2w` are sizes and a bare number stays in the
  name — would change the cue «3 or 3d working days» the owner saw.

## Split

Not needed: 76 requirements (10 HLR + 66 LLR), under the ~80 bound. The E2 slice is 18 graph
nodes in 2 files (15 in `plan.py`, 3 in `models.py`); if E3 splits the build by file, the three
`models.py` nodes (`Stage`, `normalise_stage_entry`, `apply_project_stages`) and their LLR-5828.x
are a group of their own with no dependency on `plan.py` except `plan_records` building `Stage`.

*E3:* 81 requirements (10 HLR + 71 LLR), one over the ~80 bound; the graph has 21 nodes. The split,
if the conductor wants one, is the same `models.py` group: HLR-5828 and LLR-5828.1–.5 (6
requirements), whose only link to `plan.py` is that `plan_records`' dicts carry `solo` through
the amended loader. P1 would keep 75.

## Checks run

1. **Examples.** `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python
   .dev-flow/2026-12-18-batch-01/incP1/examples/compute_examples.py` from the worktree root:

   ```
   reference timings (not stored): read_plan 100k lines 0.161 s; schedule perf case 0.514 s (159 layouts); finished 5,024 stages 0.269 s
   wrote /home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/incP1/examples/examples.json
   ```

   The reference engine (a plain day-by-day implementation) meets every timing threshold with
   margin: 0.16 s of 1 s, 0.51 s of 2 s, 0.27 s of 1 s. A first run caught a bug in the mirror
   itself (`"" in "wW"` read `QA 3` as 15 days); fixed and re-run before any value was quoted.
2. **Owner's numbers reproduced.** `ladder.owner` `Diseño` = 11 from Portal Acme 11 · App móvil
   10 · Sitio Initech 13 (the round's «~11d · median of 3 finished stages like «Diseño»»);
   `ladder.board_rung` 10 (the round's «~10d (mediana del tablero)»); `deadline.owner_mar26`
   latest start 2027-01-12 and `owner_mar26_room` 15 (the round's «martes 12 de enero (15 días
   hábiles desde hoy)»); `deadline.owner_feb26` short 7, latest start 2026-12-09 (the round's
   «Faltan 7 días hábiles; había que empezar el 9 de diciembre»).
3. **Lint, baseline:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-P1.cw.md`

   ```
   not read=0 nodes=17 entities=3 edges=13
   ```
4. **Lint, prototype:** `… codewire_lint.py graph-P1.cw.md`

   ```
   not read=0 nodes=18 entities=3 edges=30
   ```
5. **Earlier graph against the code (E2 extraction, not a gate).** Throwaway clone
   `/tmp/p1-cw-dkOz/clone` (`git clone --branch feat/ux-a-batch8-plan` of this worktree; the
   worktree itself untouched), marked with batch 7's `incG1/graph-proto-G1.cw.md`
   (`codewire_marks.py --repo <clone> --layered --graph <G1>`: `33 marks written, 6 nodes without
   code` — `Stage`, `Project`, `Task`, `ProjectModal.BINDINGS`, `Person` are classes or class
   attributes the marker cannot mark, `TaskboardApp.PeopleDirectory._saved` is not a def), and
   extracted for `--path taskboard/models.py`: `marks=11 graph_nodes=39 calls=13 findings=40
   parse_failures=0` (28 nodes outside the path or classes, 12 unannotated parameters; no
   contract drift in the stage functions). Ruling: G1's stage nodes still describe the code; the
   baseline for P1 is written fresh as `graph-baseline-P1.cw.md` and checked the same way:
   `15 marks written, 2 nodes without code` (`Stage`, `Calendar`: dataclasses) and
   `marks=15 graph_nodes=17 calls=11 findings=11 parse_failures=0` (8 unannotated parameters, 1
   unannotated return, the 2 dataclasses; no drift). The extraction lists the callers the slice
   must keep: `apply_project_stages` only from `modals.py:2096`; `normalise_stages` from
   `app.py:7052`; `project_stages` from `views.py:4144, 4160, 4184, 8443`, `strip.py:467`,
   `entries.py:200, 339, 353`, `app.py:5497, 6569`, `modals.py:1680`.
6. **trace_check:** `/home/javierg/github/taskboard/.venv/bin/python
   /home/javierg/.claude/skills/dev-flow/trace_check.py --req
   .dev-flow/2026-12-18-batch-01/incP1/01-requirements.md --base c9fe665 --src taskboard`

   ```
   trace_check: 4 US, 76 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 76 gap(s)
   ```

   75 TEST + 1 EVID, the expected mid-batch gaps; US, CASE and SLICE are 0. HLR-5828 shows no TEST
   gap only because its block names `LLR-5706.2`, which batch 7's tests already name: it has no
   test of its own yet (AT-5828 in E4).
7. **Line split matches the editor.** Textual 8.2.8's `Document` splits with
   `text.splitlines(keepends=False)` (`.venv/lib/python3.14/site-packages/textual/document/_document.py:210`),
   so a line number from `read_plan` is the editor row plus one (LLR-5820.1).
8. **Shipped loader drops `solo`.** `examples.json` `solo_model.shipped_drops_solo_keys` and
   `shipped_round_trip_stage` (a stored `"solo": true` is gone after `Board.load`/`save` on base):
   the base-visible RED for TC-6761 and the reason `models.py` is in the slice.
9. **English law guard.** `tests/test_english.py::test_TC_206_no_literal_in_the_source_carries_the_old_copy`
   flags `con`, `sin`, `para`, `las`, `los`, `una` in any `taskboard/*.py` literal unless every word
   is in `suggest.STOP`; `plan.STOP_WORDS` holds `con` and `sin`, so E4 adds it to the guard's data
   exemptions (precedent: `suggest.STOP`, `inbox.RESERVED_STEMS`, `entries.KIND_WORDS`).
