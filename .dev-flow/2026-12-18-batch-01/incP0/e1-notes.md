# E1 notes — incP0, the notice tray (batch 2026-12-18-batch-01)

Author: E1/E2 for P0 (Claude, Opus 5.5). Records: `01-requirements.md` (13 HLR, 66 LLR),
`examples/compute_examples.py` + `examples/examples.json`, `graph-baseline-P0.cw.md`,
`graph-P0.cw.md`, `02-test-cases-P0.md`, `evidence/`. Nothing under `taskboard/` or `tests/`
was changed; no git command changed state (the extraction ran on a throwaway copy in `/tmp` with
its own `git init`).

## Proposed rulings

- **R-E1-P0-1 — batch 7's start notice folds into the tray (amends/supersedes incG4).** The 60-s
  box goes: `LLR-5731.1` → LLR-5807.1/.2; `HLR-5732`, `LLR-5732.1`, `LLR-5732.2`, `LLR-5733.4`,
  `LLR-5733.5` superseded; `HLR-5731`, `LLR-5731.2/.3`, `LLR-5732.3`, `HLR-5733`,
  `LLR-5733.1/.2/.3/.6`, `HLR-5738`, `LLR-5738.3/.4`, `LLR-5739.3`, `HLR-2708`, `LLR-2708.1`
  amended (texts in `01-requirements.md` § Amended). Kept: the moment (first board started,
  never under the home), once per run, the no-write read of every board, the canon order, the
  bad-board wording. *Why:* the owner's objection («la dimensión del recuadro es amplia … se
  desvanecen») and the round («el recuadro grande desaparece y queda como el primer grupo»).
  `followup_notice_lines`, `toast_content_width`, `START_NOTICE_MAX`, `NOTICE_FOOTER` are deleted;
  `tests/test_followup_notice.py` is re-baselined (its no-write read cases stay).
- **R-E1-P0-2 — the toolkit's notification list stays; only its box is hidden.** `notify` records,
  shows the toast row, then calls `super().notify` unchanged; the app stylesheet hides Textual's
  `Toast` (`visibility: hidden`). *Why:* 361 test reads of `app._notifications` and 8 suites
  reading `Toast.render()` stay valid (`evidence/e1-toast-hidden-probe.txt`: list kept, widget
  mounted, `visible` false, nothing painted). The alternative — not calling `super()` — churns 72
  test files. Cost: the hidden widgets and their expiry timers live on; the hidden toast has an empty
  region (0×0), so it is not placed, paints nothing and takes no click (same probe).
- **R-E1-P0-3 — an outcome is kept in the tray but recorded as seen (not "new").** *Why:* the round
  separates «avisos» (notify) from «resultados de la línea de estado»; "9 new mientras haya avisos
  sin leer". An outcome is the answer to the owner's own key, painted on the status line where he
  looks; counting it would raise `new` at every move and recreate «se acumulan muy rápido». The
  prototype's code counted them (its seeded "9 new" held 2 outcomes) — a seeding artefact, not a
  choice shown to the owner. Q1 asks him to confirm.
- **R-E1-P0-4 — HLR-401 / LLR-401.2 amended: a notification's painted forms are the toast row and
  the panel row.** One-line form, `…` cut only when wider than the room; brackets, backslashes and
  colons literal. *Why:* the law guard `tests/test_markup_sites.py` reads `str(Toast.render())`,
  which after R-E1-P0-2 is a hidden widget: it must gain the painted toast row and panel row as
  sites (E4), or the guard stops guarding what is painted.
- **R-E1-P0-5 — colour budget: `LLR-202.2` and `LLR-5671.4` amended.** The statusbar may carry the
  counter's `▲ <N> without follow-up` in `over` and the toast row's severity `▌`/glyph (`amber`,
  `over`); no accent anywhere. *Why:* the round asked for the count «en rojo»; the prototype's
  accent on `new` is rejected (the accent is a focus role only, HLR-202); `new` is bold `bright`.
