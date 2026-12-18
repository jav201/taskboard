"""Probe: Textual 8.2.8 XTermParser delivery of `y` — plain byte (Windows Terminal via
win32 uChar, legacy xterm), kitty CSI-u forms (flags 1|8|16 as linux_driver asks),
shift+y and the key bound by Binding("y", ...)."""
from textual._xterm_parser import XTermParser
from textual import events
import textual, textual.drivers.linux_driver as ld
print("textual", textual.__version__ if hasattr(textual, "__version__") else "?")
print("linux kitty flags asked:", ld.KITTY_DISAMBIGUATE_ESCAPE_CODES | ld.KITTY_REPORT_ALL_KEYS | ld.KITTY_REPORT_ASSOCIATED_TEXT)
cases = {
    "plain y (win32 uChar / xterm)": "y",
    "kitty CSI 121 u": "\x1b[121u",
    "kitty CSI 121;;121 u (report all + text)": "\x1b[121;;121u",
    "kitty CSI 121;1;121 u (no modifier)": "\x1b[121;1;121u",
    "kitty shift+y CSI 121;2;89 u": "\x1b[121;2;89u",
    "plain Y": "Y",
}
for name, seq in cases.items():
    p = XTermParser()
    evs = [e for e in p.feed(seq) if isinstance(e, events.Key)]
    evs += [e for e in p.feed("") if isinstance(e, events.Key)]
    print(f"{name:45s} -> {[(e.key, e.character) for e in evs]}")
