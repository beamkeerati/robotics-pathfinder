"""OpenStreetMap base map (scripts/build_osm.py) under the artifact CSP: which levels load per view, attribution, style switch, dark mode.

    python scripts/tests/osm.py output <folder for screenshots>
"""
import sys, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
shots.mkdir(parents=True, exist_ok=True)
frag = (out / 'index.html').read_text(encoding='utf-8')
CSP = ("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline' file: https://cdn.jsdelivr.net "
       "https://cdnjs.cloudflare.com https://unpkg.com; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src file: data: blob:; connect-src 'none'\">")
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8>' + CSP + '<meta name=viewport content="width=device-width,initial-scale=1">'
                                '<style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
STATE = """(() => { const im = [...document.querySelectorAll('#gOsm image')].map(i => i.getAttribute('href'));
  const e = document.querySelector('#map image[data-href]'), a = document.querySelector('.osmattr'), p = document.querySelector('.mappanel');
  return {osm: im, earthBase: e && e.getAttribute('href'), terrainTiles: document.querySelectorAll('#gTiles image').length, style: p && p.dataset.style,
          attr: a ? a.innerText : null, attrVisible: !!(a && a.getBoundingClientRect().height), overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
          broken: [...document.querySelectorAll('#gOsm image')].length }; })()"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); logs = []
    def page(w, h, scheme='light', dpr=1):
        pg = b.new_page(viewport={'width': w, 'height': h}, color_scheme=scheme, device_scale_factor=dpr)
        pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
        pg.on('requestfailed', lambda r: logs.append('FAILED ' + r.url[-60:]))
        pg.add_init_script("try{localStorage.removeItem('atlas:mapstyle')}catch(e){}")
        return pg
    for name, w, h, hsh, scheme, dpr in [('world', 1366, 900, '', 'light', 1), ('eu', 1366, 900, '#eu', 'light', 1), ('kr', 1366, 900, '#kr', 'light', 1),
                                         ('jp', 1366, 900, '#jp', 'light', 1), ('cn', 1366, 900, '#cn', 'light', 1), ('sea', 1366, 900, '#sea', 'light', 1), ('na', 1366, 900, '#na', 'light', 1), ('oc', 1366, 900, '#oc', 'light', 1),
                                         ('kr_retina', 1440, 900, '#kr', 'light', 2), ('kr_dark', 1366, 900, '#kr', 'dark', 1), ('world_dark', 1366, 900, '', 'dark', 1),
                                         ('phone', 390, 844, '#kr', 'light', 3)]:
        pg = page(w, h, scheme, dpr); pg.goto(url + hsh); pg.wait_for_timeout(2600)
        s = pg.evaluate(STATE)
        print(f'{name:10s} style={s["style"]} osm={s["osm"]} earthBase={s["earthBase"]} terrainTiles={s["terrainTiles"]} attrVisible={s["attrVisible"]} overflowX={s["overflowX"]}')
        pg.locator('.mappanel').screenshot(path=str(shots / f'osm_{name}.png'))
        if name == 'kr':
            print('           attribution:', s['attr'])
            pg.get_by_role('button', name='ภูมิประเทศ').click(); pg.wait_for_timeout(1200)
            s = pg.evaluate(STATE); print(f'  terrain  style={s["style"]} earthBase={s["earthBase"]} terrainTiles={s["terrainTiles"]} attr={s["attr"]}')
            vis = pg.evaluate("getComputedStyle(document.getElementById('gOsm')).display"); print('           #gOsm display in terrain:', vis)
            pg.locator('.mappanel').screenshot(path=str(shots / 'osm_kr_terrain.png'))
            pg.get_by_role('button', name='แผนที่', exact=True).click(); pg.wait_for_timeout(600)
            s = pg.evaluate(STATE); print(f'  back     style={s["style"]} osm={len(s["osm"])} images, attrVisible={s["attrVisible"]}')
        pg.close()
    b.close()
(out / '_test.html').unlink()
print('errors:', logs[:12] or 'none')
