# E3 review — incP1, the Plan engine (batch 2026-12-18-batch-01)

Reviewer: Claude (Opus 5.5), the E3 role card (`roles/reviewer.md`), design and security lens, one
round. Worktree `/home/javierg/github/taskboard-wt/b8`, HEAD 5ad0f21. The inputs were read only:
- `COMMISSION.md`, `interfaces.md`, `00-e1-rulings.md`;
- `incP1/`: `01-requirements.md`, `e1-notes.md`, both graphs, `02-test-cases-P1.md`, `examples/`;
- the sibling `incP2/` (requirements, graph, examples) for the seams;
- `taskboard/models.py`, `dates.py`, `suggest.py`, `modals.py`, `team_sync.py`, `app.py`;
- `REQUIREMENTS.md` (HLR-5701, LLR-5701.x, HLR-5702, LLR-5706.2, LLR-5729.4);
- the round's `round.html`, `common.py` and `verdict-2026-12-18.json`, and the round's engine
  `prototypes/ux_revamp/engine.py`.

**Counts:** 0 BLOCKER, 5 MAJOR, 10 MINOR (15 findings).

**Verdict:** the engine's design is sound in its core rules. I re-derived the slot jump, the
group rule and the laid-back search, and they are correct (§ Checks run, 6). Five MAJOR gaps
must close before E4:
1. the owner's binding `~` escape is missing from the grammar;
2. the records' shape contradicts the binding interface ruling, and the drafted shape loses data
   on save;
3. the engine raises on stored dates at the edge of the date range;
4. the bound cases do not cover the real worst case, and the timed runs show 4–6 s;
5. P2's `alt` keys need P1's line anatomy, or `alt+0` turns `Fase 2` into a typed size.

## Findings

### E3-P1-1 — MAJOR · design-gap — R-OWN-8-1, the trailing `~` escape, is not in the grammar
- **Where:**
  - `01-requirements.md:74-78` (the size word definition) and `:85-92` (the problem messages);
  - LLR-5820.3 (`:269-275`), LLR-5820.4, LLR-5821.3 (`:338-344`), LLR-5821.4 and LLR-5821.14
    (`:402-407`);
  - graph node `read_plan` (`graph-P1.cw.md:62-75`);
  - `examples.json` `grammar.sizes` holds no `~` row;
  - `e1-notes.md:109-115` still lists Q1 as open.
- **Evidence:** `00-e1-rulings.md:10-17` binds it.
  - The owner's rule: «To keep a number in the name, the line ends in `~` (size from history,
    `Fase 2 ~`) or in an explicit size (`Fase 2 5d`)… The grammar gains the trailing `~`»,
    owner P1.
  - Run against the requirements' reference grammar (§ Checks run, 4):

    ```
    'Fase 2 ~' -> [('Fase 2 ~', None, False)] ()      # the "~" is stored in the stage name
    '! ~'      -> [('~', None, True)] ()               # a solo stage named "~"
    'QA ~5'    -> [('QA ~5', None, False)] ()          # silently a name
    'Lanzamiento 2027' -> [] ((1, 'A size takes 1 to 260 working days.'),)   # no hint at ~
    ```

  - The refusal copy `Not a size — … a name that ends in a number needs a size after it.` does
    not name the `~` way out.
- **Proposed ruling:** add the estimate mark to the grammar, with its own LLR and TCs (new ids
  from the conductor), and trace it to R-OWN-8-1 instead of Q1.
  - **Definition:** a stage line whose last word after the marks is exactly `~` has no typed size
    (`size` None). The `~` is left out of the name. The word before it stays in the name whatever
    it is, including a size word or a size attempt.
  - **Glued forms:** `Fase 2~` is already a size attempt and is refused. Make `~<digit>…`
    (`QA ~5`) a size attempt too, so it never enters a name silently.
  - **No name:** `~` alone or `! ~` reads `A stage needs a name.`
  - **Problem order:** in LLR-5821.14, the mark is read where the size word is.
  - **Copy:** the conductor words the hint.
    - `messages.not_size` names it, for example `Not a size — use 3, 3d or 2w; to keep a number
      in the name, end the line with ~ or a size.`
    - `messages.size_range` gains the same hint: `Lanzamiento 2027` is the owner's likeliest case.
  - **Examples to add to `grammar.sizes`:**
    - `Fase 2 ~` → `Fase 2`, size None;
    - `Fase 2 5d` → `Fase 2`, size 5;
    - `Lanzamiento 2027 ~` → `Lanzamiento 2027`, size None;
    - `! Fase 2 ~` → solo;
    - `~` → `no_name`;
    - `QA ~5` and `Fase 2~` → `not_size`.
  - **Graph:** the rule goes into the `read_plan` node's `func:` and examples.

