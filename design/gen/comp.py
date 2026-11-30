"""Componentes: the game bottle, documented so anyone can redraw it with a real capture inside."""
import sys
import world as W
import pg
from pg import page
import bottle as B

DAYCAP = '/_blob/6ed3ce71eb6ab7c50b19d67c15e92430'
NIGHT = '/_blob/4e486da03c8a4681dbf6864dea149527'
CRUZMAP = '/_blob/8808d58ad211216f90f42d7a2c46cdc4'
FOAM = '#F3FFFB'; SUNY = '#FFD66B'; INK = '#073B4C'
FONTS = 'family=JetBrains+Mono:wght@400;500&amp;family=Outfit:wght@400;500;600;700;800'

CSS = '''body{margin:0;background:#0A4874}
a{color:#FFD66B}a:hover{color:#FFE7A0}
.mw{fill:#fff}.mb{fill:#000}
.tw0,.tw1,.tw2{opacity:.9}
.disp{font-family:'Outfit','Trebuchet MS',sans-serif;font-weight:800;letter-spacing:-0.02em}
.mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace}
.botx{filter:drop-shadow(0 26px 22px rgba(2,20,40,.5)) drop-shadow(0 0 40px rgba(191,247,240,.28))}
.num{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:#FFD66B;color:#073B4C;font-weight:800;font-size:1.05rem;flex:0 0 34px}
.code{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace;font-size:13.5px;line-height:1.55;color:#DDF6F6;background:rgba(4,26,54,.5);border-radius:14px;padding:14px 16px;overflow-wrap:anywhere}
.row{display:grid;grid-template-columns:30px 150px minmax(0,1fr);gap:12px;align-items:baseline;padding:9px 0;border-top:1px solid rgba(233,255,251,.16)}
.k{color:#FFD66B;font-weight:700}'''


def root(w, h, inner):
    return (f'<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 56px 64px; background: linear-gradient(#1795AB, #0E6690 45%, #0A4874); color: {FOAM}; '
            f"font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.45; display: flex; flex-direction: column; gap: 36px; overflow: hidden\">{inner}</div>")


def head(kicker, title, line):
    return f'''<div style="display: flex; flex-direction: column; gap: 8px">
<span style="font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; font-size: 0.9rem; color: #CFF1F2">{kicker}</span>
<h1 class="disp" style="margin: 0; font-size: 3.4rem; line-height: 1">{title}</h1>
<p style="margin: 0; font-size: 1.2rem; color: #DDF6F6; max-width: 70ch">{line}</p>
</div>'''


def write(name, title, body, w, h):
    W_css = ''.join(W.CSS)
    html = page(title, FONTS, CSS + '\n' + B.CSS + '\n' + W_css, body, h).replace('"width":1440', f'"width":{w}')
    pg.save(name, html)
    print('ok', name, len(html))


# ------------------------------------------------------------------ C1 · capas
W.reset()
STEPS = [('Vidrio', 'La silueta exterior, rellena de aqua claro al 20 %.'),
         ('Captura', 'La imagen del juego, recortada con la silueta interior (9 px hacia adentro).'),
         ('Agua y profundidad', 'Tinte aqua, más claro arriba, más oscuro abajo y una sombra interior desenfocada.'),
         ('Brillos', 'Un reflejo largo en la pared izquierda, uno corto a la derecha y un destello.'),
         ('Contorno', 'Borde claro de 5 px y una línea fina por dentro: el grosor del vidrio.'),
         ('Pico y corcho', 'Van encima de todo. Alrededor, sombra hacia abajo y un brillo suave.')]
steps = ''
for i, (t, d) in enumerate(STEPS):
    steps += f'''<div style="display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center">
{B.bottle(f"c1s{i}", img=DAYCAP, focus="50% 22%", width="132px", cls="botx", upto=i + 1, shadow=False)}
<div style="display: flex; align-items: center; gap: 10px; margin-top: 8px"><span class="num">{i + 1}</span><span class="disp" style="font-size: 1.3rem">{t}</span></div>
<p style="margin: 0; font-size: 0.98rem; color: #DDF6F6; max-width: 26ch">{d}</p>
</div>'''
C1 = root(1440, 900, head('Componente', 'Botella de juego', 'Cada juego de la landing vive en una botella. La captura va adentro y el vidrio se dibuja encima, en este orden.') + f'''
<div style="display: flex; gap: 56px; align-items: center; flex: 1; min-height: 0">
<div style="flex: 0 0 330px; display: flex; flex-direction: column; align-items: center; gap: 26px">
{B.bottle("c1f", img=DAYCAP, focus="50% 22%", width="300px", cls="botx", shadow=False, alt="Botella terminada con una captura de juego adentro")}
<span style="font-weight: 600; color: #CFF1F2">Resultado</span>
</div>
<div style="flex: 1; min-width: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 30px 28px">
{steps}
</div>
</div>''')
write('C1-Botella-Capas.dc.html', 'Componentes · Botella · capas', C1, 1440, 900)

