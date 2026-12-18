"""NC for the narrowed `nothing_sent` (entries_fixture.py): `socket.socketpair()`
passes — natively, and as Windows builds it with `-p sim_win_socketpair` — while any
other `connect` or `create_connection` is still refused AND recorded.

    HOME=$(mktemp -d) PYTHONPATH=<this folder> python -m pytest -p no:cacheprovider \
        [-p sim_win_socketpair] <this folder>/guard_nc_probe.py
"""
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]

import pytest  # noqa: E402
from entries_fixture import nothing_sent  # noqa: E402,F401


def test_pair_passes_and_others_are_refused(nothing_sent):  # noqa: F811
    a, b = socket.socketpair()
    a.close()
    b.close()
    assert nothing_sent == []
    s = socket.socket()
    with pytest.raises(OSError, match="no network in this test"):
        s.connect(("127.0.0.1", 9))
    s.close()
    with pytest.raises(OSError, match="no network in this test"):
        socket.create_connection(("example.com", 25))
    assert len(nothing_sent) == 2
