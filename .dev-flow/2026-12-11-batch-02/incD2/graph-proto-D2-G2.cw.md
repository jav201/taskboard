# Code-Wire prototype — incD2 group G2 (inbox.py) — the append, its record and its undo

Only the differences from `graph-baseline-D2.cw.md`. One board write per append, as the dump has; the record keeps exactly what was appended so the undo can remove exactly that. TODAY Friday 2026-12-11; every value is in `incD2/examples/examples.json`.

## Nodes

DUMPED
req: HLR-5514, LLR-5514.4, LLR-5514.6
in: none
out: tuple[tuple[str, type], ...] keys
func: CHANGED (R-E1-9, R-E1-25): the record keys gain `kind` (`"dump"` or `"append"`), `block` (the exact text the append put at the end of the task's notes, the separator line included) and `urls` (the URLs that filing added, in order) — `at`, `kind`, `text`, `task`, `title`, `board`, `project`, `block`, `urls`, `images`. A dump record keeps `block` and `urls` empty.
module: taskboard/inbox.py
examples: (TC-5749) the append record of `append.note` → `kind` `append`, `block` `— Dec 11, from capture —\nReindexar el ingest\nel pipeline nocturno dejó de indexar\npreguntar a @daniel`, `urls` empty
examples: (TC-5752) the append record of `append_urls` → `urls` `["https://api.example.com/docs", "https://api.example.com/swagger"]`, in that order

Inbox._entry
req: HLR-5514, LLR-5514.4, LLR-5514.6
in: object item
out: dict? entry
func: CHANGED (R-E1-9): the same strict re-shaping, now over the ten keys — `kind` must be exactly `"dump"` or `"append"`, `block` a string, `urls` a list whose items are strings and valid URLs (at most 2000 characters, `http://` or `https://`), and the shipped checks (the id rule, the non-blank text and board, every image name) unchanged.
module: taskboard/inbox.py
examples: (TC-5763) the newest entry holding `"kind": 7` → None, `alt+u` reads `Nothing to undo.`
examples: (TC-5763) an entry whose `images` holds `../x.png` → None
examples: (TC-5762) an append record whose task's notes no longer end with `block` → the record is well formed; the ends-with check is `undo_append`'s

Inbox._shape
req: LLR-5514.4
in: dict state
out: str text
func: CHANGED (R-E1-9): each `dumped` entry is written in the ten-key DUMPED order, so an append record survives a close and a reopen with its `kind`, `block` and `urls` (LLR-5514.4).
module: taskboard/inbox.py
examples: (TC-5761) a store holding one append record → its item carries `kind` `append`, `block` and `urls`; `esc`, `n`, `alt+u` undoes it

append_entry_for
req: LLR-5514.4
in: AppendOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: NEW: the append's record in the DUMPED key order — `at` the stamp, `kind` `append`, `text` the note, `task`/`title` the target, `board` the target's path, `project` its project, `block` and `urls` from the outcome, `images` the names it moved.
module: taskboard/inbox.py
examples: (TC-5749) the outcome of the append of `append.note` into `Pipeline nocturno` → `task` `t-pipeline-nocturno`, `block` the four lines, `images` empty

append_note
req: HLR-5513, LLR-5513.1, LLR-5513.3, LLR-5513.4, LLR-5513.5, LLR-5513.6, LLR-5513.7, LLR-5513.8, LLR-5513.10, HLR-5515, LLR-5515.1
in: DumpTarget target; str task_id; str note; Path folder
out: AppendOutcome outcome (ok, task, project_id, project_name, block, urls, images, missing, notice)
func: NEW: the store-side append — looks the target task up on the target's board and refuses with `<task title> is no longer open — nothing filed.` when it is missing, archived or in the board's last phase (R-E1-10, R-E1-30); appends to its `notes` one newline then `— <Mon D>, from capture —` and the note's lines (the `_task_fields` block, the note's title line included), one newline before it only when the notes hold text; copies the images into `images/<task id>/`; adds at most 50 of the note's links it does not already hold; one board write on the shipped `_dump_open`/`_dump_other` shapes (the stamp checks, `save_atomic`); the failure texts are the dump's with `— nothing filed.` (R-E1-29). The task's phase, dates and project are not touched and no task is added.
module: taskboard/inbox.py
examples: (TC-5749) target `Pipeline nocturno` (notes `el ingest indexa los chunks cada noche`), note of `append` → `append.notes_after`, `block` the four lines; `phase` `Doing`, `start_date` `2026-12-01`, `due_date` `2026-12-20`, `project_after` `p-ingest` unchanged
examples: (TC-5749) a task whose notes are empty → the block alone
examples: (TC-5751) the note `Reindexar el ingest\nimg: api.png` → `images` `["api.png"]`, the copy at `images/t-pipeline-nocturno/api.png`
examples: (TC-5752) the note of `append_urls` → `urls` `["https://api.example.com/docs", "https://api.example.com/swagger"]`; with the task already holding `docs`, only `swagger` is added
examples: (TC-5753) a note of 51 URL-only lines → 50 added, `https://example.com/doc-51` not among them
examples: (TC-5755) the note of `portal_append` (three lines, the third URL-only) → `block` of two lines, `urls` of one
examples: (TC-5756) the note `Reindexar\x01 el ingest\npreguntar a @daniel` → `block` holds no character below 0x20 (`append_controls.block`)
examples: (TC-5764) the target deleted from the `Casa` file → `ok` False, notice `Ruedas de invierno is no longer open — nothing filed.`, no board write
examples: (TC-5764) the target moved to `Done` in that file → the same notice (`other_board.done_notice`)
examples: (TC-5765) `save_atomic` raising `OSError("disk full")` → `Casa could not be saved: disk full — nothing filed.`; a failing image copy → `An image could not be moved: disk full — nothing filed.`; an unreadable file → `Casa's file cannot be read — nothing filed.`

