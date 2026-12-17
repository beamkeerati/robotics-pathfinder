# CLAUDE.md — robotics-pathfinder (site name: Robotics Pathfinder · เส้นทางสายหุ่นยนต์; folder was grad-atlas until 2026-11-24)

Built 2026-11-24 on the same pattern as github.com/beamkeerati/KMU_Korean's practice site: content is the source of truth,
a Python script builds data files, one no-bundler Preact app shell renders them, the page is published as a claude.ai artifact.

## Layout
```
content/      SOURCE OF TRUTH — edit here, never in output/
  institutes.json   one record per institute (schema: docs/SPEC_data.md); tracks.<level> holds what is checked for that level
  routes.json       funding routes + map diamonds (routepins)
  reqs/<id>.json    admission requirements per level + every scholarship usable at the institute (schema + rules: docs/BRIEF_reqs.md)
  scholarships.json 43 awards hand-picked from thunnaja.com by scripts/import_thunnaja.py (PICK list; public list API in its docstring)
  profile.json      the student's own timeline: Kookmin GKS, language Sep 2026–Aug 2027, master's Sep 2027–Aug 2029 (graduation estimate)
  labs/<id>.json    labs per institute: link, focus, members, alumni destinations, how to join, funding (schema + research rules:
                    docs/BRIEF_labs.md; build.py attaches it as u.labset and drops anything malformed with a message)
  logos/<id>.png    one logo per institute id (missing = initials are drawn)
source/map/   land50.json + ne_50m_*.geojson (Natural Earth vectors: coast, borders, lakes, rivers, country label points)
content/map/  earth.webp + earth_<view>.webp + earth.json — terrain imagery made by scripts/build_earth.py from the Natural Earth II
              raster NE2_50M_SR_W.tif (89 MB download from naciscdn.org, NOT kept here); rerun only if VIEWS in build.py change
              osm_*.webp + osm.json — OpenStreetMap base of the แผนที่ style, made by scripts/build_osm.py (see v15)
scripts/      build.py (validate + build) · app/app.html (the app shell) · app/vendor.js (Preact + Signals + htm, do not edit)
output/       GENERATED: index.html · vendor.js · data.js · map.js · logos.js · earth*.webp
docs/         SPEC_data.md (content schema + cloud collections)
```

## Build + publish
- `python scripts/build.py` (`--check` = validate only). Fix every reported problem before publishing.
- Publish: Artifact tool, file_path `output/index.html`, url **https://claude.ai/code/artifact/2e161dfb-9b5b-4235-a630-90972657c113**,
  `root` = `output`, `files` = only the files that changed (vendor.js · data.js · map.js · logos.js · earth*.webp); omit `capabilities`
  (keeps db, user, sample). The first publish in a new session needs an Artifact `read` of the url first.

## How the page works
- Levels: ug · intern · ms · phd · postdoc · job (LEVELS in app.html and build.py). `ms` has the most curated data; INSAIT, ENS-PSL and the InnoCORE postdoc tracks (KAIST/GIST/DGIST/UNIST) were added 2026-11-24.
  A track may carry `deadline: "YYYY-MM-DD"` → countdown pill + the home page's "ใกล้ปิดรับ" radar.
- Links: `#kr #cn #sea #eu #na` zoom the map; `#u-<id>` opens an institute sheet. Only plain `#name` hashes work in an artifact.
- Real-time layers on a sheet, for (institute × level × keyword):
  1. search links (open the live source) — `linksFor()`;
  2. "ถาม Claude" = the `sample` capability: model knowledge, cannot browse; saved to db `lookups/<key>`;
  3. "ขอให้ตรวจจากเว็บจริง" writes db `requests/<key>` (status open). **Claude Code processes the queue**: read `requests` with
     ArtifactData, research the official pages with WebSearch, write `facts/<id>__<level>` (shape in docs/SPEC_data.md, every claim
     with an https source), then set the request's status to `done`. The page shows it live.
- Never put an unverified number, deadline or person into content/ or `facts`; say where each fact came from.
- Google AI Mode share links (share.google/aimode/…) cannot be read by fetch tools (Google serves a fallback page); ask the user to
  paste the text or research the topic from official pages instead.
