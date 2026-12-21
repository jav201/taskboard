# Test cases — incR0, palette, legends and 80×24 (batch 2026-12-18-batch-02)

> **Superseded at E3 (R-E3-B9-1):** the cases moved to `incR0a/02-test-cases-R0a.md` and
> `incR0b/02-test-cases-R0b.md`. This file is E1's record.

Requirements: `incR0/01-requirements.md` (they win). Examples: `incR0/examples/examples.json`
(every expected value is read from it, or from `incR0/audit/audit.json` for the shipped outcomes
LLR-5903.1 keeps; none is retyped, no width or position counted by hand). Format: the tester card
(`/home/javierg/.claude/skills/dev-flow/roles/tester.md`), one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new):

| key | file | layer |
|---|---|---|
| P | `tests/test_palette_seat_app.py` | pilot: `ctrl+p` in the 10 views, the lens, the home, the capture pad, the Plan, the New project form, the help; typing; choosing; the strips |
| U | `tests/test_palette_seat_units.py` | layer 0: the seat rows, `palette_rows`, `palette_tier`, `works_in`, the two refusals, `SeatCommands.search` timed, the Global line, the key bar, the README row, the parser forms |
| B | `tests/test_stage_one_cell.py` | layer 0: `views._stage_cells` on the synthetic axes and the seeded sweep |
| W | `tests/test_r0_80x24_app.py` | pilot: the Plan at 80×24 (typed, deadline), `plan_widths`; the help at 80×24, 118×30, 194×29, 196×62 |
| F | `tests/palette_fixture.py` | shared seams: the examples loader, `need()` (lazy, so every file collects on base), P2's `plan_view_fixture` boards, TODAY frozen, the palette's rows read off `CommandList` |

