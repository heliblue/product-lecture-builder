// 도우미(v2) 테스트: node tools/helper_test.js <abs index.html> <outdir>
const { chromium } = require('playwright');
const fs = require('fs');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const [file, out] = process.argv.slice(2), f = 'file://' + file;
let pass = 0, fail = 0; const ok = (n, c) => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + n); };
const shot = out + '/test_shot.png';
const mock = () => { window.__calls = []; const sp = async () => ({text:''}); sp.limits = async () => ({images:true});
  sp.json = async (t, o) => { window.__calls.push({img:(o.images || []).length, n:Array.isArray(t) ? t.length : 1});
    if (typeof t === 'string' && /검수 코치/.test(t)) return {items:[{id:'v1',ok:true,why:'예약 버튼이 가장 큼'},{id:'v2',ok:false,why:'회색 글자가 흐림'}],prompt:'이 화면에서 아래만 고쳐 줘. 나머지는 그대로 둬.\n1. 설명 글자 색을 #333으로',summary:'9개 중 1개 괜찮음'};
    return {answer:'예약 앱이면 남은 빵 목록과 고정 예약 버튼이 핵심이에요.', prompt:'빵집 예약 앱 첫 화면을 모바일로 만들어 줘.', names:[{ko:'고정 머리글',en:'sticky header',why:'가게 이름'},{ko:'카드',en:'card',why:'빵 하나씩'},{ko:'하단 고정 결제 버튼',en:'sticky bottom CTA',why:'예약 버튼'},{ko:'가나다라',en:'qqq',why:'x'}], fix:[{where:'맨 위',issue:'메뉴가 많음',name:'햄버거 메뉴'}], ask:['예약은 시간까지 고르나요?']}; };
  window.claude = {use:async n => n === 'sample' ? sp : null}; };
