// Strona AJD na Cloudflare Workers (pliki statyczne z /public).
// Dopóki ustawiony jest sekret SITE_PASSWORD, cała strona jest za hasłem (Basic Auth, dowolny login)
// i niewidoczna dla wyszukiwarek: 401 bez hasła, robots.txt "Disallow: /", nagłówek X-Robots-Tag
// i <meta name="robots" content="noindex"> w każdej stronie.
// Brak sekretu = strona zamknięta (bezpieczna domyślna), chyba że PUBLIC = "1" w zmiennych.
const enc = new TextEncoder();
function same(a, b) {
  const x = enc.encode(a), y = enc.encode(b);
  let d = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) d |= (x[i] || 0) ^ (y[i] || 0);
  return d === 0;
}
// Stare adresy z Google Sites → nowe podstrony (301), żeby po przenosinach nie zgubić pozycji w Google.
const OLD = {
  'start': '/', 'akademia-jeździecka-dawidy': '/klub/', 'akademia-jeździecka-dawidy/start-o-nas': '/klub/',
  'akademia-jeździecka-dawidy/kadra-trenerska-i-zawodnicza-202526': '/kadra/',
  'akademia-jeździecka-dawidy/największe-sukcesy': '/sukcesy/', 'akademia-jeździecka-dawidy/hall-of-fame': '/hall-of-fame/',
  'akademia-jeździecka-dawidy/ajd-w-liczbach': '/liczby/', 'akademia-jeździecka-dawidy/kalendarz-ajd': '/kalendarz/',
  'akademia-jeździecka-dawidy/ajd-w-mediach': '/media/',
  'akademia-kucania': '/szkolka/', 'akademia-kucania/start-o-nas': '/szkolka/', 'akademia-kucania/cennik': '/cennik/',
  'akademia-kucania/regulamin-jazd-konnych': '/regulamin/', 'akademia-kucania/in-english': '/english/',
  'zawodyklubowe': '/zawody/', 'parkour-burger': '/burger/', 'parkour-burger/start-o-nas': '/burger/',
  'parkour-burger/menu': '/burger/', 'parkour-burger/oferta': '/burger/',
  'akademia-jezdziecka-dawidy': '/klub/', 'akademia-jeździecka-dawidy/zawody-klubowe': '/zawody/',
  'akademia-jeździecka-dawidy/kadra-trenerska-i-zawodnicza-202425': '/kadra/',
  'ajd-horses': '/klub/', 'ajd-summer-jumping': '/zawody/', 'menu': '/burger/', 'zawody': '/zawody/',
  'akademia-kucania/standardy-ochrony-małoletnich': '/regulamin/',
  'prrr-alnia': '/pralnia/', 'prrr-alnia/start-o-nas': '/pralnia/', 'prrr-alnia/cennik': '/pralnia/',
};
const text = (body, status = 200, extra = {}) => new Response(body, { status, headers: { 'content-type': 'text/plain; charset=utf-8', ...extra } });
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const locked = env.PUBLIC !== '1';
    if (url.pathname === '/robots.txt') {
      return text(locked ? 'User-agent: *\nDisallow: /\n'
        : `User-agent: *\nAllow: /\n\nSitemap: ${url.origin}/sitemap.xml\n`, 200, { 'cache-control': 'no-store' });
    }
    if (locked) {
      const pass = env.SITE_PASSWORD;
      const nofollow = { 'x-robots-tag': 'noindex, nofollow', 'cache-control': 'no-store' };
      if (!pass) return text('Strona w przygotowaniu.', 503, nofollow);
      const h = request.headers.get('authorization') || '';
      let ok = false;
      if (h.startsWith('Basic ')) {
        try { const raw = atob(h.slice(6)); ok = same(raw.slice(raw.indexOf(':') + 1), pass); } catch {}
      }
      if (!ok) return text('Podaj hasło, aby zobaczyć nową stronę.', 401,
        { 'www-authenticate': 'Basic realm="AJD - nowa strona", charset="UTF-8"', ...nofollow });
    }
    // stary adres albo jego podstrona (np. kadra-…/imię-nazwisko) → najbliższy znany przodek
    let p = '';
    try { p = decodeURIComponent(url.pathname).replace(/^\/|\/$/g, '').toLowerCase(); } catch {}
    for (let q = p; q; q = q.includes('/') ? q.slice(0, q.lastIndexOf('/')) : '') {
      if (OLD[q] && OLD[q] !== url.pathname) return Response.redirect(url.origin + OLD[q], 301);
    }
    const res = await env.ASSETS.fetch(request);
    let out = new Response(res.body, res);
    if (locked) {
      out.headers.set('x-robots-tag', 'noindex, nofollow');
      out.headers.set('cache-control', 'private, no-store');
      if ((out.headers.get('content-type') || '').includes('text/html')) {
        out = new HTMLRewriter().on('meta[name="robots"]', { element(e) { e.setAttribute('content', 'noindex, nofollow'); } }).transform(out);
      }
    } else if (url.pathname.startsWith('/img/')) {
      out.headers.set('cache-control', 'public, max-age=604800');
    }
    out.headers.set('x-content-type-options', 'nosniff');
    out.headers.set('referrer-policy', 'strict-origin-when-cross-origin');
    return out;
  }
};
