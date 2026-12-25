// R7(전)과 최종(후)을 같은 상태로 찍어 비교 이미지를 만든다. 사용: node tools/beforeafter.js 출력폴더
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const out = path.resolve(process.argv[2] || 'results/ba'); fs.mkdirSync(out, { recursive: true });
const ymd = n => { const d = new Date(); d.setDate(d.getDate() - n); return d.toISOString().slice(0, 10); };
const seed = (pos, extra = {}) => ({ v: 1, t: 1, done: { d01: ymd(3), d02: ymd(2), d03: ymd(1) }, pos, quiz: { d01: 'wrong' }, checks: {}, notes: {}, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '', ...extra });
const shots = [['home', '#home', {}, 0], ['d04_quiz', '#d04', {}, 0], ['d02_practice', '#d02', {}, 4], ['d05_last', '#d05', {}, 7], ['d11_figs', '#d11', {}, 2], ['review', '#home', {}, -1]];
(async () => { const b = await chromium.launch();
  for (const [tag, file] of [['before', 'baseline_R7.html'], ['after', 'dist/index.html']]) {
    const f = 'file://' + path.resolve(file);
    for (const [name, hash, pos, nx] of shots) { const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
      await p.goto(f); await p.evaluate(s => localStorage.setItem('malro-v1', JSON.stringify(s)), seed(pos)); await p.goto('about:blank'); await p.goto(f + hash); await p.waitForTimeout(500);
      if (nx < 0) { await p.click('#rv, #rvf'); await p.waitForTimeout(400); } for (let i = 0; i < nx; i++) { await p.click('#next'); await p.waitForTimeout(250); }
      if (name === 'd02_practice') { const t = p.locator('[data-tk]'); if (await t.count()) await t.fill('가격을 크게 해 줘'); const r = p.locator('[data-think]'); if (await r.count()) { await r.first().click(); await p.waitForTimeout(300); } }
      await p.evaluate(() => { const s = document.getElementById('stage'); if (s) s.scrollTop = 0; }); await p.waitForTimeout(300);
      await p.screenshot({ path: path.join(out, `${name}_${tag}.png`) }); await p.close(); } }
  await b.close(); })();