- Labs: the user wants, for every institute, each relevant lab's link, focus, member count, where alumni go, how to get in and the funding
  routes. Core field = legged locomotion / RL / control; neighbouring fields (humanoid, SLAM, manipulation …) are wanted too. Research
  is delegated to Sonnet agents with docs/BRIEF_labs.md (3–5 institutes per agent, one JSON file each); facts come from the lab's own site.
- The student chose Kookmin (GKS) for the master's; what he will use next = PhD for autumn 2029, internships during the master's,
  postdoc/jobs later. Every deadline shows days from today plus `cycles()` estimates against profile.graduate (last round before, first after).
- Institute sheet order (user's rule: everything visible without searching): requirements for the level → scholarships usable there →
  labs → evidence/funding blocks → live-search tools last. Research agents write 'ไม่พบข้อมูลบนเว็บ' + `unverified` instead of guessing.
- **Fetch buttons** (home = all institutes, each sheet = one institute) write db `refresh/<inst>__<scope>` = {inst, scope, at, status: open}
  (inst = institute id or `all`; scope = deadlines | reqs | labs | all). When the user says "ทำคิว fetch" / "process the fetch queue":
  ArtifactData list `refresh` → for each open doc re-research with Sonnet agents (deadlines/reqs → docs/BRIEF_reqs.md, labs →
  docs/BRIEF_labs.md, telling the agent to UPDATE the existing content/reqs|labs/<id>.json and set `checked` to today) → build → publish →
  set each doc's status to `done` (pin with its version). Cost seen on 2026-11-24: one institute full ≈ 80–150k Sonnet tokens,
  all 32 full ≈ 2.5–3M; tell the user the estimate before running a scope of `all`.
- v9 state (2026-11-24): site name **Robotics Pathfinder**; 65 organisations (universities, institutes, companies) across kr/cn/sea/eu/na/oc;
  per organisation content/labs + content/reqs + content/comp (docs/BRIEF_comp.md = competitiveness); home = four view tiles
  (สถาบัน cards/compare table · แล็บ · ทุน · เดดไลน์); FUNDS merges institute awards + thunnaja + scholarships_manual.json (funder-direct,
  e.g. princess-it.org) + programmes (routes_eu.json and a few noted routes) and `fundsOf(u)` attaches them to institutes.
  User rules: every available scholarship must appear on its institute's page; closed rounds are KEPT ("รอบล่าสุดที่ปิดแล้ว") with a projected
  next round (`nextRound`), never dropped; Thai-side funders must be swept too, not only the university's own pages.
- Known gaps: logos missing for dfki, bostondynamics, hmgrobotics (Wikimedia rate-limits; never accept a search hit without checking the file
  name — wrong logos were returned for UCL, Edinburgh, UCLA, DLR); several agents ran out of WebSearch budget (200 calls/turn), so
  alumni, stipend and acceptance-rate fields are often 'ไม่พบข้อมูลบนเว็บ'.
- v11 (2026-11-24): "เงินเหลือเก็บ" calculator — scripts/money.py parses stipend text into f.money (strict: period must be attached; fees/bonuses/
  grants skipped — check outliers after every reqs change), content/living/<id>.json (docs/BRIEF_living.md), content/rates.json
  (`python scripts/update_rates.py`). Map styles: แผนที่ / ภูมิประเทศ / ลูกโลก (three.js r128 from cdnjs on demand + content/map/globe.webp).
  Publish `files` now also includes globe.webp when it changes.
- v12–v13 (2026-11-24): globe styles A Atlas · B Street · C Night · D Political · E Terrain HD (`python scripts/build_globe.py <tif>` ->
  content/map/globe_<style>_{8k,4k}.webp + globe_lines.js; publish them in `files` when they change) — the user is choosing which to keep;
  remove the rest from GSTYLE when told. Responsive: root font is fluid (`html{font-size:clamp(...)}`), sizes are rem, `.wrap` widens to
  1920px, `@media (pointer:coarse)` enlarges controls, phones get 5 compact tiles. After any layout change re-test at 2560 · 1920 · 1366 ·
  1180x820 · 820x1180 · 390 · 360 wide (no horizontal overflow at any of them).
- v14 (2026-11-24): **TH / EN switch** (toggle in the top bar, stored as `atlas:lang`, page reloads). English = `content/en/<same relative path>`
  (translated per docs/BRIEF_translate.md; `python scripts/check_en.py --all` compares structure) + `content/ui_en.json` (Thai interface string ->
  English). build.py writes `output/data_en.js` (`window.ATLAS_EN`, loaded only when English is chosen); a missing English file falls back to Thai,
  scholarships/institutes are matched by `id`, and money amounts are always parsed from the Thai text (`same_money`). Interface text is translated
  in the browser by `tr()` + a MutationObserver (exact match, then longest-first substring), so every NEW Thai string in app.html needs an entry
  in ui_en.json, and every content change needs its content/en copy updated — the build prints how many Thai characters are left in the English data.
  **Publish `data_en.js` in `files` whenever data.js changes.**
- v14 money: display currency switch (original / THB / KRW; `dcur`, `D()`); rates refresh daily in the browser from
  `cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@<Y.M.D>/v1/currencies/thb.min.json/+esm` (a JS module — plain JSON fetches are blocked by the
  artifact CSP), falling back to content/rates.json. No income found -> savings show "—" instead of a negative number.
- v15 (2026-11-25): **OpenStreetMap base map** for the flat map's แผนที่ style. Live OSM tiles cannot work (the artifact CSP blocks images from
  other hosts, and the OSMF tile policy forbids pre-downloading tile.openstreetmap.org), so `scripts/build_osm.py` renders OSM *data*:
  OpenFreeMap vector tiles (OpenMapTiles schema), the Liberty style recoloured to OSM Carto with every text/icon layer removed (the page keeps
  its own upright labels), drawn by MapLibre in headless Chrome (Playwright) and reprojected into the Natural Earth projection ->
  content/map/osm_*.webp + osm.json. Levels: w = world · r = around region views · c = within 22 units of an institute; makeEngine loads a level
  once the screen needs more pixels per map unit than the level below holds. Terrain base (earth.webp) now downloads only when terrain is shown.
  OpenFreeMap terms: one download <= 3,000 tiles and <= 50 MB, <= 4 parallel, unique User-Agent, and each download STARTED BY THE USER — so ask
  the user to run `python scripts/build_osm.py <area>` (areas: world kr jp cn sea eu na oc; `plan` prints tile counts, nothing downloaded);
  never chain several areas yourself. Tiles are cached for good in source/osm/ (git-ignored), so re-renders (`--force`) download nothing.
  New institute somewhere uncovered -> `plan`, then the user runs that area. Keep the attribution line visible (ODbL). Test: scripts/tests/osm.py.
  Globe style F · OpenStreetMap = `build_osm.py globe` -> globe_osm_{8k,4k}.webp (style zoom 4 = all 256 zoom-4 tiles). map.js `globes`
  lists the globe textures that exist; the globe offers only those styles (so a style appears once its texture is built).
  Globe close-ups: the same command also writes gp_<lon>_<lat>.webp (10° patches, 128 px/°, style zoom 6) wherever all zoom-6 tiles are
  cached — cache only, never downloads, so Claude may run it; open-sea patches are skipped. osm.json `gpatch` lists them; makeGlobe drapes them
  over the sphere when dist < 1.8 (max 16 in memory). Publish gp_*.webp in `files` when they change.
  Publish osm_*.webp in `files` when they change.
