# Batch-end canon fold — batch 2026-12-17-batch-02

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten to their new truth. The batch's three increments are folded in the order
they ran (incS1, incS2, incS3), each with its HLRs in id order and then its LLRs in id order,
after the rows of `2026-12-11-batch-02`. The new row count matches each increment file's own
`## 7. Counts` / `## 8. Counts` section (9 HLR + 39 LLR = 48; 9 HLR + 38 LLR = 47;
9 HLR + 37 LLR = 46).

## Counts

- Rows added: 141 (48 incS1, 47 incS2, 46 incS3)
- Rows amended: 25 unique (incS1: 1 — HLR-604; incS2: 2 — LLR-4301.2 and LLR-2503.2;
  incS3: 23, HLR-604 counted again from incS1 plus 22 further rows)
- Rows superseded: 0

The 141 added statements are the increment files' statements verbatim, including the E1/E3/E5
amendments (for example LLR-5655.6, LLR-5656.4, LLR-5664.5, LLR-5667.4 and LLR-5678.4 added by
the E5 save-failure and start-only-milestone rulings, and LLR-5657.3's CR/LF/CRLF → space rule
from R-E2-1). No added statement holds a literal `|`, so none needed escaping.

## Amended rows

Old and new text are the changed clause with its surrounding words; the whole statement of each
row is in `REQUIREMENTS.md`.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-604 | … by the +/- bump or by saving dates in the editor … under flag nothing else moves and the toast names each worsened overlap … shall say what happened in a toast that names what moved … | … by the +/- bump, by saving dates in the editor, by Enter in the when strip (`d`), or by `w`/`W` … under flag nothing else moves and the status line names each worsened overlap … shall say what happened in a status-line outcome that names what moved … | incS1 §9 — LLR-5655.1/LLR-5656.1: the strip's Enter and `w`/`W` join the one cascade; incS3 table — LLR-5677.1: the move outcome moves to the status line |
| LLR-4301.2 | When a task is added through the task editor (`a`, a title, `alt+s`), … | When a task is added through the add strip (`a`, a line, Enter) or the task editor (`a`, `⇥` or `e`, a title, `alt+s`), … | incS2 table — LLR-5664.1: `a` opens the add strip and Enter creates through `Board.add_task` |
| LLR-2503.2 | … (the app passes self.people for a and e); … | … (the app passes self.people when `TaskModal` opens from the add strip's `⇥` and for `e`); TaskModal.__init__ shall also take optional `initial_title`, `initial_due` and `initial_project` defaulting to None for a new task; … | incS2 table — LLR-5666.1: `a` no longer opens `TaskModal`; `⇥` opens it and the prefill keywords are added |
| LLR-202.2 | Ribbon.update_clock shall draw the local time bold bright, each city's name mut and its time hd; .modal-title … | Ribbon.update_clock shall draw the local time bold bright, each city's name mut and its time hd; the status line shall draw its outcome in `ink` (#e6edf3) and its ` · u undo` suffix in `mut` (#8b98a5), with no `#2dd4bf` accent, `#f43f5e` over or `#fbbf24` soon span on the `#0b0f17` statusbar; .modal-title … | incS3 table — LLR-5671.4: new status line in the same docked statusbar |
| HLR-206 | … shall post a short notification reading `<title> done · kept on the gantt · u undo` — … | … shall put `<title> done · kept on the gantt` on the status line through `say_outcome(..., undo=True)` — … | incS3 table — LLR-5677.2: the outcome moved from toast to status line |
| LLR-206.1 | … call notify with the message of HLR-206, the title passed raw (not escaped) with markup=False. | … put the message of HLR-206 on the status line through `say_outcome(..., undo=True)`, the title passed raw (not escaped), showing no notice. | incS3 table — LLR-5677.2: the outcome moved from `notify` to `say_outcome` |
| HLR-310 | … and a ] that caused it shall post the notification ‹title› done · counted in the ✓ rail · u undo with markup off. | … and a ] that caused it shall put ‹title› done · counted in the ✓ rail on the status line through `say_outcome(..., undo=True)`, showing no notice. | incS3 table — LLR-5677.2: `counted in the ✓ rail` moved to the status line |
| LLR-310.1 | … else the row above, and notify; … the notification is f"{title} done · counted in the ✓ rail · u undo" with markup=False. | … else the row above, and put the outcome on the status line through `say_outcome(..., undo=True)`; … the outcome text is f"{title} done · counted in the ✓ rail" passed to `say_outcome(..., undo=True)` (which appends ` · u undo`). | incS3 table — LLR-5677.2: `counted in the ✓ rail` moved to the status line |
| LLR-502.1 | … saving and notifying markup=False "‹waiter› waits on ‹pred› · u undo" / "‹waiter› no longer waits on ‹pred› · u undo"; … | … saving and putting "‹waiter› waits on ‹pred›" / "‹waiter› no longer waits on ‹pred›" on the status line through `say_outcome(..., undo=True)`; the refusal stays a warning notice; … | incS3 table — LLR-5677.4: link outcomes moved |
| LLR-505.3 | … and notify markup=False, timeout 30 s, "Links migrated: N task(s) · backup ‹basename› · u undo" (real singular and plural); … and notify "Links migration undone — the old links now read as waits"; … | … and put "Links migrated: N task(s) · backup ‹basename›" on the status line through `say_outcome(..., undo=True)` (real singular and plural); … and put "Links migration undone — the old links now read as waits." on the status line through `say_outcome(..., undo=False)`; … | incS3 table — LLR-5677.5/LLR-5678.1: migration outcome and undo confirmation moved |
| LLR-601.2 | … save, refresh and notify the set or clear toast of §1.6 (markup=False, … | … save, refresh and put the set or clear text of §1.6 on the status line through `say_outcome(..., undo=True)` (… | incS3 table — LLR-5677.3: milestone outcomes moved; refusal stays a warning notice |
| LLR-602.1 | TaskboardApp._notify_folded shall, for a milestone that ] leaves drawn, notify the reached toast of §1.6, and for any other finished task notify that it is done and kept on the gantt (HLR-206). | … put the reached text of §1.6 on the status line through `say_outcome(..., undo=True)`, and for any other finished task put that it is done and kept on the gantt (HLR-206) on the status line through `say_outcome(..., undo=True)`. | incS3 table — LLR-5677.2: the reached and kept outcomes moved |
| LLR-604.2 | It shall toast the move on the toast ladder (§1.3): … then · u undo · m change for this move, narrowing per the ladder. … and the toast carries no cascade clause. | It shall put the move on the status line through `say_outcome(..., undo=True)` on the toast ladder (§1.3): … then · m change for this move, narrowing per the ladder, and `say_outcome` appends ` · u undo` after the trailing `m` key (the key order `… · m change… · u undo`). … and the outcome carries no cascade clause. | incS3 table — LLR-5677.1/LLR-5675.2: the ladder drops its `u undo` key and `say_outcome` appends the suffix after the trailing `m` key (Q3) |
| LLR-604.3 | … and toast on the toast ladder only when the cascade moved other tasks … A save that changes no date plans nothing, pushes nothing and toasts nothing. | … and put the outcome on the status line through `say_outcome(..., undo=True)` on the toast ladder only when the cascade moved other tasks … A save that changes no date plans nothing, pushes nothing and shows no outcome. | incS3 table — LLR-5677.1: the editor's cascade outcome moved; its silence when nothing else moved stays |
| LLR-604.4 | … replacing the undo entry and refreshing the toast with the new mode's outcome. Otherwise m shall refuse with the toast m re-applies … | … replacing the undo entry and refreshing the status line with the new mode's outcome. Otherwise m shall refuse with the notice m re-applies … | incS3 table — LLR-5677.1: `m`'s refreshed outcome moved; its no-re-apply refusal stays a notice |
| LLR-605.3 | … and notify the conversion toast (markup=False, timeout 30 s, · K no longer eligible when K > 0); … and notify the undo toast; … | … and put `Milestones: N converted` on the status line through `say_outcome(..., undo=True)` (` · K no longer eligible` when K > 0, naming the backup); … and put the undo confirmation `Milestone conversion undone — the tasks are back as they were` on the status line through `say_outcome(..., undo=False)`; … | incS3 table — LLR-5677.5/LLR-5678.1: the conversion outcome and milestone undo confirmation moved; `0 converted`, `Not now` and failure notices stay |
| HLR-605 | … record the mark and save atomically, say so naming the backup, and let u revert the conversion as one step (the mark stays); … | … record the mark and save atomically, put the conversion outcome on the status line through `say_outcome(..., undo=True)`, naming the backup, and let u revert the conversion as one step (the mark stays), putting `Milestone conversion undone — the tasks are back as they were` on the status line without ` · u undo`; … | incS3 table — LLR-5677.5/LLR-5678.1: conversion and undo outcomes moved to the status line |
| HLR-1103 | … shall toast ONE line naming the task whose change came back — markup=False — alongside the existing save and refresh; the whole-cascade, milestones and migration branches keep their current behavior. | … shall put ONE line on the status line naming the task whose change came back through `say_outcome(..., undo=False)`, alongside the existing save and refresh; the other branches' outcomes follow LLR-5678. | incS3 table — LLR-5678.1: the undo confirmation moved, with no suffix |
| LLR-1103.1 | … shall notify ONE line naming the task — the literal pinned at the increment, markup=False — before its save and refresh; the other branches and the stale-skip stay exactly as shipped. | … shall put ONE line on the status line naming the task — the literal pinned at the increment — through `say_outcome(..., undo=False)` after its save and refresh; the other branches' outcomes follow LLR-5678 and the stale-skip stays exactly as shipped. | incS3 table — LLR-5678.1; LLR-5678.4 (E5 R-E5-1): the confirmation follows a successful save so a failed save leaves the line unchanged |
| LLR-5015.2 | When a date move's message is shown for a task in a project, … | When a date move's outcome is shown on the status line for a task in a project, … | incS3 table — LLR-5677.1: the move-message placement moved to the status line |
| LLR-5015.3 | The system shall render the before/after dates in the toast as ends <Mon> <D> (_md), or no due when there is none. | The system shall render the before/after dates in the date-move outcome on the status line as ends <Mon> <D> (_md), or no due when there is none. | incS3 table — LLR-5677.1: same message, new seat |
| LLR-5015.5 | The system shall keep the message within the view width via the shipped fit (the toast row is never wider than its width), the ends segment may be cut by fit with …, and no new ladder rung is added. | The system shall keep the move outcome within the status line's outcome room (screen width - 11, i.e. content width - 9) via the ladder's fit, with the final rendered line obeying the content-width cut of LLR-5675.2 (the suffix kept whole), the ends segment may be cut by fit with …, and no new ladder rung is added. | incS3 table — LLR-5677.1/LLR-5675.2: the toast-row width clause is superseded for the final line by LLR-5675.2–.3 (status line content width and suffix kept whole); the row is amended, not superseded |
| LLR-701.3 | the C-3 toast shall fit its width at 80, 60, 40 and 24 columns and stay non-empty at 24 — the degrade-by-design the ladder's contract implies below the pinned 118/80 arms. | the C-3 move outcome shall measure its ladder against the status-line outcome room (screen width - 11, i.e. content width - 9) so it degrades before `format_outcome` cuts, and the rendered status-line line shall obey the content-width cut of LLR-5675.2 at 196, 194, 118 and 80 columns (below-80 arms remain covered by the ladder/cutter; two-cell-band examples at 118 and 80) and stay non-empty at 24. | incS3 table — LLR-5677.1/LLR-5675.2: the ladder measures against the status-line outcome room and the final line obeys LLR-5675.2 |
| LLR-2202.1 | … clear selected_task_id, focused_project_id, search_query, _undo_stack, _gantt_group, _gantt_previous, team_state, _setup_state (a setup view going back to _pre_setup_view), _last_history_error, set the label … restore the snapshot (board, id and every cleared field) … | … clear selected_task_id, focused_project_id, search_query, _undo_stack, _gantt_group, _gantt_previous, team_state, _setup_state (a setup view going back to _pre_setup_view), _last_history_error, the status line outcome, set the label … restore the snapshot (board, id and every cleared field, including the prior status line outcome) … | incS3 table — LLR-5673.2: the status line outcome joins the cleared per-board state and is restored on a failed switch |
| HLR-2202 | … the team state and the last history error; … its selection, focus, search, undo stack, setup staging and team timer — … | … the team state, the last history error and the status line outcome; … its selection, focus, search, undo stack, setup staging, status line outcome and team timer — … | incS3 table — LLR-5673.2: the status line outcome is cleared on a switch and restored on a failed open |

## Superseded rows

None — no canon row is superseded by `2026-12-17-batch-02`. (LLR-5015.5's toast-row width
clause is superseded for the final line by LLR-5675.2–.3, but its other clauses hold, so the row
is amended above rather than superseded.)

| Id | Old statement | Status now | Why |
|---|---|---|---|
| — | none | — | no row superseded |

## Status notes

Every amended row's status carries `amended by 2026-12-17-batch-02, <ids>`; rows with prior
amendment/restatement notes keep them: HLR-206 and LLR-206.1 (LED-2026-10-26), LLR-602.1
(LED-2026-10-26 and HLR-4601), HLR-604 (2026-12-10-batch-01), LLR-604.2 (2026-12-08-batch-01
and 2026-12-10-batch-01).

## Listed but not amended

- **HLR-202** — its clock, key bar, modal-title and focus clauses are unchanged; the new status
  line tones are carried by LLR-202.2's amendment (LLR-5671.4).
- **HLR-602** — the gantt drawing clauses are unchanged; `_notify_folded`'s reached/kept outcome
  is carried by LLR-602.1's amendment (LLR-5677.2). The row keeps its prior supersession
  (HLR-4601, milestone-row clause only) and chip amendment.
- **LLR-401.1 / LLR-401.2** — text unchanged; `tests/test_markup_census.py` gains the safe
  `StatusLine` sink (`Text` built by `format_outcome`, no new EXEMPT row).
- **Capture-view rows** (LLR-4404.7, LLR-5513.7, LLR-4405.7/.15, LLR-5514.8 and the capture
  warnings) — unchanged: the capture view's outcomes and refusals stay `notify` notices (Q1,
  LLR-5674.3).