const axe = async (p, tag) => { await p.addScriptTag({content:AXE}); const r = await p.evaluate(async () => (await axe.run(document, {runOnly:['wcag2a','wcag2aa','wcag21aa']})).violations.map(v => v.id + ':' + v.nodes.length)); ok(`axe ${tag} ${r.join(',') || '0'}`, r.length === 0); };
const over = async (p, tag) => ok('가로 넘침 없음 ' + tag, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
(async () => {
  const b = await chromium.launch();
  { // 테스트 사진
    const p = await b.newPage(); await p.setContent('<div style="width:300px;height:500px;background:#eee"><div style="height:60px;background:#333"></div></div>'); await p.locator('div').first().screenshot({path:shot}); await p.close(); }
  let p = await b.newPage({viewport:{width:390, height:844}}); await p.addInitScript(mock);
  await p.goto(f); await p.waitForTimeout(300);
  ok('첫 화면: 예시 4개·입력창 보임', (await p.locator('#ex button').count()) === 4 && await p.isVisible('#sit'));
  // 1클릭: 예시 → 결과
  await p.click('#ex button >> nth=0'); await p.waitForSelector('.res .pbox');
  ok('예시 1번 누르면 바로 결과(프롬프트·그림)', (await p.locator('#v-make .res .strip .nc svg').count()) === 4 && /예약 앱/.test(await p.textContent('#out')));
  ok('사전에 없는 이름(카드·가나다라)은 비활성, 긴 이름은 사전 이름으로', (await p.locator('.res .nc[disabled]').count()) === 2 && (await p.locator('.res [data-det="고정 결제 버튼"]').count()) === 1);
  ok('첫 결과에서 프롬프트가 부품보다 위', await p.evaluate(() => document.querySelector('.pbox').compareDocumentPosition(document.querySelector('.strip')) & 4));
  ok('추가 정보는 접힘', !(await p.locator('details:not(#past)').first().evaluate(d => d.open)));
  ok('결과 화면: 처음 버튼 보임', await p.isVisible('#back'));
  await p.click('#back'); await p.waitForTimeout(200); ok('처음 버튼 → 예시 화면, 결과는 지난 추천에', await p.isVisible('#ex') && !(await p.isVisible('#back')) && /1개/.test(await p.textContent('#pastN')));
  await p.goForward(); await p.waitForTimeout(200); ok('앞으로 가기 → 결과 다시', (await p.locator('#out .res').count()) === 1);
  await p.goBack(); await p.waitForTimeout(200); ok('휴대폰 뒤로가기 → 처음 화면', await p.isVisible('#ex'));
  await p.click('#t-dict'); await p.goBack(); await p.waitForTimeout(200); ok('탭 이동 후 뒤로가기 → 이전 탭', await p.isVisible('#v-make'));
  await p.goForward(); await p.waitForTimeout(200); await p.click('#back'); await p.waitForTimeout(200); ok('사전에서 처음 버튼 → 만들기', await p.isVisible('#v-make') && await p.isVisible('#ex'));
  await p.click('#ex button >> nth=0'); await p.waitForSelector('#out .pbox');
  await p.locator('.nc:not([disabled])').first().click(); ok('그림 누르면 바텀시트', await p.isVisible('#sheet') && /무엇/.test(await p.textContent('#sheet')));
  await axe(p, 'sheet'); await p.click('#shX');
  // 사진만
  await p.setInputFiles('#img', shot); ok('사진 첨부 표시', await p.isVisible('#att'));
  await p.click('#send'); await p.waitForTimeout(400);
  ok('사진만 보내도 추천·사진 전송', (await p.evaluate(() => window.__calls[2].img)) === 1 && (await p.locator('.res .me img').count()) >= 1);
  ok('지난 추천 접힘 2개', await p.isVisible('#past') && /2개/.test(await p.textContent('#pastN')));
  // 직접 입력 + 엔터는 모바일에선 줄바꿈 → 버튼
  await p.fill('#sit', '헬스장 홈페이지'); await p.click('#send'); await p.waitForTimeout(300);
  ok('이어 묻기: 이전 대화 포함', (await p.evaluate(() => window.__calls[3].n)) >= 3);
  await axe(p, 'make light'); await over(p, 'make 390');
  // 검수
  await p.click('#t-check'); await p.waitForTimeout(150); ok('검수 탭: 입력창 숨김', !(await p.isVisible('#composer')));
  await p.click('#rvGo'); await p.waitForTimeout(200);
  await p.setInputFiles('#rvImg', shot); await p.click('#rvGo'); await p.waitForSelector('#rvOut .pbox');
  ok('AI 검수: 고칠 곳 8개·수정 지시', /고칠 곳 8개/.test(await p.textContent('#rvOut')) && /#333/.test(await p.textContent('#rvOut')));
  await axe(p, 'check'); await over(p, 'check 390');
  // 사전
  await p.click('#t-dict'); ok('사전 205개 그림', (await p.locator('#list .nc svg').count()) === 205);
  await p.fill('#q', '토스트'); ok('찾기', (await p.locator('#list .nc').count()) >= 1);
  await p.fill('#q', ''); await p.click('[data-c="빠지기 쉬움"]'); ok('빠지기 쉬움 필터', (await p.locator('#list .nc').count()) === 23);
  await p.click('#quizGo'); await p.locator('#sheet [data-o]').first().click(); ok('퀴즈 채점', /맞았어요|정답은/.test(await p.textContent('#qr')));
  await axe(p, 'quiz'); await p.click('#qx');
  await axe(p, 'dict'); await over(p, 'dict 390');
  // 새로고침 유지
  await p.goto(f + '#make'); await p.waitForTimeout(300);
  const nres=await p.locator('.res').count(); ok('새로고침 후 결과 유지', (await p.locator('#v-make .res').count()) === 4);
  await p.close();
  // AI 없음
  p = await b.newPage({viewport:{width:360, height:740}}); await p.goto(f); await p.waitForTimeout(200);
  await p.fill('#sit', '쇼핑몰 장바구니 화면'); await p.click('#send'); await p.waitForTimeout(200);
  ok('AI 없이도 기본 프롬프트·그림', /AI 없이/.test(await p.textContent('#out')) && (await p.locator('.strip .nc svg').count()) >= 3);
  await p.click('#t-check'); await p.click('#rvGo'); await p.locator('[data-mk="v1"]').check(); await p.click('#mkGo');
  ok('AI 없이 검수: 직접 체크 → 수정 지시', /고칠 곳 8개/.test(await p.textContent('#rvOut')) && !/가장 중요한 것 하나가 가장 크고/.test(await p.textContent('#rvOut pre')));
  await over(p, '360'); await p.close();
  // 다크·PC
  for (const [w, h, cs] of [[1280, 900, 'dark'], [390, 844, 'dark']]) {
    p = await b.newPage({viewport:{width:w, height:h}, colorScheme:cs}); await p.addInitScript(mock); await p.goto(f); await p.waitForTimeout(200);
    await p.click('#ex button >> nth=1'); await p.waitForSelector('.res .pbox'); await axe(p, `make ${cs} ${w}`); await over(p, `${cs} ${w}`);
    await p.screenshot({path:`${out}/h_make_${w}_${cs}.png`});
    await p.click('#t-dict'); await axe(p, `dict ${cs} ${w}`); await p.screenshot({path:`${out}/h_dict_${w}_${cs}.png`}); await p.close();
  }
  p = await b.newPage({viewport:{width:390, height:844}}); await p.addInitScript(mock); await p.goto(f); await p.waitForTimeout(200); await p.screenshot({path:`${out}/h_empty.png`});
  await p.click('#ex button >> nth=0'); await p.waitForSelector('.res .pbox'); await p.screenshot({path:`${out}/h_res.png`});
  await b.close();
  console.log(`${pass}/${pass + fail}`); process.exit(fail ? 1 : 0);
})();
