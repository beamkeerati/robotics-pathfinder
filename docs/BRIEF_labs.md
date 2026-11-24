# BRIEF — lab research for the Application Atlas (written 2026-11-24)

You are researching robotics labs at a few universities for a Thai student and writing one JSON file per institute.
Work only from what you can read on the web today (lab websites, official faculty/department pages, the university's lab directory).
**Never invent** a lab, a person, a number, a URL or an alumni destination. If you cannot find something, write `"ไม่พบข้อมูลบนเว็บ"` for that field
and list it in `unverified`. A smaller, true file is better than a full, guessed one.

## The student
Keerati "Beam", B.Eng. robotics (KMUTT, Thailand), thesis = a wheeled-biped jumping robot. Core field: **legged locomotion, reinforcement
learning for locomotion, optimal / model-predictive control**. Also wants to see neighbouring fields: humanoids, wheeled-legged robots,
whole-body control, motion planning, SLAM / state estimation, manipulation, aerial robots, field robotics, robot learning in general.
He is looking at every level: internship, master's, PhD, postdoc, and jobs afterwards.

## What to produce
For each institute id assigned to you, write `content/labs/<institute id>.json` (UTF-8, in the robotics-pathfinder project folder given in your task):

```json
{ "inst": "kookmin",
  "directory": {"title": "official list of labs / faculty you used", "url": "https://…"},
  "checked": "2026-11-24",
  "labs": [ LAB, … ],
  "funding": ["Thai: one funding route per line that applies at this institute for a foreign student (e.g. GKS, CSC, university scholarship, lab RA stipend) — only what a page you read states, with the amount if stated"],
  "funding_src": [{"title": "…", "url": "https://…"}],
  "notes": "Thai, optional: anything a foreign applicant must know (e.g. must contact the professor before applying)" }
```

LAB:
```json
{ "id": "rclab",                        // short lowercase id, letters/digits/hyphens, unique inside the file
  "name": "Robotics & Control Lab (RC Lab)",
  "pi": "Baek-Kyu Cho",                 // lab head; "" if not stated
  "dept": "School of Mechanical Engineering",
  "url": "https://rclab.kookmin.ac.kr/home",   // the lab's OWN site if it has one, else its official university page; must be https and must have loaded for you
  "fields": ["legged", "humanoid", "rl", "control"],
  "fit": "high",                        // high = legged locomotion / RL-for-locomotion / legged control is a main line · medium = related (humanoid, whole-body, planning, robot learning, wheeled-legged) · low = other robotics (SLAM, manipulation, aerial, perception …)
  "focus": "Thai, 1–3 sentences: what the lab works on, naming its robots/platforms and typical methods",
  "members": "Thai, e.g. 'ศาสตราจารย์ 1 · postdoc 2 · PhD 6 · MS 9 · รวมประมาณ 18 คน (นับจากหน้า Members)'; or 'ไม่พบข้อมูลบนเว็บ'",
  "members_n": 18,                      // total current members you counted, or null
  "intl": "Thai: are there foreign students / is the site in English / working language, if you can tell; else ''",
  "alumni": "Thai: where graduates went (companies, PhD programmes) with counts when the alumni page lets you count, e.g. 'Rainbow Robotics 4 · Hyundai Motor Robotics Lab 2 · PhD ต่อที่เดิม 3'; or 'ไม่พบข้อมูลบนเว็บ'",
  "join": "Thai: how a foreign student gets in — which admission route/department, whether to email the professor first, openings stated on the site, intern possibilities",
  "levels": ["intern", "ms", "phd", "postdoc"],   // levels the lab takes, only those you have a reason to list
  "recent": ["up to 3 recent papers / projects / robots as short strings (title, venue year)"],
  "src": [{"title": "Members page", "url": "https://…"}],   // every page you actually read for this lab
  "unverified": ["Thai: each field above you could not confirm"] }
```
`fields` vocabulary (use only these): `legged` `humanoid` `rl` `control` `planning` `slam` `manipulation` `perception` `aerial` `soft`
`hri` `field` `driving` `medical` `other`.

## Rules
- **Which labs:** start from the institute's official lab/faculty directory (search for it; some are given in your task). Take every lab whose
  main line is legged robots, humanoids, locomotion RL, or robot control; then add the strongest labs in the neighbouring fields above.
  Target 3–8 labs per institute (fewer if the place is small; a research institute may have teams rather than labs). Sort by `fit` (high first).
- **Depth:** open the lab's own site: Home/Research, Members/People, Alumni, Join/Openings/Contact. Count members from the Members page.
  Read the Alumni page if there is one — the student cares a lot about where graduates end up (industry vs. PhD abroad).
- Descriptive fields are written in **Thai**; keep lab, person, robot, company and programme names in English/original.
- Every URL must be one you loaded successfully (https). Do not write a URL from memory. If a lab site is down, use the official faculty page.
- Do not copy long passages; summarise.
- Validate your JSON before finishing: `python -c "import json,sys; json.load(open(sys.argv[1],encoding='utf-8'))" <file>`.
- Do not edit any other file in the project, do not run the build, do not publish anything.

## Final reply (≤ 150 words)
Per institute: number of labs written, the directory used, and what you could not verify or reach. No file contents.
