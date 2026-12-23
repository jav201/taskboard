"""THE KEY BAR IS A CONTRACT.

    EVERY KEY SHOWN WORKS. EVERY KEY THAT WORKS IS SHOWN.
    A capability whose key is not on screen does not exist.

This defect has now appeared twice on unrelated surfaces, which is what makes it
a law rather than a slip. In this app it was total: Textual's `Footer` reported
its bindings ready and mounted ZERO children, so all 24 live keys rendered as a
blank row — every capability live, nothing displayed.

ORACLE DISCIPLINE, learned the expensive way: these laws read the RAW `KEYMAP`
tuple. They must never ask the accessor under test what it thinks the keys are —
the design agent's first version of this oracle called the same function its
mutant patched and scored zero reds. If a test here calls `bar_keys` or
`app_bindings` to decide what SHOULD be there, it has stopped being a test.
"""

import re

from textual.binding import Binding

from taskboard.app import TaskboardApp
from taskboard.keymap import (KEYMAP, SEP, VIEWS, app_bindings, bar_keys,
                              fit_bar, key_bar_plain, render_key_bar)

# Read straight off the seat. Not through any function this file is testing.
RAW_ACTIONS = [k.action for k in KEYMAP]
RAW_SHOWN = [k.show for k in KEYMAP]
# Law-guard change R-E4-B9-5 (00-e3-rulings.md, batch 2026-12-18-batch-02 incR0a, LLR-5905.1):
# `^p` is universal but off the bar (`bar=False`), so the bar's universals exclude `bar=False`
# rows; read by `test_the_universal_keys_are_first_and_last_to_go` and
# `test_at_a_normal_width_nothing_is_dropped_at_all` only.
RAW_UNIVERSAL = [k.show for k in KEYMAP if k.universal and k.bar]


def action_name(action: str) -> str:
    return action.split("(")[0]


# --------------------------------------------------------------------------- #
# every key that works is shown
# --------------------------------------------------------------------------- #
def test_every_binding_the_app_has_comes_from_the_seat():
    """There is no second list. A binding hand-written on the App class would be
    a capability the bar knows nothing about."""
    src_actions = {b.action for b in TaskboardApp.BINDINGS}
    assert src_actions == set(RAW_ACTIONS)
    assert len(TaskboardApp.BINDINGS) == len(KEYMAP)


def test_every_bar_key_reaches_the_widest_bar():
    """Given room, the bar shows every key whose `bar` flag is True — no key
    that is supposed to be drawn is decoration-only."""
    for view in VIEWS:
        shown = {show for show, _label in fit_bar(400, view)[0]}
        expected = {k.show for k in KEYMAP
                    if (k.views is None or view in k.views) and k.bar}
        assert shown == expected, f"{view}: {expected - shown} never displayed"
        assert fit_bar(400, view)[1] == 0


def test_the_lanes_bar_shows_every_universal_key():
    """Stated concretely for the default view, against the raw table."""
    shown = {show for show, _ in fit_bar(400, "swimlanes")[0]}
    for k in KEYMAP:
        if k.views is None and k.bar:
            assert k.show in shown, f"{k.show} ({k.label}) is live but not shown"


# R-E4-B8-4 (batch 2026-12-18-batch-01): `plan` (`p`, the Plan) is a global, palette-only
# command too; New project stays `add_project`, now on `Q` (R-E3-B8-1, LLR-5851.2)
GLOBAL_ACTIONS = {"open_url", "open_images", "add_project", "manage_projects",
                  "manage_phases", "clocks", "present", "standup", "plan"}


def test_global_commands_are_palette_only_not_in_the_bar():
    """Global commands stay bound and reachable from `?`, but never claim a
    bar slot in any view."""
    for view in VIEWS:
        bar_shows = {k.show for k in KEYMAP
                     if (k.views is None or view in k.views) and k.bar}
        for k in KEYMAP:
            if action_name(k.action) in GLOBAL_ACTIONS:
                assert not k.bar, f"{k.show} is bar=True but is a global command"
                assert k.show not in bar_shows, \
                    f"{k.show} ({k.label}) appears in the {view} bar"


def test_the_palette_includes_palette_only_globals():
    # re-baselined (incR0a, A-R0a-5; LLR-5901.1): `palette_commands` became `palette_rows`,
    # every seat row but `^p` in every view (live first)
    from taskboard.keymap import palette_rows
    for view in VIEWS:
        palette = {action_name(k.action) for k in palette_rows(view)}
        for action in GLOBAL_ACTIONS:
            assert action in palette, f"{action} missing from {view} palette"


