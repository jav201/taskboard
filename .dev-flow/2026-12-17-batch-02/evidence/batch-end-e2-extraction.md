# Batch-end E2 extraction — batch 2026-12-17-batch-02

This ran on a throwaway clone (`git clone --no-hardlinks`) of worktree
`/home/javierg/github/taskboard-wt/b6-e2x` at `d806fb3` (branch `b6-e2x-batch06`),
under `/tmp/e2x-xFuAIv/clone`. No process ran against the real home; every
process importing `taskboard` ran with `HOME=$(mktemp -d)`; no network, no clipboard,
no git state changed in the worktree.

The three prototype graphs were layered in increment order: incS1 `graph-proto-S1.cw.md`,
incS2 `graph-proto-S2.cw.md`, incS3 `graph-proto-S3.cw.md`.

## Commands

```
BASE=$(mktemp -d /tmp/e2x-XXXXXX)
git clone --no-hardlinks /home/javierg/github/taskboard-wt/b6-e2x "$BASE/clone"

HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_marks.py --repo "$BASE/clone" --layered \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS1/graph-proto-S1.cw.md \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS2/graph-proto-S2.cw.md \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS3/graph-proto-S3.cw.md

mkdir -p "$BASE/out"
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
  /home/javierg/github/code-wire/tools/codewire_extract.py --repo "$BASE/clone" --layered \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS1/graph-proto-S1.cw.md \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS2/graph-proto-S2.cw.md \
  --graph /home/javierg/github/taskboard-wt/b6-e2x/.dev-flow/2026-12-17-batch-02/incS3/graph-proto-S3.cw.md \
  --path taskboard --out "$BASE/out"
```

- `codewire_marks.py --layered` wrote 47 marks; 9 nodes had no code; 10 nodes were
  replaced by a later graph, as designed: `clean_line`, `WhenStrip`, `WhenStripInput`,
  `WhenStrip.on_resize`, `TaskboardApp._outcome`, `TaskboardApp.check_action`, `KEYMAP`,
  `TaskboardApp.compose`, `TaskboardApp._apply_cascade`, `TaskboardApp.action_undo`.
- `codewire_extract.py` summary line:

  `marks=47 graph_nodes=56 calls=63 findings=28 parse_failures=0`

  (Findings: 28 total = 27 drift-kind + 1 info.)

The tool's full list is `batch-end-e2-diff-report.md` (copied verbatim from `$BASE/out/diff-report.md`).

## Finding classifications (all 28)

Legend: `NF` = not a function; `PS` = pre-existing signature; `NT` = notation;
`DRIFT` = REAL DRIFT; `INFO` = layered-replacement info.

