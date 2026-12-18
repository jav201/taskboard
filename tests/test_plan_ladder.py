"""incP1 — where each `~` comes from: the words of a name, the finished stages and their real
working days, and the sizing ladder (`plan.words`, `plan.finished_stages`, `plan.size_of`), at
layer 0 over in-memory boards.

Batch 2026-12-18-batch-01 · US-5805 · HLR-5822, HLR-5823 · LLR-5822.1-.6, LLR-5823.1-.6,
LLR-5829.3 · AT-5822, AT-5823 · TC-6726..TC-6736, TC-6765, TC-6769.

Why it matters: the owner never has durations, only steps. Every size the Plan proposes is marked
`~` and names where it came from, so it must come from the right history: the real working days a
similar stage took on his own boards (start to the day it closed, on that board's calendar), else
the board's median, else 3. Counting to the stage's end instead of its close, matching names
instead of words, keeping `con` as a word, matching the board by its name, or learning from a
hand-edited stage at the edge of the date range would each put a confident wrong number on screen.

Every expected record, word, size, rung and basis is read from `incP1/examples/examples.json`.
`taskboard.plan` does not exist on the base tree: each test reaches it inside its body, so every
node fails RED there on its own.
"""
from __future__ import annotations

from plan_fixture import (CAL, CAL_MX_US, DEV_KEY, EDGE_KEY, EDGE_NAME, EX, KEYS, ROUND,
                          assert_within, board, edge_board, fin_json, ladder_want,
                          long_stages_board, plan, project, read, round_boards, size_json, step,
                          timed)

FIN = EX["finished"]
LADDER = EX["ladder"]


def _finished():
    return plan("finished_stages")(round_boards())


def _edge():
    return plan("finished_stages")([(EDGE_KEY, EDGE_NAME, edge_board(), CAL)])


def _names(records) -> set:
    return {f.stage for f in records}


def _input_name(sid: str) -> str:
    return next(row[1] for row in FIN["edge_input"] if row[0] == sid)


def _size(row: dict, finished, key: str):
    return plan("size_of")(step(row["name"]), finished, key)


# =========================================================================== #
# AT-5822 / AT-5823
# =========================================================================== #
def test_at_5822_the_rounds_history():
    """AT-5822 (HLR-5822, LLR-5822.1-.6): `finished_stages` over the round's three boards (keys
    `desarrollo`, `comercial`, `operacion`; MX calendar) → `finished.round` in order with its
    words; over the edge board, edge-day stages included → `finished.edge`, never raising.
    NC: counting to the stage's end (`Diseño` 10, not 11)."""
    got = _finished()
    assert [fin_json(f) for f in got] == FIN["round"]
    assert [sorted(f.words) for f in got] == FIN["round_words"]
    assert [fin_json(f) for f in _edge()] == FIN["edge"]


def test_at_5823_where_each_tilde_comes_from():
    """AT-5823 (HLR-5823, LLR-5823.1-.6): `size_of` of each step of the owner's text on the board
    keyed `desarrollo` → `ladder.owner` (days, estimated, rung, basis), through the public calls
    only. NC: similar stages looked for on the plan's board only."""
    fin = _finished()
    steps = read(EX["grammar"]["owner"]["text"]).steps
    got = [{"name": s.name, **size_json(plan("size_of")(s, fin, DEV_KEY))} for s in steps]
    assert got == LADDER["owner"]


# =========================================================================== #
# LLR-5822.1 — real working days, start through closed, per board (TC-6726)
# =========================================================================== #
def test_tc_6726_real_working_days_start_through_closed():
    """TC-6726 (LLR-5822.1, `finished.round`): 12 records, Portal Acme `Diseño` 11 (to its close
    on 12-14, not its end 12-11), App móvil `Diseño` 10, Sitio Initech `Diseño` 13, Portal Acme
    `Descubrimiento` 9 across the 2026-11-16 holiday. NC: counting to the end (`Diseño` 10)."""
    assert [fin_json(f) for f in _finished()] == FIN["round"]


