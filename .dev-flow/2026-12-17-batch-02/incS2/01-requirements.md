# Requirements — taskboard — incS2, quick add on `a` (US-5652) (batch 2026-12-17-batch-02)

Commission: `.dev-flow/2026-12-17-batch-02/COMMISSION.md` (incS2). Shared interfaces:
`.dev-flow/2026-12-17-batch-02/interfaces.md` (I-S1-1, I-S3-1). Sources: PLAN-A §2 A6,
VERDICT P3/D6, `prototypes/ux_revamp/variant_a.py` (`read_add`, `echo_add`, `act_add`),
`app.action_add_task` (`app.py:5342`), `modals.TaskModal` (`modals.py:932`),
`dates.read_date_word` (`dates.py:55`).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5652, HLR-5661..5669, LLR-5661.n..5669.n, AT-5661..5669, TC-6141..6176.
> - Base: `a5fb5e6` for the slice line numbers; incS2 builds on incS1 (R-E3-3), so the
>   key-bar snapshots are computed on the post-incS1 KEYMAP.
> - Every computed date, day label, echo, outcome, prefill, size cut and key hint is read from
>   `incS2/examples/examples.json`, produced by `examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the snapshot root; the script forces
>   a throwaway HOME before importing the shipped `dates.read_date_word`, `views.GRID_MONTHS`,
>   `models.strip_controls`, `models.DEFAULT_PHASES`/`models.Task`, and `keymap.key_line`). None
>   is typed by hand. TODAY for every threshold is Friday `examples.json` `today`.

## 1. Scope

**In:**
- `a` on the main screen opens the add strip (I-S1-1's one-line docked input, kind `add`), with
  the placeholder and key hint in the Definitions; the setup view keeps its own `a`
  (`action_setup_add`), and the shipped seat law keeps `a` from opening the strip behind a
  modal, the home, the capture view or the Added list.
- The line's reading: the title, and an optional TRAILING date word as the due — the longest
  trailing date word, of two words then one, only when it reads as a date through
  `dates.read_date_word` and only when there is a title before it; a two-word tail that does not
  read falls back to the last word alone; no size/duration word.
- The live echo before Enter, computed without touching the board (I-S1-1's `echo_add`), naming
  the title, the landing project and phase, and the due it read (R-E1-3), painted as
  markup-inert `Text` on one row cut to the strip width, and the exact texts it shows.
- Enter: one created task (the landing project per R-E1-3, the board's first phase, due from the
  trailing date word, `created` stamped through `Board.add_task`), one undo entry that `u`
  reverses (skipping a stale entry whose task left the board), the new task selected, the
  outcome message through incS1's one `_outcome` seat, and the strip
  closed. An empty title refuses in place; `esc` closes unchanged.
- `⇥` (`tab`) opens `TaskModal` as a New task editor prefilled with the parsed title, the due
  date read and the landing project, keeping every shipped field default, widget id and key
  binding; cancelling it creates nothing; saving it uses the shipped modal add path (no undo
  entry).
- Hostile typed/pasted input: control characters, pasted line breaks (CR, LF, CRLF — read as a
  space, R-E1-2), an over-long line or paste, a trailing date word out of the reader's 20-year
  bound, and printable Unicode/IME characters; the cleaning lives in incS1's strip input
  (`WhenStripInput`) and covers typed text, bracketed paste (`events.Paste`) and `ctrl+v`
  (R-E3-2).
- Windows-first key delivery: `a`, `⇥` (`tab`), `esc` and `enter` reach the strip on Windows
  Terminal as Textual key events (evidence and fallbacks in §6), without the shipped priority
  `tab` layout toggle or the view's `focus_exit` stealing them.
- The canon rows amended and the tests re-baselined (§Amended…, §Tests…).

**Not in:**
- The strip's base mechanics (I-S1-1, incS1): the docked input widget (`WhenStrip`) and its
  input subclass (`WhenStripInput`), its docking above the status line/key bar, one strip at a
  time, the Esc/Enter seat, the `Echo(text, ok, plan)` contract, the date refusal seat, the
  input's typed/paste cleaning (`clean_line`, `STRIP_MAX_CHARS` on typed text, `events.Paste`
  and `ctrl+v`; incS2 relies on it and adds no second widget or paste override, R-E3-2), and
  `d`/`w`/`W`/`models.apply_plan`. incS2 supplies the `add` kind, its rules, callbacks, form
  fall-through and undo.
- The status line and the ` · u undo` suffix (incS3, I-S3-1). incS2 calls incS1's one outcome
  seat `_outcome(text, undo=...)` only, with the outcome text without ` · u undo` (markup off
  inside `_outcome`; `undo=True` adds the suffix, `undo=False` does not). Until incS3 lands,
  `_outcome` calls `notify(..., markup=False)`; incS3 replaces its body with `say_outcome`.
- A `@project` word in the add strip: the line is title + trailing date word only; an `@…` word
  stays part of the title (the prototype's `@portal` parsing is not adopted; the landing project
  comes from the focused project, the selected task's project, or the Inbox per R-E1-3 — see
  Definitions).
- A size/duration word, a trailing date word longer than two words, or `none`/`no date` (the
  trailing-date rule is bounded to the longest of two words then one; see Definitions).
- The TaskModal edit path (`e`), the TaskModal add path's fields/defaults/key bindings/widget
  ids, the project form, the keymap rows (`a` keeps its row; no new KEYMAP entry), the setup
  actions, the capture view and presentation `a` meanings, and the mouse.
- OS clipboard reads or writes; paste arrives only through Textual's Input events (bracketed
  paste or `ctrl+v`), and tests never touch the clipboard.
- Changes to `taskboard/ribbon.py` (incS3's status line, I-S3-1; present in this
  integrated worktree), `taskboard/models.py`, `taskboard/keymap.py`,
  `taskboard/views.py` or `taskboard/inbox.py` (outside incS2's three-file cap).

**Definitions.**
- *The add strip*: the one-line docked input of kind `add` run by incS1's `WhenStrip` /
  `WhenStripInput` in `strip.py` (I-S1-1), placed at the bottom of the main screen above the
  status line/key bar, never a modal and never a second strip widget; one strip at a time;
  `esc` closes it unchanged; Enter commits.
- *The line* / `<clean_line>`: the strip's text reduced by this one shared rule (R-E1-2): read a
  pasted CR, LF or CRLF as a space, apply the shipped `models.strip_controls` (C0/C1 and DEL
  removed; tab and newline kept by that rule), collapse every whitespace run to one space and
  strip outer whitespace, then cut to the first `STRIP_MAX_CHARS` (`= 200`, `examples.json`
  `strip_max_chars`, the one shared constant in `strip.py`). A tab inside the line is whitespace
  (one space after the collapse); no line break survives the rule. The cleaning lives in
  incS1's `WhenStripInput` and covers typed text, bracketed paste (`events.Paste`) and `ctrl+v`;
  incS2 relies on that input and adds no paste override of its own (R-E3-2).
- *Words*: `<clean_line>.split()`; *the title* is the words before the trailing date word(s) (or
  all of them); a word is non-empty by construction.
- *Trailing date word*: the longest trailing date word, of two words then one, tried only when at
  least one word remains before it as the title; each candidate (`" ".join(tail)`) is a date word
  only when `dates.read_date_word(candidate, TODAY)` returns a date. A two-word tail that does
  not read falls back to the last word alone. A `dates.DateWordError` means "not a date word";
  there is no second parser and no size/duration concept. `read_date_word`'s 20-year bound
  (`dates.LIMIT_DAYS`) applies.
- *TODAY*: the app's date at runtime; every threshold here uses Friday `examples.json` `today`.
- *`<Mon D>`*: the three-letter month name from the app's locale-free table, `views.GRID_MONTHS`,
  and the day without a leading zero — `views.GRID_MONTHS[m - 1] + " " + str(d.day)`, never
  `strftime("%b")`; values in `examples.json` `date_label`.
- *New-task defaults*: the values the shipped `TaskModal` composes for a new task, read from
  `examples.json` `task_defaults` and `landing`: the project is the landing project (the focused
  project when `F` is on; otherwise the selected task's project when a task is selected and has
  one; otherwise the Inbox, `project_id` `None`), `phase` the board's first phase
  (`models.DEFAULT_PHASES[0]`, the Select's default), `priority` `normal`, no `start_date`,
  empty `notes`/`urls`/`images`, flags `archived`/`pinned`/`blocked`/`milestone` off,
  `show_in_present` on; `created` is stamped by `Board.add_task` (LLR-4301.5).
- *The add plan*: the `plan` field of I-S1-1's `Echo(text, ok, plan)` for kind `add`, computed
  without touching the board: `AddPlan(title, due_date, project_id, phase)` with `due_date` the
  due's ISO `YYYY-MM-DD` string or `None`, `project_id` the landing project's id (`None` for
  Inbox) and `phase` `board.phases[0]`.
- *Echo texts (exact)*, the `Echo.text` for the add strip (`<project>` is the project's name or
  `Inbox`; `<phase>` is `board.phases[0]`), painted as markup-inert `Text` (never markup) on one
  row cut to the strip's content width with `…` as its last cell (`examples.json` `echo_cut` at
  196/194/118/80):
  - non-empty line, no due: `new task <title> · in <project> · <phase>` (`ok` true) —
    `examples.json` `cases`;
  - non-empty line, due: `new task <title> · in <project> · <phase> · due <Mon D>` (`ok` true) —
    `examples.json` `cases`;
  - empty / whitespace-only / controls-only line: `examples.json` `empty_echo` (`ok` false);
  - after Enter on an empty title, in place: `examples.json` `empty_refusal` (`ok` false),
    shown by the strip's refusal path and cleared on the next change or close.
- *Outcome text (exact)*, the text handed to incS1's one `_outcome` seat on Enter: `Added <title>
  · in <project>` with no due, `Added <title> · in <project> · due <Mon D>` with a due
  (`examples.json` `cases[...].outcome`), without ` · u undo` in the passed text (markup off
  inside `_outcome`; `undo=True` adds ` · u undo`); the ` · u undo` suffix and its status-line
  painting are incS3's (I-S3-1), which replaces `_outcome`'s body with `say_outcome`.
- *Undo text (exact)*, the one outcome text after `u` removes a strip-added task:
  `Undone — <title> left the board.` handed to `_outcome(..., undo=False)` (markup off, title
  `Undo`, as the shipped undo notices use); a stale entry whose task is no longer on the board
  is skipped with no write and no notice.
- *The placeholder*: `examples.json` `placeholder` (a sample title plus a date word).
- *The add key hint*: `keymap.key_line([("↵", "add"), ("⇥", "form"), ("esc", "close")]).plain`
  — `examples.json` `key_hint`.
- *The prefill*: `TaskModal` opened for a NEW task with `#f-title` holding `<title>`, `#f-due`
  holding the due's ISO `YYYY-MM-DD` spelling, or empty when there is no due, and `#f-project`
  holding the landing project (`(none · Inbox)` when it is the Inbox) (`examples.json` `prefill`
  / `landing`); it stays the New task editor (`New task` title, `task=None`), not an edit of any
  task, with every other field at the new-task defaults.
