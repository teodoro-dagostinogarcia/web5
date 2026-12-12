import copy,json,re
from pathlib import Path
from lxml import html,etree
R=Path(__file__).resolve().parents[2];O=R/'output/site-review'
data=json.loads((O/'content.json').read_text(encoding='utf-8'))
raw=(O/data[13]['source_file']).read_text(encoding='utf-8')
doc=html.fromstring(raw)
table=next(t for t in doc.xpath('//table') if 'Family Croquet Set' in t.text_content() and not t.xpath('.//table'))
table=copy.deepcopy(table)
for el in table.iter():
 if not isinstance(el.tag,str):continue
 if el.tag=='font':el.tag='span'
 for k in list(el.attrib):
  if k not in {'href','rowspan','colspan'}:del el.attrib[k]
 if el.tag in {'td','th'}:
  for child in el.iter():
   if child.text:child.text=child.text.replace('❌','Avoid: ').replace('✖','Less suitable: ').replace('✅','Preferred: ').replace('✔','Acceptable: ')
  # Correct the erroneous annotation, without inventing a hoop specification.
  for child in el.iter():
   if child.text:child.text=child.text.replace('Likely should read 7.7 cm','3⅞ inches is 9.84 cm; confirm internal gap with supplier')
caption=etree.Element('caption');caption.text='Archived Club set comparison — April 2026 prices, not current quotations';table.insert(0,caption)
rows=table.xpath('.//tr')
for i,cell in enumerate(rows[0]):
 cell.tag='th';cell.set('scope','col')
 if i==0 and not cell.text_content().strip():cell.text='Set'
for row in rows[1:]:
 cells=row.xpath('./td|./th')
 if cells:cells[0].tag='th';cells[0].set('scope','row')
block='<p>For reference, the following comparison preserves the earlier guide’s set choices and price examples. Availability, prices and discounts are historical. Recommendation labels describe the April 2026 guide; confirm specifications and obtain a fresh quotation before buying.</p><div class="table-scroll" role="region" aria-label="Archived April 2026 set comparison: horizontal scrolling available" tabindex="0">'+html.tostring(table,encoding='unicode')+'</div>'
p=R/'college/equipment.html';s=p.read_text(encoding='utf-8')
s,n=re.subn(r'(<details class="archive-details"><summary>Earlier Club buying guide.*?</summary><p>.*?</p>).*?(</details>)',lambda m:m[1]+block+m[2],s,count=1,flags=re.S)
assert n==1
s='\n'.join(x.rstrip() for x in s.splitlines())+'\n';p.write_text(s,encoding='utf-8')
print('Preserved',len(rows)-1,'archived set comparisons.')
