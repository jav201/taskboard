"""incP1 — the Plan's line grammar, its refusals and hostile text: `plan.read_plan` and the line
helpers `plan.with_size` / `plan.with_solo`, at layer 0.

Batch 2026-12-18-batch-01 · US-5804 · HLR-5820, HLR-5821 · LLR-5820.1-.14, LLR-5821.1-.15 ·
AT-5820, AT-5821 · TC-6700..TC-6725, TC-6766..TC-6768.

Why it matters: the owner types a project's steps one per line and each line must become exactly
the stage he meant. A `2w` read as 14 days, a `Fase 2` read as a two-day `Fase` with no way out,
a `!` that only counts with a space, a blank line that orphans the tasks under it, or a pasted
100,000-line text that freezes the editor would each turn the Plan into a guess. A refused line
must say why, once, at its own line, in plain text, and read nothing.

Every expected step, size, problem and message is read from `incP1/examples/examples.json`.
`taskboard.plan` does not exist on the base tree: each test reaches it inside its body
(`plan_fixture.plan`), so every node fails RED there on its own.
"""
from __future__ import annotations

from plan_fixture import EX, TODAY, assert_within, big_text, one, plan, plan_json, read, timed
from taskboard import dates, modals

MSG = EX["messages"]
CONST = EX["constants"]


def _rows(key, **match):
    """The examples' grammar rows of `key` whose fields equal `match`."""
    return [r for r in EX["grammar"][key] if all(r[k] == v for k, v in match.items())]


def _pick(key, *lines):
    rows = [r for r in EX["grammar"][key] if r["line"] in lines]
    assert len(rows) == len(lines), (key, lines)
    return rows


def _stage_reads(row) -> dict:
    """An example row's `reads` for a stage line, without its `kind`."""
    return {k: v for k, v in row["reads"].items() if k != "kind"}


# =========================================================================== #
# AT-5820 / AT-5821
# =========================================================================== #
def test_at_5820_the_owners_text():
    """AT-5820 (HLR-5820, LLR-5820.1-.14): the owner's text reads the 7 steps of
    `grammar.owner.plan` (names, lines, sizes, solo `QA`, alongside `Integración con SAP`,
    `Diseño`'s two tasks on lines 3 and 4); with `by mar 26` the deadline 2027-03-26 on line 10;
    `Fase 2 ~` and `Fase 2 5d` read `Fase 2` with no size and with 5; the line helpers give every
    row of `line_helpers`. NC: `2w` read as 14 working days, or the `~` kept in the name."""
    owner = EX["grammar"]["owner"]
    assert plan_json(read(owner["text"])) == owner["plan"]
    by = EX["grammar"]["owner_by_mar26"]
    got = plan_json(read(by["text"]))
    assert got == by["plan"]
    assert (got["deadline"], got["deadline_line"]) == (by["plan"]["deadline"],
                                                       by["plan"]["deadline_line"])
    for row in _pick("estimate", "Fase 2 ~", "Fase 2 5d"):
        assert one(row["line"]) == row
    with_size, with_solo = plan("with_size"), plan("with_solo")
    for row in EX["line_helpers"]["with_size"]:
        assert with_size(row["line"], row["days"]) == row["result"], row
    for row in EX["line_helpers"]["with_solo"]:
        assert with_solo(row["line"], row["on"]) == row["result"], row


def test_at_5821_a_hostile_paste():
    """AT-5821 (HLR-5821, LLR-5821.1-.15): `problems.one_per_line` reads its four problems in line
    order; every `hostile.*` text reads its cleaned plan; the 100,000-line text reads 32 steps,
    200 tasks, its problem count and no deadline, never raising, within 1 s. NC: every failing
    rule recorded, controls kept, or no caps."""
    case = EX["problems"]["one_per_line"]
    assert plan_json(read(case["text"])) == case["plan"]
    for key, value in EX["hostile"].items():
        if "text" in value:
            assert plan_json(read(value["text"])) == value["plan"], key
    big = EX["hostile"]["big_100k_lines"]
    text = big_text()
    best, times, p = timed(lambda: read(text), runs=3)
    assert len(p.steps) == big["steps"]
    assert sum(len(s.tasks) for s in p.steps) == big["tasks"]
    assert len(p.problems) == big["problems"]
    assert p.deadline is None and big["deadline"] is None
    assert_within("read_plan 100,000 lines", EX["performance"]["read_plan"]["threshold_seconds"],
                  best, times)


