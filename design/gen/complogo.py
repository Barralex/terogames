"""Componentes · C0 · Logo de Tero Games (the real one: same drawing as the studio splash)."""
import sys
import world as W
import pg
from pg import page
import logo as L

FOAM = '#F3FFFB'; SUNY = '#FFD66B'; INK = '#073B4C'
FONTS = 'family=Fredoka:wght@600;700&amp;family=JetBrains+Mono:wght@400;500&amp;family=Outfit:wght@400;500;600;700;800'
SPLASH = 'radial-gradient(circle at 50% 46%, #3A2A34 0%, #231A26 55%, #17111A 100%)'
SKY = 'linear-gradient(180deg, #1B6FAE, #5DB6D8)'
GLASS = 'rgba(5, 30, 48, 0.74)'

CSS = '''body{margin:0;background:#0A4874}
.disp{font-family:'Outfit','Trebuchet MS',sans-serif;font-weight:800;letter-spacing:-0.02em}
.mono{font-family:'JetBrains Mono',ui-monospace,Menlo,monospace}
.pan{border-radius:26px;position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center}
.cap{font-weight:600;color:#CFF1F2;font-size:1rem}
.num{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:#FFD66B;color:#073B4C;font-weight:800;font-size:.95rem;flex:0 0 30px}
.sw{display:flex;align-items:center;gap:10px}
.sw i{width:38px;height:38px;border-radius:11px;flex:0 0 38px;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.28)}
.sw b{display:block;font-weight:600;font-size:.95rem;line-height:1.15}
.sw span{display:block;font-family:'JetBrains Mono',ui-monospace,Menlo,monospace;font-size:12.5px;color:#CFF1F2}
.h2{margin:0;font-size:1.45rem}
.li{display:flex;gap:10px;align-items:baseline;color:#DDF6F6}
.li::before{content:"";width:8px;height:8px;border-radius:50%;background:#FFD66B;flex:0 0 8px;transform:translateY(-1px)}
''' + L.CSS


def glow(size):
    return f'<span aria-hidden="true" style="position: absolute; left: 50%; top: 42%; width: {size}px; height: {size}px; transform: translate(-50%, -50%); border-radius: 50%; background: radial-gradient(closest-side, rgba(242, 184, 75, 0.3), transparent)"></span>'


def lock_v(uid, mark_w=280, font='62px'):
    return (f'<span style="position: relative; display: inline-flex; flex-direction: column; align-items: center; gap: {round(mark_w * 0.09)}px">'
            f'{L.mark(uid, width=mark_w, title="Tero Games")}{L.word(font)}</span>')


def lock_h(uid, h=76, font='34px', c1=L.CREAM, c2=L.AMBER):
    return (f'<span style="display: inline-flex; align-items: center; gap: {round(h * 0.16)}px">{L.mark(uid, height=h)}{L.word(font, c1, c2)}</span>')


def sw(c, name):
    return f'<div class="sw"><i style="background: {c}"></i><div><b>{name}</b><span>{c}</span></div></div>'


HEAD = f'''<div style="display: flex; flex-direction: column; gap: 8px">
<span style="font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; font-size: 0.9rem; color: #CFF1F2">Componente</span>
<h1 class="disp" style="margin: 0; font-size: 3.4rem; line-height: 1">Logo de Tero Games</h1>
<p style="margin: 0; font-size: 1.2rem; color: #DDF6F6; max-width: 78ch">El mismo dibujo del splash del estudio: el pichón de tero recién salido, con la tapa del huevo de sombrero, parado en el nido. Está reconstruido con los trazos originales, no redibujado.</p>
</div>'''

