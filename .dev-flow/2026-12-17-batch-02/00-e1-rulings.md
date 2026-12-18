# E1 rulings — batch 2026-12-17-batch-02 (conductor, Opus 5.5)

The drafts come from MiniMax-M4, run through Hermes with one disposable snapshot per increment. The
conductor ruled on every question at the end of each draft. **Accepted** means the draft's proposed
answer stands as written. **Changed** means the correction pass must apply the ruling.

## incS1 — the when strip and the week shift (48 requirements)

- **R-E1-1. Accepted Q1–Q9:**
  - a leading `start` word sets the start;
  - the preview grammar and the refusal texts stand as drafted;
  - `w`/`W` move 7 calendar days;
  - clear and direct-set outcomes write directly, with one undo entry;
  - `d`, `w` and `W` are scoped to the six task views;
  - `Delete` has no second key (`d` no longer deletes: approved in PLAN-A);
  - the strip sits between the viewport and the status bar.
- **R-E1-2. Pinned in I-S1-1. One cap and one clean rule for every strip.**
  - `strip.STRIP_MAX_CHARS = 200` characters, shared by the `d` and `a` strips.
  - One `clean_line` rule: control characters removed, and a pasted CR, LF or CRLF read as a space.
  - incS2 uses these, not `INK_MAX_LINE`.

## incS2 — quick add (46 requirements)

- **R-E1-3. Changed Q1. Where the new task lands.**
  - The project is the focused project when `F` is on. Otherwise it is the selected task's project,
    when a task is selected and has one. Otherwise it is the Inbox.
  - The phase is the board's first phase.
  - The echo names both: `new task <title> · in <project> · <phase>`, then ` · due <Mon D>` when a
    due was read. Inbox reads `Inbox`.
  - `⇥` prefills that project in the form.
  - Why: the owner dislikes notes with no project (the capture-pad intake). The variant-A prototype's
    echo showed `in <project> · <phase>`, and the echo makes the choice visible before Enter.
- **R-E1-4. Changed Q3. The trailing date reads the longest trailing date word, of 2 words, then
  1.**
  - Both go through `dates.read_date_word`, so `Llamar al proveedor jan 11` gets a due on Jan 11.
  - A two-word tail that does not read as a date falls back to the last word alone.
  - `examples.json` gains these cases.
- **R-E1-5. Changed Q6.** The outcome is `Added <title> · in <project>`, with ` · due <Mon D>` when a
  due was set. The other texts stand.
- **R-E1-6. Accepted Q2, Q4, Q5, Q7–Q9:**
  - a line that is only a date word is the title;
  - a date word out of range stays in the title;
  - `⇥` prefills the due as ISO, and a cancelled form does not reopen the strip;
  - the strip's add is undoable, while a form add stays not undoable;
  - every test that opens the form with `a` is re-baselined to `a` then `⇥`.
- Q7 follows R-E1-2.

## incS3 — one status line (45 requirements)

- **R-E1-7. Accepted Q1–Q7:**
  - the capture view keeps its notices;
  - the cascade undo stays silent and clears the line;
  - the cascade line reads `… · m change for this move · u undo` (LLR-604.2 amended);
  - only main-screen undoable outcomes move;
  - undo confirmations carry no suffix;
  - the status line keeps a reserved row;
  - AT-5679 runs on the Windows CI.
- **For the owner at the batch end.** The reserved row costs one board row at 194×29 (26 rows
  instead of 27), as PLAN-A's "under the clock" implies. The alternative is to share the clock row:
  no row is lost, and an outcome has about 120 cells at his widths.

## Windows (every increment)

- **R-E1-8.**
  - The key records stand. They are taken from the Textual 8.2.8 Windows driver source, so they are
    not runtime evidence.
  - The Windows CI job and the owner's manual checklist are the evidence: `d`, `w`, `W` and `a`, then
    `⇥`, `esc` and `enter` in the strip, and an IME or CRLF paste into the strip.
