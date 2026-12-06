"""The value badges of the carousel, 200 x 200 each."""
import math
import world as W
from world import lin, rad, f

INK = '#073B4C'


def _base(pid, c, light, dark, inner, ring='#FFFFFF'):
    return f'''<svg viewBox="0 0 200 200" aria-hidden="true">
<defs>{rad(pid + "s", [(0, "#FFFFFF"), (.1, light), (.52, c), (1, dark)], .34, .27, .8)}{lin(pid + "gl", [(0, "#FFFFFF", .85), (1, "#FFFFFF", 0)])}{rad(pid + "bt", [(0, "#FFFFFF", .42), (1, "#FFFFFF", 0)])}
<clipPath id="{pid}c"><circle cx="100" cy="100" r="92"></circle></clipPath>
<filter id="{pid}sh" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="4"></feGaussianBlur></filter></defs>
<circle cx="100" cy="100" r="99" style="fill: {light}; opacity: 0.92"></circle>
<circle cx="100" cy="100" r="93" fill="url(#{pid}s)"></circle>
<g clip-path="url(#{pid}c)">
<ellipse cx="100" cy="190" rx="74" ry="30" fill="url(#{pid}bt)"></ellipse>
{inner}
<path d="M20 88C24 44 60 14 104 14C134 14 158 27 172 46C152 35 126 31 100 35C64 41 34 61 20 88Z" fill="url(#{pid}gl)" style="opacity: 0.5"></path>
</g>
<circle cx="100" cy="100" r="93" style="fill: none; stroke: #FFFFFF; stroke-width: 2.6; opacity: 0.85"></circle>
<path class="icsp" d="M160 34L163 43L172 46L163 49L160 58L157 49L148 46L157 43Z" style="fill: #FFFFFF"></path>
</svg>'''


def mano(pid):
    """Hecho a mano: a sketch on a sheet of paper, the pencil still on it. The line draws itself again now and then."""
    line = 'M64 122C70 98 88 84 101 92C114 100 99 120 87 113C75 106 92 78 116 84C130 88 128 104 120 110'
    inner = f'''<defs>{lin(pid + "p", [(0, "#FFFFFF"), (.6, "#FFF6EA"), (1, "#F2DCC6")], 0, 0, 1, 1)}{lin(pid + "w", [(0, "#FFE08A"), (.5, "#FFC94A"), (1, "#E9A21F")], 0, 0, 0, 1)}</defs>
<ellipse cx="100" cy="162" rx="56" ry="8" filter="url(#{pid}sh)" style="fill: #9C2A1A; opacity: 0.5"></ellipse>
<g transform="rotate(-7 100 108)"><rect x="50" y="58" width="100" height="98" rx="6" style="fill: #C94A35; opacity: 0.35"></rect>
<rect x="46" y="54" width="100" height="98" rx="6" fill="url(#{pid}p)"></rect>
<path d="M58 72H96M58 82H86" style="fill: none; stroke: #F0B9A8; stroke-width: 3; stroke-linecap: round"></path>
<path class="icdr" d="{line}" style="fill: none; stroke: #8A2E1E; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round"></path></g>
<g class="icpn"><g transform="translate(118 110) rotate(-48)">
<path d="M0 0L17 -7.500V7.500Z" style="fill: #F6D7A7"></path><path d="M0 0L6 -2.600V2.600Z" style="fill: #3A2626"></path>
<rect x="17" y="-7.500" width="40" height="15" fill="url(#{pid}w)"></rect><path d="M17 -2.500H57" style="fill: none; stroke: #FFF0B8; stroke-width: 2; opacity: 0.9"></path>
<rect x="57" y="-8" width="7" height="16" style="fill: #C9D2DC"></rect><rect x="64" y="-7.500" width="11" height="15" rx="4" style="fill: #FF9AA8"></rect></g></g>'''
    return _base(pid, '#FF7E67', '#FFC9BC', '#DB4630', inner)


