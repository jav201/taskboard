# Requirements — taskboard — incT1, tags on projects (batch 2026-12-17-batch-01)

Commission: `.dev-flow/2026-12-17-batch-01/COMMISSION.md` (incT1, US-5601); pinned interfaces:
`.dev-flow/2026-12-17-batch-01/interfaces.md` (I-T1-1, I-T1-2); prototype for the look:
`prototypes/tags/common.py` (`TaggedProjectModal`) and `prototypes/tags/shots/v_lens/form-196x62.png`.
E1 rulings: `.dev-flow/2026-12-17-batch-01/00-e1-rulings.md` — R-E1-1 accepted Q1–Q9 (kept
below as the decisions record); the commission was approved by the owner on 2026-12-17.

> Strict EARS (five forms only), ISO/IEC/IEEE 29148. One `shall` per requirement, each with a
> numeric pass threshold and a negative control (*NC*).
> - Ids: US-5601, HLR-5601..5608, LLR-5601.n..5608.n, AT-5601..5608, TC-5901..5936.
> - Base: `dc9f7ed` (the increment brief). Slice line numbers verified on this snapshot tree.
> - Every computed value, label, cut, stored example and exact notice in this file is read from
>   `incT1/examples/examples.json`, produced by `incT1/examples/compute_examples.py` (run with
>   `/home/javierg/github/taskboard/.venv/bin/python` from the repository root; the script forces a
>   throwaway HOME before importing `taskboard`, mirrors the normalisation rules (`normalise_tag_entry`,
>   `parse_tag_field`, `normalise_tags`, `tag_refusal`, `tag_use_label`), imports the shipped
>   `models.strip_controls`, `models.Project.from_dict`, `keymap.key_line` and the stylesheet's
>   `.modal` width, and reads neither the clipboard nor any board file). None is typed by hand.

## 1. Scope

**In:**
- The stored shape (I-T1-1, I-T1-2): a project's `tags` in the board file, written only when
  non-empty, so a board with no tags keeps its bytes; `models.project_tags(project)` is the only
  reader; total on any stored value.
- Normalisation: lower case, trimmed, Unicode NFC, one leading `#` ignored per entry, commas and
  whitespace separate entries, the allowed characters, max length per tag, max tags per project,
  duplicates removed (first kept), order kept; Unicode letters (`diseño`) survive; a space inside
  splits entries (`lanzamiento q1` → `lanzamiento`, `q1`); the form field is parsed by
  `models.parse_tag_field` and stored values by `models.normalise_tags` through the per-entry
  helper `models.normalise_tag_entry`.
- The project form (`modals.ProjectModal`, new and edit): one `Tags` label and `#f-tags` input under
  the name; the label lists the tags in use on every active board with their non-archived project
  counts (read from the active registry entries, the open board as passed by the caller and each
  other board's file once, without `Board.load` and with no sidecar file); save writes the
  normalised tags; an invalid entry or too many tags is refused in place with an exact message.
- Hostile input: a board file whose `tags` is not a list, holds non-strings, nested lists, control
  characters, huge strings or thousands of entries; a teammate's `team.json` project (both doors
  use `Project.from_dict`).
- Windows-first key record for the existing form keys; no new key binding.

**Not in (commission):**
- The tag picker, the lens, any filtering or cross-board composition (incT3).
- Drawing tags anywhere else: the kanban bands, the gantt, the presentation, the report (incT4
  decides whether bands show tags — not this increment).
