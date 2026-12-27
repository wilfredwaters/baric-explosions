"""Build data.js from the tables in data/.

  python3 tools/build.py

Reads places.csv, events.csv, incidents.csv, flows.csv, overture_plant.csv and plant_boundary.geojson; checks that every
reference resolves, every date parses and every source has a link; writes data.js.
Exits with a message on the first problem, so a bad row never reaches the page.
"""
import csv, json, math, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

KINDS = {'history', 'blast', 'attack', 'flow', 'warning', 'response', 'claim', 'fire'}
PLACE_KINDS = {'plant', 'maker', 'hub', 'via', 'war', 'heard', 'hospital', 'shelter', 'base', 'site', 'industry', 'foreign'}
TIERS = {'record', 'reported', 'unverified'}
WARS = {'industry', 'iraniraq', 'syria', 'yemen', 'myanmar', 'ukraine', 'gaza', 'sudan', 'heard', 'injured', 'evacuated', 'nato'}
COORD_DP = 6                 # footprint coordinates: about 10 cm



def narration():
    """The voice-over: each step's script line and its clip's length, per language (tools/narrate.py makes the clips)."""
    f, df = ROOT / 'data' / 'narration.csv', ROOT / 'data' / 'narration_dur.csv'
    if not f.exists():
        return {}
    dur = {}
    if df.exists():
        for r in csv.DictReader(df.open(newline='', encoding='utf-8')):
            dur[(r['id'], r['lang'])] = float(r['s'])
    out = {}
    for r in csv.DictReader(f.open(newline='', encoding='utf-8')):
        out[r['id']] = {lang: [r[lang], dur.get((r['id'], lang), 0)] for lang in ('en', 'sr') if (ROOT / 'audio' / lang / (r['id'] + '.mp3')).exists()}
    return out

def fail(msg):
    sys.exit('build.py: ' + msg)


