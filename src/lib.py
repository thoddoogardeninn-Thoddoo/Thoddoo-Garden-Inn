"""Shared helpers: settings, translations, URLs, icons, responsive pictures."""
import json, os, re
from html import escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p): return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
S = load("site.json")
TR = {"en": load("i18n/en.json"), "ru": load("i18n/ru.json")}
DATA = load("content/data.json")
PHOTOS = {p["id"]: p for p in load("content/photos.json")["photos"]}
IMG = load("assets/img/manifest.json")
# With a custom domain the site sits at the domain root. Without one, a GitHub "project" repo is served from
# https://<user>.github.io/<repo>/ so every root-relative URL gets BASE_PATH in front (see build.py: prefix()).
BASE_PATH = "" if S["domain"].strip() else S.get("base_path", "").strip().rstrip("/")
BASE = ("https://" + S["domain"].strip().replace("https://", "").strip("/")) if S["domain"].strip() else S["github_pages_url"].rstrip("/") + BASE_PATH
LANGS = ("en", "ru")
PAGES = {  # id: (path, title key)
    "home": ("", "home.title"), "rooms": ("rooms/", "rooms.title"), "dining": ("dining/", "dining.title"),
    "experiences": ("experiences/", "exps.title"), "island": ("island/", "isl.title"), "gallery": ("gallery/", "gal.title"),
    "contact": ("contact/", "contact.title"), "privacy": ("privacy/", "priv.title")}
NAV = ["home", "rooms", "dining", "experiences", "island", "gallery", "contact"]
DESC = {"home": "home.desc", "rooms": "rooms.desc", "dining": "dining.desc", "experiences": "exps.desc", "island": "isl.desc",
        "gallery": "gal.desc", "contact": "contact.desc", "privacy": "priv.desc"}
H1 = {"home": "home.h1", "rooms": "rooms.h1", "dining": "dining.h1", "experiences": "exps.h1", "island": "isl.h1",
      "gallery": "gal.h1", "contact": "contact.h1", "privacy": "priv.h1"}
NAVKEY = {"home": "nav.home", "rooms": "nav.rooms", "dining": "nav.dining", "experiences": "nav.experiences",
          "island": "nav.island", "gallery": "nav.gallery", "contact": "nav.contact", "privacy": "footer.privacy"}
MISSING = set()   # settings the owner still has to fill in (reported by build.py)
def t(lang, key, **kw):
    v = TR[lang][key]
    vals = {"walk": S["walk_minutes_to_bikini_beach"], "count": S["review_count"], "offer": S["direct_offer"]}
    vals.update(kw)
    for k, x in vals.items(): v = v.replace("{" + k + "}", str(x))
    return v
def a(lang, key, **kw): return escape(t(lang, key, **kw), quote=True)   # attribute-safe
def url(lang, page, absolute=False):
    path = ("/ru/" if lang == "ru" else "/") + PAGES[page][0]
    return BASE + path if absolute else path
def icon(name, cls=""):
    return f'<svg class="i i-{name} {cls}" aria-hidden="true" focusable="false"><use href="/assets/icons/sprite.svg#i-{name}"/></svg>'
def wa_link(text=""):
    num = re.sub(r"\D", "", S["whatsapp"])
    if not num: MISSING.add("WhatsApp number (site.json: whatsapp)")
    from urllib.parse import quote
    return (f"https://wa.me/{num}" if num else "https://wa.me/") + (("?text=" + quote(text)) if text else "")
def picture(name, lang, sizes="(min-width:900px) 33vw, 100vw", cls="", eager=False, alt=None, media_tall=None, mobile=None, mobile_sizes="100vw", bp=959):
    """Responsive <picture>: AVIF + WebP + JPG, lazy unless eager."""
    m = IMG[name]; widths = [w for w in (480, 960, 1280, 1920) if os.path.exists(f"{ROOT}/assets/img/{name}-{w}.jpg")]
    def ss(ext, n=name, ws=None): return ", ".join(f"/assets/img/{n}-{w}.{ext} {w}w" for w in (ws or widths))
    alt_t = escape(alt if alt is not None else PHOTOS[name]["alt"][lang], quote=True)
    mid = widths[min(1, len(widths) - 1)]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    art = ""
    if mobile:   # art direction: a different photo that suits a phone screen better
        mw = [w for w in (480, 960, 1280, 1920) if os.path.exists(f"{ROOT}/assets/img/{mobile}-{w}.jpg")]
        art = "".join(f'<source media="(max-width:{bp}px)" type="image/{e}" srcset="{ss(x, mobile, mw)}" sizes="{mobile_sizes}">' for e, x in (("avif", "avif"), ("webp", "webp"), ("jpeg", "jpg")))
    return (f'<picture>{art}<source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img{c} src="/assets/img/{name}-{mid}.jpg" srcset="{ss("jpg")}" sizes="{sizes}" alt="{alt_t}" width="{m["w"]}" height="{m["h"]}" {load}></picture>')
def big(name):
    """Largest JPG made for a photo (for lightbox links)."""
    for w in (1920, 1280, 960, 480):
        if os.path.exists(f"{ROOT}/assets/img/{name}-{w}.jpg"): return f"/assets/img/{name}-{w}.jpg"
def sub(s, lang):
    """{{key}} -> translation (raw), {{a:key}} -> attribute-safe translation."""
    return re.sub(r"\{\{(a:)?([\w.\-]+)\}\}", lambda m: (a if m.group(1) else t)(lang, m.group(2)), s)
