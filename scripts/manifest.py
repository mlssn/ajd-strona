# Z pobranej starej strony buduje listę zdjęć z podpisami: zrodla/manifest.json
# (strona → [plik, podpis]); pomija duplikaty, jednolite tła i bardzo małe obrazki.
import json, re, html, glob, os, hashlib
from html.parser import HTMLParser
from PIL import Image
class P(HTMLParser):
    def __init__(s): super().__init__(); s.ev=[]; s.skip=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in('script','style'): s.skip+=1
        if t=='img' and 'googleusercontent' in (a.get('src') or ''): s.ev.append(('img',None))
        st=a.get('style') or ''
        if 'background-image' in st and 'googleusercontent' in st: s.ev.append(('tlo',None))
    def handle_endtag(s,t):
        if t in('script','style'): s.skip=max(0,s.skip-1)
    def handle_data(s,d):
        if not s.skip and d.strip(): s.ev.append(('txt',re.sub(r'\s+',' ',d.strip())))
out={}; seen=set()
for f in sorted(glob.glob('zrodla/strony/*.html')):
    slug=os.path.basename(f)[:-5]; p=P(); p.feed(open(f).read())
    ni=nt=0; items=[]
    for i,(k,v) in enumerate(p.ev):
        if k=='txt': continue
        if k=='img': ni+=1; name='%02d'%ni
        else: nt+=1; name='tlo%02d'%nt
        fs=glob.glob(f'zrodla/zdjecia/{slug}/{name}.*')
        if not fs: continue
        fp=fs[0]; h=hashlib.md5(open(fp,'rb').read()).hexdigest()
        if h in seen: continue
        seen.add(h)
        im=Image.open(fp)
        if min(im.size)<200: continue
        ex=im.convert('RGB').resize((16,16)).getextrema()
        if all(b-a<12 for a,b in ex): continue  # jednolite tło
        cap=[]
        for k2,v2 in p.ev[i+1:i+12]:
            if k2!='txt': break
            cap.append(v2)
        c=''
        for part in cap:
            c+= part if (c and (c[-1].isdigit() and part[:1].isdigit() or part[:1] in ',.)/')) else (' '+part if c else part)
        if len(c)>140: c=c[:140].rsplit(' ',1)[0]+'…'
        items.append([fp,c,im.size[0],im.size[1]])
    out[slug]=items
json.dump(out,open('zrodla/manifest.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(len(v),k)
