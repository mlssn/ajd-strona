// Prerender: każda podstrona dostaje własny plik HTML z gotową treścią, tytułem i opisem (SEO),
// plus 404.html, sitemap.xml, favicony. Wejście: build/shell.html (z scripts/build.py).
// Uruchom: python3 scripts/build.py && node scripts/prerender.js
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const root = path.join(__dirname, '..'), pub = path.join(root, 'public');
const shell = fs.readFileSync(path.join(root, 'build/shell.html'), 'utf8');
const SITE = 'https://www.ajd.org.pl';
const type = f => ({ '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml' })[path.extname(f)] || 'application/octet-stream';
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
  await page.route('**/*', r => {
    const u = new URL(r.request().url());
    if (u.host !== 'ajd.local') return r.abort();
    const f = path.join(pub, decodeURIComponent(u.pathname));
    if (u.pathname.startsWith('/img/') && fs.existsSync(f)) return r.fulfill({ path: f, contentType: type(f) });
    if (u.pathname.startsWith('/img/')) return r.fulfill({ status: 404, body: '' });
    return r.fulfill({ body: shell, contentType: 'text/html; charset=utf-8' });
  });
  await page.goto('http://ajd.local/');
  const routes = await page.evaluate(() => Object.keys(PAGES));
  const out = [];
  for (const r of [...routes, '404']) {
    const url = r === 'start' ? '/' : '/' + r + '/';
    await page.goto('http://ajd.local' + (r === '404' ? '/nie-ma-takiej-strony/' : url));
    let html = await page.evaluate(() => {
      document.querySelectorAll('.vsw button').forEach(b => b.classList.remove('on'));
      document.documentElement.removeAttribute('data-v');
      return '<!doctype html>\n' + document.documentElement.outerHTML;
    });
    if (r === '404') html = html.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">').replace(/<link rel="canonical"[^>]*>\n?/, '');
    // pierwsze zdjęcie na stronie bez lazy (szybsze wyświetlenie)
    html = html.replace(/(<img class="img[^"]*"[^>]*?) loading="lazy"/, '$1 fetchpriority="high"');
    const file = r === '404' ? path.join(pub, '404.html') : path.join(pub, r === 'start' ? '' : r, 'index.html');
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, html);
    if (r !== '404') out.push(url);
  }
  const today = new Date().toISOString().slice(0, 10);
  fs.writeFileSync(path.join(pub, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    out.map(u => `  <url><loc>${SITE}${u}</loc><lastmod>${today}</lastmod></url>`).join('\n') + '\n</urlset>\n');
  // favicony
  const svg = fs.readFileSync(path.join(root, 'src/favicon.svg'), 'utf8');
  fs.writeFileSync(path.join(pub, 'favicon.svg'), svg);
  for (const [name, size] of [['favicon.png', 192], ['apple-touch-icon.png', 180], ['favicon-512.png', 512]]) {
    const p = await browser.newPage({ viewport: { width: size, height: size } });
    await p.setContent(`<style>*{margin:0}svg{width:${size}px;height:${size}px;display:block}</style>${svg}`);
    await p.screenshot({ path: path.join(pub, name) }); await p.close();
  }
  await browser.close();
  console.log('prerender:', out.length, 'podstron + 404, sitemap.xml, favicony');
})();
