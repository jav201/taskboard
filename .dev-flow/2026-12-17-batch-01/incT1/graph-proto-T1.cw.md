# Code-Wire prototype — incT1 (models.py, modals.py, app.py) — tags on projects

Only the differences from `graph-baseline-T1.cw.md`. TODAY Thursday 2026-12-17; every computed
value (normalised tags, stored and hostile reads, refusal notices, the in-use label, the prefill,
the stored shape, the box width and the key line) is in `incT1/examples/examples.json`, produced
by `incT1/examples/compute_examples.py`. Interfaces honoured as pinned in
`.dev-flow/2026-12-17-batch-01/interfaces.md`: I-T1-1 (`models.project_tags(project)`) and I-T1-2
(`"tags": [...]` in the board file written only when non-empty). The rulings of
`.dev-flow/2026-12-17-batch-01/00-e1-rulings.md` R-E1-1 (Q1-Q9 accepted) stand.

> `strip_controls` and `board_lanes` are unchanged and are not in this map; `normalise_tags`,
> `normalise_tag_entry`, `parse_tag_field`, `ProjectModal._save` and the field's entries call
> `strip_controls`. `ProjectPicker._on_edited` and `TaskboardApp._on_project_added` are unchanged
> too: with `tags` a `Project` field the picker's `setattr` loop and `Project(**data)` carry the
> payload's `"tags"` list, and `_on_edited` then calls `self.board.save()`.
> `team_sync.apply_config_to_board` is unchanged: a new `team.json` project is built through
> `Project.from_dict` (so it takes the normalised tags, LLR-5603.6) and its existing-project field
> list does not include `tags` (so an existing project keeps its own, LLR-5603.7), with hostile
> synced tags read totally (LLR-5603.8). No view, keymap, report or other board's file is touched
> (LLR-5608.1, LLR-5608.3); the project form's `.modal-grid`, box width and key line stay as they
> are (LLR-5607.1, LLR-5608.2); `TaskboardApp.tags_in_use` takes the real open board as an
> argument and reads every other active board's file once with no `Board.load`, quarantine, backup
> or temp write (LLR-5604.3, LLR-5608.3).

## Nodes

normalise_tags
req: HLR-5602, HLR-5603, LLR-5602.1, LLR-5602.2, LLR-5602.3, LLR-5602.4, LLR-5602.5, LLR-5603.1, LLR-5603.2, LLR-5603.3, LLR-5603.4, LLR-5603.5, LLR-5606.3
in: object value
out: tuple[str, ...] tags
func: NEW: total read of any stored tags value — a non-list gives `()`, a non-string entry (nested lists included) is ignored; a string entry has `strip_controls` and NFC applied and is split on commas and whitespace, each token passed to `normalise_tag_entry`; valid tags kept in order with duplicates dropped (first kept), at most TAGS_MAX (8) kept and later ones dropped; never raises
module: taskboard/models.py
examples: (TC-5902) stored `["Acme", "beta", "ACME", "diseño"]` → tags `("acme", "beta", "diseño")`
examples: (TC-5903) stored tag text `Acme` → `("acme",)`; `ACME ` → `("acme",)`; `#acme` → `("acme",)`; `DISEÑO` → `("diseño",)`; `ac\x07me` → `("acme",)`
examples: (TC-5904) stored `["lanzamiento q1"]` → `("lanzamiento", "q1")`; stored entries `acme, lanzamiento` → `("acme", "lanzamiento")`; `Acme,  ACME ` → `("acme",)`; `,,` and `#` → `()`
examples: (TC-5905) `acme-corp`, `acme_2`, `diseño`, `a` repeated `24` times → valid; `-acme`, `acme-`, `acme/corp`, `##acme`, `a` repeated `25` times → invalid, ignored
examples: (TC-5906) entries `acme, beta, acme, diseño` → tags `("acme", "beta", "diseño")` (first kept, order kept)
examples: (TC-5907) stored `["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10", "t11"]` → tags `("t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7")`; field `a, b, c, d, e, f, g, h` → `("a", "b", "c", "d", "e", "f", "g", "h")`, accepted
examples: (TC-5908) stored value `"acme"`, `{"acme": 1}`, `7`, `true`, `null` → tags `()` each, never raising
examples: (TC-5909) stored `["acme", 7, null, true, {"x": 1}, ["nested"]]` → tags `("acme",)`; stored `[["acme"], "beta"]` → tags `("beta",)`
examples: (TC-5910) stored `["ac\x07me", "be\x00ta", "diseño"]` → tags `("acme", "beta", "diseño")`
examples: (TC-5911) stored `["a" × 100000, "acme"]` → tags `("acme",)`; a 25-character stored string → `()`, never truncated
examples: (TC-5912) stored `tag0 … tag4999` (5,000 entries) → tags `("tag0", "tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7")`
examples: (TC-5924) stored `["ac\x07me", "be\x00ta"]` → tags `("acme", "beta")`

