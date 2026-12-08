# jessicaminnier.com

Personal academic website of Jessica Minnier, built with [Quarto](https://quarto.org) and served by GitHub Pages from the `gh-pages` branch (custom domain in `CNAME`).

## Update and publish

```bash
quarto preview              # local preview
quarto publish gh-pages     # build and publish to jessicaminnier.com
```

Every build first runs two scripts:

- `scripts/update_talks.py` rebuilds `data/talks.yml` from the talks table in [jminnier/talks_etc](https://github.com/jminnier/talks_etc). Add new talks there.
- `scripts/update_publications.py` rebuilds `data/publications.yml` from the LaTeX CV (`~/Dropbox (Personal)/Work/CV/cv_tex_claude_2026/generated/pubs_peer_full.tex`). Missing DOIs are looked up on Crossref and cached in `data/pub_dois.yml`; website-only display fixes go in `data/pub_corrections.json`. Without the CV folder (e.g. on another machine) the saved list is kept.

## Where content lives

| Page | Edit |
|---|---|
| Home | `index.qmd` (featured teaching: `featured: true` in the data files) |
| Teaching | `data/courses.yml`, `data/workshops.yml`, `data/materials.yml` |
| Talks | talks_etc README (generated into `data/talks.yml`) |
| Publications | the CV (generated into `data/publications.yml`) |
| CV | `files/CV_Jessica_Minnier_2026_full.pdf` (public full CV only) |
| Look | `custom.scss`; listing layouts in `_templates/` |

Old Jekyll addresses (`/research/`, `/cv/`, ...) redirect via `aliases:` in each page's front matter.
