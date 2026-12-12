# Commission — batch 2026-12-11-batch-02 (variant A, batch 4: the capture pad, round 2)

**Status: approved by the owner ("Aprobado así": incD1–incD5 in this order).**
- Windows verification (owner's choice): tests that fake each platform here, plus a short manual
  checklist the owner runs on his Windows machine at the batch end (paste text, a URL, an image).

**Sources.**
- The capture-pad round 2, approved: `prototypes/capture_pad/BRIEF-2.md` and its verdict
  (`verdict-round2-2026-12-11.txt`):
  - 1, send to an existing task: A, one mixed ranked list of tasks and projects;
  - 2, waiting: B, `alt+w`;
  - 3, images and URLs: yes;
  - 4, recent: yes;
  - 5, the visual pass: as shown;
  - build: «sí, constrúyelo después del calendario».
- The owner's note, verbatim: «Dale prioridad a windows sobre linux.»
- The calendar batch's incC4, the typed-date echo (mock A, approved). The owner's verdict on that
  batch put it here: «en el lote del bloc».
- The round-1 intake (`BRIEF.md` § Verdict): keep one big writing area and "write and dump"; no
  re-layout.

**Base:** `770eb64` (main `ae21177` plus the batch-3 CI record). **Branch:** `feat/ux-a-batch4-pad`.

**Platform:**
- Development and tests: Linux (CachyOS, Wayland), Python 3.14.10, Textual 8.2.8.
- The owner also runs Windows, which comes first by his note.

**Models:**
- DeepSeek's account has no credit, so the workers (drafts, builds, tests, reviews, mutants) run on
  MiniMax-M4 through Hermes.
- Opus 5.5 writes the rulings and verifies every hand-back against the files and the runs.

## User stories

- **US-5501:** while capturing, I paste a URL or an image into a note on Windows (and on Linux), and
  when the note is filed the URLs become the task's links and the images its images.
- **US-5502:** a note can go into an existing task, not only into a new task of a project. The pad
  suggests tasks and projects in one ranked list.
- **US-5503:** a note whose information is incomplete can wait on someone or something (`alt+w`).
  It shows who it waits on and since when, and filing it later creates the task blocked, with the
  wait line kept.
- **US-5504:** I see what I filed recently and can jump to it to fix or reassign it, and the pad
  reads less flat.
- **US-5505:** when I type a date word in a dialog, I see the date it resolves to while I type, and
  examples when the field is empty.

## Increments (proposed)

| inc | what | source files |
|---|---|---|
| incD1 | **Images and URLs, Windows first.** The pad's `ctrl+v`/`ctrl+c` keep the Win32 path and add Wayland (`wl-paste`/`wl-copy`) beside X11 and macOS. `alt+i` reads images through Pillow on each platform. A note's URLs show as `↗ N links` and go to `task.urls` on filing. | `models.py`, `app.py`, `inbox.py` |
| incD2 | **Send to an existing task** (A). The suggester scores open tasks beside projects in one ranked list (`→ add to: …`). Filing to a task appends the note under a dated separator line, with its images and links. Undo removes exactly what was appended. | `suggest.py`, `inbox.py`, `app.py` |
| incD3 | **Waiting** (B, `alt+w`). `alt+w` appends `wait ` to the note. The rail shows `⧗ waiting on @maria · since Dec 9 (2 days)`, and the header counts the waiting notes. The first-seen date is kept in the inbox store. A waiting note filed creates or updates its task blocked, with the wait line in its notes. | `inbox.py`, `app.py` |
| incD4 | **Recent and the visual pass.** A `recent` block under the rail lists the last five filings, with destination and age, and `alt+r` opens the Added list (`N`) at the newest. Pad highlights: a bold title line, dim dividers, an amber wait line, underlined URLs. The rail shows each destination in its project's colour, and the header shows the state counts. | `app.py`, `modals.py` (`ink_highlights`) |
| incD5 | **The typed-date echo** (calendar incC4, mock A). The resolved date shows on the date field's border while typing (`Fri Dec 18`, `· off` on a day off, `not a date`), and examples show in the empty field. | `modals.py` |

Order: incD1 first (the owner's Windows priority, and the clipboard is under every paste), then
incD2, incD3, incD4, incD5.

## Out of scope

- The mouse (PLAN-A batch 5).
- Tags across boards, and the kanban project order: a batch of their own, after this one.
- Any re-layout of the pad (round 1's verdict).

## Ids

- Stories: US-5501 onward.
- Requirements: incD1 HLR-5501.., incD2 HLR-5511.., incD3 HLR-5521.., incD4 HLR-5531..,
  incD5 HLR-5541..
- ATs: AT-55nn. Test cases: TC-57nn and TC-58nn.
