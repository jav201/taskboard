# Code-Wire prototype — incD2 group G3 (app.py) — the hit's text, the choice, the append and its undo

Only the differences from `graph-baseline-D2.cw.md`. Reads G1's `Doc`/`suggest` and G2's `append_note`/`append_entry_for`/`undo_append`. TODAY Friday 2026-12-11; every value is in `incD2/examples/examples.json`.

## Nodes

hit_text
req: HLR-5512, LLR-5512.1, LLR-5512.2
in: object hit; int? width = None
out: Text text
func: CHANGED (R-E1-26, R-E1-27): a task hit draws `add to: ` in the cue's hue, the task's title, ` · `, the project's name in the project's hue — the text `no project` when the task belongs to none — then a space and `bars(score)`, as the approved frame draws it; a project hit and `+ new project` are untouched. The project's colour falls back to `sky` and the board's chip is not drawn on a task row. incD4 owns the destination colour inside this same function (E3-incD4-4); incD2 owns the `add to: ` text and the task branch.
module: taskboard/app.py
examples: (TC-5746) hit of the task `Arreglar el login` (`Portal cliente`, 0.9105) → `add to: Arreglar el login · Portal cliente ▰▰▰`
examples: (TC-5747) hit of the project `Portal cliente` (0.774) → `Portal cliente · Trabajo ▰▰▰`
examples: (TC-5741) hit of the standalone task `Revisar el widget` (0.9428) → `add to: Revisar el widget · no project ▰▰▰`

CaptureView._key
req: HLR-5512, LLR-5512.3
in: CaptureView self; object opt
out: tuple key
func: CHANGED (R-E1-7): an option's identity — `(str(board_path), project_id, task_id)` for a task hit, `(str(board_path), project_id)` for a project hit, NEW_KEY for `+ new project` — so two hits of one project are two options and `alt+o` reaches each in turn.
module: taskboard/app.py
examples: (TC-5748) the hits `Arreglar el login` and `Login con SSO`, both of `Portal cliente` → two different keys, the first with `t-arreglar-el-login`, the second with `t-login-con-sso`

CaptureView.dump_part
req: HLR-5513, LLR-5513.9, LLR-5513.11
in: CaptureView self; Part part; bool quiet = False; object? target = None; bool rebuild = True
out: bool ok
func: CHANGED (R-E1-8, R-E1-32): the one path of `alt+d` and of the review list's `d`; a task option (the chosen hit's document kind is `task`, or the review list's fixed `target`) goes to `_append`, which is handed the hit (for its board, its task id and its `task_title`) and `dump_part`'s `rebuild` flag (E3-incD2-17); a project option or `+ new project` keeps the shipped `_dump`/name-field path.
module: taskboard/app.py
examples: (TC-5757) the chosen option the project `Huerta` → `_dump`, a new task, `True`
examples: (TC-5766) the review list's `target` the task `Pipeline nocturno` → `_append`, the task's notes gain the block, no new task

CaptureView._append
req: HLR-5513, LLR-5513.1, LLR-5513.2, LLR-5513.7, LLR-5513.12, LLR-5514.4, LLR-5515.1
in: CaptureView self; Part part; object hit; bool quiet; bool rebuild = True
out: bool ok
func: NEW: the app-side append — stops the store timer, calls `append_note` with the hit's board path, board name and task id; a refusal shows its notice verbatim and returns False, and the not-open arm (the target missing, archived, in the last phase, or its id outside the rule) is worded here as `<hit task_title> is no longer open — nothing filed.`, because the hit carries the title after the task is gone (E3-incD2-3); on success removes the note from the pad (`without_note`, row clamped), writes the store with `append_entry_for`'s record, toasts `Added to <task title> · <project> — <N> line(s), <K> link(s) · alt+u undo` with `<N>` the block's lines **minus the separator** (E3-incD2-18) and `<K>` the URLs added, shows the dump's `N image(s) not found: …` notice when `outcome.missing` is not empty (E3-incD2-20), refreshes the board view when the target is the open board, rebuilds the documents, and repaints; `rebuild` is forwarded from `dump_part`, so the review list rebuilds once.
module: taskboard/app.py
examples: (TC-5749) the note of `append` on `Pipeline nocturno` → the task's notes `append.notes_after`, the board still 7 tasks
examples: (TC-5750) a pad of 11 notes → `10 notes` in the head, the note's text in no part of the pad
examples: (TC-5755) the note of `append` → `Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo`; the note of `single_counts` → `Added to Reindexado · Ingest de datos — 1 line, 1 link · alt+u undo`; a standalone target → `standalone_append.toast`
examples: (TC-5764) the target gone → `Ruedas de invierno is no longer open — nothing filed.` from the hit's title, the note still in the pad, no board write
examples: (TC-5770) the note names `gone.png` and the pad does not hold it → the block keeps the line, the task gains no image, `1 image(s) not found: gone.png` beside the toast

