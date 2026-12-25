// 템플릿 v4 "답부터 + 근거" — 피드 흐름(어두운 사진·흰 제목·'댓글 달면 보내줌')의 반대로 설계
// 1장에 답을 다 준다(훅 = 반전된 답). 밝은 단색(다크모드 피드에서 튐). 사진 없음, 3D 이모지(MIT) 1개.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../tools/fonts')+'/';const A=n=>'file://'+path.resolve('assets/'+n+'.png');
const Y='#E9FF5B',INK='#111111',G='#F1F1EE';
const CSS=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}@font-face{font-family:R;src:url(${F}Pretendard-Regular.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:B;color:${INK}}
.top{position:absolute;top:56px;left:72px;right:72px;display:flex;justify-content:space-between;font:32px X;letter-spacing:-1px}
.h{font:132px/1.08 X;letter-spacing:-7px}.m{font:52px/1.42 B;letter-spacing:-1.8px}
.src{position:absolute;left:72px;right:72px;bottom:56px;font:28px R;opacity:.6}
.stamp{position:absolute;width:250px;height:250px;border:7px solid ${INK};border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font:34px/1.2 X;text-align:center;transform:rotate(-12deg);letter-spacing:-1px}
.no{display:inline-block;width:92px;height:92px;border-radius:50%;background:${INK};color:${Y};font:52px/92px X;text-align:center;flex:none}
.step{display:flex;gap:34px;align-items:center}`;
const top=(n,c=INK)=>`<div class="top" style="color:${c}"><span>그거알아?</span><span style="opacity:.45">${n}/6</span></div>`;
const P=[
`<body style="background:${Y}">${top(1)}
<div style="position:absolute;left:72px;top:190px;font:56px X;letter-spacing:-2px">코피 나면</div>
<div class="h" style="position:absolute;left:66px;top:270px">고개<br>뒤로 젖히지 마</div>
<div style="position:absolute;left:72px;top:600px;font:84px/1.15 X;letter-spacing:-4px">앞으로 숙이는 게<br>맞아</div>
<img src="${A('1f443')}" style="position:absolute;width:400px;right:60px;bottom:140px;transform:rotate(8deg)">
<div class="stamp" style="left:80px;bottom:130px">영국 NHS<br>원문 확인</div></body>`,
`<body style="background:${G}">${top(2)}
<div style="position:absolute;left:72px;top:180px;font:48px X;opacity:.5">왜?</div>
<div class="h" style="position:absolute;left:66px;top:250px;font-size:112px;letter-spacing:-6px">뒤로 젖히면<br>피가 목으로<br>넘어가</div>
<div class="m" style="position:absolute;left:72px;right:72px;top:720px">앞으로 숙이면 피가 코로 빠져나와서<br>목 뒤로 안 넘어가</div>
<div class="src">영국 NHS · 북아일랜드 정부 건강 안내(nidirect)</div></body>`,
`<body style="background:${G}">${top(3)}
<div style="position:absolute;left:72px;top:180px;font:48px X;opacity:.5">이렇게 해</div>
<div style="position:absolute;left:72px;right:72px;top:290px;display:flex;flex-direction:column;gap:70px">
<div class="step"><span class="no">1</span><div class="m" style="font-size:64px;font-family:X;letter-spacing:-3px">앉아서 앞으로 숙이기</div></div>
<div class="step"><span class="no">2</span><div><div class="m" style="font-size:64px;font-family:X;letter-spacing:-3px">콧볼 말랑한 곳 꾹</div><div class="m" style="opacity:.6;margin-top:8px">뼈 말고 그 아래, 10~15분 쉬지 말고</div></div></div>
<div class="step"><span class="no">3</span><div class="m" style="font-size:64px;font-family:X;letter-spacing:-3px">숨은 입으로</div></div></div>
<div class="src">영국 NHS 응급처치 안내</div></body>`,
`<body style="background:${INK};color:#fff">${top(4,'#fff')}
<img src="${A('1f3e5')}" style="position:absolute;width:260px;right:72px;top:150px">
<div style="position:absolute;left:72px;top:180px;font:48px X;color:${Y}">이럴 땐 병원</div>
<div class="h" style="position:absolute;left:66px;top:440px;font-size:104px;letter-spacing:-5px;color:#fff">꾹 눌러도<br>한참 안 멈출 때</div>
<div class="m" style="position:absolute;left:72px;right:72px;top:730px;color:#fff;opacity:.8">피가 너무 많이 날 때도<br>바로 도움을 받아</div>
<div class="m" style="position:absolute;left:72px;right:72px;top:930px;font-size:40px;color:${Y}">기관마다 기준 시간이 달라(NHS는 더 짧게,<br>다른 안내는 더 길게). 애매하면 그냥 병원</div>
<div class="src" style="color:#fff">영국 NHS · patient.info · 영국 소아병원(Alder Hey)</div></body>`,
`<body style="background:${G}">${top(5)}
<div style="position:absolute;left:72px;top:180px;font:48px X;opacity:.5">우리가 확인한 것</div>
<div style="position:absolute;left:72px;right:72px;top:280px;background:#fff;border:5px solid ${INK};border-radius:24px;padding:50px 54px;display:flex;flex-direction:column;gap:34px">
<div class="step" style="gap:24px"><img src="${A('2705')}" style="width:70px"><div class="m">앞으로 숙이기 · 콧볼 누르기<br><span style="opacity:.55;font-size:40px">영국 NHS, 북아일랜드 정부 안내 일치</span></div></div>
<div class="step" style="gap:24px"><img src="${A('2705')}" style="width:70px"><div class="m">누워 있지 않기<br><span style="opacity:.55;font-size:40px">NHS가 권하지 않음</span></div></div>
<div class="step" style="gap:24px"><img src="${A('274c')}" style="width:70px"><div class="m">얼음찜질 효과<br><span style="opacity:.55;font-size:40px">근거가 강하지 않다고 해서 뺐어</span></div></div></div>
<div class="m" style="position:absolute;left:72px;right:72px;bottom:130px;font-size:40px;opacity:.7">출처 링크는 캡션에 다 있어</div></body>`,
`<body style="background:${Y}">${top(6)}
<div class="h" style="position:absolute;left:66px;top:200px;font-size:110px;letter-spacing:-6px">너는 이거<br>알고 있었어?</div>
<div style="position:absolute;left:72px;top:520px;display:flex;align-items:center;gap:28px"><img src="${A('1f516')}" style="width:150px"><div class="m" style="font-family:X;font-size:58px;letter-spacing:-2.5px">댓글로 O / X 남기고<br>코피 나는 날 꺼내 보게 저장</div></div>
<div style="position:absolute;left:72px;right:72px;bottom:110px;background:${INK};color:#fff;border-radius:28px;padding:44px 50px">
<div style="font:34px B;color:${Y}">다음 편</div><div style="font:60px/1.25 X;letter-spacing:-2.5px;margin-top:10px">양치하고 물로 헹구면<br>손해인 이유</div></div></body>`];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});fs.mkdirSync('out',{recursive:true});
for(let i=0;i<P.length;i++){fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head>${P[i]}</html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`out/0${i+1}.png`});}
fs.unlinkSync('_t.html');await b.close();})();
