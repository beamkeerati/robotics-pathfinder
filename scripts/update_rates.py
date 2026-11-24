#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch exchange rates -> content/rates.json as "THB per 1 unit of currency". Run before a build when the user wants fresh rates.

    python scripts/update_rates.py

Sources tried in order (free, no key): open.er-api.com, then api.frankfurter.app (ECB reference rates). The page lets the viewer edit any rate.
"""
import datetime, json, os, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANT = ['USD', 'EUR', 'GBP', 'CHF', 'KRW', 'CNY', 'HKD', 'SGD', 'AUD', 'JPY', 'SEK', 'DKK', 'RUB', 'BGN', 'CAD', 'TWD']


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-client'}), timeout=40))


def main():
    out = None
    try:
        d = get('https://open.er-api.com/v6/latest/THB')
        if d.get('result') == 'success':
            out = {'date': d.get('time_last_update_utc', '')[5:16].strip(), 'source': {'title': 'open.er-api.com', 'url': 'https://www.exchangerate-api.com/'},
                   'thb_per': {c: round(1 / d['rates'][c], 6) for c in WANT if d['rates'].get(c)}}
    except Exception as e: print('er-api failed:', e)
    if not out:
        d = get('https://api.frankfurter.app/latest?from=THB')
        out = {'date': d['date'], 'source': {'title': 'Frankfurter (ECB reference rates)', 'url': 'https://www.frankfurter.app/'}, 'thb_per': {c: round(1 / d['rates'][c], 6) for c in WANT if d['rates'].get(c)}}
    out['thb_per']['THB'] = 1
    out['fetched'] = datetime.date.today().isoformat()
    json.dump(out, open(os.path.join(ROOT, 'content', 'rates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out['date'], out['source']['title'], {k: round(v, 4) for k, v in out['thb_per'].items()})


if __name__ == '__main__':
    main()
