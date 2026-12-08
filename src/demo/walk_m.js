// 폰(아이폰·안드로이드): 첫 화면 '예시 단지로 먼저 둘러보기' → 가져오기 → 세대 → '2차 변경본으로 반영' → 변경 이력. 안드로이드는 인터넷 끊고도 예시가 열리는지
const { chromium, devices } = require('playwright'); const fs = require('fs');
const D = __dirname + '/', SH = D + 'shots/', URL0 = 'http://localhost:8099/pwa/upload/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), R = {}, errs = [];
  for (const [nm, dev] of [['iphone', devices['iPhone 13']], ['pixel', devices['Pixel 7']]]) {
    const ctx = await b.newContext({...dev}), p = await ctx.newPage(), r = R[nm] = {};
    p.on('pageerror', e => errs.push(nm + ' ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(nm + ' console ' + m.text()); });
    const txt = async sel => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
    const ov = () => p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    await p.goto(URL0); await sleep(1500);
    if (nm === 'pixel') {   // 서비스 워커가 파일을 다 저장할 때까지 기다렸다가 인터넷 끊기
      r.sw = await p.evaluate(async () => { const reg = await navigator.serviceWorker.ready; await new Promise(res => setTimeout(res, 1500)); const ks = await caches.keys(); const c = await caches.open(ks[0]); return {active: !!reg.active, cached: (await c.keys()).map(q => q.url.split('/').pop())}; });
      await ctx.setOffline(true); await p.reload(); await sleep(1200);
    }
    await p.screenshot({path: SH + `m0_${nm}_welcome.png`});
    await p.click('.welcome [data-act="demo-load"]');
    await p.waitForSelector('input[name="impMode"]', {timeout: 60000}); await sleep(400);
    r.import = (await txt('.mg section.panel')).match(/합친 결과.{0,40}/)?.[0]; r.ov1 = await ov();
    await p.screenshot({path: SH + `m1_${nm}_import.png`});
    await p.click('[data-act="imp-commit"]'); await sleep(1500);
    r.toast = await txt('#toast'); r.scrollY = await p.evaluate(() => scrollY);
    await p.screenshot({path: SH + `m2_${nm}_overview.png`}); r.ov2 = await ov();
    await p.evaluate(() => { location.hash = '#units'; }); await sleep(500);
    await p.click('[data-act="uv-dong"][data-v="102"]'); await sleep(300); await p.click('#cell-102-1201'); await sleep(700);
    await p.screenshot({path: SH + `m3_${nm}_unit.png`}); r.ov3 = await ov();
    await p.evaluate(() => { location.hash = '#manage'; }); await sleep(500);
    r.demoRow = await txt('.demo-row');
    await p.click('[data-act="demo-load"][data-v="2"]');
    await p.waitForSelector('.diffbox', {timeout: 60000}); await sleep(400);
    r.diff = (await txt('.diffbox')).slice(0, 160); r.ov4 = await ov();
    await p.locator('.diffbox').scrollIntoViewIfNeeded(); await p.screenshot({path: SH + `m4_${nm}_diff.png`});
    await p.click('[data-act="diff-apply"]'); await sleep(1500);
    r.hash = await p.evaluate(() => location.hash); r.scrollY2 = await p.evaluate(() => scrollY);
    r.usage = (await txt('.stats')).slice(0, 160); r.ov5 = await ov();
    await p.screenshot({path: SH + `m5_${nm}_history.png`});
    await ctx.close();
  }
  R.errors = errs; fs.writeFileSync(D + 'walk_m.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
