#!/usr/bin/env python3
"""Build the Agnus Unawatuna static website into ./public.

Run:  python3 build.py
Then upload the ./public folder to any static host (Cloudflare Pages, Netlify, Render…).

Pages keep the same addresses as the old Squarespace site (/rooms, /restaurant, …)
so Google rankings and old links carry over. Images are self-hosted WebP in
public/images (made from the Squarespace originals) so nothing depends on
Squarespace once it is cancelled.

WHERE TO CHANGE THINGS (search this file for the name in capitals or the function)
  Booking link (Cloudbeds) ..... BOOK and WIDGET near the top; site.js has a copy of BOOK
  Phone, email, address ........ PHONE_HOTEL, PHONE_MOBILE, EMAIL, ADDRESS_LINES, WA (WhatsApp)
  Social links ................. SOCIAL
  Menu and footer links ........ NAV, FOOTER_LINKS
  Awards ....................... TRIPADVISOR, BOOKING (badge list) and awards_band() (headline, 9.4 score)
  Room names and text .......... ROOMS; room bullet points: AMENITIES
  Cancellation / child policy .. POLICY, the matching FAQS answers and content/terms.json
  Prices ....................... not on this site: rates are set in Cloudbeds
  FAQ .......................... FAQS (all of them on /faq/, a few on the home and Rooms pages)
  Restaurant / in-room menus ... MENU_DIGITAL, MENU_IN_ROOM, menu_links() (menus live in the Agnus ERP)
  Things to do ................. PLACES
  Beach shuttle ................ shuttle_section()
  Ride apps on the Wi-Fi page .. APPS
  Terms & conditions ........... content/terms.json
  Translations (fr de es ru zh)  content/i18n/<language>.json; after changing English text run
                                 python3 build.py --update-translations (see "other languages" below)
  Instagram feed (Gallery) ..... INSTAGRAM_FEED (managed at behold.so)
  YouTube videos ............... VIDEOS
  Text of one page ............. that page's build_...() function, e.g. build_home(), build_restaurant()
  Page title / Google snippet .. the last lines of that page's build_...() function
  Colours and layout ........... public/assets/site.css (hand-written)

After any change run `python3 build.py`, check the pages in public/, then commit.
Pushing to master publishes the live site (agnushotels.com) through Cloudflare Pages.
"""
import hashlib
import html
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "public"
SITE = "https://agnushotels.com"
# Cloudbeds booking engine (property nVLZPO). Every "Book" / "Check availability" button uses BOOK;
# the live widget on /rooms/ and /book-your-stay/ uses WIDGET. site.js has its own copy of BOOK
# (called BOOKING): change both together.
# WA is the WhatsApp link (the mobile number without + or spaces).
BOOK = "https://hotels.cloudbeds.com/en/reservation/nVLZPO"
WIDGET = "https://hotels.cloudbeds.com/widget/load/nVLZPO/vert?newWindow=1"
WA = "https://wa.me/94775200029"
# Image sizes, read from images.json and awards.json (filled in when the photos were converted).
TODAY = date.today().isoformat()
IMG = json.loads((ROOT / "images.json").read_text())
AWARD_IMG = json.loads((ROOT / "awards.json").read_text())

# Award badges: official files from Tripadvisor and Booking.com.
# Travellers' Choice 2026 and 2025: the winner certificates from Tripadvisor (Top 10% worldwide).
# Travellers' Choice 2024: Tripadvisor's 2024 award logo, as sent to the printers in May 2024.
# The 2020 and 2021 Booking.com awards were issued under the hotel's former name, Agnus Luxury Villa.
TRIPADVISOR = [
    ("tc-2026", "Tripadvisor Travellers' Choice 2026: top 10% worldwide"),
    ("tc-2025", "Tripadvisor Travellers' Choice 2025: top 10% worldwide"),
    ("tc-2024", "Tripadvisor Travellers' Choice Awards 2024"),
    ("tc-2023", "Tripadvisor Travellers' Choice 2023"),
    ("tc-2022-botb", "Tripadvisor Travellers' Choice Best of the Best 2022"),
    ("tc-2021", "Tripadvisor Travellers' Choice 2021"),
    ("tc-2020", "Tripadvisor Travellers' Choice 2020"),
]
BOOKING = [
    ("bk-2026", "Booking.com Traveller Review Awards 2026: 9.4 out of 10"),
    ("bk-2024", "Booking.com Traveller Review Awards 2024: 9.3 out of 10"),
    ("bk-2023", "Booking.com Traveller Review Awards 2023: 9.1 out of 10"),
    ("bk-2022", "Booking.com Traveller Review Awards 2022: 9.1 out of 10"),
    ("bk-2021", "Booking.com Traveller Review Awards 2021: 9.1 out of 10, awarded as Agnus Luxury Villa"),
    ("bk-2020", "Booking.com Traveller Review Awards 2020: 9.1 out of 10, awarded as Agnus Luxury Villa"),
]
AWARD_TEXT = [a for _, a in TRIPADVISOR + BOOKING]

# ---------------------------------------------------------------- contact details
# Used in the footer, Contact page, booking panel, FAQ answers and the Wi-Fi page.
# Each phone is (as shown on the page, as dialled by a tap: digits only with +).
PHONE_HOTEL = ("+94 91 222 8822", "+94912228822")
PHONE_MOBILE = ("+94 77 520 0029", "+94775200029")
EMAIL = "reservations@agnushotels.com"
ADDRESS_LINES = ["Bonavista Road, Rumassala", "Unawatuna 80600, Sri Lanka"]
# Behold.so feed of the hotel's latest Instagram posts, shown on the Gallery page.
# Managed at behold.so (signed in with the agnus.una Instagram account).
INSTAGRAM_FEED = "https://feeds.behold.so/tOwbcXL4cawLsm29TAfz"

# Social links in the footer. The Tripadvisor link is also used by the awards section.
SOCIAL = {
    "Instagram": "https://www.instagram.com/agnus.una/",
    "Facebook": "https://www.facebook.com/agnus.unawatuna/",
    "Tripadvisor": "https://www.tripadvisor.com/Hotel_Review-g644047-d15138198-Reviews-Agnus_Unawatuna-Unawatuna_Galle_District_Southern_Province.html",
    "YouTube": "https://www.youtube.com/@agnus.unawatuna",
}

# The hotel's YouTube videos, shown with video() below. "id" is the part after watch?v= in the YouTube address.
VIDEOS = {
    "tour": {"id": "d7ovp9CUCbA", "title": "Agnus Unawatuna", "date": "2024-10-26",
             "label": "Play the video tour of Agnus Unawatuna",
             "caption": "A short tour of the hotel: the garden view rooms, the gardens, the pool and the shared spaces."},
    "rooftop": {"id": "-qepbtK2GEA", "title": "Agnus Unawatuna - Rooftop", "date": "2024-10-26",
                "label": "Play the video of the rooftop at Agnus Unawatuna",
                "caption": "The rooftop at Agnus Unawatuna: Bonavista Lounge and the infinity pool above Galle Bay."},
}

# Main menu at the top of every page: (address, label). The "Book direct" button is added in page().
NAV = [
    ("/rooms/", "Rooms"),
    ("/restaurant/", "Food & Drinks"),
    ("/lounge/", "Bonavista Lounge"),
    ("/things-to-do/", "Things to do"),
    ("/gallery/", "Gallery"),
    ("/contact/", "Contact"),
]
# "Explore" links in the footer: (address, label).
FOOTER_LINKS = [
    ("/our-story/", "Our story"),
    ("/sustainability/", "Sustainability"),
    ("/events/", "Events & celebrations"),
    ("/beaches-near-agnus-unawatuna/", "Beaches guide"),
    ("/faq/", "FAQ"),
    ("/book-your-stay/", "Book your stay"),
    ("/terms-and-conditions/", "Terms & conditions"),
]

# e() makes text safe to put in HTML (turns & into &amp; and so on).
e = html.escape


# ---------------------------------------------------------------- helpers
def img(name, alt, sizes="100vw", eager=False, cls="", style=""):
    """Responsive <img> for an image made by the image step (800 + 1600 px WebP)."""
    w, h = IMG[name]
    ratio = h / w
    width, height = 1600, round(1600 * ratio)
    attrs = [
        f'src="/images/{name}-1600.webp"',
        f'srcset="/images/{name}-800.webp 800w, /images/{name}-1600.webp 1600w"',
        f'sizes="{sizes}"',
        f'width="{width}" height="{height}"',
        f'alt="{e(alt)}"',
        'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"',
        'decoding="async"',
    ]
    if cls:
        attrs.append(f'class="{cls}"')
    if style:
        attrs.append(f'style="{style}"')
    return "<img " + " ".join(attrs) + ">"


def video(key):
    """A YouTube video that loads only when the visitor presses play (site.js swaps in the player).
    Until then it is just the poster picture, so the page stays fast. Without JavaScript it opens YouTube."""
    v = VIDEOS[key]
    vid, watch = v["id"], f"https://www.youtube.com/watch?v={v['id']}"
    return f"""<figure class="video">
  <a class="video__poster" href="{watch}" data-yt="{vid}" aria-label="{e(v['label'])}" target="_blank" rel="noopener">
    <img src="https://i.ytimg.com/vi/{vid}/maxresdefault.jpg" srcset="https://i.ytimg.com/vi/{vid}/hqdefault.jpg 480w, https://i.ytimg.com/vi/{vid}/maxresdefault.jpg 1280w" sizes="(max-width:1000px) 100vw, 1000px" width="1280" height="720" alt="" loading="lazy" decoding="async">
    <span class="video__btn" aria-hidden="true"></span>
  </a>
  <figcaption>{e(v['caption'])} <a href="{watch}" rel="noopener" target="_blank">Watch on YouTube</a></figcaption>
</figure>"""


def video_ld(key):
    """Search-engine details for a video (schema.org VideoObject)."""
    v = VIDEOS[key]
    return {
        "@context": "https://schema.org", "@type": "VideoObject",
        "name": v["title"], "description": v["caption"],
        "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['id']}/maxresdefault.jpg"],
        "uploadDate": v["date"],
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}",
        "contentUrl": f"https://www.youtube.com/watch?v={v['id']}",
    }


def jsonld(obj):
    """Data for Google (JSON-LD) in a <script> tag. Not visible on the page."""
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def hotel_ld():
    """Google's hotel data: name, address, phone, check-in/out times, amenities and awards.
    Keep it in step with the visible text when those facts change."""
    return {
        "@context": "https://schema.org",
        "@type": "Hotel",
        "@id": SITE + "/#hotel",
        "name": "Agnus Unawatuna",
        "url": SITE + "/",
        "description": "Boutique 15-room sea-view hotel, with 14 guest rooms to book, on Rumassala, Unawatuna, 2 km from Galle, with a rooftop infinity pool and Bonavista Lounge overlooking Galle Bay.",
        "telephone": PHONE_HOTEL[1],
        "email": EMAIL,
        "image": [SITE + "/images/hero/aerial-sunset-1600.webp", SITE + "/images/gallery/18-1600.webp"],
        "logo": SITE + "/images/icon-512.png",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Bonavista Road, Rumassala",
            "addressLocality": "Unawatuna",
            "addressRegion": "Southern Province",
            "postalCode": "80600",
            "addressCountry": "LK",
        },
        "numberOfRooms": 14,
        "checkinTime": "14:00",
        "checkoutTime": "12:00",
        "petsAllowed": False,
        "amenityFeature": [
            {"@type": "LocationFeatureSpecification", "name": n, "value": True}
            for n in ["Rooftop infinity pool", "Restaurant", "Rooftop bar (Bonavista Lounge)", "Free tuk-tuk beach shuttle",
                      "Air conditioning", "Free Wi-Fi", "Solar power"]
        ],
        "award": AWARD_TEXT,
        "sameAs": list(SOCIAL.values()),
        "potentialAction": {"@type": "ReserveAction", "target": BOOK},
    }


def faq_ld(faqs):
    """Google's FAQ data for a list of (question, answer) pairs."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs
        ],
    }


def crumbs_ld(path, title):
    """Google's breadcrumb data (Home > this page)."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": title, "item": SITE + path},
        ],
    }


def quickbook(label="Check availability"):
    """Arrive / Depart date boxes in the home page hero. They open Cloudbeds (BOOK) with the dates filled in (see site.js)."""
    return f"""<form class="quickbook" action="{BOOK}" method="get" target="_blank" aria-label="Check availability">
  <label>Arrive<input type="date" name="checkin" autocomplete="off"></label>
  <label>Depart<input type="date" name="checkout" autocomplete="off"></label>
  <button class="btn" type="submit">{label}</button>
</form>"""


def widget_panel(title="Check live availability", text=""):
    """Booking panel with the live Cloudbeds widget, used on /rooms/ and /book-your-stay/."""
    return f"""<!-- Booking panel: Cloudbeds live availability widget -->
<div class="book">
  <div class="book__copy">
    <h2 id="book-h">{title}</h2>
    <p class="lead">{text or "Pick your dates to see live rates for every room in our secure booking engine."}</p>
    <p class="muted">Prefer to talk? <a href="{WA}">WhatsApp {PHONE_MOBILE[0]}</a> or <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
  <div class="book__widget" data-label="Check availability">
    <!-- Cloudbeds booking widget: it draws the form exactly where this script tag sits. -->
    <script src="{WIDGET}"></script>
    <noscript><a class="btn" href="{BOOK}">Check availability</a></noscript>
  </div>
</div>"""




def badge(key, alt):
    """One award image from images/awards/, shown at half its stored size."""
    w, h = AWARD_IMG[key]
    return f'<img src="/images/awards/{key}.webp" width="{w // 2}" height="{h // 2}" alt="{e(alt)}" loading="lazy" decoding="async">'


def awards_band(alt=False):
    """Awards section (home, Our story and Book your stay). The badges come from TRIPADVISOR and
    BOOKING at the top of this file; the headline text and the 9.4 / 10 score are written here."""
    ta = "".join(badge(k, a) for k, a in TRIPADVISOR)
    bk = "".join(badge(k, a) for k, a in BOOKING)
    return f"""<!-- Awards: Tripadvisor and Booking.com badges -->
<section class="band{' band--alt' if alt else ''} awards" aria-labelledby="awards-h">
  <div class="wrap">
    <div class="band__head"><div><p class="eyebrow">Guest-rated</p><h2 id="awards-h">Award-winning, year after year</h2>
      <p class="muted">Every award here comes from real guest reviews.</p></div></div>
    <div class="awards__grid">
      <div class="awards__group">
        <p class="awards__stat"><strong>Travellers' Choice</strong><span>Tripadvisor, every year from 2020 to 2026, including <b>Best of the Best 2022</b></span></p>
        <div class="awards__row">{ta}</div>
        <a class="link-arrow" href="{SOCIAL['Tripadvisor']}" rel="noopener">Read our Tripadvisor reviews</a>
      </div>
      <div class="awards__group">
        <p class="awards__stat"><strong>9.4<small> / 10</small></strong><span>Booking.com guest rating, with Traveller Review Awards in 2020, 2021, 2022, 2023, 2024 and 2026. The 2020 and 2021 awards carry our former name, Agnus Luxury Villa.</span></p>
        <div class="awards__row">{bk}</div>
      </div>
    </div>
  </div>
</section>"""


