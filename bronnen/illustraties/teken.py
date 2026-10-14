"""Stripillustraties voor zwolsite.nl in Frans-Belgische stijl: één inktlijn, vlakke zonnige kleuren.

Gebruik: python3 -I teken.py <uitmap> <logo.svg>

Alles is opgebouwd uit bouwstenen (gevels, ramen, luifels, bomen, wolken, de Peperbus,
de Sassenpoort, Museum de Fundatie en het Zwolsite-busje), zodat lijndikte en kleuren overal
gelijk zijn. Onderdelen die in de hero bewegen, krijgen een class (s-wolk, s-vogel, s-kruin,
s-bord, s-vaan, s-busje, s-wiel); de animaties zelf staan in src/components/home/Hero.astro.
Na het tekenen van de straat controleert controleer() dat er niets onbedoeld over elkaar valt.
"""
import math
import pathlib
import re
import sys

UIT = pathlib.Path(sys.argv[1])
LOGO = pathlib.Path(sys.argv[2]).read_text()

INKT = '#1f1d2b'
K = {
    'baksteen': '#c8644b', 'baksteen_d': '#a9503d', 'baksteen_l': '#d9805f',
    'creme': '#f3e2bf', 'zand': '#ead5ab', 'blauwgrijs': '#a8c0d2', 'mint': '#b6dcc9', 'roze': '#f1c7b6',
    'glas': '#cfe3f2', 'kozijn': '#fffaf0', 'leien': '#55627a', 'leien_l': '#6d7b94',
    'groen': '#8cc063', 'groen_d': '#6aa84f', 'stam': '#8a5a3b', 'geel': '#ffc83d', 'geel_d': '#f0ae1f',
    'navy': '#001f3f', 'blauw': '#0059b3', 'stoep': '#e9e0cf', 'stoep_d': '#d6cab4', 'straat': '#d9cfbd',
    'steen': '#efe3c8', 'chroom': '#d6d9de', 'rood': '#d9534f', 'hout': '#c08a55', 'hout_d': '#9a6a3c',
    'lucht': '#dcebf5', 'muur': '#f5e9cf', 'wit': '#ffffff', 'band': '#3f4a5e', 'brood': '#c98a45',
    'brood_d': '#a86c2e',
}

# De Peperbus: donkere baksteen, crème natuursteen, groen koper en een gouden haan
PB = {'baksteen': '#ad6049', 'nis': '#8d4a37', 'zebra': '#6b4535', 'steen': '#ede1c5', 'koper': '#69b294',
      'koper_d': '#4c9277', 'goud': '#e9b949', 'klok': '#232b3b', 'gat': '#3b3a4a'}
# De Sassenpoort: oranjerode baksteen en blauwgrijze leien
SP = {'baksteen': '#b9654b', 'baksteen_d': '#9b5240', 'leien': '#4f5d77', 'leien_l': '#6b7b97', 'gat': '#3b3a4a',
      'steen': '#e6d6b6'}
# Museum de Fundatie: zandkleurig paleis met het zilverblauwe Bolwerk
FU = {'gevel': '#e8d7b1', 'voeg': '#d6c299', 'lijst': '#f3ead5', 'kozijn': '#9a3f2e', 'zuil': '#f5eedd',
      'schaduw': '#cdb98f', 'deur': '#5a3b2c', 'raam_d': '#8a6f4f'}
BOLWERK_DEFS = ('<defs><pattern id="bolwerk-tegels" width="7" height="6" patternUnits="userSpaceOnUse">'
                '<rect width="7" height="6" fill="#cad3de"/>'
                '<rect x=".7" y=".6" width="5.6" height="4.8" rx="1.6" fill="#b3bfcd"/>'
                '<rect x="1.5" y="1.2" width="2.2" height="1.5" rx=".75" fill="#f3f6fa"/>'
                '</pattern></defs>')


def g(n):
    return f'{n:.1f}'.rstrip('0').rstrip('.')


def lijn(stroke, sw):
    return f' stroke="{stroke}" stroke-width="{g(sw)}"' if sw else ''


def pad(d, fill='none', sw=2.5, stroke=INKT, extra=''):
    return f'<path d="{d}" fill="{fill}"{lijn(stroke, sw)}{extra}/>'


def rh(x, y, w, h, fill, sw=2, rx=0, stroke=INKT):
    r = f' rx="{g(rx)}"' if rx else ''
    return f'<rect x="{g(x)}" y="{g(y)}" width="{g(w)}" height="{g(h)}"{r} fill="{fill}"{lijn(stroke, sw)}/>'


def cirkel(cx, cy, r, fill, sw=2, stroke=INKT):
    return f'<circle cx="{g(cx)}" cy="{g(cy)}" r="{g(r)}" fill="{fill}"{lijn(stroke, sw)}/>'


def streep(x1, y1, x2, y2, sw=2, stroke=INKT):
    return f'<path d="M{g(x1)} {g(y1)}L{g(x2)} {g(y2)}" fill="none"{lijn(stroke, sw)}/>'


def groep(inhoud, transform=''):
    t = f' transform="{transform}"' if transform else ''
    return f'<g{t}>{inhoud}</g>'


def svg(b, h, inhoud):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g(b)} {g(h)}" '
            f'stroke-linejoin="round" stroke-linecap="round">{inhoud}</svg>')


# ---------------------------------------------------------------------------
# Controle: alles in de straat meldt zijn plek met vak(). controleer() kijkt daarna of er niets
# over elkaar valt wat niet over elkaar hoort, zoals twee ramen, een raam en een luifel, een boom
# voor een winkelpui of een lantaarn voor een deur. Zo blijven de details netjes als je iets
# verschuift.
# ---------------------------------------------------------------------------

VAKKEN = []

# Onderdelen van een gevel: die mogen elkaar binnen hetzelfde pand nooit raken (behalve een luifel
# boven de etalage) en blijven binnen hun eigen pand.
GEVEL = {'raam', 'deur', 'etalage', 'luifel', 'paal'}
VERBODEN = {
    *(('bord', b) for b in ('raam', 'deur', 'etalage', 'luifel', 'paal', 'kruin', 'lantaarn', 'monument')),
    *(('kruin', b) for b in ('luifel', 'etalage', 'deur', 'paal', 'lantaarn', 'monument')),
    *(('stam', b) for b in ('deur', 'lantaarn', 'fiets', 'plantenbak', 'paal')),
    *(('lantaarn', b) for b in ('deur', 'raam', 'paal', 'fiets', 'plantenbak', 'monument', 'lantaarn')),
    *(('fiets', b) for b in ('deur', 'paal', 'plantenbak', 'fiets', 'monument')),
    *(('plantenbak', b) for b in ('deur', 'paal', 'plantenbak', 'monument')),
}


def vak(soort, x0, y0, x1, y1, pand=None):
    VAKKEN.append((soort, x0, y0, x1, y1, pand))


def controleer():
    def raakt(a, b):
        return min(a[3], b[3]) - max(a[1], b[1]) > 0.5 and min(a[4], b[4]) - max(a[2], b[2]) > 0.5

    def naam(v):
        return f'{v[0]} (x {g(v[1])}-{g(v[3])}, y {g(v[2])}-{g(v[4])})'

    fouten = []
    panden = {v[5]: v for v in VAKKEN if v[0] == 'pand'}
    for i, a in enumerate(VAKKEN):
        if a[0] in GEVEL and not (panden[a[5]][1] < a[1] and a[3] < panden[a[5]][3]):
            fouten.append(f'{naam(a)} steekt buiten zijn pand')
        for b in VAKKEN[i + 1:]:
            if not raakt(a, b):
                continue
            zelfde_gevel = a[0] in GEVEL and b[0] in GEVEL and a[5] == b[5] and {a[0], b[0]} != {'luifel', 'etalage'}
            if zelfde_gevel or (a[0], b[0]) in VERBODEN or (b[0], a[0]) in VERBODEN:
                fouten.append(f'{naam(a)} raakt {naam(b)}')
    if fouten:
        sys.exit('De straat klopt niet:\n  ' + '\n  '.join(fouten))


# ---------------------------------------------------------------------------
# Bouwstenen
# ---------------------------------------------------------------------------

def blob(cirkels, fill, sw=2.6):
    """Wolk of boomkruin: overlappende cirkels met alleen een inktlijn om de buitenkant."""
    onder = ''.join(cirkel(x, y, r + sw / 2, INKT, 0) for x, y, r in cirkels)
    boven = ''.join(cirkel(x, y, r - sw / 2, fill, 0) for x, y, r in cirkels)
    return onder + boven


def wolk(x, y, s=1.0, duur=None, vertraging=0):
    c = [(0, 0, 22), (24, -10, 26), (52, -2, 22), (74, 6, 15), (-20, 8, 14), (30, 10, 18)]
    inhoud = blob([(x + a * s, y + b * s, r * s) for a, b, r in c], K['wit'], 2.4)
    if duur:
        return f'<g class="s-wolk" style="--d:{duur}s;--v:{vertraging}s">{inhoud}</g>'
    return inhoud


