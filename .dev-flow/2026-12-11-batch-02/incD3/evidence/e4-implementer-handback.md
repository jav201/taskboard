Implemented incD3 in the two owned files only (`taskboard/inbox.py`, `taskboard/app.py`, 239+/46-). No tests written, no git state changed (`git status --short`: only those two files modified).

DEVIATIONS / FINDINGS
- `entry_for` writes `blocked_before` only for a waiting note's dump (`wait_of(note) is not None`), not on every dump record: R-E3-3 makes the key optional, a plain filing sets no `blocked` and has no pre-filing state, and shipped TC-4583 pins a plain dump's exact key list. Graph unit 14's "keeps the pre-filing blocked state" is read as the filing that sets the flag.
- `RailNote.wait` is added after this tree's existing `links` field (defaulted): the graph's `RailNote` input list predates incD1's `links`; existing six-argument callers keep working.
- `Inbox._entry` leaves an absent `blocked_before` absent (`.get` reads off) instead of materialising the key `False`: R-E3-3 says absent reads off, and injecting it would rewrite shipped eight-key records on the next store write. The graph's "blocked_before False" example is the value the check sees.
- FINDING (example vs code): `examples.json` `then_row.hit`/`.other` (and AT-5521/TC-5810) are stale against incD2: `_paint`'s options come from `suggest_all()`, so fixture F's `N1 + "\nwait @maria"` chooses the task `Question bank` first, giving `then → add to: Question bank · Eval harness ▰▰▰`; after `alt+o` it is the project `Eval harness · Client A ▰▰▰`, not `Pilot rollout`. `rail_rows` reproduces `then_row.hit/.other` exactly when handed the project hit as its input. I did not force the project-only `suggest()` (the task's IMPORTANT paragraph).
- `capture_head`'s waiting token is drawn in `HEX["soon"]`; no incD3 requirement pins its tone (incD4's R-E1-18 owns the tones), and its plain text matches `head.*` exactly.

COMMANDS AND OUTPUTS

Both scripts ran from the worktree root with a throwaway HOME, e.g.:
  cd /home/javierg/github/taskboard-wt/d3-impl
  PYTHONDONTWRITEBYTECODE=1 HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/d3_layer0.py