Seams are lazy, so on base every file collects. RED on base: the palette lists no app command
(P), `Key` has no `words` and `palette_rows`/`palette_tier` do not exist (U fails at its `need()`
seam — that RED proves absence; the real RED control is the *NC*, run at E4), `_stage_cells`
draws the lone `┫` (B), the chip reads `deadli…` and the Legend lines end in `…` (W). Timed
cases take the best of 3 (`time.perf_counter`) and run on the CI's windows-latest and on Linux.
No real clipboard, no network, `Path.home()` faked by `tests/conftest.py`.

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the owner uses (a key in the pilot), or through the public function the requirement names
at layer 0 when the requirement is about that function's output. *partial* = a layer-0 call that
stands beside a pilot test of the same rule.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5901/1 | `palette.*.rows`, `palette.*.help`, `audit.surveys.*.ctrlp_discovery` | P::test_at_5901_the_palette_lists_the_seat_everywhere | full |
| HLR-5902/1 | `search.*`, `search_more` | P::test_at_5902_the_owners_words | full |
| HLR-5903/1 | `gate_main`, `gate_screens`, `refuse_view`, `refuse_screen` | P::test_at_5903_choosing | full |
| HLR-5904/1 | `palette.kanban.rows` | P::test_at_5904_one_palette | full |
| HLR-5905/1 | `global.*`, `seat_r0`, audit §A | P::test_at_5905_the_legends | full |
| HLR-5906/1 | `audit/probe-ctrl-p.txt`, contexts | P::test_at_5906_ctrl_p_opens_once | full |
| HLR-5907/1 | `plan_80x24.typed.lanzamiento_after`, `bar_units` | W::test_at_5907_one_cell_stage | full |
| HLR-5908/1 | `plan_80x24.deadline.frame_after` | W::test_at_5908_the_deadline_chip | full |
| HLR-5909/1 | `help.*` | W::test_at_5909_the_legend_column | full |
| LLR-5901.1/1 | `seat_r0.palette_rows`, 10 views | P::test_tc_7001_rows_in_every_context[views] | full |
| LLR-5901.1/2 | lens, home, capture pad, Plan, form | P::test_tc_7001_rows_in_every_context[screens] | full |
| LLR-5901.2/1 | `palette.kanban.rows` | P::test_tc_7002_row_text | full |
| LLR-5901.2/2 | a row's prompt is plain `Text` (no spans from markup) | U::test_tc_7002_row_text_is_plain | partial |
| LLR-5901.3/1 | `palette.kanban.help` (22) | P::test_tc_7003_help_lines[scoped] | full |
| LLR-5901.3/2 | the 53 other rows | P::test_tc_7003_help_lines[none] | full |
| LLR-5901.4/1 | `palette.<view>.rows` × 10 | P::test_tc_7004_discovery_order[views] | full |
| LLR-5901.4/2 | over the Plan: the current view's order | P::test_tc_7004_discovery_order[plan] | full |
| LLR-5901.5/1 | `audit.surveys.4.ctrlp_discovery` | P::test_tc_7005_textual_rows_after[kanban] | full |
| LLR-5901.5/2 | `audit.surveys.p.ctrlp_discovery` (`Maximize`) | P::test_tc_7005_textual_rows_after[plan] | full |
| LLR-5902.1/1 | `search.<view>.<word>` (50) | P::test_tc_7006_owner_words | full |
| LLR-5902.1/2 | the same 50 through `SeatCommands.search` | U::test_tc_7006_owner_words_search | partial |
| LLR-5902.2/1 | `search_more['Q']`, `['q']` | U::test_tc_7007_tiers[key-case] | full |
| LLR-5902.2/2 | `search_more['focus']`, `['proj']` | U::test_tc_7007_tiers[order] | full |
| LLR-5902.2/3 | `search_more['Q']` typed in the palette | P::test_tc_7007_tiers_in_the_palette | full |
| LLR-5902.3/1 | `seat_r0.q_label`, `seat_r0.y_words` | U::test_tc_7008_names_and_words[seat] | full |
| LLR-5902.3/2 | `avisos` → row text without the words; `AVISOS` | P::test_tc_7008_names_and_words[painted] | full |
| LLR-5902.4/1 | `search_more['pl\x00an']` (pasted into the input) | P::test_tc_7009_controls[nul] | full |
| LLR-5902.4/2 | `search_more['pl\x1b[31man']` | U::test_tc_7009_controls[escape] | full |
| LLR-5902.5/1 | `search_more['[b]plan[/b]']` | P::test_tc_7010_markup_is_literal | full |
| LLR-5902.6/1 | `search_more['   ']` | P::test_tc_7011_spaces_list_every_row | full |
| LLR-5902.7/1 | `search_more['zzz']`, `↵` | P::test_tc_7012_no_match_runs_nothing | full |
| LLR-5902.8/1 | 10,000 `x`, best of 3 < 0.1 s | U::test_tc_7013_long_query_timed | full |
| LLR-5903.1/1 | `p`, `Q`, `y` in the 10 views and the lens (33, outcomes `audit.json`) | P::test_tc_7014_live_rows_act_as_their_key[batch8] | full |
| LLR-5903.1/2 | each view-scoped row in one live view (22) | P::test_tc_7014_live_rows_act_as_their_key[scoped] | full |
| LLR-5903.2/1 | `gate_main` refusals, 10 views (`gate_main_counts`) | P::test_tc_7015_refuse_where_not_live[views] | full |
| LLR-5903.2/2 | the gantt's `s`: board, view, stack unchanged | P::test_tc_7015_refuse_where_not_live[nothing-runs] | full |
| LLR-5903.3/1 | `gate_screens.home.gate` | P::test_tc_7016_refuse_over_screens[home] | full |
| LLR-5903.3/2 | `gate_screens.capture.gate` | P::test_tc_7016_refuse_over_screens[capture] | full |
| LLR-5903.3/3 | `gate_screens.plan.gate` | P::test_tc_7016_refuse_over_screens[plan] | full |
| LLR-5903.3/4 | `gate_screens.modal.gate` | P::test_tc_7016_refuse_over_screens[form] | full |
| LLR-5903.4/1 | `gate_screens.home.runs` | P::test_tc_7017_screen_keys_run[home] | full |
| LLR-5903.4/2 | `gate_screens.plan.runs` (`q` asks the shipped question) | P::test_tc_7017_screen_keys_run[plan] | full |
| LLR-5903.4/3 | `gate_screens.modal.runs` | P::test_tc_7017_screen_keys_run[form] | full |
| LLR-5903.5/1 | kanban `?` `?` `s` | P::test_tc_7018_help_closes_first[help] | full |
| LLR-5903.5/2 | gantt `?` `m` `ctrl+p` `s` | P::test_tc_7018_help_closes_first[map] | full |
| LLR-5903.6/1 | the gantt's `s`, the Plan's `y`: severity, title, markup, the tray | P::test_tc_7019_refusal_notice | full |
| LLR-5903.7/1 | `join_or`, `refuse_view.esc` | U::test_tc_7020_join | full |
| LLR-5903.8/1 | `ctrl+p` `esc` in the kanban | P::test_tc_7021_close_runs_nothing[kanban] | full |
| LLR-5903.8/2 | `ctrl+p` `esc` on the Plan (field text kept) | P::test_tc_7021_close_runs_nothing[plan] | full |
| LLR-5904.1/1 | kanban `?` `?` → Textual's palette with `palette.kanban.rows` | P::test_tc_7022_help_opens_the_same_palette | full |
| LLR-5904.1/2 | `taskboard.modals` has no `CommandPalette`; the hint row | U::test_tc_7022_one_palette_class | partial |
| LLR-5905.1/1 | `seat_r0.ctrl_p_row`, `ctrl_p_index` | U::test_tc_7023_ctrl_p_in_the_seat | full |
| LLR-5905.1/2 | the running app's bindings: one `command_palette` | P::test_tc_7023_one_palette_binding | full |
| LLR-5905.2/1 | `global.<view>.r0`, `rows_r0` × 10 | P::test_tc_7024_global_line | full |
| LLR-5905.3/1 | audit §A legend cells, 11 contexts | P::test_tc_7025_keys_band_where_live | full |
| LLR-5905.4/1 | `key_bar_plain` shipped == R0, 80 cases | U::test_tc_7026_key_bar_unchanged | full |
| LLR-5905.5/1 | the README row | U::test_tc_7027_readme_row | full |
| LLR-5905.5/2 | the law guard on the new seat | U::test_tc_7027_readme_law | full |
| LLR-5906.1/1 | `\x10` → `ctrl+p` | U::test_tc_7028_key_forms[windows] | full |
| LLR-5906.1/2 | `CSI 112;5 u` → `ctrl+p` | U::test_tc_7028_key_forms[kitty] | full |
| LLR-5906.2/1 | 16 contexts open one palette | P::test_tc_7029_ctrl_p_everywhere | full |
| LLR-5906.2/2 | `ctrl+p` inside the palette: still one | P::test_tc_7029_no_second_palette | full |
| LLR-5906.3/1 | the `d` strip | P::test_tc_7030_strips_hold_ctrl_p[when] | full |
| LLR-5906.3/2 | the `E` strip | P::test_tc_7030_strips_hold_ctrl_p[entry] | full |
| LLR-5907.1/1 | `bar_units.mid`, `first_cell`, `today_in_cell` | B::test_tc_7031_one_cell_form[units] | full |
| LLR-5907.1/2 | `plan_80x24.typed.lanzamiento_after`, `deadline.lanzamiento_after` | W::test_tc_7031_one_cell_form[plan-80x24] | full |
| LLR-5907.2/1 | `bar_units.last_cell` | B::test_tc_7032_last_cell | full |
| LLR-5907.3/1 | `bar_units.overrun_far` (glyphs and tones) | B::test_tc_7033_overrun[far] | full |
| LLR-5907.3/2 | `bar_units.overrun_next` | B::test_tc_7033_overrun[next] | full |
| LLR-5907.3/3 | `bar_units.overrun_same` | B::test_tc_7033_overrun[same] | full |
| LLR-5907.4/1 | `bar_units.today_next_cell` | B::test_tc_7034_today_rule | full |
| LLR-5907.5/1 | `bar_units.sweep` (seed 5907) | B::test_tc_7035_other_spans_as_shipped[sweep] | full |
| LLR-5907.5/2 | `bar_units.one_cell_field`, `two_cells` | B::test_tc_7035_other_spans_as_shipped[edges] | full |
| LLR-5908.1/1 | `plan_80x24.widths_tiers` (9) | U::test_tc_7036_width_tiers | full |
| LLR-5908.1/2 | the three chip words fit 8 cells | U::test_tc_7036_chip_words_fit | full |
| LLR-5908.2/1 | `plan_80x24.deadline.deadline_row_after` | W::test_tc_7037_plan_at_80x24[deadline-row] | full |
| LLR-5908.2/2 | `plan_80x24.typed.frame_after` (clock row masked) | W::test_tc_7037_plan_at_80x24[typed-frame] | full |
| LLR-5908.2/3 | `plan_80x24.deadline.frame_after` (clock row masked) | W::test_tc_7037_plan_at_80x24[deadline-frame] | full |
| LLR-5909.1/1 | `help.*@80x24.r0.stacked` (4) | W::test_tc_7038_stacked_when_narrow[80x24] | full |
| LLR-5909.1/2 | `help.*@196x62`, `@194x29`, `@118x30` (4) | W::test_tc_7038_stacked_when_narrow[wide] | full |
| LLR-5909.2/1 | the kanban at 80×24: heading rows in order | W::test_tc_7039_stacked_order | full |
| LLR-5909.3/1 | `help.*@80x24.r0.legend` (4 views) | W::test_tc_7040_legend_whole | full |
| LLR-5909.4/1 | `help.kanban@80x24.r0.meaning_rows` | W::test_tc_7041_meaning_wraps[80] | full |
| LLR-5909.4/2 | `help.kanban@196x62.r0.meaning_rows` | W::test_tc_7041_meaning_wraps[196] | full |
| LLR-5909.4/3 | `help.gantt@80x24.r0.meaning_rows` | W::test_tc_7041_meaning_wraps[one-row] | full |
| LLR-5909.5/1 | `help_examples_all`, `help_examples_widest` | U::test_tc_7042_examples_fit_80 | full |
| LLR-5909.6/1 | `help.*.frame` at 196×62, 194×29, 118×30 but the meaning rows | W::test_tc_7043_wide_help_unchanged | full |

