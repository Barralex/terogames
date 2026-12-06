"""G3 · Vitrina: the page of one game. The board is page(TEMPLATE)."""
import sys
import numpy as np
import world as W
from world import lin, rad, f
import w3 as M
import bottle as B
import gsite as G
import pg
import lang as LG

FOAM = G.FOAM; SUNY = G.SUNY
T = 15
LEAD = '[Una línea que cuenta de qué va el juego y por qué te hace bien un rato.]'
CAR_MS = 4600
PRIVACY = 'P1-Carta.dc.html'

TEMPLATE = {
    'name': '[Nombre del juego]', 'genre': '[Género]', 'tagline': LEAD,
    'captures': ['', '', ''],
    'description': ['[Primer párrafo: qué haces en el juego, contado simple. Dos o tres oraciones.]',
                    '[Segundo párrafo: para quién es y qué lo hace distinto.]'],
    'ficha': [('Género', '[Género]'), ('Plataforma', '[Android]'), ('Idioma', '[Español]'), ('Precio', '[Gratis]'), ('Edad', '[Todas]')],
    'scenes': [{'title': f'[Verbo {n}]', 'text': '[Una línea corta: qué haces en este paso y qué te llevas.]', 'img': ''} for n in (1, 2)]
              + [{'title': '[Verbo 3]', 'text': '[Antes y después: arrastra la cortina para comparar.]', 'img': '', 'compare': {'before': '', 'after': ''}}]
              + [{'title': f'[Verbo {n}]', 'text': '[Una línea corta: qué haces en este paso y qué te llevas.]', 'img': ''} for n in (4, 5)],
    'trailer': {'id': '', 'img': ''},
    'closing': '[Frase de cierre que invita a jugar]',
}
BOARD_START = 2   # the canvas opens on the before and after, the new part of the board
SCENE_PALS = ['day', 'dusk', 'gold', 'night', 'day', 'dusk']
TXT = {
    'es': {'shot': 'Captura', 'shot_of': 'Captura de {name}', 'main': 'Captura principal', 'main_of': 'Captura principal de {name}',
           'cap_n': 'Captura {n} de {name}', 'step': 'Paso {n}', 'see': 'Ver el paso {n}', 'see_t': 'Ver el paso {n}: {t}', 'of': ' de {total}',
           'curtain': '{label}: mueve la cortina entre el antes y el después', 'before': 'Antes', 'after': 'Después',
           'privacy': 'Privacidad', 'policy': 'Ver política', 'kick': 'El juego', 'about': 'De qué va', 'go': 'Ir al paso {k}',
           'how': 'Así se juega', 'carousel': 'carrusel', 'prev': 'Paso anterior', 'next': 'Paso siguiente', 'trailer': 'Tráiler',
           'final': 'Final', 'more': 'Más juegos', 'stepwise': 'Paso a paso',
           'steps': {1: 'Un paso', 2: 'Dos pasos', 3: 'Tres pasos', 4: 'Cuatro pasos', 5: 'Cinco pasos', 6: 'Seis pasos'}},
    'en': {'shot': 'Screenshot', 'shot_of': 'Screenshot of {name}', 'main': 'Main screenshot', 'main_of': 'Main screenshot of {name}',
           'cap_n': 'Screenshot {n} of {name}', 'step': 'Step {n}', 'see': 'Show step {n}', 'see_t': 'Show step {n}: {t}', 'of': ' of {total}',
           'curtain': '{label}: move the curtain between before and after', 'before': 'Before', 'after': 'After',
           'privacy': 'Privacy', 'policy': 'Read the policy', 'kick': 'The game', 'about': 'What it is about', 'go': 'Go to step {k}',
           'how': 'How to play', 'carousel': 'carousel', 'prev': 'Previous step', 'next': 'Next step', 'trailer': 'Trailer',
           'final': 'Your turn', 'more': 'More games', 'stepwise': 'Step by step',
           'steps': {1: 'One step', 2: 'Two steps', 3: 'Three steps', 4: 'Four steps', 5: 'Five steps', 6: 'Six steps'}},
}
STEPS = TXT['es']['steps']
MUSTARD = '#E9B949'; NAVY = '#1D2340'