- v16 (2026-11-26): **search** — the top bar IS the search box of the whole page (`#q-input`, signal `fText`, `setQ()`); a non-empty query replaces
  the home page with `SearchPage` (one ranked list over institutes · labs · awards · admission requirements; awards and labs open in place,
  institutes / requirements open the sheet, whose first crumb then says "← ผลการค้นหา"). Engine in app.html ("search (v16)"): `sIndex()` builds
  the documents lazily (fields: name 10 · other names 9 · P = parent institute + lab field tags 9 · key facts 4 · text 1.5), `qParse()` cuts the
  query into terms (Thai via Intl.Segmenter + TH_DICT), `SYN` = Thai/English synonym groups, `INTENT` = words that only name a kind of result
  (ทุน · แล็บ · เกณฑ์ · เดดไลน์ → lift that kind, not matched as text), level words (ป.เอก …) act as filters, unknown Latin words fall back to the
  closest spelling in the data (`editD`), score = Σ idf × best field × coverage², documents under `SCOV` of the query are dropped.
  User's rule: search must behave like Google — relevant results must come up (typos, Thai/English, any word order). To tune: add a group to
  `SYN`, a name to `INST_AKA` (Thai / short names of institutes) or `CC_AKA`, then add the query to CASES in scripts/tests/search.py and run it
  (`-v` prints the top results of every query). New content types must be added to `sIndex()` or they cannot be found.
  The old "คีย์เวิร์ด" box is now `KwBox` inside the "ค้นสด" block of an institute sheet (signal `kw`: topic for search links, ask-Claude and
  web-check requests) — it is not a search. The home views no longer filter by text.