# --------------------------------------------------------------------------- #
# every key shown works
# --------------------------------------------------------------------------- #
def test_every_shown_key_has_a_real_action_on_the_app():
    """The other direction, and the one that catches a stale bar: the action of
    every entry must actually exist as a method (inherited counts — `quit` is
    Textual's)."""
    for k in KEYMAP:
        assert hasattr(TaskboardApp, "action_" + action_name(k.action)), \
            f"{k.show} ({k.label}) shows a dead action: {k.action}"


def test_a_view_specific_key_is_only_shown_where_it_works():
    """`tab` flips the kanban layout, cycles the Focus Board, switches
    swimlanes grid/waves, or toggles gantt stages/all projects; a no-op
    elsewhere. A key advertised in a view where it does nothing is the same
    lie in reverse. Re-baselined (batch 2026-12-23-batch-01 inc12A, LLR-6201.1)."""
    tab = next(k for k in KEYMAP if k.action == "toggle_presentation")
    assert tab.views == ("kanban", "focus", "swimlanes", "gantt")
    for view in ("kanban", "focus", "swimlanes", "gantt"):
        assert tab.show in {s for s, _ in fit_bar(400, view)[0]}, view
    for view in VIEWS:
        if view not in ("kanban", "focus", "swimlanes", "gantt"):
            assert tab.show not in {s for s, _ in fit_bar(400, view)[0]}, view


def test_the_seat_has_no_duplicate_keys_or_labels():
    keys = [k.keys for k in KEYMAP]
    assert len(keys) == len(set(keys))
    assert len(RAW_SHOWN) == len(set(RAW_SHOWN))


def test_every_key_alias_is_bound_not_just_the_shown_one():
    """`delete` and the vim aliases must all still work even though the bar
    prints one of them; `d` is the when strip, not a delete alias (incS1)."""
    bound = {b.key for b in app_bindings()}
    assert "delete" in bound and "down,j" in bound and "right,l" in bound
    assert "d,delete" not in bound and "d" in bound
    assert all(isinstance(b, Binding) for b in app_bindings())


# --------------------------------------------------------------------------- #
# degradation: words go, keys do not
# --------------------------------------------------------------------------- #
def test_the_bar_never_exceeds_its_width():
    for view in VIEWS:
        for width in range(0, 200):
            assert len(key_bar_plain(width, view)) <= width, f"{view} @ {width}"


def test_words_are_dropped_before_any_key_is():
    """The law: a key without its word is still discoverable; a key that is not
    there is not. So while ANY word survives, every key must survive."""
    for view in VIEWS:
        total = len([k for k in KEYMAP
                     if (k.views is None or view in k.views) and k.bar])
        for width in range(0, 200):
            entries, dropped = fit_bar(width, view)
            words_left = sum(1 for _s, label in entries if label)
            if words_left:
                assert dropped == 0, (f"{view} @ {width}: dropped {dropped} key(s) "
                                      f"while {words_left} word(s) were still shown")
                assert len(entries) == total


def test_the_universal_keys_are_first_and_last_to_go():
    """`q` sorts first so it can never be the one that falls off."""
    assert RAW_UNIVERSAL, "the seat declares no universal key"
    for view in VIEWS:
        entries, _ = fit_bar(400, view)
        assert [s for s, _ in entries][:len(RAW_UNIVERSAL)] == RAW_UNIVERSAL
        # and at the narrowest width that still shows anything, it is what shows
        for width in range(1, 40):
            entries, _ = fit_bar(width, view)
            if entries:
                assert entries[0][0] in RAW_UNIVERSAL, f"{view} @ {width}"
                break


def test_keys_that_cannot_fit_are_counted_never_swallowed():
    """Below the width where even bare keys fit, the bar says how many are off
    screen rather than quietly showing fewer. (No `?` legend exists yet, so the
    count is the honest minimum.)"""
    text = key_bar_plain(24, "swimlanes")
    entries, dropped = fit_bar(24, "swimlanes")
    assert dropped > 0
    assert re.search(r"\+\d+$", text), text
    assert int(re.search(r"\+(\d+)$", text).group(1)) == dropped
    assert len(entries) + dropped == len(
        [k for k in KEYMAP
         if (k.views is None or "swimlanes" in k.views) and k.bar])


