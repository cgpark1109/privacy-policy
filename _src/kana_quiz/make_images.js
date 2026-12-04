// Renders ko/japanese/kana-quiz/og-image.png (1200×630) and apple-touch-icon.png (180×180).
// Not part of the normal build: run `node _src/kana_quiz/make_images.js` from the repository root after changing the look.
const { chromium } = require('playwright');
const path = require('path');
const out = path.join(__dirname, '..', '..', 'ko', 'japanese', 'kana-quiz');
const FONT = '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&family=Noto+Sans+KR:wght@500;700&family=Noto+Sans+JP:wght@700&display=block" rel="stylesheet">';
const icon = (size) => `<div style="width:${size}px;height:${size}px;background:#3E6FD8;display:grid;place-items:center;border-radius:${size * 0.25}px;font-family:'Noto Sans JP';font-weight:700;color:#fff;font-size:${size * 0.58}px;line-height:1">あ</div>`;
const og = `<!DOCTYPE html><html><head><meta charset="utf-8">${FONT}<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:630px;font-family:'Noto Sans KR',sans-serif;color:#2B3155;
background:linear-gradient(160deg,#7FA6E6 0%,#C9C7F0 55%,#FDE3EC 100%);display:flex;align-items:center;justify-content:center}
.card{width:1080px;height:510px;background:rgba(255,255,255,.94);border-radius:44px;box-shadow:0 20px 50px rgba(43,49,85,.18);padding:56px 64px;display:flex;gap:56px;align-items:center}
.left{flex:1} h1{font-size:76px;line-height:1.1;margin-top:26px} h2{font-size:38px;color:#3E6FD8;margin-top:8px;font-weight:700}
p{font-size:28px;color:#565D80;margin-top:18px}
.grid{display:grid;grid-template-columns:repeat(2,190px);gap:16px}
.tile{height:150px;border-radius:28px;background:#F4F5FB;display:grid;place-items:center;font-family:'Noto Sans JP';font-size:84px;font-weight:700}
.tile.hi{background:#EAF0FD;border:4px solid #3E6FD8}
.tile.small{font-size:62px}
</style></head><body><div class="card"><div class="left">${icon(110)}<h1>가나 퀴즈</h1><h2>ひらがな · カタカナ</h2>
<p>히라가나부터 단어 읽기까지,<br>10단계로 익히는 일본어 문자</p></div>
<div class="grid"><div class="tile">か</div><div class="tile">カ</div><div class="tile hi">あ</div><div class="tile small">ねこ</div></div></div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  if (global.__route) await global.__route(p);
  await p.setContent(og, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'og-image.png') });
  await p.setViewportSize({ width: 180, height: 180 });
  await p.setContent(`<html><head>${FONT}</head><body style="margin:0;background:#3E6FD8">${icon(180).replace('border-radius:45px', 'border-radius:0')}</body></html>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'apple-touch-icon.png') });
  await b.close();
})();
