"""Page bodies. Text comes from i18n/*.json, facts from content/*.json and site.json."""
from html import escape
import json as _json, os as _os
_C = _json.load(open(_os.path.join(_os.path.dirname(__file__), '..', 'content', 'countries.json'), encoding='utf-8'))
COUNTRY_OPTS = {L: ''.join(f'<option value="{escape(en, quote=True)}" data-c="{c}">{escape(nm)}</option>' for c, nm, en in _C[L]) for L in ('en', 'ru')}
from lib import S, DATA, PHOTOS, IMG, t, a, url, icon, picture, wa_link, big, MISSING
from components import (page_head, section_head, booking_bar, reviews, score_badge, faq, trip_card,
                        map_block, cta_band, date_fields, stepper, contact_lines, social_links)


def hero(lang):
    video = ""
    if S.get("hero_video"):   # set to true in site.json once assets/video/hero-wide.mp4 and hero-tall.mp4 exist
        video = (f'<video class="hero-video" muted loop playsinline preload="none" aria-label="{a(lang,"hero.video.label")}" '
                 f'data-src-wide="/assets/video/hero-wide.mp4" data-src-tall="/assets/video/hero-tall.mp4" '
                 f'data-poster-wide="{big("garden-entrance")}" data-poster-tall="{big("garden-entrance")}"></video>')
    return f"""<section class="hero" aria-labelledby="hero-h">
<div class="hero-media" data-hero>{picture('garden-entrance', lang, '(min-width:960px) 55vw, 100vw', cls='hero-poster', eager=True)}{video}<div class="hero-slides" aria-hidden="true">{''.join(f'<div class="hero-slide">{picture(n, lang, "100vw", alt="")}</div>' for n in ('garden-entrance-night','room-welcome'))}</div><div class="hero-slides-d" aria-hidden="true">{''.join(f'<div class="hero-slide-d">{picture(n, lang, "(min-width:960px) 55vw, 1px", alt="")}</div>' for n in ('room-enjoy','room-hearts','beach-aerial','island-palm-avenue'))}</div><div class="hero-shade"></div></div>
<div class="hero-inset" aria-hidden="true">{picture('beach-footprints', lang, '(min-width:960px) 18vw, 40vw', alt='')}</div>
<div class="hero-in"><p class="kicker">{t(lang,'hero.kicker')}</p>
<h1 id="hero-h">{t(lang,'home.h1')}</h1><p class="hero-sub">{t(lang,'home.sub')}</p>
<div class="btn-row"><a class="btn btn-primary" href="{url(lang,'contact')}">{t(lang,'home.cta1')}</a>
<a class="btn btn-text" href="{url(lang,'rooms')}">{t(lang,'home.cta2')}{icon('arrow')}</a></div>
<p class="hero-score"><b>{S['review_score']}</b><span>{t(lang,'score.word')} · {t(lang,'score.based')}</span></p></div>
</section>
<div class="wrap bb-wrap">{booking_bar(lang)}</div>"""


def strip(lang, names):
    items = "".join(f'<li><div class="frame">{picture(n, lang, "(min-width:960px) 25vw, 78vw")}</div></li>' for n in names)
    return f'<div class="strip"><ul>{items}</ul><p class="strip-link"><a class="btn btn-text" href="{url(lang,"gallery")}">{t(lang,"strip.more")}{icon("arrow")}</a></p></div>'