def rows(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sources(text, where):
    # "label|url ;; label|url" -> [[label, url], ...]
    out = []
    for part in text.split(';;'):
        bits = part.strip().rsplit('|', 1)
        if len(bits) != 2 or not bits[1].startswith('http'):
            fail(f'{where}: a source without a link: {part!r}')
        out.append([bits[0].strip(), bits[1].strip()])
    return out


def serbian(r, fields, where, lists=None):
    """The row's Serbian (Latin) text, from its *_sr columns: {} when it has none.
    lists: name -> the English list it must match item for item (media captions, source names, split on ' ;; ')."""
    out = {k: r[k + '_sr'].strip() for k in fields if r.get(k + '_sr', '').strip()}
    for k, en in (lists or {}).items():
        v = r.get(k + '_sr', '').strip()
        if v:
            parts = [x.strip() for x in v.split(';;')]
            if len(parts) != len(en):
                fail(f'{where}: {k}_sr has {len(parts)} items, {k} has {len(en)}')
            out[k] = parts
    return out


def places():
    out = {}
    for r in rows('places.csv'):
        if r['kind'] not in PLACE_KINDS:
            fail(f"place {r['key']}: unknown kind {r['kind']}")
        lat, lon = float(r['lat']), float(r['lon'])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            fail(f"place {r['key']}: coordinates out of range")
        out[r['key']] = {'name': r['name'], 'lat': lat, 'lon': lon, 'kind': r['kind'], 'note': r['note'],
                         'sr': serbian(r, ('name', 'note', 'short', 'country'), 'place ' + r['key'])}
        if r.get('short', '').strip():
            out[r['key']]['short'] = r['short'].strip()   # a short label, for the steps that fit many plants on screen
        if r.get('country', '').strip():
            out[r['key']]['country'] = r['country'].strip()
    return out


def media(text, where):
    """Videos and pictures under a step's text: 'video|YouTube id|label', 'clip|local mp4|label|source' or 'image|url|caption|link' or 'read|url|label' (a framed article) or 'sat|local png|label' (a satellite picture on the map), joined by ' ;; '."""
    out = []
    for item in filter(None, (x.strip() for x in text.split(';;'))):
        f = [x.strip() for x in item.split('|')]
        at = None                # '|@lat,lon,height_m' at the end: a rough spot it was filmed from (a pin, for the story)
        if f[-1].startswith('@'):
            try:
                at = [float(v) for v in f.pop()[1:].split(',')]
            except ValueError:
                fail(f'{where}: bad @ spot in {item!r}')
            if len(at) != 3 or not (44 < at[0] < 45.5 and 19 < at[1] < 21.5 and 0 <= at[2] < 500):
                fail(f'{where}: @ spot must be lat,lon,height near the plant: {item!r}')
        v = re.fullmatch(r'([\w-]{11})(?:\+(\d+))?(?:!(tall|crop))?', f[1]) if f[0] == 'video' else None   # 'id+75': start 75 s in; '!tall': a vertical Short; '!crop': a vertical video pillarboxed in a 16:9 frame
        if v and len(f) == 3:
            out.append({'video': v.group(1), 'label': f[2]})
            if v.group(2):
                out[-1]['start'] = int(v.group(2))
            if v.group(3):
                out[-1]['shape'] = v.group(3)
        elif f[0] == 'clip' and len(f) == 4 and (ROOT / f[1]).is_file() and f[3].startswith('https://'):
            out.append({'clip': f[1], 'label': f[2], 'link': f[3]})
        elif f[0] == 'sat' and len(f) == 3 and re.fullmatch(r'wayback:\d+', f[1]):
            out.append({'sat': f[1], 'label': f[2]})    # an Esri World Imagery Wayback release, its tiles laid over the plant
        elif f[0] == 'sat' and len(f) == 3 and (ROOT / f[1]).is_file():
            out.append({'sat': f[1], 'label': f[2]})    # a satellite picture laid on the map over the plant (index.html SAT_RECT)
        elif f[0] == 'read' and len(f) == 3 and f[1].startswith('https://'):
            out.append({'read': f[1], 'label': f[2]})   # text reporting, framed; only sites that allow framing
        elif f[0] == 'image' and len(f) == 4 and (f[1].startswith('https://') or (ROOT / f[1]).is_file()) and f[3].startswith('https://'):   # a picture, on the web or in media/ (a newspaper scan)
            out.append({'image': f[1], 'label': f[2], 'link': f[3]})
        else:
            fail(f'{where}: bad media item {item!r}')
        if at:
            out[-1]['at'] = at
    return out


def events(pl):
    out, last = [], ''
    for r in rows('events.csv'):
        where = 'event ' + r['id']
        date.fromisoformat(r['date'])
        if r['date'] < last:
            fail(f'{where}: out of date order')
        last = r['date']
        if r['kind'] not in KINDS:
            fail(f"{where}: unknown kind {r['kind']}")
        if r['place'] not in pl:
            fail(f"{where}: unknown place {r['place']}")
        e = {k: r[k] for k in ('id', 'date', 'shown', 'kind', 'place', 'title', 'text')}
        for k in ('dead', 'injured'):
            e[k] = int(r[k]) if r[k] else None
        e['sources'] = sources(r['sources'], where)
        e['media'] = media(r.get('media', ''), where)
        e['sr'] = serbian(r, ('shown', 'title', 'text'), where, {'media': e['media'], 'sources': e['sources']})
        # Other places the step frames and names, besides its own.
        e['also'] = (r.get('also') or '').split()
        bad = [k for k in e['also'] if k not in pl]
        if bad:
            fail(f'{where}: unknown also places {bad}')
        out.append(e)
    ids = [e['id'] for e in out]
    if len(set(ids)) != len(ids):
        fail('event ids repeat')
    parts(out)
    return out


def parts(ev):
    """Steps that cycle through several incidents (parts.csv): each part its own date, text and sources, first to last."""
    if not (DATA / 'parts.csv').exists():
        return
    by = {e['id']: e for e in ev}
    for n, r in enumerate(rows('parts.csv'), 2):
        where = f'parts.csv line {n}'
        e = by.get(r['step'])
        if not e:
            fail(f"{where}: unknown step {r['step']}")
        date.fromisoformat(r['date'])
        p = {k: r[k] for k in ('date', 'shown', 'title', 'text')}
        p['injured'] = int(r['injured']) if r['injured'] else None
        p['sources'] = sources(r['sources'], where)
        p['sr'] = serbian(r, ('shown', 'title', 'text'), where, {'sources': p['sources']})
        e.setdefault('parts', [])
        if e['parts'] and r['date'] < e['parts'][-1]['date']:
            fail(f'{where}: out of date order')
        e['parts'].append(p)


def incidents(pl):
    """Explosions and fires at other arms plants in Serbia and nearby (incidents.csv): a date to the day, month or year."""
    out = []
    for n, r in enumerate(rows('incidents.csv'), 2):
        where = f'incidents.csv line {n}'
        if not re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', r['date']):
            fail(f"{where}: bad date {r['date']}")
        if r['place'] not in pl:
            fail(f"{where}: unknown place {r['place']}")
        if r['what'] not in ('explosion', 'fire'):
            fail(f"{where}: what must be explosion or fire")
        if r.get('cause', '') not in ('', 'accident', 'sabotage', 'attack'):
            fail(f"{where}: cause must be accident, sabotage, attack or empty (not given)")
        i = {'date': r['date'], 'place': r['place'], 'what': r['what'], 'cause': r.get('cause', ''), 'text': r['text'],
             'dead': int(r['dead']) if r['dead'] else None, 'injured': int(r['injured']) if r['injured'] else None,
             'sources': sources(r['sources'], where)}
        i['sr'] = serbian(r, ('text',), where, {'sources': i['sources']})
        out.append(i)
    return sorted(out, key=lambda i: i['date'])


def hours():
    """When in the day blasts and fires happened, where a report says (hours.csv): Barič, and other plants since 2018."""
    out = []
    for n, r in enumerate(rows('hours.csv'), 2):
        where = f'hours.csv line {n}'
        if r['group'] not in ('baric', 'region'):
            fail(f"{where}: group must be baric or region")
        if not re.fullmatch(r'\d\d:\d\d(-\d\d:\d\d)?', r['time']):
            fail(f"{where}: bad time {r['time']}")
        if r['cause'] not in ('', 'accident', 'sabotage', 'attack'):
            fail(f"{where}: bad cause")
        date.fromisoformat(r['date'])
        h = {k: r[k] for k in ('group', 'date', 'label', 'time', 'cause', 'site', 'note')}
        h['approx'] = r['approx'] == 'y'
        h['dead'] = int(r['dead']) if r['dead'] else None
        h['sources'] = sources(r['source'], where)
        h['sr'] = serbian(r, ('label', 'note'), where, {'source': h['sources']})
        out.append(h)
    return out


def flows(pl, ev):
    ids, out = {e['id'] for e in ev}, []
    for n, r in enumerate(rows('flows.csv'), 2):
        where = f'flows.csv line {n}'
        if r['event'] not in ids:
            fail(f"{where}: unknown event {r['event']}")
        legs = r['legs'].split('>')
        bad = [k for k in legs if k not in pl]
        if bad or len(legs) < 2:
            fail(f'{where}: bad legs {r["legs"]}')
        if r['tier'] not in TIERS or r['war'] not in WARS:
            fail(f'{where}: unknown tier or war')
        out.append({'event': r['event'], 'legs': legs, 'tier': r['tier'], 'war': r['war'], 'label': r['label'], 'tag': r.get('tag', ''), 'craft': r.get('craft', ''),
                    'sr': serbian(r, ('label', 'tag'), where)})
    return out


def boundary():
    # The plant's outline from OpenStreetMap: one ring per block.
    f = DATA / 'plant_boundary.geojson'
    if not f.exists():
        return []
    return [{'block': ft['properties']['block'], 'r': ft['geometry']['coordinates'][0]} for ft in json.loads(f.read_text(encoding='utf-8'))['features']]


def inside(x, y, ring):
    # Ray casting: is the point inside the ring?
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def footprints(plant):
    # Overture footprints inside the plant's outline only (the village around it
    # is left out): outer rings, rounded; height where Overture has one.
    f = DATA / 'overture_plant.csv'
    if not f.exists():
        return []
    out = []
    for r in rows('overture_plant.csv'):
        g = json.loads(r['g'])
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            ring = [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in p[0]]
            cx, cy = sum(q[0] for q in ring[:-1]) / (len(ring) - 1), sum(q[1] for q in ring[:-1]) / (len(ring) - 1)
            if plant and not any(inside(cx, cy, b['r']) for b in plant):
                continue
            out.append({'r': ring, 'h': float(r['height']) if r['height'] else None})
    return out


# The 1969 rulebook (Sl. list SFRJ 55/1969, amended 2021), table 1b: from a building holding explosive to inhabited
# buildings, 1,200 m at its largest quantity (50 t; T3 held about 100 t), halved behind an earth embankment.
# Dryer T3 in block A: no embankment reported, 1,200 m from its inferred position. The buildings with their own
# earth walls (data/berms.csv, marked by eye on satellite pictures; BIRN's Radmilo: berms round single buildings,
# none round the plant): 600 m from each one's footprint. Art. 30: no building within 100 m of the outer fence.
RULE_M = {'planta': 1200, 'plantb': 600}   # 'plantb': the bermed buildings' distance (key kept for the page)
BERM_GRID_M = 8   # the 600 m zone's outline: traced on a grid this fine


def berms():
    # The bermed buildings' footprints: Overture's, by id; a box where Overture has none.
    f = DATA / 'berms.csv'
    if not f.exists():
        return []
    want = {r['id']: r for r in rows('berms.csv')}
    out = []
    for r in rows('overture_plant.csv'):
        if r['id'] in want:
            g = json.loads(r['g'])
            ring = (g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0]
            out.append({'id': r['id'], 'n': int(want[r['id']]['n']), 'block': want[r['id']]['block'], 'r': [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in ring]})
    for i, r in want.items():
        if i.startswith('manual'):
            lon, lat = float(r['lon']), float(r['lat'])
            dx, dy = 7 / (111320 * math.cos(math.radians(lat))), 5 / 110574
            out.append({'id': i, 'n': int(r['n']), 'block': r['block'], 'r': [[round(lon - dx, COORD_DP), round(lat - dy, COORD_DP)], [round(lon + dx, COORD_DP), round(lat - dy, COORD_DP)],
                        [round(lon + dx, COORD_DP), round(lat + dy, COORD_DP)], [round(lon - dx, COORD_DP), round(lat + dy, COORD_DP)], [round(lon - dx, COORD_DP), round(lat - dy, COORD_DP)]]})
    missing = set(want) - {b['id'] for b in out}
    if missing:
        fail(f'berms.csv: not in overture_plant.csv: {sorted(missing)}')
    return out


def stores():
    """Known stores of 50 t or more without earth walls (data/stores.geojson): dryer T3 and the container yard.
    The 1,200 m rule is measured from their edges (art. 13: between the nearest outer walls)."""
    f = DATA / 'stores.geojson'
    if not f.exists():
        fail('data/stores.geojson missing')
    return [{'id': ft['properties']['name'], 'r': [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in ft['geometry']['coordinates'][0]]}
            for ft in json.loads(f.read_text(encoding='utf-8'))['features']]


def berm_d(p, bm, kx, ky):
    # Meters from point p (x, y in m) to the nearest bermed footprint (0 inside one).
    best = 1e18
    for b in bm:
        q = [(x * kx, y * ky) for x, y in b['r']]
        if inside(p[0], p[1], q):
            return 0
        for a, c in zip(q, q[1:]):
            dx, dy = c[0] - a[0], c[1] - a[1]
            t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best
STRIP_M = 100


STRIP_GRID_M = 4   # the strip's outline: traced on a grid this fine, then simplified


def strip_ring(plant):
    return outline([b['r'] for b in plant], STRIP_M, STRIP_GRID_M)[0] if plant else []


def store_rings(st):
    """The 1,200 m zone round the unwalled stores' edges: its outline."""
    return outline([b['r'] for b in st], RULE_M['planta'], BERM_GRID_M * 2)


def berm_rings(bm):
    """The 600 m zone round the bermed buildings: its outline, one ring per separate piece."""
    return outline([b['r'] for b in bm], RULE_M['plantb'], BERM_GRID_M) if bm else []


def outline(rings_ll, dist, grid):
    """The 100 m no-build strip's outer edge as one ring: every point within STRIP_M of either block's fence or
    inside a block, traced with marching squares on a STRIP_GRID_M grid and simplified (Wil: one polygon, no loops,
    the two blocks inside). The counts (village) use the same distance rule."""
    lat0 = rings_ll[0][0][1]
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110574
    segs = []
    for r in rings_ll:
        q = [(x * kx, y * ky) for x, y in r]
        segs += list(zip(q, q[1:]))
    rings = [[(x * kx, y * ky) for x, y in r] for r in rings_ll]
    xs = [p[0] for s in segs for p in s]; ys = [p[1] for s in segs for p in s]
    pad = dist + 3 * grid
    x0, y0 = min(xs) - pad, min(ys) - pad
    nx, ny = int((max(xs) + pad - x0) / grid) + 1, int((max(ys) + pad - y0) / grid) + 1

    def seg_d(px, py, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)

    near = [[False] * nx for _ in range(ny)]
    for j in range(ny):
        py = y0 + j * grid
        sj = [s for s in segs if min(s[0][1], s[1][1]) - dist <= py <= max(s[0][1], s[1][1]) + dist]
        for i in range(nx):
            px = x0 + i * grid
            near[j][i] = any(seg_d(px, py, a, b) <= dist for a, b in sj) or any(inside(px, py, r) for r in rings)
    # Marching squares: the boundary's pieces, cell edge midpoints, joined into loops; the longest is the edge.
    nxt = {}
    def mid(i, j, e):   # e: 0 bottom, 1 right, 2 top, 3 left of cell (i, j)
        return {0: (i + .5, j), 1: (i + 1, j + .5), 2: (i + .5, j + 1), 3: (i, j + .5)}[e]
    TABLE = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 2), (1, 0)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)],
             10: [(0, 3), (2, 1)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    for j in range(ny - 1):
        for i in range(nx - 1):
            c = near[j][i] * 1 + near[j][i + 1] * 2 + near[j + 1][i + 1] * 4 + near[j + 1][i] * 8
            for a, b in TABLE.get(c, []):
                nxt[mid(i, j, a)] = mid(i, j, b)
    loops = []
    while nxt:
        st, _ = next(iter(nxt.items()))
        loop, p = [st], nxt.pop(st)
        while p != st and p in nxt:
            loop.append(p); p = nxt.pop(p)
        loops.append(loop)
    loops = sorted([l for l in loops if len(l) * grid > 4 * dist], key=len, reverse=True)   # drop holes' specks

    def dp(pts, tol):   # Douglas-Peucker
        if len(pts) < 3:
            return pts
        a, b = pts[0], pts[-1]
        k, dm = 0, -1
        for n in range(1, len(pts) - 1):
            d = seg_d(pts[n][0], pts[n][1], a, b)
            if d > dm:
                k, dm = n, d
        return dp(pts[:k + 1], tol)[:-1] + dp(pts[k:], tol) if dm > tol else [a, b]
    out = []
    for ring in loops:
        pts = [(x0 + i * grid, y0 + j * grid) for i, j in ring]
        pts = dp(pts + [pts[0]], grid * 0.4)
        out.append([[round(x / kx, 6), round(y / ky, 6)] for x, y in pts])
    return out


def village(plant, pl, bm, st):
    """Overture footprints outside the plant within reach of the rules, each with its zone:
    's' inside the 100 m no-build strip, 'a' within 1,200 m of T3 or the container yard, 'b' within 600 m of a bermed store only, '' outside both.
    A building on a line counts as inside it (any corner within the distance)."""
    f = DATA / 'overture_plant.csv'
    if not f.exists() or not plant:
        return [], {}
    lat0 = pl['planta']['lat']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110574

    def xy(q):
        return (q[0] * kx, q[1] * ky)

    def seg_d(p, a, b):
        (px, py), (ax, ay), (bx, by) = p, a, b
        dx, dy = bx - ax, by - ay
        t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)

    fences = [[xy(q) for q in b['r']] for b in plant]
    out, n = [], {'s': 0, 'a': 0, 'b': 0, 'all': 0}
    for r in rows('overture_plant.csv'):
        g = json.loads(r['g'])
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            ring = [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in poly[0]]
            cx, cy = sum(q[0] for q in ring[:-1]) / (len(ring) - 1), sum(q[1] for q in ring[:-1]) / (len(ring) - 1)
            if any(inside(cx, cy, b['r']) for b in plant):
                continue
            pts = [xy(q) for q in ring]
            near = {'planta': berm_d(pts[0], st, kx, ky)}
            if near['planta'] > 1400 + 800:
                continue
            near['planta'] = min(berm_d(p, st, kx, ky) for p in pts)
            near['plantb'] = min(berm_d(p, bm, kx, ky) for p in pts)
            if min(near.values()) > 1400:
                continue
            fence = min(seg_d(p, f[i], f[i + 1]) for p in pts for f in fences for i in range(len(f) - 1))
            z = 's' if fence <= STRIP_M else 'a' if near['planta'] <= RULE_M['planta'] else 'b' if near['plantb'] <= RULE_M['plantb'] else ''
            if z:
                n[z] += 1
            n['all'] += 1 if z else 0
            out.append({'r': ring, 'h': float(r['height']) if r['height'] else None, 'z': z})
    return out, n


