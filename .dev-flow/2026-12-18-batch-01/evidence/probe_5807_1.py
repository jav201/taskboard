"""Probe for LLR-5807.1: at the moment `_open_board` evaluates its `BoardsHome` guard (right
after `_offer_milestones`), is a BoardsHome ever on the screen stack?"""
import pytest
from taskboard import app as A

SEEN = {"reached": 0, "home_on_stack": 0, "where": []}
_orig = A.TaskboardApp._offer_milestones


def _wrapped(self, *a, **k):
    r = _orig(self, *a, **k)
    SEEN["reached"] += 1
    if any(isinstance(sc, A.BoardsHome) for sc in self.screen_stack):
        SEEN["home_on_stack"] += 1
        SEEN["where"].append(repr(self.screen_stack))
    return r


A.TaskboardApp._offer_milestones = _wrapped


def pytest_sessionfinish(session, exitstatus):
    print(f"\nPROBE-5807.1 guard reached {SEEN['reached']}x; BoardsHome on the stack "
          f"{SEEN['home_on_stack']}x {SEEN['where'][:3]}")
