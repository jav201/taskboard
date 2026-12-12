# Code-Wire prototype — incD1 group G2 (inbox.py) — the URL rule, the filing and the notes

Only the differences from `graph-baseline-D1.cw.md`. TODAY Friday 2026-12-11; every example is in
`incD1/examples/examples.json` (`s1`, `s2`, `s3`, `s5`, `s6`, `s8`, `s9`, `s10`, `at1`). The URL
rule is R-E1-6 with R-E1-22 and R-E1-23; the filing keeps the shipped project, phase and title
rules. The image seats are named here unchanged because HLR-5503's requirements for them do not
move.

Round 3: `url_spans` is the one line seam and `note_urls` is built on it with **no cap** (R-E3-1;
the 50 is what a filing writes), and the kept record's optional `urls` is read leniently (R-E3-3).
This supersedes two shipped rows: LLR-4404.3's "the notes are every line but the title and the
image lines" becomes "…and the URL-only lines whose URLs it wrote", and LLR-4404.31's "at the
`Task` defaults" excludes `urls` (LLR-5506.1 fills it).

## Nodes

url_spans
req: HLR-5504, LLR-5504.4
in: str line
out: list[tuple[int, int]] spans
func: NEW: the character spans of the line's URL tokens, in order — each whitespace token through the one control-byte rule (`strip_controls`) and then `views.valid_url`, a token longer than 2,000 characters taking no span (R-E3-1); the one seam `note_urls` is built on, and incD4's underline marks exactly these
module: taskboard/inbox.py
examples: (TC-5732) line `the pipeline stalled on https://pipeline.example.com/runs/42 again` → spans `s1_line2_spans` (`[[24, 60]]`)
examples: (TC-5732) line `https://a.example/1 https://b.example/2` → spans `s9_line2_spans` (`[[0, 19], [20, 39]]`)
examples: (TC-5732) a line of one 2,001-character token → spans `s5_over_line2_spans` (`[]`)

