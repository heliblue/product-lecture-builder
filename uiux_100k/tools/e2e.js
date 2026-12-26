// 기능 회귀 시나리오 테스트. 사용: node tools/e2e.js [dist/index.html]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const file = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'dist/index.html'));
const results = []; let page, ctx, browser;
const ok = (name, cond, info = '') => { results.push({ name, pass: !!cond, info }); console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${info ? '  · ' + info : ''}`); };
const S = () => page.evaluate(() => JSON.parse(localStorage.getItem('malro-v1') || 'null'));
const fresh = async (seed) => { await page.goto(file); await page.evaluate(s => { localStorage.clear(); if (s) localStorage.setItem('malro-v1', JSON.stringify(s)); }, seed || null); await page.goto('about:blank'); await page.goto(file); await page.waitForTimeout(150); };
const base = { v: 1, t: 1, done: {}, pos: {}, quiz: {}, checks: {}, notes: {}, seen: {}, fs: 0, coach: 1, rvd: {}, lv: {}, goal: '' };
const ymd = d => d.toISOString().slice(0, 10); const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); return ymd(d); };

(async () => {
  browser = await chromium.launch();
  ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(String(e) + ' @' + (e.stack||'').split('\n').slice(1,3).join(' '))); page.on('console', m => { if (m.type() === 'error' && !/fonts|net::/.test(m.text())) errs.push(m.text()); });

  // 1. 첫 화면 속도와 첫 행동
  const t0 = Date.now(); await page.goto(file); await page.waitForSelector('#go'); const tFirst = await page.evaluate(() => { const p = performance.getEntriesByType('paint').find(x => x.name === 'first-contentful-paint'); return p ? p.startTime : performance.now(); });
  ok('C8 첫 화면 그리기 1초 이내', tFirst < 1000, `${Math.round(tFirst)}ms`);
  const size = fs.statSync(path.resolve(process.argv[2] || path.join(__dirname, '..', 'dist/index.html'))).size;
  // 12-26 운영자 결정(D3′): 크기 기준은 빼고 첫 화면 1초만 남김. 크기는 기록용으로만 출력
  console.log(`INFO  파일 크기 ${size}B (R7 178242B 대비 +${(size / 178242 * 100 - 100).toFixed(1)}%, 판정 안 함)`);
  await fresh(null);
  ok('처음 사용자: 첫 행동 버튼 1개가 "1일차 시작하기"', /1일차/.test(await page.textContent('#go')));
  await page.click('#go'); await page.waitForTimeout(250);
  ok('시작하면 D1 플레이어가 열림', await page.isVisible('#player') && /D1/.test(await page.textContent('#ttl')));
  ok('주소가 #d01 (딥링크)', (await page.evaluate(() => location.hash)) === '#d01');
  ok('첫 사용 안내(코치)가 보임', await page.isVisible('#coach'));
  await page.click('#coachOk'); ok('코치 닫기 후 다시 안 보임', !(await page.isVisible('#coach')) && (await S()).coach === 1);

  // 2. 넘기기·포커스·위치 저장
  await page.click('#next'); await page.waitForTimeout(300);
  ok('다음 → 2번째 화면', /^2\//.test(await page.textContent('#cnt')));
  ok('화면 넘김 후 포커스가 제목(h2)', await page.evaluate(() => document.activeElement && document.activeElement.tagName === 'H2'));
  ok('위치 저장(pos)', (await S()).pos.d01 === 1);
  await page.keyboard.press('ArrowLeft'); await page.waitForTimeout(250); ok('키보드 ← 로 이전', /^1\//.test(await page.textContent('#cnt')));
  // 화면 목록 시트
  await page.click('#cnt'); ok('카운터 → 화면 목록 시트 열림', await page.isVisible('#sheet'));
  ok('시트 열리면 포커스가 시트 안', await page.evaluate(() => document.getElementById('sheet').contains(document.activeElement)));
  await page.keyboard.press('Escape'); ok('Esc로 시트 닫힘·포커스 복귀', !(await page.isVisible('#sheet')) && await page.evaluate(() => document.activeElement.id === 'cnt'));
  await page.click('#cnt'); await page.click('#sheet [data-go="3"]'); await page.waitForTimeout(300); ok('시트에서 4번째 화면으로 이동', /^4\//.test(await page.textContent('#cnt')));
  // 3. 뒤로가기·홈 복귀
  await page.click('#close'); await page.waitForTimeout(300); ok('‹ 홈 → 홈 화면', await page.isVisible('#homeV'));
  ok('홈 첫 행동이 "이어서 하기"', /이어서/.test(await page.textContent('#go')));
  await page.click('#go'); await page.waitForTimeout(300); ok('이어서 하기 → 저장된 위치(4번째)', /^4\//.test(await page.textContent('#cnt')));
  await page.goBack(); await page.waitForTimeout(300); ok('브라우저 뒤로가기 → 홈', await page.isVisible('#homeV'));

  // 4. 그림 이름 맞히기, 좋은 지시문 보기, 복사
  await page.evaluate(() => { location.hash = 'd01'; }); await page.waitForTimeout(250);
  await page.click('#cnt'); await page.click('#sheet [data-go="2"]'); await page.waitForTimeout(300);
  const qz = page.locator('[data-qz2]').first(); if (await qz.count()) { await qz.click(); await page.waitForTimeout(150); ok('이름 가리기 모드 켜짐', await page.locator('.fgrid.qz').count() > 0); const c1 = page.locator('[data-rvc]').first(); await c1.click(); await page.waitForTimeout(100); ok('카드 눌러 이름 확인', await page.locator('.fc.open').count() === 1); } else ok('이름 가리기 버튼 존재', false);
  await page.click('#cnt'); await page.click('#sheet [data-go="4"]'); await page.waitForTimeout(300);
  const th = page.locator('[data-think]').first(); if (await th.count()) { await page.fill('[data-tk]', '가격을 28px로');  await th.click(); await page.waitForTimeout(150); ok('좋은 지시문 보기 → 펼쳐짐', await page.locator('.box.good').count() > 0); ok('내 지시문이 좋은 지시문 옆에 보임', /28px/.test(await page.textContent('.mine'))); } else ok('좋은 지시문 먼저 떠올리기 단계 존재', false);

  // 5. 미션 메모 저장·복원, 완료, 축하, 완료 취소
  await page.click('#cnt'); const last = await page.locator('#sheet [data-go]').count(); await page.click(`#sheet [data-go="${last - 1}"]`); await page.waitForTimeout(300);
  await page.fill('#memo', '상단 앱바 제목을 바꾸고 FAB은 빼고 나머지는 그대로'); await page.waitForTimeout(900);
  ok('메모 자동 저장', /앱바/.test((await S()).notes.d01 || ''));
  ok('내 지시문 점검 피드백 표시', await page.locator('.pchk').count() === 1);
  await page.reload(); await page.waitForTimeout(300); ok('새로고침 후 메모 복원', (await page.inputValue('#memo')).includes('앱바'));
  await page.click('#next'); await page.waitForTimeout(900); ok('마지막 화면 → 완료 축하 화면', await page.isVisible('#fin'));
  ok('완료 기록(done.d01)', !!(await S()).done.d01);
  await page.click('#fundo'); await page.waitForTimeout(300); ok('완료 취소', !(await S()).done.d01 && await page.isVisible('#player'));
  await page.click('#next'); await page.waitForTimeout(900); await page.click('#fhome'); await page.waitForTimeout(400); ok('홈으로 → 홈', await page.isVisible('#homeV'));
  ok('오늘 분량 끝 상태(내일 미리보기 버튼 없음)', !/미리 보기/.test(await page.textContent('#today')));

  // 6. 어제 퀴즈: 내 답 적고 정답 보기 → 맞혔어요/틀렸어요 토글
  await fresh({ ...base, done: { d01: ago(1) } }); await page.evaluate(() => { location.hash = 'd02'; }); await page.waitForTimeout(300);
  if (await page.locator('#ya').count()) {
    await page.fill('#ya', '토스트'); await page.click('[data-yr][data-k="ok"]'); await page.waitForTimeout(200);
    ok('내 답과 정답이 함께 보임', /토스트/.test(await page.textContent('.yday')) && /정답/.test(await page.textContent('.yday')));
    await page.click('[data-qz="wrong"]'); await page.waitForTimeout(150); ok('틀렸어요 → 복습 목록', (await S()).quiz.d01 === 'wrong');
    await page.click('[data-qz="wrong"]'); await page.waitForTimeout(150); ok('한 번 더 누르면 취소', !(await S()).quiz.d01);
  } else ok('어제 퀴즈 내 답 입력란', false);
  await fresh({ ...base, done: { d01: ago(1), d02: ago(1) } }); await page.evaluate(() => { location.hash = 'd03'; }); await page.waitForTimeout(300);
  ok('빈 답이면 "정답 확인"은 꺼져 있고 "모르겠어요"가 따로 있음', await page.locator('[data-yr][data-k="ok"]').isDisabled() && await page.locator('[data-yr][data-k="idk"]').count() === 1);
  await page.fill('#ya', '대비'); ok('답을 적으면 "정답 확인"이 켜짐', await page.locator('[data-yr][data-k="ok"]').isEnabled());
  await page.fill('#ya', ''); await page.click('[data-yr][data-k="idk"]'); await page.waitForTimeout(200); ok('모르겠어요 → 자동으로 복습 목록(틀림)', (await S()).quiz.d02 === 'wrong');
  await fresh({ ...base, done: { d01: ago(1), d02: ago(1) } }); await page.evaluate(() => { location.hash = 'd03'; }); await page.waitForTimeout(300);
  await page.fill('#ya', '주요 버튼만 색 채우기 대비'); await page.keyboard.press('Enter'); await page.waitForTimeout(200); ok('Enter로 정답 확인 + 핵심 단어 일치 표시', /핵심 단어 \d+\/\d+/.test(await page.textContent('.yday')));

  // 7. 체크리스트 토글·정답 보기 (D5)
  await page.evaluate(() => { location.hash = 'd05'; }); await page.waitForTimeout(250);
  await page.click('#cnt'); const n5 = await page.locator('#sheet [data-go]').count(); let found = false;
  for (let i = 0; i < n5 && !found; i++) { if (i) await page.click('#cnt'); await page.click(`#sheet [data-go="${i}"]`); await page.waitForTimeout(250); if (await page.locator('[data-ck]').count()) found = true; }
  if (found) { const ck = page.locator('[data-ck]').first(); await ck.click(); await page.waitForTimeout(100); ok('체크 켜기', (await ck.getAttribute('aria-pressed')) === 'true'); await page.locator('[data-ck]').first().click(); await page.waitForTimeout(100); ok('체크 다시 누르면 꺼짐', (await page.locator('[data-ck]').first().getAttribute('aria-pressed')) === 'false'); } else ok('체크리스트 존재', false);

  // 8. 복습 큐(간격 1·3·7일, 틀린 퀴즈)
  await fresh({ ...base, done: { d01: ago(3), d02: ago(1), d03: ago(0) }, quiz: { d01: 'wrong' } });
  ok('복습 타일 표시', await page.locator('#rv').count() === 1);
  await page.click('#rv'); await page.waitForTimeout(250); ok('복습 화면 열림', /복습/.test(await page.textContent('#screen')));
  ok('복습 카드 2개 이상(틀림+간격)', await page.locator('.rvcard').count() >= 2);
  await page.click('#next'); await page.waitForTimeout(250); ok('아무것도 안 하고 끝내면 "남아 있어요" 안내', /남아 있어요/.test(await page.textContent('#tmsg')));
  await fresh({ ...base, done: { d01: ago(3), d02: ago(2) }, quiz: { d01: 'wrong' } });
  ok('홈 오늘 카드에 "먼저 복습" 버튼', await page.locator('#rvf').count() === 1);
  ok('복습 입구는 하나(아래 복습 카드 숨김)', await page.locator('#rv').count() === 0);
  ok('복습이 남았으면 복습이 주 버튼', (await page.getAttribute('#rvf', 'class')).includes('cta') && (await page.getAttribute('#go', 'class')) === 'cta2');
  await page.click('#rvf'); await page.waitForTimeout(250); ok('먼저 복습 → 복습 화면', /오늘의 복습/.test(await page.textContent('#ttl')));
  await fresh({ ...base, done: { d01: ago(5), d02: ago(4), d03: ago(3), d04: ago(2) } }); await page.evaluate(() => { location.hash = 'd05'; }); await page.waitForTimeout(300);
  await page.click('#cnt'); await page.click('#sheet [data-go="7"]'); await page.waitForTimeout(250);
  ok('미션 비면 "미션은 건너뛰고 완료"', /건너뛰고/.test(await page.textContent('#next'))); await page.fill('#memo', '해 봄'); ok('미션 적으면 "오늘 학습 완료"', (await page.textContent('#next')).trim() === '오늘 학습 완료');
  ok('점검의 날: 단계 기준 보기(D5 표에서)', /가리키기/.test(await page.textContent('details.lvg')));
  await page.click('#cnt'); await page.waitForTimeout(150); ok('화면 목록: 지난 화면 ✓', await page.locator('#sheet .sl2.past').count() === 7); await page.keyboard.press('Escape');
  ok('점검의 날: 점검표 체크 전 추천 안내', /점검표를 체크하면/.test(await page.textContent('.lvq')));
  // 통합(12-26): 주차 점검표 판정·추천 단계, 그날의 틀, 용어 풀이
  await page.click('#cnt'); await page.click('#sheet [data-go="4"]'); await page.waitForTimeout(250);
  { const c = page.locator('.chk .ci'); for (let k = 0; k < 4; k++) { await page.locator('.chk .ci').nth(k).click(); await page.waitForTimeout(120); } }
  ok('주차 점검표 4/5 → "목표 통과" 판정', /목표 통과/.test(await page.textContent('.verdict')));
  await page.click('#cnt'); await page.click('#sheet [data-go="7"]'); await page.waitForTimeout(250);
  ok('추천 단계 Lv3 표시', /4\/5 → Lv3 추천/.test(await page.textContent('.lvq')) && (await page.getAttribute('.lvb [data-lv="3"]', 'class')).includes('isrec'));
  await page.evaluate(() => { location.hash = 'd08'; }); await page.waitForTimeout(300);
  for (let i = 0; i < 8 && !(await page.locator('[data-tk]').count()); i++) { await page.click('#next'); await page.waitForTimeout(150); }
  ok('실전 입력칸 위에 그날의 틀', /틀: 현재 숫자/.test(await page.textContent('.think .tfr')));
  await page.evaluate(() => { location.hash = 'd01'; }); await page.waitForTimeout(300); await page.click('#next'); await page.waitForTimeout(250);
  await page.locator('.term').first().click(); await page.waitForTimeout(150); const td1 = await page.locator('.tdef').count();
  await page.locator('.term').first().click(); await page.waitForTimeout(150);
  ok('용어 누르면 뜻 펼침, 다시 누르면 접힘', td1 === 1 && (await page.locator('.tdef').count()) === 0);

  // 8-2. 숙제(실습·암기)
  await fresh({ ...base });
  ok('홈에 숙제 타일', /실습 0\/8 · 암기 0\/32/.test(await page.textContent('#hwb')));
  await page.click('#hwb'); await page.waitForTimeout(200); ok('숙제 열림 · 실습 8개', (await page.locator('[data-hd]').count()) === 8);
  await page.fill('[data-hn="p3"]', '빠진 상태 1개'); await page.click('[data-hd="p3"]'); await page.waitForTimeout(100);
  ok('실습 체크·메모 저장', !!(await S()).hw.done.p3 && (await S()).hw.notes.p3 === '빠진 상태 1개');
  await page.click('[data-ht="m"]'); await page.waitForTimeout(100); ok('암기 카드 32개', (await page.locator('[data-hm]').count()) === 32);
  await page.click('[data-ho="m5"]'); await page.waitForTimeout(100); ok('정답 보기 → 정답 펼침', /이즈 아웃/.test(await page.textContent('.hwc')));
  await page.click('[data-hm="m5"]'); await page.click('[data-hh]'); await page.waitForTimeout(100); ok('안 외운 것만 → 31개', (await page.locator('[data-hm]').count()) === 31);
  await page.click('#next'); await page.waitForTimeout(200); ok('숙제 닫기 → 홈, 타일 숫자 갱신', await page.isVisible('#homeV') && /실습 1\/8 · 암기 1\/32/.test(await page.textContent('#hwb')));

  // 8-3. 미션 사진 → AI 문제 → 내 답 → 정답 비교(가짜 Claude) + 접근성
  { const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
    for (const scheme of ['light', 'dark']) {
      const pg = await ctx.newPage(); await pg.emulateMedia({ colorScheme: scheme }); const perr = []; pg.on('pageerror', e => perr.push(String(e)));
      await pg.addInitScript(() => { window.__calls = []; const sp = async () => ({ text: '' }); sp.limits = async () => ({ images: true });
        sp.json = async (p, o) => { window.__calls.push((o.images || []).length); return /문제를 4개/.test(p) ? { qs: [{ x: 50, y: 4, q: '1번이 가리키는 부품의 이름은?', a: '앱바', why: '맨 위 제목 줄' }, { x: 50, y: 96, q: '2번이 가리키는 부품의 이름은?', a: '탭 바', why: '아래 큰 메뉴 줄' }, { x: 50, y: 50, q: '<img src=x onerror=alert(1)>', a: '카드', why: 'x' }] } : { res: [{ n: 1, verdict: '맞음', why: '같은 부품' }, { n: 2, verdict: '비슷함', why: '하단 메뉴는 탭 바' }, { n: 3, verdict: '안 씀', why: '답이 비어 있음' }], summary: '3개 중 1개 맞음' }; };
        window.claude = { use: async n => n === 'sample' ? sp : null }; });
      await pg.goto(file); await pg.evaluate(s => { localStorage.clear(); localStorage.setItem('malro-v1', JSON.stringify(s)); }, base); await pg.goto(file + '#d01'); await pg.waitForTimeout(300);
      await pg.click('#cnt'); const nn = await pg.locator('#sheet [data-go]').count(); await pg.click(`#sheet [data-go="${nn - 1}"]`); await pg.waitForTimeout(300);
      const b64 = await pg.evaluate(() => { const c = document.createElement('canvas'); c.width = 300; c.height = 600; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 300, 600); g.fillStyle = '#ccc'; g.fillRect(0, 0, 300, 50); g.fillRect(0, 550, 300, 50); return c.toDataURL('image/png').split(',')[1]; });
      await pg.setInputFiles('.ph [data-pf]', { name: 'shot.png', mimeType: 'image/png', buffer: Buffer.from(b64, 'base64') }); await pg.waitForSelector('.ph [data-aq]');
      await pg.click('.ph [data-aq]'); await pg.waitForSelector('[data-pm]');
      if (scheme === 'light') ok('AI 문제 받기: 사진 1장 전송 → 문제 3개·번호 3개 (문제 글은 글자로만)', (await pg.locator('[data-pm]').count()) === 3 && (await pg.locator('.pin').count()) === 3 && (await pg.evaluate(() => window.__calls[0])) === 1 && (await pg.locator('.pql img').count()) === 0);
      await pg.locator('[data-pm]').nth(0).fill('앱바'); await pg.locator('[data-pm]').nth(1).fill('하단 메뉴');
      if (scheme === 'light') ok('답을 적으면 미션 완료 버튼으로 바뀜', /오늘 학습 완료/.test(await pg.textContent('#next')));
      await pg.click('[data-ag]'); await pg.waitForSelector('.aibox');
      if (scheme === 'light') { ok('정답 비교: 사진 없이 전송·문제마다 판정+정답·요약', (await pg.evaluate(() => window.__calls[1])) === 0 && (await pg.locator('.aiv').count()) === 3 && /3개 중 1개/.test(await pg.textContent('.aibox')));
        const st = await pg.evaluate(() => JSON.parse(localStorage.getItem('malro-v1'))); ok('사진은 따로, 문제·답·결과만 진행 기록에', !JSON.stringify(st).includes('data:image') && st.pq.d01.qs.length === 3 && st.pq.d01.my[0] === '앱바' && !!(await pg.evaluate(() => localStorage.getItem('malro-img:d01'))));
        await pg.locator('[data-pm]').nth(2).fill('카드'); ok('답을 바꾸면 "다시 비교" 안내', await pg.isVisible('.aistale')); }
      await pg.addScriptTag({ content: AXE }); const ax = await pg.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })).violations.map(v => v.id + ':' + v.nodes.length));
      ok(`사진 문제 화면 접근성 위반 0 (${scheme})`, ax.length === 0, ax.join(', '));
      if (scheme === 'dark') { await pg.click('[data-px]'); ok('사진 지우기 → 사진·문제·결과 삭제', !(await pg.evaluate(() => localStorage.getItem('malro-img:d01'))) && (await pg.locator('.phadd').count()) === 1 && !(await pg.evaluate(() => JSON.parse(localStorage.getItem('malro-v1')).pq.d01))); }
      ok(`사진 기능 오류 0 (${scheme})`, perr.length === 0, perr.join(' | ')); await pg.close(); } }

  // 9. 완료 기록 고치기(편집 모드) + 되돌리기
  await fresh({ ...base });
  await page.click('#edb'); await page.waitForTimeout(150); const tg = page.locator('[data-tg]').first(); await tg.click(); await page.waitForTimeout(150);
  ok('편집 모드에서 완료 표시', Object.keys((await S()).done).length === 1);
  await page.click('#tact'); await page.waitForTimeout(150); ok('되돌리기로 원상복구', Object.keys((await S()).done).length === 0);
  await page.click('#edb'); ok('편집 모드 끄기', (await page.getAttribute('#edb', 'aria-pressed')) === 'false');

  // 10. 글자 크기·다크 모드
  await page.click('#fsBtn'); ok('글자 크기 1단계 커짐', (await S()).fs === 1 && await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--fs').trim() === '1.12'));
  await page.click('#fsBtn'); await page.click('#fsBtn'); ok('세 번 누르면 기본으로', (await S()).fs === 0);
  await page.emulateMedia({ colorScheme: 'dark' }); ok('다크 모드 배경이 어두움', await page.evaluate(() => { const c = getComputedStyle(document.body).backgroundColor.match(/\d+/g).map(Number); return c[0] + c[1] + c[2] < 150; }));
  await page.emulateMedia({ colorScheme: 'light' });

  // 11. 전체 20일 순회(모든 화면 열기) 중 오류 0
  for (let d = 1; d <= 20; d++) { const id = 'd' + String(d).padStart(2, '0'); await page.evaluate(id => { location.hash = id; }, id); await page.waitForTimeout(80); }
  ok('C6 콘솔·스크립트 오류 0', errs.length === 0, errs.slice(0, 3).join(' | '));

  await browser.close();
  const fail = results.filter(r => !r.pass).length;
  fs.mkdirSync(path.join(__dirname, '..', 'results'), { recursive: true });
  fs.writeFileSync(path.join(__dirname, '..', 'results', 'e2e.json'), JSON.stringify({ when: new Date().toISOString(), pass: results.length - fail, fail, results }, null, 1));
  console.log(`\n${results.length - fail}/${results.length} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
