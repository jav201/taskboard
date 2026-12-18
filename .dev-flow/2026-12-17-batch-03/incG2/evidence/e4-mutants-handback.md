# E4 mutant battery + amended-canon case rows — incG2 (batch 2026-12-17-batch-03)

**Verdict: 43/45 KILLED, 2 SURVIVED, 0 TIMEOUT, 0 NO-TESTS, 0 MUTANT-BROKEN, 0 ANCHOR-MISSING.**
No case row added: trace_check already reports only the EVID line.

Agent: Claude (Opus 5.5) subagent, worktree `taskboard-wt/g2-mut` (HEAD `597412a`, incG2 integrated GREEN).
No product or test file was changed. No git command that changes state was run.

## What ran

- Runner: `incG2/evidence/mutant_runner.py`. It is the dev-flow template, filled in, with incG1's harness
  extensions: several product files per mutant, a fresh temporary HOME/XDG per pytest run, a pristine baseline,
  and the NO-TESTS and MUTANT-BROKEN verdicts. REPO is this worktree. PY is
  `/home/javierg/github/taskboard/.venv/bin/python`. SCRATCH is `mktemp -d` (`/tmp/incG2-mut-AsvnWR`). The
  runner itself ran with `HOME=$(mktemp -d)`.
- Transcript: `incG2/evidence/e4-incG2-mutants.txt`. The runner generated it; nothing in it was typed.
- Anchors: `--validate` passed on the first run. Every anchor occurs exactly once in its pristine file, so
  no anchor needed fixing.
- Baseline: `taskboard` imports from the scratch tree. Every target family was green on the pristine copy
  (both files exit 0).
- One mutant per NC: 8 HLR NCs and 37 LLR NCs, 45 mutants in all.
- Variant rule: each mutant takes the NC's first-named alternative. Exceptions:
  - When an HLR NC restates a defect that an LLR mutant already realizes, the HLR mutant realizes the
    same defect at a different code site.
  - HLR-5713's "a modal or a second strip" is split: LLR-5713.2 takes the modal, HLR-5713 the second strip.
  - HLR-5719's second alternative ("compare the undo with a changed board as `changed`") names no mechanism
    in the requirement set, so HLR-5719 uses its first alternative.
- Targets: `-k` holds the TC ids that the NC line names. The test files are whichever of
  L=`tests/test_entries.py` and A=`tests/test_entries_app.py` define those ids. `files_for()` computes this
  in code.

## Battery

