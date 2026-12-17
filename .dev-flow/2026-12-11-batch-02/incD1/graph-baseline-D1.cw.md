# Code-Wire baseline — incD1 — the clipboard, the images and the note's URLs as the code stands today

The slice of incD1 as it stands on the copy's base, before any group lands. The functions the three
groups change are here with their real signatures, together with the ones they build on and the ones
that must stay byte for byte (R-E1-2). Requirement ids are `to trace` where the code predates this
increment: they arrive with `graph-proto-D1-G1/G2/G3.cw.md`. TODAY Friday 2026-12-11; the sample
notes and their values are in `incD1/examples/examples.json`.

## Nodes

grab_clipboard_text
req: to trace
in: (none)
out: str? text
func: the OS clipboard's text — `win32` reads the Win32 clipboard through `_win_clipboard_text`; elsewhere it runs `pbpaste`, then `xclip -selection clipboard -o`, then `xsel -b -o` and takes the first exit 0 (an exit 0 whose output is empty wins too, and `wl-paste` is never tried); the answer goes through `_clean_clipboard_text`; never raises
module: taskboard/models.py
examples: (TC-5702) `darwin`, `pbpaste` exiting 0 with `clip from pbpaste` → text `clip from pbpaste`
examples: (TC-5703) `linux` with `WAYLAND_DISPLAY` `wayland-0`, xclip exiting 0 with `x11 text` → text `x11 text`, `wl-paste` never ran
examples: (TC-5706) every reader missing → text `None`

stash_clipboard_text
req: to trace
in: str text
out: bool written
func: writes `text` to the OS clipboard — `win32` through `_win_clipboard_set`; `pbcopy` on `darwin`; otherwise `xclip -selection clipboard -i`, with `xsel -b -i` only when xclip exits non-zero — a missing `xclip` raises inside the shared `try`, so `xsel` is never reached and the write reports failure; never raises
module: taskboard/models.py
examples: (TC-5712) `linux` outside Wayland, `xclip` missing and `xsel` present → written `False`, `xsel` never ran
examples: (TC-5711) `linux` with `WAYLAND_DISPLAY` set, `wl-copy` present → written `False` on a missing `xclip`, `wl-copy` never ran

_win_clipboard_text
req: to trace
in: (none)
out: str? text
func: CF_UNICODETEXT through ctypes with the HANDLE and pointer return types set explicitly, a read bounded by `GlobalSize` and stopped at the NUL terminator; `None` on an empty clipboard and on any error
module: taskboard/models.py
examples: (TC-5701) a clipboard holding `pasted from the os` → text `pasted from the os`

_win_clipboard_set
req: to trace
in: str text
out: bool written
func: Open, Empty, `GlobalAlloc` a moveable buffer filled UTF-16LE plus the terminator, `SetClipboardData` handing ownership of the handle over, Close; `False` on any error
module: taskboard/models.py
examples: (TC-5709) text `copy me out` on Windows → written `True`

_clean_clipboard_text
req: to trace
in: str? text
out: str? text
func: the one control-byte rule (`strip_controls`) then the first 100,000 characters (`_MAX_PASTE_CHARS`); `None` when nothing usable is left
module: taskboard/models.py
examples: (TC-5707) text `a` + `\x1b` + `b` → text `ab`
examples: (TC-5707) a text of 100,001 `a` → 100000 `a`

grab_clipboard_image
req: to trace
in: (none)
out: object answer
func: Pillow's `ImageGrab.grabclipboard()` on every platform — the image, a list of path strings when files were copied, else `None`; a missing Pillow, a refusing clipboard and any other exception all give `None`; never raises
module: taskboard/models.py
examples: (TC-5714) Pillow answering a 2x2 RGB image → that image
examples: (TC-5717) Pillow raising an exception → `None`

save_pil_image
req: to trace
in: Path directory; object image
out: Path path
func: saves the image as the next free `paste-NNN.png` in `directory` (created when missing) and gives its resolved path
module: taskboard/models.py
examples: (TC-5715) an empty pad image folder and a 2x2 RGB image → `<folder>/paste-001.png`

attach_images
req: to trace
in: Path folder; object grabbed
out: AttachResult result
func: the clipboard's answer as saved pad images — a PIL image becomes the next `paste-NNN.png`; a list of paths is filtered to existing images and each one is COPIED (never moved) in list order; `None` and an empty list give `No image found in the clipboard.`, a list without a usable image gives `Clipboard holds no image files.`
module: taskboard/inbox.py
examples: (TC-5716) a list of two existing PNG paths → two names in list order, both sources still on disk
examples: (TC-5718) `["C:/shots/report.pdf", "C:/shots/gone.png"]` → notice `Clipboard holds no image files.`

note_task
req: to trace
in: str text
out: NoteTask task
func: the note read as a task — its title by `_title_row`, its notes by `_task_fields` with every image line left out, its image names once each
module: taskboard/inbox.py
examples: (TC-5728) `s1_note` → title `Reindex the nightly ingest`, notes `the pipeline stalled on https://pipeline.example.com/runs/42 again`

_task_fields
req: to trace
in: str text; set[str] moved
out: tuple(str title, str notes)
func: the title and notes a dump writes — the title line's visible text, then every other line except the moved image lines, verbatim, outer blank lines dropped, controls removed; one function for the dump and the undo's changed-check
module: taskboard/inbox.py
examples: (TC-5728) `s1_note` with nothing moved → notes `the pipeline stalled on https://pipeline.example.com/runs/42 again`, the URL-only line kept

