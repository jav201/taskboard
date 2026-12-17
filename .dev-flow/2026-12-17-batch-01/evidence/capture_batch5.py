"""Real-app captures for dev-flow, batch 2026-12-17-batch-01 (batch 5: tags across boards).

Proves "the UI changed" for the three-board fixture of tests/lens_fixture.py:
the project form's Tags field and in-use label (incT1), `K` moving a project up
in the kanban (incT2), the `#` tag picker (incT3), the kanban and gantt through
`# acme` with each board's mark and the tag chip in the head (incT4), a refusal
on another board's row and `↵` opening that row on its own board (incT3), `R`
presenting the lens view 3 with its key line (incT4), and `%` opening the
milestone classes (incT3/T4).

The REAL `TaskboardApp`, opened the way `taskboard` opens it, driven by real
keys through `run_test`, over the three-board fixture written in a temporary
HOME (never the operator's home; the clipboard is never read or written). Today
is frozen at 2026-12-17 for the calendar views. Saved with `export_screenshot`
(SVG, `@font-face` stripped, `xml:space="preserve"` so rsvg keeps the spaces)
plus rsvg-convert (PNG). Every scene asserts what its caption claims.

    python .dev-flow/2026-12-17-batch-01/evidence/capture_batch5.py
"""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date

HOME = tempfile.mkdtemp(prefix="tb-capture-")         # never the operator's home
os.environ["HOME"] = HOME
pathlib.Path.home = classmethod(lambda cls: pathlib.Path(HOME))  # type: ignore[assignment]

ROOT = pathlib.Path(__file__).resolve().parents[3]
if not (ROOT / "taskboard").is_dir():                  # run from a scratch copy
    ROOT = pathlib.Path(os.environ["TASKBOARD_ROOT"])
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
OUT = pathlib.Path(os.environ.get(
    "CAPTURE_OUT", pathlib.Path(__file__).resolve().parent / "captures"))
TODAY = date(2026, 12, 17)

EXAMPLES_DIR = ROOT / ".dev-flow" / "2026-12-17-batch-01"
T1_EX = json.loads((EXAMPLES_DIR / "incT1" / "examples" / "examples.json").read_text(encoding="utf-8"))
T2_EX = json.loads((EXAMPLES_DIR / "incT2" / "examples" / "examples.json").read_text(encoding="utf-8"))
T3_EX = json.loads((EXAMPLES_DIR / "incT3" / "examples" / "examples.json").read_text(encoding="utf-8"))
T4_EX = json.loads((EXAMPLES_DIR / "incT4" / "examples" / "examples.json").read_text(encoding="utf-8"))


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


from taskboard import app as app_module, modals, models, views  # noqa: E402
for _m in (app_module, models, views, modals):
    _m.date = _Today
from taskboard.__main__ import open_app  # noqa: E402
from textual.widgets import Input, Label, OptionList  # noqa: E402
import lens_fixture as fx  # noqa: E402

STORE = pathlib.Path(HOME) / ".taskboard"
PROBES = ["* every board", "# acme", "# globex", "# lanzamiento"]


def setup_home() -> None:
    shutil.rmtree(STORE, ignore_errors=True)
    fx.build_three(STORE, open_id="dev")
    for bid in ("dev", "com", "ops"):
        p = STORE / "boards" / bid / f"{bid}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data.setdefault("settings", {})["calendar"] = {
            "weekend": [5, 6], "countries": ["MX", "US"]}
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    (STORE / "marks.json").write_text(json.dumps(
        {"version": 1, "marks": [
            {"id": "payment", "name": "Payment", "shape": "▲", "colour": "amber"},
            {"id": "release", "name": "Release", "shape": "★", "colour": "cyan"},
        ]}, indent=2, ensure_ascii=False), encoding="utf-8")


async def press(pilot, *keys) -> None:
    for key in keys:
        await pilot.press(key)
        await pilot.pause()


