"""incG1 — the people directory's email (R-E1-1).

Batch 2026-12-17-batch-03 · US-5702 · HLR-5710 · LLR-5710.1-.7 · AT-5710 ·
TC-6502..TC-6507, TC-6513.

Why it matters: the directory holds what the owner wrote about real people. An email
is contact data: it is kept as he typed it (an address that does not parse is still
his note, never refused or dropped), cleaned of control bytes, bounded — and it never
leaves `people.json`: no board file, no `team.json`, no teammate's folder, nothing
sent. A legacy record must keep its exact keys and bytes when another person is added.

Layer 0 drives `people.Directory`; the form is driven through the pilot (`@`, `e`,
`n`, `alt+s`) over a board under `tmp_path` whose `people.json` sits beside it. Every
expected value is read from `incG1/examples/examples.json`. `Person.email`, the
`email` argument and `#f-email` do not exist on the base tree, so every test fails
RED there.
"""
from __future__ import annotations

import json
import socket
import urllib.request

import pytest
from textual.widgets import Input, Label

from stages_fixture import (EX, boot, ex, fill, frozen, make_app, need, no_clipboard,  # noqa: F401
                            plain, portal_board, settle)
from taskboard import modals, people
from taskboard.people import Directory
from taskboard.team_sync import TEAM_FILENAME, TeamState

E = ex("email")
LEGACY = json.loads(E["record"]["legacy_text"])           # the shipped four-key record


def _write_people(path, entries) -> None:
    path.write_text(json.dumps({"version": 1, "people": entries}, indent=2, ensure_ascii=False),
                    encoding="utf-8")


def _stored(path) -> dict:
    return {p["id"]: p for p in json.loads(path.read_text(encoding="utf-8"))["people"]}


def _email(person) -> str:
    assert hasattr(person, "email"), "people.Person has no email field"
    return person.email


@pytest.fixture
def nothing_sent(monkeypatch):
    """LLR-5710.6: no connection is opened while the directory is used."""
    calls: list = []

    def refuse(*args, **kwargs):
        calls.append(args)
        raise OSError("no network in this test")

    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    try:
        import smtplib
        monkeypatch.setattr(smtplib, "SMTP", refuse)
        monkeypatch.setattr(smtplib, "SMTP_SSL", refuse)
    except ImportError:                       # pragma: no cover
        pass
    return calls


# =========================================================================== #
# LLR-5710.1 — stored under `email`, a legacy record reads "" (TC-6502)
# =========================================================================== #
def test_tc_6502_the_email_is_stored_and_a_legacy_record_reads_empty(tmp_path):
    """TC-6502 (LLR-5710.1, `email.valid`, `email.legacy_missing`): adding `Ana Ruiz` with
    `Ana.Ruiz@example.com` writes `email.valid.clean` under `email`; a record without the
    key loads `""` and is kept. NC: the email dropped on write, or the legacy person
    skipped."""
    path = tmp_path / "people.json"
    d = Directory.load(path)
    p = d.add("Ana Ruiz", "PM", "", E["valid"]["raw"])
    assert _email(p) == E["valid"]["clean"]
    assert _stored(path)[p.id]["email"] == E["valid"]["clean"]
    assert _email(Directory.load(path).get(p.id)) == E["valid"]["clean"]
    _write_people(path, [LEGACY])
    legacy = Directory.load(path).get(LEGACY["id"])
    assert legacy is not None and _email(legacy) == E["legacy_missing"]
    assert people.Person(LEGACY["id"], LEGACY["name"]).email == E["legacy_missing"]


# =========================================================================== #
# LLR-5710.2 / .3 / .4 — cleaned, bounded, any shape kept (TC-6503..TC-6505)
# =========================================================================== #
@pytest.mark.parametrize("case", ["control", "spaces", "empty"])
def test_tc_6503_an_email_is_cleaned(tmp_path, case):
    """TC-6503 (LLR-5710.2, `email.control/spaces/empty`): controls and a line break
    removed and trimmed → `ana@example.com`; blanks → `""`; `null` → `""` — on add and
    on load. NC: the control byte or the line break kept."""
    raw, clean = E[case]["raw"], E[case]["clean"]
    path = tmp_path / "people.json"
    _write_people(path, [{"id": "ana.ruiz", "name": "Ana Ruiz", "email": raw}])
    assert _email(Directory.load(path).get("ana.ruiz")) == clean
    if raw is not None:
        p = Directory.load(tmp_path / "other.json").add("Luis Mora", "", "", raw)
        assert _email(p) == clean
        assert _stored(tmp_path / "other.json")[p.id].get("email", "") == clean


