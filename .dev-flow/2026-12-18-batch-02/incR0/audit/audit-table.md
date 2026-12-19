### A. Per key and context: `?` legend · `?`→`?` palette · what choosing it there does

Cell = legend/palette/choice. Legend: `B` the view's Keys band, `G` the Global line, `–` not listed, `n/a` `?` opens no help there. Palette (`?` then `?`, `modals.CommandPalette`): `P` listed, `–` not listed, `n/a` unreachable. Choice from that palette: `A` acts, `R:mN` refuses with notice mN, `U` changes the board or the app's state but nothing on the screen, `S` nothing changes at all, `X` crash, `–` not listed.

| key | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 0 | B | # | n | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `p` Plan (all) | G/P/R:m1 | G/P/R:m1 | G/P/R:m1 | G/P/A | G/P/R:m1 | G/P/R:m1 | G/P/R:m1 | G/P/R:m1 | G/P/R:m1 | G/P/R:m1 | n/a/n/a/n/a | G/P/R:m2 | n/a/n/a/n/a | n/a/n/a/n/a |
| `Q` New proj (all) | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | n/a/n/a/n/a | G/P/R:m3 | n/a/n/a/n/a | n/a/n/a/n/a |
| `y` Notices (all) | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | G/P/A | n/a/n/a/n/a | G/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `d` Due (swimlanes,agenda,gantt,kanban,focus,chainmap) | B/P/A | B/P/A | B/P/A | B/P/A | B/P/S | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `L` Link (swimlanes,agenda,gantt,kanban,focus,chainmap) | B/P/A | B/P/A | B/P/A | B/P/A | B/P/S | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m4 | n/a/n/a/n/a | n/a/n/a/n/a |
| `O` Move board (swimlanes,agenda,gantt,kanban,focus,chainmap) | B/P/A | B/P/A | B/P/A | B/P/A | B/P/S | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m5 | n/a/n/a/n/a | n/a/n/a/n/a |
| `M` Milestone (swimlanes,agenda,gantt,kanban,focus) | B/P/R:m6 | B/P/R:m6 | B/P/R:m6 | B/P/R:m6 | B/P/S | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m6 | n/a/n/a/n/a | n/a/n/a/n/a |
| `<` Stage− (gantt) | –/–/– | –/–/– | B/P/R:m7 | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |
| `>` Stage+ (gantt) | –/–/– | –/–/– | B/P/R:m7 | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |
| `w` Week later (swimlanes,agenda,gantt,kanban,focus,chainmap) | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m8 | n/a/n/a/n/a | n/a/n/a/n/a |
| `W` Week earlier (swimlanes,agenda,gantt,kanban,focus,chainmap) | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | B/P/R:m8 | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m8 | n/a/n/a/n/a | n/a/n/a/n/a |
| `C` Chain (gantt,chainmap) | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |
| `s` Sort (kanban) | –/–/– | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `g` Group (kanban) | –/–/– | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `z` Collapse (kanban) | –/–/– | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `K` Proj↑ (kanban) | –/–/– | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m9 | n/a/n/a/n/a | n/a/n/a/n/a |
| `J` Proj↓ (kanban) | –/–/– | –/–/– | –/–/– | B/P/R:m10 | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/R:m9 | n/a/n/a/n/a | n/a/n/a/n/a |
| `F` Focus (kanban,gantt) | –/–/– | –/–/– | B/P/A | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `esc` Focus off (kanban,gantt,setup) | –/–/– | –/–/– | B/P/A | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | B/P/A | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `/` Search (kanban,gantt) | –/–/– | –/–/– | B/P/A | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `#` Tags (kanban,gantt) | –/–/– | –/–/– | B/P/A | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `⇥` Layout (kanban,focus,swimlanes) | B/P/A | –/–/– | –/–/– | B/P/A | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | B/P/A | n/a/n/a/n/a | n/a/n/a/n/a |
| `,` Save chain tpl (chainmap) | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | B/P/A | –/–/– | –/–/– | –/–/– | –/–/– | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |
| `␣` Toggle (setup) | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | B/P/S | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |
| `^s` Save (setup) | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | –/–/– | B/P/A | n/a/n/a/n/a | –/–/– | n/a/n/a/n/a | n/a/n/a/n/a |

