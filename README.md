# ISMAR 2026 Paper Explorer

The [IEEE International Symposium on Mixed and Augmented Reality](https://www.ieeeismar.net/2026/) took place in Bari, Italy, October 5–9, 2026. This explorer covers the [main paper programme](https://www.ieeeismar.net/2026/papers/) as reviewed on December 27. It excludes poster and workshop tracks, panels and demonstrations.

## Coverage

The official schedule lists 54 paper sessions of four presentations each. October 7, 8 and 9 each have 72 presentations. Time ranges are session windows in local time. A link on each paper opens the public programme at its session.

| Published in | Presentations |
| --- | ---: |
| [ISMAR 2026 conference proceedings](https://doi.org/10.1109/ISMAR70079.2026) | 78 |
| [IEEE Transactions on Visualization and Computer Graphics](https://doi.org/10.1109/TVCG.2026.3750680), volume 32, issue 11 | 120 |
| Other TVCG journal presentations | 18 |
| **Distinct works in the paper sessions** | **216** |

The 18 journal presentations use a DOI as their identifier in the programme. The explorer shows the suffix prefixed with TVCG and preserves the full DOI in the link and export. These presentations form part of the schedule. The 216 count does not establish the number of newly accepted submissions.

## Matching sources

Programme titles and the 1,120 author credits follow the schedule. Paper-level affiliations come from IEEE publication metadata via [Crossref](https://www.crossref.org/), with repeated labels removed within each paper. The same institution can appear under different labels. The published byline for paper 1737 includes one additional author. No author-to-institution assignments are inferred.

Of 198 numbered papers, 161 match the published title after Unicode, case and punctuation normalization. Another 37 have reviewed title changes, recorded by ID and DOI and checked against their bylines in the builder. The remaining 18 records use the programme's DOI directly. All 216 DOIs are distinct.

The [official awards](https://www.ieeeismar.net/2026/awards/) list eight Best Paper Awards and 18 honorable mentions. Six citations with revised titles were reconciled by checking both title variants and authors. Historical impact awards and separate tracks are excluded.

## Refresh and preview

Use Python 3.10 or later in the repository directory.

```sh
python -m pip install requests beautifulsoup4
python build.py
python -m http.server 8000
```

Open [localhost:8000](http://localhost:8000/). The build reads the programme, the awards and three public bibliographic queries. To check a saved snapshot offline, pass `--programme` and `--awards` with the two HTML paths, and `--catalogue` with a JSON array combining the three Crossref result lists. Keep these source files outside the publication directory. The static explorer includes selected metadata only.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/ismar2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/ismar2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
