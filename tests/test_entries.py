"""incG2 — the entry log on `E`, layer 0 (batch 2026-12-17-batch-03 · US-5702).

HLR-5711..HLR-5717 · LLR-5711.1-.4, LLR-5712.1-.3, LLR-5713.1, LLR-5713.5, LLR-5714.1-.4,
LLR-5715.1-.3, LLR-5716.1-.4, LLR-5717.1-.5, LLR-5717.7, LLR-5719.2 · TC-6341..TC-6348,
TC-6352, TC-6354..TC-6368, TC-6373, TC-6378, TC-6379 (their pure parts; the pilot parts are
in `tests/test_entries_app.py`). A selection the stage gantt never draws (a note, a resolved
roadblock, an unknown stage) is a premise of this layer only (conductor ruling at the
incG3+G4 integration).

Why it matters: nothing that happens on a project may be lost, and nothing the owner did
not mean may be written. The one reader must hand back exactly what the board file holds,
in the order it was written, whatever a hand edit or another version left there; a
roadblock counts as open until a resolution names it, and as silent only while nobody wrote
after its passed follow-up date; one typed line must land on the stage the owner selected,
with the owner, stakeholders and dates he typed — a word that is not a date stays his text,
a name the directory cannot resolve is refused in place, and a roadblock without an owner
is kept, marked «sin responsable», with a follow-up two WORKING days out.

Every expected value is read from `incG2/examples/examples.json`; every typed line and its
selection is read from the committed examples script (`entries_fixture`). The new
`taskboard.entries` module and `strip.echo_entry` do not exist on the base tree, so every
node that needs them fails there on its own.
"""
from __future__ import annotations

import dataclasses
import os
import subprocess
import sys
from datetime import date, timedelta
import pytest

from entries_fixture import (ECHO_IN, EX, FX, GHOST_IN, KEYS, MSG, NAMED, PLAN_IN,  # noqa: F401
                             STAGE_NAMES, TARGETS_IN, TODAY, CLEAN_IN, alone_board, canonical,
                             echo, entries_mod, entry_dict, ex, frozen, full_board, ghost_board,
                             iso, load, main_board, need, no_clipboard, plan_get, plan_matches,
                             read_entries, records, sel, single_board, write_board,
                             project_rec, OUTCOME_IN)
from taskboard.models import Project

# every echo reads the project calendar, whose holidays are read for `date.today()`'s year
pytestmark = pytest.mark.usefixtures("frozen")


def _project(entries_value, pid="p-hostile"):
    """A project as `Project.from_dict` reads it from a board file or a teammate's
    `team.json` (the stored value rides `project.extra["entries"]`)."""
    return Project.from_dict({"id": pid, "name": "Hostil", "entries": entries_value})


def _portal(board):
    return board.project_by_id("p-portal")


def _rb_row(rb) -> dict:
    return {"entry": entry_dict(rb.entry), "opened": rb.opened, "last_note": rb.last_note,
            "next": rb.next, "owner": rb.owner, "silent_days": rb.silent_days}


def _open(project, today=TODAY):
    got = need("taskboard.entries", "open_roadblocks")(project, today)
    assert isinstance(got, tuple), type(got)
    return got


def _target_row(t):
    if t is None:
        return None
    project, stage, entry = t
    return {"project": project.id, "stage": None if stage is None else stage.id,
            "entry": None if entry is None else entry.id}


# =========================================================================== #
# HLR-5711 — the stored entry shape and the one reader
# =========================================================================== #
def test_tc_6341_a_board_with_no_entries_keeps_its_bytes(tmp_path):
    """TC-6341 (LLR-5711.1, layer-0 half): a board with no entries on any project keeps
    its bytes through load + save, and no project record gains an `entries` key.
    NC: always writing `"entries": []` changes the bytes. (The commit half — one
    roadblock written with the ten keys — is `test_entries_app::test_tc_6341_...`.)"""
    path = canonical(main_board(tmp_path / "board.json", portal_entries=None))
    before = path.read_bytes()
    load(path).save()
    assert path.read_bytes() == before
    assert all("entries" not in rec for rec in records(path))


def test_tc_6342_the_one_reader_keeps_stored_order_and_shape(tmp_path):
    """TC-6342 (LLR-5711.2): the fixture project reads its 12 stored ids in stored order,
    every value an `Entry` with the I-G2-1 fields; the six `stored.*` shapes read back
    equal, the ownerless roadblock with `owner None` — 2/2.
    NC: sorting by `at` swaps `e4` and `f2` with `e5`."""
    board = load(main_board(tmp_path / "board.json"))
    got = read_entries(_portal(board))
    assert [e["id"] for e in got] == [e["id"] for e in FX["ENTRIES"]]
    assert got == [entry_dict(e) for e in FX["ENTRIES"]]
    assert got[[e["id"] for e in got].index("e4")] == ex("open_roadblocks", "e4", "entry")
    Entry = need("taskboard.entries", "Entry")
    names = ([f.name for f in dataclasses.fields(Entry)] if dataclasses.is_dataclass(Entry)
             else list(getattr(Entry, "_fields", ())))
    assert names == KEYS
    raw = need("taskboard.entries", "project_entries")(_portal(board))
    assert all(isinstance(e, Entry) for e in raw)
    assert all(isinstance(e.stakeholders, tuple) for e in raw)
    shapes = ex("stored")
    shaped = _project(list(shapes.values()))
    back = read_entries(shaped)
    assert back == list(shapes.values())
    assert back[list(shapes).index("with_no_owner")]["owner"] is None
    mod = entries_mod()
    assert list(mod.ENTRY_KEYS) == KEYS
    assert list(mod.ENTRY_KINDS) == ex("constants", "entry_kinds")


