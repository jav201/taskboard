# Requirements — taskboard — incS1, the when strip on `d` and the week shift on `w`/`W` (batch 2026-12-17-batch-02)

Commission: `.dev-flow/2026-12-17-batch-02/COMMISSION.md` (incS1, US-5651). Interfaces:
`.dev-flow/2026-12-17-batch-02/interfaces.md` (I-S1-1, I-S3-1). Sources: PLAN-A §2 A5
(`.dev-flow/2026-12-08-batch-01/PLAN-A.md`), VERDICT P3 and D6,
`prototypes/ux_revamp/variant_a.py` (the due strip and week actions), `taskboard/dates.py`
(`read_date_word`, `refusal_notice` — the ONLY date parser), `app._apply_cascade`,
`models.apply_plan` (FIXED 7), and the typed-date echo of the previous batch (HLR-5541..5546,
LLR-5541.x..5546.x).

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5651, HLR-5651..5659, LLR-5651.n..5659.n, AT-5651..5659, TC-6101..6137
>   (TC-6138..6139 are headroom).
> - Base: `a5fb5e6`. Slice line numbers verified on this snapshot tree.
> - Every computed date, day count, moved map, echo, cut and toast below is read from
>   `incS1/examples/examples.json`, produced by `examples/compute_examples.py` with the
>   project interpreter (`/home/javierg/github/taskboard/.venv/bin/python`) from the repository
>   root. The script imports the shipped `dates.read_date_word`, `dates.refusal_notice`,
>   `models.plan_move`, `models.apply_plan`, `models.project_end`, `models.resolve_mode`,
>   `models._md`, `views.clip`, `rich.cells.cell_len`/`set_cell_size` and
>   `app.TaskboardApp._cascade_toast` (called unbound over a fake self with the board and the
>   width), and mirrors ONLY the new echo and cleaning rules described below. None of those
>   values is typed by hand here: each threshold names its `examples.json` key.
> - TODAY for every threshold is the Friday named by `examples.json today` (`today_weekday`).

## 1. Scope

**In:**
- The key seat: `d` opens the when strip for the selected task; `Delete` keeps deleting; `w`
  and `W` move the selected task's dates one week later / earlier (US-5651, PLAN-A A5).
- The one-line when strip (`strip.py`, I-S1-1): one docked input at the bottom of the main
  screen, never a modal, one strip at a time; empty and focused on open; `esc` closes it
  unchanged; `Enter` commits.
- Its one parser: `dates.read_date_word` and `dates.refusal_notice` only. A plain date word
  targets the due field; a leading `start` word targets the start field; `none` clears the
  selected field; empty means keep.
- The live echo before Enter: the parsed date, the pushes of linked tasks, `ends A → B` for the
  project — computed without touching the board, with exact texts and width cut.
- Enter commits through the cascade (one undo entry); an empty Enter / unchanged date leaves
  the task unchanged; `none` clears the date with one undo entry; a refused word is shown in
  place and Enter does nothing then.
- `w` / `W`: the selected task's dates seven calendar days later / earlier through the same
  cascade, with the outcome message and `u undo`; refusal when no date.
- Hostile typed input: very long text, control characters, a pasted newline / CRLF (Windows,
  read as a space), IME / non-ASCII, and a date word out of range.
- FIXED 7: `models.apply_plan` writes a start on a task that had none.
- Windows key delivery recorded for `d`, `w`, `W`, `esc`, `enter` inside the one-line input
  (and `Delete` on the main screen), against Textual 8.2.8's Windows driver source.

**Not in:**
- Quick add on `a` and its add strip (`incS2`, US-5652).
- The one status line under the clock (`incS3`, US-5653). Until incS3 lands, incS1's outcomes
  call `notify` at the one seat where incS3 will call `say_outcome` (I-S3-1).
- The mouse; any re-layout of the board; the capture pad; the full task form (`e`/`a`).
- A second date parser or any arithmetic beyond the shipped `plan_move` / `project_end` /
  `_apply_cascade`.
- Changing `+`/`-` (HLR-5122), the editor's date save (LLR-604.3), or `m`'s replay (LLR-604.4).

**Definitions.**
- *Selected task*: `TaskboardApp.selected_task` (`app.py:3936`) — the task the current view's
  cursor names; none when `selected_task_id` names no task.
- *Task view*: the views where a task can be selected: `swimlanes`, `agenda`, `gantt`, `kanban`,
  `focus`, `chainmap`.
- *When strip*: the one-line strip widget of I-S1-1, mounted on demand by `action_due` between
  `#viewport` and `#statusbar` (above the ribbon and key bar) and removed by `_close_when_strip`,
  never a `ModalScreen`; `compose` yields no strip when it is closed; its one-line `Input`
  (`WhenStripInput`) holds the typed text and its one-row echo `Static` shows the pure echo
  under/after it.
- *Strip text*: the cleaned text of the input, by the one shared cleaning rule (R-E2-1,
  LLR-5657.1–.3) applied in the input subclass `WhenStripInput` to typed text, bracketed paste
  (`events.Paste`) and `ctrl+v`: replace every CR, LF or CRLF with one space, apply
  `models.strip_controls`, collapse every whitespace run (tab included) to one space, strip
  outer whitespace, then cut to `STRIP_MAX_CHARS` = `examples.json strip_max_chars`
  characters. The input displays the cleaned text and the echo reads the cleaned text.
- *Field word*: after removing outer whitespace from the strip text: if the first
  whitespace-separated word is `start` (any case) and there is non-empty text after it, the
  field is `start` and the word is that remaining text with outer whitespace removed;
  otherwise the field is `due` and the word is the whole stripped text. A bare `start` is a
  due word (and is refused by the parser). `none` (any case) is the clear word for the selected
  field (`none` for due, `start none` for start); it is never passed to `read_date_word`.
- *Date word*: a string `dates.read_date_word(word, today)` accepts (case ignored, outer and
  inner spaces as that parser reads them, printable ASCII only, within its 20-year bound);
  anything it raises `DateWordError` for is *refused*.
- *`<Mon D>`*: `models._md(date)` (`models.py:2721`, `f"{d:%b} {d.day}"`); *`none`* is the
  absence of a date.
- *Echo*: the value of the pure `strip.echo_due(board, task_or_none, text, today) -> Echo` of
  I-S1-1, `Echo(text: str, ok: bool, plan: object | None)`: `ok` is true exactly when the
  cleaned text resolves to a change Enter commits (a set, a cascade move or a clear), and
  `plan` is then the `WhenPlan(kind: "cascade" | "set" | "clear", field: "due" | "start",
  target_iso: str | None, sd: int, dd: int, old_iso: str | None)` commit payload computed by
  `echo_due` with the same `today`/base rule as the preview (`examples.json
  echo.due_fri.plan`, `echo.due_clear.plan`, `echo.direct_due_today.plan`); `_commit_when`
  dispatches on `kind` and passes the payload's stored `sd`/`dd` to `_apply_cascade`; empty,
  unchanged, clear-absent, ordering, milestone and parser refusals have `ok` false and `plan`
  none.
- *Echo line*: the `Echo.text` painted as a markup-inert Rich `Text(Echo.text)` (never the
  markup parser) in a one-row `Static` with height 1, `no_wrap` and no horizontal padding; if
  wider than the strip's actual content width, cut to that width with `…` as its last cell
  (`views.set_cell_size` rule).
- *Change echo*: `<field> of <title>: <old> → <new> (<±N> wd)<push><ends> · ↵ sets it`, where
  `<old>` is `<Mon D>` or `none`, `<new>` is `<Mon D>`, `<±N>` is `plan.lead_wd` formatted with
  sign (`+N` / `-N`), `<push>` is the push clause and `<ends>` the ends clause. Exact examples:
  `examples.json echo.due_fri.text`, `echo.due_plus3d.text`, `echo.start_fri.text`,
  `echo.start_on_empty.text`, `echo.direct_due_today.text`, `echo.direct_start_today.text`.
- *Clear echo*: `<field> of <title>: <old> → none · pushes nothing<ends> · ↵ clears it`; exact
  examples `examples.json echo.due_clear.text`, `echo.start_clear.text`.
- *Empty echo*: `due of <title> · now <old> · type a date word, none clears it, or start
  <date word> sets the start`; exact example `examples.json echo.empty.text`.
- *Unchanged echo*: `<field> of <title>: <new or none> (unchanged) · ↵ keeps it`; exact
  examples `examples.json echo.unchanged.text`, `echo.clear_absent.text`.
- *Push clause*: ` · pushes nothing` when no task other than the selected one moves; otherwise
  ` · pushes <names>`, `<names>` the titles of the moved linked tasks in the cascade's due
  order (`(due is None, due, board order)`), the first three joined `, ` and, when more than
  three move, ` and <K> more` appended (`examples.json echo.four_pushes.text`).
- *Ends clause*: ` · ends <before> → <after>` (each `<Mon D>` or `no due`) when the selected
  task's project's plan finish changes (`project_end`, LLR-5015.2–.4/.6); omitted when it is
  unchanged or the task has no project.
