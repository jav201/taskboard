# E3 review — incD1, images and URLs (batch 2026-12-11-batch-02)

Design + security lens, one pass, no files changed (never `taskboard/`, `tests/`, the requirements or
the graphs; no git). Code-free: no incD1 code exists on this copy, so every signature and example
check is against the base code the graphs reuse (`inbox.note_task`, `_task_fields`, `Inbox._entry`,
`rail_rows`, `_paint`, `models.grab_clipboard_text`, `views.valid_url`) and against the recomputed
examples. The shared interfaces were checked against this increment and against the later
increments' stories that use them (incD2's append, incD4's underline and counts).

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E3-incD1-1 | design-gap | BLOCKER | The pinned interface caps the detector at 50 URLs, but the rail must count up to 100. I-D1-1 says `note_urls(text) -> list[str]` is "Capped at 50"; LLR-5505.3 and the two rail examples require the whole count (`↗ 99+ links` for a 100-URL note, `↗ 99 links` for 99), and TC-5724 asserts both. Implemented as pinned, `s4_rail` comes out `↗ 50 links` and TC-5724 is RED twice; incD4's underline ("exactly the tokens this returns") would also stop at 50. Run R2. | interfaces.md:8-10 (I-D1-1); 01-requirements.md:352-356 (LLR-5505.3); graph-proto-D1-G2.cw.md:10-14; examples/examples.json (`s4_rail`, `s99_rail`, `add_limit`, `rail_max`); run R2 | Drop the cap from I-D1-1: it returns every distinct URL, in order of appearance (the graph's wording). The 50 belongs to what a *filing* writes (LLR-5506.2, `_dump_open`/`_dump_other`) and to incD2's append via I-D2-1; say so there. |
| E3-incD1-2 | design-gap | MAJOR | G2's `note_task` example contradicts the requirement and the node's own `func`: it gives `s2_note` → notes `s2_notes`, which are the *filed* notes (the URL-only lines gone). Shipped `note_task` keeps them (run R1), and the requirement and the slice row both say the notes "stay as shipped … the suggester's documents are not re-scored". Implemented to the example, the rail is unchanged but `options_for` scores every note on a different text, and no test pins it (TC-5719 asserts `urls` only; tests/test_suggest.py:546-559 uses URL-free probes). Run R1. | graph-proto-D1-G2.cw.md:27-30 vs :36-37; 01-requirements.md:471 (slice row 7); graph-baseline-D1.cw.md:81-88; tests/test_suggest.py:546-559; run R1 | Fix the example to the shipped notes, and state in G2 that `note_task` calls `_task_fields(text, set(images), ())` — the empty tuple is what "no URL written" means, so no URL-only line leaves. |
| E3-incD1-3 | design-gap | MAJOR | `_unchanged` is told to carry "`urls=entry["urls"]`-shaped, read from the record", but the record has no `urls` key and cannot gain one inside this slice: `Inbox._entry` rebuilds every entry from the strict `DUMPED` tuple and drops anything else, and `entry_for`/`DUMPED` are not slice units. Following the graph gives a `KeyError` on every `alt+u` of a note that carried a URL (TC-5727 RED, the user's undo broken). Run R3. | graph-proto-D1-G2.cw.md:62-69; taskboard/inbox.py:60-69 (`DUMPED`), :348-360 (`entry_for`), :406-434 (`_entry`), :1003-1010 (`undo_dump`); run R3 | Recompute the written URLs from the text the record already keeps: `written = note_urls(entry["text"])[:50]` in `undo_dump`, passed to `_task_fields` and to `_unchanged`'s expected `Task`. Do not extend `DUMPED` (I-D2-1's record shape is incD2's, and the text is already there). |
| E3-incD1-4 | design-gap | MAJOR | Two shipped requirements are contradicted and their test goes RED, with no supersession and no re-baseline named. LLR-4404.3 makes the notes "the note's lines other than its title line and its image lines, verbatim" — LLR-5507.1 drops the URL-only lines. LLR-4404.31 leaves "a dumped task's other fields at the `Task` defaults", so `urls` is empty — LLR-5506.1 fills it. `tests/test_capture_view.py:1513-1526` (TC-4531) asserts `t.urls == []` and `rec.get("urls") == []` for a note holding a URL inside a sentence, so it is RED with the increment and GREEN is unreachable until it is re-baselined. `02-test-cases-D1.md:194-197` says those 136 tests survive, "except where a fixture gains a `↗` suffix, which none does" — wrong twice: TC-4531's note is exactly such a note for LLR-5505 (run R5), it is simply not rail-tested, and the `urls` assertion is the one that breaks. | REQUIREMENTS.md:698 (LLR-4404.3), :726 (LLR-4404.31); tests/test_capture_view.py:1513-1526; 02-test-cases-D1.md:190-197; 01-requirements.md:509-515; run R5 | Add a ruling of R-E1-46's kind: LLR-4404.3 is amended ("every line except the title line, the image lines the dump moved, and the URL-only lines whose URLs it wrote"), LLR-4404.31's "defaults" excludes `urls` (filled by LLR-5506.1), and TC-4531's re-baseline is named in the slice and in `02-test-cases-D1.md`. |
| E3-incD1-5 | design-gap | MAJOR | AT-5501's second stage cannot produce the text it asserts. Its steps type `Reindex the nightly ingest`, `enter`, `ctrl+v` (the status URL), then type a second URL line; the pad is then `Reindex…/status/runs-42`, which is not `s1_note` (whose middle line is the sentence). The rail row still matches `s1_rail`, but the AT's `pad's text is s1_note` assertion can never pass as written. Run R4. | 01-requirements.md:422-431 (AT-5501, stage 2 at :429-430); examples/examples.json (`s1_note` vs `one_url_note`); run R4 | Make the stage assert the note it builds (`Reindex the nightly ingest\n<status>\n<runs/42>`), or set the pad to `s1_note` (one edit, as the AT preamble already allows) before the second check; `s1_rail` stays the expected row either way. |
| E3-incD1-6 | design-gap | MAJOR | Six HLR rows are marked `full` where their acceptance test drives one part of the HLR, the rest living at layer 0 or in another AT — the split incC1 re-marked (E3-incC1-3) and incD2 marks `partial` today. HLR-5501/1 (AT-5501 drives the Wayland reader only), HLR-5502/1 (AT-5503: Wayland + xsel, no Win32/macOS/refusal), HLR-5503/1 (AT-5504: image and `None`, not the file list), HLR-5505/1 (AT-5501: one and two links, not zero or 99+), HLR-5506/1 (AT-5502: no 50-URL note), HLR-5507/1 (AT-5502: not the >50 cap, not the URL-only title). | 02-test-cases-D1.md:47-55; 01-requirements.md:422-457 (AT bodies); 02-test-cases-D1.md:188-203 (the layer-0 split it states itself); .dev-flow/2026-12-11-batch-01/incC1/e3-review.md:14; incD2/02-test-cases-D2.md:35-40 | Re-mark those six rows `partial`. HLR-5501/2 and HLR-5504/1-.2 stay `partial`; the LLR and AT rows are right as marked (re-checked: every LLR row's count matches its threshold's N/N, every AT row is the AT's own coverage). |
| E3-incD1-7 | design-gap | MINOR | The definition pins the session test as truthiness ("`WAYLAND_DISPLAY` is present … and not empty"), but no test covers the empty-value edge: TC-5703/5704 set it or delete it. An implementation using `"WAYLAND_DISPLAY" in os.environ` passes every TC and would try `wl-paste` in an X11 session. | 01-requirements.md:56-57; 01-requirements.md:200-215 (LLR-5501.3/.4); 02-test-cases-D1.md:64-69 | Add one alternative: `WAYLAND_DISPLAY=""` → the X11 list (xclip first, no `wl-paste`), in LLR-5501.4's threshold and TC-5704. |
| E3-incD1-8 | design-gap | MINOR | `note_urls`' distinctness is not pinned as linear, and the obvious list-membership reading is quadratic: on a 100,000-character note (the paste cap) it costs 59 ms against 9 ms with a seen set, on every keystroke (`_paint` → `note_task` → `note_urls`) and per note. The terminal's bracketed paste (LLR-5501.8) has no character cap at all, so a 1 MB paste costs seconds. Run R6. | graph-proto-D1-G2.cw.md:14; 01-requirements.md:330-335; taskboard/app.py:1816-1823, 1770-1774; run R6 | Pin it: "a `seen` set, linear in the note's length" in LLR-5504.3 and the graph. |
| E3-incD1-9 | design-gap | MINOR | The exact-notice list omits `No note under the cursor.`, which `alt+i` still shows when the cursor sits on a divider or an empty note (unchanged in this increment but restated by HLR-5503). Every other notice a `ctrl+v`/`ctrl+c`/`alt+i` press can produce is listed. | 01-requirements.md:85-94; taskboard/app.py:2105-2109 | Add it to the definitions as a shipped notice of the image press. |
| E3-incD1-10 | impl | MINOR | AT-5501's "Covers … LLR-5504.3" is not true of its steps: no URL is repeated, so the distinctness rule is not exercised by the AT (TC-5721 carries it). | 01-requirements.md:431; 01-requirements.md:330-335 | Drop LLR-5504.3 from AT-5501's Covers list, or add a repeated URL to the stage. |
| E3-incD1-11 | design-gap | MINOR | I-D1-1's incD4 note ("the pad's URL underline, which marks exactly the tokens this returns") cannot be met as written: the list is de-duplicated and control-cleaned, so a token repeated in the note and a token that only becomes a URL once cleaned are not elements of it. incD4 needs a stated per-token test, or it will copy `valid_url`. | interfaces.md:11-14; 00-e1-rulings.md:107-112 (R-E1-17) | Add to I-D1-1: incD4 underlines a token when `strip_controls(token)` is in `note_urls(note_text)` — the list stays the one detector, and a repeated or control-carrying token is still underlined. |
| E3-incD1-12 | impl | MINOR | The base-RED inventory covers the TCs but not the ATs: AT-5504 and AT-5505 pass on the base (they are pins for shipped behaviour), while AT-5501, AT-5502 and AT-5503 are the three RED ATs. Left unsaid, E4's "RED on base" set will not match. | 02-test-cases-D1.md:28-41; 01-requirements.md:413-457 | State the three RED ATs and the two base-PASS pins in the 02 file's "What is RED on the base". |
| E3-incD1-13 | design-gap | MINOR | The canon rows the count changes are not named as amended: LLR-4408.9 ("`▣ <n>` after the title") and LLR-4403.15 ("a line with its number and title") now have `↗ N links` between the title and the `▣`, which LLR-5505.1 requires. | REQUIREMENTS.md:679, :825; 01-requirements.md:339-345 | Name the amendment in the increment's "Rulings applied" the way R-E1-46 names incD4's superseded rows, so the canon has no silent conflict. |

## Runs

Run 0 — the examples, recomputed with the real `views.valid_url`, `models.strip_controls` and
`inbox._title_row`, against the committed `examples.json` (HOME moved to a temp folder first):

```
$ cd .dev-flow/2026-12-11-batch-02/incD1
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python examples/compute_examples.py > recomputed.json
rc=0
only in recomputed: []
only in examples.json: []
(no key differs)
```

Every count, URL list, notes text and rail row quoted in the requirements reproduces exactly:
`s1_rail` = `1 Reindex the nightly ingest  ↗ 2 links`, `one_url_rail` = `… ↗ 1 link`,
`s1_rail_images` = `6 Documentar la API del portal  ↗ 2 links  ▣ 1`, `s4_rail` = `1 Sweep the rail  ↗
99+ links`, `s99_rail` = `1 Nearly a hundred  ↗ 99 links`, `s3_notes` = the two lines past the 50th,
`s10_notes` = the straddling line whole, `s8_title` = `https://title.example/space`, `s6_urls` =
`['https://ctl.example/ab']`, `bracket_is_link` False, `paste_cap_chars` 100000, `copy_notice`
`Copied 11 characters.`. Each of the 31 LLR thresholds matches its example ids; no example is right
by accident of a stale shape.

Run 1-8 — one script, run from this copy's root with `HOME` moved to a temp folder before the
`taskboard` import:

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python - <<'PY'  (transcript verbatim)
R1  the G2 note_task example vs the shipped notes
    base note_task(s2_note).notes = 'see (https://vendor.example.com/q1) for the numbers\nhttps://vendor.example.com/q1\nhttps://vendor.example.com/q1\nhttp://short.example/x'
    examples.json s2_notes       = 'see (https://vendor.example.com/q1) for the numbers'
    equal? False

R2  I-D1-1's 'Capped at 50' against LLR-5505.3's rows
    s4_note  distinct URLs = 100  capped -> '1 Sweep the rail  ↗ 50 links'
    required s4_rail  = '1 Sweep the rail  ↗ 99+ links'
    s99_note distinct URLs = 99  capped -> '1 Nearly a hundred  ↗ 50 links'
    required s99_rail = '1 Nearly a hundred  ↗ 99 links'

R3  what Inbox._entry keeps of a dump record
    keys kept: ['at', 'board', 'images', 'new_project', 'project', 'task', 'text', 'title']  -> 'urls' kept? False
    kept['urls'] -> KeyError 'urls'

R4  AT-5501 stage 2's pad vs the text it claims
    pad after its steps == s1_note? False
    pad   = 'Reindex the nightly ingest\nhttps://pipeline.example.com/status\nhttps://pipeline.example.com/runs/42'
    s1_note= 'Reindex the nightly ingest\nthe pipeline stalled on https://pipeline.example.com/runs/42 again\nhttps://pipeline.example.com/status'

R5  the shipped TC-4531 note (tests/test_capture_view.py:1520)
    its URLs (LLR-5506.1 would file them) = ['https://example.com/spec']  -> shipped assert t.urls == [] holds? False
    its rail row under LLR-5505.1 = '1 Vendor portal  ↗ 1 link' (shipped: '1 Vendor portal')

R6  note_urls' distinctness: list membership vs a seen set, 100,000-char note
    urls_quadratic chars=100000 tokens=4168 urls=4167 time=  59.2 ms
    urls           chars=100000 tokens=4168 urls=4167 time=   9.4 ms

R7  hostile clipboard text cannot put a control byte in task.urls
    urls = ["'https://ctl.example/ab'"]
    any C0/C1 left in them: False

R8  valid_url on trailing punctuation
    https://vendor.example.com/q1)       -> 'https://vendor.example.com/q1)'
    https://vendor.example.com/q1,       -> 'https://vendor.example.com/q1,'
    https://vendor.example.com/q1.       -> 'https://vendor.example.com/q1.'
    (https://vendor.example.com/q1)      -> None
    https://vendor.example.com/q1]       -> None
```

What R7 shows, since the review claims safety: the rule the graph pins applies the one control-byte
rule *before* `valid_url`, so an OSC-8-shaped token (`ESC ] 8 ; ; https://evil BEL`) is rejected
outright (the cleaned token still holds `]`, which `valid_url` forbids) and the only URL that reaches
`task.urls` is the clean, 2,000-character-bounded one. No C0/C1 byte can enter a filed link from the
clipboard or from typed text. `alt+i`'s names reach a board as `img:` lines only through the shipped
`_image_ok` (no `/`, `\`, `:`, control byte, reserved stem) and `_free_name`, which the increment
leaves unchanged.

R8 is why trailing punctuation is a recorded limitation and not a finding: the ruling's URL is a
`valid_url` token, and that rule admits a trailing `)`, `,` or `.` (a URL at the end of a sentence is
filed with the punctuation if no space precedes it). It is the pinned rule, and TC-5731/s8 show the
deliberate edge behaviour.

## checks not run, and why

- **pytest / GREEN / the pilot ATs:** no incD1 code exists on this copy; the base suite would only
  exercise the base functions, and the ATs need the built increment and a live TUI. The shipped
  tests' expected REDs are argued from their assertions read at file:line (TC-4531 above), not run.
- **The Win32 branches on Windows:** `_win_clipboard_text`/`_win_clipboard_set` are ctypes calls;
  this host is Linux, and R-E1-2 puts the real check on the owner's manual checklist. I read them
  only to confirm the graph keeps them byte for byte.
- **A real `wl-paste`/`wl-copy`/`xclip` run:** any such run reads or writes the operator's clipboard,
  which the test design forbids. That leaves one untested property I could not settle by reading:
  `xclip -selection clipboard -i` and `wl-copy` fork a serving child that can inherit the stdout
  pipe, and `subprocess.run(capture_output=True, timeout=2)` then blocks to its timeout even though
  the write succeeded. The fakes return at once, so no TC covers it; the effect would be a slow
  `ctrl+c` (up to 2 s on the Wayland-first path) and, if the first writer reports a timeout, a
  fall-through to a second tool whose later write wins. Worth one manual Linux paste/copy at E4.
- **The 136 shipped capture-view tests as a suite:** I did not run them; I grepped every URL-bearing
  pad fixture in `tests/test_capture_view.py` (two: :1520, a layer-0 dump, and :1712, a task edit) to
  conclude that no shipped *rail* expectation holds a URL-bearing note, while TC-4531's `urls`
  assertion does break (E3-incD1-4).
- **`tests/test_inbox_store.py` / `tests/test_suggest.py` as a suite:** read, not run. TC-4548/4550
  use a URL-free note and their URL-edit arm still reports `changed`, so the undo's changed-check is
  not disturbed; TC-4488's scored-text probes hold no URL, which is why the G2 example error
  (E3-incD1-2) would have passed unnoticed.
- **Hostile *board* URLs:** `views.first_valid_url` feeds an OSC-8 target and `valid_url` does not
  strip control bytes, but incD1 adds no read of a board's `urls` to any display path; the board-load
  cleaning is pre-existing and outside the changed nodes. I checked only that incD1's own writes are
  control-free (R7).
- **The `full`/`partial` re-check is by reading each AT body against its HLR**, not by running them
  (E3-incD1-6); the LLR rows' N/N counts were cross-checked row by row and are consistent.

## verdict: 1 BLOCKER, 5 MAJOR, 7 MINOR
