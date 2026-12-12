# E3 rulings — batch 2026-12-11-batch-02

The conductor's (Opus 5.5) rulings on the five E3 reviews (`incD*/e3-review.md`, MiniMax-M4).

**Blanket ruling (MINOR and unlisted MAJOR):** a finding not ruled by name below is **accepted as
the reviewer proposed it**. This covers re-marking `full` → `partial`, naming re-baselined shipped
tests, adding a missing failure-path requirement, and fixing an example. The corrector applies it
and lists it in its hand-back. A finding the corrector cannot apply as proposed comes back to the
conductor, and is not invented.

## Cross-increment rulings (they bind every corrector)

- **R-E3-1 — URL detection has two seams, positions and list.**
  - `url_spans(line) -> list[tuple[int, int]]` gives the character spans of the `valid_url` tokens
    in one line. A token over 2,000 characters is not a URL.
  - `note_urls(text)` is built on it: the distinct URLs in order, **with no cap**.
  - The rail counts `len(note_urls(...))` (`↗ 99+ links` above 99).
  - A filing appends at most 50 new URLs to `task.urls`; the rest stay in the text.
  - incD4's underline marks exactly `url_spans`.
  - I-D1-1 is amended. This closes E3-incD1-1, E3-D2-5 and E3-incD4-1.
- **R-E3-2 — highlight offsets are UTF-8 byte offsets at the seam.** Spans are computed in
  characters and converted to the TextArea highlight map's byte offsets in one place,
  `pad_highlights`. Every highlight threshold includes a non-ASCII row (`Arreglar el botón`).
  Closes E3-incD4-2.
- **R-E3-3 — the kept record is read leniently.**
  - `Inbox._entry` keeps the shipped eight keys, which are required, and accepts the optional
    keys this batch adds: `kind` (`"dump"` | `"append"`, default `"dump"`), `appended`
    (`{"block": non-empty str, "urls": [...], "images": [...]}`), `blocked_before` (bool) and
    `urls` (list).
  - A wrong-typed optional key drops the record, as a wrong-typed required one does.
  - Shipped eight-key records still load and undo. Shipped tests that pin the eight-key shape
    (`test_TC_4583` and the like) are re-baselined to "the eight keys, plus the optional ones when
    present".
  - Closes E3-incD1-3, E3-D2-1/2/9 and E3-incD3-5.
- **R-E3-4 — the pre-filing `blocked` state is recorded and restored.** A filing that sets
  `blocked` (incD3) stores `blocked_before`, and undo restores it, for a created task and for an
  append. Closes E3-D2-7 and E3-incD3-4.
- **R-E3-5 — the undo notices are incD2's.**
  - incD2 owns every undo path (dump and append), including R-E1-31's
    `<title> is gone — the note is back in the pad.`
  - incD3 references it.
  - The shipped test that pins the old gone-task wording is re-baselined in incD2.
  - Closes E3-incD3-1.

## incD1

- **E3-incD1-2 → accepted.** `note_task`'s example is fixed. The notes keep their text, except for
  the URL-only lines that leave by R-E1-22. The suggester reads the pad text, not the filed notes,
  so its scores do not move.
- **E3-incD1-4 → accepted.** LLR-4404.3 and LLR-4404.31 are amended, and TC-4531 is re-baselined:
  the URLs now go to `task.urls`. The supersession is named in the requirements.
- **E3-incD1-5 → accepted.** AT-5501 stage 2 asserts the note its own steps build.

## incD2

- **E3-D2 BLOCKER → R-E3-6: task ids are checked.**
  - A task whose id is not a plain `[A-Za-z0-9_-]{1,64}` string is never a suggestion target:
    it is skipped when the task corpus is built, and the append refuses it.
  - The image copy goes through the shipped `image_name`/folder rules, never a raw id path.
- **E3-D2-3 → accepted.** The hit carries the task's title, so the gone-target notice has it.
- **E3-D2-4 → R-E3-7: appending images into an existing folder.** The copy is non-exclusive. A
  name already there gets ` (2)`, ` (3)`… before its extension, and nothing is overwritten.
- **E3-D2-6 → R-E3-8: two corpora.** Tasks are scored against their own corpus (their own idf),
  and projects against the shipped corpus, so the shipped project scores do not move and the
  shipped suggester tests hold. The two hit lists merge by score, with ties as R-E1-7/R-E1-28 say.
- **E3-D2-10 → accepted.** The append mutates the in-memory task only after the board's atomic
  save succeeds, which is the dump's pattern. An `OSError` leaves the task as it was, writes no
  record, and shows the shipped write-failure notice.
- **E3-D2-11 → accepted.** incD2 builds on incD1's tree and uses incD1's `_task_fields` as built
  there. The slice text is corrected.

## incD3

- **E3-incD3-2 → accepted.** The `then →` examples use a note that scores a real hit in Fixture F,
  with the bars the fixture actually gives.
- **E3-incD3-3 → accepted.** The `<Mon D>` and `<N> days` arithmetic is a pure function,
  `wait_since_label(first_seen, today) -> str`, tested at layer 0. `_paint` calls it.

## incD4

- **E3-incD4-3 → R-E3-9: highlight precedence.**
  - A pen span keeps its hue everywhere.
  - On a wait line, the `soon` tone applies only to the cells no pen colours.
  - A URL's underline adds to whatever colour its cells have.
  - A title's bold adds to its cells (R-E1-47).
- **E3-incD4-4 → accepted.** incD2 owns `hit_text` for task hits, which draws `add to:`. incD4
  owns the destination colour, in the same function. Both are named in their slices.
- **E3-incD4-5 → R-E3-10: N is the shipped note count.**
  - The header's N is `note_count` (LLR-4402.8, a note being started counts).
  - A note being started, with no title line yet, counts as loose, so A + W + L = N holds.
- **E3-incD4-7 → accepted.** incD3's AT-5521 and TC-5794 are re-baselined by incD4 for its header.
- **E3-incD4-8 → accepted.** I-D2-1 pins an append record's `title` (the task's) and `project`
  (the project's name, or `no project`).

## incD5

- **E3-incD5-1, E3-incD5-3 (BLOCKER, MAJOR) → R-E3-11: the key line is remembered once.**
  - The dialog keeps its keys' text from mount. The echo is computed fresh on each focus or
    change, and blur restores the remembered keys.
  - The focus handler does not call `super()`: Textual's dispatcher already walks the classes.
- **E3-incD5-2 (BLOCKER) → R-E3-12: no `Select.Changed` trigger.**
  - The echo is recomputed when a date field gains focus and on each change in it. A `Team` or
    `Project` change happens while a select has focus, when no echo shows, so the next focus on a
    date field reads the current selects.
  - LLR-5542.6's trigger is withdrawn, and its threshold becomes "after changing `Team`, focusing
    the date field shows the new calendar's ` · off`".
