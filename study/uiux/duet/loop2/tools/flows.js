// 과제 시나리오 자동 재생 (C8 시나리오 6개 + C9 첫 화면 시간 + C11 옛 데이터 호환)
const {chromium} = require('playwright');
// file:// 에서는 Chromium이 새로고침 직전 localStorage 쓰기를 가끔 잃어버림(시험 환경 흔들림, http에서는 16/16 정상).
// 그래서 내장 정적 서버(http://127.0.0.1)로 연다
const http = require('http'), fsx = require('fs'), APPDIR = require('path').resolve(__dirname, '../../app');
const srv = http.createServer((q, r) => { const f = require('path').join(APPDIR, decodeURIComponent(q.url.split('?')[0].split('#')[0]) === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fsx.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': f.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream'}); r.end(d); }); }).listen(0);
const APP = 'http://127.0.0.1:' + srv.address().port + '/index.html';
const ds = n => { const x = new Date(); x.setDate(x.getDate() - n); return x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0') + '-' + String(x.getDate()).padStart(2, '0'); };
const st = p => p.evaluate(() => JSON.parse(localStorage.getItem('malro-v1') || '{}'));
const res = [];
const ok = (name, cond, note = '') => { res.push([cond ? 'PASS' : 'FAIL', name, note]); };

(async () => {
  const b = await chromium.launch();
  const fresh = async (seed, scheme = 'light') => {
    const ctx = await b.newContext({viewport: {width: 390, height: 844}, reducedMotion: 'reduce', colorScheme: scheme});
    if (seed) await ctx.addInitScript(s => { if (!localStorage.getItem('malro-v1')) localStorage.setItem('malro-v1', s); }, JSON.stringify(seed));
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.goto(APP); await p.waitForTimeout(300);
    return {p, ctx, errs};
  };

  // F1 첫 방문: 홈 → 시작 → D1 끝까지 '다음'만 눌러 완료
  {
    const {p, ctx, errs} = await fresh(null);
    let taps = 0;
    await p.click('#go'); taps++; await p.waitForTimeout(150);
    if (await p.isVisible('#coachOk')) { await p.click('#coachOk'); taps++; }
    for (let k = 0; k < 15; k++) {
      const t = await p.textContent('#next'); await p.click('#next'); taps++; await p.waitForTimeout(80);
      if (t.includes('완료')) break;
    }
    const s = await st(p);
    ok('F1 첫 방문 D1 완료', !!(s.done && s.done.d01) && await p.isVisible('#fin'), `탭 ${taps}번`);
    await p.click('#fhome'); await p.waitForTimeout(150);
    ok('F1b 완료 후 홈 복귀', await p.isVisible('#homeV'));
    ok('F1c 오류 없음', errs.length === 0, errs.slice(0, 2).join(' / '));
    await ctx.close();
  }
  // F2 새로고침 후 이어 하기: D3 4번째 화면에서 새로고침 → 이어 하기 1탭
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1, done: {d01: ds(2), d02: ds(1)}});
    await p.click('#go'); await p.waitForTimeout(150);
    for (let k = 0; k < 3; k++) { await p.click('#next'); await p.waitForTimeout(60); }
    const h1 = await p.textContent('#screen h2');
    await p.reload(); await p.waitForTimeout(300);
    const direct = await p.isVisible('#player');
    const hA = direct ? await p.textContent('#screen h2') : '';
    await p.goto(APP.split('#')[0] + '#home'); await p.waitForTimeout(300);
    await p.click('#go'); await p.waitForTimeout(150);
    const h2 = await p.textContent('#screen h2');
    ok('F2 새로고침 유지 + 앱 다시 열면 이어 하기 1탭', (!direct || hA === h1) && h1 === h2, `${h1} → 새로고침 ${hA || '홈'} → 이어 하기 ${h2}`);
    await ctx.close();
  }
  // F3 되돌리기: 완료 직후 '완료 취소'로 되돌림
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1});
    await p.click('#go'); await p.waitForTimeout(150);
    for (let k = 0; k < 15; k++) { const t = await p.textContent('#next'); await p.click('#next'); await p.waitForTimeout(60); if (t.includes('완료')) break; }
    const a = !!(await st(p)).done.d01;
    await p.click('#fundo'); await p.waitForTimeout(150);
    const s = await st(p);
    ok('F3 완료 되돌리기', a && !(s.done && s.done.d01));
    await ctx.close();
  }
  // F4 완료 기록 고치기: 켜고 D2 체크 → 다시 해제 → 끄기, 토스트 되돌리기
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1, done: {d01: ds(1)}});
    await p.click('#edb'); await p.click('[data-tg="d02"]'); await p.waitForTimeout(80);
    const on = !!(await st(p)).done.d02;
    await p.click('[data-tg="d02"]'); await p.waitForTimeout(80);
    const off = !(await st(p)).done.d02;
    await p.click('[data-tg="d01"]'); await p.waitForTimeout(80);
    const un = !(await st(p)).done.d01;
    await p.click('#tact'); await p.waitForTimeout(80);
    const back = !!(await st(p)).done.d01;
    await p.click('#edb');
    ok('F4 완료 기록 고치기·되돌리기', on && off && un && back, `${on}${off}${un}${back}`);
    await ctx.close();
  }
  // F5 복습: 답을 먼저 써야 정답이 보임
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1, done: {d01: ds(8), d02: ds(4), d03: ds(3), d04: ds(1)}, quiz: {d02: 'wrong'}});
    await p.click('#rv'); await p.waitForTimeout(200);
    const hasInput = !!(await p.$('[data-ra]'));
    if (hasInput) await p.fill('[data-ra]', '테스트 답');
    const s0 = await p.isVisible('[data-rs]');
    if (s0) await p.click('[data-rs]');
    await p.waitForTimeout(100);
    const s = await st(p);
    ok('F5 복습 답 먼저 쓰기·저장', hasInput && s.ans && Object.values(s.ans).includes('테스트 답'));
    await ctx.close();
  }
  // F5b 어제 퀴즈 자기 채점 + 오늘의 복습 퀴즈 바로가기: 누르면 오류 없이 반영 (11:21 버튼 속성 충돌 사고 재발 방지)
  {
    const {p, ctx, errs} = await fresh({v: 1, t: 1, coach: 1});
    await p.evaluate(() => location.hash = 'd03'); await p.waitForTimeout(250);
    await p.click('[data-yr]'); await p.waitForTimeout(100); await p.click('button[data-qz="right"]'); await p.waitForTimeout(200);
    const q = (await st(p)).quiz || {};
    await p.evaluate(() => location.hash = 'd07'); await p.waitForTimeout(250);
    const n = await p.$$eval('#sl [data-go]', x => x.length); await p.click('#segb'); await p.click(`#sl [data-go="${n - 1}"]`); await p.waitForTimeout(150);
    await p.click('[data-rq]'); await p.waitForTimeout(300);
    const h = await p.evaluate(() => location.hash + ' ' + document.querySelector('#screen h2').textContent);
    ok('F5b 어제 퀴즈 채점·복습 퀴즈 이동', q.d02 === 'right' && /d05 1주차 복습/.test(h) && !errs.length, h + (errs.length ? ' 오류 ' + errs[0] : ''));
    await ctx.close();
  }
  // F6 글자 크기: 바꾸면 저장되고 새로고침 후 유지
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1});
    await p.waitForFunction(() => typeof document.getElementById('fsBtn').onclick === 'function'); // 처리기 연결 전 클릭이 빠지는 시험 쪽 흔들림 방지
    await p.click('#fsBtn'); await p.waitForTimeout(50); await p.click('#fsBtn'); await p.waitForTimeout(80);
    await p.reload(); await p.waitForTimeout(300);
    const v = await p.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--fs').trim());
    ok('F6 글자 크기 저장·유지', (await st(p)).fs === 2 && v === '1.25', 'fs=' + v);
    await ctx.close();
  }
  // F7 화면 목록 시트: 열기 → 5번째로 이동 → Esc로 닫힘
  {
    const {p, ctx} = await fresh({v: 1, t: 1, coach: 1});
    await p.click('#go'); await p.waitForTimeout(150);
    await p.click('#segb'); const open = await p.isVisible('#sheet');
    await p.click('#sl [data-go="4"]'); await p.waitForTimeout(80);
    const cnt = await p.textContent('#cnt');
    await p.click('#segb'); await p.keyboard.press('Escape'); await p.waitForTimeout(80);
    ok('F7 화면 목록으로 이동·Esc 닫기', open && cnt.startsWith('5') && !(await p.isVisible('#sheet')), cnt);
    await ctx.close();
  }
  // C11 옛 데이터 호환: 1차 루프 이전 형식(필드 일부만)으로 열기
  {
    const {p, ctx, errs} = await fresh({v: 1, done: {d01: '2026-12-01', d02: '2026-12-02'}, pos: {d03: 2}});
    const txt = await p.textContent('#homeV');
    ok('C11 옛 데이터로 열기', errs.length === 0 && /2\s*\/\s*20|2일/.test(txt), errs.join(' / ').slice(0, 80));
    await ctx.close();
  }
  // C9 첫 화면 표시 시간 (3회 중앙값)
  {
    const t = [];
    for (let k = 0; k < 3; k++) {
      const ctx = await b.newContext({viewport: {width: 390, height: 844}}); const p = await ctx.newPage();
      await p.goto(APP); await p.waitForTimeout(200);
      t.push(await p.evaluate(() => Math.round((performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || -1)));
      await ctx.close();
    }
    t.sort((a, c) => a - c);
    ok('C9 첫 화면 1초 미만', t[1] > 0 && t[1] < 1000, `FCP ${t.join('/')}ms (중앙 ${t[1]})`);
  }
  await b.close();
  for (const r of res) console.log(r.join(' | '));
  console.log('PASS', res.filter(r => r[0] === 'PASS').length + '/' + res.length); srv.close();
})();
