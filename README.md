# Nowa strona Akademii Jeździeckiej Dawidy

Statyczna strona (jeden plik `public/index.html`) serwowana przez Cloudflare Worker `ajd-strona`
pod adresem testowym `nowe.ajd.org.pl`.

- `src/` – szablon strony, style (`style.css` wspólne, `wersje.css` wersje A/B/C), logo (ścieżka SVG).
- `scripts/build.py` – składa szablon strony (`build/shell.html`) i zmniejsza zdjęcia do `public/img`.
- `scripts/prerender.js` – z szablonu robi osobny plik HTML dla każdej podstrony (`public/<podstrona>/index.html`, `404.html`), z gotową treścią, tytułem i opisem, plus `sitemap.xml` i favicony.
  Uruchom razem: `python3 scripts/build.py && node scripts/prerender.js`, potem commit `public/`.

## SEO
- Każda podstrona ma własny adres (`/kadra/`, `/szkolka/` …), tytuł, opis, canonical, Open Graph; strona główna ma dane strukturalne (SportsClub, adres, telefon, profile).
- Tytuły i opisy: obiekt `META` w `src/szablon.html`. Adres docelowy (canonical, sitemap): `SITE` = https://www.ajd.org.pl.
- Stare adresy z Google Sites przekierowują 301 na nowe podstrony (`OLD` w `worker/index.js`).
- Dopóki jest sekret `SITE_PASSWORD`: hasło na wszystkim, `robots.txt` = `Disallow: /`, nagłówek `X-Robots-Tag: noindex` i meta `noindex` w każdej stronie. Po zmiennej `PUBLIC=1` wszystko to znika samo.
- `.github/workflows/zdjecia.yml` – GitHub pobiera zdjęcia ze starej strony do `public/img/`.
- `worker/index.js` – hasło na wejściu (Basic Auth). Sekret `SITE_PASSWORD` ustawia się w Cloudflare
  (Workers & Pages → ajd-strona → Settings → Variables and Secrets). Bez sekretu strona jest zamknięta.
  Po starcie publicznym: zmienna `PUBLIC` = `1`.
- Wdrożenie: Cloudflare Workers Builds, push na `main` → `npx wrangler deploy`.

Zasady: nic nie zmyślamy (treści i zdjęcia z obecnej ajd.org.pl), żadnych sekretów w repo,
nie ruszamy działającej www.ajd.org.pl bez zgody Marcina.
