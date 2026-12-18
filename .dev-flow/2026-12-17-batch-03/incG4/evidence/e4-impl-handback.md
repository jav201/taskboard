# E4 implementer hand-back — incG4 (batch 2026-12-17-batch-03)

Worktree `/home/javierg/github/taskboard-wt/g4-impl`, base `597412a`. Files changed: `taskboard/app.py`,
`taskboard/views.py`, `taskboard/report_deck.py` (the three files the brief owns). No test written, no git
state changed, no other worktree, `~/.taskboard` or clipboard touched; every python run had `HOME=$(mktemp -d)`.

## BLOCKER for the conductor — slice unit 10 (`keymap.PRESENT_KEYS`) is NOT implemented

The requirements (§7 unit 10, Q11, LLR-5734.3/.5, LLR-5739.1/.2) put the `e`/`E` row in `keymap.py`, but the
brief's file list is `app.py`, `views.py`, `report_deck.py` only, so `keymap.py` was not touched.
`PresentScreen.action_entries` exists and `PresentScreen.BINDINGS = present_bindings()` is generated from
the seat, so the one-row patch below makes the keys live with no other change (insert after the `u` row):

```python
    PresentKey((("u", "hidden_picker"),), "u", "list what is hidden", "CURATE"),
    PresentKey((("e", "entries"), ("E", "entries")), "e E", "show / hide the entries", "CURATE"),
```

