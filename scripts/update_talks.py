"""Regenerate data/talks.yml from the talks table in jminnier/talks_etc README.

Runs before every `quarto render` (see pre-render in _quarto.yml).
If GitHub can't be reached, the existing data/talks.yml is kept.
"""
import datetime, json, re, sys, urllib.request

URL = "https://raw.githubusercontent.com/jminnier/talks_etc/HEAD/README.md"
OUT = "data/talks.yml"

try:
    md = urllib.request.urlopen(URL, timeout=15).read().decode("utf-8")
except Exception as e:
    print(f"update_talks: could not fetch README ({e}); keeping existing {OUT}", file=sys.stderr)
    sys.exit(0)

rows = []
for line in md.split("## Workshops")[0].splitlines():
    cells = [c.strip() for c in line.split("|")]
    if len(cells) < 5 or not re.match(r"\d+/\d+/\d+$", cells[0]):
        continue
    m, d, y = map(int, cells[0].split("/"))
    date = datetime.date(y + 2000 if y < 100 else y, m, d)
    links = re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", cells[4])
    if not links:
        continue
    extra = [{"label": {"pdf": "PDF", "app": "App"}.get(l.lower(), l), "url": u} for l, u in links[1:]]
    rows.append({"title": cells[2], "venue": cells[1], "date": date, "path": links[0][1], "links": extra})

if not rows:
    print(f"update_talks: no talks parsed; keeping existing {OUT}", file=sys.stderr)
    sys.exit(0)

rows.sort(key=lambda r: r["date"], reverse=True)
out = ["# Generated from the jminnier/talks_etc README by scripts/update_talks.py.",
       "# Do not edit by hand: add talks to that README instead."]
for r in rows:
    out += [f"- title: {json.dumps(r['title'])}",
            f"  venue: {json.dumps(r['venue'])}",
            f"  date: {r['date'].isoformat()}",
            f"  when: \"{r['date'].strftime('%b %Y')}\"",
            f"  path: {r['path']}"]
    if r["links"]:
        out.append("  links:")
        out += [f"    - {{label: {json.dumps(l['label'])}, url: \"{l['url']}\"}}" for l in r["links"]]
open(OUT, "w").write("\n".join(out) + "\n")
print(f"update_talks: wrote {len(rows)} talks to {OUT}")