normalise_tag_entry
req: HLR-5602, LLR-5602.1, LLR-5602.3, LLR-5606.3
in: str entry
out: str? tag
func: NEW: one tag entry → its canonical tag or `None`; exact order `strip_controls` → NFC → trim → drop one leading `#` → Unicode lower-case → validate 1..TAG_MAX_LEN (24) characters of Unicode letters (`L*`), decimal digits (`Nd`), `-` or `_`, starting and ending with a letter or digit; an entry that is empty after the leading `#` (a piece exactly `#`) gives `None`; never raises
module: taskboard/models.py
examples: (TC-5903) entry `Acme` → `acme`; `ACME ` → `acme`; `#acme` → `acme`; `DISEÑO` → `diseño`; `ac\x07me` → `acme`
examples: (TC-5905) entries `acme-corp`, `acme_2`, `diseño`, `a` × 24 → valid; `-acme`, `acme-`, `acme/corp`, `##acme`, `a` × 25 → `None`
examples: (TC-5924) entries `ac\x07me`, `be\x00ta` → `acme`, `beta`

parse_tag_field
req: HLR-5602, HLR-5606, LLR-5602.1, LLR-5602.2, LLR-5602.3, LLR-5602.4, LLR-5602.5, LLR-5604.1, LLR-5606.1, LLR-5606.2, LLR-5606.3, LLR-5607.2
in: str text
out: tuple(tuple[str, ...] tags, str? notice)
func: NEW: the project form's reading of `#f-tags` — `strip_controls` → NFC → split on `[,\s]+` → each token through `normalise_tag_entry`; empty tokens and a piece exactly `#` are ignored; the first invalid token returns `((), tag_refusal(token))`; more than TAGS_MAX (8) distinct valid tags return `((), Too many tags — a project takes at most 8.)`; duplicates keep the first, order is kept; otherwise `(tuple(tags), None)`; never raises
module: taskboard/models.py
examples: (TC-5904) field `lanzamiento q1` → tags `("lanzamiento", "q1")`; `acme, lanzamiento` → `("acme", "lanzamiento")`; `Acme,  ACME ` → `("acme",)`; `,,` → `()` (`examples.json` `normalization` row 22); `#` → `()` (`normalization` row 23)
examples: (TC-5906) field `acme, beta, acme, diseño` → tags `("acme", "beta", "diseño")`
examples: (TC-5907) field `a, b, c, d, e, f, g, h` → tags `("a", "b", "c", "d", "e", "f", "g", "h")`, no notice
examples: (TC-5922) field `acme/corp` → `((), Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).)`; 25-character entry → full notice; 100000-character entry → short notice
examples: (TC-5923) field `a, b, c, d, e, f, g, h, i` → `((), Too many tags — a project takes at most 8.)`; `acme, Acme, acme, ACME, acme, acme, acme, acme, acme` → `(("acme",), None)`
examples: (TC-5924) field `ac\x07me, be\x00ta` → `(("acme", "beta"), None)`
examples: (TC-5927) field `diseño, Acme-2 #q1` → `(("diseño", "acme-2", "q1"), None)`

