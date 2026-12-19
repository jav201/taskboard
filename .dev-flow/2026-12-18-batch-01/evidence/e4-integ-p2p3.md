# E4 integration — P2 (the Plan view) + P3 (keep), batch 2026-12-18-batch-01

Integrator: E4 (Claude, Opus 5.5), 2026-12-18. Worktree `taskboard-wt/p23-integ`, branch
`integ/p2-p3` at `5ec0880` (= `feat/ux-a-batch8-plan` 568314d [P0+P1 integrated GREEN] + the
merged `e4/p3-impl` (holds `e4/p2-impl`), `e4/p2-test`, `e4/p3-test`), plus the uncommitted
integrator edits below. No git command changed state (read-only `git show`/`ls-tree`/`archive`
only); every run used `HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python`,
cwd the worktree (or the named `/tmp` copy), in parallel processes. ~/.taskboard, the clipboard
and other worktrees were not touched.

**Outcome: GREEN for P2/P3, with one pre-existing RED that is not theirs.** 3,263 passed,
8 skipped (platform/host), 1 failed: `test_prism_laws::test_no_literal_in_the_source_can_emit_
the_second_person`, RED on 568314d (P0+P1) before any P2/P3 change, from two P0 strings
(§ 5, finding F-1 for the conductor). One product defect fixed test-first (R-E4-B8-21). The
auto-merged test files held no duplicated or contradicting re-baselines: the P3 tester's
`p`→`Q` edits and the P0/P1 integrator's edits touch different lines; the only contradiction was
in the examples (their base predated P0's `y`), fixed by R-E4-B8-14/23.

## 1. First run on the integrated tree (before any edit)

Run on a byte copy `/tmp/p23-snap` (tar of the worktree without `.git`), so the edits could
proceed meanwhile; `taskboard: /tmp/p23-snap/taskboard/__init__.py`.

| group | files | result | red |
|---|---|---|---|
| A P2 new | test_plan_view_app, _units | 26 failed, 212 passed, 1 skipped | § 2 rows 9–13 |
| B P3 new | test_plan_keep_app, _units, test_plan_quit_app | 4 failed, 71 passed | README rows absent |
| C | test_tray_app | 1 failed, 221 passed, 1 skipped | AT-5801 census 195 ≠ 192 |
| D P0/P1 new | test_tray_keys, _model, test_plan_grammar/_ladder/_schedule, test_stage_solo | 2 failed, 181 passed | TC-6646 (75), TC-6601 (156) |
| E law guards (8) | census, sites, keymap, readme, colour budget, hygiene, english, help_keys | 2 failed, 90 passed | README has no `Q`; `Fase 2 ~` |
| F, G, H `p`→`Q` re-baselined + stages_fixture users | 17 files | 605 passed, 2 skipped | — |
| I key-count readers | quick_add, stage_gantt_keys, status_line, added_list, present_entries_keys, followup_notice | 5 failed, 228 passed | TC-6175, 6412, 6214, 4321, 6453 |
| J, K, L, M keymap/README/`p` readers | 30 files | 2 failed, 1,160 passed, 3 skipped | TC-4413 (README `Q`), prism law |

## 2. Every fix (file:line after the edit · cause · side · ruling)

### Rulings applied

| # | file:line | cause | side | ruling |
|---|---|---|---|---|
| 1 | `taskboard/plan_view.py:70`; `incP2/examples/compute_examples.py:628,665`; `incP2/01-requirements.md:600-606` (LLR-5844.7); `incP2/graph-P2.cw.md:288,290` | `test_english` TC-206 flags `Fase 2 ~` | code + req | **R-E4-B8-13**: the cue reads `Phase 2 ~`; requirement, examples and graph amended (lint `not read=0`). The owner's typed `Fase 2 ~` (`keys_on_line`) is input, unchanged |
| 2 | `incP2/examples/compute_examples.py:45-77,275,683,706`; `incP3/examples/compute_examples.py:226,246,260`; both `examples.json` regenerated | the examples' "before" values (shipped `p` row, help list, hint sites, `Q` free, law hits, `tests_pressing_p`) were computed on a base without P0's `y` | records | **R-E4-B8-14/23**, re-run on the integrated tree, never retyped. **Deviation, flagged:** instead of dropping the base-state asserts, the scripts read those values from P2/P3's base `ecfb236` (P0+P1) with read-only `git show` (the seam P3's script already used for the README); every assert then holds and none is dropped. Reason: dropping them would make LLR-5840.6's help check compare the seat with itself, make `seat.shipped_p`, `Q_free_before`, `law.hits_on_base` false, and turn 3 test asserts RED. Engine values are unchanged from the E3 mirror (`provenance.engine` now `taskboard.plan (P1)`) — no P1/P2 seam |
| 3 | `tests/plan_keep_fixture.py:658-668` (`help_entries`); `tests/test_plan_view_units.py:243-262` (docstrings) | after #2 the examples hold `y Notices`; the P3 shim merged it again (would pin it twice); P2's shim now sets apart P3's `Q New proj` | test | **R-E4-B8-23**: `after_p3` used as is, plus an assert that `y` follows `S` (stronger); P2's shim unchanged in code |
| 4 | `incP3/01-requirements.md:307-312` (LLR-5851.2), `:469`; `incP3/02-test-cases-P3.md:127`; `incP2/01-requirements.md:888-890` | with `y` the help line grows at content width 103 (118×30), not 96–97 (110×24): `grows` = [60, 103, 192]; `p Plan` alone shortens it at 192 | req | **R-E4-B8-23** (118×30 is 3 rows) |
| 5 | `incP2/examples/compute_examples.py:706` (`GLYPHS`), `tests/test_plan_view_app.py:487-488` (comment) | `↵` (U+21B5, N) and `—` (U+2014, A) are the Plan's own glyphs | records | **R-E4-B8-15** |
| 6 | `tests/test_plan_quit_app.py:235-305` (TC-6909 `capture-guard-first` extended, new arm `capture-armed`) → `taskboard/app.py:3445-3473` (`action_quit`) | from the capture view an unsaved pad was written and the app quit at once, losing a waiting Plan draft; the armed second quit did the same | **code** | **R-E4-B8-21**, test first: RED 2/2 (§ 4.1), then the fix: the capture guard acts as shipped (write; or warn and arm on a failed write), and where it would quit, the quit question asks while a draft waits; `y` quits (no pending retry after the guard, as shipped). LLR-5860.2 and .6 amended (`incP3/01-requirements.md:349-352,375-380`, case row LLR-5860.6/4) |
| 7 | `tests/test_quick_add.py:1614-1620` (TC-6175 → 75); `tests/test_stage_gantt_keys.py:465-470` (TC-6412 `+2+1+1`, one `Q`); `tests/test_tray_keys.py:301-304` (`keymap_len_after + 1`, one `Q`); `tests/test_added_list.py:883-887` (TC-4321 `Q` after `p`) | P3's `Q` row | test | **R-E4-B8-22**, each with a comment |
| 8 | `README.md:180` (Key Reference cell), `:312-313` (`p` Plan, `Q` / `P` rows in `## Keys`), `:350` (Projects line) | `Q` bound but undocumented (`test_keymap` README guard, TC-4413, TC-6862 ×3, AT-5851) | doc | **R-E4-B8-5**, LLR-5851.3: P3's `readme.rows`/`key_reference_cell`/`projects_prose` written verbatim from `examples.json` |