def kelp_row(seed, n, hr, col, sw, w, H=420):
    r = np.random.default_rng(seed)
    s = ''
    for i in range(n):
        x = (i + r.uniform(.2, .8)) * 1440 / n
        stm, lv = W.kelp(x, H + 10, r.uniform(*hr), r, w=w)
        s += f'<g class="kp k{i % 3}"><path d="{stm}" style="fill: none; stroke: {col}; stroke-width: {sw}; stroke-linecap: round"></path>' + ''.join(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({f(rot)} {f(cx)} {f(cy)})" style="fill: {col}"></ellipse>' for cx, cy, rx, ry, rot in lv) + '</g>'
    return s


def compare(n, pal, scene, label, t=TXT['es'], lang='es'):
    """Before and after on one phone. carousel.js moves --x; without it the split stays at 50%."""
    ba = scene['compare']
    after = G.phone(f"g3p{n}", pal, label, width="100%", seed=80 + n, img=ba['after'] or None, lang=lang)
    if ba['before']:
        before = f'<img src="{ba["before"]}" alt="" decoding="async">'
    else:
        before = f'<svg viewBox="0 0 242 538" preserveAspectRatio="xMidYMid slice">{G.art(f"g3p{n}b", "night", (242, 538), 70 + n)}</svg>'
    knob = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M9 6L3 12L9 18M15 6L21 12L15 18" '
            f'style="fill: none; stroke: {NAVY}; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round"></path></svg>')
    curtain = t['curtain'].format(label=label)
    return (f'<input class="barange" type="range" min="0" max="100" step="1" value="50" aria-label="{curtain}">'
            f'{after}<span class="bascr" aria-hidden="true"><span class="babef">{before}</span>'
            f'<span class="batag batb">{t["before"]}</span><span class="batag bata">{t["after"]}</span>'
            f'<span class="badiv"><span class="baknob">{knob}</span></span></span>')


def slide(n, pal, scene, name, total, single=False, lang='es'):
    t = TXT[LG.pick(lang)]
    k = n - 1
    label = (scene['title'] or t['cap_n'].format(n=n, name=name)) if (scene['img'] or scene.get('compare')) else t['step'].format(n=n)
    ba = scene.get('compare')
    if ba:
        ph = compare(n, pal, scene, label, t, lang)
    else:
        ph = G.phone(f"g3p{n}", pal, label, width="100%", seed=80 + n, img=scene['img'] or None, lang=lang)
    title = f'\n<h3 class="disp sltt">{scene["title"]}</h3>' if scene['title'] else ''
    text = f'\n<p style="margin: 10px 0 0; font-size: 1.12rem; color: #DDF6F6">{scene["text"]}</p>' if scene['text'] else ''
    see = t['see_t'].format(n=n, t=scene['title']) if scene['title'] else t['see'].format(n=n)
    if ba:
        go = '' if single else f' onClick="{{{{ go{k} }}}}"'
        box = f'<div class="slb ba" data-ba="1"{go}>{ph}</div>'
    elif single:
        box = f'<div class="slb" style="cursor: default">{ph}</div>'
    else:
        box = f'<button class="slb" type="button" onClick="{{{{ go{k} }}}}" aria-label="{see}">{ph}</button>'
    cls = f'sl s{n}' if single else f'sl s{n} {{{{ c{k} }}}}'
    num = f'<p class="stepn">{n}<span class="vh">{t["of"].format(total=total)}</span></p>' if total > 1 else ''
    return f'''<div class="{cls}" role="listitem">
{box}
<div class="sltx">
{num}{title}{text}
</div>
</div>'''


def P(x, y, sc, op, z):
    return f'transform:translateX({x}) translateY({y}px) scale({sc});opacity:{op};z-index:{z}'