- Project ordering (`K`/`J`, move_project) (incT2).
- Tags on tasks, task-level filtering, or a tag board (owner's verdict: projects only).
- Any change to `taskboard/views.py`, `taskboard/keymap.py`, `taskboard/team_sync.py`,
  `taskboard/report*.py`, or to another board's file: an increment writes only the open board, and
  incT1 changes only `models.py`, `modals.py`, `app.py`.

**Definitions.**
- *Tag text*: any string offered as a tag — the Tags field's text or a string in a stored `tags`
  value. *Tag entry*: a piece of tag text after splitting on commas and whitespace; empty pieces
  are ignored. A piece that is exactly `#` is ignored.
- *Tag*: the canonical form of a valid tag entry: control characters removed (the shipped
  `models.strip_controls` rule), Unicode NFC-normalised, trimmed, one leading `#` ignored,
  lower-cased with Unicode lower-casing; then 1 to `max_tag_len` characters (24,
  `examples.json` `max_tag_len`), each a Unicode letter (general category `L*`), a decimal digit
  (category `Nd`), hyphen `-` or underscore `_`, starting and ending with a letter or digit.
- *Stored tags*: a project record's `"tags"` value as the board file or a teammate's `team.json`
  holds it; its *stored tags* list is `examples.json` `stored` / `hostile` shapes.
- *Normalised tags of a project*: the tuple `models.project_tags(project)` returns — normalised tags
  in stored order, duplicates removed (first kept), at most `max_tags` (8, `examples.json`
  `max_tags`); `()` when the project is `None`, not a `Project`, or holds no readable value; a
  legacy `extra["tags"]` value is read only when the project's `tags` attribute is absent, never
  when the field is present and empty (`examples.json` `project_tags`).
- *Active board*: a registry entry that is not archived, plus the open unlisted board (`--open`)
  when the app's registry id is `None`, the same registry entries `app.board_lanes` reads
  (`app.registry.active()`).
- *Tags in use*: for each tag, the count of non-archived projects holding that tag among the active
  readable boards. The *in-use label*'s plain text is `Tags  · in use: <tag> <count>` entries joined
  by ` · `, ordered by count descending then tag ascending, or `Tags  · in use: none` when empty
  (`examples.json` `in_use.label`, `in_use.label_none`).
- *The Tags field's input*: the project form's `Input` with id `#f-tags`, whose placeholder is
  `acme, lanzamiento` (`examples.json` `prefill.placeholder`); its label is the `Tags` label with
  id `#f-tags-label` directly under Name, rendered as a plain `Text` inside `Label(...)` and
  constrained by `#f-tags-label { width: 100%; height: auto; }` so it wraps inside the box.
- *Form payload*: the dictionary the project form dismisses with on save, carrying `"tags"` as a
  JSON list of normalised tags (empty list when the field is empty); `ProjectPicker._on_edited`
  and `TaskboardApp._on_project_added` apply it.
- *The refusal notice*: the exact project-form refusal text — full form
  `Not a tag: "<entry>" — use letters, digits, hyphen or underscore (1-24 characters).` when the
  offending entry is at most `notice_echo_max` (32, `examples.json` `notice_echo_max`) characters
  and holds no control character, else the short form
  `Not a tag — use letters, digits, hyphen or underscore (1-24 characters).`; the too-many text is
  `Too many tags — a project takes at most 8.` (all four exact strings in `examples.json`
  `messages`).

## 2. Source user story

- **US-5601.** As the owner, I tag a project (for example `acme`), so that projects on different
  boards that belong together can be found together.

## 3. High-level requirements

### HLR-5601 — the stored shape and the one reader
- **Traceability:** US-5601 · I-T1-1 · I-T1-2 · HLR-402.
- **Statement:** The system shall store a project's tags as a JSON list under the project's `tags`
  key written only when non-empty, and read them through one rule,
  `models.project_tags(project)`, returning the normalised tuple in stored order without duplicates.
- **Validation:** `test` — `Board.load`/`Board.save` and `models.project_tags` at layer 0; the
  project form through the pilot.
- **Numeric pass threshold:** all LLR-5601.n thresholds.
- **Acceptance test(s):** AT-5601.
- **Negative control:** always write `"tags": []` on a project with no tags (`stored_shape`); the
  no-tag project gains the key and its round-trip bytes change → TC-5901 RED.

### HLR-5602 — the normalisation rule for tag text
- **Traceability:** US-5601 · I-T1-1 · commission incT1.
- **Statement:** The system shall normalise tag text into lower-case tags of Unicode letters,
  decimal digits, `-` or `_`, 1 to 24 characters, splitting entries on commas and whitespace,
  applying NFC, trim, one leading `#` removal and lower-casing per entry, dropping duplicates
  after the first, keeping order, and keeping at most 8 tags per project.
- **Validation:** `test` — the normalisation helpers at layer 0, and the project form through the
  pilot.
- **Numeric pass threshold:** all LLR-5602.n thresholds.
- **Acceptance test(s):** AT-5602.
- **Negative control:** keep the typed case (`Acme` stays `Acme`); stored and prefilled tags carry
  `Acme` → TC-5903 RED.

### HLR-5603 — hostile stored tags, board file and `team.json`
- **Traceability:** US-5601 · I-T1-1 · HLR-402 · HLR-404 · commission "Hostile input".
- **Statement:** The system shall read every stored `tags` value totally — a non-list, a non-string
  entry, a nested list, a control character, a huge string or thousands of entries never raises —
  and apply the same loading rule to a teammate's `team.json` project.
- **Validation:** `test` — raw board files and `Project.from_dict` / `TeamState.apply_config_to_board`
  at layer 0; a team-configured board through the pilot.
- **Numeric pass threshold:** all LLR-5603.n thresholds.
- **Acceptance test(s):** AT-5603, AT-5604.
- **Negative control:** let the reader raise on a non-list or a non-string entry; the hostile board
  does not open or its project is rescued → TC-5908 RED.

### HLR-5604 — the project form's Tags field and its in-use label
- **Traceability:** US-5601 · commission incT1 · prototype `TaggedProjectModal`.
- **Statement:** The system shall show, directly under the Name field of the project form (new and
  edit), a `Tags` label and `#f-tags` input prefilled with the project's normalised tags joined by
  `, `, and show in the label the tags in use on every active board with their non-archived
  project counts.
- **Validation:** `test` — the project form through the pilot, with a multi-board registry and
  hostile/missing boards.
- **Numeric pass threshold:** all LLR-5604.n thresholds.
- **Acceptance test(s):** AT-5605.
- **Negative control:** count an archived project's tag in the in-use label; `acme` reads 4
  instead of 3 (`in_use.label`, `in_use.archived_excluded`) → TC-5915 RED.

### HLR-5605 — saving the project form writes normalised tags
- **Traceability:** US-5601 · I-T1-2 · commission incT1.
- **Statement:** The system shall write the Tags field's valid normalised tags to the saved project
  on save (new and edit), clear the project's tags and remove the key when the field is empty, and
  change nothing on cancel.
- **Validation:** `test` — the board file through the pilot after `p` and `P` → `e`, and the
  payload through the modal's own buttons.
- **Numeric pass threshold:** all LLR-5605.n thresholds.
- **Acceptance test(s):** AT-5601, AT-5605, AT-5606.
- **Negative control:** append the field's tags to the project's old tags instead of replacing
  them; a removed tag remains in the file → TC-5920 RED.
- **Save failures (E3-T1-10, backlog):** the project form's save keeps the shipped unguarded
  `board.save()` behaviour (`ProjectPicker._on_edited`, `TaskboardApp._on_project_added`); an
  `OSError`/`PermissionError` during save is not caught or rolled back by incT1 — the omission is
  a decision, revisited with its own requirement and negative control in a later increment.

### HLR-5606 — refusals in place for the Tags field
- **Traceability:** US-5601 · commission incT1 · `dates.refusal_notice` style.
- **Statement:** The system shall refuse an invalid entry, more than 8 distinct tags, or a refused
  date on the same save in place — keeping the form open, changing nothing, focusing `#f-tags` for
  a tag refusal, showing the exact notice, and removing control characters from the field before
  reading entries.
- **Validation:** `test` — `alt+s` on the project form through the pilot with notifications.
- **Numeric pass threshold:** all LLR-5606.n thresholds.
- **Acceptance test(s):** AT-5607.
- **Negative control:** silently drop an invalid entry and save the rest; the form dismisses and
  the board changes → TC-5922 RED.

### HLR-5607 — the form's keys and Windows-first input
- **Traceability:** US-5601 · HLR-2407 · LLR-2407.1 · commission "Windows first".
- **Statement:** The system shall keep the shipped project-form keys and key line unchanged, accept
  typed tag characters including Unicode letters through the Tags input on Windows Terminal and
  Linux alike, and bind no new key for tags.
- **Validation:** `test` — the pilot with `p`, `P`, `e`, `tab`, `alt+s`, `escape` and key-by-key
  typing; Textual 8.2.8 source evidence recorded in §7.
- **Numeric pass threshold:** all LLR-5607.n thresholds.
- **Acceptance test(s):** AT-5608.
- **Negative control:** add an `alt+g` tags key or alter the key line; the key line or the keymap
  differs from `project_key_line` → TC-5926 RED.

### HLR-5608 — no other surface changed, no other board written
- **Traceability:** US-5601 · commission "The open board only" · LLR-001.4 · LLR-403.1.
- **Statement:** The system shall keep every view, the kanban/gantt/presentation/report, the
  keymap, the project form's `.modal-grid` geometry and 62-column box unchanged, draw no tags,
  write no board file other than the open board's, and create no sidecar, backup, quarantine or
  temp file in another board's folder.
- **Validation:** `test` — rendered frames with and without tags, the modal geometry, and file
  bytes of every other board through the pilot.
- **Numeric pass threshold:** all LLR-5608.n thresholds.
- **Acceptance test(s):** AT-5605, AT-5608.
- **Negative control:** mount the Tags widgets inside `.modal-grid` or rewrite a peeked board;
  the grid heights or the other board's bytes change → TC-5930 / TC-5931 RED.

## 4. Low-level requirements

### 4.1 The stored shape and the one reader (HLR-5601)

- **LLR-5601.1 — Event.** When a project is saved, the system shall write its tags as the JSON list
  under `"tags"` of normalised tags in stored order only when non-empty, writing no `"tags"` key
  for a project with no tags.
  - Threshold: a project from `Acme, lanzamiento` writes `{"tags": ["acme", "lanzamiento"]}`
    (`examples.json` `stored_shape.with_tags`); a project with no tags writes `{}`
    (`stored_shape.without_tags`, no `"tags"` key); a board file with no tags loads and saves
    byte-identical; 3/3.
  - *NC:* always write `"tags": []` → the no-tag project gains `"tags": []`: RED. (TC-5901)
- **LLR-5601.2 — Ubiquitous.** The system shall read a project's tags through
  `models.project_tags(project)` as a tuple of normalised tags in stored order with duplicates
  removed (first kept), returning `()` when the project is `None`, is not a `Project`, or holds no
  readable value; a legacy `extra["tags"]` value is read only when the `tags` attribute is absent,
  never when the field is present and empty.
  - Threshold: stored `["Acme", "beta", "ACME", "diseño"]` → `("acme", "beta", "diseño")`
    (`examples.json` `stored[0]`); `["lanzamiento q1"]` → `("lanzamiento", "q1")` (`stored[1]`);
    `[]` → `()` (`stored[2]`); `project_tags(None)` → `()` (`project_tags.none`); a non-Project
    (`{}` and `7`) → `()` (`project_tags.non_project_dict`, `project_tags.non_project_int`); a
    project with `tags` `[]` and legacy `extra["tags"]` `["old"]` → `()`
    (`project_tags.empty_field_with_legacy_extra`); a legacy object with no `tags` attribute and
    `extra["tags"]` `["Acme"]` → `("acme",)` (`project_tags.legacy_absent_field`); 7/7.
  - *NC:* return the stored strings as-is → `Acme` and the duplicate survive, or resurrect
    `extra["tags"]` when the field is present and empty → `old` appears: RED. (TC-5902)

### 4.2 Normalisation (HLR-5602)

- **LLR-5602.1 — Ubiquitous.** The system shall remove control characters from tag text, Unicode
  NFC-normalise it, and for each entry trim it, ignore one leading `#` and lower-case it with
  Unicode lower-casing.
  - Threshold: `Acme` → `acme`; `ACME ` → `acme`; `#acme` → `acme`; `DISEÑO` → `diseño`;
    `ac\x07me` → `acme`; 5/5 (`examples.json` `normalization` rows 0, 2, 4, 6, 12).
  - *NC:* keep case → `Acme` is not `acme`: RED. (TC-5903)
- **LLR-5602.2 — Ubiquitous.** The system shall split tag text on commas and whitespace into
  entries, ignore empty entries and a piece that is exactly `#`, and normalise each token as its
  own entry.
  - Threshold: `lanzamiento q1` → `("lanzamiento", "q1")`; `acme, lanzamiento` →
    `("acme", "lanzamiento")`; `Acme,  ACME ` → `("acme",)`; `,,` → `()` (`examples.json`
    `normalization` row 22); `#` → `()` (`normalization` row 23); 5/5 (`examples.json`
    `normalization` rows 3, 7, 8, 22, 23 and `stored[1]`).
  - *NC:* split on commas only → `lanzamiento q1` is one invalid entry and refused: RED.
    (TC-5904)
- **LLR-5602.3 — Ubiquitous.** The system shall accept a tag of 1 to 24 characters
  (`examples.json` `max_tag_len`), each a Unicode letter, a decimal digit, hyphen `-` or
  underscore `_`, starting and ending with a letter or digit, and not accept any other tag text
  as a tag.
  - Threshold: `acme-corp`, `acme_2`, `diseño`, `a` repeated 24 times are valid; `-acme`,
    `acme-`, `acme/corp`, `##acme`, `a` repeated 25 times are not (9/9: `examples.json`
    `normalization` rows 1, 5, 10, 11, 13, 14, 15, 16, 17).
  - *NC:* allow a leading hyphen → `-acme` is accepted: RED. (TC-5905)
- **LLR-5602.4 — Ubiquitous.** The system shall remove duplicate tags keeping the first occurrence
  and keep the order of the remaining tags.
  - Threshold: `acme, beta, acme, diseño` → `("acme", "beta", "diseño")` (`examples.json`
    `normalization` row 9); stored `["Acme", "beta", "ACME", "diseño"]` → the same
    (`stored[0]`); 2/2.
  - *NC:* keep the last occurrence → the order becomes `beta, diseño, acme`: RED. (TC-5906)
- **LLR-5602.5 — Ubiquitous.** The system shall keep at most 8 tags (`examples.json` `max_tags`)
  on a project, the first 8 valid tags in order, dropping later tags when reading a stored list.
  - Threshold: stored list `["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10",
    "t11"]` → `("t0", …, "t7")` (`examples.json` `hostile.over_max.tags`); 5,000 stored entries
    (`hostile.thousands`) → `("tag0", …, "tag7")`; the field `a, b, c, d, e, f, g, h` is accepted
    with 8 tags (`normalization` row 19); 3/3.
  - *NC:* keep every entry → 12 tags returned for `over_max`: RED. (TC-5907)

### 4.3 Hostile stored values and `team.json` (HLR-5603)

- **LLR-5603.1 — If a project's stored `tags` value is not a list, then the system shall read the
  project as holding no tags, never raising.**
  - Threshold: `"acme"`, `{"acme": 1}`, `7`, `true` and `null` each load the project with
    `project_tags` `()` and a clean load report; 5/5 (`examples.json` `hostile.not_list`).
  - *NC:* iterate the value as a list → `"acme"` yields characters or raises: RED. (TC-5908)
- **LLR-5603.2 — If a stored tags list holds a non-string entry, then the system shall ignore that
  entry and keep the string entries, without recursing into a nested list.**
  - Threshold: `["acme", 7, null, true, {"x": 1}, ["nested"]]` → `("acme",)` (`examples.json`
    `hostile.non_strings.tags`); `[["acme"], "beta"]` → `("beta",)` (`hostile.nested.tags`);
    2/2.
  - *NC:* flatten the nested list → `("acme", "beta")`: RED. (TC-5909)
- **LLR-5603.3 — If a stored tag string holds a control character, then the system shall remove
  the control character before normalising the entry.**
  - Threshold: `["ac\x07me", "be\x00ta", "diseño"]` → `("acme", "beta", "diseño")`
    (`examples.json` `hostile.controls.tags`); 1/1.
  - *NC:* keep the BEL in the tag → `"ac\x07me"` is kept or dropped instead of `acme`: RED.
    (TC-5910)
- **LLR-5603.4 — If a stored tag entry is longer than 24 characters (`examples.json`
  `max_tag_len`), then the system shall ignore that entry, never truncating it into a tag.**
  - Threshold: `["a" repeated 100,000 times, "acme"]` → `("acme",)` (`examples.json`
    `hostile.huge.tags`); a 25-character stored string → `()`; 2/2.
  - *NC:* truncate to 24 characters → the huge entry becomes `"a"` × 24: RED. (TC-5911)
- **LLR-5603.5 — If a stored tags list holds thousands of entries, then the system shall read it
  totally, keeping the first 8 valid entries in order and never raising.**
  - Threshold: 5,000 entries `tag0 … tag4999` → `("tag0", "tag1", "tag2", "tag3", "tag4", "tag5",
    "tag6", "tag7")`, the board opens without a rescue (`examples.json` `hostile.thousands.tags`);
    1/1.
  - *NC:* concatenate every valid entry without the cap → 5,000 tags returned: RED. (TC-5912)
- **LLR-5603.6 — If a project entry comes from a teammate's `team.json`, then the system shall
  read its `tags` through the same loading rule, giving a new synced project its normalised tags.**
  - Threshold: a `team.json` project `{"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"],
    "diseño"]}` new to the board → tags `("acme", "diseño")` (`examples.json`
    `hostile.non_strings` plus `stored[0]`); 1/1.
  - *NC:* let `apply_config_to_board` copy the synced tags raw → `Acme` or `7` appears: RED.
    (TC-5913)
- **LLR-5603.7 — If a project entry from a teammate's `team.json` matches an existing project on
  the board, then the system shall leave the existing project's tags unchanged.**
  - Threshold: an existing project holding `["old"]` against a synced `["new"]` keeps `("old",)`;
    1/1.
  - *NC:* overwrite the existing project's tags with the synced tags → `new` appears: RED.
    (TC-5932)
- **LLR-5603.8 — If a synced `team.json` project carries a hostile `tags` value, then the system
  shall read it through the same loading rule without raising.**
  - Threshold: a `team.json` project with `"tags": 7` new to the board → `()` (`examples.json`
    `hostile.not_list`); 1/1.
  - *NC:* pass the synced `tags` value to a reader that raises on a non-list → the sync raises:
    RED. (TC-5933)

### 4.4 The form's field and in-use label (HLR-5604)

- **LLR-5604.1 — Event.** When the project form opens — for a new project with `p` or for an
  existing one with `P` → `e` — the system shall show a `Tags` label and the `#f-tags` input
  directly under the Name field, with placeholder `acme, lanzamiento`
  (`examples.json` `prefill.placeholder`) and the input prefilled with the project's normalised
  tags joined by `, ` from `project_tags(project)` — or `""` when the form's `project` is `None`.
  - Threshold: an existing project holding `["Diseño", "ACME"]` → `#f-tags` value
    `diseño, acme` (`examples.json` `prefill.with_tags`); one holding `["lanzamiento"]` →
    `lanzamiento` (`prefill.single`); a new project (`project` is `None`) → `project_tags(None)`
    `()` and `#f-tags` value `""` (`project_tags.none`, `prefill.none`); placeholder exact
    (`prefill.placeholder`); 4/4.
  - *NC:* prefill the raw stored strings → `Diseño, ACME`: RED. (TC-5914)
- **LLR-5604.2 — State.** While the project form is open, the system shall show in the `Tags` label
  the tags in use as `Tags  · in use: <tag> <count>` entries joined by ` · ` ordered by count
  descending then tag ascending, or `Tags  · in use: none` when there are none.
  - Threshold: the three-board fixture with an archived project → plain label
    `Tags  · in use: acme 3 · globex 2 · lanzamiento 2` (`examples.json` `in_use.label`); a board
    set with no tags → `Tags  · in use: none` (`in_use.label_none`); 2/2.
  - *NC:* count archived projects → `acme 4` instead of 3: RED. (TC-5915)
- **LLR-5604.3 — State.** While the project form is open, the system shall count for each tag in
  the in-use label every non-archived project holding that tag on each active board, reading the
  open board as the caller passes it (the real open board, never a composed lens board) as the app
  holds it, and each other board's file exactly once without writing it or creating any sidecar,
  backup, quarantine or temp file beside it.
  - Threshold: the fixture's archived project holding `acme` and `viejo` is excluded
    (`examples.json` `in_use.archived_excluded`, counts `in_use.counts`); a project holding
    duplicates counts once per tag; the unsaved in-memory open board's new tag appears; the other
    boards' files are byte-identical after opening the form; each other active board is read once
    and its folder holds the same entries (no sidecar, backup, quarantine or temp file) with
    mtimes unchanged; 5/5.
  - *NC:* save a peeked board or let `Board.load` quarantine a mid-replace read while gathering →
    that board's bytes change or a `.corrupt` sidecar appears: RED. (TC-5916)
- **LLR-5604.4 — If an active board's file is missing, unreadable, or cannot be opened
  (`OSError`, `PermissionError`), then the system shall leave that board out of the in-use list and
  keep the project form open.**
  - Threshold: a registry holding the open board plus a missing file, an unreadable file and a
    `PermissionError` path → the form opens with the open board's counts only, no traceback; a
    Windows-style path `G:\work\board.json` for a missing board is read as given (no rebase) and
    skipped without error; 2/2.
  - *NC:* call `Board.load` without catching → the missing board raises and the form does not
    open: RED. (TC-5917)
- **LLR-5604.5 — State.** While the project form is open, the system shall paint every tag and count
  of the in-use label whole inside the 62-column box (`examples.json` `project_box_width`),
  wrapping when the list is wider than the box and never cutting a tag or parsing its text as
  markup, with `#f-tags-label` constrained to `width: 100%; height: auto` so its region stays
  within the box.
  - Threshold: the 12-tag fixture (`examples.json` `in_use.twelve`) → `#f-tags-label`'s plain text
    equals `in_use.twelve.label` with all 12 `<tag> <count>` entries whole, its region width is at
    most 56 (`in_use.twelve.label_width_max`) and it renders in at least 2 rows
    (`in_use.twelve.wrapped_rows`, wrapped at `in_use.twelve.wrap_width`); the form box's outer
    width is 62 (`examples.json` `project_box_width`); the label is `Label(Text(...), id="f-tags-label")`
    built from pieces with the rule `#f-tags-label { width: 100%; height: auto; }` in
    `ProjectModal.DEFAULT_CSS` and no markup error occurs; 3/3.
  - *NC:* cut the label to one row with ellipsis or leave `Label` at its default `width: auto` →
    some tags are absent or the label runs wider than the box: RED. (TC-5918)

### 4.5 Saving (HLR-5605)

- **LLR-5605.1 — Event.** When the project form saves a new project whose Tags field is valid, the
  system shall create the project with the normalised tags, writing the `"tags"` list in the board
  file only when non-empty.
  - Threshold: new project `App móvil` with Tags `Acme, lanzamiento` → the board file's project
    holds `"tags": ["acme", "lanzamiento"]` (`examples.json` `stored_shape.with_tags`); with an
    empty Tags field the file holds no `"tags"` key (`stored_shape.without_tags`); 2/2.
  - *NC:* save the typed text as written → `["Acme", "lanzamiento"]`: RED. (TC-5919)
- **LLR-5605.2 — Event.** When the project form saves an existing project whose Tags field is
  valid, the system shall replace the project's tags with the field's normalised tags while
  keeping its other saved fields, removing the `"tags"` key when the field is empty.
  - Threshold: an existing project holding `["old"]`, edited with Tags `Acme, diseño, acme` → the
    file holds `["acme", "diseño"]` and the name/color/status/dates/date_links/country are
    unchanged; clearing the field → the file holds no `"tags"` key; 2/2.
  - *NC:* append the new tags to the old list → `old` remains in the file: RED. (TC-5920)
- **LLR-5605.3 — Event.** When the project form is cancelled (`escape` or Cancel), the system shall
  dismiss the form without changing the project's tags or the board file.
  - Threshold: edit a project holding `["old"]`, type `acme` in `#f-tags`, press `escape` → the
    board file's bytes are unchanged and the project still reads `("old",)`; a new project typed
    with `acme` then cancelled adds no project; 2/2.
  - *NC:* save the form on `escape` → the file changes or the new project appears: RED. (TC-5921)

### 4.6 Refusals (HLR-5606)

- **LLR-5606.1 — If an entry in the Tags field is not valid tag text, then the system shall keep
  the project form open, change nothing, focus `#f-tags`, and show the exact refusal notice.**
  - Threshold: `acme/corp` → the notice reads
    `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).`
    (`examples.json` `messages.invalid_echo`); a 25-character entry → the full notice with the
    entry echoed (`messages.invalid_too_long_echo`); a 100,000-character entry → the short notice
    without the text (`messages.invalid_no_echo`); in each arm the modal stays open, the board
    file is unchanged and `#f-tags` has focus; 3/3.
  - *NC:* silently drop the invalid entry and dismiss the form → the project is saved with the
    remaining tags: RED. (TC-5922)
- **LLR-5606.2 — If the Tags field holds more than 8 distinct valid tags (`examples.json`
  `max_tags`), then the system shall keep the project form open, change nothing, focus `#f-tags`,
  and show `Too many tags — a project takes at most 8.`**
  - Threshold: `a, b, c, d, e, f, g, h, i` (9 distinct) → notice
    `Too many tags — a project takes at most 8.` (`examples.json` `messages.too_many`), the modal
    stays open and the board file is unchanged; 10,000 comma-separated tags → the same notice
    within the normal pause, no freeze; `acme, Acme, acme, ACME, acme, acme, acme, acme, acme`
    (9 entries, one distinct tag) → accepted with `["acme"]`; 3/3.
  - *NC:* silently keep the first 8 and dismiss → the form saves 8 tags: RED. (TC-5923)
- **LLR-5606.3 — If the Tags field holds a control character, then the system shall remove it
  before reading entries.**
  - Threshold: `ac\x07me, be\x00ta` saved on a project → the board file holds
    `"tags": ["acme", "beta"]` (`examples.json` `hostile.controls.tags`); 1/1.
  - *NC:* store the control byte in the tag → the file holds `"ac\x07me"` or refuses a valid
    cleaned entry: RED. (TC-5924)
- **LLR-5606.4 — If a date field is refused on the same save as Tags, then the system shall leave
  the project form open, write neither the date nor the tags, and show the shipped date refusal
  notice.**
  - Threshold: edit a project with `#f-start` `banana` and `#f-tags` `acme`, press `alt+s` → the
    form stays open, the date refusal notice appears, and the board file's bytes are unchanged;
    1/1.
  - *NC:* apply the tags before validating the dates → the file changes or the tag is saved: RED.
    (TC-5925)
- **LLR-5606.5 — If Tags is refused on the same save as a valid date, then the system shall leave
  the project form open, write neither the date nor the tags, and show the tag refusal notice.**
  - Threshold: with a valid date and Tags `acme/corp`, press `alt+s` → the form stays open, the
    tag notice `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24
    characters).` appears (`examples.json` `messages.invalid_echo`), and the board file's bytes are
    unchanged; 1/1.
  - *NC:* apply the date before validating the tags → the file changes or the date is saved: RED.
    (TC-5934)

### 4.7 Keys, Windows-first input and unchanged seat (HLR-5607)

- **LLR-5607.1 — State.** While the project form is open, the system shall keep the shipped keys:
  `p` opens the new form, `P` then `e` opens the edit form, `alt+s` saves and `escape` cancels.
  - Threshold: after `p` the form opens on its box; after `P` → `e` on a project the form opens;
    `alt+s` saves; `escape` cancels; 4/4.
  - *NC:* add an `alt+g` tags key or remap `p`/`P`/`e` → the bound keys differ: RED. (TC-5926)
- **LLR-5607.2 — Ubiquitous.** The system shall accept typed tag characters — Unicode letters
  such as `ñ`, digits, `-`, `_`, `,`, space and `#` — in `#f-tags` and save them with `alt+s`
  or by `tab` to Save and `enter`.
  - Threshold: typing `diseño, Acme-2 #q1` key by key into `#f-tags` then `alt+s` → saved tags
    `["diseño", "acme-2", "q1"]` (`examples.json` `normalization[21]`);
    `tab` to the Save button then `enter` on the same field yields the same payload; 2/2.
  - *NC:* filter out non-ASCII characters from the field → `diseño` is lost: RED. (TC-5927)
- **LLR-5607.3 — Ubiquitous.** The system shall keep the shipped `p` (new project), `P` (projects
  list) and `e` (edit project) keys unchanged and bind no key for tags other than incT3's tag
  picker (`tag_lens`, I-T3-2). *(R-E4-1: amended at integration — the key list itself is not
  pinned, because sibling increments add keys.)*
  - Threshold: the keymap has `p` → `add_project`, `P` → `manage_projects`, and `ProjectPicker`'s
    `e` → `edit`; no keymap entry's action names tags except `tag_lens`; pressing `p` opens `ProjectModal` and
    `P` then `e` opens `ProjectModal`; 3/3.
  - *NC:* add a `t` binding whose action edits tags (for example `tags_edit`) → a keymap entry's
    action names tags other than `tag_lens`: RED. (TC-5928)
- **LLR-5607.4 — State.** While the project form is open, the system shall move focus with `tab`
  through Name, Tags and the remaining fields in order.
  - Threshold: after `p`, the first three `tab` presses focus `#f-name`, then `#f-tags`, then
    `#f-color` in order; 1/1.
  - *NC:* skip `#f-tags` in the tab order → the second `tab` reaches `#f-color`: RED. (TC-5935)
- **LLR-5607.5 — State.** While the project form is open, the system shall show the shipped key
  line `alt+s save   alt+t start   alt+d due   esc cancel` (`examples.json` `project_key_line`).
  - Threshold: at 118×30 the project dialog's key line equals `examples.json` `project_key_line`;
    at 80×24 it also equals `project_key_line`; 2/2.
  - *NC:* change a word in the key line → it differs from `project_key_line`: RED. (TC-5936)

### 4.8 Scope guards (HLR-5608)

- **LLR-5608.1 — State.** While a board holds tagged projects, the system shall draw tags nowhere
  else: the kanban, gantt, lanes, presentation, report and keymap render byte-identically to the
  same board without tags.
  - Threshold: rendered kanban, gantt and presentation frames of the three-board fixture with
    project tags, and of the same fixture with every `tags` key removed, are equal, for each of the
    kanban, the gantt and the presentation; 3/3. *(R-E4-1: the keymap clause moved to LLR-5607.3.)*
  - *NC:* paint a `#tag` on a kanban band → the frame differs: RED. (TC-5929)
- **LLR-5608.2 — State.** While the project form is open, the system shall keep its `.modal-grid`
  cell geometry and 62-column box unchanged, placing the `Tags` label and `#f-tags` outside
  `.modal-grid` under Name.
  - Threshold: the project form's box outer width is 62 (`examples.json`
    `project_box_width`); `.modal-grid`'s children heights equal the shipped
    `[2, 3, 2, 3, 2, 3, 2, 3, 2, 3]`; neither `#f-tags` nor `#f-tags-label` is a child of
    `.modal-grid`; the project key line is unchanged (`examples.json` `project_key_line`); 3/3.
  - *NC:* mount the Tags widgets inside `.modal-grid` → the grid's children count or heights
    differ: RED. (TC-5930)
