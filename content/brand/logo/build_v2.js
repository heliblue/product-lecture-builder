// 그거알아 로고 v2: 워드마크 + 확장(서브브랜드) 체계. 글꼴 전부 무료(OFL, 상업 사용 가능)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../tools/fonts')+'/';const Y='#FFD21F',K='#141414',W='#FAFAF7';
const CSS=`@font-face{font-family:HA;src:url(${F}Hahmlet.ttf);font-weight:100 900}@font-face{font-family:GB;src:url(${F}GowunBatang-Bold.ttf)}
@font-face{font-family:GA;src:url(${F}GothicA1-Black.ttf)}@font-face{font-family:MA;src:url(${F}Marcellus.ttf)}@font-face{font-family:P;src:url(${F}Pretendard-Bold.otf)}
*{margin:0;box-sizing:border-box}body{font-family:P}`;
// 글꼴 3안: 위 작은 줄 + 큰 워드마크
const fonts=[["A","HA",800,"함렛(Hahmlet)","끝이 살짝 퍼지는 획. 단정하면서 고급, 더현대와 가장 가까운 결"],
 ["B","GB",700,"고운바탕(Gowun Batang)","부드러운 명조. 잡지·에디토리얼 느낌"],
 ["C","GA",900,"고딕 A1 Black","굵은 고딕 + 넓은 자간. 작게 써도 잘 읽힘"]];
const mark=(f,w,sz,col)=>`<div style="text-align:center;color:${col}"><div style="font:${Math.round(sz*.22)}px MA;letter-spacing:${sz*.06}px">GEUGEO·ARA</div>
<div style="font-family:${f};font-weight:${w};font-size:${sz}px;letter-spacing:${sz*.08}px;line-height:1.15;margin-top:${sz*.08}px;padding-left:${sz*.08}px">그거알아</div></div>`;
const sub=(f,w,big,col,bg,sz=170)=>`<div style="background:${bg};display:flex;align-items:center;justify-content:center;height:100%">
<div style="text-align:center;color:${col}"><div style="font-family:${f};font-weight:${w};font-size:${sz*.3}px;letter-spacing:${sz*.09}px;padding-left:${sz*.09}px">그거알아</div>
<div style="font-family:${f};font-weight:700;font-size:${sz}px;letter-spacing:${sz*.06}px;padding-left:${sz*.06}px;line-height:1.1">${big}</div></div></div>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage();const shot=async(html,w,h,out)=>{await p.setViewportSize({width:w,height:h});
 fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head><body>${html}</body></html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.waitForTimeout(300);await p.screenshot({path:out});};
// 1) 글꼴 비교판
await shot(`<div style="background:#e9e8e3;padding:40px;display:flex;flex-direction:column;gap:28px">
<div style="font:34px P">1. 워드마크 글꼴 3안 (전부 무료, 상업 사용 가능)</div>
${fonts.map(([k,f,w,n,d])=>`<div style="display:flex;gap:24px"><div style="flex:1;background:${W};height:300px;display:flex;align-items:center;justify-content:center">${mark(f,w,110,K)}</div>
<div style="flex:1;background:${Y};height:300px;display:flex;align-items:center;justify-content:center">${mark(f,w,110,K)}</div>
<div style="width:300px;font:26px/1.5 P"><b style="font-size:34px">${k}. ${n}</b><br><span style="opacity:.7">${d}</span></div></div>`).join('')}</div>`,1600,1160,'v2_1_글꼴비교.png');
// 2) 확장 체계 (A안 기준): 더현대 → 더현대 프레젠트 구조
const subs=[["생활",Y,K],["돈",K,Y],["몸",W,K],["여행","#1E5BFF",K]];
await shot(`<div style="background:#e9e8e3;padding:40px"><div style="font:34px P;margin-bottom:24px">2. 확장 체계 — 본 브랜드 + 주제별 채널 (A안 함렛 기준)</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px">${subs.map(([t,bg,c])=>`<div style="height:470px">${sub('HA',800,t,c,bg)}</div>`).join('')}</div>
<div style="font:24px/1.5 P;margin-top:20px;opacity:.75">위 작은 줄 '그거알아'는 고정, 아래 큰 단어만 바꿔 새 채널을 엶. 색은 채널마다 하나씩, 본 채널은 오리 노랑.</div></div>`,1600,640,'v2_2_확장체계.png');
// 3) 프로필 사진(원) + 카드 머리 적용
const prof=(bg,c,s)=>`<div style="width:${s}px;height:${s}px;border-radius:50%;background:${bg};display:flex;align-items:center;justify-content:center;color:${c};font-family:HA;font-weight:800;font-size:${s*.25}px;letter-spacing:${s*.02}px;line-height:1.05;text-align:center">그거<br>알아</div>`;
await shot(`<div style="background:#e9e8e3;padding:40px;display:flex;gap:40px;align-items:center">
<div><div style="font:30px P;margin-bottom:20px">3. 인스타 프로필 (실제 크기 110·56px 포함)</div><div style="display:flex;gap:26px;align-items:center">${prof(Y,K,320)}${prof(Y,K,110)}${prof(Y,K,56)}${prof(K,Y,110)}</div></div>
<div style="background:${Y};width:540px;height:675px;position:relative"><div style="position:absolute;top:30px;left:36px;right:36px;display:flex;justify-content:space-between;align-items:baseline">
<span style="font-family:HA;font-weight:800;font-size:26px;letter-spacing:4px">그거알아</span><span style="font:18px MA;letter-spacing:3px;opacity:.5">GEUGEO·ARA</span></div>
<div style="position:absolute;left:36px;top:250px;font:80px/1.1 P;letter-spacing:-4px">카드 머리에<br>이렇게 들어가</div></div></div>`,1600,760,'v2_3_적용.png');
// 4) 단독 로고 파일
await shot(`<div style="width:1000px;height:1000px;background:${Y};display:flex;align-items:center;justify-content:center">${mark('HA',800,150,K)}</div>`,1000,1000,'logo_A_노랑.png');
await shot(`<div style="width:1000px;height:1000px;background:${W};display:flex;align-items:center;justify-content:center">${mark('HA',800,150,K)}</div>`,1000,1000,'logo_A_흰색.png');
await shot(`<div style="width:1000px;height:1000px;background:${Y};border-radius:50%;display:flex;align-items:center;justify-content:center"></div>`.replace('></div>`','>')+'',10,10,'_x.png');
fs.unlinkSync('_t.html');fs.unlinkSync('_x.png');await b.close();})();
