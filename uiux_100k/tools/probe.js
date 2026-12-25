// 추가 진단(점수와 무관한 참고 지표): 화면 길이(뷰포트 대비), axe best-practice, 포커스 표시 여부
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const file = path.resolve(process.argv[2] || 'dist/index.html'); const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.goto('file://' + file); await p.evaluate(() => localStorage.setItem('malro-v1', JSON.stringify({ v: 1, t: 1, done: {}, pos: {}, quiz: {}, checks: {}, notes: {}, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '' }))); await p.goto('about:blank'); await p.goto('file://' + file);
  const len = [], bp = {}, nofocus = new Set();
  const runBp = async (name) => { await p.addScriptTag({ content: AXE }); const v = await p.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['best-practice'] }, resultTypes: ['violations'] })).violations.map(x => [x.id, x.nodes.length, x.nodes[0].target.join(' ')])); for (const [id, n, t] of v) { bp[id] = bp[id] || { n: 0, ex: [] }; bp[id].n += n; if (bp[id].ex.length < 3) bp[id].ex.push(name + ' ' + t); } };
  await runBp('home');
  for (let d = 1; d <= 20; d++) { const id = 'd' + String(d).padStart(2, '0'); await p.evaluate(id => { location.hash = id; }, id); await p.waitForTimeout(80); await p.click('#cnt'); await p.click('#sheet [data-go="0"]');
    const n = await p.locator('#segs i').count();
    for (let i = 0; i < n; i++) { if (i) await p.click('#next'); await p.waitForTimeout(120);
      const r = await p.evaluate(() => { const s = document.getElementById('stage'); return +(s.scrollHeight / s.clientHeight).toFixed(2); }); len.push([`${id}-s${i + 1}`, r]);
      if (i === 0 || i === n - 1) await runBp(`${id}-s${i + 1}`);
      const nf = await p.evaluate(() => { const out = []; document.querySelectorAll('#player button:not([disabled]),#player input,#player textarea,#player summary,#player [tabindex="0"]').forEach(e => { if (!e.offsetParent) return; e.focus({ preventScroll: true }); const s = getComputedStyle(e); if (document.activeElement === e && s.outlineStyle === 'none' && s.boxShadow === 'none') out.push(e.className || e.tagName); }); return out; }); nf.forEach(x => nofocus.add(x));
    }
    await p.evaluate(() => { location.hash = 'home'; }); await p.waitForTimeout(50); }
  await b.close();
  const over = len.filter(x => x[1] > 1.5); len.sort((a, c) => c[1] - a[1]);
  const out = { screens: len.length, over15: over.length, avg: +(len.reduce((a, x) => a + x[1], 0) / len.length).toFixed(2), longest: len.slice(0, 12), bestPractice: bp, noFocusStyle: [...nofocus] };
  fs.writeFileSync('results/probe.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1)); })();