- v16b (2026-11-26): **savings view** (`MoneyView`, table `.mtbl`): three groups — comparable (income + rent AND food costs; ranked) ·
  living costs incomplete (shown as "≤", not ranked) · cannot be worked out (folded `<details>`); rank + logo, an income bar split into cost and
  saving, sort switch (`msort`), cards instead of a table at <= 640px. **CSS class names: `.r` is taken by right-aligned table cells
  (`.tbl td.r`) — a generic `.r{…}` rule once broke every money table; the search result card is `.sr`.** Give new components specific class
  names and grep app.html for the name first. money_view.py asserts the number columns are still table cells.
- GKS-G (2026-11-26): every Korean university (11) has a `Global Korea Scholarship … (GKS-G)` entry in content/reqs/<id>.json, written from
  the NIIED **2026 GKS-G Application Guidelines** (amounts, eligibility, Thailand quota, Type A/B, R&D-track departments and quotas), the
  studyinkorea GKS page (https://www.studyinkorea.go.kr/ko/plan/scholarship.do?tab=gks-tab1) and each university's own GKS notice (university-track
  dates). A scholarship may now carry `src: [{title, url}]` (build.py keeps it, the card shows "แหล่งที่มา N หน้า"). NIIED publishes the next
  guidelines every February: when the 2027 ones are out, update all 11 entries together (amounts, quotas, department lists, dates) — the
  common text is identical across them. A national award that universities do not mention on their own pages is still owed on each page:
  check the funder's list of designated universities, not only the university site. The user is a GKS scholar already, so under the 2026
  rules GKS-G cannot fund his PhD (former GKS degree scholars cannot re-apply) — the entries say so.
  Formatting: content/reqs files are hand-compact JSON; change them with targeted edits, not json.dump of the whole file.
- Company internships (2026-12-17): `sra` (Samsung Research America), `samsung` (Samsung Electronics DX / Samsung Research, Seoul), `lg` (LG Innotek ·
  LG Electronics) added with reqs/labs/comp/living. SK hynix was checked and removed on the user's request: it has no robotics work — companies
  without robotics do not belong on the site. Yearly rhythm seen in 2026: Samsung DX global internship late Feb–early Mar, foreigner R&D rounds Feb–Mar and Aug–Sep · LG Innotek Global Internship late
  Apr–early May. Re-check them in those months. Originals on samsungcareers.com / careers.lg.com are JavaScript pages: read the copies posted by
  university international offices (oia.hanyang.ac.kr) and linkareer.com. SRA postings: boards-api.greenhouse.io/v1/boards/samsungresearchamericainternship/jobs.
- Publishing since 2026-12: the old Artifact tool is replaced by the `claude-artifacts` server — `get_artifact` / `list_files` (compare sha256 with
  output/), then `publish_files` with slug, base_version, shared_live `public`, artifact_title `Robotics Pathfinder` and only the changed files.
- v16c (2026-12-17): calculator periods hour / day / month / year / semester (`perMonth()`, default 8 h × 5 days, 52/12 weeks). A stated wage goes in
  reqs `levels.<level>.pay` (`{low, high, cur, per}`; the build copies it to English) and shows on the institute's own page only (`paysOf`), not in the
  savings ranking. Content notes are shown to the user: never write field names such as salary_deduction_pct in them.
