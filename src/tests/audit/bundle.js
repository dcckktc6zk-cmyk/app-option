// 모든 단지 백업 → 빈 앱에 복원: 단지 수·세대·옵션·시공 체크·사진까지 그대로인지
const { chromium } = require('playwright'); const fs = require('fs');
const A = '../', U = 'http://localhost:8099/pwa/upload/';
const XL = (f, n) => ({name: n, mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const txt = async (p, sel) => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
(async () => {
  const b = await chromium.launch(), errs = [], R = {};
  const c1 = await b.newContext({viewport: {width: 1280, height: 900}, acceptDownloads: true}), p = await c1.newPage();
  p.on('pageerror', e => errs.push('1 ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('1 ' + m.text()); });
  await p.goto(U + '#manage'); await sleep(800);
  for (const [f, n] of [[A + 'u0/src.xlsx', '조합_260522.xlsx'], [A + 'u1/src.xlsx', '가전_260430.xlsx']]) {
    await p.goto(U + '#manage'); await sleep(500); await p.setInputFiles('#impFile', XL(f, n)); await p.waitForSelector('input[name="impMode"]', {timeout: 120000});
    if (await p.$('#impNew')) await p.check('#impNew'); await p.click('[data-act="imp-commit"]'); await sleep(1300);
  }
  // 가전 단지: 사진 1장 + 시공 체크 1건
  await p.goto(U + '#manage'); await sleep(600);
  const imgIn = await p.$('input[type="file"][data-ch="img-file"]');
  if (imgIn) { await imgIn.setInputFiles(A + 'imgs/' + fs.readdirSync(A + 'imgs').filter(x => /\.(jpe?g|png)$/i.test(x))[0]); await sleep(1500); }
  await p.goto(U + '#units'); await sleep(600); await p.click('[data-act="uv-mode"][data-v="work"]'); await sleep(400);
  const q = await p.$('[data-act="wcell"]'); if (q) { await q.click(); await sleep(500); }
  const done = await p.$('[data-act="ws-set"][data-v="d"]'); if (done) { await done.click(); await sleep(600); }
  await p.keyboard.press('Escape'); await sleep(300);
  await p.goto(U + '#overview'); await sleep(600); R.srcStats = (await txt(p, '.stats')).slice(0, 60); R.srcWork = await txt(p, '.mg').then(t => (t.match(/시공[^.]{0,40}/) || [''])[0]);
  await p.goto(U + '#manage'); await sleep(700);
  await p.evaluate(() => { window.showSaveFilePicker = undefined; });
  R.button = await p.$eval('[data-act="all-export"]', e => e.textContent).catch(() => null);
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click('[data-act="all-export"]')]);
  const path = A + 'audit/bundle_test.json'; await dl.saveAs(path); R.file = 'backup_all.json'; R.suggested = dl.suggestedFilename(); R.size = fs.statSync(path).size;
  const j = JSON.parse(fs.readFileSync(path, 'utf8')); R.bundle = {format: j.format, n: j.projects.length, each: j.projects.map(x => [x.meta.name, x.units.length, (x.meta.options || []).length, Object.keys(x.images || {}).length, x.units.filter(u => u.w && Object.keys(u.w).length).length])};
  await c1.close();
  // 빈 앱에 복원
  const c2 = await b.newContext({viewport: {width: 1280, height: 900}}), q2 = await c2.newPage();
  q2.on('pageerror', e => errs.push('2 ' + e.message)); q2.on('console', m => { if (m.type() === 'error') errs.push('2 ' + m.text()); });
  await q2.goto(U + '#manage'); await sleep(800);
  await q2.setInputFiles('#impFile', {name: R.file, mimeType: 'application/json', buffer: fs.readFileSync(path)}); await sleep(3500);
  R.restored = await q2.$$eval('#projSel option', os => os.map(o => o.title || o.textContent));
  for (const nm of R.restored) { const v = await q2.$$eval('#projSel option', (os, nm) => (os.find(o => (o.title || o.textContent) === nm) || {}).value, nm); await q2.selectOption('#projSel', v); await sleep(900); await q2.goto(U + '#overview'); await sleep(600); R['after_' + nm.slice(-12)] = (await txt(q2, '.stats')).slice(0, 60) + ' | ' + ((await txt(q2, 'main')).match(/\d[\d,]*세대 · \d+개 동 · 옵션 \d+개/) || [''])[0]; }
  R.imgCount = await q2.evaluate(async () => { const st = window.__imgStore; if (!st) return -1; const ids = await st.keys().catch(() => null); return ids ? ids.length : -2; }).catch(() => -3);
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
