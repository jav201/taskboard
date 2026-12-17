# E4 survivor rulings — incT1 (batch 2026-12-17-batch-01)

Worktree: `/home/javierg/github/taskboard-wt/t1-surv`.
Transcript: `.dev-flow/2026-12-17-batch-01/incT1/evidence/e4-incT1-mutants.txt`
(first-pass lines kept; ruled re-run appended at the end).
Runner: `.dev-flow/2026-12-17-batch-01/incT1/evidence/mutant_runner.py`
Re-run only the two survivors through the runner's own `validate_anchors`,
`prepare_tree`, `run_pytest`, `main` on a scratch copy of this tree (with
`HOME=$(mktemp -d)`); the working tree was not mutated by the runner.

Both survivors are **not equivalent**: each hides a real defect because the
target test observes a later layer that re-normalises the value. Both target
tests were strengthened (no existing assertion weakened; expected values come
from `examples/examples.json`).

---

## 1. LLR-5603.3_NC_keep-control-in-stored-tag (target TC_5910) — FIXED, now KILLED

**Mutant** (`taskboard/models.py`, `normalise_tag_entry`):

    -    text = unicodedata.normalize("NFC", strip_controls(entry)).strip()
    +    text = unicodedata.normalize("NFC", entry).strip()

**Why TC_5910 stayed GREEN.** The test only called `normalise_tags(row["value"])`
and `project_tags(Project.from_dict(...))`. `normalise_tags` already strips
controls *before* tokenising (`cleaned = unicodedata.normalize("NFC",
strip_controls(entry))` in `models.py:1017`), so the inner `strip_controls` in
`normalise_tag_entry` is never given a raw control byte on that path. The
defect is observable (the entry canonicaliser's documented order is
strip-controls -> NFC -> trim -> ...), so the mutant is not equivalent:
`normalise_tag_entry("ac\u0007me")` returns `None` under the mutant instead of
`"acme"`.

**Fix in `tests/test_project_tags.py::test_TC_5910_controls_removed_from_stored_tags`.**
Added a direct entry-canonicaliser assertion for every hostile control entry
using the `hostile.controls` examples rows:

    entry = _need("normalise_tag_entry")
    row = EXAMPLES["hostile"]["controls"]
    for raw, expected in zip(row["value"], row["tags"]):
        assert entry(raw) == expected, raw

**RED transcript (scratch copy, mutant applied, strengthened test):**

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
        -p no:cacheprovider -q tests/test_project_tags.py -k test_TC_5910
    F                                                                        [100%]
    =================================== FAILURES ===================================
    ________________ test_TC_5910_controls_removed_from_stored_tags ________________
    ...
        for raw, expected in zip(row["value"], row["tags"]):
    >       assert entry(raw) == expected, raw
    E       AssertionError: ac\u0007me
    E       assert None == 'acme'
    E        +  where None = <function normalise_tag_entry at 0x7fef27c23c10>('ac\x07me')
    tests/test_project_tags.py:247: AssertionError
    FAILED tests/test_project_tags.py::test_TC_5910_controls_removed_from_stored_tags
    1 failed, 22 deselected in 0.47s   (exit 1)

**GREEN transcript (working tree, product):**

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
        -p no:cacheprovider -q tests/test_project_tags.py -k test_TC_5910
    .                                                                        [100%]
    1 passed, 22 deselected in 0.19s   (exit 0)

---

## 2. LLR-5605.1_NC_save-typed-text-raw (target TC_5919) — FIXED, now KILLED

**Mutant** (`taskboard/modals.py`, `ProjectModal._save`):

    -            "tags": list(tags),
    +            "tags": [t.strip() for t in tags_field.value.split(",") if t.strip()],

**Why TC_5919 stayed GREEN.** TC_5919 asserted only the serialised board file.
The mutant makes `ProjectModal._save` dismiss the raw typed text
(`["Acme", "lanzamiento"]`), and `_on_project_added` builds `Project(**data)`
with that raw list. But `Board._to_dict` calls `project_tags(item)` ->
`normalise_tags`, which re-normalises the tags on write (`models.py:1366-1368`),
so the file still contains `["acme", "lanzamiento"]`. The defect is observable
in the app's in-memory project: immediately after save, `project.tags` is
`["Acme", "lanzamiento"]`, violating LLR-5605.1's "create the project with the
normalised tags". So the mutant is not equivalent.

**Fix in `tests/test_project_tags_app.py::test_TC_5919_new_project_saves_normalised_tags`.**
After the existing file assertions, also assert the created in-memory project
carries the `stored_shape.with_tags` values, and the empty-tags project has no
tags:

    created = next(p for p in app.board.projects if p.name == "App móvil")
    for key, expected in EXAMPLES["stored_shape"]["with_tags"].items():
        assert getattr(created, key) == expected
    ...
    created_plain = next(p for p in app.board.projects if p.name == "Plain")
    assert not created_plain.tags

**RED transcript (scratch copy, mutant applied, strengthened test):**

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
        -p no:cacheprovider -q tests/test_project_tags_app.py -k test_TC_5919
    F                                                                        [100%]
    =================================== FAILURES ===================================
    ________________ test_TC_5919_new_project_saves_normalised_tags ________________
    ...
        created = next(p for p in app.board.projects if p.name == "App móvil")
        for key, expected in EXAMPLES["stored_shape"]["with_tags"].items():
    >       assert getattr(created, key) == expected
    E       AssertionError: assert ['Acme', 'lanzamiento'] == ['acme', 'lanzamiento']
    E         At index 0 diff: 'Acme' != 'acme'
    tests/test_project_tags_app.py:907: AssertionError
    FAILED tests/test_project_tags_app.py::test_TC_5919_new_project_saves_normalised_tags
    1 failed, 39 deselected in 3.04s   (exit 1)

**GREEN transcript (working tree, product):**

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
        -p no:cacheprovider -q tests/test_project_tags_app.py -k test_TC_5919
    .                                                                        [100%]
    1 passed, 39 deselected in 3.64s   (exit 0)

Full incT1 layer/app suites on the strengthened working tree:

    $ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest \
        -p no:cacheprovider -q tests/test_project_tags.py tests/test_project_tags_app.py
    63 passed in 70.72s   (exit 0)

---

## Appended ruled re-run lines (from `mutant_runner.py`, filtered to the two survivors)

    == ruled re-run (worker, MiniMax-M4): survivors LLR-5603.3_NC_keep-control-in-stored-tag and LLR-5605.1_NC_save-typed-text-raw, strengthened TC_5910/TC_5919 ==
    mutant-run: 2 mutants from the planned E1 negative controls

    LLR-5603.3_NC_keep-control-in-stored-tag: KILLED (exit 1) target -k test_TC_5910
        =========================== short test summary info ============================
        FAILED tests/test_project_tags.py::test_TC_5910_controls_removed_from_stored_tags
        1 failed, 22 deselected in 0.48s

    LLR-5605.1_NC_save-typed-text-raw: KILLED (exit 1) target -k test_TC_5919
        =========================== short test summary info ============================
        FAILED tests/test_project_tags_app.py::test_TC_5919_new_project_saves_normalised_tags
        1 failed, 39 deselected in 2.88s

Result: first pass 42/44; after strengthening 44/44 mutants ruled (two survivors
now KILLED; no equivalent mutants).