def test_tc_6504_a_long_email_is_cut_to_email_max(tmp_path):
    """TC-6504 (LLR-5710.3, `email.long`, `email_max`): 130 `a` → 120 `a`, on add and on
    load. NC: the 130 characters kept."""
    raw, clean = E["long"]["raw"], E["long"]["clean"]
    assert len(clean) == EX["email_max"] < len(raw)
    path = tmp_path / "people.json"
    p = Directory.load(path).add("Ana Ruiz", "", "", raw)
    assert _email(p) == clean and _stored(path)[p.id]["email"] == clean
    _write_people(path, [{"id": "ana.ruiz", "name": "Ana Ruiz", "email": raw}])
    assert _email(Directory.load(path).get("ana.ruiz")) == clean


async def test_tc_6505_an_email_that_is_not_an_address_is_kept_as_text(frozen, tmp_path):
    """TC-6505 (LLR-5710.4, `email.shape`): `ana at example` is stored and shown as given —
    on add, on edit, and through the `@` form, which dismisses and saves it. NC: the form
    refuses it or the value is dropped."""
    raw, clean = E["shape"]["raw"], E["shape"]["clean"]
    d = Directory.load(tmp_path / "layer0.json")
    p = d.add("Ana Ruiz", "", "", raw)
    assert _email(p) == clean
    assert _email(d.edit(p.id, "Ana Ruiz", "PM", "", raw)) == clean
    board = portal_board(tmp_path / "board" / "board.json")
    app = make_app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        await pilot.press("at")
        await settle(pilot)
        await pilot.press("n")
        await settle(pilot)
        form = app.screen
        assert isinstance(form, modals.PersonForm)
        await fill(pilot, form, "f-name", "Luis Mora")
        await fill(pilot, form, "f-email", raw)
        await pilot.press("alt+s")
        await settle(pilot)
        assert not isinstance(app.screen, modals.PersonForm)
    assert _stored(board.parent / "people.json")["luis.mora"]["email"] == clean


# =========================================================================== #
# LLR-5710.5 — the `@` form shows and saves it (TC-6506)
# =========================================================================== #
async def _edit_person(pilot, handle: str):
    app = pilot.app
    scr = app.screen
    assert type(scr).__name__ == "PeopleDirectory"
    scr.sel = next(i for i, p in enumerate(scr.people) if p.id == handle)
    await pilot.press("e")
    await settle(pilot)
    assert isinstance(app.screen, modals.PersonForm)
    return app.screen


async def test_tc_6506_the_people_form_shows_and_saves_the_email(frozen, tmp_path):
    """TC-6506 (LLR-5710.5): editing `Ana Ruiz` whose email is `email.valid.clean` shows
    it in the labelled `#f-email`; saving `email.shape.raw` stores `email.shape.clean` and
    reopening shows it — 2/2. NC: no `#f-email`, or an empty one over a stored email."""
    board = portal_board(tmp_path / "board.json")
    store = tmp_path / "people.json"
    _write_people(store, [{**LEGACY, "email": E["valid"]["clean"]}])
    app = make_app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        await pilot.press("at")
        await settle(pilot)
        form = await _edit_person(pilot, LEGACY["id"])
        labels = [plain(w.content) for w in form.query(Label)]
        assert "Email" in labels
        email = form.query_one("#f-email", Input)
        assert email.value == E["valid"]["clean"]
        ids = [w.id for w in form.query(Input)]
        assert ids.index("f-email") > ids.index("f-note")
        await fill(pilot, form, "f-email", E["shape"]["raw"])
        await pilot.press("alt+s")
        await settle(pilot)
        assert _stored(store)[LEGACY["id"]]["email"] == E["shape"]["clean"]
        form = await _edit_person(pilot, LEGACY["id"])
        assert form.query_one("#f-email", Input).value == E["shape"]["clean"]
        assert form.query_one("#f-name", Input).value == LEGACY["name"]


