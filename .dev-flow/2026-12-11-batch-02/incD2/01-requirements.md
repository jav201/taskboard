# Requirements — taskboard — incD2, send to an existing task (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-1, R-E1-2, R-E1-6 … R-E1-10,
and the round-2 rulings R-E1-25 … R-E1-32).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5502, HLR-5511..5515, LLR-5511.n..5515.n, AT-5511..5516, TC-5741..TC-5768.
> - Test cases: one id per LLR, in order — LLR-5511.1 → TC-5741 … LLR-5515.1 → TC-5764; the LLRs
>   the round-2 rulings added follow with TC-5765 … TC-5768 (LLR-5513.10 → TC-5765,
>   LLR-5513.11 → TC-5766, LLR-5514.7 → TC-5767, LLR-5514.8 → TC-5768).
>
> Base: `770eb64` (COMMISSION). Commission: `COMMISSION.md` (incD2). Rulings implemented here:
> R-E1-7 (the ranked list), R-E1-8 (the append), R-E1-9 (the undo), R-E1-10 (the gone target);
> R-E1-6 for the URL rule the append inherits; R-E1-25 (the images come back), R-E1-26 (the texts
> follow the frame), R-E1-27 (a standalone task), R-E1-28 (task ties), R-E1-29 (the failure
> notices), R-E1-30 (a target that went done), R-E1-31 (undo when the task is gone), R-E1-32 (the
> review list's `d`). R-E1-1 and R-E1-2 are respected trivially: nothing is re-laid out, and incD2
> touches no platform branch.
>
> Every score, row, count and date below is read from `incD2/examples/examples.json`, produced by
> `examples/compute_examples.py` (run with the project interpreter; its project half is checked
> row for row against the shipped `taskboard.suggest` on the same boards). None is typed by hand.
> TODAY is Friday 2026-12-11, so `<Mon D>` is `Dec 11`.
>
> Line numbers in § 6 were verified on the tree in this workspace, not on a commit (this seat does
> not run git).

## 1. Scope

**In:**
- The suggestion list of R-E1-7: one document per open task beside the projects, the weights, one
  ranked list, ties project-first, at most three hits, the task hit's text.
- `alt+o` over a list that now holds tasks, so each hit of a note is chosen one at a time.
- `alt+d` on a task option: the dated separator and the note's lines, its images, its URLs, the
  task's own fields untouched, the note leaving the pad, the toast.
- The append's record in the store, `alt+u` over it, and the changed-task refusal.
- The refusal of a target task that was deleted or archived before filing, or moved to its board's
  last phase (R-E1-30).
- The review list's `d` on a task row, through the same append path (R-E1-32).
- The append's own failure notices, worded as the shipped dump's with `— nothing filed.` (R-E1-29).
- The undo of an append when the task is gone (R-E1-31), and the image files it brings back
  (R-E1-25).

**Not in:**
- Text paste, copy, image paste and URL detection themselves (incD1, R-E1-3 … R-E1-6). incD2
  reuses incD1's URL extractor unchanged.
- The waiting state (incD3), the `recent` block and every colour of the rail and the pad (incD4).
- The layout (R-E1-1), the mouse, and the platform branches (R-E1-2: incD2 adds no platform
  branch; its one branch, the append, is the same on every platform).

**Definitions.**
- *Readable board*: a lane of `board_lanes(app)` (`app.py:890`) whose board is not None — the open
  board, or another board whose file parses.
- *Open task*: a task of a readable board that is not archived and not in its board's last phase
  (`Board.is_done`, `models.py:1320-1321`). A task that belongs to no project is *standalone*, and
  is suggested too (R-E1-27).
- *Hit*: a document whose score is at least `LOW` (0.08, `suggest.py:38`); at most `MAX_HITS` (3,
  `suggest.py:49`) are kept, best first (`examples.json` `cuts`).
- *The ranked list*: the note's hits, ordered by score, then a project before a task on a tie,
  then the shipped order (`(−score, lane, project name case-folded, project name)`) and, for a
  task, its title case-folded and then its task id in place of the project's position
  (R-E1-28).
- *Chosen option*: the hit the note's `→` rail row shows; `alt+o` moves it through the list.
- *The note's lines*: the note's text as a dump writes it (`_task_fields`, `inbox.py:247-272`) —
  the title line's visible text (`_visible`, highlight markers dropped), the other lines verbatim
  with control characters removed, an image line whose image moved left out, a line holding only
  a URL left out (R-E1-6, `note_lines` of `compute_examples.py`), outer blank lines dropped.
- *The appended block*: the line `— <Mon D>, from capture —` and then the note's lines, joined by
  newlines (`examples.json` `append.block`).
- *`<task title>`*: the task's title as its board holds it. *`<project>`*: the name of the project
  the task belongs to, or the text `no project` for a standalone task (the approved frames:
  `typical-196x62.txt:3` reads `add to: Arreglar el login · Portal cliente`; R-E1-27).
- *`<Mon D>`*: the three-letter month and the day without a leading zero — `Dec 11`.
- *Exact texts:*
  - task hit: `add to: <task title> · <project> <cue>`, the cue being `bars` of the hit's score,
    drawn after the project as the frame does (R-E1-26); `add to: Revisar el widget · no project
    ▰▰▰` for a standalone task (R-E1-27)
  - toast: `Added to <task title> · <project> — <N> lines, <K> links · alt+u undo`, where `<N>` is
    the number of lines the block put in the notes after the URL-only lines left, and `<K>` the
    number of URLs the filing added to the task's links; both words are singular at 1 — `1 line`,
    `1 link` (R-E1-26)
  - undo refusal: `The task changed since — nothing undone.`
  - gone target: `<task title> is no longer open — nothing filed.`
  - undo of a gone task: `<task title> is gone — the note is back in the pad.` (R-E1-31)
  - the append's failure paths: the shipped dump's texts with `— nothing filed.` in place of
    `— nothing dumped.` (R-E1-29, `examples.json` `notices.save_failed`, `image_failed`,
    `unreadable`)

## 2. Source user story

- **US-5502.** A note can go into an existing task, not only into a new task of a project. The pad
  suggests tasks and projects in one ranked list.

## 3. High-level requirements

### HLR-5511 — the list scores open tasks beside projects
- **Traceability:** US-5502 · COMMISSION incD2 · R-E1-7 · R-E1-27 · R-E1-28 · BRIEF-2 § 1.
- **Statement:** The system shall score every open task on every readable board — whether or not it
  belongs to a project — beside that board's non-archived projects, in one list ranked by score.
- **Validation:** `test` — `suggest.corpus`/`suggest.suggest` at layer 0; the rail through the
  pilot.
- **Numeric pass threshold:** all LLR-5511.n thresholds.
- **Acceptance test(s):** AT-5511, AT-5515.
- **Negative control:** build no task document (base): TC-5741 RED.

### HLR-5512 — a task hit is readable and selectable
- **Traceability:** US-5502 · R-E1-7 (last bullet) · R-E1-26 · R-E1-27 · BRIEF-2 § 1 (`alt+o`
  cycles the options).
- **Statement:** The system shall write a task hit as `add to: <task title> · <project> <cue>`,
  keep a project hit as it is, and let `alt+o` choose each hit of a note in turn.
- **Validation:** `test` — `hit_text` and `_key` at layer 0; the rail and the keys through the
  pilot.
- **Numeric pass threshold:** all LLR-5512.n thresholds.
- **Acceptance test(s):** AT-5511, AT-5512.
- **Negative control:** key an option by its project alone (base): TC-5748 RED.

### HLR-5513 — `alt+d` appends the note to the chosen task
- **Traceability:** US-5502 · R-E1-8 · R-E1-6 · R-E1-29 · R-E1-32 · BRIEF-2 § 1.
- **Statement:** The system shall append the note to the chosen task's notes under the dated
  separator line, take its images into the task's images and its URLs into its links, leave the
  task's phase, dates and project alone, and say what it added — on `alt+d` and on the review
  list's `d`, with the shipped dump's notice when a path fails.
- **Validation:** `test` — `inbox.append_note` at layer 0; the keys and the board file through the
  pilot.
- **Numeric pass threshold:** all LLR-5513.n thresholds.
- **Acceptance test(s):** AT-5511, AT-5512, AT-5515, AT-5516.
- **Negative control:** create a new task for a task hit (base): TC-5754 RED.

### HLR-5514 — `alt+u` removes exactly what an append added
- **Traceability:** US-5502 · R-E1-9 · R-E1-25 · R-E1-31.
- **Statement:** The system shall undo an append by removing the separator, the lines, the image
  names and the URLs that filing added, return the note to the pad, put the image files back, and
  refuse when the task changed since — putting the note back only, with its own notice, when the
  task is gone.
- **Validation:** `test` — `inbox.undo_append` at layer 0; `alt+u` through the pilot.
- **Numeric pass threshold:** all LLR-5514.n thresholds.
- **Acceptance test(s):** AT-5513.
- **Negative control:** leave the separator behind (base dumps undo a whole task): TC-5758 RED.

### HLR-5515 — a target that is no longer open refuses the filing
- **Traceability:** US-5502 · R-E1-10 · R-E1-30.
- **Statement:** The system shall refuse to file a note into a target task that was deleted,
  archived or moved to its board's last phase before filing, keeping the note in the pad and the
  board file unchanged.
- **Validation:** `test` — the refusal through the pilot over a board file in `tmp_path`.
- **Numeric pass threshold:** all LLR-5515.n thresholds.
- **Acceptance test(s):** AT-5514.
- **Negative control:** file without looking the target task up (no refusal, a board write):
  TC-5764 RED.

## 4. Low-level requirements

### 4.1 The ranked list (HLR-5511)

- **LLR-5511.1 — Ubiquitous.** The system shall offer as a suggestion each task that is not
  archived and not in its board's last phase, on every readable board, including a task that
  belongs to no project.
  - Threshold: on the one-board fixture of `examples.json` `open_only` (last phase `Done`) the note
    `old golden set` offers `add to: Old golden review · Archivo ▰▰▰` (the task in `Review`) and
    `Archivo · Clientes ▰▰▰`; the archived `Old golden set` and the `Done` `Old golden report`
    appear in no row of the rail; the standalone task of `standalone_case` is offered as
    `add to: Revisar el widget · no project ▰▰▰` (0.9428); 4/4.
  - *NC:* include an archived task: `Old golden set` appears in a row: RED. (TC-5741)
- **LLR-5511.2 — Ubiquitous.** The system shall weigh a matching word of a task's title twice, a
  word of its notes once, and an `@handle` in its notes twice.
  - Threshold: note `ruedas` on the fixture of `examples.json` `weights_case`: the task `Ruedas`
    (`Muelles`, 0.4157, the word in its title) is listed above the task `Invierno` (`Nevera`,
    0.1752, the same word in its notes); the task `Coche` (notes `@maria ruedas`) holds `@maria`
    at 2 and `rueda` at 1 (its weighted counts); 3/3.
  - *NC:* weigh a note word like a title word: the two documents' norms become equal and the two
    scores become one value, so the threshold's 0.4157 / 0.1752 fails: RED. (TC-5742)
- **LLR-5511.3 — Ubiquitous.** The system shall rank the note's documents in one list by score, a
  project before a task on a tie, then by the shipped order and, for two tasks, by the title
  case-folded and then by the task id.
  - Threshold: note `Reindexar el ingest` on the two-project fixture of `examples.json`
    `tie_case` (project `The`, whose name is a stop word, holds one task of that title; project
    `Ingest de datos` holds another): the rows in order are `The · Trabajo ▰▰▰`,
    `add to: Reindexar el ingest · Ingest de datos ▰▰▰`,
    `add to: Reindexar el ingest · The ▰▰▰`, all three at 1.0; the project `Ingest de datos`
    (0.6284) is fourth; on `task_tie_case` the note `widget` lists `add to: widget Alfa · Inbox`
    before `add to: Widget Zulu · Inbox` at the equal score 0.3146 (the raw titles sort the other
    way), and the two `Widget gamma` tasks of one score 0.3536 come in the id order `t-g1`,
    `t-g2`, while their board positions are 1 and 0; 5/5.
  - *NC:* sort by the shipped key alone: the project `The` falls below the task whose project name
    `Ingest de datos` sorts first: RED. (TC-5743)
- **LLR-5511.4 — Ubiquitous.** The system shall keep at most three hits, each scoring at least
  0.08.
  - Threshold: note `pintar las paredes del baño antes del viernes` on the two-board fixture:
    four documents score at or above 0.08 (the fourth, `Facturación`, 0.1022) and the list holds
    exactly three — `add to: Pintar el baño · Reforma ▰▰▰`, `Reforma · Casa ▰▰▰`,
    `add to: Pago de proveedores · Facturación ▰▰▱`; 2/2.
  - *NC:* keep every hit: the fourth row appears: RED. (TC-5744)
- **LLR-5511.5 — If a board's file cannot be read, then the system shall leave that board's tasks
  and projects out of the list and count it in the head as `<N> board(s) not read`.
  - Threshold: a registry of two boards, one whose file is missing: no row names that board, and
    the head reads `CAPTURE  … · 1 board not read` (`capture_head`, `app.py:1400-1401`); 2/2.
  - *NC:* drop `corpus`'s `if board is None: continue` (`suggest.py:133-134`): building the corpus
    raises on the missing board: RED. (TC-5745)

### 4.2 The hit's text and the choice (HLR-5512)

- **LLR-5512.1 — Ubiquitous.** The system shall write a task hit as
  `add to: <task title> · <project> <cue>`, the cue being the score's confidence bars, and
  `no project` for a task that belongs to none.
  - Threshold: on the two-board fixture, the note `Arreglar el login del portal` (title line, one
    body line and a URL-only line) has the `→` row `  → add to: Arreglar el login · Portal
    cliente ▰▰▰` (0.9103) and the `or` row holding `add to: Login con SSO · Portal cliente ▰▰▰`
    (0.6058); the standalone task of `standalone_case` reads `add to: Revisar el widget · no
    project ▰▰▰`; 3/3.
  - *NC:* write the board's chip instead of the project's name: the row reads
    `add to: Arreglar el login · Trabajo ▰▰▰`: RED. (TC-5746)
- **LLR-5512.2 — Ubiquitous.** The system shall write a project hit as it does today:
  `<project> · <board> <cue>`.
  - Threshold: in the note above the `or` row holds `Portal cliente · Trabajo ▰▰▰` (0.743); on the
    tie fixture the first row is `The · Trabajo ▰▰▰`; 2/2.
  - *NC:* paint a project hit in the task form: the row reads `add to: Portal cliente · Trabajo`:
    RED. (TC-5747)
- **LLR-5512.3 — Event.** When `alt+o` is pressed, the system shall move the note's chosen option
  to the next hit of its list, wrapping after the last, so that two hits of one project are chosen
  one at a time.
  - Threshold: note `el botón de login no responde` on the two-board fixture (its first two hits
    are both tasks of `Portal cliente`): the `→` rows in turn read
    `  → add to: Arreglar el login · Portal cliente ▰▰▰`,
    `  → add to: Login con SSO · Portal cliente ▰▰▰`, `  → Portal cliente · Trabajo ▰▰▰`, and the
    first again; 4/4.
  - *NC:* key an option by `(board, project)` as today: the second target shares the first's key,
    so the second `alt+o` cannot reach `Login con SSO`: RED. (TC-5748)

### 4.3 The append (HLR-5513)

- **LLR-5513.1 — Event.** When `alt+d` is pressed on a note whose chosen option is a task, the
  system shall append to that task's `notes` the line `— <Mon D>, from capture —` and then the
  note's lines, after one newline — the notes being the block alone when they were empty.
  - Threshold: the task `Pipeline nocturno` (notes `el ingest indexa los chunks cada noche`) and
    the note of `examples.json` `append`: its notes become
    `el ingest indexa los chunks cada noche\n— Dec 11, from capture —\nReindexar el ingest\n…`;
    a task whose notes are empty gets the block alone; 2/2.
  - *NC:* append the lines without the separator: no notes text holds
    `— Dec 11, from capture —`: RED. (TC-5749)
- **LLR-5513.2 — Event.** When the append succeeds, the system shall remove the note from the pad.
  - Threshold: a pad of eleven notes loses one (the head reads `10 notes`); the note's text is in
    no part of the pad; 2/2.
  - *NC:* leave the note in the pad: it is still there after the append: RED. (TC-5750)
- **LLR-5513.3 — Event.** When the appended note holds images, the system shall add each to the
  task's `images` as the board's own copy under `images/<task id>/`.
  - Threshold: the note `Reindexar el ingest\nimg: api.png` (its image in the pad's images
    folder): the task's `images` gains one entry whose name is `api.png` and whose parent folder
    is the board's `images/<task id>/` (`examples.json` `append_images`); that file exists; 3/3.
  - *NC:* append the pad's path (`inbox-images/api.png`) instead of the board's copy: the entry's
    parent is the pad's folder: RED. (TC-5751)
- **LLR-5513.4 — Event.** When the appended note holds URLs, the system shall add to the task's
  `urls` the distinct URLs in order of appearance, skipping any the task already has.
  - Threshold: the note `Documentar la API\nver https://api.example.com/docs y
    https://api.example.com/swagger` adds `[…]docs, […]swagger` in that order and leaves both in
    the notes text because they sit inside a sentence; with the task already holding `[…]docs`,
    the same note adds only `[…]swagger`; 3/3.
  - *NC:* add a URL the task already holds: the task's `urls` holds `[…]docs` twice: RED.
    (TC-5752)
- **LLR-5513.5 — If the note holds more than 50 URLs the task does not already have, then the
  system shall add the first 50 in order of appearance and no more.
  - Threshold: a note of 51 URL-only lines (`examples.json` `url_cap`): the task's `urls` gains
    50 entries ending `https://example.com/doc-50`, and `https://example.com/doc-51` is not among
    them; 2/2.
  - *NC:* add every URL: `doc-51` is in the task's `urls`: RED. (TC-5753)
- **LLR-5513.6 — Event.** When the append succeeds, the system shall leave the task's phase,
  start date, due date and project unchanged, and add no task to the board.
  - Threshold: `Pipeline nocturno` keeps `Doing`, `2026-12-01`, `2026-12-20` and `p-ingest`, and
    its board holds the same seven tasks before and after; 2/2.
  - *NC:* create the note as a new task as well: the board holds eight: RED. (TC-5754)
- **LLR-5513.7 — Event.** When the append succeeds, the system shall show the toast
  `Added to <task title> · <project> — <N> lines, <K> links · alt+u undo`, `<N>` counting the
  lines the notes received after the URL-only lines left and each word singular at 1.
  - Threshold: the note of `append` (three lines, no URL) gives
    `Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo`; the note of
    `append_urls` (two lines, two URLs inside a sentence) gives
    `Added to Reindexado · Ingest de datos — 2 lines, 2 links · alt+u undo`; the note of
    `portal_append` (three lines, its third a URL-only line) gives
    `Added to Arreglar el login · Portal cliente — 2 lines, 1 link · alt+u undo`; the note of
    `single_counts` (its second line a URL-only line) gives
    `Added to Reindexado · Ingest de datos — 1 line, 1 link · alt+u undo`; 4/4.
  - *NC:* name the board where the project belongs: the toast reads
    `Added to Pipeline nocturno · Trabajo — 3 lines, 0 links · alt+u undo`: RED. (TC-5755)
- **LLR-5513.8 — If the note's lines hold a control character, then the system shall append them
  with the control character removed.
  - Threshold: the note `Reindexar\x01 el ingest\npreguntar a @daniel` appends
    `— Dec 11, from capture —\nReindexar el ingest\npreguntar a @daniel`; no appended line holds a
    character below 0x20 (`examples.json` `append_controls`); 2/2.
  - *NC:* append the note verbatim: the notes hold `\x01`: RED. (TC-5756)
- **LLR-5513.9 — Event.** When `alt+d` is pressed on a note whose chosen option is a project, the
  system shall dump it as a new task as it does today.
  - Threshold: the note `Arreglar el login del portal…` after one `alt+o` (its chosen option is
    then the project `Portal cliente`, 0.743) creates a task titled `Arreglar el login del portal`
    in that project (the board goes from seven tasks to eight), the note leaves the pad, and the
    shipped toast reads `Dumped → Portal cliente · Trabajo   ·   alt+u undo` (`app.py:1997`); 3/3.
  - *NC:* branch a project hit into the append: no task is created: RED. (TC-5757)
- **LLR-5513.10 — If the append fails on its board write, an image move or the target's read, then
  the system shall show the shipped dump's notice for that path, word for word, with
  `— nothing filed.` in place of `— nothing dumped.`, and leave the note in the pad.
  - Threshold: `examples.json` `notices.save_failed` reads `Casa could not be saved: disk full —
    nothing filed.`; `notices.image_failed` reads `An image could not be moved: disk full —
    nothing filed.`; `notices.unreadable` reads `Casa's file cannot be read — nothing filed.`; in
    each case no task is added and no board file is written; 3/3.
  - *NC:* word the failure as the dump does, `— nothing dumped.`: the toast holds `nothing dumped`:
    RED. (TC-5765)
- **LLR-5513.11 — Event.** When `d` is pressed in the review list over a checked row whose chosen
  option is a task, the system shall append through the same path as `alt+d`, with every row's
  option fixed before the first append.
  - Threshold: on `append` a checked row whose chosen option is `Pipeline nocturno` → that task's
    notes gain the block (`append.notes_after`), the board still holds seven tasks, and a second
    checked row of a different project is not affected; 2/2.
  - *NC:* let the review list create a new task for a task option: the board holds eight: RED.
    (TC-5766)

### 4.4 The undo (HLR-5514)

- **LLR-5514.1 — Event.** When `alt+u` is pressed over an append record, the system shall remove
  the separator and the appended lines from the task's notes, leaving them as they were before.
  - Threshold: after the append of `append`, `alt+u` leaves the notes
    `el ingest indexa los chunks cada noche` (`examples.json` `undo.notes_after_undo`); the notes
    end with the block before the undo (`intact_ends_with_block` true); 2/2.
  - *NC:* remove the note's lines but leave the separator: the notes end with
    `— Dec 11, from capture —`: RED. (TC-5758)
- **LLR-5514.2 — Event.** When `alt+u` is pressed over an append record, the system shall remove
  from the task the image names and the URLs that filing added, and nothing else.
  - Threshold: with the task's `urls` `[https://api.example.com/docs]` before the append of
    `append_urls`, the undo leaves `[https://api.example.com/docs]`; the images removed from
    `append_images` leave `[]`; 3/3.
  - *NC:* clear the task's `urls` and `images` whole: the URL it already held is gone: RED.
    (TC-5759)
- **LLR-5514.3 — Event.** When `alt+u` is pressed over an append record, the system shall return
  the note to the pad.
  - Threshold: the pad holds the note's text again, as a note of its own (`with_note`,
    `inbox.py:299-310`); 2/2.
  - *NC:* drop the note instead of restoring it: the pad does not hold it: RED. (TC-5760)