- *Ordering refusal*: `due <Mon D> is before the start of <title> (<Mon D>) · ↵ does nothing`
  or `start <Mon D> is after the due of <title> (<Mon D>) · ↵ does nothing`; exact examples
  `examples.json ordering.due_before_start`, `ordering.start_after_due`.
- *Milestone start refusal*: `A milestone has one date, its due — type the date word alone`
  (`examples.json echo.milestone_start.text`).
- *Refusal notice*: `dates.refusal_notice(field, word)` exactly as that function builds it
  (full or short per its 32-character and control-character rule); exact examples
  `examples.json echo.refused.text`, `echo.refused_start.text`, `echo.start_alone.text`,
  `echo.clear_word_refused.text`, `hostile.ime.echo.text`, `hostile.out_of_range.echo.text`.
- *Move outcome*: the suffix-less message (the shipped `app.TaskboardApp._cascade_toast` text
  with its ` · u undo` segment removed) passed to `_outcome(text, undo=True)`, which appends
  ` · u undo` at the end (title `Move`); exact final examples `examples.json
  toasts.due_fri_118`, `toasts.start_fri_118`, `week.week_later.toast_118`,
  `week.week_earlier.toast_118`, `week.week_later_dueonly.toast_118`,
  `week.week_later_startonly.toast_118`, `week.week_later_milestone.toast_118`.
- *Clear outcome*: the suffix-less `▌<title> due cleared (was <Mon D>)` or
  `▌<title> start cleared (was <Mon D>)` passed to `_outcome` (title `When`), which appends
  ` · u undo`; `<title>` clipped to 40 cells (`views.clip`); exact final examples
  `examples.json toasts.clear_due`, `toasts.clear_start`.
- *Direct-set outcome*: the suffix-less `▌<title> due <Mon D>` or `▌<title> starts <Mon D>`
  passed to `_outcome` (title `When`), which appends ` · u undo`; `<title>` clipped to 40;
  exact final examples `examples.json toasts.direct_due_today`,
  `toasts.direct_start_today`.
- *One outcome seat*: the single call site `_outcome(text, undo=True, title="Move")` where
  incS1 shows an outcome — it receives a message WITHOUT ` · u undo`, appends ` · u undo`
  exactly when `undo` is true, and today calls `self.notify(message, title=title,
  markup=False)` exactly where incS3 will call `say_outcome(text, undo=undo)` (I-S3-1; incS3
  replaces its body and ignores the toast title). Cascade move outcomes use title `Move`;
  clear and direct-set outcomes use title `When`; refusals and warnings never use it (they use
  `notify` with `severity="warning"`, `markup=False`).

## 2. Source user story

- **US-5651.** As the owner, I change a task's due (and start) from a one-line strip with a date
  word (`d`, then `fri`, `+3d`, `jan 11`…). I read the result before Enter, linked tasks follow,
  and `w`/`W` move it a week later or earlier. A small date change no longer needs the full
  form. `Delete` still deletes.

## 3. High-level requirements

### HLR-5651 — the key seat: `d` is the when strip, `Delete` stays delete, `w`/`W` shift a week
- **Traceability:** US-5651 · PLAN-A A5 · VERDICT P3/D6 · I-S1-1.
- **Statement:** The system shall bind `d` to open the when strip for the selected task in every
  task view, bind `delete` alone to the shipped delete action with its confirmation unchanged,
  and bind `w` and `W` to move the selected task's dates one week later and earlier in those
  views, all through the one key seat (`KEYMAP`).
- **Validation:** `test` — the raw `KEYMAP`, the generated `TaskboardApp.BINDINGS`, the key bar
  and key presses through the pilot.
- **Numeric pass threshold:** all LLR-5651.n thresholds.
- **Acceptance test(s):** AT-5651, AT-5659.
- **Negative control:** restore `Key("d,delete", "d", "delete", …)`: pressing `d` on a selected
  task opens the delete confirmation instead of the strip → TC-6101 RED.

### HLR-5652 — the when strip is one docked line, not a modal
- **Traceability:** US-5651 · I-S1-1.
- **Statement:** The system shall open one one-line strip at the bottom of the main screen above
  the status bar and key bar on `d` when a task is selected, focused and empty, with no strip on
  `d` without a selection, and close it unchanged on `esc`.
- **Validation:** `test` — the pilot's widget tree, focus and board file bytes.
- **Numeric pass threshold:** all LLR-5652.n thresholds.
- **Acceptance test(s):** AT-5651, AT-5655.
- **Negative control:** open `TaskModal` or leave the strip unfocused on `d` → TC-6103 RED.

### HLR-5653 — one date parser and the `start`/`none` words
- **Traceability:** US-5651 · commission "One parser" · `dates.read_date_word`,
  `dates.refusal_notice`.
- **Statement:** The system shall read the strip's field word only through
  `dates.read_date_word`, select the due field by default and the start field by a leading
  `start` word, clear a field on `none`, show `dates.refusal_notice` in place for a refused
  word, and refuse in place an ordering conflict on a non-milestone and any `start` word on a
  milestone (including `start none`).
- **Validation:** `test` — the pure echo at layer 0; the strip's echo line through the pilot.
- **Numeric pass threshold:** all LLR-5653.n thresholds.
- **Acceptance test(s):** AT-5652, AT-5654.
- **Negative control:** accept `clear` as a clear word or skip `dates.read_date_word` for a
  date word → TC-6108 RED.

### HLR-5654 — the live echo before Enter
- **Traceability:** US-5651 · PLAN-A A5 · VERDICT P3 · I-S1-1 · LLR-5015.2–.6.
- **Statement:** The system shall show in the strip, before Enter and without touching the board,
  the exact echo of the typed text: the parsed field date with its signed working-day move, the
  pushes of linked tasks, the project's `ends A → B` when its finish changes, the clear/empty/
  unchanged forms, and a width cut ending in `…`.
- **Validation:** `test` — `strip.echo_due` at layer 0 (including board byte-identity); the
  echo line through the pilot.
- **Numeric pass threshold:** all LLR-5654.n thresholds.
- **Acceptance test(s):** AT-5652, AT-5657.
- **Negative control:** apply the plan while echoing so the task's dates change before Enter →
  TC-6117 RED.

### HLR-5655 — Enter commits through the cascade, keeps or clears cleanly, and refuses in place
- **Traceability:** US-5651 · commission incS1 · VERDICT D6 · HLR-604 · I-S3-1.
- **Statement:** The system shall commit a resolved date change on Enter through the cascade for
  the resolved mode with one undo entry, write a today-date on an absent field directly with
  one undo entry, clear a stored date on `none` with one undo entry, close the strip unchanged
  on an empty/unchanged text, and keep the strip open doing nothing when its echo is a refusal.
- **Validation:** `test` — the app through the pilot; the board file and undo stack; the move
  outcome through the one outcome seat.
- **Numeric pass threshold:** all LLR-5655.n thresholds.
- **Acceptance test(s):** AT-5653, AT-5654, AT-5655.
- **Negative control:** apply a strip date change directly without the cascade (no linked task
  moves, no cascade undo entry) → TC-6119 RED.

