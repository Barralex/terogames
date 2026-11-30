"""The page shell every board shares, the carousel logic and where the boards are written."""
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