- **LLR-5514.4 — Event.** When the capture view is reopened, the system shall still undo an append
  made before it was closed.
  - Threshold: file, `esc`, `n`, `alt+u`: the task's notes are back to their earlier text; 1/1.
  - *NC:* keep the append only in the view's memory: after reopening `alt+u` reads
    `Nothing to undo.`: RED. (TC-5761)
- **LLR-5514.5 — If the task's notes no longer end with the appended block, then the system shall
  show `The task changed since — nothing undone.`, leave the task's notes unchanged and restore
  the note to the pad only.
  - Threshold: the notes edited to `…\nrevisado por @ana` (`examples.json` `undo.edited_notes`,
    `edited_ends_with_block` false): `alt+u` shows the refusal, the notes are unchanged, the note
    is back in the pad; 3/3.
  - *NC:* drop the ends-with check: the undo cuts the tail of the edited notes: RED. (TC-5762)
- **LLR-5514.6 — If a stored record is not well formed (a field of the wrong type, an image name
  that fails the image-name rule), then the system shall read no record for it and undo nothing.
  - Threshold: a store whose newest entry holds `"kind": 7` → `alt+u` reads `Nothing to undo.` and
    the board is byte-identical; an entry whose `images` holds `../x.png` → the same; 2/2.
  - *NC:* accept any dict: the undo touches the board: RED. (TC-5763)