_dump_open
req: to trace
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into the open board through `live.add_task` and the app's save path — the read checks, the project checks, the images copied into the task's folder, the task built with the title, the notes and the image paths, one save
module: taskboard/inbox.py
examples: (TC-5725) `s1_note` filed into a project → a task titled `Reindex the nightly ingest` with `urls` `[]`

_dump_other
req: to trace
in: DumpTarget target; NoteTask nt; str note; str? project_id; str? clean_name; str project_name; Path folder
out: DumpOutcome outcome
func: the dump into another board under the lock — fresh read, stamp checks, the same project and image checks, `save_atomic`, then the birth record
module: taskboard/inbox.py
examples: (TC-5725) `s2_note` filed into another board → the saved task has `urls` `[]`

_unchanged
req: to trace
in: Board board; Task task; dict entry; str title; str notes
out: bool same
func: whether `task` is the whole record its dump wrote — every field at its default except title, project, phase, notes, images, id and created
module: taskboard/inbox.py
examples: (TC-5727) the task an `s1_note` filing created, read back → same `True`

undo_dump
req: to trace
in: dict entry; Board? live; Path folder
out: UndoOutcome outcome
func: undoes the dump the entry records on the open board or on its file, moving the images back to the pad's folder and giving the restored note; the states `undone`, `gone`, `changed`, `needed` and `failed`
module: taskboard/inbox.py
examples: (TC-5727) the record of an `s1_note` filing → state `undone` and the note text back
examples: (TC-5727) the same record when the task gained a link since → state `changed`

rail_rows
req: to trace
in: list notes; int? cur; int width; bool wide; int dumped
out: Text rows
func: the suggestion rail — per note one title row, the `→` destination row and the `why` row, the `or` row on the cursor's note, a spacer per note when wide, and the shipped `✓ dumped N` line last; the title row carries `  ▣ N` when the note has images and no link count at all
module: taskboard/app.py
examples: (TC-5722) `s1_note` alone in a 120-column pad → a row `1 Reindex the nightly ingest` with no `↗`
examples: (TC-5722) a note with two URLs and one image → the row ends `  ▣ 1`

TaskboardApp._paint
req: to trace
in: TaskboardApp self
out: None
func: reads the pad into one `RailNote` per note (`note_task` for the title and the image count, `options_for` and `chosen` for the destination), then paints the head, the rail, the key row and the divider notice
module: taskboard/app.py
examples: (TC-5722) `s1_note` in the pad → a `RailNote` titled `Reindex the nightly ingest` with `images` `0`

TaskboardApp.action_paste_text
req: to trace
in: TaskboardApp self
out: None
func: `ctrl+v` — the focus guard (`Focus the pad to paste into.`), `grab_clipboard_text()`, `Clipboard has no text.` when it gives nothing, else the text inserted at the cursor; the terminal's own bracketed paste never comes through here
module: taskboard/app.py
examples: (TC-5706) every reader missing → the notice `Clipboard has no text.` and the pad unchanged
examples: (TC-5708) a bracketed paste of `a\nb` → the pad holds `a\nb` and `grab_clipboard_text` was never called

TaskboardApp.action_copy_text
req: to trace
in: TaskboardApp self
out: None
func: `ctrl+c` — the focus guard (`Focus the pad to copy from.`), `Nothing selected to copy.`, then `stash_clipboard_text(selection)`: `Copied 11 characters.` on success, `The clipboard could not be written.` on failure
module: taskboard/app.py
examples: (TC-5713) every writer missing → the notice `The clipboard could not be written.`

TaskboardApp.action_image
req: to trace
in: TaskboardApp self
out: None
func: `alt+i` — `attach_images(inbox.images_dir, grab_clipboard_image())`, the notice when it gives one, else one `img: <name>` line per name after the note's last non-blank line, then the store written
module: taskboard/app.py
examples: (TC-5717) Pillow answering `None` → the notice `No image found in the clipboard.` and no `img:` line
examples: (TC-5715) Pillow answering an image → the note's last line is `img: paste-001.png`

valid_url
req: to trace
in: str? url
out: str? url
func: the shared link rule — stripped, starting `http://` or `https://`, holding no space, tab, newline, `[` or `]`; the first URL of a task feeds the OSC-8 link target
module: taskboard/views.py
examples: (TC-5720) `(https://vendor.example.com/q1)` → `None`
examples: (TC-5720) `https://vendor.example.com/q1` → `https://vendor.example.com/q1`

## Entities

[Data: NoteTask]
in: tuple[str, str, list[str]]
desc: a note as its task fields — `title`, `notes`, `images`; no URL field today

[Data: RailNote]
in: tuple[str, int, list, object, list]
desc: one rail note as the view paints it — `title`, `images` (the count), `options`, `chosen`, `hits`; no link count today

## Edges

TaskboardApp.action_paste_text ──▶ grab_clipboard_text
TaskboardApp.action_copy_text ──▶ stash_clipboard_text
TaskboardApp.action_image ──▶ grab_clipboard_image
TaskboardApp.action_image ──▶ attach_images
TaskboardApp._paint ──▶ rail_rows
_dump_open ──▶ _task_fields
_dump_other ──▶ _task_fields
undo_dump ──▶ _task_fields
note_task ──▶ _task_fields