def faq_html(faqs):
    """Fold-out question list for (question, answer) pairs."""
    return '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs
    ) + "</div>"



def asset_v(name):
    """Short content hash for an asset, so each change gets a new URL and is never served stale from cache."""
    return hashlib.sha1((Path(__file__).parent / "public" / "assets" / name).read_bytes()).hexdigest()[:10]

def page(path, title, description, body, *, hero_img=None, ld=(), og_image=None):
    """Wrap a page body in the shared head, header and footer.

    path: the page address · title: browser tab and Google result title · description: the
    Google result snippet · body: the page content · hero_img: photo to preload and share ·
    ld: Google data (JSON-LD) · og_image: picture shown when the page is shared, if not the hero.
    Each build_...() function passes its own title and description at the bottom."""
    canonical = SITE + path
    og = og_image or (f"/images/{hero_img}-1600.webp" if hero_img else "/images/hero/aerial-sunset-1600.webp")
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if path == href else ""}>{e(label)}</a>' for href, label in NAV
    )
    preload = (
        f'<link rel="preload" as="image" href="/images/{hero_img}-1600.webp" '
        f'imagesrcset="/images/{hero_img}-800.webp 800w, /images/{hero_img}-1600.webp 1600w" imagesizes="100vw">'
        if hero_img else ""
    )
    lds = "\n".join(jsonld(x) for x in ld)
    flinks = "".join(f'<a href="{h}">{e(t)}</a>' for h, t in FOOTER_LINKS)
    social = " · ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in SOCIAL.items())
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
{hreflang_links(path)}{md_link(path)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Agnus Unawatuna">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1B1F27">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/images/icon-512.png" type="image/png">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@300;400&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={asset_v('site.css')}">
{preload}
{lds}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<!-- Header: logo and main menu (menu links come from NAV in build.py) -->
<header class="nav">
  <div class="nav__in">
    <a class="logo" href="/" aria-label="Agnus Unawatuna home"><img src="/images/logo-white.png" alt="Agnus logo" width="42" height="52"><span translate="no">AGNUS UNAWATUNA</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
    <nav class="nav__links" id="menu" aria-label="Main">{nav}<a class="btn" href="/book-your-stay/">Book direct</a>{lang_switch(path)}</nav>
  </div>
</header>
<main id="main">
<!-- Page content -->
{body}
</main>
<!-- Footer: address, contact details, links and company details -->
<footer class="foot">
  <div class="foot__in">
    <div class="foot__brand">
      <img src="/images/logo-white.png" alt="Agnus logo" width="71" height="88" loading="lazy">
      <p class="eyebrow">Boutique Hotel · Rumassala · Galle Bay</p>
      <address>Agnus Unawatuna<br>{"<br>".join(ADDRESS_LINES)}</address>
    </div>
    <div class="foot__col">
      <p class="eyebrow">Reservations</p>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="tel:{PHONE_HOTEL[1]}">T {PHONE_HOTEL[0]}</a>
      <a href="tel:{PHONE_MOBILE[1]}">M {PHONE_MOBILE[0]}</a>
      <a href="{WA}">WhatsApp</a>
    </div>
    <div class="foot__col foot__col--explore">
      <p class="eyebrow">Explore</p>
      {flinks}
    </div>
    <p class="foot__legal" translate="no">© {date.today().year} Agnus Hotels (Private) Limited · Company Reg. No. PV 100979 · {social}</p>
  </div>
</footer>
<!-- Booking bar fixed to the bottom of the screen -->
<div class="sticky" role="region" aria-label="Quick booking">
  <span>Book direct with the Agnus team</span>
  <div><a class="btn btn--ghost" href="{WA}">WhatsApp</a><a class="btn" href="/book-your-stay/">Book now</a></div>
</div>
<script src="/assets/site.js?v={asset_v('site.js')}" defer></script>
</body>
</html>
"""


def md_link(path):
    """Points AI assistants and other tools to the Markdown copy of a page (made by build_markdown)."""
    return f'\n<link rel="alternate" type="text/markdown" href="{path}index.md">' if path in PUBLIC_PAGES else ""


def write(path, content):
    """Save a page into public/ ("/rooms/" becomes public/rooms/index.html)."""
    PAGES[path] = content
    target = OUT / path.strip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def hero(image, alt, h1, lead="", eyebrow="", crumb=None, extra=""):
    """Big photo at the top of a page with the page heading (h1).
    image: photo name in images/ · alt: photo description · h1: heading · lead: line under it ·
    eyebrow: small label above it · crumb: breadcrumb text (pages other than home) · extra: anything added below."""
    c = f'<p class="crumbs"><a href="/">Home</a> / {e(crumb)}</p>' if crumb else ""
    ey = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    cls = "hero" if not crumb else "hero hero--page"
    return f"""<!-- Hero: main photo and page heading -->
<section class="{cls}">
  {img(image, alt, eager=True)}
  <div class="hero__in">{c}{ey}<h1>{h1}</h1>{ld}{extra}</div>
</section>"""


# ---------------------------------------------------------------- content
# Bullet points shown under every room on the Rooms page.
AMENITIES = [
    "En-suite bathroom with rainfall shower",
    "Air conditioning, Smart TV with cable channels",
    "Mini fridge, tea & coffee, writing desk, in-room safe",
]
# The room types, in the order they appear on the home and Rooms pages. Names match Cloudbeds, so guests
# see the same name when they book.
#   id       -> the page anchor (/rooms/#id) and the photo names images/rooms/<id>-1 … -5
#   photos   -> (optional) use another room's photos, e.g. photos="deluxe-twin"
#   short    -> label on the pill buttons at the top of the Rooms page
#   name     -> full room name (headings, comparison table, Google data)
#   view, outdoor, wireless -> comparison table; wireless=True also adds "Wireless charging"
#   beds, guests -> bed set-up and the most guests, as set in Cloudbeds (bullet points, table, Google data)
#   booking  -> (optional) the Cloudbeds names when one room here is two room types there
#   space    -> first bullet point;  best -> the "Best for:" line
#   text     -> room description (the home page shows only its first sentence)
#   alts     -> descriptions of the five photos, for Google and screen readers
ROOMS = [
    dict(id="panoramic-double", short="Panoramic Double", name="Panoramic Deluxe Double Room with Sea View",
         view="Galle Bay view", outdoor="Private verandah & balcony", wireless=True,
         beds="Double bed", guests=2,
         space="Panoramic view, private verandah and balcony",
         best="couples who want the widest view in the hotel",
         text="Wake to sweeping views across Galle Bay, the Indian Ocean and the historic Galle skyline. With its private verandah and balcony, this distinctive double room has Agnus Unawatuna’s most expansive outlook.",
         alts=["Panoramic Deluxe Double Room with floor-to-ceiling windows over Galle Bay",
               "Balcony seating looking out to the ocean from the Panoramic Deluxe Double Room",
               "Seating area by the corner windows of the Panoramic Deluxe Double Room",
               "Galle Bay at dusk from the Panoramic Deluxe Double Room balcony",
               "Rainfall shower in the Panoramic Deluxe Double Room bathroom"]),
    dict(id="deluxe-twin", short="Double or Twin, Ocean View", name="Deluxe Double or Twin Room with Ocean View",
         view="Ocean view", outdoor="Private verandah & balcony", wireless=False,
         beds="Double bed or twin beds", guests=3,
         space="Ocean view, private verandah and balcony",
         best="couples, friends or family travelling together",
         text="Uninterrupted Indian Ocean views from a private verandah and balcony. These rooms can be set up with a double bed or twin beds, so they suit couples as well as friends or family travelling together. Tell us which you’d like when you book.",
         alts=["Ocean-view room with a double bed and full-height windows to the sea",
               "Ocean-view room with a desk, double bed and the sea beyond",
               "Balcony chairs overlooking the ocean at sunset",
               "Ocean-view room with wall-mounted TV and sea view",
               "Bathroom with blue mosaic rainfall shower"]),
    dict(id="deluxe-ocean-double", photos="deluxe-twin", short="Double, Ocean View", name="Deluxe Double Room with Ocean View",
         view="Ocean view", outdoor="Private verandah & balcony", wireless=False,
         beds="Double bed", guests=3,
         space="Ocean view, private verandah and balcony",
         best="couples who want an uninterrupted ocean view",
         text="The same uninterrupted Indian Ocean views and private verandah and balcony, with a double bed. A comfortable, bright room for couples, with the sea in front of you from morning to sunset.",
         alts=["Ocean-view room with a double bed and full-height windows to the sea",
               "Ocean-view room with a desk, double bed and the sea beyond",
               "Balcony chairs overlooking the ocean at sunset",
               "Ocean-view room with wall-mounted TV and sea view",
               "Bathroom with blue mosaic rainfall shower"]),
    dict(id="deluxe-oceanview", short="Partial Sea View", name="Deluxe Double Room with Partial Sea View",
         view="Partial sea view", outdoor="Private verandah & balcony", wireless=True,
         beds="Double bed", guests=2,
         space="Partial sea view, private verandah and balcony",
         best="a calm balance of sea and greenery",
         text="Partial sea views framed by Rumassala’s tropical greenery give this room a calm, naturally sheltered feel. Step onto the private verandah and balcony for fresh coastal air and glimpses of the ocean through the landscape.",
         alts=["Deluxe Double Room with Partial Sea View, with a king bed and ocean artwork",
               "Deluxe Double Room with Partial Sea View, with timber wardrobe and bedside lights",
               "Bed and wardrobe in the Deluxe Double Room with Partial Sea View",
               "Deluxe Double Room with Partial Sea View, with desk and TV",
               "Deluxe Double Room with Partial Sea View in evening light"]),
    dict(id="deluxe-garden-view", short="Garden View", name="Deluxe Room with Garden View",
         view="Garden view", outdoor="Private verandah & balcony", wireless=True,
         beds="Double bed or twin beds, or double bed only", guests=3,
         booking=["Deluxe Double or Twin Room with Garden View", "Deluxe Double Room with Garden View"],
         space="Garden view, private verandah and balcony",
         best="nature lovers who want a quieter room",
         text="Set beside Rumassala’s lush coastal landscape, looking towards tropical greenery and the neighbouring reserve. The private verandah and balcony is a quiet place to listen for birds and enjoy the ocean breeze. There are two versions when you book: the Deluxe Double or Twin Room with Garden View, set up with a double bed or twin beds, and the Deluxe Double Room with Garden View, with a double bed.",
         alts=["Deluxe Garden View Room with balcony doors open to the trees",
               "Balcony of the Deluxe Garden View Room with chairs and greenery",
               "Balcony overlooking the garden and trees",
               "Deluxe Garden View Room with bed, desk and balcony",
               "Bathroom with a walk-in rainfall shower"]),
    dict(id="deluxe-garden-access", short="Garden Access", name="Deluxe Room with Garden Access (Ground Floor)",
         view="Private garden", outdoor="Private garden with sun beds", wireless=True,
         beds="", guests=3,
         space="Direct access to a private garden with sun beds",
         best="couples or solo travellers who like outdoor space",
         text="These ground-floor rooms open directly onto a private garden reserved for guests in this category. Settle into your own outdoor space, relax on the sun beds and enjoy a peaceful garden retreat on Rumassala.",
         alts=["Armchairs by the glass doors opening onto the private garden",
               "Twin beds in the Deluxe Room with Garden Access",
               "Deluxe Room with Garden Access looking out to the garden",
               "Private terrace outside the Deluxe Room with Garden Access",
               "Lounge chairs and beds in the Deluxe Room with Garden Access"]),
]

# ---------------------------------------------------------------- FAQ
# (question, answer). All of them appear on /faq/ and in the FAQ data Google reads.
# Some pages pick questions by position (counting from 0): the home page shows numbers 1-3 and 5,
# and the Rooms page shows 5, 6 and 10. If you add, remove or reorder questions, check
# FAQS[...] in build_home() and build_rooms() still point at the right ones.
# Policy answers here (cancellation, children, taxes) must match POLICY below and content/terms.json.
FAQS = [
    ("What kind of hotel is Agnus Unawatuna?", "An intimate 15-room, sea-view boutique hotel on the hillside at Rumassala, 2 km from Galle, with 14 guest rooms available to book. It overlooks Galle Bay and the Indian Ocean, with tropical greenery around it and easy access to Unawatuna and Galle."),
    ("Is Agnus Unawatuna a beachfront hotel?", "No. Agnus is a hillside sea-view hotel, not a beachfront property. Its elevated Rumassala setting gives panoramic ocean views while keeping you close to the beaches around Unawatuna."),
    ("How far are the beaches, and is there a shuttle?", "The nearest beach, Jungle Beach, is about a 10-minute walk. Our free tuk-tuk shuttle takes you to Jungle Beach and picks you up again, and gives you a free one-way drop-off at Unawatuna Beach."),
    ("Do you offer airport transfers?", "Yes. We can arrange a private car to and from Bandaranaike International Airport (Colombo) and other arrival points. Airport transfers are not included in the room rate and are charged separately; send us your flight details for a quote."),
    ("How close is Agnus to Galle Fort?", "Galle Fort is about 10 minutes by tuk-tuk, depending on traffic, so it is easy to explore its streets, museums, shops and restaurants and come back to a quieter hillside."),
    ("What room categories are available?", "Seven, with the same names as in our booking engine: Panoramic Deluxe Double Room with Sea View, Deluxe Double or Twin Room with Ocean View, Deluxe Double Room with Ocean View, Deluxe Double Room with Partial Sea View, Deluxe Double or Twin Room with Garden View, Deluxe Double Room with Garden View and Deluxe Room with Garden Access (Ground Floor)."),
    ("Do all rooms have a full ocean view?", "No. The Panoramic Deluxe Double Room and the Deluxe Double or Twin and Deluxe Double rooms with Ocean View have unrestricted ocean views. The Deluxe Double Room with Partial Sea View still looks out to the ocean, though some obstacles partly block the view. Garden View rooms face the tropical landscape and Garden Access rooms open onto a private garden."),
    ("Do rooms have private outdoor space?", "Yes. All the sea-view and garden-view rooms have a private verandah and balcony. The ground-floor Deluxe Rooms with Garden Access open directly onto a private garden."),
    ("Is there a swimming pool?", "Yes. A rooftop infinity pool overlooks Galle Bay, the Indian Ocean and the distant Galle skyline. It is one of the best places in the hotel to watch the sunset."),
    ("Does the hotel have a restaurant and bar?", "Yes. The Main Restaurant, on the second floor at entrance level, serves made-to-order breakfast and Sri Lankan and international dishes. Bonavista Lounge, beside the rooftop pool, serves drinks and light dishes."),
    ("Do you serve a buffet?", "No, and that’s by choice. Every meal at Agnus is cooked to order, so your food comes to the table fresh, hot and just the way you like it, rather than sitting under a heat lamp. Choose what you fancy from our à la carte menu, and tell us how you’d like it: less spice, no onion, eggs your way."),
    ("What is breakfast like?", "Breakfast is made to order and served in the Main Restaurant, looking out over Galle Bay. Choose from the menu and we’ll cook it for you. For a traditional Sri Lankan breakfast, please let us know the day before, as it takes extra preparation."),
    ("Can you cater for allergies and dietary needs?", "Yes. Because everything is cooked to order, our kitchen can often adapt dishes, including vegetarian options. Please tell us about allergies and dietary needs before you arrive, so we can plan ahead."),
    ("Can I see the menu before I arrive?", f"Yes. Email {EMAIL} and we’ll send you the latest menu. During your stay, the restaurant, bar and in-room dining menus open on the hotel Wi-Fi."),
    ("What are the check-in and check-out times?", "Check-in is from 2pm and check-out is by 12 noon."),
    ("Can I check out late?", "Late check-out depends on availability. We’re usually full, so it’s rarely possible, but ask us on the day and we’ll do our best. You’re welcome to leave your bags with us after check-out."),
    ("Can you store our luggage?", "Yes. If you arrive before check-in or leave after check-out, we’ll look after your bags at reception."),
    ("Is there Wi-Fi?", "Yes, Wi-Fi is free for all guests. Once you connect, our guest page has the menus, today’s weather and ride apps."),
    ("Are children welcome?", "Yes. Children aged 5 and under stay free in their parents’ room; an extra bed is charged if you need one. Their meals are free when they share from your plate; if they order their own dishes, those are charged. Children aged 6 to 11, up to two sharing their parents’ room, stay on existing bedding and pay 50% of meal rates."),
    ("Are cots or cribs available?", "A crib can be requested before arrival, subject to availability. Please tell us the child’s age and your room category."),
    ("Can the hotel help arrange tours?", "Yes. We can help arrange tours, transfers and local activities, from whale watching to safaris. Contact us before arrival or speak to the team during your stay."),
    ("Can I bring my pet?", "We’re sorry, but pets can’t stay at the hotel."),
    ("What is the cancellation policy?", "For standard bookings, cancel 14 or more days before arrival for a full refund, less any bank charges. With less than 14 days’ notice, or if you don’t arrive, the full amount is charged. Early Bird offers, and all stays from 23 December to 10 January, are non-refundable."),
    ("Are taxes included in your rates?", "Yes. Our rates include all government taxes (VAT, SSCL and TDL) and the 10% service charge, so the price you see when you book is the price you pay for your room and meal plan."),
    ("Can a third person stay in our room?", "In most rooms, yes: an extra bed for a child or a third adult is charged per night and includes their meals for your plan. The Panoramic Deluxe Double Room with Sea View and the Deluxe Double Room with Partial Sea View take two guests at most, so they can’t take a third."),
    ("Can we have twin beds?", "Yes, in the Deluxe Double or Twin rooms, with Ocean View or with Garden View. They can be set up with a double bed or twin beds; tell us which you’d like when you book. Rooms with just “Double” in the name have a double bed."),
    ("How can I pay?", "You can pay by card or bank transfer. Book online and pay securely through our booking engine, or contact us to arrange a bank transfer."),
    ("Is Agnus an eco-friendly hotel?", "We work at it. About 40% of our power comes from our own solar panels, rooms have glass and ceramic water bottles instead of plastic, all wastewater is processed and reused in the garden, and our beach shuttle includes an electric tuk-tuk."),
    ("How can I book directly?", f"Use Book your stay on this site for live availability and rates, or contact {EMAIL} or {PHONE_MOBILE[0]}. Booking direct makes it easy to discuss room preferences, transfers and special requests with us."),
]

# Cancellation and children policy box, shown on /rooms/ and /book-your-stay/.
# Room prices are not on this website: they live in Cloudbeds. Keep this in step with FAQS and content/terms.json.
POLICY = """<dl>
  <dt>Taxes</dt><dd>Our rates include all taxes (VAT, SSCL and TDL) and the 10% service charge.</dd>
  <dt>Standard bookings</dt><dd>Cancel 14 or more days before arrival for a full refund, less any bank charges. With less than 14 days’ notice, or if you don’t arrive, the full amount is charged.</dd>
  <dt>Early Bird offers</dt><dd>Non-refundable.</dd>
  <dt>Super peak (23 December – 10 January)</dt><dd>All bookings are non-refundable.</dd>
  <dt>Changed dates</dt><dd>The policy follows your original arrival date, or the new one if you bring arrival forward.</dd>
  <dt>Children</dt><dd>5 and under: stay free in their parents’ room; an extra bed is charged. Meals are free when shared with parents, and charged if ordered separately. Ages 6–11 (up to two children sharing their parents’ room): 50% of meal rates, on existing bedding.</dd>
</dl>"""


# ---------------------------------------------------------------- pages

def shuttle_section(*, photos=True, alt=False, guest=False, link=("/beaches-near-agnus-unawatuna/", "Beaches guide")):
    """Free tuk-tuk beach shuttle: Jungle Beach there and back, Unawatuna Beach one way."""
    routes = [
        ("explore/jungle-beach", "Jungle Beach from above", "Free · there and back", "Jungle Beach",
         "We drop you off and pick you up. The nearest beach, a quiet cove below Rumassala, about 10 minutes on foot if you’d rather walk."),
        ("explore/unawatuna-beach", "Unawatuna Beach with palm trees", "Free · one way", "Unawatuna Beach",
         "We drop you off at the main bay, with its cafés and restaurants. For the ride back, take a tuk-tuk or PickMe, or ask us to arrange one."),
    ]
    cards = "".join(
        f"""<article class="route{'' if photos else ' route--compact'}">
      {img(im, alt_, sizes="(max-width:700px) 100vw, 50vw") if photos else ''}
      <div class="route__body"><span class="route__badge">{badge}</span><h3>{name}</h3><p>{text}</p></div>
    </article>""" for im, alt_, badge, name, text in routes)
    cta = (f'<div class="btns"><a class="btn" href="{WA}">WhatsApp reception</a><a class="btn btn--ghost" href="tel:{PHONE_HOTEL[1]}">Call reception</a></div>'
           if guest else f'<p><a class="link-arrow" href="{link[0]}">{link[1]}</a></p>')
    return f"""<!-- Free tuk-tuk beach shuttle -->
<section class="band{' band--alt' if alt else ''}" aria-labelledby="shuttle-h">
  <div class="wrap shuttle">
    <div class="shuttle__head">
      <p class="eyebrow">Free tuk-tuk shuttle</p>
      <h2 id="shuttle-h">Your ride to the beach is on us</h2>
      <p class="lead">Hop in one of our tuk-tuks, including our locally made electric one, and we’ll take you down to the sand.</p>
      <p class="muted">Ask reception for today’s times and we’ll have the tuk-tuk ready.</p>
      {cta}
    </div>
    <div class="shuttle__routes">{cards}</div>
    <p class="muted shuttle__note"><strong>Airport transfers</strong> aren’t part of the free shuttle, but we can arrange a private car to and from the airport at an extra charge. Send us your flight details for a quote.</p>
  </div>
</section>"""


def build_home():
    """Home page (/). Text for each section is written below; rooms come from ROOMS and the questions from FAQS."""
    room_cards = "".join(
        f"""<article class="card">
  <a href="/rooms/#{r['id']}">{img(f"rooms/{r.get('photos', r['id'])}-1", r['alts'][0], sizes="(max-width:600px) 84vw, 400px")}</a>
  <p class="card__num">0{i + 1} · {e(r['view'])}</p>
  <h3><a href="/rooms/#{r['id']}" style="color:inherit;text-decoration:none">{e(r['name'])}</a></h3>
  <p>{e(r['text'].split('. ')[0])}.</p>
</article>"""
        for i, r in enumerate(ROOMS)
    )
    body = f"""{hero("hero/aerial-sunset", "Aerial view of Agnus Unawatuna on the Rumassala hillside at sunset, overlooking Galle Bay",
                     "Sea-view boutique hotel in Unawatuna",
                     "Above the coast. Close to everything. Fourteen guest rooms on Rumassala, 2 km from Galle, with a rooftop infinity pool facing the sunset over Galle Bay.",
                     eyebrow="Boutique Hotel · Rumassala · Galle Bay",
                     extra=quickbook() + '<p class="note">Booking.com 9.4 / 10 · Tripadvisor Travellers’ Choice 2020–2026 · Free tuk-tuk beach shuttle</p>')}

<!-- Key facts -->
<section class="band" aria-label="At a glance">
  <div class="wrap facts">
    <p><strong>15 rooms</strong><span>14 guest rooms to book, in seven types, each with a verandah, balcony or private garden</span></p>
    <p><strong>Rooftop pool</strong><span>Infinity pool and Bonavista Lounge over Galle Bay</span></p>
    <p><strong>10-minute walk</strong><span>To Jungle Beach, or take our free tuk-tuk there and back</span></p>
    <p><strong>2 km from Galle</strong><span>Galle Fort is about 10 minutes by tuk-tuk</span></p>
  </div>
</section>

{awards_band()}

<!-- Welcome -->
<section class="band band--alt" aria-labelledby="intro-h">
  <div class="wrap split">
    <div class="stack">
      <p class="eyebrow">Welcome</p>
      <h2 id="intro-h">A quiet hillside with the whole bay in view</h2>
      <hr class="rule">
      <p class="lead">Agnus Unawatuna sits on Rumassala, between Unawatuna and Galle. From the rooms, the rooftop pool and Bonavista Lounge you look across Galle Bay and the Indian Ocean to the historic Dutch Fort.</p>
      <p class="muted">We are not a beachfront hotel, and that is the point: it is calm up here. Jungle Beach is a 10-minute walk, and our free tuk-tuk takes you there and back.</p>
      <p><a class="link-arrow" href="/our-story/">Our story</a></p>
    </div>
    {img("gallery/18", "Rooftop infinity pool deck with sun loungers and umbrellas above the sea", sizes="(max-width:900px) 100vw, 50vw")}
  </div>
  <!-- Video tour (YouTube): see VIDEOS -->
  <div class="wrap" style="margin-top:clamp(40px,6vw,72px)">{video("tour")}</div>
</section>

{shuttle_section()}
<!-- Rooms list (from ROOMS in build.py) -->
<section class="band" aria-labelledby="rooms-h">
  <div class="wrap">
  <div class="band__head">
    <div><p class="eyebrow">Rooms</p><h2 id="rooms-h">Five ways to wake up here</h2>
    <p class="muted">Every room has air conditioning, a rainfall shower and its own verandah, balcony or garden.</p></div>
    <div class="scroller__btns" data-scroller-btns></div>
  </div>
  <div class="scroller scroller--contained" data-scroller>
    <div class="scroller__track" tabindex="0" aria-label="Room types">{room_cards}</div>
    <div class="btns" style="padding-top:20px;justify-content:space-between;align-items:center">
      <a class="btn btn--ghost" href="/rooms/">Compare all rooms</a>
      <div class="scroller__btns"><button type="button" data-prev aria-label="Previous rooms">←</button><button type="button" data-next aria-label="Next rooms">→</button></div>
    </div>
  </div>
  </div>
</section>

<!-- A day at Agnus -->
<section class="band band--alt" aria-labelledby="day-h">
  <div class="wrap">
    <div class="band__head"><div><p class="eyebrow">A day at Agnus</p><h2 id="day-h">Breakfast to rooftop sunset</h2></div></div>
    <div class="grid">
      <article class="card">{img("dining/food-08", "Breakfast table on the restaurant balcony with the sea behind", sizes="(max-width:700px) 100vw, 33vw")}
        <p class="card__num">Morning</p><h3>Breakfast, made to order</h3><p>In the Main Restaurant on the second floor (entrance level), looking out to Galle Bay. Ask for a Sri Lankan breakfast the day before.</p>
        <a class="link-arrow" href="/restaurant/">Food &amp; drinks</a></article>
      <article class="card">{img("explore/jungle-beach", "Jungle Beach cove below Rumassala from above", sizes="(max-width:700px) 100vw, 33vw")}
        <p class="card__num">Midday</p><h3>Jungle Beach</h3><p>Ten minutes on foot, or take our free tuk-tuk there and back.</p>
        <a class="link-arrow" href="/beaches-near-agnus-unawatuna/">Beaches guide</a></article>
      <article class="card">{img("lounge/1", "Bonavista Lounge on the rooftop at dusk", sizes="(max-width:700px) 100vw, 33vw")}
        <p class="card__num">Sunset</p><h3>Bonavista Lounge</h3><p>Cocktails and sharing plates by the infinity pool as the Galle skyline lights up.</p>
        <a class="link-arrow" href="/lounge/">The lounge</a></article>
    </div>
  </div>
</section>

<!-- Our story teaser -->
<section class="hero" aria-label="Our story" style="min-height:520px">
  {img("gallery/04", "Rumassala headland and the Japanese Peace Pagoda above the bay")}
  <div class="hero__in" style="max-width:1100px;margin:0">
    <p class="eyebrow">Our story</p>
    <p style="font:600 clamp(26px,3.4vw,44px)/1.15 var(--text)">Colonial maps called this hill <i>Buona Vista</i>: the ‘pleasant view’.</p>
    <p class="lead">Designed, owned and run by Sri Lankan architect D. H. Wijewardene, whose family has lived on Rumassala for three generations. <a href="/our-story/">Read our story</a></p>
  </div>
</section>

<!-- Sustainability strip -->
<section class="band band--alt" aria-labelledby="eco-home-h">
  <div class="wrap">
    <div class="band__head">
      <div><p class="eyebrow">Sustainability</p><h2 id="eco-home-h">Lighter on the hillside</h2></div>
      <a class="link-arrow" href="/sustainability/">How we do it</a>
    </div>
    <div class="eco-strip">
      <div class="eco-mini"><div class="eco-mini__art">{SVG_SOLAR}</div><p><strong>40%</strong>of our power is solar</p></div>
      <div class="eco-mini"><div class="eco-mini__art">{SVG_BOTTLES}</div><p><strong>Glass &amp; ceramic</strong>water bottles in every room</p></div>
      <div class="eco-mini"><div class="eco-mini__art">{SVG_WATER}</div><p><strong>100%</strong>of wastewater reused in the garden</p></div>
    </div>
  </div>
</section>

<!-- Things to do -->
<section class="band" aria-labelledby="explore-h">
  <div class="wrap split">
    <div class="stack">
      <p class="eyebrow">On your doorstep</p>
      <h2 id="explore-h">Things to do in Unawatuna &amp; Galle</h2>
      <ul class="dash">
        <li>Jungle Beach · 10-minute walk, or our free tuk-tuk</li>
        <li>Unawatuna Beach · free one-way drop-off</li>
        <li>Galle Fort (UNESCO) · about 10 minutes by tuk-tuk</li>
        <li>Japanese Peace Pagoda · on Rumassala</li>
        <li>Whale watching · seasonal, early-morning trips</li>
        <li>Yala &amp; Udawalawe safaris · long day trip or overnight</li>
      </ul>
      <p><a class="link-arrow" href="/things-to-do/">Plan your days</a></p>
    </div>
    {img("explore/galle-fort", "Aerial view of Galle Fort, a UNESCO World Heritage Site", sizes="(max-width:900px) 100vw, 50vw")}
  </div>
</section>

<!-- FAQ: a few questions from FAQS in build.py -->
<section class="band band--alt" aria-labelledby="faq-h">
  <div class="wrap">
    <div class="band__head"><div><p class="eyebrow">Good to know</p><h2 id="faq-h">Questions, answered</h2></div><a class="link-arrow" href="/faq/">All FAQs</a></div>
    {faq_html(FAQS[1:4] + FAQS[5:6])}
  </div>
</section>
"""
    write("/", page("/", "Agnus Unawatuna | Boutique Sea-View Hotel in Unawatuna, Galle",
                    "A 15-room boutique hotel on Rumassala, Unawatuna, with a rooftop infinity pool, Galle Bay views and a free Jungle Beach shuttle. 2 km from Galle. Book direct.",
                    body, hero_img="hero/aerial-sunset", ld=[hotel_ld(), faq_ld(FAQS[1:4] + FAQS[5:6]), video_ld("tour")]))


def build_rooms():
    """Rooms page (/rooms/): booking widget, one block per room (from ROOMS), comparison table, policy and questions."""
    pills = "".join(f'<a class="pill" href="#{r["id"]}">{e(r["short"])}</a>' for r in ROOMS)
    rooms_html = ""
    for r in ROOMS:
        slides = "".join(
            img(f"rooms/{r.get('photos', r['id'])}-{k + 1}", r["alts"][k], sizes="(max-width:900px) 100vw, 60vw")
            for k in range(5)
        )
        extra = "Wireless charging; hair dryer, iron and crib on request" if r["wireless"] else "Hair dryer, iron and crib on request"
        sleeps = "Up to 3 guests (the third on an extra bed)" if r["guests"] == 3 else f"Up to {r['guests']} guests"
        lis = "".join(f"<li>{e(x)}</li>" for x in [r["space"], *([r["beds"]] if r["beds"] else []), sleeps, *AMENITIES, extra])
        rooms_html += f"""<!-- Room: {e(r['short'])} -->
<article class="room" id="{r['id']}" aria-labelledby="{r['id']}-h">
  <div class="room__media" data-gallery>
    <div class="gallery-track" tabindex="0" aria-label="{e(r['name'])} photos">{slides}</div>
    <div class="gallery-nav"><button type="button" data-prev aria-label="Previous photo">←</button><span data-count>1 / 5</span><button type="button" data-next aria-label="Next photo">→</button></div>
  </div>
  <div class="room__body">
    <p class="eyebrow">{e(r['view'])}</p>
    <h2 id="{r['id']}-h">{e(r['name'])}</h2>
    <p class="lead">{e(r['text'])}</p>
    <ul>{lis}</ul>
    <p class="room__best"><strong>Best for:</strong> {e(r['best'])}</p>
    <div class="btns"><a class="btn" href="#book">Check dates &amp; book</a><a class="btn btn--ghost" href="{WA}">Ask about this room</a></div>
  </div>
</article>"""
    rows = "".join(
        f'<tr><th scope="row"><a href="#{r["id"]}">{e(r["name"])}</a></th><td>{e(r["view"])}</td><td>{e(r["beds"] or "Ask us")}</td><td>{r["guests"]}</td><td>{e(r["outdoor"])}</td><td>{"Yes" if r["wireless"] else "No"}</td></tr>'
        for r in ROOMS
    )
    room_faqs = [FAQS[5], FAQS[6], FAQS[10], ("Is breakfast included?", "Breakfast is made to order. What each rate includes is shown in the booking engine when you choose your room.")]
    body = f"""{hero("rooms/panoramic-double-1", "Panoramic Deluxe Double Room at Agnus Unawatuna with floor-to-ceiling windows over Galle Bay",
                     "Ocean &amp; garden view rooms in Unawatuna",
                     "Fourteen guest rooms in seven types on the Rumassala hillside. Every one has air conditioning, a rainfall shower and its own verandah, balcony or garden.",
                     crumb="Rooms", extra=f'<nav class="pills" aria-label="Room types">{pills}</nav>')}
<section class="band band--alt" id="book" aria-labelledby="book-h">{widget_panel()}</section>
<!-- Rooms list: one block per room, from ROOMS in build.py -->
{rooms_html}
<!-- Compare rooms table -->
<section class="band" aria-labelledby="cmp-h">
  <div class="wrap">
    <h2 id="cmp-h" style="margin-bottom:24px">Compare rooms</h2>
    <div class="scroll-x"><table><thead><tr><th scope="col">Room</th><th scope="col">View</th><th scope="col">Beds</th><th scope="col">Guests</th><th scope="col">Outdoor space</th><th scope="col">Wireless charging</th></tr></thead><tbody>{rows}</tbody></table></div>
  </div>
</section>
<!-- Cancellation policy (POLICY in build.py) -->
<section class="band band--alt policy" aria-labelledby="pol-h">
  <div class="wrap split" style="align-items:flex-start">
    <div class="stack"><h2 id="pol-h">Cancellation policy</h2><p class="muted">Full terms are on the <a href="/terms-and-conditions/">Terms &amp; conditions</a> page.</p></div>
    {POLICY}
  </div>
</section>
<!-- Room questions -->
<section class="band" aria-labelledby="rfaq-h">
  <div class="wrap"><h2 id="rfaq-h" style="margin-bottom:24px">Room questions</h2>{faq_html(room_faqs)}</div>
</section>"""
    rooms_ld = {
        "@context": "https://schema.org", "@type": "ItemList", "name": "Rooms at Agnus Unawatuna",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "HotelRoom", "name": r["name"], "description": r["text"], "url": f"{SITE}/rooms/#{r['id']}",
                "image": f"{SITE}/images/rooms/{r.get('photos', r['id'])}-1-1600.webp",
                "occupancy": {"@type": "QuantitativeValue", "maxValue": r["guests"]},
                "containedInPlace": {"@id": SITE + "/#hotel"}}}
            for i, r in enumerate(ROOMS)
        ],
    }
    write("/rooms/", page("/rooms/", "Ocean & Garden View Rooms in Unawatuna | Agnus Unawatuna",
                          "Seven room types at Agnus Unawatuna, a 15-room boutique hotel on Rumassala with 14 guest rooms to book: Galle Bay, ocean and garden views, private balconies or a private garden. Book direct.",
                          body, hero_img="rooms/panoramic-double-1",
                          ld=[rooms_ld, faq_ld(room_faqs), crumbs_ld("/rooms/", "Rooms")]))


def build_restaurant():
    """Food & Drinks page (/restaurant/). The food photos and captions are in `foods` below."""
    foods = [("food-00", "Sri Lankan rice and curry served on a banana leaf"), ("food-01", "Sri Lankan rice and curry with poppadoms"),
             ("food-03", "Spaghetti with a view of the treetops"), ("food-04", "Seared tuna with lime"),
             ("food-10", "Full breakfast with eggs and sausages"), ("food-08", "Sri Lankan breakfast spread on the balcony")]
    grid = "".join(f'<figure class="card" style="margin:0">{img("dining/" + n, a, sizes="(max-width:700px) 100vw, 33vw")}<figcaption class="muted">{e(a)}</figcaption></figure>' for n, a in foods)
    body = f"""{hero("gallery/22", "Dining table on the restaurant balcony at sunset above the bay",
                     "Restaurant with Galle Bay views", "Sri Lankan flavours, fresh local seafood and international favourites on the second floor, at entrance level, with the bay below.", crumb="Food & Drinks")}
<!-- Main Restaurant -->
<section class="band" aria-labelledby="main-h">
  <div class="wrap split">
    <div class="stack">
      <p class="eyebrow">Main Restaurant</p>
      <h2 id="main-h">Dining with views across Galle Bay</h2>
      <hr class="rule">
      <p class="lead">An open, relaxed setting on the second floor, at entrance level, for breakfast and other meals, looking towards Galle Bay and the coastline. The menu brings together Sri Lankan flavours and familiar international choices.</p>
      <p class="muted">Breakfast is made to order, not a buffet. Please request a Sri Lankan breakfast in advance, as it takes extra preparation. Menus change with the season and local supply; tell us about allergies or dietary needs before you visit.</p>
      <ul class="dash"><li>Made-to-order breakfast</li><li>Sri Lankan and international choices</li><li>Sea and city views from the restaurant level</li><li>Dietary requests considered with advance notice</li><li>Produce from local growers</li></ul>
    </div>
    {img("gallery/24", "Main Restaurant with timber ceiling and sea view windows", sizes="(max-width:900px) 100vw, 50vw")}
  </div>
</section>
<!-- Menu buttons -->
<section class="band band--alt menus-band" aria-labelledby="menus-h">
  <div class="wrap">
    <p class="eyebrow">Menus</p>
    <h2 id="menus-h" style="margin-bottom:20px">Our menus</h2>
    {menu_links()}
    <p class="muted menu-note">Staying with us? Menus open on the hotel Wi-Fi. Planning a visit? Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we’ll send you the latest menu.</p>
  </div>
</section>
<!-- Food photos -->
<section class="band band--alt" aria-labelledby="food-h">
  <div class="wrap"><h2 id="food-h" style="margin-bottom:28px">From our kitchen</h2><div class="grid">{grid}</div></div>
</section>
<!-- Bonavista Lounge teaser -->
<section class="band" aria-labelledby="lounge-h">
  <div class="wrap split split--rev">
    <div class="stack">
      <p class="eyebrow">Rooftop</p>
      <h2 id="lounge-h">Bonavista Lounge</h2>
      <p class="lead">Rooftop drinks, light dining and sunset views beside the infinity pool.</p>
      <p class="muted">Cocktails, wine, beer, non-alcoholic drinks, snacks and sharing plates. For celebrations or private dining, contact us in advance.</p>
      <p><a class="link-arrow" href="/lounge/">Visit the lounge</a></p>
    </div>
    {img("lounge/2", "Bonavista Lounge seating at dusk overlooking the sea", sizes="(max-width:900px) 100vw, 50vw")}
  </div>
</section>
<!-- Plan your visit -->
<section class="band band--alt"><div class="wrap stack" style="max-width:760px">
  <h2>Plan your visit</h2>
  <ul class="dash"><li>Ask us for current restaurant and lounge opening times</li><li>Request a Sri Lankan breakfast in advance</li><li>Share allergies and dietary requirements before ordering</li></ul>
  <p>For menus, dining requests or celebrations: <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="tel:{PHONE_MOBILE[1]}">{PHONE_MOBILE[0]}</a>.</p>
</div></section>"""
    write("/restaurant/", page("/restaurant/", "Restaurant with Galle Bay Views | Agnus Unawatuna",
                               "Sri Lankan flavours, fresh local seafood and international favourites at Agnus Unawatuna, with made-to-order breakfast and dining overlooking Galle Bay.",
                               body, hero_img="gallery/22", ld=[crumbs_ld("/restaurant/", "Food & Drinks")]))


def build_lounge():
    """Bonavista Lounge page (/lounge/)."""
    body = f"""{hero("lounge/4", "Rooftop Bonavista Lounge with chairs facing the sea at sunset",
                     "Bonavista rooftop lounge &amp; sunset bar", "Cocktails, light dishes and the widest sunset view in Unawatuna, beside our rooftop infinity pool.", crumb="Bonavista Lounge")}
<!-- About the lounge -->
<section class="band" aria-labelledby="l-h">
  <div class="wrap split">
    <div class="stack">
      <p class="eyebrow">A rooftop above Galle Bay</p>
      <h2 id="l-h">Slow down as the light changes</h2>
      <hr class="rule">
      <p class="lead">Bonavista Lounge sits beside the rooftop infinity pool, with views across Galle Bay, the Indian Ocean and the distant Galle skyline.</p>
      <p class="muted">Order from the current selection of cocktails, wine, beer, non-alcoholic drinks, snacks and light dishes. Menus and service times change, so please check with the team during your stay.</p>
      <ul class="dash"><li>Panoramic views across Galle Bay and the Indian Ocean</li><li>Rooftop infinity pool</li><li>Drinks, snacks and light dining</li><li>Private dining and celebrations by request</li></ul>
    </div>
    {img("lounge/5", "Rooftop infinity pool and deck at sunset", sizes="(max-width:900px) 100vw, 50vw")}
  </div>
</section>
<!-- Photo strip -->
<section class="band band--alt"><div class="wrap grid">
  {img("lounge/2", "Lounge chairs and bar on the rooftop at dusk", sizes="(max-width:700px) 100vw, 33vw", cls="tile")}
  {img("lounge/7", "Rooftop seating under a purple evening sky", sizes="(max-width:700px) 100vw, 33vw", cls="tile")}
  {img("lounge/3", "Sun setting behind clouds over Galle Bay", sizes="(max-width:700px) 100vw, 33vw", cls="tile")}
</div></section>
<!-- Celebrations -->
<section class="band"><div class="wrap stack" style="max-width:760px">
  <h2>Celebrations on the rooftop</h2>
  <p class="lead">Birthdays, proposals, anniversaries and small gatherings. Arrangements depend on availability, weather and the occasion, so please contact us in advance.</p>
  <div class="btns"><a class="btn" href="/events/">Events &amp; celebrations</a><a class="btn btn--ghost" href="mailto:{EMAIL}">Email us</a><a class="btn btn--ghost" href="{SOCIAL['Instagram']}" rel="noopener" target="_blank">Rooftop events on Instagram</a></div>
</div></section>"""
    write("/lounge/", page("/lounge/", "Bonavista Rooftop Lounge & Sunset Bar | Agnus Unawatuna",
                           "Cocktails, tapas and panoramic sunset views over Galle Bay and Galle Fort at Bonavista Lounge, the rooftop bar beside the infinity pool at Agnus Unawatuna.",
                           body, hero_img="lounge/4", ld=[crumbs_ld("/lounge/", "Bonavista Lounge")]))


# Things to do page cards: (photo name in images/explore, title, photo description, how far, text, photo credit).
PLACES = [
    ("jungle-beach", "Jungle Beach", "Aerial view of Jungle Beach and the Rumassala headland", "About a 10-minute walk · free shuttle both ways",
     "The nearest beach to Agnus, set below the Rumassala hillside and quieter than the main bay. Our free tuk-tuk drops you off and picks you up. Sea conditions change, so always check before swimming or snorkelling.", "Photo: Suresh Atapattu"),
    ("unawatuna-beach", "Unawatuna Beach", "Unawatuna Beach with palm trees and a fishing boat", "Free one-way drop-off",
     "A curved bay with cafés, restaurants and places to relax. Our free tuk-tuk drops you off; reception can help with your return.", "Photo: Harsha Wijewardene"),
    ("galle-fort", "Galle Fort", "Aerial view of Galle Fort", "About 10 minutes by tuk-tuk",
     "A UNESCO World Heritage Site, first established by the Portuguese and later fortified by the Dutch. Walk the ramparts in the late afternoon, then explore the museums, galleries, cafés and independent shops.", "Photo: Suresh Atapattu"),
    ("peace-pagoda", "Japanese Peace Pagoda", "The Japanese Peace Pagoda on Rumassala above the bay", "On Rumassala",
     "A peaceful viewpoint over the coastline that pairs well with Jungle Beach. Please dress respectfully and ask us for current directions.", "Photo: Harsha Wijewardene"),
    ("whales", "Whale watching", "Two blue whales seen from above in deep blue water", "Seasonal, early-morning departures",
     "Trips run from the southern coast depending on season, sea and weather. Sightings are never guaranteed; we can help you choose a responsible operator.", "Photo: Suresh Atapattu"),
    ("elephants", "Yala & Udawalawe national parks", "A herd of elephants in Udawalawe National Park", "About 2.5–3.5 hours each way",
     "Yala is known for leopards and varied habitats; Udawalawe for elephants and open reservoir landscapes. Best as a long day trip or an overnight stay.", ""),
    ("stilt-fishermen", "Stilt fishermen & turtle conservation", "Stilt fishermen at sunset on the southern coast", "Koggala is about 20 minutes by car",
     "Traditional stilt fishing can be seen around Koggala. Ask before photographing people. Choose turtle centres that put animal welfare first; ask us for current advice.", "Photo: Harsha Wijewardene"),
]


def build_things():
    """Things to do page (/things-to-do/). The cards come from PLACES above."""
    cards = "".join(
        f"""<article class="card">{img("explore/" + k, alt, sizes="(max-width:700px) 100vw, 33vw")}
  <p class="card__num">{e(how)}</p><h3>{e(name)}</h3><p>{e(text)}</p>{f'<p class="note">{e(credit)}</p>' if credit else ''}</article>"""
        for k, name, alt, how, text, credit in PLACES
    )
    body = f"""{hero("explore/peace-pagoda", "Rumassala hill and the Peace Pagoda above Galle Bay",
                     "Things to do in Unawatuna &amp; Galle", "Beaches, a UNESCO fort, whales and wildlife, all within easy reach of Rumassala.", crumb="Things to do")}
<!-- Places to visit (from PLACES in build.py) -->
<section class="band"><div class="wrap"><div class="grid">{cards}</div>
<div class="sage" style="margin-top:40px;max-width:760px"><h3>Good to know</h3><p>Our team can help arrange tours, transfers and tickets. Opening times, prices and conditions change, so ask us for current information before you set out.</p></div>
</div></section>"""
    write("/things-to-do/", page("/things-to-do/", "Things to Do in Unawatuna & Galle | Agnus Unawatuna",
                                 "Plan Jungle Beach, Unawatuna Beach, Galle Fort, the Japanese Peace Pagoda, whale watching and southern Sri Lanka day trips from Agnus Unawatuna.",
                                 body, hero_img="explore/peace-pagoda", ld=[crumbs_ld("/things-to-do/", "Things to do")]))


def build_beaches():
    """Beaches guide (/beaches-near-agnus-unawatuna/). Its questions are in `faqs` below."""
    faqs = [("Can you walk to the beach from Agnus?", "Yes. Jungle Beach is about a 10-minute walk. Rumassala is hilly, so if you prefer not to walk, use our free tuk-tuk shuttle."),
            ("Is there a free beach shuttle?", "Yes. Our free tuk-tuk shuttle drops you off and picks you up at Jungle Beach, and gives you a one-way drop-off at Unawatuna Beach. Please confirm times with reception."),
            ("Is Agnus a beachfront hotel?", "No. Agnus sits above the coast on Rumassala, which gives panoramic views across Galle Bay from selected rooms, the rooftop pool and Bonavista Lounge.")]
    body = f"""{hero("gallery/07", "Golden sand and turquoise water at Jungle Beach",
                     "Beaches near Agnus Unawatuna", "Jungle Beach is a 10-minute walk, with a free tuk-tuk there and back. Unawatuna Beach includes a free drop-off.", crumb="Beaches guide")}
{shuttle_section(photos=False, alt=True, link=("/book-your-stay/", "Book your stay"))}
<!-- Jungle Beach -->
<section class="band"><div class="wrap split">
  <div class="stack"><p class="eyebrow">Nearest beach</p><h2>Jungle Beach</h2><hr class="rule">
    <p class="lead">About a 10-minute walk from the hotel. Our free tuk-tuk drops you off and picks you up.</p>
    <p class="muted">A quieter cove below the Rumassala hillside. Check sea conditions before swimming.</p></div>
  {img("explore/jungle-beach", "Jungle Beach from above", sizes="(max-width:900px) 100vw, 50vw")}
</div></section>
<!-- Unawatuna Beach -->
<section class="band band--alt"><div class="wrap split split--rev">
  <div class="stack"><p class="eyebrow">For a longer beach day</p><h2>Unawatuna Beach</h2><hr class="rule">
    <p class="lead">A popular bay with places to eat and drink. Our free tuk-tuk drops you off; for the ride back, take a tuk-tuk or PickMe.</p></div>
  {img("explore/unawatuna-beach", "Unawatuna Beach with palm trees", sizes="(max-width:900px) 100vw, 50vw")}
</div></section>
<!-- Beach questions -->
<section class="band"><div class="wrap"><h2 style="margin-bottom:24px">Beach questions</h2>{faq_html(faqs)}
<div class="btns" style="margin-top:32px"><a class="btn" href="/rooms/">See the rooms</a><a class="btn btn--ghost" href="/book-your-stay/">Check availability</a></div></div></section>"""
    write("/beaches-near-agnus-unawatuna/", page("/beaches-near-agnus-unawatuna/", "Beaches Near Agnus Unawatuna | Jungle Beach Guide",
                                                 "Jungle Beach is about a 10-minute walk from Agnus Unawatuna, with a free drop-off and pick-up shuttle; Unawatuna Beach includes a free drop-off.",
                                                 body, hero_img="gallery/07", ld=[faq_ld(faqs), crumbs_ld("/beaches-near-agnus-unawatuna/", "Beaches guide")]))


def build_gallery():
    """Gallery page (/gallery/). Photos are images/gallery/01 … 30; `alts` describes each one in order."""
    alts = ["Agnus Unawatuna lit up at dusk among the palms", "Aerial view of the hotel in the Rumassala forest", "Rumassala headland and lighthouse from above",
            "Green-draped façade of Agnus Unawatuna", "The Peace Pagoda on Rumassala above the bay", "Entrance façade with hanging plants",
            "Jungle Beach at dusk", "Jungle Beach sand and surf", "Balcony view over the trees to the sea", "Lobby lounge and bar",
            "Lobby lounge with orange feature wall", "Reception desk with timber details", "Bar and lounge with the garden beyond",
            "Lounge seating with sea view windows", "Lounge with sea views", "Infinity pool edge with palm trees",
            "Lounge chairs by the windows", "Infinity pool at sunset", "Pool deck with umbrellas and loungers", "Balcony dining at dusk",
            "Infinity pool with palm tree and blue sky", "Dining table set for dinner above the bay", "Night pool and Peace Pagoda",
            "Main Restaurant at dawn", "Infinity pool at sunrise", "Restaurant terrace at blue hour", "Sunset reflected in the pool",
            "Restaurant entrance", "Sunset over the infinity pool", "Restaurant with timber ceiling"]
    figs = "".join(f'<figure>{img(f"gallery/{k + 1:02d}", a, sizes="(max-width:700px) 100vw, 33vw")}</figure>' for k, a in enumerate(alts))
    body = f"""{hero("gallery/01", "Agnus Unawatuna lit up at dusk among the palms", "Gallery", "The hotel, the rooftop and the view across Galle Bay.", crumb="Gallery")}
<!-- Photo gallery -->
<section class="band"><div class="wrap"><div class="masonry">{figs}</div>
<p class="note" style="margin-top:20px">Photos courtesy of Harsha Wijewardene.</p>
<!-- Instagram and YouTube: more photos, videos and rooftop events -->
<div class="btns" style="margin-top:28px"><a class="btn" href="{SOCIAL['Instagram']}" rel="noopener" target="_blank">More photos on Instagram @agnus.una</a><a class="btn btn--ghost" href="{SOCIAL['YouTube']}" rel="noopener" target="_blank">Our videos on YouTube</a></div></div></section>
<!-- Latest Instagram posts, loaded by site.js from the Behold feed (INSTAGRAM_FEED). Hidden if the feed can't load. -->
<section class="band band--alt" data-insta="{INSTAGRAM_FEED}" hidden><div class="wrap">
  <div class="band__head"><div><p class="eyebrow" translate="no">@agnus.una</p><h2>Latest from Instagram</h2></div></div>
  <div class="insta"></div>
</div></section>"""
    write("/gallery/", page("/gallery/", "Photo Gallery | Agnus Unawatuna, Rumassala",
                            "Photos of Agnus Unawatuna: the rooftop infinity pool, Bonavista Lounge, rooms, restaurant and views across Galle Bay.",
                            body, hero_img="gallery/01", ld=[crumbs_ld("/gallery/", "Gallery")]))


def build_story():
    """Our story page (/our-story/)."""
    body = f"""{hero("gallery/04", "Rumassala headland rising above the bay", "Our story on Rumassala",
                     "A family home hill, an architect’s hotel and a view the colonial maps called <i>Buona Vista</i>.", crumb="Our story")}
<!-- The architect -->
<section class="band"><div class="wrap split">
  <div class="stack"><p class="eyebrow">Established 2018</p><h2>Designed by an architect who grew up here</h2><hr class="rule">
    <p class="lead">Agnus Unawatuna is designed, owned and run by Sri Lankan architect D. H. Wijewardene, whose family has lived on Rumassala for three generations.</p>
    <p class="muted">The hotel has 15 rooms, 14 of them guest rooms to book, each with a private verandah, balcony or garden, set high on Rumassala 2 km from Galle. Views run from the turquoise water below to the historic Dutch Fort of Galle across the bay.</p></div>
  {img("gallery/06", "Agnus Unawatuna façade with hanging plants and timber", sizes="(max-width:900px) 100vw, 50vw")}
</div></section>
<!-- The hill -->
<section class="band band--alt"><div class="wrap stack" style="max-width:820px">
  <p class="eyebrow">The hill</p><h2>Rumassala, the ‘pleasant view’</h2>
  <p class="lead">In colonial times Rumassala was known as <i>Buona Vista</i>, from the Spanish <i>buena vista</i>, ‘pleasant view’, for its outlook from the Indian Ocean to the green hills inland.</p>
  <p class="muted">The hill also appears in the Ramayana. In the legend, Hanuman was sent to the Himalayas for four medicinal herbs to heal Lakshman. Unable to tell them apart, he carried back a whole mountain, and a piece fell here to form Rumassala. The name Unawatuna is said to come from the Sinhala <i>Unna-watuna</i>, ‘fell down’.</p>
  <p class="muted">Sir Arthur C. Clarke wrote about the hill’s unusual magnetic properties, and its plants and wildlife still make it one of the most fascinating places near Galle.</p>
</div></section>
<!-- Built around the view -->
<section class="band"><div class="wrap split split--rev">
  <div class="stack"><h2>Built around the view</h2><p class="lead">Timber, glass and green-draped walls, with every room turned towards the sea or the garden.</p>
    <div class="btns"><a class="btn" href="/rooms/">See the rooms</a><a class="btn btn--ghost" href="/sustainability/">Sustainability</a></div></div>
  {img("gallery/02", "Aerial view of Agnus Unawatuna surrounded by Rumassala forest", sizes="(max-width:900px) 100vw, 50vw")}
</div></section>
{awards_band(alt=True)}"""
    write("/our-story/", page("/our-story/", "Our Story on Rumassala | Agnus Unawatuna",
                              "The family, architecture and Rumassala setting behind Agnus Unawatuna, an intimate boutique hotel overlooking the ocean and Galle Fort.",
                              body, hero_img="gallery/04", ld=[crumbs_ld("/our-story/", "Our story")]))


# Drawings for the sustainability figures (home page strip and /sustainability/).
# The 40% ring: 155.8 is 40% of the circle's length (389.6). Change both the text and this number together.
SVG_SOLAR = """<svg viewBox="0 0 160 160" role="img" aria-labelledby="sv-solar">
  <title id="sv-solar">Ring chart: 40% of the hotel’s power comes from solar</title>
  <circle cx="80" cy="80" r="62" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="14"/>
  <circle class="eco-ring" cx="80" cy="80" r="62" fill="none" stroke="#E9A23B" stroke-width="14" stroke-linecap="round"
          stroke-dasharray="155.8 389.6" transform="rotate(-90 80 80)"/>
  <g fill="none" stroke="#E9A23B" stroke-width="5" stroke-linecap="round">
    <circle cx="80" cy="80" r="18" fill="#E9A23B"/>
    <path d="M80 50v-9M80 119v-9M50 80h-9M119 80h-9M59 59l-6-6M107 107l-6-6M59 101l-6 6M107 53l-6 6"/>
  </g>
</svg>"""

SVG_BOTTLES = """<svg viewBox="0 0 160 160" role="img" aria-labelledby="sv-bottle">
  <title id="sv-bottle">A glass water bottle and a ceramic carafe with a cup</title>
  <ellipse cx="80" cy="140" rx="58" ry="6" fill="rgba(255,255,255,.08)"/>
  <g stroke="#9FD3E0" stroke-width="3.5" stroke-linejoin="round">
    <path d="M50 22h14v14c0 6 10 12 10 24v74a4 4 0 0 1-4 4H44a4 4 0 0 1-4-4V60c0-12 10-18 10-24z" fill="rgba(159,211,224,.12)"/>
    <path d="M42 84h30v42H42z" fill="rgba(159,211,224,.28)" stroke="none"/>
    <path d="M48 16h18v6H48z" fill="#9FD3E0"/>
  </g>
  <g stroke="#E3B48F" stroke-width="3.5" stroke-linejoin="round" fill="rgba(227,180,143,.18)">
    <path d="M96 52h26l-3 10c10 10 12 24 10 42-2 18-8 30-20 34-12-4-18-16-20-34-2-18 0-32 10-42z"/>
    <path d="M96 52l-6-4" fill="none" stroke-linecap="round"/>
    <path d="M100 82h18M98 96h22" fill="none" stroke-width="2.5" opacity=".7"/>
    <path d="M128 118h18l-2 18h-14z"/>
  </g>
</svg>"""

SVG_WATER = """<svg viewBox="0 0 160 160" role="img" aria-labelledby="sv-water">
  <title id="sv-water">Cycle: wastewater is processed and reused to water the garden</title>
  <g fill="none" stroke="rgba(255,255,255,.3)" stroke-width="3.5" stroke-linecap="round">
    <path d="M30 62A54 54 0 0 1 130 62"/><path d="M130 98A54 54 0 0 1 30 98"/>
  </g>
  <path d="M130 62l2-13M130 62l-13-2M30 98l-2 13M30 98l13 2" stroke="rgba(255,255,255,.55)" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M50 50c0 0-20 24-20 39a20 20 0 0 0 40 0c0-15-20-39-20-39z" fill="#5FB3D3"/>
  <path d="M41 90a10 10 0 0 0 8 10" stroke="#fff" stroke-width="3" stroke-linecap="round" fill="none" opacity=".75"/>
  <path d="M76 82h10" stroke="rgba(255,255,255,.55)" stroke-width="3" stroke-linecap="round"/><path d="M83 77l5 5-5 5" stroke="rgba(255,255,255,.55)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <g transform="translate(94 52)">
    <path d="M22 58V28" stroke="#8DBF6A" stroke-width="5" stroke-linecap="round"/>
    <path d="M22 32C22 12 37 2 50 2c0 20-13 33-28 30z" fill="#8DBF6A"/>
    <path d="M22 40C22 25 10 17 0 17c0 15 10 25 22 23z" fill="#6FA651"/>
    <path d="M4 58h36" stroke="#A9764F" stroke-width="5" stroke-linecap="round"/>
  </g>
</svg>"""


def build_sustainability():
    """Sustainability page (/sustainability/). The three big figures are in `pillars`, the smaller cards in `items`."""
    pillars = [
        (SVG_SOLAR, "40%", "of our power is solar", "Our own solar system supplies around 40% of the hotel’s power, with the national grid covering the rest."),
        (SVG_BOTTLES, "Glass &amp; ceramic", "not plastic bottles", "Every room has ceramic and glass bottles for drinking water, and we keep single-use plastic to a minimum across the hotel."),
        (SVG_WATER, "100%", "of wastewater reused", "All wastewater is processed and used to water our tropical garden, so the hillside stays green with less fresh water."),
    ]
    eco = "".join(f"""<article class="eco">
      <div class="eco__art">{svg}</div>
      <p class="eco__stat">{stat}</p><p class="eco__label">{label}</p>
      <p class="eco__text">{text}</p>
    </article>""" for svg, stat, label, text in pillars)
    items = [("Paperless where practical", "We use digital systems and communications wherever we can, and print only when operational, legal or guest needs require it."),
             ("Electric beach transport", "Our free beach shuttle includes a locally made electric tuk-tuk alongside a petrol tuk-tuk."),
             ("Local produce", "We buy produce from local growers, and every meal is cooked to order, which keeps food waste down.")]
    cards = "".join(f'<div class="sage"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in items)
    body = f"""{hero("gallery/02", "Agnus Unawatuna surrounded by forest on Rumassala", "Sustainability at Agnus",
                     "Sun on the roof, water for the garden and no plastic bottles in the rooms.", crumb="Sustainability")}
<!-- Three sustainability pillars -->
<section class="band" aria-labelledby="eco-h"><div class="wrap">
  <p class="eyebrow">What we do</p>
  <h2 id="eco-h" style="margin-bottom:28px">Three changes that make the biggest difference</h2>
  <div class="eco-grid">{eco}</div>
</div></section>
<!-- Everyday measures -->
<section class="band band--alt" aria-labelledby="more-h"><div class="wrap">
  <h2 id="more-h" style="margin-bottom:24px">And the everyday things</h2>
  <div class="grid">{cards}</div>
  <div class="stack" style="max-width:760px;margin-top:40px"><h2>An ongoing commitment</h2>
  <p class="lead">These measures do not make Agnus a zero-impact hotel. They are changes we have already made, and we keep looking for ways to reduce energy, water, plastic, paper and fuel use.</p>
  <p class="muted">Questions before booking? <a href="mailto:{EMAIL}">Email the Agnus team</a>.</p></div>
</div></section>"""
    write("/sustainability/", page("/sustainability/", "Sustainability at Agnus Unawatuna",
                                   "About 40% of Agnus Unawatuna’s power is solar, rooms use glass and ceramic water bottles instead of plastic, and all wastewater is reused in the garden.",
                                   body, hero_img="gallery/02", ld=[crumbs_ld("/sustainability/", "Sustainability")]))


def build_events():
    """Events page (/events/)."""
    body = f"""{hero("gallery/22", "Dinner table set on the terrace above Galle Bay", "Events &amp; private dining",
                     "Small weddings, celebrations and group stays on Rumassala.", crumb="Events")}
<!-- Event types -->
<section class="band"><div class="wrap grid">
  <article class="card">{img("lounge/7", "Rooftop lounge set for an evening event", sizes="(max-width:700px) 100vw, 33vw")}
    <p class="card__num">Up to 50 guests</p><h3>Weddings</h3><p>Celebrate with 30 to 50 guests at Bonavista Lounge on the rooftop. We cater for you and can help you plan the day.</p></article>
  <article class="card">{img("gallery/14", "Lounge with sea views for meetings and gatherings", sizes="(max-width:700px) 100vw, 33vw")}
    <p class="card__num">Up to 50 guests</p><h3>Private events &amp; meetings</h3><p>Workshops, meetings and private dinners. Book the whole hotel for your group and we take care of the rest.</p></article>
  <article class="card">{img("gallery/19", "Pool deck for group retreats", sizes="(max-width:700px) 100vw, 33vw")}
    <p class="card__num">Whole-hotel stays</p><h3>Group retreats</h3><p>Team getaways and retreats with all 14 guest rooms, the rooftop and the restaurant to yourselves.</p></article>
</div>
<div class="btns" style="margin-top:36px"><a class="btn" href="mailto:{EMAIL}?subject=Event%20enquiry">Enquire by email</a><a class="btn btn--ghost" href="{WA}">WhatsApp us</a></div>
</section>
<!-- Rooftop events: points guests to Instagram for what's on -->
<section class="band band--alt"><div class="wrap stack" style="max-width:820px">
  <p class="eyebrow">On the rooftop</p><h2>Rooftop events at Bonavista Lounge</h2>
  <p class="lead">We host events on our rooftop, at Bonavista Lounge beside the infinity pool. Follow us on Instagram for upcoming events and more details.</p>
  {video("rooftop")}
  <div class="btns"><a class="btn" href="{SOCIAL['Instagram']}" rel="noopener" target="_blank">Follow @agnus.una on Instagram</a><a class="btn btn--ghost" href="{SOCIAL['YouTube']}" rel="noopener" target="_blank">Our videos on YouTube</a></div>
</div></section>"""
    write("/events/", page("/events/", "Events, Weddings & Private Dining | Agnus Unawatuna",
                           "Small weddings, celebrations, meetings and group retreats for up to 50 guests at Agnus Unawatuna and its rooftop Bonavista Lounge.",
                           body, hero_img="gallery/22", ld=[crumbs_ld("/events/", "Events"), video_ld("rooftop")]))


def build_faq():
    """FAQ page (/faq/): every question in FAQS."""
    body = f"""{hero("gallery/18", "Rooftop infinity pool at Agnus Unawatuna at sunset", "Frequently asked questions",
                     "Clear answers to the questions guests ask most. Anything else, just ask.", crumb="FAQ")}
<!-- All questions (from FAQS in build.py) -->
<section class="band"><div class="wrap">{faq_html(FAQS)}
<p class="lead" style="margin-top:36px">Still have a question? Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_MOBILE[1]}">{PHONE_MOBILE[0]}</a>.</p></div></section>"""
    write("/faq/", page("/faq/", "FAQ | Rooms, Pool, Beaches & Location | Agnus Unawatuna",
                        "Answers about Agnus Unawatuna’s rooms, ocean and garden views, rooftop infinity pool, Jungle Beach shuttle, Galle Fort, dining and booking direct.",
                        body, hero_img="gallery/18", ld=[faq_ld(FAQS), crumbs_ld("/faq/", "FAQ")]))