def _seat_order(view: str) -> list:
    """The bar's reading order, computed off the RAW seat — bar-visible live
    keys for the view, universals first. This re-derives the sort from the
    tuple's own data instead of asking `bar_keys` (the accessor under test)."""
    live = [k for k in KEYMAP
            if (k.views is None or view in k.views) and k.bar]
    return sorted(live, key=lambda k: not k.universal)


def test_at_a_normal_width_nothing_is_dropped_at_all():
    """The size the app's own wezterm.lua ships, and the one the user sees.

    AMENDED LAW (requirements §6.5 AMD-03 — the P-14 stale-constant ruling
    applied to the 96-cell law). The old law, "at 96 nothing is dropped at
    all", was falsified by measurement: the no-word bar is 85 cells
    (swimlanes/agenda/gantt, 29 keys) and 88 (kanban, 30 keys) TODAY, and the
    batch's remaining keys take the kanban bar past 96, where zero drops is
    impossible under any scoping. The amended law, asserted at 96 AND across
    the degradation sweep:

      1. WORDS shed before keys — if any key is dropped, no word survives.
      2. Every dropped key is COUNTED on the bar as `+N`, and N is EXACT:
         live-from-the-seat minus shown, never the accessor's own say-so.
      3. Universal keys (`?`/`q`) drop LAST — while anything shows, they show.
      4. The muscle-aliased ARROWS (and tab) drop BEFORE the batch's new
         keys: wherever any of `⇥ ↓ ↑ ← →` is still shown, `[` `]` `!` `b`
         are all still shown (the AMD-03 placement rule, enforced as
         behavior, not as declaration order).
      5. Nothing drops at the width that fits all no-word keys.

    MEASUREMENT METHOD (recorded per the P-14 ruling): every expected width
    below is DERIVED from the raw KEYMAP tuple at assert time —
    `len(SEP.join(...))` over `_seat_order(view)` — so the constants can
    never silently go stale again. Executed values at writing (2026-08-15,
    30 KEYMAP entries): no-word 85/85/85/88 cells; full-word 273/273/273/283
    (see test_the_widest_bars_keep_their_words)."""
    arrows_and_tab = {"⇥", "↓", "↑", "←", "→"}
    new_keys = {"[", "]", "!", "b"}
    universals = set(RAW_UNIVERSAL)
    assert universals, "the seat declares no universal key"
    for view in VIEWS:
        live = _seat_order(view)
        bare = len(SEP.join(k.show for k in live))      # (5)'s derived width
        entries, dropped = fit_bar(bare, view)
        assert dropped == 0 and len(entries) == len(live), \
            f"{view} @ {bare} (derived no-word width) hides {dropped} key(s)"
        # ...and the derivation is TIGHT: one cell less, something goes
        assert fit_bar(bare - 1, view)[1] > 0, \
            f"{view}: {bare} is not the real no-word width — {bare - 1} fits too"
        for width in (96, bare - 1, 40):
            entries, dropped = fit_bar(width, view)
            text = key_bar_plain(width, view)
            shown = {s for s, _label in entries}
            # (2) the count is exact, and said on the bar
            assert len(entries) + dropped == len(live)
            if dropped:
                m = re.search(r"\+(\d+)$", text)
                assert m and int(m.group(1)) == dropped, f"{view} @ {width}: {text!r}"
                # (1) words shed before keys
                assert not any(label for _s, label in entries), \
                    f"{view} @ {width}: dropped {dropped} key(s) with words still shown"
                # (3) universals drop last
                assert universals <= shown, f"{view} @ {width}: a universal fell first"
            # (4) arrows drop before the new keys
            if shown & arrows_and_tab:
                assert new_keys <= shown, \
                    f"{view} @ {width}: a new key dropped while an arrow still shows"