# ------------------------------------------------------------------ C2 · receta
W.reset()
LAYERS = [('Vidrio', 'silueta exterior · fill #BFF5F0 · opacity .20'),
          ('Captura', 'img · object-fit: cover · clip-path: silueta interior'),
          ('Tinte', 'rect #7FE3E0 · opacity .13 · recortado al interior'),
          ('Claro arriba', 'gradiente #EAFFFB .75 a 0 · de y 40 a y 150'),
          ('Oscuro abajo', 'gradiente #04263F 0 a .50 · de y 226 a y 350'),
          ('Sombra interior', 'trazo #04263F de 24 px · blur 7 · opacity .50'),
          ('Brillos', 'blanco · opacity .42 (largo), .30 (corto), .55 (destello)'),
          ('Contorno', '#E9FFFB 5 px · línea interior #FFFFFF 1.4 px al .35'),
          ('Pico', 'rect 66 × 13 · radio 6.5 · #E9FFFB · x 97, y 24'),
          ('Corcho', 'rect 42 × 27 · radio 6 · #C99A63 · vetas #9A6E3E'),
          ('Alrededor', 'drop-shadow 0 30 26 rgba(2,20,40,.5) + 0 0 46 rgba(191,247,240,.3)')]
rows = ''.join(f'<div class="row"><span class="k">{i + 1}</span><span style="font-weight: 600">{t}</span><span class="mono" style="font-size: 13.5px; color: #DDF6F6">{d}</span></div>' for i, (t, d) in enumerate(LAYERS))
DIAG = f'''<svg viewBox="-46 -30 352 450" width="300" height="383" role="img" aria-label="Medidas de la botella: 260 de ancho por 384 de alto">
<rect x="0" y="0" width="260" height="384" style="fill: none; stroke: #BFE6EA; stroke-width: 1; stroke-dasharray: 4 5; opacity: 0.7"></rect>
<path d="{B.BOT}" style="fill: rgba(191,245,240,0.16); stroke: #E9FFFB; stroke-width: 3"></path><path d="{B.INN}" style="fill: none; stroke: {SUNY}; stroke-width: 2; stroke-dasharray: 6 5"></path>
<rect x="97" y="24" width="66" height="13" rx="6.5" style="fill: #E9FFFB"></rect><rect x="109" y="0" width="42" height="27" rx="6" style="fill: #C99A63"></rect>
<path d="M0 404H260M0 398V410M260 398V410M-22 0V384M-28 0H-16M-28 384H-16" style="fill: none; stroke: #E9FFFB; stroke-width: 1.5"></path>
<text x="130" y="-12" text-anchor="middle" style="fill: #BFE6EA; font-family: 'JetBrains Mono', monospace; font-size: 13px">viewBox 0 0 260 384</text>
<text x="130" y="418" text-anchor="middle" style="fill: #E9FFFB; font-family: 'JetBrains Mono', monospace; font-size: 14px">260</text>
<text x="-32" y="196" text-anchor="middle" transform="rotate(-90 -32 196)" style="fill: #E9FFFB; font-family: 'JetBrains Mono', monospace; font-size: 14px">384</text>
<path d="M221 250H290" style="fill: none; stroke: {SUNY}; stroke-width: 1.5"></path><text x="296" y="240" text-anchor="end" style="fill: {SUNY}; font-family: 'JetBrains Mono', monospace; font-size: 12px">interior</text>
<path d="M230 290H290" style="fill: none; stroke: #E9FFFB; stroke-width: 1.5"></path><text x="296" y="308" text-anchor="end" style="fill: #E9FFFB; font-family: 'JetBrains Mono', monospace; font-size: 12px">exterior</text>
</svg>'''
C2 = root(1440, 1060, head('Componente', 'Botella · receta', 'Los valores exactos para dibujarla en SVG. Todo está en un lienzo de 260 × 384.') + f'''
<div style="display: flex; gap: 48px; flex: 1; min-height: 0">
<div style="flex: 0 0 360px; display: flex; flex-direction: column; gap: 18px">
<h2 class="disp" style="margin: 0; font-size: 1.5rem">Siluetas</h2>
<div style="display: flex; justify-content: center">{DIAG}</div>
<div><span style="font-weight: 600">Exterior</span><div class="code" style="margin-top: 6px">{B.BOT}</div></div>
<div><span style="font-weight: 600; color: {SUNY}">Interior (recorta la captura)</span><div class="code" style="margin-top: 6px">{B.INN}</div></div>
</div>
<div style="flex: 1.25; min-width: 0; display: flex; flex-direction: column; gap: 10px">
<h2 class="disp" style="margin: 0; font-size: 1.5rem">Capas, de abajo hacia arriba</h2>
<div style="display: flex; flex-direction: column; border-bottom: 1px solid rgba(233,255,251,.16)">{rows}</div>
</div>
<div style="flex: 0.9; min-width: 0; display: flex; flex-direction: column; gap: 22px">
<div style="display: flex; flex-direction: column; gap: 8px"><h2 class="disp" style="margin: 0; font-size: 1.5rem">La captura</h2>
<p style="margin: 0; color: #DDF6F6">Una captura vertical del juego. Llena la botella con <span class="mono" style="font-size: 0.86em">object-fit: cover</span> y se elige qué parte se ve con <span class="mono" style="font-size: 0.86em">object-position</span>.</p>
<div class="code">&lt;img src="captura.png"<br>&nbsp;style="object-fit: cover;<br>&nbsp;&nbsp;object-position: 50% 22%;<br>&nbsp;&nbsp;clip-path: url(#interior)"&gt;</div></div>
<div style="display: flex; flex-direction: column; gap: 8px"><h2 class="disp" style="margin: 0; font-size: 1.5rem">Movimiento</h2>
<p style="margin: 0; color: #DDF6F6">Flota 8 px hacia arriba y hacia abajo y gira 2,4° a cada lado, en 7 s, ida y vuelta. Cada botella arranca en otro momento. Al pasar el mouse sube 14 px.</p></div>
<div style="display: flex; flex-direction: column; gap: 8px"><h2 class="disp" style="margin: 0; font-size: 1.5rem">Tamaño</h2>
<p style="margin: 0; color: #DDF6F6">Entre 180 y 280 px de ancho, siempre en proporción 260:384. En la landing va a 250 px.</p></div>
<div style="display: flex; flex-direction: column; gap: 8px"><h2 class="disp" style="margin: 0; font-size: 1.5rem">Sin captura</h2>
<p style="margin: 0; color: #DDF6F6">Si el juego todavía no tiene captura, va un paisaje de muestra y la etiqueta «Próximamente».</p></div>
</div>
</div>''')
write('C2-Botella-Receta.dc.html', 'Componentes · Botella · receta', C2, 1440, 1060)