- **R-E1-P0-6 — the toast room: the clock row's free end, at least 60 cells, never the local
  time.** `R(W) = max(1, max(W − C − 1, min(60, W − 11)))` (123 at 196, 60 at 120 and 80). *Why:*
  «sobre el extremo libre de la fila del reloj» and «a 80 columnas la línea del aviso tapa la fecha
  … durante 6 segundos» (accepted). A 60-cell floor keeps the start toast whole down to 80
  columns; the prototype's `60% of W` rule did not track the clock. Q2 asks him to confirm.
- **R-E1-P0-7 — every toast row lasts 6 s, whatever the call's `timeout`; a newer one replaces it.**
  *Why:* «se va a los 6 segundos»; one line cannot hold a queue. The call's `timeout` still governs
  the hidden toolkit entry. `H`'s `o` offer keeps its own 10 s (`_report_offer`): README's "while
  the toast is up (10 s)" becomes "for 10 s" (P0's README edit).
- **R-E1-P0-8 — targets.** `notify` notices carry none (191 call sites unchanged, census 0 passing
  `target`); outcomes carry the selection on the real open board (none in a lens); roadblock rows
  carry their entry. *Why:* the prototype's notify targets were seeded data, not a mechanism; a
  selection guessed for a background notice would jump somewhere unrelated. `↵` on a row with no
  target does nothing and records nothing (LLR-5813.5).
- **R-E1-P0-9 — G1 keeps the canon order (`LLR-5732.3`), not the prototype's most-silent-first sort.**
  *Why:* rule 7 — the canon order is ruled and tested; the prototype's sort was never offered as a
  choice.
- **R-E1-P0-10 — G3 is `THIS SESSION <K> · newest first`, and a notice from an earlier day reads
  `<Mon D> HH:MM`.** *Why:* the round's `TODAY 9` is false once a session crosses midnight (the app
  is a workspace left open).
- **R-E1-P0-11 — bad boards are G1 rows; bad boards alone give no start toast.** *Why:* keeps
  `LLR-5733.2/.3`'s naming and `notice.only_bad`'s "no toast" in the new surfaces.
- **R-E1-P0-12 — while the panel is open, `↑ ↓ k j`, `↵`, `esc` and `y` are the tray's; every other
  key is the board's.** *Why:* the round («↑↓ y ↵ son de la bandeja, no del tablero»; the view
  «sigue funcionando»). *E3 (E3-P0-3):* this holds from 120 columns; below 120 the full-width
  panel hides the board, so any other action closes it first and `↵` closes it after the jump
  (LLR-5811.7), which the round did not show. Note for E3: the key bar keeps `↵ Details` while `↵` jumps; the panel's
  title row prints its own keys (`↑↓ ↵ go · y esc close`).
- **R-E1-P0-13 — caps:** 1,000 notices (oldest dropped), 1,000 cells of text. *Why:* hostile size;
  a day of outcomes fits.

## Interface changes proposed (conductor's decision; `interfaces.md` unchanged by me)

- **I-P0-1 — P0's fourth file is `ribbon.py`, not `strip.py`.** `StatusLine` and `format_outcome`
  live in `taskboard/ribbon.py` (`ribbon.py:91`, `:29`); `strip.py` holds the one-line strips and
  is not touched. Still four source files: `tray.py` (new), `app.py`, `ribbon.py`, `keymap.py`;
  README (docs) gains the `y` row and the `H` row's wording.
- **I-P0-2 — `tray.py` shapes refined.** `Notice(at: datetime, severity: "information" |
  "warning" | "error" | "outcome", source: str, text: str, board: str, target: Target | None,
  undo: bool, seen: bool)`; `Target = (board_path: str, project: str | None, kind: "task" |
  "stage" | "entry", id: str)` — the conductor's order (`00-e1-rulings.md`, E3-P0-15); an entry
  id is unique only within its project, so the pinned 3-tuple cannot name it. `Tray.rows(followups, today)` is split into `live_groups(lanes, today)
  -> LiveGroups` and `panel_lines(live, notices, cursor, width, today, undo_notice)`; `Tray`
  keeps `record`, `unseen`, `mark_seen`, `notices`. `TaskboardApp.notify` keeps Textual's exact
  signature.