def build_contact():
    """Contact page (/contact/): address, phones and email come from the contact details at the top of this file."""
    body = f"""{hero("gallery/01", "Agnus Unawatuna lit up at dusk", "Contact &amp; directions",
                     "On Bonavista Road, Rumassala, close to Jungle Beach and 2 km from Galle.", crumb="Contact")}
<!-- Address, phone numbers and map -->
<section class="band"><div class="wrap split" style="align-items:flex-start">
  <div class="stack">
    <p class="eyebrow">Reservations &amp; agent desk</p>
    <address style="font-style:normal;font-size:19px;line-height:1.8">Agnus Unawatuna<br>{"<br>".join(ADDRESS_LINES)}</address>
    <p style="font-size:18px;line-height:2"><a href="mailto:{EMAIL}">{EMAIL}</a><br>
      Hotel <a href="tel:{PHONE_HOTEL[1]}">{PHONE_HOTEL[0]}</a><br>
      Mobile &amp; WhatsApp <a href="tel:{PHONE_MOBILE[1]}">{PHONE_MOBILE[0]}</a></p>
    <div class="btns"><a class="btn" href="{WA}">WhatsApp us</a><a class="btn btn--ghost" href="https://www.google.com/maps/search/?api=1&amp;query=Agnus+Unawatuna+Rumassala">Get directions</a></div>
    <div class="sage" style="margin-top:12px"><h3>Arriving</h3><p>Rumassala is hilly and some lanes are narrow. Tell us your arrival time and we can help with directions or arrange airport and station transfers (charged separately).</p></div>
  </div>
  <iframe class="map" title="Map showing Agnus Unawatuna on Rumassala" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
    src="https://www.google.com/maps?q=Agnus+Unawatuna,+Bonavista+Road,+Rumassala,+Unawatuna&amp;output=embed"></iframe>
</div></section>"""
    write("/contact/", page("/contact/", "Contact & Directions | Agnus Unawatuna, Rumassala",
                            "Contact Agnus Unawatuna for reservations, directions, transfers and local help. Bonavista Road, Rumassala, Unawatuna 80600, near Jungle Beach and Galle Fort.",
                            body, hero_img="gallery/01", ld=[hotel_ld(), crumbs_ld("/contact/", "Contact")]))