### HLR-5656 — `w`/`W` move the selected task's dates one week later/earlier through the cascade
- **Traceability:** US-5651 · PLAN-A A5 (A4's `apply_plan` note).
- **Statement:** The system shall move each readable date of the selected task seven calendar
  days later on `w` and seven calendar days earlier on `W` through the same cascade, with one
  undo entry and the shipped move outcome with `u undo`, and refuse with
  `A week shift needs a task with dates.` when there is no selected dated task.
- **Validation:** `test` — the app through the pilot; the board file, undo stack and outcome.
- **Numeric pass threshold:** all LLR-5656.n thresholds.
- **Acceptance test(s):** AT-5656.
- **Negative control:** move seven working days instead of seven calendar days, or move only
  the due and leave the start → TC-6124 RED.

### HLR-5657 — hostile typed input is cleaned and bounded
- **Traceability:** US-5651 · commission "Hostile input" and "Windows first".
- **Statement:** The system shall clean and bound typed and pasted strip text in the input
  subclass — replace CR, LF or CRLF with one space, apply `models.strip_controls`, collapse
  every whitespace run (tab included) to one space, strip outer whitespace, cut to
  `STRIP_MAX_CHARS` (`examples.json strip_max_chars`) — and show the refusal notice in place,
  with Enter doing nothing, for a character outside printable ASCII (an IME composition) or a
  date word outside the 20-year bound.
- **Validation:** `test` — the cleaning rule and echo at layer 0; pasted/keyed input through
  the pilot.
- **Numeric pass threshold:** all LLR-5657.n thresholds.
- **Acceptance test(s):** AT-5657.
- **Negative control:** keep a pasted CRLF as a line break or keep a 250-character paste in
  the input → TC-6127 / TC-6129 RED.

### HLR-5658 — `models.apply_plan` writes a start on a task that had none (FIXED 7)
- **Traceability:** commission incS1 (FIXED 7) · PLAN-A A5 `models.py` line · LLR-604.1.
- **Statement:** The system shall write a planned start date onto a task whose stored
  `start_date` is None (and still write a planned due), leaving every other field untouched and
  skipping a task that vanished since the plan.
- **Validation:** `test` — `models.plan_move` + `models.apply_plan` at layer 0; also through
  the strip's `start` word on a task with no start.
- **Numeric pass threshold:** all LLR-5658.n thresholds.
- **Acceptance test(s):** AT-5658.
- **Negative control:** restore `if t.start_date is not None and s:` → the applied start stays
  None (`examples.json fixed7.base_applied.start_date`) → TC-6132 RED.

### HLR-5659 — Windows key delivery in the one-line input and on the main screen
- **Traceability:** US-5651 · commission "Windows first" · Textual 8.2.8 Windows driver.
- **Statement:** The system shall deliver `d`, `w`, `W` as text into the focused strip input on
  Windows Terminal without firing a main-screen action, close the strip on `esc` without firing
  the view's focus-exit, submit it on `enter`, keep `Delete` deleting on the main screen, and
  while the strip is mounted block Textual focus traversal (`focus_next`, `focus_previous`,
  `tab`, `shift+tab`) so focus stays on the strip.
- **Validation:** `test` — the pilot with the terminal key names; a Windows CI run; the
  recorded Textual source evidence in §8.
- **Numeric pass threshold:** all LLR-5659.n thresholds.
- **Acceptance test(s):** AT-5659.
- **Negative control:** let the app's `d`/`w`/`W` or `enter` binding act while the Input has
  focus, or let `focus_next` move focus off the strip on Tab → TC-6133 / TC-6135 /
  TC-6137 RED.

## 4. Low-level requirements

### 4.1 The key seat (HLR-5651)

- **LLR-5651.1 — Ubiquitous.** The system shall bind the key `delete` alone to the delete
  action, shown `del` with label `Del` in the `task` group and `primary=True`, with no delete
  alias on `d`, and pressing `delete` shall keep the shipped delete confirmation.
  - Threshold: `KEYMAP` has one row `keys == "delete"`, `show == "del"`,
    `action == "delete"`; `delete` on a selected task opens the confirmation
    `Delete '<title>'?`, while `d` does not open it; 2/2.
  - *NC:* restore `Key("d,delete", "d", "delete", "Del", …)` → pressing `d` opens the delete
    confirmation instead of the strip: RED. (TC-6101)
- **LLR-5651.2 — Ubiquitous.** The system shall declare in `KEYMAP` the row for `d` (`show` `d`,
    action opens the when strip, label `Due`, `task` group, `primary=True`) and the rows for
    `w` (`show` `w`, action moves a week later, label `Week later`, `task` group) and `W`
    (action moves a week earlier, label `Week earlier`), scoped to the six task views, and the
    key bar shall show each in those views and in no other view.
  - Threshold: the three rows exist in the raw `KEYMAP` with their `views` tuple and no other
    view shows them through `fit_bar(400, view)`, while the six task views show them; 4/4.
  - *NC:* leave `w` or `W` unscoped (shown in `setup`/`flow`) or omit its row → the bar/seat
    law fails: RED. (TC-6102)

### 4.2 The strip surface (HLR-5652)

- **LLR-5652.1 — Event.** When `d` is pressed on the main screen with a task selected, the
  system shall open one when strip for that task: a one-line input docked at the bottom of the
  main screen above the status bar and key bar, never a modal, empty and focused with the
  cursor at its end, with no other strip mounted.
  - Threshold: pilot at 118×30 on a board with a selected task, `d` → one `Input` for the strip
    focused, value `""`, the board still rendered, no modal screen on the stack; a second `d`
    is typed into the input (no second strip); 2/2.
  - *NC:* open `TaskModal` on `d`, or leave the strip without focus, or open a second strip on
    a second `d`: RED. (TC-6103)
- **LLR-5652.2 — If no task is selected when `d` is pressed, then the system shall open no
  strip and change nothing.**
  - Threshold: empty selection (`selected_task_id` None on a board with tasks, and an empty
    board), `d` → no strip in the tree, board file byte-identical, no outcome; 2/2.
  - *NC:* open the strip with `task_or_none` None → a strip appears: RED. (TC-6104)
- **LLR-5652.3 — Event.** When `esc` is pressed while the strip has focus, the system shall
  close the strip, clear its text, return focus to the board and leave the task, selection and
  board file unchanged.
  - Threshold: `d`, type `fri`, `esc` → strip gone, focus back on the board, task dates and
    board file bytes as before, no undo entry; the same after typing `none`; 2/2.
  - *NC:* let `esc` close but keep the typed change or leave the strip mounted: RED. (TC-6105)
- **LLR-5652.4 — Event.** When the strip closes (`esc`, or an Enter that commits or changes
  nothing), the system shall re-render the board for the viewport's restored height, so that
  the board fills the rows the strip used as it filled them before the strip opened.
  *(Added at the batch end, R-BE-2, 2026-12-17: no clause stated that the board returns.)*
  - Threshold: pilot at 194×29 and 80×24 on the incS1 fixture board with `t-design` selected,
    on the kanban and the gantt, four arms — `d`·`esc`, `d`·empty Enter, `d`·`fri`·Enter and
    `a`·`esc` (the incS2 add strip closes through the same `_close_when_strip`) — 16 arms.
    Right after the close, with no further key: every `#viewport` row that is blank was blank in
    the frame before the strip opened, and the `#viewport` rows equal that frame (no-change
    arms) or the frame the next `refresh_view` draws (the commit arm); 32/32.
  - *NC:* remove the strip without re-rendering the board (the board stays rendered for the
    viewport the strip shrank) → blank rows between the last board row and the status line,
    e.g. rows 21, 22 and 25 at 194×29 on the kanban after `d`·`esc`: RED.
    (`tests/test_when_strip_app.py::test_R_BE_2_LLR_5652_4_the_board_fills_the_strip_rows_on_close`)

### 4.3 Reading the typed text (HLR-5653)

- **LLR-5653.1 — Ubiquitous.** The system shall read a strip field word only through
  `dates.read_date_word(word, today)`, with no second date parser, and shall never pass the
  clear word `none` to that parser.
  - Threshold: `examples.json date_words` — `fri`, `+3d`, `+2w`, `jan 11`, `eom`, `today`,
    `tomorrow`, `2026-12-18`, `friday` and `dec 25` each resolve to the `date` and `md` values
    in `date_words`; a spy on `dates.read_date_word` sees every date word and no `none`;
    10/10 words and 2/2 spy checks (all date words read through the parser; `none` never
    passed to it).
  - *NC:* add a second parser accepting `next fri` (outside `read_date_word`) → the spy misses
    it and the word resolves: RED. (TC-6106)
- **LLR-5653.2 — Event.** When the cleaned text is a plain date word, the system shall read it
  as the due field; when its first whitespace-separated word is `start` (any case) followed by
  non-empty text, the system shall read the remainder as the start field; a bare `start` shall
  be read as a due word.
  - Threshold: `fri` changes the due preview (`echo.due_fri.text`); `start fri` on the
    start-side task previews `echo.start_fri.text`; `START fri` previews the same start
    change; `start  jan 11` targets the start field; `start` alone yields the due refusal
    `echo.start_alone.text`; 5/5.
  - *NC:* match `start` in lower case only → `START fri` is refused as a due word: RED.
    (TC-6107)
- **LLR-5653.3 — Event.** When the cleaned text is `none` (any case, outer spaces ignored), the
  system shall resolve to clear the selected field (`none` clears due, `start none` clears
  start); other words (`clear`, `no date`) shall not be clear words and shall be refused.
  - Threshold: `none` on the due task previews `echo.due_clear.text`; `None` previews the same;
    `start none` previews `echo.start_clear.text`; `clear` yields the refusal
    `echo.clear_word_refused.text`; 4/4.
  - *NC:* accept `clear` as a clear word → the due change resolves instead of refusing: RED.
    (TC-6108)
- **LLR-5653.4 — If `dates.read_date_word` raises `DateWordError` for the field word, then the
  system shall show `dates.refusal_notice(field, word)` in place in the strip and leave Enter
  with no effect.**
  - Threshold: `blob` on due shows `echo.refused.text`; `start blob` shows
    `echo.refused_start.text`; no outcome toast is shown and Enter changes nothing; 2/2.
  - *NC:* show a hand-written refusal or a toast instead of `dates.refusal_notice` → the text
    differs: RED. (TC-6109)
- **LLR-5653.5 — If a resolved due is before the task's stored start or a resolved start is
  after its stored due, and the task is not a milestone, then the system shall show the
  ordering refusal in place and leave Enter with no effect; the ordering check is skipped for
  a milestone and applies to due words only on a non-milestone.**
  - Threshold: due word resolving before the stored start shows `ordering.due_before_start`;
    start word resolving after the stored due shows `ordering.start_after_due`; 2/2.
  - *NC:* commit the crossing date or omit the ordering refusal → RED. (TC-6110)
- **LLR-5653.6 — If the `start` word (any word, including `none`) is typed for a milestone,
  then the system shall show the milestone start refusal in place and leave Enter with no
  effect, before empty/clear/date handling.**
  - Threshold: `start fri` on a milestone shows `echo.milestone_start.text` and `start none`
    on a milestone shows `echo.milestone_start_none.text` and `ordering.milestone_start_none`,
    no board change; 2/2.
  - *NC:* treat the `start` word as a due word on a milestone, or let `start none` clear the
    milestone's start → the milestone moves or loses its start: RED. (TC-6111)
- **LLR-5653.7 — Event.** When the cleaned text is empty, or its date equals the stored date in
  that field, or `none` names an already-absent field, the system shall resolve to no change
  and show the empty/unchanged echo in place.
  - Threshold: empty on the due task shows `echo.empty.text`; the stored ISO due shows
    `echo.unchanged.text`; `none` on a task with no due shows `echo.clear_absent.text`; 3/3.
  - *NC:* treat an empty strip as `none` → the clear resolves and Enter would clear: RED.
    (TC-6112)

### 4.4 The live echo (HLR-5654)

- **LLR-5654.1 — Event.** When the strip text resolves to a change, the system shall show the
  change echo `<field> of <title>: <old> → <new> (<±N> wd)<push><ends> · ↵ sets it` before
  Enter, exact to the computed example.
  - Threshold: `fri` on the due task shows `echo.due_fri.text`; `+3d` shows
    `echo.due_plus3d.text`; `start fri` on the start-side task shows `echo.start_fri.text`;
    `today` on the undated task shows `echo.direct_due_today.text`; 4/4.
  - *NC:* omit the parsed date, the signed working-day delta or the tail ` · ↵ sets it` → the
    text differs from the computed example: RED. (TC-6113)
- **LLR-5654.2 — State.** While a change echo is shown, the system shall include the push
  clause: ` · pushes nothing` when no linked task moves, or ` · pushes <names>` with the moved
  linked tasks' titles in cascade order, the first three joined `, ` and ` and <K> more` when
  more than three move.
  - Threshold: `echo.start_fri.text` has `pushes nothing`; `echo.due_fri.text` names the three
    linked titles; `echo.four_pushes.text` names three and ` and 1 more`; 3/3.
  - *NC:* omit the push clause or print only the count → differs from those computed texts:
    RED. (TC-6114)
- **LLR-5654.3 — State.** While a change or clear echo is shown for a task in a project whose
  plan finish changes, the system shall include ` · ends <before> → <after>` (each `<Mon D>` or
  `no due`), and omit the clause when the finish is unchanged or the task has no project.
  - Threshold: `echo.due_fri.text` carries the ` · ends ` clause and matches
    `echo.due_fri.text`; `echo.due_clear.text` carries `ends … → no due`; `echo.start_fri.text`
    and `echo.direct_due_today.text` carry no ` · ends ` clause; 4/4.
  - *NC:* always print an ends clause (or use `project_over`) → the four texts differ from the
    examples: RED. (TC-6115)
- **LLR-5654.4 — Event.** When the strip text resolves to clear, the system shall show the
  clear echo `<field> of <title>: <old> → none · pushes nothing<ends> · ↵ clears it`.
  - Threshold: `none` on the due task shows `echo.due_clear.text`; `start none` shows
    `echo.start_clear.text`; 2/2.
  - *NC:* show the clear as a set (`→ <date>`) or omit ` · ↵ clears it` → RED. (TC-6116)
- **LLR-5654.5 — State.** While the system computes an echo for any text, it shall leave the
  board's tasks and projects, their date fields and the board file byte-identical.
  - Threshold: for each of the three representative echoes `due_fri`, `start_fri` and
    `due_clear`, the board snapshot (tasks, projects, settings) is identical before and after
    the echo, and a pilot typing `fri` then `start fri` in the strip leaves the board file
    bytes identical; 4/4 (the script's `echo()` helper also asserts it for every echo it
    computes).
  - *NC:* call `models.apply_plan` while computing the echo → the task dates change before
    Enter: RED. (TC-6117)
- **LLR-5654.6 — If the echo line is wider than the strip's actual content width, then the
  system shall cut it to that width with `…` as its last cell in a one-row markup-inert
  `Static` (height 1, `no_wrap`, no horizontal padding) fed only Rich `Text(Echo.text)`.**
  - Threshold: at width `echo.long_cut_118.width` the echo equals `echo.long_cut_118.cut`; at
    width `echo.long_cut_80.width` it equals `echo.long_cut_80.cut`; a task title
    `[b]x[/b]` renders literally in the echo line (no style, no action); 3/3.
  - *NC:* draw the whole echo line uncut → its width exceeds the screen width; or pass the
    echo through the markup parser → `[b]x[/b]` is styled: RED. (TC-6118)

### 4.5 Enter: commit, clear and no-change (HLR-5655)

- **LLR-5655.1 — Event.** When Enter is pressed while the echo is a cascade change, the system
  shall commit through the shipped cascade for the resolved mode (`_apply_cascade`): apply the
  plan, push ONE undo entry carrying every moved task's prior dates, save (atomically when
  more than one task moves), refresh, close the strip, and show the move outcome at the one
  outcome seat with `u undo`; one `u` shall restore every moved date.
  - Threshold: `d` + `fri` on the due task + Enter → dates equal `echo.due_fri.moved`, outcome
    equals `toasts.due_fri_118` (title `Move`), strip closed, undo stack +1, one `u` restores
    all moved dates; `start fri` on the start-side task → `echo.start_fri.moved` and
    `toasts.start_fri_118`; the preview's `WhenPlan` equals `echo.due_fri.plan` and the
    committed `sd`/`dd` match it; 2/2.
  - *NC:* write the due directly without the cascade (linked tasks do not move, no cascade
    undo entry) → the moved map is not `echo.due_fri.moved`: RED. (TC-6119)