# =========================================================================== #
# LLR-5710.6 — only people.json holds it (TC-6507)
# =========================================================================== #
async def test_tc_6507_the_email_never_leaves_people_json(frozen, tmp_path, nothing_sent,
                                                          no_clipboard):
    """TC-6507 (LLR-5710.6): after the form adds and edits a person with an email,
    `people.json` holds it while the board file's bytes are unchanged and hold none of
    it, the team push output — `team.json` and every other file of the shared folder —
    holds none, and no connection or clipboard call is made — 2/2. NC: the email carried
    into a board file or the push (`team.json` included: E4 survivor HLR-5710)."""
    board = portal_board(tmp_path / "board.json")
    store = tmp_path / "people.json"
    _write_people(store, [LEGACY])
    shared = tmp_path / "shared"
    shared.mkdir()
    (shared / TEAM_FILENAME).write_text(json.dumps({
        "version": 2, "phases": ["Backlog", "Doing", "Review", "Done"],
        "roster": [{"id": "jav", "name": "Jav"}], "projects": [{"id": "p1", "name": "Portal"}]}),
        encoding="utf-8")
    app = make_app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        no_clipboard.clear()
        before = board.read_bytes()
        await pilot.press("at")
        await settle(pilot)
        await pilot.press("n")
        await settle(pilot)
        form = app.screen
        await fill(pilot, form, "f-name", "Luis Mora")
        await fill(pilot, form, "f-email", E["valid"]["raw"])
        await pilot.press("alt+s")
        await settle(pilot)
        form = await _edit_person(pilot, LEGACY["id"])
        await fill(pilot, form, "f-email", E["control"]["raw"])
        await pilot.press("alt+s")
        await settle(pilot)
        stored = _stored(store)
        assert stored["luis.mora"]["email"] == E["valid"]["clean"]
        assert stored[LEGACY["id"]]["email"] == E["control"]["clean"]
        assert board.read_bytes() == before
        app.board.save()
        state = TeamState(shared, user_id="jav")
        assert state.load_config() and state.push(app.board)
    pushed = sorted(shared.iterdir())
    assert shared / TEAM_FILENAME in pushed        # LLR-5710.6: `team.json` is scanned too
    written = [board.read_text(encoding="utf-8")] + \
        [p.read_text(encoding="utf-8") for p in pushed]
    for text in written:
        assert E["valid"]["clean"] not in text and E["control"]["clean"] not in text
    assert nothing_sent == [] and no_clipboard == []


# =========================================================================== #
# LLR-5710.7 — `email` written only when set; legacy bytes kept (TC-6513)
# =========================================================================== #
def test_tc_6513_a_record_writes_email_only_when_set(tmp_path):
    """TC-6513 (LLR-5710.7, `email.record`): a legacy person rewritten by an unrelated add
    keeps `legacy_keys` (= `shipped_keys`) and its `legacy_text`; a person with an email
    writes `with_email` — 3/3 (the shipped exact-record tests are rerun beside this
    file). NC: `asdict(p)` gives every record `"email": ""`."""
    rec = E["record"]
    path = tmp_path / "people.json"
    _write_people(path, [LEGACY])
    d = Directory.load(path)
    w = rec["with_email"]
    added = d.add(w["name"], w["role"], w["note"], E["valid"]["raw"])
    stored = _stored(path)
    assert list(stored[LEGACY["id"]]) == rec["legacy_keys"] == rec["shipped_keys"]
    assert json.dumps(stored[LEGACY["id"]], indent=2, ensure_ascii=False) == rec["legacy_text"]
    assert stored[added.id] == w and list(stored[added.id]) == list(w)
    assert list(stored[LEGACY["id"]]) != rec["nc_asdict_keys"]


# =========================================================================== #
# AT-5710 — the people directory's email
# =========================================================================== #
async def test_at_5710_the_people_directory_email(frozen, tmp_path, nothing_sent):
    """AT-5710 (HLR-5710): `@`, edit a person with a stored email → `#f-email` shows it;
    saving `control.raw`, `long.raw` and `shape.raw` stores each cleaned value and
    reopening shows `shape.clean`; a legacy record loads `""` and keeps its keys and text
    when another person is added; the board file and the team push hold no email."""
    board = portal_board(tmp_path / "board.json")
    store = tmp_path / "people.json"
    _write_people(store, [{"id": "luis.mora", "name": "Luis Mora", "role": "", "note": "",
                           "email": E["valid"]["clean"]}, LEGACY])
    app = make_app(board)
    async with app.run_test(size=(118, 30)) as pilot:
        await boot(pilot)
        before = board.read_bytes()
        assert _email(app.people.get(LEGACY["id"])) == E["legacy_missing"]
        await pilot.press("at")
        await settle(pilot)
        form = await _edit_person(pilot, "luis.mora")
        assert form.query_one("#f-email", Input).value == E["valid"]["clean"]
        for case in ("control", "long", "shape"):
            await fill(pilot, form, "f-email", E[case]["raw"])
            await pilot.press("alt+s")
            await settle(pilot)
            assert _stored(store)["luis.mora"]["email"] == E[case]["clean"], case
            form = await _edit_person(pilot, "luis.mora")
        assert form.query_one("#f-email", Input).value == E["shape"]["clean"]
        await pilot.press("escape")
        await settle(pilot)
        await pilot.press("n")
        await settle(pilot)
        await fill(pilot, app.screen, "f-name", "Marta Gil")
        await pilot.press("alt+s")
        await settle(pilot)
        stored = _stored(store)
        assert json.dumps(stored[LEGACY["id"]], indent=2, ensure_ascii=False) == \
            E["record"]["legacy_text"]
        assert "email" not in stored["marta.gil"]
        assert board.read_bytes() == before
    assert E["shape"]["clean"] not in board.read_text(encoding="utf-8")
    assert nothing_sent == []
    assert need("taskboard.people", "EMAIL_MAX") == EX["email_max"]
