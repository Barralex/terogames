"""G0 · Campos: what a game needs to bring so the template (Vitrina) can be filled."""
import sys
import world as W
import pg

W.reset()
FOAM = '#F3FFFB'; SUNY = '#FFD66B'
FONTS = 'family=JetBrains+Mono:wght@400;500&amp;family=Outfit:wght@400;500;600;700;800'
CSS = '''body{margin:0;background:#0A4874}
a{color:#FFD66B}a:hover{color:#FFE7A0}
.disp{font-family:'Outfit','Trebuchet MS',sans-serif;font-weight:800;letter-spacing:-0.02em}
.mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace;font-size:13.5px;color:#DDF6F6}
.num{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:#FFD66B;color:#073B4C;font-weight:800;font-size:1.05rem;flex:0 0 34px}
.row{display:grid;grid-template-columns:34px 190px minmax(0,1.4fr) minmax(0,1fr);gap:18px;align-items:baseline;padding:15px 0;border-top:1px solid rgba(233,255,251,.18)}
.row b{font-weight:700;font-size:1.12rem}.row span{color:#E6F8F8}
.ver{display:flex;flex-direction:column;gap:6px;padding:18px 0;border-top:1px solid rgba(233,255,251,.18);text-decoration:none;color:#F3FFFB}
.ver b{font-size:1.3rem}.ver span{color:#DDF6F6}
.btn0{align-self:flex-start;margin-top:22px;display:inline-flex;align-items:center;min-height:52px;padding:0 26px;border-radius:999px;background:#F2B84B;color:#2A1E22;font-weight:700;font-size:1.05rem;text-decoration:none;box-shadow:inset 0 2px 0 rgba(255,255,255,.55),0 4px 0 #BD8320}.btn0:hover{background:#FFC95E;color:#2A1E22}'''
ROWS = [('Hero', 'Nombre del juego, una línea, género y tres capturas. Botón a Google Play, o «Próximamente» mientras no sale.', 'nombre ≤ 24 · línea ≤ 80 · capturas 1080 × 2340'),
        ('Descripción', 'Dos párrafos: qué se hace en el juego y para quién es.', '≤ 300 caracteres cada uno'),
        ('Ficha', 'Género, plataforma, idioma, precio, edad y link a la privacidad.', 'una línea por dato'),
        ('Pasos', 'Hasta seis, nombrados por lo que haces: un verbo, una línea corta y una captura vertical. Un paso puede comparar un antes y un después con una cortina.', 'verbo ≤ 32 · línea ≤ 140'),
        ('Tráiler', 'Opcional. El video se sube a YouTube y aquí va el enlace. Si no hay video, la sección no aparece.', 'link de YouTube · 16:9'),
        ('Final', 'Una frase de cierre y otra vez el botón a Google Play.', 'frase ≤ 48'),
        ('Más juegos', 'Opcional. Se suma cuando haya un segundo juego, con una botella por cada uno. El bloque está en Componentes (C4).', 'sin carga')]
rows = ''.join(f'<div class="row"><span class="num">{i + 1}</span><b>{a}</b><span>{b}</span><span class="mono">{c}</span></div>' for i, (a, b, c) in enumerate(ROWS))
VERS = [('De noche y centrada', 'Mar profundo de fondo, el título al medio, medusas y burbujas alrededor.'),
        ('Hero con tres teléfonos', 'La captura principal va adelante y otras dos asoman a los costados, en abanico.'),
        ('Pasos en carrusel', 'Los pasos giran con profundidad. El del centro va grande, con su número, su verbo y su línea.'),
        ('Mismo header y pie', 'El logo y «Juegos» vuelven a la landing. «Contacto» baja al final de la página.')]
vers = ''.join(f'<div class="ver"><b class="disp">{t}</b><span>{d}</span></div>' for t, d in VERS)
BODY = f'''<div style="width: 1440px; height: 1140px; box-sizing: border-box; padding: 56px 64px; background: linear-gradient(#1795AB, #0E6690 45%, #0A4874); color: {FOAM}; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.45; display: flex; flex-direction: column; gap: 34px; overflow: hidden">
<div style="display: flex; flex-direction: column; gap: 8px">
<span style="font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; font-size: 0.9rem; color: #CFF1F2">Plantilla</span>
<h1 class="disp" style="margin: 0; font-size: 3.4rem; line-height: 1">Página de juego</h1>
<p style="margin: 0; font-size: 1.2rem; color: #DDF6F6; max-width: 80ch">Para sumar un juego se cargan estos campos, en este orden. Los límites de caracteres son una sugerencia para que nada se desborde.</p>
</div>
<div style="display: grid; grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr); gap: 64px; flex: 1; min-height: 0">
<div style="display: flex; flex-direction: column"><h2 class="disp" style="margin: 0 0 12px; font-size: 1.5rem">Secciones y campos</h2><div style="border-bottom: 1px solid rgba(233,255,251,.18)">{rows}</div></div>
<div style="display: flex; flex-direction: column"><h2 class="disp" style="margin: 0 0 12px; font-size: 1.5rem">La plantilla: Vitrina</h2><div style="border-bottom: 1px solid rgba(233,255,251,.18)">{vers}</div><a class="btn0" href="G3-Vitrina.dc.html">Ver la plantilla</a></div>
</div>
</div>'''
html = pg.page('Plantilla de juego · campos', FONTS, CSS, BODY, 1140)
pg.save('G0-Campos.dc.html', html)
print('ok', len(html))
