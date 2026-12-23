# Requirements — inc12A (batch 2026-12-23-batch-01)

Gantt (`3`) `Tab` layout toggle (`Stages` ↔ `Tasks` all-projects view), subtle unstaged/stages
header cues, sticky session posture with clean selection and focus handoff, and updated keybar,
`?` Help, `ctrl+p` Palette, and `README.md` (`US-6201`, `I-12-1`, `I-12-2`).

Base commit: `main` `588823e`. Examples: `inc12A/examples/examples.json` (computed by
`inc12A/examples/compute_examples.py` directly against the live codebase).

## User stories

- **US-6201** — Gantt (`3`) `Tab` toggle (`Stages` ↔ `Tasks` all-projects view): as the
  owner, when any project on my board has stages, I can press `Tab` in Gantt (`3`) to flip
  between Stage Gantt (default) and the classic all-projects Task Gantt (showing every staged
  and unstaged project plus Inbox, with `F` cycling all projects), and see a subtle header
  cue telling me how many unstaged projects exist and that `⇥` switches modes.

## Canon rows amended

| Canon id | How inc12A amends it |
|---|---|
| `LLR-202.2` | `Key("tab", "⇥", "toggle_presentation", "Layout")` expands `views` from `("kanban", "focus", "swimlanes")` to `("kanban", "focus", "swimlanes", "gantt")`, adding `⇥ Layout` to Gantt's keybar, `?` Help, and live `ctrl+p` rows (`len(KEYMAP)` unchanged at 78). |
| `LLR-5721.4` | Gantt (`3`) renders `stage_gantt` when `gantt_presentation == "stages"` (default) and a staged project is in scope, and renders classic `render_gantt` (all staged + unstaged projects + Inbox) when `gantt_presentation == "tasks"`. |
| `LLR-5727.1` | `TaskboardApp._stage_scope()` returns `None` when `gantt_presentation == "tasks"`, suspending stage-mode selection and routing `F`, `Esc`, and cursor navigation to the classic all-projects Gantt. |
| `LLR-5727.2` | In Gantt (`3`) with `gantt_presentation == "tasks"`, `F` (`action_focus_cycle`) cycles every visible project on the board (staged and unstaged) and `None`, rather than staged projects only. |
| `LLR-5721.1` | Unfocused `stage_gantt` appends ` · <N> without stages (⇥ all)` after `◆ GANTT · STAGES` when `N > 0` unarchived projects have no stages and room permits, preserving the title substring and right summary suffix verbatim. |

## High-level requirements

- **HLR-6201 — Ubiquitous (US-6201).** The system shall scope `Key("tab", "⇥",
  "toggle_presentation", "Layout")` to `("kanban", "focus", "swimlanes", "gantt")` in
  `keymap.KEYMAP` without changing `len(KEYMAP)` (78) or the `?` Global line, and document
  Gantt layout cycling in `README.md`.
  - Threshold: `tab.views == ("kanban", "focus", "swimlanes", "gantt")`; `⇥` present in
    `bar_keys("gantt")` and live in `palette_rows("gantt")`; `len(KEYMAP) == 78`;
    `README.md` `Tab` row names `gantt`.
  - *NC:* omit `"gantt"` from `tab.views`, add a duplicate `tab` row, or leave `README.md`
    claiming `Tab` only cycles kanban, focus, and lanes: RED. (AT-6201)
- **HLR-6202 — Event (US-6201).** When `Tab` (`action_toggle_presentation`) is pressed in
  Gantt (`3`), the system shall cycle `TaskboardApp.gantt_presentation` between `"stages"`
  (default) and `"tasks"` whenever the board in scope holds at least one unarchived staged
  project, preserving project/task context across the switch and clearing an unstaged focus
  when returning to `"stages"`; if no unarchived project on the board has stages, then the
  system shall keep `gantt_presentation == "stages"` and report a plain status-line outcome
  without adding any new `.notify(...)` call site in `app.py`.
  - Threshold: `Tab` toggles `"stages" → "tasks" → "stages"` on a mixed board (staged +
    unstaged projects); unstaged projects and Inbox appear in `"tasks"` mode; `F` cycles all
    visible projects in `"tasks"` mode; `Esc` clears search/focus without snapping back to
    `"stages"`; on an unstaged-only board, `Tab` keeps `gantt_presentation == "stages"` and
    writes `examples.json["empty_stages_outcome"]` to `#statusline`.
  - *NC:* leave `gantt_presentation` stuck on `"tasks"` on a stageless board, refuse to
    return to `"stages"` when focused on an unstaged project, or snap back to `"stages"` on
    `Esc`: RED. (AT-6202)
