# E5 review — incG4, the start notice and the presentation entries (batch 2026-12-17-batch-03)

Reviewer: E5 code and security, one pass (Claude Opus 5.5). Tree: `/home/javierg/github/taskboard-wt/g4-rev`,
HEAD `21bfde0` (all four increments merged, GREEN). Diff read: `git diff 5f49908 HEAD -- taskboard/app.py
taskboard/views.py taskboard/report_deck.py taskboard/keymap.py` (the incG4 parts: `read_board_quiet`,
`notice_lanes`, `followup_notice_lines`, `_notify_followups` and its call in `_start_board`; `PresentScreen._entries`,
`action_entries`, the hint wordings, the `x` export's `entries` attachment; `_entry_flat`, `present_entry_*`,
`present_entries_block`, `present_entries_data`, the `entries` parameter through `render_present` /
`_all_layout` / `_all_timeline` / `render_present_all`; `report_deck._entries`; the `e E` row of
`PRESENT_KEYS`). Also read: incG4 `01-requirements.md` (§1 definitions, LLR-5731..5739), `02-test-cases-G4.md`,
`00-e1-rulings.md`, `00-e3-rulings.md` (R-E3-4, R-E4-2), `tests/followup_present_fixture.py` and the four new
test files.

Every process that imported `taskboard` ran with `HOME=$(mktemp -d)`, `PYTHONDONTWRITEBYTECODE=1` and
`-p no:cacheprovider`. The probes live outside the worktree in `/tmp/e5probe/g4/`, and their boards sit under
pytest's `tmp_path`. No real clipboard, no network, no git state change. This file is the only file written in
the worktree.

**Counts: 0 BLOCKER · 0 MAJOR · 3 MINOR.**

## Findings

| id | tag | severity | finding | evidence | fix |
|---|---|---|---|---|---|
| E5-G4-1 | impl | MINOR | **The no-write read blocks forever on a registry path that is not a regular file.** `read_board_quiet` calls `Path.read_text` directly (`app.py:1008-1033`). A FIFO path in `boards.json` blocks the open with no writer, and an endless device such as `/dev/zero` would be read until memory runs out. That hangs the start on the path the notice owns (`--open`, or a single started board with other active boards, where no home runs first). The registry is a hostile input under the commission. The same class exists in the shipped `peek_board` (home, agenda, lens), so it is not new in kind; but the notice now reads every active board on every such start. | Q6, pasted below. | Before reading, `os.stat` the path and require `stat.S_ISREG`: a non-regular file is `file unreadable`, a stat `FileNotFoundError` is `file missing`, and any other `OSError` is `file unreadable`, which keeps the mode-000 rule. Optionally cap the size. Record the `peek_board` twin for the backlog. |
| E5-G4-2 | design-gap | MINOR | **The whole start is not write-free when the home runs; the notice is.** The notice's own read writes nothing: `notice_lanes` ×3 changes no file (Q1). But on a registry start the shipped `BoardsHome` composes first and its `peek_board` writes `deep/board.json.corrupt` beside a 1,000-deep valid-JSON board (Q1b traces the call: `app.py:805 compose → :828 _load → boards.py:630 peek_board → models.py:1487 load`). That is R-E3-4's recorded, pre-existing write, now reproduced. LLR-5733.1's threshold reads "after the start … no folder gains a file, `*.corrupt` included". TC-6460 meets it only by starting through `--open` ("so no home peeks a board"), so the AT over-claims for a registry start. The brief asked whether the start notice and the lens read without writing. The notice does. The lens and the home do not (shipped). | Q1/Q1b, pasted below. | Reword LLR-5733.1's threshold and the AT to "the notice's read", and keep R-E3-4 as the backlog item for `peek_board` (home, agenda, lens). If the owner wants a write-free start, route the home's card reads through `read_board_quiet` (its own increment). |
| E5-G4-3 | design-gap | MINOR | **The `x` deck carries the internal log by default.** Entries are shown when a presentation opens, so `x` writes every roadblock text, owner handle and `NO FOLLOW-UP · <N>d` into a client-shareable HTML file unless the presenter presses `e` first. The owner ruled this (R-E1-4, G4 Q2–Q9: shown by default); it is raised only so the owner sees the disclosure risk. The hint row does say `e entries`. | `PresentScreen._entries = True` (`app.py:291`); the `x` path attaches `d["entries"]` while shown (`app.py:732-743`); TC-6445 PASSED (hidden → none). | None required by the ruling. Options for the owner: name the state in the `Report written: …` notice ("with entries"), or default the deck, not the frame, to hidden. |

## Runs (pasted)

