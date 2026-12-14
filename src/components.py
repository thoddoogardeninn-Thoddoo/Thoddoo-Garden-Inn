"""Shared page parts: <head>, header, menu, top bar, footer, bars, notices and reusable blocks."""
import json, re
from html import escape
from urllib.parse import quote
from lib import (S, TR, DATA, PHOTOS, BASE, LANGS, PAGES, NAV, DESC, NAVKEY, MISSING,
                 t, a, url, icon, picture, wa_link, sub)

OTHER = {"en": "ru", "ru": "en"}
LOCALE = {"en": "en_US", "ru": "ru_RU"}

# ---------------------------------------------------------------- head
KEYWORDS = {
 "en": {
  "home": "Thoddoo Garden Inn, budget guesthouse Thoddoo, affordable guesthouse Maldives, cheap stay Thoddoo, Thoddoo guesthouse, where to stay in Thoddoo, Thoddoo hotel, local island Maldives budget, Thoddoo bikini beach guesthouse, family guesthouse Maldives, Alif Alif Atoll guesthouse",
  "rooms": "budget room Thoddoo, affordable room Maldives, Thoddoo guesthouse rooms, triple room Thoddoo, air-conditioned room Thoddoo, garden view room Maldives",
  "dining": "Thoddoo food, Maldivian breakfast, home-cooked food Maldives, Thoddoo guesthouse meals, local food Thoddoo",
  "experiences": "Thoddoo excursions, Thoddoo snorkelling, sandbank trip Thoddoo, dolphin trip Thoddoo, sunset fishing Maldives, beach dinner Thoddoo, Thoddoo farm visit, budget excursions Maldives",
  "island": "Thoddoo island guide, how to get to Thoddoo, Male to Thoddoo speedboat, Thoddoo seaplane, Thoddoo bikini beach, Thoddoo weather, budget Maldives local island",
  "gallery": "Thoddoo photos, Thoddoo Garden Inn photos, Thoddoo guesthouse pictures",
  "contact": "book Thoddoo Garden Inn, book direct Thoddoo guesthouse, Thoddoo guesthouse WhatsApp, Thoddoo booking",
  "privacy": "Thoddoo Garden Inn privacy policy"
 },
 "ru": {
  "home": "Thoddoo Garden Inn, недорогой гостевой дом Тоддоо, бюджетный отдых Мальдивы, гестхаус Тоддоо, где остановиться на Тоддоо, отель Тоддоо, местный остров Мальдивы недорого, бикини-пляж Тоддоо, семейный гостевой дом Мальдивы",
  "rooms": "недорогой номер Тоддоо, номера Тоддоо, номер на троих Мальдивы, номер с кондиционером Тоддоо",
  "dining": "питание Тоддоо, мальдивский завтрак, домашняя кухня Мальдивы",
  "experiences": "экскурсии Тоддоо, снорклинг Тоддоо, песчаная коса Мальдивы, дельфины Тоддоо, рыбалка на закате, ужин на пляже Мальдивы",
  "island": "остров Тоддоо, как добраться до Тоддоо, катер Мале Тоддоо, гидросамолёт Тоддоо, бикини-пляж Тоддоо, погода Тоддоо, бюджетные Мальдивы",
  "gallery": "фото Тоддоо, фото Thoddoo Garden Inn",
  "contact": "забронировать Thoddoo Garden Inn, гостевой дом Тоддоо бронирование, WhatsApp Тоддоо",
  "privacy": "Thoddoo Garden Inn политика конфиденциальности"
 }
}

