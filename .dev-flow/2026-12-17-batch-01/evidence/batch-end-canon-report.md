# Batch-end canon fold — batch 2026-12-17-batch-01

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten to their new truth. The batch's four increments are folded in the order
they ran (incT1, incT2, incT3, incT4), each with its HLRs in id order and then its LLRs in id
order, after the rows of `2026-12-11-batch-02`. The new row count matches each increment file's
own counts section (8+36, 9+35, 9+47, 9+37).

## Counts

- Rows added: 190 (44 incT1, 44 incT2, 56 incT3, 46 incT4)
- Rows amended: 31
- Rows superseded: 0 (the four increments list no superseded canon row; every existing row the
  batch touches keeps its behaviour and gains the new case beside it)

The 190 added statements are the increment files' statements verbatim after their E1/E3/E5
amendments — including incT1's R-E4-1 amendments to LLR-5607.3 and LLR-5608.1, incT3's E4
addenda (LLR-5622.6, LLR-5626.5) and R-E5-1/R-E5-2 amendments (HLR-5624, LLR-5624.4, LLR-5624.7,
LLR-5624.8) and incT4's R-E5-3 amendment (HLR-5635, LLR-5635.5). Three
statements keep intentional runs of inner spaces from their requirement files (LLR-5604.2's
`Tags  · in use`, LLR-5607.5's key line, LLR-5639.4's `% Milestone classes  · every board`);
no added statement holds a literal `|`, so no added statement needed `\|` escaping. The
amended LLR-2203.1's added lens-label form escapes its two literal pipes as `\|`.

## Amended rows

