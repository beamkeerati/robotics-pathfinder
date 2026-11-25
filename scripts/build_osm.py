#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OpenStreetMap base map for the flat map's "แผนที่" style -> content/map/osm_*.webp + content/map/osm.json

    python scripts/build_osm.py plan              # how many vector tiles each area needs (nothing is downloaded)
    python scripts/build_osm.py <area> [<area>…]  # render the images of these areas (world kr jp cn sea eu na oc)
    python scripts/build_osm.py globe             # the globe texture: content/map/globe_osm_{8k,4k}.webp (style F on the ลูกโลก view)
                                                  # + detail patches gp_*.webp (cache only: never downloads)
    python scripts/build_osm.py index             # rewrite osm.json from the images that exist
    add --force to re-render images that already exist

Why not tile.openstreetmap.org: the artifact's CSP blocks images from other hosts, and the OSMF tile policy forbids pre-downloading
tiles. So the map is drawn from OpenStreetMap DATA (ODbL) instead: OpenFreeMap's vector tiles (OpenMapTiles schema), styled with
OpenFreeMap's "Liberty" style minus every text/icon layer (the page draws its own upright labels), rendered by MapLibre GL JS in
headless Chrome (Playwright, `pip install playwright`, uses the installed Chrome) and reprojected into the atlas's Natural Earth
projection like scripts/build_earth.py does for the terrain.

OpenFreeMap terms (openfreemap.org/tos): offline downloads are allowed when one download is at most 3,000 tiles and 50 MB, uses at most
4 parallel requests and a unique User-Agent; a bigger area is split into several downloads, each started by the user. Hence one run =
the areas named on the command line, a hard budget per run (BUDGET_TILES / BUDGET_MB, counted on the wire), one request at a time,
and every tile cached for good in source/osm/ (git-ignored) so a tile is never fetched twice.
Attribution shown on the map: © OpenStreetMap contributors · © OpenMapTiles · OpenFreeMap.

