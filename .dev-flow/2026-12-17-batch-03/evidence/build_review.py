"""Builds the owner's review page of batch 7 (2026-12-17-batch-03, project stages and the entry log).
The branch `feat/ux-a-batch7-stages` carries batches 5 and 6 under it, so the full battery and the
trace cover the three batches.

    python .dev-flow/2026-12-17-batch-03/evidence/build_review.py   -> ../review.html

The frames are the real-app captures (capture_batch7.py), linked relatively. The mutants, the
review counts, the suite, the corrective passes, the canon (the fold report and REQUIREMENTS.md),
the E2 extraction, the trace and the Windows CI baseline are read from their evidence files, never
typed. Which commits of `integ/batch5-batch6` this branch lacks is read from git (read-only). Every
linked file is checked to exist; a missing file or figure stops the build.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B7 = HERE.parent                                   # .dev-flow/2026-12-17-batch-03 (the page lives here)
REPO = B7.parents[1]
B5_REL = "../2026-12-17-batch-01"
B6_REL = "../2026-12-17-batch-02"
ROUND = "2026-12-17-batch-7"
INTEG = "integ/batch5-batch6"


def fail(msg: str) -> None:
    sys.exit(f"build_review: {msg}")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def text(p: Path) -> str:
    if not p.is_file():
        fail(f"missing evidence file {p}")
    return p.read_text(encoding="utf-8")


def find(pattern: str, s: str, what: str, last: bool = False) -> re.Match:
    ms = list(re.finditer(pattern, s, re.M))
    if not ms:
        fail(f"no match for {what}: {pattern}")
    return ms[-1] if last else ms[0]


# --------------------------------------------------------------------------- mutants
INCS = ["incG1", "incG2", "incG3", "incG4"]
VERDICT = re.compile(r"^((?:HLR|LLR|AT|TC)-[\d.]+) .*?: (KILLED|SURVIVED|TIMEOUT|NO-TESTS) \(exit")
SECTION = re.compile(r"^={2,3} ")


def mutants(inc: str) -> dict:
    """First pass, then the ruled sections: a first-pass survivor counts as killed only when a section
    whose header says `ruled` (not `diagnose`, not `probe`) kills a mutant of the same requirement id."""
    s = text(B7 / inc / "evidence" / f"e4-{inc}-mutants.txt")
    total = int(find(r"^mutant-run: (\d+) mutants", s, f"{inc} mutant count").group(1))
    lines = s.splitlines()
    cut = next((i for i, ln in enumerate(lines) if ln.startswith("counts: ")), None)
    if cut is None:
        fail(f"{inc}: no first-pass counts line")
    first: dict[str, str] = {}
    for ln in lines[:cut]:
        m = VERDICT.match(ln)
        if m:
            if m.group(1) in first:
                fail(f"{inc}: requirement {m.group(1)} has two first-pass mutants")
            first[m.group(1)] = m.group(2)
    fk, fs, ft = map(int, find(r"^counts: KILLED (\d+), SURVIVED (\d+) — total (\d+)", s, f"{inc} counts").groups())
    if len(first) != total or ft != total or sum(v == "KILLED" for v in first.values()) != fk:
        fail(f"{inc}: first pass read {len(first)} verdicts, transcript says {fk}+{fs} of {total}")
    survivors = {k for k, v in first.items() if v != "KILLED"}
    resolved: set[str] = set()
    ruled = False
    for ln in lines[cut + 1:]:
        if SECTION.match(ln):
            ruled = "ruled" in ln and not re.search(r"diagnose|probe", ln)
            continue
        m = VERDICT.match(ln)
        if ruled and m and m.group(1) in survivors and m.group(2) == "KILLED":
            resolved.add(m.group(1))
    killed = fk + len(resolved)
    stated = re.findall(r"KILLED (\d+) of (\d+)", s)
    if stated and (int(stated[-1][0]), int(stated[-1][1])) != (killed, total):
        fail(f"{inc}: computed {killed}/{total}, transcript states {stated[-1]}")
    equiv = set(re.findall(r"(\S+?)'s first-pass mutant is EQUIVALENT \(ruled\)", s))
    ledger = B7 / inc / "evidence" / "e4-survivors.md"
    if ledger.is_file():
        for ln in text(ledger).splitlines():
            if "equivalent mutants rebuilt" in ln:
                equiv |= set(re.findall(r"(?:HLR|LLR)-[\d.]+", ln.split("|")[-2]))
    return {"killed": killed, "total": total, "first": fk, "survivors": sorted(survivors),
            "still": sorted(survivors - resolved), "equiv": sorted(equiv)}


MUT = {i: mutants(i) for i in INCS}


def severities(rulings: Path) -> dict[str, tuple[int, int, int]]:
    """The BLOCKER/MAJOR/MINOR table of a rulings file, per increment."""
    s = text(rulings)
    got = {"inc" + m.group(1): (int(m.group(2)), int(m.group(3)), int(m.group(4)))
           for m in re.finditer(r"^\| (G\d) \| (\d+) \| (\d+) \| (\d+) \|", s, re.M)}
    if set(got) != set(INCS):
        fail(f"severity table of {rulings.name} names {sorted(got)}")
    return got


E3 = severities(B7 / "00-e3-rulings.md")
E5 = severities(B7 / "00-e5-rulings.md")
E3R = text(B7 / "00-e3-rulings.md")
PERF_MS = find(r"500 open roadblocks in one project take about (\d+) ms per frame", E3R, "F5 frame cost").group(1)
PERF_FIX = find(r"The fixture\s+frame takes about (\d+) ms", E3R, "fixture frame cost").group(1)
LOG_CAP = find(r"a log is capped at ([\d,]+) entries", E3R, "log cap").group(1)

# --------------------------------------------------------------------------- canon
CANON_R = text(HERE / "batch-end-canon-report.md")
_ca = find(r"Rows added: (\d+) \((\d+) incG1, (\d+) incG2, (\d+) incG3, (\d+) incG4\)", CANON_R, "canon added")
CANON_ADDED = int(_ca.group(1))
CANON_PER = dict(zip(INCS, map(int, _ca.groups()[1:])))
if sum(CANON_PER.values()) != CANON_ADDED:
    fail("canon: per-increment rows do not add up")
CANON_AMENDED = int(find(r"Rows amended: (\d+)", CANON_R, "canon amended").group(1))
CANON_SUPERSEDED = int(find(r"Rows superseded: (\d+)", CANON_R, "canon superseded").group(1))

REQS = text(REPO / "REQUIREMENTS.md")
FIXES = text(HERE / "batch-end-fixes.md")


def canon_row(rid: str) -> str:
    return find(r"^\| " + re.escape(rid) + r" \|.*$", REQS, f"canon row {rid}").group(0)


_m = re.search(r"\*\*`sin responsable` → `no owner`\*\* in the rows(.*?)\n- \*\*LLR-2604\.2", FIXES, re.S)
if not _m:
    fail("the owner-copy canon list is missing from batch-end-fixes.md")
OWNER_ROWS = re.findall(r"(?:HLR|LLR)-[\d.]+", _m.group(1))
OWNER_SYNCED = [r for r in OWNER_ROWS if "no owner" in canon_row(r)]
if len(OWNER_SYNCED) != len(OWNER_ROWS) or "sin responsable" in REQS:
    fail(f"canon: `no owner` synced in {len(OWNER_SYNCED)} of {len(OWNER_ROWS)} rows")
canon_row("LLR-5704.8")
if not all(site in canon_row("LLR-2604.2") for site in ("_stage_axis", "_ahead_line", "GANTT · STAGES")):
    fail("canon: LLR-2604.2 does not name the stage gantt's milestone sites")
LLR_5721_5_SYNCED = "seat" in canon_row("LLR-5721.5")

# --------------------------------------------------------------------------- E2 extraction
E2 = text(HERE / "batch-end-e2-extraction.md")
E2_FINDINGS = int(find(r"findings=(\d+) parse_failures=0", E2, "E2 summary").group(1))
E2_DRIFT = int(find(r"Drift count: \*\*(\d+)\*\*", E2, "E2 drift count").group(1))
E2_DELTAS = int(find(r"(\d+) behaviour deltas E5-a", E2, "E2 E5-era deltas").group(1))
if "R-BE-1 to R-BE-6 are accepted as proposed." not in E2:
    fail("E2: the conductor's rulings are missing")

# --------------------------------------------------------------------------- the full battery and the corrective passes
SUITE = text(HERE / "full-suite-batch7-first.txt")
SUITE_TREE = find(r"^tree: \S+ (\w+)", SUITE, "suite tree").group(1)
_sm = find(r"(\d+) failed, (\d+) passed, (\d+) skipped in [\d.]+s \(([\d:]+)\)", SUITE, "suite totals", last=True)
FAILED, PASSED, SKIPPED, DURATION = _sm.groups()
_failed = re.findall(r"^FAILED (\S+)", SUITE, re.M)
PRE = [f for f in _failed if re.search(r"TC_2409|precommit_gate|AT_4656", f)]
CORRECTED = [f for f in _failed if f not in PRE]
if len(_failed) != int(FAILED) or len(PRE) != 3:
    fail(f"suite: {len(_failed)} FAILED lines, {len(PRE)} pre-existing")


def fix_of(node: str) -> str:
    """The R-BE id of the corrective pass that names this failed test."""
    name = node.split("::")[1].split("[")[0]
    if name not in FIXES:
        fail(f"{node} failed in the full suite but batch-end-fixes.md does not name it")
    key = re.match(r"test_(?:AT|TC)_\d+", name).group(0)
    for ln in FIXES.splitlines():
        m = re.search(r"R-BE-\d", ln)
        if m and re.search(re.escape(key) + r"(?!\d)", ln) and (ln.startswith("## R-BE") or ln.startswith("| R-BE")):
            return m.group(0)
    fail(f"no R-BE row names {key}")
    return ""


FIX_OF = {f: fix_of(f) for f in CORRECTED}


def node_label(node: str) -> str:
    """`tests/x.py::test_AT_5608_…[80x24]` -> `AT-5608 80x24`."""
    label = re.search(r"test_((?:AT|TC)_\d+)", node).group(1).replace("_", "-")
    param = re.search(r"\[(.+)\]", node)
    return f"{label} {param.group(1)}" if param else label


FIX_IDS = sorted(set(FIX_OF.values()), key=lambda r: int(r.split("-")[-1]))
CORRECTED.sort(key=lambda f: (int(FIX_OF[f].split("-")[-1]), f))
_tm = re.search(r"^## Touched set and law guards\n(.*?)(?=^## )", FIXES, re.M | re.S)
if not _tm:
    fail("the R-BE-1/2 touched-set section is missing from batch-end-fixes.md")
_touched = _tm.group(1)
_set1 = find(r"^(\d+) failed, (\d+) passed in [\d.]+s \([\d:]+\)", _touched, "R-BE-1/2 touched set")
SET1_FAILED, SET1_PASSED = _set1.groups()
_last = find(r"^(\d+) passed in [\d.]+s \(([\d:]+)\)", FIXES, "R-BE-4..7 set", last=True)
SET2_PASSED = _last.group(1)
if "## R-BE-8" not in FIXES:
    fail("R-BE-8 is missing from batch-end-fixes.md")

_tr = find(r"trace_check: (\d+) US, (\d+) active requirements .*?CANON, (\d+) gap", text(HERE / "batch-end-trace-check.txt"),
           "trace_check", last=True)
TRACE_US, TRACE_REQS, TRACE_GAPS = _tr.groups()

CI = {m.group(1): m.groups()[1:] for m in re.finditer(
    r"\| suite \(3\.12, (\w+)-latest\) \| (\d+) failed, (\d+) passed, (\d+) skipped",
    text(B7 / B5_REL / "evidence" / "ci-windows-baseline.md"))}
if set(CI) != {"ubuntu", "windows"}:
    fail("CI baseline rows not found")

CAPS = sorted((HERE / "captures").glob("*.png"))


def git(*args: str) -> str:
    r = subprocess.run(("git", "-C", str(REPO)) + args, capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


HEAD = git("rev-parse", "--short", "HEAD")
MISSING = [ln.split(" ", 1) for ln in git("log", "--reverse", "--format=%h %s", f"HEAD..{INTEG}").splitlines()]


def mut_sum() -> tuple[int, int]:
    return sum(MUT[i]["killed"] for i in INCS), sum(MUT[i]["total"] for i in INCS)


# --------------------------------------------------------------------------- html helpers
LINKED: list[str] = []


def rel(path: str) -> str:
    """A path relative to the page; it must exist."""
    if not (B7 / path).resolve().is_file():
        fail(f"linked file missing: {path}")
    LINKED.append(path)
    return path


def link(path: str, label: str | None = None) -> str:
    return f'<a href="{rel(path)}"><code>{esc(label or path)}</code></a>'


def fig(path: str, cap: str) -> str:
    p = rel(path)
    return (f'<figure><a href="{p}"><img src="{p}" alt="{esc(re.sub("<[^>]+>", "", cap))}" loading="lazy"></a>'
            f"<figcaption>{cap}</figcaption></figure>")


def radio(name: str, opts, default: str = "sin decidir") -> str:
    out = []
    for v in list(opts) + [default]:
        chk = " checked" if v == default else ""
        out.append(f'<label><input type="radio" name="{name}" value="{esc(v)}"{chk}> {esc(v)}</label>')
    return "".join(out)


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items) -> str:
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def card(title: str, body: str) -> str:
    return f'<section class="card"><h2>{title}</h2>{body}</section>'


def m(inc: str) -> str:
    d = MUT[inc]
    return f"{d['killed']}/{d['total']}"


def sev(t: tuple[int, int, int]) -> str:
    return f"{t[0]} · {t[1]} · {t[2]}"


# --------------------------------------------------------------------------- the page
def build() -> str:
    k, t = mut_sum()
    c = "evidence/captures/"
    integ_missing = bool(MISSING)
    miss_list = ", ".join(f"<code>{esc(h)}</code>" for h, _ in MISSING)
    strip_fix = next((h for h, s in MISSING if "R-BE-2" in s), None)

    bluf = f"""<p class="bluf"><b>El lote 7 quedó construido, revisado y corregido en la rama
