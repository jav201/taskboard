# Code-Wire prototype — incD2 group G2 (inbox.py) — the append, its record and its undo

Only the differences from `graph-baseline-D2.cw.md`. One board write per append, as the dump has; the record keeps exactly what was appended so the undo can remove exactly that, and an old eight-key record still loads and undoes. TODAY Friday 2026-12-11; every value is in `incD2/examples/examples.json`.

## Nodes

DUMPED
req: HLR-5514, LLR-5514.4, LLR-5514.6, LLR-5513.13
in: none
out: tuple[tuple[str, type], ...] keys
func: CHANGED (R-E1-9, R-E1-25, R-E3-3, R-E3-4, R-E5-2): the written order of the record's keys — `at`, `kind` (`"dump"` or `"append"`), `text`, `task`, `title`, `board`, `project`, `new_project`, `images`, `urls`, `appended`, `blocked_before`. `kind` is written by both kinds; an append writes `urls` (the URLs that filing added, in order), `appended` (`{"block": the exact text the append put at the end of the task's notes — the separator line included —, "urls": the same list, "images": the destination names it moved, "sources": the pad names they came from, paired by position}`) and `blocked_before` (R-E3-4, I-D2-1). A dump record writes the shipped eight plus `kind` `"dump"`. `appended.sources` is optional on read: a record without it treats each image name as its own source (an older append).
module: taskboard/inbox.py
examples: (TC-5749) the append record of `append.note` → `kind` `append`, `appended.block` the four lines of `append.block`, `urls` empty
examples: (TC-5752) the append record of `append_urls` → `urls` `["https://api.example.com/docs", "https://api.example.com/swagger"]`, in that order
examples: (TC-5771) the colliding note → `appended.images` `["api (2).png"]`, `appended.sources` `["api.png"]`
examples: (TC-4583) a dump's record through `entry_for` → `record.dump_keys`, `kind` `dump`, no `appended`

entry_for
req: LLR-5514.4, LLR-5514.6
in: DumpOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: CHANGED (R-E3-3): the dumped entry in DUMPED's order, now also carrying `kind` `"dump"` — so the store's `_shape` finds every key a record it wrote is read back with (E3-incD2-2) — and no `appended`/`urls`/`blocked_before`.
module: taskboard/inbox.py
examples: (TC-4583) a dump of a note into `Pipeline nocturno` → `record.dump_keys` in order, `kind` `dump`, the shipped eight unchanged

Inbox._entry
req: HLR-5514, LLR-5514.4, LLR-5514.6
in: object item
out: dict? entry
func: CHANGED (R-E3-3, E3-incD2-9): the shipped eight keys are required and type-checked as today (the id rule, the non-blank text and board, every image name); the batch's optional keys are read leniently — `kind` (`"dump"` when absent, else exactly `"dump"` or `"append"`), `urls` (a list of strings and valid URLs of at most 2000 characters), `appended` (a dict whose `block` is a non-empty string and whose `urls`/`images` are lists; an optional `sources` list must hold image names when present — R-E5-2) and `blocked_before` (a bool). A wrong-typed optional key drops the record as a wrong-typed required one does. An append record must carry `appended`, whose `block` must be non-empty and open with the `— <Mon D>, from capture —` separator line; otherwise the record is dropped.
module: taskboard/inbox.py
examples: (TC-5763) the newest entry holding `"kind": 7` → None, `alt+u` reads `Nothing to undo.`
examples: (TC-5763) an entry whose `images` holds `../x.png` → None
examples: (TC-5763) an append record whose `appended.block` is `""` → None (`record.empty_block_rejected`), the board byte-identical
examples: (TC-5763) a shipped eight-key record → accepted, `kind` `dump` (`record.old_eight_key_accepted_by_lenient`)
examples: (TC-5762) an append record whose task's notes no longer end with `appended.block` → the record is well formed; the ends-with check is `undo_append`'s

Inbox._shape
req: LLR-5514.4
in: dict state
out: str text
func: CHANGED (R-E1-9, R-E3-3): each `dumped` entry is written in DUMPED's order with the keys the entry holds, so an append record survives a close and a reopen with its `kind`, `urls`, `appended` and `blocked_before` (LLR-5514.4), and an entry that predates the batch writes its eight keys without a KeyError.
module: taskboard/inbox.py
examples: (TC-5761) a store holding one append record → its item carries `kind` `append`, `appended` and `blocked_before`; `esc`, `n`, `alt+u` undoes it

append_entry_for
req: LLR-5514.4, LLR-5514.6, LLR-5513.13
in: AppendOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: NEW: the append's record in DUMPED's order — `at` the stamp, `kind` `append`, `text` the note, `task`/`title` the target, `board` the target's path, `project` its project's name or `no project` (I-D2-1), `new_project` False, `images` the destination names it moved, `urls` the URLs it added, `appended` `{"block": outcome.block, "urls": the same list, "images": the same destination names, "sources": outcome.sources — the pad names, R-E5-2}`, `blocked_before` `outcome.blocked_before` (R-E3-4).
module: taskboard/inbox.py
examples: (TC-5749) the outcome of the append of `append.note` into `Pipeline nocturno` → `task` `t-pipeline-nocturno`, `appended.block` the four lines, `images` empty
examples: (TC-5771) the colliding append → `appended.images` `["api (2).png"]`, `appended.sources` `["api.png"]`
examples: (TC-5763) the record it builds for `append` → accepted by `Inbox._entry` (`record.append_record_accepted`)

append_note
req: HLR-5513, LLR-5513.1, LLR-5513.3, LLR-5513.4, LLR-5513.5, LLR-5513.6, LLR-5513.7, LLR-5513.8, LLR-5513.10, LLR-5513.12, LLR-5513.13, LLR-5513.14, LLR-5513.15, HLR-5515, LLR-5515.1
in: DumpTarget target; str task_id; str note; Path folder
out: AppendOutcome outcome (ok, task, project_id, project_name, title, block, urls, images, missing, blocked_before, notice, sources)
func: NEW (R-E3-6, R-E3-7, R-E5-2, R-E5-3, R-E5-4, E3-incD2-10, E3-incD2-13): the store-side append — the target id checked against `ID_RE` **before any lookup or `image_dir` use**, so an id outside `[A-Za-z0-9_-]{1,64}` is refused at once; the target task looked up on the target's board and refused as not open when it is missing, archived or in the board's last phase (R-E1-10, R-E1-30), the not-open arm leaving `notice` None because the app words it from the hit's title (E3-incD2-3); the shipped link rule (`_links_ok`, now also refusing a linked `images/`) checked **before `_merge_images`**, so a linked pad folder, `images/` or `images/<task id>/` refuses with `An image could not be moved: a linked images folder — nothing filed.` and creates or copies nothing (R-E5-3); appends to its `notes` one newline then `— <Mon D>, from capture —` (the separator's date read from `inbox.datetime`, E3-incD2-13) and the note's lines (`_task_fields(text, set(sources), written)` — the pad names, so a moved image leaves no `img:` line, R-E5-2 — the URLs it wrote as the third input, the title line included), one newline before it only when the notes hold text and the notes' own tail never stripped (E3-incD2-14); copies the images into `images/<task id>/`, creating that folder (`mkdir(parents=True, exist_ok=True)`) and taking the first free ` (2)`, ` (3)`… name before the suffix when one is taken, nothing overwritten (R-E3-7), the missing ones named in `missing` and the pad names returned in `sources`; adds at most 50 of the note's links it does not already hold; one board write — `save_atomic` on the other board's shape (the stamp checks) and on the open board too (R-E5-4) — the in-memory task changed only after that save succeeds and rolled back — notes, urls, images and the copied image files — when it raises `OSError` (E3-incD2-10); the failure texts are the dump's with `— nothing filed.` (R-E1-29). The task's phase, dates and project are not touched and no task is added.
module: taskboard/inbox.py
examples: (TC-5749) target `Pipeline nocturno` (notes `el ingest indexa los chunks cada noche`), note of `append` → `append.notes_after`, `block` the four lines; `phase` `Doing`, `start_date` `2026-12-01`, `due_date` `2026-12-20`, `project_after` `p-ingest` unchanged
examples: (TC-5749) a task whose notes are empty → the block alone (`append_empty`); notes ending `\n` → `tail_case.notes_after`, the tail kept
examples: (TC-5751) the note `Pipeline nocturno\nimg: api.png` → `images` `["api.png"]`, the copy at `images/t-pipeline-nocturno/api.png`, the file present
examples: (TC-5751) the folder already holding `api.png` → `api (2).png`, then `api (3).png`, the old bytes untouched (`existing_folder`)
examples: (TC-5771) the same collision one filing at a time → the block has no `img:` line, the pad's `api.png` is gone, `images` `["api (2).png"]` and `sources` `["api.png"]`
examples: (TC-5772) a symlinked `images/<task id>/` or a symlinked `images/` → `ok` False, notice `An image could not be moved: a linked images folder — nothing filed.`, the link's target empty and the board file byte-identical
examples: (TC-5773) the open board's `save_atomic` raising `OSError("disk full")` → `Trabajo could not be saved: disk full — nothing filed.`, the in-memory task as it was, the board file's bytes unchanged, no record
examples: (TC-5752) the note of `append_urls` → `urls` `["https://api.example.com/docs", "https://api.example.com/swagger"]`; with the task already holding `docs`, only `swagger` is added
examples: (TC-5753) a note of 51 URL-only lines → 50 added, `https://example.com/doc-51` not among them and its line still in the block
examples: (TC-5755) the note of `portal_append` (three lines, the third URL-only) → `block` of two lines, `urls` of one
examples: (TC-5756) the note `Reindexar\x01 el ingest\npreguntar a @daniel` → `block` holds no character below 0x20 (`append_controls.block`)
examples: (TC-5764) the target deleted from the `Casa` file → `ok` False, the not-open arm, no board write; the title for the notice comes from the hit (`notices.gone`)
examples: (TC-5764) the target moved to `Done` in that file → the same arm (`other_board.done_notice`)
examples: (TC-5764) a target named by the id `../../escaped` → refused before the lookup, no `images/` folder created (`hostile_id.refused_notice`)
examples: (TC-5765) `save_atomic` raising `OSError("disk full")` → `Casa could not be saved: disk full — nothing filed.` and the task as it was; a failing image copy → `An image could not be moved: disk full — nothing filed.`; an unreadable file → `Casa's file cannot be read — nothing filed.`; a second stamp change → `Casa changed while filing — nothing filed.`
examples: (TC-5770) a pad image the note names but the folder does not hold → `missing` `["gone.png"]`, the `img:` line kept in the block, no image added (`missing_image`)