async def settle(pilot, n: int = 3) -> None:
    for _ in range(n):
        await pilot.pause()


async def clear_notes(app, pilot) -> None:
    app.clear_notifications()
    await settle(pilot)


async def leave_home(pilot, app) -> None:
    await pilot.pause()
    if type(app.screen).__name__ == "BoardsHome":
        await press(pilot, "escape")


def plain(widget) -> str:
    content = getattr(widget, "content", None)
    p = getattr(content, "plain", None)
    if isinstance(p, str):
        return p.replace("\xa0", " ")
    rendered = getattr(widget, "renderable", None)
    p = getattr(rendered, "plain", None)
    if isinstance(p, str):
        return p.replace("\xa0", " ")
    return str(content if content is not None else "").replace("\xa0", " ")


def board_render(app):
    return app.query_one("#board").render()


def board_lines(app) -> list[str]:
    rendered = board_render(app)
    text = rendered.plain if hasattr(rendered, "plain") else plain(app.query_one("#board"))
    return [ln.rstrip() for ln in text.split("\n")]


def screen_rows(app) -> list[str]:
    strips = app.screen._compositor.render_strips(app.screen.size)
    return ["".join(seg.text for seg in strip) for strip in strips]


def screen_text(app) -> str:
    return "\n".join(screen_rows(app))


def notes_since(app, before: int):
    return [(str(n.message), n.title, n.markup)
            for n in list(app._notifications)[before:]]


def color_hex(color) -> str | None:
    if color is None:
        return None
    triplet = getattr(color, "triplet", None)
    if triplet is not None:
        return triplet.hex.lower()
    h = getattr(color, "hex", None)
    if isinstance(h, str):
        return h.lower()
    return None


def style_fg(style) -> str | None:
    c = getattr(style, "color", None)
    if c is None:
        c = getattr(style, "foreground", None)
    return color_hex(c)


def style_bg(style) -> str | None:
    c = getattr(style, "bgcolor", None)
    if c is None:
        c = getattr(style, "background", None)
    return color_hex(c)


def line_offsets(plain_text: str) -> list[int]:
    out, pos = [], 0
    for ln in plain_text.split("\n"):
        out.append(pos)
        pos += len(ln) + 1
    return out


def cursor_index(app, probes=PROBES) -> int:
    lines = screen_rows(app)
    entries = []
    for probe in probes:
        idx = next(i for i, line in enumerate(lines)
                   if probe in line and ("project" in line or "open" in line))
        line = lines[idx]
        j = line.find(probe)
        start = max(0, j - 2)
        entries.append((probe, line[start:start + 2] == "▶ "))
    marked = [i for i, (_p, cur) in enumerate(entries) if cur]
    assert len(marked) == 1, entries
    return marked[0]


async def pick_tag(pilot, app, tag: str | None, probes=PROBES) -> None:
    want = "* every board" if tag is None else f"# {tag}"
    await press(pilot, "number_sign")
    await settle(pilot)
    cur = cursor_index(app, probes)
    target = probes.index(want)
    if target > cur:
        for _ in range(target - cur):
            await press(pilot, "down")
    elif target < cur:
        for _ in range(cur - target):
            await press(pilot, "up")
    await press(pilot, "enter")
    await settle(pilot)


async def select(app, pilot, tid: str) -> None:
    app.selected_task_id = tid
    app.refresh_view()
    await settle(pilot)