def build_book():
    """Book your stay page (/book-your-stay/): booking widget, policy, awards and why book direct."""
    body = f"""{hero("gallery/21", "Infinity pool and palm tree under a blue sky", "Book direct",
                     "Live availability and rates, with the Agnus team on hand for anything you need.", crumb="Book your stay")}
<section class="band" id="book" aria-labelledby="book-h">{widget_panel("Check availability")}</section>
<!-- Cancellation policy (POLICY in build.py) -->
<section class="band band--alt policy" aria-labelledby="pol-h"><div class="wrap split" style="align-items:flex-start">
  <div class="stack"><h2 id="pol-h">Cancellation policy</h2><p class="muted">Full terms on the <a href="/terms-and-conditions/">Terms &amp; conditions</a> page.</p></div>{POLICY}
</div></section>
{awards_band()}
<!-- Why book direct -->
<section class="band band--alt"><div class="wrap stack" style="max-width:760px"><h2>Why book direct?</h2>
<ul class="dash"><li>Talk to the Agnus team about room choice, transfers and requests</li><li>Secure booking engine with live rates</li><li>Rates include all taxes and service charge</li><li>Pay by card or bank transfer</li></ul>
<p class="muted">You can also find us on the major travel websites.</p></div></section>"""
    write("/book-your-stay/", page("/book-your-stay/", "Book Direct | Agnus Unawatuna, Unawatuna",
                                   "Check live availability and book Agnus Unawatuna direct, with personal help from our team and secure booking for your boutique stay above Galle Bay.",
                                   body, hero_img="gallery/21", ld=[crumbs_ld("/book-your-stay/", "Book your stay")]))