- **HLR-5122 / LLR-5122.1–.4** — unchanged: `+`/`-` stay one-working-day bumps; `w`/`W` are
  new keys with their own requirements (seven calendar days). **HLR-1103 / LLR-1103.1** were
  listed in incS1 §9 as reused and are amended by incS3 above; the existing single-task undo
  branch and stale-skip stay. **HLR-5015 / LLR-5015.2–.4/.6** are reused: the strip echo's
  `ends A → B` clause (LLR-5654.3) reuses the plan-finish wording, while LLR-5015.2/.3/.5 are
  amended by incS3 for the status-line seat.

## Fold check

```
canon lines: 1409 -> 1550
HLR/LLR rows: 1381 -> 1522
rows added: 141 (S1 48 = 9+39, S2 47 = 9+38, S3 46 = 9+37; ids unique, none duplicate)
rows amended: 25 unique (HLR-604 amended by both incS1 and incS3); rows superseded: 0
added statements equal the increment files' statements verbatim: True
changed rows whose status names 2026-12-17-batch-02: True
rows not ending in ` |`: 0 (apart from the header/separator); rows whose column split is not 4: 0
rows holding a control character: 0; file ends with one newline: True
```

## trace_check

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-17-batch-02/inc*/01-requirements.md" --base 3e5cfa0 --src taskboard --canon REQUIREMENTS.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-02/incS3/01-requirements.md
trace_check: 3 US, 171 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 3 gap(s)
```

The three EVID gaps are the expected missing `04-validation.md` records; CANON is clean, and
there are no US, CASE, TEST or SLICE gaps.