- **LLR-5608.3 — Ubiquitous.** The system shall write no board file other than the open board's
  when opening the project form, building the in-use label, or saving, and create no sidecar,
  backup, quarantine or temp file in any other board's folder.
  - Threshold: a three-board registry, open the form with `p`, type `acme`, `alt+s` → only the
    open board's file bytes change; the other two boards' bytes and mtimes are unchanged and their
    folders hold the same entries (no sidecar, backup, quarantine or temp file); 1/1.
  - *NC:* save a peeked board or quarantine a mid-replace read while building the in-use label →
    another board's bytes change or a `.corrupt` sidecar appears: RED. (TC-5931)

## 5. Acceptance tests (black-box, through keys)

Every AT runs `TaskboardApp` in pytest (`app.run_test`) over boards in `tmp_path`, pressing the
real keys (`p`, `P`, `e`, `tab`, `alt+s`, `escape`, typed characters); `tests/conftest.py` already
points `Path.home()` at a temporary folder. The project form is opened for a new project with `p`,
and for an existing one with `P` then `e` on the highlighted project.

- **AT-5601** — stored shape and round-trip. On an existing board file with no `tags` keys, open the
  app, create a project `App móvil` with Tags `Acme, lanzamiento` (`p`, `tab`, type Name, `tab`,
  type Tags, `alt+s`): the board file holds that project with `"tags": ["acme", "lanzamiento"]`
  (`examples.json` `stored_shape.with_tags`); a second new project with an empty Tags field holds
  no `"tags"` key (`stored_shape.without_tags`); a board file with no tags, loaded and saved by the
  app, is byte-identical.
  - Covers HLR-5601, LLR-5601.1, LLR-5601.2, LLR-5605.1.