# --------------------------------------------------------------------------- #
# scenes: each asserts what its caption claims
# --------------------------------------------------------------------------- #
async def scene_project_form_tags(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "P")
    assert type(app.screen).__name__ == "ProjectPicker", type(app.screen).__name__
    app.screen.query_one("#proj-list", OptionList).highlighted = 0
    await pilot.pause()
    await press(pilot, "e")
    assert type(app.screen).__name__ == "ProjectModal", type(app.screen).__name__
    label = plain(app.screen.query_one("#f-tags-label", Label))
    tags = app.screen.query_one("#f-tags", Input)
    assert label == T1_EX["in_use"]["label"], label
    assert tags.value == "acme", tags.value
    assert tags.placeholder == T1_EX["prefill"]["placeholder"], tags.placeholder
    box = app.screen.query_one("#modal-box")
    ids = [c.id for c in box.children]
    pos = ids.index("f-name")
    assert ids[pos + 1:pos + 3] == ["f-tags-label", "f-tags"], ids
    caption.append("project form: the Tags field under the name (prefilled `acme`) and the "
                   "in-use label counting every board (`acme 3 · globex 2 · lanzamiento 2`)")
    await clear_notes(app, pilot)


async def scene_kanban_k_move_up(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "4")
    assert [p.id for p in app.board.projects] == ["p-portal", "p-app", "p-ingest", "p-infra"]
    await select(app, pilot, "t-inicio")
    await clear_notes(app, pilot)
    before = len(app._notifications)
    await press(pilot, "K")
    assert [p.id for p in app.board.projects] == ["p-app", "p-portal", "p-ingest", "p-infra"]
    notes = notes_since(app, before)
    want = T2_EX["messages"]["outcome_up"]
    assert any(msg == want and title == "Order" and markup is False
               for msg, title, markup in notes), notes
    head = board_lines(app)
    assert any("App móvil" in ln for ln in head) and any("Portal Acme" in ln for ln in head)
    assert head.index(next(ln for ln in head if "▐ App móvil" in ln)) < \
        head.index(next(ln for ln in head if "▐ Portal Acme" in ln))
    caption.append("K moves the selected card's project up in the kanban and shows the "
                   "outcome toast (`App móvil moved up — … · u undo`); the file order changes")


async def scene_tag_picker(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "4")
    await press(pilot, "number_sign")
    assert type(app.screen).__name__ == "TagPicker", type(app.screen).__name__
    text = screen_text(app)
    assert T3_EX["picker"]["head"] in text, text[:500]
    assert T3_EX["picker"]["keys_line"] in text, text[-500:]
    rows = screen_rows(app)
    for row in T3_EX["picker"]["lines_open_dev"]:
        want = row["line"].rstrip()
        assert any(want.strip() in ln for ln in rows), (want, rows[:12])
    assert "▶ # acme" in text
    caption.append("the `#` tag picker: `Filter by tag · every board, one view`, every board "
                   "and each tag with its boards and counts, cursor on `# acme`")
    await clear_notes(app, pilot)


async def scene_lens_kanban_acme(app, pilot, size, caption: list[str]) -> None:
    w, _h = size
    await leave_home(pilot, app)
    await press(pilot, "4")
    await pick_tag(pilot, app, "acme")
    assert app.board.label == (T3_EX["lenses"]["acme"]["label"], "lens"), app.board.label
    lines = board_lines(app)
    head = lines[0]
    assert head.startswith(" # acme  3 boards · 3 projects  KANBAN · grouped"), head
    assert head.rstrip().endswith("11 tasks"), head
    if w == 196:
        assert head == T4_EX["head"]["acme"]["kanban_head_196"], head
    rgb = board_render(app)
    flat = rgb.plain
    starts = line_offsets(flat)
    lines_plain = flat.split("\n")
    prefixes = [
        ("Desarrollo", " Desarrollo  ▐ Portal Acme"),
        ("Comercial", " Comercial  ▐ Contrato Acme"),
        ("Operación", " Operación  ▐ Soporte Acme"),
    ]
    positions = []
    for board_name, prefix in prefixes:
        idx = next(i for i, ln in enumerate(lines_plain) if ln.startswith(prefix))
        positions.append(idx)
        off = starts[idx] + lines_plain[idx].index(board_name)
        bg = style_bg(rgb.get_style_at_offset(off))
        assert bg == T4_EX["board_colours"][board_name], (board_name, bg)
    assert positions == sorted(positions)
    head_off = flat.find("# acme")
    head_st = rgb.get_style_at_offset(head_off if head_off >= 0 else 1)
    assert style_bg(head_st) == T4_EX["tag_chip_colour"].split(" on ")[1], style_bg(head_st)
    caption.append("`# acme` in the kanban: the three tagged projects from Desarrollo, Comercial "
                   "and Operación, each band with its board chip in the board's colour, and the "
                   "`# acme` tag chip in the head")
    await clear_notes(app, pilot)


