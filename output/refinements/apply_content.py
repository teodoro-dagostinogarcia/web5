"""One-off content refinements; recurring values are rendered from data/club.json."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[2]
def read(p):return (R/p).read_text(encoding='utf-8')
def write(p,s):(R/p).write_text(s,encoding='utf-8')
def replace_article(p,body):
 s=read(p);s,n=re.subn(r'(<article class="content">).*?(</article>)',lambda m:m[1]+'\n'+body+'\n'+m[2],s,count=1,flags=re.S);assert n==1;write(p,s)
write('_includes/footer.html','''<footer class="site-footer">
  <div class="footer-shell">
    <div class="footer-tools">
      <form action="{{root}}search.html" class="footer-search" method="get">
        <label class="visually-hidden" for="footer-search">Search the OUACC website</label>
        <input id="footer-search" name="q" type="search" placeholder="Search OUACC">
        <button type="submit" aria-label="Search OUACC">Search</button>
      </form>
      <div class="footer-mailing">
        <a class="button button-outline light" href="{{mailing_list_url}}" data-club-mailing="true" aria-describedby="footer-mailing-help">Join the mailing list</a>
        <p id="footer-mailing-help">{{mailing_list_instructions}}</p>
      </div>
    </div>
    <div class="footer-main">
      <section class="footer-identity" aria-labelledby="footer-contact">
        <div class="footer-brand">OUACC</div>
        <h2 id="footer-contact">Contact the Club</h2>
        <a class="contact-email" data-club-contact="true" href="mailto:{{email}}">{{email}}</a>
        <p><a href="{{root}}oucc/directions.html">University Parks courts, Oxford</a></p>
        <p>{{social_links}}</p>
      </section>
      <nav class="footer-column" aria-label="Club">
        <h2>The Club</h2><a href="{{root}}oucc/about.html">About the Club</a><a href="{{root}}oucc/committee.html">Committee</a><a href="{{root}}oucc/join.html">Membership</a><a href="{{root}}oucc/history.html">History</a><a href="{{root}}oucc/directions.html">Find us</a>
      </nav>
      <nav class="footer-column" aria-label="Play and competitions">
        <h2>Play</h2><a href="{{root}}coaching/howtoplay.html">Learn to play</a><a href="{{root}}college/equipment.html">Equipment</a><a href="{{root}}fixtures/index.html">Fixtures</a><a href="{{root}}college/cuppersintro.html">Croquet Cuppers</a><a href="{{root}}varsity/index.html">Varsity</a>
      </nav>
      <nav class="footer-column" aria-label="Members and community">
        <h2>Members and community</h2><a href="{{root}}members.html">Member resources</a><a href="{{root}}oucc/documents.html">Club documents</a><a href="{{root}}oucc/byelaws.html">Court byelaws</a><a href="{{root}}alumni.html">Alumni</a><a href="{{root}}partnerships.html">Partnerships and enquiries</a>
      </nav>
    </div>
    <div class="partner-banner"><span class="partner-label">With thanks</span><div class="partner-logos">{{footer_sponsors}}</div></div>
    <div class="footer-note">© 2026 Oxford University Association Croquet Club</div>
  </div>
</footer>
''')

s=read('index.html').replace('Croquet Club ,','Croquet Club,')
s=s.replace('Join the Club\n','Explore membership\n',1)
s=re.sub(r'href="mailto:interested-2026-ouacc-subscribe@maillist.ox.ac.uk\?subject=subscribe"', 'data-club-mailing="true" aria-describedby="home-mailing-help" href="mailto:interested-2026-ouacc-subscribe@maillist.ox.ac.uk?subject=subscribe"',s,count=1)
s=s.replace('    <div class="home-photo">','      <p class="home-mailing-help" id="home-mailing-help"><!-- CLUB:mailing_list_instructions -->Send the prepared email, then follow any confirmation instructions you receive.<!-- /CLUB:mailing_list_instructions --></p>\n    <div class="home-photo">',1)
# Keep the helper inside the copy column, not as an extra hero grid cell.
s=s.replace('    </div>\n\n      <p class="home-mailing-help"','      <p class="home-mailing-help"',1)
s=s.replace('<!-- /CLUB:mailing_list_instructions --></p>\n    <div class="home-photo">','<!-- /CLUB:mailing_list_instructions --></p>\n    </div>\n    <div class="home-photo">',1)
s,n=re.subn(r'<div aria-label="Quick links" class="home-strip">.*?</div>\s*</div>', '<!-- BEGIN SHARED KEY-FACTS --><!-- END SHARED KEY-FACTS -->',s,count=1,flags=re.S);assert n==1
s=s.replace('  <div class="three-grid">','  <p class="game-introduction">In Association Croquet, players earn extra strokes to build breaks, taking their balls through a sequence of hoops before pegging out.</p>\n\n  <div class="three-grid">',1)
# Swap the existing destinations and labels, retaining primary/secondary styling.
start=s.index('<div class="feature-actions">');end=s.index('</div>',start)
s=s[:start]+'''<div class="feature-actions">
        <a class="button button-solid light" href="oucc/directions.html">Find us</a>
        <a class="button button-outline light" data-club-booking="true" href="https://croquetbooking.com/book/index.php?view=day&amp;area=1&amp;room=1&amp;site=53">Member court booking (external)</a>
      '''+s[end:]
for name,caption in [('winners-cuppers-2026','Cuppers winners, 2026. Photo: Francis Law.'),('varsity-1983','Oxford Varsity team, 1983 — from the Club archive.'),('coaching-7dd5','Coaching at the University Parks courts.')]:
 pattern=r'(<div class="news-card-media">\s*<img[^>]*'+name+r'[^>]*>\s*</div>)'
 s,n=re.subn(pattern,lambda m:m[1]+'\n      <p class="card-caption">'+caption+'</p>',s,count=1,flags=re.S);assert n==1,name
write('index.html',s)

# One combined partnership destination; keep the old address as an immediate redirect.
benefits=re.search(r'<article class="content">(.*?)</article>',read('partnerships/benefits.html'),re.S)[1]
benefits=re.sub(r'<figure.*?</figure>','',benefits,count=1,flags=re.S)
benefits=benefits.replace('<h2 ','<h3 ').replace('</h2>','</h3>')
s=read('partnerships.html')
s=re.sub(r'<h2 id="partner-with-ouacc">.*?</article>',lambda m:'<h2 id="partner-with-ouacc">Partner with OUACC</h2>'+benefits+'</article>',s,count=1,flags=re.S)
write('partnerships.html',s)
replace_article('partnerships/benefits.html','<p><a href="../partnerships.html#partner-with-ouacc">Explore partnership opportunities and contact the Club</a>.</p>')
# All website links use the combined destination, preserving the old file for incoming links.
for p in R.rglob('*.html'):
 if any(x.startswith('.') or x in {'output','node_modules'} for x in p.relative_to(R).parts):continue
 s=p.read_text(encoding='utf-8')
 s=s.replace('href="partnerships/benefits.html"','href="partnerships.html#partner-with-ouacc"')
 s=s.replace('href="../partnerships/benefits.html"','href="../partnerships.html#partner-with-ouacc"')
 p.write_text(s,encoding='utf-8')

# Retain all recorded season details in the archive, without the unreliable generic draw link.
p='college/cuppersintro.html';s=read(p)
match=re.search(r'<details class="archive-details"><summary>2026 competition record</summary>(.*?)</details>',s,re.S)
assert match
record=match[1]
record=re.sub(r'<p><a href="http://www.oxfordcroquet.com/oucc/">.*?</p>','',record,count=1,flags=re.S)
record='<section id="competition-2026"><h2>2026 competition record</h2>'+record+'<p>The entry fee was £4 per team. New 4 won the competition; the winning players are listed in the table above.</p></section>'
archive=read('college/cuppersarchive.html').replace('</article>',record+'\n</article>',1)
write('college/cuppersarchive.html',archive)
s=s[:match.start()]+'<p><a href="cuppersarchive.html#competition-2026">View the 2026 competition record</a>.</p>'+s[match.end():]
s=re.sub(r'<div class="partner-note">.*?</div>','',s,count=1,flags=re.S)
status='<p class="competition-status"><strong>Next competition.</strong> <!-- CLUB:cuppers_status -->Entry dates and fees for the next competition have not yet been announced.<!-- /CLUB:cuppers_status --> <a data-club-contact="true" href="mailto:croquet.club@studentclubs.ox.ac.uk?subject=Cuppers%20entry">Ask the Cuppers Director about entry</a>.</p>'
s=s.replace('<article class="content">','<article class="content">\n'+status,1)
facts='<dl class="cuppers-facts"><div><dt>Format</dt><dd>Four players, two doubles pairs</dd></div><div><dt>Season</dt><dd>Trinity term</dd></div><div><dt>Contact</dt><dd><a href="cuppersresults.html#contact-the-cuppers-director">Cuppers Director</a></dd></div></dl>'
s=s.replace('<div class="action-links">',facts+'\n<div class="action-links">',1)
write(p,s)
p='college/cupperssignup.html';s=read(p).replace('<article class="content">','<article class="content">\n'+status,1)
s=s.replace('<p>The 2026 entry fee was £4 per team. Its entry deadline has passed.</p>','<p><a href="cuppersarchive.html#competition-2026">View the closed 2026 competition record</a>.</p>')
write(p,s)

# More descriptive, visibly accurate image wording.
p='oucc/about.html';s=read(p).replace('Players on the croquet lawn.','A player lines up a stroke beside a hoop.');write(p,s)
# Booking access is for members; identify the external destination where the action occurs.
p='members.html';s=read(p).replace('>Book a court</a>','>Member court booking (external)</a>');write(p,s)
print('Refined homepage, footer, partnerships and Cuppers copy.')
