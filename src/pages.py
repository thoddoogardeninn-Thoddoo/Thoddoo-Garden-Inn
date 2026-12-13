"""Page bodies. Text comes from i18n/*.json, facts from content/*.json and site.json."""
from html import escape
from lib import S, DATA, PHOTOS, IMG, t, a, url, icon, picture, wa_link, MISSING
from components import (page_head, section_head, booking_bar, reviews, score_badge, faq, trip_card,
                        map_block, cta_band, date_fields, select, contact_lines, social_links)

def hero(lang):
    return f"""<section class="hero" aria-labelledby="hero-h">
<div class="hero-media" data-hero>
<picture><source media="(max-width:767px)" type="image/avif" srcset="/assets/img/hero-poster-tall-480.avif 480w, /assets/img/hero-poster-tall-960.avif 960w" sizes="100vw">
<source media="(max-width:767px)" type="image/webp" srcset="/assets/img/hero-poster-tall-480.webp 480w, /assets/img/hero-poster-tall-960.webp 960w" sizes="100vw">
<source type="image/avif" srcset="/assets/img/hero-poster-wide-960.avif 960w, /assets/img/hero-poster-wide-1600.avif 1600w" sizes="100vw">
<source type="image/webp" srcset="/assets/img/hero-poster-wide-960.webp 960w, /assets/img/hero-poster-wide-1600.webp 1600w" sizes="100vw">
<img class="hero-poster" src="/assets/img/hero-poster-wide-1600.jpg" alt="" width="1920" height="1080" fetchpriority="high"></picture>
<video class="hero-video" muted loop playsinline preload="none" aria-label="{a(lang,'hero.video.label')}"
 data-src-wide="/assets/video/hero-wide.mp4" data-src-tall="/assets/video/hero-tall.mp4"
 data-poster-wide="/assets/img/hero-poster-wide-1600.jpg" data-poster-tall="/assets/img/hero-poster-tall-960.jpg"></video>
<div class="hero-shade"></div></div>
<div class="wrap hero-in"><p class="kicker kicker-light">{t(lang,'hero.kicker')}</p>
<h1 id="hero-h">{t(lang,'home.h1')}</h1><p class="hero-sub">{t(lang,'home.sub')}</p>
<div class="btn-row"><a class="btn btn-primary" href="{url(lang,'contact')}">{t(lang,'home.cta1')}</a>
<a class="btn btn-light" href="{url(lang,'rooms')}">{t(lang,'home.cta2')}{icon('arrow')}</a></div></div>
</section>
<div class="wrap bb-wrap">{booking_bar(lang)}</div>"""

def home(lang, crumbs):
    why = "".join(f'<li class="why-item reveal"><span class="why-ic">{icon(ic)}</span><h3>{t(lang,f"why.{n}.t")}</h3><p>{t(lang,f"why.{n}.d")}</p></li>' for ic, n in DATA["why"])
    room = DATA["rooms"][0]
    trips = "".join(trip_card(lang, tr) for tr in DATA["trips"][:3])
    return f"""{hero(lang)}
<section class="sec"><div class="wrap">{section_head(lang,'why.kicker','why.h','why.intro',True)}<ul class="why">{why}</ul></div></section>
<section class="sec sec-cream"><div class="wrap split">
<div class="split-media reveal"><div class="frame frame-arch">{picture(room['photos'][0], lang, '(min-width:900px) 50vw, 100vw')}</div>
<div class="frame frame-small">{picture(room['photos'][1], lang, '(min-width:900px) 20vw, 40vw')}</div></div>
<div class="split-text reveal">{section_head(lang,'rooms.kicker','rooms.h2')}<p>{t(lang,'rooms.teaser')}</p>
<ul class="chips"><li>{icon('users')}{t(lang,'room.guests.v')}</li><li>{icon('bed')}{t(lang,'room.beds.v')}</li><li>{icon('leaf')}{t(lang,'am.garden')}</li><li>{icon('snow')}{t(lang,'am.ac')}</li></ul>
<a class="btn btn-outline" href="{url(lang,'rooms')}">{t(lang,'rooms.all')}{icon('arrow')}</a></div></div></section>
<section class="sec"><div class="wrap rev-grid"><div class="reveal">{score_badge(lang)}</div>
<div class="reveal">{section_head(lang,'rev.kicker','rev.h2','rev.sub')}{reviews(lang)}</div></div></section>
<section class="sec sec-green"><div class="wrap">{section_head(lang,'exp.kicker','exp.h2','exp.teaser',True)}
<div class="trips">{trips}</div><p class="center"><a class="btn btn-light" href="{url(lang,'experiences')}">{t(lang,'exp.all')}{icon('arrow')}</a></p></div></section>
<section class="sec"><div class="wrap split split-rev">
<div class="split-text reveal">{section_head(lang,'isl.kicker','isl.h2')}<p>{t(lang,'isl.teaser')}</p>
<a class="btn btn-outline" href="{url(lang,'island')}">{t(lang,'isl.more')}{icon('arrow')}</a></div>
<div class="split-media reveal"><div class="frame frame-leaf">{picture('island-farm', lang, '(min-width:900px) 50vw, 100vw')}</div>
<div class="frame frame-small">{picture('beach-bikini', lang, '(min-width:900px) 20vw, 40vw')}</div></div></div></section>
<section class="sec sec-cream"><div class="wrap narrow">{section_head(lang,'faq.kicker','faq.h2',None,True)}{faq(lang)}</div></section>
{cta_band(lang)}"""

