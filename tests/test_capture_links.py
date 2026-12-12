"""incD1 — images and URLs in the capture pad, layer 0 and through the keys
(batch 2026-12-11-batch-02 · US-5501 · HLR-5501..5507 · LLR-5501.1–5507.4 ·
TC-5701..TC-5732).

The tester's case file: the platform's clipboard readers and writers (Windows
first, R-E1-2), the image answer, the URL rule and its rail count, and the
filing's links and notes. Every expected URL list, count, notice, rail row and
notes text is read from `incD1/examples/examples.json`; nothing is retyped and
no position, length or width is hand-counted. TODAY is the requirements' frozen
Friday 2026-12-11 (`examples.json`'s `today`), frozen through the `models.date`
seam (views/app too, as `tests/test_holidays_app.py` does).

Layer split: `models.grab_clipboard_text`, `models.stash_clipboard_text`,
`inbox.note_urls`, `inbox.url_spans`, `inbox.note_task`, `inbox.dump_note`,
`inbox.entry_for`, `inbox.undo_dump`, `inbox.attach_images` and `app.rail_rows`
are layer 0; `ctrl+v`, `ctrl+c`, `alt+i` and `alt+d` are driven through
Textual's pilot over fixture F. Every private seam is reached LAZILY inside the
test body (`importlib.import_module` + `getattr` through `capture_fixture`), so
this file collects on the base tree and each test fails RED on its own there.

Windows first: the platform is faked (`sys.platform`), as are the environment
(`WAYLAND_DISPLAY`), the process (`subprocess.run`) and the Win32 seam
(`models._win_clipboard_text` / `_win_clipboard_set`). No test reads or writes
the operator's real clipboard; the Win32 arms are layer 0 only — no
`app.run_test` runs with `sys.platform` faked to `win32`.
"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path

import pytest

import capture_fixture as fx
from capture_fixture import home  # noqa: F401
from taskboard import app as app_module, models
from taskboard.models import Board

_REPO = Path(__file__).resolve().parents[1]
_EXAMPLES_PATH = (_REPO / ".dev-flow" / "2026-12-11-batch-02" / "incD1"
                  / "examples" / "examples.json")
EX = json.loads(_EXAMPLES_PATH.read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EX["today"])            # 2026-12-11, frozen below


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


@pytest.fixture(autouse=True)
def frozen(monkeypatch):
    """Freeze today for the board's stamps, as every incD1 expected value was
    computed at 2026-12-11."""
    for name in ("taskboard.models", "taskboard.views", "taskboard.app"):
        monkeypatch.setattr(importlib.import_module(name), "date", _Today)


# --------------------------------------------------------------------------- #
# helpers — lazy seams, never a value retyped
# --------------------------------------------------------------------------- #
def note_urls(text: str) -> list[str]:
    return fx.need("inbox", "note_urls")(text)


def _seam(module_name: str, name: str):
    """A new seam, or SKIP: when the behaviour does not exist on the tree an
    import/failure proves nothing (the ruling's RED rule)."""
    mod = importlib.import_module(f"taskboard.{module_name}")
    fn = getattr(mod, name, None)
    if fn is None:
        pytest.skip(f"taskboard.{module_name}.{name} does not exist on this tree "
                    "(an import error proves nothing)")
    return fn


def note_task(text: str):
    return fx.need("inbox", "note_task")(text)


def rail_note(title: str, images: int = 0, links: int = 0):
    cls = fx.app_class("RailNote")
    if "links" not in getattr(cls, "_fields", ()):
        pytest.fail("app.RailNote has no `links` field (not built yet)")
    return cls(title=title, images=images, options=None, chosen=None, hits=[],
               links=links)


def rail_lines(notes, cur, width: int = 48, wide: bool = True) -> list[str]:
    rows = app_module.rail_rows(notes, cur, width, wide, 0)
    out = [x.rstrip() for x in rows.plain.split("\n")]
    while out and not out[-1]:          # the shipped rail ends a note with a blank separator
        out.pop()
    return out


def pad_text(app) -> str:
    return fx.pad_of(app).text


def _boom(*a, **kw):
    raise AssertionError("the clipboard process seam was called")


def _env(monkeypatch, platform: str, wayland):
    monkeypatch.setattr(sys, "platform", platform)
    if wayland is None:
        monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    else:
        monkeypatch.setenv("WAYLAND_DISPLAY", wayland)


def _process(monkeypatch, answers: dict, missing=()):
    """Fake `subprocess.run`; `answers` maps a tool to (returncode, stdout) or
    to an exception to raise; `missing` names tools that raise OSError.
    Returns the log of every argv that ran."""
    calls: list[dict] = []

    def fake(argv, *a, **kw):
        calls.append({"argv": list(argv), "input": kw.get("input")})
        tool = argv[0]
        if tool in missing:
            raise FileNotFoundError(tool)
        ans = answers.get(tool, (1, ""))
        if isinstance(ans, BaseException):
            raise ans
        rc, out = ans
        data = out.encode("utf-8") if isinstance(out, str) else out
        return subprocess.CompletedProcess(argv, rc, data, b"")

    monkeypatch.setattr(subprocess, "run", fake)
    return calls


def _grab(monkeypatch, platform: str, wayland, answers: dict, missing=()):
    _env(monkeypatch, platform, wayland)
    calls = _process(monkeypatch, answers, missing)
    return models.grab_clipboard_text(), [c["argv"] for c in calls]


def _stash(monkeypatch, platform: str, wayland, answers: dict, missing=(), text=None):
    _env(monkeypatch, platform, wayland)
    calls = _process(monkeypatch, answers, missing)
    return models.stash_clipboard_text(text), calls


def _selection() -> str:
    """A selection exactly as long as the copy notice's own count."""
    n = int(EX["copy_notice"].split()[1])
    return "copy me out"[:n] if n <= len("copy me out") else "x" * n


@asynccontextmanager
async def open_pad(home, pad: str | None = None, cursor=None):
    """Fixture F under `home`, the app as `taskboard` starts it, `n`; the pad
    set to `pad` (one edit, as a paste fills it) with the cursor at `cursor`."""
    p = fx.build_f(home)
    app = fx.open_f_app()
    async with app.run_test(size=fx.W118) as pilot:
        await fx.leave_home(pilot)
        await fx.open_capture(pilot, app)
        if pad is not None:
            await fx.set_pad(pilot, app, pad, cursor=cursor)
        yield app, pilot, p


def s_boards(tmp_path, monkeypatch):
    """Fixture S (graph-proto-S head) with task ids t0000001, t0000002, …"""
    p = fx.build_s(tmp_path)
    ids = fx.seq_ids(monkeypatch)
    return p, ids


def _target(p: dict, which: str = "C", live=None):
    DumpTarget = fx.need("inbox", "DumpTarget")
    return (DumpTarget(p["C"], "Course", None) if which == "C"
            else DumpTarget(p["A"], "Client A", live))


def _dump(tgt, note: str, folder, project_id=None, new_name=None, project_name=""):
    return fx.need("inbox", "dump_note")(tgt, project_id, new_name, note, folder,
                                         project_name)


def png(path: Path, data: bytes = b"\x89PNG\r\n\x1a\nsynthetic") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


# --------------------------------------------------------------------------- #
# HLR-5501 — ctrl+v reads the OS clipboard through the first working reader
#   Windows first
# --------------------------------------------------------------------------- #
def test_TC_5701_windows_paste_reads_win32_with_no_process(monkeypatch):
    """TC-5701 (LLR-5501.1/1,/2): `win32`, the Win32 read seam answering
    `pasted from the os` → the pad's text, and `subprocess.run` never called
    (2/2). NC: send Windows through the tool list."""
    _env(monkeypatch, "win32", None)
    reads = []
    monkeypatch.setattr(models, "_win_clipboard_text",
                        lambda: (reads.append(1), "pasted from the os")[1])
    monkeypatch.setattr(subprocess, "run", _boom)
    assert models.grab_clipboard_text() == "pasted from the os"
    assert reads == [1]


def test_TC_5702_macos_paste_runs_pbpaste(monkeypatch):
    """TC-5702 (LLR-5501.2/1): `darwin` + `pbpaste` answering `clip from
    pbpaste` → the text and the only argv is `readers_macos` (1/1). NC: run
    `xclip` on macOS."""
    text, argvs = _grab(monkeypatch, "darwin", None,
                        {"pbpaste": (0, "clip from pbpaste")})
    assert text == "clip from pbpaste"
    assert argvs == [EX["readers_macos"][0]]


def test_TC_5703_wayland_paste_tries_wl_paste_first(monkeypatch):
    """TC-5703 (LLR-5501.3/1../4): in a Wayland session the argvs follow
    `readers_wayland` — `wl-paste --no-newline` first; a missing `wl-paste`
    falls to xclip; an xclip exit 1 falls to xsel; a `wl-paste` that exits 0
    with empty output does NOT win and xclip's text is taken (R-E1-24); 4/4.
    NC: the base's order, or taking the empty success."""
    wls, xclip, xsel = EX["readers_wayland"]

    text, argvs = _grab(monkeypatch, "linux", "wayland-0",
                        {"wl-paste": (0, "wayland text")})
    assert text == "wayland text" and argvs == [wls]

    text, argvs = _grab(monkeypatch, "linux", "wayland-0",
                        {"xclip": (0, "x11 text")}, missing=("wl-paste",))
    assert text == "x11 text" and argvs == [wls, xclip]

    text, argvs = _grab(monkeypatch, "linux", "wayland-0",
                        {"wl-paste": (1, ""), "xclip": (1, ""),
                         "xsel": (0, "xsel text")})
    assert text == "xsel text" and argvs == [wls, xclip, xsel]

    text, argvs = _grab(monkeypatch, "linux", "wayland-0",
                        {"wl-paste": (0, ""), "xclip": (0, "x11 text")})
    assert text == "x11 text" and argvs == [wls, xclip]


def test_TC_5704_x11_paste_runs_xclip_then_xsel(monkeypatch):
    """TC-5704 (LLR-5501.4/1../3): outside Wayland the argvs are
    `readers_x11` — no `wl-paste`, no `pbpaste` — and xclip's text is taken;
    `WAYLAND_DISPLAY` set to the empty string is outside a Wayland session too
    (truthiness, not presence); 3/3. NC: try `wl-paste` whatever the session."""
    xclip, xsel = EX["readers_x11"]
    for wayland in (None, ""):
        text, argvs = _grab(monkeypatch, "linux", wayland,
                            {"xclip": (0, "x11 text")}, missing=("pbpaste",))
        assert text == "x11 text" and argvs == [xclip]
        assert "wl-paste" not in [a[0] for a in argvs]
        assert "pbpaste" not in [a[0] for a in argvs]
    assert xsel in EX["readers_x11"]


def test_TC_5705_a_missing_or_slow_reader_falls_through(monkeypatch):
    """TC-5705 (LLR-5501.5/1,/2): every reader missing → None and no
    exception; xclip timing out → xsel's text is taken; 2/2. NC: let the first
    reader's OSError escape."""
    text, _ = _grab(monkeypatch, "linux", "wayland-0", {},
                    missing=("wl-paste", "pbpaste", "xclip", "xsel"))
    assert text is None

    timeout = subprocess.TimeoutExpired(["xclip"], 2)
    text, argvs = _grab(monkeypatch, "linux", None,
                        {"xclip": timeout, "xsel": (0, "xsel text")},
                        missing=("pbpaste",))
    assert text == "xsel text"
    assert argvs[-1] == EX["readers_x11"][1]


async def test_TC_5706_no_reader_is_the_no_text_refusal(home, monkeypatch):
    """TC-5706 (LLR-5501.6/1,/2): every reader missing, then every reader
    exiting 0 with empty output → the notice is exactly `paste_refusal` both
    times and the pad is unchanged (2/2). NC: say nothing."""
    async with open_pad(home) as (app, pilot, p):
        _env(monkeypatch, "linux", "wayland-0")
        _process(monkeypatch, {},
                 missing=("wl-paste", "pbpaste", "xclip", "xsel"))
        await fx.press(pilot, "ctrl+v")
        await pilot.pause(0.1)
        assert pad_text(app) == ""
        assert len(fx.notified(app, EX["paste_refusal"])) == 1

        _env(monkeypatch, "linux", "wayland-0")
        _process(monkeypatch, {t: (0, "") for t in
                               ("wl-paste", "pbpaste", "xclip", "xsel")})
        await fx.press(pilot, "ctrl+v")
        await pilot.pause(0.1)
        assert pad_text(app) == ""
        assert len(fx.notified(app, EX["paste_refusal"])) == 2


def test_TC_5707_paste_is_control_stripped_and_capped(monkeypatch):
    """TC-5707 (LLR-5501.7/1,/2): a text holding `\\x1b` and `\\x7f` inserts
    with neither; a `paste_cap_chars`+1 text inserts exactly `paste_cap_chars`
    characters; 2/2. NC: insert the raw clipboard text."""
    cap = EX["paste_cap_chars"]
    tools = ("wl-paste", "pbpaste", "xclip", "xsel")

    text, _ = _grab(monkeypatch, "linux", "wayland-0",
                    {t: (0, "a\x1bb\x7fc") for t in tools})
    assert text == "abc"

    text, _ = _grab(monkeypatch, "linux", "wayland-0",
                    {t: (0, "\x1b" + "a" * (cap + 1)) for t in tools})
    assert text is not None
    assert len(text) == cap
    assert "\x1b" not in text


async def test_TC_5708_a_bracketed_paste_lands_in_the_pad(home, monkeypatch):
    """TC-5708 (LLR-5501.8/1): a `Paste` event carrying `a\\nb` → the pad holds
    it at the cursor and no clipboard read happens (1/1). NC: route the
    terminal's paste through the clipboard reader."""
    reads = []

    def read():
        reads.append(1)
        return "clipboard text"

    monkeypatch.setattr(models, "grab_clipboard_text", read)
    monkeypatch.setattr(app_module, "grab_clipboard_text", read)
    from textual import events
    async with open_pad(home) as (app, pilot, p):
        app.post_message(events.Paste("a\nb"))      # as the terminal's parser does
        await pilot.pause(0.2)
        assert pad_text(app) == "a\nb"
        assert reads == []


# --------------------------------------------------------------------------- #
# HLR-5502 — ctrl+c writes the OS clipboard through the first working writer
# --------------------------------------------------------------------------- #
async def test_TC_5709_windows_copy_writes_win32_with_no_process(home, monkeypatch):
    """TC-5709 (LLR-5502.1/1../3): `win32`, the Win32 write seam receiving the
    selection → written, no process; and the key reports `copy_notice`; 3/3.
    NC: run `xclip` on Windows."""
    selection = _selection()
    _env(monkeypatch, "win32", None)
    wrote = []
    monkeypatch.setattr(models, "_win_clipboard_set",
                        lambda t: (wrote.append(t), True)[1])
    monkeypatch.setattr(subprocess, "run", _boom)
    assert models.stash_clipboard_text(selection) is True
    assert wrote == [selection]

    monkeypatch.setattr(sys, "platform", "linux")   # no app runs as win32
    monkeypatch.setattr(app_module, "stash_clipboard_text", lambda t: True)
    async with open_pad(home, pad=selection) as (app, pilot, p):
        from textual.widgets.text_area import Selection
        pad = fx.pad_of(app)
        pad.selection = Selection((0, 0), (0, len(selection)))
        await pilot.pause()
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.1)
        assert fx.notified(app, EX["copy_notice"]), fx.messages(app)


