# Code-Wire prototype — incD1 group G1 (models.py) — the platform's reader and writer orders

Only the differences from `graph-baseline-D1.cw.md`. TODAY Friday 2026-12-11; every example is in
`incD1/examples/examples.json`. Windows keeps its Win32 path byte for byte (R-E1-2) and is faked at
the seam; the argv orders are R-E1-3 and R-E1-4, the empty answer falling through is R-E1-24, and
the image answer is named here because R-E1-5 fixes it on the shipped `grab_clipboard_image`.

## Nodes

_text_readers
req: HLR-5501, LLR-5501.2, LLR-5501.3, LLR-5501.4
in: (none)
out: tuple(tuple(str, ...), ...) argvs
func: NEW: the platform's read order as fixed argv tuples — `(("pbpaste",),)` on `darwin`; `(("wl-paste", "--no-newline"), ("xclip", "-selection", "clipboard", "-o"), ("xsel", "-b", "-o"))` when `WAYLAND_DISPLAY` is set and not empty; `(("xclip", "-selection", "clipboard", "-o"), ("xsel", "-b", "-o"))` otherwise; Windows never asks for it (R-E1-3)
module: taskboard/models.py
examples: (TC-5702) `sys.platform` `darwin` → argvs `readers_macos`, one argv `pbpaste`
examples: (TC-5703) `linux` with `WAYLAND_DISPLAY` `wayland-0` → argvs `readers_wayland`, `wl-paste --no-newline` first
examples: (TC-5704) `linux` with `WAYLAND_DISPLAY` unset → argvs `readers_x11`, no `wl-paste` and no `pbpaste`
examples: (TC-5704) `linux` with `WAYLAND_DISPLAY` set to the empty string → argvs `readers_x11` (the session test is truthiness, not presence — E3-incD1-7)

_text_writers
req: HLR-5502, LLR-5502.2, LLR-5502.3
in: (none)
out: tuple(tuple(str, ...), ...) argvs
func: NEW: the platform's write order as fixed argv tuples — `(("pbcopy",),)` on `darwin`; `(("wl-copy",), ("xclip", "-selection", "clipboard", "-i"), ("xsel", "-b", "-i"))` when `WAYLAND_DISPLAY` is set and not empty; `(("xclip", "-selection", "clipboard", "-i"), ("xsel", "-b", "-i"))` otherwise; Windows never asks for it (R-E1-4)
module: taskboard/models.py
examples: (TC-5710) `sys.platform` `darwin` → argvs `writers_macos`, one argv `pbcopy`
examples: (TC-5711) `linux` with `WAYLAND_DISPLAY` `wayland-0` → argvs `writers_wayland`, `wl-copy` first
examples: (TC-5712) `linux` with `WAYLAND_DISPLAY` unset → argvs `writers_x11`, `xclip` then `xsel`

grab_clipboard_text
req: HLR-5501, LLR-5501.1, LLR-5501.3, LLR-5501.4, LLR-5501.5, LLR-5501.6, LLR-5501.7
in: (none)
out: str? text
func: CHANGED: `win32` keeps `_win_clipboard_text` byte for byte and starts no process; otherwise each argv of `_text_readers()` runs in its own `try` with `capture_output` and `timeout=2` — a missing tool, a non-zero exit, a subprocess error and a timeout all fall through to the next reader, and an exit 0 whose text is empty once `_clean_clipboard_text` has run also falls through (R-E1-24); the first non-empty answer is returned cleaned; `None` when no reader answers; never raises
module: taskboard/models.py
examples: (TC-5701) `win32`, `_win_clipboard_text` answering `pasted from the os` → text `pasted from the os` and `subprocess.run` never called
examples: (TC-5703) `linux` Wayland, `wl-paste` exiting 0 with `""` and `xclip` exiting 0 with `x11 text` → text `x11 text`
examples: (TC-5703) `linux` Wayland, `wl-paste` missing and `xclip` exiting 1 and `xsel` exiting 0 with `xsel text` → text `xsel text`
examples: (TC-5705) xclip raising a `TimeoutExpired` and `xsel` exiting 0 → text `xsel text`, no exception
examples: (TC-5706) every reader missing → text `None`
examples: (TC-5707) a reader answering `\x1b` then 100,001 `a` → text of 100000 characters, no `\x1b`

stash_clipboard_text
req: HLR-5502, LLR-5502.1, LLR-5502.2, LLR-5502.3, LLR-5502.4, LLR-5502.5
in: str text
out: bool written
func: CHANGED: `win32` keeps `_win_clipboard_set` byte for byte and starts no process; otherwise each argv of `_text_writers()` runs in its own `try` with `input=text.encode("utf-8")` and `timeout=2`, a missing tool, a non-zero exit, a subprocess error and a timeout all fall through (R-E1-4), and the first exit 0 gives `True`; `pbcopy` has no fallback, so a failing `pbcopy` gives `False`; an empty `text` gives `False`; never raises
module: taskboard/models.py
examples: (TC-5709) `win32`, `_win_clipboard_set` answering `True` → written `True` and `subprocess.run` never called
examples: (TC-5710) `darwin`, `pbcopy` exiting 1 → written `False` and no second process ran
examples: (TC-5711) `linux` Wayland, `wl-copy` exiting 0 → written `True` and no other writer ran
examples: (TC-5712) `linux` outside Wayland, `xclip` raising `OSError` and `xsel` exiting 0 → written `True` and `xsel` received `copy me out`
examples: (TC-5713) every writer missing → written `False`

grab_clipboard_image
req: HLR-5503, LLR-5503.1, LLR-5503.4
in: (none)
out: object answer
func: UNCHANGED, and named here because R-E1-5 keeps it the one answer: Pillow's `ImageGrab.grabclipboard()` on `win32`, `darwin` and `linux` alike, our own code starting no clipboard process — the image, a list of path strings, else `None`; a missing Pillow, a refusing clipboard and any other exception all give `None`; never raises
module: taskboard/models.py
examples: (TC-5714) Pillow answering a 2x2 RGB image under `linux` → that image and `subprocess.run` never called
examples: (TC-5717) Pillow answering `None` → `None`
examples: (TC-5717) Pillow raising an exception → `None`

## Entities

[Interface: _text_readers]
desc: `_text_readers() -> tuple[tuple[str, ...], ...]`, read by `grab_clipboard_text` in this group

[Interface: _text_writers]
desc: `_text_writers() -> tuple[tuple[str, ...], ...]`, read by `stash_clipboard_text` in this group

[Outside: the OS clipboard]
desc: the Win32 API through ctypes on Windows, the tools' stdin and stdout elsewhere; every process runs with fixed argv (never a shell) and a 2 s timeout

## Edges

grab_clipboard_text ──▶ _text_readers
stash_clipboard_text ──▶ _text_writers
grab_clipboard_text ──▶ _win_clipboard_text
stash_clipboard_text ──▶ _win_clipboard_set
grab_clipboard_text ──▶ _clean_clipboard_text
