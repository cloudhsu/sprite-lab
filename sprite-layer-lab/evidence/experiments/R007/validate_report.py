"""Validate new Markdown-derived R007 links over the actual local HTTP viewer."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import urlopen
import json
root=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=set();self.sections=[];self.charts=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and 'evidence/experiments/R007/' in a.get('href',''):self.links.add(a['href'])
        if tag=='section' and a.get('id','').startswith('method-R007'):self.sections.append(a['id'])
        if tag=='svg' and a.get('class')=='flowchart':self.charts+=1
base='http://127.0.0.1:8765/viewer/'
with urlopen(urljoin(base,'workflows.html'),timeout=5) as r:html=r.read().decode('utf-8')
parser=Links();parser.feed(html)
for href in parser.links:
    with urlopen(urljoin(base,href),timeout=5) as r:
        if r.status!=200:raise RuntimeError('HTTP '+str(r.status)+' '+href)
if len(parser.sections)!=4 or parser.charts<9:raise RuntimeError('R007 report sections/flowchart missing')
value={'status':'PASS_LOCAL_HTTP','R007_sections':parser.sections,'R007_links_checked':len(parser.links),
       'total_flowcharts':parser.charts,'image_generation_calls':0,'art_quality':'NOT_TESTED',
       'scope':'New report sources/links only; earlier real-browser art/mobile checks remain separately recorded.'}
dest=root/'checks/report-links-A01.json';dest.parent.mkdir(parents=True,exist_ok=True)
with dest.open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(value))
