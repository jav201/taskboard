# Batch-end E2 extraction — batch 2026-12-18-batch-01 (batch 8: the notice tray and the Plan)

This ran on a throwaway clone (`git clone -q`) of worktree `/home/javierg/github/taskboard-wt/b8`
at `5ed8b40` (branch `feat/ux-a-batch8-plan`), under `/tmp/b8-e2-UkEk/clone`. Nothing ran against
the real home: every process importing `taskboard` had `HOME=$(mktemp -d)`. No network, no
clipboard, no pytest. No git command changed state in the worktree; the marks were written into
the clone only. The only writes to the worktree are this file and `batch-end-e2-diff-report.md`
beside it.

**Result: 0 real drift.** 122 findings: 64 pre-existing or omitted annotations, 36 notation,
10 not a function, 9 info, 2 nodes removed by design, 1 E4-era ruled change. The graphs also
carry 9 places where their text predates an E4 or E5 ruling. Each one maps to an amended or new
requirement and a test. Eight record fixes are proposed below (graph text only).

The eight graphs were layered **all baselines first, then the four prototypes**, in increment
order:
1. `incP0/graph-baseline-P0.cw.md`
2. `incP1/graph-baseline-P1.cw.md`
3. `incP2/graph-baseline-P2.cw.md`
4. `incP3/graph-baseline-P3.cw.md`
5. `incP0/graph-P0.cw.md`
6. `incP1/graph-P1.cw.md`
7. `incP2/graph-P2.cw.md`
8. `incP3/graph-P3.cw.md`

**Why this order.** `--layered` means "a node replaces the one of its module and name from an
earlier graph". Every baseline describes the same base, and every prototype lists only its
changed and new nodes. A per-increment order (baseline P0, P0, baseline P1, …) would let a later
baseline put base text back over an earlier prototype's change. One node shows it:
`TaskboardApp.say_outcome`, CHANGED by P0 (`incP0/graph-P0.cw.md:249`), would end as
`graph-baseline-P3.cw.md:59`'s base text.

With the baselines first, every CHANGED node wins over every base node, and a node two
prototypes change (`check_action`, `_tick`) ends as the later increment's, checked in G-2.

The graphs were last edited at:
- `5ad0f21` (E1+E2): `graph-baseline-P0`, `graph-baseline-P1`;
- `ca0485d` (E3 P0 corrections): `graph-P0`;
- `9cf0f6c` (E3 P1 corrections): `graph-P1`;
- `aacf30d` (E3 P2+P3 corrections, the split): `graph-baseline-P2`, `graph-baseline-P3`,
  `graph-P3`;
- `54b9d6b` (E4 P2+P3 integration: the `Phase 2 ~` cue and the dropped `your`): `graph-P2`.

No graph was edited at E5 (`165ed3e`).

The batch's code base is `36253c4`: `taskboard/` is byte-identical from `5b329ce` (the branch's
start) through `9cf0f6c` to `36253c4` (the `main` merge before E4). "Pre-existing" below means
present on that base. `taskboard/` at HEAD `5ed8b40` equals E5's `165ed3e`.

## Commands

```
BASE=$(mktemp -d /tmp/b8-e2-XXXX)            # /tmp/b8-e2-UkEk
git clone -q /home/javierg/github/taskboard-wt/b8 "$BASE/clone"
cd "$BASE/clone"
G=/home/javierg/github/taskboard-wt/b8/.dev-flow/2026-12-18-batch-01
GRAPHS="--graph $G/incP0/graph-baseline-P0.cw.md --graph $G/incP1/graph-baseline-P1.cw.md \
  --graph $G/incP2/graph-baseline-P2.cw.md --graph $G/incP3/graph-baseline-P3.cw.md \
  --graph $G/incP0/graph-P0.cw.md --graph $G/incP1/graph-P1.cw.md \
  --graph $G/incP2/graph-P2.cw.md --graph $G/incP3/graph-P3.cw.md"

HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_marks.py --repo . --layered $GRAPHS

mkdir -p "$BASE/out"
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_extract.py --repo . --layered $GRAPHS \
  --path taskboard --out "$BASE/out"
```

(The commands were run with the eight `--graph` arguments written out in this order.)

- **Both tools ran unmodified.**
- **`codewire_marks.py --layered`** wrote 137 marks into 11 files of the clone. It reported 12
  nodes with no def and 15 nodes replaced by a later graph:
  ```
  137 marks written, 12 nodes without code, 15 nodes replaced by a later graph: TaskboardApp.check_action, TaskboardApp._tick, read_board_quiet, TaskboardApp._board_wide_refusal, TaskboardApp._outcome, TaskboardApp.say_outcome, TaskboardApp.__init__, TaskboardApp._notify_followups, TaskboardApp.action_cursor, TaskboardApp.action_details, TaskboardApp.switch_board, Stage, _stage_cells, TaskboardApp.action_undo, TaskboardApp.action_quit
  ```
- **`codewire_extract.py` summary line:**

  `marks=137 graph_nodes=149 calls=329 findings=122 parse_failures=0`

  The 122 findings are 113 drift-kind and 9 info. The report also counts 1,086 ambiguous call
  resolutions; those are name matches and are not findings.

The tool's full list is `batch-end-e2-diff-report.md`, copied byte for byte from
`$BASE/out/diff-report.md` (checked with `cmp`).

**How the classes were assigned.** A script (`/tmp/b8-e2-UkEk/tools/classify.py`, outside the
worktree) mapped each finding's `where` line to its `# node:` mark. It then read the def's
signature with `ast` on four trees:
- base `36253c4`;
- the P0+P1 integration `2f76bed`;
- the P2+P3 integration after the mutfix merge, `36e0ba4`;
- E5 `165ed3e` (= HEAD's `taskboard/`).

**No flagged signature changed at E5.** The one flagged def whose signature changed in the batch
is `_stage_cells`: P2's E4 implementation added `fill` (the node `incP2/graph-P2.cw.md:368` lists
it). The flagged parts of that def (`stage` unannotated, the output spelling) are as on base.

