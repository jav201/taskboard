"""Builds the batch-end review page for the owner: .dev-flow/2026-12-08-batch-01/review.html.

Self-contained (captures embedded as lossless 64-colour WebP), Spanish, same form as the
MR-b page. Numbers come from the batch's evidence files, so rerun after the evidence changes:

    .venv/bin/python .dev-flow/2026-12-08-batch-01/evidence/build_review.py
"""
from __future__ import annotations

import base64
import html
import io
import json
import pathlib
import re

from PIL import Image

BATCH = pathlib.Path(__file__).resolve().parents[1]
EV = BATCH / "evidence"
CAP = EV / "captures"
OUT = BATCH / "review.html"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def webp(png: pathlib.Path) -> str:
    im = Image.open(png).convert("RGB").quantize(64, dither=Image.Dither.NONE).convert("RGB")
    b = io.BytesIO()
    im.save(b, "WEBP", lossless=True, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def suite() -> tuple[int, int, list[str]]:
    txt = (EV / "batch-end-full-suite.txt").read_text(encoding="utf-8")
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", txt))
    failed = sum(int(n) for n in re.findall(r"(\d+) failed", txt))
    names = [l.split(" - ")[0].replace("FAILED ", "") for l in txt.splitlines() if l.startswith("FAILED")]
    return passed, failed, names


def img(name: str, alt: str, cls: str = "w118") -> str:
    p = CAP / f"{name}.png"
    size = name.rsplit("-", 1)[-1].replace("x", "×")
    return (f'<div class="{cls}"><span class="sz">{esc(size)}</span>'
            f'<img class="zoomable" tabindex="0" alt="{esc(alt)}" src="{webp(p)}"></div>')


def fig(caption: str, *cells: str) -> str:
    return f'<figure class="fig"><figcaption>{caption}</figcaption><div class="pair">{"".join(cells)}</div></figure>'


PRE_EXISTING = {
    "tests/test_boards_backlog_round.py::test_TC_2409_the_markers",
    "tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size0]",
    "tests/test_marks_manager.py::test_AT_2601_a_class_is_created_and_survives[size1]",
    "tests/test_precommit_gate.py::test_the_hook_wired_in_this_repo_points_at_the_script",
    "tests/test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck",
}


def build() -> pathlib.Path:
    style = re.search(r"<style>.*?</style>", (BATCH.parent / "2026-11-06-v3-incMRb" / "review.html")
                      .read_text(encoding="utf-8"), re.S).group(0)
    style = style.replace("</style>", ".w196{flex:1 1 100%}\n</style>")
    passed, failed, names = suite()
    new_fail = [n for n in names if n not in PRE_EXISTING]
    suite_badge = (f'<span class="badge {"ok" if not new_fail else "warn"}">Suite completa: {passed} pasan · '
                   f'{failed} fallan ({failed - len(new_fail)} ya fallaban antes del lote)</span>')
    fail_list = "".join(f"<li><code>{esc(n)}</code>{' — <strong>nuevo</strong>' if n in new_fail else ''}</li>"
                        for n in names)

    caps = "\n".join([
        fig("<strong>Gantt, antes y después</strong>. Cada fila de proyecto ahora dice cuándo termina el "
            "trabajo abierto (<code>ends Jan 8 · 7d spare</code>) y marca ese día con el tope "
            "<code>┤</code>. El rombo <code>◆</code> sigue siendo la fecha límite comprometida.",
            img("before-gantt-196x62", "Gantt antes del lote, 196 columnas", "w196"),
            img("gantt-196x62", "Gantt con el fin planificado en cada proyecto, 196 columnas", "w196")),
        fig("<strong>Kanban, antes y después</strong>. La banda de cada proyecto empieza con su fin "
            "planificado y la holgura.",
            img("before-kanban-196x62", "Kanban antes del lote, 196 columnas", "w196"),
            img("kanban-196x62", "Kanban con el fin planificado en la banda, 196 columnas", "w196")),
        fig("<strong>Mapa de cadenas, antes y después</strong>. El mismo dato encabeza cada banda; "
            "a tu ancho no se pierde ningún otro dato.",
            img("before-chains-196x62", "Mapa de cadenas antes del lote, 196 columnas", "w196"),
            img("chains-196x62", "Mapa de cadenas con el fin planificado, 196 columnas", "w196")),
        fig("<strong>Mover una fecha</strong>. El aviso dice cómo se movió el fin del proyecto: "
            "<code>ends Jan 8 → Jan 9</code>.",
            img("toast-196x62", "Aviso de movimiento con el fin antes y después", "w196")),
        fig("<strong>Ayuda del gantt (<kbd>?</kbd>)</strong>: la leyenda explica el tope "
            "<code>┤ plan finish</code>.",
            img("legend-196x62", "Leyenda del gantt con el tope de fin planificado", "w196")),
        fig("<strong>El costo, a 118 columnas</strong>: en «Client A portal» el dato "
            "<code>3 open not linked</code> ya no cabe en la banda. A 196 y 194 columnas sí cabe.",
            img("chains-118x30", "Mapa de cadenas a 118 columnas, la banda pierde el conteo de abiertas sin enlazar")),
    ])

    body = f"""
<nav><div class="in">
<a href="#inicio">Resumen</a><a href="#cambio">Qué cambia</a><a href="#capturas">Capturas</a><a href="#proceso">Cómo fue</a><a href="#saber">Debes saber</a><a href="#decision">Decisión</a>
<button id="theme" type="button" aria-label="Cambiar tema claro u oscuro">Tema</button>
</div></nav>
<div class="wrap">

<section id="inicio">
<h1>Lote 1 de la variante A: el tablero deja de repintarse solo, y cada proyecto dice cuándo termina</h1>
<p class="lead">Es el primer lote del plan A que aprobaste. Trae dos cambios. El tablero ya no se repinta cada segundo cuando no haces nada. Y cada proyecto muestra su <strong>fin planificado</strong>: la fecha en que termina su trabajo abierto, con la holgura frente a la fecha límite. <strong>Nada se ha subido.</strong> Marca en el formulario solo lo que objetes. Al final hay espacio para las preguntas que el lote 2 necesita.</p>
<p>
{suite_badge}
<span class="badge ok">Mutantes: 59 / 59 detectados</span>
<span class="badge ok">Traza: 0 huecos</span>
<span class="badge warn">Sin push</span>
<span class="badge">rama <code>feat/ux-a-batch1</code></span>
</p>
<div class="grid">
<div class="stat"><b>59</b><span>requisitos activos (14 HLR, 45 LLR) y 1 retirado</span></div>
<div class="stat"><b>59 / 59</b><span>mutantes detectados por las pruebas</span></div>
<div class="stat"><b>{passed}</b><span>pruebas que pasan en la suite completa</span></div>
<div class="stat"><b>~0 ms</b><span>de trabajo por segundo con el tablero quieto (antes 52–122 ms)</span></div>
</div>
</section>

<section id="cambio">
<h2>Qué cambia</h2>
<div class="change">
<p><strong>1. Rendimiento (incA1).</strong> Antes, el tablero se volvía a dibujar completo cada segundo en el gantt y en carriles, solo para animar dos detalles. Eso costaba entre 52 y 122 ms de cada segundo. Ahora:</p>
<ul>
<li>el reloj sigue corriendo, pero el tablero solo se dibuja cuando algo cambia;</li>
<li>pasar el mouse por encima ya no redibuja ni resalta enlaces;</li>
<li>arrastrar el mouse ya no selecciona texto del tablero;</li>
<li>la medida de cada renglón se guarda en una memoria de tamaño fijo (1024 entradas);</li>
<li>a medianoche se dibuja una vez, para que «hoy» y los atrasos estén al día si dejas el tablero abierto.</li>
</ul>
</div>
<div class="change">
<p><strong>2. El fin planificado (incA2).</strong> El fin de un proyecto es la fecha límite más tardía de su trabajo abierto, hitos incluidos. Aparece en cuatro lugares:</p>
<ul>
<li>en la fila del proyecto en el gantt, como <code>ends Jan 8 · 7d spare</code>, con el tope <code>┤</code> en ese día;</li>
<li>en la banda del proyecto en el kanban y en el mapa de cadenas;</li>
<li>en el aviso al mover una fecha: <code>ends Jan 8 → Jan 9</code>, solo si el fin cambió;</li>
<li>en la leyenda del gantt: <code>┤ plan finish</code>.</li>
</ul>
<p>La holgura se lee <code>Nd spare</code> (te sobran días), <code>▲Nd over</code> (te pasas), <code>on the due</code> (cae justo en la fecha límite) o <code>no due</code> (el proyecto no tiene fecha límite).</p>
</div>
</section>

<section id="capturas">
<h2>Capturas</h2>
<p class="hint">Capturas reales de la app, a tu tamaño de terminal (196×62), con el tablero de prueba. Toca una imagen para ampliarla.</p>
{caps}
<details><summary>Cómo se tomaron</summary>
<p>El arnés <code>evidence/capture_batch1.py</code> abre la app con el tablero de prueba y teclas reales, a 196×62, 194×29 y 118×30. Las imágenes «antes» se tomaron sobre la base del lote. Están las 21 en <code>.dev-flow/2026-12-08-batch-01/evidence/captures/</code>; aquí van 9.</p>
</details>
</section>

<section id="proceso">
<h2>Cómo fue</h2>
<div class="tw"><table>
<thead><tr><th>Etapa</th><th>Resultado</th><th>Modelo</th></tr></thead>
<tbody>
<tr><td>E0 apertura</td><td>Comisión, veredicto y plan; el lote se partió en dos incrementos</td><td>Opus</td></tr>
<tr><td>E1 requisitos</td><td>incA1: 8 HLR, 13 LLR, 5 AT. incA2: 6 HLR, 28 LLR, 6 AT. 13 decisiones (R-A1, R-A2)</td><td>Opus, con borradores de DeepSeek</td></tr>
<tr><td>E2 diseño en grafo</td><td>5 grafos, lint sin pendientes</td><td>DeepSeek v4 Pro</td></tr>
<tr><td>E3 revisión de diseño</td><td>1 BLOCKER, 10 MAJOR, 4 MINOR, todos resueltos. El BLOCKER se resolvió moviendo el texto a la derecha del fin; rechacé la propuesta de quitarlo</td><td>MiniMax-M4</td></tr>
<tr><td>E4 construcción</td><td>Código y pruebas en paralelo; incA2 falló 12 pruebas en la primera corrida y quedó en verde tras corregir. Mutantes 21/21 y 37/37</td><td>DeepSeek (código) · MiniMax (pruebas) · Opus (integración)</td></tr>
<tr><td>E5 validación</td><td>Revisión de código: incA1 1 MAJOR y 3 MINOR; incA2 2 BLOCKER, 2 MAJOR y 3 MINOR. Todos resueltos; un cambio de producto, el redibujo de medianoche</td><td>MiniMax (revisión) · DeepSeek (correcciones) · Opus (decisiones y ajuste)</td></tr>
<tr><td>Fin del lote</td><td>Suite completa, extracción del diseño contra el código sin desviaciones, 60 filas nuevas en <code>REQUIREMENTS.md</code> y 7 enmendadas</td><td>Opus · DeepSeek (borrador del canon)</td></tr>
</tbody></table></div>
<p class="hint">Costo registrado en Hermes desde el reinicio: DeepSeek v4 Pro ≈ US$4.24 en 529 llamadas; MiniMax-M4, 266 llamadas, sin costo estimado.</p>
</section>

<section id="saber">
<h2>Lo que debes saber</h2>
<div class="conseq">
<h3>1. La animación queda quieta</h3>
<p>El punto de avance del gantt ya no «respira» y el paquete que recorría la barra de una tarea en curso queda quieto. Es el precio de no repintar cada segundo. Lo demás se ve igual.</p>
</div>
<div class="conseq">
<h3>2. En ventanas angostas se recorta la banda</h3>
<p>Como el fin planificado va primero, a 118 y 80 columnas la banda del mapa de cadenas pierde el conteo <code>N open not linked</code>. A 80 y 118 la banda del kanban pierde el hito (<code>◆ Nov 1 …</code>) y además repite la fecha límite (<code>ends Nov 1 · on the due · project due +12d</code>). <strong>A 196 y 194 columnas no se pierde nada.</strong> Te pregunto abajo si te parece bien.</p>
</div>
<div class="conseq">
<h3>3. Las holguras cuentan días de calendario</h3>
<p>«7d spare» son siete días de calendario, fines de semana incluidos. Los días hábiles llegan en el lote 2, que necesita tus respuestas de abajo.</p>
</div>
<div class="card">
<h3>Pruebas que fallan y por qué</h3>
<ul>{fail_list}</ul>
<p class="hint">Las que no dicen «nuevo» fallan igual en la base del lote, en esta máquina Linux. Las causas son mayúsculas en una ruta, el hook de git sin configurar, un aviso encima de un formulario y el hash de un mazo. No las toqué.</p>
</div>
<div class="card">
<h3>Lo que aprendí del proceso</h3>
<ul>
<li>En E4 corrí 16 archivos de pruebas en lugar de todos los que dibujan vistas. La revisión encontró cuatro pruebas rotas que se me pasaron. Desde E5 corro todas las que dibujan.</li>
<li>Dos cuadros de referencia regenerados no entraron al commit. Ahora reviso <code>git status</code> antes de dar por bueno un verde.</li>
</ul>
</div>
</section>

<section id="decision">
<h2>Decisión</h2>
<p>Marca solo lo que objetas. Lo que dejes como está se lee como «Aprobado».</p>
<form id="f" onsubmit="return false">
<fieldset><legend>incA1 · el tablero deja de repintarse solo (la animación queda quieta)</legend>
<label><input type="radio" name="a1" value="Aprobado" checked> Aprobado</label>
<label><input type="radio" name="a1" value="Objeción"> Objeción</label>
<textarea id="t1" aria-label="Objeción a incA1" placeholder="Describe la objeción" hidden></textarea></fieldset>
<fieldset><legend>incA2 · el fin planificado (ends · holgura, tope ┤, aviso al mover)</legend>
<label><input type="radio" name="a2" value="Aprobado" checked> Aprobado</label>
<label><input type="radio" name="a2" value="Objeción"> Objeción</label>
<textarea id="t2" aria-label="Objeción a incA2" placeholder="Describe la objeción" hidden></textarea></fieldset>
<fieldset><legend>En ventanas de 118 y 80 columnas, ¿está bien que el fin vaya primero aunque se recorte el resto de la banda?</legend>
<label><input type="radio" name="shed" value="sí, así"> sí, así</label>
<label><input type="radio" name="shed" value="no, el fin al final"> no, el fin al final</label>
<label><input type="radio" name="shed" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Kanban: cuando el fin cae justo en la fecha límite, ¿quito el «project due +Nd» repetido?</legend>
<label><input type="radio" name="dup" value="sí, quitarlo"> sí, quitarlo</label>
<label><input type="radio" name="dup" value="no, dejarlo"> no, dejarlo</label>
<label><input type="radio" name="dup" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Lote 2 · días hábiles en tableros que ya existen</legend>
<label><input type="radio" name="wd" value="encendidos (lunes a viernes)"> encendidos (lunes a viernes)</label>
<label><input type="radio" name="wd" value="calendario hasta que los active"> calendario hasta que los active</label>
<label><input type="radio" name="wd" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Lote 2 · feriados</legend>
<label><input type="radio" name="hol" value="solo lista por tablero"> solo lista por tablero</label>
<label><input type="radio" name="hol" value="lista por tablero + feriados de México por defecto"> lista por tablero + México por defecto</label>
<label><input type="radio" name="hol" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Lote 2 · tecla de Plan</legend>
<label><input type="radio" name="pk" value="p = Plan, Nuevo proyecto en Q"> <code>p</code> = Plan, Nuevo proyecto en <code>Q</code></label>
<label><input type="radio" name="pk" value="otra"> otra</label>
<label><input type="radio" name="pk" value="sin decidir" checked> sin decidir</label>
<textarea id="tpk" aria-label="Otra tecla para Plan" placeholder="¿Qué tecla?" hidden></textarea></fieldset>
<fieldset><legend>Lote 2 · estimar tamaños con la duración real de tus tareas terminadas</legend>
<label><input type="radio" name="sz" value="sí, directo"> sí, directo</label>
<label><input type="radio" name="sz" value="sí, pero como opción que yo activo"> sí, como opción que activo</label>
<label><input type="radio" name="sz" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Lote 2 · archivar una nota de la captura en su proyecto sugerido</legend>
<label><input type="radio" name="ay" value="alt+y dentro del bloc"> <kbd>alt+y</kbd> dentro del bloc</label>
<label><input type="radio" name="ay" value="y sola (requiere un foco nuevo en la lista)"> <kbd>y</kbd> sola (requiere un foco nuevo en la lista)</label>
<label><input type="radio" name="ay" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Push y merge a main</legend>
<label><input type="radio" name="push" value="sí"> sí</label>
<label><input type="radio" name="push" value="no"> no</label>
<label><input type="radio" name="push" value="sin decidir" checked> sin decidir</label></fieldset>
<fieldset><legend>Notas generales y peticiones nuevas</legend>
<textarea id="gn" aria-label="Notas generales" placeholder="Notas generales"></textarea></fieldset>
<p><button id="exp" type="button" class="primary">Exportar respuestas</button> <span id="msg" class="hint" role="status"></span></p>
<textarea id="out" readonly hidden aria-label="Respuestas exportadas"></textarea>
</form>
</section>
</div>
<div id="lb" role="dialog" aria-label="Captura ampliada"><button class="x" type="button">Cerrar (Esc)</button><img alt=""></div>
"""
    script = r"""<script>
(function(){
var root=document.documentElement;
function sget(k){try{return localStorage.getItem(k)}catch(e){return null}}
function sset(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var th=sget('rv-theme'); if(th) root.setAttribute('data-theme',th);
document.getElementById('theme').onclick=function(){
  var cur=root.getAttribute('data-theme');
  if(!cur) cur=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
  var nx=cur==='dark'?'light':'dark'; root.setAttribute('data-theme',nx); sset('rv-theme',nx);
};
var lb=document.getElementById('lb'), lbi=lb.querySelector('img');
function openLb(img){lbi.src=img.src;lbi.alt=img.alt;lb.classList.add('on')}
function closeLb(){lb.classList.remove('on');lbi.removeAttribute('src')}
document.addEventListener('click',function(e){
  var t=e.target;
  if(t.classList&&t.classList.contains('zoomable')) openLb(t);
  else if(lb.classList.contains('on')&&t!==lbi) closeLb();
});
document.addEventListener('keydown',function(e){
  if(e.key==='Escape') closeLb();
  if((e.key==='Enter'||e.key===' ')&&e.target.classList&&e.target.classList.contains('zoomable')){e.preventDefault();openLb(e.target)}
});
function val(n){var r=document.querySelector('input[name="'+n+'"]:checked');return r?r.value:''}
function bind(name,id,trigger){var t=document.getElementById(id);document.querySelectorAll('input[name="'+name+'"]').forEach(function(r){r.addEventListener('change',function(){t.hidden=val(name)!==trigger;if(!t.hidden)t.focus();})});return t}
var t1=bind('a1','t1','Objeción'), t2=bind('a2','t2','Objeción'), tpk=bind('pk','tpk','otra');
function verdict(n,t){var v=val(n);return v==='Aprobado'?'Aprobado':'OBJECION - '+(t.value.trim()||'(sin texto)')}
function collect(){
  return {batch:'2026-12-08-batch-01',incA1:verdict('a1',t1),incA2:verdict('a2',t2),
    fin_primero_en_ventanas_angostas:val('shed'),kanban_quitar_due_repetido:val('dup'),
    lote2:{dias_habiles:val('wd'),feriados:val('hol'),tecla_plan:val('pk')==='otra'?'otra: '+tpk.value.trim():val('pk'),
      tamanos_de_tareas_terminadas:val('sz'),archivar_nota_captura:val('ay')},
    push_y_merge:val('push'),notas_generales:document.getElementById('gn').value.trim()};
}
function compact(o){
  return ['REVISION 2026-12-08-batch-01','incA1: '+o.incA1,'incA2: '+o.incA2,
    'fin primero en ventanas angostas: '+o.fin_primero_en_ventanas_angostas,'kanban quitar due repetido: '+o.kanban_quitar_due_repetido,
    'lote 2 dias habiles: '+o.lote2.dias_habiles,'lote 2 feriados: '+o.lote2.feriados,'lote 2 tecla Plan: '+o.lote2.tecla_plan,
    'lote 2 tamanos: '+o.lote2.tamanos_de_tareas_terminadas,'lote 2 archivar nota: '+o.lote2.archivar_nota_captura,
    'push y merge: '+o.push_y_merge,'NOTAS GENERALES: '+(o.notas_generales||'(ninguna)')].join('\n');
}
document.getElementById('exp').onclick=function(){
  var o=collect(), txt=compact(o)+'\n\n'+JSON.stringify(o,null,2);
  var out=document.getElementById('out'), msg=document.getElementById('msg');
  out.hidden=false; out.value=txt;
  function fallback(){out.focus();out.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}msg.textContent=ok?'Copiado al portapapeles.':'No pude copiar solo; el texto está seleccionado abajo, usa Ctrl+C.';}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){msg.textContent='Copiado al portapapeles.'},fallback)}else fallback();
};
})();
</script>"""
    page = ("<!doctype html>\n<html lang=\"es\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<title>Revisión del lote 2026-12-08-batch-01</title>\n" + style + "\n</head>\n<body>"
            + body + script + "\n</body>\n</html>\n")
    OUT.write_text(page, encoding="utf-8")
    return OUT


if __name__ == "__main__":
    p = build()
    print(p, p.stat().st_size)
