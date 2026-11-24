import sys, os, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); logs = []
    for lang in ('th', 'en'):
        pg = b.new_page(viewport={'width': 1366, 'height': 950})
        pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
        pg.add_init_script("try{localStorage.setItem('atlas:level', JSON.stringify('phd')); localStorage.setItem('atlas:lang', JSON.stringify('%s')); localStorage.setItem('atlas:mapStyle', JSON.stringify('terrain'))}catch(e){}" % lang)
        pg.goto(url + '#jp'); pg.wait_for_timeout(3000)
        m = pg.locator('.mapwrap, .map, #map').first
        y = pg.evaluate("(document.querySelector('.tabs').getBoundingClientRect().top + window.scrollY)"); pg.evaluate(f"window.scrollTo(0, {y} - 120)"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(shots / f'jp_{lang}.png'))
        pg.goto(url + '#u-utokyo'); pg.wait_for_timeout(1000); pg.screenshot(path=str(shots / f'jp_sheet_{lang}.png'))
        pg.close()
    print('errors', logs[:6]); b.close()
os.remove(out / '_test.html')
