# E1 notes — incP2, the Plan view (batch 2026-12-18-batch-01)

Author: E1/E2 for P2 (Claude, Opus 5.5). Deliverables in this folder: `01-requirements.md`
(13 HLR, 67 LLR = 80 requirements), `examples/compute_examples.py` + `examples/examples.json`,
`graph-baseline-P2.cw.md`, `graph-P2.cw.md`, `02-test-cases-P2.md`, this file. Nothing was
written outside `incP2/` except throwaway folders under `/tmp`.

## 1. Rulings proposed (R-E1-P2-n)

| id | ruling | reason |
|---|---|---|
| R-E1-P2-1 | **`alt+7`, `alt+8`, `alt+9` are dropped**; the key line reads `alt+1…6 Size` (the approved shot read `alt+1…9`). Larger sizes are typed (`8`, `2w`). | On Windows Terminal (legacy `ESC <digit>`, WT 1.24 answers no kitty flags) Textual 8.2.8 reads `ESC 7/8/9` as `¶`, `•`, `ª` (`_ansi_sequences.py:384-394`); the shipped `modals._unshadow_alt_digits` (LLR-4203.16) removes only `ESC 0`…`ESC 6`. Extending it is a one-line change in `modals.py`, outside P2's four files. If the conductor prefers the owner's `alt+1…9`, the alternative is to move that line to P0 or P2's budget (trade-off: a macOS WezTerm Option+7/8/9 no longer types `¶ • ª`; on a Spanish or latam keyboard `ª` is typed directly, not through `ESC 9`). |
| R-E1-P2-2 | `p` is a global, palette-only seat key (as `p` is today) that **says** why it does nothing outside the kanban (`copy.refuse_not_kanban`), rather than a kanban-scoped silent no-op. | The story says "from the kanban"; a key that silently does nothing in the gantt reads as broken. |
| R-E1-P2-3 | The planned project is the **focused** project, else the **selected card's**; there is no first-project fallback (`present_project_id` has one). | A fallback would silently plan a project the owner did not point at. |
| R-E1-P2-4 | After a keep the Plan closes onto the **gantt focused on the project** (shot `kept`), and the kept text stays the project's draft, so `u` then `p` brings the text back to adjust. | The approved shot; one line of state; symmetric with `esc`. |
| R-E1-P2-5 | A keep appends the records directly, stamps one `created` for all new tasks, writes **once** with `save_atomic`, and appends **no** `history.jsonl` line. | The template insert's precedent (LLR-4301.3, `_on_template_picked`); `Board.add_task` would write `1 + T` times (the brief: "the board file written once"). |
| R-E1-P2-6 | `u` removes the kept stage and task **ids** (not a snapshot restore), so a form edit made after the keep (which pushes no undo entry, HLR-5706) survives; no orphan clearing — `task_stage` already reads an unknown id as no stage (LLR-5701.4). | "One undo removing exactly what was added." |
| R-E1-P2-7 | Tones within the colour budget, deviating from the round's prototype: the hint row `mut` (prototype: accent), `▼`/`┊`/`deadline` chip `bright` when it fits and `over` when short (prototype: accent / over), the wait `┄` in `soon` (prototype: orange), the solo `!` in `hd` (prototype: orange). | HLR-201: the accent paints focus roles only; orange is a project hue (identity), `soon` is the stage gantt's delay tone (`┅`, LLR-5722.3). |
| R-E1-P2-8 | The foot's overflow row counts **every** row not drawn. | The round's prototype counted only the WHERE rows and dropped THE BOARD and HOW TO WRITE IT silently (fail loud). |
| R-E1-P2-9 | The field is capped at **20,000 characters** (an edit past it is refused with a notice) and a paste is cleaned (`strip_controls`, CR → LF). | Hostile size and control characters; bounds P1's per-keystroke reading. |
| R-E1-P2-10 | The Plan composes its own `Ribbon` and `StatusLine` and runs its own 1 s interval for the clock. | `App._tick` updates `self.query("#ribbon")`, and an App query resolves on the **default** screen (`textual/app.py:941-943`, `_get_dom_base`), so a pushed screen's ribbon would freeze. |
| R-E1-P2-11 | Every Plan renderer returns a Rich `Text` built from pieces (census-inert: a `-> Text` function in a censused module whose returns are `Text()`/`assemble`); `views.py` gains `gantt_field_text`/`gantt_ruler_texts` (the shipped ground and ruler as `Text`, app glyphs only) and the public `stage_cells` (the one bar drawing with a `fill`). No new `EXEMPT` entry in `tests/test_markup_census.py`. | The markup census walks every module that imports Textual (`plan_view.py` does); a stored name must never meet a parser (HLR-401). |
| R-E1-P2-12 | `ctrl+s` refuses more than 32 stages (`copy.keep_too_many`) instead of letting `normalise_stages` cut silently. | `models.STAGES_MAX = 32`; a silent cut loses typed steps. |
| R-E1-P2-13 | A board changed on disk while the Plan is open: the keep writes the board as this window holds it (HLR-2409, the last save wins); no merge, no new notice. | The brief: "the existing conflict rule". The open-twice warning (HLR-2409) is the shipped guard. |