def historias(pid):
    """Historias: an open book with a ribbon; a page turns and a moon and stars rise from it."""
    left = 'M100 86C84 76 64 74 44 78V142C64 138 84 140 100 150Z'
    right = 'M100 86C116 76 136 74 156 78V142C136 138 116 140 100 150Z'
    def lines(x0, x1):
        return ''.join(f'M{x0} {y}C{x0 + 12} {y - 3} {x1 - 12} {y - 3} {x1} {y + 2}' for y in (96, 106, 116, 126))
    ink = 'fill: none; stroke: #9ADBD0; stroke-width: 2.4; stroke-linecap: round'
    inner = f'''<ellipse cx="100" cy="164" rx="60" ry="7" filter="url(#{pid}sh)" style="fill: #0A6E62; opacity: 0.55"></ellipse>
<g class="icfl"><path d="M76 52A11 11 0 1 0 90 66A9 9 0 1 1 76 52Z" style="fill: #FFE7A0"></path>
<path d="{_star(112, 48, 7, 3)}" style="fill: #FFFFFF"></path><path d="{_star(128, 64, 4.500, 2)}" style="fill: #FFFFFF; opacity: 0.85"></path></g>
<path d="M100 92C84 82 62 80 38 84V152C62 148 84 150 100 160C116 150 138 148 162 152V84C138 80 116 82 100 92Z" style="fill: #0B7D70"></path>
<path d="{left}" style="fill: #FFFFFF"></path><path d="{lines(52, 92)}" style="{ink}"></path><path d="{right}" style="fill: #E4F6F2"></path>
<path d="M134 80V160L140 153L146 160V78" style="fill: #FF7E67"></path>
<g class="icpg"><path d="{right}" style="fill: #F7FFFD; stroke: #C6ECE5; stroke-width: 1.2"></path><path d="{lines(108, 148)}" style="{ink}"></path></g>
<path d="M100 86V150" style="fill: none; stroke: #8FCFC4; stroke-width: 2; stroke-linecap: round"></path>'''
    return _base(pid, '#3FD3BE', '#C3F8EE', '#149C8A', inner)


def _star(cx, cy, r, r2, rot=-90):
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36); rr = r if i % 2 == 0 else r2
        pts.append(f'{f(cx + math.cos(a) * rr)} {f(cy + math.sin(a) * rr)}')
    return 'M' + 'L'.join(pts) + 'Z'


def atencion(pid):
    inner = f'''<defs>{rad(pid + "l", [(0, "#FFFFFF", .98), (.6, "#E6FAFF", .92), (1, "#BEEBFA", .9)], .36, .3, .8)}</defs>
<ellipse cx="112" cy="166" rx="54" ry="7" filter="url(#{pid}sh)" style="fill: #A86A00; opacity: 0.5"></ellipse>
<path d="M118 121L154 157" style="fill: none; stroke: #5E3519; stroke-width: 17; stroke-linecap: round"></path>
<path d="M120 117L154 151" style="fill: none; stroke: #A9683C; stroke-width: 6; stroke-linecap: round"></path>
<path d="M111 114L121 124" style="fill: none; stroke: #F3FFFB; stroke-width: 18"></path><path d="M114 111L124 121" style="fill: none; stroke: #C9DDE2; stroke-width: 4"></path>
<circle cx="86" cy="88" r="41" fill="url(#{pid}l)"></circle>
<g class="ictw"><path d="{_star(86, 90, 22, 9.5)}" style="fill: #FF7059; stroke: #FF7059; stroke-width: 5; stroke-linejoin: round"></path><path d="M78 84C79 80 83 78 86 79" style="fill: none; stroke: #FFD2C8; stroke-width: 2.6; stroke-linecap: round"></path></g>
<circle cx="62" cy="106" r="3" style="fill: #FFC24A"></circle><circle cx="110" cy="70" r="2.400" style="fill: #FFC24A"></circle>
<circle cx="86" cy="88" r="41" style="fill: none; stroke: {INK}; stroke-width: 9.5"></circle>
<path d="M52 66A40 40 0 0 1 108 54" style="fill: none; stroke: #4F8A9A; stroke-width: 3; stroke-linecap: round"></path>
<path d="M60 78A30 30 0 0 1 82 59" style="fill: none; stroke: #FFFFFF; stroke-width: 6.5; stroke-linecap: round; opacity: 0.95"></path>'''
    return _base(pid, '#FFD466', '#FFF3C8', '#EFA51F', inner)