def test_tc_6343_an_unreadable_stored_value_reads_as_no_entries(tmp_path):
    """TC-6343 (LLR-5711.3): `not_a_list`, `non_dicts`, `bad_kind`, `bad_at`, `no_id` each
    read `[]`; `duplicate_id` keeps only `a|one`; 1,001 items read 0, 1,000 read 1,000;
    project `None` and the non-project `7` read 0; never raises — 10/10.
    NC: iterating a non-list or raising on a missing `at`."""
    reader = need("taskboard.entries", "project_entries")
    for name, value in FX["hostile_cases"].items():
        got = [f"{e['id']}|{e['text']}" for e in read_entries(_project(value))]
        assert got == ex("hostile_read", name), name
    assert len(reader(_project(FX["many"]))) == ex("hostile_read", "over_max_len")
    assert len(reader(_project(FX["exact"]))) == ex("hostile_read", "at_max_len")
    assert len(reader(None)) == ex("hostile_read", "none_project_len")
    assert len(reader(7)) == ex("hostile_read", "non_project_len")
    assert entries_mod().ENTRIES_MAX == ex("constants", "entries_max") == len(FX["exact"])


def test_tc_6344_a_hostile_field_is_coerced(tmp_path):
    """TC-6344 (LLR-5711.4): the hostile row (controls, a 300-character text, a non-string
    owner, a bad `next`, a non-list parent, stakeholders with a number, a repeat and a
    control) reads exactly `hostile_read.hostile_fields`, its text cut to
    `entry_field_max` — 1/1. NC: keeping the controls, the long text or the number."""
    got = read_entries(_project([FX["hostile_entry"]]))
    assert got == ex("hostile_read", "hostile_fields")
    assert len(got[0]["text"]) == ex("hostile_read", "hostile_fields_text_len")
    mod = entries_mod()
    assert mod.ENTRY_FIELD_MAX == ex("constants", "entry_field_max")
    assert mod.STAKEHOLDERS_MAX == ex("constants", "stakeholders_max")


# =========================================================================== #
# HLR-5712 — open roadblocks, silent days, a blocked stage
# =========================================================================== #
def test_tc_6345_open_roadblocks_in_stored_order(tmp_path):
    """TC-6345 (LLR-5712.1): at TODAY exactly `e4` then `e6`, each row (its `entry`,
    `opened`, `last_note`, `next`, `owner`, `silent_days`) equal to `open_roadblocks.*`;
    resolved `e3` absent; the three dates are `str` — 4/4.
    NC: a resolved roadblock counted, follow-ups ignored, or `date` objects returned."""
    board = load(main_board(tmp_path / "board.json"))
    got = _open(_portal(board))
    assert [rb.entry.id for rb in got] == list(ex("open_roadblocks"))
    for rb in got:
        want = ex("open_roadblocks", rb.entry.id)
        assert _rb_row(rb) == {k: want[k] for k in ("entry", "opened", "last_note", "next",
                                                    "owner", "silent_days")}
        assert rb.entry.stage == want["stage"]
        assert {k: type(getattr(rb, k)).__name__ for k in ("opened", "last_note", "next")} \
            == ex("open_roadblocks_types", rb.entry.id)
    assert "e3" not in [rb.entry.id for rb in got]


def test_tc_6345_e3_g2_10_the_latest_follow_up_is_the_latest_written(tmp_path):
    """TC-6345, E3 addendum E3-G2-10 (conductor ruling at E4): "the latest follow-up
    carrying `next`" is the one with the latest `at`, ties broken by stored order (the
    later stored wins), not simply the last stored. `latest_followup.out_of_order`: two
    follow-ups on `e4` stored out of date order — the later-written one's `next` wins;
    `latest_followup.same_day`: two written the same day — the later stored wins.
    NC: taking the last stored follow-up gives `out_of_order.next` 2026-12-18; taking
    the first stored on a tie gives `same_day.next` 2026-12-18."""
    for name in ("out_of_order", "same_day"):
        proj = FX[f"followups_{name}"]
        (rb,) = _open(_project(proj["entries"], pid=proj["id"]))
        want = ex("latest_followup", name)
        assert {"last_note": rb.last_note, "next": rb.next,
                "silent_days": rb.silent_days} == want, name


def test_tc_6346_silent_days_count_only_unanswered_passed_dates(tmp_path):
    """TC-6346 (LLR-5712.2): `silent_by_today` — `e4` null/null/1/2 and `e6` null/null/1 on
    their days; a follow-up written on the passed due date (`silent_after_due_followed`)
    is null — 8/8. NC: counting from any passed `next` ignoring `last_note` gives 2."""
    board = load(main_board(tmp_path / "board.json"))
    project = _portal(board)
    for rid, by_day in ex("silent_by_today").items():
        for day, want in by_day.items():
            row = next(rb for rb in _open(project, date.fromisoformat(day))
                       if rb.entry.id == rid)
            assert row.silent_days == want, (rid, day, row.silent_days)
    followed = _project(FX["followed_after_due"]["entries"], pid="p-portal")
    row = next(rb for rb in _open(followed) if rb.entry.id == "e4")
    assert row.silent_days == ex("silent_after_due_followed")


