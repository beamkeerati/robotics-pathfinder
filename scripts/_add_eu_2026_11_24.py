# -*- coding: utf-8 -*-
"""One-off (2026-11-24): add 13 European institutes with funded doctoral positions and legged/locomotion work. Kept for provenance."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, 'content', 'institutes.json'); d = json.load(open(p, encoding='utf-8')); L = d['institutes']; have = {u['id'] for u in L}
NEW = [
 ('mpiis', 'MPI-IS', 'Max Planck Institute for Intelligent Systems', 'DE', 'ชตุทท์การ์ท / ทือบิงเงิน · เยอรมนี', 48.7494, 9.1054, 'is.mpg.de', 'lab'),
 ('iit', 'IIT', 'Istituto Italiano di Tecnologia', 'IT', 'เจนัว · อิตาลี', 44.4750, 8.9070, 'www.iit.it', 'lab'),
 ('dlr', 'DLR RMC', 'DLR Robotics and Mechatronics Center', 'DE', 'โอเบอร์พฟาฟเฟนโฮเฟน (ใกล้มิวนิก) · เยอรมนี', 48.0850, 11.2800, 'www.dlr.de', 'lab'),
 ('kit', 'KIT', 'Karlsruhe Institute of Technology', 'DE', 'คาร์ลสรูเออ · เยอรมนี', 49.0119, 8.4170, 'www.kit.edu', 'institute'),
 ('tuda', 'TU DARMSTADT', 'Technical University of Darmstadt', 'DE', 'ดาร์มชตัดท์ · เยอรมนี', 49.8770, 8.6560, 'www.tu-darmstadt.de', 'institute'),
 ('tum', 'TUM', 'Technical University of Munich', 'DE', 'มิวนิก · เยอรมนี', 48.2650, 11.6710, 'www.tum.de', 'institute'),
 ('bonn', 'BONN', 'University of Bonn', 'DE', 'บอนน์ · เยอรมนี', 50.7270, 7.0860, 'www.uni-bonn.de', 'institute'),
 ('dfki', 'DFKI RIC', 'DFKI Robotics Innovation Center', 'DE', 'เบรเมิน · เยอรมนี', 53.1100, 8.8550, 'robotik.dfki-bremen.de', 'lab'),
 ('laas', 'LAAS-CNRS', 'LAAS-CNRS', 'FR', 'ตูลูส · ฝรั่งเศส', 43.5630, 1.4770, 'www.laas.fr', 'lab'),
 ('oxford', 'OXFORD', 'University of Oxford', 'GB', 'ออกซ์ฟอร์ด · สหราชอาณาจักร', 51.7600, -1.2620, 'www.ox.ac.uk', 'institute'),
 ('edinburgh', 'EDINBURGH', 'University of Edinburgh', 'GB', 'เอดินบะระ · สหราชอาณาจักร', 55.9220, -3.1720, 'www.ed.ac.uk', 'institute'),
 ('ucl', 'UCL', 'University College London', 'GB', 'ลอนดอน · สหราชอาณาจักร', 51.5246, -0.1340, 'www.ucl.ac.uk', 'institute'),
 ('tudelft', 'TU DELFT', 'Delft University of Technology', 'NL', 'เดลฟต์ · เนเธอร์แลนด์', 52.0000, 4.3720, 'www.tudelft.nl', 'institute'),
]
for i, nm, full, cc, city, lat, lon, site, kind in NEW:
    if i in have: continue
    L.append(dict(id=i, nm=nm, full=full, cc=cc, region='eu', city=city, lat=lat, lon=lon, kind=kind, site=site, rank='', labs='', group='ยุโรป',
      tracks=dict(phd=dict(st='listed', pill='ในลิสต์ · ตำแหน่ง ป.เอก มีเงินเดือน/ทุน',
        ev=['เพิ่มเมื่อ 24 พ.ย. 2026 ตามคำขอ: สถาบันในยุโรปที่มีตำแหน่ง ป.เอก แบบได้ทุนหรือเงินเดือน และมีงาน legged / humanoid locomotion — รายละเอียดอยู่ในส่วนเกณฑ์ ทุน และแล็บของหน้านี้']))))
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(L), 'institutes')
