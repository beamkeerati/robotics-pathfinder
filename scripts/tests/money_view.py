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
    pg.screenshot(path=str(shots / 'm_view.png')); disp = pg.evaluate("getComputedStyle(document.querySelector('.mtbl th.r')).display")
    print('money rows', pg.locator('.mtbl tbody tr:not(.grp)').count(), 'groups', pg.locator('.mtbl tr.grp').count(), 'number cells', disp, logs[:3])
    assert disp == 'table-cell', 'number columns are not table cells (a stray .r rule?)'
    pg.goto(url + '#u-ntu'); pg.wait_for_timeout(900)
    sec = pg.locator('#sheet-money'); sec.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    before = [x.inner_text() for x in sec.locator('.stat b').all()]
    pg.locator('#exp-rent-ntu').fill('900'); pg.locator('#inc-tax-ntu').fill('10'); pg.wait_for_timeout(300)
    after = [x.inner_text() for x in sec.locator('.stat b').all()]
    y = pg.evaluate("document.getElementById('sheet-money').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'm_sheet.png')); print('before', before); print('after ', after); print(logs[:3])
    # hourly / daily pay (SRA: 48-63 USD an hour in the posting), checked in the original currency
    pg.evaluate("localStorage.setItem('atlas:level', '\"intern\"'); localStorage.setItem('atlas:dcur', '\"orig\"')")
    pg.add_init_script("localStorage.setItem('atlas:level', '\"intern\"')"); pg.goto(url + '#u-sra'); pg.reload(); pg.wait_for_timeout(1200); sec = pg.locator('#sheet-money')
    gross = lambda: sec.locator('.stat b').first.inner_text().replace(',', '').replace('US', '').strip('$')
    per = sec.locator('select[aria-label="ช่วงเวลา"]'); print('SRA default:', per.input_value(), pg.input_value('#inc-amt-sra'), '->', gross()); assert per.input_value() == 'hour' and gross() == '8320'      # 48 x 40 x 52 / 12
    pg.fill('#inc-d-sra', '4'); pg.wait_for_timeout(150); assert gross() == '6656', gross()
    pg.fill('#inc-d-sra', '5'); pg.fill('#inc-amt-sra', ''); pg.locator('#inc-amt-sra').press_sequentially('48.5'); pg.wait_for_timeout(150); assert pg.input_value('#inc-amt-sra') == '48.5' and gross() == '8407', gross()
    per.select_option('day'); pg.fill('#inc-amt-sra', '300'); pg.wait_for_timeout(150); assert gross() == '6500', gross()
    per.select_option('month'); pg.wait_for_timeout(150); assert gross() == '300' and not pg.locator('#inc-h-sra').count()
    sec.locator('#inc-src-sra').select_option(index=1); pg.wait_for_timeout(150); assert gross() == '10920', gross()                                                                                        # 63 an hour
    y = pg.evaluate("document.getElementById('sheet-money').getBoundingClientRect().top + window.scrollY"); pg.evaluate(f"window.scrollTo(0, {y} - 130)"); pg.wait_for_timeout(300); pg.screenshot(path=str(shots / 'm_hour.png'))
    pg.set_viewport_size({'width': 360, 'height': 800}); pg.wait_for_timeout(300); pg.locator('#inc-h-sra').scroll_into_view_if_needed(); pg.screenshot(path=str(shots / 'm_hour_360.png'))
    assert pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") == 0; print('hour / day pay: ok', [x for x in logs if '404' not in x][:3])
    b.close()
os.remove(out / '_test.html')