The class rule:
- **PS:** the flagged part is unchanged since base, or the def is new and the finding is only an
  omitted annotation (the repo's partial-annotation convention).
- **NT:** a new or changed def whose graph spelling, name or input list differs from the code with
  the same meaning.

## Counts

| Class | Code | Findings | Sub-kinds |
|---|---|---|---|
| Removed by design | RM | 2 | `toast_content_width`, `followup_notice_lines`: baseline nodes P0's graph removes (`incP0/graph-P0.cw.md:7-9`); the layering cannot express a removal |
| Not a function | NF | 10 | 8 dataclasses (`Stage`, `Calendar`, `Step`, `PlanText`, `Finished`, `Size`, `Row`, `Schedule`), 1 class (`ConfirmModal`), 1 module constant (`KEYMAP`) |
| Pre-existing signature | PS | 64 | 41 already so on base `36253c4`; 23 new defs with annotations omitted (the repo's partial-annotation convention) |
| Notation | NT | 36 | 7 renames (both sides counted); 2 callable spelling (both sides); 10 extra plumbing inputs; 6 input types; 4 convenience defaults; 7 output spellings and constructor nodes |
| Info | INFO | 9 | 1 layered (15 nodes replaced), 8 loose matches |
| E4/E5-era change | E4/5 | 1 | `stage_cells(closed=)`: addendum A5, R-E4-B8-16 |
| REAL DRIFT | DRIFT | **0** | — |

Count check: 2 + 10 + 64 + 36 + 9 + 1 + 0 = 122.

## Finding classifications (all 122)

Legend:
- `RM`: removed by design;
- `NF`: not a function;
- `PS`: pre-existing signature (base, or an annotation omitted on a new def);
- `NT`: notation;
- `INFO`: info;
- `E4/5`: E4/E5-era change;
- `DRIFT`: real drift.

The `#` follows the tool's report order, grouped by kind. `Where` is the tool's: the line of the
`# node:` mark in the marked clone, one line above the def. Line numbers in the Detail column
and below are HEAD `5ed8b40` without marks.

| # | Kind | Where | Node | Finding | Class | Detail |
|---|---|---|---|---|---|---|
| 1 | node without mark | `taskboard/app.py` | `toast_content_width` | `toast_content_width` | RM | removed by P0 by design: `incP0/graph-P0.cw.md:7-9` lists it under "Removed from the baseline (no node here, no code after)" (incG4's box; LLR-5807.2, superseded LLR-5732.1/.2, LLR-5733.4/.5); defined in app.py on base `36253c4`, absent from HEAD `taskboard/` |
| 2 | node without mark | `taskboard/app.py` | `followup_notice_lines` | `followup_notice_lines` | RM | removed by P0 by design: `incP0/graph-P0.cw.md:7-9` lists it under "Removed from the baseline (no node here, no code after)" (incG4's box; LLR-5807.2, superseded LLR-5732.1/.2, LLR-5733.4/.5); defined in app.py on base `36253c4`, absent from HEAD `taskboard/` |
| 3 | node without mark | `taskboard/keymap.py` | `KEYMAP` | `KEYMAP` | NF | module tuple constant (keymap.py:55); P0's `y` row :219, P2's `p` → `plan` :180, P3's `Q` → `add_project` :181 |
| 4 | node without mark | `taskboard/models.py` | `Stage` | `Stage` | NF | `@dataclass(frozen=True)` (models.py:1162); P1's `solo: bool = False` appended after `closed` (:1172) |
| 5 | node without mark | `taskboard/dates.py` | `Calendar` | `Calendar` | NF | `@dataclass(frozen=True)` (dates.py:137), unchanged since base; a baseline node P1 reads |
| 6 | node without mark | `taskboard/modals.py` | `ConfirmModal` | `ConfirmModal` | NF | class `ConfirmModal(ButtonKeysMixin, ModalScreen[bool])` (modals.py:3116); its `__init__(message, confirm="Delete", …)` unchanged since base; P3's quit question pushes it |
| 7 | node without mark | `taskboard/plan.py` | `Step` | `Step` | NF | `@dataclass(frozen=True)` (plan.py:70); `task_lines` (:79, I-P1-1) |
| 8 | node without mark | `taskboard/plan.py` | `PlanText` | `PlanText` | NF | `@dataclass(frozen=True)` (plan.py:83); `deadline_line` (:88, I-P1-2) |
| 9 | node without mark | `taskboard/plan.py` | `Finished` | `Finished` | NF | `@dataclass(frozen=True)` (plan.py:265) |
| 10 | node without mark | `taskboard/plan.py` | `Size` | `Size` | NF | `@dataclass(frozen=True)` (plan.py:315) |
| 11 | node without mark | `taskboard/plan.py` | `Row` | `Row` | NF | `@dataclass(frozen=True)` (plan.py:377); `wait` :384 (IP-5), `behind` :385 (I-P1-5) |
| 12 | node without mark | `taskboard/plan.py` | `Schedule` | `Schedule` | NF | `@dataclass(frozen=True)` (plan.py:389) |
| 13 | graph input not in code | `taskboard/app.py:3602` | `TaskboardApp._show_toast` | graph input `Text` not a parameter of `TaskboardApp._show_toast` | NT | callable notation: the graph writes the input as `callable row_for(int room, bool main) -> Text` (`incP0/graph-P0.cw.md:242`), which the parser reads as an input named `Text`; the code's `row_for` (app.py:3591) is that callable, called `row_for(toast_room(…), len(stack) == 1)` (:3607). One input, both sides counted |
| 14 | graph input not in code | `taskboard/plan_view.py:864` | `PlanView.on_resize` | graph input `event` not a parameter of `PlanView.on_resize` | NT | rename `event` → `_event` (the handler does not read it; plan_view.py:839) |
| 15 | graph input not in code | `taskboard/plan_view.py:910` | `PlanView.on_text_area_selection_changed` | graph input `event` not a parameter of `PlanView.on_text_area_selection_changed` | NT | rename `event` → `_event` (the handler does not read it; plan_view.py:883) |
| 16 | graph input not in code | `taskboard/plan_view.py:771` | `PlanArea.watch_scroll_y` | graph input `value` not a parameter of `PlanArea.watch_scroll_y` | NT | graph `float value`; the code takes Textual's two-argument watcher form `(old_value, new_value)` and calls `super().watch_scroll_y` first (plan_view.py:750-751) |
| 17 | code param not in graph | `taskboard/views.py:1986` | `render_swimlanes` | parameter `width: None` not in graph | PS | `render_swimlanes` on base `36253c4` already takes `width`; the P2 node lists only what it changes (the empty-board hint) |
| 18 | code param not in graph | `taskboard/views.py:1986` | `render_swimlanes` | parameter `height: None` not in graph | PS | `render_swimlanes` on base `36253c4` already takes `height`; the P2 node lists only what it changes (the empty-board hint) |
| 19 | code param not in graph | `taskboard/views.py:1986` | `render_swimlanes` | parameter `line_map: None` not in graph | PS | `render_swimlanes` on base `36253c4` already takes `line_map`; the P2 node lists only what it changes (the empty-board hint) |
| 20 | code param not in graph | `taskboard/views.py:1986` | `render_swimlanes` | parameter `tick: None` not in graph | PS | `render_swimlanes` on base `36253c4` already takes `tick`; the P2 node lists only what it changes (the empty-board hint) |
| 21 | code param not in graph | `taskboard/views.py:1986` | `render_swimlanes` | parameter `presentation: None` not in graph | PS | `render_swimlanes` on base `36253c4` already takes `presentation`; the P2 node lists only what it changes (the empty-board hint) |
| 22 | code param not in graph | `taskboard/tray.py:452` | `NoticeLine.show_row` | parameter `screen: None` not in graph | NT | extra input `screen=None` → `self.screen` (tray.py:441-442): `_show_toast` passes the top screen, on which it may have just mounted the line; added at E4 implementation `29d39b4`, not E5 |
| 23 | code param not in graph | `taskboard/app.py:3602` | `TaskboardApp._show_toast` | parameter `row_for: None` not in graph | NT | callable notation: the graph writes the input as `callable row_for(int room, bool main) -> Text` (`incP0/graph-P0.cw.md:242`), which the parser reads as an input named `Text`; the code's `row_for` (app.py:3591) is that callable, called `row_for(toast_room(…), len(stack) == 1)` (:3607). One input, both sides counted |
| 24 | code param not in graph | `taskboard/plan_view.py:864` | `PlanView.on_resize` | parameter `_event: None` not in graph | NT | rename `event` → `_event` (the handler does not read it; plan_view.py:839) |
| 25 | code param not in graph | `taskboard/plan_view.py:910` | `PlanView.on_text_area_selection_changed` | parameter `_event: None` not in graph | NT | rename `event` → `_event` (the handler does not read it; plan_view.py:883) |
| 26 | code param not in graph | `taskboard/plan_view.py:771` | `PlanArea.watch_scroll_y` | parameter `old_value: float` not in graph | NT | graph `float value`; the code takes Textual's two-argument watcher form `(old_value, new_value)` and calls `super().watch_scroll_y` first (plan_view.py:750-751) |
| 27 | code param not in graph | `taskboard/plan_view.py:771` | `PlanArea.watch_scroll_y` | parameter `new_value: float` not in graph | NT | graph `float value`; the code takes Textual's two-argument watcher form `(old_value, new_value)` and calls `super().watch_scroll_y` first (plan_view.py:750-751) |
| 28 | code param not in graph | `taskboard/plan_view.py:318` | `legend_text` | parameter `hue: str` not in graph | NT | extra input `hue` (default `dim`): the planned project's hue for the legend's `┣━┫`/`┣╍┫` keys (LLR-5852.2's budget; plan_view.py:312-330) |
| 29 | code param not in graph | `taskboard/plan_view.py:346` | `ruler_texts` | parameter `width: int` not in graph | NT | extra input `width`: the row width the month and day rows are cut to (plan_view.py:339) |
| 30 | code param not in graph | `taskboard/plan_view.py:366` | `project_row` | parameter `geo: None` not in graph | NT | extra input `geo`: the shipped ground (guides, weekends), computed once per frame by `_paint` (plan_view.py:944); `None` computes the same `(ax.guides(), ax.weekends())` |
| 31 | code param not in graph | `taskboard/plan_view.py:409` | `line_row` | parameter `geo: None` not in graph | NT | extra input `geo`: the shipped ground (guides, weekends), computed once per frame by `_paint` (plan_view.py:944); `None` computes the same `(ax.guides(), ax.weekends())` |
| 32 | code param not in graph | `taskboard/plan_view.py:654` | `slot_rows` | parameter `width: int` not in graph | NT | extra input `width`: the row width (the foot rows' width) |
| 33 | code param not in graph | `taskboard/plan_view.py:654` | `slot_rows` | parameter `geo: None` not in graph | NT | extra input `geo`: the shipped ground (guides, weekends), computed once per frame by `_paint` (plan_view.py:944); `None` computes the same `(ax.guides(), ax.weekends())` |
| 34 | code param not in graph | `taskboard/plan_view.py:671` | `board_rows` | parameter `width: int` not in graph | NT | extra input `width`: the row width (the foot rows' width) |
| 35 | code param not in graph | `taskboard/plan_view.py:671` | `board_rows` | parameter `board_name: str` not in graph | NT | extra input `board_name`: the open board's name for the rule `── THE BOARD IN THOSE WEEKS · <board>'s other projects` (LLR-5844.5) |
| 36 | code param not in graph | `taskboard/plan_view.py:671` | `board_rows` | parameter `geo: None` not in graph | NT | extra input `geo`: the shipped ground (guides, weekends), computed once per frame by `_paint` (plan_view.py:944); `None` computes the same `(ax.guides(), ax.weekends())` |
| 37 | code param not in graph | `taskboard/views.py:4340` | `stage_cells` | parameter `closed: date \| None` not in graph | E4/5 | keyword `closed` (default `None`): the day the `┅` overrun reaches, so the board row of an overdue `active` solo stage reaches TODAY like its slot row (views.py:4329-4336). Addendum A5 (`incP2/e3-corrections.md:107`), accepted by R-E4-B8-16 as LLR-5844.5's implementation; test `test_a5_the_board_row_reaches_today_like_its_slot` (tests/test_plan_view_app.py:1333). The node (`incP2/graph-P2.cw.md:377-381`) predates the ruling |
| 38 | input type | `taskboard/app.py:3003` | `TaskboardApp.__init__` | `board_path`: graph `str\|Optional[Path]` vs code `str \| Path \| None` | PS | `board_path: str \| Path \| None` on base; the graph's `str\|Path?` means the same |
| 39 | input type | `taskboard/views.py:3327` | `_gantt_field` | `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | PS | `_gantt_field`'s `cells: list[tuple[str, str]]` on base; the graph's nested `tuple(str, str)` is not normalised |
| 40 | input type | `taskboard/views.py:746` | `board_chip_text` | `label`: graph `Optional[tuple]` vs code `tuple[str, str] \| None` | PS | `board_chip_text(label: tuple[str, str] \| None)` on base (views.py:745); the graph's bare `tuple?` |
| 41 | input type | `taskboard/tray.py:519` | `TrayPanel.on_click` | `event`: graph `Click` vs code `events.Click` | NT | `events.Click` is the graph's `Click`, module-qualified (tray.py:505) |
| 42 | input type | `taskboard/app.py:3794` | `TaskboardApp.on_resize` | `event`: graph `Resize` vs code `events.Resize` | NT | `events.Resize` is the graph's `Resize`, module-qualified (app.py:3778) |
| 43 | input type | `taskboard/plan.py:295` | `finished_stages` | `boards`: graph `Iterable[tuple[str, str, Board, Calendar]]` vs code `Iterable[tuple[str, str, object, Calendar]]` | NT | plan.py annotates the board slot `object` (it reads only `.projects`; plan.py:290); every caller passes a `Board` (`readable_boards`), as the graph says |
| 44 | input type | `taskboard/plan_view.py:492` | `rule_text` | `title`: graph `list[tuple(str, str)]` vs code `list` | NT | code `list`, looser than the graph's `list[tuple(str, str)]`; the pieces are `(text, "head"\|"tail"\|"name")` (plan_view.py:482-484) |
| 45 | input type | `taskboard/views.py:3361` | `gantt_field_text` | `cells`: graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | NT | nested `tuple(str, str)` spelling, new def (views.py:3356) |
| 46 | input type | `taskboard/app.py:7500` | `TaskboardApp.keep_plan` | `tasks`: graph `list[Task]` vs code `list` | NT | code `list`, looser than the graph's `list[Task]` (app.py:7468); the caller passes P1's `plan_records` tasks |
| 47 | param unannotated | `taskboard/app.py:1031` | `read_board_quiet` | `path` has no annotation (graph: `Path`) | PS | `read_board_quiet` on base `36253c4` already has it unannotated |
| 48 | param unannotated | `taskboard/app.py:1072` | `notice_lanes` | `app` has no annotation (graph: `TaskboardApp`) | PS | `notice_lanes` on base `36253c4` already has it unannotated |
| 49 | param unannotated | `taskboard/models.py:530` | `strip_controls` | `value` has no annotation (graph: `object`) | PS | `strip_controls` on base `36253c4` already has it unannotated |
| 50 | param unannotated | `taskboard/models.py:1216` | `normalise_stage_entry` | `entry` has no annotation (graph: `Optional[object]`) | PS | `normalise_stage_entry` on base `36253c4` already has it unannotated |
| 51 | param unannotated | `taskboard/models.py:1245` | `normalise_stages` | `value` has no annotation (graph: `Optional[object]`) | PS | `normalise_stages` on base `36253c4` already has it unannotated |
| 52 | param unannotated | `taskboard/models.py:1265` | `project_stages` | `project` has no annotation (graph: `Optional[object]`) | PS | `project_stages` on base `36253c4` already has it unannotated |
| 53 | param unannotated | `taskboard/models.py:1309` | `apply_project_stages` | `board` has no annotation (graph: `Board`) | PS | `apply_project_stages` on base `36253c4` already has it unannotated |
| 54 | param unannotated | `taskboard/models.py:1309` | `apply_project_stages` | `project` has no annotation (graph: `Project`) | PS | `apply_project_stages` on base `36253c4` already has it unannotated |
| 55 | param unannotated | `taskboard/models.py:1309` | `apply_project_stages` | `stages` has no annotation (graph: `list`) | PS | `apply_project_stages` on base `36253c4` already has it unannotated |
| 56 | param unannotated | `taskboard/models.py:1547` | `Board._to_dict` | `item` has no annotation (graph: `object`) | PS | `Board._to_dict` on base `36253c4` already has it unannotated |
| 57 | param unannotated | `taskboard/views.py:4304` | `_stage_cells` | `stage` has no annotation (graph: `object`) | PS | `_stage_cells` on base already has `stage` unannotated (P2 added only `fill`, at E4 implementation) |
| 58 | param unannotated | `taskboard/views.py:3483` | `gantt_day_row` | `echo` has no annotation (graph: `object`) | PS | `gantt_day_row` on base `36253c4` already has it unannotated |
| 59 | param unannotated | `taskboard/views.py:4164` | `_plain_line` | `text` has no annotation (graph: `object`) | PS | `_plain_line` on base `36253c4` already has it unannotated |
| 60 | param unannotated | `taskboard/views.py:1986` | `render_swimlanes` | `board` has no annotation (graph: `Board`) | PS | `render_swimlanes` on base `36253c4` already has it unannotated |
| 61 | param unannotated | `taskboard/views.py:1986` | `render_swimlanes` | `show_archived` has no annotation (graph: `bool`) | PS | `render_swimlanes` on base `36253c4` already has it unannotated |
| 62 | param unannotated | `taskboard/views.py:1986` | `render_swimlanes` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | `render_swimlanes` on base `36253c4` already has it unannotated |
| 63 | param unannotated | `taskboard/views.py:1986` | `render_swimlanes` | `today` has no annotation (graph: `Optional[date]`) | PS | `render_swimlanes` on base `36253c4` already has it unannotated |
| 64 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `board` has no annotation (graph: `Board`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 65 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `show_archived` has no annotation (graph: `bool`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 66 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `selected_id` has no annotation (graph: `Optional[str]`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 67 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `today` has no annotation (graph: `date`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 68 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `w` has no annotation (graph: `int`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 69 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `height` has no annotation (graph: `int`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 70 | param unannotated | `taskboard/views.py:7552` | `_kanban_matrix` | `line_map` has no annotation (graph: `dict`) | PS | `_kanban_matrix` on base `36253c4` already has it unannotated |
| 71 | param unannotated | `taskboard/tray.py:161` | `live_groups` | `lanes` has no annotation (graph: `list`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 72 | param unannotated | `taskboard/app.py:3783` | `TaskboardApp.run_action` | `action` has no annotation (graph: `str\|ActionParseResult`) | PS | new override of Textual's `App.run_action(action, default_namespace=None, namespaces=None)`, same parameters, annotations omitted (app.py:3768) |
| 73 | param unannotated | `taskboard/app.py:3783` | `TaskboardApp.run_action` | `default_namespace` has no annotation (graph: `Optional[DOMNode]`) | PS | new override of Textual's `App.run_action(action, default_namespace=None, namespaces=None)`, same parameters, annotations omitted (app.py:3768) |
| 74 | param unannotated | `taskboard/app.py:3783` | `TaskboardApp.run_action` | `namespaces` has no annotation (graph: `Optional[Mapping]`) | PS | new override of Textual's `App.run_action(action, default_namespace=None, namespaces=None)`, same parameters, annotations omitted (app.py:3768) |
| 75 | param unannotated | `taskboard/app.py:5586` | `TaskboardApp._cascade_toast` | `plan` has no annotation (graph: `models.Plan`) | PS | `TaskboardApp._cascade_toast` on base `36253c4` already has it unannotated |
| 76 | param unannotated | `taskboard/plan.py:359` | `busy_solo` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 77 | param unannotated | `taskboard/plan.py:422` | `_layout` | `blocks` has no annotation (graph: `Sequence[tuple[date, date, str]]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 78 | param unannotated | `taskboard/plan_view.py:898` | `PlanView.on_text_area_changed` | `event` has no annotation (graph: `TextArea.Changed`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 79 | param unannotated | `taskboard/plan_view.py:758` | `PlanArea._on_paste` | `event` has no annotation (graph: `Paste`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 80 | param unannotated | `taskboard/plan_view.py:251` | `plan_axis` | `slots` has no annotation (graph: `list`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 81 | param unannotated | `taskboard/plan_view.py:281` | `header_text` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 82 | param unannotated | `taskboard/plan_view.py:281` | `header_text` | `chip` has no annotation (graph: `Optional[tuple]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 83 | param unannotated | `taskboard/plan_view.py:346` | `ruler_texts` | `ax` has no annotation (graph: `GanttAxis`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 84 | param unannotated | `taskboard/plan_view.py:346` | `ruler_texts` | `fits` has no annotation (graph: `Optional[bool]`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 85 | param unannotated | `taskboard/plan_view.py:366` | `project_row` | `project` has no annotation (graph: `Project`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 86 | param unannotated | `taskboard/plan_view.py:366` | `project_row` | `ax` has no annotation (graph: `GanttAxis`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 87 | param unannotated | `taskboard/plan_view.py:409` | `line_row` | `ax` has no annotation (graph: `GanttAxis`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 88 | param unannotated | `taskboard/plan_view.py:617` | `wait_rows` | `slots` has no annotation (graph: `list`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 89 | param unannotated | `taskboard/plan_view.py:654` | `slot_rows` | `slots` has no annotation (graph: `list`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 90 | param unannotated | `taskboard/plan_view.py:654` | `slot_rows` | `ax` has no annotation (graph: `GanttAxis`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 91 | param unannotated | `taskboard/plan_view.py:671` | `board_rows` | `board` has no annotation (graph: `Board`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 92 | param unannotated | `taskboard/plan_view.py:671` | `board_rows` | `ax` has no annotation (graph: `GanttAxis`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 93 | param unannotated | `taskboard/plan_view.py:169` | `readable_boards` | `app` has no annotation (graph: `TaskboardApp`) | PS | new in this batch; annotation omitted (the repo's partial-annotation helper convention); the runtime type is the graph's |
| 94 | default | `taskboard/views.py:1986` | `render_swimlanes` | `today`: graph no default vs code default `None` | PS | `render_swimlanes(…, today=None)` on base |
| 95 | default | `taskboard/tray.py:114` | `kept_text` | `markup`: graph no default vs code default `True` | NT | convenience default `markup=True`, Textual `notify`'s own default (tray.py:113) |
| 96 | default | `taskboard/plan_view.py:804` | `PlanView.__init__` | `draft`: graph no default vs code default `''` | NT | convenience default `draft=""`: no draft waits (plan_view.py:782) |
| 97 | default | `taskboard/plan_view.py:251` | `plan_axis` | `slots`: graph no default vs code default `None` | NT | convenience default `slots=None` → `reading.slots` (plan_view.py:252) |
| 98 | default | `taskboard/views.py:3361` | `gantt_field_text` | `weekends`: graph no default vs code default `frozenset()` | NT | convenience default `weekends=frozenset()`: no weekend shade (views.py:3356) |
| 99 | output type | `taskboard/app.py:1031` | `read_board_quiet` | graph `tuple(Optional[Board] board, str state)` vs code `tuple[Board \| None, str]` | PS | base return `tuple[Board \| None, str]`; the graph's `tuple(Board? board, str state)` spelling |
| 100 | output type | `taskboard/app.py:1072` | `notice_lanes` | graph `list[tuple[str, str, Optional[Board], str]]` vs code `list[tuple[str, str, Board \| None, str]]` | PS | base return `list[tuple[str, str, Board \| None, str]]`; `Optional` inside a tuple not normalised |
| 101 | output type | `taskboard/app.py:3003` | `TaskboardApp.__init__` | constructor node: graph `None` vs class `TaskboardApp` | PS | constructor node; `TaskboardApp.__init__` on base |
| 102 | output type | `taskboard/views.py:4304` | `_stage_cells` | graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | PS | base return `list[tuple[str, str]]`; nested `tuple(str, str)` spelling |
| 103 | output type | `taskboard/views.py:3483` | `gantt_day_row` | graph `tuple(list cells, dict meta)` vs code `tuple[list[str], dict]` | PS | base return `tuple[list[str], dict]`; the graph's named-tuple spelling |
| 104 | output type | `taskboard/views.py:1986` | `render_swimlanes` | graph `list` vs code `Text` | PS | `render_swimlanes` returns `Text` on base; the node (`incP2/graph-P2.cw.md:355`) wrote `list lines`; it changes only the hint string |
| 105 | output type | `taskboard/tray.py:372` | `panel_lines` | graph `tuple[list, list]` vs code `tuple[list[PanelLine], list[int \| None]]` | NT | parameterised `tuple[list[PanelLine], list[int \| None]]` against the graph's bare `tuple[list, list]` (tray.py:362-364) |
| 106 | output type | `taskboard/plan.py:530` | `plan_records` | graph `tuple[list[dict], list[Task]]` vs code `tuple[list[dict], list[models.Task]]` | NT | `models.Task`, module-qualified (plan.py:519-520) |
| 107 | output type | `taskboard/plan_view.py:804` | `PlanView.__init__` | constructor node: graph `None` vs class `PlanView` | NT | constructor node (`PlanView.__init__`) |
| 108 | output type | `taskboard/plan_view.py:748` | `PlanArea.edit` | graph `Optional[EditResult]` vs code `EditResult` | NT | graph `EditResult?`; on the refusal the code returns an empty `EditResult(end_location=cursor, replaced_text="")` (plan_view.py:735) — the text unchanged and the notice, as the node says |
| 109 | output type | `taskboard/plan_view.py:169` | `readable_boards` | graph `tuple(list quads, int unreadable)` vs code `tuple[list, int]` | NT | named-tuple spelling `tuple(list quads, int unreadable)` |
| 110 | output type | `taskboard/views.py:4340` | `stage_cells` | graph `list[tuple(str, str)]` vs code `list[tuple[str, str]]` | NT | nested `tuple(str, str)` spelling, new def (views.py:4329) |
| 111 | output type | `taskboard/views.py:3610` | `gantt_ruler_texts` | graph `tuple(Text month, Text day)` vs code `tuple[Text, Text]` | NT | named-tuple spelling `tuple(Text month, Text day)` (views.py:3602) |
| 112 | return unannotated | `taskboard/models.py:530` | `strip_controls` | graph `object`, no return annotation | PS | `strip_controls` on base has no return annotation |
| 113 | return unannotated | `taskboard/plan_view.py:251` | `plan_axis` | graph `GanttAxis`, no return annotation | PS | new in this batch; return annotation omitted; returns the `views.gantt_axis` result (a `GanttAxis`) |
| 114 | info: layered | `graphs` | `—` | 15 replaced by a later graph: `TaskboardApp.check_action`, `TaskboardApp._tick`, `read_board_quiet`, `TaskboardApp._board_wide_refusal`, `TaskboardApp._outcome`, `TaskboardApp.say_outcome`, `TaskboardApp.__init__`, `TaskboardApp._notify_followups`, `TaskboardApp.action_cursor`, `TaskboardApp.action_details`, `TaskboardApp.switch_board`, `Stage`, `_stage_cells`, `TaskboardApp.action_undo`, `TaskboardApp.action_quit` | INFO | 15 nodes replaced by a later graph; checked below (G-2) |
| 115 | info: loose match | `taskboard/app.py:3128` | `TaskboardApp.check_action` | `parameters`: graph `tuple` vs code `tuple[object, ...]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 116 | info: loose match | `taskboard/views.py:3327` | `_gantt_field` | `guides`: graph `frozenset` vs code `frozenset[int]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 117 | info: loose match | `taskboard/views.py:3327` | `_gantt_field` | `weekends`: graph `frozenset` vs code `frozenset[int]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 118 | info: loose match | `taskboard/views.py:3554` | `gantt_month_row` | `marks`: graph `dict` vs code `dict[int, tuple[str, str]]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 119 | info: loose match | `taskboard/tray.py:372` | `panel_lines` | `notices`: graph `list` vs code `list[Notice]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 120 | info: loose match | `taskboard/views.py:3361` | `gantt_field_text` | `guides`: graph `frozenset` vs code `frozenset[int]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 121 | info: loose match | `taskboard/views.py:3361` | `gantt_field_text` | `weekends`: graph `frozenset` vs code `frozenset[int]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |
| 122 | info: loose match | `taskboard/views.py:3610` | `gantt_ruler_texts` | `marks`: graph `dict` vs code `dict[int, tuple[str, str]]` | INFO | the graph names the bare container; the code parameterises it (loose match, the tool's own info) |

## Behaviour checks beyond the signature diff

The tool compares signatures only. These checks read the `func:` text of the graph nodes behind
the findings, plus every node an E4 integration, the E4 mutfix pass or the E5 fix pass touched
(`e4-integ-p0p1.md`, `e4-integ-p2p3.md`, `e4-mutfix-p0p1.md`, `e5-fixes.md`). None of them is one
of the 122 findings except #37.

### G-1. The two nodes removed by design

- **`toast_content_width` and `followup_notice_lines`** (`incP0/graph-baseline-P0.cw.md:30`,
  `:38`) are incG4's start-notice box.
- **P0's graph removes them:** `incP0/graph-P0.cw.md:7-9`, "Removed from the baseline (no node
  here, no code after)", together with `START_NOTICE_MAX` and `NOTICE_FOOTER`.
- **The code agrees:** all four names are absent from HEAD `taskboard/`, and base `36253c4`
  defines both functions in `app.py`.
- **The layering cannot remove a node,** so the tool reports them as nodes without code. This is
  not drift.

### G-2. The 15 nodes that layering replaced

- **13 are a baseline node replaced by its own increment's CHANGED node, or by another
  baseline.** This is the intended effect of putting the baselines first:
  - `read_board_quiet`: base P0 → base P2 → P2;
  - `_board_wide_refusal`: base P2 → base P3;
  - `_outcome`: base P0 → base P3;
  - `say_outcome`: base P0 → base P3 → P0;
  - `__init__`, `_notify_followups`, `action_cursor`, `action_details`, `switch_board`: base P0 → P0;
  - `Stage`: base P1 → P1;
  - `_stage_cells`: base P2 → P2;
  - `action_undo`, `action_quit`: base P3 → P3.
- **2 are a P0 prototype node replaced by P2's.** IP-7 lets both increments edit the same
  function. P0's promise was checked in the code:
  - **`TaskboardApp.check_action`** (`incP0/graph-P0.cw.md:292` → `incP2/graph-P2.cw.md:326`).
    `tray` is allowed only with one screen on the stack and no strip: `taskboard/app.py:3148-3152`.
    P2's `PlanView` seat rule sits in the same function.
  - **`TaskboardApp._tick`** (`incP0/graph-P0.cw.md:355` → `incP2/graph-P2.cw.md:334`).
    - Every tick ends a toast row whose deadline has passed (`NoticeLine.check`, app.py:4274-4276).
    - At the date change, `_tray_read(full=True)` runs after the start moment (app.py:4288-4290).
    - P2's Plan clock row (:4268-4273) and `on_date_change` (:4285-4287) sit beside them.
- **P2's `plan_drafts`** is an entity, not an `__init__` node. It is set at app.py:3040, beside
  P0's tray state at :3082-3083.

### E4/E5-era deltas: graph text written before a later ruling (not drift)

The E2 graphs are the design record, and they predate these rulings. Each delta below is a change
that a ruling required. Each has an amended or new requirement, and a test written first (except
E-h, a removal of unreachable code, where no RED is possible). No delta drops a behaviour the
requirements still hold.

| # | Node (graph line) | The graph says | The code does (HEAD) | Ruling, requirement, test |
|---|---|---|---|---|
| E-a | `TaskboardApp._tray_read` (`incP0/graph-P0.cw.md:270`), reached from `refresh_view` (`:368`) | `full=False`: the open board recounted from memory | the same, but only when the open board changed since its last count: `_held_stamp` (app.py:1090; the board, `Board.writes`, TODAY, each project's archive flag and entry list) against `_tray_counted`, returning at once when equal (app.py:3712-3713). `Board.writes` (models.py:1460, bumped first in `save` :1594 and `save_atomic` :1601) is an in-memory field, never written to the file; no graph names `Board` as a node | E5-B8-1 (MAJOR); the LLR-5806.5 E5 threshold; `test_TC_E5_B8_1_LLR_5806_5_no_recount_without_a_change`, RED `20 recounts across 20 cursor keys`; the cursor repaint went from 56.9 ms to 6.0 ms |
| E-b | `TaskboardApp._tray_jump` (`incP0/graph-P0.cw.md:338`, example `:343`) | the registry entry by `Path(target path) == Path(entry.path)`; refusals `… not one of your boards. Nothing was opened.` | `board_key(...)` (`boards._key`) for the open board, the registry and the unlisted `--open` path (app.py:3830-3835); refusals `<name> is no longer a listed board. Nothing was opened.` and `<name> is not open and not a listed board. Nothing was opened.` (:3836-3839) | E5-B8-4 and R-E4-B8-25; LLR-5813.2 amended; `test_TC_E5_B8_4_LLR_5813_2_jump_by_the_board_key` RED (the refusal on a typed path); R-E4-B8-25's RED was `test_prism_laws` (`e4-integ-p2p3.md` § 5) |
| E-c | `TaskboardApp.action_plan` (`incP2/graph-P2.cw.md:321`), `[Data: TaskboardApp.plan_drafts]` (`:409`), example `:128` | drafts keyed `(str(self.board.path), project_id)`; `PlanView` gets `str(board.path)` | keyed `(board_key(board.path), project_id)` in `action_plan` (app.py:7550, the same key handed to `PlanView`), `keep_plan` (:7475) and the keep's undo (:6017) | E5-B8-4; LLR-5847.3 amended; `test_tc_e5_b8_4_the_draft_by_the_board_key[relative\|case]` RED (`'' == 'Descubrimien…'`); `[case]` runs on windows-latest |
| E-d | `with_solo` (`incP1/graph-P1.cw.md:103`) | unchanged when not a stage line or already so; else the line rewritten | the same, and also unchanged when the rewrite would read as another kind (`! by …`, `! - …`; plan.py:240-253) | E5-B8-3; LLR-5820.14 amended; `test_tc_e5_b8_3_with_solo_off_never_changes_the_kind` RED, and the pilot `test_tc_e5_b8_3_alt_s_keeps_the_stage_kind` |
| E-e | `panel_lines` (`incP0/graph-P0.cw.md:136`) | each line exactly `width` cells | holds now at any width: `room = max(1, …)` (tray.py:345) and `_line` crops a wider line (tray.py:280) | E5-B8-5; new LLR-5810.8; `test_TC_E5_B8_5_LLR_5810_8_panel_lines_at_any_width` RED (`ValueError` at widths 8 and 15) |
| E-f | `read_plan` (`incP1/graph-P1.cw.md:70`) | the line kinds stated inline (`-` task, `by` deadline, else stage) | the same rule through one `_kind` (plan.py:122, dispatched at :149), shared with the line helpers; the dead `PANEL_W` import (app.py), `tray._pad` and `plan_view.LEGEND_*` removed — none of them is named by any of the eight graphs | E5-B8-6; new LLR-5820.15; `test_tc_e5_b8_6_read_plan_decides_the_kind_through_kind`, `test_TC_E5_B8_6_no_unread_name_in_the_tray`, `test_tc_e5_b8_6_no_unread_name_in_the_plan_view`, each RED |
| E-g | `TaskboardApp.action_quit` (`incP3/graph-P3.cw.md:63`) | "the capture view's branch first, unchanged"; then the question | the capture guard acts as shipped (write; or warn and arm on a failed write) and, where it would quit, the quit question asks while a draft waits (app.py:3455-3488) | R-E4-B8-21; LLR-5860.2 and .6 amended; TC-6909's `capture-guard-first` and `capture-armed` arms RED 2/2 first (`e4-integ-p2p3.md` § 4.1) |
| E-h | `TaskboardApp._open_board` (`incP0/graph-baseline-P0.cw.md:74`, not replaced by P0) | `_notify_followups()` "unless the boards home is on the stack" | the guard line is gone (app.py:3542-3546 says why); a start never runs with the home on the stack (HD-1 defers it, and every way off the home pops it) | R-E4-B8-20 (c), dead code removed (`e4-mutfix-p0p1.md`); the probe saw 345 reaches, 0 with the home on the stack; LLR-5807.1's tests (TC-6639..6642, the home-deferred start) pass after the removal |
| E-i | `stage_cells` (`incP2/graph-P2.cw.md:377-381`) | inputs `ax, start, end, tone, today, fill` | also `closed` (views.py:4329-4336) | finding #37: addendum A5, R-E4-B8-16, LLR-5844.5; `test_a5_the_board_row_reaches_today_like_its_slot` |

Not deltas, checked:
- **The R-E4-B8-13 cue (`Phase 2 ~`) and E4-P23-5's dropped `your`** were amended in the graph at
  integration. `incP2/graph-P2.cw.md:288` and `:290` read `Phase 2 ~` and `from finished stages`,
  and no graph holds `your` except the stale refusal in E-b.
- **R-E4-B8-2** (`read_board_quiet` keeps the stored `settings`; `_tick`'s Plan line) is already
  in P2's CHANGED nodes (`incP2/graph-P2.cw.md:343`, `:334`).
- **The P0+P1 integration changed no file under `taskboard/`** (`e4-integ-p0p1.md`).

## Proposed rulings

The extraction's rulings are numbered R-E2X-1..7, so they do not collide with the batch end's
corrective passes (batch 7 shared the R-BE prefix between the two).

- **R-E2X-1 — Removed by design (2), accepted.** `toast_content_width` and
  `followup_notice_lines` are gone as P0's graph says (G-1). Nothing changes.
- **R-E2X-2 — Not a function (10), accepted.** The marker marks functions only; this is the same
  tool limit as batches 5 to 7. Each one exists in the module the graph names, with the fields or
  rows the node adds:
  - `Stage.solo`, appended last;
  - `Step.task_lines`, `PlanText.deadline_line`, `Row.wait`, `Row.behind`;
  - the `y`, `p` and `Q` rows of `KEYMAP`;
  - `ConfirmModal` and `Calendar`, unchanged since base.
- **R-E2X-3 — Pre-existing signature (64), accepted.**
  - 41 are as on base `36253c4`: `render_swimlanes` 11, `_kanban_matrix` 7, `TaskboardApp.__init__`
    2, and 21 across `read_board_quiet`, `notice_lanes`, `strip_controls`, the stage normalisers,
    `apply_project_stages`, `Board._to_dict`, `_stage_cells`, `gantt_day_row`, `_plain_line`,
    `_gantt_field`, `board_chip_text` and `_cascade_toast`.
  - 23 are new defs that omit the annotation, the repo's partial-annotation convention:
    `tray.live_groups`, the three `run_action` override parameters, `plan.busy_solo`,
    `plan._layout`, and P2's view helpers.
- **R-E2X-4 — Notation (36), accepted.**
  - **7 renames:** `event` → `_event` ×2 sides ×2, and `value` → Textual's
    `(old_value, new_value)`.
  - **2 callable spelling:** `row_for` (#13/#23).
  - **10 extra plumbing inputs:** `screen`, `hue`, `width` ×3, `board_name`, `geo` ×4. Each
    carries data the node already says it uses; `geo=None` computes the same ground.
  - **6 input types:**
    - module-qualified Textual events ×2;
    - `object` for the board in pure `plan.py`;
    - looser `list` ×2;
    - one nested-tuple spelling.
  - **4 convenience defaults.**
  - **7 outputs:**
    - parameterised `tuple`;
    - `models.Task`;
    - a constructor node;
    - `EditResult` for `EditResult?`: the refusal returns an empty result instead of `None`, the
      text unchanged and the notice as the node says;
    - 3 named-tuple or nested spellings.
- **R-E2X-5 — Info (9), accepted.** The 15 replaced nodes keep their earlier promises (G-2). The
  8 loose matches are the tool's own info.
- **R-E2X-6 — E4/E5-era change (1 finding; 9 behaviour deltas E-a to E-i), accepted. Not
  drift.**
  - The graphs predate R-E4-B8-16/20/21/25 and E5-B8-1/3/4/5/6.
  - Each delta implements an amended or new requirement with a RED-first test (E-h: a removal of
    unreachable code, its tests passing after).
  - Proposed: keep the code. Leave the graphs as the E2 record, with this table as the pointer,
    or apply the record fixes below if the conductor wants the graphs kept current.
- **R-E2X-7 — Record fixes (graph text only, no product change): applied** (the conductor
  accepted it in full; see "Conductor rulings" below):
  1. `incP0/graph-P0.cw.md:270` (`_tray_read`): add "only when the open board changed since its
     last count (`_held_stamp`, E5-B8-1)".
  2. `incP0/graph-P0.cw.md:338`, `:343` (`_tray_jump`):
     - compare by `boards._key`, not `Path` equality (E5-B8-4);
     - the two refusals read `… is no longer a listed board. …` and
       `… is not open and not a listed board. …` (R-E4-B8-25).
  3. `incP2/graph-P2.cw.md:321`, `:409` and the `:128` example: the draft key is
     `(boards._key(board.path), project_id)` (E5-B8-4, LLR-5847.3).
  4. `incP1/graph-P1.cw.md:103` (`with_solo`): add "unchanged when the rewrite would read as
     another kind" (E5-B8-3).
  5. `incP2/graph-P2.cw.md:379` (`stage_cells`): add the input `date? closed = None` (R-E4-B8-16).
  6. `incP3/graph-P3.cw.md:63` (`action_quit`): replace "the capture view's branch first,
     unchanged" with R-E4-B8-21's order.
  7. `incP2/graph-P2.cw.md:355` (`render_swimlanes`): output `Text`, as shipped.
  8. `incP0/graph-P0.cw.md:242` (`_show_toast`): write the callable in the format-B form
     `(Callable) (int, bool)->Text row_for`, so the parser reads one input.

  Optional: `incP0/graph-baseline-P0.cw.md:74` (`_open_board`'s "unless the boards home is on the
  stack") is base text. The code now meets that promise by construction (E-h).
- **REAL DRIFT — none.** No finding and no node checked shows a behaviour a graph promised that
  the code does not do. The exceptions are the behaviours a later ruling amended (R-E2X-6) and
  the two removals P0's graph records (R-E2X-1).

Drift count: **0**.

## Not done

- **No graph was edited by the extraction itself.** The 8 record fixes of R-E2X-7 were applied
  afterwards, on the conductor's ruling (below); the optional baseline-P0:74 fix was not.
- **No pytest and no lint re-run.** The graphs are unchanged since E4, and the E5 fix pass's own
  runs are in `e5-fixes.md`.
- **The signature diff cannot see behaviour.** The deltas above come from reading the node texts
  against HEAD and the E4/E5 records. A node no finding and no record points at was not
  re-read line by line.
- **The clone `/tmp/b8-e2-UkEk/clone`** holds the 137 marks (11 files modified in the clone only),
  `out/extract.json` and the helper scripts. It is throwaway.

## Conductor rulings

**R-E2X-7 is accepted in full (conductor, 2026-12-18), and applied.** The 8 fixes went into the
increments' graphs exactly as listed above: record text only, no product change, no node added or
removed. The optional `incP0/graph-baseline-P0.cw.md:74` fix was not applied (base text; the
ruling covered the 8).

| # | graph (line after the edit) | node | what changed |
|---|---|---|---|
| 1 | `incP0/graph-P0.cw.md:270` | `TaskboardApp._tray_read` | the open board is recounted only when it changed since its last count (`_held_stamp`: board object, `Board.writes`, TODAY, each project's identity, archive flag and entry list; E5-B8-1) |
| 2 | `incP0/graph-P0.cw.md:338`, `:343` | `TaskboardApp._tray_jump` | the registry entry, the open board and the unlisted `--open` path compared by `boards._key` (E5-B8-4); the refusals read `… is not open and not a listed board. …` and `… is no longer a listed board. …` (R-E4-B8-25), in the func and the TC-6671 example |
| 3 | `incP2/graph-P2.cw.md:128`, `:321`, `:409` | `PlanView.action_close` example, `TaskboardApp.action_plan`, `[Data: TaskboardApp.plan_drafts]` | the draft key is `(boards._key(board.path), project_id)`; `PlanView` gets `boards._key(board.path)` (E5-B8-4, LLR-5847.3) |
| 4 | `incP1/graph-P1.cw.md:103` | `with_solo` | unchanged too when the rewrite would read as another kind (`! by …`, `! - …`; E5-B8-3) |
| 5 | `incP2/graph-P2.cw.md:379`, `:381` | `stage_cells` | input `date? closed = None`; the func names the `┅` overrun to the day given (R-E4-B8-16) |
| 6 | `incP3/graph-P3.cw.md:63` | `TaskboardApp.action_quit` | R-E4-B8-21's order: the capture guard as shipped (write; or warn, arm and return), then the quit question while a draft waits; no pending retry after the guard |
| 7 | `incP2/graph-P2.cw.md:355` | `render_swimlanes` | `out: Text lines`, as shipped |
| 8 | `incP0/graph-P0.cw.md:242` | `TaskboardApp._show_toast` | the callable in format B: `(Callable) (int, bool)->Text row_for` |

**Lint on each touched graph** (node, entity and edge counts equal to the pre-edit files):

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP0/graph-P0.cw.md
not read=0 nodes=41 entities=15 edges=70
exit=0
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP1/graph-P1.cw.md
not read=0 nodes=21 entities=3 edges=38
exit=0
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP2/graph-P2.cw.md
not read=0 nodes=44 entities=8 edges=63
exit=0
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py .dev-flow/2026-12-18-batch-01/incP3/graph-P3.cw.md
not read=0 nodes=7 entities=7 edges=20
exit=0
```

**Check, not required by the ruling:** the extraction re-run on a fresh throwaway clone of
`5ed8b40` (`/tmp/b8-e2v-h5NQ`, same commands and graph order) with the fixed graphs:
`marks=137 graph_nodes=149 calls=329 findings=119 parse_failures=0`. Gone: the two `row_for`
notation findings (#13/#23), `stage_cells`'s `closed` (#37) and `render_swimlanes`'s output.
New: one omitted annotation (`row_for` has no annotation; graph `Callable[[int, bool], Text]`),
so the parser now reads the callable as one input. The info line now lists 16 replaced nodes:
`render_swimlanes` joins it, because `incP2/graph-baseline-P2.cw.md:130` still reads
`out: list lines` (base text, like baseline-P0:74). Real drift: still 0.
