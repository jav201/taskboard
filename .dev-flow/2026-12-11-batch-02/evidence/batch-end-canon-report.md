# Batch-end canon fold — batch 2026-12-11-batch-02

The batch's HLR/LLR ids are folded into `REQUIREMENTS.md`, and the existing rows the batch
changes are rewritten to their new truth. The batch's five increments are folded in the order they
ran (incD1, incD2, incD3, incD4, incD5), each with its HLRs in id order and then its LLRs in id
order, after the rows of `2026-12-11-batch-01`. The new row count matches each increment file's own
`## 7. Counts` section (7+32, 5+35, 6+34, 8+39, 6+24).

## Counts

- Rows added: 196 (39 incD1, 40 incD2, 40 incD3, 47 incD4, 30 incD5)
- Rows amended: 24
- Rows superseded: 4 (LLR-4401.9, LLR-4405.13, LLR-4403.18, LLR-4403.19 — the capture pad's head
  text, its `✓ dumped` line and the two `+ new project` reason lines, whose behaviour the batch
  replaces rather than extends)

The 196 added statements are the increment files' statements verbatim, including the E1/E3/E5
amendments of R-E1-48, R-E3-12 and R-E5-7 (for example LLR-5532.2, "the title and the project name
drawn", and LLR-5542.6 on the focus trigger). Three of them (HLR-5523, LLR-5523.1, LLR-5524.1)
hold a literal `|` in `<N> day|days`; it is escaped as `\|` in the canon table.

## Amended rows

Old and new text are the changed clause with its surrounding words; the whole statement of each row
is in `REQUIREMENTS.md`.

| Id | Old | New | Why |
|---|---|---|---|
| HLR-4403 | The system shall suggest, for each note, the project of any readable board whose TF-IDF document best matches the note, with the matched words as the reason. | … one ranked list of the projects and the open tasks of any readable board … a task scored against its own corpus … | HLR-5511 / LLR-5511.1, LLR-5511.3 — `corpus` now builds a task half beside the project half and the pad ranks the two together |
| LLR-4403.5 | The system shall leave tasks with no project out of every document. | … out of every project's document; such a task is a document of its own, offered as a standalone hit | LLR-5511.1, R-E1-27 — a standalone task (or one whose `project_id` names no project) is now a document and a target |
| LLR-4403.15 | The rail shall show, for each note in pad order, a line with its number and title, a line `→ ` with its chosen option, and a line `why ` with up to 3 reason words joined by ` · `. | … a line with its number and title — carrying `  ↗ <N> links` between the title and the `  ▣ <n>` suffix … — a line `→ ` …, and a line `why ` …; a loose note's entry draws `· loose — stays here` in place of those two lines, and a waiting note's draws its `⧗ waiting on …` line and the dim `then → <destination>` line | LLR-5505.1 (the link count, E3-incD1-13) and LLR-5537.3/LLR-5537.4 (the loose and waiting forms) |
| LLR-4403.25 | If no readable board holds a non-archived project, then every note's top choice shall be `+ new project`. | If no readable board holds a non-archived project or an open task, … | LLR-5511.1 — an open task is a hit, so it can be the top choice on a board with no project |
| HLR-4404 | When `alt+d` is pressed … the system shall turn that note into one task on its chosen option's project, stamped with `created`, and remove the note from the pad. | … — or, when the chosen option is a task, append the note to that task's notes under the dated separator and remove the note from the pad | HLR-5513, LLR-5513.1 — `dump_part` sends a task option to `_append` |
| LLR-4404.3 | … the note's lines other than its title line and its image lines, verbatim … | … other than its title line, its image lines and the URL-only lines all of whose URLs the filing wrote into its links, verbatim … | LLR-5507.1/.3 (E3-incD1-4 names this row), R-E1-22 — `_task_fields` takes the written URLs |
| LLR-4404.17 | … the option's identity (board path, project id, or the new-project sentinel) keyed by the note's text … | … (board path, project id and, for a task, its task id, or the new-project sentinel) … | LLR-5512.3, R-E1-28 — two hits of one project must be chosen one at a time |
| LLR-4404.31 | The system shall leave a dumped task's other fields at the `Task` defaults. | … at the `Task` defaults, except `urls`, which the filing fills with the note's URLs | LLR-5506.1 (E3-incD1-4 names this row) |
| HLR-4405 | When `alt+u` is pressed in the pad, the system shall undo the newest dump that the store keeps. | … shall undo the newest filing the store keeps — a dump or an append | HLR-5514, LLR-5514.1 — `last_dump` reads the store's `dumped`, which now holds both kinds |
| LLR-4405.1 | … shall undo the newest dumped entry that is at most 7 days old. | … the newest entry of the store's `dumped` — a dump or an append — that is at most 7 days old | LLR-5514.1, R-E3-3 — `action_undo` branches on the record's `kind` |
| LLR-4405.10 | … (… its own `created`, every other field at the `Task` default), then … | … its own `created`, the links the record's optional `urls` holds (none when it holds none), `blocked` the record's `blocked_before` state, every other field at the `Task` default … | LLR-5506.3, LLR-5526.1 — `_unchanged` now expects the links and the recorded `blocked` state |
| HLR-4406 | … one row per note from which the checked notes are dumped together. | … from which the checked notes are filed together, each dumped to its project or appended to its chosen task | HLR-5513, R-E1-32 — the review list's `d` shares `dump_part` |
| LLR-4406.2 | … the chosen option drawn as in LLR-4403.16, and on a second line … | … the chosen option — drawn as in LLR-4403.16 for a project and as `add to: <task title> · <project> <cue>` for a task (LLR-5512.1) — and on a second line … | LLR-5512.1 — `review_rows` draws a task option through `hit_text` |
| LLR-4406.3 | The review list shall open each row checked when its chosen option is a project and unchecked when it is `+ new project`. | … checked when its chosen option is a project or a task, and unchecked when it is `+ new project` | LLR-5511.1, R-E1-7 — `ReviewList.on_mount` checks every row whose `chosen` is not None |
| LLR-4406.5 | When `space` is pressed in the review list on a row whose chosen option is a project, … | … on a row whose chosen option is a project or a task, … | LLR-5511.1, R-E1-7 — a task row toggles the same way |
| HLR-4407 | The system shall keep the pad, the dumped entries and the divider-notice flag in the store, … | … the pad, the dumped entries, the divider-notice flag and the waiting notes' first-seen dates in the store, … | LLR-5524.2, LLR-5524.9 — the store gains `wait_seen` |
| LLR-4407.2 | … with `version` (the int 1), `pad` (str), `dumped` (list) and, only once set, `divider_notice` (true), in that key order … | … `version`, `pad`, `dumped`, `divider_notice` (true) only once set and `wait_seen` (an object of `<wait key>` → `YYYY-MM-DD`) only while it holds an entry, in that key order … | LLR-5524.9, R-E1-14 — `inbox.py:843-851` writes `wait_seen` after `divider_notice` |
| LLR-4407.3 | … with `at` (stamp), `text` …, `task` (id), `title` …, `board` …, `project` (id), `new_project` (bool) and `images` …, in that key order. | … `at`, `kind` (`dump` or `append`), `text`, `task`, `title` (the dumped title, or the target task's for an append), `board`, `project` (the id for a dump, the name or `no project` for an append), `new_project`, `images`, then, when the filing holds them, `urls`, `appended` and `blocked_before`, in that key order | R-E3-3, R-E3-4, R-E5-2 — `inbox.DUMPED` now has twelve keys and `_shape` writes the optional ones |
| LLR-4408.9 | The rail shall show `▣ <n>` after the title of a note holding n image lines. | … after the title …, after the `  ↗ <N> links` count when the note holds one | LLR-5505.1 (E3-incD1-13 names this row) — `rail_rows` draws the link count first |
| LLR-4401.10 | … shall show `alt+d dump`, `alt+o other`, `alt+n new project`, … and `esc close` … | … `alt+d dump`, `alt+o other`, `alt+r recent`, `alt+n new project`, … | LLR-5535.2 — `CAPTURE_KEYS` gains `alt+r recent` between `alt+o` and `alt+n` |
| LLR-4401.18 | … (`alt+d`, `alt+o`, `alt+n`, `alt+a`, `alt+i`, `alt+u`, `alt+l`, `esc`, and `tab` of the name field) … | … (`alt+d`, `alt+o`, `alt+r`, `alt+n`, `alt+a`, `alt+i`, `alt+u`, `alt+w`, `alt+l`, `esc`, and `tab` …) … | LLR-5522.1/LLR-5535.1 — `CaptureView.BINDINGS` gains `alt+w` and `alt+r` |
| LLR-4401.16 | If the pad holds no note, then the rail shall read `no notes yet`. | … `no notes yet`, followed by the `recent` block while the store holds a kept filing | R-E1-42, LLR-5531.5 — the block draws over an empty pad |
| HLR-2407 | … whose words go from the right before any key when the row is too narrow; a plain letter typed in a field stays text. … | …; while a date field of the task dialog or the project dialog has focus, that dialog's key line shows the typed-date echo in place of its keys, and the keys come back when the field loses focus (R-E1-48) …; a plain letter typed in a field stays text. … | R-E1-48, LLR-5541.1/LLR-5541.6 — the echo takes the key line while `#f-start`/`#f-due` has focus |
| LLR-2407.1 | … its key_line fitted to the screen's width on mount and resize; the inventory law (tests/test_modal_keys.py) … | … on mount and resize; while `#f-start` or `#f-due` has focus both dialogs write the echo into that line (`#task-keys` and the `.modal-keys` Label, both carrying `date-keys`) and a blur puts the remembered keys back (R-E1-48, R-E3-11) …; the inventory law … | R-E1-48, R-E3-11, LLR-5541.1/LLR-5541.6 — `show_echo`/`hide_echo` on the two key widgets |

## Superseded rows

Their statements are left as they were, with the supersession in the status, as HLR-602 and
LLR-602.2 are kept.

| Id | Old statement | Status now | Why |
|---|---|---|---|
| LLR-4401.9 | The capture view's head row shall read `CAPTURE  <n> notes · suggestions read every board` (`1 note` for one), clipped to the width. | superseded by LLR-5538.1 (2026-12-11-batch-02) | R-E1-46, incD4 §8 — the head reads `CAPTURE  <N> notes · <A> to file · <W> waiting · <L> loose`; `capture_head` (whose own docstring names this supersession) holds no `suggestions read every board`, and no file of `taskboard/` or `tests/` holds that text any more |
| LLR-4405.13 | While the store keeps at least one dumped entry at most 7 days old, the wide rail shall end with `✓ dumped <n>  ·  alt+u undo  ·  kept 7 days`. | superseded by LLR-5531.4 (2026-12-11-batch-02) | R-E1-46 — the `recent` block takes the rail's tail; the undo key stays on the key row |
| LLR-4403.18 | If a note's chosen option is `+ new project` and the note has no hit, then its reason line shall read `no project shares a word`. | superseded by LLR-5537.3 (2026-12-11-batch-02) | R-E1-18/LLR-5538.5 — such a note is loose: no `→` line and no `why` line; LLR-5537.3's NC draws exactly these two strings and turns RED |
| LLR-4403.19 | If a note's chosen option is `+ new project` and the note has hits, then its reason line shall read `weak: <w1> · <w2> (<best hit's project>)`. | superseded by LLR-5537.3 (2026-12-11-batch-02) | same — LLR-5538.5 counts a weak-hit `+ new project` note as loose |

## Status notes

| Id | Status before | Status after |
|---|---|---|
| HLR-4403 | active | active (amended by 2026-12-11-batch-02, HLR-5511/LLR-5511.1) |
| LLR-4403.5 | active | active (amended by 2026-12-11-batch-02, LLR-5511.1) |
| LLR-4403.15 | active | active (amended by 2026-12-11-batch-02, LLR-5505.1/LLR-5537.3) |
| LLR-4403.25 | active | active (amended by 2026-12-11-batch-02, LLR-5511.1) |
| HLR-4404 | active | active (amended by 2026-12-11-batch-02, HLR-5513) |
| LLR-4404.3 | active | active (amended by 2026-12-11-batch-02, LLR-5507.1) |
| LLR-4404.17 | active | active (amended by 2026-12-11-batch-02, LLR-5512.3) |
| LLR-4404.31 | active | active (amended by 2026-12-11-batch-02, LLR-5506.1) |
| HLR-4405 | active | active (amended by 2026-12-11-batch-02, HLR-5514/LLR-5514.1) |
| LLR-4405.1 | active | active (amended by 2026-12-11-batch-02, LLR-5514.1) |
| LLR-4405.10 | active | active (amended by 2026-12-11-batch-02, LLR-5506.3/LLR-5526.1) |
| HLR-4406 | active | active (amended by 2026-12-11-batch-02, HLR-5513/R-E1-32) |
| LLR-4406.2 | active | active (amended by 2026-12-11-batch-02, LLR-5512.1) |
| LLR-4406.3 | active | active (amended by 2026-12-11-batch-02, LLR-5511.1/R-E1-7) |
| LLR-4406.5 | active | active (amended by 2026-12-11-batch-02, LLR-5511.1/R-E1-7) |
| HLR-4407 | active | active (amended by 2026-12-11-batch-02, LLR-5524.9) |
| LLR-4407.2 | active | active (amended by 2026-12-11-batch-02, LLR-5524.9) |
| LLR-4407.3 | active | active (amended by 2026-12-11-batch-02, R-E3-3/R-E3-4) |
| LLR-4408.9 | active | active (amended by 2026-12-11-batch-02, LLR-5505.1) |
| LLR-4401.10 | active | active (amended by 2026-12-11-batch-02, LLR-5535.2) |
| LLR-4401.16 | active | active (amended by 2026-12-11-batch-02, LLR-5531.5) |
| LLR-4401.18 | active | active (amended by 2026-12-11-batch-02, LLR-5522.1/LLR-5535.1) |
| HLR-2407 | active | active (amended by 2026-12-11-batch-02, R-E1-48/LLR-5541.1) |
| LLR-2407.1 | active | active (amended by 2026-12-11-batch-02, R-E1-48/LLR-5541.6) |
| LLR-4401.9 | active | superseded by LLR-5538.1 (2026-12-11-batch-02) |
| LLR-4405.13 | active | superseded by LLR-5531.4 (2026-12-11-batch-02) |
| LLR-4403.18 | active | superseded by LLR-5537.3 (2026-12-11-batch-02) |
| LLR-4403.19 | active | superseded by LLR-5537.3 (2026-12-11-batch-02) |

## Listed but not amended

- **The Linux clipboard readers and writers** (`xclip`, `xsel`, `wl-paste`, `wl-copy`, `pbpaste`,
  `pbcopy`) — no canon row pins them: no row holds `xclip`, `xsel`, `pbpaste`, `pbcopy`,
  `grab_clipboard_text` or `stash_clipboard_text`. HLR-1902 and LLR-1902.1 are the Windows
  `Set-Clipboard` roundtrip test, whose behaviour did not change. LLR-5501.1–.5 and LLR-5502.1–.5
  carry the platform order and the fall-through.
- **`LLR-4403.3/.4/.6/.7/.8/.9/.10/.11/.12/.13/.14/.28`** — checked and left unchanged: the
  shipped `suggest` still ranks the project documents only, with their own idf, so the project
  scores, the idf, the cosine, the halves and the LOW/MID cuts are as they were
  (`suggest.py:259-272`). The task half is new behaviour and lives in LLR-5511.1–.7. LLR-4403.9's
  tie keys are extended, not contradicted, for a task (LLR-5511.3) — a task was not a document.
- **LLR-4403.16** — a project option's drawing is unchanged; a task option's drawing (`add to: …`)
  is LLR-5512.1/LLR-5537.1.
- **LLR-4403.20** (` · <n> board not read`) — holds; R-E1-44 keeps it after the four counts and
  LLR-5538.4 cites it.
- **LLR-4402.8, LLR-4409.1** — NOT superseded, as incD4 §8 says: `note_count` is the header's N
  (R-E3-10) and a pen keeps its hue on a first line (R-E1-47). The pad's new highlights are
  LLR-5536.x.
- **LLR-4404.1, LLR-4404.6–.15, LLR-4404.18–.30, LLR-4405.2–.9, LLR-4405.11–.19, LLR-4406.8–.17,
  LLR-4407.4–.51, LLR-4408.1–.21** — the dump, the undo, the store's writing rules, the image move
  and the review list's keys are as they were; the append's paths are new rows (HLR-5513/HLR-5514
  and their LLRs), and where the shipped row names the shared path (`as `alt+d` dumps one`, `as
  `alt+u` does`) it stays true.
- **LLR-4406.16's `Dumped <k> of <n> checked`** — the wording did not change
  (`app.py:2768`); the notice counts appends too, which HLR-4406's amendment states.
- **HLR-4408 and LLR-4408.10/.11/.16** — the dump's image move is unchanged; the append's
  merge-copy, its ` (2)`/` (3)` names and the copy moved back are LLR-5513.3, LLR-5514.9 and
  R-E5-2.
- **LLR-4401.7/.8** (the 50-cell rail and the narrow rail's 7 rows) — no re-layout (R-E1-1); the
  `recent` block draws only in the wide layout (HLR-5531).
- **HLR-001, LLR-001.3, HLR-001's note rows** — the echo adds no widget id and no row (R-E1-48
  bullet 2): the key widgets keep their place, style and height. No canon row pins a date field's
  placeholder, so LLR-5545.3's `start`/`due` is carried by the new row alone.
- **The calendar and Setup rows of `2026-12-11-batch-01`** (HLR-5401–5409, LLR-5401.x–5409.x) — the
  echo reads the same `board_calendar`/`project_calendar`/`_country_calendar` seats and writes
  nothing; untouched.
- **The suggestion cache and rebuild rows** (LLR-4403.21, .23, .24, .29) — the append joins the
  rebuild path through the same `_rebuild_docs`; no statement changed.

## Ambiguous / judgment calls

1. **LLR-4403.18 and LLR-4403.19 are superseded, not amended.** Their reason line no longer exists
   for a `+ new project` note: LLR-5537.3 draws `· loose — stays here` "in place of its destination
   and `why` lines" and its negative control draws `→ + new project` and `no project shares a word`
   as the failure. A statement about a line the product never draws cannot be amended into truth
   without becoming LLR-5537.3, so the supersession is named instead.
2. **HLR-4403–HLR-4407 are amended, not superseded.** Each still holds for the case it was written
   for — a project hit is still suggested, a project option still becomes a new task, a dump is
   still undone — and the batch adds the task/append/`wait_seen` case beside it.
3. **LLR-4405.1's "dumped entry" is read as "an entry of the store's `dumped`".** The list now holds
   appends too (R-E3-3's `kind`), and `last_dump` returns the newest record of either kind; the
   amendment says so rather than leaving the word to carry two readings.
4. **LLR-4409.2 is left alone.** "every colour span … byte for byte in the dumped task's notes" is
   already not literally true of a span on the title line (the title is not in the notes), and the
   URL-only lines that now leave (LLR-5507.1) are the same class of inexactness. Amending it would
   need a ruling the batch does not have; it is recorded here instead.
5. **LLR-4401.10 was already short of the code's row.** `CAPTURE_KEYS` held `ctrl+v paste` and
   `ctrl+c copy` before this batch, which the canon row never listed. The amendment adds only
   `alt+r recent`; re-baselining the row to the ten entries is left alone because LLR-5522.5 pins
   "the shipped nine entries" as the row before `alt+r`.
6. **LLR-4401.16 is amended for the empty pad and the `recent` block.** R-E1-42 draws the block over
   an empty pad, so the rail no longer *only* reads `no notes yet`; the amendment keeps the string
   and adds the block's condition.
7. **A colour span on a URL-only line, and the `✓ dumped` line's `alt+u undo` word**: the undo key
   stays on the key row (LLR-4401.10), so nothing else of LLR-4405.13 survives.
8. **The E5 amendments are folded as the increment files hold them now**: LLR-5532.2 with R-E5-7's
   "the title and the project name drawn", LLR-5542.6 on the focus trigger (R-E3-12). incD5 §9's
   prose still says "the select's change rewrites the line at once"; that sentence is stale against
   R-E3-12 and the LLR in its own §4 is the truth — no canon row carries the stale claim.
9. **R-E1-48's deviation from mock A is still the owner's** (incD5 §9 item 1). The canon states the
   surface the batch built (the echo on the dialog's key line, in both dialogs); if the owner
   rejects the deviation, HLR-2407, LLR-2407.1 and LLR-5541.1–LLR-5545.3 are the rows to revisit.

## Fold check

`trace_check` is not in this snapshot, so the fold was checked structurally:

```
canon lines: 1212 -> 1408
HLR/LLR rows: 1184 -> 1380
rows added: 196 (ids 196, all new to the canon; no duplicate id)
rows amended: 24; rows superseded: 4; every changed status names 2026-12-11-batch-02: True
pre-existing rows whose line changed and are not in the list above: 0
added statements equal the increment files' statements verbatim: True
rows not ending in ` |`: 0; rows whose column split is not 4: 0
rows holding a control character: 0; file ends with one newline: True
```

## Added by the conductor after the draft

- LLR-5505.5 (R-BE-5, the batch-end corrective pass): a long title keeps its link and image counts whole. Added to `incD1/01-requirements.md` and here; TC-5734.
