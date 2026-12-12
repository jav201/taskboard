# Code-Wire prototype — incD1 group G2 (inbox.py) — the URL rule, the filing and the notes

Only the differences from `graph-baseline-D1.cw.md`. TODAY Friday 2026-12-11; every example is in
`incD1/examples/examples.json` (`s1`, `s2`, `s3`, `s5`, `s6`, `s8`, `s9`, `s10`). The URL rule is
R-E1-6 with R-E1-22 and R-E1-23; the filing keeps the shipped project, phase and title rules. The
image seats are named here unchanged because HLR-5503's requirements for them do not move.

## Nodes

note_urls
req: HLR-5504, LLR-5504.1, LLR-5504.2, LLR-5504.3
in: str text
out: list[str] urls
func: NEW: the note's URLs — `text.split()` token by token, each token through the one control-byte rule (`strip_controls`) and then `views.valid_url`, a token longer than 2,000 characters rejected, the distinct answers kept once each in order of first appearance (R-E1-6)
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
func: CHANGED: also fills the note's URLs through `note_urls(text)` so the rail can count them; the title (`_title_row`) and the notes (`_task_fields`) stay exactly as shipped, so the suggester's documents are not re-scored
module: taskboard/inbox.py
examples: (TC-5719) text `s2_note` → urls `s2_urls`, title `Quote for the vendor`, notes `s2_notes`
examples: (TC-5731) text `s8_note` → title `https://title.example/space`, urls `s8_urls`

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
func: CHANGED: the expected `Task` also carries the links the filing wrote (`urls=entry["urls"]`-shaped, read from the record), so the shipped undo still recognises the task it filed instead of refusing with `changed since the dump`
module: taskboard/inbox.py
examples: (TC-5727) the task an `s1_note` filing created, read back → same `True`, urls `s1_urls`
examples: (TC-5727) the same task after one more link was added by hand → same `False`

undo_dump
req: LLR-5506.3
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome
func: CHANGED: computes the note's title and notes with the same URLs left out (`_task_fields(entry["text"], set(entry["images"]), written)`) that the filing wrote, so the changed-check agrees with the filing and the undo removes the task and gives the whole note back, its URL-only lines included
module: taskboard/inbox.py
examples: (TC-5727) the record of an `s1_note` filing → state `undone`, the note text back whole, the board no longer holding the task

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

## Edges

note_task ──▶ _task_fields
note_task ──▶ note_urls
_dump_open ──▶ _task_fields
_dump_other ──▶ _task_fields
undo_dump ──▶ _task_fields
_dump_open ──▶ note_urls
_dump_other ──▶ note_urls