| mutant | target | mutated | verdict |
|---|---|---|---|
| HLR-5711 keep the entry only in memory (the non-task commit never saved) | `-k tc_6341 or tc_6342` in L A | app.py | KILLED |
| HLR-5712 count a resolved roadblock as open (resolutions keyed on their own id) | `-k tc_6345 or tc_6347` in L | entries.py | KILLED |
| HLR-5713 a second strip mounted on a second E (the one-strip guard dropped) | `-k tc_6349 or tc_6350 or tc_6351` in A | app.py | SURVIVED |
| HLR-5714 exact b:/n:/t:/r: spelling only (the kind-word table cut to the letters) | `-k tc_6354 or tc_6356` in L | entries.py | KILLED |
| HLR-5715 refuse a roadblock with no @owner (in the parser) | `-k tc_6358 or tc_6360` in L | entries.py | KILLED |
| HLR-5716 a follow-up written with parent None (at the commit) | `-k tc_6361 or tc_6363` in L A | app.py | KILLED |
| HLR-5717 land on the project's first stage regardless of selection | `-k tc_6364 or tc_6367` in L A | entries.py | KILLED |
| HLR-5719 leave the created entry on the board when the save fails | `-k tc_6372 or tc_6375` in A | app.py | KILLED |
| LLR-5711.1 always write "entries": [] on every project | `-k tc_6341` in L A | models.py | KILLED |
| LLR-5711.2 sort the returned entries by at | `-k tc_6342` in L | entries.py | KILLED |
| LLR-5711.3 iterate a non-list as a list (the list check dropped) | `-k tc_6343` in L | entries.py | SURVIVED |
| LLR-5711.4 keep control characters in a stored field | `-k tc_6344` in L | entries.py | KILLED |
| LLR-5712.1 include a resolved roadblock | `-k tc_6345` in L | entries.py | KILLED |
| LLR-5712.2 count days from any passed next, ignoring last_note | `-k tc_6346` in L | entries.py | KILLED |
| LLR-5712.3 every stage blocked while any roadblock is open | `-k tc_6347` in L | entries.py | KILLED |
| LLR-5713.1 bind e instead of E | `-k tc_6348` in L A | keymap.py | KILLED |
| LLR-5713.2 open a ModalScreen for the entry line | `-k tc_6349` in A | app.py | KILLED |
| LLR-5713.3 show the cue only on a fully empty line | `-k tc_6350` in A | strip.py | KILLED |
| LLR-5713.4 the view's focus_exit acts on esc | `-k tc_6351` in A | strip.py | KILLED |
| LLR-5713.5 keep a control byte in the cleaned line | `-k tc_6352` in L A | strip.py | KILLED |
| LLR-5713.6 a seat action (e: edit) fires while the strip input has focus | `-k tc_6353` in A | strip.py | KILLED |
| LLR-5714.1 match only the exact literals b:, n:, t:, r: | `-k tc_6354` in L | entries.py | KILLED |
| LLR-5714.2 leave the kind word in the text | `-k tc_6355` in L | entries.py | KILLED |
| LLR-5714.3 swallow an unreadable next word | `-k tc_6356` in L | entries.py | KILLED |
| LLR-5714.4 accept a roadblock with empty text | `-k tc_6357` in L | strip.py | KILLED |
| LLR-5715.1 refuse a roadblock without an owner (in the echo) | `-k tc_6358` in L | strip.py | KILLED |
| LLR-5715.2 keep duplicate stakeholders | `-k tc_6359` in L | entries.py | KILLED |
| LLR-5715.3 the default follow-up in calendar days (today + 2) | `-k tc_6360` in L | strip.py | KILLED |
| LLR-5716.1 write the follow-up's parent null (in the plan) | `-k tc_6361` in L A | strip.py | KILLED |
| LLR-5716.2 leave the roadblock open (the resolution written with no parent) | `-k tc_6362` in L A | strip.py | KILLED |
| LLR-5716.3 resolve the stage's only open roadblock without a selection | `-k tc_6363` in L A | strip.py | KILLED |
| LLR-5716.4 no target for a deleted-stage entry | `-k tc_6379` in L A | entries.py | KILLED |
| LLR-5717.1 ignore the selected entry's stage (its project's current stage) | `-k tc_6364` in L A | entries.py | KILLED |
| LLR-5717.2 write an entry with stage None instead of refusing | `-k tc_6365` in L A | entries.py, strip.py | KILLED |
| LLR-5717.3 omit stage from the written entry | `-k tc_6366` in L A | app.py | KILLED |
| LLR-5717.4 write the task's stage into extra["stage"] | `-k tc_6367` in L A | app.py | KILLED |
| LLR-5717.5 show the owner's email in the owner clause | `-k tc_6368` in L A | strip.py | KILLED |
| LLR-5717.6 append to the stored value as it is | `-k tc_6377` in A | app.py | KILLED |
| LLR-5717.7 append the 1,001st item (no full-log refusal) | `-k tc_6378` in L A | strip.py | KILLED |
| LLR-5717.8 read an incG2-defined selection attribute, not stage_sel | `-k tc_6380` in A | app.py | KILLED |
| LLR-5719.1 board.save() after Board.add_task (two saves) | `-k tc_6372` in A | app.py | KILLED |
| LLR-5719.2 post a toast instead of the status line | `-k tc_6373` in A | app.py | KILLED |
| LLR-5719.3 undo removes the last entry regardless of which commit it was | `-k tc_6374` in A | app.py | KILLED |
| LLR-5719.4 leave the appended entry/task in memory after a failed save | `-k tc_6375` in A | app.py | KILLED |
| LLR-5719.5 pop the undo record before saving without re-pushing | `-k tc_6376` in A | app.py | KILLED |