def test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks(tmp_path):
    """TC-6347 (LLR-5712.3): `stage_blocked` — s1..s4, `sx`, `None` equal the examples'
    `false,false,true,false,false,false`; with `s3` deleted (ghost) it is false while
    `e4`, `e6` stay open — 7/7. NC: true for every stage, or no membership check."""
    blocked = need("taskboard.entries", "stage_blocked")
    board = load(main_board(tmp_path / "board.json"))
    for sid, want in ex("stage_blocked").items():
        assert blocked(_portal(board), None if sid == "null" else sid, TODAY) is want, sid
    ghost = load(ghost_board(tmp_path / "ghost" / "board.json"))
    gp = _portal(ghost)
    assert [rb.entry.id for rb in _open(gp)] == ex("ghost", "open_roadblocks")
    assert blocked(gp, ex("ghost", "deleted_stage"), TODAY) is ex("ghost", "stage_blocked_s3")


# =========================================================================== #
# HLR-5713 — the `E` row and the shared cleaning rule (pure parts)
# =========================================================================== #
def test_tc_6348_the_e_row_in_keymap():
    """TC-6348 (LLR-5713.1, layer-0 half): exactly one `KEYMAP` row for `E`, equal to
    `key_row`, placed right after the `add_task` row; the primary bar shows `E Entry`
    immediately after `a Add`; `app_bindings()` binds it — 2/2.
    NC: `e` bound instead of `E`, or no row."""
    from taskboard import keymap
    rows = [k for k in keymap.KEYMAP if k.keys == "E" or k.action == "entry_strip"]
    assert len(rows) == 1, rows
    row = rows[0]
    want = ex("key_row")
    assert {f: getattr(row, f) for f in want} == want
    actions = [k.action for k in keymap.KEYMAP]
    assert actions.index("entry_strip") == actions.index("add_task") + 1
    assert next(k for k in keymap.KEYMAP if k.keys == "e").action == "edit"
    for view in ("swimlanes", "gantt", "kanban"):
        tokens = keymap.key_bar_plain(1000, view, "primary").split(keymap.SEP)
        add = next(t for t in tokens if t.startswith("a "))
        assert tokens[tokens.index(add) + 1] == ex("key_token"), (view, tokens)
    assert any(b.key == "E" and b.action == "entry_strip" for b in keymap.app_bindings())


def test_tc_6352_one_cleaning_rule_and_one_cap():
    """TC-6352 (LLR-5713.5, layer-0 half): the shared `clean_line` gives `clean.crlf`,
    `.control`, `.tabs`, `.unicode`, a 250-character line `long_len` with tail
    `long_tail`; the entry kind uses the same cap; a cleaned Unicode line keeps its
    letters in the plan text — 6/6. NC: a kept control byte or line break."""
    from taskboard import strip
    for key in ("crlf", "control", "tabs", "unicode"):
        assert strip.clean_line(CLEAN_IN[key]) == ex("clean", key), key
    long = strip.clean_line(CLEAN_IN["long_len"])
    assert len(long) == ex("clean", "long_len")
    assert long.endswith(ex("clean", "long_tail"))
    assert strip.STRIP_MAX_CHARS == ex("constants", "strip_max_chars")


def test_tc_6352_unicode_stays_literal_in_the_plan(tmp_path):
    """TC-6352 (LLR-5713.5): `t: mañana ñ` is accepted (no date-strip non-ASCII refusal)
    and its text keeps `ñ` literally."""
    board = load(main_board(tmp_path / "board.json"))
    got = echo(board, ("stage", "p-portal", "s3"), ex("clean", "unicode"))
    assert got.ok, got.text
    body = ex("clean", "unicode").split(":", 1)[1].strip()
    assert plan_get(got.plan, "text").lower() == body.lower()
    assert body in got.text.lower()


def test_llr_5713_5_entries_and_strip_import_in_either_order(tmp_path):
    """E3 addendum E3-G2-21 (LLR-5713.5's one `clean_line`): `taskboard.entries` and
    `taskboard.strip` import in either order in a fresh interpreter (no import cycle)."""
    env = {**os.environ, "HOME": str(tmp_path), "USERPROFILE": str(tmp_path)}
    for order in ("import taskboard.entries, taskboard.strip",
                  "import taskboard.strip, taskboard.entries"):
        run = subprocess.run([sys.executable, "-c", order], cwd=os.getcwd(), env=env,
                             capture_output=True, text=True, timeout=120)
        assert run.returncode == 0, (order, run.stderr[-800:])


# =========================================================================== #
# HLR-5714 — the grammar
# =========================================================================== #
def _row_plan(board, line):
    """The echo of a `parse` row: a resolution on the open roadblock `e6`, anything else
    on stage `s3`."""
    want = ex("parse", line)
    selection = ("entry", "p-portal", "e6") if want["kind"] == "resolved" \
        else ("stage", "p-portal", "s3")
    got = echo(board, selection, line)
    assert got.ok, (line, got.text)
    return want, got.plan


