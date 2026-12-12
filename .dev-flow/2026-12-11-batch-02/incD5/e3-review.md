# E3 review — incD5, the typed-date echo in the dialogs' key lines (batch 2026-12-11-batch-02)

Design + security lens, one pass, no files changed (never `taskboard/`, `tests/`, the
requirements or the graphs; no git). Code-free: no incD5 code exists on this tree (`770eb64`),
so every signature/example check is against the base code the graph reuses, the real callers of
the two key lines, and probes run on the project interpreter with `HOME` in a temporary folder.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incD5-1 | design-gap | BLOCKER | `show_echo` re-remembers the key line on EVERY call, and it is called on every keystroke. The graph's line is `self._keys_under_echo = keys.content`, then write the echo — with no guard. So the second call (the second `Input.Changed`) remembers the FIRST ECHO as "the keys", and `hide_echo` on blur restores an echo: the keys never come back after typing, in both dialogs. LLR-5541.6's threshold (`fri` → echo, blur → `alt+s save`) and TC-5880's arms (/1, /3) cannot pass as designed. Run 2 prints it: as designed the row after blur reads `start → not a date`; with `if self._keys_under_echo is None` before the remember, it reads `alt+s save   alt+t start`. | graph-proto-D5.cw.md:90-103 (`show_echo`, func at :94), :104-111 (`hide_echo`), :117 (`on_input_changed` → `show_echo` every change), :127 (focus → `show_echo`); 01-requirements.md:411 (§6 item 8), :203-209 (LLR-5541.6); run 2 | `show_echo` remembers only when `_keys_under_echo is None`, and writes the echo every call; `hide_echo` restores and clears. Update the two nodes' `func:` text and §6 items 8–9; the LLRs and TC-5880 stay as they are (TC-5880/1 already types `fri` before the blur, /3 types `sat` in the project dialog). |
| E3-incD5-2 | design-gap | BLOCKER | The "the calendar is the dialog's current choices" trigger is put on `on_input_changed` for `#f-team`/`#f-project`, but both are `Select`s: a Select posts `Select.Changed`, never `Input.Changed`. No slice unit receives it — item 10 is the only candidate — and `TaskModal.on_select_changed` returns at once for every select but `#f-project`, while `ProjectModal` has no select handler at all. So LLR-5542.6, TC-5882 and AT-5542's fourth run ("the line follows the select with no keystroke in the date field") cannot be implemented from this design. Run 3 proves the message. | 01-requirements.md:413 (§6 item 10), :250-256 (LLR-5542.6), :372-381 (AT-5542 4th run); graph-proto-D5.cw.md:113-121; modals.py:868-873 (the `#f-project`-only early return); textual-8.2.8/widgets/_select.py:282, :374 (`Select` is a `Vertical`, its message is `Select.Changed`); run 3 | Add `DatePickerMixin.on_select_changed(event)`: `#f-team`/`#f-project` → `show_echo()` when `date_field()` is not None, else return at once. Leave `TaskModal.on_select_changed` where it is — Textual dispatches every class's handler in the MRO (run 2), so both run; the mixin's runs after `set_options`, which is the right order. Add §6 item 17, a `graph-proto-D5` node and its two edges. LLR-5542.6 and AT-5542 stand unchanged. |
| E3-incD5-3 | design-gap | MAJOR | §6 item 12 and the graph edge tell `TaskModal.on_descendant_focus` to call `super().on_descendant_focus(event)` "so the mixin sees the focus move" — but Textual's dispatcher already walks the whole MRO and calls the mixin's handler itself, so one `DescendantFocus` runs it TWICE in the task dialog (`['task','mixin','mixin']`, run 2). That duplicate is exactly what loses the keys in run 2's first arm. The call is also needless work on every focus move and a trap for the next handler that is not idempotent. | 01-requirements.md:415 (§6 item 12); graph-proto-D5.cw.md:141-149 (func at :145), :210 (the edge); textual-8.2.8/message_pump.py:743-789 (the naming-convention fall-back is yielded for every class in `self.__class__.__mro__`); run 2 | Drop the `super()` call and the edge `TaskModal.on_descendant_focus ──▶ DatePickerMixin.on_descendant_focus`; say in the node that Textual dispatches the mixin's handler by itself. §6 item 12 leaves the slice (16 → 15 units, 16 with item 17 from E3-incD5-2), and `TaskModal.on_descendant_focus` (`modals.py:1242`) is untouched. |
| E3-incD5-4 | design-gap | MINOR | `<Day Mon D>` is a requirement ("the three-letter English weekday, the three-letter English month") but the design and the oracle both build it with `f"{d:%a} {d:%b} {d.day}"`, which is `LC_TIME`-dependent. Nothing in `taskboard/`, textual or rich calls `setlocale`, so it reads English today — but the requirement is a property of the output, not of the process locale, and Windows is the owner's first platform (R-E1-2). Not reproduced here: this box has only `C`, `C.utf8`, `en_US.utf8`. | 01-requirements.md:63-64 (the definition); examples/compute_examples.py:64-67 (`fmt`); dates.py:35-38 (the shipped `_WEEKDAYS`/`_MONTHS` tables that already spell the names); 00-e1-rulings.md:13 (R-E1-2) | Build the two three-letter names from a fixed table in `date_echo` (and the same table in `compute_examples.py`, so the oracle cannot drift): `_WEEKDAYS`/`_MONTHS` are already shipped in `dates.py`. One `MON3`/`DAY3` pair of tuples beside `DATE_EXAMPLES` is enough. |
| E3-incD5-5 | design-gap | MINOR | `echo_line`'s inputs are thinner in the graph than the LLRs it serves. (a) `echo_line(field_id, width)` is "fitted to `width`", and §6 item 7 is its only definition, but `show_echo()` takes no width and the graph gives no source: the task dialog's line is `width - 2` (`_fit_width`) and the project dialog's is `MODAL_KEYS_W`. (b) `date_echo` needs `today`; `echo_line`/`show_echo` do not say they read `date.today()`. (c) LLR-5541.5's second arm pins the `start → ` PREFIX at `#8b98a5`, but `echo_line`'s func text does not; an unstyled prefix paints in the widget's own ink and TC-5879/2 goes RED. (d) `hide_echo` restores a line fitted to the width the echo started at, so a resize during the echo leaves the keys clipped until the next resize. | graph-proto-D5.cw.md:74-88 (`echo_line`, func at :78), :90-103 (`show_echo`), :104-111 (`hide_echo`); 01-requirements.md:410 (§6 item 7), :196-202 (LLR-5541.5), :354-360 (the widths); modals.py:1005 (`width - 2`), modals.py:456 (`MODAL_KEYS_W`) | Pin in the two nodes: the width is the key widget's own content width (`#task-keys` = `self.app.size.width - 2`, `.modal-keys` = `MODAL_KEYS_W`); `today` is `date.today()` (the patched `modals.date` seam); the `<field> → ` prefix is `HEX["mut"]`, and so is the examples line (no threshold names its tone, so say it once). After `hide_echo` the task dialog re-fits (`_fit_width(self.app.size.width)`). |
| E3-incD5-6 | impl | MINOR | The `full`/`partial` marks contradict each other inside one document. The HLR table marks HLR-5543 partial via AT-5541 and via AT-5544, and HLR-5546 partial via AT-5543 and AT-5544; the AT table marks the SAME ATs `full` for the same HLRs. By the HLR table's own reasoning (the HLR is split across two ATs, each driving part of it) the AT rows overstate. HLR-5544/1's `full` also rests on one arm (the project dialog's cleared field, AT-5541), not the task dialog's. | 02-test-cases-D5.md:33-34, :37-38 (HLR rows, `partial`) vs :134, :136 (AT rows, `full`); 01-requirements.md:362-390 (the AT bodies) | Re-mark AT-5541/1 and AT-5543/1 `partial` for HLR-5543 and HLR-5546 respectively; keep HLR-5541/1, HLR-5542/1, HLR-5545/1 `full`; add "(project dialog)" to HLR-5544/1's row so the mark is auditable. |
| E3-incD5-7 | impl | MINOR | The `tab` arms of LLR-5541.1/.6, TC-5880 and AT-5541 read as one tab ("`tab` on to `#f-title`", "`tab` along to `#f-due`"), but the 📅 Button is the next tab stop after each date field: one tab from `#f-start` lands on `#cal-f-start` (run 4). A test that presses `tab` once and then types into `#f-due` types into a Button and asserts nothing. | modals.py:947-953 (Input, Button, Label "→", Input, Button in that compose order); run 4; 01-requirements.md:205-209, :365-366 | The ATs and TCs focus the named field by id (`#f-due.focus()` then type), as `tests/test_date_words_dialogs.py:91` already does with `_fill`; keep `tab` only where the arm means "away from both date fields", and say in §5 that it is a blur, not a field step. |
| E3-incD5-8 | impl | MINOR | Three thresholds cite an example id that holds no expected echo line. LLR-5543.3/1-3 point at `hostile.control`, `hostile.non_ascii`, `hostile.long`, and TC-5871's three rows at the same ids — but `examples.json`'s `hostile` block holds only the INPUT strings (and `notices` their notices); there is no `line.start["\x07banana"]`, no `line.start["dreißig"]`, no `line.start["x"*4000]` (run 6 prints `False` for all three). Read literally, the test must retype `start → not a date`, against the doc's own "none is retyped by hand" rule, and the oracle cannot catch a builder that echoed the text for these inputs (`[LINK=…` is the only hostile text with a `line.` entry). | examples/examples.json (the `line`/`echo` maps stop at `[red]x[/red]`, `[LINK=http://e]x`, `""`); examples/compute_examples.py:171-187 (the per-word loops: `HOSTILE` never enters them, only `line`'s literal list); 02-test-cases-D5.md:100-102; run 6 | Add the three texts to the `echo`/`line` loops of `compute_examples.py` (they already produce `DateWordError` → `not a date`), regenerate `examples.json`, and cite `line.start.<text>` in LLR-5543.3/1-3 and TC-5871 so the expected line is read, not typed. |

