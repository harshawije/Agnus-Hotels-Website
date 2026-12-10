import hashlib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import PHOTOS, SERVICES, JOURNEYS, STEPS, FAQS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'agnus-travels')
E = html.escape
SITE = 'https://agnustravels.com'  # live address: used in canonical links, sitemap and social previews
PHONE_DISPLAY = '+94 77 520 0029'
PHONE = '+94775200029'
WA = 'https://wa.me/94775200029'
EMAIL = 'reservations@agnushotels.com'
ADDRESS = ['Bonavista Road, Rumassala', 'Unawatuna 80600', 'Galle, Sri Lanka']
HOURS = 'Mon – Sat, 8.00 am – 5.00 pm (Sri Lanka time)'

def ph(key, w=1500):
    return f'img/photos/{key}.jpg'

ICONS = {
  'route': '<path d="M6 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM18 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4z"/><path d="M6 15V9a4 4 0 0 1 4-4h2M18 9v6a4 4 0 0 1-4 4h-2"/>',
  'car': '<path d="M5 17h14M5 17v2M19 17v2M3 13l2-6a2 2 0 0 1 2-1h10a2 2 0 0 1 2 1l2 6v4H3z"/><circle cx="7.5" cy="14" r="1"/><circle cx="16.5" cy="14" r="1"/>',
  'bed': '<path d="M3 18V6M3 14h18v4M21 14v-3a3 3 0 0 0-3-3h-7v6"/><circle cx="7" cy="10.5" r="2"/>',
  'compass': '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
  'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
  'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
  'phone': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/>',
  'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
  'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
  'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
  'file': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
  'chat': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
  'star': '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
  'instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>',
  'facebook': '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
}
WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s1 2.6 1.1 2.7c.1.2 1.9 2.9 4.6 4.1 1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></svg>'

def icon(name, cls=''):
    return f'<svg{" class=%s" % cls if cls else ""} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

NAV = [('index.html', 'Home'), ('tours.html', 'Tours'), ('services.html', 'Services'), ('trade.html', 'Travel trade'), ('about.html', 'About us'), ('contact.html', 'Contact')]

ORG_LD = {
  "@context": "https://schema.org", "@type": "TravelAgency",
  "name": "Agnus Travels (Pvt) Ltd", "alternateName": "Agnus Travels",
  "url": SITE + "/", "telephone": PHONE, "email": EMAIL,
  "image": SITE + "/" + ph('fort'),
  "description": "Private tours, airport transfers, hotel reservations and day excursions in Sri Lanka, arranged by a team based in Unawatuna, Galle.",
  "address": {"@type": "PostalAddress", "streetAddress": "Bonavista Road, Rumassala", "addressLocality": "Unawatuna", "addressRegion": "Southern Province", "postalCode": "80600", "addressCountry": "LK"},
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"], "opens": "08:00", "closes": "17:00"}],
  "areaServed": {"@type": "Country", "name": "Sri Lanka"},
}

def ver(path):
    with open(os.path.join(OUT, path), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:8]

def page(fname, title, desc, body, current=None, ld=None, og_img='fort', root=False):
    ld_all = [ORG_LD] + (ld or [])
    nav = ''.join(f'<li><a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a></li>' for h, t in NAV)
    canonical = SITE + '/' + ('' if fname == 'index.html' else fname[:-5])
    doc = f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#1B1F27">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Agnus Travels">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/{ph(og_img)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css?v={ver('css/site.css')}">
