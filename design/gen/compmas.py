"""Componentes · C4 · Más juegos: the optional block that closes a game page once there is more than one game."""
import sys
import world as W
import pg
import gsite as G

W.reset()
FOAM = '#F3FFFB'; SUNY = '#FFD66B'
FONTS = 'family=JetBrains+Mono:wght@400;500&amp;family=Outfit:wght@400;500;600;700;800'
NIGHT = 'linear-gradient(180deg, #0A2552 0%, #071A40 55%, #040D26 100%)'
T = 'G3-Vitrina.dc.html'

CSS = G.CSS + '''
body{background:#0A4874}
.mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace}
.pan{border-radius:26px;position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px}
.cap{font-weight:600;color:#CFF1F2;font-size:1rem}
.h2{margin:0;font-size:1.45rem}
.row{display:grid;grid-template-columns:150px minmax(0,1fr);gap:14px;align-items:baseline;padding:11px 0;border-top:1px solid rgba(233,255,251,.16)}
.row b{font-weight:600}.row span{color:#DDF6F6}
'''


def block(pid, names):
    return (f'<p class="kick" style="color: #A9C6E8">Más juegos</p>{G.more_games(names=names, pid=pid)}')


DEMO = block('c4a', ((T, 'day'), (T, 'dusk')))
ONE = block('c4b', ((T, 'night'),))
THREE = block('c4c', ((T, 'gold'), (T, 'night'), (T, 'day')))

SPEC = [('Tamaño', 'Botella de 120 px de ancho, la misma de C1. Entre botellas, 56 px. Siempre centradas.'),
        ('Contenido', 'Una botella por cada otro juego, con su captura adentro, el nombre abajo y el link a su página.'),
        ('Nombre', 'Outfit 800 de 18 px, a 26 px de la botella. Al pasar el mouse se pone ámbar.'),
        ('En reposo', 'Flotan como en la landing: 8 px arriba y abajo y 2,4° a cada lado, en 7 s. Cada una arranca en otro momento.'),
        ('Con el mouse', 'La botella sube 10 px, crece 8 % y se inclina 3°, con un rebote suave de 0,4 s. Las pares se inclinan para el otro lado.')]
spec = ''.join(f'<div class="row"><b>{a}</b><span>{b}</span></div>' for a, b in SPEC)

half = len(SPEC) // 2 + 1
spec_a = ''.join(f'<div class="row"><b>{a}</b><span>{b}</span></div>' for a, b in SPEC[:half])
spec_b = ''.join(f'<div class="row"><b>{a}</b><span>{b}</span></div>' for a, b in SPEC[half:])

BODY = f'''<div style="width: 1440px; height: 1000px; box-sizing: border-box; padding: 56px 64px; background: linear-gradient(#1795AB, #0E6690 45%, #0A4874); color: {FOAM}; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.45; display: flex; flex-direction: column; gap: 30px; overflow: hidden">
<div style="display: flex; flex-direction: column; gap: 8px">
<span style="font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; font-size: 0.9rem; color: #CFF1F2">Componente · opcional</span>
<h1 class="disp" style="margin: 0; font-size: 3.4rem; line-height: 1">Más juegos</h1>
<p style="margin: 0; font-size: 1.2rem; color: #DDF6F6; max-width: 78ch">Cierra la página de un juego con las botellas de los demás. Se suma cuando haya un segundo juego: con uno solo no va, y por eso hoy no está en la plantilla.</p>
</div>
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr) minmax(0, 1.9fr); gap: 24px">
<div style="display: flex; flex-direction: column; gap: 10px"><div class="pan" style="height: 356px; background: {NIGHT}">{ONE}</div><span class="cap">Con un juego más</span></div>
<div style="display: flex; flex-direction: column; gap: 10px"><div class="pan" style="height: 356px; background: {NIGHT}">{DEMO}</div><span class="cap">Con dos</span></div>
<div style="display: flex; flex-direction: column; gap: 10px"><div class="pan" style="height: 356px; background: {NIGHT}">{THREE}</div><span class="cap">Con tres. Si no entran en una fila, bajan a la siguiente.</span></div>
</div>
<div style="display: flex; flex-direction: column; gap: 10px">
<h2 class="disp h2">Medidas y movimiento</h2>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 48px"><div style="border-bottom: 1px solid rgba(233,255,251,.16)">{spec_a}</div><div style="border-bottom: 1px solid rgba(233,255,251,.16)">{spec_b}</div></div>
<span class="cap" style="margin-top: 6px">En Reproducir, pasa el puntero por las botellas para ver el movimiento.</span>
</div>
</div>'''

html = pg.page('Componentes · Más juegos', FONTS, CSS + '\n' + ''.join(W.CSS), BODY, 1000)
pg.save('C4-Mas-Juegos.dc.html', html)
print('ok', len(html))