Layer 0 (inbox nodes: wait_target, wait_of, wait_key, wait_since_label, Inbox.__init__/_hold/_parse/_shape/write_pad, dump_note/_dump_open/_dump_other, append_note, entry_for, _entry, _unchanged). Printed module path first:
  taskboard.inbox: /home/javierg/github/taskboard-wt/d3-impl/taskboard/inbox.py
  --- wait_target ---
  held  wait_target('  wait @maria'): '@maria'
  held  wait_target('Wait: the quote from the vendor'): 'the quote from the vendor'
  held  wait_target('wait: pay\x07 now'): 'pay now'
  held  wait_target('waiting @maria'): None
  held  who_examples line='wait @maria': '@maria'
  held  who_examples line='Wait: the quote from the vendor': 'the quote from the vendor'
  held  who_examples line='wait ask @maria, now': '@maria'
  held  who_examples line='WAIT: pay now': 'pay now'
  held  who_examples line='wait:the quote': 'the quote'
  held  who_examples line='wait ': ''
  held  who_examples line='  wait @maria': '@maria'
  held  who_examples line='waiting @maria': None
  held  who_examples line='wait,@maria': None
  held  who_examples line='wait\t@maria': None
  held  who_examples line='wait': None
  --- wait_of ---
  held  wait_of pair line/who: ('wait ask @maria, now', '@maria')
  held  wait_of('Wait: the quote from the vendor')[1]: 'the quote from the vendor'
  held  wait_of('a\nwait @maria\nwait @dan')[1]: '@maria'
  held  wait_of('Comprar un regalo\npara mi sobrina'): None
  held  wait_of control raw line: ('wait: pay now', 'pay now')
  --- wait_key ---
  held  wait_key 'Confirmar el presupuesto': 'Confirmar el presupuesto\nwait @maria'
  held  wait_key 'Golden set: 12 questions still have no answer key': 'Golden set: 12 questions still have no answer key\nwait @maria'
  held  wait_key '  wait @maria': 'wait @maria\nwait @maria'
  held  wait_key 'Pagar': 'Pagar\nwait: pay now'
  held  wait_key 'Comprar un regalo': None
  held  wait_key 'wait @maria': 'wait @maria\nwait @maria'
  held  wait_key 'wait @maria': 'wait @maria\nwait @maria'
  --- wait_since_label ---
  held  wait_since_label(2026-12-09): 'since Dec 9 (2 days)'
  held  wait_since_label(2026-12-10): 'since Dec 10 (1 day)'
  held  wait_since_label(2026-12-11): 'since Dec 11 (0 days)'
  held  wait_since_label(2026-11-28): 'since Nov 28 (13 days)'
  held  wait_since_label(2026-12-01): 'since Dec 1 (10 days)'
  held  wait_since_label(2026-12-12): 'since Dec 11 (0 days)'
  held  wait_since_label(2026-12-20): 'since Dec 11 (0 days)'
  --- Inbox.__init__ ---
  held  fresh Inbox.wait_seen: {}
  --- Inbox._hold ---
  held  _hold wait_seen: {'Confirmar el presupuesto\nwait @maria': '2026-12-09'}
  --- Inbox._parse ---
  held  _parse {'pad':'a'} wait_seen: {}
  held  _parse wait_seen=7: {}
  held  _parse wait_seen=[]: {}
  held  _parse wait_seen='x': {}
  held  _parse mixed wait_seen keys: {'j': '2026-11-28'}
  held  _parse 1001 entries: {}
  held  _parse 1000 entries: 1000
  --- Inbox._shape ---
  held  _shape wait_seen present: {'Confirmar el presupuesto\nwait @maria': '2026-12-11'}
  held  _shape empty wait_seen omitted: False
  held  _shape no map key: False
  --- Inbox.write_pad ---
  held  write_pad records today: {'Confirmar el presupuesto\nwait @maria': '2026-12-11'}
  held  write_pad keeps first date: {'Confirmar el presupuesto\nwait @maria': '2026-12-11'}
  held  write_pad two keys: ['dos\nwait @dan', 'uno\nwait @maria']
  held  write_pad drops the gone note: ['dos\nwait @dan']
  --- dump_note (fixture S, blocked) ---
  held  dump waiting blocked: (True, True, 'Confirmar el presupuesto', 'wait @maria')
  held  dump first-line wait title/notes: (True, 'wait @maria', 'mañana')
  held  dump plain not blocked: (False, False)
  --- entry_for / _entry / _unchanged ---
  held  entry_for waiting blocked_before: False
  held  entry_for waiting key order: ['at', 'kind', 'text', 'task', 'title', 'board', 'project', 'new_project', 'images', 'blocked_before']
  held  entry_for plain keeps shipped keys (deviation note): False
  held  _entry keeps a prefield record: True
  held  _entry rejects blocked_before 7: None
  held  _unchanged ruled (blocked on): True
  held  _unchanged shipped expected (blocked off): False
  held  _unchanged prefield record (blocked off): True
  --- append_note / undo_append (fixture F, Question bank) ---
  held  append waiting ok/blocked/before: (True, True, False)
  held  undo append restores blocked: ('undone', False)

  FAILURES: none