Contexts: `1` 1 swimlanes · `2` 2 agenda · `3` 3 gantt · `4` 4 kanban · `5` 5 focus · `6` 6 chainmap · `7` 7 flow · `8` 8 standup · `9` 9 people · `0` 0 setup · `B` B home · `#` # lens (kanban, every board) · `n` n capture pad · `p` p Plan.

Notices:

- **m1** `The Plan opens from the kanban: press 4, select a card of the project, then p.`
- **m2** `Plan works on one board — esc leaves the lens first.`
- **m3** `New project works on one board — esc leaves the lens first.`
- **m4** `Link works on one board — esc leaves the lens first.`
- **m5** `Move to board works on one board — esc leaves the lens first.`
- **m6** `a milestone needs a date — give it a due date first`
- **m7** `This task's project has no stages.`
- **m8** `A week shift needs a task with dates.`
- **m9** `Project order works on one board — esc leaves the lens first.`
- **m10** `Portal Globex is already last.`

### B. The owner's words in both palettes

| context | palette | `plan` | `new project` | `notices` | `tray` | `avisos` |
|---|---|---|---|---|---|---|
| 1 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 1 | `ctrl+p` | none | none | none | none | none |
| 2 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 2 | `ctrl+p` | none | none | none | none | none |
| 3 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 3 | `ctrl+p` | none | none | none | none | none |
| 4 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 4 | `ctrl+p` | none | none | none | none | none |
| 5 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 5 | `ctrl+p` | none | none | none | none | none |
| 6 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 6 | `ctrl+p` | none | none | none | none | none |
| 7 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 7 | `ctrl+p` | none | none | none | none | none |
| 8 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 8 | `ctrl+p` | none | none | none | none | none |
| 9 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 9 | `ctrl+p` | none | none | none | none | none |
| 0 | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| 0 | `ctrl+p` | none | none | none | none | none |
| B | `ctrl+p` | none | none | none | none | none |
| # | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| # | `ctrl+p` | none | none | none | none | none |
| n | `ctrl+p` | none | none | none | none | none |
| p | `ctrl+p` | none | none | none | none | none |

### C. `ctrl+p` with an empty query (its discovery rows), per context

- 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, B, #: `Keys`, `Quit`, `Screenshot`, `Theme`
- n, p: `Keys`, `Maximize`, `Quit`, `Screenshot`, `Theme`

### D. What `?` does where it opens no help

- B home: the top screen stays `BoardsHome`; its bottom row after `?`: `←→↑↓ move  ↵ open  n new  e name/colour  x archive  A all boards  esc back  q quit`
- n capture pad: the top screen stays `CaptureView`; its bottom row after `?`: `alt+d dump   alt+o other   alt+r recent   alt+n new project   alt+a review   alt+i image   alt+u undo   ctrl+v`
- p Plan: the top screen stays `PlanView`; its bottom row after `?`: `ctrl+s Keep   esc Close · the draft waits   alt+1…6 Size   alt+0 Size from history ~   alt+s Solo   ↵ New line`

### E. Every choice from the `?`→`?` palette that changed nothing at all (`S`)

- `o` URL: 2, 5, 4, 8, 1, #, 7, 6, 0, 3, 9
- `←` Left: 3, 6, 9, 2, 5, 4, 8, 1, #, 7, 0
- `[` Phase−: 4, 6, 8, 3, #, 5, 7, 0, 2, 1, 9
- `x` Archive: 5, 0
- `O` Move board: 5
- `+` Due+: 5
- `↓` Down: 8, 7, 9, 5
- `→` Right: 0, 3, 6, 9, 2, 5, 4, 8, #, 7
- `M` Milestone: 5
- `-` Due-: 5
- `i` Images: 5
- `␣` Toggle: 0
- `3` Gantt: 3
- `4` Kanban: 4, #
- `e` Edit: 5
- `m` Chain: 6
- `1` Lanes: 1
- `2` Agenda: 2
- `del` Del: 5
- `]` Phase+: 5
- `9` People: 9
- `↵` Details: 0, 5
- `d` Due: 5
- `t` Pin task: 5
- `!` Prio: 5
- `8` Standup: 8
- `S` Standup: 8
- `a` Add: 0
- `5` Focus: 5
- `L` Link: 5
- `T` Pin proj: 5
- `b` Blocked: 5
- `6` Chains: 6
- `7` Flow: 7

Totals: 647 choices — acts 477, acts unseen 47, refuses 44, silent 79.
