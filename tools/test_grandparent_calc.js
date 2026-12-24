// 손주 돌봄 약속 계산기 확인: node tools/test_grandparent_calc.js
const { chromium } = require('playwright');
const assert = (c, m) => { if (!c) { console.error('실패:', m); process.exitCode = 1; } else console.log('통과:', m); };
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:420,height:900} });
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('file:///home/user/product-lecture-builder/content/grandparent_care/index.html');
  const run = async c => {
    for (const k of ['months','kids','hours']) await p.fill('#'+k, String(c[k]));
    await p.selectOption('#region', c.region); await p.click('#go');
    return p.evaluate(()=>({mh:document.getElementById('mh').textContent, gov:document.getElementById('gov').innerText.replace(/\s+/g,' '), body:document.body.innerText}));
  };
  let r = await run({region:'seoul', months:26, kids:1, hours:20});
  assert(r.mh === '87', '서울 주20시간 → 월 87시간');
  assert(/나이 조건.*이 조건은 맞음/.test(r.gov) && /시간 조건 \(월 40시간 이상\) 이 조건은 맞음/.test(r.gov), '서울 1명 26개월 87시간 → 나이·시간 맞음');
  assert(/판정하지 않음/.test(r.gov), '소득·거주 조건은 판정하지 않는다고 표시');
  assert(!/참고값|12,313|시간당/.test(r.body), '출처 없는 시간당 환산·참고값 없음');
  r = await run({region:'seoul', months:26, kids:2, hours:12});
  assert(!/이 조건은/.test(r.gov), '아이 2명 → 나이·시간 모두 공고 확인');
  r = await run({region:'gyeonggi', months:40, kids:1, hours:10});
  assert(/이 조건은 안 맞음/.test(r.gov) && /26곳/.test(r.gov), '경기 40개월 → 나이 안 맞음, 시행 시군 안내');
  r = await run({region:'jeju', months:20, kids:1, hours:40});
  assert(!/시간 조건 \(월/.test(r.gov), '제주 시간 조건은 판정 안 함(하루 4시간 상한, 출처 없음)');
  r = await run({region:'other', months:12, kids:1, hours:30});
  assert(/정리하지 못했어요/.test(r.gov), '그 외 지역 안내');
  await run({region:'seoul', months:26, kids:1, hours:20});
  await p.screenshot({ path:'/tmp/calc.png', fullPage:true });
  assert(errs.length === 0, '페이지 오류 0 ' + JSON.stringify(errs));
  await b.close();
})();