- **LLR-5514.7 — Event.** When `alt+u` removes the image names an append added, the system shall
  copy each image file back into the pad's images folder and unlink the board's copy, as the dump's
  undo does (`_images_back`, `inbox.py:1097-1125`).
  - Threshold: `examples.json` `undo_images`: called over a board folder holding `api.png` and an
    empty pad folder, the move returns `{"api.png": "api.png"}`, the file at the pad's
    `inbox-images/api.png` exists, and the board's `images/t-pipeline-nocturno/api.png` is gone; a
    name with no board copy returns `{}` and moves nothing; 3/3.
  - *NC:* remove the names only, leaving the file in `images/<task id>/`: the pad folder holds no
    `api.png`: RED. (TC-5767)
- **LLR-5514.8 — If the target task was deleted or archived after the filing, then the system shall
  put the note back in the pad and show `<task title> is gone — the note is back in the pad.`
  - Threshold: after the append of `append`, the task deleted from its board file (then archived) →
    `alt+u` shows `Pipeline nocturno is gone — the note is back in the pad.`
    (`examples.json` `notices.undo_gone`), the note is in the pad again, and the board file's bytes
    are unchanged; 3/3.
  - *NC:* treat a gone task as an edited one: the toast holds `The task changed since`: RED.
    (TC-5768)

