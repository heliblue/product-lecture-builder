// 대표 화면 스냅샷. 사용: node tools/snap.js [dist/index.html] [출력폴더] [scale]
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const file = 'file://' + path.resolve(process.argv[2] || 'dist/index.html'); const out = path.resolve(process.argv[3] || 'results/shots'); const dsf = +(process.argv[4] || 1);
fs.mkdirSync(out, { recursive: true });
const ymd = d => d.toISOString().slice(0, 10); const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); return ymd(d); };
const base = { v: 1, t: 1, done: {}, pos: {}, quiz: {}, checks: {}, notes: {}, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '' };
const mid = { ...base, done: { d01: ago(4), d02: ago(3), d03: ago(1) }, quiz: { d01: 'wrong' }, notes: { d04: '' } };
const SH = [
  ['01_home_fresh', base, '', 'light'], ['02_home_mid', mid, '', 'light'], ['03_d01_s1', base, '#d01', 'light', 0], ['04_d01_parts', base, '#d01', 'light', 2],
  ['05_d02_practice', mid, '#d02', 'light', 4], ['06_d04_s1', mid, '#d04', 'light', 0], ['07_d05_last', mid, '#d05', 'light', -1], ['08_d05_last_fs2', { ...mid, fs: 2 }, '#d05', 'light', -1],
  ['09_d09_states_dark', mid, '#d09', 'dark', 3], ['10_home_dark', mid, '', 'dark'], ['11_sheet', mid, '#d03', 'light', 'sheet'], ['12_d15_check', mid, '#d15', 'light', 4],
  ['13_finish', mid, '#d04', 'light', 'finish'], ['14_review', mid, '', 'light', 'review'], ['15_d20_template', mid, '#d20', 'light', 5], ['16_home_fs2', { ...mid, fs: 2 }, '', 'light'],
];
(async () => { const b = await chromium.launch();
  for (const [name, seed, hash, scheme, at] of SH) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: dsf, colorScheme: scheme }); const p = await ctx.newPage();
    await p.goto(file); await p.evaluate(s => localStorage.setItem('malro-v1', JSON.stringify(s)), seed); await p.goto('about:blank'); await p.goto(file + hash); await p.waitForTimeout(300);
    if (at === 'review') { await p.click('#rv, #rvf'); }
    else if (at === 'sheet') { await p.click('#cnt'); }
    else if (at === 'finish') { await p.click('#cnt'); const n = await p.locator('#sheet [data-go]').count(); await p.click(`#sheet [data-go="${n - 1}"]`); await p.waitForTimeout(200); await p.click('#next'); await p.waitForTimeout(900); }
    else if (typeof at === 'number') { await p.click('#cnt'); const n = await p.locator('#sheet [data-go]').count(); await p.click(`#sheet [data-go="${at < 0 ? n + at : at}"]`); }
    await p.waitForTimeout(450); await p.screenshot({ path: path.join(out, name + '.png') }); await ctx.close();
  }
  await b.close(); console.log('shots', SH.length, out); })();
