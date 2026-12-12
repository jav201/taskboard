# Code-Wire baseline — incD2 — the send-to-a-task slice as it stands at the batch base

The code the increment touches, as it is today: the suggester (one document per project), the rail's hit text, the one dump path, the store's record, the dump's undo and the image move back. Signatures are read from the tree, not from a commit. TODAY Friday 2026-12-11.

## Nodes

Doc
req: LLR-5511.1
in: none
out: NamedTuple Doc (lane, board_name, board_colour, board_path, project_id, project_name, project_colour, position, tf, vec, norm)
func: one project's weighted bag of stems with its board chip and its tf-idf data; it carries no task identity today, so two hits of one project cannot be told apart
module: taskboard/suggest.py
examples: (TC-5741) the two-board fixture (Trabajo, Casa) → 6 documents, one per non-archived project, each with an empty task seat

corpus
req: LLR-5511.1, LLR-5511.5
in: list[tuple[str, str, object | None, str]] lanes; dict marks
out: Corpus corpus
func: one document per non-archived project of every readable board — the project's name at W_NAME, each of its tasks' titles at W_TITLE, notes at W_NOTES and `@handle` at W_PEOPLE, inside the DOC_CHARS budget; a lane whose board is None is skipped; idf, vectors and norms are built once
module: taskboard/suggest.py
examples: (TC-5741) the two-board fixture → 6 documents over 6 projects, no task document
examples: (TC-5745) a registry of two boards, one whose file is missing → the missing lane is skipped

suggest
req: LLR-5511.3, LLR-5511.4
in: str note; Corpus corpus
out: list[Hit] hits
func: the tf-idf cosine of the note against each document, halved on one shared stem, rounded to 4 decimals; the hits are those at or above LOW, at most MAX_HITS, ordered by (−score, lane, project name case-folded, project name, position)
module: taskboard/suggest.py
examples: (TC-5746) note `Arreglar el login del portal` with its body → first hit `Portal cliente` at 0.743, the row `Portal cliente · Trabajo ▰▰▰`
examples: (TC-5744) note `pintar las paredes del baño antes del viernes` → 4 documents at or above 0.08, 3 kept

hit_text
req: LLR-5512.2
in: object hit; int? width = None
out: Text text
func: a project option as Rich `Text` pieces — the project name in its hue, ` · `, the board name in the board's hue, then `bars` of the score; `None` draws `+ new project`; truncated to `width`
module: taskboard/app.py
examples: (TC-5747) hit of `Portal cliente` at 0.743 → `Portal cliente · Trabajo ▰▰▰`