### E3-P1-2 — MAJOR · design-gap — `plan_records` returns `Stage` objects against the binding I-P1-6, and they are lost on save
- **Where:**
  - `01-requirements.md:115-116` (*Records* = `(list[Stage], list[Task])`), HLR-5827
    (`:215-224`), LLR-5827.1 and LLR-5827.4 (`:597-617`), slice row 8 (`:729`);
  - graph `plan_records` (`graph-P1.cw.md:175-183`, `out: tuple[list[Stage], list[Task]]`) and
    its edge `plan_records ──▶ Stage` (`:228`).
- **Evidence:**
  - `00-e1-rulings.md:57-59` (I-P1-6 / IP-4): «`plan_records(schedule, project_id, phase) ->
    (list[dict], list[Task])`. The stages come back as stored dicts, in the shape
    `normalise_stages` takes.»
  - P2 already builds on dicts: `incP2/graph-P2.cw.md:428` says «IP-4 the stored stage dicts».
    P2's LLR-5848.1 (`incP2/01-requirements.md:663`) appends the records to the project's
    stages.
  - `Project.stages` holds dicts (`models.py:1100`).
  - `normalise_stage_entry` drops any value that is not a dict (`models.py:1217-1218`), so a
    `Stage` appended there is silently gone at the next save. Run (§ Checks run, 5):

    ```
    stored stages key present: False | project_stages after reload: ()
    ```

    A keep would report «planned» and write nothing: data loss behind a success outcome.
- **Proposed ruling:** `plan_records` returns each stage as the exact dict `normalise_stage_entry`
  returns.
  - The keys are `id`, `name`, `start`, `end`, `state` and `closed`, and then `"solo": true`
    only for a solo stage. There is no `solo` key when false.
  - LLR-5827.4's "read back unchanged" becomes `normalise_stage_entry(rec) == rec` for every
    record, under the loader as amended by LLR-5828.2 (see E3-P1-10).
  - Change the *Records* definition, HLR-5827, LLR-5827.1, slice row 8 and the graph's `out:`
    and edge (`plan_records ──▶ normalise_stage_entry`).

### E3-P1-3 — MAJOR · design-gap — the engine raises `OverflowError` on stored dates at the date range's edge
- **Where:** none of these says the engine never raises on a hostile stored date:
  - HLR-5822 and LLR-5822.1–.5 (`01-requirements.md:157-167`, `:416-443`);
  - LLR-5825.4 and LLR-5825.5 (`:538-550`);
  - HLR-5829;
  - graph `finished_stages`, `busy_solo` and `_layout`;
  - the slice note "an inclusive count is `dates.workdays_between(start − 1 day, end)`"
    (`:737-738`).
- **Evidence:**
  - The canon already names these values as hostile stored stages. LLR-5729.4
    (`REQUIREMENTS.md:1906`) covers a stage start, end or closed day at `0001-01-01` or
    `9999-12-31`.
  - Such a stage reaches the engine from a board file or from a teammate's `team.json` (a new
    project's stages go through `Project.from_dict`, `team_sync.py:291-297`).
  - P2 runs `schedule` on every keystroke, so one such stage would kill the Plan view and the
    unsaved draft with it.
  - Run against the reference engine (§ Checks run, 2):

    ```
    end 9999-12-31 RAISES OverflowError date value out of range      # busy solo slot → schedule
    start 0001-01-01 RAISES OverflowError date value out of range    # busy solo slot → schedule
    end 9999-12-20 OK [(9999-12-21, 9999-12-23)]                     # a plan laid in year 9999
    finished RAISES OverflowError date value out of range            # done stage closed 9999-12-31
    slice formula RAISES OverflowError date value out of range       # workdays_between(0001-01-01 − 1 day, …)
    ```