note_urls
req: HLR-5504, LLR-5504.1, LLR-5504.2, LLR-5504.3
in: str text
out: list[str] urls
func: NEW: the note's URLs — the lines of `text`, each token's span from `url_spans` (so the one control-byte rule, `views.valid_url` and the 2,000-character limit are not copied), the distinct answers kept once each through a `seen` set (linear in the note's length) in order of first appearance (R-E1-6, R-E3-1); **no cap** — the rail counts all of them, and the 50 belongs to the filing (`_dump_open`/`_dump_other`)
module: taskboard/inbox.py
examples: (TC-5719) text `s1_note` → urls `s1_urls`
examples: (TC-5719) text `s6_note` (a token `https://ctl.example/a` + `\x01` + `b`) → urls `s6_urls`, the URL written is `https://ctl.example/ab`
examples: (TC-5720) a note of one token `(https://vendor.example.com/q1)` → urls empty (`bracket_is_link` False)
examples: (TC-5720) text `s5_note` (its second line 2000 characters) → one URL, `s5_is_link` True
examples: (TC-5720) text `s5_over_note` (its second line 2001 characters) → urls empty, `s5_over_is_link` False
examples: (TC-5721) text `s2_note` (its `q1` on two lines and once bracketed) → urls `s2_urls`, `q1` once

note_task
req: HLR-5504, LLR-5504.1, HLR-5505, LLR-5505.1
in: str text
out: NoteTask task
func: CHANGED: also fills the note's URLs through `note_urls(text)` so the rail can count them; the title (`_title_row`) and the notes stay exactly as shipped — `_task_fields(text, set(images), ())`, the empty tuple being what "no URL written" means, so no URL-only line leaves and the suggester's documents are not re-scored (E3-incD1-2)
module: taskboard/inbox.py
examples: (TC-5719) text `s2_note` → urls `s2_urls`, title `Quote for the vendor`, notes `s2_notes_shipped` (the two `q1` lines and the `short` URL still there, only the title line gone)
examples: (TC-5731) text `s8_note` → title `https://title.example/space`, urls `s8_urls`
examples: (AT-5501) text `at1_note` (typed title, status URL, `runs/42`) → urls `at1_urls` (2)

_task_fields
req: HLR-5507, LLR-5507.1, LLR-5507.2, LLR-5507.3, LLR-5507.4
in: str text; set[str] moved; tuple[str, ...] written
out: tuple(str title, str notes)
func: CHANGED: a third input, the URLs the filing wrote into the links; a line leaves the notes when its only content is URLs and every one of them is in `written` — one URL on the line or several (R-E1-22) — while a URL-only line holding an unwritten URL stays whole; the title line is the shipped rule's and is never removed, so a URL-only first line is still the title (R-E1-23); every other line verbatim, image lines moved left out, controls removed
module: taskboard/inbox.py
examples: (TC-5728) text `s1_note` moved `()` written `s1_urls` → notes `s1_notes`, the sentence kept and the URL-only line gone
examples: (TC-5728) text `s9_note` written `s9_urls` → notes `s9_notes`, its two-URL line gone whole
examples: (TC-5729) text `s2_note` written `s2_urls` → notes `s2_notes`, the bracketed-URL sentence kept and the two `q1` lines gone
examples: (TC-5730) text `s3_note` written `s3_urls_filed` → notes `s3_notes`, the lines of `page-51` and `page-52` kept
examples: (TC-5730) text `s10_note` written `s10_urls_filed` → notes `s10_notes`, its line `https://cap.example/page-50 https://cap.example/page-51` kept whole
examples: (TC-5731) text `s8_note` written `s8_urls_filed` → title `s8_title` (`https://title.example/space`), notes `s8_notes` (`ask about the timing`)

_dump_open
req: HLR-5506, HLR-5507, LLR-5506.1, LLR-5506.2, LLR-5507.1, LLR-5507.3
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: CHANGED: the new `Task` carries `urls=` `[u for u in nt.urls if u not in live-kept links][:50]` — here every URL, since the task is new — and its notes come from `_task_fields(note, set(moved), written)` with the same tuple; the project, the first phase and the title are the shipped filing's
module: taskboard/inbox.py
examples: (TC-5725) `s1_note` filed into project `Portal` → the saved task's urls `s1_urls`, notes `s1_notes`, title `s1_title`
examples: (TC-5726) `s3_note` (52 URLs) filed → the saved task's urls `s3_urls_filed`, 50 entries ending `https://cap.example/page-50`

_dump_other
req: HLR-5506, HLR-5507, LLR-5506.1, LLR-5506.2, LLR-5507.1, LLR-5507.3
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: CHANGED: the same `urls=` and the same `_task_fields(…, written)` on the board read under the lock, so a filing into another board writes the same links and the same notes as the open one
module: taskboard/inbox.py
examples: (TC-5725) `s2_note` filed into another board → the saved task's urls `s2_urls`, notes `s2_notes`

_unchanged
req: LLR-5506.3
in: Board board; Task task; dict entry; str title; str notes
out: bool same
func: CHANGED: the expected `Task` carries the links the filing wrote — the record's optional `urls` when it holds a list (`entry.get("urls")`, read leniently as R-E3-3 says), else `note_urls(entry["text"])[:50]` for a shipped eight-key record — so the shipped undo still recognises the task it filed instead of refusing with `changed since the dump`
module: taskboard/inbox.py
examples: (TC-5727) the task an `s1_note` filing created, read back → same `True`, urls `s1_urls`
examples: (TC-5727) the same task after one more link was added by hand → same `False`

undo_dump
req: LLR-5506.3
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome
func: CHANGED: computes the note's title and notes with the same URLs left out (`_task_fields(entry["text"], set(entry["images"]), written)`) that the filing wrote, `written` being the record's optional `urls` else `note_urls(entry["text"])[:50]` (R-E3-3), so the changed-check agrees with the filing and the undo removes the task and gives the whole note back, its URL-only lines included
module: taskboard/inbox.py
examples: (TC-5727) the record of an `s1_note` filing → state `undone`, the note text back whole, the board no longer holding the task
examples: (TC-5727) the same record with its optional `urls` key removed → still `undone`, `written` recomputed `s1_urls` from `text`

entry_for
req: LLR-5506.3
in: DumpOutcome outcome; str note; Path board_path; datetime now
out: dict entry
func: CHANGED: writes the same eight shipped keys, plus the optional `urls` — the URLs the filing wrote into the task (`list(outcome.task.urls)`) — so the undo can rebuild the expected task without recomputing (R-E3-3)
module: taskboard/inbox.py
examples: (TC-5727) the outcome of filing `s1_note` → the record's `urls` `s1_urls`, and its eight shipped keys unchanged

Inbox._entry
req: LLR-5506.3
in: object item
out: dict? entry
func: CHANGED: keeps the shipped eight required keys with their exact types, and accepts the optional `urls` list this batch adds — a wrong-typed `urls` drops the record as a wrong-typed required key does (R-E3-3); a shipped eight-key record still comes back whole, with no `urls`
module: taskboard/inbox.py
examples: (TC-5727) a shipped eight-key record of an `s1_note` filing → kept, no `urls` key, the undo recomputes them
examples: (TC-5727) a record whose `urls` is a string → `None` (the undo fails with `not a valid dump record`)

attach_images
req: HLR-5503, LLR-5503.2, LLR-5503.3, LLR-5503.5
in: Path folder; object grabbed
out: AttachResult result
func: UNCHANGED, and named here because the image requirements do not move: a PIL image saved as the next `paste-NNN.png`, a list of paths filtered to existing images and each one COPIED in list order, the two shipped refusals otherwise
module: taskboard/inbox.py
examples: (TC-5716) a list of two existing PNG paths → two names in list order, both sources still on disk
examples: (TC-5718) `["C:/shots/report.pdf", "C:/shots/gone.png"]` → notice `Clipboard holds no image files.`, no name

## Entities

[Data: NoteTask]
in: tuple[str, str, list[str], tuple[str, ...]]
desc: a note as its task fields — `title`, `notes`, `images`, and the new `urls` (default `()`, so every shipped caller keeps working)

[Interface: NoteTask.urls]
desc: the note's distinct URLs in order of first appearance, written by `note_task` here and read by `TaskboardApp._paint` (G3) for the rail's count

[Data: the kept record]
in: dict — the shipped eight keys, plus the optional `urls` list (R-E3-3)
desc: one filing's record — written by `entry_for`, read leniently by `Inbox._entry`, consumed by `undo_dump`/`_unchanged`; a shipped eight-key record stays valid

## Edges

note_task ──▶ _task_fields
note_task ──▶ note_urls
note_urls ──▶ url_spans
_dump_open ──▶ _task_fields
_dump_other ──▶ _task_fields
undo_dump ──▶ _task_fields
_dump_open ──▶ note_urls
_dump_other ──▶ note_urls
_unchanged ──▶ note_urls
undo_dump ──▶ note_urls
