# -*- coding: utf-8 -*-
"""Read a stipend / salary out of free text: '3,000 SGD ต่อเดือน' -> {'amt': 3000.0, 'cur': 'SGD', 'per': 'month', 'mo': 3000.0}.
Used by build.py so the take-home calculator has numbers to start from; the page shows the original text beside every parsed value and
lets the viewer correct it. Returns None when the text has no amount with a known currency and period.

    python scripts/money.py "CHF 12,000 ต่อภาคเรียน"      # try a string
"""
import re, sys

CUR = [('SGD', r'SGD|S\$'), ('HKD', r'HKD|HK\$'), ('AUD', r'AUD|A\$'), ('CAD', r'CAD|C\$'), ('TWD', r'TWD|NT\$|NTD'), ('USD', r'USD|US\$|\$|ดอลลาร์สหรัฐ'),
       ('CHF', r'CHF|ฟรังก์'), ('EUR', r'EUR|€|ยูโร'), ('GBP', r'GBP|£|ปอนด์'), ('KRW', r'KRW|₩|원|วอน|won'), ('CNY', r'CNY|RMB|元|หยวน|yuan'),
       ('JPY', r'JPY|¥|เยน'), ('RUB', r'RUB|รูเบิล'), ('THB', r'THB|บาท|฿'), ('SEK', r'SEK'), ('DKK', r'DKK'), ('BGN', r'BGN')]
NUM = r'(\d[\d,]*(?:\.\d+)?)\s?(k|K|M|million|ล้าน|만|万)?(?![\d%])'
MULT = {'k': 1e3, 'K': 1e3, 'M': 1e6, 'million': 1e6, 'ล้าน': 1e6, '만': 1e4, '万': 1e4}
# a period only counts when it is attached to the amount ("/เดือน", "ต่อปี", "per month", "เดือนละ 3,000"), never a duration ("12 เดือน") or the word เงินเดือน
PER_AFTER = [('month', r'^\W{0,3}(?:(?:/|ต่อ|per\s|a\s|each\s)\s?(?:เดือน|month|mo\b)|monthly|/月|월)'),
             ('year', r'^\W{0,3}(?:(?:/|ต่อ|per\s|a\s|each\s)\s?(?:ปี|year|annum|yr\b)|annually|p\.a\.|/年|gross\s?/\s?ปี)'),
             ('semester', r'^\W{0,3}(?:(?:/|ต่อ|per\s|a\s|each\s)\s?(?:ภาคเรียน|ภาคการศึกษา|เทอม|semester|term\b))')]
PER_BEFORE = [('month', r'(?:เดือนละ|รายเดือน|monthly\s(?:stipend|allowance|salary)(?:\sof)?)\W{0,3}$'), ('year', r'(?:ปีละ|รายปี|annual\s(?:stipend|salary)(?:\sof)?)\W{0,3}$')]
SKIP_BEFORE = r'(?:ค่าธรรมเนียม|ค่าแรกเข้า|ค่าสมัคร|fee|research grant|โบนัส|bonus|deposit|มัดจำ|ค่าเล่าเรียน|ค่าเทอม|tuition)[^.;,]{0,24}$'
PER_MONTHS = {'month': 1, 'year': 12, 'semester': 6}


def parse_money(text):
    """First amount in the text that carries a known currency AND an attached period, skipping fees, bonuses and research grants."""
    t = str(text or '')
    hits = []
    for code, pat in CUR:
        for rx in (rf'(?:{pat})\s?{NUM}', rf'{NUM}\s?(?:{pat})'):
            for m in re.finditer(rx, t, flags=re.I if code in ('KRW', 'CNY') else 0):
                amt = float(m.group(1).replace(',', '')) * MULT.get(m.group(2) or '', 1)
                if amt > 0: hits.append((m.start(), m.end(), code, amt))
    for start, end, code, amt in sorted(hits):
        if code == 'USD' and re.search(r'(?:S|HK|A|C|NT)\$$', t[max(0, start - 2):start + 1] if t[start:start + 1] == '$' else ''): continue
        before = t[max(0, start - 34):start]
        if re.search(SKIP_BEFORE, before, flags=re.I): continue
        per = next((name for name, pat in PER_AFTER if re.search(pat, t[end:end + 26], flags=re.I)), None) or \
              next((name for name, pat in PER_BEFORE if re.search(pat, before, flags=re.I)), None)
        if per: return {'amt': amt, 'cur': code, 'per': per, 'mo': round(amt / PER_MONTHS[per], 2)}
    return None


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tests = sys.argv[1:] or ['3,000 SGD ต่อเดือน เพิ่มเป็น 3,500 SGD', 'CHF 12,000 ต่อภาคเรียน (ขึ้นเป็น CHF 13,500)', 'A$41,100 a year (2027 rate)', '€39,684 gross/ปี', 'USD 66,000/ปี (ฐาน)',
                             '3,000 หยวนต่อเดือน', 'เดือนละ 1.31M KRW', 'ทุนเต็มจำนวน', 'HK$28,700/month', '₩1,180,000 per month', 'AUD 38,310 per year', '1,500 CNY/mo stipend', 'GBP 22,780 per annum', 'PhD stipend 12 เดือน: $48,244 (ตั้งแต่ 1 Sep 2025)', "research grant S$250,000; เงินเดือน 'competitive'", 'จ่ายเฉพาะค่าธรรมเนียม €140 ต่อปี + €4,000 allowance', 'หน้า KU ระบุโบนัส KRW 100,000/เดือน', 'Student allowance 140,000 KRW/เดือน (M.S.)', 'เดือนละ 3,000 SGD']
    for x in tests: print(x, '->', parse_money(x))