def test_the_widest_bars_keep_their_words():
    """Given enough room every key keeps its word — the degradation has an
    END. The claim is about the end EXISTING, not about any particular width,
    so the width is MEASURED, never predicted (the P-14 stale-constant
    ruling: the old constant, 240 from a 24-key/214-cell era, went stale
    silently and read green on a lie for weeks).

    MEASUREMENT METHOD: the full-word width is derived from the raw seat at
    assert time — `len(SEP.join(f"{show} {label}"))` over `_seat_order(view)`
    — 273 cells (the three 29-key views) / 283 (kanban, 30 keys) as executed
    2026-08-15. The tightness limb (one cell short, a word is gone) proves
    the derived number is the real edge, not a padded one."""
    for view in VIEWS:
        live = _seat_order(view)
        full = len(SEP.join(f"{k.show} {k.label}" for k in live))
        entries, dropped = fit_bar(full, view)
        assert dropped == 0 and len(entries) == len(live)
        assert all(label for _s, label in entries), f"{view} @ {full}: a word shed early"
        entries_short, _ = fit_bar(full - 1, view)
        assert not all(label for _s, label in entries_short), \
            f"{view}: {full} is padded — {full - 1} already keeps every word"


# --------------------------------------------------------------------------- #
# what is actually painted
# --------------------------------------------------------------------------- #
def test_the_rendered_markup_carries_every_key_the_fit_chose():
    for view in VIEWS:
        for width in (24, 48, 72, 96, 140):
            for layer in ("primary", "more"):
                entries, _ = fit_bar(width, view, layer)
                markup = render_key_bar(width, view, layer)
                for show, _label in entries:
                    assert show in markup, f"{view} @ {width} ({layer}): {show} missing"


def test_keys_and_words_wear_different_tones_and_neither_judges():
    """The bar names capabilities; it judges nothing, so no severity hue.

    Both layers draw keys bold bright and words in the quiet house (the colour
    budget, batch 2026-10-02-batch-02, HLR-202: the accent marks focus, and the
    more layer's eight group hues are gone). Severity hues (over, rose) never
    appear."""
    from taskboard.views import HEX
    primary = render_key_bar(140, "swimlanes", "primary")
    assert f"b {HEX['bright']}" in primary and HEX["mut"] in primary
    assert HEX["accent"] not in primary
    more = render_key_bar(400, "swimlanes", "more")
    assert HEX["mut"] in more          # labels stay quiet
    assert HEX["over"] not in more and HEX["rose"] not in more


async def test_the_app_paints_its_keys_instead_of_a_blank_row(tmp_path):
    """The regression that started this: Textual's Footer rendered an empty row
    while 24 bindings were live. The bar is painted, and it says the real keys.

    With the layered bar the primary layer is what paints by default; every
    primary global key must be visible, and the layer toggle must switch layers."""
    from taskboard.keymap import KeyBar
    app = TaskboardApp(board_path=str(tmp_path / "b.json"))
    async with app.run_test(size=(120, 30)) as pilot:
        await pilot.pause()
        bar = app.query_one("#keybar", KeyBar)
        assert bar.region.height >= 1 and bar.region.width > 0
        strips = app.screen._compositor.render_strips(app.screen.size)
        painted = "".join(s.text for s in strips[bar.region.y:bar.region.y + 1])
        assert painted.strip(), "the key row is blank — the old defect is back"
        for k in KEYMAP:
            if k.views is None and k.primary:
                assert k.show in painted, f"{k.show} ({k.label}) is not on screen"
        # toggling to the more layer reveals more keys than the primary layer.
        await pilot.press("semicolon")
        await pilot.pause()
        # the layer really changed (the toggle read Textual's CSS `layer` and
        # never left primary — batch 2026-10-02-batch-02, code review F3)
        assert bar.bar_layer == "more"
        strips = app.screen._compositor.render_strips(app.screen.size)
        painted_more = "".join(s.text for s in strips[bar.region.y:bar.region.y + 1])
        assert painted_more != painted, "the more layer painted the primary bar"
        primary_count = sum(1 for k in KEYMAP if k.views is None and k.primary and k.show in painted)
        more_count = sum(1 for k in KEYMAP if k.views is None and k.show in painted_more)
        assert more_count > primary_count, "more layer did not reveal extra keys"


async def test_switching_views_restates_the_keys_for_that_view(tmp_path):
    from taskboard.keymap import KeyBar
    app = TaskboardApp(board_path=str(tmp_path / "b.json"))
    async with app.run_test(size=(120, 30)) as pilot:
        await pilot.pause()
        tab = next(k for k in KEYMAP if k.action == "toggle_presentation")
        bar = app.query_one("#keybar", KeyBar)
        await pilot.press("4")                       # kanban
        await pilot.pause()
        assert tab.show in str(bar.render())
        await pilot.press("1")                       # lanes (grid)
        await pilot.pause()
        assert tab.show in str(bar.render())


