#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check an English content file against its Thai original: same structure, same keys, same non-text values.

    python scripts/check_en.py labs/eth.json reqs/eth.json …        # paths relative to content/ (the EN file is content/en/<same path>)
    python scripts/check_en.py --all                                  # every file under content/en/

A value may differ only when it is a string that contained Thai in the original. URLs, ids, numbers, dates, booleans, nulls,
list lengths and key names must be identical. Leftover Thai in the EN file is reported as a warning.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TH = re.compile(r'[\u0E00-\u0E7F]')


def walk(a, b, path, errs, warns):
    if isinstance(a, dict):
        if not isinstance(b, dict): errs.append(f'{path}: object expected'); return
        if list(a.keys()) != list(b.keys()): errs.append(f'{path}: keys differ {sorted(set(a) ^ set(b))[:6]}')
        for k in a:
            if k in b: walk(a[k], b[k], f'{path}.{k}', errs, warns)
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b): errs.append(f'{path}: list length {len(a)} vs {len(b) if isinstance(b, list) else "?"}'); return
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f'{path}[{i}]', errs, warns)
    elif isinstance(a, str):
        if not isinstance(b, str): errs.append(f'{path}: string expected'); return
        if not TH.search(a) and a != b: errs.append(f'{path}: non-Thai value changed: {a[:40]!r} -> {b[:40]!r}')
        if TH.search(b): warns.append(f'{path}: Thai left: {b[:50]!r}')
        if TH.search(a) and not b.strip(): errs.append(f'{path}: translation is empty')
        if sorted(re.findall(r'\d[\d,.]*\d|\d', a)) != sorted(re.findall(r'\d[\d,.]*\d|\d', b)) and TH.search(a): warns.append(f'{path}: numbers differ')
    elif a != b: errs.append(f'{path}: value changed {a!r} -> {b!r}')


def main():
    args = sys.argv[1:]
    if args == ['--all']:
        args = [os.path.relpath(os.path.join(r, f), os.path.join(ROOT, 'content', 'en')).replace(chr(92), '/') for r, _, fs in os.walk(os.path.join(ROOT, 'content', 'en')) for f in fs if f.endswith('.json')]
    bad = 0
    for rel in args:
        th, en = os.path.join(ROOT, 'content', rel), os.path.join(ROOT, 'content', 'en', rel)
        if not os.path.exists(en): print(f'MISSING {rel}'); bad += 1; continue
        try: a, b = json.load(open(th, encoding='utf-8')), json.load(open(en, encoding='utf-8'))
        except Exception as e: print(f'UNREADABLE {rel}: {e}'); bad += 1; continue
        errs, warns = [], []; walk(a, b, '', errs, warns)
        print(f'{"FAIL" if errs else "OK  "} {rel}  errors {len(errs)}  warnings {len(warns)}')
        for e in errs[:8]: print('   E', e)
        for w in warns[:4]: print('   w', w)
        bad += bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main()
