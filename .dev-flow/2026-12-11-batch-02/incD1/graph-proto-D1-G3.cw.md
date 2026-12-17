# Code-Wire prototype — incD1 group G3 (app.py) — the rail's count and the pad's keys

Only the differences from `graph-baseline-D1.cw.md`. TODAY Friday 2026-12-11; every example is in
`incD1/examples/examples.json`. Reads `NoteTask.urls` from G2. The count's words are R-E1-21; the
three keys are named here unchanged because they show the shipped notices and carry the bracketed
paste (LLR-5501.6, LLR-5501.8, LLR-5502.5, LLR-5503.4), which do not move in this increment.

## Nodes

RailNote
req: HLR-5505, LLR-5505.1
in: str title; int images; list? options; object? chosen; list hits; int links
out: RailNote note
func: CHANGED: one more field, `links` — the note's URL count, so the row builder counts nothing itself; the shipped `title`, `images`, `options`, `chosen` and `hits` stay, and there is still no flag field (ARCH-4)
module: taskboard/app.py
examples: (TC-5722) `s1_note`'s fields with `links` `2` → a note row `1 Reindex the nightly ingest  ↗ 2 links`
examples: (TC-5723) `s7_note`'s fields with `links` `0` → a row `1 No link here`, no `↗`

rail_rows
req: HLR-5505, LLR-5505.1, LLR-5505.2, LLR-5505.3
in: list notes; int? cur; int width; bool wide; int dumped
out: Text rows
func: CHANGED: the title row gains `  ↗ 1 link` for one URL, `  ↗ N links` for two to 99 and `  ↗ 99+ links` above 99 (R-E1-21), two spaces after the title and before any `  ▣ N`; nothing is drawn for a note with no URL, and every other row, the cursor's `▌` and the shipped `✓ dumped` line stay as they are
module: taskboard/app.py
examples: (TC-5722) one note of `one_url_note` in a 120-column rail → the row `one_url_rail` (`1 Reindex the nightly ingest  ↗ 1 link`)
examples: (TC-5722) `s1_note` with the cursor on it → the row `s1_rail_cur` (`▌1 Reindex the nightly ingest  ↗ 2 links`)
examples: (TC-5722) a note of two URLs and one image → the row `s1_rail_images` (`6 Documentar la API del portal  ↗ 2 links  ▣ 1`), the count before the `▣`
examples: (TC-5723) `s7_note` alone → the row `s7_rail` (`1 No link here`) and no `↗` in the rail
examples: (TC-5724) `s4_note` (100 URLs) → the row `s4_rail` (`1 Sweep the rail  ↗ 99+ links`)
examples: (TC-5724) `s99_note` (99 URLs) → the row `s99_rail` (`1 Nearly a hundred  ↗ 99 links`)
examples: (TC-5720) `s5_note` (one URL of 2000 characters) → the row `s5_rail` (`1 A very long link  ↗ 1 link`)
examples: (TC-5720) `s5_over_note` (2001 characters, not a link) → the row `s5_over_rail` (`1 A very long link`)

TaskboardApp._paint
req: HLR-5505, LLR-5505.1
in: TaskboardApp self
out: None
func: CHANGED: builds `RailNote(nt.title, len(nt.images), opts, chosen, hits, len(nt.urls))` from the `note_task(p.text)` it already computes, so the count reaches the rail with no second pass over the note
module: taskboard/app.py
examples: (TC-5722) a pad holding `s1_note` → the rail note's `links` `2` and the row `s1_rail`
examples: (TC-5723) a pad holding `s7_note` → the rail note's `links` `0` and the row `s7_rail`

TaskboardApp.action_paste_text
req: HLR-5501, LLR-5501.6, LLR-5501.8
in: TaskboardApp self
out: None
func: UNCHANGED, and named here for the two requirements it carries: `ctrl+v` with the focus guard, the refusal `Clipboard has no text.` when `grab_clipboard_text()` gives nothing and the pad untouched, else the text inserted at the cursor; the terminal's own bracketed paste reaches the pad without this key and without a clipboard read
module: taskboard/app.py
examples: (TC-5706) every reader missing → the notice `Clipboard has no text.` (`paste_refusal`) and the pad text unchanged
examples: (TC-5708) a bracketed paste of `a\nb` → the pad holds `a\nb` at the cursor and `grab_clipboard_text` was never called

TaskboardApp.action_copy_text
req: HLR-5502, LLR-5502.5
in: TaskboardApp self
out: None
func: UNCHANGED, and named here for the refusal it carries: `ctrl+c` with the focus and selection guards, then `stash_clipboard_text(selection)` — `Copied N characters.` on success, `The clipboard could not be written.` when no writer accepted the text
module: taskboard/app.py
examples: (TC-5713) every writer missing → the notice `The clipboard could not be written.` (`copy_refusal`) and the pad unchanged
examples: (TC-5711) `wl-copy` exiting 0 for an 11-character selection → the notice `copy_notice` (`Copied 11 characters.`)

TaskboardApp.action_image
req: HLR-5503, LLR-5503.2, LLR-5503.4
in: TaskboardApp self
out: None
func: UNCHANGED, and named here for the two requirements it carries: `alt+i` calls `attach_images(inbox.images_dir, grab_clipboard_image())`, shows the notice it gives and attaches nothing, else writes one `img: <name>` line per name after the note's last non-blank line
module: taskboard/app.py
examples: (TC-5717) Pillow answering `None`, then raising → the notice `image_notice` (`No image found in the clipboard.`) both times, no `img:` line, the pad unchanged
examples: (TC-5715) Pillow answering a 2x2 image → the note's last line is `image_line` (`img: paste-001.png`) and the file is in the pad's image folder

## Entities

[Data: RailNote]
in: tuple[str, int, list, object, list, int]
desc: one rail note as the view paints it — `title`, `images`, `options`, `chosen`, `hits`, and the new `links` (the note's URL count)

[Interface: NoteTask.urls]
desc: the note's distinct URLs, provided by G2's `note_task`; `_paint` reads its length into `RailNote.links`

## Edges

TaskboardApp._paint ──▶ rail_rows
TaskboardApp._paint ──▶ note_task
TaskboardApp._paint ──▶ RailNote
rail_rows ──▶ RailNote
TaskboardApp.action_paste_text ──▶ grab_clipboard_text
TaskboardApp.action_copy_text ──▶ stash_clipboard_text
TaskboardApp.action_image ──▶ attach_images
