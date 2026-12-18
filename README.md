<p align="center">
  <img src="docs/taskboard-logo.gif" width="168" alt="taskboard animated pixel-art mascot — a slate-teal clipboard running forward with glasses, yellow pencil, and mint checkmark" />
</p>

<h1 align="center">taskboard</h1>

<p align="center">
  <strong>One local JSON file. Ten live terminal views. Zero browser tabs.</strong><br />
  A frameless desktop-widget task board with working-day Gantt schedules, critical-chain cascades, quick capture, shared-folder team sync, and offline HTML decks.
</p>

<p align="center">
  <a href="https://github.com/jav201/taskboard/actions/workflows/ci.yml"><img src="https://github.com/jav201/taskboard/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776ab?style=flat" alt="Python 3.12+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-5fb48f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/textual-8.2.8-0ea5e9?style=flat" alt="Textual 8.2.8" />
  <img src="https://img.shields.io/badge/platform-Windows--first%20%7C%20Terminal-6ec6f5?style=flat" alt="Windows-first Terminal" />
</p>

<p align="center">
  <img src="docs/taskboard-hero.gif" width="900" alt="taskboard overview — replacing scattered browser tabs with one local JSON file, ten live views, working-day schedule cascades, and one-key HTML deck export" />
</p>

---

## Why `taskboard`?

Most project trackers trap your daily schedule behind slow cloud tabs, logins, and static spreadsheets that go stale the moment one task slips. `taskboard` runs frameless right on your desktop over plain JSON — every keystroke recalculates real dates, dependencies, and finish projections in milliseconds.

| Everyday friction | How `taskboard` solves it |
|---|---|
| **6 tabs open** just to see priorities, timelines, and blockers | **10 live views (`1`–`0`)** over one local `~/.taskboard/board.json` — Lanes, Agenda, Gantt, Kanban, Focus, Chain Map, Flow, Standup, People, Setup |
| **Spreadsheets ignore weekends & holidays** when dates slip | **Working-day engine** with built-in national holiday calendars (`MX`, `US`, `DE`, `IN`, `CZ`), custom day-off overrides, and live `ends <date> · <gap>` caps |
| **One late task breaks downstream dates silently** | **Dependency links (`L`) & critical chain (`━`)** with per-project cascade modes (`stay` / `push` / `together`) and instant undo (`u`) |
| **Quick thoughts vanish** before you sort them into projects | **Capture Pad (`n`)** stores notes + pasted images in `inbox.json`, auto-matches projects across boards, and converts notes into tasks with `alt+d` |
| **Status reviews eat hours** copying cards into slides | **Presentation mode (`R`) & HTML export (`H`)** generate standalone offline workspaces and executive decks in one keystroke |

---

## Walkthrough

See the everyday keyboard loop in action — **Capture Pad (`n`)** → **Chain Map (`6`)** → **Working-Day Calendar & Team Setup (`0`)** → **Offline HTML Deck Export (`H`)**:

<p align="center">
  <img src="docs/taskboard-walkthrough.gif" width="900" alt="taskboard walkthrough — Capture Pad note routing, Chain Map cascade modes, Setup working-day calendar, and one-key HTML deck export" />
</p>

<details>
<summary><strong>High-resolution terminal captures (Dec 2026)</strong></summary>

#### Live Lanes Widget (`1`)
<p align="center">
  <img src="docs/taskboard-ambient.gif" width="840" alt="taskboard — live lanes view" />
</p>

#### Gantt View (`3` — Plan Finish Cap, Critical Chain & Live City Clocks)
<p align="center">
  <img src="docs/taskboard-gantt.png" width="900" alt="Gantt view showing project timelines, plan finish cap, critical chain, milestones, and live city clocks" />
</p>

#### Kanban View (`4` — Grouped Project Bands & WIP Limits)
<p align="center">
  <img src="docs/taskboard-kanban.png" width="900" alt="Kanban view showing grouped project bands, priority badges, WIP limits, and finish projections" />
</p>

#### Chain Map (`6` — Dependencies, Critical Chain & Cascade Modes)
<p align="center">
  <img src="docs/taskboard-chains.png" width="900" alt="Chain map showing waiting links, ready markers, critical chain, and stay/push/together cascade modes" />
</p>

