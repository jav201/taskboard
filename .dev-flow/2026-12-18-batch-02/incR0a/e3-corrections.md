# E3 corrections — incR0a, palette and legends (batch 2026-12-18-batch-02)

Corrector: one agent, targeted edits on the split records (R-E3-B9-1). Inputs: `incR0/e3-review.md`
(0 BLOCKER, 8 MAJOR, 12 MINOR), `00-e1-rulings.md`, `00-e3-rulings.md` (binding; the conductor's
rulings override the reviewer's proposals where they differ; every other finding takes the
reviewer's proposal). incR0b's findings are ruled in `incR0b/e3-corrections.md`.

Records written: `01-requirements.md`, `graph-baseline-R0a.cw.md`, `graph-R0a.cw.md`,
`02-test-cases-R0a.md`, `examples/compute_examples.py` (re-run: `examples.json` regenerated, never
typed), this file. `incR0/01-requirements.md` is now a pointer to incR0a and incR0b.

**Counts:** 6 HLR, 35 LLR, 6 AT — 47 requirements (41 active HLR/LLR for the trace); 3 source files.

## Findings and the ruling applied

| finding | sev. | ruling applied | where |
|---|---|---|---|
| E3-R0-1 | MAJOR | R-E3-B9-1: R0 split; incR0a holds HLR-5901..5906 with their ids, its own counts and files (`keymap.py`, `app.py`, `modals.py`, README); the R0b cases TC-7036 and TC-7042 left `U` for incR0b's `W`; `F` is R0a's and incR0b does not import it | `01-requirements.md` header, §1, §6 (Count), §8, Cross-increment seams; `02-test-cases-R0a.md` header and file table; both graphs' headers; `incR0/01-requirements.md` (pointer) |
| E3-R0-5 | MAJOR | R-E3-B9-5 and R-E1-B9-1: the listed words as `Key.words` data, never painted — `y` `tray`, `avisos`, `bandeja`; `Q` `nuevo proyecto`; one Spanish word on each view row (two on Setup), for the owner's review; `plan` and `agenda` by their own names; `postmortem` with R3's row (I-R0-1). The fold drops accents (`models._fold`'s rule, then `casefold`); several words match in any order. README row says «by its key, its name or a Spanish word». The reviewer's surfaced point (a Spanish word on every row) is settled by R-E3-B9-5's list; the longer list goes to the owner (A-R0a-4) | HLR-5902 (statement), Definitions *Folded*, LLR-5902.1 (80 searches), LLR-5902.2 (tier 1 any order), LLR-5902.3 (the words), new LLR-5902.9 (accents, TC-7056), new LLR-5902.10 (word order, TC-7057), LLR-5905.5 (README); graph `Key`, `palette_tier`, `models._fold`; examples `seat_r0a.words`, `search_es_first`, `search_es_casefold_only`, `search.*['proyecto nuevo']` |
| E3-R0-6 | MAJOR | R-E3-B9-2 (remove, don't guard): over the capture pad and the Plan only `q` runs (its quit question kept); every other row there refuses with `refuse_screen`; the route through `A`/`N`/`@`/`n` is removed, not guarded | HLR-5903 (statement, traceability), Definitions *Text screens*, LLR-5903.3 (74 of 75 refused), LLR-5903.4 (runs `q` alone; NC = E1's rule, `gate_screens.capture.runs_e1_rule`); graph `TaskboardApp.palette_run`, `TaskboardApp.action_quit`; baseline `open_on_board`, `CaptureView.on_unmount` (the bypassed close); examples `gate_screens.capture/.plan` |
| E3-R0-9 | MINOR | fixed in place: the help line is escaped (`textual.markup.escape`) before Textual reads it as markup | Definitions *Messages*, new LLR-5901.8 (TC-7055); graph `SeatCommands.discover`; examples `help_markup` |
| E3-R0-10 | MINOR | fixed in place (retire, don't restyle): LLR-202.2 drops `#palette-input:focus`; Textual's `CommandInput` is outside HLR-202's clause; the assertion at `test_colour_budget_app.py:571` retires | Amended canon `LLR-202.2`; "Checked and left unchanged" `HLR-202`; `02-test-cases-R0a.md` re-baselines; §6 row 11 |
| E3-R0-11 | MINOR | fixed in place: the missing re-baselines added with their reasons (`test_quick_add.py:1619`, `test_stage_gantt_keys.py:468`, `test_modal_keys.py:269-287`/`:329`; R0b's in incR0b) | `02-test-cases-R0a.md` §Re-baselines |
| E3-R0-12 | MINOR | fixed in place: Textual's commands are ranked by the same tiers on their titles, after the seat rows of each tier; Textual's `Quit` is not re-listed; the reviewer's optional part is taken (removal): `Maximize`/`Minimize` are not re-listed either (over the Plan its `esc` would close the Plan) | Definitions *Palette row*, HLR-5901 (statement), LLR-5901.5 (threshold, NC), new LLR-5901.6 (TC-7053); graph `SeatCommands.discover`/`.search`, `TaskboardApp.COMMANDS`; examples `textual_listed`, `gate_screens.*.textual_offered/_listed`, `search_more['s'/'quit'/'theme'/'keys']`, `search_s_*`, `search_max_over_plan` |
| E3-R0-13 | MINOR | fixed in place, as data (the reviewer's second option, no new rule): `⇥` `tab`, `↵` `enter`, `␣` `space`, `^s` `ctrl+s`, `esc` `escape`, `del` `delete` | LLR-5902.3 (the words; case /4, TC-7059); graph `Key`; examples `search_keynames_first` |
| E3-R0-14 | MINOR | fixed in place: the precedent named (`ctrl+q`, shown only in the full map); `^p` on every view's Global line and in the map; no key line changes | §1 Not in |
| E3-R0-15 | MINOR | fixed in place: the agenda, the people directory, the milestone classes, the added list, the presentation and the tag picker are contexts of the threshold, each run through the real app | LLR-5901.1 (20 contexts), LLR-5903.3/.4 (10 other screens), LLR-5906.2 (22 contexts); examples `gate_screens.{agenda,people,marks,added,present,picker}` |
| E3-R0-16 | MINOR | the preferred ruling (fix the round's text to R0's row before the verdict) is outside R0a's folder; R0a states what R3's row reads (`r  Postmortem`, no help line unless view-scoped) and passes the fix on (A-R0a-1). No `Key.help` is added | Cross-increment seams (R3) |
| E3-R0-18 | MINOR | fixed in place: LLR-5902.2/1, /2, LLR-5902.4/2, LLR-5903.7/1 and LLR-5906.1/1, /2 marked `partial`; the manual Windows case added (TC-7058, the owner's Windows pass, a batch-end checklist row) | `02-test-cases-R0a.md` (Full/partial note, the cases, file `M`); LLR-5906.1 threshold |
| E3-R0-19 | MINOR | fixed in place: the fallback `?` then `?` covers the views only; over the home, the pad and the Plan the palette offers `q` and Textual's commands, which have their own keys there | §7 |
| E3-R0-20 | MINOR | fixed in place (remove, don't guard): over the boards home the palette does not list `B Boards` | HLR-5901 (statement), Definitions *Palette row*, new LLR-5901.7 (TC-7054); graph `palette_rows` (`home`), `SeatCommands.discover`; examples `palette.home.rows`, `gate_screens.home.listed` (74) |
| Boundary (review §"The R0a / R0b boundary") | — | `modals.py` one owner per function (R0a: `action_palette`, `CommandPalette`, the import); `F` R0a's, not imported by R0b; TC-7043's pinned-foot mask is R0b's | §6 Count; Cross-increment seams (R0b) |
| Windows Terminal's `ctrl+p` (00-e3-rulings) | — | a row of the batch-end checklist: TC-7058 | §7; LLR-5906.1; `02-test-cases-R0a.md` |

incR0b's findings (E3-R0-2, -3, -4, -7, -8, -17 and the R0b halves of -1, -11, -18) are in
`incR0b/e3-corrections.md`.

### Corrector's notes (no new ruling)

- **C-R0a-1.** With `enfoque` on `5 Focus`, `q` now ranks `5  Focus` between `q  Quit` and
  `Q  New project` (tier 1: the word holds `q`). LLR-5902.2's threshold was recomputed, not
  retyped; the key-case rule (`Q` first for `'Q'`) still holds.
- **C-R0a-2.** The 10,000-character search folds the query once per search: folding it per row
  took 0.119 s in the mirror's first draft (over LLR-5902.8's 0.1 s), once 0.0017 s. §6 row 4 and
  the graph's `palette_tier` take the folded query as an argument.

## Addenda for E4

- **A-R0a-1.** The R3 round (`prototypes/postmortem/round.html`) promises the postmortem row a
  help line «the closing numbers of the focused project …». Under R0a the row reads
  `r  Postmortem` with no help line. The round's text is fixed by its owner before the verdict
  (outside this folder; for the conductor).
- **A-R0a-2.** `SeatCommands.search` cleans and folds the query once, then calls `palette_tier`
  per row (C-R0a-2); the timed TC-7013 runs on windows-latest too.
- **A-R0a-3.** `palette_run` decides a text screen by the stack (`CaptureView` or `PlanView`
  anywhere on it), so a modal the Plan pushes still runs only `q`.
- **A-R0a-4.** For the owner's review, not applied: Spanish words for the other rows
  (`buscar` `/`, `deshacer` `u`, `bloqueado` `b`, `agregar` `a`, …). R-OWN-9-1 reads «every app
  command, searchable in English and Spanish»; R-E3-B9-5 fixed the shorter list.
- **A-R0a-5.** The re-baselines of `02-test-cases-R0a.md`.
- **A-R0a-6.** TC-7058 joins the batch-end checklist (the owner's Windows pass).

## Lint and trace

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-baseline-R0a.cw.md
not read=0 nodes=14 entities=4 edges=10
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/github/code-wire/tools/codewire_lint.py graph-R0a.cw.md
not read=0 nodes=16 entities=4 edges=18
```

`trace_check --req .dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md --base 6c7221d --src taskboard`
(only TEST and EVID gaps: no test exists before E4, no `04-validation.md` before E5; US, CASE and
SLICE 0; HLR-5906 is counted as named because its traceability cites LLR-5659.1, which existing
tests name — F-R0-8):

```
TEST   HLR-5901 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5902 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5903 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5904 is named by no file under tests, and neither is a TC/AT id it lists
TEST   HLR-5905 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5901.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.10 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5902.9 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.6 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.7 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5903.8 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5904.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5905.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5905.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5905.3 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5905.4 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5905.5 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5906.1 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5906.2 is named by no file under tests, and neither is a TC/AT id it lists
TEST   LLR-5906.3 is named by no file under tests, and neither is a TC/AT id it lists
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md
trace_check: 1 US, 41 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 41 gap(s)
```

Examples: `HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python incR0a/examples/compute_examples.py`
→ `examples.json: 162920 bytes; 29 top keys` (about 8 s; 11 app contexts through `run_test`).
