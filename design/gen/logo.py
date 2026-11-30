"""Tero Games logo, rebuilt 1:1 from the studio splash (Splash T4 of El Kiosco de Don Néstor):
hatched tero chick wearing the top of its shell, in the nest, broken shell behind, wordmark in Fredoka 700.
Coordinates are the splash's own pixels (390 wide screen); the mark is cropped with the viewBox."""

OUT = '#2A1E22'
CREAM = '#FFF4E0'; AMBER = '#F2B84B'
DARK = '#231A26'

_EGG = ('<path d="M45 2C20 2 3 40 3 70C3 98 22 114 45 114C68 114 87 98 87 70C87 40 70 2 45 2Z" style="fill: #B7AA7C; stroke: #2A1E22; stroke-width: 3"></path>'
        '<g style="fill: #3C3228"><ellipse cx="30" cy="34" rx="5" ry="4"></ellipse><ellipse cx="58" cy="26" rx="4" ry="3"></ellipse><ellipse cx="62" cy="58" rx="6" ry="4.5"></ellipse><ellipse cx="24" cy="72" rx="4.500" ry="3.500"></ellipse>'
        '<ellipse cx="48" cy="88" rx="5" ry="3.500"></ellipse><ellipse cx="70" cy="86" rx="3.500" ry="2.500"></ellipse><ellipse cx="40" cy="52" rx="3" ry="2.400"></ellipse><ellipse cx="74" cy="40" rx="2.600" ry="2"></ellipse></g>')
_EGGCLIP = 'M0 60.300L4.500 60.300L16.200 52.200L26.100 61.500L36.900 51L46.800 61.500L57.600 52.200L68.400 61.500L78.300 52.200L86.400 60.300L90 60.300L90 116L0 116Z'

_LEGS = ('<g style="fill: none; stroke-linecap: round"><path d="M50 98L48 114M43 116L48 114L54 116.500" style="stroke: #2A1E22; stroke-width: 6"></path><path d="M66 98L68 114M62 116.500L68 114L74 116" style="stroke: #2A1E22; stroke-width: 6"></path>'
         '<path d="M50 98L48 114M43 116L48 114L54 116.500" style="stroke: #E58C96; stroke-width: 3.200"></path><path d="M66 98L68 114M62 116.500L68 114L74 116" style="stroke: #E58C96; stroke-width: 3.200"></path></g>')
_BODY = ('<g transform="translate(58 80) scale(.85) translate(-58 -80)"><ellipse cx="58" cy="80" rx="31" ry="25" style="fill: #E9D7B9; stroke: #2A1E22; stroke-width: 2.590; stroke-linejoin: round"></ellipse><ellipse cx="64" cy="88" rx="20" ry="15" style="fill: #FFF7EA"></ellipse>'
         '<path d="M44 66C54 74 76 74 86 64C86 72 80 78 70 80C58 81 48 76 44 66Z" style="fill: #3A2E2A"></path><path d="M30 76C36 64 52 64 58 74C52 86 38 88 30 76Z" style="fill: #C9AE86; stroke: #FFF7EA; stroke-width: 1.600"></path></g>')
_HEAD = ('<g transform="translate(62 44) scale(1.36) translate(-62 -44)">'
         '<path d="M52 26C44 12 30 8 18 12C30 14 42 20 48 30Z" style="fill: #3A2E2A; stroke: #2A1E22; stroke-width: 1.690; stroke-linejoin: round"></path><path d="M54 30C48 22 38 20 30 22C38 24 46 28 50 34Z" style="fill: #3A2E2A; stroke: #2A1E22; stroke-width: 1.690; stroke-linejoin: round"></path>'
         '<circle cx="62" cy="44" r="24" style="fill: #E9D7B9; stroke: #2A1E22; stroke-width: 1.690; stroke-linejoin: round"></circle>'
         '<path d="M84 40C82 30 74 24 66 25C72 32 74 42 73 52C72 60 68 66 64 70L78 70C82 62 86 50 84 40Z" style="fill: #FFF7EA"></path>'
         '<path d="M84 42L98 46L84 50Z" style="fill: #E0666D; stroke: #2A1E22; stroke-width: 1.690; stroke-linejoin: round"></path>'
         '<ellipse cx="58" cy="54" rx="5" ry="3" style="fill: #F29A8E; opacity: 0.9"></ellipse>'
         '<g class="lgeye"><circle cx="66" cy="40" r="9.400" style="fill: #FFFFFF; stroke: #E0666D; stroke-width: 2.400"></circle><circle cx="68" cy="41.400" r="5.600" style="fill: #2A2024"></circle><circle cx="70.400" cy="38.800" r="2" style="fill: #FFFFFF"></circle><circle cx="65.800" cy="44" r="1" style="fill: #FFFFFF"></circle></g>'
         '<g class="lghat"><path d="M38 30C40 12 56 4 69 7C81 10 88 19 88 30L82 25L77 32L71 24L65 32L59 24L53 32L47 24L42 31Z" style="fill: #B7AA7C; stroke: #2A1E22; stroke-width: 1.800; stroke-linejoin: round"></path>'
         '<g style="fill: #3C3228"><ellipse cx="52" cy="15" rx="3.200" ry="2.400"></ellipse><ellipse cx="70" cy="12" rx="2.400" ry="1.800"></ellipse><ellipse cx="76" cy="21" rx="2.600" ry="2"></ellipse><ellipse cx="60" cy="22" rx="2" ry="1.600"></ellipse></g>'
         '<path d="M47 13C51 10 55 9 59 9" style="fill: none; stroke: #D6CBA2; stroke-width: 2; stroke-linecap: round"></path></g></g>')