C0 = P('0px', 0, 1, 1, 3); R1 = P('var(--v)', 30, .7, .6, 1); L1 = P('calc(var(--v) * -1)', 30, .7, .6, 1)
HID = P('0px', 30, .5, 0, 0) + ';pointer-events:none'


def positions(n):
    pos = [HID] * n
    if n >= 3:
        pos[n - 1] = L1
    if n >= 2:
        pos[1] = R1
    if n >= 1:
        pos[0] = C0
    return pos


def css(scenes=3, ficha=6):
    pos = positions(scenes)
    rules = ''.join(f'.cf:not(.live) .s{k + 1},.cf.live .p{k}{{{pos[k]}}}' for k in range(scenes))
    c6 = max(1, ficha); c3 = min(c6, 3); c2 = min(c6, 2)
    return f'''.night{{position:relative;isolation:isolate;background:linear-gradient(180deg,#0C2E60 0%,#0A2552 26%,#071A40 58%,#040D26 100%);overflow:clip;display:flow-root}}
.plank{{position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(rgba(127,245,228,.95) 1.2px,transparent 2px),radial-gradient(rgba(127,245,228,.6) 1px,transparent 1.8px),radial-gradient(rgba(201,182,255,.8) 1.3px,transparent 2.1px);background-size:210px 250px,330px 290px,470px 410px;background-position:0 0,90px 130px,200px 60px;animation:snow 90s linear infinite,glim 5s ease-in-out infinite alternate}}
@keyframes glim{{from{{opacity:.35}}to{{opacity:.8}}}}
.moonsh{{position:absolute;left:50%;top:0;width:min(1200px,160vw);height:1000px;transform:translateX(-50%);pointer-events:none;background:radial-gradient(50% 100% at 50% 0%,rgba(140,190,255,.34),rgba(140,190,255,0) 70%)}}
.fan{{position:relative;width:min(760px,100%);height:620px;margin:60px auto 0}}
.fan .glow{{position:absolute;left:50%;top:46%;width:620px;height:620px;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(closest-side,rgba(127,245,228,.34),rgba(127,245,228,0))}}
.fan .p0{{position:absolute;left:50%;top:0;width:270px;margin-left:-135px;z-index:2}}
.fan .p1{{position:absolute;left:50%;top:70px;width:230px;margin-left:calc(-115px - min(200px, 26vw));rotate:-9deg;opacity:.92}}
.fan .p2{{position:absolute;left:50%;top:70px;width:230px;margin-left:calc(-115px + min(200px, 26vw));rotate:9deg;opacity:.92}}
.ficrow{{margin:0;display:grid;grid-template-columns:repeat({c6},minmax(0,1fr));gap:0;border-top:1.5px dashed rgba(233,255,251,.3);border-bottom:1.5px dashed rgba(233,255,251,.3)}}
.ficrow div{{padding:18px 14px;text-align:center}}.ficrow dt{{font-weight:600;color:#A9C6E8;font-size:.95rem}}.ficrow dd{{margin:4px 0 0;font-weight:700;color:{FOAM}}}
.ficrow a{{color:{SUNY};text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:4px}}.ficrow a:hover{{color:#FFE7A0}}
@media (max-width:900px){{.ficrow{{grid-template-columns:repeat({c3},minmax(0,1fr))}}}}@media (max-width:520px){{.ficrow{{grid-template-columns:repeat({c2},minmax(0,1fr))}}}}
.cf{{--v:clamp(120px,24vw,330px);position:relative;height:850px;max-width:1100px;margin:0 auto}}
.sl{{position:absolute;left:50%;top:0;width:250px;margin-left:-125px;transform-origin:50% 40%;transition:transform .85s cubic-bezier(.3,.85,.3,1),opacity .6s ease}}
{rules}
.slb{{display:block;width:100%;padding:0;border:none;background:none;cursor:pointer}}
.sltx{{width:420px;margin:26px 0 0 -85px;text-align:center;opacity:0;transition:opacity .45s ease}}.cf:not(.live) .s1 .sltx,.cf.live .p0 .sltx{{opacity:1}}
.stepn{{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;margin:0;border-radius:50%;background:{SUNY};color:{NAVY};font-weight:800;font-size:1.15rem;box-shadow:0 0 0 4px rgba(255,214,107,.22)}}
.sltt{{margin:10px 0 0;font-size:clamp(2.4rem,4.6vw,3.4rem);line-height:1;color:{FOAM};text-shadow:0 0 40px rgba(127,245,228,.35)}}
.vh{{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}}
.cf .carb{{top:226px}}.cf .carb-l{{left:max(6px,calc(50% - var(--v) - 176px))}}.cf .carb-r{{right:max(6px,calc(50% - var(--v) - 176px))}}
.ba{{--x:50%;position:relative;cursor:ew-resize;touch-action:pan-y;-webkit-user-select:none;user-select:none}}
.bascr{{position:absolute;left:4.167%;top:1.964%;width:91.667%;height:96.071%;border-radius:11.74% / 5.54%;overflow:hidden;pointer-events:none}}
.babef{{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--x)) 0 0)}}.babef img,.babef svg{{display:block;width:100%;height:100%;object-fit:cover}}
.badiv{{position:absolute;top:0;bottom:0;left:var(--x);width:4px;margin-left:-2px;background:{MUSTARD};box-shadow:0 0 0 1.5px rgba(29,35,64,.5)}}
.baknob{{position:absolute;left:50%;top:50%;width:42px;height:42px;margin:-21px 0 0 -21px;border-radius:50%;background:{MUSTARD};box-shadow:0 0 0 4px {NAVY},0 8px 16px rgba(2,16,34,.45);display:flex;align-items:center;justify-content:center}}
.batag{{position:absolute;bottom:13%;padding:3px 10px;border-radius:999px;background:rgba(29,35,64,.82);color:#F3E6C4;font-size:.78rem;font-weight:700;letter-spacing:.04em}}.batb{{left:10px}}.bata{{right:10px}}
.barange{{position:absolute;width:1px;height:1px;margin:0;padding:0;opacity:0;pointer-events:none}}.ba:not(.live) .barange{{display:none}}
.ba:focus-within .baknob{{outline:3px solid {SUNY};outline-offset:4px}}
@media (max-width:520px){{.sltx{{width:300px;margin-left:-25px}}}}
'''


