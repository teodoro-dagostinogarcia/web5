import csv
import difflib
import json
import re
import sys
from pathlib import Path
from lxml import html

sys.stdout.reconfigure(encoding='utf-8')
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
inventory = json.loads((OUT / 'inventory.json').read_text(encoding='utf-8'))
content = []
for entry in inventory['pages']:
    if not entry.get('source_file'):
        continue
    source = (OUT / entry['source_file']).read_text(encoding='utf-8')
    match = re.search(r'<!-- InstanceBeginEditable name="contents" -->(.*?)<!-- InstanceEndEditable -->', source, re.S)
    main = html.fromstring('<div>' + match[1] + '</div>' if match else source)
    for e in main.xpath('//script|//style|//noscript'):
        e.drop_tree()
    text = re.sub(r'\s+', ' ', main.text_content()).strip()
    relative = entry['url'].split('/~croquet/')[1]
    local = relative.replace('.shtml', '.html') or 'index.html'
    if local.endswith('/'):
        local += 'index.html'
    local_path = ROOT / local
    local_text = ''
    if local_path.is_file():
        tree = html.fromstring(local_path.read_text(encoding='utf-8'))
        local_main = tree.xpath('//main')
        if local_main:
            local_text = re.sub(r'\s+', ' ', local_main[0].text_content()).strip()
    paras = [' '.join(e.text_content().split()) for e in main.xpath('.//p|.//li|.//h1|.//h2|.//h3')]
    changed = [p for p in paras if len(p) > 70 and difflib.SequenceMatcher(None, p.lower(), local_text.lower(), autojunk=False).find_longest_match().size < min(80, len(p)*.65)]
    content.append({**entry, 'main_text': text, 'legacy_words': len(text.split()), 'local_path': local if local_path.is_file() else None,
                    'local_words': len(local_text.split()), 'changed_paragraphs': changed})
(OUT / 'content.json').write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding='utf-8')
with (OUT / 'page-inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['url','status','final_url','legacy_words','local_path','local_words','text_file','source_file'])
    writer.writeheader()
    writer.writerows({k:r.get(k,'') for k in writer.fieldnames} for r in content)
for i, row in enumerate(content):
    print(f"{i+1:02} {row['url'].split('/~croquet/')[1] or '/'} | old {row['legacy_words']} words | new {row['local_words']} | headings: {'; '.join(row['headings'])[:180]}")
