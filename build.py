#!/usr/bin/env python3
"""Builds the static site (English at /, Russian at /ru/) from shared parts.

    python3 build.py            # regenerate images (only changed ones) and all pages
    python3 build.py --no-img   # pages only

Edit text in i18n/en.json + i18n/ru.json, owner settings in site.json, photos in assets/photos/."""
import hashlib, json, os, re, secrets, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
if "--no-img" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_images.py")], check=True)

import lib
from lib import S, TR, BASE, LANGS, PAGES, H1, DESC, NAVKEY, MISSING, t, url
from components import layout
from pages import BODIES

def prefix(html):
    """Put BASE_PATH in front of every root-relative URL (href/src/srcset/action/data-*)."""
    if not lib.BASE_PATH: return html
    bp = lib.BASE_PATH
    html = re.sub(r'(\s(?:href|src|action|srcset|data-src-wide|data-src-tall|data-poster-wide|data-poster-tall)=")/(?!/)', r"\1" + bp + "/", html)
    html = re.sub(r'(srcset="[^"]*)', lambda m: re.sub(r",\s*/(?!/)", ", " + bp + "/", m.group(1)), html)
    return html

def fitframes(html):
    """Show each framed photo whole: the sharp photo (contain) over a blurred copy (cover)."""
    def one(m):
        div, pic = m.group(1), m.group(2)
        if 'fitbox' in div: return m.group(0)
        bg = re.sub(r'sizes="[^"]*"', 'sizes="120px"', pic)
        bg = re.sub(r'alt="[^"]*"', 'alt=""', bg)
        bg = bg.replace('<img class="', '<img class="fit-bg ', 1) if '<img class="' in bg else bg.replace('<img ', '<img class="fit-bg" ', 1)
        fg = pic.replace('<img class="', '<img class="fit-img ', 1) if '<img class="' in pic else pic.replace('<img ', '<img class="fit-img" ', 1)
        div = div.replace('class="', 'class="fitbox ', 1)
        return div + bg + fg
    return re.sub(r'(<div class="(?:frame(?: [^"]*)?|why-ph)">)(<picture>.*?</picture>)', one, html)

def write(rel, text):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)

# check translations are complete
en, ru = TR["en"], TR["ru"]
diff = set(en) ^ set(ru)
if diff: sys.exit(f"Translation keys differ between en.json and ru.json: {sorted(diff)}")

# cache-busting version from CSS + JS content
h = hashlib.sha1()
for f in ("assets/css/style.css", "assets/js/main.js"):
    h.update(open(os.path.join(ROOT, f), "rb").read())
V = h.hexdigest()[:8]
# minified stylesheet for the pages (the readable style.css stays the source)
_css = open(os.path.join(ROOT, "assets/css/style.css"), encoding="utf-8").read()
_css = re.sub(r"/\*.*?\*/", "", _css, flags=re.S)
_css = re.sub(r"\s+", " ", _css)
_css = re.sub(r"\s*([{};,])\s*", r"\1", _css).replace(";}", "}")
open(os.path.join(ROOT, "assets/css/style.min.css"), "w", encoding="utf-8").write(_css.strip())

built = []
for lang in LANGS:
    for page, (path, title_key) in PAGES.items():
        crumbs = [(t(lang, "crumb.home"), url(lang, "home", True))]
        if page != "home": crumbs.append((t(lang, NAVKEY[page]), url(lang, page, True)))
        html = layout(lang, page, t(lang, title_key), t(lang, DESC[page]), BODIES[page](lang, crumbs), crumbs, V)
        out = ("ru/" if lang == "ru" else "") + path + "index.html"
        write(out, prefix(html)); built.append(out)
    nf = layout(lang, "404", t(lang, "404.title"), t(lang, "404.desc"), BODIES["404"](lang, []), [], V)
    write(("ru/" if lang == "ru" else "") + "404.html", prefix(nf)); built.append(("ru/" if lang == "ru" else "") + "404.html")