- **I-P0-3 — the status line seat, for P2.** A `StatusLine` composed on any screen paints the
  app's counter (it reads the app's state on every paint; `_repaint_counter` walks the stack).
  P2's Plan screen should yield `Ribbon` + `StatusLine` for its bottom rows (as the prototype's
  `PlanBase.bottom()` did) and compose no counter of its own; its notices land on its row `H − 3`.
  *Amended at E3 (R-E3-B8-3, E3-P0-4, E3-P0-7, E3-P0-11):* the counter is its own widget
  `Counter#counter` beside `StatusLine#statusline` in P0's `StatusRow`; P2 yields `Ribbon` +
  `StatusRow`. `_repaint_counter` walks the stack's `Counter`s. On the Plan the counter has no
  `y` part and the toast row no `· y` hint (`y` types into the field there).
- **I-P0-4 — the counter's narrower forms.** `interfaces.md` pins `▲ N without follow-up · M new  y
  notices`; add `▲ N · M new  y notices` (content 100–149) and `▲N · M  y` (under 100), each part
  dropped at 0 (`examples.json` `counter`).

## Open questions for the owner (only what the code and the verdict cannot answer)

- **Q1 — Should a status-line outcome (e.g. «Pruebas de carga moved to Integración · u undo»)
  count as "new" in the counter?** The round's sample counted them; it was seeded data. Proposed:
  no — they stay in the tray, but only avisos raise `M new` (R-E1-P0-3).
- **Q2 — At 120 and 80 columns the one-line aviso may cover the date, the week and the city clocks
  for 6 s (never the time).** The round accepted covering the date at 80. Proposed: yes, with a
  60-cell line so the start aviso is whole (R-E1-P0-6).

## Extraction from batch 7's graphs (E2 step, not a gate)

`codewire_marks.py --repo /tmp/p0clone --layered` with incG1–G4's proto graphs, then
`codewire_extract.py --path taskboard/app.py --path taskboard/ribbon.py --path
taskboard/keymap.py` (`evidence/e1-extract-batch7-diff-report.md`; marks=32, graph nodes 126,
findings 109 — 94 of them nodes of other files or not in this slice). The lines in P0's slice,
ruled:
- `followup_notice_lines`: graph input `width` vs code `content_width` — code is right (R-BE-2
  renamed it); moot, P0 deletes the function. The baseline records `content_width`.
- `read_board_quiet` / `notice_lanes`: `Optional[Board]` vs `Board | None` — spelling only; no drift.
- `TaskboardApp.__init__`: `board_path` graph `str?` vs code `str | Path | None` — the baseline
  uses the code's type.
- `KEYMAP`, `TaskboardApp.__init__` replaced by a later graph (`--layered`) — expected.

## Design notes for E2/E3 (from probes, Textual 8.2.8)

- The toast row is a widget on the screen on top, on its own layer, docked at the bottom two rows
  up, `width: auto`, pushed right by its left margin; it leaves the board layer's regions alone and
  the clock text left of it painted, on the main screen, a modal and a full screen
  (`evidence/e1-overlay-probe.txt`). A full-width holder on that layer blanks the clock row: size
  the row to its text.
- The panel cannot be a plain right dock: docks in one layer share one region, so a full-height
  dock lies over the statusbar; it must be sized `H − 3` on mount and on every resize. A
  horizontal row around `#viewport` would work for the geometry but catch the strips the app
  mounts `after="#viewport"` (`app.py:5029`, `6482`, `6553`) (`evidence/e1-panel-dock-probe.txt`).