rail_rows
req: LLR-5512.3
in: list notes; int? cur; int width; bool wide; int dumped
out: Text rows
func: one title row, one `→` row and one `why` row per note (the cursor's note alone when narrow), the `or` row on the cursor's note, a spacer per note when wide, and the `✓ dumped <N>` line last
module: taskboard/app.py
examples: (TC-5748) one note, `cur` 0, width 48, wide True, dumped 0 → the `  → Portal cliente · Trabajo ▰▰▰` row

capture_head
req: LLR-5511.5
in: int count; int unread; int width
out: Text head
func: `CAPTURE`, then `  <N> note(s) · suggestions read every board`, then ` · <N> board(s) not read` when unread > 0
module: taskboard/app.py
examples: (TC-5745) count 3, unread 1 → `CAPTURE  3 notes · suggestions read every board · 1 board not read`

CaptureView._key
req: LLR-5512.3
in: CaptureView self; object opt
out: tuple key
func: an option's identity — `(str(board_path), project_id)`, or NEW_KEY for `+ new project`; two hits of one project share it
module: taskboard/app.py
examples: (TC-5748) two hits of `Portal cliente` → both `(str(board_path), "p-portal")`, one key

CaptureView.options_for
req: LLR-5511.4
in: CaptureView self; str text
out: list options
func: the note's options, its hits computed at most once per distinct text while the documents are unchanged; scored on `note_task(text)`'s title + notes
module: taskboard/app.py
examples: (TC-5748) note `el botón de login no responde` → `options(hits)` over the project documents

CaptureView.chosen
req: LLR-5512.3
in: CaptureView self; str text
out: object option
func: the option whose `_key` equals the stored choice, else the top option
module: taskboard/app.py
examples: (TC-5748) an empty `choice` → the top option

CaptureView.dump_part
req: LLR-5513.9
in: CaptureView self; Part part; bool quiet = False; object? target = None; bool rebuild = True
out: bool ok
func: the one dump path of `alt+d` and the review list's `d`; a note with no title refuses; the chosen option being `None` opens the name field; else `_dump` with the option's board, project and name
module: taskboard/app.py
examples: (TC-5757) chosen option the project `Portal cliente` → `_dump` runs, `True`

CaptureView._dump
req: LLR-5513.9
in: CaptureView self; Part part; Path path; str board; str project_id; str? new_name; bool quiet; str project_name = ""; bool rebuild = True
out: bool ok
func: builds the `DumpTarget` (the open board held live), calls `dump_note`, on a refusal shows its notice; on success removes the note with `without_note`, writes the record with `entry_for`, toasts `Dumped → <project> · <board>   ·   alt+u undo`, refreshes and repaints
module: taskboard/app.py
examples: (TC-5757) the project `Portal cliente` → the toast `Dumped → Portal cliente · Trabajo   ·   alt+u undo`

CaptureView.action_undo
req: LLR-5514.1
in: CaptureView self
out: None
func: `alt+u` — the newest kept entry; its board looked up in the lanes; `undo_dump`; the `changed`, `needed`, `failed` and `gone` notices; the note back with `with_note`; the entry dropped from the store
module: taskboard/app.py
examples: (TC-5758) after one dump → the task is removed and the note is back in the pad

ReviewList.action_dump
req: LLR-5513.9
in: ReviewList self
out: None
func: `d` — every row's target fixed before the first dump, then `dump_part(quiet=True, target=…, rebuild=False)` per checked row; one corpus rebuild; `Dumped <k> of <n> checked`
module: taskboard/app.py
examples: (TC-5766) two checked rows → `Dumped 2 of 2 checked`

DUMPED
req: LLR-5514.4
in: none
out: tuple[tuple[str, type], ...] keys
func: the dumped entry's keys in their written order — `at`, `text`, `task`, `title`, `board`, `project`, `new_project`, `images`; no append record exists today
module: taskboard/inbox.py
examples: (TC-5763) an entry whose `new_project` is `1` → `Inbox._entry` returns None

Inbox._entry
req: LLR-5514.6
in: object item
out: dict? entry
func: one entry re-built in DUMPED key order, or None — every field of its exact type, `task` fullmatching the id rule, a non-blank `text`, a non-empty `board`, every image name passing the image-name rule
module: taskboard/inbox.py
examples: (TC-5763) `{"…", "images": ["../x.png"]}` → None, the file cannot leave `images/<id>/`

Inbox._shape
req: LLR-5514.4
in: dict state
out: str text
func: the store text — `version`, `pad`, `dumped` (each entry in DUMPED key order), `divider_notice` only when true
module: taskboard/inbox.py
examples: (TC-5761) a store with one entry → one `dumped` item with the eight keys in order

entry_for
req: LLR-5514.4
in: DumpOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: the dumped entry the app passes to `Inbox.write_pad(record=…)`, in the DUMPED key order
module: taskboard/inbox.py
examples: (TC-5761) a dump of `append.note` into `Pipeline nocturno` → `at` today's stamp, `task` `t-pipeline-nocturno`, `images` `[]`

dump_note
req: LLR-5513.9
in: DumpTarget target; str? project_id; str? new_name; str note; Path folder; str project_name = ""
out: DumpOutcome outcome
func: dump the note into a project as a new task — exactly one of `project_id`/`new_name`, the encode probe, `note_task` for the title, the missing-file refusal, then `_dump_open` for the open board or `_dump_other`
module: taskboard/inbox.py
examples: (TC-5757) the project `p-portal` on the open board → ok, a new task in `p-portal`

_dump_open
req: LLR-5513.9
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into the open board through `live.add_task` — the unreadable-file and gone-project refusals, `_copy_images` into `images/<new id>/`, `_task_fields`, the task at the board's first phase, one save, the pad copies dropped
module: taskboard/inbox.py
examples: (TC-5757) the fixture's open board (7 tasks) → 8 tasks, the note's task at `Backlog`

_dump_other
req: LLR-5513.9
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into another board — fresh read under the lock, two stamp checks, `_copy_images`, `_task_fields`, `save_atomic`, a history line
module: taskboard/inbox.py
examples: (TC-5764) the `Casa` board → the note becomes a task there

undo_dump
req: LLR-5514.1
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome
func: undo the dump — the entry re-shaped by `Inbox._entry`, `_unchanged` over the whole task, the task removed (and the project when the dump made it) on the open board or under the lock on another; on `undone`, `_images_back` and the `img:` lines renamed
module: taskboard/inbox.py
examples: (TC-5758) the dump's own entry → the task is gone, the note's text returns

_images_back
req: LLR-5514.7
in: Path src_dir; Path folder; list[str] names; bool unlink_ok
out: dict[str, str] renames
func: copy each board image copy back into the pad's images folder (a free name when taken), unlink the board copy when `unlink_ok`; never raises, an OSError stops the loop and leaves the file in the board
module: taskboard/inbox.py
examples: (TC-5767) a board copy `api.png` and an empty `inbox-images` → `{"api.png": "api.png"}`, the pad copy present, the board copy gone

_task_fields
req: LLR-5513.1
in: str text; set[str] moved
out: tuple(str title, str notes)
func: the title and notes a dump writes — the title line's visible text stripped; every other line verbatim with the moved image lines out, outer blank lines dropped and controls removed
module: taskboard/inbox.py
examples: (TC-5749) `append.note` with no image moved → title `Reindexar el ingest`, notes `el pipeline nocturno dejó de indexar\npreguntar a @daniel`

note_task
req: LLR-5513.3
in: str text
out: NoteTask note
func: the note read as a task — title, notes (image lines left out as written when every image is found) and its image names once each
module: taskboard/inbox.py
examples: (TC-5751) `Reindexar el ingest\nimg: api.png` → title `Reindexar el ingest`, images `["api.png"]`

## Entities

[Data: CaptureView.choice]
in: dict[str, tuple]
desc: note text → the chosen option's identity (`_key`); keyed by `(board path, project id)` today, so two task hits of one project collide

[Data: Inbox.dumped]
in: list[dict]
desc: the store's kept dump records, newest last; each in DUMPED key order

[I/O: inbox.json]
in: JSON file
desc: the capture pad's store — `version`, `pad`, `dumped`, `divider_notice`

[Interface: suggest]
desc: `suggest(note, corpus) -> list[Hit]`, provided by the suggester and read by `CaptureView.options_for`

## Edges

CaptureView.options_for ──▶ suggest
CaptureView.options_for ──▶ capture
CaptureView.chosen ──▶ [Data: CaptureView.choice]
CaptureView.dump_part ──▶ CaptureView._dump
CaptureView._dump ──▶ dump_note
CaptureView._dump ──▶ entry_for
CaptureView.action_undo ──▶ undo_dump
ReviewList.action_dump ──▶ CaptureView.dump_part
dump_note ──▶ _dump_open
dump_note ──▶ _dump_other
_dump_open ──▶ _task_fields
_dump_other ──▶ _task_fields
undo_dump ──▶ _images_back
[Data: Inbox.dumped] ──▶ CaptureView.action_undo
