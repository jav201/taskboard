# Batch-end E2 extraction — batch 2026-12-17-batch-01

Ran on a throwaway clone (`git clone --no-hardlinks`) of
`/home/javierg/github/taskboard-wt/b5-e2x` at `693a7e8` (`b5-e2x-batch05`). Nothing in the
worktree or its git state was changed; every process ran with `HOME=$(mktemp -d)`.
The four prototype graphs were layered in increment order: incT1 G1, incT2 G2, incT3 G3,
incT4 G4:
- `.dev-flow/2026-12-17-batch-01/incT1/graph-proto-T1.cw.md`
- `.dev-flow/2026-12-17-batch-01/incT2/graph-proto-T2.cw.md`
- `.dev-flow/2026-12-17-batch-01/incT3/graph-proto-T3.cw.md`
- `.dev-flow/2026-12-17-batch-01/incT4/graph-proto-T4.cw.md`

## Commands

```
BASE=$(mktemp -d); CLONE="$BASE/clone"
git clone --no-hardlinks /home/javierg/github/taskboard-wt/b5-e2x "$CLONE"
export HOME=$(mktemp -d)
cd "$CLONE"

# marks (see note below about the non-Python README.key_table node)
python <scratch>/tools/codewire_marks.py --repo . --layered \
  --graph <incT1/graph-proto-T1.cw.md> --graph <incT2/graph-proto-T2.cw.md> \
  --graph <incT3/graph-proto-T3.cw.md> --graph <incT4/graph-proto-T4.cw.md>

# extract (unmodified tool)
/home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_extract.py \
  --repo . --layered \
  --graph <incT1/graph-proto-T1.cw.md> --graph <incT2/graph-proto-T2.cw.md> \
  --graph <incT3/graph-proto-T3.cw.md> --graph <incT4/graph-proto-T4.cw.md> \
  --path taskboard --out "$BASE/out"
```

Marks tool note: the shipped `codewire_marks.py` crashes with `SyntaxError` in `ast.parse`
on the graph's non-Python node `README.key_table` (`module: README.md`, line 21 is prose with
an em dash). A scratch copy of the tool was used that skips modules whose suffix is not
`.py` (reported as `not a python file`); nothing else was changed and the extractor ran
unmodified. Marks output: `82 marks written, 9 nodes without code, 4 nodes replaced by a
later graph: KEYMAP, TaskboardApp.action_project_move, TaskboardApp.action_add_project,
TaskboardApp.action_undo` (missing besides README: the classes/constants listed under
R-BE-1).

Summary line:
`marks=82 graph_nodes=91 calls=169 findings=95 parse_failures=0`

The tool's full list is `batch-end-e2-diff-report.md` (copied from the extractor's
`diff-report.md`).

## Classification of all 95 findings

Counts: not a function 9; container name 0; pre-existing signature 69 (67 unannotated
inputs + 2 unannotated returns); notation 17 (2 input-missing + 4 input-extra + 2 input
type + 7 output type + 2 info); REAL DRIFT 0.

### R-BE-1 — not a function (9 findings, accepted)

Nine graph nodes have no mark because the marker marks only functions; every one exists in
the named container and is a class, class attribute, constant or doc table:
- `taskboard/models.py` — `Project` (dataclass class)
- `taskboard/app.py` — `TaskboardApp.BOARD_ACTIONS` (frozenset class attribute, app.py:2949)
- `taskboard/keymap.py` — `KEYMAP` (module constant)
- `README.md` — `README.key_table` (documentation key table, not code)
- `taskboard/lens.py` — `TagRow` (NamedTuple class, lens.py:21)
- `taskboard/lens.py` — `LensBoard` (class, lens.py:226)
- `taskboard/modals.py` — `TagPicker` (ModalScreen class, modals.py:2114)
- `taskboard/modals.py` — `TagPicker.BINDINGS` (class attribute, modals.py:2126)
- `taskboard/app.py` — `MarksManager.BINDINGS` (class attribute, app.py:1328)

Proposed ruling: accepted; marker limitation only, no missing code and no behaviour drift.

### R-BE-2 — container name (0 findings)

