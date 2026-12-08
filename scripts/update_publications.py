"""Regenerate data/publications.yml from the CV's peer-reviewed publication list.

Source: generated/pubs_peer_full.tex in the LaTeX CV folder (rebuilt from the
Word CV by tools/cv_docx_to_tex.py), so the website always matches the CV.
Missing DOIs are looked up once on Crossref and cached in data/pub_dois.yml;
edit that file to fix or blank out a DOI by hand.

Runs before every `quarto render`. If the CV folder isn't on this machine
(for example on GitHub Actions), the existing data/publications.yml is kept.
"""
import time, hashlib, html, json, os, re, sys, urllib.parse, urllib.request

SRC = os.environ.get("CV_PUBS_TEX", os.path.expanduser(
    "~/Dropbox (Personal)/Work/CV/cv_tex_claude_2026/generated/pubs_peer_full.tex"))
OUT, CACHE = "data/publications.yml", "data/pub_dois.yml"

if not os.path.exists(SRC):
    print(f"update_publications: {SRC} not found; keeping existing {OUT}", file=sys.stderr)
    sys.exit(0)

def strip_color(s):
    m = re.search(r"\\textcolor\{methods\}\{", s)
    if not m: return s, False
    i, depth = m.end(), 1
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0: return s[:m.start()] + s[i:j] + s[j+1:], True
    return s, True

def to_html(s):
    s = html.escape(s.replace(r"\&", "&"), quote=False)
    for _ in range(3):
        s = re.sub(r"\\textbf\{([^{}]*)\}", r"<b>\1</b>", s)
        s = re.sub(r"\\textit\{([^{}]*)\}", r"<em>\1</em>", s)
    s = s.replace(r"\ldots{}", "…").replace(r"\ldots", "…")
    s = s.replace("---", "—").replace("--", "–").replace("~", " ").replace(r"$\alpha$", "α")
    s = re.sub(r"\\[a-zA-Z]+\s?", "", s).replace("{", "").replace("}", "")
    s = re.sub(r"\s*(?:doi:|DOI:|https?://doi\.org/)\s*10\.\S+", "", s).rstrip(" .")
    return re.sub(r"\s+", " ", s).strip() + "."

def to_md(h):
    """HTML-ish citation -> Markdown (Quarto renders listing fields as Markdown)."""
    h = h.replace("*", "\\*")
    for tag, mark in (("b", "**"), ("em", "*")):
        h = re.sub(rf"<{tag}>(\s*)</{tag}>", r"\1", h)
        h = re.sub(rf"<{tag}>(\s*)(.*?)(\s*)</{tag}>", lambda m: f"{m.group(1)}{mark}{m.group(2)}{mark}{m.group(3)}", h)
    return html.unescape(h)

def plain(h): return re.sub(r"<[^>]+>", "", html.unescape(h))

def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            m = re.match(r'^"?([0-9a-f]{12})"?:\s*(.*)$', line.strip())
            if m: c[m.group(1)] = json.loads(m.group(2)) if m.group(2) not in ("", "null") else None
    return c

FAILED = object()

def words(s): return set(re.findall(r"[a-z0-9]{4,}", s.lower()))

def crossref(text, year):
    q = urllib.parse.urlencode({"query.bibliographic": text[:400], "query.author": "Minnier", "rows": 3})
    req = urllib.request.Request("https://api.crossref.org/works?" + q,
                                 headers={"User-Agent": "academic-website-builder/1.0"})
    for attempt in range(4):
        try:
            items = json.load(urllib.request.urlopen(req, timeout=30))["message"]["items"]
            break
        except Exception as e:
            if attempt == 3:
                print(f"  crossref failed: {e}", file=sys.stderr); return FAILED
            time.sleep(5 * (attempt + 1))
    time.sleep(1)
    tw = words(text)
    for it in items:
        title = " ".join(it.get("title") or [])
        t = words(title)
        if not t or len(t & tw) / len(t) < 0.85: continue
        if not any((a.get("family") or "").lower() == "minnier" for a in it.get("author", [])): continue
        y = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
        if year and y and abs(int(y) - int(year)) > 1: continue
        if it.get("type") not in ("journal-article", "book-chapter", "proceedings-article"): continue
        return it["DOI"].lower()
    return None

raw = open(SRC, encoding="utf-8").read()
items = re.findall(r"\\item\[(\d+)\.\]\s*(.*?)(?=\n\s*\\item\[|\Z)", raw, re.S)
cache, pubs, looked = load_cache(), [], 0
for n, body in items:
    body = re.sub(r"%.*", "", body).strip()
    body, methods = strip_color(body)
    m = re.search(r"(?:doi:|DOI:|doi\.org/)\s*(10\.[^\s,;]+)", body)
    doi = m.group(1).rstrip(".").lower() if m else None
    cit = to_html(body)
    ym = re.search(r"\((\d{4})\)", plain(cit))
    year = ym.group(1) if ym else None
    key = hashlib.sha1(plain(cit).lower().encode()).hexdigest()[:12]
    if not doi:
        if key in cache: doi = cache[key]
        else:
            doi = crossref(plain(cit), year); looked += 1
            if doi is FAILED: doi = None          # try again next run
            else: cache[key] = doi
    pubs.append({"n": int(n), "year": year, "citation": cit, "doi": doi, "methods": methods})

with open(CACHE, "w") as f:
    f.write("# DOIs found on Crossref for CV entries without one. Key = hash of the citation.\n"
            "# Fix a wrong DOI here, or set it to null to show no link.\n")
    for k, v in sorted(cache.items()): f.write(f'"{k}": {json.dumps(v)}\n')

CORR = "data/pub_corrections.json"
corr = json.load(open(CORR)) if os.path.exists(CORR) else {}
applied = 0
for p in pubs:
    c = corr.get(str(p["n"]))
    if not c: continue
    p["citation_md"] = to_md(p["citation"])
    for find, repl in c.get("fix", []):
        if find in p["citation_md"]:
            p["citation_md"] = p["citation_md"].replace(find, repl); applied += 1
    if c.get("doi"): p["doi"] = c["doi"]
    if c.get("url"): p["url"] = c["url"]

out = ["# Generated by scripts/update_publications.py from the LaTeX CV. Do not edit by hand."]
for p in sorted(pubs, key=lambda p: -p["n"]):
    out += [f"- n: {p['n']}", f"  year: \"{p['year'] or ''}\"", f"  date: {p['year'] or 1900}-01-01",
            f"  citation: {json.dumps(p.get('citation_md') or to_md(p['citation']), ensure_ascii=False)}",
            f"  methods: {'true' if p['methods'] else 'false'}"]
    if p["doi"]: out += [f"  doi: \"{p['doi']}\"", f"  path: https://doi.org/{p['doi']}"]
    elif p.get("url"): out += [f"  url: \"{p['url']}\"", f"  path: {p['url']}"]
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
nd = sum(1 for p in pubs if p["doi"])
print(f"update_publications: wrote {len(pubs)} papers ({nd} with DOI; {looked} looked up; {applied} corrections applied) to {OUT}")
nfix = sum(len(c.get("fix", [])) for k, c in corr.items() if not k.startswith("_"))
if applied < nfix: print(f"update_publications: {nfix - applied} corrections no longer match the CV text (probably fixed in the CV)")