def home(lang, crumbs):
    why_ph = {1: "garden-hibiscus", 2: "room-twin-welcome", 3: "food-local-feast", 4: "beach-palm-walk", 5: "room-double-swans-welcome", 6: "beach-speed-launch"}
    why = "".join(f'<li class="why-item reveal"><div class="why-ph">{picture(why_ph[n], lang, "(min-width:1080px) 380px, (min-width:720px) 45vw, 100vw")}<span class="why-ic">{icon(ic)}</span></div>'
                  f'<div class="why-body"><h3>{t(lang,f"why.{n}.t")}</h3><p>{t(lang,f"why.{n}.d")}</p></div></li>'
                  for k, (ic, n) in enumerate(DATA["why"], 1))
    trips = "".join(trip_card(lang, tr) for tr in DATA["trips"][:3])
    return f"""{hero(lang)}
<section class="sec sec-intro"><div class="wrap">{section_head(lang,'why.kicker','why.h','why.intro',True)}<ul class="why">{why}</ul></div></section>
<section class="sec sec-sand"><div class="wrap split">
<div class="split-media reveal"><div class="frame frame-arch">{picture('room-garden-view', lang, '(min-width:960px) 45vw, 100vw')}</div>
<div class="frame frame-small">{picture('room-twin-welcome-2', lang, '(min-width:960px) 18vw, 40vw')}</div></div>
<div class="split-text reveal">{section_head(lang,'rooms.kicker','rooms.h2')}<p>{t(lang,'rooms.teaser')}</p>
<ul class="facts facts-tiles"><li><span class="ft-ic">{icon('users')}</span><span>{t(lang,'room.guests.v')}</span></li><li><span class="ft-ic">{icon('bed')}</span><span>{t(lang,'room.beds.v')}</span></li><li><span class="ft-ic">{icon('leaf')}</span><span>{t(lang,'am.garden')}</span></li><li><span class="ft-ic">{icon('snow')}</span><span>{t(lang,'am.ac')}</span></li></ul>
<div class="btn-row"><a class="btn btn-primary" href="{url(lang,'contact')}?room=deluxe">{t(lang,'room.book')}{icon('arrow')}</a><a class="btn btn-outline" href="{url(lang,'rooms')}">{t(lang,'rooms.all')}</a></div></div></div></section>
{strip(lang, ['garden-terrace-umbrella','room-petals','island-fish-school','beach-palm-shadows','room-twin-swans','island-jetski-aerial','guests-juice-terrace','beach-dinner-sunset'])}
<section class="sec sec-dark sec-reviews"><div class="wrap rev-grid"><div class="reveal">{score_badge(lang)}</div>
<div class="reveal">{section_head(lang,'rev.kicker','rev.h2','rev.sub')}{reviews(lang)}</div></div></section>
<section class="sec"><div class="wrap">{section_head(lang,'exp.kicker','exp.h2','exp.teaser',True)}
<div class="trips">{trips}</div><p class="center"><a class="btn btn-outline" href="{url(lang,'experiences')}">{t(lang,'exp.all')}{icon('arrow')}</a></p></div></section>
<section class="sec sec-sand"><div class="wrap split split-rev">
<div class="split-text reveal">{section_head(lang,'isl.kicker','isl.h2')}<p>{t(lang,'isl.teaser')}</p>
<a class="btn btn-outline" href="{url(lang,'island')}">{t(lang,'isl.more')}{icon('arrow')}</a></div>
<div class="split-media reveal"><div class="frame frame-arch">{picture('beach-aerial-curve', lang, '(min-width:960px) 45vw, 100vw')}</div>
<div class="frame frame-small">{picture('beach-two-palms-reef', lang, '(min-width:960px) 18vw, 40vw')}</div></div></div></section>
<section class="sec" id="find-us"><div class="wrap split">
<div class="split-text reveal">{section_head(lang,'home.find.kicker','home.find.h2')}<p>{t(lang,'home.find.p')}</p><p class="addr">{icon('pin')}<span>{t(lang,'footer.address')}</span></p></div>
<div class="reveal">{map_block(lang)}</div></div></section>
<section class="sec sec-sand"><div class="wrap narrow">{section_head(lang,'faq.kicker','faq.h2',None,True)}{faq(lang)}</div></section>
{cta_band(lang, 'beach-aerial-palms')}"""


