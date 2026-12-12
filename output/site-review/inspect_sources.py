import json,re,sys
from pathlib import Path
from lxml import html
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
D=json.loads((P/'content.json').read_text(encoding='utf-8'))
for i in [0,17,22,36,45]:
 s=(P/D[i]['source_file']).read_text(encoding='utf-8')
 m=re.search(r'<!-- InstanceBeginEditable name="contents" -->(.*?)<!-- InstanceEndEditable -->',s,re.S)
 t=html.fromstring('<div>'+m[1]+'</div>' if m else s)
 print('\nPAGE',i,D[i]['url'])
 print('CHILDREN',[(x.tag,' '.join(x.text_content().split())[:100]) for x in t if isinstance(x.tag,str)][:45])
 print('IMAGES',[(x.get('src'),x.get('alt')) for x in t.xpath('.//img')])
 print('TABLES',[(len(x.xpath('.//tr')),[' '.join(c.text_content().split()) for c in x.xpath('.//tr')[0]]) for x in t.xpath('.//table')][:5])
 print('H2',[(x.get('id'),x.text_content()) for x in t.xpath('.//h2')])
