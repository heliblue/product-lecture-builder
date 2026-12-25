const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../../tools/fonts')+'/';const Y='#E9FF5B';const L=JSON.parse(fs.readFileSync('covers.json','utf8'));
const CSS=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:R;src:url(${F}Pretendard-Regular.otf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:${Y};color:#111}`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});fs.mkdirSync('covers',{recursive:true});
for(let i=0;i<L.length;i++){const c=L[i];const big=c.a.length>6?126:150;
fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head><body>
<div style="position:absolute;left:0;top:0;width:1080px;height:720px;background:url(${c.f}) center/cover"></div>
<div style="position:absolute;top:40px;left:56px;background:${Y};font:32px X;padding:8px 18px">그거알아?</div>
<div style="position:absolute;left:64px;top:770px;font:54px X;letter-spacing:-2px">${c.q}</div>
<div style="position:absolute;left:58px;top:850px;font:${big}px/1.05 X;letter-spacing:-7px">${c.a}</div>
<div style="position:absolute;left:64px;top:1030px;font:50px/1.4 B;letter-spacing:-1.8px">${c.d.split('|').join('<br>')}</div>
<div style="position:absolute;left:64px;bottom:40px;font:24px R;opacity:.6">사진: ${c.c}(Flickr), CC BY 2.0 · Open Images</div></body></html>`);
await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`covers/${i+1}.png`});}
fs.unlinkSync('_t.html');await b.close();})();
