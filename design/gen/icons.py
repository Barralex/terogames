"""Value badges for the carousel: glossy glass spheres with a small illustrated scene inside, all vector.
Each badge is a 200 x 200 SVG. `badge(key, pid)` returns the svg; KEYS lists them."""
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


def cozy(pid):
    steam = ''.join(f'<path class="icst s{k}" d="M{x} 72q-9 -8 0 -17t0 -{h}" style="fill: none; stroke: #FFFFFF; stroke-width: 5.5; stroke-linecap: round; opacity: 0.9"></path>' for k, (x, h) in enumerate([(82, 13), (100, 19), (118, 13)]))
    inner = f'''<defs>{lin(pid + "m", [(0, "#FFFFFF"), (.55, "#FFF4E4"), (1, "#E6CDB8")], 0, 0, 1, 0)}</defs>
<ellipse cx="100" cy="163" rx="58" ry="8" filter="url(#{pid}sh)" style="fill: #9C2A1A; opacity: 0.5"></ellipse>
<ellipse cx="100" cy="156" rx="58" ry="10.500" style="fill: #FFF6E8"></ellipse><ellipse cx="100" cy="158.500" rx="58" ry="8" style="fill: #E9D3C0"></ellipse><ellipse cx="100" cy="155" rx="58" ry="9.500" style="fill: #FFF8EE"></ellipse>
<path d="M135 100C165 95 167 134 133 137" style="fill: none; stroke: #FFF6E8; stroke-width: 11; stroke-linecap: round"></path>
<path d="M139 106C156 105 157 128 138 130" style="fill: none; stroke: #E2C9B4; stroke-width: 3.2; stroke-linecap: round"></path>
<path d="M60 86H140V116C140 142 124 154 100 154C76 154 60 142 60 116Z" fill="url(#{pid}m)"></path>
<path d="M100 135C85 124 81 115 85 108.500C89 102 97 104 100 111C103 104 111 102 115 108.500C119 115 115 124 100 135Z" style="fill: #FF7059"></path>
<path d="M89 111C90 108 93 107 95 109" style="fill: none; stroke: #FFC9BE; stroke-width: 2.4; stroke-linecap: round"></path>
<path d="M70 99V126" style="fill: none; stroke: #FFFFFF; stroke-width: 5.5; stroke-linecap: round; opacity: 0.95"></path>
<ellipse cx="100" cy="86" rx="40" ry="9.500" style="fill: #FFFDF8"></ellipse><ellipse cx="100" cy="87.500" rx="33.500" ry="6.800" style="fill: #6A3D24"></ellipse>
<path d="M80 88.500q10 -5 20 -1t18 -2" style="fill: none; stroke: #C08E66; stroke-width: 2.4; stroke-linecap: round"></path>
{steam}'''
    return _base(pid, '#FF7E67', '#FFC9BC', '#DB4630', inner)


def relax(pid):
    def wave(y, x0=-16):
        return f'M{x0} {y}' + 'q16 -10 32 0t32 0' * 4
    inner = f'''<path d="{wave(134)}V210H-16Z" style="fill: #A6F2E6; opacity: 0.6"></path>
<ellipse cx="100" cy="152" rx="48" ry="5" filter="url(#{pid}sh)" style="fill: #0A6E62; opacity: 0.55"></ellipse>
<g class="icbob"><path d="M100 54L140 122H60Z" style="fill: #FFFFFF"></path><path d="M100 54V122H60Z" style="fill: #D4EFEB"></path>
<path d="M42 118H158L135 150H65Z" style="fill: #FFFFFF"></path><path d="M100 118H158L135 150H100Z" style="fill: #E1F4F1"></path>
<path d="M42 118L100 137L158 118" style="fill: none; stroke: #B5DDD8; stroke-width: 2.2; stroke-linejoin: round"></path>
<path d="M100 54V30" style="fill: none; stroke: #FFFFFF; stroke-width: 3; stroke-linecap: round"></path><path d="M100 30L120 37L100 44Z" style="fill: #FF7E67"></path></g>
<g class="icwv"><path d="{wave(148, -48)}V210H-48Z" style="fill: #1BAE9B"></path><path d="{wave(148, -48)}" style="fill: none; stroke: #F3FFFB; stroke-width: 3.2; stroke-linecap: round; opacity: 0.9"></path></g>
<g class="icwv2"><path d="{wave(164, -32)}V210H-32Z" style="fill: #0F8F80"></path><path d="{wave(164, -32)}" style="fill: none; stroke: #C9F7EF; stroke-width: 2.4; stroke-linecap: round; opacity: 0.7"></path></g>'''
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


BADGES = {'cozy': cozy, 'relax': relax, 'atencion': atencion, 'agilidad': agilidad, 'memoria': memoria, 'uruguay': uruguay}


def badge(key, pid):
    return BADGES[key](pid)


CSS = '''.icst{animation:icst 3.6s ease-in-out infinite}.icst.s1{animation-delay:-1.2s}.icst.s2{animation-delay:-2.4s}
@keyframes icst{0%{transform:translateY(8px);opacity:0}30%{opacity:.95}100%{transform:translateY(-12px);opacity:0}}
.icbob{transform-origin:100px 140px;animation:icbob 4.4s ease-in-out infinite alternate}@keyframes icbob{from{transform:rotate(-4deg) translateY(1px)}to{transform:rotate(4deg) translateY(-2px)}}
.icwv{animation:icwv 5s linear infinite}.icwv2{animation:icwv 7s linear infinite reverse}@keyframes icwv{to{transform:translateX(32px)}}
.ictw{transform-origin:86px 90px;animation:ictw 3.2s ease-in-out infinite alternate}@keyframes ictw{from{transform:scale(.86) rotate(-8deg)}to{transform:scale(1.06) rotate(8deg)}}
.icpl{animation:icpl 2.6s ease-in-out infinite alternate}@keyframes icpl{from{opacity:.45}to{opacity:1}}
.icpz{transform-origin:100px 100px;animation:icpz 4.8s ease-in-out infinite alternate}@keyframes icpz{from{transform:translate(7px,7px) rotate(0deg)}to{transform:translate(-2px,-3px) rotate(-7deg)}}
.icsp{transform-origin:160px 46px;animation:icsp 2.8s ease-in-out infinite alternate}@keyframes icsp{from{transform:scale(.5);opacity:.4}to{transform:scale(1.1);opacity:1}}'''
