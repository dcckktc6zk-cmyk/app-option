// v1.4.1 설치형 웹앱(폰): 실제 단지 유상옵션 계약현황 파일 → 옵션 6개·숫자 확인, 화면 넘침 없음
const { chromium, devices } = require('playwright'); const fs = require('fs');
const SRC = '../u1/src.xlsx', SH = '../u1/shots/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), R = {}, errs = [];
  for (const [nm, dev] of [['pixel', devices['Pixel 7']], ['iphone', devices['iPhone 13']]]) {
    const ctx = await b.newContext({...dev}), p = await ctx.newPage(), r = R[nm] = {};
    p.on('pageerror', e => errs.push(nm + ' ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(nm + ' console ' + m.text()); });
    const txt = async sel => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
    await p.goto('http://localhost:8099/pwa/upload/#manage'); await sleep(900);
    r.version = await p.evaluate(() => (window.__localInfo || {}).about);
    await p.setInputFiles('#impFile', {name: '실제단지 유상옵션 계약현황_260430.xlsx', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(SRC)});
    await p.waitForSelector('input[name="impMode"]', {timeout: 120000}); await sleep(300);
    r.recognized = (await txt('.mg section.panel')).match(/인식 결과.{0,60}/)?.[0];
    r.sheetOptions = await p.$$eval('#impSheet option', os => os.map(o => o.textContent));
    if (!(await p.$('#impNew:checked'))) await p.check('#impNew'); await p.click('[data-act="imp-commit"]'); await sleep(1500);
    await p.goto('http://localhost:8099/pwa/upload/#overview'); await sleep(900);
    r.stats = (await txt('.stats')).slice(0, 150);
    r.cards = await p.$$eval('.mg .legend', e => e.length).catch(() => -1);
    r.overflow = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    await p.screenshot({path: SH + `p8_${nm}_overview.png`});
    await ctx.close();
  }
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
