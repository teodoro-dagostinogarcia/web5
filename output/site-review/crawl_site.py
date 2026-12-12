"""Read the publicly linked OUACC legacy site and save a local research corpus."""
import hashlib
import json
import re
import time
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from lxml import html

BASE = 'https://users.ox.ac.uk/~croquet/'
OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'pages').mkdir(exist_ok=True)
(OUT / 'sources').mkdir(exist_ok=True)
sys.stdout.reconfigure(encoding='utf-8')
SKIP = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.ico', '.css', '.js', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.zip', '.mp4', '.wmv', '.mp3', '.ttf', '.woff', '.woff2', '.ppt', '.pptx', '.ps', '.eps'}

def normalise(url, parent=BASE):
    url = urllib.parse.urljoin(parent, url)
    p = urllib.parse.urlsplit(url)
    if p.hostname != 'users.ox.ac.uk' or not urllib.parse.unquote(p.path).startswith('/~croquet/'):
        return None
    path = urllib.parse.unquote(p.path)
    if Path(path).suffix.lower() in SKIP:
        return None
    if path.endswith('/index.html'):
        path = path[:-10]
    return urllib.parse.urlunsplit(('https', 'users.ox.ac.uk', urllib.parse.quote(path, safe='/~@()+,;:!$&\'=*-._'), p.query, ''))

headers = {'User-Agent': 'OUACC website content review (read-only; public HTML pages)'}
previous = json.loads((OUT / 'inventory.json').read_text(encoding='utf-8')) if (OUT / 'inventory.json').exists() else {}
records = previous.get('pages', [])
queued = {r['url'] for r in records}
queue = deque(previous.get('pending', []))
for seed in [BASE, BASE + 'mailshot/']:
    if seed not in queued:
        queue.append(seed)
        queued.add(seed)
if '--refresh' in sys.argv:
    queue = deque(r['url'] for r in records)
    records = []
started = datetime.now(timezone.utc).isoformat()
while queue:
    url = queue.popleft()
    record = {'url': url}
    try:
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=25) as response:
            data = response.read(8_000_000)
            record.update(status=response.status, final_url=response.url, content_type=response.headers.get('Content-Type', ''), bytes=len(data))
        if 'html' not in record['content_type'].lower() and not url.endswith(('.txt', '.text')):
            records.append(record)
            continue
        try:
            decoded = data.decode('utf-8')
            record['decoded_as'] = 'utf-8'
        except UnicodeDecodeError:
            decoded = data.decode('windows-1252', errors='replace')
            record['decoded_as'] = 'windows-1252'
        filename = hashlib.sha256(url.encode()).hexdigest()[:16] + '.txt'
        (OUT / 'sources' / filename).write_text(decoded, encoding='utf-8')
        record['source_file'] = 'sources/' + filename
        document = html.fromstring(decoded, base_url=url)
        title = document.xpath('//title/text()')
        record['title'] = ' '.join(title).strip()
        record['headings'] = [' '.join(e.text_content().split()) for e in document.xpath('//h1|//h2|//h3')]
        record['links'] = [{'text': ' '.join(a.text_content().split()), 'url': urllib.parse.urljoin(url, a.get('href'))} for a in document.xpath('//a[@href]')]
        record['images'] = [{'src': urllib.parse.urljoin(url, i.get('src')), 'alt': i.get('alt', '')} for i in document.xpath('//img[@src]')]
        for link in record['links']:
            child = normalise(link['url'], url)
            if child and child not in queued:
                queued.add(child)
                queue.append(child)
        for unwanted in document.xpath('//script|//style|//noscript'):
            unwanted.drop_tree()
        text = re.sub(r'[ \t\r\f\v]+', ' ', document.text_content())
        text = re.sub(r'\n\s*\n+', '\n\n', text).strip()
        filename = hashlib.sha256(url.encode()).hexdigest()[:16] + '.txt'
        (OUT / 'pages' / filename).write_text('SOURCE: ' + url + '\n\n' + text + '\n', encoding='utf-8')
        record['text_file'] = 'pages/' + filename
        record['text_chars'] = len(text)
    except Exception as exc:
        record['error'] = str(exc)
        if isinstance(exc, urllib.error.HTTPError):
            record['status'] = exc.code
    records.append(record)
    result = {'started_utc': started, 'updated_utc': datetime.now(timezone.utc).isoformat(), 'scope': BASE, 'pages': records, 'pending': list(queue)}
    (OUT / 'inventory.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'visited': len(records), 'pending': len(queue), 'url': url, 'status': record.get('status'), 'error': record.get('error')}, ensure_ascii=True), flush=True)
    time.sleep(.25)
print('COMPLETE', len(records), flush=True)
