# Requirements — taskboard — incD2, send to an existing task (batch 2026-12-11-batch-02)

E1 rulings: `.dev-flow/2026-12-11-batch-02/00-e1-rulings.md` (R-E1-1, R-E1-2, R-E1-6 … R-E1-10,
and the round-2 rulings R-E1-25 … R-E1-32).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5502, HLR-5511..5515, LLR-5511.n..5515.n, AT-5511..5516, TC-5741..TC-5775.
> - Test cases: one id per LLR, in order — LLR-5511.1 → TC-5741 … LLR-5515.1 → TC-5764; the LLRs
>   the later rulings added follow: the round-2 ones (LLR-5513.10 → TC-5765, LLR-5513.11 → TC-5766,
>   LLR-5514.7 → TC-5767, LLR-5514.8 → TC-5768), the E3 ones (LLR-5511.6 → TC-5769,
>   LLR-5513.12 → TC-5770) and the E5 ones (LLR-5513.13 → TC-5771, LLR-5513.14 → TC-5772,
>   LLR-5513.15 → TC-5773, LLR-5514.9 → TC-5774, LLR-5511.7 → TC-5775).
>
> Base: `770eb64` (COMMISSION). Commission: `COMMISSION.md` (incD2). Rulings implemented here:
> R-E1-7 (the ranked list), R-E1-8 (the append), R-E1-9 (the undo), R-E1-10 (the gone target);
> R-E1-6 for the URL rule the append inherits; R-E1-25 (the images come back), R-E1-26 (the texts
> follow the frame), R-E1-27 (a standalone task), R-E1-28 (task ties), R-E1-29 (the failure
> notices), R-E1-30 (a target that went done), R-E1-31 (undo when the task is gone), R-E1-32 (the
> review list's `d`). The E3 rulings of this batch: R-E3-1 (the detector is uncapped; the 50 is on
> the write), R-E3-3 (the kept record is read leniently), R-E3-4 (`blocked_before` is stored and
> restored), R-E3-5 (incD2 owns every undo notice), R-E3-6 (task ids are checked), R-E3-7 (a
> merge-copy into an existing image folder), R-E3-8 (two corpora). The E5 rulings of the batch:
> R-E5-2 (a colliding image is filed under its new name; the block keeps no `img:` line, the pad
> copy goes, and the record pairs `images` with `sources`), R-E5-3 (the append obeys the shipped
> link rule before any write) and R-E5-4 (the open board's append and undo save atomically). The
> accepted E5 MINORs (E5-D2-3..8) are applied too. R-E3-2 (highlight offsets) is
> incD4's and touches nothing here (the capture view has no highlight map). R-E1-1 and R-E1-2 are
> respected trivially: nothing is re-laid out, and incD2 touches no platform branch.
>
> Every score, row, count and date below is read from `incD2/examples/examples.json`, produced by
> `examples/compute_examples.py` (run with the project interpreter). R-E3-8 splits the scorer in
> two corpora: the script's **project half is checked against the shipped `taskboard.suggest` on
> the same boards** (score, order and `why` identical, `self_check_rows`), so every project number
> here is the shipped scorer's number; the **task half is this increment's own** mirror over the
> task documents alone, and no shipped project score moves because of it. None is typed by hand.
> TODAY is Friday 2026-12-11, so `<Mon D>` is `Dec 11`.
>
> Line numbers in § 6 were verified on the tree in this workspace, not on a commit (this seat does
> not run git).

## 1. Scope

**In:**
- The suggestion list of R-E1-7: one document per open task beside the projects, the weights, one
  ranked list, ties project-first, at most three hits, the task hit's text — the tasks scored
  against their own corpus and the projects against the shipped one (R-E3-8), and a task whose id
  the id rule cannot name never a target (R-E3-6).
- `alt+o` over a list that now holds tasks, so each hit of a note is chosen one at a time.
- `alt+d` on a task option: the dated separator and the note's lines, its images, its URLs, the
  task's own fields untouched, the note leaving the pad, the toast.
- The append's record in the store, `alt+u` over it, and the changed-task refusal.
- The refusal of a target task that was deleted or archived before filing, moved to its board's
  last phase (R-E1-30), or named by an id outside the id rule (R-E3-6).
- The review list's `d` on a task row, through the same append path (R-E1-32).
- The append's own failure notices, worded as the shipped dump's with `— nothing filed.` (R-E1-29),
  the missing-image notice, and the rollback that leaves the target as it was.
- The undo of an append when the task is gone (R-E1-31), the image files it brings back
  (R-E1-25), and the `blocked` state it puts back (R-E3-4).

**Not in:**
- Text paste, copy, image paste and URL detection themselves (incD1, R-E1-3 … R-E1-6). incD2
  reuses incD1's `url_spans`/`note_urls` unchanged, uncapped (R-E3-1).
- The waiting state (incD3), the `recent` block and every colour of the rail and the pad (incD4).
- The layout (R-E1-1), the mouse, and the platform branches (R-E1-2: incD2 adds no platform
  branch; its one branch, the append, is the same on every platform).

**Definitions.**
- *Readable board*: a lane of `board_lanes(app)` (`app.py:890`) whose board is not None — the open
  board, or another board whose file parses.
- *Open task*: a task of a readable board that is not archived, not in its board's last phase
  (`Board.is_done`, `models.py:1320-1321`) and whose `id` is a plain `[A-Za-z0-9_-]{1,64}` string
  (R-E3-6). A task that belongs to no project — or whose `project_id` names no project of its
  board — is *standalone*, and is suggested too (R-E1-27).
- *Hit*: a document whose score is at least `LOW` (0.08, `suggest.py:38`); at most `MAX_HITS` (3,
  `suggest.py:49`) are kept, best first (`examples.json` `cuts`), from the one merged list.
- *The ranked list*: the note's hits from the two corpora (R-E3-8), ordered by score, then a
  project before a task on a tie, then the shipped order
  (`(−score, lane, project name case-folded, project name)`) and, for a task, its title
  case-folded and then its task id in place of the project's position (R-E1-28).
- *Chosen option*: the hit the note's `→` rail row shows; `alt+o` moves it through the list.
- *The note's lines*: the note's text as a dump writes it — `_task_fields(text, set(moved),
  written)` as incD1 amends it (`inbox.py:247-272`, incD1's LLR-5507.3): the title line's visible
  text (`_visible`, highlight markers dropped), the other lines verbatim with control characters
  removed, an image line whose image moved left out, a line holding only a URL left out **when
  every URL it holds was written to the task** (R-E1-6, `note_lines` of `compute_examples.py`),
  outer blank lines dropped.
- *The appended block*: the line `— <Mon D>, from capture —` and then the note's lines, joined by
  newlines (`examples.json` `append.block`).
- *`<task title>`*: the task's title as its board holds it — for a refused target, the title the
  suggestion's document carries (`Doc.task_title`), so a deleted task is still named (E3-incD2-3).
  *`<project>`*: the name of the project the task belongs to, or the text `no project` for a
  standalone task (the approved frames: `typical-196x62.txt:3` reads
  `add to: Arreglar el login · Portal cliente`; R-E1-27), in the rail row, the toast and the
  record alike.
- *`<Mon D>`*: the three-letter month and the day without a leading zero — `Dec 11` — read from
  `inbox.datetime` when the append writes the separator, and from the same module when the store
  prunes (the clock seam of `inbox.py`, frozen in the tests, E3-incD2-13).
- *Exact texts:*
  - task hit: `add to: <task title> · <project> <cue>`, the cue being `bars` of the hit's score,
    drawn after the project as the frame does (R-E1-26); `add to: Revisar el widget · no project
    ▰▰▰` for a standalone task (R-E1-27)
  - toast: `Added to <task title> · <project> — <N> lines, <K> links · alt+u undo`, where `<N>` is
    the number of lines the block put in the notes after the URL-only lines left — the block's
    lines **minus the separator** (`append.block_lines` 4, `append.toast_lines` 3) — and `<K>` the
    number of URLs the filing added to the task's links; both words are singular at 1 — `1 line`,
    `1 link` (R-E1-26, E3-incD2-18)
  - undo refusal: `The task changed since — nothing undone.`
  - gone target: `<task title> is no longer open — nothing filed.`
  - a task id outside the rule: the same gone-target text, the id refused before any lookup or
    `images/<task id>/` use (R-E3-6)
  - undo of a gone task: `<task title> is gone — the note is back in the pad.` (R-E1-31, R-E3-5)
  - the append's failure paths: the shipped dump's texts with `— nothing filed.` in place of
    `— nothing dumped.` (R-E1-29, `examples.json` `notices.save_failed`, `image_failed`,
    `unreadable`, `changed_while_filing`), and an outer `OSError`'s `str(exc)` as the dump shows it
  - a missing pad image: the dump's `N image(s) not found: <names>` notice (`missing_image`)

## 2. Source user story

- **US-5502.** A note can go into an existing task, not only into a new task of a project. The pad
  suggests tasks and projects in one ranked list.

## 3. High-level requirements

### HLR-5511 — the list scores open tasks beside projects
- **Traceability:** US-5502 · COMMISSION incD2 · R-E1-7 · R-E1-27 · R-E1-28 · BRIEF-2 § 1.
- **Statement:** The system shall score every open task on every readable board — whether or not it
  belongs to a project — beside that board's non-archived projects, in one list ranked by score,
  the tasks against their own corpus and the projects against the shipped one (R-E3-8), leaving
  out a task whose id the id rule cannot name (R-E3-6).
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
  list's `d`, with the shipped dump's notice when a path fails or an image is missing, and with
  nothing of a failed filing left behind.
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
  belongs to no project — and a task whose `project_id` names no project of its board, which
  counts as standalone (E3-incD2-22).
  - Threshold: on the one-board fixture of `examples.json` `open_only` (last phase `Done`) the note
    `old golden set` offers `add to: Old golden review · Archivo ▰▰▰` (0.8933, the task in
    `Review`) and `Archivo · Clientes ▰▰▰` (0.7016); the archived `Old golden set` and the `Done`
    `Old golden report` appear in no row of the rail; the standalone task of `standalone_case` is
    offered as `add to: Revisar el widget · no project ▰▰▰` (0.9428); the orphan task of
    `orphan_case` (its `project_id` `p-ghost` names no project) is offered as
    `add to: Revisar el widget · no project ▰▰▰` (0.9428) beside the truly standalone
    `add to: Pintar el widget · no project ▰▱▱` (0.119); 6/6.
  - *NC:* include an archived task: `Old golden set` appears in a row: RED. (TC-5741)
- **LLR-5511.2 — Ubiquitous.** The system shall weigh a matching word of a task's title twice, a
  word of its notes once, and an `@handle` in its notes twice.
  - Threshold: note `ruedas` on the fixture of `examples.json` `weights_case`: the task `Ruedas`
    (`Muelles`, 0.4204, the word in its title) is listed above the task `Invierno` (`Nevera`,
    0.181, the same word in its notes); the task `Coche` (notes `@maria ruedas`) holds `@maria`
    at 2 and `rueda` at 1 (its weighted counts); 3/3.
  - *NC:* weigh a note word like a title word: the two documents' norms become equal and the two
    scores become one value, so the threshold's 0.4204 / 0.181 fails: RED. (TC-5742)
- **LLR-5511.3 — Ubiquitous.** The system shall rank the note's documents of both corpora in one
  list by score, a project before a task on a tie, then by the shipped order and, for two tasks,
  by the title case-folded and then by the task id (R-E3-8).
  - Threshold: note `Reindexar el ingest` on the two-project fixture of `examples.json`
    `tie_case` (project `The`, whose name is a stop word, holds one task of that title; project
    `Ingest de datos` holds another): the rows in order are `The · Trabajo ▰▰▰`,
    `add to: Reindexar el ingest · Ingest de datos ▰▰▰`,
    `add to: Reindexar el ingest · The ▰▰▰`, all three at 1.0; the project `Ingest de datos`
    (0.7237, the shipped project corpus) is fourth; on `task_tie_case` the note `widget` lists
    `add to: widget Alfa · Inbox ▰▰▰` before `add to: Widget Zulu · Inbox ▰▰▰` at the equal score
    0.3027 (the raw titles sort the other way), and the two `Widget gamma` tasks of one score
    0.3536 come in the id order `t-g1`, `t-g2`, while their board positions are 1 and 0; 6/6.
  - *NC:* sort by the shipped key alone: the project `The` falls below the task whose project name
    `Ingest de datos` sorts first: RED. (TC-5743)
- **LLR-5511.4 — Ubiquitous.** The system shall keep at most three hits of the merged list, each
  scoring at least 0.08.
  - Threshold: note `pintar las paredes del baño antes del viernes` on the two-board fixture:
    four documents score at or above 0.08 (the fourth, `Facturación`, 0.1019) and the list holds
    exactly three — `add to: Pintar el baño · Reforma ▰▰▰` (0.7113), `Reforma · Casa ▰▰▰`
    (0.4233), `add to: Pago de proveedores · Facturación ▰▰▱` (0.2018); 2/2.
  - *NC:* keep every hit: the fourth row appears: RED. (TC-5744)
- **LLR-5511.5 — If a board's file cannot be read, then the system shall leave that board's tasks
  and projects out of the list and count it in the head as `<N> board(s) not read`.
  - Threshold: a registry of two boards, one whose file is missing: no row names that board, and
    the head reads `CAPTURE  … · 1 board not read` (`capture_head`, `app.py:1400-1401`); 2/2.
  - *NC:* drop `corpus`'s `if board is None: continue` (`suggest.py:133-134`): building the corpus
    raises on the missing board: RED. (TC-5745)
- **LLR-5511.6 — If a task's id is not a plain `[A-Za-z0-9_-]{1,64}` string, then the system shall
  leave that task out of the suggestion documents, so it is never a target (R-E3-6).
  - Threshold: the one-board fixture of `examples.json` `hostile_id` (the tasks `Widget delta`
    `t-ok`, `Widget gamma` with the id `123`, `Widget epsilon` with the id `../../escaped`): the
    task documents are exactly `["Widget delta"]`, both unusable ids fail the rule
    (`id_ok_escaped` false, `id_ok_int` false), and the note `widget` offers `Inbox` and
    `Widget delta` — never `Widget gamma` nor `Widget epsilon`; 3/3.
  - *NC:* build a document for the id `../../escaped`: the rail offers `Widget epsilon`: RED.
    (TC-5769)
- **LLR-5511.7 — Ubiquitous.** The system shall drop control characters and lone surrogates from
  a task's title and its project's name where the suggestion document is built, so no painted hit
  row carries a character `utf-8` cannot encode (E5-D2-7).
  - Threshold: a board whose task title is `Bad \ud800 title` and whose project name is
    `Pro\ud800ject`: the task document's `task_title` is `Bad  title` (the surrogate dropped), the
    project document's `project_name` is `Project`, the hit's row holds no `\ud800` and its
    `encode("utf-8")` does not raise; 3/3.
  - *NC:* keep the lone surrogate in the document: painting the row raises `UnicodeEncodeError`:
    RED. (TC-5775)

### 4.2 The hit's text and the choice (HLR-5512)

- **LLR-5512.1 — Ubiquitous.** The system shall write a task hit as
  `add to: <task title> · <project> <cue>`, the cue being the score's confidence bars, and
  `no project` for a task that belongs to none.
  - Threshold: on the two-board fixture, the note `Arreglar el login del portal` (title line, one
    body line and a URL-only line) has the `→` row `  → add to: Arreglar el login · Portal
    cliente ▰▰▰` (0.9105) and the `or` row holding `add to: Login con SSO · Portal cliente ▰▰▰`
    (0.5885); the standalone task of `standalone_case` reads `add to: Revisar el widget · no
    project ▰▰▰`; 3/3.
  - *NC:* write the board's chip instead of the project's name: the row reads
    `add to: Arreglar el login · Trabajo ▰▰▰`: RED. (TC-5746)
- **LLR-5512.2 — Ubiquitous.** The system shall write a project hit as it does today:
  `<project> · <board> <cue>`.
  - Threshold: in the note above the `or` row holds `Portal cliente · Trabajo ▰▰▰` (0.774); on the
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
  note's lines — `_task_fields(text, set(moved), written)` as incD1 builds it, the URLs the append
  wrote as its third input (E3-incD2-11) — after one newline: the notes being the block alone when
  they are empty, and the newlines they already end with left in place (E3-incD2-14).
  - Threshold: the task `Pipeline nocturno` (notes `el ingest indexa los chunks cada noche`) and
    the note of `examples.json` `append`: its notes become
    `el ingest indexa los chunks cada noche\n— Dec 11, from capture —\nchunks del ingest\n…`
    (`append.notes_after`, the block `append.block` of 4 lines); a task whose notes are empty
    (`append_empty`) gets the block alone (`equals_block` true); a task whose notes end in `\n`
    (`tail_case`) becomes `text\n\n— Dec 11, from capture —\n…` and loses no tail; 3/3.
  - *NC:* append the lines without the separator: no notes text holds
    `— Dec 11, from capture —`: RED. (TC-5749)
- **LLR-5513.2 — Event.** When the append succeeds, the system shall remove the note from the pad.
  - Threshold: a pad of eleven notes loses one (the head reads `10 notes`); the note's text is in
    no part of the pad; 2/2.
  - *NC:* leave the note in the pad: it is still there after the append: RED. (TC-5750)
- **LLR-5513.3 — Event.** When the appended note holds images, the system shall add each to the
  task's `images` as the board's own copy under `images/<task id>/`, creating that folder when it
  is missing and taking the first free ` (2)`, ` (3)`… name before the extension when one is
  taken, so nothing already there is overwritten (R-E3-7).
  - Threshold: the note `Pipeline nocturno\nimg: api.png` (its image in the pad's images folder):
    the task's `images` gains one entry whose name is `api.png` and whose parent folder is the
    board's `images/<task id>/`, and that file exists (`append_images.image_after_suffix`,
    `file_exists` true, `file_bytes` `png`); with the folder already holding `api.png` of its own
    (`existing_folder`) the copies are `api (2).png` then `api (3).png` and the old file's bytes
    are still `old`; 4/4.
  - *NC:* append the pad's path (`inbox-images/api.png`) instead of the board's copy: the entry's
    parent is the pad's folder: RED. (TC-5751)
- **LLR-5513.4 — Event.** When the appended note holds URLs, the system shall add to the task's
  `urls` the distinct URLs `note_urls` gives, in order of appearance and uncapped (R-E3-1),
  skipping any the task already has.
  - Threshold: the note `Reindexado\nrevisar el schema https://api.example.com/docs y
    https://api.example.com/swagger` adds `[…]docs, […]swagger` in that order and leaves the line
    whole because its URLs sit inside a sentence (`append_urls.lines_kept`); with the task already
    holding `[…]docs`, the same note adds only `[…]swagger`; 3/3.
  - *NC:* add a URL the task already holds: the task's `urls` holds `[…]docs` twice: RED.
    (TC-5752)
- **LLR-5513.5 — If the note holds more than 50 URLs the task does not already have, then the
  system shall add the first 50 in order of appearance and no more, `note_urls` itself still
  returning every URL (R-E3-1).
  - Threshold: a note of 51 URL-only lines (`examples.json` `url_cap`): `note_urls` gives 51 and
    the task's `urls` gains 50 entries ending `https://example.com/doc-50`; `doc-51` is not among
    them but its line stays in the block (`block_keeps_fifty_first_line` true), because not every
    URL that line holds was written (incD1 LLR-5507.3); 3/3.
  - *NC:* add every URL: `doc-51` is in the task's `urls`: RED. (TC-5753)
- **LLR-5513.6 — Event.** When the append succeeds, the system shall leave the task's phase,
  start date, due date and project unchanged, and add no task to the board.
  - Threshold: `Pipeline nocturno` keeps `Doing`, `2026-12-01`, `2026-12-20` and `p-ingest`, and
    its board holds the same seven tasks before and after; 2/2.
  - *NC:* create the note as a new task as well: the board holds eight: RED. (TC-5754)
- **LLR-5513.7 — Event.** When the append succeeds, the system shall show the toast
  `Added to <task title> · <project> — <N> lines, <K> links · alt+u undo`, `<N>` counting the
  block's lines minus the separator (`append.block_lines` 4, `toast_lines` 3) and each word
  singular at 1.
  - Threshold: the note of `append` (three lines, no URL) gives
    `Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo`; the note of
    `append_urls` (two lines, two URLs inside a sentence) gives
    `Added to Reindexado · Ingest de datos — 2 lines, 2 links · alt+u undo`; the note of
    `portal_append` (three lines, its third a URL-only line) gives
    `Added to Arreglar el login · Portal cliente — 2 lines, 1 link · alt+u undo`; the note of
    `single_counts` (its second line a URL-only line) gives
    `Added to Reindexado · Ingest de datos — 1 line, 1 link · alt+u undo`; a standalone target
    reads `Added to Revisar el widget · no project — 3 lines, 0 links · alt+u undo`
    (`standalone_append`, E3-incD2-19); 5/5.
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
  - Threshold: the note `Regar los tomates\nel riego por goteo cada mañana` (its chosen option is
    the project `Huerta`, 0.7174, `examples.json` `huerta`) creates a task titled
    `Regar los tomates` in that project (the board goes from six tasks to seven), the note leaves
    the pad, and the shipped toast reads `Dumped → Huerta · Casa   ·   alt+u undo`
    (`huerta.dump_toast`); 3/3.
  - *NC:* branch a project hit into the append: no task is created: RED. (TC-5757)
- **LLR-5513.10 — If the append fails on its board write, an image move or the target's read, or
  the target's board changes while filing, or an `OSError` escapes the store, then the system shall
  show the shipped dump's notice for that path, word for word, with `— nothing filed.` in place of
  `— nothing dumped.` (an escaped `OSError` as its own `str(exc)`, as the dump shows it), leave the
  note in the pad and the target as it was: the in-memory task changed only after the board's save
  succeeded, and the images it copied removed when that save fails (E3-incD2-10).
  - Threshold: `examples.json` `notices.save_failed` reads `Casa could not be saved: disk full —
    nothing filed.`; `notices.image_failed` reads `An image could not be moved: disk full —
    nothing filed.`; `notices.unreadable` reads `Casa's file cannot be read — nothing filed.`;
    `notices.changed_while_filing` reads `Casa changed while filing — nothing filed.`; an escaped
    `OSError` keeps the dump's `str(exc)` (`notices.outer_os_error` `disk full`); in each case no
    task is added, the target's notes, urls and images are as they were, no copied image stays and
    no board file is written; a save failure on the OPEN board goes through its atomic save,
    restores the task in memory too and leaves the file's bytes unchanged (R-E5-4, LLR-5513.15);
    5/5.
  - *NC:* word the failure as the dump does, `— nothing dumped.`: the toast holds `nothing dumped`:
    RED. (TC-5765)
- **LLR-5513.11 — Event.** When `d` is pressed in the review list over a checked row whose chosen
  option is a task, the system shall append through the same path as `alt+d`, with every row's
  option fixed before the first append and one corpus rebuild after the batch (`_append` forwards
  `dump_part`'s `rebuild` flag, E3-incD2-17).
  - Threshold: on `append` a checked row whose chosen option is `Pipeline nocturno` → that task's
    notes gain the block (`append.notes_after`), the board still holds seven tasks, and a second
    checked row of a different project is not affected; the documents are rebuilt once; 2/2.
  - *NC:* let the review list create a new task for a task option: the board holds eight: RED.
    (TC-5766)
- **LLR-5513.12 — If a pad image the note names is missing, then the system shall append the note
  with that image line left in the block, add no image to the task, and show the dump's
  `N image(s) not found: <names>` notice (E3-incD2-20).
  - Threshold: the note `Reindexado\nrevisar el schema\nimg: gone.png` with no `gone.png` in the
    pad's images folder: the block keeps the `img: gone.png` line (`missing_image.block`), the
    task's `images` gains nothing (`images_after` `[]`), and the toast reads
    `1 image(s) not found: gone.png` (`missing_image.notice`) beside the append's own toast; 3/3.
  - *NC:* drop the notice: the image line leaves the block, or no notice is shown: RED. (TC-5770)
- **LLR-5513.13 — Event.** When the task's image folder already holds the note's image name, the
  system shall copy it under the first free ` (2)`, ` (3)`… name, leave no `img:` line for it in
  the appended block (it moved), remove the pad's copy once the board save succeeds, and record in
  `appended` the destination name in `images` and the pad name it came from in `sources` (R-E5-2).
  - Threshold: the note `Pipeline nocturno\nimg: api.png` over a folder already holding `api.png`
    (`existing_folder`, old bytes untouched): the copy is `api (2).png`, the block is the
    separator and `Pipeline nocturno` with no `img:` line, the pad's `api.png` is gone, the
    record's `appended.images` is `["api (2).png"]` and `appended.sources` is `["api.png"]`; 4/4.
  - *NC:* pass the destination name where the note's source name belongs: the block keeps
    `img: api.png` and the pad copy is never removed: RED. (TC-5771)
- **LLR-5513.14 — Unwanted.** If the pad's images folder, the board's `images/` folder or
  `images/<task id>/` is a symbolic link or a junction, or resolves outside the board's folder,
  then the system shall refuse the filing before any write with
  `An image could not be moved: a linked images folder — nothing filed.`, create nothing, copy
  nothing, leave the pad's copy in place and leave the board file byte-identical (R-E5-3).
  - Threshold: a symlinked `images/<task id>/` and a symlinked `images/` each refuse with that
    notice ending `— nothing filed.`, the link's target folder stays empty, the pad's `api.png`
    stays and the board file's bytes are unchanged; 2/2.
  - *NC:* follow the link (the shipped `_merge_images` does): the copy lands outside
    `images/`: RED. (TC-5772)
- **LLR-5513.15 — Event.** When the append into the open board saves, the system shall write the
  board through `Board.save_atomic`, the path whose failed save puts the in-memory task back as it
  was, writes no record, removes the image copies it made, leaves the board file's bytes unchanged
  and shows the shipped write-failure notice `— nothing filed.` (R-E5-4).
  - Threshold: with `Board.save_atomic` raising `OSError("disk full")` and `Board.save` poisoned,
    the filing calls `save_atomic` once and `save` never, shows
    `Trabajo could not be saved: disk full — nothing filed.`, the in-memory task's notes and images
    are as they were, the board file's bytes are unchanged, no copied image stays and `inbox.json`
    holds no record; 5/5.
  - *NC:* save through `Board.save` (the truncating write): the board file loses its second half:
    RED. (TC-5773)

### 4.4 The undo (HLR-5514)

- **LLR-5514.1 — Event.** When `alt+u` is pressed over an append record, the system shall remove
  the separator, the appended lines and the one newline the append put before them from the task's
  `notes`, leaving them exactly as they were before — the tail the notes ended with included
  (E3-incD2-14).
  - Threshold: after the append of `append`, `alt+u` leaves the notes
    `el ingest indexa los chunks cada noche` (`examples.json` `undo.notes_after_undo`); the notes
    end with the block before the undo (`intact_ends_with_block` true); after the append of
    `tail_case` the notes are `text\n` again (`tail_case.notes_after_undo`) and the whitespace-only
    notes of `tail_case.plain_before` (`"  \n"`) come back whole (`plain_after_undo`); 3/3.
  - *NC:* remove the note's lines but leave the separator: the notes end with
    `— Dec 11, from capture —`: RED. (TC-5758)
- **LLR-5514.2 — Event.** When `alt+u` is pressed over an append record, the system shall remove
  from the task the image names and the URLs that filing added, and nothing else, and put the
  task's `blocked` back to the state the record kept in `blocked_before` (R-E3-4).
  - Threshold: with the task's `urls` `[https://api.example.com/docs]` before the append of
    `append_urls`, the undo leaves `[https://api.example.com/docs]`
    (`undo.urls_undo_of_append_urls`); the images removed from `append_images` leave `[]`
    (`undo.images_undo_of_append_images`); the record's `blocked_before` is `false`
    (`undo.blocked_before`) and the undo leaves the task's `blocked` at that value
    (`undo.blocked_restored` false); 4/4.
  - *NC:* clear the task's `urls` and `images` whole: the URL it already held is gone: RED.
    (TC-5759)
- **LLR-5514.3 — Event.** When `alt+u` is pressed over an append record, the system shall return
  the note to the pad as a note of its own.
  - Threshold: the pad holds the note's text again (`undo.restored_note`, `append.note`), as a
    part of its own (`with_note`, `inbox.py:299-310`) — not appended inside another note; 2/2.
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
- **LLR-5514.6 — If a stored record is not well formed — a required field of the wrong type, an
  optional key of the wrong type, an image name that fails the image-name rule, or an append
  record whose `appended.block` is empty or does not open with the separator line — then the system
  shall read no record for it and undo nothing; a shipped eight-key dump record is still read, its
  `kind` defaulting to `"dump"` (R-E3-3, E3-incD2-9).
  - Threshold: a store whose newest entry holds `"kind": 7` → `alt+u` reads `Nothing to undo.` and
    the board is byte-identical; an entry whose `images` holds `../x.png` → the same; an append
    record whose `appended.block` is `""` → `Inbox._entry` gives None and `alt+u` reads
    `Nothing to undo.` (`record.empty_block_rejected`, `notices.malformed`), the board
    byte-identical; the shipped
    eight-key record is accepted by both the shipped and the lenient read
    (`record.old_eight_key_accepted_by_shipped_entry`, `old_eight_key_accepted_by_lenient`), and an
    append record of `append`'s keys with its separator-first `appended.block` is accepted
    (`record.append_record_accepted`, `record.keys`); 4/4.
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
  (incD2 owns every undo notice, dump and append alike, R-E3-5).
  - Threshold: after the append of `append`, the task deleted from its board file (then archived) →
    `alt+u` shows `Pipeline nocturno is gone — the note is back in the pad.`
    (`examples.json` `notices.undo_gone`), the note is in the pad again, and the board file's bytes
    are unchanged; 3/3.
  - *NC:* treat a gone task as an edited one: the toast holds `The task changed since`: RED.
    (TC-5768)
- **LLR-5514.9 — Event.** When `alt+u` removes the image names an append added, the system shall
  remove each by its exact path under `images/<task id>/`, so an entry with the same basename in
  another folder stays, and restore each file under the pad name the record's `appended.sources`
  pairs it with (E5-D2-3, R-E5-2).
  - Threshold: a task holding `/somewhere/else/api.png` before the append of `append_images` keeps
    that entry after the undo while the filing's own `images/<task id>/api.png` entry and file are
    gone; a colliding filing returns `api.png` to the pad once (TC-5771); 2/2.
  - *NC:* match by basename: the same-named entry in `/somewhere/else/` is removed too: RED.
    (TC-5774)

### 4.5 The gone target (HLR-5515)

- **LLR-5515.1 — If the target task was deleted or archived before filing, moved to its board's
  last phase, or is named by an id outside `[A-Za-z0-9_-]{1,64}` (R-E3-6), then the system shall
  show `<task title> is no longer open — nothing filed.`, leave the note in the pad and write no
  board file — the title read from the suggestion's document when the task can no longer be
  looked up (E3-incD2-3), and the id refused before any lookup or `images/<task id>/` use.
  - Threshold: the note `Pasar la ITV\ncambiar las ruedas antes de diciembre`, whose chosen option
    is the `Casa` board's task `Ruedas de invierno` (0.6646, `examples.json` `other_board`); the
    task deleted from that file → the toast `Ruedas de invierno is no longer open — nothing
    filed.`, the note still in the pad, the file's bytes unchanged; the same with the task
    archived; the same with the task moved to `Done` (`other_board.done_notice`); a target named
    by the id `../../escaped` (`hostile_id`, `id_ok_escaped` false, the id's path would leave
    `images/`) → `Widget epsilon is no longer open — nothing filed.` (`hostile_id.refused_notice`),
    no `images/` folder created outside the task's own, no board write; 8/8.
  - *NC:* file into the task found by id regardless of its state: a board write happens: RED.
    (TC-5764)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over board files in `tmp_path`, pressing
the real keys on `CaptureView` (`n`, `alt+o`, `alt+d`, `alt+u`, `esc`), with `tests/conftest.py`
pointing `Path.home()` at a temporary folder and the app's clock frozen to 2026-12-11 at **both**
modules an append reads — `inbox.datetime` (the separator's `<Mon D>` and the store's prune) and
`app_module.datetime` (the record's `at`) — each with the
`monkeypatch.setattr(module, "datetime", _Now)` pattern of `tests/test_startup_backdrop.py:36-60`
(E3-incD2-13). The ATs write the two boards of `examples.json` `fixture` (`Trabajo`, `Casa`) plus
`inbox.json`, `inbox-images/`, `people.json`, `marks.json` and `boards.json` under
`<home>/.taskboard`, and put the note in the pad through the pad (as `tests/capture_fixture.set_pad`
does).

- **AT-5511** — the task destination and the append. With the note of `examples.json` `append`
  (`chunks del ingest\nel pipeline nocturno dejó de indexar\npreguntar a @daniel`) in the pad
  and the cursor in it:
  - the rail's `→` row reads `  → add to: Pipeline nocturno · Ingest de datos ▰▰▰` (0.8769, above
    its project's 0.641);
  - `alt+d` → the task's notes become
    `el ingest indexa los chunks cada noche\n— Dec 11, from capture —\nchunks del ingest\n…`
    (`append.notes_after`), its phase `Doing`, start `2026-12-01`, due `2026-12-20` and project
    `p-ingest` are unchanged, the board still holds seven tasks, the note is gone from the pad, and
    the toast reads `Added to Pipeline nocturno · Ingest de datos — 3 lines, 0 links · alt+u undo`;
  - then, with the note of `append_urls` (`Reindexado\nrevisar el schema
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
| 1 | G1 | suggest.py | `Doc` (`93-105`) | changed: carry `kind` (`"project"`/`"task"`), `task_id` and `task_title` (the last two empty on a project document) | HLR-5511, HLR-5512 |
| 2 | G1 | suggest.py | `corpus` (`121-171`) | changed: two corpora — the shipped project documents with the idf they have today, and a task corpus of its own (R-E3-8): one document per open task whose id is a plain `[A-Za-z0-9_-]{1,64}` string (R-E3-6), title at `W_TITLE`, notes at `W_NOTES`, an `@handle` at `W_PEOPLE`, inside the `DOC_CHARS` budget; a standalone task — and one whose `project_id` names no project (E3-incD2-22) — included with an empty project name (R-E1-27); controls and lone surrogates dropped from the title and project name (R-E5 MINOR E5-D2-7, LLR-5511.7) | LLR-5511.1, LLR-5511.2, LLR-5511.6, LLR-5511.7 |
| 3 | G1 | suggest.py | `suggest` (`187-227`) | changed: each half scored with its own idf, the two hit lists merged by score (R-E3-8) and the sort key gaining the document's kind right after the score — a project before a task on a tie, then the shipped keys, and for a task its title case-folded and its id in place of the position (R-E1-28) | LLR-5511.3, LLR-5511.4 |
| 4 | G3 | app.py | `hit_text` (`1377-1391`) | changed: a task hit draws `add to: <task title> · <project> <cue>`, or `no project` for a standalone task (R-E1-26, R-E1-27); a project hit and `+ new project` unchanged (`rail_rows:1458` and `ReviewList:1525` read it too) | LLR-5512.1, LLR-5512.2 |
| 5 | G3 | app.py | `_key` (`1718-1723`) | changed: a task option's identity carries its task id, so two hits of one project differ | LLR-5512.3 |
| 6 | G3 | app.py | `dump_part` (`1939-1953`) | changed: a task option goes to the append; a project hit or `+ new project` keeps the shipped path (the one path `alt+a`'s `d` shares, so the review list appends too — R-E1-32) | LLR-5513.9, LLR-5513.11, HLR-5513 |
| 7 | G3 | app.py | `_append` (new, beside `_dump` `1955`) | new: the app-side append — the target, the store call, the note's removal (`without_note`), the record, the toast (`<N>` the block's lines minus the separator, `<project>` `no project` for a standalone target), the missing-image notice, the repaint, the refresh, the `rebuild` flag forwarded (E3-incD2-17), the store's notice shown verbatim (R-E1-29), and the gone notice worded from the hit's `task_title` when the target can no longer be looked up (E3-incD2-3) | LLR-5513.1–.7, LLR-5513.10, LLR-5513.12, LLR-5515.1 |
| 8 | G3 | app.py | `action_undo` (`2127-2188`) | changed: an append record takes its own path — the changed refusal, the gone notice (R-E1-31), the note back as its own note, and the malformed record's `Nothing to undo.` (E3-incD2-21) | LLR-5514.1–.5, LLR-5514.8, LLR-5514.6 |
| 9 | G2 | inbox.py | `DUMPED` (`60-69`), `Inbox._entry` (`406-434`), `_shape` (`551-562`) | changed: the record gains `kind` (`"dump"`/`"append"`) and, on an append, the `urls` it added, the `appended` bag (`block`, `urls`, `images`, `sources` — R-E5-2) and `blocked_before`, read leniently over the shipped eight required keys plus the batch's optional ones, a wrong-typed optional dropping the record, and an append record's `appended.block` required non-empty with the separator as its first line (R-E3-3, R-E3-4, R-E5-2, E3-incD2-9) | LLR-5514.4, LLR-5514.6, LLR-5513.13 |
| 10 | G2 | inbox.py | `append_note` (new, beside `dump_note` `835`) | new: the store-side append — the target id checked against `ID_RE` before any lookup or `image_dir` (R-E3-6), the gone refusal, the link rule (`_links_ok`) before `_merge_images` (R-E5-3), the notes (`_task_fields(text, set(sources), written)`, the tail kept, R-E5-2), `urls`, the merge-copy into an existing `images/<task id>/` with ` (2)`/` (3)` names (R-E3-7), the destination names to `task.images` and the pad names to the record, the one board write (`save_atomic` on both the open and other-board shapes) with the in-memory task changed only after the save and rolled back on `OSError` (R-E5-4), the clock read from `inbox.datetime`, and the failure notices R-E1-29 rules | LLR-5513.1–.6, LLR-5513.10, LLR-5513.13–.15, LLR-5515.1 |
| 11 | G2 | inbox.py | `entry_for` (`348-360`) + new `append_entry_for` | changed/new: `entry_for` writes `kind` `"dump"`; `append_entry_for` writes the append's record — `kind` `"append"`, the URLs, the `appended` bag (the block, the URLs, the destination image names and their `sources`) and `blocked_before` — in the store's key order (R-E5-2) | LLR-5514.4, LLR-5514.6, LLR-5513.13 |
| 12 | G2 | inbox.py | `undo_append` (new, beside `undo_dump` `1003`) | new: the ends-with check over a non-empty block, the separator, lines and the one newline removed, the images removed by their exact path and the URLs removed, `blocked_before` restored (R-E3-4, R-E5-2/3), the note's text back; the images move back through `_images_back` under their `sources` names (R-E1-25, R-E5-2); the open board saves atomically (R-E5-4) and a gone task takes its own path (R-E1-31) | LLR-5514.1–.3, LLR-5514.5, LLR-5514.7–.9, LLR-5514.8 |
| 13 | G2 | inbox.py | `_task_fields` (`247-272`) | changed (incD1's signature, R-E3-1): called as `_task_fields(text, set(moved), written)` — the title line's visible text, the control-stripped body of the block, an image line whose image moved left out, and a URL-only line left out only when every URL it holds was written | LLR-5513.1, LLR-5513.8 |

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

5 HLR, 35 LLR, 6 AT, 35 TC (TC-5741..TC-5775); 3 source files, 13 slice units.

## 8. Rulings applied

R-E1-7 (LLR-5511.1–.5, LLR-5512.1–.3), R-E1-8 (LLR-5513.1–.7, .9), R-E1-9 (LLR-5514.1–.6),
R-E1-10 (LLR-5515.1), R-E1-6 (LLR-5513.4, .5, and the URL part of "the note's lines"), R-E1-25
(LLR-5514.7), R-E1-26 (LLR-5512.1, LLR-5513.7), R-E1-27 (LLR-5511.1, LLR-5512.1), R-E1-28
(LLR-5511.3), R-E1-29 (LLR-5513.10), R-E1-30 (LLR-5515.1), R-E1-31 (LLR-5514.8), R-E1-32
(LLR-5513.11), R-E1-1 and R-E1-2 (no layout and no new platform branch).

The E3 rulings: R-E3-1 (LLR-5513.4, .5, and the note's lines), R-E3-3 (LLR-5514.6, § 6 unit 9),
R-E3-4 (LLR-5514.2, § 6 units 11–12), R-E3-5 (LLR-5514.8, the undo texts of § 1), R-E3-6
(LLR-5511.6, LLR-5515.1, § 6 units 2 and 10), R-E3-7 (LLR-5513.3, § 6 unit 10), R-E3-8
(HLR-5511, LLR-5511.3, .4, § 6 units 2–3). Accepted findings applied without a numbered ruling:
the append's gone notice takes its title from the hit (E3-incD2-3, LLR-5515.1), the two HLR rows
re-marked `partial` in `02-test-cases-D2.md` (E3-incD2-9 of the review), the open-board rollback
and the failure texts (E3-incD2-10/.21, LLR-5513.10), `_task_fields`'s third input (E3-incD2-11,
LLR-5513.1), the clock seam (E3-incD2-13, § 1 definitions), the notes' tail (E3-incD2-14,
LLR-5513.1, LLR-5514.1), the project-destination threshold (E3-incD2-15, LLR-5513.9), the example
ids of the rows (E3-incD2-16, `02-test-cases-D2.md`), the `rebuild` flag (E3-incD2-17,
LLR-5513.11), `<N>` (E3-incD2-18, LLR-5513.7), the standalone `<project>` (E3-incD2-19,
LLR-5513.7), the missing-image notice (E3-incD2-20, LLR-5513.12) and the orphan `project_id`
(E3-incD2-22, LLR-5511.1).

The E5 rulings: R-E5-2 (LLR-5513.13, LLR-5514.9, I-D2-1's `appended.sources`, § 6 units 10–12),
R-E5-3 (LLR-5513.14, § 6 unit 10), R-E5-4 (LLR-5513.15, LLR-5513.10, § 6 units 10–12). Accepted
E5 MINORs: E5-D2-3 (the undo's full path, LLR-5514.9), E5-D2-4 (`single_counts.note` now hits
`Reindexado`, TC-5755), E5-D2-5 (the six rows re-marked `partial` in `02-test-cases-D2.md`),
E5-D2-6 (I-D2-2's falsy `task_id`), E5-D2-7 (LLR-5511.7, § 6 unit 2), E5-D2-8 (`suggest.ID_RE`
kept equal to `inbox.ID_RE` on purpose, I-D2-1).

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
9. **The project scores once tasks join the list** — answered by R-E3-8: two corpora, so the
   shipped project numbers (and the shipped suggester tests) hold; HLR-5511, LLR-5511.3.
10. **A task id the app cannot trust (a hostile or stale board)** — answered by R-E3-6: it is never
    a suggestion target and the append refuses it before any lookup or `images/<task id>/` use;
    LLR-5511.6, LLR-5515.1.
11. **The kept record after the upgrade** — answered by R-E3-3: the shipped eight keys are required
    and the batch's optional keys are read leniently, so an old dump still loads and undoes;
    LLR-5514.6.
