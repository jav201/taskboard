# E4 implementer hand-back — incT1 (batch 2026-12-17-batch-01)

Files changed: `taskboard/models.py`, `taskboard/modals.py`, `taskboard/app.py` only.

Every command importing `taskboard` ran with a throwaway HOME
(`HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python ...`). No clipboard or
network access was used. Scratch harnesses live outside the repo under
`/home/javierg/.hermes/cache/scratch/` (`check_t1.py`, `check_t1_ui.py`, `check_t1_keys.py`).

## Examples run

### 1. Models / examples.json (`normalise_tags`, `normalise_tag_entry`, `parse_tag_field`,
`tag_refusal`, `tag_use_label`, `project_tags`, `Project`, `Project.from_dict`,
`Board._to_dict`, stored shape, round-trip)

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_t1.py
```
Output:
```
PASS constants.max_tag_len -> 24
PASS constants.max_tags -> 8
PASS constants.notice_echo_max -> 32
PASS normalization[0] tags -> ['acme']
PASS normalization[0] error -> None
PASS normalization[1] tags -> ['acme-corp']
PASS normalization[1] error -> None
PASS normalization[2] tags -> ['acme']
PASS normalization[2] error -> None
PASS normalization[3] tags -> ['lanzamiento', 'q1']
PASS normalization[3] error -> None
PASS normalization[4] tags -> ['acme']
PASS normalization[4] error -> None
PASS normalization[5] tags -> ['diseño']
PASS normalization[5] error -> None
PASS normalization[6] tags -> ['diseño']
PASS normalization[6] error -> None
PASS normalization[7] tags -> ['acme', 'lanzamiento']
PASS normalization[7] error -> None
PASS normalization[8] tags -> ['acme']
PASS normalization[8] error -> None
PASS normalization[9] tags -> ['acme', 'beta', 'diseño']
PASS normalization[9] error -> None
PASS normalization[10] tags -> ['acme_2']
PASS normalization[10] error -> None
PASS normalization[11] tags -> ['aaaaaaaaaaaaaaaaaaaaaaaa']
PASS normalization[11] error -> None
PASS normalization[12] tags -> ['acme']
PASS normalization[12] error -> None
PASS normalization[13] tags -> []
PASS normalization[13] error -> 'Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[14] tags -> []
PASS normalization[14] error -> 'Not a tag: "-acme" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[15] tags -> []
PASS normalization[15] error -> 'Not a tag: "acme-" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[16] tags -> []
PASS normalization[16] error -> 'Not a tag: "##acme" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[17] tags -> []
PASS normalization[17] error -> 'Not a tag: "aaaaaaaaaaaaaaaaaaaaaaaaa" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[18] tags -> []
PASS normalization[18] error -> 'Not a tag — use letters, digits, hyphen or underscore (1-24 characters).'
PASS normalization[19] tags -> ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
PASS normalization[19] error -> None
PASS normalization[20] tags -> []
PASS normalization[20] error -> 'Too many tags — a project takes at most 8.'
PASS normalization[21] tags -> ['diseño', 'acme-2', 'q1']
PASS normalization[21] error -> None
PASS normalization[22] tags -> []
PASS normalization[22] error -> None
PASS normalization[23] tags -> []
PASS normalization[23] error -> None
PASS stored[0] -> ['acme', 'beta', 'diseño']
PASS stored[1] -> ['lanzamiento', 'q1']
PASS stored[2] -> []
PASS hostile.not_list[0] -> []
PASS hostile.not_list[1] -> []
PASS hostile.not_list[2] -> []
PASS hostile.not_list[3] -> []
PASS hostile.not_list[4] -> []
PASS hostile.non_strings -> ['acme']
PASS hostile.nested -> ['beta']
PASS hostile.huge -> ['acme']
PASS hostile.controls -> ['acme', 'beta', 'diseño']
PASS hostile.thousands -> ['tag0', 'tag1', 'tag2', 'tag3', 'tag4', 'tag5', 'tag6', 'tag7']
PASS hostile.over_max -> ['t0', 't1', 't2', 't3', 't4', 't5', 't6', 't7']
PASS project_tags.none -> []
PASS project_tags.non_project_dict -> []
PASS project_tags.non_project_int -> []
PASS project_tags.empty_field_with_legacy_extra -> []
PASS project_tags.present_field_ignores_legacy_extra -> ['new']
PASS project_tags.legacy_absent_field -> ['acme']
PASS Project.from_dict tags -> ('diseño', 'acme')
PASS prefill.with_tags -> 'diseño, acme'
PASS prefill.single -> 'lanzamiento'
PASS Project.from_dict hostile non_strings -> ('acme',)
PASS Project.from_dict not_list -> ()
PASS Project.from_dict controls -> ('acme', 'beta', 'diseño')
PASS messages.invalid_echo -> 'Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS messages.invalid_too_long_echo -> 'Not a tag: "aaaaaaaaaaaaaaaaaaaaaaaaa" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS messages.invalid_no_echo -> 'Not a tag — use letters, digits, hyphen or underscore (1-24 characters).'
PASS messages.too_many -> 'Too many tags — a project takes at most 8.'
PASS parse duplicates one tag -> (('acme',), None)
PASS parse control chars -> (('acme', 'beta'), None)
PASS parse key by key -> (('diseño', 'acme-2', 'q1'), None)
PASS in_use.label -> 'Tags  · in use: acme 3 · globex 2 · lanzamiento 2'
PASS in_use.label_none -> 'Tags  · in use: none'
PASS stored_shape.with_tags -> {'tags': ['acme', 'lanzamiento']}
PASS stored_shape.without_tags -> {}
PASS legacy extra tags dropped on save -> False
PASS legacy extra not mutated -> {'tags': ['Acme']}
PASS legacy extra read when field absent -> ['acme']
PASS present empty field ignores extra -> ()
PASS present empty field no tags key -> False
PASS Project(**payload) tags -> ['acme', 'diseño']
PASS Project(**payload) extra no tags -> False
PASS stored tags list after form -> ['acme', 'diseño']
PASS no-tag board roundtrip bytes identical -> '...'
FAILS: 0
```
Status: **held** (all models / stored-shape / normalisation / hostile / project_tags / label /
message examples). No could-not-run items for this group.

### 2. ProjectForm / ProjectPicker / TaskboardApp UI examples (Textual pilot)

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_t1_ui.py
```
Output:
```
PASS p opens ProjectModal -> True
PASS single-board label text -> 'Tags  · in use: acme 1 · diseño 1'
PASS new #f-tags value -> ''
PASS new #f-tags placeholder -> 'acme, lanzamiento'
PASS box outer width -> 62
PASS grid children heights -> [2, 3, 2, 3, 2, 3, 2, 3, 2, 3]
PASS #f-tags not in grid -> False
PASS #f-tags-label not in grid -> False
PASS key line -> 'alt+s save   alt+t start   alt+d due   esc cancel'
FOCUS SEQUENCE ['modal-box', 'f-name', 'f-tags', 'f-color']
PASS tab order name->tags->color in sequence -> ['f-name', 'f-tags', 'f-color']
PASS invalid refusal stays open -> True
PASS invalid refusal notice -> 'Not a tag: "acme/corp" — use letters, digits, hyphen or underscore (1-24 characters).'
PASS invalid refusal markup -> False
PASS invalid refusal focus -> 'f-tags'
PASS invalid refusal file unchanged -> b'...'
PASS too many refusal notice -> 'Too many tags — a project takes at most 8.'
PASS too many stays open -> True
PASS too many file unchanged -> b'...'
PASS date refusal stays open -> True
PASS date refusal file unchanged -> b'...'
PASS escape dismisses -> False
PASS escape unchanged -> b'...'
PASS save new dismisses -> False
PASS new project stored tags -> {'tags': ['acme', 'lanzamiento']}
PASS new project empty tags no key -> {}
PASS control chars stripped -> ['acme', 'beta']
PASS P opens ProjectPicker -> True
PASS e opens ProjectModal -> True
PASS edit prefill -> 'diseño, acme'
PASS edited tags replaced -> ['acme', 'diseño']
PASS cleared tags key removed -> False
PASS edit escape unchanged -> b'...'
PASS three-board tags_in_use pairs -> [('acme', 3), ('globex', 2), ('lanzamiento', 2)]
PASS three-board label -> 'Tags  · in use: acme 3 · globex 2 · lanzamiento 2'
PASS other board Comercial bytes -> b'...'
PASS other board Comercial mtime -> 1797526907077282885
PASS other board folder entries Comercial -> [...]
PASS other board Operación bytes -> b'...'
PASS other board Operación mtime -> 1797526907077438735
PASS other board folder entries Operación -> [...]
PASS new diseño saved -> ['diseño']
PASS after save other Comercial bytes -> b'...'
PASS after save other Operación bytes -> b'...'
PASS hostile registry open-only pairs -> [('acme', 1), ('lanzamiento', 1)]
PASS hostile registry form opens -> True
PASS hostile registry label -> 'Tags  · in use: acme 1 · lanzamiento 1'
PASS twelve label plain text -> 'Tags  · in use: acme 2 · globex 2 · datos 1 · diseño 1 · guardias 1 · informe 1 · infra 1 · lanzamiento 1 · onboarding 1 · propuesta 1 · q1 1 · soporte 1'
TWELVE region Region(x=31, y=11, width=54, height=3) size Size(width=54, height=3)
PASS twelve region width <= 56 -> True
TWELVE rendered lines 1 [Content('Tags  · in use: acme 2 · globex 2 · datos 1 · diseño 1 · guardias 1 · informe 1 · infra 1 · lanzamiento 1 · onboarding 1 · propuesta 1 · q1 1 · soporte 1')]
PASS twelve rendered rows >= 2 -> True
FAILS: 0
```
Status: **held** (ProjectModal compose/prefill/label/grid/box/keyline/focus, refusals in place,
save new/edit/clear/cancel, in-use counts with archived excluded, other boards byte/mtime/entry
unchanged with no sidecar, hostile/missing/unreadable/invalid-JSON/Windows-path registry entries,
12-tag wrapping region width 54 <= 56 and height 3 rows >= 2). No could-not-run items.
(The twelve label is one Rich `Text` object whose rendered widget region is 54×3 rows, wrapped
by the widget CSS `#f-tags-label { width: 100%; height: auto; }`.)