# =========================================================================== #
# LLR-5820.1 — lines are `str.splitlines()`, numbered from 1 (TC-6700)
# =========================================================================== #
def test_tc_6700_lines_are_splitlines_numbered_from_1():
    """TC-6700 (LLR-5820.1, `grammar.lines`): CRLF, CR, U+2028 and VT breaks split as
    `grammar.lines.split`; steps on lines 1, 2, 3, 4, 5 and 7 as `grammar.lines.plan`. NC: a split
    on `\\n` only makes `QA 2\\rLanzamiento` one line."""
    case = EX["grammar"]["lines"]
    assert case["text"].splitlines() == case["split"]          # the input is the editor's split
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6700_owner_text_line_numbers():
    """TC-6700 (LLR-5820.1, `grammar.owner`): steps on lines 1, 2, 5, 6, 7, 8, 9, tasks on lines 3
    and 4 (a line's number is its editor row + 1)."""
    want = EX["grammar"]["owner"]["plan"]["steps"]
    p = read(EX["grammar"]["owner"]["text"])
    assert [s.line_no for s in p.steps] == [s["line_no"] for s in want]
    assert [list(s.task_lines) for s in p.steps] == [s["task_lines"] for s in want]


# =========================================================================== #
# LLR-5820.2 — names as typed (TC-6701)
# =========================================================================== #
def test_tc_6701_stage_names_in_line_order():
    """TC-6701 (LLR-5820.2, `grammar.owner`): the 7 names `Descubrimiento` … `Lanzamiento` in line
    order."""
    want = [s["name"] for s in EX["grammar"]["owner"]["plan"]["steps"]]
    assert [s.name for s in read(EX["grammar"]["owner"]["text"]).steps] == want


def test_tc_6701_names_keep_accents_case_and_markup():
    """TC-6701 (LLR-5820.2, `grammar.markup_accents`): `[bold]Diseño[/bold] Ñandú` and `ÁRBOL de
    pruebas` keep their accents, case and markup characters. NC: folding or escaping them."""
    case = EX["grammar"]["markup_accents"]
    assert plan_json(read(case["text"])) == case["plan"]


# =========================================================================== #
# LLR-5820.3 / .4 — the size slot (TC-6702, TC-6703)
# =========================================================================== #
def test_tc_6702_size_words_read_in_working_days():
    """TC-6702 (LLR-5820.3, `grammar.sizes`): every row with a size — `QA 3`, `3d`, `3D` → 3,
    `2w`, `2W` → 10, `Desarrollo 3w` → 15, `52w`/`260` → 260 … NC: `w` as 7 days (`QA 2w` 14)."""
    rows = [r for r in EX["grammar"]["sizes"] if r["size"] is not None]
    assert len(rows) == 11
    for row in rows:
        assert one(row["line"]) == row


def test_tc_6702_a_last_number_is_the_size():
    """TC-6702 (LLR-5820.3, R-OWN-8-1): `Sprint 1 5` → `Sprint 1` 5 and `Fase 2` → `Fase` 2: the
    last number on a line is its size, as in the round."""
    for row in _pick("sizes", "Sprint 1 5", "Fase 2"):
        assert one(row["line"]) == row


def test_tc_6702_an_explicit_size_keeps_the_number_in_the_name():
    """TC-6702 (LLR-5820.3, `grammar.estimate`): `Fase 2 5d` → `Fase 2` sized 5 (the owner's way
    to keep the number)."""
    for row in _pick("estimate", "Fase 2 5d"):
        assert one(row["line"]) == row


def test_tc_6703_no_size_word_keeps_the_word_in_the_name():
    """TC-6703 (LLR-5820.4, `grammar.sizes`): `Diseño`, `Release v2`, `Fase dos`, `QA ３` (a
    full-width digit) and `QA 3 d` read no size with the whole line as the name. NC: any Unicode
    digit read as a size (`QA ３` 3)."""
    rows = [r for r in EX["grammar"]["sizes"] if r["size"] is None and r["problem"] is None]
    assert len(rows) == 5
    for row in rows:
        assert one(row["line"]) == row