def _assert_row(board, line, fields) -> None:
    want, plan = _row_plan(board, line)
    for f in fields:
        if f == "next" and want["kind"] == "roadblock" and want["next"] is None:
            assert plan_get(plan, "next") == ex("default_follow", "from_today"), line
        elif f == "due":
            assert plan_get(plan, "due") == want["due"], (line, plan_get(plan, "due"))
        else:
            assert plan_get(plan, f) == want[f], (line, f, plan_get(plan, f), want[f])


def test_tc_6354_the_kind_word(tmp_path):
    """TC-6354 (LLR-5714.1, amended by R-E5-4): `b:`, `bloqueo:`, `nota:`, `tarea:`,
    `resuelto:`, `B:` read their kinds, `resolve:` (no longer a kind word) and
    `x: no es tipo` are notes keeping the word (`Resolve: …`, `X: no es tipo`), no kind
    word is a note — 9/9. NC: exact `b:`/`n:`/`t:`/`r:` spelling only."""
    board = load(main_board(tmp_path / "board.json"))
    lines = ["b: api caída @maria next fri +jlo", "bloqueo: api caída @maria",
             "nota: acme pide facturación", "tarea: revisar contrato",
             "resuelto: servidor de QA reinstalado", "resolve: servidor de QA reinstalado",
             "B: mayúscula", "x: no es tipo", "el proveedor no entrega la API"]
    for line in lines:
        assert line in EX["parse"], line
        _assert_row(board, line, ("kind", "text"))


