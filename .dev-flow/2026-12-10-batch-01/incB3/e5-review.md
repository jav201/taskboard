I've completed the one-pass review. All evidence below was produced by running code against the snapshot with the provided venv.

## Findings

| id | tag | severity | finding | evidence | proposed fix |
|---|---|---|---|---|---|
| E5-B3-1 | impl | MAJOR | The move toast's start-only lead renders the calendar-day delta `sd` with unit `d`, not `plan.lead_wd` with unit `wd`. R-E3-7 and LLR-5125.3 pin the lead amount as working days, and `plan_move` computes `lead_wd` for the start-only arm (models.py:2237-2238), but `_cascade_toast`'s `else` branch ignores it and shows `{sd:+d}d`. Reachable via an editor start-only move followed by `m` (say_solo=True) or a `flag` conflict. | app.py:3941-3943; run below ("start-only lead": lead_wd=1, toast renders `(+3d)`) | render `({plan.lead_wd:+d} wd)` in the else branch too |
| E5-B3-2 | impl | MINOR | `add_workdays` is O(\|n\|) and `workdays_between` is O(span) with no upper bound; the 20-year `LIMIT_DAYS` bound covers only `read_date_word` (dates.py:108). A hand-edited board with a year-0001 project due and a year-9999 task due makes one `plan_move` walk ~3.6M days through `over()`'s `workdays_between` (models.py:2309-2310) — measured 3.28s on a single keypress. Terminates (not a hang); holidays are a frozenset so incB4's many holidays add O(1) membership, not cost. | dates.py:156-178, models.py:2309-2310; run below ("extreme dates: 3.28s") | bound the span (clamp gap / closed-form working-day count), or accept and document the linear walk for hostile board data |
| E5-B3-3 | impl | MINOR | In `together` mode, a fully-undated open downstream task gets a no-op `(None, None)` entry in `plan.moved` (and a `plan.shift` entry), inflating `len(plan.moved)>1` so `_apply_cascade` takes the `save_atomic` path, and adding a no-op entry to the undo snapshot. The toast filters it, so the user is never told; the only cost is the atomic write and a dead undo record. | models.py:2255-2258; run below ("undated downstream in together: (None, None), shift 1") | skip `put(w, n)` when the downstream has no readable start and no readable due |
| E5-B3-4 | design-gap | MINOR | AT-5123's requirement text names keys `1`, `4` and `6`, but key `1` (lanes) draws no `ends` fact; the test drives `3`/`4`/`6`. The 02 doc flagged this "apparent typo … left to the conductor" and it was never corrected in the requirement. | 01-requirements.md:276-278; 02-test-cases-B3.md "Open gaps" | amend AT-5123 to keys `3`, `4`, `6` |
| E5-B3-5 | design-gap | MINOR | TC-618's re-baselined docstring still claims "RED on base: plan_move does not exist"; on the incB3 base `plan_move` exists and the test fails because base shifts dependents by calendar days, not because the seam is absent. Stale RED reason. | test_cascade.py:54 | correct the RED-on-base note to "calendar-day shift lands a weekend" |

## Runs

Run 1 — incB3 layer-0 + app suites (24 tests):

```
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest tests/test_working_days.py tests/test_working_days_app.py -q
........................                                                 [100%]
24 passed in 5.60s
```

Run 2 — the five re-baselined suites named in e4-deviations.md (111 tests):

```
$ .../python -m pytest tests/test_cascade.py tests/test_cascade_app.py tests/test_project_finish.py tests/test_milestone_marks.py tests/test_band_shed.py -q
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 24.40s
```

Run 3 — undo exactness, `m` replay, `together` n==0, milestones, done/archived, undated (layer 0):

```
moved: {'A': (None, '2026-12-11'), 'B': ('2026-12-14', '2026-12-15'), 'C': ('2026-12-16', '2026-12-17')}
undo exact: True   (u restores every date byte-exactly)
bump dd (calendar days Friday->Monday): 3
push_delta lead (None, 2026-12-14) lead_wd 1 d1 (12-15, 12-16)
together  lead (None, 2026-12-14) lead_wd 1 d1 (12-15, 12-16) shift d1 1   # m replays calendar deltas, downstream stays 1 wd
together n==0: lead (None, 2026-12-12) lead_wd 0 d1 in moved? False        # R-E3-12 guard holds
done B stops chain: moved ['A']                                            # done/archived stop the chain
undated downstream in together: moved['undated']= (None, None) shift 1      # E5-B3-3
milestone whole: (2026-12-14, 2026-12-14)
```

Run 4 — start-only lead unit (E5-B3-1):

```
lead_wd (start-only): 1 (expect 1 working day)
moved['lead']: (2026-12-14, 2026-12-16) | shift['lead'] (due_delta): 0
toast lead renders: starts 2026-12-14 (+3d)      # calendar days, wrong
but R-E3-7 wants the amount in wd: (+1 wd)
```

Run 5 — termination / cost (E5-B3-2):

```
add_workdays n=10000: 2064-05-01 in 0.006s
add_workdays n=100000: 2409-04-23 in 0.060s
add_workdays n=1000000: 5859-01-27 in 0.574s
workdays_between span=730000 days (2000y): 521428 wd in 0.326s
plan_move with extreme dates (project due 0001-01-01, task due 9999-12-28) took 3.28s; project_over {'P': 2608612}
```

Checks I ran by code-read (no separate run, reasons inline):

- Board switch whose migration fails: `_open_board` calls `_migrate_links` (app.py:2620) BEFORE `_announce_working_days` (app.py:2622), and `switch_board` restores the `before` snapshot on the `False` return (app.py:2699-2709). The in-memory `calendar` setting is therefore never written onto a board whose open failed, and the old board object (with its own in-memory state) is restored whole. No wrong-board setting.
- Read-only home screen: at mount with >1 board, `on_mount` pushes `BoardsHome` and calls `_mount_board(at_mount=True)` only (app.py:2451-2453); `_open_board` (which runs the notice/renumber/sweep writes) is deferred to home exit (app.py:802-810). `_mount_board` → `_apply_clock_settings` only reads clocks (app.py:2997-3003). Nothing writes the board file under the home.
- Notice text and plain-text flag: `_announce_working_days` notifies the exact string with `markup=False` (app.py:2806-2807); TC-5301 asserts `markup is False` and the exact text, TC-5302 asserts the file is byte-identical after open. The E3 "no security finding" claim holds: no new untrusted-input surface (dates are pure arithmetic; holiday set is a frozenset; the notice is a constant).

## Verdict

0 BLOCKER, 1 MAJOR, 4 MINOR

## checks not run

- Full 4541-test suite: not reproduced. The e4 evidence already documents the full run (4541 passed / 12 failed, then 5 Linux-only pre-existing failures). I ran the incB3-scoped and re-baselined suites only; the 5 named failures (test_boards_backlog_round TC-2409, test_marks_manager AT-2601 ×2, test_precommit_gate, test_present_milestone_row_at AT-4656) are in files untouched by incB3.
- Base-tree RED verification: the snapshot has no `.git` and no base checkout, so "each re-baselined test fails on base for the reason it names" was verified by reading each assertion and its `add_workdays`/`Calendar` oracle, not by executing the base tree.
- Live TUI pilot (AT-5121..5124 in a real terminal): forbidden outside pytest; the Textual `run_test` pilot tests cover the keys/message/notice instead.
- Holiday-aware calendar (incB4 `holidays` package): not a dependency yet; `is_workday` membership cost verified O(1) by code-read only.
- Failed-migration switch as a live test: no existing test fabricates an `OSError` in `run_link_migration`; verified by code-read of the ordering only.
