"""Exercise shared updates in memory, without altering Club data or generated pages."""
import copy,hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'scripts'))
import update_site as site
before=hashlib.sha256((R/'data/club.json').read_bytes()).hexdigest()
site.CLUB=copy.deepcopy(site.CLUB)
for fee in site.CLUB['membership']['fees']:
 if fee['category']=='Oxford University student':fee['price']=99
site.CLUB['email']='review@example.invalid'
site.CLUB['season']['club_night']='Test club night'
site.CLUB['mailing_list']['subscribe_email']='review-list@example.invalid'
site.CLUB['mailing_list']['instructions']='Test subscription instructions.'
site.CLUB['cuppers']['entry_status']='Test entry status.'
templates={name:(R/'_includes'/f'{name}.html').read_text(encoding='utf-8') for name in ['header','footer','sponsor','membership','key-facts']}
for relative in ['index.html','oucc/join.html','college/cuppersintro.html','college/cupperssignup.html','college/archive/cuppersdraw2011.html']:
 source=(R/relative).read_text(encoding='utf-8')
 rendered=site.render_page(source,relative,templates)
 assert 'review@example.invalid' in rendered
 assert 'mailto:review-list@example.invalid?subject=subscribe' in rendered
 assert 'Test subscription instructions.' in rendered
 assert rendered==site.render_page(rendered,relative,templates),'Non-idempotent rendering'
 if relative=='index.html':
  assert 'From £99' in rendered and 'Test club night' in rendered
 if relative.startswith('college/cuppers'):
  assert 'Test entry status.' in rendered
 if '/archive/' in relative:
  assert 'href="../../members.html"' in rendered
assert hashlib.sha256((R/'data/club.json').read_bytes()).hexdigest()==before
print('PASS: fee, club-night, contact, subscription and Cuppers updates propagate; nested paths and repeated rendering are stable. Club data unchanged.')