- **AT-5602** — normalisation through the form. Edit a project with `P` → `e`, focus `#f-tags`,
  type `Acme, ACME , lanzamiento q1, #diseño`, press `alt+s`: the file holds
  `["acme", "lanzamiento", "q1", "diseño"]`; repeat with `acme, beta, acme, diseño` → the file
  holds `["acme", "beta", "diseño"]` (`examples.json` `normalization` rows 3, 4, 5, 8, 9); a field
  with 8 distinct tags saves all 8 (`normalization` row 19).
  - Covers HLR-5602, LLR-5602.1, LLR-5602.2, LLR-5602.3, LLR-5602.4, LLR-5602.5.
- **AT-5603** — a hostile board file opens and saves safely. Write a raw board whose projects hold
  `"tags": "acme"`, `"tags": 7`, `"tags": ["acme", 7, null, true, {"x": 1}, ["nested"]]`,
  `"tags": ["ac\x07me", "be\x00ta", "diseño"]`, `"tags": ["a"×100,000, "acme"]`, `"tags": [t0 …
  tag4999]`: open the app, press `P` → `e` on each project — each form opens with no traceback,
  the prefills read `()`, `()`, `acme`, `acme, beta, diseño`, `acme`, `tag0, …, tag7`; saving the
  last project writes only the 8 tags.
  - Covers HLR-5603, LLR-5603.1, LLR-5603.2, LLR-5603.3, LLR-5603.4, LLR-5603.5.
