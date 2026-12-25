// 로고 v3: 'ㄱ알아?' 워드마크. 색 #FBEC52 + 먹색. 글꼴 전부 무료(OFL)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../tools/fonts')+'/';const Y='#FBEC52',K='#141414',W='#FAFAF7';
const CSS=`@font-face{font-family:HA;src:url(${F}Hahmlet.ttf);font-weight:100 900}@font-face{font-family:GB;src:url(${F}GowunBatang-Bold.ttf)}
@font-face{font-family:GA;src:url(${F}GothicA1-Black.ttf)}@font-face{font-family:MA;src:url(${F}Marcellus.ttf)}@font-face{font-family:P;src:url(${F}Pretendard-Bold.otf)}
*{margin:0;box-sizing:border-box}body{font-family:P}`;
const fonts=[["A","HA",800,"함렛","획 끝이 살짝 퍼짐. 고급·단정"],["B","GB",700,"고운바탕","부드러운 명조. 잡지 느낌"],["C","GA",900,"고딕 A1 Black","굵고 또렷. 작게도 잘 읽힘"]];
const word=(f,w,sz,col,qcol=col)=>`<span style="font-family:${f};font-weight:${w};font-size:${sz}px;letter-spacing:${sz*.03}px;color:${col};line-height:1;white-space:nowrap">ㄱ알아<span style="color:${qcol}">?</span></span>`;
const mark=(f,w,sz,col)=>`<div style="text-align:center"><div style="font:${Math.round(sz*.17)}px MA;letter-spacing:${sz*.05}px;color:${col};margin-bottom:${sz*.12}px">GEUGEO·ARA</div>${word(f,w,sz,col)}</div>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage();const shot=async(html,w,h,out)=>{await p.setViewportSize({width:w,height:h});
 fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head><body>${html}</body></html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.waitForTimeout(300);await p.screenshot({path:out});};
await shot(`<div style="background:#e9e8e3;padding:40px;display:flex;flex-direction:column;gap:26px"><div style="font:34px P">1. 'ㄱ알아?' 글꼴 3안 (전부 무료)</div>
${fonts.map(([k,f,w,n,d])=>`<div style="display:flex;gap:22px;align-items:center"><div style="flex:1;background:${Y};height:300px;display:flex;align-items:center;justify-content:center">${mark(f,w,150,K)}</div>
<div style="flex:1;background:${K};height:300px;display:flex;align-items:center;justify-content:center">${mark(f,w,150,Y)}</div>
<div style="display:flex;gap:16px;align-items:center">${[150,56].map(s=>`<div style="width:${s}px;height:${s}px;border-radius:50%;background:${Y};display:flex;align-items:center;justify-content:center">${word(f,w,s*.27,K)}</div>`).join('')}</div>
<div style="width:230px;font:24px/1.5 P"><b style="font-size:32px">${k}. ${n}</b><br><span style="opacity:.7">${d}</span></div></div>`).join('')}</div>`,1600,1140,'v3_1_글꼴비교.png');
const subs=[["생활",Y,K],["돈",K,Y],["몸",W,K],["여행","#2F6BFF",K]];
await shot(`<div style="background:#e9e8e3;padding:40px"><div style="font:34px P;margin-bottom:24px">2. 확장 체계 — 위 'ㄱ알아?' 고정, 아래 큰 단어만 바꿈 (A안 함렛)</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px">${subs.map(([t,bg,c])=>`<div style="height:470px;background:${bg};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">${word('HA',800,54,c)}
<div style="font-family:HA;font-weight:700;font-size:170px;letter-spacing:10px;padding-left:10px;color:${c};line-height:1.1">${t}</div></div>`).join('')}</div></div>`,1600,600,'v3_2_확장체계.png');
for(const [k,f,w] of fonts){await shot(`<div style="width:1000px;height:1000px;background:${Y};border-radius:50%;display:flex;align-items:center;justify-content:center">${word(f,w,250,K)}</div>`,1000,1000,`프로필_${k}.png`);}
fs.unlinkSync('_t.html');await b.close();})();
