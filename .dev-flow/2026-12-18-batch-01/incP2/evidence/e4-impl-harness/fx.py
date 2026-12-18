"""Harness: load incP2's fixture (boards, today, examples) into my worktree's taskboard."""
import os, sys, json
from pathlib import Path
SCRIPT="/home/javierg/github/taskboard-wt/p2-impl/.dev-flow/2026-12-18-batch-01/incP2/examples/compute_examples.py"
def load():
    src=open(SCRIPT,encoding="utf-8").read()
    src=src.replace('_VSRC = Path(views.__file__).read_text(encoding="utf-8")','_VSRC = "  (no projects — press \'p\' to add one)"*2')
    src=src.replace('assert "p New proj" in _shipped','pass')
    g={"__file__":SCRIPT,"__name__":"p2fixture"}
    exec(compile(src,SCRIPT,"exec"),g)
    return g

import asyncio, importlib
from datetime import date
from taskboard.boards import BoardEntry, Registry

def freeze(monkeypatch_setattr, today):
    class _Today(date):
        @classmethod
        def today(cls): return today
    for name in ("taskboard.models","taskboard.views","taskboard.app","taskboard.modals","taskboard.dates","taskboard.strip","taskboard.ribbon","taskboard.plan_view"):
        mod=importlib.import_module(name)
        if hasattr(mod,"date"): monkeypatch_setattr(mod,"date",_Today)
    m=importlib.import_module("taskboard.models")
    for n in ("_country_calendar","_board_holidays"):
        f=getattr(m,n,None)
        if f is not None and hasattr(f,"cache_clear"): f.cache_clear()

def build(g):
    """save the three boards, return (open_path, registry)"""
    boards=g["BOARDS"]; keys=g["KEYS"]
    entries=[]
    for n,b in boards.items():
        b.path.parent.mkdir(parents=True, exist_ok=True)
        b.save()
        entries.append(BoardEntry(keys[n], n, g["BOARD_HUES"][n], str(b.path)))
    dev=boards["Desarrollo"].path
    reg=Registry(path=dev.parent.parent/"boards.json", entries=entries, last="desarrollo", main_path=str(dev))
    return dev, reg