undo_append
req: HLR-5514, LLR-5514.1, LLR-5514.2, LLR-5514.3, LLR-5514.5, LLR-5514.7, LLR-5514.8, LLR-5514.9
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome (state, note_text, notice)
func: NEW: the append's undo — the record re-shaped by `Inbox._entry` (a record it rejects gives state `failed`); an append record's `appended.block` is never empty, so the ends-with test is never vacuous (E3-incD2-9); when the target is gone, state `gone` with the note's text (R-E1-31); when its notes no longer end with `appended.block`, state `changed` and nothing removed (R-E1-9); else the block (separator and lines) and the one newline the append put before it are cut from the notes, the recorded destination names leave `images` by their exact path under `images/<task id>/` — a same-named entry elsewhere stays (R-E5-2, E5-D2-3) — and the recorded `appended.urls` are dropped, `blocked` goes back to `blocked_before` (R-E3-4), `_images_back` copies the image files into the pad's folder under their `appended.sources` names and unlinks the board's copies (R-E1-25, R-E5-2), one board write on the shipped shapes — the open board's `save_atomic` (R-E5-4) — and `note_text` is the note to put back.
module: taskboard/inbox.py
examples: (TC-5758) after the append of `append` → `undo.notes_after_undo`, the separator gone too; after `tail_case` → `text\n`
examples: (TC-5759) a task holding `[https://api.example.com/docs]` before the append of `append_urls` → `undo.urls_undo_of_append_urls`; the image names of `append_images` → `undo.images_undo_of_append_images`; `blocked` back to `blocked_before`
examples: (TC-5760) → `note_text` is the note's text (`append.note`, `undo.restored_note`), the block cut from the task
examples: (TC-5762) the notes ending `…\nrevisado por @ana` → state `changed`, notice `The task changed since — nothing undone.`, the notes unchanged
examples: (TC-5763) a record that `Inbox._entry` rejects → state `failed`, `Nothing to undo.` at the app (E3-incD2-21)
examples: (TC-5767) the append of `append_images` → `undo_images`: the pad's `inbox-images/api.png` present, `images/t-pipeline-nocturno/api.png` gone
examples: (TC-5771) the colliding append undone → the pad holds `api.png` once (its `sources` name), `images/<task id>/api (2).png` gone
examples: (TC-5774) a task holding `/somewhere/else/api.png` before the filing → that entry stays; only the filing's own `images/<task id>/api.png` is removed
examples: (TC-5768) the target deleted after the filing → state `gone`, `notices.undo_gone`, the note back at the app

