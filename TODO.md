# TODO for the owner (Thoddoo Garden Inn)

Fill these in, then run `python3 build.py` and push. Empty settings are simply hidden on the site.

## 1. Settings in `site.json`
- [x] **WhatsApp number** (`whatsapp`, international format, e.g. +960 7xx xxxx). Until then WhatsApp buttons open WhatsApp without a recipient. — done: +960 722 4888
- [ ] **Phone** (`phone`)
- [ ] **Email** (`email`)
- [x] **Instagram URL** (`instagram`) and **Facebook URL** (`facebook`) — done
- [ ] **Domain** (`domain`, optional, e.g. www.thoddoogardeninn.com). Then add DNS records (see below).
- [ ] **Google Analytics 4 ID** (`ga4_id`, e.g. G-XXXXXXX, optional). Only loads after a visitor clicks Accept.
- [ ] **Search Console / Bing / Yandex / Baidu verification codes**: step-by-step guide in SEARCH-ENGINES.md
- [ ] **Direct-booking offer** for the popup (`direct_offer`, e.g. "a free welcome drink"). Leave empty for no offer line.

## 2. Facts to confirm (see `content/facts.md` for sources)
- [ ] **Walking time to the bikini beach.** Booking.com says 8 min to "Thoddoo Beach". Tripadvisor says 14 min to "Bikini Beach". Guests wrote "about 10 minutes" and "20 min". The site shows **8 min** (`walk_minutes_to_bikini_beach`). Please walk it and correct.
- [ ] **Map pin** 4.438233, 72.959344 (from Booking.com). Check it on Google Maps.
- [ ] **Number of rooms and layouts.** Booking lists only "Deluxe Triple Room". A guest mentions 4 rooms. Add more room types if you have them (`content/data.json` + i18n `room.*`).
- [ ] **Room size in m²** (`room.size.v` in both i18n files)
- [ ] **Is breakfast included in the rate?** Dinner price? A few typical dishes?
- [ ] **Extra bed prices** (Booking: US$10 child 3-15, US$15 age 16+ per night; not shown on the site, only "extra charge").
- [ ] **Experiences.** Booking.com confirms snorkelling, fishing, diving, bike/walking tours, culture tour, themed dinners. **Sandbank trip, dolphin trip and beach dinner are not on Booking.com.** Confirm you offer them, plus duration and price for each (the site shows "Ask us").
- [ ] **Speedboat / ferry.** Times on the island page are "reported" figures (speedboat ~75 min, ferry up to ~4 h, speedboats "not on Fridays"). Confirm or correct.
- [ ] **Price range** for Google (e.g. "$$" or "US$60-90"), to add to the structured data.
- [ ] **Languages spoken.** Booking says English. Do you also speak Russian or another language? It's a selling point.

## 3. Photos and video
The site now uses **41 of the 45 photos from the property's Booking.com gallery** (list with source IDs in `content/photos.json`).
- [ ] **Confirm you own these photos** and may use them on your own site (they were uploaded to Booking.com by the property).
- [ ] **Guest photos** (`guests-*`, 9 photos, shown last in the gallery and on the dining page): confirm the guests agreed to appear online, or tell me which to remove.
- [ ] 4 Booking.com photos showing **children's faces** were left out on purpose. Send them only with the parents' permission.
- [ ] `island-palm-path` is small on Booking.com (391×900). Send a sharper copy if you have one.
- [ ] **Hero video (optional, recommended):** wide 16:9 `assets/video/hero-wide.mp4` + tall 9:16 `assets/video/hero-tall.mp4`, 10-20 s, no audio, plus posters `hero-poster-wide.jpg` / `hero-poster-tall.jpg` in `assets/photos/`. Then set `"hero_video": true` in `site.json`. Until then the home page opens with the garden-terrace photo.
- [ ] Larger originals (1600 px+) of any photo would make the site sharper on big screens. Booking.com only serves up to 1280 px.
- [ ] Missing subjects: breakfast plate, the bikini beach, a sunset, the farms, your team (only if happy to show faces).

- [ ] Island photos: the site now uses only your own photos (Booking.com). The free internet photos of Thoddoo were removed (they carried watermarks). Please send your own sharp photos of the palm avenue, the farms, the harbour and the bikini beach; the palm avenue photo we have is small (391 px wide).

- [x] Beach dinner photo received and added. Please confirm the couple in it agreed to appear on the website.

## 4. Worth fixing (from recent Booking.com reviews)
Two of the 10 newest reviews (Oct-Nov 2026, 4/10) mention cleaning frequency, bathroom limescale, stained linen/towels and a repetitive breakfast. Fixing these protects the 8.9 score that the site shows.