_NESTBACK = '<path d="M13 89Q58 78 103 89Q58 101 13 89Z" style="fill: #7A5E3A"></path>'
_NESTFRONT = ('<path d="M15 91L6 86M101 91L110 85M18 99L8 101M98 99L108 102" style="fill: none; stroke: #6E5432; stroke-width: 2.400"></path>'
              '<path d="M13 89Q15 114 58 114Q101 114 103 89Q58 101 13 89Z" style="fill: #A98557; stroke: #2A1E22; stroke-width: 1.600"></path>'
              '<path d="M24 99L50 108M38 98L76 110M66 108L93 97M30 107L58 101M72 101L88 106" style="fill: none; stroke: #6E5432; stroke-width: 1.800"></path>')
_NEST_T = 'translate(73 420) scale(2.2593) translate(-4 -82)'
_CHICK_T = 'translate(121.300 302) scale(1.2712) translate(0 2)'
_SHELL_T = 'translate(150 358) translate(-38 8) translate(18 110) rotate(-30) translate(-18 -110)'

VB = (66, 288, 258, 212)   # x, y, w, h of the full mark in splash pixels
VBHEAD = (116, 288, 152, 152)


def mark(uid, height=None, width=None, cls='lgm', layers=4, title=''):
    """Full mark. layers (build order): 1 nest back, 2 broken shell, 3 chick, 4 nest front."""
    o = [f'<defs><clipPath id="{uid}e"><path d="{_EGGCLIP}"></path></clipPath></defs>']
    o.append(f'<g transform="{_NEST_T}">{_NESTBACK}</g>')
    if layers >= 2:
        o.append(f'<g transform="{_SHELL_T}"><g clip-path="url(#{uid}e)">{_EGG}</g></g>')
    if layers >= 3:
        o.append(f'<g transform="{_CHICK_T}"><g class="lgch">{_LEGS}{_BODY}{_HEAD}</g></g>')
    if layers >= 4:
        o.append(f'<g transform="{_NEST_T}">{_NESTFRONT}</g>')
    size = (f' height="{height}"' if height else '') + (f' width="{width}"' if width else '')
    aria = f'role="img" aria-label="{title}"' if title else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}"{size} {aria} style="overflow: visible; display: block">{"".join(o)}</svg>'


def head(uid, size=64, bg=DARK, ring=AMBER, cls='lgh'):
    """Avatar: the same drawing cropped to the head, in a circle. For favicon, app icon, small sizes."""
    cx, cy, r = 195, 356, 74
    return (f'<svg class="{cls}" viewBox="{cx - r} {cy - r} {2 * r} {2 * r}" width="{size}" height="{size}" aria-hidden="true" style="display: block">'
            f'<defs><clipPath id="{uid}h"><circle cx="{cx}" cy="{cy}" r="{r - 4}"></circle></clipPath></defs>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 4}" style="fill: {bg}"></circle>'
            f'<g clip-path="url(#{uid}h)"><g transform="{_CHICK_T}">{_BODY}{_HEAD}</g></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 4}" style="fill: none; stroke: {ring}; stroke-width: 5"></circle></svg>')


def word(size='54px', c1=CREAM, c2=AMBER, cls='lgw', stack=False):
    """Wordmark: Fredoka 700, 'Tero' + 'Games', gap 0.22em (12px at 54px)."""
    if stack:
        return (f'<span class="{cls}" style="font-size: {size}; display: inline-flex; flex-direction: column; line-height: 0.86">'
                f'<span style="color: {c1}">Tero</span><span style="color: {c2}">Games</span></span>')
    return f'<span class="{cls}" style="font-size: {size}"><span style="color: {c1}">Tero</span><span style="color: {c2}; margin-left: 0.22em">Games</span></span>'


CSS = '''.lgw{font-family:'Fredoka','Outfit',sans-serif;font-weight:700;line-height:1;white-space:nowrap;letter-spacing:0}
.lgeye{transform-box:fill-box;transform-origin:50% 50%;animation:lgblink 5.2s ease-in-out infinite}
@keyframes lgblink{0%,93%,100%{transform:scaleY(1)}96.5%{transform:scaleY(.08)}}
.lgch{transform-box:fill-box;transform-origin:50% 100%;animation:lgbreathe 3.4s ease-in-out infinite}
@keyframes lgbreathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.012,.985)}}
@media (prefers-reduced-motion:reduce){.lgeye,.lgch{animation:none}}'''
