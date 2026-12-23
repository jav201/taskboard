"""incP3 (batch 2026-12-18-batch-01) at layer 0 — the seat's `Q` row, the `?` help's pinned
line, the key delivery of `Q`, the README rows, the product-string law, the quit question's
text and which drafts wait.

LLR-5851.2, .3, .5 · LLR-5860.1, .3 · TC-6861, TC-6862, TC-6903, TC-6904, TC-6906.

Why these matter: `p` is now the Plan, so every place that teaches the new-project key must
say `Q` — the seat, the help, the README and the app's own strings — or the owner presses `p`
and gets a Plan he did not ask for. The quit question must name exactly the drafts that hold
typing no keep holds.

Every expected value comes from `incP3/examples/examples.json` through `plan_keep_fixture`;
the P3 seams are reached lazily, so each node fails RED on the base tree on its own.
"""
from __future__ import annotations

import pytest

import palette_fixture as r0a
import plan_keep_fixture as fx
from plan_keep_fixture import PROJECT, SIZE, ex, ex2, frozen, no_clipboard  # noqa: F401


def _row(k) -> dict:
    return {"keys": k.keys, "show": k.show, "action": k.action, "label": k.label,
            "bar": k.bar, "views": k.views}


def _seat_q() -> dict:
    """P3's `seat.Q`, re-baselined (incR0a, A-R0a-5; LLR-5902.3, HLR-5851 amended): `Q` is
    named `seat_r0a.q_label.after` (`New project`, was `seat_r0a.q_label.before`)."""
    row = ex("seat", "Q")
    assert row["label"] == r0a.ex("seat_r0a", "q_label", "before")
    return {**row, "label": r0a.ex("seat_r0a", "q_label", "after")}


def _q_bound() -> None:
    """`Q` is on the seat and bound to `add_project` (the precondition of every `Q` arm)."""
    from taskboard import keymap
    from taskboard.app import TaskboardApp
    assert [_row(k) for k in keymap.KEYMAP if k.keys == "Q"] == [_seat_q()]
    assert ("Q", "add_project") in {(b.key, b.action) for b in TaskboardApp.BINDINGS}


# =========================================================================== #
# LLR-5851.2 — the seat's `Q` row, the help, the key delivery
# =========================================================================== #
@pytest.mark.parametrize("arm", ["seat", "help-76", "q-delivery"])
def test_tc_6861_the_seat_q_row_and_the_help(arm):
    """TC-6861 (LLR-5851.2): `keymap.KEYMAP` holds `seat.Q` (palette-only) and no other row on
    `Q`, right after P2's `seat.p`; the help's pinned line at width 76 is
    `help_global.after_p3_76`; Textual 8.2.8 reads `Q` as `Q` from the legacy and the kitty
    form (`key_delivery.Q`) and the app binds it.
    NC put `Q` on the bar (`bar=True`): the row differs from `seat.Q`: RED."""
    from taskboard import keymap
    from taskboard.modals import global_lines
    if arm == "seat":
        _q_bound()
        order = [_row(k) for k in keymap.KEYMAP]
        # re-baselined (R-E1-B9-8 / R-E1-R3-6, 00-e1-rulings.md, batch 2026-12-18-batch-02
        # incR3a, LLR-5972.1; R-BE-B11-4, batch 2026-12-22-batch-01 inc11B, LLR-6110.1): R3a's
        # `r Postmortem` sits after `p`, and inc11B's `D Project info` sits after `r`
        r = r0a.R3A_SEAT["row"]
        r_row = {f: r[f] for f in ("keys", "show", "action", "label", "bar")} | \
            {"views": tuple(r["views"])}
        d = r0a.INC11B_SEAT
        d_row = {"keys": d["key"], "show": d["show"], "action": d["action"],
                 "label": d["label"], "bar": False, "views": tuple(d["views"])}
        at = order.index(_seat_q())
        assert order[at - 1] == d_row
        assert order[at - 2] == r_row
        assert order[at - 3] == ex("seat", "p") == ex2("seat", "p")
        assert ex("seat", "Q_free_before") is True        # base: `Q` was free (examples)
    elif arm == "help-76":
        entries = [f"{k.show} {k.label}" for k in keymap.global_keys("gantt")]
        # re-baselined (incR0a, A-R0a-5; LLR-5905.2, LLR-1603.2 amended): `^p Palette` leads
        # the line and `Q` reads `New project` (`global.gantt.r0a`); P3's own entries and
        # their packing at 76 are checked with R0a's two changes taken back
        assert entries == r0a.ex("global", "gantt", "r0a")
        ctrl_p = r0a.ex("seat_r0a", "ctrl_p_row")
        q = r0a.ex("seat_r0a", "q_label")
        # re-baselined (R-E1-B9-8 / R-E1-R3-6, incR3a LLR-5972.5; R-BE-B11-4, inc11B
        # LLR-6110.1): R3a's `r Postmortem` and inc11B's `D Project info` are taken back too
        r = r0a.R3A_SEAT["row"]
        d = r0a.INC11B_SEAT
        p3 = [e.replace(f"Q {q['after']}", f"Q {q['before']}") for e in entries
              if e not in (f"{ctrl_p['show']} {ctrl_p['label']}",
                           f"{r['show']} {r['label']}",
                           f"{d['show']} {d['label']}")]
        assert p3 == fx.help_entries()
        merged = [e for e in p3 if e in ex("help_global", "after_p3")]
        assert global_lines(merged, 76) == ex("help_global", "after_p3_76")
    else:
        import codecs
        import taskboard.modals  # noqa: F401  (the shipped alt-digit unshadow runs on import)
        from textual._xterm_parser import XTermParser
        _q_bound()
        for form in ("legacy", "kitty"):
            seq, want = ex("key_delivery", "Q", form)
            parser = XTermParser()
            raw = codecs.decode(seq, "unicode_escape")
            got = [e.key for e in parser.feed(raw) if hasattr(e, "key")]
            got += [e.key for e in parser.feed("") if hasattr(e, "key")]
            assert got == want, (form, got)


