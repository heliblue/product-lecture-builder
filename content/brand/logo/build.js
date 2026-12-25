// 그거알아? 로고 시안 4종 (색: 형광 연두 #E9FF5B + 먹색 #111, 카드뉴스 v4와 같은 색)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../tools/fonts')+'/';const Y='#E9FF5B',K='#111';
const FONT=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:H;src:url(${F}BlackHanSans-Regular.ttf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}`;
const L={
A:`<div style="width:1000px;height:1000px;background:${Y};display:flex;align-items:center;justify-content:center">
<svg width="760" height="700" viewBox="0 0 760 700"><path d="M120 40 H640 Q720 40 720 120 V470 Q720 550 640 550 H330 L190 670 L215 550 H120 Q40 550 40 470 V120 Q40 40 120 40 Z" fill="${K}"/>
<text x="380" y="455" text-anchor="middle" font-family="X" font-size="440" fill="${Y}">?</text></svg></div>`,
B:`<div style="width:1000px;height:1000px;background:${K};display:flex;align-items:center;justify-content:center">
<div style="font:560px/1 H;color:${Y};letter-spacing:-30px;margin-top:40px">ㄱ?</div></div>`,
C:`<div style="width:1000px;height:1000px;background:${Y};display:flex;align-items:center;justify-content:center">
<svg width="860" height="860" viewBox="0 0 860 860"><circle cx="430" cy="430" r="400" fill="none" stroke="${K}" stroke-width="34"/><circle cx="430" cy="430" r="255" fill="none" stroke="${K}" stroke-width="10"/>
<defs><path id="arc" d="M430 430 m-322 0 a322 322 0 1 1 644 0"/><path id="arc2" d="M430 430 m-358 0 a358 358 0 1 0 716 0"/></defs>
<text font-family="X" font-size="58" fill="${K}" letter-spacing="6"><textPath href="#arc" startOffset="50%" text-anchor="middle">그거알아 · 원문 확인</textPath></text>
<path id="arc3" d="M430 430 m-300 0 a300 300 0 1 0 600 0" fill="none"/><text font-family="X" font-size="44" fill="${K}" letter-spacing="12"><textPath href="#arc3" startOffset="50%" text-anchor="middle">CHECKED FACTS</textPath></text>
<text x="430" y="535" text-anchor="middle" font-family="X" font-size="300" fill="${K}">?</text></svg></div>`,
D:`<div style="width:1000px;height:1000px;background:${Y};position:relative">
<div style="position:absolute;left:150px;top:215px;font:270px/1 X;letter-spacing:-20px;color:${K}">그거</div>
<div style="position:absolute;left:150px;top:500px;font:270px/1 X;letter-spacing:-20px;color:${K}">알아</div>
<div style="position:absolute;left:660px;top:520px;width:190px;height:190px;border-radius:50%;background:${K};color:${Y};font:165px/190px X;text-align:center">?</div></div>`};
const NAME={A:'A 말풍선 물음표',B:'B ㄱ? 한 글자',C:'C 원문 확인 도장',D:'D 글자 쌓기'};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1000,height:1000}});
for(const k of Object.keys(L)){fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${FONT}*{margin:0}</style></head><body>${L[k]}</body></html>`);
 await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`logo_${k}.png`});}
// 비교판: 큰 것 + 인스타 프로필(110px 원) + 피드 머리(작게)
await p.setViewportSize({width:1000,height:1260});
const cells=Object.keys(L).map(k=>`<div style="background:#fff;border-radius:24px;padding:24px;display:flex;flex-direction:column;gap:20px;align-items:center">
<img src="logo_${k}.png" style="width:320px;border-radius:12px"><div style="display:flex;gap:22px;align-items:center">
<img src="logo_${k}.png" style="width:110px;height:110px;border-radius:50%"><img src="logo_${k}.png" style="width:56px;height:56px;border-radius:50%">
<div style="background:#000;padding:10px 14px;border-radius:14px;display:flex;gap:10px;align-items:center"><img src="logo_${k}.png" style="width:40px;height:40px;border-radius:50%"><span style="color:#fff;font:22px B">그거알아?</span></div></div>
<div style="font:30px X">${NAME[k]}</div></div>`).join('');
fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${FONT}*{margin:0}body{background:#e8e8e4;padding:30px;font-family:B}</style></head><body>
<div style="font:30px X;margin-bottom:20px">그거알아? 로고 시안 — 큰 크기 / 프로필 원 110px·56px / 다크모드 피드 머리</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">${cells}</div></body></html>`);
await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:'비교판.png'});
fs.unlinkSync('_t.html');await b.close();})();