tag_refusal
req: HLR-5606, LLR-5606.1
in: str entry
out: str notice
func: NEW: the refusal notice for one invalid entry — the full form echoes the trimmed entry in quotes when it is at most NOTICE_ECHO_MAX (32) characters and holds no control character, else the short form without the text
module: taskboard/models.py
examples: (TC-5922) entry `acme/corp` → notice `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).`
examples: (TC-5922) entry `a` repeated `25` times → notice `Not a tag: "aaaaaaaaaaaaaaaaaaaaaaaaa" — use letters, digits, hyphen or underscore (1-24 characters).`
examples: (TC-5922) entry `a` repeated `100000` times → notice `Not a tag — use letters, digits, hyphen or underscore (1-24 characters).`

tag_use_label
req: HLR-5604, LLR-5604.2, LLR-5604.5
in: list[tuple[str, int]] pairs
out: str label
func: NEW: the `Tags` label's plain text — `Tags  · in use: <tag> <count>` pieces joined by ` · ` in the order given, or `Tags  · in use: none` when the pairs are empty
module: taskboard/models.py
examples: (AT-5605) pairs `(("acme", 3), ("globex", 2), ("lanzamiento", 2))` → label `Tags  · in use: acme 3 · globex 2 · lanzamiento 2`
examples: (AT-5605) pairs `()` → label `Tags  · in use: none`
examples: (TC-5918) 12-tag fixture pairs → label `examples.json` `in_use.twelve.label` with all 12 entries whole, wider than the box (`in_use.twelve.wrapped_rows` = 3 at width 54)

project_tags
req: HLR-5601, HLR-5603, LLR-5601.2, LLR-5603.1, LLR-5603.2, LLR-5603.3, LLR-5603.4, LLR-5603.5, LLR-5603.8, LLR-5604.1, LLR-5604.3
in: Project? project
out: tuple[str, ...] tags
func: NEW: the one reader (I-T1-1): `()` for `None`, for a non-Project, and for an absent or unreadable value; `normalise_tags` over the project's `tags` field when the attribute is present (even when empty — an empty field is never resurrected from `extra`); falls back to a legacy `extra["tags"]` value only when the `tags` attribute is absent; total, never raises
module: taskboard/models.py
examples: (TC-5902) project stored `["Acme", "beta", "ACME", "diseño"]` → tags `("acme", "beta", "diseño")`
examples: (TC-5904) project stored `["lanzamiento q1"]` → tags `("lanzamiento", "q1")`; stored `[]` → tags `()`
examples: (TC-5908) project field or `extra["tags"]` `"acme"`, `{"acme": 1}`, `7`, `true`, `null` → tags `()` each
examples: (TC-5909) project stored `["acme", 7, null, true, {"x": 1}, ["nested"]]` → tags `("acme",)`; `[["acme"], "beta"]` → tags `("beta",)`
examples: (TC-5912) project stored `tag0 … tag4999` → tags `("tag0", "tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7")`
examples: (AT-5606) project stored `["Diseño", "ACME"]` → tags `("diseño", "acme")`, the `#f-tags` prefill `diseño, acme`
examples: (TC-5914) `project_tags(None)` → `()` (`examples.json` `project_tags.none`); non-Project `{}` and `7` → `()` (`project_tags.non_project_dict`, `project_tags.non_project_int`); project with `tags` `[]` and legacy `extra["tags"]` `["old"]` → `()` (`project_tags.empty_field_with_legacy_extra`); legacy object without a `tags` attribute and `extra["tags"]` `["Acme"]` → `("acme",)` (`project_tags.legacy_absent_field`)

