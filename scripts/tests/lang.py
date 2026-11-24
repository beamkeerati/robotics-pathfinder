import sys, os, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
out, shots = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
CSP = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline' file: https://cdn.jsdelivr.net https://cdnjs.cloudflare.com https://unpkg.com; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src file: data: blob:; connect-src 'none'\">"
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8>' + CSP + '<meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri()
THAI = "(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), o = []; let n; while ((n = w.nextNode())) { const p = n.parentNode; if (p.nodeName === 'SCRIPT' || p.nodeName === 'STYLE') continue; if (/[\\u0E00-\\u0E7F]/.test(n.data) && p.getClientRects().length) o.push(n.data.trim().slice(0, 90)); } return o; })()"
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); logs = []
    def page(lang, w=1366, h=950):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('console', lambda m: logs.append(lang + ' ' + m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append(lang + ' PAGEERROR ' + str(e)))
        pg.add_init_script("try{localStorage.setItem('atlas:level', JSON.stringify('phd')); localStorage.setItem('atlas:lang', JSON.stringify('%s'))}catch(e){}" % lang)
        return pg
    pg = page('th'); pg.goto(url + '#u-cmu'); pg.wait_for_timeout(2500)
    sec = pg.locator('#sheet-money'); sec.scroll_into_view_if_needed()
    print('TH cmu stats', [x.inner_text() for x in sec.locator('.stat b').all()], '|', sec.locator('.sechead .n').inner_text()[-60:])
    pg.goto(url + '#u-ntu'); pg.wait_for_timeout(900); sec = pg.locator('#sheet-money'); sec.scroll_into_view_if_needed()
    for i in range(3):
        sec.locator('.sechead .segs button').nth(i).click(); pg.wait_for_timeout(200)
        print('TH ntu', i, [x.inner_text() for x in sec.locator('.stat b').all()])
    y = pg.evaluate("document.getElementById('sheet-money').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'l_money_th.png'))
    pg.goto(url); pg.wait_for_timeout(800); pg.locator('.vtab').nth(4).click(); pg.wait_for_timeout(500)
    print('TH money view row', pg.locator('.tbl tbody tr').first.inner_text().replace('\n', ' | ')[:200])
    pg.close()
    pg = page('en'); pg.goto(url); pg.wait_for_timeout(2500)
    pg.screenshot(path=str(shots / 'l_home_en.png'))
    left = pg.evaluate(THAI); print('EN home thai left', len(left)); [print('   ', x) for x in left[:40]]
    for i in range(1, 5):
        pg.locator('.vtab').nth(i).click(); pg.wait_for_timeout(600)
        left = pg.evaluate(THAI); print('EN tab', i, 'thai left', len(left)); [print('   ', x) for x in sorted(set(left))[:25]]
        y = pg.evaluate("document.getElementById('browse').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(shots / f'l_tab{i}_en.png'))
    for u in ('eth', 'kookmin'):
        pg.goto(url + '#u-' + u); pg.wait_for_timeout(1200)
        left = pg.evaluate(THAI); print('EN sheet', u, 'thai left', len(left)); [print('   ', x) for x in sorted(set(left))[:40]]
        pg.screenshot(path=str(shots / f'l_sheet_{u}_en.png'), full_page=True)
    pg.close()
    pg = page('en', 390, 800); pg.goto(url); pg.wait_for_timeout(2000)
    print('phone overflow', pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")); pg.screenshot(path=str(shots / 'l_phone_en.png'))
    pg.close()
    print('errors', logs[:8])
    b.close()
os.remove(out / '_test.html')
