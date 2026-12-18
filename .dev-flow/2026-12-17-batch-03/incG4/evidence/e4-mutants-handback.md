# E4 mutant battery + amended-canon case rows — incG4 (batch 2026-12-17-batch-03)

Worktree `taskboard-wt/g4-mut` (the integrated GREEN increment, `21bfde0`). No git state
changed; every process importing `taskboard` ran under a throwaway `HOME`; the battery ran in a
scratch copy (`/tmp/incG4-mut-slfM/tree`), never in this worktree; only targeted tests ran,
never the whole suite.

**Result: 42/45 KILLED, 3 SURVIVED (findings F-1..F-3), 0 TIMEOUT, 0 NO-TESTS, 0
MUTANT-BROKEN, 0 ANCHOR-MISSING.** Job 2 added 35 case rows and wrote 2 tests; one of them is
RED on the integrated tree (finding F-4, a product gap against an amended canon clause).

## Files

- `evidence/mutant_runner.py` — the template, filled (REPO this worktree, PY the project venv,
  OUT below, SCRATCH a `mktemp -d` folder given on the command line), with the batch's harness
  extensions (several product files per mutant, fresh HOME per run, pristine baseline,
  NO-TESTS / MUTANT-BROKEN). Its docstring holds the variant rule (one mutant per NC; an
  alternative already realized by another NC moves to the next alternative or another site).
- `evidence/e4-incG4-mutants.txt` — the runner's transcript (generated, never typed).
- `02-test-cases-G4.md` — new section "Amended canon requirements — every other id of each row".
- `tests/test_present_html_export.py` — new `test_LLR_4501_3_LLR_4501_4_hidden_entries_keep_the_H_deck_bytes` (3 nodes, GREEN).
- `tests/test_present_entries_deck.py` — new `test_LLR_4502_1_x_holds_no_entry_of_a_hidden_task` (RED, F-4).

Run: `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-03/incG4/evidence/mutant_runner.py "$(mktemp -d)"`
(`--validate` first: "anchors OK: 45 mutants, every anchor unique in its pristine file" on the
first pass — no anchor needed fixing). Pristine baseline of every target: 19 + 8 + 12 + 33
passed, exit 0 in all four files.

## Battery (45 = 9 HLR + 36 LLR negative controls)