<code>feat/ux-a-batch7-stages</code> (<code>{HEAD}</code>), que lleva debajo los lotes 5 y 6.</b> Cada proyecto puede tener
etapas con fechas y estado, y cada tarea su etapa. Con <kbd>E</kbd> anotas en una línea lo que le pasa a una etapa:
bloqueos con responsable y fecha de seguimiento, notas, tareas y resoluciones. El gantt dibuja las etapas y, debajo, en el
mismo eje, la bitácora, los bloqueos abiertos y lo que viene. Al abrir, la app te avisa de los bloqueos sin seguimiento, y
en <kbd>R</kbd> muestras u ocultas las entradas. Mutantes: {k} de {t}. La batería completa corrió una vez sobre los lotes
5, 6 y 7: {PASSED} en verde y {FAILED} fallas; {len(PRE)} son las de siempre y las otras {len(CORRECTED)} ya se corrigieron
({FIX_IDS[0]} a {FIX_IDS[-1]}), pero la batería no se volvió a correr. Trazabilidad: {TRACE_GAPS} huecos en {TRACE_REQS}
requisitos de los tres lotes. <b>Necesito de ti:</b> tu visto bueno por incremento, el texto <code>no owner</code>, la prueba
en Windows y el push. No he hecho push."""
    if integ_missing:
        bluf += (f" <b>Antes del push:</b> a esta rama le faltan {len(MISSING)} commits de <code>{INTEG}</code> (la página "
                 "de los lotes 5 y 6 y dos correcciones de su cierre); hay que unirlos primero.")
    bluf += "</p>"

    what = card("Qué trae", ul([
        "<b>incG1 · etapas en el proyecto:</b> el formulario de proyecto (<kbd>P</kbd> → <kbd>e</kbd>) tiene la lista "
        "<code>Stages</code>. <kbd>alt+n</kbd> agrega una etapa y <kbd>alt+x</kbd> borra la resaltada (dentro de la lista, "
        "<kbd>n</kbd> y <kbd>x</kbd>). Debajo editas su nombre, inicio, fin y estado (<code>planned</code>, "
        "<code>active</code>, <code>done</code>). Sin etapas, esos campos se desactivan y dicen <code>alt+n adds a "
        "stage</code>, así nada de lo que escribas se pierde. Borrar una etapa deja sus tareas sin etapa. El directorio de "
        "personas gana el campo correo: se guarda y se muestra, y nunca se envía nada.",
        "<b>incG2 · bitácora con <kbd>E</kbd>:</b> sobre una etapa, una tarea o un bloqueo del gantt de etapas, <kbd>E</kbd> "
        "abre una línea: <code>[tipo:] texto [@responsable] [+interesado] [next &lt;día&gt;] [&lt;día&gt;]</code>. La línea "
        "vacía muestra qué va en cada campo, y cualquiera puede quedar en blanco. Tipos: <code>b:</code> bloqueo, "
        "<code>n:</code> nota, <code>t:</code> tarea, <code>r:</code> resuelto; sin tipo es nota. Un bloqueo sin "
        "<code>@responsable</code> se acepta y se marca sin responsable. Con un bloqueo seleccionado, <code>n:</code> es su "
        "seguimiento (responsable y próxima fecha) y <code>r:</code> lo resuelve. <code>+persona</code> agrega un interesado "
        "del directorio, con su correo. Antes de Enter, el eco dice qué se va a guardar; <kbd>u</kbd> lo deshace. Un nombre "
        f"que no está en el directorio se rechaza ahí mismo. Cada proyecto guarda hasta {LOG_CAP} entradas.",
        "<b>incG3 · el gantt con etapas (variante A):</b> en el gantt (<kbd>3</kbd>), un proyecto con etapas se dibuja "
        "etapa por etapa, cada una con sus tareas. Una etapa va en rojo mientras tiene un bloqueo abierto. Debajo, en el "
        "mismo eje de días: la banda <code>LOG</code> (cada entrada en su día), <code>OPEN ROADBLOCKS</code> (responsable, "
        "desde cuándo, próximo seguimiento y última nota; <code>NO FOLLOW-UP · Nd</code> en rojo invertido cuando el "
        "seguimiento venció sin nada escrito), <code>AHEAD</code> (lo que viene) y, con 45 filas o más, <code>THREAD</code> "
        "(la historia del bloqueo seleccionado). Las tareas sin etapa van al grupo <code>no stage</code>. <kbd>&lt;</kbd> y "
        "<kbd>&gt;</kbd> mueven la tarea seleccionada a la etapa anterior o siguiente, con un solo deshacer. El alcance es un "
        "proyecto (<kbd>F</kbd>), una etiqueta (<kbd>#</kbd>, sobre varios tableros) o todos. Un tablero sin etapas se ve "
        "exactamente como hoy.",
        "<b>incG4 · aviso al abrir y entradas en <kbd>R</kbd>:</b> al abrir, un aviso lista los bloqueos sin seguimiento de "
        "todos tus tableros activos, sin escribir nada en ellos (los proyectos archivados no cuentan). En la presentación "
        "(<kbd>R</kbd>) las entradas salen en un bloque <code>LOG</code>; <kbd>e</kbd> o <kbd>E</kbd> las oculta y las vuelve "
        "a mostrar, y el HTML de <kbd>x</kbd> sigue lo que ves. Las entradas de tareas que la presentación oculta no salen "
        "ni en el bloque ni en el HTML.",
    ]))

    shots = card(f"Capturas de la app real (§N§ de las {len(CAPS)} imágenes, casi todas a 194×29, tu media pantalla)",
        "<p class=\"note\">Tres tableros de prueba (Desarrollo, Comercial, Operación) con Portal Acme, App móvil y Soporte "
        "Acme, y la fecha fija del jueves 17 de diciembre. <b>Todas se tomaron antes de las correcciones del cierre</b> "
        "(<code>431ce11</code>). Por eso el formulario aplasta dos filas (R-BE-1), las líneas del aviso se doblan (R-BE-2) y "
        "aún se lee «sin responsable» y la pista en español (R-BE-5). Cada pie dice cuál le toca. Cada imagen enlaza a su "
        "tamaño completo.</p>"
        "<h3>incG1 · etapas en el proyecto</h3>"
        + fig(c + "stage-editor-196x62.png", "<b>196×62.</b> <kbd>P</kbd>, Portal Acme, <kbd>e</kbd>: la lista Stages con "
              "Descubrimiento, Diseño, Integración y Lanzamiento, y abajo la etapa resaltada: <code>Integración</code>, "
              "<code>2026-12-07</code>, <code>2026-12-23</code>, <code>active</code>. <b>Antes de R-BE-1:</b> las filas Team "
              "y Linked dates (bajo Due y bajo «board: no national holidays») salen como barras de una celda. Ya está "
              "corregido, con prueba primero: las filas conservan su alto.")
        + fig(c + "stage-editor-empty-194x29.png", "<b>194×29.</b> <kbd>p</kbd>, proyecto nuevo: la lista está vacía y los "
              "campos de etapa están desactivados con la pista <code>alt+n adds a stage</code>. La captura baja el "
              "formulario hasta aquí: al abrirlo, el editor de etapas queda debajo del borde y hay que bajar (queda en "
              "pendientes). <b>Antes de R-BE-1</b> (las mismas barras aplastadas).")
        + "<h3>incG2 · bitácora con <kbd>E</kbd></h3>"
        + fig(c + "entry-cues-194x29.png", "<kbd>E</kbd> sobre Integración: la línea vacía y, debajo, qué lleva cada campo "
              "(<code>b roadblock · n note · t task · r resolve — then what happened; @owner +stakeholder next "
              "&lt;day&gt;</code>). <b>Antes de R-BE-5:</b> la pista dice <code>b: el proveedor no entrega la API @maria next "
              "fri</code>; ahora dice <code>b: vendor won't deliver the API @maria next fri</code>.")
        + fig(c + "entry-roadblock-194x29.png", "Escrito <code>b: Acme no firma el contrato de SSO @ana +laura next fri</code>: "
              "antes de Enter el eco dice «roadblock … in Integración (Portal Acme) · owner Ana Ruiz · follow-up Fri Dec 18 · "
              "stakeholder Laura Méndez &lt;laura.mendez@acme.com&gt; · the stage turns blocked». Nada se ha guardado.")
        + fig(c + "entry-logged-194x29.png", "Enter: «Logged roadblock «Acme no firma el contrato de SSO» · Integración is "
              "blocked · u undo» en la línea de estado, y OPEN ROADBLOCKS pasa a 3 (el nuevo, <code>@ana</code>, «no "
              "follow-up yet +Laura Méndez»). Las tres filas vacías sobre el reloj son las que ocupaba la línea "
              "<kbd>E</kbd>; ver «Lo que tienes que saber».")
        + "<h3>incG3 · el gantt con etapas</h3>"
        + fig(c + "stage-gantt-196x62.png", "<b>196×62, todo el gantt de etapas.</b> Integración en rojo (bloqueo abierto), "
              "Descubrimiento y Diseño hechos, Lanzamiento por venir. Debajo: LOG en el mismo eje, OPEN ROADBLOCKS con "
              "<code>NO FOLLOW-UP · 2d</code> («was Dec 15»), AHEAD y, por tener más de 45 filas, el THREAD del bloqueo "
              "seleccionado con su interesado Jorge López y su correo.")
        + fig(c + "no-stage-group-194x29.png", "Pruebas de carga no tiene etapa: sale en el grupo <code>no stage</code>, al "
              "final de las etapas del proyecto, y se puede seleccionar.")
        + fig(c + "stage-move-forward-194x29.png", "<kbd>&gt;</kbd> sobre ella: «Pruebas de carga moved to Descubrimiento · "
              "u undo». A 194×29 las etapas hechas van plegadas, así que la tarea cuenta en el <code>3▸</code> de "
              "Descubrimiento y la selección queda en esa etapa.")
        + fig(c + "lens-stages-194x29.png", "<kbd>#</kbd> → <code>acme</code>: el gantt de etapas de dos tableros (Portal Acme "
              "en Desarrollo y Soporte Acme en Operación), con «2 blocked stages · 3 open roadblocks · 2 without follow-up».")
        + fig(c + "stage-gantt-80x24.png", "<b>80×24.</b> El mismo gantt, comprimido. La barra de teclas termina en "
              "<code>H +2</code>: para que quepa <kbd>E</kbd>, soltó <kbd>↓</kbd> <kbd>↑</kbd>, que siguen funcionando.")
        + "<h3>incG4 · aviso al abrir y entradas en <kbd>R</kbd></h3>"
        + fig(c + "start-notice-194x29.png", "Al abrir: «3 roadblocks without follow-up», dos de Desarrollo y el de VPN de "
              "Operación, y «3 opens the gantt · # every board shows them all». <b>Antes de R-BE-2 y R-BE-5:</b> cada línea "
              "se dobla y su <code>…</code> cae solo en otra fila, y el segundo dice «sin responsable». Ya está corregido: las "
              "líneas se cortan al ancho que de verdad pinta el aviso, y dice <code>no owner</code>.")
        + fig(c + "start-notice-80x24.png", "<b>80×24.</b> El mismo aviso, antes de R-BE-2: las líneas se doblan.")
        + fig(c + "present-entries-shown-194x29.png", "<kbd>R</kbd>: la vista 1 de Portal Acme con el bloque LOG (cinco "
              "entradas por fecha y «… +7 more entries»). La barra ofrece <code>e entries</code> y <code>x export</code>.")
        + fig(c + "present-entries-hidden-194x29.png", "<kbd>R</kbd> y luego <kbd>e</kbd>: sin bloque LOG; el resto sube. No "
              "cambia nada del archivo del tablero."))
    shots = shots.replace("§N§", str(shots.count("<figure>")), 1)

    rows = "".join(
        f"<tr><th>{i}</th><td>{m(i)}" + (f" ({len(MUT[i]['equiv'])} equivalente{'s' if len(MUT[i]['equiv']) > 1 else ''}"
                                          " rehecho" + ("s" if len(MUT[i]['equiv']) > 1 else "") + ")" if MUT[i]["equiv"] else "")
        + f"</td><td>{sev(E3[i])}</td><td>{sev(E5[i])}</td><td>+{CANON_PER[i]}</td></tr>" for i in INCS)
    pre_names = "TC-2409, la del gancho de git (no está instalado aquí) y AT-4656"
    corrected = ", ".join(f"{node_label(f)} ({FIX_OF[f]})" for f in CORRECTED)
    figures = card("Las cifras", f"""<table><thead><tr><th></th><th>Mutantes muertos</th>
