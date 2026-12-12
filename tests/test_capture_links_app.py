"""incD1 — the five black-box acceptance tests (batch 2026-12-11-batch-02 ·
US-5501 · AT-5501..AT-5505).

Real keys on `TaskboardApp` over a board file in `tmp_path`: the pad is filled
as a paste would fill it (`pad.text = …`, one edit), and each AT fakes only what
is outside the program — the platform (`sys.platform`), the environment
(`WAYLAND_DISPLAY`), the process (`subprocess.run`) or Pillow's answer
(`PIL.ImageGrab.grabclipboard`). No app function is replaced, no test reads or
writes the operator's real clipboard, and `tests/conftest.py` plus the `home`
fixture keep the operator's home folder out of reach.

Every expected URL list, notes text, rail row, notice and character count is
read from `incD1/examples/examples.json`; none is retyped and none is
hand-counted. TODAY is frozen at 2026-12-11 through the `models.date` seam, as
`tests/test_holidays_app.py` does.

On the base tree AT-5501, AT-5502 and AT-5503 run RED (the rail has no `↗`, the
filing writes no `urls` and keeps every URL-only line, and the copy never
reaches `xsel` after a missing `xclip`); AT-5504 and AT-5505 base-PASS, pinning
the shipped image refusals and the shipped paste refusal/cleaning.
"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

import pytest

import capture_fixture as fx
from capture_fixture import home  # noqa: F401

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD1"
                  / "examples" / "examples.json")
EX = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EX["today"])


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _env(monkeypatch, platform: str, wayland):
    monkeypatch.setattr(sys, "platform", platform)
    if wayland is None:
        monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    else:
        monkeypatch.setenv("WAYLAND_DISPLAY", wayland)


class Clip:
    """The process seam: records each argv and its stdin, answers per tool."""

    def __init__(self, answers: dict | None = None, missing=()):
        self.answers = answers or {}
        self.missing = set(missing)
        self.calls: list[dict] = []

    def __call__(self, argv, *a, **kw):
        self.calls.append({"argv": list(argv), "input": kw.get("input")})
        tool = argv[0]
        if tool in self.missing:
            raise FileNotFoundError(tool)
        rc, out = self.answers.get(tool, (1, ""))
        data = out.encode("utf-8") if isinstance(out, str) else out
        return subprocess.CompletedProcess(argv, rc, data, b"")

    @property
    def argvs(self) -> list[list[str]]:
        return [c["argv"] for c in self.calls]


@asynccontextmanager
async def opened(home):
    """Fixture F under `home`, the app as `taskboard` starts it, `n`."""
    p = fx.build_f(home)
    app = fx.open_f_app()
    async with app.run_test(size=fx.W118) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        yield app, pilot, p


def pad_text(app) -> str:
    return fx.pad_of(app).text


def rail_row(app, index: int = 0) -> str:
    """The rail's painted row with its cursor mark (`▌`) read as the space an
    off-cursor row wears, so it compares with the examples' off-cursor rows."""
    row = fx.rail_lines(app)[index].rstrip()
    return " " + row[1:] if row.startswith("▌") else row


def _task(p: dict, title: str):
    """The saved task record with `title` and the file it lives in."""
    for path in (p["A"], p["C"]):
        for rec in fx.tasks_of(path):
            if rec["title"] == title:
                return path, rec
    return None, None


# --------------------------------------------------------------------------- #
# AT-5501 — paste a URL and watch the rail
# --------------------------------------------------------------------------- #
async def test_AT_5501_paste_a_url_and_the_rail_counts_it(home, monkeypatch):
    """AT-5501/1: `linux` in a Wayland session, `wl-paste --no-newline`
    answering the status URL → typing the title, `enter`, `ctrl+v` puts the URL
    on the second line and no other tool ran; the rail's first row is
    `one_url_rail`; a second URL line gives `at1_rail` and the pad is
    `at1_note`. Covers HLR-5501/LLR-5501.3, HLR-5504/LLR-5504.1,
    HLR-5505/LLR-5505.1."""
    _env(monkeypatch, "linux", "wayland-0")
    clip = Clip({"wl-paste": (0, EX["at1_urls"][0])})
    monkeypatch.setattr(subprocess, "run", clip)

    async with opened(home) as (app, pilot, p):
        await fx.type_text(pilot, EX["s1_title"])
        await fx.press(pilot, "enter")
        await fx.press(pilot, "ctrl+v")
        await pilot.pause(0.2)
        assert pad_text(app) == EX["at1_note"].rsplit("\n", 1)[0]
        assert clip.argvs == [EX["readers_wayland"][0]]
        assert rail_row(app) == EX["one_url_rail"], fx.rail_lines(app)

        await fx.type_text(pilot, "\n" + EX["at1_urls"][1])
        await pilot.pause(0.2)
        assert pad_text(app) == EX["at1_note"]
        assert rail_row(app) == EX["at1_rail"], fx.rail_lines(app)


