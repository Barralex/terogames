"""Humpback whale, drawn as an animal and not as a blob: rostrum with tubercles, mouth line, throat pleats,
long knobby flippers, small hooked dorsal fin, peduncle and notched flukes. Countershaded and lit from above.
Local canvas about 780 x 340, head to the left."""
import numpy as np
import world as W
from world import f, circ, ell

BODY = ('M30 168C44 150 86 128 128 116C150 110 166 104 184 100C240 84 320 76 392 84C424 88 448 94 468 100'
        'C476 92 490 80 506 78C502 90 506 102 520 112C560 126 610 146 652 156'
        'C664 158 668 166 666 172C664 178 660 182 654 180'
        'C610 184 560 196 516 210C450 232 380 250 300 254C230 258 150 250 100 232C70 220 44 204 32 186C28 180 27 174 30 168Z')
FLUKES = 'M636 160C676 152 714 122 750 90C746 120 732 146 718 166C732 182 746 210 752 242C716 222 680 198 638 182Z'
MOUTH = 'M30 169C80 165 130 165 168 171C182 174 191 180 195 193'
def _ccw(cx, cy, r):
    return f'M{f(cx - r)} {f(cy)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0Z'


FIN = ('M230 204C250 232 288 268 330 296C360 314 400 326 440 324C412 306 374 276 342 250C320 232 302 222 288 213Z'
       + _ccw(260, 245, 5) + _ccw(290, 269, 5.5) + _ccw(321, 290, 5.5) + _ccw(356, 307, 5) + _ccw(392, 319.500, 4.5))
BELLY = 'M30 180C80 174 130 174 172 183C210 191 240 205 300 211C380 219 470 216 570 194L640 300L10 300Z'
TOPLINE = 'M128 116C150 110 166 104 184 100C240 84 320 76 392 84C424 88 448 94 468 100'


def _lin_u(gid, stops, x1, y1, x2, y2):
    return f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{W._stops(stops)}</linearGradient>'


def pleats():
    d = ''
    for k in range(9):
        d += f'M{38 + 3 * k} {176 + 2 * k}C110 {f(183 + 6.2 * k)} 220 {f(194 + 7.2 * k)} {330 + 9 * k} {f(205 + 6 * k)}'
    return d