No finding in this class. All nine unmarked nodes sit in the container the graph names
(`TaskboardApp`, `TagPicker`, `MarksManager`, `taskboard/keymap.py`, `taskboard/lens.py`,
`taskboard/modals.py`, `taskboard/models.py`); `README.key_table` is the docs table.

Proposed ruling: none needed; recorded as zero findings.

### R-BE-3 — pre-existing signature / module convention (69 findings, accepted)

The code declares no parameter/return annotations where the graph documents types. These
are the repository's existing signatures or the same unannotated module convention in the
new `lens.py` and the changed `views.py` helpers; no behaviour changes.

Unannotated inputs (67):
- `taskboard/models.py:992` `normalise_tag_entry` — `entry` (graph `str`)
- `taskboard/models.py:1006` `normalise_tags` — `value` (graph `object`)
- `taskboard/models.py:1033` `tag_refusal` — `entry` (graph `str`)
- `taskboard/models.py:1046` `parse_tag_field` — `text` (graph `str`)
- `taskboard/models.py:1072` `tag_use_label` — `pairs` (graph `list[tuple[str, int]]`)
- `taskboard/models.py:1125` `project_tags` — `project` (graph `Optional[Project]`)
- `taskboard/models.py:1348` `Board._to_dict` — `item` (graph `object`)
- `taskboard/modals.py:1615` `ProjectModal.__init__` — `tags_in_use` (graph `list[tuple[str, int]]`)
- `taskboard/app.py:6088` `TaskboardApp.tags_in_use` — `open_board` (graph `Board`)
- `taskboard/lens.py:84` `_read_board_path` — `path` (graph `str`)
- `taskboard/lens.py:106` `sources` — `app` (graph `TaskboardApp`)
- `taskboard/lens.py:161` `tag_rows` — `app_or_sources` (graph `object`)
- `taskboard/lens.py:279` `compose` — `open_board_id` (graph `Optional[str]`)
- `taskboard/lens.py:366` `origin` — `lens` (graph `LensBoard`), `item` (graph `object`)
- `taskboard/views.py:2780` `render_marks` — `directory` (graph `Directory`)
- `taskboard/views.py:3762` `_gantt_frame` — `board` (`Board`), `show_archived` (`bool`), `selected_id` (`Optional[str]`), `today` (`Optional[date]`), `width` (`int`), `height` (`int`), `line_map` (`Optional[dict]`), `tick` (`int`)
- `taskboard/views.py:5933` `kanban_card` — `task` (`Task`), `board` (`Board`), `wc` (`int`), `selected` (`bool`), `today` (`date`), `marks` (`Optional[dict]`), `tag` (`Optional[tuple]`)
- `taskboard/views.py:5995` `_kanban_cell` — `cards` (`list[Task]`), `board` (`Board`), `wc` (`int`), `selected_id` (`Optional[str]`), `today` (`date`), `marks` (`dict`), `tags` (`Optional[dict]`)
- `taskboard/views.py:6204` `_kanban_grouped` — `board` (`Board`), `show_archived` (`bool`), `selected_id` (`Optional[str]`), `today` (`date`), `w` (`int`), `height` (`int`), `line_map` (`Optional[dict]`), `sort` (`str`), `group` (`str`), `collapsed` (`bool`), `focus` (`Optional[str]`)
- `taskboard/views.py:6419` `_kanban_matrix` — `board` (`Board`), `show_archived` (`bool`), `selected_id` (`Optional[str]`), `today` (`date`), `w` (`int`), `height` (`int`), `line_map` (`Optional[dict]`)
- `taskboard/views.py:6507` `_kanban_lanes` — `board` (`Board`), `show_archived` (`bool`), `selected_id` (`Optional[str]`), `today` (`date`), `w` (`int`), `height` (`int`), `line_map` (`Optional[dict]`), `sort` (`str`), `group` (`str`), `collapsed` (`bool`), `focus` (`Optional[str]`)

Unannotated returns (2):
- `taskboard/lens.py:84` `_read_board_path` — graph `Board`, no return annotation
- `taskboard/views.py:3762` `_gantt_frame` — graph `tuple[list[str], set[str], list, GanttAxis]`, no return annotation

