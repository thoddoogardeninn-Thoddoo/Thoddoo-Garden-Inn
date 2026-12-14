// End-to-end checks for the static site. Run: python3 -m http.server 8080 (in the site root), then
//   node tests/run-tests.js [baseURL] [screenshotDir]
// Uses the globally installed Playwright (no project dependencies).
const { chromium, devices } = require('playwright');
const fs = require('fs'); const path = require('path');
const BASE = process.argv[2] || 'http://127.0.0.1:8080';
const FROM = +(process.env.FROM || 1);  // FROM=4 skips the slow page sweep
const SHOTS = process.argv[3] || path.join(__dirname, 'screenshots');
fs.mkdirSync(SHOTS, { recursive: true });

const PAGES = ['', 'rooms/', 'dining/', 'experiences/', 'island/', 'gallery/', 'contact/', 'privacy/'];
const ALL = [...PAGES.map(p => '/' + p), ...PAGES.map(p => '/ru/' + p), '/404.html', '/ru/404.html'];
const VIEWS = {
  'desktop-1366': { viewport: { width: 1366, height: 900 } },
  'desktop-1920': { viewport: { width: 1920, height: 1080 } },
  'iphone-se': devices['iPhone SE'],
  'iphone-13': devices['iPhone 13'],
  'tablet': devices['iPad (gen 7)'],
};
let pass = 0, fail = 0; const failures = [];
function ok(cond, msg) { if (cond) pass++; else { fail++; failures.push(msg); console.log('  FAIL ' + msg); } }

async function ctx(browser, view, opts = {}) {
  const c = await browser.newContext({ ...VIEWS[view], ...opts });
  await c.route(/openstreetmap\.org|maps\.google\.com|googletagmanager\.com|google-analytics\.com/, r => {
    c._external = (c._external || []).concat(r.request().url());
    r.fulfill({ status: 200, contentType: 'text/html', body: '<html><body>stub</body></html>' });
  });
  if (opts.consent !== false) await c.addInitScript(() => { try { localStorage.setItem('tgi-consent', 'declined'); localStorage.setItem('tgi-offer-seen', '1'); } catch (e) {} });
  return c;
}
async function open(c, url) {
  const p = await c.newPage(); p._errors = [];
  p.on('console', m => { if (m.type() === 'error') p._errors.push(m.text()); });
  p.on('pageerror', e => p._errors.push(e.message));
  p.on('requestfailed', r => { if (!/openstreetmap|googletagmanager|maps\.google\.com/.test(r.url())) p._errors.push('failed: ' + r.url()); });
  p.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('/404.html')) p._errors.push(r.status() + ' ' + r.url()); });
  await p.goto(BASE + url, { waitUntil: 'networkidle' });
  return p;
}
async function scrollAll(p) {
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } window.scrollTo(0, 0); });
  await p.waitForLoadState('networkidle');
}

