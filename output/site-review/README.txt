OUACC legacy website review — 12 December 2026

Open review.html for findings, proposals, caveats and page-by-page notes.

The production site has not been changed by this research task. This folder is a local research pack, not content to publish wholesale. Sources contain historical personal contacts and superseded operational instructions.

Data files:
- inventory.json: raw crawl metadata and link discovery results
- content.json: extracted main content and local comparison
- page-inventory.csv: all fetched URLs and corresponding local pages
- page-review.csv: individual review note for each URL
- fact-bank.csv: 35 source-attributed content notes
- asset-inventory.csv: image/PDF references, not verified downloads
- sources/: source HTML saved as UTF-8 text
- pages/: readable extracted page text

Scripts:
- crawl_site.py resumes the public HTML crawl; --refresh fetches the inventoried pages again
- analyse_content.py extracts main content and comparison metadata
- build_report.py creates the report and editorial inventories

Crawler dependencies: Python 3 and lxml. No production website dependencies added.