- **AT-5604** — a teammate's `team.json` project. A home whose board settings point to a temporary
  shared folder holding `team.json` with a shared project `{"id": "p1", "name": "Shared", "tags":
  ["Acme", 7, ["x"], "diseño"]}`: start the app (the team config applies to the board), open `P`,
  the project `Shared` is listed; `e` opens its edit form with `#f-tags` reading `acme, diseño`;
  a second project in `team.json` with `"tags": 7` opens with an empty field and no traceback; an
  existing project on the board holding `["old"]` against a synced `["new"]` keeps `old`.
  - Covers HLR-5603, LLR-5603.6, LLR-5603.7, LLR-5603.8.
- **AT-5605** — the new-project form, its label and the open board only. Three-board fixture
  (Desarrollo, Comercial, Operación) with the `acme`/`globex`/`lanzamiento` projects and an
  archived project holding `acme`: press `p` → the `Tags` label reads
  `Tags  · in use: acme 3 · globex 2 · lanzamiento 2` (`examples.json` `in_use.label`), `#f-tags`
  is directly under Name with placeholder `acme, lanzamiento`, the box is 62 columns; type
  `diseño` in `#f-tags`, `alt+s` → the new project is created with `"tags": ["diseño"]`; the other
  two board files are byte-identical, their folders hold the same entries and mtimes; the
  kanban/gantt frames are identical to the same board without tags.
  - Hostile/missing boards arm: over a registry holding the three-board fixture plus a missing
    path, an invalid-JSON file, a chmod-000/`PermissionError` path and `G:\work\board.json`, press
    `p` → the form opens with the open board's counts only (`examples.json`
    `in_use.open_only.label`, `in_use.open_only.counts`), no traceback, no notice, and no file is
    written beside the other boards (folder entries and mtimes unchanged) (TC-5917).
  - Covers HLR-5604, HLR-5605, HLR-5608, LLR-5604.1, LLR-5604.2, LLR-5604.3, LLR-5604.4,
    LLR-5604.5, LLR-5605.1, LLR-5608.1, LLR-5608.3.