def head(lang, page, title, desc, crumbs):
    canon = url(lang, page, True) if page in PAGES else None
    alt = ""
    if canon:
        alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{url(l, page, True)}">' for l in LANGS)
        alt += f'<link rel="alternate" hreflang="x-default" href="{url("en", page, True)}">'
    og_img, og_w, og_h = BASE + "/assets/img/og-default.jpg", 1200, 630
    ban = BANNER.get(page)
    if ban and IMG_BIG(ban):   # each page shares its own banner photo
        og_img, og_w, og_h = BASE + IMG_BIG(ban)[0], IMG_BIG(ban)[1], IMG_BIG(ban)[2]
    kw = KEYWORDS[lang].get(page, "")
    verif = ""
    for key, meta in (("google_site_verification", "google-site-verification"),
                      ("bing_site_verification", "msvalidate.01"), ("yandex_verification", "yandex-verification"),
                      ("baidu_site_verification", "baidu-site-verification"), ("naver_site_verification", "naver-site-verification")):
        if S[key].strip():
            verif += f'<meta name="{meta}" content="{escape(S[key].strip(), quote=True)}">'
    cfg = {"lang": lang, "wa": re.sub(r"\D", "", S["whatsapp"]), "ga": S["ga4_id"].strip(), "offer": S["direct_offer"].strip(),
           "lat": S["latitude"], "lon": S["longitude"],
           "t": {k: v for k, v in TR[lang].items() if k.startswith(("bb.", "form.", "lb.", "rev."))}}
    robots = '<meta name="robots" content="noindex">' if page == "404" else '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n'
    geo = (f'<meta name="geo.region" content="MV-02"><meta name="geo.placename" content="Thoddoo, Alif Alif Atoll, Maldives">'
           f'<meta name="geo.position" content="{S["latitude"]};{S["longitude"]}"><meta name="ICBM" content="{S["latitude"]}, {S["longitude"]}">')
    return f"""<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'sha256-Du+OJKJSbdUgz5nrHeWWINvez6XKDDU/tyj/5c2uvwo=' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://www.google-analytics.com https://www.googletagmanager.com; font-src 'self'; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; frame-src https://maps.google.com https://www.google.com; object-src 'none'; base-uri 'self'; form-action 'self' https://wa.me; upgrade-insecure-requests"><meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc, quote=True)}">
{f'<meta name="keywords" content="{escape(kw, quote=True)}">' if kw else ''}
{robots}{geo}{f'<link rel="canonical" href="{canon}">' if canon else ''}{alt}
<meta name="theme-color" content="#1f3129">
<meta property="og:type" content="website"><meta property="og:site_name" content="Thoddoo Garden Inn">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(desc, quote=True)}">
{f'<meta property="og:url" content="{canon}">' if canon else ''}<meta property="og:image" content="{og_img}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="{og_w}"><meta property="og:image:height" content="{og_h}"><meta property="og:image:alt" content="Thoddoo Garden Inn, Thoddoo, Maldives">
<meta property="og:locale" content="{LOCALE[lang]}"><meta property="og:locale:alternate" content="{LOCALE[OTHER[lang]]}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title, quote=True)}"><meta name="twitter:description" content="{escape(desc, quote=True)}"><meta name="twitter:image" content="{og_img}">
{verif}
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" type="image/png" sizes="48x48" href="/assets/icons/favicon-48.png?v=2"><link rel="icon" type="image/png" sizes="192x192" href="/assets/icons/icon-192.png?v=2">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png?v=2"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/cormorant-garamond-{'cyrillic' if lang == 'ru' else 'latin'}-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/manrope-{'cyrillic' if lang == 'ru' else 'latin'}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/style.min.css?v={{{{v}}}}">
<script>document.documentElement.classList.add('js')</script>
<script src="/assets/js/main.js?v={{{{v}}}}" defer></script>
<script type="application/json" id="site-config">{json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/')}</script>
{jsonld(lang, page, crumbs)}"""

# ---------------------------------------------------------------- structured data
HOTEL_PHOTOS = ["garden-terrace-umbrella", "garden-veranda", "room-garden-view", "room-deluxe-wide", "room-bathroom", "food-local-feast", "garden-entrance", "beach-aerial-palms", "garden-entrance-night", "beach-aerial-curve"]
def IMG_BIG(name):
    """(path, width, height) of the largest JPG made for a photo."""
    import os
    from lib import IMG, ROOT
    for w in (1280, 960, 480):
        if os.path.exists(f"{ROOT}/assets/img/{name}-{w}.jpg"):
            m = IMG[name]; return (f"/assets/img/{name}-{w}.jpg", min(w, m["w"]), round(min(w, m["w"]) * m["h"] / m["w"]))
    return None
