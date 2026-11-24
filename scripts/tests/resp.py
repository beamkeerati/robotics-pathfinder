import sys, os, pathlib, http.server, threading
from playwright.sync_api import sync_playwright
out, shots = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); only = sys.argv[3:] 
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(out), **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_address[1]}/_test.html'
DEV = [('2k', 2560, 1440, 1), ('fhd', 1920, 1080, 1), ('laptop', 1366, 768, 1), ('ipadL', 1180, 820, 2), ('ipadP', 820, 1180, 2), ('phone', 390, 844, 3), ('small', 360, 740, 3)]
CHECK = """() => { const vw = document.documentElement.clientWidth, bad = [];
  document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > vw + 2 || r.left < -2)) { let p = e, clipped = false; while (p && p !== document.body) { const cs = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(cs.overflowX) && p !== e) { clipped = true; break; } p = p.parentElement; }
      if (!clipped && !e.closest('svg') && !e.closest('.gov')) bad.push((e.className && e.className.toString().slice(0, 30) || e.tagName) + ':' + Math.round(r.right - vw)); } });
  const small = [...document.querySelectorAll('button, a.btn, select, input')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.height < 30; }).map(e => (e.className || e.tagName).toString().slice(0, 18) + ':' + Math.round(e.getBoundingClientRect().height));
  return { vw, sw: document.documentElement.scrollWidth, bad: [...new Set(bad)].slice(0, 8), small: [...new Set(small)].slice(0, 8), wrap: Math.round(document.querySelector('.wrap').getBoundingClientRect().width) }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for name, w, h, dpr in DEV:
        if only and name not in only: continue
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, has_touch=dpr > 1); pg = ctx.new_page(); logs = []
        pg.on('pageerror', lambda e: logs.append(str(e)[:120]))
        pg.goto(url); pg.wait_for_timeout(1500); pg.screenshot(path=str(shots / f'r_{name}_home.png'))
        res = {'home': pg.evaluate(CHECK)}
        for i, v in enumerate(['inst', 'labs', 'funds', 'dates', 'money']):
            pg.locator('.vtab').nth(i).click(); pg.wait_for_timeout(350)
            if v == 'inst': pg.locator('.segs button', has_text='ตารางเทียบ').click(); pg.wait_for_timeout(250)
            res[v] = pg.evaluate(CHECK)
            if v in ('inst', 'money'):
                y = pg.evaluate("document.getElementById('browse').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 20)"); pg.wait_for_timeout(250); pg.screenshot(path=str(shots / f'r_{name}_{v}.png'))
        pg.goto(url + '#u-ntu'); pg.wait_for_timeout(900); res['sheet'] = pg.evaluate(CHECK); pg.screenshot(path=str(shots / f'r_{name}_sheet.png'))
        y = pg.evaluate("document.getElementById('sheet-money').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 20)"); pg.wait_for_timeout(250); pg.screenshot(path=str(shots / f'r_{name}_money2.png'))
        print(f'== {name} {w}x{h} wrap={res["home"]["wrap"]}', logs[:2])
        for k, r in res.items():
            if r['sw'] > r['vw'] + 1 or r['bad']: print(f'   {k}: scrollW {r["sw"]} vs {r["vw"]} overflow:', r['bad'])
        sm = sorted({x for r in res.values() for x in r['small']})
        if dpr > 1 and sm: print('   small controls:', sm[:12])
        ctx.close()
    b.close()
srv.shutdown(); os.remove(out / '_test.html')
