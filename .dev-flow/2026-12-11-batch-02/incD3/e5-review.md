# E5 review — incD3, waiting (`alt+w`) on the capture pad (batch 2026-12-11-batch-02)

Code + security lens, one pass, at the worktree's HEAD (`2d87e86`; the change is the task's
`git diff f993f0f HEAD -- taskboard/ tests/`, which carries incD3's integration and, on top of it,
the incD2 E5 fix merge). No files changed under `taskboard/` or `tests/`, no git state touched
(mutants were run on a byte-copy in `/home/javierg/.hermes/cache/scratch/e5d3-mut`, restored and
diffed clean; see run 3).

Scope read: `COMMISSION.md`, `00-e1-rulings.md` (R-E1-11..15, 31, 33..39), `00-e3-rulings.md` /
`interfaces.md` (I-D3-1, I-D3-2, I-D2-1, I-D4-1), incD3's `01-requirements.md`,
`02-test-cases-D3.md`, both D3 graphs, `e4-deviations.md`, `examples/examples.json` and
`examples/compute_examples.py`, the whole `taskboard/inbox.py` diff and the `app.py` wait/rail/
header/undo paths, and the two new test files plus the shipped capture/store/append tests they
touch. The diff also carries incD2's E5 fix (`R-E5-2..4`: `sources`, `_links_ok`, `save_atomic`,
`_drop_appended`'s paths) merged after incD3's integration; I checked its incD3-facing arms
(LLR-5525.2/.4) and ran its tests, but did not re-review it as a whole — it is already ruled in
`incD2/e5-review.md` (see "checks not run").

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-D3-1 | design-gap | MAJOR | **The `then →` acceptance rows are the project-only example, not the rows the pad draws.** LLR-5523.6's threshold requires fixture F's N1 + `\nwait @maria` to read `   then → Eval harness · Client A ▰▰▰` (`then_row.hit`) and the cursor row (`then_row.cursor`); LLR-5523.7 requires the options `Eval harness` then `Pilot rollout` (`then_row.options`) and `then_row.other` after one `alt+o`; AT-5521 repeats both rows. On the built tree the pad scores the **mixed** list (incD2's `suggest_all`, I-D2-1): the chosen (top) option is the open task `Question bank`, the options are **three** (`add to: Question bank` · `Eval harness` · `add to: Steering committee`), and the app draws `   then → add to: Question bank · Eval harness ▰▰▰`; the second `alt+o` shows `then → Eval harness · Client A ▰▰▰`, not `then_row.other`. So two of LLR-5523.6's three alternatives and both of LLR-5523.7's are unreachable as written; `examples.json`'s `then_row.hit/.cursor/.other/.options` and `scores.n1_wait` are stale, and the graph's `rail_rows` examples repeat them. No test fails because TC-5810/5811/AT-5521 compute the rows from `suggest_all` themselves (test_capture_wait.py:143-151) and the test doc says the example is superseded — the requirement and its tests now disagree, and E3-incD3-2 was ruled `accepted` (00-e3-rulings.md) and repeated in `e4-deviations.md`, but the requirement and the example were never written back. | run 4 (A); 01-requirements.md:297-317, 466-477; examples.json `then_row`, `scores.n1_wait`; graph-proto-D3.cw.md:216-217; tests/test_capture_wait.py:143-151, 437-458; 02-test-cases-D3.md:43-48, 252-255 | Recompute `then_row` (and `scores.n1_wait`) with `suggest_all` and amend LLR-5523.6/.7 and AT-5521 to the three-option mixed list (naming the two task rows, the wrap after the third); update the graph's `rail_rows` examples in the same pass. If the project-only rows are to stay, the requirement must say the mixed list supersedes them and drop the numeric claim from the threshold. |
| E5-D3-2 | design-gap | MINOR | **LLR-5524.7's `YYYY-MM-DD` rule is not the rule its prescribed check implements.** The LLR says a value that is not a string in `YYYY-MM-DD` form reads as today, then prescribes `isinstance(value, str)` + `date.fromisoformat`. On Python 3.14 `date.fromisoformat` also accepts the basic form `20261128` and the ISO-week form `2026-W48-6`, so both survive `_parse` and the rail shows `since Nov 28 (13 days)` where the requirement says `since Dec 11 (0 days)`. No crash and no security impact (the value is still a date), but the 5/5 threshold names neither form and the rule as written is not the code. | run 4 (F); inbox.py:737-746; 01-requirements.md:363-371; tests/test_capture_wait.py:566-579 | Keep an entry only when `date.fromisoformat(value).isoformat() == value` (or a `\d{4}-\d{2}-\d{2}` fullmatch first); add `"20261128"` and `"2026-W48-6"` to LLR-5524.7's threshold and TC-5803. |
| E5-D3-3 | design-gap | MINOR | **AT-5524 files into a new project and cannot assert "no project was added".** The AT's text says "`alt+d` to the suggested project → … and no project was added"; all three `filing` notes score `+ new project` on fixture F, so `file_current` names a project and `enter` creates it (projects 2 → 3 in the run). The AT asserts `blocked`/`title`/`notes` only and is marked `full`; the test doc's Open gaps admits the clause is not asserted. | run 6; 01-requirements.md:488-493; tests/test_capture_wait_app.py:171-179, 255-265; 02-test-cases-D3.md:256-260 | Mark AT-5524/1 `partial` and either file a note that scores a project (e.g. N1 + `\nwait @maria`, or a task hit) so "no project was added" is true and asserted, or drop the clause from the AT. |
| E5-D3-4 | impl | MINOR | **Four AT rows are marked `full` for clauses their AT never drives.** AT-5525/1 lists LLR-5524.6/.7/.8 but runs three shapes (`wait_seen: 7`, one `"nope"` value, 1,001 entries); LLR-5524.6's `[]` and `"x"` are TC-5802's and LLR-5524.7's four bad forms — including `12`, the `isinstance`/TypeError arm E3-incD3-7 fixed — are TC-5803's. A mutant that removes the `isinstance(value, str)` guard fails only `TC-5803[12]` and leaves AT-5525 green (run 3, M10). Also: AT-5521/1 lists LLR-5523.7 but presses `alt+o` once (the wrap is TC-5811's); AT-5522/1 lists HLR-5522 and HLR-5521 but never the key row (TC-5790) nor the colon/case forms (TC-5781/5782); AT-5523/1 lists HLR-5524 but never the lenient read or the future date (AT-5525/TC-5812). The HLR table itself marks HLR-5522/1, HLR-5524/1 and HLR-5524/2 `partial`, so the two tables disagree. (The E3 blanket ruling already accepts `full` → `partial`; these rows were not re-marked.) | 02-test-cases-D3.md:56-65, 151-161; tests/test_capture_wait_app.py:185-290; tests/test_capture_wait.py:566-601; run 3 (M10, M13) | Mark those four rows `partial` with the missed alternative named, or extend the AT (putting `12` in AT-5525's bad-date shape is one line). |
| E5-D3-5 | design-gap | MINOR | **The accepted `blocked_before` deviation and the TC-4583 re-baseline are mis-written.** `e4-deviations.md` accepts "`entry_for` writes `blocked_before` only for a waiting note's filing", but §6 unit 14 still reads unconditional ("the record keeps the filed task's pre-filing `blocked` state as `blocked_before`, after `images`"), and the test doc's Open gaps say `test_TC_4583` "is re-baselined **by this increment** … the record now carries `blocked_before` as its ninth" (`[str,str,str,str,str,str,bool,list,bool]`). In fact it was re-baselined by **incD2** at `c7ecc56`, before this increment's base, for `kind` — nine keys, `at, kind, text, task, title, board, project, new_project, images` — and no store test is in this increment's diff; a plain dump's `entry_for` returns exactly those nine keys (the field is written only when `wait_of(note) is not None`, inbox.py:545-546), and the suite is green (run 2). The doc's "the eight, then `kind`, `appended`, `blocked_before`, `urls`" is also not `DUMPED`'s written order (`urls` and `appended` precede `blocked_before`). | 01-requirements.md:529, 576-578; e4-deviations.md:8-12; 02-test-cases-D3.md:265-271; `git show f993f0f:tests/test_inbox_store.py` 783-793; inbox.py:76-89, 545-546 | Amend §6 unit 14 to the conditional (as accepted); correct the test doc: the re-baseline is incD2's and its ninth key is `kind`, not `blocked_before`; state the final order from `DUMPED`. |
| E5-D3-6 | design-gap | MINOR | **I-D3-1 was not amended for the builders the increment added.** E3-incD3-6 (accepted by the E3 blanket ruling) asked for the cleaned line in I-D3-1 and one pinned key builder; the requirements §8 calls `wait_key`/`wait_since_label` "proposal to the conductor for `interfaces.md`". At HEAD `interfaces.md` still carries only `wait_target`/`wait_of` and does not say `wait_of`'s returned line is the cleaned one — the line the `<wait key>` and the rail both hold. The code is right (inbox.py:221-275); the pinned contract a later increment reads is not, against the batch header's "one detector per idea". | interfaces.md:53-64; 01-requirements.md:589-590; graph-proto-D3.cw.md:44-62 | One paragraph in `interfaces.md`: `wait_of` returns the cleaned line; `wait_key(text) -> str | None` is the one builder (the `_paint` lookup and `write_pad` both call it); `wait_since_label(first_seen, today) -> str`. No code change. |
| E5-D3-7 | design-gap | MINOR | **`examples.json` no longer reproduces.** The requirements say every computed value is read from `examples.json`, "produced by `examples/compute_examples.py` … None is typed by hand". Running the script on this tree writes one extra line into `undo_entry` — `"kind": "dump"`, incD2's `entry_for` — so the file is not the script's output any more. E3's run 1 was identical on the pre-incD2 tree; the file was never regenerated. No test asserts the whole `undo_entry` dict, so the suite stays green: the example is stale evidence, not a broken pin. | run 5; 01-requirements.md:12-20; examples/compute_examples.py:309-314 | Regenerate `examples.json` (one key) and record that the E3 examples predate incD2's `kind`; TC-5813 should assert the record's `kind` with the rest if the example is to be its evidence. |
| E5-D3-8 | design-gap | MINOR | **`wait_seen` is written outside the bounds its own reader enforces.** `Inbox._parse` reads a map of more than 1,000 entries as `{}` (LLR-5524.8), but `write_pad` writes one entry per waiting note with no cap (inbox.py:936-945). A pad of 1,001 waiting notes writes 1,001 entries (55,898 bytes) and the next `Inbox.load` reads 0 — every first-seen date silently resets to today. Second: the key is the title line + the wait line, so a waiting note's text is stored twice; a 4.3 MB waiting pad needs 8,600,116 bytes and every write is refused ("over the 8388608-byte limit"), while the same pad without a wait line writes 4,300,061 bytes. Neither is a security hole (the store is the user's own, the app notifies, the pad stays in memory), but "capped" and "lenient" do not describe what the writer does, and "typed text" of that size cannot be persisted only when it waits. | run 7; inbox.py:68-71, 737-742, 936-945; 01-requirements.md:329-352, 372-377 | Cap the writer at `WAIT_SEEN_MAX` (the first 1,000 keys in the written pad, or the oldest 1,000) and bound the stored key (a hash, or the wait line cut to the rail's width), or state in LLR-5524.2/.8 that the cap is read-side only and the pad's usable size shrinks for waiting notes. |

## What I checked and found sound

- **Plain-text wait state (R-E1-11, R-E1-35/36).** `wait_target`/`wait_of` accept `wait `, `Wait:`,
  `wait:`, two leading spaces, and the first wait line of several; they reject `waiting`, `wait,`,
  `wait\t`, a bare `wait`, and a lower-case-only rule is the NC. A note whose title line is a wait
  line becomes the task's title and is not repeated into the notes (TC-5806 case 3, `filing[2]`);
  `wait ` alone is a wait line with `<who>` empty and the rail reads `⧗ waiting on  · since …`
  (run 4 D; AT-5522).
- **One `<wait key>` builder.** `wait_key` (inbox.py:253-263) is what `_paint` looks up and what
  `write_pad` records; the typed and the written spellings agree for a BEL in the title, in the
  keyword, in the rest, and for a pasted CR (run 8), so the E3-incD3-6 defect (a pasted control
  byte reading `(0 days)` until the next write) is gone.
- **The first-seen store (I-D3-2).** Absent / `7` / `[]` / `"x"` / `{"k": 12}` / `{"k": "nope"}` /
  1,001 entries all read `{}`; 1,000 keeps the note's key; a date after today clamps to today; a
  departed note's entry is dropped from the written pad (run 4 F, TC-5797..5805; mutants M2, M3,
  M12, M13). `mark_notice` returns the base state so the map survives a notice write
  (`inbox.py:1012-1014`), and `_commit`'s fallback carries it (`inbox.py:873-877`).
