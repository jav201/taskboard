"""Builds the owner's review page of batch 2026-12-11-batch-01 (the calendar, finished).

    python .dev-flow/2026-12-11-batch-01/evidence/build_review.py   -> ../review.html
The frames are the real-app captures in evidence/captures/ (capture_batch3.py), linked relatively.
"""
from __future__ import annotations

import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATCH = "2026-12-11-batch-01"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def fig(name: str, cap: str) -> str:
    rel = f"evidence/captures/{name}"
    return (f'<figure><a href="{rel}"><img src="{rel}" alt="{esc(cap)}"></a>'
            f"<figcaption>{esc(cap)}</figcaption></figure>")


def radio(name: str, opts, default: str = "sin decidir") -> str:
    out = []
    for v in list(opts) + [default]:
        chk = " checked" if v == default else ""
        out.append(f'<label><input type="radio" name="{name}" value="{esc(v)}"{chk}> {esc(v)}</label>')
    return "".join(out)


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def card(title: str, body: str) -> str:
    return f'<section class="card"><h2>{title}</h2>{body}</section>'


def build() -> str:
    bluf = """<p class="bluf"><b>El calendario quedó terminado y probado:</b> sección de calendario en Setup, contadores en días
de calendario o hábiles (<code>wd</code>), y país por paso en los diálogos y el gantt. Suite completa: 4,675 en verde y solo las 5
fallas de siempre; mutantes 79/79; trazabilidad 0 huecos en 102 requisitos. <b>Un cambio contra la maqueta aprobada</b> (dónde va
«Team» en el diálogo de tarea) necesita tu visto bueno. No he hecho push.</p>"""

    what = card("Qué trae", ul([
        "<b>incC1 · calendario en Setup (<kbd>0</kbd>, cuarta sección):</b> los cinco países con on/off, tus días libres propios y "
        "los feriados que tu equipo trabaja, con la vista previa <code>next off:</code>. Se edita en el borrador de Setup: "
        "<kbd>ctrl+s</kbd> guarda, <kbd>esc</kbd> descarta. Las fechas se escriben con las mismas palabras que los diálogos.",
        "<b>incC2 · contadores:</b> un renglón en esa sección elige calendario (por defecto), días hábiles, o días hábiles sin feriados. "
        "Todos los contadores de las vistas (kanban, agenda, gantt, mapa de cadenas, presentación, carriles) lo siguen y escriben "
        "<code>wd</code> en modo hábil. Los reportes siguen en días de calendario, como confirmaste.",
        "<b>incC3 · país por paso:</b> «Team» en el diálogo de tarea y de proyecto; la tarea sigue su país, si no el del proyecto, "
        "si no el del tablero. En el gantt, el código antes del título y sus feriados en su propia fila; <kbd>+</kbd>/<kbd>-</kbd> y la "
        "cascada usan el calendario de cada paso.",
    ]))

    shots = card("Capturas de la app real (fecha fija: viernes 11 dic 2026)",
                 fig("setup-calendar-196x62.png", "Setup · la sección de calendario, con un día propio (Jan 28) y un feriado trabajado (Feb 1, Mexico); contadores en «working days, holidays off»")
                 + fig("kanban-wd-196x62.png", "Kanban en días hábiles sin feriados: +Nwd, ·Nwd, -Nwd, «in Nwd». Ojo: la misma fecha (Jan 29) cuenta +33wd en «Build API» (India) e «in 31wd» en el hito (el tablero: MX+US y tu día propio del 28) — cada paso cuenta con su calendario")
                 + fig("kanban-calendar-196x62.png", "El mismo kanban en días de calendario (el valor por defecto): las pruebas comprueban que este modo pinta exactamente lo mismo que antes del lote")
                 + fig("gantt-countries-196x62.png", "Gantt: «DE QA pass», «IN Build API», y Data platform hereda IN de su proyecto; cada fila sombrea los días libres de su país")
                 + fig("task-dialog-team-196x62.png", "Diálogo de tarea a 196×62: «Team» en el renglón del título, la primera opción dice a qué cae por defecto")
                 + fig("task-dialog-team-80x24.png", "El mismo diálogo a 80×24: «Team» oculto (no cabe sin romper el título y las notas); el país se conserva"))

    know = card("Lo que tienes que saber", ul([
        "<b>«Team» no está donde lo dibujó la maqueta.</b> La maqueta lo ponía en su propio renglón con una pista al lado. A 80×24 ese "
        "renglón le quita a las notas uno de sus 10 renglones obligatorios, y en ningún otro lugar el título conserva sus 20 celdas. "
        "Quedó en el renglón del título desde 96 columnas (tus terminales tienen 194 y 196), con la pista dentro de la primera "
        "opción (<code>Default (India)</code> / <code>Default (board)</code>); por debajo de 96 se oculta y el país se conserva. "
        "El diálogo de proyecto sí quedó como la maqueta.",
        "<b>Lo que el proceso atrapó tarde:</b> la edad de la tarjeta del kanban no seguía la unidad (la atrapó una prueba de caja "
        "negra); dos contadores más (hito y carriles, la revisión de código); el diálogo de tarea roto por «Team» (la revisión: un "
        "BLOCKER que mi selección de pruebas no incluyó); Setup se cortaba a 194×29, tu media pantalla (mis capturas). Todo corregido "
        "con la prueba primero.",
        "<b>Incidentes:</b> un corrector de DeepSeek reportó cambios que no escribió (lo vi en el diff y se rehízo); la cuenta de "
        "DeepSeek se quedó sin saldo y seguí con MiniMax; un revisor corrió la app fuera de pytest porque mi brief de E5 no le exigía "
        "un HOME temporal: tu carpeta <code>~/.taskboard/open</code> cambió a las 16:07 (está vacía; nada más cambió); y yo edité "
        "código mientras corría una suite completa (esa corrida solo vale para el estado anterior).",
        "<b>incC4, el eco de la fecha escrita</b> (maqueta A, aprobada a mitad del lote) no está construido: abajo eliges cuándo.",
    ]))

    form = f"""<section class="card"><h2>Tu decisión</h2><form id="f">
<fieldset><legend>incC1 · calendario en Setup</legend>{radio('c1', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incC2 · contadores</legend>{radio('c2', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>incC3 · país por paso</legend>{radio('c3', ['Aprobado', 'Objeción'], 'Aprobado')}</fieldset>
<fieldset><legend>«Team» en el renglón del título (oculto bajo 96 columnas)</legend>{radio('team', ['de acuerdo', 'otra solución (notas)'])}</fieldset>
<fieldset><legend>incC4 · eco de la fecha escrita</legend>{radio('c4', ['en el lote del bloc', 'ahora, antes del push', 'después'])}</fieldset>
<fieldset><legend>Push de la rama y merge a main</legend>{radio('push', ['sí', 'no'])}</fieldset>
<label class="notes">Notas<textarea id="gn" rows="4"></textarea></label>
<p><button type="button" class="primary" id="exp">Exportar respuestas</button> <span id="msg"></span></p>
<textarea id="out" rows="10" hidden></textarea></form></section>"""

    script = """<script>
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
document.getElementById('exp').addEventListener('click',function(){
 var keys=[['c1','incC1'],['c2','incC2'],['c3','incC3'],['team','Team en el titulo'],['c4','incC4 eco'],['push','push y merge']];
 var o={batch:'""" + BATCH + """'};var lines=['REVISION """ + BATCH + """'];
 keys.forEach(function(k){o[k[0]]=val(k[0]);lines.push(k[1]+': '+val(k[0]))});
 o.notas=document.getElementById('gn').value.trim();lines.push('NOTAS: '+(o.notas||'(ninguna)'));
 var txt=lines.join('\\n')+'\\n\\n'+JSON.stringify(o,null,2);var out=document.getElementById('out');out.value=txt;
 var msg=document.getElementById('msg');function fb(){out.hidden=false;out.select();msg.textContent='Copia el texto de abajo.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fb)}else fb();});
</script>"""
    css = """<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#e6e8eb;background:#0f1216}
h1{font-size:1.6rem}h2{font-size:1.25rem;margin-top:0}
.card{background:#171b21;border:1px solid #2a313a;border-radius:8px;padding:1rem 1.2rem;margin:1rem 0}
.bluf{background:#132019;border-left:4px solid #3f9c6d;padding:.7rem 1rem;border-radius:4px}
code,kbd{font-family:ui-monospace,Menlo,monospace}code{background:#222831;padding:0 .25rem;border-radius:3px}
figure{margin:1rem 0}figure img{width:100%;border:1px solid #2a313a;border-radius:6px}figcaption{color:#9aa4af;font-size:.9rem}
fieldset{border:1px solid #2a313a;border-radius:6px;margin:.5rem 0}legend{color:#c5ccd3}label{margin-right:1rem;display:inline-block}
textarea{width:100%;background:#0b0d10;color:#e6e8eb;border:1px solid #2a313a}.notes{display:block}
button.primary{background:#2dd4bf;color:#0f1216;border:0;padding:.5rem 1rem;border-radius:6px;font-weight:600;cursor:pointer}
</style>"""
    body = ("<h1>Lote 3 · el calendario, terminado</h1>" + bluf + what + shots + know + form)
    return f"<!doctype html><html lang=es><meta charset=utf-8><title>Revisión · lote 3, calendario</title>{css}<body>{body}{script}</body></html>"


if __name__ == "__main__":
    out = HERE.parent / "review.html"
    out.write_text(build(), encoding="utf-8")
    print(out)
