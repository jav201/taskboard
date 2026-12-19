# Batch-end E2 extraction — batch 2026-12-18-batch-02 (batch 9: the action log and the project postmortem)

This ran on a throwaway clone (`git clone -q`) of worktree `/home/javierg/github/taskboard-wt/b9`
at `09a2e4a` (branch `feat/ux-a-batch9-postmortem`), under `/tmp/b9-e2-EpD4/clone`. Nothing ran
against the real home: every process importing `taskboard` had `HOME=$(mktemp -d)`. No network, no
clipboard, no pytest. No git command changed state in the worktree; the marks were written into the
clone only, and the trees compared below were read with `git archive` into `/tmp`. The writes to the
worktree are this file, `batch-end-e2-diff-report.md` beside it, and the two record fixes the
conductor had already ruled (R-E4-B9-I7 in `incR2/graph-R2.cw.md`, R-E4-B9-I8 in
`incR3a/graph-R3a.cw.md`; § "Record fixes applied"). The throwaway folder was deleted at the end.

**Result: 0 real drift.** 269 findings: 148 pre-existing or omitted annotations, 42 notation,
11 not a function, 7 info, 4 removed by design, 57 E4/E5-era ruled changes. The 57 are three rulings:
R-E4-B9-I7 (16 R2 helpers the code names publicly), R-E4-B9-I8 (R3a's seven section builders take one
`Ctx`, and `stage_right`'s inputs) and R-E4-B9-2 (`Board.load` takes its baseline once). I7 and I8 are
now applied to the graphs; a check re-run with the fixed graphs gives 309 findings (more marked
helpers, so more omitted annotations and parameter renames) and still 0 drift. Nine behaviour deltas
(E-a to E-i) are graph text written before an E4 or E5 ruling; each maps to a ruling and a test
written first. Eight further record fixes are proposed, not applied (R-E2X-B9-8).

The twelve graphs were layered **all baselines first, then the six prototypes**, in increment
order:
1. `incR0a/graph-baseline-R0a.cw.md`
2. `incR0b/graph-baseline-R0b.cw.md`
3. `incR1/graph-baseline-R1.cw.md`
4. `incR2/graph-baseline-R2.cw.md`
5. `incR3a/graph-baseline-R3a.cw.md`
6. `incR3b/graph-baseline-R3b.cw.md`
7. `incR0a/graph-R0a.cw.md`
8. `incR0b/graph-R0b.cw.md`
9. `incR1/graph-R1.cw.md`
10. `incR2/graph-R2.cw.md`
11. `incR3a/graph-R3a.cw.md`
12. `incR3b/graph-R3b.cw.md`

**Why this order.** `--layered` means "a node replaces the one of its module and name from an
earlier graph". Every prototype lists only its changed and new nodes. In this batch the later
baselines were written after earlier increments were built, so they describe those increments as
built. A per-increment order (baseline R0a, R0a, baseline R0b, R0b, …) would let a later baseline
replace an earlier increment's prototype node. One node shows it: `silent_wd`, NEW in R0b
(`incR0b/graph-R0b.cw.md:90`), would end as `incR2/graph-baseline-R2.cw.md:88`, which describes
R0b as built. With the baselines first, every prototype node is the comparator, and a node two
prototypes change (`TaskboardApp.check_action`, `works_in`, `TaskboardApp.palette_run`) ends as the
later increment's, checked in G-2.

**The pre-split graphs are not layered.** `incR0/graph-baseline-R0.cw.md`, `incR0/graph-R0.cw.md`
(E1+E2, `54f3928`) and `incR3/graph-baseline-R3.cw.md`, `incR3/graph-R3.cw.md` (E1+E2, `509715b`)
are superseded by the splits R-E1-B9-1 / R-E3-B9-1 (R0 → R0a, R0b) and R-E1-B9-7 (R3 → R3a, R3b).
The E3 correctors derived the split graphs from them (`incR0a/graph-R0a.cw.md:5` says so), and the
pre-split graphs were never corrected after E3.

The graphs were last edited (before this batch end) at:
- `b59f502` (E3 R0 split and corrections): `graph-baseline-R0a`, `graph-R0a`,
  `graph-baseline-R0b`, `graph-R0b`;
- `54f3928` (E1+E2): `graph-baseline-R1`;
- `1d59eb3` (E3 R1 corrections): `graph-R1`;
- `c703663` (E3 R2 corrections): `graph-baseline-R2`;
- `713f033` (E4 R2 integration: `_Workdays.size_end`, `StageRow.size_end`, R-E3-B9-19): `graph-R2`;
- `5af6595` (E3 R3 corrections and split): `graph-baseline-R3a`, `graph-R3a`,
  `graph-baseline-R3b`, `graph-R3b`.

No graph was edited at the R0/R1 or R3 integrations, the mutfix pass or E5 (`3fa1ed4`, `09a2e4a`).

**The code trees.** `taskboard/` is byte-identical from `6c7221d` (main, the batch base) through
`b59f502` (E3), and from `3783606` (R0/R1 integration) to `d6d9681` (the R2/R3 trace base), from
`713f033` (R2 integration) to `5af6595`, and from `98a76d0` (R3 integration) to `3fa1ed4`. The
mutfix pass (`dbcfb91`) changed test files only. HEAD `09a2e4a` is the E5 fix pass. "Pre-existing"
below means present on `6c7221d`.

## Commands

```
BASE=$(mktemp -d /tmp/b9-e2-XXXX)            # /tmp/b9-e2-EpD4
git clone -q /home/javierg/github/taskboard-wt/b9 "$BASE/clone"
# $BASE/tools/run.sh <clone> <graph dir> <out>  (bash, so the array keeps the 12 --graph pairs):
cd "$CLONE"
GRAPHS=(--graph "$G/incR0a/graph-baseline-R0a.cw.md" --graph "$G/incR0b/graph-baseline-R0b.cw.md" \
  --graph "$G/incR1/graph-baseline-R1.cw.md" --graph "$G/incR2/graph-baseline-R2.cw.md" \
  --graph "$G/incR3a/graph-baseline-R3a.cw.md" --graph "$G/incR3b/graph-baseline-R3b.cw.md" \
  --graph "$G/incR0a/graph-R0a.cw.md" --graph "$G/incR0b/graph-R0b.cw.md" \
  --graph "$G/incR1/graph-R1.cw.md" --graph "$G/incR2/graph-R2.cw.md" \
  --graph "$G/incR3a/graph-R3a.cw.md" --graph "$G/incR3b/graph-R3b.cw.md")
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_marks.py --repo . --layered "${GRAPHS[@]}"
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_extract.py --repo . --layered "${GRAPHS[@]}" \
  --path taskboard --out "$OUT"
```

`G` is `/home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02`. (The first attempt
passed the twelve pairs through one zsh variable, which zsh does not split; both tools stopped at
`--graph` required and wrote nothing. The run above is the one recorded.)

- **Both tools ran unmodified.** The extractor exits 1 when it has findings (checked on a
  two-graph probe).
- **`codewire_marks.py --layered`** wrote 161 marks into 16 files of the clone (`app.py`,
  `boards.py`, `dates.py`, `entries.py`, `history.py`, `keymap.py`, `modals.py`, `models.py`,
  `plan.py`, `plan_view.py`, `postmortem.py`, `postmortem_view.py`, `report_html.py`,
  `report_workspace.py`, `tray.py`, `views.py`). It reported 34 nodes with no def and 35 nodes
  replaced by a later graph:
  ```
  161 marks written, 34 nodes without code, 35 nodes replaced by a later graph: read, open_roadblocks, taskboard/views.py:added_rows, global_keys, TaskboardApp.check_action, extract, write_reports, board_calendar, staged_calendar, compile_postmortem, Key, palette_rows, palette_tier, works_in, refuse_view, refuse_screen, TaskboardApp.palette_run, HelpModal.compose, HelpModal._fit_keys, _stage_cells, taskboard/views.py:stage_cells, silent_wd, live_groups, _log_rows, _roadblock_row, _thread_lines, append_records, append, Board.__init__, Board.load, Board.save, Board.save_atomic, TaskboardApp.action_undo, finished_stages, TaskboardApp._tick
  ```
- **`codewire_extract.py` summary line:**

  `marks=161 graph_nodes=195 calls=455 findings=269 parse_failures=0`

  The 269 findings are 262 drift-kind and 7 info. The report also counts 1,272 ambiguous call
  resolutions; those are name matches and are not findings.

The tool's full list is `batch-end-e2-diff-report.md`, copied byte for byte from
`$BASE/out/diff-report.md` (checked with `cmp`: identical).

**How the classes were assigned.** A script (`/tmp/b9-e2-EpD4/tools/classify2.py`, outside the
worktree) mapped each finding's `where` line to its `# node:` mark and each node to the last graph
that defines it (the one that wins the layering). It then read the def's flagged part (the named
parameter with its annotation and default, or the return annotation) with `ast` on five trees:
base `6c7221d`, the R0/R1 integration `3783606`, the R2 integration `713f033`, the R3 integration
`98a76d0` and E5 `09a2e4a` (HEAD). A second script assigned the classes by the rule below, and every
NT, E4/5, RM and NF row was then read by hand against the graph text and HEAD.

The class rule:
- **PS:** the flagged part is as on base `6c7221d` in a def that existed there, or the finding is
  only an omitted annotation (a new def, or a new parameter of an old one: the repo's
  partial-annotation convention).
- **NT:** a graph spelling, name or input list that differs from the code with the same meaning:
  a bare output type read as the output's name, a renamed input, a plumbing input, a wider type, a
  convenience default, a looser container.
- **E4/5:** the code follows a ruling made after the graph was written.

## Counts

