"""One-off, source-attributed restoration and content enrichment."""
import copy,json,os,re,sys
from pathlib import Path
from html import escape as esc
from urllib.parse import urljoin,urlsplit,unquote
from lxml import html,etree

sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
CORPUS=json.loads((OUT/'content.json').read_text(encoding='utf-8'))
BASE='https://users.ox.ac.uk/~croquet/'

def read(path): return (ROOT/path).read_text(encoding='utf-8')
def write(path,s):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def article(path,body):
 s=read(path)
 s,n=re.subn(r'(<article class="content">).*?(</article>)',lambda m:m[1]+'\n'+body.strip()+'\n'+m[2],s,count=1,flags=re.S)
 assert n==1,path
 write(path,s)
def page(path,title,dek,body):
 prefix='../'*(len(Path(path).parts)-1)
 write(path,f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | OUACC</title><meta name="description" content="{esc(dek,quote=True)}">
<link rel="icon" href="{prefix}favico.ico"><link rel="stylesheet" href="{prefix}ouacc-modern.css"><script defer src="{prefix}ouacc.js"></script></head>
<body data-site-root="{prefix}"><a class="skip-link" href="#main-content">Skip to content</a>
<!-- BEGIN SHARED HEADER --><!-- END SHARED HEADER -->
<div class="page-shell"><nav class="breadcrumb" aria-label="Breadcrumb"></nav>
<section class="page-hero"><h1>{esc(title)}</h1><p class="hero-dek">{esc(dek)}</p><div class="ornament"></div></section>
<div class="page-grid"><main class="content-wrap" id="main-content"><article class="content">{body}</article></main>
<!-- BEGIN SHARED SPONSOR --><!-- END SHARED SPONSOR -->
</div></div><!-- BEGIN SHARED FOOTER --><!-- END SHARED FOOTER --></body></html>''')
def original(i):
 s=(OUT/CORPUS[i]['source_file']).read_text(encoding='utf-8')
 m=re.search(r'<!-- InstanceBeginEditable name="contents" -->(.*?)<!-- InstanceEndEditable -->',s,re.S)
 return html.fromstring('<div>'+m[1]+'</div>' if m else s)
def normalise_url(value,source,target):
 p=urlsplit(urljoin(source,value))
 if p.hostname=='users.ox.ac.uk' and unquote(p.path).startswith('/~croquet/'):
  rel=unquote(p.path).split('/~croquet/')[1].replace('.shtml','.html') or 'index.html'
  if rel.endswith('/'): rel+='index.html'
  if (ROOT/rel).is_file() or rel in {'coaching/demomatch.html'}:
   return os.path.relpath(ROOT/rel,(ROOT/target).parent).replace('\\','/')+('?' + p.query if p.query else '')+('#'+p.fragment if p.fragment else '')
 return urljoin(source,value)
def clean(element,source,target):
 t=copy.deepcopy(element)
 for x in list(t.xpath('.//script|.//style|.//link|.//iframe|.//form|.//input|.//center')):
  if x.tag=='center' and '©' not in x.text_content():x.tag='div'
  else:x.drop_tree()
 for x in list(t.xpath('.//comment()')):x.getparent().remove(x)
 for x in list(t.iter()):
  if not isinstance(x.tag,str):continue
  if x.tag in {'font','center'}:x.tag='span'
  for k in list(x.attrib):
   if k not in {'href','src','alt','rowspan','colspan','id','name','title'}:del x.attrib[k]
  for k in ['src','href']:
   if x.get(k):x.set(k,normalise_url(x.get(k),source,target))
  if x.tag=='img':
   path=(ROOT/target).parent/unquote(x.get('src',''))
   if not urlsplit(x.get('src','')).scheme and path.is_file():
    from PIL import Image
    with Image.open(path) as im:w,h=im.size
    x.set('width',str(w));x.set('height',str(h))
   x.set('alt',x.get('alt','Archived Club photograph'))
 for x in list(t.xpath('.//p')):
  if not x.text_content().strip() and not x.xpath('.//img|.//a[@id]|.//a[@name]'):x.drop_tree()
 return t
def markup(t):return html.tostring(t,encoding='unicode',method='html')
def inner(t):return (t.text or '')+''.join(markup(x) for x in t)
def contact(subject,label):return f'<a href="mailto:croquet.club@studentclubs.ox.ac.uk?subject={subject}" data-club-contact="true">{label}</a>'
def region(label,body):return f'<div class="table-scroll" role="region" aria-label="{label}: horizontal scrolling available" tabindex="0">{body}</div>'

# The original spreadsheet-derived draw was lost entirely in the conversion.
draw=clean(original(36),CORPUS[36]['url'],'college/archive/cuppersdraw2011.html')
table=draw.xpath('.//table')[0];table.set('class','knockout-draw')
for c in table.xpath('.//tr')[0]:c.tag='th';c.set('scope','col')
caption=etree.Element('caption');caption.text='Cuppers 2011 draw and recorded results';table.insert(0,caption)
article('college/archive/cuppersdraw2011.html','''<div class="archive-note"><p>Historical draw, last updated 19 June 2011. Team contacts, deadlines and instructions below belong to the 2011 competition.</p></div>
<p>St Edmund Hall 1 won the 2011 competition. The archived draw records the late rounds first, followed by earlier pairings. Scroll across the table to follow a round.</p>'''+region('Cuppers 2011 draw',markup(table))+f'<p class="archive-related">Source: <a href="{CORPUS[36]["url"]}">original Club draw</a>. <a href="../cuppersarchive.html">All Cuppers winners and draws</a>.</p>')

# Preserve the demonstration, clearly past tense and dated.
page('coaching/demomatch.html','Demonstration match, 2022','An archived introduction to Association Croquet at the University Parks courts.',f'''<div class="archive-note"><p>Historical event: 24 April 2022, 2 pm. This is a record of the advertised demonstration, not a forthcoming coaching session.</p></div>
<p>The Club advertised a demonstration match between two of its leading players at the University Parks courts. Expert commentary and a printed summary of the laws helped spectators follow the tactics and strokes.</p>
<h2 id="players">The players</h2><ul><li>Mark Baker, St Edmund Hall: handicap 5; Club Captain, 2018–2021.</li><li>Teddy Wilmot-Sitwell, Jesus: handicap 8; Club Captain at the time of the event.</li></ul>
<p>The original preview described a meeting between an experienced former Captain and his successor. Handicaps and roles above are those recorded in the 2022 announcement.</p>
<p><a href="howtoplay.html">Explore learning resources</a> or {contact('Coaching','enquire about current coaching')}. See <a href="../oucc/directions.html">Find us</a> for directions to the courts.</p>
<p class="archive-related">Source: <a href="{CORPUS[17]["url"]}">the Club’s original demonstration announcement</a>.</p>''')

# Split existing homepage reports by subject; preserve their words and captions.
home=original(0)
groups={'Student Championships':('fixtures/reports/student-championships.html','Student Championships archive'),
        'Varsity':('varsity/reports/homepage-records.html','Varsity match accounts'),
        'Cuppers':('college/reports/previous-finals.html','Cuppers reports and photographs')}
blocks={k:[] for k in groups};current=None;year=None
for node in home:
 if node.tag=='h2':
  title=' '.join(node.text_content().split());current=next((k for k in groups if k in title),None)
  year=re.search(r'20\d{2}',title)
  if current and year:blocks[current].append((year[0],[]))
 elif current and year and node.tag not in {'center','h1'}:blocks[current][-1][1].append(node)
for key,(target,title) in groups.items():
 sections=[]
 for year,nodes in blocks[key]:
  out=[]
  for node in nodes:
   t=clean(node,CORPUS[0]['url'],target)
   if t.tag=='table':
    # These are picture-layout tables, not data tables. Preserve each cell's caption.
    for td in t.xpath('.//td[.//img]'):
     images=td.xpath('.//img');caption=' '.join(td.text_content().split()).replace('Click on image for larger version','').strip()
     out.append('<figure class="archive-photo">')
     for im in images:
      im.set('alt',key+', '+year)
      parent=im.getparent();out.append(markup(parent) if parent.tag=='a' else markup(im))
     out.append('<figcaption>'+esc(caption)+'</figcaption></figure>')
   elif t.tag=='p' and t.xpath('.//img'):
    out.append('<figure class="archive-photo">'+inner(t)+'</figure>')
   else:out.append(markup(t))
  section='\n'.join(out).replace('Full report to follow.','').replace('Report to follow.','')
  if key=='Student Championships':section=section.replace('Teddy Wilmot-Sitewll','Teddy Wilmot-Sitwell')
  if key=='Cuppers' and year=='2018':section=section.replace('alt="Cuppers winners 2016"','alt="Lincoln College, Cuppers winners in 2018"')
  sections.append(f'<section class="archive-year" id="year{year}"><h2>{key}, {year}</h2>{section}</section>')
 intro=f'<div class="archive-note"><p>Historical accounts and photograph captions preserved from the <a href="{BASE}">former Club homepage</a>. Roles, arrangements and comments refer to the years shown.</p></div>'
 links='<nav class="year-index" aria-label="Browse archived years">'+''.join(f'<a href="#year{y}">{y}</a>' for y,_ in blocks[key])+'</nav>'
 page(target,title,'Results, reports and named photographs from the Club’s published records.',intro+links+'\n'.join(sections))

# Structure the Varsity records once and generate related links from this data.
result_tree=original(22)
records=[]
photo_source=read('varsity/photos.html')
photo_years=set(re.findall(r'id="year(\d{4})"',photo_source))
team_tree=original(45)
team_rows={}
for row in team_tree.xpath('.//table//tr'):
 cells=row.xpath('./td|./th')
 if not cells:continue
 year=re.search(r'\d{4}',cells[0].text_content())
 if year:team_rows[year[0]]=[' '.join(c.text_content().split()) for c in cells[1:] if c.text_content().strip()]
for row in result_tree.xpath('.//table//tr')[1:]:
 cells=row.xpath('./td|./th')
 if not cells:continue
 year=re.search(r'\d{4}',cells[0].text_content())
 if not year:continue
 y=year[0];a=cells[0].xpath('.//a[@href]')
 report=normalise_url(a[0].get('href'),CORPUS[22]['url'],'index.html') if a else None
 if report and report.startswith('varsity/reports/varsity_1960s.html'):
  report+='##' if False else ''
 records.append({'year':int(y),'winner':' '.join(cells[1].text_content().split()) if len(cells)>1 else '',
                 'score':' '.join(cells[2].text_content().split()) if len(cells)>2 else '',
                 'report':report,'players':team_rows.get(y,[]),'photographs':y in photo_years})
# Team records include years for which the results table has no match record.
for year,players in team_rows.items():
 if int(year) not in {r['year'] for r in records}:records.append({'year':int(year),'winner':'Not recorded','score':'Not recorded','report':None,'players':players,'photographs':year in photo_years})
records.sort(key=lambda r:r['year'],reverse=True)
for r in records:
 if r['year']==1965:
  r['score']='6–0; three games unfinished';r['note']='Corrected from 5–0 using the contemporary Croquet Gazette, August 1965, issue 82, printed page 4.'
  r['source']='https://www.croquet.org.uk/?Issue=82&Service=Gazette&Year=1965&pup=y#page=4'
 if r['year']==1967:r['score']='Disputed: 8–1 or 7–2';r['note']='The Club’s summary and Cambridge’s list give 8–1; the detailed Oxford transcription gives 7–2 and repeats three entries from 1965. The winning side is undisputed; the score needs primary-source confirmation.'
 if r['year'] in {1968,1969}:r['note']='The Club’s summary lists a Cambridge win, but a contemporary 1977 Gazette account says the fixture lapsed between 1967 and 1976. Entry retained pending verification.'
 if r['year']==2020:r['winner']='Not contested';r['score']='Cancelled during the Covid-19 pandemic'
 r['summary_source']=CORPUS[22]['url']
write('data/varsity.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
article('varsity/varsity_results.html','''<p>The table brings together recorded Varsity results with the matching teams, photographs and reports. A missing record is shown explicitly; disputed scores are identified rather than silently resolved.</p>
<!-- BEGIN SHARED VARSITY_RESULTS --><!-- END SHARED VARSITY_RESULTS -->
<p>Before 1985, the Varsity Match also determined the Student Team Championship. The 1965 score has been checked against the contemporary Gazette; the 1967 score and the entries for 1968–1969 remain uncertain. No cumulative win total is displayed while those records are unresolved.</p>
<p>Can you fill a gap? '''+contact('Varsity%20archive','Send the Club the year, names and supporting source')+'.</p>')
article('varsity/oxfordteam.html','''<p>Recorded Oxford Varsity players, with handicaps where recorded. Names, substitutions and handicaps describe the relevant match; a year may have more than six players.</p>
<!-- BEGIN SHARED VARSITY_TEAMS --><!-- END SHARED VARSITY_TEAMS -->
<p>''' +contact('Varsity%20team%20records','Contact the Club with a sourced addition or correction')+'.</p>')
article('varsity/matchreports.html','''<p>Read the Club’s reports and accounts published by Anglia Croquet. External reports are labelled with their publisher; related records let you find the corresponding team and photographs.</p>
<p><a href="reports/homepage-records.html">Short accounts and photographs preserved from the former homepage</a>.</p>
<!-- BEGIN SHARED VARSITY_REPORTS --><!-- END SHARED VARSITY_REPORTS -->''')

print('Restored 2011 draw:',len(table.xpath('.//tr')),'rows. Migrated homepage sections:',{k:len(v) for k,v in blocks.items()},'Varsity records:',len(records))