# =========================================================================== #
# LLR-5820.5 / .6 — the marks (TC-6704, TC-6705)
# =========================================================================== #
def test_tc_6704_bang_in_the_marks_is_solo():
    """TC-6704 (LLR-5820.5, `grammar.marks`): `! QA`, `!QA`, `| ! QA`, `!| QA`, `!! QA`,
    `  !   QA  3 ` read solo. NC: requiring `! ` with a space (`!QA` not solo)."""
    rows = _rows("marks", solo=True)
    assert len(rows) == 6
    for row in rows:
        assert one(row["line"], "Diseño\n") == row


def test_tc_6704_a_bang_after_the_name_is_text():
    """TC-6704 (LLR-5820.5): `QA !` reads not solo, named `QA !`."""
    for row in _pick("marks", "QA !"):
        assert one(row["line"], "Diseño\n") == row


def test_tc_6705_bar_in_the_marks_is_alongside():
    """TC-6705 (LLR-5820.6, `grammar.marks`): `| ! QA`, `!| QA`, `| Integración con SAP`, `|QA`,
    `||  QA` read alongside; `! QA` does not. NC: only a leading `|` (`!| QA` not alongside)."""
    rows = _rows("marks", alongside=True) + _pick("marks", "! QA")
    assert len(rows) == 6
    for row in rows:
        assert one(row["line"], "Diseño\n") == row