- **LLR-5655.2 — Event.** When Enter is pressed on a resolved date that differs from an absent
  field but has zero delta (the date `today`), the system shall take the pre-mutation snapshot,
  write that date directly, move no linked task, push that ONE undo entry restoring the task's
  dates, save, refresh, close the strip and show the direct-set outcome.
  - Threshold: `today` on the undated task's due → due stored as the resolved date, no other
    task moves, outcome `toasts.direct_due_today` (title `When`), the pushed snapshot holds the
    pre-commit pair (`Write notes` start/due both `None`), one `u` restores `None`; `start
    today` → start stored, outcome `toasts.direct_start_today`; the preview plan equals
    `echo.direct_due_today.plan`; 2/2.
  - *NC:* call `plan_move` with delta 0 and rely on `apply_plan` alone → the date is not
    written: RED. (TC-6120)
- **LLR-5655.3 — Event.** When Enter is pressed on `none` clearing a stored date, the system
  shall take the pre-mutation snapshot, clear only that field, leave the other date and every
  other task unchanged, push that ONE undo entry restoring the task's dates, save, refresh,
  close the strip and show the clear outcome with `u undo`; one `u` restores the date.
  - Threshold: `none` on a due task → due None, start unchanged, outcome `toasts.clear_due`
    (title `When`), the pushed snapshot holds the pre-commit pair (`Send invoice` due
    `2026-12-30`), one `u` restores the stored due; `start none` → start None, due unchanged,
    outcome `toasts.clear_start`; the preview plan equals `echo.due_clear.plan`; 2/2.
  - *NC:* clear both dates (or leave the due and only close the strip) → RED. (TC-6121)
- **LLR-5655.4 — Event.** When Enter is pressed while the echo is a no-change (empty,
  unchanged date, or clearing an absent field), the system shall close the strip, change
  nothing and write no board file.
  - Threshold: empty Enter, same-date Enter and `none` on an undated field each close the strip
    with the board file byte-identical and the undo stack unchanged; 3/3.
  - *NC:* let an empty Enter clear the due → the board file changes: RED. (TC-6122)
- **LLR-5655.5 — Event.** When Enter is pressed while the echo is a refusal (parser, ordering
  or milestone), the system shall keep the strip open, change nothing, write no board file and
  show no move outcome.
  - Threshold: `blob`, `start blob`, the due-before-start word and `start fri` on a milestone,
    each followed by Enter → strip still mounted and focused, board file byte-identical, no
    `Move`/outcome notice; 4/4.
  - *NC:* close the strip or commit on a refused echo → RED. (TC-6123)
- **LLR-5655.6 — If the board save fails (`OSError`, `PermissionError` included) when Enter
  commits a strip cascade, direct-set or clear, then the system shall restore the board in
  memory to its pre-commit dates, leave the undo stack unchanged, show the warning notice
  `Could not save the board: <reason>` with markup off (title `When`), keep the strip open and
  focused, and never raise out of the input handler.**
  - Threshold: direct-set (`today` on the undated task), clear (`none` on the clearable task),
    single-task cascade (`fri` on the undated task) and multi-task cascade (`fri` on the design
    task) with `Board.save`/`Board.save_atomic` raising `PermissionError(13, "Permission
    denied")` → task dates, undo stack and board file bytes are unchanged; the strip remains
    mounted; a `warning` notice with `markup=False` names the reason; no ` · u undo` outcome
    appears; 4/4 (TC-6138, TC-6139, TC-6140).
  - *NC:* drop the rollback on the cascade path → the moved dates stay in memory and the undo
    entry remains after the failed write: RED. (TC-6140)

### 4.6 The week shift (HLR-5656)

