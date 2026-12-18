# Batch-end E2 extraction — batch 2026-12-17-batch-03 (batch 7: project stages and the entry log)

This ran on a throwaway clone (`git clone --no-hardlinks`) of worktree
`/home/javierg/github/taskboard-wt/b7-e2x` at `85d68c4` (branch `b7-e2x-batch07`),
under `/tmp/e2x-7U7ZeE/clone`. Nothing ran against the real home: every process importing
`taskboard` had `HOME=$(mktemp -d)`. No network, no clipboard, no pytest. No git command
changed state in the worktree. The only writes to the worktree are these two report files.

The four prototype graphs were layered in increment order:
1. incG1 `graph-proto-G1.cw.md`
2. incG2 `graph-proto-G2.cw.md`
3. incG3 `graph-proto-G3.cw.md`
4. incG4 `graph-proto-G4.cw.md`

The graphs were last edited at `ed42860` (E4 integration; G4 gained `max_lines`, R-E4-2). The batch's
code base before E4 is `5f49908`. "Pre-existing" below means present on that base.

## Commands

```
BASE=$(mktemp -d /tmp/e2x-XXXXXX)            # /tmp/e2x-7U7ZeE
git clone --no-hardlinks /home/javierg/github/taskboard-wt/b7-e2x "$BASE/clone"
cd "$BASE/clone"
G=/home/javierg/github/taskboard-wt/b7-e2x/.dev-flow/2026-12-17-batch-03

HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_marks.py --repo . --layered \
  --graph $G/incG1/graph-proto-G1.cw.md --graph $G/incG2/graph-proto-G2.cw.md \
  --graph $G/incG3/graph-proto-G3.cw.md --graph $G/incG4/graph-proto-G4.cw.md

mkdir -p "$BASE/out"
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_extract.py --repo . --layered \
  --graph $G/incG1/graph-proto-G1.cw.md --graph $G/incG2/graph-proto-G2.cw.md \
  --graph $G/incG3/graph-proto-G3.cw.md --graph $G/incG4/graph-proto-G4.cw.md \
  --path taskboard --out "$BASE/out"
```

- **Both tools ran unmodified.** Every graph node names a `.py` module, so the batch-5 README
  crash (`.dev-flow/2026-12-17-batch-01/evidence/batch-end-e2-extraction.md`) did not occur and
  no scratch copy was needed.
- **`codewire_marks.py --layered`** wrote 118 marks. It found 8 nodes with no def and 2 nodes
  replaced by a later graph, as designed: `KEYMAP` and `TaskboardApp.__init__`.
- **`codewire_extract.py` summary line:**

  `marks=118 graph_nodes=126 calls=223 findings=200 parse_failures=0`

  The 200 findings are 199 drift-kind and 1 info. The report also counts 950 ambiguous call
  resolutions, which are name matches and are not findings.

The tool's full list is `batch-end-e2-diff-report.md`, copied byte for byte from
`$BASE/out/diff-report.md` (checked with `cmp`).

**How the classes were assigned.** For every finding, a script read the def's signature
on base `5f49908`, on each E4 merge (`c7e725e`, `597412a`, `21bfde0`), on the E5 merge (`576981d`)
and on HEAD `85d68c4`. **No flagged signature changed after E4.** Every one was set at E4
implementation or earlier. Each finding whose signature differs from the graph was then checked
against the node's `func:` text in the code.

## Counts