def hotel_ld(lang):
    am = ["Free WiFi", "Free private parking", "Air conditioning", "Restaurant", "Breakfast", "Garden", "Terrace",
          "24-hour front desk", "Airport shuttle", "Room service", "Family rooms", "Non-smoking rooms", "Shared kitchen",
          "Bicycle rental", "Snorkelling", "Daily housekeeping", "Laundry"]
    same = [S[k] for k in ("instagram", "facebook", "tiktok", "youtube", "tripadvisor", "booking_url") if S.get(k, "").strip()]
    d = {"@context": "https://schema.org", "@type": "Hotel", "@id": BASE + "/#hotel", "name": S["name"],
         "description": t(lang, "home.desc"), "url": url(lang, "home", True), "inLanguage": lang,
         "logo": BASE + "/assets/icons/icon-512.png", "image": [BASE + "/assets/img/og-default.jpg"] + [BASE + IMG_BIG(n)[0] for n in HOTEL_PHOTOS if IMG_BIG(n)],
         "alternateName": ["Тоддоо Гарден Инн", "Thoddoo Garden Inn Maldives"], "priceRange": "$",
         "address": {"@type": "PostalAddress", "streetAddress": "Bageechaage, AA. Thoddoo", "addressLocality": "Thoddoo",
                     "addressRegion": "Alif Alif Atoll", "postalCode": "09010", "addressCountry": "MV"},
         "geo": {"@type": "GeoCoordinates", "latitude": S["latitude"], "longitude": S["longitude"]},
         "hasMap": f"https://www.google.com/maps/search/?api=1&query={S['latitude']},{S['longitude']}",
         "checkinTime": "09:00", "checkoutTime": "09:00", "petsAllowed": False, "paymentAccepted": "Cash",
         "currenciesAccepted": "USD", "availableLanguage": ["English", "Russian"],
         "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": x, "value": True} for x in am]}
    if S["phone"].strip() or S["whatsapp"].strip(): d["telephone"] = "+" + "".join(ch for ch in (S["phone"] or S["whatsapp"]) if ch.isdigit())
    if S["email"].strip(): d["email"] = S["email"].strip()
    if same: d["sameAs"] = same
    return d

def jsonld(lang, page, crumbs):
    blocks = []
    if page in ("home", "contact"): blocks.append(hotel_ld(lang))
    if page == "home":
        blocks.append({"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#website", "name": S["name"],
                       "alternateName": "Тоддоо Гарден Инн", "url": url(lang, "home", True), "inLanguage": ["en", "ru"],
                       "publisher": {"@id": BASE + "/#hotel"}})
    if page != "404" and page in PAGES:
        blocks.append({"@context": "https://schema.org", "@type": "WebPage", "@id": url(lang, page, True) + "#webpage",
                       "url": url(lang, page, True), "inLanguage": lang, "isPartOf": {"@id": BASE + "/#website"},
                       "about": {"@id": BASE + "/#hotel"},
                       **({"primaryImageOfPage": BASE + IMG_BIG(BANNER.get(page, "garden-entrance"))[0]} if IMG_BIG(BANNER.get(page, "garden-entrance")) else {})})
    if page == "home":
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": t(lang, f"faq.{i}.q"),
             "acceptedAnswer": {"@type": "Answer", "text": t(lang, f"faq.{i}.a")}} for i in DATA["faq"]]})
    if crumbs:
        blocks.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    return "".join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False).replace("</", "<\\/")}</script>' for b in blocks)

# ---------------------------------------------------------------- top bar / header / menu
def topbar(lang):
    return f"""<div class="topbar"><div class="wrap topbar-in">
<span class="tb-item">{icon('clock')}<span>{t(lang,'top.time')} <b class="mv-time" data-mvtime>--:--</b></span></span>
<span class="tb-right"><span class="tb-item">{icon('walk')}<span class="tb-full">{t(lang,'top.walk')}</span><span class="tb-short">{t(lang,'top.walk.short')}</span></span>
<span class="tb-item tb-extra">{icon('parking')}<span>{t(lang,'top.parking')}</span></span></span>
</div></div>"""