| NC | mutant | file | target | verdict |
|---|---|---|---|---|
| HLR-5731 | the notice evaluated in on_mount while the home is pushed | `app.py` | `-k TC_6422` in test_followup_notice.py | KILLED |
| HLR-5732 | the owner part omitted from a notice line | `app.py` | `-k TC_6425` in test_followup_notice.py | KILLED |
| HLR-5733 | every other board read through peek_board (quarantines a deep board) | `app.py` | `-k TC_6427 or TC_6428 or TC_6460` in test_followup_notice.py | KILLED |
| HLR-5734 | e bound but no repaint on the press | `app.py` | `-k TC_6432` in test_present_entries_keys.py | KILLED |
| HLR-5735 | view 3 entries in board order with no project suffix | `views.py` | `-k TC_6439 or TC_6440` in test_present_entries_views.py | KILLED |
| HLR-5736 | a blank reserved row while entries are hidden (views 1/2) | `views.py` | `-k TC_6442` in test_present_entries_views.py | KILLED |
| HLR-5737 | the entries never included in the deck | `app.py` | `-k TC_6444` in test_present_entries_deck.py | KILLED |
| HLR-5738 | a deck row escaped by hand (& only) instead of report._e | `report_deck.py` | `-k TC_6448` in test_present_entries_deck.py | KILLED |
| HLR-5739 | only a shifted key (shift+e) bound, no letter fallback | `keymap.py` | `-k TC_6453 or TC_6454` in test_present_entries_keys.py | KILLED |
| LLR-5731.1 | the app marked noticed before reading the lanes (never shown) | `app.py` | `-k TC_6421` in test_followup_notice.py | KILLED |
| LLR-5731.2 | the notice called in on_mount before the home is pushed | `app.py` | `-k TC_6422` in test_followup_notice.py | KILLED |
| LLR-5731.3 | no session flag: every board start evaluates the notice | `app.py` | `-k TC_6423` in test_followup_notice.py | KILLED |
| LLR-5732.1 | the title always plural (roadblocks) | `app.py` | `-k TC_6424` in test_followup_notice.py | KILLED |
| LLR-5732.2 | @None printed for a roadblock without owner | `app.py` | `-k TC_6425` in test_followup_notice.py | KILLED |
| LLR-5732.3 | the notice rows sorted by descending silent days | `app.py` | `-k TC_6426` in test_followup_notice.py | KILLED |
| LLR-5733.1 | Board.load on the missing board (seeds and saves it) | `app.py` | `-k TC_6427 or TC_6460` in test_followup_notice.py | KILLED |
| LLR-5733.2 | the missing board skipped silently | `app.py` | `-k TC_6428 or TC_6464` in test_followup_notice.py | KILLED |
| LLR-5733.3 | the parse error propagated (ValueError not caught) | `app.py` | `-k TC_6429 or TC_6465` in test_followup_notice.py | KILLED |
| LLR-5733.4 | all roadblocks listed, no elision | `app.py` | `-k TC_6430` in test_followup_notice.py | KILLED |
| LLR-5733.5 | notice lines cut with Python len() | `app.py` | `-k TC_6431` in test_followup_notice.py | **SURVIVED (F-1)** |
| LLR-5734.1 | e/E ignored (the toggle does nothing) | `app.py` | `-k TC_6432` in test_present_entries_keys.py | KILLED |
| LLR-5734.2 | the entries state reset to shown on every view switch | `app.py` | `-k TC_6433` in test_present_entries_keys.py | KILLED |
| LLR-5734.3 | the entries row omitted from PRESENT_KEYS | `keymap.py` | `-k TC_6434` in test_present_entries_keys.py | KILLED |
| LLR-5734.4 | the hint wordings left as shipped (no e entries / e token) | `app.py` | `-k TC_6435` in test_present_entries_keys.py | KILLED |
| LLR-5734.5 | e/E bound only in PresentScreen.BINDINGS, not in the seat | `app.py, keymap.py` | `-k TC_6436` in test_present_entries_keys.py | KILLED |
| LLR-5735.1 | more than five entry rows (cap 6) | `views.py` | `-k TC_6437` in test_present_entries_views.py | KILLED |
| LLR-5735.2 | the view 3 block drawn across the full screen width (over the rail) | `views.py` | `-k TC_6438` in test_present_entries_views.py | KILLED |
| LLR-5735.3 | an open roadblock drawn with the resolved glyph | `views.py` | `-k TC_6439 or TC_6463` in test_present_entries_views.py | KILLED |
| LLR-5735.4 | the entries sorted by text | `views.py` | `-k TC_6440` in test_present_entries_views.py | KILLED |
| LLR-5735.5 | the entry row measured and cut with Python len() | `views.py` | `-k TC_6441` in test_present_entries_views.py | KILLED |
| LLR-5735.6 | the entry rows returned unpadded | `views.py` | `-k TC_6461` in test_present_entries_views.py | KILLED |
| LLR-5736.1 | an empty LOG rule left while entries are hidden (views 1/2) | `views.py` | `-k TC_6442` in test_present_entries_views.py | KILLED |
| LLR-5736.2 | the entry rows made view 3 cursor stops | `views.py` | `-k TC_6443` in test_present_entries_views.py | KILLED |
| LLR-5737.1 | the deck renders only the five rows the frame shows | `views.py` | `-k TC_6444` in test_present_entries_deck.py | KILLED |
| LLR-5737.2 | the entries passed to the deck regardless of the toggle | `app.py` | `-k TC_6445` in test_present_entries_deck.py | KILLED |
| LLR-5737.3 | the source board's projects iterated instead of the deck's | `app.py` | `-k TC_6446` in test_present_entries_deck.py | **SURVIVED (F-2)** |
| LLR-5737.4 | `<h3>Entries</h3>` emitted on a slide with no entries | `report_deck.py` | `-k TC_6447` in test_present_entries_deck.py | KILLED |
| LLR-5738.1 | the deck row inserted raw into the `<li>` | `report_deck.py` | `-k TC_6448` in test_present_entries_deck.py | KILLED |
| LLR-5738.2 | the entry row handed to the markup parser (no _literal) | `views.py` | `-k TC_6449 or TC_6462` in test_present_entries_views.py | KILLED |
| LLR-5738.3 | rows composed before stripping/flattening | `views.py` | `-k TC_6450` in test_followup_notice.py, test_present_entries_views.py, test_present_entries_deck.py | **SURVIVED (F-3)** |
| LLR-5738.4 | the shared cell ruler clip measures with Python len() | `views.py` | `-k TC_6451` in test_present_entries_views.py | KILLED |
| LLR-5738.5 | the stored entries list indexed without the reader's type checks | `views.py` | `-k TC_6452` in test_followup_notice.py, test_present_entries_views.py | KILLED |
| LLR-5739.1 | e/E added as a main-screen key (KEYMAP row to entries) | `keymap.py` | `-k TC_6453` in test_present_entries_keys.py | KILLED |
| LLR-5739.2 | only alt+e bound, no letter | `keymap.py` | `-k TC_6454` in test_present_entries_keys.py | KILLED |
| LLR-5739.3 | a 0 roadblocks without follow-up toast shown | `app.py` | `-k TC_6455` in test_followup_notice.py | KILLED |