async def test_TC_5710_macos_copy_runs_pbcopy_only(home, monkeypatch):
    """TC-5710 (LLR-5502.2/1,/2): `darwin` with `pbcopy` exiting 0 → written
    and only `writers_macos` ran; `pbcopy` exiting 1 → not written and no
    second process; the key reports `copy_notice`, then `copy_refusal`; 2/2.
    NC: fall through to `xsel` on macOS."""
    selection = _selection()
    ok, calls = _stash(monkeypatch, "darwin", None, {"pbcopy": (0, "")},
                       text=selection)
    assert ok is True
    assert [c["argv"] for c in calls] == [EX["writers_macos"][0]]

    bad, calls = _stash(monkeypatch, "darwin", None, {"pbcopy": (1, "")},
                        text=selection)
    assert bad is False
    assert [c["argv"] for c in calls] == [EX["writers_macos"][0]]

    monkeypatch.setattr(sys, "platform", "linux")
    async with open_pad(home, pad=selection) as (app, pilot, p):
        from textual.widgets.text_area import Selection
        pad = fx.pad_of(app)
        pad.selection = Selection((0, 0), (0, len(selection)))
        await pilot.pause()
        monkeypatch.setattr(app_module, "stash_clipboard_text", lambda t: True)
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.1)
        assert fx.notified(app, EX["copy_notice"]), fx.messages(app)
        monkeypatch.setattr(app_module, "stash_clipboard_text", lambda t: False)
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.1)
        assert fx.notified(app, EX["copy_refusal"]), fx.messages(app)


