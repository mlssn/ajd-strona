# Pobiera starą stronę www.ajd.org.pl (Google Sites): HTML wszystkich podstron i wszystkie zdjęcia.
# Wynik: zrodla/strony/*.html, zrodla/zdjecia/<strona>/<nr>.<ext>, zrodla/zdjecia.tsv (strona, nr, plik, url, tekst obok).
import re, os, html, urllib.request, urllib.parse, hashlib, time
BASE = 'https://www.ajd.org.pl'
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'}
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return r.read(), r.headers.get('content-type', '')
        except Exception as e:
            err = e; time.sleep(1)
    raise err
os.makedirs('zrodla/strony', exist_ok=True)
seen, queue, pages = set(), ['/'], []
while queue and len(pages) < 60:
    p = queue.pop(0)
    if p in seen: continue
    seen.add(p)
    print('strona', p, flush=True)
    try: body, _ = get(BASE + urllib.parse.quote(p))
    except Exception as e: print('BŁĄD strony', p, e); continue
    t = body.decode('utf-8', 'replace'); pages.append((p, t))
    for m in re.finditer(r'href="(/[^"#?]*)"', t):
        q = urllib.parse.unquote(html.unescape(m.group(1))).rstrip('/') or '/'
        if q not in seen and not q.startswith('/_') and '.' not in q.split('/')[-1]: queue.append(q)
from concurrent.futures import ThreadPoolExecutor
import glob
rows = []
def fetch_img(job):
    slug, n, url, big = job
    d = f'zrodla/zdjecia/{slug}'
    old = glob.glob(f'{d}/{n}.*')
    if old: return old[0], None
    os.makedirs(d, exist_ok=True)
    try: data, ct = get(big)
    except Exception:
        try: data, ct = get(url)
        except Exception as e: return None, e
    ext = {'image/png': 'png', 'image/webp': 'webp', 'image/gif': 'gif'}.get(ct.split(';')[0], 'jpg')
    f = f'{d}/{n}.{ext}'; open(f, 'wb').write(data); return f, None
for p, t in pages:
    slug = p.strip('/').replace('/', '__') or 'start'
    # świeży HTML tuż przed pobraniem zdjęć: adresy zdjęć Google Sites szybko wygasają
    try: t = get(BASE + urllib.parse.quote(p))[0].decode('utf-8', 'replace')
    except Exception: pass
    open(f'zrodla/strony/{slug}.html', 'w').write(t)
    jobs = []; meta = {}
    plain = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
    n = 0
    found = [(m, '%02d') for m in re.finditer(r'<img[^>]+src="(https://[^"]*googleusercontent[^"]*)"', plain)]
    found += [(m, 'tlo%02d') for m in re.finditer(r'background-image: ?url\((https://[^)"]*googleusercontent[^)"]*)\)', plain)]
    nb = {'%02d': 0, 'tlo%02d': 0}
    for m, fmt in found:
        url = html.unescape(m.group(1)); nb[fmt] += 1; n = fmt % nb[fmt]
        before = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', plain[max(0, m.start()-600):m.start()]))).strip()[-120:]
        after = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', plain[m.end():m.end()+600]))).strip()[:120]
        big = re.sub(r'=w\d+(-h\d+)?[^?&]*', '=w1600', url) if '=w' in url else url
        jobs.append((slug, n, url, big)); meta[n] = (url, before, after)
    with ThreadPoolExecutor(8) as ex:
        for (sl, n, url, big), (f, e) in zip(jobs, ex.map(fetch_img, jobs)):
            if f is None: print('BŁĄD zdjęcia', sl, n, e, flush=True); continue
            u, before, after = meta[n]
            rows.append('\t'.join([sl, n, f, u, before.replace('\t', ' '), after.replace('\t', ' ')]))
            print('OK', f, flush=True)
open('zrodla/zdjecia.tsv', 'w').write('strona\tnr\tplik\turl\tprzed\tpo\n' + '\n'.join(rows) + '\n')
print('stron', len(pages), 'zdjęć', len(rows))