def lang_switch(lang, page, cls="lang"):
    o = OTHER[lang]
    href = url(o, page) if page in PAGES else ("/ru/" if o == "ru" else "/")
    return (f'<a class="{cls}" href="{href}" hreflang="{o}" lang="{o}" data-lang-switch>'
            f'{icon("globe")}<span aria-hidden="true">{t(lang,"lang.other")}</span><span class="sr-only">{t(lang,"lang.other.label")}</span></a>')

def brand(lang):
    return (f'<a class="brand" href="{url(lang,"home")}">'
            f'<picture class="brand-mark"><source srcset="/assets/icons/logo-emblem.webp" type="image/webp"><img src="/assets/icons/logo-emblem.png" width="180" height="152" alt=""></picture>'
            f'<span class="brand-text"><span class="bt-top">Thoddoo </span><span class="bt-name"><span class="sr-only">Garden Inn </span><span class="bt-gw" aria-hidden="true"><img class="bt-g bt-g-d" src="/assets/icons/brand-g.png" alt="" width="214" height="116"><img class="bt-g bt-g-w" src="/assets/icons/brand-g-w.png" alt="" width="214" height="116">ARDEN INN</span></span><span class="bt-sub">{t(lang,"site.country")}</span></span></a>')

def nav_links(lang, page):
    return "".join(f'<li><a href="{url(lang,p)}"{" aria-current=\"page\"" if p == page else ""}>{t(lang,NAVKEY[p])}</a></li>' for p in NAV)

def header(lang, page):
    return f"""<header class="site-header" data-header><div class="wrap hdr">
{brand(lang)}
<nav class="nav" aria-label="{a(lang,'nav.main')}"><ul>{nav_links(lang, page)}</ul></nav>
<div class="hdr-actions">{lang_switch(lang, page)}
<a class="btn btn-primary btn-sm hdr-book" href="{url(lang,'contact')}">{t(lang,'nav.book')}</a>
<button class="burger" type="button" aria-expanded="false" aria-controls="menu" data-menu-open>{icon('menu')}<span class="sr-only">{t(lang,'nav.menu')}</span></button>
</div></div></header>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="{a(lang,'nav.main')}" hidden data-menu>
<div class="menu-top">{brand(lang)}<button class="menu-close" type="button" data-menu-close>{icon('x')}<span class="sr-only">{t(lang,'nav.close')}</span></button></div>
<nav aria-label="{a(lang,'nav.main')}"><ul class="menu-links">{nav_links(lang, page)}</ul></nav>
<div class="menu-foot">{lang_switch(lang, page, 'lang lang-lg')}
<a class="btn btn-wa" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'nav.whatsapp')}</a>
<a class="btn btn-primary" href="{url(lang,'contact')}">{t(lang,'nav.book')}</a></div>
</div>"""

# ---------------------------------------------------------------- footer & overlays
NEWTAB = ' target="_blank" rel="noopener"'

def viber_link():
    num = re.sub(r"\D", "", S.get("viber", ""))
    return f"viber://chat?number=%2B{num}" if num else ""

def social_links(lang, cls="social"):
    items = [(wa_link(t(lang, "form.hello")), "whatsapp", "WhatsApp", True)]
    for key, name in (("instagram", "Instagram"), ("facebook", "Facebook"), ("tiktok", "TikTok"), ("youtube", "YouTube"), ("tripadvisor", "Tripadvisor")):
        if S.get(key, "").strip(): items.append((S[key].strip(), key, name, True))
        else: MISSING.add(f"{name} link (site.json: {key})")
    if viber_link(): items.append((viber_link(), "viber", "Viber", False))
    else: MISSING.add("Viber number (site.json: viber)")
    return f'<ul class="{cls}">' + "".join(
        f'<li><a class="s-{i}" href="{escape(h, quote=True)}"{NEWTAB if ext else ""} aria-label="{n}">{icon(i)}</a></li>' for h, i, n, ext in items) + "</ul>"