def test_tc_6726_each_board_counts_on_its_own_calendar():
    """TC-6726 (LLR-5822.1, `finished.calendar_per_board`): the same stage reads 10 on `Solo MX`
    and 9 on `MX y US` (Martin Luther King Day). NC: one calendar for every board."""
    case = FIN["calendar_per_board"]
    start, closed = case["stage"]
    (mx_name, _mx_days), (us_name, _us_days) = case["boards"]

    def one_stage(pid, sid):
        return board([project(pid, pid.upper(), [{"id": sid, "name": "Pruebas", "start": start,
                                                  "state": "done", "closed": closed}])])

    got = plan("finished_stages")([("solo-mx", mx_name, one_stage("m", "m1"), CAL),
                                   ("mx-y-us", us_name, one_stage("u", "u1"), CAL_MX_US)])
    assert [[f.board, f.days] for f in got] == case["boards"]
    assert [f.days for f in got] == [case["mx_days"], case["mx_us_days"]]


# =========================================================================== #
# LLR-5822.2 / .3 / .4 — one day at least, no duration, the 260 bound
# =========================================================================== #
def test_tc_6727_a_weekend_only_stage_counts_one():
    """TC-6727 (LLR-5822.2, `finished.edge` `Fin de semana`): 2026-12-05 to 2026-12-06 holds no
    working day and counts 1. NC: 0 kept, or the record dropped."""
    want = [r for r in FIN["edge"] if r[1] == _input_name("w1")]
    assert len(want) == 1
    assert [fin_json(f) for f in _edge() if f.stage == _input_name("w1")] == want


def test_tc_6728_stages_with_no_real_duration_are_left_out():
    """TC-6728 (LLR-5822.3, `finished.edge_input`): `w2` closed before its start, `w3` no start,
    `w4` no closed day, `w5` active, `w9` start `2026-1-5` are not listed. NC: the end used when
    there is no closed day (`Sin cierre` listed)."""
    names = _names(_edge())
    for sid in ("w2", "w3", "w4", "w5", "w9"):
        assert _input_name(sid) not in names, sid


def test_tc_6728_open_stages_are_not_finished():
    """TC-6728 (LLR-5822.3, `finished.round`): no active or planned stage of the round's boards
    is listed (Portal Acme `Integración`/`Lanzamiento`, `MVP`, App móvil `QA`, Campaña Q1 …)."""
    open_pairs = {(p["name"], s["name"]) for projects in ROUND.values() for p in projects
                  for s in p["stages"] if s["state"] != "done"}
    assert open_pairs
    got = {(f.project, f.stage) for f in _finished()}
    assert got == {(r[0], r[1]) for r in FIN["round"]}
    assert not got & open_pairs


def test_tc_6729_stages_over_260_working_days_are_left_out():
    """TC-6729 (LLR-5822.4, `finished.edge`): `Un año` (closed `edge_closed_260`) is listed at
    260; `Un año y un día` (closed `edge_closed_261`) and `Larguísima` are not. NC: no bound."""
    got = {f.stage: f.days for f in _edge()}
    closed = {row[0]: row[3] for row in FIN["edge_input"]}
    assert (closed["w7"], closed["w8"]) == (FIN["edge_closed_260"], FIN["edge_closed_261"])
    assert got[_input_name("w7")] == EX["constants"]["size_max"]
    assert [r for r in FIN["edge"] if r[1] == _input_name("w7")][0][3] == got[_input_name("w7")]
    assert _input_name("w8") not in got and _input_name("w6") not in got


# =========================================================================== #
# LLR-5822.5 — every board, archived projects, order, words (TC-6730)
# =========================================================================== #
def test_tc_6730_finished_stages_in_board_project_stage_order():
    """TC-6730 (LLR-5822.5, `finished.round`, `finished.round_words`): boards, then projects, then
    stages in stored order, each with its board's name and key and its stage name's words."""
    got = _finished()
    assert [fin_json(f) for f in got] == FIN["round"]
    assert [f.board_key for f in got] == [r[4] for r in FIN["round"]]
    assert set(KEYS.values()) >= {f.board_key for f in got}
    assert [sorted(f.words) for f in got] == FIN["round_words"]
    assert [sorted(f.words) for f in got] == [sorted(plan("words")(f.stage)) for f in got]


def test_tc_6730_archived_projects_count_and_hostile_stages_read_none():
    """TC-6730 (LLR-5822.5, `finished.edge`): the archived `Archivado` · `Archivada` 5 is listed;
    the project whose stored `stages` is `"no es una lista"` gives nothing and raises nothing.
    NC: archived projects skipped."""
    got = [fin_json(f) for f in _edge()]
    archived = [r for r in FIN["edge"] if r[0] == "Archivado"]
    assert len(archived) == 1 and archived[0] in got
    assert not [r for r in got if r[0] == "Hostil"]
    assert got == FIN["edge"]