(async () => {
  const browser = await chromium.launch();

  if (FROM <= 1) {
  /* 1. every page x every device: console errors, sideways scroll, images, headings, alt text */
  console.log('1. Page checks on 5 devices x ' + ALL.length + ' pages');
  for (const view of Object.keys(VIEWS)) {
    const c = await ctx(browser, view, { reducedMotion: 'reduce' });
    for (const u of ALL) {
      const p = await open(c, u); await scrollAll(p);
      const r = await p.evaluate(() => ({
        sw: document.documentElement.scrollWidth, w: window.innerWidth,
        broken: [...document.images].filter(i => (i.getAttribute('src') || i.srcset) && i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src),
        noalt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
        h1: document.querySelectorAll('h1').length,
        unlabeled: [...document.querySelectorAll('input,select,textarea')].filter(e => !(e.labels && e.labels.length) && !e.getAttribute('aria-label')).length,
        httpRes: [...document.querySelectorAll('[src],[href]')].filter(e => /^http:\/\//.test(e.getAttribute('src') || e.getAttribute('href'))).length,
        lang: document.documentElement.lang,
      }));
      ok(p._errors.length === 0, `${view} ${u}: console/network errors ${JSON.stringify(p._errors)}`);
      ok(r.sw <= r.w, `${view} ${u}: sideways scroll (${r.sw} > ${r.w})`);
      ok(r.broken.length === 0, `${view} ${u}: broken images ${r.broken}`);
      ok(r.noalt === 0, `${view} ${u}: images without alt`);
      ok(r.h1 === 1, `${view} ${u}: expected exactly one h1, got ${r.h1}`);
      ok(r.unlabeled === 0, `${view} ${u}: unlabeled form fields`);
      ok(r.httpRes === 0, `${view} ${u}: http:// resources`);
      ok(r.lang === (u.startsWith('/ru/') ? 'ru' : 'en'), `${view} ${u}: wrong html lang`);
      if (view === 'iphone-13' || view === 'desktop-1366') {
        const name = (u.replace(/\//g, '_').replace(/^_|_$/g, '') || 'home').replace('.html', '');
        await p.screenshot({ path: path.join(SHOTS, `${view}-${name}.png`), fullPage: true });
      }
      await p.close();
    }
    await c.close();
  }

  }
  if (FROM <= 2) {
  /* 2. header fits on one line at every desktop width, EN + RU */
  console.log('2. Header on one line');
  for (const w of [1180, 1240, 1280, 1366, 1440, 1600, 1920]) for (const u of ['/', '/ru/']) {
    const c = await browser.newContext({ viewport: { width: w, height: 800 } });
    const p = await c.newPage(); await p.goto(BASE + u);
    const r = await p.evaluate(() => {
      const items = [...document.querySelectorAll('.hdr > *, .nav li, .hdr-actions > *')].filter(e => e.offsetParent);
      const tops = new Set([...document.querySelectorAll('.nav li')].map(e => Math.round(e.getBoundingClientRect().top)));
      const hdr = document.querySelector('.hdr').getBoundingClientRect();
      const navVisible = getComputedStyle(document.querySelector('.nav')).display !== 'none';
      const overflow = items.some(e => e.getBoundingClientRect().right > hdr.right + 1);
      const multi = [...document.querySelectorAll('.nav a, .brand-text, .hdr-book')].some(e => e.getClientRects().length > 1 || e.getBoundingClientRect().height > 50);
      return { tops: tops.size, h: hdr.height, navVisible, overflow, multi };
    });
    ok(r.navVisible && r.tops === 1 && r.h <= 80 && !r.overflow && !r.multi, `header ${u} @${w}px not on one line ${JSON.stringify(r)}`);
    await c.close();
  }

  }
  if (FROM <= 3) {
  /* 3. internal links + assets all resolve; external links safe */
  console.log('3. Links');
  {
    const c = await ctx(browser, 'desktop-1366'); const seen = new Set(); const bad = [];
    for (const u of ALL) {
      const p = await open(c, u);
      const links = await p.evaluate(() => {
        const out = [];
        document.querySelectorAll('a[href],link[href],script[src],img[src],source[srcset],img[srcset],video[data-src-wide],video[data-src-tall],use[href]').forEach(e => {
          ['href', 'src', 'data-src-wide', 'data-src-tall', 'data-poster-wide', 'data-poster-tall'].forEach(a => e.getAttribute(a) && out.push(e.getAttribute(a)));
          if (e.getAttribute('srcset')) e.getAttribute('srcset').split(',').forEach(s => out.push(s.trim().split(' ')[0]));
        });
        const ext = [...document.querySelectorAll('a[target=_blank]')].filter(a => !/noopener/.test(a.rel)).map(a => a.href);
        return { out, ext };
      });
      ok(links.ext.length === 0, `${u}: target=_blank without rel=noopener ${links.ext}`);
      for (let l of links.out) {
        if (/^(mailto:|tel:|#)/.test(l) || /^https?:\/\/(?!127\.0\.0\.1)/.test(l)) continue;
        l = l.split('#')[0]; if (!l || seen.has(l)) continue; seen.add(l);
        const res = await p.request.get(new URL(l, BASE + u).href);
        if (res.status() !== 200) bad.push(`${l} (${res.status()}) on ${u}`);
      }
      await p.close();
    }
    ok(bad.length === 0, 'broken internal links/assets: ' + bad.join(', '));
    console.log(`   ${seen.size} unique internal URLs checked`);
    for (const f of ['/sitemap.xml', '/robots.txt', '/site.webmanifest', '/llms.txt', '/favicon.ico', '/assets/icons/apple-touch-icon.png', '/assets/icons/icon-512.png', '/assets/img/og-default.jpg']) {
      const r = await (await c.newPage()).request.get(BASE + f); ok(r.status() === 200, `missing ${f}`);
    }
    await c.close();
  }

  }
  if (FROM <= 4) {
  /* 4. mobile menu */
  console.log('4. Menu');
  {
    const c = await ctx(browser, 'iphone-13'); const p = await open(c, '/');
    await p.click('[data-menu-open]');
    ok(await p.isVisible('[data-menu]'), 'menu opens');
    ok(await p.getAttribute('[data-menu-open]', 'aria-expanded') === 'true', 'menu aria-expanded true');
    await p.keyboard.press('Escape');
    ok(await p.isHidden('[data-menu]'), 'menu closes on Escape');
    await p.click('[data-menu-open]'); await p.click('[data-menu] .menu-links a[href$="/rooms/"]');
    await p.waitForURL('**/rooms/'); ok(true, '');
    ok(await p.isVisible('.mbar'), 'phone bottom bar visible');
    await c.close();
    const d = await ctx(browser, 'desktop-1366'); const q = await open(d, '/');
    ok(await q.isHidden('.mbar'), 'bottom bar hidden on desktop'); await d.close();
  }

  }
  if (FROM <= 5) {
  /* 5. cookie notice, analytics only after Accept, popup after the choice */
  console.log('5. Cookie notice + popup + analytics');
  for (const choice of ['declined', 'accepted']) {
    const c = await ctx(browser, 'iphone-13', { consent: false });
    await c.addInitScript(() => { window.__popupDelay = 400; });
    // pretend a GA4 id is configured so we can prove it only loads after Accept
    await c.route(BASE + '/', async r => { const res = await r.fetch(); const body = (await res.text()).replace('"ga": ""', '"ga": "G-TEST1234"'); r.fulfill({ response: res, body }); });
    const p = await open(c, '/');
    ok(await p.isVisible('[data-cookie]'), `cookie notice shown on first visit (${choice})`);
    await p.waitForTimeout(900);
    ok(await p.isHidden('[data-popup]'), `popup never shows on top of the cookie notice (${choice})`);
    ok(!(c._external || []).some(u => /googletagmanager/.test(u)), `GA not loaded before a choice (${choice})`);
    await p.click(`[data-consent="${choice}"]`);
    ok(await p.isHidden('[data-cookie]'), `cookie notice closes (${choice})`);
    await p.waitForSelector('[data-popup]:not([hidden])', { timeout: 3000 }).catch(() => {});
    ok(await p.isVisible('[data-popup]'), `popup appears after the cookie choice (${choice})`);
    const ga = (c._external || []).some(u => /googletagmanager/.test(u));
    ok(choice === 'accepted' ? ga : !ga, `GA loaded only after Accept (choice=${choice}, loaded=${ga})`);
    await p.keyboard.press('Escape');
    ok(await p.isHidden('[data-popup]'), `popup closes with Escape (${choice})`);
    await p.reload({ waitUntil: 'networkidle' }); await p.waitForTimeout(900);
    ok(await p.isHidden('[data-cookie]') && await p.isHidden('[data-popup]'), `no notice/popup on return visit (${choice})`);
    await c.close();
  }
  { // no GA id configured: no cookie notice at all, popup still appears on its own
    const c = await ctx(browser, 'iphone-13', { consent: false });
    await c.addInitScript(() => { window.__popupDelay = 400; });
    const p = await open(c, '/');
    ok(await p.isHidden('[data-cookie]'), 'no cookie notice when analytics is not configured');
    await p.waitForSelector('[data-popup]:not([hidden])', { timeout: 3000 }).catch(() => {});
    ok(await p.isVisible('[data-popup]'), 'direct-booking popup appears without a cookie notice');
    ok(!(c._external || []).some(u => /googletagmanager/.test(u)), 'no analytics requests without a GA id');
    await c.close();
  }

  }
  if (FROM <= 6) {
  /* 6. booking bar -> contact form -> WhatsApp message, in several time zones */
  console.log('6. Dates and WhatsApp message across time zones');
  const pretty = s => { const [y, m, d] = s.split('-').map(Number); return new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(Date.UTC(y, m - 1, d))); };
  const add = (s, n) => { const [y, m, d] = s.split('-').map(Number); return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10); };
  for (const tz of ['America/Los_Angeles', 'America/New_York', 'Pacific/Kiritimati', 'Pacific/Pago_Pago', 'Indian/Maldives']) for (const lang of ['', 'ru/']) {
    const c = await ctx(browser, 'iphone-13', { timezoneId: tz });
    const p = await open(c, '/' + lang);
    const today = await p.evaluate(() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); });
    ok(await p.getAttribute('#bb-in', 'min') === today, `${tz}: past dates blocked (min=today)`);
    await p.fill('#bb-in', add(today, -3)); await p.dispatchEvent('#bb-in', 'change');
    ok(await p.inputValue('#bb-in') === today, `${tz}: past check-in reset to today`);
    const ci = add(today, 30);
    await p.fill('#bb-in', ci); await p.dispatchEvent('#bb-in', 'change');
    ok(await p.inputValue('#bb-out') === add(ci, 1), `${tz}: check-out auto = check-in + 1`);
    ok(/1/.test(await p.textContent('[data-bookbar] [data-nights]')), `${tz}: shows 1 night`);
    await p.fill('#bb-out', add(ci, 3)); await p.dispatchEvent('#bb-out', 'change');
    ok(/3/.test(await p.textContent('[data-bookbar] [data-nights]')), `${tz}: shows 3 nights`);
    await p.click('#bb-adults ~ [data-step="1"]'); await p.click('#bb-adults ~ [data-step="1"]'); await p.fill('#bb-children', '1');
    await Promise.all([p.waitForURL('**/contact/**'), p.click('[data-bookbar] button[type=submit]')]);
    ok(await p.inputValue('#f-in') === ci && await p.inputValue('#f-out') === add(ci, 3), `${tz}: dates passed to contact form`);
    ok(await p.inputValue('#f-adults') === '3' && await p.inputValue('#f-children') === '1', `${tz}: guests passed to contact form`);
    await p.selectOption('#f-title', 'Mrs'); await p.fill('#f-name', 'Test Guest'); await p.selectOption('#f-country', 'Germany');
    await p.evaluate(() => { window.open = (u) => { window.__opened = u; return {}; }; });
    await p.click('[data-enquiry] button[type=submit]');
    const u = await p.evaluate(() => window.__opened);
    const msg = u ? decodeURIComponent(u.split('?text=')[1]) : '';
    ok(u && u.startsWith('https://wa.me/'), `${tz}: opens WhatsApp`);
    ok(msg.includes(pretty(ci)) && msg.includes(pretty(add(ci, 3))) && msg.includes('3 nights'), `${tz}: message dates correct (${pretty(ci)} -> ${pretty(add(ci, 3))}) got: ${msg.replace(/\n/g, ' | ')}`);
    ok(msg.includes('3 adults, 1 child') && msg.includes('Name: Mrs Test Guest') && msg.includes('Country: Germany'), `${tz}: message guests/name`);
    await c.close();
  }
  { // room button pre-selects the room
    const c = await ctx(browser, 'desktop-1366'); const p = await open(c, '/rooms/');
    await Promise.all([p.waitForURL('**/contact/?room=deluxe'), p.click('.room .btn-primary')]);
    ok(await p.inputValue('#f-room') === 'deluxe', 'Book this room pre-selects the room');
    await p.click('[data-enquiry] button[type=submit]');
    ok(await p.isVisible('[data-form-err]'), 'form asks for dates when missing');
    await c.close();
  }

  }
  if (FROM <= 7) {
  /* 7. gallery: filter + lightbox (click, keys, swipe) */
  console.log('7. Gallery + lightbox');
  for (const view of ['desktop-1366', 'iphone-13']) {
    const c = await ctx(browser, view); const p = await open(c, '/gallery/');
    const total = await p.locator('.g-item').count();
    await p.click('.g-item a >> nth=0');
    ok(await p.isVisible('[data-lightbox]'), `${view}: lightbox opens`);
    ok((await p.textContent('[data-lb-count]')).includes(`1 of ${total}`), `${view}: counter 1 of ${total}`);
    await p.keyboard.press('ArrowRight');
    ok((await p.textContent('[data-lb-count]')).includes(`2 of ${total}`), `${view}: ArrowRight goes next`);
    await p.keyboard.press('ArrowLeft'); await p.keyboard.press('ArrowLeft');
    ok((await p.textContent('[data-lb-count]')).includes(`${total} of ${total}`), `${view}: ArrowLeft wraps`);
    const box = await p.locator('[data-lightbox]').boundingBox();
    await p.mouse.move(box.width * 0.7, box.height / 2); await p.mouse.down(); await p.mouse.move(box.width * 0.2, box.height / 2, { steps: 5 }); await p.mouse.up();
    ok((await p.textContent('[data-lb-count]')).includes(`1 of ${total}`), `${view}: swipe left goes next`);
    ok(await p.waitForFunction(() => { const i = document.querySelector('[data-lb-img]'); return i.complete && i.naturalWidth > 0; }, null, { timeout: 4000 }).then(() => true, () => false), `${view}: lightbox image loads`);
    await p.keyboard.press('Escape'); ok(await p.isHidden('[data-lightbox]'), `${view}: Escape closes lightbox`);
    await p.click('[data-filter=food]');
    const vis = await p.locator('.g-item:not([hidden])').count();
    ok(vis === 4 && await p.getAttribute('[data-filter=food]', 'aria-pressed') === 'true', `${view}: food filter shows 4 (got ${vis})`);
    await p.click('.g-item:not([hidden]) a >> nth=0');
    ok((await p.textContent('[data-lb-count]')).includes('1 of 4'), `${view}: lightbox follows the filter`);
    await p.click('[data-lb-close]');
    await c.close();
  }
  { // room gallery
    const c = await ctx(browser, 'iphone-13'); const p = await open(c, '/rooms/');
    const strip = p.locator('[data-strip]');
    ok(await strip.evaluate(e => e.scrollWidth > e.clientWidth), 'room photos swipe sideways on phones');
    await p.click('.rs-item a >> nth=0');
    ok((await p.textContent('[data-lb-count]')).includes('1 of 9'), 'room gallery opens in lightbox (9 photos)');
    await c.close();
  }

  }
  if (FROM <= 8) {
  /* 8. reviews slider, FAQ, language switch, map on tap */
  console.log('8. Slider, FAQ, EN/RU, map');
  for (const view of ['desktop-1366', 'iphone-13']) {
    const c = await ctx(browser, view, { reducedMotion: 'reduce' }); const p = await open(c, '/');
    await p.click('[data-slider] [data-next]'); await p.waitForTimeout(300);
    ok(await p.getAttribute('[data-dot]:nth-child(2)', 'aria-current') === 'true', `${view}: slider next`);
    await p.click('[data-slider] [data-prev]'); await p.waitForTimeout(300);
    ok(await p.getAttribute('[data-dot]:nth-child(1)', 'aria-current') === 'true', `${view}: slider prev`);
    await p.click('[data-dot]:nth-child(4)'); await p.waitForTimeout(300);
    ok(await p.getAttribute('[data-dot]:nth-child(4)', 'aria-current') === 'true', `${view}: slider dots`);
    const sums = p.locator('.faq-item summary');
    await sums.nth(0).click(); ok(await p.locator('.faq-item').nth(0).evaluate(d => d.open), `${view}: FAQ opens`);
    await sums.nth(1).click();
    ok(!(await p.locator('.faq-item').nth(0).evaluate(d => d.open)) && await p.locator('.faq-item').nth(1).evaluate(d => d.open), `${view}: FAQ is an accordion`);
    await c.close();
  }
  for (const [from, to, lang] of [['/rooms/', '/ru/rooms/', 'ru'], ['/ru/island/', '/island/', 'en']]) {
    const c = await ctx(browser, 'desktop-1366'); const p = await open(c, from);
    await Promise.all([p.waitForURL('**' + to), p.click('.hdr [data-lang-switch]')]);
    ok(await p.evaluate(() => document.documentElement.lang) === lang, `language switch ${from} -> ${to}`);
    await c.close();
  }
  for (const u of ['/', '/contact/', '/ru/island/']) {
    const c = await ctx(browser, 'iphone-13'); const p = await open(c, u);
    const src = await p.locator('[data-map] iframe').first().getAttribute('src');
    ok(src && /Thoddoo\+Garden\+inn\+Maldives/.test(src) && (await p.locator('[data-map] iframe').first().getAttribute('loading')) === 'lazy', `${u}: Google map shows the property listing`);
    await c.close();
  }

  }
  if (FROM <= 9) {
  /* 9. clock, reduced motion, SEO tags */
  console.log('9. Clock, reduced motion, SEO');
  {
    const c = await ctx(browser, 'desktop-1366', { timezoneId: 'America/Los_Angeles' }); const p = await open(c, '/');
    const shown = await p.textContent('[data-mvtime]');
    const expect = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Indian/Maldives' }).format(new Date());
    ok(shown === expect, `Maldives clock shows ${shown}, expected ${expect}`);
    for (const u of ALL.filter(x => !x.includes('404'))) {
      const q = await open(c, u);
      const s = await q.evaluate(() => ({
        title: document.title, desc: document.querySelector('meta[name=description]')?.content,
        canon: document.querySelector('link[rel=canonical]')?.href, alts: document.querySelectorAll('link[rel=alternate][hreflang]').length,
        og: !!document.querySelector('meta[property="og:image"]'), tw: !!document.querySelector('meta[name="twitter:card"]'),
        ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => { try { return JSON.parse(s.textContent)['@type']; } catch (e) { return 'INVALID'; } }),
        headings: [...document.querySelectorAll('h1,h2,h3,h4')].map(h => +h.tagName[1]),
      }));
      ok(s.title && s.desc && s.canon && s.alts === 3 && s.og && s.tw, `${u}: SEO tags complete`);
      ok(!s.ld.includes('INVALID') && s.ld.includes('BreadcrumbList'), `${u}: JSON-LD valid with breadcrumbs ${s.ld}`);
      if (u === '/' || u === '/ru/') ok(s.ld.includes('Hotel') && s.ld.includes('FAQPage'), `${u}: Hotel + FAQPage JSON-LD`);
      let prev = 1, jump = false; for (const h of s.headings) { if (h > prev + 1) jump = true; prev = h; }
      ok(!jump, `${u}: heading levels skip (${s.headings.join(',')})`);
      await q.close();
    }
    const titles = new Set();
    for (const u of ALL.filter(x => !x.includes('404'))) { const q = await open(c, u); titles.add(await q.title()); await q.close(); }
    ok(titles.size === ALL.length - 2, 'every page has a unique title');
    await c.close();
  }
  {
    const c = await ctx(browser, 'iphone-13', { reducedMotion: 'reduce' }); const p = await open(c, '/');
    if (!(await p.$('.hero-video'))) { ok(await p.evaluate(() => { const i = document.querySelector('.hero-poster img, img.hero-poster'); return !!i && i.complete && i.naturalWidth > 0; }), 'hero photo shows (no video configured yet)'); await c.close(); } else {
    ok(await p.evaluate(() => !document.querySelector('.hero-video').getAttribute('src')), 'reduced motion: hero video not loaded');
    await c.close();
    const d = await ctx(browser, 'iphone-13'); const q = await open(d, '/');
    ok(await q.evaluate(() => /hero-tall/.test(document.querySelector('.hero-video').getAttribute('src'))), 'phone gets the tall hero video');
    await d.close();
    const e = await ctx(browser, 'desktop-1920'); const r = await open(e, '/');
    ok(await r.evaluate(() => /hero-wide/.test(document.querySelector('.hero-video').getAttribute('src'))), 'desktop gets the wide hero video');
    await e.close();
  }}

  }
  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  if (fail) { console.log(failures.slice(0, 60).join('\n')); process.exit(1); }
})();
