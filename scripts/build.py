import re,sys
import os,hashlib
d=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
s=open(d+'src/szablon.html').read()
logo=open(d+'src/logo-path.txt').read().strip()
css=open(d+'src/style.css').read()+open(d+'src/wersje.css').read()
a=s.index('<style>')+7;b=s.index('</style>')
s=s[:a]+'\n'+css+'\n'+s[b:]
s=s.replace('<title>Akademia Jeździecka Dawidy</title>','<title>Akademia Jeździecka Dawidy</title>\n<script>(function(){var v="a";try{v=localStorage.getItem("ajd-v")||"a"}catch(e){}document.documentElement.dataset.v=v})()</script>',1)
s=s.replace('family=Barlow+Condensed:wght@600;700;800','family=Barlow+Condensed:wght@600;700;800&family=Barlow:wght@400;500;600&family=Manrope:wght@400;500;600;700;800',1)
# h1 w hero ze spanami (B podświetla wiersze)
s=s.replace('<h1>Od pierwszego kuca do Grand Prix</h1>','<h1><span>Od pierwszego kuca do <em>Grand Prix</em></span></h1>',1)
# plan parkuru -> zwykłe kafelki
i=s.index('<div class="sec-h"><span class="label">Plan parkuru</span>')
j=s.index('</div></section>',i)
s=s[:i]+'''<div class="sec-h"><span class="label">Na skróty</span><h2>Czego szukasz?</h2></div>
  <nav class="quick" aria-label="Na skróty">${COURSE.map(c=>`<a href="#${c[0]}"><b>${c[1]}</b><small>${c[2]}</small></a>`).join('')}</nav>
'''+s[j:]
k=s.index('function courseSVG(){');e=s.index('\n}\n',k)+3
s=s[:k]+s[e:]
# przełącznik
sw='''<div class="vsw" role="group" aria-label="Wersja wyglądu (tymczasowo)"><span>Wersja</span><button data-v="a" title="Klasyczna">A</button><button data-v="b" title="Sportowa">B</button><button data-v="c" title="Nowoczesna">C</button></div>'''
s=s.replace('<a class="cta" href="#kontakt">','\n    '+sw+'\n    <a class="cta" href="#kontakt">',1)
s=s.replace('<div class="mobile" id="mobile"><div class="wrap" id="mobileInner"></div></div>','<div class="mobile" id="mobile"><div class="wrap">'+sw.replace('class="vsw"','class="vsw vsw-m"')+'<div id="mobileInner" class="mobile-inner"></div></div></div>',1)
s=s.replace('buildNav();route();','''buildNav();route();
function setV(v){document.documentElement.dataset.v=v;try{localStorage.setItem('ajd-v',v)}catch(e){}document.querySelectorAll('.vsw button').forEach(b=>b.classList.toggle('on',b.dataset.v===v))}
document.querySelectorAll('.vsw button').forEach(b=>b.onclick=()=>setV(b.dataset.v));setV(document.documentElement.dataset.v);''',1)
s=s.replace('__LOGO__',logo)
assert 'courseSVG' not in s, 'courseSVG left'
# zdjęcia: lokalne pliki zamiast Google Sites
G='https://lh7-us.googleusercontent.com/sitesv-images-rt/'
ids=[]
for m in re.finditer(r"'(APXyLQ[A-Za-z0-9_\-]+)=w1280'",s):
    if m.group(1) not in ids: ids.append(m.group(1))
lines=[]
for i in ids:
    n=hashlib.sha1(i.encode()).hexdigest()[:10]+'.jpg'
    s=s.replace("'"+i+"=w1280'","'"+n+"'")
    lines.append(n+' '+G+i+'=w1600')
s=s.replace("const P='"+G+"';","const P='/img/';")
s=s.replace('Wersja robocza nowej strony. Treści i zdjęcia pochodzą z obecnej ajd.org.pl. W tym podglądzie zdjęcia mogą się nie wczytać i wtedy widać ramki.','Wersja testowa nowej strony AJD. Przełącznik wersji A, B, C w menu jest tymczasowy.')
old=set(l.strip() for l in open(d+'scripts/zdjecia.txt')) if os.path.exists(d+'scripts/zdjecia.txt') else set()
extra=[l for l in old if l and l not in lines]
open(d+'scripts/zdjecia.txt','w').write('\n'.join(sorted(set(lines+extra)))+'\n')
open(d+'public/index.html','w').write('<!doctype html>\n<html lang="pl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'+s.replace('<svg width="0"','</head>\n<body>\n<svg width="0"',1)+'\n</body>\n</html>\n')
print(len(s),len(lines),'zdjęć')
print(len(s))
