// 전 화면 스크린샷 (검수용). node shots.js <출력폴더> [light|dark] [fs]
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const APP='file://'+path.resolve(__dirname,'../../app/index.html');const OUT=process.argv[2]||'shots';const sch=process.argv[3]||'light';const f=+(process.argv[4]||0);
fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:390,height:844},reducedMotion:'reduce',colorScheme:sch});
await ctx.addInitScript(f=>{if(!localStorage.getItem('malro-v1'))localStorage.setItem('malro-v1',JSON.stringify({v:1,t:1,coach:1,fs:f}))},f);
const p=await ctx.newPage();await p.goto(APP);await p.waitForTimeout(400);await p.screenshot({path:`${OUT}/home.png`,fullPage:true});
for(let d=1;d<=20;d++){const id='d'+String(d).padStart(2,'0');await p.evaluate(i=>location.hash=i,id);await p.waitForTimeout(120);
 const n=await p.$$eval('#sl [data-go]',x=>x.length);
 for(let i=0;i<n;i++){await p.click('#segb');await p.click(`#sl [data-go="${i}"]`);await p.waitForTimeout(60);
  // 화면 전체(스크롤 영역 포함)를 한 장에
  const h=await p.evaluate(()=>document.getElementById('stage').scrollHeight);
  await p.setViewportSize({width:390,height:Math.max(844,Math.min(2400,h+180))});await p.waitForTimeout(30);
  await p.screenshot({path:`${OUT}/${id}_${i}.png`});await p.setViewportSize({width:390,height:844});}}
await b.close();console.log('ok')})();
