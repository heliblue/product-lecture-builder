// v4 실사판: 위 실사 사진(밝게, 흑백 아님) + 아래 형광 연두 답 띠. 사진은 Open Images(CC BY 2.0) 무료.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F='file://'+path.resolve('../../../../tools/fonts')+'/';const Y='#E9FF5B';
const CSS=`@font-face{font-family:X;src:url(${F}Pretendard-ExtraBold.otf)}@font-face{font-family:R;src:url(${F}Pretendard-Regular.otf)}@font-face{font-family:B;src:url(${F}Pretendard-Bold.otf)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:${Y};color:#111}`;
const P=[`<div style="position:absolute;left:0;top:0;width:1080px;height:720px;background:url(photo1.jpg) center/cover"></div>
<div style="position:absolute;top:40px;left:56px;background:${Y};font:32px X;padding:8px 18px">그거알아?</div>
<div style="position:absolute;top:40px;right:56px;background:rgba(0,0,0,.55);color:#fff;font:30px B;padding:8px 20px;border-radius:30px">1/6</div>
<div style="position:absolute;left:64px;top:770px;font:54px X;letter-spacing:-2px">감자 냉장고에 넣으면 안 된다?</div>
<div style="position:absolute;left:58px;top:850px;font:150px/1.05 X;letter-spacing:-8px">넣어도 돼</div>
<div style="position:absolute;left:64px;top:1030px;font:50px/1.4 B;letter-spacing:-1.8px">영국 식품기준청이 2023년에<br>'냉장 금지' 안내를 바꿨어</div>
<div style="position:absolute;left:64px;bottom:40px;font:24px R;opacity:.6">사진: secrettenerife.co.uk(Flickr), CC BY 2.0 · Open Images</div>`];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(let i=0;i<P.length;i++){fs.writeFileSync('_t.html',`<html><head><meta charset=utf-8><style>${CSS}</style></head><body>${P[i]}</body></html>`);await p.goto('file://'+path.resolve('_t.html'));await p.waitForLoadState('networkidle');await p.screenshot({path:`0${i+1}.png`});}
fs.unlinkSync('_t.html');await b.close();})();