def page(game=None, privacy=PRIVACY, more=(), lang='es', alt=None):
    """Returns (css, body). Starts from a clean world so the same game gives the same bytes."""
    game = game or TEMPLATE
    lang = LG.pick(lang)
    t = TXT[lang]
    W.reset()
    rng = np.random.default_rng(31)
    name = game['name']
    scenes = game['scenes']
    n = len(scenes)

    # Past 1440 px these layers outgrow their height; let them overflow, .night clips.
    kelp = (f'<svg viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style="position: absolute; left: 0; bottom: 0; width: 100%; height: 420px; overflow: visible; pointer-events: none">'
            f'<defs>{lin("g3fl", [(0, "#06183C", 0), (1, "#030B22", 1)])}</defs>'
            f'<g style="opacity: 0.55">{kelp_row(4, 11, (140, 260), "#0B3A5E", 5, .8)}</g>{kelp_row(5, 9, (200, 340), "#0E5A6E", 7, 1.1)}'
            '<rect y="300" width="1440" height="120" fill="url(#g3fl)"></rect></svg>')
    jel = (f'<svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMin slice" aria-hidden="true" style="position: absolute; left: 0; top: 0; width: 100%; height: 900px; overflow: visible; pointer-events: none">'
           f'{M.jelly("g3jA", 150, 520, 1.25, "#7FF5E4", 0)}{M.jelly("g3jB", 1300, 330, 1.0, "#C9B6FF", 1)}{M.jelly("g3jC", 1190, 700, .6, "#FFA6D2", 2)}{G.bubbles(14, 1440, 120, 860, rng)}</svg>')
    jel2 = (f'<svg viewBox="0 0 1440 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none">'
            f'{M.jelly("g3jD", 110, 200, .8, "#C9B6FF", 1)}{M.jelly("g3jE", 1340, 480, 1.0, "#7FF5E4", 2)}{G.bubbles(10, 1440, 80, 660, rng)}</svg>')

    play_url = game.get('play_url')
    # The badge says "get it", so only a published game with a real listing carries it. The board is unpublished.
    badge = game.get('published') is True and G.is_store(play_url)
    coming = game.get('published') is not True
    if badge:
        store = G.stores(center=True, href=play_url, lang=lang)
    else:
        store = G.soon(center=True, lang=lang) if coming else ''
    cap = game['captures']
    lead = (f'<p style="margin: 22px 0 30px; font-size: 1.36rem; font-weight: 500; max-width: 34ch; color: #E4F2FF">{game["tagline"]}</p>'
            if game['tagline'] else '<div style="height: 30px"></div>')
    hero = f'''<section style="position: relative; z-index: 3; max-width: 980px; margin: 0 auto; box-sizing: border-box; padding: 80px clamp(20px, 4vw, 40px) 40px; text-align: center; display: flex; flex-direction: column; align-items: center">
{G.chips(center=True, genre=game.get('genre'))}
<h1 class="disp" style="margin: 22px 0 0; font-size: clamp(3rem, 7vw, 6.4rem); line-height: 0.94; text-shadow: 0 0 60px rgba(127, 245, 228, 0.35)">{name}</h1>
{lead}
{store}
<div class="fan">
<span class="glow" aria-hidden="true"></span>
<div class="p1"><div class="fl2">{G.phone("g3h1", "dusk", t['shot_of'].format(name=name) if cap[1] else t['shot'], width="100%", seed=91, img=cap[1] or None, lang=lang)}</div></div>
<div class="p2"><div class="fl3">{G.phone("g3h2", "day", t['shot_of'].format(name=name) if cap[2] else t['shot'], width="100%", seed=92, img=cap[2] or None, lang=lang)}</div></div>
<div class="p0"><div class="fl">{G.phone("g3h0", "night", t['main_of'].format(name=name) if cap[0] else t['main'], width="100%", seed=90, img=cap[0] or None, lang=lang)}</div></div>
</div>
</section>'''

    rows = list(game['ficha'])
    if privacy:
        rows.append((t['privacy'], f'<a href="{privacy}">{t["policy"]}</a>'))
    about = ''
    if game['description'] or rows:
        paras = ''.join(f'\n<p style="margin: {18 if k == 0 else 14}px 0 0; font-size: 1.2rem; color: #DDEBFA">{t}</p>' for k, t in enumerate(game['description']))
        text = f'''<div class="rv" style="max-width: 760px; margin: 0 auto; text-align: center">
<p class="kick" style="color: {SUNY}">{t['kick']}</p>
<h2 class="disp" style="margin: 10px 0 0; font-size: clamp(2.2rem, 4vw, 3.4rem); line-height: 1">{t['about']}</h2>{paras}
</div>
''' if game['description'] else ''
        fic = ('<div class="rv" style="max-width: 980px; margin: ' + ('50px' if text else '0') + ' auto 0"><dl class="ficrow">'
               + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl></div>\n') if rows else ''
        about = f'''
<section style="position: relative; z-index: 3; padding: 60px clamp(20px, 4vw, 40px) 90px">
{text}{fic}</section>
'''

    play = ''
    if n:
        slides = '\n'.join(slide(k + 1, SCENE_PALS[k % len(SCENE_PALS)], s, name, n, single=n == 1, lang=lang) for k, s in enumerate(scenes))
        if n == 1:
            car = f'''<div class="cf" style="z-index: 3">
<div role="list">
{slides}
</div>
</div>'''
        else:
            dots = ''.join(f'<button class="cdot {{{{ d{k} }}}}" type="button" onClick="{{{{ go{k} }}}}" aria-label="{t['go'].format(k=k + 1)}"></button>' for k in range(n))
            car = f'''<div class="cf {{{{ live }}}}" style="z-index: 3" role="group" aria-roledescription="{t['carousel']}" aria-label="{t['how']}" onMouseEnter="{{{{ hold }}}}" onMouseLeave="{{{{ release }}}}" onTouchStart="{{{{ ts }}}}" onTouchEnd="{{{{ te }}}}">
<button class="carb carb-l" type="button" onClick="{{{{ prev }}}}" aria-label="{t['prev']}">{pg.ARROW_L}</button>
<div role="list">
{slides}
</div>
<button class="carb carb-r" type="button" onClick="{{{{ next }}}}" aria-label="{t['next']}">{pg.ARROW_R}</button>
<div class="cdots">{dots}</div>
</div>'''
        play = f'''
<section style="position: relative; padding: 30px clamp(20px, 4vw, 40px) 40px">
{jel2}
<div class="rv" style="position: relative; z-index: 3; text-align: center; margin-bottom: 50px"><p class="kick" style="color: {SUNY}">{t['steps'].get(n, t['stepwise'])}</p><h2 class="disp" style="margin: 10px 0 0; font-size: clamp(2.2rem, 4vw, 3.4rem); line-height: 1">{t['how']}</h2></div>
{car}
</section>
'''

    tr = game['trailer']
    if tr:
        trailer = f'''
<section style="position: relative; z-index: 3; padding: 20px clamp(20px, 4vw, 40px) 110px">
<div class="rv" style="max-width: 860px; margin: 0 auto">{G.wide("g3t", "night", t['trailer'], seed=95, img=tr.get('img') or None, yt_id=tr.get('id') or None, lang=lang)}</div>
</section>
'''
    else:
        trailer = '\n<div style="height: 90px"></div>\n'

    others = ''
    if more:
        others = ('\n<div class="rv" style="position: relative; z-index: 3; margin: 70px auto 0; padding: 0 clamp(20px, 4vw, 40px) 90px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 34px">'
                  f'<p class="kick" style="color: #A9C6E8">{t["more"]}</p>{G.more_games(names=more, pid="g3m")}</div>')

    body = f'''<div class="{{{{ rootCls }}}}" style="position: relative; background: #040D26; color: {FOAM}; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.5; overflow: clip; display: flow-root">
<div class="night">
<div class="moonsh" aria-hidden="true"></div>
<div class="plank" aria-hidden="true"></div>
{jel}
{G.header(lang=lang, alt=alt)}

{hero}
{about}{play}{trailer}
<footer id="final" style="position: relative; min-height: 660px; display: flex; flex-direction: column; justify-content: space-between">
{kelp}
<div style="position: relative; z-index: 3; max-width: 820px; margin: 0 auto; padding: 10px clamp(20px, 4vw, 40px) 0; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 18px">
<p class="kick rv" style="color: {SUNY}">{t['final']}</p>
<h2 class="disp rv" style="margin: 0; font-size: clamp(2.4rem, 4.8vw, 4.2rem); line-height: 1; text-shadow: 0 0 60px rgba(127, 245, 228, 0.3)">{game['closing']}</h2>
{f'<div class="rv" style="margin-top: 10px">{store}</div>' if store else ''}
</div>{others}
{G.footline(legal=G.trademark(lang) if badge else (G.trademark(lang, logo=False) if coming else ''), lang=lang)}
</footer>
</div>
</div>'''
    return css(n, len(rows)) + pg.CAR_CSS + (G.badge_css(lang) if badge else '') + (G.SOON_CSS if coming else ''), body


def carousel(game):
    return CAR_MS if len(game['scenes']) >= 2 else None


if __name__ == '__main__':
    page_css, body = page()
    G.write('G3-Vitrina.dc.html', 'Plantilla de juego · Vitrina', page_css, body, sys.argv[1] if len(sys.argv) > 1 else 4030, pg.logic_carousel(len(TEMPLATE['scenes']), CAR_MS, start=BOARD_START))