def boom(x, grond, s=1.0, kleur=None, vertraging=None):
    """Opgekroonde straatboom: de kruin begint boven de winkelpuien, zodat luifels en deuren
    in zicht blijven. De kruin wiegt, dus het vak krijgt wat speling."""
    kleur = kleur or K['groen']
    stam = pad(f'M{g(x - 7 * s)} {g(grond)}L{g(x - 5 * s)} {g(grond - 100 * s)}L{g(x + 5 * s)} {g(grond - 100 * s)}L{g(x + 7 * s)} {g(grond)}Z', K['stam'], 2.4)
    tak = streep(x, grond - 108 * s, x - 16 * s, grond - 126 * s, 2.2) + streep(x + 1 * s, grond - 114 * s, x + 18 * s, grond - 132 * s, 2.2)
    c = [(0, -140, 38), (-30, -126, 30), (30, -128, 32), (-14, -170, 30), (18, -168, 32), (0, -114, 24), (-38, -152, 22), (40, -154, 24)]
    kruin = blob([(x + a * s, grond + b * s, r * s) for a, b, r in c], kleur, 2.6)
    for a, b, r in c:
        vak('kruin', x + (a - r) * s - 3, grond + (b - r) * s - 3, x + (a + r) * s + 3, grond + (b + r) * s + 3)
    vak('stam', x - 8 * s, grond - 100 * s, x + 8 * s, grond)
    # Een paar inktkrulletjes in de kruin, zoals in een strip
    krul = ''.join(pad(f'M{g(x + a * s)} {g(grond + b * s)}q{g(5 * s)} {g(-6 * s)} {g(10 * s)} 0', 'none', 1.6, K['groen_d'])
                   for a, b in [(-20, -142), (8, -158), (16, -126), (-8, -180), (-34, -130)])
    if vertraging is not None:
        return stam + tak + f'<g class="s-kruin" style="--v:{vertraging}s">{kruin}{krul}</g>'
    return stam + tak + kruin + krul


def raam(x, y, w, h, luik=None, bloembak=False):
    s = ''
    if luik:
        lb = w * 0.42
        s += rh(x - lb - 2, y, lb, h, luik, 1.6) + rh(x + w + 2, y, lb, h, luik, 1.6)
        s += streep(x - lb / 2 - 2, y + 4, x - lb / 2 - 2, y + h - 4, 1.2) + streep(x + w + 2 + lb / 2, y + 4, x + w + 2 + lb / 2, y + h - 4, 1.2)
    s += rh(x, y, w, h, K['kozijn'], 1.9)
    s += rh(x + 3, y + 3, w - 6, h - 6, K['glas'], 0)
    s += streep(x + w / 2, y + 3, x + w / 2, y + h - 3, 2.4, K['kozijn'])
    s += streep(x + 3, y + h * 0.45, x + w - 3, y + h * 0.45, 2.4, K['kozijn'])
    s += streep(x + 6, y + h * 0.36, x + w / 2 - 5, y + 7, 1.5, K['wit'])
    s += rh(x, y, w, h, 'none', 1.9)
    if bloembak:
        s += rh(x - 3, y + h, w + 6, 7, K['hout'], 1.6)
        s += ''.join(cirkel(x + i * (w / 4), y + h - 1, 3.2, K['rood'], 1.2) for i in range(1, 4))
    return s


def deur(x, y, w, h, kleur):
    s = pad(f'M{g(x)} {g(y + h)}L{g(x)} {g(y + w / 2)}A{g(w / 2)} {g(w / 2)} 0 0 1 {g(x + w)} {g(y + w / 2)}L{g(x + w)} {g(y + h)}Z', kleur, 2)
    s += rh(x + w * 0.22, y + w * 0.5, w * 0.56, h * 0.28, K['glas'], 1.4)
    s += cirkel(x + w * 0.78, y + h * 0.62, 1.8, K['geel'], 1)
    return s


def luifel(x, y, w, h, kleur1, kleur2, stroken=7):
    """Gestreepte zonneluifel met geschulpte rand."""
    s = ''
    uit = 6  # onderkant steekt iets verder uit
    for i in range(stroken):
        x0 = x + w * i / stroken
        x1 = x + w * (i + 1) / stroken
        b0 = x - uit + (w + 2 * uit) * i / stroken
        b1 = x - uit + (w + 2 * uit) * (i + 1) / stroken
        s += pad(f'M{g(x0)} {g(y)}L{g(x1)} {g(y)}L{g(b1)} {g(y + h)}L{g(b0)} {g(y + h)}Z', kleur1 if i % 2 == 0 else kleur2, 0)
        r = (b1 - b0) / 2
        s += pad(f'M{g(b0)} {g(y + h)}A{g(r)} {g(r * 0.9)} 0 0 0 {g(b1)} {g(y + h)}', kleur1 if i % 2 == 0 else kleur2, 1.8)
    s += pad(f'M{g(x)} {g(y)}L{g(x + w)} {g(y)}L{g(x + w + uit)} {g(y + h)}L{g(x - uit)} {g(y + h)}Z', 'none', 2.2)
    s += rh(x - 3, y - 4, w + 6, 5, K['band'], 1.6)
    return s


def gevel(x, w, y0, top, soort, grond):
    """Contour van een Zwols pand, van linksonder via de gevel naar rechtsonder."""
    xr = x + w
    h = y0 - top
    if soort == 'trap':
        n = 3
        tw = w * 0.24
        sh = h / (n + 0.8)
        sb = (w - tw) / 2 / n
        d = f'M{g(x)} {g(grond)}L{g(x)} {g(y0)}'
        cx, cy = x, y0
        for _ in range(n):
            cy -= sh
            d += f'L{g(cx)} {g(cy)}'
            cx += sb
            d += f'L{g(cx)} {g(cy)}'
        d += f'L{g(cx)} {g(top)}L{g(cx + tw)} {g(top)}L{g(cx + tw)} {g(cy)}'
        cx += tw
        for _ in range(n):
            cx += sb
            d += f'L{g(cx)} {g(cy)}'
            cy += sh
            d += f'L{g(cx)} {g(cy)}'
        d += f'L{g(xr)} {g(grond)}Z'
        return d
    if soort == 'klok':
        yc = y0 - 1.38 * h
        return (f'M{g(x)} {g(grond)}L{g(x)} {g(y0)}C{g(x)} {g(y0 - h * 0.28)} {g(x + w * 0.2)} {g(y0 - h * 0.2)} {g(x + w * 0.2)} {g(y0 - h * 0.48)}'
                f'L{g(x + w * 0.2)} {g(y0 - h * 0.62)}Q{g(x + w * 0.5)} {g(yc)} {g(x + w * 0.8)} {g(y0 - h * 0.62)}'
                f'L{g(x + w * 0.8)} {g(y0 - h * 0.48)}C{g(x + w * 0.8)} {g(y0 - h * 0.2)} {g(xr)} {g(y0 - h * 0.28)} {g(xr)} {g(y0)}L{g(xr)} {g(grond)}Z')
    if soort == 'hals':
        return (f'M{g(x)} {g(grond)}L{g(x)} {g(y0)}Q{g(x + w * 0.2)} {g(y0)} {g(x + w * 0.22)} {g(y0 - h * 0.35)}'
                f'L{g(x + w * 0.22)} {g(y0 - h * 0.7)}L{g(x + w * 0.5)} {g(top)}L{g(x + w * 0.78)} {g(y0 - h * 0.7)}'
                f'L{g(x + w * 0.78)} {g(y0 - h * 0.35)}Q{g(x + w * 0.8)} {g(y0)} {g(xr)} {g(y0)}L{g(xr)} {g(grond)}Z')
    if soort == 'punt':
        return f'M{g(x)} {g(grond)}L{g(x)} {g(y0)}L{g(x + w / 2)} {g(top)}L{g(xr)} {g(y0)}L{g(xr)} {g(grond)}Z'
    return f'M{g(x)} {g(grond)}L{g(x)} {g(y0)}L{g(xr)} {g(y0)}L{g(xr)} {g(grond)}Z'


BENEDEN = 72     # hoogte van de begane grond
VERDIEPING = 56  # hoogte van elke verdieping daarboven
RAAMHOOGTE = 38


def raamindeling(w, ramen, luik):
    """Middens (vanaf de linkerkant van het pand) en breedte van de ramen op een verdieping.
    Met luiken staan de ramen verder uit elkaar, zodat de luiken van twee ramen elkaar niet raken.
    Naast de buitenste ramen blijft ruimte voor een uithangbord."""
    if luik:
        return [w * 0.27, w * 0.73], w * 0.19
    if ramen == 3:
        return [w * 0.2, w * 0.5, w * 0.8], w * 0.17
    return [w * 0.32, w * 0.68], w * 0.2