def rooms(lang, crumbs):
    cards = []
    for r in DATA["rooms"]:
        n = len(r["photos"])
        slides = "".join(f"""<li class="rs-item"><a href="{big(p)}" data-lb="room-{r['id']}" data-caption="{escape(PHOTOS[p]['alt'][lang], quote=True)}" aria-label="{a(lang,'room.photo.open',n=i+1,total=n)}">{picture(p, lang, '(min-width:960px) 55vw, 92vw')}</a></li>""" for i, p in enumerate(r["photos"]))
        am = "".join(f'<li>{icon(ic)}<span>{t(lang,k)}</span></li>' for ic, k in r["amenities"])
        size = t(lang, "room.size.v")
        if not size: MISSING.add("Room size in m2 (i18n: room.size.v)")
        specs = [("bed", "room.beds", t(lang, "room.beds.v")), ("users", "room.guests", t(lang, "room.guests.v")),
                 ("eye", "room.view", t(lang, "room.view.v"))] + ([("ruler", "room.size", size)] if size else [])
        dl = "".join(f'<div>{icon(ic)}<dt>{t(lang,k)}</dt><dd>{v}</dd></div>' for ic, k, v in specs)
        cards.append(f"""<article class="room" id="{r['id']}">
<div class="room-gal" role="group" aria-label="{a(lang,'room.photos')}"><ul class="rs" data-strip>{slides}</ul>
<div class="rs-dots" aria-hidden="true">{'<i></i>'*n}</div><p class="rs-hint">{t(lang,'room.swipe', n=n)}</p></div>
<div class="room-body"><p class="kicker">{t(lang,'room.kicker')}</p><h2>{t(lang,f"room.{r['id']}.t")}</h2><p>{t(lang,f"room.{r['id']}.d")}</p>
<dl class="specs">{dl}</dl>
<a class="btn btn-primary" href="{url(lang,'contact')}?room={r['id']}">{t(lang,'room.book')}{icon('arrow')}</a></div>
<div class="room-amen"><h3>{t(lang,'room.amenities')}</h3><ul class="amen">{am}</ul></div></article>""")
    notes = "".join(f"<li>{icon('check')}<span>{t(lang,f'room.note.{i}')}</span></li>" for i in (1, 2, 3, 4))
    fac = "".join(f'<li>{icon(ic)}<span>{t(lang,k)}</span></li>' for ic, k in DATA["facilities"])
    welcome = "".join(f'<div class="frame">{picture(p, lang, "(min-width:960px) 30vw, 50vw")}</div>' for p in ("room-enjoy", "room-welcome", "room-twin-swans"))
    return f"""{page_head(lang,'rooms','rooms.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap">{''.join(cards)}</div></section>
<section class="sec sec-sand"><div class="wrap">{section_head(lang,'welcome.kicker','welcome.h','welcome.p',True)}<div class="trio reveal">{welcome}</div></div></section>
<section class="sec"><div class="wrap two-col">
<div class="reveal"><h2>{t(lang,'room.note.h')}</h2><ul class="ticks">{notes}</ul></div>
<div class="reveal"><h2>{t(lang,'fac.h')}</h2><ul class="amen amen-2">{fac}</ul></div></div></section>
{cta_band(lang, 'beach-aerial-palms')}"""


def dining(lang, crumbs):
    dishes = "".join(f"<li>{icon('leaf')}<span>{t(lang,f'dining.l.{i}')}</span></li>" for i in (1, 2, 3, 4))
    return f"""{page_head(lang,'dining','dining.lead',crumbs)}
<section class="sec"><div class="wrap split">
<div class="split-media reveal"><div class="frame frame-arch">{picture('guests-fruit-coconuts', lang, '(min-width:960px) 45vw, 100vw')}</div>
<div class="frame frame-small">{picture('food-maldivian-platter', lang, '(min-width:960px) 18vw, 40vw')}</div></div>
<div class="split-text reveal"><p class="kicker">{t(lang,'dining.b.k')}</p><h2>{t(lang,'dining.b.h')}</h2><p>{t(lang,'dining.b.p')}</p>
<p class="kicker kicker-gap">{t(lang,'dining.d.k')}</p><h2>{t(lang,'dining.d.h')}</h2><p>{t(lang,'dining.d.p')}</p></div></div></section>
<section class="sec sec-sand"><div class="wrap split split-rev">
<div class="split-text reveal"><h2>{t(lang,'dining.l.h')}</h2><ul class="ticks">{dishes}</ul></div>
<div class="split-media reveal"><div class="frame frame-arch">{picture('guests-evening-dinner', lang, '(min-width:960px) 45vw, 100vw')}</div>
<div class="frame frame-small">{picture('food-local-feast', lang, '(min-width:960px) 18vw, 40vw')}</div></div></div></section>
<section class="sec"><div class="wrap two-col">
<div class="card reveal"><span class="why-ic">{icon('heart')}</span><h2>{t(lang,'dining.diet.h')}</h2><p>{t(lang,'dining.diet.p')}</p>
<a class="btn btn-outline btn-sm" href="{wa_link(t(lang,'dining.wa'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'dining.cta')}</a></div>
<div class="card reveal"><span class="why-ic">{icon('coffee')}</span><h2>{t(lang,'dining.kitchen.h')}</h2><p>{t(lang,'dining.kitchen.p')}</p></div></div></section>
{cta_band(lang, 'beach-two-palms-reef')}"""


