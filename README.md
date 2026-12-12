# OUACC website

This repository contains the static website served by GitHub Pages. The committed
HTML files are the published pages; no server-side code or JavaScript fetch is
needed to display the header and footer.

## Editing pages

Edit page content directly in its HTML file, outside the `BEGIN SHARED` and
`END SHARED` comments. Edit the shared navigation and footer in
`_includes/header.html` and `_includes/footer.html`.

After editing a page or a shared template, run:

```sh
python scripts/update_site.py
```

The script updates the shared regions in every page, adjusts relative links for
each folder depth, highlights the page's section, and marks current-page links.
It also regenerates the search index, sitemap and robots file. Commit the updated
HTML and metadata alongside the template or content changes so GitHub Pages
serves the complete update. Python 3's standard library is sufficient.

To check that generated files are current without changing anything:

```sh
python scripts/update_site.py --check
```

New pages need one shared header region and one shared footer region. Copy an
existing page at a similar folder depth as a starting point. Sections are selected
by folder in `section_for()` in the script. Update `SITE_URL` there if the site's
published address changes, and update the base URL in `404.html` to match.

## Local preview

```sh
python -m http.server 8000
```

Open <http://localhost:8000/>. The error page uses the GitHub Pages `/web5/` base
path, so its assets require that prefix when previewing an actual nested 404.

## Images and external links

`images/ouacc-crest.png` is the small web crest. `OUCC_CREST.png` remains the
full-resolution source for print. Preserve the source's aspect ratio when
exporting another size.

Coaching and reference links use the maintained `oxfordcroquet.org` site. The
historical Cuppers draws remain linked to the original `.com` service because
the new site's tournament page explicitly says old draws were not transferred.
That legacy service presented a certificate error during the December 2026
check, so those draws could not be verified. Do not change their domain without
locating the actual migrated records.