**Targeted test files plus law guards.** `test_followup_notice.py`, `test_present_entries_{deck,keys,views}.py`, the touched
`test_present_{all,hide,html_export,milestone_row,narrow,polish,views_app}.py`, `test_markup_census.py`,
`test_keymap.py`, `test_readme.py`:
```
487 passed in 153.49s (0:02:33)
exit=0
```
**The safety nodes, verbose:**
```
tests/test_followup_notice.py::test_TC_6450_LLR_5738_3_control_characters_flattened_in_a_notice_line PASSED
tests/test_followup_notice.py::test_TC_6452_LLR_5738_5_hostile_stored_entries_never_raise PASSED
tests/test_followup_notice.py::test_TC_6460_TC_6427_TC_6429_LLR_5733_1_the_quiet_read_writes_nothing PASSED
tests/test_followup_notice.py::test_TC_6427_AT_5733_the_start_reads_every_board_without_a_write PASSED
tests/test_followup_notice.py::test_TC_6460_TC_6465_AT_5733_deep_and_locked_boards_named_and_untouched PASSED
tests/test_followup_notice.py::test_TC_6452_AT_5733_a_hostile_board_does_not_stop_the_start PASSED
tests/test_present_entries_deck.py::test_TC_6444_TC_6447_LLR_5737_1_4_the_section_from_the_rows PASSED
tests/test_present_entries_deck.py::test_TC_6448_TC_6458_LLR_5738_1_a_hostile_row_is_escaped PASSED
tests/test_present_entries_deck.py::test_TC_6450_LLR_5738_3_a_control_row_in_the_deck_is_one_line PASSED
tests/test_present_entries_deck.py::test_TC_6445_AT_5737_LLR_5737_2_x_with_entries_hidden PASSED
tests/test_present_entries_deck.py::test_TC_6447_AT_5737_LLR_5737_4_empty_slides_and_the_write_error PASSED
tests/test_present_entries_deck.py::test_TC_6448_AT_5738_the_hostile_deck_holds_no_raw_markup PASSED
tests/test_present_entries_views.py::test_TC_6449_LLR_5738_2_markup_in_board_text_is_painted_literally PASSED
tests/test_present_entries_views.py::test_TC_6462_LLR_5738_2_backslashes_paint_exactly_at_every_width PASSED
tests/test_present_entries_views.py::test_TC_6450_LLR_5738_3_controls_flattened_in_a_row PASSED
tests/test_present_entries_views.py::test_TC_6452_LLR_5738_5_hostile_entries_draw_only_the_valid_ones_clipped PASSED
tests/test_present_entries_keys.py::test_TC_6436_LLR_5734_5_one_priority_row_binds_e_and_E PASSED
tests/test_present_entries_keys.py::test_TC_6432_AT_5734_LLR_5734_1_e_and_E_toggle_without_a_write PASSED
tests/test_present_entries_keys.py::test_TC_6432_LLR_5734_1_e_resets_the_split_scroll PASSED
====================== 19 passed, 61 deselected in 5.57s =======================
```

**Q1: the notice reads other boards without writing (E5-G4-2).** Fixture G (Desarrollo, Comercial, Operación,
the invalid-JSON Calidad, the missing Legal), plus a 1,000-deep `[[[…]]]` board `Deep` and a board in a mode-000
folder `Locked`. The start shows the home first; then `enter`:
```
Q1 follow-up toasts: 1 | markup flag: [False]
     «El proveedor no entrega la API de pagos» · @maria · 2d ·…
     «Falta acceso VPN a la red de Acme» · sin responsable · 3…
     Calidad: file unreadable
     Legal: file missing
     Deep: file unreadable
     Locked: file unreadable
     3 opens the gantt · # every board shows them all
Q1 notice_lanes x3: files changed/added: []
Q1 whole start: changed: [] | added: ['boards/deep/board.json.corrupt', 'boards/locked/board.json']
Q1 corrupt sidecars: ['boards/deep/board.json.corrupt']
```
(`boards/locked/board.json` shows as "added" only because the mode-000 folder hid it from the before-snapshot.)
Q1b: who writes the sidecar (a spy on the `.corrupt` writer):
```
Q1b screen at start: BoardsHome | sidecar calls so far: 1
Q1b after enter: toasts 1 | sidecar calls: 1
Q1b first sidecar call stack (innermost last):
     File "taskboard/app.py", line 805, in compose
     File "taskboard/app.py", line 828, in _load
     File "taskboard/boards.py", line 630, in peek_board
     File "taskboard/models.py", line 1487, in load
```
The single sidecar write happens before the notice runs (count 1 before and after `enter`), and it comes from the shipped home.

**Q6: a FIFO in the registry (E5-G4-1).** `read_board_quiet(<fifo>)` in a subprocess, 5 s timeout:
```
Q6 FIFO read_board_quiet: still blocked after 5 s (TimeoutExpired)
```

