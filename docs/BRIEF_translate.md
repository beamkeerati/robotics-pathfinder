# BRIEF — translate content files to English (written 2026-11-24)

The site (Robotics Pathfinder) is getting an English mode. For each file you are given, write an English copy at the same relative path
under `content/en/` — e.g. `content/labs/eth.json` -> `content/en/labs/eth.json`.

## Rules
- **Same JSON, same keys, same order, same list lengths.** Translate only string VALUES that contain Thai. Everything else is copied
  byte-for-byte: ids, URLs, numbers, dates, booleans, nulls, and code values such as `"fit": "high"`, `"fields": ["legged"]`,
  `"levels": ["phd"]`, `"st": "listed"`, `"level": "phd"`, `"currency": "CHF"`, `"per": "month"`.
- Translate into plain, natural English — the way a careful adviser would write it for a student. Short and direct; no added
  commentary, no dropped facts, no softened or strengthened claims. Keep every number, currency, date, name, programme title,
  lab name and person exactly as written. Where the Thai gives a date in the Buddhist era (e.g. 2569, 2570), convert to the
  Gregorian year (2569 -> 2026, 2570 -> 2027, 2571 -> 2028, 2572 -> 2029).
- Text already in English stays as it is. Mixed strings: translate the Thai parts, keep the English parts.
- Fixed phrases: "ไม่พบข้อมูลบนเว็บ" -> "Not found on the web" · "ยังไม่ยืนยัน" -> "Unconfirmed" · "ตรวจจากเว็บทางการ" -> "Checked on the official site"
  · "ในลิสต์" -> "On the list" · "ป.ตรี" -> "bachelor's" · "ป.โท" -> "master's" · "ป.เอก" -> "PhD" · "ฝึกงาน" -> "internship"
  · "ทุน" -> "scholarship" or "funding" as fits · "แล็บ" -> "lab" · "ตรงสาย" -> "direct fit".
- Do not "improve" the data: if the Thai says something is unknown or unconfirmed, the English says the same.

## How to work
Read each Thai file, write the English file with the Write tool, then run from the project folder:
`python scripts/check_en.py <relative path> [<relative path> …]` (paths relative to `content/`, e.g. `labs/eth.json reqs/eth.json`).
Every file must print `OK`. Fix every `E` line (structure or non-Thai value changed). `w` lines (Thai left / numbers differ) should be
looked at and fixed unless the Thai is a proper name that has no English form.
Do not edit the Thai originals or any other file. Do not run the build or publish.

## Final reply (≤ 80 words)
How many files you wrote, that all pass check_en.py, and anything you could not translate confidently.