def pand(x, w, y0, top, soort, kleur, grond, winkel=None, luik=None, bloembak=False, ramen=2, deurkleur=None):
    """Een Zwols pand: gevel, zolderraam, zoveel verdiepingen als er passen tussen de gevelvoet (y0)
    en de begane grond, en onderin een voordeur met twee ramen of een winkelpui met etalage en
    luifel. Een winkel heeft de deur rechts, of links met winkel['deur'] = 'links'."""
    s = pad(gevel(x, w, y0, top, soort, grond), kleur, 2.8)
    xr = x + w
    beneden = grond - BENEDEN
    vak('pand', x, top, xr, grond, x)
    if soort == 'plat':
        s += rh(x, y0 - 9, w, 10, K['steen'], 2.2)
    # Zolderraam in de gevel
    if soort in ('trap', 'klok', 'hals', 'punt') and y0 - top > 40:
        rw, rh_ = w * 0.18, (y0 - top) * 0.32
        rx, ry = x + w / 2 - rw / 2, y0 - (y0 - top) * 0.55
        s += raam(rx, ry, rw, rh_)
        vak('raam', rx, ry, rx + rw, ry + rh_, x)
    # Verdiepingen, van onder naar boven, en alleen zoveel als er helemaal passen
    middens, rw = raamindeling(w, ramen, luik)
    luikbreedte = rw * 0.42 + 2 if luik else 0
    v = 0
    while beneden - 10 - v * VERDIEPING - RAAMHOOGTE >= y0 + 8:
        ry = beneden - 10 - v * VERDIEPING - RAAMHOOGTE
        bak = bloembak and v == 0
        for m in middens:
            rx = x + m - rw / 2
            s += raam(rx, ry, rw, RAAMHOOGTE, luik=luik, bloembak=bak)
            vak('raam', rx - luikbreedte, ry, rx + rw + luikbreedte, ry + RAAMHOOGTE, x)
            if bak:
                vak('raam', rx - 3, ry + RAAMHOOGTE, rx + rw + 3, ry + RAAMHOOGTE + 7, x)
        v += 1
    # Begane grond
    deurhoogte = grond - beneden - 10
    if winkel:
        links = winkel.get('deur') == 'links'
        paal = winkel.get('paal')
        dw = w * 0.22
        ew = w * (0.5 if paal else 0.54)
        dx = x + w * 0.08 if links else xr - w * 0.3
        ex = x + w * 0.38 if links else x + 12
        s += rh(ex, beneden + 18, ew, grond - beneden - 22, K['glas'], 2.2)
        s += streep(ex + 6, beneden + 26, ex + 20, beneden + 22, 1.5, K['wit'])
        vak('etalage', ex, beneden + 18, ex + ew, grond - 4, x)
        if winkel.get('brood'):
            for i in range(3):
                bx = ex + 12 + i * (ew - 24) / 3
                s += pad(f'M{g(bx)} {g(grond - 12)}q{g(9)} {g(-14)} {g(18)} 0z', K['brood'], 1.6)
                s += streep(bx + 6, grond - 15, bx + 9, grond - 18, 1.2, K['brood_d'])
        if paal:
            # Kapperspaal tussen etalage en deur, onder de luifel
            px = (ex + ew + dx) / 2
            s += rh(px - 4, beneden + 30, 8, 34, K['wit'], 1.6, 3)
            s += ''.join(pad(f'M{g(px - 4)} {g(beneden + 34 + i * 8)}L{g(px + 4)} {g(beneden + 30 + i * 8)}', 'none', 2.2, K['rood']) for i in range(4))
            vak('paal', px - 4, beneden + 30, px + 4, beneden + 64, x)
        s += deur(dx, beneden + 10, dw, deurhoogte, deurkleur or K['navy'])
        vak('deur', dx, beneden + 10, dx + dw, grond, x)
        s += luifel(ex - 4, beneden + 4, ew + 8, 16, winkel['kleur1'], winkel['kleur2'])
        vak('luifel', ex - 10, beneden, ex + ew + 10, beneden + 27, x)
    else:
        dx, dw = x + w * 0.39, w * 0.22
        s += deur(dx, beneden + 10, dw, deurhoogte, deurkleur or K['groen_d'])
        vak('deur', dx, beneden + 10, dx + dw, grond, x)
        rw = w * 0.2
        for rx in (x + w * 0.12, xr - w * 0.12 - rw):
            s += raam(rx, beneden + 18, rw, 36)
            vak('raam', rx, beneden + 18, rx + rw, beneden + 54, x)
    return s


def lantaarn(x, grond, h=110):
    vak('lantaarn', x - 12, grond - h - 30, x + 12, grond - h)
    vak('lantaarn', x - 3.5, grond - h, x + 3.5, grond)
    s = rh(x - 2.5, grond - h, 5, h, K['band'], 1.6)
    s += rh(x - 9, grond - 6, 18, 6, K['band'], 1.6, 2)
    s += pad(f'M{g(x - 10)} {g(grond - h)}L{g(x + 10)} {g(grond - h)}L{g(x + 7)} {g(grond - h - 20)}L{g(x - 7)} {g(grond - h - 20)}Z', K['geel'], 2)
    s += pad(f'M{g(x - 12)} {g(grond - h - 20)}L{g(x)} {g(grond - h - 30)}L{g(x + 12)} {g(grond - h - 20)}Z', K['band'], 2)
    return s


def fiets(x, grond, kleur=None):
    kleur = kleur or K['blauw']
    r = 15
    vak('fiets', x - r - 1, grond - r - 40, x + 46 + r + 1, grond)
    s = cirkel(x, grond - r, r, 'none', 2.2) + cirkel(x + 46, grond - r, r, 'none', 2.2)
    s += cirkel(x, grond - r, 2, INKT, 0) + cirkel(x + 46, grond - r, 2, INKT, 0)
    s += pad(f'M{g(x)} {g(grond - r)}L{g(x + 18)} {g(grond - r - 22)}L{g(x + 40)} {g(grond - r - 22)}L{g(x + 46)} {g(grond - r)}M{g(x + 18)} {g(grond - r - 22)}L{g(x + 24)} {g(grond - r)}L{g(x)} {g(grond - r)}M{g(x + 24)} {g(grond - r)}L{g(x + 40)} {g(grond - r - 22)}', 'none', 2.8, kleur)
    s += pad(f'M{g(x + 15)} {g(grond - r - 28)}L{g(x + 24)} {g(grond - r - 28)}', 'none', 3, INKT)
    s += pad(f'M{g(x + 40)} {g(grond - r - 22)}L{g(x + 37)} {g(grond - r - 32)}L{g(x + 46)} {g(grond - r - 34)}', 'none', 2.4, INKT)
    s += rh(x + 28, grond - r - 34, 20, 10, K['rood'], 1.6, 2)  # mandje met bloemen
    s += cirkel(x + 33, grond - r - 36, 3, K['geel'], 1) + cirkel(x + 41, grond - r - 37, 3, K['roze'], 1)
    return s


def vogel(x, y, s=1.0):
    vleugels = pad(f'M{g(x - 7 * s)} {g(y - 2 * s)}q{g(4 * s)} {g(-4 * s)} {g(7 * s)} {g(2 * s)}q{g(3 * s)} {g(-6 * s)} {g(7 * s)} {g(-2 * s)}', 'none', 1.8)
    return f'<g class="s-vogel">{vleugels}</g>'


def ledemaat(d, kleur, dik):
    """Arm of been: een dikke inktstreep met daarop een iets dunnere kleurstreep."""
    return pad(d, 'none', dik + 3.4, INKT) + pad(d, 'none', dik, kleur)


def figuur(x, grond, shirt, broek, haar, huid='#f2c39c', s=1.0, lopen=True, lang_haar=False, tas=None, rok=False):
    """Eenvoudig stripfiguurtje van ongeveer 84 eenheden hoog, voeten op `grond`."""
    def P(a, b):
        return f'{g(x + a * s)} {g(grond - b * s)}'

    o = ''
    if lopen:
        o += ledemaat(f'M{P(-3, 34)}L{P(-10, 4)}', broek, 6.5 * s) + ledemaat(f'M{P(3, 34)}L{P(9, 4)}', broek, 6.5 * s)
        voeten = [(-12, 2), (11, 2)]
    else:
        o += ledemaat(f'M{P(-4, 34)}L{P(-4, 4)}', broek, 6.5 * s) + ledemaat(f'M{P(4, 34)}L{P(4, 4)}', broek, 6.5 * s)
        voeten = [(-5, 2), (5, 2)]
    for a, b in voeten:
        o += f'<ellipse cx="{g(x + a * s)}" cy="{g(grond - b * s)}" rx="{g(5.5 * s)}" ry="{g(3 * s)}" fill="{INKT}"/>'
    if rok:
        o += pad(f'M{P(-9, 40)}L{P(9, 40)}L{P(14, 22)}L{P(-14, 22)}Z', broek, 2.2)
    o += pad(f'M{P(-10, 60)}Q{P(0, 64)} {P(10, 60)}L{P(11, 34)}Q{P(0, 31)} {P(-11, 34)}Z', shirt, 2.2)
    o += ledemaat(f'M{P(-9, 57)}L{P(-15, 37)}', shirt, 5.5 * s) + ledemaat(f'M{P(9, 57)}L{P(15, 38)}', shirt, 5.5 * s)
    o += cirkel(x - 15 * s, grond - 35 * s, 3 * s, huid, 1.6) + cirkel(x + 15 * s, grond - 36 * s, 3 * s, huid, 1.6)
    if tas:
        o += pad(f'M{P(12, 36)}Q{P(16, 46)} {P(22, 36)}', 'none', 1.8)
        o += rh(x + 9 * s, grond - 36 * s, 16 * s, 14 * s, tas, 2, 2)
    if lang_haar:
        o += pad(f'M{P(-10, 76)}Q{P(-13, 62)} {P(-9, 56)}L{P(9, 56)}Q{P(13, 62)} {P(10, 76)}Z', haar, 2)
    o += cirkel(x, grond - 72 * s, 10 * s, huid, 2.2)
    o += pad(f'M{P(-10.5, 72)}Q{P(-11, 86)} {P(0, 85)}Q{P(11, 86)} {P(10.5, 72)}Q{P(5, 77)} {P(-1, 76)}Q{P(-7, 75)} {P(-10.5, 72)}Z', haar, 2)
    o += cirkel(x - 3.5 * s, grond - 71 * s, 1.2 * s, INKT, 0) + cirkel(x + 3.5 * s, grond - 71 * s, 1.2 * s, INKT, 0)
    o += pad(f'M{P(-3, 67)}Q{P(0, 64.5)} {P(3, 67)}', 'none', 1.4)
    return o


