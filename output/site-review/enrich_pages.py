"""Apply evergreen copy and transparent source corrections to existing pages."""
import json,re,sys
from pathlib import Path
from html import escape
from lxml import html
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.stdout.reconfigure(encoding='utf-8')
def read(p):return (ROOT/p).read_text(encoding='utf-8')
def write(p,s):(ROOT/p).write_text(s,encoding='utf-8')
def body(p,content):
 s=read(p);s,n=re.subn(r'(<article class="content">).*?(</article>)',lambda m:m[1]+'\n'+content.strip()+'\n'+m[2],s,count=1,flags=re.S);assert n==1,p;write(p,s)
def add(p,content):write(p,read(p).replace('</article>',content+'\n</article>',1))
def email(subject,label):return '<a data-club-contact="true" href="mailto:croquet.club@studentclubs.ox.ac.uk?subject='+subject+'">'+label+'</a>'
opens='<!-- CLUB:season_opens -->on the first day of Trinity term<!-- /CLUB:season_opens -->'
night='<!-- CLUB:club_night -->Wednesdays from 5 pm<!-- /CLUB:club_night -->'

s=read('oucc/about.html')
s=re.sub(r'<h2 id="club-evenings">.*?(?=<h2 id="subscriptions">)',f'''<h2 id="club-evenings">Club evenings</h2>
<p>Club night is {night} during the playing season. It is a chance to meet other members, find a game and ask more experienced players for advice. You can play socially or use the evening to practise for a match; you do not have to be an experienced competitor to join in.</p>
<p>The courts open {opens}. Use the <a href="../members.html">member resources page</a> for booking and access information, and check court availability before playing.</p>
<h2 id="beginners-evenings">Beginners’ coaching</h2>
<p>Introductory coaching helps new players learn the strokes, hoop running and how to put a turn together. The Club supplies the equipment; bring flat-soled shoes. Sessions at the start of the season have also helped college players prepare for Cuppers.</p>
<p>See <a href="../coaching/howtoplay.html">learning resources and coaching information</a>, or {email('Beginners%20coaching','ask about the next introductory sessions')} before attending. Coaching dates are confirmed separately from the regular club night.</p>
<h2 id="representing-oxford">Playing for Oxford</h2>
<p>The Club’s <a href="../fixtures/index.html">fixtures</a> include games for different standards. Handicap play gives a less experienced player extra turns, so a new member can enjoy a competitive game against a stronger opponent. Student members can also work towards the <a href="../varsity/index.html">Varsity Match against Cambridge</a>.</p>
<h2 id="our-history">Part of Oxford since 1867</h2>
<p>The Club’s <a href="history/history1.html">historical account</a> records its foundation in May 1867 under Mark Pattison, Rector of Lincoln College, and the development of croquet in the University Parks. It records Sue Foden’s Varsity appearance in 1978 and the adoption of “Association” in the Club’s name in 2016.</p>
''',s,flags=re.S)
s=s.replace('( <a href="directions.html">how to find us</a> )','(<a href="directions.html">how to find us</a>)')
write('oucc/about.html',s)

add('fixtures/index.html',f'''<h2 id="first-fixture">Your first Club fixture</h2>
<p>You do not need to wait until you are an expert to express an interest. Tell the Captain how much you have played, whether you have a handicap and when you are available. The Captain can advise which matches are suitable and explain selection, travel and the format for the day.</p>
<p>In a handicap game, the player with the higher handicap receives extra turns, called bisques. This lets players of different standards compete; other fixtures use level play. Read <a href="../coaching/handicapping.html">how handicaps work</a> or {email('First%20Club%20fixture','ask about a suitable fixture')}.</p>
<h2 id="meet-other-players">Meet other players</h2><p>Club night is {night} during the playing season. It is a useful way to find practice partners, meet teammates and ask about matches. Check bookings and court conditions before visiting.</p>''')

