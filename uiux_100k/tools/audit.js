// 전 화면 전수 검사: axe-core(WCAG 2.2 AA) + 글자 대비(그림 속 글자 포함) + 글자 크기 + 누르는 영역 + 넘침 + 콘솔 오류
// 사용: node tools/audit.js [dist/index.html] [results/audit.json] [--quick]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const file = path.resolve(process.argv[2] || path.join(root, 'dist/index.html'));
const out = path.resolve(process.argv[3] || path.join(root, 'results/audit.json'));
const quick = process.argv.includes('--quick');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

// 시작 상태 두 가지: 처음 쓰는 사람 / 3일 진행한 사람(복습·틀린 퀴즈·메모 있음)
const ymd = d => d.toISOString().slice(0, 10);
const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); return ymd(d); };
const SEED = {
  fresh: { v: 1, t: 1, done: {}, pos: {}, quiz: {}, checks: {}, notes: {}, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '' },
  mid: { v: 1, t: 1, done: { d01: ago(4), d02: ago(3), d03: ago(1) }, pos: { d04: 2 }, quiz: { d01: 'wrong', d02: 'right' }, checks: {}, notes: { d01: '앱바 제목을 바꾸고 나머지는 그대로' }, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '' },
};

function inPage() {
  // 브라우저 안에서 실행: 자체 측정
  const res = { contrast: [], small: [], target: [], overflow: [] };
  const parse = c => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = ({ r, g, b }) => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const over = (top, bot) => ({ r: top.r * top.a + bot.r * (1 - top.a), g: top.g * top.a + bot.g * (1 - top.a), b: top.b * top.a + bot.b * (1 - top.a), a: 1 });
  const anim = el => { for (let e = el; e && e.nodeType === 1; e = e.parentElement) if (e.getAnimations && e.getAnimations().some(a => a.playState === 'running')) return true; return false; };
  const vis = el => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false; for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; if (e.hidden) return false; } return true; };
  const htmlBg = el => { let stack = []; for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); const c = parse(s.backgroundColor); if (c && c.a > 0) { stack.push(c); if (c.a >= 1) break; } if (s.backgroundImage && s.backgroundImage !== 'none' && !/gradient/.test(s.backgroundImage)) return null; } let base = { r: 255, g: 255, b: 255, a: 1 }; if (matchMedia('(prefers-color-scheme: dark)').matches) { const b = parse(getComputedStyle(document.body).backgroundColor); if (b) base = { ...b, a: 1 }; } for (let i = stack.length - 1; i >= 0; i--) base = over(stack[i], base); return base; };
  const label = el => (el.id ? '#' + el.id : '') + '.' + String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className).split(' ').filter(Boolean).slice(0, 2).join('.') + ' "' + (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 24) + '"';
  // 1) HTML 글자
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode; if (!t.textContent.trim()) continue; const el = t.parentElement; if (!el || seen.has(el) || el.closest('svg')) continue; seen.add(el);
    if (!vis(el) || el.closest('[aria-hidden="true"]') || anim(el)) continue;
    if (el.closest('button:disabled,[aria-disabled="true"]')) continue; // WCAG 1.4.3: 비활성 요소는 대비 예외
    const s = getComputedStyle(el), px = parseFloat(s.fontSize), bold = +s.fontWeight >= 700;
    if (px < 15) res.small.push({ el: label(el), px: +px.toFixed(1) });
    const fg = parse(s.color), bg = htmlBg(el); if (!fg || !bg) continue;
    let op = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) op *= +getComputedStyle(e).opacity;
    const f = over({ ...fg, a: fg.a * op }, bg), r = ratio(f, bg), need = (px >= 24 || (bold && px >= 18.66)) ? 3 : 4.5;
    if (r < need - 0.005) res.contrast.push({ el: label(el), ratio: +r.toFixed(2), need, px: +px.toFixed(1) });
  }
  // 2) 그림(SVG) 속 글자: 실제 렌더 크기와 바로 아래 도형과의 대비
  document.querySelectorAll('svg text').forEach(tx => {
    if (!vis(tx.ownerSVGElement)) return; const svg = tx.ownerSVGElement; const m = tx.getScreenCTM(); if (!m) return;
    const fsz = parseFloat(getComputedStyle(tx).fontSize) * Math.hypot(m.a, m.b);
    if (getComputedStyle(tx).display === 'none') return; // 안 보이는 글자(홈 미리보기 그림은 글자를 숨김)
    if (fsz < 11) res.small.push({ el: 'svg ' + label(tx), px: +fsz.toFixed(1), svg: true });
    const bb = tx.getBBox(), pt = svg.createSVGPoint(); pt.x = bb.x + bb.width / 2; pt.y = bb.y + bb.height / 2; const sp = pt.matrixTransform(m);
    const shapes = [...svg.querySelectorAll('rect,circle,path,ellipse,polygon')]; let under = [];
    for (const sh of shapes) { if (!(sh.compareDocumentPosition(tx) & Node.DOCUMENT_POSITION_FOLLOWING)) continue; const cs = getComputedStyle(sh); if (cs.fill === 'none' || cs.display === 'none') continue; const sm = sh.getScreenCTM(); if (!sm) continue; const lp = sp.matrixTransform(sm.inverse()); try { if (sh.isPointInFill(lp)) under.push(sh); } catch (e) {} }
    let bg = htmlBg(svg.parentElement); if (!bg) return;
    for (const sh of under) { const cs = getComputedStyle(sh); const c = parse(cs.fill); if (!c) continue; let op = +cs.opacity * +cs.fillOpacity; for (let g = sh.parentElement; g && g !== svg; g = g.parentElement) op *= +getComputedStyle(g).opacity; bg = over({ ...c, a: c.a * op }, bg); }
    { // 2-1) 그림 글자 잘림: 글자 상자가 그림 틀(뷰박스) 또는 잘라내는 부모 밖으로 나가면 문제
      const tr = tx.getBoundingClientRect(); let cl = svg.getBoundingClientRect(); cl = { l: cl.left, t: cl.top, r: cl.right, b: cl.bottom };
      for (let e = svg.parentElement; e && e !== document.body; e = e.parentElement) { const s2 = getComputedStyle(e); if (s2.overflow !== 'visible') { const er = e.getBoundingClientRect(); cl = { l: Math.max(cl.l, er.left), t: Math.max(cl.t, er.top), r: Math.min(cl.r, er.right), b: Math.min(cl.b, er.bottom) }; break; } }
      if (tx.textContent.trim() && tr.width > 0 && getComputedStyle(tx).display !== 'none' && (tr.left < cl.l - 2.5 || tr.right > cl.r + 2.5 || tr.top < cl.t - fsz * 0.35 || tr.bottom > cl.b + fsz * 0.35)) res.overflow.push({ el: 'svgclip ' + label(tx), text: tx.textContent.trim().slice(0, 20), out: Math.round(Math.max(cl.l - tr.left, tr.right - cl.r, cl.t - tr.top, tr.bottom - cl.b)) });
    }
    if (tx.classList.contains('tl')) return; // 예외: 저대비 시연용 그림 글자(이유는 PLAN.md)
    const cs = getComputedStyle(tx), fg = parse(cs.fill); if (!fg) return; const f = over({ ...fg, a: fg.a * +cs.fillOpacity * +cs.opacity }, bg);
    const r = ratio(f, bg), bold = +cs.fontWeight >= 700, need = (fsz >= 24 || (bold && fsz >= 18.66)) ? 3 : 4.5;
    if (r < need - 0.005) res.contrast.push({ el: 'svg ' + label(tx), ratio: +r.toFixed(2), need, px: +fsz.toFixed(1), svg: true });
  });
  // 3) 누르는 영역
  document.querySelectorAll('button,a[href],[role=button],input,textarea,select,summary,[tabindex="0"]').forEach(el => {
    if (!vis(el)) return; const r = el.getBoundingClientRect();
    if (el.classList.contains('term')) return; // 통합(12-26): 문장 속 용어 버튼은 WCAG 2.5.8 '문장 안 대상' 예외. 규칙을 약하게 한 것이므로 REPORT·INTEGRATED에 기록
    if (r.width < 43.5 || r.height < 43.5) res.target.push({ el: label(el), w: Math.round(r.width), h: Math.round(r.height) });
  });
  // 3-1) 빈 화면·찌그러짐: 학습 화면 본문이 화면 폭의 80% 미만이거나 글자가 거의 없으면 문제
  const pl = document.getElementById('player'), sc = document.getElementById('screen');
  if (pl && !pl.hidden && sc) { const r = sc.getBoundingClientRect(); if (r.width < innerWidth * 0.8 || sc.textContent.trim().length < 20) res.overflow.push({ el: 'BLANK #screen', w: Math.round(r.width), text: sc.textContent.trim().length }); }
  // 4) 넘침: 문서 가로 스크롤, 잘린 글자(말줄임 의도 제외)
  const de = document.documentElement; if (de.scrollWidth > de.clientWidth + 1) res.overflow.push({ el: 'document', sw: de.scrollWidth, cw: de.clientWidth });
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('svg,.vh') || !vis(el)) return; const s = getComputedStyle(el);
    if ((s.overflowX === 'hidden' || s.overflowX === 'clip') && el.scrollWidth > el.clientWidth + 1 && s.textOverflow !== 'ellipsis' && el.textContent.trim()) res.overflow.push({ el: label(el), sw: el.scrollWidth, cw: el.clientWidth });
    const r = el.getBoundingClientRect(); if (r.right > innerWidth + 1 && !el.closest('.tw') && s.position !== 'fixed') res.overflow.push({ el: label(el), right: Math.round(r.right), vw: innerWidth });
  });
  return res;
}

