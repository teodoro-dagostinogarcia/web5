import json
from pathlib import Path
from lxml import html
R=Path(__file__).resolve().parents[2]
p=R/'data/varsity.json'
rows=json.loads(p.read_text(encoding='utf-8'))
tree=html.fromstring((R/'varsity/photos.html').read_text(encoding='utf-8'))
for row in rows:
    section=tree.xpath('//*[@id="year'+str(row['year'])+'"]/ancestor-or-self::section[1]')
    row['photographs']=bool(section and section[0].xpath('.//img'))
p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'college/cuppersintro.html'
s=p.read_text(encoding='utf-8').replace('cuppersresults.html#results','cuppersresults.html#report-a-result').replace('cuppersresults.html#extensions','cuppersresults.html#request-an-extension').replace('cuppersresults.html#disputes','cuppersresults.html#request-a-review')
p.write_text(s,encoding='utf-8')
p=R/'college/cuppersresults.html'
p.write_text(p.read_text(encoding='utf-8').replace('Cuppers%202026','Cuppers'),encoding='utf-8')