learn=f'''<p class="lead">Association Croquet combines accurate strokes with tactics and break-building. Start with a short explanation of the game, then learn by playing and practising with others.</p>
<p>Club equipment is supplied. You only need flat-soled shoes to protect the courts; there is no need to buy a mallet before trying the game.</p>
<h2 id="learning-the-game">New to croquet</h2>
<figure class="archive-photo court-diagram"><a href="https://oxfordcroquet.org/coach/simplified/"><img src="../images/lawn.gif" alt="Association Croquet court showing the hoops, peg and route of play" width="321" height="400"></a><figcaption>A court has six hoops and a centre peg. The hoops are played in a set sequence.</figcaption></figure>
<ul class="resource-list"><li><a href="https://www.croquetengland.org.uk/play-association-croquet/">Association Croquet explained — Croquet England</a><p>A first introduction to the game and how points are scored.</p></li>
<li><a href="https://oxfordcroquet.org/coach/simplified/">Simplified laws — Oxford Croquet</a><p>A concise account of turns, extra strokes and the route around the court.</p></li>
<li><a href="../college/howtoplay.pdf">Synopsis of the game (PDF)</a><p>The Club’s existing printable introduction, useful beside the court. For Cuppers, also read the <a href="../college/cuppersrules.html">competition rules</a>.</p></li></ul>
<h2 id="coaching">Learn at the courts</h2><p>Introductory coaching covers the basic strokes, hoop running and how to link shots into a break. The Club has offered sessions for new players and college Cuppers teams at the start of the season. {email('Beginners%20coaching','Contact the Club for the next coaching dates')} before attending; the regular club night is {night} during the playing season.</p>
<p>For an example of how spectators can follow a game, see the archived <a href="demomatch.html">2022 demonstration-match announcement</a>. Current sessions are arranged separately.</p>
<h2 id="improving-your-game">Improving your game</h2><ul class="resource-list"><li><a href="intermediate.html">Intermediate coaching notes</a><p>Six detailed sessions on break-building, leaves, croquet strokes and peeling, originally given by Robin Brown in Trinity term 2002. Best suited to players already familiar with the basic strokes.</p></li>
<li><a href="handicapping.html">Handicaps and progress</a><p>How extra turns help different standards compete, with the Club’s assessment notes.</p></li>
<li><a href="https://oxfordcroquet.org/coach/">Oxford Croquet coaching library</a><p>Existing beginners’ notes, tactical articles and more advanced material by topic.</p></li></ul>
<p>The book <cite>Know the Game: Croquet</cite> is another introduction recommended in the Club’s earlier coaching material; check your college library for a copy.</p>
<h2 id="laws-and-competition">Laws and competition</h2><p>The <a href="https://www.croquet.org.uk/?p=games/association/laws/7th">Laws of Association Croquet</a> give the full rules. College Cuppers has its own <a href="../college/cuppersrules.html">competition conditions</a>; follow those when arranging a Cuppers match.</p>
<p>When you are ready to play more often, <a href="../oucc/join.html">Club membership</a> provides access to the courts and equipment. <a href="../fixtures/index.html">Club fixtures</a> offer another way to gain experience. For national tournament information and current membership options, use <a href="https://www.croquetengland.org.uk/join-us/">Croquet England</a>.</p>
<p>For college purchases or your own mallet, see the <a href="../college/equipment.html">equipment guide</a>.</p>'''
body('coaching/howtoplay.html',learn);body('coaching/index.html',learn)

sessions=[('Break-building and pioneers','Maintaining four-ball breaks, improving pioneer positions and changing the pivot.', ['reinforcing-and-replacing-poor-pioneers','setting-pioneers-more-accurately','4-ball-break-pioneer-positions','3-ball-break-pioneer-positions']),
('Boundary balls and standard leaves','Bringing balls into play, setting early pioneers and constructing standard leaves.',[]),
('Strokes, rushes and peeling','Developing repeatable croquet strokes, the rover peel, straight doubles and hoop-and-roquet situations.',[]),
('Penult peels and three-ball leaves','Planning the penult peel while maintaining control of the break.',[]),
('Defensive play','Judging whether to attempt a break, setting useful leaves and choosing shots when out of the innings.',[]),
('Non-lift leaves and delayed peels','Further leaves, non-standard peels and early opportunities for the rover peel.',[])]
items=[]
for n,(title,desc,_) in enumerate(sessions,1):
 path=f'coaching/intermediate/intcoach{n:02}.html';tree=html.fromstring(read(path))
 topics=[]
 for h in tree.xpath('//main//h2|//main//h3'):
  label=' '.join(h.text_content().split())
  if h.get('id') and not label.startswith('Session'):topics.append(f'<a href="intermediate/intcoach{n:02}.html#{h.get("id")}">{escape(label)}</a>')
 items.append(f'<section><h2 id="session-{n}"><a href="intermediate/intcoach{n:02}.html">Session {n}: {title}</a></h2><p>{desc}</p><p class="archive-related">'+ ' · '.join(topics)+'</p></section>')