- **AT-5606** — editing, clearing and cancelling. On a project holding `["Diseño", "ACME"]`:
  `P` → `e` → `#f-tags` reads `diseño, acme` (`examples.json` `prefill.with_tags`); set it to
  `Acme, diseño, acme`, `alt+s` → the file holds `["acme", "diseño"]` and the other fields are
  unchanged; open again, clear `#f-tags`, `alt+s` → the file holds no `"tags"` key; open again,
  type `old`, press `escape` → the file's bytes are unchanged.
  - Covers HLR-5605, LLR-5604.1, LLR-5605.2, LLR-5605.3.
- **AT-5607** — refusals in place. Open the edit form with `#f-tags`:
  - `acme/corp`, `alt+s` → the form stays open, `#f-tags` has focus, one notice reads
    `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).`
    (`examples.json` `messages.invalid_echo`), the board file is unchanged;
  - a 25-character entry → the full notice echoes it (`messages.invalid_too_long_echo`); a
    100,000-character entry → the short notice (`messages.invalid_no_echo`);
  - `a, b, c, d, e, f, g, h, i` → `Too many tags — a project takes at most 8.`
    (`messages.too_many`);
  - `ac\x07me, be\x00ta` → saves `["acme", "beta"]` (`examples.json` `hostile.controls.tags`);
  - `#f-start` `banana` with `#f-tags` `acme`, `alt+s` → the form stays open, the date notice
    appears, the file is unchanged;
  - a valid date with Tags `acme/corp`, `alt+s` → the form stays open, the tag notice appears,
    the file is unchanged.
  - Covers HLR-5606, LLR-5606.1, LLR-5606.2, LLR-5606.3, LLR-5606.4, LLR-5606.5.
- **AT-5608** — keys, geometry and Windows-first input. At 118×30 and 80×24:
  - `p` opens `ProjectModal` on its box; `tab` reaches `#f-name`, a second `tab` reaches
    `#f-tags`, a third `tab` reaches `#f-color`; typing `diseño, Acme-2 #q1` key by key then
    `alt+s` saves `["diseño", "acme-2", "q1"]`; the same field saved by `tab` to Save and `enter`
    gives the same tags;
  - `P` → `e` opens `ProjectModal` on the highlighted project;
  - the project dialog's key line equals `examples.json` `project_key_line`; its box outer width
    is 62; `.modal-grid` children heights are `[2, 3, 2, 3, 2, 3, 2, 3, 2, 3]` and neither Tags
    widget is a child of `.modal-grid`; no keymap entry mentions tags.
  - Covers HLR-5607, HLR-5608, LLR-5607.1, LLR-5607.2, LLR-5607.3, LLR-5607.4, LLR-5607.5,
    LLR-5608.2.

## 6. Slice of functions to change (verified at file:line on `dc9f7ed` snapshot)

