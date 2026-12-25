// 템플릿 v3 "리스트형 시네마틱" — 요즘 정보 계정 표지 문법(전면 배경 + 하단 굵은 흰 제목 2줄 + 흰 라벨 박스)
// 배경 사진이 생기면 photos/cover.jpg, photos/01.jpg… 를 넣으면 자동으로 흑백·어둡게 깔린다. 없으면 3D 이모지(MIT) 연출.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const S=JSON.parse(fs.readFileSync('spec.json','utf8'));const F='file://'+path.resolve('../../../tools/fonts')+'/';
const A=n=>'file://'+path.resolve('assets/'+n+'.png');const PH=n=>{const p=path.resolve('photos/'+n+'.jpg');return fs.existsSync(p)?'file://'+p:null};
const N=S.items.length+2;
const CSS=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}@font-face{font-family:R;src:url(${F}Pretendard-Regular.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#0d0d10;color:#fff;font-family:B}
.bg{position:absolute;inset:0;background-size:cover;background-position:center;filter:grayscale(1) contrast(1.08) brightness(.8)}
.fade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 0%,rgba(0,0,0,0) 35%,rgba(0,0,0,.55) 62%,rgba(0,0,0,.92) 100%)}
.glow{position:absolute;inset:0;background:radial-gradient(circle at 50% 38%,#3a3a44 0%,#16161b 45%,#0b0b0e 80%)}
.cnt{position:absolute;top:44px;right:44px;background:rgba(0,0,0,.55);border-radius:40px;padding:12px 26px;font:32px B}
.lab{display:inline-block;background:#fff;color:#111;font:40px X;letter-spacing:-1px;padding:8px 22px 10px}
.h{font:116px/1.12 X;letter-spacing:-6px}.src{position:absolute;left:64px;bottom:48px;font:26px R;opacity:.55}
.obj{position:absolute;filter:drop-shadow(0 50px 60px rgba(0,0,0,.6))}`;
const bg=n=>PH(n)?`<div class="bg" style="background-image:url(${PH(n)})"></div>`:`<div class="glow"></div>`;
const br=s=>s.split('|').join('<br>');
const pages=[];
// 1 표지
const pos=[[90,150,260,-12],[690,120,250,10],[400,90,300,0],[120,470,220,8],[730,430,240,-8],[420,380,230,6],[260,250,180,-18]];
pages.push(`${bg('cover')}${PH('cover')?'':S.items.map((it,i)=>`<img class="obj" src="${A(it.e)}" style="left:${pos[i][0]}px;top:${pos[i][1]}px;width:${pos[i][2]}px;transform:rotate(${pos[i][3]}deg);opacity:.95">`).join('')}
<div class="fade"></div><div class="cnt">1/${N}</div>
<div style="position:absolute;left:64px;right:64px;bottom:150px"><div class="lab">${S.label}</div><div class="h" style="margin-top:30px">${S.title.join('<br>')}</div>
<div style="font:44px B;opacity:.8;margin-top:26px;letter-spacing:-1px">${S.sub}</div></div>`);
// 항목
S.items.forEach((it,i)=>{const k=String(i+1).padStart(2,'0');pages.push(`${bg(k)}${PH(k)?'':`<img class="obj" src="${A(it.e)}" style="left:540px;top:150px;width:470px;transform:rotate(-6deg)">`}
<div class="fade"></div><div class="cnt">${i+2}/${N}</div>
<div style="position:absolute;left:64px;top:70px;font:200px X;letter-spacing:-8px;color:#fff;opacity:.95">${k}</div>
<div style="position:absolute;left:64px;right:64px;bottom:150px"><div class="h" style="font-size:96px;letter-spacing:-5px">${br(it.t)}</div>
<div style="font:46px/1.45 B;opacity:.85;margin-top:30px;letter-spacing:-1.5px">${br(it.d)}</div></div><div class="src">${it.s}</div>`)});
// 마지막: 저장 + 댓글
pages.push(`<div class="glow"></div><div class="cnt">${N}/${N}</div>
<div style="position:absolute;left:64px;top:110px"><div class="lab">한 장 요약</div></div>
<div style="position:absolute;left:64px;right:64px;top:210px;display:flex;flex-direction:column;gap:22px">${S.items.map((it,i)=>`<div style="display:flex;align-items:center;gap:26px;font:46px B;letter-spacing:-1.5px"><img src="${A(it.e)}" style="width:76px"><span style="opacity:.5;font-family:X">${String(i+1).padStart(2,'0')}</span>${it.t.split('|').join(' ')}</div>`).join('')}</div>
<div style="position:absolute;left:64px;right:64px;bottom:70px;display:flex;gap:24px">
<div style="flex:1;background:#fff;color:#111;border-radius:28px;padding:30px 34px;display:flex;gap:20px;align-items:center;font:42px/1.25 X;letter-spacing:-1.5px"><img src="${A('1f516')}" style="width:90px">저장해 두고<br>꺼내 보기</div>
<div style="flex:1;background:#26262e;border-radius:28px;padding:30px 34px;display:flex;gap:20px;align-items:center;font:42px/1.25 X;letter-spacing:-1.5px"><img src="${A('1f4ac')}" style="width:90px">몰랐던 번호<br>댓글로</div></div>`);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});fs.mkdirSync('out',{recursive:true});
for(let i=0;i<pages.length;i++){fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head><body>${pages[i]}</body></html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`out/${String(i+1).padStart(2,'0')}.png`});}
fs.unlinkSync('_t.html');await b.close();})();