#### Setup & Calendar (`0` — Working Days, National Holidays & Team Health)
<p align="center">
  <img src="docs/taskboard-setup-calendar.png" width="900" alt="Setup screen showing team folder configuration, working days, national holiday toggles, and day-off overrides" />
</p>

</details>

---

## Quick Install & Start

**Requirements:** Python **3.12+** (`requires-python = ">=3.12"`). Built and verified against **Textual 8.2.8** (`textual`, `tzdata`, `pillow`, `textual-image`, `holidays` — pinned in [`requirements.txt`](requirements.txt)). Windows-first (inline image opening uses `os.startfile`); core TUI runs on Linux/macOS terminals too.

```powershell
git clone https://github.com/jav201/taskboard.git
cd taskboard
```

**With `pipx` (recommended — isolated env + `taskboard` on `PATH`):**

```powershell
python -m pip install --user pipx
python -m pipx ensurepath        # open a new terminal so PATH updates
pipx install .
```

To update after pulling new commits: `pipx reinstall taskboard`.

**With `pip` or from source:**

```powershell
pip install --user .             # installs the `taskboard` command
# or inside a virtualenv (see RUN.md):
python -m taskboard
```

**First launch:**

```powershell
taskboard
```

The first run creates `~/.taskboard/board.json` seeded with demo data (no private board is ever tracked in this repository). Press `?` in any view for contextual help (`m` inside help shows the full keymap, `?` opens the command palette, `q` quits).

---

## Ten Views (`1`–`0`)

| Key | View | Purpose |
|-----|------|---------|
| `1` | **Lanes** | One panel per project with load and due work; `Tab` toggles grid (default) and waves layout |
| `2` | **Agenda** | Every dated task on one shared day axis, ordered by urgency |
| `3` | **Gantt** | Whole board fitted to open work with date ruler (`⟦━⟧`), critical chain (`━`), plan finish cap (`┤`), and city clocks |
| `4` | **Kanban** | Phase columns with WIP limits (`count/limit`) and priority bands (`!!`, `==`, `++`); `Tab` cycles grouped, matrix, and lanes |
| `5` | **Focus** | Pinned tasks (`t`) and pinned projects (`T`) across five layouts (`Tab`) |
| `6` | **Chains** | Dependency map per project: ready (`▷`), waiting (`◂N`), critical chain (`━`), and `stay` / `push` / `together` cascade controls |
| `7` | **Flow** | Read-only analytics: time in phase, phase × week heatmap, weekly throughput (`history.jsonl`) |
| `8` | **Standup** | Team mode: one row per teammate with load, top task, and sync age |
| `9` | **People** | Team mode: one read-only lane per teammate |
| `0` | **Setup** | Team folder, roster, working days, national holiday calendars, and custom overrides with live health checks |

---

## Core Workflows

### Schedule, Plan Finish, Stages & Working-Day Calendars
- **Projected finish (`ends <date> · <gap>` and `┤`):** Gantt rows, Kanban project bands, and Chain Map headers compute each project's projected finish date and draw a vertical `┤` cap against its committed due date. Shifting a linked task (`+`/`-`, `w`/`W` week shift, or `d` one-line when strip) echoes linked pushes and `ends A → B` live before you commit.
- **Project stages & entry log (`<` / `>`, `E`):** Organize projects into ordered stages, shift tasks across stages with `<` and `>`, and log stage events in one line with `E` (`b:` roadblock, `n:` note, `t:` task, `r:` resolve, `@owner`, `+stakeholder`, `next <day>`).
- **Working days & national holidays:** In **Setup (`0`) → Calendar**, configure working days, toggle built-in holiday calendars (`Mexico`, `United States`, `Germany`, `India`, `Czech Republic`), add `own days off` or `not a day off` overrides, and save with `ctrl+s`. Individual steps can override their country calendar when coordinating cross-region teams.
- **Concise date words:** Task and project editors accept natural date words alongside ISO dates and reject invalid expressions in place.