| # | Finding / where (tool line) | Class | Detail |
|---|---|---|---|
| 0 | Info: 10 nodes replaced by a later graph | INFO | Expected layered behaviour (`clean_line`, `WhenStrip`, `WhenStripInput`, `WhenStrip.on_resize`, `_outcome`, `check_action`, `KEYMAP`, `compose`, `_apply_cascade`, `action_undo`). Not drift. |
| 1 | `taskboard/strip.py` — `Echo` node without mark | NF | `@dataclass` class (strip.py:61), not a function; marker marks only defs. |
| 2 | `taskboard/strip.py` — `WhenPlan` node without mark | NF | `@dataclass` class (strip.py:49), not a function. |
| 3 | `taskboard/strip.py:79` — graph input `text` not a parameter of `clean_line` | NT | Parameter rename: code uses `raw: str` (strip.py:80); same one argument, same clean rule. |
| 4 | `taskboard/strip.py:79` — parameter `raw: str` not in graph | NT | Same rename, other side (layered incS2 graph names it `text`). |
| 5 | `taskboard/strip.py:127` — `board` unannotated (graph `Board`) | PS | New strip helper uses the repo's partial-annotation helper style; runtime type unchanged. |
| 6 | `taskboard/strip.py:127` — `task_or_none` unannotated (graph `Optional[Task]`) | PS | Same annotation-only omission in `echo_due`. |
| 7 | `taskboard/strip.py` — `WhenStripInput` node without mark | NF | `Input` subclass (strip.py:336), class not a def; methods marked separately. |
| 8 | `taskboard/strip.py` — `WhenStrip` node without mark | NF | `Vertical` subclass (strip.py:419), class not a def; methods marked separately. |
| 9 | `taskboard/strip.py:571` — parameter `event` not in graph | NT | `WhenStrip.on_resize(self, event)` (strip.py:572) takes the Textual resize event; graph input lists only `self`. Behaviour matches graph. |
| 10 | `taskboard/app.py:2947` — output graph `None` vs code `ComposeResult` | NT | Graph line `out: ComposeResult` (incS3) has no result name, so extractor parsed `ComposeResult` as a name with type `None`; code `def compose(self) -> ComposeResult` (app.py:2948). Same type, parser notation. |
| 11 | `taskboard/app.py:4497` — input `echo`: graph `Echo` vs code `strip.Echo` | NT | Same class, module-qualified in code (`strip.Echo`, app.py:4498). |
| 12 | `taskboard/app.py:4497` — output graph `None` vs code `bool` | **DRIFT** | `_commit_when` (app.py:4498) returns `bool`; graph incS1 promises `out: None`. See R-BE-4. |
| 13 | `taskboard/app.py:4684` — output graph `None` vs code `bool` | **DRIFT** | `_apply_cascade` (app.py:4685-4686) returns `bool`; graph incS1/incS3 promises `out: None`. See R-BE-4. |
| 14 | `taskboard/app.py:4546` — parameter `title: str` not in graph | PS | `_outcome` retains `title: str = "Move"` from incS1 (app.py:4547) for existing `title="When"` call sites; incS3 graph dropped it because the body ignores it. Unused, defaulted, no behaviour change. |
| 15 | `taskboard/keymap.py` — `KEYMAP` node without mark | NF | Module-level tuple constant (keymap.py:55), not a function. |
| 16 | `taskboard/strip.py` — `STRIP_MAX_CHARS` node without mark | NF | Module-level int constant (strip.py:37), not a function. |
| 17 | `taskboard/strip.py` — `AddPlan` node without mark | NF | `@dataclass` class (strip.py:70), not a function. |
| 18 | `taskboard/strip.py:250` — output graph `tuple[str, str, Optional[date]]` vs code `tuple[str, str, date | None]` | NT | Same type spelling (`Optional[X]` vs `X | None`). |
| 19 | `taskboard/strip.py:292` — `board` unannotated (graph `Board`) | PS | Annotation-only omission in `echo_add` (strip.py:293), same helper style. |
| 20 | `taskboard/strip.py:292` — `task_or_none` unannotated (graph `Optional[Task]`) | PS | Annotation-only omission in `echo_add`. |
| 21 | `taskboard/modals.py:956` — `marks` unannotated (graph `Optional[object]`) | PS | Predates the batch (base `3e5cfa0` has `marks=None` at the same `TaskModal.__init__`). |
| 22 | `taskboard/modals.py:956` — constructor node: graph `None` vs class `TaskModal` | NT | Constructor `TaskModal.__init__` returns None; graph `out: None` vs class is the known constructor-node notation. |
| 23 | `taskboard/ribbon.py` — `StatusLine` node without mark | NF | `Static` subclass (ribbon.py:92), class not a def; methods marked separately. |
| 24 | `taskboard/ribbon.py:130` — graph input `event` not a parameter of `StatusLine.on_resize` | NT | Rename to `_event` (ribbon.py:131) to mark it unused; same handler argument. |
| 25 | `taskboard/ribbon.py:130` — parameter `_event: None` not in graph | NT | Same rename, other side. |
| 26 | `taskboard/app.py` — `TaskboardApp.CSS` node without mark | NF | Class variable `CSS = """..."""` on `TaskboardApp` (app.py:2803-2805), not a function; marker marks defs only. |
| 27 | `taskboard/app.py:4595` — `plan` unannotated (graph `object`) | PS | Predates the batch: `_cascade_toast(self, task: Task, plan, sd: int = 0)` was already unannotated on base `3e5cfa0` (app.py:4396 there; app.py:4596 here). |

Count check: 28 = 1 INFO + 9 NF + 7 PS + 9 NT + 2 DRIFT.

## Proposed rulings per class

