// 그림 속 글자가 자기를 감싼 가장 작은 사각형(버튼·칩) 밖으로 나가는지 검사
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
await p.addInitScript(()=>localStorage.setItem('malro-v1',JSON.stringify({v:1,t:1,coach:1})));
await p.goto('file://'+require('path').resolve(__dirname,'../../app/index.html'));
const out=await p.evaluate(()=>{const r=[];const F=window.FIG||window.FIGS;const keys=F?Object.keys(F):[];
const host=document.createElement('div');host.style.width='360px';document.body.appendChild(host);
for(const k of keys){let h;try{h=F[k]();}catch(e){continue}host.innerHTML=h;const svg=host.querySelector('svg');if(!svg)continue;
const all=[...svg.querySelectorAll('rect,text')];
for(const t of svg.querySelectorAll('text')){const tb=t.getBoundingClientRect();const cx=tb.x+tb.width/2,cy=tb.y+tb.height/2;
// 글자 바로 아래에 칠해진(문서 순서상 가장 나중) 사각형 = 글자의 배경
const under=all.slice(0,all.indexOf(t)).filter(e=>e.tagName==='rect').map(e=>e.getBoundingClientRect()).filter(q=>q.width>4&&q.height>4&&cx>q.x&&cx<q.right&&cy>q.y&&cy<q.bottom);
const cont=under.length&&under[under.length-1].height<tb.height*3?under[under.length-1]:null;
if(cont&&(tb.x<cont.x-1||tb.right>cont.right+1))r.push(k+' | '+t.textContent+' | 넘침 '+Math.round(Math.max(cont.x-tb.x,tb.right-cont.right))+'px');}}
return {n:keys.length,r};});console.log(JSON.stringify(out,null,1));await b.close();})();