def contact_lines(lang):
    out = []
    if S["phone"].strip():
        out.append(f'<li>{icon("phone")}<a href="tel:{re.sub(r"[^+0-9]", "", S["phone"])}">{escape(S["phone"])}</a></li>')
    else: MISSING.add("Phone number (site.json: phone)")
    if S["email"].strip():
        out.append(f'<li>{icon("mail")}<a href="mailto:{escape(S["email"].strip())}">{escape(S["email"].strip())}</a></li>')
    else: MISSING.add("Email address (site.json: email)")
    out.append(f'<li>{icon("whatsapp")}<a href="{wa_link(t(lang,"form.hello"))}" target="_blank" rel="noopener">{t(lang,"contact.wa")}</a></li>')
    if viber_link(): out.append(f'<li>{icon("viber")}<a href="{viber_link()}">{t(lang,"contact.viber")}</a></li>')
    out.append(f'<li>{icon("pin")}<span>{t(lang,"footer.address")}</span></li>')
    return "".join(out)

def footer(lang):
    links = "".join(f'<li><a href="{url(lang,p)}">{t(lang,NAVKEY[p])}</a></li>' for p in NAV[1:])
    return f"""<footer class="site-footer"><div class="wrap">
<div class="ft-grid">
<div class="ft-brand">{brand(lang)}<p>{t(lang,'footer.about')}</p>
</div>
<div><h2 class="ft-h">{t(lang,'footer.links')}</h2><ul class="ft-links">{links}</ul></div>
<div><h2 class="ft-h">{t(lang,'footer.contact')}</h2><ul class="ft-contact">{contact_lines(lang)}</ul></div>
<div><h2 class="ft-h">{t(lang,'footer.follow')}</h2>{social_links(lang)}</div>
</div>
<div class="ft-bottom">
<p class="ft-copy">© <span data-year>2026</span> Thoddoo Garden Inn. {t(lang,'footer.rights')}</p>
{f'<p class="ft-legal"><button type="button" class="linklike" data-cookie-settings>{t(lang,"footer.cookies")}</button></p>' if S["ga4_id"].strip() else ''}
<p class="credit">{t(lang,'footer.credit')} <a href="mailto:rashidmohmednk@gmail.com">{icon('mail')}Vista Design</a></p>
</div></div></footer>"""

def overlays(lang):
    offer = f'<p class="popup-offer">{t(lang,"popup.offer")}</p>' if S["direct_offer"].strip() else ""
    if not S["direct_offer"].strip(): MISSING.add("Direct-booking offer text for the popup (site.json: direct_offer) - optional")
    return f"""<nav class="mbar" aria-label="{a(lang,'bar.label')}">
<a class="mbar-wa" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener" data-wa-generic>{icon('whatsapp')}{t(lang,'bar.wa')}</a>
<a class="mbar-book" href="{url(lang,'contact')}">{icon('calendar')}{t(lang,'bar.book')}</a></nav>
<section class="cookie" role="region" aria-label="{a(lang,'cookie.label')}" hidden data-cookie>
<div class="cookie-in"><h2 class="cookie-h">{t(lang,'cookie.title')}</h2><p>{t(lang,'cookie.text')} <a href="{url(lang,'privacy')}">{t(lang,'cookie.more')}</a></p>
<div class="cookie-btns"><button type="button" class="btn btn-ghost" data-consent="declined">{t(lang,'cookie.decline')}</button>
<button type="button" class="btn btn-primary" data-consent="accepted">{t(lang,'cookie.accept')}</button></div></div></section>
<div class="popup" role="dialog" aria-modal="true" aria-labelledby="popup-h" hidden data-popup>
<div class="popup-card"><button class="popup-x" type="button" data-popup-close>{icon('x')}<span class="sr-only">{t(lang,'popup.close')}</span></button>
<img class="popup-mark" src="/assets/icons/logo-emblem.png" width="180" height="152" alt="">
<p class="popup-kicker">{t(lang,'popup.kicker')}</p><h2 id="popup-h">{t(lang,'popup.title')}</h2><p>{t(lang,'popup.text')}</p>
<ul class="popup-perks">{''.join(f'<li>{icon("check")}<span>{t(lang,"popup.b"+str(i))}</span></li>' for i in (1,2,3))}</ul>{offer}
<div class="popup-btns"><a class="btn btn-wa" href="{wa_link(t(lang,'form.hello')+' '+t('en','popup.wa'))}" target="_blank" rel="noopener" data-popup-cta>{icon('whatsapp')}{t(lang,'popup.cta')}</a>
<button type="button" class="btn btn-ghost" data-popup-close>{t(lang,'popup.close')}</button></div></div></div>
<div class="lb" role="dialog" aria-modal="true" aria-label="{a(lang,'lb.label')}" hidden data-lightbox>
<figure class="lb-fig"><img class="lb-img" alt="" data-lb-img><figcaption class="lb-cap"><span data-lb-cap></span> <span class="lb-count" data-lb-count></span></figcaption></figure>
<button class="lb-btn lb-prev" type="button" data-lb-prev>{icon('chev-l')}<span class="sr-only">{t(lang,'lb.prev')}</span></button>
<button class="lb-btn lb-next" type="button" data-lb-next>{icon('chev-r')}<span class="sr-only">{t(lang,'lb.next')}</span></button>
<button class="lb-btn lb-close" type="button" data-lb-close>{icon('x')}<span class="sr-only">{t(lang,'lb.close')}</span></button></div>"""