- **The rail's waiting entry and its `then →` line.** The `⧗` row is the `soon` tone from `⧗` to
  the closing `)` with the cursor marker in `accent`; the `then →` row is the `dim` tone on every
  cell (the destination's own styles are overridden last, `app.py:1504`); no `→` and no `why` line
  on a waiting note; the row is cut to 48 with `…` as its last cell (TC-5791/5792/5793/5795;
  mutant M14 kills the dim assertion, M7 kills the no-destination one).
- **No markup surface.** A `<who>` of `[red]@ev\x07il[/red]` paints literally in both rows
  (`rows.plain` holds the brackets; every span style is a plain hex string, no Rich `Style` object
  — run 4 B). The `⧗`/`then` text is an f-string into `Text.append`, never `Text.from_markup`; the
  store's keys are compared, never rendered.
- **The header.** ` · <W> waiting` is appended directly after the note count, only when W > 0, in
  `soon`, before the unread suffix (run 4 C; TC-5794; mutants M1 and M8 kill it).
- **`alt+w`.** A priority `alt+w` binding (12 bindings, `alt+w` the new one), the `\nwait ` line
  after the note's last non-blank line with the cursor at (row, 5), the `_field` guard, and the two
  refusals (`This note already waits.`, `No note under the cursor.`); `CAPTURE_KEYS` still has its
  nine entries and no `alt+w` (inbox/app reads; TC-5786..5790; mutant M9 kills the trailing space).
  The store write that follows is the pad's own 1.0 s debounce (`on_text_area_changed`,
  `app.py:1891-1898`), not a new write path.
