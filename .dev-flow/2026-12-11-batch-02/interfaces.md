# Shared interfaces — batch 2026-12-11-batch-02

Pinned by the conductor before E3, from the five prototype graphs. The increments build in order
D1 → D5, each on the previous tree. An increment proposes a change here and never changes an
interface alone. **One detector per idea:** every increment that needs to know whether a note has
URLs or waits calls these, never a copy.

## I-D1-1 — `url_spans(line)` and `note_urls(text)` (`taskboard/inbox.py`, incD1; amended by R-E3-1)
- `url_spans(line) -> list[tuple[int, int]]` gives the character spans of a line's `valid_url`
  tokens. A token over 2,000 characters is not one.
- `note_urls(text) -> list[str]` gives the distinct URLs in order of appearance, built on
  `url_spans`, with **no cap**.
- The filing appends at most 50 new URLs (R-E1-6).
- Users:
  - incD1: the rail's `↗ N links` (`99+` above 99) and the filing;
  - incD2: the append;
  - incD4: the underline, which marks exactly `url_spans`.

## I-D1-2 — the clipboard readers and writers (`taskboard/models.py`, incD1)
- `grab_clipboard_text()` and `stash_clipboard_text(text)` keep their signatures.
- The order per platform is R-E1-3/R-E1-4. `_text_readers()` and `_text_writers()` give the argv
  order and are private to `models.py`.

## I-D2-1 — the append and its record (`taskboard/inbox.py`, incD2)
- `append_note(target, task_id, note, folder) -> AppendOutcome`.
- `append_entry_for(outcome, note, board_path, now) -> dict`.
- `undo_append(entry, live, folder) -> UndoOutcome`.
- A kept record is the shipped eight keys plus, read leniently (R-E3-3), the optional keys:
  - `kind`: `"dump"` | `"append"`, default `"dump"`;
  - `appended`: `{"block": non-empty str, "urls": [...], "images": [...], "sources": [...]}`
    (R-E5-2: `images` the destination names under `images/<task id>/`, `sources` the pad names
    they came from, paired by position; a record without `sources` is an older append and reads
    each source as its image name);
  - `blocked_before`: bool (R-E3-4);
  - `urls`: a list.
- An append record's `title` is the task's, and its `project` is the project's name or
  `no project`.
- Tasks are scored in their own corpus (R-E3-8). A task id outside `[A-Za-z0-9_-]{1,64}` is never
  a target (R-E3-6). The pattern is written twice on purpose: `inbox.ID_RE` owns the record's rule
  and `suggest.ID_RE` repeats its text because `suggest` imports no taskboard module (E5-D2-8);
  the two texts are kept equal, and the pad offers no task the append would refuse.
- Users:
  - incD3, a waiting note filed by append sets `blocked` on the existing task, and the record
    stores that (R-E1-34);
  - incD4, the recent block reads both kinds.

## I-D2-2 — the option identity (`taskboard/app.py`, incD2)
- `CaptureView._key(opt)` gives one key per option.
- A task option is the hit with `task_id` set; a project option's `task_id` is falsy (`""`), as
  `suggest.Doc` writes it (E5-D2-6; `_key` tests truthiness).
- Users: incD3 (the `then →` line), incD4 (the counts by chosen destination, R-E1-43).

## I-D3-1 — the wait reading (`taskboard/inbox.py`, incD3; amended by E5-D3-6)
- `wait_target(line) -> str | None` gives what a wait line waits on, or `None`. Leading spaces are
  ignored, and `wait` is followed by a space or a colon, case ignored (R-E1-11, R-E1-35).
- `wait_of(text) -> tuple[str, str] | None` gives the note's first wait line and its who. The line
  it returns is the **cleaned** one — with its control characters removed and its leading spaces
  stripped, as the pad holds a line (`models.strip_controls`) — and it is the line the `<wait key>`
  and the rail both carry. `<who>` is the first `@handle` of the rest, else the rest itself
  (R-E1-11).
- `wait_key(text) -> str | None` is the one builder of `<wait key>`: the note's title line, a
  newline, then `wait_of`'s cleaned line, or `None` when the note does not wait. `CaptureView._paint`
  looks the store entry up with it and `Inbox.write_pad` records an entry with it (E3-incD3-6); two
  notes with the same title line and wait line share one key (E3-incD3-10, accepted).
- `wait_since_label(first_seen, today) -> str` is the pure `since <Mon D> (<N> day|days)` label:
  `<Mon D>` from `views.GRID_MONTHS`, `<N>` the whole days, a `first_seen` after `today` read as
  `today` (R-E1-38, E3-incD3-3, E3-incD3-8). `_paint` calls it and hands the label to the rail.
- Users:
  - incD3: the rail, `alt+w` and the blocked filing;
  - incD4: the header's `waiting` count and the amber line, which highlights exactly the lines
    `wait_target` reads.

## I-D3-2 — the first-seen store (incD3; amended by E5-D3-8)
- The inbox store keeps a `"wait_seen"` object: key (title line + `\n` + wait line) → ISO date.
- The reader takes at most 1,000 entries; more reads as none (LLR-5524.8). Read leniently (R-E1-14).
- The cap is the reader's only: `Inbox.write_pad` records one entry per waiting note and bounds
  neither the count nor the stored key, so a pad of over 1,000 waiting notes writes a map the next
  load reads as empty and a waiting note's text is stored twice (E5-D3-8). Backlog: cap the writer
  at `WAIT_SEEN_MAX` and bound the key (a hash, or the wait line cut to the rail's width).

## I-D4-1 — `head_counts(rail_notes) -> (notes, to_file, waiting, loose)` (`taskboard/app.py`, incD4)
- A + W + L = N, by the chosen destination (R-E1-43).
- The unreadable-board suffix follows the four counts (R-E1-44).

## incD5
incD5 is independent: `taskboard/modals.py` only. Its echo calendar follows the dialog's current
selects (R-E1-49), through `task_calendar`/`project_calendar` and `_country_calendar` of the
calendar batch.