# ---------------------------------------------------------------- reusable blocks
BANNER = {"rooms": "garden-veranda", "dining": "garden-terrace-umbrella", "experiences": "island-jetski-aerial", "island": "island-palm-avenue",
          "gallery": "beach-two-palms-reef", "contact": "garden-entrance"}

def page_head(lang, page, lead_key, crumbs):
    trail = "".join(f'<li><a href="{u.replace(BASE, "")}">{n}</a></li>' for n, u in crumbs[:-1])
    trail += f'<li aria-current="page">{crumbs[-1][0]}</li>'
    h1 = t(lang, {"rooms":"rooms.h1","dining":"dining.h1","experiences":"exps.h1","island":"isl.h1","gallery":"gal.h1","contact":"contact.h1","privacy":"priv.h1"}[page])
    ban = BANNER.get(page)
    nav = f'<nav class="crumbs" aria-label="{a(lang,"nav.breadcrumb")}"><ol>{trail}</ol></nav>'
    if ban:   # photo banner with a green colour layer; title and breadcrumbs on top
        return f"""<section class="page-head has-banner"><div class="ph-bg">{picture(ban, lang, "100vw", eager=True)}</div><div class="ph-veil" aria-hidden="true"></div>
<div class="wrap ph-in">{nav}<h1>{h1}</h1><span class="ph-rule" aria-hidden="true"></span><p class="lead">{t(lang, lead_key)}</p></div></section>"""
    return f"""<section class="page-head"><div class="wrap ph-in">{nav}<h1>{h1}</h1><span class="ph-rule" aria-hidden="true"></span><p class="lead">{t(lang, lead_key)}</p></div></section>"""

def section_head(lang, kicker, h2, intro=None, center=False, num=None):
    p = f'<p class="intro">{t(lang,intro)}</p>' if intro else ""
    n = f'<span class="k-num">{num}</span>' if num else ""
    return f'<div class="sec-head{" center" if center else ""}"><p class="kicker">{n}{t(lang,kicker)}</p><h2>{t(lang,h2)}</h2>{p}</div>'

def date_fields(lang, prefix, label_in, label_out, values=("", "")):
    return f"""<div class="dates" data-dates>
<div class="field"><label for="{prefix}-in">{t(lang,label_in)}</label><div class="date-wrap"><input type="date" id="{prefix}-in" name="in" required value="{values[0]}" data-date-in><span class="date-ph" aria-hidden="true">{icon("calendar")}{t(lang,"bb.select")}</span></div></div>
<div class="field"><label for="{prefix}-out">{t(lang,label_out)}</label><div class="date-wrap"><input type="date" id="{prefix}-out" name="out" required value="{values[1]}" data-date-out><span class="date-ph" aria-hidden="true">{icon("calendar")}{t(lang,"bb.select")}</span></div></div>
<p class="nights" aria-live="polite" data-nights>{t(lang,'bb.pick')}</p></div>"""