### Integrator rulings on findings no ruling names (each: the requirement wins)

| # | file:line | cause | side | ruling |
|---|---|---|---|---|
| 9 | `tests/test_plan_view_app.py:270,274,675,924,1342-1347,1713,1750,1920,2161,2292` (TC-6805 ×3, TC-6817 ×2, TC-6823 ×7, TC-6831 ×2, TC-6842, TC-6843 ×2, TC-6864 ×3, AT-5843, AT-5846) | the product draws ` ▾ <project>`, ` ▸ <read-back>` and `  … <N> more rows`; the tests pinned them at column 0 | test | **E4-P23-1**: LLR-5842.6/5843.3/5844.6 do not pin a column; the owner-approved variant A (`prototypes/plan/v_plan_a.py`: `" " + prow_label`, `" " + echo`, `"  … {rest} more rows"`; verdict 2026-12-18) draws these margins and the P2 build follows it. Re-pinned to the exact margins (an exact column, no weakening) |
| 10 | `tests/test_plan_view_app.py:437-441` (TC-6810 ticks) | `screen._timers` holds Textual 8.2.8's own `screen_update` interval (`Screen._update_timer`), present on every screen | test | **E4-P23-2**, LLR-5841.6 / E3-P2-13: the toolkit's timer is set apart by name; the Plan still runs no interval of its own |
| 11 | `tests/test_plan_view_app.py:1994-1995` (TC-6865 `late`) | `KeyError: 'rule_where'`: only `scenarios.typed` repeats the rule's words | test | **E4-P23-3**: `copy.rule_where` (the same text) |
| 12 | `tests/test_plan_view_app.py:1159,1168,1176-1181` (TC-6828 `fifo`), `:2194-2201` (AT-5844) | the FIFO, registered before start, made `BoardsHome._load` → `peek_board` hit the test's block guard at start-up (the app never left the home) | test | **E4-P23-4 / R-E4-B8-17** (pre-existing, backlog B8-3): the FIFO is made, and the guard armed, after the home is left; the Plan's own path is still checked (opens within 1 s, `unreadable`, never opened) |
| 13 | `taskboard/plan_view.py:53-58,326`, `:66-70`; `incP2/examples/compute_examples.py:607-609,625-629`; `incP2/graph-P2.cw.md:290` | `test_prism_laws` (the app's register: no second person) flags P2's `~ from your finished stages`, `…from your finished stages (~)`, `…from your history` | code + req | **E4-P23-5**, R-E4-B8-13's rule applied to the same increment's copy (a law guard gets no exemption; the copy changes): `your` dropped (`~ from finished stages`, `from finished stages (~)`, `from history`). **Flag for E5:** owner-visible copy |
| 14 | `tests/test_status_line.py:95-97,1395-1404` (TC-6214) | `p` is `plan`/`Plan` and `Q` → `add_project` follows it | test | **E4-P23-6**, R-E4-B8-22's cause (LLR-5840.6, .5851.2; LLR-5679.1 scoped to its tree, E3-P0-6): the snapshot with `seat.p` (P2 examples) in place of the shipped `p` row, after an assert that it was `seat.shipped_p`, and `seat.Q` (P3 examples) after it; 75 rows |
| 15 | `tests/test_present_entries_keys.py:37-42,98-112` (TC-6453) | LLR-5739.1's "no app key added" sees `p`→`plan`, `Q`→`add_project`; the shipped `p`→`add_project` moved | test | **E4-P23-7**, E3-P0-6 as for incP0's `y`: the two pairs set apart, the moved pair asserted in the shipped set and absent now, plus exact asserts that `p`/`Q` bind exactly `{(p, plan), (Q, add_project)}` in BINDINGS and KEYMAP |
| 16 | `tests/test_tray_app.py:400-406` (AT-5801); `tests/test_tray_model.py:182-184` (TC-6601) | P2/P3 add 3 `Plan`-titled `notify` calls in app.py (`action_plan`'s refusal, `keep_plan` ×2), each `markup=False` | test | **E4-P23-8**, R-E4-B8-6's rule (real counts): app.py 158, total 195; TC-6601 sets apart `title=PLAN_TITLE` sites (new, not shipped): 153 = 154 − 1 |

### Checked, no edit

- **R-E4-B8-24 (one clock):** `plan_view.py:20` imports `date`; the only reads are `date.today()`
  at `:798`, `:830`, through the module's `date` name; `on_date_change` gets `_tick`'s
  `date.today()`. Both fixtures freeze `taskboard.plan_view.date` (`plan_view_fixture.freeze`,
  `plan_keep_fixture._DATE_MODULES`). `plan.py` reads no clock.
- **E3-P0-19 (`test_help_keys.py`):** `help_global` recomputed on the merged seat (gantt): `o i p
  Q P f c R A N n @ % I S y`; rows by width 36: 9, 56: 5, **60: 5** (was 4 on P0's seat), 69: 4,
  96/97/103/104: 3, 192: 2. `test_help_keys.py` computes every expected row from `KEYMAP` and
  pins no count, so the re-baseline is a no-op: **no edit**; it passes (group E).
- **R-E4-B8-16, -17, -18:** accepted as delivered; -17 used in #12.
- KEYMAP 75 rows, `app_bindings()` 75. `notify` census (AST): app.py 158, modals.py 37,
  plan_view.py 2 (not in the census files); every new call `markup=False`.

## 3. Product changes (all of them)

- `taskboard/app.py` `action_quit` (#6, R-E4-B8-21).
- `taskboard/plan_view.py` the cue (#1) and the second person (#13).

## 4. The runs (pasted)

### 4.1 R-E4-B8-21 RED (before the fix, the extended test)

```
taskboard: /home/javierg/github/taskboard-wt/p23-integ/taskboard/__init__.py
$ python -m pytest -q -p no:cacheprovider tests/test_plan_quit_app.py::test_tc_6909_no_waiting_draft_quits_as_today
E                   AssertionError: [('flush', True)]
E                   assert [('flush', True)] == [('flush', Tr...onfirmModal')]
E                   AssertionError: [('flush', False)]
E                   assert [('flush', False)] == [('flush', Fa...onfirmModal')]
FAILED tests/test_plan_quit_app.py::test_tc_6909_no_waiting_draft_quits_as_today[capture-guard-first]
FAILED tests/test_plan_quit_app.py::test_tc_6909_no_waiting_draft_quits_as_today[capture-armed]
2 failed, 2 passed
```

### 4.2 Final runs (R1, after every edit; 15 groups in parallel, each its own HOME)

Every transcript starts with the same three lines (only the label differs):

```
# run R1-<group> 2026-12-18T12:25:08-06:00 tree /home/javierg/github/taskboard-wt/p23-integ
taskboard: /home/javierg/github/taskboard-wt/p23-integ/taskboard/__init__.py
python: 3.14.10
```

```
$ python -m pytest -q -p no:cacheprovider tests/test_plan_view_app.py tests/test_plan_view_units.py
238 passed, 1 skipped in 271.92s (0:04:31)                                   exit=0   [A P2 new]
$ ... tests/test_plan_keep_app.py tests/test_plan_keep_units.py tests/test_plan_quit_app.py
76 passed in 147.95s (0:02:27)                                               exit=0   [B P3 new]
$ ... tests/test_tray_app.py
222 passed, 1 skipped in 273.12s (0:04:33)                                   exit=0   [C]
$ ... tests/test_tray_keys.py tests/test_tray_model.py tests/test_plan_grammar.py tests/test_plan_ladder.py tests/test_plan_schedule.py tests/test_stage_solo.py
183 passed in 28.77s                                                         exit=0   [D P0/P1 new]
$ ... tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py tests/test_english.py tests/test_help_keys.py
92 passed in 138.12s (0:02:18)                                               exit=0   [E law guards]
$ ... tests/test_app.py tests/test_date_echo.py tests/test_date_echo_app.py tests/test_edit_window.py tests/test_emoji_picker.py tests/test_lens_app.py tests/test_modal_keys.py
341 passed, 2 skipped in 330.65s (0:05:30)                                   exit=0   [F p→Q]
$ ... tests/test_project_order_app.py tests/test_project_tags.py tests/test_project_tags_app.py tests/test_team_country.py tests/test_team_country_app.py tests/test_stage_editor_app.py
155 passed in 231.25s (0:03:51)                                              exit=0   [G p→Q]
$ ... tests/test_entries_app.py tests/test_people_email.py tests/test_stage_save_app.py tests/test_stages_model.py
109 passed in 101.65s (0:01:41)                                              exit=0   [H stages_fixture]
$ ... tests/test_quick_add.py tests/test_stage_gantt_keys.py tests/test_status_line.py tests/test_added_list.py tests/test_present_entries_keys.py tests/test_followup_notice.py
233 passed in 332.62s (0:05:32)                                              exit=0   [I key counts]
$ ... tests/test_archive.py tests/test_boards_home.py tests/test_capture_view.py tests/test_capture_wait.py tests/test_dependencies.py tests/test_entries.py tests/test_hotfix_2026_11_05.py tests/test_kanban_priority.py
490 passed, 1 skipped in 214.47s (0:03:34)                                   exit=0   [J keymap readers]
$ ... tests/test_legend.py tests/test_lens_drawn_app.py tests/test_lens_drawn.py tests/test_lens.py tests/test_link_picker.py tests/test_links.py tests/test_marks_manager.py tests/test_milestones.py tests/test_momentum.py tests/test_people_view.py
252 passed in 118.83s (0:01:58)                                              exit=0   [K]
$ ... tests/test_present_backlog_round.py tests/test_present_html_export.py tests/test_prism_laws.py tests/test_project_order.py tests/test_report_export_app.py tests/test_report.py tests/test_when_strip_app.py tests/test_when_strip.py
FAILED tests/test_prism_laws.py::test_no_literal_in_the_source_can_emit_the_second_person
1 failed, 278 passed, 2 skipped in 92.65s (0:01:32)                          exit=1   [L — F-1, § 5]
$ ... tests/test_gantt_board.py tests/test_milestone_offer.py tests/test_stage_gantt_frame.py tests/test_stage_gantt_lower.py
141 passed in 173.27s (0:02:53)                                              exit=0   [M p-press grep]
$ ... tests/test_home_deferred_start.py tests/test_inbox_store.py tests/test_startup_backdrop.py tests/test_tick_label.py tests/test_sync_fields.py tests/test_milestone_row.py
332 passed, 1 skipped in 109.25s (0:01:49)                                   exit=0   [N quit/_tick readers, 12:32:32]
$ ... tests/test_perf_floor.py tests/test_boards_forms.py tests/test_boards_move.py tests/test_present_all.py
121 passed in 83.46s (0:01:23)                                               exit=0   [O, 12:32:32]
```

Total: 3,263 passed, 8 skipped, 1 failed (F-1), 3,272 collected. Not the whole suite (by the
brief).

Skips, all platform/host: LLR-5842.8's windows-latest timing arm (A2); TC-6671's Windows path
case; 2 × `test_app` and 1 × `test_hotfix_2026_11_05` Windows clipboard; 2 × playwright not
installed (`report_browser.py:28`); 1 in `test_inbox_store` (Pillow, junction or symlink
unavailable on this host). Not run here: windows-latest (CI).

## 5. F-1 for the conductor: the prism law is RED from P0, before P2/P3

```
# /tmp/p01-tree = git archive 568314d (feat/ux-a-batch8-plan, P0+P1 integrated)
taskboard: /tmp/p01-tree/taskboard/__init__.py
$ python -m pytest -q -p no:cacheprovider tests/test_prism_laws.py
E       AssertionError: literals in the app's voice: [('app.py', '{name} is not open and not one of your boards. '), ('app.py', '{name} is no longer one of your boards. Nothing was opened.')]
1 failed, 10 passed in 0.48s
```

The strings are P0's required copy (LLR-5813.2, § Definitions; `app.py:3813,3816`
`_tray_jump`, from 29d39b4); the P0/P1 integration did not run `test_prism_laws`. P2's three
offenders are fixed (#13); P0's are not changed here (P0-owned copy, its requirement, examples
and tests). Ruling needed: the R-E4-B8-13 rule (copy changes, e.g. "not a registered board") or
a named exemption.

## 6. trace_check (pasted)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/inc*/01-requirements.md" --base 9cf0f6c --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP0/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP3/01-requirements.md
trace_check: 10 US, 268 active requirements (1 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 4 gap(s)
exit=1
```

Only the EVID line each increment expects before E5.

## 7. For the next workers (E5)

1. Owner-visible copy changed at E4: the cue `Phase 2 ~`, the legend `~ from finished stages`,
   the cues without `your`; and the quit question now also follows the capture pad's write.
2. The Plan's rows keep variant A's margins (` ▾ `, ` ▸ `, `  … `): read shots against
   `v_plan_a.py`, not column 0; F-1 (P0's two strings) waits on a conductor ruling.
3. Windows: LLR-5842.8's timing arm and R-E4-B8-12 run on windows-latest only; B8-3 (the home
   peeks a registered FIFO at start-up) is still open.