### 3. Key-by-key input, tab-to-Save, unlisted `--open` board

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.hermes/cache/scratch/check_t1_keys.py
```
Output:
```
PASS TC-5927 alt+s tags -> ['diseño', 'acme-2', 'q1']
PASS tab reaches Save button -> True
PASS TC-5927 tab+enter tags -> ['diseño', 'acme-2', 'q1']
PASS unlisted open board pairs -> [('acme', 2), ('globex', 1), ('lanzamiento', 1)]
PASS unlisted board_id None -> None
PASS open board tags -> [('acme', 2), ('globex', 1), ('lanzamiento', 1)]
FAILS: 0
```
Status: **held** (LLR-5607.2 key-by-key `diseño, Acme-2 #q1` with `alt+s` and `tab`→`enter`;
unlisted open board counted with other active boards).

### 4. `team.json` loading through `Project.from_dict` / unchanged `team_sync`

Snippet (with throwaway HOME):
```python
b = Board([Project(id="old1", name="Existing", tags=["old"])], [], ...)
ts = TeamState(..., config={"phases": ["Backlog"], "projects": [
    {"id": "p1", "name": "Shared", "tags": ["Acme", 7, ["x"], "diseño"]},
    {"id": "p2", "name": "Bad", "tags": 7},
    {"id": "old1", "name": "Existing", "tags": ["new"]},
]})
ts.apply_config_to_board(b)
```
Output:
```
new synced p1: ('acme', 'diseño')
new synced p2: ()
existing old1: ('old',)
team_sync examples held
```
Status: **held** (LLR-5603.6/.7/.8: new synced project gets normalised tags, hostile non-list gives
`()`, existing project's tags unchanged).

### 5. Selected existing regression tests

Command:
```
HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_details_grid.py tests/test_date_words_dialogs.py tests/test_modal_keys.py tests/test_edit_window.py
```
Output:
```
90 passed in 84.47s (0:01:24)
```
Status: **held** (shipped grid geometry, date refusal behaviour, modal keys, 62-column box).

## Deviations / findings

1. **Example vs. prose on `project_tags` legacy objects (example followed).** The prose says
   `project_tags` returns `()` for a non-`Project`, while the computed example
   `project_tags.legacy_absent_field` is built from `SimpleNamespace(extra={"tags": ["Acme"]})`
   and expects `("acme",)` (`examples/compute_examples.py:332-333`). Per the card the example
   wins: `project_tags` returns `()` for `None` and for values with no readable tag/extra
   (`{}`, `7`), and reads `tags` when the attribute is present or legacy `extra["tags"]` only
   when the attribute is absent. All six `project_tags` example keys hold.
2. **E3-T1-9 addendum (graph text, not applied to graph file).** The card restricts changes to
   `taskboard/models.py`, `taskboard/modals.py`, `taskboard/app.py`, so `graph-proto-T1.cw.md`
   was not edited. The implementation already follows the addendum: `Project.tags:
   list[str] = field(default_factory=list)` after `present_rank`, `Project.from_dict` sets
   `tags=list(normalise_tags(d.get("tags")))`, and `Project.tags` is always a list on loaded,
   newly built and edited projects. Conductor/E-stage should apply the graph text fix.
3. **E3-T1-10 addendum (save failure path, open design gap).** Not changed: the shipped
   `ProjectPicker._on_edited` and `TaskboardApp._on_project_added` still call `board.save()`
   with no failure path, and both are unchanged per the graph. Adding a requirement/NC or
   stating shipped behaviour in HLR-5605 is outside the three owned source files; leave for the
   requirements/graph owner.
4. No other deviations from `graph-proto-T1.cw.md`; `ProjectPicker._on_edited`,
   `TaskboardApp._on_project_added`, `team_sync.apply_config_to_board`, `board_lanes`, views,
   keymap, report and CSS outside `ProjectModal.DEFAULT_CSS` were not changed.

## git diff --stat

```
 taskboard/app.py    |  53 ++++++++++++++++++-
 taskboard/modals.py |  25 +++++++--
 taskboard/models.py | 143 +++++++++++++++++++++++++++++++++++++++++++++++++++-
 3 files changed, 215 insertions(+), 6 deletions(-)
```