Until it lands: pressing `e`/`E` in `R` does nothing (pilot row "[shipped seat] `e` without the
PRESENT_KEYS row" below), and the `?` window lacks the row. The pilot's "[keys simulated]" rows install
exactly this row IN MEMORY (`keymap.PRESENT_KEYS`, `modals.PRESENT_KEYS`, `PresentScreen._merged_bindings`)
and show the real key path then holds (16/16).

## Deviations from the graph (and choices the requirements left open)

1. **keymap.py** — see the blocker above (graph node `keymap.PRESENT_KEYS` not built).
2. **E3-G4-9 addendum, the view 3 small-height rule — chosen: the block elides its own rows first.**
   `_all_layout` reserves the block's rows (`entries_rows`); when even the folded projects leave less room,
   `present_entries_block(..., max_lines=<room left>)` draws the rule + as many rows as fit + `  … +<K> more
   entries` within that room, and no block at all below 2 rows; the `+N more rows not shown` row therefore
   never covers a block line. Evidence (Fixture P): 80×10 full 5-line block; 118×8 rule + 1 row + `… +3 more
   entries`; 80×7 rule + `… +4 more entries`; 118×6 and 118×5 no block (see extra.py output). **LLR-5735.2
   and the graph still need this rule written in** (requirements/graph are not my files).
3. **Additive keyword parameters** (positional signatures of the graph kept):
   `present_entry_glyph/tail/row(..., *, ctx=None)` — the per-project (open roadblocks by id, stage names
   by id) read once per project, so a 1,000-entry log is not one `open_roadblocks` pass per row (O(n³) hang
   risk, LLR-5738.5); `present_entries_block(..., *, max_lines=None)` for deviation 2.
4. **`notify` call shape**: the graph writes `notify(title, message, …)`; Textual's API is
   `notify(message, *, title=…)`, used as such (`severity="warning", timeout=60, markup=False`).
5. **Styles not named by the graph**: the LOG rule is painted in the `frame` tone and the elision line in
   `dim` (the shipped separator's and overflow row's tones); entry rows are unstyled except the
   `NO FOLLOW-UP · <N>d` token, `[b reverse <over>]` as in the prototype (`v_a_log.py:238`). Plain text is
   exactly the examples'.
6. **One flatten rule**: `views._entry_flat` (strip_controls + whitespace runs to one space) is reused by
   `app.followup_notice_lines`; no second copy.
7. **`d["entries"]`**: attached only while shown, as `{"<board key>:<project id>": [rows]}` holding only
   projects with rows (`{}` when none); absent while hidden. `report_deck.render` reads `d.get("entries", {})`
   (the graph's map). Finding: requirements §7 unit 18 says `d.get("entries", [])` (a list) — inconsistent
   with the graph's dict; the graph was followed.

## Findings (not deviations)

- `followup_notice_lines` lists silent roadblocks of every project of an active board, archived projects
  included — the requirements give no archive rule ("each board's projects in board order"); flag if the
  owner wants archived projects left out.
- The shipped I-G2-1 `open_roadblocks` takes `next` from the latest follow-up that carries one (E3-G2-10);
  the examples' mirror reads the roadblock's own `next`. Fixture G's follow-ups carry no `next`, so every
  example agrees; a fixture with a follow-up `next` would make the mirror and the product differ.
- `Entry.text` is capped at 200 characters by the I-G2-1 reader (`ENTRY_FIELD_MAX`), so the 100,000-char
  hostile text reaches the views as 200 `Z`s, then is clipped to the row width (TC-6452 holds).

## Examples run

All harness scripts are in `evidence/e4-impl-harness/` (`fx.py` execs the fixture block of
`examples/compute_examples.py` — nothing retyped; the script itself is never run, so `examples.json` is
untouched). Each prints `taskboard.__file__` first. In the commands below
`PY=/home/javierg/github/taskboard/.venv/bin/python` and
`H=/home/javierg/github/taskboard-wt/g4-impl/.dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness`.

### 1. Pure readers and formatters — 104/104 held

```
$ cd /home/javierg/github/taskboard-wt/g4-impl && HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .dev-flow/2026-12-17-batch-03/incG4/evidence/e4-impl-harness/pure.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
HELD notice_lanes order/states (TC-6427)
HELD notice_lanes open board is the app's object
HELD notice.196 title (AT-5732)
HELD notice.196 lines (AT-5732/LLR-5733.5)
HELD notice.196 count
HELD notice.196 every line <= content width 58
HELD notice.194 title (AT-5732)
HELD notice.194 lines (AT-5732/LLR-5733.5)
HELD notice.194 count
HELD notice.194 every line <= content width 58
HELD notice.118 title (AT-5732)
HELD notice.118 lines (AT-5732/LLR-5733.5)
HELD notice.118 count
HELD notice.118 every line <= content width 57
HELD notice.80 title (AT-5732)
HELD notice.80 lines (AT-5732/LLR-5733.5)
HELD notice.80 count
HELD notice.80 every line <= content width 38
HELD Fixture G files byte+mtime identical, no file created (LLR-5733.1)
HELD no Legal file created
HELD notice.one title (LLR-5732.1)
HELD notice.one lines
HELD notice.many title
HELD notice.many lines (LLR-5733.4)
HELD notice.many elision
HELD notice.long.196 lines (LLR-5733.5/5738.4)
HELD notice.long.194 lines (LLR-5733.5/5738.4)
HELD notice.long.118 lines (LLR-5733.5/5738.4)
HELD notice.long.80 lines (LLR-5733.5/5738.4)
HELD notice.only_bad count 0 (TC-6464)
HELD notice control text flattened, one line, no control byte (LLR-5738.3)
HELD read_board_quiet states
HELD deep40 projects/entries kept
HELD locked folder -> file unreadable, exists() says False (TC-6465)
HELD no file created by the quiet read (new_files [])
HELD entries.views.196.block (LLR-5735.1/.6)
HELD render_present gantt 196x30 block under the ─ separator
HELD render_present gantt 196x30 every line 196 cells
HELD render_present split 196x30 block under the ─ separator
HELD render_present split 196x30 every line 196 cells
HELD entries.views.194.block (LLR-5735.1/.6)
HELD render_present gantt 194x30 block under the ─ separator
HELD render_present gantt 194x30 every line 194 cells
HELD render_present split 194x30 block under the ─ separator
HELD render_present split 194x30 every line 194 cells
HELD entries.views.118.block (LLR-5735.1/.6)
HELD render_present gantt 118x30 block under the ─ separator
HELD render_present gantt 118x30 every line 118 cells
HELD render_present split 118x30 block under the ─ separator
HELD render_present split 118x30 every line 118 cells
HELD entries.views.80.block (LLR-5735.1/.6)
HELD render_present gantt 80x30 block under the ─ separator
HELD render_present gantt 80x30 every line 80 cells
HELD render_present split 80x30 block under the ─ separator
HELD render_present split 80x30 every line 80 cells
HELD entries.rule at 118
HELD entries.portal_rows order/glyphs/tails (LLR-5735.3/.4)
HELD 118: uncut token in one reverse `over` span (LLR-5735.3)
HELD 80: row equals entries.views.80.block[5] and has no reverse span
HELD tails.next_date
HELD tails.next_none (TC-6463)
HELD tails.next_bad, nothing raised (TC-6463)
HELD Soporte o-e2 owner none -> sin responsable tail
HELD view3.196 timeline_w (LLR-5735.2)
HELD view3.196 block (LLR-5735.2/.4)
HELD view3.196 no overflow row, every frame line 196 cells
HELD view3.194 timeline_w (LLR-5735.2)
HELD view3.194 block (LLR-5735.2/.4)
HELD view3.194 no overflow row, every frame line 194 cells
HELD view3.118 timeline_w (LLR-5735.2)
HELD view3.118 block (LLR-5735.2/.4)
HELD view3.118 no overflow row, every frame line 118 cells
HELD view3.80 timeline_w (LLR-5735.2)
HELD view3.80 block (LLR-5735.2/.4)
HELD view3.80 no overflow row, every frame line 80 cells
HELD view3 App móvil hidden -> its rows absent
HELD deck.rows (LLR-5737.1)
HELD deck.section
HELD deck.empty_section
HELD deck.small_rows
HELD markup.row_painted_118 (literal, padded) (LLR-5738.2)
HELD markup: no click/action meta in the painted Text
HELD markup.deck_row_plain
HELD markup.deck_item (LLR-5738.1)
HELD markup.backslash.row_plain
HELD markup.backslash literal_exact_count (TC-6462)
HELD control.row_plain (LLR-5738.3)
HELD wide.196 row/cells (LLR-5735.5/5738.4)
HELD wide.194 row/cells (LLR-5735.5/5738.4)
HELD wide.118 row/cells (LLR-5735.5/5738.4)
HELD wide.80 row/cells (LLR-5735.5/5738.4)
HELD hints.gantt.196.plain (LLR-5734.4)
HELD hints.gantt.194.plain (LLR-5734.4)
HELD hints.gantt.118.plain (LLR-5734.4)
HELD hints.gantt.80.plain (LLR-5734.4)
HELD hints.split.196.plain (LLR-5734.4)
HELD hints.split.194.plain (LLR-5734.4)
HELD hints.split.118.plain (LLR-5734.4)
HELD hints.split.80.plain (LLR-5734.4)
HELD hints.all.196.plain (LLR-5734.4)
HELD hints.all.194.plain (LLR-5734.4)
HELD hints.all.118.plain (LLR-5734.4)
HELD hints.all.80.plain (LLR-5734.4)
HELD hint at 30 columns: esc leave

SUMMARY: 104/104 held
```

### 2. Hidden / no-entry frames against the shipped HEAD frames — 72/72 + 72/72 held

`git archive HEAD taskboard` (read-only) extracted to `/tmp/g4impl/base`; `frames.py` dumps
`render_present` (gantt, split; scroll 0/1) and `render_present_all` for Fixture G and P at 196×62, 118×30,
80×24, 118×8 with cursors None / task / second task, as (plain, spans, stops, cursor).

```
$ mkdir -p /tmp/g4impl/base && git archive HEAD taskboard | tar -x -C /tmp/g4impl/base
$ cd /tmp && HOME=$(mktemp -d) $PY -I $H/frames.py /tmp/g4impl/base base /tmp/g4impl/base.pkl
$ cd /tmp && HOME=$(mktemp -d) $PY -I $H/frames.py /home/javierg/github/taskboard-wt/g4-impl hidden /tmp/g4impl/hidden.pkl
$ $PY -I -c "<compare the two pickles>"
taskboard.__file__ = /tmp/g4impl/base/taskboard/__init__.py
72 frames
taskboard.__file__ = /home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
72 frames
HELD LLR-5736.1 entries hidden: 72 frames (views 1/2/3, 4 sizes, 3 cursors, scroll 0/1) byte-identical (plain+spans+stops+cursor) to HEAD; differing=[]
$ (same with modes noent-base / noent-shown: the boards with their entries removed, entries shown)
taskboard.__file__ = /tmp/g4impl/base/taskboard/__init__.py
72 frames
taskboard.__file__ = /home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
72 frames
HELD LLR-5736.1 no entries in scope, entries SHOWN: 72 frames byte-identical to HEAD; differing=[]
```

### 3. Small heights (E3-G4-9), TC-1904 re-baseline, hostile entries (TC-6452), the H deck path — 19/19 held

```
$ cd /home/javierg/github/taskboard-wt/g4-impl && HOME=$(mktemp -d) $PY $H/extra.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
--- view 3 Fixture P 80x10 timeline (w=80) ---
   |◆ PRESENT · 2 projects  all                           4 open · nothing past due
   |   today Thu Dec 17  December  17                            ┃Jan
   |  project: no dates      14    ╎       21            28
   |⟦ ■ Portal Acme   2  ····┆·····╎·······┆·············┆············      no dates
   |▸ ■ App móvil     2  ····┆·····╎·······┆·············┆············      no dates
   |── LOG · the entries on the same days ──────────────────────────────────────────
   |  Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento · Portal Acme
   |  Dec 9  ▲ El proveedor no entrega la API de pagos · Integración · Portal Acme …
   |  Dec 3  ● Se eligió Flutter para las dos tiendas · MVP · App móvil
   |  Dec 10  ✓ Apple aprobó la cuenta · MVP · App móvil
HELD 80x10: no `+N more rows not shown` row covers the block; every line 80 cells
--- view 3 Fixture P 118x8 timeline (w=93) ---
   |◆ PRESENT · 2 projects  all                                        4 open · nothing past due
   |   today Thu Dec 17  December  17                            ┃January 2027
   |  project: no dates      14    ╎       21            28            4
   |⟦ ■ Portal Acme   2  ····┆·····╎·······┆·············┆·············┆···········      no dates
   |▸ ■ App móvil     2  ····┆·····╎·······┆·············┆·············┆···········      no dates
   |── LOG · the entries on the same days ───────────────────────────────────────────────────────
   |  Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento · Portal Acme
   |  … +3 more entries
HELD 118x8: no `+N more rows not shown` row covers the block; every line 93 cells
--- view 3 Fixture P 80x7 timeline (w=80) ---
   |◆ PRESENT · 2 projects  all                           4 open · nothing past due
   |   today Thu Dec 17  December  17                            ┃Jan
   |  project: no dates      14    ╎       21            28
   |⟦ ■ Portal Acme   2  ····┆·····╎·······┆·············┆············      no dates
   |▸ ■ App móvil     2  ····┆·····╎·······┆·············┆············      no dates
   |── LOG · the entries on the same days ──────────────────────────────────────────
   |  … +4 more entries
HELD 80x7: no `+N more rows not shown` row covers the block; every line 80 cells
--- view 3 Fixture P 118x6 timeline (w=93) ---
   |◆ PRESENT · 2 projects  all                                        4 open · nothing past due
   |   today Thu Dec 17  December  17                            ┃January 2027
   |  project: no dates      14    ╎       21            28            4
   |⟦ ■ Portal Acme   2  ····┆·····╎·······┆·············┆·············┆···········      no dates
   |▸ ■ App móvil     2  ····┆·····╎·······┆·············┆·············┆···········      no dates
   |
HELD 118x6: no `+N more rows not shown` row covers the block; every line 93 cells
--- view 3 Fixture P 118x5 timeline (w=93) ---
   |◆ PRESENT · 2 projects  all                                        4 open · nothing past due
   |   today Thu Dec 17  December  17                            ┃January 2027
   |  project: no dates      14    ╎       21            28            4
   |⟦ ■ Portal Acme   2  ····┆·····╎·······┆·············┆·············┆···········      no dates
   |▸ ■ App móvil     2  ····┆·····╎·······┆·············┆·············┆···········      no dates
HELD 118x5: no `+N more rows not shown` row covers the block; every line 93 cells
HELD hints.narrow_rebaseline.thresholds from the implemented _keys_hint (TC-1904 re-baseline)
   notice: 2 roadblocks without follow-up | ['«Valid silent roadblock» · @maria · 2d · Hdeep', '«ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ…', 'Calidad: file unreadable', '3 opens the gantt · # every board shows them all']
HELD TC-6452 notice over hostile entries: no raise, the valid silent roadblocks listed
HELD TC-6452 render_present gantt h7: no raise, every line 118
HELD TC-6452 render_present gantt hn: no raise, every line 118
HELD TC-6452 render_present gantt hd: no raise, every line 118
HELD TC-6452 render_present gantt hh: no raise, every line 118
HELD TC-6452 render_present split h7: no raise, every line 118
HELD TC-6452 render_present split hn: no raise, every line 118
HELD TC-6452 render_present split hd: no raise, every line 118
HELD TC-6452 render_present split hh: no raise, every line 118
HELD TC-6452 the 100,000-char text drawn clipped to the timeline width with `…`
HELD deck with entries attached holds deck.section once, between notes and foot
HELD deck without `entries` key == deck with the Entries section removed (H/hidden path unchanged)
HELD deck without entries holds no entry text / heading (LLR-5737.2)

SUMMARY: 19/19 held
```

### 4. Through the running app (`run_test`) — 39/39 held (16 of them with the seat row simulated in memory)

```
$ cd /home/javierg/github/taskboard-wt/g4-impl && HOME=$(mktemp -d) $PY $H/pilot.py
taskboard.__file__ = /home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
HELD AT-5731 3+ boards: the home is on top at start
HELD AT-5731 under the home: no follow-up toast, _notify_followups/notice_lanes not called
HELD AT-5731 after enter: exactly one warning toast, title/message/timeout/markup
HELD LLR-5733.1 the notice wrote nothing in the other boards' folders (no Legal file, no .corrupt)
HELD AT-5731/LLR-5731.3 board switches: still exactly one follow-up toast in the session
HELD AT-5731 single board, silent roadblock: toast at mount (118 cols)
HELD LLR-5739.3 single board, no silent roadblock: no follow-up toast
HELD [shipped seat] R opens with _entries True and the LOG block of entries.views.118.block
HELD [shipped seat] `e` without the PRESENT_KEYS row: nothing toggles (keymap.py row missing)
HELD [shipped seat] e hides: no `── LOG`, frame == render_present(entries=False)
HELD [shipped seat] cursor unchanged across the toggle (LLR-5736.2)
HELD [shipped seat] view 2: state kept hidden, no LOG block (LLR-5734.2)
HELD [shipped seat] view 3: state kept hidden, no LOG block (LLR-5734.2)
HELD [shipped seat] view 1: state kept hidden, no LOG block (LLR-5734.2)
HELD [shipped seat] hint row at 118 (gantt) equals hints.gantt.118.plain
HELD [shipped seat] x with entries hidden: no Entries heading, no entry text (LLR-5737.2)
HELD [shipped seat] x with entries shown: deck.heading once + all 11 deck.items in order (LLR-5737.1)
HELD [shipped seat] view 1 deck excludes App móvil's entries (LLR-5737.3)
HELD [shipped seat] PermissionError on x: `Report not (fully) written: [Errno 13] Permission denied`, no offer
HELD [shipped seat] split: toggle resets _scroll to 0 (LLR-5734.1)
HELD [shipped seat] board file bytes unchanged after toggles and exports
HELD [shipped seat] reopen R: _entries True again, block shown (LLR-5734.2)
HELD 30 columns: action_entries changes nothing (narrow frame)
HELD [keys simulated] R opens with _entries True and the LOG block of entries.views.118.block
HELD [keys simulated] e hides: no `── LOG`, frame == render_present(entries=False)
HELD [keys simulated] e shows, E hides, E shows (LLR-5734.1/5739.2)
HELD [keys simulated] cursor unchanged across the toggle (LLR-5736.2)
HELD [keys simulated] view 2: state kept hidden, no LOG block (LLR-5734.2)
HELD [keys simulated] view 3: state kept hidden, no LOG block (LLR-5734.2)
HELD [keys simulated] view 1: state kept hidden, no LOG block (LLR-5734.2)
HELD [keys simulated] hint row at 118 (gantt) equals hints.gantt.118.plain
HELD [keys simulated] x with entries hidden: no Entries heading, no entry text (LLR-5737.2)
HELD [keys simulated] x with entries shown: deck.heading once + all 11 deck.items in order (LLR-5737.1)
HELD [keys simulated] view 1 deck excludes App móvil's entries (LLR-5737.3)
HELD [keys simulated] PermissionError on x: `Report not (fully) written: [Errno 13] Permission denied`, no offer
HELD [keys simulated] split: toggle resets _scroll to 0 (LLR-5734.1)
HELD [keys simulated] board file bytes unchanged after toggles and exports
HELD [keys simulated] reopen R: _entries True again, block shown (LLR-5734.2)
HELD [keys simulated] ? window lists `  e E       show / hide the entries` once in each view (LLR-5734.3)

SUMMARY: 39/39 held
```

### 5. Law guards — 73 passed

```
$ cd /home/javierg/github/taskboard-wt/g4-impl && HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -c "import taskboard; print(taskboard.__file__)"
/home/javierg/github/taskboard-wt/g4-impl/taskboard/__init__.py
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider -x tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py
........................................................................ [ 98%]
.                                                                        [100%]
73 passed in 111.98s (0:01:51)
```

### Could not run

- **LLR-5734.3/.5, LLR-5739.1/.2 on the product's own seat** — `keymap.py` not owned (blocker above); held
  only with the in-memory row.
- **LLR-5739.2 on Windows Terminal** — no Windows runtime here; the §5 source evidence stands, the Windows
  CI checklist item (and E3-G4-10's locked/ACL-denied board check) remains open.
- **LLR-5739.1 `app_bindings()`/key bar vs the merged incG1–incG3 tree** — incG3 is not merged in this
  worktree; by inspection this diff adds no `KEYMAP`/`TaskboardApp.BINDINGS` row and leaves `keymap.py`
  untouched.
- **The shipped presentation test files** named for re-baseline (`test_present_narrow.py`,
  `test_present_backlog_round.py`, …) were not run (owner's test scope: increment files + law guards only).
  Their hint/`?` assertions are expected to go RED until the tester re-baselines them; the shipped frame
  oracles are covered by section 2 (hidden and no-entry frames byte-identical to HEAD).

## `git diff --stat`

```
 taskboard/app.py         | 163 +++++++++++++++++++++++++++++++++++----
 taskboard/report_deck.py |  22 +++++-
 taskboard/views.py       | 196 ++++++++++++++++++++++++++++++++++++++++++++---
 3 files changed, 352 insertions(+), 29 deletions(-)
```