ROW1 = f'''<div style="display: grid; grid-template-columns: 430px minmax(0, 1fr) 300px; gap: 28px">
<div style="display: flex; flex-direction: column; gap: 12px">
<div class="pan" style="height: 420px; background: {SPLASH}">{glow(360)}{lock_v("c0a")}</div>
<span class="cap">Principal · vertical. Igual al splash, sobre fondo oscuro.</span>
</div>
<div style="display: flex; flex-direction: column; gap: 12px">
<div class="pan" style="height: 129px; background: {SPLASH}">{lock_h("c0b", 88, "42px")}</div>
<div class="pan" style="height: 129px; background: {SKY}"><span style="display: inline-flex; align-items: center; padding: 10px 30px 10px 16px; border-radius: 999px; background: {GLASS}; box-shadow: 0 14px 30px rgba(3, 24, 40, 0.35)">{lock_h("c0c", 70, "32px")}</span></div>
<div class="pan" style="height: 129px; background: #FFF4E0">{lock_h("c0d", 88, "42px", "#2A1E22", "#C97A12")}</div>
<span class="cap">Horizontal. Arriba sobre oscuro; al medio en el header de la landing (píldora oscura sobre el cielo); abajo sobre claro, con «Tero» en #2A1E22 y «Games» en #C97A12.</span>
</div>
<div style="display: flex; flex-direction: column; gap: 12px">
<div class="pan" style="height: 420px; background: {SPLASH}; flex-direction: column; gap: 22px">
{L.head("c0h1", 150)}
<div style="display: flex; align-items: flex-end; gap: 18px">{L.head("c0h2", 72)}{L.head("c0h3", 48)}{L.head("c0h4", 32)}</div>
<div style="display: flex; align-items: flex-end; gap: 18px">{L.head("c0h5", 72, "#F2B84B", "#2A1E22")}{L.head("c0h6", 48, "#FFF4E0", "#2A1E22")}{L.head("c0h7", 32, "#0A4874", "#F3FFFB")}</div>
</div>
<span class="cap">Avatar. El mismo dibujo recortado a la cabeza: favicon, ícono y tamaños chicos (menos de 56 px de alto).</span>
</div>
</div>'''

STEPS = [('Nido, parte de atrás', 'El óvalo oscuro del fondo del nido.'),
         ('Cáscara rota', 'La mitad de abajo del huevo, caída hacia la izquierda, girada 30°.'),
         ('Pichón', 'Patas, cuerpo y cabeza. La tapa del huevo va de sombrero.'),
         ('Nido, parte de adelante', 'El borde y las pajitas tapan las patas.')]
steps = ''.join(f'''<div style="display: flex; flex-direction: column; align-items: center; gap: 10px; text-align: center">
<div class="pan" style="width: 100%; height: 170px; background: {SPLASH}">{L.mark(f"c0s{i}", width=170, layers=i + 1)}</div>
<div style="display: flex; align-items: center; gap: 10px"><span class="num">{i + 1}</span><span class="disp" style="font-size: 1.15rem">{t}</span></div>
<p style="margin: 0; font-size: 0.95rem; color: #DDF6F6; max-width: 26ch">{d}</p>
</div>''' for i, (t, d) in enumerate(STEPS))
ROW2 = f'''<div style="display: flex; flex-direction: column; gap: 14px">
<h2 class="disp h2">Cómo se arma, de atrás hacia adelante</h2>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px">{steps}</div>
</div>'''

COLORS = [('#E9D7B9', 'Plumón'), ('#FFF7EA', 'Pecho y cara'), ('#3A2E2A', 'Copete y collar'), ('#2A1E22', 'Contorno'),
          ('#E0666D', 'Pico y ojo'), ('#E58C96', 'Patas'), ('#B7AA7C', 'Cáscara'), ('#3C3228', 'Pintas'),
          ('#A98557', 'Nido'), ('#6E5432', 'Pajitas'), ('#FFF4E0', '«Tero»'), ('#F2B84B', '«Games»')]
ROW3 = f'''<div style="display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.9fr) minmax(0, 1fr); gap: 40px">
<div style="display: flex; flex-direction: column; gap: 14px">
<h2 class="disp h2">Colores</h2>
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px 14px">{"".join(sw(c, n) for c, n in COLORS)}</div>
</div>
<div style="display: flex; flex-direction: column; gap: 12px">
<h2 class="disp h2">Letra</h2>
<div class="pan" style="height: 96px; background: {SPLASH}">{L.word("50px")}</div>
<p style="margin: 0; color: #DDF6F6">Fredoka 700. Entre «Tero» y «Games» va un aire de 0,22 em (12 px a 54 px). Sin mayúsculas sostenidas ni contorno.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 10px">
<h2 class="disp h2">Uso</h2>
<span class="li">Alrededor, un aire libre igual al alto del sombrero.</span>
<span class="li">Marca completa: 56 px de alto como mínimo. Más chico, va el avatar.</span>
<span class="li">No se recolorea el pichón ni se le saca el contorno.</span>
<span class="li">En el header parpadea cada 5 segundos y respira apenas. Nada más.</span>
<span class="li">Fuente: Splash T4 del Kiosco de Don Néstor.</span>
</div>
</div>'''

BODY = (f'<div style="width: 1440px; height: 1480px; box-sizing: border-box; padding: 56px 64px; background: linear-gradient(#1795AB, #0E6690 45%, #0A4874); color: {FOAM}; '
        f"font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.45; display: flex; flex-direction: column; gap: 34px; overflow: hidden\">{HEAD}{ROW1}{ROW2}{ROW3}</div>")

html = page('Componentes · Logo', FONTS, CSS, BODY, 1480)
pg.save('C0-Logo.dc.html', html)
print('ok', len(html))