def build_terms():
    """Terms & conditions page. The text is in content/terms.json as a list of [kind, text] pairs:
    "h" is a heading, "p" a paragraph and "li" a bullet point."""
    items = json.loads((ROOT / "content" / "terms.json").read_text())
    parts, in_list = [], False
    for kind, text in items:
        if kind == "li" and not in_list:
            parts.append("<ul>"); in_list = True
        if kind != "li" and in_list:
            parts.append("</ul>"); in_list = False
        tag = {"h": "h2", "p": "p", "li": "li"}[kind]
        parts.append(f"<{tag}>{e(text)}</{tag}>")
    if in_list:
        parts.append("</ul>")
    body = f"""<!-- Terms text (from content/terms.json) -->
<section class="band"><div class="prose"><p class="crumbs"><a href="/">Home</a> / Terms &amp; conditions</p><h1 style="font-size:clamp(34px,4vw,52px)">Terms and conditions</h1>{''.join(parts)}</div></section>"""
    write("/terms-and-conditions/", page("/terms-and-conditions/", "Terms and Conditions | Agnus Unawatuna",
                                         "Booking conditions, payments, cancellations, child policy and terms of use for Agnus Unawatuna, operated by Agnus Hotels (Private) Limited.",
                                         body, ld=[crumbs_ld("/terms-and-conditions/", "Terms and conditions")]))

