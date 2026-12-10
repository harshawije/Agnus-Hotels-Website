# Handoff: deploy Agnus Travels to Cloudflare Pages and move agnustravels.com

Instructions for a Claude Code session running on the owner's computer, where Chrome is signed in to Cloudflare and Squarespace. Give this whole file to that session as its task.

## Goal

1. Publish the static site in `agnus-travels/` as its **own** Cloudflare Pages project, `agnus-travels`.
2. Serve it at `https://agnustravels.com` (and `www.agnustravels.com`) by moving the domain's DNS from Squarespace to Cloudflare.
3. Keep any email on agnustravels.com working.

## Ground rules

- **Do not touch the hotel site.** The `Agnus-Hotels-Website` repo already deploys the hotel site (`public/`, from `master`) to its own Pages project, and `agnushotels.com` is already a Cloudflare zone. Don't edit, redeploy or rename that project, and don't change agnushotels.com DNS.
- **Ask the owner before each step that changes something live:** creating the Pages project, adding the domain to Cloudflare, changing nameservers at Squarespace, and anything that costs money. Show exactly what will change first.
- Never paste or print API tokens, passwords or auth codes into the chat or into files. Use `wrangler login` (browser sign-in) and the owner's own browser sessions.
- If a step fails twice, stop and explain. Don't improvise around Cloudflare or Squarespace errors.

## Facts already established (checked 10 Dec 2026)

- Repo: `github.com/harshawije/Agnus-Hotels-Website` (renamed from `django-deployment-example`). The site is on branch `claude/stoic-franklin-rztuho`:
  - `agnus-travels/` holds the finished site: plain HTML, CSS, JS and images, with no build step. It includes `_headers`, `robots.txt`, `sitemap.xml` and `404.html`.
  - `agnus-travels-src/` holds `build.py` and `content.py`, which regenerate the site, plus a README.
- `master` has a `wrangler.toml` at the root pointing Cloudflare at `public/` (the hotel site). The Agnus Travels project must not build from `master`.
- agnustravels.com:
  - registrar: Squarespace Domains; registered 2025-03-12, expires 2028-03-12
  - nameservers: `ns-cloud-e1…e4.googledomains.com` (Squarespace-managed DNS)
  - `A @ 198.185.159.144` and `CNAME www → ext-sq.squarespace.com` (a Squarespace site)
  - `MX 10 mxa.mailgun.org`, `MX 10 mxb.mailgun.org` and `TXT v=spf1 include:mailgun.org ~all` (Mailgun email)
- Nobody has yet checked what the Squarespace site at agnustravels.com shows.

## Step 1. Get the code and check it

```bash
git clone -b claude/stoic-franklin-rztuho https://github.com/harshawije/Agnus-Hotels-Website.git agnus-travels-deploy
```

```bash
cd agnus-travels-deploy && ls agnus-travels
```

Expected: `index.html tours.html services.html trade.html about.html contact.html privacy.html 404.html _headers robots.txt sitemap.xml css js img`.

Optional local check:

```bash
python3 -m http.server 8080 --directory agnus-travels
```

Open http://localhost:8080 and click through every page.

## Step 2. Look before changing anything

1. Open https://agnustravels.com in Chrome and note what's there: a Squarespace site, a "coming soon" page, or nothing. If it's a real site with content, **stop and ask the owner** whether it can be replaced.
2. Record the current DNS so it can be restored:

```bash
for t in A AAAA CNAME MX TXT NS; do echo "== $t"; dig +short agnustravels.com $t; done; dig +short www.agnustravels.com CNAME
```

3. In Squarespace (account.squarespace.com → Domains → agnustravels.com → DNS), screenshot or copy **every** record, including DKIM records such as `*._domainkey` and any Mailgun verification TXT or CNAME (such as `email.agnustravels.com`). `dig` can't see these if you don't know their names.
4. Ask the owner whether the Mailgun email on agnustravels.com is in use. Either way, keep those records.

## Step 3. Create the Pages project (ask first)

**Preferred: Git integration, so every push redeploys.** Do this in Chrome on the Cloudflare dashboard:

