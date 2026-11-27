#!/usr/bin/env python3
"""Make an Artifact-ready copy of a full HTML page: strips doctype/html/head/body
wrappers and the charset/viewport metas (the Artifact host adds them).
Usage: python3 build-artifact.py <src_dir> <out_dir>   (copies art.js, art-lab.html too)"""
import re, sys, os, shutil
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
s = open(os.path.join(src, 'index.html')).read()
head = s[s.index('<head>') + 6:s.index('</head>')]
body = s[s.index('<body>') + 6:s.index('</body>')]
head = re.sub(r'<meta charset="utf-8">\s*<meta name="viewport"[^>]*>\s*', '', head)
open(os.path.join(out, 'page.html'), 'w').write(head.strip() + '\n' + body.strip() + '\n')
for f in ('art.js', 'art-lab.html'):
    if os.path.exists(os.path.join(src, f)): shutil.copy(os.path.join(src, f), out)
print('wrote', os.path.join(out, 'page.html'))