Project
req: HLR-5601, HLR-5605, HLR-5608, LLR-5601.1, LLR-5603.7, LLR-5605.1, LLR-5605.2, LLR-5608.1
in: str name; str color = "violet"; str status = "on_track"; bool archived = False; bool pinned = False; str? start_date = None; str? due_date = None; bool show_in_present = True; int? present_rank = None; list[str] tags = field(default_factory=list); dict extra = {}; str id = new
out: Project project
func: CHANGED: adds the `tags: list[str]` field (default empty), so a form payload's `"tags"` is carried by `Project(**data)` (new) and by the picker's `setattr` loop (edit) and no longer lands in `extra`; views never read the field, so rendered frames are unchanged
module: taskboard/models.py
examples: (TC-5901) new project `App móvil` with tags `["acme", "lanzamiento"]` → project.tags `["acme", "lanzamiento"]` and `extra` has no `tags`
examples: (TC-5919) new project with an empty Tags field → project.tags `[]`
examples: (AT-5605) a project whose `tags` is `["acme"]` and the same project with no `tags` → identical kanban, gantt and presentation frames

Project.from_dict
req: HLR-5601, HLR-5603, LLR-5601.1, LLR-5603.1, LLR-5603.2, LLR-5603.3, LLR-5603.4, LLR-5603.5, LLR-5603.6, LLR-5603.7, LLR-5603.8
in: dict d
out: Project project
func: CHANGED: reads `d.get("tags")` through `tags=list(normalise_tags(d.get("tags")))` into `tags` (total, never raises; always a list), so a board file and a teammate's `team.json` project share the loading rule; `tags` is in `_PROJECT_KEYS` so it never also lands in `extra`; the rest of the loading rule is unchanged
module: taskboard/models.py
examples: (AT-5604) team.json project `{"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"], "diseño"]}` → project tags `("acme", "diseño")`
examples: (TC-5913) team.json project with `"tags": 7` → project tags `()`, no raise
examples: (TC-5908) d with `"tags": "acme"`, `{"acme": 1}`, `7`, `true`, `null` → project tags `()`, clean load report
examples: (TC-5909) d with `"tags": ["acme", 7, null, true, {"x": 1}, ["nested"]]` → project tags `("acme",)`; `[["acme"], "beta"]` → `("beta",)`
examples: (TC-5910) d with `"tags": ["ac\x07me", "be\x00ta", "diseño"]` → project tags `("acme", "beta", "diseño")`
examples: (TC-5911) d with `"tags": ["a" × 100000, "acme"]` → project tags `("acme",)`
examples: (TC-5912) d with `"tags": ["tag0", …, "tag4999"]` → project tags `("tag0", "tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7")`

Board._to_dict
req: HLR-5601, HLR-5605, HLR-5608, LLR-5601.1, LLR-5605.1, LLR-5605.2, LLR-5608.1
in: object item; bool with_created = False
out: dict d
func: CHANGED: for a Project, drops `"tags"` when `project_tags(item)` is empty and writes `list(project_tags(item))` when non-empty, after popping any raw `extra["tags"]` from the serialised dict copy (never mutating `item.extra`) so it cannot resurrect; a project with no tags keeps its bytes and a board with no tags saves byte-identical
module: taskboard/models.py
examples: (TC-5901) project tags `("acme", "lanzamiento")` → dict holds `{"tags": ["acme", "lanzamiento"]}`, the stored shape
examples: (TC-5901) project tags `()` → dict has no `"tags"` key (`{}` overall for the record); board with no tags loads and saves byte-identical
examples: (TC-5920) edited project with Tags `acme, beta, acme, diseño` → dict holds `"tags"` `["acme", "beta", "diseño"]`; cleared Tags field → no `"tags"` key, the key is removed
examples: (AT-5605) project holding `tags` `["diseño"]` → the dict holds that list; the same project without tags is drawn identically