Counts: **KILLED 43, SURVIVED 2: total 45** (transcript last line: `counts: KILLED 43, SURVIVED 2 — total 45`).

## Findings: the two SURVIVED mutants (reported, not fixed)

**F-1: HLR-5713 second strip (one-strip guard dropped in `action_entry_strip`). SURVIVED against TC-6349/6350/6351 (9 passed).**
- The mutant removes `or getattr(self, "_when_strip", None) is not None` from `TaskboardApp.action_entry_strip`.
  The guard is unreachable through keys, because two other layers already block a second `E` while a strip
  is mounted:
  1. The focused `WhenStripInput` consumes printable keys, so `E` is typed as text.
  2. `app.check_action` returns False for every `SEAT_ACTIONS` action while `_when_strip` is set.
     `SEAT_ACTIONS` is built from `KEYMAP`, so it includes `entry_strip`.
- I read this from the code; I did not run a separate check to confirm it.
- Effect: through the keyboard this mutant behaves exactly like the correct code. Only a direct call to
  `app.action_entry_strip()` while a strip is mounted could kill it.
- The conductor has three options:
  - accept the guard as redundant defence and record the mutant as equivalent through keys;
  - add a direct-call test node;
  - retarget the HLR-5713 NC line to the alternative it already shares with LLR-5713.2 (the modal), which
    LLR-5713.2 kills.

**F-2: LLR-5711.3 iterate a non-list as a list (`isinstance(raw, list)` check dropped). SURVIVED against TC-6343 (1 passed).**
- `project_entries` wraps its whole body in `try: … except Exception: return ()`. The hostile `not_a_list`
  value is `7`, so `len(7)` raises a TypeError, the handler catches it, and the read returns `()`. That is
  the required result.
- The NC predicts "→ the open fails: RED". With the outer handler in place that cannot happen. The NC's
  second alternative ("raise on a missing `at`") is masked by the same handler.
- Effect: the mutant is equivalent in observable behaviour.
- The conductor has two options:
  - rule the NC prediction wrong and record the mutant as equivalent;
  - name a defect the handler does not mask, for example a mutant that drops the handler and the list check
    together.

## Job 2: amended-canon case rows

- **Rows added: none.** Before any edit, trace_check already reported no CASE or TEST gap, only the EVID line.
- trace_check takes only the first id of each §9 row as active: a table row defines only its first id.
- Those 10 ids are HLR-5651, HLR-5652, HLR-5657, HLR-5659, HLR-5661, LLR-4301.2, HLR-5672, HLR-5675,
  HLR-5678 and LLR-5674.1.
- Every one of them already has a row in `02-test-cases-G2.md` § "Amended canon case rows", added at E4
  integration. Each row names a test that exists:
  - `test_tc_6348_the_e_row_in_keymap` is in L.
  - The other test names are in A.
- I read the cited tests for the rows I could check:
  - HLR-5661/1: TC-6353 patches `action_add_task` and types a line that holds `a`. It asserts no seat action ran.
  - LLR-5674.1/2: TC-6375 asserts one warning notice.
- Left without a case row, and not flagged by the tool, are the other ids in those §9 rows: LLR-5651.2,
  LLR-5652.1, LLR-5657.1–.5, LLR-5659.1–.5, LLR-5661.1, LLR-5672.5, LLR-5678.1, LLR-5674.2/.4, HLR-5676
  and LLR-401.1. This is noted for the conductor.

## Final trace_check output

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md --base c7e725e --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG2/01-requirements.md
trace_check: 1 US, 55 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```

Only the EVID line remains: `04-validation.md` belongs to the E5 stage.

## Files written (untracked; nothing committed)

- `.dev-flow/2026-12-17-batch-03/incG2/evidence/mutant_runner.py`
- `.dev-flow/2026-12-17-batch-03/incG2/evidence/e4-incG2-mutants.txt`
- `.dev-flow/2026-12-17-batch-03/incG2/evidence/e4-mutants-handback.md`