| # | file | function | change | requirements |
|---|---|---|---|---|
| 1 | models.py | `strip_controls` (`530`) is reused; new `normalise_tags(value)` / `tag_refusal(entry)` / `tag_use_label(pairs)` beside `Project` (`963`) and constants `TAG_MAX_LEN = 24`, `TAGS_MAX = 8` | new: `normalise_tags` loops `normalise_tag_entry` over entries split on commas and whitespace, allowed chars, caps, dedupe, total read over any stored value; exact refusal notices; in-use label formatter | LLR-5601.2, LLR-5602.1–.5, LLR-5603.1–.5, LLR-5604.2, LLR-5606.1–.3 |
| 1a | models.py | `normalise_tag_entry(entry)` (new, beside `normalise_tags`) | new: one tag entry → canonical tag or `None`; exact order `strip_controls` → NFC → trim → drop one leading `#` → lower-case → validate 1..24 characters of `L*`/`Nd`/`-`/`_` starting and ending alphanumeric; a piece that is exactly `#` is empty (`None`) | LLR-5602.1, LLR-5602.3, LLR-5606.3 |
| 1b | models.py | `parse_tag_field(text)` (new, beside `normalise_tags`) | new: the form field's reading; `strip_controls` → NFC → split on `[,\s]+` → each token through `normalise_tag_entry`; empty tokens and a piece exactly `#` ignored; first invalid token returns `tag_refusal(token)`; more than `TAGS_MAX` distinct returns `Too many tags — a project takes at most 8.`; duplicates keep first, order kept; returns `(tuple(tags), notice or None)` | LLR-5602.2, LLR-5602.4, LLR-5602.5, LLR-5604.1, LLR-5606.1–.3, LLR-5607.2 |
| 2 | models.py | `project_tags(project)` (new, I-T1-1) | new: the one reader; normalised tuple in stored order, no duplicates; `()` for `None`, for a non-Project, and for an absent/unreadable value; legacy `extra["tags"]` only when the `tags` attribute is absent, never when present and empty; total | LLR-5601.2, LLR-5603.1–.5, LLR-5604.1, LLR-5604.3 |
| 3 | models.py | `Project` dataclass (`964-978`) and `_PROJECT_KEYS` (`838-839`) | add `tags: list[str]` field (default empty); add `"tags"` to `_PROJECT_KEYS` so the raw value never also lands in `extra` | LLR-5601.1, LLR-5601.2, LLR-5605.1–.2 |
| 4 | models.py | `Project.from_dict` (`981-1000`) | read `d.get("tags")` through `normalise_tags` into the field (total, never raises; applies to board files and `team.json`) | LLR-5601.1, LLR-5603.1–.8 |
| 5 | models.py | `Board._to_dict` (`1207-1228`) | drop `"tags"` when the list is empty; write `list(project_tags(item))` for a project with tags; drop any raw `extra["tags"]` from the serialised dict copy (never mutating `item.extra`) before the merge so it cannot resurrect | LLR-5601.1, LLR-5605.1, LLR-5605.2, LLR-5608.1 |
| 6 | modals.py | `ProjectModal.__init__` (`1604-1609`) | accept optional `tags_in_use=()` (list of `(tag, count)`) and keep it for the label | LLR-5604.2, LLR-5604.3 |
| 7 | modals.py | `ProjectModal.compose` (`1611-1667`) and `ProjectModal.DEFAULT_CSS` | yield `Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")` (plain `Text` built from pieces, never cut) and `Input(value=", ".join(project_tags(p)) if p else "", placeholder="acme, lanzamiento", id="f-tags")` directly under Name, outside `.modal-grid`; add `#f-tags-label { width: 100%; height: auto; }` in `ProjectModal.DEFAULT_CSS`; grid, box width, buttons and key line unchanged | LLR-5604.1–.5, LLR-5608.2 |
| 8 | modals.py | `ProjectModal._save` (`1693-1708`) | after `_read_dates` (a refused date writes neither date nor tags), read `#f-tags` through `parse_tag_field`; on invalid entry or >8 distinct, notify the returned exact notice (`severity="warning"`, `markup=False`), focus `#f-tags`, return without dismissing; on success add `"tags": list(tags)` to the payload | LLR-5605.1–.3, LLR-5606.1–.5, LLR-5607.2 |
| 9 | modals.py | `ProjectPicker.action_edit` (`1793-1798`) | pass `tags_in_use=self.app.tags_in_use(self.board)` (the real open board) into `ProjectModal` | LLR-5604.2, LLR-5604.3 |
| 10 | app.py | `TaskboardApp.tags_in_use(self, open_board)` (new, beside `board_lanes` `894-920` or `action_add_project` `5608`) | new: takes the real open board as `open_board` (never whoever `app.board` is); reads `self.registry.active()`; open entry uses `open_board` as the app holds it; each other active board's file is read once (`read_text` + `json.loads`), skipped on `OSError`/`ValueError`/non-dict without `Board.load`, quarantine, backup or temp write; counts `normalise_tags(d.get("tags"))` over non-archived project dicts; returns `(tag, count)` sorted count descending then tag ascending | LLR-5604.2–.4, LLR-5608.3 |
| 11 | app.py | `TaskboardApp.action_add_project` (`5608-5610`) | pass `tags_in_use=self.tags_in_use(self.board)` (the real open board) into `ProjectModal` | LLR-5604.2, LLR-5607.1, LLR-5607.3 |

**Count:** 13 slice units in 3 source files (`models.py`, `modals.py`, `app.py`), inside the
increment's cap of 4 and the commission's named files.

No change is needed to `ProjectPicker._on_edited` (`modals.py:1800-1816`), `TaskboardApp._on_project_added`
(`app.py:5612-5623`), or `Project.__init__`'s callers: with `tags` as a `Project` field, the
picker's `setattr(proj, k, v)` loop and `Project(**data)` carry the payload's `"tags"` list already
(and `_on_edited` then calls `self.board.save()`). `app.board_lanes` (`app.py:894-920`) stays
unchanged; `tags_in_use` does not call it and instead reads the active registry once per other
board with no `Board.load` and no sidecar write. No keymap, views, report, team_sync or test file
changes in this increment; `team_sync.apply_config_to_board`'s existing field list is not extended
(see Questions / R-E1-1). `ProjectModal`'s key line (`modals.py:1665-1667`), `MODAL_KEYS_W`,
`FORM_KEYS`, `DATE_KEYS`, `.modal`/`.modal-grid` CSS, and `ProjectModal`'s existing widget ids stay
as they are; the new `#f-tags-label { width: 100%; height: auto; }` rule lives in
`ProjectModal.DEFAULT_CSS` (`modals.py`), not in `taskboard.tcss`.

## 7. Windows-first key record

Textual 8.2.8 source inspected in the venv at
`/home/javierg/github/taskboard/.venv/lib/python3.14/site-packages/textual`. On Windows the
`WindowsDriver` starts `win32.EventMonitor` (`textual/drivers/windows_driver.py:103`), which reads
`ReadConsoleInputW` `KEY_EVENT` records and feeds each key-down's `uChar.UnicodeChar` to
`XTermParser` (`textual/drivers/win32.py:268-277`); ordinary characters and letters arrive as their
Unicode character, and `_character_to_key` maps single alphanumeric characters to themselves
(`textual/keys.py:341-355`). `alt+<key>` comes from the parser's ESC-prefix path
(`textual/_xterm_parser.py:465`), pinned for `ESC s` → `alt+s` by the existing batch canon
LLR-4203.16 / `tests/test_colour_pens.py:209`; the app also documents the Windows Terminal probe
and `alt+s` path in `taskboard/modals.py:66-78`.