def uithangbord(x, y, icoon, kleur, links=False, vertraging=0):
    """Uithangbord aan een smeedijzeren arm. x = gevel; het bord hangt naar rechts (of links) en
    schommelt, dus het vak krijgt wat speling."""
    r = -1 if links else 1
    arm = pad(f'M{g(x)} {g(y)}L{g(x + r * 30)} {g(y)}M{g(x)} {g(y + 9)}Q{g(x + r * 9)} {g(y + 2)} {g(x + r * 16)} {g(y)}', 'none', 2.2)
    bx = x + r * 15 - 12
    o = streep(bx + 6, y, bx + 6, y + 5, 1.4) + streep(bx + 18, y, bx + 18, y + 5, 1.4)
    o += rh(bx, y + 5, 24, 20, kleur, 2.2, 4)
    vak('bord', bx - 4, y + 4, bx + 28, y + 27)
    cx, cy = bx + 12, y + 15
    if icoon == 'brood':
        o += pad(f'M{g(cx - 8)} {g(cy + 4)}Q{g(cx)} {g(cy - 8)} {g(cx + 8)} {g(cy + 4)}Z', K['brood'], 1.6)
        o += streep(cx - 2, cy - 1, cx + 1, cy - 4, 1.2, K['brood_d']) + streep(cx + 3, cy, cx + 5, cy - 3, 1.2, K['brood_d'])
    elif icoon == 'schaar':
        o += cirkel(cx - 4, cy + 4, 3, 'none', 1.6) + cirkel(cx + 4, cy + 4, 3, 'none', 1.6)
        o += streep(cx - 2, cy + 2, cx + 5, cy - 7, 1.6) + streep(cx + 2, cy + 2, cx - 5, cy - 7, 1.6)
    elif icoon == 'kop':
        o += pad(f'M{g(cx - 7)} {g(cy - 4)}L{g(cx + 5)} {g(cy - 4)}L{g(cx + 4)} {g(cy + 5)}Q{g(cx - 1)} {g(cy + 7)} {g(cx - 6)} {g(cy + 5)}Z', K['wit'], 1.6)
        o += pad(f'M{g(cx + 5)} {g(cy - 2)}q5 0 4 4t-5 3', 'none', 1.5)
    return arm + f'<g class="s-bord" style="--v:{vertraging}s">{o}</g>'


def plantenbak(x, grond):
    vak('plantenbak', x - 14, grond - 46, x + 14, grond)
    o = pad(f'M{g(x - 13)} {g(grond - 22)}L{g(x + 13)} {g(grond - 22)}L{g(x + 10)} {g(grond)}L{g(x - 10)} {g(grond)}Z', K['baksteen_l'], 2.2)
    o += blob([(x, grond - 32, 13), (x - 10, grond - 26, 9), (x + 10, grond - 26, 9)], K['groen'], 2.2)
    o += ''.join(cirkel(x + a, grond - b, 2.6, kleur, 1) for a, b, kleur in [(-6, 36, K['rood']), (5, 38, K['geel']), (9, 28, K['rood']), (-9, 27, K['roze'])])
    return o


def logo_inhoud(woordkleur, schildkleur):
    binnen = re.search(r'<svg[^>]*>(.*)</svg>', LOGO, re.S).group(1)
    binnen = binnen.replace('fill="currentColor"', f'fill="{woordkleur}"').replace('fill="#0059b3"', f'fill="{schildkleur}"')
    return binnen


def busje(x, grond, s=1.0, rijdend=False, anim=False):
    """Het gele Zwolsite-bestelbusje: een eigen oldtimer, naar rechts gericht. x = linkerkant.
    Met anim=True krijgt het busje een groep (s-busje) en de wielen elk een groep (s-wiel)."""
    def p(px, py):
        return f'{g(x + px * s)} {g(grond - (168 - py) * s)}'

    def ps(v):
        return g(v * s)

    out = ''
    out += f'<ellipse cx="{g(x + 160 * s)}" cy="{g(grond - 1 * s)}" rx="{ps(140)}" ry="{ps(6)}" fill="{INKT}" fill-opacity="0.18"/>'
    if rijdend:
        out += ''.join(streep(x + a * s, grond - b * s, x + (a + c) * s, grond - b * s, 2.8) for a, b, c in [(-34, 62, 26), (-46, 84, 30), (-30, 106, 20)])
    romp = (f'M{p(22, 146)}L{p(20, 70)}Q{p(20, 32)} {p(54, 30)}L{p(176, 28)}Q{p(200, 27)} {p(210, 40)}'
            f'L{p(232, 74)}Q{p(238, 84)} {p(262, 88)}Q{p(296, 92)} {p(299, 118)}L{p(299, 138)}Q{p(299, 148)} {p(289, 148)}'
            f'L{p(268, 148)}A{ps(31)} {ps(31)} 0 0 0 {p(208, 148)}L{p(108, 148)}A{ps(31)} {ps(31)} 0 0 0 {p(48, 148)}'
            f'L{p(30, 148)}Q{p(22, 148)} {p(22, 140)}Z')
    out += pad(romp, K['geel'], 3)
    # Onderste rand in een donkerder geel, voor wat diepte
    out += pad(f'M{p(24, 122)}L{p(296, 122)}', 'none', 1.6, K['geel_d'])
    # Navy streep met logo
    out += pad(f'M{p(21, 104)}L{p(298, 104)}L{p(298, 112)}L{p(21, 112)}Z', K['navy'], 0)
    out += pad(romp, 'none', 3)
    out += groep(logo_inhoud(K['navy'], K['blauw']), f'translate({g(x + 42 * s)} {g(grond - (168 - 62) * s)}) scale({0.05 * s:.4f})')
    # Cabine: deurlijn, raam, handgreep, spiegel
    out += pad(f'M{p(172, 34)}L{p(172, 146)}', 'none', 2)
    out += pad(f'M{p(180, 40)}L{p(204, 40)}Q{p(210, 40)} {p(214, 46)}L{p(226, 70)}Q{p(228, 76)} {p(220, 76)}L{p(180, 76)}Q{p(176, 76)} {p(176, 72)}L{p(176, 44)}Q{p(176, 40)} {p(180, 40)}Z', K['glas'], 2.2)
    out += pad(f'M{p(184, 66)}L{p(198, 46)}M{p(192, 68)}L{p(204, 50)}', 'none', 1.8, K['wit'])
    out += rh(x + 180 * s, grond - (168 - 86) * s, 12 * s, 4 * s, K['chroom'], 1.4, 2)
    out += rh(x + 226 * s, grond - (168 - 60) * s, 7 * s, 12 * s, K['band'], 1.4, 2)
    # Koplamp en bumpers
    out += cirkel(x + 282 * s, grond - (168 - 98) * s, 10 * s, K['chroom'], 2)
    out += cirkel(x + 282 * s, grond - (168 - 98) * s, 6.5 * s, '#fff6d1', 1.4)
    out += rh(x + 282 * s, grond - (168 - 134) * s, 24 * s, 9 * s, K['chroom'], 2, 4)
    out += rh(x + 10 * s, grond - (168 - 134) * s, 22 * s, 9 * s, K['chroom'], 2, 4)
    # Wielen, met vier stipjes op de wieldop zodat je ze ziet draaien
    for wx in (78, 238):
        cx, cy = x + wx * s, grond - 26 * s
        wiel = cirkel(cx, cy, 26 * s, '#2b2a33', 2.4) + cirkel(cx, cy, 17 * s, K['wit'], 1.6) + cirkel(cx, cy, 10 * s, K['chroom'], 1.6)
        wiel += ''.join(cirkel(cx + math.cos(a) * 13.5 * s, cy + math.sin(a) * 13.5 * s, 1.7 * s, '#9aa1ab', 0)
                        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2))
        wiel += cirkel(cx, cy, 3 * s, INKT, 0)
        out += f'<g class="s-wiel">{wiel}</g>' if anim else wiel
    return f'<g class="s-busje">{out}</g>' if anim else out


def spitsboog(xc, onder, top, b):
    """Gotische spitsboog (nis, venster of poort) in schermcoördinaten, van `onder` tot `top`."""
    x0, x1 = xc - b / 2, xc + b / 2
    ys = top + b * 0.7
    return (f'M{g(x0)} {g(onder)}L{g(x0)} {g(ys)}Q{g(x0)} {g(top + b * 0.12)} {g(xc)} {g(top)}'
            f'Q{g(x1)} {g(top + b * 0.12)} {g(x1)} {g(ys)}L{g(x1)} {g(onder)}Z')


def rondboog(xc, onder, top, b):
    """Venster met een halfronde bovenkant, van `onder` tot `top` (schermcoördinaten)."""
    x0, x1, r = xc - b / 2, xc + b / 2, b / 2
    return f'M{g(x0)} {g(onder)}L{g(x0)} {g(top + r)}A{g(r)} {g(r)} 0 0 1 {g(x1)} {g(top + r)}L{g(x1)} {g(onder)}Z'


def weerhaan(x, y, s=1.0):
    """Gouden weerhaan op een stang: de stang links (x), de poten op hoogte y, kijkend naar rechts."""
    def P(a, b):
        return f'{g(x + a * s)} {g(y - b * s)}'

    lijf = (f'M{P(1, 2)}L{P(1, 14)}Q{P(4, 11)} {P(6, 9)}L{P(11, 9)}Q{P(11, 13)} {P(13, 15)}'
            f'L{P(15, 14)}L{P(17.5, 12.5)}L{P(15, 12)}Q{P(15, 6)} {P(11, 2)}Z')
    kam = pad(f'M{P(12, 15)}L{P(13.5, 17.5)}L{P(14.5, 15.5)}Z', K['rood'], 1)
    return pad(lijf, PB['goud'], 1.3) + kam


