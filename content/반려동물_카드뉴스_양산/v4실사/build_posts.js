// v4 실사판 완성본 6장 x N편. 1장 실사 표지 + 2~6장 v4 구조(왜·방법·주의·우리가 확인한 것·저장)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve(__dirname,'../../../tools/fonts')+'/';const E='file://'+path.resolve(__dirname,'assets')+'/';
const Y='#FBEC52',INK='#111',G='#F1F1EE';const L=JSON.parse(fs.readFileSync('posts.json','utf8'));
const br=s=>s.split('|').join('<br>');
const CSS=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}@font-face{font-family:R;src:url(${F}Pretendard-Regular.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:B;color:${INK}}
.top{position:absolute;top:56px;left:72px;right:72px;display:flex;justify-content:space-between;font:32px X;letter-spacing:-1px}
.k{position:absolute;left:72px;top:180px;font:48px X;opacity:.5}
.h{font:112px/1.1 X;letter-spacing:-6px}.m{font:50px/1.42 B;letter-spacing:-1.8px}
.src{position:absolute;left:72px;right:72px;bottom:56px;font:28px R;opacity:.6}
.no{display:inline-block;width:92px;height:92px;border-radius:50%;background:${INK};color:${Y};font:52px/92px X;text-align:center;flex:none}
.step{display:flex;gap:34px;align-items:center}`;
const top=(n,c=INK)=>`<div class="top" style="color:${c}"><span>ㄱ알아?</span><span style="opacity:.45">${n}/6</span></div>`;
const pages=c=>[
`<body style="background:${Y}"><div style="position:absolute;left:0;top:0;width:1080px;height:720px;background:url(${c.photo}) ${c.pos||"center"}/cover"></div>
<div style="position:absolute;top:40px;left:56px;background:${Y};font:32px X;padding:8px 18px">ㄱ알아?</div>
<div style="position:absolute;top:40px;right:56px;background:rgba(0,0,0,.55);color:#fff;font:30px B;padding:8px 20px;border-radius:30px">1/6</div>
<div style="position:absolute;left:64px;top:770px;font:54px X;letter-spacing:-2px">${c.q}</div>
<div style="position:absolute;left:58px;top:850px;font:${c.a.length>6?126:150}px/1.05 X;letter-spacing:-7px">${c.a}</div>
<div style="position:absolute;left:64px;top:1030px;font:50px/1.4 B;letter-spacing:-1.8px">${br(c.d)}</div>
<div style="position:absolute;left:64px;bottom:40px;font:24px R;opacity:.6">사진: ${c.credit}(Flickr), CC BY 2.0 · Open Images</div></body>`,
`<body style="background:${G}">${top(2)}<div class="k">왜?</div>
<div class="h" style="position:absolute;left:66px;top:240px;font-size:96px;letter-spacing:-5px">${br(c.why.h)}</div>
<div class="m" style="position:absolute;left:72px;right:72px;top:590px;font-size:44px">${br(c.why.m)}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:430px;background:url(${c.p2}) center/cover"></div>
<div style="position:absolute;left:0;right:0;bottom:0;padding:14px 72px;background:linear-gradient(0deg,rgba(0,0,0,.6),rgba(0,0,0,0));color:#fff;font:24px R">${c.why.s} · 사진: ${c.p2c}(Flickr), CC BY 2.0</div></body>`,
`<body style="background:${G}">${top(3)}<div class="k">이렇게 해</div>
<div style="position:absolute;left:72px;right:72px;top:290px;display:flex;flex-direction:column;gap:64px">
${c.how.map((s,i)=>`<div class="step"><span class="no">${i+1}</span><div class="m" style="font-size:60px;font-family:X;letter-spacing:-3px;line-height:1.25">${br(s)}</div></div>`).join('')}</div>
<div class="src">${c.hows}</div></body>`,
`<body style="background:${INK};color:#fff"><div style="position:absolute;inset:0;background:url(${c.p4}) center/cover"></div><div style="position:absolute;inset:0;background:rgba(10,10,12,.78)"></div>${top(4,'#fff')}<div class="k" style="color:${Y};opacity:1">${c.warn.k}</div>
<div class="h" style="position:absolute;left:66px;top:330px;color:#fff">${br(c.warn.h)}</div>
<div class="m" style="position:absolute;left:72px;right:72px;top:760px;color:#fff;opacity:.85">${br(c.warn.m)}</div><div class="src" style="color:#fff">사진: ${c.p4c}(Flickr), CC BY 2.0</div></body>`,
`<body style="background:${G}">${top(5)}<div class="k">우리가 확인한 것</div>
<div style="position:absolute;left:72px;right:72px;top:280px;background:#fff;border:5px solid ${INK};border-radius:24px;padding:50px 50px;display:flex;flex-direction:column;gap:36px">
${c.chk.map(([t,a,b])=>`<div class="step" style="gap:24px"><img src="${E}${t=='ok'?'2705':'274c'}.png" style="width:70px"><div class="m" style="font-size:46px">${a}<br><span style="opacity:.55;font-size:36px">${b}</span></div></div>`).join('')}</div>
<div class="m" style="position:absolute;left:72px;right:72px;bottom:130px;font-size:40px;opacity:.7">출처 링크는 캡션에 다 있어</div></body>`,
`<body style="background:${Y}">${top(6)}
<div class="h" style="position:absolute;left:66px;top:170px;font-size:100px;letter-spacing:-5px">너는 이거<br>알고 있었어?</div>
<div class="m" style="position:absolute;left:72px;top:410px;font-size:44px;opacity:.75">댓글로 O / X 남겨 줘</div>
<div style="position:absolute;left:72px;right:72px;top:510px;display:flex;flex-direction:column;gap:22px">
<div style="background:#fff;border:5px solid ${INK};border-radius:28px;padding:30px 36px;display:flex;align-items:center;gap:28px"><img src="${E}1f48c.png" style="width:110px"><div><div style="font:34px B;opacity:.6">공유하기</div><div style="font:50px/1.25 X;letter-spacing:-2px">${br(c.share)}<br>보내 줘</div></div></div>
${c.cta=='save'?`<div style="background:#fff;border:5px solid ${INK};border-radius:28px;padding:30px 36px;display:flex;align-items:center;gap:28px"><img src="${E}1f516.png" style="width:110px"><div><div style="font:34px B;opacity:.6">저장하기</div><div style="font:50px/1.25 X;letter-spacing:-2px">${br(c.saveline)}<br>저장해 둬</div></div></div>`:`<div style="background:#fff;border:5px solid ${INK};border-radius:28px;padding:30px 36px;display:flex;align-items:center;gap:28px"><img src="${E}1f514.png" style="width:110px"><div><div style="font:34px B;opacity:.6">팔로우하기</div><div style="font:50px/1.25 X;letter-spacing:-2px">이런 거 매일 하나씩<br>팔로우하고 받아 봐</div></div></div>`}</div>
<div style="position:absolute;left:72px;right:72px;bottom:80px;background:${INK};color:#fff;border-radius:28px;padding:34px 44px">
<div style="font:32px B;color:${Y}">다음 편</div><div style="font:50px/1.25 X;letter-spacing:-2px;margin-top:8px">${br(c.next)}</div></div></body>`];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const c of L){const dir=`posts/${c.id}`;fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(dir+'/caption.txt',c.caption);const P=pages(c);
 for(let i=0;i<P.length;i++){fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head>${P[i]}</html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`${dir}/0${i+1}.png`});}}
fs.unlinkSync('_t.html');await b.close();})();
