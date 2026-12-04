// 시공 체크 기능 시험 (설치형 웹앱, 폰 화면, 대형 더미)
const { chromium, devices } = require('playwright'); const cp = require('child_process'); const fs = require('fs');
const SRV = require('path').resolve(__dirname, '..', '..'), SH = '../mob/';
const XL = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
const F = (f, m) => ({name: f.split('/').pop(), mimeType: m, buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const srv = cp.spawn(process.platform === 'win32' ? 'python' : 'python3', ['-m', 'http.server', '8099', '--bind', '127.0.0.1'], {cwd: SRV, stdio: 'ignore'}); await sleep(800);
  const URL0 = 'http://localhost:8099/pwa/upload/', R = {}, errs = [];
  const b = await chromium.launch(); const ctx = await b.newContext({...devices['Pixel 7'], acceptDownloads: true}); const p = await ctx.newPage();
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], {origin: 'http://localhost:8099'});
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const txt = async sel => ((await p.textContent(sel)) || '').replace(/\s+/g, ' ').trim();
  const W = () => p.evaluate(() => { const out = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.includes('/chunks/')) { const v = JSON.parse(localStorage.getItem(k)); v.units.forEach(u => { if (u.w) out[v.dong + '-' + u.h] = u.w; }); } } return out; });
  await p.goto(URL0 + '#manage'); await sleep(900);
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx', XL)); await p.waitForSelector('input[name="impMode"]', {timeout: 60000});
  await p.fill('#impName', '테스트 단지 K'); await p.press('#impName', 'Tab'); await p.click('[data-act="imp-commit"]'); await sleep(1500);
  // 시공 체크 모드
  await p.goto(URL0 + '#units'); await sleep(600);
  await p.click('[data-act="uv-mode"][data-v="work"]'); await sleep(300);
  await p.selectOption('#uvWork', {label: '시스템 에어컨'}); await sleep(300);
  await p.click('[data-act="uv-wc"]:has-text("전실")'); await sleep(300);
  R.sum0 = await txt('.wsum');
  const cells = await p.$$eval('.cell[data-act="wcell"]', es => es.map(e => e.dataset.key));
  R.targets = cells.length;
  // 칸 누르기 → 시공 창 → 완료 후 다음
  await p.click(`#cell-${cells[0]}`); await sleep(300);
  R.sheet1 = await txt('.wsheet .wsh'); R.sheetSt = await txt('.wsheet .wst');
  await p.screenshot({path: SH + 'w_sheet.png'});
  await p.click('[data-act="ws-set"][data-next="1"]'); await sleep(400);
  R.afterNext = {sheet: await txt('.wsheet .wsh'), toast: await txt('#toast')};
  await p.fill('#wsMemo', '배관 위치 재확인'); await p.press('#wsMemo', 'Enter'); await p.locator('#wsMemo').blur(); await sleep(400);
  await p.setInputFiles('input[data-ch="ws-photo"]', F('../imgs/a_marble.jpg', 'image/jpeg')); await sleep(1500);
  R.sheetPhotos = await p.$$eval('.wsheet .cthumb', es => es.length);
  await p.click('[data-act="ws-set"][data-v="r"]'); await sleep(300);
  R.redoSt = await txt('.wsheet .wst');
  await p.click('.wsheet [data-act="ws-close"]'); await sleep(300);
  R.sum1 = await txt('.wsum');
  // 빠른 체크
  await p.check('#uvQuick'); await sleep(200);
  await p.click(`#cell-${cells[2]}`); await sleep(250); await p.click(`#cell-${cells[3]}`); await sleep(250);
  await p.click(`#cell-${cells[3]}`); await sleep(250);   // 다시 누르면 취소
  R.quick = {sum: await txt('.wsum'), c2: (await W())[cells[2]], c3: (await W())[cells[3]]};
  await p.keyboard.press('Control+z'); await sleep(400); R.quickUndo = (await W())[cells[3]] || null;
  await p.uncheck('#uvQuick');
  await p.screenshot({path: SH + 'w_grid.png'});
  // 공유 (복사로 대체)
  await p.click('[data-act="w-share"][data-v="left"]'); await sleep(500);
  R.share = (await p.evaluate(() => navigator.clipboard.readText())).split('\n').slice(0, 4).join(' / ');
  // 2차에서 바뀔 세대를 미리 '완료'로: 106-1005 거실 아트월(대리석→기본)
  const markDone = async (dong, opt, key) => {
    await p.click(`[data-act="uv-dong"][data-v="${dong}"]`); await sleep(250);
    await p.selectOption('#uvWork', {label: opt}); await sleep(250);
    await p.click(`#cell-${key}`); await sleep(250); await p.click('[data-act="ws-set"][data-v="d"]:not([data-next])'); await sleep(250); await p.click('.wsheet [data-act="ws-close"]'); await sleep(200);
  };
  await markDone('106', '거실 아트월', '106-1005');
  await markDone('104', '거실 아트월', '104-1202').catch(() => {});   // 기본 → 세라믹 (대상 아님이라 실패해야 정상)
  R.marked = Object.keys(await W()).length;
  // 세대 상세에 시공 상태
  await p.goto(URL0 + '#units'); await p.fill('#gq', '106-1005'); await p.press('#gq', 'Enter'); await sleep(700);
  R.chip = await p.$$eval('.wchip', es => es.map(e => e.textContent));
  // 현황
  await p.goto(URL0 + '#overview'); await sleep(700);
  R.progress = ((await txt('main')).match(/시공 진행.{0,200}/) || [''])[0];
  R.redoTile = ((await txt('.stats')).match(/\d+ 재시공 확인 필요/) || [''])[0];
  await p.$eval('section.panel:has(h2:text("시공 진행"))', e => e.scrollIntoView()); await p.screenshot({path: SH + 'w_overview.png'});
  // 시공 현황 엑셀
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 20000}), p.click('[data-act="x-work"]')]);
  await dl.saveAs('../big/work.xlsx');
  // 2차 반영: 경고 + 자동 재시공
  await p.goto(URL0 + '#manage'); await sleep(400);
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_2차.xlsx', XL)); await p.waitForSelector('.diffbox', {timeout: 60000});
  R.warn = (await txt('.warnbox').catch(() => '')).slice(0, 200);
  await p.$eval('.warnbox', e => e.scrollIntoView()).catch(() => {}); await p.screenshot({path: SH + 'w_diff.png'});
  await p.click('[data-act="diff-apply"]'); await sleep(1500);
  await p.goto(URL0 + '#units'); await sleep(400); await p.click('[data-act="uv-dong"][data-v="106"]'); await sleep(300);
  await p.selectOption('#uvWork', {label: '거실 아트월'}); await sleep(300);
  R.afterApply = await p.$eval('#cell-106-1005', e => e.className);
  // 이력
  await p.goto(URL0 + '#history'); await sleep(500); R.history = ((await txt('main')).match(/시공 (완료|체크)[^·]{0,40}/g) || []).slice(0, 3);
  // 백업 → 새 폰 복원
  await p.goto(URL0 + '#manage'); await sleep(400); await p.evaluate(() => { window.showSaveFilePicker = undefined; });
  const [db] = await Promise.all([p.waitForEvent('download', {timeout: 20000}), p.click('section.panel:has(h2:text("이 기기에 저장")) [data-act="proj-export"]')]);
  await db.saveAs('../big/w_backup.json'); const bj = JSON.parse(fs.readFileSync('../big/w_backup.json', 'utf8'));
  R.backup = {wUnits: bj.units.filter(u => u.w).length, images: Object.keys(bj.images || {}).length};
  await ctx.close();
  const c2 = await b.newContext({...devices['Pixel 7']}); const q = await c2.newPage(); q.on('pageerror', e => errs.push('q ' + e.message));
  await q.goto(URL0 + '#manage'); await sleep(900); await q.setInputFiles('#impFile', F('../big/w_backup.json', 'application/json')); await sleep(2500);
  R.restore = await q.evaluate(() => { let n = 0, ph = 0; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.includes('/chunks/')) JSON.parse(localStorage.getItem(k)).units.forEach(u => { if (u.w) { n++; Object.values(u.w).forEach(w => ph += (w.ph || []).length); } }); } return {n, ph}; });
  R.restoreToast = await q.textContent('#toast');
  await c2.close();
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close(); srv.kill();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