### 4.5 The gone target (HLR-5515)

- **LLR-5515.1 — If the target task was deleted or archived before filing, or moved to its board's
  last phase, then the system shall show `<task title> is no longer open — nothing filed.`, leave
  the note in the pad and write no board file.
  - Threshold: the note `Pasar la ITV\ncambiar las ruedas antes de diciembre`, whose chosen option
    is the `Casa` board's task `Ruedas de invierno` (0.663, `examples.json` `other_board`); the task
    deleted from that file → the toast `Ruedas de invierno is no longer open — nothing filed.`, the
    note still in the pad, the file's bytes unchanged; the same with the task archived; the same
    with the task moved to `Done` (`other_board.done_notice`); 6/6.
  - *NC:* file into the task found by id regardless of its state: a board write happens: RED.
    (TC-5764)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over board files in `tmp_path`, pressing
the real keys on `CaptureView` (`n`, `alt+o`, `alt+d`, `alt+u`, `esc`), with `tests/conftest.py`
pointing `Path.home()` at a temporary folder and the app's clock frozen to 2026-12-11 (the
`monkeypatch.setattr(app_module, "datetime", _Now)` pattern of `tests/test_startup_backdrop.py:36-60`;
the separator's `<Mon D>` is the only clock an append reads). The ATs write the two boards of
`examples.json` `fixture` (`Trabajo`, `Casa`) plus `inbox.json`, `inbox-images/`, `people.json`,
`marks.json` and `boards.json` under `<home>/.taskboard`, and put the note in the pad through the
pad (as `tests/capture_fixture.set_pad` does).