- **Proposed ruling:** add an Unwanted LLR to HLR-5822 and one to HLR-5825, each with the edge
  rows as examples and an NC of "the plain day loop".
  - **`finished_stages`:** if a stage's start or closed day lies at the edge of the date range,
    the system shall count it without raising, or leave it out. The count stops at the closed
    day and never steps past `date.max`. Never use `start − 1 day`.
  - **`busy_solo`:** leave out a stage whose start or end lies more than `dates.LIMIT_DAYS`
    (20 years, the date words' own bound) from TODAY. Every slot, deadline and plan then stays
    near 2026 + 20 + 33 years, so `schedule` can never pass `date.max`.
  - **HLR-5829:** state "never raises" for all six functions.

### E3-P1-4 — MAJOR · design-gap — the bound cases do not hold the worst case; the fit search is unbounded
- **Where:**
  - HLR-5829, LLR-5829.2 and LLR-5829.3 (`01-requirements.md:239-248`, `:663-674`);
  - LLR-5826.2 (the fit branch searches "down from the latest start that ignores the slots", with
    no bound) and LLR-5826.5 (520 layouts);
  - `size_of` (no timed case);
  - graph `schedule` (`graph-P1.cw.md:154-163`);
  - the reference `examples/compute_examples.py:419-423`, which loops with `while True`.
- **Evidence:**
  - P2 re-reads on every keystroke (`incP2/01-requirements.md:40`): `read_plan`, then `size_of`
    for each step, then `schedule`. Its budget is 0.25 s (`:437-440`).
  - LLR-5829.2's one case needs 159 layouts and takes 0.51 s. Runs of the reference engine (the
    plain day-by-day implementation the thresholds were set from; § Checks run, 3):

    ```
    fit branch: fits=True latest_start=2027-04-21 tries=1171 time=4.25s     # 15×52w + "! QA 1", by +1040w, one slot 2042-06-01..2051-12-31
    late branch: fits=False short=8578 latest_start=None tries=520 time=5.78s   # 31×52w + "! QA 52w", by +52w, one slot 1990..2059
    size_of x32 over 5000 finished: best 0.643s rung=board
    same with words precomputed once: best 0.010s
    ```

  - The fit branch's iteration count is bounded only by (latest start − first day), up to about
    5,200 working days.
- **Proposed ruling:**
  1. Add `performance.schedule_fit` and `performance.schedule_late` (the two cases above) to
     LLR-5829.2, within its threshold. The implementation is free, for example a working-day
     index instead of the day loop, or a candidate start that jumps back by the overshoot.
  2. Bound the fit search in LLR-5826.2 as LLR-5826.5 is bounded. Search at most `SCAN_BACK`
     working days below the latest start that ignores the slots. If none fits, the first day
     (which fits) is the latest start.
  3. Add a timed `size_of` case: 32 steps × 5,000 finished stages within 0.1 s.
     - Interface I-P1-7: append `Finished.words: frozenset[str]`, computed once by
       `finished_stages`, so `size_of` does not fold every history name per keystroke.
  4. Note for P2: P1's thresholds are not a per-keystroke budget.

### E3-P1-5 — MAJOR · design-gap — the P2 `alt` keys need P1's line anatomy (one grammar), or `alt+0` types `Fase 2` as size 2
- **Where:**
  - the interface `interfaces.md` §P1→P2: P1 exports no line-level helper;
  - P2's LLR-5845.2–.4 (`incP2/01-requirements.md:562-575`) and slice row 5 (`:864`,
    `size_line`, `solo_line`), which re-implement the grammar.
- **Evidence:** the round promised «alt+0 se lo quita (vuelve a ~)» (`round.html`).
  - **`alt+0`:** P2's rule removes the trailing size (`keys_on_line.alt0_drops_size`:
    `Lanzamiento 2` → `Lanzamiento`). On the owner's own case, `Fase 2 5d` becomes `Fase 2`,
    which P1 reads as `('Fase', 2)` typed (run, § Checks run, 4). That is the opposite of «size
    from history», and exactly the case R-OWN-8-1 settled.
  - **`alt+<n>`:** P2's "last word when it is digits with an optional `d` or `w`" differs from
    P1's size word, which also takes `D`/`W` and has the 1–4 digit bound.
    - `QA 2W` + `alt+3` gives `QA 2W 3`, the name `QA 2W`.
    - `Fase 2 ~` + `alt+5` gives `Fase 2 ~ 5`, the name `Fase 2 ~`.
  - **`alt+s`:** P2 removes "`! `", but P1's marks also take `!!`, `!|` and `|!`. On `!! QA`,
    `alt+s` leaves the line solo.