- **HLR-6203 — Event (US-6201).** When rendering Gantt (`3`) via `views.render_view`, the
  system shall dispatch to classic `render_gantt` (showing every staged and unstaged project
  plus Inbox) when `gantt_presentation == "tasks"`, preserve exact pre-Batch-12 `stage_gantt`
  and `render_gantt` byte-identity when `gantt_presentation == "stages"` and no unstaged cue
  applies, and paint subtle dim mode cues when room permits without clipping right-hand
  summaries or overflowing terminal width `w`.
  - Threshold: mixed board in `"stages"` shows `· <N> without stages (⇥ all)` when unfocused
    and wide enough, sheds cleanly when narrow, and omits cue when `N == 0` or focused; mixed
    board in `"tasks"` shows `· all projects (⇥ stages)` when unfocused (or `· ⇥ stages` when
    focused) and omits cue when no staged project exists; all rows satisfy `vis(row) <= w`.
  - *NC:* clip right-hand summary text to fit the cue, emit the cue on a board with zero
    unstaged projects (in `"stages"`) or zero staged projects (in `"tasks"`), or omit unstaged
    projects in `"tasks"` mode: RED. (AT-6203)
- **HLR-6204 — Event (US-6201).** While Gantt (`3`) is in `"tasks"` mode on a mixed board
  (including inside a `#` multi-board tag lens), the system shall suspend stage-only actions
  (`stage_move`, `stage_sel`), keep normal task cursor movement, `F` focus cycling across all
  visible projects, `D` Project Info, `r` Postmortem (on staged projects), and `ctrl+p`
  `Layout` working seamlessly, and pass `test_colour_budget_app` across both `"stages"` and
  `"tasks"` Gantt modes.
  - Threshold: `TaskboardApp._stage_scope()` is `None` in `"tasks"` mode; `action_cursor`
    walks classic Gantt tasks; `ctrl+p` choosing `Layout` in Gantt toggles modes identically
    to `Tab`; `#` tag lens with mixed staged/unstaged boards toggles cleanly; all 9 law guards
    (including `test_colour_budget_app` with `18` view/presentation pairs) pass.
  - *NC:* leave `stage_sel` stale in `"tasks"` mode, fail `ctrl+p` `Layout` in Gantt, or
    crash `test_colour_budget_app.py::presentations()` when inspecting `action_toggle_presentation`:
    RED. (AT-6204)

## Low-level requirements

- **LLR-6201.1 — Ubiquitous (HLR-6201).** `keymap.KEYMAP` shall declare the `tab` (`⇥`,
  `toggle_presentation`, `Layout`) row with `views=("kanban", "focus", "swimlanes", "gantt")`,
  `bar=True`, `primary=True`, `priority=True`, `group="nav"`, `words=("tab",)`, keeping
  `len(KEYMAP) == 78`.
  - Threshold: exact field match on `tab` row; `⇥` in `bar_keys("gantt")`; `⇥  Layout` in
    live prefix of `palette_rows("gantt")`; `works_in(tab)` equals
    `examples.json["seat"]["works_in_after"]`.
  - *NC:* omit `"gantt"` from `tab.views` or change `len(KEYMAP)`: RED. (TC-8001)
- **LLR-6201.2 — Ubiquitous (HLR-6201).** `README.md` shall update the `| \`Tab\` |` row in
  `## Keys` to name `gantt` alongside `kanban`, `focus`, and `lanes`, and pass
  `tests/test_readme.py`.
  - Threshold: `| \`Tab\` |` line in `README.md` contains `"gantt"` and `"kanban"`;
    `tests/test_readme.py` passes.
  - *NC:* leave `| \`Tab\` |` omitting `gantt`: RED. (TC-8002)
