// Renders favicon PNGs, apple-touch-icon and the OG/Twitter image from the logo SVG using Playwright.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const root = path.resolve(__dirname, '..');
const emb = 'data:image/png;base64,' + fs.readFileSync(root + '/assets/icons/logo-emblem-full.png').toString('base64');
const svg = `<div class="ic"><img src="${emb}"></div>`;
const svgFull = svg;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  async function shot(markup, w, h, out, transparent) {
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<style>html,body{margin:0;background:${transparent ? 'transparent' : '#fff'}}svg{display:block}.ic{width:${w}px;height:${h}px;background:#fff;border-radius:${Math.round(w*0.22)}px;display:grid;place-items:center}.ic img{width:84%;height:auto;display:block}</style>${markup}`);
    await p.screenshot({ path: out, omitBackground: !!transparent });
  }
  for (const s of [16, 32, 48, 192, 512]) await shot(svg, s, s, `${root}/assets/icons/icon-${s}.png`, true);
  await shot(svgFull, 180, 180, `${root}/assets/icons/apple-touch-icon.png`, false);
  fs.copyFileSync(`${root}/assets/icons/icon-48.png`, `${root}/assets/icons/favicon-48.png`);
  // OG / Twitter preview image: real garden photo + name
  const fontB = fs.readFileSync(root + '/assets/fonts/cormorant-garamond-latin-400-normal.woff2').toString('base64');
  const fontI = fs.readFileSync(root + '/assets/fonts/manrope-latin-wght-normal.woff2').toString('base64');
  const photo = fs.readFileSync(root + '/assets/photos/garden-entrance.jpg').toString('base64');
  await p.setViewportSize({ width: 1200, height: 630 });
  await p.setContent(`<style>@font-face{font-family:C;src:url(data:font/woff2;base64,${fontB})}@font-face{font-family:M;src:url(data:font/woff2;base64,${fontI})}
  body{margin:0;width:1200px;height:630px;background:#f8f5ef;display:grid;grid-template-columns:560px 1fr;font-family:M;color:#1c2620;overflow:hidden}
  .t{padding:0 50px 0 70px;display:flex;flex-direction:column;justify-content:center}.t .ic{width:150px;height:auto;background:none;margin:0 0 34px -6px}.t .ic img{width:100%}
  .k{font-weight:600;font-size:17px;letter-spacing:.26em;text-transform:uppercase;color:#7d5f2f;margin-bottom:20px}
  h1{font:400 76px/1 C;margin:0 0 22px;letter-spacing:-.01em}p{font-size:24px;margin:0;color:#3b453f;line-height:1.45}
  .ph{margin:40px 40px 0 0;border-radius:400px 400px 0 0;background:url(data:image/jpeg;base64,${photo}) center/cover}</style>
  <div class="t">${svg}<div class="k">Thoddoo · Maldives</div><h1>Thoddoo Garden Inn</h1><p>An affordable family guesthouse in a tropical garden</p></div><div class="ph"></div>`);
  await p.waitForTimeout(400);
  await p.screenshot({ path: root + '/assets/img/og-default.png' });
  await b.close();
})();