- **LLR-5656.1 — Event.** When `w` is pressed on a selected task with at least one readable
  start or due date, the system shall move each date the task has seven calendar days later
  through the cascade for the resolved mode (a milestone's start and due moving together, and
  no date invented for an absent field), push ONE undo entry, save, refresh and show the move
  outcome with `u undo`; one `u` restores every moved date.
  - Threshold: on the both-dates task, dates equal `week.week_later.moved` and outcome
    `week.week_later.toast_118`; on the due-only task, the due moves and start stays None
    (`week.week_later_dueonly.moved`, outcome `toast_118`); on the start-only task, start
    moves and due stays None (`week.week_later_startonly`); on the milestone, start equals due
    (`week.week_later_milestone`); one `u` restores; 4/4.
  - *NC:* move seven working days instead of seven calendar days, or move only the due on the
    both-dates task → the moved map differs from `week.week_later.moved`: RED. (TC-6124)
- **LLR-5656.2 — Event.** When `W` is pressed on a selected task with at least one readable
  date, the system shall move each date the task has seven calendar days earlier through the
  cascade for the resolved mode, push ONE undo entry, save, refresh and show the move outcome
  with `u undo`.
  - Threshold: on the both-dates task, dates equal `week.week_earlier.moved` and outcome
    `week.week_earlier.toast_118`; one `u` restores the prior dates; 1/1.
  - *NC:* shift later instead of earlier (or pull dependents on an earlier move) → the moved
    map differs: RED. (TC-6125)
- **LLR-5656.3 — If `w` or `W` is pressed with no task selected or with a selected task that
  has no readable start or due date, then the system shall change nothing, write no board file,
  and show the warning notice `A week shift needs a task with dates.` with markup off.**
  - Threshold: `w` with no selection, `w` on an undated selected task, and `W` on that task
    each show the text of `week.refusal` as a warning notice, leave the board file
    byte-identical and add no undo entry; 3/3.
  - *NC:* open the strip or stay silent on an undated task → no warning notice is shown: RED.
    (TC-6126)
- **LLR-5656.4 — If the selected task is a milestone whose only stored date is a start (due
  None), then the system shall treat that one date as its due: `w`/`W` move it seven calendar
  days later/earlier with start equal to due (never a second, different date), a due word
  resolving to that same date reports `(unchanged)` and Enter keeps the stored fields, and a
  due word resolving to another date moves the one date with start equal to due.**
  - Threshold: a milestone with start `2026-12-18` and due None: `w` → `('2026-12-25',
    '2026-12-25')` and one undo entry; `W` from the original → `('2026-12-11', '2026-12-11')`;
    `d` + `fri` paints `due of <title>: Dec 18 (unchanged) · ↵ keeps it` and Enter leaves
    `('2026-12-18', None)`, bytes and undo stack unchanged; `d` + `mon` (Dec 14) commits
    `('2026-12-14', '2026-12-14')` and one `u` restores `('2026-12-18', None)`; 4/4.
  - *NC:* keep `plan_move` with `start_delta = due_delta` while due is None → `w` reports
    `+0 wd` with no move and `d fri` invents a due with start unequal to due: RED.
    (TC-6177)

### 4.7 Hostile typed input (HLR-5657)

- **LLR-5657.1 — If the cleaned text is longer than `STRIP_MAX_CHARS` characters, then the
  system shall keep only its first `STRIP_MAX_CHARS` characters and no more.**
  - Threshold: a raw paste of `hostile.long.raw_len` characters is held as
    `hostile.long.cleaned_len` characters (the `examples.json strip_max_chars` value) and its
    echo is `hostile.long.echo.text` (the short refusal notice); 1/1.
  - *NC:* keep all 250 characters in the input → the value length exceeds `STRIP_MAX_CHARS`:
    RED. (TC-6127)
- **LLR-5657.2 — If typed or pasted text holds a control character other than a line break,
  then the system shall insert and read the text with every control character removed by
  `models.strip_controls` and whitespace runs (tab included) collapsed to one space.**
  - Threshold: `fri` followed by BEL and `fri` followed by tab each clean to `fri`
    (`hostile.control.cleaned`, `hostile.control_tab.cleaned`) and echo `echo.due_fri.text`;
    2/2.
  - *NC:* keep the BEL in the text → `read_date_word` refuses control text and the echo differs
    from `echo.due_fri.text`: RED. (TC-6128)
- **LLR-5657.3 — If typed or pasted text holds CRLF, LF or CR, then the system shall read
  each line break as one space and apply the shared rule (`models.strip_controls`,
  whitespace runs collapsed with tab as whitespace, outer whitespace stripped, cut to
  `STRIP_MAX_CHARS`), so no line break survives.**
  - Threshold: `fri\r\njunk`, `fri\njunk` and `fri\rjunk` each clean to `fri junk`
    (`hostile.crlf.cleaned`, `hostile.lf.cleaned`, `hostile.cr.cleaned`) and echo
    `hostile.crlf.echo.text` (the refusal of `fri junk`: `ok` false, Enter does nothing); 3/3.
  - *NC:* take only the first line (`fri`) or insert the newline (or refuse the whole paste)
    → the text is not `fri junk` or the echo is not `hostile.crlf.echo.text`: RED. (TC-6129)
- **LLR-5657.4 — If typed text holds a character outside printable ASCII (an IME composition
  or an accented letter), then the system shall show the refusal notice in place and leave
  Enter with no effect.**
  - Threshold: `mañana` shows `hostile.ime.echo.text` (the `dates.refusal_notice` full notice
    from `hostile.ime.refusal`) and Enter changes nothing; 1/1.
  - *NC:* strip the accent or accept the composed text as a date word → the refusal is not
    shown: RED. (TC-6130)
- **LLR-5657.5 — If a date word names a day outside the 20-year bound, then the system shall
  show the refusal notice in place and leave Enter with no effect.**
  - Threshold: `+9999d` shows `hostile.out_of_range.echo.text` (the full refusal notice from
    `hostile.out_of_range.refusal`) and Enter changes nothing; 1/1.
  - *NC:* accept a date outside the bound or overflow the date arithmetic → RED. (TC-6131)

### 4.8 FIXED 7: `apply_plan` writes a missing start (HLR-5658)

- **LLR-5658.1 — Event.** When `models.apply_plan` applies a plan whose moved entry holds a
  start date for a task whose stored `start_date` is None, the system shall write that start
  as its ISO date and write the planned due when the plan holds one, leaving every other field
  unchanged and skipping a task that is no longer on the board.
  - Threshold: the `fixed7` board (start None, due `fixed7.before.due_date`), `plan_move` with
    a start delta yields `fixed7.plan`, and after `apply_plan` the task's dates equal
    `fixed7.fixed_expected`; a vanished task stays skipped; 2/2 (writes the start; skips the
    vanished task).
  - *NC:* restore `if t.start_date is not None and s:` → the applied start is
    `fixed7.base_applied.start_date` (None), not `fixed7.fixed_expected.start_date`: RED.
    (TC-6132)

### 4.9 Windows key delivery (HLR-5659)

- **LLR-5659.1 — Event.** When `d`, `w` or `W` is pressed while the strip input has focus, the
  system shall insert that printable character into the strip text and run no main-screen
  action for it.
  - Threshold: with the strip focused, pressing `d`, `w` and `W` appends those characters to
    the input value and leaves the board selection and task dates unchanged; 3/3.
  - *NC:* let the app's `d`/`w`/`W` bindings act while the Input has focus → the strip/second
    action fires: RED. (TC-6133)
- **LLR-5659.2 — Event.** When `esc` is pressed while the strip has focus, the system shall
  close the strip without running the active view's focus-exit action.
  - Threshold: on the gantt and on the kanban, strip open with focus, `esc` → strip closed,
    focus state unchanged (no `Focus off`/focus-exit effect), board unchanged; 2/2.
  - *NC:* let the key seat's `escape` focus-exit binding beat the strip → the strip stays
    open or focus-exit runs: RED. (TC-6134)
- **LLR-5659.3 — Event.** When `enter` is pressed while the strip has focus, the system shall
  submit the strip through the one-line input's submit event (including Textual's `ctrl+m`
  alias) and apply the Enter rules of HLR-5655, not the main-screen details action.
  - Threshold: `d` + `fri` + `enter` commits the cue and opens no `TaskDetails`; the same with
    `ctrl+m`; 2/2.
  - *NC:* let the app's `enter` details action fire instead → `TaskDetails` opens and the
    date is unchanged: RED. (TC-6135)
- **LLR-5659.4 — Event.** When `delete` is pressed on the main screen with a task selected, the
  system shall open the shipped delete confirmation, and `d` on the same task shall open the
  when strip instead of deleting.
  - Threshold: `delete` opens `Delete '<title>'?`; `d` opens the strip with no confirmation;
    2/2.
  - *NC:* restore `d` as a delete alias → `d` opens the confirmation: RED. (TC-6136)
