"""Shared fixture for the E4 implementer's example runs (not a test file)."""
from __future__ import annotations

import copy
import importlib
import json
import sys
from datetime import date
from pathlib import Path

WT = Path("/home/javierg/github/taskboard-wt/g2-impl")
sys.path.insert(0, str(WT))
EX = json.loads((WT / ".dev-flow/2026-12-17-batch-03/incG2/examples/examples.json")
                .read_text(encoding="utf-8"))
TODAY = date.fromisoformat(EX["today"])

from taskboard.models import Board, Project, Task           # noqa: E402
from taskboard.people import Person                          # noqa: E402

PEOPLE = {
    "maria": Person("maria", "María Torres", "Líder de desarrollo", "", "maria.torres@estudio.mx"),
    "ana": Person("ana", "Ana Ruiz", "Diseño", "", "ana.ruiz@estudio.mx"),
    "luis": Person("luis", "Luis Pérez", "Infraestructura", "", "luis.perez@estudio.mx"),
    "laura": Person("laura", "Laura Méndez", "Product owner · Acme",
                    "Aprueba entregables de Acme", "laura.mendez@acme.com"),
    "jlopez": Person("jlopez", "Jorge López", "Proveedor · PagosYa",
                     "Cuenta de la API de pagos", "jlopez@pagosya.mx"),
    "marta": Person("marta", "Marta Gil", "Contabilidad", "", "marta@estudio.mx"),
    "pedro": Person("pedro", "Pedro Ruiz", "Soporte", "", ""),
}
STAGES = [
    {"id": "s1", "name": "Descubrimiento", "start": "2026-11-16", "end": "2026-11-27", "state": "done"},
    {"id": "s2", "name": "Diseño", "start": "2026-11-30", "end": "2026-12-11", "state": "done"},
    {"id": "s3", "name": "Integración", "start": "2026-12-07", "end": "2026-12-23", "state": "active"},
    {"id": "s4", "name": "Lanzamiento", "start": "2026-12-28", "end": "2027-01-15", "state": "planned"},
]


def e(eid, stage, kind, at, text, owner=None, nxt=None, stakeholders=(), parent=None, task_id=None):
    return {"id": eid, "stage": stage, "kind": kind, "at": at, "text": text, "owner": owner,
            "next": nxt, "stakeholders": list(stakeholders), "parent": parent, "task_id": task_id}


ENTRIES = [
    e("e1", "s1", "note", "2026-11-16", "Kickoff con Acme; alcance firmado", stakeholders=["laura"]),
    e("e2", "s1", "note", "2026-11-24", "Acme pide incluir facturación en la fase 2", stakeholders=["laura"]),
    e("e3", "s2", "roadblock", "2026-12-02", "Acme no aprueba los mockups", owner="ana",
      nxt="2026-12-07", stakeholders=["laura"]),
    e("f1", "s2", "followup", "2026-12-04", "Llamada con Laura: cambios menores al menú", parent="e3"),
    e("r1", "s2", "resolved", "2026-12-08", "Aprobados con cambios", parent="e3"),
    e("e4", "s3", "roadblock", "2026-12-09", "El proveedor no entrega la API de pagos", owner="maria",
      nxt="2026-12-15", stakeholders=["jlopez"]),
    e("f2", "s3", "followup", "2026-12-10", "María escribió al proveedor; promete el viernes", parent="e4"),
    e("f3", "s3", "followup", "2026-12-14", "Sin respuesta; escalado a Jorge López", parent="e4"),
    e("e5", "s2", "note", "2026-12-11", "Diseño entregado a desarrollo"),
    e("e6", "s3", "roadblock", "2026-12-15", "Ambiente de QA caído", owner="luis", nxt="2026-12-18"),
    e("f4", "s3", "followup", "2026-12-16", "Luis reinstala el servidor de QA", parent="e6"),
    e("e7", "s3", "task", "2026-12-16", "Acme pide SSO: se agrega la tarea", stakeholders=["laura"],
      task_id="t-sso"),
]
SETTINGS = {"calendar": {"weekend": [5, 6], "countries": []},
            "migrations": {"links": 1, "milestones": 1},
            "seen_view_renumber_2026_07": True}


def portal(entries=None, stages=None):
    return Project("Portal Acme", "sky", id="p-portal",
                   stages=copy.deepcopy(STAGES if stages is None else stages),
                   extra={"entries": copy.deepcopy(ENTRIES if entries is None else entries)})


def make_board(path, *, two=True, entries=None, stages=None, settings=None, save=True):
    projects = [portal(entries, stages)]
    if two:
        projects.append(Project("App móvil", "lime", id="p-app"))
    tasks = [Task("Acme SSO", "p-portal", id="t-sso", stage="s3"),
             Task("Pagos", "p-portal", id="t-pagos", stage="s3"),
             Task("Sin etapa", "p-portal", id="t-nostage", stage=None),
             Task("Fantasma", "p-portal", id="t-ghost", stage="s9")]
    b = Board(projects, tasks, path=Path(path),
              settings=copy.deepcopy(SETTINGS if settings is None else settings))
    for t in b.tasks:
        t.phase = b.phases[0]
    b.people = PEOPLE
    if save:
        b.save()
    return b


class _Today(date):
    @classmethod
    def today(cls):
        return TODAY


def freeze_today(monkeypatch=None):
    """Freeze date.today() in the modules that read it (the suite's seam)."""
    mods = []
    for name in ("taskboard.models", "taskboard.views", "taskboard.app", "taskboard.modals",
                 "taskboard.dates", "taskboard.strip", "taskboard.entries"):
        mod = importlib.import_module(name)
        if hasattr(mod, "date"):
            if monkeypatch is not None:
                monkeypatch.setattr(mod, "date", _Today)
            else:
                mod.date = _Today
            mods.append(name)
    m = importlib.import_module("taskboard.models")
    for n in ("_country_calendar", "_board_holidays"):
        c = getattr(m, n, None)
        if c is not None and hasattr(c, "cache_clear"):
            c.cache_clear()
    return mods


def ex(*keys):
    node = EX
    for k in keys:
        node = node[k]
    return node
