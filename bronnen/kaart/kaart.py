"""Zet OpenStreetMap-data van Zwolle om in een gestileerde SVG-kaart.
Gebruik: python3 -I kaart.py <osm.json> <uit.svg>
Kaartdata © OpenStreetMap-bijdragers (ODbL)."""
import json, math, sys

bron, uit = sys.argv[1], sys.argv[2]
LON0, LON1 = 6.030, 6.175
LAT0, LAT1 = 52.468, 52.556
COS = math.cos(math.radians((LAT0 + LAT1) / 2))
B = 1000.0
H = B * (LAT1 - LAT0) / ((LON1 - LON0) * COS)

def p(lat, lon):
    return ((lon - LON0) * COS / ((LON1 - LON0) * COS) * B, (LAT1 - lat) / (LAT1 - LAT0) * H)

def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-9
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i]
        d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / n
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]

def rdp_ring(pts, eps):
    """RDP voor gesloten ringen: splits bij het verste punt, anders valt de ring samen."""
    if len(pts) < 4:
        return pts
    x0, y0 = pts[0]
    k = max(range(len(pts)), key=lambda i: (pts[i][0] - x0) ** 2 + (pts[i][1] - y0) ** 2)
    if k in (0, len(pts) - 1):
        return pts
    return rdp(pts[: k + 1], eps)[:-1] + rdp(pts[k:], eps)

def oppervlak(pts):
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))

def binnen(pts, marge=40):
    return any(-marge <= x <= B + marge and -marge <= y <= H + marge for x, y in pts)

def pad(pts, sluit=False, dec=1):
    if dec == 0:
        s = 'M' + ' '.join(f'{round(x)},{round(y)}' for x, y in pts)
    else:
        s = 'M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return s + ('Z' if sluit else '')

def ringen(wegen):
    """Plak losse stukken van een multipolygoon aan elkaar tot gesloten ringen."""
    stukken = [list(w) for w in wegen if len(w) > 1]
    klaar = []
    while stukken:
        ring = stukken.pop(0)
        veranderd = True
        while ring[0] != ring[-1] and veranderd:
            veranderd = False
            for i, s in enumerate(stukken):
                if s[0] == ring[-1]:
                    ring += s[1:]
                elif s[-1] == ring[-1]:
                    ring += s[::-1][1:]
                elif s[-1] == ring[0]:
                    ring = s[:-1] + ring
                elif s[0] == ring[0]:
                    ring = s[::-1][:-1] + ring
                else:
                    continue
                stukken.pop(i)
                veranderd = True
                break
        klaar.append(ring)
    return klaar

data = json.load(open(bron))
lagen = {k: [] for k in ('water', 'gracht', 'straat', 'weg', 'hoofdweg', 'spoor')}
STRAAT = {'residential', 'unclassified', 'living_street', 'pedestrian'}
WEG = {'tertiary', 'tertiary_link', 'secondary', 'secondary_link'}
HOOFD = {'primary', 'primary_link', 'trunk', 'trunk_link', 'motorway', 'motorway_link'}

for e in data['elements']:
    t = e.get('tags', {})
    if e['type'] == 'way':
        pts = [p(g['lat'], g['lon']) for g in e.get('geometry', [])]
        if not pts or not binnen(pts):
            continue
        hw = t.get('highway')
        if t.get('natural') == 'water':
            pts = rdp_ring(pts, 1.2)
            if len(pts) > 3 and oppervlak(pts) > 30:
                lagen['water'].append(pad(pts, True, dec=0))
        elif t.get('waterway') == 'canal':
            lagen['gracht'].append(pad(rdp(pts, 0.8)))
        elif t.get('railway') == 'rail':
            lagen['spoor'].append(pad(rdp(pts, 0.8)))
        elif hw in HOOFD:
            lagen['hoofdweg'].append(pad(rdp(pts, 0.6)))
        elif hw in WEG:
            lagen['weg'].append(pad(rdp(pts, 0.7)))
        elif hw in STRAAT:
            pts = rdp(pts, 1.4)
            lagen['straat'].append(pad(pts, dec=0))
    elif e['type'] == 'relation' and t.get('natural') == 'water':
        buiten = [[p(g['lat'], g['lon']) for g in m.get('geometry', [])] for m in e.get('members', []) if m.get('type') == 'way' and m.get('role') in ('outer', 'inner', '')]
        for ring in ringen(buiten):
            if len(ring) > 2 and binnen(ring):
                ring = rdp_ring(ring, 1.2)
                if len(ring) > 3 and oppervlak(ring) > 30:
                    lagen['water'].append(pad(ring, True, dec=0))

stijl = {
    'water': 'fill="#2a5f9e" fill-opacity="0.55" fill-rule="evenodd" stroke="none"',
    'gracht': 'fill="none" stroke="#2a5f9e" stroke-opacity="0.8" stroke-width="2.2"',
    'straat': 'fill="none" stroke="#ffffff" stroke-opacity="0.09" stroke-width="0.9"',
    'weg': 'fill="none" stroke="#ffffff" stroke-opacity="0.2" stroke-width="1.6"',
    'hoofdweg': 'fill="none" stroke="#ffffff" stroke-opacity="0.34" stroke-width="2.4"',
    'spoor': 'fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="4 3"',
}
volgorde = ['water', 'gracht', 'straat', 'weg', 'spoor', 'hoofdweg']
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B:.0f} {H:.0f}" stroke-linecap="round" stroke-linejoin="round">',
       '<!-- Kaartdata © OpenStreetMap-bijdragers, beschikbaar onder de ODbL -->']
for laag in volgorde:
    if lagen[laag]:
        svg.append(f'<path {stijl[laag]} d="{"".join(lagen[laag])}"/>')
svg.append('</svg>')
open(uit, 'w').write('\n'.join(svg))
print('hoogte', round(H), {k: len(v) for k, v in lagen.items()})

def pct(lat, lon):
    x, y = p(lat, lon)
    return round(x / B * 100, 2), round(y / H * 100, 2)
for naam, lat, lon in [('Binnenstad', 52.5122689, 6.0927831), ('Assendorp', 52.5041105, 6.1037988), ('Stadshagen', 52.5329281, 6.0584001), ('Holtenbroek', 52.5263828, 6.0828738), ('Aa-landen', 52.5326208, 6.1012172), ('Berkum', 52.5238255, 6.1376761), ('Westenholte', 52.5226207, 6.0493019), ('Diezerpoort', 52.5193352, 6.1033548), ('Wipstrik', 52.510646, 6.116241), ('Schelle', 52.493, 6.10039), ('Ittersum', 52.4852961, 6.1143961), ('Zwolle-Zuid', 52.4895, 6.1085)]:
    print(naam, pct(lat, lon))