- **Filing blocks.** Both dump paths create the task with `blocked=waits` (`inbox.py:1252, 1295,
  1361`); a plain note stays off (TC-5808); the append sets it and keeps `blocked_before`
  (`inbox.py:1456-1465, 1514-1521`; TC-5807/5815; mutant M15 kills TC-5807/5815/AT-5526), and
  `undo_append` restores the flag and the notes.
- **The undo.** `_unchanged`'s expected `blocked` is exactly the requirement's formula
  (`entry.get("blocked_before") is False and wait_of(entry["text"]) is not None`,
  `inbox.py:1567`); a pre-field record compares with `blocked` off and still undoes (TC-5813;
  mutants M5/M6); an archived task is `gone` on both dump paths (`inbox.py:1749, 1796`, R-E4-2;
  TC-5814[archive], AT-5527; mutant M4), and the notice is exactly `<title> is gone — the note is
  back in the pad.` (`app.py:2357, 2411`).
- **Nothing writes outside the shipped saves.** The increment adds no file write: the first-seen map
  goes through `Inbox._commit`/`write_atomic` inside `inbox.json`; the board writes are the
  shipped `add_task` + the app's save and `save_atomic` on the other board. No new path, no new
  file, no caller of a Setup action (the diff's `app.py` hunks stop at `1954-2032`; the Setup
  actions, `app.py:4528-4877` at HEAD / the requirements' `4296-4645` on the base, are untouched;
  no `w`/`alt+w` is claimed in `taskboard/`, and TC-4447/TC-4410 stay green in run 2).
