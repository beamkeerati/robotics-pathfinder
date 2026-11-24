import sys, os, pathlib, http.server, threading, functools
from playwright.sync_api import sync_playwright
out, shots = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out)))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_address[1]}/_test.html'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for name, w, h in (('g_desk', 1280, 900), ('g_phone', 400, 860)):
        pg = b.new_page(viewport={'width': w, 'height': h}); logs = []
        pg.on('console', lambda m: logs.append(m.text[:160]) if m.type == 'error' else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)[:200]))
        pg.add_init_script("try{localStorage.setItem('atlas:mapstyle', JSON.stringify('globe'))}catch(e){}")
        pg.goto(url); pg.wait_for_timeout(4500)
        el = pg.locator('.mappanel'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
        el.screenshot(path=str(shots / f'{name}_world.png'))
        print(name, 'canvas', pg.locator('.globe canvas').count(), 'pins shown', pg.evaluate("[...document.querySelectorAll('.gpin')].filter(e=>e.style.display!=='none').length"), logs[:3])
        pg.locator('.tab', has_text='เกาหลี').click(); pg.wait_for_timeout(2500)
        vis = pg.evaluate("[...document.querySelectorAll('.gpin')].filter(e=>e.style.display!=='none' && !e.classList.contains('dot')).map(e=>e.textContent)")
        tgt = pg.locator('.gpin', has_text='KAIST').first; tgt.click(force=True); pg.wait_for_timeout(2200)
        el.screenshot(path=str(shots / f'{name}_kr.png')); print('  kr pins', len(vis), 'popup', pg.locator('.mpop.on').count(), logs[:3])
        pg.close()
    b.close()
srv.shutdown(); os.remove(out / '_test.html')