body('coaching/intermediate.html',f'''<p class="lead">Detailed notes for players who can already play the basic strokes and want to build longer breaks and improve their tactics.</p><p>These six sessions were given by Robin Brown to OUACC members in Trinity term 2002, originally for players around handicap 4–14. The notes retain their technical and historical context; consult the <a href="https://www.croquet.org.uk/?p=games/association/laws/7th">current published laws</a> for rules questions.</p><p>New to the sport? Start with <a href="howtoplay.html">the introductory resources</a>. For individual or group coaching, {email('Intermediate%20coaching','contact the Club about arrangements')}.</p>'''+''.join(items))

equipment=f'''<p class="lead">Club members can use the equipment at the University Parks courts. You do not need to buy your own mallet to join or learn.</p><p>This guide is for colleges replacing shared kit and players considering a personal mallet. It brings together the Club’s practical advice and links to Croquet England’s buying guides. Prices, stock and membership discounts change, so check them with suppliers before ordering.</p>
<h2 id="college-equipment">Choosing equipment for a college</h2><p>Buy for regular use by players of different experience. A complete set is convenient, but replacing individual missing or worn items can give better value. Check what is included: four balls, suitable mallets, six hoops, a centre peg and clips. Storage and spare parts also matter.</p>
<div class="table-scroll" role="region" aria-label="College equipment checklist: horizontal scrolling available" tabindex="0"><table><caption>What to check before ordering</caption><thead><tr><th scope="col">Item</th><th scope="col">What matters</th><th scope="col">Buying advice</th></tr></thead><tbody>
<tr><th scope="row">Balls</th><td>Consistent size, weight, bounce and condition.</td><td>Choose 16 oz (approximately 454 g) balls for play with standard-weight equipment. Low-weight garden balls behave differently. Check current approval where championship play is intended.</td></tr>
<tr><th scope="row">Mallets</th><td>Comfortable length and weight, durable shafts and replaceable parts.</td><td>A mixture of lengths can suit a shared set. Carbon-fibre shafts can be a useful durable option; check repair arrangements rather than buying on price alone.</td></tr>
<tr><th scope="row">Hoops</th><td>Sturdy construction, suitable internal gap and secure setting.</td><td>Solid metal hoops are generally a better long-term purchase than thin wire or lightweight tube hoops. Check the internal gap separately from the outside width.</td></tr>
<tr><th scope="row">Accessories</th><td>Peg, clips, setting mallet and storage.</td><td>Replace missing essentials and keep the kit dry and together. Check delivery charges and any import costs before comparing totals.</td></tr></tbody></table></div>
<p>For college Cuppers, read <a href="cuppersrules.html#rule-2">Rule 2 on equipment</a>. Club equipment must stay at the University courts except for official Club matches; it cannot be borrowed for Cuppers matches in colleges.</p>
<h2 id="balls">Balls</h2><p>The Club’s earlier guide emphasised that a set described as “regulation size and weight” may still differ in bounce and playing quality. Ask the supplier what standard the balls meet. <a href="https://www.croquetengland.org.uk/choosing-croquet-balls/">Croquet England’s ball guide</a> explains the choices, and its <a href="https://www.croquetengland.org.uk/shop/">shop</a> lists the products currently available.</p>
<h2 id="mallets">Choosing a personal mallet</h2><p>Try different mallets before buying. Length, weight, grip and head shape affect how comfortable and repeatable your swing feels. {email('Equipment%20advice','Ask the Club for advice')} if you are unsure.</p>
<dl class="fact-list"><dt>Handle length</dt><dd>A 36-inch mallet is about 91 cm long; 38 inches is about 97 cm. These are examples, not a fitting rule. Your stance and grip matter more than height alone.</dd>
<dt>Weight</dt><dd>Around 3 lb (1.36 kg) is a common starting point. Try the weight on both gentle and longer strokes before choosing.</dd>
<dt>Shaft and grip</dt><dd>Check comfort, balance, durability and the availability of replacement shafts or grips. Shared college kit needs to withstand frequent handling.</dd>
<dt>Head</dt><dd>A longer head may resist twisting but is easier to catch on the ground. Croquet England suggests heads around 9–10 inches for beginners; choose a design you can swing cleanly.</dd></dl>
<p>Read <a href="https://www.croquetengland.org.uk/choosing-a-croquet-mallet-2/">Croquet England’s mallet guide</a> and the specialist <a href="https://oxfordcroquet.org/equip/">Oxford Croquet equipment articles</a> for fuller explanations.</p>
<h2 id="hoops">Hoops and measurements</h2><p>Compare the internal hoop gap with the balls you will use. For Cuppers, the competition rules specify the clearance beyond the ball’s diameter; a supplier’s overall hoop dimensions are not a substitute for that measurement.</p><p>The earlier guide contained an incorrect conversion: 3⅞ inches is approximately <strong>9.84 cm</strong>, not 7.7 cm. Croquet England’s <a href="https://www.croquetengland.org.uk/product/george-wood-4-player-hurlingham-croquet-set/">Hurlingham set listing</a> describes its hoops as 3⅞ inches (about 10 cm) wide. Confirm with the supplier whether a quoted width is internal or external.</p>
<p>See <a href="https://www.croquetengland.org.uk/choosing-croquet-hoops/">Croquet England’s hoop guide</a> for construction and setting considerations.</p>
<h2 id="suppliers">Suppliers and quotations</h2><p>The <a href="https://www.croquetengland.org.uk/shop/">Croquet England Shop</a> supplies equipment and advice. Ask for a quotation for a college purchase and check any applicable membership discount directly; no discount or product price is guaranteed here. Specialist mallet makers can also advise on fit, repairs and delivery times.</p>
<details class="archive-details"><summary>Earlier Club buying guide — April 2026</summary><p>The <a href="https://users.ox.ac.uk/~croquet/college/equipment.shtml">original guide</a> records the Club’s model comparisons and prices from April 2026. Treat those as historical examples. This page retains its selection advice, corrects the conversion above and directs readers to suppliers for current specifications and quotations.</p></details>'''
body('college/equipment.html',equipment)