- **Proposed ruling:** P1 exports one pure helper over a raw editor line, for example
  `plan.line_parts(line) -> LineParts(kind, marks_span, name_span, size_span)`.
  - `size_span` covers a trailing size word or `~`.
  - The spans are column ranges, so P2 edits text in place.
  - It is the same code `read_plan` uses (engineering rule 7). Add an LLR and examples under
    HLR-5820, and a graph node.
  - Interface I-P1-8 goes to the conductor. P2's LLR-5845.2–.4 re-base on it:
    - `alt+0` writes ` ~` in place of the size when the remaining name would end in a size word
      or a size attempt, else it drops the size;
    - `alt+<n>` replaces a trailing `~` too;
    - `alt+s` removes every `!` of the marks.

### E3-P1-6 — MINOR · design-gap — the `board` rung matches the board by its display name, and names repeat
- **Where:** LLR-5823.4 and `size_of(step, finished, board_name)`; `e1-notes.md:97` («P2 should
  pass a board name unique among the boards» — no requirement holds P2 to it).
- **Evidence:** the registry makes ids unique, not names (`boards.py:327`, `:433`, `:454`; no name
  check). Two boards both named `Desarrollo` pool their finished stages in the `board` rung.
- **Proposed ruling:** the triple carries a board key, `(key, name, Board, Calendar)`, where the
  key is the registry id, or the path for an unlisted board.
  - `Finished` gains `board_key`, and `size_of` matches on it.
  - `Finished.board` stays the painted name.
  - Alternatively, add an LLR that P2 passes the registry id as the name. The first is cleaner.

### E3-P1-7 — MINOR · design-gap — "each board's own calendar" holds holidays only from last year to 8 years ahead
- **Where:** LLR-5822.1 (`01-requirements.md:416-421`), LLR-5826.5 (the 520-day search back),
  and plans beyond 2034.
- **Evidence:** `models.board_calendar` builds holidays for `today.year − 1 … today.year + 8`
  (`models.py:2611-2616`, `2631-2632`). Run: `2024-12-25 in False | 2025-12-25 in True | min
  2025-01-01 max 2034-12-25`.
  - A stage finished in 2024 counts its holidays as working days.
  - A late plan's "should have started" can reach before 2025 without holidays.
- **Proposed ruling:** accept it, since history older than last year is rare and the bias is a few
  days. State it in LLR-5822.1's text ("the holidays the board calendar holds") so the figure is
  not over-claimed. No code change.

### E3-P1-8 — MINOR · design-gap — LLR-5829.1's equality threshold cannot hold for `records.stages`
- **Where:** LLR-5829.1 (`01-requirements.md:654-662`), TC-6763/1.
- **Evidence:** `plan_records` mints fresh ids (`models._new_id`, `uuid4`), so two runs never
  compare equal. The threshold says `records.stages` "come out equal".
- **Proposed ruling:** compare the records with `id` and `stage` masked, and each task's `stage`
  as its stage's index. Keep LLR-5827.2's pattern and uniqueness checks for the ids.

### E3-P1-9 — MINOR · impl — amended canon rows use "…" and "(the rest unchanged)"
- **Where:** `01-requirements.md:769` (LLR-5701.3) and `:771` (LLR-5706.2).
- **Evidence:** the canon replaces a row's text in place. An ellipsis would land in
  `REQUIREMENTS.md` (compare the full texts at `REQUIREMENTS.md:1755`, `:1787`).
- **Proposed ruling:** write both amended rows in full.

### E3-P1-10 — MINOR · design-gap — "the shipped stage loader" is ambiguous where the amended loader is meant
- **Where:** LLR-5827.4 (`:614-617`), LLR-5822.5 (`:437-443`), HLR-5827.
- **Evidence:** the shipped loader drops `solo`, which is the baseline's own example
  (`graph-baseline-P1.cw.md` `normalise_stage_entry`). So "read back unchanged by the shipped
  loader" fails for the solo `QA` record on purpose. The examples were computed with the amended
  mirror (`compute_examples.py:103-111`).
- **Proposed ruling:** write "the stage loader (as amended by LLR-5828.2)" wherever the amended
  rule is meant.

### E3-P1-11 — MINOR · design-gap — an open solo stage past its end holds no slot
- **Where:** LLR-5825.5 (`:543-550`, "an end on or after TODAY").
- **Evidence:** a solo stage still `active` today whose end was last week (overdue) is left out,
  so the new plan's `! QA` starts today over it. US-P1-3 says «never overlaps another solo
  stage»; the owner's words are «algunas fases no siempre pueden traslaparse».