## Runs

Run 1 — environment and the example oracle, recomputed from the shipped code:

```
$ cd .dev-flow/2026-12-11-batch-02/incD5
$ PYTHONPATH=<tree> /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py \
    > <scratch>/incd5-examples-recomputed.json
exit=0
$ diff examples/examples.json <scratch>/incd5-examples-recomputed.json
IDENTICAL
# HOME used: <scratch>/incd5-examples-home-_vmvcu5a
```

`holidays` 0.110, TODAY Friday 2026-12-11; the whole file reproduces byte for byte — every echo,
suffix, tone, notice, placeholder and width. Spot-checked by hand against `read_date_word`'s own
arithmetic: `fri`→2026-12-18 (Fri), `+2w`→2026-12-25 (Fri), `eom`→2026-12-31 (Thu), `jan 18`→
2027-01-18 (Mon, US MLK), `jan 26`→2027-01-26 (Tue, IN Republic Day), `2026-12-28` (Mon).
`widths.examples_start` 44 ≤ 54 (`MODAL_KEYS_W`) and ≤ 78 (80-column task line); `max_echo` 24.

Run 2 — one `DescendantFocus`, and the typing path (the E3-incD5-1/E3-incD5-3 evidence). A
synthetic ModalScreen with the same MRO shape as `TaskModal` (own handler calling `super()`) and
`ProjectModal` (mixin only), `show_echo`/`hide_echo` written exactly as the graph's `func:` text,
typing through the pilot and reading the painted key row with `render_strips`:

