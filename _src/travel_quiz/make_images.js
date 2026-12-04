// Renders play/travel-japanese-quiz/og-image.png (1200×630) and apple-touch-icon.png (180×180).
// Not part of the normal build: run `node _src/travel_quiz/make_images.js` from the repository root after changing the look.
const { chromium } = require('playwright');
const path = require('path');
const out = path.join(__dirname, '..', '..', 'play', 'travel-japanese-quiz');
const FONT = '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&family=Noto+Sans+KR:wght@500;700&family=Noto+Sans+JP:wght@700&display=block" rel="stylesheet">';
const icon = (size) => `<div style="width:${size}px;height:${size}px;background:#0E9F8E;display:grid;place-items:center;border-radius:${size * 0.25}px;font-family:'Noto Sans JP';font-weight:700;color:#fff;font-size:${size * 0.58}px;line-height:1">旅</div>`;
const og = `<!DOCTYPE html><html><head><meta charset="utf-8">${FONT}<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:630px;font-family:'Noto Sans KR',sans-serif;color:#2B3155;
background:linear-gradient(160deg,#7FA6E6 0%,#C9C7F0 55%,#FDE3EC 100%);display:flex;align-items:center;justify-content:center}
.card{width:1080px;height:510px;background:rgba(255,255,255,.94);border-radius:44px;box-shadow:0 20px 50px rgba(43,49,85,.18);padding:56px 64px;display:flex;gap:56px;align-items:center}
.left{flex:1} h1{font-size:76px;line-height:1.1;margin-top:26px} h2{font-size:38px;color:#0E9F8E;margin-top:8px;font-weight:700}
p{font-size:28px;color:#565D80;margin-top:18px}
.grid{display:grid;grid-template-columns:repeat(2,190px);gap:16px}
.tile{height:150px;border-radius:28px;background:#F4F5FB;display:grid;place-items:center;font-family:'Noto Sans JP';font-size:84px;font-weight:700}
.tile.hi{background:#E3F6F3;border:4px solid #0E9F8E}
.tile.small{font-size:62px}
</style></head><body><div class="card"><div class="left">${icon(110)}<h1>여행 회화 퀴즈</h1><h2>旅行の日本語</h2>
<p>공항부터 쇼핑까지,<br>10가지 상황으로 익히는 일본어 회화</p></div>
<div class="grid"><div class="tile">駅</div><div class="tile">円</div><div class="tile hi">旅</div><div class="tile small">どうぞ</div></div></div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  if (global.__route) await global.__route(p);
  await p.setContent(og, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'og-image.png') });
  await p.setViewportSize({ width: 180, height: 180 });
  await p.setContent(`<html><head>${FONT}</head><body style="margin:0;background:#0E9F8E">${icon(180).replace('border-radius:45px', 'border-radius:0')}</body></html>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'apple-touch-icon.png') });
  await b.close();
})();