def vaan(x, y, s=1.0):
    """Gouden windvaantje (vlaggetje) aan een stang; de stang links (x), bovenkant op y."""
    return pad(f'M{g(x)} {g(y)}L{g(x + 12 * s)} {g(y + 2 * s)}L{g(x + 9 * s)} {g(y + 5 * s)}L{g(x)} {g(y + 6 * s)}Z', PB['goud'], 1.2)


def peperbus(cx, grond, s=1.0):
    """De Peperbus (Onze Lieve Vrouwetoren): een slanke bakstenen toren met spitsboognissen,
    een stenen omloop, een gestreepte achtkantige lantaarn met klok, een tweede balustrade,
    een groene koperen koepel en een gouden weerhaan. cx = midden, grond = voet van de toren."""
    def y(v):
        return grond - v * s

    def w(v):
        return v * s

    def X(v):
        return cx + v * s

    o = ''
    # Schacht met steunbeerlijnen
    o += rh(X(-29), y(250), w(58), w(250), PB['baksteen'], 2.6)
    o += streep(X(-23), y(3), X(-23), y(247), 1.2, PB['nis']) + streep(X(23), y(3), X(23), y(247), 1.2, PB['nis'])
    # Onderin het spitsboogportaal; daarboven twee verdiepingen met elk drie slanke nissen
    o += pad(spitsboog(cx, y(4), y(80), w(30)), PB['nis'], 1.8)
    o += pad(spitsboog(cx, y(4), y(56), w(18)), PB['gat'], 1.6)
    for v in (88, 164):
        o += rh(X(-31), y(v + 3.5), w(62), w(3.5), PB['steen'], 1.4)
    for onder, top in ((96, 156), (172, 246)):
        for i, dx in enumerate((-14, 0, 14)):
            open_gat = onder == 172 and i == 1
            o += pad(spitsboog(X(dx), y(onder), y(top), w(9)), PB['gat'] if open_gat else PB['nis'], 1.6)
            if not open_gat:
                o += streep(X(dx), y(onder + 3), X(dx), y(top - 7), 1.0, PB['baksteen'])
    # Omloop: lijst, balustrade en hoekblokken met pinakels
    o += rh(X(-33), y(255), w(66), w(5), PB['steen'], 2)
    o += rh(X(-30), y(263), w(60), w(8), PB['steen'], 1.8)
    o += ''.join(streep(X(-26 + i * 4.33), y(256.5), X(-26 + i * 4.33), y(261.5), 1.0) for i in range(13))
    for dx in (-33, 24):
        o += rh(X(dx), y(269), w(9), w(14), PB['steen'], 1.8)
        o += pad(f'M{g(X(dx))} {g(y(269))}L{g(X(dx + 4.5))} {g(y(276))}L{g(X(dx + 9))} {g(y(269))}Z', PB['steen'], 1.4)
    # Achtkantige lantaarn, smaller dan de schacht, met strepen van baksteen en natuursteen
    o += rh(X(-22), y(268), w(44), w(5), PB['zebra'], 1.8)
    o += rh(X(-20), y(320), w(40), w(52), PB['steen'], 0)
    for v in range(270, 318, 5):
        o += rh(X(-20), y(v + 3.2), w(40), w(3.2), PB['zebra'], 0)
    for dx in (-20, 11):
        o += f'<rect x="{g(X(dx))}" y="{g(y(320))}" width="{g(w(9))}" height="{g(w(52))}" fill="{INKT}" fill-opacity="0.14"/>'
    o += streep(X(-11), y(268), X(-11), y(320), 1.2) + streep(X(11), y(268), X(11), y(320), 1.2)
    # Rondboogopeningen met een stenen omlijsting, en de zwart-gouden klok
    o += pad(rondboog(cx, y(271), y(316), w(12)), PB['steen'], 1.4)
    o += pad(rondboog(cx, y(272), y(314), w(8)), PB['gat'], 1.4)
    for dx in (-15.5, 15.5):
        o += pad(rondboog(X(dx), y(272), y(313), w(5)), PB['steen'], 1.1)
        o += pad(rondboog(X(dx), y(273), y(311), w(3)), PB['gat'], 0)
    o += cirkel(cx, y(293), w(6.5), PB['klok'], 1.6, PB['goud'])
    o += streep(cx, y(293), cx, y(298), 1.3, PB['goud']) + streep(cx, y(293), X(3.6), y(291.5), 1.3, PB['goud'])
    o += rh(X(-20), y(320), w(40), w(52), 'none', 2.4)
    # Uitlopende kroonlijst en de bovenste balustrade
    o += pad(f'M{g(X(-20))} {g(y(320))}L{g(X(-24))} {g(y(324))}L{g(X(-24))} {g(y(327))}L{g(X(24))} {g(y(327))}'
             f'L{g(X(24))} {g(y(324))}L{g(X(20))} {g(y(320))}Z', PB['steen'], 2)
    o += rh(X(-19), y(334), w(38), w(7), PB['steen'], 1.8)
    o += ''.join(streep(X(-15 + i * 3.75), y(328.5), X(-15 + i * 3.75), y(332.5), 1.0) for i in range(9))
    # Groene koperen koepel met ribben
    koepel = (f'M{g(X(-15))} {g(y(334))}C{g(X(-15))} {g(y(345))} {g(X(-8))} {g(y(350))} {g(cx)} {g(y(350))}'
              f'C{g(X(8))} {g(y(350))} {g(X(15))} {g(y(345))} {g(X(15))} {g(y(334))}Z')
    o += pad(koepel, PB['koper'], 2.2)
    o += pad(f'M{g(X(-7))} {g(y(335))}Q{g(X(-6))} {g(y(345))} {g(X(-2))} {g(y(349))}M{g(X(7))} {g(y(335))}Q{g(X(6))} {g(y(345))} {g(X(2))} {g(y(349))}', 'none', 1.2, PB['koper_d'])
    # Lantaarntje, stang met windrichtingen en de weerhaan
    o += rh(X(-3), y(355), w(6), w(5), PB['koper'], 1.4)
    o += cirkel(cx, y(357), w(2.2), PB['goud'], 1.1)
    o += streep(cx, y(359), cx, y(377), 1.6)
    o += streep(X(-5), y(365), X(5), y(365), 1.3)
    o += f'<g class="s-vaan">{weerhaan(cx, y(377), s)}</g>'
    return o


def luik_raam(x, ytop, b, h):
    """Raampje met blauw-witte luiken, zoals op de Sassenpoort."""
    lb = b * 0.55
    o = ''
    for lx in (x - lb - 1, x + b + 1):
        o += rh(lx, ytop, lb, h, K['wit'], 0)
        o += pad(f'M{g(lx)} {g(ytop)}L{g(lx + lb)} {g(ytop + h)}L{g(lx)} {g(ytop + h)}Z', K['blauw'], 0)
        o += rh(lx, ytop, lb, h, 'none', 1.3)
    o += rh(x, ytop, b, h, K['glas'], 1.4)
    return o


def boogjesrand(x0, x1, ytop, hoogte, kleur):
    """Fries van natuursteen met een rij kleine boogjes tussen hangende consoles,
    van ytop tot ytop + hoogte."""
    n = max(3, round((x1 - x0) / 7))
    bw = (x1 - x0) / n
    yb = ytop + hoogte
    d = f'M{g(x0)} {g(ytop)}L{g(x1)} {g(ytop)}L{g(x1)} {g(yb)}'
    for i in range(n - 1, -1, -1):
        bx = x0 + i * bw
        d += f'Q{g(bx + bw / 2)} {g(ytop - hoogte * 0.3)} {g(bx)} {g(yb)}'
    return pad(d + 'Z', kleur, 1.1)


def mezekouwen(x0, x1, onder, hoogte, kleur):
    """Uitkragende weergang: een bakstenen rand met eronder een fries van stenen boogjes.
    `onder` is de onderkant (scherm)."""
    return rh(x0, onder - hoogte, x1 - x0, hoogte, kleur, 1.8) + boogjesrand(x0, x1, onder - hoogte * 0.5, hoogte * 0.5, SP['steen'])


def kantelen(x0, x1, ytop, hoogte, kleur, n):
    """Rij kantelen tussen x0 en x1, met de bovenkant op ytop (scherm)."""
    br = (x1 - x0) / (2 * n - 1)
    return ''.join(rh(x0 + i * 2 * br, ytop, br, hoogte, kleur, 1.6) for i in range(n))


def dakkapel(xc, onder, b, s):
    """Leien dakkapelletje met een blauw-wit luikje, onderkant op `onder` (scherm)."""
    def P(a, h):
        return f'{g(xc + a * s)} {g(onder - h * s)}'

    o = pad(f'M{P(-b / 2, 0)}L{P(-b / 2, b * 0.8)}L{P(0, b * 1.45)}L{P(b / 2, b * 0.8)}L{P(b / 2, 0)}Z', SP['leien_l'], 1.4)
    lb, lh = b * 0.5, b * 0.62
    o += rh(xc - lb / 2 * s, onder - (lh + b * 0.12) * s, lb * s, lh * s, K['wit'], 0)
    o += pad(f'M{P(-lb / 2, b * 0.12)}L{P(lb / 2, b * 0.12)}L{P(lb / 2, lh + b * 0.12)}Z', K['blauw'], 0)
    o += rh(xc - lb / 2 * s, onder - (lh + b * 0.12) * s, lb * s, lh * s, 'none', 1)
    return o