undo_append
req: HLR-5514, LLR-5514.1, LLR-5514.2, LLR-5514.3, LLR-5514.5, LLR-5514.7, LLR-5514.8
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome (state, note_text, notice)
func: NEW: the append's undo — the record re-shaped by `Inbox._entry`; when the target is gone, state `gone` with the note's text (R-E1-31); when its notes no longer end with `block`, state `changed` and nothing removed (R-E1-9); else the block (separator and lines) is cut from the notes, the recorded image names leave `images` and the recorded `urls` are dropped, `_images_back` copies the image files into the pad's folder and unlinks the board's copies (R-E1-25), one board write on the shipped shapes, and `note_text` is the note to put back.
module: taskboard/inbox.py
examples: (TC-5758) after the append of `append` → `undo.notes_after_undo`, the separator gone too
examples: (TC-5759) a task holding `[https://api.example.com/docs]` before the append of `append_urls` → the URL is still there and `swagger` is not
examples: (TC-5760) → `note_text` is the note's text (`append.note`), the block cut from the task
examples: (TC-5762) the notes ending `…\nrevisado por @ana` → state `changed`, notice `The task changed since — nothing undone.`, the notes unchanged
examples: (TC-5763) a record that `Inbox._entry` rejects → state `failed`, `Nothing to undo.` at the app
examples: (TC-5767) the append of `append_images` → `undo_images`: the pad's `inbox-images/api.png` present, `images/t-pipeline-nocturno/api.png` gone
examples: (TC-5768) the target deleted after the filing → state `gone`, `notices.undo_gone`, the note back at the app

## Entities

[Data: Inbox.dumped]
in: list[dict]
desc: the store's kept records, dumps and appends alike, newest last; `last_dump` reads the newest at the call

[I/O: board file]
in: JSON file
desc: the target board's file, read under `file_lock` and written by `save_atomic` on the other-board path; the open board is written by the app

[Interface: append_note]
desc: `append_note(target, task_id, note, folder) -> AppendOutcome`, called by `_append` (G3)

[Interface: append_entry_for]
desc: `append_entry_for(outcome, note, board_path, now) -> dict`, called by `_append` (G3)

[Interface: undo_append]
desc: `undo_append(entry, live, folder) -> UndoOutcome`, called by `action_undo` (G3)

## Edges

[Data: Inbox.dumped] ──▶ Inbox._entry
append_entry_for ──▶ DUMPED
append_note ──▶ _task_fields
undo_append ──▶ _task_fields
undo_append ──▶ _images_back
append_note ──▶ [I/O: board file]
undo_append ──▶ [I/O: board file]
