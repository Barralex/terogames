"""The page shell every board shares, the carousel logic and where the boards are written."""
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / 'canvas' / 'project'      # the mirror of the design canvas


def save(name, html):
    """Writes a board. UTF-8 and LF on every system, so a rebuild on Windows changes nothing."""
    (OUT / name).write_text(html, encoding='utf-8', newline='\n')

LOGIC0 = """class Component extends DCLogic {
renderVals() {
return {};
}
}"""

# Motion toggle shared by the animated pages: starts paused for people who ask their system for less motion.
LOGIC_MOTION = """class Component extends DCLogic {
componentDidMount() {
var rm = false;
try { rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
if (rm) { this.setState({ paused: true }); }
}
renderVals() {
var self = this;
var paused = !!(this.state && this.state.paused);
return {
rootCls: paused ? 'paused' : 'playing',
isPaused: paused,
isPlaying: !paused,
motionLabel: paused ? 'Reproducir animación' : 'Pausar animación',
toggleMotion: function () { self.setState({ paused: !paused }); }
};
}
}"""


def logic_carousel(n, ms=3800):
    """Motion state plus one carousel of n items: it moves by itself, and with the arrows, the dots, a tap on an item or a swipe."""
    return """class Component extends DCLogic {
componentDidMount() {
var self = this; var rm = false;
try { rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
if (rm) { this.setState({ paused: true }); }
this.timer = setInterval(function () {
var st = self.state || {};
if (self.hold || st.paused || (self.until && Date.now() < self.until)) { return; }
self.setState({ i: (st.i || 0) + 1 });
}, %d);
}
componentWillUnmount() { clearInterval(this.timer); }
renderVals() {
var self = this; var N = %d; var st = this.state || {};
var i = (((st.i || 0) %% N) + N) %% N; var paused = !!st.paused;
var go = function (k) { return function () { self.until = Date.now() + 9000; self.setState({ i: k }); }; };
var v = {
rootCls: paused ? 'paused' : 'playing',
live: 'live',
next: go(i + 1), prev: go(i - 1 + N),
hold: function () { self.hold = true; }, release: function () { self.hold = false; },
ts: function (e) { self.tx = e.touches && e.touches[0] ? e.touches[0].clientX : null; },
te: function (e) {
if (self.tx == null) { return; }
var x = e.changedTouches && e.changedTouches[0] ? e.changedTouches[0].clientX : self.tx;
var d = x - self.tx; self.tx = null;
if (d < -40) { go(i + 1)(); } else if (d > 40) { go(i - 1 + N)(); }
}
};
for (var k = 0; k < N; k++) { v['c' + k] = 'p' + ((((k - i) %% N) + N) %% N); v['go' + k] = go(k); v['d' + k] = k === i ? 'on' : 'off'; }
return v;
}
}""" % (ms, n)


ARROW_L = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M14.500 5L7.500 12L14.500 19" style="fill: none; stroke: currentColor; stroke-width: 2.8; stroke-linecap: round; stroke-linejoin: round"></path></svg>'
ARROW_R = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M9.500 5L16.500 12L9.500 19" style="fill: none; stroke: currentColor; stroke-width: 2.8; stroke-linecap: round; stroke-linejoin: round"></path></svg>'
CAR_CSS = '''.carb{position:absolute;z-index:6;width:56px;height:56px;border-radius:50%;border:none;display:flex;align-items:center;justify-content:center;cursor:pointer;color:#F3FFFB;background:rgba(255,255,255,.1);box-shadow:inset 0 0 0 1.5px rgba(233,255,251,.5),0 10px 22px rgba(2,16,34,.3);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);transition:background .2s ease,transform .2s ease,box-shadow .2s ease}
.carb:hover{background:rgba(255,255,255,.26);box-shadow:inset 0 0 0 1.5px #F3FFFB,0 10px 22px rgba(2,16,34,.3)}.carb:active{transform:scale(.92)}
.carb-r svg{animation:nudge 3.2s ease-in-out infinite}@keyframes nudge{0%,70%,100%{transform:translateX(0)}80%{transform:translateX(5px)}90%{transform:translateX(0)}}
.cdots{position:absolute;left:0;right:0;bottom:0;z-index:6;display:flex;justify-content:center;gap:2px}
.cdot{width:30px;height:44px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}
.cdot::before{content:"";width:9px;height:9px;border-radius:999px;background:rgba(233,255,251,.4);transition:width .3s ease,background .3s ease}
.cdot:hover::before{background:rgba(233,255,251,.8)}.cdot.on::before{width:24px;background:#F2B84B}'''


def _helm():
    """The ship's wheel that closes "Quién está al timón": eight spokes, loose handles, an amber hub.
    Drawn in currentColor, which HELM_CSS sets to wood brown; 24 units wide, to read at 20 px."""
    turn = [k * math.pi / 4 - math.pi / 2 for k in range(8)]
    spokes = ''.join(f'M0 0L{6.0 * math.cos(a):.2f} {6.0 * math.sin(a):.2f}' for a in turn)
    grips = ''.join(f'M{7.9 * math.cos(a):.2f} {7.9 * math.sin(a):.2f}L{10.6 * math.cos(a):.2f} {10.6 * math.sin(a):.2f}' for a in turn)
    return ('<svg class="helm" viewBox="-12 -12 24 24" aria-hidden="true">'
            f'<path d="{spokes}" style="fill: none; stroke: currentColor; stroke-width: 1.1; stroke-linecap: round"></path>'
            f'<path d="{grips}" style="fill: none; stroke: currentColor; stroke-width: 2.3; stroke-linecap: round"></path>'
            '<circle r="6" style="fill: none; stroke: currentColor; stroke-width: 1.8"></circle>'
            '<circle r="2.1" style="fill: #F2B84B; stroke: currentColor; stroke-width: 1.2"></circle></svg>')


