// 비상용 백업 복원 시험: 빈 앱에 '시연_준비완료_백업.json' 복원 → 사진·규칙·시공 체크가 그대로인지 → 2차 반영하면 101-1502 재시공
const { chromium } = require('playwright'); const fs = require('fs');
const D = __dirname + '/', URL0 = 'http://localhost:8099/pwa/upload/', E = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const X = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', f = n => ({name: n, mimeType: X, buffer: fs.readFileSync(D + 'out/' + n)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), errs = [], R = {}, ctx = await b.newContext({viewport: {width: 1280, height: 900}}), p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const txt = async sel => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
  await p.goto(URL0 + '#manage'); await sleep(900);
  await p.setInputFiles('#impFile', {name: '시연_준비완료_백업.json', mimeType: 'application/json', buffer: fs.readFileSync(D + 'out/시연_준비완료_백업.json')}); await sleep(3000);
  R.toast = await txt('#toast'); R.proj = await p.$$eval('#projSel option', os => os.map(o => o.textContent));
  R.stats = (await txt('.stats')).slice(0, 220);
  R.gallery = await p.$$eval('.gal-c', e => e.length);
  R.rulesPanel = await p.evaluate(() => { const s = [...document.querySelectorAll('section.panel')].find(x => /연계 규칙 확인/.test(x.textContent)); return s ? s.querySelector('.hint').textContent : null; });
  R.work = await p.evaluate(() => { const s = [...document.querySelectorAll('section.panel')].find(x => /시공 진행/.test(x.querySelector('h2')?.textContent || '')); return s ? s.textContent.replace(/\s+/g, ' ').slice(0, 120) : null; });
  await p.evaluate(() => { location.hash = '#manage'; }); await sleep(500);
  await p.setInputFiles('#impFile', [f(E.files['2a']), f(E.files['2b'])]); await p.waitForSelector('.diffbox', {timeout: 60000}); await sleep(400);
  R.diffTop = (await txt('.diffbox')).slice(0, 330); R.warn = (await txt('.diffbox .warnbox')).slice(0, 160);
  await p.click('[data-act="diff-apply"]'); await sleep(1500);
  await p.evaluate(() => { location.hash = '#units'; }); await sleep(400); await p.click('[data-act="uv-mode"][data-v="work"]').catch(() => {}); await sleep(300);
  await p.selectOption('#uvWork', {label: '시스템에어컨'}); await sleep(300); await p.click('[data-act="uv-dong"][data-v="101"]'); await sleep(300);
  R.redo = await p.$eval('#cell-101-1502', c => c.className);
  await p.click('#cell-101-1502'); await sleep(400); R.sheet = (await txt('.wsheet')).slice(0, 160);
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
