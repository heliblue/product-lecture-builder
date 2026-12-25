// 전수 검사: 122화면 × 밝게/어둡게 × 글자 기본/최대 (+홈) → C1~C7
// 사용: node audit.js [출력 json] [빠르게:1]
const {chromium} = require('playwright');
const fs = require('fs');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const APP = 'file://' + require('path').resolve(__dirname, '../../app/index.html');
const OUT = process.argv[2] || 'audit.json';
const FAST = process.argv[3] === '1';

const probe = () => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && !e.closest('[hidden]'); };
  const out = {over: [], small: [], svgSmall: [], touch: [], squash: [], svgClip: [], len: 0};
  if (document.documentElement.scrollWidth > innerWidth) out.over.push('doc:' + document.documentElement.scrollWidth);
  for (const e of document.querySelectorAll('body *')) {
    if (!vis(e) || e.closest('svg')) continue;
    const r = e.getBoundingClientRect();
    if (r.right > 391.5 && !e.closest('.tw') && getComputedStyle(e).position !== 'fixed') {
      // 가로 스크롤 영역 안쪽은 제외
      let p = e.parentElement, sc = false; while (p) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') { sc = true; break; } p = p.parentElement; }
      if (!sc) out.over.push((e.id || e.className || e.tagName) + '');
    }
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && r.width < 30 && r.height > 80 && e.textContent.trim().length > 4) out.squash.push(Math.round(r.width) + 'x' + Math.round(r.height) + ':' + e.textContent.trim().slice(0, 10));
    if (own) { const f = parseFloat(getComputedStyle(e).fontSize); if (f < 12) out.small.push(f.toFixed(1) + ':' + e.textContent.trim().slice(0, 14)); }
  }
  for (const t of document.querySelectorAll('svg text')) {
    if (!t.getClientRects().length || !t.textContent.trim() || t.closest('[hidden]')) continue;
    const m = t.getScreenCTM(); if (!m) continue;
    const px = parseFloat(getComputedStyle(t).fontSize) * m.a; if (px < 10) out.svgSmall.push(px.toFixed(1) + ':' + t.textContent.slice(0, 10));
    const sv = t.closest('svg').getBoundingClientRect(), tr = t.getBoundingClientRect();
    if (tr.left < sv.left - 1 || tr.right > sv.right + 1 || tr.top < sv.top - 1 || tr.bottom > sv.bottom + 1) out.svgClip.push((t.closest('[data-fig]')?.dataset.fig || '') + ':' + t.textContent.trim().slice(0, 10));
  }
  for (const e of document.querySelectorAll('button,a[href],input,select,textarea,[role=button],[role=checkbox],[role=tab],[role=switch]')) {
    if (!vis(e)) continue; const r = e.getBoundingClientRect();
    if (e.type === 'hidden' || e.classList.contains('term')) continue; // 문장 속 용어 버튼은 WCAG 2.5.8 '문장 안' 예외
    if (r.width < 44 || r.height < 44) out.touch.push(`${Math.round(r.width)}x${Math.round(r.height)}:${(e.id || e.className || e.tagName)}:${(e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 10)}`);
  }
  const st = document.getElementById('stage');
  out.len = st && !document.getElementById('player').hidden ? st.scrollHeight : document.documentElement.scrollHeight;
  return out;
};

(async () => {
  const b = await chromium.launch();
  const res = {renders: 0, over: [], small: [], svgSmall: [], touch: [], squash: [], svgClip: [], long: [], axe: [], errs: [], tAxe: 0};
  const combos = FAST ? [['light', 0]] : [['light', 0], ['dark', 0], ['light', 2], ['dark', 2]];
  for (const [scheme, f] of combos) {
    const ctx = await b.newContext({viewport: {width: +(process.env.W || 390), height: +(process.env.H || 844)}, reducedMotion: 'reduce', colorScheme: scheme});
    await ctx.addInitScript(f => { if (!localStorage.getItem('malro-v1')) localStorage.setItem('malro-v1', JSON.stringify({v: 1, t: 1, coach: 1, fs: f})); }, f);
    const p = await ctx.newPage();
    p.on('pageerror', e => res.errs.push(e.message)); p.on('console', m => m.type() === 'error' && res.errs.push(m.text()));
    await p.goto(APP); await p.waitForTimeout(400);
    await p.addScriptTag({content: AXE});
    const tag0 = `${scheme}/fs${f}`;
    const check = async tag => {
      res.renders++;
      const r = await p.evaluate(probe);
      for (const k of ['over', 'small', 'svgSmall', 'touch', 'squash', 'svgClip']) for (const x of new Set(r[k])) res[k].push(tag + ' ' + x);
      if (scheme === 'light' && f === 0 && r.len > 1266) res.long.push(tag + ' ' + r.len);
      const t = Date.now();
      const ax = await p.evaluate(async () => { const r = await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}, resultTypes: ['violations']}); return r.violations.filter(v => v.impact === 'serious' || v.impact === 'critical' || v.id === 'color-contrast').map(v => v.id + '(' + v.impact + ')×' + v.nodes.length + ' ' + v.nodes.slice(0, 2).map(n => n.target.join(' ')).join(' | ')); });
      res.tAxe += Date.now() - t;
      for (const x of ax) res.axe.push(tag + ' ' + x);
    };
    await check(tag0 + ' home');
    for (let d = 1; d <= 20; d++) {
      const id = 'd' + String(d).padStart(2, '0');
      await p.evaluate(i => { location.hash = i; }, id); await p.waitForTimeout(120);
      const n = await p.$$eval('#sl [data-go]', x => x.length);
      for (let i = 0; i < n; i++) {
        await p.click('#segb'); await p.click(`#sl [data-go="${i}"]`); await p.waitForTimeout(40);
        await check(`${tag0} ${id}/${i}`);
      }
    }
    await ctx.close();
  }
  await b.close();
  const sum = {renders: res.renders, C1_over: res.over.length, C1_squash: res.squash.length, C2_small: res.small.length, C2_svg: res.svgSmall.length, C2_svgClip: res.svgClip.length, C3C4_axe: res.axe.length, C5_touch: res.touch.length, C6_errs: res.errs.length, C7_long: res.long.length, axeSec: Math.round(res.tAxe / 1000)};
  fs.writeFileSync(OUT, JSON.stringify({sum, ...res}, null, 1));
  console.log(JSON.stringify(sum));
})();