async def scene_lens_gantt_acme(app, pilot, size, caption: list[str]) -> None:
    w, _h = size
    await leave_home(pilot, app)
    await press(pilot, "3")
    await pick_tag(pilot, app, "acme")
    assert app.board.label == (T3_EX["lenses"]["acme"]["label"], "lens"), app.board.label
    lines = board_lines(app)
    head = lines[0]
    assert head.startswith(" # acme  3 boards · 3 projects  ◆ GANTT"), head
    assert "nothing past due" in head, head
    rgb = board_render(app)
    flat = rgb.plain
    starts = line_offsets(flat)
    plain_lines = flat.split("\n")
    labels = [ln[:30].rstrip() for ln in plain_lines if ln.startswith("▌")]
    expected_labels = T4_EX["gantt"]["196"]["labels"]
    assert labels == expected_labels, (labels, expected_labels)
    marker_hex = []
    for i, ln in enumerate(plain_lines):
        if ln.startswith("▌"):
            marker_hex.append(style_fg(rgb.get_style_at_offset(starts[i])))
    assert marker_hex == T4_EX["gantt"]["196"]["marker_hex"], marker_hex
    head_off = flat.find("# acme")
    assert style_bg(rgb.get_style_at_offset(head_off if head_off >= 0 else 1)) == \
        T4_EX["tag_chip_colour"].split(" on ")[1]
    caption.append("`# acme` in the gantt: Portal Acme, Contrato Acme and Soporte Acme from three "
                   "boards, each label marked `▌` in its board's colour, and the `# acme` chip "
                   "in the head")
    await clear_notes(app, pilot)


async def scene_lens_refusal_foreign_row(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "4")
    await pick_tag(pilot, app, "acme")
    await select(app, pilot, "ops:t-mesa")
    await clear_notes(app, pilot)
    paths = {bid: STORE / "boards" / bid / f"{bid}.json" for bid in ("dev", "com", "ops")}
    before_files = {bid: p.read_bytes() for bid, p in paths.items()}
    before = len(app._notifications)
    await press(pilot, "]")
    notes = notes_since(app, before)
    want = T3_EX["refusal"]["text"]
    assert any(msg == want and markup is False for msg, _title, markup in notes), notes
    assert type(app.screen).__name__ not in ("TaskModal", "ConfirmModal")
    assert {bid: p.read_bytes() for bid, p in paths.items()} == before_files
    caption.append("another board's row: `]` on `ops:t-mesa` is refused with "
                   f"`{want}`; nothing changes")


async def scene_lens_enter_opens_row(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "4")
    await pick_tag(pilot, app, "acme")
    await select(app, pilot, "ops:t-mesa")
    await press(pilot, "enter")
    from taskboard.lens import LensBoard
    assert not isinstance(app.board, LensBoard)
    assert app.board_id == T3_EX["jump"]["board_id"] == "ops", app.board_id
    assert app.selected_task_id == T3_EX["jump"]["task_id"] == "t-mesa", app.selected_task_id
    assert getattr(app, "lens_tag", None) is None
    lines = board_lines(app)
    assert any("Operación" in ln for ln in lines[:3]), lines[:4]
    caption.append("`↵` on another board's row leaves the lens and opens `Mesa de ayuda Acme` "
                   "on its own board, Operación")
    await clear_notes(app, pilot)


