import hashlib,json,re,sys
from pathlib import Path
from html import unescape
from lxml import html
R=Path(__file__).resolve().parents[2];O=R/'output/site-review'
sys.stdout.reconfigure(encoding='utf-8')
corpus=json.loads((O/'content.json').read_text(encoding='utf-8'))
def cells(s):return [' '.join(unescape(re.sub(r'<[^>]+>',' ',c)).split()) for c in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',s,re.S)]
original=(O/corpus[36]['source_file']).read_text(encoding='utf-8')
old=html.fromstring(original).xpath('//table[.//td[contains(@class,"xl")]]')
# The spreadsheet is the last table nested inside the old page layout.
tables=html.fromstring(original).xpath('//table')
old_table=next(t for t in tables if len(t.xpath('./tr|./tbody/tr'))==551)
new_source=(R/'college/archive/cuppersdraw2011.html').read_text(encoding='utf-8')
new_table=re.search(r'<table class="knockout-draw">.*?</table>',new_source,re.S)[0]
assert cells(html.tostring(old_table,encoding='unicode'))==cells(new_table),'2011 draw cell content differs from original'
print('PASS: all 2011 draw cell text matches the original source (551 rows).')
records=json.loads((R/'data/varsity.json').read_text(encoding='utf-8'))
assert len(records)==len({r['year'] for r in records})
assert next(r for r in records if r['year']==1965)['score'].startswith('6')
assert 'Disputed' in next(r for r in records if r['year']==1967)['score']
assert sum(r['photographs'] for r in records)>25
for filename,n in [('fixtures/reports/student-championships.html',6),('college/reports/previous-finals.html',5),('varsity/reports/homepage-records.html',7)]:
 tree=html.fromstring((R/filename).read_text(encoding='utf-8'))
 assert len(tree.xpath('//main//section[@class="archive-year"]'))==n
 assert not tree.xpath('//main//img[starts-with(@src,"http")]'),'Non-local photograph'
 print('PASS:',filename,n,'accounts;',len(tree.xpath('//main//img')),'local photographs')
print('PASS: source qualifications and Varsity/photo coverage.')