def whale(wid, scale=1.0, cls='wh', far=False, col='#0C5C8C'):
    if far:
        return (f'<g class="{cls}"><g transform="scale({scale})"><path d="{FIN}" transform="rotate(8 258 212)" style="fill: {col}"></path>'
                f'<path d="{BODY}" style="fill: {col}"></path><path d="{FLUKES}" style="fill: {col}"></path></g></g>')
    rng = np.random.default_rng(5)
    caus = ''
    for (x0, y0) in [(150, 112), (214, 98), (300, 88), (236, 124), (352, 104), (430, 110), (500, 128), (560, 146), (120, 132)]:
        d = f'M{x0} {y0}'
        for _ in range(3):
            d += f'q{f(rng.uniform(10, 22))} {f(rng.uniform(-10, -3))} {f(rng.uniform(26, 44))} {f(rng.uniform(-2, 7))}'
        caus += d
    tub = ''
    for (x, y) in [(56, 148), (74, 139), (94, 130), (114, 123), (136, 116), (160, 110)]:
        tub += f'<circle cx="{x}" cy="{y}" r="3.4" style="fill: #6FB4D8"></circle><path d="M{x - 3} {y + 1.2}a3.4 3.4 0 0 0 6 0" style="fill: none; stroke: #0E3A5C; stroke-width: 1.2; opacity: 0.6"></path>'
    barn = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" style="fill: #F2EEDC; opacity: 0.8"></circle>' for x, y, r in
                   [(40, 190, 2), (47, 197, 1.6), (53, 189, 1.4), (60, 204, 1.8), (50, 206, 1.3), (70, 211, 1.5), (300, 276, 1.8), (310, 282, 1.4), (322, 286, 1.6), (742, 104, 1.6), (736, 112, 1.3)])
    knuck = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="3.6" transform="rotate(20 {x} {y})"></ellipse>' for x, y in [(548, 122), (574, 131), (600, 141), (624, 149)])
    scars = 'M330 150l44 10M348 138l30 8M430 170l36 -6M210 150l26 12'
    return f'''<g class="{cls}"><g transform="scale({scale})">
<defs>{_lin_u(wid + "g", [(0, "#63B2DA"), (.3, "#2F7CAB"), (.62, "#22628F"), (1, "#123F66")], 0, 76, 0, 258)}
{_lin_u(wid + "t", [(0, "#A6E2F8", .75), (1, "#A6E2F8", 0)], 0, 74, 0, 150)}{_lin_u(wid + "s", [(0, "#041C34", 0), (1, "#041C34", .62)], 0, 196, 0, 262)}
{_lin_u(wid + "f", [(0, "#2B74A2"), (.45, "#8FC4DE"), (1, "#E6F5FA")], 236, 206, 430, 322)}{_lin_u(wid + "k", [(0, "#2F7CAB"), (1, "#14466E")], 0, 90, 0, 242)}
<clipPath id="{wid}c"><path d="{BODY}"></path></clipPath><clipPath id="{wid}fc"><path d="{FIN}"></path></clipPath>
<filter id="{wid}b" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="5"></feGaussianBlur></filter>
<filter id="{wid}b2" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="1.8"></feGaussianBlur></filter></defs>
<g class="finb"><path d="{FIN}" transform="translate(-40 -6) rotate(13 258 212)" style="fill: #184F7A"></path></g>
<g class="fluke"><path d="{FLUKES}" fill="url(#{wid}k)"></path><path d="M750 90C746 120 732 146 718 166C732 182 746 210 752 242" style="fill: none; stroke: #9CD4EE; stroke-width: 2; opacity: 0.45"></path>
<path d="M664 160C692 150 720 128 742 104M664 176C694 190 722 212 744 232" style="fill: none; stroke: #0A3050; stroke-width: 1.6; stroke-linecap: round; opacity: 0.4"></path></g>
<path d="{BODY}" fill="url(#{wid}g)"></path>
<g clip-path="url(#{wid}c)">
<g style="fill: #2A6E9A">{knuck}</g>
<g filter="url(#{wid}b)"><path d="{BELLY}" style="fill: #DCF0F6; opacity: 0.92"></path></g>
<path d="{pleats()}" style="fill: none; stroke: #2A6088; stroke-width: 1.7; stroke-linecap: round; opacity: 0.55"></path>
<rect x="0" y="190" width="720" height="80" fill="url(#{wid}s)"></rect>
<rect x="0" y="70" width="720" height="84" fill="url(#{wid}t)"></rect>
<g class="caus" filter="url(#{wid}b2)"><path d="{caus}" style="fill: none; stroke: #E4FBFF; stroke-width: 3.4; stroke-linecap: round; opacity: 0.5"></path></g>
<path d="{scars}" style="fill: none; stroke: #BFE4F2; stroke-width: 1.2; stroke-linecap: round; opacity: 0.3"></path>
</g>
<path d="{TOPLINE}" style="fill: none; stroke: #C8F1FF; stroke-width: 2.2; stroke-linecap: round; opacity: 0.55"></path>
<path d="{MOUTH}" style="fill: none; stroke: #0A304E; stroke-width: 2.6; stroke-linecap: round; opacity: 0.85"></path>
<path d="M32 171C80 167 130 167 168 173" style="fill: none; stroke: #9CD4EE; stroke-width: 1.2; stroke-linecap: round; opacity: 0.4"></path>
{tub}{barn}
<path d="M196 170Q207 163 218 170" style="fill: none; stroke: #0A304E; stroke-width: 1.6; stroke-linecap: round; opacity: 0.5"></path>
<ellipse cx="207" cy="175" rx="5" ry="4" style="fill: #071C2E"></ellipse><circle cx="208.400" cy="173.600" r="1.200" style="fill: #CFEFFF; opacity: 0.8"></circle>
<path d="M199 181Q207 185 216 180" style="fill: none; stroke: #0A304E; stroke-width: 1.2; stroke-linecap: round; opacity: 0.4"></path>
<path d="M176 101q6 -5 13 -2" style="fill: none; stroke: #0A304E; stroke-width: 2; stroke-linecap: round; opacity: 0.6"></path>
<g class="finf"><path d="{FIN}" fill="url(#{wid}f)"></path>
<g clip-path="url(#{wid}fc)"><path d="M230 204C262 226 300 244 342 250C374 276 412 306 440 324L300 240Z" style="fill: #0E3E63; opacity: 0.28"></path>
<path d="M250 226l22 26M276 240l26 30M306 256l28 30M338 272l26 28M372 290l22 22" style="fill: none; stroke: #5E9CC0; stroke-width: 1.3; stroke-linecap: round; opacity: 0.45"></path></g>
<path d="M230 204C250 232 288 268 330 296C360 314 400 326 440 324" style="fill: none; stroke: #F2FBFF; stroke-width: 1.6; stroke-linecap: round; opacity: 0.55"></path></g>
</g></g>'''


CSS = '''.wh{animation:wh 16s ease-in-out infinite alternate}.wh2{animation:wh 12s ease-in-out -4s infinite alternate}.wh3{animation:wh 22s ease-in-out -9s infinite alternate}
@keyframes wh{from{transform:translate(30px,-10px) rotate(-1.6deg)}to{transform:translate(-40px,14px) rotate(1.6deg)}}
.fluke{transform-origin:648px 170px;animation:fluke 5.2s ease-in-out infinite alternate}@keyframes fluke{from{transform:rotate(-7deg)}to{transform:rotate(8deg)}}
.finf{transform-origin:258px 210px;animation:finf 6.4s ease-in-out -1s infinite alternate}@keyframes finf{from{transform:rotate(-6deg)}to{transform:rotate(7deg)}}
.finb{transform-origin:224px 208px;animation:finf 6.4s ease-in-out -3s infinite alternate}
.caus{animation:caus 7s ease-in-out infinite alternate}@keyframes caus{from{transform:translateX(-10px);opacity:.55}to{transform:translateX(12px);opacity:1}}'''
