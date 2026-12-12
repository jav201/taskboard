# E1 rulings — batch 2026-12-11-batch-02 (the capture pad, round 2)

Written by the conductor (Opus 5.5) from the commission, the approved round-2 frames
(`prototypes/capture_pad/BRIEF-2.md`, shots in `prototypes/capture_pad/shots/v2_pad*`) and the code.
These rulings are the design. Each increment's `01-requirements.md` turns them into EARS
requirements.

## Shared

- **R-E1-1 — the layout stays the shipped one.** The pad keeps its place and width, and the rail
  keeps its numbered list. Nothing is re-laid out (round 1's verdict).
- **R-E1-2 — Windows first.**
  - Every platform branch this batch touches has a test that fakes the platform (`sys.platform`,
    the environment, the subprocess or ctypes seam) and asserts the branch's behaviour.
  - The Win32 paths are kept byte for byte where they already work.
  - The owner checks on Windows at the batch end, with a manual checklist written into the review
    page.

## incD1 — images and URLs (US-5501)

- **R-E1-3 — text paste (`ctrl+v` in the pad) reads the OS clipboard in this order.**
  - Windows: Win32, unchanged.
  - macOS: `pbpaste`.
  - Linux: `wl-paste --no-newline` when `WAYLAND_DISPLAY` is set, then `xclip -selection
    clipboard -o`, then `xsel -b -o`. The first that exits 0 wins.
  - Argv is fixed (never a shell), with a 2 s timeout. It never raises. The result is
    control-stripped and capped as today (`_clean_clipboard_text`).
  - The refusal stays `Clipboard has no text.` A bracketed paste from the terminal keeps working
    as it does.
- **R-E1-4 — text copy (`ctrl+c`) writes in this order.**
  - Windows: Win32, unchanged.
  - macOS: `pbcopy`.
  - Linux: `wl-copy` when `WAYLAND_DISPLAY` is set, then `xclip`, then `xsel`.
  - A missing tool falls through to the next one (today a missing `xclip` raises inside the try
    and never reaches `xsel`). The notices stay as they are.
- **R-E1-5 — image paste (`alt+i`)** goes through Pillow's `ImageGrab.grabclipboard()` on every
  platform; on Linux Pillow reads `wl-paste` or `xclip`. A tool missing or failing gives the
  shipped refusal, and nothing is attached. The test fakes Pillow's answer per platform: an image,
  a list of file paths, `None`, or an exception.
- **R-E1-6 — URLs in a note.**
  - A URL is a `valid_url` token (`http://` or `https://`, no space or bracket). Detection splits
    the note on whitespace.
  - The rail shows `↗ N links` beside the note's title, where N counts the distinct URLs. Above 99
    it reads `↗ 99+ links`.
  - On filing, the distinct URLs in order of appearance are appended to `task.urls`, skipping any
    the task already has. At most 50 are added per note; the extra ones stay in the text.
  - A line holding only a URL leaves the notes text, because it lives in `urls`. A URL inside a
    sentence stays in the text and is also added to `urls`.
  - A URL longer than 2,000 characters is not a link: it stays text and is not counted.

## incD2 — send to an existing task (US-5502; option A)

- **R-E1-7 — the suggester scores open tasks beside projects.**
  - An open task is any non-archived task that is not done, on every readable board.
  - Its document is its title, its notes and its `@people`, with the project's weights for the
    same fields.
  - One ranked list mixes tasks and projects by score. Ties go project-first, then by the shipped
    order.
  - The top three stay (`MAX_HITS`). A task hit reads `add to: <task title> · <project>`, and a
    project hit reads as today.
- **R-E1-8 — filing to a task appends.**
  - `alt+d` on a note whose chosen option is a task appends to that task's `notes` a separator
    line `— <Mon D>, from capture —`, then the note's lines (its title line included).
  - The note's images go to the task's images, and its URLs to its links, as in R-E1-6.
  - The task keeps its phase, dates and project. No new task is created.
  - The toast reads `Added to <task title> · <project> — <N> lines, <K> links · alt+u undo`.
- **R-E1-9 — undo of an append removes exactly what was appended.**
  - That is the separator, the lines, the image names and the URLs this filing added.
  - The record keeps what was appended. If the task was edited since, so that its notes no longer
    end with the appended block, undo refuses with
    `The task changed since — nothing undone.` and restores the note to the pad only.
- **R-E1-10 — the target task is gone.** If the target task was deleted or archived before
  filing, the filing refuses with `<task title> is no longer open — nothing filed.` and the note
  stays.

## incD3 — waiting (US-5503; option B, `alt+w`)

- **R-E1-11 — the state is plain text.**
  - A note waits when one of its lines starts with `wait` followed by a space or a colon, case
    ignored.
  - The rest of the line is what it waits on: an `@person` when one is there, else the text,
    fitted.
- **R-E1-12 — `alt+w`** appends a line `wait ` at the end of the cursor's note and moves the
  cursor after it. On a note that already waits it does nothing, and the toast reads
  `This note already waits.`
- **R-E1-13 — the rail and the header.**
  - A waiting note's rail entry reads `⧗ waiting on <who> · since <Mon D> (<N> days)` in the
    `soon` tone, in place of its destination.
  - The header counts `<N> waiting` between `to file` and `loose`.
- **R-E1-14 — since when.**
  - The inbox store keeps the first date each wait line was seen, keyed by the note's title line
    plus the wait line.
  - An entry is dropped when its note leaves the pad.
  - A store with no entry, or a hostile one (wrong type, a bad date, more than 1,000 entries),
    reads as "seen today", leniently.
- **R-E1-15 — filing a waiting note** creates or updates its task with `blocked` on, and the wait
  line stays in the task's notes.

## incD4 — recent and the visual pass (US-5504)

- **R-E1-16 — the recent block.**
  - Under the rail's notes a dim rule, then `recent`, then the last five filings from the store's
    dumped records (newest first). Each row reads `✓ <task title> · <project> · <age>`, with the
    age as `just now`, `N min`, `N h` or `N days`.
  - The block is hidden when there are none.
  - `alt+r` opens the Added list view (`N`) with its cursor on the newest filed task.
- **R-E1-17 — the pad's highlights**, through the pad's highlighter. `ink_highlights` stays the
  one tokeniser for the pen colours:
  - each note's first line is bold and bright;
  - `____` divider lines are dim;
  - a wait line is in the `soon` tone;
  - URLs are underlined.
- **R-E1-18 — the rail's colours and the header.**
  - Each destination is in its project's colour, `why` words are dim, and loose notes are grey
    with `· loose — stays here`.
  - The header reads `CAPTURE  <N> notes · <A> to file · <W> waiting · <L> loose`, each count in
    its state's tone.
  - The frames follow the round-2 shots.

## incD5 — the typed-date echo (US-5505; calendar incC4, mock A)

- **R-E1-19 — the echo** sits on the date field's border subtitle: the task dialog's `#f-start`
  and `#f-due`, and the project dialog's. It updates on every keystroke:
  - a valid word gives `<Day Mon D>`, plus ` · off` when that day is not a working day of the
    task's calendar (or the project's, in the project dialog);
  - an unreadable word gives `not a date`, in the `over` tone;
  - an empty field gives no subtitle.

  The save still refuses with the shipped notice (incB2). The echo never saves anything.
- **R-E1-20 — examples in an empty field.** The placeholder reads `fri · +3d · jan 11`.
