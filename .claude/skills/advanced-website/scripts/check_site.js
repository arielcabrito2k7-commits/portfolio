// Load every page at desktop and phone width; report sideways overflow, broken images,
// failed requests, page errors, and whether the video lightbox opens.
// Usage: node check_site.js http://127.0.0.1:8770 / /timeline/ /scene/
const { chromium } = require('playwright');
(async () => {
  const [base, ...paths] = process.argv.slice(2); const b = await chromium.launch();
  for (const path of paths) for (const vp of [{width:1440,height:900},{width:390,height:844}]) {
    const p = await b.newPage({ viewport: vp }); const errs = [], bad = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('response', r => { if (r.status() >= 400) bad.push(r.status()+' '+r.url()); });
    await p.goto(base + path, { waitUntil: 'networkidle' }); await p.waitForTimeout(1200);
    const r = await p.evaluate(() => ({ ow: document.documentElement.scrollWidth - innerWidth,
      broken: [...document.images].filter(i => i.complete && !i.naturalWidth && i.getAttribute('src')).map(i => i.getAttribute('src')),
      videos: document.querySelectorAll('[data-video]').length }));
    let lb = 'n/a'; if (r.videos) { await p.click('[data-video]'); await p.waitForTimeout(400); lb = await p.evaluate(() => !document.getElementById('wkBox').hidden); }
    console.log(path, vp.width, JSON.stringify(r), 'lightbox:', lb, bad.slice(0, 5), errs); await p.close();
  }
  await b.close();
})();