CaptureView.action_undo
req: HLR-5514, LLR-5514.3, LLR-5514.5, LLR-5514.7, LLR-5514.8, LLR-5514.6
in: CaptureView self
out: None
func: CHANGED (R-E1-9, R-E1-25, R-E1-31, E3-incD2-21): `alt+u` over an append record takes the append's path — `undo_append` on the target's board; state `changed` shows `The task changed since — nothing undone.` and puts the note back only; state `gone` puts the note back and says `<task title> is gone — the note is back in the pad.` (R-E3-5); state `failed` shows `Nothing to undo.` when `Inbox._entry` rejected the record, and the dump's `<board> could not be changed: <notice> — nothing undone.` when the board write failed; state `undone` puts the note back with `with_note`, drops the record from the store, refreshes the open board and repaints. A dump record keeps the shipped path.
module: taskboard/app.py
examples: (TC-5760) after one append → the note is in the pad again as its own note (`undo.restored_note`)
examples: (TC-5762) the task edited out of band → the refusal, the notes unchanged, the note back in the pad
examples: (TC-5768) the task deleted after the filing → `Pipeline nocturno is gone — the note is back in the pad.`, the note in the pad
examples: (TC-5767) the appended image → `inbox-images/api.png` back in the pad's folder, the board's copy gone
examples: (TC-5763) a malformed append record → `Nothing to undo.` (`notices.malformed`), the board byte-identical

ReviewList.action_dump
req: LLR-5513.11
in: ReviewList self
out: None
func: CHANGED (R-E1-32): `d` fixes every checked row's option before the first filing and calls `dump_part(quiet=True, target=…, rebuild=False)`; a row whose option is a task appends through `_append`, a row whose option is a project still dumps; one corpus rebuild and `Dumped <k> of <n> checked`.
module: taskboard/app.py
examples: (TC-5766) two checked rows, one a task of `Pipeline nocturno` and one the project `Ingest de datos` → the notes and the URLs of the first, a new task for the second, `Dumped 2 of 2 checked`

## Entities

[Data: CaptureView.choice]
in: dict[str, tuple]
desc: note text → the chosen option's identity, now a three-part key for a task (R-E1-7)

[Outside: key alt+d]
desc: the pad's dump key, a priority binding of `CaptureView`

[Outside: key d]
desc: the review list's dump key

[Interface: append_note]
desc: `append_note(target, task_id, note, folder) -> AppendOutcome`, provided by G2

[Interface: append_entry_for]
desc: `append_entry_for(outcome, note, board_path, now) -> dict`, provided by G2

[Interface: undo_append]
desc: `undo_append(entry, live, folder) -> UndoOutcome`, provided by G2

## Edges

[Outside: key alt+d] ──▶ CaptureView.dump_part
when: CaptureView has the focus and the cursor is on a note
[Outside: key d] ──▶ ReviewList.action_dump
when: the review list is on screen
CaptureView.dump_part ──▶ CaptureView._append
CaptureView.dump_part ──▶ CaptureView._dump
CaptureView._append ──▶ append_note
CaptureView._append ──▶ append_entry_for
CaptureView.action_undo ──▶ undo_append
CaptureView._key ──▶ [Data: CaptureView.choice]
ReviewList.action_dump ──▶ CaptureView.dump_part