def agilidad(pid):
    rays = ''
    for a in (-158, -124, -90, -56, -22):
        ar = math.radians(a)
        rays += f'M{f(100 + math.cos(ar) * 50)} {f(88 + math.sin(ar) * 50)}L{f(100 + math.cos(ar) * 63)} {f(88 + math.sin(ar) * 63)}'
    inner = f'''<defs>{rad(pid + "h", [(0, "#FFFFFF", .6), (1, "#FFFFFF", 0)])}{rad(pid + "b", [(0, "#FFFFFF"), (.3, "#FFF6C2"), (.75, "#FFDD6E"), (1, "#FFC443")], .38, .3, .75)}</defs>
<ellipse cx="100" cy="164" rx="34" ry="6" filter="url(#{pid}sh)" style="fill: #3A2494; opacity: 0.6"></ellipse>
<circle class="icpl" cx="100" cy="88" r="66" fill="url(#{pid}h)"></circle>
<path class="icpl" d="{rays}" style="fill: none; stroke: #FFF3C8; stroke-width: 5.5; stroke-linecap: round"></path>
<path d="M100 48C78 48 63 65 63 86C63 100 71 110 79 118C83 122 84 127 84 132H116C116 127 117 122 121 118C129 110 137 100 137 86C137 65 122 48 100 48Z" fill="url(#{pid}b)"></path>
<path d="M105 62L85 94H99L94 118L116 84H102Z" style="fill: #FF8A2A"></path><path d="M105 62L85 94H99Z" style="fill: #FFB25C"></path>
<path d="M76 76A27 27 0 0 1 95 57" style="fill: none; stroke: #FFFFFF; stroke-width: 5.5; stroke-linecap: round; opacity: 0.95"></path>
<rect x="83" y="130" width="34" height="10" rx="3.500" style="fill: #F1EEFF"></rect><rect x="85" y="141" width="30" height="9" rx="3.500" style="fill: #CFC8F7"></rect><rect x="91" y="151" width="18" height="8" rx="4" style="fill: #9388DE"></rect>
<path d="M88 135H112M90 145.500H110" style="fill: none; stroke: #9388DE; stroke-width: 1.6; stroke-linecap: round; opacity: 0.7"></path>'''
    return _base(pid, '#A98BFF', '#E6DCFF', '#6F4BE0', inner)


PIECE = 'M8 14h9a5 5 0 1 1 10 0h9v9a5 5 0 1 0 0 10v9H8v-9a5 5 0 1 1 0 -10Z'


def memoria(pid):
    t = 'translate(40 36) scale(2.55)'
    inner = f'''<defs>{lin(pid + "p", [(0, "#FFFFFF"), (.6, "#FFF0F6"), (1, "#FFC9DF")], 0, 0, 1, 1)}</defs>
<g transform="translate(9 9)"><path transform="{t}" d="{PIECE}" style="fill: none; stroke: #FFFFFF; stroke-width: 1; stroke-dasharray: 2.6 2.2; stroke-linejoin: round; opacity: 0.75"></path></g>
<g class="icpz"><g transform="translate(5 8)"><path transform="{t}" d="{PIECE}" filter="url(#{pid}sh)" style="fill: #A8205F; opacity: 0.5"></path></g>
<path transform="{t}" d="{PIECE}" fill="url(#{pid}p)"></path>
<path transform="{t}" d="{PIECE}" style="fill: none; stroke: #FFFFFF; stroke-width: 1.1; stroke-linejoin: round"></path>
<path d="M70 80H86M70 80V96" style="fill: none; stroke: #FFFFFF; stroke-width: 5; stroke-linecap: round"></path>
<path d="{_star(104, 122, 15, 6.5)}" style="fill: #FF5FA2; stroke: #FF5FA2; stroke-width: 3.5; stroke-linejoin: round"></path></g>'''
    return _base(pid, '#FF8FC0', '#FFD9E9', '#E24E93', inner)


def _sun(cx, cy, r0, r1):
    """Sol de Mayo: 16 rays, straight and wavy by turns."""
    o = ''
    for k in range(16):
        a = k * 22.5 - 90
        if k % 2 == 0:
            d = f'M{r0 - 1} -3.200L{r1} 0L{r0 - 1} 3.200Z'
        else:
            L = r1 - r0
            d = f'M{r0 - 1} -3C{f(r0 + L * .3)} -7 {f(r0 + L * .55)} 3.500 {r1} 0C{f(r0 + L * .62)} 6 {f(r0 + L * .35)} -3.500 {r0 - 1} 3Z'
        o += f'<path transform="translate({cx} {cy}) rotate({a})" d="{d}" style="fill: #FCD116; stroke: #A66B00; stroke-width: 0.7; stroke-linejoin: round"></path>'
    o += (f'<circle cx="{cx}" cy="{cy}" r="{r0}" style="fill: #FCD116; stroke: #A66B00; stroke-width: 0.9"></circle>'
          f'<path d="M{cx - 7} {cy - 3.500}q2.800 -2.600 5.600 0M{cx + 1.400} {cy - 3.500}q2.800 -2.600 5.600 0" style="fill: none; stroke: #7A4A00; stroke-width: 1.1; stroke-linecap: round"></path>'
          f'<circle cx="{cx - 4.200}" cy="{cy - 1}" r="1.300" style="fill: #7A4A00"></circle><circle cx="{cx + 4.200}" cy="{cy - 1}" r="1.300" style="fill: #7A4A00"></circle>'
          f'<path d="M{cx} {cy - 1.500}V{cy + 3}M{cx - 4} {cy + 6}q4 3.200 8 0" style="fill: none; stroke: #7A4A00; stroke-width: 1.1; stroke-linecap: round"></path>')
    return o


