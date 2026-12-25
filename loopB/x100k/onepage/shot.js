const {chromium}=require('playwright');const d=__dirname;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1572,height:900},deviceScaleFactor:2});
await p.goto('file://'+d+'/onepage.html');const h=await p.evaluate(()=>document.body.scrollHeight);
await p.setViewportSize({width:1572,height:h});await p.screenshot({path:d+'/onepage.png',fullPage:true});
await p.pdf({path:d+'/onepage.pdf',width:'1572px',height:(h+10)+'px',printBackground:true,pageRanges:'1'});console.log(h);await b.close();})();