AT ids TC-7044..TC-7052 name the nine AT rows above (TC-7044 = AT-5901 … TC-7052 = AT-5909) for
the trace; TC-7053..TC-7099 are free for E3/E4 additions.

## Re-baselines E4 must make (each with its reason)

- `tests/test_legend.py` (20 references), `tests/test_lens_app.py` (8), `tests/test_lens_drawn_app.py`
  (4), `tests/test_colour_budget_app.py` (3), `tests/test_setup_help.py` (2),
  `tests/test_modal_keys.py` (1): they type into `#palette-input` of the retired
  `modals.CommandPalette`; they drive the same palette through `ctrl+p` (or `?` then `?`) and its
  `CommandInput` (R-E1-R0-2). `tests/test_colour_budget_app.py` also reads `#palette-input:focus`
  (LLR-202.1's focus accent): the rule moves to Textual's palette or is retired with the class —
  E3 rules which.
- `tests/test_keymap.py::test_the_palette_includes_palette_only_globals` reads
  `palette_commands`: it reads `palette_rows` (every global in every view's rows).
- `tests/test_plan_keep_units.py` (`Q New proj` on the help's pinned line, HLR-5851) and
  `tests/test_plan_view_units.py:242-270`: `Q New project`, and `^p Palette` first on the line.
- `tests/test_help_keys.py`: the Global line gains `^p Palette` (4 rows at 80×24 as before; 3 at
  118×30).
- The Plan's 80-column cases of P2 (`incP2/examples/examples.json` `layout_small`, the
  `widths` at 80): chip 8, gantt 39 (LLR-5908.1).
- `tests/test_stages_*` cases that pin a one-cell stage's lone `┫`, if any (E3 searches).