def mollweide_inv(x, y):
    # ESRI:54009 (sphere, R = 6378137 m) to lon, lat in degrees.
    R = 6378137
    t = math.asin(y / (R * math.sqrt(2)))
    return math.degrees(math.pi * x / (2 * R * math.sqrt(2) * math.cos(t))), math.degrees(math.asin((2 * t + math.sin(2 * t)) / math.pi))


WATER_KINDS = {'river', 'lake', 'reservoir', 'water'}   # Overture water subtypes taken out of the land; pools stay land
GH_BOX = (1640400, 5305300, 1645000, 5300700)           # tools/fetch_ghsl.sh's box: ulx uly lrx lry, Mollweide m


def water():
    # Overture water polygons (data/water.csv, tools/fetch_water.sql): a list of [outer, holes...] rings.
    f = DATA / 'water.csv'
    if not f.exists():
        return []
    out = []
    for r in rows('water.csv'):
        if r['subtype'] not in WATER_KINDS:
            continue
        g = json.loads(r['g'])
        for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            out.append([[tuple(c[:2]) for c in ring] for ring in poly])
    return out


def wet(lon, lat, polys):
    for poly in polys:
        xs = [c[0] for c in poly[0]]
        ys = [c[1] for c in poly[0]]
        if min(xs) <= lon <= max(xs) and min(ys) <= lat <= max(ys) and inside(lon, lat, poly[0]) and not any(inside(lon, lat, h) for h in poly[1:]):
            return True
    return False


