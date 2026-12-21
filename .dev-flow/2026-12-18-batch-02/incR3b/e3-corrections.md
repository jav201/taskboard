# E3 corrections — incR3b, the H section and the «Closed projects» table (batch 2026-12-18-batch-02)

Corrector: one agent, targeted edits on the split records (R-E1-B9-7, R-E3-B9-17). Inputs:
`incR3/e3-review.md` (0 BLOCKER, 8 MAJOR, 11 MINOR), `00-e1-rulings.md` R-E1-B9-7..9,
`00-e3-rulings.md` R-E3-B9-17..21 and its E3-R3-3/-4/-6 rulings (binding; the conductor's rulings
override the reviewer's proposals where they differ). R3a's findings are ruled in
`incR3a/e3-corrections.md`.

Records written: `01-requirements.md`, `graph-baseline-R3b.cw.md`, `graph-R3b.cw.md`,
`02-test-cases-R3b.md`, `examples/compute_examples.py` (it runs R3a's script in memory; re-run:
`examples.json` regenerated, never typed), this file.

**Counts:** 5 HLR, 22 LLR, 5 AT — **27 requirements**; 2 source files.

## Findings and the ruling applied

| finding | sev. | ruling applied | where |
|---|---|---|---|
| E3-R3-1 | MAJOR | R-E3-B9-18 with the reviewer's proposal: in a download the project part travels only when the postmortem and notes sections are on, no filter kind but `projects` is active, its project is in the project filter and the view keeps every task of that project (so an archived task the default view hides drops it), else `null`; the «Closed projects» rows follow the project filter (`view.p`) on the page, in print and in the download, Globex's (0 tasks) included, their projects added to the file's list so it opens on the same rows; the rows carry only numbers and names; HLR-3103, LLR-3103.1 and LLR-3104.1 amended for the owner's review page; new thresholds (status, search, notes off, chip off, archived, filtered out; all-report rows) | HLR-5987 (statement, traceability); LLR-5987.2 (rewritten, NC), LLR-5987.3 (rewritten, 11 arms, NC = the E1 rule); §1; Amended canon `HLR-3103`, `LLR-3103.1`, `LLR-3104.1`; graph `[Interface: workspace page]` (`renderPostmortem`, `closedKept`, `reduce`); examples `download.*`; cases LLR-5987.2/2–5, LLR-5987.3/1–11 |
| E3-R3-2 | MAJOR | R-E3-B9-19: the chart reads R2's `StageRow.size_end`; no node takes a `Calendar` to count with; the span is R3a's `axis_span` | HLR-5985; LLR-5985.3 (statement, threshold `html.<p>.chart.size_end`); graph `_chart_svg`, `section_html` (no `cal`); examples `html.p-acme.chart`; case LLR-5985.3/2 |
| E3-R3-3 | MAJOR | the heading and the closed cell by the end basis: `completed — last activity Mon Sep 7, 2026` / `last activity Sep 7`; basis `today` on a closed project → `cancelled — closing day unknown` / `unknown` | LLR-5985.1 (amended, NC), LLR-5986.1 (amended); HLR-5986; graph `section_html`, `closed_row_html`; examples `copy.report_h2_closed_last`, `_unknown`, `copy.closed_cell_*`, `html.p-app.h2`, `closed_projects[2].closed_text`, `variants.basis_today_*`; cases LLR-5985.1/3–4, LLR-5986.1/3–4 |
| E3-R3-4 | MAJOR | the H tile of a not-started project reads `not started` · `plan 29 wd`; no tile or closed cell writes `None` (R3a's `num` / `sgn`) | LLR-5985.2 (amended, NC = the E1 f-strings), LLR-5986.1; graph `section_html`, `closed_row_html`; examples `copy.tile_not_started`, `variants.unstarted_initech_tiles`, `variants.unstarted_holds_none`; case LLR-5985.2/4 |
| E3-R3-7 | MAJOR | R-E3-B9-21: the hostile fixture (R3a's script) carries `<img src=x onerror=…>`, `</script><script>…`, `" onmouseover="…`, `<!--` and `&amp;` in the project, stage, roadblock, owner, added-task, slipped-task and board names, with R1-written history; the test parses the written file with `html.parser`: tags within the constant set, no `on*` attribute, no `href`/`src`, no comment, every payload as text; HLR-5985's NC re-pointed to a payload that becomes an element; the Chromium case runs where a browser is available (CI) — Playwright is not installed here, so it skips here and the review page says so | HLR-5985 (NC), LLR-5985.6 (rewritten, 6 arms); §1 Not in; examples `hostile.*` (`fields`, `escaped`, `reference_parse`, `constant_tags`); cases LLR-5985.6/1–6 |
| E3-R3-8 | MAJOR | R-E3-B9-17: R3b lands after R3a and imports R3a's exports (`axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, the copy), never re-implementing them; TC-7460 moves here as the integration case of `H` on the postmortem (LLR-5984.2/3); the `extract` change's callers are named (E3-R3-14) | header; §1; LLR-5984.2 (threshold, TC-7460); §6 (the imported row); Cross-increment seams; graph `[Interface: R3a exports]`, baseline entity; script (runs R3a's in memory, `imported_copy`, `imported_constants`); case LLR-5984.2/3 |
| E3-R3-9 | MINOR | fixed in place: the tiles read `Summary` (`roadblocks`, `days_open`, `days_silent`, `slips`, `unforeseen`, `tasks`, `lead_median`) | LLR-5985.2; graph `section_html`; script `tiles` |
| E3-R3-11, -12, -13 | MINOR | through R3a's names: the stage table's tallies by each task's stage today (`per_stage`), the chart's span with clipped far values (`axis_span`), `(removed stage)` (`slip_name`) | LLR-5985.3, LLR-5985.4; graph `section_html`, `_chart_svg` |
| E3-R3-14 | MINOR | `extract(…, postmortem: bool = True)`: `False` gives `null` and reads no history (new **LLR-5984.7**, TC-7493); the deck-only call sites are outside R3b's files: Addendum A-R3b-1 | HLR-5984; LLR-5984.7; LLR-5988.2 (threshold uses the flag); §1 Not in; Amended canon `LLR-3101.1`; graph `extract`; cases LLR-5984.7/1–3 |
| E3-R3-15 | MINOR | fixed in place: the compile and the build of each project's part are guarded; a raising row or section builder gives the paragraph, the others stay whole | LLR-5984.6 (statement, 3 arms, NC); graph `postmortem_part`; cases LLR-5984.6/1–3 |
| E3-R3-16 | MINOR | stageless closed projects are excluded from the table (the view refuses them); the columns listed for the review page (A-R3b-2) | HLR-5984, HLR-5986, LLR-5984.4 (amended); graph `postmortem_part`; examples `variants.stageless_completed_rows`; case LLR-5984.4/2 |
| E3-R3-18 | MINOR | addendum for E4 (A-R3b-3); LLR-5988.2 names the Windows ceiling | LLR-5988.2; examples `perf.windows_total_ceiling_seconds` |
| E3-R3-19 | MINOR | fixed in place: LLR-5987.3's threshold can now fail for the right reason (the E1 rule leaks under a status filter; Globex's row is kept with no filter) | LLR-5987.3; `02-test-cases-R3b.md` |
| E3-R3-5, -6, -10, -17 | — | R3a's (the view) | `incR3a/e3-corrections.md` |

### Corrector's notes (no new ruling)

- **C-R3b-1, the part's `html` is the section's inner HTML.** E1 had it start with
  `<section id="s-postmortem">` while the shell already holds that section and the script sets its
  content: a nested section with a duplicate id. The part's `html` now starts with its `<h2>`
  (LLR-5984.2, `tc_7460.html_starts`; I-R3-3 note in `incR3/e1-notes.md` §7).
- **C-R3b-2, the downloaded closed rows reopen.** `reduce()` builds the file's project list and
  hash whitelist from the kept tasks, so a kept closed row of a project with no kept task (Globex)
  would vanish when the file opens; the rows' projects join the list (counts over kept tasks: 0).
- **C-R3b-3, `search_keeps_all`.** A search that leaves out no task still drops the part, because
  the rule is the reviewer's «no filter kind but `projects`»; it is conservative, never a leak
  (A-R3b-4).

## Addenda for E4

- **A-R3b-1 (E3-R3-14), for the conductor.** The deck-only callers should pass
  `postmortem=False`: `app.py:762` (the presentation's `x`), `app.py:4511`
  (`_on_report_chosen` when `kinds` holds no `workspace`) and `__main__.py:213`
  (`--report deck`). `app.py` is R3a's file and R3a lands first, so the two `app.py` arguments
  can only land at R3b's integration; `__main__.py` is owned by neither. Until a ruling, the
  default `True` keeps every caller working and the deck ignores the part (LLR-5987.5): the cost
  is the compile (≤ 1 s a project, 0.25 s per closed project). If a caller passes the keyword,
  the spies at `tests/test_lens_app.py:1513` and `:2151` take it too.
- **A-R3b-2, for the owner's review page.** The «Closed projects» table's eight columns (project,
  board, closed, plan → actual, Δ wd, roadblocks, wd without follow-up, dates moved later) against
  the round's «una fila y sus cuatro números» (E3-R3-16); the canon amendments `HLR-3103`,
  `LLR-3103.1`, `LLR-3104.1` (R-E3-B9-18); Playwright is not installed on this machine, so the
  browser nodes skip here and run on the CI (R-E3-B9-21).
- **A-R3b-3 (E3-R3-18).** TC-7488's and TC-7489's TIMING lines are read on the Windows CI; a total
  past `perf.windows_total_ceiling_seconds` (2 s) sends the shared pass (I-R3-4) back to the
  conductor.
- **A-R3b-4.** For the owner: should a search that leaves out no task keep the part in a download
  (C-R3b-3)? The rule as written drops it.

## Checks run (pasted)

**Examples** — run twice from the worktree root (it runs R3a's script in memory), compared byte
for byte:

```
wrote /home/javierg/github/taskboard-wt/b9/.dev-flow/2026-12-18-batch-02/incR3b/examples/examples.json
engine: taskboard.postmortem
stand-in fields: none
closed rows: ['dev:p-acme', 'dev:p-globex', 'dev:p-app']
reference parse: {'tags': ['table', 'tbody', 'td', 'tr'], 'attrs': [], 'every_field_as_text': True}
R3B DETERMINISTIC
```

**Quoted keys** — every backticked `examples.json` key in `01-requirements.md`, both graphs and
the cases: `checked 78, missing [html.parser]` (the Python module, not a key); the cases'
example-id column: `checked 40, missing []`.

**Code-Wire lint**:

```
$ codewire_lint incR3b/graph-baseline-R3b.cw.md
not read=0 nodes=10 entities=4 edges=6
$ codewire_lint incR3b/graph-R3b.cw.md
not read=0 nodes=5 entities=3 edges=17
```

**trace_check** (`--req ".dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md" --base d6d9681
--src taskboard`):

```
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR3b/01-requirements.md
trace_check: 1 US, 27 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 23 gap(s)
(TEST lines: 22)
```

Only TEST (the tests do not exist yet; 5 requirements are covered by shipped test ids they
cite) and EVID gaps remain; US, CASE and SLICE: 0.
