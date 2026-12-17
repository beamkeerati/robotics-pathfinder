#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the atlas site: content/*.json + content/logos/ + source/map/land50.json + scripts/app/app.html -> output/

    python scripts/build.py            # validate content, write the site
    python scripts/build.py --check    # validate only

Output (same pattern as KMU_Korean's practice site: one app shell + data files, no bundler):
    index.html  the app shell (copy of scripts/app/app.html; publish THIS file's source, scripts/app/app.html)
    vendor.js   Preact + Signals + htm (UMD)
    data.js     window.ATLAS = {institutes, routes, routepins, built}
    map.js      window.ATLAS_MAP = {w, h, land, grat, pj, views, earth, osm}   (Natural Earth projection, land path; earth = terrain
                images from build_earth.py, osm = OpenStreetMap base images from build_osm.py)
    logos.js    window.ATLAS_LOGOS = {id: dataURI}
"""
import base64, datetime, json, math, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from money import parse_money  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT, OUT, APP = os.path.join(ROOT, 'content'), os.path.join(ROOT, 'output'), os.path.join(ROOT, 'scripts', 'app')
LEVELS = ['ug', 'intern', 'ms', 'phd', 'postdoc', 'job']
STATES = ['home', 'won', 'active', 'submitted', 'listed', 'closed']
REGIONS = ['kr', 'jp', 'cn', 'sea', 'eu', 'na', 'oc', 'other']
MIME = {'svg': 'image/svg+xml', 'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp'}
W = 2000.0


# ---------------------------------------------------------------- validation (the schema lives in docs/SPEC_data.md)
LANG = 'th'          # 'en' -> cp() prefers content/en/<same path> (written per docs/BRIEF_translate.md) and falls back to the Thai file


def cp(*parts):
    if LANG != 'th':
        p = os.path.join(CONTENT, LANG, *parts)
        if os.path.exists(p): return p
    return os.path.join(CONTENT, *parts)


def validate(data, routes):
    errs, seen = [], set()
    for i, u in enumerate(data.get('institutes', [])):
        tag = u.get('id', f'#{i}')
        for k in ('id', 'nm', 'full', 'cc', 'region', 'city', 'lat', 'lon', 'kind', 'site', 'tracks'):
            if k not in u: errs.append(f'{tag}: missing "{k}"')
        if u.get('id') in seen: errs.append(f'{tag}: duplicate id')
        seen.add(u.get('id'))
        if not str(u.get('id', '')).replace('-', '').isalnum() or str(u.get('id', '')) != str(u.get('id', '')).lower():
            errs.append(f'{tag}: id must be lowercase letters, digits, hyphens (it becomes the #u-<id> link)')
        if u.get('region') not in REGIONS: errs.append(f'{tag}: region {u.get("region")!r} not in {REGIONS}')
        if u.get('kind') not in ('home', 'institute', 'company', 'lab'): errs.append(f'{tag}: kind {u.get("kind")!r}')
        if '/' in str(u.get('site', '')) or ' ' in str(u.get('site', '')): errs.append(f'{tag}: site = bare domain, no scheme or path')
        for lv, t in (u.get('tracks') or {}).items():
            if lv not in LEVELS: errs.append(f'{tag}: track {lv!r} not in {LEVELS}')
            if t.get('st') not in STATES: errs.append(f'{tag}.{lv}: st {t.get("st")!r} not in {STATES}')
            if not isinstance(t.get('ev', []), list): errs.append(f'{tag}.{lv}: ev must be a list')
            for s in t.get('src', []):
                if not str(s.get('url', '')).startswith('https://'): errs.append(f'{tag}.{lv}: src url must be https://')
    for r in routes.get('routes', []):
        for lv in r.get('levels', []):
            if lv not in LEVELS: errs.append(f'route {r.get("nm")}: level {lv!r}')
    return errs


# ---------------------------------------------------------------- labs: content/labs/<institute id>.json (schema + research rules: docs/BRIEF_labs.md)
FIELDS = ['legged', 'humanoid', 'rl', 'control', 'planning', 'slam', 'manipulation', 'perception', 'aerial', 'soft', 'hri', 'field', 'driving', 'medical', 'other']
FIT = {'high': 0, 'medium': 1, 'low': 2}


def _https(u):
    return u if isinstance(u, str) and u.startswith('https://') and ' ' not in u else ''


def _web(u):
    """A lab's own site may still be plain http; this is build-time content we wrote, so both schemes are kept."""
    return u if isinstance(u, str) and u.startswith(('https://', 'http://')) and ' ' not in u else ''


def _src(lst):
    return [{'title': str(s.get('title') or s.get('url')), 'url': s['url']} for s in (lst or []) if isinstance(s, dict) and _https(s.get('url'))]


def load_labs(by):
    """Attach each institute's lab file as u['labset']; anything malformed is dropped with a message instead of reaching the page."""
    d, n = os.path.join(CONTENT, 'labs'), 0
    if not os.path.isdir(d): return 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.json'): continue
        try: lj = json.load(open(cp('labs', fn), encoding='utf-8'))
        except Exception as e:
            print(f'  labs/{fn}: unreadable ({e})'); continue
        u = by.get(lj.get('inst') or fn[:-5])
        if not u:
            print(f'  labs/{fn}: no institute with that id'); continue
        labs, seen = [], set()
        for i, l in enumerate(lj.get('labs') or []):
            if not isinstance(l, dict) or not l.get('name'): continue
            lid = ''.join(c for c in str(l.get('id') or f'lab{i}').lower() if c.isalnum() or c == '-') or f'lab{i}'
            if lid in seen: lid += str(i)
            seen.add(lid)
            s = lambda k: str(l.get(k) or '').strip()
            labs.append({'id': lid, 'name': s('name'), 'pi': s('pi'), 'dept': s('dept'), 'url': _web(l.get('url')),
                         'fields': [f for f in (l.get('fields') or []) if f in FIELDS], 'fit': l.get('fit') if l.get('fit') in FIT else 'low',
                         'focus': s('focus'), 'members': s('members'), 'members_n': l.get('members_n') if isinstance(l.get('members_n'), int) else None,
                         'intl': s('intl'), 'alumni': s('alumni'), 'join': s('join'), 'levels': [x for x in (l.get('levels') or []) if x in LEVELS],
                         'recent': [str(x) for x in (l.get('recent') or [])][:3], 'src': _src(l.get('src')), 'unverified': [str(x) for x in (l.get('unverified') or [])]})
        labs.sort(key=lambda l: FIT[l['fit']])
        dr = lj.get('directory') if isinstance(lj.get('directory'), dict) else {}
        u['labset'] = {'checked': str(lj.get('checked') or ''), 'directory': {'title': str(dr.get('title') or ''), 'url': _https(dr.get('url'))},
                       'labs': labs, 'funding': [str(x) for x in (lj.get('funding') or [])], 'funding_src': _src(lj.get('funding_src')), 'notes': str(lj.get('notes') or '')}
        n += len(labs)
    return n


# ---------------------------------------------------------------- requirements + scholarships per institute: content/reqs/<id>.json (docs/BRIEF_reqs.md)
def _iso(d):
    try: return datetime.date.fromisoformat(str(d)).isoformat()
    except Exception: return ''


def _strs(v, n=12):
    return [str(x).strip() for x in (v if isinstance(v, list) else [v] if v else []) if str(x).strip()][:n]


def load_reqs(by):
    d, n = os.path.join(CONTENT, 'reqs'), 0
    if not os.path.isdir(d): return 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.json'): continue
        try: rj = json.load(open(cp('reqs', fn), encoding='utf-8'))
        except Exception as e:
            print(f'  reqs/{fn}: unreadable ({e})'); continue
        u = by.get(rj.get('inst') or fn[:-5])
        if not u:
            print(f'  reqs/{fn}: no institute with that id'); continue
        lv = {}
        for k, v in (rj.get('levels') or {}).items():
            if k not in LEVELS or not isinstance(v, dict): continue
            lv[k] = {'programmes': str(v.get('programmes') or '').strip(), 'language': _strs(v.get('language')), 'academic': _strs(v.get('academic')),
                     'special': _strs(v.get('special')), 'docs': _strs(v.get('docs')), 'fees': str(v.get('fees') or '').strip(), 'how': str(v.get('how') or '').strip(),
                     'deadlines': [{'label': str(x.get('label') or ''), 'date': _iso(x.get('date')), 'note': str(x.get('note') or '')}
                                   for x in (v.get('deadlines') or []) if isinstance(x, dict)][:8], 'src': _src(v.get('src'))}
            pay = v.get('pay')                                     # published wage range, a starting income for the savings calculator
            if isinstance(pay, dict) and _num(pay.get('low')) and pay.get('cur') and pay.get('per') in ('hour', 'day', 'month', 'year'):
                lv[k]['pay'] = {'low': _num(pay['low']), 'high': _num(pay.get('high')) or _num(pay['low']), 'cur': str(pay['cur']).upper(), 'per': pay['per']}
        sch = []
        for s in rj.get('scholarships') or []:
            if not isinstance(s, dict) or not s.get('name'): continue
            g = lambda k: str(s.get(k) or '').strip()
            sch.append({'name': g('name'), 'levels': [x for x in (s.get('levels') or []) if x in LEVELS], 'amount': g('amount'), 'covers': g('covers'),
                        'eligibility': g('eligibility'), 'special': g('special'), 'deadline': _iso(s.get('deadline')), 'deadline_note': g('deadline_note'), 'url': _https(s.get('url')), 'src': _src(s.get('src')),
                        'money': parse_money(g('amount')) or parse_money(g('covers'))})
        u['reqs'] = {'checked': str(rj.get('checked') or ''), 'levels': lv, 'scholarships': sch, 'unverified': _strs(rj.get('unverified'), 20)}
        n += 1
    return n


# ---------------------------------------------------------------- living costs + take-home: content/living/<id>.json (docs/BRIEF_living.md)
CATS = ['rent', 'food', 'transport', 'insurance', 'phone', 'other']


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 else None


def load_living(by):
    d, n = os.path.join(CONTENT, 'living'), 0
    if not os.path.isdir(d): return 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.json'): continue
        try: lj = json.load(open(cp('living', fn), encoding='utf-8'))
        except Exception as e:
            print(f'  living/{fn}: unreadable ({e})'); continue
        u = by.get(lj.get('inst') or fn[:-5])
        if not u or not lj.get('currency'): continue
        mo = {}
        for c in CATS:
            x = (lj.get('monthly') or {}).get(c)
            if isinstance(x, dict) and (_num(x.get('low')) is not None or _num(x.get('high')) is not None):
                lo, hi = _num(x.get('low')), _num(x.get('high'))
                mo[c] = {'low': lo if lo is not None else hi, 'high': hi if hi is not None else lo, 'note': str(x.get('note') or '')}
        tx = lj.get('tax') if isinstance(lj.get('tax'), dict) else {}
        u['living'] = {'checked': str(lj.get('checked') or ''), 'city': str(lj.get('city') or ''), 'cur': str(lj['currency']).upper(), 'monthly': mo,
                       'official_total': str(lj.get('official_total') or ''), 'official': bool(lj.get('official')),
                       'tax': {'stipend_taxed': tx.get('stipend_taxed') if isinstance(tx.get('stipend_taxed'), bool) else None, 'pct': _num(tx.get('salary_deduction_pct')), 'note': str(tx.get('note') or '')},
                       'one_off': [{'label': str(o.get('label') or ''), 'amount': _num(o.get('amount')), 'cur': str(o.get('currency') or lj['currency']).upper()} for o in (lj.get('one_off') or []) if isinstance(o, dict) and _num(o.get('amount'))][:6],
                       'src': _src(lj.get('src')), 'unverified': _strs(lj.get('unverified'), 10)}
        n += 1
    return n


# ---------------------------------------------------------------- how competitive: content/comp/<id>.json (docs/BRIEF_comp.md)
def load_comp(by):
    d, n = os.path.join(CONTENT, 'comp'), 0
    if not os.path.isdir(d): return 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.json'): continue
        try: cj = json.load(open(cp('comp', fn), encoding='utf-8'))
        except Exception as e:
            print(f'  comp/{fn}: unreadable ({e})'); continue
        u = by.get(cj.get('inst') or fn[:-5])
        if not u: continue
        items = []
        for x in cj.get('items') or []:
            if not isinstance(x, dict) or not x.get('value'): continue
            sr = _src([x.get('src')] if isinstance(x.get('src'), dict) else x.get('src'))
            if not sr: continue                                   # a figure without a readable source never reaches the page
            items.append({'level': x.get('level') if x.get('level') in LEVELS else '', 'what': str(x.get('what') or '').strip(), 'value': str(x['value']).strip(),
                          'year': str(x.get('year') or '').strip(), 'official': bool(x.get('official')), 'note': str(x.get('note') or '').strip(), 'src': sr[0]})
        u['comp'] = {'checked': str(cj.get('checked') or ''), 'items': items[:12], 'signals': _strs(cj.get('signals'), 8), 'read': str(cj.get('read') or '').strip(),
                     'unverified': _strs(cj.get('unverified'), 12)}
        n += 1
    return n


# ---------------------------------------------------------------- map (Natural Earth projection; identical maths in app.html prj())
def nraw(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    p2 = p * p; p4 = p2 * p2
    return (l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))),
            p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))))


