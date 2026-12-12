import collections,json,re,sys
from pathlib import Path
from lxml import html
R=Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding='utf-8')
data=json.loads((R/'output/site-review/content.json').read_text(encoding='utf-8'))
for row in data:
 rel=row.get('local_path')
 if not rel or not any(t in rel for t in ['/reports/','/history/','/intermediate/','cuppersdraw']):continue
 t=html.fromstring((R/rel).read_text(encoding='utf-8'))
 main=t.xpath('//main')[0].text_content()
 old=collections.Counter(re.findall(r'\b\d+(?:[.:-]\d+)*\b',row['main_text']))
 new=collections.Counter(re.findall(r'\b\d+(?:[.:-]\d+)*\b',main))
 missing=old-new
 if sum(missing.values())>4:print(rel,'missing',dict(missing))
