# jessicaminnier.com

Personal academic website of Jessica Minnier, built with [Quarto](https://quarto.org) and served by GitHub Pages from the `gh-pages` branch (custom domain in `CNAME`).

## Update and publish

```bash
quarto preview              # local preview
quarto publish gh-pages     # build and publish to jessicaminnier.com
```

Every build first runs these scripts (`pre-render` in `_quarto.yml`). Each reads the LaTeX CV folder
(`~/Dropbox (Personal)/Work/CV/cv_tex_claude_2026`, or `$CV_TEX_DIR`) and keeps the saved files if it is missing:

- `scripts/update_talks.py` → `data/talks.yml`, from `generated/talks_web.json` (built from the CV folder's `data/talks.yml`). Without the CV folder it falls back to the talks_etc README on GitHub.
- `scripts/update_teaching.py` → `data/courses.yml`, `workshops.yml`, `materials.yml`, from `generated/teaching_web.json` (built from the CV folder's `data/teaching.yml`).
- `scripts/update_publications.py` → `data/publications.yml`, from `generated/pubs_peer_full.tex` (`$CV_PUBS_TEX` overrides). Missing DOIs are looked up on Crossref and cached in `data/pub_dois.yml`; website-only display fixes go in `data/pub_corrections.json`.
- `scripts/update_funding.py` → `data/funding.yml` ("Selected current funding"), from the CV's active grants (`generated/grants_active.json`) and the selection and wording in `data/funding_select.json`. Ended grants drop off with a warning.
- `scripts/update_site_facts.py` → `_variables.yml`: paper counts, Google Scholar numbers (from the CV's `sections/summary.tex`), and the CV PDF date. It also copies a newer `CV_Jessica_Minnier_2026_full.pdf` into `files/`. Pages use these as `{{< var pubs.n >}}` etc.

Generated files (`data/talks.yml`, `courses.yml`, `workshops.yml`, `materials.yml`, `publications.yml`, `funding.yml`, `_variables.yml`) are committed so the site also builds elsewhere, but never edit them by hand.

## Where content lives

| Page | Edit |
|---|---|
| Home | `index.qmd` (featured teaching: `featured: true` in the CV folder's `data/teaching.yml`) |
| Teaching | CV folder `data/teaching.yml` (courses, workshops, materials) |
| Talks | CV folder `data/talks.yml` (entries with `web:`) |
| Publications | the Word CV (via the LaTeX CV) |
| Selected funding | Word CV active grants + `data/funding_select.json` |
| Counts, citations, CV date | automatic (`_variables.yml`); Scholar numbers from the CV's `sections/summary.tex` |
| CV | copied automatically from the LaTeX CV folder (public full CV only) |
| Software | `data/software.yml` + `images/software/` |
| Look | `custom.scss`; listing layouts in `_templates/` |

Old Jekyll addresses (`/research/`, `/cv/`, ...) redirect via `aliases:` in each page's front matter.
