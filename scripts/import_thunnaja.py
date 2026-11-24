#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import scholarships from thunnaja.com (ทุนนะจ๊ะ) -> content/scholarships.json

    curl -sSL -A generic-client -o list.json https://thunnaja.com/api/scholarships-list     # the public list the site itself loads
    python scripts/import_thunnaja.py list.json

Only a hand-picked subset is kept (PICK below): open graduate / research-level awards whose host has robotics research.
`inst` = atlas institute ids the award applies to; `host` names a host that is not in the atlas yet. Only short facts are copied
(no descriptions); every entry links to the official page and credits thunnaja.com as where it was found.
Re-run when the user asks to refresh; review new ids by hand before adding them to PICK.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVEL = {'master': 'ms', 'phd': 'phd', 'postdoc': 'postdoc', 'research': 'intern', 'internship': 'intern', 'exchange': 'intern', 'bachelor': 'ug',
         'master_phd_combined': 'phd', 'bachelor_to_phd': 'phd', 'bachelor_master_combined': 'ms'}
# id: (atlas institute ids, host shown when not in the atlas, why it is here)
PICK = {
    295: (['monash'], '', 'ทุนวิจัยหลักของ Monash (ป.โทวิจัย / ป.เอก)'),
    174: (['kuleuven'], '', ''), 175: (['kuleuven'], '', 'เฉพาะผู้สมัครจากอาเซียน'),
    141: (['eth'], '', 'ทุนป.โทของ ETH'), 328: (['eth'], '', 'ฝึกวิจัยภาคฤดูร้อนที่ ETH'),
    304: (['tsinghua'], '', ''), 306: (['tsinghua'], '', ''),
    58: (['sjtu'], 'มหาวิทยาลัยในเซี่ยงไฮ้', 'ใช้ได้กับ SJTU'), 59: (['sjtu'], 'มหาวิทยาลัยในเซี่ยงไฮ้', 'ใช้ได้กับ SJTU'),
    61: (['hku', 'cityu'], 'มหาวิทยาลัยในฮ่องกง', 'ทุน ป.เอก ของรัฐบาลฮ่องกง ใช้ได้ทั้ง HKU และ CityU'),
212: (['ntu'], '', ''),
    222: (['ens'], '', ''), 180: (['kth'], 'มหาวิทยาลัยในสวีเดน', 'ต้องมีประสบการณ์ทำงานตามเกณฑ์ SI'),
    130: (['vistec'], '', ''),
    333: ([], 'University of British Columbia', 'มีกลุ่มวิจัยหุ่นยนต์ใน CS'),
    299: ([], 'Peking University', 'มีงานวิจัยหุ่นยนต์และ embodied AI'), 300: ([], 'Peking University', 'มีงานวิจัยหุ่นยนต์และ embodied AI'),
    347: ([], 'University of Chinese Academy of Sciences (UCAS)', 'ทุนรัฐบาลไทย มีข้อผูกพันชดใช้ทุน'),
    154: ([], 'Dalian University of Technology', ''), 155: ([], 'Dalian University of Technology', ''),
    257: ([], 'Bildungscampus Heilbronn (เยอรมนี)', 'สาย AI · ป.เอก / postdoc'),
    286: ([], 'Technical University of Denmark (DTU)', 'ยกเว้นค่าเรียน'), 172: ([], 'University of Southern Denmark (SDU)', 'SDU มีศูนย์หุ่นยนต์ที่ Odense'),
    69: ([], 'Erasmus Mundus EU4M (Mechatronic Engineering)', 'ป.โทร่วม สายเมคาทรอนิกส์/หุ่นยนต์'),
    341: ([], 'Erasmus Mundus IPCVai (Computer Vision)', 'ป.โทร่วม สาย computer vision'),
    276: ([], 'Université Paris-Saclay', 'ทุน Eiffel ผ่าน Paris-Saclay'), 137: ([], 'มหาวิทยาลัยในฝรั่งเศส', 'ทุน Eiffel — มหาวิทยาลัยเป็นผู้เสนอชื่อ'),
    138: ([], 'มหาวิทยาลัยในฝรั่งเศส', 'ทุน Eiffel — มหาวิทยาลัยเป็นผู้เสนอชื่อ'),
    331: ([], 'มหาวิทยาลัยในฝรั่งเศส', 'ทุนสถานทูตฝรั่งเศส'), 332: ([], 'มหาวิทยาลัยในฝรั่งเศส', 'ทุนสถานทูตฝรั่งเศส'),
    217: (['ucl'], '', ''), 77: (['oxford'], '', 'Oxford มี Oxford Robotics Institute'),
    34: (['sciencetokyo'], '', 'MEXT แบบมหาวิทยาลัยเสนอชื่อ'), 64: (['ritsumeikan'], '', 'MEXT แบบมหาวิทยาลัยเสนอชื่อ'),
    33: (['hokkaido'], '', 'MEXT แบบมหาวิทยาลัยเสนอชื่อ · หลักสูตร e3 สอนเป็นภาษาอังกฤษ'), 162: (['utokyo'], '', 'MEXT แบบมหาวิทยาลัยเสนอชื่อ (สายวิทยาศาสตร์)'),
    156: (['nagoya'], '', 'MEXT แบบมหาวิทยาลัยเสนอชื่อ (Data Science)'), 327: (['utokyo'], '', 'ทุน ADB-JSP — ตรวจสาขาที่รับก่อนสมัคร'),
    38: (['keio'], '', 'ทุน ADB-JSP ที่ Keio'),
    334: (['utokyo'], '', 'ฝึกวิจัยในแล็บของ UTokyo'), 285: (['utokyo'], '', 'ฝึกวิจัยภาคฤดูร้อน (Amgen Scholars)'), 310: (['kyoto'], '', 'ฝึกวิจัยภาคฤดูร้อน (Amgen Scholars)'),
    349: (['oist'], '', 'ฝึกวิจัย 2–6 เดือน'), 93: (['oist'], '', 'ฝึกวิจัย 2–6 เดือน (รอบ Spring 2027)'),
    149: (['utokyo', 'sciencetokyo', 'kyoto', 'osaka', 'tohoku', 'waseda', 'oist', 'nagoya', 'keio', 'hokkaido', 'ritsumeikan'], 'มหาวิทยาลัยในญี่ปุ่น', 'ทุน postdoc ของ JSPS ใช้ได้กับทุกมหาวิทยาลัยในญี่ปุ่น'),
    95: ([], 'Asian Institute of Technology (AIT)', ''), 96: ([], 'Asian Institute of Technology (AIT)', ''), 97: ([], 'Asian Institute of Technology (AIT)', ''),
    320: ([], 'มหาวิทยาลัยต่างประเทศ (ทุนรัฐบาลไทย)', 'ทุนกระทรวง อว. มีข้อผูกพันชดใช้ทุน'), 321: ([], 'มหาวิทยาลัยต่างประเทศ (ทุนรัฐบาลไทย)', 'ทุนกระทรวง อว. มีข้อผูกพันชดใช้ทุน'),
}


