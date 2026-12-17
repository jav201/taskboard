# Code-Wire baseline — incD3 — the waiting slice as the code stands at `770eb64`

The code incD3 touches, as it stands on the base (incD3 not yet merged): the inbox store's read
and write path, the dump and its undo record, and the pad's head, rail and choice. The reusable
seats the new code builds on (`note_at`, `note_task`, `action_other`, `action_undo`) are included
because the waiting lines are drawn and undone through them. TODAY Friday 2026-12-11.

## Nodes

note_at
req: LLR-5522.4
in: str text; int row
out: Part? part
func: the note part holding `row`, a divider row belonging to the note directly above it; `None` for a row with no note above it or outside the pad
module: taskboard/inbox.py
examples: (TC-5789) text `____\nb` row `0` → part `None`

note_task
req: LLR-5525.1
in: str text
out: NoteTask notetask
func: the note read as a task: the visible text of its first non-image, non-blank line as the title, every other line as the notes, the image names once each
module: taskboard/inbox.py
examples: (TC-5806) text `Confirmar el presupuesto\nwait @maria` → title `Confirmar el presupuesto` notes `wait @maria`

Inbox.__init__
req: LLR-5524.1
in: Inbox self; Path path
out: None
func: sets the path, the images folder, `pad` `""`, `dumped` `[]`, `pending` `[]`, `divider_notice` False, `load_report` `{}` and `_stamp` `None`; no wait map today
module: taskboard/inbox.py
examples: (AT-5523) a fresh `Inbox(home / "inbox.json")` → pad `""` dumped `[]`

Inbox._hold
req: LLR-5524.1
in: Inbox self; dict state
out: None
func: takes the parsed state into the object: `pad`, a copy of `dumped`, `divider_notice`; nothing else is kept today
module: taskboard/inbox.py
examples: (AT-5523) state pad `Pintar las paredes` → self.pad `Pintar las paredes`

Inbox._parse
req: LLR-5524.5
in: bytes data
out: dict? state
func: the capped bytes parsed into `{"pad", "dumped", "divider_notice"}`, or `None` when unparseable or over the size cap; a hostile `dumped` entry is dropped, a non-bool `divider_notice` reads False
module: taskboard/inbox.py
examples: (AT-5525) data `{"pad": "a"}` → state `{"pad": "a", "dumped": [], "divider_notice": False}`, no `wait_seen`

Inbox._shape
req: LLR-5524.9
in: dict state
out: str text
func: the store text: `version` 1, `pad`, `dumped` in the record's key order, then `divider_notice` only when true
module: taskboard/inbox.py
examples: (TC-5805) state pad `a`, no records, notice False → text `{"version": 1, "pad": "a", "dumped": []}`

Inbox.write_pad
req: LLR-5524.2
in: Inbox self; str pad; dict? record = None; dict? drop = None
out: WriteResult result
func: the one pad write: verbatim when the file is unchanged, else a note-level union with the fresh pad; a record removes its note and appends the entry, a drop restores the note; then prune, cap, atomic write
module: taskboard/inbox.py
examples: (AT-5523) pad `Confirmar el presupuesto\nwait @maria` on a fresh store → written True, the file holds that pad

dump_note
req: LLR-5525.1
in: DumpTarget target; str? project_id; str? new_name; str note; Path folder; str project_name = ""
out: DumpOutcome outcome
func: dumps one note into a project as a new task through the open board or another board; title and notes from `_task_fields`; the task's `blocked` keeps its default off
module: taskboard/inbox.py
examples: (TC-5806) note `Confirmar el presupuesto\nwait @maria` into `Eval harness` → the new task reads `blocked` `false`

_dump_open
req: LLR-5525.1
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into the open board: image copies first, the task built as `Task(title, project_id, phase, notes, images, id)`, `live.add_task`, the pad copies dropped
module: taskboard/inbox.py
examples: (TC-5806) the open board's `Eval harness` → a task whose `blocked` is `false`

_dump_other
req: LLR-5525.1
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into another board under its lock, with the stamp checks, `save_atomic` and a history line; the same `Task` build as the open path
module: taskboard/inbox.py
examples: (TC-5806) fixture S's `S/a/board.json`, `live` `None` → a task whose `blocked` is `false`

entry_for
req: LLR-5526.1
in: DumpOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: the store record of one dump in the shipped key order: `at`, `text`, `task`, `title`, `board`, `project`, `new_project`, `images`; today it drops nothing of the task's state
module: taskboard/inbox.py
examples: (TC-5813) a waiting note's outcome with the task blocked `true` → the entry holds `at`, `text`, `task`, `title`, `board`, `project`, `new_project`, `images`, no `blocked`

Inbox._entry
req: LLR-5526.1
in: object item
out: dict? entry
func: one stored record rebuilt in the key order, or `None` unless every field is there with its exact type and the task id and image names pass their rules
module: taskboard/inbox.py
examples: (AT-5527) an entry missing `blocked` in a store written before that field → the entry is kept