async def scene_lens_present_view3(app, pilot, size, caption: list[str]) -> None:
    w, _h = size
    await leave_home(pilot, app)
    await press(pilot, "4")
    await pick_tag(pilot, app, "acme")
    await select(app, pilot, "t-sso")
    await press(pilot, "R")
    assert type(app.screen).__name__ == "PresentScreen", type(app.screen).__name__
    await press(pilot, "3")
    scr = next(s for s in reversed(app.screen_stack)
               if type(s).__name__ == "PresentScreen")
    assert views.PRESENT_SCREEN_VIEWS[scr._view] == "all", scr._view
    hint = plain(app.screen.query_one("#present-hint")).rstrip()
    assert hint.startswith(" # acme  3 boards · 3 projects 1 gantt"), hint
    for needle in ("2 split", "3 all", "⇥ next", "↑↓ move", "←→ rail/timeline", "␣ hide",
                   "⇧↑↓/K J reorder", "enter fold", "a show all", "x export",
                   "esc leave", "? keys"):
        assert needle in hint, (needle, hint)
    pa = scr._render_all()
    exp = T4_EX["present_labels"][str(w)]
    tplain = pa.timeline.plain
    lines = tplain.split("\n")
    assert lines[0].rstrip() == exp["header"], (lines[0].rstrip(), exp["header"])
    lw = exp["label_w"]
    labels = [ln[:lw].rstrip() for ln in lines if "■ " in ln[:lw]]
    assert labels == exp["labels"], (labels, exp["labels"])
    caption.append("`R` presents the lens: view 3 (`all`) with the three lens projects and the "
                   "key line `1 gantt · 2 split · 3 all · … · x export · esc leave · ? keys`")
    await clear_notes(app, pilot)


async def scene_percent_milestone_classes(app, pilot, size, caption: list[str]) -> None:
    await leave_home(pilot, app)
    await press(pilot, "percent_sign")
    assert type(app.screen).__name__ == "MarksManager", type(app.screen).__name__
    text = screen_text(app)
    head = T4_EX["marks_head"]["196"]
    assert head in text, text[:500]
    assert "Payment" in text and "Release" in text, text[:800]
    caption.append("`%` opens the milestone classes: `% Milestone classes  · every board · "
                   "marks.json` with the Payment and Release classes")
    await clear_notes(app, pilot)


SCENES = [
    ("project-form-tags", scene_project_form_tags),
    ("kanban-K-move-up", scene_kanban_k_move_up),
    ("tag-picker-hash", scene_tag_picker),
    ("lens-kanban-acme", scene_lens_kanban_acme),
    ("lens-gantt-acme", scene_lens_gantt_acme),
    ("lens-refusal-foreign-row", scene_lens_refusal_foreign_row),
    ("lens-enter-opens-row", scene_lens_enter_opens_row),
    ("lens-present-view3", scene_lens_present_view3),
    ("percent-milestone-classes", scene_percent_milestone_classes),
]


async def shoot(name: str, size: tuple[int, int], scene) -> str:
    setup_home()
    app = open_app(None)
    caption: list[str] = []
    async with app.run_test(size=size, notifications=True) as pilot:
        await scene(app, pilot, size, caption)
        await settle(pilot)
        svg = app.export_screenshot(title=f"batch-05 · {name}")
    assert caption, f"{name}: scene asserted nothing"
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "",
                 svg).replace('<svg ', '<svg xml:space="preserve" ', 1)
    stem = OUT / f"{name}-{size[0]}x{size[1]}"
    stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(min(2400, size[0] * 10)), "-o",
                    str(stem.with_suffix(".png")), str(stem.with_suffix(".svg"))],
                   check=True)
    print("captured", stem.with_suffix(".png"))
    print("  caption:", caption[0])
    return caption[0]


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for size in ((196, 62), (194, 29)):
        for name, scene in SCENES:
            await shoot(name, size, scene)


if __name__ == "__main__":
    asyncio.run(main())
