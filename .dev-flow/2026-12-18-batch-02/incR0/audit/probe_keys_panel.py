"""Probe: `ctrl+p` → `Keys` (Textual's HelpPanel) on the real app, in the kanban, the gantt and
the flow view: which app keys does the panel list, and does it follow the view? Uses
probe_r0.py's setup (throwaway HOME, frozen TODAY, the fixture). Prints; writes nothing.

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python probe_keys_panel.py
"""
import asyncio, re, sys, pathlib
sys.argv = [sys.argv[0]]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import probe_r0 as P  # noqa: E402  (HOME, freeze and fixture set on import)


async def one(ctx):
    P.write_fixture()
    app = P.open_app()
    async with app.run_test(size=P.SIZE) as pilot:
        await P.enter(pilot, ctx)
        await P.press(pilot, "ctrl+p")
        await P.type_text(pilot, "Keys")
        await pilot.pause(0.9)
        await P.press(pilot, "enter")
        await P.settle(pilot, 4)
        panels = list(app.screen.query("HelpPanel"))
        from textual.widgets._key_panel import BindingsTable
        tables = list(app.screen.query(BindingsTable))
        rendered = ""
        if tables:
            from rich.console import Console
            import io
            con = Console(width=200, file=io.StringIO(), record=True)
            con.print(tables[0].render_bindings_table())
            rendered = con.export_text()
        found = {k: bool(re.search(rf"(^|\s){re.escape(k)}\s+{re.escape(w)}", rendered))
                 for k, w in (("p", "Plan"), ("Q", "New proj"), ("y", "Notices"),
                              ("s", "Sort"), ("<", "Stage"), ("d", "Due"))}
        n = sum(1 for line in rendered.splitlines() if line.strip())
        print(f"{P.CONTEXT_NAME[ctx]:12} HelpPanel shown: {bool(panels)}  rows: {n}  listed: {found}")


async def main():
    for ctx in ("4", "3", "7"):
        await one(ctx)

asyncio.run(main())