| Class | Code | Findings | Sub-kinds |
|---|---|---|---|
| Removed by design | RM | 4 | `palette_commands`, `TaskboardApp._on_palette_run`, `CommandPalette.on_input_changed`, `CommandPalette.action_run`: baseline nodes R0a's graph removes (`incR0a/graph-R0a.cw.md:13-17`); the layering cannot express a removal |
| Not a function | NF | 11 | 10 classes (`Key`, `Calendar`, `_Workdays`, and R2's `Postmortem`, `Stages`, `Roadblocks`, `EntryWeeks`, `Unforeseen`, `Slips`, `Phases`) and 1 class attribute (`TaskboardApp.COMMANDS`) |
| Pre-existing signature | PS | 148 | 78 as on base `6c7221d` (52 parameters or returns, 26 omitted annotations); 70 omitted annotations on new defs or new parameters |
| Notation | NT | 42 | 3 names (a module function named as a method, two aliases); 4 bare output types; 8 renamed inputs (both sides); 4 plumbing inputs; 4 input types; 11 convenience defaults; 8 output spellings (`list` for `list[tuple[str, str]]` ×5, `list` for `list[date]`, a `str` chip, the constructor node) |
| Info | INFO | 7 | 1 layered (35 nodes replaced), 6 loose matches |
| E4/E5-era change | E4/5 | 57 | 16 R-E4-B9-I7 (R2's helper names), 40 R-E4-B9-I8 (39 builder inputs and `stage_right`'s `shift`), 1 R-E4-B9-2 (`Board.__init__`'s `_baseline`) |
| REAL DRIFT | DRIFT | **0** | — |

Count check: 4 + 11 + 148 + 42 + 7 + 57 + 0 = 269.


## Finding classifications (all 269)

Legend:
- `RM`: removed by design;
- `NF`: not a function;
- `PS`: pre-existing signature (base, or an annotation omitted on a new def or parameter);
- `NT`: notation;
- `INFO`: info;
- `E4/5`: E4/E5-era change;
- `DRIFT`: real drift.

The `#` follows the tool's report order. `Where` is the tool's: the line of the `# node:` mark in
the marked clone, one line above the def. Line numbers in the Detail column are HEAD `09a2e4a`
without marks.

| # | Kind | Where | Node | Finding | Class | Detail |
|---|---|---|---|---|---|---|
| 1 | info_nodes_replaced | `graphs` | `` | 35 replaced by a later graph: `read`, `open_roadblocks`, `taskboard/views.py:added_rows`, `global_keys`, `TaskboardApp.check_action`, `extract`, `write_repor… | INFO | G-2 below |
| 2 | graph_node_without_mark | `taskboard/keymap.py` | `Key` | `Key` | NF | class `Key(NamedTuple)` (keymap.py:39) with R0a's `words` field (and R3a's `also`) |
| 3 | output_type_mismatch | `taskboard/keymap.py:330` | `app_bindings` | graph `None` vs code `list[Binding]` | PS | as on base `6c7221d` (keymap.py:329) |
| 4 | output_type_mismatch | `taskboard/keymap.py:359` | `global_keys` | graph `None` vs code `list[Key]` | PS | as on base `6c7221d` (keymap.py:357) |
| 5 | graph_node_without_mark | `taskboard/keymap.py` | `palette_commands` | `palette_commands` | RM | removed by R0a by design: `incR0a/graph-R0a.cw.md:13-17` («Removed from the baseline»), replaced by `palette_rows`; absent at HEAD |
| 6 | output_type_mismatch | `taskboard/keymap.py:501` | `key_bar_plain` | graph `None` vs code `str` | PS | as on base `6c7221d` (keymap.py:492) |
| 7 | output_type_mismatch | `taskboard/models.py:448` | `models._fold` | graph `None` vs code `str` | PS | as on base `6c7221d` (models.py:448, `_fold(text: str) -> str`; graph `out: str` is a bare type) |
| 8 | info_type_loose | `taskboard/app.py:3197` | `TaskboardApp.check_action` | `parameters`: graph `tuple` vs code `tuple[object, ...]` | INFO | the tool's own info (a bare container against a parameterised one) |
| 9 | graph_node_without_mark | `taskboard/app.py` | `TaskboardApp._on_palette_run` | `TaskboardApp._on_palette_run` | RM | removed by R0a by design: `incR0a/graph-R0a.cw.md:13-17` («Removed from the baseline»), replaced by `TaskboardApp.palette_run`; absent at HEAD |
| 10 | graph_node_without_mark | `taskboard/app.py` | `TaskboardApp.open_on_board` | `TaskboardApp.open_on_board` | NT | a module function `open_on_board(app, bid, task_id)` (app.py:1112, as on base): the baseline names it a method and paraphrases its inputs; TC-7017 calls the shipped one |
| 11 | graph_node_without_mark | `taskboard/modals.py` | `CommandPalette.on_input_changed` | `CommandPalette.on_input_changed` | RM | removed by R0a by design: `incR0a/graph-R0a.cw.md:13-17` («Removed from the baseline»), the whole `modals.CommandPalette` retired (R-OWN-9-1); absent at HEAD |
| 12 | graph_node_without_mark | `taskboard/modals.py` | `CommandPalette.action_run` | `CommandPalette.action_run` | RM | removed by R0a by design: `incR0a/graph-R0a.cw.md:13-17` («Removed from the baseline»), the whole `modals.CommandPalette` retired (R-OWN-9-1); absent at HEAD |
| 13 | output_type_mismatch | `taskboard/modals.py:4089` | `HelpModal.compose` | graph `None` vs code `ComposeResult` | PS | as on base `6c7221d` (modals.py:4083) |
| 14 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `width: int` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 15 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `height: int` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 16 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `show_archived: bool` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 17 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `team_state: TeamState \| None` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 18 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `team_filter: str` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 19 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `selected_id: str \| None` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 20 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `gantt_focus: str \| None` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 21 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `gantt_previous: str \| None` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 22 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `kanban_presentation: str` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 23 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `kanban_group: str` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 24 | input_missing_in_graph | `taskboard/views.py:10901` | `legend_entries` | parameter `kanban_focus: str \| None` not in graph | PS | as on base `6c7221d` (views.py:10884) |
| 25 | default_mismatch | `taskboard/views.py:10901` | `legend_entries` | `today`: graph no default vs code default `None` | PS | as on base `6c7221d` (views.py:10884) |
| 26 | output_type_mismatch | `taskboard/views.py:10901` | `legend_entries` | graph `list[tuple[str,` vs code `list[tuple[str, str]]` | PS | as on base `6c7221d` (views.py:10884) |
| 27 | input_untyped_in_graph | `taskboard/views.py:4301` | `_stage_cells` | `stage` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4294) |
| 28 | default_mismatch | `taskboard/views.py:4301` | `_stage_cells` | `today`: graph no default vs code default `None` | PS | as on base `6c7221d` (views.py:4294) |
| 29 | default_mismatch | `taskboard/views.py:4301` | `_stage_cells` | `state`: graph no default vs code default `None` | PS | as on base `6c7221d` (views.py:4294) |
| 30 | output_type_mismatch | `taskboard/views.py:4301` | `_stage_cells` | graph `list[tuple[str,` vs code `list[tuple[str, str]]` | PS | as on base `6c7221d` (views.py:4294) |
| 31 | output_type_mismatch | `taskboard/views.py:4349` | `stage_cells` | graph `list[tuple[str,` vs code `list[tuple[str, str]]` | PS | as on base `6c7221d` (views.py:4341) |
| 32 | output_type_mismatch | `taskboard/plan_view.py:101` | `plan_widths` | graph `None` vs code `PlanWidths` | PS | as on base `6c7221d` (plan_view.py:101) |
| 33 | input_missing_in_graph | `taskboard/plan_view.py:401` | `line_row` | parameter `geo: None` not in graph | PS | as on base `6c7221d` (plan_view.py:400) |
| 34 | input_untyped_in_code | `taskboard/plan_view.py:401` | `line_row` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (plan_view.py:400; the repo's partial-annotation convention), as on base |
| 35 | output_type_mismatch | `taskboard/plan_view.py:401` | `line_row` | graph `None` vs code `Text` | PS | as on base `6c7221d` (plan_view.py:400) |
| 36 | input_missing_in_graph | `taskboard/plan_view.py:659` | `board_rows` | parameter `board_name: str` not in graph | PS | as on base `6c7221d` (plan_view.py:657) |
| 37 | input_missing_in_graph | `taskboard/plan_view.py:659` | `board_rows` | parameter `geo: None` not in graph | PS | as on base `6c7221d` (plan_view.py:657) |
| 38 | input_untyped_in_code | `taskboard/plan_view.py:659` | `board_rows` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (plan_view.py:657; the repo's partial-annotation convention), as on base |
| 39 | input_untyped_in_code | `taskboard/plan_view.py:659` | `board_rows` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (plan_view.py:657; the repo's partial-annotation convention), as on base |
| 40 | output_type_mismatch | `taskboard/plan_view.py:659` | `board_rows` | graph `None` vs code `list[Text]` | PS | as on base `6c7221d` (plan_view.py:657) |
| 41 | input_untyped_in_code | `taskboard/entries.py:168` | `open_roadblocks` | `project` has no annotation (graph: `Project`) | PS | annotation omitted (entries.py:167; the repo's partial-annotation convention), as on base |
| 42 | output_type_mismatch | `taskboard/entries.py:168` | `open_roadblocks` | graph `tuple[Roadblock,` vs code `tuple[Roadblock, ...]` | PS | as on base `6c7221d` (entries.py:167) |
| 43 | input_untyped_in_code | `taskboard/tray.py:156` | `live_groups` | `lanes` has no annotation (graph: `list`) | PS | annotation omitted (tray.py:156; the repo's partial-annotation convention), as on base |
| 44 | output_type_mismatch | `taskboard/tray.py:156` | `live_groups` | graph `None` vs code `LiveGroups` | PS | as on base `6c7221d` (tray.py:156) |
| 45 | output_type_mismatch | `taskboard/tray.py:313` | `_roadblock_lines` | graph `None` vs code `list[PanelLine]` | PS | as on base `6c7221d` (tray.py:312) |
| 46 | input_missing_in_graph | `taskboard/views.py:5126` | `stage_gantt` | parameter `search_query: str \| None` not in graph | PS | as on base `6c7221d` (views.py:5113) |
| 47 | input_missing_in_graph | `taskboard/views.py:5126` | `stage_gantt` | parameter `line_map: dict \| None` not in graph | PS | as on base `6c7221d` (views.py:5113) |
| 48 | input_untyped_in_code | `taskboard/views.py:5126` | `stage_gantt` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (views.py:5113; the repo's partial-annotation convention), as on base |
| 49 | input_untyped_in_graph | `taskboard/views.py:5126` | `stage_gantt` | `sel` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:5113) |
| 50 | output_type_mismatch | `taskboard/views.py:5126` | `stage_gantt` | graph `tuple[Text,` vs code `tuple[Text, dict]` | PS | as on base `6c7221d` (views.py:5113) |
| 51 | input_untyped_in_graph | `taskboard/views.py:4645` | `_log_rows` | `projs` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4635) |
| 52 | input_untyped_in_graph | `taskboard/views.py:4645` | `_log_rows` | `geo` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4635) |
| 53 | input_untyped_in_graph | `taskboard/views.py:4645` | `_log_rows` | `sel` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4635) |
| 54 | input_untyped_in_code | `taskboard/views.py:4645` | `_log_rows` | `cal` has no annotation (graph: `Calendar`) | PS | annotation omitted (views.py:4635; the repo's partial-annotation convention) |
| 55 | default_mismatch | `taskboard/views.py:4645` | `_log_rows` | `cal`: graph no default vs code default `None` | NT | R0b's new `cal=None` (views.py:4635); the stage gantt passes the board's calendar (:5149) |
| 56 | output_type_mismatch | `taskboard/views.py:4645` | `_log_rows` | graph `None` vs code `list[str]` | PS | as on base `6c7221d` (views.py:4635) |
| 57 | input_untyped_in_code | `taskboard/views.py:4770` | `_roadblock_row` | `rb` has no annotation (graph: `Roadblock`) | PS | annotation omitted (views.py:4759; the repo's partial-annotation convention), as on base |
| 58 | input_untyped_in_graph | `taskboard/views.py:4770` | `_roadblock_row` | `people` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4759) |
| 59 | input_untyped_in_code | `taskboard/views.py:4770` | `_roadblock_row` | `cal` has no annotation (graph: `Calendar`) | PS | annotation omitted (views.py:4759; the repo's partial-annotation convention) |
| 60 | default_mismatch | `taskboard/views.py:4770` | `_roadblock_row` | `cal`: graph no default vs code default `None` | NT | R0b's new `cal=None` (views.py:4759); passed by `_log_rows` (:4836) |
| 61 | output_type_mismatch | `taskboard/views.py:4770` | `_roadblock_row` | graph `None` vs code `str` | PS | as on base `6c7221d` (views.py:4759) |
| 62 | input_untyped_in_graph | `taskboard/views.py:4898` | `_thread_lines` | `projs` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4886) |
| 63 | input_untyped_in_graph | `taskboard/views.py:4898` | `_thread_lines` | `sel` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4886) |
| 64 | input_untyped_in_graph | `taskboard/views.py:4898` | `_thread_lines` | `people` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:4886) |
| 65 | input_untyped_in_code | `taskboard/views.py:4898` | `_thread_lines` | `cal` has no annotation (graph: `Calendar`) | PS | annotation omitted (views.py:4886; the repo's partial-annotation convention) |
| 66 | default_mismatch | `taskboard/views.py:4898` | `_thread_lines` | `cal`: graph no default vs code default `None` | NT | R0b's new `cal=None` (views.py:4886); passed by the stage gantt (:5168) |
| 67 | output_type_mismatch | `taskboard/views.py:4898` | `_thread_lines` | graph `None` vs code `list[str]` | PS | as on base `6c7221d` (views.py:4886) |
| 68 | input_untyped_in_code | `taskboard/views.py:8575` | `present_entry_tail` | `project` has no annotation (graph: `Project`) | PS | annotation omitted (views.py:8559; the repo's partial-annotation convention), as on base |
| 69 | input_untyped_in_code | `taskboard/views.py:8575` | `present_entry_tail` | `entry` has no annotation (graph: `Entry`) | PS | annotation omitted (views.py:8559; the repo's partial-annotation convention), as on base |
| 70 | input_untyped_in_graph | `taskboard/views.py:8575` | `present_entry_tail` | `ctx` has no type in graph (code: `None`) | PS | as on base `6c7221d` (views.py:8559) |
| 71 | output_type_mismatch | `taskboard/views.py:8575` | `present_entry_tail` | graph `None` vs code `str` | PS | as on base `6c7221d` (views.py:8559) |
| 72 | input_untyped_in_code | `taskboard/history.py:389` | `append` | `board_path` has no annotation (graph: `str\|Path`) | PS | annotation omitted (history.py:381; the repo's partial-annotation convention), as on base |
| 73 | input_untyped_in_code | `taskboard/history.py:546` | `read` | `board_path` has no annotation (graph: `str\|Path`) | PS | annotation omitted (history.py:537; the repo's partial-annotation convention), as on base |
| 74 | input_missing_in_graph | `taskboard/models.py:1440` | `Board.__init__` | parameter `_baseline: bool` not in graph | E4/5 | R-E4-B9-2 (E-a): `load` builds with `_baseline=False` and takes the baseline once, after the phase spelling (models.py:1437, :1542-1545) |
| 75 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 76 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `show_archived` has no annotation (graph: `bool`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 77 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 78 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `today` has no annotation (graph: `Optional[date]`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 79 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `width` has no annotation (graph: `int`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 80 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `height` has no annotation (graph: `int`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 81 | input_untyped_in_code | `taskboard/views.py:6313` | `render_flow` | `line_map` has no annotation (graph: `Optional[dict]`) | PS | annotation omitted (views.py:6298; the repo's partial-annotation convention), as on base |
| 82 | info_type_loose | `taskboard/views.py:11554` | `added_rows` | `lanes`: graph `list` vs code `list[tuple[str, str, Board \| None, str]]` | INFO | the tool's own info (a bare container against a parameterised one) |
| 83 | input_untyped_in_code | `taskboard/history.py:347` | `append_records` | `board_path` has no annotation (graph: `str\|Path`) | PS | annotation omitted (history.py:340; the repo's partial-annotation convention) |
| 84 | input_untyped_in_code | `taskboard/history.py:347` | `append_records` | `records` has no annotation (graph: `list[dict]`) | PS | annotation omitted (history.py:340; the repo's partial-annotation convention) |
| 85 | input_untyped_in_code | `taskboard/models.py:1263` | `project_stages` | `project` has no annotation (graph: `Optional[object]`) | PS | annotation omitted (models.py:1260; the repo's partial-annotation convention), as on base |
| 86 | input_untyped_in_code | `taskboard/models.py:1177` | `normalise_stage_id` | `value` has no annotation (graph: `object`) | PS | annotation omitted (models.py:1175; the repo's partial-annotation convention), as on base |
| 87 | graph_node_without_mark | `taskboard/dates.py` | `Calendar` | `Calendar` | NF | class `dates.Calendar` (dates.py:137), a reused seat, unchanged since base |
| 88 | input_untyped_in_code | `taskboard/entries.py:129` | `project_entries` | `project` has no annotation (graph: `Optional[object]`) | PS | annotation omitted (entries.py:129; the repo's partial-annotation convention), as on base |
| 89 | input_type_mismatch | `taskboard/views.py:4361` | `silent_wd` | `next_iso`: graph `str` vs code `str \| None` | NT | wider: an unreadable or missing `next` gives 0 (views.py:4352); the node's caller always has one |
| 90 | input_untyped_in_code | `taskboard/views.py:4361` | `silent_wd` | `cal` has no annotation (graph: `Calendar`) | PS | annotation omitted (views.py:4352; the repo's partial-annotation convention) |
| 91 | default_mismatch | `taskboard/views.py:4361` | `silent_wd` | `cal`: graph no default vs code default `None` | NT | `cal=None` → the default calendar (views.py:4359); every caller passes the board's |
| 92 | output_type_mismatch | `taskboard/views.py:4361` | `silent_wd` | graph `None` vs code `int` | NT | graph `out: int` is a bare type, read as the output's name |
| 93 | input_type_mismatch | `taskboard/plan.py:307` | `finished_stages` | `boards`: graph `Iterable[tuple[str, str, Board, Calendar]]` vs code `Iterable[tuple[str, str, object, Calendar]]` | PS | as on base `6c7221d` (plan.py:305) |
| 94 | info_type_loose | `taskboard/views.py:6215` | `_flow_cycle_times` | `intervals`: graph `dict` vs code `dict[str, list[tuple[str, datetime, datetime \| None]]]` | INFO | the tool's own info (a bare container against a parameterised one) |
| 95 | info_type_loose | `taskboard/views.py:6215` | `_flow_cycle_times` | output: graph `dict[str, tuple]` vs code `dict[str, tuple[float \| None, int]]` | INFO | the tool's own info (a bare container against a parameterised one) |
| 96 | output_type_mismatch | `taskboard/keymap.py:366` | `palette_rows` | graph `None` vs code `list[Key]` | NT | graph `out: list[Key]` is a bare type, read as the output's name |
| 97 | input_untyped_in_code | `taskboard/app.py:4547` | `TaskboardApp._write_report` | `write` has no annotation (graph: `Callable[[], list[Path]]`) | PS | annotation omitted (app.py:4536; the repo's partial-annotation convention), as on base |
| 98 | info_type_loose | `taskboard/app.py:731` | `PresentScreen._deck_lane` | output: graph `tuple` vs code `tuple[str \| None, str, str, Board]` | INFO | the tool's own info (a bare container against a parameterised one) |
| 99 | input_untyped_in_code | `taskboard/models.py:1283` | `task_stage` | `project` has no annotation (graph: `Optional[Project]`) | PS | annotation omitted (models.py:1279; the repo's partial-annotation convention), as on base |
| 100 | input_untyped_in_code | `taskboard/models.py:1283` | `task_stage` | `task` has no annotation (graph: `Task`) | PS | annotation omitted (models.py:1279; the repo's partial-annotation convention), as on base |
| 101 | input_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | `board` has no annotation (graph: `object`) | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 102 | input_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | `records` has no annotation (graph: `list[dict]`) | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 103 | input_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | `project_id` has no annotation (graph: `object`) | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 104 | input_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | `cal` has no annotation (graph: `Calendar`) | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 105 | input_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | `today` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 106 | output_untyped_in_code | `taskboard/postmortem.py:740` | `compile_postmortem` | graph `Optional[Postmortem]`, no return annotation | PS | annotation omitted (postmortem.py:736; the repo's partial-annotation convention) |
| 107 | input_untyped_in_code | `taskboard/views.py:4179` | `_stage_cut` | `text` has no annotation (graph: `str`) | PS | annotation omitted (views.py:4173; the repo's partial-annotation convention), as on base |
| 108 | input_untyped_in_code | `taskboard/views.py:4160` | `_plain_line` | `text` has no annotation (graph: `str`) | PS | annotation omitted (views.py:4155; the repo's partial-annotation convention), as on base |
| 109 | graph_node_without_mark | `taskboard/report.py` | `esc` | `esc` | NT | the def is `report._e` (report.py:78); `esc = _e` (report_html.py:31) is the alias the node names; both as on base |
| 110 | graph_node_without_mark | `taskboard/report_deck.py` | `render_deck` | `render_deck` | NT | the def is `report_deck.render(d)` (report_deck.py:519), as on base; the baseline names it apart from `report_workspace.render` |
| 111 | output_type_mismatch | `taskboard/app.py:3020` | `SeatCommands.discover` | graph `None` vs code `Hits` | NT | graph `out: Hits` is a bare type, read as the output's name |
| 112 | output_type_mismatch | `taskboard/app.py:3027` | `SeatCommands.search` | graph `None` vs code `Hits` | NT | graph `out: Hits` is a bare type, read as the output's name |
| 113 | graph_node_without_mark | `taskboard/app.py` | `TaskboardApp.COMMANDS` | `TaskboardApp.COMMANDS` | NF | class attribute `COMMANDS = {SeatCommands}` (app.py:3048), as the node says |
| 114 | input_untyped_in_code | `taskboard/history.py:130` | `snapshot` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (history.py:127; the repo's partial-annotation convention) |
| 115 | input_untyped_in_code | `taskboard/history.py:286` | `deleted` | `task` has no annotation (graph: `Task`) | PS | annotation omitted (history.py:281; the repo's partial-annotation convention) |
| 116 | info_type_loose | `taskboard/history.py:297` | `rephase` | `moves`: graph `dict[str, str]` vs code `dict` | INFO | the tool's own info (a bare container against a parameterised one) |
| 117 | input_untyped_in_code | `taskboard/models.py:1642` | `Board.log_next` | `records` has no annotation (graph: `list[dict]`) | PS | annotation omitted (models.py:1633; the repo's partial-annotation convention) |
| 118 | input_missing_in_graph | `taskboard/app.py:3070` | `TaskboardApp.__init__` | parameter `board_path: str \| Path \| None` not in graph | PS | as on base `6c7221d` (app.py:3065) |
| 119 | input_missing_in_graph | `taskboard/app.py:3070` | `TaskboardApp.__init__` | parameter `team_sync_interval: float` not in graph | PS | as on base `6c7221d` (app.py:3065) |
| 120 | input_missing_in_graph | `taskboard/app.py:3070` | `TaskboardApp.__init__` | parameter `registry: Registry \| None` not in graph | PS | as on base `6c7221d` (app.py:3065) |
| 121 | graph_node_without_mark | `taskboard/postmortem.py` | `Postmortem` | `Postmortem` | NF | frozen dataclass (postmortem.py:367), the node's 16 fields in order |
| 122 | graph_node_without_mark | `taskboard/postmortem.py` | `_summary` | `_summary` | E4/5 | R-E4-B9-I7: the code names it `summary` (postmortem.py:722); record fix applied |
| 123 | graph_node_without_mark | `taskboard/postmortem.py` | `_Workdays` | `_Workdays` | NF | class `_Workdays` (postmortem.py:45); its four methods are marked (`between`, `through`, `signed`, `size_end`) |
| 124 | input_untyped_in_code | `taskboard/postmortem.py:60` | `_Workdays.between` | `a` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:60; the repo's partial-annotation convention) |
| 125 | input_untyped_in_code | `taskboard/postmortem.py:60` | `_Workdays.between` | `b` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:60; the repo's partial-annotation convention) |
| 126 | output_untyped_in_code | `taskboard/postmortem.py:60` | `_Workdays.between` | graph `int`, no return annotation | PS | annotation omitted (postmortem.py:60; the repo's partial-annotation convention) |
| 127 | input_untyped_in_code | `taskboard/postmortem.py:67` | `_Workdays.through` | `a` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:66; the repo's partial-annotation convention) |
| 128 | input_untyped_in_code | `taskboard/postmortem.py:67` | `_Workdays.through` | `b` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:66; the repo's partial-annotation convention) |
| 129 | output_untyped_in_code | `taskboard/postmortem.py:67` | `_Workdays.through` | graph `int`, no return annotation | PS | annotation omitted (postmortem.py:66; the repo's partial-annotation convention) |
| 130 | input_untyped_in_code | `taskboard/postmortem.py:74` | `_Workdays.signed` | `a` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:72; the repo's partial-annotation convention) |
| 131 | input_untyped_in_code | `taskboard/postmortem.py:74` | `_Workdays.signed` | `b` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:72; the repo's partial-annotation convention) |
| 132 | output_untyped_in_code | `taskboard/postmortem.py:74` | `_Workdays.signed` | graph `int`, no return annotation | PS | annotation omitted (postmortem.py:72; the repo's partial-annotation convention) |
| 133 | input_untyped_in_code | `taskboard/postmortem.py:79` | `_Workdays.size_end` | `a` has no annotation (graph: `date`) | PS | annotation omitted (postmortem.py:76; the repo's partial-annotation convention) |
| 134 | input_untyped_in_code | `taskboard/postmortem.py:79` | `_Workdays.size_end` | `n` has no annotation (graph: `int`) | PS | annotation omitted (postmortem.py:76; the repo's partial-annotation convention) |
| 135 | output_untyped_in_code | `taskboard/postmortem.py:79` | `_Workdays.size_end` | graph `Optional[date]`, no return annotation | PS | annotation omitted (postmortem.py:76; the repo's partial-annotation convention) |
| 136 | graph_node_without_mark | `taskboard/postmortem.py` | `_moment` | `_moment` | E4/5 | R-E4-B9-I7: the code names it `moment` (postmortem.py:110); record fix applied |
| 137 | graph_node_without_mark | `taskboard/postmortem.py` | `_Days` | `_Days` | E4/5 | R-E4-B9-I7: the code names it `Days` (postmortem.py:90); record fix applied |
| 138 | graph_node_without_mark | `taskboard/postmortem.py` | `_project_on` | `_project_on` | E4/5 | R-E4-B9-I7: the code names it `project_on` (postmortem.py:188); record fix applied |
| 139 | graph_node_without_mark | `taskboard/postmortem.py` | `_read` | `_read` | E4/5 | R-E4-B9-I7: the code names it `read_records` (postmortem.py:127); record fix applied |
| 140 | graph_node_without_mark | `taskboard/postmortem.py` | `_end_day` | `_end_day` | E4/5 | R-E4-B9-I7: the code names it `end_day` (postmortem.py:387); record fix applied |
| 141 | graph_node_without_mark | `taskboard/postmortem.py` | `_start` | `_start` | E4/5 | R-E4-B9-I7: the code names it `project_start` (postmortem.py:403); record fix applied |
| 142 | graph_node_without_mark | `taskboard/postmortem.py` | `_notes` | `_notes` | E4/5 | R-E4-B9-I7: the code names it `notes_for` (postmortem.py:411); record fix applied |
| 143 | input_untyped_in_code | `taskboard/plan.py:291` | `stage_days` | `stage` has no annotation (graph: `Stage`) | PS | annotation omitted (plan.py:290; the repo's partial-annotation convention) |
| 144 | graph_node_without_mark | `taskboard/postmortem.py` | `_why` | `_why` | E4/5 | R-E4-B9-I7: the code names it `why_not` (postmortem.py:423); record fix applied |
| 145 | graph_node_without_mark | `taskboard/postmortem.py` | `_stages` | `_stages` | E4/5 | R-E4-B9-I7: the code names it `stage_section` (postmortem.py:438); record fix applied |
| 146 | graph_node_without_mark | `taskboard/postmortem.py` | `Stages` | `Stages` | NF | frozen dataclass (postmortem.py:225) |
| 147 | graph_node_without_mark | `taskboard/postmortem.py` | `_roadblocks` | `_roadblocks` | E4/5 | R-E4-B9-I7: the code names it `roadblock_section` (postmortem.py:485); record fix applied |
| 148 | graph_node_without_mark | `taskboard/postmortem.py` | `Roadblocks` | `Roadblocks` | NF | frozen dataclass (postmortem.py:263) |
| 149 | graph_node_without_mark | `taskboard/postmortem.py` | `_entry_weeks` | `_entry_weeks` | E4/5 | R-E4-B9-I7: the code names it `entry_weeks` (postmortem.py:536); record fix applied |
| 150 | graph_node_without_mark | `taskboard/postmortem.py` | `EntryWeeks` | `EntryWeeks` | NF | frozen dataclass (postmortem.py:277) |
| 151 | graph_node_without_mark | `taskboard/postmortem.py` | `_unforeseen` | `_unforeseen` | E4/5 | R-E4-B9-I7: the code names it `unforeseen_section` (postmortem.py:557); record fix applied |
| 152 | graph_node_without_mark | `taskboard/postmortem.py` | `Unforeseen` | `Unforeseen` | NF | frozen dataclass (postmortem.py:293) |
| 153 | graph_node_without_mark | `taskboard/postmortem.py` | `_slips` | `_slips` | E4/5 | R-E4-B9-I7: the code names it `slip_section` (postmortem.py:593); record fix applied |
| 154 | graph_node_without_mark | `taskboard/postmortem.py` | `Slips` | `Slips` | NF | frozen dataclass (postmortem.py:314) |
| 155 | graph_node_without_mark | `taskboard/postmortem.py` | `_p90` | `_p90` | E4/5 | R-E4-B9-I7: the code names it `p90` (postmortem.py:662); record fix applied |
| 156 | graph_node_without_mark | `taskboard/postmortem.py` | `_phases` | `_phases` | E4/5 | R-E4-B9-I7: the code names it `phase_section` (postmortem.py:669); record fix applied |
| 157 | graph_node_without_mark | `taskboard/postmortem.py` | `Phases` | `Phases` | NF | frozen dataclass (postmortem.py:341) |
| 158 | input_untyped_in_code | `taskboard/postmortem_view.py:208` | `num` | `n` has no annotation (graph: `Optional[int]`) | PS | annotation omitted (postmortem_view.py:208; the repo's partial-annotation convention) |
| 159 | input_untyped_in_code | `taskboard/postmortem_view.py:231` | `end_mark` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:230; the repo's partial-annotation convention) |
| 160 | input_missing_in_graph | `taskboard/postmortem_view.py:301` | `cols_for` | parameter `today: date \| None` not in graph | NT | the node's func lays the axis on `today` but its `in:` omits it; `_paint` passes the view's day (postmortem_view.py:1144) |
| 161 | input_untyped_in_code | `taskboard/postmortem_view.py:301` | `cols_for` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:296; the repo's partial-annotation convention) |
| 162 | output_untyped_in_code | `taskboard/postmortem_view.py:301` | `cols_for` | graph `tuple[Cols, GanttAxis, bool]`, no return annotation | PS | annotation omitted (postmortem_view.py:296; the repo's partial-annotation convention) |
| 163 | input_untyped_in_code | `taskboard/postmortem_view.py:277` | `axis_span` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:273; the repo's partial-annotation convention) |
| 164 | output_type_mismatch | `taskboard/postmortem_view.py:277` | `axis_span` | graph `tuple[date, date, list[date]]` vs code `tuple[date, date, list]` | NT | `list` for `list[date]`, a looser spelling |
| 165 | input_missing_in_graph | `taskboard/postmortem_view.py:938` | `head_text` | parameter `hue: str` not in graph | NT | plumbing: the project's hue for the tones the node names; `_paint` passes it (:1149) |
| 166 | input_untyped_in_code | `taskboard/postmortem_view.py:938` | `head_text` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:909; the repo's partial-annotation convention) |
| 167 | input_type_mismatch | `taskboard/postmortem_view.py:938` | `head_text` | `today`: graph `date` vs code `date \| None` | NT | `today=None` reads the clock; `_paint` passes the view's day (:1149) |
| 168 | default_mismatch | `taskboard/postmortem_view.py:938` | `head_text` | `today`: graph no default vs code default `None` | NT | convenience default, as above |
| 169 | input_missing_in_graph | `taskboard/postmortem_view.py:975` | `legend_text` | parameter `hue: str` not in graph | NT | plumbing: the project's hue; `_paint` passes it (:1154) |
| 170 | input_untyped_in_code | `taskboard/postmortem_view.py:975` | `legend_text` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:945; the repo's partial-annotation convention) |
| 171 | input_untyped_in_code | `taskboard/postmortem_view.py:996` | `ruler_texts` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:965; the repo's partial-annotation convention) |
| 172 | input_untyped_in_code | `taskboard/postmortem_view.py:996` | `ruler_texts` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:965; the repo's partial-annotation convention) |
| 173 | input_type_mismatch | `taskboard/postmortem_view.py:996` | `ruler_texts` | `today`: graph `date` vs code `date \| None` | NT | `today=None` reads the clock; `_paint` passes the view's day (:1150) |
| 174 | default_mismatch | `taskboard/postmortem_view.py:996` | `ruler_texts` | `today`: graph no default vs code default `None` | NT | convenience default; `_paint` passes both `today` and `cut` (:1150) |
| 175 | default_mismatch | `taskboard/postmortem_view.py:996` | `ruler_texts` | `cut`: graph no default vs code default `False` | NT | convenience default; `_paint` passes both `today` and `cut` (:1150) |
| 176 | input_missing_in_code | `taskboard/postmortem_view.py:343` | `row` | graph input `cols` not a parameter of `row` | NT | input renamed `c` (postmortem_view.py:337) |
| 177 | input_missing_in_graph | `taskboard/postmortem_view.py:343` | `row` | parameter `c: Cols` not in graph | NT | input renamed `c` (postmortem_view.py:337) |
| 178 | input_type_mismatch | `taskboard/postmortem_view.py:402` | `rule_row` | `key`: graph `str` vs code `Text \| None` | NT | the key comes built by `key_text` as a styled `Text`, `None` with no key (:619, :649) |
| 179 | input_missing_in_code | `taskboard/postmortem_view.py:512` | `project_row_parts` | graph input `cols` not a parameter of `project_row_parts` | NT | input renamed `c` (postmortem_view.py:500) |
| 180 | input_missing_in_graph | `taskboard/postmortem_view.py:512` | `project_row_parts` | parameter `c: Cols` not in graph | NT | input renamed `c` (postmortem_view.py:500) |
| 181 | input_untyped_in_code | `taskboard/postmortem_view.py:512` | `project_row_parts` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:500; the repo's partial-annotation convention) |
| 182 | input_untyped_in_code | `taskboard/postmortem_view.py:489` | `project_cells` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:478; the repo's partial-annotation convention) |
| 183 | input_untyped_in_code | `taskboard/postmortem_view.py:489` | `project_cells` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:478; the repo's partial-annotation convention) |
| 184 | output_type_mismatch | `taskboard/postmortem_view.py:489` | `project_cells` | graph `list[tuple[str, str]]` vs code `list` | NT | `list` for `list[tuple[str, str]]` |
| 185 | input_untyped_in_code | `taskboard/postmortem_view.py:432` | `stage_chip` | `stage` has no annotation (graph: `StageRow`) | PS | annotation omitted (postmortem_view.py:423; the repo's partial-annotation convention) |
| 186 | input_untyped_in_code | `taskboard/postmortem_view.py:432` | `stage_chip` | `so_far` has no annotation (graph: `Optional[int]`) | PS | annotation omitted (postmortem_view.py:423; the repo's partial-annotation convention) |
| 187 | output_type_mismatch | `taskboard/postmortem_view.py:432` | `stage_chip` | graph `Text` vs code `str` | NT | the chip text as `str`; `stage_rows` styles it with `_chip_style` (postmortem_view.py:582-583) |
| 188 | input_untyped_in_code | `taskboard/postmortem_view.py:462` | `stage_cells` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:452; the repo's partial-annotation convention) |
| 189 | input_untyped_in_code | `taskboard/postmortem_view.py:462` | `stage_cells` | `stage` has no annotation (graph: `StageRow`) | PS | annotation omitted (postmortem_view.py:452; the repo's partial-annotation convention) |
| 190 | output_type_mismatch | `taskboard/postmortem_view.py:462` | `stage_cells` | graph `list[tuple[str, str]]` vs code `list` | NT | `list` for `list[tuple[str, str]]` |
| 191 | input_untyped_in_code | `taskboard/postmortem_view.py:539` | `per_stage` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:526; the repo's partial-annotation convention) |
| 192 | input_untyped_in_code | `taskboard/postmortem_view.py:539` | `per_stage` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (postmortem_view.py:526; the repo's partial-annotation convention) |
| 193 | input_missing_in_graph | `taskboard/postmortem_view.py:560` | `stage_right` | parameter `shift: None` not in graph | E4/5 | R-E4-B9-I8: `stage_right(stage, shift, slips, added, rbs)` (postmortem_view.py:546); record fix applied |
| 194 | input_untyped_in_code | `taskboard/postmortem_view.py:560` | `stage_right` | `stage` has no annotation (graph: `StageRow`) | PS | annotation omitted (postmortem_view.py:546; the repo's partial-annotation convention) |
| 195 | input_missing_in_code | `taskboard/postmortem_view.py:578` | `stage_rows` | graph input `pm` not a parameter of `stage_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 196 | input_missing_in_code | `taskboard/postmortem_view.py:578` | `stage_rows` | graph input `board` not a parameter of `stage_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 197 | input_missing_in_code | `taskboard/postmortem_view.py:578` | `stage_rows` | graph input `cols` not a parameter of `stage_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 198 | input_missing_in_code | `taskboard/postmortem_view.py:578` | `stage_rows` | graph input `ax` not a parameter of `stage_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 199 | input_missing_in_code | `taskboard/postmortem_view.py:578` | `stage_rows` | graph input `bw` not a parameter of `stage_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 200 | input_missing_in_graph | `taskboard/postmortem_view.py:578` | `stage_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 201 | input_missing_in_code | `taskboard/postmortem_view.py:607` | `roadblock_cells` | graph input `rb` not a parameter of `roadblock_cells` | NT | input renamed `r` (postmortem_view.py:591) |
| 202 | input_missing_in_graph | `taskboard/postmortem_view.py:607` | `roadblock_cells` | parameter `r: None` not in graph | NT | input renamed `r` (postmortem_view.py:591) |
| 203 | input_untyped_in_code | `taskboard/postmortem_view.py:607` | `roadblock_cells` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:591; the repo's partial-annotation convention) |
| 204 | output_type_mismatch | `taskboard/postmortem_view.py:607` | `roadblock_cells` | graph `list[tuple[str, str]]` vs code `list` | NT | `list` for `list[tuple[str, str]]` |
| 205 | input_untyped_in_code | `taskboard/postmortem_view.py:262` | `owner_label` | `handle` has no annotation (graph: `Optional[str]`) | PS | annotation omitted (postmortem_view.py:260; the repo's partial-annotation convention) |
| 206 | input_missing_in_code | `taskboard/postmortem_view.py:628` | `roadblock_rows` | graph input `pm` not a parameter of `roadblock_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 207 | input_missing_in_code | `taskboard/postmortem_view.py:628` | `roadblock_rows` | graph input `board` not a parameter of `roadblock_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 208 | input_missing_in_code | `taskboard/postmortem_view.py:628` | `roadblock_rows` | graph input `cols` not a parameter of `roadblock_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 209 | input_missing_in_code | `taskboard/postmortem_view.py:628` | `roadblock_rows` | graph input `ax` not a parameter of `roadblock_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 210 | input_missing_in_code | `taskboard/postmortem_view.py:628` | `roadblock_rows` | graph input `bw` not a parameter of `roadblock_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 211 | input_missing_in_graph | `taskboard/postmortem_view.py:628` | `roadblock_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 212 | input_missing_in_code | `taskboard/postmortem_view.py:665` | `owner_rows` | graph input `pm` not a parameter of `owner_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 213 | input_missing_in_code | `taskboard/postmortem_view.py:665` | `owner_rows` | graph input `cols` not a parameter of `owner_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 214 | input_missing_in_code | `taskboard/postmortem_view.py:665` | `owner_rows` | graph input `ax` not a parameter of `owner_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 215 | input_missing_in_code | `taskboard/postmortem_view.py:665` | `owner_rows` | graph input `bw` not a parameter of `owner_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 216 | input_missing_in_graph | `taskboard/postmortem_view.py:665` | `owner_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 217 | input_untyped_in_code | `taskboard/postmortem_view.py:691` | `kind_cells` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:671; the repo's partial-annotation convention) |
| 218 | input_untyped_in_code | `taskboard/postmortem_view.py:691` | `kind_cells` | `weeks` has no annotation (graph: `list`) | PS | annotation omitted (postmortem_view.py:671; the repo's partial-annotation convention) |
| 219 | output_type_mismatch | `taskboard/postmortem_view.py:691` | `kind_cells` | graph `list[tuple[str, str]]` vs code `list` | NT | `list` for `list[tuple[str, str]]` |
| 220 | input_missing_in_code | `taskboard/postmortem_view.py:704` | `entry_rows` | graph input `pm` not a parameter of `entry_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 221 | input_missing_in_code | `taskboard/postmortem_view.py:704` | `entry_rows` | graph input `cols` not a parameter of `entry_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 222 | input_missing_in_code | `taskboard/postmortem_view.py:704` | `entry_rows` | graph input `ax` not a parameter of `entry_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 223 | input_missing_in_code | `taskboard/postmortem_view.py:704` | `entry_rows` | graph input `bw` not a parameter of `entry_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 224 | input_missing_in_graph | `taskboard/postmortem_view.py:704` | `entry_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 225 | input_missing_in_code | `taskboard/postmortem_view.py:724` | `added_rows` | graph input `pm` not a parameter of `added_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 226 | input_missing_in_code | `taskboard/postmortem_view.py:724` | `added_rows` | graph input `board` not a parameter of `added_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 227 | input_missing_in_code | `taskboard/postmortem_view.py:724` | `added_rows` | graph input `cols` not a parameter of `added_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 228 | input_missing_in_code | `taskboard/postmortem_view.py:724` | `added_rows` | graph input `ax` not a parameter of `added_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 229 | input_missing_in_code | `taskboard/postmortem_view.py:724` | `added_rows` | graph input `bw` not a parameter of `added_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 230 | input_missing_in_graph | `taskboard/postmortem_view.py:724` | `added_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 231 | input_untyped_in_code | `taskboard/postmortem_view.py:267` | `slip_name` | `title` has no annotation (graph: `Optional[str]`) | PS | annotation omitted (postmortem_view.py:264; the repo's partial-annotation convention) |
| 232 | input_untyped_in_code | `taskboard/postmortem_view.py:755` | `slip_cells` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:732; the repo's partial-annotation convention) |
| 233 | input_untyped_in_code | `taskboard/postmortem_view.py:755` | `slip_cells` | `values` has no annotation (graph: `tuple`) | PS | annotation omitted (postmortem_view.py:732; the repo's partial-annotation convention) |
| 234 | output_type_mismatch | `taskboard/postmortem_view.py:755` | `slip_cells` | graph `list[tuple[str, str]]` vs code `list` | NT | `list` for `list[tuple[str, str]]` |
| 235 | input_missing_in_code | `taskboard/postmortem_view.py:783` | `slip_rows` | graph input `pm` not a parameter of `slip_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 236 | input_missing_in_code | `taskboard/postmortem_view.py:783` | `slip_rows` | graph input `cols` not a parameter of `slip_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 237 | input_missing_in_code | `taskboard/postmortem_view.py:783` | `slip_rows` | graph input `ax` not a parameter of `slip_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 238 | input_missing_in_code | `taskboard/postmortem_view.py:783` | `slip_rows` | graph input `bw` not a parameter of `slip_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 239 | input_missing_in_graph | `taskboard/postmortem_view.py:783` | `slip_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 240 | input_untyped_in_code | `taskboard/postmortem_view.py:813` | `phase_bar` | `median` has no annotation (graph: `Optional[int]`) | PS | annotation omitted (postmortem_view.py:788; the repo's partial-annotation convention) |
| 241 | input_untyped_in_code | `taskboard/postmortem_view.py:813` | `phase_bar` | `p90` has no annotation (graph: `Optional[int]`) | PS | annotation omitted (postmortem_view.py:788; the repo's partial-annotation convention) |
| 242 | input_missing_in_code | `taskboard/postmortem_view.py:827` | `phase_rows` | graph input `pm` not a parameter of `phase_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 243 | input_missing_in_code | `taskboard/postmortem_view.py:827` | `phase_rows` | graph input `phases` not a parameter of `phase_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 244 | input_missing_in_code | `taskboard/postmortem_view.py:827` | `phase_rows` | graph input `cols` not a parameter of `phase_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 245 | input_missing_in_code | `taskboard/postmortem_view.py:827` | `phase_rows` | graph input `ax` not a parameter of `phase_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 246 | input_missing_in_code | `taskboard/postmortem_view.py:827` | `phase_rows` | graph input `bw` not a parameter of `phase_rows` | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 247 | input_missing_in_graph | `taskboard/postmortem_view.py:827` | `phase_rows` | parameter `x: Ctx` not in graph | E4/5 | R-E4-B9-I8: the code takes one `Ctx` (postmortem_view.py:324) that `body_rows` builds; the graph listed separate inputs; record fix applied |
| 248 | input_untyped_in_code | `taskboard/postmortem_view.py:421` | `note_rows` | `notes` has no annotation (graph: `tuple`) | PS | annotation omitted (postmortem_view.py:413; the repo's partial-annotation convention) |
| 249 | input_untyped_in_code | `taskboard/postmortem_view.py:867` | `foot_rows` | `codes` has no annotation (graph: `tuple`) | PS | annotation omitted (postmortem_view.py:840; the repo's partial-annotation convention) |
| 250 | input_untyped_in_code | `taskboard/postmortem_view.py:867` | `foot_rows` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:840; the repo's partial-annotation convention) |
| 251 | input_missing_in_graph | `taskboard/postmortem_view.py:890` | `body_rows` | parameter `cal: None` not in graph | NT | `cal=None` → the board's calendar (`models.board_calendar`); the view passes none (:1147) |
| 252 | input_untyped_in_code | `taskboard/postmortem_view.py:890` | `body_rows` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:862; the repo's partial-annotation convention) |
| 253 | input_untyped_in_code | `taskboard/postmortem_view.py:890` | `body_rows` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (postmortem_view.py:862; the repo's partial-annotation convention) |
| 254 | input_untyped_in_code | `taskboard/postmortem_view.py:890` | `body_rows` | `ax` has no annotation (graph: `GanttAxis`) | PS | annotation omitted (postmortem_view.py:862; the repo's partial-annotation convention) |
| 255 | default_mismatch | `taskboard/postmortem_view.py:890` | `body_rows` | `reader_skipped`: graph no default vs code default `0` | NT | convenience default; the view passes both counts (:1147) |
| 256 | default_mismatch | `taskboard/postmortem_view.py:890` | `body_rows` | `unreadable`: graph no default vs code default `False` | NT | convenience default; the view passes both counts (:1147) |
| 257 | output_untyped_in_code | `taskboard/postmortem_view.py:890` | `body_rows` | graph `tuple[list[Text], dict[str, int]]`, no return annotation | PS | annotation omitted (postmortem_view.py:862; the repo's partial-annotation convention) |
| 258 | input_untyped_in_code | `taskboard/postmortem_view.py:1099` | `PostmortemView.__init__` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (postmortem_view.py:1066; the repo's partial-annotation convention) |
| 259 | default_mismatch | `taskboard/postmortem_view.py:1099` | `PostmortemView.__init__` | `pm`: graph no default vs code default `None` | NT | convenience default; the one caller (app.py:7712) passes it |
| 260 | default_mismatch | `taskboard/postmortem_view.py:1099` | `PostmortemView.__init__` | `reader_skipped`: graph no default vs code default `0` | NT | convenience default; the one caller (app.py:7712) passes it |
| 261 | output_type_mismatch | `taskboard/postmortem_view.py:1099` | `PostmortemView.__init__` | constructor node: graph `None` vs class `PostmortemView` | NT | constructor node: graph `None`, the class |
| 262 | output_untyped_in_code | `taskboard/postmortem_view.py:1128` | `PostmortemView._compile` | graph `Postmortem`, no return annotation | PS | annotation omitted (postmortem_view.py:1093; the repo's partial-annotation convention) |
| 263 | input_missing_in_code | `taskboard/postmortem_view.py:1146` | `PostmortemView.on_resize` | graph input `event` not a parameter of `PostmortemView.on_resize` | NT | Textual's unused event renamed `_event` |
| 264 | input_missing_in_graph | `taskboard/postmortem_view.py:1146` | `PostmortemView.on_resize` | parameter `_event: None` not in graph | NT | Textual's unused event renamed `_event` |
| 265 | output_untyped_in_code | `taskboard/report_html.py:540` | `postmortem_part` | graph `Optional[dict]`, no return annotation | PS | annotation omitted (report_html.py:535; the repo's partial-annotation convention) |
| 266 | input_untyped_in_code | `taskboard/report_html.py:419` | `section_html` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (report_html.py:416; the repo's partial-annotation convention) |
| 267 | input_untyped_in_code | `taskboard/report_html.py:419` | `section_html` | `board` has no annotation (graph: `Board`) | PS | annotation omitted (report_html.py:416; the repo's partial-annotation convention) |
| 268 | input_untyped_in_code | `taskboard/report_html.py:525` | `closed_row_html` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (report_html.py:521; the repo's partial-annotation convention) |
| 269 | input_untyped_in_code | `taskboard/report_html.py:275` | `_chart_svg` | `pm` has no annotation (graph: `Postmortem`) | PS | annotation omitted (report_html.py:273; the repo's partial-annotation convention) |

## Behaviour checks beyond the signature diff

The tool compares signatures only. These checks read the `func:` text of the graph nodes behind the
findings, plus every node an E4 integration, the E4 mutfix pass or the E5 fix pass touched
(`e4-integ-r0r1.md`, `e4-integ-r2.md`, `e4-integ-r3.md`, `e4-mutfix-b9.md`, `e5-fixes.md`). The
integrators' own product edits were read as diffs: `80296f3..3783606` (R0/R1: `models.py` only),
`7157514..713f033` (R2: `postmortem.py` only), `fde9c8e..98a76d0` (R3: `modals.py`,
`postmortem_view.py`, `views.py`); the mutfix pass `3b80702..dbcfb91` changed no product file; the
E5 pass `3fa1ed4..09a2e4a` changed seven.

### G-1. The four nodes removed by design

- **`palette_commands`, `TaskboardApp._on_palette_run`, `CommandPalette.on_input_changed`,
  `CommandPalette.action_run`** (`incR0a/graph-baseline-R0a.cw.md:36`, `:69`, `:110`, `:118`)
  are the retired palette.
- **R0a's graph removes them:** `incR0a/graph-R0a.cw.md:13-17`, "Removed from the baseline (no
  node here, no code after)", with `palette_rows` and `TaskboardApp.palette_run` as their
  replacements (R-E1-R0-2, R-OWN-9-1).
- **The code agrees:** all four are absent from HEAD `taskboard/`, and base `6c7221d` defines them.
  R-E4-B9-8 moved their 11 test callers to `palette_rows`.

### G-2. The 35 nodes that layering replaced

- **32 are a baseline node replaced by another baseline or by its own increment's prototype.**
  This is the intended effect of putting the baselines first. Examples:
  - `read`: baseline R1 → R2 → R3a → R3b → R1;
  - `compile_postmortem`: baseline R3a → R3b → R2;
  - `silent_wd`: baseline R2 → R0b; `append_records`: baseline R2 → R1;
  - `palette_rows`, `palette_tier`, `refuse_view`, `refuse_screen`: baseline R3a → R0a;
  - `Board.__init__`, `Board.load`, `Board.save`, `Board.save_atomic`, `append`,
    `TaskboardApp.action_undo`: baseline R1 → R1;
  - `_stage_cells`, `stage_cells`, `_log_rows`, `_roadblock_row`, `_thread_lines`, `live_groups`,
    `HelpModal.compose`, `HelpModal._fit_keys`: baseline R0b → R0b;
  - `extract`: baseline R3a → R3b → R3b; `write_reports`, `board_calendar`, `staged_calendar`:
    baseline R3a → R3b (base text, unchanged nodes).
- **3 are an R0a prototype node replaced by R3a's.** Each R0a promise was checked in the code:
  - **`TaskboardApp.check_action`** (`incR0a/graph-R0a.cw.md:130` → `incR3a/graph-R3a.cw.md:441`).
    R0a: `command_palette` is allowed wherever the held screens allow `quit`, over modals too, and
    the when strip holds it. HEAD: the strip refuses every seat action (app.py:3206-3213); the
    home, agenda, people, marks, added list, capture pad and Plan return `action in ("quit",
    "command_palette")` (:3237-3247); a modal falls through to `True`. R3a's clause for a
    `PostmortemView` on the stack (:3225-3230) returns the same pair, before the early return of
    the screen keys, as R3a's node says.
  - **`works_in`** (`incR0a/graph-R0a.cw.md:67` → `incR3a/graph-R3a.cw.md:466`). R0a: the row's
    views and keys joined in the view keys' order. HEAD (keymap.py): the same join, plus R3a's
    `Key.also` place appended to the views only (LLR-5903.7 amended).
  - **`TaskboardApp.palette_run`** (`incR0a/graph-R0a.cw.md:118` → `incR3a/graph-R3a.cw.md:449`).
    R0a: help screens popped first; on the main screen a view-scoped row not live refuses with
    `refuse_view`; over a text screen only `quit` runs; over another screen only a screen key that
    `check_action` allows runs; Textual's own commands run as Textual does. HEAD (app.py:4434-4470)
    keeps each branch and inserts R3a's two (the postmortem on the stack; `r` over `P`'s list)
    before the text-screen branch.

### E4/E5-era deltas: graph text written before a later ruling (not drift)

The E2 graphs are the design record, and they predate these rulings. Each delta below is a change a
ruling required, with an amended or new requirement and a test written first, or a record-only
rename the conductor ruled. No delta drops a behaviour the requirements still hold.

| # | Node (graph line) | The graph says | The code does (HEAD) | Ruling, requirement, test |
|---|---|---|---|---|
| E-a | `Board.__init__` (`incR1/graph-R1.cw.md:128`), `Board.load` (`:136`) | `__init__` takes `self._logged = history.snapshot(self)`; `load` takes the baseline "again" after the phase spelling | `__init__` takes it through `_take_baseline()` unless the keyword-only `_baseline=False` (models.py:1437, :1467); `load` builds with `_baseline=False` and takes it once, after the spelling (:1542-1545) | R-E4-B9-2 (product defect found at the R0/R1 integration); LLR-5917.3; `test_tc_7133_a_failed_baseline_never_stops_the_load` RED `(5 - 3) == 1`; finding #74 |
| E-b | `append_records` (`incR1/graph-R1.cw.md:81`) | "nothing to write → returns 0"; each record finished as its kind | also: a record whose `task` is not a recordable id is dropped, an explicit record's unrecordable `project` is written null, and when every record is dropped it returns 0 before opening the file (history.py `_finish`, `append_records`). `snapshot` (`:39`) now tests the id rule before hashing, so an unhashable id no longer empties the baseline: the code now meets that node's "per task whose id is recordable … never raises" | E5-B9-1; LLR-5911.7, LLR-5911.8 addenda; `test_tc_e5_b9_1_an_unhashable_id_never_empties_the_log`, `…_no_birth_or_deletion_of_an_unrecordable_id`, `test_tc_e5_b9_1_the_writer_skips_an_unrecordable_task_and_nulls_its_project`, each RED first |
| E-c | `PostmortemView.on_date_change` (`incR3a/graph-R3a.cw.md:339`) | `_compile(today)` and `_paint` | the recompile is guarded as opening is: on a raise, one notice (`refuse_failed`), the held compilation and its day stay, nothing leaves the timer (postmortem_view.py:1112-1124) | E5-B9-7; new LLR-5983.6; `test_tc_e5_b9_7_a_raising_recompile_keeps_the_postmortem` RED |
| E-d | `TaskboardApp._write_report` (`incR3a/graph-baseline-R3a.cw.md:149`), `write_reports` (`incR3b/graph-baseline-R3b.cw.md:23`, base text) | on `OSError` the notice and None; "a bad kind writes nothing" | `OSError` or `UnicodeError` (app.py:4545); every page rendered and encoded before the folder or any file is touched, so a lone surrogate writes nothing (report_html.py:599); `__main__.py:219` catches it too (`run_report` is no node) | E5-B9-10 (on `main` too); LLR-5982.7 amended, new LLR-5985.7/.8; `test_tc_e5_b9_10_a_lone_surrogate_writes_no_file`, `test_tc_e5_b9_10_cli_exits_1_and_writes_nothing`, `test_tc_7462_a_lone_surrogate_notice_no_offer_no_file` |
| E-e | `render_flow` (`incR1/graph-baseline-R1.cw.md:154`; "unchanged seat" in `incR1/graph-R1.cw.md:23`) | reads the history and draws cycle times, the heatmap and the throughput | its helpers changed, and no graph names them: `_flow_heatmap` walks only the 8-week window, so an edge day (`0001-01-01`, `9999-12-31`) is clamped and never raises (views.py); `_flow_parse_at` ignores a time with a UTC offset (E5) | R-E4-B9-16 F2 (on `main` too: OverflowError after 6.2 s) and E5-B9-9 (on `main` too: `TypeError`); R-E5-B9-1 (the FLOW view's canon row at the fold); `test_R_E4_B9_16_F2_flow_never_raises_on_an_edge_history_day` and its two siblings, `test_TC_E5_B9_9_flow_reads_lines_with_and_without_a_utc_offset`, `…_key_7_opens_the_flow_over_an_offset_line` |
| E-f | 16 nodes of `incR2/graph-R2.cw.md` (`_summary` … `_phases`) | private names | public names (postmortem.py:90-722): `summary`, `moment`, `Days`, `project_on`, `read_records`, `end_day`, `project_start`, `notes_for`, `why_not`, `stage_section`, `roadblock_section`, `entry_weeks`, `unforeseen_section`, `slip_section`, `p90`, `phase_section`; `_Workdays` matches (the R2 integrator renamed the code's `Workdays`, `713f033`) | R-E4-B9-I7; the product's examples byte-identical (`e4-integ-r2.md` §5); **record fix applied** |
| E-g | R3a's section builders and `stage_right` (`incR3a/graph-R3a.cw.md:143-260`) | `stage_rows(pm, board, cols, ax, bw)` and siblings; `phase_rows(pm, phases, cols, ax, bw)`; `stage_right(stage, rbs, slips, added)` | each builder takes one `Ctx` (postmortem_view.py:324: `pm`, `board`, `cols`, `ax`, `bw`, `hue`, `cal`, `ground`) built once per paint by `body_rows`; `phase_rows` reads `x.board.phases`; `stage_right(stage, shift, slips, added, rbs)` | R-E4-B9-I8; the tests call the code's form with every expected value unchanged (`e4-integ-r3.md` §1 row 7); **record fix applied** |
| E-h | `ProjectPicker.compose` (`incR3a/graph-R3a.cw.md:474`) | two title rows | one `Label` holding the two rows (`\n`), so no margin falls between them (modals.py:2012) | the R3 integration's row 8 (TC-7411 ×2 RED: the second row one row lower), accepted by the conductor ("the `P` list title as one two-line label"); the painted rows are the node's |
| E-i | `stage_section` (`_stages` before I7, `incR2/graph-R2.cw.md`), `body_rows` (`incR3a/graph-R3a.cw.md:280`) | `stage_section` takes `project`; R3a's `Ctx` (not a node before I8) held the day | `stage_section(stages, own, cal, wd, days, end, since, start)`: the unused `project` and `today` dropped; `slip_section`'s always-true test dropped; `Ctx` and `body_rows` lose `today`, "the day is the axis's own"; `postmortem_view._lit` is `plan_view._lit` | E5-B9-11, no behaviour change; `test_tc_e5_b9_11_no_unused_parameter_alias_or_dead_test` and `test_tc_e5_b9_11_one_cut_helper_and_no_dead_ctx_field` RED first; seen in the check re-run as `project` not a parameter of `stage_section` |

Not deltas, checked:
- **`_Workdays.size_end` and `StageRow.size_end`** (R-E3-B9-19, R-E4-B9-I6) were added to
  `incR2/graph-R2.cw.md` at the R2 integration (`713f033`), with the edge from `_stages` and the
  `[Data: StageRow]` field. Code and graph agree.
- **`ruler_texts`** (`incR3a/graph-R3a.cw.md:77`): the R3 integration restyled `▽ ▼ ◂` `not bold`
  (row 9), so the code now meets the node's tones (`mut`, `bright`, `mut`).
- **The R3 integration's speed-up** (row 10, LLR-5983.2): `Ctx.ground` (the guides and weekends
  once per paint), `task_index` and `task_stage(…, tasks)` (postmortem_view.py, not graph nodes)
  give the same values; `per_stage` (`:135`) still counts by the task's stage today. The repaint
  went from 298 ms to 44/63 ms.
- **`section_html`** (`incR3b/graph-R3b.cw.md:34`): E5-B9-6 finds the board's first phase by
  position, never by the name «Backlog». The node names no phase, so the code now meets LLR-5980.2's
  rule and LLR-5985.4's phase-bars clause (`test_tc_7478_phase_bars_find_the_first_phase_by_position`).
- **R-E4-B9-17** (the 30-column case of LLR-5973.6) changed no product file.
- **The mutfix pass** (`dbcfb91`, R-E4-B9-12) changed test files only.

## Proposed rulings

The extraction's rulings are numbered R-E2X-B9-1..8, apart from the batch end's corrective passes.

- **R-E2X-B9-1 — Removed by design (4), accepted.** The retired palette is gone as R0a's graph says
  (G-1). Nothing changes.
- **R-E2X-B9-2 — Not a function (11), accepted.** The marker marks functions only, the same tool
  limit as batches 5 to 8. Each exists in the module the graph names with the fields the node lists:
  `Key` with `words` (and R3a's `also`); `TaskboardApp.COMMANDS = {SeatCommands}`; `_Workdays`
  (its four methods are marked); R2's seven result classes; `dates.Calendar`, unchanged since base.
- **R-E2X-B9-3 — Pre-existing signature (148), accepted.**
  - 78 are as on base `6c7221d`: 52 parameters or returns (`legend_entries` 13, `_stage_cells`,
    `_log_rows`, `_thread_lines` and `stage_gantt` 4 each, `TaskboardApp.__init__` and `board_rows`
    3 each, and 17 more across 14 defs), and 26 annotations base omits (`render_flow` 7, and 19
    across 16 defs).
  - 70 are new defs or new parameters that omit the annotation, the repo's partial-annotation
    convention: `compile_postmortem` 6, `_Workdays`' four methods 12, `stage_days` 1,
    `postmortem_view.py`'s painters 37, `report_html.py`'s four section helpers 5, R1's `snapshot`,
    `deleted`, `append_records` (2) and `Board.log_next`, and R0b's new `cal` on three stage-gantt
    helpers and `silent_wd`.
- **R-E2X-B9-4 — Notation (42), accepted.**
  - **3 names:** `TaskboardApp.open_on_board` is a module function `open_on_board(app, bid,
    task_id)`; `esc` is `report._e` (aliased in `report_html`); `render_deck` is
    `report_deck.render`. All three as on base.
  - **4 bare output types:** `out: int`, `out: list[Key]`, `out: Hits` ×2 are read as the output's
    name.
  - **8 renamed inputs** (both sides counted): `cols` → `c` ×2, `rb` → `r`, `event` → `_event`.
  - **4 plumbing inputs:** `today` on `cols_for` (its func already lays the axis on today), `hue`
    on `head_text` and `legend_text`, `cal` on `body_rows`.
  - **4 input types:** `silent_wd`'s `str | None` (an unreadable `next` gives 0), `today: date |
    None` ×2, `rule_row`'s key as a built `Text | None`.
  - **11 convenience defaults:** `cal=None` ×4 (the default calendar; every caller passes the
    board's), `today=None` ×2, `cut=False`, `reader_skipped=0` ×2, `unreadable=False`, `pm=None`.
  - **8 outputs:** `list` for `list[tuple[str, str]]` ×5, `list` for `list[date]`, the chip as
    `str` (styled by `stage_rows`), the constructor node.
- **R-E2X-B9-5 — Info (7), accepted.** The 35 replaced nodes keep their earlier promises (G-2).
  The 6 loose matches are the tool's own info.
- **R-E2X-B9-6 — E4/E5-era change (57 findings; 9 behaviour deltas E-a to E-i), accepted. Not
  drift.** Each delta implements a ruling with a test written first (E-f, E-g: record renames with
  byte-identical examples and unchanged expected values; E-h, E-i: no behaviour change, the
  painted rows as the node says).
- **R-E2X-B9-7 — Record fixes R-E4-B9-I7 and R-E4-B9-I8: applied** (the conductor ruled both at E4;
  § "Record fixes applied" below).
- **R-E2X-B9-8 — Further record fixes, proposed, not applied** (graph text only, no product
  change):
  1. `incR1/graph-R1.cw.md:128`, `:136` (`Board.__init__`, `Board.load`): the baseline through
     `_take_baseline`, skipped with `_baseline=False`, and taken once in `load` after the spelling
     (E-a). This would clear the last first-pass E4/5 finding (#74).
  2. `incR1/graph-R1.cw.md:81` (`append_records`): the dropped unrecordable task, the nulled
     project, 0 before the file opens when nothing is left (E-b).
  3. `incR3a/graph-R3a.cw.md:339` (`PostmortemView.on_date_change`): the guarded recompile (E-c).
  4. `incR2/graph-R2.cw.md`: `stage_section` without `Project project` (E-i), and the inputs of the
     renamed helpers to the code's names (`stages_`, `rb`, `unf`, `sl`, `ph`, `es`, `kind`, `xs`,
     `m`, `pid`). This would clear the 27 parameter findings the check re-run adds (below).
  5. `incR3a/graph-R3a.cw.md:474` (`ProjectPicker.compose`): «one label of two rows» (E-h).
  6. Base text, optional: `incR3a/graph-baseline-R3a.cw.md:149` and
     `incR3b/graph-baseline-R3b.cw.md:23` (the `UnicodeError` arm, E-d);
     `incR1/graph-R1.cw.md:23`'s "unchanged seat" for `render_flow` (E-e).
  7. Base names, optional: `TaskboardApp.open_on_board` → `open_on_board`, `esc` → `_e`,
     `render_deck` → `render` in `report_deck.py` (`incR0a/graph-baseline-R0a.cw.md:78`,
     `incR3b/graph-baseline-R3b.cw.md:31`, `:55`).
  8. Notation, optional: the plumbing inputs `hue`, `today`, `cal`; the `c`/`r`/`_event` renames;
     bare output types written with a name.
- **REAL DRIFT — none.** No finding and no node checked shows a behaviour a graph promised that the
  code does not do. The exceptions are the behaviours a later ruling changed (R-E2X-B9-6) and the
  four removals R0a's graph records (R-E2X-B9-1).

Drift count: **0**.

## Record fixes applied (R-E4-B9-I7, R-E4-B9-I8)

Both were ruled by the conductor at E4 (`00-e3-rulings.md`: "the batch-end extraction updates the
graph to the code's names, a record-only fix, so no test churns"). Graph text only: no node, entity
or edge added or removed, and no product or test file touched.

| # | graph | nodes | what changed |
|---|---|---|---|
| I7 | `incR2/graph-R2.cw.md` | 16 nodes, their edges and the names in other nodes' `func:`/`in:` text | `_summary` → `summary`, `_moment` → `moment`, `_Days` → `Days`, `_project_on` → `project_on`, `_read` → `read_records`, `_end_day` → `end_day`, `_start` → `project_start`, `_notes` → `notes_for`, `_why` → `why_not`, `_stages` → `stage_section`, `_roadblocks` → `roadblock_section`, `_entry_weeks` → `entry_weeks`, `_unforeseen` → `unforeseen_section`, `_slips` → `slip_section`, `_p90` → `p90`, `_phases` → `phase_section` (a word-bounded replace; `planned_start`, `project_stages` untouched). `_Workdays` keeps its name: the code's. A header note (after the "Reused seats" block) lists the renames and says behaviour, inputs and examples are unchanged |
| I8 | `incR3a/graph-R3a.cw.md` | `stage_rows`, `roadblock_rows`, `owner_rows`, `entry_rows`, `added_rows`, `slip_rows`, `phase_rows` (`:151`-`:262`), `stage_right` (`:143`) | each builder's `in:` is `Ctx x`, and its `func:` opens with what `x` is (`stage_rows` lists the fields `pm`, `board`, `cols`, `ax`, `bw`, `hue`, `cal`, `ground`; `phase_rows` reads `x.board.phases`); `stage_right`'s `in:` is `StageRow stage; int? shift; int slips; int added; int rbs`, with `shift` (the row's own `start_shift`) named in its func |

The conductor's ruling says "five section builders"; the code, `e4-integ-r3.md` §8 and the graph
have seven (the five are the five tests the R3 integration re-pointed: TC-7435, 7442, 7447, 7450,
7451). The fix covers all seven and `stage_right`, as §8 proposed. `incR3b/graph-R3b.cw.md` has no
builder node and was not touched.

**Lint on each touched graph** (node, entity and edge counts equal before and after):

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-02/incR2/graph-R2.cw.md
before: not read=0 nodes=31 entities=13 edges=68
after:  not read=0 nodes=31 entities=13 edges=68
exit=0
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-02/incR3a/graph-R3a.cw.md
before: not read=0 nodes=57 entities=10 edges=82
after:  not read=0 nodes=57 entities=10 edges=82
exit=0
```

**Check re-run** on a fresh throwaway clone of `09a2e4a` (`/tmp/b9-e2-EpD4/clone2`, the same commands
and graph order, the graphs read from the worktree with the two fixes):

`marks=176 graph_nodes=195 calls=490 findings=309 parse_failures=0`

```
176 marks written, 19 nodes without code, 35 nodes replaced by a later graph: (the same 35)
```

- **Gone (56):** the 16 I7 nodes without code, and I8's 40 (the 39 builder inputs, `stage_right`'s
  `shift`).
- **New (96):** the 15 renamed R2 functions are now marked (`Days` is a class) and compared.
  - 1 NF: `Days`.
  - 68 PS: omitted annotations on those 15 functions (and `stage_right`'s `shift`).
  - 26 NT: parameter renames, both sides counted (`summary` 10; `end_day`, `entry_weeks`,
    `roadblock_section`, `notes_for`, `p90`, `project_on`, `read_records`, `unforeseen_section`
    2 each).
  - 1 E4/5: `project` not a parameter of `stage_section` (E-i, E5-B9-11).
- **Classes after:** PS 216, NT 68, NF 12, INFO 7, RM 4, E4/5 2 (#74's `_baseline`, E-a; and E-i),
  DRIFT **0**. Count check: 216 + 68 + 12 + 7 + 4 + 2 = 309.

## Not done

- **No graph was edited beyond I7 and I8.** R-E2X-B9-8's fixes wait for the conductor.
- **The requirement texts were not touched.** `e4-integ-r2.md` §5 says R2's slice rows 3–13 carry
  the private names too; they are requirement text, outside this record.
- **No pytest and no lint of the untouched graphs.** The E5 pass's own runs are in `e5-fixes.md`.
- **The signature diff cannot see behaviour.** The deltas come from reading the node texts against
  HEAD, the integrators' diffs and the E4/E5 records. A node no finding and no record points at was
  not re-read line by line.
- **The throwaway folder `/tmp/b9-e2-EpD4`** (both clones with their marks, `out/` and `out2/`, the
  exported trees and the helper scripts) was deleted after this record was written.
