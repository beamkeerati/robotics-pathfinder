import sys, os, pathlib
from playwright.sync_api import sync_playwright
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1280, 'height': 1000}); logs = []
    pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
    pg.add_init_script("try{localStorage.setItem('atlas:level', JSON.stringify('phd'))}catch(e){}")
    pg.goto(url); pg.wait_for_timeout(1200)
    pg.locator('.vtab').nth(4).click(); pg.wait_for_timeout(500)
    y = pg.evaluate("document.getElementById('browse').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'm_view.png')); print('money rows', pg.locator('.tbl tbody tr').count(), logs[:3])
    pg.goto(url + '#u-ntu'); pg.wait_for_timeout(900)
    sec = pg.locator('#sheet-money'); sec.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    before = [x.inner_text() for x in sec.locator('.stat b').all()]
    pg.locator('#exp-rent-ntu').fill('900'); pg.locator('#inc-tax-ntu').fill('10'); pg.wait_for_timeout(300)
    after = [x.inner_text() for x in sec.locator('.stat b').all()]
    y = pg.evaluate("document.getElementById('sheet-money').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'm_sheet.png')); print('before', before); print('after ', after); print(logs[:3])
    b.close()
os.remove(out / '_test.html')