## 2. Interface changes proposed (to the conductor; nothing changed alone)

- **IP-1 (P1, needed).** `Step.task_lines: tuple[int, ...]` (the line numbers of `Step.tasks`,
  same order) and `PlanText.deadline_line: int | None`. P2 draws each task's run and the deadline
  mark on its own line's row (LLR-5842.3, .4) and reads back the cursor line by kind
  (LLR-5843.3); without these, P2 would re-parse `- task` and `by <day>` — a second grammar seat.
- **IP-2 (P1, cost assumption).** `read_plan` linear in the text (the Plan caps it at 20,000
  characters) and `size_of` linear in the finished list; P2's budget is 0.25 s per keystroke on
  the 500-task board (LLR-5842.8, `perf`), the second fastest of 3. `finished_stages` is called
  once per Plan opening, never per keystroke.
- **IP-3 (P1, optional).** `busy_solo` entries as `(start, end, label)` and `Row.waited_for:
  str | None`. Without it P2 names the blocker by overlap of the would-be dates (the mirror does
  so, LLR-5843.5).
- **IP-4 (P1, needed).** `plan_records(schedule, project_id, phase)` returns the stages as stored
  dicts (`id, name, start, end, state, closed, solo`, the input `normalise_stages` takes — the
  project holds `list[dict]`) and the tasks with `phase` = the board's first phase (the pinned
  signature has no phase; `Task`'s default `Backlog` need not be a phase of the board), `stage` =
  its stage's id, `start_date`/`due_date` = its stage's dates, `created` None (P2 stamps).
- **IP-5 (P1, confirm).** `Row.wait` counts the working days from the would-be start to the start;
  P2 draws `┄` from `dates.add_workdays(start, -wait, cal)` to the cell before the start.
- **IP-6 (P0, needed for the shots).** The toast and the counter must reach a pushed full
  screen's own `Ribbon(id="ribbon")` / `StatusLine(id="statusline")`: query `self.screen` first,
  the default screen otherwise. An App query resolves on the default screen (`_get_dom_base`), so
  while the Plan is open neither would show — the approved shots show the counter on the Plan.
- **IP-7 (conductor, owner table).** Shared `app.py` functions this increment edits, to add to
  the table: `check_action` (P2 adds `PlanView` to the seat holders; P0 may add `y`),
  `action_undo` (P2 adds the `plan` branch), `__init__` (P2 `plan_drafts`; P0 the tray). P2 does
  not touch `_tick` or `notify`.
- **IP-8 (conductor, README).** P2 replaces only the row `` | `p` / `P` | Projects | … `` with
  `seat.readme_rows` (two rows).

## 3. Open questions for the owner (only what code and the verdict cannot answer)

- **Q-P2-1 — the deadline and the project's dates.** A keep with `by mar 26` stores the stages;
  should it also set the project's due date (and its start)? The kept shot shows `no due` on the
  project row. Proposed: no — the stages hold the dates (scope "Not in").
- **Q-P2-2 — quitting with a draft.** Drafts live for the session only (his choice). `q` quits at
  once, and with Caps Lock on `shift+q` (the new `Q`) types `q`. Should quitting ask first while a
  Plan draft waits? Proposed: no change in this batch (risk R-3 below); a quit guard would be a
  new behaviour.
- To tell him (not a question): the key line shows `alt+1…6` instead of the shot's `alt+1…9`
  (R-E1-P2-1), and four tones differ from the round's prototype to meet the colour budget
  (R-E1-P2-7).

## 4. Findings on existing canon and tests

- Canon amended in `01-requirements.md` ("Amended or superseded"): LLR-5604.1, LLR-5607.1,
  LLR-5607.3, LLR-5624.5, LLR-5704.1, LLR-5704.8, LLR-5708.2 (`p` → `Q` for the new-project
  form; the lens's board-wide list gains `Q` and `p`'s verb `Plan`), LLR-5722.2 (the one bar
  drawing takes a fill). None superseded.
