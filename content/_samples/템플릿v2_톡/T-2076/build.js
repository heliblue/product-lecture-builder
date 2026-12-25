// 템플릿 v2 "그거알아? 톡" — 이미지 도구 없이 3D 이모지(Microsoft Fluent Emoji, MIT) + 대화 말풍선
const {chromium}=require('playwright');const path=require('path');const F='file://'+path.resolve('../../../../tools/fonts')+'/';
const A=n=>'file://'+path.resolve('assets/'+n+'.png');
const CSS=`@font-face{font-family:P;src:url(${F}Pretendard-Bold.otf)}@font-face{font-family:PX;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:PR;src:url(${F}Pretendard-Regular.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:P;overflow:hidden;position:relative}
.top{position:absolute;top:56px;left:72px;right:72px;display:flex;justify-content:space-between;font:30px P;letter-spacing:-.5px}
.src{position:absolute;bottom:52px;left:72px;right:72px;font:26px PR;opacity:.55}
.chat{position:absolute;top:170px;left:64px;right:64px;display:flex;flex-direction:column;gap:22px}
.row{display:flex;align-items:flex-end;gap:18px}.row.me{justify-content:flex-end}
.av{width:96px;height:96px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}.av img{width:78px}
.b{font:52px/1.32 P;letter-spacing:-1.5px;padding:30px 40px;border-radius:44px;max-width:780px}
.you .b{background:#fff;color:#16161a;border-bottom-left-radius:10px}.me .b{background:#FF6B3D;color:#fff;border-bottom-right-radius:10px}
.stk{position:absolute;width:300px;right:70px;bottom:120px;transform:rotate(8deg)}
.hl{color:#FF6B3D}`;
const BG='#EEF0F4',DARK='#17171C';
const top=(n,dark)=>`<div class="top" style="color:${dark?'#fff':'#16161a'}"><span>그거알아? <span style="opacity:.5">#001</span></span><span style="opacity:.5">${n}/8</span></div>`;
const you=t=>`<div class="row you"><div class="av"><img src="${A('1f9d1')}"></div><div class="b">${t}</div></div>`;
const me=t=>`<div class="row me"><div class="b">${t}</div></div>`;
const cards=[
`<body style="background:${DARK}">${top(1,1)}
<img src="${A('1f381')}" style="position:absolute;width:560px;left:260px;top:150px;filter:drop-shadow(0 40px 60px rgba(0,0,0,.5))">
<div style="position:absolute;left:72px;right:72px;top:760px;color:#fff;font:112px/1.12 PX;letter-spacing:-5px">대충 싼 선물이<br><span class="hl">더 반갑대</span></div>
<div style="position:absolute;left:76px;top:1060px;color:#fff;opacity:.7;font:44px P;letter-spacing:-1px">단, 친한 사이일 때만</div>
<div style="position:absolute;right:72px;bottom:60px;color:#fff;opacity:.6;font:34px P">넘겨 봐 →</div></body>`,
`<body style="background:${BG}">${top(2)}
<div style="position:absolute;left:72px;top:190px;font:84px/1.18 PX;letter-spacing:-3.5px;color:#16161a">친구한테 선물 받으면<br>뭐가 더 반가울까?</div>
<div style="position:absolute;left:72px;right:72px;top:500px;display:flex;flex-direction:column;gap:30px">
<div style="background:#fff;border-radius:40px;padding:48px 56px;font:60px P;letter-spacing:-2px;color:#16161a"><b style="font-family:PX;color:#3D7BFF">A</b>&nbsp; 각 잡고 예쁘게 싼 선물</div>
<div style="background:#fff;border-radius:40px;padding:48px 56px;font:60px P;letter-spacing:-2px;color:#16161a"><b style="font-family:PX;color:#FF6B3D">B</b>&nbsp; 대충 막 싼 선물</div></div>
<img src="${A('1f914')}" style="position:absolute;width:250px;right:70px;bottom:110px">
<div style="position:absolute;left:76px;bottom:150px;font:46px P;color:#16161a">댓글로 A? B? 찍고 넘겨 →</div></body>`,
`<body style="background:${BG}">${top(3)}<div class="chat">${you('야 그거 알아?')}${you('친한 친구 선물은<br>포장 <span class="hl">대충</span> 싸는 게<br>더 좋대')}${me('에이 설마 ㅋㅋ')}${you('미국 대학 연구팀이<br>실험 3개로 확인했어')}</div>
<img class="stk" src="${A('1f92f')}"><div class="src">Rixom 외, 2019, Journal of Consumer Psychology</div></body>`,
`<body style="background:${BG}">${top(4)}<div class="chat">${me('왜??')}${you('깔끔하게 싼 포장은<br>기대를 확 올려')}${you('그래서 열어 보면<br><span class="hl">살짝 실망</span>하는 거지')}</div>
<img class="stk" src="${A('1f605')}"></body>`,
`<body style="background:${BG}">${top(5)}<div class="chat">${you('대충 싼 건<br>기대가 낮잖아')}${you('그래서 같은 선물도<br><span class="hl">더 반가운</span> 거야')}${me('와 반전이네')}</div>
<img class="stk" src="${A('1f970')}"></body>`,
`<body style="background:${DARK}">${top(6,1)}
<img src="${A('1f91d')}" style="position:absolute;width:380px;left:350px;top:170px">
<div style="position:absolute;left:72px;right:72px;top:640px;color:#fff;font:92px/1.18 PX;letter-spacing:-4px">근데 잘 모르는<br>사람한텐 <span class="hl">반대</span>야</div>
<div style="position:absolute;left:76px;right:72px;top:930px;color:#fff;opacity:.75;font:50px/1.4 P;letter-spacing:-1.5px">그땐 포장이 '신경 썼다'는 신호라<br>예쁘게 싼 쪽을 더 좋아했어</div>
<div class="src" style="color:#fff">같은 연구, 지인 선물 실험</div></body>`,
`<body style="background:#FFF6D6">${top(7)}
<div style="position:absolute;left:72px;top:180px;font:80px PX;letter-spacing:-3px;color:#16161a">선물 포장, 이것만 기억</div>
<div style="position:absolute;left:72px;right:72px;top:340px;background:#fff;border-radius:44px;padding:56px 56px;display:flex;flex-direction:column;gap:46px;font:58px/1.3 P;letter-spacing:-2px;color:#16161a;box-shadow:0 18px 40px rgba(0,0,0,.06)">
<div style="display:flex;gap:26px;align-items:center"><img src="${A('2705')}" style="width:84px">친한 친구, 가족 → <span class="hl">대충 OK</span></div>
<div style="display:flex;gap:26px;align-items:center"><img src="${A('2705')}" style="width:84px">잘 모르는 지인 → 예쁘게</div>
<div style="display:flex;gap:26px;align-items:center"><img src="${A('2705')}" style="width:84px">아낀 시간은 선물 고르기에</div></div>
<img src="${A('1f516')}" style="position:absolute;width:210px;left:72px;bottom:130px">
<div style="position:absolute;left:310px;bottom:175px;font:52px/1.3 PX;letter-spacing:-2px;color:#16161a">저장해 두고<br>선물할 때 꺼내 봐</div></body>`,
`<body style="background:${DARK}">${top(8,1)}
<img src="${A('1f440')}" style="position:absolute;width:300px;left:72px;top:170px">
<div style="position:absolute;left:72px;right:72px;top:520px;color:#fff;font:84px/1.2 PX;letter-spacing:-3.5px">포장에 1시간 쓰는 친구<br><span class="hl">태그</span>해 줘</div>
<div style="position:absolute;left:72px;right:72px;top:830px;background:#26262E;border-radius:40px;padding:44px 52px;color:#fff">
<div style="font:36px P;opacity:.6">다음 편 #002</div><div style="font:56px/1.3 PX;letter-spacing:-2px;margin-top:14px">오랜만인 친구한테 연락하면<br>어색해할까?</div></div>
<div style="position:absolute;left:76px;bottom:70px;color:#fff;opacity:.75;font:42px P">매일 하나씩 · 팔로우하고 받아 봐</div></body>`];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(let i=0;i<cards.length;i++){require('fs').writeFileSync('_tmp.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head>${cards[i]}</html>`);await p.goto('file://'+path.resolve('_tmp.html'));await p.waitForLoadState('networkidle');await p.waitForTimeout(250);await p.screenshot({path:`0${i+1}.png`});}
require('fs').unlinkSync('_tmp.html');await b.close();})();