| Class | Code | Findings | Sub-kinds |
|---|---|---|---|
| Not a function | NF | 6 | 4 dataclasses, 1 class attribute, 1 module constant |
| Container name | CN | 2 | `TaskboardApp.PeopleDirectory._saved`, `keymap.PRESENT_KEYS` |
| Pre-existing signature | PS | 117 | 55 already so on base `5f49908`; 62 new helpers with annotations omitted (the repo's partial-annotation convention) |
| Notation | NT | 74 | 36 parameter renames (both sides counted); 16 extra plumbing inputs; 10 output spellings/constructor nodes; 7 input types; 4 defaults; 1 state-held index |
| Layered info | INFO | 1 | `KEYMAP`, `TaskboardApp.__init__` replaced by a later graph |
| E5-era change | E5 | 0 | none of the 200 (see "Behaviour checks" for the E5-era deltas, which the signature diff cannot see) |
| REAL DRIFT | DRIFT | **0** | — |

Count check: 6 + 2 + 117 + 74 + 1 + 0 + 0 = 200.

## Finding classifications (all 200)

Legend: `NF` not a function · `CN` container name · `PS` pre-existing signature (base, or
annotation omitted on a new helper) · `NT` notation · `INFO` layered info · `E5` E5-era change ·
`DRIFT` REAL DRIFT. The `#` follows the tool's report order (grouped by kind). Lines are
HEAD `85d68c4`. The tool's `where` line is the line of the `# node:` mark, one line above the
def.

| # | Kind | Where | Node | Finding | Class | Detail |
|---|---|---|---|---|---|---|
| 1 | node without mark | `taskboard/models.py` | — | `Stage` | NF | `@dataclass(frozen=True)` class (models.py:1163) |
| 2 | node without mark | `taskboard/models.py` | — | `Project` | NF | `@dataclass` class (models.py:1080) |
| 3 | node without mark | `taskboard/models.py` | — | `Task` | NF | `@dataclass` class (models.py:1320) |
| 4 | node without mark | `taskboard/modals.py` | — | `ProjectModal.BINDINGS` | NF | class attribute list (modals.py:1639) |
| 5 | node without mark | `taskboard/people.py` | — | `Person` | NF | `@dataclass` class (people.py:50) |
| 6 | node without mark | `taskboard/app.py` | — | `TaskboardApp.PeopleDirectory._saved` | CN | graph nests it in `TaskboardApp`; code has the top-level screen `PeopleDirectory` (app.py:1318) with `def _saved(self, handle)` at app.py:1422 — the def exists, only the container path differs; behaviour as the node says (add/edit through `*fields`, `(OSError, ValueError)` → `The directory was not saved: …`, re-order, repaint) |
| 7 | node without mark | `taskboard/keymap.py` | — | `KEYMAP` | NF | module tuple constant (keymap.py:55); E `entry_strip` row keymap.py:82, `<`/`>` rows :118-119 present |
| 8 | node without mark | `taskboard/keymap.py` | — | `keymap.PRESENT_KEYS` | CN | graph prefixes the module (`keymap.`) as if a container; code: module constant `PRESENT_KEYS` (keymap.py:273), also not a function; the `e`/`E` `entries` row is at keymap.py:288 |
| 9 | graph input not in code | `taskboard/modals.py:1799` | `ProjectModal._show_stage` | graph input `index` not a parameter of `ProjectModal._show_stage` | NT | the index is the modal's state `self._stage_index` (modals.py:1804), the highlighted draft the node writes; same fields written, board never written |
| 10 | graph input not in code | `taskboard/views.py:4323` | `_stage_axis` | graph input `active` not a parameter of `_stage_axis` | NT | rename to `projs` |
| 11 | graph input not in code | `taskboard/views.py:4379` | `_stage_gantt_rows` | graph input `active` not a parameter of `_stage_gantt_rows` | NT | rename to `projs` |
| 12 | graph input not in code | `taskboard/views.py:4379` | `_stage_gantt_rows` | graph input `axis` not a parameter of `_stage_gantt_rows` | NT | rename to `ax` |
| 13 | graph input not in code | `taskboard/views.py:4379` | `_stage_gantt_rows` | graph input `width` not a parameter of `_stage_gantt_rows` | NT | rename to `w` |
| 14 | graph input not in code | `taskboard/views.py:4250` | `_stage_cells` | graph input `axis` not a parameter of `_stage_cells` | NT | rename to `ax` |
| 15 | graph input not in code | `taskboard/views.py:4556` | `_log_rows` | graph input `active` not a parameter of `_log_rows` | NT | rename to `projs` |
| 16 | graph input not in code | `taskboard/views.py:4556` | `_log_rows` | graph input `axis` not a parameter of `_log_rows` | NT | rename to `ax` |
| 17 | graph input not in code | `taskboard/views.py:4556` | `_log_rows` | graph input `width` not a parameter of `_log_rows` | NT | rename to `w` |
| 18 | graph input not in code | `taskboard/views.py:4533` | `_log_cells` | graph input `axis` not a parameter of `_log_cells` | NT | rename to `ax` |
| 19 | graph input not in code | `taskboard/views.py:4533` | `_log_cells` | graph input `entries` not a parameter of `_log_cells` | NT | rename to `items` |
| 20 | graph input not in code | `taskboard/views.py:4512` | `_log_block_marks` | graph input `axis` not a parameter of `_log_block_marks` | NT | rename to `ax` |
| 21 | graph input not in code | `taskboard/views.py:4502` | `_log_point_marks` | graph input `axis` not a parameter of `_log_point_marks` | NT | rename to `ax` |
| 22 | graph input not in code | `taskboard/views.py:4740` | `_roadblock_rows` | graph input `active` not a parameter of `_roadblock_rows` | NT | rename to `projs` |
| 23 | graph input not in code | `taskboard/views.py:4682` | `_roadblock_row` | graph input `scope` not a parameter of `_roadblock_row` | NT | rename to `sp` (a `_StageProj` holding that project) |
| 24 | graph input not in code | `taskboard/views.py:4682` | `_roadblock_row` | graph input `roadblock` not a parameter of `_roadblock_row` | NT | rename to `rb` |
| 25 | graph input not in code | `taskboard/views.py:4765` | `_ahead_line` | graph input `active` not a parameter of `_ahead_line` | NT | rename to `projs` |
| 26 | graph input not in code | `taskboard/views.py:4810` | `_thread_lines` | graph input `active` not a parameter of `_thread_lines` | NT | rename to `projs` |
| 27 | graph input not in code | `taskboard/views.py:4912` | `_retro_rows` | graph input `project` not a parameter of `_retro_rows` | NT | rename to `sp` (a `_StageProj` holding that project) |
| 28 | code param not in graph | `taskboard/modals.py:1663` | `ProjectModal.__init__` | parameter `tags_in_use: None` not in graph | PS | `ProjectModal.__init__` on base `5f49908` already takes `tags_in_use`; the graph node lists only what the batch reads |
| 29 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `today: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `today`; the graph node lists only what the batch reads |
| 30 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `width: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `width`; the graph node lists only what the batch reads |
| 31 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `height: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `height`; the graph node lists only what the batch reads |
| 32 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `line_map: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `line_map`; the graph node lists only what the batch reads |
| 33 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `presentation: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `presentation`; the graph node lists only what the batch reads |
| 34 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `sort: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `sort`; the graph node lists only what the batch reads |
| 35 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `group: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `group`; the graph node lists only what the batch reads |
| 36 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `collapsed: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `collapsed`; the graph node lists only what the batch reads |
| 37 | code param not in graph | `taskboard/views.py:7701` | `render_kanban` | parameter `focus: None` not in graph | PS | `render_kanban` on base `5f49908` already takes `focus`; the graph node lists only what the batch reads |
| 38 | code param not in graph | `taskboard/strip.py:624` | `WhenStrip.__init__` | parameter `**kwargs: None` not in graph | PS | `WhenStrip.__init__` on base `5f49908` already takes `**kwargs`; the graph node lists only what the batch reads |
| 39 | code param not in graph | `taskboard/views.py:4323` | `_stage_axis` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 40 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 41 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `board: None` not in graph | NT | extra input: the board, to look tasks/projects up by id |
| 42 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 43 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `geo: None` not in graph | NT | extra input: the shipped ground (guides, weekends) the field is painted over |
| 44 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `w: int` not in graph | NT | rename, graph `width`: the width (graph `width`) |
| 45 | code param not in graph | `taskboard/views.py:4379` | `_stage_gantt_rows` | parameter `tids: dict \| None` not in graph | NT | extra input: the out-dict of drawn task rows (`stage_gantt`'s `line_map` promise) |
| 46 | code param not in graph | `taskboard/views.py:4250` | `_stage_cells` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 47 | code param not in graph | `taskboard/views.py:4215` | `_stage_state` | parameter `opens: None` not in graph | NT | extra input: the project's open roadblocks read once (same answer as `entries.stage_blocked`; views.py:4221-4222) |
| 48 | code param not in graph | `taskboard/views.py:4556` | `_log_rows` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 49 | code param not in graph | `taskboard/views.py:4556` | `_log_rows` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 50 | code param not in graph | `taskboard/views.py:4556` | `_log_rows` | parameter `geo: None` not in graph | NT | extra input: the shipped ground (guides, weekends) the field is painted over |
| 51 | code param not in graph | `taskboard/views.py:4556` | `_log_rows` | parameter `w: int` not in graph | NT | rename, graph `width`: the width (graph `width`) |
| 52 | code param not in graph | `taskboard/views.py:4556` | `_log_rows` | parameter `today: date` not in graph | NT | extra input: TODAY, for the open-lane marks the node draws |
| 53 | code param not in graph | `taskboard/views.py:4533` | `_log_cells` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 54 | code param not in graph | `taskboard/views.py:4533` | `_log_cells` | parameter `sp: _StageProj` not in graph | NT | extra input: `_StageProj`, the per-project read (project + scope row + roadblocks/follow-ups/resolutions) — its resolutions and follow-ups, for the resolved-roadblock life the node draws |
| 55 | code param not in graph | `taskboard/views.py:4533` | `_log_cells` | parameter `items: None` not in graph | NT | rename, graph `entries`: the entries list (graph `entries`) |
| 56 | code param not in graph | `taskboard/views.py:4512` | `_log_block_marks` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 57 | code param not in graph | `taskboard/views.py:4512` | `_log_block_marks` | parameter `follows: None` not in graph | NT | extra input: the roadblock's follow-ups read once (graph: 'reads ... the parent follow-up entries') |
| 58 | code param not in graph | `taskboard/views.py:4502` | `_log_point_marks` | parameter `ax: GanttAxis` not in graph | NT | rename, graph `axis`: the axis (graph `axis`) |
| 59 | code param not in graph | `taskboard/views.py:4740` | `_roadblock_rows` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 60 | code param not in graph | `taskboard/views.py:4740` | `_roadblock_rows` | parameter `people: None` not in graph | NT | extra input: the people directory, for the owner/stakeholder display the node describes |
| 61 | code param not in graph | `taskboard/views.py:4682` | `_roadblock_row` | parameter `sp: _StageProj` not in graph | NT | rename, graph `scope`: `_StageProj`, the per-project read (project + scope row + roadblocks/follow-ups/resolutions) |
| 62 | code param not in graph | `taskboard/views.py:4682` | `_roadblock_row` | parameter `rb: None` not in graph | NT | rename, graph `roadblock`: the roadblock (graph `roadblock`) |
| 63 | code param not in graph | `taskboard/views.py:4682` | `_roadblock_row` | parameter `people: None` not in graph | NT | extra input: the people directory, for the owner/stakeholder display the node describes |
| 64 | code param not in graph | `taskboard/views.py:4765` | `_ahead_line` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 65 | code param not in graph | `taskboard/views.py:4810` | `_thread_lines` | parameter `projs: None` not in graph | NT | rename, graph `active`: the active projects as `_StageProj` (graph `active`) |
| 66 | code param not in graph | `taskboard/views.py:4810` | `_thread_lines` | parameter `people: None` not in graph | NT | extra input: the people directory, for the owner/stakeholder display the node describes |
| 67 | code param not in graph | `taskboard/views.py:4912` | `_retro_rows` | parameter `sp: _StageProj` not in graph | NT | rename, graph `project`: `_StageProj`, the per-project read (project + scope row + roadblocks/follow-ups/resolutions) |
| 68 | code param not in graph | `taskboard/views.py:4912` | `_retro_rows` | parameter `sel: None` not in graph | NT | extra input: the selection, to reverse the selected row (LLR-5729.1) |
| 69 | code param not in graph | `taskboard/views.py:4112` | `_literal_cell` | parameter `pad: bool` not in graph | NT | extra input: keyword-only, default `True` = the graph's padded cut; `False` only drops the padding |
| 70 | code param not in graph | `taskboard/views.py:8461` | `present_entry_glyph` | parameter `ctx: None` not in graph | NT | extra input: keyword-only cache `(open roadblocks, stage names)`; `None` computes the same (`_entry_ctx`, views.py:8454); added at E4 impl `cbc270b`, not E5 |
| 71 | code param not in graph | `taskboard/views.py:8471` | `present_entry_tail` | parameter `ctx: None` not in graph | NT | extra input: keyword-only cache `(open roadblocks, stage names)`; `None` computes the same (`_entry_ctx`, views.py:8454); added at E4 impl `cbc270b`, not E5 |
| 72 | code param not in graph | `taskboard/views.py:8499` | `present_entry_row` | parameter `ctx: None` not in graph | NT | extra input: keyword-only cache `(open roadblocks, stage names)`; `None` computes the same (`_entry_ctx`, views.py:8454); added at E4 impl `cbc270b`, not E5 |
| 73 | input type | `taskboard/modals.py:1824` | `ProjectModal.on_option_list_option_highlighted` | `event`: graph `object` vs code `OptionList.OptionHighlighted` | NT | graph writes a Textual event as `object`; code names its class |
| 74 | input type | `taskboard/modals.py:1834` | `ProjectModal.on_input_changed` | `event`: graph `object` vs code `Input.Changed` | NT | graph writes a Textual event as `object`; code names its class |
| 75 | input type | `taskboard/modals.py:517` | `DatePickerMixin.on_input_changed` | `event`: graph `object` vs code `Input.Changed` | PS | base `5f49908` already `event: Input.Changed` |
| 76 | input type | `taskboard/modals.py:1849` | `ProjectModal.on_select_changed` | `event`: graph `object` vs code `Select.Changed` | NT | graph writes a Textual event as `object`; code names its class |
| 77 | input type | `taskboard/views.py:5038` | `stage_gantt` | `today`: graph `date` vs code `date \| None` | NT | code widens to `date \| None`; `None` → `date.today()` (views.py:5050); `render_view` passes TODAY |
| 78 | input type | `taskboard/views.py:4178` | `_stage_scope` | `today`: graph `date` vs code `date \| None` | NT | code widens to `date \| None`; `None` → `date.today()` (views.py:4186); both callers pass TODAY |
| 79 | input type | `taskboard/views.py:4250` | `_stage_cells` | `today`: graph `date` vs code `date \| None` | NT | code widens to `date \| None`; the body never reads it: the TODAY gap uses the axis's own today cell `ax.tc` (views.py:4281-4282), the axis being built on TODAY; the one caller (views.py:4465) passes TODAY |
| 80 | input type | `taskboard/app.py:3004` | `TaskboardApp.__init__` | `board_path`: graph `Optional[str]` vs code `str \| Path \| None` | PS | base `5f49908` already `board_path: str \| Path \| None` |
| 81 | input type | `taskboard/app.py:4386` | `TaskboardApp._stage_sel_reset` | `rows`: graph `dict` vs code `dict \| None` | NT | `None` reads the stored `self._stage_rows` (app.py:4394); with a dict the graph's behaviour |
| 82 | param unannotated | `taskboard/models.py:1174` | `normalise_stage_id` | `value` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 83 | param unannotated | `taskboard/models.py:1195` | `normalise_stage_name` | `value` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 84 | param unannotated | `taskboard/models.py:1205` | `normalise_stage_date` | `value` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 85 | param unannotated | `taskboard/models.py:1215` | `normalise_stage_entry` | `entry` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 86 | param unannotated | `taskboard/models.py:1239` | `normalise_stages` | `value` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 87 | param unannotated | `taskboard/models.py:1259` | `project_stages` | `project` has no annotation (graph: `Optional[Project]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 88 | param unannotated | `taskboard/models.py:1279` | `task_stage` | `project` has no annotation (graph: `Optional[Project]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 89 | param unannotated | `taskboard/models.py:1279` | `task_stage` | `task` has no annotation (graph: `Optional[object]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 90 | param unannotated | `taskboard/models.py:1304` | `apply_project_stages` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 91 | param unannotated | `taskboard/models.py:1304` | `apply_project_stages` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 92 | param unannotated | `taskboard/models.py:1304` | `apply_project_stages` | `stages` has no annotation (graph: `list`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 93 | param unannotated | `taskboard/models.py:1529` | `Board._to_dict` | `item` has no annotation (graph: `object`) | PS | `Board._to_dict` on base `5f49908` already has `item` unannotated |
| 94 | param unannotated | `taskboard/views.py:7701` | `render_kanban` | `board` has no annotation (graph: `Board`) | PS | `render_kanban` on base `5f49908` already has `board` unannotated |
| 95 | param unannotated | `taskboard/views.py:7701` | `render_kanban` | `show_archived` has no annotation (graph: `bool`) | PS | `render_kanban` on base `5f49908` already has `show_archived` unannotated |
| 96 | param unannotated | `taskboard/views.py:7701` | `render_kanban` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | `render_kanban` on base `5f49908` already has `selected_id` unannotated |
| 97 | param unannotated | `taskboard/people.py:223` | `Directory._commit` | `change` has no annotation (graph: `callable`) | PS | `Directory._commit` on base `5f49908` already has `change` unannotated |
| 98 | param unannotated | `taskboard/entries.py:129` | `project_entries` | `project` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 99 | param unannotated | `taskboard/entries.py:168` | `open_roadblocks` | `project` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 100 | param unannotated | `taskboard/entries.py:198` | `stage_blocked` | `project` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 101 | param unannotated | `taskboard/entries.py:198` | `stage_blocked` | `stage_id` has no annotation (graph: `Optional[str]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 102 | param unannotated | `taskboard/entries.py:260` | `parse_entry` | `people` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 103 | param unannotated | `taskboard/entries.py:341` | `current_stage` | `project` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 104 | param unannotated | `taskboard/entries.py:363` | `entry_target` | `board` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 105 | param unannotated | `taskboard/entries.py:363` | `entry_target` | `selection` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 106 | param unannotated | `taskboard/strip.py:369` | `echo_entry` | `board` has no annotation (graph: `object`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 107 | param unannotated | `taskboard/strip.py:369` | `echo_entry` | `selection` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 108 | param unannotated | `taskboard/strip.py:624` | `WhenStrip.__init__` | `app` has no annotation (graph: `object`) | PS | `WhenStrip.__init__` on base `5f49908` already has `app` unannotated |
| 109 | param unannotated | `taskboard/strip.py:624` | `WhenStrip.__init__` | `task` has no annotation (graph: `object`) | PS | `WhenStrip.__init__` on base `5f49908` already has `task` unannotated |
| 110 | param unannotated | `taskboard/strip.py:738` | `WhenStrip.on_resize` | `event` has no annotation (graph: `object`) | PS | `WhenStrip.on_resize` on base `5f49908` already has `event` unannotated |
| 111 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `board` has no annotation (graph: `Board`) | PS | `render_gantt` on base `5f49908` already has `board` unannotated |
| 112 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `show_archived` has no annotation (graph: `bool`) | PS | `render_gantt` on base `5f49908` already has `show_archived` unannotated |
| 113 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | `render_gantt` on base `5f49908` already has `selected_id` unannotated |
| 114 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `today` has no annotation (graph: `Optional[date]`) | PS | `render_gantt` on base `5f49908` already has `today` unannotated |
| 115 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `width` has no annotation (graph: `int`) | PS | `render_gantt` on base `5f49908` already has `width` unannotated |
| 116 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `height` has no annotation (graph: `int`) | PS | `render_gantt` on base `5f49908` already has `height` unannotated |
| 117 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `line_map` has no annotation (graph: `Optional[dict]`) | PS | `render_gantt` on base `5f49908` already has `line_map` unannotated |
| 118 | param unannotated | `taskboard/views.py:3738` | `render_gantt` | `tick` has no annotation (graph: `int`) | PS | `render_gantt` on base `5f49908` already has `tick` unannotated |
| 119 | param unannotated | `taskboard/views.py:10032` | `render_view` | `mode` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `mode` unannotated |
| 120 | param unannotated | `taskboard/views.py:10032` | `render_view` | `board` has no annotation (graph: `Board`) | PS | `render_view` on base `5f49908` already has `board` unannotated |
| 121 | param unannotated | `taskboard/views.py:10032` | `render_view` | `show_archived` has no annotation (graph: `bool`) | PS | `render_view` on base `5f49908` already has `show_archived` unannotated |
| 122 | param unannotated | `taskboard/views.py:10032` | `render_view` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | `render_view` on base `5f49908` already has `selected_id` unannotated |
| 123 | param unannotated | `taskboard/views.py:10032` | `render_view` | `today` has no annotation (graph: `Optional[date]`) | PS | `render_view` on base `5f49908` already has `today` unannotated |
| 124 | param unannotated | `taskboard/views.py:10032` | `render_view` | `width` has no annotation (graph: `int`) | PS | `render_view` on base `5f49908` already has `width` unannotated |
| 125 | param unannotated | `taskboard/views.py:10032` | `render_view` | `height` has no annotation (graph: `int`) | PS | `render_view` on base `5f49908` already has `height` unannotated |
| 126 | param unannotated | `taskboard/views.py:10032` | `render_view` | `line_map` has no annotation (graph: `Optional[dict]`) | PS | `render_view` on base `5f49908` already has `line_map` unannotated |
| 127 | param unannotated | `taskboard/views.py:10032` | `render_view` | `presentation` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `presentation` unannotated |
| 128 | param unannotated | `taskboard/views.py:10032` | `render_view` | `tick` has no annotation (graph: `int`) | PS | `render_view` on base `5f49908` already has `tick` unannotated |
| 129 | param unannotated | `taskboard/views.py:10032` | `render_view` | `kanban_sort` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `kanban_sort` unannotated |
| 130 | param unannotated | `taskboard/views.py:10032` | `render_view` | `kanban_group` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `kanban_group` unannotated |
| 131 | param unannotated | `taskboard/views.py:10032` | `render_view` | `kanban_collapsed` has no annotation (graph: `bool`) | PS | `render_view` on base `5f49908` already has `kanban_collapsed` unannotated |
| 132 | param unannotated | `taskboard/views.py:10032` | `render_view` | `kanban_focus` has no annotation (graph: `Optional[str]`) | PS | `render_view` on base `5f49908` already has `kanban_focus` unannotated |
| 133 | param unannotated | `taskboard/views.py:10032` | `render_view` | `gantt_focus` has no annotation (graph: `Optional[str]`) | PS | `render_view` on base `5f49908` already has `gantt_focus` unannotated |
| 134 | param unannotated | `taskboard/views.py:10032` | `render_view` | `gantt_previous` has no annotation (graph: `Optional[str]`) | PS | `render_view` on base `5f49908` already has `gantt_previous` unannotated |
| 135 | param unannotated | `taskboard/views.py:10032` | `render_view` | `lanes_presentation` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `lanes_presentation` unannotated |
| 136 | param unannotated | `taskboard/views.py:10032` | `render_view` | `focus_presentation` has no annotation (graph: `str`) | PS | `render_view` on base `5f49908` already has `focus_presentation` unannotated |
| 137 | param unannotated | `taskboard/views.py:5038` | `stage_gantt` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 138 | param unannotated | `taskboard/views.py:5038` | `stage_gantt` | `sel` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 139 | param unannotated | `taskboard/views.py:4178` | `_stage_scope` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 140 | param unannotated | `taskboard/views.py:4178` | `_stage_scope` | `focus` has no annotation (graph: `Optional[str]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 141 | param unannotated | `taskboard/views.py:4379` | `_stage_gantt_rows` | `sel` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 142 | param unannotated | `taskboard/views.py:4250` | `_stage_cells` | `stage` has no annotation (graph: `Stage`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 143 | param unannotated | `taskboard/views.py:4215` | `_stage_state` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 144 | param unannotated | `taskboard/views.py:4215` | `_stage_state` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 145 | param unannotated | `taskboard/views.py:4215` | `_stage_state` | `stage` has no annotation (graph: `Stage`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 146 | param unannotated | `taskboard/views.py:4235` | `_stage_chip` | `stage` has no annotation (graph: `Stage`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 147 | param unannotated | `taskboard/views.py:4556` | `_log_rows` | `sel` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 148 | param unannotated | `taskboard/views.py:4512` | `_log_block_marks` | `cells` has no annotation (graph: `list[tuple(str, str)]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 149 | param unannotated | `taskboard/views.py:4512` | `_log_block_marks` | `roadblock` has no annotation (graph: `Roadblock`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 150 | param unannotated | `taskboard/views.py:4502` | `_log_point_marks` | `cells` has no annotation (graph: `list[tuple(str, str)]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 151 | param unannotated | `taskboard/views.py:4502` | `_log_point_marks` | `entry` has no annotation (graph: `Entry`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 152 | param unannotated | `taskboard/views.py:4740` | `_roadblock_rows` | `sel` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 153 | param unannotated | `taskboard/views.py:4810` | `_thread_lines` | `sel` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 154 | param unannotated | `taskboard/views.py:4150` | `_is_finished` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 155 | param unannotated | `taskboard/views.py:4150` | `_is_finished` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 156 | param unannotated | `taskboard/views.py:4170` | `_goal_of` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 157 | param unannotated | `taskboard/views.py:4170` | `_goal_of` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 158 | param unannotated | `taskboard/views.py:4880` | `_retro_facts` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 159 | param unannotated | `taskboard/views.py:4880` | `_retro_facts` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 160 | param unannotated | `taskboard/views.py:4912` | `_retro_rows` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 161 | param unannotated | `taskboard/views.py:4112` | `_literal_cell` | `text` has no annotation (graph: `str`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 162 | param unannotated | `taskboard/app.py:1019` | `read_board_quiet` | `path` has no annotation (graph: `Path`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 163 | param unannotated | `taskboard/app.py:1057` | `notice_lanes` | `app` has no annotation (graph: `TaskboardApp`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 164 | param unannotated | `taskboard/app.py:1077` | `followup_notice_lines` | `lanes` has no annotation (graph: `list[tuple[str, str, Optional[Board], str]]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 165 | param unannotated | `taskboard/views.py:8461` | `present_entry_glyph` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 166 | param unannotated | `taskboard/views.py:8461` | `present_entry_glyph` | `entry` has no annotation (graph: `Entry`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 167 | param unannotated | `taskboard/views.py:8471` | `present_entry_tail` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 168 | param unannotated | `taskboard/views.py:8471` | `present_entry_tail` | `entry` has no annotation (graph: `Entry`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 169 | param unannotated | `taskboard/views.py:8499` | `present_entry_row` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 170 | param unannotated | `taskboard/views.py:8499` | `present_entry_row` | `entry` has no annotation (graph: `Entry`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 171 | param unannotated | `taskboard/views.py:8551` | `present_entries_block` | `project_ids` has no annotation (graph: `tuple[str, ...]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 172 | param unannotated | `taskboard/views.py:8587` | `present_entries_data` | `project_ids` has no annotation (graph: `tuple[str, ...]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper style), the runtime type is the graph's |
| 173 | param unannotated | `taskboard/views.py:9496` | `_all_layout` | `plan` has no annotation (graph: `list`) | PS | `_all_layout` on base `5f49908` already has `plan` unannotated |
| 174 | param unannotated | `taskboard/views.py:9496` | `_all_layout` | `folded` has no annotation (graph: `frozenset`) | PS | `_all_layout` on base `5f49908` already has `folded` unannotated |
| 175 | param unannotated | `taskboard/views.py:9565` | `_all_timeline` | `cur` has no annotation (graph: `Optional[tuple]`) | PS | `_all_timeline` on base `5f49908` already has `cur` unannotated |
| 176 | param unannotated | `taskboard/views.py:9565` | `_all_timeline` | `folded` has no annotation (graph: `frozenset`) | PS | `_all_timeline` on base `5f49908` already has `folded` unannotated |
| 177 | param unannotated | `taskboard/views.py:9644` | `render_present_all` | `cursor` has no annotation (graph: `Optional[tuple]`) | PS | `render_present_all` on base `5f49908` already has `cursor` unannotated |
| 178 | param unannotated | `taskboard/views.py:9644` | `render_present_all` | `folded` has no annotation (graph: `frozenset`) | PS | `render_present_all` on base `5f49908` already has `folded` unannotated |
| 179 | default | `taskboard/views.py:4178` | `_stage_scope` | `today`: graph no default vs code default `None` | NT | convenience default; with the argument given the node's behaviour is unchanged |
| 180 | default | `taskboard/views.py:4250` | `_stage_cells` | `today`: graph no default vs code default `None` | NT | convenience default; with the argument given the node's behaviour is unchanged |
| 181 | default | `taskboard/app.py:4386` | `TaskboardApp._stage_sel_reset` | `rows`: graph no default vs code default `None` | NT | convenience default; with the argument given the node's behaviour is unchanged |
| 182 | default | `taskboard/views.py:8551` | `present_entries_block` | `project_suffix`: graph no default vs code default `False` | NT | convenience default; with the argument given the node's behaviour is unchanged |
| 183 | output type | `taskboard/modals.py:1663` | `ProjectModal.__init__` | constructor node: graph `None` vs class `ProjectModal` | NT | constructor-node notation (`__init__` returns None) |
| 184 | output type | `taskboard/views.py:7701` | `render_kanban` | graph `object` vs code `Text` | NT | guard node writes `object frame`; base already returns `Text` |
| 185 | output type | `taskboard/strip.py:624` | `WhenStrip.__init__` | constructor node: graph `None` vs class `WhenStrip` | NT | constructor-node notation (`__init__` returns None) |
| 186 | output type | `taskboard/views.py:4250` | `_stage_cells` | graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | NT | graph `tuple(str, str)` inside `list[...]` is the same type; the normaliser misses the nested form |
| 187 | output type | `taskboard/views.py:4533` | `_log_cells` | graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | NT | graph `tuple(str, str)` inside `list[...]` is the same type; the normaliser misses the nested form |
| 188 | output type | `taskboard/views.py:4880` | `_retro_facts` | graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | NT | graph `tuple(str, str)` inside `list[...]` is the same type; the normaliser misses the nested form |
| 189 | output type | `taskboard/app.py:3004` | `TaskboardApp.__init__` | constructor node: graph `None` vs class `TaskboardApp` | NT | constructor-node notation (`__init__` returns None) |
| 190 | output type | `taskboard/app.py:1019` | `read_board_quiet` | graph `tuple[Optional[Board], str]` vs code `tuple[Board \| None, str]` | NT | `Optional[Board]` = `Board \| None`; the normaliser misses it nested in a tuple |
| 191 | output type | `taskboard/app.py:1057` | `notice_lanes` | graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board \| None, str]]` | NT | `Optional[Board]` = `Board \| None`; the normaliser misses it nested in a tuple |
| 192 | output type | `taskboard/app.py:280` | `PresentScreen.__init__` | constructor node: graph `None` vs class `PresentScreen` | NT | constructor-node notation (`__init__` returns None) |
| 193 | return unannotated | `taskboard/entries.py:341` | `current_stage` | graph `Optional[Stage]`, no return annotation | PS | new; return annotation omitted; returns a `Stage` or `None` (entries.py:348, :353, :356), the graph's shape |
| 194 | return unannotated | `taskboard/entries.py:363` | `entry_target` | graph `tuple(object project, Optional[Stage] stage, Optional[Entry] entry)Optional[]`, no return annotation | PS | new; return annotation omitted; returns `(project, stage, entry)` or `None` (entries.py:378, :402; None at :374-:404), the graph's shape |
| 195 | return unannotated | `taskboard/app.py:6537` | `TaskboardApp._entry_selection` | graph `Optional[tuple]`, no return annotation | PS | new; return annotation omitted; returns a selection tuple or `None` (app.py:6556-6563), the graph's shape |
| 196 | return unannotated | `taskboard/views.py:4170` | `_goal_of` | graph `Optional[Task]`, no return annotation | PS | new; return annotation omitted; returns the milestone `Task` or `None` (views.py:4175), the graph's shape |
| 197 | return unannotated | `taskboard/app.py:4370` | `TaskboardApp._stage_scope` | graph `Optional[StageScope]`, no return annotation | PS | new; return annotation omitted; returns `views._stage_scope(...)` or `None` (app.py:4376-4377), the graph's shape |
| 198 | return unannotated | `taskboard/views.py:9496` | `_all_layout` | graph `tuple[dict, bool, list, dict]`, no return annotation | PS | base `5f49908` had no return annotation either; returns `(open_, gap, stops, rows)` (views.py:9541), the graph's 4-tuple |
| 199 | return unannotated | `taskboard/views.py:9565` | `_all_timeline` | graph `tuple[list, list, Optional[tuple]]`, no return annotation | PS | base `5f49908` had no return annotation either; returns `(lines, stops, cur)` (views.py:9619), the graph's 3-tuple |
| 200 | info | `graphs` | — | 2 replaced by a later graph: `KEYMAP`, `TaskboardApp.__init__` | INFO | G2 `KEYMAP` → G3's; G3 `TaskboardApp.__init__` → G4's. Both earlier promises still hold: E row keymap.py:82; `stage_sel = None`, `_stage_rows = {}` app.py:3061-3062 |

## Behaviour checks beyond the signature diff

The tool compares signatures only. These checks read the `func:` text of the graph nodes
behind the findings, plus the nodes the E5 and second-round fixes touched. None of them is
one of the 200 findings.

### Graph text and code that disagree, and the code is right (not drift)

- **G-1. `_stage_gantt_rows` says "no task in no stage", but R-E3-5 overrides it.**
  - The phrase is at `incG3/graph-proto-G3.cw.md:77`.
  - R-E3-5 / LLR-5721.7, applied to the same graph's `stage_gantt` example TC-6492 (`:38`) and to
    the stage move (`:362`), requires a `no stage` group.
  - The code draws that group at `taskboard/views.py:4471-4480`.
  - This is a stale phrase in the graph text, not drift. Proposed: amend the phrase in the
    graph (R-BE-5).
- **G-2. The `△` mark moved from `_log_point_marks` to `_log_cells`.**
  - The `_log_point_marks` node (`incG3/graph-proto-G3.cw.md:147-152`) also draws the
    resolved-roadblock opening `△`.
  - The code draws `△` in `_log_cells` (`taskboard/views.py:4549`), then calls
    `_log_point_marks` (`:4552`), so a note or task still wins a shared day.
  - The drawn result is the one the graph promises. Not drift.
- **G-3. The nodes that layering replaced still hold.**
  - G2's `KEYMAP` `E` row is at `taskboard/keymap.py:82`.
  - G3's `<` / `>` rows are at `:118-119`.
  - G3's `TaskboardApp.__init__` fields `stage_sel = None` and `_stage_rows = {}` are at
    `taskboard/app.py:3061-3062`.
  - G4's `_followup_noticed = False` is at `:3080`.
  - G4's `PRESENT_KEYS` `e` / `E` row is at `taskboard/keymap.py:288`.

### E5-era deltas: graph text written before a later ruling (not drift)

The E2 graphs are the design record. They predate these rulings. Each delta below is a change
a ruling required, with its test written first. No delta drops a behaviour the requirements
still hold.

| # | Node (graph line) | The graph says | The code does (HEAD) | Ruling |
|---|---|---|---|---|
| E5-a | `entries.parse_entry` (`incG2/graph-proto-G2.cw.md:74`) | the kind is any non-empty prefix of `block`/`bloqueo`, `note`/`nota`, … `resolve` | only the exact words `b`/`bloqueo`/`roadblock`, `n`/`nota`/`note`, `t`/`tarea`/`task`, `r`/`resuelto`/`resolved` (`taskboard/entries.py:39-44`, `_kind_of` `:225-232`) | R-E5-4, HLR-5714 / LLR-5714.1 amended |
| E5-b | `TaskboardApp._commit_entry` (`incG2/graph-proto-G2.cw.md:245`) | a non-list value, or a list over 1,000 items, is replaced by `[entry]` | a list is only appended to (`taskboard/app.py:6628-6629`); a list at or over the cap is refused by the echo (`taskboard/strip.py:361-366`); a non-list is replaced and kept for undo as `prior` (`app.py:6630-6633`) | R-E5-3, LLR-5717.6/.7 amended |
| E5-c | `TaskboardApp.action_undo` (`incG2/graph-proto-G2.cw.md:269`) | it deletes the `entries` key when the list becomes empty | it restores the exact prior value: a replaced non-list comes back, a stored `[]` stays, and a key the commit created goes (`taskboard/app.py:5481-5490`) | R-E5-3, LLR-5719.3 amended |
| E5-d | `read_board_quiet` (`incG4/graph-proto-G4.cw.md:33`) | one `Path.read_text` | `stat` first; a path that is not a regular file reads as `file unreadable` and is never opened (`taskboard/app.py:1031-1037`) | R-E5-7, new LLR-5733.6 |
| E5-e | `views.present_entries_block` / `views.present_entries_data` (`incG4/graph-proto-G4.cw.md:210`, `:225`) | they read every entry of `project_entries(project)` | they drop the entries of a task the presentation hides (`_present_hidden_task_ids` `taskboard/views.py:8522`, `_entries_in_order` `:8542`, used at `:8567` and `:8602`) | second round F-4, LLR-4502.1 as amended |
| E5-f | `PresentScreen.action_export` (`incG4/graph-proto-G4.cw.md:151`) | `present_entries_data` runs over the proxy lanes | it runs over the presented board, `present_entries_data(self._board, ids, today)` (`taskboard/app.py:751`), because the proxy has already dropped the hidden tasks | second round F-4 |
| E5-g | `report_deck.render` (`incG4/graph-proto-G4.cw.md:300`) | cover and overview unchanged | project names are flattened before rendering (`taskboard/report_deck.py:528`), so `H`'s deck and `x`'s keep identical bytes | second round F-3, LLR-5738.3 |
| E5-h | `ProjectModal._show_stage` (`incG1/graph-proto-G1.cw.md:208`) | writes the highlighted draft into the four fields | the same, and with no draft the fields are disabled and show the hint (`taskboard/modals.py:1817`, `:1820`) | R-E5-2, new LLR-5708.5 |
| E5-i | `_stage_axis` (`incG3/graph-proto-G3.cw.md:63-67`) | fits the window to the stored days | the same, with every day clamped to the representable range first (`taskboard/views.py:4342-4343`) | R-E5-5, LLR-5729.4 amended |

E5-b to E5-i add a guard or narrow an input. E5-a and E5-e withdraw a behaviour the graph
described, and the amended requirement withdrew it first. No delta is a behaviour the
requirements still promise and the code fails to do.

## Proposed rulings

- **R-BE-1 — Not a function (6), accepted.**
  - The six nodes:
    - `Stage` (models.py:1163), `Project` (:1080) and `Task` (:1320) are dataclasses;
    - `Person` (people.py:50) is a dataclass;
    - `ProjectModal.BINDINGS` (modals.py:1639) is a class attribute;
    - `KEYMAP` (keymap.py:55) is a module constant.
  - The marker marks functions only. This is the same tool limit as batches 5 and 6.
  - Every one exists in the module the graph names, with the fields or rows the node adds:
    - `Stage.closed`;
    - `Project.stages` and `Task.stage`, each appended last;
    - `Person.email`;
    - the `alt+n` / `alt+x` bindings;
    - the `E`, `<` and `>` rows.
- **R-BE-2 — Container name (2), accepted.**
  - **`TaskboardApp.PeopleDirectory._saved`.** The graph nests the screen in the app. In the
    code `PeopleDirectory` is a top-level `Screen` in app.py (`:1318`), and its
    `def _saved(self, handle)` is at app.py:1422. The behaviour is the node's: `*fields` go to
    `Directory.add` / `edit`, `(OSError, ValueError)` gives `The directory was not saved: …`,
    then re-order and repaint.
  - **`keymap.PRESENT_KEYS`.** The graph prefixes the module as if it were a container. The code
    is the module constant `PRESENT_KEYS` (keymap.py:273), which is also not a function. The
    `e` / `E` row is at keymap.py:288.
  - Proposed: a graph spelling fix only (`PeopleDirectory._saved`, `PRESENT_KEYS`). Nothing
    changes in the product.
- **R-BE-3 — Pre-existing signature (117), accepted.**
  - **55 are already so on base `5f49908`:**
    - `render_kanban`'s 12 (the G1 guard node lists only 3 of its 12 parameters; the other 9
      and the 3 unannotated are shipped);
    - `render_gantt` 8;
    - `render_view` 18;
    - `Board._to_dict`, `Directory._commit`, `WhenStrip.__init__` (`app`, `task`, `**kwargs`),
      `WhenStrip.on_resize`, `ProjectModal.__init__ tags_in_use`;
    - `DatePickerMixin.on_input_changed event: Input.Changed`;
    - `TaskboardApp.__init__ board_path: str | Path | None` (G4's node, layered over G3's
      `str|Path?`, wrote `str?`);
    - `_all_layout`, `_all_timeline`, `render_present_all` (`plan`, `folded`, `cur`, `cursor`,
      and two return annotations).
  - **62 are new helpers that omit the annotation.** This is the repo's partial-annotation
    helper convention (models / entries / strip / views / app), the same as batches 5 and 6.
    The declared types are the runtime types.
  - The five unannotated returns that are new were read and match the graph's shape:
    - `current_stage` (entries.py:348/353/356);
    - `entry_target` (entries.py:378/402);
    - `_entry_selection` (app.py:6556-6563);
    - `_goal_of` (views.py:4175);
    - `TaskboardApp._stage_scope` (app.py:4376-4377).
  - The two base returns also match: `_all_layout` returns the 4-tuple (views.py:9541) and
    `_all_timeline` the 3-tuple (:9619).
- **R-BE-4 — Notation (74), accepted.**
  - **36 renames, both sides counted.** In the G3 lower-half helpers:
    - `active`→`projs`, now the `_StageProj` list built from `scope.active`;
    - `axis`→`ax`;
    - `width`→`w`;
    - `scope`/`project`→`sp`;
    - `roadblock`→`rb`;
    - `entries`→`items`.
  - **16 extra plumbing inputs, each carrying data the node already says it reads:**
    - `board` and `tids` (`_stage_gantt_rows`: the task lookup and `stage_gantt`'s `line_map`
      rows);
    - `geo` ×2 (the shipped ground);
    - `opens` (`_stage_state`, the same answer as `entries.stage_blocked`, views.py:4221-4222);
    - `follows`;
    - `people` ×3 (the owner and stakeholder display);
    - `today` (`_log_rows`, for the open lanes);
    - `sp` (`_log_cells`, resolutions and follow-ups);
    - `sel` (`_retro_rows`, the reverse on the selected row, LLR-5729.1);
    - `pad` (keyword-only; its default is the graph's padded cut);
    - `ctx` ×3 (`present_entry_*`: a keyword-only cache; `None` computes the same
      `_entry_ctx`, views.py:8454). `ctx` came with E4's implementation `cbc270b`, not with E5.
  - **`_show_stage`'s `index`** is the modal's state `self._stage_index` (modals.py:1804).
  - **Textual events:** the graph writes `object`, the code names the event class (3).
  - **`today: date | None`** in `stage_gantt` (`None`→`date.today()`, views.py:5050) and in
    `_stage_scope` (views.py:4186). In `_stage_cells` the body never reads `today`: the gap uses
    the axis's `ax.tc`. Every caller passes TODAY.
  - **`_stage_sel_reset(rows=None)`** reads `self._stage_rows` (app.py:4394).
  - **4 convenience defaults.**
  - **4 constructor nodes.**
  - **`render_kanban` `object` vs `Text`.**
  - **5 type spellings the normaliser misses when nested:** `list[tuple(str, str)]` ×3 and
    `Optional[Board]` inside a tuple ×2.
- **R-BE-5 — Layered info (1), accepted, plus a graph-text amendment.**
  - Both replaced nodes' earlier promises still hold (G-3).
  - Proposed: amend the stale "no task in no stage" phrase of `_stage_gantt_rows`
    (`incG3/graph-proto-G3.cw.md:77`) to R-E3-5's `no stage` group (G-1). This is a record fix
    with no product change.
- **R-BE-6 — E5-era change (0 findings; 9 behaviour deltas E5-a…E5-i), accepted. Not drift.**
  - The E2 graphs predate R-E5-2/3/4/5/7 and the second round's F-3/F-4.
  - Each delta implements an amended or new requirement, with a RED-first test
    (`evidence/e5-fixes.md`, `evidence/e5-mutfixes.md`).
  - Proposed: keep the code. Leave the graphs as the E2 record, with this table as the pointer.
    The alternative is to amend the nine node texts, if the conductor wants the graphs kept
    current.
- **REAL DRIFT — none.** No finding, and no node checked, shows a behaviour a graph promised
  that the code does not do. The exceptions are the behaviours a later ruling withdrew
  (R-BE-6) and the stale phrase R-E3-5 overrides (R-BE-5).

Drift count: **0**.

## Conductor rulings (Opus 5.5)

- **R-BE-1 to R-BE-6 are accepted as proposed.**
- **0 real drift.** The 200 findings are notation, signatures and names that predate the batch,
  unannotated new helpers (the module convention), container names, and one layered note.
- **The nine places where the graph text predates an E5 or second-round ruling are not drift.**
  Each one implements an amended or new requirement:
  - E5 rulings R-E5-2/3/4/5/7;
  - second-round mutant fixes F-3 and F-4.
- **The stale phrase in `_stage_gantt_rows` (the `no stage` group, R-E3-5) and the two container
  names are record fixes only.** The graphs are the E2 design record; the code and the requirements
  are the truth.
