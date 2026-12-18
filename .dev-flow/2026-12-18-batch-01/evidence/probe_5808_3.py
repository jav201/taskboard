"""E4 mutfix probe, LLR-5808.3 (`bind y with priority`): what `y` does wherever it can land.

Run by `e4_mutfix_p0p1.py probe LLR-5808.3 probe_5808_3.py` on the pristine tree and on the
mutant; every PROBE line is behaviour (never the binding's own `priority` flag), so identical
lines on both trees mean the mutant changes nothing the owner can see.

1. On the main screen with no strip, in each of the ten views, `y` with each focusable widget
   of the main screen focused, and then `y` again: does the panel open, then close? Also: which
   widgets of the main screen bind `y` or take text (the only ones a priority binding could
   pre-empt).
2. `check_action("tray")` in each place where LLR-5808.3 leaves `y` to another owner: the `d`
   strip and the `a` add strip on the main screen, and a pushed screen (`e`, `?`).
"""
from __future__ import annotations

from textual.widgets import Input, TextArea

from tray_fixture import frozen, panel_open, press, screen_name, settle, single_app, start

__all__ = ["frozen"]


def _y_owners(screen) -> list[str]:
    out = []
    for w in screen.query("*"):
        binds_y = any(getattr(b, "key", "") == "y" or "y" in str(getattr(b, "key", "")).split(",")
                      for b in getattr(w, "BINDINGS", []) if not isinstance(b, tuple))
        binds_y = binds_y or any(isinstance(b, tuple) and b[0] == "y" for b in getattr(w, "BINDINGS", []))
        if binds_y or isinstance(w, (Input, TextArea)) or hasattr(w, "key_y"):
            out.append(f"{type(w).__name__}#{w.id}")
    return sorted(out)


async def test_probe_5808_3_y_everywhere(tmp_path, frozen):
    app, _built = single_app(tmp_path)
    async with app.run_test(size=(196, 62), notifications=True) as pilot:
        await start(pilot)
        assert screen_name(app) == "Screen"
        for key in "1234567890":
            await press(pilot, key)
            focusable = [w for w in app.screen.focus_chain]
            print(f"PROBE view {app.view_mode}: main-screen y owners {_y_owners(app.screen)}; "
                  f"{len(focusable)} focusable")
            for w in [None, *focusable]:
                if w is not None:
                    app.set_focus(w)
                    await settle(pilot)
                where = "no focus" if w is None else f"{type(w).__name__}#{w.id}"
                await press(pilot, "y")
                opened = panel_open(app)
                await press(pilot, "y")
                print(f"PROBE   view {app.view_mode} focus {where}: y opens {opened}, "
                      f"y again closes {not panel_open(app)}, top {screen_name(app)}")
        await press(pilot, "1")
        app.selected_task_id = "t-pagos"
        app.refresh_view()
        await settle(pilot)
        # the strips: `d` (when) and `a` (add) on the main screen
        for key in ("d", "a"):
            await press(pilot, key)
            strip_open = app._when_strip is not None
            print(f"PROBE strip {key}: open {strip_open}; check_action(tray) "
                  f"{app.check_action('tray', ())}; focused {type(app.focused).__name__}")
            if strip_open:
                before = app.focused.value
                await press(pilot, "y")
                print(f"PROBE strip {key}: y typed {app.focused.value[len(before):]!r}, "
                      f"panel open {panel_open(app)}")
            await press(pilot, "escape")
            await settle(pilot)
        # pushed screens
        for key in ("e", "question_mark"):
            await press(pilot, key)
            print(f"PROBE pushed {key}: top {screen_name(app)}; check_action(tray) "
                  f"{app.check_action('tray', ())}")
            await press(pilot, "y")
            print(f"PROBE pushed {key}: after y top {screen_name(app)}, panel open {panel_open(app)}")
            await press(pilot, "escape")
            await settle(pilot)
            print(f"PROBE pushed {key}: after esc top {screen_name(app)}")