ProjectModal.__init__
req: HLR-5604, LLR-5604.2, LLR-5604.3
in: ProjectModal self; Project? project = None; str? board_hint = None; list[tuple[str, int]] tags_in_use = ()
out: None
func: CHANGED: also accepts `tags_in_use` (the `(tag, count)` pairs from `TaskboardApp.tags_in_use`, default empty) and keeps it for the `Tags` label
module: taskboard/modals.py
examples: (AT-5605) `ProjectModal(None, board_hint="", tags_in_use=(("acme", 3), ("globex", 2), ("lanzamiento", 2)))` → self.tags_in_use holds those three pairs

ProjectModal.compose
req: HLR-5604, HLR-5607, HLR-5608, LLR-5604.1, LLR-5604.2, LLR-5604.5, LLR-5607.1, LLR-5607.4, LLR-5607.5, LLR-5608.2
in: ProjectModal self
out: ComposeResult widgets
func: CHANGED: directly under Name and outside `.modal-grid` yields `Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")` — its text a plain `Text` built from pieces, never cut and never parsed as markup — and `Input(value=", ".join(project_tags(p)) if p else "", placeholder="acme, lanzamiento", id="f-tags")` (a new project has `p` `None` and calls `project_tags(p) if p else ()`); `ProjectModal.DEFAULT_CSS` adds `#f-tags-label { width: 100%; height: auto; }` so the label wraps inside the 62-column box; the grid, box width, buttons and key line are unchanged and `#f-name` reaches focus before `#f-tags` then `#f-color`
module: taskboard/modals.py
examples: (AT-5606) project stored `["Diseño", "ACME"]` → #f-tags value `diseño, acme`; project stored `["lanzamiento"]` → value `lanzamiento`; a new project (`p` is `None`) → `project_tags(None)` `()` (`examples.json` `project_tags.none`), value `""`, placeholder `acme, lanzamiento`
examples: (AT-5605) tags_in_use `(("acme", 3), ("globex", 2), ("lanzamiento", 2))` → label plain text `Tags  · in use: acme 3 · globex 2 · lanzamiento 2`; no tags in use → `Tags  · in use: none`
examples: (TC-5918) 12-tag fixture (`examples.json` `in_use.twelve`) → label plain text `in_use.twelve.label` holding all 12 entries, region width ≤ 56 (`in_use.twelve.label_width_max`) and height ≥ 2 rendered rows (`in_use.twelve.wrapped_rows`); the `#f-tags-label` rule imposes `width: 100%; height: auto`
examples: (AT-5608) the project form at `118x30` and `80x24` → box outer width `62`, `.modal-grid` children heights `[2, 3, 2, 3, 2, 3, 2, 3, 2, 3]`, neither `#f-tags` nor `#f-tags-label` in `.modal-grid`, key line `alt+s save   alt+t start   alt+d due   esc cancel`

ProjectModal._save
req: HLR-5605, HLR-5606, HLR-5607, LLR-5605.1, LLR-5605.2, LLR-5605.3, LLR-5606.1, LLR-5606.2, LLR-5606.3, LLR-5606.4, LLR-5606.5, LLR-5607.2
in: ProjectModal self
out: None
func: CHANGED: after `_read_dates` (a refused date returns first, writing neither date nor tags and showing the shipped date notice; a valid date with a refused tag shows the tag notice), reads `#f-tags` through `parse_tag_field` (controls removed, split, `normalise_tag_entry` per token; empty and `#` ignored); when `parse_tag_field` returns a notice (first invalid entry via `tag_refusal` or more than 8 distinct via `Too many tags — a project takes at most 8.`), notifies it warning with `markup=False`, focuses `#f-tags` and returns without dismissing; on success the payload carries `"tags": list(tags)`; cancel (`escape` or Cancel) dismisses `None` so nothing is saved
module: taskboard/modals.py
examples: (TC-5922) Tags `acme/corp`, `alt+s` → notice `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).`, form open, `#f-tags` focused, no payload
examples: (TC-5922) a `25`-character entry → notice `Not a tag: "aaaaaaaaaaaaaaaaaaaaaaaaa" — use letters, digits, hyphen or underscore (1-24 characters).`; a `100000`-character entry → `Not a tag — use letters, digits, hyphen or underscore (1-24 characters).`
examples: (TC-5923) Tags `a, b, c, d, e, f, g, h, i` → notice `Too many tags — a project takes at most 8.`, form open; `10000` comma-separated tags → the same notice; nine entries naming one tag (`acme, Acme, acme, ACME, acme, acme, acme, acme, acme`) → accepted with `["acme"]`
examples: (TC-5924) Tags `ac\x07me, be\x00ta` → payload `"tags"` `["acme", "beta"]`
examples: (TC-5927) Tags `diseño, Acme-2 #q1` saved with `alt+s` or via `tab` to Save and `enter` → payload `"tags"` `["diseño", "acme-2", "q1"]`
examples: (TC-5925) `#f-start` `banana` with Tags `acme`, `alt+s` → the date refusal notice, form open, no payload; valid date with Tags `acme/corp` → the tag notice `Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).`, no payload
examples: (AT-5606) empty Tags field, `alt+s` → payload `"tags"` `[]`; `escape` after typing `acme` → no payload, the project's tags stay `("acme", "beta", "diseño")`