def experiences(lang, crumbs):
    cards = "".join(trip_card(lang, tr, True) for tr in DATA["trips"])
    sea = "".join(f'<div class="frame">{picture(p, lang, "(min-width:960px) 25vw, 50vw")}</div>' for p in ("island-fish-school", "island-reef-sharks", "island-heron", "island-manta"))
    return f"""{page_head(lang,'experiences','exps.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap"><div class="trips trips-full">{cards}</div>
<p class="note">{icon('sun')}<span>{t(lang,'exp.note')}</span></p></div></section>
<section class="sec sec-dark"><div class="wrap">{section_head(lang,'sea.kicker','sea.h','sea.p',True)}<div class="quad reveal">{sea}</div></div></section>
<section class="sec sec-sand"><div class="wrap split">
<div class="split-media solo reveal"><div class="frame frame-arch">{picture('beach-palm-walk', lang, '(min-width:960px) 45vw, 100vw')}</div></div>
<div class="split-text reveal"><h2>{t(lang,'exps.bike.h')}</h2><p>{t(lang,'exps.bike.p')}</p>
<a class="btn btn-primary" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'cta.wa')}</a></div></div></section>
{cta_band(lang, 'beach-two-palms-reef')}"""


def island(lang, crumbs):
    rules = "".join(f"<li>{icon('check')}<span>{t(lang,f'isl.rules.{i}')}</span></li>" for i in range(1, 7))
    pack = "".join(f"<li>{icon('check')}<span>{t(lang,f'isl.pack.{i}')}</span></li>" for i in DATA["pack"])
    lvl = {1: "isl.w.low", 2: "isl.w.low", 3: "isl.w.mid", 4: "isl.w.high"}
    bars = "".join(f'<li class="w{v}"><span class="wbar" aria-hidden="true"></span><span class="wm">{t(lang,f"month.{m}")}</span><span class="sr-only">: {t(lang,lvl[v])}</span></li>' for m, v in enumerate(DATA["weather"], 1))
    see = "".join(f"""<article class="card card-photo reveal"><div class="frame">{picture(ph, lang, '(min-width:960px) 33vw, 100vw')}</div><div class="card-body"><h3>{t(lang,f'isl.see.{k}.t')}</h3><p>{t(lang,f'isl.see.{k}.p')}</p></div></article>"""
                  for k, ph in (("farm", "island-farms-aerial"), ("snorkel", "island-turtle"), ("bike", "beach-aerial-palms")))
    def _tr(k, ph, ic):
        rows = "".join(f'<div><dt>{t(lang,"isl.get.k."+f)}</dt><dd>{t(lang,f"isl.get.{k}.{f}")}</dd></div>' for f in ("time","from","when","book"))
        return (f'<article class="transfer reveal"><div class="frame tr-photo">{picture(ph, lang, "(min-width:960px) 560px, 100vw")}'
                f'<span class="tr-tag">{icon(ic)}{t(lang,f"isl.get.{k}.tag")}</span></div>'
                f'<div class="tr-body"><h3>{t(lang,f"isl.get.{k}.t")}</h3><p>{t(lang,f"isl.get.{k}.p")}</p><dl class="tr-facts">{rows}</dl>'
                f'<a class="btn btn-outline" href="{wa_link(t(lang,"isl.get.ask")+": "+t(lang,f"isl.get.{k}.t"))}" target="_blank" rel="noopener">{icon("whatsapp")}{t(lang,"isl.get.ask")}</a></div></article>')
    transfers = _tr("sea", "transfer-seaplane", "plane") + _tr("speed", "beach-speed-launch", "boat")
    return f"""{page_head(lang,'island','isl.lead',crumbs)}
<nav class="toc wrap" aria-label="{a(lang,'isl.toc')}"><a href="#getting-here">{t(lang,'isl.get.h')}</a><a href="#customs">{t(lang,'isl.rules.h')}</a><a href="#see">{t(lang,'isl.see.h')}</a><a href="#pack">{t(lang,'isl.pack.h')}</a><a href="#weather">{t(lang,'isl.w.h')}</a><a href="#map">{t(lang,'isl.map.h')}</a></nav>
<section class="sec sec-tight" id="getting-here"><div class="wrap"><div class="sec-head"><h2>{t(lang,'isl.get.h')}</h2><p class="intro">{t(lang,'isl.get.p')}</p></div>
<div class="transfers">{transfers}</div>
<p class="note">{icon('clock')}<span>{t(lang,'isl.get.note')} <a class="textlink" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">WhatsApp</a></span></p></div></section>
<section class="sec sec-sand" id="customs"><div class="wrap split">
<div class="split-text reveal"><h2>{t(lang,'isl.rules.h')}</h2><ul class="ticks">{rules}</ul></div>
<div class="split-media solo reveal"><div class="frame frame-arch">{picture('beach-aerial-curve', lang, '(min-width:960px) 45vw, 100vw')}</div></div></div></section>
<section class="sec" id="see"><div class="wrap"><div class="sec-head"><h2>{t(lang,'isl.see.h')}</h2></div><div class="cards3">{see}</div></div></section>
<section class="sec sec-sand"><div class="wrap two-col">
<div id="pack" class="reveal"><h2>{t(lang,'isl.pack.h')}</h2><ul class="ticks">{pack}</ul></div>
<div id="weather" class="reveal"><h2>{t(lang,'isl.w.h')}</h2><p>{t(lang,'isl.w.p')}</p>
<figure class="wchart"><figcaption>{t(lang,'isl.w.chart')}</figcaption><ol class="weather">{bars}</ol>
<p class="wlegend"><span class="lg w1"></span>{t(lang,'isl.w.low')} <span class="lg w3"></span>{t(lang,'isl.w.mid')} <span class="lg w4"></span>{t(lang,'isl.w.high')}</p>
<p class="small">{t(lang,'isl.w.src')}</p></figure></div></div></section>
<section class="sec" id="map"><div class="wrap"><div class="sec-head"><h2>{t(lang,'isl.map.h')}</h2></div>{map_block(lang)}</div></section>
{cta_band(lang, 'beach-two-palms-reef')}"""


