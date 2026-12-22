# Requirements — inc11B (batch 2026-12-22-batch-01)

Key seat `D` (`Project info`) in `keymap.py` and `README.md`, subtle dim `· info` indicators
in Kanban, Gantt, and Stage Gantt project headers (`views.py`), `P` list `D` binding and
`· info` / `· INFO↑` row badges (`modals.py`), and `TaskboardApp` seat/palette wiring (`app.py`)
for Batch 11 (`US-6102`, `I-11-4`).

Base commit: `main` `1bf4ae8` (stacked on `inc11A` `f67260d`). Examples:
`inc11B/examples/examples.json` (computed by `inc11B/examples/compute_examples.py` directly
from the live codebase).

## User stories

- **US-6102** — Key seat `D`, subtle `· info` indicators, and `P` list affordances: as the
  owner, `D` (`Project info`) is discoverable in `?`, `ctrl+p`, `README.md`, and `P`, and
  projects with Project Info display a subtle `· info` indicator on Kanban and Gantt/Stage
  Gantt headers without cluttering projects that have none.

## Canon rows amended

| Canon id | How inc11B amends it |
|---|---|
| `LLR-1603.2` | `?` Global line lists `D Project info` immediately after `r Postmortem` on Kanban and Gantt (omitted on other views, matching `r Postmortem`'s scoping). |
| `LLR-5971.4` | `ProjectPicker`'s two-line title adds `D info` after `r postmortem` and keeps `esc close` visible inside the box. |
| `LLR-5972.1` | `KEYMAP` adds `D Project info` right after `r Postmortem` (`bar=False`, `views=("kanban", "gantt")`, `also="the P list"`), updating the seat row count by +1. |
| `LLR-5101.1` | Kanban `band_rule_facts` inserts ` · info` for projects with `project_has_info(p)` only when it neither alters the milestone run nor overflows `w`, leaving projects without Project Info unchanged. |

## High-level requirements

- **HLR-6110 — Ubiquitous (US-6102).** The system shall seat `D` (`Project info`) in
  `keymap.KEYMAP` immediately after `r Postmortem` (`bar=False`, `views=("kanban", "gantt")`,
  `also="the P list"`, English search words) and document `D` in `README.md`.
  - Threshold: `KEYMAP` index of `project_info` equals `postmortem` index + 1; `bar` is
    `False`; `views == ("kanban", "gantt")`; `also == "the P list"`; `D Project info` appears
    on the `?` Global line in Kanban/Gantt and in `ctrl+p` search for `"project info"`,
    `"dossier"`, `"brief"`, `"links"`, `"wiki"`; `README.md` contains a `| \`D\` |` row.
  - *NC:* put `D` on the key bar (`bar=True`), omit `also="the P list"`, omit `README.md` row,
    or add non-English search words: RED. (AT-6110)
- **HLR-6111 — Event (US-6102).** When rendering Kanban (`grouped`), Gantt, or Stage Gantt
  headers for a project with `project_has_info(p) == True`, the system shall display a subtle
  dim `· info` (or compact `info` in Gantt group labels) indicator when room permits without
  displacing milestones or clipping project names/counts, and shall render zero indicator for
  projects where `project_has_info(p) == False`.
  - Threshold: exact agreement with `examples.json["indicators"]` across wide (`194`, `118`)
    and narrow (`80`) widths; projects without Project Info match baseline frames 100%
    character-for-character; Kanban band milestone runs never shorten when `· info` is shown.
  - *NC:* show `· info` on an empty-info project, clip milestones to show `· info`, or overflow
    `width` / `label_w`: RED. (AT-6111)
- **HLR-6112 — Event (US-6102).** When `ProjectPicker` (`P`) opens, the system shall bind `D`
  to open Project Info for the highlighted project, display `D info` in its two-line header,
  and append `· info` (accent) on projects with Project Info or `· INFO↑` (amber) on projects
  without Project Info that hold a legacy `"INFO"` task.
  - Threshold: `D` is in `ProjectPicker.BINDINGS`; header contains `D info` and `esc close`;
    row text matches `examples.json["picker_rows"]` for populated, legacy-INFO, and empty
    projects with zero markup-parser calls.
  - *NC:* omit `D` binding, omit `D info` from header, show `INFO↑` when Project Info is
    already populated, or pass raw user text through markup: RED. (AT-6112)
- **HLR-6113 — Event (US-6102).** When `D` (or `ctrl+p` `Project info`) is invoked on the app,
  the system shall resolve the focused project (else the selected task's project) on Kanban or
  Gantt, forward `ctrl+p` `project_info` over `ProjectPicker` to `ProjectPicker.action_project_info`,
  and refuse with a warning toast (`markup=False`) when invoked on another view, in a lens, or
  with no project context.
  - Threshold: `TaskboardApp` exposes `action_project_info` and `open_project_info`;
    Kanban/Gantt with focused project or selected task calls `open_project_info(pid, from_list=False)`;
    `P` + `D` or `ctrl+p` over `P` calls `open_project_info(pid, from_list=True)`;
    Agenda (`2`) or Inbox task refuses with warning notice and never calls `open_project_info`.
  - *NC:* fail to resolve selected task's project when `focused_project_id is None`, ignore
    `palette_run("project_info")` over `ProjectPicker`, or call `open_project_info` from
    Agenda: RED. (AT-6113)

## Low-level requirements

- **LLR-6110.1 — Ubiquitous (HLR-6110).** `keymap.KEYMAP` shall contain
  `Key("D", "D", "project_info", "Project info", group="misc", bar=False, views=("kanban",
  "gantt"), also="the P list", words=("dossier", "brief", "notes", "links", "info", "wiki"))`
  immediately following the `r` (`postmortem`) entry.
  - Threshold: exact field equality on the `KEYMAP` entry and index immediately after `postmortem`;
    `D` absent from `bar_keys(v)` for all `v in VIEWS`; `D Project info` in `global_keys("kanban")`
    and `global_keys("gantt")` and absent from `global_keys("agenda")`.
  - *NC:* set `bar=True`, wrong `views`, or misplace relative to `postmortem`: RED. (TC-7850)
- **LLR-6110.2 — Ubiquitous (HLR-6110).** `README.md` shall document `D` (`Project info`) in
  its `## Keys` table immediately after `r` (`Postmortem`) using English prose and zero home
  paths.
  - Threshold: `| \`D\` | Project info |` line present in `README.md` immediately after the
    `| \`r\` | Postmortem |` row; `tests/test_readme.py` passes.
  - *NC:* omit the `D` row from `README.md`: RED. (TC-7851)
- **LLR-6111.1 — Event (HLR-6111).** When `views.band_rule_facts(board, band, today,
  show_archived, w)` builds a Kanban `grouped` project band rule, it shall include
  `(" · info", "mut")` after the open/high counts when `project_has_info(band.project)` is
  `True` and including it leaves the milestone run unchanged and total visible width `<= w`;
  when `project_has_info(band.project)` is `False`, it shall emit the exact pre-Batch-11 facts.
  - Threshold: populated band at `w=194` and `w=118` contains ` · info` with unchanged milestone
    run and `sum(vis) <= w`; narrow band where ` · info` would drop a milestone omits ` · info`
    and preserves the milestone; empty-info project omits ` · info`.
  - *NC:* show ` · info` on empty-info project, shorten milestones, or exceed `w`: RED. (TC-7852)
- **LLR-6111.2 — Event (HLR-6111).** When `views._gantt_group_label(g, label_w, paged,
  lens_board=...)` formats a Gantt project header with `project_has_info(g.project) == True`
  and `label_w >= 26`, it shall append a dim `"info"` bit at lowest retention priority (shed
  before `✓n`, `▲n`, and `N` when narrow) while keeping exact visible width `label_w`.
  - Threshold: visible width `== label_w` for `label_w in (30, 26, 20, 14)`; `"info"` present
    at `label_w=30` when name fits, shed cleanly when tight, absent when `project_has_info` is
    `False`.
  - *NC:* overflow `label_w`, shed `▲n` before `info`, or paint `info` on empty project: RED.
    (TC-7853)
- **LLR-6111.3 — Event (HLR-6111).** When `views._stage_gantt_rows(...)` formats a Stage Gantt
  project span row with `project_has_info(p) == True`, it shall append `c(" · info", "mut")`
  after the project name only when `vis(p.name) + 7 <= lw - 2 - vis(tail_plain)` (never
  truncating the name or `▲blocked`/`✓hidden` counts), and omit it otherwise or when
  `project_has_info(p)` is `False`.
  - Threshold: `stage_gantt` at `w=194` shows `· info` on short populated project name and
    omits it on empty project or long name where it would truncate; every frame row keeps exact
    width `w`.
  - *NC:* truncate project name to fit `· info` or show `· info` on empty project: RED.
    (TC-7854)
- **LLR-6112.1 — Ubiquitous (HLR-6112).** `modals.ProjectPicker` shall bind `D` to
  `action_project_info`, render `D info` in its two-line `.modal-title` after `r postmortem`,
  and invoke `self.app.open_project_info(proj.id, from_list=True)` for the highlighted project
  (no-op if none).
  - Threshold: `D` binding present in `ProjectPicker.BINDINGS`; title text includes
    `r postmortem · D info · esc close`; pressing `D` calls `open_project_info(proj.id,
    from_list=True)`.
  - *NC:* missing `D` binding, missing `D info` in title, or wrong `from_list` flag: RED.
    (TC-7855)
- **LLR-6112.2 — Event (HLR-6112).** When `ProjectPicker._project_line(p)` renders a project
  row, it shall append `"  ·  info"` (accent) when `project_has_info(p)` is `True`, else
  `"  ·  INFO↑"` (amber `soon`) when `find_info_tasks(self.board, p.id)` is non-empty, else
  append nothing, using plain `Text.append` (never a markup parser).
  - Threshold: exact match against `examples.json["picker_rows"]` for populated project (even
    when it also has an `"INFO"` task — `· info` wins), empty project with `"INFO"` task
    (`· INFO↑`), and empty project without `"INFO"` task (unchanged).
  - *NC:* show `INFO↑` on populated project or on empty project with no `"INFO"` task: RED.
    (TC-7856)
- **LLR-6113.1 — Event (HLR-6113).** When `TaskboardApp.action_project_info` runs on Kanban or
  Gantt (outside a lens), it shall target `self.focused_project_id` if set, else the selected
  task's `project_id`, and call `self.open_project_info(pid, from_list=False)`; if invoked on
  another view, in a lens, or with no project resolved, then it shall emit a warning toast
  (`markup=False`) and never call `open_project_info`.
  - Threshold: exact dispatch on Kanban focused, Kanban selected task, Gantt selected task;
    warning refusal on Agenda (`2`), Inbox task (`project_id=None`), and active tag lens.
  - *NC:* skip selected-task fallback when `focused_project_id is None` or open from Agenda:
    RED. (TC-7857)
- **LLR-6113.2 — Event (HLR-6113).** When `TaskboardApp.palette_run("project_info")` runs
  while `ProjectPicker` is the active screen, it shall delegate to
  `self.screen.action_project_info()` (calling `open_project_info(pid, from_list=True)`).
  - Threshold: `ctrl+p` choosing `Project info` while `P` is open calls
    `open_project_info(highlighted_id, from_list=True)`.
  - *NC:* refuse `project_info` over `ProjectPicker` as an unsupported modal: RED. (TC-7858)

## Vertical slice (4 source files, ≤ 4 cap, plus README.md)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/keymap.py` | Seat `Key("D", "D", "project_info", "Project info", ...)` after `r Postmortem`. | `HLR-6110`, `LLR-6110.1` |
| 2 | `taskboard/views.py` | Subtle dim `· info` indicator in Kanban `band_rule_facts`, Gantt `_gantt_group_label`, and Stage Gantt `_stage_gantt_rows` using `models.project_has_info`. | `HLR-6111`, `LLR-6111.1`–`.3` |
| 3 | `taskboard/modals.py` | `ProjectPicker`: `D` binding, `D info` in two-line title, `action_project_info`, and `· info` / `· INFO↑` row badges using `project_has_info` and `find_info_tasks`. | `HLR-6112`, `LLR-6112.1`–`.2` |
| 4 | `taskboard/app.py` | `action_project_info`, `open_project_info` seam (upgraded with live drawer in `inc11C`), and `palette_run` forwarding over `ProjectPicker`. | `HLR-6113`, `LLR-6113.1`–`.2` |
| doc | `README.md` | Add `\| \`D\` \| Project info \|` row immediately after `r` Postmortem. | `LLR-6110.2` |

## Counts

- User stories: 1 (`US-6102`)
- High-level requirements: 4 (`HLR-6110`–`HLR-6113`)
- Low-level requirements: 9 (`LLR-6110.1`–`LLR-6113.2`)
- Total active requirements: 13 (0 withdrawn)
- Source files in slice: 4 (`taskboard/keymap.py`, `taskboard/views.py`, `taskboard/modals.py`, `taskboard/app.py`) + `README.md`