- **LLR-5659.5 — State.** While a WhenStrip is mounted, the system shall block Textual focus
  traversal (`focus_next`, `focus_previous`, `tab`, `shift+tab`) in `check_action` and on the
  strip so focus stays on the strip input, only strip keys act, and `escape` still closes it.
  - Threshold: strip open and focused on gantt, agenda and chainmap (where no seat `tab` row
    exists), press `tab` then `shift+tab` → focus stays on the strip `Input`, strip still
    mounted, board unchanged; `escape` then closes the strip; 3/3.
  - *NC:* let `App.focus_next` move focus to another focusable widget (e.g. an `OptionList`)
    → focus leaves the strip and `escape` no longer closes it: RED. (TC-6137)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path` (the suite's
`tests/conftest.py` points `Path.home()` at a temporary folder), pressing real keys. The app's
clock date is frozen to `examples.json today` the way the working-day suite freezes
`models`/`app`/`views`/`modals` `date`; the fixture board's settings carry
`{"calendar": {"weekend": [5, 6], "countries": []}}` so no national holiday moves a threshold.
The strip input is located through the widget tree (I-S1-1: one `Input` in the strip widget)
and its echo through the strip's echo text; `Delete` is pressed as the key `delete`.

- **AT-5651** — `d` opens the strip, `Delete` deletes. A board with a selected task; `d` opens
  one focused empty one-line input docked at the bottom above `#statusbar`, no `ModalScreen`,
  and the key bar in the task views shows `d Due`, `w`, `W` and `del`; `esc` closes unchanged;
  `delete` opens the delete confirmation for the selected task (`n` cancels, `y` deletes); `d`
  opens the strip and never the confirmation.
  - Covers HLR-5651, HLR-5652, LLR-5651.1, LLR-5651.2, LLR-5652.1, LLR-5652.3.
- **AT-5652** — the live echo before Enter. Select the due task; `d`, type `fri` → the echo line
  equals `echo.due_fri.text`, the task's dates and the board file bytes are unchanged; clear
  and type `+3d` → `echo.due_plus3d.text`; `esc` closes unchanged; on the start-only task,
  `start fri` → `echo.start_fri.text`; on the clearable task, `none` → `echo.due_clear.text`;
  erase the text → `echo.empty.text`.
  - Covers HLR-5653, HLR-5654, LLR-5653.1, LLR-5653.2, LLR-5653.3, LLR-5653.7, LLR-5654.1,
    LLR-5654.2, LLR-5654.3, LLR-5654.4, LLR-5654.5.
- **AT-5653** — Enter commits with one undo entry. At 118×30, `d` + `fri` on the due task +
  Enter → dates equal `echo.due_fri.moved`, the outcome equals `toasts.due_fri_118`, the strip
  closed and the undo stack holds one new entry; `u` restores every moved date. Repeat for
  `start fri` on the start-only task (`echo.start_fri.moved`, `toasts.start_fri_118`), `today`
  on the undated task (`toasts.direct_due_today`, `u` restores `None`), and `none` on the
  clearable task (`toasts.clear_due`, `u` restores the due).
  - Covers HLR-5655, LLR-5655.1, LLR-5655.2, LLR-5655.3.
- **AT-5654** — refusals shown in place and Enter does nothing. `d` + `blob` → echo
  `echo.refused.text`; Enter keeps the strip open, writes no board file and shows no outcome;
  `start blob` → `echo.refused_start.text`; a due before the start → `ordering.due_before_start`;
  a start after the due → `ordering.start_after_due`; `start fri` on a milestone →
  `echo.milestone_start.text`; `start none` on a milestone → `echo.milestone_start_none.text`;
  `esc` closes.
  - Covers LLR-5653.4, LLR-5653.5, LLR-5653.6, LLR-5655.5.
- **AT-5655** — no-change Enter closes unchanged. `d` + Enter on empty; `d` + the stored ISO
  date + Enter; `d` + `none` on an undated task + Enter → each closes the strip, leaves the
  board file byte-identical and adds no undo entry.
  - Covers LLR-5653.7 (Enter arm), LLR-5655.4, LLR-5652.3.
- **AT-5656** — `w` and `W` move a week through the cascade. `w` on the both-dates task → dates
  equal `week.week_later.moved`, outcome `week.week_later.toast_118`, one undo entry; `u`
  restores. `W` → `week.week_earlier.moved` and `week.week_earlier.toast_118`. On the due-only
  task `w` moves the due and keeps start None; on the start-only task it moves the start and
  keeps due None; on the milestone start equals due (`week.week_later_milestone`). With no
  selection or an undated task, `w`/`W` shows `week.refusal` as a warning notice and writes
  nothing.
  - Covers HLR-5656, LLR-5656.1, LLR-5656.2, LLR-5656.3 (and key rows from LLR-5651.2).
- **AT-5657** — hostile typed input. Paste a 250-character string → the input holds
  `strip_max_chars` (`STRIP_MAX_CHARS`) characters and the echo is `hostile.long.echo.text`;
  paste `fri\r\njunk` → the input holds `fri junk` and the echo is `hostile.crlf.echo.text`
  (`ok` false, Enter does nothing); type `fri\x07` and `fri\t` → `fri` and the same
  `echo.due_fri.text`; type `mañana` → `hostile.ime.echo.text`, Enter does nothing; type
  `+9999d` → `hostile.out_of_range.echo.text`, Enter does nothing; a task title `[b]x[/b]`
  renders literally in the echo line (no style, no action); `esc` closes.
  - Covers HLR-5657, LLR-5657.1, LLR-5657.2, LLR-5657.3, LLR-5657.4, LLR-5657.5 (and
    LLR-5654.6 markup-inert echo line).
- **AT-5658** — FIXED 7. At layer 0 `models.plan_move` + `models.apply_plan` on the `fixed7`
  board writes `fixed7.fixed_expected` (start and due) and skips a vanished task; through the
  strip, `start fri` on the undated task writes the start equal to `echo.start_on_empty.moved`
  with due None and one undo entry. The negative arm keeps the old `if t.start_date is not
  None` rule and reads `fixed7.base_applied.start_date` None.
  - Covers HLR-5658, LLR-5658.1.
- **AT-5659** — Windows key delivery in the one-line input. Focus the strip: pressing `d`,
  `w` and `W` inserts those characters and runs no board action; `esc` closes the strip on
  gantt and kanban without focus-exit; `enter` submits and commits without opening
  `TaskDetails` (and `ctrl+m` does the same); on gantt, agenda and chainmap pressing `tab`
  and `shift+tab` while the strip is focused keeps focus on the strip and does not mount or
  move any board action, and `esc` still closes it; on the main screen `delete` opens the
  delete confirmation while `d` opens the strip. The Textual source evidence is the §8 record.
  - Covers HLR-5659, LLR-5659.1, LLR-5659.2, LLR-5659.3, LLR-5659.4, LLR-5659.5.