def test_TC_5711_wayland_copy_tries_wl_copy_first(monkeypatch):
    """TC-5711 (LLR-5502.3/1../3): in a Wayland session `wl-copy` exits 0 →
    only `writers_wayland`'s first argv ran; a missing `wl-copy` gives the
    bytes to xclip; an xclip exit 1 gives them to xsel; 3/3. NC: the base's
    `pbcopy`/`xclip` list."""
    wl, xclip, xsel = EX["writers_wayland"]
    selection = _selection()
    data = selection.encode("utf-8")

    ok, calls = _stash(monkeypatch, "linux", "wayland-0",
                       {"wl-copy": (0, "")}, text=selection)
    assert ok is True
    assert [c["argv"] for c in calls] == [wl]

    ok, calls = _stash(monkeypatch, "linux", "wayland-0",
                       {"xclip": (0, "")}, missing=("wl-copy",), text=selection)
    assert ok is True
    assert [c["argv"] for c in calls] == [wl, xclip]
    assert calls[-1]["input"] == data

    ok, calls = _stash(monkeypatch, "linux", "wayland-0",
                       {"wl-copy": (1, ""), "xclip": (1, ""), "xsel": (0, "")},
                       text=selection)
    assert ok is True
    assert [c["argv"] for c in calls] == [wl, xclip, xsel]
    assert calls[-1]["input"] == data


