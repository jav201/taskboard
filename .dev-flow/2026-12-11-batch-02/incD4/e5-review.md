# E5 review — incD4, recent and the visual pass (batch 2026-12-11-batch-02)

Code + security lens, one pass, at HEAD `e88d155` (the review worktree's tip). Inputs read:
`00-e1-rulings.md` (R-E1-16..18, R-E1-40..47), `00-e3-rulings.md` (R-E3-1, -2, -9, -10 and the
incD4 rulings), `interfaces.md` (I-D4-1, I-D1-1, I-D2-1/-2, I-D3-1), `incD4/01-requirements.md`,
`incD4/02-test-cases-D4.md`, `incD4/e3-review.md`, both incD4 graphs,
`incD4/examples/compute_examples.py` + `examples.json`, the diff, and the tests.

**Scope note.** The brief's diff range `f423298..HEAD` also carries incD5 (the typed-date echo:
`modals.py`'s `DatePickerMixin`/`date_echo`, `tests/test_date_echo*.py`), committed after incD4's
GREEN. `taskboard/app.py` is byte-identical at incD4's GREEN `2ac8f7d` and HEAD
(`git diff 2ac8f7d HEAD -- taskboard/app.py` is empty), so the incD4 product change is `app.py`
plus `InkArea`'s optional `extra_styles` in `modals.py`; the incD5 part is out of this review's
scope (checks below).

**Missing input.** `incD4/e4-deviations.md` does not exist, and `incD4/evidence/` is absent
(incD1–D3 have both); the only E4 record is `steps.log`'s one line. That is a finding (E5-D4-8)
and the reason the mutation evidence below is mine.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-D4-1 | impl | MAJOR | A readable board whose project `id` is not a string (a JSON object/array) is kept by `Project.from_dict` (`id=d.get("id") or _new_id()`, no type rule) and makes incD4's new per-paint project map raise `TypeError: cannot use 'dict' as a dict key (unhashable type: 'dict')`. `CaptureView.on_mount` calls `_paint`, so `n` raises on a board the loader accepted and every other view drew; Textual's `_handle_exception` "always results in the app exiting". Before incD4 `_paint` had no project map. This is the E5-D1-1 class (an unhashable element raising in a shipped path), on the board side. | app.py:2090 (`projects[project.id] = (project.name, project.color)`); models.py:988-989; run 4 (traceback `app.py:1948 on_mount → app.py:2090 _paint`, `app._exception` set); run 3 A2 | Guard the new map: `_paint` keeps a project only when `isinstance(project.id, str)` (the minimal fix inside the slice). File the root cause as a backlog item: `Project.from_dict` should keep `id` only as a non-empty `str`, else `_new_id()`. Add one threshold: a board file with `"id": {"x": 1}` opens the capture view and draws the block with no project from that board (or the board is rescued), and `n` raises nothing. |
| E5-D4-2 | design-gap | MINOR | The hostile-text cut is applied to the **record's** project text *before* the lookup, never to the project name actually **drawn**. When the id is on a readable board the row draws `project.name` raw (`app.py:1460` then `:1577`), so: (a) a board project name holding a newline (`strip_controls` keeps `\n`) injects a second rail line that reads exactly like a filing — run 3 A1 renders `✓ Arreglar el login · Huerta` then a fake `✓ Regar los tomates…`; (b) a 2 MB board name costs 0.73 s per paint, the cost `_one_line` was added to prevent (run 3 A3); (c) a board project name longer than 48 chars is cut before the `by_name` lookup, so an append naming it draws violet instead of the project's colour (54-char check: `colour: violet`, LLR-5532.3/.6). LLR-5532.2's rule ("a record's title or project is cut at its first newline") and `recent_rows`' graph func cover the record text only, so the requirement and the graph share the gap. | app.py:1459-1464, app.py:1577; models.py:530-540 (`strip_controls` keeps `\n`), models.py:988-1000; run 3 A1/A3 and the 54-char run | Look the record's `project` up untruncated, then apply `_one_line` to the name actually drawn (the board's name or the stored text) in `recent_rows`. Update LLR-5532.2 and `recent_rows`' graph func to "whichever project text is drawn". Add two thresholds: a readable board's project name holding `\n` adds no rail line, and a 49+ char name's append row keeps that project's colour. |
| E5-D4-3 | impl | MINOR | `examples.json` no longer reproduces from the tree it tests: `pad.wait_cases.upper_colon` is `" pay"` while the shipped `wait_target` (amended by E5-D3-6 to clean and strip the rest) returns `"pay"`; the recompute's only difference. The file was generated at `886a081`, before incD1–incD3 landed. No test reads that value, so nothing is RED, but the increment's claim that every example is produced by the script is now false. | examples.json:713; compute_examples.py:525; run 2 | Regenerate `examples.json` from this tree (one value moves) and re-run the script in the E4 handback; or drop `upper_colon` as unused. |
| E5-D4-4 | impl | MINOR | TC-5827's hostile-title half cannot prove LLR-5532.2's "cut at its first newline": the fixture's first newline is 2 000 000 characters in (`"A" * 2_000_000 + "\nrecent\n✓ fake"`), so a build that only truncates to 48 characters passes every assertion. Mutant M5 (`_one_line` → `value[:48]`) survives TC-5827; the LLR-5532.2/8 row's `full` mark is not earned for the newline clause. | tests/test_capture_recent.py:470-484; compute_examples.py:415-429; 02-test-cases-D4.md:71; run 6 (M5) | Add a hostile title whose newline is inside the first 48 characters (e.g. `"Arreglar\n✓ fake · Coche · just now"` → `Arreglar`, the fake line absent) to TC-5827 and the examples; keep the `/8` `full` mark only then. |
| E5-D4-5 | impl | MINOR | The 02 doc marks HLR-5537/1 `partial`, but AT-5535 drives all four of its LLRs — the project destination's colour, the task destination's title and its project, the dim `why`, the loose line, and the waiting note's `⧗`/`then →` lines. The mark understates; E3-incD4-6's stated reason ("no waiting note") does not match AT-5535's body. | 02-test-cases-D4.md:45; 01-requirements.md:560-568; tests/test_capture_recent_app.py:471-500 | Mark HLR-5537/1 `full`. |
| E5-D4-6 | impl | MINOR | The AT-5534 row's coverage cell claims `LLR-5536.1–.7`, but AT-5534 drives .1–.6 only; the 2 001-character line, the 120-row cap and the measured repaint (LLR-5536.7) belong to TC-5849, not the AT. | 02-test-cases-D4.md:174; 01-requirements.md:547-559; tests/test_capture_recent_app.py:387-465 | Change the cell to `LLR-5536.1–.6` (LLR-5536.7/.8 are TC-5849/TC-5850). |
| E5-D4-7 | impl | MINOR | `Inbox._entry` accepts a record whose `project` or `title` is the empty string (it type-checks only), and the recent block then draws the empty-middle shape LLR-5532.3's NC calls RED: `✓ Arreglar el login ·  · 3 min`, and `✓  · p-gone · 3 min`. A corrupt or hand-edited store reaches it; the product's own writers never produce one. | inbox.py:93-102 (`REQUIRED`), inbox.py:648-665 (type checks only), inbox.py:660-663 (no blank `title`/`project` rule); app.py:1459, app.py:1577; run 3 A5 | Read a blank stored `project` as `no project` (violet) and a blank `title` as the record's `text` first line — or drop a record whose `title`/`project` is blank at `_entry` — and add one hostile-store threshold. |
| E5-D4-8 | impl | MINOR | The increment's E4 record is missing: `incD4/` holds no `e4-deviations.md` and no `evidence/` (incD1–D3 have both), so the implementer/tester/integration handbacks and the mutant list the E5 review is meant to re-check cannot be read. `steps.log` records only "19 A, 3 B, 2 D, no product defect". | `ls .dev-flow/2026-12-11-batch-02/incD4/` → `01-requirements.md`, `02-test-cases-D4.md`, `e3-review.md`, `examples/`, two graphs; the same listing for incD1–D3; steps.log last line | Write `incD4/e4-deviations.md` and `incD4/evidence/` as incD1–D3 do (the handbacks, the 19/3/2 counts' meaning, the mutant list). |