<script type="application/ld+json">{json.dumps(ld_all if len(ld_all) > 1 else ld_all[0], ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">
  <ul>
    <li><a href="tel:{PHONE}">{icon('phone')}{PHONE_DISPLAY}</a></li>
    <li><a href="mailto:{EMAIL}">{icon('mail')}{EMAIL}</a></li>
  </ul>
  <ul><li class="hours">{icon('clock')}{HOURS}</li></ul>
</div></div>
<header class="header"><div class="wrap">
  <a class="brand" href="index.html" aria-label="Agnus Travels home"><b>AGNUS</b><small>TRAVELS</small></a>
  <button class="menu" type="button" aria-controls="nav" aria-expanded="false"><span class="sr">Menu</span>{icon('menu')}</button>
  <nav class="nav" id="nav" aria-label="Main">
    <ul>{nav}</ul>
    <a class="btn" href="contact.html">Plan your trip</a>
  </nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="footer"><div class="wrap">
  <div class="footer__grid">
    <div>
      <a class="brand brand--light" href="index.html" aria-label="Agnus Travels home"><b>AGNUS</b><small>TRAVELS</small></a>
      <p class="about">Private tours, transfers and hotel reservations across Sri Lanka, arranged by a team based on the south coast.</p>
      <div class="social">
        <a href="{WA}" aria-label="WhatsApp">{WA_SVG}</a>
      </div>
    </div>
    <div>
      <h2>Explore</h2>
      <ul>{''.join(f'<li><a href="tours.html#{j["slug"]}">{E(j["title"])}</a></li>' for j in JOURNEYS)}</ul>
    </div>
    <div>
      <h2>Company</h2>
      <ul><li><a href="about.html">About us</a></li><li><a href="services.html">Services</a></li><li><a href="trade.html">Travel trade</a></li><li><a href="contact.html">Contact</a></li><li><a href="privacy.html">Privacy &amp; booking terms</a></li></ul>
    </div>
    <div>
      <h2>Contact</h2>
      <address>Agnus Travels (Pvt) Ltd<br>{'<br>'.join(ADDRESS)}<br><a href="tel:{PHONE}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></address>
    </div>
  </div>
  <div class="footer__legal">
    <span>© <span id="year">2026</span> Agnus Travels (Pvt) Ltd. All rights reserved.</span>
    <!-- Add when available: Company Reg. No. PV 000000 · SLTDA Reg. No. 000/00/0000 -->
    <span>Registered in Sri Lanka · Unawatuna, Galle</span>
  </div>
</div></footer>
<a class="wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}<span>Chat on WhatsApp</span></a>
<script src="js/site.js?v={ver('js/site.js')}" defer></script>
</body>
</html>
'''
    if root:
        doc = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|/)', r'\1="/', doc)
    with open(os.path.join(OUT, fname), 'w') as f:
        f.write(doc)

def service_cards(items):
    out = []
    for s in items:
        ticks = ''.join(f'<li>{E(p)}</li>' for p in s['points'])
        out.append(f'<article class="card"><div class="ico">{icon(s["icon"])}</div><h3>{E(s["title"])}</h3><p>{E(s["text"])}</p><ul class="ticks">{ticks}</ul></article>')
    return '<div class="grid">' + ''.join(out) + '</div>'

def journey_cards():
    out = []
    for j in JOURNEYS:
        out.append(f'''<a class="jcard" href="tours.html#{j["slug"]}">
  <img src="{ph(j["photo"], 750)}" alt="{E(j["alt"])}" loading="lazy" width="750" height="563">
  <div class="body"><div class="meta"><span>{E(j["duration"])}</span><span>{E(j["region"])}</span></div><h3>{E(j["title"])}</h3><p>{E(j["summary"])}</p><span class="more">View itinerary</span></div>
</a>''')
    return '<div class="journeys">' + ''.join(out) + '</div>'

def faq_block(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items) + '</div>'

def steps_block():
    return '<ol class="steps">' + ''.join(f'<li><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in STEPS) + '</ol>'

def cta(title='Tell us where you would like to go.', text='Send a few details and we will reply with a day-by-day plan and a written quote. No obligation, and no payment until you confirm.', img='unawatuna'):
    return f'''<section class="cta" aria-labelledby="cta-h">
  <img src="{ph(img)}" alt="" loading="lazy">
  <div class="wrap"><p class="eyebrow" style="color:var(--accTx)">Start planning</p><h2 id="cta-h">{E(title)}</h2><p class="lead">{E(text)}</p>
  <div class="btns"><a class="btn" href="contact.html">Send an enquiry</a><a class="btn btn--light" href="{WA}" target="_blank" rel="noopener">WhatsApp us</a></div></div>
</section>'''

def interest_options(selected=''):
    opts = [('', 'Select an option'), ('Tailor-made tour', 'A tailor-made tour')] + [(j['title'], j['title']) for j in JOURNEYS] + [
        ('Airport transfer', 'Airport transfer'), ('Day excursion', 'Day excursion'), ('Hotel reservation', 'Hotel reservation'), ('Group / corporate travel', 'Group or corporate travel'), ('Travel trade partnership', 'Travel trade partnership (agents & operators)')]
    return ''.join(f'<option value="{E(v)}">{E(t)}</option>' for v, t in opts)

# ---------- Home ----------
home = f'''
<section class="hero" aria-labelledby="hero-h">
  <img src="{ph('fort', 2500)}" alt="Galle Fort ramparts and lighthouse at the edge of the Indian Ocean" fetchpriority="high">
  <div class="wrap">
    <p class="eyebrow">Agnus Travels · Sri Lanka</p>
    <h1 id="hero-h">Sri Lanka, planned by <em>people who live here.</em></h1>
    <p class="lead">Private tours, airport transfers, hotel reservations and day excursions, arranged by our team in Unawatuna on the south coast.</p>
    <div class="btns"><a class="btn" href="contact.html">Plan your trip</a><a class="btn btn--light" href="tours.html">Explore tours</a></div>
  </div>
</section>
<div class="wrap quick">
  <form action="contact.html" method="get" aria-label="Start an enquiry">
    <div class="field"><label for="q-interest">I'm interested in</label><select id="q-interest" name="interest">{interest_options()}</select></div>
    <div class="field"><label for="q-arrival">Arrival date</label><input id="q-arrival" type="date" name="arrival"></div>
    <div class="field"><label for="q-adults">Adults</label><input id="q-adults" type="number" name="adults" min="1" max="50" value="2"></div>
    <button class="btn btn--ink" type="submit">Start my enquiry</button>
  </form>
</div>
<section class="trust" aria-label="Why travel with us"><div class="wrap"><ul>
  <li>{icon('route')}<div><b>Private tours only</b><span>Your own vehicle, chauffeur and pace.</span></div></li>
  <li>{icon('file')}<div><b>Written quotes</b><span>Every inclusion listed before you pay.</span></div></li>
  <li>{icon('pin')}<div><b>Based in Galle District</b><span>A local team in Unawatuna.</span></div></li>
  <li>{icon('chat')}<div><b>Support while you travel</b><span>Reach us by phone or WhatsApp.</span></div></li>
</ul></div></section>

<section class="section" aria-labelledby="svc-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">What we do</p><h2 id="svc-h">Everything you need to travel Sri Lanka well</h2></div><a class="btn btn--line" href="services.html">All services</a></div>
  {service_cards(SERVICES[:3])}
</div></section>

<section class="section section--cream" aria-labelledby="tours-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">Sample journeys</p><h2 id="tours-h">Itineraries to start from</h2><p class="lead">Every tour is private and can be changed: add days, swap hotels or combine routes.</p></div><a class="btn btn--line" href="tours.html">View all tours</a></div>
  {journey_cards()}
</div></section>

<section class="section" aria-labelledby="south-h"><div class="wrap split">
  <img src="{ph('stilt')}" alt="Stilt fishermen on poles in the surf near Koggala" loading="lazy">
  <div>
    <p class="eyebrow">Why the south coast</p>
    <h2 id="south-h">We start where we know best</h2>
    <p class="lead">Our office is on the Rumassala hillside above Unawatuna, minutes from Galle Fort, Jungle Beach and the stilt fishermen of Koggala. We know which beaches are calm in which month, and which drivers and guides to trust.</p>
    <ul class="ticks"><li>Galle Fort, a UNESCO World Heritage Site, 15 minutes away</li><li>Whale watching from Mirissa between November and April</li><li>Yala and Udawalawe national parks within a day's drive</li></ul>
  </div>
</div></section>

<section class="section section--ink" aria-labelledby="how-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">How it works</p><h2 id="how-h">From first message to final drop-off</h2></div></div>
  {steps_block()}
</div></section>

<section class="section section--cream" aria-labelledby="faq-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">Questions</p><h2 id="faq-h">Frequently asked</h2></div></div>
  {faq_block(FAQS)}
</div></section>
{cta()}
'''
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}
page('index.html', 'Agnus Travels | Private Tours & Transfers in Sri Lanka', 'Agnus Travels (Pvt) Ltd arranges private tours, airport transfers, hotel reservations and day excursions across Sri Lanka from Unawatuna, Galle.', home, 'index.html', [faq_ld])

# ---------- Tours ----------
tours = [f'''<section class="hero hero--page" aria-labelledby="h"><img src="{ph('jungle_beach', 2500)}" alt="Jungle Beach below the Rumassala hillside" fetchpriority="high">
<div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Tours</p><h1 id="h">Private tours of Sri Lanka</h1><p class="lead">Sample itineraries to start the conversation. Dates, hotels and pace are all yours to change.</p>
<div class="jump">{''.join(f'<a href="#{j["slug"]}">{E(j["title"])}</a>' for j in JOURNEYS)}</div></div></section>''']
for j in JOURNEYS:
    days = ''.join(f'<li><div><b>{E(t)}</b><span>{E(d)}</span></div></li>' for t, d in j['days'])
    hl = ''.join(f'<li>{E(h)}</li>' for h in j['highlights'])
    inc = ''.join(f'<li>{E(h)}</li>' for h in j['includes'])
    q = html.escape(j['title']).replace(' ', '+').replace('&amp;', '%26')
    tours.append(f'''<section class="tour" id="{j["slug"]}" aria-labelledby="{j["slug"]}-h"><div class="wrap">
  <div class="tour__top">
    <img src="{ph(j["photo"])}" alt="{E(j["alt"])}" loading="lazy">
    <div><div class="meta"><span>{E(j["duration"])}</span><span>{E(j["region"])}</span><span>Private tour</span></div>
      <h2 id="{j["slug"]}-h">{E(j["title"])}</h2><p class="lead">{E(j["summary"])}</p>
      <h3>Highlights</h3><ul class="ticks">{hl}</ul>
      <div class="btns" style="margin-top:26px"><a class="btn" href="contact.html?interest={q}">Enquire about this tour</a></div>
    </div>
  </div>
  <div class="tour__cols">
    <div><h3>Day by day</h3><ol class="days">{days}</ol></div>
    <div><h3>Usually included</h3><ul class="ticks">{inc}</ul><p class="note">Prices depend on dates, hotel choice and group size, so each tour is quoted individually. Your written quote lists exactly what is and is not included.</p></div>
  </div>
</div></section>''')
tours.append(cta('Not quite the trip you had in mind?', 'Tell us what you would like to see and how long you have. We will build an itinerary around it.', 'pagoda'))
trip_ld = [{"@context": "https://schema.org", "@type": "TouristTrip", "name": j['title'], "description": j['summary'], "image": SITE + "/" + ph(j['photo']), "url": f"{SITE}/tours.html#{j['slug']}", "provider": {"@type": "TravelAgency", "name": "Agnus Travels (Pvt) Ltd"}, "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Day {i + 1}: {t}"} for i, (t, _) in enumerate(j['days'])]}} for j in JOURNEYS]
page('tours.html', 'Private Tours of Sri Lanka | Agnus Travels', 'Sample private itineraries: Galle and the south coast, whales and wildlife, beaches, and a classic 10-day Sri Lanka circuit. Every tour can be tailored.', '\n'.join(tours), 'tours.html', trip_ld, 'jungle_beach')

# ---------- Services ----------
services = f'''<section class="hero hero--page" aria-labelledby="h"><img src="{ph('unawatuna', 2500)}" alt="Unawatuna Bay with boats moored near the beach" fetchpriority="high">
<div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Services</p><h1 id="h">Our services</h1><p class="lead">Book a complete tour, or only the part you need.</p></div></section>
<section class="section"><div class="wrap">
  <div class="head"><div><p class="eyebrow">What we arrange</p><h2>One team for the whole journey</h2><p class="lead">Every service is quoted in writing before you confirm, and you deal with the same coordinator from start to finish.</p></div></div>
  {service_cards(SERVICES)}
</div></section>
<section class="section section--cream"><div class="wrap split">
  <img src="{ph('hotel')}" alt="Hotel room with floor-to-ceiling windows overlooking Galle Bay" loading="lazy">
  <div><p class="eyebrow">Where you stay</p><h2>Hotels chosen with care</h2><p class="lead">We recommend boutique and family-run hotels we know well, from hillside rooms above Galle Bay to tea-country bungalows, and we confirm every night in writing.</p>
  <div class="btns"><a class="btn" href="contact.html?interest=Hotel+reservation">Ask about hotels</a></div></div>
</div></section>
<section class="section section--ink"><div class="wrap">
  <div class="head"><div><p class="eyebrow">How it works</p><h2>Simple, clear and in writing</h2></div></div>
  {steps_block()}
</div></section>
{cta()}'''
page('services.html', 'Travel Services in Sri Lanka | Agnus Travels', 'Tailor-made tours, airport transfers, chauffeur drives, hotel reservations, day excursions and group travel in Sri Lanka.', services, 'services.html', og_img='unawatuna')

# ---------- About ----------
about = f'''<section class="hero hero--page" aria-labelledby="h"><img src="{ph('pagoda', 2500)}" alt="The Japanese Peace Pagoda on the Rumassala hillside" fetchpriority="high">
<div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / About us</p><h1 id="h">About Agnus Travels</h1><p class="lead">A Sri Lankan travel company based on the Rumassala hillside in Unawatuna.</p></div></section>
<section class="section"><div class="wrap split">
  <div><p class="eyebrow">Who we are</p><h2>Local knowledge, properly organised</h2>
  <p class="lead">Agnus Travels (Pvt) Ltd is a private limited company registered in Sri Lanka. We plan and arrange private travel across the island: tours, transfers, hotels and excursions.</p>
  <p class="lead" style="margin-top:16px">We are based in Unawatuna, near Galle, and work with drivers, guides and hotels we know personally. Our aim is simple: a well-paced trip, honest advice and a clear written quote.</p></div>
  <img src="{ph('unawatuna')}" alt="Unawatuna Bay" loading="lazy">
</div></section>
<section class="section section--cream"><div class="wrap">
  <div class="head"><div><p class="eyebrow">How we work</p><h2>What you can expect from us</h2></div></div>
  <div class="values">
    <div><h3>Straight answers</h3><p>If a place is crowded, a season is wet or a drive is too long, we say so and suggest a better option.</p></div>
    <div><h3>Everything in writing</h3><p>Itinerary, hotels, inclusions and price are confirmed in writing before you pay anything.</p></div>
    <div><h3>One point of contact</h3><p>The person who plans your trip is the person you call while you travel.</p></div>
    <div><h3>Respect for the places we visit</h3><p>We favour local guides, family-run stays and operators who treat wildlife responsibly.</p></div>
  </div>
</div></section>
<section class="section" aria-labelledby="co-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">Company information</p><h2 id="co-h">Company details</h2></div></div>
  <dl class="facts">
    <dt>Registered name</dt><dd>Agnus Travels (Pvt) Ltd</dd>
    <!-- <dt>Company registration no.</dt><dd>PV 000000</dd> -->
    <!-- <dt>SLTDA registration</dt><dd>000/00/0000</dd> -->
    <dt>Registered office</dt><dd>{', '.join(ADDRESS)}</dd>
    <dt>Telephone</dt><dd><a href="tel:{PHONE}">{PHONE_DISPLAY}</a></dd>
    <dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
    <dt>Office hours</dt><dd>{HOURS}</dd>
  </dl>
</div></section>
{cta()}'''
page('about.html', 'About Us | Agnus Travels (Pvt) Ltd', 'Agnus Travels (Pvt) Ltd is a Sri Lankan travel company based in Unawatuna, Galle, arranging private tours, transfers and hotels across the island.', about, 'about.html', og_img='pagoda')

# ---------- Contact ----------
contact = f'''<section class="hero hero--page" aria-labelledby="h"><img src="{ph('unawatuna', 2500)}" alt="Unawatuna Bay" fetchpriority="high">
<div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Contact</p><h1 id="h">Plan your trip</h1><p class="lead">Tell us a little about your plans. We usually reply within one working day.</p></div></section>
<section class="section"><div class="wrap contact">
  <form class="form" id="enquiry" novalidate aria-describedby="form-help">
    <div><h2 style="font-size:28px">Send an enquiry</h2><p class="hint" id="form-help">Fields marked <span class="req">*</span> are required. Your message opens in WhatsApp or your email app, ready to send.</p></div>
    <div class="row">
      <div class="field"><label for="f-name">Full name <span class="req">*</span></label><input id="f-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="f-email">Email <span class="req">*</span></label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
    </div>
    <div class="row">
      <div class="field"><label for="f-phone">Phone / WhatsApp</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
      <div class="field"><label for="f-country">Country of residence</label><input id="f-country" name="country" autocomplete="country-name"></div>
    </div>
    <div class="field"><label for="f-interest">Interested in</label><select id="f-interest" name="interest">{interest_options()}</select></div>
    <div class="row">
      <div class="field"><label for="f-arrival">Arrival date</label><input id="f-arrival" name="arrival" type="date"></div>
      <div class="field"><label for="f-nights">Nights</label><input id="f-nights" name="nights" type="number" min="1" max="60"></div>
      <div class="field"><label for="f-adults">Adults</label><input id="f-adults" name="adults" type="number" min="1" max="50" value="2"></div>
      <div class="field"><label for="f-children">Children</label><input id="f-children" name="children" type="number" min="0" max="20" value="0"></div>
    </div>
    <div class="field"><label for="f-message">Tell us about your trip</label><textarea id="f-message" name="message" placeholder="Places you would like to see, pace, hotel style, budget, special occasions…"></textarea></div>
    <label class="check"><input type="checkbox" name="consent" required><span>I agree that Agnus Travels may use these details to reply to my enquiry, as described in the <a href="privacy.html">privacy notice</a>. <span class="req">*</span></span></label>
    <p class="err" id="form-error" role="alert"></p>
    <div class="btns">
      <button class="btn" type="submit" name="via" value="whatsapp">{WA_SVG} Send via WhatsApp</button>
      <button class="btn btn--line" type="submit" name="via" value="email">{icon('mail')} Send by email</button>
    </div>
    <p class="hint" id="form-done" hidden role="status">Thank you. If WhatsApp or your email app did not open, contact us at <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="tel:{PHONE}">{PHONE_DISPLAY}</a>.</p>
  </form>
  <aside class="side" aria-label="Contact details">
    <div class="card"><div class="ico">{icon('phone')}</div><h3>Call us</h3><a href="tel:{PHONE}">{PHONE_DISPLAY}</a><p class="hint">{HOURS}</p></div>
    <div class="card"><div class="ico">{icon('chat')}</div><h3>WhatsApp</h3><a href="{WA}" target="_blank" rel="noopener">Message us on WhatsApp</a></div>
    <div class="card"><div class="ico">{icon('mail')}</div><h3>Email</h3><a href="mailto:{EMAIL}">{EMAIL}</a></div>
    <div class="card"><div class="ico">{icon('pin')}</div><h3>Office</h3><address style="font-style:normal;color:var(--soft)">Agnus Travels (Pvt) Ltd<br>{'<br>'.join(ADDRESS)}</address></div>
    <iframe class="map" title="Map showing Rumassala, Unawatuna" src="https://www.google.com/maps?q=Rumassala,+Unawatuna,+Sri+Lanka&z=14&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
  </aside>
</div></section>'''
page('contact.html', 'Contact & Enquiries | Agnus Travels', 'Contact Agnus Travels in Unawatuna, Sri Lanka by phone, WhatsApp or email, or send a trip enquiry online.', contact, 'contact.html', og_img='unawatuna')

# ---------- Travel trade ----------
TRADE = [
    {'icon': 'bed', 'title': 'Hotel reservations', 'text': 'Rooms in Unawatuna, Galle and along the south coast, confirmed in writing with guest names, room types and meal plans.', 'points': ['Written confirmation per booking', 'Name and date changes handled', 'Special requests passed on']},
    {'icon': 'car', 'title': 'Transfers & excursions', 'text': 'Airport transfers, chauffeur drives and day excursions for your clients, arranged alongside their stay.', 'points': ['Meet-and-greet at CMB', 'Galle Fort, whales, safaris', 'Fixed prices agreed in advance']},
    {'icon': 'users', 'title': 'Groups & allotments', 'text': 'Room blocks and programmes for families, weddings, incentive groups and tour series, subject to availability.', 'points': ['Rooming lists managed', 'One coordinator per group', 'Release dates agreed in writing']},
    {'icon': 'file', 'title': 'Invoicing & statements', 'text': 'A tax invoice from Agnus Travels (Pvt) Ltd for every booking, showing your reference, guest names and stay dates.', 'points': ['Invoice per booking', 'Monthly statements for regular partners', 'Payment by bank transfer']},
]
TRADE_STEPS = [
    ('Introduce your company', 'Send your registered company name, country, the markets you serve and a contact for reservations and accounts.'),
    ('Receive rates and terms', 'We send partner rates with payment, cancellation and release terms in writing.'),
    ('Send bookings', 'Email or WhatsApp your booking with guest names, dates, room type and any transfers or excursions.'),
    ('Confirmation and invoice', 'You receive a written confirmation, followed by an invoice quoting your booking reference.'),
]
TRADE_FAQ = [
    ('Who can become a partner?', 'Registered travel agents, tour operators and destination management companies, in Sri Lanka or abroad.'),
    ('Do you provide partner rates?', 'Yes. Partner rates and terms are sent on request once we have your company details.'),
    ('How are bookings invoiced?', 'Each confirmed booking is invoiced by Agnus Travels (Pvt) Ltd. Regular partners can also receive a monthly statement of open invoices.'),
    ('How do partners pay?', 'By bank transfer. Payment due dates are stated on each invoice and in your partner terms; credit terms for established partners can be agreed.'),
]
trade_steps_html = '<ol class="steps">' + ''.join(f'<li><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in TRADE_STEPS) + '</ol>'
trade_page = f"""<section class="hero hero--page" aria-labelledby="h"><img src="{ph('hotel')}" alt="Hotel room with wide windows overlooking Galle Bay" fetchpriority="high">
<div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Travel trade</p><h1 id="h">For travel agents &amp; tour operators</h1><p class="lead">Hotel reservations, transfers and excursions in southern Sri Lanka for your clients, with clear confirmations and invoices.</p>
<div class="btns"><a class="btn" href="contact.html?interest=Travel+trade+partnership">Become a partner</a></div></div></section>
<section class="section"><div class="wrap">
  <div class="head"><div><p class="eyebrow">Partner services</p><h2>What we handle for you</h2><p class="lead">One local partner on the south coast for your clients' stays and ground arrangements.</p></div></div>
  {service_cards(TRADE)}
</div></section>
<section class="section section--ink"><div class="wrap">
  <div class="head"><div><p class="eyebrow">How it works</p><h2>Working with Agnus Travels</h2></div></div>
  {trade_steps_html}
</div></section>
<section class="section section--cream" aria-labelledby="need-h"><div class="wrap split">
  <div><p class="eyebrow">Partner registration</p><h2 id="need-h">What we need from you</h2>
  <p class="lead">To set up your account and invoice you correctly, please send:</p>
  <ul class="ticks"><li>Registered company name and address</li><li>Country and the markets you serve</li><li>Reservations contact and accounts email for invoices</li><li>Tourism or trade licence number, where your country issues one</li></ul>
  <div class="btns" style="margin-top:26px"><a class="btn" href="contact.html?interest=Travel+trade+partnership">Send your details</a><a class="btn btn--line" href="mailto:{EMAIL}?subject=Travel%20trade%20partnership">Email us</a></div></div>
  <img src="{ph('stilt')}" alt="Stilt fishermen in the surf near Koggala" loading="lazy">
</div></section>
<section class="section" aria-labelledby="tfaq-h"><div class="wrap">
  <div class="head"><div><p class="eyebrow">Questions</p><h2 id="tfaq-h">Trade FAQ</h2></div></div>
  {faq_block(TRADE_FAQ)}
</div></section>
{cta('Send your first booking or rate request.', 'Tell us about your company and your clients. We reply within one working day.', 'fort')}"""
page('trade.html', 'Travel Trade: Agents & Tour Operators | Agnus Travels', 'Agnus Travels (Pvt) Ltd works with travel agents and tour operators: hotel reservations, transfers, excursions and group arrangements in southern Sri Lanka, with clear invoicing.', trade_page, 'trade.html', [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in TRADE_FAQ]}], og_img='hotel')

# ---------- Privacy ----------
privacy = f'''<section class="section"><div class="wrap prose">
  <p class="crumbs" style="color:var(--mute)"><a href="index.html">Home</a> / Privacy &amp; booking terms</p>
  <h1 style="font-size:clamp(34px,4vw,52px);margin:12px 0 18px">Privacy &amp; booking terms</h1>
  <p class="lead">How Agnus Travels (Pvt) Ltd handles your details, and how bookings work.</p>
  <h2>Your information</h2>
  <p>When you contact us, we receive the details you choose to send: usually your name, email address, phone number, travel dates and preferences. We use them only to reply to you, to prepare a proposal and, if you book, to arrange your travel.</p>
  <p>We share details only with the hotels, drivers, guides and operators needed to deliver services you have booked. We do not sell your information or use it for unrelated marketing.</p>
  <p>Messages sent through WhatsApp or email are also handled by those services under their own privacy policies.</p>
  <p>You can ask us at any time to see, correct or delete the information we hold about you by writing to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>Quotes and bookings</h2>
  <p>Every quote is provided in writing and lists what is and is not included. Prices are confirmed at the time of booking and may change before confirmation if hotel or transport rates change.</p>
  <p>A booking is confirmed only when we have sent written confirmation. Payment, cancellation and amendment terms for your trip are set out in your quote and confirmation, because they depend on the hotels and services you choose.</p>
  <h2>Travel documents and insurance</h2>
  <p>Travellers are responsible for holding a valid passport and the correct Sri Lanka Electronic Travel Authorisation (ETA) or visa. We strongly recommend comprehensive travel insurance.</p>
  <h2>Contact</h2>
  <p>Agnus Travels (Pvt) Ltd, {', '.join(ADDRESS)}. Telephone <a href="tel:{PHONE}">{PHONE_DISPLAY}</a>.</p>
</div></section>'''
page('privacy.html', 'Privacy & Booking Terms | Agnus Travels', 'How Agnus Travels (Pvt) Ltd handles personal information and how quotes and bookings work.', privacy, None)

# ---------- 404 ----------
nf = f'''<section class="section"><div class="wrap" style="min-height:40vh;display:grid;align-content:center;gap:18px">
<p class="eyebrow">Page not found</p><h1 style="font-size:clamp(34px,4vw,52px)">This page has wandered off.</h1>
<p class="lead">The page you were looking for does not exist or has moved.</p>
<div class="btns"><a class="btn" href="index.html">Go to the home page</a><a class="btn btn--line" href="contact.html">Contact us</a></div></div></section>'''
page('404.html', 'Page not found | Agnus Travels', 'Page not found.', nf, None, root=True)
# ---------- Cloudflare Pages + search engines ----------
PAGES = ['', 'tours', 'services', 'trade', 'about', 'contact', 'privacy']
with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'  <url><loc>{SITE}/{p}</loc></url>\n' for p in PAGES) + '</urlset>\n')
with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
    f.write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
with open(os.path.join(OUT, '_headers'), 'w') as f:
    f.write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/css/*
  Cache-Control: public, max-age=31536000, immutable

/js/*
  Cache-Control: public, max-age=31536000, immutable

/img/*
  Cache-Control: public, max-age=2592000
""")
with open(os.path.join(OUT, '_redirects'), 'w') as f:
    f.write("""# Old Squarespace addresses → matching sections of the Tours page
/beachholiday   /tours#beaches-and-bays              301
/wildlife       /tours#whales-and-wildlife           301
/galleheritage  /tours#galle-and-the-southern-coast  301
""")
print('built')
