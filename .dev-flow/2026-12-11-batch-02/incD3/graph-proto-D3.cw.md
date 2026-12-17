# Code-Wire prototype — incD3 (inbox.py, app.py) — the wait state, its rail lines and the blocked task

Only the differences from `graph-baseline-D3.cw.md`. TODAY Friday 2026-12-11; every computed value
(day counts, `<Mon D>`, rail rows, header, `then →` rows) is in `incD3/examples/examples.json`,
produced by `examples/compute_examples.py` (the `then →` rows from Fixture F's own suggestions, on
the pad's MIXED project+task list through `suggest_all`, E3-incD3-2 and R-E5-5). The rulings applied
are R-E1-11 … R-E1-15, R-E1-31, R-E1-33 … R-E1-39, the E3 rulings R-E3-3 (the record is read
leniently), R-E3-4 (`blocked_before`) and R-E3-5 (the undo notices are incD2's), and the E5 rulings
R-E5-5 (the `then →` rows as the pad draws them) and E5-D3-2/.5/.8 (the date forms, the record's
keys, the read-side cap).

> `CaptureView.action_other` (`app.py:2022`) is unchanged: it already moves the choice and repaints,
> so a waiting note's `alt+o` shows in the `then →` row (LLR-5523.7, the `rail_rows` examples
> below). `note_task` / `_task_fields` are unchanged too: the shipped title rule already keeps a
> first-line wait line out of the notes (R-E1-36).
> `CaptureView.action_undo` is incD2's node and is not in this map (R-E3-5): every undo path and
> R-E1-31's one wording are incD2's; the shipped test that pins the old wording is re-baselined
> there. incD3 requires the text (LLR-5526.2) and changes nothing in `action_undo`.
> `Inbox._commit`'s fallback state (`inbox.py:583-585`) gains `wait_seen` so `_shape` always reads a
> map; the wait bookkeeping itself sits in `write_pad` (the union's pad is the one that counts).

## Nodes

wait_target
req: HLR-5521, LLR-5521.1, LLR-5521.5, LLR-5521.6
in: str line
out: str? rest
func: NEW: the rest of a wait line, or `None`; leading spaces ignored, then `wait` in any case and one space or one colon, controls removed, outer space stripped
module: taskboard/inbox.py
examples: (TC-5781) line `  wait @maria` → rest `@maria`
examples: (TC-5781) line `Wait: the quote from the vendor` → rest `the quote from the vendor`
examples: (TC-5785) line `wait: pay\x07 now` → rest `pay now`
examples: (TC-5809) line `waiting @maria` → rest `None`

wait_of
req: HLR-5521, LLR-5521.2, LLR-5521.3, LLR-5521.4
in: str text
out: tuple(str line, str who)? wait
func: NEW: the note's first wait line in line order — cleaned as `<wait key>` holds it (control characters and leading spaces removed) — and its `<who>` (the first `@handle` of the rest, else the rest itself) in one pair, or `None` when no line waits
module: taskboard/inbox.py
examples: (TC-5782) text `Confirmar el presupuesto\nwait ask @maria, now` → pair line `wait ask @maria, now` who `@maria`
examples: (TC-5783) text `Wait: the quote from the vendor` → pair who `the quote from the vendor`
examples: (TC-5784) text `a\nwait @maria\nwait @dan` → pair who `@maria`
examples: (TC-5809) text `Comprar un regalo\npara mi sobrina` → pair `None`

wait_key
req: HLR-5524, LLR-5524.2, LLR-5524.4
in: str text
out: str? key
func: NEW: the note's `<wait key>` — the title line, a newline, then `wait_of`'s cleaned wait line — or `None` when it does not wait; the one builder both `_paint`'s lookup and `write_pad` call (E3-incD3-6), so two notes with the same title and wait line share one key
module: taskboard/inbox.py
examples: (TC-5797) text `Confirmar el presupuesto\nwait @maria` → key `Confirmar el presupuesto\nwait @maria`
examples: (TC-5797) text `wait @maria\nmañana` → key `wait @maria\nwait @maria` (the same key as `wait @maria\nluego`, accepted)
examples: (TC-5809) text `Comprar un regalo\npara mi sobrina` → key `None`

wait_since_label
req: HLR-5523, HLR-5524, LLR-5524.1, LLR-5524.3, LLR-5524.10
in: date first_seen; date today
out: str label
func: NEW: the pure `since <Mon D> (<N> day|days)` label; `<Mon D>` from `views.GRID_MONTHS`, `<N>` the whole days, a `first_seen` after `today` read as `today` (R-E1-38); `_paint` calls it and the rail composes `⧗ waiting on <who> · ` with it (E3-incD3-3)
module: taskboard/inbox.py
examples: (TC-5796) first_seen `2026-12-09`, today `2026-12-11` → label `since Dec 9 (2 days)`
examples: (TC-5803) first_seen `2026-12-11` → label `since Dec 11 (0 days)`
examples: (TC-5812) first_seen `2026-12-20` → label `since Dec 11 (0 days)`

Inbox.__init__
req: HLR-5524, LLR-5524.1, LLR-5524.10
in: Inbox self; Path path
out: None
func: CHANGED: also sets `self.wait_seen = {}`, the map from each wait key to the ISO date it was first seen
module: taskboard/inbox.py
examples: (AT-5523) a fresh `Inbox(home / "inbox.json")` → wait_seen `{}`

Inbox._hold
req: HLR-5524, LLR-5524.1
in: Inbox self; dict state
out: None
func: CHANGED: also takes `state["wait_seen"]` into a copy, so the map the file holds survives a refresh
module: taskboard/inbox.py
examples: (AT-5523) state wait_seen `{"Confirmar el presupuesto\nwait @maria": "2026-12-09"}` → self.wait_seen holds the key at `2026-12-09`

Inbox._parse
req: HLR-5524, LLR-5524.5, LLR-5524.6, LLR-5524.7, LLR-5524.8
in: bytes data
out: dict? state
func: CHANGED: also reads `wait_seen` leniently — absent or not an object reads `{}`; an entry whose value is not a `str` the date parser reads is dropped (`isinstance(value, str)` before `date.fromisoformat`, E3-incD3-7; the parser's basic `20261128` and ISO-week `2026-W48-6` forms are kept as written, E5-D3-2), the others kept; more than 1,000 entries reads `{}` (the cap is the reader's, E5-D3-8)
module: taskboard/inbox.py
examples: (TC-5801) data `{"pad": "a"}` → wait_seen `{}`
examples: (TC-5802) `"wait_seen": 7`, `[]` and `"x"` → wait_seen `{}`
examples: (TC-5803) `{"k": "9 Dec", "j": "2026-11-28"}` → wait_seen keeps `j` at `2026-11-28` and drops `k`
examples: (examples.json `date_forms`) `"20261128"` and `"2026-W48-6"` → kept as written, read as `2026-11-28`, the rail `since Nov 28 (13 days)`

Inbox._shape
req: HLR-5524, LLR-5524.9
in: dict state
out: str text
func: CHANGED: also writes `wait_seen` after `divider_notice`, only when the map holds an entry; a state with no map shapes as today
module: taskboard/inbox.py
examples: (TC-5797) wait_seen `{"Confirmar el presupuesto\nwait @maria": "2026-12-11"}` → the text holds `"wait_seen"` with that key at `2026-12-11`
examples: (TC-5805) wait_seen `{}` → the text holds no `wait_seen`

Inbox.write_pad
req: HLR-5524, LLR-5524.2, LLR-5524.4, LLR-5524.9
in: Inbox self; str pad; dict? record = None; dict? drop = None
out: WriteResult result
func: CHANGED: against the pad the write leaves (the union included), records today for each waiting note's new key and drops every entry whose key no waiting note holds; the count and the key are uncapped — the 1,000-entry cap is the reader's (E5-D3-8, backlog)
module: taskboard/inbox.py
examples: (TC-5797) a fresh store, pad `Confirmar el presupuesto\nwait @maria` → the file's wait_seen holds that key at `2026-12-11`
examples: (TC-5797) the same pad written again → the key keeps `2026-12-11`
examples: (TC-5799) two waiting notes, then a write without the first → its entry is gone and the second's stays

dump_note
req: HLR-5525, LLR-5525.1, LLR-5525.3
in: DumpTarget target; str? project_id; str? new_name; str note; Path folder; str project_name = ""
out: DumpOutcome outcome
func: CHANGED: reads whether the note waits through `wait_of` once and passes `bool waits` into the task build on both paths, so a waiting note's task is `blocked` on (E3-incD3-11)
module: taskboard/inbox.py
examples: (TC-5806) note `Confirmar el presupuesto\nwait @maria` into `Eval harness` → the new task reads `blocked` `true`
examples: (TC-5808) note `Pintar las paredes\nantes del viernes` → the new task reads `blocked` `false`

_dump_open
req: HLR-5525, LLR-5525.1, LLR-5525.3
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder; bool waits
out: DumpOutcome outcome
func: CHANGED: `Task(..., blocked=waits)`; a first-line wait line stays the title and is not repeated into the notes (R-E1-36)
module: taskboard/inbox.py
examples: (TC-5806) the open board's `Eval harness` → the task's `blocked` is `true`, its notes hold `wait @maria`
examples: (TC-5806) note `wait @maria\nmañana` → title `wait @maria`, notes `mañana`

_dump_other
req: HLR-5525, LLR-5525.1, LLR-5525.3
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder; bool waits
out: DumpOutcome outcome
func: CHANGED: the same `Task(..., blocked=waits)` under the other board's lock, so both paths block a waiting note
module: taskboard/inbox.py
examples: (TC-5806) fixture S's `S/a/board.json` → the new task reads `blocked` `true` and `notes` `wait @maria`

append_note
req: HLR-5525, LLR-5525.2
in: DumpTarget target; str task_id; str note; Path folder
out: object outcome
func: incD2's append entry point (its own map carries the signature); this map adds one line — the target task reads `blocked` on when the note waits, and the append record keeps its prior state as `blocked_before` (R-E3-4; `undo_append` restores it, LLR-5525.4)
module: taskboard/inbox.py
examples: (TC-5807) the open task `Question bank` and a waiting note → the task's `blocked` reads `true`, its notes end with the appended block, no task added
examples: (TC-5815) that task's `blocked_before` is `false` → `undo_append` leaves it `blocked` `false` again

entry_for
req: HLR-5526, LLR-5526.1
in: DumpOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: CHANGED: the record also keeps the filed task's pre-filing `blocked` state as `blocked_before` — only when the note waits (`wait_of(note)` is not None), in `DUMPED`'s written order after `images`/`urls`, so a plain dump's record stays the nine keys (E5-D3-5, R-E3-3, R-E3-4)
module: taskboard/inbox.py
examples: (TC-5813) a waiting note's filing, the task the filing created → the entry holds `"blocked_before"` `False`, the tenth key: ten keys, `[str,str,str,str,str,str,str,bool,list,bool]` (examples.json `undo_entry`)
examples: (TC-4583) a plain dump's entry → the nine keys `at, kind, text, task, title, board, project, new_project, images`, `[str,str,str,str,str,str,str,bool,list]` (re-baselined by incD2 at `c7ecc56`)

Inbox._entry
req: HLR-5526, LLR-5526.1
in: object item
out: dict? entry
func: CHANGED: also reads the optional `blocked_before` (I-D2-1's record; `kind`, `appended`, `urls` are incD2's) — absent reads `False` (a record written before the field), a boolean is kept, any other value makes the entry not well formed (R-E3-3)
module: taskboard/inbox.py
examples: (AT-5527) an entry written before the field, with no `blocked_before` → the entry is kept, `blocked_before` `False`
examples: (AT-5527) an entry with `"blocked_before": 7` → entry `None`

_unchanged
req: HLR-5526, LLR-5526.1
in: Board board; Task task; dict entry; str title; str notes
out: bool same
func: CHANGED: the expected task carries `blocked = entry.get("blocked_before") is False and wait_of(entry["text"]) is not None` — the state the filing wrote — so a filed blocked task equals its own record, and an eight-key record still compares with `blocked` off (R-E3-3, R-E3-4)
module: taskboard/inbox.py
examples: (TC-5813) task blocked `true`, entry with `blocked_before` `false` and a waiting text → same `True`
examples: (TC-5813) a task the old filing left unblocked with an eight-key entry → the ruled check compares `blocked` off and answers `True`
examples: (TC-5813) task blocked `true`, the shipped expected task (blocked off) → same `False`

CaptureView.BINDINGS
req: HLR-5522, LLR-5522.1, LLR-5522.2, LLR-5522.4, LLR-5522.5
in: none
out: list bindings
func: CHANGED: adds `Binding("alt+w", "wait", "", priority=True)`; the other eleven entries stay, and `CAPTURE_KEYS` keeps its nine
module: taskboard/app.py
examples: (TC-5790) the list → twelve entries, one of them `alt+w`
examples: (TC-5790) the key row at `118` columns → `CAPTURE_KEYS` nine entries, no `alt+w`

CaptureView.action_wait
req: HLR-5522, LLR-5522.1, LLR-5522.2, LLR-5522.3, LLR-5522.4
in: CaptureView self
out: None
func: NEW: with the name field open it does nothing; no note under the cursor → `No note under the cursor.`; a note that already waits → `This note already waits.` and no change; else a `\nwait ` line after the note's last non-blank line, the cursor after it
module: taskboard/app.py
examples: (TC-5786) pad `Pintar las paredes\nantes del viernes`, cursor in the note → the pad ends `\nwait ` and the cursor sits at `2` `5`
examples: (TC-5787) pad `Confirmar el presupuesto\nwait @maria` → the pad is byte-identical and the notice reads `This note already waits.`
examples: (TC-5789) an empty pad → `No note under the cursor.`

RailNote
req: HLR-5523, LLR-5523.1
in: str title; int images; list? options; object? chosen; list hits; tuple? wait = None
out: RailNote note
func: CHANGED: a `wait` field, defaulted so existing callers keep, carrying `<who>` and `wait_since_label`'s label (`since <Mon D> (<N> day|days)`); the rail draws `⧗ waiting on <who> · <label>` when set
module: taskboard/app.py
examples: (AT-5521) a note waiting on `@maria` since `2026-12-09` → wait `("@maria", "since Dec 9 (2 days)")`

capture_head
req: HLR-5523, LLR-5523.4
in: int count; int unread; int width; int waiting = 0
out: Text head
func: CHANGED: adds ` · <W> waiting` directly after the note count, only when W > 0; the unread suffix keeps its shipped place
module: taskboard/app.py
examples: (TC-5794) count `1` unread `0` width `116` waiting `1` → head `CAPTURE  1 note · 1 waiting · suggestions read every board`
examples: (TC-5794) waiting `0` → head `CAPTURE  1 note · suggestions read every board`

rail_rows
req: HLR-5523, LLR-5523.1, LLR-5523.2, LLR-5523.3, LLR-5523.5, LLR-5523.6, LLR-5523.7
in: list notes; int? cur; int width; bool wide; int dumped
out: Text rows
func: CHANGED: a waiting note draws `⧗ waiting on <who> · since <Mon D> (<N> day|days)` in the `soon` tone where its `→` row would be (cut to the width), no destination row, and a dim `then → <destination>` row where its `why` row would be
module: taskboard/app.py
examples: (TC-5791) waiting on `@maria` since `2026-12-09`, width `48`, cursor on another note → row `   ⧗ waiting on @maria · since Dec 9 (2 days)`
examples: (TC-5795) who `the signed quote from the vendor, with the taxes already included` → row `   ⧗ waiting on the signed quote from the vendo…`
examples: (TC-5810) fixture F's `N1` + `\nwait @maria`, the pad's mixed list (R-E5-5): the chosen open task `Question bank` → row `   then → add to: Question bank · Eval harness …` (48 cells, the destination cut)
examples: (TC-5810) the cursor on that note → row `▌  then → add to: Question bank · Eval harness …`
examples: (TC-5811) after one `alt+o` the destination is the project `Eval harness` of board `Client A` → row `   then → Eval harness · Client A ▰▰▰`; after a second, the open task `Pilot rollout` → row `   then → add to: Steering committee · Pilot ro…`; the third wraps back to the first option

CaptureView._paint
req: HLR-5523, HLR-5524, LLR-5523.4, LLR-5524.1, LLR-5524.3, LLR-5524.10
in: CaptureView self
out: None
func: CHANGED: gives each RailNote its wait pair from `wait_of`, `wait_key` (the store lookup) and `wait_since_label(first_seen, today)` (no entry, or an entry after today, reads as today) and passes the waiting count to `capture_head` (E3-incD3-3, E3-incD3-6)
module: taskboard/app.py
examples: (AT-5521) a store whose wait_seen maps the note to `2026-12-09` → the rail row `since Dec 9 (2 days)`, the head `2 notes` `1 waiting`
examples: (TC-5812) an entry `2026-12-20` → the row `since Dec 11 (0 days)`

## Entities

[Data: Inbox.wait_seen]
in: dict[str, str]
desc: each wait key (the title line, a newline, the wait line) to the ISO date it was first seen; absent when it holds nothing, read at most 1,000 entries (the cap is the reader's; the writer is uncapped, E5-D3-8)
sequence:
  padWrite: Inbox._parse → Inbox.write_pad wins → Inbox._shape

[Data: RailNote.wait]
in: tuple[str, str]?
desc: the wait pair one rail block draws: `<who>` and `wait_since_label`'s `since <Mon D> (<N> day|days)` label

[Interface: CaptureView.BINDINGS]
desc: the pad's priority keys; `alt+w` is the new one
offers: (TC-5786) "alt+w wait" → CaptureView.action_wait

## Edges

dump_note ──▶ wait_of
append_note ──▶ wait_of
CaptureView.action_wait ──▶ wait_of
CaptureView._paint ──▶ wait_of
CaptureView._paint ──▶ wait_key
CaptureView._paint ──▶ wait_since_label
Inbox.write_pad ──▶ wait_key
wait_key ──▶ wait_of
Inbox._parse ──▶ [Data: Inbox.wait_seen]
[Data: Inbox.wait_seen] ──▶ Inbox._hold
[Data: Inbox.wait_seen] ──▶ Inbox._shape
Inbox.write_pad ──▶ [Data: Inbox.wait_seen]
[Data: Inbox.wait_seen] ──▶ CaptureView._paint
CaptureView._paint ──▶ RailNote
CaptureView._paint ──▶ capture_head
CaptureView._paint ──▶ rail_rows
RailNote ──▶ rail_rows
undo_dump ──▶ _unchanged
_unchanged ──▶ wait_of
_unchanged ──▶ entry_for
when: incD2's `undo_dump` calls it (R-E3-5; the caller is not incD3's node), an entry with no `blocked_before` reads off, so a record written before the field still compares