ProjectPicker.action_edit
req: HLR-5604, HLR-5607, LLR-5604.2, LLR-5604.3, LLR-5607.1, LLR-5607.3
in: ProjectPicker self
out: None
func: CHANGED: passes `tags_in_use=self.app.tags_in_use(self.board)` into the `ProjectModal` it pushes for the highlighted project (`e`); `self.board` is the real open board, never a composed lens board; the keys and callback are unchanged
module: taskboard/modals.py
examples: (AT-5605) three-board fixture, `P` then `e` on a project → the edit form's label reads `Tags  · in use: acme 3 · globex 2 · lanzamiento 2`

TaskboardApp.tags_in_use
req: HLR-5604, HLR-5608, LLR-5604.2, LLR-5604.3, LLR-5604.4, LLR-5608.3
in: TaskboardApp self; Board open_board
out: list[tuple[str, int]] pairs
func: NEW: takes the real open board as `open_board` (never whoever `app.board` is, e.g. a composed lens board); reads `self.registry.active()`; the open board entry uses `open_board` as the app holds it; each other active board's file is read ONCE (`read_text` + `json.loads`) and built from that dict, never through `Board.load`, with no quarantine/backup/temp write; an entry whose file is missing, unreadable, invalid JSON or not a dict (`OSError`, `PermissionError`, `ValueError`, non-dict) is skipped without raising and left out; counts each tag of `normalise_tags(d.get("tags"))` once per non-archived project dict on each readable active board; returns `(tag, count)` sorted count descending then tag ascending
module: taskboard/app.py
examples: (AT-5605) three-board fixture with an archived project holding `acme` and `viejo` → pairs `(("acme", 3), ("globex", 2), ("lanzamiento", 2))`, archived excluded so `acme` reads `3` not `4`
examples: (AT-5605) a board set with no tags → pairs `()`; a project holding duplicate tags `["acme", "Acme"]` → counted once
examples: (TC-5917) registry with the open board plus a missing `G:\work\board.json`, an unreadable file and a `PermissionError` path → pairs from the open board's non-archived projects only (`examples.json` `in_use.open_only.label`, `in_use.open_only.counts`), no raise, form opens, no notice
examples: (TC-5916) other active boards read once each while building the label → their files and folder entries stay unchanged and mtimes unchanged, no sidecar/backup/quarantine/temp file
examples: (TC-5931) `p`, Tags `acme`, `alt+s` on a three-board registry → only the open board's file bytes change; the other boards' bytes, folder entries and mtimes are unchanged