def test_TC_5712_a_missing_writer_falls_through(monkeypatch):
    """TC-5712 (LLR-5502.4/1,/2): outside Wayland with `xclip` missing →
    `xsel` receives the selection and the copy reports success; both missing →
    failure, no exception; 2/2. NC: the base's one `try` around xclip."""
    xclip, xsel = EX["writers_x11"]
    selection = _selection()

    ok, calls = _stash(monkeypatch, "linux", None, {"xsel": (0, "")},
                       missing=("xclip",), text=selection)
    assert ok is True
    assert [c["argv"] for c in calls] == [xclip, xsel]
    assert calls[-1]["input"] == selection.encode("utf-8")

    bad, _ = _stash(monkeypatch, "linux", None, {},
                    missing=("xclip", "xsel"), text=selection)
    assert bad is False


async def test_TC_5713_no_writer_is_the_could_not_write_notice(home, monkeypatch):
    """TC-5713 (LLR-5502.5/1): every writer fails → `copy_refusal` and the pad
    unchanged (1/1). NC: report success."""
    text = "copy me out"
    async with open_pad(home, pad=text) as (app, pilot, p):
        from textual.widgets.text_area import Selection
        pad = fx.pad_of(app)
        pad.selection = Selection((0, 0), (0, len(text)))
        await pilot.pause()
        monkeypatch.setattr(app_module, "stash_clipboard_text", lambda t: False)
        await fx.press(pilot, "ctrl+c")
        await pilot.pause(0.1)
        assert fx.notified(app, EX["copy_refusal"]), fx.messages(app)
        assert pad_text(app) == text


# --------------------------------------------------------------------------- #
# HLR-5503 — alt+i attaches Pillow's image on every platform
# --------------------------------------------------------------------------- #
def test_TC_5714_the_image_answer_comes_from_pillow_on_every_platform(monkeypatch):
    """TC-5714 (LLR-5503.1/1../3): Pillow's seam answering a bitmap under
    `win32`, `darwin` and `linux` → that image, and no clipboard process
    (3/3). NC: read the image with our own `wl-paste`."""
    from PIL import Image, ImageGrab
    img = Image.new("RGB", (2, 2))
    monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: img)
    monkeypatch.setattr(subprocess, "run", _boom)
    for platform in ("win32", "darwin", "linux"):
        monkeypatch.setattr(sys, "platform", platform)
        assert models.grab_clipboard_image() is img


async def test_TC_5715_an_image_lands_after_the_notes_last_line(home, monkeypatch):
    """TC-5715 (LLR-5503.2/1,/2): the cursor on a two-line note in a pad of two
    notes, Pillow answering a bitmap → the note's last line is `image_line`,
    its file exists, and the next note is unchanged (2/2). NC: append at the
    pad's end."""
    from PIL import Image, ImageGrab
    monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: Image.new("RGB", (2, 2)))
    async with open_pad(home, pad="T\nx\n____\nb", cursor=(0, 0)) as (app, pilot, p):
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.2)
        lines = pad_text(app).split("\n")
        assert EX["image_line"] in lines, lines
        at = lines.index(EX["image_line"])
        assert lines[at + 1:] == ["____", "b"]
        name = EX["image_line"].removeprefix("img: ")
        assert (p["images"] / name).exists()


