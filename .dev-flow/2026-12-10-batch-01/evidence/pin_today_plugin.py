"""Pins `date.today()` to $TB_TODAY in every module loaded from this repository
(taskboard and the tests). Batch-end evidence: find the tests whose expected
dates hold only on some weekdays. A test's own date pin still overrides it."""
import datetime as _dt
import os
import sys

import pytest

_REPO = "/home/javierg/github/taskboard/"


@pytest.fixture(autouse=True)
def _pin_today_env(monkeypatch):
    iso = os.environ.get("TB_TODAY")
    if not iso:
        return
    fixed = _dt.date.fromisoformat(iso)

    class _Today(_dt.date):
        @classmethod
        def today(cls):
            return fixed

    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None) or ""
        if f.startswith(_REPO) and "/.venv/" not in f \
                and getattr(mod, "date", None) is _dt.date:
            monkeypatch.setattr(mod, "date", _Today)