def sassenpoort(cx, grond, s=1.0):
    """De Sassenpoort: twee dikke achtkantige voortorens met een stenen fries, een weergang met
    kantelen en spitse leien daken; in het smalle middendeel de poort in een hoge nis met een erker
    erboven, daarachter een steil dak en de klokkentoren met zwart-gouden klok en een hoge spits."""
    def y(v):
        return grond - v * s

    def w(v):
        return v * s

    def X(v):
        return cx + v * s

    o = ''
    # Achtertorens: twee spitsen die achter het dak uitsteken
    for dx in (-31, 31):
        o += pad(f'M{g(X(dx - 11))} {g(y(150))}L{g(X(dx))} {g(y(218))}L{g(X(dx + 11))} {g(y(150))}Z', SP['leien'], 2.2)
        o += streep(X(dx), y(218), X(dx), y(227), 1.4)
    # Steil middendak met een dakkapel
    o += pad(f'M{g(X(-44))} {g(y(146))}L{g(cx)} {g(y(230))}L{g(X(44))} {g(y(146))}Z', SP['leien'], 2.4)
    o += dakkapel(cx, y(166), 11, s)
    # Klokkentoren: leien voet, klok met gouden wijzers, puntgeveltjes met pinakels en een hoge spits
    o += rh(X(-10), y(234), w(20), w(38), SP['leien'], 2.2)
    o += rh(X(-12), y(256), w(24), w(22), SP['leien_l'], 2.2)
    o += cirkel(cx, y(245), w(8.5), PB['klok'], 1.6, PB['goud'])
    o += streep(cx, y(245), cx, y(250.5), 1.3, PB['goud']) + streep(cx, y(245), X(4.5), y(243.5), 1.3, PB['goud'])
    o += pad(f'M{g(X(-12))} {g(y(256))}L{g(cx)} {g(y(266))}L{g(X(12))} {g(y(256))}Z', SP['leien'], 1.6)
    for dx in (-12, 12):
        o += pad(f'M{g(X(dx - 2.2))} {g(y(256))}L{g(X(dx))} {g(y(271))}L{g(X(dx + 2.2))} {g(y(256))}Z', SP['leien'], 1.3)
    o += pad(f'M{g(X(-9))} {g(y(260))}L{g(cx)} {g(y(338))}L{g(X(9))} {g(y(260))}Z', SP['leien'], 2.4)
    o += streep(X(-2.5), y(268), cx, y(330), 1.2, SP['leien_l'])
    o += streep(cx, y(338), cx, y(352), 1.6) + cirkel(cx, y(342), w(2.2), PB['goud'], 1)
    o += f'<g class="s-vaan" style="--v:-3s">{vaan(cx, y(352), s)}</g>'
    # Smal middendeel: de poort in een hoge nis, met daarboven een erker met blauw-witte luiken
    o += rh(X(-30), y(142), w(60), w(142), SP['baksteen'], 2.6)
    o += pad(spitsboog(cx, grond, y(98), w(32)), SP['baksteen_d'], 2)
    o += pad(spitsboog(cx, grond, y(54), w(22)), SP['gat'], 2.4)
    o += rh(X(-13), y(124), w(26), w(21), SP['baksteen'], 2)
    o += boogjesrand(X(-13), X(13), y(103), w(5), SP['steen'])
    o += luik_raam(X(-4), y(120), w(8), w(12))
    o += pad(f'M{g(X(-16))} {g(y(124))}L{g(X(-12))} {g(y(131))}L{g(X(12))} {g(y(131))}L{g(X(16))} {g(y(124))}Z', SP['leien'], 1.8)
    o += mezekouwen(X(-32), X(32), y(142), w(8), SP['baksteen_d'])
    o += kantelen(X(-32), X(32), y(159), w(9), SP['baksteen'], 5)
    # Twee dikke voortorens
    for i, dx in enumerate((-52, 52)):
        tx = X(dx)
        o += rh(tx - w(29), y(150), w(58), w(150), SP['baksteen'], 2.6)
        o += streep(tx - w(14), y(4), tx - w(14), y(146), 1.2, SP['baksteen_d']) + streep(tx + w(14), y(4), tx + w(14), y(146), 1.2, SP['baksteen_d'])
        o += boogjesrand(tx - w(29), tx + w(29), y(68), w(6), SP['steen'])
        for v in (28, 92):
            o += rh(tx - w(1.6), y(v + 11), w(3.2), w(11), SP['gat'], 0)
        o += luik_raam(tx - w(5), y(132), w(10), w(14))
        # Spits, die binnen de kantelen staat
        o += pad(f'M{g(tx - w(22))} {g(y(159))}L{g(tx)} {g(y(244))}L{g(tx + w(22))} {g(y(159))}Z', SP['leien'], 2.6)
        o += streep(tx - w(5.5), y(170), tx, y(232), 1.2, SP['leien_l'])
        o += dakkapel(tx, y(184), 7, s)
        o += mezekouwen(tx - w(32), tx + w(32), y(150), w(9), SP['baksteen_d'])
        o += kantelen(tx - w(32), tx + w(32), y(169), w(10), SP['baksteen'], 5)
        o += streep(tx, y(244), tx, y(257), 1.6) + cirkel(tx, y(248), w(2), PB['goud'], 1)
        o += f'<g class="s-vaan" style="--v:{-1 - i * 2.5}s">{vaan(tx, y(257), s * 0.85)}</g>'
    return o


def fundatie(cx, grond, s=1.0):
    """Museum de Fundatie: het zandkleurige paleis met zes zuilen en een fronton, met daarop
    het Bolwerk, een glinsterende liggende 'eivorm' van zilverblauwe tegeltjes."""
    def y(v):
        return grond - v * s

    def w(v):
        return v * s

    def X(v):
        return cx + v * s

    o = ''
    # Het Bolwerk (achter het gebouw), met wat glans
    o += f'<ellipse cx="{g(cx)}" cy="{g(y(128))}" rx="{g(w(92))}" ry="{g(w(42))}" fill="url(#bolwerk-tegels)" stroke="{INKT}" stroke-width="2.6"/>'
    o += pad(f'M{g(X(-70))} {g(y(140))}Q{g(X(-52))} {g(y(164))} {g(X(-14))} {g(y(168))}', 'none', 3.2, K['wit'], ' stroke-opacity="0.85"')
    o += pad(f'M{g(X(30))} {g(y(165))}Q{g(X(48))} {g(y(162))} {g(X(60))} {g(y(155))}', 'none', 2.2, K['wit'], ' stroke-opacity="0.6"')
    # Hoofdgebouw met voegen, plint en kroonlijst
    o += rh(X(-120), y(106), w(240), w(106), FU['gevel'], 2.6)
    o += ''.join(streep(X(-118), y(v), X(118), y(v), 1.0, FU['voeg']) for v in range(20, 104, 12))
    o += rh(X(-120), y(10), w(240), w(10), FU['voeg'], 2)
    o += rh(X(-124), y(113), w(248), w(7), FU['lijst'], 2.2)
    # Ramen in de vleugels, met roodbruine kozijnen
    for dx in (-108, -84, 70, 94):
        for onder, hoog in ((18, 30), (62, 30)):
            o += rh(X(dx), y(onder + hoog), w(14), w(hoog), FU['kozijn'], 1.8)
            o += rh(X(dx + 2.2), y(onder + hoog - 2.2), w(9.6), w(hoog - 4.4), K['glas'], 0)
            o += streep(X(dx + 7), y(onder + 2), X(dx + 7), y(onder + hoog - 2), 1.3, FU['kozijn'])
            o += streep(X(dx + 2.2), y(onder + hoog * 0.58), X(dx + 11.8), y(onder + hoog * 0.58), 1.3, FU['kozijn'])
            o += rh(X(dx - 2), y(onder + hoog + 4), w(18), w(3.2), FU['lijst'], 1.2)
    # Portiek: teruggelegen gevel met deur, trappen, zes zuilen, hoofdgestel en fronton
    o += rh(X(-58), y(98), w(116), w(88), FU['schaduw'], 2)
    o += rh(X(-10), y(56), w(20), w(46), FU['deur'], 1.8)
    for dx in (-38, 28):
        o += rh(X(dx), y(80), w(10), w(50), FU['raam_d'], 1.4)
    o += rh(X(-64), y(10), w(128), w(5), FU['lijst'], 1.8) + rh(X(-60), y(15), w(120), w(5), FU['lijst'], 1.8)
    for dx in (-50, -30, -10, 10, 30, 50):
        o += rh(X(dx - 4.2), y(94), w(8.4), w(76), FU['zuil'], 1.8)
        o += streep(X(dx - 1.4), y(22), X(dx - 1.4), y(90), 0.9, FU['voeg']) + streep(X(dx + 1.4), y(22), X(dx + 1.4), y(90), 0.9, FU['voeg'])
        o += rh(X(dx - 5.8), y(98), w(11.6), w(4), FU['zuil'], 1.5)
        o += rh(X(dx - 5.8), y(22), w(11.6), w(3.5), FU['zuil'], 1.5)
    o += rh(X(-64), y(113), w(128), w(15), FU['lijst'], 2.2)
    # Het opschrift 'MUSEUM DE FUNDATIE', van een afstandje
    o += ''.join(rh(X(-46 + i * 5.6), y(106.5), w(3.4), w(2.6), FU['voeg'], 0) for i in range(17))
    o += pad(f'M{g(X(-68))} {g(y(113))}L{g(cx)} {g(y(144))}L{g(X(68))} {g(y(113))}Z', FU['lijst'], 2.4)
    o += pad(f'M{g(X(-55))} {g(y(117))}L{g(cx)} {g(y(138))}L{g(X(55))} {g(y(117))}Z', 'none', 1.2, FU['voeg'])
    o += cirkel(cx, y(124), w(4), FU['voeg'], 1.2)
    return o


