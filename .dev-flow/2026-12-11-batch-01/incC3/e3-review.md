Review complete. One pass, design+security lens, no files changed.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-C3-1 | design-gap | MAJOR | The project dialog's `Team` hint `(board: <names>)` (LLR-5424.2) needs the board's on countries, but `ProjectModal` has no board and the graph pins no source for one. `ProjectModal.__init__` takes only `project`; both callers — `action_add_project` (`ProjectModal()`) and `ProjectPicker.action_edit` (`ProjectModal(proj)`) — pass no board, and slice unit #6 changes only `compose`/`_save`. Followed literally, `compose` reads an undefined `self.board` and the dialog raises on open. | modals.py:1421 (ctor), app.py:4955, modals.py:1590; graph-proto-C3-G2.cw.md:38-46; 01-requirements.md:239-244 (LLR-5424.2) | Pass `board` into `ProjectModal` (the `TaskModal`/`ProjectPicker` convention) and update both callers; add the ctor + the two call sites to slice #6 and graph G2. (Alternative `self.app.board` is possible but must be ruled, not left open.) |
| E3-C3-2 | design-gap | MINOR | The gantt slot shows the task's *effective* country (own → project → **none**, so a board-default task shows `·`), but that three-way "effective code" chain is defined only in prose and pinned nowhere. I-C3-1 pins `country_code` and `task_calendar` (own → project → **board**), whose board fallback must NOT drive the slot. G2 (hint = project's country) and G3 (slot = effective country) each inline the chain with different wording. | 01-requirements.md:42-46 (definitions), 262-267 (LLR-5425.1); interfaces.md:54-64 (I-C3-1); graph-proto-C3-G3.cw.md:13 | Pin `effective_country_code(board, task) -> str \| None` (own → project → none) in interfaces.md; the slot reads it, never `task_calendar`'s board fallback. TC-5641 guards the `·`-vs-board case, so this is a documentation gap, not a correctness one. |
| E3-C3-3 | design-gap | MINOR | `_country_calendar(code, year)` takes a `year`, but neither G1 nor slice #2/#3/#4 says what `year` `task_calendar`/`project_calendar` pass. `board_calendar` reads `date.today()` internally (models.py:2234); if the resolver calls `date.today()` again for the year, two reads can straddle a year boundary and the country window can disagree with the board's by a year. The test freeze (monkeypatch `models.date`) hides this only if the resolver reads the same `date`. | graph-proto-C3-G1.cw.md:24,33,44; 01-requirements.md:350-356 (slice #2-#4); models.py:2234 | Rule the year: `date.today().year`, read once and threaded (or a single `today` local in the resolver), matching `board_calendar`'s window `year-1..year+8`. |
| E3-C3-4 | design-gap | MINOR | The 3-cell slot must be prepended at **three** title sites in `task_row` (milestone `label_w-4`, normal `label_w-3`, done `label_w-3`), each shrinking its `title_markup` width by 3 so the label column stays `label_w` and the field columns/today rule do not shift. The graph's single sentence ("reserve a 3-cell slot … at the start of every drawn task row's title") and slice #10 don't enumerate the sites or the width rule; the test doc itself admits the reserve is implementer-chosen. Getting the width wrong shifts the field and breaks LLR-5425.2's byte-identity. | views.py:3794-3812 (three sites); graph-proto-C3-G3.cw.md:13; 02-test-cases-C3.md:148-150 ("Open gaps") | Rule the slot as "prepend `<code> ` / `·  ` and reduce the title `fit` width by 3 at each of the three sites, so `label_w` and every column position are unchanged"; TC-5642's full-text comparison guards it. |
| E3-C3-5 | design-gap | MINOR | The all-or-nothing slot condition ("at least one drawn task row has an effective country") is computed before drawing, but the drawn set is decided by paging inside the draw loop, so "drawn" is ambiguous on a large board: a country task paged out could flip the slot on/off (flicker) depending on which set the condition reads. | views.py:3818-3883 (paging); graph-proto-C3-G3.cw.md:13; 01-requirements.md:262 (LLR-5425.1) | Rule the condition board-wide over `visible_tasks(show_archived)` (stable, no flicker), and say so in LLR-5425.1's wording. |
| E3-C3-6 | design-gap | MINOR | The `full or partial` column is undefined and mixes two axes (app-level vs layer-0 for HLRs; threshold coverage for LLRs). Two HLR rows are inconsistent with the "full" label: HLR-5422's cell reads "layer 0 (TC-5611..5614)" (not full/partial), and HLR-5423 "full" via AT-5421 omits LLR-5423.2, HLR-5425 "full" via AT-5423 omits .2/.4/.5. The marks cannot be re-verified as written. | 02-test-cases-C3.md:25-32 (HLR table), 99-102 (AT table) | Define the column (e.g. "full = the named AT exercises every LLR of the HLR"), then mark HLR-5423 partial (.2 via TC-5622) and HLR-5425 partial (.2/.4/.5 via TC-5642/5644/5645), or cite every covering test in the row. |

No `impl` findings: no increment code exists, and the requirement-threshold examples recompute exactly (see Runs).

