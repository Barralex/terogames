"""G3 · Vitrina: night water, everything centred. Three phones fan out in the hero and the scenes pass
one at a time in a carousel with depth, like a console menu."""
import sys
import numpy as np
import world as W
from world import lin, rad, f
import w3 as M
import bottle as B
import gsite as G
import pg

W.reset()
FOAM = G.FOAM; SUNY = G.SUNY
rng = np.random.default_rng(31)
T = 15


def kelp_row(seed, n, hr, col, sw, w, H=420):
    r = np.random.default_rng(seed)
    s = ''
    for i in range(n):
        x = (i + r.uniform(.2, .8)) * 1440 / n
        stm, lv = W.kelp(x, H + 10, r.uniform(*hr), r, w=w)
        s += f'<g class="kp k{i % 3}"><path d="{stm}" style="fill: none; stroke: {col}; stroke-width: {sw}; stroke-linecap: round"></path>' + ''.join(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({f(rot)} {f(cx)} {f(cy)})" style="fill: {col}"></ellipse>' for cx, cy, rx, ry, rot in lv) + '</g>'
    return s


KELP = (f'<svg viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style="position: absolute; left: 0; bottom: 0; width: 100%; height: 420px; pointer-events: none">'
        f'<defs>{lin("g3fl", [(0, "#06183C", 0), (1, "#030B22", 1)])}</defs>'
        f'<g style="opacity: 0.55">{kelp_row(4, 11, (140, 260), "#0B3A5E", 5, .8)}</g>{kelp_row(5, 9, (200, 340), "#0E5A6E", 7, 1.1)}'
        '<rect y="300" width="1440" height="120" fill="url(#g3fl)"></rect></svg>')
JEL = (f'<svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMin slice" aria-hidden="true" style="position: absolute; left: 0; top: 0; width: 100%; height: 900px; pointer-events: none">'
       f'{M.jelly("g3jA", 150, 520, 1.25, "#7FF5E4", 0)}{M.jelly("g3jB", 1300, 330, 1.0, "#C9B6FF", 1)}{M.jelly("g3jC", 1190, 700, .6, "#FFA6D2", 2)}{G.bubbles(14, 1440, 120, 860, rng)}</svg>')
JEL2 = (f'<svg viewBox="0 0 1440 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none">'
        f'{M.jelly("g3jD", 110, 200, .8, "#C9B6FF", 1)}{M.jelly("g3jE", 1340, 480, 1.0, "#7FF5E4", 2)}{G.bubbles(10, 1440, 80, 660, rng)}</svg>')


def slide(n, pal):
    k = n - 1
    return f'''<div class="sl s{n} {{{{ c{k} }}}}" role="listitem">
<button class="slb" type="button" onClick="{{{{ go{k} }}}}" aria-label="Ver la escena {n}">{G.phone(f"g3p{n}", pal, f"Captura {n}", width="100%", seed=80 + n)}</button>
<div class="sltx">
<p class="kick" style="color: {SUNY}">Escena {n}</p>
<h3 class="disp" style="margin: 8px 0 0; font-size: 1.9rem; line-height: 1.08">[Título de la escena {n}]</h3>
<p style="margin: 10px 0 0; font-size: 1.1rem; color: #DDF6F6">[Qué muestra esta captura y qué hace el jugador acá.]</p>
</div>
</div>'''


def P(x, y, sc, op, z):
    return f'transform:translateX({x}) translateY({y}px) scale({sc});opacity:{op};z-index:{z}'


C0 = P('0px', 0, 1, 1, 3); R1 = P('var(--v)', 30, .7, .6, 1); L1 = P('calc(var(--v) * -1)', 30, .7, .6, 1)
POS3 = [C0, R1, L1]
rules = ''.join(f'.cf:not(.live) .s{k + 1},.cf.live .p{k}{{{POS3[k]}}}' for k in range(3))
DOTS3 = ''.join(f'<button class="cdot {{{{ d{k} }}}}" type="button" onClick="{{{{ go{k} }}}}" aria-label="Ir a la escena {k + 1}"></button>' for k in range(3))

CSS = f'''.night{{position:relative;isolation:isolate;background:linear-gradient(180deg,#0C2E60 0%,#0A2552 26%,#071A40 58%,#040D26 100%);overflow:clip;display:flow-root}}
.plank{{position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(rgba(127,245,228,.95) 1.2px,transparent 2px),radial-gradient(rgba(127,245,228,.6) 1px,transparent 1.8px),radial-gradient(rgba(201,182,255,.8) 1.3px,transparent 2.1px);background-size:210px 250px,330px 290px,470px 410px;background-position:0 0,90px 130px,200px 60px;animation:snow 90s linear infinite,glim 5s ease-in-out infinite alternate}}
@keyframes glim{{from{{opacity:.35}}to{{opacity:.8}}}}
.moonsh{{position:absolute;left:50%;top:0;width:min(1200px,160vw);height:1000px;transform:translateX(-50%);pointer-events:none;background:radial-gradient(50% 100% at 50% 0%,rgba(140,190,255,.34),rgba(140,190,255,0) 70%)}}
.fan{{position:relative;width:min(760px,100%);height:620px;margin:60px auto 0}}
.fan .glow{{position:absolute;left:50%;top:46%;width:620px;height:620px;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(closest-side,rgba(127,245,228,.34),rgba(127,245,228,0))}}
.fan .p0{{position:absolute;left:50%;top:0;width:270px;margin-left:-135px;z-index:2}}
.fan .p1{{position:absolute;left:50%;top:70px;width:230px;margin-left:calc(-115px - min(200px, 26vw));rotate:-9deg;opacity:.92}}
.fan .p2{{position:absolute;left:50%;top:70px;width:230px;margin-left:calc(-115px + min(200px, 26vw));rotate:9deg;opacity:.92}}
.ficrow{{margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0;border-top:1.5px dashed rgba(233,255,251,.3);border-bottom:1.5px dashed rgba(233,255,251,.3)}}
.ficrow div{{padding:18px 14px;text-align:center}}.ficrow dt{{font-weight:600;color:#A9C6E8;font-size:.95rem}}.ficrow dd{{margin:4px 0 0;font-weight:700;color:{FOAM}}}
.cf{{--v:clamp(120px,24vw,330px);position:relative;height:850px;max-width:1100px;margin:0 auto}}
.sl{{position:absolute;left:50%;top:0;width:250px;margin-left:-125px;transform-origin:50% 40%;transition:transform .85s cubic-bezier(.3,.85,.3,1),opacity .6s ease}}
{rules}
.slb{{display:block;width:100%;padding:0;border:none;background:none;cursor:pointer}}
.sltx{{width:360px;margin:26px 0 0 -55px;text-align:center;opacity:0;transition:opacity .45s ease}}.cf:not(.live) .s1 .sltx,.cf.live .p0 .sltx{{opacity:1}}
.cf .carb{{top:226px}}.cf .carb-l{{left:max(6px,calc(50% - var(--v) - 176px))}}.cf .carb-r{{right:max(6px,calc(50% - var(--v) - 176px))}}
@media (max-width:520px){{.sltx{{width:300px;margin-left:-25px}}}}
'''

FIC = '<dl class="ficrow">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [('Género', '[Género]'), ('Plataforma', '[Android]'), ('Idioma', '[Español]'), ('Precio', '[Gratis]'), ('Edad', '[Todas]')]) + '</dl>'

BODY = f'''<div class="{{{{ rootCls }}}}" style="position: relative; background: #040D26; color: {FOAM}; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.5; overflow: clip; display: flow-root">
<div class="night">
<div class="moonsh" aria-hidden="true"></div>
<div class="plank" aria-hidden="true"></div>
{JEL}
{G.header()}

<section style="position: relative; z-index: 3; max-width: 980px; margin: 0 auto; box-sizing: border-box; padding: 80px clamp(20px, 4vw, 40px) 40px; text-align: center; display: flex; flex-direction: column; align-items: center">
{G.chips(center=True)}
<h1 class="disp" style="margin: 22px 0 0; font-size: clamp(3rem, 7vw, 6.4rem); line-height: 0.94; text-shadow: 0 0 60px rgba(127, 245, 228, 0.35)">[Nombre del juego]</h1>
<p style="margin: 22px 0 30px; font-size: 1.36rem; font-weight: 500; max-width: 34ch; color: #E4F2FF">[Una línea que cuenta de qué va el juego y por qué te hace bien un rato.]</p>
{G.stores(center=True)}
<div class="fan">
<span class="glow" aria-hidden="true"></span>
<div class="p1"><div class="fl2">{G.phone("g3h1", "dusk", "Captura", width="100%", seed=91)}</div></div>
<div class="p2"><div class="fl3">{G.phone("g3h2", "day", "Captura", width="100%", seed=92)}</div></div>
<div class="p0"><div class="fl">{G.phone("g3h0", "night", "Captura principal", width="100%", seed=90)}</div></div>
</div>
</section>

<section style="position: relative; z-index: 3; padding: 60px clamp(20px, 4vw, 40px) 90px">
<div class="rv" style="max-width: 760px; margin: 0 auto; text-align: center">
<p class="kick" style="color: {SUNY}">El juego</p>
<h2 class="disp" style="margin: 10px 0 0; font-size: clamp(2.2rem, 4vw, 3.4rem); line-height: 1">De qué va</h2>
<p style="margin: 18px 0 0; font-size: 1.2rem; color: #DDEBFA">[Primer párrafo: qué hacés en el juego, contado simple. Dos o tres oraciones.]</p>
<p style="margin: 14px 0 0; font-size: 1.2rem; color: #DDEBFA">[Segundo párrafo: para quién es y qué lo hace distinto.]</p>
</div>
<div class="rv" style="max-width: 980px; margin: 50px auto 0">{FIC}</div>
</section>

<section style="position: relative; padding: 30px clamp(20px, 4vw, 40px) 40px">
{JEL2}
<div class="rv" style="position: relative; z-index: 3; text-align: center; margin-bottom: 50px"><p class="kick" style="color: {SUNY}">Tres momentos</p><h2 class="disp" style="margin: 10px 0 0; font-size: clamp(2.2rem, 4vw, 3.4rem); line-height: 1">Así se juega</h2></div>
<div class="cf {{{{ live }}}}" style="z-index: 3" role="group" aria-roledescription="carrusel" aria-label="Así se juega" onMouseEnter="{{{{ hold }}}}" onMouseLeave="{{{{ release }}}}" onTouchStart="{{{{ ts }}}}" onTouchEnd="{{{{ te }}}}">
<button class="carb carb-l" type="button" onClick="{{{{ prev }}}}" aria-label="Escena anterior">{pg.ARROW_L}</button>
<div role="list">
{slide(1, "day")}
{slide(2, "dusk")}
{slide(3, "gold")}
</div>
<button class="carb carb-r" type="button" onClick="{{{{ next }}}}" aria-label="Escena siguiente">{pg.ARROW_R}</button>
<div class="cdots">{DOTS3}</div>
</div>
</section>

<section style="position: relative; z-index: 3; padding: 20px clamp(20px, 4vw, 40px) 110px">
<div class="rv" style="max-width: 860px; margin: 0 auto">{G.wide("g3t", "night", "Tráiler", seed=95)}</div>
</section>

<footer id="final" style="position: relative; min-height: 660px; display: flex; flex-direction: column; justify-content: space-between">
{KELP}
<div style="position: relative; z-index: 3; max-width: 820px; margin: 0 auto; padding: 10px clamp(20px, 4vw, 40px) 0; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 18px">
<p class="kick rv" style="color: {SUNY}">Final</p>
<h2 class="disp rv" style="margin: 0; font-size: clamp(2.4rem, 4.8vw, 4.2rem); line-height: 1; text-shadow: 0 0 60px rgba(127, 245, 228, 0.3)">[Frase de cierre que invita a jugar]</h2>
<div class="rv" style="margin-top: 10px">{G.stores(center=True)}</div>
</div>
{G.footline()}
</footer>
</div>
</div>'''

G.write('G3-Vitrina.dc.html', 'Plantilla de juego · Vitrina', CSS + pg.CAR_CSS, BODY, sys.argv[1] if len(sys.argv) > 1 else 4030, pg.logic_carousel(3, 4600))
