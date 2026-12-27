import re, sys, pathlib, xml.etree.ElementTree as ET
from html.parser import HTMLParser
class Headings(HTMLParser):
    def __init__(self):
        super().__init__(); self.levels=[]
    def handle_starttag(self, tag, attrs):
        if re.fullmatch(r'h[1-6]', tag): self.levels.append(int(tag[1]))
    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag, attrs)
files=items=bad=0
for p in sorted(pathlib.Path('.').rglob('*.xml')):
    if '.git' in p.parts: continue
    try:
        raw=p.read_text(encoding='utf-8')
        if p.name=='item.xml':
            raw=re.sub(r'^\s*<\?xml[^?]*\?>', '', raw)
            raw='<root xmlns:content="http://purl.org/rss/1.0/modules/content/">'+raw+'</root>'
        root=ET.fromstring(raw)
    except ET.ParseError as e:
        print('XML ERROR',p,e); bad+=1; continue
    for item in root.iter('item'):
        bodies=[e for e in item if e.tag=='{http://purl.org/rss/1.0/modules/content/}encoded']
        for body in bodies:
            items+=1
            parser=Headings(); parser.feed(''.join(body.itertext()))
            levels=parser.levels
            errors=[]
            if levels and levels[0]!=3: errors.append('first != h3')
            for a,b in zip(levels,levels[1:]):
                if b>a+1: errors.append(f'h{a}->h{b}')
            if errors:
                bad+=1
                print('ISSUE',p, item.findtext('title'),levels,errors)
    files+=1
print(f'XML files: {files}; report instances: {items}; issues: {bad}')
if bad: sys.exit(1)