- HLR-1603 (the help's pinned global keys visible without scrolling): with `p Plan` and
  `Q New proj` the pinned line keeps its rows at widths 36–76 and 116–192 but grows from 2 to 3
  rows at an inner width of 96 (`help_global.rows.96`). LLR-5851.2 pins the visibility at 80×24
  and 118×30; E3 should check the help's layout at the width giving a 96-cell inner line.
- Shipped tests that press `p` for the new-project form (E4 changes each to `Q`):
  `tests/stages_fixture.py:232`, `test_app.py:175, 312`, `test_date_echo_app.py:129`,
  `test_date_echo.py:146`, `test_edit_window.py:489`, `test_modal_keys.py:400, 500`,
  `test_project_order_app.py:1031`, `test_project_tags_app.py:157`,
  `test_team_country_app.py:170`, `test_team_country.py:537, 549, 555, 566`; to check (the
  press may be inside the `H` dialog): `test_report_export_app.py:311, 330`. Law tests:
  `test_keymap.py:66` `GLOBAL_ACTIONS` gains `plan`; `test_project_tags.py:329-334` asserts
  `p` → `add_project` (LLR-5607.3, amended).
- The repository has no `CLAUDE.md` or `AGENTS.md` at its root (the brief names them); the laws
  applied are the law-guard tests and the README.
- `views.py`'s own `today {today:%a} …` ruler labels use `strftime` (`views.py:3851, 9136,
  9461`); the Plan uses the locale-free `entries.day_label` instead. Not changed (outside the
  slice; a Windows Spanish locale would show `vie` there only if Python set the locale, which it
  does not by default).

## 5. Risks

- **R-1 — P1 drift.** Every dated example comes from the mirror. If P1's ladder, rounding, start
  day (the mirror starts on the first working day after TODAY) or backward search differ, the
  values move; the formats and keys do not. E3 re-runs `compute_examples.py` (it imports
  `taskboard.plan` when present).
- **R-2 — P0 seam.** Without IP-6 the Plan shows its clock but no toast or counter.
- **R-3 — Caps Lock.** `Q` (New project) and `q` (Quit) swap under Caps Lock; `q` quits without
  asking and the session's drafts are lost (Q-P2-2).
- **R-4 — the count.** 80 requirements, at the commission's mark. If the conductor splits, the
  boundary the owner can see is the view (HLR-5840..5847, 5851, 5852) and the keep (HLR-5848..
  5850).
- **R-5 — real-terminal alignment.** The glyph law (LLR-5841.7) is checked by `cell_len` and
  East Asian Width; E5 must still capture the Plan in kitty and the owner in Windows Terminal
  (COMMISSION "Capture honesty"). Every glyph of `glyphs` is N, Na or A (several are A:
  `◆ ┣ ━ ┫ ┄ ▼ ┊ ● ─ ┤ ← → … ┃ ┆ · ▲`), narrow in WT and kitty, wide only in a CJK-ambiguous
  setting.

## 6. Checks run, with their output

1. **The examples** (throwaway HOME, the worktree's package):
   ```
   $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-18-batch-01/incP2/examples/compute_examples.py
   taskboard: /home/javierg/github/taskboard-wt/b8/taskboard/__init__.py
   engine: mirror (P1's plan.py absent; interfaces.md §P1→P2 + COMMISSION US-P1-1..4)
   wrote /home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01/incP2/examples/examples.json
   ```
   The script asserts every `glyphs` entry is 1 cell and N/Na/A, the fixture has no holidays,
   TODAY is a Friday, and the widths sum to each screen width.
2. **Key delivery** (Textual 8.2.8 `XTermParser`, after `import taskboard.modals`;
   `examples.json` `key_delivery`):
   ```
   p ['p'] ['p']            Q ['Q'] ['Q']            ctrl+s ['ctrl+s'] ['ctrl+s']
   escape ['escape'] ['escape']                      enter ['enter'] ['enter']
   alt+0..alt+6 ['alt+<d>'] ['alt+<d>']              alt+s ['alt+s'] ['alt+s']
   alt+7 ['pilcrow_sign'] ['alt+7']   alt+8 ['bullet'] ['alt+8']   alt+9 ['ª'] ['alt+9']
   ```
   (legacy form first, kitty `CSI u` second.) Textual's raw table, before the shipped unshadow:
   `"\x1b1": "¡"` … `"\x1b7": "¶"`, `"\x1b8": "•"`, `"\x1b9": "ª"`, `"\x1b0": "º"`
   (`_ansi_sequences.py:384-394`); after it only `\x1b7..9` remain.
3. **The help's pinned line** (`modals.global_lines`; `help_global.rows`): shipped → after,
   rows at widths 36: 8→8, 40: 7→7, 56: 4→4, 60: 4→4, 76: 3→3, **96: 2→3**, 116: 2→2, 156: 2→2,
   192: 1→1.
4. **The App query base** (`textual/app.py:941-943`): `_get_dom_base` returns
   `self.default_screen` — the reason for R-E1-P2-10 and IP-6.
5. **Extraction of earlier graphs (E2 step, not a gate).** Throwaway copy
   `/tmp/p2-clone-WZxh` (`cp -r taskboard`, `git init` there), marks and extraction with
   incG1's and incG3's prototype graphs, layered:
   ```
   $ python codewire_marks.py --repo /tmp/p2-clone-WZxh --layered --graph incG1/graph-proto-G1.cw.md --graph incG3/graph-proto-G3.cw.md
   (missing: ProjectModal.BINDINGS, TaskboardApp.PeopleDirectory._saved, Person, KEYMAP — no def)
   $ python codewire_extract.py ... --path taskboard/views.py --path taskboard/app.py --path taskboard/keymap.py --out /tmp/p2-clone-WZxh/extract
   marks=38 graph_nodes=76 calls=56 findings=167 parse_failures=0
   ```
   Ruled on the nodes this increment keeps: `_stage_cells` (incG3 named its input `axis` and
   made `today` required; the code has `ax`, `today: date | None = None`) → the baseline follows
   the code; `KEYMAP` is a tuple (no def) → an entity, not a node. The other 165 findings are
   outside P2's slice (unannotated parameters, modals/people nodes cut by `--path`).
6. **Lint** (`/home/javierg/github/code-wire/tools/codewire_lint.py`):
   ```
   $ codewire_lint.py graph-baseline-P2.cw.md
   not read=0 nodes=18 entities=4 edges=12
   $ codewire_lint.py graph-P2.cw.md
   not read=0 nodes=45 entities=8 edges=60
   ```
7. **Trace** (mid-batch, from the repository root):
   ```
   $ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-18-batch-01/incP2/01-requirements.md --tests tests
   trace_check: 3 US, 86 active requirements (0 withdrawn), checks run: US, CASE, TEST, EVID, 74 gap(s)
   ```
   US 0, CASE 0, EVID 1 (no `04-validation.md` yet), TEST 73 (the new ids; their tests do not
   exist). Seven HLRs (5840, 5842, 5845, 5846, 5848, 5851, 5852) show no TEST gap only because
   their traceability lines name shipped canon ids that existing tests name — not real coverage.
   The 86 include the 6 amended canon ids the requirements table lists.
8. **The new-project presses** (`grep -n 'press([^)]*"p"[,)]' tests/*.py`): the list in §4.

## 7. E3 status of these notes (corrector, 2026-12-18)

The notes above are kept as written at E1. These changed at E3 (`00-e3-rulings.md`,
`e3-corrections.md`):

- **R-E1-P2-4, R-E1-P2-5, R-E1-P2-6, R-E1-P2-12, R-E1-P2-13** moved to P3 with the keep
  (R-E3-B8-1). R-E1-P2-12 is withdrawn there: P1 refuses a 33rd stage line as a problem
  (E3-P2-7).
- **R-E1-P2-10** (the Plan's own 1 s interval) is superseded by E3-P2-13: the shared `_tick`
  updates the top screen's ribbon, and the Plan runs no interval.
- **R-E1-P2-9** stands. The preview now runs after 120 ms without a key (R-E3-B8-6), not on
  every keystroke.
- **IP-2** (0.25 s per keystroke) is superseded by R-E3-B8-6: the preview ≤ 0.10 s, the second
  fastest of 5, on Linux and windows-latest; P1's share ≤ 0.05 s.
- **IP-3** is answered by P1: `(start, end, label)` intervals and `Row.behind` (I-P1-4, I-P1-5).
- **IP-6** is resolved by I-P0-3 (amended): the Plan yields `Ribbon` + P0's `StatusRow`, with
  no `y` hint.
- **IP-8** is superseded by R-E3-B8-2: P3 puts the `p`/`Q` rows in PR #12's `## Keys` table.
- **Q-P2-1** is answered by R-OWN-8-2 and **Q-P2-2** by R-OWN-8-3; both are P3's.
- **R-1** (P1 drift) is closed: the script now executes P1's mirror, and the values agree with
  P1's (start Fri Dec 18, QA waits 3, Jan 1 a holiday). **R-3** (Caps Lock) is answered by
  R-OWN-8-3 in P3. **R-4** (the count) is resolved by the split: P2 holds 64 requirements.
- §4's list of tests that press `p` for the new-project form is P3's to change (it binds `Q`),
  plus `tests/test_emoji_picker.py:214` (E3-P2-18).
