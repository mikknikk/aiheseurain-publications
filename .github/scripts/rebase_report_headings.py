import re
from pathlib import Path
content=re.compile(r'(<content:encoded(?:\s[^>]*)?>)(.*?)(</content:encoded>)',re.S)
heading=re.compile(r'(&lt;|<)(/?)(h[1-6])(?=[\s/>]|&gt;)',re.I)
count=0
def fix(m):
    body=m.group(2)
    levels=[int(x.group(3)[1]) for x in heading.finditer(body) if not x.group(2)]
    if not levels or levels[0]==3: return m.group(0)
    # Rebase the initial section to h3, retaining later higher-level sections.
    shift=3-levels[0]
    def sub(x):
        n=max(3,int(x.group(3)[1])+shift)
        return x.group(1)+x.group(2)+'h'+str(n)
    return m.group(1)+heading.sub(sub,body)+m.group(3)
for p in Path('.').rglob('*.xml'):
    if '.git' in p.parts: continue
    s=p.read_text(encoding='utf-8'); t=content.sub(fix,s)
    if s!=t: p.write_text(t,encoding='utf-8'); count+=1
print('Changed files:',count)
