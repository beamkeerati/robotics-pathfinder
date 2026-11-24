# -*- coding: utf-8 -*-
"""One-off (2026-11-24): add INSAIT, ENS-PSL and the InnoCORE postdoc tracks, checked on the official pages that day. Kept for provenance."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, 'content', 'institutes.json'); d = json.load(open(p, encoding='utf-8')); L = d['institutes']; by = {u['id']: u for u in L}
CHK = 'ตรวจจากเว็บทางการ 24 พ.ย. 2026'
S = lambda t, u: dict(title=t, url=u)


def put(u):
    if u['id'] in by: L[[x['id'] for x in L].index(u['id'])] = u
    else: L.append(u)


put(dict(id='insait', nm='INSAIT', full='INSAIT (Sofia University)', cc='BG', region='eu', city='โซเฟีย · บัลแกเรีย', lat=42.674, lon=23.33,
  kind='institute', site='insait.ai', rank='', group='ยุโรป',
  labs='Computer Vision & Robotics (Luc Van Gool · Danda Paudel) — robotics foundation models: VLA / World-Action-Models (SPEAR-1 open weights, AR-VLA RSS 2026, MotoVLA CoRL 2025), dexterous manipulation มือ 5 นิ้วสองแขน, เรียนจากวิดีโอ egocentric, imitation + RL · LADDER benchmark ร่วม NVIDIA · สปอนเซอร์ Toyota · ไม่มีระบุงาน legged/humanoid',
  tracks=dict(
    phd=dict(st='listed', pill='ในลิสต์ · PhD ทุนเต็ม rolling', fund='€39,684 gross/ปี', ielts='ไม่กำหนดขั้นต่ำ',
      ev=[CHK,
          'มี robotics จริง: หัวข้อ PhD ของกลุ่ม vision รวม Robotics (VLAs, manipulation, sim-to-real transfer, embodied perception) — เน้น manipulation ไม่ใช่ legged',
          'หลักสูตรสูงสุด 5 ปี: ช่วง I ไม่เกิน 2 ปี (กำหนดหัวข้อ + สอบต่อ graduate committee) + ช่วง II ไม่เกิน 3 ปี',
          'ทุนเต็ม €39,684 gross ต่อปี',
          'รับทั้งคนจบ ป.ตรี และ ป.โท (สาขา CS, data science, คณิต, ฟิสิกส์, สถิติ, electrical engineering) — ถ้าจบแค่ ป.ตรี จะเรียน ป.โท ให้จบในช่วง 2 ปีแรก โดยได้ทุนเต็ม',
          'ภาษา: ต้องใช้อังกฤษได้ดี แนบ TOEFL/Cambridge/IELTS ถ้ามี (ไม่ระบุคะแนนขั้นต่ำ) · ภาษาทำงานคืออังกฤษ',
          'รับแบบ rolling ไม่มี deadline · แจ้งผลภายใน 2 เดือน · มีสัมภาษณ์เทคนิคกับอาจารย์',
          'เอกสาร: CV, ใบปริญญา, transcript, motivation letter ไม่เกิน 2 หน้า A4, จดหมายแนะนำ 2 ฉบับ (optional), ผลภาษาอังกฤษ',
          'ปริญญาออกโดย INSAIT at Sofia University · ทำงาน on-site ที่โซเฟีย'],
      src=[S('INSAIT — PhD programme', 'https://insait.ai/phd/'), S('PhD — Computer Vision (opening)', 'https://vision.insait.ai/openings/phd-computer-vision/'),
           S('Robotics research topics', 'https://vision.insait.ai/research/topics/robotics/'), S('สมัคร PhD (Recruitee)', 'https://insait.recruitee.com/o/open-phd-positions-at-insait')]),
    postdoc=dict(st='listed', pill='ในลิสต์ · Postdoc rolling',
      ev=[CHK,
          'ตำแหน่ง Postdoc — Computer Vision (on-site โซเฟีย) มีสาย robotics: VLAs, manipulation, sim-to-real',
          'ต้องมี PhD สาขา CS, data science, คณิต, ฟิสิกส์, สถิติ หรือ electrical engineering — คนใกล้จบสมัครได้ แต่ต้องได้ปริญญาก่อนวันเริ่มงาน',
          'รับแบบ rolling · ตอบกลับภายใน 2 เดือน',
          'เอกสาร: หัวข้อที่สนใจ, research statement, CV, ใบปริญญา ตรี/โท/เอก, จดหมายรับรองอย่างน้อย 2 ฉบับ (PDF ภาษาอังกฤษ)',
          'เงินเดือน: หน้าเปิดรับไม่ได้ระบุ (หน้า postdoc หลักของ INSAIT อ่านไม่ได้ตอนตรวจ — ยังไม่ยืนยัน)'],
      src=[S('Postdoc — Computer Vision (opening)', 'https://vision.insait.ai/openings/postdoc-computer-vision/'), S('Postdoc at INSAIT', 'https://insait.ai/post-doc-at-insait/')]),
    intern=dict(st='listed', pill='ในลิสต์ · SURF (ยังไม่ยืนยันรายละเอียด)',
      ev=[CHK,
          'INSAIT มีโครงการ SURF — Summer Internships for Bachelor Students และ FAQ ของ PhD แนะนำให้นักศึกษา ป.ตรี สมัคร SURF',
          'ยังไม่ยืนยัน: วันรับสมัคร, stipend, และคนจบ ป.ตรี แล้วสมัครได้หรือไม่ (หน้า SURF อ่านไม่ได้ตอนตรวจ) — เปิดลิงก์ทางการเพื่อดูรอบปี 2027'],
      src=[S('SURF — Summer Internships', 'https://insait.ai/surf/')]),
    ug=dict(st='listed', pill='ในลิสต์ · EXPLORER (ยังไม่ยืนยันรายละเอียด)',
      ev=[CHK, 'มีหลักสูตร EXPLORER — AI and Deep Tech Bachelor Program อยู่ในเมนูเว็บ INSAIT', 'ยังไม่ได้ตรวจเนื้อหาหลักสูตร'],
      src=[S('EXPLORER Bachelor Program', 'https://explorer.insait.ai/')]),
    ms=dict(st='closed', pill='ไม่มี ป.โท แยก',
      ev=[CHK, 'INSAIT ไม่ได้ระบุว่ามีหลักสูตร ป.โท ของตัวเอง — ทางเข้าคือ PhD ที่รับคนจบ ป.ตรี แล้วเรียน ป.โท ให้จบใน 2 ปีแรกแบบได้ทุนเต็ม'],
      src=[S('INSAIT — PhD programme', 'https://insait.ai/phd/')]))))

put(dict(id='ens', nm='ENS-PSL', full='École normale supérieure – PSL', cc='FR', region='eu', city='ปารีส · ฝรั่งเศส', lat=48.8419, lon=2.3444,
  kind='institute', site='www.ens.psl.eu', rank='', group='ยุโรป',
  labs='สาขาที่ต้องเลือกใน International Selection สาย Sciences: Computing science (รวม Biology, Chemistry, Earth science, Mathematics, Physics, Cognitive sciences) — หน้าทางการไม่ได้กล่าวถึง robotics โดยตรง',
  tracks=dict(
    ms=dict(st='listed', pill='ในลิสต์ · International Selection 2027', deadline='2026-12-15', fund='€1,000/เดือน × 36 เดือน', ielts='ไม่กำหนด (Sciences)',
      ev=[CHK + ' (หน้าทางการอัปเดต 1 ต.ค. 2026)',
          'รับสมัคร 16 ต.ค. 2026 เวลา 14:00 ถึง 15 ธ.ค. 2026 เวลา 14:00 (เวลาปารีส) ผ่านแพลตฟอร์ม OnePSL30',
          'สาย Sciences: ประกาศ shortlist ตั้งแต่ 27 ม.ค. 2027 · สอบปากเปล่าทาง videoconference 3–19 มี.ค. 2027 · ผลรับเข้าตั้งแต่ 26 มี.ค. 2027',
          'ข้อจำกัดอายุ (Sciences): ต้องอายุต่ำกว่า 26 ปี ณ วันเปิดรับสมัคร',
          'ระดับการศึกษา (Sciences): เรียน ป.ตรี ที่มหาวิทยาลัยต่างประเทศมาแล้วอย่างน้อย 1 ปี และอย่างน้อย 2 ปี ณ วันเข้าเรียน — นักศึกษาเข้าในระดับ L3 หรือ M1',
          'คนที่จบ ป.ตรี แล้ว: หน้าทางการไม่ได้ระบุว่ารับหรือไม่รับ (ผู้อำนวยการอนุญาตพื้นหลังที่ไม่ตรงเกณฑ์ได้ "ในบางกรณี") — ควรอีเมลถามก่อนสมัคร',
          'ห้ามเคยสมัคร International Selection มาก่อน · ห้ามเรียนในฝรั่งเศสรวมเกิน 6 เดือนในปีที่สมัครและปีก่อนหน้า',
          'ทุน €1,000 ต่อเดือน 36 เดือน + ห้องพักพร้อมเฟอร์นิเจอร์ในแคมปัส ENS-PSL (ค่าเช่ายังไม่ประกาศ) · ค่าเล่าเรียนรัฐจ่าย แต่มีค่าลงทะเบียน',
          'ได้ปริญญาโท (M1+M2) และ Diplôme de l’ENS (72 ECTS) ภายใน 3 ปี · อัตราคัดเลือกราว 5–10%',
          'ภาษา (Sciences): ไม่มีระดับที่กำหนดอย่างเป็นทางการ · การสอนเป็นฝรั่งเศสหรืออังกฤษแล้วแต่ภาควิชา · ตอบสอบเป็นฝรั่งเศสหรืออังกฤษได้',
          'เอกสาร (Sciences): ใบจบ ม.ปลาย, transcript มหาวิทยาลัย, CV, cover letter 1–3 หน้า (ระบุภาควิชาที่เลือก), จดหมายแนะนำ 2–4 ฉบับ (ผู้เขียนต้องถูกเชิญผ่าน OnePSL30) · ห้ามใช้อีเมล @icloud.com',
          'การสอบ (Sciences): สอบปากเปล่าวิทยาศาสตร์ในสาขาที่เลือก (น้ำหนัก 6) + สัมภาษณ์ scientific culture และแรงจูงใจ (น้ำหนัก 3) ทั้งหมดทางออนไลน์',
          'ติดต่อ: concours.international@ens.psl.eu · โทร +33 1 44 32 28 60',
          'ข้อควรระวัง: หัวข้อปฏิทินบนหน้าเว็บพิมพ์ปีเป็น 2027 แต่เนื้อหาและ deadline ระบุ 15 ธ.ค. 2026'],
      src=[S('ENS-PSL — International selection', 'https://www.ens.psl.eu/en/node/1427'),
           S('FAQ about International selection', 'https://www.ens.psl.eu/en/academics/admissions/international-selection/faq-about-international-selection'),
           S('แพลตฟอร์มสมัคร OnePSL30', 'https://concoursens.candidature.onepsl30.fr/')]),
    ug=dict(st='listed', pill='International Selection รับเข้า L3 ได้', deadline='2026-12-15',
      ev=[CHK, 'International Selection เดียวกับระดับ ป.โท — ผู้ผ่านเข้าเรียนในระดับ L3 (ปี 3 ป.ตรี) หรือ M1 · ดูเงื่อนไขอายุและรายละเอียดที่แท็บ ป.โท'],
      src=[S('ENS-PSL — International selection', 'https://www.ens.psl.eu/en/node/1427')]))))

INNO = [CHK + ' — ข้อมูลรอบแรกจากข่าวประชาสัมพันธ์ มิ.ย. 2025',
        'InnoCORE Postdoctoral Fellowship: โครงการของกระทรวง Science and ICT (MSIT) ร่วมกับ KAIST, GIST, DGIST และ UNIST · เปิดตัว 16 มิ.ย. 2025 · งบราว USD 222 ล้านใน 5 ปี · เป้ารับ postdoc 400 คน ใน 8 research clusters ด้าน AI-convergent S&T',
        'เงินเดือนพื้นฐาน USD 66,000 ต่อปี (ตามข่าวปี 2025) + โอกาสทุนเพิ่มจากงานวิจัยและภาคอุตสาหกรรม · ประกาศของแล็บ KAIST แห่งหนึ่งระบุ KRW 90,000,000 ต่อปี — ตรวจตัวเลขกับกลุ่มที่สมัครอีกครั้ง',
        'คุณสมบัติ: ต้องมี PhD สาย STEM หรือกำลังจะจบ (รอบ 2025 กำหนดจบภายใน ส.ค. 2025) — ผู้จบ ป.โท ยังสมัครไม่ได้',
        'สมัครผ่าน innocore-jobfair.com · ติดต่อ innocore@kaist.ac.kr · มี job fair ต่างประเทศพร้อมสัมภาษณ์กับกลุ่มวิจัย',
        'ยังไม่ยืนยัน: รายชื่อกลุ่มวิจัยรอบ 2026 (ผลค้นกล่าวถึงกลุ่ม POLAR-AI — Physical-AI Operated Locomotion and Autonomous Robotics in Extreme Environments รับ 25 คน แต่เปิดต้นฉบับไม่ได้), deadline และรอบปี 2027']
INNO_SRC = [S('Korea Herald — InnoCORE launch (มิ.ย. 2025)', 'https://www.koreaherald.com/article/10510559'), S('InnoCORE job fair (เว็บทางการ)', 'https://www.innocore-jobfair.com'),
            S('Business Wire — InnoCORE 2026 (เม.ย. 2026)', 'https://www.businesswire.com/news/home/20260422655515/en/')]
for i in ('kaist', 'gist', 'dgist', 'unist'):
    by[i]['tracks']['postdoc'] = dict(st='listed', pill='ในลิสต์ · InnoCORE postdoc', fund='USD 66,000/ปี (ฐาน)', ev=INNO, src=INNO_SRC)
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

p = os.path.join(ROOT, 'content', 'routes.json'); r = json.load(open(p, encoding='utf-8'))
NEW = ('InnoCORE', 'ENS International Selection', 'INSAIT PhD Fellowship')
r['routes'] = [x for x in r['routes'] if x['nm'] not in NEW]
for x in r['routes']: x['levels'] = ['ms'] if x['nm'] in ('Chevening · Gates', 'DAAD EPOS') else ['ms', 'phd']
r['routes'] += [
  dict(nm='InnoCORE', cc='KR', st='route', pill='Postdoc · ต้องมี PhD', levels=['postdoc'], src=INNO_SRC[:2],
       note='ทุน postdoc ของรัฐบาลเกาหลีที่ KAIST · GIST · DGIST · UNIST — ฐาน USD 66,000/ปี (ข่าวปี 2025) · สมัครผ่าน innocore-jobfair.com'),
  dict(nm='ENS International Selection', cc='FR', st='route', pill='ปิดรับ 15 ธ.ค. 2026', levels=['ug', 'ms'], src=[S('ENS-PSL — International selection', 'https://www.ens.psl.eu/en/node/1427')],
       note='€1,000/เดือน 36 เดือน + ห้องพักในแคมปัส · อายุต่ำกว่า 26 ณ วันเปิดรับ · เข้า L3 หรือ M1 ที่ ENS-PSL ปารีส'),
  dict(nm='INSAIT PhD Fellowship', cc='BG', st='route', pill='Rolling', levels=['phd'], src=[S('INSAIT — PhD programme', 'https://insait.ai/phd/')],
       note='€39,684 gross/ปี สูงสุด 5 ปี · รับคนจบ ป.ตรี ได้ (เรียน ป.โท ในช่วง 2 ปีแรก)')]
json.dump(r, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(L), 'institutes;', len(r['routes']), 'routes')
