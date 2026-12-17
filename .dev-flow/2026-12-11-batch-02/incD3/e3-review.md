# E3 review — incD3, waiting (`alt+w`) on the capture pad (batch 2026-12-11-batch-02)

Design + security lens, one pass, no files changed (never `taskboard/`, `tests/`, the
requirements or the graphs; no git). Code-free: no incD3 code exists on this tree (`770eb64`), so
every signature check is against the base code the slice names and every example is recomputed.

Scope read: `COMMISSION.md`, `00-e1-rulings.md` (R-E1-1..50), `interfaces.md`, incD3's
`01-requirements.md`, `02-test-cases-D3.md`, `examples/`, both graphs, incD2's requirements and its
G3 graph (the users of the append record and of `action_undo`), and the real callers in
`taskboard/` of every node the D3 graphs change (`inbox.py`, `app.py`, `suggest.py`, `views.py`,
`models.py`) plus the shipped tests those nodes pin.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incD3-1 | design-gap | BLOCKER | The gone-task notice of a **dump** record is required by incD3 and owned by nobody. LLR-5526.2, AT-5527 and TC-5814 assert `<task title> is gone — the note is back in the pad.` for a note filed with `alt+d` into a project (a dump record), but incD3's 20-unit slice changes nothing in `action_undo` (§6: "needs no change from incD3 … which incD2's own `action_undo` unit carries"), and incD2's proto says the opposite — "A dump record keeps the shipped path", whose text is `<title> is no longer on <board>: the note is back in the pad.` (`app.py:2179`), pinned by a shipped test. incD3's own proto lists `action_undo` as CHANGED, contradicting its requirements. Built to the requirements, AT-5527/TC-5814's gone half is RED; built to the graph, `test_capture_view.py:1696-1705` goes RED, and no re-baseline is declared (the test doc's Open gaps name only two capture pins). | 01-requirements.md:399-405, 451-457, 501-502; incD2/graph-proto-D2-G3.cw.md:49; app.py:2178-2181; tests/test_capture_view.py:1696-1705; graph-proto-D3.cw.md:200-204 | Give incD3 slice unit 21: `action_undo`'s gone notice reads R-E1-31's text for **both** record kinds (one wording for the path), and add `tests/test_capture_view.py:1696-1705` to the increment's re-baselines. If the owner prefers the shipped dump wording, amend LLR-5526.2, AT-5527, TC-5814 and AT-5524's store assertion to it and drop the graph's `action_undo` node. |
| E3-incD3-2 | design-gap | MAJOR | The `then →` examples come from a synthetic Hit and are not bound to the fixture the tests drive. `stub_hit(..., 0.91)` / `0.58` produce `then_row.hit`/`.other`, but TC-5810, TC-5811 and AT-5521's `alt+o` clause use `Confirmar el presupuesto\nwait @maria` in Fixture F, which scores **no hit at all**: its chosen option is `+ new project` (run 3), so its `then →` row is `then_row.new` and `alt+o` has one option to wrap onto. The fixture's only note with two options is N1 (0.3372 `Eval harness` / 0.2837 `Pilot rollout`), and there the second row is `▰▰▱`, not the example's `▰▰▰`: `then_row.other` is wrong for **any** real input. | examples/compute_examples.py:154-159, 239-245; examples.json:127-131; 01-requirements.md:279-292; 02-test-cases-D3.md:164-169; run 3 | Recompute `then_row` from Fixture F (N1: `hit` `▰▰▰` at 0.3372, `other` `▰▰▱` at 0.2837) and use `N1 + "\nwait @maria"` as the waiting note in TC-5810, TC-5811 and AT-5521's `alt+o` clause; keep `then_row.new` for a note with no hit. Name the fixture note in LLR-5523.6/.7's thresholds instead of a score no fixture has. |
| E3-incD3-3 | design-gap | MAJOR | Nine LLR alternatives that carry the date arithmetic are declared layer 0, but the arithmetic is pilot-only. `RailNote.wait` carries ready strings (`<who>`, `<Mon D>`, `<N> day|days`), `_paint` computes them from `wait_seen` + `datetime.now()` (unit 20), and `rail_rows` only composes and truncates. TC-5796 (LLR-5524.1/1-4), TC-5798 (LLR-5524.3/1-2) and TC-5812 (LLR-5524.10/1-3) are said to be "layer 0 over `Inbox`" and to assert "the `<Mon D>`/`<N> day|days` the label yields" — no function outside `_paint` yields that, so such a test must build the parts from `examples.json`'s own `mon_d`/`days_since` and passes with the clamp absent: a test that cannot fail. All nine rows are marked `full`. | 01-requirements.md:479-482 (units 17, 20); graph-proto-D3.cw.md:163-169, 191-198; 02-test-cases-D3.md:98-123, 180-195 | Pin one pure helper (`inbox.wait_label(who, first_seen, today) -> (mon_d, n_word)` or `inbox.wait_parts(note, wait_seen, today)`) that `_paint` calls and TC-5796/5798/5812 test at layer 0; or move those three TCs to the pilot and mark their nine rows `partial`. |
| E3-incD3-4 | design-gap | MAJOR | The undo of a waiting note's **append** leaves the task blocked forever. LLR-5525.2 sets `blocked` on the append's target, and I-D2-1 says the record stores it ("R-E1-34"), but neither incD2's `undo_append` (LLR-5514.1-.3: the separator, the lines, the image names, the URLs) nor any incD3 LLR clears it, and no TC covers the undo of a waiting append. R-E1-9's "undo removes exactly what was appended" and US-5503's "`alt+u` puts it back" are then false for the flag, and the task is left `▲ blocked` with no wait line and no dependency. | interfaces.md:21-31; 01-requirements.md:374-378; 00-e1-rulings.md:67-71, 164-166; incD2/01-requirements.md:317-326 | Store the target's prior state in the append record (`"appended": {..., "blocked_before": bool}`) and have `undo_append` restore it; add one LLR-5525.4 and one TC (append a waiting note to an open task, `alt+u`, the task's `blocked` is off again), plus a clause in incD2's LLR-5514.1. |
| E3-incD3-5 | impl | MAJOR | Unit 12/13 breaks a shipped TC the increment does not re-baseline. `entry_for` gains `"blocked"` (LLR-5526.1), so a dumped record has nine keys, while `test_TC_4583` asserts `list(e) == [at,text,task,title,board,project,new_project,images]` and `list(written[0]) == keys` (type list of eight). Run 2 shows today's record is exactly those eight; the change makes the test RED. The test doc's Open gaps name only `test_capture_view.py`'s RAIL_123 and TC-4409/4410. | tests/test_inbox_store.py:783-793; 01-requirements.md:474; 02-test-cases-D3.md:217-229; run 2 | Add `test_TC_4583` to the increment's re-baselines (nine keys, `[str,str,str,str,str,str,bool,list,bool]`) and say so in the test doc. incD2 lands first and widens the same record (`kind`, `appended`), so the two increments must agree on the final key order in one place. |
| E3-incD3-6 | design-gap | MINOR | I-D3-1 leaves both halves of `<wait key>` unspecified, and pins no builder. It returns "the note's first wait line" without saying whether it is cleaned, while the key and the rail's lookup need the leading-space/control-cleaned line; `_paint` builds keys from the unwritten pad text and `write_pad` from the control-stripped written pad, so a pasted CR or BEL in a wait line reads `(0 days)` until the next write. There is also no pinned key builder: both callers need `<visible title>\n<cleaned wait line>`, and the examples script has one (`wait_key`) that `interfaces.md` never pins — against this batch's "one detector per idea". | interfaces.md:38-49; 01-requirements.md:68-70; examples/compute_examples.py:127-132; inbox.py:605-656; app.py:1761-1779 | State in I-D3-1 that `wait_of` returns the cleaned line, and pin `wait_key(text) -> str | None` in `inbox.py` (the examples script's function) as the one builder both callers use. |
| E3-incD3-7 | design-gap | MINOR | The lenient date read has a crash path the ruling does not name. `date.fromisoformat` raises TypeError, not ValueError, for a non-str, and LLR-5524.7's threshold includes `12` (run 2); `clean_strings` keeps a JSON number a number, so `Inbox._parse`'s `except ValueError` lets a TypeError escape through `Inbox.load`, which is documented "Never raises". A hand-edited or synced `"wait_seen": {"k": 12}` takes the capture pad down at start-up. | 01-requirements.md:334-339; inbox.py:446-465, 476-508; models.py:543-549; run 2 | LLR-5524.7 and the graph's `_parse` func read "a value that is not a `str` in `YYYY-MM-DD` form is dropped": test `isinstance(value, str)` first, then `date.fromisoformat`. |
| E3-incD3-8 | design-gap | MINOR | `<Mon D>` has three spellings and no home. The requirement defines it in prose; `compute_examples.py` builds it with `f"{d:%b} {d.day}"` (locale-dependent); `views.date_chip` already does `d.strftime("%b %d").replace(" 0", " ")` and `views.GRID_MONTHS` is the locale-free table. `%b` is stable here only because nothing calls `setlocale` (checked), so the rail line, the examples and the tests can still drift from the app's other date chips. | 01-requirements.md:63; views.py:648, 1033, 1056; examples/compute_examples.py:60-62 | Pin one source for `<Mon D>` in the requirement and in `compute_examples.py` (reuse a `views` helper or `GRID_MONTHS`). |
| E3-incD3-9 | impl | MINOR | Two `full`/RED claims do not hold. HLR-5522/1 is marked `full` by AT-5522, but HLR-5522's statement includes "leave the pad's key row as it is", which only TC-5790 checks — the row is `partial`. And the test doc's blanket "every test whose behaviour exists on base fails RED there" is false for TC-5790: it asserts an unchanged output and is GREEN on the base (it can still fail through its NC). | 02-test-cases-D3.md:28-34, 45; 01-requirements.md:104-112, 232-236; app.py:1352-1354 | Mark HLR-5522/1 `partial`; label TC-5790 a guard TC (green on the base by design) in the Layer split paragraph. |
| E3-incD3-10 | design-gap | MINOR | `<wait key>` collides for two distinct notes. It is the title line plus the wait line, and a note whose title line is a wait line (R-E1-36) keys as `wait @maria\nwait @maria` whatever its body (run 2). `wait @maria\nmañana` and `wait @maria\nluego` share one first-seen date, and when the first leaves the pad the second inherits its date, because the drop rule keeps the key while any note holds it. | 01-requirements.md:68-70, 319-323; run 2 | Accept and record it (it needs two notes with the same first line), or key on the note's whole text; either way add one threshold naming the case so the builder does not invent a different key. |
| E3-incD3-11 | design-gap | MINOR | The dump seam's `waits` is not threaded in the graph. `dump_note` "reads whether the note waits through `wait_of` and passes that into the task build on both paths", but `_dump_open` and `_dump_other`'s `in:` lines gain no `waits` parameter, so the builder must either re-read `wait_of` in each (a second read of the same idea) or invent a parameter the graph does not show. | graph-proto-D3.cw.md:84-108; inbox.py:835-864, 867-912, 915-978 | Add `bool waits` to both nodes' signatures, or say plainly that the two call `wait_of(note)` themselves. |
| E3-incD3-12 | design-gap | MINOR | I-D4-1 cannot reproduce the header's N. `head_counts(rail_notes)` gets the rail's notes, but the shipped header counts `note_count(pad.text)`, which adds the note being started after a trailing divider: pad `a\n____\n` gives N=2 with one rail note (run 4). R-E1-43's A + W + L = N is then unsatisfiable for incD4 in that state, whatever incD3's `RailNote` carries. | interfaces.md:51-54; 00-e1-rulings.md:180-181; app.py:1762-1777; run 4 | Give I-D4-1 the count as a parameter (`head_counts(rail_notes, total)`), or state that the note being started counts as the loose `L`. The fix is incD4's; the interface is pinned before either. |

## What I checked and found sound

- Every slice-unit `file:line` in incD3 §6 resolves on this tree: `inbox.py` 60-69, 145, 203, 275,
  348-360, 389, 399, 406-434, 446-465, 551-562, 605-656, 835-864, 867-912, 915-978, 983-995;
  `app.py` 1352, 1361, 1394-1403, 1425-1499, 1582-1592, 1738, 1761-1779, 1912, 1934, 2022-2036,
  2127-2188. `suggest.WORD_RE` (32), `views.HEX` soon/dim/accent (69/48/51) too.
- `models.Task` carries `blocked` (976, default False), `_to_dict` starts from `asdict` so it always
  writes `"blocked"` true or false, and `migrate_links` keeps a blocked task with no
  `depends_on` ("blocked kept — no task to wait on", 1743-1745): the flag LLR-5525.1 sets survives a
  load and a link migration.
- R-E1-1/R-E1-2 cost no layout or platform branch: `alt+w` is a plain Textual key, no `w` or
  `alt+w` is claimed anywhere in `taskboard/` (checked), and the shipped TC-4418 ("every
  CaptureView binding is priority") stays green because the new binding is `priority=True`;
  `CAPTURE_KEYS` is untouched, so TC-4410 and TC-4447 stay green.
- The test helpers the test doc assumes all exist in `tests/capture_fixture.py` (`need`, `tasks_of`,
  `painted`, `head`, `keys_row`, `rail_lines`, `notified`, `pad_of`, `post_key`,
  `write_store(raw=…)`, …), `post_key` posts `Key("alt+w", "w")` as a terminal does (331-341), and
  the `capture()` CM it copies is at `tests/test_capture_view.py:62-77`.
- The counts re-derive: 6 HLR, 33 LLR (6+5+7+10+3+2), 7 AT, 33 TC (5781..5799, 5801..5814), 77 LLR
  alternative rows in the test table — one per threshold alternative, no alternative missing.
- The examples recompute byte-identically (run 1), the 48-cell cut is exact (run 2), and
  `_unchanged`'s negative control reproduces on the base (run 2): the shipped comparison answers
  "changed" for a task the filing blocked, which is exactly LLR-5526.1's NC.
- The new rail lines add no markup surface: `rail_rows` builds every row as plain `Text` appends
  (`app.py:1444-1474`) and `hit_text` is documented and written never-markup (`app.py:1377-1391`),
  so the `<who>` of a typed `wait` line cannot inject a Rich style; the store's `wait_seen` keys are
  never rendered, only compared (a hostile key can at worst stop matching, which reads "seen
  today").

## Runs

Run 1 — examples recompute (identical to the committed file):

```
$ cd .dev-flow/2026-12-11-batch-02/incD3
$ /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py
...
wrote .../incD3/examples/examples.json
$ diff /tmp/examples.committed.json examples/examples.json && echo "IDENTICAL to committed"
IDENTICAL to committed
```

Run 2 — the base-code checks (HOME set to a throwaway folder; script at
`/home/javierg/.hermes/cache/scratch/incd3_e3_checks.py`):

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python .../incd3_e3_checks.py
== 1. LLR-5526.1 NC: the shipped _unchanged on a blocked task
  shipped _unchanged(board, task, entry, ...) = False   <- the NC's RED
  ruled _unchanged(...) = True
  ruled _unchanged on a pre-field record = True  (task filed unblocked, as before the field)

== 2. LLR-5524.7: is each 'bad date' really rejected by date.fromisoformat?
  '2026-13-40'             -> ValueError
  '9 Dec'                  -> ValueError
  '2026-12-11T09:00'       -> ValueError
  '2026-11-28'             -> 2026-11-28
  12 (int)               -> TypeError

== 3. LLR-5523.5: the 48-cell cut, with the shipped Text.truncate call
  row = '   ⧗ waiting on the signed quote from the vendo…'
  cells = 48, whole label cells = 102

== 4. entry_for today (the record TC-4583 pins to eight keys)
  keys: ['at', 'text', 'task', 'title', 'board', 'project', 'new_project', 'images']
  'blocked' in it: False

== 5. Inbox._entry today on a record that carries 'blocked'
  rebuilt: {'at': ..., 'text': ..., 'task': 't0000001', 'title': ..., 'board': '/b/board.json',
            'project': 'pe', 'new_project': False, 'images': []}      <- 'blocked' dropped

== 6. two notes, one <wait key>
  'wait @maria\nmañana'                    -> 'wait @maria\nwait @maria'
  'wait @maria\nluego'                     -> 'wait @maria\nwait @maria'
  'Confirmar el presupuesto\nwait @maria'  -> 'Confirmar el presupuesto\nwait @maria'
```

Run 3 — Fixture F's real suggestions (the E3-incD3-2 evidence; `HOME` throwaway, `fx.f_client_a`):

```
$ ... /home/javierg/.hermes/cache/scratch/incd3_e3_fixture2.py
N1       'Golden set: 12 questions still have no'
         hits: [(0.3372, 'Eval harness'), (0.2837, 'Pilot rollout')]
         options: ['Eval harness', 'Pilot rollout']
         hit_text(chosen): 'Eval harness · Client A ▰▰▰'
N2       'Volume lab fails on WSL'
         hits: []
         options: ['+ new project']
N3       'Quote for the new client: contracts Q&'
         hits: []
         options: ['+ new project']
N1+wait  'Golden set: 12 questions still have no'
         hits: [(0.3372, 'Eval harness'), (0.2837, 'Pilot rollout')]
N2+wait  'Volume lab fails on WSL'
         hits: []
         options: ['+ new project']

projects on Fixture F: ['Eval harness', 'Pilot rollout']
```

And with the note the TCs actually use:

```
$ ... /home/javierg/.hermes/cache/scratch/incd3_e3_fixture.py
note 'Confirmar el presupuesto':
   options: ['+ new project']
note 'Reindexar el ingest':
   options: ['+ new project']
```

Run 4 — the header's N against the rail's notes (I-D4-1):

```
$ ... /home/javierg/.hermes/cache/scratch/incd3_e3_count.py
pad 'a\n____\n'  note_count=2  rail-parts(is_note)=1
pad 'a\n____\nb' note_count=2  rail-parts(is_note)=2
pad 'a'          note_count=1  rail-parts(is_note)=1
```

Run 5 — the two gone wordings, read from the files (E3-incD3-1):

```
$ grep -n "is no longer on\|is gone — the note" taskboard/app.py \
      tests/test_capture_view.py .dev-flow/2026-12-11-batch-02/incD2/graph-proto-D2-G3.cw.md
taskboard/app.py:2179:            self.notify(f"{entry['title']} is no longer on {board}: the note is back in "
tests/test_capture_view.py:1696:    from Course → `Volume lab fails on WSL is no longer on Course: the note is back in the pad.`;
tests/test_capture_view.py:1705:        one(app, "Volume lab fails on WSL is no longer on Course: the note is back in the pad.")
incD2/graph-proto-D2-G3.cw.md:49:  ... state `gone` puts the note back and says `<task title> is gone — the note is back in the pad.`
  ... A dump record keeps the shipped path.
```

## checks not run, and why

- `pytest` and the increment's 40 TCs / 7 ATs: no incD3 code exists on this tree, so the suite
  would exercise only the base. I also did not run the shipped suite at all — the two shipped tests
  I cite (`test_TC_4583`, `test_capture_view.py:1696-1705`) were read, and their breakage is argued
  from the base values I did run (run 2).
- The Textual pilot / any AT assertion about painted cells: needs the built increment and a live
  TUI. In particular `then →`'s "every cell `#5b6675` over `hit_text`'s own spans" is a Rich
  overlay (`Text.stylize` last) that I checked by reading `rail_rows`' existing pattern
  (`app.py:1455-1474`) and `PAD`'s P-V-1b note, not by rendering it.
- The store-write side of the design — `write_pad`'s waiting bookkeeping, `_shape`'s key order and
  the 1,000-entry cap — cannot be run before it exists. What I ran are the base returns it must
  change: `_parse`'s three-key state, `_entry` dropping `blocked` (run 2, item 5) and
  `entry_for`'s eight keys (run 2, item 4).
- incD2's append path (`append_note`, TC-5807, AT-5526) does not exist on the base, so neither the
  `blocked` flag nor its record could be exercised; E3-incD3-4 is argued from the two increments'
  requirements and the pinned interface only.
- Windows: nothing to run here. R-E1-2's checklist is the batch end's; incD3 touches no platform
  branch, and `alt+w` is a plain Textual key delivered as `Key("alt+w", "w")`, the event the AT
  posts. I did not run a pilot to show the key reaching `action_wait`.
- Whether `action_other` alone is enough for a waiting note's `alt+o` (R-E1-39): read
  (`app.py:2022-2036` — it moves `self.choice` and repaints, and `_paint` redraws the `then →` row),
  not run, since the `then →` row itself is the increment's.
- The `undo` of a waiting **dump** with a pre-field record: the ruled comparison is simulated in
  run 2 (a local copy of `_unchanged` with `blocked=entry.get("blocked", False)`), not the real
  edited function.