- KIST, Rainbow Robotics, SRA jobs (2026-12-17). **User's rule for jobs in Korea: list one only if he can apply — the posting or company FAQ accepts
  foreigners, and a new master's graduate without experience qualifies.** Checked and left out: Doosan Robotics (military service / US-university
  only), Samsung GTR pool (experience), NAVER Global Internship (overseas universities only); ROBOTIS (humanoid RL, hires new graduates) says nothing
  about foreigners — add it once confirmed. KIST rounds to watch: 연수직 open round Jan and Jul; 학연 (Kookmin is a partner) Jan and Aug; KIST
  School international Mar–Apr and Sep. SRA full-time board: boards-api.greenhouse.io/v1/boards/samsungresearchamerica/jobs?content=true.
- v14 Japan: region `jp` (utokyo, sciencetokyo, kyoto, osaka, tohoku, waseda, oist, nagoya, keio, hokkaido, ritsumeikan); thunnaja Japan awards are
  attached through PICK in scripts/import_thunnaja.py (the list JSON must be re-downloaded to re-run it). Logos still missing: dfki, hmgrobotics,
  oist, nagoya, ritsumeikan. Adding a region = REGIONS + VIEWS in build.py, REGIONS/GVIEW (+ English name) in app.html, then build_earth.py.

## Recipes for a new session (read this first when asked to "add more data")
Golden rules: edit `content/` only (never `output/`); every fact needs an https source; unknown = 'ไม่พบข้อมูลบนเว็บ' + listed in `unverified`;
every Thai content change needs the same change in `content/en/`; finish with build -> tests -> publish (and commit if the user asks).

1. **Add an institute / company**
   a. Append a record to `content/institutes.json` AND `content/en/institutes.json` (copy the `qut` or `utokyo` record: id, nm, full, cc,
      region, city, lat, lon, kind, site, group, tracks). New region? see the v14 Japan note above.
   b. Research with Sonnet agents, max 3 institutes per agent, prompt = "read docs/BRIEF_labs.md, BRIEF_reqs.md, BRIEF_comp.md,
      BRIEF_living.md, copy the schema from content/*/eth.json, write content/{labs,reqs,comp,living}/<id>.json, then the English copies
      per docs/BRIEF_translate.md and run scripts/check_en.py". Name the scholarships that must be checked (national + Thai-side funders).
   c. Logo: `content/logos/<id>.png` from the institute's own site icon (apple-touch-icon); look at it before keeping it.
2. **Add a scholarship**: belongs to one institute -> add to `content/reqs/<id>.json` `scholarships` (+ en). Funder-direct / several
   institutes -> `content/scholarships_manual.json` with `inst: [ids]` (+ en, matched by `id`). From thunnaja -> add the id to PICK in
   `scripts/import_thunnaja.py`, run `python scripts/import_thunnaja.py source/thunnaja/list.json` (refresh that file from the public list
   API in the script's docstring first), then translate the new rows into `content/en/scholarships.json`.
   After any scholarship change check parsed stipends: research grants / fees must not be read as income (scripts/money.py is strict;
   reword the Thai `amount` text if it is misread — e.g. JSPS "Grant-in-Aid 4.5M" was once read as salary).
3. **Update existing data** (deadlines, new round): edit the Thai file + its en copy, set `checked` to today. Keep closed rounds.
4. **New interface text** in `scripts/app/app.html`: write it in Thai and add the Thai -> English pair to `content/ui_en.json`.
   Large app edits: write a throwaway `scripts/_patch_app.py` (assert every replaced string exists), run, delete.
5. **Verify**: `python scripts/build.py` (0 problems; "english data: N Thai characters left" should stay near 0) ->
   `python scripts/check_en.py --all` -> browser tests in `scripts/tests/` (need `pip install playwright` + Chrome), run from this folder as
   `python scripts/tests/lang.py output <folder for screenshots>`; `resp.py` = 7 screen sizes, `lang.py` = TH/EN + currency + CSP emulation,
   `jp.py` = region view + sheet. Look at the screenshots.
6. **Publish**: see "Build + publish"; `files` = data.js + data_en.js (+ logos.js / map.js / earth_*.webp when they changed).
7. **Git**: `output/` is ignored (generated). The repo holds personal notes (content/profile.json, `ev` lines in institutes.json), so keep the
   GitHub repo private unless the user says otherwise. Commit or push only when asked.
   **Never add a `Co-Authored-By: Claude …` line (or any other Claude/AI attribution) to commit messages or PR descriptions** — the user's rule (2026-11-24).