# Menus served by the Agnus ERP. The ERP only opens them on the hotel network (the digital menus also
# from approved countries); everyone else sees the ERP's "Access restricted" page.
MENU_DIGITAL = "https://erp.agnusuna.work/pos/digital-menus/"
MENU_IN_ROOM = "https://erp.agnusuna.work/guests/in-room-menu/"


def menu_links():
    """The two ERP menu buttons, shared by the Food & Drinks and guest Wi-Fi pages."""
    return f"""<div class="menu-links">
      <a class="menu-link" href="{MENU_DIGITAL}"><span class="menu-link__ic" aria-hidden="true">🍽️</span><span><strong>Restaurant &amp; bar menu</strong><small>Food, drinks and today’s specials</small></span><span class="menu-link__go" aria-hidden="true">→</span></a>
      <a class="menu-link" href="{MENU_IN_ROOM}"><span class="menu-link__ic" aria-hidden="true">🛎️</span><span><strong>In-room dining</strong><small>Order to your room</small></span><span class="menu-link__go" aria-hidden="true">→</span></a>
    </div>"""

APPS = [
    # (name, what it does, iOS App Store, Google Play, icon). Icons are the official App Store app icons.
    ("PickMe", "Tuk-tuks, cars and food delivery. Sri Lanka’s own ride app.", "https://apps.apple.com/lk/app/id1000163961",
     "https://play.google.com/store/apps/details?id=com.pickme.passenger", "/images/apps/pickme.webp"),
    ("Uber", "Rides and Uber Eats, using your usual Uber account.", "https://apps.apple.com/lk/app/uber/id368677368",
     "https://play.google.com/store/apps/details?id=com.ubercab", "/images/apps/uber.webp"),
]


