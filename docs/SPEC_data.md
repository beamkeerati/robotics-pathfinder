# SPEC_data — content schema and cloud collections

## content/institutes.json → `{ "institutes": [ INSTITUTE, … ] }`
```json
{ "id": "eth",                  // lowercase letters/digits/hyphens; becomes #u-eth and the logo file name
  "nm": "ETH", "full": "ETH Zürich", "cc": "CH",
  "region": "eu",               // kr | cn | sea | eu | na | other (map zoom + grouping)
  "city": "ซือริช · สวิตเซอร์แลนด์", "lat": 47.3763, "lon": 8.5477,
  "kind": "institute",          // home | institute | company | lab
  "site": "ethz.ch",            // bare domain: used for the official link and site: searches
  "rank": "7",                  // QS 2026, "" when unranked
  "labs": "…",                  // labs noted, shown for every level
  "tracks": { "ms": TRACK } }   // keys: ug | intern | ms | phd | postdoc | job
```
TRACK = `{ "st": "won|active|submitted|listed|closed|home", "pill": "short Thai status", "ielts": "", "fund": "", "ev": ["evidence line", …], "src": [{"title": "", "url": "https://…"}] }`

## Cloud (artifact db)
| Collection / doc id | Written by | Shape |
|:---|:---|:---|
| `facts/<id>__<level>` | Claude Code after a web check | `{inst, level, kw, checked: "YYYY-MM-DD", summary, items: [{label, value}], src: [{title, url}]}` |
| `lookups/<id>__<level>__<kwhash>` | the page (ask Claude) | `{inst, level, kw, at: ms, data: {summary, fit, items, labs, next, unsure}}` |
| `requests/<id>__<level>__<kwhash>` | the page (queue) | `{inst, level, kw, at: ms, status: "open" | "done"}` |

`<kwhash>` = djb2 of the lower-cased keyword in base 36, or `any` when empty (`keyOf()` in app.html).