### Dependency Links, Blocking & Milestones
- **Links (`L`):** Open the dependency picker (or visual link mode on Gantt) with live overlap previews and cycle rejection. Cards show `◂N` (waiting on `N` tasks) and `▸N` (unblocks `N` tasks); `b` toggles an external block (`▲`).
- **Cascade modes (`m`):** Cycle `stay`, `push` (default — pushes colliding downstream tasks), and `together` (shifts the whole chain by the same delta). Toggle critical-chain styling (`━`) anytime with `C`.
- **Milestones (`M`, `%`):** Toggle any task into a single-date milestone (`◆`) with custom milestone classes (`%`, stored in `marks.json`), tracked across Gantt, Chains, and Presentation decks.

### Cross-Board Tags (`#`), Project Order (`K`/`J`) & Multi-Board Home (`B`)
- **Cross-board tag lens (`#`):** On Kanban and Gantt, `#` opens the tag picker across every active board (`* every board` plus each tag with project/task counts) to compose a multi-board lens; `Enter` jumps directly to a task's board and `Esc` unwinds search → focus → lens.
- **Project order (`K` / `J`):** `K` (`shift+↑`) and `J` (`shift+↓`) reorder projects in Kanban and Gantt (`u` undoes); Presentation ranked projects keep their own order.
- **Multi-Board Home (`B`):** Keep separate boards per client or track under `~/.taskboard/boards/<name>/board.json` (`n` new board, `O` move task between boards, `P` → `m` move whole project with `.pre-move` backups, `A` cross-board agenda).

### Capture Pad (`n`), Notes & Mentions
- **Full-screen Capture Pad (`n`):** Jot ideas separated by `____` (`alt+l`), paste clipboard images (`alt+i`) or URLs, see fuzzy-matched project suggestions across boards beside each note, and convert the cursor's note directly into a task with `alt+d` (`alt+o` next match, `alt+n` new project, `alt+u` undo kept 7 days).
- **Rich notes:** Inline colour pens (`::b:: text ::`, `alt+1`..`alt+6`), highlights (`==`, `!!`, `++`), `@mentions` (`@` lists people; `/` then `@` filters by person), clickable `↗` URLs (`o`), and inline clipboard image previews (`i`).

### Presentation (`R`) & HTML Reports (`H`)
- **Live Presentation (`R`):** Three room-ready views (`1` gantt, `2` split notes, `3` all projects) with `space` to hide rows, `K`/`J` (`shift+↑`/`↓`) to reorder projects, and `x` to export `present-*.html`.
- **HTML Reports (`H` or CLI `--report`):** Export standalone offline HTML reports into `<board>/reports/` — `[b]` interactive filterable workspace, `[c]` executive deck, or `[a]` both, scoped to all boards (`o`) or the current project (`p`). Press `o` while the toast is visible to open it immediately.

### Shared-Folder Team Sync (`0`, `8`, `9`)
Point **Setup (`0`)** at any synced folder (shared drive or git checkout). `taskboard` writes `team.json` and one `board.<user>.json` per teammate, checks folder health live, syncs every 30 minutes, and surfaces teammates' cards read-only in **Standup (`8`)** and **People (`9`)** — no server or account required.

---

## Key Reference

The bottom key bar is generated from one single source (`taskboard/keymap.py`) and adapts to the active view; press `;` to toggle short/full layers.

| Key | Action | Key | Action |
|-----|--------|-----|--------|
| `?` | Contextual help (`m` full map, `?` palette) | `a` / `e` / `Delete` | Add / Edit / Delete task |
| `;` | Toggle short/full key bar | `Enter` | Task details & chain links |
| `1`–`9`, `0` | Switch view (`Lanes` … `Setup`) | `[` / `]` | Move phase back / forward |
| `↑` `↓` / `j` `k` | Move selection (`←` `→` / `h` `l` columns) | `<` / `>` / `E` | Previous/next stage / Log stage entry |
| `n` | Open Capture Pad (`inbox.json`) | `d` / `+` `-` / `w` `W` | Quick when strip / ±1d / ±7d cascade |
| `B` / `O` | Boards Home / Move task to another board | `L` / `m` / `C` | Link task / Cycle cascade mode / Toggle critical chain |
| `#` / `%` | Cross-board tag lens / Milestone classes | `M` / `!` / `b` | Toggle milestone / Priority / External block (`▲`) |
| `K` / `J` | Reorder project up / down (`shift+↑`/`↓`) | `t` / `T` | Pin task / Pin project (Focus) |
| `H` / `R` | Export HTML report / Open Presentation | `/` / `@` / `c` | Filter / People directory / City clocks |
| `u` / `x` / `v` | Undo / Archive / Show archived (`X` purge done) | `p` / `P` / `f` | Add project / Manage projects / Phases |

