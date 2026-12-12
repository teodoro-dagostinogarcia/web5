import copy,hashlib,json,re
from html import unescape
from html import escape
from pathlib import Path
from lxml import html,etree
R=Path(__file__).resolve().parents[2];O=R/'output/site-review'
data=json.loads((O/'content.json').read_text(encoding='utf-8'))
integrity=json.loads((R/'data/archive-integrity.json').read_text(encoding='utf-8'))
for idx,year in [(55,2005),(62,1997)]:
 raw=(O/data[idx]['source_file']).read_text(encoding='utf-8')
 m=re.search(r'<!-- InstanceBeginEditable name="contents" -->(.*?)<!-- InstanceEndEditable -->',raw,re.S)
 t=html.fromstring('<div>'+m[1]+'</div>')
 tables=t.xpath('.//table')
 if tables:
  assert len(tables)==1,(year,len(tables))
  table=copy.deepcopy(tables[0]);table.set('class','match-scores')
 else:
  scores=re.split(r'Results:.*?</h2>',m[1],maxsplit=1,flags=re.S)[1].split('<center>')[0]
  lines=[' '.join(unescape(re.sub(r'<[^>]+>',' ',line)).split()) for line in re.split(r'<br\s*/?>',scores)]
  lines=[line for line in lines if line]
  assert len(lines)==(10 if year==1997 else 9),(year,lines)
  table=html.fromstring('<table class="match-scores"><thead><tr><th scope="col">Game</th><th scope="col">Result as recorded</th></tr></thead><tbody>'+''.join('<tr><th scope="row">'+('Singles '+str(i+1) if i<6 else 'Doubles '+str(i-5) if i<9 else 'Overall')+'</th><td>'+escape(line)+'</td></tr>' for i,line in enumerate(lines))+'</tbody></table>')
 for el in table.iter():
  if not isinstance(el.tag,str):continue
  for key in list(el.attrib):
   if not (el is table and key=='class') and key not in {'rowspan','colspan'}:del el.attrib[key]
  if el.tag=='font':el.tag='span'
 caption=etree.Element('caption');caption.text=f'{year} match scores — '+('Oxford' if year==2005 else 'Cambridge')+' names first';table.insert(0,caption)
 rendered=html.tostring(table,encoding='unicode')
 cells=[' '.join(unescape(re.sub(r'<[^>]+>',' ',c)).split()) for c in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',rendered,re.S)]
 rel=f'varsity/reports/varsity_{str(year)[-2:]}.html';p=R/rel;s=p.read_text(encoding='utf-8')
 # Existing prose remains; replace the incomplete score fragment.
 heading=re.search(r'<h2[^>]*id="results[^"]*"[^>]*>.*?</h2>',s,re.S)
 assert heading,(year,'missing results heading')
 start=heading.start();end=s.index('</article>',start)
 old_id=re.search(r'id="([^"]+)"',heading[0])[1]
 note='<p>The 1997 source gives an overall Cambridge 5–4 win but does not explicitly identify the winner of each individual game. The score lines below are reproduced without inferring individual winners.</p>' if year==1997 else ''
 s=s[:start]+f'<h2 id="{old_id}">Match scores, {year}</h2><p>Original individual scores, restored from the <a href="{data[idx]["url"]}">Club’s published report</a>.</p>'+note+f'<div class="table-scroll" role="region" aria-label="{year} match scores: horizontal scrolling available" tabindex="0">'+rendered+'</div>\n'+s[end:]
 s='\n'.join(line.rstrip() for line in s.splitlines())+'\n';p.write_text(s,encoding='utf-8')
 integrity[rel]={'table_class':'match-scores','rows':len(table.xpath('.//tr')),'cell_text_sha256':hashlib.sha256('\n'.join(cells).encode()).hexdigest(),'source':data[idx]['url']}
 print(year,len(table.xpath('.//tr')),'restored score rows')
(R/'data/archive-integrity.json').write_text(json.dumps(integrity,indent=2)+'\n',encoding='utf-8')