def test_tc_6354_only_the_exact_kind_words_are_kinds(tmp_path):
    """TC-6354 (LLR-5714.1 as amended by R-E5-4): the full English words `roadblock:`,
    `note:`, `task:`, `resolved:` read their kinds; `Re:`, `No:`, `Ta:`, `block:`,
    `bloq:` and `res:` are notes keeping the word in their text; on the open roadblock
    `e4`, `Re: llamada con el proveedor` echoes `echo.re_on_roadblock` (a follow-up,
    never a resolution) and on `s3` `No: hay acuerdo` echoes `echo.no_on_stage` (the
    «No» kept) — 12/12. Why: a prefix match read the e-mail idiom `Re:` as `r:` and
    resolved the selected roadblock by accident, which loses its tracking, the job of
    this batch (E5-G2-2). NC: accept any folded prefix of a kind word → `Re:` reads
    `resolved`: RED."""
    board = load(main_board(tmp_path / "board.json"))
    lines = ["roadblock: api caída @maria", "note: acme pide facturación",
             "task: revisar contrato", "resolved: servidor de QA reinstalado",
             "Re: llamada con el proveedor", "No: hay acuerdo", "Ta: pendiente",
             "block: api caída", "bloq: api caída", "res: servidor de QA reinstalado"]
    for line in lines:
        assert line in EX["parse"], line
        _assert_row(board, line, ("kind", "text"))
    for key in ("re_on_roadblock", "no_on_stage"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert got.ok and got.text == ex("echo", key), (key, got.text)


def test_tc_6355_owner_stakeholders_next_due_and_text(tmp_path):
    """TC-6355 (LLR-5714.2): owner `maria`, next, stakeholders `jlopez`, text `Api caída`;
    a task's trailing `fri` / `jan 11` its due; `t: revisar contrato` no due; `n: ácido`
    text `Ácido` — 5/5. NC: the kind or date word left in the text, a lower first letter."""
    board = load(main_board(tmp_path / "board.json"))
    for line in ("b: api caída @maria next fri +jlo", "t: probar pagos en sandbox fri +jlopez",
                 "t: llamar jan 11", "t: revisar contrato", "n: ácido"):
        assert line in EX["parse"], line
        fields = ("kind", "text", "owner", "stakeholders")
        fields += ("due",) if EX["parse"][line]["kind"] == "task" else ("next",)
        _assert_row(board, line, fields)


def test_tc_6356_an_unreadable_date_word_stays_in_the_text(tmp_path):
    """TC-6356 (LLR-5714.3): `b: con next no fecha @maria`, `n: texto next`, `t: mañana`,
    `t: llamar 9999-12-31` keep their words and read no date — 4/4.
    NC: swallowing the `next` word, or refusing the line on `DateWordError`."""
    board = load(main_board(tmp_path / "board.json"))
    for line in ("b: con next no fecha @maria", "n: texto next", "t: mañana",
                 "t: llamar 9999-12-31"):
        assert line in EX["parse"], line
        fields = ("kind", "text") + (("due",) if EX["parse"][line]["kind"] == "task"
                                     else ("next",))
        _assert_row(board, line, fields)


@pytest.mark.parametrize("line", list(EX["parse"]))
def test_at_5714_every_parse_row(tmp_path, line):
    """AT-5714 (HLR-5714, layer 0): every `parse` row read by `entries.parse_entry`
    (kind, text, owner, stakeholders, next, due) and by the echo's plan."""
    parse = need("taskboard.entries", "parse_entry")
    board = load(main_board(tmp_path / "board.json"))
    got = parse(line, board.people, TODAY)
    want = ex("parse", line)

    def field(name):
        v = got.get(name) if isinstance(got, dict) else getattr(got, name, None)
        return list(v) if name == "stakeholders" else iso(v)

    for name in ("kind", "text", "owner", "stakeholders", "next", "due"):
        assert field(name) == want[name], (line, name, field(name), want[name])
    if want["text"] or want["kind"] == "resolved":
        _assert_row(board, line, ("kind", "text", "owner", "stakeholders"))


def test_tc_6357_a_blank_text_shows_the_cue_unless_resolved(tmp_path):
    """TC-6357 (LLR-5714.4): with `s3` selected the empty line, `b: @maria next fri` and
    `b:` each give `messages.cue`, `ok` false, no plan; `r:` on the open `e6` is accepted
    with empty text (`plans.resolved_blank`, `echo.resolve_blank_stays_blocked`) — 4/4.
    NC: a roadblock accepted with empty text, or a blank `r:` refused."""
    board = load(main_board(tmp_path / "board.json"))
    for key in ("state_only_cue", "partial_cue"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("echo", key), False, None), key
        assert got.text == MSG["cue"]
    got = echo(board, ("stage", "p-portal", "s3"), "b:")
    assert (got.text, got.ok, got.plan) == (MSG["cue"], False, None)
    line, selection = PLAN_IN["resolved_blank"]
    got = echo(board, selection, line)
    assert got.ok and got.text == ex("echo", "resolve_blank_stays_blocked")
    plan_matches(got.plan, ex("plans", "resolved_blank"))
    assert plan_get(got.plan, "text") == ""


# =========================================================================== #
# HLR-5715 — owner, stakeholders, «sin responsable», the default follow-up
# =========================================================================== #
def test_tc_6358_the_owner_and_sin_responsable(tmp_path):
    """TC-6358 (LLR-5715.1): owner `maria`; `@nadie`, `@ma`, `@maria @luis` refused with
    the exact messages; a roadblock with no owner accepted (`owner` null, echo
    `roadblock_no_owner_default` with `sin responsable`) — 6/6 (the outcome's
    ` · sin responsable` is checked through the pilot). NC: refusing an ownerless roadblock
    or taking the first of an ambiguous prefix."""
    board = load(main_board(tmp_path / "board.json"))
    _assert_row(board, "b: api caída @maria next fri +jlo", ("owner",))
    for key in ("unknown_owner", "ambiguous_owner", "many_owners"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("echo", key), False, None), key
    line, selection = PLAN_IN["roadblock_no_owner"]
    got = echo(board, selection, line)
    assert got.ok and got.text == ex("echo", "roadblock_no_owner_default")
    assert "sin responsable" in got.text
    plan_matches(got.plan, ex("plans", "roadblock_no_owner"))
    assert plan_get(got.plan, "owner") is None


def test_tc_6359_stakeholders_resolved_deduplicated_and_capped(tmp_path):
    """TC-6359 (LLR-5715.2): stakeholders `["jlopez"]`; `+nadie`, `+ma` refused with the
    exact messages; `+laura +laura` keeps `laura` once; `stakeholders_max` distinct are
    accepted and one more gives `messages.stake_many` — 5/5.
    NC: duplicates kept, an unknown `+` token accepted, the 21st accepted."""
    from taskboard.people import Person
    board = load(main_board(tmp_path / "board.json"))
    _assert_row(board, "b: api caída @maria next fri +jlo", ("stakeholders",))
    for key in ("unknown_stake", "ambiguous_stake"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("echo", key), False, None), key
    got = echo(board, ("stage", "p-portal", "s3"), "n: algo +laura +laura")
    assert got.ok, got.text
    assert plan_get(got.plan, "stakeholders") == ["laura"]
    cap = ex("constants", "stakeholders_max")
    extra = {f"s{i:02d}": Person(f"s{i:02d}", f"Stake {i:02d}") for i in range(1, cap + 2)}
    board.people = {**board.people, **extra}
    handles = list(extra)
    got = echo(board, ("stage", "p-portal", "s3"),
               "n: algo " + " ".join(f"+{h}" for h in handles[:cap]))
    assert got.ok, got.text
    assert plan_get(got.plan, "stakeholders") == handles[:cap]
    got = echo(board, ("stage", "p-portal", "s3"),
               "n: algo " + " ".join(f"+{h}" for h in handles))
    assert (got.text, got.ok, got.plan) == (MSG["stake_many"], False, None)


def test_tc_6360_the_default_follow_up_is_two_working_days(tmp_path):
    """TC-6360 (LLR-5715.3): no `next` → `default_follow.from_today` labelled
    `from_today_label`; from Friday, Saturday and Sunday each `from_friday`/`_saturday`/
    `_sunday`; with that Monday a board holiday `with_holiday_monday`
    (`echo.roadblock_default_with_holiday`); a readable `next` has no default clause
    (`echo.roadblock_owner_mail`, `plans.roadblock_owner`) — 5/5.
    NC: calendar days, or the project calendar's holidays ignored."""
    from taskboard import dates, models
    board = load(main_board(tmp_path / "board.json"))
    line, selection = PLAN_IN["roadblock_no_owner"]
    got = echo(board, selection, line)
    assert plan_get(got.plan, "next") == ex("default_follow", "from_today")
    assert ex("default_follow", "from_today_label") in got.text
    assert dates.add_workdays(TODAY, ex("constants", "default_follow_wd"),
                              models.project_calendar(board, "p-portal")).isoformat() \
        == ex("default_follow", "board_calendar_from_today")
    for days, key in ((1, "from_friday"), (2, "from_saturday"), (3, "from_sunday")):
        got = echo(board, selection, line, TODAY + timedelta(days=days))
        assert got.ok and plan_get(got.plan, "next") == ex("default_follow", key), key
    holiday = ex("default_follow", "from_today")
    hol_board = load(main_board(tmp_path / "hol" / "board.json", calendar_add=[holiday]))
    got = echo(hol_board, selection, line)
    assert plan_get(got.plan, "next") == ex("default_follow", "with_holiday_monday")
    assert got.text == ex("echo", "roadblock_default_with_holiday")
    assert ex("default_follow", "with_holiday_label") in got.text
    line, selection = PLAN_IN["roadblock_owner"]
    got = echo(board, selection, line)
    assert got.text == ex("echo", "roadblock_owner_mail")
    assert "(2 wd, default)" not in got.text
    plan_matches(got.plan, ex("plans", "roadblock_owner"))


def test_tc_6360_tc_6368_day_and_month_labels():
    """TC-6360 / TC-6368 (LLR-5715.3, LLR-5717.5): `entries.day_label` and `entries.mon_d`
    give every `labels` row, from fixed tables (never `strftime`)."""
    day_label = need("taskboard.entries", "day_label")
    mon_d = need("taskboard.entries", "mon_d")
    for day, want in ex("labels").items():
        d = date.fromisoformat(day)
        assert day_label(d) == want["day_label"] == ex("day_label", day)
        assert mon_d(d) == want["mon_d"]
    assert day_label(TODAY) == ex("today_label")


# =========================================================================== #
# HLR-5716 — follow-up and resolve on a selected roadblock (pure parts)
# =========================================================================== #
def test_tc_6361_a_note_on_a_selected_roadblock_is_its_follow_up(tmp_path):
    """TC-6361 (LLR-5716.1, layer-0 half): on `e4` `n: llamada al proveedor next fri` →
    `plans.followup` and `echo.followup_next`; `n: sin fecha` → `plans.followup_no_next`
    and `echo.followup_no_next` (both clear «no follow-up»); on `e6` (followed) the echo
    `echo.followup_followed` has no clears clause. NC: `parent` null, no clears clause."""
    board = load(main_board(tmp_path / "board.json"))
    for plan_key, echo_key in (("followup", "followup_next"),
                               ("followup_no_next", "followup_no_next")):
        line, selection = PLAN_IN[plan_key]
        got = echo(board, selection, line)
        assert got.ok and got.text == ex("echo", echo_key), echo_key
        plan_matches(got.plan, ex("plans", plan_key))
        assert "«no follow-up»" in got.text
    line, selection = ECHO_IN["followup_followed"]
    got = echo(board, selection, line)
    assert got.ok and got.text == ex("echo", "followup_followed")
    assert "«no follow-up»" not in got.text
    assert plan_get(got.plan, "kind") == "followup"
    assert plan_get(got.plan, "parent") == selection[2]


def test_tc_6362_r_resolves_the_selected_roadblock(tmp_path):
    """TC-6362 (LLR-5716.2, layer-0 half): `echo.resolve_stays_blocked` (`plans.resolved`),
    `echo.resolve_blank_stays_blocked` (`plans.resolved_blank`), the lone roadblock's
    `echo.resolve_back_on_track`, and `echo.resolve_with_stake`.
    NC: the roadblock itself counted among `(K more)`, or a resolution text required."""
    board = load(main_board(tmp_path / "board.json"))
    for plan_key, echo_key in (("resolved", "resolve_stays_blocked"),
                               ("resolved_blank", "resolve_blank_stays_blocked")):
        line, selection = PLAN_IN[plan_key]
        got = echo(board, selection, line)
        assert got.ok and got.text == ex("echo", echo_key), echo_key
        plan_matches(got.plan, ex("plans", plan_key))
    line, selection = ECHO_IN["resolve_with_stake"]
    got = echo(board, selection, line)
    assert got.ok and got.text == ex("echo", "resolve_with_stake")
    lone = load(alone_board(tmp_path / "alone" / "board.json"))
    line, selection = ECHO_IN["resolve_back_on_track"]
    got = echo(lone, selection, line)
    assert got.ok and got.text == ex("echo", "resolve_back_on_track")
    assert ex("echo", "resolve_back_on_track_no_stage") in got.text


def test_tc_6363_r_without_a_selected_open_roadblock_is_refused(tmp_path):
    """TC-6363 (LLR-5716.3): `r: listo` on stage `s3`, on resolved `e3`, on note `e5` and
    with no selection on the one-project board → `messages.resolve_needs_roadblock`, `ok`
    false, no plan, nothing written; no selection on the two-project board →
    `messages.no_target` — 5/5. NC: resolving the stage's only open roadblock unselected."""
    path = main_board(tmp_path / "board.json")
    board = load(path)
    before_file, before_mem = path.read_bytes(), read_entries(_portal(board))
    for key in ("resolve_no_roadblock", "resolve_no_roadblock_e3", "resolve_no_roadblock_e5",
                "resolve_none_multi"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("echo", key), False, None), key
    assert ex("echo", "resolve_none_multi") == MSG["no_target"]
    one = load(single_board(tmp_path / "one" / "board.json"))
    line, selection = ECHO_IN["resolve_no_roadblock_none_single"]
    got = echo(one, selection, line)
    assert (got.text, got.ok, got.plan) == \
        (ex("echo", "resolve_no_roadblock_none_single"), False, None)
    assert got.text == MSG["resolve_needs_roadblock"]
    assert path.read_bytes() == before_file
    assert read_entries(_portal(board)) == before_mem
    # the NC itself: the stage's ONLY open roadblock is not resolved without a selection
    lone = load(alone_board(tmp_path / "alone" / "board.json"))
    line, selection = ECHO_IN["resolve_no_roadblock"]
    assert [rb.entry.stage for rb in _open(_portal(lone))] == [selection[2]]
    got = echo(lone, selection, line)
    assert (got.text, got.ok, got.plan) == (MSG["resolve_needs_roadblock"], False, None)


def test_tc_6379_a_roadblock_on_a_deleted_stage_can_still_be_followed_and_resolved(tmp_path):
    """TC-6379 (LLR-5716.4, layer-0 half): with `s3` deleted, `e6` targets `p-portal` with
    no stage (`ghost.target_e6`); `n: revisado con luis next mon` → `ghost.followup_echo`,
    plan stage `s3`, parent `e6`; `r: listo` → `ghost.resolve_echo`, stage `s3`, parent
    `e6`; `b: otro bloqueo` on `e6` and `n: algo` on task entry `e7` → `messages.no_target`.
    NC: no target for the deleted-stage entry, or the follow-up on another stage."""
    board = load(ghost_board(tmp_path / "board.json"))
    target = need("taskboard.entries", "entry_target")
    assert _target_row(target(board, ("entry", "p-portal", "e6"), TODAY)) \
        == ex("ghost", "target_e6")
    for key, stage_key, parent_key in (("followup_echo", "followup_plan_stage",
                                        "followup_plan_parent"),
                                       ("resolve_echo", "resolve_plan_stage",
                                        "resolve_plan_parent")):
        line, selection = GHOST_IN[key]
        got = echo(board, selection, line)
        assert got.ok and got.text == ex("ghost", key), key
        assert plan_get(got.plan, "stage") == ex("ghost", stage_key)
        assert plan_get(got.plan, "parent") == ex("ghost", parent_key)
    for key in ("roadblock_refused", "note_on_task_entry_refused"):
        line, selection = GHOST_IN[key]
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("ghost", key), False, None), key
        assert got.text == MSG["no_target"]


