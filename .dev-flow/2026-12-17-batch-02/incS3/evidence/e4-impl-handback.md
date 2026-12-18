# E4 implementer hand-back — incS3 (ribbon.py, app.py)

Owner files changed: `taskboard/ribbon.py`, `taskboard/app.py` (only these source files).
All taskboard processes used a throwaway HOME and `-p no:cacheprovider`; no clipboard, no
network, no git state changes.

## Examples run

### 1. Pure line formatter, cascade ladder, seat, say_outcome, resize, markup, control, undo

Snippet file: `/home/javierg/.hermes/cache/scratch/s3_check.py` (sets up a temp board, loads
`incS3/examples/examples.json`, and checks every value against it). Representative snippet:

    assert format_outcome(EX["short"]["text"], True, 116).plain == EX["short"]["lines"]["118"]
    assert format_outcome(EX["long"]["text"], True, content).plain == EX["long"]["lines"][w]
    assert format_outcome(EX["long_no_undo"]["text"], False, content).plain == EX["long_no_undo"]["lines"][w]
    assert format_outcome(EX["wide"]["text"], True, 78).plain == EX["wide"]["line_80"]
    assert format_outcome(EX["markup"]["text"], True, 116).plain == EX["markup"]["line"]
    assert format_outcome(EX["control"]["raw"], False, 116).plain == EX["control"]["line"]
    assert format_outcome("anything", True, 0).plain == ""
    assert TaskboardApp._cascade_toast(fake, task, plan, 0) == EX["outcomes"]["cascade"]["text"]
    assert sl.render().plain == EX["long"]["lines"]["80"]  # after resize 118 -> 80
    assert sl.render().plain == "▌Send invoice due cleared (was Dec 30) · u undo"

Command and output:

    $ HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/s3-impl \
      /home/javierg/github/taskboard/.venv/bin/python \
      /home/javierg/.hermes/cache/scratch/s3_check.py

    == format_outcome ==
    all format_outcome examples held
    == cascade _cascade_toast ==
    cascade examples held
    == app pilot ==
    layout/seat examples held at 196x30, 194x29, 118x30, 80x24
    say_outcome/show/clear/resize/markup/control examples held
    undo confirmation / cascade clear / empty stack examples held
    ALL CHECKS HELD

Status: **held**. Covers TC-6181/6182/6183/6184/6186/6187/6188/6189/6191/6192/6197/6198/
6199/6200/6201/6202/6204/6205/6212/6213/6215/6218 and the `width <= 0` addendum case.
Seat geometry held at all four sizes, including `#statusbar` height 3, ribbon/statusline/keybar
rows 0/1/2, content widths 194/192/116/78, content height 1, blank launch, viewport 26 at
194×29, long-line resize repaints, wide-glyph cells, literal markup and cleaned controls.

### 2. Switch board, rollback, start-up migration, moved outcomes

Snippet file: `/home/javierg/.hermes/cache/scratch/s3_app_checks.py`

    app.say_outcome("A outcome"); app.switch_board("b")   # line blank
    app.switch_board("a")                                  # still blank
    app.say_outcome("A kept"); app.switch_board("b")       # failing migration -> restored
    # legacy board start -> "Links migrated: 1 task · backup board.json.pre-links-migration · u undo"
    # M set/clear, L link/unlink, _notify_folded kept-on-gantt

Command and output:

    $ HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/s3-impl \
      /home/javierg/github/taskboard/.venv/bin/python \
      /home/javierg/.hermes/cache/scratch/s3_app_checks.py

    switch_board clear/rollback examples held
    start-up Links migrated outcome + resize held
    milestone set/clear, link add/remove, kept-on-gantt examples held
    ALL APP CHECKS HELD

Status: **held**. Covers TC-6191, TC-6207 (set/clear), TC-6208, TC-6209 (start-up migration and
real-width paint after resize), TC-6210 (kept on gantt), TC-6217.

### 3. Reached milestone, phase counted, milestone offer conversion

Snippet file: `/home/javierg/.hermes/cache/scratch/s3_extra_checks.py`

    # grouped kanban at 80x24: ] moves the selected card to Done and leaves the rail
    # milestone task in Done: _notify_folded(task)
    # monkeypatched run_milestone_offer -> 2 converted, 1 ineligible

Command and output:

    $ HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/s3-impl \
      /home/javierg/github/taskboard/.venv/bin/python \
      /home/javierg/.hermes/cache/scratch/s3_extra_checks.py

    phase_move outcome: 'Build component library done · counted in the ✓ rail · u undo'
    phase counted example held
    reached outcome: 'Rate limiting reached · ◇✓ · u undo'
    reached milestone example held
    milestones converted example held

Status: **held**. Covers TC-6206 (counted and reached arms) and TC-6209 (`Milestones: 2
converted · 1 no longer eligible`).

### 4. Lifetime, notices, incS1 seat, undo confirmations

Snippet file: `/home/javierg/.hermes/cache/scratch/s3_extra2.py`

    # show outcome; right, down, key 4, 15 ticks -> unchanged
    # notify Ready/info/warning -> line unchanged, toasts appear
    # _outcome(clear/direct/w messages) -> exactly one " · u undo", no toast
    # action_undo with milestones/migration/templates entries