def build_wifi():
    """Guest Wi-Fi landing page. Set it as the redirect URL in the Wi-Fi hotspot settings.
    Not linked from the menu, not in the sitemap and marked noindex."""
    apps = "".join(
        f"""<article class="app-card">
  <img class="app-card__icon" src="{icon}" alt="{name} app icon" width="64" height="64" loading="lazy">
  <div class="app-card__body"><h3>{name}</h3><p>{tag}</p>
    <div class="store-btns">
      <a class="store-btn" data-store="ios" href="{ios}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.4 2-3.6 2.1-3.7-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9-.8 0-1.9-.9-3.2-.8-1.6 0-3.1 1-4 2.4-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8 1.5 0 1.9.8 3.2.8 1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8-.1 0-2.5-1-2.5-3.9zM14 5.5c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1.1.1 2.1-.6 2.8-1.4z"/></svg><span><small>Download on the</small>App Store</span></a>
      <a class="store-btn" data-store="android" href="{android}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#00D7FE" d="M3.6 2.3 13.4 12l-9.8 9.7c-.4-.2-.6-.6-.6-1.1V3.4c0-.5.2-.9.6-1.1z"/><path fill="#FFCE00" d="m16.8 15.4-3.4-3.4 3.4-3.4 3.8 2.2c1.1.6 1.1 1.7 0 2.3z"/><path fill="#FF3A44" d="M16.8 15.4 13.4 12l-9.8 9.7c.4.2.9.2 1.4-.1z"/><path fill="#00F076" d="M16.8 8.6 5 1.9c-.5-.3-1-.3-1.4-.1l9.8 10.2z"/></svg><span><small>Get it on</small>Google Play</span></a>
    </div></div>
</article>""" for name, tag, ios, android, icon in APPS)
    body = f"""<!-- Hero -->
<section class="hero hero--page wifi-hero">
  {img("gallery/18", "Rooftop infinity pool at Agnus Unawatuna", eager=True)}
  <div class="hero__in"><p class="eyebrow">Guest Wi-Fi</p><h1>Welcome to Agnus Unawatuna</h1>
  <p class="lead">You’re connected. Menus, today’s weather and getting around, all in one place.</p></div>
</section>

<!-- Menu buttons -->
<section class="band band--tight menus-band" aria-labelledby="menus-h">
  <div class="wrap">
    <h2 id="menus-h" class="sr-only">Menus</h2>
    {menu_links()}
    <p class="muted menu-note">Menus open on the hotel Wi-Fi. Using mobile data? Connect to the Agnus Wi-Fi first, or ask reception.</p>
  </div>
</section>

<!-- Weather, ride apps and contact -->
<section class="band wifi" aria-labelledby="wx-h">
  <div class="wrap wifi__grid">
    <article class="panel weather" data-weather aria-live="polite">
      <p class="eyebrow">Unawatuna weather</p>
      <h2 id="wx-h" class="sr-only">Unawatuna weather</h2>
      <div class="weather__now">
        <span class="weather__icon" data-wx-icon>⛅</span>
        <div><p class="weather__temp"><span data-wx-temp>–</span>°C</p><p data-wx-desc class="muted">Loading the latest forecast…</p></div>
      </div>
      <dl class="weather__facts">
        <div><dt>Feels like</dt><dd data-wx-feels>–</dd></div>
        <div><dt>Humidity</dt><dd data-wx-hum>–</dd></div>
        <div><dt>Wind</dt><dd data-wx-wind>–</dd></div>
        <div><dt>Rain today</dt><dd data-wx-rain>–</dd></div>
        <div><dt>UV index</dt><dd data-wx-uv>–</dd></div>
        <div><dt>Sunset</dt><dd data-wx-sunset>–</dd></div>
        <div data-sea hidden><dt>Sea</dt><dd data-wx-sea>–</dd></div>
        <div data-sea hidden><dt>Waves</dt><dd data-wx-waves>–</dd></div>
      </dl>
      <ol class="weather__days" data-wx-days></ol>
      <p class="note">Forecast by Open-Meteo. Sea conditions change quickly; always check before swimming.</p>
    </article>

    <div class="stack">
      <article class="panel">
        <p class="eyebrow">Getting around</p>
        <h2>Ride apps that work here</h2>
        <div class="apps">{apps}</div>
        <p class="muted">Prefer a local tuk-tuk? Ask reception and we’ll call one for you.</p>
      </article>
      <article class="panel">
        <p class="eyebrow">Talk to us</p>
        <h2>The Agnus team</h2>
        <div class="btns"><a class="btn" href="{WA}">WhatsApp us</a><a class="btn btn--ghost" href="tel:{PHONE_HOTEL[1]}">Call reception</a></div>
        <p class="muted">Hotel {PHONE_HOTEL[0]} · Mobile {PHONE_MOBILE[0]} · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </article>
    </div>
  </div>
</section>

{shuttle_section(photos=False, alt=True, guest=True)}
<!-- During your stay -->
<section class="band" aria-labelledby="stay-h">
  <div class="wrap">
    <h2 id="stay-h" style="margin-bottom:24px">During your stay</h2>
    <div class="grid">
      <div class="sage"><h3>Breakfast</h3><p>Made to order in the Main Restaurant on the second floor (entrance level). For a Sri Lankan breakfast, please let us know the day before.</p></div>
      <div class="sage"><h3>Bonavista Lounge</h3><p>Rooftop drinks and light dishes beside the infinity pool. Best at sunset.</p></div>
      <div class="sage"><h3>Tours &amp; transfers</h3><p>Whale watching, Galle Fort and safaris, plus private airport transfers (charged separately). We’re happy to arrange them.</p></div>
    </div>
    <div class="btns" style="margin-top:28px"><a class="btn btn--ghost" href="/restaurant/">Food &amp; drinks</a><a class="btn btn--ghost" href="/things-to-do/">Things to do</a><a class="btn btn--ghost" href="/beaches-near-agnus-unawatuna/">Beaches guide</a></div>
  </div>
</section>

<!-- Emergency numbers and reviews -->
<section class="band" aria-labelledby="sos-h">
  <div class="wrap wifi__grid">
    <article class="panel">
      <p class="eyebrow">In an emergency</p>
      <h2 id="sos-h">Sri Lanka emergency numbers</h2>
      <ul class="sos">
        <li><a href="tel:119"><strong>119</strong> Police</a></li>
        <li><a href="tel:1990"><strong>1990</strong> Ambulance (Suwa Seriya, free)</a></li>
        <li><a href="tel:110"><strong>110</strong> Fire &amp; rescue</a></li>
      </ul>
      <p class="muted">Then let reception know on {PHONE_HOTEL[0]} so we can help.</p>
    </article>
    <article class="panel">
      <p class="eyebrow">Enjoying your stay?</p>
      <h2>Tell other travellers</h2>
      <p class="muted">Reviews from guests are how we’ve won Travellers’ Choice every year since 2020. A few words mean a lot to our team.</p>
      <div class="btns"><a class="btn" href="{SOCIAL['Tripadvisor']}" rel="noopener" target="_blank">Review us on Tripadvisor</a><a class="btn btn--ghost" href="/book-your-stay/">Book your next stay</a></div>
    </article>
  </div>
</section>"""
    html_ = page("/internet/", "Wi-Fi connected | Agnus Unawatuna", "Welcome to Agnus Unawatuna: today’s weather, getting around and hotel information.", body)
    write("/internet/", html_.replace('<meta name="theme-color"', '<meta name="robots" content="noindex, nofollow">\n<meta name="theme-color"'))


def build_404():
    """Page shown for addresses that do not exist (public/404.html). Hidden from Google."""
    body = f"""{hero("lounge/3", "Sunset over Galle Bay", "This page has drifted out to sea",
                     "The address may have changed when we moved to our new website.", crumb="Not found",
                     extra='<div class="btns"><a class="btn" href="/">Home</a><a class="btn btn--ghost" href="/rooms/">Rooms</a></div>')}"""
    html_ = page("/404.html", "Page not found | Agnus Unawatuna", "This page could not be found.", body, hero_img="lounge/3")
    html_ = html_.replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"')
    PAGES["/404.html"] = html_
    (OUT / "404.html").write_text(html_, encoding="utf-8")


# The public pages: listed in the sitemap, and each also published as Markdown (see "Markdown copies" below).
PUBLIC_PAGES = ["/", "/rooms/", "/book-your-stay/", "/restaurant/", "/lounge/", "/things-to-do/", "/beaches-near-agnus-unawatuna/",
                "/gallery/", "/our-story/", "/sustainability/", "/events/", "/faq/", "/contact/", "/terms-and-conditions/"]


def build_meta():
    """sitemap.xml and robots.txt for Google, plus Cloudflare's _redirects (old Squarespace addresses)
    and _headers (caching and security rules)."""
    paths = PUBLIC_PAGES
    # English pages first, then the same pages in each other language (/fr/rooms/ …).
    urls = "".join(f"<url><loc>{SITE}{lang_url(p, lang)}</loc><lastmod>{TODAY}</lastmod></url>"
                   for lang in ["en", *LANGS] for p in paths)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\n# A plain-text guide to this site for AI assistants: {SITE}/llms.txt\nSitemap: {SITE}/sitemap.xml\n")
    # Old Squarespace addresses -> new pages (Cloudflare Pages and Netlify read this file).
    (OUT / "_redirects").write_text("""/home  /  301
/wifi  /internet/  301
/wi-fi  /internet/  301
/guest  /internet/  301
/gallery-index-maple  /gallery/  301
/our-history  /our-story/  301
/book  /book-your-stay/  301
/rooms-1  /rooms/  301
/search  /  301
""")
    (OUT / "_headers").write_text("""/images/*
  Cache-Control: public, max-age=31536000, immutable
/assets/*
  Cache-Control: public, max-age=604800
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/*.md
  Content-Type: text/markdown; charset=utf-8
/llms.txt
  Content-Type: text/plain; charset=utf-8
/llms-full.txt
  Content-Type: text/plain; charset=utf-8
""")


# ---------------------------------------------------------------- other languages
# Every page is also published in French, German, Spanish, Russian and Simplified Chinese, under /fr/, /de/, /es/,
# /ru/ and /zh/. Those pages are not written by hand: after the English pages are built, each one is
# copied and its English text swapped for the translation in content/i18n/<language>.json.
# Those files map each English text to its translation. Text that has no translation yet stays in
# English, and the build says how many are missing.
# After changing English text, run  python3 build.py --update-translations  to add the new texts
# (empty, to be translated) to every language file and drop the ones no longer used.
LANGS = {  # folder: (language code for browsers and Google, name in its own language, Cloudbeds language)
    "fr": ("fr", "Français", "fr"),
    "de": ("de", "Deutsch", "de"),
    "es": ("es", "Español", "es"),
    "ru": ("ru", "Русский", "ru"),
    "zh": ("zh-Hans", "简体中文", "zh"),
}
I18N_DIR = ROOT / "content" / "i18n"
PAGES = {}  # English page address -> HTML, filled in by write() and build_404()
TERMS_NOTICE = "This is a translation. If it differs from the English version, the English version prevails."
# Words the live weather panel on the Wi-Fi page shows (from site.js); translated through the same files.
WX_WORDS = ["Clear sky", "Mainly clear", "Partly cloudy", "Overcast", "Fog", "Light drizzle", "Drizzle", "Heavy drizzle",
            "Light rain", "Rain", "Heavy rain", "Light showers", "Showers", "Heavy showers", "Thunderstorms",
            "Mixed weather", "today", "rain", "The forecast isn’t available right now. Please ask reception."]


def lang_url(path, lang):
    """Address of a page in a language: ("/rooms/", "fr") -> "/fr/rooms/". English has no prefix."""
    return path if lang == "en" else f"/{lang}{path}"


def hreflang_links(path):
    """<link rel="alternate" hreflang> tags telling Google about the same page in the other languages."""
    if path == "/404.html":
        return ""
    alts = [("en", "en")] + [(code, k) for k, (code, _, _) in LANGS.items()] + [("x-default", "en")]
    return "\n".join(f'<link rel="alternate" hreflang="{code}" href="{SITE}{lang_url(path, k)}">' for code, k in alts)


def lang_switch(path, current="en"):
    """Language menu in the header. Each choice opens the same page in that language."""
    target = "/" if path == "/404.html" else path
    items = [("en", "en", "English")] + [(k, code, name) for k, (code, name, _) in LANGS.items()]
    lis = "".join(
        f'<li><a href="{lang_url(target, k)}" hreflang="{code}" lang="{code}"{" aria-current=true" if k == current else ""}>{name}</a></li>'
        for k, code, name in items)
    label = {"zh": "中文"}.get(current, current.upper())
    word = {"fr": "Langue", "de": "Sprache", "es": "Idioma", "ru": "Язык", "zh": "语言"}.get(current, "Language")
    return (f'<details class="lang" translate="no"><summary aria-label="{word}: {dict((k, n) for k, _, n in items)[current]}">'
            f'{label}</summary><ul>{lis}</ul></details>')


# The translation step reads the finished English HTML. A "text" is the content of the smallest block that
# holds words (a heading, paragraph, list item, question, button …), kept with any links or bold text inside
# it, plus photo descriptions and other labels (alt, aria-label, title) and the Google title and description.
_TOK = re.compile(r'<!--.*?-->|<script\b[^>]*>.*?</script>|<[^>]+>|[^<]+', re.S)
_VOID = {"img", "input", "br", "meta", "link", "hr", "source", "wbr"}
_UNITS = {"title", "h1", "h2", "h3", "h4", "p", "li", "dt", "dd", "summary", "figcaption", "th", "td", "button"}


class _Node:
    def __init__(self, tag, open_=""):
        self.tag, self.open, self.kids, self.close = tag, open_, [], ""


def _tree(src):
    root, stack = _Node(None), []
    stack.append(root)
    for m in _TOK.finditer(src):
        t = m.group(0)
        if t.startswith("</"):
            name = t[2:-1].strip().lower()
            for i in range(len(stack) - 1, 0, -1):
                if stack[i].tag == name:
                    stack[i].close = t
                    del stack[i:]
                    break
            else:
                stack[-1].kids.append(t)
        elif t.startswith("<") and not t.startswith(("<!", "<script")):
            name = re.match(r"<([a-zA-Z][\w-]*)", t).group(1).lower()
            n = _Node(name, t)
            stack[-1].kids.append(n)
            if name not in _VOID and not t.endswith("/>"):
                stack.append(n)
        else:
            stack[-1].kids.append(t)
    return root


def _ser(n):
    return n if isinstance(n, str) else n.open + "".join(map(_ser, n.kids)) + n.close


def _has_unit(n):
    return any(not isinstance(k, str) and (k.tag in _UNITS or _has_unit(k)) for k in n.kids)


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


def _translatable(key):
    plain = re.sub(r"<[^>]+>", "", key)
    return bool(re.search(r"[^\W\d_]", plain)) and not re.fullmatch(r"\s*([\w.+-]+@[\w.-]+|https?://\S+)\s*", plain)


def _keep_ws(s, tr):
    lead, core, trail = re.match(r"(\s*)(.*?)(\s*)$", s, re.S).groups()
    return lead + tr(core) + trail


def _attrs(tag, tr):
    attr = lambda v: tr(v).replace('"', "&quot;")
    if tag.startswith("<meta"):
        if re.search(r'name="description"|property="og:(title|description)"', tag):
            return re.sub(r'content="([^"]*)"', lambda m: f'content="{attr(m.group(1))}"', tag)
        return tag
    return re.sub(r'(\s)(alt|aria-label|title|data-label|placeholder)="([^"]*)"',
                  lambda m: f'{m.group(1)}{m.group(2)}="{attr(m.group(3))}"', tag)


