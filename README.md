<p align="center">
  <img src="docs/taskboard-logo.png" width="168" alt="taskboard pixel-art logo — a running slate-teal clipboard mascot with glasses checking off a task" />
</p>

<h1 align="center">taskboard</h1>

<p align="center">
  <strong>Keyboard-first frameless terminal task board and schedule workbench with ten views over one local JSON board.</strong>
</p>

<p align="center">
  <a href="https://github.com/jav201/taskboard/actions/workflows/ci.yml"><img src="https://github.com/jav201/taskboard/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776ab?style=flat" alt="Python 3.12+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-5fb48f?style=flat" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/textual-8.2.8-0ea5e9?style=flat" alt="Textual 8.2.8" />
  <img src="https://img.shields.io/badge/platform-Windows--first%20%7C%20Terminal-6ec6f5?style=flat" alt="Windows-first Terminal" />
</p>

---

`taskboard` is a frameless terminal user interface (TUI) built with [Textual](https://textual.textualize.io/). Run it in a borderless terminal window, pin it on top, and it works as a live desktop widget: **ten views** over one local JSON file, dependency-aware schedules with working-day calendars and projected plan finishes, HTML decks, and optional shared-folder team sync—with no server, no account, and no daemon.

> **Writing convention:** Procedures and reference tables in this document prioritize active voice, short scannable steps, and one term per concept. All screenshots below come from seeded demo data; no private board is ever tracked in this repository.

---

## Screenshots

### Live Lanes Widget
<p align="center">
  <img src="docs/taskboard-ambient.gif" width="840" alt="taskboard — the lanes view, live" />
</p>

### Gantt View (`3` — Plan Finish, Critical Chain & Live City Clocks)
<p align="center">
  <img src="docs/taskboard-gantt.png" width="900" alt="gantt — project timelines, plan finish cap, critical chain, milestones, and live city clocks" />
</p>

### Kanban View (`4` — Grouped Lanes, WIP Limits & Plan Finish Bands)
<p align="center">
  <img src="docs/taskboard-kanban.png" width="900" alt="kanban — grouped project bands with priority badges, WIP limits, and finish projections" />
</p>

### Chain Map (`6` — Dependencies, Critical Chain & Cascade Modes)
<p align="center">
  <img src="docs/taskboard-chains.png" width="900" alt="chain map — who waits on whom, critical chain, ready markers, and stay/push/together cascade modes" />
</p>

### Setup & Calendar (`0` — Working Days, National Holidays & Team Health)
<p align="center">
  <img src="docs/taskboard-setup-calendar.png" width="900" alt="setup — team configuration, working days, national holiday calendars, and custom day-off overrides" />
</p>

---

## What it is

- **A widget, not a window.** No borders: every view commits with rules, reflows to whatever size the terminal gives it, and skips redundant idle repaints so keyboard motion stays responsive.
- **Ten views** over the same tasks — lanes, agenda, gantt, kanban, focus, chains, flow, standup, people, setup — each one key away.
- **Schedule-aware planning.** Projects compute projected finish dates (`ends <date> · <gap>`) with a `┤` cap against committed due dates, dependency cascades (`stay` / `push` / `together`), natural date words, and per-board working-day & national holiday calendars.
- **One local file per board.** Everything lives in `~/.taskboard/` as plain JSON; nothing leaves your machine unless you turn on shared-folder team sync.
- **Optional team mode.** Point **Setup (`0`)** at any synced folder (shared drive or git checkout) and teammates' cards show up read-only in **Standup (`8`)** and **People (`9`)**.

## Requirements

- Python **3.12 or newer** (`requires-python = ">=3.12"`).
- **Windows first.** It is built and used on Windows; opening raw image files uses
  `os.startfile`, which is Windows-only. The clipboard code has macOS and Linux branches, but
  those platforms are not tested here.
- Built and verified against **Textual 8.2.8 / rich 15.0.0** (pinned in `requirements.txt`).
  The install pulls in every runtime dependency (`textual`, `tzdata`, `pillow`,
  `textual-image`).

## Install

Clone the repository, then install it as a command.

```powershell
git clone https://github.com/<owner>/taskboard.git
cd taskboard
```

**With pipx (recommended).** pipx gives the app its own environment and puts `taskboard` on
your PATH:

```powershell
python -m pip install --user pipx
python -m pipx ensurepath        # then open a new terminal so PATH updates
pipx install .
```

To update after pulling new code: `pipx reinstall taskboard`. This installs the newest
Textual; the exact versions the app is verified against are pinned in `requirements.txt`
(see [`RUN.md`](RUN.md)).

**With pip.** `pip install --user .` installs the same `taskboard` command. If the shell says
it is not recognized, your Python user-scripts folder is not on PATH; this prints it:

```powershell
python -c "import os, sysconfig; print(sysconfig.get_path('scripts', f'{os.name}_user'))"
```

**From source.** See [`RUN.md`](RUN.md): a virtual environment and `python -m taskboard`.

## Quick start

```powershell
taskboard
```

The first run creates your board and seeds it with demo data. Press `?` in any view for its
help — what the view is for, what its marks mean, an example and its keys; inside help, `m`
shows the full keymap and `?` opens the command palette. `q` quits.

## Views

| Key | View | One line |
|-----|------|----------|
| `1` | **Lanes** | One panel per project with its load and due work; `Tab` switches the grid (default) and the classic waves layout |
| `2` | **Agenda** | Every dated task on one shared day axis, by urgency |
| `3` | **Gantt** | The whole board on a window fitted to the open work, with a date ruler on top |
| `4` | **Kanban** | Every task in its phase column; `Tab` cycles grouped, matrix and lanes layouts |
| `5` | **Focus** | Pinned tasks and pinned projects, in five layouts (`Tab`) |
| `6` | **Chains** | The chain map: who waits on whom, per project — the ready/waits/late marks, the critical chain, and the per-chain `dates` rule on screen |
| `7` | **Flow** | Read-only: time in phase, a phase × week heatmap, weekly throughput |
| `8` | **Standup** | Team mode: one row per teammate — load, top task, sync age |
| `9` | **People** | Team mode: one lane per teammate; their cards are read-only |
| `0` | **Setup** | Team & calendar configuration (shared folder, roster, working days, national holidays), edited in the app with live health checks |

**Gantt.** Every project has a row. The window fits the open work (from half a day to a week
per cell, the smallest that holds it); when rows run out, projects fold to one span row
(`▸ name  N open`) while the selected task's project stays open (`▾`). Finished work folds into
a `✓n` count. Each row ends in one due chip (`▲3d` late, `today`, `Oct 6`, `no due`), and `↳`
marks a task waiting on open work. The two rows on top are the ruler: months, day numbers,
and the selected task's exact start and due (`⟦━⟧`).

## Schedule, plan finish & working-day calendar

- **Projected plan finish (`ends <date> · <gap>` and `┤`).** On Gantt rows, Kanban project bands, and Chain Map headers, each project computes its projected finish from its dated tasks and draws a vertical `┤` finish cap alongside any committed project due date (showing spare margin or overrun). Shifting a linked task reports the change (`ends A → B`) in the move toast.
- **Date words in editors.** Date fields in task and project dialogs accept concise date words alongside ISO dates, refusing invalid expressions in place instead of silently coercing them.
- **Working days, national holidays & per-step countries.** Configure the board's working-day calendar in **Setup (`0`) → Calendar**: choose working days, toggle built-in country holiday calendars (e.g., Mexico, United States, Germany, India, Czech Republic), add `own days off` or `not a day off` overrides, preview dates, and save with `ctrl+s`. Schedule counters follow the active Setup unit (calendar days or working days `wd`), and individual tasks can override their country/team calendar where needed.

## Keys

The key bar at the bottom shows the keys that work in the current view; `;` switches it
between the short and the full layer. Every key below is also in the command palette.

| Key | Name | One line |
|-----|------|----------|
| `?` | Help | Per-view help (usage, legend, example, keys, and the global keys such as `R` and `S`); `m` there for the full map |
| `;` | More | Toggle the key bar's layer |
| `q` | Quit | Quit |
| `B` | Boards | The home of your boards: one card per board; `Enter` opens one (see [Boards](#boards)) |
| `1`–`6`, `7`–`9`, `0` | Views | See [Views](#views) |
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
| `p` / `P` | Projects | Add a project / manage projects |
| `f` | Phases | Add, rename, reorder or delete the board's phases |
| `s` `g` `z` | Kanban | Sort, group, collapse the last phase |
| `K,shift+up` / `J,shift+down` | Kanban | Move the selected card's project one place up or down in the board's project order (project grouping, or matrix in any grouping); the kanban and gantt keep this order, the presentation's ranked projects keep their rank and unranked projects follow the board order (`K`/`J` in the presentation) |
| `F` / `/` / `esc` | Focus, filter | Kanban and gantt: focus one project / filter tasks / clear |
| `Tab` | Layout | Cycle the layouts of kanban, focus and lanes |
| `A` | All boards | The agenda of every board: a lane per board with a dot per due day, the chosen day's tasks below; `enter` opens a task on its board (also on the home) |
| `N` | Added list | Every task of every board in the order you added it, newest first (`o` flips it): when it was added (`≈` from history, `?` unknown), a box per phase, and the cursor's task in full beside the list; `v` shows archived tasks, `enter` opens a task on its board, `esc` or `N` closes. Nothing here edits a task |
| `n` | Capture | A full-screen notes pad: type, and separate notes with a `____` line (`alt+l` inserts one); beside each note, the project of any board that matches it best, with the words that matched. `alt+d` turns the cursor's note into a task there, `alt+o` picks the next suggestion, `alt+n` a new project, `alt+a` reviews every note, `alt+i` attaches the clipboard image, `alt+u` undoes the last dump (kept 7 days), `ctrl+v` pastes the clipboard's text at the cursor, `ctrl+c` copies the selection out, `esc` closes. The pad lives in `~/.taskboard/inbox.json` |
| `@` | People directory | Who you owe what: the people of `~/.taskboard/people.json` (most late first) beside the chosen person's open tasks of every board, each with the note line that mentions them and a `late · today · open` box; `enter` opens a task on its board, `n`/`e` add and edit a person, `/` finds a name. Not view `9` (the team's `People`) |
| `#` | Tags | Kanban and gantt: open the tag picker over every active board — `* every board` first, then each tag by name with its project count, open-task count and boards; `↑↓`/`k j` move, `↵` composes the lens, `esc` cancels. In a lens, `↵` on another board's row opens that task on its board and `esc` leaves the lens (search, then focus, then the lens) |
| `%` | Milestone classes | The classes of `~/.taskboard/marks.json`: `n`/`e` add and edit a class, `space` hides or shows it, `%` or `esc` closes |
| `R` / `S` | Present / Standup | Present the selected task's project, or every project (`3`), with gantt + brief, export the HTML deck / show the week's standup |
| `H` | Report | Export an HTML report into the open board's `reports/` folder: `b` the workspace (filters, print, "download this view"), `c` the deck, `a` both; scope `o` all loaded boards (the default) or `p` the current project (the selected task's, else the focused one); the toast names the file, and `o` opens it while the toast is up (10 s). It sits on the key bar. The file lands beside the open board, and scope `o` writes every loaded board into it: do not export into a folder shared with people who should not see all your boards |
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
- **Projects.** `p` adds one; `P` manages them (edit, archive, delete). Archiving a project
  archives its open tasks too; deleting a project moves its tasks to the Inbox.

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

## Team mode

Team mode syncs boards through any shared folder — a synced drive or a git checkout works the
same. Turn it on in **Setup** (`0`): the shared folder, who you are, which projects are shared, the
roster, and a time in minutes after which a teammate whose board has not synced is shown as
stale. The app syncs every 30 minutes. The folder holds `team.json` (the roster and
shared projects) and one `board.<user>.json` per person. Teammates' cards appear read-only in
**Standup** (`8`) and **People** (`9`). Setup checks the folder as you edit and says what is
wrong.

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
keeps both). The toast names the file, and `o` opens it while the toast is up (10 s); `esc`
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

## Frameless window (WezTerm)

Windows Terminal always draws a title bar, so use [WezTerm](https://wezterm.org). This repo
ships a config, [`wezterm.lua`](wezterm.lua): no window decorations, no tab bar, a dark
background. Load it with `wezterm --config-file wezterm.lua`, or copy it to `~/.wezterm.lua`.

- It opens your normal shell; uncomment `default_prog` in the file to boot straight into
  `taskboard`.
- `Ctrl+Shift+B` toggles the window frame and `F11` borderless fullscreen (WezTerm keys).
- Keep it on top with PowerToys **Always On Top** (`Win+Ctrl+T`).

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
| `people.json` | The people you mention, for every board: handle, name, role, a note; written only when you add or edit a person (never sent to a team folder) |
| `people.json.corrupt` | A copy of an unreadable `people.json`, kept before the app starts with no people |
| `marks.json` | The milestone classes, for every board: id, name, shape, colour, hidden; written only when you add, edit or hide a class (never sent to a team folder) |
| `marks.json.corrupt` | A copy of an unreadable `marks.json`, kept before the app starts with no classes |
| `open/` | One small file per window per open board (when it opened, its process id), removed when the window leaves the board; another window opening the same board says so once |

Never commit a real board: the repo's pre-commit hook (`tools/precommit_privacy.py`) refuses
files that carry your board's text.

## Command line

| Command | What |
|---------|------|
| `taskboard` | Run the app: the home when you have several boards, else `~/.taskboard/board.json` |
| `taskboard --board PATH` | Run it on another board file, and add that file to your boards (an archived one comes back) |
| `taskboard --open PATH` | Open an existing board file without adding it to your boards: the head row says `<name> · not listed`, the home does not open at start, and projects cannot be moved out of it |
| `taskboard --report [PROJECT]` | Write the workspace and deck HTML reports of a board (it asks which, when you have several) and exit |
| `taskboard --report-kind {workspace,deck,both}` | With `--report`: which report to write (default `both`) |

`python -m taskboard` is the same command.

## Development

See [`RUN.md`](RUN.md) for the environment, the test suite and the privacy hook. CI runs the
suite on pushes to `main` and on pull requests (`.github/workflows/ci.yml`).

```
taskboard/
  __main__.py     command line
  app.py          the App: views, selection, keys, team sync timer
  keymap.py       every key binding (the one source of the key bar and the palette)
  views.py        the view renderers, nav order and per-view help
  modals.py       editors, pickers, help and other modal screens
  models.py       Project / Task / Board: JSON store, seeding, rescue
  history.py      the log of phase moves and added tasks (history.jsonl)
  team_sync.py    team mode: the shared folder's files, merge, health check
  report.py       the old static report (no longer written by `--report`) and the due-date helpers the new reports use
  ribbon.py       the bottom clock ribbon
  wave.py         the lanes waves engine
  taskboard.tcss  styles
tests/            pytest suite
tools/            privacy sweep and pre-commit check
docs/             screenshots and a sample report
wezterm.lua       frameless WezTerm config
```

## Colours

Eight project colours (lime, green, sky, blue, indigo, violet, fuchsia, pink); red, amber and
teal are kept for overdue, for due today, and for today and the filter field. Boards saved with a retired colour are remapped
once on load.

## History

- **Columns was retired**: the kanban is the same phase grid and loses nothing, so the views
  were renumbered.
- Key `6` is free: it belonged to the aperture widget view, which was removed.

## Limitations

- Raw image opening is Windows-only; macOS and Linux are untested.
- The Standup and People views need team mode.
- A real board is never part of this repo; the screenshots use the seeded demo data.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 José Javier Granados Hernández.