- **R-BE-1 — nine nodes without a mark, accepted (not a function).** `Echo`, `WhenPlan`,
  `AddPlan` are dataclasses; `WhenStripInput`, `WhenStrip`, `StatusLine` are widget
  classes; `KEYMAP` and `STRIP_MAX_CHARS` are constants; `TaskboardApp.CSS` is a class
  attribute. The marker marks functions only (same tool limit as the earlier batches).
  No container error this batch. They are exercised by the increment tests
  (`KEYMAP` TC-6101/6102, `WhenStrip`/`WhenStripInput` TC-6103..6137, `Echo`/`WhenPlan`
  TC-6109/6113/6116/6119..6121, `AddPlan` TC-6149..6154, `STRIP_MAX_CHARS` TC-6127,
  `StatusLine`/`CSS` TC-6181..6219).
- **R-BE-2 — pre-existing signatures / annotation omission, accepted (7).** `marks`
  (modals.py:957) and `plan` (app.py:4596) predate the batch on base `3e5cfa0`; the
  `title` keyword on `_outcome` (app.py:4547) is retained from incS1 for existing
  callers but ignored by the incS3 body as the graph requires; the four unannotated
  `board`/`task_or_none` parameters of `echo_due`/`echo_add` (strip.py:128/293) follow
  the repo's partial-annotation helper convention and the declared types are the
  runtime types. No behaviour difference.
- **R-BE-3 — notation, accepted (9).** Parameter renames `raw`/`text` (clean_line) and
  `_event`/`event` (`StatusLine.on_resize`, `WhenStrip.on_resize` event omitted from
  graph input); qualified `strip.Echo` vs `Echo`; `Optional[date]` vs `date | None`
  (`read_add_line`); the `compose` `out: ComposeResult` bare-token parse; and the
  constructor-node `None` vs `TaskModal` convention. All name the same types/behaviour.
- **R-BE-4 — REAL DRIFT, flag for the conductor (2 findings, one root cause).**
  The proto graphs were written before the E5 fixes. They promise `_commit_when`
  `out: None` and `_apply_cascade` `out: None`; the code returns `bool`:
  - `taskboard/app.py:4498` — `_commit_when(...) -> bool` (report line 4497);
    `True` after a successful set/clear (app.py:4543-4544), `False` on save failure
    after rollback/warn (app.py:4523-4533), and cascade delegates the bool at
    app.py:4504. The caller `_on_when_submitted` (app.py:4457-4460) now closes the
    strip only when it returns `True`, so on a failed save the strip stays open —
    the graph's S1 prose says "when ok is True calls `_commit_when` and closes the
    strip" (app.py:4457-4460).
  - `taskboard/app.py:4685-4686` — `_apply_cascade(...) -> bool` (report line 4684);
    returns `False` on save failure after `restore`/undo pop/warn and `True` on
    success (app.py:4709-4720), which is the LLR-5655.6 rollback path; graph S1/S3
    promise `out: None` with no rollback branch.
  Both changes implement the E5 ruling LLR-5655.6 (added after the proto graphs;
  see `evidence/e5-fixes.md`, GREEN TC-6140) and do not remove any success-path
  behaviour promised by the graphs. Proposed ruling: accept the code and amend the
  two proto graph nodes (`_commit_when`, `_apply_cascade`) to `out: bool` plus the
  save-failure rollback/keep-open path, rather than revert behaviour required by
  LLR-5655.6. If the conductor holds the graphs as the contract, the alternative is
  a graph correction ruling; either way both are flagged for ruling.
- **Container name — no findings this batch.**

Drift count: **2** (both output type mismatches: `_commit_when` at app.py:4498 and
`_apply_cascade` at app.py:4685-4686; report lines 4497 and 4684).

## Conductor rulings (Opus 5.5)

- **R-BE-1..4, accepted as the worker proposed them:**
  - not a function: the marker marks only functions, a tool limit;
  - pre-existing signatures;
  - notation;
  - layered info.
- **R-BE-5, the two "REAL DRIFT" lines, accepted. Not drift.**
  - `_commit_when` (app.py:4498) and `_apply_cascade` (app.py:4685) return `bool` where the E2 graphs
    wrote `None`.
  - Both changed at E5, under R-E5-1 and LLR-5655.6. The return value tells the caller that the
    board save failed, so the strip stays open and the rollback runs.
  - The graphs are the E2 design record and predate E5. No behaviour the graph promised is missing.
