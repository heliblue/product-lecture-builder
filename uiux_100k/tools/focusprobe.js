// 키보드 Tab으로 이동했을 때 포커스 표시가 보이는지(outline 또는 box-shadow)
const { chromium } = require('playwright'); const path = require('path');
const file = path.resolve(process.argv[2] || 'dist/index.html');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } }); await p.goto('file://' + file);
  const res = [];
  for (const h of ['home', 'd03', 'd05']) { await p.evaluate(h => { location.hash = h; }, h); await p.waitForTimeout(300); await p.mouse.click(1, 1);
    for (let i = 0; i < 40; i++) { await p.keyboard.press('Tab'); const r = await p.evaluate(() => { const e = document.activeElement; if (!e || e === document.body) return null; const s = getComputedStyle(e); return [e.tagName + '.' + e.className, s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2, e.matches(':focus-visible')]; }); if (r) res.push([h, ...r]); } }
  await b.close(); const bad = res.filter(r => !r[2]); console.log('tab stops', res.length, 'no visible focus', bad.length, JSON.stringify([...new Set(bad.map(r => r[1]))])); })();
