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
# zdjęcia: pliki ze starej strony (zrodla/zdjecia) → zmniejszone kopie w public/img
from PIL import Image
ALIAS={'klub':'akademia-jeździecka-dawidy','kadra':'akademia-jeździecka-dawidy__kadra-trenerska-i-zawodnicza-202526',
 'sukcesy':'akademia-jeździecka-dawidy__największe-sukcesy','hof':'akademia-jeździecka-dawidy__hall-of-fame',
 'kalendarz':'akademia-jeździecka-dawidy__kalendarz-ajd','media':'akademia-jeździecka-dawidy__ajd-w-mediach',
 'liczby':'akademia-jeździecka-dawidy__ajd-w-liczbach','kucania':'akademia-kucania','zawody':'zawodyklubowe',
 'burger':'parkour-burger','pralnia':'prrr-alnia'}
G='https://lh7-us.googleusercontent.com/sitesv-images-rt/'
s=s.replace("const P='"+G+"';","const P='/img/';")
refs=sorted(set(re.findall(r"['\"]((?:"+'|'.join(ALIAS)+r")/(?:tlo)?\d\d\.(?:jpg|png))['\"]",s)))
done=0
for r in refs:
    al,fn=r.split('/'); src=d+'zrodla/zdjecia/'+ALIAS[al]+'/'+fn
    out=r.rsplit('.',1)[0]+'.jpg'; dst=d+'public/img/'+out
    s=s.replace("'"+r+"'","'"+out+"'").replace('"'+r+'"','"'+out+'"')
    if os.path.exists(dst) and os.path.getmtime(dst)>=os.path.getmtime(src): continue
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    im=Image.open(src)
    if im.mode in ('RGBA','LA','P'):
        im=im.convert('RGBA'); bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=im.split()[-1]); im=bg
    im=im.convert('RGB'); im.thumbnail((1600,1600)); im.save(dst,'JPEG',quality=80,optimize=True,progressive=True); done+=1
print(len(refs),'zdjęć w użyciu,',done,'przetworzonych')
s=s.replace('Wersja robocza nowej strony. Treści i zdjęcia pochodzą z obecnej ajd.org.pl. W tym podglądzie zdjęcia mogą się nie wczytać i wtedy widać ramki.','Wersja testowa nowej strony AJD. Przełącznik wersji A, B, C w menu jest tymczasowy.')
open(d+'public/index.html','w').write('<!doctype html>\n<html lang="pl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'+s.replace('<svg width="0"','</head>\n<body>\n<svg width="0"',1)+'\n</body>\n</html>\n')