def stepper(lang, id_, name, label, lo, hi, default):
    return (f'<div class="field field-sm"><label for="{id_}">{label}</label><div class="stepper" data-stepper>'
            f'<button type="button" class="st-btn" data-step="-1" aria-label="{a(lang,"step.less")} ({label})" aria-controls="{id_}">{icon("minus")}</button>'
            f'<input type="number" id="{id_}" name="{name}" inputmode="numeric" pattern="[0-9]*" min="{lo}" max="{hi}" step="1" value="{default}" required>'
            f'<button type="button" class="st-btn" data-step="1" aria-label="{a(lang,"step.more")} ({label})" aria-controls="{id_}">{icon("plus")}</button></div></div>')

def booking_bar(lang):
    return f"""<form class="bookbar" action="{url(lang,'contact')}" method="get" data-bookbar aria-label="{a(lang,'bb.title')}">
{date_fields(lang, 'bb', 'bb.checkin', 'bb.checkout')}
{stepper(lang,'bb-adults', 'adults', t(lang,'bb.adults'), 1, 15, 1)}
{stepper(lang,'bb-children', 'children', t(lang,'bb.children'), 0, 8, 0)}
<div class="bb-submit"><button class="btn btn-primary" type="submit">{icon('calendar')}{t(lang,'bb.submit')}</button></div>
</form>"""

def reviews(lang):
    figs = "".join(f"""<figure class="review" id="rev-{i}" data-slide>
<div class="stars" aria-hidden="true">{icon('star')*5}</div>
<blockquote><p>{t(lang,f'rev.{i}.q')}</p></blockquote>
<figcaption><span class="rev-av" aria-hidden="true">{t(lang,f'rev.{i}.n')[:1]}</span><span class="rev-who"><b>{t(lang,f'rev.{i}.n')}</b>, {t(lang,f'rev.{i}.c')}<span class="rev-src">{icon('check')}Booking.com</span></span></figcaption></figure>""" for i in DATA["reviews"])
    dots = "".join(f'<button type="button" class="dot" aria-label="{i} / {len(DATA["reviews"])}" data-dot="{n}"></button>' for n, i in enumerate(DATA["reviews"], 1))
    tr = f'<p class="rev-tr">{t(lang,"rev.translated")}</p>' if t(lang, "rev.translated") else ""
    return f"""<div class="slider" data-slider>
<div class="track" tabindex="0" role="group" aria-roledescription="carousel" aria-label="{a(lang,'rev.h2')}" data-track>{figs}</div>
<div class="slider-ctl"><button type="button" class="round" data-prev>{icon('chev-l')}<span class="sr-only">{t(lang,'rev.prev')}</span></button>
<div class="dots" role="group" aria-label="{a(lang,'rev.dots')}">{dots}</div>
<button type="button" class="round" data-next>{icon('chev-r')}<span class="sr-only">{t(lang,'rev.next')}</span></button></div>{tr}</div>"""

def _hi_chips(lang):
    sc = dict(DATA["scores"])
    fmt = lambda v: f"{v:.1f}".removesuffix(".0")
    return "".join(f'<span class="hi-chip">{icon(ic)}{t(lang, key, x=fmt(sc[k]))}</span>'
                   for k, key, ic in (("location", "score.loc", "pin"), ("wifi", "score.wifi", "wifi")))