| key used in incT1 | reaches the app on Windows Terminal? | evidence | fallback |
|---|---|---|---|
| letters/digits/`ñ`/`,`/space/`-`/`_`/`#` typed in `#f-tags` | yes: Unicode `uChar` reaches the focused `Input` as text; no binding lookup | `textual/drivers/win32.py:268-277`; `textual/keys.py:341-355` | `ctrl+v` paste into the field (existing `ProjectModal` binding); no alternative key needed for ASCII |
| `p` (new project) | yes: plain lower-case letter (`uChar` `p`); `KEYMAP` `Key("p", ...)` | `textual/drivers/win32.py:268-277`; `taskboard/keymap.py:150` | `ctrl+p` command palette → `New proj` (`textual/app.py:441`; `keymap.palette_commands`) |
| `P` (projects) | yes: plain upper-case `P` from `uChar` | `textual/drivers/win32.py:268-277`; `taskboard/keymap.py:151` | `ctrl+p` command palette → `Projects` |
| `e` (edit in `ProjectPicker`) | yes: plain lower-case letter | `taskboard/modals.py:1726`; `textual/drivers/win32.py:268-277` | `enter` on the highlighted option (`on_option_list_option_selected`, `modals.py:1790-1791`) |
| `tab` (focus next field/button) | yes: Textual parser's `tab` key (`\t`) reaches focus traversal | `textual/_xterm_parser.py:57`; `textual/drivers/win32.py:268-277` | `shift+tab` backwards; clicking a field/button focuses it |
| `alt+s` (save) | yes: ESC-prefixed `s` → `alt+s`, priority form binding | `textual/_xterm_parser.py:465`; `taskboard/modals.py:562`; LLR-4203.16 / `tests/test_colour_pens.py:209` | `tab` to the Save button then `enter` (or click Save) |
| `enter` (save via button / edit option) | yes: `\r` reaches the focused button/option | `textual/drivers/win32.py:268-277`; `textual/_xterm_parser.py` | click the Save button / open the option |
| `escape` (cancel) | yes: lone ESC → `escape` | `textual/_xterm_parser.py:235-236`; `taskboard/modals.py:1598` | Cancel button (click; `tab` + `enter`) |

No new binding is introduced by incT1, so no key falls outside this record.

## 8. Counts

8 HLR (5601..5608), 36 LLR (5601.1..5608.8), 8 AT (5601..5608), 36 TC (TC-5901..TC-5936);
3 source files, 13 slice units. Every LLR has one exact negative control.

## Amended or superseded canon requirements

| canon id | status | reason / change |
|---|---|---|
| HLR-404 | amended (extended) | `Project` gains `tags`; a synced `team.json` project's `tags` is a field the entry holds and loading a board file accepts, read through `Project.from_dict`'s normalisation (LLR-5603.6). An existing board project's tags are not replaced by `apply_config_to_board`, whose shipped field list (`name`, `color`, `status`, `start_date`, `due_date`, `archived`) is unchanged because `team_sync.py` is outside this increment's slice (see Questions / R-E1-1). |
| LLR-404.1 | amended (extended) | `Project.from_dict` shall read `tags` through the tags loading rule (hostile list/type/control/length/count rules, HLR-5603); the rest of `Project.from_dict` and `apply_config_to_board`'s existing field list stand unchanged. |
| LLR-2102.1 | amended (extended) | `_PROJECT_KEYS` now also includes `tags`; `Board._to_dict` drops `tags` when empty in the shipped `show_in_present`/`present_rank` pattern (LLR-5601.1). `show_in_present` and `present_rank` behaviour is unchanged. |

Checked and left unchanged (active, pinned by the slice and existing tests): `HLR-402` /
`LLR-402.1` (control-byte rule reused), `LLR-001.4` (ProjectModal keeps its 62-column box),
`LLR-403.1` (grid 21-cell label column and details view rules), `HLR-2407` / `LLR-2407.1`
(`alt+s`/`alt+t`/`alt+d`/`esc` and the project key line), `LLR-604.5` (Linked dates select),
`LLR-5424.1`–`LLR-5424.5` (Team select and country storage), `LLR-5545.3` (date placeholders),
and `HLR-2602` / `LLR-2602.1` (write-only-when-set field pattern). No canon requirement is
superseded.

## Questions for the conductor (accepted, R-E1-1 — decisions record)

Each item below was accepted by the conductor in `00-e1-rulings.md` R-E1-1 and is kept as the
decisions record; no question remains open.

1. **Normalisation limits and character set.** The draft proposes tags of 1–24 characters of
   Unicode letters, decimal digits, `-` or `_`, starting and ending with a letter or digit, with at
   most 8 tags per project (`examples.json` `max_tag_len`, `max_tags`). Proposed: keep these
   bounds. If the owner prefers other bounds (for example 20/10), only the two constants and the
   exact notice tail change.
2. **A space inside the Tags field.** The draft splits on commas and whitespace, so `lanzamiento
   q1` becomes two tags (`lanzamiento`, `q1`) and `ACME ` trims to `acme`; a tag cannot contain a
   space. Proposed: accept this (matches "palabras separadas por comas" and the one-word `# tag`
   display used by the prototype and canon). Alternative: refuse the entry and tell the owner to
   use a hyphen.
3. **A leading `#`.** The draft ignores one leading `#` per entry (`#acme` → `acme`; `##acme` is
   refused). Proposed: accept, since `#` is the tag symbol in the owner's verdict, while internal
   `#` stays invalid.
4. **The in-use label's order and archived projects.** The prototype's capture shows
   `acme 3 · lanzamiento 2 · globex 2` (count descending, then insertion order) and its code counts
   every project including archived ones. The draft proposes non-archived projects only and a
   deterministic tie-break by tag ascending, so the fixture label is
   `Tags  · in use: acme 3 · globex 2 · lanzamiento 2` (`examples.json` `in_use.label`). Proposed:
   keep archived excluded and alphabetical tie-break; if archived projects should count, or the
   prototype's tie order is preferred, say which.
5. **Existing projects' tags and `team.json`.** `team_sync.apply_config_to_board` copies only
   `name`, `color`, `status`, `start_date`, `due_date` and `archived` onto an existing project, and
   `team_sync.py` is not in incT1's three source files. The draft therefore requires a new synced
   project to take the normalised tags from `team.json` (via `Project.from_dict`) and an existing
   project to keep its own tags. Proposed: leave existing-project tags untouched in incT1; if
   sync should overwrite them, add `team_sync.py` to incT1's slice or carry it in a follow-up.
6. **Malformed stored tags on the next save.** The draft normalises on load and writes only the
   normalised list on save, so a board file holding hostile/invalid `tags` entries loses those
   entries when that board is next saved; the byte-for-byte round-trip promise is stated only for a
   board with no tags (I-T1-2). Proposed: accept normalisation on save; preserving malformed
   entries verbatim is not required.
7. **Empty field and clearing tags.** The draft makes an empty Tags field save `"tags": []`, which
   removes the key from the file (clear all tags). Proposed: accept; there is no "leave existing
   tags when blank" semantic.
8. **Stored tags seat.** The draft chooses a `Project.tags: list[str]` dataclass field (in
   `_PROJECT_KEYS`), with `models.project_tags(project)` also reading a legacy
   `extra["tags"]` value so both shapes are total. I-T1-2 leaves field-vs-extra to incT1; proposed:
   field, as drafted.
9. **In-use label size.** The draft places no cap on the number of tags listed in the label; the
   form scrolls and the label wraps (LLR-5604.5). Proposed: no cap; if an owner's board could hold
   hundreds of distinct tags, add a `+N more` cut in incT4 or a revision.