# ---------------------------------------------------------------------------
# Illustraties
# ---------------------------------------------------------------------------

def straat():
    """Hero: een zonnige Zwolse straat met de Peperbus, de Sassenpoort en Museum de Fundatie,
    en het gele Zwolsite-busje dat de straat in rijdt. 2400 breed; het midden (busje en de drie
    gebouwen, x 814-1586) blijft ook op een telefoon in beeld."""
    B, H, grond = 2400, 380, 322
    deuren = ['#2f6b4f', K['navy'], '#8b3a3a', K['blauw'], '#4d5f3a']
    o = BOLWERK_DEFS
    # x, y, schaal en duur (s) van één keer heen; de wolken in het midden, die ook op een telefoon
    # in beeld zijn, drijven het vlotst
    wolken = [(330, 52, 1.0, 18), (110, 74, 0.9, 22), (690, 96, 0.68, 16), (1100, 66, 0.6, 13), (1780, 42, 1.15, 20), (2190, 60, 0.95, 17)]
    for i, (x, yy, sc, duur) in enumerate(wolken):
        o += wolk(x, yy, sc, duur=duur, vertraging=-i * 5)
    o += '<g class="s-vogels">' + vogel(1040, 64) + vogel(1062, 78, 0.8) + vogel(1020, 82, 0.7) + '</g>'
    o += peperbus(880, grond, 0.8)
    panden = [
        # x, breedte, gevelvoet, top, gevel, kleur, winkel, luiken, bloembakken
        (-20, 140, 192, 124, 'klok', K['mint'], None, None, True),
        (120, 150, 190, 112, 'trap', K['baksteen_d'], {'kleur1': K['blauw'], 'kleur2': K['wit']}, '#2f6b4f', False),
        (270, 130, 186, 186, 'plat', K['zand'], None, None, True),
        (400, 150, 188, 100, 'trap', K['baksteen'], {'brood': True, 'kleur1': K['geel'], 'kleur2': K['wit']}, None, True),
        (550, 138, 190, 124, 'klok', K['creme'], {'paal': True, 'kleur1': K['roze'], 'kleur2': K['wit']}, None, False),
        (688, 132, 186, 186, 'plat', K['blauwgrijs'], None, None, True),
        # Twee lage panden voor de Peperbus, zodat de toren goed uitkomt
        (820, 120, 236, 236, 'plat', K['zand'], None, None, False),
        (940, 132, 230, 230, 'plat', K['roze'], None, None, False),
        (1072, 132, 192, 128, 'klok', K['creme'], None, None, True),
        (1540, 164, 190, 112, 'trap', K['baksteen'], {'kleur1': K['navy'], 'kleur2': K['wit']}, None, True),
        (1704, 140, 192, 128, 'klok', K['blauwgrijs'], None, None, False),
        (1844, 150, 186, 186, 'plat', K['creme'], {'deur': 'links', 'kleur1': K['geel'], 'kleur2': K['wit']}, None, True),
        (1994, 160, 190, 114, 'trap', K['baksteen_d'], None, '#2f6b4f', False),
        (2154, 136, 192, 128, 'hals', K['roze'], None, None, True),
        (2290, 150, 186, 186, 'plat', K['blauwgrijs'], {'kleur1': K['rood'], 'kleur2': K['wit']}, None, False),
    ]
    for i, (x, w, y0, top, soort, kleur, winkel, luik, bak) in enumerate(panden):
        o += pand(x, w, y0, top, soort, kleur, grond, winkel=winkel, luik=luik, bloembak=bak, deurkleur=deuren[i % len(deuren)])
    o += sassenpoort(1270, grond, 0.78)
    o += fundatie(1440, grond, 0.8)
    # Waar de drie gebouwen staan: daar komen geen bomen, lantaarns of borden voor
    vak('monument', 852, 10, 908, grond)
    vak('monument', 1204, 40, 1336, grond)
    vak('monument', 1340, 60, 1540, grond)
    # Stoep en straat
    o += rh(-4, grond, B + 8, 26, K['stoep'], 2.6)
    o += ''.join(streep(i, grond, i - 8, grond + 26, 1.4, K['stoep_d']) for i in range(40, B, 70))
    o += rh(-4, grond + 26, B + 8, 8, K['stoep_d'], 2.4)
    o += rh(-4, grond + 34, B + 8, H - grond - 34 + 4, K['straat'], 0)
    # Haagjes voor de Fundatie
    o += blob([(1372, grond + 4, 12), (1390, grond + 2, 10), (1490, grond + 2, 10), (1508, grond + 4, 12)], K['groen_d'], 2.2)
    # Bomen die zacht wiegen; de stammen staan voor een raam of tussen twee panden, niet voor een deur
    o += boom(298, grond + 14, 0.9, K['groen_d'], vertraging=-1)
    o += boom(717, grond + 14, 0.95, vertraging=-3)
    o += boom(1806, grond + 14, 0.92, K['groen_d'], vertraging=-2)
    o += boom(2154, grond + 14, 0.95, vertraging=-4.5)
    # Lantaarns, fietsen en plantenbakken
    o += lantaarn(111, grond + 14, 110) + lantaarn(829, grond + 14, 112) + lantaarn(1553, grond + 14, 118) + lantaarn(2278, grond + 14, 115)
    o += fiets(150, grond + 16, K['groen_d']) + fiets(570, grond + 16) + fiets(1916, grond + 16, K['rood'])
    o += plantenbak(1637, grond + 12) + plantenbak(1709, grond + 12)
    # Uithangborden die schommelen, naast de ramen
    o += uithangbord(550, grond - 118, 'brood', K['geel'], links=True, vertraging=0)
    o += uithangbord(1704, grond - 118, 'kop', K['geel'], links=True, vertraging=-2.1)
    controleer()
    # Het busje, dat de straat in rijdt
    o += busje(905, H - 8, 0.95, anim=True)
    return svg(B, H, o)


def bus(rijdend=False):
    return svg(372, 180, busje(56, 174, 1.0, rijdend))


# --- Werkwijze: vier strippanelen -------------------------------------------

def paneel_bureau():
    B, H = 400, 280
    o = rh(0, 0, B, H, K['muur'], 0)
    # Raam rechts met uitzicht over de daken op de Peperbus. Linksboven komt het vertelkader,
    # dus daar staat niets belangrijks. Alles in het uitzicht wordt bijgesneden tot het glas.
    rx, ry, rw, rhh = 212, 28, 168, 122
    o += f'<clipPath id="uitzicht"><rect x="{rx}" y="{ry}" width="{rw}" height="{rhh}"/></clipPath>'
    zicht = rh(rx, ry, rw, rhh, K['lucht'], 0)
    zicht += wolk(240, 62, 0.4)
    zicht += groep(peperbus(0, 0, 0.36), 'translate(340 176)')
    # Daken in de verte, met de toren erachter
    for x, w, y0, top, soort, kleur in [(250, 42, 134, 116, 'trap', K['zand']), (292, 32, 140, 118, 'hals', K['roze']),
                                        (356, 34, 134, 118, 'trap', K['creme'])]:
        zicht += pad(gevel(x, w, y0, top, soort, 160), kleur, 1.8)
    o += f'<g clip-path="url(#uitzicht)">{zicht}</g>'
    o += rh(rx, ry, rw, rhh, 'none', 2.6) + streep(rx + rw / 2, ry, rx + rw / 2, ry + rhh, 3, K['kozijn'])
    o += rh(rx - 6, ry + rhh - 2, rw + 12, 8, K['kozijn'], 2.2)
    # Plantje op de vensterbank
    o += pad('M222 148L225 132L245 132L248 148Z', K['baksteen_l'], 2)
    o += blob([(235, 122, 11), (225, 116, 8), (245, 116, 8), (235, 108, 8)], K['groen'], 2)
    # Bureau
    o += rh(-4, 200, B + 8, 14, K['hout'], 2.6)
    o += rh(-4, 214, B + 8, 70, K['hout_d'], 2.6)
    # Laptop met het ontwerp
    o += pad('M24 196L32 96Q33 90 39 90L175 90Q181 90 182 96L190 196Z', '#2b2a33', 2.6)
    o += rh(38, 98, 138, 90, '#fbf7ee', 1.6)
    o += rh(46, 106, 50, 6, K['navy'], 0, 3) + rh(46, 116, 36, 6, K['navy'], 0, 3)
    o += rh(46, 128, 56, 3.5, '#d9d2c3', 0, 2) + rh(46, 135, 48, 3.5, '#d9d2c3', 0, 2)
    o += rh(46, 146, 30, 9, K['blauw'], 0, 4)
    o += rh(114, 104, 54, 50, K['geel'], 1.6, 4)
    o += rh(46, 164, 122, 16, '#f1ebdf', 0, 3)
    o += pad('M4 196L210 196L202 206L12 206Z', K['chroom'], 2.4)
    # Schets met potlood en een mok koffie
    o += pad('M226 196L226 174Q226 170 230 170L286 170Q290 170 290 174L290 196Z', K['wit'], 2) + pad('M234 180h40M234 188h26', 'none', 1.6, '#c9bfae')
    o += pad('M246 192L284 176L287 182L249 198Z', K['geel'], 1.8) + pad('M246 192L240 197L249 198Z', '#f3d2a8', 1.6)
    o += rh(314, 164, 30, 34, K['geel'], 2.4, 4) + pad('M344 172q12 0 12 10t-12 10', 'none', 2.4)
    return svg(B, H, o)