- **Hostile board content.** No new board read was added. A board `"blocked": "false"` or `1` is
  coerced by `models` to a bool (run 4 H), so `_unchanged` compares against a bool and answers
  `changed` on a mismatch; a hostile record is rejected by `_entry` (R-E3-3) and `undo_dump`
  answers `failed` — never a write. The new `wait_seen` reads are lenient at every level
  (R-E1-14).
- **The tests can fail.** 51/51 of the increment's tests pass (run 1); 343 of the shipped capture/
  store/append tests pass, 1 skipped (run 2); 15 mutants, one per requirement arm, are each killed
  by the test that owns the behaviour (run 3). The LLR table's 79 alternative rows re-derive one
  per threshold alternative (6+5+7+10+4+2 = 34 LLR; 6 HLR, 7 AT, 34 TC, 41 test functions).
- **`<Mon D>`** comes from `views.GRID_MONTHS` (inbox.py:273), the E3-incD3-8 fix; no `strftime`,
  no locale dependence.

## Runs

Run 1 — the increment's 51 tests, at HEAD, `HOME` a throwaway folder:

```
$ export HOME=$(mktemp -d /home/javierg/.hermes/cache/scratch/home.XXXXXX)
$ cd /home/javierg/github/taskboard-wt/d3-review
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest tests/test_capture_wait.py tests/test_capture_wait_app.py -q
...................................................                      [100%]
51 passed in 31.07s
```

