# E3 review — incD4, recent and the visual pass (batch 2026-12-11-batch-02)

Design + security lens, one pass, code-free. No incD4 code exists on this tree (the base snapshot,
`770eb64` per the requirements' header), so every signature and example check is against the code the
graph reuses, the prototype it mirrors, and recomputed examples. No file under `taskboard/`, `tests/`,
the requirements or the graphs was changed; no git was run. Line numbers below are this tree's.

Read: `COMMISSION.md`, `00-e1-rulings.md` (R-E1-1..50), `interfaces.md`,
`incD4/01-requirements.md`, `incD4/02-test-cases-D4.md`, `incD4/examples/` (script + JSON),
`graph-baseline-D4.cw.md`, `graph-proto-D4.cw.md`, the prototypes
(`prototypes/capture_pad/v2_pad.py`, the round-2 shot), the real callers in `taskboard/` of every
changed node, and the incD2/incD3 requirements and graphs (the later-vs-earlier interface users).

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incD4-1 | design-gap | MAJOR | The pad's URL underline duplicates the detector, and the pinned interface cannot carry it. LLR-5536.3 and I-D1-1 say the underline marks "exactly the tokens" `note_urls(text)` returns, but `note_urls` returns distinct **strings with no offsets**, so a row's spans cannot be derived from it (a URL twice on a line, the same URL on two rows, or a note-level call vs a row-level one). The examples also re-implement the tokeniser as `URL_RE`, which is not `valid_url` on whitespace tokens: run 3 shows `foohttps://x.com/a` underlined at [3,18) though it is not a URL (the token does not start with `http`), and `https://x.com/a(b)` underlined at [4,19) though the token — and `valid_url` — is [4,23). The graph's func says "incD1's token" but the edge list has no `pad_highlights ─▶ note_urls`. | interfaces.md:8-14 (`I-D1-1`, esp. :14 "marks exactly the tokens this returns"); graph-proto-D4.cw.md:14, :165-182; examples/compute_examples.py:133, :158-159; views.py:273-281 (`valid_url` refuses only space and square brackets) | Pin one **positional** URL tokeniser in I-D1-1 before incD1 lands (`url_spans(line) -> list[(start, end)]`, with `note_urls` derived from it and the 2 000-cell cap in the same place), have `pad_highlights` call it per row, drop `URL_RE` from the examples, add the edge to the graph, and add two thresholds: a URL repeated on one line, and a non-URL token that merely contains `http://`. |
| E3-incD4-2 | design-gap | MAJOR | `pad.title` / `pad.title_bold` / `pad.wait` spans are written with **character** lengths into a map the same node calls "UTF-8 byte offsets". `examples/compute_examples.py` maps only URL spans through `_byte_offsets`; the title/wait spans are `[0, len(line)]`. Run 3: `Arreglar el botón` is 17 chars / 18 bytes, so the example span `[0, 17)` ends one byte short and the last cell is not bold — on the app's normal Spanish content LLR-5536.1 fails in use. The prototype does it right (`off[a], off[b]`), and every example row is ASCII, so no threshold catches it. | examples/compute_examples.py:180-195 (:183, :186, :188); graph-proto-D4.cw.md:13-14; prototypes/capture_pad/v2_pad.py:126-128; modals.py:575-579 (`_byte_offsets`); run 3 | `pad_highlights` ends every row span at `_byte_offsets(line)[-1]`; add a non-ASCII title row to `pad`/`pad.titles` in `examples.json` (`Arreglar el botón` → `[0, 18)`) and a threshold in LLR-5536.1; state the byte rule in `pad_highlights`' func example. |
| E3-incD4-3 | design-gap | MAJOR | The pad's spans and the pen's spans are **both keyed by row**, and `InkArea._build_highlight_map` merges with `self._highlights.update(new)` — a per-row **replace**. The proto says the pad's spans are "merged over" the pen's and `pad_highlights` returns pen spans only for a first row; so on a body row that holds a pen and a URL (or a pen and a wait line) `pad_highlights` returns only `pad.url`/`pad.wait` and the pen's spans are lost. Run 4: row `nota ::b:: https://x.example/w ::` → `pad_spans` `[[11,30,"pad.url"]]` while `ink_highlights` gives `pen.mark [5,11)`, `pen.blue [11,30)`, `pen.mark [30,33)`; the shipped pad shows that pen today, so this is a regression of LLR-5536.6. Separately, LLR-5536.2 ("the whole line `soon`") and LLR-5536.6 ("every pen colour kept") both claim the same cells for a pen on a wait line and no precedence is given (R-E1-47 settles the first line only). | graph-proto-D4.cw.md:95-104 ("merged over it"), :14, :161-163 (`[Data: TextArea._highlights]`); modals.py:588-609, :623-633; run 4 | Pin the merge as an **additive extend per row** (`setdefault(row, []).extend(...)`, `pad.title_bold` first, the pen's spans after it), pin the wait-vs-pen precedence (soon wins the colour, or the pen keeps its cells), and add thresholds for a body line holding a pen **and** a URL (blue cells *and* an underlined span) and for a pen on a wait line. |
| E3-incD4-4 | design-gap | MAJOR | LLR-5537.1 (the task destination's title and project in the project's colour, the `add to: ` prefix in accent) has **no owning node and no slice unit**. `rail_rows` never builds those cells — it appends `hit_text(note.chosen)` — and the colours/prefix live in `hit_text`, which incD4 lists as "Reused unchanged" and incD2 changes for **text only** (LLR-5512.1 asserts the row's text, not its hues). The proto's `rail_rows` func never mentions the destination colours at all. | 01-requirements.md:378-385 (LLR-5537.1), :503 (slice unit 6), :518-522 ("Reused unchanged: … `hit_text`"); app.py:1458, :1377-1391; incD2/01-requirements.md:203-212, :461 | Add `hit_text`'s task branch (prefix accent, title in the project colour, project name in the project colour) to incD4's slice as a 15th unit — or pin the colours in incD2's LLR-5512.1 — and write the colours into `hit_text`'s graph func; `rail_rows` cannot do it without re-implementing `hit_text`. |
| E3-incD4-5 | design-gap | MAJOR | The header's `N` silently changes meaning. The shipped head counts `note_count(pad.text)`, which adds "the note being started" after a trailing divider (LLR-4402.8, TC-4438); `head_counts` counts `len(rail_notes)`. Run 3: pad `a\n____\n` → `note_count` 2, `len(rail_notes)` 1, so the head loses a note (`2 notes` → `1 note`). R-E1-43's `A + W + L = N` forces the new count, but no ruling or supersession names LLR-4402.8 (R-E1-46's §8 list has only LLR-4405.13 and LLR-4401.9), no threshold covers the state, and an implementer who keeps `note_count` for `N` gets a head whose states do not add up. | 01-requirements.md:405-409 (LLR-5538.1), :549-560 (§8); graph-proto-D4.cw.md:48-55; app.py:1777; inbox.py:190-200; tests/test_inbox_store.py:366-369; run 3 | Pin `N = len(rail_notes)` in LLR-5538.1 and in `head_counts`' func, add LLR-4402.8's head clause to §8's supersessions (its layer-0 `note_count` test stands), and add a threshold for `a\n____\n` → `1 note · 0 to file · 0 waiting · 1 loose`. |
| E3-incD4-6 | design-gap | MAJOR | Five HLR rows are marked `full` where the AT drives only part of the HLR: HLR-5531/1 (AT-5531 does no dim tone, no narrow layout, no empty pad), HLR-5532/1 (no bad `at`, no 97-cell clip), HLR-5535/1 (no key row, no "no filing", no missing target), HLR-5536/1 (no 2 001-cell line, no unencodable pad), HLR-5537/1 (no waiting note). Three HLRs also carry a second row for the **same AT** with a different or duplicate mark (HLR-5532/2 `partial`, HLR-5533/2 `partial`, HLR-5538/2 `partial`), so one AT is said both to verify one HLR fully and partly. The precedent is incC1's review, which re-marked exactly this class. | 02-test-cases-D4.md:26-41; the AT bodies 01-requirements.md:449-492; .dev-flow/2026-12-11-batch-01/incC1/e3-review.md:14 | Mark the five `partial`; keep one row per (HLR, AT) pair: HLR-5531/1 partial, /2 partial; HLR-5532/1 partial; HLR-5533/1 partial; HLR-5534/1 full; HLR-5535/1 partial; HLR-5536/1 partial; HLR-5537/1 partial; HLR-5538/1 full (9 rows, not 12). |
| E3-incD4-7 | design-gap | MAJOR | incD4 replaces the head text (LLR-5538.1) and re-orders `capture_head`'s signature, and the increment built immediately before it on the same branch pins the old head. incD3's AT-5521 asserts `CAPTURE  2 notes · 1 waiting · suggestions read every board` and TC-5794 asserts `head.one` / `head.two` / `head.none`; incD4's re-baseline list names only `tests/test_capture_view.py`, so the branch's suite goes red on two incD3 tests with no ruling. (incD3's signature `(count, unread, width, waiting = 0)` is replaced, not extended.) | 01-requirements.md:549-558 (§8), :504; 02-test-cases-D4.md:215-224; incD3/01-requirements.md:416-425, :255-267; incD3/02-test-cases-D3.md:161-162 | Add incD3's AT-5521 and TC-5794 (and every `fx.head` assertion in incD3's files) to §8's re-baseline list with the new `header.*` values; state that `capture_head`'s signature is re-ordered from incD3's, so any keyword call in incD3's tests must be updated. |
| E3-incD4-8 | design-gap | MAJOR | The recent row reads two record fields whose content for an **append** record nothing pins. HLR-5532's row is `✓ <task title> · <project> · <age>`, and I-D2-1 says the block reads both kinds, but incD2 only says `append_entry_for` writes "the append's record in the store's key order" — it never says `title` is the target **task's** title (not the note's) or what `project` holds (the target project's id; for a standalone task, R-E1-27's `no project`). A record carrying the note's title gives `✓ <note title> · …`; a standalone append gives `✓ Revisar el widget ·  · 2 h` — the empty-middle shape LLR-5532.3's NC calls RED. | interfaces.md:21-31 (`I-D2-1`); incD2/01-requirements.md:110-116, :461-469; 01-requirements.md:110-117 (HLR-5532), :232-239 (LLR-5532.3 + NC); graph-proto-D4.cw.md:35-46 | Pin in I-D2-1: an append record's `title` is the target task's title and its `project` the target project's id (the text `no project` when the task has none, as R-E1-27's rail row reads), so `recent_rows` renders `✓ <task title> · <project> · <age>` for both kinds; add one threshold for an append record and one for a standalone task. |
| E3-incD4-9 | design-gap | MINOR | The examples re-implement the wait detector instead of I-D3-1's `wait_target`, and the two differ on a bare `wait` line: `is_wait("wait")` is True while `wait_target("wait")` is None (the pinned rule needs one space or one colon after `wait`). A pad line `wait` (alt+w then backspace over its trailing space) would be painted amber by incD4 while incD3's rail reads no wait, so the two surfaces disagree. The graph has no `pad_highlights ─▶ wait_target` edge. | examples/compute_examples.py:136-139; interfaces.md:38-45; incD3/graph-proto-D3.cw.md:17-26; run 5 | `pad_highlights` calls `wait_target(line) is not None` (and treats `""` as a wait line); drop `is_wait`; add the edge and a threshold with `wait` and `wait:` lines. |
| E3-incD4-10 | design-gap | MINOR | The note's *first line* is defined (and computed) as the first **raw** non-blank line, but the shipped title rule uses the **visible** text (markers and controls dropped). Run 5: first line `::b:: ::` (visible blank) or `\x07` → the raw rule picks row 0, `note_task` titles the note from row 1, so the pad bolds a row the rail and the dump do not call the title. The graph says "first visible row", which matches neither. | 01-requirements.md:60-63; examples/compute_examples.py:148-151; graph-proto-D4.cw.md:14; inbox.py:223-229, :255-256; run 5 | Define the note's first line as the `_title_row` / `note_task` row (visible text non-blank), use it in the example and the graph, and add a threshold for `::b:: ::\ntext`. |
| E3-incD4-11 | design-gap | MINOR | A record's `title`/`project` is unbounded and may hold newlines: `_entry` requires only a non-blank `str` and `strip_controls` keeps `\n`. Run 2: a 2 MB title costs 0.72 s to build and truncate one row (per paint, i.e. per keystroke), and a title with newlines adds two rail lines — a hostile `inbox.json` can fake a `recent` heading or a `✓` row. | graph-proto-D4.cw.md:35-46; inbox.py:406-434; models.py:530-540; run 2 (R8) | Cut each row's title/project at the first newline and to the rail width before building the `Text` (or cap them per record in `_entry`), and add a hostile-store threshold. |
| E3-incD4-12 | design-gap | MINOR | Every note's first line now carries a span of up to 2 000 cells, and the map is bounded **per line** only (`INK_MAX_LINE`). Run 4: a 2 MB pad of 2 000-cell notes → 1 000 spanned rows / 2 M styled cells per keystroke, ~8 M at the 8 MB store cap — the cost `INK_MAX_LINE`'s own comment names ("seconds per keystroke"), now reached by ordinary titles. `pad_highlights` also re-runs `ink_highlights` (the graph's edge) though `InkArea` has just computed it, doubling the tokeniser on every text change. | graph-proto-D4.cw.md:10-21, :174-176; modals.py:582-585, :588-609; run 4 | Cap the spanned rows (or span only the rows the view shows), pass the pen map instead of re-running `ink_highlights`, and add a measured keystroke threshold on a large pad. |
| E3-incD4-13 | design-gap | MINOR | The recent row's remaining tones are in neither the requirement nor the graph, though the prototype draws them: `✓` bold `done`, the title `ink`, the ` · ` separators `dim`, the age `mut`. LLR-5532.2 pins only the text and LLR-5532.6 only the project's colour, so a painted assertion for the rest has no rule. | 01-requirements.md:225-231; graph-proto-D4.cw.md:71; prototypes/capture_pad/v2_pad.py:333-338 | Pin the tones in LLR-5532.2 (or `rail_rows`' func) and assert them in AT-5531 / TC-5827. |
| E3-incD4-14 | design-gap | MINOR | LLR-5533.2/.3 define the bucket on the **stamp** ("from 60 s to less than 3 600 s → `N min`"), but the prototype and examples decide with the **rounded** value: run 5 shows 3 599 s → `1 h` and 86 399 s → `1 day`, not `60 min` / `24 h`. The `.5` rule (half-even) is pinned only in the graph: 150 s is computed in `examples.json` but no LLR-5533.2 threshold uses it, so a half-up build passes every TC. | 01-requirements.md:258-278; graph-proto-D4.cw.md:23-33; examples/examples.json (`ages.two_min_150s`); run 5 | Word the LLRs as "whose rounded minutes are under 60" (and hours in 24), and add `ages.two_min_150s` (2 min) and a 3 570 s threshold to LLR-5533.2/.3. |
| E3-incD4-15 | design-gap | MINOR | The graph's `[Data: CAPTURE_KEYS]` says "the wide row **reads** `alt+d dump   alt+o other   alt+r recent   alt+n new project`"; at width 194 `key_line` draws six more pairs after them (run 2, R7). The requirement's "holds" is right; the graph's "reads" would fail an equality assertion. | graph-proto-D4.cw.md:153-155; keymap.py:201-227; 01-requirements.md:305-309; run 2 (R7) | Say "begins with"; keep TC-5840's assertion as containment. |
| E3-incD4-16 | impl | MINOR | The 02 doc claims the pilot ages use `fx.ago(seconds=…)` with offsets "far from a rounding boundary (…, 604 800)". A stamp built that way is already **past** the keep window when the block is painted (run 2, R6: `at=… kept=False`; the stamp is truncated to whole seconds, so the elapsed time is always > 604 800), so the "kept and `7 days`" half of TC-5830 / TC-5838 cannot pass on a pilot. | 02-test-cases-D4.md:169-172; inbox.py:330-345; tests/capture_fixture.py:293-294; run 2 (R6) | State that TC-5830 / TC-5838 run at layer 0 with `examples.json`'s `now` and `at`, and that no pilot stamp sits at the keep boundary (use 604 799 s). |
| E3-incD4-17 | impl | MINOR | AT-5533's third step ("`esc` back, and the pad's text is unchanged") follows `↵`, but `open_on_board` pops every screen above the default — the capture view included — so there is no pad to return to (its text survives only in the store, written by `on_unmount`). | 01-requirements.md:464-470; app.py:919-931 | Make the `esc` a second run from the list without `↵`, or assert the store's pad after the jump. |
| E3-incD4-18 | design-gap | MINOR | LLR-5537.4 (the `then → <destination>` row and the absent loose line for a waiting note) is incD3's already-delivered drawing (`rail_rows` in incD3's graph), and incD4's slice unit 6 lists it again as its change — two increments own one drawing rule, and an incD4 re-implementation can regress incD3's row. | 01-requirements.md:395-401, :503; incD3/graph-proto-D3.cw.md:180-189; interfaces.md:38-45 | Trace LLR-5537.4 to incD3's node and drop it from incD4's slice (incD4 may assert it in AT-5535), or say incD4 changes only the colours there. |
| E3-incD4-19 | design-gap | MINOR | I-D2-2 lists incD4 as a user ("the counts by chosen destination"), but `head_counts` tests `chosen is not None` — a second definition of the `+ new project` sentinel beside `NEW_KEY` / `_key`, which the batch pins as the one identity. | interfaces.md:33-36; graph-proto-D4.cw.md:48-55; app.py:1718-1723, :1356-1358 | Have `head_counts` compare `_key(chosen) == NEW_KEY` (which is also exactly "loose"), or drop incD4 from I-D2-2's users. |

## Runs

Environment (the version the commission pins):

```
$ /home/javierg/github/taskboard/.venv/bin/python -c "import sys, textual; from importlib.metadata import version; print('python', sys.version.split()[0], '| textual', textual.__version__, '| rich', version('rich'))"
python 3.14.10 | textual 8.2.8 | rich 15.0.0
```

**Run 1 — the examples recompute.** The script sets `HOME` to a temp folder itself; run from the
snapshot's root:

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
    .dev-flow/2026-12-11-batch-02/incD4/examples/compute_examples.py > /tmp/d4_recompute.json
exit=0
$ diff (deep walk of the two JSON trees) -> no difference
compared
```

Every age, row text, rule, header line and span in `examples.json` reproduces exactly. The findings
E3-incD4-2 / -9 / -14 are about the *rules* the script mirrors, not about a stale file.

**Run 2 — probe 1** (`/home/javierg/.hermes/cache/scratch/e3_incD4_probe.py`, run as
`HOME=$(mktemp -d) …/python <probe> "$PWD"`):

```
== R2 age ladder (the script's rule) ==
        0 s -> 'just now'
       30 s -> 'just now'
       59 s -> 'just now'
       60 s -> '1 min'
       90 s -> '2 min'
      150 s -> '2 min'
      210 s -> '4 min'
     3540 s -> '59 min'
     3599 s -> '1 h'
     3600 s -> '1 h'
    86399 s -> '1 day'
    86400 s -> '1 day'
   129600 s -> '2 days'
   216000 s -> '2 days'
   604800 s -> '7 days'
  half-up 150s would be 3 min ; half-even: 2 min
  half-up 210s would be 4 min ; half-even: 4 min
== R3 a non-ASCII title: char length vs UTF-8 bytes ==
  'Arreglar el botón'  len=17  bytes=18  _byte_offsets[-1]=18
  the example rule (spans [0, len(line))) gives end 17; the map is BYTE offsets
== R4 the example URL regex vs the whitespace token ==
  'foohttps://x.com/a'
     note_urls-style tokens: []
     example regex spans:    [(3, 18)]
  'ver https://x.com/a(b) hoy'
     note_urls-style tokens: ['https://x.com/a(b)']
     example regex spans:    [(4, 19)]
  'ver https://x.com, hoy'
     note_urls-style tokens: ['https://x.com,']
     example regex spans:    [(4, 18)]
  'ver https://portal.example.com/login hoy'
     note_urls-style tokens: ['https://portal.example.com/login']
     example regex spans:    [(4, 36)]
== R5 the head's N: note_count vs the rail's notes ==
  'a'                          note_count=1  len(rail_notes)=1
  'a\n____\n'                  note_count=2  len(rail_notes)=1
  'a\n____\n\n____\nb'         note_count=2  len(rail_notes)=2
  'a\n____'                    note_count=1  len(rail_notes)=1
== R6 the 604 800 s stamp on a live clock (pilot route) ==
  at=2026-12-04T20:24:36  now=2026-12-11T20:24:36  kept=False
  at 604 799 s ago -> kept=True
== R7 the key row with alt+r between alt+o and alt+n ==
  width 194: 'alt+d dump   alt+o other   alt+r recent   alt+n new project   alt+a review   alt+i image   alt+u undo   ctrl+v paste   ctrl+c copy   esc close'
  width 116: 'alt+d dump   alt+o other   alt+r recent   alt+n new project   alt+a review   alt+i   alt+u   ctrl+v   ctrl+c   esc'
  width 78: 'alt+d   alt+o   alt+r   alt+n   alt+a   alt+i   alt+u   ctrl+v   ctrl+c   esc'
  the graph's claimed row: 'alt+d dump   alt+o other   alt+r recent   alt+n new project'
== R8 a record's unbounded title: cost per paint and the newline it carries ==
  building + truncating a 2 MB title row: 0.718 s, 48 cells kept
  a title with newlines -> the Text holds 2 extra line breaks
== R9 TextArea._highlights is keyed by row: update() replaces the pen's list ==
  {0: pen} .update({0: pad}) -> {0: [('pad.url', 0, 9)]}
== R10 the unreadable-suffix head width ==
   51 cells: 'CAPTURE  11 notes · 6 to file · 1 waiting · 4 loose'
   71 cells: 'CAPTURE  0 notes · 0 to file · 0 waiting · 0 loose · 12 boards not read'
```

(R9 is the dict semantics `InkArea._build_highlight_map` relies on, not Textual's paint.)

**Run 3 — probe 2** (`…/e3_incD4_probe2.py`): the first-line rule and the wait detector.

```
== the first-line rule: raw blank (incD4's definition) vs the shipped title rule ==
  first line '::b:: ::': visible=''  incD4 raw rule picks row 0  shipped note_task title='la línea de verdad'
  first line '   ': visible='   '  incD4 raw rule picks row 1  shipped note_task title='la línea de verdad'
  first line '\x07': visible='\x07'  incD4 raw rule picks row 0  shipped note_task title='la línea de verdad'
== is_wait (the example) vs wait_target (I-D3-1: wait + one space or one colon) ==
  'wait'             example is_wait=True  wait_target=None
  'wait '            example is_wait=True  wait_target=''
  'wait:'            example is_wait=True  wait_target=''
  ' wait @maria'     example is_wait=True  wait_target='@maria'
  'waiting @maria'   example is_wait=False wait_target=None
  'WAIT: pay'        example is_wait=True  wait_target=' pay'
== a wait-styled first line vs note_task ==
  note text 'wait @maria\nla nota' -> title 'wait @maria' notes 'la nota'
== the checked example rows are ASCII (so len()==bytes) ==
  'Arreglar el login'                           len= 17 bytes= 17
  'ver https://portal.example.com/login hoy'    len= 40 bytes= 40
  'wait @maria'                                 len= 11 bytes= 11
  'Confirmar el presupuesto'                    len= 24 bytes= 24
  'wait @maria https://hint.example/w'          len= 34 bytes= 34
  'https://api.example.com/docs'                len= 28 bytes= 28
```

(`wait_target` does not exist on this tree — incD3 is not built — so the column is the pinned rule of
I-D3-1 / incD3's graph: `wait`, any case, then one space or one colon, leading spaces ignored.)

**Run 4 — probe 3** (`…/e3_incD4_probe3.py`): the example's own `pad_spans` over the three hostile
rows, and the span count `pad_highlights` would produce.

```
a hostile pad: 1000 notes, 2,005,999 chars
  pad_highlights -> 1,000 spanned rows, 2,000,000 styled cells per keystroke
  scaled to the 8 MB store cap: ~7,976,075 styled cells
  a Spanish title via the example's pad_spans: [[0, 17, 'pad.title']]  (bytes: 18 )
  pen + URL line via pad_spans: [[11, 30, 'pad.url']]
  and the pen's own map for that row: [(5, 11, 'pen.mark'), (11, 30, 'pen.blue'), (30, 33, 'pen.mark')]
```

**Read-and-run checks that came out clean** (claims, with where they rest):

- `capture_head`'s only caller is `_paint` (`app.py:1777`); `rail_rows`' only caller is `_paint`
  (`app.py:1779`); no test calls either by name (`grep -rn "rail_rows(\|capture_head(" tests/` →
  only a docstring at `tests/test_capture_view.py:703`), so the signature changes are internal.
- `alt+r` is free: `grep -n "alt+r" taskboard/*.py` → no hit; the key row is drawn from
  `CAPTURE_KEYS` and the seat is `CaptureView.BINDINGS` (`app.py:1352-1354`, `:1582-1592`).
- TC-4631 needs no re-baselining: it asserts painted cells only (`tests/test_capture_view.py:1981-1992`),
  never the map, and R-E1-47 keeps `#60a5fa` on the `x` cell.
- TC-4448's "no map entry on the divider row" (`tests/test_capture_view.py:678`) holds if
  `pad_highlights` skips dividers, which the graph's func says.
- The added list's cursor mark is `render_added_list(rows, self.sel, …)`'s `▶` (`views.py:10135`,
  `app.py:1061-1069`), and `AddedRow` carries `board` and `task` (`views.py:9955-9961`), so
  `(str(row.board.path), row.task.id)` is a comparable target.
- Safety of the record's `board`: the graph uses it only as a string to compare
  (`graph-proto-D4.cw.md:146`); `AddedList.action_jump` opens `self.ids[r.lane]` (a registry id),
  never the record's path (`app.py:1095-1100`). I read this; I could not *run* it, because
  `action_recent` and `AddedList(target=…)` do not exist on this tree.
- `Project`'s colour attribute is `color` (`models.py:924-929`), which is what a
  `{id: (name, colour)}` map must read; `HEX` holds every tone the examples quote
  (`views.py:45-73`).

## checks not run, and why

- **pytest / GREEN**: no incD4 code exists on this tree; the layer-0 tests cannot run and a suite
  run would only exercise the base. The layer-0 expectations were checked against the example
  script's own helpers and the shipped functions they import, never against an implementation.
- **The six ATs and the pilot TCs** (painted cells, `alt+r`, the Added list's cursor, typing): they
  need the built increment and a live TUI (`app.run_test`), which the code-free snapshot cannot give.
- **The 99x30 / 100x30 boundary and the block's vertical fit**: read from the CSS only
  (`#cap-rail-box { width: 50 }`, `padding: 0 1`, `-narrow` at `< 100`, `app.py:1594-1607`,
  `:1633-1661`); no pilot was run, so I cannot say whether the block is visible when the notes fill
  the rail at a 30-row terminal.
- **Textual's per-row style composition** (whether `pad.title_bold`'s bold survives the pen's colour
  span and whether an additive merge paints as I read it): read from `TextArea._highlights`' shape
  and Rich's span order; not run.
- **`Text.truncate`'s cell-vs-character counting** on wide glyphs (the 48-cell row rule): not run;
  every example row is ASCII, so the sample cannot decide it.
- **The colour-budget and view-survival suites** the 02 doc mentions (`test_colour_budget*.py`,
  `test_view_survival.py`): read the note, not run — the new `pad.*` names live in the pad's private
  theme, but that is an inference, not a run.
- **The per-keystroke cost of `_paint`'s new projects map** (a dict over every readable board's
  projects, rebuilt on each paint): read, not measured.
- **The Windows checklist (R-E1-2)**: this increment touches no platform path (§8 says so); nothing
  to fake.
- **git** (base commit, branch, the incD3 tree incD4 will build on): not run, per the brief.

## verdict: 0 BLOCKER, 8 MAJOR, 11 MINOR