## Runs

Environment (the commission's venv):

```
$ /home/javierg/github/taskboard/.venv/bin/python -c "import sys, textual; from importlib.metadata import version; print('python', sys.version.split()[0], '| textual', textual.__version__, '| rich', version('rich'))"
python 3.14.10 | textual 8.2.8 | rich 15.0.0
```

**Run 0 — the diff the brief asks for.**

```
$ git diff --stat f423298 HEAD -- taskboard/ tests/
 taskboard/app.py                 |  383 ++++++++++++++---
 taskboard/modals.py              |  167 +++++++-
 tests/test_capture_append.py     |   14 +-
 tests/test_capture_append_app.py |    6 +-
 tests/test_capture_recent.py     | 1167 ++++++++++++++++++++++++++++++++++++++
 tests/test_capture_recent_app.py |  534 +++++++++++++++++
 tests/test_capture_view.py       |   96 ++--
 tests/test_capture_wait.py       |   16 +-
 tests/test_capture_wait_app.py   |    7 +-
 tests/test_date_echo.py          |  813 ++++++++++++++++++++++++++
 tests/test_date_echo_app.py      |  395 +++++++++++++++++
 11 files changed, 3468 insertions(+), 130 deletions(-)
$ git diff 2ac8f7d HEAD -- taskboard/app.py | wc -l
0
```

(The second line is why the incD5 half of `modals.py`/`test_date_echo*` is out of scope: no incD4
product code changed after the GREEN.)

**Run 1 — the capture family and the two suites the 02 doc names, all GREEN at HEAD.** Every run
with `HOME` a fresh temp folder (the suite's own `tests/conftest.py:26-35` also points
`Path.home()` at one):

```
$ export H=$(mktemp -d) && HOME=$H /home/javierg/github/taskboard/.venv/bin/python -m pytest \
    tests/test_capture_recent.py tests/test_capture_recent_app.py tests/test_capture_view.py \
    tests/test_capture_wait.py tests/test_capture_wait_app.py tests/test_capture_append.py \
    tests/test_capture_append_app.py -q -p no:cacheprovider
309 passed in 289.16s (0:04:49)
$ HOME=$(mktemp -d) … -m pytest tests/test_colour_budget.py tests/test_colour_budget_app.py \
    tests/test_view_survival.py -q -p no:cacheprovider
68 passed in 23.45s
```

**Run 2 — the examples recompute.** Script sets `HOME` to a temp folder itself; run from the tree
root, then a deep walk of the two JSON trees:

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
    .dev-flow/2026-12-11-batch-02/incD4/examples/compute_examples.py > /tmp/d4_recompute_e5.json
exit=0
DIFF /pad/wait_cases/upper_colon 'pay' ' pay'
compared
$ HOME=$(mktemp -d) … -c "from taskboard.inbox import wait_target; print(repr(wait_target('WAIT: pay')))"
'pay'
```

So one value moved (recomputed `'pay'` vs committed `' pay'`) — E5-D4-3.

**Run 3 — probe 3** (`/home/javierg/.hermes/cache/scratch/e5_incD4_probe3.py`; scratch only, no
repo file touched; `HOME` temp):

```
== A1 a readable board's project name holding a newline (strip_controls keeps \n) ==
  loaded name: 'Huerta\n✓ Regar los tomates · Coche · just now'
  recent_rows project: 'Huerta\n✓ Regar los tomates · Coche · just now'
  _recent_block lines:
    '────────────────────────────────────────'
    'recent'
    '✓ Arreglar el login · Huerta'
    '✓ Regar los tomates…'
== A2 a readable board's project id of the wrong type (dict) — _paint's map ==
  loaded id: {'x': 1}
  map: TypeError: cannot use 'dict' as a dict key (unhashable type: 'dict')
== A3 a readable board's project name of 2 MB (no newline) ==
  recent_rows + _recent_block: 0.733 s (96 cells drawn)
== A4 a readable board with 50,000 projects: the per-paint map ==
  map + recent_rows: 0.014 s
== A5 a stored record with a blank project / blank title (Inbox._entry accepts) ==
  _entry(blank project) is not None: True
  rendered: '────────────────────────────────────────\nrecent\n✓ Arreglar el login ·  · 3 min'
  _entry(blank title) is not None: True
  rendered: '────────────────────────────────────────\nrecent\n✓  · p-gone · 3 min'
```

The 54-char append-name check (same scratch probe, separate call):

```
name len: 54
row project: 'Huerta de la familia del pueblo de al lado con t' | colour: violet
rendered: '────────────────────────────────────────\nrecent\n✓ Regar los tomates · Huerta de la familia del …'
```

**Run 4 — probe 2** (`…/e5_incD4_probe2.py`; the live pilot): the hostile board through `n`.

```
== the rail with a hostile board project name ==
   0 | '▌1 una nota'
   1 | '▌  · loose — stays here'
   2 | ''
   3 | '────────────────────────────────────────'
   4 | 'recent'
   5 | '✓ Arreglar el login · Huerta'
   6 | '✓ Regar los tomates…'
  fake rows: ['✓ Regar los tomates…']
== a hostile board project id (a dict) through `n` ==
╭───────────────────── Traceback (most recent call last) ──────────────────────╮
│ .../taskboard/app.py:1948 in on_mount                                        │
│ ❱ 1948 │   │   self._paint()                                                 │
│ .../taskboard/app.py:2090 in _paint                                          │
│ ❱ 2090 │   │   │   │   projects[project.id] = (project.name, project.color)   │
╰──────────────────────────────────────────────────────────────────────────────╯
TypeError: cannot use 'dict' as a dict key (unhashable type: 'dict')
  capture opened; screen: CaptureView
  app exception: TypeError("cannot use 'dict' as a dict key (unhashable type: 'dict')")
  screens: ['Screen', 'CaptureView']
```

The screen is pushed, but the mount exception is the app's (`run_test` re-raises it; Textual's
`_handle_exception` docstring: "Always results in the app exiting", textual/app.py:3263-3266).

**Run 5 — the write check** (part of probe 1; snapshot of every file under `HOME` around
`n → alt+r → esc`):

```
== B n / alt+r / esc write check ==
  screen after alt+r: AddedList | back on capture: True
  files under HOME: 7 | added: [] | removed: [] | changed: []
  quiet: True
```

Combined with the read (the new functions — `age_label`, `_one_line`, `recent_rows`,
`_recent_block`, `rail_rows`, `capture_head`, `head_counts`, `option_key`, `_gaps`,
`pad_highlights`, `PadArea._build_highlight_map`, `action_recent` — call no save; `last_dump` and
`board_lanes` only read), this is the run behind "nothing writes on the viewing path". The
`alt+r → ↵` jump's writes are the shipped `open_on_board`'s (not snapshotted, see below).

**Run 6 — the tests can fail.** Five mutants on a scratch copy of the tree
(`/home/javierg/.hermes/cache/scratch/e5_mut`; the worktree was never edited), each against the
one test that should catch it:

```
M1 oldest-first: reversed(prune_dumped) -> prune_dumped
  FAILED (good): 1 failed in 0.90s
M2 char end instead of UTF-8 byte end (title/wait span)
  FAILED (good): 1 failed in 2.05s
M3 drop the started note from the head
  FAILED (good): 1 failed in 1.46s
M4 the wait tone over the pen (no gaps)
  FAILED (good): 1 failed in 2.64s
M5 no cut at the first newline in a record title
  PASSED (NOT killed): 1 passed in 2.27s
restored: True
```

M1–M4 were caught by TC-5826 / TC-5843 / TC-5855 / TC-5848 (and the same code is behind
AT-5531 / AT-5534 / AT-5536). M5 survived — E5-D4-4.

**Read-and-run checks that came out clean:**

- **Interfaces.** `pad_highlights` calls `url_spans` (I-D1-1) and `wait_target` (I-D3-1) and
  nothing re-implements either in `app.py` (the imports and the calls are the only occurrences;
  the examples script now uses the shipped readers too). `head_counts` returns the I-D4-1 tuple
  and `_paint` unpacks it as `(notes, to_file, waiting, loose)`. The bare `wait` line takes no
  span and `foohttps://…` no URL span — both asserted by TC-5844/TC-5845 (GREEN).
- **The recent rows.** Newest-first, at most five, the 7-day window's kept half at exactly
  604 800 s, an unknown id's stored text in violet, `no project` violet, an append's green —
  TC-5826..TC-5831 and the ages TC-5832..TC-5836, AT-5531 (GREEN). `prune_dumped` (inbox.py:505-520) is the one window.
- **The header.** A+W+L=N, the started note loose, the unread suffix after the counts —
  TC-5855..TC-5859 and AT-5536 (GREEN); `head_counts`' `loose = notes - to_file - waiting`
  cannot go negative because `to_file`/`waiting` are disjoint subsets.
- **The highlights.** Byte offsets on `Arreglar el botón` (18 bytes, 17 chars) and `wait @maría`,
  the pen precedence (title-bold then pen colour; `soon` only in the pen's gaps; the underline
  added under the pen colour), the divider out of the map, the 2 001-char line and the 120-row
  cap — TC-5843..TC-5850, AT-5534 (GREEN), including the merged-map assertions that read the
  pad's spans before the pen's.
- **The rail colours.** Project/task destinations in the project's colour from `hit_text`, `why`
  dim, the loose line, the waiting `then →` line — TC-5851..TC-5854, AT-5535 (GREEN).
- **`alt+r`.** The cursor on the filing's task (not the list's first row), the first row with no
  filing / an archived / a deleted target, no toast, `esc` back to the pad — TC-5839..TC-5842,
  AT-5533 (GREEN). The record's `board` is only compared as a string (`AddedList._place_on_target`,
  app.py:1051-1063), never opened.