def rooms(lang, crumbs):
    cards = []
    for r in DATA["rooms"]:
        n = len(r["photos"])
        slides = "".join(f"""<li class="rs-item"><a href="/assets/img/{p}-1600.jpg" data-lb="room-{r['id']}" data-caption="{escape(PHOTOS[p]['alt'][lang], quote=True)}" aria-label="{a(lang,'room.photo.open',n=i+1,total=n)}">{picture(p, lang, '(min-width:900px) 40vw, 90vw' if i == 0 else '(min-width:900px) 15vw, 90vw')}</a></li>""" for i, p in enumerate(r["photos"]))
        am = "".join(f'<li>{icon(ic)}<span>{t(lang,k)}</span></li>' for ic, k in r["amenities"])
        size = t(lang, "room.size.v")
        if not size: MISSING.add("Room size in m2 (i18n: room.size.v)")
        specs = [("bed", "room.beds", t(lang, "room.beds.v")), ("users", "room.guests", t(lang, "room.guests.v")),
                 ("eye", "room.view", t(lang, "room.view.v"))] + ([("ruler", "room.size", size)] if size else [])
        dl = "".join(f'<div>{icon(ic)}<dt>{t(lang,k)}</dt><dd>{v}</dd></div>' for ic, k, v in specs)
        cards.append(f"""<article class="room" id="{r['id']}">
<div class="room-gal" role="group" aria-label="{a(lang,'room.photos')}"><ul class="rs" data-strip>{slides}</ul>
<div class="rs-dots" aria-hidden="true">{'<i></i>'*n}</div></div>
<div class="room-body"><h2>{t(lang,f"room.{r['id']}.t")}</h2><p>{t(lang,f"room.{r['id']}.d")}</p>
<dl class="specs">{dl}</dl><h3>{t(lang,'room.amenities')}</h3><ul class="amen">{am}</ul>
<a class="btn btn-primary" href="{url(lang,'contact')}?room={r['id']}">{t(lang,'room.book')}{icon('arrow')}</a></div></article>""")
    notes = "".join(f"<li>{icon('check')}<span>{t(lang,f'room.note.{i}')}</span></li>" for i in (1, 2, 3, 4))
    fac = "".join(f'<li>{icon(ic)}<span>{t(lang,k)}</span></li>' for ic, k in DATA["facilities"])
    return f"""{page_head(lang,'rooms','rooms.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap">{''.join(cards)}</div></section>
<section class="sec sec-cream"><div class="wrap two-col">
<div class="reveal"><h2>{t(lang,'room.note.h')}</h2><ul class="ticks">{notes}</ul></div>
<div class="reveal"><h2>{t(lang,'fac.h')}</h2><ul class="amen amen-2">{fac}</ul></div></div></section>
{cta_band(lang)}"""

def dining(lang, crumbs):
    dishes = "".join(f"<li>{icon('leaf')}<span>{t(lang,f'dining.l.{i}')}</span></li>" for i in (1, 2, 3, 4))
    return f"""{page_head(lang,'dining','dining.lead',crumbs)}
<section class="sec"><div class="wrap split">
<div class="split-media reveal"><div class="frame frame-arch">{picture('food-breakfast', lang, '(min-width:900px) 50vw, 100vw')}</div>
<div class="frame frame-small">{picture('food-fruit', lang, '(min-width:900px) 20vw, 40vw')}</div></div>
<div class="split-text reveal"><h2>{t(lang,'dining.b.h')}</h2><p>{t(lang,'dining.b.p')}</p>
<h2>{t(lang,'dining.d.h')}</h2><p>{t(lang,'dining.d.p')}</p></div></div></section>
<section class="sec sec-cream"><div class="wrap split split-rev">
<div class="split-text reveal"><h2>{t(lang,'dining.l.h')}</h2><ul class="ticks">{dishes}</ul></div>
<div class="split-media reveal"><div class="frame frame-leaf">{picture('food-dinner', lang, '(min-width:900px) 50vw, 100vw')}</div></div></div></section>
<section class="sec"><div class="wrap two-col">
<div class="card reveal"><span class="why-ic">{icon('heart')}</span><h2>{t(lang,'dining.diet.h')}</h2><p>{t(lang,'dining.diet.p')}</p>
<a class="btn btn-wa btn-sm" href="{wa_link(t(lang,'dining.wa'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'dining.cta')}</a></div>
<div class="card reveal"><span class="why-ic">{icon('coffee')}</span><h2>{t(lang,'dining.kitchen.h')}</h2><p>{t(lang,'dining.kitchen.p')}</p></div></div></section>
{cta_band(lang)}"""