- **Proposed ruling:** an `active` solo stage whose end is before TODAY holds the slot from its
  start through TODAY. A `planned` one past its dates holds none.
  - Add an example row to `busy_solo.edge`.
  - If the conductor prefers the round's rule as it is, say it on the review page. The owner saw
  only a stage inside its dates.

### E3-P1-12 — MINOR · design-gap — R-E1-P1-1 changes a number the owner saw; the review page must say so
- **Where:** R-E1-P1-1 (`e1-notes.md:15-22`), LLR-5824.1.
- **Evidence:** the round showed «el QA de Portal Globex espera 2 días hábiles». Starting today,
  `schedule.owner` has `QA` wait 3.
  - R-E1-B8-3 sets the precedent: «This is a visible change from the shot, and the review page
    says so».
  - No such line exists for R-E1-P1-1.
- **Proposed ruling:** keep R-E1-P1-1. The batch-end review page states «QA waits 3 working days,
  not 2: the plan now starts today, as the verdict said».

### E3-P1-13 — MINOR · impl — graph completeness and a shadowed name
- **Where:** `graph-P1.cw.md:156`, `:175-183`, `:228`.
- **Evidence:**
  - `schedule`'s parameter is named `busy_solo`, which shadows the module function `busy_solo`
    in `plan.py`.
  - `plan_records` lacks its edges to `_new_id` and `Task`.
  - No node or `func:` text carries the `~` rule (E3-P1-1) or the line helper (E3-P1-5).
- **Proposed ruling:**
  - name the parameter `busy`;
  - add `plan_records ──▶ _new_id` and `plan_records ──▶ Task`;
  - fold E3-P1-1, E3-P1-2 and E3-P1-5 into the graph;
  - re-lint the graph.

### E3-P1-14 — MINOR · design-gap — AT-5828's form arm is marked `full` without piloting the form
- **Where:** `02-test-cases-P1.md` row `HLR-5828/1` (full); AT-5828 («the project form's apply
  with a renamed `QA` keeps it solo», `01-requirements.md:710-713`).
- **Evidence:** card rule 4. A call of `models.apply_project_stages` is the model helper,
  `partial` by the file's own definition (`02-test-cases-P1.md:31-34`). Only TC-6762/3 pilots
  `P` → `e` → rename → `alt+s`.
- **Proposed ruling:** AT-5828's form arm reuses TC-6762/3's pilot, or the row is marked
  `partial`.
  - Every other row's mark was re-checked and holds. The engine's public calls are P1's only
    route, and the team-sync arm drives `apply_config_to_board`.

### E3-P1-15 — MINOR · design-gap — seam notes for the conductor (P2 consumes P1; nothing for P1 to change but the interface text)
These items were checked against `incP2/`. P2 owns the fixes; the conductor routes them.
- **(a) The finished stages call.** P2's graph calls `finished_stages(boards, cal)` with one
  calendar (`incP2/graph-P2.cw.md:37`, `:428`). I-P1-3 requires `(name, Board, Calendar)`
  triples, one per board.
- **(b) The phase.** P2 calls `plan_records(schedule, project_id)` without `phase`
  (`incP2/01-requirements.md:663-665`). I-P1-6 requires the first phase.
- **(c) A duplicate slot rule.** P2 has its own `solo_slots(board, project_id, today)`
  (`incP2/graph-P2.cw.md:321-327`, slice row 7 at `:866`), a second copy of P1's `busy_solo`
  rule (I-P1-4). Use `plan.busy_solo`.
- **(d) Which slot is named.** P2's wait row names «the solo slot … its would-be dates overlap»
  (LLR-5843.5, `:489-495`), and its NC rejects the first-hit label.
  - P1's `Row.behind` is the interval it starts right after (LLR-5825.2), which is the last
    hit. The two differ on `schedule.busy_chain`.
  - Proposal: P2 paints `Row.behind`.
  - P2 gets the would-be start as `add_workdays(start, −wait, cal)`.
- **(e) No day clears.** `Schedule.latest_start` is `None` when no day clears the slots
  (LLR-5826.5, `deadline.no_clear`). P2's late verdict `it needed to start <Ddd Mon D>`
  (LLR-5843.4, `:481-484`) has no `None` form.
- **(f) Stand-in numbers.** P2's stand-in examples disagree with P1's rules.
  `incP2/examples.json` `scenarios.typed` has:
  - the plan starting `Mon Dec 21` (P1: Dec 18);
  - `QA waits 5 wd` (P1: 3);
  - `Diseño … Fri Jan 1 → Fri Jan 15`, with Jan 1 (a Mexican holiday) as a working day.

  `scenarios.deadline` has `start by Thu Jan 14 (19 wd)` (P1: Tue Jan 12, 15 wd).
  `scenarios.late` has `needed to start Mon Dec 14` (P1: Dec 9).

  P2's thresholds must be regenerated from P1's engine before E4.
