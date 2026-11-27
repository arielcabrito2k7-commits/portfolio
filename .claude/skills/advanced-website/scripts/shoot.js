const { chromium } = require('playwright');
const out = process.argv[3] || "./shots/";  // usage: node shoot.js <url> <out_dir/> ; edit the section id list below
(async () => {
  const b = await chromium.launch();
  for (const [name, vp] of [['desk',{width:1440,height:900}],['phone',{width:390,height:844}]]) {
    const p = await b.newPage({ viewport: vp });
    const errs = [];
    p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push(m.type()+': '+m.text()); });
    p.on('pageerror', e => errs.push('pageerror: '+e.message));
    p.on('requestfailed', r => errs.push('reqfail: '+r.url()));
    await p.goto(process.argv[2] || 'http://127.0.0.1:8765/index.html', { waitUntil: 'networkidle' });
    await p.mouse.move(vp.width*0.6, vp.height*0.45);
    await p.waitForTimeout(2500);
    await p.screenshot({ path: out+name+'-hero.png' });
    for (const id of ['reel','work','numbers','rates','contact']) {
      await p.evaluate(id => window.scrollTo(0, document.getElementById(id).offsetTop), id);
      await p.waitForTimeout(1500);
      await p.screenshot({ path: out+name+'-'+id+'.png' });
    }
    for (const f of [0.15, 0.5, 0.85]) {
      await p.evaluate(f => { const el = document.getElementById('craft'); window.scrollTo(0, el.offsetTop + (el.offsetHeight - innerHeight) * f); }, f);
      await p.waitForTimeout(1800);
      await p.screenshot({ path: out+name+'-craft-'+f+'.png' });
    }
    const ow = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    console.log(name, 'overflowX=', ow, '\n  ' + errs.slice(0,15).join('\n  '));
    await p.close();
  }
  await b.close();
})();
