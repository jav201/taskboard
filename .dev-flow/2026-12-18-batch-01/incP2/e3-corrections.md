# E3 corrections — incP2, the Plan view (batch 2026-12-18-batch-01)

Corrector: E3 (Claude, Opus 5.5), one pass of targeted edits, no rewrite. Inputs:
`00-e1-rulings.md`, `00-e3-rulings.md` (binding; the conductor's R-E3-B8-n override the reviewer
where they differ), `interfaces.md` as amended (I-P0-3, I-P1-3/7/8), `incP2/e3-review.md`
(0 BLOCKER, 10 MAJOR, 11 MINOR), P1's `incP1/e3-corrections.md` § "For P2/P3" (a)–(n), P1's
corrected requirements and mirror, and the shipped code. Written: `incP2/` and the new
`incP3/` only. No git command changed state (`git show`/`git rev-parse` of
`origin/docs/readme-reference` were read for P3's README rows).

**Outcome:** 21 of 21 findings ruled and applied, in P2 or in P3 (R-E3-B8-1 split P2). Every
MAJOR is visible in the requirements diff and the graph diff of the increment that now owns it.
Every MINOR was fixed in place; none needed an addendum, but the addenda below carry what E4,
E5 and the review page must do.

- **P2 (the view): 64 requirements** — 9 HLR (5840..5847, 5852) and 55 LLR — plus 2 amended
  canon rows (LLR-5624.5, LLR-5722.2). It was 80 (13 HLR, 67 LLR). New: LLR-5840.6, .7,
  LLR-5841.8, LLR-5842.10, LLR-5843.6, LLR-5844.8 (TC-6867..6872).
- **P3 (keep): 34 requirements** — 5 HLR and 29 active LLR, 1 withdrawn (LLR-5849.3) — plus 7
  amended canon rows (`incP3/01-requirements.md`, `incP3/e3-corrections.md`).
- Both graphs lint `not read=0`; trace_check shows only TEST and EVID gaps for both (pasted
  below).

## The split (R-E3-B8-1)

Moved to `incP3/` with their ids: HLR-5848..5850 and their LLR/AT/TC rows, HLR-5851 (`Q`) with
its rows, the `p` → `Q` canon amendments, slice rows 11, 12, 17 and the `Q` half of row 13, and
the graph nodes `PlanView.action_keep`, `TaskboardApp.keep_plan`, the `plan` branch of
`action_undo`. `incP2/01-requirements.md` ends with § "Moved to P3", a pointer that defines no
id. P2 keeps `plan_view.py` (new), `views.py`, `app.py` (`action_plan`, `plan_drafts`,
`check_action`, and two lines each in `_tick` and `read_board_quiet`, see "For the
conductor") and `keymap.py` (`p` → Plan).

## Rulings applied, per finding

### MAJOR

| finding | ruling applied | where |
|---|---|---|
| **E3-P2-1** R-OWN-8-2 missing | Moved to P3 and applied there (due date set only when none; outcome suffixes; the undo gives back `due_before` while the date is the one written; rollback on a failed write). In P2 the "Not in" line «a keep writes no `due_date`» is gone (item (g)). | P2 `01-requirements.md` § 1 Not in. P3: LLR-5848.4, new LLR-5848.7 (TC-6900), LLR-5849.4, LLR-5850.1, .2; graph `keep_plan`, `action_undo`; examples `keep.due.*`, `undo_entry`. |
| **E3-P2-2** R-OWN-8-3 missing; "waiting draft" undefined | Moved to P3: new HLR-5860 with LLR-5860.1–.8 (TC-6904..6911), with the conductor's definition (an unkept draft that differs from what was last kept, else from the empty text the Plan opened with; the open Plan's text counts; `ctrl+q` too). P2's part: the draft entry holds the project's name (LLR-5847.3), and the draft is held on every change (LLR-5847.1, R-E3-B8-9), so the open Plan's text is always in `plan_drafts`. | P2 LLR-5845.6 (note), LLR-5847.1, .3; § Definitions *The draft*; graph `on_text_area_changed`, entity `plan_drafts`; examples `draft_key`. P3 § Definitions, HLR-5860. |
| **E3-P2-3** README changed shape on main | **R-E3-B8-2 overrides** the reviewer's points 1–2: no guard re-baseline; PR #12's `## Keys` table gets the rows; LLR-5851.3 points there. The reviewer's point 3 (the prose) is kept by default: the Key Reference cell and the Projects line also say `Q`. Applied in P3 (it owns `Q` and the README). | P3 LLR-5851.3, slice row 7, examples `readme.*` (computed from `git show origin/docs/readme-reference:README.md`, sha `77671d1`). |
| **E3-P2-4** in-app text still teaches `p` | All three strings change to `Q`; the law LLR-5851.5 (a scan of `taskboard/`) is P3's. **Deviation from R-E3-B8-1's file list:** two of the three strings are in `views.py`, P2's file, so P2 changes them (new LLR-5840.7, TC-6868, slice row 17); P3 changes `modals.py`'s. Giving `views.py` to P3 would be a fifth file. The optional "(Q adds a project)" in `copy.refuse_no_project` was not adopted. | P2 LLR-5840.7; graph `render_swimlanes`, `_kanban_matrix` (and their baselines); examples `views_hints`. P3 LLR-5851.5, examples `law`. |
| **E3-P2-5** the alt keys break the `~` escape and repeat P1's grammar | **R-E3-B8-5 / I-P1-7, items (h), (i), (k).** `alt+1…6` → `plan.with_size(line, n)`, `alt+0` → `with_size(line, None)`, `alt+s` → `with_solo(line, True)`, else `with_solo(line, False)` when the first changes nothing. `size_line`/`solo_line` are withdrawn. Item (i): a stage line with a problem is rewritten (`QA 0` + `alt+2` → `QA 2`); task, deadline and blank lines stay as they are because the helper returns them unchanged. `copy.cues` gains the `Fase 2 ~` row; `readback_none` names `~`. | LLR-5845.2–.5 (restated; 6, 4, 7, 4 arms), HLR-5845, LLR-5844.7 (7 cues, `cue_readings`); slice row 5; graph `action_size`, `action_solo` (call `[Outside: P1 plan.py]`), nodes `size_line`/`solo_line` removed; examples `keys_on_line` (20 cases), `keys_on_line_rule`, `copy.cues`, `cue_readings`. |
| **E3-P2-6** the stand-in engine drifts and cannot be regenerated | **The conductor's E3 order, item (f).** `compute_examples.py` was rebuilt: it executes P1's own mirror (`incP1/examples/compute_examples.py`, up to the line where P1's examples start, so nothing of P1's is written and no P1 rule is restated) and switches to `taskboard.plan` when it exists. The fixture is P1's round (three boards, Mexico's holidays, P1's ids and registry keys). The start day now agrees with P1's (asserted in the script): the plan starts Fri Dec 18, QA waits 3, `by mar 26` → start by Tue Jan 12 (15 wd), `by feb 26` → needed to start Wed Dec 9, 7 short. Problem messages are P1's (`Not a date: deadline "banana" — …`). The calendar-ends point is answered by P1's R-E3-B8-7 and LLR-5829.2. | `examples/compute_examples.py`, `examples.json` (regenerated, never typed); § header note; every engine-dependent value in parentheses re-read. |
| **E3-P2-7** LLR-5849.3 unreachable | Moved to P3 and withdrawn there; TC-6855 is LLR-5849.1's 33-line arm. | P3 LLR-5849.1, LLR-5849.3 (Withdrawn), examples `copy_examples.keep_33`. |
| **E3-P2-8** `latest_start = None` crashes the repaint | Item (e): `copy.no_clear` replaces `it needed to start <day>`. **R-E3-B8-9 overrides** the reviewer's "over problem row": a preview failure shows `plan preview failed: <reason>` on the Plan's status line, keeps the rows and the text, and the draft is held before the repaint. | LLR-5843.4 (+ `scenarios.no_clear`, 4/4), new LLR-5843.6 (TC-6870), LLR-5847.1 (restated), HLR-5843, HLR-5847; graph `_preview` (was `_reread`), `verdict_rows`; examples `scenarios.no_clear`, `copy.no_clear`, `copy.preview_failed`, `copy_examples.preview_failed_*`. |
| **E3-P2-9** the live cost allows typing lag | **R-E3-B8-6 overrides** the reviewer's numbers: the preview runs once after 120 ms without a key; the index is built once at opening. P2's threshold: the preview (reading + repaint, from the idle callback to the end of the repaint) ≤ 0.10 s, the second fastest of 5, on 32 stage lines against 5,000 finished stages, on Linux and windows-latest (item (l): P1's share is ≤ 0.05 s). The wrong LLR-5536 citation is gone. | LLR-5842.7 (restated: 10 idle arms + the burst arm), LLR-5842.8 (restated, 2 platforms), HLR-5842; graph `on_text_area_changed`, `_preview`; examples `scenarios.live` (now `QA final 4`, three rungs), `scenarios.burst`, `perf`, `constants.idle_ms`. |
| **E3-P2-10** other boards read twice, a FIFO opened | **R-E3-B8-8.** `readable_boards` reads through `read_board_quiet`: one read per file, regular files only. The FIFO arm is added. Item (a): one `(key, name, Board, Calendar)` per board, the calendar from the board's own settings — which `read_board_quiet` drops today, so P2 makes it keep the stored `settings` (new LLR-5844.8; a shared function, see "For the conductor"). | LLR-5844.2 (restated), LLR-5844.3 (+FIFO, 3/3), new LLR-5844.8 (TC-6871), HLR-5844; § Definitions *Readable boards*, *The index*; slice rows 7, 12; graph `readable_boards`, `read_board_quiet`, entity `[I/O: other board files]`; baseline `read_board_quiet`; examples `quiet_calendar`, `fixture.index`. |

### MINOR

| finding | ruling applied | where |
|---|---|---|
| E3-P2-11 interface drift | Fixed in place: P1's `busy_solo` (item (c)) replaces `solo_slots`; `Row.behind` (item (d)) names the blocker, the would-be start is `add_workdays(start, −wait)`; `plan_records(schedule, project_id, phase)` is P3's (item (b)); `readable_boards` gives quadruples; `size_of` takes the board key (item (j)). | § Definitions; LLR-5843.3, .5, LLR-5844.4 (+overdue active arm); graph `wait_rows`, `readback_text`, `slot_rows`, `readable_boards`, `[Outside: P1 plan.py]`; node `solo_slots` removed. |
| E3-P2-12 a newline or tab in a stored name | Fixed in place: every stored or typed string goes through `views._plain_line` before the cut. | § Definitions *Stored and typed strings*; LLR-5846.3 (+4th arm); graph `readback_text`, `where_rows`, `slot_rows`, edges to `_plain_line`; baseline `_plain_line`; examples `plain_line`. |
| E3-P2-13 the Plan's own clock interval | Fixed in place, the reviewer's ruling: the shared `_tick` updates the top screen's ribbon and tells an open Plan of the date change; the Plan runs no interval. | LLR-5841.6 (restated), new LLR-5842.10 (TC-6872); slice row 11; graph `_tick`, `on_date_change`, `on_mount`; baseline `_tick`; examples `date_change`. |
| E3-P2-14 keep does not re-check the project | Moved to P3: LLR-5849.5 (TC-6901). | P3. |
| E3-P2-15 three undo edges | Moved to P3: LLR-5850.5 (stale), LLR-5850.2 arm (d) (lens), LLR-5850.3 (Inbox tasks stay). | P3. |
| E3-P2-16 no rule under 80×24 | Fixed in place: new LLR-5841.8 (TC-6869), at 60×16 and 40×12. | LLR-5841.8; § Definitions *Width tiers*; graph `plan_widths`; examples `layout_small`, `key_line.60x16`/`.40x12`. |
| E3-P2-17 LLR-5844.2 promises too much | Fixed in place: scoped to "the Plan's own code path"; the spy runs without team mode. | LLR-5844.2. |
| E3-P2-18 `test_emoji_picker.py:214` missed | Moved to P3 (the `p` → `Q` test changes are P3's): listed in its slice note and `tests_pressing_p.grep`. | P3 § 6; `e1-notes.md` § 7. |
| E3-P2-19 test cases | (1), (2) and (4) for `Q`'s rows are P3's (HLR-1603 as a pilot, the 110×24 arm). (3) fixed in both files: on base every node fails, none is skipped; an import failure proves only absence, so the mutant is the real RED control. (4) P2's new rows added. | `02-test-cases-P2.md` intro and § Cases; P3's test cases. |
| E3-P2-20 `y` hints on the Plan | Resolved by I-P0-3 as amended: the Plan yields P0's `StatusRow`, whose counter has no `y` part off the main screen. | LLR-5841.6; graph `compose`, `[Outside: P0 tray and status line]`. |
| E3-P2-21 small text fixes | (1) §7: `|` is the unshifted key left of `1`, `!` is shift+`1`. (2) is P3's (LLR-5850.3 now before .4). (3) LLR-5847.3 names the key `(str(app.board.path), project_id)`. | §7 table; LLR-5847.3; graph `action_plan`. |

### Other binding items

- **R-E3-B8-4** (toast seat): the Plan's clock row is its toast seat (LLR-5841.6); nothing else
  changes in P2.
- **R-E3-B8-5, -6, -8, -9**: applied as E3-P2-5, -9, -10, -8 above.
- **P1's items (a)–(n)**: (a) E3-P2-10; (b) P3; (c), (d) E3-P2-11; (e) E3-P2-8; (f) E3-P2-6;
  (g) P3 and § 1; (h), (i), (k) E3-P2-5; (j) E3-P2-11 and LLR-5844.1; (l) E3-P2-9; (m) P3;
  (n) LLR-5845.7 (`tilde` in both forms) and § 7, with the dead-key check left to E5 (A4).
- **I-P0-3, I-P1-3/7/8**: as above (`StatusRow`; quadruples; the helpers; `board_key`,
  `Finished.words` unused by P2 beyond the index it passes back).

## For the conductor

1. **`views.py`'s two hints are P2's** (E3-P2-4): P3 keeps the four files R-E3-B8-1 names; P3's
   law LLR-5851.5 covers all three strings.
2. **IP-7 gains two shared functions.** `_tick`: P0 edits it (tray), P2 adds two lines (the top
   screen's ribbon; the Plan's date change). `read_board_quiet`: P2 makes the board it returns
   keep the stored `settings` object; P0's notice reads the same function and is not changed by
   it beyond the settings it now holds (no P0 requirement reads them).
3. **P2 ↔ P3 seams.** P2 declares `ctrl+s` on `PlanView` and draws it; P3 writes
   `PlanView.action_keep`. `plan_drafts` values are `{"text", "project"}` (P2); P3 adds `kept`.
   P2 changes the `p` row and P3 adds the `Q` row: between the two the new-project form has no
   key, so the two land in the batch together, and the tests that press `p` for the form are
   P3's E4.
4. **`interfaces.md`'s shared-file table** still says "README.md: P2 owns `p` and `Q`" and
   "app.py: P2 … keep + undo": both are P3's now.
5. **The help's pinned line on the merged seat** (P0's E3-P0-19 addendum): P2's `p Plan` alone
   changes no row count (`help_global.rows.*.after_p2`); P3's `Q` grows it at 96–97 cells.

## Addenda for E4 (and E5, the review page)

- **A1 (review page):** the HOW TO WRITE IT block gains `Fase 2 ~` (R-OWN-8-1), which the owner
  has not seen; the live preview waits 120 ms after the last key (R-E3-B8-6), so a fast typist
  sees the bars follow a beat late; QA waits 3 working days, not 2 (P1's A1, the same plan).
- **A2 (E4):** LLR-5842.8 is measured on windows-latest as well as Linux, the second fastest of
  5 previews, and both figures go into `04-validation.md` (with P1's A4).
- **A3 (E4):** the FIFO arm of LLR-5844.3 needs `os.mkfifo`: Linux only; on Windows the arm is
  skipped with that reason, stated (not silent).
- **A4 (E5, the owner's Windows pass):** typing `~` on the latam layout in Windows Terminal and
  kitty (item (n)); a dead key that swallows the next character is a finding.
- **A5 (E4):** item (c) asks that "the board in those weeks" paint the same intervals as the
  slots. The board rows draw each stage from its stored dates through the shared drawing; for
  an overdue `active` solo stage the slot row ends on TODAY, and the board row must reach TODAY
  through the drawing's shipped overrun (`┅`). E4 checks it on `busy_solo.overdue_active`; a
  gap is a finding for LLR-5844.5.
- **A6 (E4):** the stand-in values are P1's mirror's. When `taskboard/plan.py` lands, re-run
  `compute_examples.py` (it switches by itself, `provenance.engine`); a difference is a P1/P2
  seam to rule on, never a value to retype.

## Lint and trace

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP2/graph-P2.cw.md
not read=0 nodes=44 entities=8 edges=63
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP2/graph-baseline-P2.cw.md
not read=0 nodes=15 entities=3 edges=8
```

```
$ .venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP2/01-requirements.md" --base 5b329ce --src taskboard
TEST   HLR-5841 is named by no file under tests, and neither is a TC/AT id it lists
… (59 TEST lines: HLR-5841, HLR-5843, HLR-5844, HLR-5847 and all 55 LLRs, whose tests do not
   exist yet; HLR-5840, -5842, -5845, -5846, -5852 and the 2 canon rows pass TEST only
   because they name shipped canon ids that shipped tests name — not real coverage)
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP2/01-requirements.md
trace_check: 3 US, 66 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 60 gap(s)
```

Only TEST (59) and EVID (1) gaps: US 0, CASE 0, SLICE 0. The 66 active are the 64 requirements
and the 2 amended canon rows.

The examples were regenerated with
`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-18-batch-01/incP2/examples/compute_examples.py`
(`engine: P1's mirror …`). Its assertions hold: the start day, QA's wait and both deadlines
agree with P1's item (f); `alt+0` on `Fase 2 5d` gives `Fase 2 ~`; the `views.py` hint occurs
twice on base; `read_board_quiet`'s settings change the probe holiday. P1's `examples.json`
was not touched (mtime 10:08:26, before this pass).
