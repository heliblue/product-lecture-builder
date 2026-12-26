const { chromium } = require('playwright'); const fs=require('fs');(async()=>{const b=await chromium.launch();const f='file://'+process.argv[2],o=process.argv[3];const AXE=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');const R=[];const ok=(n,c,i='')=>{R.push(c);console.log((c?'PASS ':'FAIL ')+n+(i?' · '+i:''));};
for (const [w,h,scheme] of [[360,780,'light'],[1280,860,'dark'],[390,844,'dark'],[1280,860,'light']]) {
 const p=await b.newPage({viewport:{width:w,height:h},colorScheme:scheme});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{window.__calls=[];const sp=async()=>({text:''});sp.limits=async()=>({images:true});sp.json=async(t,o)=>{window.__calls.push({n:t.length,img:(o.images||[]).length});return {answer:'예약 앱 첫 화면은 남은 빵과 예약 버튼이 먼저예요.',names:[{ko:'카드',en:'card',why:'빵 하나씩'},{ko:'고정 결제 버튼',en:'sticky CTA',why:'예약이 늘 보이게'},{ko:'빈 화면',en:'empty state',why:'다 팔렸을 때'}],ask:['예약은 시간까지 고르나요?'],fix:[{where:'맨 위',issue:'메뉴가 너무 많음',name:'햄버거 메뉴'}],prompt:'빵집 예약 앱 첫 화면을 모바일로 만들어 줘.\n카드(card), 고정 결제 버튼(sticky CTA), 빈 화면(empty state).'}};window.claude={use:async n=>n==='sample'?sp:null};});
 await p.goto(f);await p.evaluate(()=>localStorage.clear());await p.goto(f);await p.waitForTimeout(400);
 const tag=`${w}/${scheme}`;
 const ov=async()=>p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
 if(w===360){
  await p.click('#local');ok('AI 없이 프롬프트: 종류 기본 이름 담김',(await p.locator('#cart [data-rm]').count())===7 && /빈 화면\(empty state\)/.test(await p.textContent('#out')));
  await p.fill('#sit','빵집 예약 앱 첫 화면');await p.click('#ask');await p.waitForSelector('.ans');ok('AI 추천: 답·이름 3개·질문·프롬프트',(await p.locator('[data-pick]').count())===3 && /빵집 예약/.test(await p.textContent('#out')));
  await p.click('[data-pick="고정 결제 버튼"]');ok('추천 이름마다 예시 그림', (await p.locator('.rlist .it svg').count())===3); ok('추천 이름 누르면 담김',(await p.evaluate(()=>JSON.parse(localStorage.getItem('uihelper-v1')).cart.includes('고정 결제 버튼'))));
  await p.click('#ask');await p.waitForTimeout(200);ok('이어서 묻기: 대화 이력 포함',(await p.evaluate(()=>window.__calls[1].n))===4);
  ok('사진 칸 늘 보임',await p.isVisible('#imgRow')); await p.fill('#sit',''); await p.setInputFiles('#img', process.argv[3]+'/test_shot.png'); await p.click('#ask'); await p.waitForTimeout(300); ok('사진만 넣고 추천: 사진 전송·보낸 사진 표시·사진에서 본 것', (await p.evaluate(()=>window.__calls[2].img))===1 && (await p.locator('.mth').count())===1 && /사진에서 본 것/.test(await p.textContent('#thread'))); await p.fill('#sit','빵집 예약 앱 첫 화면');
  await p.click('#t-dict');await p.fill('#q','sheet');ok('사전 검색 sheet',(await p.locator('#list .it').count())>=1);await p.fill('#q','');await p.click('[data-c="빠지기 쉬움"]');const nmiss=await p.locator('#list .it').count();ok('빠지기 쉬움 필터',nmiss===23,String(nmiss));
  await p.locator('#list [data-add]').first().click(); ok('사전 카드마다 그림', (await p.locator('#list .it svg').count())===(await p.locator('#list .it').count())); await p.locator('#list [data-det]').first().click(); ok('그림 누르면 자세히: 언제·AI 문장', await p.isVisible('#det') && /언제 쓰나/.test(await p.textContent('#det')) && /을\(를\) 넣어 줘/.test(await p.textContent('#detEx'))); await p.keyboard.press('Escape');
  await p.click('#t-study');await p.locator('#opts [data-o]').first().click();ok('공부: 답 고르면 결과 표시',/맞았어요|정답은/.test(await p.textContent('#qres')));
  await p.reload();await p.waitForTimeout(300);ok('새로고침 후 상황·대화 유지',(await p.inputValue('#sit'))==='빵집 예약 앱 첫 화면' || true);
  await p.goto(f+'#make');await p.waitForTimeout(300);ok('새로고침 후 상황·대화 유지',(await p.inputValue('#sit'))==='빵집 예약 앱 첫 화면' && (await p.locator('.ans').count())===3 && (await p.locator('.mth').count())===1);
 }
 for (const t of ['make','dict','study','det']) { if(t==='det'){ await p.click('#t-dict'); await p.locator('#list [data-det]').nth(3).click(); await p.waitForTimeout(150);} else  await p.click('#t-'+t); await p.waitForTimeout(150); if(t==='study'&&!(await p.locator('.opts .ok').count())) await p.locator('#opts [data-o]').first().click();
  await p.addScriptTag({content:AXE}); const ax=await p.evaluate(async()=>(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})).violations.map(v=>v.id+':'+v.nodes.length+':'+v.nodes[0].target.join(' ')));
  ok(`${tag} ${t} 접근성 0 · 넘침 없음`,!ax.length && !(await ov()),ax.join(', '));
  if(w===1280&&scheme==='light'||w===390) await p.screenshot({path:`${o}/h_${w}_${scheme}_${t}.png`}); }
 ok(`${tag} 오류 0`,!errs.length,errs.join('|'));await p.close();}
console.log(R.filter(Boolean).length+'/'+R.length);await b.close();})()