TaskboardApp.action_add_project
req: HLR-5604, HLR-5607, LLR-5604.2, LLR-5604.3, LLR-5607.1, LLR-5607.3
in: TaskboardApp self
out: None
func: CHANGED: `p` passes `tags_in_use=self.tags_in_use(self.board)` (the real open board) into `ProjectModal`; `p`, `P` and `e` keep their shipped actions and no keymap entry or binding is added for tags
module: taskboard/app.py
examples: (AT-5608) `p` at `118x30` → `ProjectModal` opens on its `62`-column box with the `Tags` label `Tags  · in use: acme 3 · globex 2 · lanzamiento 2` and `#f-tags` placeholder `acme, lanzamiento`
examples: (TC-5928) the keymap before and after → identical key list, `p` → `add_project`, `P` → `manage_projects`, `e` → `edit`, no entry mentions tags

## Entities

[Data: Project.tags]
in: list[str]
desc: always a list; a project's normalised tags (stored order, no duplicates, at most 8, each 1..24 characters); `"tags"` is written to the board file only when non-empty, `_PROJECT_KEYS` includes `tags`, and `models.project_tags` is the only reader other modules use (I-T1-1, I-T1-2); a form payload carries the normalised list and an empty field clears it

[Data: Project.extra]
in: dict
desc: the unknown project keys kept verbatim; a legacy `extra["tags"]` value is read by `project_tags` only when the `tags` attribute is absent, and is dropped from the serialised dict copy by `Board._to_dict` (never mutating `item.extra`) so it cannot resurrect; `_PROJECT_KEYS` now holds `tags`

[Data: ProjectModal.tags_in_use]
in: list[tuple[str, int]]
desc: the `(tag, count)` pairs from `TaskboardApp.tags_in_use`, sorted count descending then tag ascending, held by the open project form for its `Tags` label (`()` for a caller that passes none)

[Data: TaskboardApp.registry]
in: board registry
desc: the active board entries `board_lanes` reads; only the open board is written, other boards are read by `TaskboardApp.tags_in_use` once per file (`read_text` + `json.loads`, never `Board.load`) and never written, with no quarantine, backup or temp sidecar (LLR-5604.3, LLR-5608.3)

[Interface: ProjectModal Tags field]
desc: `#f-tags-label` and `#f-tags`, directly under `#f-name` and outside `.modal-grid`; placeholder `acme, lanzamiento`; `#f-tags-label { width: 100%; height: auto; }` in `ProjectModal.DEFAULT_CSS`; box outer width 62 and the shipped key line unchanged
offers: (AT-5608) "alt+s save" → ProjectModal._save

## Edges

normalise_tags ──▶ strip_controls
normalise_tags ──▶ normalise_tag_entry
normalise_tag_entry ──▶ strip_controls
parse_tag_field ──▶ strip_controls
parse_tag_field ──▶ normalise_tag_entry
parse_tag_field ──▶ tag_refusal
Project.from_dict ──▶ normalise_tags
project_tags ──▶ normalise_tags
project_tags ──▶ [Data: Project.tags]
project_tags ──▶ [Data: Project.extra]
[Data: Project.tags] ──▶ project_tags
Project ──▶ [Data: Project.tags]
[Data: Project.extra] ──▶ Project
Board._to_dict ──▶ project_tags
Board._to_dict ──▶ [Data: Project.extra]
[Data: Project.tags] ──▶ Board._to_dict
TaskboardApp.tags_in_use ──▶ normalise_tags
TaskboardApp.tags_in_use ──▶ project_tags
[Data: TaskboardApp.registry] ──▶ TaskboardApp.tags_in_use
TaskboardApp.action_add_project ──▶ TaskboardApp.tags_in_use
TaskboardApp.action_add_project ──▶ ProjectModal
ProjectPicker.action_edit ──▶ TaskboardApp.tags_in_use
ProjectPicker.action_edit ──▶ ProjectModal
ProjectModal.__init__ ──▶ [Data: ProjectModal.tags_in_use]
ProjectModal.compose ──▶ [Data: ProjectModal.tags_in_use]
ProjectModal.compose ──▶ tag_use_label
ProjectModal.compose ──▶ project_tags
[Data: Project.tags] ──▶ ProjectModal.compose
ProjectModal._save ──▶ parse_tag_field