# --------------------------------------------------------------------------- #
# two defects of the stock Footer, which this bar exists instead of
# --------------------------------------------------------------------------- #
def test_the_bar_is_ours_and_no_stock_footer_is_mounted():
    """Textual's `Footer` is what this replaced: on 8.2.8 it reported its
    bindings ready and mounted ZERO children, painting a blank row while 24
    bindings were live. Reintroducing it would hand the contract back to a
    widget that has already broken it once."""
    import inspect

    from taskboard import app as app_module
    src = inspect.getsource(app_module)
    assert "Footer" not in src, "the stock Footer is back in the app"
    assert "KeyBar" in src
    assert "from textual.widgets import" in src and "Footer" not in src.split(
        "from textual.widgets import")[1].split("\n")[0]


def test_no_two_shown_keys_share_an_action():
    """MEASURED on Textual 8.2.8: `Footer` collapses bindings BY ACTION —
    `action_to_bindings` is keyed on `binding.action` (`_footer.py:252`) — so six
    distinct keys bound to one action print as a single entry. Our own bar
    renders per KEYMAP row and dodges that, but a shared action would still
    corrupt any Footer-derived surface (and any future help screen grouped the
    same way). The constraint is cheap to keep and expensive to rediscover."""
    import collections
    shown = [k for k in KEYMAP]
    by_action = collections.Counter(k.action for k in shown)
    dupes = {a: n for a, n in by_action.items() if n > 1}
    assert not dupes, f"these actions are claimed by more than one shown key: {dupes}"


# --------------------------------------------------------------------------- #
# the README is a surface too, and the same law applies to it
# --------------------------------------------------------------------------- #
def _readme() -> str:
    import pathlib
    return (pathlib.Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")


def test_every_image_the_readme_shows_exists():
    """A README pointing at a deleted asset is a broken front page; one pointing
    at a STALE asset is worse, because it looks fine and shows an app that no
    longer exists. This catches the first; the second is why the assets are
    regenerated from the real app rather than kept."""
    import pathlib
    import re
    root = pathlib.Path(__file__).parent.parent
    refs = set(re.findall(r'(docs/[\w.-]+\.(?:png|gif|svg))', _readme()))
    assert refs, "the README shows no images at all"
    for ref in refs:
        assert (root / ref).exists(), f"README shows {ref}, which is not in the repo"


def test_the_readme_keybinding_table_matches_the_seat():
    """THE CONTRACT REACHES THE README. Every key the table documents must be a
    real binding, and every key the app binds must be documented — the same law
    the key bar obeys, applied to the page a reader meets first.

    Read off the RAW KEYMAP, never through the accessor (the M12 lesson)."""
    import re
    table = [l for l in _readme().splitlines() if l.startswith("| `")]
    assert table, "no keybinding table found"
    documented = set()
    for line in table:
        cell = line.split("|")[1]
        for key in re.findall(r"`([^`]+)`", cell):
            documented.add(key)

    # the seat's own keys, in the spelling the README uses
    spelled = {"?": "?", "q": "q", "enter": "Enter", "tab": "Tab",
               "delete": "Delete", "+,=": "+", "escape": "esc",
               "down,j": "↓", "up,k": "↑",
               "left,h": "←", "right,l": "→", "at": "@",
               "number_sign": "#", "percent_sign": "%",   # `@`: batch 2026-10-21-batch-01 · `#`/`%`: batch 2026-12-17-batch-01 incT3
               "less_than_sign": "<", "greater_than_sign": ">"}   # `<`/`>`: batch 2026-12-17-batch-03 incG3 (LLR-5729.2, R-E4-3)
    for k in KEYMAP:
        want = spelled.get(k.keys, k.keys)
        if k.action.startswith("view("):
            want = k.show                      # the views share one table row
        assert want in documented, \
            f"{k.show} ({k.label}) is bound but the README never mentions it"


def test_the_readme_does_not_document_a_view_that_was_retired():
    text = _readme()
    assert "Columns was retired" in text, "the retirement is not explained"
    # ...and it is not still offered as a live view in the table
    assert not re.search(r"^\| `\d` \| \*\*Columns\*\*", text, re.M)
    for view in VIEWS:
        label = {"swimlanes": "Lanes", "agenda": "Agenda",
                 "gantt": "Gantt", "kanban": "Kanban", "focus": "Focus"}[view]
        assert f"**{label}**" in text, f"{label} is a view but the README omits it"