# =========================================================================== #
# LLR-5820.7 / .8 — task lines (TC-6706, TC-6707)
# =========================================================================== #
def test_tc_6706_task_lines_join_the_stage_above():
    """TC-6706 (LLR-5820.7, `grammar.tasks`): `Diseño` holds `Mockups`, `Revisión`, `Mockups 3`,
    `! no mark` (lines 2, 3, 4, 6) and `QA` holds `x` (line 8): no size or mark read off a title.
    NC: a size read off a task title (`Mockups 3` → `Mockups`)."""
    case = EX["grammar"]["tasks"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6706_owner_tasks_with_their_lines():
    """TC-6706 (LLR-5820.7, `grammar.owner`): `Diseño` holds `Mockups` and `Revisión con Globex`
    on lines 3 and 4."""
    want = [(s["tasks"], s["task_lines"]) for s in EX["grammar"]["owner"]["plan"]["steps"]]
    got = [(list(s.tasks), list(s.task_lines)) for s in read(EX["grammar"]["owner"]["text"]).steps]
    assert got == want


def test_tc_6707_an_empty_task_line_is_skipped():
    """TC-6707 (LLR-5820.8, `grammar.tasks` line 5 `  -   `): it adds no task and no problem.
    NC: `A task needs a stage above it.` or a task `""` for it."""
    case = EX["grammar"]["tasks"]
    p = read(case["text"])
    assert 5 not in {n for s in p.steps for n in s.task_lines}
    assert "" not in {t for s in p.steps for t in s.tasks}
    assert [list(x) for x in p.problems] == case["plan"]["problems"] == []


def test_tc_6707_bare_dash_lines_add_no_task():
    """TC-6707 (LLR-5820.8, `hostile.big_100k_lines`): its bare `-` lines add no task, so the 200
    tasks kept are all titled and the problem count is the examples'."""
    big = EX["hostile"]["big_100k_lines"]
    p = read(big_text())
    tasks = [t for s in p.steps for t in s.tasks]
    assert "" not in tasks and len(tasks) == big["tasks"]
    assert len(p.problems) == big["problems"]


# =========================================================================== #
# LLR-5820.9 — `by <day>` (TC-6708)
# =========================================================================== #
def test_tc_6708_by_reads_the_shipped_date_words():
    """TC-6708 (LLR-5820.9, `grammar.deadline`): the 8 rows (`by mar 26`, `BY fri`, `By +2w`,
    `by 2027-02-26`, `by today`, `by eom`, `by 26 feb`, `  by   feb   26  `) read their day on
    line 2, as `dates.read_date_word` names it. NC: `by` matched case-sensitively."""
    for row in EX["grammar"]["deadline"]:
        p = read("QA\n" + row["line"])
        assert (p.deadline.isoformat(), p.deadline_line) == (row["deadline"],
                                                              row["deadline_line"]), row
        assert list(p.problems) == []
        rest = row["line"].strip().split(None, 1)[1]
        assert p.deadline == dates.read_date_word(rest, TODAY)       # the shipped reader's day


# =========================================================================== #
# LLR-5820.10 / .11 — blank lines, duplicates (TC-6709, TC-6710)
# =========================================================================== #
def test_tc_6709_blank_lines_are_skipped():
    """TC-6709 (LLR-5820.10, `grammar.blank`): `Mockups` stays a task of `Diseño` and `QA` stays
    alongside across empty and spaces-only lines. NC: a blank line ends the stage."""
    case = EX["grammar"]["blank"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6710_duplicate_names_and_titles_are_kept():
    """TC-6710 (LLR-5820.11, `grammar.duplicates`): two steps `QA`, the second holding `x`, `x`.
    NC: steps merged by name."""
    case = EX["grammar"]["duplicates"]
    assert plan_json(read(case["text"])) == case["plan"]


# =========================================================================== #
# LLR-5820.12 — the trailing `~` (TC-6766)
# =========================================================================== #
def test_tc_6766_a_trailing_tilde_estimates_and_keeps_the_number():
    """TC-6766 (LLR-5820.12, R-OWN-8-1, `grammar.estimate`): `Fase 2 ~` → `Fase 2`, `Lanzamiento
    2027 ~` → `Lanzamiento 2027`, `! Fase 2 ~` → `Fase 2` solo, `QA ~`, `Sprint 1 ~`, each with no
    size and no problem. NC: `~` kept in the name, or `Fase` sized 2."""
    rows = [r for r in EX["grammar"]["estimate"]
            if r["name"] is not None and r["size"] is None]
    assert len(rows) == 5
    for row in rows:
        assert one(row["line"]) == row


# =========================================================================== #
# LLR-5820.13 — `with_size` (TC-6767)
# =========================================================================== #
def test_tc_6767_with_size_changes_only_the_size_slot():
    """TC-6767 (LLR-5820.13, `line_helpers.with_size`, stage rows): each result, and what it reads
    below a `Diseño` line (`Fase 2 5d` + None → `Fase 2 ~`, read `Fase 2` with no size; `Fase 2` +
    None → `Fase`; `Desarrollo 3w` + 3 → `Desarrollo 3`; `Fase 2b` + None → `Fase 2b ~`). NC: the
    size dropped with no `~` written (`Fase 2` reads `Fase` sized 2)."""
    with_size = plan("with_size")
    rows = [r for r in EX["line_helpers"]["with_size"] if r["reads"]["kind"] == "stage"]
    assert rows
    for row in rows:
        got = with_size(row["line"], row["days"])
        assert got == row["result"], row
        assert {k: v for k, v in one(got, "Diseño\n").items() if k != "line"} == \
            _stage_reads(row), row


def _pool():
    """Every stage line of the grammar examples that reads a step (`line_helpers.round_trip`)."""
    g = EX["grammar"]
    pool = [r["line"] for r in g["sizes"] + g["estimate"] + g["marks"] if r["name"] is not None]
    assert len(pool) == EX["line_helpers"]["round_trip"]["lines"]
    return pool


def test_tc_6767_with_size_keeps_name_and_marks_on_every_grammar_line():
    """TC-6767 (LLR-5820.13, `line_helpers.round_trip`): over the 32 stage lines, `None` keeps the
    name and marks with no size, and 5 keeps them with size 5 — 32 of 32 each."""
    with_size = plan("with_size")
    rt = EX["line_helpers"]["round_trip"]
    none_same = five_same = 0
    for line in _pool():
        r0 = one(line, "Diseño\n")
        rn, r5 = one(with_size(line, None), "Diseño\n"), one(with_size(line, 5), "Diseño\n")
        none_same += (rn["name"], rn["size"], rn["solo"], rn["alongside"]) == (
            r0["name"], None, r0["solo"], r0["alongside"])
        five_same += (r5["name"], r5["size"], r5["solo"], r5["alongside"]) == (
            r0["name"], 5, r0["solo"], r0["alongside"])
    assert (none_same, five_same) == (rt["size_none_same_name"], rt["size_5_same_name"])


def test_tc_6767_with_size_leaves_other_lines_unchanged():
    """TC-6767 (LLR-5820.13): `  - Mockups`, `by mar 26`, `""` and a spaces-only line come back
    unchanged."""
    with_size = plan("with_size")
    rows = [r for r in EX["line_helpers"]["with_size"] if r["reads"]["kind"] != "stage"]
    assert {r["reads"]["kind"] for r in rows} == {"task", "deadline", "blank"}
    for row in rows:
        assert row["unchanged"] and with_size(row["line"], row["days"]) == row["line"], row


# =========================================================================== #
# LLR-5820.14 — `with_solo` (TC-6768)
# =========================================================================== #
def test_tc_6768_with_solo_sets_the_mark_in_the_marks():
    """TC-6768 (LLR-5820.14, `line_helpers.with_solo`, stage rows): `| Integración con SAP` on →
    `| ! Integración con SAP`; `!! QA`, `!| QA`, `|! QA` off → `QA`, `| QA`, `| QA`; `  Diseño 3`
    on → `  ! Diseño 3`; `! QA` on unchanged. NC: only a leading `! ` removed (`!! QA` stays
    solo)."""
    with_solo = plan("with_solo")
    rows = [r for r in EX["line_helpers"]["with_solo"] if r["reads"]["kind"] == "stage"]
    assert rows
    for row in rows:
        got = with_solo(row["line"], row["on"])
        assert got == row["result"], row
        assert {k: v for k, v in one(got, "Diseño\n").items() if k != "line"} == \
            _stage_reads(row), row


def test_tc_6768_with_solo_keeps_the_rest_on_every_grammar_line():
    """TC-6768 (LLR-5820.14, `line_helpers.round_trip`): over the 32 stage lines, flipping the
    mark keeps name, size and alongside; setting it to what it is returns the line — 32 of 32."""
    with_solo = plan("with_solo")
    rt = EX["line_helpers"]["round_trip"]
    flip_same = same_unchanged = 0
    for line in _pool():
        r0 = one(line, "Diseño\n")
        rf = one(with_solo(line, not r0["solo"]), "Diseño\n")
        flip_same += (rf["name"], rf["size"], rf["solo"], rf["alongside"]) == (
            r0["name"], r0["size"], not r0["solo"], r0["alongside"])
        same_unchanged += with_solo(line, r0["solo"]) == line
    assert (flip_same, same_unchanged) == (rt["solo_flip_same_rest"], rt["solo_same_unchanged"])


def test_tc_6768_with_solo_leaves_other_lines_unchanged():
    """TC-6768 (LLR-5820.14): `  - Mockups`, `by fri` and `""` come back unchanged."""
    with_solo = plan("with_solo")
    rows = [r for r in EX["line_helpers"]["with_solo"] if r["reads"]["kind"] != "stage"]
    assert {r["reads"]["kind"] for r in rows} == {"task", "deadline", "blank"}
    for row in rows:
        assert row["unchanged"] and with_solo(row["line"], row["on"]) == row["line"], row


def test_tc_e5_b8_3_with_solo_off_never_changes_the_kind():
    """TC-E5-B8-3 (LLR-5820.14, E5-B8-3): `alt+s` off on a solo stage whose name starts `by` or
    `-` (`line_helpers.solo_kind_kept`: `! by hand 2`, `! by mar 26`, `! - Mockups 3`,
    `!By the river`) returns the line unchanged — still that solo stage — because no spelling
    without the mark keeps it a stage. Why: the bare `by mar 26` is a deadline that a keep
    writes as the project's due date (R-OWN-8-2), and `- Mockups 3` a task; the owner asked
    only to drop a mark. And over every stage line of the grammar examples plus these, setting
    the mark either way never changes the line's kind.
    NC: rewrite whatever the result reads as (the E4 tree) → `by mar 26`, a deadline: RED."""
    from taskboard.plan import _kind
    with_solo = plan("with_solo")
    kept = EX["line_helpers"]["solo_kind_kept"]
    rows = {r["line"]: r for r in EX["line_helpers"]["with_solo"]}
    assert len(kept) == 4 and set(kept) <= set(rows)
    for line in kept:
        row = rows[line]
        assert (row["on"], row["result"], row["unchanged"]) == (False, line, True), row
        got = with_solo(line, False)
        assert got == line, (line, got)
        assert {k: v for k, v in one(got, "Diseño\n").items() if k != "line"} == \
            _stage_reads(row), row
        assert row["reads"]["kind"] == "stage" and row["reads"]["solo"] is True, row
    for line in _pool() + kept:
        for on in (True, False):
            assert _kind(with_solo(line, on).strip()) == "stage", (line, on)


def test_tc_e5_b8_6_read_plan_decides_the_kind_through_kind(monkeypatch):
    """TC-E5-B8-6 (LLR-5820.1, E5-B8-6, P1): `read_plan` decides each line's kind through the
    one `_kind` the line helpers use — with `_kind` patched to read every non-blank line as a
    stage, `Diseño`, `- Mockups` and `by fri` read as three stages and no deadline, and both
    helpers then treat `- Mockups` as a stage. Why: the module's rule is one grammar, one
    reader; two copies of the kind rule let `alt+s`/`alt+<n>` and the reading disagree about a
    line. NC: the E4 tree decides the kind inline in `read_plan` → a task and a deadline: RED."""
    import taskboard.plan as plan_mod
    monkeypatch.setattr(plan_mod, "_kind", lambda body: "stage" if body else "blank")
    got = read("Diseño\n- Mockups\nby fri")
    assert [s.name for s in got.steps] == ["Diseño", "- Mockups", "by fri"]
    assert (got.deadline, got.problems) == (None, ())
    assert plan("with_size")("- Mockups", 2) == "- Mockups 2"
    assert plan("with_solo")("- Mockups", True) == "! - Mockups"


# =========================================================================== #
# LLR-5821.1 / .2 — no name, a long name (TC-6711, TC-6712)
# =========================================================================== #
def test_tc_6711_a_line_with_no_name_is_refused():
    """TC-6711 (LLR-5821.1): `3`, `! 3`, `|`, `!`, `~` and `! ~` read no step and
    `A stage needs a name.` at line 1. NC: `3` read as a stage named `3`."""
    for key in ("only_size", "only_marks_size", "only_bar", "only_bang"):
        case = EX["problems"][key]
        assert plan_json(read(case["text"])) == case["plan"], key
    for row in _pick("estimate", "~", "! ~"):
        assert one(row["line"]) == row
        assert row["problem"] == MSG["no_name"]


def test_tc_6711_no_name_text_equals_the_forms_notice():
    """TC-6711 (LLR-5821.1): the plan's problem is the project form's own `STAGE_NO_NAME`."""
    assert MSG["no_name"] == modals.STAGE_NO_NAME
    assert [m for _n, m in read(EX["problems"]["only_size"]["text"]).problems] == \
        [modals.STAGE_NO_NAME]


def test_tc_6712_a_name_over_80_is_refused():
    """TC-6712 (LLR-5821.2): an 80-character name reads a step; 81 characters, and 81 after
    whitespace collapses, read `A stage name takes at most 80 characters.` at line 1. NC: the
    name cut to 80."""
    most = CONST["stage_name_max"]
    p80 = read("a" * most)
    assert [list(x) for x in p80.problems] == EX["problems"]["name_80"]
    assert [s.name for s in p80.steps] == ["a" * most]
    p81 = read("a" * (most + 1))
    assert [list(x) for x in p81.problems] == EX["problems"]["name_81"]
    assert list(p81.steps) == []
    spaced = "   " + "b " * (most // 2) + "c   3"           # 81 characters once collapsed
    assert len(" ".join(spaced.split()[:-1])) == most + 1
    assert plan_json(read(spaced)) == EX["problems"]["name_81_spaces"]


def test_tc_6712_a_one_megabyte_line_is_refused():
    """TC-6712 (LLR-5821.2, `hostile.one_line_1m`): a 1,000,000-character line reads no step and
    the long-name problem at line 1."""
    case = EX["hostile"]["one_line_1m"]
    p = read("x" * case["chars"])
    assert len(p.steps) == case["steps"]
    assert [list(x) for x in p.problems] == case["problems"]


def test_tc_6712_name_long_text_equals_the_forms_notice():
    """TC-6712 (LLR-5821.2): the plan's problem is the form's `STAGE_NAME_TOO_LONG`."""
    assert MSG["name_long"] == modals.STAGE_NAME_TOO_LONG
    p = read("a" * (CONST["stage_name_max"] + 1))
    assert [m for _n, m in p.problems] == [modals.STAGE_NAME_TOO_LONG]


# =========================================================================== #
# LLR-5821.3 / .4 — size attempts and range (TC-6713, TC-6714)
# =========================================================================== #
def test_tc_6713_a_size_attempt_is_refused():
    """TC-6713 (LLR-5821.3): `QA 12345`, `QA 99999999999999999999`, `QA -3`, `QA +3`, `QA 3.5`,
    `QA 3x`, `Fase 2b`, `QA ~5`, `Fase 2~` read no step and `messages.not_size`. NC: a size
    attempt kept in the name (`QA -3` a step)."""
    rows = _rows("sizes", problem=MSG["not_size"]) + _rows("estimate", problem=MSG["not_size"])
    assert len(rows) == 9
    for row in rows:
        assert one(row["line"]) == row


def test_tc_6714_a_size_out_of_range_is_refused():
    """TC-6714 (LLR-5821.4): `QA 0`, `QA 0d`, `QA 0w`, `QA 261`, `QA 53w`, `QA 9999w` and the
    owner's likeliest `Lanzamiento 2027` read no step and `messages.size_range`. NC: clamped to
    1..260 (`QA 261` a step of 260)."""
    rows = _rows("sizes", problem=MSG["size_range"]) + _rows("estimate",
                                                             problem=MSG["size_range"])
    assert len(rows) == 7
    for row in rows:
        assert one(row["line"]) == row


def test_tc_6714_the_size_bound_is_inclusive():
    """TC-6714 (LLR-5821.4): `QA 260` and `QA 52w` read `constants.size_max` (260)."""
    for row in _pick("sizes", "QA 260", "QA 52w"):
        assert one(row["line"]) == row
        assert row["size"] == CONST["size_max"]


# =========================================================================== #
# LLR-5821.5 / .6 — `|` first, the 33rd stage (TC-6715, TC-6716)
# =========================================================================== #
def test_tc_6715_a_bar_with_no_stage_above_is_refused():
    """TC-6715 (LLR-5821.5, `problems.bar_first`): the problem at line 1 and one step `Diseño`.
    NC: read as a plain step (two steps)."""
    case = EX["problems"]["bar_first"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6716_the_33rd_stage_is_refused():
    """TC-6716 (LLR-5821.6, `problems.stages_33`): 33 stages with a task each → 32 steps, the
    last `Etapa k32`, the problem at line 65, 32 tasks (the 33rd's task left out). NC: 33
    steps."""
    case = EX["problems"]["stages_33"]
    text = "\n".join(f"Etapa k{k}\n- tarea {k}" for k in range(1, CONST["stages_max"] + 2))
    p = read(text)
    assert len(p.steps) == case["steps"] and p.steps[-1].name == case["last_step"]
    assert [list(x) for x in p.problems] == case["problems"]
    assert sum(len(s.tasks) for s in p.steps) == case["tasks"]


def test_tc_6716_stages_many_text_equals_the_forms_notice():
    """TC-6716 (LLR-5821.6): the plan's problem is the form's `STAGES_TOO_MANY`."""
    assert MSG["stages_many"] == modals.STAGES_TOO_MANY
    text = "\n".join(f"Etapa k{k}" for k in range(1, CONST["stages_max"] + 2))
    assert [m for _n, m in read(text).problems] == [modals.STAGES_TOO_MANY]


# =========================================================================== #
# LLR-5821.7 / .8 / .9 / .10 — task refusals (TC-6717..TC-6720)
# =========================================================================== #
def test_tc_6717_a_task_before_any_stage_is_refused():
    """TC-6717 (LLR-5821.7, `problems.task_first`): the problem at line 1; `Diseño` holds the one
    `Mockups` of line 3. NC: given to the next stage (two tasks)."""
    case = EX["problems"]["task_first"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6718_tasks_of_a_refused_stage_are_left_out():
    """TC-6718 (LLR-5821.8, `problems.unread_stage_tasks`): one problem (line 2) and
    `Descubrimiento` holding no task. NC: the tasks given to the last read step."""
    case = EX["problems"]["unread_stage_tasks"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6719_a_task_title_over_200_is_refused():
    """TC-6719 (LLR-5821.9): a 200-character title is a task; 201 reads `A task title takes at
    most 200 characters.` at line 2. NC: the title cut to 200."""
    most = CONST["task_title_max"]
    p200 = read("QA\n- " + "t" * most)
    assert [list(x) for x in p200.problems] == EX["problems"]["title_200"]
    assert [list(s.tasks) for s in p200.steps] == [["t" * most]]
    p201 = read("QA\n- " + "t" * (most + 1))
    assert [list(x) for x in p201.problems] == EX["problems"]["title_201"]
    assert [list(s.tasks) for s in p201.steps] == [[]]


def test_tc_6720_the_201st_task_is_refused():
    """TC-6720 (LLR-5821.10, `problems.tasks_201`): 200 tasks, the last `t200`, the problem at
    line 202. NC: no cap (201 tasks)."""
    case = EX["problems"]["tasks_201"]
    p = read("QA\n" + "\n".join(f"- t{k}" for k in range(1, CONST["tasks_max"] + 2)))
    assert len(p.steps[0].tasks) == case["tasks"] and p.steps[0].tasks[-1] == case["last_task"]
    assert [list(x) for x in p.problems] == case["problems"]


# =========================================================================== #
# LLR-5821.11 / .12 — deadline refusals (TC-6721, TC-6722)
# =========================================================================== #
def test_tc_6721_an_unreadable_deadline_is_refused():
    """TC-6721 (LLR-5821.11): `by`, `by mañana`, `by feb 30`, `by 2050-01-01` keep no deadline and
    record `dates.refusal_notice("deadline", <rest>)` at line 2. NC: `by` alone read as no line."""
    for key in ("deadline_empty", "deadline_spanish", "deadline_feb30", "deadline_far"):
        case = EX["problems"][key]
        p = read(case["text"])
        assert plan_json(p) == case["plan"], key
        rest = case["text"].split("\n")[1][len("by"):]
        assert [m for _n, m in p.problems] == [dates.refusal_notice("deadline", rest)], key


def test_tc_6721_a_long_deadline_text_is_not_echoed():
    """TC-6721 (LLR-5821.11, `problems.deadline_long`): the short notice, with no echo."""
    case = EX["problems"]["deadline_long"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6722_a_second_deadline_is_refused():
    """TC-6722 (LLR-5821.12, `problems.deadline_twice`): deadline 2026-12-25 from line 1 and
    `The deadline is already set on line 1.` at line 3. NC: the later line wins."""
    case = EX["problems"]["deadline_twice"]
    assert plan_json(read(case["text"])) == case["plan"]


def test_tc_6722_a_deadline_after_a_refused_one_is_read():
    """TC-6722 (LLR-5821.12, `problems.deadline_after_bad`): the refusal at line 1 and the
    deadline 2026-12-25 from line 3, with no "already set"."""
    case = EX["problems"]["deadline_after_bad"]
    assert plan_json(read(case["text"])) == case["plan"]


# =========================================================================== #
# LLR-5821.13 / .14 / .15 — controls, one problem per line, the big paste
# =========================================================================== #
def test_tc_6723_control_characters_are_removed_first():
    """TC-6723 (LLR-5821.13): `bell_nul` → `Diseño` 3, `escape_bang` → solo `QA`, `c1_task` →
    task `Mockups`, `nul_by` → deadline 2026-12-25, `del_char` → `Diseño` 10, `csi_title` →
    `[31mRojo[0m` 2, `tab_size`/`nbsp_size` → `Diseño` 3. NC: controls kept."""
    keys = [k for k, v in EX["hostile"].items() if "text" in v]
    assert len(keys) == 8
    for key in keys:
        case = EX["hostile"][key]
        assert plan_json(read(case["text"])) == case["plan"], key


def test_tc_6724_one_problem_per_line_in_line_order():
    """TC-6724 (LLR-5821.14, `problems.one_per_line`): `| 0` → the size problem only; `! 3` and
    `|  ` → no name; line 5 → the long title; four problems in line order. NC: every failing rule
    recorded (line 1 three problems)."""
    case = EX["problems"]["one_per_line"]
    p = read(case["text"])
    assert [list(x) for x in p.problems] == case["plan"]["problems"]
    lines = [n for n, _m in p.problems]
    assert lines == sorted(set(lines))
    assert plan_json(p) == case["plan"]


def test_tc_6725_a_100k_line_text_reads_in_time():
    """TC-6725 (LLR-5821.15, `hostile.big_100k_lines`, `performance.read_plan`): 100,000 lines
    (about 1 MB) read totally — 32 steps, 200 tasks, the problem count, no deadline — within 1 s
    (best of the timed runs after a warm-up). NC: every line above rescanned for each task."""
    big = EX["hostile"]["big_100k_lines"]
    text = big_text()
    assert text.count("\n") + 1 == EX["performance"]["read_plan"]["lines"]
    best, times, p = timed(lambda: read(text), runs=3)
    assert (len(p.steps), sum(len(s.tasks) for s in p.steps), len(p.problems), p.deadline) == \
        (big["steps"], big["tasks"], big["problems"], big["deadline"])
    assert_within("read_plan 100,000 lines", EX["performance"]["read_plan"]["threshold_seconds"],
                  best, times)