```
1a. focus move, TaskModal shape (own handler + super()): handlers run -> ['task', 'mixin', 'mixin']
    one DescendantFocus -> mixin handler ran 2 time(s)
2a. keys after focus + show_echo twice: 'start → Fri Dec 18'
2b. keys after hide_echo: 'start → Fri Dec 18'
1b. focus move, ProjectModal shape (mixin only): handlers run -> ['mixin']
2c. key Label after the ONE focus-driven show_echo: 'start → Fri Dec 18'
2d. key Label after hide_echo: 'alt+s save   alt+t start'

a. as designed      : after typing 'fri'   -> 'start → Fri Dec 18'
a. as designed      : after tab to #f-title -> 'start → not a date'
b. with the guard   : after typing 'fri'   -> 'start → Fri Dec 18'
b. with the guard   : after tab to #f-title -> 'alt+s save   alt+t start'
```

(a) is the design as written: the row after blur holds an echo, not the keys. (b) is the same
code with the one-line guard proposed in E3-incD5-1. Probes:
`<scratch>/incd5_dispatch_probe.py`, `<scratch>/incd5_typing_probe.py`.

Run 3 — which message a `Select` posts (the E3-incD5-2 evidence), Textual 8.2.8:

```
after Select(#f-team).value = 'MX':    ["Select.Changed f-team='MX'"]
after Select(#f-project).value = 'p1': ["Select.Changed f-project='p1'"]
after Input(#f-start).value = 'fri':   ['Input.Changed f-start']
```

