/* Thoddoo Garden Inn — site behaviour. Vanilla JS, no dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var CFG = {};
  try { CFG = JSON.parse($('#site-config').textContent); } catch (e) { CFG = { t: {} }; }
  var T = function (k, n) { var v = (CFG.t && CFG.t[k]) || k; return n === undefined ? v : v.replace('{n}', n).replace('{i}', n); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  };

  /* ---------- year, header shadow */
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  var header = $('[data-header]');
  var onScroll = function () { if (header) header.classList.toggle('scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- Maldives clock (UTC+5, no DST) */
  var clocks = $$('[data-mvtime]');
  function tick() {
    var d = new Date(Date.now() + 5 * 3600 * 1000);   // shift UTC by +5h, then read UTC fields
    var s = String(d.getUTCHours()).padStart(2, '0') + ':' + String(d.getUTCMinutes()).padStart(2, '0');
    clocks.forEach(function (c) { c.textContent = s; });
  }
  if (clocks.length) { tick(); setInterval(tick, 15000); }

  /* ---------- focus trap helper for dialogs */
  function trap(container, e) {
    if (e.key !== 'Tab') return;
    var f = $$('a[href],button:not([disabled]),input,select,textarea,[tabindex]:not([tabindex="-1"])', container)
      .filter(function (el) { return el.offsetParent !== null || el === document.activeElement; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  /* ---------- full-screen menu */
  var menu = $('[data-menu]'), openBtn = $('[data-menu-open]');
  function closeMenu() {
    if (!menu || menu.hidden) return;
    menu.hidden = true; menu.classList.remove('open'); document.body.classList.remove('no-scroll');
    openBtn.setAttribute('aria-expanded', 'false'); openBtn.focus();
  }
  if (menu && openBtn) {
    openBtn.addEventListener('click', function () {
      menu.hidden = false; menu.classList.add('open'); document.body.classList.add('no-scroll');
      openBtn.setAttribute('aria-expanded', 'true'); $('[data-menu-close]', menu).focus();
    });
    $('[data-menu-close]', menu).addEventListener('click', closeMenu);
    menu.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); trap(menu, e); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { if (a.target !== '_blank') closeMenu(); }); });
    window.addEventListener('resize', function () { if (window.innerWidth >= 1180) closeMenu(); });
  }

  /* ---------- hero video: one file for phones (tall), one for desktop (wide) */
  var hero = $('[data-hero]');
  if (hero && !reduce) {
    var v = $('video', hero);
    var tall = window.matchMedia('(max-width: 767px)').matches;
    var saveData = navigator.connection && navigator.connection.saveData;
    if (v && !saveData) {
      v.poster = tall ? v.dataset.posterTall : v.dataset.posterWide;
      v.src = tall ? v.dataset.srcTall : v.dataset.srcWide;
      v.muted = true; v.setAttribute('muted', ''); v.autoplay = true;
      v.addEventListener('playing', function () { v.classList.add('playing'); });
      var p = v.play(); if (p && p.catch) p.catch(function () { /* autoplay blocked: poster stays */ });
    }
  }

  /* ---------- reveal on scroll */
  var rv = $$('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* ---------- dates: plain YYYY-MM-DD strings + UTC maths => no time-zone off-by-one */
  var pad = function (n) { return String(n).padStart(2, '0'); };
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function parse(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return m ? Date.UTC(+m[1], +m[2] - 1, +m[3]) : NaN; }
  function fmt(ms) { var d = new Date(ms); return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate()); }
  function addDays(s, n) { return fmt(parse(s) + n * 86400000); }
  function nightsBetween(a, b) { var x = parse(a), y = parse(b); return isNaN(x) || isNaN(y) ? NaN : Math.round((y - x) / 86400000); }
  function pretty(s) {
    return new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(parse(s)));
  }
  window.TGI = { addDays: addDays, nightsBetween: nightsBetween, pretty: pretty, todayStr: todayStr }; // used by tests

  function initDates(box) {
    var inp = $('[data-date-in]', box), out = $('[data-date-out]', box), label = $('[data-nights]', box);
    var outTouched = false;
    var today = todayStr();
    inp.min = today; out.min = addDays(today, 1);
    function update() {
      var n = nightsBetween(inp.value, out.value);
      label.classList.remove('err');
      if (!inp.value || !out.value || isNaN(n)) { label.textContent = T('bb.pick'); return n; }
      if (n < 1) { label.textContent = T('bb.invalid'); label.classList.add('err'); return n; }
      label.textContent = n === 1 ? T('bb.night') : T('bb.nights', n);
      return n;
    }
    inp.addEventListener('change', function () {
      if (inp.value && parse(inp.value) < parse(today)) inp.value = today;          // block past dates
      if (inp.value) {
        out.min = addDays(inp.value, 1);
        if (!outTouched || !out.value || nightsBetween(inp.value, out.value) < 1) out.value = addDays(inp.value, 1);
      }
      update();
    });
    out.addEventListener('change', function () {
      outTouched = true;
      if (inp.value && out.value && nightsBetween(inp.value, out.value) < 1) out.value = addDays(inp.value, 1);
      update();
    });
    box.update = update;
    // sanitise any pre-filled values (e.g. from the quick booking bar)
    if (inp.value && parse(inp.value) < parse(today)) inp.value = '';
    if (inp.value && (!out.value || nightsBetween(inp.value, out.value) < 1)) out.value = addDays(inp.value, 1);
    if (inp.value) out.min = addDays(inp.value, 1);
    update();
  }

  /* quick booking bar: let the browser navigate (GET /contact/?in=..&out=..&adults=..&children=..) */
  var bar = $('[data-bookbar]');
  if (bar) bar.addEventListener('submit', function (e) {
    var n = nightsBetween($('[data-date-in]', bar).value, $('[data-date-out]', bar).value);
    if (!(n >= 1)) { e.preventDefault(); $('[data-date-in]', bar).focus(); }
  });

  /* ---------- enquiry form -> WhatsApp */
  var form = $('[data-enquiry]');
  if (form) {
    var q = new URLSearchParams(location.search);
    var setIf = function (name, val, ok) { var el = form.elements[name]; if (el && val !== null && (!ok || ok(val))) el.value = val; };
    var isDate = function (v) { return !isNaN(parse(v)); };
    var inRange = function (lo, hi) { return function (v) { return /^\d+$/.test(v) && +v >= lo && +v <= hi; }; };
    setIf('in', q.get('in'), isDate); setIf('out', q.get('out'), isDate);
    setIf('adults', q.get('adults'), inRange(1, 15)); setIf('children', q.get('children'), inRange(0, 8));
    setIf('room', q.get('room'), function (v) { return $$('option', form.elements.room).some(function (o) { return o.value === v; }); });
  }
  $$('[data-dates]').forEach(initDates);

  /* guest counters: minus / plus buttons, or type a number; always kept between min and max */
  $$('[data-stepper]').forEach(function (st) {
    var inp = $('input', st), lo = +inp.min, hi = +inp.max;
    var sync = function () { $$('[data-step]', st).forEach(function (b) { var d = +b.dataset.step, v = +inp.value; b.disabled = d < 0 ? v <= lo : v >= hi; }); };
    var clamp = function () { var v = parseInt(inp.value, 10); if (isNaN(v)) v = lo; inp.value = Math.min(hi, Math.max(lo, v)); sync(); };
    $$('[data-step]', st).forEach(function (b) { b.addEventListener('click', function () { inp.value = (parseInt(inp.value, 10) || lo) + (+b.dataset.step); clamp(); }); });
    inp.addEventListener('change', clamp); inp.addEventListener('blur', clamp);
    inp.addEventListener('input', function () { inp.value = inp.value.replace(/[^0-9]/g, '').slice(0, 2); });
    clamp();
  });
  /* date boxes: show "Select date" until a date is chosen */
  $$('.date-wrap input').forEach(function (inp) {
    var w = inp.parentNode, set = function () { w.classList.toggle('has-v', !!inp.value); };
    var all = function () { setTimeout(function () { $$('.date-wrap input').forEach(function (x) { x.parentNode.classList.toggle('has-v', !!x.value); }); }, 0); };
    inp.addEventListener('input', all); inp.addEventListener('change', all); set();
    inp.addEventListener('click', function () { try { inp.showPicker(); } catch (e) { /* older browsers */ } });
  });

  // country suggestions in the page language (browser's own country names)
  var dl = $('[data-countries]');
  if (dl && window.Intl && Intl.DisplayNames) {
    try {
      var dn = new Intl.DisplayNames([CFG.lang === 'ru' ? 'ru' : 'en'], { type: 'region' });
      var names = 'AF AL DZ AD AO AG AR AM AU AT AZ BS BH BD BB BY BE BZ BJ BT BO BA BW BR BN BG BF BI KH CM CA CV CF TD CL CN CO KM CG CD CR CI HR CU CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FJ FI FR GA GM GE DE GH GR GD GT GN GW GY HT HN HK HU IS IN ID IR IQ IE IL IT JM JP JO KZ KE KI KW KG LA LV LB LS LR LY LI LT LU MO MG MW MY MV ML MT MH MR MU MX FM MD MC MN ME MA MZ MM NA NR NP NL NZ NI NE NG MK NO OM PK PW PS PA PG PY PE PH PL PT QA RO RU RW KN LC VC WS SM ST SA SN RS SC SL SG SK SI SB SO ZA KR SS ES LK SD SR SE CH SY TW TJ TZ TH TL TG TO TT TN TR TM TV UG UA AE GB US UY UZ VU VA VE VN YE ZM ZW'.split(' ').map(function (c) { return dn.of(c); }).filter(Boolean);
      names.sort(function (x, y) { return x.localeCompare(y, CFG.lang); });
      dl.innerHTML = names.map(function (nm) { return '<option value="' + nm.replace(/"/g, '&quot;') + '">'; }).join('');
    } catch (e) { /* plain text field still works */ }
  }
  function buildMessage() {
    var f = form.elements, lines = [T('form.hello'), T('form.wa.intro'), ''];
    var n = nightsBetween(f['in'].value, f.out.value);
    if (f.name.value.trim()) lines.push(T('form.wa.name') + ': ' + f.name.value.trim());
    if (f.country && f.country.value.trim()) lines.push(T('form.wa.country') + ': ' + f.country.value.trim());
    if (n >= 1) lines.push(T('form.wa.dates') + ': ' + pretty(f['in'].value) + ' → ' + pretty(f.out.value) + ' (' + (n === 1 ? T('form.wa.nights.one') : T('form.wa.nights.n', n)) + ')');
    var ad = +f.adults.value, ch = +f.children.value;
    var g = (ad === 1 ? T('form.wa.adults.one') : T('form.wa.adults.n', ad));
    if (ch > 0) g += ', ' + (ch === 1 ? T('form.wa.children.one') : T('form.wa.children.n', ch));
    lines.push(T('form.wa.guests') + ': ' + g);
    if (f.room.value) lines.push(T('form.wa.room') + ': ' + f.room.options[f.room.selectedIndex].text);
    if (f.message.value.trim()) lines.push('', T('form.wa.msg') + ': ' + f.message.value.trim());
    lines.push('', T('form.wa.thanks'));
    return lines.join('\n');
  }
  function waURL(text) { return 'https://wa.me/' + (CFG.wa || '') + '?text=' + encodeURIComponent(text); }
  if (form) {
    var prev = $('[data-preview]', form), err = $('[data-form-err]', form);
    var refresh = function () { prev.value = buildMessage(); };
    form.addEventListener('input', refresh); form.addEventListener('change', refresh); refresh();
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var n = nightsBetween(form.elements['in'].value, form.elements.out.value);
      if (!(n >= 1)) { err.hidden = false; form.elements['in'].focus(); return; }
      err.hidden = true; refresh();
      var url = waURL(prev.value);
      form.dataset.lastUrl = url;                       // exposed for automated tests
      var w = window.open(url, '_blank', 'noopener');
      if (!w) location.href = url;
    });
  }

  /* ---------- FAQ: one open at a time (for browsers without <details name>) */
  $$('[data-faq]').forEach(function (box) {
    $$('details', box).forEach(function (d) {
      d.addEventListener('toggle', function () { if (d.open) $$('details', box).forEach(function (o) { if (o !== d) o.open = false; }); });
    });
  });

  /* ---------- reviews slider */
  $$('[data-slider]').forEach(function (s) {
    var track = $('[data-track]', s), slides = $$('[data-slide]', s), dots = $$('[data-dot]', s);
    function perView() { return Math.max(1, Math.round(track.clientWidth / slides[0].getBoundingClientRect().width)); }
    function current() {
      var x = track.scrollLeft, best = 0, bd = Infinity;
      slides.forEach(function (sl, i) { var d = Math.abs(sl.offsetLeft - track.offsetLeft - x); if (d < bd) { bd = d; best = i; } });
      return best;
    }
    function go(i) {
      var max = slides.length - perView(); i = i < 0 ? max : (i > max ? 0 : i);
      track.scrollTo({ left: slides[i].offsetLeft - track.offsetLeft, behavior: reduce ? 'auto' : 'smooth' });
    }
    function mark() { var c = current(); dots.forEach(function (d, i) { d.setAttribute('aria-current', i === c ? 'true' : 'false'); }); }
    $('[data-prev]', s).addEventListener('click', function () { go(current() - 1); });
    $('[data-next]', s).addEventListener('click', function () { go(current() + 1); });
    dots.forEach(function (d, i) { d.addEventListener('click', function () { go(i); }); });
    track.addEventListener('scroll', function () { clearTimeout(track._t); track._t = setTimeout(mark, 60); }, { passive: true });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(current() + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(current() - 1); }
    });
    mark();
  });

  /* ---------- gallery filter */
  var gal = $('[data-gallery]');
  $$('[data-filter]').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.dataset.filter;
      $$('[data-filter]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      $$('.g-item', gal).forEach(function (it) { it.hidden = !(f === 'all' || it.dataset.cat === f); });
      evenRows();
    });
  });
  /* last row always fills the full width, so the grid ends in a straight line */
  function evenRows() {
    if (!gal) return;
    var all = $$('.g-item', gal);
    all.forEach(function (it) { it.style.gridColumn = ''; var im = (it.querySelector('img.fit-img') || it.querySelector('img')); if (im) { im.style.height = ''; im.style.aspectRatio = ''; } });
    var vis = all.filter(function (it) { return !it.hidden; });
    if (!vis.length) return;
    var gw = gal.getBoundingClientRect().width, tw = vis[0].getBoundingClientRect().width;
    var cols = Math.max(1, Math.round((gw + 12) / (tw + 12))), n = vis.length, rest = n % cols;
    if (!rest) return;
    var h = vis[0].getBoundingClientRect().height, gap = parseFloat(getComputedStyle(gal).columnGap) || 0;
    var rows = [];                                     /* sizes of the re-flowed final rows */
    if (rest === 1 && cols >= 3 && n > cols) { rows = [Math.ceil((cols + 1) / 2), Math.floor((cols + 1) / 2)]; }
    else { rows = [rest]; }
    var take = rows.reduce(function (x, y) { return x + y; }, 0), start = n - take, k = start;
    rows.forEach(function (size) {
      var span = 12 / size, w = (gw - gap * (size - 1)) / size, ht = Math.min(w * 0.66, h * 1.5);
      for (var j = 0; j < size; j++, k++) {
        var it = vis[k]; it.style.gridColumn = 'span ' + span;
        var im = (it.querySelector('img.fit-img') || it.querySelector('img')); if (im) { im.style.aspectRatio = 'auto'; im.style.height = Math.round(ht) + 'px'; }
      }
    });
  }
  if (gal) {
    evenRows();
    var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(evenRows, 120); });
  }

  /* ---------- lightbox (click, keyboard arrows, swipe) */
  var lb = $('[data-lightbox]');
  if (lb) {
    var img = $('[data-lb-img]', lb), cap = $('[data-lb-cap]', lb), cnt = $('[data-lb-count]', lb);
    var items = [], idx = 0, opener = null;
    function show(i) {
      idx = (i + items.length) % items.length;
      var a = items[idx];
      img.src = a.getAttribute('href'); img.alt = a.dataset.caption || '';
      cap.textContent = a.dataset.caption || '';
      cnt.textContent = '(' + T('lb.count').replace('{i}', idx + 1).replace('{n}', items.length) + ')';
      var multi = items.length > 1;
      $('[data-lb-prev]', lb).hidden = !multi; $('[data-lb-next]', lb).hidden = !multi;
    }
    function open(a) {
      var g = a.dataset.lb;
      items = $$('a[data-lb="' + g + '"]').filter(function (x) { return !x.closest('[hidden]'); });
      opener = a; lb.hidden = false; document.body.classList.add('no-scroll');
      show(items.indexOf(a)); $('[data-lb-close]', lb).focus();
    }
    function close() { lb.hidden = true; img.removeAttribute('src'); document.body.classList.remove('no-scroll'); if (opener) opener.focus(); }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-lb]');
      if (a) { e.preventDefault(); open(a); }
    });
    $('[data-lb-close]', lb).addEventListener('click', close);
    $('[data-lb-prev]', lb).addEventListener('click', function () { show(idx - 1); });
    $('[data-lb-next]', lb).addEventListener('click', function () { show(idx + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (!lb.contains(document.activeElement)) $('[data-lb-close]', lb).focus();
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowRight') show(idx + 1);
      else if (e.key === 'ArrowLeft') show(idx - 1);
      trap(lb, e);
    });
    var sx = null, sy = null;
    lb.addEventListener('pointerdown', function (e) { sx = e.clientX; sy = e.clientY; });
    lb.addEventListener('pointerup', function (e) {
      if (sx === null) return;
      var dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) show(idx + (dx < 0 ? 1 : -1));
    });
  }

  /* ---------- room photo strips: dots follow the swipe position */
  $$('[data-strip]').forEach(function (st) {
    var dots = $$('i', st.parentNode.querySelector('.rs-dots'));
    var upd = function () {
      var w = st.firstElementChild.getBoundingClientRect().width + 10;
      var i = Math.round(st.scrollLeft / w);
      dots.forEach(function (d, j) { d.classList.toggle('on', j === i); });
    };
    st.addEventListener('scroll', upd, { passive: true }); upd();
  });

  /* ---------- map loads only after a tap (privacy) */
  $$('[data-map]').forEach(function (m) {
    var b = $('[data-map-load]', m);
    b.addEventListener('click', function () {
      var tpl = $('[data-map-tpl]', m);
      m.innerHTML = ''; m.appendChild(tpl.content.cloneNode(true));
      var f = $('iframe', m); if (f) f.focus && f.setAttribute('tabindex', '0');
    });
  });

  /* ---------- consent: analytics only after Accept; popup only after the choice */
  var cookie = $('[data-cookie]'), popup = $('[data-popup]');
  var KEY = 'tgi-consent', SEEN = 'tgi-offer-seen';
  function loadGA() {
    if (!CFG.ga || window.__gaLoaded || !/^G-[A-Z0-9]+$/.test(CFG.ga)) return;
    window.__gaLoaded = true;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(CFG.ga);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date()); window.gtag('config', CFG.ga);
  }
  var popTimer = null, lastFocus = null, T0 = Date.now();
  function showPopup(delay) {
    if (!popup || store.get(SEEN)) return;
    clearTimeout(popTimer);
    popTimer = setTimeout(function () {
      if (!cookie.hidden || !lb.hidden || (menu && !menu.hidden)) { showPopup(4000); return; } // never on top of other layers
      store.set(SEEN, '1');
      lastFocus = document.activeElement;
      popup.hidden = false; $('[data-popup-cta]', popup).focus();
    }, delay);
  }
  function closePopup() { popup.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  if (popup) {
    $$('[data-popup-close]', popup).forEach(function (b) { b.addEventListener('click', closePopup); });
    $('[data-popup-cta]', popup).addEventListener('click', function () { setTimeout(closePopup, 50); });
    popup.addEventListener('click', function (e) { if (e.target === popup) closePopup(); });
    popup.addEventListener('keydown', function (e) { if (e.key === 'Escape') closePopup(); trap(popup, e); });
  }
  function choose(v) {
    store.set(KEY, v); cookie.hidden = true;
    if (v === 'accepted') loadGA();
    showPopup(window.__popupDelay !== undefined ? window.__popupDelay : Math.max(1500, 10000 - (Date.now() - T0)));
  }
  if (cookie) {
    $$('[data-consent]', cookie).forEach(function (b) { b.addEventListener('click', function () { choose(b.dataset.consent); }); });
    var c = store.get(KEY);
    if (!CFG.ga) { showPopup(window.__popupDelay !== undefined ? window.__popupDelay : 10000); } // no analytics: no cookie notice needed
    else if (c === 'accepted' || c === 'declined') { if (c === 'accepted') loadGA(); showPopup(window.__popupDelay !== undefined ? window.__popupDelay : 10000); }
    else cookie.hidden = false;
    $$('[data-cookie-settings]').forEach(function (b) {
      b.addEventListener('click', function () { cookie.hidden = false; $('[data-consent="accepted"]', cookie).focus(); });
    });
  }
})();
