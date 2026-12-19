# E3 corrections — incP3, keep (batch 2026-12-18-batch-01)

Corrector: E3 (Claude, Opus 5.5), the same pass as `incP2/e3-corrections.md`. P3 did not exist
at E1 or at the E3 review: R-E3-B8-1 cut it out of P2. Its records were made here from P2's rows
with their ids, then corrected with the E3 findings, rulings and owner answers that fall on the
keep, the undo, the quit and `Q`. Inputs: `00-e1-rulings.md` (R-OWN-8-2, R-OWN-8-3),
`00-e3-rulings.md` (R-E3-B8-1, -2), `incP2/e3-review.md`, `incP1/e3-corrections.md` § "For
P2/P3" (items (b), (g), (m)), the shipped code (`app.py` `action_undo`, `action_quit`;
`modals.py` `ConfirmModal`, `ProjectPicker._reload`; `models.Board.delete_project`) and PR #12's
README (`git show origin/docs/readme-reference:README.md`, read-only, sha `77671d1`).

**Outcome:** every finding P2's review raised on the keep, the undo, the quit and `Q` is ruled
and applied here; each MAJOR is visible in this increment's requirements and graph (they are new
records, so the whole of them is the diff against P2's E1 rows).

- **34 requirements**: 5 HLR (5848..5851 moved, 5860 new) and 29 active LLR, plus LLR-5849.3
  withdrawn, plus 7 amended canon rows. New ids: HLR-5860, AT-5860, LLR-5848.7, LLR-5849.5,
  LLR-5850.5, LLR-5851.5, LLR-5860.1–.8, TC-6900..6911.
- Records: `01-requirements.md`, `graph-baseline-P3.cw.md`, `graph-P3.cw.md`,
  `02-test-cases-P3.md`, `examples/compute_examples.py` (it imports P2's script, so the engine,
  P1's fixture and P2's scenarios are shared, not copied) and `examples/examples.json`
  (regenerated, never typed).