# =========================================================================== #
# LLR-5822.6 — edge days are not learned from (TC-6769)
# =========================================================================== #
def test_tc_6769_edge_day_stages_are_not_learned_from():
    """TC-6769 (LLR-5822.6, R-E3-B8-7, `finished.edge_dates_input`): `w10` (start `0001-01-01`),
    `w11` (closed `9999-12-31`) and `w12` (end `9999-12-31`, closed 2026-12-04) are not listed,
    and the call raises nothing. NC: counted as `workdays_between(start − 1 day, closed)` (`w10`
    raises `OverflowError`)."""
    names = _names(_edge())
    for sid in ("w10", "w11", "w12"):
        assert _input_name(sid) not in names, sid


def test_tc_6769_a_count_beside_the_edge_never_steps_past_it():
    """TC-6769 (LLR-5822.6, `finished.edge`): `Casi borde inicio` (from `0001-01-02`) and `Casi
    borde fin` (closed `9999-12-30`) are listed at 4 each."""
    want = [r for r in FIN["edge"] if r[1] in (_input_name("w13"), _input_name("w14"))]
    assert len(want) == 2
    got = [fin_json(f) for f in _edge() if f.stage in (_input_name("w13"), _input_name("w14"))]
    assert got == want


# =========================================================================== #
# LLR-5823.1 / .2 — typed, similar (TC-6731, TC-6732)
# =========================================================================== #
def test_tc_6731_a_typed_size_wins():
    """TC-6731 (LLR-5823.1, `ladder.typed`, `ladder.owner`): `Desarrollo` typed 15 is 15, not
    estimated, rung `typed`, no basis; the owner's `Desarrollo` 15 and `Lanzamiento` 2 too. NC:
    the ladder run anyway (`Desarrollo` 19 `similar`)."""
    fin = _finished()
    typed = LADDER["typed"]
    got = plan("size_of")(step(typed["name"], size=typed["days"]), fin, DEV_KEY)
    assert size_json(got) == ladder_want(typed)
    want = {r["name"]: ladder_want(r) for r in LADDER["owner"] if r["rung"] == "typed"}
    assert len(want) == 2
    steps = [s for s in read(EX["grammar"]["owner"]["text"]).steps if s.name in want]
    assert {s.name: size_json(plan("size_of")(s, fin, DEV_KEY)) for s in steps} == want


def test_tc_6732_similar_stages_on_any_board_give_the_median():
    """TC-6732 (LLR-5823.2, `ladder.owner`): `Descubrimiento` 9 (2 stages), `Diseño` 11 (Portal
    Acme 11 · App móvil 10 · Sitio Initech 13), `Integración con SAP` 13, `QA` 5, each estimated,
    rung `similar`, its basis in order. NC: names matched exactly (`Integración con SAP`
    `board`)."""
    fin = _finished()
    want = {r["name"]: ladder_want(r) for r in LADDER["owner"] if r["rung"] == "similar"}
    assert len(want) == 4
    steps = [s for s in read(EX["grammar"]["owner"]["text"]).steps if s.name in want]
    assert {s.name: size_json(plan("size_of")(s, fin, DEV_KEY)) for s in steps} == want


def test_tc_6732_accents_and_case_are_ignored():
    """TC-6732 (LLR-5823.2, `ladder.accent_case`): `DISENO` on `Comercial` → 11 from the three
    `Diseño` stages."""
    row = LADDER["accent_case"]
    assert size_json(_size(row, _finished(), row["board_key"])) == ladder_want(row)


def test_tc_6732_a_similar_stage_on_another_board_counts():
    """TC-6732 (LLR-5823.2, `ladder.other_board_similar`): `Estrategia digital` on `Operación` →
    10 `similar` from `Comercial`'s `Estrategia`. NC: the plan's board only (3 `default`)."""
    row = LADDER["other_board_similar"]
    assert size_json(_size(row, _finished(), row["board_key"])) == ladder_want(row)


# =========================================================================== #
# LLR-5823.3 — the words of a name (TC-6733)
# =========================================================================== #
def test_tc_6733_the_words_of_a_name():
    """TC-6733 (LLR-5823.3, `words`): the 16 rows (`Diseño de la API` → `api`, `diseno`; `QA 2` →
    `qa`; `Fase 2026` → `fase`; `Pruebas con usuarios` → `pruebas`, `usuarios`; `Сборка модуля` →
    none …). NC: `con` kept, or 2-letter words dropped."""
    words = plan("words")
    assert len(EX["words"]) == 16
    for row in EX["words"]:
        assert sorted(words(row["name"])) == row["words"], row
    stop = plan("STOP_WORDS")
    assert sorted(set(stop)) == EX["constants"]["stop_words"]