- Workers & Pages → Create → Pages → Connect to Git → `harshawije/Agnus-Hotels-Website`
- Project name: `agnus-travels`
- Production branch: `claude/stoic-franklin-rztuho`
- Framework preset: None. Build command: leave empty. Build output directory: `agnus-travels`
- Save and Deploy.

**Fallback: direct upload with wrangler**, which needs redeploying by hand after each change:

```bash
npx wrangler login
```

```bash
npx wrangler pages project list
```

```bash
npx wrangler pages deploy agnus-travels --project-name agnus-travels --branch main
```

Check that `agnus-travels` doesn't already exist in the project list, and never deploy over the hotel's project.

## Step 4. Test the pages.dev address

Open `https://agnus-travels.pages.dev` (or the URL Cloudflare printed) and check:

- [ ] Home, Tours, Services, Travel trade, About us, Contact and Privacy all load with photos.
- [ ] `/about` works without `.html`, and `/does-not-exist` shows the Agnus Travels "page not found" page with its styling.
- [ ] The mobile menu opens at phone width.
- [ ] On Contact, filling the form and pressing "Send via WhatsApp" opens WhatsApp with the message prefilled. Don't actually send it.
- [ ] `/sitemap.xml` and `/robots.txt` load.

```bash
curl -sI https://agnus-travels.pages.dev/ | grep -iE "x-content-type|referrer-policy"
```

## Step 5. Move agnustravels.com DNS to Cloudflare (ask first)

This copies what was done for agnushotels.com. It changes **nameservers only**; the domain stays registered at Squarespace.

1. In Cloudflare: Add a domain → `agnustravels.com` → Free plan.
2. Compare the DNS records Cloudflare imported against the full list from Step 2. Add anything missing, especially:
   - `MX @ mxa.mailgun.org` (10) and `MX @ mxb.mailgun.org` (10)
   - `TXT @ v=spf1 include:mailgun.org ~all`
   - every DKIM or verification record from Squarespace (for example `*._domainkey` TXT and `email` CNAME), set to **DNS only** (grey cloud)
3. Delete the imported `A @ 198.185.159.144` and `CNAME www → ext-sq.squarespace.com` (the old Squarespace site).
4. In the Pages project → Custom domains, add `agnustravels.com`, then `www.agnustravels.com`. Cloudflare creates the records once the zone is active.
5. Show the owner the two Cloudflare nameservers. After they confirm, change the nameservers in Squarespace: Domains → agnustravels.com → DNS settings → Use custom nameservers. In Chrome you may do this for them after their OK.
6. Wait for the zone to become active (minutes to a few hours), then check:

```bash
dig +short agnustravels.com NS
```

```bash
dig +short agnustravels.com MX
```

```bash
curl -sI https://agnustravels.com/ | head -5
```

7. Optional, only if the owner asks: redirect `www` to the bare domain (or the reverse) with a Cloudflare Redirect Rule, so only one address is used.

Not needed: transferring the domain registration itself to Cloudflare. Changing nameservers is enough. Do it only if the owner explicitly asks; it costs money and needs the domain unlocked and an auth code from Squarespace.

## Step 6. Afterwards

- If the final address is not `https://agnustravels.com`, change `SITE` near the top of `agnus-travels-src/build.py`, run `python3 agnus-travels-src/build.py`, and commit and push to `claude/stoic-franklin-rztuho`. With Git integration, Cloudflare redeploys on its own.
- Ask the owner which email address and phone number Agnus Travels should show. The site currently shows the hotel's: `reservations@agnushotels.com` and +94 77 520 0029. To change them, edit `EMAIL`/`PHONE`/`PHONE_DISPLAY`/`WA` in `build.py` and `EMAIL`/`WHATSAPP` at the top of `agnus-travels/js/site.js`, then rebuild, commit and push. Don't switch to an @agnustravels.com address until someone has confirmed that inbox receives mail.
- Company registration and SLTDA numbers are commented out in `build.py`. Fill them in if the owner provides them.
- Report back: the live URL, the pages.dev URL, the DNS records now set, and anything left undone.

## Rollback

- Site problems: in Pages → Deployments, roll back to an earlier deployment.
- DNS problems: in Squarespace, switch the nameservers back to Squarespace defaults, which restores the records saved in Step 2.
