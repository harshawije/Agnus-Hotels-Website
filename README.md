# Agnus Unawatuna website (static)

The complete site is in `public/`: plain HTML, CSS and images, so it needs no server or database.

- `build.py` creates every page in `public/`, and all the page text is written in it. To change wording, edit `build.py` and run `python3 build.py`.
- `content/terms.json` holds the Terms & conditions text. `images.json` and `awards.json` list image sizes.
- `public/images/` holds the self-hosted WebP photos.
- `public/_redirects` sends old Squarespace addresses to the new pages.
- `public/_headers` sets caching rules. Pages link to `site.css` and `site.js` with a content hash (`?v=…`), so visitors get the new version straight after each deploy.
- Bookings go to Cloudbeds (property `nVLZPO`). The live widget is on `/rooms/` and `/book-your-stay/`.

## How to edit the site

All page text lives in `build.py`, not in the HTML files. The HTML in `public/` is generated, so changes made directly there are lost the next time `build.py` runs.

1. **Find the text.** The top of `build.py` has a "WHERE TO CHANGE THINGS" list: room text is in `ROOMS`, questions in `FAQS`, the cancellation policy in `POLICY`, phone numbers and email near the top, and each page's own wording in its `build_...()` function (for example `build_restaurant()`). Searching `build.py` for a sentence you can see on the site also works.
2. **Edit the words between the quotes.** Leave the quotes, commas and brackets around them as they are. In page text, write `&amp;` for "&".
3. **Rebuild.** In Terminal, in this folder, run:

   ```bash
   python3 build.py
   ```

   It should end with `Built 16 pages`. An error message means a quote or bracket was removed by mistake.
4. **Check it.** Open the page from `public/` in a browser (for example `public/rooms/index.html`). Photos and styling only load fully when the site is served, so for a full preview run `python3 -m http.server -d public 8000` and open http://localhost:8000.
5. **Publish.** Commit the changes to `build.py` and `public/`. Pushing to `master` makes them live on agnushotels.com within a minute or two. For anything you want someone to look over first, push to another branch and open a pull request instead.

Other things to know:

- **Prices and availability** are not on this website. They are set in Cloudbeds.
- **Policy wording** appears in three places: `POLICY` and the matching `FAQS` answers in `build.py`, and `content/terms.json`. Change all three together.
- **Styles and colours** are in `public/assets/site.css`, and the small scripts (mobile menu, photo galleries, weather on the Wi-Fi page) are in `public/assets/site.js`. These two files are written by hand. Run `python3 build.py` after changing them, so the pages load the new version.
- **Reading the generated HTML:** each page has comments such as `<!-- Hero -->`, `<!-- Rooms list -->` and `<!-- Footer -->` marking its sections. Visitors don't see them.
- `public/sitemap.xml` gets today's date on every build. Commit it, or leave it out of the commit if nothing else changed.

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
