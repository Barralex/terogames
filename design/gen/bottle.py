"""The game bottle: one recipe shared by the landing and the Components page.
Canvas 260 x 384. Content (a capture or a sample world) is clipped to the INNER silhouette; glass goes on top."""
from world import lin

BOT = 'M104 30H156V84C156 110 230 116 230 168V318A36 36 0 0 1 194 354H66A36 36 0 0 1 30 318V168C30 116 104 110 104 84Z'
INN = 'M113 44H147V86C147 118 221 122 221 170V316A29 29 0 0 1 192 345H68A29 29 0 0 1 39 316V170C39 122 113 118 113 86Z'


def defs(bid):
    return (f'<defs><clipPath id="{bid}i"><path d="{INN}"></path></clipPath>'
            f'<clipPath id="{bid}b" clipPathUnits="objectBoundingBox"><path transform="scale(0.0038462 0.0026042)" d="{INN}"></path></clipPath>'
            f'<filter id="{bid}bl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"></feGaussianBlur></filter>'
            + lin(f'{bid}tf', [(0, '#EAFFFB', .75), (1, '#EAFFFB', 0)]) + lin(f'{bid}bd', [(0, '#04263F', 0), (1, '#04263F', .5)]) + '</defs>')


SHADOW = '<ellipse cx="130" cy="372" rx="92" ry="9" style="fill: #021527; opacity: 0.3"></ellipse>'
GLASS = f'<path d="{BOT}" style="fill: #BFF5F0; opacity: 0.2"></path>'


def scene_layer(bid, scene):
    return f'<g clip-path="url(#{bid}i)">{scene}</g>'


def depth(bid):
    return (f'<g clip-path="url(#{bid}i)"><rect width="260" height="384" style="fill: #7FE3E0; opacity: 0.13"></rect>'
            f'<rect y="40" width="260" height="110" fill="url(#{bid}tf)"></rect><rect y="226" width="260" height="124" fill="url(#{bid}bd)"></rect>'
            f'<path filter="url(#{bid}bl)" d="{INN}" style="fill: none; stroke: #04263F; stroke-width: 24; opacity: 0.5"></path></g>')


SHINE = ('<path d="M118 52H124V90C124 126 58 130 58 176V296A4 4 0 0 1 50 296V172C50 128 118 124 118 88Z" style="fill: #FFFFFF; opacity: 0.42"></path>'
         '<path d="M208 192V288" style="fill: none; stroke: #FFFFFF; stroke-width: 6; stroke-linecap: round; opacity: 0.3"></path>'
         '<ellipse cx="86" cy="152" rx="6" ry="13" transform="rotate(28 86 152)" style="fill: #FFFFFF; opacity: 0.55"></ellipse>')
OUTLINE = (f'<path d="{BOT}" style="fill: none; stroke: #E9FFFB; stroke-width: 5"></path>'
           f'<path d="{INN}" style="fill: none; stroke: #FFFFFF; stroke-width: 1.4; opacity: 0.35"></path>')
TOP = ('<rect x="97" y="24" width="66" height="13" rx="6.5" style="fill: #E9FFFB"></rect>'
       '<rect x="109" y="0" width="42" height="27" rx="6" style="fill: #C99A63"></rect><path d="M114 9H146M114 18H146" style="fill: none; stroke: #9A6E3E; stroke-width: 2; stroke-linecap: round"></path>')

SVG_OPEN = '<svg viewBox="0 0 260 384" aria-hidden="true">'


def bottle(bid, scene=None, img=None, focus='50% 20%', width='min(250px, 70%)', cls='bot', upto=6, alt='', shadow=True):
    """upto: how many build steps to draw (1 glass, 2 content, 3 depth, 4 shine, 5 outline, 6 lip + cork)."""
    under = defs(bid) + (SHADOW if shadow else '') + GLASS
    if scene and upto >= 2:
        under += scene_layer(bid, scene)
    o = f'<span class="{cls}" style="width: {width}">{SVG_OPEN}{under}</svg>'
    if img and upto >= 2:
        o += f'<img src="{img}" alt="{alt}" style="object-position: {focus}; clip-path: url(#{bid}b)">'
    over = ''
    if upto >= 3:
        over += depth(bid)
    if upto >= 4:
        over += SHINE
    if upto >= 5:
        over += OUTLINE
    if upto >= 6:
        over += TOP
    if over:
        o += f'{SVG_OPEN}{over}</svg>'
    return o + '</span>'


CSS = '''.bot,.botx{position:relative;display:block;aspect-ratio:260 / 384}
.bot svg,.botx svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.bot img,.botx img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}'''
