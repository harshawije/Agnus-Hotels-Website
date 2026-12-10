# Agnus Unawatuna website (static)

The complete site is in `public/`: plain HTML, CSS and images, so it needs no server or database.

- `build.py` creates every page in `public/`, and all the page text is written in it. To change wording, edit `build.py` and run `python3 build.py`.
- `content/terms.json` holds the Terms & conditions text. `images.json` and `awards.json` list image sizes.
- `public/images/` holds the self-hosted WebP photos.
- `public/_redirects` sends old Squarespace addresses to the new pages.
- `public/_headers` sets caching rules. Pages link to `site.css` and `site.js` with a content hash (`?v=…`), so visitors get the new version straight after each deploy.
- Bookings go to Cloudbeds (property `nVLZPO`). The live widget is on `/rooms/` and `/book-your-stay/`.

## Other languages (French, German, Spanish, Russian, Chinese)

Every page is also published at `/fr/`, `/de/`, `/es/`, `/ru/` and `/zh/` (for example `/fr/rooms/`), with a language menu in the header. `build.py` makes these pages from the English ones, so their layout always matches.

- The translations are in `content/i18n/fr.json`, `de.json`, `es.json`, `ru.json` and `zh.json`. Each file lists every English text on the site next to its translation, so a translator can review a language without touching code.
- They were machine-translated. Have a native speaker check each language.
- After changing English text, run `python3 build.py --update-translations`. New or changed texts are added to each language file with an empty translation, and texts no longer used are removed. Until a translation is filled in, the page shows the English text, and the build lists how many are missing.
- In a translation, keep any HTML tags (such as `<strong>` or `<a href="…">`) exactly as they appear in the English.
- The booking buttons and widget open Cloudbeds in the same language. Cloudbeds' Chinese booking page uses Traditional characters.
- Each page tells Google about its other language versions (`hreflang`), and all languages are listed in `sitemap.xml`. The English addresses are unchanged.

## Publish on Cloudflare Pages (free)

The Cloudflare Pages project is connected to this repository:

- Production branch: `master`
- Framework preset: None, with no build command
- Build output directory: `public` (also set in `wrangler.toml`, which Cloudflare reads on every deployment)

Every push to `master` publishes the site. Run `python3 build.py` and commit the updated `public/` folder before pushing.

When the site is ready to replace Squarespace, add `agnushotels.com` and `www.agnushotels.com` under Custom domains.

## Moving the domain away from Squarespace

Keep these DNS records exactly as they are, or Google Workspace email stops working:

- MX records: `aspmx.l.google.com` (priority 1), `alt1/alt2.aspmx.l.google.com` (5), `alt3/alt4.aspmx.l.google.com` (10)
- TXT `v=spf1 include:_spf.google.com ~all`
- TXT `google-site-verification=…` (copy it from Squarespace DNS)
- Any DKIM TXT record (`google._domainkey`) shown in Squarespace DNS