# sitemap with hreflang alternates
urls = []
for page in PAGES:
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l, page, True)}"/>' for l in LANGS)
    alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("en", page, True)}"/>'
    for lang in LANGS:
        pr = "1.0" if page == "home" else ("0.3" if page == "privacy" else "0.8")
        page_html = open(os.path.join(lib.ROOT, ("ru/" if lang == "ru" else "") + PAGES[page][0] + "index.html")).read()
        imgs = sorted(set(re.findall(r'<img[^>]+src="' + re.escape(lib.BASE_PATH) + r'(/assets/img/[a-z0-9-]+)-\d+\.jpg"', page_html)))
        imgx = "".join(f"<image:image><image:loc>{BASE}{big}</image:loc></image:image>" for big in (lib.big(i.rsplit('/',1)[1]) for i in imgs) if big)
        urls.append(f"<url><loc>{url(lang, page, True)}</loc>{alts}{imgx}<changefreq>monthly</changefreq><priority>{pr}</priority></url>")
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")
bp = lib.BASE_PATH
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: {bp}/tools/\nDisallow: {bp}/tests/\nDisallow: {bp}/src/\n\nSitemap: {BASE}/sitemap.xml\n")
write("site.webmanifest", json.dumps({
    "name": "Thoddoo Garden Inn", "short_name": "Garden Inn", "description": en["site.tagline"], "lang": "en",
    "start_url": lib.BASE_PATH + "/", "scope": lib.BASE_PATH + "/", "display": "standalone", "background_color": "#fbf7ee", "theme_color": "#1f4d3a",
    "icons": [{"src": lib.BASE_PATH + "/assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": lib.BASE_PATH + "/assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": lib.BASE_PATH + "/assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1))
write(".nojekyll", "")

# IndexNow key: generated once and stored in site.json (it is public by design, not a secret)
if not S["indexnow_key"].strip():
    S["indexnow_key"] = secrets.token_hex(16)
    raw = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8")); raw["indexnow_key"] = S["indexnow_key"]
    json.dump(raw, open(os.path.join(ROOT, "site.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
for f in os.listdir(ROOT):  # remove stale key files
    if len(f) == 36 and f.endswith(".txt") and f[:-4] != S["indexnow_key"]: os.remove(os.path.join(ROOT, f))
write(S["indexnow_key"] + ".txt", S["indexnow_key"])

# CNAME only when a custom domain is set
dom = S["domain"].strip().replace("https://", "").replace("http://", "").strip("/")
if dom: write("CNAME", dom + "\n")
elif os.path.exists(os.path.join(ROOT, "CNAME")): os.remove(os.path.join(ROOT, "CNAME"))
else: MISSING.add("Custom domain (site.json: domain) - optional")

# llms.txt: a plain summary for AI assistants
llms = f"""# Thoddoo Garden Inn

> {en['site.tagline']}. Small family-run guesthouse on Thoddoo, a local island in Alif Alif (North Ari) Atoll, Maldives.

- Address: Bageechaage, AA. Thoddoo, 09010 Thoddoo, Maldives (approx. {S['latitude']}, {S['longitude']})
- Rating: {S['review_score']}/10 from {S['review_count']} guest reviews on Booking.com
- Room type: Deluxe Triple Room (1 queen + 1 single bed, up to 3 guests, private terrace, garden view, air-conditioning, private bathroom)
- Check-in 09:00-17:30, check-out 06:30-09:00. Cash payment only. Children welcome. No pets.
- Facilities: free WiFi, free private parking, restaurant, breakfast, shared kitchen, garden, terrace, 24-hour front desk, airport shuttle (extra charge), bicycle hire.
- Bookings: direct via WhatsApp from {BASE}/contact/ or on Booking.com ({S['booking_url']})
- Languages: English and Russian website

## Pages
""" + "\n".join(f"- [{en[NAVKEY[p]]}]({url('en', p, True)}): {en[DESC[p]]}" for p in PAGES) + \
"\n\n## Russian\n" + "\n".join(f"- [{ru[NAVKEY[p]]}]({url('ru', p, True)})" for p in PAGES) + "\n"
write("llms.txt", llms)

# owner TODO report
for k, label in (("ga4_id", "Google Analytics 4 ID (site.json: ga4_id) - optional"),
                 ("google_site_verification", "Google Search Console tag (site.json) - optional"),
                 ("bing_site_verification", "Bing Webmaster tag (site.json) - optional"),
                 ("yandex_verification", "Yandex Webmaster tag (site.json) - optional"),
                 ("baidu_site_verification", "Baidu Webmaster tag (site.json) - optional")):
    if not S[k].strip(): MISSING.add(label)
placeholders = [f for f in sorted(os.listdir(os.path.join(ROOT, "assets", "photos")))]
print(f"Built {len(built)} pages (v={V}) for {BASE}")
print("Settings still empty:\n  - " + "\n  - ".join(sorted(MISSING)))