def _ld(tok, tr, url):
    data = json.loads(re.match(r"<script[^>]*>(.*)</script>$", tok, re.S).group(1))
    def go(x, key=None):
        if isinstance(x, dict):
            return {k: go(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [go(v, key) for v in x]
        if isinstance(x, str) and key in ("name", "description", "text", "award"):
            return html.unescape(re.sub(r"<[^>]+>", "", tr(e(x))))
        if isinstance(x, str) and key in ("url", "item"):
            return url(x)
        return x
    return jsonld(go(data))


def _walk(n, tr, url):
    out = []
    for k in n.kids:
        if isinstance(k, str):
            if k.startswith("<script") and "application/ld+json" in k:
                out.append(_ld(k, tr, url))
            elif k.startswith("<") or not k.strip():
                out.append(k)
            else:
                out.append(_keep_ws(k, tr))
            continue
        open_ = _attrs(k.open, tr)
        if 'translate="no"' in k.open or k.tag == "address":
            out.append(open_ + "".join(map(_ser, k.kids)) + k.close)
        elif k.tag in _UNITS and not _has_unit(k) and "".join(map(_ser, k.kids)).strip():
            inner = _keep_ws("".join(map(_ser, k.kids)), tr)
            inner = re.sub(r"<[a-zA-Z][^>]*>", lambda m: _attrs(m.group(0), tr), inner)
            out.append(open_ + inner + k.close)
        else:
            out.append(open_ + _walk(k, tr, url) + k.close)
    return "".join(out)


def i18n_catalog():
    """Every English text on the site that needs a translation, in page order."""
    keys = {}
    def record(s):
        k = _norm(s)
        if _translatable(k):
            keys.setdefault(k, None)
        return s
    for src in PAGES.values():
        _walk(_tree(src), record, lambda u: u)
    for k in WX_WORDS + [TERMS_NOTICE]:
        keys.setdefault(k, None)
    return list(keys)


def load_translations(lang):
    f = I18N_DIR / f"{lang}.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return {_norm(k): v for k, v in data.items() if not k.startswith("@")}


def localize(src, lang, path, T, missing):
    """Turn one finished English page into the same page in another language."""
    code, _, cloudbeds = LANGS[lang]
    def tr(s):
        k = _norm(s)
        if not _translatable(k):
            return s
        if not T.get(k):
            missing.add(k)
            return s
        return T[k]
    def page_url(u):  # point links at the same language
        for prefix in ("", SITE):
            if u.startswith(prefix + "/") and u[len(prefix):].split("#")[0] in PAGES:
                return prefix + lang_url(u[len(prefix):], lang)
        return u
    out = _walk(_tree(src), tr, page_url)
    out = re.sub(r"<[a-zA-Z][^>]*>", lambda m: m.group(0) if "hreflang=" in m.group(0) else
                 re.sub(r'(href|action)="([^"]*)"', lambda a: f'{a.group(1)}="{page_url(a.group(2))}"', m.group(0)), out)
    out = out.replace('<html lang="en-GB">', f'<html lang="{code}">', 1)
    out = out.replace(f'type="text/markdown" href="{path}', f'type="text/markdown" href="/{lang}{path}', 1)
    out = re.sub(r'(property="og:url" content=")([^"]*)"', lambda m: f'{m.group(1)}{page_url(m.group(2))}"', out, count=1)
    out = out.replace(BOOK, BOOK.replace("/en/", f"/{cloudbeds}/")).replace(WIDGET, f"{WIDGET}&amp;lang={cloudbeds}")
    out = re.sub(r'<details class="lang".*?</details>', lambda m: lang_switch(path, lang), out, count=1, flags=re.S)
    if path == "/terms-and-conditions/":
        out = out.replace("</h1>", f'</h1><p class="lead">{tr(TERMS_NOTICE)}</p>', 1)
    if path == "/internet/":
        words = {w: T[w] for w in WX_WORDS if T.get(w)}
        out = out.replace("data-weather ", f'data-weather data-wx-words="{e(json.dumps(words, ensure_ascii=False))}" ', 1)
    return out


def build_languages():
    """Write the French, German, Russian and Chinese copies of every page."""
    for lang in LANGS:
        T, missing = load_translations(lang), set()
        for path, src in PAGES.items():
            target = OUT / lang / "404.html" if path == "/404.html" else OUT / lang / path.strip("/") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            out = localize(src, lang, path, T, missing)
            target.write_text(out, encoding="utf-8")
            if path in PUBLIC_PAGES:
                (target.parent / "index.md").write_text(to_markdown(out, lang_url(path, lang)), encoding="utf-8")
        if missing:
            print(f"{lang}: {len(missing)} texts not translated yet (shown in English). "
                  f"Run python3 build.py --update-translations, then fill in the empty ones in content/i18n/{lang}.json")


# ---------------------------------------------------------------- Markdown copies for AI assistants
# Every public page is also published as plain Markdown at <page>/index.md (for example /rooms/index.md and
# /fr/rooms/index.md), plus /llms.txt (a short guide to the site) and /llms-full.txt (all English pages in one file).
# The Markdown is made from each finished page in the same build, so it always says exactly what the page says:
# the header menu, scripts and decoration are left out; photo descriptions are kept.
_MD_SKIP = {"script", "style", "svg", "iframe", "button", "input", "label", "select", "nav", "template", "head", "header"}
_MD_BLOCK = {"section", "div", "article", "figure", "details", "ul", "ol", "dl", "table", "form", "address", "noscript",
             "main", "footer", "body", "html", "blockquote", "thead", "tbody", "tr"}


def _attr(tag, name):
    m = re.search(rf'\s{name}="([^"]*)"', tag)
    return html.unescape(m.group(1)) if m else None


def _md_url(u, path):
    if u.startswith("#"):
        return SITE + path + u
    return SITE + u if u.startswith("/") else u


def _md_inline(n, path):
    """Text of a heading, paragraph, list item … with links and bold kept."""
    parts = []
    for k in n.kids:
        if isinstance(k, str):
            parts.append("" if k.startswith("<") else re.sub(r"\s+", " ", html.unescape(k)))
            continue
        if k.tag in _MD_SKIP or k.tag == "img" or _attr(k.open, "hidden") is not None:
            continue
        inner = _md_inline(k, path)
        if k.tag == "br":
            parts.append("\n")
        elif k.tag == "a" and inner.strip():
            parts.append(f"[{inner.strip()}]({_md_url(_attr(k.open, 'href') or '', path)})")
        elif k.tag in ("strong", "b") and inner.strip():
            parts.append(f"**{inner.strip()}**")
            parts.append(" ")  # the page shows these on their own line or with a gap
        elif k.tag in ("i", "em") and inner.strip():
            parts.append(f"*{inner.strip()}*")
        else:
            parts.append(inner)
    out = "".join(parts)
    out = re.sub(r"\*\* ([.,;:!?)])", r"**\1", out)
    return re.sub(r"[ \t]*\n[ \t]*", "\n", re.sub(r"[ \t]+", " ", out))


def _md_blocks(n, path, out, list_mark=None):
    kids = n.kids
    if n.tag == "section" and "hero" in (_attr(n.open, "class") or ""):  # the hero photo after its heading
        kids = [k for k in kids if isinstance(k, str) or k.tag != "img"] + [k for k in kids if not isinstance(k, str) and k.tag == "img"]
    run = []
    def flush():
        t = "".join(run).strip()
        run.clear()
        if t:
            out.append(t)
    for i, k in enumerate(kids):
        if isinstance(k, str):
            if not k.startswith("<"):
                run.append(re.sub(r"\s+", " ", html.unescape(k)))
            continue
        cls = _attr(k.open, "class") or ""
        if (k.tag in _MD_SKIP or _attr(k.open, "hidden") is not None or _attr(k.open, "aria-hidden") == "true"
                or any(c in cls.split() for c in ("crumbs", "foot__col--explore", "gallery-nav", "scroller__btns"))):
            continue
        if k.tag == "img":
            flush()
            alt = _attr(k.open, "alt")
            src = _attr(k.open, "src") or ""
            if alt and not src.endswith("logo-white.png"):
                out.append(f"![{alt}]({_md_url(src, path)})")
            continue
        if k.tag in ("h1", "h2", "h3", "h4"):
            flush()
            out.append("#" * int(k.tag[1]) + " " + _md_inline(k, path).strip())
        elif k.tag == "summary":
            flush()
            out.append("### " + _md_inline(k, path).strip())
        elif k.tag in ("p", "dd", "figcaption"):
            flush()
            t = _md_inline(k, path).strip().replace("\n", "  \n")
            if t:
                out.append(t)
            _md_imgs(k, path, out)
        elif k.tag == "dt":
            flush()
            out.append(f"**{_md_inline(k, path).strip()}**")
        elif k.tag == "li":
            flush()
            mark = list_mark or "-"
            out.append(f"{mark} " + _md_inline(k, path).strip().replace("\n", " "))
        elif k.tag == "address":
            flush()
            out.append(_md_inline(k, path).strip().replace("\n", "  \n"))
        elif k.tag == "table":
            flush()
            rows = [[_md_inline(c, path).strip().replace("|", "\\|") for c in r.kids if not isinstance(c, str) and c.tag in ("th", "td")]
                    for r in _md_find(k, "tr")]
            if rows:
                out.append("\n".join(["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
                                     + ["| " + " | ".join(r) + " |" for r in rows[1:]]))
        elif k.tag == "form":
            flush()
            action, label = _attr(k.open, "action"), " ".join(_md_inline(b, path).strip() for b in _md_find(k, "button"))
            if action and label:
                out.append(f"[{label}]({_md_url(action, path)})")
        elif k.tag == "a":  # a link standing on its own (a button or an arrow link)
            flush()
            t = _md_inline(k, path).strip()
            if t:
                out.append(f"[{t}]({_md_url(_attr(k.open, 'href') or '', path)})")
            _md_imgs(k, path, out)
        elif k.tag in _MD_BLOCK:
            flush()
            if k.tag == "noscript":  # what the page shows when JavaScript is off (the booking link)
                _md_blocks(_tree("".join(map(_ser, k.kids))), path, out)
            else:
                _md_blocks(k, path, out, "1." if k.tag == "ol" else ("-" if k.tag == "ul" else list_mark))
        else:
            run.append(_md_inline(_wrap(k), path))
    flush()


def _wrap(k):
    w = _Node(None)
    w.kids = [k]
    return w


def _md_find(n, tag):
    for k in n.kids:
        if not isinstance(k, str):
            if k.tag == tag:
                yield k
            yield from _md_find(k, tag)


def _md_imgs(n, path, out):
    for im in _md_find(n, "img"):
        alt = _attr(im.open, "alt")
        if alt:
            out.append(f"![{alt}]({_md_url(_attr(im.open, 'src') or '', path)})")


def to_markdown(src, path):
    """Markdown copy of one finished page: its main content, then the contact details from the footer."""
    root = _tree(src)
    main = next(_md_find(root, "main"))
    foot = next(_md_find(root, "footer"))
    out = []
    _md_blocks(main, path, out)
    out.append("---")
    _md_blocks(foot, path, out)
    canonical = re.search(r'<link rel="canonical" href="([^"]*)"', src)
    lang = re.search(r'<html lang="([^"]*)"', src).group(1)
    url = SITE + path
    head = f"<!-- {url} (language: {lang}). Markdown copy of this page on agnushotels.com. -->"
    text = out[0]
    for prev, b in zip(out, out[1:]):  # list items one per line, other blocks a blank line apart
        is_item = lambda t: re.match(r"(-|1\.) ", t)
        text += ("\n" if is_item(prev) and is_item(b) else "\n\n") + b
    return head + "\n\n" + text + "\n"


def _meta_description(src):
    return html.unescape(re.search(r'<meta name="description" content="([^"]*)"', src).group(1))


def _title(src):
    return html.unescape(re.search(r"<title>(.*?)</title>", src).group(1))


def build_markdown():
    """English Markdown copies, /llms.txt and /llms-full.txt (the other languages are done in build_languages)."""
    md = {}
    for path in PUBLIC_PAGES:
        md[path] = to_markdown(PAGES[path], path)
        (OUT / path.strip("/") / "index.md").write_text(md[path], encoding="utf-8")
    home = PAGES["/"]
    pages = "\n".join(f"- [{_title(PAGES[p]).split(' | ')[0]}]({SITE}{p}index.md): {_meta_description(PAGES[p])}"
                      for p in PUBLIC_PAGES)
    langs = "\n".join(f"- [{name}]({SITE}/{k}/index.md)" for k, (code, name, _) in LANGS.items())
    room_names = "; ".join(n for r in ROOMS for n in r.get("booking", [r["name"]]))
    llms = f"""# Agnus Unawatuna

> {_meta_description(home)}

Agnus Unawatuna is a 15-room boutique hotel, with 14 guest rooms available for booking, on Rumassala, between Unawatuna and Galle in southern Sri Lanka, run by Agnus Hotels (Private) Limited. Rooms: {room_names}. The Main Restaurant is on the second floor (entrance level); Bonavista Lounge and the infinity pool are on the rooftop. Jungle Beach is about a 10-minute walk, with a free tuk-tuk shuttle. Address: {", ".join(ADDRESS_LINES)}. Reservations: {EMAIL}, {PHONE_HOTEL[0]}, mobile and WhatsApp {PHONE_MOBILE[0]}.

Each page below is a Markdown copy of the page on {SITE.split("//")[1]}, with the same content.

## Pages

{pages}

## Other languages

The same pages are published in these languages (add the page's address after the language, e.g. {SITE}/fr/rooms/index.md):

{langs}

## Booking

- [Book direct on Cloudbeds]({BOOK}): live rates and availability for every room
- [Book your stay]({SITE}/book-your-stay/index.md): booking options, WhatsApp and email

## Optional

- [Everything in one file]({SITE}/llms-full.txt): all the English pages above, joined
"""
    (OUT / "llms.txt").write_text(llms, encoding="utf-8")
    full = "\n\n".join(md[p] for p in PUBLIC_PAGES)
    (OUT / "llms-full.txt").write_text(f"# Agnus Unawatuna: all pages\n\n> {_meta_description(home)}\n\n{full}", encoding="utf-8")


def update_translations():
    """Add new English texts (empty) to every language file and drop texts the site no longer uses."""
    keys = i18n_catalog()
    I18N_DIR.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        f = I18N_DIR / f"{lang}.json"
        old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        old_n = {_norm(k): v for k, v in old.items()}
        new = {k: v for k, v in old.items() if k.startswith("@")}
        new.update({k: old_n.get(k, "") for k in keys})
        unused = [k for k in old_n if not k.startswith("@") and k not in new]
        f.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{lang}: {sum(1 for k in keys if not new[k])} to translate, {len(unused)} unused removed")


# Builds every page in turn. To add a page: write a build_...() function, add it to this list,
# add its address to PUBLIC_PAGES (sitemap and Markdown copies) and, if it should be in the menu, to NAV or FOOTER_LINKS.
if __name__ == "__main__":
    for fn in [build_home, build_rooms, build_restaurant, build_lounge, build_things, build_beaches, build_gallery,
               build_story, build_sustainability, build_events, build_faq, build_contact, build_book, build_terms,
               build_wifi, build_404, build_meta]:
        fn()
    if "--update-translations" in sys.argv:
        update_translations()
    build_languages()
    build_markdown()
    print("Built", sum(1 for _ in OUT.rglob("*.html")), "pages into", OUT)