def ghsl(plant, pl, bm, st):
    """GHSL built-up surface, 100 m cells, 1975-2020 (data/ghsl_built.csv): each cell's corners and its m2 by
    epoch; and per epoch the built-up m2 outside the plant inside T3's 1,200 m, block B's 600 m and the 100 m strip
    (a cell counts by its center)."""
    f = DATA / 'ghsl_built.csv'
    if not f.exists():
        return None
    lat0 = pl['planta']['lat']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110574
    cells, years = {}, []
    for r in rows('ghsl_built.csv'):
        y, x, yy, m2 = int(r['year']), int(r['x']), int(r['y']), int(r['m2'])
        if y not in years:
            years.append(y)
        cells.setdefault((x, yy), {})[y] = m2
    years.sort()
    out, stats = [], {y: {'in': 0, 'strip': 0, 'all': 0} for y in years}
    wpolys = water()
    land = {'in': 0, 'strip': 0}   # m2 of land (water left out) in the cells each zone counts, every cell of the box
    fences = [[(q[0] * kx, q[1] * ky) for q in b['r']] for b in plant]

    def seg_d(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)

    for (x, yy), by in sorted(cells.items()):
        lon, lat = mollweide_inv(x, yy)
        ring = [[round(c[0], COORD_DP), round(c[1], COORD_DP)] for c in (mollweide_inv(x + dx, yy + dy) for dx, dy in ((-50, -50), (50, -50), (50, 50), (-50, 50)))]
        inplant = any(inside(lon, lat, b['r']) for b in plant)
        p = (lon * kx, lat * ky)
        dA = berm_d(p, st, kx, ky)
        dB = berm_d(p, bm, kx, ky)
        strip = not inplant and min(seg_d(p, f[i], f[i + 1]) for f in fences for i in range(len(f) - 1)) <= STRIP_M
        inside_rule = not inplant and (dA <= RULE_M['planta'] or dB <= RULE_M['plantb'])
        for y in years:
            v = by.get(y, 0)
            if not inplant:
                stats[y]['all'] += v
            if inside_rule:
                stats[y]['in'] += v
            if strip:
                stats[y]['strip'] += v
        out.append({'r': ring, 'v': [by.get(y, 0) for y in years], 'p': 1 if inplant else 0, 'z': 1 if (inside_rule or strip) else 0})
    # Land per zone: every 100 m cell of the box (built or not) whose center is in the zone, outside the plant,
    # less its water, sampled on a 10 m grid. Same cell-center rule as the built-up sums above.
    ulx, uly, lrx, lry = GH_BOX
    for x in range(ulx + 50, lrx, 100):
        for yy in range(lry + 50, uly, 100):
            lon, lat = mollweide_inv(x, yy)
            if any(inside(lon, lat, b['r']) for b in plant):
                continue
            p = (lon * kx, lat * ky)
            dA = berm_d(p, st, kx, ky)
            dB = berm_d(p, bm, kx, ky) if dA > RULE_M['planta'] else 0
            strip = min(seg_d(p, f[i], f[i + 1]) for f in fences for i in range(len(f) - 1)) <= STRIP_M
            inside_rule = dA <= RULE_M['planta'] or dB <= RULE_M['plantb']
            if not (strip or inside_rule):
                continue
            dry = sum(not wet(*mollweide_inv(x - 45 + 10 * i, yy - 45 + 10 * j), wpolys) for i in range(10) for j in range(10)) * 100
            if inside_rule:
                land['in'] += dry
            if strip:
                land['strip'] += dry
    return {'years': years, 'cells': out, 'stats': [stats[y] for y in years], 'land': land}


