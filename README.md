# OUACC website

The repository contains the static website served by GitHub Pages. Complete HTML
pages are committed, including their shared headers, footers, fee tables and
sponsor acknowledgements. Ordinary page rendering needs Python 3's standard
library only; the published pages need no application server.

## Editing and checking

Edit page content outside the `BEGIN SHARED` / `END SHARED` regions. Then run:

```sh
python scripts/update_site.py
python scripts/update_site.py --check
python scripts/check_site.py
```

Commit the regenerated HTML and search metadata with the source change. The
GitHub Actions check repeats these checks and JavaScript syntax checks on pushes
and pull requests. It does not change the existing Pages deployment settings.

The checker covers local links (including filename capitalisation), anchors,
empty links, visible placeholder text, image dimensions, responsive assets and
coverage of all available root-level Varsity team photographs. Browser checks
are still needed after layout or interaction changes.

## Shared information

- `data/club.json`: the Club email, court booking address, confirmed membership
  fees, key deposit, application-opening period, court-opening wording, club night
  and current sponsor artwork. The Club confirmed that courts open on the first
  day of Trinity term, club night is Wednesday at 5 pm, and Croquet England is
  the only current sponsor.
- `data/varsity.json`: recorded results, players and available year resources.
  Shared result/team tables, report links and photograph cross-links are generated
  from this file. Keep disputed records explicitly qualified and cite corrections.
- `data/archive-integrity.json`: row counts and cell-text fingerprints for the
  restored 2011 draw and the 1997/2005 Varsity score records. Update only after
  checking an intentional correction against its recorded source.
- `_includes/header.html`: primary navigation and current-section tokens.
- `_includes/footer.html`: footer links and partner acknowledgement.
- `_includes/sponsor.html`: the side acknowledgement; it moves beneath the main
  content on narrow screens and contains no duplicated section menu.
- `_includes/membership.html`: the shared membership fee table.

The renderer assigns the page family and active menu section by path. It adjusts
relative links for every folder depth. The `data-club-contact` and
`data-club-booking` attributes keep current contact and booking links connected
to the shared data. `CLUB` comment markers update isolated membership facts.
Historical individual email addresses and archived fees remain historical.

The old homepage's dated accounts are preserved in three static archive pages:
`fixtures/reports/student-championships.html`,
`college/reports/previous-finals.html` and
`varsity/reports/homepage-records.html`. These are existing historical records,
not a live news feed. The 2022 demonstration announcement is also preserved as
`coaching/demomatch.html`. Keep original names, captions and credits; distinguish
an editorial correction from the original narrative.

Source checks made on 12 December 2026 confirmed the 1965 Varsity score as 6–0
in the contemporary Croquet Gazette (August 1965, issue 82, PDF page 4), and
the 2002 match date as 20 June in the Croquet Association's news archive. The
1967 score and the 1968–1969 entries remain qualified because the available
records conflict. Do not calculate definitive cumulative totals from them.

For a new page, copy a page of the same type, retaining one shared header and
footer region and, on interior pages, the shared sponsor region. Update
`page_family()` / `section_for()` when adding a new category. If the published
address changes, update `SITE_URL` and the base URL in `404.html`.

## Layout and editorial conventions

The site has reading, practical and archive layouts. Keep the Oxford blue,
ivory, green and restrained gold palette. Typography, spacing, buttons, tables,
notices and focus styles are defined together in `ouacc-modern.css`.

Use British English and sentence case for ordinary headings. Preserve proper
names, quoted material, results and the substance of historical records. Prefer
descriptive link labels, complete dates and clear membership periods.

Use `page-photo` for a deliberate editorial crop and `archive-photo` for team
photographs, records or diagrams whose full image should remain visible.
Captions and credits remain visible. Logos use their supplied artwork, their
original aspect ratios and a plain background. Wrap wide data tables in a
labelled `table-scroll` region. Short practical pages do not need contents lists;
long articles use a collapsible contents block. The photo archive has its own
year browser.

The homepage retains its established sections. There are no seasonal news slots,
rotating archive stories or additional first-visit/tutorial features to maintain.
Time-specific competition information is labelled as an archive; practical pages
provide a working enquiry route when no current form or fixture list is supplied.

## Photographs and fonts

Original photographs and `OUCC_CREST.png` are preserved. The web crest is
`images/ouacc-crest.png`. Display photographs use responsive WebP variants in
`images/optimised/`, with provenance and dimensions in `data/images.json`.
Original-resolution archive images remain available through their links.

After adding or changing photographs, use Python with Pillow installed:

```sh
python scripts/optimise_assets.py
python scripts/update_site.py
python scripts/check_site.py
```

The asset script rebuilds only changed sources. The site renderer adds intrinsic
image dimensions, responsive sources, asynchronous decoding and lazy loading;
the homepage hero loads eagerly. Do not remove `data-source` from an optimised
image, as it identifies the original for future regeneration.

The local WOFF fonts are Latin subsets of the existing Inter and Libre
Baskerville sources, with distinct internal family names and `font-display: swap`.
Their licence and attribution are in `fonts/LICENSE.txt`. They do not require
requests to Google Fonts.

## Preview and release checks

```sh
python -m http.server 8000
```

Open <http://localhost:8000/>. The error page uses the Pages `/web5/` base path,
which needs a matching local prefix when testing a nested 404.

After a design change, check a narrow phone, a tablet and a desktop. Verify the
membership enquiry and fee table, Cuppers rules and contact routes, booking link,
map links, archive year navigation, original-photo links and search. Check menu
opening/closing, Escape, keyboard focus and scrolling tables. Logos and team
photographs must retain their proportions; page content must not overflow at
320 CSS pixels. Check enlarged text and colour contrast as well as screenshots.

## Legacy external services

Coaching and reference links use the maintained `oxfordcroquet.org` site. Old
Cuppers draws remain on the original `.com` service: the maintained tournament
page says they were not transferred. That service presented a certificate error
during the December 2026 check. Do not change those domains without locating the
actual migrated records.
