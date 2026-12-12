"""Build a standalone research report; does not edit the production website."""
import csv
import json
from html import escape as e
from pathlib import Path
from urllib.parse import urlsplit

OUT = Path(__file__).resolve().parent
BASE = 'https://users.ox.ac.uk/~croquet/'
content = json.loads((OUT / 'content.json').read_text(encoding='utf-8'))
notes = json.loads((OUT / 'review_notes.json').read_text(encoding='utf-8'))

page_notes = {
  1: 'Preserve dated championship, Cuppers and Varsity reports in the relevant archives. Retain the welcoming explanation of Club life; do not reinstate a maintenance-heavy homepage news feed.',
  2: 'Retain facilities, supplied equipment, online booking and access details. Use the user-confirmed fees and £6 deposit; do not restore the old form, early-bird claim or conflicting opening dates.',
  3: 'Strengthen the existing resource directory with descriptions, levels and maintained destinations. Preserve the distinction between introductory coaching, membership and national tournaments; confirm current offers and fees.',
  4: 'Keep the inclusive explanation of handicap fixtures. The old calendar says Maintenance and supplies no actual fixture list; do not import an imaginary calendar.',
  5: 'Retain captions, names, credits and original photographs. The new gallery is already more complete; add related result/report links rather than reverting the gallery.',
  6: 'Restore useful explanations of social evenings, coaching and progression. Do not copy its timetable or a guarantee that student championships are always in June.',
  7: 'Keep current and former committee terms clearly separated. Blank offices should not look like missing layout content; use maintained Club contact routes.',
  8: 'Retain named entrances, approximate distances, coordinates, map links and the no-public-parking statement. Make these easy to scan alongside the map.',
  9: 'Keep the gateway to the narrative history, primary references and Gazette material. Add a brief explanation of what each linked source contains.',
  10: 'Keep the actual downloadable documents, explicit legacy/current distinction and version dates. A generic copyright date is not a policy review date.',
  11: 'Preserve equipment return, guest, footwear and hut-security rules. Current deposit already corrected to £6; opening-day wording needs reconciliation.',
  12: 'Retain clear entry, draw, rules and reporting routes. Explain the format before season details. Preserve dated sponsorship in its season; do not present old round deadlines as current.',
  13: 'The old page is essentially a captains-PDF link. The new match-arranging guidance is an improvement; keep any seasonal contact directory explicitly dated and easy to replace.',
  14: 'Preserve the substantial buying advice. Separate Club borrowing from buying, make comparison symbols accessible and resolve the 3⅞-inch annotation. Avoid a live-price maintenance obligation.',
  15: 'Preserve the winners and named players. Explicitly flag missing 2025/2006 information and the unresolved 2019 winner; link to reports and draws by year.',
  16: 'Alias of the fixtures calendar. Record it as an alias, not an extra content page.',
  17: 'Preserve the full 2023 event record as historical. Add existing historical championship reports and results from the old homepage without making 2023 prices or accommodation promises current.',
  18: 'Missing from the new site. Preserve the 24 April 2022 demonstration with its players and explanation of commentary as a historical record, not an upcoming event.',
  19: 'Preserve the explanation, ability table and assessment exercise with technical review context. Confirm who currently assigns handicaps and avoid presenting old ranges as freshly verified governing-body rules.',
  20: 'The six-session index is valuable. Add short topic descriptions and intended ability to make it easier to choose a session.',
  21: 'Retain the dated 2026 result, venue and archive links. Add the broader explanation of the match and the route for interested players.',
  22: 'Keep links to results, players, honours, reports and photographs. Make their relationships by year more apparent without building a new storytelling feature.',
  23: 'Preserve every known result and missing year. Reconcile early score disagreements before generating definitive statistics; derive any cumulative totals from the verified records.',
  24: 'Retain the honours record and Full Blue footnote. Current award criteria should link to the appropriate authority, with the 2018 change clearly historical.',
  25: 'Another fixtures-calendar alias. Preserve a redirect in any future URL migration, rather than creating a third page.',
  26: 'Retain the full 2022 report, author, finalist photograph and sponsor thanks. Its 200 teams and 800 players are useful dated evidence for participation and partnerships.',
  27: 'Retain the full 2021 report, author and finalist names. The exceptional pandemic format must remain explicitly historical.',
  28: 'Keep this 2021/22 text labelled historical, with a prominent link to the current approved document. Do not turn old officer names into current contacts.',
  29: 'Keep the legacy constitution identified as such and link the current approved version. Preserve original wording; this review does not propose rewriting formal policy.',
  30: 'Retain the historical narrative and dates; use a few attributed facts within About. Replace relative phrases such as last century only in editorial framing, not in a purported verbatim original.',
  31: 'Retain the primary-source extracts and archive reference numbers. Distinguish the 1867 foundation account from earlier dates inferred by a later witness.',
  32: 'Keep four-player college-team explanation and beginner reassurance. Preserve 2026 as closed history; do not restore conflicting deadlines or an obsolete payment instruction.',
  33: 'Keep the substantive competition rules. The new terminology, metric corrections and decimal cross-references should be retained; do not replace them with the old errors.',
  34: 'Preserve the specific results, extension and dispute fields. Improve form labels/email templates using the maintained role contact; no new form backend is necessary.',
  35: 'Preserve all rounds, team IDs and outcomes in the archived 2013 draw. Improve table navigation without treating old captain email addresses as live contact instructions.',
  36: 'Preserve all rounds and results in the archived 2012 draw. Keep the final and winning team traceable from the winners table.',
  37: 'Priority recovery: the legacy page contains the full draw but the new version has an empty container. Compare actual draw rows after restoration, not just link validity.',
  38: 'Retain Robin Brown’s 2002 notes on pioneers and break continuity, with attribution and topic anchors. Link to this session from relevant existing coaching pages.',
  39: 'Retain notes on bringing in boundary balls and standard leaves, with their original technical context. Surface topic names in the coaching index.',
  40: 'Retain the detailed rush, croquet-stroke and peeling notes. A short topic index improves access without creating a replacement tutorial.',
  41: 'Retain penult-peel and three-ball-leave notes, preserving the emphasis on break control. Keep session sequencing and attribution.',
  42: 'Retain broken-play and defensive-tactics notes. Proofread editorial typos without silently changing technical advice.',
  43: 'Retain non-lift leaves, delayed peels and premature rover-peel notes. Keep links back to the intermediate index.',
  44: 'Retain match-format information but distinguish standing arrangements from the confirmed arrangements for any particular year. The old fixed start times are not a universal promise.',
  45: 'Keep the report directory, making external reports explicit. Connect reports to photographs, teams and results for the same year.',
  46: 'Preserve team members and handicaps as historical records, including substitutions. Do not silently standardise away meaningful differences in recorded names.',
  47: 'Retain Simon Hathrell’s full 2016 report and all photograph credits. This is an example of strong, specific original reporting already carried into the new site.',
  48: 'Retain the full 2015 report, Dr Ian Plummer’s authorship, sponsors and photo credits. Keep historical humour in its attributed context.',
  49: 'A short signpost to an external 2014 report; label publisher and destination instead of making a visitor think the local page contains the full report.',
  50: 'A short signpost to an external 2013 report; link it beside the result and team photograph.',
  51: 'A short signpost to an external 2012 report; retain the match date and identify the external source.',
  52: 'A short signpost to an external 2011 report; retain attribution and year links.',
  53: 'A short signpost to an external 2010 report; improve the descriptive link and avoid duplicate navigation detours.',
  54: 'A short signpost to an external 2009 report; keep it discoverable by year and publisher.',
  55: 'Retain Robert Wilkinson’s 2008 narrative, the 9–0 result and Hurlingham/Pol Roger acknowledgements as dated history.',
  56: 'Retain the full 2005 report and individual scores; separate team names and scores cleanly in tables and retain historical thanks.',
  57: 'Retain the 2004 report, team details and 9–0 result. Its date and outcome help reveal the incorrect heading on the supposed 2002 report.',
  58: 'Retain the 2003 team and detailed results, with Oxford/Cambridge column labels kept visible.',
  59: 'Priority verification: linked as 2002 but headed 2004. The score and personnel correspond to the 2002 record; verify the date before adding an explicit editorial correction.',
  60: 'Preserve source attribution to Chris Williams, the Gazette and Times archives. Resolve 1965/1967 discrepancies with the summary and apparent duplicated rows before calling the data definitive.',
  61: 'Preserve Ian Plummer’s dated 9 February 1984 account of the funding and sharing arrangement. Its finances and access conditions are historical, not current membership guidance.',
  62: 'Treat as retired 2026 payment instructions. Its closing date conflicts with the entry page; do not reactivate PayPal controls or repeat company promotional prose as operational information.',
  63: 'Retain the 1997 detailed scores and note that Cambridge names appear first. Distinguish score signs from modern table presentation.',
  64: 'A useful index to five 2017 mailshots, not a new publishing commitment. Use as a design/content reference and preserve only if an archive is desired.',
  65: 'Learn from the clear beginner invitation, supplied-equipment reassurance and college purchasing advice. Do not copy its £5 deposit, dates or numerical trivia as current information.',
  66: 'Learn from the mixture of photographs, myth clarification and relevant next steps. Its champion caption conflicts with the winners table; historical participation figures require explicit years.',
  67: 'Useful explanation of club nights, handicap fixtures and progressing beyond coaching. Do not copy named former captains, match dates, free-lunch expectations or the quiz as current Club promises.',
  68: 'Useful links to existing animations and a welcoming explanation of competitive play. Verify current destinations; historical Olympic claims and etiquette statements need checking before reuse.',
  69: 'Useful onward route to a home/vacation club and an explanation of continuing after introductory coaching. Do not republish exact angle calculations or old coaching times without review.'
}

