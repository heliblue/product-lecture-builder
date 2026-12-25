// 60대 사용자 기준 접근성 점검: 16px 미만 글자, 44px 미만 입력칸, 라벨 없는 입력칸을 센다. node tools/test_grandparent_a11y.js
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:375,height:800} });
  await p.goto('file:///home/user/product-lecture-builder/content/grandparent_care/index.html');
  await p.click('#go');
  const r = await p.evaluate(() => {
    const out = {small:[], tap:[], nolabel:[]};
    document.querySelectorAll('body *').forEach(e => {
      if (!e.offsetParent || !e.childNodes.length) return;
      const own = [...e.childNodes].some(n => n.nodeType===3 && n.textContent.trim());
      const fs = parseFloat(getComputedStyle(e).fontSize);
      if (own && fs < 16) out.small.push(`${e.tagName}.${e.className} ${fs}px "${e.textContent.trim().slice(0,20)}"`);
    });
    document.querySelectorAll('button,input,select,a').forEach(e => {
      const r = e.getBoundingClientRect(); if (!r.width) return;
      if (r.height < 44 && e.tagName!=='A') out.tap.push(`${e.tagName}#${e.id} ${Math.round(r.height)}px`);
    });
    document.querySelectorAll('input,select').forEach(e => { if (!document.querySelector(`label[for="${e.id}"]`)) out.nolabel.push(e.id); });
    return out;
  });
  console.log(JSON.stringify(r,null,1));
  await b.close();
})();