- **The shipped tests re-baselined, not weakened.** `test_TC_4409`, `test_TC_4410`,
  `test_TC_4475`/`4478`/`4479`/`4485b`,  `test_TC_4553`, `test_AT_4401`, `test_AT_4403`,
  `test_TC_5794`, AT-5521, AT-5525 and the append family were read in the diff; each keeps its
  positive half and moves only the superseded text/marks (R-E1-46, E3-incD4-7).
- **The full/partial marks** were re-derived for all 9 HLR rows, all 114 LLR rows and the 6 AT
  rows against the test bodies: two are wrong (E5-D4-5, -6) and E5-D4-4 weakens a `full`
  LLR row; the rest hold.
- **The pad's cost on a big pad** (LLR-5536.7): TC-5849's median keystroke measurement is
  GREEN, and the pen map is passed in (no second tokeniser pass).

## checks not run, and why

- **The full suite** (the batch's ~4 800 tests): not run; I ran the capture family plus the
  colour-budget and view-survival suites at HEAD (run 1). The increment's own full-suite record
  is part of the missing E4 record (E5-D4-8), so it could not be re-read either.
- **incD5's part of the given diff** (`modals.py`'s `date_echo`/`DatePickerMixin`,
  `tests/test_date_echo*.py`): a separate increment, out of this review's scope; `app.py` is
  unchanged at the incD4 GREEN vs HEAD, so no incD4 product code moved after the GREEN.
- **The `alt+r → ↵` jump's writes**: only `n / alt+r / esc` was snapshotted (run 5). `↵` calls
  the shipped `open_on_board`, which leaves the capture view (its own pad save) and may switch
  the board (a switch's writes); those are shipped paths, not incD4's, and the jump itself is
  AT-5533's.
- **The Windows/macOS paths**: this increment touches no platform path (R-E1-2); nothing to
  fake.
- **Textual's internal per-span style composition** (whether an additive merge paints as read):
  read from `TextArea._highlights` and exercised only through the painted-cell tests (run 1),
  not unit-run.
- **A 100k-record hostile store's per-paint `prune_dumped` cost**: not measured; `_paint` called
  `prune_dumped` for the dumped count before this increment too, so the cost is not new, and the
  store is capped (`STORE_MAX_BYTES`).
- **Mutants beyond the five**: five representative ones (run 6); four killed, one survived
  (E5-D4-4). The increment's own mutant list is missing (E5-D4-8).
- **The E4 deviations/evidence**: absent (E5-D4-8), so no implementation claims to re-check.

## verdict: 0 BLOCKER, 1 MAJOR, 7 MINOR
