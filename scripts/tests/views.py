import sys, os, pathlib
from playwright.sync_api import sync_playwright
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1280, 'height': 1000}); logs = []
    pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
    pg.goto(url); pg.wait_for_timeout(1200)
    tabs = pg.locator('.vtab')
    for i, name in enumerate(['inst', 'labs', 'funds', 'dates']):
        tabs.nth(i).click(); pg.wait_for_timeout(500)
        if name == 'inst': pg.locator('.segs button', has_text='ตารางเทียบ').click(); pg.wait_for_timeout(300)
        if name == 'funds': pg.locator('.segs button', has_text='ตามสถาบัน').click(); pg.wait_for_timeout(300)
        y = pg.evaluate("document.getElementById('browse').getBoundingClientRect().top + window.scrollY")
        pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(shots / f'v_{name}.png'))
        print(name, 'labs', pg.locator('.lab').count(), 'rows', pg.locator('.tbl tbody tr').count(), 'drow', pg.locator('.drow').count(), 'overflow', pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"), logs[:3])
    pg.goto(url + '#u-eth'); pg.wait_for_timeout(900); print('sheet funds', pg.locator('#sheet-funds .lab').count(), 'comp', pg.locator('#sheet-comp').count(), logs[:3])
    b.close()
os.remove(out / '_test.html')