XMIN, XMAX = nraw(-180, 0)[0], nraw(180, 0)[0]
YMAX, YMIN = nraw(0, 84)[1], nraw(0, -58)[1]
S = W / (XMAX - XMIN)
H = (YMAX - YMIN) * S


def prj(lon, lat):
    x, y = nraw(lon, lat)
    return ((x - XMIN) * S, (YMAX - y) * S)


def build_land():
    gj = json.load(open(os.path.join(ROOT, 'source', 'map', 'land50.json'), encoding='utf-8'))
    parts = []
    for feat in gj['features']:
        geom = feat['geometry']
        polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        for poly in polys:
            for ring in poly:
                if all(pt[1] < -59.5 for pt in ring): continue          # Antarctica
                pts, last = [], None
                for lon, lat in ring:
                    x, y = prj(lon, max(lat, -58.0))
                    if last and (x - last[0]) ** 2 + (y - last[1]) ** 2 < 0.09 ** 2: continue
                    pts.append((x, y)); last = (x, y)
                if len(pts) < 4: continue
                area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
                if abs(area) / 2 < 1.2: continue
                parts.append('M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z')
    return ''.join(parts)


def build_grat():
    parts = []
    for lon in range(-180, 181, 30):
        parts.append('M' + 'L'.join('%.1f %.1f' % prj(lon, lat) for lat in range(-58, 85, 2)))
    for lat in range(-45, 76, 15):
        parts.append('M' + 'L'.join('%.1f %.1f' % prj(lon, lat) for lon in range(-180, 181, 2)))
    return ''.join(parts)


