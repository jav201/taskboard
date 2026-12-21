# Test cases — incR0a, palette and legends (batch 2026-12-18-batch-02)

Requirements: `incR0a/01-requirements.md` (they win). Examples: `incR0a/examples/examples.json`
(every expected value is read from it, or from `incR0/audit/audit.json` for the shipped outcomes
LLR-5903.1 keeps; none is retyped, no width or position counted by hand). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`. Split from
`incR0/02-test-cases-R0.md` at E3 (R-E3-B9-1): R0b's cases (TC-7031..TC-7043, TC-7050..TC-7052)
moved to `incR0b/02-test-cases-R0b.md`.

Test files (all new):

| key | file | layer |
|---|---|---|
| P | `tests/test_palette_seat_app.py` | pilot: `ctrl+p` in the 10 views, the lens, the home, the capture pad, the Plan, the New project form, the agenda, the people directory, the milestone classes, the added list, the presentation, the tag picker, the help; typing; choosing; the strips |
| U | `tests/test_palette_seat_units.py` | layer 0: the seat rows and words, `palette_rows`, `palette_tier`, `works_in`, the two refusals, `SeatCommands.search` timed, the Global line, the key bar, the README row, the parser forms |
| F | `tests/palette_fixture.py` | R0a's seams (R0a owns it; incR0b does not import it): the examples loader, `need()` (lazy, so every file collects on base), P2's `plan_view_fixture` boards, TODAY frozen, the palette's rows read off `CommandList` |
| M | the owner's Windows pass (manual, a row of the batch-end checklist) | Windows Terminal: `ctrl+p` reaches the app |

Seams are lazy, so on base every file collects. RED on base: the palette lists no app command
(P); `Key` has no `words` and `palette_rows`/`palette_tier` do not exist (U fails at its `need()`
seam — that RED proves absence; the real RED control is the *NC*, run at E4). Timed cases take the
best of 3 (`time.perf_counter`) and run on the CI's windows-latest and on Linux. No real
clipboard, no network, `Path.home()` faked by `tests/conftest.py`.

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the owner uses (a key in the pilot), or through the public function the requirement names
at layer 0 when the requirement is about that function's output. *partial* = a layer-0 call that
stands beside a pilot test of the same rule, or a feed that is not the owner's terminal
*(E3-R0-18)*.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5901/1 | `palette.*.rows`, `palette.*.help`, `textual_listed` | P::test_at_5901_the_palette_lists_the_seat_everywhere | full |
| HLR-5902/1 | `search.*`, `search_es_first`, `search_more` | P::test_at_5902_the_owners_words | full |
| HLR-5903/1 | `gate_main`, `gate_screens`, `refuse_view`, `refuse_screen` | P::test_at_5903_choosing | full |
| HLR-5904/1 | `palette.kanban.rows` | P::test_at_5904_one_palette | full |
| HLR-5905/1 | `global.*`, `seat_r0a`, audit §A | P::test_at_5905_the_legends | full |
| HLR-5906/1 | `incR0/audit/probe-ctrl-p.txt`, contexts | P::test_at_5906_ctrl_p_opens_once | full |
| LLR-5901.1/1 | `seat_r0a.palette_rows`, 10 views and the lens | P::test_tc_7001_rows_in_every_context[views] | full |
| LLR-5901.1/2 | `gate_screens.<ctx>.listed` (9 screens) | P::test_tc_7001_rows_in_every_context[screens] | full |
| LLR-5901.2/1 | `palette.kanban.rows` | P::test_tc_7002_row_text | full |
| LLR-5901.2/2 | a row's prompt is plain `Text` (no spans from markup) | U::test_tc_7002_row_text_is_plain | partial |
| LLR-5901.3/1 | `palette.kanban.help` (22) | P::test_tc_7003_help_lines[scoped] | full |
| LLR-5901.3/2 | the 53 other rows | P::test_tc_7003_help_lines[none] | full |
| LLR-5901.4/1 | `palette.<view>.rows` × 10 | P::test_tc_7004_discovery_order[views] | full |
| LLR-5901.4/2 | over the Plan: the current view's order | P::test_tc_7004_discovery_order[plan] | full |
| LLR-5901.5/1 | `textual_listed` in the kanban | P::test_tc_7005_textual_rows_after[kanban] | full |
| LLR-5901.5/2 | `gate_screens.plan.textual_offered` holds `Maximize`, `.textual_listed` does not | P::test_tc_7005_textual_rows_after[plan] | full |
| LLR-5901.5/3 | `search_more['quit']` → one row | P::test_tc_7005_textual_rows_after[no-second-quit] | full |
| LLR-5901.6/1 | `search_more['theme']`, `['keys']`, `['quit']` | U::test_tc_7053_textual_rows_by_tier[titles] | partial |
| LLR-5901.6/2 | `search_more['s']`, `search_s_screenshot_index`, `search_s_seat_tier2_last` | P::test_tc_7053_textual_rows_by_tier[after-seat] | full |
| LLR-5901.6/3 | `search_max_over_plan` | P::test_tc_7053_textual_rows_by_tier[no-maximize] | full |
| LLR-5901.7/1 | `palette.home.rows`, `gate_screens.home.listed` | P::test_tc_7054_no_boards_row_on_the_home | full |
| LLR-5901.8/1 | `help_markup` | U::test_tc_7055_help_line_escaped | full |
| LLR-5901.8/2 | `palette.kanban.help` painted as written | P::test_tc_7055_help_line_escaped_in_the_palette | full |
| LLR-5902.1/1 | `search.<view>.<word>` (80) | P::test_tc_7006_owner_words | full |
| LLR-5902.1/2 | the same 80 through `SeatCommands.search` | U::test_tc_7006_owner_words_search | partial |
| LLR-5902.2/1 | `search_more['Q']`, `['q']` | U::test_tc_7007_tiers[key-case] | partial |
| LLR-5902.2/2 | `search_more['focus']`, `['proj']` | U::test_tc_7007_tiers[order] | partial |
| LLR-5902.2/3 | `search_more['Q']` typed in the palette | P::test_tc_7007_tiers_in_the_palette | full |
| LLR-5902.3/1 | `seat_r0a.q_label`, `seat_r0a.words` | U::test_tc_7008_names_and_words[seat] | full |
| LLR-5902.3/2 | `avisos` → row text without the words; `AVISOS` | P::test_tc_7008_names_and_words[painted] | full |
| LLR-5902.3/3 | `search_es_first` (the view words) typed in the palette | P::test_tc_7008_names_and_words[spanish] | full |
| LLR-5902.3/4 | `search_keynames_first` | U::test_tc_7059_keys_named_as_words | full |
| LLR-5902.4/1 | `search_more['pl\x00an']` (pasted into the input) | P::test_tc_7009_controls[nul] | full |
| LLR-5902.4/2 | `search_more['pl\x1b[31man']` | U::test_tc_7009_controls[escape] | partial |
| LLR-5902.5/1 | `search_more['[b]plan[/b]']` | P::test_tc_7010_markup_is_literal | full |
| LLR-5902.6/1 | `search_more['   ']` (78 rows) | P::test_tc_7011_spaces_list_every_row | full |
| LLR-5902.6/2 | `search_more['   ']` (78 rows) and `search_more['  NEW   Project ']` (`Q  New project`), through `SeatCommands.search` called directly, since Textual strips the typed query before the provider sees it (E4 mutfix, R-E4-B9-11/-12) | U::test_tc_7011_spaces_search_direct | full |
| LLR-5902.7/1 | `search_more['zzz']`, `↵` | P::test_tc_7012_no_match_runs_nothing | full |
| LLR-5902.8/1 | 10,000 `x`, best of 3 < 0.1 s | U::test_tc_7013_long_query_timed | full |
| LLR-5902.9/1 | `search_es_first['reunion']`, `['REUNIÓN']`, `['configuracion']` typed | P::test_tc_7056_accents_ignored | full |
| LLR-5902.9/2 | `search_es_casefold_only` (the NC's input) | U::test_tc_7056_accents_ignored_tier | partial |
| LLR-5902.10/1 | `search.<view>['proyecto nuevo']` × 10 | P::test_tc_7057_words_in_any_order | full |
| LLR-5903.1/1 | `p`, `Q`, `y` in the 10 views and the lens (33, outcomes `incR0/audit/audit.json`) | P::test_tc_7014_live_rows_act_as_their_key[batch8] | full |
| LLR-5903.1/2 | each view-scoped row in one live view (22) | P::test_tc_7014_live_rows_act_as_their_key[scoped] | full |
| LLR-5903.2/1 | `gate_main` refusals, 10 views (`gate_main_counts`) | P::test_tc_7015_refuse_where_not_live[views] | full |
| LLR-5903.2/2 | the gantt's `s`: board, view, stack unchanged | P::test_tc_7015_refuse_where_not_live[nothing-runs] | full |
| LLR-5903.3/1 | `gate_screens.home.gate` | P::test_tc_7016_refuse_over_screens[home] | full |
| LLR-5903.3/2 | `gate_screens.capture.gate` | P::test_tc_7016_refuse_over_screens[capture] | full |
| LLR-5903.3/3 | `gate_screens.plan.gate` | P::test_tc_7016_refuse_over_screens[plan] | full |
| LLR-5903.3/4 | `gate_screens.form.gate` | P::test_tc_7016_refuse_over_screens[form] | full |
| LLR-5903.3/5 | `gate_screens.{agenda,people,marks,added,present,picker}.gate` | P::test_tc_7016_refuse_over_screens[held-and-modal] | full |
| LLR-5903.4/1 | `gate_screens.home.runs` | P::test_tc_7017_screen_keys_run[home] | full |
| LLR-5903.4/2 | `gate_screens.plan.runs` (`q` asks the shipped question) | P::test_tc_7017_screen_keys_run[plan] | full |
| LLR-5903.4/3 | `gate_screens.capture.runs`; `A` refused, the pad and its text stay | P::test_tc_7017_screen_keys_run[capture] | full |
| LLR-5903.4/4 | `gate_screens.form.runs` | P::test_tc_7017_screen_keys_run[form] | full |
| LLR-5903.4/5 | `gate_screens.agenda.runs` | P::test_tc_7017_screen_keys_run[agenda] | full |
| LLR-5903.5/1 | kanban `?` `?` `s` | P::test_tc_7018_help_closes_first[help] | full |
| LLR-5903.5/2 | gantt `?` `m` `ctrl+p` `s` | P::test_tc_7018_help_closes_first[map] | full |
| LLR-5903.6/1 | the gantt's `s`, the Plan's `y`: severity, title, markup, the tray | P::test_tc_7019_refusal_notice | full |
| LLR-5903.7/1 | `join_or`, `refuse_view.esc` | U::test_tc_7020_join | partial |
| LLR-5903.8/1 | `ctrl+p` `esc` in the kanban | P::test_tc_7021_close_runs_nothing[kanban] | full |
| LLR-5903.8/2 | `ctrl+p` `esc` on the Plan (field text kept) | P::test_tc_7021_close_runs_nothing[plan] | full |
| LLR-5904.1/1 | kanban `?` `?` → Textual's palette with `palette.kanban.rows` | P::test_tc_7022_help_opens_the_same_palette | full |
| LLR-5904.1/2 | `taskboard.modals` has no `CommandPalette`; the hint row | U::test_tc_7022_one_palette_class | partial |
| LLR-5905.1/1 | `seat_r0a.ctrl_p_row`, `ctrl_p_index` | U::test_tc_7023_ctrl_p_in_the_seat | full |
| LLR-5905.1/2 | the running app's bindings: one `command_palette` | P::test_tc_7023_one_palette_binding | full |
| LLR-5905.2/1 | `global.<view>.r0a`, `rows_r0a` × 10 | P::test_tc_7024_global_line | full |
| LLR-5905.3/1 | audit §A legend cells, 11 contexts | P::test_tc_7025_keys_band_where_live | full |
| LLR-5905.4/1 | `key_bar_plain` shipped == R0a, 80 cases | U::test_tc_7026_key_bar_unchanged | full |
| LLR-5905.5/1 | the README row | U::test_tc_7027_readme_row | full |
| LLR-5905.5/2 | the law guard on the new seat | U::test_tc_7027_readme_law | full |
| LLR-5906.1/1 | `\x10` → `ctrl+p` | U::test_tc_7028_key_forms[windows] | partial |
| LLR-5906.1/2 | `CSI 112;5 u` → `ctrl+p` | U::test_tc_7028_key_forms[kitty] | partial |
| LLR-5906.1/3 | Windows Terminal: `ctrl+p` opens the app's palette; WT Settings → Actions holds no `ctrl+p` | M::TC-7058 the owner's Windows pass | full |
| LLR-5906.2/1 | 22 contexts open one palette | P::test_tc_7029_ctrl_p_everywhere | full |
| LLR-5906.2/2 | `ctrl+p` inside the palette: still one | P::test_tc_7029_no_second_palette | full |
| LLR-5906.3/1 | the `d` strip | P::test_tc_7030_strips_hold_ctrl_p[when] | full |
| LLR-5906.3/2 | the `E` strip | P::test_tc_7030_strips_hold_ctrl_p[entry] | full |

AT ids TC-7044..TC-7049 name the six AT rows above (TC-7044 = AT-5901 … TC-7049 = AT-5906) for
the trace. TC-7053..TC-7059 are R0a's E3 additions (TC-7058 is the manual Windows case); R0b's
new cases start at TC-7060.

## Re-baselines E4 must make (each with its reason)

- `tests/test_legend.py` (20 references), `tests/test_lens_app.py` (8), `tests/test_lens_drawn_app.py`
  (4), `tests/test_colour_budget_app.py` (3), `tests/test_setup_help.py` (2),
  `tests/test_modal_keys.py` (1): they type into `#palette-input` of the retired
  `modals.CommandPalette`; they drive the same palette through `ctrl+p` (or `?` then `?`) and its
  `CommandInput` (R-E1-R0-2, R-OWN-9-1).
