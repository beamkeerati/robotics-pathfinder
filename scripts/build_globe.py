#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Globe textures and vector lines -> content/map/

    python scripts/build_globe.py [path to NE2_50M_SR_W.tif]      # the tif is only needed for the "terrain" style

Writes, for each style, an equirectangular texture in two sizes (8192x4096 for desktops, 4096x2048 for phones):
    globe_atlas_*.webp      pale ocean, cream land — the look of the first flat atlas
    globe_street_*.webp     light-blue water, off-white land
    globe_night_*.webp      dark navy, slate land
    globe_political_*.webp  one pastel per country (Natural Earth MAPCOLOR7)
    globe_terrain_*.webp    Natural Earth II shaded relief (needs the tif; skipped without it)
and globe_lines.js = window.GLOBE_LINES {coast, border}: polylines as [lon*100, lat*100, …] integers. The page draws them as real 3D
lines over the texture, which is what keeps coasts and borders sharp at any zoom.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(B.ROOT, 'content', 'map')
W, H = 8192, 4096
STYLES = {'atlas': ('#D9E4EE', '#F7F6F1'), 'street': ('#A9D4F0', '#F6F4EE'), 'night': ('#071326', '#14263F'), 'political': ('#BFDDF2', None)}
PASTEL = ['#F7D9C4', '#FAEDCB', '#C9E4DE', '#C6DEF1', '#DBCDF0', '#F2C6DE', '#F9D5A7']


def xy(lon, lat):
    return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)


def polys(geom):
    return geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']] if geom['type'] == 'Polygon' else []


def fill(draw, geom, colour, hole):
    for poly in polys(geom):
        ext = [xy(lo, la) for lo, la in poly[0]]
        if len(ext) >= 3: draw.polygon(ext, fill=colour)
        for ring in poly[1:]:
            r = [xy(lo, la) for lo, la in ring]
            if len(r) >= 3: draw.polygon(r, fill=hole)


def save(im, name):
    im.save(os.path.join(OUT, f'globe_{name}_8k.webp'), 'WEBP', quality=84, method=6)
    im.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, f'globe_{name}_4k.webp'), 'WEBP', quality=84, method=6)


def lines(rings, tol=0.1, closed=False):
    out = []
    for ring in rings:
        cur, last = [], None
        for lon, lat in ring:
            if last is not None:
                if abs(lon - last[0]) > 180:                     # crossing the antimeridian: start a new polyline
                    if len(cur) >= 4: out.append(cur)
                    cur, last = [], None
                elif abs(lon - last[0]) < tol and abs(lat - last[1]) < tol: continue
            if lat <= -89.9: continue                            # the artificial edge of Antarctica along the pole
            cur += [round(lon * 100), round(lat * 100)]; last = (lon, lat)
        if len(cur) >= 4: out.append(cur)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    land = json.load(open(os.path.join(B.ROOT, 'source', 'map', 'land50.json'), encoding='utf-8'))['features']
    lakes = [f for f in B._gj('ne_50m_lakes') if (f['properties'].get('scalerank') or 9) <= 3]
    countries = B._gj('ne_50m_admin_0_countries')
    for name, (ocean, landc) in STYLES.items():
        im = Image.new('RGB', (W, H), ocean); d = ImageDraw.Draw(im)
        if landc:
            for f in land: fill(d, f['geometry'], landc, ocean)
        else:
            for f in countries: fill(d, f['geometry'], PASTEL[(int(f['properties'].get('MAPCOLOR7') or 1) - 1) % 7], ocean)
        for f in lakes: fill(d, f['geometry'], ocean, landc or '#F7F6F1')
        save(im, name); print('  globe_' + name)
    tif = sys.argv[1] if len(sys.argv) > 1 else ''
    if tif and os.path.exists(tif):
        save(Image.open(tif).convert('RGB').resize((W, H), Image.LANCZOS), 'terrain'); print('  globe_terrain')
    else: print('  (terrain skipped: pass the NE2_50M_SR_W.tif path to render it)')
    coast = lines([ring for f in land for poly in polys(f['geometry']) for ring in poly], 0.1)
    border = lines([c for f in B._gj('ne_50m_admin_0_boundary_lines_land') for c in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'LineString' else f['geometry']['coordinates'])], 0.08)
    with open(os.path.join(OUT, 'globe_lines.js'), 'w', encoding='utf-8') as f:
        f.write('window.GLOBE_LINES = ' + json.dumps({'coast': coast, 'border': border}, separators=(',', ':')) + ';\n')
    for fn in sorted(os.listdir(OUT)):
        if fn.startswith('globe_'): print(f'  {fn:28s} {os.path.getsize(os.path.join(OUT, fn)) / 1024:7.0f} KB')


if __name__ == '__main__':
    main()