# cross-institution funding shown under "ทุน": verified programmes (routes_eu.json) + the few hand-noted routes with no institute entry of their own.
# The other hand-noted routes (GKS, CSC, HRH, InnoCORE, ENS, INSAIT …) are dropped here because each institute's reqs file lists them.
NOTED = {'Fulbright': 'US', 'Chevening · Gates': 'GB', 'DAAD EPOS': 'DE', 'MOE · ICDF': 'TW'}
PROG_INST = [('robotx', ['eth']), ('eth ai', ['eth']), ('imprs', ['mpiis']), ('learning systems', ['mpiis', 'eth']), ('cls', ['mpiis', 'eth']), ('epfl', ['epfl']), ('wasp', ['kth']),
             ('drim', ['iit']), ('phd-ai', ['iit']), ('aniti', ['laas']), ('cdt', ['oxford', 'edinburgh', 'ucl', 'bristol', 'cambridge'])]


def programmes(routes, ids):
    out = []
    for r in routes:
        if r.get('_prog'):
            inst = next((v for k, v in PROG_INST if k in r['nm'].lower()), [])
            out.append({'name': r['nm'], 'cc': r.get('cc') or 'EU', 'levels': r.get('levels', []), 'pill': r.get('pill', ''), 'note': r.get('note', ''),
                        'deadline': r.get('deadline', ''), 'src': r.get('src', []), 'inst': [i for i in inst if i in ids], 'noted': False})
        elif r['nm'] in NOTED:
            out.append({'name': r['nm'], 'cc': NOTED[r['nm']], 'levels': r.get('levels', []), 'pill': 'Noted by hand' if LANG == 'en' else 'จดไว้จากโน้ต', 'note': r.get('note', ''), 'deadline': '', 'src': [], 'inst': [], 'noted': True})
    return out