Levels (map units are build.py's: the world is W = 2000 units wide):
    w  the whole world,              style zoom 2, one 4096 px image
    r  around every region view,     style zoom 4, ~8.9 px per unit, cells of 160 units
    c  around every institute,       style zoom 6, ~35.5 px per unit, cells of 80 units (only cells within NEAR units of one)
Globe: one equirectangular texture of the whole world at style zoom 4 (8192 x 4096, plus a 4096 copy for phones). Mercator and
equirectangular both map longitude straight to x, so only the rows are remapped; beyond Mercator's 85.05° the Arctic is water and
the Antarctic is ice.
Globe detail: 10° x 10° patches at 128 px per degree (style zoom 6) wherever every zoom-6 tile they need is already cached (= around
the institutes, from the flat map's level c). The page drapes them just above the sphere when the camera comes close. They are
rendered from the cache only, so building them never downloads anything.
"""
import base64, gzip, io, json, math, os, sys, urllib.request
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from build_earth import inv_rows

Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(B.ROOT, 'content', 'map')
CACHE = os.path.join(B.ROOT, 'source', 'osm')
UA = 'robotics-pathfinder-mapbuild/1.0 (static atlas page; one-off offline render)'
HOST = 'https://tiles.openfreemap.org/'
STYLE_URL = HOST + 'styles/liberty'
MAPLIBRE = 'https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js'
BUDGET_TILES, BUDGET_MB = 2900, 45.0
ATTR = '© OpenStreetMap contributors · © OpenMapTiles · OpenFreeMap'
SS = 1.5                       # supersampling: render 1.5x denser than the output, then downscale (sharper lines, no aliasing)
CSS = 1024                     # MapLibre canvas size in CSS px; the device size is CSS * pixelRatio
NEAR = 22                      # level c covers cells within this many map units of an institute (the closest zoom shows ~36 units)
PAD_R = 0.25                   # level r covers every region view padded by this fraction on each side

# id, style zoom (= tile zoom), output px per map unit, cell size in map units
LEVELS = [('w', 2, 4096 / B.W, None), ('r', 4, 0.5551 * 16, 160), ('c', 6, 0.5551 * 64, 80)]
AREAS = ['world', 'kr', 'jp', 'cn', 'sea', 'eu', 'na', 'oc']
GLOBE_W, GLOBE_Z = 8192, 4    # globe texture width (height = half) and its style zoom (= tile zoom)
ICE = (221, 236, 236)          # OSM Carto glacier
PATCH_DEG, PATCH_PX, PATCH_Z = 10, 1280, 6   # globe detail patches: size in degrees, pixels per side, style zoom
WATER = (170, 211, 223)        # OSM Carto water; also fills the corners outside the Natural Earth sheet
# Liberty decides WHAT is drawn; these paint values give it openstreetmap.org's "Standard" (OSM Carto) colours.
_TP = ['match', ['get', 'class'], 'trunk', '#f9b29c', '#fcd6a4']
_TPC = ['match', ['get', 'class'], 'trunk', '#c84e2f', '#a06b00']
CARTO = {
    'background': {'background-color': '#f2efe9'},
    'water': {'fill-color': '#aad3df'},
    'waterway_river': {'line-color': '#aad3df'}, 'waterway_other': {'line-color': '#aad3df'}, 'waterway_tunnel': {'line-color': '#aad3df'},
    'landcover_wood': {'fill-color': '#add19e', 'fill-opacity': 0.8},
    'landcover_grass': {'fill-color': '#cdebb0', 'fill-opacity': 0.7},
    'landcover_ice': {'fill-color': '#ddecec', 'fill-opacity': 1},
    'landcover_sand': {'fill-color': '#f5e9c6'},
    'park': {'fill-color': '#c8facc', 'fill-opacity': 0.7, 'fill-outline-color': 'rgba(0,0,0,0)'},
    'landuse_residential': {'fill-color': '#e0dfdf'},
    'road_motorway': {'line-color': '#e892a2'}, 'bridge_motorway': {'line-color': '#e892a2'}, 'tunnel_motorway': {'line-color': '#e892a2'},
    'road_motorway_casing': {'line-color': '#dc2a67'}, 'bridge_motorway_casing': {'line-color': '#dc2a67'},
    'road_trunk_primary': {'line-color': _TP}, 'bridge_trunk_primary': {'line-color': _TP}, 'tunnel_trunk_primary': {'line-color': _TP},
    'road_trunk_primary_casing': {'line-color': _TPC}, 'bridge_trunk_primary_casing': {'line-color': _TPC},
    'road_secondary_tertiary': {'line-color': '#f7fabf'}, 'bridge_secondary_tertiary': {'line-color': '#f7fabf'},
    'boundary_2': {'line-color': '#8d618b'}, 'boundary_disputed': {'line-color': '#8d618b'},
    'boundary_3': {'line-color': '#b9a9b8'},
}


# ---------------------------------------------------------------- projection helpers
def unprj(x, y):
    """map units -> (lon, lat) in degrees (arrays); the inverse of build.prj()."""
    X = np.asarray(x, float) / B.S + B.XMIN
    phi = inv_rows(B.YMAX - np.asarray(y, float) / B.S)
    p2 = phi * phi; p4 = p2 * p2
    kx = 0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))
    return np.degrees(X / kx), np.degrees(phi)


def merc(lon, lat, world):
    """(lon, lat) -> global Web Mercator pixels for a world `world` px wide."""
    lat = np.clip(lat, -85.05, 85.05)
    return (np.asarray(lon) + 180) / 360 * world, (1 - np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) / np.pi) / 2 * world


def units_per_deg(lat):
    """map units per degree of longitude at this latitude (the Natural Earth x scale)."""
    x0, _ = B.prj(0, lat); x1, _ = B.prj(1, lat)
    return x1 - x0


# ---------------------------------------------------------------- which images exist at which level
def institutes():
    return json.load(open(os.path.join(B.CONTENT, 'institutes.json'), encoding='utf-8'))['institutes']


def padded_views():
    out = {}
    for k, (x, y, w, h) in B.VIEWS.items():
        if k == 'world': continue
        out[k] = (x - w * PAD_R, y - h * PAD_R, x + w * (1 + PAD_R), y + h * (1 + PAD_R))
    return out


def cells():
    """[(level, i, j, x, y, w, h, area)] for every image the map uses; area = which command-line area renders it."""
    H = B.H
    res = [('w', 0, 0, 0.0, 0.0, B.W, H, 'world')]
    views, insts = padded_views(), [(B.prj(u['lon'], u['lat']), u['region']) for u in institutes()]
    for lv, z, p, cell in LEVELS[1:]:
        for j in range(math.ceil(H / cell)):
            for i in range(math.ceil(B.W / cell)):
                x, y = i * cell, j * cell
                w, h = min(cell, B.W - x), min(cell, H - y)
                area = None
                if lv == 'r':
                    for k, (a, b, c, d) in views.items():
                        if x < c and x + w > a and y < d and y + h > b: area = k; break
                else:
                    best = None
                    for (px, py), reg in insts:
                        dx = max(x - px, 0, px - (x + w)); dy = max(y - py, 0, py - (y + h)); d = math.hypot(dx, dy)
                        if d <= NEAR and (best is None or d < best[0]): best = (d, reg)
                    if best: area = best[1] if best[1] in AREAS else 'world'
                if area: res.append((lv, i, j, x, y, w, h, area))
    return res


def fname(lv, i, j):
    return f'osm_{lv}.webp' if lv == 'w' else f'osm_{lv}_{i}_{j}.webp'


def plan_cell(c):
    """sampling grid + Mercator window + chunk list for one image."""
    lv, i, j, x, y, w, h, _ = c
    z, p = next((L[1], L[2]) for L in LEVELS if L[0] == lv)
    ow, oh = max(1, round(w * p)), max(1, round(h * p))
    sw, sh = round(ow * SS), round(oh * SS)
    lon_c, lat_c = unprj(x + w / 2, y + h / 2)
    # device px per degree wanted at the cell centre = SS * p * units/deg; Mercator gives 512 * 2^z * pr / 360
    pr = SS * p * units_per_deg(float(lat_c)) * 360 / (512 * 2 ** z)
    world = 512 * 2 ** z * pr
    return dict(lv=lv, z=z, p=p, ow=ow, oh=oh, sw=sw, sh=sh, pr=pr, world=world, x=x, y=y, w=w, h=h)


def sample_grid(P, rows=None):
    xs = P['x'] + (np.arange(P['sw']) + .5) * P['w'] / P['sw']
    ys = P['y'] + (np.arange(P['sh']) + .5) * P['h'] / P['sh'] if rows is None else rows
    return xs, ys


def merc_window(P):
    """Mercator pixel bbox (x0, y0, x1, y1) that the image samples from, from its edges + a coarse interior grid."""
    xs = np.linspace(P['x'], P['x'] + P['w'], 41); ys = np.linspace(P['y'], P['y'] + P['h'], 41)
    gx, gy = np.meshgrid(xs, ys)
    lon, lat = unprj(gx, gy)
    lon = np.clip(lon, -180, 180); lat = np.clip(lat, -85, 85)
    mx, my = merc(lon, lat, P['world'])
    return int(math.floor(mx.min())) - 3, int(math.floor(my.min())) - 3, int(math.ceil(mx.max())) + 3, int(math.ceil(my.max())) + 3


def tiles_for(P):
    """vector tiles (z, x, y) that cover the image's Mercator window (what MapLibre will ask for)."""
    x0, y0, x1, y1 = merc_window(P)
    n = 2 ** P['z']; t = P['world'] / n
    tx0, tx1 = max(0, int(x0 // t)), min(n - 1, int(x1 // t)); ty0, ty1 = max(0, int(y0 // t)), min(n - 1, int(y1 // t))
    return {(P['z'], a, b) for a in range(tx0, tx1 + 1) for b in range(ty0, ty1 + 1)}


# ---------------------------------------------------------------- downloads (cached for good, budgeted per run)
class Net:
    def __init__(self): self.n = 0; self.wire = 0; self.over = False; self.offline = False

    def get(self, url, allow=True):
        rel = url[len(HOST):].split('?')[0] if url.startswith(HOST) else 'ext/' + url.split('://', 1)[1]
        if '.' not in rel.rsplit('/', 1)[-1]: rel += '.json'          # tilejson / style URLs have no extension
        path = os.path.join(CACHE, *rel.split('/'))
        if os.path.exists(path): return open(path, 'rb').read()
        if not allow or self.offline: return None
        if url.startswith(HOST) and url.endswith('.pbf'):
            if self.n + 1 > BUDGET_TILES or self.wire / 1e6 > BUDGET_MB: self.over = True; return None
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read(); enc = r.headers.get('Content-Encoding', '')
        if url.endswith('.pbf'): self.n += 1; self.wire += len(raw)
        body = gzip.decompress(raw) if enc == 'gzip' else raw
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(body)
        return body


def style(net):
    st = json.loads(net.get(STYLE_URL))
    tj = json.loads(net.get(st['sources']['openmaptiles']['url']))
    st['sources'] = {'openmaptiles': {'type': 'vector', 'tiles': tj['tiles'], 'minzoom': 0, 'maxzoom': 14}}
    st['layers'] = [l for l in st['layers'] if l['type'] in ('background', 'fill', 'line') and l.get('source-layer') != 'building']
    for l in st['layers']:
        if l['id'] in CARTO: l.setdefault('paint', {}).update(CARTO[l['id']])
    st.pop('glyphs', None); st.pop('terrain', None)
    return st, tj['tiles'][0]


PAGE = """<!doctype html><html><head><meta charset=utf-8><style>html,body{margin:0;background:#fff}#m{width:%dpx;height:%dpx}</style>
<script src="https://render.invalid/maplibre-gl.js"></script></head><body><div id=m></div><script>
window.start = (style, pr) => new Promise(res => { window.map = new maplibregl.Map({container: 'm', style, center: [0, 0], zoom: 2, pixelRatio: pr,
  preserveDrawingBuffer: true, interactive: false, fadeDuration: 0, attributionControl: false, renderWorldCopies: false, maxCanvasSize: [8192, 8192]});
  map.once('idle', () => res('ready')); });
window.shot = (lon, lat, z, pr) => new Promise(res => { if (map.getPixelRatio() !== pr) map.setPixelRatio(pr); map.jumpTo({center: [lon, lat], zoom: z});
  let done = false; const fin = late => { if (done) return; done = true; const c = map.getCanvas(), m = map.getCenter(); res([c.width, c.height, c.toDataURL('image/png'), m.lng, m.lat, late]); };
  map.once('idle', () => fin(false)); setTimeout(() => fin(true), 120000); map.triggerRepaint(); });
</script></body></html>""" % (CSS, CSS)


def mosaic(page, z, pr, world, x0, y0, x1, y1):
    """the Mercator pixels [x0, x1) x [y0, y1) of a world `world` px wide, rendered chunk by chunk at style zoom z."""
    cw = math.floor(CSS * pr)
    mos = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    def starts(a0, a1):                       # chunk origins covering [a0, a1), kept inside the world (MapLibre will not look past its edge)
        out, v = [], a0
        while True:
            out.append(int(min(max(v, 0), max(0, math.floor(world) - cw))))
            if v + cw >= a1: return out
            v += cw
    for cy in starts(y0, y1):
        for cx in starts(x0, x1):
            gx, gy = cx + CSS * pr / 2, cy + CSS * pr / 2            # canvas px i sits at global cx + i
            lon = gx / world * 360 - 180
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * gy / world))))
            w, h, url, alon, alat, late = page.evaluate('([a, b, c, d]) => shot(a, b, c, d)', [lon, lat, z, pr])
            if late: print(f'    warning: chunk at {lon:.1f},{lat:.1f} did not finish loading in 2 minutes; drawn as it was')
            ax, ay = merc(alon, alat, world)                          # where MapLibre really centred the canvas
            rx, ry = round(float(ax) - CSS * pr / 2), round(float(ay) - CSS * pr / 2)
            if abs(rx - cx) > 1 or abs(ry - cy) > 1: print(f'    note: chunk moved by MapLibre ({rx - cx}, {ry - cy}) px; placed where it was drawn')
            cx, cy = rx, ry
            im = np.asarray(Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGB'))
            a, b = cy - y0, cx - x0
            if a < 0: im = im[-a:]; a = 0
            if b < 0: im = im[:, -b:]; b = 0
            hh, ww = min(im.shape[0], mos.shape[0] - a), min(im.shape[1], mos.shape[1] - b)
            mos[a:a + hh, b:b + ww] = im[:hh, :ww]
    return mos


def render_cell(page, P):
    """one Natural Earth image: render its Mercator window, then resample (bilinear, SS x denser, Lanczos down)."""
    x0, y0, x1, y1 = merc_window(P)
    world = P['world']
    mos = mosaic(page, P['z'], P['pr'], world, x0, y0, x1, y1)
    out = np.empty((P['sh'], P['sw'], 3), np.uint8)
    xs, ys_all = sample_grid(P)
    for a in range(0, P['sh'], 256):
        ys = ys_all[a:a + 256]
        gx, gy = np.meshgrid(xs, ys)
        lon, lat = unprj(gx, gy)
        mx, my = merc(np.clip(lon, -180, 180), lat, world)
        cxs = np.clip(mx - x0 - .5, 0, mos.shape[1] - 1.001); cys = np.clip(my - y0 - .5, 0, mos.shape[0] - 1.001)
        c0 = np.floor(cxs).astype(np.int32); r0 = np.floor(cys).astype(np.int32)
        fc = (cxs - c0)[..., None].astype(np.float32); fr = (cys - r0)[..., None].astype(np.float32)
        top = mos[r0, c0] * (1 - fc) + mos[r0, c0 + 1] * fc
        bot = mos[r0 + 1, c0] * (1 - fc) + mos[r0 + 1, c0 + 1] * fc
        blk = np.clip(top * (1 - fr) + bot * fr + .5, 0, 255).astype(np.uint8)
        blk[np.abs(lon) > 180] = WATER
        out[a:a + len(ys)] = blk
    return Image.fromarray(out).resize((P['ow'], P['oh']), Image.LANCZOS)


def render_globe(page, net):
    """equirectangular world texture. pr is chosen so the Mercator world is exactly as wide as the supersampled texture: columns map 1:1
    and each texture row is a blend of two Mercator rows. Rendered in four latitude bands to keep memory low."""
    sw, sh = round(GLOBE_W * SS), round(GLOBE_W * SS) // 2
    pr = sw / (512 * 2 ** GLOBE_Z); world = sw
    out = np.empty((sh, sw, 3), np.uint8)
    band = sh // 4
    for a in range(0, sh, band):
        lat = 90 - (np.arange(a, min(sh, a + band)) + .5) * 180 / sh
        _, my = merc(0, lat, world)
        y0 = max(0, int(math.floor(float(my.min()))) - 2); y1 = min(world, int(math.ceil(float(my.max()))) + 3)
        mos = mosaic(page, GLOBE_Z, pr, world, 0, y0, world, y1)
        if net.over: return None
        r = np.clip(my - y0 - .5, 0, mos.shape[0] - 1.001); r0 = np.floor(r).astype(np.int32); f = (r - r0)[:, None, None].astype(np.float32)
        blk = np.clip(mos[r0] * (1 - f) + mos[r0 + 1] * f + .5, 0, 255).astype(np.uint8)
        blk[lat > 85.05] = WATER; blk[lat < -85.05] = ICE
        out[a:a + len(lat)] = blk
        print(f'    band {a // band + 1}/4 done (lat {lat[0]:.0f}..{lat[-1]:.0f})   downloaded so far {net.n} tiles / {net.wire / 1e6:.1f} MB')
    return Image.fromarray(out).resize((GLOBE_W, GLOBE_W // 2), Image.LANCZOS)


def patch_list():
    """10° squares (south-west corner lon0, lat0) whose zoom-6 tiles are all cached."""
    import glob
    have = set()
    for f in glob.glob(os.path.join(CACHE, 'planet', '*', str(PATCH_Z), '*', '*.pbf')):
        z, x, y = f[:-4].split(os.sep)[-3:]; have.add((int(x), int(y)))
    n, out = 2 ** PATCH_Z, []
    for lat0 in range(-80, 80, PATCH_DEG):
        for lon0 in range(-180, 180, PATCH_DEG):
            mx0, my1 = merc(lon0, lat0, n); mx1, my0 = merc(lon0 + PATCH_DEG, lat0 + PATCH_DEG, n)
            xs = range(int(mx0), min(n - 1, int(math.ceil(float(mx1))) - 1) + 1); ys = range(int(my0), min(n - 1, int(math.ceil(float(my1))) - 1) + 1)
            if all((x, y) in have for x in xs for y in ys): out.append((lon0, lat0))
    return out


def pname(lon0, lat0):
    return f'gp_{lon0}_{lat0}.webp'.replace('-', 'm')


def render_patch(page, lon0, lat0):
    """one equirectangular detail patch: bilinear from the Mercator mosaic (rows, then columns), SS x denser, Lanczos down."""
    d, sw = PATCH_DEG, round(PATCH_PX * SS)
    pr = sw / d * 360 / (512 * 2 ** PATCH_Z); world = 512 * 2 ** PATCH_Z * pr
    lon = lon0 + (np.arange(sw) + .5) * d / sw; lat = lat0 + d - (np.arange(sw) + .5) * d / sw
    mx, _ = merc(lon, 0, world); _, my = merc(0, lat, world)
    x0, x1 = int(math.floor(float(mx.min()))) - 2, int(math.ceil(float(mx.max()))) + 3
    y0, y1 = int(math.floor(float(my.min()))) - 2, int(math.ceil(float(my.max()))) + 3
    mos = mosaic(page, PATCH_Z, pr, world, x0, y0, x1, y1)
    c = np.clip(mx - x0 - .5, 0, mos.shape[1] - 1.001); c0 = np.floor(c).astype(np.int32); fc = (c - c0).astype(np.float32)
    r = np.clip(my - y0 - .5, 0, mos.shape[0] - 1.001); r0 = np.floor(r).astype(np.int32); fr = (r - r0).astype(np.float32)
    rows = mos[r0] * (1 - fr)[:, None, None] + mos[r0 + 1] * fr[:, None, None]
    blk = rows[:, c0] * (1 - fc)[None, :, None] + rows[:, c0 + 1] * fc[None, :, None]
    return Image.fromarray(np.clip(blk + .5, 0, 255).astype(np.uint8)).resize((PATCH_PX, PATCH_PX), Image.LANCZOS)


def index():
    meta = {'attr': ATTR, 'p': {L[0]: round(L[2], 3) for L in LEVELS}, 'tiles': []}       # p = image px per map unit of each level
    for c in cells():
        lv, i, j, x, y, w, h, _ = c
        fn = fname(lv, i, j)
        if os.path.exists(os.path.join(OUT, fn)):
            meta['tiles'].append([fn, round(x, 1), round(y, 1), round(w, 1), round(h, 1), lv])
    meta['gpatch'] = [[pname(a, b), a, b, PATCH_DEG] for a, b in patch_list() if os.path.exists(os.path.join(OUT, pname(a, b)))]
    json.dump(meta, open(os.path.join(OUT, 'osm.json'), 'w'), indent=0)
    print(f'osm.json: {len(meta["tiles"])} images, {len(meta["gpatch"])} globe patches')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: print(__doc__); return
    if args[0] == 'index': index(); return
    todo = cells()
    if args[0] == 'plan':
        tot = set()
        for area in AREAS:
            cs = [c for c in todo if c[7] == area]; ts = set()
            for c in cs: ts |= tiles_for(plan_cell(c))
            new = ts - tot; tot |= ts
            print(f'{area:6s} images {len(cs):3d}  ({", ".join(f"{lv}:{sum(1 for c in cs if c[0] == lv)}" for lv, *_ in LEVELS)})  new tiles {len(new):4d}'
                  f'  by zoom {dict(sorted((z, sum(1 for t in new if t[0] == z)) for z in {t[0] for t in new}))}')
        print('total tiles', len(tot))
        import glob
        have = len(glob.glob(os.path.join(CACHE, 'planet', '*', str(GLOBE_Z), '*', '*.pbf')))
        print(f'globe  texture {GLOBE_W}x{GLOBE_W // 2}  needs all {4 ** GLOBE_Z} tiles of zoom {GLOBE_Z}; {have} cached, {4 ** GLOBE_Z - have} to download')
        return
    bad = [a for a in args if a not in AREAS + ['globe']]
    if bad: sys.exit(f'unknown area {bad}; use {AREAS + ["globe"]}')
    force = '--force' in sys.argv
    jobs = [c for c in todo if c[7] in args and (force or not os.path.exists(os.path.join(OUT, fname(*c[:3]))))]
    globe = 'globe' in args and (force or not os.path.exists(os.path.join(OUT, 'globe_osm_8k.webp')))
    gp = [q for q in patch_list() if force or not os.path.exists(os.path.join(OUT, pname(*q)))] if 'globe' in args else []
    print(f'{len(jobs)} images to render for {[a for a in args if a != "globe"]}' + (' + the globe texture' if globe else '') + (f' + {len(gp)} globe patches' if gp else ''))
    if not jobs and not globe and not gp: index(); return
    from playwright.sync_api import sync_playwright
    net = Net()
    st, tile_url = style(net)
    lib = net.get(MAPLIBRE)

    def route(r):
        try: serve(r)
        except Exception as e:
            print('  request failed:', r.request.url, e); r.fulfill(status=500, body=b'', headers={'access-control-allow-origin': '*'})

    def serve(r):
        u = r.request.url
        if u == 'https://render.invalid/': r.fulfill(body=PAGE, content_type='text/html'); return
        if u == 'https://render.invalid/maplibre-gl.js': r.fulfill(body=lib, content_type='application/javascript'); return
        if u.startswith(HOST):
            body = net.get(u)
            # over budget: answer with an empty tile (an error would leave MapLibre waiting forever); the run discards that image anyway
            if body is None: r.fulfill(status=200, body=b'', headers={'access-control-allow-origin': '*', 'content-type': 'application/x-protobuf'}); return
            ct = 'application/x-protobuf' if u.endswith('.pbf') else 'image/png' if u.endswith('.png') else 'application/json'
            r.fulfill(status=200, body=body, headers={'access-control-allow-origin': '*', 'content-type': ct}); return
        r.abort()

    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        page = br.new_page(viewport={'width': CSS, 'height': CSS})
        page.on('pageerror', lambda e: print('  page error:', e))
        page.route('**/*', route)
        page.goto('https://render.invalid/')
        print('MapLibre', page.evaluate('s => start(s, 1)', st))
        for k, c in enumerate(jobs):
            P = plan_cell(c)
            img = render_cell(page, P)
            if net.over:
                print(f'  stopped: this run reached the download budget ({net.n} tiles, {net.wire / 1e6:.1f} MB). '
                      'Run the command again later for the rest (cached tiles are not fetched again).')
                break
            fn = fname(*c[:3])
            img.save(os.path.join(OUT, fn), 'WEBP', quality=82, method=6)
            print(f'  [{k + 1}/{len(jobs)}] {fn:18s} {P["ow"]}x{P["oh"]}  z{P["z"]} pr {P["pr"]:.2f}  '
                  f'{os.path.getsize(os.path.join(OUT, fn)) / 1024:6.0f} KB   downloaded so far {net.n} tiles / {net.wire / 1e6:.1f} MB')
        if globe and not net.over:
            img = render_globe(page, net)
            if img is None:
                print(f'  stopped: this run reached the download budget ({net.n} tiles, {net.wire / 1e6:.1f} MB). Run the command again later.')
            else:
                for size, fn in ((GLOBE_W, 'globe_osm_8k.webp'), (GLOBE_W // 2, 'globe_osm_4k.webp')):
                    (img if size == GLOBE_W else img.resize((size, size // 2), Image.LANCZOS)).save(os.path.join(OUT, fn), 'WEBP', quality=84, method=6)
                    print(f'  {fn:18s} {size}x{size // 2}  {os.path.getsize(os.path.join(OUT, fn)) / 1024:6.0f} KB')
                print(f'  downloaded this run: {net.n} tiles / {net.wire / 1e6:.1f} MB')
        if gp and not net.over:
            net.offline = True                      # patches use the cache only
            tot = saved = 0
            for k, (a, b) in enumerate(gp):
                img = render_patch(page, a, b); fn = pname(a, b)
                if (np.abs(np.asarray(img, np.int16) - WATER).max(axis=2) <= 6).mean() > .995:
                    print(f'  [{k + 1}/{len(gp)}] {fn:18s} open sea, skipped'); continue
                img.save(os.path.join(OUT, fn), 'WEBP', quality=82, method=6); tot += os.path.getsize(os.path.join(OUT, fn)); saved += 1
                print(f'  [{k + 1}/{len(gp)}] {fn:18s} lon {a}..{a + PATCH_DEG}  lat {b}..{b + PATCH_DEG}  {os.path.getsize(os.path.join(OUT, fn)) / 1024:5.0f} KB')
            print(f'  globe patches: {saved} saved ({len(gp) - saved} open sea skipped), {tot / 1e6:.1f} MB')
        br.close()
    index()


if __name__ == '__main__':
    main()