def score_badge(lang):
    bars = "".join(f"""<li><span>{t(lang,'score.wifi.l' if k=='wifi' else 'score.'+k)}</span><span class="sbar" aria-hidden="true"><i style="width:{v*10:.0f}%"></i></span><b>{f"{v:.1f}".removesuffix(".0")}</b></li>""" for k, v in sorted((x for x in DATA["scores"] if x[1] >= 9), key=lambda x: -x[1]))
    return f"""<div class="score"><div class="score-main">
<p class="score-label">{t(lang,'score.label')}</p>
<div class="score-top"><div class="score-ring" style="--p:{S['review_score']*10:.0f}"><p class="score-num"><span class="score-big">{S['review_score']}</span><span class="score-of">/10</span></p></div>
<div><p class="score-word">{t(lang,'score.word')}</p><p class="score-count">{t(lang,'score.based')}</p></div></div>

<a class="textlink" href="{S['booking_url']}#tab-reviews" target="_blank" rel="noopener">{t(lang,'score.link')} {icon('ext')}</a></div>
<ul class="score-bars">{bars}</ul><p class="score-note">{t(lang,'score.note')}</p></div>"""

def faq(lang):
    items = "".join(f"""<details class="faq-item" name="faq"><summary><span>{t(lang,f'faq.{i}.q')}</span>{icon('plus','faq-ic')}</summary>
<div class="faq-a"><p>{t(lang,f'faq.{i}.a')}</p></div></details>""" for i in DATA["faq"])
    return f'<div class="faq" data-faq>{items}</div>'

def trip_card(lang, trip, full=False):
    tid = trip["id"]; name = t(lang, f"trip.{tid}.t")
    msg = t(lang, "trip.wa", trip=name)
    meta = ""   # duration/price rows removed at the owner's request
    btn = (f'<a class="btn btn-wa btn-sm" href="{wa_link(msg)}" target="_blank" rel="noopener" data-wa-msg="{escape(msg, quote=True)}">{icon("whatsapp")}{t(lang,"exp.cta")}</a>') if full else ""
    hl = "h2" if full else "h3"
    return f"""<article class="trip reveal" id="{tid}"><div class="frame">{picture(trip['photo'], lang, '(min-width:1100px) 33vw, (min-width:640px) 50vw, 100vw')}</div>
<div class="trip-body"><div class="trip-ic">{icon(trip["icon"])}</div><{hl}>{name}</{hl}><p>{t(lang,f'trip.{tid}.d')}</p>{meta}{btn}</div></article>"""

def map_block(lang):
    lat, lon = S["latitude"], S["longitude"]
    place = "Thoddoo Garden inn Maldives, Thoddoo"          # the property's own Google Maps listing
    pq = place.replace(" ", "+").replace(",", "%2C")
    emb = f"https://maps.google.com/maps?q={pq}&amp;ll={lat},{lon}&amp;z=17&amp;hl={'ru' if lang == 'ru' else 'en'}&amp;output=embed"
    rating = ""
    if S.get("google_rating"):
        rating = (f'<p class="map-rating"><span class="g-stars" aria-hidden="true">★★★★★</span>'
                  f'<span>{t(lang,"map.rating", x=S["google_rating"], n=S["google_reviews"])}</span></p>')
    return f"""<div class="mapbox" data-map><iframe title="{a(lang,'map.title')}" src="{emb}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
{rating}"""

def cta_band(lang, photo='garden-veranda'):
    return f"""<section class="cta-band"><div class="cta-bg">{picture(photo, lang, '100vw', alt='')}</div>
<div class="wrap cta-in reveal"><p class="kicker kicker-light">{t(lang,'cta.kicker')}</p>
<h2>{t(lang,'cta.h2')}</h2><p>{t(lang,'cta.p')}</p>
<div class="btn-row"><a class="btn btn-light" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'cta.wa')}</a>
<a class="btn btn-line-light" href="{url(lang,'contact')}">{t(lang,'cta.book')}{icon('arrow')}</a></div></div></section>"""

# ---------------------------------------------------------------- full page shell
def layout(lang, page, title, desc, body, crumbs, v):
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
{head(lang, page, title, desc, crumbs)}
</head>
<body class="pg-{page}">
<a class="skip" href="#main">{t(lang,'skip')}</a>
{topbar(lang)}
{header(lang, page)}
<main id="main" tabindex="-1">
{body}
</main>
{footer(lang)}
{overlays(lang)}
</body>
</html>
"""
    return html.replace("{{v}}", v)