def credits(lang):
    """Attribution for photos used under a Creative Commons licence (required by the licence)."""
    lic_url = {"CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/"}
    rows = "".join(f'<li><b>{escape(PHOTOS[p]["alt"][lang])}</b> · {t(lang,"credits.by")} {escape(PHOTOS[p]["author"])} · '
                   f'<a href="{PHOTOS[p]["source_url"]}" target="_blank" rel="noopener">Wikimedia Commons</a> · '
                   f'<a href="{lic_url.get(PHOTOS[p]["license"], "https://creativecommons.org/licenses/")}" target="_blank" rel="noopener">{PHOTOS[p]["license"]}</a></li>'
                   for p in DATA["gallery_order"] if PHOTOS[p].get("license"))
    return f"""<section class="sec sec-tight credits" id="credits"><div class="wrap"><h2 class="credits-h">{t(lang,'credits.h')}</h2>
<p class="small">{t(lang,'credits.p')}</p><ul class="credits-list small">{rows}</ul></div></section>"""


def gallery(lang, crumbs):
    cats = [c for c in ["rooms", "garden", "food", "beach", "island", "guests"] if any(PHOTOS[p]["category"] == c for p in DATA["gallery_order"])]
    btns = f'<button type="button" class="chip-btn" aria-pressed="true" data-filter="all">{t(lang,"gal.all")}</button>' + "".join(
        f'<button type="button" class="chip-btn" aria-pressed="false" data-filter="{c}">{t(lang,"gal."+c)}</button>' for c in cats)
    items = "".join(f"""<li class="g-item" data-cat="{PHOTOS[p]['category']}"><a href="{big(p)}" data-lb="gallery" data-caption="{escape(PHOTOS[p]['alt'][lang], quote=True)}">{picture(p, lang, '(min-width:1100px) 25vw, (min-width:640px) 33vw, 50vw')}<span class="sr-only">{t(lang,'gal.open')}</span></a></li>""" for p in DATA["gallery_order"])
    return f"""{page_head(lang,'gallery','gal.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap"><div class="filters" role="group" aria-label="{a(lang,'gal.filter')}">{btns}</div>
<ul class="gallery" data-gallery>{items}</ul></div></section>"""