Proposed ruling: accepted; same class as batch 2026-12-11-batch-02 R-BE-2 (module
convention); no behaviour drift.

### R-BE-4 — notation (17 findings, accepted)

Type spelling and graph/interface bookkeeping only:
- Input type mismatch (2):
  - `taskboard/views.py:3582` `_origin_mark` — `origin`: graph `Origin` vs code `object`
    (code reads `board_colour` by getattr; behaviour same)
  - `taskboard/views.py:8034` `present_deck_boards` — `lane`: graph `tuple(Optional[str] bid, str name, str colour, Board board)` vs code `tuple[str | None, str, str, Board]` (named tuple elements vs positional tuple)
- Output type mismatch (7):
  - `taskboard/models.py:1046` `parse_tag_field` — graph `tuple[tuple[str, ...], Optional[str]]` vs code `tuple[tuple[str, ...], str | None]` (`Optional[X]` vs `X | None`)
  - `taskboard/modals.py:1615` `ProjectModal.__init__` — constructor node: graph `None` vs class `ProjectModal`
  - `taskboard/app.py:2862` `TaskboardApp.__init__` — constructor node: graph `None` vs class `TaskboardApp`
  - `taskboard/lens.py:211` `lens_label` — graph `tuple(str text, str colour)` vs code `tuple[str, str]`
  - `taskboard/app.py:2962` `check_action` — graph `bool |` vs code `bool | None` (graph writes `bool | None`; extractor normalisation artifact)
  - `taskboard/views.py:8034` `present_deck_boards` — graph `list[tuple]` vs code `list[tuple[str | None, str, str, Board]]` (bare vs parameterised container, same as info loose-match rule)
  - `taskboard/views.py:2780` `render_marks` — graph `None` vs code `Text` (graph writes `out: Text`; parser read the word `Text` as a name)
- Parameter naming / graph input list (4):
  - `taskboard/lens.py:279` `compose` — graph input `sources` not a parameter name in code; code names it `srcs` (type tuple/list contract unchanged; all call sites positional: app.py:3163, 3208, tests)
  - `taskboard/lens.py:198` `tag_notices` — same `sources` vs `srcs`, all call sites positional (app.py:3142, 3173)
  - `taskboard/lens.py:279` `compose`, `taskboard/lens.py:198` `tag_notices` — code parameter `srcs` (unannotated) not listed in graph `in:`
  - `taskboard/views.py:5933` `kanban_card` and `taskboard/views.py:5995` `_kanban_cell` — code keyword-only `lens_mark: bool = False` not in graph `in:`; the graph's own `func:` text promises the per-card lens mark flag and the code implements it (also passed by `_kanban_grouped`/`_kanban_lanes`). Graph `in:` list is stale bookkeeping, not missing behaviour.
- Tool info (2, no drift):
  - `graphs` — 4 nodes replaced by a later graph (`--layered`): `KEYMAP`, `TaskboardApp.action_project_move`, `TaskboardApp.action_add_project`, `TaskboardApp.action_undo`
  - `taskboard/views.py:423` `card_cell` — `marks`: graph `Optional[dict]` vs code `dict[str, tuple[int, int]] | None` (graph names bare container only; loose match)

Proposed ruling: accepted; notation/interface-list artifacts only; no behaviour drift.

### R-BE-5 — REAL DRIFT (0 findings)

No finding is a behaviour the graph promised and the code does not do; there are no
REAL DRIFT items to flag with `file:line`. Spot-checks of the changed/new nodes (lens
composition/selection/refusal, `_origin_mark` labels and chips, kanban/grouped/lanes marks,
presentation deck lanes, `%` marks head, project move/undo) match the graph's `func:` and
examples. The E5 fix behaviours (details-modal `L`, link writer foreign guard, `I`
templates refusal, presentation curation refusal) post-date incT3/incT4 graphs and add
refusals beyond the graph text; the graphs promise nothing those changes omit.

Proposed ruling: no drift; nothing to fix.

## Drift count

REAL DRIFT: 0.