**Q2: board text never becomes markup in `R`; the toggle writes nothing.** Silent roadblock e4's text is
`[@click=app.quit]Q[/] [b]x[/b] \`, and stage s3 is `[/] st \` (the uncut reverse `NO FOLLOW-UP` path), at 196×40:
```
Q2 painted row: '  Dec 9  ▲ [@click=app.quit]Q[/] [b]x[/b] \\ · [/] st \\ · @maria · NO FOLLOW-UP · 2d'
Q2 spans with meta (@click): 0
Q2 literal text present: True | stage literal: True
Q2 after e,E,e: board bytes unchanged: True | history unchanged: True | LOG shown now: False
```

**Q3: the deck escapes hostile entry fields.** The text is `<script>alert("x")</script> & "q" 's`, the owner
`"><img src=x onerror=alert(1)>` and the stage `</li><li>stage`; `x` at 118×30:
```
Q3 deck written: True | hostile <li>: Dec 9 · ▲ &lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt; &amp; &quot;q&quot; &#x27;s · &lt;/li&gt;&lt;li&gt;stage · @&quot;&gt;&lt;img src=x onerror=alert(1)
Q3 raw <script>alert in page: False | raw <img in page: False | raw </li><li>stage: False
```

**Q7: the view-3 LOG block in a tag lens (gap G-3, LLR-5735.4/5).** incG3's three-board fixture; `3`, `#` → `acme`, `R`, `3`:
```
Q7 lens on: True | lens projects: ['Portal Acme', 'Soporte Acme']
Q7 view-3 LOG block in # acme:
     ── LOG · the entries on the same days ─────────────…
       Nov 16  ● Kickoff con Acme; alcance firmado · Descubrimiento · Portal Acme
       …
       … +10 more entries
Q7 App móvil rows: False | Campaña Q4 rows: False
```
The product excludes projects outside the lens (5 rows plus 10 more = Portal's 12 and Soporte's 3 entries). No test pins this yet.

**Lenses checked, nothing found:**
- **The notice toast.** It is sent with `markup=False` (Q1 flag). Board strings are flattened (`_entry_flat`) and cut with `clip` to the toast width.
- **The deck rows.** They go through `report._e` (`html.escape(quote=True)`).
- **The frame rows.** They are clipped plain, then `_literal`, then `_pad`. The reverse token is composed only when the whole token survives the cut.
- **`e`/`E`.** They are priority bindings on `PresentScreen` and take no key already in `PRESENT_KEYS` (TC-6436). They also win over the app's `e` Edit and incG2's `E` inside `R`, by design.
- **Below 36 columns.** `e`/`E` are a no-op.
- **The `x` write error.** It keeps the shipped notice (TC-6447).
- **Extreme dates.** An entry `at`/`next` at the edge of the range cannot crash `R`: the presentation axis does not take entry dates, and `_entry_md` only formats.

## Full/partial re-check (card point 4)

I re-read every row of `02-test-cases-G4.md` against its test. Changes:

| case | was | now | why |
|---|---|---|---|
| LLR-5735.2/4 | partial | **full** | The rule is now in LLR-5735.2 (R-E4-2), and `test_TC_6438_LLR_5735_2_E3_G4_9_the_block_shortens_first_then_is_not_drawn` asserts every amended threshold: 80×11 is the rule, the first row and `… +<n-1> more entries`; 80×10 is the rule and `… +<n> more entries`; 80×9 and 118×8 draw no rule; both heads are drawn at all four sizes. The row should name that test; it still names only the earlier proposal test. |
| LLR-5739.1/2 | partial | partial (new reason) | The merged incG1–incG3 tree now exists, so the reason "does not exist yet" is stale. It stays partial because the test still sets incG3's keys aside and does not compare the key-bar text. |
| LLR-5735.4/5 | gap G-3 | gap (product verified) | Still no test. Q7 shows that the product excludes projects outside the lens. Add a lens case to TC-6440. |
| LLR-5733.1/3 | full | full (scope note) | Full for the notice's own read, which is what LLR-5733.1's statement requires. The test starts through `--open` to avoid the home's shipped sidecar write (E5-G4-2), so it does not prove a write-free registry start. |

Every other mark holds: the 487-pass run confirms that each named test exists and passes, and the assertions I read
match the thresholds. The remaining partials are justified as stated: LLR-5733.3/4, 5735.3/6 (F-2), 5737.3/4,
5738.2/3, HLR-5739/1, 5739.2/2 and 5739.3/3.
**Net: 1 mark changed (partial→full), 1 reason updated, 1 gap confirmed in the product, of 130 rows.**

## Checks not run, and why

- **Windows Terminal runtime for `e`/`E` in `R`:** there is no Windows host here. TC-6454 and TC-6459 exercise
  `XTermParser` and the driver message path, not the win32 `EventMonitor`.
- **The painted toast in a real terminal:** I checked the `markup=False` flag and the message text, not the rendered
  `Toast` widget's pixels.
- **A real Windows file lock or `PermissionError` on the deck write:** only TC-6447's monkeypatched
  `PermissionError` was run.
- **The FIFO and `/dev/zero` cases through the shipped `peek_board`, or through the app start itself:** I ran only
  the `read_board_quiet` unit in a subprocess, to avoid hanging the pilot. Endless-device memory growth was not run.
- **The written deck in a browser (JavaScript execution):** I checked the bytes only, for escaped markup and no raw
  `<script>`/`<img>`.
- **CRLF/IME paste:** incG4 has no typed-text input; the `E` line is incG2's.
- **The whole suite and a mutation re-run:** excluded by the owner's segmented-test rule. Mutation testing is E4's.