directions=f'''<p class="lead">The Club’s two courts are in the University Parks, behind the Science Area. Use the walking directions below to reach the courts from either nearby entrance.</p>
<figure class="archive-photo"><img src="../images/parkmap.gif" width="960" height="959" alt="University Parks map showing the OUACC courts near the southern edge"><figcaption>The courts are marked on this University Parks map. The walking directions below describe the two approaches.</figcaption></figure>
<h2 id="walking">On foot</h2><dl class="fact-list"><dt>Keble Road entrance, off Parks Road</dt><dd>Take the right-hand path, then turn right at the fork. The courts are on your right after approximately 240 m.</dd><dt>Linacre entrance, South Lodge</dt><dd>Keep left for approximately 200 m. The courts are on your left.</dd></dl>
<h2 id="map-links">Open a map</h2><ul><li><a href="https://www.google.com/maps/search/?api=1&amp;query=51.7601804%2C-1.2530324">Find the OUACC courts on Google Maps</a></li><li><a href="https://maps.apple.com/?ll=51.7601804,-1.2530324&amp;q=OUACC%20courts">Find the OUACC courts on Apple Maps</a></li><li><a href="https://what3words.com/body.ears.feeds">what3words: body.ears.feeds</a></li></ul><p>Coordinates: 51.7601804, −1.2530324 (latitude, longitude).</p>
<h2 id="parking">Parking and access</h2><p><strong>There is no public parking in the University Parks.</strong> The nearest stated entrance postcode is OX1 3JA, for South Lodge on South Parks Road/St Cross Road; it is an entrance reference, not a parking location.</p><p>Visiting teams should {email('Visiting%20team%20access','ask the Club about access arrangements')} in advance. Exceptional parking arrangements depend on other activities in the Parks and cannot be guaranteed.</p><p>Members should use the <a href="../members.html">booking and access information</a> and read the <a href="byelaws.html">court byelaws</a> before playing.</p>'''
body('oucc/directions.html',directions)

add('members.html',f'''<h2 id="club-night">Club night and the playing season</h2><p>The courts open {opens}. Club night is {night} during the playing season: an opportunity to meet other players and find a game. Bookings, matches, coaching and court conditions may affect availability.</p><h2 id="guests-and-equipment">Guests and equipment</h2><p>Read the <a href="oucc/byelaws.html#guests">guest conditions</a> before inviting anyone to play. Return balls, mallets, hoops, clips and chairs to the hut after use, and secure its door and window when you leave. Report damage promptly to the Club.</p><p>Use <a href="oucc/directions.html">Find us</a> for entrance directions and map links.</p>''')
add('oucc/join.html',f'''<h2 id="season-and-club-night">The season and club night</h2><p>The courts open {opens}, subject to court conditions and bookings. Club night is {night} during the playing season. It is a chance to meet other members and find a game.</p><p>Before playing, read the <a href="byelaws.html">court byelaws</a>, including <a href="byelaws.html#guests">guest conditions</a>. See <a href="../members.html">Member resources</a> for booking, hut access and equipment care.</p>''')
s=read('oucc/byelaws.html')
s=re.sub(r'The (?:lawns|courts) are open for play from Sunday of 0th week Trinity\s*term until 30th September\.',f'The courts open {opens} and remain open until 30 September, subject to court conditions.',s)
s=s.replace('<strong>Guests.</strong>','<strong id="guests">Guests.</strong>')
if 'id="guests"' not in s:s=s.replace('Guests.','<span id="guests">Guests.</span>',1)
write('oucc/byelaws.html',s)