# =========================================================================== #
# LLR-5823.4 / .5 — the board's median, the default (TC-6734, TC-6735)
# =========================================================================== #
def test_tc_6734_the_boards_median_when_nothing_is_similar():
    """TC-6734 (LLR-5823.4): the owner's `Capacitación` 10 (9 stages of `desarrollo`),
    `ladder.board_rung` `Pruebas con usuarios` 10, `ladder.no_words` `De la` 10, rung `board`."""
    fin = _finished()
    row = next(r for r in LADDER["owner"] if r["rung"] == "board")
    s = next(s for s in read(EX["grammar"]["owner"]["text"]).steps if s.name == row["name"])
    assert size_json(plan("size_of")(s, fin, DEV_KEY)) == ladder_want(row)
    for key in ("board_rung", "no_words"):
        row = LADDER[key]
        assert size_json(_size(row, fin, row["board_key"])) == ladder_want(row), key


def test_tc_6734_the_board_rung_matches_the_board_key():
    """TC-6734 (LLR-5823.4, E3-P1-6, `ladder.same_name_boards`): two boards both named
    `Desarrollo`; `Pruebas con usuarios` planned on `desarrollo-2` → 5 from its 2 stages, not the
    `by_name_median` 9. NC: the board matched by its name."""
    row = LADDER["same_name_boards"]
    (key1, name1), (key2, name2) = row["boards"]
    assert name1 == name2 and key2 == row["board_key"]
    intranet = board([project("d2", "Intranet", [
        {"id": "n1", "name": "Arranque", "start": "2026-11-03", "end": "2026-11-06",
         "state": "done", "closed": "2026-11-06"},
        {"id": "n2", "name": "Cierre", "start": "2026-11-09", "end": "2026-11-13",
         "state": "done", "closed": "2026-11-13"}])])
    boards = round_boards() + [(key2, name2, intranet, CAL)]
    assert [b[1] for b in boards if b[0] == key1] == [name1]
    fin = plan("finished_stages")(boards)
    got = _size(row, fin, row["board_key"])
    assert size_json(got) == ladder_want(row)
    assert got.days != row["by_name_median"]


def test_tc_6735_three_working_days_by_default():
    """TC-6735 (LLR-5823.5, `ladder.default_rung`): `Cotizar mudanza` on `Operación` (no finished
    stage, nothing similar) → 3 (`constants.default_days`), estimated, `default`, no basis."""
    row = LADDER["default_rung"]
    got = _size(row, _finished(), row["board_key"])
    assert size_json(got) == ladder_want(row)
    assert got.days == EX["constants"]["default_days"]


# =========================================================================== #
# LLR-5823.6 — the median (TC-6736)
# =========================================================================== #
def test_tc_6736_the_median_rounds_half_up():
    """TC-6736 (LLR-5823.6, `median`): the 7 rows through `size_of`'s `similar` rung (`[10, 11]`
    → 11, `[2, 3]` → 3, `[3, 2, 10, 1]` → 3, `[10, 11, 13]` → 11 …). NC: half to even
    (`[10, 11]` → 10)."""
    Finished, words = plan("Finished"), plan("words")
    name = "Etapa"
    for row in EX["median"]:
        fin = [Finished(project=f"P{i}", stage=name, board="B", days=d, board_key="b",
                        words=frozenset(words(name))) for i, d in enumerate(row["days"])]
        got = plan("size_of")(step(name), fin, "otro")
        assert (got.rung, got.days) == ("similar", row["median"]), row


# =========================================================================== #
# LLR-5829.3 — finished_stages at its bounds (TC-6765)
# =========================================================================== #
def test_tc_6765_finished_stages_at_their_bounds_in_time():
    """TC-6765 (LLR-5829.3, `performance.finished`): 5,000 done stages each spanning 20 years →
    no record (each over 260 working days) within 1 s (best of the timed runs after a warm-up).
    NC: every day of every span counted before the bound."""
    perf = EX["performance"]["finished"]
    boards = [("largo", "Largo", long_stages_board(), CAL)]
    best, times, got = timed(lambda: plan("finished_stages")(boards), runs=3)
    assert len(got) == perf["result_count"]
    assert_within("finished_stages 5,000 stages of 20 years", perf["threshold_seconds"], best,
                  times)
