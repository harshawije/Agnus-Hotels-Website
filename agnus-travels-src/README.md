# Agnus Travels website (static)

The finished site is in `agnus-travels/`: plain HTML, CSS, JavaScript and images. It needs no server or database.

- `agnus-travels-src/build.py` writes every page in `agnus-travels/`. Page text for tours, services and FAQs is in `agnus-travels-src/content.py`; the rest is in `build.py`.
- To change wording, edit those files and run `python3 agnus-travels-src/build.py`, then commit the updated `agnus-travels/` folder.
- Company details (phone, WhatsApp, email, address, hours, website address) are set once near the top of `build.py`. The email and WhatsApp number used by the enquiry form are at the top of `agnus-travels/js/site.js`.
- The enquiry form has no backend: it opens a prefilled WhatsApp message or email to the company.
- Company registration and SLTDA numbers are commented out in the footer and on the About page. Fill them in `build.py` when available.
- `_headers` (security and caching), `robots.txt` and `sitemap.xml` are generated with the pages. CSS and JS links carry a content hash (`?v=…`), so visitors get changes straight after each deploy.

## Publish on Cloudflare Pages (free)

Create a separate Pages project for this site (the hotel site has its own):

1. Cloudflare dashboard → Workers & Pages → Create → Pages → Connect to Git.
2. Repository: this repository.
3. Production branch: the branch that holds this folder (currently `claude/stoic-franklin-rztuho`).
4. Framework preset: None. Build command: leave empty. Build output directory: `agnus-travels`.
5. Save and Deploy. The site appears at `https://<project-name>.pages.dev`.

Note: the hotel site keeps a `wrangler.toml` at the repository root on `master` that points Cloudflare at `public/`. If this folder is ever merged into `master`, give Agnus Travels its own repository instead, or Cloudflare will build the hotel site for this project too.

Or deploy from a computer with Node.js installed:

```bash
npx wrangler login
npx wrangler pages deploy agnus-travels --project-name agnus-travels --branch main
```

## Custom domain

`agnustravels.com` is registered through Squarespace Domains and currently points to Squarespace. To use it for this site, add it under the Pages project's Custom domains. Cloudflare will show the DNS records to set; moving the domain's DNS to Cloudflare (as was done for agnushotels.com) makes this automatic.

The domain has Mailgun email records (MX `mxa/mxb.mailgun.org` and an SPF TXT record). Keep those records when changing DNS so any email on the domain keeps working.