# ------------------------------------------------------------------ C3 · captura y encuadre
W.reset()
S0 = W.mini_scene('c3q', [(0, '#8FDCE0'), (.6, '#D8F4E6'), (1, '#FFF4D2')], '#FFFBE0', ['#8FD3BD', '#5DB7A2', '#33918A', '#1E6C72'], '#FFFFFF', 51, sunpos=(176, 176), rim='#EFFFF4', vb=(260, 384), inner=True)
CASES = [(B.bottle('c3a', scene=S0, width='210px', cls='botx', shadow=False), 'Sin captura', 'Paisaje de muestra.', ''),
         (B.bottle('c3b', img=DAYCAP, focus='50% 0%', width='210px', cls='botx', shadow=False), 'Encuadre arriba', 'Se ve la parte de arriba de la captura.', 'object-position: 50% 0%'),
         (B.bottle('c3c', img=DAYCAP, focus='50% 30%', width='210px', cls='botx', shadow=False), 'Encuadre al centro', 'El que más se usa: lo importante queda en la panza.', 'object-position: 50% 30%'),
         (B.bottle('c3d', img=DAYCAP, focus='50% 100%', width='210px', cls='botx', shadow=False), 'Encuadre abajo', 'Se ve la parte de abajo de la captura.', 'object-position: 50% 100%'),
         (B.bottle('c3e', img=CRUZMAP, focus='50% 70%', width='210px', cls='botx', shadow=False), 'Otra captura', 'Cualquier captura vertical entra igual.', 'object-position: 50% 70%')]
cases = ''.join(f'''<div style="display: flex; flex-direction: column; align-items: center; gap: 12px; text-align: center">
{b}
<span class="disp" style="font-size: 1.35rem; margin-top: 26px">{t}</span>
<p style="margin: 0; font-size: 1rem; color: #DDF6F6; max-width: 22ch">{d}</p>
<span class="mono" style="font-size: 13px; color: {SUNY}; min-height: 1.4em">{c}</span>
</div>''' for b, t, d, c in CASES)
C3 = root(1440, 800, head('Componente', 'Botella · captura y encuadre', 'La misma botella con y sin captura. Las capturas de ejemplo son de tus juegos, solo para mostrar cómo quedan encerradas en el vidrio.') + f'''
<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 24px; flex: 1; align-items: start; padding-top: 20px">
{cases}
</div>''')
write('C3-Botella-Captura.dc.html', 'Componentes · Botella · captura', C3, 1440, 800)
