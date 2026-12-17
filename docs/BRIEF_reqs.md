# BRIEF — admission requirements + scholarships per institute (written 2026-11-24)

You are researching, for a Thai robotics student, what each institute REQUIRES at each level and every scholarship he could use there.
Write one JSON file per institute: `content/reqs/<institute id>.json` (UTF-8) in the robotics-pathfinder project folder named in your task.
Work only from official pages you can read today (admission guides, graduate school pages, scholarship pages, department pages).
**Never invent** a score, date, amount, rule or URL. What you cannot find = leave the field empty and add a line to `unverified`.

## The student
Keerati "Beam": Thai citizen, B.Eng. robotics (KMUTT, 2026). Now a GKS scholar at Kookmin University, Seoul: Korean language year
Sep 2026 – Aug 2027, then master's Sep 2027 – Aug 2029 (legged robots, RL, control). So the levels he will actually use next are
**PhD (entry autumn 2029), research internships / visiting student during the master's, postdoc and jobs later** — but he also wants
master's and bachelor's requirements shown for reference. Has an IELTS score; learning Korean (TOPIK); no Chinese.

## File shape
```json
{ "inst": "ntu", "checked": "2026-11-24",
  "levels": {
    "ms":  LEVEL, "phd": LEVEL, "intern": LEVEL, "postdoc": LEVEL, "ug": LEVEL, "job": LEVEL },
  "scholarships": [ SCHOLARSHIP, … ],
  "unverified": ["Thai: each thing you looked for and could not confirm"] }
```
Include a level only if the institute has an official route for it that you read about (`ms` and `phd` are expected almost everywhere;
`intern` = research internship / visiting or exchange research student; `postdoc`; `ug` = bachelor's for international students; `job` =
research engineer / staff hiring route). LEVEL:
```json
{ "programmes": "Thai: the programmes relevant to robotics / mechanical / electrical / CS / AI at this level, names in English, taught in which language",
  "language": ["one requirement per line with the exact numbers: 'IELTS 6.5 (ไม่มี band ต่ำกว่า 6.0)', 'TOEFL iBT 90', 'TOPIK 4 เมื่อจบ', 'HSK ไม่บังคับสำหรับหลักสูตรอังกฤษ', and every waiver rule stated"],
  "academic": ["degree needed, minimum GPA / class of honours, GRE/GATE, ranking or accreditation rules for the previous university, age limits"],
  "special": ["everything beyond scores that decides admission: must a supervisor agree BEFORE applying? are publications required or expected (say exactly what the page says; if it says nothing, write 'หน้าทางการไม่ได้กำหนดผลงานตีพิมพ์')? research proposal? interview / written test? portfolio? Korean/Chinese/French needed in daily lab life? work experience? bond or service obligation?"],
  "docs": ["documents to submit: transcripts, recommendation letters (how many), SOP / research plan, CV, certificates, apostille or legalisation rules"],
  "deadlines": [ {"label": "รอบเข้าเรียน Fall 2027 (รอบที่ 1)", "date": "2027-01-15", "note": "Thai, optional"} ],
  "fees": "Thai: tuition per year or semester for international students at this level and the application fee, with currency; say if doctoral students are salaried",
  "how": "Thai, 2–4 sentences: the steps in order (contact professor → online application → …) and where to apply",
  "src": [ {"title": "page title", "url": "https://…"} ] }
```
Optional in a LEVEL, when a posting states a wage: `"pay": {"low": 48, "high": 63, "cur": "USD", "per": "hour"}` (per = hour | day | month | year); the savings
calculator offers it as income. Keep the sentence in `fees` too.
`deadlines[].date` must be a real ISO date read from a page (the most recent cycle published, even if it has just passed — say which
intake it is in `label`); if only a month is given put the month in `note` and leave `date` "".

SCHOLARSHIP (list **every** award a foreign student could hold at this institute: government, university-wide, faculty, lab stipend
schemes, industry programmes, ASEAN / Thailand-specific ones, and those for PhD he could use in 2029):
```json
{ "name": "official name", "levels": ["ms", "phd"], "amount": "monthly stipend / allowance with currency, as stated",
  "covers": "Thai: tuition? airfare? housing? insurance? duration",
  "eligibility": "Thai: nationality, degree, GPA, language scores, age — as stated",
  "special": "Thai: bond / service obligation, must be nominated by the university, cannot combine with other awards, publications expected, etc.; '' if none stated",
  "deadline": "2027-01-15", "deadline_note": "Thai: which intake; or how the deadline works when there is no fixed date",
  "url": "https://… the official page you read",
  "src": [ {"title": "…", "url": "https://…"} ] }   ← optional: when the facts come from more than one page (shown as "แหล่งที่มา N หน้า")
```

## Rules
- Descriptive text in **Thai**; keep programme, scholarship and organisation names in English/original. Numbers exactly as on the page.
- Prefer the newest admission cycle published (2027 intake; 2026 if 2027 is not out). Say which cycle each number comes from when it matters.
- Every `url` must be a page you loaded (https). No URL from memory. Password-protected or unreadable PDFs → say so in `unverified`.
- Do not copy long passages; summarise. Keep each list to the lines that matter (≤ 8 lines per list).
- Validate before finishing: `python -c "import json,sys; json.load(open(sys.argv[1],encoding='utf-8'))" <file>`.
- Do not edit other project files (except where your task explicitly says so), do not run the build, do not publish.

## Final reply (≤ 150 words)
Per institute: levels covered, number of scholarships, and what you could not verify or reach. No file contents.
