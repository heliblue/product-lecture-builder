const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:420,height:900} });
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('file:///home/user/product-lecture-builder/content/grandparent_care/index.html');
  const cases = [
    {region:'seoul', months:26, kids:1, hours:20, pay:300000},
    {region:'seoul', months:26, kids:2, hours:12, pay:0},
    {region:'gyeonggi', months:40, kids:1, hours:10, pay:500000},
    {region:'other', months:12, kids:1, hours:30, pay:0},
  ];
  for (const c of cases) {
    for (const k of ['months','kids','hours','pay']) await p.fill('#'+k, String(c[k]));
    await p.selectOption('#region', c.region);
    await p.click('#go');
    const r = await p.evaluate(()=>({mh:document.getElementById('mh').textContent, hourly:document.getElementById('hourly').textContent, ref:document.getElementById('ref').textContent, gov:document.getElementById('gov').innerText.replace(/\s+/g,' ').slice(0,220)}));
    console.log(JSON.stringify(c), '=>', JSON.stringify(r));
  }
  await p.fill('#months','26'); await p.fill('#kids','1'); await p.fill('#hours','20'); await p.fill('#pay','300000'); await p.selectOption('#region','seoul'); await p.click('#go');
  await p.screenshot({ path:'/tmp/calc.png', fullPage:true });
  console.log('errors:', errs);
  await b.close();
})();