# =========================================================================== #
# HLR-5717 — landing, task creation and the exact echo (pure parts)
# =========================================================================== #
def test_tc_6364_the_target_follows_the_selection(tmp_path):
    """TC-6364 (LLR-5717.1): `targets.project` s3, `stage_s2` s2, `entry_e5` s2,
    `entry_e4` s3, `task_t_sso` s3 (its `Task.stage` field), `unknown_stage` and `none`
    null; `current_stage` at its six days — 13/13.
    NC: the selected entry's stage ignored, or always the first stage."""
    board = load(main_board(tmp_path / "board.json"))
    target = need("taskboard.entries", "entry_target")
    current = need("taskboard.entries", "current_stage")
    for name in ("project", "stage_s2", "entry_e5", "entry_e4", "task_t_sso",
                 "unknown_stage", "none"):
        assert _target_row(target(board, sel(TARGETS_IN[name]), TODAY)) \
            == ex("targets", name), name
    for day, want in ex("current_stage").items():
        got = current(_portal(board), date.fromisoformat(day))
        assert (None if got is None else got.id) == want, day
    assert current(board.project_by_id("p-app"), TODAY) is None


def test_tc_6365_no_target_refuses_and_writes_nothing(tmp_path):
    """TC-6365 (LLR-5717.2, layer-0 half): `targets.none`, `.unknown_stage`,
    `.task_no_stage`, `.task_ghost_stage`, `.foreign_entry` are null and `n: algo` on each
    gives `echo.no_target`, `ok` false, nothing written — 6/6.
    NC: an entry written with `stage = None`."""
    path = main_board(tmp_path / "board.json")
    board = load(path)
    before = path.read_bytes()
    target = need("taskboard.entries", "entry_target")
    line, _sel = ECHO_IN["no_target"]
    for name in ("none", "unknown_stage", "task_no_stage", "task_ghost_stage",
                 "foreign_entry"):
        selection = sel(TARGETS_IN[name])
        assert target(board, selection, TODAY) is None, name
        assert ex("targets", name) is None
        got = echo(board, selection, line)
        assert (got.text, got.ok, got.plan) == (ex("echo", "no_target"), False, None), name
    assert path.read_bytes() == before


