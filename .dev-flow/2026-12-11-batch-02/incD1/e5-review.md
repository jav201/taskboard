# E5 review — incD1, images and URLs (batch 2026-12-11-batch-02)

Code + security lens, one pass, at the increment's GREEN commit `08d46a8` (working tree
clean, branch `e5-incD1-review`). No file under `taskboard/` or `tests/` was changed; nothing
was staged or committed. The change read is `git diff 4ebeea3 HEAD -- taskboard/ tests/`
(diffstat: `app.py` 16 lines, `inbox.py` 124, `models.py` 80, two new test files, and
`test_capture_view.py`'s `TC-4531` re-baselined). I read the two rulings files, `interfaces.md`, `01-requirements.md`,
`02-test-cases-D1.md`, `e4-deviations.md`, the three G1/G2/G3 graphs and the tests; every Python
run below was done with `HOME` moved to a temp folder (and the examples recomputed with the
project interpreter), never against the real home.

The increment is largely sound. The reader/writer orders, the empty-answer and missing-tool
fall-through, the 2,000-character and 50-URL caps, the distinct/linear URL rule, the rail count,
the filing's links, the URL-only-line removal and the hostile *clipboard*/*typed* text all behave
as `interfaces.md` and the requirements say (runs R4, R6). The Win32 functions are byte for byte
the base's (sha256 in R9). The one MAJOR is a **hostile/corrupt `inbox.json`** entry whose optional
`urls` list holds an unhashable element: it loads clean and then makes `alt+u` raise. Five MINORs
are test/mark or requirement-wording issues, one of which (pre-incD1 eight-key undo) contradicts a
sentence of R-E3-3.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-D1-1 | impl | MAJOR | `Inbox._entry` accepts the optional `urls` when the container is a list but never checks its elements, so a hostile/corrupt record can carry `urls: [{"x": 2}]`. Such a record loads clean (`load_report == {}`), `last_dump` returns it, and `undo_dump` reaches `_task_fields`, whose `written_urls = set(written)` raises `TypeError: unhashable type: 'dict'`. `CaptureView.action_undo` calls `undo_dump` **outside any try** (`app.py:2155`), so `alt+u` raises through the handler (reproduced both at layer 0 and at the view — run R1). The docstring's claim "a wrong-typed one drops the record … (R-E3-3)" is therefore false for element types. | `taskboard/inbox.py:500-505` (`_entry`), `:311` (`set(written)`), `:1091-1094` (`undo_dump`); `taskboard/app.py:2155` (`action_undo`, no try); `00-e3-rulings.md:25-34` (R-E3-3); run R1 | Require `type(item["urls"]) is list and all(isinstance(u, str) for u in item["urls"])` in `Inbox._entry` (a non-str element drops the record, as R-E3-3 words it), and/or make `undo_dump`/`_unchanged` filter `entry["urls"]` to `str` before `set()`/`Task(...)`. Add one hostile-record TC (`urls: [{"x": 2}]` → the undo fails with the shipped "not a valid dump record", no exception) and keep every shipped/AT undo green. |
| E5-D1-2 | design-gap | MINOR | R-E3-3 says "Shipped eight-key records still load and undo." A record written by the **pre-incD1** code for a note that carried a URL does not: the old task has `urls == []` and keeps the URL-only line, while `_unchanged`/`undo_dump` recompute `note_urls(text)[:50]` (non-empty) and drop the URL-only line, so the record is judged "changed" and the undo refuses. Reproduced with a constructed base task + eight-key record (run R5): `state='changed'`, while an incD1 task with the same record (recomputed) is `undone`. No crash and no data loss, but the compatibility sentence is false for the one class it names. | `taskboard/inbox.py:1063-1076` (`_unchanged`), `:1091-1094` (`undo_dump`); `01-requirements.md:395-403` (LLR-5506.3); `00-e3-rulings.md:25-34`; run R5 | Say what is true: a missing `urls` key means "the filing wrote no URL", so a keyless record should be checked against the **shipped** semantics (`urls=[]`, URL-only lines kept) — the incD1 no-URL case recomputes to `[]` anyway. That makes a pre-incD1 record undo. TC-5727/2's artificial "new task, key popped, recompute" stage would then be dropped or restated. Update LLR-5506.3 and G2's `_unchanged`/`undo_dump` wording with the ruling. |
| E5-D1-3 | impl | MINOR | LLR-5504.2 is marked `full`, but its `[` / `]` clause is not exercised. The example named "bracket" is `(https://vendor.example.com/q1)`, which `valid_url` rejects for its leading `(` (it does not start `http`), not for a bracket. Removing the `[`/`]` check from `valid_url` leaves TC-5720 and TC-5729 **passing** (run R7); the shipped code does reject real `[`/`]` tokens, so this is a test/mark gap, not a product defect. | `tests/test_capture_links.py:579-600` (TC-5720), `:784-798` (TC-5729); `examples/examples.json` `bracket_token`; `02-test-cases-D1.md:122-125`; `01-requirements.md:335-342`; run R7 | Add real bracket alternatives (e.g. `https://vendor.example.com/q1[` and `…/q1]`) to TC-5720 and to the examples, or reword LLR-5504.2's example and threshold to the start rule. Keep `full` only once the bracket tokens are asserted. |
| E5-D1-4 | impl | MINOR | LLR-5503.3 is marked `full`, but TC-5716 never asserts the "one `img: <name>` line per copied file" the requirement names — it asserts `attach_images(...).names` and the copied files, not the lines. The product is correct: driving `alt+i` with a two-file answer yields `img: a.png`, `img: b.png` in list order (run R8), so this is a test gap (a list answer that inserted only the first line would pass TC-5716). | `tests/test_capture_links.py:497-510` (TC-5716); `01-requirements.md:307-312` (LLR-5503.3); `02-test-cases-D1.md:112-114`; `taskboard/app.py:2133` (the join); run R8 | Extend TC-5716 (or AT-5504) to drive the key with a list answer and assert both `img:` lines, then keep `full`. |
| E5-D1-5 | impl | MINOR | `entry_for`'s optional `urls` key (slice unit 13) is untested: TC-5727 and AT-5502 still pass when `entry_for` never writes it, because the undo recomputes the same links from `text` for a new task (run R8: `E5_MUT=entry_for_no_urls` → 2 passed). A regression that stopped writing the key would go undetected, and the requirement's "the record's optional `urls` key" path is indistinguishable from the recompute path in the tests. | `taskboard/inbox.py:406-423` (`entry_for`), `:1063-1076`, `:1091-1094`; `tests/test_capture_links.py:725-757` (TC-5727); `tests/test_capture_links_app.py:152-185` (AT-5502); run R8 | In TC-5727 assert the entry `entry_for` returns has `urls == EX["s1_urls"]` before `entry.pop("urls", None)`; do the same on the AT's stored record. Keep LLR-5506.3/2. |
| E5-D1-6 | impl | MINOR | R-E3-3 says `test_TC_4583` "and the like" are re-baselined to "the eight keys, plus the optional ones when present", but TC-4583 was left unchanged. It passes only because its note `NOTE_A` carries no URL (so `entry_for` writes eight keys); it now pins the eight-key shape for URL-free notes only, and no shipped test pins a URL-bearing nine-key entry. Harmless today, but a named ruling item was not applied. | `tests/test_inbox_store.py:58` (`NOTE_A`), `:773-793` (TC-4583); `00-e3-rulings.md:25-34` (R-E3-3); `tests/test_capture_view.py:1516-1529` (the one test actually re-baselined) | Either re-baseline TC-4583 to allow the optional key (add a URL-bearing case asserting the ninth key after the eight), or narrow R-E3-3's wording to "the test that pins the URL-free entry stays eight-key; a URL entry adds `urls`". |

## Runs

Run 0 — the increment's own tests (HOME moved to a temp folder first):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
      tests/test_capture_links.py tests/test_capture_links_app.py -q
.....................................                                    [100%]
37 passed in 25.84s
```

Run 1 — the examples recomputed against the committed file (no drift):

```
$ cd .dev-flow/2026-12-11-batch-02/incD1
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py > /tmp/recomputed.json
rc=0
only in recomputed: []
only in examples.json: []
keys differing: []
```

Run 2 — the shipped files the increment touches:

```
$ HOME=$(mktemp -d) … -m pytest tests/test_capture_view.py tests/test_inbox_store.py tests/test_suggest.py -q
336 passed, 1 skipped in 253.64s (0:04:13)          # includes the re-baselined test_TC_4531
$ HOME=$(mktemp -d) … -m pytest tests/test_app.py tests/test_hotfix_2026_11_05.py -q
180 passed, 3 skipped in 52.43s
```

Run 3 — **the tests can fail** (read-only in-memory mutations, no file changed; each mutation
replaces the shipped behaviour with a plausible regression and the named TC goes RED):

```
E5_MUT=cap50           TC-5724 (note_urls capped at 50)      -> 1 failed
E5_MUT=keep_url_lines  TC-5728 (URL-only lines never leave)  -> 1 failed
E5_MUT=wayland_presence TC-5704 (presence, not truthiness)   -> 1 failed
```

Run 4 — hostile *clipboard* / *typed* text and hostile *board* file (R4a), and a hostile note filed
for real (R4b). Nothing written outside the board's own directory:

```
== hostile URLs ==
OSC8-suffix "https://evil.example\x1b]8;;"     -> []
BEL inside, control inside                     -> ['https://ctl.example/ab']
2000-char token                                -> 1 link;  2001-char token -> []
bracket "(https://…)"                          -> []        duplicate -> once
== clipboard ==
empty-after-clean falls through                -> 'x11 text'
control-only on every reader                   -> None
binary invalid-utf8 ("\xff\xfehi\x00")         -> '��hi'  (controls gone; U+FFFD kept as decode-replace says)
100,001 chars                                  -> 100000
timeout then xsel                              -> 'xsel'
subprocess.run raising RuntimeError            -> None (never raises)
== hostile board.json + a hostile note ==
loaded tasks: [('tx', 0), ('ty', 3), ('tz', 5000)]   load_report: {… 'file_unreadable': False …}
note_urls: ['https://dup.example/x', 'https://ctl.example/ab']   # OSC-8 line, 2001-char token, img line ignored
dump ok: True; task urls have no control byte
files written: ['C/history.jsonl'];   outside board dir: []
```

Run 5 — R-E3-3's "shipped eight-key records still … undo" (constructed base task vs incD1 task):

```
PRE-incD1 task (urls=[], URL line kept), 8-key record (no key): state='changed'
incD1 task (urls filled, URL line gone), 8-key record (no key) -> recompute: state='undone'
incD1 task, record WITH urls key: state='undone'
```

Run 6 (R1) — the hostile-store crash, at layer 0 and through the view:

```
load_report: {}
dumped entries kept: 1
last_dump returned entry: True urls= [{'x': 2}]
undo_dump RAISED: TypeError - cannot use 'dict' as a set element (unhashable type: 'dict')

view is CaptureView: True
action_undo RAISED: TypeError - cannot use 'dict' as a set element (unhashable type: 'dict')
```

Run 7 (R7/R3) — the `[`/`]` clause exists but no test covers it:

```
valid_url('(https://vendor.example.com/q1)') = None      # the 'bracket' example: rejected by startswith
valid_url('https://vendor.example.com/q1[')  = None       # the real rule
valid_url('https://vendor.example.com/q1]')  = None
valid_url('https://vendor.example.com/a[b]c') = None
E5_MUT=lax_brackets  TC-5720 TC-5729 -> 2 passed          # removing the [ ] check fails nothing
```

Run 8 — the image list path works; `entry_for`'s key is not asserted:

```
pad lines: ['Image note', 'img: a.png', 'img: b.png']
files: ['a.png', 'b.png']        sources still there: True True
E5_MUT=entry_for_no_urls  TC-5727 AT-5502 -> 2 passed     # never writing the key fails nothing
```

Run 9 (R9) — the Win32 paths are byte for byte the base's (sha256 of the function bodies, base
`4ebeea3` vs HEAD; the win32 arms at `models.py:696-697` / `:740-741` are unchanged context):

```
_win_clipboard_text base=6ba79c93f2d2fb05d055bb9e0a6010a9134eeefe6b403b29dd24877058ba0c14 head=<same>
_win_clipboard_set  base=b7ed3e07765524b5e4010b686e8a23938c13d07c19d36ac8f73e6cd9db284aec head=<same>
```

## `full`/`partial` re-check

- **HLR rows (9):** all `partial`, correctly — each AT drives one part of its HLR. Re-read each
  AT body against its HLR: AT-5501 drives only the Wayland reader (not Win32/macOS), AT-5503
  Wayland + xsel (not the refusal), AT-5504 image + `None` (not the file list), AT-5505 refusal +
  cap (not the order), AT-5502 not the 50 cap and not the URL-only title. This matches
  E3-incD1-6's re-mark.
- **LLR rows (81):** `full` throughout. Every threshold's N/N alternatives are present in its TC
  (spot-checked all 32 LLRs; e.g. LLR-5501.3/1../4 in TC-5703, LLR-5505.1/1../4 in TC-5722,
  LLR-5507.3/1../3 in TC-5730). Two rows are over-stated: **LLR-5504.2** (the `[`/`]` clause is
  not exercised — E5-D1-3) and **LLR-5503.3** (the `img:` lines are not asserted — E5-D1-4).
  **LLR-5506.3** is satisfied as worded, but its `entry_for` key path is indistinguishable from
  the recompute path in the tests (E5-D1-5).
- **AT rows (5):** `full`, correct — each drives the example ids it lists.
- **RED-on-base inventory:** matches the committed transcript — 15 layer-0 TCs + AT-5501/2/3 = 18
  failed, 2 skipped (TC-5719/5732, the new seams), 17 base-PASS pins.

## checks not run, and why

- **The full suite** (4,712 tests) was not re-run here; it took 22m58s at this commit. The five
  affected files re-ran clean above, and the committed `evidence/full-suite-integrated.txt` ends
  `5 failed, 4712 passed, 39 skipped`. The five failures (`test_marks_manager` ×2,
  `test_precommit_gate`, `test_present_milestone_row_at`) are outside the changed files and called
  pre-existing by the commit; I did not establish their base status myself.
- **A real Win32 clipboard read/write:** this host is Linux; R-E1-2 defers the real check to the
  owner's Windows checklist. I verified only that `_win_clipboard_text`/`_win_clipboard_set` and
  the win32 arms are byte for byte the base's (R9), and the seam is faked in the tests.
- **A real `wl-paste`/`wl-copy`/`xclip`/`pbpaste` run:** it would read or write the operator's
  clipboard, which the test design forbids. The fakes cover the order and fall-through; the E3
  review's open concern (a writer that forks a serving child and holds stdout until the 2 s
  timeout, possibly falling through to a second writer) is still not settled by a run. At worst a
  slow `ctrl+c`, not a correctness break.
- **A genuine on-disk pre-incD1 `inbox.json`:** R5's "shipped record" is a constructed base task
  and eight-key entry (the real `Inbox._load`/`last_dump`/`undo_dump` path), not a store written
  by the old binary; the difference is only the record's provenance, which the code does not
  inspect.
- **Hostile board `urls` on a display path:** the board load was exercised (R4b), but incD1 adds
  no new read of a board task's `urls` to a display path (the capture rail reads only the pad's
  notes), so there was nothing new to run there.
- **The mouse, and any re-layout:** out of the increment (R-E1-1; batch 5).

## verdict: 0 BLOCKER, 1 MAJOR, 5 MINOR