<th>Revisión de diseño (E3): bloq. · may. · men.</th><th>Revisión final (E5): bloq. · may. · men.</th>
<th>Filas al canon</th></tr></thead><tbody>{rows}
<tr><th>Lote 7</th><td>{k}/{t}</td><td>{sev(tuple(sum(E3[i][j] for i in INCS) for j in range(3)))}</td>
<td>{sev(tuple(sum(E5[i][j] for i in INCS) for j in range(3)))}</td><td>+{CANON_ADDED}, {CANON_AMENDED} enmendadas</td></tr>
</tbody></table>
<p class="note">Los mutantes cuentan después de las re-corridas dictaminadas; la primera pasada queda en cada transcripción
(G1 {MUT['incG1']['first']}, G2 {MUT['incG2']['first']}, G3 {MUT['incG3']['first']}, G4 {MUT['incG4']['first']}). Un
«equivalente» es un mutante que no cambiaba el comportamiento; se rehízo uno que sí lo cambia, y murió. Todo bloqueante y
mayor se corrigió con la prueba primero; los menores van a pendientes.</p>"""
        + ul([
            f"<b>Batería completa, una vez, sobre los lotes 5, 6 y 7</b> ({link('evidence/full-suite-batch7-first.txt')}, en "
            f"<code>{SUITE_TREE}</code>): {PASSED} en verde, {FAILED} fallas, {SKIPPED} omitidas, en {DURATION}. Las de "
            f"siempre: {pre_names}. Las otras {len(CORRECTED)}: {corrected}.",
            f"<b>Correcciones del cierre</b> ({link('evidence/batch-end-fixes.md')}): R-BE-1 y R-BE-2 salieron de las capturas "
            "(el formulario y el aviso, código, prueba primero). R-BE-3 a R-BE-7 son las fallas de la batería: R-BE-3 y R-BE-4, "
            "una guarda de pruebas que veía «tag» dentro de «stage»; R-BE-5, el texto en inglés; R-BE-6, la barra a 80 "
            "columnas; R-BE-7, las marcas de hito del gantt de etapas, que ahora pasan por el mismo asiento que el resto. "
            "R-BE-8 vino después de R-BE-5: el THREAD dice <code>opened · no owner</code>.",
            f"<b>Después de corregir</b> corrieron solo los archivos tocados y las guardas: {SET1_PASSED} en verde y "
            f"{SET1_FAILED} fallas tras R-BE-1 y R-BE-2 (las dos de AT-5608, que R-BE-3 corrigió después), y {SET2_PASSED} en "
            "verde tras R-BE-4 a R-BE-7. <b>La batería completa no se volvió a correr</b> (tu regla); el CI la corre con el "
            "push.",
            f"<b>Trazabilidad</b> ({link('evidence/batch-end-trace-check.txt')}): {TRACE_GAPS} huecos en {TRACE_REQS} "
            f"requisitos de {TRACE_US} historias de los tres lotes, con las pasadas correctivas y el canon.",
            f"<b>Canon</b> ({link('evidence/batch-end-canon-report.md')}): +{CANON_ADDED} filas, {CANON_AMENDED} enmendadas, "
            f"{CANON_SUPERSEDED} reemplazadas. Al cierre se sincronizó: LLR-5704.8 nueva (R-BE-1), {len(OWNER_ROWS)} filas "
            "pasan a <code>no owner</code> y LLR-2604.2 nombra los tres sitios de hito del gantt de etapas."
            + ("" if LLR_5721_5_SYNCED else " LLR-5721.5 quedó sin enmendar (sigue diciendo <code>◆</code>); va a pendientes."),
            f"<b>Código contra diseño (E2)</b> ({link('evidence/batch-end-e2-extraction.md')}): {E2_DRIFT} desvíos; "
            f"{E2_FINDINGS} hallazgos clasificados (notación, firmas previas, nombres) y {E2_DELTAS} cambios que pidieron "
            "las correcciones de E5, cada uno con su prueba.",
            f"<b>CI de Windows, línea base</b> ({link(B5_REL + '/evidence/ci-windows-baseline.md')}, en <code>main</code> "
            f"antes de estos lotes): Linux {CI['ubuntu'][0]} fallas y {CI['ubuntu'][1]} en verde; Windows "
            f"{CI['windows'][0]} fallas (AT-2601 ×2) y {CI['windows'][1]} en verde. Esta rama aún no pasa por el CI.",
        ]))

    integ_item = (
        f"<b>La página de los lotes 5 y 6 sigue esperando tus decisiones</b> (la fila de la línea de estado, "
        "<code>Week+</code>/<code>Week−</code> y Carriles). ")
    if integ_missing:
        integ_item += (
            f"Esta rama tiene el código de los tres lotes, pero <b>no los últimos {len(MISSING)} commits de "
            f"<code>{INTEG}</code></b> ({miss_list}): la página y los registros de los lotes 5 y 6 y dos correcciones de su "
            "cierre (el texto gris sobre turquesa del chip de la lente presentada y las filas que la tira dejaba vacías al "
            f"cerrarse). Hay que unir <code>{INTEG}</code> a esta rama antes del push; entonces el push de esta rama cubre "
            "5, 6 y 7. No lo hice: cambia el estado de git y no me tocaba.")
    else:
        integ_item += "Esta rama contiene los tres lotes, así que el push de esta rama cubre 5, 6 y 7."
    blank_item = (
        "<b>Visto en una captura al armar esta página, sin prueba:</b> después de Enter, la línea <kbd>E</kbd> deja tres "
        "filas vacías sobre el reloj (la tercera captura de incG2). ")
    blank_item += (f"Parece el defecto de la tira del lote 6 que se corrigió en <code>{strip_fix}</code>, uno de los "
                   "commits que faltan aquí; al unir las ramas habrá que verlo de nuevo." if strip_fix else
                   "Parece el defecto de la tira del lote 6 ya corregido en esta rama; las capturas son anteriores.")
    know = card("Lo que tienes que saber", ol([
        "<b>Tu «sin responsable» se pinta en inglés: <code>no owner</code>.</b> La interfaz es en inglés por una ley de "
        "pruebas (TC-206), y la batería lo encontró en cinco lugares: el aviso al abrir, el eco, la línea de estado, OPEN "
        "ROADBLOCKS con el THREAD y la presentación (R-BE-5). La pista de la línea <kbd>E</kbd> también pasó a inglés. Tus "
        "palabras en español (<code>bloqueo:</code>, <code>nota:</code>, <code>tarea:</code>, <code>resuelto:</code>) se "
        "siguen aceptando al escribir. Si prefieres otro texto, márcalo abajo.",
        "<b>Solo cuentan las palabras de tipo exactas:</b> <code>b</code>, <code>n</code>, <code>t</code>, <code>r</code> o la "
        "palabra completa en español o en inglés, con <code>:</code>. <code>Re: llamada</code> es una nota y no resuelve el "
        "bloqueo; <code>No: hay acuerdo</code> es una nota que conserva el «No». Antes, <code>Re:</code> resolvía un bloqueo "
        "sin querer (R-E5-4).",
        "<b>En la lente (<kbd>#</kbd>), <kbd>E</kbd> se rechaza siempre;</b> <kbd>d</kbd>, <kbd>w</kbd>, <kbd>W</kbd>, "
        "<kbd>&lt;</kbd> y <kbd>&gt;</kbd> se rechazan sobre las filas de otro tablero. Para anotar, sal con <kbd>esc</kbd> o "
        "abre la fila en su tablero con <kbd>↵</kbd>.",
        "<b>A 80 columnas la barra de teclas suelta <kbd>↓</kbd> <kbd>↑</kbd></b> por la nueva <kbd>E</kbd> (termina en "
        "<code>+2</code>; las flechas funcionan igual). A 118 columnas, la capa «more» del gantt manda <kbd>C</kbd>, "
        "<kbd>W</kbd> y <kbd>m</kbd> al contador <code>+N</code>. A tu ancho se ven todas, pero <code>4 Kanban  5 Focus</code> "
        "se acortan a <code>4  5</code>.",
        f"<b>Con 500 bloqueos abiertos en un proyecto, el gantt tarda unos {PERF_MS} ms por cuadro</b> (el tablero de prueba, "
        f"unos {PERF_FIX} ms). Queda en pendientes.",
        "<b>MiniMax se quedó sin saldo a mitad del lote.</b> Redactó los requisitos, los grafos y las revisiones de diseño; "
        "desde las correcciones de esas revisiones hasta el cierre, el trabajo lo hicieron subagentes de Claude, con Opus 5.5 "
        "de conductor.",
        integ_item,
        "<b>El HTML de <kbd>x</kbd> lleva la bitácora por omisión,</b> como decidiste (entradas visibles al abrir "
        "<kbd>R</kbd>). Si lo vas a compartir con un cliente, pulsa <kbd>e</kbd> antes de <kbd>x</kbd>: así quedan fuera los "
        "bloqueos, los responsables y los <code>NO FOLLOW-UP</code>.",
        blank_item,
    ]))

    windows = card("Prueba en Windows (Windows Terminal, unos 15 minutos, después del push)", ol([
        "<code>git fetch</code> y <code>git checkout feat/ux-a-batch7-stages</code>; abre <code>taskboard</code>. Si "
        "prefieres, usa un tablero de prueba.",
        "<kbd>P</kbd>, elige un proyecto y <kbd>e</kbd>. En Stages, <kbd>alt+n</kbd> agrega una etapa: escribe su nombre, "
        "inicio y fin. Agrega otra. <kbd>alt+s</kbd> guarda.",
        "En el gantt (<kbd>3</kbd>), enfoca el proyecto con <kbd>F</kbd> y mira sus etapas; las tareas sin etapa salen en "
        "<code>no stage</code>.",
        "Sobre una tarea de <code>no stage</code>, <kbd>&gt;</kbd> la pasa a la primera etapa; otra vez <kbd>&gt;</kbd>, a la "
        "segunda, y <kbd>&lt;</kbd> la regresa a la primera (en la primera, <kbd>&lt;</kbd> se rechaza con un mensaje). "
        "<kbd>u</kbd> deshace cada paso. En el teclado latinoamericano, <kbd>&lt;</kbd> y <kbd>&gt;</kbd> deberían estar en la tecla junto a la Z "
        "(<kbd>&gt;</kbd> con Shift); no lo probé en Windows.",
        "Sobre una etapa, <kbd>E</kbd>, escribe <code>b: proveedor no entrega @alguien next fri</code> (con alguien de tu "
        "directorio de personas) y Enter: la etapa se pone roja y el bloqueo sale en OPEN ROADBLOCKS.",
        "Baja con <kbd>↓</kbd> hasta el bloqueo, <kbd>E</kbd>, <code>n: llamé, responde mañana</code> y Enter: queda como su "
        "seguimiento.",
        "Sobre el bloqueo, <kbd>E</kbd>, <code>r: entregó</code> y Enter: se resuelve y sale de OPEN ROADBLOCKS (la etapa deja "
        "el rojo si no le queda otro bloqueo abierto). <kbd>u</kbd> deshace.",
        "<kbd>R</kbd>: la presentación muestra el bloque LOG. <kbd>e</kbd> lo oculta y lo vuelve a mostrar. <kbd>x</kbd> "
        "exporta el HTML: ábrelo y revisa que siga lo que veías.",
        "Con un bloqueo cuyo seguimiento ya venció sin nada escrito después (por ejemplo, uno de prueba con <code>next</code> "
        "de mañana, revisado pasado mañana), cierra y abre la app: el aviso lo lista.",
        "Copia dos líneas de texto en otra app, abre la línea con <kbd>E</kbd> y pégalas (si Windows Terminal avisa que "
        "pegas varias líneas, acepta): deben quedar en una sola línea.",
        "Si algo falla, anota el número del paso en las notas de abajo.",
    ]))

    incs = [("g1", "incG1 · etapas en el proyecto"), ("g2", "incG2 · bitácora con E"),
            ("g3", "incG3 · el gantt con etapas"), ("g4", "incG4 · aviso al abrir y entradas en R")]
    fields = "".join(f"<fieldset><legend>{esc(label)}</legend>{radio(key, ['Aprobado', 'Objeción (notas)'])}</fieldset>"
                     for key, label in incs)
    push_note = (f'<p class="note">Si eliges un push: antes hay que unir <code>{INTEG}</code> a esta rama (le faltan '
                 f"{len(MISSING)} commits, ver «Lo que tienes que saber»).</p>" if integ_missing else "")
    form = f"""<section class="card"><h2>Tu decisión</h2><form id="f">{fields}