### Requirement coverage

> HLR-5601 → project_tags, Project, Project.from_dict, Board._to_dict
> HLR-5602 → normalise_tags, normalise_tag_entry, parse_tag_field
> HLR-5603 → normalise_tags, normalise_tag_entry, project_tags, Project.from_dict
> HLR-5604 → ProjectModal.__init__, ProjectModal.compose, tag_use_label, ProjectPicker.action_edit, TaskboardApp.tags_in_use, TaskboardApp.action_add_project
> HLR-5605 → Project, Board._to_dict, ProjectModal._save
> HLR-5606 → tag_refusal, parse_tag_field, ProjectModal._save
> HLR-5607 → ProjectModal.compose, ProjectModal._save, ProjectPicker.action_edit, TaskboardApp.action_add_project
> HLR-5608 → Project, Board._to_dict, ProjectModal.compose, TaskboardApp.tags_in_use
> LLR-5601.1 → Project, Project.from_dict, Board._to_dict
> LLR-5601.2 → project_tags
> LLR-5602.1 → normalise_tags, normalise_tag_entry, parse_tag_field
> LLR-5602.2 → normalise_tags, parse_tag_field
> LLR-5602.3 → normalise_tags, normalise_tag_entry, parse_tag_field
> LLR-5602.4 → normalise_tags, parse_tag_field
> LLR-5602.5 → normalise_tags, parse_tag_field
> LLR-5603.1 → normalise_tags, project_tags, Project.from_dict
> LLR-5603.2 → normalise_tags, project_tags, Project.from_dict
> LLR-5603.3 → normalise_tags, normalise_tag_entry, project_tags, Project.from_dict
> LLR-5603.4 → normalise_tags, project_tags, Project.from_dict
> LLR-5603.5 → normalise_tags, project_tags, Project.from_dict
> LLR-5603.6 → Project.from_dict
> LLR-5603.7 → Project, Project.from_dict
> LLR-5603.8 → normalise_tags, project_tags, Project.from_dict
> LLR-5604.1 → ProjectModal.compose, project_tags, parse_tag_field
> LLR-5604.2 → tag_use_label, ProjectModal.__init__, ProjectModal.compose, ProjectPicker.action_edit, TaskboardApp.tags_in_use, TaskboardApp.action_add_project
> LLR-5604.3 → project_tags, ProjectModal.__init__, ProjectPicker.action_edit, TaskboardApp.tags_in_use, TaskboardApp.action_add_project
> LLR-5604.4 → TaskboardApp.tags_in_use
> LLR-5604.5 → tag_use_label, ProjectModal.compose
> LLR-5605.1 → Project, ProjectModal._save, Board._to_dict
> LLR-5605.2 → Project, ProjectModal._save, Board._to_dict
> LLR-5605.3 → ProjectModal._save
> LLR-5606.1 → tag_refusal, parse_tag_field, ProjectModal._save
> LLR-5606.2 → parse_tag_field, ProjectModal._save
> LLR-5606.3 → normalise_tags, normalise_tag_entry, parse_tag_field, ProjectModal._save
> LLR-5606.4 → ProjectModal._save
> LLR-5606.5 → parse_tag_field, ProjectModal._save
> LLR-5607.1 → ProjectModal.compose, ProjectPicker.action_edit, TaskboardApp.action_add_project
> LLR-5607.2 → parse_tag_field, ProjectModal._save
> LLR-5607.3 → TaskboardApp.action_add_project, ProjectPicker.action_edit
> LLR-5607.4 → ProjectModal.compose
> LLR-5607.5 → ProjectModal.compose
> LLR-5608.1 → Project, Board._to_dict
> LLR-5608.2 → ProjectModal.compose
> LLR-5608.3 → TaskboardApp.tags_in_use
