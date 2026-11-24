import sys, os, pathlib
from playwright.sync_api import sync_playwright
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    for name, w, h, hsh, scheme, pre in [('home', 1280, 900, '', 'light', None), ('kr', 1280, 900, '#kr', 'dark', None), ('sheet', 1280, 900, '#u-oxford', 'light', 'phd'), ('phone', 400, 860, '', 'light', None), ('phone_sheet', 400, 860, '#u-kookmin', 'dark', None)]:
        pg = b.new_page(viewport={'width': w, 'height': h}, color_scheme=scheme)
        logs = []
        pg.on('console', lambda m: logs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
        if pre: pg.add_init_script(f"try{{localStorage.setItem('atlas:level', JSON.stringify('{pre}'))}}catch(e){{}}")
        pg.goto(url + hsh); pg.wait_for_timeout(1500)
        pg.screenshot(path=str(shots / f'{name}.png'), full_page=(name in ('home', 'phone', 'sheet')))
        ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        print(name, 'overflowX', ov, 'cards', pg.locator('.card').count(), 'pins', pg.locator('.pin').count(), logs[:5])
        pg.close()
    b.close()
os.remove(out / '_test.html')
