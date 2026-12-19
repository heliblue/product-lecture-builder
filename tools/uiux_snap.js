// 사용: node uiux_snap.js <index.html 절대경로> <출력 폴더>
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const [src,out]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const url='file://'+path.resolve(src);const b=await chromium.launch();
const shot=async(scheme,hash,setup,name)=>{const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,reducedMotion:'reduce',colorScheme:scheme});
 const p=await ctx.newPage();await p.addInitScript(()=>{try{const s=JSON.parse(localStorage.getItem('malro-v1')||'{}');s.v=1;s.coach=1;localStorage.setItem('malro-v1',JSON.stringify(s))}catch(e){}});
 await p.goto(url+hash);await p.waitForTimeout(600);
 for(const sel of ['#coachOk','.coach button']){const e=await p.$(sel);if(e&&await e.isVisible())await e.click().catch(()=>{});}
 if(setup)await setup(p);await p.waitForTimeout(300);await p.screenshot({path:path.join(out,name)});await ctx.close();};
const goScreen=i=>async p=>{const e=await p.$(`#segs [data-go="${i}"]`);if(e)await e.click();else for(let k=0;k<i;k++)await p.click('#next');};
await shot('light','#home',null,'1_home.png');
await shot('light','#d01',goScreen(0),'2_d01_first.png');
await shot('light','#d01',goScreen(2),'3_d01_parts.png');
await shot('light','#d02',goScreen(4),'4_d02_practice.png');
await shot('light','#d03',async p=>{const n=await p.$$eval('#segs button',x=>x.length);await goScreen(n-1)(p)},'5_d03_mission.png');
await shot('dark','#d09',goScreen(2),'6_dark_d09_states.png');
await b.close();console.log('ok',out)})();