Run 2 — the shipped tests the increment reaches (capture view 3, store, append):

```
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest tests/test_capture_view.py \
      tests/test_inbox_store.py tests/test_capture_append.py -q
343 passed, 1 skipped in 275.06s (0:04:35)
```

Run 3 — 15 mutants, on a byte-copy (`cp -a taskboard tests pyproject.toml …` under scratch, never
the worktree), each run with `-k` on the tests the arm owns:

```
mutant                                                         killed by (FAILED)
M1  capture_head: show " · 0 waiting" at W=0                    TC-5794
M2  write_pad: seen[key] = today (overwrite, no first date)      TC-5797
M3  wait_since_label: drop the future clamp                      TC-5812
M4  _undo_open/_undo_other: drop `or task.archived`              TC-5814[archive], AT-5527
M5  _unchanged: blocked = False                                  TC-5813, AT-5527
M6  entry_for: never write blocked_before                        TC-5813, AT-5527
M7  rail_rows: no waiting branch (draw the → row)                TC-5793, AT-5521
M8  _paint: capture_head(..., 0)                                 TC-5794, AT-5521
M9  action_wait: insert "\nwait" (no trailing space, col 4)      TC-5786
M10 _parse: drop the isinstance(value, str) guard                TC-5803[12]   (AT-5525 green)
M11 wait_of: read the last wait line                             TC-5784
M12 write_pad: keep every wait_seen entry (no prune)             TC-5797, TC-5799, AT-5523
M13 _parse: no 1,000-entry cap                                   TC-5804, AT-5525[over-cap]
M14 rail_rows: no dest.stylize(dim)                              TC-5810, AT-5521
M15 _append_open: do not set blocked                             TC-5807, TC-5815, AT-5526
```

The worked example (M10), showing the arm AT-5525 misses:

```
$ ... -k "5803 or AT_5525"
E                   TypeError: fromisoformat: argument must be str
taskboard/inbox.py:743: TypeError
FAILED tests/test_capture_wait.py::test_TC_5803_a_bad_date_reads_today[12] - ...
1 failed, 6 passed, 44 deselected in 2.05s
```

Restored copy, checked against the worktree and re-run:

```
$ diff -r --brief taskboard /home/javierg/github/taskboard-wt/d3-review/taskboard | grep -v __pycache__
(no output)
$ ... pytest tests/test_capture_wait.py tests/test_capture_wait_app.py -q
51 passed in 30.64s
```

Run 4 — the evidence script (read-only, `HOME` throwaway; script at
`/home/javierg/.hermes/cache/scratch/e5d3_evidence.py`):

