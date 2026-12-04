// 브랜드 적용 설치형 웹앱 최종 시험 (폰·PC·다크·오프라인·폰 기능)
const { chromium, devices } = require('playwright'); const cp = require('child_process'); const fs = require('fs');
const SRV = require('path').resolve(__dirname, '..', '..'), SH = '../mob/';
const MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
const F = (f, m = MIME) => ({name: f.split('/').pop(), mimeType: m, buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const srv = cp.spawn(process.platform === 'win32' ? 'python' : 'python3', ['-m', 'http.server', '8099', '--bind', '127.0.0.1'], {cwd: SRV, stdio: 'ignore'}); await sleep(800);
  const URL0 = 'http://localhost:8099/pwa/upload/', R = {}, errs = [];
  const b = await chromium.launch();
  // ── 폰 (안드로이드) ──
  const ctx = await b.newContext({...devices['Pixel 7'], acceptDownloads: true}); const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  await p.goto(URL0); await sleep(1500);
  R.welcome = (await p.textContent('main')).replace(/\s+/g, ' ').slice(0, 90);
  await p.screenshot({path: SH + 'b_welcome.png'});
  const cdp = await ctx.newCDPSession(p);
  R.install = (await cdp.send('Page.getInstallabilityErrors')).installabilityErrors.map(e => e.errorId);
  R.overflow = {};
  await p.goto(URL0 + '#manage'); await sleep(400);
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx')); await p.waitForSelector('input[name="impMode"]', {timeout: 60000});
  await p.fill('#impName', '테스트 단지 K'); await p.press('#impName', 'Tab'); await p.click('[data-act="imp-commit"]'); await sleep(1500);
  await p.goto(URL0 + '#overview'); await sleep(600); await p.screenshot({path: SH + 'b_overview.png'});
  // 숫자만으로 찾기
  await p.fill('#gq', '1071504'); await p.press('#gq', 'Enter'); await sleep(900);
  R.digits = await p.$eval('.unit-h .no', e => e.textContent.replace(/\s+/g, ''));
  await p.fill('#gq', '109동 2201호'); await p.press('#gq', 'Enter'); await sleep(700);
  R.dongho = await p.$eval('.unit-h .no', e => e.textContent.replace(/\s+/g, ''));
  // 스와이프 (왼쪽으로 밀기 → 다음 세대)
  const before = await p.$eval('.unit-h .no', e => e.textContent.replace(/\s+/g, ''));
  const box = await (await p.$('.uv>.detail .kv')).boundingBox(); const y = box.y + box.height / 2;
  const touch = async (type, x) => cdp.send('Input.dispatchTouchEvent', {type, touchPoints: type === 'touchEnd' ? [] : [{x, y}]});
  await touch('touchStart', 300); await touch('touchMove', 220); await touch('touchMove', 120); await touch('touchEnd'); await sleep(700);
  R.swipe = [before, await p.$eval('.unit-h .no', e => e.textContent.replace(/\s+/g, ''))];
  R.recent = await p.$$eval('.recent .chip', es => es.map(e => e.textContent));
  await p.screenshot({path: SH + 'b_units.png'});
  // 공유 (헤드리스는 공유 창이 없어 복사로 대체됨)
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], {origin: 'http://localhost:8099'});
  await p.click('[data-act="unit-share"]'); await sleep(600);
  R.share = await p.evaluate(() => navigator.clipboard.readText()).catch(e => 'ERR ' + e.message);
  // 관리: 이 기기에 저장 칸 + 백업
  await p.goto(URL0 + '#manage'); await sleep(500);
  R.localPanel = ((await p.textContent('main')).replace(/\s+/g, ' ').match(/이 기기에 저장.{0,160}/) || [''])[0];
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 15000}), p.click('section.panel:has(h2:text("이 기기에 저장")) [data-act="proj-export"]')]);
  await sleep(500);
  R.backup = {name: dl.suggestedFilename(), panel: ((await p.textContent('main')).replace(/\s+/g, ' ').match(/마지막 백업: [^)]*\)/) || [''])[0]};
  await p.$eval('section.panel:has(h2:text("이 기기에 저장"))', e => e.scrollIntoView()); await p.screenshot({path: SH + 'b_manage.png'});
  // 버전 알림
  await p.evaluate(() => localStorage.setItem('aptopt-ver', '1.0')); await p.goto(URL0 + '#overview'); await p.reload(); await sleep(1600);
  R.versionToast = await p.textContent('#toast');
  // 오프라인
  await ctx.setOffline(true); await p.goto(URL0 + '#units'); await sleep(1000);
  R.offline = await p.$eval('#projSel', s => s.options[s.selectedIndex].text).catch(e => 'ERR');
  await ctx.setOffline(false);
  for (const w of [320, 390]) { await p.setViewportSize({width: w, height: 800}); for (const t of ['overview', 'units', 'compare', 'manage']) { await p.goto(URL0 + '#' + t); await sleep(300); const o = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth); if (o > 0) R.overflow[w + t] = o; } }
  await ctx.close();
  // ── 아이폰: 설치 안내 ──
  const ci = await b.newContext({...devices['iPhone 13']}); const pi = await ci.newPage(); pi.on('pageerror', e => errs.push('ios ' + e.message));
  await pi.goto(URL0); await sleep(2200); R.iosTip = await pi.textContent('#installTip').catch(() => 'none');
  await pi.screenshot({path: SH + 'b_ios_tip.png'}); await ci.close();
  // ── PC · 다크 ──
  for (const [scheme, name] of [['light', 'b_pc.png'], ['dark', 'b_pc_dark.png']]) {
    const cd = await b.newContext({viewport: {width: 1440, height: 900}, colorScheme: scheme}); const pd = await cd.newPage(); pd.on('pageerror', e => errs.push('pc ' + e.message));
    await pd.goto(URL0 + '#manage'); await sleep(500);
    await pd.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx')); await pd.waitForSelector('input[name="impMode"]', {timeout: 60000});
    await pd.click('[data-act="imp-commit"]'); await sleep(1200); await pd.goto(URL0 + '#units'); await sleep(700);
    await pd.screenshot({path: SH + name}); await cd.close();
  }
  const cdm = await b.newContext({...devices['Pixel 7'], colorScheme: 'dark'}); const pm = await cdm.newPage(); await pm.goto(URL0); await sleep(1200); await pm.screenshot({path: SH + 'b_welcome_dark.png'}); await cdm.close();
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close(); srv.kill();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