Old and new text are the changed clause with its surrounding words; the whole statement of
each row is in `REQUIREMENTS.md`.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-404 | … a name that is not a non-empty text and a date that is neither text nor empty being ignored; a roster entry's name … | … being ignored, a synced project's `tags` taken through `Project.from_dict`'s normalisation (HLR-5603), an existing board project's tags left unchanged (LLR-5603.7); a roster entry's name … | HLR-5603/LLR-5603.6/LLR-5603.7 — a synced project's `tags` is a field the entry holds, read through the same loading rule, while an existing board project keeps its own tags |
| LLR-404.1 | … archived / pinned the value True only for the boolean True; apply_config_to_board shall, … | … archived / pinned the value True only for the boolean True, and shall read `tags` through the tags loading rule (HLR-5603: hostile list, type, control, length and count rules); apply_config_to_board shall, … | HLR-5603/LLR-5603.1/LLR-5603.6 — `Project.from_dict` reads `tags` through the normalisation rule |
| LLR-2102.1 | … both in _PROJECT_KEYS; Project.from_dict … Board._to_dict shall drop present_rank when it is None (the shipped show_in_present is True drop applies unchanged); … | … both in _PROJECT_KEYS, which also includes `tags` (LLR-5601.1); Project.from_dict … Board._to_dict shall drop present_rank when it is None and `tags` when it is empty (the shipped show_in_present is True drop applies unchanged); … | LLR-5601.1, HLR-5601 — `_PROJECT_KEYS` gains `tags`; `_to_dict` drops `tags` when empty |
| HLR-2102 | … then the others, board order breaking ties; … every other view shall keep the board's project order. | … then the others in the board's file order, board order breaking ties; … every other view shall keep the board's project order; the board's file order is user-orderable in the kanban by `K`/`J` (`Board.move_project`), which leaves every `present_rank` value unchanged — ranked presentation projects keep their rank order and unranked projects keep the board-order tie-break and therefore follow a move. | HLR-5614/LLR-5614.4 — the file order is now user-orderable by `K`/`J` (`Board.move_project`), while `present_rank` stays untouched and unranked projects follow the moved board order |
| HLR-1103 | … the whole-cascade, milestones and migration branches keep their current behavior. | … the whole-cascade, milestones and migration branches keep their current behavior; the session undo stack gains a non-task `project_order` entry kind restored by `action_undo`'s own branch with the notice `Project order undone — the projects are back as they were.` (LLR-5615.4). | HLR-5615/LLR-5615.2–.4 — project-order undo entries live beside task entries, with their own notice |
| LLR-1103.1 | … the other branches and the stale-skip stay exactly as shipped. | … the other branches and the stale-skip stay exactly as shipped, and `action_undo` gains a `project_order` branch before the single-task fall-through restoring the recorded project order and notifying `Project order undone — the projects are back as they were.` (LLR-5615.2-.4). | LLR-5615.2–.4 — the new undo branch and notice |
| HLR-109 | … its nine views and their keys, ? as the per-view help, … | … its nine views and their keys (including the kanban's `K,shift+up` and `J,shift+down` project-order move, LLR-5617.4), ? as the per-view help, … | HLR-5617/LLR-5617.4 — README keeps "describe the app as shipped" true with the new kanban keys |
| LLR-104.1 | … and name each view with its key from VIEW_KEYS. | … name each view with its key from VIEW_KEYS, document the kanban's `K,shift+up` and `J,shift+down` bindings with the seat's exact spellings in its key table and describe the kanban project-order move (LLR-5617.4). | HLR-5617/LLR-5617.4 — the README key table and kanban prose document the project-order move |
| HLR-2606 | When the operator presses `#` on the main screen or the home, the system shall open the marks manager … its frame a pure render `views.render_marks(directory, sel, w, h)` (increment 002, the ARQ's A-1 fold), one row per class … `#` shall close it too; … | When the operator presses `%` on the main screen or the home, the system shall open the marks manager … its frame a pure render `views.render_marks(directory, sel, w, h)` (increment 002, the ARQ's A-1 fold) whose head row reads `% Milestone classes`, one row per class … `%` shall close it too; … | HLR-5627/LLR-5627.1/LLR-5627.2 and LLR-5639.4 — `#` is the tag picker; the marks manager moves to `%`, closes on `%`, and its head names the `%` key |
| LLR-2606.1 | … `Key("number_sign", "#", "marks_manager", "Milestone classes", group="misc", bar=False)` … with priority bindings `escape,number_sign` (close), … | … `Key("percent_sign", "%", "marks_manager", "Milestone classes", group="misc", bar=False)` (… moved from `number_sign`/`#` to `percent_sign`/`%` by LLR-5627.1) … with priority bindings `escape,percent_sign` (close), … | LLR-5627.1/LLR-5627.2/LLR-5627.4 — the seat row and the manager's close binding move to `%` |
| HLR-2706 | … when the marks manager opens (#), … | … when the marks manager opens (%), … | HLR-5627/LLR-5627.1 — the directory refresh is reached on `%` |
| HLR-2203 | … with one active board there shall be no chip. The presentation's head rows and the search bar shall carry no chip. | … with one active board there shall be no chip. While a lens is open, `Board.label` is the lens label `(<word> · <B> board(s) · <P> project(s), "lens")` and the head row of the kanban and the gantt (the only main-screen views a lens can be in) opens with the lens chip ` <word> ` in bold `#0d1117` on `#2dd4bf`, followed by ` <B> boards · <P> projects ` in mut, in place of the board chip, keeping the shipped width rules and too-narrow fallback; `"lens"` is never a board colour and ordinary board chips are unchanged. The presentation's head rows and the search bar shall carry no chip. | HLR-5623/LLR-5623.2, HLR-5634/LLR-5634.1/LLR-5634.2 — the head-row chip becomes the lens chip in the kanban and gantt |
| LLR-2203.1 | … models.Board shall carry self.label: tuple[str, str] \| None = None, never written to the file; views shall provide board_chip(label) -> str ("" for None, else [b #0d1117 on <HEX of the colour, violet's for an unknown one>]  + escape( the name fit to 24 cells and right-stripped ) +  [/] ), … at mount, at a switch and after every registry change. | … Board.label's pair gains the lens form `(<word> · <B> board\|boards · <P> project\|projects, "lens")` while a lens is on (`"lens"` is never a board colour, LLR-5623.2); views shall provide board_chip(label) -> str ("" for None; a lens label `label[1] == "lens"` draws `[b #0d1117 on #2dd4bf] <word> [/][#8b98a5] <rest> [/] ` with `<word>` escaped and `<rest>` `<B> boards · <P> projects`, LLR-5634.1; else the shipped board chip), … at mount, at a switch and after every registry change, and to the lens label while a lens is on. | HLR-5623/LLR-5623.2, HLR-5634/LLR-5634.1 — `Board.label` gains the lens tuple, `board_chip` draws the lens chip, and the app sets the lens label while a lens is on |
| LLR-2607.2 | … `README.md` shall document the directory, the seat's encoding, the manager's keys and the `/#cls` filter. | … `README.md` shall document the directory, the seat's encoding, the manager's keys, the `/#cls` filter, and the keys `%` for the milestone classes and `#` for the tag picker in the kanban and the gantt, not `#` for the manager (LLR-5627.1). | LLR-5627.1 — the README names the moved `%` key and the `#` tag picker |
| LLR-2606.3 | … every row exactly `w` cells of explicit-style `Text` pieces, the people view's pattern (`render_people_directory`, `views.py:8511`). | … every row exactly `w` cells of explicit-style `Text` pieces, the people view's pattern (`render_people_directory`, `views.py:8511`), and its head row reading `% Milestone classes  · every board · marks.json` — the opening token `% Milestone classes` in bold accent, the rest in dim — never `# Milestone classes` (LLR-5639.4). | LLR-5639.4 (moved from incT3, E3-T3-6/R-E3-3) — `render_marks`'s head text moves to `%` |
| HLR-2402 | While the open board has a chip (Board.label set: more than one active board, or an unlisted board), the presentation's hint row shall open with the open board's chip ( <name>  in bold board-background ink on the board's colour, the name cut to 24 cells) and one space, … | While the open board has a chip (Board.label set: more than one active board, or an unlisted board, or a lens label while a lens is open), the presentation's hint row shall open with the open board's chip ( <name>  in bold board-background ink on the board's colour, the name cut to 24 cells; a lens label's chip is ` <word> ` in bold `#0d1117` on `#2dd4bf` followed by ` <B> boards · <P> projects ` in mut, LLR-5634.3) and one space, … | HLR-5634/LLR-5634.3 — the presentation's key line opens with the lens chip |
| LLR-2402.1 | taskboard/views.py shall provide board_chip_text(label) -> Text (the board_chip of a Text:  <name cut to 24>  bold #0d1117 on board_hex(colour), then a space; empty for no label); … | taskboard/views.py shall provide board_chip_text(label) -> Text (the board_chip of a Text:  <name cut to 24>  bold #0d1117 on board_hex(colour), then a space, and for a lens label ` <word> ` in bold `#0d1117` on `#2dd4bf` then ` <rest> ` in mut, LLR-5634.1; empty for no label); … | HLR-5634/LLR-5634.1/LLR-5634.3 — `board_chip_text` returns the lens chip for a lens label |
| HLR-2408 | While the open board has a chip (Board.label set), the milestone offer's title … | While the open board has a chip (Board.label set; a lens label draws the lens chip, LLR-5634.1), the milestone offer's title … | HLR-5634/LLR-5634.1 — both titles using `board_chip_text` show the lens chip in a lens |
| LLR-2408.1 | … TaskboardApp._init_team_mode shall pass self.board.label. | … TaskboardApp._init_team_mode shall pass self.board.label; board_chip_text draws the lens chip when the label is a lens label (LLR-5634.1), so a lens open shows the lens chip in both titles while their wrapping and key line are unchanged. | LLR-5634.1 — consequence for the two titles |
| HLR-303 | … at risk when the project is at risk and its due date — and shall draw no per-column group header. | … at risk when the project is at risk and its due date — and shall draw no per-column group header; while a lens is open, a project band's rule opens with its origin board's chip ` <name> ` (flattened to one line and cut to 14 cells, in bold `#0d1117` on the board's colour, then one space in mut) before the shipped `▐ …` facts, the high band's rule and the Inbox band keep no board chip, and each matrix project row, each project lane label and every card in a priority/horizon grouping carries a one-cell `▌` board mark in its origin board's colour (LLR-5631.1-.8). | HLR-5631/LLR-5631.1/LLR-5631.5–.8 — the band rule's board chip and the other kanban presentations' board marks |
| LLR-303.1 | … The high band's rule: ──  (frame), high bold ink,  N open · P project(s) (mut, N the cards it draws, P their projects). | … The high band's rule: … While a lens is open, a project band's rule opens with its origin board's chip — ` <name> ` flattened to one line and fitted to 14 cells in bold `#0d1117` on the board's colour (violet for an unknown colour), then one space in `mut` (`#8b98a5`) — before the shipped `▐ …` facts; the shipped facts drop in their shipped order before the chip, and the high band's rule and the Inbox band keep no board chip (LLR-5631.1-.5). | HLR-5631/LLR-5631.1/.4/.5 — the chip fact leads the rule and the facts shed before it |
| LLR-101.11 | … the Inbox is named Inbox in dim. | … the Inbox is named Inbox in dim; while a lens is open, the span label begins with `▌` in the project's origin board colour (violet for an unknown colour, not bold) immediately before `▾`/`▸`, and the shipped label runs in one fewer cell (`label_w - 1`), keeping its facts and shed order (LLR-5632.1-.2). | HLR-5632/LLR-5632.1/.2 — the gantt's span label carries its board mark in a lens |
| HLR-2103 | … Every project name and task title shall paint literally, whatever markup characters it holds. | … While a lens is presented in view 3, each project header label begins with `▌` in the project's origin board colour before the caret and `■`, and the shipped label runs in one fewer cell, keeping its facts and shed order (LLR-5633.1-.2). Every project name and task title shall paint literally, whatever markup characters it holds. | HLR-5633/LLR-5633.1/.2 — view 3's project labels carry their board mark in a lens |
| LLR-2103.1 | … below PRESENT_MIN_WIDTH the narrow frame of render_present. | … below PRESENT_MIN_WIDTH the narrow frame of render_present; while a lens is presented in view 3, the project header label begins with `▌` in the project's origin board colour (`board_hex`, violet for an unknown colour) immediately before the cursor caret (`⟦`/`▾`/`▸`) and the `■` chip, and the shipped label runs in `label_w - 1` cells after the marker, keeping its facts and shed order (LLR-5633.1-.2). | HLR-5633/LLR-5633.1/.2 — same, on the seat that lays the label out |
| HLR-1001 | … and the presentation shall export what it shows to SVG and PNG at the shipped report's destination convention. | … and the presentation shall export what it shows to SVG and PNG at the shipped report's destination convention; while a lens is open, `R` opens the presentation on the lens — views 1/2 present the selected task's project of the lens (else the focused project, else the lens's first visible project) and view 3 presents every shown project of the lens, refusing with `No project to present.` when no project is visible — and the lens presentation's curation keys (`space`, `a`, `u`, `K`/`J`/`shift+↑↓`) are refused while the three views, view cycling and `x` export still work (LLR-5635.1-.5). | HLR-5635/LLR-5635.1–.5 — `R` presents the lens and its curation is refused, R-E5-3 |
| LLR-1001.2 | … The markup census names the presentation seat exempt like the board seat: render_present builds Rich markup with escape (D-405 family). | … The markup census names the presentation seat exempt like the board seat: render_present builds Rich markup with escape (D-405 family). While a lens is open, `R` opens the presentation on the lens: views 1/2 present the selected task's project of the lens (else the focused project, else the lens's first visible project) and view 3 presents every shown project of the lens; no visible project → the `No project to present.` toast; curation (`space`, `a`, `u`, `K`/`J`/`shift+↑↓`) is refused with the lens message (`<Verb> works on one board — esc leaves the lens first.`, markup off, title the lens title) opening no hidden picker and writing no `show_in_present` or `present_rank`, while the three views, view cycling and `x` export still work (LLR-5635.1-.5). | HLR-5635/LLR-5635.1–.5 — `R` in a lens and the curation refusal, R-E5-3 |
| LLR-4501.7 | The deck `x` writes shall hold the presented board as its only board. | While no lens is open, the deck `x` writes shall hold the presented board as its only board; in a lens, the deck shall hold one board lane per origin board of the lens's projects in scope (each with its own registry id, name and colour, read through `lens.origin`), still inside the open board's `reports/` folder, and in views 1/2 only the presented project's origin board lane (LLR-5636.1-.4). | HLR-5636/LLR-5636.1/.4 — a lens deck carries one lane per origin board, not only the presented board |
| LLR-4501.3 | While the presented board is in the registry and no task … with every held task's `urls` cleared. | While no lens is open, and while the presented board is in the registry and no task … with every held task's `urls` cleared; in a lens the deck adds the origin board lanes and board names (HLR-5636), so it is not byte-identical to `H`'s single-board deck. | HLR-5636 — byte-identity to `H`'s single-board deck holds only while no lens is open |
| LLR-4501.4 | While the registry lists only the presented board and none of its projects or tasks … with every held task's `urls` cleared. | While no lens is open, and while the registry lists only the presented board and none of its projects or tasks … with every held task's `urls` cleared; in a lens the deck adds the origin board lanes and board names (HLR-5636), so it is not byte-identical to `H`'s single-board deck. | HLR-5636 — same, for view 3 |
| HLR-4654 | The system shall write the same deck from `x` as at base. | The system shall write the same deck from `x` as at base while no lens is open; a lens's deck adds one board lane per origin board (HLR-5636). | HLR-5636 — the base-deck identity holds only while no lens is open |
| LLR-4654.1 | When `x` is pressed in any view, the system shall write a deck byte-identical to the deck base writes for the same board, view, scope and day. | While no lens is open, when `x` is pressed in any view, the system shall write a deck byte-identical to the deck base writes for the same board, view, scope and day; in a lens the deck holds one board lane per origin board (HLR-5636) and is not byte-identical to base's single-board deck. | HLR-5636/LLR-5636.1 — same, on the LLR row |

## Superseded rows

None — no increment lists a superseded canon row; every existing row the batch touches is
amended in place.

| Id | Old statement | Status now | Why |
|---|---|---|---|

## Status notes

| Id | Status before | Status after |
|---|---|---|
| HLR-404 | active | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.6/LLR-5603.7) |
| LLR-404.1 | active | active (amended by 2026-12-17-batch-01, HLR-5603/LLR-5603.1/LLR-5603.6) |
| LLR-2102.1 | active | active (amended by 2026-12-17-batch-01, LLR-5601.1) |
| HLR-2102 | active | active (amended by 2026-12-17-batch-01, HLR-5614/LLR-5614.4) |
| HLR-1103 | active | active (amended by 2026-12-17-batch-01, HLR-5615/LLR-5615.2/LLR-5615.3/LLR-5615.4) |
| LLR-1103.1 | active | active (amended by 2026-12-17-batch-01, LLR-5615.2/LLR-5615.3/LLR-5615.4) |
| HLR-109 | active | active (amended by 2026-12-17-batch-01, HLR-5617/LLR-5617.4) |
| LLR-104.1 | active | active (amended by 2026-12-17-batch-01, HLR-5617/LLR-5617.4) |
| HLR-2606 | active | active (amended by 2026-12-17-batch-01, HLR-5627/LLR-5627.1/LLR-5627.2/LLR-5639.4) |
| LLR-2606.1 | active | active (amended by 2026-12-17-batch-01, LLR-5627.1/LLR-5627.2/LLR-5627.4) |
| HLR-2706 | active | active (amended by 2026-12-17-batch-01, HLR-5627/LLR-5627.1) |
| HLR-2203 | active | active (amended by 2026-12-17-batch-01, HLR-5623/LLR-5623.2/HLR-5634/LLR-5634.1/LLR-5634.2) |
| LLR-2203.1 | active | active (amended by 2026-12-17-batch-01, HLR-5623/LLR-5623.2/HLR-5634/LLR-5634.1) |
| LLR-2607.2 | active | active (amended by 2026-12-17-batch-01, LLR-5627.1) |
| LLR-2606.3 | active | active (amended by 2026-12-17-batch-01, LLR-5639.4) |
| HLR-2402 | active | active (amended by 2026-12-17-batch-01, HLR-5634/LLR-5634.3) |
| LLR-2402.1 | active | active (amended by 2026-12-17-batch-01, HLR-5634/LLR-5634.1/LLR-5634.3) |
| HLR-2408 | active | active (amended by 2026-12-17-batch-01, HLR-5634/LLR-5634.1) |
| LLR-2408.1 | active | active (amended by 2026-12-17-batch-01, LLR-5634.1) |
| HLR-303 | active | active (amended by 2026-12-17-batch-01, HLR-5631/LLR-5631.1/LLR-5631.5/LLR-5631.6/LLR-5631.7/LLR-5631.8) |
| LLR-303.1 | active — amended 2026-12-08-batch-01, R-A2-7/LLR-5014.1: the band rule gains the plan-finish fact ends ‹Mon D› · ‹gap› before the project due fact (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.1) | active — amended 2026-12-08-batch-01, R-A2-7/LLR-5014.1: the band rule gains the plan-finish fact ends ‹Mon D› · ‹gap› before the project due fact (amended by 2026-12-11-batch-01, HLR-5413/LLR-5414.1) (amended by 2026-12-17-batch-01, HLR-5631/LLR-5631.1/LLR-5631.4/LLR-5631.5) |
| LLR-101.11 | active | active (amended by 2026-12-17-batch-01, HLR-5632/LLR-5632.1/LLR-5632.2) |
| HLR-2103 | active | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) |
| LLR-2103.1 | active | active (amended by 2026-12-17-batch-01, HLR-5633/LLR-5633.1/LLR-5633.2) |
| HLR-1001 | active | active (amended by 2026-12-17-batch-01, HLR-5635/LLR-5635.1/LLR-5635.5) |
| LLR-1001.2 | active | active (amended by 2026-12-17-batch-01, HLR-5635/LLR-5635.1/LLR-5635.5) |
| LLR-4501.7 | active | active (amended by 2026-12-17-batch-01, HLR-5636/LLR-5636.1/LLR-5636.4) |
| LLR-4501.3 | active | active (amended by 2026-12-17-batch-01, HLR-5636) |
| LLR-4501.4 | active | active (amended by 2026-12-17-batch-01, HLR-5636) |
| HLR-4654 | active | active (amended by 2026-12-17-batch-01, HLR-5636) |
| LLR-4654.1 | active | active (amended by 2026-12-17-batch-01, HLR-5636/LLR-5636.1) |

## Listed but not amended

- **incT1's checked rows** — HLR-402/LLR-402.1 (control-byte rule reused), LLR-001.4 (the
  62-column box), LLR-403.1 (grid and details rules), HLR-2407/LLR-2407.1 (form keys and key
  line), LLR-604.5 (Linked dates select), LLR-5424.1–.5 (Team select and country storage),
  LLR-5545.3 (date placeholders), HLR-2602/LLR-2602.1 (write-only-when-set) stay active and
  unchanged; no incT1 row is superseded.
- **incT2's not-amended rows** — HLR-104 ("groups in board order" already reads the moved
  `board.projects`), HLR-305/LLR-305.1/LLR-301.1 (kanban bands still read `_kanban_groups`),
  HLR-2105/HLR-2405/LLR-2105.1 (view 3's `present_order` keys unchanged), HLR-603/LLR-603.1
  (milestones are never selectable cards), HLR-308/LLR-308.1 (`?` derives from `KEYMAP`),
  HLR-1603/LLR-1603.1 (help band reads `bar_keys`), HLR-2304/LLR-2304.1 (archive still repairs
  duplicates; `present_rank` untouched), HLR-3105/LLR-3105.1 (`H` report follows
  `board.projects`), HLR-2202/LLR-2202.1 (`switch_board` clears the stack), HLR-3005 (no
  layout change) stand.
- **incT3's staying rows** — HLR-2203/LLR-2203.1 ordinary chip, HLR-2402/HLR-2408, HLR-601/
  LLR-601.2, HLR-2401/LLR-2401.2, LLR-2202.1, HLR-005/LLR-005.1, HLR-008/LLR-007.1 and
  LLR-2608.2 stand; LLR-2606.1's `?`/palette listing is re-asserted in LLR-5627.4, and the
  manager head text moved to incT4 under R-E3-3. The `#`/`%` test re-baselines listed in incT3
  §8 are test-side changes, not canon rows.
- **incT4's standing rows** — HLR-4501 and LLR-4501.1/.2 stand (the deck is still written to
  the open/presented board's `reports/` folder under the shipped names; the lens changes are
  carried by LLR-4501.7/.3/.4 and HLR-4654/LLR-4654.1); HLR-4502/LLR-4502.1–.5 are confirmed
  and tightened for lenses by LLR-5636.5 with their clauses unchanged; HLR-3106/LLR-3106.1 are
  unchanged, reaffirmed by LLR-5636.6; HLR-2607/HLR-2608 are unchanged. HLR-2204/LLR-2204.1,
  HLR-2201/2202, HLR-2404 (superseded by HLR-4504), HLR-4504, HLR-3101/LLR-3101.3 and
  HLR-3105/LLR-3105.1 need no amendment.

## Ambiguous / judgment calls

1. **HLR-4501 is left unchanged.** incT4 §8's bullet groups HLR-4501 with LLR-4501.1/.2/.7 but
   says only that LLR-4501.7 "is amended" and that .1/.2 "stand". HLR-4501's statement — the
   deck of the presentation's scope is written into the presented board's `reports/` folder —
   remains true in a lens because `LensBoard.path` is the open board's path; the lens-deck
   changes live in LLR-4501.7, LLR-4501.3/.4, HLR-4654 and LLR-4654.1.
2. **HLR-2203, LLR-2203.1 and HLR-2606 are touched by two increments.** incT3 adds the lens
   label tuple and the `%` key move; incT4 adds the lens chip drawing and the `%` head text.
   Each canon row carries the combined new truth once, and its status names ids from both
   increments.
3. **The `%` head text lives with incT4 (R-E3-3).** LLR-2606.3's head-row clause is amended
   from incT4's LLR-5639.4, and its quoted head keeps LLR-5639.4's double space before `·`
   (`% Milestone classes  · every board · marks.json`). HLR-2606's `%` key clauses are
   incT3's; its head clause is the same rendered string's first token.
4. **No row is superseded.** Every touched row still holds for the board-only case and gains
   the lens/tags/order case beside it (HLR-404/LLR-404.1 add fields; HLR-2102 and
   LLR-2102.1 keep the shown/rank rules; HLR-1103/LLR-1103.1 keep the task undo branch;
   HLR-1001/LLR-1001.2 keep the board-only presentation; the deck rows keep base identity
   while no lens is open). The superseded table is therefore empty.
5. **E1/E3/E5 amendments are folded as the increment files hold them now.** Examples:
   HLR-5624/LLR-5624.4/.7/.8 (R-E5-1/R-E5-2), LLR-5635.5 (R-E5-3), LLR-5622.6 and
   LLR-5626.5 (E4 addenda from E3-T3-16/E3-T3-19), LLR-5607.3/LLR-5608.1 (R-E4-1), and
   LLR-5639.4 (R-E3-3). incT1's §7 key record and incT2's Windows-first record are unchanged
   by this fold; incT3's §9 and incT4's §5 key records are carried by the new rows alone.
6. **One typo was corrected in the increment's own trace.** incT4 §8 wrote `HLR-3106.1 /
   LLR-3106.1` for the unchanged HTML-escaping requirement; the canon holds HLR-3106 and
   LLR-3106.1 (no HLR-3106.1). trace_check counted HLR-3106.1 as a new active requirement
   and reported `CANON HLR-3106.1 is not in REQUIREMENTS.md`; the reference was corrected to
   HLR-3106 in incT4/01-requirements.md and its test-case row to `HLR-3106/1` in
   incT4/02-test-cases-T4.md. No new canon row was invented; CANON is clean after the
   correction. This left the expected EVID gaps for the four 04-validation.md records.

## Fold check

Structural check:

```
canon lines: 1409 -> 1599
HLR/LLR rows: 1381 -> 1571
rows added: 190 (ids 190, all new to the canon; no duplicate id)
rows amended: 31; rows superseded: 0; every changed status names 2026-12-17-batch-01: True
pre-existing rows whose line changed and are not in the amended list: 0
added statements equal the increment files' statements verbatim: True
rows not ending in ` |`: 0; rows whose column split is not 4: 0
rows holding a control character: 0; file ends with one newline: True
```

trace_check (run from the worktree root with a throwaway HOME):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-17-batch-01/inc*/01-requirements.md" --base 3e5cfa0 --src taskboard --canon REQUIREMENTS.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT1/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT2/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT3/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-01/incT4/01-requirements.md
trace_check: 4 US, 220 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, CANON, 4 gap(s)
```

(The four EVID gaps are the expected missing 04-validation.md records; CANON is clean. Exit
status is 1 because of those four EVID gaps.)