Counts (transcript's own line): `counts: KILLED 42, SURVIVED 3 — total 45`.

## Findings (not fixed — for the conductor's ruling)

**F-1 — LLR-5733.5 SURVIVED: the notice's cut in display cells is unverified.** Mutant: the
notice lines cut with `len(line) <= cw` / `line[:cw - 1] + "…"` instead of `views.clip`.
TC-6431 stays green because every notice example (`notice.<w>.lines`, `notice.long.<w>.lines`)
is single-cell text (`«`, `»`, `·`, `…`, accented Latin): `len()` equals the cell count on all
of them, so no tested line can tell the two rulers apart. A notice line holding a wide glyph
(a CJK roadblock text or project name) is never tested. Same NC text as LLR-5738.4, whose
mutant (on the shared `views.clip`) is killed only through the entry-row CJK example.

**F-2 — LLR-5737.3 SURVIVED: the `x` deck's entry scope is masked by the renderer.** Mutant:
`action_export` iterates `self._board.projects` and reads `present_entries_data(self._board, …)`
instead of the proxy lanes. TC-6446 stays green: `report_deck._project_slide` looks entries up
only by the keys of the slides it renders, so entries attached for a hidden, archived or
out-of-view project have no slide to land on and never reach the file. The scope rule is held
twice (the app's attach and the deck's per-slide lookup); removing the first is invisible in the
written bytes. Either the defect is equivalent at the file channel (rule it so), or a test must
observe the dict handed to `report_deck.render` (e.g. spy on it) to pin LLR-5737.3's "attach
them only for the deck's projects".

**F-3 — LLR-5738.3 SURVIVED: incG4's own flatten is never exercised.** Mutant: `_entry_flat`
returns `str(value)` unchanged (no `strip_controls`, no whitespace collapse). TC-6450's three
nodes stay green because the control text is placed only in an entry's TEXT, which the I-G2-1
reader (`entries._field`) already strips and collapses; stage names are likewise normalised by
the I-G1-1 reader. The fields only incG4's flatten protects — the project name (view 3 suffix,
notice `<project>`, deck slide) and the board name in the notice's bad-board lines — never carry
a control or newline in any test. Probe on the scratch tree (`evidence/e4-mut-probe-flat.py`, run against the scratch tree,
a project named `"Portal\tAcme\nDos"`, a stage `"Integra\nción\x07"`):