Command and output:

    $ HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/s3-impl \
      /home/javierg/github/taskboard/.venv/bin/python \
      /home/javierg/.hermes/cache/scratch/s3_extra2.py

    TC-6190 outcome lifetime held
    TC-6193/6194/6196 notices stay notices; line unchanged held
    TC-6216 strip clear/direct/w via _outcome: one suffix, no toast held
    TC-6211 undo confirmations (milestones/migration/template) held
    EXTRA EXAMPLES HELD

Status: **held**. Covers TC-6190, TC-6193/6194/6196 notice separation, TC-6211 (three of four
branches; single-task covered in run 1), TC-6216.

### 5. Markup census

Command and output:

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python \
      -m pytest -q -p no:cacheprovider tests/test_markup_census.py
    ......                                                                   [100%]
    6 passed in 4.16s

Status: **held** (TC-6203; new StatusLine `update` sink is safe with no EXEMPT row).

### 6. Clock row and key-bar comparison

Clock snippet (`s3_clock_check.py`) output:

    $ HOME=$(mktemp -d) PYTHONPATH=/home/javierg/github/taskboard-wt/s3-impl \
      /home/javierg/github/taskboard/.venv/bin/python \
      /home/javierg/.hermes/cache/scratch/s3_clock_check.py
    clock plain == examples.clock.plain, 71 cells

Status: **held** (TC-6185 clock).

Key-bar/bindings check:

    $ HOME=$(mktemp -d) PYTHONPATH=... /home/javierg/github/taskboard/.venv/bin/python -c \
      "from taskboard.keymap import key_bar_plain, app_bindings; ..."
    pri got:  '? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4  5  6  7  8  9  0  ↵  a  e  del  d  L  O  ⇥  H  ↓  ↑'
    pri exp:  '? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4  5  6  7  8  9  0  ↵  a  e  del  d  L  O  ⇥  H  ↓  ↑'
    more got: '?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m +6'
    more exp: '?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  w  W +6'
    bindings 67 67 {'keys': ...}   StatusLine BINDINGS: []

Status: **did not hold for `keybar.more`** — actual `... + - w W m +6` vs examples.json
`... + - m w W +6`. This is a pre-existing `taskboard/keymap.py` order (`w`/`W` rows sit before
the `m` row at keymap.py:119–126), outside this card's two files; `primary`, the 67 bindings and
StatusLine's empty bindings hold. Recorded as a finding, not changed here.

### Not run

- TC-6195 capture-view notices: capture code is untouched and grep shows no `say_outcome` call
  site in `CaptureView`; capture tests remain authoritative.
- Existing toast-pinning suites in the re-baseline list (`test_cascade_app.py`,
  `test_undo_toast.py`, `test_gantt_polish.py`, `test_kanban_readable.py`, etc.): intentionally
  not run; they still expect the old toasts and are to be re-baselined outside this card.

## Deviations from the graph and addenda

1. **`TaskboardApp._outcome` retains the optional `title` parameter** (`title: str = "Move"`)
   although proto-graph node `_outcome` lists only `text, undo`. It is ignored by the new body
   and kept so incS1's `_commit_when(..., title="When")` and `_apply_cascade` callers stay
   source-compatible. Body is exactly `self.say_outcome(text, undo)`.
2. **`StatusLine` has no constructor `text` parameter** (per Addenda E3-S3-8): stored outcome
   lives in class defaults (`_text`/`_undo`) set by `show`/`clear`, and `Static` receives its
   default empty content; the census passes with no EXEMPT row. An `outcome` property exposes
   `(text, undo)` for `switch_board` capture/restore.
3. **`format_outcome(..., width <= 0)` returns a blank `Text("")`** and `StatusLine` paints at
   `self.content_size.width or max(0, self.size.width - 2)` (per Addenda E3-S3-9). The
   accompanying graph/LLR/TC pin for the start-up `Links migrated` repaint is outside the two
   owned files; behavior verified in run 2.
4. **`_apply_cascade` calls `_outcome(self._cascade_toast(...))`** per the proto edge
   `_apply_cascade -> _outcome -> say_outcome`; the old defensive `" · u undo"` strip was removed
   because `_cascade_toast` no longer emits the suffix.
5. **Addenda E3-S3-7 (quick-add `created` undo confirmation):** incS2's `created` branch is not
   present on this incS1-based tree, so no branch was added to `action_undo`. incS2's proto graph
   already routes `Undone — <title> left the board.` to `_outcome(..., undo=False)`; after this
   change `_outcome` calls `say_outcome(text, undo)`, so the confirmation will appear on the
   status line with no suffix once incS2 merges. Graph/LLR wording updates are outside the two
   owned files.
6. **Addenda E3-S3-14 (amended `[Interface: statusbar]` entity)** was not written to
   `graph-proto-S3.cw.md` because this card owns only `taskboard/ribbon.py` and
   `taskboard/app.py`. Implementation uses the 3-row `#statusbar` with background `#0b0f17`.

## `git diff --stat`

    taskboard/app.py    | 99 ++++++++++++++++++++++++++++++-----------------------
    taskboard/ribbon.py | 78 +++++++++++++++++++++++++++++++++++++++++++++++--
    2 files changed, 133 insertions(+), 44 deletions(-)