def test_TC_5716_copied_files_are_copied_not_moved(tmp_path):
    """TC-5716 (LLR-5503.3/1../3): two existing PNG paths → two `img:` names in
    list order, both files in the pad's folder, and both sources still on disk
    (3/3). NC: move the files."""
    u = tmp_path / "U"
    a = png(u / "a.png", b"\x89PNG\r\n\x1a\na")
    b = png(u / "b.png", b"\x89PNG\r\n\x1a\nb")
    folder = tmp_path / "pad-images"
    res = fx.need("inbox", "attach_images")(folder, [str(a), str(b)])
    assert res.notice is None
    assert res.names == [a.name, b.name]
    assert (folder / a.name).read_bytes() == a.read_bytes()
    assert (folder / b.name).read_bytes() == b.read_bytes()
    assert a.exists() and b.exists()


async def test_TC_5717_no_image_is_the_shipped_refusal(home, monkeypatch):
    """TC-5717 (LLR-5503.4/1,/2): Pillow answering `None`, then raising → the
    seam answers None, and `alt+i` shows `image_notice` both times with the pad
    unchanged and no file added (2/2). NC: let the exception escape."""
    from PIL import ImageGrab
    monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: None)
    assert models.grab_clipboard_image() is None

    def refuse():
        raise RuntimeError("no clipboard")

    monkeypatch.setattr(ImageGrab, "grabclipboard", refuse)
    assert models.grab_clipboard_image() is None

    async with open_pad(home, pad="T") as (app, pilot, p):
        monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: None)
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.1)
        assert pad_text(app) == "T"
        assert len(fx.notified(app, EX["image_notice"])) == 1
        monkeypatch.setattr(ImageGrab, "grabclipboard", refuse)
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.1)
        assert pad_text(app) == "T"
        assert len(fx.notified(app, EX["image_notice"])) == 2
        assert not p["images"].exists() or list(p["images"].iterdir()) == []


async def test_TC_5718_a_list_without_an_image_file_is_refused(home, monkeypatch,
                                                              tmp_path):
    """TC-5718 (LLR-5503.5/1,/2): a list holding a non-image and a missing file
    → `image_files_notice`, no name, and `alt+i` adds no `img:` line (2/2).
    NC: attach a name for the non-image path."""
    from PIL import ImageGrab
    u = tmp_path / "U"
    u.mkdir()
    pdf = u / "report.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    gone = u / "gone.png"                       # never created

    res = fx.need("inbox", "attach_images")(tmp_path / "pad", [str(pdf), str(gone)])
    assert res.notice == EX["image_files_notice"]
    assert res.names == []

    monkeypatch.setattr(ImageGrab, "grabclipboard", lambda: [str(pdf), str(gone)])
    async with open_pad(home, pad="T") as (app, pilot, p):
        await fx.press(pilot, "alt+i")
        await pilot.pause(0.1)
        assert pad_text(app) == "T"
        assert fx.notified(app, EX["image_files_notice"]), fx.messages(app)
        assert not p["images"].exists() or list(p["images"].iterdir()) == []


# --------------------------------------------------------------------------- #
# HLR-5504 — a note's URLs are its whole http(s) tokens, once each
# --------------------------------------------------------------------------- #
def test_TC_5719_a_notes_urls_are_its_whole_tokens_in_order():
    """TC-5719 (LLR-5504.1/1../3): `s1_note` → `s1_urls`, the sentence's URL
    then the URL-only line's; `s6`'s token with `\\x01` → `s6_urls`, the one
    control-byte rule applied (3/3). NC: read the raw token."""
    urls_of = _seam("inbox", "note_urls")
    assert urls_of(EX["s1_note"]) == EX["s1_urls"]
    assert urls_of(EX["s6_note"]) == EX["s6_urls"]
    assert EX["s6_token_raw"] not in urls_of(EX["s6_note"])


def test_TC_5720_brackets_and_over_2000_are_not_links():
    """TC-5720 (LLR-5504.2/1../4): `(https://…)` is not a link; a
    `s5_token_len`-character URL is one and its rail row is `s5_rail`; a
    `s5_over_token_len`-character URL is not and its row is `s5_over_rail`
    (4/4). NC: drop the 2,000-character limit."""
    assert note_urls(EX["bracket_token"]) == []

    s5_line = EX["s5_note"].split("\n")[1]
    s5_title = EX["s5_note"].split("\n")[0]
    assert len(s5_line) == EX["s5_token_len"]
    assert len(note_urls(EX["s5_note"])) == EX["s5_url_count"]

    over_line = EX["s5_over_note"].split("\n")[1]
    assert len(over_line) == EX["s5_over_token_len"]
    assert note_urls(EX["s5_over_note"]) == []

    assert rail_lines([rail_note(s5_title, 0,
                                 len(note_urls(EX["s5_note"])))],
                      None) == [EX["s5_rail"]]
    assert rail_lines([rail_note(s5_title, 0,
                                 len(note_urls(EX["s5_over_note"])))],
                      None) == [EX["s5_over_rail"]]


