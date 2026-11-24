# -*- coding: utf-8 -*-
"""One-off: turn the v1 generator's Python dicts (mapsite/gen.py) into content/*.json + content/logos/. Kept for provenance."""
import json, os, shutil, sys, collections
src, root = sys.argv[1], os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = open(os.path.join(src, 'gen.py'), encoding='utf-8').read()
files_part = code[code.index('FILES = {'):code.index('LOGO = {}')]
data_part = code[code.index('# ---------- data ----------'):code.index('# ---------- pins JSON ----------')]
tail = code[code.index('routepins = ['):code.index('# ---------- cards HTML')]
ns = {'LOGO': collections.defaultdict(str)}
exec(files_part + data_part + tail, ns)
SITE = dict(kmutt='www.kmutt.ac.th', kookmin='www.kookmin.ac.kr', sjtu='www.sjtu.edu.cn', skoltech='www.skoltech.ru', xjtu='www.xjtu.edu.cn',
  dgist='www.dgist.ac.kr', postech='www.postech.ac.kr', vistec='www.vistec.ac.th', snu='www.snu.ac.kr', koreauniv='www.korea.edu',
  kaist='www.kaist.ac.kr', skku='www.skku.edu', gist='www.gist.ac.kr', unist='www.unist.ac.kr', pnu='www.pusan.ac.kr',
  seoultech='www.seoultech.ac.kr', tsinghua='www.tsinghua.edu.cn', zju='www.zju.edu.cn', hit='www.hit.edu.cn', hku='www.hku.hk',
  cityu='www.cityu.edu.hk', ntu='www.ntu.edu.sg', nus='www.nus.edu.sg', astar='www.a-star.edu.sg', eth='ethz.ch', epfl='www.epfl.ch',
  kuleuven='www.kuleuven.be', kth='www.kth.se')
REGION = dict(TH='sea', SG='sea', KR='kr', CN='cn', HK='cn', RU='eu', EU='eu')
CC = dict(eth='CH', epfl='CH', kuleuven='BE', kth='SE')
out = [dict(id='kmutt', nm='KMUTT', full="King Mongkut's University of Technology Thonburi", cc='TH', region='sea', city='กรุงเทพฯ · ไทย',
            lat=13.6513, lon=100.4964, kind='home', site=SITE['kmutt'], rank='', labs='', group='home',
            tracks=dict(ug=dict(st='home', pill='ฐานปัจจุบัน · จบ ป.ตรี วิศวกรรม', ev=['ฐานปัจจุบัน (ป.ตรี วิศวกรรม)'])))]
for a in ns['APPLIED']:
    out.append(dict(id=a['id'], nm=a['nm'], full=a['full'], cc=a['cc'], region=REGION[a['cc']], city=a['city'], lat=a['lat'], lon=a['lon'],
        kind='institute', site=SITE[a['id']], rank='' if a['rank'] == '–' else a['rank'], labs='', group='applied',
        tracks=dict(ms=dict(st=a['st'], pill=a['pill'], ielts=a['ielts'], fund='' if a['schol'] == '–' else a['schol'], ev=a['ev']))))
for g in ns['LISTED_GROUPS']:
    for it in g['items']:
        ms = dict(st='listed', pill='ในลิสต์', ielts='' if it['ielts'] == '–' else it['ielts'], fund=it.get('fund', ''), ev=[it['note']] if it['note'] else [])
        out.append(dict(id=it['id'], nm=it['nm'], full=it['full'], cc=CC.get(it['id'], g['cc']), region=REGION[g['cc']], city=it['city'],
            lat=it['lat'], lon=it['lon'], kind='institute', site=SITE[it['id']], rank='' if it['rank'] == '–' else it['rank'],
            labs=it.get('lab', ''), group=g['name'], gnote=g['gnote'], tracks=dict(ms=ms)))
routes = [dict(nm=r['nm'], cc=r['cc'], st=r['pill'][0], pill=r['pill'][1], note=r['note'], levels=['ms']) for r in ns['ROUTES']]
strip = lambda d: {k: v for k, v in d.items() if k != 'tip'}
w = lambda n, o: json.dump(o, open(os.path.join(root, 'content', n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
w('institutes.json', dict(institutes=out)); w('routes.json', dict(routes=routes, routepins=[strip(x) for x in ns['routepins']]))
for k, fn in ns['FILES'].items():
    shutil.copyfile(os.path.join(src, 'assets', fn), os.path.join(root, 'content', 'logos', k + '.' + fn.rsplit('.', 1)[-1]))
print(len(out), 'institutes', len(routes), 'routes', len(ns['FILES']), 'logos')
