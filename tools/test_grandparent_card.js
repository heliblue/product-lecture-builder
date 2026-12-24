const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:420,height:900} });
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('file:///home/user/product-lecture-builder/content/grandparent_care/index.html');
  await p.click('#go');
  await p.fill('#kid','지훈'); await p.fill('#line','덕분에 이번 달도 버텼어요, 고마워요 엄마');
  const png = await p.evaluate(()=>document.getElementById('tc').toDataURL('image/png'));
  require('fs').writeFileSync('/tmp/tcard.png', Buffer.from(png.split(',')[1],'base64'));
  console.log('errors', errs);
  await b.close();
})();
