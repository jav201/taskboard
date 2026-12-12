# Requirements — taskboard — incD1, images and URLs, Windows first (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-1 … R-E1-6, and the
round-2 rulings on this increment's open questions, R-E1-21 … R-E1-24).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5501, HLR-5501..5507, LLR-5501.n..5507.n, AT-5501..5505, TC-5701..5732.
> - Test cases are numbered in reading order, one per LLR: LLR-5501.1–.8 → TC-5701..5708,
>   LLR-5502.1–.5 → TC-5709..5713, LLR-5503.1–.5 → TC-5714..5718, LLR-5504.1–.3 → TC-5719..5721,
>   LLR-5505.1–.3 → TC-5722..5724, LLR-5506.1–.3 → TC-5725..5727, LLR-5507.1–.3 → TC-5728..5730;
>   the requirement R-E1-23 adds takes the next free id, LLR-5507.4 → TC-5731, and the one
>   R-E3-1 adds (LLR-5504.4) takes the next free id after the range, TC-5732.
>
> Commission: `COMMISSION.md` (incD1, US-5501, the owner's «Dale prioridad a windows sobre linux»).
> Rulings implemented here: R-E1-1 (the layout untouched), R-E1-2 (Windows first, every platform
> branch faked), R-E1-3 (text paste), R-E1-4 (text copy), R-E1-5 (image paste), R-E1-6 (URLs),
> R-E1-21 (the count's word: `↗ 1 link`), R-E1-22 (a line of only URLs leaves the text), R-E1-23
> (a URL-only first line stays the title), R-E1-24 (an empty answer falls through to the next
> reader).
> Nothing else from the rulings file is in this increment: the rail's colours, the header's counts,
> the recent block and the pad's highlights are incD4's; the append to an existing task is incD2's.
>
> Every count, URL list, notes text and rail row quoted in a threshold is read from
> `incD1/examples/examples.json`, produced by `examples/compute_examples.py` (run with the project
> interpreter; it imports the tree's real `views.valid_url`, `models.strip_controls` and
> `inbox._title_row` with `HOME` moved to a temporary folder). No URL list, count or notes text here
> is typed by hand. TODAY is the frozen Friday 2026-12-11, recorded in `examples.json` for the
> record: incD1 has no date in it.
>
> Round 2 added three samples to that script: `s8` (a URL-only first line, R-E1-23), `s9` (two URLs
> on one line, R-E1-22) and `s10` (the 50-URL cap reached on a line holding two URLs), and changed
> the rail row builder to `↗ 1 link` for one URL (R-E1-21).
>
> Round 3 (E3) applied: R-E3-1 (the `url_spans` line seam, and `note_urls` with no cap), R-E3-3
> (the kept record's optional `urls`, read leniently), E3-incD1-2 (the `note_task` example),
> E3-incD1-4 (the supersession of LLR-4404.3/LLR-4404.31 and TC-4531's re-baseline, §8) and
> E3-incD1-5 (AT-5501's second stage asserts the note its steps build).

## 1. Scope

**In:**
- The pad's text paste (`ctrl+v`): the platform's read order, the fall-through between tools, the
  refusal, the cleaning and the cap, and the terminal's bracketed paste beside it.
- The pad's text copy (`ctrl+c`): the platform's write order, the fall-through, the notice.
- The pad's image paste (`alt+i`): Pillow on every platform, the four answers, the refusals.
- A note's URLs: what counts as one, the rail's `↗ <N> links` beside the note's title, and on
  filing the task's links and the notes text.

**Not in:**
- Appending a note to an existing task, and the toast naming the links added (incD2).
- The header's counts, the recent block, the rail's colours and the pad's highlights (incD4).
- The waiting line and its rail entry (incD3).
- Any re-layout of the pad (R-E1-1; round 1's verdict).
- The owner's manual Windows checklist: the conductor writes it into the batch's review page
  (R-E1-2); this increment only fixes the branches and their faked tests.
- The mouse (batch 5, commission's out of scope).

**Definitions.**
- *The platform*: the branch `sys.platform` names — `win32` (Windows), `darwin` (macOS), anything
  else (Linux, both sessions).
- *Wayland session*: `WAYLAND_DISPLAY` is present in the environment and not empty (the truthiness
  test Pillow's own `ImageGrab.grabclipboard()` uses, `PIL/ImageGrab.py`).
- *The one control-byte rule*: `strip_controls` (`models.py:530`) — a string loses every C0 byte
  but tab and newline, DEL and every C1 byte; every other character is kept.
- *Paste text*: a reader's stdout decoded as UTF-8 with `replace`, then the one control-byte rule,
  then cut to its first 100,000 characters (`_MAX_PASTE_CHARS`, `models.py:527`); nothing left ⇒
  no text. An answer that leaves nothing is *empty*: the reader exited 0 and its text, after the
  one control-byte rule, holds no character. An empty answer is not taken — the next reader is
  tried (R-E1-24).
- *URL*: a token of the note is *a URL* when, once the one control-byte rule has been applied to
  it, it passes `views.valid_url` (`views.py:273`: it starts `http://` or `https://` and holds no
  space, tab, newline, `[` or `]`) **and** it is at most 2,000 characters long. A *token* is a
  maximal run of non-whitespace characters; detection splits the note on whitespace.
- *A note's URLs*: the distinct URLs of its text (title line included), each once, in order of
  first appearance, read line by line through `url_spans` and with **no cap** (R-E3-1). Distinct
  means equal strings: no case folding, no normalising of query or fragment. The 50 belongs to
  what a *filing* writes (LLR-5506.2), never to the count.
- *A URL span* (R-E3-1): `url_spans(line)` gives the character spans, in order, of the line's
  tokens that are URLs by this definition; a token longer than 2,000 characters has no span.
  `note_urls` is built on it, and incD4's underline marks exactly these spans.
- *URL-only line*: a line whose only non-whitespace content is one or more URLs (R-E1-22), each
  separated from the next by whitespace, and nothing else. A line holding a URL inside a sentence
  is not one.
- *A note*: the text between two divider lines of the pad (`inbox.is_divider`,
  `DIVIDER_RE = _{4,}`); its *title line* is its first line that is not an image line and is not
  blank (`inbox._title_row`, unchanged).
- *The shipped title rule*: the title line becomes the task's title; every other line becomes its
  notes (image lines left out). incD1 changes only which lines the notes keep (LLR-5507). A first
  text line that is only a URL is still the title (R-E1-23): it is not skipped and not removed, and
  its URL is counted and filed like any other.
- `<N>`: a decimal count without leading zeros. `↗` is U+2197, `▣` U+25A3, `▌` U+258C.
- *The link count's words* (R-E1-21): `↗ 1 link` for one, `↗ <N> links` for two to 99, `↗ 99+
  links` above 99, nothing for none.
- *Notices (exact, shipped):*
  - paste with no text: `Clipboard has no text.`
  - paste with the focus elsewhere: `Focus the pad to paste into.`
  - copy with the focus elsewhere: `Focus the pad to copy from.`
  - copy with nothing selected: `Nothing selected to copy.`
  - copy succeeded: `Copied <N> characters.` (N = the selection's length, plural word always)
  - copy failed: `The clipboard could not be written.`
  - image with none: `No image found in the clipboard.`
  - image with the cursor on a divider or an empty note: `No note under the cursor.`
  - image answer with no image file: `Clipboard holds no image files.`
  - an image that cannot be saved: `The image could not be saved: <reason>`

## 2. Source user story

- **US-5501.** While capturing, I paste a URL or an image into a note on Windows (and on Linux),
  and when the note is filed the URLs become the task's links and the images its images.

## 3. High-level requirements

### HLR-5501 — `ctrl+v` reads the OS clipboard through the platform's first working reader
- **Traceability:** US-5501 · COMMISSION incD1 · R-E1-2 · R-E1-3 · R-E1-24.
- **Statement:** The system shall read the OS clipboard's text on `ctrl+v` through the platform's
  first working reader — the Win32 API on Windows, `pbpaste` on macOS, and `wl-paste`, `xclip`,
  `xsel` on Linux (Wayland first) — skipping a reader that finds nothing, and insert the cleaned
  text at the pad's cursor.
- **Validation:** `test` — layer 0 over `models.grab_clipboard_text` with the platform, the
  environment and the process seam faked; the key through the pilot.
- **Numeric pass threshold:** all LLR-5501.n thresholds.
- **Acceptance test(s):** AT-5501, AT-5505.
- **Negative control:** keep the base's single tool list (`pbpaste`, `xclip`, `xsel`) on every
  platform: TC-5703, TC-5704 RED.

### HLR-5502 — `ctrl+c` writes the OS clipboard through the platform's first working writer
- **Traceability:** US-5501 · R-E1-2 · R-E1-4.
- **Statement:** The system shall write the pad's selection to the OS clipboard on `ctrl+c` through
  the platform's first working writer — Win32 on Windows, `pbcopy` on macOS, `wl-copy`, `xclip`,
  `xsel` on Linux (Wayland first) — and say so, or say it could not.
- **Validation:** `test` — layer 0 over `models.stash_clipboard_text` with the platform, the
  environment and the process seam faked; the key through the pilot.
- **Numeric pass threshold:** all LLR-5502.n thresholds.
- **Acceptance test(s):** AT-5503.
- **Negative control:** keep the base's single `try` around `xclip` only: TC-5711, TC-5712 RED.

### HLR-5503 — `alt+i` attaches the clipboard's image through Pillow on every platform
- **Traceability:** US-5501 · R-E1-2 · R-E1-5.
- **Statement:** The system shall attach the clipboard's image on `alt+i` from Pillow's
  `ImageGrab.grabclipboard()`, on every platform, as `img:` lines in the cursor's note, and refuse
  with the shipped notice when the clipboard holds no image.
- **Validation:** `test` — layer 0 over `models.grab_clipboard_image` and `inbox.attach_images`
  with Pillow's answer faked per platform; `alt+i` through the pilot.
- **Numeric pass threshold:** all LLR-5503.n thresholds.
- **Acceptance test(s):** AT-5504.
- **Negative control:** answer `None` for a bitmap, or raise out of the seam: TC-5714, TC-5717 RED.

### HLR-5504 — a note's URLs are its whole `http(s)` tokens, once each
- **Traceability:** US-5501 · R-E1-6 (bullet 1, bullet 5).
- **Statement:** The system shall count a note's URLs as its whitespace-separated `http(s)` tokens,
  once each, in order of first appearance, leaving out every token that is bracketed or that is
  longer than 2,000 characters.
- **Validation:** `test` — layer 0 over the URL rule and `inbox.note_task`.
- **Numeric pass threshold:** all LLR-5504.n thresholds.
- **Acceptance test(s):** AT-5501, AT-5502.
- **Negative control:** count every occurrence, or drop the 2,000-character limit: TC-5720,
  TC-5721 RED.

### HLR-5505 — the rail shows the note's link count beside its title
- **Traceability:** US-5501 · R-E1-6 (bullet 2) · R-E1-21 · the round-2 frame
  `prototypes/capture_pad/shots/v2_pad/pasted-196x62.txt`.
- **Statement:** The system shall show the note's link count beside its title in the rail — `↗ 1
  link` for one URL, `↗ <N> links` for two to 99, `↗ 99+ links` above 99 — and nothing when the
  note has no URL.
- **Validation:** `test` — layer 0 over `rail_rows`; the rail through the pilot.
- **Numeric pass threshold:** all LLR-5505.n thresholds.
- **Acceptance test(s):** AT-5501.
- **Negative control:** count the note's lines, or draw the count at zero, or write `↗ 1 links`:
  TC-5722, TC-5723, TC-5724 RED.

### HLR-5506 — filing writes the note's URLs into the task's links
- **Traceability:** US-5501 · R-E1-6 (bullet 3).
- **Statement:** The system shall write a filed note's URLs, in order of first appearance, into the
  new task's links, at most 50 per note, and keep `alt+u`'s undo of that filing working.
- **Validation:** `test` — layer 0 over `inbox.dump_note` on a board file; `alt+d`/`alt+n` and
  `alt+u` through the pilot.
- **Numeric pass threshold:** all LLR-5506.n thresholds.
- **Acceptance test(s):** AT-5502.
- **Negative control:** create the task with no links: TC-5725 RED; write all 52: TC-5726 RED.

### HLR-5507 — a URL-only line leaves the notes text; a URL in a sentence stays
- **Traceability:** US-5501 · R-E1-6 (bullet 4) · R-E1-22 · R-E1-23.
- **Statement:** The system shall leave out of the filed task's notes every line that holds only
  URLs when the filing wrote all of them into the links, keep every line that holds a URL inside a
  sentence unchanged, keep the URL-only lines holding a URL the filing did not write, and keep a
  URL-only first line as the task's title.
- **Validation:** `test` — layer 0 over `inbox.dump_note` on a board file; the task's notes through
  the pilot.
- **Numeric pass threshold:** all LLR-5507.n thresholds.
- **Acceptance test(s):** AT-5502.
- **Negative control:** keep every URL-only line, drop every line holding a URL, or skip a URL-only
  first line as the title: TC-5728, TC-5729, TC-5731 RED.

## 4. Low-level requirements

### 4.1 The pad's text paste (HLR-5501)

- **LLR-5501.1 — Event.** When `ctrl+v` is pressed on Windows, the system shall read the
  clipboard's text with the Win32 API and start no process.
  - Threshold: with the Win32 read seam faked to answer `pasted from the os`, the pad holds
    `pasted from the os` and the process seam is never called; 2/2.
  - *NC:* send Windows through the Linux tool list → a process runs and the Win32 seam is never
    called: RED. (TC-5701)
- **LLR-5501.2 — Event.** When `ctrl+v` is pressed on macOS, the system shall read the clipboard's
  text by running `pbpaste`.
  - Threshold: with `sys.platform` faked to `darwin` and the process fake answering `pbpaste` with
    `clip from pbpaste`, the pad holds it and the only argv run is `pbpaste`'s
    (`examples.json` `readers_macos`); 1/1.
  - *NC:* run `xclip` on macOS → the argv is `xclip`'s: RED. (TC-5702)
- **LLR-5501.3 — Event.** When `ctrl+v` is pressed on Linux in a Wayland session, the system shall
  run `wl-paste --no-newline`, then `xclip -selection clipboard -o`, then `xsel -b -o`, in that
  order, and take the text of the first that exits 0 with a non-empty answer.
  - Threshold: (`examples.json` `readers_wayland`) `wl-paste` exiting 0 with `wayland text` → the
    pad holds it and no other tool ran; `wl-paste` missing → xclip's `x11 text` is taken; xclip
    exiting 1 → xsel's `xsel text` is taken; `wl-paste` exiting 0 with empty output → xclip runs
    and its text is taken (R-E1-24); 4/4.
  - *NC:* keep the base's order (`pbpaste`, `xclip`, `xsel`) → `wl-paste` never runs: RED;
    take an empty success as the answer → the pad refuses while xclip held text: RED. (TC-5703)
- **LLR-5501.4 — Event.** When `ctrl+v` is pressed on Linux outside a Wayland session, the system
  shall run `xclip -selection clipboard -o` then `xsel -b -o`, and neither `wl-paste` nor
  `pbpaste`.
  - Threshold: (`examples.json` `readers_x11`) with `WAYLAND_DISPLAY` removed, xclip's `x11 text`
    is taken and the argv log holds neither `wl-paste` nor `pbpaste`; with `WAYLAND_DISPLAY` set
    to the empty string, the argvs are `readers_x11` and xclip's text is taken (the session test
    is truthiness, not presence); 3/3.
  - *NC:* try `wl-paste` first whatever the session → `wl-paste` appears in the log: RED.
    (TC-5704)
- **LLR-5501.5 — Unwanted.** If a reader is missing, fails to start, exits non-zero, or runs longer
  than 2 s, then the system shall go on to the next reader and raise nothing.
  - Threshold: every reader missing → the call returns and the refusal path is taken, no exception;
    xclip timing out → xsel's text is taken; 2/2.
  - *NC:* let the first reader's `OSError` escape the loop → the call raises: RED. (TC-5705)
- **LLR-5501.6 — Unwanted.** If no reader yields text (every reader failed, exited non-zero or
  answered empty, or the paste text is empty once cleaned), then the system shall show `Clipboard
  has no text.` and leave the pad unchanged.
  - Threshold: every reader missing → the notice is exactly `Clipboard has no text.`
    (`examples.json` `paste_refusal`) and the pad text is unchanged; every reader exiting 0 with
    empty output → the same notice, the same pad (R-E1-24); 2/2.
  - *NC:* insert nothing and say nothing → no notice: RED. (TC-5706)
- **LLR-5501.7 — Unwanted.** If the clipboard's text holds a control character or is longer than
  100,000 characters, then the system shall insert it with every control character removed and cut
  to its first 100,000 characters.
  - Threshold: a text holding `\x1b` and `\x7f` inserts with neither; a 100,001-character text
    inserts exactly 100,000 characters (`examples.json` `paste_cap_chars`); 2/2.
  - *NC:* insert the raw clipboard text → the ESC reaches the pad and its length is 100,001: RED.
    (TC-5707)
- **LLR-5501.8 — Event.** When the pad receives the terminal's bracketed paste, the system shall
  insert the pasted text at the pad's cursor and read no clipboard.
  - Threshold: a `Paste` event carrying `a\nb` → the pad holds `a\nb` at the cursor and the
    clipboard read seam is never called; 1/1.
  - *NC:* route the terminal's paste through the clipboard reader (a plausible "one path"
    refactor) → the pad holds the clipboard's text instead: RED. (TC-5708)

### 4.2 The pad's text copy (HLR-5502)

- **LLR-5502.1 — Event.** When `ctrl+c` is pressed on Windows with a selection, the system shall
  write it with the Win32 API and start no process.
  - Threshold: with the Win32 write seam faked to succeed, the pad's 11-character selection is
    reported as `Copied 11 characters.` (`examples.json` `copy_notice`), the seam received the
    selection, and the process seam is never called; 3/3.
  - *NC:* run `xclip` on Windows → a process starts and the Win32 seam stays uncalled: RED.
    (TC-5709)
- **LLR-5502.2 — Event.** When `ctrl+c` is pressed on macOS, the system shall write the selection by
  running `pbcopy` with it on stdin, and try no other tool.
  - Threshold: with `sys.platform` faked to `darwin`, `pbcopy` exiting 0 → `Copied 11 characters.`;
    `pbcopy` exiting 1 → `The clipboard could not be written.` (`copy_refusal`) and no second
    process runs (`examples.json` `writers_macos`); 2/2.
  - *NC:* fall through to `xsel` on macOS → a second process runs on the failing path: RED.
    (TC-5710)
- **LLR-5502.3 — Event.** When `ctrl+c` is pressed on Linux in a Wayland session, the system shall
  run `wl-copy`, then `xclip -selection clipboard -i`, then `xsel -b -i`, in that order, and take
  the first that exits 0.
  - Threshold: (`examples.json` `writers_wayland`) `wl-copy` exiting 0 → only `wl-copy` ran and
    `Copied 11 characters.`; `wl-copy` missing → xclip received the bytes; xclip exiting 1 → xsel
    received them; 3/3.
  - *NC:* keep the base's `pbcopy`/`xclip` list → `wl-copy` never runs: RED. (TC-5711)
- **LLR-5502.4 — Unwanted.** If a writer is missing, fails to start, exits non-zero, or runs longer
  than 2 s, then the system shall go on to the next writer and raise nothing.
  - Threshold: outside a Wayland session with `xclip` missing → `xsel` receives the selection and
    the copy reports success; both missing → the call returns failure, no exception; 2/2.
  - *NC:* keep the base's one `try` around the first writer → a missing `xclip` fails without
    trying `xsel`: RED. (TC-5712)
- **LLR-5502.5 — Unwanted.** If no writer accepts the text, then the system shall show
  `The clipboard could not be written.` and leave the pad unchanged.
  - Threshold: every writer missing → the notice is exactly `The clipboard could not be written.`
    (`copy_refusal`) and the pad text is unchanged; 1/1.
  - *NC:* report success when every writer failed → no notice: RED. (TC-5713)

### 4.3 The pad's image paste (HLR-5503)

- **LLR-5503.1 — Ubiquitous.** The system shall take `alt+i`'s answer from Pillow's
  `ImageGrab.grabclipboard()` on Windows, macOS and Linux alike, and start no clipboard process of
  its own.
  - Threshold: with Pillow's seam faked to answer a bitmap under each of `win32`, `darwin` and
    `linux`, the pad's note gains `img: paste-001.png` (`examples.json` `image_line`) and the
    process seam is never called; 3/3.
  - *NC:* read the image with our own `wl-paste -t image` on Linux → the Pillow seam is never
    called: RED. (TC-5714)
- **LLR-5503.2 — Event.** When `alt+i` is pressed and the answer is an image, the system shall save
  it as `paste-NNN.png` in the pad's image folder and add one `img: <name>` line after the note's
  last non-blank line.
  - Threshold: the cursor on a two-line note in a pad of two notes → the note's last line is
    `img: paste-001.png` and `inbox-images/paste-001.png` exists; the next note is unchanged; 2/2.
  - *NC:* append the line at the end of the pad instead of the note → the line lands in the next
    note: RED. (TC-5715)
- **LLR-5503.3 — Event.** When the answer is a list of file paths, the system shall copy each
  existing file whose suffix is an image into the pad's image folder, in list order, and add one
  `img: <name>` line per copied file.
  - Threshold: a list of two existing PNG paths → two `img:` lines in list order, both files in
    the pad's image folder, and both sources still on disk; 3/3.
  - *NC:* move the files instead of copying them → the source is gone: RED. (TC-5716)
- **LLR-5503.4 — Unwanted.** If Pillow is missing, refuses to read the clipboard, or answers
  `None`, then the system shall show `No image found in the clipboard.` and attach nothing.
  - Threshold: an exception out of the seam and a `None` answer → the notice is exactly
    `No image found in the clipboard.` (`image_notice`), the pad is unchanged, and no file is added
    to the pad's image folder; 2/2.
  - *NC:* let the seam's exception escape → `alt+i` raises: RED. (TC-5717)
- **LLR-5503.5 — Unwanted.** If the answer is a list holding no existing file with an image
  suffix, then the system shall show `Clipboard holds no image files.` and attach nothing.
  - Threshold: `["C:/shots/report.pdf", "C:/shots/gone.png"]` → the notice is exactly
    `Clipboard holds no image files.` (`image_files_notice`) and the pad gains no `img:` line; 2/2.
  - *NC:* attach a name for the non-image path → an `img: report.pdf` line appears: RED.
    (TC-5718)

### 4.4 What counts as a note's URL (HLR-5504)

- **LLR-5504.1 — Ubiquitous.** The system shall read a note's URLs as its whitespace-separated
  tokens that, once the one control-byte rule has been applied to them, start `http://` or
  `https://` and hold no `[` or `]`, keeping their order of first appearance.
  - Threshold: (`examples.json`) `s1_note` → `s1_urls` (the sentence's URL, then the URL-only
    line's); `s6`'s token `https://ctl.example/a\x01b` → `https://ctl.example/ab` (`s6_urls`); 3/3.
  - *NC:* read the raw token without the control rule → the filed URL keeps the `\x01`: RED.
    (TC-5719)
- **LLR-5504.2 — Unwanted.** If a token holds `[` or `]`, or is longer than 2,000 characters, then
  the system shall not treat it as a URL: it stays text and is not counted.
  - Threshold: (`examples.json`) `(https://vendor.example.com/q1)` is not a link
    (`bracket_is_link` false); a 2,000-character URL is one (`s5_is_link` true, its rail row
    `s5_rail` = `1 A very long link  ↗ 1 link`); a 2,001-character URL is not (`s5_over_is_link`
    false, `s5_over_rail` = `1 A very long link`); 4/4.
  - *NC:* drop the 2,000-character limit (`valid_url` alone) → the 2,001-character token is
    counted: RED. (TC-5720)
- **LLR-5504.3 — Event.** When the same URL appears more than once in a note, the system shall
  count it once, at its first appearance, through a `seen` set, so the pass is linear in the
  note's length.
  - Threshold: (`examples.json`) `s2_note` (its `q1` twice on its own lines plus once bracketed) →
    `s2_urls` = `[https://vendor.example.com/q1, http://short.example/x]` and `s2_rail` =
    `2 Quote for the vendor  ↗ 2 links`; 2/2.
  - *NC:* count every occurrence → `↗ 4 links`: RED. (TC-5721)
- **LLR-5504.4 — Event.** When a line's URL spans are needed (the seam `url_spans`, which
  `note_urls` is built on), the system shall give the character spans of that line's tokens that
  are URLs, in order, through the one control-byte rule and `views.valid_url`, a token longer than
  2,000 characters having no span (R-E3-1).
  - Threshold: (`examples.json`) `s1_note`'s second line → `s1_line2_spans` = `[[24, 60]]` (the
    URL inside the sentence); `s9_note`'s second line → `s9_line2_spans` = `[[0, 19], [20, 39]]`;
    `s5_over_note`'s 2,001-character token → `s5_over_line2_spans` = `[]`; 3/3.
  - *NC:* return a span for a token over 2,000 characters, or only the line's first URL → the
    spans are `[[0, 2001]]` or miss `[20, 39]`: RED. (TC-5732)

### 4.5 The rail's link count (HLR-5505)

- **LLR-5505.1 — Ubiquitous.** The system shall show `↗ 1 link` for a note holding one URL and
  `↗ <N> links` for one holding two to 99, two spaces after the note's title in the rail and before
  any `▣` image count, where N is the note's URL count (R-E1-21).
  - Threshold: (`examples.json`) `s1_rail` = `1 Reindex the nightly ingest  ↗ 2 links`; the
    cursor's note keeps its `▌` (`s1_rail_cur`); a note with two URLs and one image gives
    `s1_rail_images` = `6 Documentar la API del portal  ↗ 2 links  ▣ 1`; a note with one URL gives
    `one_url_rail` = `1 Reindex the nightly ingest  ↗ 1 link`; 4/4.
  - *NC:* count the note's lines instead of its URLs → `↗ 3 links`: RED; write `↗ 1 links` for one
    URL → RED. (TC-5722, AT-5501)
- **LLR-5505.2 — Ubiquitous.** The system shall show no link count for a note that holds no URL.
  - Threshold: (`examples.json`) `s7_note` → `s7_rail` = `1 No link here`, with no `↗` in the rail
    text; 1/1.
  - *NC:* always draw the count → the row ends `↗ 0 links`: RED. (TC-5723)
- **LLR-5505.3 — Ubiquitous.** The system shall show `↗ 99+ links` for a note with more than 99
  URLs, and the plain count at 99.
  - Threshold: (`examples.json`) the 100-URL note → `s4_rail` = `1 Sweep the rail  ↗ 99+ links`
    (`s4_count` = 100); the 99-URL note → `s99_rail` = `1 Nearly a hundred  ↗ 99 links`; 2/2.
  - *NC:* draw the plain count above 99 → the row reads `↗ 100 links`: RED. (TC-5724)
- **LLR-5505.5 — Unwanted.** If a note's title and its link or image counts are wider than the
  rail, then the system shall cut the title, ending it with `…`, so the counts stay whole at the
  row's end (R-BE-5, added at the batch end from the captures).
  - Threshold: a 64-character title with 2 URLs and 3 images at width 48 → the row ends
    `…  ↗ 2 links  ▣ 3` and is 48 cells; with 1 URL it ends `…  ↗ 1 link`; with no count it is
    cut as before, ending `…`, 48 cells; 3/3.
  - *NC:* cut the whole row instead of the title → the counts are lost: RED. (TC-5734)

### 4.6 Filing carries the URLs into the task's links (HLR-5506)

- **LLR-5506.1 — Event.** When a note is filed into a project, the system shall write the note's
  URLs, in order of first appearance, into the new task's links, and leave the task's project,
  first phase and title as the shipped filing does.
  - Threshold: (`examples.json`) `s1_note` filed into a project → the saved task's `urls` is
    `s1_urls` and its title is `s1_title`; `s2_note` filed → `s2_urls`; the task's phase is the
    board's first phase and its project the chosen one; 5/5.
  - *NC:* create the task with no links (`urls=[]`) → the saved `urls` is empty: RED. (TC-5725)
- **LLR-5506.2 — Unwanted.** If a note holds more than 50 URLs, then the system shall write only
  its first 50 into the task's links.
  - Threshold: (`examples.json`) `s3` (52 URL-only lines) filed → the saved `urls` is
    `s3_urls_filed` (50 entries, `https://cap.example/page-01` … `page-50`); 1/1.
  - *NC:* write all 52 → the saved `urls` holds `page-52`: RED. (TC-5726)
- **LLR-5506.3 — Event.** When `alt+u` undoes the filing of a note that carried URLs, the system
  shall remove the task the filing created and put the note back in the pad, rebuilding the
  expected task's links from the record's optional `urls` key — read leniently, as R-E3-3 says —
  and from `note_urls` of the record's `text` when the record is a shipped eight-key one.
  - Threshold: file `s1_note`, then `alt+u` → the board file no longer holds that task, the pad
    holds `s1_note` again, and the notice begins `Undone: `; the same record with its optional
    `urls` key removed still undoes, the expected links recomputed from `text` (R-E3-3); 4/4.
  - *NC:* compare the task against a record built without its links (the shipped `_unchanged`)
    → the undo refuses with `<title> changed since the dump — undo left it.`: RED. (TC-5727)

### 4.7 Which lines the notes keep (HLR-5507)

- **LLR-5507.1 — Event.** When a note is filed, the system shall leave out of the task's notes
  every URL-only line all of whose URLs the filing wrote into the links, whether the line holds one
  URL or several (R-E1-22).
  - Threshold: (`examples.json`) `s1_note` filed → the task's notes are `s1_notes` (`the pipeline
    stalled on https://pipeline.example.com/runs/42 again`); `s2_note` filed → `s2_notes`; `s9_note`
    (two URLs on one line, both written) filed → `s9_notes` (`and that is all`); 3/3.
  - *NC:* keep the URL-only lines → `s1_note`'s notes end with the status URL: RED; keep a line
    because it holds two URLs → `s9`'s notes start with its two-URL line: RED. (TC-5728)
- **LLR-5507.2 — Ubiquitous.** The system shall keep every line that holds a URL inside a sentence
  in the task's notes unchanged.
  - Threshold: (`examples.json`) `s1_notes` holds its sentence verbatim, and that URL is among the
    links; `s2_notes` holds the line with the bracketed URL, which is not a link; 2/2.
  - *NC:* drop every line that holds a URL → the sentence is gone: RED. (TC-5729)
- **LLR-5507.3 — Event.** When a note holds more than 50 URLs, the system shall keep in the task's
  notes every URL-only line holding a URL the filing did not write, each line whole.
  - Threshold: (`examples.json`) `s3` filed → the task's notes are exactly `s3_notes`
    (`page-51`, then `page-52`), and no line of `page-01` … `page-50` is among them; `s10` filed
    (its 50th URL is the first of a line holding two) → the notes are exactly `s10_notes`
    (`https://cap.example/page-50 https://cap.example/page-51`, then `page-52`), its line holding
    both URLs whole; 3/3.
  - *NC:* leave out all 52 URL-only lines → the notes are empty: RED; drop a multi-URL line because
    one of its URLs was written → `page-51` is gone from `s10`'s notes: RED. (TC-5730)
- **LLR-5507.4 — Event.** When a note's first text line holds only a URL, the system shall keep that
  line as the task's title, count its URL among the note's URLs, and write it into the task's links
  (R-E1-23).
  - Threshold: (`examples.json`) `s8_note` filed → the task's title is `s8_title`
    (`https://title.example/space`), its `urls` is `s8_urls`, its notes are `s8_notes` (`ask about
    the timing`), and the rail row before filing is `s8_rail`
    (`1 https://title.example/space  ↗ 1 link`); 4/4.
  - *NC:* skip a URL-only first line when choosing the title (a plausible "a URL is not a title"
    reading) → the title becomes the second line and the notes hold the URL: RED. (TC-5731)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest over a board file in `tmp_path` (`app.run_test`), pressing
the real keys; `tests/conftest.py` already points `Path.home()` at a temporary folder, and the
board, the pad store and the pad's image folder live under it. Each AT fakes only what is outside
the program — the platform (`sys.platform`), the environment (`WAYLAND_DISPLAY`), the process
(`subprocess.run`, recording each argv) or Pillow's answer — never the app's own functions
(R-E1-2). The pad is filled as a paste would fill it (`pad.text = …`, one edit).

- **AT-5501** — paste a URL and watch the rail. A board in `tmp_path`; `n` opens the capture view;
  `sys.platform` faked to `linux` with `WAYLAND_DISPLAY` set; the process fake answers
  `wl-paste --no-newline` with `https://pipeline.example.com/status`:
  - type `Reindex the nightly ingest`, `enter`, `ctrl+v` → the pad's second line is the URL and no
    other tool ran;
  - the rail's first row is `one_url_rail` (`examples.json`):
    `1 Reindex the nightly ingest  ↗ 1 link`;
  - type a second URL line `https://pipeline.example.com/runs/42` → the row reads
    `↗ 2 links` (`at1_rail`, the same row as `s1_rail`), and the pad's text is `at1_note` — the
    note these steps build (the typed title, the pasted status URL, then `runs/42`), which is not
    `s1_note`.
  - Covers HLR-5501, LLR-5501.3, HLR-5504, LLR-5504.1, HLR-5505, LLR-5505.1.
- **AT-5502** — filing the note writes its links and its notes. A board in `tmp_path`; `n`; the pad
  set to `s1_note`; `alt+n`, a project name `Portal`, `enter`:
  - the board file's new task has `urls` = `s1_urls`, `notes` = `s1_notes`, and the title
    `s1_title`;
  - repeat with `s2_note` in a second project: `urls` = `s2_urls`, `notes` = `s2_notes`;
  - `alt+u` → the second task is gone from the file and the note is back in the pad.
  - Covers HLR-5506, LLR-5506.1/.3, HLR-5507, LLR-5507.1/.2, LLR-5504.1/.2/.3.
- **AT-5503** — copy through the Wayland writer and its fall-through. A board in `tmp_path`; `n`;
  type `copy me out`; select it; `sys.platform` faked to `linux` with `WAYLAND_DISPLAY` set:
  - `ctrl+c` → the `wl-copy` process fake received exactly `copy me out` and the notice is
    `Copied 11 characters.` (`copy_notice`);
  - `WAYLAND_DISPLAY` removed and `wl-copy`/`xclip` made missing → the selection reaches `xsel`
    and the same notice appears (the base's defect: it did not).
  - Covers HLR-5502, LLR-5502.3/.4/.5.
- **AT-5504** — the image paste on each answer. A board in `tmp_path`; `n`; a note typed:
  - Pillow's seam faked to answer an image → `alt+i` adds `img: paste-001.png` as the note's last
    line and the file exists in the pad's image folder;
  - the seam faked to answer `None`, then to raise → `alt+i` shows `No image found in the
    clipboard.` both times and the pad is unchanged.
  - Covers HLR-5503, LLR-5503.1/.2/.4.
- **AT-5505** — the paste's refusal and its cleaning. A board in `tmp_path`; `n`:
  - the process fake answers every reader with exit 1 → `ctrl+v` shows `Clipboard has no text.`
    (`paste_refusal`) and the pad is unchanged;
  - the fake answers `wl-paste` with `\x1b` + 100,001 characters → `ctrl+v` inserts 100,000
    characters (`paste_cap_chars`) and the pad holds no ESC.
  - Covers HLR-5501, LLR-5501.6/.7.

## 6. Slice of functions to change (verified at file:line on the copy's base)

`R-E1-1` keeps the layout: no Compose tree, no CSS and no key surface changes in this increment.

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | models.py | `_text_readers()` (new, beside `grab_clipboard_text` `models.py:692`) | new: the platform's read order — `pbpaste` on macOS; `wl-paste --no-newline`, `xclip -selection clipboard -o`, `xsel -b -o` on a Wayland session; xclip then xsel otherwise | LLR-5501.2–.5 |
| 2 | G1 | models.py | `_text_writers()` (new, beside `stash_clipboard_text` `models.py:667`) | new: the platform's write order — `pbcopy` on macOS; `wl-copy`, `xclip -selection clipboard -i`, `xsel -b -i` on a Wayland session; xclip then xsel otherwise | LLR-5502.2–.5 |
| 3 | G1 | models.py | `grab_clipboard_text` (`692`) | changed: `win32` keeps `_win_clipboard_text` byte for byte; every argv runs in its own `try` (a missing tool, a non-zero exit and the 2 s timeout all fall through); an exit 0 whose text is empty once cleaned does not win and the next reader is tried (R-E1-24); the first non-empty exit 0 wins, the result through `_clean_clipboard_text` | LLR-5501.1–.7 |
| 4 | G1 | models.py | `stash_clipboard_text` (`667`) | changed: `win32` keeps `_win_clipboard_set` byte for byte; each writer in its own `try` so a missing `xclip` falls through to `xsel`; `pbcopy` keeps no fallback | LLR-5502.1–.5 |
| 5 | G2 | inbox.py | `url_spans(line)` (new, beside `note_urls`) | new: the character spans of a line's URL tokens, in order — the one control-byte rule, then `views.valid_url`, a token over 2,000 characters taking no span (R-E3-1) | LLR-5504.4 |
| 6 | G2 | inbox.py | `note_urls(text)` (new, built on `url_spans`) | new: the note's URLs, line by line through `url_spans`, distinct through a `seen` set (linear in the note's length), in order of first appearance, with **no cap** (R-E3-1); the 50 is the filing's | LLR-5504.1–.3 |
| 7 | G2 | inbox.py | `NoteTask` (`79`) | changed: a fourth field `urls` (default `()`, so no other caller breaks) | LLR-5504.1, LLR-5505.1 |
| 8 | G2 | inbox.py | `note_task` (`275`) | changed: fills `urls` via `note_urls`; the title and notes it returns stay as shipped — `_task_fields(text, set(images), ())`, the empty tuple meaning no URL was written, so no URL-only line leaves (E3-incD1-2) | LLR-5504.1 |
| 9 | G2 | inbox.py | `_task_fields` (`247`) | changed: takes the URLs the filing wrote and leaves out every line holding only URLs when all of them were written — one URL on the line or several (R-E1-22); a line holding only URLs with one left unwritten stays whole (LLR-5507.3); every other line verbatim, the title line kept as shipped (R-E1-23) | LLR-5507.1–.4 |
| 10 | G2 | inbox.py | `_dump_open` (`867`), `_dump_other` (`915`) | changed: `urls=` on the new `Task` — the note's URLs the task does not already hold, at most 50; the notes come from the changed `_task_fields` | LLR-5506.1/.2, LLR-5507.1–.4 |
| 11 | G2 | inbox.py | `_unchanged` (`983`) | changed: the expected `Task` carries the record's optional `urls` when it holds one, else `note_urls(entry["text"])[:50]`, so a shipped eight-key record still recognises the task it filed (R-E3-3) | LLR-5506.3 |
| 12 | G2 | inbox.py | `undo_dump` (`1003`) | changed: computes the note's title and notes with the same URLs left out, so the shipped "changed since" check agrees with the filing (`_task_fields`, `inbox.py:1010`) | LLR-5506.3 |
| 13 | G2 | inbox.py | `entry_for` (`348`) | changed: writes the optional `urls` key — the URLs the filing wrote into the task | LLR-5506.3 |
| 14 | G2 | inbox.py | `Inbox._entry` (`406`) | changed: keeps the shipped eight required keys and accepts the optional `urls` list, a wrong-typed one dropping the record as a wrong-typed required one does (R-E3-3) | LLR-5506.3 |
| 15 | G3 | app.py | `RailNote` (`1361`) | changed: a `links` field | LLR-5505.1 |
| 16 | G3 | app.py | `rail_rows` (`1425`) | changed: `  ↗ 1 link` for one, `  ↗ <N> links` for two to 99, `  ↗ 99+ links` above 99 (R-E1-21), between the title and the `  ▣ <N>` suffix; nothing when N is 0 | LLR-5505.1–.3 |
| 17 | G3 | app.py | `_paint` (`1761`) | changed: builds `RailNote(…, links=len(nt.urls), …)` from the `note_task` it already computes (`app.py:1772`) | LLR-5505.1 |

**Count:** 17 slice units in 3 source files (`models.py`, `inbox.py`, `app.py`) — inside the
increment's budget of 4 — split into three groups by file ownership:
- G1: `models.py` (units 1–4).
- G2: `inbox.py` (units 5–14).
- G3: `app.py` (units 15–17).

**Reused unchanged** (named here so no group edits them): `grab_clipboard_image` (`models.py:507`)
already answers from Pillow on every platform and already turns a missing Pillow, a refusing
clipboard and any other exception into `None`; `_clean_clipboard_text` (`models.py:554`) is the
control rule and the 100,000 cap; `_win_clipboard_text` (`models.py:563`) and `_win_clipboard_set`
(`models.py:611`) stay byte for byte; `_title_row` (`inbox.py:223`) stays the title rule, so a
URL-only first line is still the title (R-E1-23) and `_visible` (`inbox.py:217`) still reads it;
`attach_images` (`inbox.py:1143`) and the shipped refusals stay; `action_paste_text`
(`app.py:1670`), `action_copy_text` (`app.py:1687`) and `action_image` (`app.py:2099`) need no
change (their messages and the focus guards are pinned by TCs); `views.valid_url` (`views.py:273`)
is the token rule.

**Keys** (checked before relying on them): the capture view's keys are its own `BINDINGS`
(`app.py:1582-1592`, all `priority=True`): `ctrl+v` → `paste_text`, `ctrl+c` → `copy_text`,
`alt+i` → `image`, `alt+d` → `dump`, `alt+u` → `undo`. `taskboard/keymap.py` holds no capture entry
— the file's only capture line is the `n` that opens the view (`keymap.py:162-163`) — so this
increment adds no key and touches no seat, and the pad's key row (`CAPTURE_KEYS`, `app.py:1352`)
is unchanged. `alt+i` reaches `action_image` today (it is in the BINDINGS list and in the key row),
so R-E1-5 needs no new key.

## 7. Counts

7 HLR, 32 LLR, 5 AT, 32 TC (TC-5701..5732); 3 source files, 17 slice units.

## 8. Rulings applied

R-E1-1 (no re-layout), R-E1-2 (Windows first: every platform branch has a faked TC and an AT
stage), R-E1-3 (text paste), R-E1-4 (text copy), R-E1-5 (image paste), R-E1-6 (URLs), and the
round-2 rulings on this increment's open questions: R-E1-21 (`↗ 1 link`; LLR-5505.1), R-E1-22 (a
line of only URLs leaves; LLR-5507.1, LLR-5507.3), R-E1-23 (a URL-only first line stays the title;
LLR-5507.4) and R-E1-24 (an empty answer falls through; LLR-5501.3, LLR-5501.6) — see
`00-e1-rulings.md`.

Round 3 (E3) applied:

- Ruling R-E3-1 — `url_spans(line)` is the one line seam and `note_urls` is built on it with **no
  cap**; the 50 is what a filing writes (LLR-5504.1–.4, LLR-5506.2; the new LLR-5504.4/TC-5732).
  Closes E3-incD1-1 and E3-incD1-11 (incD4's underline marks exactly `url_spans`, per
  `interfaces.md`).
- Ruling R-E3-3 — the kept record's optional `urls` is read leniently, and a shipped eight-key record
  still undoes, the links recomputed from its `text` (LLR-5506.3; slice units 11, 13, 14). Closes
  E3-incD1-3.
- **E3-incD1-2** — G2's `note_task` example prints the shipped notes (`s2_notes_shipped`), and the
  node names `_task_fields(text, set(images), ())`: the empty tuple is what "no URL written"
  means, so no URL-only line leaves the suggester's documents.
- **E3-incD1-4 — the supersession it names.** Two shipped rows are amended: **LLR-4404.3**
  (`REQUIREMENTS.md:698`) becomes "every line except the title line, the image lines the dump
  moved, and the URL-only lines whose URLs it wrote", and **LLR-4404.31** (`REQUIREMENTS.md:726`)
  has its "at the `Task` defaults" exclude `urls`, which LLR-5506.1 fills. The shipped
  `test_TC_4531` (`tests/test_capture_view.py:1513-1526`) is re-baselined to expect
  `t.urls == ["https://example.com/spec"]` and `rec.get("urls") == ["https://example.com/spec"]`;
  it is named here and in `02-test-cases-D1.md`.
- **E3-incD1-13** — the two count rows are amended the way R-E1-46 names incD4's: **LLR-4408.9**
  (`▣ <n>` after the title, `REQUIREMENTS.md:679`) and **LLR-4403.15** (a line with its number and
  title, `REQUIREMENTS.md:825`) now carry `↗ <N> links` between the title and the `▣`, as
  LLR-5505.1 requires.
- **E3-incD1-5, -6, -7, -9, -10, -12** — AT-5501's second stage asserts the note it builds
  (`at1_note`/`at1_rail`), the six HLR rows are re-marked `partial` in `02-test-cases-D1.md`, the
  empty `WAYLAND_DISPLAY` is an alternative of LLR-5501.4/TC-5704, `No note under the cursor.` is
  in the notices, AT-5501's Covers list drops LLR-5504.3, and the RED/pin inventory in
  `02-test-cases-D1.md` names the three RED ATs and the two base-PASS pins.

## 9. Open questions

All four questions this draft carried are answered by the conductor's round-2 rulings; none is
open.

1. **`↗ 1 link` or `↗ 1 links`?** Answered by **R-E1-21**: `↗ 1 link` for one, `↗ <N> links`
   otherwise, `↗ 99+ links` above 99 — the approved frame wins over R-E1-6's single form. Applied in
   LLR-5505.1 (threshold `one_url_rail`) and TC-5722; the examples' rail builder follows it.
2. **A line holding two or more URLs and nothing else.** Answered by **R-E1-22**: such a line
   leaves the notes text, and every URL on it goes to `urls`. Applied in the definition of
   *URL-only line*, in LLR-5507.1 (sample `s9`) and in LLR-5507.3 (sample `s10`, where the 50-URL
   cap leaves one URL of the line unwritten, so the line stays whole).
3. **A note whose first text line is only a URL.** Answered by **R-E1-23**: it stays the title, by
   the shipped title rule; the URL is counted and added to `urls`, and the line is not removed.
   Applied as the new LLR-5507.4 (sample `s8`, TC-5731); `inbox._title_row` is untouched.
4. **A reader that exits 0 with empty output.** Answered by **R-E1-24**: it is skipped and the next
   reader is tried. Applied in the definition of *Paste text*, in LLR-5501.3 (4th alternative) and
   in LLR-5501.6 (every reader empty ⇒ the refusal), with an NC for taking the empty answer.

Recorded for the record (no question): R-E1-6's "skipping any the task already has" is vacuous in
incD1 — a filing creates a new task, whose links are empty — so every distinct URL is new; the skip
is exercised by incD2's append, which also owns the toast that counts the links. Likewise the
wording of the singular in incD2's toast (R-E1-26) is not this increment's.
