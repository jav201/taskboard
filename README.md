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

The first run creates `~/.taskboard/board.json` seeded with demo data (no private board is ever tracked in this repository). Press `?` in any view for contextual help (`m` inside help shows the full keymap, `?` opens the command palette, `q` or `esc` closes it); `q` in a view quits.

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

The bottom key bar is generated from one single source (`taskboard/keymap.py`) and adapts to the active view; press `;` to toggle short/full layers. This is the everyday set; every bound key is in the full [Keys](#keys) reference below.

| Key | Action | Key | Action |
|-----|--------|-----|--------|
| `?` | Contextual help (`m` there for the full map) | `a` / `e` / `Delete` | Add / Edit / Delete task |
| `;` | Toggle short/full key bar | `Enter` | Task details & chain links |
| `1`–`9`, `0` | Switch view (`Lanes` … `Setup`) | `[` / `]` | Move phase back / forward |
| `↑` `↓` / `j` `k` | Move selection (`←` `→` / `h` `l` columns) | `<` / `>` / `E` | Previous/next stage / Log stage entry |
| `n` | Open Capture Pad (`inbox.json`) | `d` / `+` `-` / `w` `W` | Quick when strip / ±1d / ±7d cascade |
| `B` / `O` | Boards Home / Move task to another board | `L` / `m` / `C` | Link task / Cycle cascade mode / Toggle critical chain |
| `#` / `%` | Cross-board tag lens / Milestone classes | `M` / `!` / `b` | Toggle milestone / Priority / External block (`▲`) |
| `K` / `J` | Reorder project up / down (`shift+↑`/`↓`) | `t` / `T` | Pin task / Pin project (Focus) |
| `H` / `R` | Export HTML report / Open Presentation | `/` / `@` / `c` | Filter / People directory / City clocks |
| `u` / `x` / `v` | Undo / Archive / Show archived (`X` purge done) | `p` / `Q` / `P` / `f` | Plan / Add project / Manage projects / Phases |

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

## Reference

The overview above is the short tour. The sections below are the full reference: every key,
every file and every command-line flag, in the app's own words.

[Keys](#keys) · [Working with tasks](#working-with-tasks) · [Gantt](#gantt) ·
[Kanban](#kanban) · [Milestones](#milestones) · [Links and blocking](#links-and-blocking) ·
[Notes, links and images](#notes-links-and-images) · [Presentation](#presentation) ·
[Boards](#boards) · [Reports](#reports) · [Clocks](#clocks) · [Command line](#command-line) ·
[Requirements and install notes](#requirements-and-install-notes) · [Data files](#data-files) ·
[Colours](#colours) · [History](#history)

## Keys

The key bar at the bottom shows the keys that work in the current view; `;` switches it
between the short and the full layer. Every key below is also in the command palette.

| Key | Name | One line |
|-----|------|----------|
| `?` | Help | Per-view help (usage, legend, example, keys, and the global keys such as `R` and `S`); `m` there for the full map |
| `;` | More | Toggle the key bar's layer |
| `q` | Quit | Quit |
| `B` | Boards | The home of your boards: one card per board; `Enter` opens one (see [Boards](#boards)) |
| `ctrl+p` | Palette | Find any command by its key, its name or an English alias and run it; in a view where it does not work it says where it does. `?` in the help opens it too, and Textual's own commands (Keys, Theme, Screenshot) follow the app's |
| `y` | Notices | The notice panel: roadblocks without follow-up and follow-ups due today on every board, then this session's notices, newest first; `↑` `↓` move, `Enter` goes there, `y` or `esc` closes. Below 120 columns it covers the board and closes for any other key |
| `1`–`9`, `0` | Views | Switch view; see the **Ten Views** table above |
| `↑` `↓` / `k` `j` | Move | Move the selection in the order the view draws |
| `←` `→` / `h` `l` | Across | Move between columns (kanban) |
| `Enter` | Details | Every field of the selected task; its links can be changed there |
| `a` / `e` | Add / Edit | Add a task / edit the selected one in the full-screen editor |
| `E` | Entry | One line logs what happens to the selected stage: `b:` roadblock, `n:` note, `t:` task, `r:` resolve the selected roadblock; `@owner` `+stakeholder` `next <day>`; `enter` logs it, `esc` closes, `u` undoes |
| `d` | Due | Change the selected task's due date (or `start` date) from the one-line when strip; its live echo shows linked pushes and `ends A → B` before Enter |
| `w` / `W` | Week | Move the selected task's dates seven calendar days later / earlier through the project's cascade rule |
| `Delete` | Delete | Delete the selected task (asks first) |
| `L` | Link | Make the selected task wait on another one (a picker; on the gantt, a link mode) |
| `M` | Milestone | Make the selected task a milestone — one date, its due — or a task again |
| `[` `]` | Phase | Move the selected task one phase back / forward |
| `<` | Stage− | Gantt with stages: move the selected task to its project's previous stage (stages in start order); `u` undoes |
| `>` | Stage+ | Gantt with stages: move the selected task to its project's next stage — a task with no stage goes to the first; `u` undoes |
| `!` | Priority | Cycle low → normal → high |
| `b` | Blocked | Mark an outside block (`▲`) on the task, or clear it |
| `+` `=` / `-` | Due | Due date one day later / earlier — what waits on it follows by the project's rule |
| `m` | Chain | Re-apply the last date move under the next mode (stay / push / together) |
| `C` | Chain | Gantt and chain map: turn the critical chain off or on. Off takes the heavy `━` structure and the critical styling out of every drawing, and the legend says `chain off · C`; the choice is remembered in the board's settings |
| `u` | Undo | Undo the last quick change |
| `x` / `v` | Archive | Archive or unarchive / show archived tasks |
| `X` | Purge done | Archive all finished work that has no completion date (asks first) |
| `t` / `T` | Pin | Pin the task / its whole project (Focus view) |
| `O` | Move board | The selected task moves to another board: pick the board, then the project there (Inbox is a choice), then confirm with `y`. Its notes, images, dates, milestone and mark go with it; links between it and this board's tasks are dropped and listed, both board files are backed up first (`*.pre-move-DATE`), and `u` cannot undo it — the backups are the way back, as with a project move |
| `o` / `i` | Links / Images | Open the task's http(s) links / view its images |
| `p` | Plan | On a project without stages, in the kanban: type its stages one per line; each line's bar is drawn beside it. `ctrl+s` keeps them (one `u` undoes); with `by <day>` the project's due date is set when it has none. `esc` closes and the draft waits for the session; `q` asks first while a draft waits |
| `r` | Postmortem | In the kanban or the gantt, with a project focused (`F`) or one of its cards selected, or on a row of `P`'s list: the project's closing numbers on the stage gantt's day axis — plan against actual per stage, roadblocks and who held them, entries per week, tasks added after the start, date slips, phase lead times. An open project shows its numbers to today. `tab` / `⇧tab` jump between sections, `H` writes the project's report with this section, `o` opens it, `?` lists the keys, `esc` closes |
| `D` | Project info | In the kanban or the gantt, with a project focused (`F`) or one of its cards selected, or on a row of `P`'s list: persistent project context — rich ink notes (`alt+1..6`, `@mentions`), numbered links (`1..9` / `o`), images (`alt+i` paste, `O` raw open), and assisted migration (`M`) of legacy `INFO` tasks |
| `Q` / `P` | New project / Projects | Add a project / manage projects |
| `f` | Phases | Add, rename, reorder or delete the board's phases |
| `s` `g` `z` | Kanban | Sort, group, collapse the last phase |
| `K,shift+up` / `J,shift+down` | Kanban | Move the selected card's project one place up or down in the board's project order (project grouping, or matrix in any grouping); the kanban and gantt keep this order, the presentation's ranked projects keep their rank and unranked projects follow the board order (`K`/`J` in the presentation) |
| `F` / `/` / `esc` | Focus, filter | Kanban and gantt: focus one project / filter tasks / clear |
| `Tab` | Layout | Cycle the layouts of kanban, gantt, focus and lanes |
| `A` | All boards | The agenda of every board: a lane per board with a dot per due day, the chosen day's tasks below; `enter` opens a task on its board (also on the home) |
| `N` | Added list | Every task of every board in the order you added it, newest first (`o` flips it): when it was added (`≈` from history, `?` unknown), a box per phase, and the cursor's task in full beside the list; `v` shows archived tasks, `enter` opens a task on its board, `esc` or `N` closes. Nothing here edits a task |
| `n` | Capture | A full-screen notes pad: type, and separate notes with a `____` line (`alt+l` inserts one); beside each note, the project of any board that matches it best, with the words that matched. `alt+d` turns the cursor's note into a task there, `alt+o` picks the next suggestion, `alt+n` a new project, `alt+a` reviews every note, `alt+i` attaches the clipboard image, `alt+u` undoes the last dump (kept 7 days), `ctrl+v` pastes the clipboard's text at the cursor, `ctrl+c` copies the selection out, `esc` closes. The pad lives in `~/.taskboard/inbox.json` |
| `@` | People directory | Who you owe what: the people of `~/.taskboard/people.json` (most late first) beside the chosen person's open tasks of every board, each with the note line that mentions them and a `late · today · open` box; `enter` opens a task on its board, `n`/`e` add and edit a person, `/` finds a name. Not view `9` (the team's `People`) |
| `#` | Tags | Kanban and gantt: open the tag picker over every active board — `* every board` first, then each tag by name with its project count, open-task count and boards; `↑↓`/`k j` move, `↵` composes the lens, `esc` cancels. In a lens, `↵` on another board's row opens that task on its board and `esc` leaves the lens (search, then focus, then the lens) |
| `%` | Milestone classes | The classes of `~/.taskboard/marks.json`: `n`/`e` add and edit a class, `space` hides or shows it, `%` or `esc` closes |
| `R` / `S` | Present / Standup | Present the selected task's project, or every project (`3`), with gantt + brief, export the HTML deck / show the week's standup |
| `H` | Report | Export an HTML report into the open board's `reports/` folder: `b` the workspace (filters, print, "download this view"), `c` the deck, `a` both; scope `o` all loaded boards (the default) or `p` the current project (the selected task's, else the focused one); the toast names the file, and `o` opens it for 10 s. It sits on the key bar. The file lands beside the open board, and scope `o` writes every loaded board into it: do not export into a folder shared with people who should not see all your boards |
| `I` | Templates | Insert a process template (a named chain of tasks) into the selected task's project |
| `comma` | Save chain | Save the selected chain as a template (chain map) |
| `c` | Clocks | Choose the ribbon's two city clocks |
| `space` / `ctrl+s` | Setup | In Setup: toggle a control / save; `Enter` edits a row, `a` / `x` add or remove a row, `Tab` changes section, `esc` discards |

Every dialog names its keys on its own last line, and each of its buttons has one: a
confirmation takes `y` (yes) and `n` or `esc` (no) — `Enter` alone does nothing there — and
the forms that hold text fields take `alt+s` (save), `alt+i` (paste an image), `alt+t` / `alt+d`
(the start / due calendar) and `esc` (cancel), so a letter you type is always text.

In the task and project editors, `Ctrl+E` inserts an emoji, `Ctrl+V` pastes text from the
clipboard and `Ctrl+C` copies the selection out to it — the same two clipboard keys work in
the capture pad.

## Working with tasks

- **Phases.** A new board has `Backlog`, `Doing`, `Done`; `f` edits them. The last phase means
  done.
- **Undo.** `u` reverts the last phase move, priority, blocked flag, due change, pin, archive
  or delete. Adding a task is not undoable.
- **Finished work.** A task 20 days in its done phase is archived at startup (archived, never
  deleted). `X` archives all finished work that has no completion date (asks first); `v` shows archived
  tasks and `x` brings one back.
- **Projects.** `Q` adds one; `P` manages them (edit, archive, delete). Archiving a project
  archives its open tasks too; deleting a project moves its tasks to the Inbox.

## Gantt

Every project has a row. The window fits the open work (from half a day to a week
per cell, the smallest that holds it); when rows run out, projects fold to one span row
(`▸ name  N open`) while the selected task's project stays open (`▾`). Finished work folds into
a `✓n` count. Each row ends in one due chip (`▲3d` late, `today`, `Oct 6`, `no due`), and `↳`
marks a task waiting on open work. The two rows on top are the ruler: months, day numbers,
and the selected task's exact start and due (`⟦━⟧`).

## Kanban

- `s` cycles the sort: project → priority → due → recent → unblock.
- `g` cycles the grouping: project → priority → horizon.
- `z` collapses the last (done) phase to one count row.
- `K` (`shift+up`) and `J` (`shift+down`) move the selected card's project one place up or down
  in the board's project order; the kanban and the gantt follow, the presentation's ranked
  projects keep their rank and unranked projects follow the board order (`K`/`J` there).
  `u` restores the previous order.
- `#` (kanban and gantt) opens the tag picker: `* every board` and each tag of every active board,
  with its projects, open tasks and boards; `↵` composes the lens across boards, `esc` leaves it.
- Open high-priority cards float to a `high` band at the top of each column (grouped layout),
  and every open card wears a priority badge: `!!` high, `==` normal, `++` low.
- Phase headers show a WIP limit as `count/limit`, red when over; the default is 3 for `Doing`
  (`wip_limits` in the board's settings).

## Milestones

A **milestone** is a task with one date — its due — and no duration: a commitment, not work.
`M` on the selected task makes it one (its start becomes its due) or a task again; the editor
(`e`) has the same `milestone` box. A task with no date cannot be a milestone. `+`/`-` move a
milestone's single date, `u` undoes, and team sync carries the flag.

In the **gantt** a milestone is a row ` ◆ title` with a `◆` on its date and a chip saying how far
it is (`in 10d`, `today`, `▲2d` late); a reached one turns ash (`◆✓`, `✓ done`) and stays among its
project's rows while the project has open work. The ruler marks the selected project's milestones.

In the **kanban** a milestone is never a card and never counted: it rides its project's band rule
(`◆ Oct 10 Launch · in 10d`), late ones first, then the upcoming ones, then the last one reached.

**Milestone classes.** A milestone may carry a class — a name, a shape and a colour from the
directory in `~/.taskboard/marks.json`, one directory for every board (it starts empty; an
unreadable file is kept as `marks.json.corrupt` and the directory starts empty, like the other
data files). The shape and colour say the class in every view: a late classed milestone shows its
date in red with an `▲Nd` chip, a reached one draws its shape's hollow twin with `✓`. A milestone
with no class keeps the plain `◆`. The editor's `alt+m` beside `milestone` picks the class.

`%` opens the class manager: `n`/`e` add and edit a class (name, shape, colour), `space` hides or
shows it. A hidden class's milestones leave the gantt and the presentation — all three
presentation views — and the strip under the gantt's ruler (and in the
presentation) names the classes drawn in the frame plus how many are hidden. In the filter,
`/#cls` keeps exactly that class's milestones — `/#pay` shows the Payment ones, `/#zzz` shows
none — and the bar names the class. `?` names the classes too.

Accepted costs, by design: the gantt's month ruler shows no lateness; an unclassified milestone
has no red mark of its own; a class colour can resemble a project colour; a class shaped `▲` sits
beside the late chip.

**The one-time milestone offer.** The first time this version opens a board that holds one-day
tasks (start = due) or dated tasks with no start, it offers — once — to make milestones of them:
one-day tasks come pre-checked, the others unchecked; `space` toggles, `↵` converts exactly the
checked ones, `esc` converts none (and the offer does not come back). Converting first copies the
board file to `<board>.pre-milestones` and writes `<board>.milestones-log`; `u` undoes the whole
conversion. A board this version creates is never offered. Restoring the backup file brings back a
board without the offer's mark, so it is offered again at the next start.

## Links and blocking

A **link** says a task waits on another one. `L` on the selected task opens a picker: tasks of
the same project first, then by due date; type to filter; each row says what the link would mean
for the dates ("overlaps 3d", "ok — due 2d before this starts"). A task already linked says
`↵ removes`; one that would close a loop is shown with the loop and cannot be picked. The picker
can also create a new task to wait on. On the gantt, `L` opens a link mode that draws the link
before you make it. `u` undoes a link like any quick change.

Cards show `◂N` when the task waits on N open tasks and `▸N` when N open tasks wait on it. When
the last task it waits on is finished, the board says once that it is ready. The details view
(`Enter`) lists what a task waits on and what it unblocks, down the chain, with any date
conflict; there `tab` moves to the links, `x` removes one, `↵` jumps to it and `L` adds one.

`b` is the **outside block** (`▲`): something no task on the board stands for. It is independent
of links. A task that open tasks still wait on cannot be archived or deleted (nor its project
archived) until it is finished or the links are removed — the refusal names who waits.

The kanban `unblock` sort puts tasks with the most waiting work first, and the gantt draws the
critical chain (the longest chain of open links) as a heavy `━` line.

**The one-time link migration.** Boards written by earlier versions recorded a link every time
`b` blocked a task and kept it after unblocking. The first start of this version reads those
links once: a task still blocked on a task now waits on it, links that had been released are
dropped, and blocks with no task to point at stay. Before changing anything it copies the board
file to `<board file>.pre-links-migration` and writes every change to
`<board file>.links-migration-log`; `u` right after the start undoes it. It never runs again on
its own. To go back later, close the app and copy the backup over the board file — the restored
board is migrated again at the next start. If the backup cannot be written the app does not open
the board (free space or write access in its folder, or run `taskboard --board` on a copy).

## Notes, links and images

- In notes, `::b:: text ::` colours text: `r` red, `o` orange, `y` yellow, `g` green, `b` blue, `v` violet. A span with no closing `::` ends at the line end, and a new `::<code>::` ends the open one. Inside a colour span the first `::` closes it, so `::b:: std::vector ::` shows `std` in blue and `vector ::` plain. `==text==`, `!!text!!` and `++text++` still highlight yellow, red and green; markers inside a span of the other kind stay literal. In the task editor, `alt+1`..`alt+6` pick a pen, `alt+0` lifts it, `alt+c` recolours the selection or the word. A `::` typed under a pen closes the pen's span, and the pen turns off; typed first thing in a fresh pen, it closes the still-empty span, which is then removed, so the line keeps only ` ::`. A `==`, `!!` or `++` typed under a pen can pair with an earlier one on the same line and take the pen's span into that highlight; the text is yours, so it is kept as typed. A line longer than 2 000 characters shows no colour in the editor (the preview still does). With the pens, `alt+0`..`alt+6` in any other text field types the digit.
- In notes, `@` at the start of a word mentions a person: a list under the cursor narrows as
  you type, `enter` writes the person's handle (`@ana.ruiz`) and `+ add` creates a new person
  (name and role, `enter` to add) for every board. A mention reads as `@Ana Ruiz` in pink in the
  details, the preview and the presentation, and as `@Ana` on the kanban card. In the kanban or
  the gantt, `/` then `@` filters to one person's tasks; `@` on the main screen lists everyone.
- A task with a URL shows `↗`; `o` opens its http(s) links in your browser.
- In the editor, **Paste image** saves the clipboard image as a real file; `i` views a task's
  images inline, and `o` inside the viewer opens them in your default app.

## Presentation

`R` opens the presentation of the selected task's project (the focused project when set). It
has three views, and `R` always opens on the first:

- **`1` gantt** — a date ruler (today, the months, and the selected task's dates echoed on the
  tick row), the gantt field with each task's start–end dates beside its bar (a milestone is a
  `◆` on its date), the brief blocks below, and a cursor whose task's notes expand, keeping
  their line breaks and lists.
- **`2` split** — the same ruler and field on top and, below them, the notes of every shown
  open task at once: a heading (title, dates, days late or left) and the note, in two columns
  from 100 columns wide. When everything does not fit, the cursor's note gets more room and a
  cut note says `… +N lines`; `pgdn`/`pgup` page through the notes.
- **`3` all** — every shown project on one date ruler: a header row per project (its name,
  open and late counts, its span) and its shown open tasks below it. From 100 columns wide a
  rail on the left lists every project in the presentation's order, `●` shown and `○` hidden;
  `←`/`→` move between the rail and the timeline. When the rows do not fit, the projects
  furthest from the cursor fold to their header row; `enter` folds or unfolds a project by
  hand.

`tab` and `shift+tab` (`⇥`, `⇧⇥`) cycle through the views; `↑`/`↓` move the cursor (and
`←`/`→` in views 1 and 2). Views 1 and 2 share one cursor; leaving view 3 shows its cursor's
project in views 1 and 2. `x` writes the HTML deck of what the presentation shows — every shown
project and task of the view, done tasks and folded projects included with their titles and
notes (nothing the presentation hides is in it; `space` is how a task stays out), with no task
URLs — as `present-<project>-<date>.html` in the board's `reports`
folder (view 3: `present-<date>.html`; never `H`'s `deck-…` names, so a same-day export of both
keeps both). The toast names the file, and `o` opens it for 10 s; `esc`
leaves. The keys live in the hint row under the frame, never in the frame, so the room sees
only the projects; with several boards the hint row opens with the board's name, which the
frame never shows. `?` opens a window with every key of the presentation, the
current view's bright and another view's dimmed.

`space` hides the cursor's row from the presentation — a task, or in view 3 a whole project on
its header (on the rail, `space` hides or shows the project again) — and `a` shows everything
hidden again. In view 3 `shift+↑`/`shift+↓` — or `K`/`J`, for terminals that drop `shift+arrow` — move the cursor's project up or down; that order
is the presentation's own (the board's other views keep the board's order). `u` lists what is
hidden — the project's tasks in views 1 and 2, every hidden project and task in view 3 — and
brings items back one by one with `space`. The hint row counts the hidden items (`u N
hidden`). The choices are saved on the board: a task's **Show in presentation** toggle (also in
the task editor), a project's shown flag and its place in the presentation's order. Everything
is shown by default, and these are the only things the presentation writes.

## Boards

Keep separate boards for separate work — one per client or course, one for your own tasks —
instead of one mixed board. Each board is its own file in its own folder, so its history,
pasted images and reports stay with it; your existing `~/.taskboard/board.json` is the first
board, **Main**, left exactly where it is.

`B` opens the **home**: one card per board with its open tasks, how many are late, how many fall
due this week, a four-week strip of upcoming dues, the next dues and its projects. `←`/`→` and
`↑`/`↓` move between cards, `Enter` opens one, `Esc` goes back to the board you were on, `q`
quits. With more than one board the app starts on the home, its cursor on the board you used
last, and every view's head row opens with the open board's name in its colour. With a single
board nothing changes: no home at start and no name in the head row (`B` still opens the home,
which is where you create the second board).

On the home:

| Key | What |
|-----|------|
| `n` | New board: a name and a colour (`Tab` cycles the colours); the form shows the file it will create, `~/.taskboard/boards/<name>/board.json`. The new board opens empty |
| `e` | Rename or recolour the board under the cursor |
| `x` | Archive the board under the cursor (it asks first; `y` confirms, `n` or `esc` cancels). It leaves the home; its folder is not touched. `taskboard --board PATH` brings it back. The open board cannot be archived |
| `A` | The agenda of every board (see `A` above) |
| `N` | Every task of every board in the order you added it (see `N` above) |

**Moving a project to another board.** In the projects manager (`P`), `m` moves the project under
the cursor, with all its tasks — done and archived ones too — to another board. You pick the
board, then a confirmation lists what moves, the links inside the project that stay, and every
link to a task that stays behind: those links are dropped, because a task cannot wait on a task
on another board. Before anything is written both board files are copied to
`board.json.pre-move-<date>`, and the dropped links are listed in `move-<date>.json` beside each
board. The project's history lines and pasted images move with it. **A move cannot be undone with
`u`** (and the undo history of the board you moved from is cleared): the `.pre-move` copies are the
way back. A move is refused, and says why, when the project is shared in team mode, when the
other board lacks one of the project's phases (add it there with `f` first), when the other
board already holds one of its ids, when both boards are files in the same folder (they would
share one history), or when that board's file is missing or unreadable.

## Reports

From the shell:

```powershell
taskboard --report                       # the reports of a board, asking which one
taskboard --report "Website Redesign"    # one project
taskboard --report --report-kind deck    # only the deck (workspace | deck | both)
taskboard --board PATH --report          # that file, no question
```

`--report` writes the same two HTML reports as `H` in the app: the interactive workspace and the
deck. They land in a `reports` folder beside the board's file, and the command prints each path on
its own line (stdout). It does not start the app, and it only reads: no board file and no
registry entry is written, and a `--board PATH` is not added to your boards. The old static
report is no longer written.

With more than one board in your list, the command prints them numbered (the default board
marked) and asks on stdin: a number picks that board, an empty line takes the default, `a` takes
every board, `q` quits. `a` combines all the boards' titles, notes, links and people into one
pair of files in the default board's `reports` folder, so do not run it into a folder you share.
With one board, or with `--board PATH` or `--open PATH`, it does not ask. A piped answer works
(`echo 2 | taskboard --report`).

`PROJECT` limits the files to that project of the chosen board (it cannot be combined with `a`).
Exit code 2: an unknown project (the message lists the board's projects), a board file that does
not exist (the command never creates one), or stdin that is not a terminal and gave no answer
(the message lists the boards and says to pass `--board PATH`). Exit code 1: `q`, or the end of
the input at the question (a terminal such as Windows `NUL` counts here), or reports that could
not be written.

## Clocks

The bottom ribbon shows the time, date, ISO week and two city clocks (default Mexico City and
New York). `c` changes them: type a city and it autocompletes. 340 cities are available,
daylight saving included (`zoneinfo`).

## Command line

| Command | What |
|---------|------|
| `taskboard` | Run the app: the home when you have several boards, else `~/.taskboard/board.json` |
| `taskboard --board PATH` | Run it on another board file, and add that file to your boards (an archived one comes back) |
| `taskboard --open PATH` | Open an existing board file without adding it to your boards: the head row says `<name> · not listed`, the home does not open at start, and projects cannot be moved out of it |
| `taskboard --report [PROJECT]` | Write the workspace and deck HTML reports of a board (it asks which, when you have several) and exit |
| `taskboard --report-kind {workspace,deck,both}` | With `--report`: which report to write (default `both`) |

`python -m taskboard` is the same command.

## Requirements and install notes

- Python **3.12 or newer** (`requires-python = ">=3.12"`).
- **Windows first.** It is built and used on Windows; opening raw image files uses
  `os.startfile`, which is Windows-only. The clipboard code has macOS and Linux branches, but
  those platforms are not tested here.
- Built and verified against **Textual 8.2.8 / rich 15.0.0** (pinned in `requirements.txt`).
  The install pulls in every runtime dependency (`textual`, `tzdata`, `pillow`,
  `textual-image`, `holidays`).
- The Standup and People views need team mode.

**The clone URL** is `git clone https://github.com/<owner>/taskboard.git`, where `<owner>` is
`jav201` for this repository, or your own account for a fork.

**Updating.** `pipx reinstall taskboard` installs the newest Textual; the exact versions the app
is verified against are pinned in `requirements.txt` (see [`RUN.md`](RUN.md)).

**`taskboard` is not recognized** after `pip install --user .`: your Python user-scripts folder
is not on PATH. This prints it:

```powershell
python -c "import os, sysconfig; print(sysconfig.get_path('scripts', f'{os.name}_user'))"
```

## Data files

Everything lives under `~/.taskboard/` (or beside the file you pass with `--board`):

| File | What |
|------|------|
| `board.json` | Your board: projects, tasks, settings |
| `board.json.corrupt` | A copy of an unreadable board, kept before the app starts empty |
| `history.jsonl` | One line per phase move and per added task — the Flow view reads it |
| `boards.json` | The list of your boards (name, colour, file, when last opened, archived) and the one opened last; written only once you have a second board |
| `boards.json.corrupt` | A copy of an unreadable `boards.json`, kept before the app shows the default board |
| `boards/<name>/board.json` | A board created from the home, with its own `history.jsonl`, `images/` and `reports/` beside it |
| `board.json.pre-move-<date>` | A copy of a board file taken before a project moved to or from it |
| `move-<date>.json` | The projects moved that day, beside each board involved: tasks, links kept, links dropped |
| `images/<task id>/` | Pasted images, as plain files |
| `reports/` | HTML reports: `H`'s workspace and deck files, and the presentation's `present-…​.html` decks |
| `inbox.json` | The capture pad (`n`): its text, and the notes turned into tasks in the last 7 days so `alt+u` can undo them; one pad for every board |
| `people.json` | The people you mention, for every board: handle, name, role, a note; written only when you add or edit a person (never sent to a team folder) |
| `people.json.corrupt` | A copy of an unreadable `people.json`, kept before the app starts with no people |
| `marks.json` | The milestone classes, for every board: id, name, shape, colour, hidden; written only when you add, edit or hide a class (never sent to a team folder) |
| `marks.json.corrupt` | A copy of an unreadable `marks.json`, kept before the app starts with no classes |
| `open/` | One small file per window per open board (when it opened, its process id), removed when the window leaves the board; another window opening the same board says so once |

Never commit a real board: the repo's pre-commit hook (`tools/precommit_privacy.py`) refuses
files that carry your board's text.

## Colours

Eight project colours (lime, green, sky, blue, indigo, violet, fuchsia, pink); red, amber and
teal are kept for overdue, for due today, and for today and the filter field. Boards saved with a retired colour are remapped
once on load.

## History

- **Columns was retired**: the kanban is the same phase grid and loses nothing, so the views
  were renumbered.
- Key `6` once opened the aperture widget view, which was removed; it now opens Chains.

---

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 José Javier Granados Hernández.