- *`tab` / `⇥` and `esc`*: Textual key names `tab` and `escape` (on Windows Terminal delivered
  from U+0009 and U+001B; §6); `enter` is U+000D.

## 2. Source user story

- **US-5652.** As the owner, I add a task from a one-line strip (`a`, then the title and an
  optional trailing date word). `⇥` opens the full form with what I typed, so a quick task takes
  one line.

## 3. High-level requirements

### HLR-5661 — `a` opens the add strip; setup keeps its own `a`
- **Traceability:** US-5652 · PLAN-A §2 A6 · I-S1-1 · canon HLR-5404/LLR-5404.1.
- **Statement:** The system shall open the add strip on `a` from the main screen when no other
  screen holds the seat, keep the setup view's own `a`, and show the add strip's placeholder and
  key hint.
- **Validation:** `test` — the key through the pilot and the seat/gating checks.
- **Numeric pass threshold:** all LLR-5661.n thresholds.
- **Acceptance test(s):** AT-5661.
- **Negative control:** let `action_add_task` push `TaskModal` directly on `a`: no strip opens →
  TC-6141 RED.

### HLR-5662 — the line is a title plus an optional trailing date word
- **Traceability:** US-5652 · PLAN-A §2 A6 · VERDICT P3/D6 · `dates.read_date_word` · R-D6
  (`dates.py`) · R-E1-4.
- **Statement:** The system shall read the line as its title plus an optional trailing date word
  as the due — the longest trailing date word, of two words then one, only when at least one
  word remains before it as the title and only when it reads as a date through the one date-word
  reader — while reading no size/duration word and no date word before the line's end.
- **Validation:** `test` — the pure add-strip reader/echo at layer 0; the echo through the pilot.
- **Numeric pass threshold:** all LLR-5662.n thresholds.
- **Acceptance test(s):** AT-5662.
- **Negative control:** read any word of the line through a second date parser: `Call fri the
  printer` gets a due → TC-6148 RED.

### HLR-5663 — the echo before Enter shows the title and the due it read
- **Traceability:** US-5652 · I-S1-1 · PLAN-A §2 A6 · VERDICT P3 · R-E1-3.
- **Statement:** The system shall show, under the add strip's typed text and before Enter, the
  exact echo of the title, the landing project and phase and the due it read (or its prompt when
  the line has no title), painted as markup-inert `Text` on one row cut to the strip width,
  recomputed on every change without touching the board.
- **Validation:** `test` — `echo_add` at layer 0 and the echoed text through the pilot.
- **Numeric pass threshold:** all LLR-5663.n thresholds.
- **Acceptance test(s):** AT-5663.
- **Negative control:** echo the empty line as `new task ` with `ok` true → TC-6151 RED.

### HLR-5664 — Enter creates the task
- **Traceability:** US-5652 · VERDICT D6 · I-S3-1 · I-S1-1 · canon HLR-4301/LLR-4301.5 · R-E1-3,
  R-E1-5.
- **Statement:** The system shall create one task on Enter from a line with a title — with the
  title, the due read, the landing project, the board's first phase and the shipped new-task
  defaults, `created` stamped, one undo entry, the new task selected after, its outcome message,
  and the strip closed.
- **Validation:** `test` — the strip commit through the pilot; the board file on disk; the undo
  stack.
- **Numeric pass threshold:** all LLR-5664.n thresholds.
- **Acceptance test(s):** AT-5664.
- **Negative control:** land the task in the Inbox ignoring the focused project or the selected
  task's project, or copy the kanban column's phase → the task's project or phase differs →
  TC-6154 RED.

### HLR-5665 — an empty title refuses in place; `esc` closes unchanged
- **Traceability:** US-5652 · I-S1-1 · VERDICT D6.
- **Statement:** The system shall refuse an empty title in place on Enter (creating nothing,
  keeping the strip open and showing the refusal in place) and close the add strip on `esc`
  without creating a task or changing the board.
- **Validation:** `test` — real keys through the pilot; the board bytes before/after.
- **Numeric pass threshold:** all LLR-5665.n thresholds.
- **Acceptance test(s):** AT-5665.
- **Negative control:** treat an empty Enter as TaskModal's `Untitled` save: a task titled
  `Untitled` is added → TC-6157 RED.

### HLR-5666 — `⇥` opens `TaskModal` prefilled with what was typed
- **Traceability:** US-5652 · PLAN-A §2 A6 · `modals.TaskModal` (`modals.py:956`) ·
  canon HLR-001/LLR-001.3, HLR-2407/LLR-2407.1, LLR-2503.2, LLR-2706.3 · R-E1-3.
- **Statement:** The system shall close the add strip and open the shipped New task
  `TaskModal` on `⇥`, prefilled with the title, the due the line read and the landing project,
  keeping every other new-task default, widget id and key binding; cancelling it creates nothing,
  and saving it creates the task through the shipped modal add path with no undo entry.
- **Validation:** `test` — the prefilled widgets and key line through the pilot; the saved task
  on disk; the undo stack.
- **Numeric pass threshold:** all LLR-5666.n thresholds.
- **Acceptance test(s):** AT-5666.
- **Negative control:** open `TaskModal` ignoring the prefill: `#f-title` and `#f-due` are
  empty, or `#f-project` misses the landing project → TC-6159 RED.

### HLR-5667 — the strip add is one undo step; the modal add stays outside undo
- **Traceability:** US-5652 · VERDICT D6 · canon HLR-1103/LLR-1103.1 · `test_undo_covers_archive_
  and_delete_but_not_modal_add` (`tests/test_app.py:3922`, AMD-05).
- **Statement:** The system shall make each add-strip commit exactly one undo entry that `u`
  reverses by removing the task it created, while leaving the `TaskModal` add path's save with
  no undo entry.
- **Validation:** `test` — `u` through the pilot; two adds and the board file; the modal add
  path's `u`.
- **Numeric pass threshold:** all LLR-5667.n thresholds.
- **Acceptance test(s):** AT-5667.
- **Negative control:** push no undo entry on Enter: `u` says `Nothing to undo.` and the task
  stays → TC-6164 RED.

### HLR-5668 — hostile typed and pasted input is read safely
- **Traceability:** US-5652 · COMMISSION Rules (Hostile input; Windows first) ·
  `models.strip_controls`, `dates.read_date_word` · R-E1-2.
- **Statement:** The system shall read hostile typed or pasted text safely by removing control
  characters, reading a pasted CR, LF or CRLF as a space, capping the length, treating an
  out-of-range trailing date word as no due in the title, and keeping printable Unicode/IME
  text literally.
- **Validation:** `test` — `clean_line`/`echo_add` at layer 0 and pasted events through the
  pilot; the board file after commit.
- **Numeric pass threshold:** all LLR-5668.n thresholds.
- **Acceptance test(s):** AT-5668.
- **Negative control:** keep a pasted BEL in the title: the saved title holds `\x07` → TC-6167
  RED.

### HLR-5669 — the add strip's keys reach it and do not act on the board
- **Traceability:** US-5652 · COMMISSION Rules (Windows first) · I-S1-1 ·
  `keymap.KEYMAP` (`keymap.py:78,142`), `app.check_action` (`app.py:2894`).
- **Statement:** The system shall deliver `a`, `⇥` (`tab`), `esc`, `enter`, printable
  characters and pasted text to the add strip on Windows Terminal and Linux while keeping the
  keymap row for `a` unchanged and not letting `tab` change the view's layout or `esc` clear the
  view's search/focus while the strip is open.
- **Validation:** `test` — the keys through the pilot; the Windows-delivered key tokens parsed
  by Textual; the keymap guard.
- **Numeric pass threshold:** all LLR-5669.n thresholds.
- **Acceptance test(s):** AT-5669.
- **Negative control:** let the app's priority `tab` binding run while the strip is open: the
  kanban layout toggles and no `TaskModal` opens → TC-6173 RED.

## 4. Low-level requirements

### 4.1 Opening the add strip and its place (HLR-5661)

- **LLR-5661.1 — Event.** When `a` is pressed on the main screen (no modal, home, capture view
  or Added list on the screen stack) and the setup view is not shown, the system shall open the
  add strip focused with an empty line, show the placeholder (`examples.json` `placeholder`),
  paint the initial empty echo (`examples.json` `empty_echo`) in place, push no screen, and keep
  one strip at a time.
  - Threshold: at 118×30 with no screen over the main screen, `a` → the docked add strip of
    incS1's `WhenStrip` is mounted above the status line/key bar, its input has focus and value
    `""`, placeholder is `examples.json` `placeholder`, the echo line's plain text is
    `examples.json` `empty_echo`, `len(app.screen_stack) == 1`; a second `a` typed into the
    focused strip inserts `a` and does not open another strip or push a screen; 2/2.
  - *NC:* push `TaskModal` on `a` → no strip is mounted: RED. (TC-6141)
- **LLR-5661.2 — State.** While the setup view is shown, the system shall keep `a` as the
  setup's own add action (`action_setup_add`), opening its shipped prompt for the selected row
  with no add strip.
  - Threshold: in setup on the proyectos section row 0, `a` → `TextPrompt` opens and no strip
    is mounted; on the roster section row 0, `a` → `TextPrompt`; in the calendar section on the
    `own days off` group, `a` → the date `TextPrompt`; 3/3.
  - *NC:* route setup's `a` to the board's add strip → the prompt never opens: RED. (TC-6142)
