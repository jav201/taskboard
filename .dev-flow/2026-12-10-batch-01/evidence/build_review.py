"""Build the owner's review page for batch 2026-12-10-batch-01 (Spanish, one file).

Run from the repository root:
    .venv/bin/python .dev-flow/2026-12-10-batch-01/evidence/build_review.py
Images are the real-app captures of each increment, re-encoded as WebP and inlined.
"""
from __future__ import annotations

import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

BATCH = Path(__file__).resolve().parents[1]
OUT = BATCH / "review.html"
FACTS = json.loads((BATCH / "evidence" / "review-facts.json").read_text(encoding="utf-8"))

CAPTURES = [
    ("incB1/evidence/captures/incB1-kanban-118x30.png",
     "incB1 · kanban a 118 columnas: la banda conserva sus datos; el «ends» cede primero cuando no cabe."),
    ("incB3/evidence/captures/incB3-toast-196x62.png",
     "incB3 · gantt a 196×62: «ends Jan 11 · 4 wd spare», el mensaje «due Jan 11 (+1 wd)» y el aviso de días hábiles."),
    ("incB4/evidence/captures/incB4-gantt-196x62.png",
     "incB4 · gantt a 196×62: feriados de México y EE. UU. sombreados como fin de semana (25 dic, 1 ene, 18 ene, 1 feb, 15 feb) y el aviso con los países."),
]


def img(rel: str) -> str:
    im = Image.open(BATCH / rel).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=72, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def esc(s: str) -> str:
    return html.escape(s, quote=True)


MOCK_B5_A = """┌ Calendar · Board «Trabajo» ───────────────────────────────┐
│ Working days  Mon Tue Wed Thu Fri                          │
│                                                            │
│ National holidays                                          │
│   [x] Mexico          [x] United States                    │
│   [ ] Germany         [ ] India        [ ] Czech Republic  │
│                                                            │
│ Own days off          Jan 28 2027  ×                       │
│ Not a day off         Feb 1 2027   ×   (Mexico)            │
│ Add a date  › fri__________          a add · d drop        │
│                                                            │
│ Next off: Dec 25 · Jan 1 · Jan 18 · Jan 28 · Feb 15        │
│                                  alt+s save · esc cancel   │
└────────────────────────────────────────────────────────────┘"""

MOCK_B5_B = """ SETUP ─────────────────────────────────────────────────────
  Board          Trabajo
  Clocks         Mexico City · New York
▸ Calendar       Mon–Fri · Mexico + United States · 1 own · 1 not off
                 ↵ edit
  People         4
  Marks          3 classes"""

MOCK_B6_A = """ GANTT                 Dec 14        21        28   Jan 4
 ▾ Client A portal     ─────●───────────────┤──◆ ends Jan 8
   MX Design system      ▬▬▬▬▬○
   IN Build API            ▬▬▬▬▬▬▬▬▬▬▒▒▬▬○        ← its row shades India's days off
   DE QA pass                        ▬▬▬▒▒▒▬○     ← and this one Germany's
   ·  Launch                                 ◆"""

MOCK_B6_B = """ GANTT                 Dec 14        21        28   Jan 4
 ▾ Client A portal     ─────●───────────────┤──◆ ends Jan 8
   Design system         ▬▬▬▬▬○
   Build API  IN           ▬▬▬▬▬▬▬▬▬▬▬▬▬▬○
   QA pass    DE                     ▬▬▬▬▬▬▬○
   Launch                                    ◆
   (only the board's days off are shaded, for every row)"""

MOCK_B6_DIALOG = """ Task ─ Build API ──────────────────────────────
  Project   Client A portal      Phase  Doing
  Start     fri                  Due    +2w
  Team      India ▾   (project default: Board — Mexico + United States)
            Board · Mexico · United States · Germany · India · Czech Republic"""


def section(title: str, body: str, klass: str = "card") -> str:
    return f'<section class="{klass}"><h2>{esc(title)}</h2>{body}</section>'


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def radio(name: str, opts, default: str = "sin decidir") -> str:
    out = []
    for v in list(opts) + [default]:
        chk = " checked" if v == default else ""
        out.append(f'<label><input type="radio" name="{name}" value="{esc(v)}"{chk}> {esc(v)}</label>')
    return "".join(out)