def uruguay(pid):
    s = 184 / 9
    stripes = ''.join(f'<rect x="0" y="{f(8 + i * s)}" width="200" height="{f(s)}" style="fill: #0038A8"></rect>' for i in (1, 3, 5, 7))
    inner = f'''<defs>{lin(pid + "w", [(0, "#001A66", 0), (.24, "#001A66", .07), (.44, "#FFFFFF", .1), (.64, "#001A66", .07), (.84, "#FFFFFF", .06), (1, "#001A66", .1)], 0, 0, 1, 0)}{rad(pid + "v", [(0, "#001040", 0), (.78, "#001040", 0), (1, "#001040", .26)])}</defs>
<rect x="0" y="0" width="200" height="200" style="fill: #FFFFFF"></rect>
{stripes}
<rect x="0" y="0" width="{f(8 + 5 * s)}" height="{f(8 + 5 * s)}" style="fill: #FFFFFF"></rect>
{_sun(61, 62, 14, 32)}
<rect x="0" y="0" width="200" height="200" fill="url(#{pid}w)"></rect>
<circle cx="100" cy="100" r="93" fill="url(#{pid}v)"></circle>'''
    svg = _base(pid, '#FFFFFF', '#FFFFFF', '#DCE6F5', inner)
    # a thicker white edge: the flag sits in a round frame
    return svg.replace('<circle cx="100" cy="100" r="93" style="fill: none; stroke: #FFFFFF; stroke-width: 2.6; opacity: 0.85"></circle>',
                       '<circle cx="100" cy="100" r="95" style="fill: none; stroke: #FFFFFF; stroke-width: 7"></circle><circle cx="100" cy="100" r="91" style="fill: none; stroke: #001A66; stroke-width: 1; opacity: 0.25"></circle>').replace('<circle cx="100" cy="100" r="99" style="fill: #FFFFFF; opacity: 0.92"></circle>', '').replace('<path class="icsp" d="M160 34L163 43L172 46L163 49L160 58L157 49L148 46L157 43Z" style="fill: #FFFFFF"></path>', '')


BADGES = {'mano': mano, 'historias': historias, 'atencion': atencion, 'agilidad': agilidad, 'memoria': memoria, 'uruguay': uruguay}


def badge(key, pid):
    return BADGES[key](pid)


CSS = '''.icdr{stroke-dasharray:200;animation:icdr 6s ease-in-out infinite}
@keyframes icdr{0%,62%{stroke-dashoffset:0;opacity:1}70%{stroke-dashoffset:0;opacity:0}71%{stroke-dashoffset:200;opacity:0}72%{opacity:1}100%{stroke-dashoffset:0;opacity:1}}
.icpn{animation:icpn 6s ease-in-out infinite}@keyframes icpn{0%,70%,100%{transform:none}84%{transform:translate(-4px,3px)}92%{transform:translate(3px,-2px)}}
.icpg{transform-origin:100px 118px;animation:icpg 7s ease-in-out infinite alternate}@keyframes icpg{0%,35%{transform:scaleX(1)}65%,100%{transform:scaleX(-1)}}
.icfl{animation:icfl 4.6s ease-in-out infinite alternate}@keyframes icfl{from{transform:translateY(3px)}to{transform:translateY(-5px)}}
.ictw{transform-origin:86px 90px;animation:ictw 3.2s ease-in-out infinite alternate}@keyframes ictw{from{transform:scale(.86) rotate(-8deg)}to{transform:scale(1.06) rotate(8deg)}}
.icpl{animation:icpl 2.6s ease-in-out infinite alternate}@keyframes icpl{from{opacity:.45}to{opacity:1}}
.icpz{transform-origin:100px 100px;animation:icpz 4.8s ease-in-out infinite alternate}@keyframes icpz{from{transform:translate(7px,7px) rotate(0deg)}to{transform:translate(-2px,-3px) rotate(-7deg)}}
.icsp{transform-origin:160px 46px;animation:icsp 2.8s ease-in-out infinite alternate}@keyframes icsp{from{transform:scale(.5);opacity:.4}to{transform:scale(1.1);opacity:1}}'''