<fieldset><legend>no owner en inglés</legend>{radio('owner', ['de acuerdo', 'prefiero otro texto (notas)'])}</fieldset>
<fieldset><legend>Prueba en Windows</legend>{radio('win', ['funcionó', 'algo falló (notas)', 'aún no'])}</fieldset>
<fieldset><legend>Push</legend>{radio('push', ['push de la rama del lote 7 (incluye 5 y 6) y merge a main', 'solo push de la rama (pruebo en Windows antes)', 'todavía no'])}{push_note}</fieldset>
<label class="notes">Notas<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" class="primary" id="exp">Exportar respuestas</button> <span id="msg"></span></p>
<textarea id="out" rows="8" hidden></textarea></form></section>"""

    keys = [[k, label.split(" · ")[0]] for k, label in incs] + [
        ["owner", "no owner"], ["win", "prueba Windows"], ["push", "push"]]
    keys_js = ",".join(f"['{k}','{esc(v)}']" for k, v in keys)
    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[""" + keys_js + """];
 var o={round:'""" + ROUND + """',batch:'""" + ROUND + """'};var lines=['REVISION """ + ROUND + """'];
 keys.forEach(function(k){o[k[0]]=val(k[0]);lines.push(k[1]+': '+val(k[0]))});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""
    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}h3{font-size:1.05rem;color:#c5ccd3;margin:1rem 0 .3rem}
a{color:#7cc4fa}.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
.note{color:#9aa4af;font-size:.95rem}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
kbd{border:1px solid #3a434e;border-radius:3px;padding:0 .25rem;background:#1d232b}
figure{margin:1rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #2a313a;padding:.35rem .5rem;text-align:left;vertical-align:top}
thead th{background:#1d232b}tbody th{color:#c5ccd3;font-weight:600;width:14%}
li{margin:.35rem 0}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""
    body = ("<h1>Lote 7 · etapas de proyecto y bitácora de entradas</h1>" + bluf + what + shots + figures + know
            + windows + form)
    return (f"<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content=\"width=device-width\">"
            f"<title>Revisión · lote 7</title>{css}<body>{body}{script}</body></html>")


def check_links(page: str) -> None:
    """Every src/href of the page is relative and names a file that exists."""
    for target in re.findall(r'(?:src|href)="([^"]+)"', page):
        if re.match(r"[a-z]+:|/", target):
            fail(f"non-relative link {target}")
        if not (B7 / target).resolve().is_file():
            fail(f"page links a missing file: {target}")


if __name__ == "__main__":
    page = build()
    check_links(page)
    out = B7 / "review.html"
    out.write_text(page, encoding="utf-8")
    print(out)
    print(f"linked files: {len(set(LINKED))}, all present")
    for i in INCS:
        d = MUT[i]
        print(f"{i}: mutants {d['killed']}/{d['total']} (first {d['first']}, survivors {d['survivors']}, "
              f"unresolved {d['still']}, equivalent {d['equiv']}); E3 {E3[i]} E5 {E5[i]}; canon +{CANON_PER[i]}")
    print(f"suite on {SUITE_TREE}: {PASSED} passed, {FAILED} failed ({len(PRE)} pre-existing), {SKIPPED} skipped, {DURATION}")
    for f, r in FIX_OF.items():
        print(f"  corrected {f} -> {r}")
    print(f"fix runs: {SET1_PASSED} passed/{SET1_FAILED} failed; {SET2_PASSED} passed")
    print(f"trace: {TRACE_US} US, {TRACE_REQS} reqs, {TRACE_GAPS} gaps; canon +{CANON_ADDED}/{CANON_AMENDED} amended, "
          f"{len(OWNER_ROWS)} no-owner rows synced, LLR-5721.5 synced: {LLR_5721_5_SYNCED}")
    print(f"E2: {E2_FINDINGS} findings, {E2_DRIFT} drift, {E2_DELTAS} E5-era deltas; perf {PERF_MS} ms; captures {len(CAPS)}")
    print(f"missing from {INTEG}: {MISSING}")
