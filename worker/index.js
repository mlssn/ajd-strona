// Strona AJD na Cloudflare Workers (pliki statyczne z /public).
// Dopóki ustawiony jest sekret SITE_PASSWORD, cała strona jest za hasłem (Basic Auth, dowolny login).
// Brak sekretu = strona zamknięta (bezpieczna domyślna), chyba że PUBLIC = "1" w zmiennych.
const enc = new TextEncoder();
function same(a, b) {
  const x = enc.encode(a), y = enc.encode(b);
  let d = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) d |= (x[i] || 0) ^ (y[i] || 0);
  return d === 0;
}
export default {
  async fetch(request, env) {
    if (env.PUBLIC !== '1') {
      const pass = env.SITE_PASSWORD;
      if (!pass) return new Response('Strona w przygotowaniu.', { status: 503, headers: { 'content-type': 'text/plain; charset=utf-8' } });
      const h = request.headers.get('authorization') || '';
      let ok = false;
      if (h.startsWith('Basic ')) {
        try { const raw = atob(h.slice(6)); ok = same(raw.slice(raw.indexOf(':') + 1), pass); } catch {}
      }
      if (!ok) return new Response('Podaj hasło, aby zobaczyć nową stronę.', {
        status: 401,
        headers: { 'www-authenticate': 'Basic realm="AJD - nowa strona", charset="UTF-8"', 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' }
      });
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    if (env.PUBLIC !== '1') { out.headers.set('x-robots-tag', 'noindex, nofollow'); out.headers.set('cache-control', 'private, no-store'); }
    out.headers.set('x-content-type-options', 'nosniff');
    out.headers.set('referrer-policy', 'strict-origin-when-cross-origin');
    return out;
  }
};
