#!/usr/bin/env python3
"""Normalize each published item's content headings, preserving XML bytes."""
import re
from pathlib import Path
content = re.compile(r'(<content:encoded(?:\s[^>]*)?>)(.*?)(</content:encoded>)', re.S)
heading = re.compile(r'(&lt;|<)(/?)(h[1-6])(?=[\s/>]|&gt;)', re.I)
changed = 0
for path in sorted(Path('feeds').rglob('*.xml')):
    original = path.read_text(encoding='utf-8')
    def normalize(match):
        body = match.group(2)
        levels = [int(m.group(3)[1]) for m in heading.finditer(body) if not m.group(2)]
        if not levels:
            return match.group(0)
        shift = 3 - min(levels)
        if max(levels) + shift > 6:
            raise ValueError(f'Heading depth exceeds h6: {path}')
        def replace(m):
            return m.group(1) + m.group(2) + 'h' + str(int(m.group(3)[1]) + shift)
        return match.group(1) + heading.sub(replace, body) + match.group(3)
    updated = content.sub(normalize, original)
    if updated != original:
        path.write_text(updated, encoding='utf-8')
        changed += 1
print(f'Normalized {changed} feed files')