(async () => {
  const browser = await chromium.launch();
  const configs = [];
  const only = (process.argv.find(x => x.startsWith('--scheme=')) || '').slice(9);
  for (const scheme of (only ? [only] : ['light', 'dark'])) for (const fsIdx of (quick ? [0] : [0, 1, 2])) for (const w of (quick ? [390] : (process.argv.find(x => x.startsWith('--width=')) ? [+process.argv.find(x => x.startsWith('--width=')).slice(8)] : [390, 360, 320]))) configs.push({ scheme, fsIdx, w });
  const all = []; const errors = [];
  for (const c of configs) {
    const ctx = await browser.newContext({ viewport: { width: c.w, height: 844 }, colorScheme: c.scheme, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error' && !/fonts\.googleapis|fonts\.gstatic|ERR_|net::/.test(m.text())) errors.push({ cfg: c, msg: m.text() }); });
    page.on('pageerror', e => errors.push({ cfg: c, msg: String(e) }));
    const states = [];
    const load = async (seed, hash) => { await page.goto('about:blank'); await page.goto('file://' + file + (hash || '')); await page.evaluate(([s, f]) => { localStorage.setItem('malro-v1', JSON.stringify({ ...s, fs: f })); }, [seed, c.fsIdx]); await page.goto('about:blank'); await page.goto('file://' + file + (hash || '')); await page.waitForTimeout(120); };
    // 홈 두 상태
    for (const sk of ['fresh', 'mid']) { await load(SEED[sk], ''); states.push({ name: `home-${sk}`, run: true }); all.push(await check(page, c, `home-${sk}`)); }
    // 하루 전 화면
    await load(SEED.mid, '');
    const days = await page.evaluate(() => JSON.parse(document.getElementById('course').textContent).days.map(d => d.id));
    for (const id of days) {
      await page.evaluate(id => { location.hash = id; }, id); await page.waitForTimeout(60);
      const n = await page.locator('#segs i').count();
      await page.locator('#cnt').click(); await page.locator('#sheet [data-go="0"]').click();
      for (let i = 0; i < n; i++) {
        if (i) await page.locator('#next').click();
        await page.waitForTimeout(380);
        all.push(await check(page, c, `${id}-s${i + 1}`));
      }
      await page.evaluate(() => { location.hash = 'home'; }); await page.waitForTimeout(40);
    }
    // 복습 화면, 완료 화면
    await load(SEED.mid, '');
    const rv = page.locator('#rv, #rvf, [data-review], .rvt'); if (await rv.count()) { await rv.first().click(); await page.waitForTimeout(200); all.push(await check(page, c, 'review')); }
    // 숙제 화면: 실습 탭, 암기 탭(정답 전부 펼침)
    await load(SEED.mid, ''); if (await page.locator('#hwb').count()) { await page.locator('#hwb').click(); await page.waitForTimeout(150); all.push(await check(page, c, 'hw-p'));
      await page.locator('[data-ht="m"]').click(); await page.evaluate(() => document.querySelectorAll('[data-ho]').forEach(b => b.click())); await page.waitForTimeout(150); all.push(await check(page, c, 'hw-m')); }
    await load(SEED.mid, '#d04'); const n4 = await page.locator('#segs i').count(); await page.locator('#cnt').click(); await page.locator('#sheet [data-go="0"]').click(); for (let i = 0; i < n4 - 1; i++) await page.locator('#next').click(); await page.waitForTimeout(200); await page.locator('#next').click(); await page.waitForTimeout(800); all.push(await check(page, c, 'finish'));
    await ctx.close();
    process.stdout.write(`. ${c.scheme}/fs${c.fsIdx}/${c.w} `);
  }
  async function check(page, c, name) {
    await page.addScriptTag({ content: AXE }).catch(() => {});
    await page.waitForFunction(() => document.getAnimations().every(a => a.playState !== 'running' || (a.effect && a.effect.getTiming().iterations === Infinity)), null, { timeout: 1500 }).catch(() => {}); // 전환 중간 측정 방지
    const ax = await page.evaluate(async () => { const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations'] }); return r.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, targets: v.nodes.slice(0, 4).map(n => n.target.join(' ')) })); });
    const own = await page.evaluate(inPage);
    return { cfg: `${c.scheme}/fs${c.fsIdx}/${c.w}`, name, axe: ax, ...own };
  }
  await browser.close();
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const sum = { states: all.length, axe: 0, contrast: 0, small: 0, smallSvg: 0, target: 0, overflow: 0, consoleErrors: errors.length, byRule: {} };
  for (const s of all) { for (const v of s.axe) { sum.axe += v.n; sum.byRule['axe:' + v.id] = (sum.byRule['axe:' + v.id] || 0) + v.n; } sum.contrast += s.contrast.length; sum.small += s.small.filter(x => !x.svg).length; sum.smallSvg += s.small.filter(x => x.svg).length; sum.target += s.target.length; sum.overflow += s.overflow.length; }
  fs.writeFileSync(out, JSON.stringify({ file, when: new Date().toISOString(), sum, errors, states: all }, null, 1));
  console.log('\n' + JSON.stringify(sum, null, 1));
})();