- **AT-5511** — the task destination and the append. With the note of `examples.json` `append`
  (`Reindexar el ingest\nel pipeline nocturno dejó de indexar\npreguntar a @daniel`) in the pad
  and the cursor in it:
  - the rail's `→` row reads `  → add to: Pipeline nocturno · Ingest de datos ▰▰▰` (0.7536, above
    its project's 0.7487);
  - `alt+d` → the task's notes become
    `el ingest indexa los chunks cada noche\n— Dec 11, from capture —\nReindexar el ingest\n…`
    (`append.notes_after`), its phase `Doing`, start `2026-12-01`, due `2026-12-20` and project
    `p-ingest` are unchanged, the board still holds seven tasks, the note is gone from the pad, and
    the toast reads `Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo`;
  - then, with the note of `append_urls` (`Documentar la API\nver
    https://api.example.com/docs y https://api.example.com/swagger`), `alt+d` on `Reindexado` →
    its `urls` holds both URLs in that order, both lines stay in its notes, the toast reads
    `Added to Reindexado · Ingest de datos — 2 lines, 2 links · alt+u undo`.
  - Covers HLR-5511, LLR-5512.1, LLR-5513.1, LLR-5513.2, LLR-5513.4, LLR-5513.6, LLR-5513.7.
- **AT-5512** — the mixed list and `alt+o`. With `el botón de login no responde` in the pad:
  - the `→` row reads `→ add to: Arreglar el login · Portal cliente ▰▰▰`; `alt+o` →
    `→ add to: Login con SSO · Portal cliente ▰▰▰`; `alt+o` → `→ Portal cliente · Trabajo ▰▰▰`;
    `alt+o` → the first again;
  - from the first, `alt+o` once and `alt+d` appends the note to **`Login con SSO`** (its notes
    gain the block and `Arreglar el login`'s notes do not).
  - Covers LLR-5511.3 (partly), LLR-5512.1, LLR-5512.2, LLR-5512.3, LLR-5513.1.
- **AT-5513** — the undo. With the note of `append` in the pad, `alt+d` on `Pipeline nocturno`,
  then:
  - `alt+u` → the task's notes are `el ingest indexa los chunks cada noche` again, and the note is
    back in the pad;
  - append again, `esc`, `n`, `alt+u` → the append made before the reopen is undone (the notes are
    back);
  - append again, edit the task's notes out of band (append `\nrevisado por @ana` to them),
    `alt+u` → `The task changed since — nothing undone.`, the notes still hold `revisado por
    @ana`, the note is back in the pad;
  - with the note of `append_images` on `Pipeline nocturno`, `alt+u` → the image file is at
    `inbox-images/api.png` again and `images/<task id>/api.png` is gone (`undo_images`);
  - with the task deleted out of band after the append, `alt+u` →
    `Pipeline nocturno is gone — the note is back in the pad.`, the note in the pad, the file's
    bytes unchanged.
  - Covers HLR-5514, LLR-5514.7, LLR-5514.8.
- **AT-5514** — the gone target. The note `Pasar la ITV\ncambiar las ruedas antes de diciembre`, whose
  chosen option is the `Casa` board's `Ruedas de invierno`; the task deleted from Casa's file, then
  (reopen) archived in it, then (reopen) moved to `Done`:
  - `alt+d` → `Ruedas de invierno is no longer open — nothing filed.`, the note still in the pad,
    the Casa file's bytes unchanged.
  - Covers HLR-5515.
- **AT-5515** — the project destination and the loose note. With `Regar los tomates\nel riego por
  goteo cada mañana` in the pad (its chosen option is the project `Huerta`, `examples.json`
  `huerta.rows`):
  - `alt+d` → a new task titled `Regar los tomates` in `Huerta` (the board goes from six tasks to
    seven), the note gone, the shipped toast `Dumped → Huerta · Casa   ·   alt+u undo`;
  - with `Comprar un regalo\npara mi sobrina` (no hit at all, `examples.json` `loose`), the rail
    reads `  → + new project` and `    no project shares a word`, and `alt+d` opens the name field
    (no board write).
  - Covers LLR-5511.1, LLR-5511.4 (partly), LLR-5513.9.
- **AT-5516** — the review list's `d`. With the notes of `append` and `append_urls` in the pad,
  `alt+a`, both rows checked (`space`), `d`:
  - `Pipeline nocturno`'s notes gain the block and `Reindexado`'s `urls` gain both URLs; the board
    still holds seven tasks (no new task for either task option);
  - the review list closes with `Dumped 2 of 2 checked`; `alt+u` twice brings both notes back.
  - Covers LLR-5513.11.

## 6. Slice of functions to change (verified at file:line)

| # | group | file | function | change | requirements |
|---|---|---|---|---|---|
| 1 | G1 | suggest.py | `Doc` (`93-105`) | changed: carry `task_id` and `task_title` (empty on a project document) | HLR-5511, HLR-5512 |
| 2 | G1 | suggest.py | `corpus` (`121-171`) | changed: also one document per open task — title at `W_TITLE`, notes at `W_NOTES`, an `@handle` at `W_PEOPLE`, inside the `DOC_CHARS` budget; a standalone task included with an empty project name (R-E1-27) | LLR-5511.1, LLR-5511.2 |
| 3 | G1 | suggest.py | `suggest` (`187-227`) | changed: the sort key gains the document's kind before `lane` — a project before a task on a tie, then the shipped keys, and for a task its title case-folded and its id in place of the position (R-E1-28) | LLR-5511.3 |
| 4 | G3 | app.py | `hit_text` (`1377-1391`) | changed: a task hit draws `add to: <task title> · <project> <cue>`, or `no project` for a standalone task (R-E1-26, R-E1-27); a project hit and `+ new project` unchanged (`rail_rows:1458` and `ReviewList:1525` read it too) | LLR-5512.1, LLR-5512.2 |
| 5 | G3 | app.py | `_key` (`1718-1723`) | changed: a task option's identity carries its task id, so two hits of one project differ | LLR-5512.3 |
| 6 | G3 | app.py | `dump_part` (`1939-1953`) | changed: a task option goes to the append; a project hit or `+ new project` keeps the shipped path (the one path `alt+a`'s `d` shares, so the review list appends too — R-E1-32) | LLR-5513.9, LLR-5513.11, HLR-5513 |
| 7 | G3 | app.py | `_append` (new, beside `_dump` `1955`) | new: the app-side append — the target, the store call, the note's removal (`without_note`), the record, the toast, the repaint, the refresh, and the store's notice shown verbatim (R-E1-29) | LLR-5513.1–.7, LLR-5513.10, LLR-5515.1 |
| 8 | G3 | app.py | `action_undo` (`2127-2188`) | changed: an append record takes its own path — the changed refusal, the gone notice (R-E1-31) | LLR-5514.1–.5, LLR-5514.8 |
| 9 | G2 | inbox.py | `DUMPED` (`60-69`), `Inbox._entry` (`406-434`), `_shape` (`551-562`) | changed: the record that keeps what an append added (the block, the image names, the URLs), strictly validated | LLR-5514.4, LLR-5514.6 |
| 10 | G2 | inbox.py | `append_note` (new, beside `dump_note` `835`) | new: the store-side append — the target, the gone refusal, the notes, `urls`, images, the one board write (the `_dump_open`/`_dump_other` shapes), and the failure notices R-E1-29 rules | LLR-5513.1–.6, LLR-5513.10, LLR-5515.1 |
| 11 | G2 | inbox.py | `entry_for` (`348-360`) + new `append_entry_for` | changed/new: the append's record in the store's key order | LLR-5514.4 |
| 12 | G2 | inbox.py | `undo_append` (new, beside `undo_dump` `1003`) | new: the ends-with check, the separator and lines removed, the images and URLs removed, the note's text back; the images move back through `_images_back` (R-E1-25) and a gone task takes its own path (R-E1-31) | LLR-5514.1–.3, LLR-5514.5, LLR-5514.7, LLR-5514.8 |
| 13 | G2 | inbox.py | `_task_fields` (`247-272`) | reused unchanged: the title line's visible text and the control-stripped body of the block | LLR-5513.1, LLR-5513.8 |

**Count:** 13 slice units in 3 source files (`suggest.py`, `inbox.py`, `app.py`), split by file:
- G1: `suggest.py` (units 1–3).
- G2: `inbox.py` (units 9–13).
- G3: `app.py` (units 4–8).

Reused unchanged, not counted: `note_task`/`note_urls` and the URL rule of R-E1-6 (incD1, in
`inbox.py`), `without_note` (`inbox.py:284`), `with_note` (`inbox.py:299`), `options`
(`suggest.py:247`), `level`/`bars` (`suggest.py:230`, `241`), `board_lanes` (`app.py:890`),
`_images_back` (`inbox.py:1097`, the undo's move back, R-E1-25), the key map (`keymap.py` —
incD2 adds no key: `alt+d`, `alt+o`, `alt+u` are `CaptureView.BINDINGS`, `app.py:1585-1591`, and no
`KEYMAP` entry holds an `alt+` key).

## 7. Counts

5 HLR, 28 LLR, 6 AT, 28 TC (TC-5741..TC-5768); 3 source files, 13 slice units.

## 8. Rulings applied

R-E1-7 (LLR-5511.1–.5, LLR-5512.1–.3), R-E1-8 (LLR-5513.1–.7, .9), R-E1-9 (LLR-5514.1–.6),
R-E1-10 (LLR-5515.1), R-E1-6 (LLR-5513.4, .5, and the URL part of "the note's lines"), R-E1-25
(LLR-5514.7), R-E1-26 (LLR-5512.1, LLR-5513.7), R-E1-27 (LLR-5511.1, LLR-5512.1), R-E1-28
(LLR-5511.3), R-E1-29 (LLR-5513.10), R-E1-30 (LLR-5515.1), R-E1-31 (LLR-5514.8), R-E1-32
(LLR-5513.11), R-E1-1 and R-E1-2 (no layout and no new platform branch).

## 9. Open questions

Every question the first draft left is answered; none is open.

1. **The undo and the image files** — answered by R-E1-25: the names leave `task.images`, the
   files are copied back into the pad's images folder and the board's copies are unlinked
   (`_images_back`); LLR-5514.7.
2. **The exact texts against the approved frames** — answered by R-E1-26: (a) `<N>` counts the
   lines the notes received after the URL-only lines left (`portal_append`: 3 lines → 2);
   (b) singular at 1, `1 line`, `1 link`; (c) a task hit carries the cue after `<project>`. LLR-5513.7
   and LLR-5512.1 carry the three.
3. **A standalone task** — answered by R-E1-27: it is suggested and reads
   `add to: <task title> · no project`; LLR-5511.1 and LLR-5512.1.
4. **The tie's last key for tasks** — answered by R-E1-28: the title case-folded, then the task id,
   in place of the project's position; LLR-5511.3.
5. **The append's unnamed failure paths** — answered by R-E1-29: the shipped dump's texts with
   `— nothing filed.`; LLR-5513.10.
6. **A target that went done** — answered by R-E1-30: it is not open and is refused as R-E1-10
   does; LLR-5515.1.
7. **The undo when the task is gone** — answered by R-E1-31: the note goes back to the pad and the
   toast reads `<task title> is gone — the note is back in the pad.`; LLR-5514.8.
8. **The review list's `d` on a task option** — answered by R-E1-32: it appends through the one dump
   path, with the options fixed before the first append; LLR-5513.11.