```
== A. the pad's mixed option list for LLR-5523.6/.7's note (fixture F) ==
  note      : Golden set: 12 questions still have no answer key\nask @username_subject which stores count\nwait @maria
  options   :
    [0] kind='task'    name='Eval harness'  -> '   then → add to: Question bank · Eval harness ▰▰▰'
    [1] kind='project' name='Eval harness'  -> '   then → Eval harness · Client A ▰▰▰'
    [2] kind='task'    name='Pilot rollout' -> '   then → add to: Steering committee · Pilot rollout ▰▰▱'
  then_row.options (examples.json): ['Eval harness', 'Pilot rollout']
  then_row.hit     (examples.json): '   then → Eval harness · Client A ▰▰▰'
  then_row.other   (examples.json): '   then → Pilot rollout · Client A ▰▰▱'
  the row the app draws for the chosen (top) option:
    '   then → add to: Question bank · Eval harness ▰▰▰'

== B. the rail's waiting/then rows are plain Text, never markup ==
  plain repr:
      ' 1 t'
      '   ⧗ waiting on [red]@evil[/red] · since Dec 11…'
      '   then → Eval · Client A ▰▰▰'
      ''
      ''
  span style types: ['str']
  literal '[red]' in the painted text: True
  any Rich Style object: False

== C. header with and without the waiting token ==
  waiting=0: 'CAPTURE  1 note · suggestions read every board'
  waiting=2: 'CAPTURE  2 notes · 2 waiting · suggestions read every board'

== D. the <wait key> collision and the wait line forms ==
  'wait @maria\nmañana'                       wait_of=('wait @maria', '@maria')     key='wait @maria\nwait @maria'
  'wait @maria\nluego'                        wait_of=('wait @maria', '@maria')     key='wait @maria\nwait @maria'
  '  wait @maria'                             wait_of=('wait @maria', '@maria')     key='wait @maria\nwait @maria'
  'wait '                                     wait_of=('wait ', '')                 key='wait\nwait '
  'Pagar\nimg: recibo.png\nwait: pay\x07 now' wait_of=('wait: pay now', 'pay now')  key='Pagar\nwait: pay now'

== E. wait_since_label around the clamp ==
  2026-12-09 -> 'since Dec 9 (2 days)'
  2026-12-11 -> 'since Dec 11 (0 days)'
  2026-12-20 -> 'since Dec 11 (0 days)'

== F. a hostile wait_seen: 1000 vs 1001, wrong types, non-YYYY-MM-DD ==
  1,000 entries: 1000 note key kept: True
  1,001 entries: {}
  wait_seen=7                              -> {}
  wait_seen=[]                             -> {}
  wait_seen='x'                            -> {}
  wait_seen={'Confirmar el presupuesto\nwait @maria': 12} -> {}
  wait_seen={'Confirmar el presupuesto\nwait @maria': 'nope'} -> {}
  value='2026-11-28'         -> {'Confirmar el presupuesto\nwait @maria': '2026-11-28'}
  value='20261128'           -> {'Confirmar el presupuesto\nwait @maria': '20261128'}
  value='2026-W48-6'         -> {'Confirmar el presupuesto\nwait @maria': '2026-W48-6'}
  value='2026-12-11T09:00'   -> {}

== G. the pad's typed wait line with a hostile <who> reaches the rail as text ==
  'wait <b>@x</b>'             -> wait_of ('wait <b>@x</b>', '@x')
  'wait \x1b[31m@x'            -> wait_of ('wait [31m@x', '@x')
  'wait @x\nAAAAAAAAAA'        -> wait_of ('wait @x', '@x')

== H. a hostile board 'blocked' value (hand-edited board.json) ==
  Board.load: a1.blocked = True  a2.blocked = True      # "false" and 1 both read truthily, no raise
```

(`date.fromisoformat` on this interpreter: `3.14.10`; `'20261211' -> 2026-12-11`,
`'2026-W50-5' -> 2026-12-11`, `'2026-12-11T09:00' -> ValueError`.)