`Select` is `class Select(Generic[SelectType], Vertical, can_focus=True)` and its message is
`Select.Changed`, handled by `on_select_changed`; no `Input.Changed` is posted. Probe:
`<scratch>/incd5_select_probe.py`.

Run 4 — the surfaces incD5 writes into, measured on the real `TaskboardApp` at 140x40 (the AT
size), plus the tab order and the initial focus the shipped key-line law depends on:

```
screen: Size(width=140, height=40)
task dialog: TaskModal
  #task-keys  row y = 39  width = 138  classes = none
  #task-keys  content type = Text
  #task-keys  text = ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel'
  #f-start  placeholder = 'start'  size = 13x1
  #f-due  placeholder = 'due'  size = 13x1
  focus after ONE tab from #f-start -> cal-f-start
  #task-keys unchanged by focus: ' alt+s save   alt+i image   alt+t start   alt+d due   esc cancel'
project dialog: ProjectModal
  .modal-keys region = Region(x=42, y=35, width=56, height=1)  classes = ['modal-keys']
  .modal-keys content type = Text
  .modal-keys text = ' │                                     │  alt+s save   alt+t start   alt+d due   esc cancel         │'
  #modal-box  width = 62
  #f-start  placeholder = 'optional'  size = 28x3
  #f-due  placeholder = 'optional'  size = 28x3

task dialog: initial focus = f-title
project dialog: initial focus = modal-box
```

The requirements' measured claims hold (rows y=39/y=35, 138 and 56 measured cells with the
54-cell `MODAL_KEYS_W` content area, 13x1 and 28x3, the task dialog's `start`/`due`, the project
dialog's shipped `optional`). Both key lines hold a rich `Text` (`.content`), so `hide_echo`'s
`update(remembered)` re-parses no markup — the remembered object is the styled `Text` `key_line`
built. The initial focus is a date field in neither dialog, so the echo does not touch the shipped
"every key is painted" law (`tests/test_modal_keys.py:368-384` asserts the exact 80x24 row with no
date field focused). Probes: `<scratch>/incd5_surface_probe.py`, `<scratch>/incd5_focus_probe.py`.

Run 5 — the failure path of the 📅 picker, which also fires `Input.Changed` (it writes the field):

```
before alt+t: app.focused = f-start
picker up: CalendarModal | app.focused = cal-box
  at _on_date_picked: active screen = TaskModal | app.focused = f-start
after pick: active screen = TaskModal | app.focused = f-start | #f-start.value = 2026-12-11
```

At the moment the value is written the dialog is active and `#f-start` is focused, so
`date_field()` returns `f-start`: no `None` field to `echo_line`, no crash on a calendar pick.
Probe: `<scratch>/incd5_pick_probe.py`.