def build() -> str:
    f = FACTS
    caps = "".join(f'<figure><img src="{img(p)}" alt="{esc(c)}"><figcaption>{esc(c)}</figcaption></figure>'
                   for p, c in CAPTURES)
    head = f"""<header><h1>Lote 2 · el calendario</h1>
<p class="bluf"><strong>Los cuatro incrementos están validados en la rama <code>feat/ux-a-batch2</code> y no se han subido.</strong>
Suite completa: {esc(f['suite'])}. Mutantes: {esc(f['mutants'])}. Trazabilidad: {esc(f['trace'])}.
Necesito tu decisión al final: aprobar cada incremento, confirmar seis interpretaciones, elegir en la ronda de prototipo del lote siguiente y autorizar el push.</p></header>"""

    changes = ul([
        "<b>incB1 · tus dos ajustes de las bandas.</b> En ventanas angostas el <code>ends</code> es lo primero que se recorta; "
        "el kanban ya no repite la fecha límite cuando el fin cae en ella. A 196 y 194 columnas no cambia nada.",
        "<b>incB2 · fechas escritas.</b> En los diálogos de tarea y proyecto puedes escribir <code>fri</code>, <code>friday</code>, "
        "<code>+3d</code>, <code>+2w</code>, <code>jan 11</code>, <code>11 jan</code>, <code>eom</code>, <code>today</code>, "
        "<code>tomorrow</code> o <code>YYYY-MM-DD</code>. Lo demás se rechaza en el lugar con un aviso que enseña las formas.",
        "<b>incB3 · días hábiles.</b> <kbd>+</kbd>/<kbd>-</kbd> mueven al siguiente/anterior día hábil; la cascada mueve las "
        "dependientes en días hábiles y nunca a sábado o domingo; la holgura dice <code>N wd spare</code>; el mensaje de "
        "movimiento dice <code>(+1 wd)</code> y <code>+N wd past ◆</code>. Un aviso único al abrir cada tablero.",
        "<b>incB4 · feriados por tablero.</b> México y EE. UU. por defecto; Alemania, India y República Checa se activan en el "
        "archivo del tablero (el diálogo llega en el lote 3). Los feriados se sombrean en el gantt y cuentan como no hábiles.",
    ])

    know = ul([
        "<b>«El fin al final» lo leí como prioridad de recorte, no como posición.</b> El <code>ends</code> se queda donde lo "
        "aprobaste y es lo primero que se quita cuando la banda no cabe.",
        "<b>La fecha límite repetida se quita salvo si ya venció.</b> <code>project 3d late</code> (en rojo) se conserva porque "
        "«on the due» no dice que ya pasó.",
        "<b>Fechas escritas con la gramática del prototipo que aprobaste.</b> <code>jan 11</code> es el próximo 11 de enero a partir "
        "de hoy: <code>dec 1</code> escrito el 9 de diciembre da el 1 de diciembre del próximo año. Para una fecha pasada, escríbela completa.",
        "<b>Contadores en días de calendario.</b> <code>due +12d</code>, <code>3d late</code> y <code>done 4d ago</code> miden "
        "tiempo transcurrido y no cambian. Los traslapes que ves en pantalla tampoco. Consecuencia: en modo empuje, dos tareas ya "
        "traslapadas pueden mostrar un traslape mayor en días de calendario al cruzar un fin de semana, aunque en días hábiles sea el mismo.",
        "<b>Un sábado que tú escribes se respeta.</b> Solo los movimientos calculados (teclas y cascada) evitan fines de semana y feriados.",
        "<b>El aviso nombra los países completos</b> («Mexico and United States») porque una prueba guardiana del repo prohíbe "
        "la segunda persona y leía «US» como «us».",
    ])

    minor = ul([
        "El límite de espacio vacío del gantt pasó de 29.5 % a 29.6 %: la unidad « wd» ocupa dos celdas más que «d» (probado).",
        "Si la librería <code>holidays</code> no carga, el tablero cuenta solo fines de semana y avisa una vez: "
        "«Holidays are off: the holidays package could not be loaded».",
        "Para activar Alemania en un tablero hoy: en su <code>board.json</code>, "
        "<code>\"calendar\": {\"weekend\": [5, 6], \"countries\": [\"MX\", \"US\", \"DE\"]}</code>.",
        "Dependencia nueva en <code>pyproject.toml</code> y <code>requirements.txt</code>: <code>holidays&gt;=0.110</code> "
        "(trae <code>python-dateutil</code>).",
    ])

    tests = ul([
        f"Suite completa en Linux: {esc(f['suite'])}. Las que fallan son las mismas que fallan antes del lote en esta máquina "
        f"({esc(f['preexisting'])}).",
        f"Mutantes: {esc(f['mutants'])} — cada prueba nueva falla si se rompe la regla que dice cuidar.",
        "Revisiones E3 y E5 por incremento: 7 hallazgos MAJOR corregidos dentro del lote, la prueba primero; 0 bloqueantes abiertos.",
        f"Trazabilidad historia → requisito → prueba → código: {esc(f['trace'])}. Canon: {esc(f['canon'])}.",
    ])

    backlog = ul([esc(b) for b in f["backlog"]])

    proto = f"""<p>El lote siguiente (incB5 y incB6) cambia pantallas, así que la ronda de prototipo va aquí. Son maquetas de texto, no la app.</p>
<h3>P1 · ¿Dónde se eligen los feriados y las fechas propias de un tablero?</h3>
<div class="mocks"><div><h4>A · un diálogo «Calendar» desde Boards (<kbd>B</kbd>) — recomendado</h4><pre>{esc(MOCK_B5_A)}</pre></div>
<div><h4>B · una sección en Setup (<kbd>0</kbd>)</h4><pre>{esc(MOCK_B5_B)}</pre></div></div>
<h3>P2 · ¿Cómo se ve en el gantt un paso que sigue el calendario de otro país?</h3>
<div class="mocks"><div><h4>A · código del país antes del título y sus feriados sombreados solo en su fila — recomendado</h4><pre>{esc(MOCK_B6_A)}</pre></div>
<div><h4>B · solo el código, sombreado general del tablero</h4><pre>{esc(MOCK_B6_B)}</pre></div></div>
<h3>El campo en el diálogo de tarea (igual en ambas)</h3><pre>{esc(MOCK_B6_DIALOG)}</pre>
<h3>P3 · Cascada entre pasos de países distintos</h3>
<p>Lo que ya quedó preparado en este lote: cada dependiente se mueve con <b>su propio</b> calendario (si «Build API» es de India y
espera a un paso de México, se recorre según los días hábiles de India). ¿Confirmas?</p>"""

    form = f"""<form id="f">
<fieldset><legend>incB1 · ajustes de las bandas</legend>{radio('b1', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incB2 · fechas escritas</legend>{radio('b2', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incB3 · días hábiles</legend>{radio('b3', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incB4 · feriados por tablero</legend>{radio('b4', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>«El fin al final» como prioridad de recorte (no posición)</legend>{radio('i1', ['sí, así', 'no, muévelo al final'])}</fieldset>
<fieldset><legend>Conservar «project Nd late» cuando ya venció</legend>{radio('i2', ['sí', 'no, quítalo también'])}</fieldset>
<fieldset><legend><code>dec 1</code> escrito el 9 dic = próximo año (gramática del prototipo)</legend>{radio('i3', ['sí, así', 'no, la fecha más cercana'])}</fieldset>
<fieldset><legend>Contadores (due +Nd, Nd late, ago) en días de calendario</legend>{radio('i4', ['sí, así', 'no, en días hábiles también'])}</fieldset>
<fieldset><legend>P1 · dónde se eligen los feriados</legend>{radio('p1', ['A · diálogo desde Boards', 'B · sección en Setup'])}</fieldset>
<fieldset><legend>P2 · un paso de otro país en el gantt</legend>{radio('p2', ['A · código + sus feriados en su fila', 'B · solo el código'])}</fieldset>
<fieldset><legend>P3 · la dependiente se mueve con su propio calendario</legend>{radio('p3', ['sí', 'no, con el del paso del que depende'])}</fieldset>
<fieldset><legend>Push de la rama y merge a main</legend>{radio('push', ['sí', 'no'])}</fieldset>
<label class="notes">Notas generales<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" id="exp" class="primary">Exportar respuestas</button> <span id="msg" role="status"></span></p>
<textarea id="out" readonly hidden></textarea></form>"""

    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[['b1','incB1'],['b2','incB2'],['b3','incB3'],['b4','incB4'],['i1','fin como prioridad'],['i2','conservar late'],
  ['i3','dec 1 proximo anio'],['i4','contadores en calendario'],['p1','P1 donde se eligen'],['p2','P2 gantt'],['p3','P3 cascada'],['push','push y merge']];
 var o={batch:'2026-12-10-batch-01'};var lines=['REVISION 2026-12-10-batch-01'];
 keys.forEach(function(k){o[k[0]]=val(k[0]);lines.push(k[1]+': '+val(k[0]))});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o,null,2);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""

    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.2rem;margin-top:0}h3{font-size:1.05rem;margin-bottom:.3rem}h4{font-size:.95rem;margin:.2rem 0}
.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
code,kbd,pre{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
pre{background:#0b0d10;border:1px solid #2a313a;padding:.6rem;overflow:auto;font-size:13px;line-height:1.25}
figure{margin:1rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
.mocks{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:800px){.mocks{grid-template-columns:1fr}}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""

    body = (head + section("Qué cambia", changes) + section("Capturas de la app real", caps)
            + section("Lo que debes saber (confírmalo abajo)", know) + section("Detalles menores", minor)
            + section("Cómo quedó verificado", tests) + section("Pendiente (no entra en este lote)", backlog)
            + section("Ronda de prototipo del lote siguiente (incB5, incB6)", proto)
            + section("Tu decisión", form))
    return ("<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<title>Lote 2 · calendario · revisión</title>" + css + "</head><body>" + body + script + "</body></html>")


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(OUT, OUT.stat().st_size, "bytes")