def test_tc_6366_a_note_plan_lands_on_the_selected_entrys_stage(tmp_path):
    """TC-6366 (LLR-5717.3, layer-0 half): `n: diseño entregado a desarrollo` on `e5` →
    the plan `plans.note_s2` (stage s2, at TODAY, no owner/next/parent/task_id).
    NC: the stage omitted or another day."""
    board = load(main_board(tmp_path / "board.json"))
    line, selection = PLAN_IN["note_s2"]
    got = echo(board, selection, line)
    assert got.ok, got.text
    plan_matches(got.plan, ex("plans", "note_s2"))
    plan_cls = need("taskboard.strip", "EntryPlan")
    assert isinstance(got.plan, plan_cls)


def test_tc_6367_a_task_plan_carries_its_due_and_stage(tmp_path):
    """TC-6367 (LLR-5717.4, layer-0 half): `t: probar pagos en sandbox fri +jlopez` → the
    plan `plans.task` (due `2026-12-18`, stage s3, stakeholders `jlopez`).
    NC: the due dropped."""
    board = load(main_board(tmp_path / "board.json"))
    line, selection = PLAN_IN["task"]
    got = echo(board, selection, line)
    assert got.ok and got.text == ex("echo", "task_with_due")
    plan_matches(got.plan, ex("plans", "task"))