HELM = _helm()
# It rocks a little, as if someone were steering, and gives a quarter turn under the pointer. Its still pose is upright.
# Wood brown, lighter on the water than on the chart paper of the privacy page so it reads on both.
HELM_CSS = '''.tim{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
.helm{color:#B5763A;width:1.5em;height:1.5em;flex:none;transition:rotate .8s cubic-bezier(.3,.85,.3,1);animation:helm 7s ease-in-out infinite}
.footd .helm,.pfoot .helm{color:#8A5A2B}.tim:hover .helm{rotate:90deg}
@keyframes helm{0%,100%{transform:rotate(0deg)}25%{transform:rotate(11deg)}75%{transform:rotate(-11deg)}}'''


def _flag_uy():
    """The flag of Uruguay that closes "Hecho en Uruguay", the counterpart of HELM in the same line.
    2:3, nine stripes white and blue, the white canton with the Sol de Mayo: the colors of the
    "Hecho en Uruguay" badge (icons.uruguay). All four corners are white, so a rounded white field
    gives the rounded corners with no clip path (and no id to clash). The hairline is currentColor."""
    blue = ''.join(f'<rect x="{x}" y="{y}" width="{27 - x}" height="2" style="fill: #0038A8"></rect>'
                   for x, y in ((10, 2), (10, 6), (0, 10), (0, 14)))
    rays = ''
    for k in range(16):
        a = math.radians(k * 22.5 - 90)
        r1, w = (4.3, 0.62) if k % 2 == 0 else (3.6, 0.5)
        tip = (5 + r1 * math.cos(a), 5 + r1 * math.sin(a))
        b1 = (5 + 1.6 * math.cos(a - w / 1.6), 5 + 1.6 * math.sin(a - w / 1.6))
        b2 = (5 + 1.6 * math.cos(a + w / 1.6), 5 + 1.6 * math.sin(a + w / 1.6))
        rays += f'M{b1[0]:.2f} {b1[1]:.2f}L{tip[0]:.2f} {tip[1]:.2f}L{b2[0]:.2f} {b2[1]:.2f}Z'
    return ('<svg class="uyf" viewBox="0 0 27 18" aria-hidden="true">'
            '<rect x="0" y="0" width="27" height="18" rx="1.8" style="fill: #FFFFFF"></rect>' + blue
            + f'<path d="{rays}" style="fill: #FCD116; stroke: #A66B00; stroke-width: 0.25; stroke-linejoin: round"></path>'
            '<circle cx="5" cy="5" r="1.9" style="fill: #FCD116; stroke: #A66B00; stroke-width: 0.35"></circle>'
            '<rect x="0.25" y="0.25" width="26.5" height="17.5" rx="1.6" style="fill: none; stroke: currentColor; stroke-width: 0.5"></rect></svg>')


FLAG_UY = _flag_uy()
# Static. As tall as a capital of the footer line and centred on it; the hairline is foam on the
# water and ink on the chart paper of the privacy page, so the white stripes keep an edge on both.
FLAG_CSS = '''.uy{display:inline-flex;align-items:center;gap:.45em;white-space:nowrap}
.uyf{width:1.35em;height:.9em;flex:none;color:rgba(243,255,251,.45);filter:drop-shadow(0 1px 1.5px rgba(2,16,34,.35))}
.footd .uyf,.pfoot .uyf{color:rgba(42,30,34,.38);filter:drop-shadow(0 1px 1px rgba(60,40,20,.22))}'''
# Every page that draws the footer line already loads HELM_CSS, so the flag rides with it.
HELM_CSS += '\n' + FLAG_CSS

# The year of the footer line. The boards keep it fixed; the site writes the year it is built in
# (site_page.site_year), so the line never needs a manual update.
YEAR = 2026


def copyright(year=YEAR):
    return f'© {year} Tero Games · <span class="uy">Hecho en Uruguay{FLAG_UY}</span>'


COPYRIGHT = copyright()


def page(title, fonts, css, body, h, logic=None):
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?{fonts}&amp;display=swap" rel="stylesheet">
<style>
{css}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":1440,"height":{h}}}}}\'>
{logic or LOGIC0}
</script>
</body>
</html>
'''


MOTION_BTN = ('<button class="mtg" type="button" onClick="{{ toggleMotion }}" aria-label="{{ motionLabel }}" title="{{ motionLabel }}">'
              '<sc-if value="{{ isPlaying }}" hint-placeholder-val="{{ true }}"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5V19M16 5V19" style="fill: none; stroke: currentColor; stroke-width: 3.2; stroke-linecap: round"></path></svg></sc-if>'
              '<sc-if value="{{ isPaused }}" hint-placeholder-val="{{ false }}"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5L19 12L8 19Z" style="fill: currentColor; stroke: currentColor; stroke-width: 2; stroke-linejoin: round"></path></svg></sc-if>'
              '</button>')
MOTION_CSS = '''.mtg{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;margin-left:6px;border-radius:50%;border:none;background:rgba(255,255,255,.12);color:#FFF4E0;cursor:pointer;box-shadow:inset 0 0 0 1.5px rgba(255,244,224,.55);transition:background .2s ease}
.mtg:hover{background:rgba(255,255,255,.26)}
.paused *,.paused *::before,.paused *::after{animation-play-state:paused !important}
.paused .rv{animation:none !important}'''