def source_link(relative):
    return '<a href="' + e(BASE + relative, quote=True) + '">' + e(relative or 'Homepage') + '</a>'

recommendations = ''.join('<article class="recommendation"><p class="tag">' + e(r['priority']) + '</p><h3>' + str(i+1) + '. ' + e(r['title']) + '</h3><p>' + e(r['finding']) + '</p><p><strong>Proposal.</strong> ' + e(r['proposal']) + '</p><p><strong>Upkeep.</strong> ' + e(r['maintenance']) + '</p><p class="sources">Evidence: ' + ' · '.join(source_link(s) for s in r['sources']) + '</p></article>' for i,r in enumerate(notes['recommendations']))
discrepancies = ''.join('<tr><th scope="row">' + e(r[0]) + '</th><td>' + e(r[1]) + '</td><td>' + e(r[2]) + '<br>' + source_link(r[3]) + '</td></tr>' for r in notes['discrepancies'])
facts = ''.join('<tr><th scope="row">' + e(r[0]) + '</th><td>' + e(r[1]) + '<br>' + source_link(r[2]) + '</td><td>' + e(r[3]) + '</td><td>' + e(r[4]) + '</td></tr>' for r in notes['facts'])
pages = ''.join('<details id="page-' + str(i+1) + '"><summary>' + str(i+1).zfill(2) + ' · ' + e(r['url'].split('/~croquet/')[1] or 'Homepage') + '</summary><p>' + e(page_notes[i+1]) + '</p><p>' + source_link(r['url'].split('/~croquet/')[1]) + ' · <a href="' + e(r['text_file']) + '">Extracted text</a> · <a href="' + e(r['source_file']) + '">Source snapshot</a></p><p class="small">HTTP ' + str(r['status']) + ' · Main-content words: ' + str(r['legacy_words']) + ' · New-site equivalent: ' + e(r['local_path'] or 'No direct equivalent / alias') + '</p></details>' for i,r in enumerate(content))