add('college/cuppersintro.html','''<h2 id="captains-checklist">From entry to result</h2><ol><li><a href="cupperssignup.html">Check entry arrangements</a> and assemble four eligible players from your college or hall.</li><li>Find your team in the published draw. <a href="cupperscaptains.html">Contact the opposing captain and arrange both doubles games</a> before the round deadline.</li><li>Agree the venue and any permitted local rules in advance. Check your college’s kit using the <a href="equipment.html">equipment guide</a>.</li><li><a href="cuppersresults.html#results">Report the result</a> promptly, including both team IDs and the scores.</li><li>If there is a problem, use the <a href="cuppersresults.html#extensions">extension</a> or <a href="cuppersresults.html#disputes">dispute route</a> rather than waiting until the deadline.</li></ol><p>The <a href="cuppersrules.html">competition rules</a> govern eligibility, substitutions, deadlines and use of the University courts. The <a href="cuppersfaq.html">FAQ</a> answers common playing questions.</p><p><a href="reports/previous-finals.html">Read past Cuppers reports and see finalist photographs</a>.</p>''')
s=read('college/cuppersintro.html');s=s.replace('<summary>2026 competition record</summary>','<summary>2026 competition record</summary><p>Croquet Cuppers 2026 was supported by Sipsmith as Official Drinks Partner. Croquet England is the Club’s current sponsor.</p>');write('college/cuppersintro.html',s)

# Explicit unknown records, rather than unexplained empty winner cells.
s=read('college/cuppersarchive.html')
s=re.sub(r'(<td><strong>(?:2025|2006)</strong></td>\s*)<td></td>',r'\1<td>Not recorded</td>',s)
s=s.replace('Jesus 1 or New 1','Unresolved: Jesus 1 or New 1')
write('college/cuppersarchive.html',s)
add('college/cuppersarchive.html','''<h2 id="reports">Reports and photographs</h2><ul><li><a href="reports/previous-finals.html">2018 and 2021–2024 accounts from the former homepage</a></li><li><a href="reports/2022/index.html">Full 2022 report</a></li><li><a href="reports/2021/index.html">Full 2021 report</a></li></ul><p>“Not recorded” means the winner has not been established in the Club’s available record. The 2019 entry remains unresolved; please send any correction with a supporting source.</p>''')
add('fixtures/studentchamps.html','''<h2 id="past-championships">Past championships</h2><p><a href="reports/student-championships.html">Read the 2017, 2018, 2021 and 2023–2025 championship accounts and photograph captions</a> preserved from the former Club homepage.</p><p>The 2025 account records Charlie Sharpe as singles winner, and Charlie Sharpe and Teodoro D’Agostino as doubles winners. Event conditions, entry fees, eligibility and accommodation details in older records apply to those events only.</p>''')
add('varsity/archive.html','''<h2 id="year-records">Follow a year through the archive</h2><p>The <a href="varsity_results.html">results table</a> links each recorded year to its available team, photographs and report. The <a href="reports/homepage-records.html">former homepage’s match accounts</a> preserve shorter reports and captions from 2017–2025.</p>''')
add('varsity/index.html','''<h2 id="about-the-match">About the match</h2><p>Oxford and Cambridge students compete in singles and doubles Association Croquet. The <a href="rules.html">standing match arrangements</a> describe six singles and three doubles, with substitutions possible between sessions.</p><p>Interested in playing? Contact the Club about <a href="../fixtures/index.html">fixtures and selection</a>. See the <a href="halfblue.html">honours record</a> for past Half Blues and Full Blues; eligibility and awards are subject to the relevant University criteria.</p><p><a href="varsity_results.html">Explore results with related teams, photographs and reports</a>.</p>''')