- **LLR-5661.3 — State.** While a modal, the boards home, the capture view or the Added list is
  on the screen stack, the system shall not open the add strip for `a` (the shipped seat law
  holds).
  - Threshold: `check_action("add_task", ())` with `AddedList` on the stack is False; with
    `CaptureView` on the stack is False; pressing `a` with `TaskModal` on the stack changes
    nothing and mounts no strip; pressing `a` with `ConfirmModal` on the stack changes nothing
    and mounts no strip; on the bare main screen `check_action("add_task", ())` is True; 4/4.
  - *NC:* drop `add_task` from the seat gating → the strip opens behind the Added list: RED.
    (TC-6143)
- **LLR-5661.4 — State.** While the add strip is open, the system shall show its key hint
  (`examples.json` `key_hint`), built by `keymap.key_line` from the add strip's keys, and no
  other key hint for the strip.
  - Threshold: at 118×30 the add strip's hint row's plain text equals `examples.json`
    `key_hint`; at 80×24 its plain text equals `examples.json` `key_hint_80`
    (`keymap.key_line(pairs, 78).plain` at the 78-cell content width `examples.json`
    `key_hint_width_80`) with every key glyph of `↵`, `⇥` and `esc` present; 2/2.
  - *NC:* drop the `⇥ form` pair from the hint → the hint misses `⇥ form` and differs from
    `examples.json` `key_hint` and `key_hint_80`: RED. (TC-6144)

### 4.2 Reading the line (HLR-5662)

- **LLR-5662.1 — Event.** When `<clean_line>` has at least one word before its trailing date
  word and the longest trailing date word — of two words, then one word — reads as a date word
  through the shipped date-word reader for TODAY, the system shall take that longer word's date
  as the due and the words before it as the title; a two-word tail that does not read falls back
  to the last word alone.
  - Threshold: at TODAY, the lines `Call the printer fri`, `Call the printer tomorrow`,
    `Call the printer +3d`, `Call the printer eom`, `Call the printer 2027-01-05` give the
    title/due of `examples.json` `cases[...]` (every due equal to `trailing_word[...]["due"]`);
    5/5; the forms `mon` and `+2w` equally (`trailing_word`); `Llamar al proveedor jan 11`,
    `Llamar al proveedor 11 jan` and `Call the printer jan 11` give the title/due of
    `cases[...]` / `multiword_date[...]` (due equal to `trailing_phrase[...]["due"]`);
    `Call the printer at fri` falls back to the last word and gives `two_word_fallback[...]`
    (title and due per that entry); 3/3; no other spelling is a due.
  - *NC:* skip the trailing-date read, leaving the date word in the title, or read only the last
    word so `Llamar al proveedor jan 11` gets no due → title/due differ: RED. (TC-6145)
- **LLR-5662.2 — Event.** When `<clean_line>`'s last word is not a date word (after a failing
  two-word tail falls back to it), the system shall keep the whole line as the title and store no
  due; a trailing number or bare size-like word is not a size or a duration.
  - Threshold: `Call the printer ASAP`, `Call the printer 5`, `Call the printer 3d` each read
    as `examples.json` `cases[...]`: title is the whole line, due `null`; 3/3 (`size_words`).
  - *NC:* read a trailing number (`5`) as a duration or drop it from the title → the title is
    not the whole line: RED. (TC-6146)
- **LLR-5662.3 — State.** While the line has no word before its date-word tail (a single word
  that reads as a date word, or a two-word date phrase), the system shall take the whole line as
  the title and store no due.
  - Threshold: `fri`, `2026-12-18`, `+3d` and `jan 11` each give `examples.json` `date_only[...]`:
    title = the line, due `null`, `ok` true, echo = `date_only[...].echo`; 4/4.
  - *NC:* read the single word as a due with an empty title (then refuse or create an empty
    title) → `fri` is not the title: RED. (TC-6147)
- **LLR-5662.4 — Event.** When a date word appears anywhere in `<clean_line>` other than its
  trailing one or two words, the system shall ignore it as a date and keep it in the title.
  - Threshold: `fri call the printer` and `Call fri the printer` both give `examples.json`
    `not_trailing[...]`: due `null`, title the whole line; 2/2.
  - *NC:* parse any word of the line as a date word → `Call fri the printer` gets a due: RED.
    (TC-6148)

### 4.3 The echo before Enter (HLR-5663)

- **LLR-5663.1 — State.** While the add strip holds a non-empty line with a title and no due,
  the system shall show exactly `new task <title> · in <project> · <phase>` as its echo (`ok`
  true), `<project>` the landing project's name (or `Inbox`) and `<phase>` the board's first
  phase.
  - Threshold: `Call the printer` and `Call   the  printer` give the same value,
    `examples.json` `cases["Call the printer"].echo` (whitespace runs collapsed once;
    `cases["Call   the  printer"].echo` equals it); 2/2.
  - *NC:* pad or drop the word `new task`, or omit the ` · in <project> · <phase>` segment → the
    echo differs from `examples.json` `cases["Call the printer"].echo`: RED. (TC-6149)
- **LLR-5663.2 — State.** While the add strip holds a non-empty line with a due, the system
  shall show exactly `new task <title> · in <project> · <phase> · due <Mon D>` as its echo (`ok`
  true), `<Mon D>` from the app's locale-free month table and the resolved date's day.
  - Threshold: `Call the printer fri`, `Call the printer tomorrow`,
    `Call the printer 2027-01-05` give `examples.json` `cases[...].echo` (each equal to
    `new task <title> · in <project> · <phase> · due <due_label>`, the label in `date_label`);
    3/3.
  - *NC:* show the raw typed word (`due fri`) or a locale `strftime("%b")` label, or omit the
    project/phase segment → the echo differs: RED. (TC-6150)
- **LLR-5663.3 — State.** While the add strip's line is empty, whitespace-only or controls-only
  (`<clean_line>` empty), the system shall show exactly `a title, then a date word if wanted`
  as its echo with `ok` false.
  - Threshold: `""`, `"   "` and `"\x07\x1b"` each give `examples.json` `empty[...]`: echo =
    `empty_echo`, `ok` false, title `""`; 3/3.
  - *NC:* set `ok` true or echo `new task ` for the empty line → the echo/`ok` differs: RED.
    (TC-6151)
- **LLR-5663.4 — Event.** When the add strip's text changes, the system shall recompute the
  echo from the whole `<clean_line>` without writing the board, changing the selection, or
  pushing an undo entry, paint `Echo.text` as markup-inert `Text` cut to the strip's width, and
  clear any in-place refusal.
  - Threshold: typing `Call the printer fri` key by key → after the last key the echo equals
    `examples.json` `cases["Call the printer fri"].echo`; `Call [red] the printer fri` paints
    the literal `examples.json` `markup.case.echo` with no markup span; after an empty Enter
    refusal, the next typed character clears the refusal; the board file's bytes, the task
    count, `selected_task_id` and `len(app._undo_stack)` are unchanged from before `a`; 3/3.
  - *NC:* create the task while typing (or write the board on each change) → the task count or
    the board bytes change before Enter: RED. (TC-6152)
- **LLR-5663.5 — If the add echo line is wider than the strip's content width, then the system
  shall cut it to that width on one row with `…` as its last cell, reusing incS1's resize cut.**
  - Threshold: at widths 196, 194, 118 and 80 (`examples.json` `echo_cut.widths`), the echo
    line for the long-title, CJK and long-project cases equals `echo_cut.cases[...].cuts[...]`
    with cell width at most the width (`echo_cut.cases[...].cut_widths[...]`); 12/12 (4 widths
    × 3 cases).
  - *NC:* draw the whole echo line uncut → its cell width (`echo_cut.cases[...].cell_width`)
    exceeds the screen width: RED. (TC-6176)

### 4.4 Enter creates the task (HLR-5664)

- **LLR-5664.1 — Event.** When Enter is pressed on a line with a title, the system shall create
  exactly one task with that title, the due the line read (ISO `YYYY-MM-DD`, or no due) and its
  `created` moment stamped through `Board.add_task`.
  - Threshold: board with custom phases `["Idea", "Doing", "Done"]`, `a`, `Call the printer fri`,
    Enter → one new task whose `title` is `examples.json` `cases["Call the printer fri"].title`,
    `due_date` equals `cases["Call the printer fri"].due`, `created` matches
    `YYYY-MM-DDTHH:MM:SS` and the board file's record holds the same; a second run
    `Call the printer` → `due_date` `None`; 2/2.
  - *NC:* store the raw date word in `due_date` or leave `created` `None` → the task's due or
    stamp differs: RED. (TC-6153)
- **LLR-5664.2 — State.** The task Enter creates shall carry the landing project (the focused
  project when `F` is on; otherwise the selected task's project when a task is selected and has
  one; otherwise the Inbox), the board's first phase, and the shipped new-task defaults: priority
  `normal`, no start, empty notes/urls/images, every flag at its default and `show_in_present` on
  (`examples.json` `task_defaults` and `landing`), never a non-first phase, the kanban column's
  phase, the gantt band or the focused project when `F` is off.
  - Threshold: on the fixture board with projects `Portal` and `Casa` and a selected task in
    `Portal` in phase `Doing`: `a`, `Call the printer fri`, Enter with `F` off → the new task's
    `project_id` equals `examples.json` `landing["selected"].project_id` (`Portal`), `phase`
    equals the board's first phase (`Idea` on the custom-phase fixture board; `Backlog` =
    `landing["selected"].phase` on the examples board), `priority` `normal`, `start_date`
    `None`, `notes` `""`, `urls` `[]`, `images` `[]`, `archived`/`pinned`/`blocked`/`milestone` false and `show_in_present` true;
    with `F` on focused `Casa` → `project_id` equals `landing["focused"].project_id` (`Casa`);
    with no selected task and `F` off → `project_id` equals `landing["inbox"].project_id`
    (`None`), `phase` the board's first phase (`examples.json` `task_defaults.phase` on a
    default board; `Idea` on the fixture board); 3/3.
  - *NC:* land in the Inbox ignoring the focused project or the selected task's project, or copy
    the kanban column's phase → the new task's `project_id`/`phase` differs: RED. (TC-6154)
