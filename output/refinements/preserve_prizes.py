from pathlib import Path
p=Path(__file__).resolve().parents[2]/'partnerships.html'
s=p.read_text(encoding='utf-8')
heading='<h2 id="partner-with-ouacc">Partner with OUACC</h2>'
figure='<figure class="page-photo"><img src="images/editorial/prizes_bundle_fl.jpg" alt="Prizes presented at a Club competition" width="2000" height="1333"><figcaption>Competition prizes.</figcaption></figure>'
assert heading in s
p.write_text(s.replace(heading,heading+'\n'+figure,1),encoding='utf-8')