## Runs

Run 1 — examples recompute exactly (the increment's own script, the project interpreter):

```
$ /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-11-batch-01/incC3/examples/compute_examples.py > /tmp/e3c3_recompute.json
EXIT 0
$ diff <(sorted examples.json) <(sorted recompute)   # -> "EXAMPLES MATCH"
holidays 0.110   (matches examples.json "holidays_version")
```

Run 2 — every LLR threshold recomputed against the REAL engine functions (`taskboard.dates` + the pinned `_country_calendar` window `year-1..year+8`):

```
india +1: 2027-01-27 (want 2027-01-27)      # LLR-5426.1: Republic Day skipped
board +1: 2027-01-26 (want 2027-01-26)      # the NC: board lands on 01-26
01-26 IN off: True (want True)              # LLR-5422.1
01-26 board work: True (want True)
12-26 DE off: True (want True)              # LLR-5422.2 (Second Day of Christmas)
12-26 board work: True (want True)
A wd move: 1 (want 1)                       # cascade: A 01-22 -> 01-25
B india: 2027-01-27 (want 2027-01-27)       # LLR-5426.2
B board (NC): 2027-01-26 (want 2027-01-26)
01-18 IN work: True (want True)             # LLR-5422.3 (US MLK not an IN holiday)
01-18 board off: True (want True)
01-28 IN work: True (want True)             # LLR-5422.4 (board's own add stays board-only)
india_cols: [5, 6, 8] (want [5,6,8])        # LLR-5425.3 / examples gantt_shading
board_cols: [0, 5, 6] (want [0,5,6])
```

Run 3 — storage round-trip and hostile input through the REAL loader/serializer (LLR-5421.1-.4):

```
loaded extra: {'country': 'IN'}            -> serialized country key: IN -> reload extra: {'country': 'IN'}
hostile values (7, ["IN"], {"k":1}, True, None, "in", "IN\x00", "", "I"*1000000): all load, never raise, preserved verbatim in extra
project round-trip: {'country': 'DE'} -> serialized 'DE'
```

Run 4 — R-E1-20 end-to-end: the cascade already reads `task_calendar` per dependent, so the base engine shows the NC and only the resolver change flips it:

```
plan_move(A, 0, 3, "together"): A moved due 2027-01-25, lead_wd 1
B moved due (BASE, country ignored): 2027-01-26   # the NC -> TC-5652/AT-5424 RED on base
B under IN calendar (once task_calendar resolves IN): 2027-01-27   # the target
```

Code-read verifications (no run needed): `action_due_bump` uses `task_calendar(self.board, task)` (app.py:3872); `plan_move` uses `cal = task_calendar(board, t)` for the moved task (models.py:2303) and `wcal = task_calendar(board, w)` for each dependent in `put` (models.py:2315) and in the push loop (models.py:2332); `project_by_id(None)` and `task_by_id(None)` return `None` (models.py:1289-1297), so a projectless task falls through to the board calendar without raising. The slot condition and shading both need only `country_code`/`_country_calendar` plus the already-existing `ax.weekends(cal)` (views.py:2359-2372) and `_gantt_field(..., weekends=...)` (views.py:3228-3258).

Security: no finding in scope. The lenient reader (`country_code` "exactly one of HOLIDAY_CODES", never raising) is the defense against hostile board JSON; the 1M-char string is rejected in O(1) (string `==` checks length first) and only the five codes ever reach the `holidays` package (`national_holidays` re-filters, dates.py:224). The `Team` select options and hints are fixed names from `COUNTRY_NAMES` joined by " + ", never user text, and the gantt slot is a 2-char code or `·` — no injection surface. A hand-edited nested `"extra": {"country": ...}` object is dropped silently by `_extra_keys` (same as the existing `date_links` flat-seat semantics), never raising; editing a task/project holding an unknown code canonicalizes it away on save, exactly as `date_links` already does.

## verdict: 0 BLOCKER, 1 MAJOR, 5 MINOR

## checks not run

- Full pytest / build: no incC3 code exists (`country_code`, `_country_calendar` absent; incC1/incC2 unbuilt), so the base suite cannot exercise the country resolution.
- Textual pilot AT-5421..5424 (the two dialogs, key `3`, `m`/`+`/`-`): require the built increment and a live TUI; not possible in a design snapshot.
- The post-incC1 seams the dialogs read — `COUNTRY_NAMES` (I-C1-1) and `staged_calendar` (I-C1-2): those files do not exist on this tree yet, so I verified only that the hint's data (board `settings["calendar"]["countries"]` and the five names) is reachable via the pinned interfaces, not the real incC1 functions.
- The live-hint pilot mechanics (programmatic `Select.value = ...` -> `Changed` -> `on_select_changed` rewrites the hint): verified in the Textual 8.2.8 source that `_watch_value` posts `Select.Changed` on any value set, but did not run it through a pilot; a test driving it programmatically still needs a `pilot.pause()` for the async message to land, which the test doc does not state.
- The 3-cell slot's exact cell/width arithmetic in a rendered frame: no code exists; TC-5642's full-text byte-identity is the guard the implementer must make pass.