_unchanged
req: LLR-5526.1
in: Board board; Task task; dict entry; str title; str notes
out: bool same
func: whether the task is the whole record the dump wrote: every field at its default except title, project, phase, notes, images, id and created — `blocked` compared at its default off
module: taskboard/inbox.py
examples: (TC-5813) a filed task with `blocked` `true` and the same fields → same `false`

undo_dump
req: LLR-5526.2
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome
func: undoes one dump: the entry re-shaped, the task looked up and checked, removed and saved; the image files moved back; `gone` for a task no longer there, with the note's text returned
module: taskboard/inbox.py
examples: (AT-5527) an entry whose task was deleted → state `gone`, the note's text returned

capture_head
req: LLR-5523.4
in: int count; int unread; int width
out: Text head
func: the head row `CAPTURE  <N> notes · suggestions read every board`, plus ` · <M> boards not read` when a board was unread, cut to the width; no waiting count today
module: taskboard/app.py
examples: (TC-4409) count `3` unread `0` width `116` → head `CAPTURE  3 notes · suggestions read every board`

rail_rows
req: LLR-5523.1
in: list notes; int? cur; int width; bool wide; int dumped
out: Text rows
func: the rail: per note a title row, its `→` destination row and its reason row (`why`, `weak:` or `no project shares a word`), the `or` row on the cursor's note, a spacer when wide, the `✓ dumped` row last
module: taskboard/app.py
examples: (TC-4409) three non-waiting notes at width `48` → each block holds a `→ ` row and a `    why ` row

RailNote
req: LLR-5523.1
in: str title; int images; list? options; object? chosen; list hits
out: RailNote note
func: one note as the rail paints it: title, image count, the option list, the chosen option, the hits; no wait field, so `rail_rows` has nothing to draw for a wait line
module: taskboard/app.py
examples: (TC-4409) a note titled `Pintar las paredes` with one hit → RailNote(title `Pintar las paredes`, images `0`)

CaptureView.BINDINGS
req: LLR-5522.1
in: none
out: list bindings
func: the pad's priority bindings: escape, `ctrl+v`, `ctrl+c`, `alt+d`, `alt+o`, `alt+n`, tab, `alt+a`, `alt+i`, `alt+u`, `alt+l`; no `alt+w`
module: taskboard/app.py
examples: (TC-5790) the list → eleven entries, none of them `alt+w`

CaptureView._paint
req: LLR-5523.4
in: CaptureView self
out: None
func: builds one RailNote per note, paints the head through `capture_head`, the rail through `rail_rows`, the key row, and shows the divider notice once
module: taskboard/app.py
examples: (AT-5521) a pad of two notes at width `118` → the head reads `CAPTURE  2 notes · suggestions read every board`, no `waiting`

CaptureView.action_dump
req: LLR-5525.1
in: CaptureView self
out: None
func: `alt+d`: the cursor's note through `note_at`, the shipped `No note under the cursor.` refusal, then `dump_part`
module: taskboard/app.py
examples: (AT-5524) an empty pad → `No note under the cursor.`

CaptureView._dump
req: LLR-5526.1
in: CaptureView self; part part; Path path; str board; str? project_id; str? new_name; bool quiet; str project_name = ""; bool rebuild = True
out: bool ok
func: one note into one task: `dump_note`, the note's removal from the pad, `entry_for`, the store write with the record, the toast, the repaint
module: taskboard/app.py
examples: (AT-5527) a waiting note filed into a project → the board gains a task and the store gains its record

CaptureView.action_other
req: LLR-5523.7
in: CaptureView self
out: None
func: `alt+o`: the cursor's note's chosen option moves to the next one, wrapping after the last, then repaints; the choice is kept per note text
module: taskboard/app.py
examples: (TC-5811) a note whose options are two projects and the first chosen → the choice moves to the second

CaptureView.action_undo
req: LLR-5526.2
in: CaptureView self
out: None
func: `alt+u`: the newest kept record, its board through the lanes, `undo_dump`, the note back through `with_note` and the store write with `drop`; `gone` says `<title> is no longer on <board>: the note is back in the pad.`
module: taskboard/app.py
examples: (AT-5527) a record whose task is gone → the note is back in the pad with the shipped `is no longer on` notice

## Entities

[Data: Inbox.pad]
desc: the pad's text as the store holds it, written only through `write_pad`

[Data: Inbox.dumped]
desc: the kept dump records, oldest first, pruned to seven days; the undo reads the last

[Data: CaptureView.choice]
desc: the chosen option's identity per note text, moved by `alt+o` and read by `_paint`

## Edges

CaptureView._paint ──▶ RailNote
CaptureView._paint ──▶ capture_head
CaptureView._paint ──▶ rail_rows
[Data: CaptureView.choice] ──▶ CaptureView._paint
CaptureView.action_dump ──▶ note_at
CaptureView.action_dump ──▶ CaptureView._dump
CaptureView._dump ──▶ dump_note
CaptureView._dump ──▶ entry_for
[Data: Inbox.pad] ──▶ CaptureView._paint
CaptureView.action_undo ──▶ undo_dump
undo_dump ──▶ _unchanged
dump_note ──▶ note_task
Inbox._parse ──▶ Inbox._hold
Inbox.write_pad ──▶ Inbox._shape