---

## Command Line & Frameless Window (WezTerm)

```powershell
taskboard                                    # open Home (multi-board) or ~/.taskboard/board.json
taskboard --board PATH                       # open and register another board file
taskboard --open PATH                        # open a board file without adding it to Home
taskboard --report [PROJECT]                 # export workspace + deck HTML reports and exit
taskboard --report-kind {workspace,deck,both}
```

**Frameless desktop widget with [WezTerm](https://wezterm.org):** Windows Terminal always renders a title bar; this repo includes [`wezterm.lua`](wezterm.lua) (no window decorations, no tab bar, dark backdrop):

```powershell
wezterm --config-file wezterm.lua            # or copy to ~/.wezterm.lua
```

Use `Ctrl+Shift+B` to toggle borders, `F11` for borderless fullscreen, and PowerToys **Always On Top** (`Win+Ctrl+T`) to pin it as a live desktop widget.

---

## Data Files, Architecture & Development

<details>
<summary><strong>Local storage layout (<code>~/.taskboard/</code>) &amp; one-time safety backups</strong></summary>

| File | Purpose |
|---|---|
| `board.json` | Main board: projects, tasks, links, settings (`*.corrupt` kept automatically if unreadable) |
| `inbox.json` | Capture Pad notes & 7-day dump undo history |
| `history.jsonl` | Phase-move and task-creation log read by Flow (`7`) |
| `boards.json` & `boards/<name>/` | Multi-board registry and isolated per-board folders (`board.json`, `history.jsonl`, `images/`, `reports/`) |
| `images/<task id>/` | Clipboard-pasted task attachments stored as plain image files |
| `reports/` | Generated offline HTML workspaces, decks (`H` / `--report`), and `present-*.html` exports |
| `people.json` & `marks.json` | Global `@mention` directory and custom milestone classes (never pushed to team folders) |
| `open/` | Active-window lock markers so concurrent windows warn once on the same board |
| `*.pre-move-<date>` / `*.pre-links-migration` | Automatic safety backups written before cross-board project moves or one-time schema migrations |

Never commit a real board — `tools/precommit_privacy.py` blocks private board content from being staged.

</details>

<details>
<summary><strong>Repository structure &amp; development (see also <code>RUN.md</code> &amp; <code>docs/ARCHITECTURE.md</code>)</strong></summary>

```text
taskboard/
  __main__.py          CLI entrypoint (--board, --open, --report)
  app.py               Main Textual App: views, key handling, team sync timer
  boards.py            Multi-board home, registry, cross-board project/task moves
  dates.py             Working-day arithmetic, national holiday calendars, date words
  history.py           Phase & throughput log (history.jsonl)
  inbox.py             Full-screen Capture Pad (inbox.json) & undo buffer
  keymap.py            Single source of truth for BINDINGS and bottom key bar
  marks.py             Custom milestone classes (marks.json)
  modals.py            Task/project editors, link pickers, help & confirmation dialogs
  models.py            Project / Task / Board models, JSON persistence & migrations
  people.py            Global @mention people directory (people.json)
  report.py            Due-date helpers & legacy static report support
  report_deck.py       Standalone HTML executive deck generator
  report_html.py       Shared offline HTML report primitives
  report_workspace.py  Interactive filterable HTML workspace generator
  ribbon.py            Bottom clock & ISO week ribbon (340 zoneinfo cities)
  suggest.py           Fuzzy project & match-word suggestion engine for Capture Pad
  team_sync.py         Shared-folder team sync, merge & live health checks
  views.py             All 10 view renderers, navigation order & contextual help
  wave.py              Lanes waves layout engine
  taskboard.tcss       Textual stylesheet
tests/                 Pytest suite (CI runs on Ubuntu & Windows)
tools/                 Privacy sweep and pre-commit guard
docs/                  Architecture guide, GIFs, captures & sample HTML report
wezterm.lua            Frameless WezTerm desktop-widget config
```

See [`RUN.md`](RUN.md) for virtual environment setup, running `pytest`, and enabling the privacy hook, and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for internals.

</details>

---

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 José Javier Granados Hernández.