def test_tc_6368_the_exact_echoes(tmp_path):
    """TC-6368 (LLR-5717.5): `echo.roadblock_owner_mail`, `.roadblock_no_owner_default`,
    `.note`, `.note_no_email_stakeholder`, `.task_with_due`, `.task_no_due` exactly —
    6/6. NC: the owner's email in the owner clause, a stakeholder's email dropped, or the
    ` · in <stage> (<project>)` clause missing."""
    board = load(main_board(tmp_path / "board.json"))
    for key in ("roadblock_owner_mail", "roadblock_no_owner_default", "note",
                "note_no_email_stakeholder", "task_with_due", "task_no_due"):
        line, selection = ECHO_IN[key]
        got = echo(board, selection, line)
        assert got.ok, (key, got.text)
        assert got.text == ex("echo", key), key
    owner = ex("people", "maria")
    assert owner["email"] not in ex("echo", "roadblock_owner_mail")


def test_tc_6373_the_note_outcome_on_the_selected_note_e5(tmp_path):
    """TC-6373 (LLR-5719.2, layer-0 half of the note case): `n: diseño entregado a
    desarrollo` with the note `e5` selected plans a note on `e5`'s stage `s2`, and its
    exact outcome is `outcomes.note`. The stage gantt draws no row for a note (incG3,
    LLR-5729.1), so this premise lives here; the pilot commits the line from the `s2`
    stage row (conductor ruling at the incG3+G4 integration).
    NC: the selected entry's stage ignored → the outcome names another stage."""
    board = load(main_board(tmp_path / "board.json"))
    line, selection = OUTCOME_IN["note"]
    assert sel(selection)[0] == "entry"
    got = echo(board, selection, line)
    assert got.ok, got.text
    plan_matches(got.plan, ex("plans", "note_s2"))
    outcome = need("taskboard.strip", "entry_outcome")
    assert outcome(board, got.plan) == ex("outcomes", "note")


def test_tc_6378_a_full_log_refuses_the_line(tmp_path):
    """TC-6378 (LLR-5717.7, layer-0 half): a project already holding `entries_max` stored
    items refuses `n: algo` on `s3` with `commit_hostile.at_max_echo`; one fewer accepts
    it. NC: the 1,001st item appended (the whole log would read as none)."""
    path = full_board(tmp_path / "board.json")
    board = load(path)
    line, selection = NAMED["_full_echo"]
    got = echo(board, selection, line)
    assert {"text": got.text, "ok": got.ok} == ex("commit_hostile", "at_max_echo")
    assert got.text == MSG["entries_full"] and got.plan is None
    room = write_board(tmp_path / "room" / "board.json",
                       [project_rec({**FX["_full"], "entries": FX["exact"][:-1]})])
    got = echo(load(room), selection, line)
    assert got.ok, got.text


def test_tc_6378_an_over_cap_log_refuses_the_line_too(tmp_path):
    """TC-6378 (LLR-5717.7 as amended by R-E5-3, layer-0 half): a stored list OVER
    `entries_max` (the examples' `many`, 1,001 items) refuses `n: algo` on `s3` with
    `commit_hostile.over_max_echo`, the same cap message as a full one, and no plan. Why: the
    commit used to replace an over-cap log with the new entry, destroying every stored
    entry with no notice (E5-G2-1). NC: count only `== entries_max` as full → the line
    is accepted: RED."""
    assert len(FX["many"]) > EX["constants"]["entries_max"]
    path = write_board(tmp_path / "board.json",
                       [project_rec({**FX["_full"], "entries": FX["many"]})])
    board = load(path)
    line, selection = NAMED["_full_echo"]
    got = echo(board, selection, line)
    assert {"text": got.text, "ok": got.ok} == ex("commit_hostile", "over_max_echo")
    assert got.text == MSG["entries_full"] and got.plan is None


def test_hlr_5714_echo_is_pure(tmp_path):
    """HLR-5714 / I-G2-2: `echo_entry` writes nothing — the board file and the stored
    entries are the same after every echo of this file's lines."""
    path = main_board(tmp_path / "board.json")
    board = load(path)
    before, mem = path.read_bytes(), read_entries(_portal(board))
    for line, selection in list(ECHO_IN.values()) + list(PLAN_IN.values()):
        echo(board, selection, line)
    assert path.read_bytes() == before
    assert read_entries(_portal(board)) == mem
    assert len(board.tasks) == len(FX["TASKS"])
