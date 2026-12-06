# Agnus Unawatuna website (static)

The complete site is in `public/`: plain HTML, CSS and images, so it needs no server or database.

- `build.py` creates every page in `public/`, and all the page text is written in it. To change wording, edit `build.py` and run `python3 build.py`.
- `content/terms.json` holds the Terms & conditions text. `images.json` and `awards.json` list image sizes.
- `public/images/` holds the self-hosted WebP photos.
- `public/_redirects` sends old Squarespace addresses to the new pages.
- `public/_headers` sets caching rules. Pages link to `site.css` and `site.js` with a content hash (`?v=…`), so visitors get the new version straight after each deploy.
- Bookings go to Cloudbeds (property `nVLZPO`). The live widget is on `/rooms/` and `/book-your-stay/`.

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