Run 5 — the examples recompute, on a byte-copy (the worktree's tracked file was not rewritten):

```
$ cd .../e5d3-mut/.dev-flow/2026-12-11-batch-02/incD3
$ /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py
wrote .../examples/examples.json
$ diff /tmp/examples.committed.json examples/examples.json
194a195
>   "kind": "dump",
```

Run 6 — AT-5524's notes and what the run does (fixture F's own suggestions; the AT path):

```
0 'Confirmar el presupuesto\nwait @maria' -> options: ['+ new project']
1 'Revisar el contrato\nwait: the quote\nask ' -> options: ['+ new project']
2 'wait @maria\nmañana' -> options: ['+ new project']
dump with new_name='Proyecto 0': projects 2 -> 3 | blocked: True
```

Run 7 — the `wait_seen` writer against its reader (E5-D3-8):

```
write_pad wrote: True | wait_seen entries on disk: 1001 | bytes: 55898
the next Inbox.load reads: 0 entries
STORE_MAX_BYTES = 8388608
write_pad(4.3 MB waiting pad) raised OSError: inbox.json would hold 8600116 bytes, over the 8388608-byte limit, so it was not written
write_pad(same size, no wait line): True bytes on disk: 4300061
```

Run 8 — the key is stable from the pad to the store under control characters:

```
'Pa\x07gar\nwait @maria'        -> 'Pagar\nwait @maria'      | stable
'Pagar\nwa\x07it @maria'        -> 'Pagar\nwait @maria'      | stable
'Pagar\nwait: pay\x07 now'      -> 'Pagar\nwait: pay now'    | stable
'Pagar\r\nwait @maria'          -> 'Pagar\nwait @maria'      | stable
pad strip_controls identity: True
```

Run 9 — the bindings and the key row (read at HEAD):

```
CAPTURE_KEYS entries: 9 [('alt+d','dump'), ('alt+o','other'), ('alt+n','new project'), ('alt+a','review'),
                        ('alt+i','image'), ('alt+u','undo'), ('ctrl+v','paste'), ('ctrl+c','copy'), ('esc','close')]
alt+w in CAPTURE_KEYS: False
pad bindings: 12 ['escape','ctrl+v','ctrl+c','alt+d','alt+o','alt+n','tab','alt+a','alt+i','alt+u','alt+l','alt+w']
```

## checks not run, and why

- **The full suite** (the commit message's 4,802 tests). I ran the two increment files (51) and the
  three shipped capture/store/append files (343 passed, 1 skipped); the rest of the suite does not
  reach `wait_of`/`wait_key`/`wait_seen` except through those files. A second full pass at
  `f4c0bfe` (the incD3 integration commit) was not run either: this worktree is at HEAD, which
  carries incD2's E5 fix on top, and the task fixes the review point at HEAD.
- **incD2's E5 fix as a whole** (`R-E5-2..4`: `sources`, `_links_ok`, `save_atomic`,
  `_drop_appended`'s paths, and `tests/test_capture_append.py`'s new cases). It is in the task's
  diff but is ruled in `incD2/e5-review.md`; I checked only what incD3 relies on (the append's
  `blocked` flag and its undo, LLR-5525.2/.4) and ran its tests in runs 2 and 3.
- **Windows (R-E1-2).** Nothing to run here. `alt+w` is a plain Textual key and the ATs post
  `Key("alt+w", "w")`, but no Windows terminal was exercised — the batch-end checklist owns it.
- **A hand-driven TUI.** All UI evidence is the Textual pilot under pytest; no real terminal was
  driven, so no cross-terminal key delivery, no real window size other than 118×30/80×24, and no
  screen-reader/IME path was checked.
- **The clipboard.** Nothing in incD3 reads or writes it (the notes say so); no clipboard check was
  made.
- **The incD4 consumers** of I-D3-1 (`head_counts`, the header's waiting count, the amber line).
  They have no code and no tests; E5-D3-6 is the interface gap they will land on.
- **A real hostile store/board file** other than the synthetic shapes above (a 7.9 MB store, a
  symlinked `inbox.json`, a junction): the store's own guards are shipped and unchanged; I did not
  re-run them.
- **`examples/compute_examples.py` in the worktree.** It rewrites a tracked file, so it was run on
  the byte-copy and diffed there (run 5).