def _gj(name):
    return json.load(open(os.path.join(ROOT, 'source', 'map', name + '.geojson'), encoding='utf-8'))['features']


def _line(coords, close=False, tol=0.12):
    pts, last = [], None
    for lon, lat in coords:
        if lat < -58 or lat > 84: continue
        x, y = prj(lon, lat)
        if last and (x - last[0]) ** 2 + (y - last[1]) ** 2 < tol * tol: continue
        pts.append((x, y)); last = (x, y)
    if len(pts) < (3 if close else 2): return ''
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ('Z' if close else '')


def build_overlays():
    """Borders, big lakes, main rivers, the sheet outline and country labels (Natural Earth 50m vectors in source/map/)."""
    borders = ''.join(_line(c) for f in _gj('ne_50m_admin_0_boundary_lines_land')
                      for c in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'LineString' else f['geometry']['coordinates']))
    lakes = ''
    for f in _gj('ne_50m_lakes'):
        if (f['properties'].get('scalerank') or 9) > 2: continue
        g = f['geometry']
        for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            lakes += _line(poly[0], True, 0.08)
    rivers = ''
    for f in _gj('ne_50m_rivers_lake_centerlines'):
        g = f['geometry']
        if (f['properties'].get('scalerank') or 9) > 4 or not g: continue
        for c in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']): rivers += _line(c)
    edge = ([prj(180, la) for la in range(-58, 85, 2)] + [prj(lo, 84) for lo in range(180, -181, -4)] +
            [prj(-180, la) for la in range(84, -59, -2)] + [prj(lo, -58) for lo in range(-180, 181, 4)])
    outline = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in edge) + 'Z'
    labels = []
    for f in _gj('ne_50m_admin_0_countries'):
        pr = f['properties']
        if pr.get('LABEL_X') is None or not (-58 < pr['LABEL_Y'] < 84): continue
        x, y = prj(pr['LABEL_X'], pr['LABEL_Y'])
        labels.append([pr.get('NAME') or pr.get('ADMIN'), round(x, 1), round(y, 1), int(pr.get('LABELRANK') or 6)])
    labels.sort(key=lambda l: l[3])
    cities = []
    cj = os.path.join(ROOT, 'source', 'map', 'ne_50m_populated_places_simple.geojson')
    if os.path.exists(cj):
        for f in _gj('ne_50m_populated_places_simple'):
            pr = f['properties']; lon, lat = f['geometry']['coordinates'][:2]
            if not (-58 < lat < 84) or (pr.get('scalerank') or 9) > 4: continue
            x, y = prj(lon, lat)
            cities.append([pr.get('name') or pr.get('nameascii'), round(x, 1), round(y, 1), int(pr.get('scalerank') or 4), 1 if pr.get('adm0cap') else 0])
        cities.sort(key=lambda c: c[3])
    return {'borders': borders, 'lakes': lakes, 'rivers': rivers, 'outline': outline, 'labels': labels, 'cities': cities}