def stamp_scripts():
    """Give each local script in index.html a ?v= of its content's hash: GitHub Pages lets browsers keep a file
    10 minutes, and a new page with an old i18n-sr.js showed English (Wil, phone)."""
    import hashlib, re
    page = ROOT / 'index.html'
    if not page.exists():
        return
    html = page.read_text(encoding='utf-8')
    def sub(m):
        f = ROOT / m.group(1)
        return m.group(0) if not f.exists() else f'<script src="{m.group(1)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"'
    new = re.sub(r'<script src="([\w./-]+\.js)(?:\?v=\w+)?"', sub, html)
    if new != html:
        page.write_text(new, encoding='utf-8')


def main():
    pl = places()
    ev = events(pl)
    fl = flows(pl, ev)
    plant = boundary()
    fp = footprints(plant)
    bm = berms()
    st = stores()
    vil, vn = village(plant, pl, bm, st)
    gh = ghsl(plant, pl, bm, st)
    narr = narration()
    body = json.dumps({'narr': narr, 'places': pl, 'events': ev, 'flows': fl, 'incidents': incidents(pl), 'hours': hours(), 'buildings': fp, 'village': vil, 'villageN': vn, 'rule': {'m': RULE_M, 'strip': STRIP_M, 'ring': strip_ring(plant), 'berm': berm_rings(bm), 'a': store_rings(st)}, 'ghsl': gh, 'plant': plant, 'berms': bm, 'stores': st}, ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data.js').write_text('// Built by tools/build.py from data/. Do not edit.\nwindow.DATA = ' + body + ';\n', encoding='utf-8')
    stamp_scripts()
    dead = sum(e['dead'] or 0 for e in ev if e['kind'] == 'blast')
    print(f'{len(ev)} events, {len(fl)} flows, {len(fp)} footprints, {dead} dead at least; village {len(vil)} buildings, inside the rules {vn}')
    if gh:
        print('GHSL built m2 inside the rules by year:', {y: s['in'] for y, s in zip(gh['years'], gh['stats'])}, 'in the strip:', {y: s['strip'] for y, s in zip(gh['years'], gh['stats'])})


if __name__ == '__main__':
    main()
