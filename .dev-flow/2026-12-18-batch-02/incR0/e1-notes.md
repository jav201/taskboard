# E1 notes — incR0, palette, legends and 80×24 (batch 2026-12-18-batch-02)

Author: the R0 requirements and design agent. Records: `01-requirements.md` (9 HLR, 43 LLR, 9 AT,
52 requirements), `examples/compute_examples.py` + `examples/examples.json`,
`graph-baseline-R0.cw.md`, `graph-R0.cw.md`, `02-test-cases-R0.md`, and the audit under `audit/`.

## 1. The audit (first, as briefed)

**What ran.** `audit/probe_r0.py` opens the real `TaskboardApp` as `taskboard` does
(`__main__.open_app`, P2's three-board fixture, HOME a throwaway folder, TODAY frozen at Friday
2026-12-18, the clipboard stubbed) at 196×62 through `run_test`, in 14 contexts: views 1–9 and 0,
the home `B`, the lens `#` (the kanban on `* every board`), the capture pad `n`, the Plan `p`.
In each it presses `?` (and reads the help's Keys band and Global line), `?` again (the help's
palette, `modals.CommandPalette`: its rows and its rows for the owner's words), and `ctrl+p`
(Textual's palette: its rows with no text and for the owner's words). Then, for every seat key
the help's palette lists in a context, a FRESH app chooses it from that palette and records what
changed: the screen stack, the view, the tray, the lens, the screen's text, the board in memory,
the app's plain attributes (four volatile ones excluded), and every notice — 647 choices, six
parallel parts of about 347 s each. `audit/audit_table.py` turns `audit/audit.json` into the
tables below (`audit/audit-table.md`), never typed.

**What `ctrl+p` really shows (the conductor's question).**
- In every one of the 14 contexts `ctrl+p` opens Textual's own palette, and it lists only
  Textual's system commands: `Keys`, `Quit`, `Screenshot`, `Theme` — plus `Maximize` on the
  capture pad and the Plan, where a text field has the focus (§C below). **No app command**, in no
  view: `plan`, `new project`, `notices`, `tray`, `avisos` all give `No matches found` (§B).
- **The keymap palette is not reachable from `ctrl+p`.** It is reached only by `?` then `?`, and
  only on the main screen: on the home, the capture pad and the Plan `?` opens no help (the home
  holds the key; the capture pad and the Plan type it), so there the keymap palette cannot be
  reached at all (§D).
- **What the owner most likely used.** `ctrl+p` → `Keys` opens Textual's key panel. It lists the
  app's bindings — `p Plan`, `Q New proj`, `y Notices` included — but **in every view the same
  87–88 rows**: `s Sort` and `< Stage−` show in the flow view, where they do nothing
  (`audit/probe-keys-panel.txt`). That matches «me ha ayudado mucho a buscar comandos» and «tenemos
  bindings que aplican según la vista»: the list he found is view-blind. Q-R0-2 asks him.
- The keymap palette (`?` then `?`) finds `plan` and `notices`, but not `new project` (the label
  is `New proj`), `tray` or `avisos` (§B).

### Pasted: `audit/audit-table.md`

### A. Per key and context: `?` legend · `?`→`?` palette · what choosing it there does

Cell = legend/palette/choice. Legend: `B` the view's Keys band, `G` the Global line, `–` not
listed, `n/a` `?` opens no help there. Palette (`?` then `?`, `modals.CommandPalette`): `P`
listed, `–` not listed, `n/a` unreachable. Choice from that palette: `A` acts, `R:mN` refuses with
notice mN, `U` changes the board or the app's state but nothing on the screen, `S` nothing changes
at all, `X` crash, `–` not listed. `ctrl+p` lists none of these keys in any context (§B, §C), so
it has no column.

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
| 1–9, 0, # (11 contexts, identical) | `?`→`?` | `p  Plan` | none | `y  Notices` | none | none |
| all 14 contexts | `ctrl+p` | none | none | none | none | none |
| B, n, p | `?`→`?` | unreachable | unreachable | unreachable | unreachable | unreachable |

(The per-context rows are in `audit/audit-table.md` §B; they are identical across the 11 main
contexts and across the 14 `ctrl+p` contexts.)

### C. `ctrl+p` with an empty query (its rows), per context

- 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, B, #: `Keys`, `Quit`, `Screenshot`, `Theme`
- n, p: `Keys`, `Maximize`, `Quit`, `Screenshot`, `Theme`
- `Keys` (Textual's key panel) in the kanban, the gantt and the flow: 88, 88 and 87 rows, `p Plan`,
  `Q New proj`, `y Notices`, `s Sort`, `< Stage−`, `d Due` listed in all three
  (`audit/probe-keys-panel.txt`).

### D. What `?` does where it opens no help

- B home: the top screen stays `BoardsHome` (the home holds the seat; `?` is refused silently);
  its bottom row: `←→↑↓ move  ↵ open  n new  e name/colour  x archive  A all boards  esc back  q quit`
- n capture pad: the top screen stays `CaptureView` (`?` is typed into the pad); its key line
  `alt+d dump   alt+o other   alt+r recent   alt+n new project   alt+a review   alt+i image …`
- p Plan: the top screen stays `PlanView` (`?` is typed into the field); its key line
  `ctrl+s Keep   esc Close · the draft waits   alt+1…6 Size   alt+0 Size from history ~   alt+s Solo   ↵ New line`

### E. Choices that changed nothing at all (`S`, 79) — state, not view

`o` URL (no URL on the task: 11 contexts), `←`/`→` (no columns: 11/10), `[` Phase− (the task is in
the first phase: 11), the view keys on their own view (`1`…`9`, `4` in the lens), `↓` in 5, 7, 8,
9, `m` Chain in 6 (no move to re-apply), `S` Standup in 8, and in view 5 sixteen task keys
(`↵ e del d L O M x + - t T ! b ] i`): view 5 shows pinned tasks and the fixture pins none, so no
task is selected; in view 0 `↵ ␣ a x` at the setup cursor's row. Totals: 647 choices — acts 477,
acts unseen 47, refuses 44, silent 79, crash 0.

**Reading the audit.**
- `p`, `Q`, `y` are on the `?` Global line of all 10 views and the lens; in the help's palette of
  all 11; `p` acts in the kanban and refuses clearly elsewhere (m1, m2); `Q` acts in every view
  and refuses clearly in the lens (m3); `y` acts in all 11. **None** of them is in `ctrl+p`.
- Every view-scoped key is in the Keys band and the help's palette exactly where live, and absent
  elsewhere — so in a view where it does not work the owner cannot find it, and nothing says where
  it works. That is the gap «dice claramente por qué no aplica» names.
- No crash in 647 choices.

## 2. Proposed rulings

- **R-E1-R0-1 — "the palette" is `ctrl+p`.** The owner names it («la paleta que aparecen con
  control+p»); the audit shows it lists no app command today. R0 gives Textual's palette a
  provider of the seat (`SeatCommands`), keeping Textual's own commands after the app's
  (LLR-5901.5), as the conductor asked.
- **R-E1-R0-2 — one palette.** `?` in the help opens the `ctrl+p` palette and
  `modals.CommandPalette` retires. Two palettes with two lists (live keys vs every key) and two
  match rules is the drift the owner warned of («revisa bien como escribirlos o manejarlos»);
  rule 7 says pick one, and the one he uses is `ctrl+p`. This changes what `?` then `?` shows:
  Q-R0-1. If he keeps the old list, the fallback is: keep the class, feed it `palette_rows` and
  `palette_tier`, and run it through `palette_run` (modals.py still touched; 3 requirements change).
- **R-E1-R0-3 — every command in every view, refused where it does not work.** Listing only the
  live keys (as `?`→`?` does) hides the key exactly where the owner looks for it. A view-scoped
  row shows `works in <views>` and, chosen there, refuses with the view message; other rows run
  as their key would, so their own refusals (m1–m10) speak.
- **R-E1-R0-4 — a substring match with tiers, not Textual's fuzzy matcher.** Deterministic and
  checkable order (key, then name prefix, then substring); one provider, so Textual's commands do
  not interleave unpredictably. Control characters are stripped; markup is literal.
- **R-E1-R0-5 — `ctrl+p` joins the seat as `^p Palette`.** The key-bar law: every key that works
  is shown; `ctrl+p` works everywhere and is shown nowhere today. Off the bar (no width cost),
  first on the `?` Global line. Named `Palette` to match the help's hint `? palette` and the
  owner's «paleta». The one-line strip holds it, as it holds every seat key (LLR-5659.1–.5).
- **R-E1-R0-6 — the two-cell form `┣┫` for a one-cell span**, spilling one cell right (left at the
  last cell), rather than a one-glyph short form. `┣┫` is what 194/196 columns draw and needs no
  legend entry; a short form would need one, and the Plan's legend at 80 columns already cuts to
  `▼`. The end chip and the read-back keep the exact dates. Applied in the one drawing, so the
  stage gantt and the Plan's slot and board rows agree.
- **R-E1-R0-7 — the chip column is 8 cells under 100 columns**; the gantt field gives the cell
  (40 → 39 at 80). The word shows whole with no abbreviation; the field where the owner types keeps
  24 cells.
- **R-E1-R0-8 — the help stacks by content, Legend first.** Stacked when the right column cannot
  hold its widest Legend or Example line. Legend, Example, Usage: at 80×24 the box shows about ten
  body rows, so Usage first would push the Legend below the fold, the opposite of the owner's ask.
  The Example's meaning wraps at every size (it was cut at 196 too: `· 2 wa`).
- **R-E1-R0-9 — `Q` reads `New project`; `y` gains `tray`, `avisos`.** `Q` is off the bar, so the
  label change costs no bar width (the Global line stays 4 rows at 80). No separate palette name
  field. The extra words are data, matched and never painted, so `tests/test_english.py` is
  unaffected.
- **R-E1-R0-10 — the extraction (E2) ruled.** A throwaway clone marked with batch 8's P2 and P0
  graphs layered (`audit/e1-extract-run.txt`, `audit/e1-extract-diff-report.md`): no drift in
  R0's slice; P2's `plan_widths` node (chip 7) is superseded by `graph-R0.cw.md`; the callers of
  `views.stage_cells` are `line_row`, `slot_rows` and `board_rows`, so HLR-5907 names all three.

## 3. Interface changes proposed (never made here)

- **I-R0-1 — the palette is generated from `KEYMAP`.** R3 adds its postmortem key to `KEYMAP`
  only; its palette row, help line, search and refusals follow with no palette code. If it is
  view-scoped, its refusal is automatic.
- **I-R0-2 — R0 owns `plan_view.py` (`plan_widths`).** The commission put `deadli…` in
  `views.py`; the chip is sized by `plan_view.plan_widths`. Add a `plan_view.py` row to the
  shared-file table (R0: `plan_widths`; R1, R3: none). This makes R0 five source files (§6).
- **I-R0-3 — R0's `app.py` and `README.md` rows.** `app.py`: `SeatCommands`, `COMMANDS`,
  `palette_run` (replacing `_on_palette_run`), and `check_action`'s `command_palette` allowance.
  `README.md`: the `ctrl+p` row of LLR-5905.5 (R3 adds its own key's row).

## 4. Open questions for the owner (code and the verdict cannot answer them)

- **Q-R0-1 — `?` then `?` changes (R-E1-R0-2).** Today `?` then `?` opens the app's own list: only
  the keys of the current view, a plain text filter, `esc`, `?` or `q` close it. R0 makes it open
  the `ctrl+p` palette: every command (the ones that do not work in this view say where they do),
  Textual's own commands after them, `esc` closes it, and `?` and `q` become typed text in its
  search. Do you accept one palette, or keep the old list as a second door?
- **Q-R0-2 — Textual's `Keys` panel (`ctrl+p` → `Keys`).** It lists all the app's keys in every
  view, also those that do nothing there (`s Sort` in the flow view). Is this the list you used to
  find commands? R0 keeps it as it is. Should it stay, leave the palette, or follow the view (a
  later batch)?
- **Q-R0-3 — Spanish search words.** R0 adds `avisos` (and `tray`) to Notices only. Should every
  command also be found by a Spanish word (`proyecto nuevo`, `etapas`, `buscar`, …)? If yes, a later
  batch proposes the list for your review.

## 5. Findings

- **F-R0-1** — `ctrl+p` lists no app command; the keymap palette is reachable only by `?` then `?`
  on the main screen (§1).
- **F-R0-2** — Textual's `Keys` panel is view-blind (§1 C; Q-R0-2).
- **F-R0-3** — 79 choices change nothing and say nothing; all are state, not view (§1 E). Proposed
  for a later batch: a refusal such as `<name> works on a selected task — select one first.` for
  the task keys with no selection.
- **F-R0-4** — In the Plan a task under a one-cell stage draws a lone `╴` (`plan_view.line_row`'s
  task branch: `╶` then `╴` in one cell). Not in the owner's list; E3 may fold it into R0 (same
  file, `plan_view.py`) with a `╶╴` form, as one more LLR.
- **F-R0-5** — Stale canon fixed in place: LLR-1603.2's counts (2/3 pinned rows → 4/5), LLR-5729.9's
  "the palette `;`" (`;` is the bar's layer toggle). `app.py` `BOARD_ACTIONS` (`:3115`) is defined
  and never read — noted, not touched (rule 3).
- **F-R0-6** — The commission's file table placed `deadli…` in `views.py`; it is `plan_view.py`
  (I-R0-2).
- **F-R0-7** — `/tmp` on this machine was 99 % full (7.4 of 7.5 GB, not R0's files) during E1; a
  `git clone` there failed. The E2 clone went to a scratch folder under `~/.cache`, removed after.
  Other workers' `HOME=$(mktemp -d)` runs may fail the same way.
- **F-R0-8** — `trace_check`'s TEST rule counts HLR-5906..5909 as named because their Traceability
  cites canon LLRs that existing tests name (LLR-5659.1, LLR-5722.2, LLR-5841.2, LLR-1104.1): 48
  TEST gaps instead of 52. Every R0 id is in fact untested until E4.
- **F-R0-9** — The brief names `CLAUDE.md`/`AGENTS.md` at the repository root; neither exists in
  this worktree nor in the main checkout. The laws were read from `README.md`, the `keymap.py`
  docstring and the law guards.

## 6. Split / file budget

52 requirements, under the ~80 bound: no split for size. **Five source files** (`keymap.py`,
`app.py`, `modals.py`, `views.py`, `plan_view.py`): one over the cap of 4 (the chip lives in
`plan_view.py`). Options for the conductor:
- approve 5 files for R0; or
- split at HLR-5906/5907: **R0a** — the palette, the seat and the legends (HLR-5901..5906;
  `keymap.py`, `app.py`, `modals.py`: `HelpModal.action_palette` and the retired class) — and
  **R0b** — 80×24 (HLR-5907..5909; `views.py`, `plan_view.py`, `modals.py`: `HelpModal`'s layout
  only). `modals.py` is in both, one owner per function.

## 7. Checks run, with their output

- **The audit.** `for i in 0..5: HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python audit/probe_r0.py --part $i/6`, merged into `audit/audit.json`:
  `14 contexts, 108 invocations, 347.3s` (×6 parts; 647 choices). A first run (4 parts) compared
  only the screen; it was re-run with the board and the app state compared, and the four volatile
  attributes (`_last_idle`, `cursor_position`, `_tick_n`, `_tray_counted`) excluded by a recorded
  post-pass (`audit.json` `post_pass`) and in the probe. `python3 -I audit/audit_table.py >
  audit/audit-table.md` → 126 lines, pasted in §1.
- **`ctrl+p` delivery.** `HOME=$(mktemp -d) …/python -I audit/probe_ctrl_p.py` (`audit/probe-ctrl-p.txt`):
  ```
  textual 8.2.8
  linux kitty flags asked: 25
  ctrl+p byte 0x10 (win32 uChar / xterm)        -> [('ctrl+p', '\x10')]
  kitty CSI 112;5 u                             -> [('ctrl+p', None)]
  kitty CSI 112;5;16 u (report all + text)      -> [('ctrl+\x10', '\x10')]
  plain p                                       -> [('p', 'p')]
  ctrl+shift+p kitty CSI 112;6 u                -> [('ctrl+shift+p', None)]
  App.ENABLE_COMMAND_PALETTE: True
  App.COMMAND_PALETTE_BINDING: ctrl+p
  ```
  (kitty does not send associated text for a ctrl chord, so the `112;5;16` form is not what it
  sends; the plain `112;5 u` is.) Windows Terminal's own palette is `ctrl+shift+p` by default — an
  assumption to confirm on the owner's Windows pass.
- **The `Keys` panel.** `HOME=$(mktemp -d) …/python audit/probe_keys_panel.py`
  (`audit/probe-keys-panel.txt`):
  ```
  4 kanban     HelpPanel shown: True  rows: 88  listed: {'p': True, 'Q': True, 'y': True, 's': True, '<': True, 'd': True}
  3 gantt      HelpPanel shown: True  rows: 88  listed: {'p': True, 'Q': True, 'y': True, 's': True, '<': True, 'd': True}
  7 flow       HelpPanel shown: True  rows: 87  listed: {'p': True, 'Q': True, 'y': True, 's': True, '<': True, 'd': True}
  ```
- **The examples.** `HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 …/python examples/compute_examples.py`
  → `examples.json: 184212 bytes; 24 top keys` (13.6 s). Self-checks inside: TODAY is the
  examples' Friday; the synthetic axis is 3 days per cell; the seeded sweep (seed 5907, 4,000
  spans) finds 0 spans that are not one cell drawn differently from shipped.
- **Lint** (`audit/e1-lint.txt`):
  ```
  $ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-R0.cw.md
  not read=0 nodes=16 entities=4 edges=14
  $ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-R0.cw.md
  not read=0 nodes=19 entities=4 edges=20
  ```
- **Extraction** (E2, not a gate; `audit/e1-extract-run.txt`): `100 marks written, 3 nodes without
  code, 11 nodes replaced by a later graph …`; `marks=77 graph_nodes=103 calls=152 findings=113
  parse_failures=0`. Ruled in R-E1-R0-10.
- **trace_check.** `…/python ~/.claude/skills/dev-flow/trace_check.py --req
  .dev-flow/2026-12-18-batch-02/incR0/01-requirements.md --tests tests` →
  `trace_check: 1 US, 52 active requirements (0 withdrawn), checks run: US, CASE, TEST, EVID, 49
  gap(s)`: 48 TEST (no test yet; F-R0-8 on why not 52), 1 EVID (no `04-validation.md` yet); US 0,
  CASE 0.

## 8. Budget

The operator's standing rule sets 4,000 tokens per task; this E1 (a 647-choice audit, five
records, two graphs) is far above it, as the brief's scope requires. Surfaced here, not hidden.

> **Note (R-E4-B9-9, E4):** the audit tool `probe_r0.invoke` recorded, for 38 choices, the outcome of the row above the chosen one, for example `C` in the gantt recorded `m`'s notice. Use the "outcome" column of the table above only as a rough guide. The tests compare each key against its own press.
