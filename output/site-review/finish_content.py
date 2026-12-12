import hashlib,json,re,sys
from html import unescape
from pathlib import Path
from lxml import html
R=Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding='utf-8')
p=R/'college/archive/cuppersdraw2011.html'
s=p.read_text(encoding='utf-8')
s='\n'.join(line.rstrip() for line in s.splitlines())+'\n'
p.write_text(s,encoding='utf-8')
table=re.search(r'<table class="knockout-draw">.*?</table>',s,re.S)[0]
cells=[' '.join(unescape(re.sub(r'<[^>]+>',' ',c)).split()) for c in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',table,re.S)]
integrity={'college/archive/cuppersdraw2011.html':{'table_class':'knockout-draw','rows':len(re.findall(r'<tr\b',table)),'cell_text_sha256':hashlib.sha256('\n'.join(cells).encode()).hexdigest(),'source':'https://users.ox.ac.uk/~croquet/college/archive/cuppersdraw2011.shtml'}}
(R/'data/archive-integrity.json').write_text(json.dumps(integrity,indent=2)+'\n',encoding='utf-8')
# Standardise ordinary spelling in restored accounts, preserving names and facts.
for relative in ['fixtures/reports/student-championships.html','college/reports/previous-finals.html','varsity/reports/homepage-records.html']:
 p=R/relative;s=p.read_text(encoding='utf-8').replace('practicing','practising').replace('practiced','practised')
 p.write_text(s,encoding='utf-8')
# Add one optional resource in the side rail; no duplicated menus or random content.
p=R/'_includes/sponsor.html';s=p.read_text(encoding='utf-8')
s=s.replace('</aside>','  <p class="sponsor-resource">New to the sport? <a href="{{root}}coaching/howtoplay.html">Explore learning resources</a>.</p>\n</aside>')
p.write_text(s,encoding='utf-8')
print('Archive integrity baseline:',integrity)