```
stored project name: 'Portal\tAcme\nDos' | stages: ["'Integra ción'"]
pristine: frame row has newline/control: False | deck row: 'Dec 9 · ● Fix bug now · Integra ción'
mutant:   frame row has newline/control: True | deck row: 'Dec 9 · ● Fix bug now · Integra ción'
```

(the project name reaches the row unflattened under the mutant; the stage name is already flat
from its reader).

**F-4 — the amended HLR-4502 / LLR-4502.1 clause "no entry of a hidden task" is not met (new
test RED).** Job 2 found no test for it and wrote
`tests/test_present_entries_deck.py::test_LLR_4502_1_x_holds_no_entry_of_a_hidden_task`: Fixture
G view 1, `t-sso` hidden from the presentation, `x` with entries shown. It FAILS on the
integrated tree: the deck lists `Dec 16 · + Acme pide SSO: se agrega la tarea · Integración`,
the entry `e7` whose `task_id` is the hidden `t-sso`. Cause: `present_deck_boards` keeps the
source `Project` objects (their `extra["entries"]`) while dropping hidden tasks, and
`present_entries_data` reads every entry of the project. A pure probe
(`evidence/e4-mut-probe-hidden-task.py`, a `task` entry whose text equals the hidden
task's title) shows the shipped LLR-4502.1 itself ("hidden task … zero occurrences") broken
once entries are shown:

```
proxy tasks: ['a1']
deck entry rows: {'pA': ['Dec 10 · + HIDDEN-TASK-TITLE · no stage']}
hidden title in deck, entries hidden: False
hidden title in deck, entries shown:  True
```

Reading used: "an entry of a hidden task" = an entry whose `task_id` names a task the
presentation hides (my reading of the amended row; LLR-5737.3 itself speaks of projects only).
Ruling needed: fix the scope (filter entries whose `task_id` is a hidden task, deck and possibly
the LOG block) or narrow the amended row. The test is left RED; nothing in `taskboard/` changed.

## Job 2 — case rows added (`02-test-cases-G4.md`)

Before: trace_check already showed only the EVID line — it reads just the first id of each
amended row (16 ids, all with rows). Rows were added for the other 35 ids, one `<id>/1` each,
mapped to tests read for the amended clause:

LLR-2403.1, LLR-1904.1, HLR-1904, LLR-2002.1, HLR-2002, LLR-2405.1, HLR-2405, LLR-4501.3,
LLR-4501.4, LLR-4502.1 (partial — F-4), LLR-4502.2, LLR-4502.3, LLR-4502.4, LLR-4502.5,
LLR-4502.6, LLR-4506.3, LLR-4506.4, LLR-4506.1, LLR-4506.2, LLR-4506.5, LLR-4503.4,
LLR-3105.1, LLR-3106.1, LLR-3101.3, HLR-2701, HLR-2708, LLR-2708.1, LLR-2202.1, LLR-1001.1,
HLR-2103, LLR-2103.1, LLR-401.1, LLR-401.2, LLR-401.3, LLR-2402.1.

Notes: the amended row "HLR-4504 / HLR-4506.1, .2, .5" names an `HLR-4506.1` the canon does not
hold; the rows use the canon's `LLR-4506.1/.2/.5`. Tests written: the hidden-entries byte
identity with `H`'s deck (LLR-4501.3/.4, views 1/2/3, GREEN — no test compared bytes on a board
WITH entries hidden) and F-4's test (RED). Every mapped shipped test was run targeted per file
and passed: test_present_backlog_round 6, test_present_narrow 1, test_present_polish 9,
test_present_html_export 60 (the 3 new nodes included), test_report_deck 1 passed + 1 skipped
(`AT_3106` needs `playwright`, not installed — noted in its row), test_home_deferred_start 1,
test_boards 2, test_present 1, test_present_all 7, test_markup_census 4, test_lens_drawn 1.

## Final trace_check

```
$ python /home/javierg/.claude/skills/dev-flow/trace_check.py --req .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md --base 597412a --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-17-batch-03/incG4/01-requirements.md
trace_check: 1 US, 61 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 1 gap(s)
```