## Entities

[Data: Inbox.dumped]
in: list[dict]
desc: the store's kept records, dumps and appends alike, newest last, each in DUMPED's order; `last_dump` reads the newest at the call and skips a record `_entry` rejects

[I/O: board file]
in: JSON file
desc: the target board's file, read under `file_lock` and written by `save_atomic` on the other-board path; the open board is written by the app

[Interface: append_note]
desc: `append_note(target, task_id, note, folder) -> AppendOutcome`, called by `_append` (G3)

[Interface: append_entry_for]
desc: `append_entry_for(outcome, note, board_path, now) -> dict`, called by `_append` (G3)

[Interface: undo_append]
desc: `undo_append(entry, live, folder) -> UndoOutcome`, called by `action_undo` (G3)

[Outside: inbox.ID_RE]
desc: the id rule `[A-Za-z0-9_-]{1,64}` the store already uses for a record's `task`, now also the rule a task id must pass to be a target (R-E3-6)

## Edges

[Data: Inbox.dumped] ──▶ Inbox._entry
entry_for ──▶ DUMPED
append_entry_for ──▶ DUMPED
append_note ──▶ [Outside: inbox.ID_RE]
append_note ──▶ _task_fields
append_note ──▶ [I/O: board file]
undo_append ──▶ Inbox._entry
undo_append ──▶ _images_back
undo_append ──▶ [I/O: board file]