def contact(lang, crumbs):
    rooms_opts = f'<option value="">{t(lang,"form.room.any")}</option>' + "".join(
        f'<option value="{r["id"]}">{t(lang,"room."+r["id"]+".t")}</option>' for r in DATA["rooms"])
    soon = "" if S["whatsapp"].strip() else f'<p class="note small">{icon("whatsapp")}<span>{t(lang,"contact.soon")}</span></p>'
    booking = f'<li>{icon("star")}<a href="{S["booking_url"]}" target="_blank" rel="noopener">{t(lang,"contact.booking")} · {S["review_score"]}/10</a></li>'
    return f"""{page_head(lang,'contact','contact.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap contact-grid">
<form class="enquiry card" id="enquiry" novalidate data-enquiry>
<h2>{t(lang,'form.h')}</h2>
<div class="field"><label for="f-name">{t(lang,'form.name')}</label><div class="name-row"><select id="f-title" name="title" autocomplete="honorific-prefix" aria-label="{a(lang,'form.title')}"><option value="">{t(lang,'form.title.ph')}</option>{''.join(f'<option>{x}</option>' for x in t(lang,'form.titles').split('|'))}</select><input id="f-name" name="name" autocomplete="name"></div></div>
<div class="field"><label for="f-country">{t(lang,'form.country')}</label><select id="f-country" name="country" autocomplete="country" data-country><option value="">{t(lang,'form.country.ph')}</option>{COUNTRY_OPTS[lang]}</select></div>
{date_fields(lang, 'f', 'form.checkin', 'form.checkout')}
<div class="row2">{stepper(lang,'f-adults', 'adults', t(lang,'form.adults'), 1, 15, 1)}{stepper(lang,'f-children', 'children', t(lang,'form.children'), 0, 8, 0)}</div>
<div class="field"><label for="f-room">{t(lang,'form.room')}</label><select id="f-room" name="room">{rooms_opts}</select></div>
<div class="field"><label for="f-msg">{t(lang,'form.message')}</label><textarea id="f-msg" name="message" rows="3"></textarea></div>
<p class="form-err" role="alert" hidden data-form-err>{t(lang,'form.error.dates')}</p>
<button class="btn btn-primary btn-block" type="submit">{icon('whatsapp')}{t(lang,'form.submit')}</button>
{soon}
</form>
<aside class="contact-side">
<div class="card"><h2>{t(lang,'contact.direct.h')}</h2><ul class="ft-contact">{contact_lines(lang)}{booking}</ul>{social_links(lang, 'social social-dark')}
<p class="small">{t(lang,'contact.hours')}</p></div>
<div class="card"><h2>{t(lang,'map.h')}</h2>{map_block(lang)}</div></aside>
</div></section>"""


def privacy(lang, crumbs):
    secs = "".join(f"<h2>{t(lang,f'priv.{i}.h')}</h2><p>{t(lang,f'priv.{i}.p')}</p>" for i in range(1, 9))
    return f"""{page_head(lang,'privacy','priv.updated',crumbs)}
<section class="sec sec-tight"><div class="wrap narrow prose">{secs}
<p><button type="button" class="btn btn-outline" data-cookie-settings>{t(lang,'footer.cookies')}</button></p></div></section>
"""


def notfound(lang, crumbs):
    return f"""<section class="nf"><div class="wrap narrow center">
<div class="nf-art frame frame-arch">{picture('beach-palm-walk', lang, '240px', alt='')}</div>
<p class="kicker">404</p><h1>{t(lang,'404.h1')}</h1><p class="lead">{t(lang,'404.p')}</p>
<div class="btn-row center"><a class="btn btn-primary" href="{url(lang,'home')}">{t(lang,'404.home')}</a>
<a class="btn btn-outline" href="{url(lang,'rooms')}">{t(lang,'404.rooms')}</a><a class="btn btn-outline" href="{url(lang,'contact')}">{t(lang,'404.contact')}</a></div>
<p class="small">{t(lang,'404.other')}</p></div></section>"""


BODIES = {"home": home, "rooms": rooms, "dining": dining, "experiences": experiences, "island": island,
          "gallery": gallery, "contact": contact, "privacy": privacy, "404": notfound}