body('partnerships.html','''<p class="lead">Croquet England is the Club’s current sponsor. We are grateful for its support for student croquet at Oxford.</p><h2 id="our-partners">Our current sponsor</h2><div class="partner-note"><h3 id="croquet-england">Croquet England</h3><p>Croquet England is the sport’s national governing body in England. Its support for Cuppers helps introduce college players to Association Croquet, alongside its wider coaching resources and equipment advice.</p><p><a href="https://www.croquetengland.org.uk/">Visit Croquet England</a>.</p></div><h2 id="student-croquet">Supporting participation</h2><p>The <a href="college/reports/2022/index.html">2022 Cuppers report</a> records 200 teams and 800 participants. It describes beginners learning through coaching and college matches, with four finalists going on to represent Oxford in that year’s Varsity Match.</p><p>Those are recorded figures for 2022, rather than an annual attendance promise. The Club’s <a href="oucc/history.html">history</a> and <a href="varsity/archive.html">sporting archive</a> document a longer contribution to the game.</p><h2 id="past-support">Support in earlier seasons</h2><p>We retain thanks to earlier supporters within the events they supported. Sipsmith was named Official Drinks Partner for Cuppers 2026. The 2022 report thanks the Oxford Wine Company, Oxford Artisan Distillery and Croquet Association; Varsity reports acknowledge Hurlingham’s hospitality and event supporters. Prime Find was acknowledged on the former website.</p><p>These historical acknowledgements do not describe current sponsorships. See <a href="college/cuppersarchive.html">Cuppers records</a> and <a href="varsity/matchreports.html">Varsity reports</a> for their original context.</p><h2 id="partner-with-ouacc">Partner with OUACC</h2><p>Read <a href="partnerships/benefits.html">how to discuss a partnership with the Club</a>.</p>''')

# Correct a proven report heading while retaining a visible editorial record.
s=read('varsity/reports/varsity_02.html')
s=s.replace('The 2004 Varsity Match (20.6.2004)','The 2002 Varsity Match (20 June 2002)')
s=s.replace('<article class="content">','<article class="content"><div class="archive-note"><p>Editorial correction: the former page incorrectly headed this report “2004”. The <a href="https://www.croquet.org.uk/?Action=NewsByDate&amp;Year=2002&amp;p=press%2Fnews">Croquet Association’s 2002 news archive</a> records Cambridge’s win on 20 June 2002. The original match account and scores are retained below.</p></div>',1)
write('varsity/reports/varsity_02.html',s)
s=read('varsity/reports/varsity_1960s.html')
s=s.replace('<article class="content">','<article class="content"><div class="archive-note"><p>Source check: the <a href="https://www.croquet.org.uk/?Issue=82&amp;Service=Gazette&amp;Year=1965&amp;pup=y#page=4">August 1965 Croquet Gazette, issue 82, printed page 4</a> confirms Cambridge’s 6–0 win with three unfinished games. The 1967 score remains disputed: the summary lists 8–1 while this transcription says 7–2 and repeats three 1965 entries. Those lines are preserved as received, pending verification, and should not be treated as a verified 1967 doubles record.</p></div>',1)
write('varsity/reports/varsity_1960s.html',s)

# Point terse legacy signposts to their publisher with meaningful labels.
for path in (ROOT/'varsity/reports').glob('varsity_*.html'):
 if path.name in {'varsity_02.html','varsity_1960s.html'}:continue
 s=path.read_text(encoding='utf-8')
 s=re.sub(r'(<a\b[^>]*href="https?://(?:www\.)?angliacroquet\.uk[^\"]*"[^>]*>)here(</a>)',r'\1read Simon Hathrell’s report on Anglia Croquet\2',s)
 path.write_text(s,encoding='utf-8')

# Ensure technical advice is distinguished from official current procedures.
s=read('coaching/handicapping.html').replace('<article class="content">','<article class="content"><p>The Club notes below explain handicap play and give a guide to progress. For formal procedures, see <a href="https://www.croquet.org.uk/?p=games/association/handicapping">Croquet England’s Association Croquet handicap guidance</a>. '+email('Handicap%20assessment','Contact the Club for an assessment')+'.</p>',1)
write('coaching/handicapping.html',s)

# Only link to real photographs, rather than empty year headings.
records=json.loads(read('data/varsity.json'));photo=html.fromstring(read('varsity/photos.html'))
for r in records:
 section=photo.xpath('//*[@id="year'+str(r['year'])+'"]')
 r['photographs']=bool(section and section[0].xpath('.//img'))
write('data/varsity.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print('Enriched practical pages, coaching, event archives and source corrections.')