def experiences(lang, crumbs):
    cards = "".join(trip_card(lang, tr, True) for tr in DATA["trips"])
    return f"""{page_head(lang,'experiences','exps.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap"><div class="trips trips-full">{cards}</div>
<p class="note">{icon('sun')}{t(lang,'exp.note')}</p></div></section>
<section class="sec sec-cream"><div class="wrap split">
<div class="split-media reveal"><div class="frame frame-arch">{picture('island-bikes', lang, '(min-width:900px) 50vw, 100vw')}</div></div>
<div class="split-text reveal"><h2>{t(lang,'exps.bike.h')}</h2><p>{t(lang,'exps.bike.p')}</p>
<a class="btn btn-wa" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">{icon('whatsapp')}{t(lang,'cta.wa')}</a></div></div></section>
{cta_band(lang)}"""

def island(lang, crumbs):
    rules = "".join(f"<li>{icon('check')}<span>{t(lang,f'isl.rules.{i}')}</span></li>" for i in range(1, 7))
    pack = "".join(f"<li>{icon('check')}<span>{t(lang,f'isl.pack.{i}')}</span></li>" for i in DATA["pack"])
    lvl = {1: "isl.w.low", 2: "isl.w.low", 3: "isl.w.mid", 4: "isl.w.high"}
    bars = "".join(f'<li class="w{v}"><span class="wbar" aria-hidden="true"></span><span class="wm">{t(lang,f"month.{m}")}</span><span class="sr-only">: {t(lang,lvl[v])}</span></li>' for m, v in enumerate(DATA["weather"], 1))
    see = "".join(f"""<article class="card reveal"><div class="frame">{picture(ph, lang, '(min-width:900px) 33vw, 100vw')}</div><h3>{t(lang,f'isl.see.{k}.t')}</h3><p>{t(lang,f'isl.see.{k}.p')}</p></article>"""
                  for k, ph in (("farm", "island-farm"), ("snorkel", "exp-snorkel"), ("bike", "island-bikes")))
    return f"""{page_head(lang,'island','isl.lead',crumbs)}
<nav class="toc wrap" aria-label="{a(lang,'isl.h1')}"><a href="#getting-here">{t(lang,'isl.get.h')}</a><a href="#customs">{t(lang,'isl.rules.h')}</a><a href="#see">{t(lang,'isl.see.h')}</a><a href="#pack">{t(lang,'isl.pack.h')}</a><a href="#weather">{t(lang,'isl.w.h')}</a><a href="#map">{t(lang,'isl.map.h')}</a></nav>
<section class="sec sec-tight" id="getting-here"><div class="wrap"><h2>{t(lang,'isl.get.h')}</h2><p class="intro">{t(lang,'isl.get.p')}</p>
<div class="two-col"><div class="card reveal"><span class="why-ic">{icon('boat')}</span><h3>{t(lang,'isl.get.speed.t')}</h3><p>{t(lang,'isl.get.speed.p')}</p></div>
<div class="card reveal"><span class="why-ic">{icon('wave')}</span><h3>{t(lang,'isl.get.ferry.t')}</h3><p>{t(lang,'isl.get.ferry.p')}</p></div></div>
<p class="note">{icon('clock')}{t(lang,'isl.get.note')} <a class="textlink" href="{wa_link(t(lang,'form.hello'))}" target="_blank" rel="noopener">WhatsApp</a></p></div></section>
<section class="sec sec-cream" id="customs"><div class="wrap split">
<div class="split-text reveal"><h2>{t(lang,'isl.rules.h')}</h2><ul class="ticks">{rules}</ul></div>
<div class="split-media reveal"><div class="frame frame-arch">{picture('beach-bikini', lang, '(min-width:900px) 50vw, 100vw')}</div></div></div></section>
<section class="sec" id="see"><div class="wrap"><h2>{t(lang,'isl.see.h')}</h2><div class="cards3">{see}</div></div></section>
<section class="sec sec-cream"><div class="wrap two-col">
<div id="pack" class="reveal"><h2>{t(lang,'isl.pack.h')}</h2><ul class="ticks">{pack}</ul></div>
<div id="weather" class="reveal"><h2>{t(lang,'isl.w.h')}</h2><p>{t(lang,'isl.w.p')}</p>
<figure class="wchart"><figcaption>{t(lang,'isl.w.chart')}</figcaption><ol class="weather">{bars}</ol>
<p class="wlegend"><span class="lg w1"></span>{t(lang,'isl.w.low')} <span class="lg w3"></span>{t(lang,'isl.w.mid')} <span class="lg w4"></span>{t(lang,'isl.w.high')}</p>
<p class="small">{t(lang,'isl.w.src')}</p></figure></div></div></section>
<section class="sec" id="map"><div class="wrap"><h2>{t(lang,'isl.map.h')}</h2>{map_block(lang)}</div></section>
{cta_band(lang)}"""