App layer (CaptureView.BINDINGS, RailNote, capture_head, rail_rows, _paint, action_wait):
  --- BINDINGS / key row ---
  held  CaptureView.BINDINGS count: 12
  held  alt+w in BINDINGS: ['alt+w']
  held  CAPTURE_KEYS count: 9
  held  CAPTURE_KEYS has no alt+w: False
  --- rail_rows direct (project-only hit, as the graph example's input) ---
  held  fixture F project options: ['Eval harness', 'Pilot rollout']
  held  wait_row.plain: '   ⧗ waiting on @maria · since Dec 9 (2 days)'
  held  then_row.hit: '   then → Eval harness · Client A ▰▰▰'
  held  no -> row, no why row: []
  held  wait_row.cursor: '▌  ⧗ waiting on @maria · since Dec 9 (2 days)'
  held  then_row.cursor: '▌  then → Eval harness · Client A ▰▰▰'
  held  then_row.other: '   then → Pilot rollout · Client A ▰▰▱'
  held  truncated_row.row: '   ⧗ waiting on the signed quote from the vendo…'
  held  truncated_row is 48 cells: 48
  held  wait row all soon from the marker: {'#fbbf24'}
  held  then row all dim: {'#5b6675'}
  --- _paint: header and rail from the store ---
  head: CAPTURE  1 note · 1 waiting · suggestions read every board
  held  head with one waiting note: 'CAPTURE  1 note · 1 waiting · suggestions read every board'
  rail: ['▌1 Golden set: 12 questions still have no answe…', '▌  ⧗ waiting on @maria · since Dec 9 (2 days)', '▌  then → add to: Question bank · Eval harness …', '▌    or Eval harness · Client A ▰▰▰  ·  add to:…', '', '']
  held  rail waiting row (cursor on the note): '▌  ⧗ waiting on @maria · since Dec 9 (2 days)'
  NOTE: with incD2's suggest_all the then row reads: ▌  then → add to: Question bank · Eval harness …
  held  rail has no -> / why row: []
  --- header: two waiting, none waiting; future entry; hostile store ---
  held  head with two waiting notes: 'CAPTURE  2 notes · 2 waiting · suggestions read every board'
  held  head with no waiting note: 'CAPTURE  1 note · suggestions read every board'
  held  future first-seen reads today: '▌  ⧗ waiting on @dan · since Dec 11 (0 days)'
  held  hostile wait_seen reads today: '▌  ⧗ waiting on @dan · since Dec 11 (0 days)'
  --- alt+w: append then refuse ---
  held  alt+w appends: 'Pintar las paredes\nantes del viernes\nwait '
  held  alt+w cursor: (2, 5)
  held  alt+w rail waiting row: '▌  ⧗ waiting on  · since Dec 11 (0 days)'
  held  alt+w again changes nothing: 'Pintar las paredes\nantes del viernes\nwait '
  held  alt+w again notice: True
  --- alt+w: last line is an image line; leading spaces wait ---
  held  alt+w after the image line: 'Pintar\nimg: recibo.png\nwait '
  held  leading spaces still wait: '▌  ⧗ waiting on @maria · since Dec 11 (0 days)'
  --- alt+w: no note ---
  held  empty pad notice: True
  held  empty pad unchanged: ''
  --- alt+w: with the name field open ---
  held  field open: pad unchanged: 'Pintar las paredes'
  held  field open: no wait notice: True
  held  field open: field stays: True
  --- alt+o on a waiting note (chosen moves, text identical) ---
  held  alt+o leaves the pad byte-identical: 'Golden set: 12 questions still have no answer key\nask @username_subject which stores count\nwait @maria'
  then row before: ▌  then → add to: Question bank · Eval harness …
  then row after:  ▌  then → Eval harness · Client A ▰▰▰
  held  alt+o moves the then row: True
  --- filing a waiting note blocked, then undo (alt+d / alt+u) ---
  held  filed waiting task blocked: (1, True)
  held  filed task keeps the wait line: True
  held  undo removes the task: []
  held  undo puts the note back: 'Golden set: 12 questions still have no answer key\nask @username_subject which stores count\nwait @maria'

  FAILURES: none

Status of the only examples that did not hold: the `_paint`-level `then_row.hit`/`.other` expected rows (AT-5521 / TC-5810) as written in `examples.json`; the live row is the task hit under `suggest_all()` (shown above). `rail_rows`' own examples held when given the graph's project hit. "Could not run": none of my nodes' examples.

LAW GUARDS
The given command as written fails at collection because this tree has no `tests/test_clipboard*.py` (`ERROR: file or directory not found`). I ran the same list without that glob:
  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_capture_view.py tests/test_inbox_store.py tests/test_suggest.py tests/test_app.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py
tail:
  ........................................................................ [ 91%]
  ................................................                         [100%]
  549 passed, 3 skipped in 421.33s (0:07:01)

I also ran the clipboard hotfix and the shipped incD1/incD2 capture suites (not in the list, but the files that exist for that guard):
  PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_hotfix_2026_11_05.py tests/test_capture_links.py tests/test_capture_append.py tests/test_capture_links_app.py tests/test_capture_append_app.py
tail:
  ............s........................................................... [ 80%]
  .................                                                        [100%]
  88 passed, 1 skipped in 65.32s (0:01:05)

`python -m py_compile taskboard/inbox.py taskboard/app.py` and `git diff --check` pass after the final docstring edit; no test file was edited.
