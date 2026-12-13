// Renders favicon PNGs, apple-touch-icon and the OG/Twitter image from the logo SVG using Playwright.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const root = path.resolve(__dirname, '..');
const svg = fs.readFileSync(root + '/assets/icons/logo-mark.svg', 'utf8');
const svgFull = svg.replace('rx="16"', 'rx="0"');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  async function shot(markup, w, h, out, transparent) {
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<style>html,body{margin:0;background:${transparent ? 'transparent' : '#fff'}}svg{display:block;width:${w}px;height:${h}px}</style>${markup}`);
    await p.screenshot({ path: out, omitBackground: !!transparent });
  }
  for (const s of [16, 32, 48, 192, 512]) await shot(svg, s, s, `${root}/assets/icons/icon-${s}.png`, true);
  await shot(svgFull, 180, 180, `${root}/assets/icons/apple-touch-icon.png`, false);
  fs.copyFileSync(`${root}/assets/icons/icon-48.png`, `${root}/assets/icons/favicon-48.png`);
  // OG image (placeholder look until real photos exist)
  const fontB = fs.readFileSync(root + '/assets/fonts/cormorant-garamond-latin-600-normal.woff2').toString('base64');
  const fontI = fs.readFileSync(root + '/assets/fonts/inter-latin-wght-normal.woff2').toString('base64');
  await p.setViewportSize({ width: 1200, height: 630 });
  await p.setContent(`<style>@font-face{font-family:C;src:url(data:font/woff2;base64,${fontB})}@font-face{font-family:I;src:url(data:font/woff2;base64,${fontI})}
  body{margin:0;width:1200px;height:630px;background:linear-gradient(135deg,#123326,#1f4d3a 55%,#2f6b4f);color:#f6efe0;font-family:I;position:relative;overflow:hidden}
  .l{position:absolute;border-radius:60% 0 60% 0;background:rgba(246,239,224,.07)}
  .c{position:absolute;left:80px;top:150px}.c svg{width:120px;height:120px}
  h1{font:600 88px/1 C;margin:0 0 18px}p{font-size:30px;margin:0;opacity:.9}.t{color:#e8946d;letter-spacing:.18em;text-transform:uppercase;font-size:22px;margin-bottom:22px}</style>
  <div class="l" style="width:420px;height:420px;right:-60px;top:-80px;transform:rotate(20deg)"></div><div class="l" style="width:300px;height:300px;right:160px;bottom:-110px;transform:rotate(-30deg)"></div>
  <div class="c">${svg}<div style="margin-top:36px"><div class="t">Thoddoo · Maldives</div><h1>Thoddoo Garden Inn</h1><p>A family guesthouse in a tropical garden</p></div></div>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: root + '/assets/img/og-default.png' });
  await b.close();
})();