- Modals and the widgets of `modals.py` reach the override through `Widget.notify` →
  `self.app.notify` (`textual/widget.py:4903-4945`): no `modals.py` change.
- No worker thread calls `notify` today (grep: no `threading`, `call_from_thread`, `run_worker`);
  the override is main-thread only — a later thread must post to it.

## Checks run

| check | command | result |
|---|---|---|
| examples, twice, deterministic | `HOME=$(mktemp -d) .venv/bin/python -I .dev-flow/2026-12-18-batch-01/incP0/examples/compute_examples.py` ×2 | both `fddac6a5a08a7fd6e0eb209f9ffe99aaa1fdeecc69f8a1ae4409da1954567625` (`evidence/e1-examples-run.txt`); the fixture boards' bytes unchanged by the reads (asserted in the script). *E3 re-run ×2:* both `d5685f97b470a554548fed1e671cf4dd995b232a08be8b9a5ca326b7141732e8` (`evidence/e3-examples-run.txt`); every E1 value unchanged but the corrected `keys.modal_y_bindings` |
| lint, baseline | `codewire_lint.py incP0/graph-baseline-P0.cw.md` | `not read=0 nodes=24 entities=7 edges=24` |
| lint, prototype | `codewire_lint.py incP0/graph-P0.cw.md` | `not read=0 nodes=34 entities=10 edges=52` (`evidence/e1-lint.txt`) |
| trace | `trace_check.py --req incP0/01-requirements.md --tests tests --base c9fe665 --src taskboard` | US 0, CASE 0, SLICE 0, TEST 74, EVID 1 — the expected mid-batch gaps; 5 HLRs (5802, 5806, 5807, 5808, 5810) are not listed under TEST because their traceability lines name canon ids that shipped tests name — a tool reading, not coverage (`evidence/e1-trace-check.txt`) |
| case coverage | script over `02-test-cases-P0.md` | 166 rows, 79/79 requirements with ≥ 1 case, TC-6601..6674 all used, 147 full / 19 partial |
| notify census | AST over `app.py`, `modals.py` | 191 (154 + 37), 0 pass `target`; severities 134 warning / 43 information / 14 error; 16 with markup on, all app literals |
| `y` delivery | `evidence/e1_key_y_probe.py` | plain `y`, `CSI 121 u`, `CSI 121;;121 u`, `CSI 121;1;121 u` → key `y`; shift → `Y`; Linux asks kitty flags 25 (`evidence/e1-key-y-probe.txt`) |
| `y` free | `keymap.KEYMAP` | no row shows `y`, no action `tray` (73 rows); modal `y` bindings: `TeamIdentityPicker`, `MoveConfirm` (priority, on their screens) |
| toolkit toast hidden | `evidence/e1_toast_hidden_probe.py` | notifications on: list kept, toast mounted, `render()` `T\nhello world`, `visible` False, not painted, region 0×0, a click there reaches the board and leaves the toast listed; off: list kept |
| toast row overlay | `evidence/e1_overlay_probe.py` | the row at the right end of row `H − 3` on the main screen, a modal and a full screen; the board region unchanged (21 rows at 80×24) |
| panel placement | `evidence/e1_panel_dock_probe.py` | plain dock overlaps the statusbar (height 62 at 196×62); sized dock: 56×59 at x 140, board 140, statusbar 196×3; row layout geometry right but strips mount inside it |
| law files | repository root | no `CLAUDE.md` or `AGENTS.md` exists in the worktree or the main checkout; the laws read are the guards named in the brief and `README.md` |

## Split

Not needed: 79 requirements (13 HLR + 66 LLR), under the ~80 bound. *E3:* 81 (LLR-5804.6 and
LLR-5811.7 added), one past the bound; no split proposed, the boundary below stands if the
conductor rules one. If E3 adds requirements past
it, the boundary the owner can see is **P0a — the toast row and the counter** (HLR-5801..5807)
and **P0b — the panel** (HLR-5808..5813).
