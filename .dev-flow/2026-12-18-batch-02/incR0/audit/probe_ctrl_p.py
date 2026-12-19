"""Probe: does `ctrl+p` reach the app as the key `ctrl+p`? Textual 8.2.8's `XTermParser` (the
parser both drivers feed: the Windows driver feeds each key-down's `uChar.UnicodeChar`, which is
0x10 for ctrl+p; the Linux driver asks kitty for flags 1|8|16, so kitty sends `CSI 112;5 u`), and
the binding Textual adds for its command palette. Writes nothing.

    HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -I probe_ctrl_p.py
"""
import importlib.metadata

from textual import events
from textual._xterm_parser import XTermParser
import textual.drivers.linux_driver as ld
from textual.app import App

print("textual", importlib.metadata.version("textual"))
print("linux kitty flags asked:",
      ld.KITTY_DISAMBIGUATE_ESCAPE_CODES | ld.KITTY_REPORT_ALL_KEYS
      | ld.KITTY_REPORT_ASSOCIATED_TEXT)
cases = {
    "ctrl+p byte 0x10 (win32 uChar / xterm)": "\x10",
    "kitty CSI 112;5 u": "\x1b[112;5u",
    "kitty CSI 112;5;16 u (report all + text)": "\x1b[112;5;16u",
    "plain p": "p",
    "ctrl+shift+p kitty CSI 112;6 u": "\x1b[112;6u",
}
for name, seq in cases.items():
    p = XTermParser()
    evs = [e for e in p.feed(seq) if isinstance(e, events.Key)]
    evs += [e for e in p.feed("") if isinstance(e, events.Key)]
    print(f"{name:45s} -> {[(e.key, e.character) for e in evs]}")
print("App.ENABLE_COMMAND_PALETTE:", App.ENABLE_COMMAND_PALETTE)
print("App.COMMAND_PALETTE_BINDING:", App.COMMAND_PALETTE_BINDING)
