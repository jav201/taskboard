Review complete. One pass, design+security lens, no files changed.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-B3-1 | design-gap | MAJOR | The move toast renders the dependents' shift with the calendar-day unit `d`, but that shift (`plan.shift`) is now working days for dependents. One toast mixes three measures: lead `({shift}+d)d` (moved task = calendar), `pushed X +Nd each` (dependents = working days, labelled `d`), and `+N wd past ◆` (working days, labelled `wd`). A single `+` on a Friday due shows "due Dec 14 (+3d)" next to "pushed B +1d each" where B's start actually jumped 3 calendar days. | app.py:3905-3918, 3923-3924; graph-proto-B3-G1:43 ("plan.shift holds working days for dependents"); graph-proto-B3-G2:22 ("nothing else changes"); run "toast shift unit" | Rule the dependents clause unit: it is the cascade's working-day move, so render `+<N> wd each`; keep the moved task's own lead as calendar `d` (R-E1-8) but re-examine the keys' lead (one `+` = "+3d" is misleading). Add an LLR for the unit; update `_cascade_toast` and `plan_move` graph nodes. |
| E3-B3-2 | design-gap | MAJOR | AT-5122 asserts the message holds "+1 wd past ◆", but the chain's computed project-over after the move is 4 working days (C 12-16→12-17, project due 12-11; over_before 3, over 4). "+1 wd" matches only the single-task LLR-5125.1 threshold, not the chain scenario. | 01-requirements.md:262; run "AT-5122 chain" (over after = 4, over before = 3) | Correct AT-5122's expected message to "+4 wd past ◆", or re-scope the scenario so the moved task's own due crosses the project due. |
| E3-B3-3 | design-gap | MAJOR | incB6 (per-step/per-project country calendar) cannot be built on I-B3-1/I-B3-2 unchanged. `board_calendar(board)` is board-scoped; `plan_move` and `action_due_bump` each compute one `cal` and apply it to every task in the cascade. The interfaces lack (a) a per-task/project calendar resolver and (b) a ruling on whose calendar moves a dependent / measures the overlap when waiter and predecessor follow different countries. incB4 (board-level holidays) does fit I-B3-2 unchanged (board_calendar fills `holidays`). | interfaces.md:34-38 (I-B3-2); graph-proto-B3-G1:43 ("cal = board_calendar(board)"); graph-proto-B3-G2:11 ("cal = board_calendar(self.board)") | Pin `task_calendar(board, task) -> Calendar` (or extend `board_calendar(board, task_id=None)`) and rule that a dependent is moved by its own calendar, overlap measured in the dependent's calendar; record it in the incB6 interfaces now. |
| E3-B3-4 | design-gap | MINOR | `add_workdays(d, 0)` in I-B3-1 returns `d` itself (even a non-working day), but the verdicted engine's `add_workdays(d, 0)` returns `on_or_after(d)`. The interface deliberately deviates (LLR-5121.2 "+0 → same day") but the deviation is not recorded. | interfaces.md:23,30; engine.py:164-175; run "add_workdays engine-vs-interface" | Keep the interface semantics (required by LLR-5121.2 and by `put(w, 0)`), but document the engine divergence in interfaces.md so a later port doesn't silently differ. |
| E3-B3-5 | design-gap | MINOR | A no-start dependent whose due equals a weekend predecessor's due: base `_cascade_overlap` gives 0, the working-day rule ("first working day on or after P") gives 1, so such a dependent is pushed where it was not before. The start-arm "after" vs no-start-arm "on or after" asymmetry is faithful to base only when P is a working day; it diverges on a weekend P. | models.py:2113-2115 (base); 01-requirements.md:54-57; run "no-start arm" | Rule the weekend-equal boundary (e.g. take P back to the last working day on/before it before the on-or-after test, mirroring R-E1-9) and add a threshold. |
| E3-B3-6 | impl | MINOR | `together` with a calendar delta that is 0 working days (editor moves a task Fri→Sat) still calls `put(w, 0)` for every downstream, so `plan.moved` gains entries, `len(plan.moved) > 1` triggers `save_atomic`, and the toast renders "moved X +0d each" — dependents don't move but the move is reported and saved. | models.py:2193-2195; app.py:3963-3968, 3905-3918; run "together mode" | Only `put`/record when `n != 0`, and filter `plan.shift[t] == 0` out of the toast deps; reflect in the graph and code. |
| E3-B3-7 | design-gap | MINOR | `_announce_working_days` runs after `_announce_renumbering`, which calls `board.save()` on open. For a board that also needs the renumber notice, the file is written on open (violating LLR-5126.2's NC "write the file on open"), and the in-memory `calendar` setting is not persisted by that save, so the notice recurs next session if no save happens. | app.py:2621-2623, 2794-2805; graph-proto-B3-G2:40 | Rule the ordering: run `_announce_working_days` before `_announce_renumbering` (so the renumber save also persists the setting), or accept and document the recurrence. |
| E3-B3-8 | design-gap | MINOR | The notice stores `{"weekend": [5, 6]}` (JSON list) while `Calendar.weekend` is `frozenset[int]`, and `board_calendar` ignores the stored setting in incB3 (R-E1-7). interfaces.md pins no schema for the `calendar` setting that incB4 (countries) and incB5 (weekend dialog) must read. | LLR-5126.2 (01-requirements.md:238-244); interfaces.md:16-18; R-E1-7 (00-e1-rulings.md:72-77) | Pin the settings schema in interfaces.md now (weekend list, countries, added, dropped) so incB4/incB5 read a documented shape. |

## Runs

Run 1 — recompute thresholds, cascade, and edge cases (stdlib only):

```
== recompute requirements thresholds ==
12-11+1 -> 2026-12-14 (want 12-14)
12-13-1 -> 2026-12-11 (want 12-11)
12-12+0 -> 2026-12-12 (want 12-12, engine gives on_or_after=12-14)
wd_between(12-11,12-14) -> 1 (want 1)
wd_between(12-12,12-13) -> 0 (want 0)

== AT-5122 chain: project due 12-11, A 12-10 -> B 12-11..12-14 -> C 12-15..12-16 ==
A_new 2026-12-11 B_new {'ws': 2026-12-14, 'wd': 2026-12-15} C_new {'ws': 2026-12-16, 'wd': 2026-12-17}
over after: A 0 B 2 C 4 -> max 4
over before: A 0 B 1 C 3 -> max 3
NOTE: AT-5122 claims the message holds '+1 wd past'; computed over-after = 4

== LLR-5125.1 single task: project due 12-11, task due 12-11 -> 12-14 ==
over = 1 (want 1)

== no-start arm: dependent due == pred due, both Saturday 12-12 ==
base calendar overlap (pdue-wd).days -> 0
new working-day push (wd < on_or_after(P)) -> 1 (base gives 0, new gives 1)

== no-start arm: dependent due Fri 12-11, pred due Sat 12-12 ==
base calendar -> 1 (=1)
new working-day -> 1 (=1, matches)

== together mode: editor moves task due Fri 12-11 -> Sat 12-12 (1 calendar day) ==
n = workdays_between(12-11, 12-12) = 0 -> downstream moves 0 working days

== toast shift unit: plan.shift mixed ==
moved task shift (calendar) = 3 d  (Fri->Mon)
dependent shift (working)  = 1 wd (B start 12-11 -> 12-14 = 3 calendar days)
toast renders both with the 'd' unit: '+3d' lead, '+1d each' dependents, '+4 wd past'

== add_workdays engine-vs-interface n==0 ==
interface add_workdays(Sat, 0) -> 2026-12-12
engine   add_workdays(Sat, 0) -> on_or_after -> 2026-12-14

== push_delta 'added overlap' monotonicity probe ==
pred moves earlier, dependent start 12-14: k = -1 (want <=0, no pull)
```

Run 2 — examples reproduce examples.json:

```
$ python3 .dev-flow/2026-12-10-batch-01/incB3/examples/compute_examples.py > /tmp/e3b3_recompute.json
$ diff <(sorted examples.json) <(sorted recompute)   # -> "EXAMPLES MATCH"
```

Cascade soundness verified against the base code (no run needed, code-read): `put` is guarded by `if k > plan.shift.get(w.id, 0)` and always recomputes from stored dates (`_cascade_dates`), so a diamond dependent is not moved twice (max wins); `snapshot`/`restore` operate on stored ISO strings, so undo restores exactly regardless of calendar/working-day conversion; `_cascade_open` excludes done/archived and stops the chain; `push`/`push_delta` monotonicity holds (a zero/earlier move pulls nothing, per the probe's k=-1 which the `k > 0` guard drops).

Security: the notice is a fixed plain-text string with `markup=False` (no user data, no injection); `board_calendar` returns a constant `Calendar()` in incB3 (no untrusted input); `Calendar.__post_init__` rejects an all-seven weekend. No security finding in scope.

## verdict: 0 BLOCKER, 3 MAJOR, 5 MINOR

## checks not run

- Full pytest / build: no incB3 code exists (taskboard/dates.py absent; incB1/incB2 unbuilt). Running the base suite would not exercise the working-day rules.
- Textual pilot / black-box AT-5121..5124: requires the built increment and a live TUI; not possible in a design snapshot.
- Holiday-aware recomputation (incB4 `holidays` package): the package is not a dependency and holidays are out of incB3 scope; stdlib-only probes cannot exercise `Calendar.holidays` beyond the engine's `mexico_holidays` approximation.
- The incB1-merged `band_rule_facts` caller signature: incB1 is not built; I verified only that all three `plan_finish_text` seats (`_gantt_frame` span_row, `band_rule_facts`, `render_chainmap`) have `board` in scope (views.py:3635/3733, 5962, 6753) — the exact post-incB1 call site could not be re-read.
- Full-tree secret/credential scan: the increment touches no credential surfaces; the notice/settings paths are constants, and this is a design review, so a repo-wide sweep was not warranted.