- Files: `app.py` (`keep_plan`, the `plan` undo branch, `action_quit`, `waiting_drafts`),
  `modals.py` (`ProjectPicker`'s string, `quit_question`), `keymap.py` (`Q`), `plan_view.py`
  (`PlanView.action_keep`, the `ctrl+s` hook), and the README — R-E3-B8-1's four files.

## Rulings applied, per finding

| finding (from `incP2/e3-review.md`) | ruling applied | where |
|---|---|---|
| **E3-P2-1 (MAJOR)** R-OWN-8-2 | The reviewer's ruling, as the owner answered: with a deadline, `due_date` = the deadline (ISO) only when the project has none (`None` or blank); a stored value that does not read as a date still counts as one and is kept; outcome suffixes `copy.due_set` / `copy.due_kept`; the undo entry keeps `due_set`, `due_before` (exact: `None` ≠ `""`) and `due_written`; `u` gives `due_before` back only while the date is still `due_written`; a failed write rolls the date back. | HLR-5848, -5850 statements; new LLR-5848.7 (TC-6900); LLR-5848.4, .6; LLR-5849.4; LLR-5850.1, .2 (arm (c)); graph `keep_plan`, `action_undo`, `[Data: _undo_stack]`; examples `keep.due.*`, `keep.deadline.outcome`, `undo_entry`. Review page: addendum A1. |
| **E3-P2-2 (MAJOR)** R-OWN-8-3, "waiting draft" undefined | New HLR-5860 with LLR-5860.1–.8. The definition is the conductor's (the E3 order): a draft waits only when its text, outer whitespace ignored, is not empty and differs from its settled text — the text of the project's last keep that `u` has not undone, else the empty text the Plan first opened with. The open Plan's text counts as the field holds it; `ctrl+q` asks too. The question is the shipped `ConfirmModal` (`copy.quit_one` / `copy.quit_many`, at most 3 names then `, …`, names from the draft entry so another board's draft is named); `y` quits, `n`/`esc` go back with the Plan as it was; a second `q` under the question does nothing; with no waiting draft, quit is as shipped, the capture view's guard first. The reviewer's "project has no stage" test was replaced by the kept text, per the conductor. | § Definitions (*Kept text*, *Waiting draft*, *The quit question*); HLR-5860; LLR-5860.1–.8 (TC-6904..6911); slice rows 2–4, 6; graph `waiting_drafts`, `action_quit`, `quit_question`, `[Interface: quit question]`; examples `waiting` (8 cases), `quit.*`. |
| **E3-P2-3 (MAJOR)** README | **R-E3-B8-2**: no guard re-baseline; the rows go in PR #12's `## Keys` table; the reviewer's point 3 (prose) kept by default — the Key Reference cell and the Projects line also say `Q`, so none of the 3 places teaches `p`. The rows mention the due date and the quit question. | LLR-5851.3 (restated, 3/3), HLR-5851; slice row 7; graph `[I/O: README.md]` (baseline and prototype); examples `readme.*` (computed from the ref). |
| **E3-P2-4 (MAJOR)** in-app strings | `modals.py`'s `ProjectPicker` string says `Q`; the law over all three strings is new LLR-5851.5 (TC-6903). The two `views.py` hints are P2's LLR-5840.7 (P2's file; a fifth file here would break the cap — reported to the conductor). | LLR-5851.5; slice row 6; graph `ProjectPicker._reload` (baseline and prototype); examples `law`. |
| **E3-P2-7 (MAJOR)** LLR-5849.3 unreachable | The reviewer's ruling: withdrawn; `copy.keep_too_many` gone; TC-6855 is LLR-5849.1's 33-line arm (P1's `Too many stages — a project takes at most 32.`), with the 32-line arm kept. | LLR-5849.3 (Withdrawn), LLR-5849.1 (4/4), HLR-5849; graph `action_keep`; examples `copy_examples.keep_33`, `keep_32_problems`. |
| **E3-P2-11 (MINOR)**, items (b), (m) | `plan_records(schedule, project_id, board.phases[0])`; the stage dicts are appended as they are (no conversion); the undo removes exactly their ids. | LLR-5848.1 (NC: converting to `Stage` drops `solo`), § Definitions *Records*; graph `action_keep`, `keep_plan`; examples `keep.deadline.stage_keys`, `phase`. |
| **E3-P2-14 (MINOR)** keep does not re-check | New LLR-5849.5 (TC-6901): gone, archived or staged → `copy.keep_project_changed`, nothing kept. | LLR-5849.5; HLR-5849; graph `keep_plan`. |
| **E3-P2-15 (MINOR)** undo edges | (1) new LLR-5850.5 (TC-6902), the stale skip; (2) LLR-5850.2 runs on the real board behind a lens (arm (d)), as the shipped `action_undo` does; (3) LLR-5850.3 says the kept tasks stay in the Inbox where `delete_project` put them. | LLR-5850.2, .3, .5; graph `action_undo`; baseline `action_undo`. |
| **E3-P2-18 (MINOR)** a missed `p` press | `tests/test_emoji_picker.py:214` is in the E4 list; the list is computed (`tests_pressing_p.grep`), with the `H`-dialog presses set apart. | § 6 note; examples `tests_pressing_p`. |
| **E3-P2-19 (MINOR)** test cases | (1) HLR-1603's visibility is a pilot on the painted modal (LLR-5851.2/3); (2) the 110×24 arm is where the line grows (`help_global.grows`: 96–97 cells); (3) the RED rule reworded (every node fails on base, none skips); (4) rows for every new requirement. | `02-test-cases-P3.md`; LLR-5851.2. |
| **E3-P2-21 (MINOR)** (2) | LLR-5850.3 is listed before LLR-5850.4. | § 4.3. |
| item (g) | R-OWN-8-2 reads `PlanText.deadline` (passed to `keep_plan` as `deadline`). | slice rows 1–2; graph `keep_plan`. |

## Addenda for E4 (and the review page)

- **A1 (review page):** the shot `kept` shows `no due` on the project row; after R-OWN-8-2 the
  row shows the due chip (`Mar 26` for the round's `by mar 26`). The outcome line gains
  ` · due set to Mar 26`.
- **A2 (review page):** the quit question is new (`quit.one`, `quit.two`), and it also asks after
  `u` undoes a keep, because the plan's text is then unkept again.
- **A3 (E4):** the `p` → `Q` re-baseline of the shipped tests (`tests_pressing_p`), each with
  the reason "New project moved to `Q` (R-E3-B8-1)"; the law tests `test_keymap.py:66` and
  `test_project_tags.py:329-334`. P2's `p` row and P3's `Q` row land together.
- **A4 (E4):** LLR-5851.3 is checked on the README after `main` (with PR #12) is merged into the
  batch branch; before that merge the README has no `## Keys` table to put the rows in.
- **A5 (E4):** a draft whose project later gets stages through the form, not through a keep,
  still waits (its text was never kept), and `p` refuses on that project, so the question asks
  about a draft the owner cannot keep. That follows the conductor's definition; it is recorded,
  not ruled. `y` quits as usual.

## Lint and trace

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP3/graph-P3.cw.md
not read=0 nodes=7 entities=7 edges=20
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP3/graph-baseline-P3.cw.md
not read=0 nodes=10 entities=5 edges=10
```

```
$ .venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP3/01-requirements.md" --base 5b329ce --src taskboard
TEST   HLR-5849 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5850 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5848.1 is named by no file under tests, and neither is a TC/AT id it lists
… (31 TEST lines: HLR-5849, HLR-5850 and all 29 active LLRs, whose tests do not exist yet;
   HLR-5848, -5851, -5860 and the 7 canon rows pass TEST only because they name shipped ids
   that shipped tests name — not real coverage)
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP3/01-requirements.md
trace_check: 2 US, 41 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 32 gap(s)
```

Only TEST (31) and EVID (1) gaps: US 0, CASE 0, SLICE 0. The 41 active are the 34 requirements
and the 7 amended canon rows; the withdrawn one is LLR-5849.3.

The examples: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python
.dev-flow/2026-12-18-batch-01/incP3/examples/compute_examples.py` → `engine: P1's mirror …`,
`readme: origin/docs/readme-reference 77671d1…`. Its assertions hold: 7 stages and 2 tasks, the
33rd line refused on line 33 and 32 lines clean, 3 problem lines in the `more` arm, `Q` unbound
on base, the 3 product strings on base, the replaced row found inside `## Keys`, and each of the
README's three `p` places found exactly once.