## 6. Slice of functions to change (verified at file:line on this tree)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | strip.py | `Echo`, `WhenPlan`, `STRIP_MAX_CHARS`, `clean_line(raw)` (new) | new: `Echo(text, ok, plan)` (I-S1-1), `WhenPlan(kind, field, target_iso, sd, dd, old_iso)` commit payload (E3-S1-7), `STRIP_MAX_CHARS` (`strip_max_chars`), one shared cleaning rule — CR/LF/CRLF → one space, `models.strip_controls`, collapse whitespace runs (tab included), strip outer, cut to `STRIP_MAX_CHARS` (R-E2-1) | LLR-5654.1, LLR-5654.4, LLR-5655.1–.3, LLR-5657.1–.3 |
| 2 | strip.py | `parse_when(raw)` (new) | new: cleaned field/word parse — plain word due, leading `start` word start (case ignored, non-empty rest), `none` clear, bare `start` due word; returns `("empty"|"clear"|"date", field, word)` | LLR-5653.1–.3, LLR-5653.7, LLR-5657.1–.3 |
| 3 | strip.py | `echo_due(board, task_or_none, text, today) -> Echo` (new) | new pure preview: `dates.read_date_word` only, `dates.refusal_notice` only, `plan_move`/`resolve_mode`/`project_end` only; milestone `start` refusal immediately after `parse_when` (before empty/clear/date handling, so `start none` is refused), ordering refusal only on non-milestones, empty, unchanged, clear, direct-set and change texts; push and ends clauses; `ok`/`plan` (`WhenPlan`) per I-S1-1 computed with the same `today`/base rule; no writes | LLR-5653.1–.7, LLR-5654.1–.6, LLR-5657.4–.5, LLR-5658.1 |
| 4 | strip.py | `WhenStrip` and `WhenStripInput` widgets (new) | new: the one docked strip (`WhenStripInput` + echo `Static`), empty/focused on open, cursor at end; cleaning lives in the input subclass `WhenStripInput` on typed text, bracketed paste (`events.Paste` via `on_paste` override) and `ctrl+v` (R-E3-2), applying `clean_line`; echo line a one-row markup-inert `Static` (height 1, `no_wrap`, no horizontal padding) fed Rich `Text(Echo.text)`; priority `escape` cancel; `Input.Changed` → echo; `Input.Submitted` → commit; `on_resize` re-cuts echo to actual content width; one strip guard; shared base with overridable paste/hint/bindings hooks for incS2 | LLR-5652.1–.3, LLR-5654.6, LLR-5657.1–.4, LLR-5659.1–.3, LLR-5659.5 |
| 5 | keymap.py | `KEYMAP` delete row (`keymap.py:80`) | change `Key("d,delete", "d", "delete", "Del", primary=True, group="task")` to `Key("delete", "del", "delete", "Del", primary=True, group="task")` — no `d` delete alias | LLR-5651.1, LLR-5659.4 |
| 6 | keymap.py | `KEYMAP` new `d` row (beside line 80) | add `Key("d", "d", "due", "Due", primary=True, group="task", views=("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap"))` — `action_due` opens the strip | LLR-5651.2, LLR-5652.1 |
| 7 | keymap.py | `KEYMAP` new `w`/`W` rows (in the date group near line 109) | add `Key("w", "w", "week_later", "Week later", group="date", views=(the six task views))` and `Key("W", "W", "week_earlier", "Week earlier", group="date", views=(the six task views))` | LLR-5651.2, LLR-5656.1–.3, LLR-5659.1 |
| 8 | models.py | `apply_plan` (`models.py:2610`, guard `:2617`) | change `if t.start_date is not None and s:` to `if s:` so a planned start is written on a task whose stored `start_date` is None (FIXED 7); the due write and vanished-task skip stay | LLR-5658.1 |
| 9 | app.py | `TaskboardApp.compose` (`app.py:2933-2938`) | unchanged: yields `#viewport` and `#statusbar` only, no strip widget in the tree; the one strip is mounted on demand (unit 11), never a modal | LLR-5652.1, LLR-5652.3 |
| 10 | app.py | `TaskboardApp.check_action` (`app.py:2894-2931`) | while a strip is mounted, return `False` for every `SEAT_ACTIONS` action, the view focus/arrow/tab bindings, and Textual focus traversal (`focus_next`, `focus_previous`) so the strip's own `escape`/`enter` and the Input's printable keys are the only keys; no board action or focus move fires behind the strip (E3-S1-6) | LLR-5652.3, LLR-5659.1–.5 |
| 11 | app.py | `TaskboardApp.action_due` (new, beside `action_due_bump` `app.py:4363`) | new: guard no selected task (nothing opens), mount one `WhenStrip` between `#viewport` and `#statusbar` for the selected task empty/focused at end, paint the empty echo; set the strip's current task id | LLR-5651.2, LLR-5652.1–.2, LLR-5653.7 |
| 12 | app.py | strip callbacks `_on_when_changed`, `_on_when_submitted`, `_on_when_cancelled`, `_close_when_strip` (new, near `action_due`) | on change compute `strip.echo_due(self.board, task, text, date.today())` and update the echo cut to screen width; on submit commit only when `echo.ok` (per HLR-5655), else no-op/refusal; on cancel close unchanged and return focus to the board | LLR-5652.3, LLR-5653.2–.7, LLR-5654.1–.6, LLR-5655.1–.5, LLR-5659.1–.3 |
| 13 | app.py | `_commit_when` (new) and `_apply_cascade` (`app.py:4485-4507`) | new: dispatch on the `WhenPlan` payload (`kind` cascade/set/clear; field, target_iso, sd, dd, old_iso); for a cascade echo call `_apply_cascade(task, plan.sd, plan.dd)` (the one cascade seat: plan, snapshot, apply, one undo entry, save, refresh, move outcome); for a direct zero-delta set or a clear, take `snap = self._snapshot(task)` BEFORE touching `start_date`/`due_date`, mutate, append `snap`, save, refresh (E3-S1-2); no direct write for a cascade change; test asserts preview plan and committed dates match and the snapshot holds the pre-commit pair | LLR-5655.1–.3, LLR-5656.1–.2 |
| 14 | app.py | one outcome seat `_outcome(text, undo=True, title="Move")` (new; today `notify(message, title=title, markup=False)`) and `_apply_cascade`'s outcome line (`app.py:4507`) | route every strip/`w`/`W` outcome through one seat: it receives a message WITHOUT ` · u undo` and appends ` · u undo` when `undo` is true (R-E3-3); cascade move title `Move` (shipped tests unchanged), clear/direct title `When`; today `notify` exactly where incS3 will call `say_outcome(text, undo=undo)` (I-S3-1); refusals/warnings use `notify(..., severity="warning", markup=False)` outside the seat | LLR-5655.1–.3, LLR-5656.1–.3 |
| 15 | app.py | `TaskboardApp.action_week_later`, `TaskboardApp.action_week_earlier` (new, beside `action_due_bump` `app.py:4363`) | new: on selected task with a readable date, compute `sd`/`dd` (±7 for each present date; milestone ignores `sd`), call `_apply_cascade(task, sd, dd)`; with no selection or no date, change nothing, write nothing, show warning `A week shift needs a task with dates.` (`markup=False`) | LLR-5656.1–.3, LLR-5659.1 |
| 16 | app.py | `TaskboardApp.refresh_view` (`app.py:4701`) / strip repaint hook | leave the strip echo recomputed/cut to the new screen width when the view repaints while a strip is open (the strip's `on_resize` calls the same echo callback); board rendering untouched | LLR-5654.6 |

Merged-tree note: the working tree this increment ships on also carries the later increments'
source files `taskboard/modals.py` (incS2) and `taskboard/ribbon.py` (incS3); incS1 does not
change either file (the trace_check SLICE boundary is the batch base `3e5cfa0`).

**Count:** 16 slice units in 4 source files (`strip.py` new, `app.py`, `keymap.py`,
`models.py), inside the increment's budget of 4. `action_delete` (`app.py:5489`) is unchanged:
the shipped delete path and its `ConfirmModal` are kept; only the key seat's binding changes
(unit 5). `action_due_bump` (`app.py:4363`) is unchanged; `w`/`W` and the strip reuse
`_apply_cascade`. `models.plan_move`, `models.project_end`, `models.snapshot`, `models.restore`
and `_cascade_toast` are unchanged; `apply_plan` is the one-line FIXED 7 change (unit 8).
`_UNDO_FIELDS` already carries `start_date` and `due_date` (`app.py:4576-4578`), so the
single-task snapshot restores a clear or a direct set. `views._md` (via `models._md`) and
`views.clip`/`fit`/cell helpers are reused.

## 7. Counts

9 HLR (HLR-5651..5659), 39 LLR (LLR-5651.1..5659.5 plus LLR-5655.6 and LLR-5656.4), 9 AT
(AT-5651..5659), 41 TC (TC-6101..6140 and TC-6177; TC-6138..6139 included); 4 source files,
16 slice units.

## 8. Windows key delivery (Textual 8.2.8, venv source)

Interpreter/source checked at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual` (version 8.2.8).
Windows Terminal's console input is read by `drivers/win32.py`'s `EventMonitor`: `ReadConsoleInputW`
on `STD_INPUT_HANDLE`, console mode `ENABLE_VIRTUAL_TERMINAL_INPUT` (`win32.py:158-180`);
`bKeyDown` records' `uChar.UnicodeChar` are collected and fed to `XTermParser.feed`
(`win32.py:265-292`).

| key | reaches the app in the strip input on Windows Terminal? | evidence (Textual 8.2.8 source) | fallback key |
|---|---|---|---|
| `d` | yes, as the printable character `d` inserted into the strip; the main-screen `d` row does not fire while the Input has focus | `win32.py:270-292` collects `UnicodeChar` and feeds the parser; `_xterm_parser.py` yields a single-char `Key`; `widgets/_input.py:743-754` (`_on_key`) stops the event and inserts a printable character; `widgets/_input.py:498-510` (`check_consume_key`) tells `screen.py:426-435` to drop app bindings the Input consumes | none needed — the same character key on every terminal |
| `w` | yes, as printable `w` text in the strip; the app's `w` week-later row does not fire | same path as `d` (`win32.py:270-292`, `widgets/_input.py:743-754`, `_input.py:498-510`, `screen.py:426-435`) | none needed |
| `W` | yes, as printable `W` text in the strip (Shift+W delivers the uppercase `UnicodeChar`); the app's `W` week-earlier row does not fire | same path; Textual's `Key` keeps the uppercase character (`events.py:274-311` `Key.character`/`is_printable`) | `shift+w` is the same character; no other key |
| `esc` | yes, key name `escape`; Windows double-ESC (`\x1b\x1b`) is also mapped to `escape` | `win32.py` feeds U+001B; `_xterm_parser.py:233-236` emits `events.Key("escape", "\x1b")`; `_ansi_sequences.py:50-53` maps `\x1b` and `\x1b\x1b` (the Windows double press) to `Keys.Escape`; Input does not consume it (`check_consume_key` is printable-only); `keys.py:249-252` aliases `escape` with `ctrl+left_square_brace` | `ctrl+[` (`keys.py:249-252`, same U+001B sequence) |
| `enter` | yes, as `enter` (CR) and as `ctrl+m` alias; `Input` binds it to `action_submit` → `Input.Submitted` | Windows Enter delivers `\r` (U+000D) in `uChar.UnicodeChar`; `_ansi_sequences.py:22` maps `"\r"` to `Keys.Enter`; `widgets/_input.py:121` binds `enter` → `action_submit` at `:1106-1114` posting `Input.Submitted`; `keys.py:249-252` aliases `enter` with `ctrl+m`; keypad Enter also delivers `\r` | `ctrl+m` (same CR) |
| `delete` | yes on the main screen, as key name `delete`; not in the strip input (Delete there edits right, via the Input's own `delete` binding) | `_ansi_sequences.py:71` maps the VT delete sequence `\x1b[3~` to `Keys.Delete`; `keymap.py` binds `delete` after unit 5; `widgets/_input.py:160` binds `delete,ctrl+d` inside an Input to delete-right | none — `delete` is the only delete binding (`d` is removed as a delete alias; no second key is added) |
| paste (`ctrl+v` / bracketed paste) | yes; bracketed paste is enabled by the Windows driver; both paths are sanitized by the strip | `drivers/windows_driver.py:78-84,101` enables `\x1b[?2004h`; `_xterm_parser.py:201-211,266-268` turns a bracketed paste into `events.Paste`; `widgets/_input.py:756-764` (`_on_paste`) takes only `splitlines()[0]`, while `:1129-1133` (`action_paste`) inserts clipboard text raw — so the strip's input subclass must apply the one cleaning rule on both paths (LLR-5657.1–.3) | `shift+insert` where the terminal maps it to paste; same cleaning rule |

`d`, `w` and `W` are free keys in `KEYMAP` on this tree (the only `d` row is the delete row at
`keymap.py:80`; no `w`/`W` row exists). Linux/kitty and herdr use the same Textual key names
(`d`, `w`, `W`, `escape`, `enter`, `delete`); no layout-specific shifted key is required for
`w`/`W` beyond the standard letter case.

## 9. Amended or superseded canon requirements

- **HLR-604 — amended.** Its trigger list says a date move happens "by the +/- bump or by saving
  dates in the editor"; it now also happens by Enter in the when strip (`d`) and by `w`/`W`
  (LLR-5655.1–.3, LLR-5656.1–.2). The cascade semantics, modes, atomic save rule and ONE undo
  entry are unchanged; `plan_move`/`apply_plan`/`restore` stay the one path. Reason: the two
  new move surfaces must route through the one cascade, and the strip's `start` word relies on
  the FIXED 7 `apply_plan` write.
- **LLR-604.2 — reused, not amended.** Its toast ladder is the outcome that `w`/`W` and the
  strip's cascade commit show (`_cascade_toast`); no text changes, and the new LLRs cite the
  computed `toasts`/`week` examples. Reason: one move message grammar.
- **HLR-5015 / LLR-5015.2–.4/.6 — reused, not amended.** The strip echo's ` · ends A → B`
  clause uses the same `project_end` before/after rule and the same `<Mon D>`/`no due` wording
  before Enter (LLR-5654.3). Reason: one plan-finish wording.
- **HLR-1103 / LLR-1103.1 — unchanged.** Clearing a date or writing a today-date on an absent
  field pushes one `_snapshot(task)` entry, so `action_undo`'s existing single-task branch
  restores it with the shipped notification; no new undo wording is introduced.
- **HLR-5122 / LLR-5122.1–.4 — unchanged.** `+`/`-` still bump by one working day; `w`/`W` are
  new keys with their own requirements (seven calendar days).
- **One outcome seat — R-E3-3.** `_outcome(text, undo=True, title="Move")` receives the
  message without ` · u undo` and appends it when `undo` is true; cascade move outcomes keep
  title `Move` (so shipped `Move` toast tests stay unchanged) and clear/direct-set outcomes
  use title `When`; incS3 replaces `_outcome`'s body with `say_outcome(text, undo=undo)` and
  incS2 calls `_outcome` only.
- **incS3 key bar fixture — cross-increment re-baseline (E3-S1-5).** incS3's LLR-5679.1,
  LLR-5671.5 and AT-5679 copy `keybar.primary`/`keybar.more` computed from the pre-incS1
  KEYMAP. incS1 adds `d Due`, renames delete to `del`, and adds `w`/`W` in the date group, so
  incS3's key-bar fixture and threshold must be regenerated against the post-incS1 KEYMAP (or
  its LLR-5679.1 wording changed from "shipped" to "current seat"); whichever increment merges
  second applies it (recorded in `steps.log`).
- **No `REQUIREMENTS.md` row pins the `d,delete` binding or the `d` key.** The pins that do
  are `tests/test_keymap.py:123-127` (`"d,delete" in bound`) and `:421` (README key table
  spelling `"d,delete": "d"`), README.md:159 (`d / Delete` row), and the shipped main-screen
  delete/key-bar tests: `tests/test_links.py:522` (presses `d` on the main screen for the
  delete confirm), `tests/test_markup_sites.py:262` (delete-task arm `["d"]`), and
  `tests/test_colour_budget_app.py:467-521` (`KEYBAR_BASE` freezing the old `d` delete key and
  no `w`/`W`/`del`). The re-baseline changes `d` to `delete` in those two main-screen delete
  tests, updates/re-baselines `KEYBAR_BASE` and the README key table rows, and adds `d`/`w`/`W`/
  `del` assertions; modal-internal `d` bindings (project/phase pickers) stay untouched. This
  increment amends no other canon row; `action_delete` (`app.py:5489`) and its `ConfirmModal`
  wording are untouched (`LLR-504.1` unchanged).

## Questions for the conductor

1. **How the start is reached (decided as a leading `start` word).** PLAN-A says "When strip"
   and the brief asks to decide between a second field, a key `s`, or a `start` word. I chose
   the leading word `start` in the same due strip (`start fri`, `start none`), because `s` is
   already the kanban-only `kanban_sort` key and a second field would break I-S1-1's one-line
   strip and incS2's reuse. Proposed: keep the `start` word. If the conductor prefers a key or
   a second field, LLR-5653.2/.3/.6 and the slice change, but the rest of HLR-5652..5655 stands.
2. **The echo grammar and its new wording.** I fixed the preview as
   `<field> of <title>: <old> → <new> (<±N> wd)<push><ends> · ↵ sets it` and its clear/empty/
   unchanged forms, matching the shipped `_mon D`, push and `ends` vocabulary but not the
   `_cascade_toast` ladder (which includes `u undo · m change` and trims titles). Proposed:
   keep this preview grammar; if the conductor wants the toast ladder reused verbatim before
   Enter, the examples script and LLR-5654.1/.2/.3/.4 change in one place.
3. **The two ordering refusal texts and the milestone-start refusal.** The prototype has a
   due-before-start refusal; it has no start-after-due or milestone-start line, so I wrote
   exact texts (`due <Mon D> is before the start of <title> (<Mon D>) · ↵ does nothing`,
   `start <Mon D> is after the due of <title> (<Mon D>) · ↵ does nothing`, and
   `A milestone has one date, its due — type the date word alone`). Proposed: keep them as
   fixed texts; the conductor may rule different wording before E2.
4. **`w`/`W` measure seven calendar days, not seven working days.** I read "a week" as the same
   weekday seven calendar days away (so the shipped toast counts a full week as its working-day
   delta, `examples.json week.week_later.toast_118`). A task with only one date moves only that
   date and no date is invented; a milestone moves whole. Proposed: confirm calendar days. If
   working days are meant, the `week` examples and LLR-5656.1/.2 change.
5. **Clear and direct-set outcomes.** Clearing a date cannot ride `plan_move` (it never clears
   a date), and an absent field given `today` has zero delta so `plan_move` returns no move;
   both snapshot the task before mutating, write directly with one `_snapshot(task)` undo
   entry, and pass a suffix-less outcome to `_outcome` (which appends ` · u undo`):
   `▌<title> due cleared (was <Mon D>)` / `▌<title> due <Mon D>` (start variants `start
   cleared` / `starts`). Proposed: keep these texts; confirm they are acceptable before
   incS3 moves them to the status line.
6. **Scope of the three new key rows.** I scoped `d`, `w`, `W` to the six task views
   (`swimlanes`, `agenda`, `gantt`, `kanban`, `focus`, `chainmap`), like `L`/`O`/`M`, so they
   are not advertised on `flow`, `standup`, `people`, `setup` where no task is selected. The
   brief only says "where a task is selected". Proposed: keep the view scope; the conductor
   may prefer global rows guarded silently.
7. **`STRIP_MAX_CHARS` = `strip_max_chars` (200) characters.** The brief asks for a size rule but gives no number; `strip_max_chars`
   covers every date-word form (the largest sensible word is an ISO date, 10 characters) and
   matches the `32`-character full-refusal threshold with room to spare. Proposed: keep `strip_max_chars`;
   the value lives in `examples.json strip_max_chars` and one constant `STRIP_MAX_CHARS` in `strip.py`.
8. **`Delete` has no fallback key on Windows.** After removing `d` as the delete alias, the
   delete key is the only delete binding. I found no second delete key in the seat and did not
   invent one; the §8 record says "none". Proposed: accept no fallback (the owner's Windows
   priority asks for keys to be checked, not necessarily duplicated); if a fallback is required,
   propose `ctrl+delete` only if the conductor wants it added to the seat.
9. **Where the strip sits relative to incS3's status line.** I-S1-1 says above the status line
   and key bar; the shipped bottom is `#statusbar` = ribbon + key bar. I mounted the strip
   between `#viewport` and `#statusbar`; when incS3 inserts the one status line under the
   clock, the strip still sits above it. Proposed: confirm this order so incS3 does not have
   to move the strip.
