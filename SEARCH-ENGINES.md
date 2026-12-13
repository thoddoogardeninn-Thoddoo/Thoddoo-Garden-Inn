# Getting Thoddoo Garden Inn found on search engines

Site address today: https://thoddoogardeninn-thoddoo.github.io/Thoddoo-Garden-Inn/
Sitemap: https://thoddoogardeninn-thoddoo.github.io/Thoddoo-Garden-Inn/sitemap.xml

Already built into the site:
- a unique title and description on every page, in English and Russian
- English/Russian language links (hreflang)
- structured data for Google (Hotel, FAQ, breadcrumbs, photos, map)
- a sitemap with every page and photo
- social preview images
- a key file for IndexNow (Bing/Yandex instant indexing)

Lighthouse (Google's quality test) scores accessibility, best practices and SEO at 100 out of 100.

## 0. Most important: your own domain

Search engines rank a site on its own domain (for example `thoddoogardeninn.com`) much better than one in a sub-folder of github.io. In a sub-folder, `robots.txt` is also ignored.

1. Buy the domain (Cloudflare Registrar, Namecheap or similar; about 10 USD a year).
2. In `site.json`, set `"domain": "www.thoddoogardeninn.com"` and `"base_path": ""`, then run `python3 build.py`. This writes the `CNAME` file and every link.
3. In Cloudflare DNS, add these records, all "DNS only" (grey cloud):

| Type | Name | Content |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | thoddoogardeninn-thoddoo.github.io |

4. In GitHub, go to Settings → Pages → Custom domain, enter the domain, then tick "Enforce HTTPS".

Do this **before** registering with the search engines below. Otherwise you register the github.io address and have to do it again.

## 1. Google Search Console (most traffic)

1. Go to https://search.google.com/search-console, then Add property → **URL prefix** → paste the site address.
2. Choose the **HTML tag** method and copy only the code inside `content="…"`.
3. Put it in `site.json` → `"google_site_verification"`, rebuild, push, wait a minute, then click **Verify**.
4. Go to Sitemaps → enter `sitemap.xml` → Submit.
5. In URL inspection, check the home page and `/ru/`, then click **Request indexing**.

## 2. Google Business Profile (Google Maps; the biggest boost for "guesthouse Thoddoo")

1. Go to https://business.google.com and add the business with the same name, address and WhatsApp number as on the website.
2. Category: **Guest house**. Website: the site address. Add 10 or more of your own photos.
3. Ask happy guests to leave a Google review. Reply to every review.

## 3. Bing Webmaster Tools (Bing, Yahoo, DuckDuckGo, ChatGPT search)

1. Go to https://www.bing.com/webmasters and choose **Import from Google Search Console**. This is the easiest way.
2. If you don't use the import, put the `msvalidate.01` code in `site.json` → `"bing_site_verification"`.
3. Submit `sitemap.xml`.

## 4. Yandex Webmaster (important for Russian guests)

1. Go to https://webmaster.yandex.com → Add site → **Meta tag**, then copy the code into `site.json` → `"yandex_verification"`.
2. Submit `sitemap.xml` under Indexing → Sitemap files.
3. Set the region to Maldives under Site information → Regionality.
4. Add the guesthouse to **Yandex Business** (https://business.yandex.com) so it appears on Yandex Maps.

## 5. Baidu (China)

1. Go to https://ziyuan.baidu.com, register (needs a phone number), add the site and choose **HTML tag**.
2. Put the code in `site.json` → `"baidu_site_verification"`, rebuild and push.
3. Note: Baidu mostly ranks Chinese-language pages, and github.io can be slow in China, so expect little traffic from Baidu unless a Chinese version of the site is added later.

## 6. Naver (Korea), optional

Go to https://searchadvisor.naver.com, add the site with the HTML tag method, and put the code in `site.json` → `"naver_site_verification"`.

## 7. Also list the guesthouse here (free, and each link helps ranking)

- **Tripadvisor:** claim the listing and add the website link.
- **Apple Business Connect** (Apple Maps): https://businessconnect.apple.com
- **Booking.com, Agoda, Airbnb profiles:** add the website link where they allow it.
- **Instagram and Facebook:** put the website link in the bio and in the page's "Website" field.

## 8. Every time the site changes

Rebuild (`python3 build.py`), push, and in Search Console and Yandex Webmaster re-submit the sitemap if many pages changed. Bing and Yandex also accept IndexNow pings using the key file already on the site (`c18e4ca32342d9515da4a9e8428582df.txt`).