def paneel_zaak():
    B, H = 400, 280
    o = rh(0, 0, B, H, '#f6e4c8', 0)
    # Schappen met brood
    for py in (60, 120):
        o += rh(20, py, 360, 8, K['hout'], 2.2)
        for i in range(7):
            bx = 34 + i * 50
            o += pad(f'M{g(bx)} {g(py)}q{g(18)} {g(-28)} {g(36)} 0z', K['brood'] if i % 2 else K['brood_d'], 1.8)
            o += streep(bx + 12, py - 8, bx + 16, py - 13, 1.3, '#7a4a1e') + streep(bx + 20, py - 9, bx + 24, py - 14, 1.3, '#7a4a1e')
    # Krijtbord
    o += rh(324, 136, 60, 54, '#2f3b36', 2.4, 3) + pad('M334 152h28M334 162h36M334 172h20', 'none', 2, '#e8efe9')
    # Toonbank
    o += rh(-4, 190, B + 8, 12, K['hout'], 2.6)
    o += rh(-4, 202, B + 8, 82, '#f3d9b3', 2.6)
    o += ''.join(streep(x, 202, x, 284, 1.6, '#e2c08f') for x in range(40, B, 60))
    # Tablet op een standaard met het ontwerp
    o += pad('M144 190L157 176L175 176L188 190Z', K['band'], 2)
    o += rh(110, 104, 112, 76, '#2b2a33', 2.6, 8)
    o += rh(117, 111, 98, 62, '#fbf7ee', 1.4, 3)
    o += rh(123, 117, 38, 5, K['navy'], 0, 2) + rh(123, 125, 26, 5, K['navy'], 0, 2)
    o += rh(123, 135, 42, 3, '#d9d2c3', 0, 2) + rh(123, 142, 34, 3, '#d9d2c3', 0, 2)
    o += rh(123, 150, 24, 8, K['blauw'], 0, 4)
    o += rh(170, 117, 38, 34, K['geel'], 1.4, 3)
    o += rh(123, 162, 86, 6, '#f1ebdf', 0, 3)
    # Twee koppen koffie
    o += rh(240, 162, 24, 28, K['wit'], 2.2, 4) + pad('M264 170q10 0 10 8t-10 8', 'none', 2.2)
    o += rh(48, 162, 24, 28, K['blauw'], 2.2, 4) + pad('M48 170q-10 0 -10 8t10 8', 'none', 2.2)
    o += ''.join(pad(f'M{g(x)} 156q-4 -5 0 -10t0 -10', 'none', 1.6, '#9a8f7a') for x in (60, 252))
    # Belletje
    o += pad('M286 190q0 -18 14 -18t14 18z', K['geel'], 2) + cirkel(300, 168, 2.5, K['geel'], 1.4)
    return svg(B, H, o)


def paneel_live():
    B, H = 400, 280
    o = rh(0, 0, B, H, '#d9ecf7', 0)
    # Stripstralen vanuit het midden
    cx, cy = 200, 140
    for i in range(16):
        a0 = i * math.pi * 2 / 16
        a1 = a0 + math.pi / 16
        o += pad(f'M{cx} {cy}L{g(cx + math.cos(a0) * 400)} {g(cy + math.sin(a0) * 400)}L{g(cx + math.cos(a1) * 400)} {g(cy + math.sin(a1) * 400)}Z', '#fff3d4', 0)
    # Laptop in het midden
    o += pad('M108 214L116 82Q117 76 123 76L277 76Q283 76 284 82L292 214Z', '#2b2a33', 2.8)
    o += rh(122, 84, 156, 120, '#fbf7ee', 1.6)
    o += rh(130, 92, 140, 12, K['navy'], 0, 2)
    o += rh(130, 112, 70, 7, K['navy'], 0, 3) + rh(130, 123, 52, 7, K['navy'], 0, 3)
    o += rh(130, 138, 60, 4, '#d9d2c3', 0, 2) + rh(130, 146, 50, 4, '#d9d2c3', 0, 2)
    o += rh(206, 112, 62, 54, K['geel'], 1.6, 4)
    o += rh(130, 158, 34, 10, K['blauw'], 0, 5)
    o += rh(130, 176, 140, 20, '#f1ebdf', 0, 3)
    o += pad('M88 214L312 214L302 226L98 226Z', K['chroom'], 2.6)
    # Groen 'live'-label
    o += rh(226, 58, 86, 30, '#22a05a', 2.4, 15) + cirkel(243, 73, 5, K['wit'], 0)
    o += pad('M256 65v16h9M270 65v16M276 65l6 16l6 -16M294 65v16h9M294 65h9M294 73h7', 'none', 2.6, K['wit'])
    # Sterretjes
    for x, y, r in [(66, 122, 11), (338, 120, 10), (62, 196, 9), (330, 214, 13), (348, 46, 8)]:
        o += pad(f'M{g(x)} {g(y - r)}L{g(x + r * 0.3)} {g(y - r * 0.3)}L{g(x + r)} {g(y)}L{g(x + r * 0.3)} {g(y + r * 0.3)}L{g(x)} {g(y + r)}L{g(x - r * 0.3)} {g(y + r * 0.3)}L{g(x - r)} {g(y)}L{g(x - r * 0.3)} {g(y - r * 0.3)}Z', K['geel'], 2)
    return svg(B, H, o)


def paneel_app():
    B, H = 400, 280
    o = rh(0, 0, B, H, '#e4f2ea', 0)
    # Tafelblad
    o += rh(-4, 200, B + 8, 84, K['hout'], 2.6)
    o += ''.join(streep(0, y, B, y, 1.4, K['hout_d']) for y in (226, 252))
    # Telefoon, iets schuin
    tel = ''
    tel += rh(0, 0, 120, 220, '#2b2a33', 2.8, 18)
    tel += rh(7, 9, 106, 202, '#fbf7ee', 1.4, 12)
    tel += rh(44, 14, 32, 7, '#2b2a33', 0, 4)
    tel += rh(7, 28, 106, 22, K['navy'], 0)
    tel += cirkel(22, 39, 7, K['geel'], 1.2)
    tel += rh(34, 35, 40, 5, '#ffffff', 0, 2)
    tel += pad('M14 62h62q6 0 6 6v18q0 6 -6 6h-58q-4 0 -4 -4z', '#ece6da', 1.4)
    tel += rh(20, 70, 48, 4, '#b8ae9b', 0, 2) + rh(20, 79, 34, 4, '#b8ae9b', 0, 2)
    tel += pad('M106 102h-58q-6 0 -6 6v14q0 6 6 6h54q4 0 4 -4z', K['navy'], 1.4)
    tel += rh(50, 110, 34, 4, '#ffffff', 0, 2) + pad('M90 112l3 3l6 -6', 'none', 1.8, K['geel'])
    tel += pad('M14 140h70q6 0 6 6v12q0 6 -6 6h-66q-4 0 -4 -4z', '#ece6da', 1.4)
    tel += rh(20, 148, 52, 4, '#b8ae9b', 0, 2)
    o += groep(tel, 'translate(140 24) rotate(-6 60 110)')
    # Croissantje en koffie op tafel
    o += f'<ellipse cx="72" cy="216" rx="40" ry="8" fill="{K["wit"]}" stroke="{INKT}" stroke-width="2.2"/>'
    # Croissant: een boog van vijf bolle delen met punten aan de uiteinden
    o += pad('M38 212Q36 204 46 202Q48 191 59 191Q64 183 72 183Q80 183 85 191Q96 191 98 202Q108 204 106 212'
             'Q96 207 86 208Q80 202 72 202Q64 202 58 208Q48 207 38 212Z', K['brood'], 2.2)
    o += pad('M47 203Q52 205 56 208M59 192Q63 199 64 204M85 192Q81 199 80 204M97 203Q92 205 88 208',
             'none', 1.6, K['brood_d'])
    o += rh(300, 182, 30, 34, K['wit'], 2.4, 4) + pad('M330 190q12 0 12 9t-12 9', 'none', 2.4)
    o += ''.join(pad(f'M{g(x)} 174q-4 -5 0 -10t0 -10', 'none', 1.6, '#9a8f7a') for x in (309, 321))
    # Trilstreepjes van een binnenkomend bericht
    o += pad('M120 104l-14 -6M118 126l-16 0M124 82l-12 -12', 'none', 2.4)
    o += pad('M284 104l14 -6M288 126l16 0M282 82l12 -12', 'none', 2.4)
    return svg(B, H, o)


UIT.mkdir(parents=True, exist_ok=True)
bestanden = {
    'straat.svg': straat(),
    'busje.svg': bus(False),
    'busje-rijdend.svg': bus(True),
    'werkwijze-1.svg': paneel_bureau(),
    'werkwijze-2.svg': paneel_zaak(),
    'werkwijze-3.svg': paneel_live(),
    'werkwijze-4.svg': paneel_app(),
}
for naam, inhoud in bestanden.items():
    (UIT / naam).write_text(inhoud)
    print(f'{naam}: {len(inhoud) // 1024} kB')