- **LLR-5664.3 — Event.** When Enter commits a line with a title, the system shall close the add
  strip, select the created task and save the board, so the created task is drawn selected and
  the board file holds it.
  - Threshold: after the Enter of LLR-5664.1 the add strip is gone, `app.selected_task_id` is
    the created task's id, the board file read fresh holds one more task with that id, and one
    `refresh_view`'s selection is that task in the gantt/kanban; 2/2.
  - *NC:* leave the selection on the previous task or the strip open → `selected_task_id` or
    the strip differs: RED. (TC-6155)
- **LLR-5664.4 — Event.** When Enter commits a line with a title, the system shall hand the
  exact outcome text `Added <title> · in <project>` (no due) or `Added <title> · in <project> ·
  due <Mon D>` (with a due) to incS1's one `_outcome(outcome_text, undo=True)` seat, without
  ` · u undo` in the passed text, markup off inside `_outcome` (until incS3 replaces
  `_outcome`'s body with `say_outcome`; incS2 calls `_outcome` only).
  - Threshold: `Call the printer` Enter → the outcome message is `examples.json`
    `cases["Call the printer"].outcome`; `Call the printer fri` Enter → the outcome message is
    `examples.json` `cases["Call the printer fri"].outcome`; `Call [red] the printer fri` Enter →
    `examples.json` `markup.case.outcome` shown literally with markup off; 3/3.
  - *NC:* say the wrong text (`Added 1 task`) or omit the due or ` · in <project>` segment → the
    message differs: RED. (TC-6156)
- **LLR-5664.5 — If the board save fails (`OSError`, `PermissionError` included) when Enter
  commits a non-empty add strip, then the system shall remove the just-appended task from
  memory, leave the undo stack unchanged, keep the strip open and focused with its typed line,
  show the warning notice `Could not save the board: <reason>` with markup off (title `When`),
  and never raise out of the input handler.**
  - Threshold: `a`, `Call the printer`, Enter with `Board.save` raising `PermissionError(13,
    "Permission denied")` → the task list, undo stack and board file bytes are unchanged; the
    strip remains mounted and focused with input value `Call the printer`; a `warning` notice
    with `markup=False` names the reason; no ` · u undo` outcome appears; 1/1.
  - *NC:* leave the task in memory or push the undo entry before the save → the task list or
    undo stack grows after the failed write: RED. (TC-6178)

### 4.5 Empty refusal and `esc` (HLR-5665)

- **LLR-5665.1 — Event.** When Enter is pressed on a line whose `<clean_line>` is empty, the
  system shall create no task, write no board, push no undo entry, keep the add strip open and
  show `Nothing added: the line has no title.` (`examples.json` `empty_refusal`) in place through
  the strip's refusal display path (cleared on the next change or close), leaving the strip
  usable for a following line.
  - Threshold: `a`, Enter on the empty strip → the message in place equals `examples.json`
    `empty_refusal`, no screen is pushed, the strip remains, board bytes and task count are
    unchanged, `len(app._undo_stack)` unchanged; then typing `Call the printer` clears the
    refusal and Enter creates the task; the same for `"   "` and `"\x07\x1b"`; 3/3.
  - *NC:* save the emptied line as TaskModal's `Untitled` task or close the strip with a toast
    only → a task is added or the strip closes: RED. (TC-6157)
- **LLR-5665.2 — Event.** When `esc` is pressed while the add strip is open, the system shall
  close the add strip, create no task, write no board, push no undo entry and leave the
  selection unchanged.
  - Threshold: `a`, type `Call the printer fri`, `escape` → the strip is gone, screen stack and
    task list are unchanged, board file bytes equal the bytes before `a`, `selected_task_id`
    unchanged, undo stack length unchanged; 1/1.
  - *NC:* commit on `esc` or leave the strip open → a task exists or the strip remains: RED.
    (TC-6158)

### 4.6 `⇥` opens TaskModal prefilled (HLR-5666)

- **LLR-5666.1 — Event.** When `tab` (`⇥`) is pressed while the add strip is open, the system
  shall close the strip and open `TaskModal` as the New task editor with `#f-title` holding the
  parsed title, `#f-due` holding the ISO due date (empty when there is no due) and `#f-project`
  holding the landing project, per `examples.json` `prefill[...]` / `landing`.
  - Threshold: `Call the printer fri`, `tab` → `TaskModal` on the stack, its label `New task`,
    `#f-title.value` equals `examples.json` `prefill["Call the printer fri"].title`,
    `#f-due.value` equals `prefill["Call the printer fri"].due_field` and `#f-project.value`
    equals `prefill["Call the printer fri"].project_value`; `Call the printer`, `tab` → title
    `prefill["Call the printer"].title`, due `prefill["Call the printer"].due_field`, project
    `prefill["Call the printer"].project_value`; `fri`, `tab` → title `prefill["fri"].title`,
    due `prefill["fri"].due_field`, project `prefill["fri"].project_value` (the single date word
    is the title); empty line, `tab` → title, due and project per `prefill[""]`; with a selected
    task in `Portal` and `F` off → `#f-project.value` equals
    `landing["selected"].prefill.project_value`; with `F` on focused `Casa` → `#f-project.value`
    equals `landing["focused"].prefill.project_value`; the add strip is closed in every arm;
    6/6.
  - *NC:* open `TaskModal` with empty fields, in Edit mode (`task` non-`None`), or ignoring the
    landing project → `#f-title`, `#f-due` or `#f-project` differs / the title does not read
    `New task`: RED. (TC-6159)
- **LLR-5666.2 — State.** While the prefilled `TaskModal` is open, the system shall keep every
  other field at the shipped new-task default (`examples.json` `task_defaults`; `#f-project`
  holding the landing project), all 18 widget ids, its payload keys and its key bindings, and its
  key line unchanged (canon LLR-001.3, HLR-2407/LLR-2407.1).
  - Threshold: opened from `Call the printer fri` on the fixture board with no focused/selected
    project: `#f-project.value` is `examples.json` `prefill["Call the printer fri"].project_value`
    (the `(none · Inbox)` option), `#f-phase.value` is the board's first phase, `#f-priority.value`
    `normal`, `#f-start` `""`, `#f-present` checked,
    `#f-blocked`/`#f-archived`/`#f-pinned`/`#f-milestone` unchecked,
    `#f-notes`/`#f-urls`/`#f-images` empty; opened with `F` on focused `Casa`, `#f-project.value`
    equals `landing["focused"].prefill.project_value`; the widget id set equals canon LLR-001.3's
    18 plus the controls shipped at base; the last row's key line is byte-identical to the
    shipped `TaskModal` key line at base at 118×30 and 80×24; 2/2.
  - *NC:* default the prefilled modal to a project other than the landing project or drop a
    widget id/key binding → the field, id set or key line differs: RED. (TC-6160)
- **LLR-5666.3 — Event.** When the prefilled `TaskModal` is saved with `alt+s` without edits,
  the system shall create one task with the prefilled title, due and landing project and the
  new-task defaults, select it, save the board, and push no undo entry (the shipped modal add
  path).
  - Threshold: `Call the printer fri`, `tab`, `alt+s` → one new task whose `title` equals
    `examples.json` `prefill["Call the printer fri"].title` and whose `due_date` equals
    `prefill["Call the printer fri"].due_field`, `project_id` equals
    `landing["selected"].project_id` when a task in `Portal` is selected (and `None`/Inbox in
    the default arm), phase the board's first phase, selected, persisted in the board file;
    `len(app._undo_stack)` unchanged from before `a`; then `u` shows `Nothing to undo.` and the
    task stays; 2/2.
  - *NC:* save the modal through the strip's undo-pushing commit → `u` removes the task or the
    stack grows: RED. (TC-6161)
- **LLR-5666.4 — Event.** When `esc` is pressed in the prefilled `TaskModal`, the system shall
  cancel it without creating a task or writing the board and return to the main screen with the
  add strip closed.
  - Threshold: `Call the printer fri`, `tab`, `escape` → no `TaskModal`, no add strip, screen
    stack depth 1, task count and board file bytes unchanged from before `a`; 1/1.
  - *NC:* cancel saves a task or reopens the add strip with the line → the board differs or the
    strip is open: RED. (TC-6162)
- **LLR-5666.5 — If the line holds control characters, pasted line breaks or more than
  `STRIP_MAX_CHARS` characters when `tab` is pressed, then the system shall prefill `#f-title`
  with the same cleaned, capped title Enter would create, `#f-due` with the same due and
  `#f-project` with the same landing project, never a control character, line break or character
  past the cap.**
  - Threshold: via the pure reader and the pasted-input arms of LLR-5668: the control paste
    prefills title and due from `examples.json` `hostile.control.title` / `.due` and the
    prefill's project; the CRLF paste prefills `prefill[<hostile.crlf.cleaned>].title`,
    `.due_field` and `.project_value`; the 10,000-character paste prefills a title of
    `examples.json` `size.paste_10000.title_len` characters and due `""`; 3/3.
  - *NC:* pass the raw strip value into the modal → `#f-title` holds `\x07` or a newline:
    RED. (TC-6163)

### 4.7 Undo (HLR-5667)

- **LLR-5667.1 — Event.** When Enter commits a line with a title, the system shall push exactly
  one undo entry recording the created task, so every commit is one step on the undo stack.
  - Threshold: two commits `Call the printer` and `Call the bank` → `len(app._undo_stack)` grew
    by exactly 2 (one per commit), no other mutation pushes during the two commits; 1/1.
  - *NC:* push the entry twice per commit or push none → the stack length differs: RED.
    (TC-6164)
- **LLR-5667.2 — Event.** When `u` is pressed with the add strip's created-task entry on top,
  the system shall look the task up by id, remove it from the board, save the board, leave every
  other task unchanged, clear the selection from the removed id and hand `Undone — <title> left
  the board.` to `_outcome(..., undo=False)` (markup off, title `Undo`); if the id is no longer
  on the board, skip that stale entry with no write and no notice, continuing down the stack (an
  empty stack still says `Nothing to undo.`).
  - Threshold: two commits `Call the printer` and `Call the bank`; `u` → only `Call the bank` is
    gone from the board and file, `Call the printer` stays, the outcome reads `Undone — Call the
    bank left the board.`, `selected_task_id !=` the removed id; a second `u` removes `Call the
    printer`; a third `u` says `Nothing to undo.`; a stale created entry whose task was removed
    from the board before `u` is skipped: no write, bytes unchanged, no `Undone` notice, and an
    empty stack then says `Nothing to undo.`; 3/3.
  - *NC:* pop the entry and leave the task in the board/file, or raise/falsely announce `Undone
    — <title> left the board.` for a missing id → the task stays or the false notice appears:
    RED. (TC-6165)
- **LLR-5667.3 — State.** While the task is saved from the `TaskModal` opened by `⇥`, the
  system shall leave the undo stack unchanged, so `u` says `Nothing to undo.` and the task
  stays (the shipped modal add).
  - Threshold: `a`, `Call the printer`, `tab`, `alt+s` → task added; `len(app._undo_stack)`
    unchanged from before `a`; `u` shows `Nothing to undo.` and the task is still in the board
    and file; 1/1.
  - *NC:* push an undo entry for the modal add → `u` removes the task: RED. (TC-6166)

- **LLR-5667.4 — If the board save fails (`OSError`, `PermissionError` included) when `u`
  undoes a created-task entry, then the system shall keep the task on the board at its
  original position, leave the undo stack unchanged, leave the selection and status line
  unchanged, show the warning notice `Could not save the board: <reason>` with markup off
  (title `When`), and never raise.**
  - Threshold: after one strip add, `u` with `Board.save` raising `PermissionError(13,
    "Permission denied")` → the created task is still present in the same position, the board
    file bytes and undo stack are unchanged, selection and status line are unchanged, and a
    `warning` notice with `markup=False` names the reason; no `Undone` outcome; 1/1.
  - *NC:* pop the entry and remove the task before the save → the task is gone from memory and
    the undo entry is consumed: RED. (TC-6179)

### 4.8 Hostile typed and pasted input (HLR-5668)

- **LLR-5668.1 — If the typed or pasted text holds a control character (C0, C1 or DEL), then
  the system shall remove it before reading the line, echoing, committing or prefilling the
  form, so the saved title holds none.**
  - Threshold: `Call\x07 the printer fri` and `Call\x1b the printer fri` each give
    `examples.json` `hostile.control` / `hostile.control_esc`: cleaned line, title, due, echo and
    outcome equal those entries' `cleaned`, `title`, `due`, `echo`, `outcome`; entered through
    Enter, the saved task's title equals `hostile.control.title` and has no character with
    codepoint < 0x20; 2/2.
  - *NC:* keep the BEL/ESC in the title → the title holds `\x07`/`\x1b`: RED. (TC-6167)
- **LLR-5668.2 — If the pasted text holds a line break (CR, LF or CRLF), then the system shall
  read each pasted line break as one space before collapsing whitespace, so neither the strip's
  value nor the saved title holds a line break.**
  - Threshold: `examples.json` `hostile.crlf` and `hostile.lf` both give the `cleaned`, `title`,
    `due` and `echo` of those entries (due `null`); `hostile.leading_break` (`\r\nCall the
    printer`) gives its entry's `cleaned`, `title` and `echo`; `hostile.tab` gives its entry's
    title and due; the same CRLF paste delivered through `ctrl+v` with a monkeypatched
    `app.clipboard` returning `hostile.crlf.raw` (never the OS clipboard) gives strip value
    `hostile.crlf.cleaned`, and Enter saves title `hostile.crlf.title`; 4/4.
  - *NC:* keep the newline in the line or drop the text after it → the title holds a line break
    or misses the later words: RED. (TC-6168)
- **LLR-5668.3 — If the cleaned line exceeds `STRIP_MAX_CHARS` characters, then the system
  shall keep only the first `STRIP_MAX_CHARS` characters and read, echo, commit and prefill from
  those.**
  - Threshold: `examples.json` `size.keep_199` reads whole: title length equals its
    `title_len`, due equals its `due`, `echo_has_due` true; `size.cut_204` cuts to
    `cleaned_len` = `examples.json` `strip_max_chars`, title length equals `title_len`, due
    `null`; `size.paste_10000` cuts to `cleaned_len` = `strip_max_chars`, title length equals
    `title_len`, due `null`, echo length equals `echo_len`; 3/3.
  - *NC:* keep the whole long paste → the line/title length equals `raw_len`, not
    `cleaned_len`: RED. (TC-6169)
- **LLR-5668.4 — If the trailing word is a date word outside the shipped reader's 20-year bound,
  then the system shall read no due and keep the whole line as the title, with no refusal, no
  crash and no out-of-range due.**
  - Threshold: `examples.json` `out_of_range`: `Call the printer +9999d` and `Call the printer
    2049-01-01` each give due `null`, title the whole line, `ok` true, echo `new task <line>`,
    `prefill_due` `""`; the strip commits a task with no due and that title; `read_date_word`
    refuses each trailing word (`DateWordError`); 2/2.
  - *NC:* store the out-of-range date as due or raise while echoing → the due is set or the app
    raises: RED. (TC-6170)
- **LLR-5668.5 — State.** While the add strip holds printable Unicode text (accents, emoji,
  IME-composed characters), the system shall keep it literally in the line, title, echo and
  saved title.
  - Threshold: `examples.json` `unicode`: `Llamar a Lucía`, `Comprar 🎂`, `Llamar a Lucía
    mañana` each give the `title` and `echo` of `examples.json` `cases[...]`, due `null`; Enter
    on `Llamar a Lucía` saves that exact title in the board file; 2/2.
  - *NC:* restrict the line to ASCII and drop non-ASCII characters → the title loses `Lucía` or
    `🎂`: RED. (TC-6171)

### 4.9 Key reach and routing (HLR-5669)

- **LLR-5669.1 — State.** While the add strip has focus, the system shall consume every
  printable key (including `a`) as line text (printable-key protection comes from `Input`'s
  `check_consume_key`, with `check_action` as the seat gate), inserting it into the line with no
  second strip and no board action, and keep every `SEAT_ACTIONS` action including `cursor` and
  `hmove` released while any strip is open.
  - Threshold: `a` opens the strip; while it is open `check_action("add_task", ())`,
    `check_action("cursor", (1,))` and `check_action("hmove", (-1,))` are False; pressing `down`,
    `j` and `h` with the strip open leaves `selected_task_id`, task dates and the view state
    unchanged; typing `a`, `b`, `a` makes the line `aba`, echo equals `examples.json`
    `cases["aba"].echo`, one strip mounted, screen stack depth 1, board tasks unchanged; 4/4.
  - *NC:* drop the `add_task` release so `check_action("add_task", ())` returns True while the
    strip is open (or let `cursor`/`hmove` act behind it) → the direct `check_action` assertion
    or the `down`/`j`/`h` arm fails: RED. (TC-6172)
- **LLR-5669.2 — Event.** When `tab` (`⇥`) is pressed while the add strip has focus, the system
  shall open the prefilled `TaskModal` (LLR-5666.1) without running the service's priority `tab`
  layout toggle or any other board action.
  - Threshold: in kanban grouped at 118×30, `a`, type `Call the printer fri`, `tab` → `TaskModal`
    is the top screen; after `escape` returns to the main screen, `kanban_presentation` is
    still `grouped` (not `matrix`), `view_mode`/`focused_project_id` unchanged; 1/1.
  - *NC:* leave the app's priority `tab` binding enabled while the strip is open → the kanban
    layout flips to `matrix` and no `TaskModal` opens: RED. (TC-6173)
- **LLR-5669.3 — Event.** When `esc` is pressed while the add strip has focus, the system
  shall close the add strip (LLR-5665.2) without running the view's `focus_exit` action or
  clearing the view's search or project focus.
  - Threshold: kanban with a live `/` filter and a project focus `F` (`search_query` non-`None`,
    `focused_project_id` non-`None`), `a`, `escape` → the strip is gone and `search_query` and
    `focused_project_id` hold the same values as before `a`; 1/1.
  - *NC:* let `escape` reach `focus_exit` (and drop the strip's own escape binding/gating) →
    the search or focus is cleared: RED. (TC-6174)
- **LLR-5669.4 — State.** While the add strip is shipped, the system shall keep `KEYMAP`'s `a`
  row unchanged (`Key("a", "a", "add_task", "Add", primary=True, group="task")`, live in every
  view, shown on the primary key bar) with no keymap row added for the strip's `tab`, `esc` or
  `enter`.
  - Threshold: `KEYMAP` holds exactly one row with show `a`; its fields are action `add_task`,
    label `Add`, primary True, views `None`; `KEYMAP` holds no row whose action is a strip
    action; on the post-incS1 tree (R-E3-3) `key_bar_plain` for swimlanes and kanban equals
    `examples.json` `key_bar.views[view]`: at 118 both layers show the bare `a` key
    (`a_key` true, `a_add` false) and at 196 and 194 primary they name `a Add` (`a_add` true);
    4/4.
  - *NC:* move `a` to a new action or add a `⇥ form` row to `KEYMAP` → the row/bar differs:
    RED. (TC-6175)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing the
real keys; `tests/conftest.py` points `Path.home()` at a temporary folder. The clock is frozen
to TODAY by replacing `date` in `taskboard.app`, `taskboard.strip` and (where the modal is
driven) `taskboard.modals` with a `_Today` returning the frozen date, the way
`tests/test_modal_keys.py` freezes it. Keys are pressed as Textual key names — `a`, `tab`,
`escape`, `enter`, and the printable characters of the line (`space` for a space) — the names the
Windows driver's delivered characters map to (§6). Pasted input is posted as Textual's paste
event (`events.Paste`), and the `ctrl+v` path is exercised with a monkeypatched `app.clipboard`
returning the text without touching the OS clipboard; no test calls xclip/xsel/wl-paste or
any clipboard API. The pure rules are also asserted at layer 0 on `strip.echo_add` and
`strip.clean_line`.

- **AT-5661** — opening, setup and the seat. On a seeded board at 118×30: `a` opens the docked
  add strip focused, empty, with `examples.json` `placeholder`, `key_hint` and the initial
  `empty_echo` in place, no screen pushed; `0` enters setup, `a` on proyectos row 0 opens a
  `TextPrompt` and no strip; with the Added
  list open `a` leaves the list and task count unchanged; `check_action("add_task", ())` is
  False with `AddedList` and `CaptureView` on the stack and True on the bare main screen; `a`
  with `TaskModal` or `ConfirmModal` on the stack leaves the screen stack and task count
  unchanged.
  - Covers HLR-5661, LLR-5661.1, LLR-5661.2, LLR-5661.3, LLR-5661.4.
- **AT-5662** — reading the line. With TODAY frozen: type `Call the printer fri`, then (fresh
  strip) `Call the printer 5`, `fri`, `Call fri the printer`, `Call the printer +3d`,
  `Call the printer eom`, `Llamar al proveedor jan 11`, `Call the printer at fri`; each echo and
  parsed title/due match `examples.json` `cases[...]` / `date_only[...]` / `size_words[...]` /
  `not_trailing[...]` / `multiword_date[...]` / `two_word_fallback[...]`; Enter on
  `Call the printer fri` makes a task with `cases["Call the printer fri"].title` and `.due`,
  Enter on `fri` makes a task with `date_only["fri"].title` and due `date_only["fri"].due`.
  - Covers HLR-5662, LLR-5662.1, LLR-5662.2, LLR-5662.3, LLR-5662.4.
- **AT-5663** — the live echo. Type `Call the printer fri` key by key: the echo equals
  `cases["Call the printer fri"].echo` and the board bytes, task count, selection and undo
  stack are unchanged before Enter; `Call the printer` gives `cases[...].echo`; the empty strip
  gives `examples.json` `empty_echo`; `Call [red] the printer fri` paints `markup.case.echo`
  literally; the long-title, CJK and long-project echo lines equal `examples.json` `echo_cut`
  at 196/194/118/80 on one row with `…` as last cell.
  - Covers HLR-5663, LLR-5663.1, LLR-5663.2, LLR-5663.3, LLR-5663.4, LLR-5663.5.
- **AT-5664** — Enter creates. Board with phases `["Idea", "Doing", "Done"]` and a selected task
  in the project `Portal` in `Doing`: `a`, `Call the printer fri`, Enter → one new task with
  `cases["Call the printer fri"].title` and `.due`, project `landing["selected"].project_id`
  (`Portal`), phase `Idea` (the fixture board's first phase), `task_defaults.priority`, other
  defaults from `task_defaults`, `created` stamped; strip closed; new task selected; outcome
  message equals `cases["Call the printer fri"].outcome`; board file holds it; `Call the printer`
  Enter gives due `cases["Call the printer"].due` and `cases["Call the printer"].outcome`.
  - Covers HLR-5664, LLR-5664.1, LLR-5664.2, LLR-5664.3, LLR-5664.4.
- **AT-5665** — empty refusal and `esc`. `a`, Enter → `examples.json` `empty_refusal` in place,
  strip open, no task/undo/write; then type `Call the printer` and Enter → task created; `a`,
  type text, `escape` → strip closed, no task, board bytes and selection unchanged.
  - Covers HLR-5665, LLR-5665.1, LLR-5665.2.
- **AT-5666** — `⇥` opens the prefilled form. `a`, `Call the printer fri`, `tab` → `TaskModal`
  New task with `#f-title`, `#f-due` and `#f-project` per `examples.json`
  `prefill["Call the printer fri"]` / `landing`, other defaults per `task_defaults`, all ids and
  key line intact; `alt+s` creates the task with that title/due/landing project and pushes no
  undo entry (`u` says `Nothing to undo.`); a second run `escape` cancels with no write and the
  strip closed; the empty line and `fri` arms match the same `prefill` keys.
  - Covers HLR-5666, LLR-5666.1, LLR-5666.2, LLR-5666.3, LLR-5666.4, LLR-5666.5.
- **AT-5667** — undo. `a`, `Call the printer`, Enter; `a`, `Call the bank`, Enter; `u` removes
  `Call the bank` with `Undone — Call the bank left the board.`; `u` removes `Call the printer`;
  `u` says `Nothing to undo.`; the two-add undo stack lengths are one per commit; a stale
  created entry whose task was removed from the board before `u` is skipped with no write and
  no notice; the modal path `a`, `Call the printer`, `tab`, `alt+s` leaves `u` saying `Nothing
  to undo.` and the task stays.
  - Covers HLR-5667, LLR-5667.1, LLR-5667.2, LLR-5667.3.
- **AT-5668** — hostile input. Post `events.Paste` with `examples.json` `hostile.control`,
  `hostile.crlf` and a 10,000-character paste; exercise the CRLF paste through `ctrl+v` with a
  monkeypatched `app.clipboard`; type `Llamar a Lucía` and `Comprar 🎂`; the echo
  and Enter result match `examples.json` `hostile` / `size` / `out_of_range` / `unicode`:
  controls removed, pasted CR/LF/CRLF read as a space, title capped to `strip_max_chars`,
  out-of-range trailing words kept in the title with no due and no refusal, Unicode kept; the
  saved board file holds no control character or line break in the title; no traceback.
  - Covers HLR-5668, LLR-5668.1, LLR-5668.2, LLR-5668.3, LLR-5668.4, LLR-5668.5, LLR-5666.5.
- **AT-5669** — key reach and routing. In kanban with a live `/` filter and a project focus:
  `a`, type `aba` → line `aba`, no board action; while the strip is open `check_action` is
  False for `add_task`, `cursor` and `hmove` and pressing `down`/`j`/`h` changes no selection,
  dates or view state; `a`, `Call the printer fri`, `tab` → `TaskModal`
  opens and `escape` returns with `kanban_presentation` still `grouped`; `a`, `escape` leaves
  `search_query` and `focused_project_id` unchanged; `KEYMAP`'s `a` row is unchanged and the
  post-incS1 bar snapshots equal `examples.json` `key_bar` (at 118 the bare `a` key in both
  layers, `a Add` at 196/194 primary); the Windows driver's delivered characters are parsed by
  Textual's `XTermParser` in separate feeds: `a\t` yields `a` and `tab`, `\r` yields `enter`,
  and `\x1b` yields `escape` through `_sequence_to_key_events("\x1b")` (or feeding `\x1b` alone
  and advancing/awaiting `ESCAPE_DELAY`), never ESC and Enter in one synchronous feed.
  - Covers HLR-5669, LLR-5669.1, LLR-5669.2, LLR-5669.3, LLR-5669.4.

## 6. Windows key delivery (required record)

Target: Windows Terminal with Textual 8.2.8's `WindowsDriver`. Evidence read from the installed
venv (`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`):
- The Windows driver starts `win32.EventMonitor` and enables bracketed paste
  (`drivers/windows_driver.py:93-101`); the monitor reads `KEY_EVENT_RECORD` key-down events'
  `uChar.UnicodeChar` and feeds the concatenated characters to `XTermParser`
  (`drivers/win32.py:268-286`); console input is put into `ENABLE_VIRTUAL_TERMINAL_INPUT`
  (`drivers/win32.py:170-194`).
- `XTermParser` maps a single character through `ANSI_SEQUENCES_KEYS`, then
  `_character_to_key`/`Key` (`_xterm_parser.py:430-462`); `keys.ASCII_KEY_NAMES = {"\t": "tab"}`
  (`keys.py:273`); `KEY_ALIASES` names `tab → ctrl+i`, `enter → ctrl+m`,
  `escape → ctrl+left_square_brace` (`keys.py:249-255`). Bindings are matched by exact key name
  (`binding.py:203-207`, `app._check_bindings`), so a fallback key must be listed on the
  strip's binding itself (`"tab,ctrl+i"`, `"escape,ctrl+left_square_brace"`, `"enter,ctrl+m"`) to act when a
  terminal delivers the alias distinctly (e.g. under the kitty keyboard protocol).
- `Input._on_key` inserts `event.character` when `event.is_printable`
  (`widgets/_input.py:743-753`); `Input.BINDINGS` binds `enter → submit` (`:121`) and
  `ctrl+v → paste` (`:140`); bracketed paste arrives as `events.Paste` (`_xterm_parser.py:29-31,
  201-210, 267-269`) and `Input._on_paste` inserts only the first line (`:756-764`), while
  `Input.action_paste` inserts the clipboard text whole (`:1129`, newlines included — hence
  LLR-5668.2). IncS1's `WhenStripInput` owns the override that runs `clean_line` on typed text,
  bracketed paste (`_on_paste`) and `ctrl+v` (`action_paste`); incS2 relies on it and defines
  no second input or paste override (R-E3-2), so every pasted CR, LF or CRLF is read as one
  space instead of the Input dropping the later lines.
- App priority bindings are checked before the focused widget (`app.py:4136` →
  `app._check_bindings(..., priority=True)` at `app.py:3966-3988`); `KEYMAP`'s `tab` is a
  priority binding (`keymap.py:142`), so without releasing the seat the layout would toggle
  while the strip is focused; `KEYMAP`'s `escape` is scoped to kanban/gantt/setup
  (`keymap.py:137`), and a focused strip's own `tab`/`escape` bindings plus `check_action` keep
  those board actions off (LLR-5669.2/.3). `check_action` releases every `SEAT_ACTIONS` action
  including the priority `cursor`/`hmove` rows while any strip is open (LLR-5669.1).
- AT-5669 checks the Windows-delivered tokens in separate feeds: `a\t` yields `a` and `tab`,
  `\r` yields `enter`, and the ESC emission is checked through
  `XTermParser._sequence_to_key_events("\x1b")` → `escape` (or by feeding `\x1b` alone and
  advancing/awaiting `constants.ESCAPE_DELAY` = 0.1 s); ESC and Enter are never fed as one
  synchronous string (`feed("a\t\x1b\r")` yields only `a` and `tab`).

| key | Windows Terminal delivery | Textual result | evidence | fallback |
|---|---|---|---|---|
| `a` | printable U+0061 in `UnicodeChar` | `events.Key("a", "a")`, inserted by `Input._on_key` (`is_printable`) | `drivers/win32.py:268-286`, `_xterm_parser.py:430-462`, `widgets/_input.py:743-753` | none needed; `a` is the ordinary printable key and stays on the key bar as `a Add`; the `?` map/palette still names Add |
| `⇥` (`tab`) | U+0009 in `UnicodeChar` | `tab` (`ANSI_SEQUENCES_KEYS["\x09"] → Keys.Tab`; `ASCII_KEY_NAMES["\t"] = "tab"`) | `drivers/win32.py:268-286`, `_ansi_sequences.py:32`, `keys.py:273`, `keymap.py:142`, `app.py:3966-3988,4136` | `ctrl+i` (the `KEY_ALIASES` alias of `tab`, `keys.py:250`), bound alongside `tab` on the strip's form action if a terminal sends it distinctly |
| `esc` | U+001B in `UnicodeChar` | `escape` after the ESC timeout (`events.Key("escape", "\x1b")`) | `drivers/win32.py:268-286`, `_xterm_parser.py:230-236`, `_ansi_sequences.py:50` | `ctrl+[` (`ctrl+left_square_brace`, the `KEY_ALIASES` alias, `keys.py:252`), bound alongside `escape` on the strip's close action if delivered distinctly |
| `enter` | U+000D in `UnicodeChar` | `enter` (`Keys.Enter`) → `Input` submit | `drivers/win32.py:268-286`, `_ansi_sequences.py:22`, `widgets/_input.py:121` | `ctrl+m` (the `KEY_ALIASES` alias, `keys.py:251`), bound alongside `enter` if delivered distinctly |
| paste / CRLF / long paste | bracketed paste enables `\x1b[200~…\x1b[201~`; `ctrl+v` clipboard text may hold CRLF | `events.Paste` or `action_paste`, then incS1's `WhenStripInput` cleaning (`clean_line`: controls removed, CR/LF/CRLF read as a space, cap) | `drivers/windows_driver.py:78-83,101`, `_xterm_parser.py:29-31,201-210,267-269`, `widgets/_input.py:756-764,1129` | none: the clean rule runs in the `WhenStripInput` subclass on typed text, `events.Paste` and `ctrl+v` (R-E3-2) |
| IME composition | committed characters arrive as `UnicodeChar` values (the monitor feeds the joined UTF-16 text to the parser) | printable Unicode characters inserted literally | `drivers/win32.py:268-286`, `_xterm_parser.py:430-462`, `widgets/_input.py:743-753` | none: printable Unicode is kept (LLR-5668.5) |

On Linux (kitty → herdr, latam keyboard) the same key names arrive through the Linux driver's
xterm parser; no platform branch is added by incS2.

## 7. Slice of functions to change (verified at file:line on `a5fb5e6`)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | strip.py (new in incS1; incS2 extends, I-S1-1) | `STRIP_MAX_CHARS` (new constant) | `= 200`, the cap in `examples.json` `strip_max_chars`; the one strip cap incS1 and incS2 share (R-E1-2) | LLR-5668.3, LLR-5666.5 |
| 2 | strip.py | `clean_line(text)` (new) | the one shared clean rule: `models.strip_controls`, a pasted CR/LF/CRLF read as a space, whitespace collapse, cap (R-E1-2) | LLR-5668.1, LLR-5668.2, LLR-5668.3, LLR-5662.1 |
| 3 | strip.py | `AddPlan` (new dataclass) | `title`, `due_date` (ISO or None), `project_id` (landing project id, `None` for Inbox), `phase` (`board.phases[0]`) | LLR-5662.1, LLR-5664.1, LLR-5664.2 |
| 4 | strip.py | `read_add_line(text, today)` (new helper) | parse `<clean_line>` with `dates.read_date_word` only; longest trailing date word, 2 words then 1, fallback; date-only line is title (R-E1-4) | LLR-5662.1–.4, LLR-5668.4 |
| 5 | strip.py | `echo_add(board, task_or_none, text, today) -> Echo` (new, I-S1-1) | pure echo/plan for kind `add`; exact texts incl. ` · in <project> · <phase>`; landing project/phase (R-E1-3); empty prompt/refusal; focused project id supplied (E2 proposed optional parameter) | LLR-5663.1–.4 |
| 6 | strip.py | `WhenStrip` / `WhenStripInput` extensions for kind `add` (incS1's widget/input, I-S1-1; never a second widget or input) | `tab` binding/action → form callback; `tab`/`esc`/`enter` handled on incS1's `WhenStrip`; add key hint (`keymap.key_line`); echo line painted as markup-inert `Text` cut to content width reusing incS1's `on_resize` cut; strip refusal display path (`empty_refusal`, cleared on change/close); typed/`ctrl+v`/`events.Paste` cleaning relies on incS1's `WhenStripInput`/`clean_line` (no incS2 paste override) | LLR-5661.4, LLR-5663.4, LLR-5663.5, LLR-5665.1, LLR-5668.1–.3, LLR-5669.1–.3 |
| 7 | app.py | `TaskboardApp.action_add_task` (`5342`) | setup branch stays; otherwise open incS1's add strip (kind `add`, `echo_add`, `_on_add_changed`, submit/tab/cancel callbacks) with the initial `empty_echo` painted, instead of pushing `TaskModal` | LLR-5661.1, LLR-5661.2 |
| 8 | app.py | `TaskboardApp._commit_add_strip(text)` (new, beside `action_add_task`) | on Enter: build `Task` from `AddPlan` (landing project, first phase, defaults), push one undo entry, `board.add_task`, select, refresh, close strip, hand the outcome text (no ` · u undo`) to incS1's one `_outcome(..., undo=True)` seat (markup off inside it; never a second outcome/notify call); empty line uses `WhenStrip` refusal display | LLR-5664.1–.4, LLR-5665.1, LLR-5667.1 |
| 9 | app.py | `TaskboardApp._open_task_modal_from_strip(text)` (new) | on `tab`: clean/parse, close strip, `_refresh_directories`, push `TaskModal(board, None, people=..., marks=..., initial_title=..., initial_due=..., initial_project=...)` with `_on_task_added` | LLR-5666.1–.5 |
| 10 | app.py | `TaskboardApp.action_undo` (`4599`) | new branch for the created-task entry: look up `board.task_by_id(id)`; if `None` `continue` (skip stale, no write, no false notice); else remove task, save, clear selection, hand `Undone — <title> left the board.` to `_outcome(..., undo=False)`; the existing single-task/cascade/milestones/migration/templates branches untouched | LLR-5667.1–.3 |
| 11 | app.py | `TaskboardApp.check_action` (`2894`) | release every `SEAT_ACTIONS` action including priority `cursor`/`hmove` (and `tab`/`toggle_presentation`, `escape`/`focus_exit`) while any strip is open, shared with incS1; keep the existing modal/home/capture/Added-list gating | LLR-5661.3, LLR-5669.1–.3 |
| 12 | modals.py | `TaskModal.__init__` (`956`) | add optional `initial_title: str | None = None, initial_due: str | None = None, initial_project: str | None = None` (new task only; existing `board, task, people, marks` callers unchanged) | LLR-5666.1 |
| 13 | modals.py | `TaskModal.compose` (`1017`) | when `self._edit_task is None`, seed `#f-title` from `initial_title` (empty when None), `#f-due` from `initial_due` (empty when None) and `#f-project` from `initial_project` (`NONE_VALUE` when None); keep the `New task` label, all widget ids, payload keys, bindings and defaults | LLR-5666.1–.5 |
| 14 | app.py | `TaskboardApp._on_add_changed(text)` (new, beside `_commit_add_strip`) | `Input.Changed` callback: computes `echo_add(board, selected_task, text, today, focused_project_id=...)`, stores the Echo, paints `Echo.text` as markup-inert `Text` cut to the strip content width, clears any in-place refusal; also called on open to paint the initial `empty_echo`; writes no board | LLR-5661.1, LLR-5663.3, LLR-5663.4, LLR-5663.5 |

**Count:** 14 slice units in 3 source files (`strip.py`, `app.py`, `modals.py`), inside the
increment's cap of 4. `strip.py` is incS1's new file (I-S1-1); incS2 extends incS1's pinned
`WhenStrip`/`WhenStripInput` seat and adds `STRIP_MAX_CHARS`, `clean_line`, `AddPlan`, `echo_add`,
the `tab` callback/key hint/refusal display and the add echo paint. R-E1-3's focused-project arm
needs the focused project id at echo/prefill time; E2's proto graph records the proposed
optional parameters (`echo_add(..., focused_project_id=None)`, `TaskModal(...,
initial_project=None)`) while keeping I-S1-1's pinned call shape. No change is needed to
`keymap.py` (`a` keeps `Key("a", "a", "add_task", "Add", primary=True, group="task")`,
`keymap.py:78`; no row is added),
`models.py` (`Board.add_task` already saves, appends the history birth record, stamps `created`
when `None` — `models.py:1445-1454`, LLR-4301.5; `Task` defaults and `_to_dict` need no change),
`views.py`, `inbox.py`, the setup actions (`action_setup_add` `app.py:5053` stays), or
`TaskModal._save` (`modals.py:1554`: it already reads `#f-title` or `Untitled`, reads
`#f-due` through `read_date_word`, which accepts the ISO prefill, and reads `#f-project` into
`project_id`). The modal add path in
`_on_task_added` (`app.py:5350`) records no undo entry today and keeps that behavior
(LLR-5667.3).

## 8. Counts

9 HLR, 38 LLR (36 plus LLR-5664.5 and LLR-5667.4), 9 AT, 38 TC (TC-6141..6176 plus
TC-6178..6179); 3 source files (`strip.py`, `app.py`, `modals.py`), 14 slice units. 47
requirements (HLR + LLR), below 80.

## Amended or superseded canon requirements

| Id | canon today | change | reason |
|---|---|---|---|
| LLR-4301.2 | "When a task is added through the task editor (`a`, a title, `alt+s`), the system shall set its `created` to a stamp." | amend to: "When a task is added through the add strip (`a`, a line, Enter) or the task editor (`a`, `⇥` or `e`, a title, `alt+s`), the system shall set its `created` to a stamp." | `a` now opens the add strip; Enter creates a persisted task (LLR-5664.1) through `Board.add_task` (LLR-4301.5 already stamps it); the canon's named path must include the strip and the `⇥` editor open so no creation path lacks a stamp. |
| LLR-2503.2 | "TaskModal.__init__ shall take people: Directory \| None = None (the app passes self.people for a and e); …" | amend the parenthetical to "(the app passes self.people when `TaskModal` opens from the add strip's `⇥` and for `e`); TaskModal.__init__ shall also take optional `initial_title`, `initial_due` and `initial_project` defaulting to None for a new task." | `a` no longer opens `TaskModal` directly; the add editor opens from `⇥`, and incS2 adds the optional prefill keywords (LLR-5666.1; `initial_project` per R-E1-3), preserving every existing call. |

Touched and confirmed unchanged (no edit to the canon row needed):
- **HLR-001 / LLR-001.1 / LLR-001.3 / LLR-001.4** — the prefilled modal is the same full-screen
  editor with the same 18 ids, payload keys, key bindings, key line and layout; only the title,
  due and project inputs start seeded (LLR-5666.2).
- **HLR-2407 / LLR-2407.1 / tests/test_modal_keys.py** — TaskModal's button keys, key line and
  inventory law are unchanged; only the AT-2407 invocation changes (`a` → `a`, `tab`), listed
  below.
- **LLR-2706.3** — the task editor's open (now from `⇥` for the add path) still runs the
  directory re-read before building; `_open_task_modal_from_strip` calls `_refresh_directories`.
- **HLR-4301 / LLR-4301.5 / LLR-4301.7** — `Board.add_task` still stamps `created` when `None`
  and saves; the strip commit goes through it.
- **HLR-5404 / LLR-5404.1 / HLR-5403 / LLR-5403.3** — setup's `a` on a date-group row (and
  `↵` standing for it) is unchanged; the setup branch of `action_add_task` still routes to
  `action_setup_add` (LLR-5661.2).
- **LLR-202.1 / keymap guard** — `KEYMAP` and the primary key bar keep `a Add`; no key row is
  added or moved (LLR-5669.4; pinned by `tests/test_keymap.py`, unchanged).
- **LLR-4303.21 / LLR-4303.22 / LLR-4401.11 / LLR-4401.12** — modal/home/capture/Added-list seat
  gating is kept; `a` opens no strip behind them (LLR-5661.3).
- **HLR-1103 / LLR-1103.1** — the new creation-undo branch hands one plain line naming the task
  to `_outcome(..., undo=False)` (LLR-5667.2) and skips a stale entry with no write or notice;
  the existing single-task branch and the other branches are untouched.
- **HLR-5506 / LLR-5506.1 / capture key rows** — capture view, presentation and review-list `a`
  meanings are untouched (the capture view holds the seat; no `inbox.py` change).

## Tests this changes

Verified on the base tree (`a5fb5e6`). Every main-screen `a` that today asserts `TaskModal`
must become `a` then `tab` (`⇥`) — or open `TaskModal` directly where the test is not about the
key path; the strip's `⇥` path is the shipped route. The commission names the first three; the
base tree shows additional sites, listed so E2 does not miss them.

- **New:** `tests/test_quick_add.py` — the pure `strip.echo_add`/`strip.clean_line` rules and
  the black-box ATs of §5 (fast; frozen TODAY; no clipboard).
- **`tests/test_app.py`** — 18 `pilot.press("a")` sites. The 14 main-screen ones (lines 121,
  134, 150, 626, 768, 800, 866, 933, 1037, 1052, 1067, 1128, 1521, 3970) open the editor via
  `a`, `tab`; the 4 inside `PhaseEditor`'s modal (lines 2069, 2120, 2137, 2234) keep `a`
  unchanged. Line 3970 (`test_undo_covers_archive_and_delete_but_not_modal_add`) keeps its
  AMD-05 assertion: `a`, `tab`, title, `alt+s`, then `u` says nothing to undo.
- **`tests/test_modal_keys.py`** — `test_AT_2407_alt_s_saves_and_letters_type` (line 369;
  parametrized over sizes 118×30 and 80×24) presses `a` then asserts `TaskModal` at line 378:
  becomes `a`, `tab`; its docstring (`a`, `Draft s`, `alt+s`) updates to name `⇥`. The inventory
  law and `TC_2407` key-line assertions are unchanged.
- **`tests/test_edit_window.py`** — `test_a_new_task_gets_the_same_room` (line 172) and
  `test_an_empty_note_previews_as_nothing` (line 356) press `a` expecting `TaskModal`: become
  `a`, `tab`.
- **Other base-tree sites with the same main-screen `a` → `TaskModal` assumption** (change to
  `a`, `tab`): `tests/test_added_list.py:1146` (TC_4341; line 1168 is the Added-list seat test
  and stays); `tests/test_capture_view.py:376` (TC_4411); `tests/test_date_echo.py:127` and
  `tests/test_date_echo_app.py:110` (`_open_task` helpers); `tests/test_date_words_dialogs.py:80`
  (`_open_task`); `tests/test_emoji_picker.py:105,127,145,167`; `tests/test_marks_manager.py:415`
  (`test_TC_2606_hash_over_a_modal_does_nothing`, main-screen `a` asserting `TaskModal`);
  `tests/test_milestones.py:313`;
  `tests/test_present_hide.py:325` (the presentation-screen `a` sites at 222, 228, 378 are
  unchanged); `tests/test_task_created.py:126,535`; `tests/test_team_country.py:339,369,377,
  389,450,475`; `tests/test_team_country_app.py:133`.
- **Unaffected sites verified:** setup `a` tests (`tests/test_setup_calendar.py:182,409,413`,
  `tests/test_setup_calendar_app.py:105`, `tests/test_setup_help.py:375`,
  `tests/test_markup_sites.py:489`), presentation `a` tests (`tests/test_present_*`), seat
  refusal tests (`tests/test_added_list.py:1168`, `tests/test_all_agenda.py:139`,
  `tests/test_marks_manager.py:433`, `tests/test_people_view.py:264`), typed-filter/prompt
  `a` sites (`tests/test_gantt_link.py:183`, `tests/test_link_picker.py:205`,
  `tests/test_legend.py:381`, `tests/test_people_directory.py:274`,
  `tests/test_people_search.py:162`, `tests/test_people_view.py:226`,
  `tests/test_capture_view.py:2606`), `tests/test_boards_home.py:514` (`3`, `a`, `escape`
  still returns to the main screen with the strip closed), and `tests/test_report_export_app.py`
  (`a` is the ReportExport modal's own key). `tests/test_keymap.py` needs no edit (`KEYMAP`
  unchanged).

## Decisions recorded

- Project/phase (R-E1-3): the strip creates in the landing project — the focused project when `F`
  is on, otherwise the selected task's project when a task is selected and has one, otherwise
  the Inbox — and in `board.phases[0]`, never the gantt band or the kanban column; the echo names
  the project and phase, the outcome names the project, and `⇥` prefills the landing project.
- A line that is only a date word (`fri`) or a two-word date phrase (`jan 11`) is the title, with
  no due, so a task always has a non-empty title unless the line is empty (R-E1-6 Q2).
- The trailing date is the longest trailing date word, of two words then one, both through
  `dates.read_date_word`; a two-word tail that does not read falls back to the last word alone;
  `Llamar al proveedor jan 11` gets a due on Jan 11 (R-E1-4).
- An out-of-range trailing date word is not a date word (`DateWordError`), so it stays in the
  title with no due and no refusal; a refusal would need a second syntactic parser, forbidden by
  the one-parser rule (R-E1-6 Q4).
- Prefill takes the parsed title (the date word removed), the resolved due as ISO `YYYY-MM-DD`
  (empty when none) and the landing project; the form opens in New task mode; cancelling it
  leaves the strip closed; saving it records no undo (R-E1-3, R-E1-6 Q5).
- Exact texts are pinned in Definitions and computed in `examples.json`: placeholder, key hint
  (`key_hint`, `key_hint_80` at the 78-cell 80×24 content width), echo `new task <title> · in
  <project> · <phase>` with ` · due <Mon D>` and its width cuts (`echo_cut`), empty
  prompt/refusal, outcome `Added <title> · in <project>` with ` · due <Mon D>` (including the
  markup-looking title `markup`), undo text (R-E1-3, R-E1-5, R-E1-6 Q6).
- `STRIP_MAX_CHARS` = `examples.json` `strip_max_chars` = 200 is the shared cap in `strip.py`,
  with one `clean_line` rule (controls removed, pasted CR/LF/CRLF read as a space) shared by the
  `d` and `add` strips; incS2 uses these, not `INK_MAX_LINE` (R-E1-2, R-E1-6 Q7). R-E3-2 keeps
  the cleaning and paste override in incS1's `WhenStripInput` (typed text, bracketed paste,
  `ctrl+v`); incS2 extends incS1's `WhenStrip` only and never defines a second widget/input.
  I-S1-1 is extended to pin the strip's `tab` callback, the add key hint and the seat release
  while a strip is open; E2's proto graph records the optional `focused_project_id` and
  `initial_project` parameters R-E1-3 needs.
- The outcome text goes to incS1's one `_outcome(text, undo=...)` seat (markup off inside it;
  `undo=True` adds ` · u undo`, `undo=False` does not); incS2 calls `_outcome` only and incS3
  replaces its body with `say_outcome` (R-E3-3). The echo is painted as markup-inert `Text` cut
  to the strip width; an empty refusal is shown by the strip's refusal path and cleared on the
  next change or close (E3-S2-4/.5).
- The undo entry is a new app-only branch in `TaskboardApp.action_undo` (no `models.py` change),
  removing the created id when found, skipping a stale missing id with no write or notice, and
  handing `Undone — <title> left the board.` to `_outcome(..., undo=False)` (markup off, title
  `Undo`); the `⇥` modal save keeps AMD-05's non-undoable modal add (R-E1-6 Q8).
- Key-bar snapshots are taken on the post-incS1 tree, not the batch base (R-E3-3): at 118 both
  layers show the bare `a` key and `a Add` appears in the primary layer at 194/196
  (`examples.json` `key_bar`).
- Every base-tree test that opens `TaskModal` through main-screen `a` is re-baselined with `a`,
  `tab` in the same pass (§Tests this changes; R-E1-6 Q9).

## Questions for the conductor

None — every E1 question was answered in `00-e1-rulings.md` (R-E1-2 … R-E1-6).