- **(g) The deadline as the due date.** R-OWN-8-2 (P2-owned) sets the deadline as the project's
  due date when it has none. P2 still says «a keep writes no `start_date`/`due_date`… (Q-P2-1)»
  (`incP2/01-requirements.md:71`).
  - The engine side is complete: `PlanText.deadline` is what P2 needs.
  - R-OWN-8-3 does not touch P1.

## Checks run (the runs are pasted; scratch scripts in `/tmp/e3p1-DlFT/`)

Every Python run used `HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python
-I`. The reference functions were copied from `examples/compute_examples.py:26-464` into the
scratch folder, because importing the script rewrites `examples.json`. Nothing in the worktree
was written but this file.

1. **Engine imports pull no UI module** (LLR-5829.1/2 is achievable):
   `loaded taskboard mods: ['taskboard', 'taskboard.dates', 'taskboard.history',
   'taskboard.models', 'taskboard.suggest'] · ui mods: [] 0`.
2. **Date-range edge** (E3-P1-3): pasted in the finding. Also `9999-12-31 weekday 4`, so the slot
   holds a working day at `date.max`.
3. **Timing** (E3-P1-4): pasted in the finding (4.25 s, 5.78 s, 0.643 s against 0.010 s).
4. **Grammar on R-OWN-8-1 lines** (E3-P1-1, E3-P1-5):
   `'Fase 2' -> [('Fase', 2, False)]`, `'Fase 2 5d' -> [('Fase 2', 5, False)]`,
   `'Fase 2 ~ 5' -> [('Fase 2 ~', 5, False)]`. The rest is in E3-P1-1.
5. **`Stage` objects in `project.stages`** (E3-P1-2), against the shipped `models`, with the board
   under a temp folder: `stored stages key present: False | project_stages after reload: ()`.
6. **The core rules, by reading the code and the mirror.**
   - **The slot jump** past the hit that ends last (LLR-5825.1) gives the earliest clear start.
     Every start up to that interval's end still overlaps it. All endpoints are working days, so
     a date overlap shares a working day.
   - **The fit search** from the latest start that ignores the slots finds the greatest fitting
     start, and stops at or above the first day, since the forward layout fits.
   - **`wait`** = `workdays_between(group start, start)` equals the days waited, since the group
     start is a working day.
   - **Alongside steps** start at the group start, as the round's engine does (`engine.py:714`,
     predecessors shared with the step above).
7. **Textual line split** (LLR-5820.1): an edit through `Document.replace_range` with `\u2028` and
   `\x0b` gives `'QA 2\nLanz\nZ\nX' 4 ['QA 2', 'Lanz', 'Z', 'X']`. The editor rows equal
   `text.splitlines()`, as claimed.
8. **The form payload carries no `solo` key** (`modals.py:1677-1680`, `:1931-1935`), so
   LLR-5828.5's "payload stage with no `solo` key takes the stored one by id" is the live path.
   The only other stage writers are `app.py:7052` (new project, through `normalise_stages`) and
   `team_sync.py:291-297` (`from_dict`). Both carry `solo` through `normalise_stage_entry`.
9. **The board calendar's holiday window** (E3-P1-7): pasted in the finding.

## Checks not run, and why

- **No E4 test or graph lint was run.** No code exists at E3, and the graph is unchanged by this
  review.
- **The timings are from the reference day-loop engine** on this Linux machine, not from
  `plan.py`, which does not exist yet.
  - They show the requirements' cases do not bound the worst case. They do not show what a
    smarter implementation would take.
  - Windows CI is expected to be slower.
- **Typing `~` on the owner's Windows Terminal and on kitty with the latam layout was not
  checked.** On some Spanish layouts `~` is an AltGr dead key. P2 and E5 own key delivery, and the
  owner's Windows pass confirms it.
- **The P2 seam items (E3-P1-15) were checked against P2's text only.** P2's own E3 reviewer owns
  their full review.
- **Hostile names** (bidi controls such as U+202E, zero-width characters) in step names and task
  titles survive `strip_controls`, as they do in the shipped stage form (`clean_stage_name`). No
  new risk was found, and no paint run was made: P1 paints nothing.
