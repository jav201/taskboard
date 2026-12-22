# Commission — batch 2026-12-22-batch-01 (batch 11: Project Info)

**Status:** approved by the owner on 2026-12-22 (`evidence/owner-verdict.json`, prototype round `2026-12-22-project-info-round-1`).
- **Branch:** `feat/ux-a-batch11-project-info`, opened at `main` `1bf4ae8` (Batch 10 merged, PR #16).
- **Prototype round verdict (all 8 choices approved unanimously):**
  1. **View variant:** **Variant A · Side Drawer + Split Editor** — right-docked panel (`68` cols at `>= 145`, `56` cols at `120..144`, full-width `.-full` hiding `#viewport` below `120`, matching `y` Tray's `PANEL_SIDE_MIN = 120`) so the live Kanban/Gantt board stays visible beside Project Info; `e` opens the split `InkArea` editor modal (`alt+1..6`, `alt+0`, `alt+c`, `@mentions`, live preview, URLs, Images `alt+i`, `alt+s` save).
  2. **Opening key:** **`D`** — `Project info` (`bar=False`, `views=("kanban", "gantt")`, `also="the P list"`, `words=("dossier", "brief", "notes", "links", "info", "wiki")`), seated immediately after `r Postmortem` on the `?` Global line, in `ctrl+p`, and in `README.md`.
  3. **Project-band indicator:** **Candidate 1 — dim `"· info"`** shown **only** when a project has non-empty Project Info (0 clutter on projects without Project Info), in Kanban `grouped` band rules (shedding cleanly before milestones when narrow), Gantt / Stage Gantt project headers, and `P` list (`· info` / `· INFO↑`).
  4. **Legacy `"INFO"` task migration:** subtle amber banner inside Project Info when a non-archived task matches `^\s*(?:project\s+)?info\b` (case-insensitive) and holds notes, URLs, or images; `M` opens `MigrateInfoModal` previewing lines/URLs/images with direct keys **`a` Move & archive (recommended)**, **`k` Move & keep**, and **`esc` Cancel**, reversible with **`u` undo**; plus an on-demand `ctrl+p` command (*"Move task into Project info"*) so any selected task can be migrated regardless of title.
  5. **HTML reports (`H` & `x`):** include Project Info in **both** — `<section id="s-project-info">` in `H` Workspace Report (with `'project-info'` filter toggle, multi-project filtering, and *"Download this view"* parity) AND a compact **Project brief** block at the top of each project slide in `x` Board Deck.
  6. **HTML images:** embed local PNG/JPG/GIF/WEBP/BMP files inline as `data:image/<mime>;base64,...` with prudent size caps (**2 MiB per image**, **10 MiB total embedded per report**) and safe text fallback when missing/unreadable/over-cap — 100% offline, zero local filesystem path leaks.
  7. **In-view shortcuts & `P` list:** inside Project Info, `1..9` opens the Nth URL (`o` opens all URLs), `O` opens all images raw, `e` edits, `M` migrates detected `"INFO"` task, `esc` / `D` closes; in `P` (`ProjectPicker`), `D` opens Project Info consistently with Kanban and Gantt.
  8. **Next step:** open Batch 11 (`E0` + `inc11A E1-E2`) following full `dev-flow`.

## Stories

- **US-6101, inc11A — Project Info data model, persistence, migration engine, and cross-board image carry.** As the owner, each project persists rich notes, URLs, and images safely alongside existing project fields without altering JSON bytes for projects with no Project Info, provides total helpers to detect and migrate legacy `"INFO"` tasks (with deduplication and archive/keep control), and carries project-owned images safely when moving a project between boards.
- **US-6102, inc11B — Key seat `D`, subtle `· info` indicators, and `P` list affordances.** As the owner, `D` (`Project info`) is discoverable in `?`, `ctrl+p`, `README.md`, and `P`, and projects with Project Info display a subtle `· info` indicator on Kanban and Gantt/Stage Gantt headers without cluttering projects that have none.
- **US-6103, inc11C — Variant A Side Drawer, split `InkArea` editor, migration modal, quick-open, and `u` undo.** As the owner, pressing `D` opens a right-docked Project Info drawer beside the live board (`>= 120` cols; full-width below `120`) displaying ink-highlighted notes, `@mentions`, numbered quick-open links (`1..9` / `o`), inline image previews (`O` raw open), an `e` split `InkArea` editor (`alt+1..6`, `@mentions`, `alt+i` paste, `alt+s` save), an `M` migration confirmation modal (`a` archive / `k` keep) plus an on-demand `ctrl+p` migration action for any selected task, with atomic saves and full `u` undo.
- **US-6104, inc11D — Project Info in `H` Workspace Report and `x` Board Deck (offline).** As the owner, `H` workspace reports render a filterable Project Info section (honoured by project filters and *"Download this view"*) and `x` board decks render a Project Brief at the top of each project slide, with ink highlights, `@mentions`, clickable links, and size-capped inline data-URI images that keep both exports 100% offline and free of local path leaks.

## Increments (`inc11A → inc11B → inc11C → inc11D`)

| Inc | Scope | Source files (strictly ≤ 4) |
|---|---|---|
| **inc11A** | `Project` `notes`/`urls`/`images` fields & omit-when-empty serialization; total pure helpers (`project_has_info`, `find_info_tasks`, `migrate_task_to_project_info`, `project_image_dir`); `boards.py` cross-board `move_project` image folder & refusal carry | `taskboard/models.py`, `taskboard/boards.py` *(2 source files)* |
| **inc11B** | Key seat `D` (`Project info`) in `keymap.py` + `README.md`; subtle `· info` band indicators in Kanban, Gantt & Stage Gantt (`views.py`); `P` list `D` binding, header, and `· info` / `· INFO↑` badges (`modals.py`); `action_project_info` / `open_project_info` / `palette_run` seam (`app.py`, required by `test_keymap.py`) | `taskboard/keymap.py`, `taskboard/views.py`, `taskboard/modals.py`, `taskboard/app.py` *(+ `README.md`)* *(4 source files)* |
| **inc11C** | New `taskboard/project_info_view.py` (`ProjectInfoDrawer`, `ProjectInfoEditModal`, `MigrateInfoModal`); wire `D` / `e` / `1..9` / `o` / `O` / `M` / `esc` / `u` undo / `ctrl+p` task migration in `app.py` + `taskboard.tcss` | `taskboard/project_info_view.py`, `taskboard/app.py`, `taskboard/taskboard.tcss` *(3 source files)* |
| **inc11D** | `report_html.extract` project info + size-capped offline data-URI image embedding (`2 MiB`/image, `10 MiB`/report, zero local path leaks); `<section id="s-project-info">` + filter toggle + download parity in `report_workspace.py`; Project Brief block on project slides in `report_deck.py` | `taskboard/report_html.py`, `taskboard/report_workspace.py`, `taskboard/report_deck.py` *(3 source files)* |

## Rules carried from batches 5–10

- Full `dev-flow` per increment (`E1 → E2 → E3 where shared/I/O → E4 RED ∥ build → GREEN + mutants → E5 review + all 9 law guards + privacy sweep + trace_check`).
- Test only touched suites + the 9 law guards per increment; run the full suite once at batch end.
- `HOME` is always a fresh temp directory and `NO_COLOR` is unset; `~/.taskboard` and the OS clipboard are never touched.
- Strictly English in code, tests, commits, UI copy, and `.dev-flow` records; zero personal identity or local home paths in any file or commit.
- Neutral commit author/committer (`jav201 <46639531+jav201@users.noreply.github.com>`).

## ID allocation

- **inc11A:** `US-6101`, `HLR-6101..6105`, `LLR-6101.1..6105.x`, `TC-7801..7849`, `AT-6101..6105`.
- **inc11B:** `US-6102`, `HLR-6110..6114`, `LLR-6110.1..6114.x`, `TC-7850..7899`, `AT-6110..6114`.
- **inc11C:** `US-6103`, `HLR-6120..6128`, `LLR-6120.1..6128.x`, `TC-7900..7959`, `AT-6120..6128`.
- **inc11D:** `US-6104`, `HLR-6130..6135`, `LLR-6130.1..6135.x`, `TC-7960..7999`, `AT-6130..6135`.
