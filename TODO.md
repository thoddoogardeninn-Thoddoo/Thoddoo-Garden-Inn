# TODO for the owner (Thoddoo Garden Inn)

Fill these in, then run `python3 build.py` and push. Empty settings are simply hidden on the site.

## 1. Settings in `site.json`
- [ ] **WhatsApp number** (`whatsapp`, international format, e.g. +960 7xx xxxx). Until then WhatsApp buttons open WhatsApp without a recipient.
- [ ] **Phone** (`phone`)
- [ ] **Email** (`email`)
- [ ] **Instagram URL** (`instagram`) and **Facebook URL** (`facebook`)
- [ ] **Domain** (`domain`, optional, e.g. www.thoddoogardeninn.com). Then add DNS records (see below).
- [ ] **Google Analytics 4 ID** (`ga4_id`, e.g. G-XXXXXXX, optional). Only loads after a visitor clicks Accept.
- [ ] **Search Console / Bing / Yandex verification codes** (optional)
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

## 3. Photos and video needed (replace the placeholders in `assets/photos/`, same file names)
- [ ] Hero video wide 16:9 (`assets/video/hero-wide.mp4`) + tall 9:16 for phones (`assets/video/hero-tall.mp4`), 10-20 s, no audio
- [ ] Hero posters: `hero-poster-wide.jpg`, `hero-poster-tall.jpg` (a still from each video)
- [ ] Room: `room-deluxe-bed`, `room-deluxe-terrace`, `room-deluxe-bathroom`, `room-deluxe-seating`
- [ ] Garden: `garden-entrance`, `garden-terrace`, `garden-evening`
- [ ] Food: `food-breakfast`, `food-dinner`, `food-fruit`
- [ ] Beach: `beach-bikini`, `beach-sunset`
- [ ] Island: `island-farm`, `island-harbour`, `island-bikes`
- [ ] Trips: `exp-snorkel`, `exp-sandbank`, `exp-fishing`, `exp-dolphin`, `exp-beach-dinner`, `exp-farm`
- [ ] Team: `team-hosts` (the family; only if you are happy to show faces)
- [ ] Social preview image `assets/img/og-default.jpg` (1200×630). A good garden or room photo.

Use only your own photos (not Booking.com's or other guesthouses'), landscape 1600 px or wider (except tall hero).

## 4. Worth fixing (from recent Booking.com reviews)
Two of the 10 newest reviews (Oct-Nov 2026, 4/10) mention cleaning frequency, bathroom limescale, stained linen/towels and a repetitive breakfast. Fixing these protects the 8.9 score that the site shows.
