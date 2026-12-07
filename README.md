# K-Beauty Export Radar

Static site showing South Korea's cosmetics exports by country and category, built from
Korea Customs Service open data (data.go.kr 15100475). A GitHub Action re-collects the
data on the 17th of each month, rebuilds the pages and deploys them to GitHub Pages.

- `scripts/collect.py` — pulls HS 33xx / 3304 exports for 62 countries (needs repo secret `KCS_KEY`)
- `scripts/build_site.py` — writes index, 30 country pages, sitemap.xml and robots.txt
- `raw/` — API response cache; `exports.csv` — flattened data