def main():
    rows = {r['id']: r for r in json.load(open(sys.argv[1], encoding='utf-8'))['scholarships']}
    out, missing = [], []
    for i, (inst, host, why) in PICK.items():
        r = rows.get(i)
        if not r: missing.append(i); continue
        link = (r.get('link') or '').split('&fbclid=')[0].split('?fbclid=')[0]
        cover = re.sub(r'\s+', ' ', r.get('amount_sub') or '').strip()
        out.append({'id': f'tn-{i}', 'title': r['title'].strip(), 'org': (r.get('org') or '').strip(), 'cc': (r.get('country_code') or '').upper(), 'country': r.get('country') or '',
                    'levels': sorted({LEVEL[l] for l in r.get('levels') or [] if l in LEVEL}), 'deadline': r.get('deadline') if r.get('deadline_type') == 'date' else '',
                    'deadline_type': r.get('deadline_type') or 'date', 'open': r.get('application_open_date') or '',
                    'amount': (r.get('amount') or '').strip(), 'cover': cover[:260] + ('…' if len(cover) > 260 else ''),
                    'ielts': r.get('min_ielts'), 'toefl': r.get('min_toefl'), 'age_max': r.get('max_age'), 'min_degree': r.get('min_degree') or '',
                    'slots': (r.get('slot_count') or '').strip(), 'fee': (r.get('application_fee') or '').strip(),
                    'link': link if link.startswith('https://') else '', 'inst': inst, 'host': host, 'why': why})
    out.sort(key=lambda s: (s['deadline'] or '9999', s['title']))
    json.dump({'source': {'title': 'ทุนนะจ๊ะ (thunnaja.com)', 'url': 'https://thunnaja.com/'}, 'imported': __import__('datetime').date.today().isoformat(),
               'total_on_source': len(rows), 'scholarships': out}, open(os.path.join(ROOT, 'content', 'scholarships.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(out)} scholarships kept of {len(rows)}; ids not on the source any more: {missing}')


if __name__ == '__main__':
    main()
