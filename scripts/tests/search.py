"""Search (v16): the top-bar box and its ranked result page — relevance, synonyms, Thai without spaces, spelling correction, navigation.
   python scripts/tests/search.py output <folder for screenshots> [-v]   (-v prints the top results of every query)"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
out, shots, verbose = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), '-v' in sys.argv
frag = (out / 'index.html').read_text(encoding='utf-8')
(out / '_test.html').write_text('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + frag + '</body></html>', encoding='utf-8')
url = (out / '_test.html').resolve().as_uri(); bad = []
# query -> (kind expected first or None, text that must be in one of the first `within` titles/meta, within)
CASES = [
    ('Clarendon Scholarship 2027', 'fund', 'Clarendon', 1), ('ทุน Clarendon Scholarship 2027', 'fund', 'Clarendon', 1), ('clarendn', 'fund', 'Clarendon', 1), ('ทุนClarendon', 'fund', 'Clarendon', 1),
    ('oxford', 'inst', 'University of Oxford', 1), ('oxfrod', 'inst', 'University of Oxford', 1), ('kaist', 'inst', 'KAIST', 1), ('ไคสต์', 'inst', 'KAIST', 1), ('eth zurich', 'inst', 'ETH', 1), ('โตเกียว', 'inst', 'Tokyo', 3),
    ('standford', 'inst', 'Stanford', 1), ('mit', 'inst', 'Massachusetts', 1), ('tokyo tech', 'inst', 'Science Tokyo', 1),
    ('legged', 'lab', '', 1), ('legged eth', 'lab', 'ETH', 1), ('eth', 'inst', 'ETH', 1), ('oxford clarendon', 'fund', 'Clarendon', 1), ('hae-won park', 'lab', 'KAIST', 1), ('RSL', 'lab', 'ETH', 1), ('humanoid korea', 'lab', 'KR', 3), ('หุ่นยนต์เดิน', 'lab', '', 1), ('reinforcement learning', 'lab', '', 1), ('แล็บ humanoid ญี่ปุ่น', 'lab', '', 1),
    ('ทุน ป.เอก ญี่ปุ่น', 'fund', 'JP', 3), ('ทุนป.เอกญี่ปุ่น', 'fund', 'JP', 3), ('phd scholarship japan', 'fund', 'JP', 3), ('MEXT', 'fund', 'MEXT', 1), ('gks seoultech', 'fund', 'GKS-G) ที่ SeoulTech', 1), ('ทุน ป.โท seoultech', 'fund', 'SEOULTECH', 1), ('ทุนรัฐบาลเกาหลี', 'fund', 'KR', 3), ('GKS', 'fund', '', 5),
    ('ทุน oxford', 'fund', 'OXFORD', 1), ('ielts 6.5', None, 'IELTS', 5), ('เกณฑ์ kaist ป.เอก', 'req', 'KAIST', 1), ('เดดไลน์ทุน', 'fund', 'ปิดรับ', 1), ('ทุน', 'fund', '', 1), ('deadline', None, 'ปิดรับ', 1),
    ('boston dynamics', 'inst', 'Boston Dynamics', 1), ('hyundai', 'inst', 'Hyundai', 2), ('samsung', 'inst', 'Samsung', 2), ('ซัมซุง', 'inst', 'Samsung', 2), ('lg innotek', 'inst', 'LG Innotek', 1), ('kist', 'inst', 'Korea Institute of Science', 1), ('rainbow robotics', 'inst', 'Rainbow', 1), ('humanoid kist', 'lab', 'KIST', 1), ('ฝึกงาน หุ่นยนต์ เกาหลี', None, 'KR', 5), ('marie curie', 'fund', 'MSCA', 1), ('quadruped', 'lab', '', 1), ('ทุนเต็มจำนวน สิงคโปร์', 'fund', 'SG', 3),
]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); logs = []; miss = set()
    def page(lang, level, w=1366, h=950):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('console', lambda m: logs.append(m.text) if m.type == 'error' and '404' not in m.text else None); pg.on('response', lambda r: miss.add(r.url) if r.status == 404 else None); pg.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)))
        pg.add_init_script("try{localStorage.setItem('atlas:level', JSON.stringify('%s')); localStorage.setItem('atlas:lang', JSON.stringify('%s')); localStorage.setItem('atlas:hview', JSON.stringify('inst'))}catch(e){}" % (level, lang))
        pg.goto(url); pg.wait_for_timeout(2000); return pg
    def find(pg, q): pg.fill('#q-input', q); pg.wait_for_timeout(350)
    def rows(pg, n=6): return pg.evaluate("n => [...document.querySelectorAll('.rs > .sr')].slice(0, n).map(r => [r.dataset.type, r.querySelector('.rt').innerText.replace(/ [→▾▴]$/, ''), r.querySelector('.rmeta').innerText.replace(/\\n/g, ' '), (r.querySelector('.rsn') || {}).innerText || ''])", n)
    pg = page('th', 'phd')
    print('home: cards', pg.locator('.card').count(), '| search box', pg.locator('#q-input').count(), '| old boxes', pg.locator('#find-input, #kw-input').count())
    if pg.locator('#find-input, #kw-input').count(): bad.append('an old box is still on the home page')
    t0 = pg.evaluate("performance.now()"); find(pg, 'legged'); print('first query (builds the index) took ~%d ms incl. 350 ms wait' % (pg.evaluate("performance.now()") - t0))
    for q, kind, must, within in CASES:
        find(pg, q); rs = rows(pg); n = pg.locator('.sechead .n').inner_text().split(' ')[0]
        ok = bool(rs) and (kind is None or rs[0][0] == kind) and (not must or any(must.lower() in ' '.join(r[1:]).lower() for r in rs[:within]))
        if not ok: bad.append((q, rs[:3]))
        if verbose or not ok:
            print(('ok   ' if ok else 'FAIL ') + f'{q!r} -> {n} results' + (' | ' + pg.locator('#q-fixed').inner_text() if pg.locator('#q-fixed').count() else ''))
            for r in rs[:4]: print('        ', r[0].ljust(5), r[1][:70], '·', r[2][:80])
    find(pg, 'zzqqxx'); print('nonsense:', pg.locator('.rs > .sr').count(), 'rows, empty box', pg.locator('#q-none').count())
    if pg.locator('.rs > .sr').count() or not pg.locator('#q-none').count(): bad.append('nonsense query')
    find(pg, 'clarendon xyzzyq'); print('one unknown word:', [x[1] for x in rows(pg, 2)], '|', pg.locator('#q-missing').inner_text() if pg.locator('#q-missing').count() else 'no note')
    if not pg.locator('#q-missing').count(): bad.append('missing-word note')
    find(pg, 'Clarendon Scholarship 2027'); pg.screenshot(path=str(shots / 's_results.png'))
    print('marks', pg.locator('.rs mark').count(), '| snippet:', pg.locator('.rs .rsn').first.inner_text()[:110])
    pg.locator('.rs > .sr .rt').first.click(); pg.wait_for_timeout(400); print('award opens in place:', pg.locator('.rfull .lab').count()); pg.screenshot(path=str(shots / 's_open.png'))
    if not pg.locator('.rfull .lab').count(): bad.append('award did not expand')
    find(pg, 'oxford'); pg.locator('.rs > .sr .rt').first.click(); pg.wait_for_timeout(700); crumb = pg.locator('.crumbs button').first.inner_text()
    print('institute result -> sheet:', pg.locator('.sheet-head h1').inner_text(), '| crumb:', crumb, '| topic box on sheet:', pg.locator('#kw-input').count())
    if 'Oxford' not in pg.locator('.sheet-head h1').inner_text() or 'ผลการค้นหา' not in crumb or not pg.locator('#kw-input').count(): bad.append('sheet navigation')
    pg.locator('.crumbs button').first.click(); pg.wait_for_timeout(500); print('back to results:', pg.locator('.rs > .sr').count(), '| box still says', pg.input_value('#q-input'))
    if not pg.locator('.rs > .sr').count(): bad.append('back to results')
    pg.goto(url + '#u-kaist'); pg.wait_for_timeout(700); find(pg, 'humanoid'); pg.wait_for_timeout(300); print('typing on a sheet shows results:', pg.locator('.rs > .sr').count())
    if not pg.locator('.rs > .sr').count(): bad.append('typing on a sheet')
    pg.locator('.kwchips .chipb').first.click(); pg.wait_for_timeout(350); print('chip sets the query:', pg.input_value('#q-input'), pg.locator('.rs > .sr').count())
    pg.locator('.qx').click(); pg.wait_for_timeout(500); print('cleared -> home cards', pg.locator('.card').count(), 'map', pg.locator('.mappanel').count())
    if not pg.locator('.card').count(): bad.append('clear')
    pg.close(); pg = page('en', 'phd'); find(pg, 'PhD scholarship Japan'); pg.wait_for_timeout(600); rs = rows(pg); pg.screenshot(path=str(shots / 's_results_en.png'))
    thai = pg.evaluate("(() => { const w = document.createTreeWalker(document.querySelector('.srch'), NodeFilter.SHOW_TEXT), o = []; let n; while ((n = w.nextNode())) if (/[\\u0E00-\\u0E7F]/.test(n.data)) o.push(n.data.trim().slice(0, 60)); return o; })()")
    print('EN:', [(r[0], r[1][:40]) for r in rs[:3]], '| thai text left on the result page:', thai[:6])
    if not rs or rs[0][0] != 'fund': bad.append(('en', rs[:2]))
    for w in (390, 360, 820, 2560):
        pg.close(); pg = page('th', 'phd', w, 800 if w < 2000 else 1440); find(pg, 'ทุน ป.เอก ญี่ปุ่น'); ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"); pg.screenshot(path=str(shots / f's_results_{w}.png'))
        print(w, 'overflow', ov, 'rows', pg.locator('.rs > .sr').count());
        if ov > 0: bad.append(('overflow', w))
    b.close()
os.remove(out / '_test.html')
print('console errors', logs[:5], '| 404 (not counted):', sorted(miss)[:2]); print('FAILED ' + str(bad) if bad or logs else 'search: ok'); sys.exit(1 if bad or logs else 0)
