# BRIEF — monthly living costs and take-home pay (written 2026-11-24)

For each institute id in your task write `content/living/<institute id>.json` (UTF-8) in the robotics-pathfinder project folder. The site uses
these numbers in a calculator: stipend or salary converted to Thai baht, minus the cost of living there = what a Thai robotics
student (single, no dependants, frugal but not miserable) would have left each month. Numbers must be real numbers in the LOCAL
currency, each from a page you read.

```json
{ "inst": "eth", "checked": "2026-11-24", "city": "Zurich", "currency": "CHF",
  "monthly": {                              // per month, local currency; low = frugal student (dormitory / shared flat), high = comfortable single
    "rent":      {"low": 600, "high": 1100, "note": "Thai: what kind of housing each end means"},
    "food":      {"low": 400, "high": 550, "note": ""},
    "transport": {"low": 60,  "high": 90,  "note": ""},
    "insurance": {"low": 100, "high": 130, "note": "Thai: health insurance if the student pays it; 0 with a note if the scholarship covers it"},
    "phone":     {"low": 30,  "high": 50,  "note": ""},
    "other":     {"low": 150, "high": 300, "note": "Thai: books, clothing, leisure"} },
  "official_total": "the institute's or government's own monthly estimate, quoted with its number, e.g. 'ETH ประเมิน CHF 1,750–2,300 ต่อเดือน'; '' if none",
  "official": true,                         // true if the figures come from the university, the city / government, or the scholarship body
  "tax": {                                  // only matters when the income is a SALARY (doctoral employee, postdoc, job); stipends are usually untaxed
    "stipend_taxed": false,                 // is a scholarship stipend taxed there, as stated on an official page? null if not stated
    "salary_deduction_pct": 12,             // typical total deduction (income tax + social security) from a doctoral / entry salary as a percent, ONLY if an official page or official calculator states or lets you read it; else null
    "note": "Thai: what the page says about gross vs net, with any worked example it gives" },
  "one_off": [ {"label": "Thai: visa / residence permit / deposit / flight …", "amount": 0, "currency": "CHF"} ],
  "src": [ {"title": "page title", "url": "https://…"} ],
  "unverified": ["Thai: what you could not find"] }
```

## Where to look (in this order)
1. The university's own "cost of living" / "budget" / "living expenses" page for international students (most publish one).
2. The national study-abroad agency or city page (Study in Korea, Campus France, DAAD, Study in Switzerland, UKCISA, Study Australia …)
   and the scholarship body's own stated monthly allowance assumptions.
3. For salary deductions: the institute's HR / doctoral-employment page or an official government tax calculator page that shows a
   worked example. Do not compute tax yourself from brackets.
For a company or research institute with no such page, use the figures of the nearest university in the same city that you have
already researched (say so in `official_total`/`unverified`) — several ids in your list share a city, so research each city once and
reuse it, adjusting only what differs (e.g. on-campus dormitory rent).

## Rules
- Every number must be traceable to a page in `src`. If a page gives only a total, put the total in `official_total`, fill the
  categories you can, and set the others to `null` (not 0) — say so in `unverified`. Never invent a breakdown.
- Use the currency people are paid in there. Text in Thai; names in English/original. Every URL must be one you loaded (https).
- Prefer 2026–2027 figures; say the year in a note when the page is older.
- Validate the JSON before finishing. Do not edit other project files, do not build or publish.

## Final reply (≤ 120 words)
Per city: the monthly total range you found and whether it is official; which ids have no usable figures.