# --------------------------------------------------------------------------- #
# AT-5502 — filing the note writes its links and its notes
# --------------------------------------------------------------------------- #
async def test_AT_5502_filing_writes_the_links_and_the_notes(home):
    """AT-5502/1: the pad set to `s1_note`, `alt+n` + project `Portal` →
    the saved task has `urls` `s1_urls`, `notes` `s1_notes`, title `s1_title`;
    repeated with `s2_note` in a second project → `s2_urls`, `s2_notes`;
    `alt+u` → the second task is gone from the file and the note is back in the
    pad. Covers HLR-5506/LLR-5506.1, HLR-5507/LLR-5507.1/.2,
    HLR-5504/LLR-5504.1–.3."""
    async with opened(home) as (app, pilot, p):
        await fx.set_pad(pilot, app, EX["s1_note"])
        await fx.press(pilot, "alt+n")
        await fx.type_text(pilot, "Portal")
        await fx.press(pilot, "enter")
        await pilot.pause(0.3)
        path, rec = _task(p, EX["s1_title"])
        assert rec is not None, fx.messages(app)
        assert rec["urls"] == EX["s1_urls"]
        assert rec["notes"] == EX["s1_notes"]
        assert pad_text(app) == ""

        await fx.set_pad(pilot, app, EX["s2_note"])
        await fx.press(pilot, "alt+n")
        await fx.type_text(pilot, "Vendor")
        await fx.press(pilot, "enter")
        await pilot.pause(0.3)
        path2, rec2 = _task(p, EX["s2_title"])
        assert rec2 is not None, fx.messages(app)
        assert rec2["urls"] == EX["s2_urls"]
        assert rec2["notes"] == EX["s2_notes"]
        gone = rec2["id"]

        await fx.press(pilot, "alt+u")
        await pilot.pause(0.3)
        assert gone not in fx.task_ids(path2), fx.messages(app)
        assert pad_text(app).endswith(EX["s2_note"])


# --------------------------------------------------------------------------- #
# AT-5503 — copy through the Wayland writer and its fall-through
# --------------------------------------------------------------------------- #
async def test_AT_5503_copy_through_wayland_and_its_fall_through(home, monkeypatch):
    """AT-5503/1: `linux` in a Wayland session, `wl-copy` answering 0 → it
    received exactly the selection and the notice is `copy_notice`; outside
    Wayland with `wl-copy`/`xclip` missing → `xsel` receives the selection and
    the same notice (the base's defect: it did not). Covers
    HLR-5502/LLR-5502.3/.4/.5."""
    from textual.widgets.text_area import Selection
    selection = "copy me out"
    count = int(EX["copy_notice"].split()[1])
    assert len(selection) == count
    data = selection.encode("utf-8")
    _env(monkeypatch, "linux", "wayland-0")
    clip = Clip({"wl-copy": (0, ""), "xclip": (0, ""), "xsel": (0, "")})
    monkeypatch.setattr(subprocess, "run", clip)

    async with opened(home) as (app, pilot, p):
        await fx.type_text(pilot, selection)
        pad = fx.pad_of(app)
        pad.selection = Selection((0, 0), (0, len(selection)))
        await pilot.pause()
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.2)
        assert clip.argvs == [EX["writers_wayland"][0]], clip.argvs
        assert clip.calls[0]["input"] == data
        assert fx.notified(app, EX["copy_notice"]), fx.messages(app)

        _env(monkeypatch, "linux", None)
        clip.answers, clip.missing, clip.calls = {"xsel": (0, "")}, {"wl-copy", "xclip"}, []
        pad.selection = Selection((0, 0), (0, len(selection)))
        await pilot.pause()
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.2)
        assert clip.argvs == EX["writers_x11"], clip.argvs
        assert clip.calls[-1]["input"] == data
        assert len(fx.notified(app, EX["copy_notice"])) == 2, fx.messages(app)


# --------------------------------------------------------------------------- #
# AT-5504 — the image paste on each answer
# --------------------------------------------------------------------------- #
async def test_AT_5504_the_image_paste_on_each_answer(home, monkeypatch):
    """AT-5504/1: Pillow answering an image → `alt+i` adds `image_line` as the
    note's last line and the file exists in the pad's image folder; answering
    `None`, then raising → `image_notice` both times and the pad unchanged.
    Covers HLR-5503/LLR-5503.1/.2/.4."""
    from PIL import Image, ImageGrab
    note = "Image note"
    name = EX["image_line"].removeprefix("img: ")
    monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: Image.new("RGB", (2, 2)))
    async with opened(home) as (app, pilot, p):
        await fx.type_text(pilot, note)
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.3)
        with_image = note + "\n" + EX["image_line"]
        assert pad_text(app) == with_image, fx.messages(app)
        assert (p["images"] / name).exists()

        monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: None)
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.2)
        assert pad_text(app) == with_image
        assert len(fx.notified(app, EX["image_notice"])) == 1, fx.messages(app)

        def refuse():
            raise RuntimeError("no clipboard")

        monkeypatch.setattr(ImageGrab, "grabclipboard", refuse)
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.2)
        assert pad_text(app) == with_image
        assert len(fx.notified(app, EX["image_notice"])) == 2, fx.messages(app)


# --------------------------------------------------------------------------- #
# AT-5505 — the paste's refusal and its cleaning
# --------------------------------------------------------------------------- #
async def test_AT_5505_the_paste_refusal_and_its_cleaning(home, monkeypatch):
    """AT-5505/1: every reader exiting 1 → `ctrl+v` shows `paste_refusal` and
    the pad is unchanged; the clipboard holding `\\x1b` + `paste_cap_chars`+1
    characters → `ctrl+v` inserts exactly `paste_cap_chars` characters and no
    ESC. Covers HLR-5501/LLR-5501.6/.7."""
    cap = EX["paste_cap_chars"]
    payload = "\x1b" + "a" * (cap + 1)
    _env(monkeypatch, "linux", "wayland-0")
    clip = Clip({})
    monkeypatch.setattr(subprocess, "run", clip)
    async with opened(home) as (app, pilot, p):
        await fx.press(pilot, "ctrl+v")
        await pilot.pause(0.2)
        assert pad_text(app) == ""
        assert fx.notified(app, EX["paste_refusal"]), fx.messages(app)

        clip.answers = {tool: (0, payload) for tool in
                        ("wl-paste", "pbpaste", "xclip", "xsel")}
        await fx.press(pilot, "ctrl+v")
        await pilot.pause(1.0)
        assert len(pad_text(app)) == cap
        assert "\x1b" not in pad_text(app)