- **LLR-6202.1 — Event (HLR-6202).** `TaskboardApp` shall initialize
  `self.gantt_presentation = "stages"`. When `action_toggle_presentation` runs in `"gantt"`
  on a board where `views_stage_scope(self.board, None, self.show_archived, date.today())` is
  not `None`, it shall cycle `self.gantt_presentation` through `modes = ("stages", "tasks")`
  and call `self.refresh_view()`.
  - Threshold: first `Tab` sets `gantt_presentation == "tasks"` and paints all projects
    (staged + unstaged + Inbox); second `Tab` sets `gantt_presentation == "stages"` and
    returns to Stage Gantt; `Esc` leaves `gantt_presentation == "tasks"` intact.
  - *NC:* omit `modes = ("stages", "tasks")`, fail to toggle back to `"stages"`, or reset
    `gantt_presentation` on `Esc`: RED. (TC-8003)
- **LLR-6202.2 — Unwanted behaviour (HLR-6202).** If `action_toggle_presentation` runs in
  `"gantt"` while `views_stage_scope(self.board, None, self.show_archived, date.today())` is
  `None` (no unarchived staged project on the board), then the system shall keep
  `self.gantt_presentation == "stages"` and emit `self.say_outcome(examples.json["empty_stages_outcome"],
  undo=False)` without calling `self.notify`.
  - Threshold: `gantt_presentation` stays `"stages"`, status line shows
    `"No project has stages yet — press p in Kanban to plan stages."`, and `app.py` `.notify`
    call-site census is unchanged.
  - *NC:* flip `gantt_presentation` to `"tasks"` on a stageless board or add a `.notify` call
    site: RED. (TC-8004)
- **LLR-6202.3 — Event (HLR-6202).** When `Tab` switches `"stages" → "tasks"` while
  `selected_task_id` is `None` and `stage_sel` names a project (`("stage", pid, _)` or
  `("entry", pid, _)`), `action_toggle_presentation` shall select that project's first visible
  task if one exists; when `Tab` switches `"tasks" → "stages"`, if `focused_project_id` names
  an unstaged project, it shall clear `focused_project_id = None`, and if `selected_task_id`
  belongs to a staged project, it shall seed `stage_sel = ("task", selected_task_id)`.
  - Threshold: focusing an unstaged project in `"tasks"` and pressing `Tab` opens Stage Gantt
    (`focused_project_id is None`, `"◆ GANTT · STAGES"` painted); switching from a stage row
    to `"tasks"` selects a task of that same project.
  - *NC:* remain trapped in classic Gantt when pressing `Tab` while focused on an unstaged
    project: RED. (TC-8005)
- **LLR-6203.1 — Event (HLR-6203).** `views.render_view(..., gantt_presentation: str = "stages")`
  shall bypass `_stage_scope` / `stage_gantt` when `gantt_presentation == "tasks"` and call
  `render_gantt(..., staged_hint=has_staged)` where `has_staged` is `any(not p.archived and
  models.project_stages(p) for p in board.projects)`; when `gantt_presentation == "stages"`,
  it shall preserve the existing `_stage_scope` dispatch verbatim.
  - Threshold: mixed board with `gantt_presentation="tasks"` paints staged project, unstaged
    project, and Inbox (`"◆ GANTT · STAGES"` absent); default `gantt_presentation="stages"`
    paints `"◆ GANTT · STAGES"`; stageless board produces byte-identical output for both
    values.
  - *NC:* ignore `gantt_presentation="tasks"` or alter stageless-board bytes: RED. (TC-8006)
- **LLR-6203.2 — Event (HLR-6203).** In `views.stage_gantt`, when `scope.focused is None` and
  `unstaged_n = sum(1 for p in board.projects if not p.archived and not models.project_stages(p))`
  is positive, the header shall append `c(f" · {unstaged_n} without stages (⇥ all)", "mut")`
  after `title` if and only if `vis(title) + len(cue) + vis(right) + 2 <= w`; when
  `unstaged_n == 0` or `scope.focused is not None` or width is insufficient, it shall omit
  the cue while preserving `title` and `right` verbatim.
  - Threshold: mixed board at `w=194` and `w=118` paints `· 2 without stages (⇥ all)` and
    still ends with `right`; narrow width where `cue` would crowd `right` omits `cue` and
    keeps `right` unclipped; focused view and all-staged board omit `cue`.
  - *NC:* show cue when `unstaged_n == 0`, show cue when focused, or clip `right`: RED.
    (TC-8007)