def test_TC_5721_a_repeated_url_counts_once():
    """TC-5721 (LLR-5504.3/1,/2): `s2_note`'s `q1` on two lines and once
    bracketed → `s2_urls` (once, first appearance) and its rail row is
    `s2_rail` (2/2). NC: count every occurrence."""
    urls = note_urls(EX["s2_note"])
    assert urls == EX["s2_urls"]
    assert rail_lines([rail_note(EX["s2_title"], 0, len(urls))],
                      None) == [EX["s2_rail"]]


def test_TC_5732_a_line_gives_its_url_spans():
    """TC-5732 (LLR-5504.4/1../3): `url_spans` gives the character spans of a
    line's URL tokens — the sentence's URL in `s1`'s second line
    (`s1_line2_spans`), both URLs on `s9`'s second line (`s9_line2_spans`), and
    none for the `s5_over` 2,001-character token (3/3). NC: a span over 2,000
    characters, or only the line's first URL."""
    spans_of = _seam("inbox", "url_spans")
    line1 = EX["s1_note"].split("\n")[1]
    spans1 = [list(s) for s in spans_of(line1)]
    assert spans1 == EX["s1_line2_spans"]
    for start, end in spans1:
        assert line1[start:end] in EX["s1_urls"]

    line9 = EX["s9_note"].split("\n")[1]
    spans9 = [list(s) for s in spans_of(line9)]
    assert spans9 == EX["s9_line2_spans"]
    for start, end in spans9:
        assert line9[start:end] in EX["s9_urls"]

    over = EX["s5_over_note"].split("\n")[1]
    assert [list(s) for s in spans_of(over)] == EX["s5_over_line2_spans"]


# --------------------------------------------------------------------------- #
# HLR-5505 — the rail shows the note's link count beside its title
# --------------------------------------------------------------------------- #
def test_TC_5722_the_rail_shows_the_link_count():
    """TC-5722 (LLR-5505.1/1../4): `s1_rail`, the cursor's `s1_rail_cur`, a
    note with two URLs and one image (`s1_rail_images`, the count before the
    `▣`), and `one_url_rail` for one URL — the whole row compared (4/4).
    NC: count the lines, or write `↗ 1 links`."""
    s1 = len(EX["s1_urls"])
    assert rail_lines([rail_note(EX["s1_title"], 0, s1)], None) == [EX["s1_rail"]]
    assert rail_lines([rail_note(EX["s1_title"], 0, s1)], 0) == [EX["s1_rail_cur"]]
    assert len(note_urls(EX["s1_note"])) == s1

    one = len(note_urls(EX["one_url_note"]))
    assert rail_lines([rail_note(EX["s1_title"], 0, one)],
                      None) == [EX["one_url_rail"]]

    row = EX["s1_rail_images"]
    number, rest = row.strip().split(" ", 1)
    title = rest.split("  ↗")[0]
    notes = [rail_note(f"filler {i}") for i in range(int(number) - 1)]
    notes.append(rail_note(title, 1, len(EX["s1_urls"])))
    assert row in rail_lines(notes, None)


def test_TC_5723_a_note_without_a_url_shows_no_count():
    """TC-5723 (LLR-5505.2/1): `s7_note` → no URLs, the row is `s7_rail` and
    the rail text holds no `↗` (1/1). NC: draw `↗ 0 links`."""
    rows = rail_lines([rail_note(EX["s7_title"], 0, len(EX["s7_urls"]))], None)
    assert rows == [EX["s7_rail"]]
    assert all("↗" not in row for row in rows)
    assert note_urls(EX["s7_note"]) == EX["s7_urls"]


def test_TC_5724_above_99_reads_99_plus():
    """TC-5724 (LLR-5505.3/1,/2): the 100-URL note → `s4_rail` (`↗ 99+
    links`); the 99-URL note → `s99_rail` (`↗ 99 links`); 2/2. NC: print the
    plain count above 99."""
    assert rail_lines([rail_note(EX["s4_rail"].strip().split(" ", 1)[1].split("  ↗")[0], 0,
                                 EX["s4_count"])],
                      None) == [EX["s4_rail"]]
    assert rail_lines([rail_note(EX["s99_rail"].strip().split(" ", 1)[1].split("  ↗")[0], 0,
                                 EX["s99_count"])],
                      None) == [EX["s99_rail"]]
    assert len(note_urls(EX["s4_note"])) == EX["s4_count"]
    assert len(note_urls(EX["s99_note"])) == EX["s99_count"]
    assert EX["s4_count"] > EX["rail_max"] == EX["s99_count"]


# --------------------------------------------------------------------------- #
# HLR-5506 — filing writes the note's URLs into the task's links
# --------------------------------------------------------------------------- #
def test_TC_5734_a_long_title_keeps_its_counts_whole():
    """LLR-5505.5, R-BE-5 (found on the batch-end captures): a note whose title is wider than
    the rail used to lose `↗ N links` and `▣ N` to the row's cut, so the owner
    could not see that a long note carries links. The title is cut instead, with
    `…`, and the counts stay whole at the row's end; the row keeps the rail's
    width. A long title without counts is cut as before."""
    from rich.cells import cell_len
    title = "Read before the review https://arxiv.org/abs/2406.01234 and more"
    rows = rail_lines([rail_note(title, images=3, links=2)], None, 48)
    assert rows[0].endswith("…  ↗ 2 links  ▣ 3"), rows[0]
    assert rows[0].startswith(" 1 Read before the review"), rows[0]
    assert cell_len(rows[0]) == 48, (cell_len(rows[0]), rows[0])
    one = rail_lines([rail_note(title, links=1)], None, 48)
    assert one[0].endswith("…  ↗ 1 link"), one[0]
    plain = rail_lines([rail_note(title)], None, 48)
    assert plain[0].endswith("…") and "↗" not in plain[0], plain[0]
    assert cell_len(plain[0]) == 48, plain[0]


