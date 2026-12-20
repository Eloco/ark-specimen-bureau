#!/usr/bin/env python3
import json,os,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(os.path.join(root,'data/species.json'))); rows=d['rows']; errs=[]
seen=set()
for i,r in enumerate(rows):
    if len(r)<11: errs.append(f'row {i} short'); continue
    if r[1] in seen: errs.append(f'dup sci {r[1]}')
    seen.add(r[1])
    if r[6].startswith('img/'):
        for ext in ('.jpg','.avif'):
            p=os.path.join(root,r[6].replace('.jpg',ext))
            if not os.path.exists(p): errs.append(f'missing {p}')
h=open(os.path.join(root,'index.html'),encoding='utf-8').read()
import re as _re
if _re.search(r'miaoda\.[a-z]+\.cn',h): errs.append('legacy font CDN still present')
print(f'rows={len(rows)} errors={len(errs)}')

# Embedded data must be machine-encoded JSON: a raw control character
# (e.g. newline inside a credit string) kills the whole main <script>.
import re,shutil,subprocess,tempfile
for name in ('DB_RAW','VAR'):
    m=re.search(r'const '+name+r'\s*=\s*',h)
    if not m: errs.append(f'{name} not found'); continue
    try: json.JSONDecoder().raw_decode(h[m.end():])
    except Exception as e: errs.append(f'{name} embedded JSON strict parse failed: {e}')
scripts=re.findall(r'<script[^>]*>(.*?)</script>',h,re.S)
node=shutil.which('node')
if node:
    for i,s in enumerate(scripts):
        with tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8') as f:
            f.write(s); p=f.name
        r=subprocess.run([node,'--check',p],capture_output=True,text=True)
        if r.returncode: errs.append(f'script{i} node --check failed: {r.stderr[:300]}')
elif os.environ.get('CI'):
    errs.append('node not found in CI; cannot syntax-check embedded scripts')
print(f'embedded-check scripts={len(scripts)} node={bool(node)} errors={len(errs)}')
for e in errs[:20]: print(e)
sys.exit(1 if errs else 0)
