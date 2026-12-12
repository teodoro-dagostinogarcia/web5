import copy,json,re
from pathlib import Path
from lxml import html
R=Path(__file__).resolve().parents[2];O=R/'output/site-review'
for year in [2011,2012,2013]:
 p=R/f'college/archive/cuppersdraw{year}.html';s=p.read_text(encoding='utf-8')
 s=re.sub(r'<title>.*?</title>',f'<title>Cuppers draw, {year} | OUACC</title>',s,count=1,flags=re.S)
 s=re.sub(r'<h1>.*?</h1>',f'<h1>Cuppers draw, {year}</h1>',s,count=1,flags=re.S)
 if year==2011:
  data=json.loads((O/'content.json').read_text(encoding='utf-8'))
  raw=(O/data[36]['source_file']).read_text(encoding='utf-8')
  fragment=re.search(r'<!-- InstanceBeginEditable name="contents" -->(.*?)<!-- InstanceEndEditable -->',raw,re.S)[1]
  t=html.fromstring('<div>'+fragment+'</div>')
  paragraphs=[]
  for node in t:
   if node.tag=='div' and node.xpath('.//table'):break
   if node.tag not in {'p','center'} or not node.text_content().strip():continue
   node=copy.deepcopy(node)
   if node.tag=='center':node.tag='p'
   for el in node.iter():
    if not isinstance(el.tag,str):continue
    if el.tag=='font':el.tag='span'
    for key in list(el.attrib):
     if key not in {'href'}:del el.attrib[key]
    if el.get('href'):el.set('href',el.get('href').replace('.shtml','.html'))
   paragraphs.append(html.tostring(node,encoding='unicode'))
  instructions='<details class="archive-details"><summary>Original 2011 tournament instructions</summary>'+''.join(paragraphs)+'</details>'
  s=s.replace('<div class="table-scroll"',instructions+'\n<div class="table-scroll"',1)
  # Give the restored stage headings proper table semantics.
  s=re.sub(r'(<caption>.*?</caption>)\s*(<tr>.*?</tr>)',r'\1<thead>\2</thead>',s,count=1,flags=re.S)
 s='\n'.join(line.rstrip() for line in s.splitlines())+'\n'
 p.write_text(s,encoding='utf-8')