# =========================================================================== #
# LLR-5851.3 — the README rows
# =========================================================================== #
@pytest.mark.parametrize("arm", ["keys-table", "no-p-for-new-project",
                                 "shipped-guards-unchanged"])
def test_tc_6862_the_readme_rows(arm):
    """TC-6862 (LLR-5851.3, R-E3-B8-2): the `## Keys` table holds `readme.rows` in place of
    `readme.row_replaced`; the Key Reference cell and the Projects line say `Q`, so none of
    the 3 places teaches `p`; with `Q` on the seat the shipped README guards pass with no
    re-baseline.
    NC leave the old row: `p` documented as New project: RED."""
    text = fx.README.read_text(encoding="utf-8")
    if arm == "keys-table":
        keys = fx.keys_section(text)
        # re-baselined (integrator ruling R-E4-B9-I1, batch 2026-12-18-batch-02 incR0a;
        # HLR-5851 amended): the `Q` row names `New project` (`fx.readme_rows`)
        for row in fx.readme_rows():
            assert keys.count(row) == 1, row
        assert ex("readme", "row_replaced") not in text
    elif arm == "no-p-for-new-project":
        fx.readme_rows_hold()
    else:
        _q_bound()
        import test_keymap
        test_keymap.test_the_readme_keybinding_table_matches_the_seat()
        test_keymap.test_the_readme_does_not_document_a_view_that_was_retired()


# =========================================================================== #
# LLR-5851.5 — no product string names `p` for a new project
# =========================================================================== #
def test_tc_6903_no_product_string_names_p_for_a_new_project():
    """TC-6903 (LLR-5851.5, E3-P2-4): a scan of every `taskboard/*.py` line for `law.pattern`
    finds nothing (base: `law.hits_on_base`, the two `views.py` hints being P2's
    LLR-5840.7 and the `modals.py` picker string P3's).
    NC change the `views.py` hints only: the scan finds `modals.py`: RED."""
    assert len(ex("law", "hits_on_base")) == 3
    assert fx.law_hits() == []


# =========================================================================== #
# LLR-5860.1 / LLR-5860.3 — which drafts wait, and the question's text
# =========================================================================== #
@pytest.mark.parametrize("arm", ["cases"])
async def test_tc_6904_which_drafts_wait(tmp_path, frozen, arm):
    """TC-6904 (LLR-5860.1, partial: the entries are set, not typed): each of the 8 cases of
    `waiting` (text, kept) → it is named by `waiting_drafts()` exactly when its `waits`, in
    the entries' insertion order.
    NC count every draft entry: `kept_unchanged` waits: RED."""
    waiting_drafts = fx.need_app("waiting_drafts")
    cases = ex("waiting")
    assert len(cases) == 8
    app, _built = fx.make_app(tmp_path / "boards")
    async with app.run_test(size=SIZE) as pilot:
        await fx.boot(pilot)
        drafts = getattr(app, "plan_drafts")
        for i, (name, case) in enumerate(cases.items()):
            entry = {"text": case["text"], "project": name}
            if case["kept"] is not None:
                entry["kept"] = case["kept"]
            drafts[(str(tmp_path / f"case-{i}" / "board.json"), f"p-{i}")] = entry
        assert waiting_drafts(app) == [n for n, c in cases.items() if c["waits"]]


def _names_in(question: str) -> list[str]:
    """The names a `quit_many` question shows, read from between its brackets."""
    inner = question[question.index("(") + 1:question.rindex(")")]
    return [n for n in inner.split(", ") if n != "…"]


@pytest.mark.parametrize("arm", ["text"])
def test_tc_6906_the_question_names_the_drafts(arm):
    """TC-6906 (LLR-5860.3, partial: the function, not the modal): one name → `quit.one`;
    Portal Globex and Mudanza de oficina → `quit.two`; four names → `quit.four` (at most
    `quit.names_max` named, then `, …`); `Acme\\nX\\tY` → `quit.hostile_name`.
    NC no `views._plain_line`: the hostile name breaks the line: RED."""
    quit_question = fx.need("taskboard.modals", "quit_question")
    mudanza = next(p["name"] for p in ex2("fixture", "projects", "Operación")
                   if p["id"] == "o-mudanza")
    assert quit_question([PROJECT]) == ex("quit", "one")
    assert quit_question([PROJECT, mudanza]) == ex("quit", "two")
    four = _names_in(ex("quit", "four"))
    assert len(four) == ex("quit", "names_max") and four[:2] == [PROJECT, mudanza]
    assert quit_question(four + ["a fourth project"]) == ex("quit", "four")
    assert quit_question(["Acme\nX\tY"]) == ex("quit", "hostile_name")