- **LLR-6203.3 — Event (HLR-6203).** In `views.render_gantt` / `_gantt_frame`, when
  `staged_hint=True`, the header shall append `c(" · all projects (⇥ stages)", "mut")` (when
  `focus is None`) or `c(" · ⇥ stages", "mut")` (when `focus is not None`) after `title` if
  and only if it fits beside `right` with at least 2 spaces of separation; when
  `staged_hint=False`, header bytes shall be 100% identical to `main` `588823e`.
  - Threshold: `staged_hint=True` at `w=118` shows `· all projects (⇥ stages)` (unfocused) and
    `· ⇥ stages` (focused); `staged_hint=False` matches baseline SHA-256 identically; narrow
    widths shed the cue cleanly without clipping `right`.
  - *NC:* paint `⇥ stages` when `staged_hint=False` or overflow width `w`: RED. (TC-8008)
- **LLR-6204.1 — Event (HLR-6204).** While `view_mode == "gantt"` and
  `gantt_presentation == "tasks"`, `TaskboardApp._stage_scope()` shall return `None`,
  `action_focus_cycle` (`F`) shall cycle all visible projects (staged and unstaged) and
  `None`, `action_cursor` shall move across classic Gantt tasks, `stage_move` (`<`/`>`) shall
  refuse cleanly without mutating `Task.stage`, and `ctrl+p` executing `"toggle_presentation"`
  in Gantt shall toggle `gantt_presentation` identically to pressing `Tab`.
  - Threshold: `F` reaches unstaged projects in `"tasks"` mode; `↓`/`↑` changes
    `selected_task_id` across unstaged tasks; `>` leaves `task.stage` unchanged; `palette_run("toggle_presentation")`
    flips `"stages" ↔ "tasks"`.
  - *NC:* restrict `F` to staged projects in `"tasks"` mode or fail `palette_run("toggle_presentation")`
    in Gantt: RED. (TC-8009)
- **LLR-6204.2 — Event (HLR-6204).** Inside a `#` multi-board tag lens whose boards hold a
  mix of staged and unstaged projects, pressing `Tab` in Gantt (`3`) shall switch between
  Stage Gantt (staged projects in lens) and Classic Task Gantt (all projects in lens, staged
  and unstaged), keeping the active lens intact.
  - Threshold: in a `#` lens containing 1 staged board and 1 unstaged board, `Tab` switches to
    `"tasks"` showing both boards' projects while `app.lens_tag` remains set; second `Tab`
    returns to Stage Gantt.
  - *NC:* drop the active `#` lens on `Tab` or hide the unstaged board's project in `"tasks"`
    mode: RED. (TC-8010)

## Vertical slice (3 source files, ≤ 4 cap, plus README.md)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/keymap.py` | Expand `Key("tab", "⇥", "toggle_presentation", "Layout")` `views` to `("kanban", "focus", "swimlanes", "gantt")`. | `HLR-6201`, `LLR-6201.1` |
| 2 | `taskboard/views.py` | Add `gantt_presentation: str = "stages"` to `render_view`, `staged_hint: bool = False` to `render_gantt` / `_gantt_frame`, and subtle dim unstaged/stages header cues in `stage_gantt` and `_gantt_frame`. | `HLR-6203`, `LLR-6203.1`–`.3` |
| 3 | `taskboard/app.py` | Add `self.gantt_presentation = "stages"`, guard `_stage_scope()` when `gantt_presentation == "tasks"`, add `"gantt"` branch (`modes = ("stages", "tasks")`) with stageless-board notice + selection/focus handoff in `action_toggle_presentation`, and forward `gantt_presentation` in `refresh_view`. | `HLR-6202`, `HLR-6204`, `LLR-6202.1`–`.3`, `LLR-6204.1`–`.2` |
| doc | `README.md` | Update `\| \`Tab\` \|` row to mention `gantt`. | `LLR-6201.2` |

## Counts

- User stories: 1 (`US-6201`)
- High-level requirements: 4 (`HLR-6201`–`HLR-6204`)
- Low-level requirements: 10 (`LLR-6201.1`–`LLR-6204.2`)
- Total active requirements: 14 (0 withdrawn)
- Source files in slice: 3 (`taskboard/keymap.py`, `taskboard/views.py`, `taskboard/app.py`) + `README.md`