with (OUT / 'fact-bank.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['topic','information_or_observation','source_url','suggested_destination','verification_status'])
    writer.writerows([[r[0],r[1],BASE+r[2],r[3],r[4]] for r in notes['facts']])

assets={}
for r in content:
    for image in r.get('images',[]):
        item=assets.setdefault(image['src'], {'url':image['src'],'type':'displayed image','alt':image['alt'],'referenced_by':set()})
        item['referenced_by'].add(r['url'])
    for link in r.get('links',[]):
        suffix=Path(urlsplit(link['url']).path).suffix.lower()
        if suffix in {'.pdf','.jpg','.jpeg','.png','.gif','.webp'}:
            item=assets.setdefault(link['url'], {'url':link['url'],'type':'linked PDF' if suffix=='.pdf' else 'linked image original','alt':link['text'],'referenced_by':set()})
            item['referenced_by'].add(r['url'])
with (OUT / 'asset-inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['url','type','alt_or_link_text','referenced_by','download_status'])
    for asset in sorted(assets.values(),key=lambda x:x['url']):
        writer.writerow([asset['url'],asset['type'],asset['alt'],' | '.join(sorted(asset['referenced_by'])),'Catalogued; not downloaded or individually verified in this audit'])

with (OUT / 'page-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['number','url','status','new_site_equivalent','review_note'])
    writer.writerows([[i+1,r['url'],r['status'],r['local_path'] or '',page_notes[i+1]] for i,r in enumerate(content)])

report = '''<!doctype html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OUACC — Legacy website content review</title><style>
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#172d46;background:#f5f4ef;font:17px/1.65 system-ui,sans-serif}header{padding:44px max(24px,calc((100vw - 1100px)/2));background:#042146;color:white}header p{max-width:780px;color:#d9e3ed}h1{font:42px/1.15 Georgia,serif;max-width:900px}h2{font:30px/1.25 Georgia,serif;margin-top:56px}h3{font-size:21px;line-height:1.35}main{max-width:1150px;margin:auto;padding:0 24px 60px}a{color:#154b78;text-underline-offset:3px}header a{color:#fff}nav{display:flex;flex-wrap:wrap;gap:12px 24px}nav a{padding:8px 0}p{max-width:85ch}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:28px}.stats div{background:white;border:1px solid #d9dedf;padding:20px}.stats strong{display:block;font:32px Georgia,serif}.tag{text-transform:uppercase;font-size:12px;letter-spacing:.08em;font-weight:700;color:#536174}.recommendation{padding:20px 0;border-top:1px solid #cbd3d8}.sources,.small{font-size:14px;color:#536174}.sources a{overflow-wrap:anywhere}.callout{border-left:4px solid #a96f09;padding:8px 20px;background:#fff}.table-wrap{overflow-x:auto;background:white;border:1px solid #d9dedf}table{width:100%;min-width:700px;border-collapse:collapse;font-size:15px}th,td{padding:16px;text-align:left;vertical-align:top;border-bottom:1px solid #d9dedf}thead th{background:#e6edf0}td a{overflow-wrap:anywhere}details{border-top:1px solid #cbd3d8;padding:16px 0}summary{font-weight:650;cursor:pointer;overflow-wrap:anywhere}details p{padding-left:20px}li{margin:8px 0}.files li a{font-weight:600}footer{padding:24px;background:#042146;color:#dae4eb;font-size:14px}@media(max-width:650px){h1{font-size:32px}header{padding:28px 24px}.stats{grid-template-columns:1fr 1fr}th,td{padding:12px}main{padding:0 18px 40px}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style><header><p class="tag" style="color:#e4af33">Research and migration brief · 12 December 2026</p><h1>Keep the depth.<br>Make it easier to use.</h1><p>The existing OUACC website contains a substantial practical and historical resource. The next improvement should restore useful detail and connect existing resources, while keeping the new design and the Club’s low-maintenance approach.</p><nav aria-label="Report contents"><a href="#scope">Coverage</a><a href="#recommendations">Recommendations</a><a href="#checks">Facts to resolve</a><a href="#bank">Content bank</a><a href="#pages">Every page</a><a href="#files">Research files</a></nav></header><main>
<div class="stats"><div><strong>69</strong>HTML URLs retrieved</div><div><strong>67</strong>distinct page texts</div><div><strong>35</strong>sourced content notes</div><div><strong>12</strong>recommendations</div></div>
<h2 id="scope">What was covered</h2><p>Followed every internal HTML anchor discovered from <a href="https://users.ox.ac.uk/~croquet/">the homepage</a>, and separately seeded the <a href="https://users.ox.ac.uk/~croquet/mailshot/">mailshot section</a> referenced earlier in this conversation. This retrieved 63 main-site URLs and six mailshot URLs, all returning HTTP 200. Three fixtures URLs contain the same main content, leaving 67 distinct page texts. The queue finished empty. Search-engine discovery revealed no additional HTML pages within this scope.</p>
<p>Each fetched page has a source snapshot, extracted text, links, image references and a review note. Main-content extraction found approximately 48,600 words across the 69 responses, including repeated aliases and historical draw entries. Compared these with local new-site equivalents; word counts indicate where to inspect, not content quality. Visually checked representative homepage, mailshot, equipment and directions layouts.</p>
<p>The crawl catalogued 110 distinct displayed-image URLs and six linked PDF URLs. Images, PDFs, external reports, forms, payment services and other websites were not recursively crawled or individually checked. PDF documents were catalogued, not reviewed page by page. Unlinked files, server-side includes and inaccessible server directories cannot be enumerated from public navigation. This is complete coverage of the discovered public HTML link graph, not a claim to know every file on the Oxford server.</p>
<div class="callout"><p><strong>Scope of this work:</strong> research and recommendations only. No production pages have been edited, no forms or payments submitted and nothing from this research pack has been committed, pushed or published. The earlier exclusions remain: no seasonal homepage news feature, no new first-visit guide, tutorial or curated archive storytelling project.</p></div>
<h2>What the old site does well</h2><p>It answers practical questions in concrete terms, shows real people and names them, explains how a beginner can become a Club player, and preserves detailed records rather than only summaries. The mailshots are particularly good at combining a welcoming invitation, useful advice, a photograph and a relevant link. The new typography, navigation, responsive images and sponsor rail provide a better setting for that substance.</p>
<p>Some earlier simplification went too far. An enquiry link is useful after a clear answer; it should not replace an answer we can reliably give. Conversely, stale event instructions and contradictory dates should not be restored simply to increase the word count.</p>
<h2 id="recommendations">Recommended improvements</h2>''' + recommendations + '''
<h2 id="checks">Specific facts and records to resolve</h2><p>These are editorial or record-integrity issues, not assumptions that the old text should override the approved new content. Keep original evidence when making a correction.</p><div class="table-wrap"><table><thead><tr><th>Issue</th><th>Evidence</th><th>Proposed treatment</th></tr></thead><tbody>''' + discrepancies + '''</tbody></table></div>
<h2 id="bank">Reusable content bank</h2><p>Each item has a source and a proposed destination. “Source statement” means found in the Club’s published material; it does not imply independent or current verification. Confirmed membership details take precedence over conflicting older pages.</p><div class="table-wrap"><table><thead><tr><th>Topic</th><th>Information and source</th><th>Destination</th><th>Status / limits</th></tr></thead><tbody>''' + facts + '''</tbody></table></div>
<h2>Suggested order of work</h2><ol><li>Recover the missing 2011 draw and preserve the omitted 2022 demonstration record.</li><li>Restore evergreen detail to About, Fixtures, Learn and Cuppers; make existing coaching material easier to select.</li><li>Resolve the opening-day, equipment-conversion, historical-score and report-heading issues with the appropriate sources.</li><li>Preserve the old homepage’s dated reports in existing event archives, keeping the homepage low maintenance.</li><li>Connect year records and confirm sponsor scope. Keep all current operational details in their existing central sources.</li></ol>
<h2 id="pages">Page-by-page review</h2><p>Every retrieved URL is listed, including the fixtures aliases. Expand a row for the specific finding and the captured evidence.</p>''' + pages + '''
<h2 id="files">Saved research files</h2><ul class="files"><li><a href="page-review.csv">Page-by-page findings (CSV)</a> — one record for every fetched URL.</li><li><a href="fact-bank.csv">Reusable content bank (CSV)</a> — 35 items with sources and verification status.</li><li><a href="page-inventory.csv">Page inventory (CSV)</a> — response status, matching new-site path and text files.</li><li><a href="asset-inventory.csv">Image and PDF reference inventory (CSV)</a> — referenced assets and pages that use them; not a download or availability check.</li><li><a href="content.json">Extracted content and metadata (JSON)</a> — full main text, headings, links, images and comparisons.</li><li><a href="inventory.json">Crawl inventory (JSON)</a> — responses and completed discovery queue.</li></ul>
<p class="small">The source snapshots and extracted texts are research material, including historical contacts and superseded instructions. They should not be published wholesale as current Club guidance. Original photo, article and document credits must be retained when migrating material.</p></main><footer>OUACC website research · Captured 12 December 2026 · Prepared for review, not published to the live site.</footer></html>'''
(OUT / 'review.html').write_text(report,encoding='utf-8')
(OUT / 'README.txt').write_text('OUACC legacy website review — 12 December 2026\n\nOpen review.html for findings, proposals, caveats and page-by-page notes.\n\nThe production site has not been changed by this research task. This folder is a local research pack, not content to publish wholesale. Sources contain historical personal contacts and superseded operational instructions.\n\nData files:\n- inventory.json: raw crawl metadata and link discovery results\n- content.json: extracted main content and local comparison\n- page-inventory.csv: all fetched URLs and corresponding local pages\n- page-review.csv: individual review note for each URL\n- fact-bank.csv: 35 source-attributed content notes\n- asset-inventory.csv: image/PDF references, not verified downloads\n- sources/: source HTML saved as UTF-8 text\n- pages/: readable extracted page text\n\nScripts:\n- crawl_site.py resumes the public HTML crawl; --refresh fetches the inventoried pages again\n- analyse_content.py extracts main content and comparison metadata\n- build_report.py creates the report and editorial inventories\n\nCrawler dependencies: Python 3 and lxml. No production website dependencies added.\n',encoding='utf-8')
print(f'Built review.html; {len(content)} page notes, {len(notes["facts"])} content-bank rows, {len(assets)} asset references.')