Run 6 — hostile typed text, through the shipped reader, and what the oracle holds for it (the
E3-incD5-8 evidence):

```
$ HOME=$(mktemp -d) PYTHONPATH=<tree> .../python - <<'PY'
  ... read_date_word(text, date(2026,12,11)) for each examples.json hostile text ...
PY
hostile.control    '\x07banana'         -> DateWordError -> 'not a date'
hostile.long       'xxxxxxxxxxxxxx'     -> DateWordError -> 'not a date'
hostile.markup     '[LINK=http://e'     -> DateWordError -> 'not a date'
hostile.non_ascii  'dreißig'            -> DateWordError -> 'not a date'
line.start keys holding a hostile text: ['[LINK=http://e]x']
line.start has \x07banana: False | has dreißig: False | has 4000-x: False
```

The three fixed forms are reachable for every hostile text (the reader refuses before any form is
matched), and the echo never receives the text as a string to render — `date_echo` builds `Text`
pieces and LLR-5543.4 forbids the other route — so this line carries no markup sink. The one
markup sink that *does* echo typed text is the shipped refusal notice, capped at 32 characters
with control characters dropped (`dates.py:114-126`), unchanged by incD5. The last two lines are
the oracle gap: `[LINK=http://e]x` is the only hostile text with a `line.start` entry.

## checks not run, and why

- **The increment's suite.** `tests/test_date_echo.py` and `tests/test_date_echo_app.py` do not
  exist and no incD5 code exists on this tree (`770eb64`); pytest would exercise only the base
  dialogs.
- **Base-RED per TC.** The layer-0 arms SKIP on base by design (`02-test-cases-D5.md:16-18`), so
  the base-RED evidence for those TCs would be the pilot arms, which need the built increment.
  I could not run them, and I checked that the doc states the trade-off rather than hiding it.
- **The E4 mutant battery.** Every NC is deferred to it (`02-test-cases-D5.md:177-182`); no mutant
  was built or run here.
- **The echo itself.** No `date_echo`, `echo_line`, `show_echo` or `hide_echo` was run — they do
  not exist. Runs 2 and 4 reproduce the *mechanism* on synthetic screens with the same MRO shape
  and the same show/hide logic, and measure the base surfaces; they are not the implementation.
- **Windows.** Nothing was run there; incD5 has no platform branch, so the only platform-sensitive
  piece is `strftime`'s locale (E3-incD5-4), and that was not reproducible on this box (only `C`,
  `C.utf8`, `en_US.utf8`).
- **80x24 paint.** Measured at 140x40 only, the AT size the requirement names (`:354-360`); at
  80x24 the project dialog's date rows are below the fold and were not driven, and the task
  dialog's `#task-keys` row at 80 columns was not painted with an echo.
- **`tests/test_details_grid.py`** (ProjectModal cell heights `[2, 3, 2, 3, …]`) was read, not
  run; the placeholder change is text only and cannot move a cell. No test pins the project
  dialog's `optional` (grep: none), as the doc claims.
- **`tests/test_modal_keys.py` AT-2407** (the exact 80x24 key-line row) was read, not run; run 4
  measures the initial focus and shows no date field takes it, so the echo should not touch it —
  but that is a read plus a 140x40 measurement, not the test.
- **Calendar edges outside the oracle's window.** `board_calendar`/`_country_calendar` cover
  `year - 1 .. year + 8`, while `read_date_word` accepts ±20 years: an ISO date ten years out
  echoes as a working day. No threshold uses one, so it cannot fail a TC; it is a wording gap in
  R-E1-19 ("a day the dialog's calendar does not work") rather than a defect of this increment.
  Not raised as a finding.
- **The EARS-form / NC-wording audit** beyond the thresholds I used (LLR-5541.5/.6, LLR-5542.6,
  LLR-5545.3, LLR-5546.1) was not done.

## verdict: 2 BLOCKER, 1 MAJOR, 5 MINOR