def test_TC_5725_filing_writes_the_urls_into_the_links(tmp_path, monkeypatch):
    """TC-5725 (LLR-5506.1/1../5): `s1_note` filed into a project → the saved
    task's `urls` is `s1_urls`, its title `s1_title`, its notes `s1_notes`, its
    project the chosen one, its phase the board's first; `s2_note` filed →
    `s2_urls`, `s2_notes` (5/5). NC: create the task with no links."""
    p, ids = s_boards(tmp_path, monkeypatch)

    o1 = _dump(_target(p), EX["s1_note"], p["F"], project_id="pm")
    assert o1.ok, o1.notice
    t1 = o1.task
    assert t1.urls == EX["s1_urls"]
    assert t1.title == EX["s1_title"]
    assert t1.notes == EX["s1_notes"]
    assert t1.project_id == "pm"
    assert t1.phase == "Todo"
    rec = fx.tasks_of(p["C"])[-1]
    assert rec["urls"] == EX["s1_urls"] and rec["notes"] == EX["s1_notes"]

    live = Board.load(p["A"])
    o2 = _dump(_target(p, "A", live), EX["s2_note"], p["F"], project_id="pe")
    assert o2.ok, o2.notice
    assert o2.task.urls == EX["s2_urls"]
    assert o2.task.notes == EX["s2_notes"]
    assert o2.task.project_id == "pe" and o2.task.phase == "Backlog"


def test_TC_5726_at_most_fifty_links_per_note(tmp_path, monkeypatch):
    """TC-5726 (LLR-5506.2/1): `s3_note`'s 52 URLs filed → the saved `urls` is
    `s3_urls_filed` (exactly the first 50) (1/1). NC: write all 52."""
    p, ids = s_boards(tmp_path, monkeypatch)
    out = _dump(_target(p), EX["s3_note"], p["F"], project_id="pm")
    assert out.ok, out.notice
    assert out.task.urls == EX["s3_urls_filed"]
    assert len(out.task.urls) == EX["add_limit"]
    assert fx.tasks_of(p["C"])[-1]["urls"] == EX["s3_urls_filed"]


async def test_TC_5727_undo_still_undoes_a_note_with_links(home, tmp_path,
                                                            monkeypatch):
    """TC-5727 (LLR-5506.3/1../4): file `s1_note`, then `alt+u` → the board
    file no longer holds that task, the pad holds `s1_note` again, and the
    notice begins `Undone: `; the same record with its optional `urls` key
    removed still undoes, the expected links recomputed from `text` (4/4).
    NC: compare against a record built without its links."""
    async with open_pad(home, pad=EX["s1_note"]) as (app, pilot, p):
        # `alt+n` names a project and files, as the AT does — no suggestion
        await fx.press(pilot, "alt+n")
        await fx.type_text(pilot, "Portal")
        await fx.press(pilot, "enter")
        await pilot.pause(0.2)
        titles = [t["title"] for t in fx.tasks_of(p["A"]) + fx.tasks_of(p["C"])]
        assert EX["s1_title"] in titles, fx.messages(app)
        await fx.press(pilot, "alt+u")
        await pilot.pause(0.2)
        assert EX["s1_title"] not in [t["title"] for t in
                                      fx.tasks_of(p["A"]) + fx.tasks_of(p["C"])]
        assert pad_text(app).endswith(EX["s1_note"])
        assert [m for m in fx.messages(app) if m.startswith("Undone: ")], fx.messages(app)

    # R-E5-1 (E5-D1-2): a record written BEFORE incD1 — eight keys, no `urls`; its task
    # has no links and its notes keep the URL lines, as the pre-incD1 dump wrote them.
    # Undo after the upgrade recognises it (an eight-key record wrote no URLs).
    import json as _json
    p2, ids = s_boards(tmp_path, monkeypatch)
    out = _dump(_target(p2), EX["s1_note"], p2["F"], project_id="pm")
    assert out.ok, out.notice
    entry = fx.need("inbox", "entry_for")(out, EX["s1_note"], p2["C"],
                                          datetime.combine(TODAY, datetime.min.time()))
    entry.pop("urls", None)
    raw = _json.loads(p2["C"].read_text(encoding="utf-8"))
    for rec in raw["tasks"]:
        if rec.get("id") == entry["task"]:
            rec["urls"] = []                                    # the pre-incD1 task: no links
            rec["notes"] = EX["s1_note"].split("\n", 1)[1]     # its notes kept every line
    p2["C"].write_text(_json.dumps(raw), encoding="utf-8")
    undone = fx.need("inbox", "undo_dump")(entry, None, p2["F"])
    assert undone.state == "undone", undone.notice
    assert undone.note_text == EX["s1_note"]
    assert EX["s1_title"] not in [t["title"] for t in fx.tasks_of(p2["C"])]


