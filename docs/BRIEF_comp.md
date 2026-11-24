# BRIEF — how competitive is it? (written 2026-11-24)

For each institute id in your task write `content/comp/<institute id>.json` (UTF-8) in the robotics-pathfinder project folder: every piece of
real data you can find on how hard it is to get in — at any level (bachelor's, internship, master's, PhD, postdoc, job) and for its
scholarships and labs. The reader is a Thai robotics student (B.Eng. KMUTT, now a GKS master's student at Kookmin University, Seoul,
graduating Aug 2029; legged locomotion / RL / control) deciding where a funded PhD, internship or job is realistic.

```json
{ "inst": "eth", "checked": "2026-11-24",
  "items": [
    { "level": "phd",                      // ug | intern | ms | phd | postdoc | job
      "what": "Thai: exactly what the number measures — which programme, scholarship, lab or hiring pool, and which intake",
      "value": "the figure as stated, e.g. 'รับ 5.2% (ผู้สมัคร 4,812 คน · รับ 250 คน)' or 'ทุน ~60 ทุนต่อปี จากผู้สมัคร ~1,500 คน'",
      "year": "2025",
      "official": true,                    // true only if the number is published by the institute / funder itself
      "note": "Thai, optional: caveats (all nationalities? international only? department-level?)",
      "src": {"title": "page title", "url": "https://…"} } ],
  "signals": ["Thai: non-numeric evidence of difficulty read on an official or lab page — e.g. 'แล็บระบุว่าได้รับใบสมัครจำนวนมากและไม่ตอบทุกอีเมล', 'ต้องมีผลงานตีพิมพ์ระดับ ICRA/IROS ก่อนสมัคร postdoc', 'รับ PhD เฉพาะเมื่อมีทุนโครงการ'"],
  "read": "Thai, 1–3 sentences: your reading of how hard this is for THIS student at the level he will use next (PhD from 2029, internship before that), clearly worded as an assessment, not a fact",
  "unverified": ["Thai: what you looked for and did not find"] }
```

## Where to look
Graduate school / registrar statistics pages and annual reports (applications, offers, enrolments, by department when available);
common data sets and fact books; doctoral programme pages that state cohort size and number of applications; scholarship pages and
funder reports that state awards per year and applicant numbers or success rates (e.g. national scholarship selection results);
lab "prospective students" pages that state how many they take or how many emails they get; company careers pages and official blog
posts for internship / residency / fellowship acceptance figures. Search in the local language too (Korean, Chinese, French, German).

## Rules
- A number goes in only with the page you read it on. `official: false` for figures from a newspaper, ranking site, forum or
  aggregator — allowed only when no official figure exists, and say in `note` who published it. Never estimate a rate yourself.
- Do not mix up levels: an undergraduate acceptance rate says nothing about PhD admission — label each item precisely.
- If nothing can be found for an institute, write the file with empty `items`, useful `signals` if any, and say so in `unverified`.
- Text in Thai, names in English/original. Every URL must be one you loaded (https). ≤ 10 items per institute.
- Validate the JSON before finishing. Do not edit other project files, do not build or publish.

## Final reply (≤ 120 words)
Per institute: number of items (official / unofficial), and the single most useful figure.