def box_view(lon1, lon2, lat1, lat2, pad=0.05):
    xs, ys = [], []
    for i in range(25):
        for lo, la in ((lon1 + (lon2 - lon1) * i / 24, lat1), (lon1 + (lon2 - lon1) * i / 24, lat2),
                       (lon1, lat1 + (lat2 - lat1) * i / 24), (lon2, lat1 + (lat2 - lat1) * i / 24)):
            x, y = prj(lo, la); xs.append(x); ys.append(y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pw, ph = (x1 - x0) * pad, (y1 - y0) * pad
    return [round(x0 - pw, 1), round(y0 - ph, 1), round(x1 - x0 + 2 * pw, 1), round(y1 - y0 + 2 * ph, 1)]


VIEWS = {'world': [0, 0, round(W, 1), round(H, 1)], 'kr': box_view(123.6, 131.4, 32.6, 39.9), 'jp': box_view(126.0, 147.0, 25.0, 46.0), 'cn': box_view(98.5, 133.5, 16.0, 49.5),
         'sea': box_view(94.0, 112.0, -5.0, 16.5), 'eu': box_view(-13.0, 47.0, 41.0, 67.0), 'na': box_view(-128.0, -66.0, 24.0, 52.0),
         'oc': box_view(110.0, 180.0, -48.0, -8.0)}


def by_id(th, en, key):
    """English rows matched to the Thai list by `key`; a row with no translation stays Thai."""
    m = {x.get(key): x for x in en if isinstance(x, dict)}
    return [dict(x, **{k: v for k, v in m[x.get(key)].items() if k in x}) if x.get(key) in m else x for x in th]


def gather(lang, quiet=False):
    global LANG
    LANG = lang
    say = (lambda *a: None) if quiet else print
    data = json.load(open(os.path.join(CONTENT, 'institutes.json'), encoding='utf-8'))
    routes = json.load(open(os.path.join(CONTENT, 'routes.json'), encoding='utf-8'))
    if lang != 'th':
        ld = lambda fn: json.load(open(cp(fn), encoding='utf-8'))
        data['institutes'] = by_id(data['institutes'], ld('institutes.json').get('institutes', []), 'id')
        en_r = ld('routes.json').get('routes', [])
        if len(en_r) == len(routes['routes']): routes['routes'] = [dict(a, **{k: v for k, v in b.items() if k in a and k != 'nm'}) for a, b in zip(routes['routes'], en_r)]
    for extra in ('routes_eu.json',):                      # cross-institution funded programmes written by a research agent
        ep = os.path.join(CONTENT, extra)
        if not os.path.exists(ep): continue
        have = {r['nm'] for r in routes['routes']}
        rows = json.load(open(ep, encoding='utf-8')).get('routes', [])
        if lang != 'th':
            en_rows = json.load(open(cp(extra), encoding='utf-8')).get('routes', [])
            if len(en_rows) == len(rows): rows = [dict(b, nm=a.get('nm')) for a, b in zip(rows, en_rows)]
        for r in rows:
            if not r.get('nm') or r['nm'] in have: continue
            routes['routes'].append({'nm': str(r['nm']), 'cc': str(r.get('cc') or 'EU'), 'st': 'route', 'pill': str(r.get('pill') or 'โครงการทุน'),
                                     'levels': [x for x in (r.get('levels') or []) if x in LEVELS], 'note': str(r.get('note') or ''),
                                     'deadline': _iso(r.get('deadline')), 'src': _src(r.get('src')), '_prog': True})
    errs = validate(data, routes)
    if errs:
        print(f'{len(errs)} problem(s) [{lang}]:'); [print('  -', e) for e in errs]; sys.exit(1)
    say(f'content OK: {len(data["institutes"])} institutes, {len(routes["routes"])} routes')
    nlabs = load_labs({u['id']: u for u in data['institutes']})
    say(f'labs: {nlabs} in {sum(1 for u in data["institutes"] if u.get("labset"))} institutes')
    say(f'requirements: {load_reqs({u["id"]: u for u in data["institutes"]})} institutes')
    say(f'competitiveness: {load_comp({u["id"]: u for u in data["institutes"]})} institutes')
    say(f'living costs: {load_living({u["id"]: u for u in data["institutes"]})} institutes')
    opt = lambda fn, d: json.load(open(cp(fn), encoding='utf-8')) if os.path.exists(cp(fn)) else d
    tho = lambda fn, d: json.load(open(os.path.join(CONTENT, fn), encoding='utf-8')) if os.path.exists(os.path.join(CONTENT, fn)) else d
    sch = tho('scholarships.json', {'scholarships': []})
    man = tho('scholarships_manual.json', {'scholarships': []})          # funder-direct awards entered by hand (e.g. princess-it.org)
    if lang != 'th':
        sch['scholarships'] = by_id(sch['scholarships'], opt('scholarships.json', {}).get('scholarships', []), 'id')
        man['scholarships'] = by_id(man['scholarships'], opt('scholarships_manual.json', {}).get('scholarships', []), 'id')
    sch['scholarships'] = [dict({'ielts': None, 'toefl': None, 'age_max': None, 'min_degree': ''}, **x) for x in man['scholarships']] + sch['scholarships']
    ids = {u['id'] for u in data['institutes']}
    for x in sch['scholarships']:
        x['inst'] = [i for i in x.get('inst', []) if i in ids]
        x['money'] = parse_money(x.get('amount')) or parse_money(x.get('cover'))
    say(f'scholarships: {len(sch["scholarships"])}')
    out = {'institutes': data['institutes'], 'programmes': programmes(routes['routes'], ids), 'routepins': [],
            'scholarships': sch['scholarships'], 'sch_source': sch.get('source'), 'sch_imported': sch.get('imported'),
            'sch_total': sch.get('total_on_source'), 'profile': opt('profile.json', None), 'rates': tho('rates.json', None),
            'built': datetime.date.today().isoformat()}
    LANG = 'th'
    return out


def same_money(th, en):
    """Amounts are parsed from the Thai text only, so both languages always calculate with the same numbers."""
    for a, b in zip(th['scholarships'], en['scholarships']): b['money'] = a['money']
    eb = {u['id']: u for u in en['institutes']}
    for u in th['institutes']:
        v = eb.get(u['id'])
        if not v or not u.get('reqs') or not v.get('reqs'): continue
        for k, l in u['reqs']['levels'].items():
            if l.get('pay') and k in v['reqs']['levels']: v['reqs']['levels'][k]['pay'] = l['pay']
        A, B = u['reqs']['scholarships'], v['reqs']['scholarships']
        if len(A) != len(B):
            print(f'  en/reqs/{u["id"]}.json: {len(B)} scholarships vs {len(A)} in Thai — using the Thai list'); v['reqs']['scholarships'] = A; continue
        for a, b in zip(A, B): b['money'] = a['money']


def main():
    th = gather('th')
    data = {'institutes': th['institutes']}
    if '--check' in sys.argv: return
    os.makedirs(OUT, exist_ok=True)
    logos = {}
    for fn in sorted(os.listdir(os.path.join(CONTENT, 'logos'))):
        stem, ext = fn.rsplit('.', 1)
        logos[stem] = f'data:{MIME[ext.lower()]};base64,' + base64.b64encode(open(os.path.join(CONTENT, 'logos', fn), 'rb').read()).decode()
    missing = [u['id'] for u in data['institutes'] if u['id'] not in logos]
    if missing: print('no logo (the site draws initials instead):', ', '.join(missing))
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    with open(os.path.join(OUT, 'data.js'), 'w', encoding='utf-8') as f:
        f.write('window.ATLAS = ' + js(th) + ';\n')
    en = gather('en', quiet=True); same_money(th, en)
    en['ui'] = json.load(open(os.path.join(CONTENT, 'ui_en.json'), encoding='utf-8'))
    with open(os.path.join(OUT, 'data_en.js'), 'w', encoding='utf-8') as f:
        f.write('window.ATLAS_EN = ' + js(en) + ';\n')
    thai = re.compile('[\u0E00-\u0E7F]')
    left = sum(1 for _ in thai.finditer(js(dict(en, ui=None))))
    print(f'english data: {left} Thai characters left untranslated')
    with open(os.path.join(OUT, 'map.js'), 'w', encoding='utf-8') as f:
        m = {'w': W, 'h': round(H, 1), 'land': build_land(), 'grat': build_grat(),
             'pj': {'S': round(S, 6), 'xmin': round(XMIN, 6), 'ymax': round(YMAX, 6)}, 'views': VIEWS}
        m.update(build_overlays())
        ej = os.path.join(CONTENT, 'map', 'earth.json')
        if os.path.exists(ej): m['earth'] = json.load(open(ej))
        oj = os.path.join(CONTENT, 'map', 'osm.json')                 # scripts/build_osm.py
        if os.path.exists(oj): m['osm'] = json.load(open(oj, encoding='utf-8'))
        md = os.path.join(CONTENT, 'map')                                 # globe styles whose texture exists (app.html hides the rest)
        m['globes'] = sorted({fn.split('_')[1] for fn in os.listdir(md) if fn.startswith('globe_') and fn.endswith(('_8k.webp', '_4k.webp'))}) if os.path.isdir(md) else []
        f.write('window.ATLAS_MAP = ' + js(m) + ';\n')
    mapdir = os.path.join(CONTENT, 'map')
    imgs = sorted(fn for fn in os.listdir(mapdir) if fn.endswith(('.webp', '.js')) and fn != 'globe.webp') if os.path.isdir(mapdir) else []   # globe.webp = the old single texture
    for fn in imgs: shutil.copyfile(os.path.join(mapdir, fn), os.path.join(OUT, fn))
    with open(os.path.join(OUT, 'logos.js'), 'w', encoding='utf-8') as f:
        f.write('window.ATLAS_LOGOS = ' + js(logos) + ';\n')
    shutil.copyfile(os.path.join(APP, 'vendor.js'), os.path.join(OUT, 'vendor.js'))
    shutil.copyfile(os.path.join(APP, 'app.html'), os.path.join(OUT, 'index.html'))
    osm = [fn for fn in imgs if fn.startswith(('osm_', 'gp_'))]
    for fn in ['index.html', 'vendor.js', 'data.js', 'data_en.js', 'map.js', 'logos.js'] + [fn for fn in imgs if fn not in osm]:
        print(f'  {fn:11s} {os.path.getsize(os.path.join(OUT, fn)) / 1024:8.0f} KB')
    if osm: print(f'  osm_*/gp_*  {sum(os.path.getsize(os.path.join(OUT, fn)) for fn in osm) / 1024:8.0f} KB in {len(osm)} images (OpenStreetMap flat map + globe patches, loaded by zoom)')


if __name__ == '__main__':
    main()
