#!/usr/bin/env python3
"""Download species photos, transcode AVIF 600px q58 + JPEG q82 progressive,
store img/<slug>.avif|.jpg, rewrite species.json photo->local, orig URL col 11.
Parallel, idempotent/resumable. Attribution credit column unchanged."""
import json,os,re,urllib.request,io
from concurrent.futures import ThreadPoolExecutor
try: import pillow_avif  # noqa
except ImportError: pass
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG=os.path.join(ROOT,'img'); os.makedirs(IMG,exist_ok=True)
UA={'User-Agent':'ArkSpecimenBureau/2.0 (https://github.com/Eloco/ark-specimen-bureau)'}
def slug(sci,i):
    s=re.sub(r'[^a-z0-9]+','-',sci.lower()).strip('-')
    return f"{s}-{i}" if s else f"sp-{i}"
def work(ir):
    i,r=ir; url=r[6]
    if url.startswith('img/'): return (i,'skip',0,0)
    if 'all rights reserved' in (r[7] or '') or '-ND' in (r[7] or ''): return (i,'license-skip',0,0)
    name=slug(r[1],i); av=os.path.join(IMG,name+'.avif'); jp=os.path.join(IMG,name+'.jpg')
    orig=0
    try:
        if not (os.path.exists(av) and os.path.exists(jp)):
            raw=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40).read()
            orig=len(raw)
            im=Image.open(io.BytesIO(raw)).convert('RGB')
            if im.width>600: im=im.resize((600,int(im.height*600/im.width)),Image.LANCZOS)
            im.save(av,quality=58); im.save(jp,quality=82,progressive=True)
        while len(r)<12: r.append('')
        r[11]=url; r[6]='img/'+name+'.jpg'
        return (i,'done',orig,os.path.getsize(av)+os.path.getsize(jp))
    except Exception as e:
        print('FAIL',i,r[1],e,flush=True); return (i,'fail',0,0)
def main():
    data=json.load(open(os.path.join(ROOT,'data/species.json'))); rows=data['rows']
    with ThreadPoolExecutor(max_workers=12) as ex:
        res=list(ex.map(work,enumerate(rows)))
    from collections import Counter
    c=Counter(x[1] for x in res)
    print(f"DONE {dict(c)} orig_bytes={sum(x[2] for x in res)} comp_bytes={sum(x[3] for x in res)}",flush=True)
    json.dump(data,open(os.path.join(ROOT,'data/species.json'),'w'),ensure_ascii=False)
if __name__=='__main__': main()