def gallery(lang, crumbs):
    cats = ["rooms", "garden", "food", "beach", "island"]
    btns = f'<button type="button" class="chip-btn" aria-pressed="true" data-filter="all">{t(lang,"gal.all")}</button>' + "".join(
        f'<button type="button" class="chip-btn" aria-pressed="false" data-filter="{c}">{t(lang,"gal."+c)}</button>' for c in cats)
    items = "".join(f"""<li class="g-item" data-cat="{PHOTOS[p]['category']}"><a href="/assets/img/{p}-1600.jpg" data-lb="gallery" data-caption="{escape(PHOTOS[p]['alt'][lang], quote=True)}">{picture(p, lang, '(min-width:1100px) 25vw, (min-width:640px) 33vw, 50vw')}<span class="sr-only">{t(lang,'gal.open')}</span></a></li>""" for p in DATA["gallery_order"])
    return f"""{page_head(lang,'gallery','gal.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap"><div class="filters" role="group" aria-label="{a(lang,'gal.filter')}">{btns}</div>
<ul class="gallery" data-gallery>{items}</ul></div></section>"""

def contact(lang, crumbs):
    rooms_opts = f'<option value="">{t(lang,"form.room.any")}</option>' + "".join(
        f'<option value="{r["id"]}">{t(lang,"room."+r["id"]+".t")}</option>' for r in DATA["rooms"])
    soon = "" if S["whatsapp"].strip() else f'<p class="note small">{icon("whatsapp")}{t(lang,"contact.soon")}</p>'
    booking = f'<li>{icon("star")}<a href="{S["booking_url"]}" target="_blank" rel="noopener">{t(lang,"contact.booking")} · {S["review_score"]}/10</a></li>'
    return f"""{page_head(lang,'contact','contact.lead',crumbs)}
<section class="sec sec-tight"><div class="wrap contact-grid">
<form class="enquiry card" id="enquiry" novalidate data-enquiry>
<h2>{t(lang,'form.h')}</h2>
<div class="field"><label for="f-name">{t(lang,'form.name')}</label><input id="f-name" name="name" autocomplete="name"></div>
{date_fields(lang, 'f', 'form.checkin', 'form.checkout')}
<div class="row2">{select('f-adults', 'adults', t(lang,'form.adults'), range(1, 7), 2)}{select('f-children', 'children', t(lang,'form.children'), range(0, 5), 0)}</div>
<div class="field"><label for="f-room">{t(lang,'form.room')}</label><select id="f-room" name="room">{rooms_opts}</select></div>
<div class="field"><label for="f-msg">{t(lang,'form.message')}</label><textarea id="f-msg" name="message" rows="3"></textarea></div>
<p class="form-err" role="alert" hidden data-form-err>{t(lang,'form.error.dates')}</p>
<button class="btn btn-wa btn-block" type="submit">{icon('whatsapp')}{t(lang,'form.submit')}</button>
<div class="field"><label for="f-preview">{t(lang,'form.preview')}</label><textarea id="f-preview" rows="7" readonly data-preview></textarea></div>
<p class="small">{t(lang,'form.hint')}</p>{soon}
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
<p><button type="button" class="btn btn-outline" data-cookie-settings>{t(lang,'footer.cookies')}</button></p></div></section>"""

def notfound(lang, crumbs):
    return f"""<section class="nf"><div class="wrap narrow center">
<div class="nf-art" aria-hidden="true"><img src="/assets/icons/logo-mark.svg" width="96" height="96" alt=""></div>
<h1>{t(lang,'404.h1')}</h1><p class="lead">{t(lang,'404.p')}</p>
<div class="btn-row center"><a class="btn btn-primary" href="{url(lang,'home')}">{t(lang,'404.home')}</a>
<a class="btn btn-outline" href="{url(lang,'rooms')}">{t(lang,'404.rooms')}</a><a class="btn btn-outline" href="{url(lang,'contact')}">{t(lang,'404.contact')}</a></div>
<p class="small">{t(lang,'404.other')}</p></div></section>"""

BODIES = {"home": home, "rooms": rooms, "dining": dining, "experiences": experiences, "island": island,
          "gallery": gallery, "contact": contact, "privacy": privacy, "404": notfound}