- `tests/test_colour_budget_app.py:571` reads `#palette-input:focus`: the assertion retires with
  the class (LLR-202.2 amended, E3-R0-10).
- `tests/test_modal_keys.py:269-287`: INVENTORY's `"CommandPalette": {}` row goes, and TC-2407's
  both-ways law (`:329`) then holds over the modals that remain (E3-R0-11).
- `tests/test_quick_add.py:1619` (`assert len(KEYMAP) == 75`) → 76: the `^p` seat row (E3-R0-11).
- `tests/test_stage_gantt_keys.py:468` (`MERGED_KEYMAP_LEN + 2 + 1 + 1`): one more for the `^p`
  seat row (E3-R0-11).
- `tests/test_keymap.py::test_the_palette_includes_palette_only_globals` reads
  `palette_commands`: it reads `palette_rows` (every global in every view's rows).
- `tests/test_plan_keep_units.py` (`Q New proj` on the help's pinned line, HLR-5851) and
  `tests/test_plan_view_units.py:242-270`: `Q New project`, and `^p Palette` first on the line.
- `tests/test_help_keys.py`: the Global line gains `^p Palette` (4 rows at 80×24 as before; 3 at
  118×30).

Batch end (the canon fold, R-E4-B9-12): +1 row — LLR-5902.6/2, the E4 mutfix test
`test_tc_7011_spaces_search_direct` (`evidence/e4-mutfix-b9.md`); 78 case rows in all.
