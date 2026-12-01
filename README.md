# Nowa strona Akademii Jeździeckiej Dawidy

Statyczna strona (jeden plik `public/index.html`) serwowana przez Cloudflare Worker `ajd-strona`
pod adresem testowym `nowe.ajd.org.pl`.

- `src/` – szablon strony, style (`style.css` wspólne, `wersje.css` wersje A/B/C), logo (ścieżka SVG).
- `scripts/build.py` – składa `public/index.html` i listę zdjęć `scripts/zdjecia.txt`. Uruchom: `python3 scripts/build.py`.
- `.github/workflows/zdjecia.yml` – GitHub pobiera zdjęcia ze starej strony do `public/img/`.
- `worker/index.js` – hasło na wejściu (Basic Auth). Sekret `SITE_PASSWORD` ustawia się w Cloudflare
  (Workers & Pages → ajd-strona → Settings → Variables and Secrets). Bez sekretu strona jest zamknięta.
  Po starcie publicznym: zmienna `PUBLIC` = `1`.
- Wdrożenie: Cloudflare Workers Builds, push na `main` → `npx wrangler deploy`.

Zasady: nic nie zmyślamy (treści i zdjęcia z obecnej ajd.org.pl), żadnych sekretów w repo,
nie ruszamy działającej www.ajd.org.pl bez zgody Marcina.