def test_TC_5733_a_hostile_urls_key_drops_the_record_and_never_raises():
    """R-E5-1 (E5-D1-1): a kept record whose optional `urls` holds anything but
    URL strings (a dict, a number, a control character, an over-long token) is
    dropped by the lenient reader, so `undo_dump` reports an invalid record
    instead of raising (before the fix: TypeError from `set(written)`)."""
    entry_fn = fx.need("inbox", "Inbox")._entry
    base = {"at": "2026-12-11T10:00:00", "text": "Title\nhttps://a.example/x", "task": "t1",
            "title": "Title", "board": "/tmp/b.json", "project": "pm",
            "new_project": False, "images": []}
    for bad in ([{"x": 2}], [7], ["https://ok.example/\x00"], ["https://" + "a" * 2001],
                "https://a.example/x"):
        rec = dict(base, urls=bad)
        assert entry_fn(rec) is None, bad
        out = fx.need("inbox", "undo_dump")(rec, None, Path("/tmp/none"))
        assert out.state == "failed", (bad, out)
    assert entry_fn(dict(base, urls=["https://a.example/x"])) is not None


# --------------------------------------------------------------------------- #
# HLR-5507 — which lines the notes keep
# --------------------------------------------------------------------------- #
def test_TC_5728_a_url_only_line_leaves_the_notes(tmp_path, monkeypatch):
    """TC-5728 (LLR-5507.1/1../3): `s1_note` filed → notes `s1_notes` (the
    sentence kept, the URL-only line gone); `s2_note` → `s2_notes`; `s9_note`
    (two URLs on one line, both written) → `s9_notes` (3/3). NC: keep the
    URL-only lines."""
    p, ids = s_boards(tmp_path, monkeypatch)
    o1 = _dump(_target(p), EX["s1_note"], p["F"], project_id="pm")
    assert o1.ok, o1.notice
    assert o1.task.notes == EX["s1_notes"]
    assert EX["s1_urls"][-1] not in o1.task.notes.split("\n")

    live = Board.load(p["A"])
    o2 = _dump(_target(p, "A", live), EX["s2_note"], p["F"], project_id="pe")
    assert o2.ok, o2.notice
    assert o2.task.notes == EX["s2_notes"]

    o3 = _dump(_target(p), EX["s9_note"], p["F"], project_id="pm")
    assert o3.ok, o3.notice
    assert o3.task.notes == EX["s9_notes"]


def test_TC_5729_a_url_in_a_sentence_stays(tmp_path, monkeypatch):
    """TC-5729 (LLR-5507.2/1,/2): `s1_notes`' sentence stays verbatim and its
    URL is among the links; `s2_notes`' bracketed line stays and the bracket is
    not a link (2/2). NC: drop every line that holds a URL."""
    p, ids = s_boards(tmp_path, monkeypatch)
    o1 = _dump(_target(p), EX["s1_note"], p["F"], project_id="pm")
    assert o1.ok, o1.notice
    assert EX["s1_notes"] in o1.task.notes.split("\n")
    assert EX["s1_urls"][0] in o1.task.urls

    live = Board.load(p["A"])
    o2 = _dump(_target(p, "A", live), EX["s2_note"], p["F"], project_id="pe")
    assert o2.ok, o2.notice
    assert EX["s2_notes"] in o2.task.notes.split("\n")
    assert EX["bracket_token"] not in o2.task.urls


def test_TC_5730_the_lines_past_the_fiftieth_stay(tmp_path, monkeypatch):
    """TC-5730 (LLR-5507.3/1../3): `s3` filed → notes exactly `s3_notes`
    (`page-51`, `page-52`) and none of the written 50; `s10` filed (its 50th
    URL is the first of a line holding two) → notes exactly `s10_notes`, the
    line holding both URLs whole (3/3). NC: leave out all 52, or drop a
    multi-URL line because one of its URLs was written."""
    p, ids = s_boards(tmp_path, monkeypatch)
    o1 = _dump(_target(p), EX["s3_note"], p["F"], project_id="pm")
    assert o1.ok, o1.notice
    assert o1.task.notes == EX["s3_notes"]
    assert set(EX["s3_urls_filed"]).isdisjoint(o1.task.notes.split("\n"))
    assert set(EX["s3_notes"].split("\n")) <= set(o1.task.notes.split("\n"))

    live = Board.load(p["A"])
    o2 = _dump(_target(p, "A", live), EX["s10_note"], p["F"], project_id="pe")
    assert o2.ok, o2.notice
    assert o2.task.notes == EX["s10_notes"]
    assert EX["s10_line_50"] in o2.task.notes.split("\n")
    assert EX["s10_line_51"] in o2.task.notes.split("\n")


def test_TC_5731_a_url_first_line_stays_the_title(tmp_path, monkeypatch):
    """TC-5731 (LLR-5507.4/1../4): `s8_note` → `note_task` reads the title
    `s8_title` and the URLs `s8_urls`; the rail row is `s8_rail`; filed, the
    task's title is `s8_title`, its `urls` `s8_urls`, its notes `s8_notes`
    (4/4). NC: skip a URL-only first line when choosing the title."""
    nt = note_task(EX["s8_note"])
    assert nt.title == EX["s8_title"]
    assert list(getattr(nt, "urls", ())) == EX["s8_urls"]   # a tuple: the NamedTuple's immutable default

    rows = rail_lines([rail_note(EX["s8_title"], 0,
                                 len(note_urls(EX["s8_note"])))], None)
    assert rows == [EX["s8_rail"]]

    p, ids = s_boards(tmp_path, monkeypatch)
    out = _dump(_target(p), EX["s8_note"], p["F"], project_id="pm")
    assert out.ok, out.notice
    assert out.task.title == EX["s8_title"]
    assert out.task.urls == EX["s8_urls"]
    assert out.task.notes == EX["s8_notes"]
